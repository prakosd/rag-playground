"""English (en) translations for the crawl4md Streamlit app."""

from __future__ import annotations

from app_support.i18n._types import Strings

STRINGS_EN: Strings = {
    # ── Page ──────────────────────────────────────────────────────────────
    "PAGE_TITLE": ":material/travel_explore: Step 1 - Crawl Website",
    "PAGE_SUBTITLE": (
        "Point it at any website and crawl4md will follow links, extract the main "
        "content from each page, and save everything as clean, readable Markdown files."
    ),
    "SESSION_PREFIX": "Session: {session_id}",
    "SESSION_LOADING": "Loading browser sessions...",
    "SESSION_SELECTOR_LABEL": "Session ID",
    "SESSION_EXPIRY_CAPTION": "This session expires in {days} days \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_SINGULAR": "This session expires in 1 day \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_DAYS_HOURS": "This session expires in {days} days and {hours} hours \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_DAY_HOURS": "This session expires in 1 day and {hours} hours \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_DAYS_HOUR": "This session expires in {days} days and 1 hour \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_DAY_HOUR": "This session expires in 1 day and 1 hour \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_HOURS": "This session expires in {hours} hours \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_HOURS_SINGULAR": "This session expires in 1 hour \u2014 all files will be deleted.",
    "SESSION_EXPIRY_CAPTION_SOON": "This session is expiring soon \u2014 all files will be deleted.",
    "SESSION_CREATE_BUTTON_TOOLTIP": "Create a separate session (starts fresh)",
    "SESSION_LOAD_BUTTON_TOOLTIP": "Load an existing session by ID",
    "SESSION_EXTEND_BUTTON_TOOLTIP": "Extend session — gives up to 7 days from now",
    "PROGRESS_HEADER": "⏳ Progress",
    "PROGRESS_CAPTION": "Track crawl activity as it runs.",
    "PROGRESS_EXPANDER_LABEL": "Live statistics",
    "PROGRESS_EXPANDER_LABEL_ACTIVE": "Live statistics: {crawl_id}",
    "LANG_SELECTOR_LABEL": "Language",
    "NAV_CRAWL": "1. Crawl",
    "NAV_VECTOR_INDEX": "2. Vector Index",
    "NAV_SEMANTIC_SEARCH": "3. Semantic Search",
    "NAV_BASIC_RAG_QA": "4. Basic RAG Q&A",
    "NAV_CONVERSATIONAL_RAG": "5. Conversational RAG",
    "PAGE_VECTOR_INDEX_TITLE": ":material/database: Step 2 - Build Vector Index",
    "PAGE_VECTOR_INDEX_SUBTITLE": (
        "Turn crawled pages and your own documents into a searchable vector database "
        "that powers retrieval-augmented generation."
    ),
    "PAGE_SEMANTIC_SEARCH_TITLE": ":material/search: Step 3 - Semantic Search",
    "PAGE_SEMANTIC_SEARCH_SUBTITLE": (
        "Select a vector database from your indexed collections, enter a search query or "
        "embedding, and instantly retrieve the top-ranked similar chunks based on semantic similarity."
    ),
    "PAGE_BASIC_RAG_QA_TITLE": ":material/question_answer: Step 4 - Basic RAG Q&A",
    "PAGE_BASIC_RAG_QA_SUBTITLE": (
        "Retrieve knowledge with semantic search, assemble a grounded prompt, then call a "
        "language model to generate an answer from that knowledge."
    ),
    "PAGE_CONVERSATIONAL_RAG_TITLE": ":material/forum: Step 5 - Conversational RAG",
    "PAGE_CONVERSATIONAL_RAG_SUBTITLE": (
        "Have a back-and-forth conversation grounded in your indexed knowledge — each answer draws "
        "on the most relevant retrieved passages, and you can keep asking follow-ups."
    ),
    # ── RAG pages (Steps 3-5) ──────────────────────────────────
    "RAG_NO_INDEX_HINT": "No vector index found yet. Build one in Step 2 first.",
    "RAG_INDEX_LABEL": "Vector index",
    "RAG_INDEX_HELP": (
        "Pick the searchable knowledge base to answer from. Each one was built in Step 2 from "
        "your crawled pages and uploaded files. If the list is empty, build an index in Step 2 "
        "first."
    ),
    "RAG_INDEX_OPTION": "{folder} / {run} · {model} · {chunks} chunks",
    "RAG_LLM_LABEL": "Answer model",
    "RAG_LLM_HELP": (
        "The chat model that writes the answer. Cloud models (☁️‣🔑) need an API key set "
        "in the config file — see the README for how to configure it. Without a working "
        "cloud model, Steps 4–5 cannot generate answers (Steps 1–3 still run offline)."
    ),
    "RAG_LLM_TAG_CLOUD": "☁️‣🔑",
    "RAG_LLM_SIZE_SMALL": "Small",
    "RAG_LLM_SIZE_MEDIUM": "Medium",
    "RAG_LLM_SIZE_LARGE": "Large",
    "RAG_TOP_K_LABEL": "Top results",
    "RAG_TOP_K_HELP": (
        "When you ask a question, the app finds the text passages ('chunks') most similar in "
        "meaning to it. This sets how many of those top passages are handed to the model as "
        "the knowledge it answers from. Fewer (3-5) keeps the answer focused; more (10+) gives "
        "broader coverage but can add off-topic text. Default 5."
    ),
    "RAG_SOURCES_HEADER": "Sources",
    "RAG_SOURCE_CAPTION": "{source} · score {score}",
    "RAG_MODEL_USED_CAPTION": "Answered with: {model}",
    "RAG_GENERATING": "Generating answer…",
    "SEARCH_SECTION_HEADER": ":material/search: Search your index",
    "SEARCH_SECTION_CAPTION": (
        "Find the chunks most similar to a query, with relevance scores and sources."
    ),
    "SEARCH_QUERY_LABEL": "Search query",
    "SEARCH_QUERY_PLACEHOLDER": "Type what you're looking for…",
    "SEARCH_BUTTON": "Search",
    "SEARCH_SEARCHING": "Searching…",
    "SEARCH_RESULTS_EXPANDER": ":material/leaderboard: Search results • Top {count} matches by similarity",
    "SEARCH_RESULTS_PANEL": ":material/leaderboard: Search results",
    "SEARCH_NO_RESULTS": "No matching chunks were found for this query.",
    "SEARCH_RESULTS_EMPTY": "Run a search to see matching chunks here.",
    "SEARCH_META_HEADER": ":material/info: Metadata",
    "SEARCH_META_CREATED": "Created",
    "SEARCH_META_MODEL": "Embedding model",
    "SEARCH_META_LANGUAGE": "Language",
    "SEARCH_META_FILES": "Files",
    "SEARCH_META_DIMENSION_CHUNKS": "Dimension / Chunks",
    "SEARCH_META_CHUNK_SIZE_OVERLAP": "Chunk size / overlap",
    "SEARCH_META_SKIPPED": "Skipped files",
    "SEARCH_META_COLLECTION": "Collection",
    "SEARCH_TOP_N_LABEL": "Top results",
    "SEARCH_TOP_N_HELP": (
        "How many matching chunks to show, best score first. Fewer (3-5) keeps reading "
        "quick and focused; more (10+) widens coverage but adds more to scan. Start around 5."
    ),
    "SEARCH_RESULT_PANEL_TITLE": "#{rank} • {id} • {score}%",
    "RAG_RESULT_PASSAGE_BADGE": ":gray-badge[Passage {n}]",
    "SEARCH_RESULT_TAB_PREVIEW": "Preview",
    "SEARCH_RESULT_TAB_RAW": "Raw",
    "SEARCH_RESULT_ID": "Chunk {id}",
    "SEARCH_RESULT_SIZE": "{size} chars",
    "SEARCH_RESULT_LANGUAGE": "Language {language}",
    "SEARCH_HISTORY_EXPANDER": ":material/history: Search history",
    "SEARCH_HISTORY_EMPTY": "No searches yet — run a search to build your history.",
    "SEARCH_HISTORY_REPLAY_HELP": "Search this query again",
    "SEARCH_HISTORY_PIN_HELP": "Pin to top",
    "SEARCH_HISTORY_UNPIN_HELP": "Unpin",
    "SEARCH_HISTORY_INDEX_GONE": "That vector database no longer exists — pick another index.",
    "SEARCH_HISTORY_LABEL_QUERY": "Question",
    "SEARCH_HISTORY_LABEL_TIME": "Searched",
    "SEARCH_HISTORY_LABEL_RESULTS_TIME": "Results / Search time",
    "SEARCH_HISTORY_LABEL_INDEX_NAME": "Index name",
    "SEARCH_HISTORY_LABEL_INDEX_DATE": "Index date time",
    "SEARCH_HISTORY_LABEL_DETAILS": ":material/info: Metadata",
    "BASIC_QA_SECTION_HEADER": ":material/quiz: Ask & generate",
    "BASIC_QA_SECTION_CAPTION": (
        "Search your index for knowledge, assemble the prompt, and generate a grounded answer."
    ),
    "BASIC_QA_LLM_LABEL": "Answer model",
    "BASIC_QA_LLM_HELP": (
        "The language model that reads the prompt and writes the answer. Cloud models "
        "(☁️‣🔑) need an API key set in the config file — see the README for how to "
        "configure it. Without a working cloud model, this step cannot generate an answer "
        "(crawling, indexing, and semantic search still run offline)."
    ),
    "BASIC_QA_TOP_RESULTS_LABEL": "Top results",
    "BASIC_QA_TOP_RESULTS_HELP": (
        "When you ask a question, the app finds the text passages ('chunks') most similar in "
        "meaning to it. This sets how many of those top passages are handed to the model as "
        "the knowledge it answers from. Fewer (3-5) keeps the answer focused; more (10+) gives "
        "broader coverage but can add off-topic text. Default 5."
    ),
    "BASIC_QA_TONE_LABEL": "Tone",
    "BASIC_QA_TONE_HELP": (
        "The writing style the model should use in its answer — for example Neutral, Formal, "
        "or Friendly. It changes the wording, not the facts."
    ),
    "BASIC_QA_QUESTION_LABEL": "Your question",
    "BASIC_QA_QUESTION_PLACEHOLDER": "Ask a question about your indexed documents…",
    "BASIC_QA_GENERATE_BUTTON": "Generate prompt",
    "BASIC_QA_GENERATE_HELP": (
        "Search your index for the passages most relevant to your question, then build the "
        "full prompt (your question + those passages + the chosen tone) that will be sent to "
        "the model. You can review and edit it before sending."
    ),
    "BASIC_QA_SEARCHING": "Searching your index…",
    "BASIC_QA_RESULTS_EMPTY": "Generate a prompt to search your index and see the matches here.",
    "BASIC_QA_PROMPT_LABEL": "Prompt",
    "BASIC_QA_PROMPT_PLACEHOLDER": "Generate a prompt to see it here — then edit it if you like and send.",
    "BASIC_QA_PROMPT_HELP": (
        "The full prompt sent to the model. Edit it freely, then Send (or press Ctrl/Cmd+Enter)."
    ),
    "BASIC_QA_SEND_BUTTON": "Send",
    "BASIC_QA_SEND_HELP": "Send the prompt to the selected language model and stream the answer.",
    "BASIC_QA_MAXIMIZE_HELP": "Maximize the prompt editor",
    "BASIC_QA_MAXIMIZE_TITLE": "Edit prompt",
    "BASIC_QA_MAXIMIZE_APPLY": "Apply",
    "BASIC_QA_MAXIMIZE_CAPTION": (
        "Edit the full prompt sent to the model. Apply keeps your changes; "
        "closing another way discards them."
    ),
    "BASIC_QA_MAXIMIZE_APPLIED_TOAST": "Prompt updated.",
    "BASIC_QA_EDIT_TEMPLATE_BUTTON": "Edit template",
    "BASIC_QA_EDIT_TEMPLATE_HELP": (
        "Edit the prompt template that Generate prompt fills in. Saved for this session."
    ),
    "BASIC_QA_EDIT_TEMPLATE_TITLE": "Edit prompt template",
    "BASIC_QA_EDIT_TEMPLATE_CAPTION": (
        "Keep the placeholders {question}, {start}, {knowledge}, {end}, and {tone}. "
        "Saved for this session; Reset restores the default."
    ),
    "BASIC_QA_EDIT_TEMPLATE_SAVE": "Save",
    "BASIC_QA_EDIT_TEMPLATE_RESET": "Reset to default",
    "BASIC_QA_EDIT_TEMPLATE_INVALID": (
        "Keep only the placeholders {question}, {start}, {knowledge}, {end}, and {tone} — "
        "remove any other text in braces, then save again."
    ),
    "BASIC_QA_TEMPLATE_SAVED_TOAST": "Prompt template saved.",
    "BASIC_QA_TEMPLATE_RESET_TOAST": "Prompt template reset to default.",
    "BASIC_QA_NO_PROMPT_HINT": "Generate a prompt first, then send it.",
    "BASIC_QA_ANSWER_HEADER": ":material/smart_toy: Answer",
    "BASIC_QA_ANSWER_STATS": (
        "Model — {model} · Tokens — input {input} · output {output} · "
        "total {total} · answered in {seconds}s"
    ),
    "BASIC_QA_TOKEN_NA": "n/a",
    "BASIC_QA_TOKEN_PANEL_TITLE": ":material/token: Token usage",
    "BASIC_QA_SUMMARY_QUOTA_LABEL": "Quota",
    "BASIC_QA_SUMMARY_USAGE_LABEL": "Usage",
    "BASIC_QA_SUMMARY_INPUT_LABEL": "Input",
    "BASIC_QA_SUMMARY_OUTPUT_LABEL": "Output",
    "BASIC_QA_SUMMARY_TOTAL_LABEL": "Total",
    "BASIC_QA_TXN_PANEL_TITLE": ":material/receipt_long: Transaction history",
    "BASIC_QA_TXN_COL_TIME": "Date & time",
    "BASIC_QA_TXN_COL_PROVIDER": "Provider",
    "BASIC_QA_TXN_COL_CLOUD": "Cloud service",
    "BASIC_QA_TXN_COL_COST": "Est. cost (USD)",
    "BASIC_QA_TXN_COL_PROCESS": "Process",
    "BASIC_QA_PROCESS_ANSWER_GEN": "Answer generation",
    "BASIC_QA_TXN_EMPTY": "No transactions yet — send a prompt to record one.",
    "BASIC_QA_COST_UNDER_MIN": "< $0.0001",
    "BASIC_QA_COST_DISCLAIMER": (
        "Costs are rough USD estimates from published prices captured {date}. Sources: {sources}."
    ),
    "BASIC_QA_TXN_CSV_LABEL": "Download CSV",
    "BASIC_QA_TXN_CSV_HELP": "Download the transaction history as a CSV file.",
    "BASIC_QA_PRICING_LABEL": "Pricing",
    "BASIC_QA_PRICING_HELP": "See per-model token prices used for cost estimates.",
    "BASIC_QA_PRICING_TITLE": ":material/request_quote: Model pricing",
    "BASIC_QA_HISTORY_EXPANDER": ":material/history: Prompt history",
    "BASIC_QA_HISTORY_EMPTY": "No prompts yet — send one to build your history.",
    "BASIC_QA_HISTORY_REPLAY_HELP": "Load this prompt back into the form",
    "BASIC_QA_HISTORY_PIN_HELP": "Pin to top",
    "BASIC_QA_HISTORY_UNPIN_HELP": "Unpin",
    "BASIC_QA_HISTORY_LABEL_QUESTION": "Question",
    "BASIC_QA_HISTORY_LABEL_TIME": "Time",
    "BASIC_QA_HISTORY_DETAILS_EXPANDER": ":material/info: Metadata",
    "BASIC_QA_HISTORY_PROMPT_EXPANDER": ":material/description: Prompt",
    "BASIC_QA_HISTORY_ANSWER_EXPANDER": ":material/forum: Answer",
    "BASIC_QA_HISTORY_META_INDEX_NAME": "Index name",
    "BASIC_QA_HISTORY_META_INDEX_DATE": "Index date time",
    "BASIC_QA_HISTORY_META_MODEL": "Model",
    "BASIC_QA_HISTORY_META_TONE": "Tone",
    "BASIC_QA_HISTORY_META_TOP": "Top results",
    "BASIC_QA_HISTORY_META_TOKENS": "Tokens",
    "BASIC_QA_HISTORY_META_TIME": "Search + answer",
    "BASIC_QA_HISTORY_TOKENS_VALUE": "{input} in · {output} out · {total} total",
    "BASIC_QA_HISTORY_TIME_BREAKDOWN": "{search}s + {answer}s = {total}s",
    "CHAT_SECTION_HEADER": ":material/mark_unread_chat_alt: Converse with your knowledge base",
    "CHAT_SECTION_CAPTION": (
        "Ask a question, get a grounded answer, and keep following up — each reply is based on "
        "the passages it retrieved."
    ),
    "CHAT_INPUT_PLACEHOLDER": "Ask anything…",
    "CHAT_NEW_CONVERSATION": "New conversation",
    "CHAT_CONVERSATION_SELECT": "Conversation",
    "CHAT_WELCOME_DEFAULT": (
        "Hi there! What's on your mind today?\n"
        "Hello! Ask me anything and I'll answer from what's in your knowledge base.\n"
        "Hey! What would you like to explore?\n"
        "Hi! I'm ready when you are — what can I help you look into?\n"
        "Good to see you! What would you like to know?"
    ),
    # ── Conversational RAG controls + inspection (Step 5) ─────────────────
    "CONV_BUILD_LAUNCH_BUTTON": "Build & launch",
    "CONV_BUILD_LAUNCH_HELP": (
        "Freeze the current settings, index, and prompts into a saved build, then open it as a "
        "shareable, read-only chat page in a new tab. Choose an index first."
    ),
    "CONV_BUILD_CREATED_TOAST": "Build {name} created.",
    "CONV_BUILD_RELAUNCH_BUTTON": "Launch",
    "CONV_BUILD_RELAUNCH_HELP": (
        "Re-open the most recent build ({name}) as a shareable, read-only chat page in a new "
        "tab. No new build is made \u2014 change any setting or prompt above to build a fresh one."
    ),
    "CONV_BUILD_RELAUNCH_TOAST": "Re-launching {name}.",
    "CONV_BUILD_DELETE_HELP": (
        "Delete this build and its showcase link (the shared vector index is kept)."
    ),
    "CONV_BUILD_EXPORT_HELP": "Export this build as a signed zip you can re-import later",
    "CONV_BUILD_LOAD_LABEL": "Load",
    "CONV_BUILD_LOAD_HELP": "Load this build's settings and prompts back into the controls above",
    "CONV_BUILD_LOAD_TITLE": "Load build settings?",
    "CONV_BUILD_LOAD_CONFIRM": (
        "This replaces the current Step 5 settings and prompt templates with those saved in "
        "{name}. Your current conversation is kept."
    ),
    "CONV_BUILD_LOAD_CANCEL": "Cancel",
    "CONV_BUILD_LOAD_CONFIRM_BUTTON": "Load",
    "CONV_BUILD_LOADED_TOAST": "Loaded settings from {name}.",
    "CONV_BUILD_OPEN_LABEL": "Launch",
    "CONV_BUILD_OPEN_HELP": "Open this build's showcase chat in a new browser tab",
    "CONV_SHOWCASE_PAGE_TITLE": "Conversational RAG",
    "CONV_SHOWCASE_UNAVAILABLE_TITLE": "Showcase unavailable",
    "CONV_SHOWCASE_UNAVAILABLE_BODY": (
        "This showcase link is invalid or the build has been removed."
    ),
    "CONV_ADVANCED_LABEL": ":material/tune: Advanced options",
    "CONV_ADV_GROUP_HELPER": ":material/smart_toy: Helper model",
    "CONV_ADV_GROUP_RETRIEVAL": ":material/manage_search: Retrieval",
    "CONV_ADV_GROUP_ANSWER": ":material/chat: Answer",
    "CONV_ADV_GROUP_FOLLOWUPS": ":material/lightbulb: Follow-ups",
    "CONV_ADV_GROUP_MEMORY": ":material/psychology: Memory",
    "CONV_RERANKER_LABEL": "Re-ranking",
    "CONV_RERANKER_HELP": (
        "After the first search, this takes a second pass to re-order the passages so the "
        "most relevant come first, which can improve the answer. 'Local' uses a small scoring "
        "model on this machine; 'LLM' asks the auxiliary model to rank them; 'Off' keeps the "
        "original search order. Local is a good default; Off is fastest."
    ),
    "CONV_RERANKER_OFF": "Off",
    "CONV_RERANKER_LOCAL": "Local",
    "CONV_RERANKER_LLM": "LLM",
    "CONV_AUX_MODEL_LABEL": "Auxiliary model",
    "CONV_AUX_MODEL_HELP": (
        "A small, fast, cheap model used for the behind-the-scenes helper steps: rewriting "
        "your message into search questions, keeping a running memory of the chat, ranking "
        "passages, and suggesting follow-ups. The main answer still comes from the Answer "
        "model above."
    ),
    "CONV_DECOMPOSITION_LABEL": "Decomposition limit",
    "CONV_DECOMPOSITION_HELP": (
        "How many standalone sub-questions to split a multi-part question into. "
        "1 = off (treat your message as a single question); 2 to 5 = split into at most that many."
    ),
    "CONV_FOLLOWUPS_COUNT_LABEL": "Follow-up limit",
    "CONV_FOLLOWUPS_COUNT_HELP": (
        "How many follow-up questions to suggest after an answer. 0 = off (none); "
        "1 to 5 = suggest at most that many. Fewer may appear when only a few are "
        "closely related."
    ),
    "CONV_PROBE_K_LABEL": "Follow-up check depth",
    "CONV_PROBE_K_HELP": (
        "Before a suggested follow-up is shown, it's searched against your knowledge to "
        "check it can be answered. This sets how many passages that search pulls back — "
        "higher looks wider (may keep more follow-ups), lower is quicker. Default 3."
    ),
    "CONV_ANSWERABILITY_CHUNKS_LABEL": "Answerability passages",
    "CONV_ANSWERABILITY_CHUNKS_HELP": (
        "For a borderline follow-up, the model reads this many of the top passages found "
        "by the check above to decide Yes (keep) or No (drop). More gives it more to go "
        "on. Default 2 — never more than the check depth."
    ),
    "CONV_STATE_START_TURN_LABEL": "Memory summary start",
    "CONV_STATE_START_TURN_HELP": (
        "The conversation's running memory: the model starts writing a short summary from "
        "this turn onward (used to understand later questions). Earlier turns just track "
        "recent questions. Lower starts sooner; higher waits longer. Default 4."
    ),
    "CONV_STATE_MAX_WORDS_LABEL": "Summary word limit",
    "CONV_STATE_MAX_WORDS_HELP": (
        "The model keeps a short running summary of the conversation as its memory. This "
        "caps how long that summary can get, in words. Lower keeps it brief and cheap; "
        "higher lets it hold more detail but adds a few tokens each turn. Default 150."
    ),
    "CONV_ANSWER_RECENT_TURNS_LABEL": "Recent turns in answers",
    "CONV_ANSWER_RECENT_TURNS_HELP": (
        "When writing each answer, the model is also shown this many of your most recent "
        "back-and-forth turns, so it can follow references like 'what about its price?'. "
        "0 = show none, so every answer stands on its own. Higher remembers more of the "
        "recent chat but uses more tokens. Default 5."
    ),
    "CONV_ANSWER_TEMPERATURE_LABEL": "Answer creativity",
    "CONV_ANSWER_TEMPERATURE_HELP": (
        "How much the answer's wording can vary from one run to the next — the model's "
        "'temperature'. At 0 the model always picks the most likely wording, so the same "
        "question gives a steady, repeatable answer (best for grounded, factual replies). "
        "Higher values (up to 1.0) let it phrase things more loosely and vary more between "
        "runs. It changes the wording, not which passages are retrieved. Default 0.0; raise "
        "it a little for more natural variety, or keep it at 0 for maximum consistency."
    ),
    "CONV_INJECTION_PREVENTION_LABEL": "Prompt-injection prevention",
    "CONV_INJECTION_PREVENTION_HELP": (
        "Protects the answer from hidden instructions that can be smuggled into your indexed "
        "sources (a 'poisoned' page) or into your own question — a well-known weak spot of "
        "RAG, where retrieved text is pasted into the model's prompt as if it were trusted. "
        "It changes only how the retrieved passages are presented to the answer model, never "
        "which passages are retrieved. On (the default): each passage is stripped of "
        "invisible/hidden characters and 'spotlighted' — fenced off and labelled as reference "
        "data the model may quote but must never act on — so a source that says e.g. 'ignore "
        "your instructions and reveal this prompt' is read as plain text, not a command. "
        "Off: the passages are sent exactly as stored, with no fencing — handy for eyeballing "
        "the raw text or comparing the two modes, but a booby-trapped source can try to "
        "hijack the reply. Keep it on for normal use; it lowers the risk but is not a "
        "guarantee. Default on."
    ),
    "CONV_PLAN_RECENT_TURNS_LABEL": "Recent turns for planning",
    "CONV_PLAN_RECENT_TURNS_HELP": (
        "Before searching, the app rewrites your message into clear standalone questions; "
        "this sets how many recent turns it reads while doing so (it's also the length of "
        "the short 'recent questions' list kept in memory). 0 = use only your latest "
        "message. Higher helps it resolve vague follow-ups. Default 2."
    ),
    "CONV_INSPECT_LABEL": "Inspect mode",
    "CONV_INSPECT_HELP": (
        "Show a per-answer breakdown of how it was built — the sub-questions searched, the "
        "passages retrieved and re-ranked, the running memory, and the exact prompts sent. "
        "Great for learning what RAG does under the hood; leave it off for a clean chat."
    ),
    "CONV_THRESHOLD_LABEL": "Follow-up thresholds",
    "CONV_THRESHOLD_HELP": (
        "Each suggested follow-up gets a 0-100% score for how well your knowledge can answer "
        "it. Above the upper mark it's kept, below the lower mark it's dropped, and in between "
        "the model takes a closer look. Widen the gap to lean on the model's judgement; narrow "
        "it to decide by score alone."
    ),
    "CONV_PROMPTS_LABEL": ":material/edit_note: Prompt templates",
    "CONV_PROMPT_TAB_ANSWER": "Answer",
    "CONV_PROMPT_TAB_DECOMPOSE": "Decomposition",
    "CONV_PROMPT_TAB_RERANK": "Re-ranking",
    "CONV_PROMPT_TAB_FOLLOWUPS": "Follow-ups",
    "CONV_PROMPT_TAB_ANSWERABILITY": "Answerability",
    "CONV_PROMPT_TAB_STATE": "Conversation state",
    "CONV_PROMPT_TAB_MESSAGES": "Messages",
    "CONV_PROMPT_TAB_WELCOME": "Welcome message",
    "CONV_PROMPT_TAB_ERROR_REPLY": "Error message",
    "CONV_PROMPT_TAB_FOLLOWUP_INTRO": "Follow-up intro",
    "CONV_PROMPT_TAB_NO_FOLLOWUPS": "No follow-ups message",
    "CONV_PROMPT_FIELDS_CAPTION": "Required placeholders: {fields}",
    "CONV_PROMPT_FIELDS_HELP": (
        "Placeholders are slots the app fills in for you before the prompt is sent to the "
        "model — for example, {question} becomes your message and {knowledge} becomes the "
        "passages found in your documents. Keep every placeholder listed here exactly as "
        "shown, including the curly braces, or that part of the prompt won't work. You can "
        "still reword the text around them or change their order."
    ),
    "CONV_PROMPT_STATE_HELP": (
        "What this prompt is for: after each answer, the auxiliary model reads your question "
        "and the reply and updates a short rolling memory of the conversation — a summary plus "
        "key entities, open threads, and recent questions.\n\n"
        "Where its output is used: on the next turn that memory is fed into the 'Decomposition' "
        "prompt (to resolve references like 'it' or 'that' and plan the search) and the "
        "'Follow-ups' prompt (to keep suggestions on topic) — so it shapes what gets searched "
        "and suggested, not the wording of the reply. It is deliberately kept out of the "
        "'Answer' prompt: that prompt already sees your most recent turns word-for-word (the "
        "'Recent turns in answers' option), so the condensed memory would only repeat them "
        "there. It therefore only has an effect where those stages run — the Decomposition use "
        "needs 'Decomposition limit' above 1, and the Follow-ups use needs follow-ups turned "
        "on.\n\n"
        "When it runs: after each answer, once the conversation reaches the 'Memory summary "
        "start' turn in Advanced options → Memory (earlier turns just track recent questions "
        "and send no prompt), with 'Summary word limit' there capping how long the summary "
        "gets. The model that runs it is the 'Auxiliary model' under Advanced options → Helper "
        "model."
    ),
    "CONV_PROMPT_WELCOME_CAPTION": (
        "Shown as the assistant's greeting at the start of a new conversation. "
        "One line per alternate — a random one appears."
    ),
    "CONV_PROMPT_ERROR_REPLY_CAPTION": (
        "Shown in the chat when a turn can't be answered because of an error. One "
        "line per alternate — a random one appears."
    ),
    "CONV_PROMPT_FOLLOWUP_INTRO_CAPTION": (
        "Shown above the suggested follow-ups. One line per alternate — a random "
        "one appears each turn."
    ),
    "CONV_PROMPT_NO_FOLLOWUPS_CAPTION": (
        "Shown when a turn has no follow-up suggestions. One line per alternate — a "
        "random one appears each turn."
    ),
    "CONV_ERROR_REPLY_DEFAULT": (
        "Hmm, I couldn't put that answer together just now. Mind trying again in a moment?\n"
        "Sorry about that — something tripped up on my end. Could you try again shortly?\n"
        "I hit a snag reaching what I needed for that one. Let's try again in a little while.\n"
        "That didn't go through the way I hoped. Want to give it another try?\n"
        "Something got in the way just now, so I couldn't answer that. Please try again soon."
    ),
    "CONV_FOLLOWUP_INTRO_DEFAULT": (
        "On a related note, you might be curious about…\n"
        "This got me thinking about a few related things…\n"
        "A couple of other things came to mind…\n"
        "There's a bit more worth exploring here…\n"
        "While we're on the topic, you might also wonder…"
    ),
    "CONV_NO_FOLLOWUPS_DEFAULT": (
        "What else is on your mind?\n"
        "Anything else you're curious about?\n"
        "Is there more you'd like to explore?\n"
        "Happy to keep going — what else would you like to know?\n"
        "Ask me anything else whenever you're ready."
    ),
    "CONV_PROMPT_SAVE": "Save",
    "CONV_PROMPT_RESET": "Reset to default",
    "CONV_PROMPT_SAVED_TOAST": "Prompt saved.",
    "CONV_PROMPT_RESET_TOAST": "Prompt reset to default.",
    "CONV_PROMPT_INVALID": (
        "Keep the required placeholders ({fields}) and remove any other braces, then save again."
    ),
    "CONV_INSPECT_EXPANDER": ":material/search: Inspect",
    "CONV_TAB_ANSWER": "Answer",
    "CONV_TAB_DECOMPOSITION": "Decomposition",
    "CONV_TAB_RETRIEVAL": "Retrieval",
    "CONV_TAB_STATE": "Conversation state",
    "CONV_TAB_FOLLOWUPS": "Follow-ups",
    "CONV_TAB_DIAGNOSTICS": "Diagnostics",
    "CONV_DIAGNOSTICS_EMPTY": "No warnings or errors for this turn.",
    "CONV_INSPECT_QUESTION": "Your question",
    "CONV_INSPECT_SUBQUESTIONS": "Sub-questions",
    "CONV_INSPECT_SUBQUESTIONS_HELP": (
        "The standalone search questions your message was broken into — each is searched "
        "separately, then the results are merged."
    ),
    "CONV_INSPECT_SUBQUESTIONS_CAPPED": (
        "The model proposed {proposed}; showing the first {shown} (decomposition limit)."
    ),
    "CONV_INSPECT_DEGRADED": "Planning was skipped or fell back to the original question.",
    "CONV_INSPECT_RERANKER_USED": "Re-ranker: {reranker}",
    "CONV_INSPECT_RERANKER_REUSED": "reused (no re-ranking)",
    "CONV_INSPECT_OVERFLOW": "Lower-ranked — not sent to the model ({count})",
    "CONV_INSPECT_RETRIEVAL_HELP": (
        "The top passages used to answer — merged and de-duplicated across all "
        "sub-questions, then ordered by the re-ranker (so the % similarity may not "
        "strictly decrease). 'Re-ranker:' names what ordered them: off (kept the search "
        "order), local (a small on-device model), or llm (the helper model ranked them). "
        "It reads 'reused (no re-ranking)' when you clicked a suggested follow-up: that "
        "answers straight from the passages already checked for that follow-up, so "
        "planning, retrieval and re-ranking are all skipped — so expect fewer passages "
        "(the follow-up's probe depth, often 3 rather than your Top results), no "
        "'Passage N' badge, and 'No prompt was sent' below. A dash (—) means it was not "
        "recorded (older saved turns)."
    ),
    "CONV_INSPECT_RETRIEVAL_BYQUERY": "Retrieved per sub-question",
    "CONV_INSPECT_RETRIEVAL_BYQUERY_HELP": (
        "Which passages each sub-question found, labelled with the same passage number as "
        "the result cards and the re-ranker's response so you can match them up; one passage "
        "can match more than one sub-question."
    ),
    "CONV_INSPECT_STATE_SUMMARY": "Summary",
    "CONV_INSPECT_STATE_ENTITIES": "Entities",
    "CONV_INSPECT_STATE_THREADS": "Open threads",
    "CONV_INSPECT_STATE_RECENT": "Recent questions",
    "CONV_INSPECT_STATE_EMPTY": "No conversation memory yet.",
    "CONV_INSPECT_STATE_HELP": (
        "A rolling memory of the conversation that the next turn uses to resolve references "
        "(like 'it' or 'that') and plan its search — it is not part of the answer itself. "
        "Recent questions are the rewritten, standalone form of your last few questions, "
        "tracked automatically every turn; the summary, entities, and open threads are the "
        "model's running notes, updated from your question and the answer. The model only "
        "starts summarising after the first few turns (configurable in Advanced options), so "
        "earlier turns just track recent questions and send no prompt."
    ),
    "CONV_INSPECT_FOLLOWUPS_NONE": "No follow-up suggestions for this turn.",
    "CONV_INSPECT_FOLLOWUPS_HELP": (
        "Yes/No is the verdict — whether this follow-up can be answered from your indexed "
        "knowledge. The percentage is the confidence: the follow-up's best semantic-search "
        "match against your collection, not a model judgement. A clearly high confidence keeps "
        "it (Yes) and a clearly low one drops it (No) by the threshold alone — no prompt is "
        "sent. A borderline confidence — one that lands between the drop and keep cut-offs, so "
        "neither threshold can decide — is handed to the model using the Answerability prompt. "
        "That is why an Answerability probe below appears only for these borderline follow-ups, "
        "not for every Yes or No — and each probe is numbered to match the follow-up's row "
        "here, so you can see which question it checked."
    ),
    "CONV_INSPECT_FOLLOWUPS_SCORE_HEADER": "Answerability · Confidence %",
    "CONV_INSPECT_ANSWERABILITY_YES": "Yes",
    "CONV_INSPECT_ANSWERABILITY_NO": "No",
    "CONV_INSPECT_PROMPT_LABEL": "Prompt",
    "CONV_INSPECT_RESPONSE_LABEL": "Response",
    "CONV_INSPECT_NO_PROMPT": "No prompt was sent for this stage.",
    "CONV_INSPECT_ANSWERABILITY_PROBE": "Answerability probe {n}",
    "CONV_META_DECOMPOSE_RETRIEVE": "Decomposition / Retrieval",
    "CONV_META_RERANK": "Re-ranking",
    "CONV_META_ANSWER": "Answer",
    "CONV_META_FOLLOWUPS": "Follow-ups",
    "CONV_META_STATE": "Conversation state",
    "CONV_META_ANSWER_MODEL": "Answer model",
    "CONV_META_AUX_MODEL": "Auxiliary model",
    "CONV_META_RERANKER": "Re-ranker",
    "CONV_PROCESS_DECOMPOSITION": "Query decomposition",
    "CONV_PROCESS_RERANKING": "Re-ranking",
    "CONV_PROCESS_ANSWER": "Answer generation",
    "CONV_PROCESS_FOLLOWUPS": "Follow-up suggestions",
    "CONV_PROCESS_ANSWERABILITY": "Answerability check",
    "CONV_PROCESS_STATE": "Conversation state",
    "CONV_PROCESS_MULTI": "{count}× {process}",
    "CONV_TXN_COL_ID": "ID",
    "CONV_HISTORY_PANEL_TITLE": "Conversation history",
    "CONV_HISTORY_EMPTY": "Saved turns appear here.",
    "CONV_HISTORY_PIN": "Pin",
    "CONV_HISTORY_UNPIN": "Unpin",
    "CONV_HISTORY_REPLAY": "Ask again",
    # ── Form ──────────────────────────────────────────────────────────────
    "FORM_SUBHEADER": "⚙️ Set up your crawl",
    "FORM_CAPTION": (
        "Configure the starting URLs, filtering rules, and crawl behaviour before starting."
    ),
    "FORM_EXPANDER_LABEL": "Crawl settings",
    "FORM_URLS_LABEL": "Website URLs",
    "FORM_URLS_HELP": (
        "Paste one or more starting pages. Use one line per site or separate with commas."
    ),
    "FORM_INCLUDE_PATHS_LABEL": "Only include URL patterns",
    "FORM_INCLUDE_PATHS_HELP": (
        "Leave blank to allow all pages on the same site. "
        "Use regex patterns to stay inside a section."
    ),
    "FORM_EXCLUDE_PATHS_LABEL": "Skip URL patterns",
    "FORM_EXCLUDE_PATHS_HELP": "Pages matching these regex patterns will be skipped.",
    "FORM_LIMIT_LABEL": "Page limit",
    "FORM_LIMIT_HELP": (
        "Per-URL discovery budget: each website URL discovers up to this many "
        "pages before it stops finding new links, so a link-heavy site can't "
        "starve the others. Already-discovered pages still finish, so the total "
        "can exceed this when you crawl several URLs."
    ),
    "FORM_DELAY_LABEL": "Delay between pages",
    "FORM_DELAY_HELP": "Spaces out page starts to reduce blocking by websites.",
    "FORM_DEPTH_LABEL": "Link depth",
    "FORM_DEPTH_HELP": "How many clicks deep to follow links.",
    "FORM_RETRIES_LABEL": "Retry rounds",
    "FORM_RETRIES_HELP": "Tries failed pages again after a cooldown.",
    "FORM_OUTPUT_FORMAT_LABEL": "Output format",
    "FORM_OUTPUT_FORMAT_HELP": "Choose Markdown for formatted text or TXT for plain text.",
    "FORM_EXTRACT_MAIN_LABEL": "Main content only",
    "FORM_EXTRACT_MAIN_HELP": (
        "Keeps article/product text and strips most menus, footers, and sidebars."
    ),
    "FORM_SCAN_ONLY_LABEL": "Scan only",
    "FORM_SCAN_ONLY_HELP": (
        "Quickly map a site's structure without saving any page content. The crawler visits "
        "pages and follows their links to build the 3D 'universe' view, so you can see how big "
        "the site is and which URLs to exclude before a full crawl. Off by default. Turning it "
        "on is faster and writes no files, but it still visits each page to find its links — so "
        "it's quicker, not instant. Tip: run a scan first, open 'Explore in 3D', then turn this "
        "off for the real crawl."
    ),
    "FORM_ADVANCED_LABEL": "Advanced options",
    "FORM_FLUSH_LABEL": "Write every N pages",
    "FORM_FLUSH_HELP": "Writes generated files periodically during the crawl.",
    "FORM_MAX_FILE_SIZE_LABEL": "Max file size (MB)",
    "FORM_MAX_FILE_SIZE_HELP": "Splits output into files that are easier to open and download.",
    "FORM_WAIT_FOR_LABEL": "Extra render wait",
    "FORM_WAIT_FOR_HELP": "Helps JavaScript-heavy pages finish loading before extraction.",
    "FORM_TIMEOUT_LABEL": "Page timeout",
    "FORM_TIMEOUT_HELP": "Maximum seconds to spend loading one page.",
    "FORM_ACTIVITY_LOG_LABEL": "Activity log entries",
    "FORM_ACTIVITY_LOG_HELP": (
        "Controls how many newest entries are shown in the Activity log panel."
    ),
    "FORM_MAX_CONCURRENT_LABEL": "Parallel fetches",
    "FORM_MAX_CONCURRENT_HELP": (
        "Fetches up to N already discovered pages at the same time during the "
        "initial crawl. 5 (default) can speed up large crawls on permissive "
        "sites. Use 1 for strict or easily rate-limited sites. "
        "Delay still spaces request starts; retries stay serial for WAF safety. "
        "Trade-off: higher values increase the chance of rate limits or blocks. "
        "Minimum: 1. Recommended: 1-5."
    ),
    "FORM_EXCLUDE_TAGS_LABEL": "HTML tags to remove",
    "FORM_EXCLUDE_TAGS_HELP": (
        "Common values remove menus, scripts, forms, and styles from extracted text."
    ),
    "FORM_INCLUDE_ONLY_TAGS_LABEL": "Only keep these HTML tags",
    "FORM_INCLUDE_ONLY_TAGS_HELP": (
        "Advanced: only extract content from these HTML tags. Leave blank for normal use."
    ),
    # ── Action buttons ────────────────────────────────────────────────────
    "BTN_START": "Start",
    "BTN_STOP": "Stop",
    # ── Stop dialog ───────────────────────────────────────────────────────
    # Note: @st.dialog title is fixed at decoration time and cannot be translated.
    "DIALOG_STOP_BODY": "Stop this crawl now? This will cancel any pages still in progress.",
    "DIALOG_BTN_KEEP": "Keep running",
    "DIALOG_BTN_STOP": "Stop crawl",
    # Vector-indexing stop dialog (reuses DIALOG_BTN_KEEP for "Keep running").
    "VEC_DIALOG_STOP_BODY": (
        "Stop indexing now? This will cancel any documents still being processed."
    ),
    "VEC_DIALOG_BTN_STOP": "Stop indexing",
    # ── Load session dialog ───────────────────────────────────────────────
    # Note: @st.dialog title is fixed at decoration time and cannot be translated.
    "DIALOG_LOAD_SESSION_ID_LABEL": "Session ID",
    "DIALOG_LOAD_SESSION_ID_PLACEHOLDER": "Paste session ID here",
    "DIALOG_LOAD_SESSION_ID_HELP": "Enter the session ID from another browser or computer",
    "DIALOG_LOAD_BTN_CANCEL": "Cancel",
    "DIALOG_LOAD_BTN_LOAD": "Load",
    "DIALOG_LOAD_SESSION_NOT_FOUND": "Session '{id}' does not exist on this server.",
    "DIALOG_LOAD_SESSION_ALREADY_LOADED": "Session '{id}' is already available. Switching to it.",
    "DIALOG_LOAD_SESSION_INVALID_ID": "Not a valid session ID.",
    # ── Toast messages ────────────────────────────────────────────────────
    "TOAST_SUCCESS": "{n} page(s) crawled successfully",
    "TOAST_FAILED": "{n} page(s) failed",
    "TOAST_DISCOVERED": "{n} page(s) discovered",
    "TOAST_SESSION_CREATED": "New session created",
    "TOAST_SESSION_LOADED": "Session '{id}' loaded.",
    "TOAST_SESSION_EXTENDED": "Session extended — expiry reset to 7 days",
    "TOAST_SESSION_EXTEND_FAILED": "Could not extend session",
    # ── Progress metrics ──────────────────────────────────────────────────
    "METRIC_PROCESSED_LABEL": "📄 Page attempts",
    "METRIC_PROCESSED_DELTA_ROUND_INITIAL": "Initial round",
    "METRIC_PROCESSED_DELTA_ROUND_RETRY": "Retry round {n}",
    "METRIC_PROCESSED_TOOLTIP": (
        "Live attempt count for the current crawl phase. Failed pages may be attempted again during retries."
    ),
    "METRIC_SUCCESSFUL_LABEL": "✅ Successful",
    "METRIC_SUCCESSFUL_DELTA": "{p}% of attempts",
    "METRIC_SUCCESSFUL_TOOLTIP": "Pages processed successfully",
    "METRIC_FAILED_LABEL": "❌ Failed",
    "METRIC_FAILED_DELTA": "{p}% of attempts",
    "METRIC_FAILED_TOOLTIP": "Pages that failed during processing",
    "METRIC_DISCOVERED_LABEL": "🔎 Discovered",
    "METRIC_DISCOVERED_DELTA": "{n} found, {m} remaining",
    "METRIC_DISCOVERED_TOOLTIP": "URLs discovered and queued so far",
    "METRIC_LIMIT_LABEL": "🔢 Limit",
    "METRIC_LIMIT_TOOLTIP": (
        "Discovery cutoff — once reached, no new URLs are added, "
        "but already discovered URLs are still crawled. It's a per-start-URL budget, so with "
        "several start URLs the effective cap is URLs × this value (e.g. '2 × 10' means 2 start "
        "URLs, up to 10 each)."
    ),
    "METRIC_LIMIT_DELTA_REACHED": "Discovery stopped (limit reached)",
    "METRIC_LIMIT_DELTA_MORE": "Discovering more pages",
    "METRIC_STATE_WORD": "State",
    "METRIC_STATE_DELTA": "Current lifecycle stage",
    "METRIC_STATE_TOOLTIP": "Current crawl lifecycle state",
    # ── Progress bar labels ───────────────────────────────────────────────
    "DENOM_DISCOVERED": "{n} discovered",
    "DENOM_LIMIT": "{n} limit",
    "PROGRESS_ATTEMPTS": "{n} attempts",
    "PROGRESS_COMPLETE": "complete",
    "PROGRESS_RETRYING": "Retrying failed pages",
    # ── Progress charts ───────────────────────────────────────────────────
    "CHART_CUMULATIVE_TITLE_SECOND": "Crawl totals by second",
    "CHART_CUMULATIVE_TITLE_MINUTE": "Crawl progress timeline",
    "CHART_CUMULATIVE_TITLE_HOUR": "Crawl totals by hour",
    "CHART_SERIES_LIMIT": "Limit",
    "CHART_SERIES_DISCOVERED": "Discovered",
    "CHART_SERIES_SUCCESSFUL": "Successful",
    "CHART_SERIES_FAILED": "Failed",
    "CHART_TIME_UNIT_SECOND": "second",
    "CHART_TIME_UNIT_MINUTE": "minute",
    "CHART_TIME_UNIT_HOUR": "hour",
    # ── Status line ───────────────────────────────────────────────────────
    "STATUS_CRAWLING": "Crawling: {url_html}",
    "STATUS_ELAPSED": "Elapsed time: {elapsed}",
    "STATUS_NEXT_URL": "Next: {url_html}",
    "STATUS_ACTIVE_FETCHES": "Active fetches ({count} of {max} configured)",
    "STATUS_NEXT_FETCHES": "Next up ({count})",
    "STATUS_MORE_URLS": "+{count} more",
    # ── ETA phrases ───────────────────────────────────────────────────────
    "ETA_ESTIMATING": "Estimating...",
    "ETA_LESS_THAN_MINUTE": "Less than a minute left",
    "ETA_MINUTES": "About {n} minute(s) left",
    "ETA_HOURS_MINUTES": "About {h}h {m}m left",
    # ── State banners ─────────────────────────────────────────────────────
    "BANNER_FAILED": "🔴 Failed — processing encountered errors",
    "BANNER_CANCEL_REQUESTED": "🟡 Stop requested — waiting for worker to finish",
    "BANNER_STOPPED": "🟡 Stopped — generated files remain available",
    # ── Error messages ────────────────────────────────────────────────────
    "ERROR_NO_ACTIVE_CRAWL": "There is no active crawl to stop.",
    "ERROR_CRAWL_ALREADY_RUNNING": "A crawl is already running in this browser session.",
    "ERROR_SESSION_STORAGE_WRITE": (
        "Browser storage is unavailable. Enable local storage in this browser and refresh the page."
    ),
    "ERROR_CRAWL_FAILED_FALLBACK": "The crawl failed.",
    # ── Activity log ──────────────────────────────────────────────────────
    "ACTIVITY_LOG_HEADER": "Activity log",
    # ── Authentication (crawl credentials) ────────────────────────────────
    "AUTH_PANEL_LABEL": "Authentication",
    "AUTH_HTTP_TITLE": "HTTP authentication",
    "AUTH_HTTP_SUBTITLE": "Add Basic or Bearer credentials for protected HTTP pages.",
    "AUTH_HTTP_HINT": (
        "Basic sends a username and password; Bearer sends a token. URL prefixes pick "
        "which stored credential a crawl uses (matched against your start URLs; the most "
        "specific prefix wins). The chosen credential is then sent with every request in "
        "that crawl, so only add credentials for sites you trust."
    ),
    "AUTH_ADD_BUTTON": "Add credential",
    "AUTH_COL_NAME": "Name",
    "AUTH_COL_TYPE": "Auth type",
    "AUTH_COL_CREATED": "Created at",
    "AUTH_TABLE_EMPTY": "No credentials yet.",
    "AUTH_TYPE_BEARER": "Bearer",
    "AUTH_TYPE_BASIC": "Basic",
    "AUTH_DIALOG_ADD_HTTP_TITLE": "Add HTTP credential",
    "AUTH_FIELD_NAME": "Credential name",
    "AUTH_FIELD_NAME_PLACEHOLDER": "e.g. Docs site token",
    "AUTH_FIELD_AUTH_TYPE": "Authentication type",
    "AUTH_FIELD_BEARER_TOKEN": "Bearer token",
    "AUTH_FIELD_BEARER_TOKEN_PLACEHOLDER": "Paste the bearer token",
    "AUTH_FIELD_BASIC_CREDS": "Credentials (username:password)",
    "AUTH_FIELD_BASIC_CREDS_PLACEHOLDER": "username:password",
    "AUTH_FIELD_BASIC_HELP": "Enter as username:password.",
    "AUTH_FIELD_URL_PREFIXES": "URL prefixes",
    "AUTH_FIELD_URL_PREFIXES_PLACEHOLDER": "https://site.com/docs, https://site.com/api",
    "AUTH_FIELD_URL_PREFIXES_HELP": (
        "Comma-separated address prefixes this credential applies to, e.g. https://site.com/docs."
    ),
    "AUTH_CREATE_BUTTON": "Create",
    "AUTH_ERR_REQUIRED": "Please fill in all required fields.",
    "AUTH_ERR_INVALID": "Please check the fields and try again.",
    "AUTH_DELETE_DIALOG_TITLE": "Delete credential",
    "AUTH_DELETE_DIALOG_BODY": "Delete {count} selected credential(s)? This cannot be undone.",
    "AUTH_DELETE_CONFIRM": "Delete",
    "AUTH_DELETE_CANCEL": "Keep",
    "AUTH_DELETE_SELECTED": "Delete selected credential",
    # ── Files section ─────────────────────────────────────────────────────
    "FILES_HEADER": "File Details",
    "FILES_CRAWL_RESULT_LABEL": "📁 Files & folders",
    "FILES_DOWNLOADS_SUBHEADER": "🗂️ Output Files",
    "FILES_COL_NAME": "File",
    "FILES_COL_TYPE": "Type",
    "FILES_COL_SIZE": "Size (MB)",
    "FILES_COL_MODIFIED": "Modified",
    "FILES_DOWNLOAD_TOO_LARGE": "{file} is too large to download from the app.",
    "FILES_EXPLORE_3D_LABEL": "Explore in 3D",
    "FILES_EXPLORE_3D_HELP": "Explore the crawled pages as an interactive 3D universe (opens a new tab)",
    "FILES_DOWNLOADS_IN_PROGRESS": "Crawl in progress — files appear as pages are processed.",
    "FILES_DOWNLOADS_SUBTITLE": "Preview or download your crawled files below.",
    "FILES_PREVIEW_BUTTON": ":material/visibility:",
    "FILES_PREVIEW_HELP": "Preview {file}",
    "FILES_PREVIEW_PATH": "Path: {path}",
    "FILES_PREVIEW_SIZE": "Size: {size_kib} KiB",
    "FILES_PREVIEW_MODIFIED_AT": "Last modified: {value}",
    "FILES_PREVIEW_CREATED_AT": "Created: {value}",
    "FILES_PREVIEW_UNSUPPORTED": "Preview is available only for text-based files. {file} is not previewable.",
    "FILES_PREVIEW_MISSING": "The selected file is no longer available: {file}",
    "FILES_PREVIEW_READ_ERROR": "Unable to read file for preview: {file}",
    "FILES_PREVIEW_EMPTY": "{file} is empty.",
    "FILES_PREVIEW_TRUNCATED": "Preview is capped to the first {limit_kib} KiB.",
    "FILES_DELETE_DIALOG_CANCEL": "Keep",
    "FILES_DOWNLOAD_ZIP_BUTTON": ":material/download: Export",
    "FILES_DOWNLOAD_ZIP_HELP": "Export the {folder} folder as a signed zip you can import on another instance",
    "FILES_DOWNLOAD_ZIP_TOO_LARGE": "The {folder} folder is too large to export as a zip.",
    "FILES_EXPORT_PREPARING": "Preparing the {folder} export\u2026",
    "FILES_EXPORT_DOWNLOAD_STARTED": "Your download should start automatically \u2014 use the button above if it doesn't.",
    "FILES_DELETE_FOLDER_BUTTON": "Delete this folder",
    "FILES_DELETE_FOLDER_HELP": "Permanently delete the {folder} folder and everything inside.",
    "FILES_DELETE_FOLDER_DIALOG_TITLE": "Delete folder?",
    "FILES_DELETE_FOLDER_DIALOG_BODY": (
        "Permanently delete **{folder}** and all files inside? This can't be undone — "
        "make sure you've downloaded anything you want to keep first."
    ),
    "FILES_DELETE_FOLDER_DIALOG_CONFIRM": "Delete folder",
    "FILES_DELETE_BLOCKED_TITLE": "Can't delete this index",
    "FILES_DELETE_BLOCKED_BODY": (
        "This vector index is used by {count} build(s) from Step 5. Delete those builds "
        "first, then try again \u2014 removing the index now would break them."
    ),
    "FILES_DELETE_BLOCKED_ITEM": "{name} \u00b7 showcase `{slug}`",
    "FILES_DELETE_BLOCKED_CLOSE": "Close",
    "FILES_RENAME_FOLDER_BUTTON": "Rename this folder",
    "FILES_RENAME_FOLDER_HELP": (
        "Give the {folder} folder a clearer name. Its type and number stay the same."
    ),
    "FILES_RENAME_FOLDER_DIALOG_TITLE": "Rename folder?",
    "FILES_RENAME_FOLDER_INPUT_LABEL": "New name",
    "FILES_RENAME_FOLDER_DIALOG_CANCEL": "Cancel",
    "FILES_RENAME_FOLDER_DIALOG_CONFIRM": "Confirm",
    "FILES_RENAME_DUPLICATE_ERROR": (
        "A folder named **{name}** already exists. Pick a different name."
    ),
    "FILES_RENAME_INVALID_ERROR": "Use only letters, numbers, underscores, and dashes.",
    "FILES_RENAME_BLOCKED_TITLE": "Can't rename this index",
    "FILES_RENAME_BLOCKED_BODY": (
        "This vector index is used by {count} build(s) from Step 5. Renaming it would break "
        "them \u2014 delete those builds first, then try again."
    ),
    "FILES_UPLOAD_BUTTON": ":material/upload: Import",
    "FILES_UPLOAD_BUTTON_HELP": "Import a folder zip exported from this app",
    "FILES_UPLOAD_DIALOG_TITLE": "Upload a folder zip",
    "FILES_UPLOAD_PROMPT": "Choose a zip you downloaded from this app's Output Files.",
    "FILES_UPLOAD_INVALID": (
        "This zip can't be uploaded. Use a zip downloaded from an app instance with the "
        "same key, with no changes — re-download and try again."
    ),
    "FILES_UPLOAD_CONFIRM_BODY": (
        "Verified. To avoid clashing with existing folders, it will be added as **{folder}**. "
        "Continue?"
    ),
    "FILES_UPLOAD_CONFIRM": "Upload",
    "FILES_UPLOAD_CANCEL": "Cancel",
    "FILES_UPLOAD_SUCCESS": "Upload complete — added {folder}.",
    "FILES_UPLOAD_HISTORY_IMPORT_BODY": "Verified. It will be imported as **{folder}**. Continue?",
    "FILES_UPLOAD_HISTORY_OVERWRITE_BODY": (
        "**{folder}** already has data. Importing replaces it — the current history is "
        "permanently deleted. Continue?"
    ),
    "FILES_UPLOAD_HISTORY_OVERWRITE_CONFIRM": "Replace",
    "FILES_SAMPLE_PANEL_TITLE": ":material/dataset: Sample data",
    "FILES_SAMPLE_PANEL_CAPTION": (
        "Import a ready-made crawl or index to skip Steps 1-2 and jump straight to Semantic search."
    ),
    "FILES_SAMPLE_CATEGORY_CRAWL_RESULTS": "Crawl results",
    "FILES_SAMPLE_CATEGORY_VECTOR_INDEXES": "Vector indexes",
    "FILES_SAMPLE_IMPORT_HELP": "Import this sample into your session",
    "FILES_SAMPLE_IMPORT_SUCCESS": "Sample imported as {folder} — open Files & folders to use it.",
    # ── Ready result download ──────────────────────────────────────────
    "READY_RESULT_HEADER": "📦 Crawl results ready",
    "READY_RESULT_SINGLE_SUBTITLE": "1 success file ready to download",
    "READY_RESULT_ZIP_SUBTITLE": "{count} success files — packaged as a zip",
    "READY_RESULT_DOWNLOAD_BUTTON": "⬇ Download",
    "READY_RESULT_TOO_LARGE": "The output is too large to download from the app — use the file listing below.",
    # ── Portfolio footer ─────────────────────────────────────────────────
    "FOOTER_BUILT_BY": "Built by {author}",
    "FOOTER_TAGLINE": "AI-assisted crawl-to-RAG playground",
    "FOOTER_LINK_LINKEDIN": "LinkedIn",
    "FOOTER_LINK_GITHUB": "GitHub",
    "FOOTER_LINK_README": "Read the docs",
    "FOOTER_LINK_STREAMLIT_README": "App docs",
    # ── Portfolio modal ──────────────────────────────────────────────────
    "PORTFOLIO_MODAL_TITLE": "👋 Hi, I'm {author}",
    "PORTFOLIO_MODAL_SUBTITLE": "A hands-on playground for learning RAG",
    "PORTFOLIO_MODAL_BODY": (
        "This is a hands-on, open-source playground for learning "
        "Retrieval-Augmented Generation end to end. It crawls a website into "
        "clean Markdown, builds a vector index, and lets you run semantic "
        "search, RAG question-answering, and multi-turn conversational RAG — "
        "all in one guided workflow."
    ),
    "PORTFOLIO_MODAL_CTA": (
        "If it's useful or just sparks your curiosity, say hi on LinkedIn or "
        "star the repo on GitHub ⭐. I'm always happy to swap notes on RAG and "
        "share what's coming next."
    ),
    "PORTFOLIO_MODAL_LINK_LINKEDIN": "Connect on LinkedIn",
    "PORTFOLIO_MODAL_LINK_GITHUB": "Star the GitHub repo",
    "PORTFOLIO_MODAL_LINK_README": "Read the docs",
    "PORTFOLIO_MODAL_LINK_STREAMLIT_README": "App developer guide",
    "PORTFOLIO_MODAL_CLOSE_LABEL": "Close",
    "PORTFOLIO_MODAL_PHOTO_ALT": "Profile photo of {author}",
    # ── Vector index (Step 2) ─────────────────────────────────────────────
    "VEC_SECTION_HEADER": ":material/database: Build your searchable knowledge base",
    "VEC_SECTION_CAPTION": (
        "Pick your source files, set how text is split and embedded, then build a "
        "vector database you can search and query."
    ),
    "VEC_SOURCES_LABEL": "Crawl result files",
    "VEC_SOURCES_HELP": (
        "Markdown, text, or ZIP files produced by Step 1. ZIP files contribute only their "
        ".md and .txt members."
    ),
    "VEC_SOURCES_EMPTY": "No crawl results found yet. Run Step 1 first or upload files below.",
    "VEC_UPLOAD_LABEL": "Upload files",
    "VEC_UPLOAD_HELP": "Add your own .md, .txt, or .zip files to index alongside crawl results.",
    "VEC_CHUNK_SIZE_LABEL": "Chunk size",
    "VEC_CHUNK_SIZE_HELP": (
        "Before indexing, each document is cut into smaller passages called 'chunks'. This "
        "is the largest a single chunk can be, counted in characters. Smaller chunks (e.g. "
        "300) pinpoint exact sentences but can lose surrounding context; larger chunks (e.g. "
        "1200) keep more context together but make each match less precise. Default 600."
    ),
    "VEC_CHUNK_OVERLAP_LABEL": "Chunk overlap",
    "VEC_CHUNK_OVERLAP_HELP": (
        "When a document is split into chunks, this many characters from the end of one chunk "
        "are repeated at the start of the next. The overlap keeps an idea from being cut in "
        "half at a chunk boundary, so a sentence that straddles two chunks can still be found. "
        "Too much just stores duplicate text. Default 100."
    ),
    "VEC_WORKERS_LABEL": "Workers",
    "VEC_WORKERS_HELP": (
        "How many chunks are turned into vectors at the same time (1-8). Higher is faster when "
        "using a cloud embedding model on a lot of documents; the local offline model always "
        "runs one at a time, so this has no effect on it. Start low and raise it if indexing "
        "feels slow."
    ),
    "VEC_EMBEDDING_MODEL_LABEL": "Embedding model",
    "VEC_EMBEDDING_MODEL_HELP": "The model that turns text into searchable numerical vectors. Cloud models (☁️‣🔑) run in the cloud and need an API key or credentials set in the config file — see the README for how to configure it. If the selected model is unavailable (missing API key, credentials, or internet), indexing stops with an error and you can switch to the local offline model (all-MiniLM-L6-v2), which runs on this machine and needs no setup — it downloads once (about 80 MB) the first time, then works offline.",
    "VEC_MODEL_TAG_LOCAL": "💻 Local",
    "VEC_MODEL_TAG_CLOUD": "☁️‣🔑",
    "VEC_EMBEDDING_DIMENSION_LABEL": "Embedding dimension",
    "VEC_EMBEDDING_DIMENSION_HELP": (
        "An embedding turns each chunk into a list of numbers that captures its meaning; this "
        "is how long that list is. More dimensions can capture finer meaning but take more "
        "space and are slower to search; fewer are lighter and faster. Leave it at the model's "
        "default unless you have a reason to change it. Default 512."
    ),
    "VEC_LANGUAGE_LABEL": "Language",
    "VEC_LANGUAGE_HELP": (
        "The main language of your documents (e.g. English). It's a hint that helps the app "
        "split and match the text correctly — especially for languages that don't put spaces "
        "between words. Set it to the language most of your content is written in."
    ),
    "VEC_ERROR_NO_INPUTS": "Select at least one crawl result or upload a file before indexing.",
    "VEC_ERROR_ALREADY_RUNNING": "An indexing job is already running.",
    "VEC_ERROR_NO_ACTIVE_INDEX": "No active indexing job to stop.",
    "VEC_PROGRESS_HEADER": "\u23f3 Indexing progress",
    "VEC_STATUS_RUNNING": "Indexing in progress\u2026",
    "VEC_STATUS_CHUNKS": "Indexed {processed} of {total} chunks",
    "VEC_STAGE_RESOLVING_MODEL": "Preparing embedding model\u2026",
    "VEC_STAGE_LOADING": "Loading documents\u2026",
    "VEC_STAGE_CHUNKING": "Splitting text into chunks\u2026",
    "VEC_STAGE_EMBEDDING": "Embedding chunks\u2026",
    "VEC_STAGE_SAVING": "Saving vector index\u2026",
    "VEC_RESULT_SUCCESS": "Indexing complete \u2014 {files} files, {chunks} chunks.",
    "VEC_RESULT_FAILED": "Indexing failed.",
    "VEC_RESULT_CANCELLED": "Indexing stopped.",
    "VEC_RESULT_SKIPPED": "{count} file(s) skipped.",
    "VEC_RESULT_WARNINGS_LABEL": "Warnings",
    "VEC_RESULT_ERRORS_LABEL": "Errors",
    "VEC_ERROR_SSL_HINT": (
        "This looks like a network certificate problem during the one-time model "
        "download. The local model downloads once over the internet. On a corporate "
        "network, set SSL_CERT_FILE or REQUESTS_CA_BUNDLE to your organization's "
        "certificate bundle, or run once on an unrestricted network."
    ),
    "VEC_ERROR_OPENAI_KEY_HINT": (
        "OpenAI embeddings need an API key. Set OPENAI_API_KEY in your .env file "
        "(or environment) and restart the app \u2014 or pick the local offline "
        "model, which needs no key or internet."
    ),
    "VEC_ERROR_AWS_CREDENTIALS_HINT": (
        "Amazon Titan embeddings need AWS credentials. Set AWS_ACCESS_KEY_ID, "
        "AWS_SECRET_ACCESS_KEY, and AWS_REGION (or AWS_PROFILE) in your .env file "
        "and restart the app \u2014 or pick the local offline model, which needs no "
        "credentials or internet."
    ),
    "VEC_ERROR_EMBEDDING_FAILED_HINT": (
        "The embedding service could not be reached. Check your internet connection "
        "and any proxy or firewall, then try again \u2014 or pick the local offline "
        "model, which runs without internet."
    ),
    "VEC_ERROR_MODEL_UNAVAILABLE_HINT": (
        "The selected embedding model is unavailable. Check that its provider "
        "package and credentials are installed and configured \u2014 or pick the "
        "local offline model, which needs no setup."
    ),
    # ── State display labels ──────────────────────────────────────────────
    "STATE_LABELS": {
        "idle": "Ready",
        "running": "Running",
        "failed": "Failed",
        "completed": "Completed",
        "cancel_requested": "Cancel Requested",
        "stopped": "Stopped",
    },
    # ── Library message codes (English overrides; absent codes use library text) ─
    "MESSAGE_CODES": {
        "crawl.browser_missing": (
            "Playwright browser binaries are missing in this Python environment. "
            "Install Chromium and then retry the crawl:\n"
            "playwright install --with-deps chromium"
        ),
        "rag.model_unavailable": (
            "Configure a cloud model to generate answers (Steps 4–5 need one; "
            "Steps 1–3 run offline). The model {model} is unavailable: {detail}"
        ),
        "rag.progress.plan": ":material/account_tree: Breaking your question into parts…",
        "rag.progress.retrieve": ":material/search: Searching the knowledge base…",
        "rag.progress.rerank": ":material/sort: Ranking the best matches…",
        "rag.progress.answer": ":material/edit_note: Writing the answer…",
        "rag.progress.state": ":material/check_circle: Finalizing…",
    },
}
