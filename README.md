# Daily Status Email Agent
An AI agent that collects daily updates (Slack messages, Google Docs notes, etc.), summarizes them into project sections (Completed, In Progress, Blockers, Next Steps), and sends a formatted daily status email.

**Contents**
- **Overview:** The agent collects, processes, summarizes (LLM), and reports.
- **Backend:** Python code under `src/` (main entry `src/main.py`, orchestration in `src/send_report.py`).
- **Agent code:** `src/agent/` contains `collectors.py`, `processor.py`, and `reporter.py`.
- **LLM clients:** `src/llm/` contains wrappers for LLM providers.
- **UI:** `ui/server.js` (Node) serves the frontend which triggers report generation.

**Prerequisites**
- Python 3.10+ (project virtualenv is at `agentic/` in this repo)
- Node.js (for the `ui/` server)
- Google service account JSON (for Google Docs access) placed under `config/credentials/` or available via env vars
- An OpenAI API key (or other configured LLM provider credentials)

**Quick Setup (PowerShell)**

1. Create / activate a Python virtual environment (recommended):

```powershell
python -m venv agentic
.\.\agentic\Scripts\Activate.ps1
```

2. Install Python dependencies:

```powershell
pip install -r requirements.txt
```

3. Fill configuration and credentials:
- Copy `config/prompt_templates.yaml`, `config/model_config.yaml` and `config/logging_config.yaml` if you want local edits.
- Place your Google service account JSON into `config/credentials/` (example file already in the repo). Ensure `GOOGLE_APPLICATION_CREDENTIALS` or the code points to that file if needed.
- Set environment variables (example):

```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o-mini"
# Optional: OPENAI_BASE_URL or OPENAI_ORG_ID
```

Notes: the repository also contains a `agentic/` venv copy; if you prefer using that, activate it instead.

**Run the backend / generate a report**

Option A — run the web API (FastAPI / uvicorn):

```powershell
# from project root
uvicorn src.main:app --reload --port 8000
# then use the UI or call the API endpoints (/send_now, /schedule_report)
```

Option B — run the report script directly (recommended from project root):

```powershell
# change into src so imports using the `agent` package resolve
cd src
python send_report.py --project "Agentic AI" --slack_channel "<CHANNEL_ID>" --gdoc_id "<GDOC_ID>" --recipients "you@example.com" --cc "cc@example.com"
```

If you prefer not to `cd`, set `PYTHONPATH` so `src` is importable:

```powershell
$env:PYTHONPATH = "${PWD}\src"
python src/send_report.py --project "..."
```

**Run the UI**

```powershell
cd ui
node server.js
# open http://localhost:5000 in your browser
```

**Important troubleshooting note (OpenAI/httpx compatibility)**
- You may see an error like:

```
TypeError: Client.__init__() got an unexpected keyword argument 'proxies'
```

- Cause: certain combinations of the installed `openai` package and `httpx` can result in the OpenAI library trying to construct an `httpx.Client` with a `proxies` keyword that your `httpx` version doesn't accept.
- Workaround (applied in this repo): `src/agent/processor.py` now constructs a compatible `httpx.Client` and passes it via `http_client=` to the `OpenAI` client. This prevents the library from instantiating an `httpx.Client` with incompatible kwargs.
- Alternative: pin compatible versions for `openai` and `httpx` in `requirements.txt` or update the environment packages.

**Key files to inspect**
- `src/send_report.py` — small CLI that collects, processes, and sends the report.
- `src/agent/collectors.py` — fetches Slack messages and Google Doc content.
- `src/agent/processor.py` — cleans, categorizes, and summarizes messages (LLM call happens here).
- `src/agent/reporter.py` — formats the summary and sends the email.
- `src/main.py` — API entrypoint if you run the server.
- `ui/server.js` — Node server that triggers `src/send_report.py` (or calls the backend API).

