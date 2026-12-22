# Module 10 Cheat Sheet: Sovereign AI and Capstone

[![An embassy courtyard. At the back, a house with the sign SOVEREIGN BRAIN and a supervisor behind a raised desk, with three specialists in front: extraction, sanitization and analysis. On the left, a storeroom called localhost:5001 next to an unplugged internet cable, a clerk with a binder at a counter called sb-router, and a table with a blue building plan and a small model house. On the right, two engines, ollama and NIM, two branch houses called North and South with a shared manual between them, and an inspection board with a wax seal. At the front, the reception desk /v1/brain with a card reader, and the approval desk with a stamp.](maps/module-10.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-10.html)

Some houses keep their doors closed and still have to work: an embassy, for example. In Module 10 your desk gets its own storeroom, its own engine and its own team. And on opening day, you follow one question from the front desk to the signed proof. 🏛️ [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-10.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The own storeroom | airgap | Every image the desk needs is copied into the bank's own registry, once. Then the cable comes out: the pods may talk to each other and ask for names, and that's all. | Lab 91 |
| 2 | A second engine | nim | NVIDIA NIM speaks the same language as the servers you know, so you change settings and no code. It needs a big NVIDIA GPU. Without one, Ollama simply stays your engine. | Lab 92 |
| 3 | A clerk for one counter | sb-router | A small model learns one job from 120 examples: portfolio question or general question? Then it takes an exam with questions it has never seen. | Lab 93 |
| 4 | Two branches, one manual | federated | North and South both improve the same manual at home. Only the manual travels, that means the model's numbers. The clients' questions stay in the branch. | Lab 94 |
| 5 | The inspection file | compliance | Five rules, and for each one what the desk really did, straight from its own records. If something isn't right, the page says `ATTENTION`. Then the seal goes on. | Lab 95 |
| 6 | The building plan | terraform | The whole environment as code. First you see what would change, then you say yes. And while one person builds, the plan is locked for everybody else. | Lab 96 |
| 7 | The official forms | schemas | One form for every hand-over. A missing box, an extra box, an agent nobody knows: refused on the spot. And an amount in the brief has to be in the facts. | Lab 97 |
| 8 | The team | brain | Collect the facts, clean them, write the brief. The supervisor passes the file on in exactly this order, always. The file lies in PostgreSQL, so a lost pod doesn't take it along. | Lab 98 |
| 9 | The key cards | scopes | Your role says who you are. The card says what it opens today: you can ask for less than your role allows, never for more. The desk reads the question too, before any agent does. | Lab 99 |
| 10 | The second signature | approval | The brief waits here until another person decides. Amina can't approve her own question, however good the answer is. The other person's yes or no is signed and goes into the audit log, and anyone who may read it can check it later. | Labs 98 and 100 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<run_id>`, fill it in yourself.

| Command | What it does |
|---|---|
| `docker build -t sovereign-brain-api:0.2.0 .` then `uv run python scripts/airgap_bundle.py` then `kubectl argo rollouts restart api` | New code: build it, bring it to the storeroom, start fresh pods |
| `kubectl exec deploy/ollama -- ollama pull qwen3:0.6b` | Try to get something from outside. An error is the good answer here |
| `uv run python scripts/make_router_dataset.py` then `uv run python scripts/eval_router.py qwen3:4b sb-router` | Print the binder. After the training on Colab: the exam |
| `docker compose -f edge/federated/compose.yaml up -d --build` | Open head office and both branches. `down` closes them again |
| `terraform -chdir=infra/terraform init` then `terraform -chdir=infra/terraform plan` then `terraform -chdir=infra/terraform apply` | Get the tools, look, build. First set `TF_VAR_postgres_password` |
| `uv run python scripts/export_brain_schemas.py` | You changed a form? Publish it again, or a test complains |
| `uv run python scripts/brain_live.py amina C-1042` | Ask the Brain and watch every step. For this and the next two, set `SB_API_URL` to `https://localhost:8443` and `SB_API_CA_FILE` to `ops/certs/ca.crt` |
| `uv run python scripts/verify_brain.py <run_id>` | Signature, draft, two people: is it all in order? |
| `uv run python scripts/compliance_report.py rania 30` | The signed report for the last 30 days, saved in `reports/` |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Air-gapped | No connection to the public internet |
| Registry | A server that keeps container images |
| NetworkPolicy | Who a pod may talk to |
| Fine-tuning, LoRA | Extra lessons for a model; LoRA trains only a small part |
| GGUF | A model in one file, the way Ollama likes it |
| Federated learning | The model travels, the data stays |
| FedAvg | The average of all branches; more examples count more |
| Four eyes | Whoever asked can't be the one who approves |
| Terraform state | What Terraform remembers of what it built |
| Schema | The agreed shape of a message |
| Scope | What this one sign-in may do |
| Sovereign AI | Your machines, your models, your rules |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `ErrImagePull` for `localhost:5001/…` | The node doesn't reach the storeroom | `docker network connect kind kind-registry`, then look for `hosts.toml` in the node (Lab 91) |
| Your new code isn't there | The pods still run the old image | Build, `airgap_bundle.py`, then `kubectl argo rollouts restart api` (Lab 95) |
| `sb-router` gets 0% | Its answers don't have the right shape | Ask it one question by hand. If it sounds garbled, run the notebook again (Lab 93) |
| `exceeded quota` in staging | The pods ask for more than the plan allows | `kubectl describe resourcequota desk-quota -n sovereign-brain-staging` (Lab 96) |
| `403` … `lacks the scope brain:run` | Your token is an old one or a narrow one | Sign in again, without `SB_TOKEN_SCOPE` (Lab 99) |
| The live channel closes with `1008` | No good token in the first message | Sign in again. `brain_live.py` sends the token first by itself (Lab 99) |

## 💼 Interview questions

1. **"How do you run an AI agent without any internet?"** "I copy every image and model inside first, with fixed versions. Then a network policy lets the pods talk only to each other and to DNS. And I try to get out myself, to see that it really fails." (Lab 91)
2. **"How do you keep an agent from inventing numbers?"** "I don't trust the prompt alone. The answer comes in a fixed form, and code compares every amount with the facts. If one isn't there, the model gets one more try, and a person sees what's still open." (Labs 97 and 98)
3. **"What's the difference between a role and a scope?"** "The role is who I am, the scope is what this one token may do. A token can have less than my role, never more. So if a small tool loses its token, the damage stays small." (Lab 99)

## 🏛️ What you built, lab by lab

| Lab | What you added |
|---|---|
| 91 | A storeroom of your own, and no cable |
| 92 | The same nozzle, a stronger engine |
| 93 | A small model learns one job |
| 94 | Two branches improve one manual |
| 95 | The inspection file writes itself |
| 96 | The building plan as code |
| 97 | The official forms |
| 98 | The team, live, and safe from a lost pod |
| 99 | Key cards and a budget |
| 100 | Milestone: the Sovereign Enterprise Brain |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/capstone/` | the Brain: forms and team |
| `src/sovereign_brain/compliance/` | the inspection file |
| `k8s/overlays/airgap/` | the sealed plan |
| `edge/finetune/` | the clerk's lessons |
| `edge/federated/` | head office and the branches |
| `infra/terraform/` | the building plan |
| `scripts/verify_brain.py` | checks one sealed decision |

Fell behind, or something got tangled? No stress: [snapshot lab-100 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-100).

## 🏁 Finish line

That was Lab 100. You started with an empty folder, and now a whole AI desk runs on your own machine, and it can prove what it did. Show it to somebody: start a run, let them sign, and check the seal together. 🏛️
