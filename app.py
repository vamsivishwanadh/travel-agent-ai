import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

load_dotenv()

from agent.graph import graph

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sombabu — Travel Agent AI",
    page_icon="✈️",
    layout="centered"
)

# ── Session state init ────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "session-1"

if "agent_state" not in st.session_state:
    st.session_state.agent_state = {
        "messages": [],
        "flights": None,
        "hotels": None,
        "weather": None,
        "tools_to_call": [],
        "tool_params": None,
        "itinerary_sent": False,
    }

# ── Header ────────────────────────────────────────────────────────────────────
st.title("✈️ Sombabu — Travel Agent AI")
st.caption("Powered by LangGraph · Claude · MCP")

# ── Tool status sidebar ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛠 Tools")
    agent_state = st.session_state.agent_state

    st.markdown(
        f"{'✅' if agent_state.get('flights') else '⬜'} **Flight Search**"
    )
    st.markdown(
        f"{'✅' if agent_state.get('hotels') else '⬜'} **Hotel Search**"
    )
    st.markdown(
        f"{'✅' if agent_state.get('weather') else '⬜'} **Weather**"
    )
    st.markdown(
        f"{'✅' if agent_state.get('itinerary_sent') else '⬜'} **Gmail**"
    )

    st.divider()
    st.markdown("### 💡 Try these")
    suggestions = [
        "Plan a 5-day trip to Rome",
        "Flights from Hyderabad to London in June",
        "Hotels in Paris under $150/night",
        "Weather in Tokyo in July",
    ]
    for s in suggestions:
        if st.button(s, use_container_width=True):
            st.session_state.pending_input = s

    st.divider()
    if st.button("🗑 Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.agent_state = {
            "messages": [],
            "flights": None,
            "hotels": None,
            "weather": None,
            "tools_to_call": [],
            "tool_params": None,
            "itinerary_sent": False,
        }
        st.rerun()

# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Handle suggestion button clicks ──────────────────────────────────────────
if "pending_input" in st.session_state:
    user_input = st.session_state.pop("pending_input")
else:
    user_input = st.chat_input("Where would you like to travel?")

# ── Process user input ────────────────────────────────────────────────────────
if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Run the LangGraph agent
    with st.chat_message("assistant"):
        with st.spinner("Sombabu is thinking..."):
            try:
                # Build the input state
                current_state = st.session_state.agent_state.copy()
                current_state["messages"] = current_state["messages"] + [
                    HumanMessage(content=user_input)
                ]

                # Invoke the graph
                config = {"configurable": {"thread_id": st.session_state.thread_id}}
                result = graph.invoke(current_state, config=config)

                # Extract the last AI message
                ai_messages = [
                    m for m in result["messages"]
                    if hasattr(m, "type") and m.type == "ai"
                ]
                reply = ai_messages[-1].content if ai_messages else "Sorry, I couldn't process that."

                # Update session state with latest agent state
                st.session_state.agent_state = result

                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

            except Exception as e:
                error_msg = f"Something went wrong: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

    st.rerun()
