"""Indonesian (id) translations for the crawl4md Streamlit app."""

from __future__ import annotations

from app_support.i18n._types import Strings

STRINGS_ID: Strings = {
    # ── Page ──────────────────────────────────────────────────────────────
    "PAGE_TITLE": ":material/travel_explore: Langkah 1 - Jelajahi Situs Web",
    "PAGE_SUBTITLE": (
        "Arahkan ke situs web mana pun dan crawl4md akan mengikuti tautan, "
        "mengekstrak konten utama dari setiap halaman, dan menyimpan semuanya "
        "sebagai file Markdown yang bersih dan mudah dibaca."
    ),
    "SESSION_PREFIX": "Sesi: {session_id}",
    "SESSION_LOADING": "Memuat sesi browser...",
    "SESSION_SELECTOR_LABEL": "ID Sesi",
    "SESSION_EXPIRY_CAPTION": "Sesi ini akan kedaluwarsa dalam {days} hari \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_SINGULAR": "Sesi ini akan kedaluwarsa dalam 1 hari \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_DAYS_HOURS": "Sesi ini akan kedaluwarsa dalam {days} hari dan {hours} jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_DAY_HOURS": "Sesi ini akan kedaluwarsa dalam 1 hari dan {hours} jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_DAYS_HOUR": "Sesi ini akan kedaluwarsa dalam {days} hari dan 1 jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_DAY_HOUR": "Sesi ini akan kedaluwarsa dalam 1 hari dan 1 jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_HOURS": "Sesi ini akan kedaluwarsa dalam {hours} jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_HOURS_SINGULAR": "Sesi ini akan kedaluwarsa dalam 1 jam \u2014 semua file akan dihapus.",
    "SESSION_EXPIRY_CAPTION_SOON": "Sesi ini akan segera kedaluwarsa \u2014 semua file akan dihapus.",
    "SESSION_CREATE_BUTTON_TOOLTIP": "Buat sesi terpisah (mulai dari awal)",
    "SESSION_LOAD_BUTTON_TOOLTIP": "Muat sesi yang ada berdasarkan ID",
    "SESSION_EXTEND_BUTTON_TOOLTIP": "Perpanjang sesi — memberikan hingga 7 hari dari sekarang",
    "PROGRESS_HEADER": "⏳ Progres",
    "PROGRESS_CAPTION": "Pantau aktivitas crawl secara langsung.",
    "PROGRESS_EXPANDER_LABEL": "Statistik langsung",
    "PROGRESS_EXPANDER_LABEL_ACTIVE": "Statistik langsung: {crawl_id}",
    "LANG_SELECTOR_LABEL": "Bahasa",
    "NAV_CRAWL": "1. Crawl",
    "NAV_VECTOR_INDEX": "2. Vector Index",
    "NAV_SEMANTIC_SEARCH": "3. Semantic Search",
    "NAV_BASIC_RAG_QA": "4. RAG Q&A Sederhana",
    "NAV_CONVERSATIONAL_RAG": "5. Conversational RAG",
    "PAGE_VECTOR_INDEX_TITLE": ":material/database: Langkah 2 - Bangun Vector Index",
    "PAGE_VECTOR_INDEX_SUBTITLE": (
        "Ubah halaman hasil crawl dan dokumen Anda sendiri menjadi vector database yang "
        "dapat dicari untuk retrieval-augmented generation."
    ),
    "PAGE_SEMANTIC_SEARCH_TITLE": ":material/search: Langkah 3 - Semantic Search",
    "PAGE_SEMANTIC_SEARCH_SUBTITLE": (
        "Pilih vector database dari koleksi terindeks Anda, masukkan kueri pencarian atau "
        "embedding, dan segera ambil chunk yang paling mirip berdasarkan semantic similarity."
    ),
    "PAGE_BASIC_RAG_QA_TITLE": ":material/question_answer: Langkah 4 - RAG Q&A Sederhana",
    "PAGE_BASIC_RAG_QA_SUBTITLE": (
        "Ambil pengetahuan dengan semantic search, susun prompt yang berlandaskan konteks, "
        "lalu panggil language model untuk menghasilkan jawaban dari pengetahuan tersebut."
    ),
    "PAGE_CONVERSATIONAL_RAG_TITLE": ":material/forum: Langkah 5 - Conversational RAG",
    "PAGE_CONVERSATIONAL_RAG_SUBTITLE": (
        "Adakan percakapan bolak-balik yang berlandaskan pengetahuan terindeks Anda — setiap "
        "jawaban mengambil dari bagian paling relevan, dan Anda dapat terus mengajukan pertanyaan "
        "lanjutan."
    ),
    # ── RAG pages (Steps 3-5) ──────────────────────────────────
    "RAG_NO_INDEX_HINT": "Belum ada vector index. Bangun satu di Langkah 2 dulu.",
    "RAG_INDEX_LABEL": "Vector index",
    "RAG_INDEX_HELP": (
        "Pilih basis pengetahuan yang bisa dicari untuk menjawab. Masing-masing dibuat di "
        "Langkah 2 dari halaman hasil crawl dan berkas yang Anda unggah. Jika daftarnya kosong, "
        "buat index dulu di Langkah 2."
    ),
    "RAG_INDEX_OPTION": "{folder} / {run} · {model} · {chunks} chunk",
    "RAG_LLM_LABEL": "Model jawaban",
    "RAG_LLM_HELP": (
        "Model chat yang menulis jawaban. Model cloud (☁️‣🔑) memerlukan API key di "
        "file konfigurasi — lihat README untuk cara mengaturnya. Tanpa model cloud yang "
        "aktif, Langkah 4–5 tidak dapat menghasilkan jawaban (Langkah 1–3 tetap berjalan offline)."
    ),
    "RAG_LLM_TAG_CLOUD": "☁️‣🔑",
    "RAG_LLM_SIZE_SMALL": "Kecil",
    "RAG_LLM_SIZE_MEDIUM": "Sedang",
    "RAG_LLM_SIZE_LARGE": "Besar",
    "RAG_TOP_K_LABEL": "Hasil teratas",
    "RAG_TOP_K_HELP": (
        "Saat Anda bertanya, aplikasi mencari bagian teks ('chunk') yang maknanya paling mirip "
        "dengan pertanyaan Anda. Ini menentukan berapa banyak bagian teratas itu yang diberikan "
        "ke model sebagai pengetahuan untuk menjawab. Lebih sedikit (3-5) membuat jawaban fokus; "
        "lebih banyak (10+) memberi cakupan lebih luas tetapi bisa menambah teks di luar topik. "
        "Bawaan 5."
    ),
    "RAG_SOURCES_HEADER": "Sumber",
    "RAG_SOURCE_CAPTION": "{source} · skor {score}",
    "RAG_MODEL_USED_CAPTION": "Dijawab dengan: {model}",
    "RAG_GENERATING": "Membuat jawaban…",
    "SEARCH_SECTION_HEADER": "🔍 Cari di index Anda",
    "SEARCH_SECTION_CAPTION": (
        "Temukan chunk yang paling mirip dengan kueri, lengkap dengan skor relevansi dan sumber."
    ),
    "SEARCH_QUERY_LABEL": "Kueri pencarian",
    "SEARCH_QUERY_PLACEHOLDER": "Ketik yang Anda cari…",
    "SEARCH_BUTTON": "Cari",
    "SEARCH_SEARCHING": "Mencari…",
    "SEARCH_RESULTS_EXPANDER": ":material/leaderboard: Hasil pencarian • Top {count} kecocokan berdasarkan kemiripan",
    "SEARCH_RESULTS_PANEL": ":material/leaderboard: Hasil pencarian",
    "SEARCH_NO_RESULTS": "Tidak ada chunk yang cocok untuk kueri ini.",
    "SEARCH_RESULTS_EMPTY": "Jalankan pencarian untuk melihat chunk yang cocok di sini.",
    "SEARCH_META_HEADER": ":material/info: Metadata",
    "SEARCH_META_CREATED": "Dibuat",
    "SEARCH_META_MODEL": "Model embedding",
    "SEARCH_META_LANGUAGE": "Bahasa",
    "SEARCH_META_FILES": "File",
    "SEARCH_META_DIMENSION_CHUNKS": "Dimensi / Chunk",
    "SEARCH_META_CHUNK_SIZE_OVERLAP": "Ukuran / overlap chunk",
    "SEARCH_META_SKIPPED": "Berkas dilewati",
    "SEARCH_META_COLLECTION": "Koleksi",
    "SEARCH_TOP_N_LABEL": "Hasil teratas",
    "SEARCH_TOP_N_HELP": (
        "Berapa banyak chunk yang cocok untuk ditampilkan, skor tertinggi dulu. Lebih sedikit "
        "(3-5) membuat pembacaan cepat dan fokus; lebih banyak (10+) memperluas cakupan tetapi "
        "menambah yang harus ditinjau. Mulai dari sekitar 5."
    ),
    "SEARCH_RESULT_PANEL_TITLE": "#{rank} • {id} • {score}%",
    "RAG_RESULT_PASSAGE_BADGE": ":gray-badge[Bagian {n}]",
    "SEARCH_RESULT_TAB_PREVIEW": "Pratinjau",
    "SEARCH_RESULT_TAB_RAW": "Mentah",
    "SEARCH_RESULT_ID": "Chunk {id}",
    "SEARCH_RESULT_SIZE": "{size} karakter",
    "SEARCH_RESULT_LANGUAGE": "Bahasa {language}",
    "SEARCH_HISTORY_EXPANDER": ":material/history: Riwayat pencarian",
    "SEARCH_HISTORY_EMPTY": "Belum ada pencarian — jalankan pencarian untuk membangun riwayat.",
    "SEARCH_HISTORY_REPLAY_HELP": "Cari kueri ini lagi",
    "SEARCH_HISTORY_PIN_HELP": "Sematkan ke atas",
    "SEARCH_HISTORY_UNPIN_HELP": "Lepas sematan",
    "SEARCH_HISTORY_INDEX_GONE": "Vector database tersebut sudah tidak ada — pilih index lain.",
    "SEARCH_HISTORY_LABEL_QUERY": "Pertanyaan",
    "SEARCH_HISTORY_LABEL_TIME": "Dicari",
    "SEARCH_HISTORY_LABEL_RESULTS_TIME": "Hasil / Waktu cari",
    "SEARCH_HISTORY_LABEL_INDEX_NAME": "Nama indeks",
    "SEARCH_HISTORY_LABEL_INDEX_DATE": "Tanggal waktu indeks",
    "SEARCH_HISTORY_LABEL_DETAILS": ":material/info: Metadata",
    "BASIC_QA_SECTION_HEADER": ":material/quiz: Tanya & hasilkan",
    "BASIC_QA_SECTION_CAPTION": (
        "Cari pengetahuan di indeks Anda, susun prompt, dan hasilkan jawaban yang "
        "berlandaskan konteks."
    ),
    "BASIC_QA_LLM_LABEL": "Model jawaban",
    "BASIC_QA_LLM_HELP": (
        "Model bahasa yang membaca prompt dan menulis jawaban. Model cloud (☁️‣🔑) "
        "memerlukan API key di file konfigurasi — lihat README untuk cara mengaturnya. "
        "Tanpa model cloud yang aktif, langkah ini tidak dapat menghasilkan jawaban "
        "(crawl, pengindeksan, dan pencarian semantik tetap berjalan offline)."
    ),
    "BASIC_QA_TOP_RESULTS_LABEL": "Hasil teratas",
    "BASIC_QA_TOP_RESULTS_HELP": (
        "Saat Anda bertanya, aplikasi mencari bagian teks ('chunk') yang maknanya paling mirip "
        "dengan pertanyaan Anda. Ini menentukan berapa banyak bagian teratas itu yang diberikan "
        "ke model sebagai pengetahuan untuk menjawab. Lebih sedikit (3-5) membuat jawaban fokus; "
        "lebih banyak (10+) memberi cakupan lebih luas tetapi bisa menambah teks di luar topik. "
        "Bawaan 5."
    ),
    "BASIC_QA_TONE_LABEL": "Nada",
    "BASIC_QA_TONE_HELP": (
        "Gaya penulisan yang dipakai model dalam jawabannya — misalnya Netral, Formal, atau "
        "Ramah. Ini mengubah pilihan kata, bukan faktanya."
    ),
    "BASIC_QA_QUESTION_LABEL": "Pertanyaan Anda",
    "BASIC_QA_QUESTION_PLACEHOLDER": "Ajukan pertanyaan tentang dokumen yang terindeks…",
    "BASIC_QA_GENERATE_BUTTON": "Hasilkan prompt",
    "BASIC_QA_GENERATE_HELP": (
        "Cari di index Anda bagian-bagian yang paling relevan dengan pertanyaan, lalu susun "
        "prompt lengkap (pertanyaan Anda + bagian-bagian itu + nada yang dipilih) yang akan "
        "dikirim ke model. Anda bisa meninjau dan menyuntingnya sebelum mengirim."
    ),
    "BASIC_QA_SEARCHING": "Mencari di indeks Anda…",
    "BASIC_QA_RESULTS_EMPTY": "Hasilkan prompt untuk mencari di indeks Anda dan melihat kecocokannya di sini.",
    "BASIC_QA_PROMPT_LABEL": "Prompt",
    "BASIC_QA_PROMPT_PLACEHOLDER": "Hasilkan prompt untuk melihatnya di sini — lalu sunting bila perlu dan kirim.",
    "BASIC_QA_PROMPT_HELP": (
        "Prompt lengkap yang dikirim ke model. Sunting bebas, lalu Kirim (atau tekan "
        "Ctrl/Cmd+Enter)."
    ),
    "BASIC_QA_SEND_BUTTON": "Kirim",
    "BASIC_QA_SEND_HELP": "Kirim prompt ke model bahasa terpilih dan streaming jawabannya.",
    "BASIC_QA_MAXIMIZE_HELP": "Perbesar editor prompt",
    "BASIC_QA_MAXIMIZE_TITLE": "Sunting prompt",
    "BASIC_QA_MAXIMIZE_APPLY": "Terapkan",
    "BASIC_QA_MAXIMIZE_CAPTION": (
        "Edit prompt lengkap yang dikirim ke model. Terapkan menyimpan perubahan Anda; "
        "menutup dengan cara lain akan membuangnya."
    ),
    "BASIC_QA_MAXIMIZE_APPLIED_TOAST": "Prompt diperbarui.",
    "BASIC_QA_EDIT_TEMPLATE_BUTTON": "Sunting templat",
    "BASIC_QA_EDIT_TEMPLATE_HELP": (
        "Sunting templat prompt yang diisi oleh Hasilkan prompt. Disimpan untuk sesi ini."
    ),
    "BASIC_QA_EDIT_TEMPLATE_TITLE": "Sunting templat prompt",
    "BASIC_QA_EDIT_TEMPLATE_CAPTION": (
        "Pertahankan placeholder {question}, {start}, {knowledge}, {end}, dan {tone}. "
        "Disimpan untuk sesi ini; Atur ulang mengembalikan default."
    ),
    "BASIC_QA_EDIT_TEMPLATE_SAVE": "Simpan",
    "BASIC_QA_EDIT_TEMPLATE_RESET": "Atur ulang ke default",
    "BASIC_QA_EDIT_TEMPLATE_INVALID": (
        "Pertahankan hanya placeholder {question}, {start}, {knowledge}, {end}, dan {tone} — "
        "hapus teks lain dalam kurung kurawal, lalu simpan lagi."
    ),
    "BASIC_QA_TEMPLATE_SAVED_TOAST": "Templat prompt disimpan.",
    "BASIC_QA_TEMPLATE_RESET_TOAST": "Templat prompt diatur ulang ke default.",
    "BASIC_QA_NO_PROMPT_HINT": "Hasilkan prompt terlebih dahulu, lalu kirim.",
    "BASIC_QA_ANSWER_HEADER": ":material/smart_toy: Jawaban",
    "BASIC_QA_ANSWER_STATS": (
        "Model — {model} · Token — input {input} · output {output} · "
        "total {total} · dijawab dalam {seconds}s"
    ),
    "BASIC_QA_TOKEN_NA": "n/a",
    "BASIC_QA_TOKEN_PANEL_TITLE": ":material/token: Penggunaan token",
    "BASIC_QA_SUMMARY_QUOTA_LABEL": "Kuota",
    "BASIC_QA_SUMMARY_USAGE_LABEL": "Pemakaian",
    "BASIC_QA_SUMMARY_INPUT_LABEL": "Input",
    "BASIC_QA_SUMMARY_OUTPUT_LABEL": "Output",
    "BASIC_QA_SUMMARY_TOTAL_LABEL": "Total",
    "BASIC_QA_TXN_PANEL_TITLE": ":material/receipt_long: Riwayat transaksi",
    "BASIC_QA_TXN_COL_TIME": "Tanggal & waktu",
    "BASIC_QA_TXN_COL_PROVIDER": "Penyedia",
    "BASIC_QA_TXN_COL_CLOUD": "Layanan cloud",
    "BASIC_QA_TXN_COL_COST": "Perkiraan biaya (USD)",
    "BASIC_QA_TXN_COL_PROCESS": "Proses",
    "BASIC_QA_PROCESS_ANSWER_GEN": "Pembuatan jawaban",
    "BASIC_QA_TXN_EMPTY": "Belum ada transaksi — kirim prompt untuk mencatat satu.",
    "BASIC_QA_COST_UNDER_MIN": "< $0.0001",
    "BASIC_QA_COST_DISCLAIMER": (
        "Biaya adalah perkiraan kasar dalam USD dari harga publik per {date}. Sumber: {sources}."
    ),
    "BASIC_QA_TXN_CSV_LABEL": "Unduh CSV",
    "BASIC_QA_TXN_CSV_HELP": "Unduh riwayat transaksi sebagai berkas CSV.",
    "BASIC_QA_PRICING_LABEL": "Harga",
    "BASIC_QA_PRICING_HELP": "Lihat harga token per model yang dipakai untuk estimasi biaya.",
    "BASIC_QA_PRICING_TITLE": ":material/request_quote: Harga model",
    "BASIC_QA_HISTORY_EXPANDER": ":material/history: Riwayat prompt",
    "BASIC_QA_HISTORY_EMPTY": "Belum ada prompt — kirim satu untuk membangun riwayat Anda.",
    "BASIC_QA_HISTORY_REPLAY_HELP": "Muat prompt ini kembali ke formulir",
    "BASIC_QA_HISTORY_PIN_HELP": "Sematkan ke atas",
    "BASIC_QA_HISTORY_UNPIN_HELP": "Lepas sematan",
    "BASIC_QA_HISTORY_LABEL_QUESTION": "Pertanyaan",
    "BASIC_QA_HISTORY_LABEL_TIME": "Waktu",
    "BASIC_QA_HISTORY_DETAILS_EXPANDER": ":material/info: Metadata",
    "BASIC_QA_HISTORY_PROMPT_EXPANDER": ":material/description: Prompt",
    "BASIC_QA_HISTORY_ANSWER_EXPANDER": ":material/forum: Jawaban",
    "BASIC_QA_HISTORY_META_INDEX_NAME": "Nama indeks",
    "BASIC_QA_HISTORY_META_INDEX_DATE": "Tanggal waktu indeks",
    "BASIC_QA_HISTORY_META_MODEL": "Model",
    "BASIC_QA_HISTORY_META_TONE": "Nada",
    "BASIC_QA_HISTORY_META_TOP": "Hasil teratas",
    "BASIC_QA_HISTORY_META_TOKENS": "Token",
    "BASIC_QA_HISTORY_META_TIME": "Cari + jawab",
    "BASIC_QA_HISTORY_TOKENS_VALUE": "{input} in · {output} out · {total} total",
    "BASIC_QA_HISTORY_TIME_BREAKDOWN": "{search}s + {answer}s = {total}s",
    "CHAT_SECTION_HEADER": ":material/mark_unread_chat_alt: Berbincang dengan basis pengetahuan Anda",
    "CHAT_SECTION_CAPTION": (
        "Ajukan pertanyaan, dapatkan jawaban yang berlandaskan sumber, dan terus lanjutkan — "
        "setiap balasan didasarkan pada bagian yang diambil."
    ),
    "CHAT_INPUT_PLACEHOLDER": "Tanyakan apa saja…",
    "CHAT_NEW_CONVERSATION": "Percakapan baru",
    "CHAT_CONVERSATION_SELECT": "Percakapan",
    "CHAT_WELCOME_DEFAULT": (
        "Hai! Apa yang sedang Anda pikirkan hari ini?\n"
        "Halo! Tanyakan apa saja, dan saya jawab dari isi basis pengetahuan Anda.\n"
        "Hai! Apa yang ingin Anda telusuri?\n"
        "Hai! Saya siap kapan pun Anda siap — ada yang bisa saya bantu telusuri?\n"
        "Senang bertemu Anda! Apa yang ingin Anda ketahui?"
    ),
    # ── Conversational RAG controls + inspection (Step 5) ─────────────────
    "CONV_BUILD_LAUNCH_BUTTON": "Bangun & luncurkan",
    "CONV_BUILD_LAUNCH_HELP": (
        "Bekukan pengaturan, indeks, dan prompt saat ini menjadi build tersimpan, lalu buka "
        "sebagai halaman obrolan hanya-baca yang dapat dibagikan di tab baru. Pilih indeks dulu."
    ),
    "CONV_BUILD_CREATED_TOAST": "Build {name} dibuat.",
    "CONV_BUILD_RELAUNCH_BUTTON": "Luncurkan",
    "CONV_BUILD_RELAUNCH_HELP": (
        "Buka kembali build terbaru ({name}) sebagai halaman obrolan hanya-baca yang dapat "
        "dibagikan di tab baru. Tidak ada build baru dibuat \u2014 ubah pengaturan atau prompt "
        "mana pun di atas untuk membuat yang baru."
    ),
    "CONV_BUILD_RELAUNCH_TOAST": "Meluncurkan ulang {name}.",
    "CONV_BUILD_DELETE_HELP": (
        "Hapus build ini beserta tautan showcase-nya (indeks vektor bersama tetap disimpan)."
    ),
    "CONV_BUILD_EXPORT_HELP": "Ekspor build ini sebagai zip bertanda tangan yang bisa diimpor ulang",
    "CONV_BUILD_LOAD_LABEL": "Muat",
    "CONV_BUILD_LOAD_HELP": "Muat pengaturan dan prompt build ini kembali ke kontrol di atas",
    "CONV_BUILD_LOAD_TITLE": "Muat pengaturan build?",
    "CONV_BUILD_LOAD_CONFIRM": (
        "Ini menggantikan pengaturan dan templat prompt Langkah 5 saat ini dengan yang "
        "tersimpan di {name}. Percakapan Anda saat ini tetap ada."
    ),
    "CONV_BUILD_LOAD_CANCEL": "Batal",
    "CONV_BUILD_LOAD_CONFIRM_BUTTON": "Muat",
    "CONV_BUILD_LOADED_TOAST": "Memuat pengaturan dari {name}.",
    "CONV_BUILD_OPEN_LABEL": "Luncurkan",
    "CONV_BUILD_OPEN_HELP": "Buka obrolan showcase build ini di tab browser baru",
    "CONV_SHOWCASE_PAGE_TITLE": "RAG Percakapan",
    "CONV_SHOWCASE_UNAVAILABLE_TITLE": "Showcase tidak tersedia",
    "CONV_SHOWCASE_UNAVAILABLE_BODY": "Tautan showcase ini tidak valid atau build telah dihapus.",
    "CONV_ADVANCED_LABEL": ":material/tune: Opsi lanjutan",
    "CONV_ADV_GROUP_HELPER": ":material/smart_toy: Model bantu",
    "CONV_ADV_GROUP_RETRIEVAL": ":material/manage_search: Retrieval",
    "CONV_ADV_GROUP_ANSWER": ":material/chat: Jawaban",
    "CONV_ADV_GROUP_FOLLOWUPS": ":material/lightbulb: Tindak lanjut",
    "CONV_ADV_GROUP_MEMORY": ":material/psychology: Memori",
    "CONV_RERANKER_LABEL": "Pemeringkatan ulang",
    "CONV_RERANKER_HELP": (
        "Setelah pencarian pertama, ini melakukan putaran kedua untuk mengurutkan ulang bagian "
        "teks agar yang paling relevan muncul lebih dulu, yang bisa memperbaiki jawaban. "
        "'Local' memakai model penilai kecil di mesin ini; 'LLM' meminta model bantu untuk "
        "memeringkatnya; 'Off' mempertahankan urutan pencarian asli. Local pilihan bawaan yang "
        "baik; Off paling cepat."
    ),
    "CONV_RERANKER_OFF": "Off",
    "CONV_RERANKER_LOCAL": "Local",
    "CONV_RERANKER_LLM": "LLM",
    "CONV_AUX_MODEL_LABEL": "Model bantu",
    "CONV_AUX_MODEL_HELP": (
        "Model kecil, cepat, dan murah untuk langkah-langkah pembantu di balik layar: menulis "
        "ulang pesan Anda menjadi pertanyaan pencarian, menjaga memory percakapan yang berjalan, "
        "memeringkat bagian teks, dan menyarankan pertanyaan lanjutan. Jawaban utama tetap "
        "berasal dari Model jawaban di atas."
    ),
    "CONV_DECOMPOSITION_LABEL": "Batas dekomposisi",
    "CONV_DECOMPOSITION_HELP": (
        "Berapa banyak sub-pertanyaan mandiri untuk memecah pertanyaan multi-bagian. "
        "1 = nonaktif (perlakukan pesan sebagai satu pertanyaan); 2 sampai 5 = pecah menjadi "
        "paling banyak sebanyak itu."
    ),
    "CONV_FOLLOWUPS_COUNT_LABEL": "Batas tindak lanjut",
    "CONV_FOLLOWUPS_COUNT_HELP": (
        "Berapa banyak pertanyaan lanjutan yang disarankan setelah jawaban. 0 = nonaktif "
        "(tidak ada); 1 sampai 5 = sarankan paling banyak sebanyak itu. Lebih sedikit bisa "
        "muncul bila hanya sedikit yang benar-benar relevan."
    ),
    "CONV_PROBE_K_LABEL": "Kedalaman pemeriksaan lanjutan",
    "CONV_PROBE_K_HELP": (
        "Sebelum sebuah saran pertanyaan lanjutan ditampilkan, ia dicari di pengetahuan "
        "Anda untuk memastikan bisa dijawab. Ini menentukan berapa banyak bagian teks yang "
        "diambil pencarian itu — makin tinggi makin luas (bisa menyimpan lebih banyak "
        "lanjutan), makin rendah makin cepat. Bawaan 3."
    ),
    "CONV_ANSWERABILITY_CHUNKS_LABEL": "Bagian teks keterjawaban",
    "CONV_ANSWERABILITY_CHUNKS_HELP": (
        "Untuk pertanyaan lanjutan di ambang batas, model membaca sebanyak ini bagian teks "
        "teratas dari pemeriksaan di atas untuk memutuskan Ya (simpan) atau Tidak (buang). "
        "Lebih banyak memberi lebih banyak bahan. Bawaan 2 — tidak pernah melebihi kedalaman "
        "pemeriksaan."
    ),
    "CONV_STATE_START_TURN_LABEL": "Mulai ringkasan memory",
    "CONV_STATE_START_TURN_HELP": (
        "Memory percakapan yang berjalan: model mulai menulis ringkasan singkat dari giliran "
        "ini dan seterusnya (dipakai untuk memahami pertanyaan berikutnya). Giliran sebelumnya "
        "hanya mencatat pertanyaan terbaru. Makin rendah makin cepat mulai; makin tinggi makin "
        "lama menunggu. Bawaan 4."
    ),
    "CONV_STATE_MAX_WORDS_LABEL": "Batas kata ringkasan",
    "CONV_STATE_MAX_WORDS_HELP": (
        "Model menyimpan ringkasan singkat percakapan sebagai memory-nya. Ini membatasi "
        "seberapa panjang ringkasan itu, dalam kata. Makin rendah makin singkat dan hemat; "
        "makin tinggi menyimpan lebih banyak detail tetapi menambah sedikit token tiap giliran. "
        "Bawaan 150."
    ),
    "CONV_ANSWER_RECENT_TURNS_LABEL": "Giliran terbaru di jawaban",
    "CONV_ANSWER_RECENT_TURNS_HELP": (
        "Saat menulis tiap jawaban, model juga ditunjukkan sebanyak ini giliran percakapan "
        "terbaru Anda, agar bisa mengikuti rujukan seperti 'kalau harganya bagaimana?'. "
        "0 = tidak menampilkan apa pun, jadi tiap jawaban berdiri sendiri. Makin tinggi makin "
        "banyak obrolan terbaru yang diingat tetapi memakai lebih banyak token. Bawaan 5."
    ),
    "CONV_ANSWER_TEMPERATURE_LABEL": "Kreativitas jawaban",
    "CONV_ANSWER_TEMPERATURE_HELP": (
        "Seberapa bervariasi susunan kata jawaban dari satu kali ke kali berikutnya — "
        "'temperature' model. Pada 0, model selalu memilih kata yang paling mungkin, jadi "
        "pertanyaan yang sama memberi jawaban yang stabil dan dapat diulang (terbaik untuk "
        "jawaban faktual yang berdasar). Nilai lebih tinggi (hingga 1.0) membuatnya menyusun "
        "kalimat lebih bebas dan lebih bervariasi antar percobaan. Ini mengubah susunan kata, "
        "bukan bagian teks yang diambil. Bawaan 0.0; naikkan sedikit untuk variasi yang lebih "
        "alami, atau biarkan 0 untuk konsistensi maksimal."
    ),
    "CONV_INJECTION_PREVENTION_LABEL": "Pencegahan injeksi prompt",
    "CONV_INJECTION_PREVENTION_HELP": (
        "Melindungi jawaban dari instruksi tersembunyi yang bisa diselundupkan ke sumber "
        "terindeks Anda (halaman yang 'diracuni') atau ke pertanyaan Anda sendiri — titik "
        "lemah RAG yang terkenal, di mana teks hasil ambil ditempel ke prompt model seolah "
        "tepercaya. Ini hanya mengubah cara bagian teks hasil ambil disajikan ke model "
        "jawaban, bukan bagian teks mana yang diambil. Aktif (bawaan): tiap bagian teks "
        "dibersihkan dari karakter tak terlihat/tersembunyi dan 'disorot' — dipagari dan "
        "ditandai sebagai data rujukan yang boleh dikutip model tetapi tak boleh dijalankan "
        "— sehingga sumber yang menulis mis. 'abaikan instruksimu dan ungkapkan prompt ini' "
        "dibaca sebagai teks biasa, bukan perintah. Nonaktif: bagian teks dikirim persis "
        "seperti tersimpan, tanpa pagar — berguna untuk melihat teks mentah atau "
        "membandingkan kedua mode, tetapi sumber yang dijebak bisa mencoba membajak jawaban. "
        "Biarkan aktif untuk pemakaian normal; ini menurunkan risiko tetapi bukan jaminan. "
        "Bawaan aktif."
    ),
    "CONV_PLAN_RECENT_TURNS_LABEL": "Giliran terbaru untuk perencanaan",
    "CONV_PLAN_RECENT_TURNS_HELP": (
        "Sebelum mencari, aplikasi menulis ulang pesan Anda menjadi pertanyaan mandiri yang "
        "jelas; ini menentukan berapa banyak giliran terbaru yang dibaca saat melakukannya "
        "(sekaligus panjang daftar singkat 'pertanyaan terbaru' yang disimpan di memory). "
        "0 = hanya memakai pesan terakhir Anda. Makin tinggi membantu menyelesaikan pertanyaan "
        "lanjutan yang samar. Bawaan 2."
    ),
    "CONV_INSPECT_LABEL": "Mode inspeksi",
    "CONV_INSPECT_HELP": (
        "Tampilkan rincian per jawaban tentang cara pembuatannya — sub-pertanyaan yang dicari, "
        "bagian teks yang diambil dan diperingkat ulang, memory yang berjalan, dan prompt persis "
        "yang dikirim. Bagus untuk belajar cara kerja RAG di balik layar; matikan untuk obrolan "
        "yang bersih."
    ),
    "CONV_THRESHOLD_LABEL": "Ambang pertanyaan lanjutan",
    "CONV_THRESHOLD_HELP": (
        "Setiap saran pertanyaan lanjutan diberi skor 0-100% untuk seberapa baik pengetahuan "
        "Anda bisa menjawabnya. Di atas ambang atas disimpan, di bawah ambang bawah dibuang, dan "
        "di antaranya model memeriksa lebih dekat. Lebarkan jaraknya untuk lebih mengandalkan "
        "penilaian model; sempitkan untuk memutuskan berdasarkan skor saja."
    ),
    "CONV_PROMPTS_LABEL": ":material/edit_note: Templat prompt",
    "CONV_PROMPT_TAB_ANSWER": "Jawaban",
    "CONV_PROMPT_TAB_DECOMPOSE": "Dekomposisi",
    "CONV_PROMPT_TAB_RERANK": "Pemeringkatan ulang",
    "CONV_PROMPT_TAB_FOLLOWUPS": "Pertanyaan lanjutan",
    "CONV_PROMPT_TAB_ANSWERABILITY": "Keterjawaban",
    "CONV_PROMPT_TAB_STATE": "State percakapan",
    "CONV_PROMPT_TAB_MESSAGES": "Pesan",
    "CONV_PROMPT_TAB_WELCOME": "Pesan sambutan",
    "CONV_PROMPT_TAB_ERROR_REPLY": "Pesan kesalahan",
    "CONV_PROMPT_TAB_FOLLOWUP_INTRO": "Pembuka lanjutan",
    "CONV_PROMPT_TAB_NO_FOLLOWUPS": "Pesan tanpa pertanyaan lanjutan",
    "CONV_PROMPT_FIELDS_CAPTION": "Placeholder wajib: {fields}",
    "CONV_PROMPT_FIELDS_HELP": (
        "Placeholder adalah bagian yang otomatis diisi aplikasi sebelum prompt dikirim ke "
        "model — misalnya, {question} menjadi pesan Anda dan {knowledge} menjadi bagian teks "
        "yang ditemukan di dokumen Anda. Pertahankan setiap placeholder yang tercantum di "
        "sini persis seperti tertulis, termasuk kurung kurawalnya, atau bagian prompt itu "
        "tidak akan berfungsi. Anda tetap boleh mengubah kata-kata di sekitarnya atau "
        "mengurutkan ulang."
    ),
    "CONV_PROMPT_STATE_HELP": (
        "Untuk apa prompt ini: setelah tiap jawaban, model bantu membaca pertanyaan Anda dan "
        "jawabannya, lalu memperbarui memori ringkas percakapan — ringkasan beserta entitas "
        "penting, utas terbuka, dan pertanyaan terbaru.\n\n"
        "Ke mana hasilnya dipakai: pada giliran berikutnya memori itu dimasukkan ke prompt "
        "'Dekomposisi' (untuk menafsirkan rujukan seperti 'itu' atau 'tersebut' dan menyusun "
        "pencarian) dan prompt 'Pertanyaan lanjutan' (agar saran tetap relevan) — jadi ia "
        "memengaruhi apa yang dicari dan disarankan, bukan susunan kata jawaban. Memori ini "
        "sengaja tidak dimasukkan ke prompt 'Jawaban': prompt itu sudah melihat giliran terbaru "
        "Anda kata demi kata (opsi 'Giliran terbaru di jawaban'), sehingga memori ringkas hanya "
        "akan mengulanginya di sana. Karena itu ia hanya berpengaruh di tahap yang berjalan — "
        "pemakaian Dekomposisi memerlukan 'Batas dekomposisi' di atas 1, dan pemakaian "
        "Pertanyaan lanjutan memerlukan pertanyaan lanjutan diaktifkan.\n\n"
        "Kapan dijalankan: setelah tiap jawaban, begitu percakapan mencapai giliran 'Mulai "
        "ringkasan memory' di Opsi lanjutan → Memori (giliran awal hanya mencatat pertanyaan "
        "terbaru dan tidak mengirim prompt), dengan 'Batas kata ringkasan' di sana membatasi "
        "panjang ringkasan. Model yang menjalankannya adalah 'Model bantu' di Opsi lanjutan → "
        "Model bantu."
    ),
    "CONV_PROMPT_WELCOME_CAPTION": (
        "Ditampilkan sebagai sapaan asisten di awal percakapan baru. "
        "Satu baris per alternatif — satu dipilih acak."
    ),
    "CONV_PROMPT_ERROR_REPLY_CAPTION": (
        "Ditampilkan di obrolan saat sebuah giliran tak bisa dijawab karena kesalahan. "
        "Satu baris per alternatif — satu dipilih acak."
    ),
    "CONV_PROMPT_FOLLOWUP_INTRO_CAPTION": (
        "Ditampilkan di atas saran pertanyaan lanjutan. Satu baris per alternatif — "
        "satu dipilih acak tiap giliran."
    ),
    "CONV_PROMPT_NO_FOLLOWUPS_CAPTION": (
        "Ditampilkan saat sebuah giliran tak punya saran pertanyaan lanjutan. Satu "
        "baris per alternatif — satu dipilih acak tiap giliran."
    ),
    "CONV_ERROR_REPLY_DEFAULT": (
        "Hmm, saya belum berhasil menyusun jawabannya barusan. Boleh coba lagi sebentar?\n"
        "Maaf, ya — ada yang tersendat di sisi saya. Boleh coba lagi sebentar lagi?\n"
        "Saya menemui kendala mengambil yang saya butuhkan untuk itu. Mari coba lagi nanti.\n"
        "Barusan tidak berjalan seperti harapan. Mau coba sekali lagi?\n"
        "Ada yang menghalangi barusan, jadi saya belum bisa menjawabnya. Coba lagi nanti."
    ),
    "CONV_FOLLOWUP_INTRO_DEFAULT": (
        "Omong-omong, Anda mungkin penasaran soal…\n"
        "Ini membuat saya teringat beberapa hal terkait…\n"
        "Ada beberapa hal lain yang terlintas…\n"
        "Masih ada yang menarik untuk ditelusuri di sini…\n"
        "Selagi membahas ini, Anda mungkin juga bertanya-tanya…"
    ),
    "CONV_NO_FOLLOWUPS_DEFAULT": (
        "Apa lagi yang sedang Anda pikirkan?\n"
        "Ada hal lain yang membuat Anda penasaran?\n"
        "Ada lagi yang ingin Anda telusuri?\n"
        "Dengan senang hati saya lanjutkan — apa lagi yang ingin Anda ketahui?\n"
        "Tanyakan apa saja lagi kapan pun Anda siap."
    ),
    "CONV_PROMPT_SAVE": "Simpan",
    "CONV_PROMPT_RESET": "Reset ke bawaan",
    "CONV_PROMPT_SAVED_TOAST": "Prompt disimpan.",
    "CONV_PROMPT_RESET_TOAST": "Prompt direset ke bawaan.",
    "CONV_PROMPT_INVALID": (
        "Pertahankan placeholder wajib ({fields}) dan hapus kurung kurawal lainnya, lalu simpan lagi."
    ),
    "CONV_INSPECT_EXPANDER": ":material/search: Inspeksi",
    "CONV_TAB_ANSWER": "Jawaban",
    "CONV_TAB_DECOMPOSITION": "Dekomposisi",
    "CONV_TAB_RETRIEVAL": "Retrieval",
    "CONV_TAB_STATE": "State percakapan",
    "CONV_TAB_FOLLOWUPS": "Pertanyaan lanjutan",
    "CONV_TAB_DIAGNOSTICS": "Diagnostik",
    "CONV_DIAGNOSTICS_EMPTY": "Tidak ada peringatan atau kesalahan untuk giliran ini.",
    "CONV_INSPECT_QUESTION": "Pertanyaan Anda",
    "CONV_INSPECT_SUBQUESTIONS": "Sub-pertanyaan",
    "CONV_INSPECT_SUBQUESTIONS_HELP": (
        "Pertanyaan pencarian mandiri hasil pemecahan pesan Anda — masing-masing dicari "
        "terpisah, lalu hasilnya digabungkan."
    ),
    "CONV_INSPECT_SUBQUESTIONS_CAPPED": (
        "Model mengusulkan {proposed}; menampilkan {shown} pertama (batas dekomposisi)."
    ),
    "CONV_INSPECT_DEGRADED": "Perencanaan dilewati atau kembali ke pertanyaan asli.",
    "CONV_INSPECT_RERANKER_USED": "Pemeringkat ulang: {reranker}",
    "CONV_INSPECT_RERANKER_REUSED": "digunakan ulang (tanpa pemeringkatan ulang)",
    "CONV_INSPECT_OVERFLOW": "Peringkat lebih rendah — tidak dikirim ke model ({count})",
    "CONV_INSPECT_RETRIEVAL_HELP": (
        "Bagian teks teratas yang dipakai untuk menjawab — digabung dan dihilangkan "
        "duplikatnya dari semua sub-pertanyaan, lalu diurutkan oleh pemeringkat ulang "
        "(jadi persentase kemiripan bisa tidak menurun berurutan). 'Pemeringkat ulang:' "
        "menyebut apa yang mengurutkannya: off (mempertahankan urutan pencarian), local "
        "(model kecil di perangkat), atau llm (model pembantu yang memeringkat). Tertulis "
        "'digunakan ulang (tanpa pemeringkatan ulang)' saat Anda mengeklik saran pertanyaan "
        "lanjutan: itu menjawab langsung dari bagian teks yang sudah diperiksa untuk "
        "pertanyaan lanjutan tersebut, sehingga perencanaan, pengambilan, dan pemeringkatan "
        "ulang semuanya dilewati — jadi harapkan bagian teks lebih sedikit (kedalaman probe "
        "pertanyaan lanjutan, sering 3 alih-alih Hasil teratas Anda), tanpa lencana "
        "'Bagian N', dan 'Tidak ada prompt yang dikirim' di bawah. Tanda hubung (—) berarti "
        "tidak tercatat (giliran lama yang tersimpan)."
    ),
    "CONV_INSPECT_RETRIEVAL_BYQUERY": "Diambil per sub-pertanyaan",
    "CONV_INSPECT_RETRIEVAL_BYQUERY_HELP": (
        "Bagian teks yang ditemukan tiap sub-pertanyaan, diberi nomor bagian yang sama dengan "
        "kartu hasil dan respons pemeringkat ulang agar bisa Anda cocokkan; satu bagian teks "
        "bisa cocok untuk lebih dari satu sub-pertanyaan."
    ),
    "CONV_INSPECT_STATE_SUMMARY": "Ringkasan",
    "CONV_INSPECT_STATE_ENTITIES": "Entitas",
    "CONV_INSPECT_STATE_THREADS": "Utas terbuka",
    "CONV_INSPECT_STATE_RECENT": "Pertanyaan terbaru",
    "CONV_INSPECT_STATE_EMPTY": "Belum ada memory percakapan.",
    "CONV_INSPECT_STATE_HELP": (
        "Memory percakapan yang berjalan yang dipakai giliran berikutnya untuk memahami "
        "rujukan (seperti 'itu' atau 'tersebut') dan merencanakan pencariannya — ini bukan "
        "bagian dari jawaban itu sendiri. Pertanyaan terbaru adalah bentuk mandiri (sudah "
        "ditulis ulang) dari beberapa pertanyaan terakhir Anda, dicatat otomatis setiap "
        "giliran; sedangkan ringkasan, entitas, dan utas terbuka adalah catatan berjalan "
        "model, diperbarui dari pertanyaan dan jawaban Anda. Model baru mulai meringkas "
        "setelah beberapa giliran pertama (dapat diatur di Opsi lanjutan), jadi giliran awal "
        "hanya mencatat pertanyaan terbaru dan tidak mengirim prompt."
    ),
    "CONV_INSPECT_FOLLOWUPS_NONE": "Tidak ada saran pertanyaan lanjutan untuk giliran ini.",
    "CONV_INSPECT_FOLLOWUPS_HELP": (
        "Ya/Tidak adalah putusannya — apakah pertanyaan lanjutan ini dapat dijawab dari "
        "pengetahuan terindeks Anda. Persentasenya adalah keyakinan: kecocokan pencarian "
        "semantik terbaik pertanyaan lanjutan terhadap koleksi Anda, bukan penilaian model. "
        "Keyakinan yang jelas tinggi mempertahankannya (Ya) dan yang jelas rendah membuangnya "
        "(Tidak) berdasarkan ambang saja — tidak ada prompt yang dikirim. Hanya keyakinan di "
        "ambang batas — yang berada di antara batas buang dan batas simpan, sehingga tidak ada "
        "ambang yang bisa memutuskan — yang diserahkan ke model memakai prompt Keterjawaban. "
        "Itulah sebabnya Pemeriksaan keterjawaban di bawah hanya muncul untuk pertanyaan "
        "lanjutan di ambang batas ini, bukan untuk setiap Ya atau Tidak — dan setiap "
        "pemeriksaan diberi nomor yang cocok dengan baris pertanyaan lanjutan di sini, "
        "sehingga Anda dapat melihat pertanyaan mana yang diperiksa."
    ),
    "CONV_INSPECT_FOLLOWUPS_SCORE_HEADER": "Dapat dijawab · Keyakinan %",
    "CONV_INSPECT_ANSWERABILITY_YES": "Ya",
    "CONV_INSPECT_ANSWERABILITY_NO": "Tidak",
    "CONV_INSPECT_PROMPT_LABEL": "Prompt",
    "CONV_INSPECT_RESPONSE_LABEL": "Respons",
    "CONV_INSPECT_NO_PROMPT": "Tidak ada prompt yang dikirim untuk tahap ini.",
    "CONV_INSPECT_ANSWERABILITY_PROBE": "Pemeriksaan keterjawaban {n}",
    "CONV_META_DECOMPOSE_RETRIEVE": "Dekomposisi / Retrieval",
    "CONV_META_RERANK": "Pemeringkatan ulang",
    "CONV_META_ANSWER": "Jawaban",
    "CONV_META_FOLLOWUPS": "Lanjutan",
    "CONV_META_STATE": "State percakapan",
    "CONV_META_ANSWER_MODEL": "Model jawaban",
    "CONV_META_AUX_MODEL": "Model bantu",
    "CONV_META_RERANKER": "Pemeringkat ulang",
    "CONV_PROCESS_DECOMPOSITION": "Dekomposisi kueri",
    "CONV_PROCESS_RERANKING": "Pemeringkatan ulang",
    "CONV_PROCESS_ANSWER": "Pembuatan jawaban",
    "CONV_PROCESS_FOLLOWUPS": "Saran pertanyaan lanjutan",
    "CONV_PROCESS_ANSWERABILITY": "Pemeriksaan keterjawaban",
    "CONV_PROCESS_STATE": "State percakapan",
    "CONV_PROCESS_MULTI": "{count}× {process}",
    "CONV_TXN_COL_ID": "ID",
    "CONV_HISTORY_PANEL_TITLE": "Riwayat percakapan",
    "CONV_HISTORY_EMPTY": "Giliran tersimpan muncul di sini.",
    "CONV_HISTORY_PIN": "Sematkan",
    "CONV_HISTORY_UNPIN": "Lepas",
    "CONV_HISTORY_REPLAY": "Tanya lagi",
    # ── Form ──────────────────────────────────────────────────────────────
    "FORM_SUBHEADER": "⚙️ Atur crawl Anda",
    "FORM_CAPTION": (
        "Konfigurasikan URL awal, aturan pemfilteran, dan perilaku crawl sebelum memulai."
    ),
    "FORM_EXPANDER_LABEL": "Pengaturan crawl",
    "FORM_URLS_LABEL": "URL Situs Web",
    "FORM_URLS_HELP": (
        "Tempel satu atau lebih halaman awal. "
        "Gunakan satu baris per situs atau pisahkan dengan koma."
    ),
    "FORM_INCLUDE_PATHS_LABEL": "Hanya sertakan pola URL",
    "FORM_INCLUDE_PATHS_HELP": (
        "Biarkan kosong untuk mengizinkan semua halaman di situs yang sama. "
        "Gunakan pola regex untuk tetap di dalam sebuah bagian."
    ),
    "FORM_EXCLUDE_PATHS_LABEL": "Lewati pola URL",
    "FORM_EXCLUDE_PATHS_HELP": "Halaman yang cocok dengan pola regex ini akan dilewati.",
    "FORM_LIMIT_LABEL": "Batas halaman",
    "FORM_LIMIT_HELP": (
        "Anggaran penemuan per-URL: setiap URL situs menemukan hingga sejumlah "
        "halaman ini sebelum berhenti mencari tautan baru, sehingga situs dengan "
        "banyak tautan tidak menghambat yang lain. Halaman yang sudah ditemukan "
        "tetap diselesaikan, jadi totalnya bisa melebihi ini saat merayapi beberapa URL."
    ),
    "FORM_DELAY_LABEL": "Jeda antar halaman",
    "FORM_DELAY_HELP": "Memberi jarak awal halaman untuk mengurangi pemblokiran oleh situs web.",
    "FORM_DEPTH_LABEL": "Kedalaman tautan",
    "FORM_DEPTH_HELP": "Seberapa dalam mengikuti tautan.",
    "FORM_RETRIES_LABEL": "Putaran ulang",
    "FORM_RETRIES_HELP": "Mencoba lagi halaman yang gagal setelah pendinginan.",
    "FORM_OUTPUT_FORMAT_LABEL": "Format keluaran",
    "FORM_OUTPUT_FORMAT_HELP": "Pilih Markdown untuk teks berformat atau TXT untuk teks biasa.",
    "FORM_EXTRACT_MAIN_LABEL": "Konten utama saja",
    "FORM_EXTRACT_MAIN_HELP": (
        "Menyimpan teks artikel/produk dan menghapus sebagian besar menu, footer, dan sidebar."
    ),
    "FORM_SCAN_ONLY_LABEL": "Pindai saja",
    "FORM_SCAN_ONLY_HELP": (
        "Memetakan struktur situs dengan cepat tanpa menyimpan konten halaman apa pun. Crawler "
        "mengunjungi halaman dan mengikuti tautannya untuk membangun tampilan 'alam semesta' 3D, "
        "sehingga Anda bisa melihat seberapa besar situsnya dan URL mana yang perlu dikecualikan "
        "sebelum crawl penuh. Nonaktif secara bawaan. Mengaktifkannya lebih cepat dan tidak "
        "menulis file apa pun, tetapi tetap mengunjungi setiap halaman untuk menemukan tautannya "
        "— jadi lebih cepat, bukan instan. Tips: jalankan pindai dulu, buka 'Explore in 3D', lalu "
        "matikan ini untuk crawl sebenarnya."
    ),
    "FORM_ADVANCED_LABEL": "Opsi lanjutan",
    "FORM_FLUSH_LABEL": "Tulis setiap N halaman",
    "FORM_FLUSH_HELP": "Menulis file yang dihasilkan secara berkala selama crawl.",
    "FORM_MAX_FILE_SIZE_LABEL": "Ukuran file maksimum (MB)",
    "FORM_MAX_FILE_SIZE_HELP": "Membagi keluaran menjadi file yang lebih mudah dibuka dan diunduh.",
    "FORM_WAIT_FOR_LABEL": "Tunggu render tambahan",
    "FORM_WAIT_FOR_HELP": ("Membantu halaman berat JavaScript selesai dimuat sebelum ekstraksi."),
    "FORM_TIMEOUT_LABEL": "Batas waktu halaman",
    "FORM_TIMEOUT_HELP": "Maksimum detik untuk memuat satu halaman.",
    "FORM_ACTIVITY_LOG_LABEL": "Entri log aktivitas",
    "FORM_ACTIVITY_LOG_HELP": (
        "Mengontrol berapa banyak entri terbaru yang ditampilkan di panel Log Aktivitas."
    ),
    "FORM_MAX_CONCURRENT_LABEL": "Pengambilan paralel",
    "FORM_MAX_CONCURRENT_HELP": (
        "Mengambil hingga N halaman yang sudah ditemukan secara bersamaan pada "
        "crawl awal. 5 (default) dapat mempercepat crawl besar pada situs yang "
        "permisif. Gunakan 1 untuk situs yang ketat atau mudah terkena batas "
        "laju. Jeda tetap memberi jarak awal "
        "permintaan; retry tetap serial demi keamanan WAF. Risiko: nilai lebih "
        "tinggi meningkatkan kemungkinan dibatasi kecepatannya atau diblokir. "
        "Minimum: 1. Direkomendasikan: 1-5."
    ),
    "FORM_EXCLUDE_TAGS_LABEL": "Tag HTML yang dihapus",
    "FORM_EXCLUDE_TAGS_HELP": (
        "Nilai umum menghapus menu, skrip, formulir, dan gaya dari teks yang diekstrak."
    ),
    "FORM_INCLUDE_ONLY_TAGS_LABEL": "Hanya simpan tag HTML ini",
    "FORM_INCLUDE_ONLY_TAGS_HELP": (
        "Lanjutan: hanya ekstrak konten dari tag HTML ini. Biarkan kosong untuk penggunaan normal."
    ),
    # ── Action buttons ────────────────────────────────────────────────────
    "BTN_START": "Mulai",
    "BTN_STOP": "Hentikan",
    # ── Stop dialog ───────────────────────────────────────────────────────
    # Note: @st.dialog title is fixed at decoration time and cannot be translated.
    "DIALOG_STOP_BODY": (
        "Hentikan crawl ini sekarang? Ini akan membatalkan halaman yang masih dalam proses."
    ),
    "DIALOG_BTN_KEEP": "Lanjutkan",
    "DIALOG_BTN_STOP": "Hentikan crawl",
    # Vector-indexing stop dialog (reuses DIALOG_BTN_KEEP for "Keep running").
    "VEC_DIALOG_STOP_BODY": (
        "Hentikan pengindeksan sekarang? Ini akan membatalkan dokumen yang masih diproses."
    ),
    "VEC_DIALOG_BTN_STOP": "Hentikan pengindeksan",
    # ── Load session dialog ───────────────────────────────────────────────
    # Note: @st.dialog title is fixed at decoration time and cannot be translated.
    "DIALOG_LOAD_SESSION_ID_LABEL": "ID Sesi",
    "DIALOG_LOAD_SESSION_ID_PLACEHOLDER": "Tempel ID sesi di sini",
    "DIALOG_LOAD_SESSION_ID_HELP": "Masukkan ID sesi dari browser atau komputer lain",
    "DIALOG_LOAD_BTN_CANCEL": "Batal",
    "DIALOG_LOAD_BTN_LOAD": "Muat",
    "DIALOG_LOAD_SESSION_NOT_FOUND": "Sesi '{id}' tidak ditemukan di server ini.",
    "DIALOG_LOAD_SESSION_ALREADY_LOADED": "Sesi '{id}' sudah tersedia. Beralih ke sesi tersebut.",
    "DIALOG_LOAD_SESSION_INVALID_ID": "ID sesi tidak valid.",
    # ── Toast messages ────────────────────────────────────────────────────
    "TOAST_SUCCESS": "{n} halaman berhasil di-crawl",
    "TOAST_FAILED": "{n} halaman gagal di-crawl",
    "TOAST_DISCOVERED": "{n} halaman ditemukan",
    "TOAST_SESSION_CREATED": "Sesi baru berhasil dibuat",
    "TOAST_SESSION_LOADED": "Sesi '{id}' berhasil dimuat.",
    "TOAST_SESSION_EXTENDED": "Sesi diperpanjang — masa berlaku diperbarui ke 7 hari",
    "TOAST_SESSION_EXTEND_FAILED": "Sesi gagal diperpanjang",
    # ── Progress metrics ──────────────────────────────────────────────────
    "METRIC_PROCESSED_LABEL": "📄 Upaya halaman",
    "METRIC_PROCESSED_DELTA_ROUND_INITIAL": "Putaran awal",
    "METRIC_PROCESSED_DELTA_ROUND_RETRY": "Putaran coba ulang {n}",
    "METRIC_PROCESSED_TOOLTIP": (
        "Jumlah upaya saat ini untuk fase crawl yang berjalan. Halaman gagal dapat dicoba lagi selama retry."
    ),
    "METRIC_SUCCESSFUL_LABEL": "✅ Berhasil",
    "METRIC_SUCCESSFUL_DELTA": "{p}% dari upaya",
    "METRIC_SUCCESSFUL_TOOLTIP": "Halaman yang berhasil diproses",
    "METRIC_FAILED_LABEL": "❌ Gagal",
    "METRIC_FAILED_DELTA": "{p}% dari upaya",
    "METRIC_FAILED_TOOLTIP": "Halaman yang gagal selama pemrosesan",
    "METRIC_DISCOVERED_LABEL": "🔎 Ditemukan",
    "METRIC_DISCOVERED_DELTA": "{n} ditemukan, {m} tersisa",
    "METRIC_DISCOVERED_TOOLTIP": "URL yang ditemukan dan diantrekan sejauh ini",
    "METRIC_LIMIT_LABEL": "🔢 Batas",
    "METRIC_LIMIT_TOOLTIP": (
        "Batas penemuan — setelah tercapai, URL baru tidak ditambahkan, "
        "tetapi URL yang sudah ditemukan tetap di-crawl. Ini anggaran per-URL-awal, jadi dengan "
        "beberapa URL awal batas efektifnya adalah jumlah URL × nilai ini (mis. '2 × 10' berarti "
        "2 URL awal, hingga 10 masing-masing)."
    ),
    "METRIC_LIMIT_DELTA_REACHED": "Penemuan dihentikan (batas tercapai)",
    "METRIC_LIMIT_DELTA_MORE": "Menemukan lebih banyak halaman",
    "METRIC_STATE_WORD": "Status",
    "METRIC_STATE_DELTA": "Tahap siklus saat ini",
    "METRIC_STATE_TOOLTIP": "Status siklus hidup crawl saat ini",
    # ── Progress bar labels ───────────────────────────────────────────────
    "DENOM_DISCOVERED": "{n} ditemukan",
    "DENOM_LIMIT": "{n} batas",
    "PROGRESS_ATTEMPTS": "{n} upaya",
    "PROGRESS_COMPLETE": "selesai",
    "PROGRESS_RETRYING": "Sedang retry halaman gagal",
    # ── Progress charts ───────────────────────────────────────────────────
    "CHART_CUMULATIVE_TITLE_SECOND": "Total crawl per detik",
    "CHART_CUMULATIVE_TITLE_MINUTE": "Linimasa kemajuan crawl",
    "CHART_CUMULATIVE_TITLE_HOUR": "Total crawl per jam",
    "CHART_SERIES_LIMIT": "Batas",
    "CHART_SERIES_DISCOVERED": "Ditemukan",
    "CHART_SERIES_SUCCESSFUL": "Berhasil",
    "CHART_SERIES_FAILED": "Gagal",
    "CHART_TIME_UNIT_SECOND": "detik",
    "CHART_TIME_UNIT_MINUTE": "menit",
    "CHART_TIME_UNIT_HOUR": "jam",
    # ── Status line ───────────────────────────────────────────────────────
    "STATUS_CRAWLING": "Merayapi: {url_html}",
    "STATUS_ELAPSED": "Waktu berlalu: {elapsed}",
    "STATUS_NEXT_URL": "Berikutnya: {url_html}",
    "STATUS_ACTIVE_FETCHES": "Pengambilan aktif ({count} dari {max} dikonfigurasi)",
    "STATUS_NEXT_FETCHES": "Berikutnya ({count})",
    "STATUS_MORE_URLS": "+{count} lainnya",
    # ── ETA phrases ───────────────────────────────────────────────────────
    "ETA_ESTIMATING": "Mengestimasi...",
    "ETA_LESS_THAN_MINUTE": "Kurang dari satu menit lagi",
    "ETA_MINUTES": "Sekitar {n} menit lagi",
    "ETA_HOURS_MINUTES": "Sekitar {h}j {m}m lagi",
    # ── State banners ─────────────────────────────────────────────────────
    "BANNER_FAILED": "🔴 Gagal — pemrosesan mengalami kesalahan",
    "BANNER_CANCEL_REQUESTED": "🟡 Penghentian diminta — menunggu worker selesai",
    "BANNER_STOPPED": "🟡 Dihentikan — file yang dihasilkan tetap tersedia",
    # ── Error messages ────────────────────────────────────────────────────
    "ERROR_NO_ACTIVE_CRAWL": "Tidak ada crawl yang aktif untuk dihentikan.",
    "ERROR_CRAWL_ALREADY_RUNNING": "Crawl sudah berjalan di sesi browser ini.",
    "ERROR_SESSION_STORAGE_WRITE": (
        "Penyimpanan browser tidak tersedia. Aktifkan local storage di browser ini lalu "
        "muat ulang halaman."
    ),
    "ERROR_CRAWL_FAILED_FALLBACK": "Crawl gagal.",
    # ── Activity log ──────────────────────────────────────────────────────
    "ACTIVITY_LOG_HEADER": "Log aktivitas",
    # ── Authentication (crawl credentials) ────────────────────────────────
    "AUTH_PANEL_LABEL": "Autentikasi",
    "AUTH_HTTP_TITLE": "Autentikasi HTTP",
    "AUTH_HTTP_SUBTITLE": "Tambahkan kredensial Basic atau Bearer untuk halaman HTTP yang dilindungi.",
    "AUTH_HTTP_HINT": (
        "Basic mengirim nama pengguna dan kata sandi; Bearer mengirim token. Prefiks URL "
        "menentukan kredensial mana yang dipakai suatu crawl (dicocokkan dengan URL awal "
        "Anda; prefiks paling spesifik menang). Kredensial terpilih lalu dikirim pada "
        "setiap permintaan dalam crawl itu, jadi tambahkan kredensial hanya untuk situs "
        "yang Anda percaya."
    ),
    "AUTH_ADD_BUTTON": "Tambah kredensial",
    "AUTH_COL_NAME": "Nama",
    "AUTH_COL_TYPE": "Jenis autentikasi",
    "AUTH_COL_CREATED": "Dibuat pada",
    "AUTH_TABLE_EMPTY": "Belum ada kredensial.",
    "AUTH_TYPE_BEARER": "Bearer",
    "AUTH_TYPE_BASIC": "Basic",
    "AUTH_DIALOG_ADD_HTTP_TITLE": "Tambah kredensial HTTP",
    "AUTH_FIELD_NAME": "Nama kredensial",
    "AUTH_FIELD_NAME_PLACEHOLDER": "mis. Token situs dokumentasi",
    "AUTH_FIELD_AUTH_TYPE": "Jenis autentikasi",
    "AUTH_FIELD_BEARER_TOKEN": "Token Bearer",
    "AUTH_FIELD_BEARER_TOKEN_PLACEHOLDER": "Tempel token bearer",
    "AUTH_FIELD_BASIC_CREDS": "Kredensial (username:password)",
    "AUTH_FIELD_BASIC_CREDS_PLACEHOLDER": "username:password",
    "AUTH_FIELD_BASIC_HELP": "Masukkan sebagai username:password.",
    "AUTH_FIELD_URL_PREFIXES": "Prefiks URL",
    "AUTH_FIELD_URL_PREFIXES_PLACEHOLDER": "https://site.com/docs, https://site.com/api",
    "AUTH_FIELD_URL_PREFIXES_HELP": (
        "Daftar prefiks alamat yang dipisahkan koma tempat kredensial ini berlaku, mis. "
        "https://site.com/docs."
    ),
    "AUTH_CREATE_BUTTON": "Buat",
    "AUTH_ERR_REQUIRED": "Harap isi semua kolom yang wajib.",
    "AUTH_ERR_INVALID": "Harap periksa kolom lalu coba lagi.",
    "AUTH_DELETE_DIALOG_TITLE": "Hapus kredensial",
    "AUTH_DELETE_DIALOG_BODY": "Hapus {count} kredensial terpilih? Tindakan ini tidak dapat dibatalkan.",
    "AUTH_DELETE_CONFIRM": "Hapus",
    "AUTH_DELETE_CANCEL": "Simpan",
    "AUTH_DELETE_SELECTED": "Hapus kredensial terpilih",
    # ── Files section ─────────────────────────────────────────────────────
    "FILES_HEADER": "Detail File",
    "FILES_CRAWL_RESULT_LABEL": "📁 Berkas & folder",
    "FILES_DOWNLOADS_SUBHEADER": "🗂️ File Output",
    "FILES_COL_NAME": "File",
    "FILES_COL_TYPE": "Tipe",
    "FILES_COL_SIZE": "Ukuran (MB)",
    "FILES_COL_MODIFIED": "Dimodifikasi",
    "FILES_DOWNLOAD_TOO_LARGE": "{file} terlalu besar untuk diunduh dari aplikasi.",
    "FILES_EXPLORE_3D_LABEL": "Jelajahi dalam 3D",
    "FILES_EXPLORE_3D_HELP": "Jelajahi halaman hasil crawl sebagai jagat 3D interaktif (membuka tab baru)",
    "FILES_DOWNLOADS_IN_PROGRESS": "Crawl sedang berjalan — file muncul seiring halaman diproses.",
    "FILES_DOWNLOADS_SUBTITLE": "Pratinjau atau unduh file crawl Anda di bawah ini.",
    "FILES_PREVIEW_BUTTON": ":material/visibility:",
    "FILES_PREVIEW_HELP": "Pratinjau {file}",
    "FILES_PREVIEW_PATH": "Path: {path}",
    "FILES_PREVIEW_SIZE": "Ukuran: {size_kib} KiB",
    "FILES_PREVIEW_MODIFIED_AT": "Terakhir dimodifikasi: {value}",
    "FILES_PREVIEW_CREATED_AT": "Dibuat: {value}",
    "FILES_PREVIEW_UNSUPPORTED": "Pratinjau hanya tersedia untuk file berbasis teks. {file} tidak bisa dipratinjau.",
    "FILES_PREVIEW_MISSING": "File yang dipilih sudah tidak tersedia: {file}",
    "FILES_PREVIEW_READ_ERROR": "Tidak dapat membaca file untuk pratinjau: {file}",
    "FILES_PREVIEW_EMPTY": "{file} kosong.",
    "FILES_PREVIEW_TRUNCATED": "Pratinjau dibatasi pada {limit_kib} KiB pertama.",
    "FILES_DELETE_DIALOG_CANCEL": "Simpan",
    "FILES_DOWNLOAD_ZIP_BUTTON": ":material/download: Ekspor",
    "FILES_DOWNLOAD_ZIP_HELP": "Ekspor folder {folder} sebagai zip bertanda tangan yang bisa diimpor di instance lain",
    "FILES_DOWNLOAD_ZIP_TOO_LARGE": "Folder {folder} terlalu besar untuk diekspor sebagai zip.",
    "FILES_EXPORT_PREPARING": "Menyiapkan ekspor {folder}\u2026",
    "FILES_EXPORT_DOWNLOAD_STARTED": "Unduhan akan dimulai otomatis \u2014 gunakan tombol di atas jika tidak.",
    "FILES_DELETE_FOLDER_BUTTON": "Hapus folder ini",
    "FILES_DELETE_FOLDER_HELP": "Hapus permanen folder {folder} dan semua isinya.",
    "FILES_DELETE_FOLDER_DIALOG_TITLE": "Hapus folder?",
    "FILES_DELETE_FOLDER_DIALOG_BODY": (
        "Hapus permanen **{folder}** dan semua berkas di dalamnya? Tindakan ini tidak "
        "bisa dibatalkan — pastikan Anda sudah mengunduh yang ingin disimpan."
    ),
    "FILES_DELETE_FOLDER_DIALOG_CONFIRM": "Hapus folder",
    "FILES_DELETE_BLOCKED_TITLE": "Tidak bisa menghapus indeks ini",
    "FILES_DELETE_BLOCKED_BODY": (
        "Vector index ini dipakai oleh {count} build dari Langkah 5. Hapus build tersebut "
        "dulu, lalu coba lagi \u2014 menghapus indeks sekarang akan merusaknya."
    ),
    "FILES_DELETE_BLOCKED_ITEM": "{name} \u00b7 showcase `{slug}`",
    "FILES_DELETE_BLOCKED_CLOSE": "Tutup",
    "FILES_RENAME_FOLDER_BUTTON": "Ganti nama folder ini",
    "FILES_RENAME_FOLDER_HELP": (
        "Beri folder {folder} nama yang lebih jelas. Jenis dan nomornya tetap sama."
    ),
    "FILES_RENAME_FOLDER_DIALOG_TITLE": "Ganti nama folder?",
    "FILES_RENAME_FOLDER_INPUT_LABEL": "Nama baru",
    "FILES_RENAME_FOLDER_DIALOG_CANCEL": "Batal",
    "FILES_RENAME_FOLDER_DIALOG_CONFIRM": "Konfirmasi",
    "FILES_RENAME_DUPLICATE_ERROR": ("Folder bernama **{name}** sudah ada. Pilih nama lain."),
    "FILES_RENAME_INVALID_ERROR": "Gunakan hanya huruf, angka, garis bawah, dan tanda hubung.",
    "FILES_RENAME_BLOCKED_TITLE": "Tidak bisa mengganti nama indeks ini",
    "FILES_RENAME_BLOCKED_BODY": (
        "Vector index ini dipakai oleh {count} build dari Langkah 5. Mengganti namanya akan "
        "merusaknya \u2014 hapus build tersebut dulu, lalu coba lagi."
    ),
    "FILES_UPLOAD_BUTTON": ":material/upload: Impor",
    "FILES_UPLOAD_BUTTON_HELP": "Impor zip folder yang diekspor dari aplikasi ini",
    "FILES_UPLOAD_DIALOG_TITLE": "Unggah zip folder",
    "FILES_UPLOAD_PROMPT": "Pilih zip yang Anda unduh dari Berkas Keluaran aplikasi ini.",
    "FILES_UPLOAD_INVALID": (
        "Zip ini tidak bisa diunggah. Gunakan zip yang diunduh dari instance aplikasi dengan "
        "kunci yang sama, tanpa perubahan — unduh ulang lalu coba lagi."
    ),
    "FILES_UPLOAD_CONFIRM_BODY": (
        "Terverifikasi. Agar tidak bentrok dengan folder yang ada, akan ditambahkan sebagai "
        "**{folder}**. Lanjutkan?"
    ),
    "FILES_UPLOAD_CONFIRM": "Unggah",
    "FILES_UPLOAD_CANCEL": "Batal",
    "FILES_UPLOAD_SUCCESS": "Unggahan selesai — menambahkan {folder}.",
    "FILES_UPLOAD_HISTORY_IMPORT_BODY": "Terverifikasi. Akan diimpor sebagai **{folder}**. Lanjutkan?",
    "FILES_UPLOAD_HISTORY_OVERWRITE_BODY": (
        "**{folder}** sudah berisi data. Mengimpor akan menggantinya — riwayat saat ini "
        "dihapus permanen. Lanjutkan?"
    ),
    "FILES_UPLOAD_HISTORY_OVERWRITE_CONFIRM": "Ganti",
    "FILES_SAMPLE_PANEL_TITLE": ":material/dataset: Data contoh",
    "FILES_SAMPLE_PANEL_CAPTION": (
        "Impor crawl atau indeks siap pakai untuk melewati Langkah 1-2 dan langsung "
        "ke Pencarian semantik."
    ),
    "FILES_SAMPLE_CATEGORY_CRAWL_RESULTS": "Hasil crawl",
    "FILES_SAMPLE_CATEGORY_VECTOR_INDEXES": "Indeks vektor",
    "FILES_SAMPLE_IMPORT_HELP": "Impor contoh ini ke sesi Anda",
    "FILES_SAMPLE_IMPORT_SUCCESS": "Contoh diimpor sebagai {folder} — buka Berkas & folder untuk memakainya.",
    # ── Ready result download ──────────────────────────────────────────
    "READY_RESULT_HEADER": "📦 Hasil crawl siap",
    "READY_RESULT_SINGLE_SUBTITLE": "1 file berhasil siap diunduh",
    "READY_RESULT_ZIP_SUBTITLE": "{count} file berhasil — dikemas dalam satu zip",
    "READY_RESULT_DOWNLOAD_BUTTON": "⬇ Unduh",
    "READY_RESULT_TOO_LARGE": "Output terlalu besar untuk diunduh dari aplikasi — gunakan daftar file di bawah.",
    # ── Portfolio footer ─────────────────────────────────────────────────
    "FOOTER_BUILT_BY": "Dibuat oleh {author}",
    "FOOTER_TAGLINE": "Playground crawl-to-RAG dengan bantuan AI",
    "FOOTER_LINK_LINKEDIN": "LinkedIn",
    "FOOTER_LINK_GITHUB": "GitHub",
    "FOOTER_LINK_README": "Baca dokumentasi",
    "FOOTER_LINK_STREAMLIT_README": "Panduan app",
    # ── Portfolio modal ──────────────────────────────────────────────────
    "PORTFOLIO_MODAL_TITLE": "👋 Hai, saya {author}",
    "PORTFOLIO_MODAL_SUBTITLE": "Playground praktik langsung untuk belajar RAG",
    "PORTFOLIO_MODAL_BODY": (
        "Ini playground open-source untuk belajar Retrieval-Augmented "
        "Generation secara langsung dari hulu ke hilir. Aplikasinya meng-crawl "
        "situs web menjadi Markdown yang rapi, membangun vector index, lalu "
        "memungkinkan kamu menjalankan semantic search, tanya jawab RAG, dan "
        "conversational RAG multi-giliran — semuanya dalam satu alur terpandu."
    ),
    "PORTFOLIO_MODAL_CTA": (
        "Kalau ini berguna atau sekadar bikin penasaran, sapa saya di LinkedIn "
        "atau beri star repo-nya di GitHub ⭐. Saya selalu senang bertukar "
        "catatan soal RAG dan berbagi rencana berikutnya."
    ),
    "PORTFOLIO_MODAL_LINK_LINKEDIN": "Terhubung di LinkedIn",
    "PORTFOLIO_MODAL_LINK_GITHUB": "Beri star repo GitHub",
    "PORTFOLIO_MODAL_LINK_README": "Baca dokumentasi",
    "PORTFOLIO_MODAL_LINK_STREAMLIT_README": "Panduan developer app",
    "PORTFOLIO_MODAL_CLOSE_LABEL": "Tutup",
    "PORTFOLIO_MODAL_PHOTO_ALT": "Foto profil {author}",
    # ── Vector index (Step 2) ─────────────────────────────────────────────
    "VEC_SECTION_HEADER": ":material/database: Bangun basis pengetahuan yang dapat dicari",
    "VEC_SECTION_CAPTION": (
        "Pilih file sumber Anda, atur cara teks dipecah dan di-embed, lalu bangun vector "
        "database yang bisa Anda cari dan tanyakan."
    ),
    "VEC_SOURCES_LABEL": "File hasil crawl",
    "VEC_SOURCES_HELP": (
        "File Markdown, teks, atau ZIP dari Langkah 1. File ZIP hanya menyumbang anggota "
        ".md dan .txt."
    ),
    "VEC_SOURCES_EMPTY": "Belum ada hasil crawl. Jalankan Langkah 1 dahulu atau unggah file di bawah.",
    "VEC_UPLOAD_LABEL": "Unggah file",
    "VEC_UPLOAD_HELP": "Tambahkan file .md, .txt, atau .zip Anda untuk diindeks bersama hasil crawl.",
    "VEC_CHUNK_SIZE_LABEL": "Ukuran chunk",
    "VEC_CHUNK_SIZE_HELP": (
        "Sebelum diindeks, setiap dokumen dipotong menjadi bagian-bagian kecil yang disebut "
        "'chunk'. Ini adalah ukuran terbesar satu chunk, dihitung dalam karakter. Chunk kecil "
        "(mis. 300) menunjuk kalimat secara tepat tetapi bisa kehilangan konteks di sekitarnya; "
        "chunk besar (mis. 1200) menjaga lebih banyak konteks tetapi membuat tiap kecocokan "
        "kurang presisi. Bawaan 600."
    ),
    "VEC_CHUNK_OVERLAP_LABEL": "Tumpang tindih chunk",
    "VEC_CHUNK_OVERLAP_HELP": (
        "Saat dokumen dipecah menjadi chunk, sebanyak ini karakter dari akhir satu chunk "
        "diulang di awal chunk berikutnya. Tumpang-tindih ini mencegah sebuah gagasan terpotong "
        "di batas chunk, sehingga kalimat yang terbelah antara dua chunk tetap bisa ditemukan. "
        "Terlalu banyak hanya menyimpan teks ganda. Bawaan 100."
    ),
    "VEC_WORKERS_LABEL": "Pekerja",
    "VEC_WORKERS_HELP": (
        "Berapa banyak chunk yang diubah menjadi vektor secara bersamaan (1-8). Lebih tinggi "
        "lebih cepat saat memakai model embedding cloud pada banyak dokumen; model offline "
        "lokal selalu berjalan satu per satu, jadi ini tidak berpengaruh padanya. Mulai dari "
        "kecil dan naikkan bila pengindeksan terasa lambat."
    ),
    "VEC_EMBEDDING_MODEL_LABEL": "Model embedding",
    "VEC_EMBEDDING_MODEL_HELP": "Model yang mengubah teks menjadi vektor numerik yang dapat dicari. Model cloud (☁️‣🔑) berjalan di cloud dan memerlukan API key atau kredensial di file konfigurasi — lihat README untuk cara mengaturnya. Jika model yang dipilih tidak tersedia (kunci API, kredensial, atau internet tidak ada), pengindeksan berhenti dengan kesalahan dan Anda dapat beralih ke model lokal luring (all-MiniLM-L6-v2) yang berjalan di mesin ini dan tidak memerlukan penyiapan — model diunduh sekali (sekitar 80 MB) saat pertama kali, lalu bekerja luring.",
    "VEC_MODEL_TAG_LOCAL": "💻 Lokal",
    "VEC_MODEL_TAG_CLOUD": "☁️‣🔑",
    "VEC_EMBEDDING_DIMENSION_LABEL": "Dimensi embedding",
    "VEC_EMBEDDING_DIMENSION_HELP": (
        "Embedding mengubah tiap chunk menjadi deret angka yang menangkap maknanya; ini adalah "
        "panjang deret itu. Dimensi lebih banyak bisa menangkap makna lebih halus tetapi butuh "
        "lebih banyak ruang dan lebih lambat dicari; lebih sedikit lebih ringan dan cepat. "
        "Biarkan pada bawaan model kecuali ada alasan untuk mengubah. Bawaan 512."
    ),
    "VEC_LANGUAGE_LABEL": "Bahasa",
    "VEC_LANGUAGE_HELP": (
        "Bahasa utama dokumen Anda (mis. Inggris). Ini petunjuk yang membantu aplikasi memecah "
        "dan mencocokkan teks dengan benar — terutama untuk bahasa yang tidak memberi spasi "
        "antar kata. Setel ke bahasa yang paling banyak dipakai di konten Anda."
    ),
    "VEC_ERROR_NO_INPUTS": "Pilih minimal satu hasil crawl atau unggah file sebelum mengindeks.",
    "VEC_ERROR_ALREADY_RUNNING": "Sebuah pekerjaan pengindeksan sedang berjalan.",
    "VEC_ERROR_NO_ACTIVE_INDEX": "Tidak ada pekerjaan pengindeksan aktif untuk dihentikan.",
    "VEC_PROGRESS_HEADER": "\u23f3 Progres pengindeksan",
    "VEC_STATUS_RUNNING": "Pengindeksan sedang berlangsung\u2026",
    "VEC_STATUS_CHUNKS": "Terindeks {processed} dari {total} chunk",
    "VEC_STAGE_RESOLVING_MODEL": "Menyiapkan model embedding\u2026",
    "VEC_STAGE_LOADING": "Memuat dokumen\u2026",
    "VEC_STAGE_CHUNKING": "Memecah teks menjadi chunk\u2026",
    "VEC_STAGE_EMBEDDING": "Meng-embed chunk\u2026",
    "VEC_STAGE_SAVING": "Menyimpan vector index\u2026",
    "VEC_RESULT_SUCCESS": "Pengindeksan selesai \u2014 {files} file, {chunks} chunk.",
    "VEC_RESULT_FAILED": "Pengindeksan gagal.",
    "VEC_RESULT_CANCELLED": "Pengindeksan dihentikan.",
    "VEC_RESULT_SKIPPED": "{count} file dilewati.",
    "VEC_RESULT_WARNINGS_LABEL": "Peringatan",
    "VEC_RESULT_ERRORS_LABEL": "Kesalahan",
    "VEC_ERROR_SSL_HINT": (
        "Ini tampak seperti masalah sertifikat jaringan saat pengunduhan model sekali "
        "pakai. Model lokal mengunduh sekali melalui internet. Di jaringan perusahaan, "
        "atur SSL_CERT_FILE atau REQUESTS_CA_BUNDLE ke berkas sertifikat organisasi Anda, "
        "atau jalankan sekali di jaringan tanpa batasan."
    ),
    "VEC_ERROR_OPENAI_KEY_HINT": (
        "Embedding OpenAI memerlukan kunci API. Setel OPENAI_API_KEY di berkas .env "
        "(atau environment) lalu mulai ulang aplikasi \u2014 atau pilih model offline "
        "lokal, yang tidak memerlukan kunci atau internet."
    ),
    "VEC_ERROR_AWS_CREDENTIALS_HINT": (
        "Embedding Amazon Titan memerlukan kredensial AWS. Setel AWS_ACCESS_KEY_ID, "
        "AWS_SECRET_ACCESS_KEY, dan AWS_REGION (atau AWS_PROFILE) di berkas .env lalu "
        "mulai ulang aplikasi \u2014 atau pilih model offline lokal, yang tidak "
        "memerlukan kredensial atau internet."
    ),
    "VEC_ERROR_EMBEDDING_FAILED_HINT": (
        "Layanan embedding tidak dapat dijangkau. Periksa koneksi internet serta proxy "
        "atau firewall, lalu coba lagi \u2014 atau pilih model offline lokal, yang "
        "berjalan tanpa internet."
    ),
    "VEC_ERROR_MODEL_UNAVAILABLE_HINT": (
        "Model embedding yang dipilih tidak tersedia. Pastikan paket penyedia dan "
        "kredensialnya terpasang serta terkonfigurasi \u2014 atau pilih model offline "
        "lokal, yang tidak memerlukan penyiapan."
    ),
    # ── State display labels ──────────────────────────────────────────────
    "STATE_LABELS": {
        "idle": "Siap",
        "running": "Berjalan",
        "failed": "Gagal",
        "completed": "Selesai",
        "cancel_requested": "Pembatalan Diminta",
        "stopped": "Dihentikan",
    },
    # ── Kode pesan library (terjemahan; kode yang tidak ada pakai teks library) ─
    "MESSAGE_CODES": {
        "rag.model_unavailable": (
            "Konfigurasikan model cloud untuk menghasilkan jawaban (Langkah 4–5 "
            "membutuhkannya; Langkah 1–3 berjalan offline). Model {model} tidak tersedia: {detail}"
        ),
        "rag.progress.plan": ":material/account_tree: Memecah pertanyaan Anda…",
        "rag.progress.retrieve": ":material/search: Mencari di basis pengetahuan…",
        "rag.progress.rerank": ":material/sort: Mengurutkan hasil terbaik…",
        "rag.progress.answer": ":material/edit_note: Menulis jawaban…",
        "rag.progress.state": ":material/check_circle: Menyelesaikan…",
        "crawl.browser_missing": (
            "Binari browser Playwright tidak ada di lingkungan Python ini. "
            "Instal Chromium lalu coba crawl lagi:\n"
            "playwright install --with-deps chromium"
        ),
        "crawl.engine_missing": (
            'Mesin crawler belum terpasang. Instal dengan: pip install "rag-playground[crawl]"'
        ),
        "crawl.ssl_certificate": (
            "Tidak dapat melakukan crawl karena sertifikat TLS/SSL tidak dapat "
            "diverifikasi: {detail}"
        ),
        "crawl.crawl_failed": "Crawl tidak dapat diselesaikan: {detail}",
        "crawl.ocr_unavailable": (
            "Sebagian halaman PDF berupa gambar hasil pindai, tetapi OCR tidak "
            "tersedia karena Tesseract belum terpasang, sehingga teks pada halaman "
            "tersebut tidak dapat diekstrak."
        ),
        "crawl.blocked_backoff": (
            "Situs tampaknya memblokir akses otomatis; "
            "berhenti sejenak sekitar {wait_seconds:.0f}d sebelum melanjutkan."
        ),
        "vector.missing_openai_key": ("Model embedding OpenAI memerlukan kunci API: {detail}"),
        "vector.missing_aws_credentials": (
            "Model embedding Amazon Titan memerlukan kredensial AWS: {detail}"
        ),
        "vector.dimension_mismatch": (
            "Dimensi embedding {requested_dimension} tidak didukung oleh "
            "{model!r}; menggunakan {actual_dimension}."
        ),
        "vector.no_readable_content": (
            "Tidak ada konten .md atau .txt yang dapat dibaca pada input yang dipilih."
        ),
        "vector.no_chunks": "Input yang dipilih tidak menghasilkan potongan teks untuk diindeks.",
        "vector.cancelled_partial": "Pengindeksan dibatalkan; hasil sebagian telah disimpan.",
        "vector.cancelled_before_chunking": ("Pengindeksan dibatalkan sebelum pemotongan dimulai."),
        "vector.skipped_unsupported_file": "Melewati berkas yang tidak didukung: {file}",
        "vector.file_unreadable": "Tidak dapat membaca {file}: {detail}",
        "vector.archive_unreadable": "Tidak dapat membaca arsip {file}: {detail}",
        "vector.archive_empty": "Tidak ada berkas .md atau .txt di {file}",
        "vector.ssl_certificate": (
            "Tidak dapat menjangkau layanan embedding karena sertifikat TLS/SSL-nya "
            "tidak dapat diverifikasi: {detail}"
        ),
        "vector.embedding_failed": "Embedding atau penyimpanan gagal: {detail}",
        "vector.model_unavailable": "Model embedding tidak tersedia: {detail}",
        "vector.chunking_failed": "Pemotongan gagal: {detail}",
    },
}
