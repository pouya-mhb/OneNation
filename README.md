# OneNation

**Can influence concentrate even when everyone has one vote?**

OneNation is a participatory governance project. The goal is to help a community
debate a proposal, test the assumptions behind it, vote on a fixed version, and
check what happened after the decision.

**Current status** — The [E001 packages and audit](verification/e001/README.md)
reproduce the [historical experiment](Experiments/001/power.py) locally
with synthetic agents. No live elections or real voter data are involved. The
[Phase 0 development stack](#phase-0-development-stack) includes a bilingual
dashboard and a separate, synthetic integration example.

## Project introduction

Open `index.html` for English or `fa.html` for Persian. Both work offline.
The globe uses [Natural Earth](https://www.naturalearthdata.com/) coastline
data via [world-atlas](https://github.com/topojson/world-atlas). Font licenses
for Manrope and Vazirmatn are in `assets/`.

To publish the introduction, select **GitHub Actions** in **Settings → Pages**.
On the **Actions** tab, run **Publish OneNation introduction** on `main`.
The workflow uploads only the two pages and their listed assets. Check the
Pages audience before running it, especially for a private repository.

## Run Experiment 001

Install Git, uv 0.13.16, Python 3.10+ as launcher, Node 24.12+ or 26 and
pnpm 11.25.0. Use a Git checkout with the original tracked script. The main
lock resolves NumPy 2.5.5. The separate [reference lock](verification/e001/reference/uv.lock)
requires Python 3.12.16 and NumPy 2.3.5. Its environment lives under
`verification/e001/reference/.venv`. Keep the original program and any
local results.json untouched. The wrapper runs copies in temporary directories.

**PowerShell**

```powershell
$env:UV_PYTHON = "3.13.18"
python scripts/dev.py setup
Remove-Item Env:UV_PYTHON
python scripts/dev.py e001-reproduce --run-dir .local/e001/first
python scripts/dev.py e001-wheels --run-dir .local/e001/isolation
```

**Linux**

```bash
UV_PYTHON=3.13.18 python3 scripts/dev.py setup
python3 scripts/dev.py e001-reproduce --run-dir .local/e001/first
python3 scripts/dev.py e001-wheels --run-dir .local/e001/isolation
```

For a staged run use these commands from the root (use `python3` on Linux).
The stages default to the same ignored `.local/e001/manual` directory.
Use the same explicit `--run-dir .local/e001/NAME` across stages to start another attempt.

```powershell
python scripts/dev.py e001-reference
python scripts/dev.py e001-audit
python scripts/dev.py e001-run
python scripts/dev.py e001-analyze
python scripts/dev.py e001-verify
```

Each command has a Make target, for example `make e001-reproduce RUN_DIR=.local/e001/second`.
Without a directory, reproduce and wheels choose fresh IDs. Allow about
1–3 minutes and 32 MB per reproduction on a typical workstation, excluding
environment setup and the optional wheel isolation check. Once the environments
are provisioned, set `$env:UV_OFFLINE="1"` or prefix the Linux command with
`UV_OFFLINE=1`. Installation into fresh wheel environments also needs cached
distribution files. No running application or broker is needed for E001.

Exit 0 confirms the requested stage. Bad arguments return 2. Missing evidence,
dependency errors, stale inputs, invalid records and mismatches return nonzero.
Keep interrupted attempts for inspection and choose a new directory. No output
is overwritten. Only a final `manifest.json` with matching file hashes attests
computational agreement. Inspect `reference/`, `audit/audit.json`, `run/raw/`,
`analyze/projection.json`, `comparison.json` and `report.md` there. The latter
includes all paired differences. CI retains only compact.json for seven days.
The historical archive is a separate local release check, absent on clean CI.
See the [model, assumptions and limitations](verification/e001/README.md),
[frozen criteria](verification/e001/acceptance.json) and
[raw contract](verification/e001/raw-v1.schema.json).

### What the experiment measures

Each of 1,000 agents sees one other agent's position per round. Each ballot
has weight one. The model varies who gets seen and counts how often a
message changes a vote. It also recomputes the outcome without each author's
influence while keeping that author's own ballot.

Each scenario uses the same 30 seeds and 100 rounds per seed. The table shows
the mean share of all vote changes attributed to the ten most influential
authors in each run.

| Exposure rule | Top 1% share of vote changes |
| --- | ---: |
| Uniform random selection | 2.14% |
| More exposure for previously seen authors | 4.55% |
| Weaker preference for previously seen authors | 2.61% |
| One reader per author per round | 2.07% |
| No one follows a message | Undefined (zero changes) |

Prior exposure increased concentration in all 30 paired comparisons with
uniform selection. The average difference was **2.41 percentage points**.
The model assumes a 20% chance of adopting the displayed position in the
first four scenarios. These results describe that model. They do not establish
how real voters behave or how many decisions a group controls.

## How the product will work

| Area | Responsibility | Output |
| --- | --- | --- |
| **Social** | Manage membership, proposals, discussion, voting, appeals and follow-up | A versioned decision and an implementation record |
| **Simulation** | Run controlled scenarios with synthetic agents and reproducible seeds | Run data, including failures |
| **Research** | Specify hypotheses, compare scenarios and review limitations | A reviewed report tied to a proposal version |

```mermaid
flowchart LR
    S[Social] -->|Question and proposal version| R[Research]
    R -->|Approved synthetic parameters| M[Simulation]
    M -->|Results and run history| R
    R -->|Reviewed evidence| S
    S -->|Member vote| D[Decision and follow-up]
    D -->|Permitted aggregate outcomes| R
```

Members retain decision authority. A simulation cannot cast a ballot or
enact a policy. A report stays attached to the exact proposal it evaluated.
Private ballots and individual voting histories stay outside the research
and simulation workflows.

## Planned MVP architecture

Start with one modular backend, one web client and a separate simulation
worker. The backend owns the decision lifecycle. The worker accepts a
bounded experiment specification and returns results through the research
module. Long runs should never hold up a ballot submission.

| Layer | Planned technology |
| --- | --- |
| Persian-first, right-to-left web client | React, TypeScript, Vite |
| Domain modules and HTTP API | Python, Django, Django REST Framework |
| Durable records and transaction boundaries | PostgreSQL |
| Background jobs | Celery with Redis as the message broker |
| Numerical experiments | Python and NumPy, already used in Experiment 001 |
| Testing and local development | pytest, Playwright, Docker Compose |

## First milestone

An invitation-only group of 30–50 adults should be able to complete a
low-risk, reversible decision from start to finish.

- [ ] Submit a proposal, discuss alternatives and freeze a version for voting.
- [ ] Run Experiment 001 and publish a reviewed report with its assumptions.
- [ ] Verify eligibility, count one effective ballot per voter and handle appeals.
- [ ] Record who accepted the work, what was delivered and how it was reviewed.

Before any binding vote, the pilot needs an independent review of ballot
privacy, eligibility, counting, recovery and the appeals process. A world
map, token economy and autonomous language-model agents are outside this MVP.

## Phase 0 development stack

The local dashboard, health API, custom account migration, worker queues and
synthetic simulation-to-analysis path are implemented. The dashboard starts
in Persian and supports English, both text directions, persisted appearance
and a configurable refresh interval. Social is a planned section. The two
scientific sections show installed package versions and local commands.
This is development infrastructure. It is unsafe to use for a binding vote
or for collecting real personal data.

### Architecture and repository

| Location | Responsibility |
| --- | --- |
| [backend](backend/) | Django 5.2 LTS modular monolith, DRF, psycopg, Celery, versioned REST API, authentication and service boundaries |
| [frontend](frontend/) | React 19, strict TypeScript 6, Vite 8, Tailwind 4, Router, TanStack Query, Zustand, Axios, React Hook Form, Zod, i18next and Lucide. ECharts is reserved for research visualizations |
| [simulation](simulation/) | Installable `onenation_sim`, explicit seeds, policies and metrics with NumPy, SciPy and NetworkX available |
| [research](research/) | Installable `onenation_research`, standard-library summary and an optional scientific notebook environment |
| [Experiments/001](Experiments/001/) | Original standalone scientific reference, with its own reproduction instructions above |
| [infrastructure](infrastructure/) | Single migration owner and a future Nginx template |
| [scripts](scripts/) | Shared Windows, Linux and macOS commands |
| [compose.yaml](compose.yaml) | Seven local services, PostgreSQL 17, Redis 7.4 and named storage |
| [CI](.github/workflows/ci.yml) | Read-only checks on pull requests and pushes to main. No deployment |
| `index.html`, `fa.html`, `assets/` | Independent public introduction. The existing Pages workflow still packages only its allowlist |

### Docker quick start

Install Docker Desktop with Linux containers and Compose v2, plus Python
3.10+ for the small setup script. Run from the repository root.

```powershell
python scripts/init_env.py
docker compose config --quiet
docker compose up --build
```

In another terminal, check the services and exercise the simulation worker.

```powershell
docker compose ps
docker compose exec backend python manage.py smoke
docker compose logs -f worker simulation-worker beat
```

The backend runs outstanding migrations once at startup. Workers wait for
its readiness check. The standard worker consumes `default,research` and the
dedicated worker consumes `simulation`. Beat sends a heartbeat every 20 seconds.
The dashboard reports the default worker as unconfirmed until a heartbeat
arrives, and again if it expires after 65 seconds. Simulation execution is
verified separately by `smoke`. Vite and Django reload source changes.
Restart workers after editing task code. Rebuild after dependency changes.
Use `docker compose down` to stop without deleting named volumes.

### Environment and security

[.env.example](.env.example) lists the settings. The initializer creates an
ignored `.env` with independent random local secrets and preserves existing
files. Replace both `CHANGE_ME` entries if copying the template manually.
Keep the original database password when reusing the database volume.
Shell variables override local file defaults. Never share expanded Compose
configuration, which includes secrets.

| Local endpoint | Purpose |
| --- | --- |
| [Dashboard](http://localhost:5173/) | `/`, `/social`, `/simulation`, `/research`, `/settings` |
| [API index](http://localhost:8000/api/v1/) | Safe discovery links |
| [Health](http://localhost:8000/api/v1/health/) | Process liveness, independent of other services |
| [Readiness](http://localhost:8000/api/v1/ready/) | PostgreSQL query and Redis cache/broker pings. A required failure returns 503 |
| [System info](http://localhost:8000/api/v1/system/info/) | Public name, version and installed scientific packages |
| [Swagger UI](http://localhost:8000/api/docs/) and [OpenAPI](http://localhost:8000/api/schema/) | Locally served documentation and machine-readable schema |
| `127.0.0.1:55432`, `127.0.0.1:56379` | Development PostgreSQL and Redis. Container ports remain 5432 and 6379 |

Set `POSTGRES_PORT` and `REDIS_PORT` to free host ports if needed. Keep
`REDIS_URL`, `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` aligned with
the new Redis port, using databases 0, 1 and 2. Compose overrides internal
addresses with service names. Only `VITE_API_BASE_URL` is browser configuration.
It must point to a browser-accessible API, including `/api/v1/`. Review
CORS and CSRF origins when changing frontend addresses.

Use `config.settings.development` locally. The test module defaults to an
in-memory SQLite database and eager tasks. Set `TEST_POSTGRES=True` to
exercise PostgreSQL with a disposable test database and a role allowed to
create it. Only use development credentials. Production settings require
`APP_ENV=production`, an explicit host allowlist, strong secret, database
credentials, verified PostgreSQL TLS, encrypted Redis URLs and HTTPS origins.
ASGI and WSGI default to production. Supply settings through the process
environment. The development server, Compose and example Nginx file are
unsuitable for production. A future deployment must handle trusted TLS,
static files, private media access, key rotation and backups separately.

### Windows PowerShell and host development

For host tools use uv 0.13.16, Python 3.13 (managed by uv), Node 24 LTS
or Node 26 and pnpm 11.25.0. The Python and frontend locks are
[`uv.lock`](uv.lock) and [`pnpm-lock.yaml`](frontend/pnpm-lock.yaml).
Install missing tools as needed. The checkout-local uv installation below
is also recognized by the task runner.

```powershell
python -m pip install --target .tools uv==0.13.16
$env:Path = "$PWD\.tools\bin;$env:Path"
npm.cmd install --global pnpm@11.25.0
python scripts/dev.py setup
python scripts/dev.py local
```

`local` starts only PostgreSQL and Redis in Docker, migrates, then runs
Django, two single-process Celery workers, Beat and Vite in the foreground.
Open [the local dashboard](http://127.0.0.1:5173/). Press Ctrl+C to stop
host processes. Use `python scripts/dev.py down` when you also want to stop
the database and broker. This option avoids downloading application images.
Restart it after Python changes. Use full Compose for Linux worker pools
and enforcement of task time limits.

For separate terminals and Django hot reload, stop the combined runner
and start only the required services.

```powershell
docker compose up -d --wait postgres redis
python scripts/dev.py migrate
python scripts/dev.py backend
```

In a second terminal run `python scripts/dev.py frontend`. Do not bind the
same ports with both host servers and the full Compose stack. Use Compose
for workers on Windows. To develop the frontend against a containerized API,
start `docker compose up --build -d --wait backend worker simulation-worker beat`
and run only the frontend on the host. Create migrations with
`python scripts/dev.py makemigrations`, inspect the generated changes, then
run `python scripts/dev.py migrate`. The initial `accounts.User` migration is
already included. The Django superuser command grants technical access only.

### Run the independent packages

After setup, these commands use the synchronized virtual environment. The
simulation command prints a v1 aggregate result and verifies replay. Pipe
that JSON into the second package for descriptive analysis.

```powershell
uv run --no-sync python -m onenation_sim
uv run --no-sync python -m onenation_sim | uv run --no-sync python -m onenation_research
uv build --package onenation-sim --wheel
uv build --package onenation-research --wheel
```

Install either wheel in a separate environment to run it independently.
The optional lab is available via
`uv sync --locked --all-packages --extra lab` and
`uv run --no-sync jupyter lab research/notebooks`. It includes NumPy,
SciPy, Pandas, Polars, Statsmodels, scikit-learn and JupyterLab. These
optional analysis dependencies stay out of default worker installations.

The smoke scenario starts each agent active with probability 0.5. At each
step it independently switches activity with probability 0.1. The metric is
the fraction active after the step. The summary describes all steps using
population standard deviation (ddof 0). Empty series and non-finite values
are rejected. Steps are correlated, so their count is not an independent
sample size for inference. No individual choice or human data is used.
The synthetic unit of formal voting power is fixed at one and confers no
human rights. The smoke model has no voting procedure.

The application job reads `SIMULATION_DEFAULT_SEED`, `SIMULATION_DEFAULT_POPULATION`
and `SIMULATION_DEFAULT_STEPS`. The engine accepts a separate behavior seed
and uses two PCG64 streams. Limits are 10,000 agents, 1,000 steps and
1,000,000 agent-steps per job. A run ID hashes the configuration, model,
metric and reproduction metadata. Keep the lock and code revision with
results. The smoke scenario neither replaces nor reproduces Experiment 001.

### Tests and development commands

Every `make NAME` also works as `python scripts/dev.py NAME`. GNU Make is
optional. Run `setup` before local tests.

| Command names | What they do |
| --- | --- |
| `setup`, `build`, `up`, `down`, `restart`, `logs` | Install locked dependencies, build images, start with readiness checks, stop, restart or follow logs |
| `local` | Start the host stack with only the database and broker in Compose |
| `backend`, `frontend`, `migrate`, `makemigrations`, `superuser`, `shell` | Local development servers and Django management |
| `test` | Python tests with coverage and frontend component tests, excluding live infrastructure |
| `test-backend`, `test-simulation`, `test-research`, `test-frontend` | Run an individual suite |
| `test-infra`, `smoke` | Actual PostgreSQL/Redis and external Celery workers, or one structured example result |
| `e2e` | Playwright in Chromium with the live backend. Starts Vite when needed |
| `lint`, `format`, `typecheck` | Ruff, ESLint, Prettier, mypy with Django stubs and strict TypeScript |

```powershell
python scripts/dev.py test
python scripts/dev.py lint
python scripts/dev.py typecheck
pnpm --dir frontend build
uv run --locked --all-packages pre-commit install
# With the Compose stack running
python scripts/dev.py test-infra
pnpm --dir frontend exec playwright install chromium
python scripts/dev.py e2e
```

To use an installed Chrome instead of downloading Chromium, set
`$env:BROWSER_CHANNEL = "chrome"`. Unit tests mock Redis failure and browser
API states. The live test uses the real broker and two externally running
workers. CI runs Django tests against PostgreSQL, validates migrations,
schema and Compose, builds the frontend and runs browser checks.

### Governance and next steps

See [module boundaries and enforcement points](backend/README.md) for the
error contract, ownership of records, data flows and controls required
before a pilot. Phase 1 provides independently installable packages, an
external audit and paired-seed regression tests. Independent human review
and release acceptance are separate from computational agreement. Follow
with versioned proposals, separate review and appeal workflows, and a
non-binding end-to-end rehearsal before considering human participation.
