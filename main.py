import os
import asyncio
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq

load_dotenv()

async def run_agent():

    client = MultiServerMCPClient(
        {
            "bright_data": {
                "command": "npx",
                "args": ["@brightdata/mcp"],
                "env": {
                    "API_TOKEN": os.getenv("BRIGHT_DATA_API_TOKEN"),
                    "PRO_MODE": "false",
                    "GROUPS": "",
                    "TOOLS": "search_engine,scrape_as_markdown"
                },
                "transport": "stdio",
            },
        }
    )
    tools = await client.get_tools()
    allowed_tools = {"search_engine", "scrape_as_markdown"}
    tools = [tool for tool in tools if tool.name in allowed_tools]
    print("MCP tools:", [tool.name for tool in tools])
    model = ChatGroq(model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"))
    agent = create_react_agent(
        model,
        tools,
        prompt=(
            "You are a web research agent for Indian stock analysis. "
            "Use search_engine for current web information and scrape_as_markdown "
            "only for a specific page. Do not invent current prices or news."
        ),
    )
    agent_response = await agent.ainvoke({"messages": "Give me good stock recommendation from NSE"})
    print(agent_response["messages"][-1].content)

if __name__ == "__main__":
    asyncio.run(run_agent())