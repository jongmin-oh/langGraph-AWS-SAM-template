from fastapi import APIRouter
from pydantic import BaseModel

from app.agent.graph import graph

router = APIRouter(prefix="/agent")


class AgentRequest(BaseModel):
    message: str


@router.post("")
def run_agent(req: AgentRequest):
    result = graph.invoke({"message": req.message})
    return {"reply": result["reply"]}
