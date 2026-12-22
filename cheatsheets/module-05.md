# Module 5 Cheat Sheet: Tools and the Model Context Protocol

[![A bright workshop. In the middle, a robot stands behind a workbench with a tray labelled RETURNED. Behind it, a tool wall with four labelled tools and a job board with pinned cards. On the left, a large order form next to a press, and a supplier hatch with a clerk who holds a card labelled TOKEN. On the right, a notes room with a guard at the door and a thick-walled sandbox with a round window. At the front, a strip with three sockets labelled market, desk and notes, with cables to the hatch and the notes room.](maps/module-05.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-05.html)

At the start of Module 5 the analyst had two tools. 🧰 Now there's a whole workshop: strict order forms, sockets for other teams' machines, a guard at the notes room and a blast room for risky jobs. [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-05.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The order form | args_schema | The model fills in a Pydantic form, plain Python does the sum. A 120% fall or an invented field never reaches the press. Same input, same answer, every time. | Lab 41 |
| 2 | The tool wall | RESEARCH_TOOLS | One list for both sides: `bind_tools` offers it to the model, `ToolNode` runs it. So the model can't order a tool that the graph doesn't have. | Labs 42 and 48 |
| 3 | The returned slips | Tool errors | A failing tool doesn't stop the request. The model reads the note on the slip and tries again. After more than 2 errors in one question, the desk says honestly that it can't. | Lab 43 |
| 4 | The sockets | MCP | Each MCP server is a small process of its own. The API starts it, asks which tools it has, and adds them to the wall. A broken plug gives a warning, not a crash. | Lab 44 |
| 5 | The supplier hatch | market | Only this server holds the token, the model never sees it. Every answer from the price API is checked: no extra fields, a price above 0, US dollars only. | Labs 46 and 48 |
| 6 | The guarded notes room | notes | The guard works out where a name really leads, `..` and links included, and only then decides. Every read and every change goes into the audit file. | Lab 45 |
| 7 | The blast room | sandbox | The model may write its own Python. First a check reads the code, then it runs in a container without network, secrets or memory of the last run. After 5 seconds it's over. | Lab 47 |
| 8 | The job board | Assistant | `/v1/assistant` plans, works and shows every step as a checked event. A report always follows the same route: facts first, then the form, then a check against the facts. | Labs 49 and 50 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`.

| Command | What it does |
|---|---|
| `uv run python scripts/stress_test_demo.py` | The form the model sees, one good order and one bad one |
| `uv run python scripts/show_tool_calls.py` | What your real model orders. Needs Ollama |
| `uv run python scripts/tool_error_demo.py` | A slip comes back and gets fixed. Needs no services |
| `uv run python scripts/mcp_discover.py` | Starts the MCP servers and lists their tools: 7 since Lab 48 |
| `docker compose up -d --build` then `docker compose logs api \| grep "MCP tools ready"` | New code in, then look if the servers started. In PowerShell: `Select-String` instead of `grep` |
| `TOKEN=$(uv run python scripts/get_token.py amina)` then `curl http://127.0.0.1:8000/v1/tools -H "Authorization: Bearer $TOKEN"` | The catalogue: every tool, `local` or `mcp`. In PowerShell: `$TOKEN = uv run python …`, and `curl.exe` |
| `curl -N -X POST http://127.0.0.1:8000/v1/assistant -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d "@requests/assistant_research.json"` | The job board, live. With `assistant_report.json` you get a report |
| `docker compose exec api cat data/audit/notes_audit.jsonl` | The guard's logbook: who read which note |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Function calling | The model answers with a request to run a tool, instead of text |
| Tool schema | Names, types and limits of a tool's inputs. The model reads it before it orders |
| Host, client, server | MCP: your API, the connection inside it, and the small program that offers tools |
| stdio | Host and server talk through standard input and output. No port needed |
| Directory traversal | Leaving the allowed folder with `..` or a full path |
| Data poisoning | Wrong or hostile data that steers a system the wrong way |
| gVisor (`runsc`) | Linux only: a small extra kernel between the container and your real one |
| Structured output | An answer in a fixed shape. It fixes the shape, not the truth, so check the facts too |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| The model answers in words and calls no tool | The question took the general track, or a small model skipped it | Look at the `classify` line in the trail, use `qwen3:4b`, ask again (Labs 42 and 45) |
| `MCP tools not available` in the API log | One of the servers didn't start | `uv run python -m sovereign_brain.mcp_servers.desk` shows the real error. Silence is good: it's waiting (Lab 44) |
| A settings error about `SB_MCP_SERVERS` | Lists in `.env` are read as JSON | Square brackets and double quotes: `["desk"]` (Lab 44) |
| Every price ends in a tool error with `401` | Server and price API have different tokens | One `SB_MARKET_API_TOKEN` in `.env`, then `docker compose up -d --force-recreate api market` (Lab 46) |
| Every `run_python` order comes back | The check refused the code, or the API can't reach the sandbox | Read the slip. For a connection error: `api` needs both networks, `default` and `sandbox-net` (Lab 47) |
| Every report says `"checked": false` | The model's drafts don't match the facts, so you get the plain report | Read the `check` notes. `qwen3:4b` copies figures better than the 1.7b model (Lab 49) |

## 💼 Interview questions

1. **"What happens when your agent's tool fails?"** "The error becomes a message that the model can read. It fixes its arguments and tries again, but only a few times. After that, my agent says honestly that it couldn't get the data." (Lab 43)
2. **"How do you let an agent read files safely?"** "One fixed folder, one file type. I resolve the full path first and then check that it's still inside. Comparing only the text isn't enough, because two dots can hide in the middle. Every access is logged." (Lab 45)
3. **"How would you let a model run its own code?"** "Two walls. A check reads the code and refuses risky imports and names. Then it runs in a locked container: no network, no secrets, read-only disk, tight limits, nothing kept. On Linux I add gVisor." (Lab 47)

## 🧰 What you built, lab by lab

| Lab | What you added |
|---|---|
| 41 | A calculator with a strict order form |
| 42 | The tool wall, and the catalogue the model reads |
| 43 | Slips that come back, and a limit on retries |
| 44 | Your first MCP server, plugged in |
| 45 | Research notes behind a guarded door |
| 46 | Live prices through a hatch that holds the token |
| 47 | A sandbox for the model's own Python |
| 48 | Several tools at once: wait for the slowest, not for all |
| 49 | Reports with a fixed route and a fixed shape |
| 50 | Milestone: the assistant that shows its work |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/tools/` | risk, registry, errors, mcp_host, sandbox |
| `src/sovereign_brain/mcp_servers/` | desk, notes and market |
| `src/sovereign_brain/market/, sandbox/` | the price API and the code runner, each in its own container |
| `src/sovereign_brain/graphs/report.py` | gather, draft, check, fallback |
| `data/research_notes/` | the three notes behind the guard |

Fell behind, or something got tangled? No stress: [snapshot lab-50 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-50).

## 👉 Next: Module 6, Multi-Agent Systems

One analyst with a full tool wall can do a lot. But who edits, who checks the facts, who plans the big jobs? In Module 6 your desk becomes a newsroom with a whole team of agents. See you in Lab 51 👋
