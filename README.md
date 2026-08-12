Multi-Agent Stock Recommender

A sequential multi-agent AI system for researching and recommending actively traded NSE-listed stocks for short-term trading.

The project uses Groq as the LLM provider, LangGraph + LangGraph Supervisor for multi-agent orchestration, and Bright Data MCP for current web data.

Architecture

                         User Query
                             |
                             v
                     +---------------+
                     |   Supervisor  |
                     +-------+-------+
                             |
             Sequential execution only
                             |
          +------------------+------------------+
          |                  |                  |
          v                  v                  v
   Stock Finder       Market Data Agent    News Analyst
          |                  |                  |
          +------------------+------------------+
                             |
                             v
                  Price Recommendation Agent
                             |
                             v
                     Supervisor Review
                             |
                             v
                     Final Top 2 Stocks

The supervisor executes the agents one at a time and checks the result of each step before moving to the next step.

Agents

1. Stock Finder Agent

Identifies exactly two promising, actively traded NSE stocks using current web information.

It avoids penny stocks and illiquid companies.

Output includes:

Stock name

NSE ticker

Brief reasons for selection

2. Market Data Agent

Collects current market information for the selected stocks.

It looks for:

Current price

Previous closing price

Volume

7-day trend

30-day trend

RSI

50-day moving average

200-day moving average

The agent is instructed not to invent unavailable values.

3. News Analyst Agent

Searches for recent news for the selected stocks.

It provides:

Relevant recent updates

Positive / negative / neutral sentiment

Expected short-term impact

4. Price Recommendation Agent

Combines the market data and news analysis and provides:

Buy / Sell / Hold recommendation

Entry or target price

Concise rationale

5. Supervisor

The supervisor controls the complete workflow:

Stock Finder
     |
     v
Check result
     |
     v
Market Data
     |
     v
Check result
     |
     v
News Analyst
     |
     v
Check result
     |
     v
Price Recommendation
     |
     v
Final Supervisor Review

The final response contains exactly two stocks with their recommendation, target/entry price, rationale, and a short risk-management note.

Technologies

Python

Groq

Llama 3.3 70B Versatile

LangChain

LangGraph

LangGraph Supervisor

Model Context Protocol (MCP)

Bright Data MCP

python-dotenv

Node.js / npx

Why MCP?

MCP acts as the bridge between the AI agents and external tools.

In this project:

AI Agent
   |
   v
LangChain MCP Adapter
   |
   v
Bright Data MCP Server
   |
   +---- search_engine
   |
   +---- scrape_as_markdown
   |
   v
Current Web Data

The project intentionally exposes only the Bright Data tools required by the workflow:

search_engine

scrape_as_markdown

Restricting the toolset reduces unnecessary tool-schema tokens sent to the LLM and helps keep requests within Groq free-tier token limits.

Project Structure

Multi-Agent Stock Recommender/
|
├── multi_agent_groq_optimized.py   # Main multi-agent application
├── main_groq_optimized.py          # Simple single-agent MCP test
├── requirements_groq_optimized.txt # Python dependencies
├── .env                            # Local API keys - DO NOT COMMIT
└── README.md

Prerequisites

Install the following:

Python 3.10+

Node.js LTS

A Groq API key

A Bright Data API token

Node.js is required because the Bright Data MCP server is started through npx.

Check your installation:

python --version
node --version
npm --version
npx --version

API Keys

Groq API Key

Create a key from the Groq Console:

https://console.groq.com/keys

Set:

GROQ_API_KEY=your_groq_api_key

Bright Data API Token

Get your API token from your Bright Data account:

https://brightdata.com/cp/setting/users

Set:

BRIGHT_DATA_API_TOKEN=your_bright_data_api_token

Environment Setup

Create a .env file in the project root:

GROQ_API_KEY=your_groq_api_key
BRIGHT_DATA_API_TOKEN=your_bright_data_api_token

Never commit the .env file to GitHub.

Installation

Create and activate a virtual environment:

python -m venv venv

PowerShell:

.\venv\Scripts\Activate.ps1

If PowerShell execution policy prevents activation, you can use:

venv\Scripts\activate.bat

Install dependencies:

pip install -r requirements_groq_optimized.txt

Running the Project

Multi-agent stock recommender

Run:

python multi_agent_groq_optimized.py

The default query is:

Give me good stock recommendation from NSE

Single-agent MCP test

Run:

python main_groq_optimized.py

This is useful for checking the basic:

Groq + Bright Data MCP

connection before running the complete supervisor workflow.

Expected Workflow

For a request such as:

Give me good stock recommendation from NSE

the system should:

Find two suitable NSE stocks.

Check the selected stocks.

Collect current market data.

Check the market-data result.

Search recent news.

Check the news result.

Generate Buy/Sell/Hold recommendations.

Review the complete evidence.

Return exactly two final recommendations.

Example final format:

Here are my top 2 stock recommendations from NSE:

1. Stock Name (TICKER)

   - Recommendation: Buy
   - Entry Target: ₹XXX–XXX
   - Rationale: ...

2. Stock Name (TICKER)

   - Recommendation: Buy
   - Entry Target: ₹XXX–XXX
   - Rationale: ...

Risk Management:
Use an appropriate stop-loss and review the latest market conditions before trading.

Prices and recommendations are generated from the current information retrieved during the run and should not be treated as guaranteed financial advice.

Groq Token Optimization

The project is optimized for Groq usage.

Instead of exposing every Bright Data MCP capability to every agent, the application limits the MCP toolset to:

search_engine
scrape_as_markdown

The supervisor also uses:

output_mode="last_message"

to avoid unnecessarily carrying the full worker history through the workflow.

These changes reduce the amount of context sent to Groq and help prevent errors such as:

413 Request Too Large
Requested 18729 tokens
Limit 12000 tokens

Security

Do not commit API keys.

Your .gitignore should contain:

.env
venv/
__pycache__/
*.pyc

If an API key is accidentally committed to GitHub, revoke it and generate a new key immediately.

Disclaimer

This project is for educational and research purposes. Stock recommendations are generated using AI and current web information and are not guaranteed to be accurate. This project does not constitute financial advice. Always verify market data and perform your own analysis before making investment decisions.

Future Improvements

Add persistent conversation/state management

Add structured JSON output

Add technical-analysis calculations locally

Add portfolio/risk scoring

Add observability with Langfuse/OpenTelemetry

Add a Streamlit dashboard

Add automated tests

Add caching to reduce repeated web/API calls