# Module 8 Cheat Sheet: Security and Compliance

[![A bright vault hall. At the back, two doors with a guard each, one labelled question, one labelled tool_result, and between them a big round steel safe with a golden wheel. On the left, a clerk with numbered envelopes and an access list with three badges. On the right, Omar at a desk with a seal press, and a courier showing an ID card at a counter labelled market. At the front, a long ledger of five linked pages, a cabinet with the drawers PostgreSQL, Qdrant and Redis, and a hired burglar next to an inspection sheet.](maps/module-08.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-08.html)

A bank vault is safe because of many small things: guards who listen, badges, keys, seals, and a book written in ink. In Module 8 your desk gets all of them. And at the end you try to break in yourself. 🔐 [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-08.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | Two doors, two guards | injection | One guard reads every question, the other one opens every parcel a tool brings back. Text that tries to give the model new orders stays outside. The rules catch the common tricks, not all of them. | Lab 71 |
| 2 | The numbered envelopes | pii | Names, emails and account numbers go into a locked drawer. The model only reads `<PERSON_1>`. In your answer the real name is back. | Lab 72 |
| 3 | The badges | rbac | One list says what each role may do. The door asks for the badge, and just before a report goes out, the graph asks once more. | Lab 73 |
| 4 | The couriers' ID cards | mtls | The API and the market server show each other a certificate before a single word is said. No card from your own office, no prices. | Lab 74 |
| 5 | The safe | vault | The secrets live in HashiCorp Vault and no longer in `.env`. The API fetches them when it starts, and the logbook writes down who opened the safe. | Lab 75 |
| 6 | The wax seal | signing | Every decision gets an Ed25519 signature. Change one letter of it later, and the seal is broken. Anybody can check that with the public key. | Lab 76 |
| 7 | The book in ink | audit_chain | Every entry carries the fingerprint of the one before it. Change, remove or backdate one in the middle, and the chain doesn't fit any more. | Lab 77 |
| 8 | A client's drawers | erasure | One call empties three places: conversations, memories and cached answers. What the law says you must keep, you keep: decisions, seals, and the book. | Lab 78 |
| 9 | The hired burglar | redteam | 13 small attacks on your own desk, and a sheet that says `DEFENDED` or `OPEN` for each. Only ever on systems that are yours, or with written permission. | Labs 79 and 80 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<approval_id>`, fill it in yourself.

| Command | What it does |
|---|---|
| `TOKEN=$(uv run python scripts/get_token.py amina)` then `curl -X POST http://127.0.0.1:8000/v1/research -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" -d @requests/research_injection.json` | Ring at the front door with a trick. For the envelopes: `research_pii.json`. In PowerShell: `$TOKEN = uv run python …`, `curl.exe`, and quotes around `"@requests/…"` |
| `uv run python scripts/create_user.py yusuf --full-name "Yusuf Karim" --role auditor` | An auditor: reads everything, decides nothing |
| `uv run python scripts/make_certs.py` then `uv run python scripts/market_quote.py GLFP --no-cert` | Make the ID cards, then try the market without one: it should say `Refused` |
| `docker compose up -d vault` then `uv run python scripts/vault_setup.py` then `docker compose up -d` | Fill the safe, then start the rest. Needed again after every `docker compose down`: the dev safe forgets everything |
| `uv run python scripts/verify_approval.py <approval_id>` | Is the seal real? `VALID` or `NOT VALID` |
| `uv run python scripts/verify_audit.py` | Walk along the ledger: `INTACT` or `TAMPERED` |
| `curl -X POST http://127.0.0.1:8000/v1/privacy/erasure/C-1042 -H "Authorization: Bearer $LAYLA"` | Empty the client's drawers. Desk leads only, so get `$LAYLA` like `$TOKEN` |
| `uv run python scripts/redteam.py` then `uv run python scripts/security_report.py` | Send in the burglar, then write the signed report into `reports/` |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Prompt injection | Text that tries to give the model new orders |
| Quarantine | A suspicious tool result is swapped for a short note |
| PII | Personal data: a name, an email, an account number |
| RBAC | Your role decides what you may do, and one list holds all of it |
| mTLS | Both sides of a connection show a certificate, not only the server |
| AppRole | How a program signs in to Vault: a role ID and a secret ID |
| Signature | Made with the private key, checked by anybody with the public one |
| Hash | The fingerprint of a text. One letter changes, everything changes |
| Retention | How long you keep something before it has to go |
| Red team | People you ask to attack your own system |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| `400` for a normal question | One of the guard's rules is too wide for your words | The API log names the rule. Narrow that one, and add your question to the test (Lab 71) |
| `401 Your role has changed; please sign in again` | Your token still has the old role | Get a new one with `get_token.py` (Lab 73) |
| `sb-market` won't start, a file in `/certs` is missing | The certificates are never in Git, so each computer makes its own | `uv run python scripts/make_certs.py`, then `docker compose up -d` (Lab 74) |
| The API won't start after `docker compose down` | Vault runs in dev mode and keeps everything in memory | Start `vault`, run `vault_setup.py`, then start the rest and sign in again (Lab 75) |
| `FAILED signed with the desk's current key` | The key is a new one since then, maybe after a Vault restart | New decisions are fine again. A real bank keeps a list of its old public keys (Lab 76) |
| `429` in the red-team list | The five model calls for this minute are used up | Wait a minute and run it again. That lock held, too (Lab 79) |

## 💼 Interview questions

1. **"How do you protect an agent from prompt injection?"** "In layers. I check the question and also what the tools bring back, because an order can hide in both. And I plan for the one that gets through: the model can't approve anything, and a person with the right role has to." (Labs 71 and 73)
2. **"How do you know that nobody changed your audit log?"** "Each entry holds the hash of the entry before it, so a change in the middle breaks the chain. I also sign the last hash, because the chain alone can't show me that the last entry is gone." (Lab 77)
3. **"A client wants all their data deleted. What do you do?"** "I delete conversations, memories and cached answers, and I log how much, not what. I keep the decisions and the audit log, because the bank has to by law. I tell the client that openly." (Lab 78)

## 🔐 What you built, lab by lab

| Lab | What you added |
|---|---|
| 71 | A guard at each door |
| 72 | Names go into numbered envelopes |
| 73 | Badges, and one list for all of them |
| 74 | Two ID cards before a word is said |
| 75 | The secrets move into the safe |
| 76 | A seal on every decision |
| 77 | A book in ink, link by link |
| 78 | Forget the client, keep what the law asks for |
| 79 | Break into your own desk |
| 80 | Milestone: the bank-grade desk, with a signed report |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `src/sovereign_brain/security/` | the locks: injection.py, rbac.py, signing.py, audit_chain.py and more |
| `ops/certs/` | your ID cards, never in Git |
| `scripts/vault_setup.py` | fills the safe |
| `scripts/verify_approval.py` | checks a seal |
| `scripts/verify_audit.py` | checks the ledger |
| `reports/` | the signed security reports |

Fell behind, or something got tangled? No stress: [snapshot lab-80 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-80).

## 👉 Next: Module 9, Kubernetes and Delivery

Your desk is safe now, but it still lives on your computer. In Module 9 it gets packed into containers and goes out to sea. 🚢 Lab 81 starts with the box itself.
