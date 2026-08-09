from langgraph.graph import START, END, StateGraph

from app.agent.llm import llm
from app.agent.state import State


def llm_node(state: State) -> State:
    reply = llm.invoke(state["message"]).content
    return {"message": state["message"], "reply": reply}


def build_graph():
    g = StateGraph(State)
    g.add_node("llm", llm_node)
    g.add_edge(START, "llm")
    g.add_edge("llm", END)
    return g.compile()


graph = build_graph()
