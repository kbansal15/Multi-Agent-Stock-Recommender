import os
import asyncio
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from langgraph_supervisor import create_supervisor

load_dotenv()

from langchain_core.messages import convert_to_messages


def pretty_print_message(message, indent=False):
    pretty_message = message.pretty_repr(html=True)
    if not indent:
        print(pretty_message)
        return

    indented = "\n".join("\t" + c for c in pretty_message.split("\n"))
    print(indented)


def pretty_print_messages(update, last_message=False):
    is_subgraph = False
    if isinstance(update, tuple):
        ns, update = update
        # skip parent graph updates in the printouts
        if len(ns) == 0:
            return

        graph_id = ns[-1].split(":")[0]
        print(f"Update from subgraph {graph_id}:")
        print("\n")
        is_subgraph = True

    for node_name, node_update in update.items():
        update_label = f"Update from node {node_name}:"
        if is_subgraph:
            update_label = "\t" + update_label

        print(update_label)
        print("\n")

        messages = convert_to_messages(node_update["messages"])
        if last_message:
            messages = messages[-1:]

        for m in messages:
            pretty_print_message(m, indent=is_subgraph)
        print("\n")

async def run_agent(query):

    client = MultiServerMCPClient(
        {
            "bright_data": {
                "command": "npx.cmd",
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

    stock_finder_agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=(
            "You are the Stock Finder. Find exactly 2 actively traded NSE stocks "
            "for short-term trading using current web data. Avoid penny/illiquid stocks. "
            "For each, return name, ticker, and 1-2 reasons. Use search_engine."
        ),
        name="stock_finder_agent",
    )

    market_data_agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=(
            "You are the Market Data Analyst for NSE stocks. For the two supplied tickers, "
            "use current web data to find current price, previous close, volume, 7-day trend, "
            "30-day trend, RSI, and 50/200-day moving averages when available. "
            "Return concise structured data. Never invent missing values."
        ),
        name="market_data_agent",
    )

    news_alanyst_agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=(
            "You are the Financial News Analyst. For the two supplied NSE stocks, "
            "search current news from the last 3-5 days. For each stock, summarize the "
            "most relevant updates, classify sentiment as positive/negative/neutral, "
            "and state likely short-term impact."
        ),
        name="news_analyst_agent",
    )

    price_recommender_agent = create_react_agent(
        model=model,
        tools=tools,
        prompt=(
            "You are the Trading Recommendation Analyst. Use the supplied market data "
            "and news for exactly 2 NSE stocks. For each, give Buy/Sell/Hold, an entry/target "
            "price based on the available data, and a concise rationale. Do not invent data."
        ),
        name="price_recommender_agent",
    )

    supervisor = create_supervisor(
        model=ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY"),
        ),
        agents=[
            stock_finder_agent,
            market_data_agent,
            news_alanyst_agent,
            price_recommender_agent,
        ],
        prompt=(
            "You are the supervisor of a sequential NSE stock research workflow. "
            "Execute agents ONE AT A TIME in this exact order: "
            "1) stock_finder_agent, 2) market_data_agent, 3) news_analyst_agent, "
            "4) price_recommender_agent. "
            "After every agent returns, CHECK its result before moving on. "
            "If incomplete, send the task back to that agent for the missing information. "
            "Never skip a step and never call agents in parallel. "
            "Pass the selected two tickers to the next agents. "
            "Pass market data and news to Price Recommender. "
            "Before finishing, review evidence from all four steps. "
            "Final response: exactly 2 NSE stocks. For each give name/ticker, "
            "Recommendation (Buy/Sell/Hold), Entry Target/Target Price, and a concise "
            "rationale based on current market data and news. End with one short risk note. "
            "Do not include intermediate agent conversations in the final answer."
        ),
        add_handoff_back_messages=True,
        output_mode="last_message",
    ).compile()

    for chunk in supervisor.stream(
    {
            "messages": [
                {
                    "role": "user",
                    "content": query,
                }
            ]
        },
    ):
        pretty_print_messages(chunk, last_message=True)

    final_message_history = chunk["supervisor"]["messages"]

if __name__ == "__main__":
    asyncio.run(run_agent("Give me good stock recommendation from NSE"))