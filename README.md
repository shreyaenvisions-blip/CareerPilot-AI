# CareerPilot AI — Resume vs Job Description Skill Gap & Interview Prep Agent

**Track:** Agent-based · **Orchestration:** Sequential Plan-and-Execute (3 LangGraph nodes) · **Optional local model:** Ollama `qwen3:4b` · **Observability:** Langfuse callback.

CareerPilot AI compares a resume with a target job description, computes transparent skill coverage, identifies missing skills, and creates targeted interview questions. It is a preparation aid—not a hiring score.

## Existing Windows setup (important)
This project is intended to sit at `CareerPilot_AI_GitHub_Ready\careerpilot-ai-capstone`, with the existing virtual environment at the parent folder `CareerPilot_AI_GitHub_Ready\.venv`. Do not create another virtual environment inside this project.

From the `careerpilot-ai-capstone` folder, run:

```powershell
..\.venv\Scripts\python.exe -m streamlit run src/app.py
```

Or double-click/run `run_app.ps1` from PowerShell. The script uses the existing parent `.venv` and does not install packages.

## Dependencies
If dependencies genuinely need installing, from this project folder:

```powershell
..\.venv\Scripts\python.exe -m pip install -e .
```

The deterministic workflow does not require an OpenAI API key or Ollama. Ollama is optional and only used for richer interview question generation. If unavailable, the app uses deterministic local fallback questions.

## Langfuse
Create `.env` in this project folder (copy `.env.example`) and set `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_BASE_URL`. For the EU Cloud instance use `https://cloud.langfuse.com`. Never commit `.env` or share its secret key. Langfuse is optional; analysis continues if tracing is not configured.

## Agent architecture

```text
Resume + Job Description
       ↓
1. extract_skills (curated skill aliases)
       ↓
2. score_gap (deterministic overlap)
       ↓
3. generate_questions (optional Ollama / local fallback)
       ↓
Skill report + interview preparation sheet
```

A local FastMCP server exposes typed helper tools (`extract_skills`, `compute_skill_overlap`, `save_prep_sheet`); the MCP client adapter is included in `src/agent/mcp_client.py`.

## Evaluation
From this folder:

```powershell
..\.venv\Scripts\python.exe -m eval.run_eval
```

The 12-case deterministic dataset checks expected match scores, missing skills, and question generation. Evaluation output is written to `eval/evaluation_results.json`.

## Repository structure

```text
careerpilot-ai-capstone/
├── README.md
├── .env.example
├── pyproject.toml
├── requirements.txt
├── run_app.ps1
├── data/                  # Sample resume, job description, queries
├── src/
│   ├── app.py             # Streamlit UI
│   ├── config.py          # Environment + Langfuse configuration
│   ├── prompts.py
│   └── agent/             # LangGraph workflow, MCP server/client, tools
├── eval/                  # Dataset, deterministic evaluator, failure note
└── docs/langfuse_traces/  # Trace evidence instructions
```

## Demo flow
1. Open the app and load sample data.
2. Run analysis and explain the skill coverage, matched skills, and development areas.
3. Review interview questions and download the prep sheet.
4. Run the evaluation script and show its actual pass rate.
5. Show Langfuse traces only after confirming that a real trace was recorded.
