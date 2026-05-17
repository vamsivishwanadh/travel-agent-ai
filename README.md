# Travel Agent AI (Atlas)

A LangGraph-orchestrated travel planning agent built primarily as a **demo of multi-tool orchestration, observability, and MCP integration** — not as a production travel product. The data flowing through it is mock by default; real APIs are wired in as optional fallbacks but are not the point of the project.

## What this project demonstrates

- **Tool orchestration with LangGraph** — a stateful graph routes a single user request through multiple tool nodes (flights, hotels, weather, gmail) and back to the LLM for synthesis, in a controlled multi-pass flow.
- **LLM-driven routing** — Claude (Anthropic) decides which tools to call and in what order by returning a structured JSON plan; the graph's conditional edges act on that plan.
- **MCP (Model Context Protocol) integration** — the Gmail step connects to a local Gmail MCP server over stdio, demonstrating how an MCP tool plugs into a LangGraph node.
- **Observability via LangSmith** — every node invocation, LLM call, and state transition is automatically traced when `LANGCHAIN_TRACING_V2=true`, giving full visibility into a single run.
- **Streamlit frontend** — a chat UI that drives the graph end-to-end. Streamlit is the user-facing layer; LangSmith observes the graph from the side. Streamlit does not talk to LangSmith directly — tracing is wired into the LangChain/LangGraph runtime itself.

## Architecture

```
                        ┌──────────────┐
   user chat ──────────▶│   Streamlit  │  app.py
                        │     (UI)     │
                        └──────┬───────┘
                               │ HumanMessage
                               ▼
                        ┌──────────────┐
                        │  LangGraph   │  agent/graph.py
                        │   StateGraph │  (MemorySaver checkpoint)
                        └──────┬───────┘
                               │
                               ▼
                        ┌──────────────┐
                        │  claude_node │  Anthropic Claude Haiku 4.5
                        │  (planner +  │  emits JSON: tools_to_call + params
                        │  synthesiser)│
                        └──────┬───────┘
                               │ route_after_claude
        ┌──────────────┬───────┴────────┬──────────────┐
        ▼              ▼                ▼              ▼
 ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
 │flight_node  │ │ hotel_node  │ │weather_node │ │ gmail_node  │
 │ Amadeus API │ │ mock only   │ │ OpenWeather │ │ Gmail MCP   │
 │ or mock     │ │             │ │ API or mock │ │ (stdio)     │
 └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
        │              │                │              │
        └──────────────┴────────┬───────┴──────────────┘
                                │ route_after_tool
                                ▼
                       back to claude_node
                       (synthesise / next pass)
                                │
                                ▼
                              END
```

Throughout the run, **LangSmith** (when enabled) captures every node, every LLM call, every state mutation as a single trace tree — that's the observability angle.

## The three-pass orchestration flow

A full trip plan request runs through three distinct passes through `claude_node`, with tool nodes firing between them:

1. **Pass 1 — Gather.** Claude reads the user request, returns `tools_to_call: ["search_flights", "search_hotels", "get_weather"]`. The graph fans out across the three tool nodes in sequence, each writing its result into state.
2. **Pass 2 — Synthesise & email.** With all three results in context, Claude writes the full itinerary into `tool_params.send_gmail.summary` and a short preview into `message`, with `tools_to_call: ["send_gmail"]`. The gmail node fires, calling the Gmail MCP server.
3. **Pass 3 — Confirm.** With `itinerary_sent=True` in context, Claude writes a short confirmation and returns `tools_to_call: []`. The graph hits `END`. Per-trip flags (`flights`, `hotels`, `weather`, `itinerary_sent`) are reset so the next user request starts clean.

The system prompt and an in-conversation per-turn instruction (injected by `claude_node` based on current state) together steer Claude into the right pass at each step.

## Data sources — what's mock vs. real

| Tool          | Default behavior | Real API path                           |
|---------------|------------------|------------------------------------------|
| search_flights | Mock data        | Amadeus (when `AMADEUS_API_KEY` / `AMADEUS_API_SECRET` set) |
| search_hotels  | Mock only        | None wired yet                           |
| get_weather    | Mock fallback    | OpenWeatherMap (when `OPENWEATHERMAP_API_KEY` set; returns current conditions only, not forecast) |
| send_gmail     | Real (via MCP)   | `@gongrzhe/server-gmail-autoauth-mcp` over stdio, OAuth-backed |

**Important caveat:** even when the real API paths are active, this project is **not** intended for real travel booking. The orchestration pattern is the deliverable. Treat the data as illustrative.

## Project layout

```
travel-agent-ai/
├── app.py                          # Streamlit chat UI
├── agent/
│   ├── graph.py                    # LangGraph StateGraph wiring + routers
│   ├── state.py                    # TravelAgentState TypedDict
│   ├── nodes/
│   │   ├── claude_node.py          # planner + synthesiser (Anthropic Claude)
│   │   ├── flight_node.py
│   │   ├── hotel_node.py
│   │   ├── weather_node.py
│   │   └── gmail_node.py           # Gmail MCP client (stdio transport)
│   └── tools/
│       ├── flights.py              # Amadeus + mock
│       ├── hotels.py               # mock (with input coercion)
│       └── weather.py              # OpenWeatherMap + mock
├── prompts/
│   └── system_prompt.py            # Atlas persona + 3-pass orchestration rules
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Python environment

```bash
python -m venv venv
venv\Scripts\activate          # Windows PowerShell
pip install -r requirements.txt
```

### 2. Environment variables

Copy `.env.example` to `.env` and fill in:

```
ANTHROPIC_API_KEY=...            # required — drives the LLM
OPENWEATHERMAP_API_KEY=...       # optional — falls back to mock if absent
AMADEUS_API_KEY=...              # optional
AMADEUS_API_SECRET=...           # optional

GMAIL_RECIPIENT=you@example.com  # required if you want send_gmail to work

LANGCHAIN_TRACING_V2=true        # optional — enables LangSmith tracing
LANGCHAIN_API_KEY=...            # optional
LANGCHAIN_PROJECT=travel-agent-ai
```

### 3. Gmail MCP (one-time)

The Gmail node spawns `@gongrzhe/server-gmail-autoauth-mcp` over stdio via `npx`, so you need Node.js installed. Then authenticate once:

```bash
npx @gongrzhe/server-gmail-autoauth-mcp auth
```

This opens a browser for Google OAuth and caches a token locally. Subsequent runs reuse the cached credentials.

### 4. Run

```bash
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

## Try it

In the chat box:

> Plan a 5-day trip to Rome in October, 2 travellers, budget $200/night.

Watch the sidebar — flight / hotel / weather / gmail indicators flip to ✅ as each node fires. The chat shows a short preview; the full itinerary lands in the configured Gmail inbox.

If `LANGCHAIN_TRACING_V2=true`, head to [smith.langchain.com](https://smith.langchain.com) → your `travel-agent-ai` project → and you'll see the full trace tree for that run.

## Tech stack

- **LangGraph** — graph orchestration, `StateGraph`, `MemorySaver` for in-memory checkpoints.
- **LangChain** — `ChatAnthropic` wrapper, `langchain-mcp-adapters` for the Gmail MCP client.
- **Anthropic Claude** — Haiku 4.5 (`claude-haiku-4-5-20251001`) for planning and synthesis.
- **MCP (Model Context Protocol)** — Gmail integration via `@gongrzhe/server-gmail-autoauth-mcp`.
- **LangSmith** — distributed tracing of every node, LLM call, and state transition.
- **Streamlit** — chat UI.
- **External APIs (optional):** Amadeus (flights), OpenWeatherMap (weather).

## Known limitations

- **Hotels are mock-only.** No Booking.com / Hotels.com integration yet.
- **Weather is point-in-time, not forecast.** OpenWeatherMap's free endpoint returns current conditions; Claude is fed that and a `period` string and is expected to write something plausible. Don't trust the temperatures.
- **Single-thread session.** All Streamlit sessions share `thread_id="session-1"` in the LangGraph checkpoint, so per-trip flag resets in `claude_node` matter to avoid contamination across user turns.
- **No tool retries or error UI.** If a tool node throws, the error surfaces in Streamlit's error component but the graph state isn't rolled back cleanly.
- **OAuth token storage is the MCP server's responsibility.** It caches under the MCP package's directory; rotating Google credentials requires re-running the `auth` command.

## What was fixed during development (orchestration debugging log)

This project surfaced a few classic LangGraph-with-LLM-routing issues worth noting:

1. `route_after_claude` was referenced in `graph.py` but never defined — `NameError` at import time. Added it as a mirror of `route_after_tool` that returns `END` instead of looping back.
2. `search_hotels` blew up with `can't multiply sequence by non-int of type 'float'` because Claude was returning `budget` as a string. Tool now coerces with `float()` at the boundary.
3. The Gmail node originally pointed at a fabricated `https://gmailmcp.googleapis.com/mcp/v1` URL and used `async with` on a non-context-manager client. Rewritten to use the real `@gongrzhe/server-gmail-autoauth-mcp` over stdio with the correct `MultiServerMCPClient` API, and to pass a `to` field from `GMAIL_RECIPIENT`.
4. `send_gmail` wasn't firing even after the MCP fix because:
   - The system prompt only triggered Gmail when the user explicitly asked — rewritten as a three-pass flow that emails proactively after a full plan.
   - The per-turn nudge in `claude_node` said "synthesise into a reply," which overrode the system prompt's Pass 2 rule. Now branches on state to inject pass-specific instructions.
   - `max_tokens=1000` truncated Pass 2 mid-JSON; the fallback parser then zeroed `tools_to_call`, silently killing the email. Raised to 4096 and the fallback now preserves prior `tools_to_call` instead of dropping it.
   - `itinerary_sent` was never reset, so once true the context permanently told Claude the job was done. Now cleared at end of cycle.

These are the kinds of things LangSmith traces make findable in minutes instead of hours — which is itself part of the demo.
