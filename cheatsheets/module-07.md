# Module 7 Cheat Sheet: Human-in-the-Loop and Observability

[![A small bright airport. On the runway at the front stands a little plane named C-1042, waiting in front of a sign that says HOLD. On the left, a hangar labelled gather, draft, check, and Amina at a desk. In the middle, the control tower with Omar, and in front of it Layla with a lever and three signs: done, retry, fallback. At the back left, a wall of screens with a bell, at the back right a radar screen with a dish. On the right, a golden flight recorder with a list of names, and a baggage X-ray labelled langsmith.](maps/module-07.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-07.html)

Your team can now do a lot by itself. But a report that goes to a client is a big moment, and big moments need a person. In Module 7 the desk gets a control tower: reports wait before take-off, people decide, and everything is recorded. 🛫 [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-07.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The hold line | deliver | The graph stops just before `deliver`, and the report waits, safe in PostgreSQL. For minutes or for days. `ainvoke(None)` carries on from exactly there. | Lab 61 |
| 2 | The hangar | draft | Here every draft is made and checked. Want a look before the check? `?inspect=draft` stops this one plane outside, for a walk-around. A sent-back report comes in here again. | Labs 62 and 64 |
| 3 | The tower | decision | Approve, reject, or send it back with a note. Always a second person: whoever asked for the report can't clear it. Four eyes see more than two. | Labs 63 and 64 |
| 4 | The lead's switch | override | A desk lead may write a new report or choose the plain one. The new figures are checked like the model's, and then somebody else has to clear it. | Lab 65 |
| 5 | The radar | jaeger | One request is one trace: every station and every model call is a bar, as long as it took. Why was it slow? You see it in a moment. | Lab 66 |
| 6 | The X-ray | langsmith | Shows what's inside: the prompt, the answer, the tokens. It lives in the cloud, so it's off until you switch it on. It's optional, the course works without it. | Lab 67 |
| 7 | The operations room | grafana | Prometheus reads the counters every 15 seconds, Grafana draws them. More than 12 stations per run, for two minutes? The bell rings. | Labs 68 and 69 |
| 8 | The flight recorder | history | Every saved step knows who was behind it and which trace belongs to it. One call tells the whole story, from the first request to the last word. | Lab 70 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<approval_id>`, fill it in yourself.

| Command | What it does |
|---|---|
| `uv run python scripts/create_user.py omar --full-name "Omar Siddiqui"` then `uv run python scripts/create_user.py layla --full-name "Layla Haddad" --role lead` | Two more people for your tower |
| `AMINA=$(uv run python scripts/get_token.py amina)` then `curl -X POST http://127.0.0.1:8000/v1/approvals/reports/C-1042 -H "Authorization: Bearer $AMINA"` | Ask for a report and keep its `approval_id`. In PowerShell: `$AMINA = uv run python …`, and `curl.exe` |
| `curl http://127.0.0.1:8000/v1/approvals -H "Authorization: Bearer $OMAR"` | What's waiting? Get `$OMAR` and `$LAYLA` the same way as `$AMINA` |
| `curl -X POST http://127.0.0.1:8000/v1/approvals/<approval_id>/decision -H "Authorization: Bearer $OMAR" -H "Content-Type: application/json" -d @requests/approve.json` | Clear it. The same way: `reject.json`, or `/feedback` with `feedback.json`. In PowerShell put quotes around `"@requests/…"` |
| `curl -X POST http://127.0.0.1:8000/v1/approvals/<approval_id>/override -H "Authorization: Bearer $LAYLA" -H "Content-Type: application/json" -d @requests/override_edit.json` | The desk lead's own report. For the plain one: `override_fallback.json` |
| `docker compose exec api ls data/outbox` | See what has really been sent |
| `uv run python scripts/approval_audit.py <approval_id> amina` | Replay the flight recorder |
| `curl http://127.0.0.1:8000/metrics` | The counters. In your browser: Jaeger on port `16686`, Prometheus on `9090`, Grafana on `3000` |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Human in the loop | A person looks and decides before the system goes on |
| Interrupt | A planned stop. The state is saved, and the run can carry on later |
| Side effect | Something you can't take back, like sending a report |
| Four-eyes rule | Two different people for one important decision |
| Override | A person's decision replaces the system's |
| Trace and span | The whole journey of one request, and one timed step of it |
| Metric | A number that's counted over time. A counter goes up, a histogram sorts by size |
| Scrape | Prometheus visits `/metrics` and writes the numbers down |
| Actor | The signed-in person behind a step |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `404` for a waiting report after a restart | The run was only kept in the API's memory | `docker compose exec api env \| grep SB_CHECKPOINT_STORE` should say `postgres` (Lab 61) |
| `relation "approvals" does not exist` | The register table isn't there yet | `uv run python scripts/seed_db.py` (Lab 63) |
| `Only a desk lead can override a report`, for Layla | She was saved as an analyst, the default | Run `create_user.py` for her again, with `--role lead` (Lab 65) |
| Jaeger doesn't know `sovereign-brain-api` | No spans have arrived yet | Send a request, wait ten seconds, then look into `docker compose logs otel-collector` (Lab 66) |
| Prometheus says the target is DOWN | It can't reach the API | In `prometheus.yml` the target is `api:8000`, not `localhost` (Lab 68) |
| Grafana doesn't take your new password | It keeps the first one it ever saw, in its volume | `docker compose exec grafana grafana cli admin reset-admin-password <your password>` (Lab 69) |

## 💼 Interview questions

1. **"How do you put a person into an agent workflow?"** "I stop the graph right before the step I can't take back, and save the state in a database. A person can decide an hour or a day later, and the run carries on from there. The server may even restart in between." (Lab 61)
2. **"Traces, metrics, audit record: what's the difference?"** "A trace shows me one request and where its time went. Metrics count all requests together. The audit record tells me who did what with one report. They're joined by the trace ID." (Labs 66, 68 and 70)
3. **"How would you notice an agent that runs in circles?"** "I measure how many steps a run takes on average. If that stays above a limit for some minutes, an alert goes out. And inside the graph there's a hard limit anyway." (Lab 69)

## 🛫 What you built, lab by lab

| Lab | What you added |
|---|---|
| 61 | A report waits for a person before it's sent |
| 62 | A walk-around right after the draft |
| 63 | Approve or reject, always with four eyes |
| 64 | Back to the model, with a note |
| 65 | The desk lead takes over |
| 66 | Radar: where did the time go? |
| 67 | X-ray: what did the model really read? |
| 68 | Counters for the whole day |
| 69 | The big wall, and a bell that rings |
| 70 | Milestone: a flight recorder for every report |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/api/v1/approvals.py` | the tower: all the endpoints and their gates |
| `src/sovereign_brain/graphs/report.py` | the report graph, now with deliver |
| `src/sovereign_brain/observability/` | tracing.py and metrics.py |
| `ops/` | the settings for the Collector, Prometheus and Grafana |
| `requests/` | approve, reject, feedback, override: ready to send |
| `scripts/approval_audit.py` | prints the flight recorder |

Fell behind, or something got tangled? No stress: [snapshot lab-70 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-70).

## 👉 Next: Module 8, Security and Compliance

Every report is cleared by a person now. But what if somebody hides an order inside a harmless question? In Module 8 the desk moves into a bank vault: guards at both doors, sealed decisions, and a ledger nobody can quietly change. Lab 71 posts the first guard. 🔐
