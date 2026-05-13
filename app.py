import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tavily import TavilyClient
import requests
from bs4 import BeautifulSoup
from fpdf import FPDF
import os, time, re

load_dotenv()

st.set_page_config(page_title="Research Agent", page_icon="🔍", layout="wide")

st.markdown("""
<style>
.block-container { padding-top: 2rem !important; max-width: 1200px; }
.hero { text-align:center; padding: 2.5rem 0 2rem; }
.hero h1 { font-size:2.4rem; font-weight:600; letter-spacing:-0.5px; margin-bottom:0.4rem; }
.hero p  { color:var(--color-text-secondary); font-size:1.05rem; margin:0; }
.input-hint { font-size:12px; color:var(--color-text-secondary); margin-top:6px; }
.trace-card { border-radius:10px; padding:10px 14px; margin:6px 0; font-size:13px; line-height:1.6; }
.trace-think { border-left:3px solid #7F77DD; background:color-mix(in srgb,#EEEDFE 40%,transparent); color:var(--color-text-secondary); }
.trace-tool  { border-left:3px solid #1D9E75; background:color-mix(in srgb,#E1F5EE 40%,transparent); color:var(--color-text-secondary); }
.trace-obs   { border-left:3px solid #D85A30; background:color-mix(in srgb,#FAECE7 40%,transparent); color:var(--color-text-secondary); }
.trace-card b { color:var(--color-text-primary); font-weight:500; }
.trace-card code { font-size:11px; background:var(--color-background-secondary); padding:1px 5px; border-radius:4px; }
.step-pill { display:inline-block; background:var(--color-background-secondary); border:1px solid var(--color-border-tertiary); border-radius:20px; padding:3px 12px; font-size:12px; color:var(--color-text-secondary); margin-bottom:10px; }
.stat-row { display:flex; gap:12px; margin-bottom:16px; }
.stat { flex:1; text-align:center; background:var(--color-background-secondary); border:1px solid var(--color-border-tertiary); border-radius:10px; padding:10px; }
.stat-num { font-size:1.4rem; font-weight:600; }
.stat-lbl { font-size:11px; color:var(--color-text-secondary); margin-top:2px; }
.section-label { font-size:11px; font-weight:500; color:var(--color-text-secondary); text-transform:uppercase; letter-spacing:0.8px; margin:16px 0 8px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🔍 Research Agent</h1>
  <p>Autonomous AI that searches the web, reads sources, and writes a structured report</p>
</div>
""", unsafe_allow_html=True)

@st.cache_resource
def get_clients():
    llm    = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2)
    tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return llm, tavily

llm, tavily = get_clients()

# ── Tools ─────────────────────────────────────────────────────────────────────
def web_search(query: str) -> str:
    try:
        results = tavily.search(query=query, max_results=2)  # Only 2 results to save tokens
        output = ""
        for r in results.get("results", []):
            output += f"Title: {r['title']}\nURL: {r['url']}\nSummary: {r['content'][:120]}\n\n"  # 120 chars max
        return output or "No results found."
    except Exception as e:
        return f"Search failed: {e}"

def fetch_page(url: str) -> str:
    try:
        resp = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script","style","nav","footer","header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        return text[:800]  # Max 800 chars to save tokens
    except Exception as e:
        return f"Could not fetch page: {e}"

# ── PDF export ───────────────────────────────────────────────────────────────
def clean(text: str) -> str:
    """Strip markdown syntax and encode safely for PDF."""
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*',     r'\1', text)
    text = re.sub(r'__(.+?)__',     r'\1', text)
    text = re.sub(r'`(.+?)`',       r'\1', text)
    return text.encode("latin-1", "replace").decode("latin-1")

def export_pdf(topic: str, report: str) -> bytes:
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 14, "Research Report", ln=True)

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 7, clean(topic))
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    pdf.set_draw_color(200, 200, 200)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(6)

    pdf.set_font("Helvetica", "", 11)
    for line in report.split("\n"):
        stripped = line.strip()

        if not stripped:
            pdf.ln(3)
            continue

        if stripped.startswith("## "):
            pdf.ln(4)
            pdf.set_font("Helvetica", "B", 14)
            header = clean(stripped.replace("## ", ""))
            pdf.cell(0, 9, header, ln=True, fill=False)
            pdf.set_draw_color(127, 119, 221)
            pdf.line(20, pdf.get_y(), 190, pdf.get_y())
            pdf.ln(3)
            pdf.set_font("Helvetica", "", 11)

        elif stripped.startswith("### "):
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 12)
            subheader = clean(stripped.replace("### ", ""))
            pdf.cell(0, 8, subheader, ln=True)
            pdf.set_font("Helvetica", "", 11)

        elif stripped.startswith(("- ", "* ", "• ")):
            bullet_text = clean(stripped[2:])
            pdf.set_x(25)
            pdf.cell(5, 6, chr(149), ln=False)
            pdf.multi_cell(0, 6, bullet_text)

        elif re.match(r'^\d+\.', stripped):
            num_text = clean(stripped)
            pdf.set_x(22)
            pdf.multi_cell(0, 6, num_text)

        else:
            pdf.multi_cell(0, 6, clean(stripped))

    return bytes(pdf.output())

# ── Agent ─────────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a research agent. Use these tools:

ACTION: SEARCH | query
ACTION: FETCH | https://url
ACTION: WRITE | report

Rules:
- Do 2 searches with different keywords
- Fetch 1-2 URLs for content
- Write report with ALL sections

Report format:
## Overview
Summary paragraph.

## Key Findings
- 3-4 bullet points with facts

## Important Details
- 2-3 bullet points with info

## Conclusion
Wrap-up paragraph.

## Sources
- All URLs you found

Important: Write detailed content. List all sources."""

def run_agent(topic: str, thought_container, max_steps: int = 6):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": f"Research and report on: {topic}"}
    ]
    steps         = 0
    searches_done = 0
    fetches_done  = 0
    all_sources   = []

    while steps < max_steps:
        response   = llm.invoke(messages)
        agent_text = response.content
        messages.append({"role": "assistant", "content": agent_text})

        with thought_container:
            st.markdown(f'<div class="step-pill">Step {steps + 1}</div>', unsafe_allow_html=True)

        # WRITE
        if "ACTION: WRITE" in agent_text:
            if "ACTION: WRITE |" in agent_text:
                report = agent_text.split("ACTION: WRITE |", 1)[1]
            else:
                report = agent_text.split("ACTION: WRITE", 1)[1]

            report = report.replace("ACTION: WRITE", "").lstrip("|").strip()
            if "\nACTION:" in report:
                report = report.split("\nACTION:")[0].strip()

            # Add sources if missing
            if all_sources and "## Sources" not in report:
                report += "\n\n## Sources\n"
                for src in all_sources:
                    report += f"- {src}\n"

            return report, searches_done, fetches_done

        # SEARCH
        elif "ACTION: SEARCH" in agent_text:
            query = agent_text.split("ACTION: SEARCH |", 1)[-1].split("\n")[0].strip()
            searches_done += 1
            with thought_container:
                st.markdown(f'<div class="trace-card trace-think">💭 Decided to search: <code>{query}</code></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="trace-card trace-tool">🔎 <b>Web search #{searches_done}</b> — {query}</div>', unsafe_allow_html=True)
            observation = web_search(query)
            for line in observation.split("\n"):
                if line.startswith("URL:"):
                    url = line.replace("URL:", "").strip()
                    if url not in all_sources:
                        all_sources.append(url)
            with thought_container:
                preview = observation[:150].replace("\n", " ")
                st.markdown(f'<div class="trace-card trace-obs">📊 <b>Results:</b> {preview}...</div>', unsafe_allow_html=True)

        # FETCH
        elif "ACTION: FETCH" in agent_text:
            url = agent_text.split("ACTION: FETCH |", 1)[-1].split("\n")[0].strip()
            fetches_done += 1
            if url not in all_sources:
                all_sources.append(url)
            with thought_container:
                st.markdown(f'<div class="trace-card trace-think">💭 Reading source</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="trace-card trace-tool">📄 <b>Reading page #{fetches_done}</b> — <code>{url[:50]}...</code></div>', unsafe_allow_html=True)
            observation = fetch_page(url)
            with thought_container:
                preview = observation[:120].replace("\n", " ")
                st.markdown(f'<div class="trace-card trace-obs">📊 <b>Content:</b> {preview}...</div>', unsafe_allow_html=True)

        else:
            observation = "Continue with ACTION: SEARCH | query or ACTION: FETCH | url or ACTION: WRITE | report"

        messages.append({"role": "user", "content": f"OBSERVATION: {observation}"})
        steps += 1
        time.sleep(0.2)
        
        # TRIM message history to avoid token overflow
        if len(messages) > 8:
            messages = [messages[0], messages[1]] + messages[-5:]

    # Force final write
    sources_str = "\n".join(all_sources) if all_sources else ""
    messages.append({
        "role": "user",
        "content": f"Write final report now with ACTION: WRITE | Include all sections. Sources: {sources_str}"
    })
    response   = llm.invoke(messages)
    agent_text = response.content
    report = agent_text.split("ACTION: WRITE |", 1)[-1].strip() if "ACTION: WRITE |" in agent_text else agent_text
    report = report.replace("ACTION: WRITE", "").lstrip("|").strip()
    if "\nACTION:" in report:
        report = report.split("\nACTION:")[0].strip()
    
    if all_sources and "## Sources" not in report:
        report += "\n\n## Sources\n" + "\n".join(f"- {s}" for s in all_sources)
    
    return report, searches_done, fetches_done

# ── Input ─────────────────────────────────────────────────────────────────────
col_inp, col_btn = st.columns([5, 1])
with col_inp:
    topic = st.text_input("topic", placeholder="e.g.  Latest advancements in RAG systems 2025", label_visibility="collapsed")
with col_btn:
    go = st.button("Research →", type="primary", use_container_width=True, disabled=not topic)

st.markdown('<p class="input-hint">💡 Try: "State of LLMs in 2025" · "How does RAG work" · "Pakistan AI industry"</p>', unsafe_allow_html=True)

# ── Run ───────────────────────────────────────────────────────────────────────
if go and topic:
    st.divider()
    col_left, col_right = st.columns([5, 6], gap="large")

    with col_left:
        st.markdown('<div class="section-label">Agent reasoning trace</div>', unsafe_allow_html=True)
        thought_container = st.container()

    with col_right:
        st.markdown('<div class="section-label">Research report</div>', unsafe_allow_html=True)
        report_slot = st.empty()
        report_slot.info("Agent is researching — report will appear here when done.")

    with st.spinner(""):
        report, n_searches, n_fetches = run_agent(topic, thought_container)

    st.session_state.update({
        "report":   report,
        "topic":    topic,
        "searches": n_searches,
        "fetches":  n_fetches,
    })

    with col_right:
        report_slot.empty()
        st.markdown(f"""
        <div class="stat-row">
          <div class="stat"><div class="stat-num">{n_searches}</div><div class="stat-lbl">Searches done</div></div>
          <div class="stat"><div class="stat-num">{n_fetches}</div><div class="stat-lbl">Pages read</div></div>
          <div class="stat"><div class="stat-num">{len(report.split())}</div><div class="stat-lbl">Words written</div></div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(report)

# ── Download ──────────────────────────────────────────────────────────────────
if "report" in st.session_state:
    st.divider()
    col_dl, _ = st.columns([2, 5])
    with col_dl:
        try:
            pdf_bytes = export_pdf(st.session_state["topic"], st.session_state["report"])
            st.download_button(
                "⬇️ Download PDF report",
                data=pdf_bytes,
                file_name="research_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"PDF export error: {e}")