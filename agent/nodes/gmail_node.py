import asyncio
import os

from agent.state import TravelAgentState


def gmail_node(state: TravelAgentState) -> TravelAgentState:
    """
    Sends the trip itinerary via the Gmail MCP server.
    Runs the async MCP call synchronously for LangGraph compatibility.
    """
    params = (state.get("tool_params") or {}).get("send_gmail", {})
    summary = params.get("summary", "Your travel itinerary is ready.")

    result = asyncio.run(_send_via_mcp(summary))

    remaining = [t for t in state.get("tools_to_call", []) if t != "send_gmail"]

    return {
        **state,
        "itinerary_sent": result.get("success", False),
        "tools_to_call": remaining,
    }


async def _send_via_mcp(summary: str) -> dict:
    """Connects to the local Gmail MCP server over stdio and sends the itinerary."""
    recipient = os.environ.get("GMAIL_RECIPIENT")
    if not recipient:
        return {"success": False, "error": "GMAIL_RECIPIENT not set in environment"}

    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient

        client = MultiServerMCPClient({
            "gmail": {
                "command": "npx",
                "args": ["-y", "@gongrzhe/server-gmail-autoauth-mcp"],
                "transport": "stdio",
            }
        })

        tools = await client.get_tools()

        send_tool = next(
            (t for t in tools if "send" in t.name.lower() and "email" in t.name.lower()),
            None,
        )
        if send_tool is None:
            send_tool = next((t for t in tools if "send" in t.name.lower()), None)

        if send_tool is None:
            available = [t.name for t in tools]
            return {"success": False, "error": f"No send tool found. Available: {available}"}

        await send_tool.ainvoke({
            "to": [recipient],
            "subject": "Your Travel Itinerary from Atlas",
            "body": summary,
        })

        return {"success": True}

    except Exception as e:
        print(f"Gmail MCP error: {type(e).__name__}: {e}")
        return {"success": False, "error": f"{type(e).__name__}: {e}"}
