# FOUNDERMIND AI — Customer Feedback Intelligence

A hackathon MVP that helps early-stage founders turn raw customer feedback into an evidence-backed shortlist of product problems. The founder reviews and approves each finding before it can be exported.

## Why this scope?
The HETIC AI Agents for Founders Challenge asks for one concrete founder task, credible time savings, visible evidence, and a human checkpoint. This MVP focuses on one workflow instead of pretending to automate an entire company.

## Features
- Paste feedback or upload a CSV with a `feedback` column.
- Demo mode works without an AI API or internet connection.
- Optional local AI analysis through Ollama (no paid API runtime).
- Evidence excerpts are checked against the original feedback.
- Founder approval checkboxes.
- Export only approved findings as CSV.

## Run on Windows
1. Install Python 3.10 or newer.
2. Open PowerShell in this project folder.
3. Create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Demo mode is the default and needs no model setup.

## Optional local AI (Ollama)
1. Install Ollama from https://ollama.com/
2. In PowerShell, run:

```powershell
ollama pull qwen2.5:3b
ollama serve
```

3. In another terminal, run the app and select **Local AI with Ollama**.
4. Keep the model and Ollama version recorded for the AI Disclosure Statement.

If the model is too slow for your computer, use a smaller available model and document the exact model used. Do not claim a model was tested unless it was.

## Test with sample data
Upload `data/sample_feedback.csv` or paste its comments into the app.

## Human checkpoint
The agent only proposes themes and next steps. A founder must explicitly approve findings before export. No external action is taken automatically.

## Current limitations
- Demo mode uses keyword rules, not an LLM.
- Local AI output can be incomplete or wrong.
- Theme frequency is not proof of business importance.
- The current MVP does not fetch web pages or contact customers.
- Remove personal information from feedback before uploading.

## Competition submission checklist
- [ ] Confirm team has 2–4 eligible higher-education students.
- [ ] Declare AI-assisted coding tools used during development.
- [ ] Record exact model/provider/plan and estimated calls per run.
- [ ] Measure a real baseline and agent-assisted time; do not invent time savings.
- [ ] Add architecture diagram and responsible AI section.
- [ ] Record a demo video no longer than 3 minutes showing analysis and approval.
- [ ] Publish source repository and free test instructions.
- [ ] Submit before the written rules deadline: Dec 18, 2026, 5:00 PM Paris time.

## Architecture (initial)
Founder input -> Feedback parser -> Theme analysis agent -> Evidence validation -> Human approval -> Approved CSV export

## License
Choose a license before making the repository public. Do not upload private customer data, passwords, or API keys.
