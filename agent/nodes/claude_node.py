import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from agent.state import TravelAgentState
from prompts.system_prompt import SYSTEM_PROMPT

# Initialise the Claude model
llm = ChatAnthropic(model="claude-haiku-4-5-20251001", max_tokens=4096)


def claude_node(state: TravelAgentState) -> TravelAgentState:
    """
    Core reasoning node. Calls Claude to:
    1. Decide which tools to call next (sets tools_to_call)
    2. Synthesise tool results into a final reply (when tools_to_call is empty)
    """

    # Build the message list for Claude
    # Include tool results in the context if they exist
    context_parts = []
    if state.get("flights"):
        context_parts.append(f"Flight results: {json.dumps(state['flights'], indent=2)}")
    if state.get("hotels"):
        context_parts.append(f"Hotel results: {json.dumps(state['hotels'], indent=2)}")
    if state.get("weather"):
        context_parts.append(f"Weather results: {json.dumps(state['weather'], indent=2)}")
    if state.get("itinerary_sent"):
        context_parts.append("Itinerary has been sent via Gmail successfully.")

    messages = [SystemMessage(content=SYSTEM_PROMPT)]

    # Add conversation history
    for msg in state["messages"]:
        messages.append(msg)

    # Inject tool results as context if available
    if context_parts:
        context_text = "\n\n".join(context_parts)
        has_full_plan = bool(
            state.get("flights") and state.get("hotels") and state.get("weather")
        )
        already_sent = bool(state.get("itinerary_sent"))

        if has_full_plan and not already_sent:
            instruction = (
                "Tool results are now available:\n\n"
                f"{context_text}\n\n"
                "This is PASS 2. Put the FULL detailed itinerary (flights, hotels, "
                "weather, day-by-day) in `tool_params.send_gmail.summary`. Put a "
                "SHORT 2-3 sentence preview in `message` (e.g. 'Here's your Rome "
                "plan — Hotel Artemide for 5 nights, mild weather, classic sights "
                "lined up. Emailing the full itinerary now.'). Set `tools_to_call` "
                "to [\"send_gmail\"]. Do NOT set tools_to_call to [] — the email "
                "must still be sent."
            )
        elif already_sent:
            instruction = (
                "Tool results and email status:\n\n"
                f"{context_text}\n\n"
                "This is PASS 3. The email has been sent. Set `tools_to_call` to [] "
                "and write a short confirmation in `message`."
            )
        else:
            instruction = (
                "Tool results are now available:\n\n"
                f"{context_text}\n\n"
                "Synthesise these into a reply in `message`. Set `tools_to_call` to [] "
                "unless more tools are still needed."
            )

        messages.append(HumanMessage(content=instruction))

    # Call Claude
    response = llm.invoke(messages)

    # Parse the JSON response
    try:
        raw = response.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        parsed = json.loads(raw.strip())
    except (json.JSONDecodeError, IndexError) as e:
        # JSON parse failed — most often because the response hit max_tokens and
        # was truncated mid-stream. Log loudly and preserve the existing
        # tools_to_call so a downstream tool (like send_gmail) doesn't get
        # silently dropped.
        print(f"[claude_node] JSON parse failed: {e}. Raw response (first 500 chars): {response.content[:500]!r}")
        parsed = {
            "tools_to_call": state.get("tools_to_call", []),
            "tool_params": state.get("tool_params") or {},
            "message": response.content,
        }

    next_tools = parsed.get("tools_to_call", [])

    updates = {
        **state,
        "messages": state["messages"] + [AIMessage(content=parsed.get("message", ""))],
        "tools_to_call": next_tools,
        "tool_params": parsed.get("tool_params", {}),
    }

    # End of a trip cycle: Claude has acknowledged the sent email and is idle.
    # Clear per-trip flags so the next user request starts from a clean slate.
    if state.get("itinerary_sent") and not next_tools:
        updates["itinerary_sent"] = False
        updates["flights"] = None
        updates["hotels"] = None
        updates["weather"] = None

    return updates
