import html, os
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from detector import offline_scan, gemini_scan, sentence_risk

load_dotenv()
KEY = os.getenv("GEMINI_API_KEY", "")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
BOT = os.getenv("BOTPRESS_URL", "")
esc = lambda s: html.escape(str(s))

st.set_page_config(page_title="FairHire", page_icon="⚡", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap');
.stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, textarea, button {font-family:'Space Grotesk',sans-serif}
.hero {background:#39FF14;border-radius:28px;padding:32px;margin-bottom:18px}
.hero h1 {color:#000;font-size:clamp(3rem,8vw,6rem);line-height:1;margin:0;padding:0}
.hero p {color:#000;font-size:1.2rem;margin:8px 0 0}
.card {background:#000;border:2px solid #fff;border-radius:20px;padding:18px;margin-bottom:14px;box-shadow:6px 6px 0 #39FF14;color:#fff}
.card b {color:#39FF14;font-size:1.15rem}
.big {font-size:4rem;font-weight:700;color:#39FF14;line-height:1}
.stButton button {border-radius:40px;font-weight:700}
.stButton button[kind="primary"] p {color:#000}
</style>
<div class="hero"><h1>FairHire ⚡</h1><p>Job ads for everyone. Paste yours and check the vibe.</p></div>""", unsafe_allow_html=True)

def card(title, body):
    st.markdown(f'<div class="card"><b>{title}</b><br>{body}</div>', unsafe_allow_html=True)

SAMPLE = "We need a rockstar salesman. He must be aggressive and dominant. Male candidates preferred."
scan_tab, lab_tab, bot_tab = st.tabs(["🔍 Scan", "🧠 AI Lab", "🤖 Chatbot"])

with scan_tab:
    if st.button("Try a sample ad"):
        st.session_state.ad = SAMPLE
    ad = st.text_area("Your job ad", key="ad", height=180, max_chars=5000, placeholder="Paste the ad here")
    if st.button("Scan my ad", type="primary"):
        if not ad.strip():
            st.warning("Paste a job ad first.")
        else:
            with st.spinner("Scanning..."):
                result, mode = None, "Offline word check"
                if KEY:
                    try:
                        result, mode = gemini_scan(ad, KEY, MODEL), "Gemini AI"
                    except Exception as e:
                        st.warning(f"Gemini failed, using offline check. ({type(e).__name__})")
                st.session_state.out = (result or offline_scan(ad), mode, ad)
    if "out" in st.session_state:
        res, mode, scanned = st.session_state.out
        score = res["score"]
        verdict = "Looking good ✅" if score >= 80 else "Needs a glow-up ✨" if score >= 50 else "Major red flags 🚩"
        a, b, c = st.columns(3)
        with a: card("Inclusiveness score", f'<span class="big">{score}</span>/100')
        with b: card("Verdict", verdict)
        with c: card("Checked by", f"{mode}<br>{len(res['flags'])} flag(s)")
        st.progress(score / 100)
        cols = st.columns(2)
        for i, f in enumerate(res["flags"]):
            with cols[i % 2]:
                card("🚩 " + esc(f["phrase"]), f'{esc(f["reason"])}<br>Try: <b>{esc(f["suggestion"])}</b>')
        st.subheader("Neutral rewrite")
        st.code(res["rewrite"], language=None, wrap_lines=True)
        st.download_button("Download rewrite", res["rewrite"], "fair_ad.txt")
        st.caption("Scores are estimates, not legal advice. Read the rewrite before using it.")

with lab_tab:
    st.subheader("Neural network demo")
    st.caption("A tiny model trained on 24 example sentences. It is a learning demo and can be wrong.")
    for s, p in sentence_risk(st.session_state.get("ad") or SAMPLE):
        st.progress(p, text=f"{int(p*100)}% bias risk: {s}")
    st.subheader("The AI inside")
    topics = [
     ("AI fundamentals", "Software doing tasks that need judgement, such as reviewing language."),
     ("History", "1950: Turing test. 1956: the term AI is adopted at Dartmouth. 2012: deep learning breakthrough. 2017: Transformers."),
     ("Machine Learning", "The model learns patterns from labelled example sentences."),
     ("Neural Networks", "Our demo uses a network with one hidden layer of 16 neurons."),
     ("Deep Learning", "Gemini is a large multi-layer model used for context-aware review."),
     ("NLP", "Word matching and TF-IDF turn ad text into something a computer can analyse."),
     ("Real-world use", "Fairer hiring for recruiters, small businesses and placement cells."),
     ("Botpress chatbot", "A FairBot assistant answers questions about inclusive hiring.")]
    cols = st.columns(2)
    for i, (t, d) in enumerate(topics):
        with cols[i % 2]: card(t, d)

with bot_tab:
    if BOT.startswith("https://"):
        components.iframe(BOT, height=600)
    else:
        card("Connect FairBot", "Publish your bot in Botpress, copy its shareable link, put it in the .env file as BOTPRESS_URL, then restart the app.")
