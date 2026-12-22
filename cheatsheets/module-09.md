# Module 9 Cheat Sheet: Kubernetes and Delivery

[![A bright shipping port. At the front, two ships in the water, a blue one labelled 0.1.0 and a green one labelled 0.2.0, with a lever on the quay between them and two golden cranes labelled api. On the left, a container with the label 0.1.0, a notice board next to a safe, and a small control room that says CI. In the middle, the harbour master with a berth plan, and a big radio with two lamps: live and ready. On the right, three numbered warehouses, a waiting line for crates, and the main gate localhost:8443 with a guard and an inspector.](maps/module-09.png)](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-09.html)

Your desk is safe, but so far it only lives in one place. In Module 9 it gets packed into a labelled container and moves to a port, where a harbour master looks after it day and night. By the end you ship a new version and nobody notices. 🚢 [Open the interactive page](https://baytalhikmah2026.github.io/agentic-langgraph-fastapi-labs/cheatsheets/module-09.html).

| Number | In the picture | In your project | What it does | Lab |
|---|---|---|---|---|
| 1 | The labelled container | image | Only what the desk really uses goes in: no tests, no secrets. The label says which version it is, and inside works a normal user without special powers. | Lab 81 |
| 2 | The harbour master | kubernetes | You don't say how, you hand in a plan: two copies of the API, one PostgreSQL. If one falls over, a new one comes. The plan still says two. | Lab 82 |
| 3 | The cranes | hpa | Every crane is one copy of the API. When they work hard, more of them come, from two up to five, and later they go again. | Lab 83 |
| 4 | The waiting line | keda | Long questions wait in a Redis list. KEDA calls one dock worker for every two jobs, at most four. Is the line empty? Then nobody has to be there. | Lab 83 |
| 5 | Notice board and safe | config | Everyday settings hang on the board, a ConfigMap. Passwords and keys lie in the safe, a Secret, and each copy finds them as small files. Everyone gets only the keys they need. | Lab 84 |
| 6 | Numbered warehouses | statefulset | `postgres-0` keeps its name and its disk, even with a new keeper at the door. And it may only stand on the bank's own ground. | Lab 85 |
| 7 | Two radio questions | probes | "Are you alive?" No answer means a restart. "Can you take a visitor now?" A no only means: not right now. | Lab 86 |
| 8 | The main gate | ingress | Everybody comes in here, and only over HTTPS, with a certificate from your own little office. The inspector beside it counts who gets in, and who doesn't. | Labs 87 and 90 |
| 9 | The control room | ci | On every push, GitHub runs the same list: lint, tests, build, and a real start in a small cluster. It never skips a point because it's Friday. | Lab 88 |
| 10 | Two berths, one switch | rollout | Blue works, green waits next to it, and only you can see it. When you're happy, you pull the lever, and everybody lands on green. Something's wrong after all? Blue stays a little longer, so you can switch back quickly. | Lab 89 |

## ⌨️ Commands you used

Always from `~/agentic-labs/sovereign-brain`. Where you see a gap, such as `<pod>`, fill it in yourself.

| Command | What it does |
|---|---|
| `kind create cluster --config k8s/kind-config.yaml` | Build the port. Stop Compose first, the two need the same memory |
| `docker build -t sovereign-brain-api:0.2.0 .` then `kind load docker-image sovereign-brain-api:0.2.0 --name sovereign` | Pack the image and put it on the quay |
| `uv run python scripts/k8s_secrets.py` | Fill the safe, straight into the cluster. Every run makes new keys and a new password |
| `kubectl delete job seed-db --ignore-not-found` then `kubectl apply -k k8s/overlays/local` | Hand in the plan |
| `kubectl get pods` then `kubectl describe pod <pod>` then `kubectl logs <pod> --tail 30` | Who's there, what's wrong, and what does it say? |
| `kubectl get hpa,scaledobject,statefulsets,pvc,ingress` | Cranes, workers, warehouses, disks and the gate at a glance |
| `kubectl argo rollouts get rollout api` then `kubectl argo rollouts promote api` | Look at both berths, then pull the lever. `undo api` pulls it back |
| `curl --cacert ops/certs/ca.crt https://localhost:8443/health` | Knock at the main gate. In PowerShell: `curl.exe` |
| `uv run python scripts/uptime_probe.py 240` | Send the inspector. First set `SB_API_URL` to `https://localhost:8443` and `SB_API_CA_FILE` to `ops/certs/ca.crt` |

## 🔑 Key words

| Word | Meaning |
|---|---|
| Cluster, node | The port, and one quay in it |
| Pod | The smallest thing Kubernetes runs: one or more containers together |
| Manifest | A YAML file that says what should exist |
| Service | A fixed name in front of pods that come and go |
| Kustomize overlay | Small local changes on top of the one standard plan |
| ConfigMap, Secret | Everyday settings, and the ones nobody else should read |
| StatefulSet | Pods with a number and a disk of their own |
| Probe | A question Kubernetes asks a container again and again |
| TLS termination | The gate takes care of the encryption |
| Blue/green | Two full versions side by side, and one switch |
| Disruption budget | How many pods must stay when you do maintenance |

## 🩺 Common errors and their fixes

| You see | Why | Fix |
|---|---|---|
| A pod stays `Pending` | Mostly there isn't enough memory for it | `kubectl describe pod <pod>` says why. Give Docker more memory, and stop Compose (Lab 82) |
| `ErrImagePull` or `ImagePullBackOff` | Your image isn't in the cluster, so it's looked for on the internet | `kind load docker-image` again, with the right version (Lab 82) |
| Pods hang in `ContainerCreating` | A Secret isn't there yet | `uv run python scripts/k8s_secrets.py`, then they start by themselves (Lab 84) |
| API pods stay at `0/1` | They're alive but not ready | Ask `/health/ready`: it names what's missing (Lab 86) |
| `Failed to connect to localhost port 8443` | Traefik isn't running, or the port isn't open | `kubectl get pods,svc -n traefik`, then `docker port sovereign-control-plane` (Lab 87) |
| `deployments.apps "api" not found` | The API is a Rollout now | Use `svc/api` in your command instead (Lab 89) |

## 💼 Interview questions

1. **"Liveness or readiness: what's the difference?"** "If liveness fails, the container is restarted. If readiness fails, it only gets no traffic for a while. So I never check the database in liveness: a restart wouldn't bring it back." (Lab 86)
2. **"Why not run a database as a normal Deployment?"** "Copies of an API are all the same, a database isn't. It needs a fixed name and its own disk that survives the pod. A StatefulSet gives me both." (Lab 85)
3. **"How do you release a new version without downtime?"** "I start it next to the old one, look at it on a preview address, and then switch all traffic at once. If something's wrong, I switch back. And I measure it: a small script knocks the whole time and counts the failures." (Labs 89 and 90)

## 🚢 What you built, lab by lab

| Lab | What you added |
|---|---|
| 81 | Packed, sealed, labelled |
| 82 | The harbour master gets a plan |
| 83 | More cranes, more hands, only when needed |
| 84 | Settings on the board, keys in the safe |
| 85 | Warehouses that keep their goods |
| 86 | Alive? Ready? |
| 87 | One gate, only with papers |
| 88 | A control room that never forgets |
| 89 | Two berths and a lever |
| 90 | Milestone: a release that nobody notices |

## 📁 Your project folder

| Folder | What is in it |
|---|---|
| `compose.prod.yaml` | the production layer on top of Compose |
| `k8s/base/` | the whole plan, one file per part |
| `k8s/overlays/local/` | your computer: which version runs |
| `src/sovereign_brain/workers/` | the queue, the dock worker, the heartbeat |
| `.github/workflows/ci.yml` | the control room's list |
| `scripts/uptime_probe.py` | the inspector at the gate |

Fell behind, or something got tangled? No stress: [snapshot lab-90 on GitHub](https://github.com/baytalhikmah2026/agentic-langgraph-fastapi-labs/tree/lab-90).

## 👉 Next: Module 10, Sovereign AI and Capstone

Your desk runs in a port now, and the port is still connected to the outside world. In Module 10 you cut that line: an embassy that works with its doors closed. 🏛️ Lab 91 is the first step.
