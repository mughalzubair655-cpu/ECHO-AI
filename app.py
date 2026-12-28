import os

import streamlit as st
from groq import Groq

st.set_page_config(page_title="ECHO AI", page_icon="🏛️", layout="wide")
s = st.session_state

AGENTS = {
    "CEO": ("👑", "Chief Executive Officer", "strategy, priorities and final decisions"),
    "CFO": ("💰", "Chief Financial Officer", "budget, expenses, cash flow and risk"),
    "COO": ("⚙️", "Chief Operating Officer", "operations, processes and delivery"),
    "CMO": ("📣", "Chief Marketing Officer", "marketing, sales and customer growth"),
    "CTO": ("💻", "Chief Technology Officer", "technology, product and automation"),
}
ONE, BOARD, ROAD = "💬 One Executive", "🤝 Board Meeting", "🗺️ Roadmap"
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&display=swap');
.stApp, .stApp p, .stApp label, h1, h2, h3 {font-family:'Sora',sans-serif}
.block-container {max-width:980px; padding-top:4rem}
.hero {background:linear-gradient(120deg,#141b2d,#e8b84b44); border:1px solid #e8b84b55;
  border-radius:20px; padding:1.4rem 2rem; margin-bottom:1rem}
.hero b {font-size:2rem; color:#fff} .hero span {display:block; color:#e8b84b}
[data-testid="stChatMessage"] {background:#141b2d; border:1px solid #e8b84b22; border-radius:14px}
.stButton button, .stDownloadButton button {border-radius:12px; border:1px solid #e8b84b66}
</style><div class="hero"><b>ECHO AI</b><span>Artificial Business Empire · ● Company Online</span></div>""",
            unsafe_allow_html=True)

s.setdefault("chats", {name: [[]] for name in (ONE, BOARD, ROAD)})
s.setdefault("active", {name: 0 for name in (ONE, BOARD, ROAD)})

section = st.radio("Section", [ONE, BOARD, ROAD], horizontal=True, label_visibility="collapsed")
chats = s.chats[section]


def new_chat():
    if chats[s.active[section]]:
        chats.append([])
        s.active[section] = len(chats) - 1


def clear_chat():
    chats[s.active[section]].clear()


def open_chat(number):
    s.active[section] = number


left, right, _ = st.columns([1, 1, 3])
left.button("➕ New chat", on_click=new_chat, use_container_width=True)
right.button("🗑️ Clear chat", on_click=clear_chat, use_container_width=True)

with st.sidebar:
    st.markdown("## 🏛️ ECHO AI")
    st.caption("Chat history")
    for n, old in enumerate(chats):
        title = old[0][1][:35] if old else "New chat"
        mark = "▶ " if n == s.active[section] else ""
        st.button(mark + title, key=f"history-{section}-{n}", on_click=open_chat,
                  args=(n,), use_container_width=True)
    with st.expander("Company details"):
        company = st.text_input("Company name", key="co_name")
        about = st.text_area("What does it do?", key="co_about")
        money = st.text_input("Monthly revenue and expenses", key="co_money")

chat = chats[s.active[section]]


def client():
    try:
        key = st.secrets["GROQ_API_KEY"]
    except Exception:
        key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing. See README.md.")
    return Groq(api_key=key)


def llm(system, prompt):
    reply = client().chat.completions.create(
        model=MODEL, messages=[{"role": "system", "content": system},
                               {"role": "user", "content": prompt}])
    return reply.choices[0].message.content


def persona(role):
    _, title, duty = AGENTS[role]
    return (f"You are the {role} ({title}). Your area: {duty}. Reply in simple English, "
            "practical, under 150 words. Do not invent company figures.")


def show(who, text):
    with st.chat_message(who, avatar=AGENTS[who][0] if who in AGENTS else None):
        st.markdown(f"**{who}**\n\n{text}")


def add(who, text):
    chat.append((who, text))
    show(who, text)


if section == ONE:
    role = st.selectbox("Who do you want to talk to?", list(AGENTS),
                        format_func=lambda r: f"{AGENTS[r][0]} {r} - {AGENTS[r][1]}")
    hint = f"Ask your {role}..."
elif section == BOARD:
    st.info("All five executives give their opinion, then the CEO decides.")
    hint = "Enter the problem for the board..."
else:
    st.info("Describe your goal to get a full step-by-step roadmap.")
    hint = "Your goal, e.g. get 20 new clients in 6 months"

for who, text in chat:
    show(who, text)

value = st.chat_input(hint, accept_audio=True)
if value:
    try:
        question = value.text.strip()
        if value.audio:
            with st.spinner("Listening..."):
                heard = client().audio.transcriptions.create(
                    file=("query.wav", value.audio.getvalue()),
                    model="whisper-large-v3-turbo").text
            question = f"{question} {heard}".strip()
        if question:
            history = "\n".join(f"{w}: {t}" for w, t in chat[-8:])
            context = (f"Company: {company}\nAbout: {about}\nMoney: {money}\n"
                       f"Earlier chat:\n{history}\n\nOwner: {question}")
            add("Owner", question)
            if section == ONE:
                with st.spinner(f"{role} is thinking..."):
                    add(role, llm(persona(role), context))
            elif section == BOARD:
                talk = ""
                for member in ["CFO", "COO", "CMO", "CTO", "CEO"]:
                    task = ("Weigh all opinions and give the final decision."
                            if member == "CEO" else "Give your own opinion.")
                    with st.spinner(f"{member} is speaking..."):
                        answer = llm(persona(member), f"{context}\n\nBoard so far:\n{talk}\n{task}")
                    talk += f"{member}: {answer}\n"
                    add(member, answer)
            else:
                with st.spinner("Building your roadmap..."):
                    add("Roadmap", llm(
                        "You write business roadmaps in simple English. Return only the roadmap "
                        "in Markdown: goal, then phases with timeline, tasks, responsible executive "
                        "(CEO, CFO, COO, CMO, CTO) and success measure, then risks. Under 600 words. "
                        "Do not invent company figures.", context))
    except Exception as e:
        st.error(f"Request failed: {e}")

if section == ROAD and chat and chat[-1][0] == "Roadmap":
    st.download_button("Download roadmap", chat[-1][1], "roadmap.md")
