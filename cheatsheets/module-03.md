# Module 3 Cheat Sheet: LangGraph Core Mechanics

[![A model railway on a wooden table. On the left, a small train with an open logbook stands at the ticket office; next to it a station master holds an orders sheet. At a signal box the track splits. The upper line passes a robot at the analyse platform, a tools depot on its own loop and an inspector at the review platform, with a loop line leading back. The lower line passes the explain platform. The upper line ends at an arrivals board on the right. A map of the network stands at the front.](maps/module-03.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-03.html)

Look back at Lab 21: two stations and one straight track. 🚂 By Lab 30 your train picks its own line, fetches supplies, goes round again when a figure is wrong, and writes everything into its logbook. [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-03.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The train and its logbook | ResearchState | Everything one request knows. Some lines are replaced (`status`, `answer`), others only grow (`messages`, `trail`). The **reducer** next to a field decides which. Forget it and earlier lines vanish without a sound. | Labs 21 and 26 |
| 2 | Ticket office and arrivals board | Schemas | Three fields go in: `client_id`, `client_profile`, `question`. Three come out: `answer`, `route`, `checked`. The logbook stays on the train. | Lab 25 |
| 3 | The orders for this journey | ResearchContext | The network is built once. Each run brings its own sheet: the portfolio service, the analyst, the limits. Nodes read it through `Runtime`, tools through `ToolRuntime`. | Lab 28 |
| 4 | The signal box | classify | Reads the question and sets the points: `portfolio` goes up to the tools, `general` goes down to `explain`. The model decides. If it can't, the word rules from Lab 23 do. | Labs 23 and 30 |
| 5 | The depot | tools | The model only asks. `ToolNode` fetches, and the train returns to `analyse` with real figures on board. That round trip is **ReAct**: reason, act, look, reason again. | Lab 22 |
| 6 | The inspector and the loop | review | Every figure in the draft must come from the tools or the question. If not, the train goes round again, at most twice (`SB_MAX_REVISIONS`). The emergency brake for all loops is the recursion limit: 25 steps. | Lab 24 |
| 7 | The network map | Mermaid | Drawn from the code, never by hand. Change a track without printing a new map, and a test tells you. | Lab 27 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`.

| Command | What it does |
|---|---|
| `docker compose up -d --build` | After every change to the graph. Without it, the API still runs the old network |
| `uv run python scripts/seed_db.py` | Loads the three clients and their 13 positions, so the depot isn't empty |
| `uv run python scripts/export_graph_diagram.py` | Prints a new map: `docs/research_graph.md` |
| `uv run pytest tests/unit/test_nodes.py -v` | Tests single stations. `uv run pytest` runs everything |
| `TOKEN=$(uv run python scripts/get_token.py amina)` | Your pass for the requests below. In PowerShell: `$TOKEN = uv run python scripts/get_token.py amina`, and write `curl.exe` instead of `curl` |
| `curl -X POST http://127.0.0.1:8000/v1/research/trace -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/research_oil.json"` | The answer with its whole logbook. The best place to look when a route surprises you |
| `curl http://127.0.0.1:8000/v1/graphs/research/state -H "Authorization: Bearer $TOKEN"` | The stations, and which fields grow or get replaced. `/schema` shows what goes in and out, `/diagram` the map |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Reducer | The rule that joins a node's update with the old value. No rule means: replace |
| Node update | A node returns only what it changes. A misspelt field name is dropped in silence |
| Router function | Reads the state and names the next track. It changes nothing: `pick_track`, `after_review` |
| Path map | Translates the router's answer into a station: `{"portfolio": "analyse", "general": "explain"}` |
| Structured output | The model fills in a fixed form instead of writing freely: `RouteDecision` with `route` and `reason` |
| Fallback | The simpler way that takes over when the clever one fails |
| `output_keys` | Asks one run for extra fields, like the trail, without changing what everybody else gets |
| Spy | A stand-in that remembers how it was called: `AsyncMock(spec=PortfolioService)` |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `steps` or `trail` holds only the last station | The field has no reducer, so every station writes over the one before. No error, the lines are just gone | `Annotated[list[TrailEntry], operator.add]` (Labs 21 and 26) |
| The answer says there are no positions | The table `positions` is empty in your database | `uv run python scripts/seed_db.py`, then ask again (Lab 22) |
| Every trail shows `(rules fallback)` | The model gives no usable decision. Your requests still work, only with the simple rules | Look for `Model router failed` in `docker compose logs api`, check with `docker compose exec ollama ollama list` that the model is there, and prefer `qwen3:4b` (Lab 30) |
| `AttributeError: 'NoneType' object has no attribute 'analyst'` | The run left without its orders sheet | Pass `context=context` to `ainvoke` and `astream` (Lab 28) |
| `docs/research_graph.md is out of date` | The graph has changed, the map hasn't | Run `scripts/export_graph_diagram.py`, commit both together (Lab 27) |

## 💼 Interview questions

1. **"How do you make an LLM-based router reliable?"** "I let the model choose from a closed list with structured output. If the call fails or brings no decision, simple word rules take over. And the trail records who decided and why." (Lab 30)
2. **"How do you stop an agent loop from running forever?"** "With two brakes. A counter in the state ends the review after two rounds, and a recursion limit stops everything else. I prove both with a fake model that never gives up." (Lab 24)
3. **"How do you keep an LLM from inventing numbers?"** "The model only asks for a tool, my code reads the database. Then a plain Python check compares every figure in the draft with the tool results. It can't judge words, so I say that openly." (Labs 22 and 24)

## 🚂 What you built, lab by lab

| Lab | What you added |
|---|---|
| 21 | `ResearchState`: which lines grow, which are replaced |
| 22 | The ReAct loop: `analyse`, two portfolio tools and back |
| 23 | Conditional edges: two tracks for two kinds of questions |
| 24 | The review loop, with two brakes |
| 25 | Input and output schemas: three fields in, three out |
| 26 | The trail: what each station decided, and when |
| 27 | A diagram from the code, with a test that keeps it honest |
| 28 | `ResearchContext`: every run brings its own orders |
| 29 | Unit tests for single stations, with a spy |
| 30 | Milestone: the model sets the points, the rules stand by |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/graphs/` | research, routing, review, trail, context, diagram |
| `src/sovereign_brain/tools/` | what the model may ask for |
| `src/sovereign_brain/services/` | portfolio: the bank's figures, no AI inside |
| `docs/research_graph.md` | the map, written by the script |
| `tests/unit/, tests/graphs/` | single stations, whole journeys |

Fell behind, or something got tangled? No stress: [snapshot lab-30 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-30).

## 👉 Next: Module 4, Agent Memory and State Persistence

One thing still bothers the train: when it arrives, it forgets the whole journey. Ask a follow-up question and it starts from zero. In Lab 31 you give it a memory. See you there 👋
