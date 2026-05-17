from agent.state import TravelAgentState
from agent.tools.hotels import search_hotels


def hotel_node(state: TravelAgentState) -> TravelAgentState:
    """Calls the hotel search tool and writes results to state."""
    params = (state.get("tool_params") or {}).get("search_hotels", {})

    result = search_hotels(
        city=params.get("city", ""),
        checkin=params.get("checkin", ""),
        checkout=params.get("checkout", ""),
        budget=params.get("budget", 200),
    )

    remaining = [t for t in state.get("tools_to_call", []) if t != "search_hotels"]

    return {
        **state,
        "hotels": result,
        "tools_to_call": remaining,
    }
