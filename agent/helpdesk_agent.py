import asyncio
import traceback
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import MessagesState, StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from config import GROQ_API_KEY, GROQ_MODEL
from agent.context import CURRENT_USER
import importlib.util
_bridge_path = Path(__file__).resolve().parent.parent / 'mcp' / 'bridge.py'
_spec = importlib.util.spec_from_file_location('ai09_mcp_bridge', _bridge_path)
_bridge = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bridge)
call_mcp_tool = _bridge.call_mcp_tool


@tool
async def search_tickets(keyword: str = "", status: str = "") -> str:
    """Search tickets belonging to the currently authenticated employee."""
    return await call_mcp_tool(
        "search_tickets",
        {
            "keyword": keyword or None,
            "status": status or None,
            "user_id": CURRENT_USER.user_id,
            "user_role": CURRENT_USER.role,
        },
    )


@tool
async def get_ticket(ticket_id: int) -> str:
    """Get details of a ticket, subject to backend authorization."""
    return await call_mcp_tool(
        "get_ticket",
        {
            "ticket_id": ticket_id,
            "requesting_user_id": CURRENT_USER.user_id,
            "requesting_user_role": CURRENT_USER.role,
        },
    )


tools = [search_tickets, get_ticket]

llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=0,
).bind_tools(tools)

SYSTEM_PROMPT = """
You are an employee helpdesk assistant.
Use tools to retrieve ticket information.
Never invent ticket IDs, statuses, comments, or user details.
Only report information returned by tools.
The authenticated identity and permissions are supplied by the application.
Never request or invent authorization details.
You cannot add comments or approve write operations.
If information is unavailable, say so clearly.
Keep responses concise and helpful.
"""


async def call_model(state: MessagesState):
    response = await llm.ainvoke(
        [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    )
    return {"messages": [response]}


workflow = StateGraph(MessagesState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tools))
workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", tools_condition)
workflow.add_edge("tools", "agent")

app = workflow.compile()


async def run_agent(question: str):
    result = await app.ainvoke(
        {"messages": [HumanMessage(content=question)]}
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    question = input("Ask the Helpdesk Agent: ")
    try:
        answer = asyncio.run(run_agent(question))
        print("\n===== AGENT RESPONSE =====")
        print(answer)
    except Exception as exc:
        traceback.print_exc()



