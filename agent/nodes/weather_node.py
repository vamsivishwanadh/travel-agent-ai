from agent.state import TravelAgentState
from agent.tools.weather import get_weather


def weather_node(state: TravelAgentState) -> TravelAgentState:
    """Calls the weather tool and writes results to state."""
    params = (state.get("tool_params") or {}).get("get_weather", {})

    result = get_weather(
        city=params.get("city", ""),
        period=params.get("period", ""),
    )

    remaining = [t for t in state.get("tools_to_call", []) if t != "get_weather"]

    return {
        **state,
        "weather": result,
        "tools_to_call": remaining,
    }
