import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from workflow import build_workflow


def main():
    load_dotenv(override=True)
    task = " ".join(sys.argv[1:]).strip()
    if not task:
        sys.exit('Usage: python main.py "your task"')

    llm = init_chat_model(os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash-lite"))
    state = build_workflow(llm).invoke({"task": task})

    out = Path("outputs")
    out.mkdir(exist_ok=True)
    report = state["report"]
    body = report.body.strip()
    if body.startswith("# "):  # the writer already added a title, so drop it
        body = body.partition("\n")[2].strip()
    (out / "report.md").write_text(f"# {report.title}\n\n{body}\n", encoding="utf-8")
    handoffs = {k: state[k].model_dump() for k in ("plan", "research")}
    (out / "handoffs.json").write_text(json.dumps(handoffs, indent=2), encoding="utf-8")
    print("\nDone. See outputs/report.md and outputs/handoffs.json")


if __name__ == "__main__":
    main()