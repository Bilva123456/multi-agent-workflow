# Multi-Agent Workflow Automation

Three agents built with LangGraph collaborate on a task through shared state.

`task -> planner -> researcher -> writer -> report`

- `workflow.py`: the graph and agents
- `prompts.py`: prompt library, one entry per role
- `schemas.py`: validated JSON hand-offs between agents

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # add your GOOGLE_API_KEY
python main.py "Compare REST and GraphQL for a small team"
```
Results are saved in `outputs/`.

## Limitation
The researcher uses the model's own knowledge, not live web search, so check important facts.

## Example output
See [samples/report.md](samples/report.md).

## Web interface
Run `python -m uvicorn app:app` and open http://127.0.0.1:8000

![DSA plan](docs/dsa-plan.png)
![SQL revision plan](docs/sql-plan.png)
