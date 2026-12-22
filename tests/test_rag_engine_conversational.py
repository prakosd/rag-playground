from __future__ import annotations

from pathlib import Path

from langchain_core.language_models import BaseChatModel, SimpleChatModel
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult

from rag_engine import messages
from rag_engine.chat import conversational_answer, conversational_answer_stream
from rag_engine.config import ConversationalConfig
from rag_engine.llm import ChatModelUnavailable, ResolvedChatModel
from rag_engine.models import RERANKER_REUSED, ChatTurn, ConversationState, RetrievedChunk
from rag_engine.prompts import SPOTLIGHT_DIRECTIVE
from rag_engine.retrieval import RetrievalResult

_CHUNKS = [
    RetrievedChunk(text="Paris is the capital of France.", source="a.md", score=0.9, metadata={}),
]


class _ScriptedModel(SimpleChatModel):
    reply: str = ""

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
        return self.reply


class _UsageModel(BaseChatModel):
    """A chat model whose reply carries usage_metadata, for token-capture tests."""

    reply: str = "ANSWER"
    tokens: tuple[int, int, int] = (1, 2, 3)

    @property
    def _llm_type(self) -> str:
        return "usage"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        input_tokens, output_tokens, total_tokens = self.tokens
        message = AIMessage(
            content=self.reply,
            usage_metadata={
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
            },
        )
        return ChatResult(generations=[ChatGeneration(message=message)])


class _StreamingUsageModel(BaseChatModel):
    """Streams answer chunks and reports usage on the final chunk (like real models)."""

    pieces: tuple[str, ...] = ("AN", "SWER")
    tokens: tuple[int, int, int] = (1, 2, 3)

    @property
    def _llm_type(self) -> str:
        return "streaming-usage"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        i, o, t = self.tokens
        message = AIMessage(
            content="".join(self.pieces),
            usage_metadata={"input_tokens": i, "output_tokens": o, "total_tokens": t},
        )
        return ChatResult(generations=[ChatGeneration(message=message)])

    def _stream(self, messages, stop=None, run_manager=None, **kwargs):
        last = len(self.pieces) - 1
        for index, piece in enumerate(self.pieces):
            if index == last:
                i, o, t = self.tokens
                message = AIMessageChunk(
                    content=piece,
                    usage_metadata={"input_tokens": i, "output_tokens": o, "total_tokens": t},
                )
            else:
                message = AIMessageChunk(content=piece)
            yield ChatGenerationChunk(message=message)


def _main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
    return ResolvedChatModel(model=_ScriptedModel(reply="ANSWER"), model_id="main"), []


def _aux_resolver(config):
    # A small auxiliary model that returns nothing, so planning degrades to a single
    # sub-question and no follow-ups survive validation.
    return ResolvedChatModel(model=_ScriptedModel(reply=""), model_id="aux"), []


def _unavailable_chat_resolver(model_id, *, temperature=0.0, max_tokens=1024):
    raise ChatModelUnavailable("no credentials")


def test_conversational_answer_empty_question_returns_error() -> None:
    result = conversational_answer(
        "/tmp/x",
        "   ",
        ConversationState(),
        ConversationalConfig(),
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert result.answer == ""
    assert any(e.code == messages.CODE_EMPTY_QUESTION for e in result.errors)


def test_conversational_answer_basic_flow(tmp_path: Path) -> None:
    captured: dict[str, str] = {}

    def retriever(run_dir, query, config):
        captured["query"] = query
        return RetrievalResult(chunks=list(_CHUNKS))

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert result.answer == "ANSWER"
    assert [chunk.text for chunk in result.sources] == [chunk.text for chunk in _CHUNKS]
    assert result.model_used == "main"
    assert result.aux_model_used == "aux"
    assert result.reranker_used == "off"
    assert {"plan", "retrieve", "rerank", "answer"} <= set(result.timings)
    assert captured["query"] == "What is the capital of France?"
    # A single, non-multi-part question is planned as one sub-question without degrading.
    assert result.plan.sub_questions == ["What is the capital of France?"]
    assert result.plan.degraded is False


def test_conversational_answer_surfaces_model_unavailable(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_unavailable_chat_resolver,
        aux_resolver=_aux_resolver,
    )

    assert result.answer == ""
    assert any(e.code == messages.CODE_MODEL_UNAVAILABLE for e in result.errors)


def test_conversational_answer_runs_llm_rerank_for_single_query(tmp_path: Path) -> None:
    chunks = [
        RetrievedChunk(text="a", source="a.md", score=0.9, metadata={}),
        RetrievedChunk(text="b", source="b.md", score=0.8, metadata={}),
    ]

    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(chunks))

    def aux_resolver(config):
        # The LLM re-ranker orders b before a and reports usage.
        return ResolvedChatModel(model=_UsageModel(reply="[2, 1]"), model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="llm", plan_enabled=False, followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    # Even a single sub-question runs the LLM re-ranker: it reorders (b before a)
    # and records reranking tokens.
    assert [chunk.text for chunk in result.sources] == ["b", "a"]
    assert any(usage.process == "reranking" for usage in result.token_usage)
    assert result.reranker_used == "llm"


def test_conversational_answer_keeps_overflow_beyond_top_n(tmp_path: Path) -> None:
    chunks = [
        RetrievedChunk(text="a", source="a.md", score=0.9, metadata={}),
        RetrievedChunk(text="b", source="b.md", score=0.8, metadata={}),
    ]

    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(chunks))

    def aux_resolver(config):
        # The LLM re-ranker orders b before a.
        return ResolvedChatModel(model=_UsageModel(reply="[2, 1]"), model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(
            reranker="llm", rerank_top_n=1, plan_enabled=False, followups_enabled=False
        ),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    # Answer context is capped at rerank_top_n; the lower-ranked rest are kept as overflow.
    assert [chunk.text for chunk in result.sources] == ["b"]
    assert [chunk.text for chunk in result.overflow_sources] == ["a"]


def test_conversational_answer_captures_prompt_traces(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def aux_resolver(config):
        return (
            ResolvedChatModel(
                model=_ScriptedModel(reply='["What is X?", "What is Y?"]'), model_id="aux"
            ),
            [],
        )

    result = conversational_answer(
        tmp_path,
        "What is X and what is Y?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    # The decomposition stage's rendered prompt and raw reply are captured for Inspect.
    traces = {trace.process: trace for trace in result.prompt_traces}
    assert "decomposition" in traces
    assert traces["decomposition"].prompt  # the rendered prompt text
    assert traces["decomposition"].response == '["What is X?", "What is Y?"]'


def test_conversational_answer_captures_answer_prompt_trace(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        # injection_prevention off so this trace-capture test sees the verbatim context
        # (the spotlighting on/off behaviour has its own tests in test_rag_engine_chat.py).
        ConversationalConfig(reranker="off", followups_enabled=False, injection_prevention=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    # The grounded-answer stage records its rendered prompt + reply so Inspect can
    # show the exact prompt that produced the answer (previously omitted).
    traces = {trace.process: trace for trace in result.prompt_traces}
    assert "answer" in traces
    assert "What is the capital of France?" in traces["answer"].prompt  # the question
    assert _CHUNKS[0].text in traces["answer"].prompt  # the retrieved context
    assert traces["answer"].response == "ANSWER"


def test_conversational_answer_stream_captures_answer_prompt_trace(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_StreamingUsageModel(), model_id="main"), []

    generation = conversational_answer_stream(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=_aux_resolver,
    )
    list(generation)  # drain the stream

    # The streaming path also captures the answer prompt, after the stream drains.
    traces = {trace.process: trace for trace in generation.answer.prompt_traces}
    assert "answer" in traces
    assert traces["answer"].prompt  # the rendered prompt text
    assert traces["answer"].response == "ANSWER"  # AN + SWER


def test_conversational_answer_prompt_capture_failure_preserves_answer(
    tmp_path: Path, monkeypatch
) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def boom(*args, **kwargs):
        raise RuntimeError("render failed")

    monkeypatch.setattr("rag_engine.chat._render_chat_prompt", boom)

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    # A failure while capturing the answer trace must never break the answer.
    assert result.answer == "ANSWER"
    assert not result.errors
    assert all(trace.process != "answer" for trace in result.prompt_traces)


def test_conversational_answer_records_individual_asked_questions(tmp_path: Path) -> None:
    # The live pipeline must fold the plan's *individual* sub-questions into
    # asked_questions (matching disk rehydration), not the joined resolved string,
    # so follow-up de-dup behaves the same before and after a reload.
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def aux_resolver(config):
        return (
            ResolvedChatModel(
                model=_ScriptedModel(reply='["What is X?", "What is Y?"]'), model_id="aux"
            ),
            [],
        )

    result = conversational_answer(
        tmp_path,
        "What is X and what is Y?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    assert result.plan.sub_questions == ["What is X?", "What is Y?"]
    assert result.state.asked_questions == ("What is X?", "What is Y?")


def test_conversational_answer_captures_answer_token_usage(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_UsageModel(reply="ANSWER"), model_id="main"), []

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=_aux_resolver,
    )

    # Only the answer stage runs an LLM here (planning short-circuits; no
    # rerank/followups/state), so exactly one usage row is captured for the answer model.
    assert result.answer == "ANSWER"
    assert len(result.token_usage) == 1
    stage = result.token_usage[0]
    assert stage.process == "answer"
    assert stage.model_id == "main"
    assert stage.usage.total_tokens == 3


def test_conversational_answer_token_usage_empty_without_reported_usage(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    # The scripted answer model reports no usage_metadata, so nothing is recorded.
    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert result.token_usage == []


def test_conversational_answer_reports_progress_stages(tmp_path: Path) -> None:
    codes: list[str] = []

    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def aux_resolver(config):
        model = _ScriptedModel(reply='["What else about France?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
        progress_callback=lambda message: codes.append(message.code),
    )

    # Search stages report in order; the answer stage precedes wrap-up.
    assert codes[:3] == [
        messages.CODE_PROGRESS_PLAN,
        messages.CODE_PROGRESS_RETRIEVE,
        messages.CODE_PROGRESS_RERANK,
    ]
    assert messages.CODE_PROGRESS_ANSWER in codes
    assert messages.CODE_PROGRESS_STATE in codes
    assert codes.index(messages.CODE_PROGRESS_ANSWER) < codes.index(messages.CODE_PROGRESS_STATE)


def test_conversational_answer_stream_streams_tokens_and_finalizes(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_StreamingUsageModel(), model_id="main"), []

    generation = conversational_answer_stream(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=_aux_resolver,
    )
    tokens = list(generation)

    assert tokens == ["AN", "SWER"]  # streamed token-by-token
    assert generation.answer is not None
    assert generation.answer.answer == "ANSWER"
    assert [chunk.text for chunk in generation.answer.sources] == [chunk.text for chunk in _CHUNKS]
    assert {"retrieve", "answer", "state"} <= set(generation.answer.timings)


def test_conversational_answer_stream_populates_dropped_followups(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        score = 0.1 if "weather" in query else 0.9
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=score, metadata={})]
        )

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_StreamingUsageModel(), model_id="main"), []

    def aux_resolver(config):
        model = _ScriptedModel(reply='["What else about France?", "What is the weather?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    generation = conversational_answer_stream(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=aux_resolver,
    )
    list(generation)  # drain the stream to finalize the turn

    assert generation.answer is not None
    assert [f.question for f in generation.answer.follow_ups] == ["What else about France?"]
    # The streaming path surfaces dropped follow-ups too (verdict "No" in the inspector).
    assert [f.question for f in generation.answer.dropped_followups] == ["What is the weather?"]
    generation = conversational_answer_stream(
        "/tmp/x",
        "   ",
        ConversationState(),
        ConversationalConfig(),
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert list(generation) == []  # nothing to stream
    assert generation.answer is not None
    assert any(e.code == messages.CODE_EMPTY_QUESTION for e in generation.answer.errors)


def test_conversational_answer_stream_captures_answer_usage(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_StreamingUsageModel(), model_id="main"), []

    generation = conversational_answer_stream(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=_aux_resolver,
    )
    list(generation)

    # Only the answer stage runs an LLM here, so exactly one usage row is captured.
    assert len(generation.answer.token_usage) == 1
    stage = generation.answer.token_usage[0]
    assert stage.process == "answer"
    assert stage.model_id == "main"
    assert stage.usage.total_tokens == 3


def test_conversational_answer_stream_matches_blocking(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    config = ConversationalConfig(reranker="off", followups_enabled=False)
    blocking = conversational_answer(
        tmp_path,
        "What is the capital?",
        ConversationState(),
        config,
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )
    generation = conversational_answer_stream(
        tmp_path,
        "What is the capital?",
        ConversationState(),
        config,
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )
    list(generation)

    # The streaming and blocking paths produce the same grounded answer.
    assert generation.answer.answer == blocking.answer == "ANSWER"


def test_conversational_answer_stream_handles_history_brace(tmp_path: Path) -> None:
    # A prior turn containing a stray "{" is folded into the prompt as a fenced data
    # value, so it inserts literally instead of breaking ChatPromptTemplate — the
    # stream now completes normally with no recorded error.
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    generation = conversational_answer_stream(
        tmp_path,
        "What is the capital?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        history=[ChatTurn(role="assistant", content="see config {oops")],
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )
    tokens = list(generation)  # must not raise

    assert "".join(tokens) == "ANSWER"  # streamed normally despite the stray brace
    assert generation.answer is not None
    assert generation.answer.answer == "ANSWER"
    assert not generation.answer.errors  # no generation error


def test_conversational_answer_decomposes_with_real_aux(tmp_path: Path) -> None:
    queries: list[str] = []

    def retriever(run_dir, query, config):
        queries.append(query)
        return RetrievalResult(chunks=list(_CHUNKS))

    def aux_resolver(config):
        model = _ScriptedModel(reply='["capital of France", "population of France"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "capital and population?",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_enabled=False),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    assert result.plan.sub_questions == ["capital of France", "population of France"]
    # Phase C retrieves every sub-question in parallel.
    assert sorted(queries) == ["capital of France", "population of France"]


def test_conversational_answer_cached_chunks_skip_retrieval(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):  # pragma: no cover - must not be called
        raise AssertionError("retriever should not be called on a cache hit")

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(),
        cached_chunks=_CHUNKS,
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert result.answer == "ANSWER"
    assert result.sources == _CHUNKS
    # A cache hit reuses the follow-up's checked passages, so no re-ranker ran: the turn
    # records the honest "reused" sentinel (not a real re-ranker key).
    assert result.reranker_used == RERANKER_REUSED
    # A cache hit still rolls conversation state forward.
    assert result.state.recent_resolved == ("What is the capital of France?",)


def test_conversational_answer_updates_state(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    result = conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=_aux_resolver,
    )

    assert "state" in result.timings
    assert result.state.recent_resolved == ("What is the capital of France?",)


def test_conversational_answer_threads_tone_into_prompt(tmp_path: Path) -> None:
    captured: dict[str, str] = {}

    class _CapturingModel(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "capturing"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            captured["system"] = messages[0].content
            return "ANSWER"

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_CapturingModel(), model_id="main"), []

    def retriever(run_dir, query, config):
        return RetrievalResult(chunks=list(_CHUNKS))

    conversational_answer(
        tmp_path,
        "What is the capital of France?",
        ConversationState(),
        ConversationalConfig(reranker="off", tone="Formal"),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=_aux_resolver,
    )

    # The requested tone is baked into the grounded-answer system prompt.
    assert "Formal" in captured["system"]


def test_conversational_answer_spotlights_knowledge_when_injection_prevention_on(
    tmp_path: Path,
) -> None:
    # End-to-end guard: the flag must reach the grounded-answer system prompt through
    # _compose_turn's executor.submit(_answer_stage, ...) positional wiring (not just
    # _render_chat_prompt), so a future param reorder can't silently drop it.
    captured: dict[str, str] = {}

    class _CapturingModel(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "capturing"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            captured["system"] = messages[0].content
            return "ANSWER"

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_CapturingModel(), model_id="main"), []

    def retriever(run_dir, query, config):
        return RetrievalResult(
            chunks=[
                RetrievedChunk(text="Paris is the capital.", source="a.md", score=0.9, metadata={})
            ]
        )

    def run(injection_prevention: bool) -> str:
        captured.clear()
        conversational_answer(
            tmp_path,
            "What is the capital?",
            ConversationState(),
            ConversationalConfig(
                reranker="off",
                followups_enabled=False,
                injection_prevention=injection_prevention,
            ),
            retriever=retriever,
            chat_resolver=main_resolver,
            aux_resolver=_aux_resolver,
        )
        return captured["system"]

    on = run(injection_prevention=True)
    off = run(injection_prevention=False)
    assert SPOTLIGHT_DIRECTIVE in on
    assert "Paris^is^the^capital." in on
    assert SPOTLIGHT_DIRECTIVE not in off
    assert "Paris is the capital." in off


def test_conversational_answer_populates_followups(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=0.9, metadata={})]
        )

    def aux_resolver(config):
        # Single-topic question short-circuits planning; the same reply supplies
        # the follow-up candidate when suggest_followups invokes the model.
        model = _ScriptedModel(reply='["What else about France?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    assert [f.question for f in result.follow_ups] == ["What else about France?"]
    assert "followups" in result.timings


def test_conversational_answer_populates_dropped_followups(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        # The "weather" candidate scores below the drop threshold → dropped (verdict "No").
        score = 0.1 if "weather" in query else 0.9
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=score, metadata={})]
        )

    def aux_resolver(config):
        model = _ScriptedModel(reply='["What else about France?", "What is the weather?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    assert [f.question for f in result.follow_ups] == ["What else about France?"]
    # The low-scoring candidate is surfaced as a dropped follow-up for the inspector.
    assert [f.question for f in result.dropped_followups] == ["What is the weather?"]
    assert result.dropped_followups[0].verdict == "drop"
    prompts: list[str] = []

    class _CapturingAux(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "capturing-aux"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            text = "\n".join(str(getattr(m, "content", m)) for m in messages)
            prompts.append(text)
            return '["What else about France?"]' if "follow-up questions" in text else ""

    def retriever(run_dir, query, config):
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=0.9, metadata={})]
        )

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        model = _ScriptedModel(reply="PARIS_IS_THE_CAPITAL")
        return ResolvedChatModel(model=model, model_id="main"), []

    def aux_resolver(config):
        return ResolvedChatModel(model=_CapturingAux(), model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),  # serial is the default
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=aux_resolver,
    )

    followup_prompts = [p for p in prompts if "follow-up questions" in p]
    assert followup_prompts
    # Serial mode (default) threads the finished answer into the follow-up prompt.
    assert "PARIS_IS_THE_CAPITAL" in followup_prompts[0]
    assert [f.question for f in result.follow_ups] == ["What else about France?"]


def test_conversational_answer_populates_evaluated_followups(tmp_path: Path) -> None:
    def retriever(run_dir, query, config):
        score = 0.1 if "weather" in query else 0.9
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=score, metadata={})]
        )

    def aux_resolver(config):
        model = _ScriptedModel(reply='["What else about France?", "What is the weather?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    # evaluated_followups is the complete set — every probed candidate, kept and dropped —
    # so a UI can map each answerability probe to its follow-up's verdict + confidence.
    evaluated = {f.question: f.verdict for f in result.evaluated_followups}
    assert evaluated == {"What else about France?": "keep", "What is the weather?": "drop"}


def test_conversational_answer_evaluated_includes_truncated_kept(tmp_path: Path) -> None:
    # Both candidates pass (kept), but followup_show_count=1 shows only the top one;
    # evaluated_followups still carries both, so a truncated-kept probe keeps its score.
    def retriever(run_dir, query, config):
        score = 0.95 if "France" in query else 0.85
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=score, metadata={})]
        )

    def aux_resolver(config):
        model = _ScriptedModel(reply='["More about France?", "More about Paris?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off", followup_show_count=1),
        retriever=retriever,
        chat_resolver=_main_resolver,
        aux_resolver=aux_resolver,
    )

    assert len(result.follow_ups) == 1  # only the top-scoring kept candidate is shown
    assert {f.question for f in result.evaluated_followups} == {
        "More about France?",
        "More about Paris?",
    }


def test_conversational_answer_parallel_followups_skip_the_answer(tmp_path: Path) -> None:
    prompts: list[str] = []

    class _CapturingAux(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "capturing-aux"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            text = "\n".join(str(getattr(m, "content", m)) for m in messages)
            prompts.append(text)
            return '["What else about France?"]' if "follow-up questions" in text else ""

    def retriever(run_dir, query, config):
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=0.9, metadata={})]
        )

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        model = _ScriptedModel(reply="PARIS_IS_THE_CAPITAL")
        return ResolvedChatModel(model=model, model_id="main"), []

    def aux_resolver(config):
        return ResolvedChatModel(model=_CapturingAux(), model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off", followups_parallel=True),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=aux_resolver,
    )

    followup_prompts = [p for p in prompts if "follow-up questions" in p]
    assert followup_prompts
    # Parallel mode runs follow-ups alongside the answer, so the answer text is absent.
    assert "PARIS_IS_THE_CAPITAL" not in followup_prompts[0]
    assert "(not yet available)" in followup_prompts[0]
    assert [f.question for f in result.follow_ups] == ["What else about France?"]


def test_conversational_answer_answer_failure_still_returns_followups(tmp_path: Path) -> None:
    class _BoomModel(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "boom"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            raise RuntimeError("model down")

    def retriever(run_dir, query, config):
        return RetrievalResult(
            chunks=[RetrievedChunk(text="ctx", source="a.md", score=0.9, metadata={})]
        )

    def main_resolver(model_id, *, temperature=0.0, max_tokens=1024):
        return ResolvedChatModel(model=_BoomModel(), model_id="main"), []

    def aux_resolver(config):
        model = _ScriptedModel(reply='["What else about France?"]')
        return ResolvedChatModel(model=model, model_id="aux"), []

    result = conversational_answer(
        tmp_path,
        "Tell me about France",
        ConversationState(),
        ConversationalConfig(reranker="off"),
        retriever=retriever,
        chat_resolver=main_resolver,
        aux_resolver=aux_resolver,
    )

    # The answer branch failed, but the follow-up branch still returned.
    assert result.answer == ""
    assert any(e.code == messages.CODE_GENERATION_FAILED for e in result.errors)
    assert [f.question for f in result.follow_ups] == ["What else about France?"]
