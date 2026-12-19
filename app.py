import streamlit as st
from agent import run_agent

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="FinanceBot · Quantitative Risk Engine",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# CUSTOM THEME CSS
# ──────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background:
        radial-gradient(ellipse 75% 45% at 15% -10%, rgba(74, 144, 217, 0.14) 0%, transparent 60%),
        radial-gradient(ellipse 65% 40% at 90% 105%, rgba(46, 204, 113, 0.08) 0%, transparent 55%),
        #080b10 !important;
    color: #dbe3ef !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.block-container {
    max-width: 1080px !important;
    padding-top: 1.75rem !important;
    padding-bottom: 3rem !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background-color: #0b0f17 !important;
    border-right: 1px solid #1a2433 !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #9aa9bd !important;
    font-size: 13px !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #eef3fb !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 15px !important;
}
[data-testid="stSidebar"] .stButton > button {
    background: #111824 !important;
    border: 1px solid #202d40 !important;
    color: #b8c6d9 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11.5px !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    width: 100% !important;
    text-align: left !important;
    transition: all 0.15s ease !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #4a90d9 !important;
    color: #ffffff !important;
    background: #162133 !important;
}
[data-testid="stSidebar"] hr {
    border-color: #1a2433 !important;
    margin: 14px 0 !important;
}
[data-testid="stSidebar"] .stCaption p {
    color: #7c8da1 !important;
    font-size: 11.5px !important;
}

/* ── MAIN HEADER CARD ── */
.terminal-hero {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    padding: 20px 24px;
    background: rgba(13, 18, 28, 0.92);
    border: 1px solid #1d2a3b;
    border-radius: 14px;
    margin-bottom: 18px;
}
.hero-eyebrow {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #5ca2ef;
    margin-bottom: 4px;
}
.hero-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 28px;
    font-weight: 600;
    color: #f0f4fa;
    letter-spacing: -0.02em;
    line-height: 1.15;
}
.hero-sub {
    font-size: 12.5px;
    color: #8a9bb0;
    margin-top: 6px;
    font-family: 'IBM Plex Mono', monospace;
}
.status-stack {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 11px;
    border-radius: 999px;
    background: rgba(46, 204, 113, 0.08);
    border: 1px solid rgba(46, 204, 113, 0.3);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    color: #7ee2a8;
}
.status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #2ecc71;
    box-shadow: 0 0 6px #2ecc71;
}

/* ── QUICK CHIPS IN MAIN AREA ── */
.stButton > button {
    background: #101722 !important;
    border: 1px solid #223044 !important;
    color: #c9d5e6 !important;
    border-radius: 9px !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
    padding: 8px 12px !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover {
    border-color: #4a90d9 !important;
    background: #162235 !important;
    color: #ffffff !important;
}

/* ── CHAT MESSAGES ── */
[data-testid="stChatMessage"] {
    background: #0d121c !important;
    border: 1px solid #1b2636 !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    margin: 10px 0 !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #d6dfec !important;
    font-size: 14px !important;
    line-height: 1.65 !important;
}
[data-testid="stChatMessage"] table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    margin: 12px 0;
    border-radius: 8px;
    overflow: hidden;
}
[data-testid="stChatMessage"] table th {
    background: #131d2c;
    color: #6aabff;
    padding: 10px 14px;
    text-align: left;
    font-weight: 600;
    border-bottom: 2px solid #213044;
}
[data-testid="stChatMessage"] table td {
    padding: 9px 14px;
    border-bottom: 1px solid #16202e;
    color: #d0dae8;
}
[data-testid="stChatMessage"] table tr:last-child td {
    border-bottom: none;
}
[data-testid="stChatMessage"] table tr:hover td {
    background: #121a28;
}
[data-testid="stChatMessage"] h2 {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 15px !important;
    color: #f0f4fa !important;
    border-bottom: 1px solid #1d2a3b;
    padding-bottom: 8px;
    margin: 0 0 14px 0 !important;
}
[data-testid="stChatMessage"] h3 {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11px !important;
    color: #6aabff !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 16px 0 8px 0 !important;
}
[data-testid="stChatMessage"] strong {
    color: #f0f4fa;
}
[data-testid="stChatMessage"] code {
    background: #131d2c;
    color: #7cc0ff;
    padding: 2px 6px;
    border-radius: 4px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
}

/* ── CHAT INPUT ── */
[data-testid="stChatInput"] textarea {
    background-color: #0d121c !important;
    border: 1px solid #223044 !important;
    border-radius: 10px !important;
    color: #e6edf7 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #4a90d9 !important;
    box-shadow: 0 0 0 2px rgba(74, 144, 217, 0.2) !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #7c8da1 !important;
}

#MainMenu, footer {
    visibility: hidden;
}
[data-testid="stDeployButton"] {
    display: none;
}
</style>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────
# SESSION STATE
# ──────────────────────────────────────────────
WELCOME_MESSAGE = (
    "**Ready.** Ask about any publicly traded stock, trade setup, or portfolio:\n\n"
    "| Capability | Example query |\n"
    "| :--- | :--- |\n"
    "| **Live Price Quote** | `What is NVDA's current price?` |\n"
    "| **TFT Forecast** | `Predict tomorrow's direction for AAPL` |\n"
    "| **Trade Risk** | `Risk: TSLA, $50k account, entry $170, stop $160, target $195` |\n"
    "| **Portfolio Risk** | `Portfolio: NVDA:15000, MSFT:10000, GLD:5000` |"
)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]

# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("### FinanceBot")
    st.caption("Quantitative risk analysis terminal")

    if st.button("Clear chat", key="clear_chat", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": WELCOME_MESSAGE}]
        st.rerun()

    st.divider()
    st.markdown("**Quick Start**")

    quick_queries = [
        ("NVDA Price Quote", "What is NVDA's current price?"),
        ("AAPL TFT Forecast", "Predict tomorrow's direction for AAPL"),
        ("TSLA Trade Risk", "Risk: TSLA, $50k account, entry $170, stop $160, target $195"),
        ("MSFT Trade Risk", "Risk: MSFT, $100k account, entry $400, stop $390, target $425"),
        ("3-Stock Portfolio", "Portfolio: NVDA:15000, MSFT:10000, GLD:5000"),
        ("4-Stock Portfolio", "Portfolio: AAPL:20000, TSLA:10000, AMZN:10000, GLD:5000"),
    ]

    for label, query in quick_queries:
        if st.button(label, key=f"sb_{label}", use_container_width=True):
            st.session_state["prefill"] = query

    st.divider()
    st.markdown("**Trade Risk Inputs**")
    st.caption(
        "Include:\n"
        "- Ticker (e.g. `TSLA`)\n"
        "- Account size (e.g. `$50k`)\n"
        "- Entry price & stop loss\n"
        "- Take-profit target (optional)"
    )

    st.divider()
    st.caption("For research and educational use only. Not financial advice.")

# ──────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────
st.markdown(
    """
<div class="terminal-hero">
  <div>
    <div class="hero-eyebrow">Quantitative Risk Terminal</div>
    <div class="hero-title">FinanceBot</div>
    <div class="hero-sub">TFT FORECAST &nbsp;·&nbsp; REGIME DETECTION &nbsp;·&nbsp; MONTE CARLO</div>
  </div>
  <div class="status-stack">
    <span class="status-pill"><span class="status-dot"></span>TFT Model Online</span>
    <span class="status-pill"><span class="status-dot"></span>Risk Engine Online</span>
    <span class="status-pill"><span class="status-dot"></span>Live Data Online</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# Quick action row
c1, c2, c3, c4 = st.columns(4)
quick_bar = [
    (c1, "NVDA Price", "What is NVDA's current price?"),
    (c2, "AAPL Forecast", "Predict tomorrow's direction for AAPL"),
    (c3, "TSLA Trade Risk", "Risk: TSLA, $50k account, entry $170, stop $160, target $195"),
    (c4, "Sample Portfolio", "Portfolio: NVDA:15000, MSFT:10000, GLD:5000"),
]
for col, label, query in quick_bar:
    with col:
        if st.button(label, key=f"top_{label}", use_container_width=True):
            st.session_state["prefill"] = query

# ──────────────────────────────────────────────
# CHAT HISTORY
# ──────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ──────────────────────────────────────────────
# CHAT INPUT & EXECUTION
# ──────────────────────────────────────────────
prefill = st.session_state.pop("prefill", None)
user_input = st.chat_input("Ask about a stock price, TFT forecast, trade risk, or portfolio...")
if prefill:
    user_input = prefill

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing market data & quantitative models..."):
            try:
                response = run_agent(user_input)
            except Exception as exc:
                response = f"**Error:** `{exc}`"
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
