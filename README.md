# Multi-Agent AI Researcher

A LangGraph workflow that plans subtasks, searches the web and writes a cited report.

## Architecture
`planner -> supervisor routing -> researcher (once per subtask) -> writer`

## Quick start
```bash
pip install -r requirements.txt
pytest -q
```
On Google Colab, upload the zip, then run `!unzip -q ai-projects.zip` and `%cd ai-projects/multi-agent-researcher` and put `!` before shell commands.

## Run
```bash
streamlit run app.py
```

## Using a real model
Without settings the project runs in offline demo mode. To use an OpenAI-compatible API, see `.env.example`.

## Notes
- Tick **Demo mode** to try it without internet (placeholder results).
- With a model set, it plans the queries and writes the summary.
- Without one, it lists search snippets by subtask.
- On Colab, a tunnel or proxy is needed to open the Streamlit page. You can instead run `from research import run; print(run('your question')['report'])`.

## Limitations
- Live web search has not been verified: it failed in the build sandbox.
- Researchers run one after another.
- Citations are not fact-checked.
