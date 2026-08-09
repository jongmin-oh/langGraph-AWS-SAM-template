from langchain_openai import ChatOpenAI

from app.config import OpenRouterConfig, secrets

llm = ChatOpenAI(
    base_url=OpenRouterConfig.OPENROUTER_BASE_URL,
    api_key=secrets["openrouter-api-key"],
    model=OpenRouterConfig.OPENROUTER_MODEL,
)
