from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.mcp import MCPServerStdio
from IPython.display import display, Markdown
from opentelemetry import context
from rich.markdown import Markdown as RichMarkdown
from rich.console import Console
from accounts_client import get_accounts_tools_openai, read_accounts_resource, list_accounts_tools
from accounts import Account
import asyncio
import json

load_dotenv(override=True)

from accounts import Account

async def main():

    account = Account.get("Kamal")
    Console().print(RichMarkdown("Account: " + account.name))  # Output: Ed

    
    account.buy_shares("AMZN", 3, "Because this bookstore website looks promising")
    #Console().print(RichMarkdown("Account Report:"))
    #Console().print(RichMarkdown(account.report()))
    #Console().print(RichMarkdown("Transaction History:"))
    #Console().print(RichMarkdown("```json\n" + json.dumps(account.list_transactions(), indent=2) + "\n```")) 
    

   # account.sell_shares("AMZN", 3, "I need to take some profits off the table")

    
    params = {"command": "uv", "args": ["run", "Src/accounts_server.py"]}
    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as server:
        mcp_tools = await server.list_tools()
        tools_str = "\n".join(f"- **{t.name}**: {t.description}" for t in mcp_tools)
        #Console().print(RichMarkdown(f"**MCP Tools:**\n{tools_str}"))
    
    instructions = "You are able to manage an account for a client, and answer questions about the account."
    request = "My name is Kamal and my account is under the name Kamal. What's my balance and my holdings?"
    model = "gpt-4.1-mini"

    async with MCPServerStdio(params=params, client_session_timeout_seconds=30) as mcp_server:
        agent = Agent(name="account_manager", instructions=instructions, model=model, mcp_servers=[mcp_server])
        with trace("account_manager"):
            result = await Runner.run(agent, request)
            #display(Markdown(result.final_output)) 
            Console().print(RichMarkdown("Chat Bot Response:"))
            Console().print(RichMarkdown(result.final_output))
    
    """Now let's try using the tools through the OpenAI function calling interface, which will call the MCP server
    mcp_tools_1 = await list_accounts_tools()
    tools_str_1 = "\n".join(f"- **{t.name}**" for t in mcp_tools_1)
    Console().print(RichMarkdown(f"**MCP Tools 1:**\n{tools_str_1}"))
    openai_tools = await get_accounts_tools_openai()
    tools_str_2 = "\n".join(f"- **{t.name}**" for t in openai_tools)
    Console().print(RichMarkdown(f"**OpenAI Tools:**\n{tools_str_2}"))

    request = "My name is Kamal and my account is under the name Kamal. What's my balance?"

    with trace("account_mcp_client"):
        agent = Agent(name="account_manager", instructions=instructions, model=model, tools=openai_tools)
        result = await Runner.run(agent, request)
        Console().print(RichMarkdown(result.final_output))

    context = await read_accounts_resource("ed")
    Console().print(RichMarkdown(f"**Account Context:**\n{context}"))

    Console().print(RichMarkdown(Account.get("ed").report())) """

if __name__ == "__main__":    
    asyncio.run(main())