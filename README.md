# ECHO AI - Artificial Business Empire
Streamlit + Groq app with three sections: One Executive, Board Meeting and Roadmap.
Each has new chat, clear chat, history and voice queries (mic in the query box).

## Run
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py
Put your key from console.groq.com in `.streamlit/secrets.toml`.

## Online
Deploy `app.py` on share.streamlit.io and add `GROQ_API_KEY` in Secrets.
Chats are lost when the page is refreshed.
