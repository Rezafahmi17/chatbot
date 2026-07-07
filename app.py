import os
import json
import datetime as dt
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()
st.set_page_config(
    page_title="EduMate AI",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).parent
KNOWLEDGE_PATH = APP_DIR / "data" / "knowledge_base.txt"


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #1a1918;
        color: #eeece7;
    }

    /* ---- hide default streamlit chrome we don't need ---- */
    #MainMenu, footer { visibility: hidden; }

    /* ---- sidebar ---- */
    [data-testid="stSidebar"] {
        background: #171615;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        font-weight: 600;
        color: #eeece7;
    }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {
        color: #b8b5ae;
    }

    /* ---- landing / welcome state ---- */
    .landing-wrap {
        max-width: 720px;
        margin: 9vh auto 2.2rem auto;
        text-align: center;
    }
    .landing-title {
        font-family: 'Source Serif 4', serif;
        font-size: clamp(2rem, 4vw, 2.7rem);
        font-weight: 600;
        color: #f3f1ec;
        margin-bottom: 0.6rem;
    }
    .landing-title .spark {
        color: #d97757;
        margin-right: 0.35rem;
    }
    .landing-sub {
        color: #9c9891;
        font-size: 1rem;
        max-width: 560px;
        margin: 0 auto;
    }

    /* quick-start buttons */
    div[data-testid="column"] .stButton > button {
        background: #232220;
        border: 1px solid rgba(255,255,255,0.08);
        color: #d8d5cf;
        border-radius: 999px;
        padding: 0.55rem 1rem;
        font-size: 0.88rem;
        font-weight: 500;
        transition: background 0.15s ease;
    }
    div[data-testid="column"] .stButton > button:hover {
        background: #2e2c29;
        border-color: rgba(255,255,255,0.16);
        color: #f3f1ec;
    }

    /* ---- chat messages: strip default avatars for a cleaner look ---- */
    [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessageAvatarAssistant"] {
        display: none !important;
    }
    [data-testid="stChatMessage"] {
        background: transparent;
        border: none;
        padding: 0.35rem 0;
        max-width: 760px;
        margin: 0 auto;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"]) {
        gap: 0;
    }

    /* user bubble vs assistant plain text */
    [data-testid="stChatMessage"]:has(+ [data-testid="stChatMessage"]) {
        margin-bottom: 0.2rem;
    }

    .stChatMessage p, [data-testid="stChatMessageContent"] p {
        color: #e7e4dd;
        font-size: 0.98rem;
        line-height: 1.6;
    }

    /* chat input */
    [data-testid="stChatInput"] {
        max-width: 760px;
        margin: 0 auto;
    }
    [data-testid="stChatInput"] textarea {
        background: #232220 !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 20px !important;
        color: #f3f1ec !important;
    }

    .footnote {
        text-align: center;
        color: #6f6b64;
        font-size: 0.78rem;
        margin-top: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_knowledge_base() -> str:
    if KNOWLEDGE_PATH.exists():
        return KNOWLEDGE_PATH.read_text(encoding="utf-8")
    return ""


def retrieve_context(question: str, top_k: int = 3) -> str:
    """RAG-lite sederhana berbasis keyword agar chatbot punya konteks lokal."""
    kb = load_knowledge_base()
    if not kb.strip():
        return ""

    chunks = [chunk.strip() for chunk in kb.split("\n\n") if chunk.strip()]
    words = set(question.lower().replace("?", "").replace(",", "").split())
    scored = []
    for chunk in chunks:
        score = sum(1 for w in words if w in chunk.lower())
        if score > 0:
            scored.append((score, chunk))

    scored.sort(reverse=True, key=lambda x: x[0])
    selected = [chunk for _, chunk in scored[:top_k]]
    return "\n\n".join(selected)


def build_system_prompt(tone: str, domain: str, output_style: str, use_recommendation: bool) -> str:
    recommendation_rule = ""
    if use_recommendation:
        recommendation_rule = """
        Di akhir jawaban, berikan rekomendasi langkah belajar/praktik berikutnya yang singkat dan relevan.
        """

    return f"""
    Kamu adalah EduMate AI, chatbot pendamping belajar berbasis LLM untuk mahasiswa dan calon data scientist.

    Use case utama:
    - Education bot untuk membantu belajar Data Science, Python, SQL, Machine Learning, dan penyusunan project.
    - Personal productivity assistant untuk membuat roadmap belajar, ide final project, checklist, dan latihan soal.

    Konfigurasi persona:
    - Gaya bahasa: {tone}
    - Fokus domain: {domain}
    - Format jawaban: {output_style}

    Aturan jawaban:
    1. Jawab dalam Bahasa Indonesia yang jelas, ramah, dan mudah dipahami.
    2. Sesuaikan kedalaman jawaban dengan level mahasiswa pemula hingga menengah.
    3. Jika pertanyaan berhubungan dengan coding, berikan contoh kode yang rapi dan aman.
    4. Jika informasi pengguna kurang jelas, berikan asumsi yang wajar lalu lanjutkan jawaban.
    5. Jangan mengarang data pribadi, API key, URL GitHub, atau fakta yang tidak diberikan pengguna.
    6. Untuk pertanyaan akademik, bantu menjelaskan konsep, bukan sekadar memberi jawaban mentah.
    {recommendation_rule}
    """


def get_api_key() -> str | None:
    # Prioritas: Streamlit secrets, environment variable, lalu input sidebar.
    try:
        key_from_secrets = st.secrets.get("GEMINI_API_KEY")
        if key_from_secrets:
            return key_from_secrets
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY")


def to_gemini_contents(messages: list[dict]) -> list[types.Content]:
    contents: list[types.Content] = []
    for msg in messages:
        if msg["role"] == "system":
            continue
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part(text=msg["content"])],
            )
        )
    return contents


def ask_gemini(
    api_key: str,
    model_name: str,
    system_prompt: str,
    history: list[dict],
    user_prompt: str,
    temperature: float,
    top_p: float,
    max_tokens: int,
    use_memory: bool,
) -> str:
    client = genai.Client(api_key=api_key)
    retrieved_context = retrieve_context(user_prompt)

    context_block = ""
    if retrieved_context:
        context_block = f"""
        Konteks lokal dari knowledge base aplikasi:
        {retrieved_context}
        """

    full_system_prompt = system_prompt + "\n" + context_block

    messages_for_model = []
    if use_memory:
        messages_for_model.extend(history[-10:])
    messages_for_model.append({"role": "user", "content": user_prompt})

    response = client.models.generate_content(
        model=model_name,
        contents=to_gemini_contents(messages_for_model),
        config=types.GenerateContentConfig(
            system_instruction=full_system_prompt,
            temperature=temperature,
            top_p=top_p,
            max_output_tokens=max_tokens,
        ),
    )

    return (response.text or "Maaf, saya belum mendapatkan respons dari model.").strip()


def init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


init_session_state()

with st.sidebar:
    st.markdown("## Konfigurasi Chatbot")
    st.caption("Atur parameter sesuai ketentuan final project.")

    api_key = get_api_key()

    model_name = st.text_input("Model Gemini", value="gemini-2.5-flash")

    tone = st.selectbox(
        "Gaya Bahasa",
        ["Santai, ramah, dan memotivasi", "Formal akademik", "Singkat, tegas, dan langsung praktik"],
        index=0,
    )

    domain = st.selectbox(
        "Domain Pengetahuan",
        ["Data Science", "Python Programming", "SQL dan Database", "Machine Learning", "Final Project Assistant"],
        index=0,
    )

    output_style = st.selectbox(
        "Format Jawaban",
        ["Ringkas + poin penting", "Langkah demi langkah", "Penjelasan lengkap + contoh", "Checklist tugas"],
        index=1,
    )

    st.markdown("### Parameter LLM")
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.05,
        help="Semakin tinggi, jawaban semakin kreatif. Semakin rendah, jawaban lebih stabil.",
    )
    top_p = st.slider("Top-p", 0.1, 1.0, 0.9, 0.05)
    max_tokens = st.slider("Max Output Tokens", 256, 4096, 1200, 128)

    st.markdown("### Fitur Tambahan")
    use_memory = st.toggle("Aktifkan memory percakapan", value=True)
    use_recommendation = st.toggle("Tambahkan rekomendasi belajar", value=True)

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Reset", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_prompt = None
            st.rerun()
    with col_b:
        chat_json = json.dumps(st.session_state.messages, ensure_ascii=False, indent=2)
        st.download_button(
            "Export",
            data=chat_json,
            file_name=f"edumate_chat_{dt.datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            use_container_width=True,
        )

    st.markdown("---")
    st.caption("Final Project: LLM-Based Tools & Gemini API Integration")


chat_started = len(st.session_state.messages) > 0

if not chat_started:
    st.markdown(
        """
        <div class="landing-wrap">
            <div class="landing-title"><span class="spark">✳</span>Mau belajar apa hari ini?</div>
            <div class="landing-sub">
                Tanya apa saja seputar Data Science, Python, SQL, atau Machine Learning —
                atau minta EduMate bantu susun ide final project kamu.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    quick_prompts = [
        ("Roadmap belajar", "Buatkan roadmap belajar data science selama 30 hari untuk pemula."),
        ("Jelaskan konsep", "Jelaskan konsep machine learning dengan bahasa sederhana dan contoh kasus."),
        ("Ide final project", "Bantu saya membuat ide final project chatbot dengan Gemini API."),
        ("Latihan SQL", "Buatkan latihan SQL JOIN beserta jawabannya."),
    ]
    _, mid, _ = st.columns([1, 6, 1])
    with mid:
        qcols = st.columns(len(quick_prompts))
        for col, (label, prompt) in zip(qcols, quick_prompts):
            with col:
                if st.button(label, use_container_width=True, key=f"quick_{label}"):
                    st.session_state.pending_prompt = prompt
else:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

user_prompt = st.chat_input("Tulis pertanyaanmu di sini...")

if not user_prompt and st.session_state.pending_prompt:
    user_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    system_prompt = build_system_prompt(tone, domain, output_style, use_recommendation)

    if not api_key:
        answer = (
            "Gemini API Key belum ditemukan.\n\n"
            "Tambahkan API key melalui file `.env` (GEMINI_API_KEY=...) atau `.streamlit/secrets.toml`."
        )
    else:
        try:
            answer = ask_gemini(
                api_key=api_key,
                model_name=model_name,
                system_prompt=system_prompt,
                history=st.session_state.messages[:-1],
                user_prompt=user_prompt,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                use_memory=use_memory,
            )
        except Exception as exc:
            answer = (
                "Maaf, terjadi error saat menghubungi Gemini API.\n\n"
                f"Detail error: `{exc}`\n\n"
                "Cek kembali API key, nama model, koneksi internet, dan package yang terpasang."
            )

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
