# Module 6 Cheat Sheet: Multi-Agent Systems

[![A bright newsroom full of small robots at desks. In the middle, the supervisor with a gold eyeshade and an open notebook, and in front the writer with a typewriter. On the left, the analyst and the risk officer with a traffic signal called watchdog between them, and behind them a flight plan on a map. At the back, a counter named agency with three screens: SPEC, .py and PASS. On the right, the research desk with a librarian and a pricer, a filing cabinet with drawers named network and briefing, and the critic's desk with a checklist and a red pen. At the front, a long table with a thick document and four pages under four reading lamps.](maps/module-06.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-06.html)

One analyst with a full tool wall can do a lot, but not everything at once. In Module 6 the desk becomes a newsroom: an editor, reporters, a sub-editor with a red pen, and a warden who keeps things moving. 📰 [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-06.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The editor | supervisor | Reads the question and the notes, picks who works next, gives one short task. Code rules help: nobody writes without notes, nobody finishes without an answer. | Lab 51 |
| 2 | A desk with its own team | research_desk | A graph inside the graph. Librarian and pricer start at the same time, and only one finished note goes to the editor. Their scribbles stay on the desk. | Lab 52 |
| 3 | Colleagues without a boss | network | Each one does a part and hands the baton on. The watchdog checks every handoff: 6 at most, and after two in a row with nothing new, the writer takes over. | Labs 53 and 58 |
| 4 | The filing cabinet | cases | Redis keeps every network run for a day. Each graph has its own drawer, each analyst a folder. Another graph gets a case only through a check at the door: `CaseFile`. | Lab 54 |
| 5 | The red pen | critic | First a checklist in plain code, then a careful read by the model. A draft comes back with its problems written down. After three drafts it says honestly: `gave_up`. | Lab 55 |
| 6 | The flight plan | planner | For long jobs: at most five steps, flown one at a time. A step fails? Then it plans the rest again, twice at most, and answers from what got done. | Lab 56 |
| 7 | Many readers, one long text | mapreduce | `Send` gives every reader one piece, and nobody sees the rest. Four read at the same time, then the summaries become one. Still too long? Fold again. | Lab 57 |
| 8 | A tiny software company | agency | The PM writes a spec with a check, the developer saves a real file, the reviewer runs both in the sandbox. Only `PASS` counts, and only the developer may write files. | Lab 60 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<case_id>`, fill it in yourself.

| Command | What it does |
|---|---|
| `TOKEN=$(uv run python scripts/get_token.py amina)` then `curl -X POST http://127.0.0.1:8000/v1/team -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/team_energy.json"` | The editor and the team: answer, notes, and who did what. In PowerShell: `$TOKEN = uv run python …`, and `curl.exe` |
| `curl -N -X POST http://127.0.0.1:8000/v1/team/network -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/team_network.json"` | Every handoff, live. Keep the `case_id` at the end. For the desk: `/team/stream` with `team_desk.json`, for a flight plan: `/team/plan` with `team_plan.json` |
| `curl http://127.0.0.1:8000/v1/cases/<case_id> -H "Authorization: Bearer $TOKEN"` | Take a case out of the cabinet |
| `curl -N -X POST http://127.0.0.1:8000/v1/cases/<case_id>/review -H "Authorization: Bearer $TOKEN"` | Watch the red pen, round by round. With `/briefing` instead: two sentences for the client meeting |
| `curl -X POST http://127.0.0.1:8000/v1/documents/markets-review-2026.md/analyse -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/document_focus.json"` | Four readers share the yearly review |
| `docker compose exec redis redis-cli --scan --pattern "*network:amina:*"` | Look into Amina's drawer |
| `docker compose exec api python scripts/benchmark_topologies.py` | Same questions, three team shapes: calls, tokens, seconds. Takes a few minutes ☕ |
| `curl -X POST http://127.0.0.1:8000/v1/agency -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/agency_sector_weights.json"` then `docker compose exec api cat data/workspace/sector_weights.py` | Order a small Python file, then read it. Your PM may pick another name: see `filename` |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Sub-graph | A complete graph used inside another one. Only a slice of the state goes in, one result comes out |
| Handoff | Passing the work, and the reason, to the next agent |
| `Command` | One return value that writes to the state and names the next node |
| Namespace | A prefix that keeps saved work apart: graph, analyst, case |
| Reflection | Making an answer better by reviewing it and trying again |
| Stagnation | Busy, but nothing new. The same note once more, for example |
| Topology | The shape of a team: who works after whom |
| Token | A small piece of text. Every model call reads and writes them, and that costs money or time |
| Least privilege | Everyone gets only the access they really need |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| The editor never sends work to the research desk | The desk opens only when the notes or price tools are loaded | Look for `MCP tools ready:` in `docker compose logs api` (Lab 52) |
| A handoff `"from": "watchdog"` | Two handoffs with nothing new, or the limit was reached | Often nothing. For long questions, raise `SB_TEAM_MAX_TURNS` to 8 (Lab 58) |
| API stops: unknown command `FT.CREATE` | An old Redis without the search features | `image: redis:8.10.3` in `compose.yaml`, then `docker compose up -d --build` (Lab 54) |
| `404` for a case you just made | Every case belongs to the analyst who made it | Use the same person's token, and the full 32-character ID (Lab 54) |
| Every review ends with `gave_up` | Usually the writer keeps rounding a figure | The `critique` events name it. Or allow one more round: `SB_MAX_REVISIONS=3` (Lab 55) |
| The plan has only one step | The model's plan couldn't be read, so this is the fallback | Ask more precisely. `qwen3:4b` plans better than the 1.7b model (Lab 56) |

## 💼 Interview questions

1. **"Supervisor or network?"** "A supervisor when I want control: one place decides. A network when I want flexibility, with code rules so nobody goes in circles. And then I measure both on the same questions before I choose." (Labs 53 and 59)
2. **"How do you stop agents from talking forever?"** "With a counter that ends long runs, and a check for progress. If two handoffs add nothing new, I go back to the last good notes and let the writer finish." (Lab 58)
3. **"How do you check an agent's answer?"** "Cheap, certain checks first, in plain code: length, client, every figure. Only then does a second model read it. The rounds are limited, and the result says so if it never passed." (Lab 55)

## 📰 What you built, lab by lab

| Lab | What you added |
|---|---|
| 51 | An editor who hands out the work |
| 52 | A desk with its own team, inside the team |
| 53 | Colleagues who pass the baton without a boss |
| 54 | A filing cabinet for cases, with a check at the door |
| 55 | A writer, a critic and a red pen |
| 56 | A flight plan for long jobs, with room for detours |
| 57 | Many readers for one long document |
| 58 | A warden for the day the team goes in circles |
| 59 | What does each team shape cost? Measure it |
| 60 | Milestone: a small agency that delivers tested code |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/graphs/team/` | one file per team: supervisor, research_desk, network, critic, planner … |
| `src/sovereign_brain/memory/shared_state.py` | the cabinet: one drawer per graph |
| `src/sovereign_brain/services/benchmark.py` | the token counter |
| `requests/` | ready-made questions for every team |
| `data/workspace/` | the files your agency writes |

Fell behind, or something got tangled? No stress: [snapshot lab-60 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-60).

## 👉 Next: Module 7, Human-in-the-Loop and Observability

Your newsroom works by itself. But some decisions need a person: a big trade, an unusual client, a last look before it's final. In Module 7 you learn how to pause a graph, ask, and carry on exactly where it stopped. See you in Lab 61 👋
