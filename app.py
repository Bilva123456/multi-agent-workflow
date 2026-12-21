"""Web interface for the multi-agent workflow."""
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from workflow import build_workflow

load_dotenv(override=True)
app = FastAPI(title="Multi-Agent Workflow Automation")


class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=500)


def get_llm():
    return init_chat_model(os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash-lite"))


@app.post("/run")
def run(req: TaskRequest):
    try:
        state = build_workflow(get_llm()).invoke({"task": req.task})
    except Exception as error:
        print(f"Workflow failed: {error}")
        raise HTTPException(502, "The workflow failed. Check the terminal for details.")
    report = state["report"]
    body = report.body.strip()
    if body.startswith("# "):
        body = body.partition("\n")[2].strip()
    return {
        "report": f"# {report.title}\n\n{body}",
        "plan": state["plan"].model_dump(),
        "research": state["research"].model_dump(),
    }


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Multi-Agent Workflow Automation</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.2.6/purify.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;background:#f4f5f7;color:#1c2330;margin:0;padding:24px}
main{max-width:760px;margin:auto}
textarea{width:100%;box-sizing:border-box;height:90px;padding:12px;font:inherit;border:1px solid #c8ced8;border-radius:8px}
button{margin-top:10px;padding:10px 22px;font:inherit;background:#2f5fd0;color:#fff;border:0;border-radius:8px;cursor:pointer}
button:disabled{opacity:.5}
section,details{background:#fff;border-radius:8px;padding:16px 20px;margin-top:16px;overflow-x:auto}
table{border-collapse:collapse}td,th{border:1px solid #c8ced8;padding:6px 10px}
pre{white-space:pre-wrap}
#actions button{margin-right:8px}
@media print{h1,main>p,textarea,button,details,#actions{display:none!important}body{background:#fff;padding:0}}
</style>
</head>
<body>
<main>
<h1>Multi-Agent Workflow Automation</h1>
<p>Planner &rarr; Researcher &rarr; Writer</p>
<textarea id="task" maxlength="500" placeholder="e.g. Plan a 2-week schedule to learn SQL"></textarea>
<button id="go">Run agents</button>
<p id="status"></p>
<div id="actions" hidden><button id="md">Download report</button><button id="pdf">Save as PDF</button></div>
<section id="report" hidden></section>
<details id="details" hidden><summary>Agent hand-offs (JSON)</summary><pre id="json"></pre></details>
</main>
<script>
const $ = id => document.getElementById(id);
let latest = "";
$("md").onclick = () => {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([latest], {type: "text/markdown"}));
  link.download = "report.md";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
$("pdf").onclick = () => window.print();
$("go").onclick = async () => {
  const task = $("task").value.trim();
  if (task.length < 3) { $("status").textContent = "Please type a task."; return; }
  $("go").disabled = true;
  $("report").hidden = $("details").hidden = $("actions").hidden = true;
  $("status").textContent = "Agents are working...";
  try {
    const res = await fetch("/run", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({task})});
    const data = await res.json();
    if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Invalid request.");
    if (window.marked && window.DOMPurify) $("report").innerHTML = DOMPurify.sanitize(marked.parse(data.report));
    else $("report").textContent = data.report;
    $("json").textContent = JSON.stringify({plan: data.plan, research: data.research}, null, 2);
    latest = data.report;
    $("report").hidden = $("details").hidden = $("actions").hidden = false;
    $("status").textContent = "Done.";
  } catch (e) { $("status").textContent = e.message; }
  $("go").disabled = false;
};
</script>
</body>
</html>"""
