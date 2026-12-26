import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from llm import chat


def web_search(query, limit=3):
    from ddgs import DDGS
    return [{"title": r["title"], "url": r["href"], "snippet": r["body"]}
            for r in DDGS().text(query, max_results=limit)]


def demo_search(query, limit=3):
    return [{"title": f"Demo result for: {query}", "url": "https://example.com",
             "snippet": "Placeholder text. Turn off demo mode for real web results."}]


class State(TypedDict):
    question: str
    tasks: list
    done: int
    findings: Annotated[list, operator.add]
    report: str


def build(search=web_search):
    def planner(state):
        q = state["question"]
        reply = chat(f"Split into 3 short web search queries, one per line, no numbering:\n{q}")
        tasks = [t.strip("-• ").strip() for t in (reply or "").splitlines() if t.strip()][:3]
        return {"tasks": tasks or [f"{q} overview", f"{q} challenges", f"{q} examples"], "done": 0}

    def researcher(state):
        task = state["tasks"][state["done"]]
        try:
            results = search(task)
        except Exception as exc:  # one failed search must not stop the run
            results, task = [], f"{task} (search failed: {type(exc).__name__})"
        return {"findings": [{"task": task, "results": results}], "done": state["done"] + 1}

    def writer(state):
        notes, sources = [], []
        for f in state["findings"]:
            notes.append(f"## {f['task']}")
            for r in f["results"]:
                sources.append(r["url"])
                notes.append(f"- {r['snippet']} [{len(sources)}]")
        body = "\n".join(notes)
        summary = chat(f"Write a short report answering '{state['question']}' using only these "
                       f"notes. Keep the [n] citations.\n{body}") if sources else None
        refs = "\n".join(f"[{i}] {u}" for i, u in enumerate(sources, 1))
        return {"report": f"# {state['question']}\n\n{summary or body}\n\n## Sources\n{refs}"}

    def supervisor(state):
        return "researcher" if state["done"] < len(state["tasks"]) else "writer"

    g = StateGraph(State)
    g.add_node("planner", planner)
    g.add_node("researcher", researcher)
    g.add_node("writer", writer)
    g.add_edge(START, "planner")
    g.add_conditional_edges("planner", supervisor, ["researcher", "writer"])
    g.add_conditional_edges("researcher", supervisor, ["researcher", "writer"])
    g.add_edge("writer", END)
    return g.compile()


def run(question, search=web_search):
    return build(search).invoke({"question": question, "findings": []})
