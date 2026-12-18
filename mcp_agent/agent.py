from pathlib import Path
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
import os
from dotenv import load_dotenv
from google.adk.models.lite_llm import LiteLlm
import shutil

load_dotenv()
llm_api_key=os.getenv("GROQ_API_KEY")
groq_model=LiteLlm(model="groq/openai/gpt-oss-120b",api_key=llm_api_key)


folder=Path(__file__).parent.joinpath("files").resolve()
folder.mkdir(parents=True,exist_ok=True)

npx_path = shutil.which("npx")
if not npx_path:
    raise FileNotFoundError("npx was not found on PATH. Verify Node.js is installed.")

root_agent=Agent(
    name="mcp_agent",
    model="gemini-3.5-flash-lite",
    instruction=(
        f"You manage files in {folder.as_posix()}. "
        f"Always execute file operations using the provided MCP tools (such as write_file) with full absolute paths "
        f"starting with '{folder.as_posix()}/'. Never write tool calls as code blocks in your text response."
    ),
    tools=[MCPToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=npx_path,
                args=["-y","@modelcontextprotocol/server-filesystem",str(folder)]
            ),
            timeout=30
        )
    )]
)