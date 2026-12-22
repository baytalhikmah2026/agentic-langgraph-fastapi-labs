# Module 4 Cheat Sheet: Agent Memory and State Persistence

[![A library with tall bookshelves. In the middle, a robot librarian sits at a reading desk with a thick folder and three open pages. On the left, a counter with a large loan card and a teal archive cabinet labelled PostgreSQL. On the right, a glass globe full of coloured points labelled Qdrant, and a caretaker next to a shredder with a sign: 7 days. At the front, a rail for numbered pages with a second, higher row that starts in the middle. An analyst waits at the entrance.](maps/module-04.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-04.html)

Before Lab 31 your Research Desk forgot every conversation the moment it answered. 📚 Now it runs a whole library: loan cards, an archive that never loses a page, and a catalogue that finds answers by meaning. [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-04.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The loan card | thread_id | One conversation, one card. The analyst writes `energy-risk`, the desk files `amina:energy-risk`. Omar can use the same name and gets a card of his own. | Lab 31 |
| 2 | The archive | Checkpointer | After every station, the whole state is saved: a **checkpoint**. In memory it's gone after a restart, in SQLite after a rebuild. In PostgreSQL it stays, and every copy of the API can read it. | Labs 31 to 33 |
| 3 | The row of drafts | History | **Resume** goes on at the bookmark. **Rewind** runs again from an older page. **Correct** pins a slip on the page right after `intake`. Each new try starts a second row, and the old pages stay. | Labs 35 to 37 |
| 4 | The reading desk | with_memory | What the model reads for one answer: the system prompt, up to 20 older messages, a note with related answers, and the current question. The full folder stays closed next to it. | Labs 39 and 40 |
| 5 | The subject catalogue | Qdrant | Finished answers, filed by meaning and not by date. "Oil and solar" finds "energy stocks". Every search is filtered by analyst and client, so memories stay private. | Lab 38 |
| 6 | Weeding day | Retention | A thread nobody has used for 7 days is erased by a worker that looks every hour. Before that, the model writes a short summary for the catalogue: a **knowledge nugget**. | Labs 34 and 40 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`.

| Command | What it does |
|---|---|
| `bash scripts/backup-db.sh` | Before you touch any data. Windows: `powershell -ExecutionPolicy Bypass -File scripts/backup-db.ps1` |
| `docker compose up -d --build` | After every code change. Your threads and memories live in volumes, so they stay |
| `uv run python scripts/time_travel.py amina energy-review` | The history as a table: step, source, next, checkpoint ID |
| `uv run python scripts/time_travel.py amina energy-review --rewind CHECKPOINT-ID` | Runs again from that page. With `--correct CHECKPOINT-ID --question "…"` you change the question first (pick the row whose `next` is `recall`) |
| `TOKEN=$(uv run python scripts/get_token.py amina)` | Your pass for the requests below. In PowerShell: `$TOKEN = uv run python scripts/get_token.py amina`, and write `curl.exe` instead of `curl` |
| `curl -X POST http://127.0.0.1:8000/v1/threads/energy-risk/resume -H "Authorization: Bearer $TOKEN"` | Finishes a run that stopped halfway. `/archive` instead of `/resume` turns the thread into a summary and erases it |
| `curl -G http://127.0.0.1:8000/v1/memory/recall -H "Authorization: Bearer $TOKEN" --data-urlencode "client_id=C-1042" --data-urlencode "question=How much is in oil and solar?"` | Searches your catalogue by meaning |
| `curl http://127.0.0.1:8000/v1/memory/retention -H "Authorization: Bearer $TOKEN"` | The retention report: what is kept, what is overdue, what was erased |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Checkpoint | The saved state after one step, with its own ID and a link to its parent |
| `snapshot.next` | The stations that were due next. Empty means: the run is finished |
| Fork | A second line of checkpoints that starts at an older one |
| `as_node` | Which station a manual change pretends to come from. It decides what runs next |
| Embedding | A text turned into a list of numbers. Similar meaning, similar direction |
| Episodic, semantic | What was said in this conversation, and what was learned in all of them |
| RAG | Look it up first, then answer with what you found |
| TTL | Time to live: how long something may stay unused before it goes |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| Threads are gone after `docker compose up -d --build` | They were in the memory or in a file of the old container | `SB_CHECKPOINT_STORE: postgres` in `compose.yaml` (Labs 32 and 33) |
| Answers arrive, but `turns` never grows, and the log says `rolling back returned connection` | The checkpointer's connections don't save on their own | `"autocommit": True` in the pool's `kwargs` (Lab 33) |
| `relation "research_threads" does not exist` | New code, but the new tables aren't there yet | `uv run python scripts/seed_db.py` (Lab 34) |
| `409` when you resume, rewind or correct | Nothing is waiting there, or it's the wrong page for a correction | Look at `next` in the history. For a correction it must be `recall` (Labs 35 to 39) |
| The trail says `Not stored: ResponseError` | The embedding model isn't in Ollama | `docker compose exec ollama ollama pull nomic-embed-text:v1.5`, then ask again (Lab 38) |
| Always `Related answers from earlier conversations: 0` | Nothing stored yet, or you ask on the same thread | Ask once, then ask something related on a new thread (Lab 39) |

## 💼 Interview questions

1. **"How do you give an agent long-term memory without filling its context window?"** "I keep the full thread in PostgreSQL but let the model read only the newest messages. Related answers come from a vector database, as a note for one call. Old threads become short summaries." (Labs 39 and 40)
2. **"Your agent crashed at step 7 of 10. What do you do?"** "I look at the last checkpoint and its next stations, and call the graph on the same thread without input. It runs only what's missing. A new input would start all over." (Lab 35)
3. **"How do you keep one user's memories away from another?"** "The user name comes from the token, never from the request. It's part of every thread key, and every vector search is filtered by owner. A test with a second analyst proves it." (Labs 31, 38 and 40)

## 📚 What you built, lab by lab

| Lab | What you added |
|---|---|
| 31 | Threads: follow-up questions that know what came before |
| 32 | SQLite: conversations survive a restart |
| 33 | PostgreSQL with a connection pool, and a backup script |
| 34 | Seven days, then a worker tidies up |
| 35 | Resume: finish a run where it stopped |
| 36 | History and rewind, page by page |
| 37 | Correct a question without hiding the old one |
| 38 | Qdrant: find answers by their meaning |
| 39 | The agent reads both memories before it answers |
| 40 | Milestone: trimmed threads and knowledge nuggets |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/memory/` | threads, checkpoints, retention, corrections, semantic, summaries |
| `src/sovereign_brain/api/v1/` | threads and memory: resume, rewind, correct, archive, recall |
| `scripts/time_travel.py` | history, rewind and correction in the terminal |
| `scripts/backup-db.sh, .ps1` | a copy of the database, into backups/ |
| `requests/` | ready-made questions, with a thread ID |

Fell behind, or something got tangled? No stress: [snapshot lab-40 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-40).

## 👉 Next: Module 5, Tools and the Model Context Protocol

Your agent has a great memory now, but only two tools in its hands. In Module 5 it gets a whole wall of them, starting with a risk calculator in Lab 41. See you in the workshop 👋
