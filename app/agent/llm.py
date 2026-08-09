from langchain_openai import ChatOpenAI

from app.config import OpenRouterConfig

llm = ChatOpenAI(
    base_url=OpenRouterConfig.OPENROUTER_BASE_URL,
    api_key=OpenRouterConfig.OPENROUTER_API_KEY,
    model=OpenRouterConfig.OPENROUTER_MODEL,
)
