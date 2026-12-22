from __future__ import annotations

from unittest.mock import MagicMock

from rag_engine import (
    RERANKER_REUSED,
    ConversationalAnswer,
    ConversationState,
    QueryPlan,
    RetrievedChunk,
    StagePromptTrace,
    StageTokenUsage,
    TokenUsage,
    ValidatedFollowup,
)
from rag_engine import messages as rag_messages
from rag_engine.messages import CODE_FOLLOWUPS_NONE_VALID, CODE_RERANK_UNAVAILABLE

import app_support.conversational_rag.conversational_rag_form_ui as form_ui
from app_support.conversational_rag.conversational_rag_form_ui import (
    ConversationalControls,
    _prompt_tab_visible,
    aux_model_choices,
    build_conversational_config,
)
from app_support.i18n import STRINGS_EN


def _controls(**overrides) -> ConversationalControls:
    values = dict(
        index=None,
        answer_model="gpt-4o",
        top_k=6,
        tone="Formal",
        reranker="llm",
        aux_model_id="gpt-4o-mini",
        decomposition_limit=1,
        followup_show_count=4,
        inspect=True,
        followup_drop=0.3,
        followup_keep=0.7,
        followup_probe_k=3,
        answerability_chunks=2,
        state_summary_start_turn=4,
        state_summary_max_words=150,
        answer_recent_turns=5,
        plan_recent_turns=2,
        answer_temperature=0.0,
        injection_prevention=True,
    )
    values.update(overrides)
    return ConversationalControls(**values)


def test_build_config_maps_controls() -> None:
    config = build_conversational_config(_controls())

    assert config.rag.llm_model == "gpt-4o"
    assert config.rag.top_k == 6
    assert config.reranker == "llm"
    assert config.aux_model_id == "gpt-4o-mini"
    assert config.plan_enabled is False
    assert config.followups_enabled is True
    assert config.followup_show_count == 4
    assert config.followup_candidate_count == 6  # shown limit (4) + candidate buffer (2)
    assert config.followups_parallel is False  # the shipped default runs follow-ups serially
    assert config.followup_drop_score == 0.3
    assert config.followup_min_score == 0.7
    assert config.tone == "Formal"


def test_build_config_threads_answerability_and_memory_controls() -> None:
    # The three expert knobs flow straight through to the library config.
    config = build_conversational_config(
        _controls(followup_probe_k=5, answerability_chunks=4, state_summary_start_turn=2)
    )

    assert config.followup_probe_k == 5
    assert config.answerability_chunks == 4
    assert config.state_summary_start_turn == 2


def test_build_config_threads_recent_turns_and_summary_length() -> None:
    # The memory/history windows flow straight through to the library config.
    config = build_conversational_config(
        _controls(answer_recent_turns=7, plan_recent_turns=4, state_summary_max_words=200)
    )

    assert config.answer_recent_turns == 7
    assert config.plan_recent_turns == 4
    assert config.state_summary_max_words == 200


def test_build_config_threads_answer_temperature() -> None:
    # The Step 5 answer-creativity slider flows into the answer model's sampling temperature.
    config = build_conversational_config(_controls(answer_temperature=0.6))
    assert config.rag.temperature == 0.6
    # Default stays deterministic.
    assert build_conversational_config(_controls(answer_temperature=0.0)).rag.temperature == 0.0


def test_build_config_threads_injection_prevention() -> None:
    # The Advanced-options toggle flows straight into the library config both ways.
    assert build_conversational_config(_controls(injection_prevention=True)).injection_prevention
    assert not build_conversational_config(
        _controls(injection_prevention=False)
    ).injection_prevention


def test_build_config_decomposition_limit_controls_planning() -> None:
    # 1 = off; 2-5 enables planning and sets the sub-question cap.
    off = build_conversational_config(_controls(decomposition_limit=1))
    assert off.plan_enabled is False
    assert off.plan_max_subquestions == 1

    on = build_conversational_config(_controls(decomposition_limit=4))
    assert on.plan_enabled is True
    assert on.plan_max_subquestions == 4


def test_build_config_followup_limit_zero_disables_followups() -> None:
    # The limit doubles as the switch: 0 = off, and the library count stays valid (>= 1).
    config = build_conversational_config(_controls(followup_show_count=0))

    assert config.followups_enabled is False
    assert config.followup_show_count == 1  # clamped so the Pydantic model validates


def test_build_config_blank_aux_becomes_none() -> None:
    config = build_conversational_config(_controls(aux_model_id=""))

    assert config.aux_model_id is None


def test_build_config_threads_language() -> None:
    assert build_conversational_config(_controls()).language == "English"
    assert build_conversational_config(_controls(), language="Indonesian").language == "Indonesian"


def test_aux_model_choices_offers_only_small_priced_models() -> None:
    # Only genuinely small helper models (micro / mini / lite) are offered as the
    # auxiliary model; larger or unpriced models (e.g. Claude Haiku) are dropped.
    from app_support.model_pricing import get_model_price

    options, default_index = aux_model_choices()

    assert options
    assert 0 <= default_index < len(options)
    for model_id in options:
        price = get_model_price(model_id)
        assert price is not None, model_id  # unpriced models are filtered out
        assert price.size_band in {"XS", "Small"}, (model_id, price.size_band)
    assert "apac.amazon.nova-micro-v1:0" in options  # the pre-selected micro model
    assert "gpt-4o-mini" in options  # a cheap cross-provider (OpenAI) helper
    # Claude Haiku is not a micro/mini/lite model and must not be offered here.
    assert "apac.anthropic.claude-haiku-4-5-20251001-v1:0" not in options


def test_build_config_populates_prompt_overrides() -> None:
    # With no session, the six prompts resolve from the shipped config files.
    config = build_conversational_config(_controls())

    for key in ("answer", "decompose", "rerank", "followups", "answerability", "state"):
        assert getattr(config.prompts, key)


def test_decomposition_help_text_folds_cap_note_when_capped() -> None:
    base = STRINGS_EN["CONV_INSPECT_SUBQUESTIONS_HELP"]
    # Not capped (proposed == shown): just the base hint, no cap note.
    plan = QueryPlan(sub_questions=["a", "b"], proposed_count=2)
    assert form_ui.decomposition_help_text(STRINGS_EN, plan) == base
    # Capped (model proposed more than shown): the note folds into the hover hint.
    capped = QueryPlan(sub_questions=["a", "b"], proposed_count=5)
    text = form_ui.decomposition_help_text(STRINGS_EN, capped)
    assert text.startswith(base)
    assert "5" in text and "2" in text


def test_followup_answerability_rows_labels_yes_no_with_confidence() -> None:
    kept = [ValidatedFollowup(question="Keep me", score=0.53, verdict="keep")]
    dropped = [
        ValidatedFollowup(question="Low", score=0.1, verdict="drop"),
        ValidatedFollowup(question="Higher", score=0.3, verdict="drop"),
    ]

    rows = form_ui.followup_answerability_rows(kept, dropped, STRINGS_EN)

    # Kept (Yes) first, then dropped (No) ordered by confidence descending.
    assert rows[0] == ("Keep me", "🟢 Yes · 53%")
    assert rows[1] == ("Higher", "🔴 No · 30%")
    assert rows[2] == ("Low", "🔴 No · 10%")


def test_followup_answerability_rows_omits_percent_when_score_unknown() -> None:
    # A reloaded turn (score 0) shows just the verdict, not a misleading 0%.
    rows = form_ui.followup_answerability_rows(
        [ValidatedFollowup(question="Q", score=0.0, verdict="keep")], (), STRINGS_EN
    )

    assert rows == [("Q", "🟢 Yes")]


def test_answerability_probe_labels_number_by_grid_row_verdict_and_confidence() -> None:
    # Each probe reads "Answerability probe N · <verdict from its own reply> · <confidence>",
    # where N is the follow-up's row in the numbered grid (kept first, then dropped by score).
    follow_ups = [
        ValidatedFollowup(
            question="Is A covered?", score=0.64, verdict="keep", checked_by_llm=True
        ),
    ]
    dropped = [
        ValidatedFollowup(
            question="Is B covered?", score=0.57, verdict="drop", checked_by_llm=True
        ),
    ]
    probes = [
        StagePromptTrace(
            process="answerability", prompt="Question:\nIs A covered?\n", response="YES"
        ),
        StagePromptTrace(
            process="answerability", prompt="Question:\nIs B covered?\n", response="NO"
        ),
    ]

    pairs = form_ui.answerability_probe_labels(
        STRINGS_EN, probes, follow_ups, dropped, [*follow_ups, *dropped]
    )

    assert [label for _probe, label in pairs] == [
        "Answerability probe 1 · 🟢 Yes · 64%",
        "Answerability probe 2 · 🔴 No · 57%",
    ]


def test_answerability_probe_labels_order_by_grid_number_not_evaluation_order() -> None:
    # Probes arrive in evaluation order (grid rows 4, 5, 3, 2) but the expanders must read in
    # grid order (2, 3, 4, 5) so they line up with the numbered follow-up list above. Row 1 is
    # a clear keep (not LLM-checked), so it has no probe — mirrors the Step 5 Inspect screenshot.
    follow_ups = [
        ValidatedFollowup(
            question="Q1 clear yes?", score=0.6, verdict="keep", checked_by_llm=False
        ),
        ValidatedFollowup(
            question="Q2 borderline?", score=0.54, verdict="keep", checked_by_llm=True
        ),
    ]
    dropped = [
        ValidatedFollowup(question="Q3 reqs?", score=0.52, verdict="drop", checked_by_llm=True),
        ValidatedFollowup(
            question="Q4 exclusions?", score=0.49, verdict="drop", checked_by_llm=True
        ),
        ValidatedFollowup(question="Q5 compare?", score=0.49, verdict="drop", checked_by_llm=True),
    ]
    probes = [
        StagePromptTrace(
            process="answerability", prompt="Question:\nQ4 exclusions?\n", response="NO"
        ),
        StagePromptTrace(process="answerability", prompt="Question:\nQ5 compare?\n", response="NO"),
        StagePromptTrace(process="answerability", prompt="Question:\nQ3 reqs?\n", response="NO"),
        StagePromptTrace(
            process="answerability", prompt="Question:\nQ2 borderline?\n", response="YES"
        ),
    ]

    pairs = form_ui.answerability_probe_labels(
        STRINGS_EN, probes, follow_ups, dropped, [*follow_ups, *dropped]
    )

    assert [label for _probe, label in pairs] == [
        "Answerability probe 2 · 🟢 Yes · 54%",
        "Answerability probe 3 · 🔴 No · 52%",
        "Answerability probe 4 · 🔴 No · 49%",
        "Answerability probe 5 · 🔴 No · 49%",
    ]
    # Each probe stays paired with its own label through the sort (same-verdict rows would
    # hide a mis-pairing), so the probe prompts come back in grid order too.
    assert [probe.prompt for probe, _label in pairs] == [
        "Question:\nQ2 borderline?\n",
        "Question:\nQ3 reqs?\n",
        "Question:\nQ4 exclusions?\n",
        "Question:\nQ5 compare?\n",
    ]


def test_answerability_probe_labels_number_dropped_probe_after_kept_rows() -> None:
    # The number is the follow-up's grid row (kept first, then dropped), so a checked
    # follow-up at row 2 and a dropped one at row 3 read "probe 2"/"probe 3" — the
    # unchecked row-1 follow-up has no probe, so probe numbers are non-contiguous.
    follow_ups = [
        ValidatedFollowup(question="Top pick?", score=0.9, verdict="keep", checked_by_llm=False),
        ValidatedFollowup(
            question="Borderline keep?", score=0.6, verdict="keep", checked_by_llm=True
        ),
    ]
    dropped = [
        ValidatedFollowup(question="Rejected?", score=0.4, verdict="drop", checked_by_llm=True),
    ]
    probes = [
        StagePromptTrace(
            process="answerability", prompt="Question:\nBorderline keep?\n", response="YES"
        ),
        StagePromptTrace(process="answerability", prompt="Question:\nRejected?\n", response="NO"),
    ]

    pairs = form_ui.answerability_probe_labels(
        STRINGS_EN, probes, follow_ups, dropped, [*follow_ups, *dropped]
    )

    assert [label for _probe, label in pairs] == [
        "Answerability probe 2 · 🟢 Yes · 60%",
        "Answerability probe 3 · 🔴 No · 40%",
    ]


def test_answerability_probe_labels_number_truncated_kept_probe_after_grid() -> None:
    # A borderline-kept follow-up bumped out of the shown grid is still in `evaluated`, so its
    # probe keeps the confidence (matched there) but numbers *after* the grid rows — it must
    # not reuse row 1, which belongs to the shown (not-checked) follow-up.
    follow_ups = [
        ValidatedFollowup(question="Shown?", score=0.9, verdict="keep", checked_by_llm=False),
    ]
    evaluated = [
        ValidatedFollowup(question="Shown?", score=0.9, verdict="keep", checked_by_llm=False),
        ValidatedFollowup(question="Bumped?", score=0.62, verdict="keep", checked_by_llm=True),
    ]
    probes = [
        StagePromptTrace(process="answerability", prompt="Question:\nBumped?\n", response="YES"),
    ]

    pairs = form_ui.answerability_probe_labels(STRINGS_EN, probes, follow_ups, (), evaluated)

    # grid = [Shown? (row 1)]; the truncated "Bumped?" numbers after it, not at row 1.
    assert [label for _probe, label in pairs] == ["Answerability probe 2 · 🟢 Yes · 62%"]


def test_answerability_probe_labels_truncated_probe_does_not_collide_with_a_row() -> None:
    # A truncated-kept probe must not steal a shown row's number: grid = [K1 (row 1),
    # D1 (row 2)]; the bumped-out "K2" numbers 3, leaving D1 correctly at row 2.
    follow_ups = [
        ValidatedFollowup(question="Shown keep?", score=0.9, verdict="keep", checked_by_llm=True),
    ]
    dropped = [
        ValidatedFollowup(question="Dropped?", score=0.3, verdict="drop", checked_by_llm=True),
    ]
    evaluated = [
        follow_ups[0],
        ValidatedFollowup(question="Bumped keep?", score=0.6, verdict="keep", checked_by_llm=True),
        dropped[0],
    ]
    probes = [
        StagePromptTrace(
            process="answerability", prompt="Question:\nShown keep?\n", response="YES"
        ),
        StagePromptTrace(
            process="answerability", prompt="Question:\nBumped keep?\n", response="YES"
        ),
        StagePromptTrace(process="answerability", prompt="Question:\nDropped?\n", response="NO"),
    ]

    pairs = form_ui.answerability_probe_labels(STRINGS_EN, probes, follow_ups, dropped, evaluated)

    # Expanders render in grid-number order (1, 2, 3), not the evaluation order the probes
    # arrive in (1, 3, 2) — and the bumped-out "Bumped keep?" numbers 3, leaving D1 at row 2.
    assert [label for _probe, label in pairs] == [
        "Answerability probe 1 · 🟢 Yes · 90%",
        "Answerability probe 2 · 🔴 No · 30%",
        "Answerability probe 3 · 🟢 Yes · 60%",
    ]


def test_answerability_probe_labels_verdict_from_reply_without_match() -> None:
    # A legacy record without follow-up lists still shows number + verdict, read from the
    # probe's own YES/NO reply, just without a confidence %.
    probes = [
        StagePromptTrace(process="answerability", prompt="Question:\nOrphan?\n", response="NO"),
    ]

    pairs = form_ui.answerability_probe_labels(STRINGS_EN, probes, ())

    assert [label for _probe, label in pairs] == ["Answerability probe 1 · 🔴 No"]


def test_answerability_probe_labels_handle_substring_questions() -> None:
    # A shorter question that is a substring of a longer one must not steal the longer
    # question's probe: longest-first matching + single consumption keeps them distinct.
    dropped = [
        ValidatedFollowup(
            question="Really, is it covered?", score=0.6, verdict="drop", checked_by_llm=True
        ),
        ValidatedFollowup(
            question="is it covered?", score=0.5, verdict="drop", checked_by_llm=True
        ),
    ]
    probes = [
        StagePromptTrace(
            process="answerability", prompt="Question:\nReally, is it covered?\n", response="NO"
        ),
        StagePromptTrace(
            process="answerability", prompt="Question:\nis it covered?\n", response="NO"
        ),
    ]

    pairs = form_ui.answerability_probe_labels(STRINGS_EN, probes, (), dropped, dropped)

    assert [label for _probe, label in pairs] == [
        "Answerability probe 1 · 🔴 No · 60%",
        "Answerability probe 2 · 🔴 No · 50%",
    ]


def test_reranker_display_passes_modes_through_and_labels_reused() -> None:
    # Real re-ranker keys show as-is; the follow-up cache sentinel becomes a plain-language
    # phrase; an unknown/missing value shows an em dash.
    assert form_ui._reranker_display(STRINGS_EN, "llm") == "llm"
    assert form_ui._reranker_display(STRINGS_EN, RERANKER_REUSED) == "reused (no re-ranking)"
    assert form_ui._reranker_display(STRINGS_EN, None) == "—"
    assert form_ui._reranker_display(STRINGS_EN, "") == "—"


def test_prompt_tab_visible_follows_toggles() -> None:
    # A stage's prompt tab shows only when the feature that runs it is enabled.
    def visible(key: str, **overrides: object) -> bool:
        opts = {"decomposition": True, "followups": True, "reranker": "llm"}
        opts.update(overrides)
        return _prompt_tab_visible(key, **opts)  # type: ignore[arg-type]

    assert visible("answer") and visible("state")  # always shown
    assert visible("decompose") and not visible("decompose", decomposition=False)
    assert visible("followups") and not visible("followups", followups=False)
    assert visible("answerability") and not visible("answerability", followups=False)
    assert visible("rerank")  # LLM re-ranker → its prompt is used
    assert not visible("rerank", reranker="local") and not visible("rerank", reranker="off")


def test_single_prompt_help_appends_state_explanation() -> None:
    # The state tab's placeholder caption tooltip gains the rolling-memory explanation,
    # while keeping the shared placeholder help.
    state_help = form_ui._single_prompt_help(STRINGS_EN, "state")
    assert STRINGS_EN["CONV_PROMPT_FIELDS_HELP"] in state_help
    assert STRINGS_EN["CONV_PROMPT_STATE_HELP"] in state_help


def test_single_prompt_help_is_plain_for_other_prompts() -> None:
    # Every other stage shows only the shared placeholder help (no extra note).
    assert (
        form_ui._single_prompt_help(STRINGS_EN, "answer") == STRINGS_EN["CONV_PROMPT_FIELDS_HELP"]
    )


def test_inspect_note_returns_localized_text_for_matching_code() -> None:
    warnings = [rag_messages.rerank_unavailable("llm", "unparsable ranking")]

    note = form_ui._inspect_note(STRINGS_EN, warnings, CODE_RERANK_UNAVAILABLE)

    assert isinstance(note, str) and note  # the relocated warning is localized
    # A code with no matching warning yields nothing to show in that tab.
    assert form_ui._inspect_note(STRINGS_EN, warnings, CODE_FOLLOWUPS_NONE_VALID) is None


def test_compact_tokens_shortens_thousands() -> None:
    assert form_ui._compact_tokens(320) == "320 Tok"
    assert form_ui._compact_tokens(1400) == "1.4 kTok"


def test_stage_tokens_sums_and_folds_answerability() -> None:
    usage = [
        StageTokenUsage("answer", "main", TokenUsage(500, 900, 1400)),
        StageTokenUsage("decomposition", "aux", TokenUsage(10, 10, 20)),
        StageTokenUsage("followups", "aux", TokenUsage(30, 30, 60)),
        StageTokenUsage("answerability", "aux", TokenUsage(40, 40, 80)),
    ]

    totals = form_ui._stage_tokens(usage)

    # Mapped to display-stage keys; the answerability probe folds into follow-ups (60 + 80).
    assert totals == {"answer": 1400, "plan": 20, "followups": 140}


def test_numbered_stage_rows_prefixes_in_execution_order() -> None:
    # Each stage gets its 1-based position; downstream the first four fill the left grid
    # and the fifth leads the right grid, so the pipeline order is what the numbers show.
    rows = form_ui._numbered_stage_rows([("Plan", "1s"), ("Rerank", "2s"), ("Answer", "3s")])

    assert rows == [("1. Plan", "1s"), ("2. Rerank", "2s"), ("3. Answer", "3s")]


def test_render_followup_bubble_lays_out_suggestions_inline(monkeypatch, tmp_path) -> None:
    # The suggestions are wrapped in a horizontal container so they flow inline
    # like a sentence (a wrapping row) instead of stacking vertically.
    fake_st = MagicMock()
    fake_st.button.return_value = False
    monkeypatch.setattr(form_ui, "st", fake_st)

    strings = {
        "CONV_FOLLOWUP_INTRO_DEFAULT": "Want to explore further?",
        "CONV_NO_FOLLOWUPS_DEFAULT": "No suggestions this time.",
    }
    follow_ups = [
        ValidatedFollowup(question="How does X work?"),
        ValidatedFollowup(question="Why Y?"),
    ]

    clicked = form_ui.render_followup_bubble(strings, tmp_path, follow_ups, 0)

    assert clicked is None  # nothing clicked
    assert fake_st.button.call_count == 2  # one clickable link per suggestion
    assert any(
        call.kwargs.get("horizontal") is True for call in fake_st.container.call_args_list
    )  # suggestions flow inline inside a horizontal container


def test_render_diagnostics_surfaces_all_messages(monkeypatch) -> None:
    # Every warning and error moves to the Inspect Diagnostics tab, so none is lost
    # when they are kept out of the chat bubble.
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)
    answer = ConversationalAnswer(
        answer="",
        warnings=[rag_messages.no_context(), rag_messages.plan_unparsable()],
        errors=[rag_messages.retrieval_failed("ssl boom")],
    )

    form_ui._render_diagnostics(STRINGS_EN, answer)

    assert fake_st.warning.call_count == 2  # both warnings shown
    assert fake_st.error.call_count == 1  # the error shown
    fake_st.caption.assert_not_called()


def test_render_diagnostics_notes_a_clean_turn(monkeypatch) -> None:
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)

    form_ui._render_diagnostics(STRINGS_EN, ConversationalAnswer(answer="ok"))

    fake_st.caption.assert_called_once()  # a clean turn shows the empty-state note
    fake_st.warning.assert_not_called()
    fake_st.error.assert_not_called()


def _prov_chunk(matched: tuple[str, ...], retrieval_rank: int = 0) -> RetrievedChunk:
    return RetrievedChunk(
        text="t",
        source="a.md",
        score=0.9,
        metadata={},
        matched_queries=matched,
        retrieval_rank=retrieval_rank,
    )


def test_subquestion_provenance_rows_maps_ranks_by_query() -> None:
    # Each merged result is tagged (via matched_queries) with the sub-question(s)
    # that retrieved it; the helper inverts that into query -> sorted passage numbers.
    plan = QueryPlan(sub_questions=["What is A?", "What is B?"])
    sources = [
        _prov_chunk(("What is A?",), retrieval_rank=1),
        _prov_chunk(("What is B?", "What is A?"), retrieval_rank=2),
        _prov_chunk(("What is B?",), retrieval_rank=3),
    ]

    rows = form_ui.subquestion_provenance_rows(sources, plan)

    assert rows == [("What is A?", [1, 2]), ("What is B?", [2, 3])]


def test_subquestion_provenance_rows_sorts_passage_numbers() -> None:
    # Passage numbers are sorted ascending within a sub-question, independent of final order.
    plan = QueryPlan(sub_questions=["q1", "q2"])
    sources = [
        _prov_chunk(("q1",), retrieval_rank=3),
        _prov_chunk(("q2",), retrieval_rank=1),
        _prov_chunk(("q1",), retrieval_rank=2),
    ]

    rows = form_ui.subquestion_provenance_rows(sources, plan)

    assert rows == [("q1", [2, 3]), ("q2", [1])]


def test_subquestion_provenance_rows_empty_for_single_subquestion() -> None:
    # A single sub-question bypasses the merge, so no per-query provenance exists.
    plan = QueryPlan(sub_questions=["only one"])

    assert form_ui.subquestion_provenance_rows([_prov_chunk(())], plan) == []


def test_subquestion_provenance_includes_overflow_only_queries() -> None:
    # Point 3: provenance runs over sources + overflow, so a sub-question whose only
    # hit landed in the overflow (below the top-N) still appears, numbered across both.
    plan = QueryPlan(sub_questions=["top q", "overflow q"])
    combined = [
        _prov_chunk(("top q",), retrieval_rank=1),
        _prov_chunk(("overflow q",), retrieval_rank=2),
    ]

    rows = form_ui.subquestion_provenance_rows(combined, plan)

    assert rows == [("top q", [1]), ("overflow q", [2])]


def test_subquestion_provenance_rows_skips_queries_without_hits() -> None:
    # A sub-question that retrieved nothing is omitted rather than shown empty.
    plan = QueryPlan(sub_questions=["hit me", "no hits"])

    rows = form_ui.subquestion_provenance_rows([_prov_chunk(("hit me",), retrieval_rank=1)], plan)

    assert rows == [("hit me", [1])]


def test_bullet_list_joins_items_into_one_markdown_block(monkeypatch) -> None:
    # One `·`-prefixed block with hard line breaks keeps the items tight, one per line.
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)

    form_ui._bullet_list(["first", "second", "third"])

    fake_st.markdown.assert_called_once_with("· first  \n· second  \n· third")


def test_section_label_renders_bold_caption_with_hint(monkeypatch) -> None:
    # Section labels are bold captions; the optional hint drives the hover (?) icon.
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)

    form_ui._section_label("Sub-questions", help_text="explain")

    fake_st.caption.assert_called_once_with("**Sub-questions**", help="explain")


def test_render_decomposition_lists_subquestions_as_one_bullet_block(monkeypatch) -> None:
    # Sub-questions render as a single tight bulleted list under a hinted label, so the
    # items stay compact and the tab is self-explanatory.
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)
    plan = QueryPlan(sub_questions=["What is A?", "What is B?"])

    form_ui._render_decomposition(STRINGS_EN, plan)

    fake_st.markdown.assert_called_once_with("· What is A?  \n· What is B?")
    assert fake_st.caption.call_args.kwargs.get("help")  # the label carries a hover hint


def test_render_state_orders_recent_first_and_formats_entities(monkeypatch) -> None:
    # Recent questions lead (with the tab's hover hint), then Summary, Entities, Open threads —
    # and entities read as tight bold-key `: value` bullets, not a right-aligned grid.
    fake_st = MagicMock()
    monkeypatch.setattr(form_ui, "st", fake_st)
    state = ConversationState(
        summary="A short recap.",
        entities={"discount": "Multi-Product discount"},
        recent_resolved=("What is the discount?",),
        open_threads=("What about Indonesia?",),
    )

    form_ui._render_state(STRINGS_EN, state)

    labels = [call.args[0] for call in fake_st.caption.call_args_list]
    assert labels == [
        "**Recent questions**",
        "**Summary**",
        "**Entities**",
        "**Open threads**",
    ]
    assert fake_st.caption.call_args_list[0].kwargs.get("help")  # Recent questions carries the hint
    markdown_blocks = [call.args[0] for call in fake_st.markdown.call_args_list]
    assert "· **discount**: Multi-Product discount" in markdown_blocks
