"""LangGraph workflow: planner -> researcher -> writer, sharing one state."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from prompts import PROMPTS
from schemas import Plan, Report, Research


class State(TypedDict, total=False):
    task: str
    plan: Plan
    research: Research
    report: Report


def build_workflow(llm):
    def ask(role, schema, **values):
        system, human = PROMPTS[role]
        messages = [("system", system), ("human", human.format(**values))]
        # Structured output is validated against the schema; retry bad replies.
        agent = llm.with_structured_output(schema).with_retry(stop_after_attempt=3)
        result = agent.invoke(messages)
        if result is None:
            raise ValueError(f"The {role} returned no structured output")
        return result

    def planner(state: State):
        print("Planner is working...")
        return {"plan": ask("planner", Plan, task=state["task"])}

    def researcher(state: State):
        print("Researcher is working...")
        return {"research": ask("researcher", Research, plan=state["plan"].model_dump_json())}

    def writer(state: State):
        print("Writer is working...")
        research = state["research"].model_dump_json()
        return {"report": ask("writer", Report, task=state["task"], research=research)}

    graph = StateGraph(State)
    graph.add_node("planner", planner)
    graph.add_node("researcher", researcher)
    graph.add_node("writer", writer)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)
    return graph.compile()
