from fastapi import FastAPI
from mangum import Mangum

from app.routers.agent import router as agent_router

app = FastAPI()
app.include_router(agent_router)


@app.get("/health")
def health():
    return {"status": "ok"}


lambda_handler = Mangum(app)
