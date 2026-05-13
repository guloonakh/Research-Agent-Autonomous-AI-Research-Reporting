# 🔍 Research Agent — Autonomous AI Research & Reporting

> Enter any topic. The agent searches the web, reads sources, reasons through findings, and writes a structured report — automatically.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-red?style=flat-square&logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-Agent-green?style=flat-square)
![Tavily](https://img.shields.io/badge/Tavily-Web%20Search-blueviolet?style=flat-square)
![Groq](https://img.shields.io/badge/Groq-LLaMA%203-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)

---

## What It Does

Research Agent is an **autonomous AI agent** that takes a research topic and produces a full, cited report — without you lifting a finger.

It uses the **ReAct (Reason + Act) loop** to autonomously decide what to search, which pages to read, and when it has gathered enough information to write a structured report. The agent shows you its reasoning in real time on the left panel while the report builds on the right.

---

## Demo

**Home screen — enter any research topic:**

![Home screen](assets/demo1.png)

**Topic entered — Research button activates:**

![Topic entered](assets/demo2.png)

**Live agent reasoning trace + structured report generating side by side:**

![Agent running](assets/demo3.png)

**Agent continues — multiple search steps, handles failed URLs gracefully:**

![Agent steps](assets/demo4.png)

**Exported PDF report — clean, section-structured, with sources:**

![PDF report page 1](assets/demo6.png)
![PDF report page 2](assets/demo7.png)

---

## How It Works

The agent runs a **ReAct loop** 3–5 times per topic:

```
User Topic
    ↓
LLM thinks → decides what to search next
    ↓
Picks a tool: [Web Search] [Read Page] [Write Report]
    ↓
Tool returns result (search snippets or full page text)
    ↓
LLM observes → enough info? loop again or write
    ↓
Structured Report (sections · bullets · sources · PDF export)
```

The key insight: the agent **reasons before every action**. It doesn't just search blindly — it decides what gap in its knowledge to fill next, reads the actual page content (not just snippets), and only writes the final report when it's confident it has enough material.

---

## Agent Architecture

```
research_agent/
├── app.py                  # Streamlit UI — reasoning trace + report panel
├── agent/
│   ├── __init__.py
│   ├── react_loop.py       # ReAct agent loop (LLM think → act → observe)
│   ├── tools.py            # web_search (Tavily), read_page (fetch), write_report
│   └── prompts.py          # System prompt and ReAct format instructions
├── report/
│   ├── __init__.py
│   ├── formatter.py        # Markdown → structured sections
│   └── pdf_export.py       # PDF generation (reportlab / weasyprint)
├── requirements.txt
├── .env                    # API keys (not committed)
├── .gitignore
└── assets/
    ├── demo1.png ... demo7.png
    └── rqflow.png
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit (split-panel: trace + report) |
| Agent framework | LangChain ReAct agent |
| Web search | Tavily Search API |
| Page reading | requests + BeautifulSoup (full text fetch) |
| LLM | LLaMA 3.1 8B via Groq API |
| PDF export | ReportLab / WeasyPrint |
| Orchestration | LangChain Tools + AgentExecutor |

---

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/guloonakh/Research-Agent-Autonomous-AI-Research-Reporting.git
cd Research-Agent-Autonomous-AI-Research-Reporting
```

**2. Create a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Get your API keys**

| Key | Where to get it | Free tier? |
|---|---|---|
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) | ✅ Yes |
| `TAVILY_API_KEY` | [tavily.com](https://tavily.com) | ✅ Yes (1000 searches/month) |

**5. Add your API keys**
```bash
# Create a .env file in the project root
echo "GROQ_API_KEY=your_groq_key_here" >> .env
echo "TAVILY_API_KEY=your_tavily_key_here" >> .env
```

**6. Run the app**
```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Features

- **Autonomous ReAct loop** — agent decides what to search, read, and write
- **Live reasoning trace** — watch the agent think step by step in real time
- **Full page reading** — reads actual page content, not just search snippets
- **Structured reports** — Overview, Key Findings, Important Details, Conclusion, Sources
- **PDF export** — download a clean, formatted research report
- **Graceful error handling** — bad URLs, 404s, and failed fetches are handled without crashing
- **Multi-query research** — agent issues multiple searches to triangulate information

---

## Example Topics to Try

- `"State of LLMs in 2025"`
- `"How does RAG work"`
- `"Pakistan AI industry"`
- `"Agentic AI trends"`
- `"Latest advancements in RAG systems 2025"`

---

## Requirements

```
streamlit
langchain
langchain-community
langchain-groq
langchain-text-splitters
tavily-python
requests
beautifulsoup4
reportlab
python-dotenv
```

---

## Author

**Guloona Khan** — AI & Machine Learning Engineer | Computer Vision | LLMs | Agentic AI | Full-Stack AI

[GitHub](https://github.com/guloonakh) • [LinkedIn](https://www.linkedin.com/in/guloona-khan-a07419365)
