# Module 1 Cheat Sheet: Foundations & Sovereign Environment Setup

[![A small bank branch, cut open so you can look inside from the street. A caller stands on the pavement in front of the door, which has a green Open sign. Inside are a clerk at a counter, a table with two stops, a logbook on a stand and a key cabinet on the wall. On the right, behind glass, a robot expert sits in a sealed room with a safe. On the pavement stands a crate of supplies with a checklist.](maps/module-01.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-01.html)

Remember the new bank branch from Lab 1? 🏦 Before the first customer walks in, it needs keys, a strong room, a logbook and a front door. You built all of it, and hired an expert who never leaves the building. [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-01.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The Open sign | /health | Says that the API is alive, and Docker looks at it every 10 seconds. It does not say that the expert is at the desk: that is the smoke test's job. | Labs 3 and 5 |
| 2 | The clerk at the counter | ResearchRequest | Checks every box of the form before anyone works on it. A wrong form goes back with status 422 and a note for each wrong box. | Lab 4 |
| 3 | The table with two stops | hello graph | First `prepare_brief`, a fixed rule in plain Python. Then `answer`, which asks the model. The state travels along, and each stop fills in its own page. | Labs 8 and 9 |
| 4 | The in-house expert | Local model | Qwen 3 on Ollama, in its own sealed room (`sb-ollama`). One phone line leads there: `get_chat_model`. The safe is the `ollama-models` volume, so the models survive a restart. | Labs 5 to 7 |
| 5 | The logbook | Git tags | One bookmark per lab, such as `lab-10`. You can open the branch again exactly as it was on any of those days. | Lab 1 |
| 6 | The key cabinet | .env | Your own settings, and later your passwords. `.gitignore` keeps it out of the logbook, `.dockerignore` keeps it out of the image. | Labs 1, 3 and 5 |
| 7 | The checked delivery | uv.lock | Every library in its exact version, with a fingerprint. Your computer and the container unpack the same crate. | Labs 2 and 5 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<question>`, fill it in yourself.

| Command | What it does |
|---|---|
| `docker compose up -d --build` | First: opens the branch. API on port 8000 (try `/docs` in the browser), Ollama on 11434 |
| `docker compose ps` | Are both `(healthy)`? The API waits until Ollama is |
| `uv run python scripts/smoke_test.py` | One real request through everything: `3 of 3 checks passed` |
| `uv run python scripts/run_hello.py "<question>"` | Runs the graph alone and shows what each stop wrote |
| `docker compose exec ollama ollama pull qwen3:4b` | Downloads the chat model (about 2.5 GB, only once) |
| `uv run pytest` then `uv run ruff check` | 8 tests with a fake model, then the code style. No containers needed |
| `docker compose logs api` | What the API wrote down: the first place to look when something fails |
| `docker compose down` | Closes the branch. The models stay in their volume |
| `git add -A` then `git commit -m "..."` then `git tag lab-NN` | Saves a checkpoint you can always return to |
| `git reset --hard lab-NN` then `git clean -fd -e .env` then `uv sync` | The panic button: back to the end of Lab NN. Deletes all newer work except `.env`, so run line 2 only if line 1 worked |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Image / container / volume | The packed template / one running copy of it / storage that stays when the container goes |
| Lock file (`uv.lock`) | The exact list of every library, with version and hash. `pyproject.toml` is the short list you write yourself |
| Lifespan | Code that runs once when the API opens and once when it closes. Yours builds the graph (`main.py`) |
| Strict mode | Pydantic does not convert types for you: the text `"5"` stays text |
| State, node, edge | The shared notebook / a step that reads it and returns only what it changes / the arrow to the next step (`graphs/hello.py`) |
| Model factory | `get_chat_model` in `llm/factory.py`, the one place that picks the model. Change `SB_LLM_MODEL` in `.env`, not the code |
| OpenAI-compatible | A common format for calling models. vLLM and Ollama both speak it, so one client reaches either |
| Fake model | Stands in for the real one in tests, with a prepared answer (`GenericFakeChatModel`) |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `[FAIL] Connection: …` in the smoke test | The API or Ollama is not running. `/health` can still say `ok` when only Ollama is off | `docker compose up -d`, wait until both are `(healthy)`, run it again (Lab 10) |
| `Cannot connect to the Docker daemon` | Docker itself is not running | Open Docker Desktop and wait for "Engine running"; on Linux `sudo systemctl start docker` (Lab 5) |
| `port is already allocated` | Something else uses 8000 (an old `fastapi dev`) or 11434 (an Ollama app outside Docker) | Close that program, then start the stack again (Lab 5) |
| `[FAIL] Ollama models: missing …` | The model named in `SB_LLM_MODEL` was never downloaded | `docker compose exec ollama ollama pull` with that model's name (Lab 10) |
| The graph stops early, with no error | An edge is missing, and LangGraph does not complain about that | Compare your `add_edge` lines with Lab 8; `uv run pytest` catches it (Labs 8 and 9) |

## 💼 Interview questions

1. **"How do you test code that calls an LLM?"** "I pass the model in from outside. My tests run the real API and graph on a fake model, and one smoke test uses the real one." (Labs 9 and 10)
2. **"How would you make an LLM workflow predictable?"** "Plain code does what must be exact, like checking the request and writing the brief. The model only gets the last step, at temperature zero." (Lab 8)
3. **"How do you make Python builds reproducible?"** "I pin Python, commit a lock file with hashes, and build the image with uv sync --locked. If the two don't match, the build stops." (Labs 2 and 5)

## 🏦 What you built, lab by lab

| Lab | What you added |
|---|---|
| 1 | Git, Docker, uv, VS Code, the Ollama image, and rules that keep secrets out |
| 2 | Python 3.13, `pyproject.toml` and the lock file |
| 3 | The FastAPI app: settings, logging, `/health` |
| 4 | The strict request form and `POST /v1/research` |
| 5 | The Docker image and `compose.yaml`: API and Ollama together |
| 6 | LangChain, LangGraph and the model factory |
| 7 | Qwen 3 on your own machine, and vLLM as an option for GPU owners |
| 8 | The first graph: `prepare_brief`, then `answer` |
| 9 | The API runs the graph; first tests with a fake model |
| 10 | Milestone: cold start, smoke test, 8 tests, the README checklist |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/` | main.py, core (settings), api/v1, schemas, llm (factory), graphs |
| `scripts/` | smoke_test, run_hello, ask_model, check_frameworks |
| `requests/` | one good form and one bad one, to send by hand |
| `tests/` | api, graphs, unit |
| `compose.yaml, Dockerfile` | the two sealed rooms, and how the API's is built |

Fell behind, or something got tangled? No stress: [snapshot lab-10 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-10).

## 👉 Next: Module 2, The Asynchronous Backbone

One caller at a time is fine on opening day. Next you serve many at once, with a real client database, logins, live answers and a load test. Lab 11 starts with async. See you there 👋
