from agent.state import TravelAgentState
from agent.tools.flights import search_flights


def flight_node(state: TravelAgentState) -> TravelAgentState:
    """Calls the flight search tool and writes results to state."""
    params = (state.get("tool_params") or {}).get("search_flights", {})

    result = search_flights(
        from_city=params.get("from", ""),
        to_city=params.get("to", ""),
        date=params.get("date", ""),
        passengers=params.get("passengers", 1),
    )

    # Remove search_flights from the queue and write results to state
    remaining = [t for t in state.get("tools_to_call", []) if t != "search_flights"]

    return {
        **state,
        "flights": result,
        "tools_to_call": remaining,
    }
