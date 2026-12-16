import os

from google.adk.agents.llm_agent import Agent
from dotenv import load_dotenv
from google.adk.models.lite_llm import LiteLlm
from tavily import TavilyClient




load_dotenv()

llm_api_key=os.getenv("GROQ_API_KEY")
tavily_api_key=os.getenv("TAVILY_API_KEY")

groq_model=LiteLlm(model="groq/openai/gpt-oss-120b",api_key=llm_api_key)

tavily_client=TavilyClient(api_key=tavily_api_key)




def tavily_search(query: str) -> dict:
    try:
        response = tavily_client.search(
            query=query,
            search_depth="basic",
            max_results=5,
            include_answer=True,
        )
        return {
            "answer": response.get("answer", ""),
            "results": [
                {
                    "title": r.get("title"),
                    "url": r.get("url"),
                    "content": r.get("content"),
                }
                for r in response.get("results", [])
            ],
        }
    except Exception as e:
        return {"error": f"Tavily search failed: {str(e)}"}

root_agent = Agent(
    model=groq_model,
    name='root_agent',
    description='A helpful assistant that can search the web.',
    instruction='Answer user questions accurately and in need use tavily search to find relevant information.',
    tools=[tavily_search]
)
