from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from agent.state import TravelAgentState
from agent.nodes.claude_node import claude_node
from agent.nodes.flight_node import flight_node
from agent.nodes.hotel_node import hotel_node
from agent.nodes.weather_node import weather_node
from agent.nodes.gmail_node import gmail_node


def route_after_claude(state: TravelAgentState) -> str:
    """After Claude runs, dispatch to the first pending tool, or END if there are none."""
    tools = state.get("tools_to_call", [])

    if "search_flights" in tools:
        return "flight_search"
    if "search_hotels" in tools:
        return "hotel_search"
    if "get_weather" in tools:
        return "weather"
    if "send_gmail" in tools:
        return "gmail"

    return END


def route_after_tool(state: TravelAgentState) -> str:
    """After any tool runs, check if more tools are pending. If yes, stay in tools. If no, go to Claude to synthesise."""
    tools = state.get("tools_to_call", [])

    if "search_flights" in tools:
        return "flight_search"
    if "search_hotels" in tools:
        return "hotel_search"
    if "get_weather" in tools:
        return "weather"
    if "send_gmail" in tools:
        return "gmail"

    # All tools done — now go to Claude to synthesise
    return "claude"


def build_graph():
    builder = StateGraph(TravelAgentState)

    builder.add_node("claude", claude_node)
    builder.add_node("flight_search", flight_node)
    builder.add_node("hotel_search", hotel_node)
    builder.add_node("weather", weather_node)
    builder.add_node("gmail", gmail_node)

    builder.set_entry_point("claude")

    # Claude decides which tools to call
    builder.add_conditional_edges(
        "claude",
        route_after_claude,
        {
            "flight_search": "flight_search",
            "hotel_search": "hotel_search",
            "weather": "weather",
            "gmail": "gmail",
            END: END,
        }
    )

    # After each tool, check if more tools are pending before going back to Claude
    for tool_node in ["flight_search", "hotel_search", "weather", "gmail"]:
        builder.add_conditional_edges(
            tool_node,
            route_after_tool,
            {
                "flight_search": "flight_search",
                "hotel_search": "hotel_search",
                "weather": "weather",
                "gmail": "gmail",
                "claude": "claude",
            }
        )

    memory = MemorySaver()
    return builder.compile(checkpointer=memory)


# Compile once at import time
graph = build_graph()
