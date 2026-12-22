# Module 2 Cheat Sheet: The Asynchronous Backbone

[![A round restaurant dining room with a curved kitchen wall at the back. On the left, a guard with a magnifying glass stands at the staff door, and a board with five lamps counts orders. Along the wall stand a pantry with one drawer per client, a shelf under heat lamps, and a stove with a robot chef. An order screen stands on the right. In the middle, one waiter serves three tables.](maps/module-02.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-02.html)

Remember the busy restaurant from Lab 11? 🍽️ One waiter, one stove, and suddenly every table is full. The trick was never to run faster. It was to stop standing next to the stove. [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-02.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The pass check at the door | JWT | Sign in once and you get a signed pass for 30 minutes. The guard checks the seal, the time and the staff list on every order. No valid pass: `401`. | Lab 16 |
| 2 | The order counter | 5/minute | Counts the model orders of each analyst. Number six within a minute gets a polite `429`, so one table can't block the stove for everybody. | Lab 17 |
| 3 | The pantry | PostgreSQL | One drawer per client. Every order opens its own session (`get_session`) and closes it at the end, so two orders never mix. An unknown client gets a `404` before any model time is spent. | Lab 12 |
| 4 | The shelf under the heat lamps | Redis | Same client, same question: the answer stays ready for 10 minutes. If the lamps fail, the kitchen simply cooks again. | Lab 18 |
| 5 | The one stove | The model | The slowest and most expensive place in the house. Many orders can wait here at once, but on a laptop the stove usually cooks one after another. | Labs 11 and 17 |
| 6 | The waiter who never stands still | await | Hands the ticket over, serves other tables, comes back when the bell rings. Only slow work in the waiter's own hands stops everybody, like the password check in Lab 20. Give that to a helper: `run_in_threadpool`. | Labs 11 and 20 |
| 7 | The order screen | SSE | Shows the answer while it is being written: `start`, `node`, `token`, `done`. Doubts like `401` and `404` are settled before the screen lights up, because a started stream has already said 200. | Lab 15 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`.

| Command | What it does |
|---|---|
| `docker compose up -d --build` | First: starts API, Ollama, PostgreSQL and Redis. `docker compose ps` shows when all four are `(healthy)` |
| `uv run python scripts/seed_db.py` | Tables and three sample clients. Safe to run again |
| `uv run python scripts/create_user.py amina --full-name "Amina Rahman"` | Creates your user, or sets a new password (12 characters or more) |
| `uv run python scripts/get_token.py amina` | Prints a pass for 30 minutes. It goes after `Authorization: Bearer` |
| `uv run python scripts/smoke_test.py amina` | One real order through the whole house: `3 of 3 checks passed` |
| `docker compose logs api` | Search it for a request ID and you have the whole story of that order |
| `docker compose exec postgres psql -U sb -d sovereign_brain -c "SELECT id, name, risk_profile FROM clients;"` | Looks into the pantry |
| `docker compose exec redis redis-cli -n 0 --scan --pattern "research:*"` | Looks at the shelf: one key per ready answer. The counters are in database 1 |
| `uv run pytest` | The automatic tests, with a fake model and a fresh SQLite file each. No containers needed |
| `uv run python scripts/create_load_users.py --count 30` then `uv run python scripts/smoke_test.py amina` then `uv run locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 30 --spawn-rate 5 --run-time 2m --csv reports/lab20 --html reports/lab20.html` then `uv run python scripts/latency_report.py reports/lab20_stats.csv` | The rehearsal with 30 analysts. Set `SB_LOAD_TEST_PASSWORD` in this terminal first. Line 2 warms the shelf. Afterwards, run line 1 again with `--disable` |
| `docker compose down` | Closes the house. Clients, users and models stay in their volumes |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Event loop | The head waiter of Python: whenever one task waits, it lets another one go on |
| Blocking call | Slow work without `await`. Inside `async def` it stops every other request too |
| `yield` dependency | FastAPI opens something for a request and closes it afterwards, like `get_session` in `db/session.py` |
| ErrorResponse | The one shape of every error: `error`, `message`, `details`, `request_id` (`schemas/error.py`) |
| Request ID | The ticket number of a request, in the logs, the answer and the header `X-Request-ID` (`core/request_id.py`) |
| Fail open | When the cache is down, the service goes on without it (`core/cache.py`) |
| Fixture | Something pytest prepares for a test: `app`, `client`, `auth_headers` (`tests/conftest.py`) |
| p95 | 95 of 100 requests were at least this fast. The average hides the unlucky ones |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `503` with `model_unavailable` or `database_unavailable` | Ollama or PostgreSQL is not running. `/health` still says `ok`, because it only speaks for the API | `docker compose ps` shows which one is missing, `docker compose up -d` starts it (Lab 13) |
| `401` "The sign-in token has expired" or "is not valid" | A pass lasts 30 minutes. If a brand-new one is refused too, the API still runs with an older `.env` | Get a new token; for the second case run `docker compose up -d --force-recreate api` first (Lab 16) |
| `password authentication failed for user "sb"` | The database was created with another password, and PostgreSQL reads that setting only on its very first start | `docker compose down`, `docker volume rm sovereign-brain_pg-data`, start again, then seed and create your user. This deletes the local clients and users (Lab 12) |
| `coroutine '...' was never awaited` | An `await` is missing, so the work was prepared but never started | Put `await` in front of every `ainvoke`, and use `async for` with `astream` (Lab 11) |
| Under load, even `/health` gets slow | Something blocks the event loop, and every quick request queues behind it | Find the slow work without `await` and run it with `run_in_threadpool` (Lab 20) |

## 💼 Interview questions

1. **"Your async API is fast for one user, but slow under load. What do you look for?"** "A blocked event loop. In my load test even the health check got slow, because the sign-in hashed passwords in async code. I moved that to a worker thread and measured again." (Lab 20)
2. **"Your LLM provider has an outage. What should your API do?"** "Say so clearly. Mine answers 503 in the same shape as every other error, writes the real cause to the log and keeps it away from the caller." (Lab 13)
3. **"What can go wrong when you cache LLM answers?"** "Old answers, so I set a time limit. Answers for the wrong client, so the client is part of the key. And a cache outage, so mine fails open." (Lab 18)

## 🍽️ What you built, lab by lab

| Lab | What you added |
|---|---|
| 11 | `async` and `await`: endpoint, model node, scripts and tests |
| 12 | PostgreSQL, one session per request, the client register |
| 13 | One error card for every failure: 404, 422, 503, 508, 500 |
| 14 | The request ID, from the door to the log |
| 15 | Live answers with Server-Sent Events |
| 16 | Sign-in: Argon2 hashes, signed JWT passes, protected routers |
| 17 | Five model calls a minute for each analyst |
| 18 | Redis: ready answers for 10 minutes, and the counters |
| 19 | One `conftest.py` that prepares the whole test kitchen |
| 20 | Milestone: 30 analysts at once, and the slow cook you found |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/core/` | errors, request_id, security, rate_limit, cache, settings |
| `src/sovereign_brain/db/` | models (clients, users), session, repository |
| `src/sovereign_brain/api/v1/` | auth, clients, health, research (and its stream) |
| `tests/conftest.py` | database, app, client and sign-in for every test |
| `locustfile.py, scripts/` | the 30 analysts, latency_report, get_token, seed_db |

Fell behind, or something got tangled? No stress: [snapshot lab-20 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-20).

## 👉 Next: Module 3, LangGraph Core Mechanics

The house runs, but its brain is still the small two-stop graph from Lab 8. Next you build a real one: a shared state, branches, loops and parallel lines. Lab 21 starts with the memory card every node reads. See you there 👋
