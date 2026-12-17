# FairHire ⚡
Checks job ads for gender bias (SDG 5). By Jagriti Prasad.

## Run in VS Code
1. Unzip, then File > Open Folder > FairHire.
2. Terminal > New Terminal.
3. `python -m venv .venv`
4. Windows: `.venv\Scripts\python -m pip install -r requirements.txt`
   Mac/Linux: `.venv/bin/python -m pip install -r requirements.txt`
5. Copy `.env.example`, rename the copy to `.env`, paste your Gemini key.
6. Windows: `.venv\Scripts\python -m streamlit run app.py`
   Mac/Linux: `.venv/bin/python -m streamlit run app.py`
7. Open http://localhost:8501 (Ctrl+C stops the app).

Without a key, the app uses the offline word check.

## Botpress chatbot
1. At botpress.com create a bot named FairBot.
2. Instructions: "You help people write gender-inclusive job ads. Keep answers short."
3. Publish, copy the shareable link into `BOTPRESS_URL` in `.env`, restart.

Never upload `.env` to GitHub.
