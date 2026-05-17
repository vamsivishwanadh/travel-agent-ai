from typing import TypedDict, Annotated, List
from langgraph.graph.message import add_messages


class TravelAgentState(TypedDict):
    # Full conversation history — add_messages handles appending automatically
    messages: Annotated[List, add_messages]

    # Tool results — written by each tool node, read by claude_node
    flights: dict | None
    hotels: dict | None
    weather: dict | None

    # Set by claude_node to tell LangGraph which tools to call next
    tools_to_call: List[str]

    # Tool input params extracted by Claude
    tool_params: dict | None

    # Set by gmail_node after sending
    itinerary_sent: bool
