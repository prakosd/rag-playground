"""Conversational, history-aware retrieval-augmented generation (Step 5).

A follow-up question is first rewritten into a standalone search query using the
recent conversation (``condense_question``), context is retrieved for that query,
and the answer is generated with the recent history in the prompt. The pure
helpers take an already-resolved chat model so a UI can stream and tests run
offline with a fake chat model.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter
from typing import TYPE_CHECKING, Any

from artifact_store import LibraryMessage
from log4py import get_logger
from rag_engine import messages
from rag_engine.config import ConversationalConfig, RagConfig
from rag_engine.decompose import plan_queries, update_state
from rag_engine.followups import suggest_followups, validate_followups
from rag_engine.llm import (
    ChatModelUnavailable,
    ResolvedChatModel,
    resolve_auxiliary_model,
    resolve_chat_model,
    thinking_disabled_system_directive,
)
from rag_engine.models import (
    RERANKER_REUSED,
    ChatTurn,
    ConversationalAnswer,
    ConversationState,
    QueryPlan,
    RagAnswer,
    RetrievedChunk,
    StagePromptTrace,
    StageTokenUsage,
    TokenUsage,
    ValidatedFollowup,
)
from rag_engine.prompts import (
    _DEFAULT_TONE,
    _SYSTEM_MARKER,
    _USER_MARKER,
    CONDENSE_SYSTEM_PROMPT,
    CONVERSATION_HISTORY_SUFFIX,
    CONVERSATIONAL_PROMPT_FIELDS,
    DEFAULT_ANSWER_LANGUAGE,
    QA_SYSTEM_PROMPT,
    SPOTLIGHT_DIRECTIVE,
    conversation_history_labels,
    extract_token_usage,
    format_context,
    format_conversation_history,
    has_conversation_history_block,
    message_text,
    split_chat_sections,
    strip_conversation_history_block,
    template_has_fields,
)
from rag_engine.rerank import rerank_chunks
from rag_engine.retrieval import RetrievalResult, retrieve, retrieve_multi

if TYPE_CHECKING:
    from langchain_core.language_models import BaseChatModel

__all__ = [
    "ChatAnswerStream",
    "ConversationalGeneration",
    "chat_answer",
    "condense_question",
    "conversational_answer",
    "conversational_answer_stream",
    "generate_chat_answer",
    "generate_chat_answer_with_usage",
    "stream_chat_answer",
    "stream_chat_answer_with_usage",
]

_logger = get_logger(__name__)

# LangChain message types → the editable template's section markers, so the Inspect
# "Prompt" shows the same [system]/[user] markers the template uses (a HumanMessage's
# wire type is "human").
_MESSAGE_TYPE_MARKERS = {"system": _SYSTEM_MARKER, "human": _USER_MARKER}


def _report(callback: Callable[[LibraryMessage], None] | None, message: LibraryMessage) -> None:
    """Send a pipeline-progress message to *callback* when one is provided."""
    if callback is not None:
        callback(message)


def _history_messages(history: Sequence[ChatTurn]) -> list[tuple[str, str]]:
    return [("ai" if turn.role == "assistant" else "human", turn.content) for turn in history]


class _UsageLedger:
    """Collects per-stage token usage across one conversational turn.

    ``record`` is passed to each stage as a callback; the stage tags its usage
    with a stable process key. ``stage_usages`` assembles the entries into
    :class:`StageTokenUsage` once the turn's models are known (the answer model
    for the ``answer`` stage, the auxiliary model for the rest).
    """

    def __init__(self) -> None:
        self.entries: list[tuple[str, TokenUsage]] = []

    def record(self, process: str, usage: TokenUsage | None) -> None:
        if usage is not None:
            self.entries.append((process, usage))

    def stage_usages(self, main_model_id: str, aux_model_id: str) -> list[StageTokenUsage]:
        return [
            StageTokenUsage(
                process=process,
                model_id=main_model_id if process == "answer" else aux_model_id,
                usage=usage,
            )
            for process, usage in self.entries
        ]


class _PromptLedger:
    """Collects each stage's rendered prompt and raw reply across one turn.

    Mirrors :class:`_UsageLedger`: ``record`` is passed to a stage as a callback and
    ``stage_traces`` returns the ordered :class:`StagePromptTrace` list for the answer.
    """

    def __init__(self) -> None:
        self.entries: list[StagePromptTrace] = []

    def record(self, process: str, prompt: str, response: str) -> None:
        self.entries.append(StagePromptTrace(process=process, prompt=prompt, response=response))

    def stage_traces(self) -> list[StagePromptTrace]:
        return list(self.entries)


def condense_question(chat_model: BaseChatModel, history: Sequence[ChatTurn], question: str) -> str:
    """Rewrite a follow-up *question* into a standalone search query."""
    question = question.strip()
    if not history:
        return question
    from langchain_core.output_parsers import StrOutputParser
    from langchain_core.prompts import ChatPromptTemplate

    prompt = ChatPromptTemplate.from_messages(
        [("system", CONDENSE_SYSTEM_PROMPT), *_history_messages(history), ("human", "{question}")]
    )
    chain = prompt | chat_model | StrOutputParser()
    rewritten = chain.invoke({"question": question}).strip()
    return rewritten or question


def _chat_prompt(
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    *,
    tone: str,
    language: str,
    system_prompt: str | None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> tuple[Any, dict]:
    from langchain_core.prompts import ChatPromptTemplate

    # A custom answer template is used only when it keeps the answer stage's allowed
    # slots (it may also carry the optional {conversation_history} block and [system]/
    # [user] sections); anything else falls back so a bad override never breaks a turn.
    template = (
        system_prompt
        if system_prompt
        and template_has_fields(system_prompt, CONVERSATIONAL_PROMPT_FIELDS["answer"])
        else QA_SYSTEM_PROMPT
    )
    # The template is a full chat prompt: split its [system]/[user] sections into the
    # two messages (a marker-less prompt is all-system with the built-in {question} turn).
    system, human = split_chat_sections(template)
    # Injection prevention (opt-in): sanitise + datamark the untrusted retrieved knowledge
    # and tell the model about the marker. The <knowledge> fence stays on either way.
    values = {
        "knowledge": format_context(
            chunks, sanitize=injection_prevention, datamark=injection_prevention
        ),
        "tone": tone,
        "language": language,
    }
    # The conversation-history block lives in the [system] section, fenced as data. With
    # history, fill it (appending the built-in block first if a custom prompt omitted it);
    # with none, drop the block so the first turn's prompt stays clean.
    if history:
        if not has_conversation_history_block(system):
            system = f"{system}{CONVERSATION_HISTORY_SUFFIX}"
        user_label, assistant_label = conversation_history_labels(system)
        values["conversation_history"] = format_conversation_history(
            history, user_label=user_label, assistant_label=assistant_label
        )
    elif has_conversation_history_block(system):
        system = strip_conversation_history_block(system)
    if injection_prevention:
        system = f"{system} {SPOTLIGHT_DIRECTIVE}"
    # A best-effort per-model directive (e.g. Nemotron's /no_think) rides at the end of
    # the system message; Bedrock's chat template reads it and strips the token.
    if system_directive:
        system = f"{system} {system_directive}"
    prompt = ChatPromptTemplate.from_messages([("system", system), ("human", human)])
    return prompt, values


def _render_chat_prompt(
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    question: str,
    *,
    tone: str = _DEFAULT_TONE,
    language: str = DEFAULT_ANSWER_LANGUAGE,
    system_prompt: str | None = None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> str:
    """Render the grounded-answer prompt (system + history + question) as plain text.

    Mirrors exactly what ``generate_chat_answer``/``ChatAnswerStream`` send the model,
    so the Inspect panel can show the answer-generation prompt without re-running it.
    """
    prompt, values = _chat_prompt(
        chunks,
        history,
        tone=tone,
        language=language,
        system_prompt=system_prompt,
        system_directive=system_directive,
        injection_prevention=injection_prevention,
    )
    formatted = prompt.format_messages(**values, question=question)
    return "\n\n".join(
        f"{_MESSAGE_TYPE_MARKERS.get(message.type, f'[{message.type}]')}\n{message_text(message)}"
        for message in formatted
    )


def generate_chat_answer(
    chat_model: BaseChatModel,
    question: str,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    *,
    tone: str = _DEFAULT_TONE,
    language: str = DEFAULT_ANSWER_LANGUAGE,
    system_prompt: str | None = None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> str:
    """Generate a conversational answer string."""
    text, _ = generate_chat_answer_with_usage(
        chat_model,
        question,
        chunks,
        history,
        tone=tone,
        language=language,
        system_prompt=system_prompt,
        system_directive=system_directive,
        injection_prevention=injection_prevention,
    )
    return text


def generate_chat_answer_with_usage(
    chat_model: BaseChatModel,
    question: str,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    *,
    tone: str = _DEFAULT_TONE,
    language: str = DEFAULT_ANSWER_LANGUAGE,
    system_prompt: str | None = None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> tuple[str, TokenUsage | None]:
    """Generate a conversational answer with the token usage it reported."""
    from langchain_core.output_parsers import StrOutputParser

    prompt, values = _chat_prompt(
        chunks,
        history,
        tone=tone,
        language=language,
        system_prompt=system_prompt,
        system_directive=system_directive,
        injection_prevention=injection_prevention,
    )
    message = (prompt | chat_model).invoke({**values, "question": question})
    return StrOutputParser().invoke(message), extract_token_usage(message)


def stream_chat_answer(
    chat_model: BaseChatModel,
    question: str,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    *,
    tone: str = _DEFAULT_TONE,
    language: str = DEFAULT_ANSWER_LANGUAGE,
    system_prompt: str | None = None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> Iterator[str]:
    """Yield conversational answer tokens as they are generated."""
    from langchain_core.output_parsers import StrOutputParser

    prompt, values = _chat_prompt(
        chunks,
        history,
        tone=tone,
        language=language,
        system_prompt=system_prompt,
        system_directive=system_directive,
        injection_prevention=injection_prevention,
    )
    yield from (prompt | chat_model | StrOutputParser()).stream({**values, "question": question})


class ChatAnswerStream:
    """Streams a conversational answer's tokens and captures the full text + usage.

    Mirrors :class:`rag_engine.qa.PromptGeneration` for the chat prompt (system +
    history + question): iterate it to receive answer-text chunks; when iteration
    finishes ``text`` holds the complete answer and ``usage`` the token counts the
    model reported (``None`` when the provider reports none).
    """

    def __init__(
        self,
        chat_model: BaseChatModel,
        question: str,
        chunks: Sequence[RetrievedChunk],
        history: Sequence[ChatTurn],
        *,
        tone: str,
        language: str,
        system_prompt: str | None,
        system_directive: str = "",
        injection_prevention: bool = False,
    ) -> None:
        self._chat_model = chat_model
        self._question = question
        self._prompt, self._values = _chat_prompt(
            chunks,
            history,
            tone=tone,
            language=language,
            system_prompt=system_prompt,
            system_directive=system_directive,
            injection_prevention=injection_prevention,
        )
        self.text = ""
        self.usage: TokenUsage | None = None

    def __iter__(self) -> Iterator[str]:
        aggregate: Any = None
        parts: list[str] = []
        for chunk in (self._prompt | self._chat_model).stream(
            {**self._values, "question": self._question}
        ):
            if aggregate is None:
                aggregate = chunk
            else:
                try:
                    aggregate = aggregate + chunk
                except TypeError:  # a chunk type that does not support merging
                    aggregate = chunk
            piece = message_text(chunk)
            if piece:
                parts.append(piece)
                yield piece
        self.text = "".join(parts)
        self.usage = extract_token_usage(aggregate) if aggregate is not None else None


def stream_chat_answer_with_usage(
    chat_model: BaseChatModel,
    question: str,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    *,
    tone: str = _DEFAULT_TONE,
    language: str = DEFAULT_ANSWER_LANGUAGE,
    system_prompt: str | None = None,
    system_directive: str = "",
    injection_prevention: bool = False,
) -> ChatAnswerStream:
    """Return a :class:`ChatAnswerStream` that streams the answer and captures usage."""
    return ChatAnswerStream(
        chat_model,
        question,
        chunks,
        history,
        tone=tone,
        language=language,
        system_prompt=system_prompt,
        system_directive=system_directive,
        injection_prevention=injection_prevention,
    )


def chat_answer(
    run_dir: Path | str,
    question: str,
    history: Sequence[ChatTurn],
    config: RagConfig,
    *,
    retriever: Callable[..., RetrievalResult] = retrieve,
    chat_resolver: Callable[
        ..., tuple[ResolvedChatModel, list[LibraryMessage]]
    ] = resolve_chat_model,
) -> RagAnswer:
    """Answer a follow-up *question* using conversation *history* and the index."""
    question = question.strip()
    if not question:
        return RagAnswer(answer="", errors=[messages.empty_question()])

    try:
        resolved, chat_warnings = chat_resolver(
            config.llm_model, temperature=config.temperature, max_tokens=config.max_tokens
        )
    except ChatModelUnavailable as exc:
        _logger.warning("Conversational RAG model %r unavailable: %s", config.llm_model, exc)
        return RagAnswer(
            answer="", errors=[messages.model_unavailable(config.llm_model, str(exc))]
        )
    _logger.info(
        "Conversational RAG over %s: model=%s, %d turn(s) of history",
        Path(run_dir).name,
        resolved.model_id,
        len(history),
    )
    if history:
        try:
            search_query = condense_question(resolved.model, history, question)
        except Exception:  # noqa: BLE001 - condensation is best-effort
            search_query = question
    else:
        search_query = question

    retrieval = retriever(run_dir, search_query, config)
    if retrieval.errors:
        return RagAnswer(
            answer="",
            sources=retrieval.chunks,
            model_used=resolved.model_id,
            warnings=[*chat_warnings, *retrieval.warnings],
            errors=retrieval.errors,
        )

    answer = RagAnswer(
        answer="",
        sources=retrieval.chunks,
        model_used=resolved.model_id,
        warnings=[*chat_warnings, *retrieval.warnings],
    )
    try:
        answer.answer = generate_chat_answer(resolved.model, question, retrieval.chunks, history)
    except Exception as exc:  # noqa: BLE001 - boundary around the chat backend
        _logger.warning("Conversational RAG generation failed: %s", exc)
        answer.errors.append(messages.classify_generation_failure(str(exc)))
    return answer


@dataclass
class _PreparedTurn:
    """Resolved models + retrieved context for a turn, ready to answer.

    Produced by :func:`_prepare_turn` (the plan → retrieve → re-rank pipeline) and
    consumed by both the blocking (:func:`_compose_turn`) and streaming
    (:class:`ConversationalGeneration`) answer paths so they share one pipeline.
    """

    raw_question: str
    resolved: ResolvedChatModel
    aux: ResolvedChatModel
    chunks: list[RetrievedChunk]
    overflow: list[RetrievedChunk]
    plan: QueryPlan
    recent: list[ChatTurn]
    reranker_used: str | None
    warnings: list[LibraryMessage]
    timings: dict[str, float]
    turn_index: int
    ledger: _UsageLedger
    prompt_ledger: _PromptLedger


def _prepare_turn(
    run_dir: Path | str,
    raw_question: str,
    state: ConversationState,
    config: ConversationalConfig,
    *,
    history: Sequence[ChatTurn],
    cached_chunks: Sequence[RetrievedChunk] | None,
    retriever: Callable[..., RetrievalResult],
    chat_resolver: Callable[..., tuple[ResolvedChatModel, list[LibraryMessage]]],
    aux_resolver: Callable[..., tuple[ResolvedChatModel, list[LibraryMessage]]],
    progress_callback: Callable[[LibraryMessage], None] | None,
) -> _PreparedTurn | ConversationalAnswer:
    """Resolve models and gather context (plan → retrieve → re-rank) for a turn.

    Returns a ``_PreparedTurn`` ready to answer, or a terminal
    ``ConversationalAnswer`` when the turn cannot proceed (empty question or a
    retrieval error). A ``cached_chunks`` hit skips planning, retrieval, and
    re-ranking.
    """
    raw_question = raw_question.strip()
    if not raw_question:
        return ConversationalAnswer(answer="", state=state, errors=[messages.empty_question()])

    timings: dict[str, float] = {}
    warnings: list[LibraryMessage] = []
    ledger = _UsageLedger()
    prompt_ledger = _PromptLedger()

    try:
        resolved, chat_warnings = chat_resolver(
            config.rag.llm_model,
            temperature=config.rag.temperature,
            max_tokens=config.rag.max_tokens,
        )
        aux_resolved, aux_warnings = aux_resolver(config)
    except ChatModelUnavailable as exc:
        _logger.warning("Conversational RAG model %r unavailable: %s", config.rag.llm_model, exc)
        return ConversationalAnswer(
            answer="",
            state=state,
            errors=[messages.model_unavailable(config.rag.llm_model, str(exc))],
        )
    warnings.extend(chat_warnings)
    warnings.extend(aux_warnings)
    recent = list(history)[-2 * config.answer_recent_turns :] if config.answer_recent_turns else []
    turn_index = len(history) // 2

    if cached_chunks is not None:
        _logger.info("Conversational RAG over %s: cache hit", Path(run_dir).name)
        return _PreparedTurn(
            raw_question=raw_question,
            resolved=resolved,
            aux=aux_resolved,
            chunks=list(cached_chunks),
            overflow=[],
            plan=QueryPlan(sub_questions=[raw_question]),
            recent=recent,
            reranker_used=RERANKER_REUSED,
            warnings=warnings,
            timings=timings,
            turn_index=turn_index,
            ledger=ledger,
            prompt_ledger=prompt_ledger,
        )

    _logger.info(
        "Conversational RAG over %s: model=%s, aux=%s",
        Path(run_dir).name,
        resolved.model_id,
        aux_resolved.model_id,
    )

    _report(progress_callback, messages.progress_plan())
    start = perf_counter()
    plan = plan_queries(
        aux_resolved.model,
        state,
        raw_question,
        config,
        model_id=aux_resolved.model_id,
        record_usage=ledger.record,
        record_prompt=prompt_ledger.record,
    )
    timings["plan"] = perf_counter() - start
    warnings.extend(plan.warnings)
    sub_questions = plan.sub_questions or [raw_question]

    _report(progress_callback, messages.progress_retrieve())
    start = perf_counter()
    retrieval = retrieve_multi(
        run_dir,
        sub_questions,
        config.rag,
        retriever=retriever,
        max_workers=config.max_workers,
    )
    timings["retrieve"] = perf_counter() - start
    warnings.extend(retrieval.warnings)
    if retrieval.errors:
        return ConversationalAnswer(
            answer="",
            sources=retrieval.chunks,
            plan=plan,
            state=state,
            model_used=resolved.model_id,
            aux_model_used=aux_resolved.model_id,
            timings=timings,
            token_usage=ledger.stage_usages(resolved.model_id, aux_resolved.model_id),
            prompt_traces=prompt_ledger.stage_traces(),
            warnings=warnings,
            errors=retrieval.errors,
        )

    _report(progress_callback, messages.progress_rerank())
    start = perf_counter()
    reranked, overflow, rerank_warnings = rerank_chunks(
        sub_questions,
        retrieval.chunks,
        config.rerank_top_n,
        config,
        chat_model=aux_resolved.model,
        record_usage=ledger.record,
        record_prompt=prompt_ledger.record,
        system_directive=thinking_disabled_system_directive(aux_resolved.model_id),
    )
    timings["rerank"] = perf_counter() - start
    warnings.extend(rerank_warnings)

    return _PreparedTurn(
        raw_question=raw_question,
        resolved=resolved,
        aux=aux_resolved,
        chunks=reranked,
        overflow=overflow,
        plan=plan,
        recent=recent,
        reranker_used=config.reranker,
        warnings=warnings,
        timings=timings,
        turn_index=turn_index,
        ledger=ledger,
        prompt_ledger=prompt_ledger,
    )


def conversational_answer(
    run_dir: Path | str,
    raw_question: str,
    state: ConversationState,
    config: ConversationalConfig,
    *,
    history: Sequence[ChatTurn] = (),
    cached_chunks: Sequence[RetrievedChunk] | None = None,
    retriever: Callable[..., RetrievalResult] = retrieve,
    chat_resolver: Callable[
        ..., tuple[ResolvedChatModel, list[LibraryMessage]]
    ] = resolve_chat_model,
    aux_resolver: Callable[
        ..., tuple[ResolvedChatModel, list[LibraryMessage]]
    ] = resolve_auxiliary_model,
    progress_callback: Callable[[LibraryMessage], None] | None = None,
) -> ConversationalAnswer:
    """Answer a turn with the advanced conversational RAG pipeline (Step 5).

    Resolves the answer model and a small auxiliary model, then runs the full
    pipeline: plan (decompose) → multi-query retrieval → re-ranking → grounded
    answer → validated follow-ups → conversation-state update, returning a
    ``ConversationalAnswer`` with per-stage timings. A ``cached_chunks`` hit skips
    planning, retrieval, and re-ranking and answers straight from the carried
    passages (still generating follow-ups and updating state).
    """
    prepared = _prepare_turn(
        run_dir,
        raw_question,
        state,
        config,
        history=history,
        cached_chunks=cached_chunks,
        retriever=retriever,
        chat_resolver=chat_resolver,
        aux_resolver=aux_resolver,
        progress_callback=progress_callback,
    )
    if isinstance(prepared, ConversationalAnswer):
        return prepared
    return _compose_turn(
        run_dir,
        prepared.raw_question,
        prepared.chunks,
        prepared.recent,
        prepared.plan,
        state,
        prepared.resolved,
        prepared.aux,
        config,
        retriever=retriever,
        overflow=prepared.overflow,
        warnings=prepared.warnings,
        timings=prepared.timings,
        turn_index=prepared.turn_index,
        reranker_used=prepared.reranker_used,
        ledger=prepared.ledger,
        prompt_ledger=prepared.prompt_ledger,
        progress_callback=progress_callback,
    )


def conversational_answer_stream(
    run_dir: Path | str,
    raw_question: str,
    state: ConversationState,
    config: ConversationalConfig,
    *,
    history: Sequence[ChatTurn] = (),
    cached_chunks: Sequence[RetrievedChunk] | None = None,
    retriever: Callable[..., RetrievalResult] = retrieve,
    chat_resolver: Callable[
        ..., tuple[ResolvedChatModel, list[LibraryMessage]]
    ] = resolve_chat_model,
    aux_resolver: Callable[
        ..., tuple[ResolvedChatModel, list[LibraryMessage]]
    ] = resolve_auxiliary_model,
    progress_callback: Callable[[LibraryMessage], None] | None = None,
) -> ConversationalGeneration:
    """Stream the Step 5 conversational answer (see :func:`conversational_answer`).

    Runs the same pre-answer pipeline (plan → retrieve → re-rank) synchronously,
    firing progress, then returns a :class:`ConversationalGeneration` whose
    iteration streams the grounded answer's tokens (follow-ups run concurrently);
    once drained, ``answer`` holds the full ``ConversationalAnswer``.
    """
    prepared = _prepare_turn(
        run_dir,
        raw_question,
        state,
        config,
        history=history,
        cached_chunks=cached_chunks,
        retriever=retriever,
        chat_resolver=chat_resolver,
        aux_resolver=aux_resolver,
        progress_callback=progress_callback,
    )
    if isinstance(prepared, ConversationalAnswer):
        return ConversationalGeneration(
            run_dir,
            state,
            config,
            None,
            retriever=retriever,
            progress_callback=progress_callback,
            answer=prepared,
        )
    return ConversationalGeneration(
        run_dir,
        state,
        config,
        prepared,
        retriever=retriever,
        progress_callback=progress_callback,
    )


def _capture_answer_prompt(
    record_prompt: Callable[[str, str, str], None] | None,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    question: str,
    *,
    tone: str,
    language: str,
    system_prompt: str | None,
    system_directive: str,
    injection_prevention: bool = False,
    answer_text: str,
) -> None:
    """Record the grounded-answer prompt/reply as an ``answer`` trace, best-effort.

    Capturing the trace must never disturb a successful answer, so any rendering
    failure (e.g. history text the chat template cannot format) is swallowed.
    """
    if record_prompt is None:
        return
    try:
        rendered = _render_chat_prompt(
            chunks,
            history,
            question,
            tone=tone,
            language=language,
            system_prompt=system_prompt,
            system_directive=system_directive,
            injection_prevention=injection_prevention,
        )
        record_prompt("answer", rendered, answer_text)
    except Exception:  # noqa: BLE001 - trace capture is best-effort
        _logger.debug("Answer prompt capture failed", exc_info=True)


def _answer_stage(
    resolved: ResolvedChatModel,
    raw_question: str,
    chunks: Sequence[RetrievedChunk],
    history: Sequence[ChatTurn],
    tone: str,
    language: str,
    system_prompt: str | None = None,
    record_usage: Callable[[str, TokenUsage | None], None] | None = None,
    record_prompt: Callable[[str, str, str], None] | None = None,
    injection_prevention: bool = False,
) -> tuple[str, list[LibraryMessage], float]:
    """Generate the grounded answer, returning (text, errors, elapsed seconds)."""
    errors: list[LibraryMessage] = []
    start = perf_counter()
    answer_text = ""
    directive = thinking_disabled_system_directive(resolved.model_id)
    try:
        answer_text, usage = generate_chat_answer_with_usage(
            resolved.model,
            raw_question,
            chunks,
            history,
            tone=tone,
            language=language,
            system_prompt=system_prompt,
            system_directive=directive,
            injection_prevention=injection_prevention,
        )
        if record_usage is not None:
            record_usage("answer", usage)
        _capture_answer_prompt(
            record_prompt,
            chunks,
            history,
            raw_question,
            tone=tone,
            language=language,
            system_prompt=system_prompt,
            system_directive=directive,
            injection_prevention=injection_prevention,
            answer_text=answer_text,
        )
    except Exception as exc:  # noqa: BLE001 - boundary around the chat backend
        _logger.warning("Conversational RAG generation failed: %s", exc)
        errors.append(messages.classify_generation_failure(str(exc)))
    return answer_text, errors, perf_counter() - start


def _followups_stage(
    run_dir: Path | str,
    aux: ResolvedChatModel,
    chunks: Sequence[RetrievedChunk],
    plan: QueryPlan,
    config: ConversationalConfig,
    retriever: Callable[..., RetrievalResult],
    record_usage: Callable[[str, TokenUsage | None], None] | None = None,
    record_prompt: Callable[[str, str, str], None] | None = None,
    asked_questions: Sequence[str] = (),
    latest_question: str = "",
    latest_answer: str = "",
    summary: str = "",
) -> tuple[
    list[ValidatedFollowup],
    list[ValidatedFollowup],
    list[ValidatedFollowup],
    list[LibraryMessage],
    float,
]:
    """Suggest/validate follow-ups → (follow_ups, dropped, evaluated, warnings, elapsed).

    ``dropped`` are the probed-but-rejected candidates (verdict "drop") and ``evaluated``
    is every probed candidate (kept + dropped, before the show cap), returned so the
    inspector can show answerability + confidence and map each probe to its follow-up.
    ``latest_question``/``latest_answer`` + ``summary`` anchor the suggestions to the
    most recent exchange (``latest_answer`` is empty in the parallel path).
    """
    warnings: list[LibraryMessage] = []
    follow_ups: list[ValidatedFollowup] = []
    evaluated: list[ValidatedFollowup] = []
    start = perf_counter()
    directive = thinking_disabled_system_directive(aux.model_id)
    try:
        candidates = suggest_followups(
            aux.model,
            chunks,
            plan,
            config,
            asked_questions=asked_questions,
            latest_question=latest_question,
            latest_answer=latest_answer,
            summary=summary,
            record_usage=record_usage,
            record_prompt=record_prompt,
            system_directive=directive,
        )
        follow_ups = validate_followups(
            run_dir,
            candidates,
            config,
            model=aux.model,
            retriever=retriever,
            asked_questions=asked_questions,
            record_usage=record_usage,
            record_prompt=record_prompt,
            # Keep every probed candidate so the inspector can map each probe to its
            # follow-up's verdict + confidence; the shown (kept) slice rides the return.
            record_evaluation=evaluated.append,
            system_directive=directive,
        )
        if candidates and not follow_ups:
            warnings.append(messages.followups_none_valid())
    except Exception as exc:  # noqa: BLE001 - follow-ups are optional
        _logger.warning("Follow-up generation failed: %s", exc)
        warnings.append(messages.followups_generation_failed(str(exc)))
    dropped = [item for item in evaluated if item.verdict == "drop"]
    return follow_ups, dropped, evaluated, warnings, perf_counter() - start


def _submit_followups(
    executor: ThreadPoolExecutor,
    run_dir: Path | str,
    aux: ResolvedChatModel,
    chunks: Sequence[RetrievedChunk],
    plan: QueryPlan,
    config: ConversationalConfig,
    retriever: Callable[..., RetrievalResult],
    record_usage: Callable[[str, TokenUsage | None], None],
    record_prompt: Callable[[str, str, str], None],
    *,
    asked_questions: Sequence[str],
    latest_question: str = "",
    latest_answer: str = "",
    summary: str = "",
) -> Future | None:
    """Submit the follow-up stage to *executor*, or None when follow-ups are off."""
    if not config.followups_enabled:
        return None
    return executor.submit(
        _followups_stage,
        run_dir,
        aux,
        chunks,
        plan,
        config,
        retriever,
        record_usage,
        record_prompt,
        asked_questions=asked_questions,
        latest_question=latest_question,
        latest_answer=latest_answer,
        summary=summary,
    )


def _finalize_turn(
    raw_question: str,
    chunks: list[RetrievedChunk],
    plan: QueryPlan,
    state: ConversationState,
    resolved: ResolvedChatModel,
    aux: ResolvedChatModel,
    config: ConversationalConfig,
    *,
    answer_text: str,
    follow_ups: list[ValidatedFollowup],
    warnings: list[LibraryMessage],
    errors: list[LibraryMessage],
    timings: dict[str, float],
    turn_index: int,
    reranker_used: str | None,
    ledger: _UsageLedger,
    prompt_ledger: _PromptLedger,
    progress_callback: Callable[[LibraryMessage], None] | None,
    overflow: Sequence[RetrievedChunk] = (),
    dropped_followups: Sequence[ValidatedFollowup] = (),
    evaluated_followups: Sequence[ValidatedFollowup] = (),
) -> ConversationalAnswer:
    """Roll conversation state forward and assemble the ``ConversationalAnswer``.

    Shared tail of the blocking and streaming answer paths: ``update_state`` runs
    here because it needs the finished answer text.
    """
    resolved_question = "; ".join(plan.sub_questions) or raw_question
    _report(progress_callback, messages.progress_state())
    start = perf_counter()
    next_state = update_state(
        aux.model,
        state,
        resolved_question,
        answer_text,
        config,
        model_id=aux.model_id,
        turn_index=turn_index,
        asked_this_turn=plan.sub_questions,
        record_usage=ledger.record,
        record_prompt=prompt_ledger.record,
    )
    timings["state"] = perf_counter() - start

    return ConversationalAnswer(
        answer=answer_text,
        sources=chunks,
        overflow_sources=list(overflow),
        plan=plan,
        follow_ups=follow_ups,
        dropped_followups=list(dropped_followups),
        evaluated_followups=list(evaluated_followups),
        state=next_state,
        model_used=resolved.model_id,
        aux_model_used=aux.model_id,
        reranker_used=reranker_used,
        timings=timings,
        token_usage=ledger.stage_usages(resolved.model_id, aux.model_id),
        prompt_traces=prompt_ledger.stage_traces(),
        warnings=warnings,
        errors=errors,
    )


def _compose_turn(
    run_dir: Path | str,
    raw_question: str,
    chunks: list[RetrievedChunk],
    history: Sequence[ChatTurn],
    plan: QueryPlan,
    state: ConversationState,
    resolved: ResolvedChatModel,
    aux: ResolvedChatModel,
    config: ConversationalConfig,
    *,
    retriever: Callable[..., RetrievalResult],
    overflow: list[RetrievedChunk],
    warnings: list[LibraryMessage],
    timings: dict[str, float],
    turn_index: int,
    reranker_used: str | None,
    ledger: _UsageLedger,
    prompt_ledger: _PromptLedger,
    progress_callback: Callable[[LibraryMessage], None] | None = None,
) -> ConversationalAnswer:
    """Generate the answer and follow-ups concurrently, then roll state forward.

    The answer (main model) and follow-ups (auxiliary model) are independent given
    the retrieved chunks, so they run on a small thread pool to overlap their model
    calls; ``update_state`` follows because it needs the finished answer.
    """
    _report(progress_callback, messages.progress_answer())
    follow_ups: list[ValidatedFollowup] = []
    dropped_followups: list[ValidatedFollowup] = []
    evaluated_followups: list[ValidatedFollowup] = []
    resolved_question = "; ".join(plan.sub_questions) or raw_question
    with ThreadPoolExecutor(max_workers=2) as executor:
        answer_future = executor.submit(
            _answer_stage,
            resolved,
            raw_question,
            chunks,
            history,
            config.tone,
            config.language,
            config.prompts.answer,
            ledger.record,
            prompt_ledger.record,
            injection_prevention=config.injection_prevention,
        )
        # Parallel mode kicks off follow-ups now (they won't see the answer text);
        # serial mode (default) waits and builds them from the finished answer below.
        followups_future = (
            _submit_followups(
                executor,
                run_dir,
                aux,
                chunks,
                plan,
                config,
                retriever,
                ledger.record,
                prompt_ledger.record,
                asked_questions=state.asked_questions,
                latest_question=resolved_question,
                summary=state.summary,
            )
            if config.followups_parallel
            else None
        )
        answer_text, errors, timings["answer"] = answer_future.result()
        if followups_future is None and not config.followups_parallel:
            followups_future = _submit_followups(
                executor,
                run_dir,
                aux,
                chunks,
                plan,
                config,
                retriever,
                ledger.record,
                prompt_ledger.record,
                asked_questions=state.asked_questions,
                latest_question=resolved_question,
                latest_answer=answer_text,
                summary=state.summary,
            )
        if followups_future is not None:
            follow_ups, dropped_followups, evaluated_followups, followups_warnings, elapsed = (
                followups_future.result()
            )
            timings["followups"] = elapsed
            warnings.extend(followups_warnings)

    return _finalize_turn(
        raw_question,
        chunks,
        plan,
        state,
        resolved,
        aux,
        config,
        answer_text=answer_text,
        follow_ups=follow_ups,
        dropped_followups=dropped_followups,
        evaluated_followups=evaluated_followups,
        warnings=warnings,
        errors=errors,
        timings=timings,
        turn_index=turn_index,
        reranker_used=reranker_used,
        ledger=ledger,
        prompt_ledger=prompt_ledger,
        progress_callback=progress_callback,
        overflow=overflow,
    )


class ConversationalGeneration:
    """Streams a Step 5 turn's answer tokens, then exposes the full answer.

    Iterate it (e.g. via ``st.write_stream``) to receive the grounded answer's
    tokens as they arrive; follow-ups run concurrently on a worker thread. When the
    stream drains, conversation state is rolled forward and ``answer`` holds the
    complete ``ConversationalAnswer``. A terminal turn (empty question or a
    retrieval error) yields no tokens and ``answer`` is set from the start.
    """

    def __init__(
        self,
        run_dir: Path | str,
        state: ConversationState,
        config: ConversationalConfig,
        prepared: _PreparedTurn | None,
        *,
        retriever: Callable[..., RetrievalResult],
        progress_callback: Callable[[LibraryMessage], None] | None = None,
        answer: ConversationalAnswer | None = None,
    ) -> None:
        self._run_dir = run_dir
        self._state = state
        self._config = config
        self._prepared = prepared
        self._retriever = retriever
        self._progress = progress_callback
        self.answer: ConversationalAnswer | None = answer

    def __iter__(self) -> Iterator[str]:
        prepared = self._prepared
        if prepared is None:  # terminal turn: nothing to stream
            return
        config = self._config
        errors: list[LibraryMessage] = []
        follow_ups: list[ValidatedFollowup] = []
        dropped_followups: list[ValidatedFollowup] = []
        evaluated_followups: list[ValidatedFollowup] = []

        _report(self._progress, messages.progress_answer())
        resolved_question = "; ".join(prepared.plan.sub_questions) or prepared.raw_question
        with ThreadPoolExecutor(max_workers=2) as executor:
            # Parallel mode kicks off follow-ups now (they won't see the answer text);
            # serial mode (default) runs them from the finished answer after the stream.
            followups_future = (
                _submit_followups(
                    executor,
                    self._run_dir,
                    prepared.aux,
                    prepared.chunks,
                    prepared.plan,
                    config,
                    self._retriever,
                    prepared.ledger.record,
                    prepared.prompt_ledger.record,
                    asked_questions=self._state.asked_questions,
                    latest_question=resolved_question,
                    summary=self._state.summary,
                )
                if config.followups_parallel
                else None
            )
            start = perf_counter()
            parts: list[str] = []
            try:
                answer_stream = stream_chat_answer_with_usage(
                    prepared.resolved.model,
                    prepared.raw_question,
                    prepared.chunks,
                    prepared.recent,
                    tone=config.tone,
                    language=config.language,
                    system_prompt=config.prompts.answer,
                    system_directive=thinking_disabled_system_directive(prepared.resolved.model_id),
                    injection_prevention=config.injection_prevention,
                )
                for piece in answer_stream:
                    parts.append(piece)
                    yield piece
                prepared.ledger.record("answer", answer_stream.usage)
                _capture_answer_prompt(
                    prepared.prompt_ledger.record,
                    prepared.chunks,
                    prepared.recent,
                    prepared.raw_question,
                    tone=config.tone,
                    language=config.language,
                    system_prompt=config.prompts.answer,
                    system_directive=thinking_disabled_system_directive(prepared.resolved.model_id),
                    injection_prevention=config.injection_prevention,
                    answer_text=answer_stream.text,
                )
            except Exception as exc:  # noqa: BLE001 - boundary around the chat backend
                _logger.warning("Conversational RAG generation failed: %s", exc)
                errors.append(messages.classify_generation_failure(str(exc)))
            answer_text = "".join(parts)
            prepared.timings["answer"] = perf_counter() - start
            if followups_future is None and not config.followups_parallel:
                followups_future = _submit_followups(
                    executor,
                    self._run_dir,
                    prepared.aux,
                    prepared.chunks,
                    prepared.plan,
                    config,
                    self._retriever,
                    prepared.ledger.record,
                    prepared.prompt_ledger.record,
                    asked_questions=self._state.asked_questions,
                    latest_question=resolved_question,
                    latest_answer=answer_text,
                    summary=self._state.summary,
                )
            if followups_future is not None:
                follow_ups, dropped_followups, evaluated_followups, followups_warnings, elapsed = (
                    followups_future.result()
                )
                prepared.timings["followups"] = elapsed
                prepared.warnings.extend(followups_warnings)

        self.answer = _finalize_turn(
            prepared.raw_question,
            prepared.chunks,
            prepared.plan,
            self._state,
            prepared.resolved,
            prepared.aux,
            config,
            answer_text=answer_text,
            follow_ups=follow_ups,
            dropped_followups=dropped_followups,
            evaluated_followups=evaluated_followups,
            warnings=prepared.warnings,
            errors=errors,
            timings=prepared.timings,
            turn_index=prepared.turn_index,
            reranker_used=prepared.reranker_used,
            ledger=prepared.ledger,
            prompt_ledger=prepared.prompt_ledger,
            progress_callback=self._progress,
            overflow=prepared.overflow,
        )
