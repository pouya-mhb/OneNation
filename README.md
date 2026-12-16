# OneNation

**Can influence concentrate even when everyone has one vote?**

OneNation is a participatory governance project. The goal is to help a community
debate a proposal, test the assumptions behind it, vote on a fixed version, and
check what happened after the decision.

**Current status** — [Experiment 001](Experiments/001/power.py) runs locally
with synthetic agents. The community application and research workspace are
planned. No live elections or real voter data are involved.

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

The reference run used Python 3.12.16 and NumPy 2.3.5. From the repository
root, create a virtual environment and run the script.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==2.3.5
.\.venv\Scripts\python.exe Experiments/001/power.py
```

**Linux or macOS**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy==2.3.5
.venv/bin/python Experiments/001/power.py
```

The script runs its checks, prints a summary, and replaces
`Experiments/001/results.json` with the full run data. This generated file
stays local. Look for `summary.paired_pp` to compare matching seeds and
`runs` to inspect individual trials.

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
