import os
import asyncio
from dotenv import load_dotenv
from agents.mcp import MCPServerStdio
from agents import Agent, Runner, trace

from openai import AsyncOpenAI
from agents import set_default_openai_client, set_tracing_disabled

load_dotenv(override=True)

set_tracing_disabled(True)

client = AsyncOpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

set_default_openai_client(client)

fetch_params = {
    "command": "uvx",
    "args": ["mcp-server-fetch"]
}

async def get_fetch_tools(): 
    async with MCPServerStdio(params=fetch_params, client_session_timeout_seconds=30) as server:
        fetch_tools = await server.session.list_tools()
        return fetch_tools.tools
    
fetch_tools = asyncio.run(get_fetch_tools())

print(f"mcp-server-fetch has {len(fetch_tools)} tool(s)")
# print(f"mcp-server-fetch has {len(fetch_tools)} tool(s): {fetch_tools}")

counter = 1
for fetch_tool in fetch_tools:
    for key, value in fetch_tool.model_dump().items():
        if key == "name":
            print(f"{counter}. {value}")
            counter += 1

playwright_params = {
    "command": "npx",
    "args": ["@playwright/mcp@latest"]
}

async def get_playwright_tools():
    async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=30) as server:
        playwright_tools = await server.session.list_tools()
        return playwright_tools.tools
    
playwright_tools = asyncio.run(get_playwright_tools())

print(f"@playwright/mcp has {len(playwright_tools)} tool(s)")
# print(f"@playwright/mcp has {len(playwright_tools)} tool(s): {playwright_tools}")

counter = 1
for playwright_tool in playwright_tools:
    for key, value in playwright_tool.model_dump().items():
        if key == "name":
            print(f"{counter}. {value}")
            counter += 1

sandbox_path = os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
file_params = {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", sandbox_path]
}

async def get_filesystem_tools():
    async with MCPServerStdio(params=file_params, client_session_timeout_seconds=30) as server:
        filesystem_tools = await server.session.list_tools()
        return filesystem_tools.tools

filesystem_tools = asyncio.run(get_filesystem_tools())

print(f"@modelcontextprotocol/server-filesystem has {len(filesystem_tools)} tool(s)")
# print(f"@modelcontextprotocol/server-filesystem has {len(filesystem_tools)} tool(s): {filesystem_tools}")

counter = 1
for filesystem_tool in filesystem_tools:
    for key, value in filesystem_tool.model_dump().items():
        if key == "name":
            print(f"{counter}. {value}")
            counter += 1

instructions = f"""
You browse the internet to accomplish your instructions. You are highly
capable of browsing the internet independently to accomplish your task,
including accepting all cookies and clicking "not now" as appropriate to
get to the content you need. If one website is not fruitful, try another.
Be persistent until you have resolved your assignment, trying different 
options and sites as needed. When you need to write files, you do that 
inside the sandbox folder only.
"""

async def agent():
    async with MCPServerStdio(params=file_params, client_session_timeout_seconds=30) as mcp_server_files:
        async with MCPServerStdio(params=playwright_params, client_session_timeout_seconds=30) as mcp_server_browser:
            agent = Agent(
                name="Investigator_Agent",
                instructions = instructions,
                model="llama-3.3-70b-versatile",
                mcp_servers=[mcp_server_files, mcp_server_browser],           
            )
            with trace("Investigator_Agent"):
                result = await Runner.run(agent, "Find a great recipe for Banoffee Pie, then summarize it in markdown to banoffee.md")
                print(result.final_output)

if __name__ == "__main__":
    asyncio.run(agent())