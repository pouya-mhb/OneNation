# OneNation | Project source of truth

**English edition 1.0 · Reviewed 2026-12-19 · Local project reference**

| Question | Answer at this review |
| --- | --- |
| What can a visitor do today? | Read the [English introduction](https://pouya-mhb.github.io/OneNation/), [Persian introduction](https://pouya-mhb.github.io/OneNation/fa.html) and [draft charter v3](https://pouya-mhb.github.io/OneNation/Charter/OneNation-Charter-3.0-fa.html). Public enrollment is closed. |
| What can a developer run? | A bilingual technical dashboard, Django system API, accounts, job queues and synthetic verification tools. |
| Where should work resume? | [Phase 2](#28-next-development-steps), a practice membership journey with synthetic accounts. The citizenship workflow is still unbuilt. |
| Which baseline was checked? | [main at 58329d8](https://github.com/pouya-mhb/OneNation/commit/58329d8ba53cfabd0ade478e2d7b3afff3835313). This local guide is outside that commit. [Verification record](#19-testing-and-validation). |

**Start here.** For a first run, follow [operations](#20-operations-and-recovery). For a feature, read [scope](#3-scope-and-boundaries), [the roadmap](#23-development-roadmap) and the phase brief before changing code. For a discrepancy, use [the decision rules](#26-development-governance). Paths in commands start at the repository root. Links resolve from this file in `Product/`.

## Contents

| Project and system | Data and operation | Delivery and continuity |
| --- | --- | --- |
| [1. Project Identity](#1-project-identity) | [11. Data Sources](#11-data-sources) | [21. Architecture Decisions](#21-architecture-decisions) |
| [2. Vision and Mission](#2-vision-and-mission) | [12. Data Pipeline](#12-data-pipeline) | [22. Development History](#22-development-history) |
| [3. Scope and Boundaries](#3-scope-and-boundaries) | [13. Data Quality and Provenance](#13-data-quality-and-provenance) | [23. Development Roadmap](#23-development-roadmap) |
| [4. Core Principles](#4-core-principles) | [14. Citizenship Lifecycle](#14-citizenship-lifecycle) | [24. Known Limitations and Technical Debt](#24-known-limitations-and-technical-debt) |
| [5. Current State](#5-current-state) | [15. API Reference](#15-api-reference) | [25. Open Decisions](#25-open-decisions) |
| [6. System Architecture](#6-system-architecture) | [16. Frontend and UX](#16-frontend-and-ux) | [26. Development Governance](#26-development-governance) |
| [7. Technology Stack](#7-technology-stack) | [17. Background Services](#17-background-services) | [27. AI Development Guidelines](#27-ai-development-guidelines) |
| [8. Repository Structure](#8-repository-structure) | [18. Security and Privacy](#18-security-and-privacy) | [28. Next Development Steps](#28-next-development-steps) |
| [9. Infrastructure](#9-infrastructure) | [19. Testing and Validation](#19-testing-and-validation) | [29. Document Maintenance](#29-document-maintenance) |
| [10. Database Architecture](#10-database-architecture) | [20. Operations and Recovery](#20-operations-and-recovery) |  |

## 1. Project Identity

OneNation is a proposal for a voluntary, borderless digital nation governed by its members. The [public repository](https://github.com/pouya-mhb/OneNation) holds the software, introductions and one public charter draft. It does not contain the complete planning workspace.

| Authority or artifact | Version and use |
| --- | --- |
| [Draft charter](../Charter/OneNation-Charter-3.0-fa.md) | 3.0, Persian, 50 articles. Current rights and governance design. Publication does not establish ratification. |
| [Product requirements](OneNation-PRD-2.0-fa.md) | PRD 2.0, Persian, 50 needs. Design baseline for product behavior. |
| [Delivery roadmap](OneNation-Roadmap-2.0-fa.md) and [Phase 2 brief](OneNation-Phase-2-Prompt-fa.md) | Roadmap 2.0 and 12 next-phase acceptance criteria. Both are local. |
| [Backend](../backend/pyproject.toml), [dashboard](../frontend/package.json), [simulation](../simulation/pyproject.toml), [research](../research/pyproject.toml) | Package versions 0.1.0. The application version can be overridden. HTTP API v1 and OpenAPI 3.0.3 have separate version meanings. |
| [Phase 1 specification](OneNation-Phase-1-Execution-Spec-en.md) and [E001 methodology](../verification/e001/README.md) | Historical scientific scope and model contract. Retain for reproducibility. |

This guide is the entry point for project decisions and actual development status. Detailed documents retain their original languages and independent version histories. A developer with only a public clone can run the baseline. Obtain the authorized local planning documents before implementing their detailed civic rules.

## 2. Vision and Mission

**Vision.** A person anywhere can join by choice, retain other identities and exercise the same civic rights as a founder. Belonging includes proposing rules, taking responsibility, challenging decisions, replacing officeholders and leaving.

**Mission.** Build a path from understanding rights to making and carrying out a shared decision. Show that newcomers can use that path without personal connections. A practical long-term test is whether citizens can change a rule, elect a successor and deliver a project without the founder intervening. Track refusals, barriers and unresolved appeals alongside successful outcomes.

## 3. Scope and Boundaries

| Boundary | In scope | Deferred or excluded |
| --- | --- | --- |
| Public site | Explain the idea and draft, link both languages | Account collection, sign-up, citizen dashboard, private planning material |
| Next delivery | Practice-only applications, review, correction, appeal, recovery and exit in the application | Real invitations, proof of real identity, binding rights or votes, money and full communities |
| Long-term civic product | Discussion, proposals, elections, accountable delivery and appeal | Claims of state nationality, territorial authority or automatic representation |
| Scientific work | Preserve existing reproducible code and regression tests | New experiments, obligatory research reviews, automated policy approval or predictions of human behavior |

A technical account is a login. Practice membership is a future scoped exercise. Real membership requires a separately authorized process. Keep the three states distinct in language, data and permissions.

## 4. Core Principles

- **Equal participation.** One person has one effective vote of equal weight within an eligible decision. Funding, employment, expertise, administrative access and founding status confer no extra vote. This is a design obligation. The current software has no ballot system.
- **Engineering.** Enforce transitions and authorization on the server. Use database constraints for concurrency-sensitive invariants. Test failed requests, retries, revocation and upgrades. Preserve the difference between a user, an eligibility decision and a private choice.
- **Evidence.** Label synthetic inputs, record assumptions and distinguish deterministic replay from independent review. An experiment cannot authorize a civic action. Missing or unverified evidence remains unknown.
- **Finance.** Charter article 35 calls for traceable sources, conditions, spending limits, beneficiaries and reconciliation. Separate requesting, payment and reconciliation duties. There is no treasury, payment integration or approved budget in this baseline.
- **Data.** Collect the minimum needed for an explicit purpose, define access and retention before collection, and preserve a route to challenge or correct a decision. A technical timestamp alone cannot demonstrate due process.

## 5. Current State

| Capability | Evidence at the baseline | What the evidence establishes |
| --- | --- | --- |
| Public publishing | [Pages run](https://github.com/pouya-mhb/OneNation/actions/runs/50388966296) and publication check | Both introductions, a rendered charter, its Markdown and seven assets were delivered. The site has no dependency on the app. |
| Application | [Routes](../frontend/src/app/App.tsx), [views](../backend/common/views.py) and [CI](https://github.com/pouya-mhb/OneNation/actions/runs/50388966344) | Local status dashboard, preferences, API discovery and health checks work. Social is a placeholder. |
| Storage | Read-only PostgreSQL catalog, migration graph and [account model](../backend/apps/accounts/models.py) | Nine tables, one custom user model and no dedicated membership, appeal, vote or payment tables. |
| Async processing | [Task code](../backend/apps/simulations/tasks.py), [integration test](../backend/tests/test_jobs.py) and CI | Default and simulation jobs have been exercised. No scheduled citizen-data ingestion exists. |
| Phase 1 | [Original local assessment](../.local/phase1/report-fa.md) and later hosted CI | Computational replay exists. The older report predates hosted evidence. Independent human sign-off remains unverified. |
| Phase 2 and later | Planning documents only | No public registration, practice enrollment, review UI, binding election or deployed civic backend is evidenced here. |

**Evidence labels used below.** Observed means directly checked during this review or identified by a dated run. Configured describes repository behavior. Planned describes a requirement or proposal awaiting implementation. Local service state is a snapshot, never a permanent uptime claim.

## 6. System Architecture

The application is a Django modular monolith with a separate React client and Celery processes. Static publication and computational verification have independent execution paths. The first diagram shows the development configuration.

```mermaid
flowchart TD
    Vite["Vite"] --> UI["React dashboard"]
    UI -->|HTTP GET| API["Django API"]
    API -->|SQL| PG[("PostgreSQL")]
    API -->|Probe| Cache[("Redis 0")]
    API -->|Ping| Broker[("Redis 1")]
    Beat["Beat"] --> Broker
    CLI["Smoke command"] --> Broker
    Broker --> Normal["Default worker"]
    Broker --> Sim["Simulation worker"]
    Normal -->|Heartbeat| Cache
    Sim --> Packages["Engine and analysis"]
    Packages --> Results[("Redis 2")]
    Results -->|Result| CLI
```

**Independent delivery paths.** Neither path requires a citizen account or a connection to the application database.

```mermaid
flowchart TD
    Source["Introductions, assets and charter"] --> Build["Pages builder"]
    Build --> Pages["GitHub Pages"]
    Pages --> Reader["Public reader"]
    Inputs["Historical program and fixed inputs"] --> Runner["E001 verification"]
    Runner --> Records["Local run records"]
    Runner --> Evidence["Compact CI evidence"]
```

Read [backend boundaries](../backend/README.md) before introducing modules. Django owns database transactions. A worker handles explicit tasks. The simulation and analysis packages exchange data without importing each other. The E001 verifier is an offline tool. Its model runs are separate from the worker smoke scenario.

## 7. Technology Stack

Versions below are a review snapshot. Resolve exact updates from [uv.lock](../uv.lock) and [pnpm-lock.yaml](../frontend/pnpm-lock.yaml), including platform markers and peer versions. Manifest ranges describe supported inputs.

| Area | Pinned, resolved or observed versions |
| --- | --- |
| Python | [Project target](../.python-version) 3.13, workspace range ≥3.13 and <3.15. Local virtual environment and CI setup use 3.13.18. uv 0.13.16 in Docker and CI. |
| HTTP and ORM | Django 5.2.20, Django REST Framework 3.18.3, psycopg 3.3.10, django-filter 26.2, django-environ 0.14.0, django-cors-headers 4.9.0 |
| Contract and jobs | drf-spectacular 0.30.0, sidecar 2026.10.1, Celery 5.7.0, Python Redis client 8.2.1 |
| Services | PostgreSQL 17.12 and Redis server 7.4.9 observed. Compose uses moving tags `17-alpine` and `7.4-alpine`. Local Docker Engine 28.5.1 and Compose 2.40.2 Desktop. |
| Web runtime | Node.js 24 in CI and Docker, local 26.4.0. Dashboard requires `^24.12.0` or `>=26.0.0`. pnpm 11.25.0, TypeScript 6.0.3, Vite 8.4.4. |
| Client | React and React DOM 19.3.1, React Router 8.5.4, TanStack Query 5.108.7, Axios 1.22.0, Zustand 5.1.0 |
| Forms and presentation | React Hook Form 7.93.0, Zod 4.6.7, Tailwind 4.3.5, i18next 27.2.13, react-i18next 18.0.3, Lucide React 1.92.0. ECharts 6.1.0 is reserved. |
| Scientific packages | NumPy 2.5.5, SciPy 1.18.1, NetworkX 3.7. Research has a standard-library core and optional `lab` dependencies. The [historical environment](../verification/e001/reference/pyproject.toml) has its own lock. |
| Checks | pytest 9.2.0, pytest-django 4.14.0, pytest-cov 7.1.0, Ruff 0.17.7, mypy 1.19.1, pre-commit 4.7.0, ESLint 10.17.0, Prettier 3.10.3, Vitest 5.1.2, Playwright 1.66.0 |

## 8. Repository Structure

| Path | Responsibility and entry points |
| --- | --- |
| [Root README](../README.md), [index](../index.html), [Persian page](../fa.html), [assets](../assets/) | Public orientation, local fonts, licenses, illustrations and CSS |
| [Charter](../Charter/OneNation-Charter-3.0-fa.md), [Product](./) | Public v3 Markdown exception and local planning documents respectively |
| [backend/config](../backend/config/), [common](../backend/common/), [apps](../backend/apps/) | Settings, routing, Celery, cross-cutting HTTP and probes, accounts and synthetic task adapter |
| [frontend/src](../frontend/src/) | App shell, hooks, pages, components, translations, styles, services and preferences |
| [simulation](../simulation/), [research](../research/) | Installable engine and analysis packages. Follow the [notebook policy](../research/notebooks/README.md). |
| [Experiments/001](../Experiments/001/), [verification](../verification/) | Historical program, reference environment, contract fixtures, audit, comparison and coverage checks |
| [scripts](../scripts/), [Makefile](../Makefile), [infrastructure](../infrastructure/) | Environment initialization, developer commands, Pages rendering, container startup and future proxy example |
| [Workflows](../.github/workflows/), [hooks](../.pre-commit-config.yaml) | Hosted CI, Pages release and optional local checks |
| `.local/`, `_site/`, `.venv/`, `frontend/node_modules/` | Local evidence, rendered site, Python environment and installed frontend dependencies. Regenerate as appropriate. |

## 9. Infrastructure

[Compose](../compose.yaml) defines project `onenation` with seven services on its default network. Host listeners bind to loopback. Listed host ports are defaults. Containers use service DNS and internal ports.

| Service | Host → internal | Startup, state and health |
| --- | --- | --- |
| `postgres` | 55432 → 5432 | `postgres-data` volume, pg_isready |
| `redis` | 56379 → 6379 | Append-only persistence in `redis-data`, PING |
| `backend` | 8000 → 8000 | Waits for both dependencies. [Startup](../infrastructure/docker/start.py) migrates once per start, then runs the Django development server. HTTP readiness probe. |
| `frontend` | 5173 → 5173 | Vite with polling and source mounts. Independent HTTP probe. The browser resolves the API base URL. |
| `worker` | internal | Waits for the backend. Default and research queues, concurrency 2. Celery ping. |
| `simulation-worker` | internal | Waits for the backend. Simulation queue, concurrency 1. Celery ping. |
| `beat` | internal | Waits for the backend. Schedule and PID in `beat-state`. PID check only. |

[Backend image](../backend/Dockerfile) and [frontend image](../frontend/Dockerfile) use non-root users. The standard development configuration uses source mounts. The [host runner](../scripts/dev.py) instead runs two solo workers, Vite, Django and Beat on the host with only storage in Docker. Choose one mode per checkout to avoid two schedulers and port collisions.

The [Nginx example](../infrastructure/nginx/onenation.conf) serves a prospective SPA and proxies API requests. No Compose service runs it. [Production settings](../backend/config/settings/production.py) are configuration checks. No application deployment, provisioned TLS endpoint or managed database is established by these files.

## 10. Database Architecture

**Observed in local PostgreSQL 17.12.** A read-only catalog query returned the following nine tables. It inspected column metadata, keys, constraints and migration counts. No account or session records were required.

```mermaid
erDiagram
    accounts_user ||--o{ accounts_user_groups : has
    auth_group ||--o{ accounts_user_groups : includes
    accounts_user ||--o{ accounts_user_user_permissions : receives
    auth_permission ||--o{ accounts_user_user_permissions : grants
    auth_group ||--o{ auth_group_permissions : receives
    auth_permission ||--o{ auth_group_permissions : grants
    django_content_type ||--o{ auth_permission : scopes
    accounts_user {
        uuid id PK
        varchar username UK
        varchar preferred_language
        varchar timezone
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }
    django_session {
        varchar session_key PK
        timestamp expire_date
    }
    django_migrations {
        varchar app
        varchar name
    }
```

The diagram selects fields and shows all foreign-key relationships. Session data has no physical foreign key to a user. The migration ledger is independent.

| Invariant | Enforcement and consequence |
| --- | --- |
| Account | [User](../backend/apps/accounts/models.py) combines Django AbstractUser with [UUID and timestamp mixins](../backend/common/models.py). UUID primary key, unique username up to 150 characters. Email has no uniqueness constraint. Login state, staff and superuser flags remain technical. |
| Locale | Required language up to two characters, database check `accounts_supported_language` allows `fa` and `en`. Default `fa`. Time zone up to 64 characters, default UTC, validated by Python ZoneInfo on model validation. No database zone check. |
| Authorization | Each join table has two foreign keys and a unique pair. Group name is unique. Content type is unique by app label and model. Permission is unique by content type and codename. These grants do not issue civic rights. |
| Migrations | 16 applied, zero pending. Accounts 1 ([0001_initial](../backend/apps/accounts/migrations/0001_initial.py)), auth 12, contenttypes 2, sessions 1. No simulation or citizenship migrations. |

For changes, write a forward migration and document reversal or recovery. Test a new PostgreSQL database and the upgrade from the previous schema. Prove concurrency claims with simultaneous requests in PostgreSQL. SQLite unit tests cannot establish those claims. Never edit an applied migration to conceal drift.

## 11. Data Sources

| Status | Source and consumer | Handling |
| --- | --- | --- |
| Active | Repository introductions, charter Markdown, local font files and geographic illustration → Pages | The [README](../README.md) records Natural Earth via world-atlas. Assets are bundled. No live map or external geography feed. |
| Active in development | Django process and package metadata, SQL probe, Redis PINGs and heartbeat existence → dashboard | Point-in-time observations only. Missing worker evidence is unknown. |
| Active in development | Browser language, theme and refresh preferences → UI | Local browser storage, separate from Django profile fields. |
| Tested, synthetic | Bounded smoke parameters and E001 seeds 100–129 across five arms | Separate contracts. No human profiles, private ballots or estimates of real citizens. |
| Planned | Synthetic practice identities, application revisions, review decisions and appeals | Phase 2 scope only. No live enrollment source, collection form or approved identity provider. |
| Out of scope pending authorization | Real applicants, identity evidence, personal communications, financial records and votes | Do not import. Any human pilot requires separate review and explicit authorization. |

No third-party citizen-data connector, automated scraping job or blocked external feed was found in the baseline. Do not invent a dependency to populate an empty category.

## 12. Data Pipeline

**Current request path.** [The status hook](../frontend/src/hooks/useStatus.ts) launches three independent requests. The following trace expands the one that touches infrastructure. The browser does not receive database rows or connection settings.

```mermaid
sequenceDiagram
    participant UI as Dashboard
    participant API as Django
    participant DB as PostgreSQL
    participant Cache as Redis DB 0
    participant Broker as Redis DB 1
    UI->>API: GET /api/v1/ready/
    API->>DB: SELECT 1
    DB-->>API: Success or failure
    API->>Cache: PING and heartbeat existence
    Cache-->>API: Reachability and presence
    API->>Broker: PING if cache checks succeeded
    Broker-->>API: Success or failure
    alt Database and Redis checks pass
        API-->>UI: 200 with checks
    else Required dependency unavailable
        API-->>UI: 503 with error.details
    end
    UI->>UI: Validate fields and render current state
```

**Synthetic smoke path.** [Management command](../backend/apps/simulations/management/commands/smoke.py) → [service](../backend/apps/simulations/services.py) → [validated configuration](../simulation/src/onenation_sim/configuration.py) → simulation queue → engine → [analysis](../research/src/onenation_research/analysis.py) → JSON completion payload in Redis DB 2 → caller. The defaults are seed 42, population 100 and 12 steps. Population is limited to 10,000, steps to 1,000 and their product to one million. No application row is written.

**E001 verification path.** The [CLI](../verification/e001/cli.py) runs disposable reference copies, independent package implementations, a scalar audit and comparison checks. Keep raw records in local run directories. CI publishes only compact numerical evidence for this verification. This path is independent of the dashboard and citizen journey.

**Publication path.** The [builder](../scripts/build_pages.py) escapes the charter text, validates edition, sequential headings, ten chapters and 50 articles, and writes the reader plus source and listed assets to `_site/`. Use a clean staging directory when packaging. The builder does not prune stale files.

## 13. Data Quality and Provenance

| Evidence | Validation and correction |
| --- | --- |
| Live service status | [Dependency checks](../backend/common/checks.py) plus [client schemas](../frontend/src/services/api.ts) distinguish process health, readiness and missing worker evidence. Refresh stale data. Do not treat the dashboard as historical monitoring. |
| Public document | Change the source Markdown. Rebuild, compare every paragraph and verify language links. A chapter or article count change requires an explicit builder review. Never patch the generated reader as the source. |
| E001 | [Raw schema](../verification/e001/raw-v1.schema.json), [acceptance profile](../verification/e001/acceptance.json) and [audit notes](../verification/e001/README.md) define validation. Check types, dimensions, totals, IDs and SHA-256 digests. Record version, seed, inputs, command and platform. Preserve failures and rerun into a separate directory. Shared random-generator assumptions limit independence. |
| Future applications | Retain only purpose-limited evidence of who was authorized to act, which revision was considered, when, why and how it can be challenged. Specify access, correction and retention before enabling storage. No such decision history exists yet. |

A correction should identify the superseded claim, source revision, reason, date and verification result. Keep sensitive supporting evidence out of this guide. A summarized pass requires an accessible source or reproducible command.

## 14. Citizenship Lifecycle

**Proposed Phase 2 flow.** This is a requirements map for implementation. State names are illustrative. No model, endpoint or transition below is deployed.

```mermaid
flowchart TD
    Guest["Read practice rights"] --> Draft["Draft and acknowledge charter version"]
    Draft --> Submit["Submit one revision"]
    Submit --> Review["Authorized review"]
    Review -->|Correction requested| Draft
    Review -->|Accept| Grant["One scoped practice membership"]
    Review -->|Reasons required| Reject["Reasoned refusal"]
    Reject -->|Correct| Draft
    Reject --> Appeal["Appeal with receipt"]
    Alternative["Independent access after account lockout"] --> Appeal
    Appeal --> NewReview["Different eligible reviewer"]
    NewReview -->|Uphold| Outcome["Reasoned outcome"]
    NewReview -->|Overturn| Grant
    Draft --> Withdraw["Withdraw"]
    Submit --> Withdraw
    Grant --> Exit["Exit and review retained data"]
    Exit -->|Return without duplicate rights| Draft
```

Before implementing, define the permitted transitions, timing, reviewer scope, conflict checks, correction history and withdrawal rules in a role-by-state matrix. Check identity scope and revision on the server inside the write transaction. Protect duplicate submissions with a database invariant. Reconcile retries after lost responses. A synthetic identity cannot prove global human uniqueness.

## 15. API Reference

[URL map](../backend/config/urls.py) · [Handlers](../backend/common/views.py) · [Request and error middleware](../backend/common/http.py) · [Generated schema](http://localhost:8000/api/schema/) · [Interactive docs](http://localhost:8000/api/docs/)

The development API listens on loopback port 8000. All six GET routes below were accessible anonymously in the in-process review. The four system views explicitly disable authentication and allow any caller. The URL map exposes no application write routes, account enrollment endpoints or login screens.

| GET path | Success contract | Failure or interpretation |
| --- | --- | --- |
| `/api/v1/` | 200, `version` = `v1` and `links` for health, ready, info, docs and schema | API discovery. The application version is a separate field on system info. |
| `/api/v1/health/` | 200, `{"status":"ok"}` | Process liveness only |
| `/api/v1/ready/` | 200, `status` = `ready` plus `checks.database`, `checks.redis` and `checks.worker` | 503 `NOT_READY` with checks in `error.details` if SQL or Redis probes fail. Worker is nullable. No result-backend or simulation-queue probe. |
| `/api/v1/system/info/` | 200, `name`, `version` and `modules` with simulation and research package versions | Installed versions say nothing about queue progress |
| `/api/schema/` | 200, negotiated OpenAPI 3.0.3 description | Generated with drf-spectacular |
| `/api/docs/` | 200, HTML Swagger UI | Uses sidecar resources and the schema endpoint |

A request can carry a UUID in `X-Request-ID`. Missing or invalid values are replaced. The response echoes the resulting ID. With debug disabled, the application error envelope contains `error.code`, `error.message`, `error.details` and `error.request_id`. Unmatched paths use `NOT_FOUND`. The DRF default for future views is session authentication with authenticated access and page-number pagination of 25 where applied. Recheck permissions and generated schema for each new view.

## 16. Frontend and UX

| Route or component | Behavior today |
| --- | --- |
| `/` | [Overview](../frontend/src/pages/Overview.tsx) shows service status, last check, retry and module links. Unknown routes redirect here. |
| `/social`, `/simulation`, `/research` | [Module pages](../frontend/src/pages/ProductPage.tsx) describe planned social work and scientific packages. A package version does not imply an operational workflow. |
| `/settings` | [Settings](../frontend/src/pages/Settings.tsx) validates integer refresh periods from 10 to 300 seconds. Default 30. Theme and interval persist under `onenation-display`. |
| Application shell | [i18n](../frontend/src/app/i18n.ts) uses Persian RTL by default and English LTR. Language persists under `onenation-language`. The [router](../frontend/src/app/App.tsx) includes a skip link and lazy settings. |

[Vite](../frontend/vite.config.ts) loads the API base from the environment and serves shared assets. Axios has an 8.5-second timeout. TanStack Query disables automatic retry in the status hook, polls on the configured interval and supports manual refresh. Zod checks responses. Browser preferences do not sync to accounts.

Phase 2 should add a stable practice entry, retain existing dashboard routes and preserve drafts across language switches. Check 360-pixel and desktop layouts, keyboard operation, local and UTC times, labels, offline recovery, empty states and honest practice notices. Keep scientific tools out of the membership journey.

## 17. Background Services

[Queue configuration](../backend/config/settings/base.py) · [Celery app](../backend/config/celery.py) · [Tasks](../backend/apps/simulations/tasks.py)

| Task or route | Queue and trigger | Effect |
| --- | --- | --- |
| `system.health` | `default`, Beat every 20 seconds, message expires after 20 seconds | Writes a heartbeat with a 65-second TTL to Redis DB 0. Up to two retries with backoff for transient Redis failures. Result ignored. |
| `system.add` | `default`, explicit test invocation | Adds two integers, no task retry |
| `simulation.smoke` | `simulation`, explicit management or service invocation | Returns `SimulationCompleted` with simulation and analysis. No task retry. |
| `research.*` | `research`, configured routing only | No dedicated periodic ingestion or registered research job in this baseline |

Redis DB 1 is the broker. DB 2 stores task results with a one-hour expiry. The workers accept JSON. Soft and hard task limits are 50 and 60 seconds. Prefetch multiplier is one. Automatic creation of unknown queues is disabled. Publish retries are separate from task retries. Use `transaction.on_commit` for work that depends on a committed row. The smoke call has no such input. Avoid multiple Beat instances.

## 18. Security and Privacy

- **Configuration.** [Environment initialization](../scripts/init_env.py) creates a per-checkout file only when missing. Use [the template](../.env.example) for names. Never copy live environment values, database URLs, keys, cookies, raw traces, personal information or private rows into the guide, fixtures, logs or CI artifacts. Treat frontend build variables as public.
- **Access.** [Base settings](../backend/config/settings/base.py) include session, CSRF, CORS and clickjacking middleware. The public exceptions are intentional. Check object ownership, assignment, conflicts, expiry and recovery independently on future writes. Never infer civic standing from a staff role.
- **Environment separation.** [Testing](../backend/config/settings/testing.py) uses a fast test-only password hasher, SQLite by default and eager tasks unless infrastructure mode is enabled. [Development](../backend/config/settings/development.py) and Compose are for local use. Production settings require explicit hosts and secrets, HTTPS origins, secure cookies, Redis TLS and verified database TLS. Their presence does not establish a production security review.
- **Observation.** [Structured logging](../backend/common/logging.py) includes timestamp, logger, level, message, request ID and exception class where available. Application messages can still leak data. Inspect redacted samples and deny sensitive fields at the source. Review public docs and system metadata exposure before deploying an application.
- **Release boundary.** Only the draft charter v3 Markdown is tracked among the private planning and charter files. Keep this guide local. Git ignore patterns do not protect files that were already tracked or deliberately force-added.

## 19. Testing and Validation

**Evidence register for 2026-12-19, baseline `58329d8`.** The current review exercised selected checks locally and inspected hosted results for that commit. It did not repeat the entire hosted pipeline or collect any citizen data.

| Check | Result | Scope and evidence |
| --- | --- | --- |
| Local Python | **Pass** | `pytest -q -m "not infrastructure"` using the workspace environment returned 83 passed and one infrastructure test deselected. Default test settings use SQLite and eager jobs. |
| Frontend | **Passed on retry, intermittent failure** | Vitest first returned 5/6. [Dashboard navigation](../frontend/tests/dashboard.test.tsx) could not find a level-one heading. Two unchanged reruns passed 6/6. `tsc --noEmit` passed. Cause unresolved. |
| Local services | **Pass** | Compose configuration validation passed. Only PostgreSQL and Redis were temporarily started. Both reported healthy and were returned to their original stopped state. No migration was applied. |
| Database and API | **Pass with local service access** | An initial restricted probe timed out and returned readiness 503. With loopback access, six anonymous Django test-client GETs returned 200 and a request-ID header. Readiness returned database true, Redis true, worker null. System check, migration dry run, migration plan and OpenAPI validation were clean. |
| Hosted pipeline | **Pass** | [CI run 50388966344](https://github.com/pouya-mhb/OneNation/actions/runs/50388966344) included locked setup, E001 reproduction and isolated wheels, package coverage, lint and types, PostgreSQL, frontend build, live queues and Playwright. [Browser test](../frontend/e2e/dashboard.spec.ts) covers widths 360 and 1366. |
| Public site | **Pass at publication** | [Pages run 50388966296](https://github.com/pouya-mhb/OneNation/actions/runs/50388966296) succeeded. Publication checks compared both introductions, charter HTML and Markdown with staged output and followed charter links at five widths. |
| Human pilot and recovery | **Unverified** | No human pilot, independent civic audit or restore drill was conducted in this review. |

**Phase 1 reconciliation.** The [17 December report](../.local/phase1/report-fa.md) recorded 16 of 18 accepted, with SW-03 and SW-07 blocked on hosted evidence. The later push run passed the clean runner reproduction and upload steps. GitHub listed `e001-verification` at review. [CI](../.github/workflows/ci.yml) retains `compact.json` for seven days. A configured pull-request trigger does not establish a particular PR run. Keep the historical report unchanged. Reconcile platform records, hashes and artifact contents against the [original criteria](OneNation-Phase-1-Execution-Spec-en.md) before revising the formal tally. Independent human review is separate.

**Repeatable checks.** Use the [developer commands](../scripts/dev.py) from a configured checkout. Keep integration tests isolated from real data. Ensure the ignored `.local/` directory exists for the schema output. Inspect each exit code. The local test wrapper does not replace CI's explicit scientific coverage and wheel checks.

```sh
python scripts/dev.py lint
python scripts/dev.py typecheck
python scripts/dev.py test
pnpm --dir frontend build
uv run --locked --all-packages python backend/manage.py check
uv run --locked --all-packages python backend/manage.py makemigrations --check --dry-run
uv run --locked --all-packages python backend/manage.py spectacular --validate --fail-on-warn --file .local/openapi-review.yml
```

Write generated schemas to a disposable local destination and keep them out of commits unless deliberately versioned. With an isolated PostgreSQL test database, set `TEST_POSTGRES=True` for the backend suite. With the API, broker and both workers running, use `python scripts/dev.py test-infra`. For browser tests install the matching Playwright Chromium, ensure port 5173 is free or intentionally serving this checkout, then run `python scripts/dev.py e2e`. The Playwright configuration can launch Vite itself. See [CI commands](../.github/workflows/ci.yml) for exact environment setup.

## 20. Operations and Recovery

**First run.** Use a development checkout, Docker with Linux containers, Compose v2 and Python for the helper scripts. Review migration changes before startup against any existing volume. Use a fresh project or a protected backup if the data matters. The following path builds and starts the full development stack.

```sh
python scripts/init_env.py
docker compose config --quiet
docker compose up --build -d --wait
docker compose ps
docker compose exec backend python manage.py showmigrations --plan
```

Open the [dashboard](http://localhost:5173/), [health](http://localhost:8000/api/v1/health/), [readiness](http://localhost:8000/api/v1/ready/) and [API documentation](http://localhost:8000/api/docs/). Allow at least one Beat interval for the heartbeat. Inspect worker health separately. The optional `docker compose exec backend python manage.py smoke` exercises the synthetic queue.

**Host development.** Install compatible Python, uv, Node and pnpm from [the stack](#7-technology-stack). Run `python scripts/dev.py setup` for locked dependencies and `python scripts/dev.py local` for the two-container development mode. Ctrl+C stops host children. Stop their storage containers separately. Host mode runs migrations during startup.

**Static preview.** Run `python scripts/build_pages.py` and open `_site/index.html`. Check Persian, English, the charter download, all chapters and back links. Do not copy the repository root into the Pages artifact.

**Stop and diagnose.** Use `docker compose stop` to retain containers or `docker compose down` to remove the development containers and network while preserving named volumes. Avoid volume deletion. For host mode, stop only `postgres redis` after the host runner exits. Inspect `docker compose ps -a` and bounded service logs locally. Never paste unredacted logs into shared reports.

| Symptom | First diagnostic | Recovery check |
| --- | --- | --- |
| Health succeeds, readiness fails | Inspect `error.details`. Check PostgreSQL and Redis health, the broker and network access from Django. | Both dependency booleans return true. |
| Worker remains unknown | Check Beat and default worker, then broker connectivity and heartbeat expiry. | Fresh heartbeat and live queue test. Verify simulation separately. |
| Browser shows unavailable services | Check API base, trailing path, frontend origin, CORS and port conflicts. | Verify all three status requests in the browser. |
| Public page seems stale | Check the pushed SHA, workflow path filter, Pages job and deployed URLs. | Compare live source and staged content. CI alone does not publish. |

**Recovery plan, untested here.** No automated backup policy, tested recovery time or accepted data-loss window is recorded. Before a risky change, record the commit, migration plan and service versions. Quiesce writes and scheduled jobs. With an authorized operator, use a matching PostgreSQL `pg_dump` custom-format archive in protected storage outside Git. Keep the configuration and access material separately secured. Verify that `pg_restore --list` can read the archive.

Restore into a **new isolated database** using `pg_restore --exit-on-error` with an explicitly verified target. Use an isolated Redis instance and keep workers paused. Compare table constraints, migrations and expected aggregates without exposing records. Run readiness, permissions and smoke tests before any approved switch. Reconcile queued work before restarting Beat. Redis persistence and named volumes alone do not prove recoverability. If validation fails, keep the original database untouched and retain the prior application version. Record the drill result and gaps.

## 21. Architecture Decisions

These decisions summarize current implementation choices and their consequences. The rationale explains the trade-offs visible today. It does not imply a historical approval record for every choice.

| Decision | Reason and consequence | Revisit when |
| --- | --- | --- |
| Static introductions separate from the application | Public reading needs no account or backend. Maintain the two language pages and their links independently. | A public interactive service receives separate approval. |
| Markdown charter with generated reader | One editable source reduces drift. The builder intentionally recognizes the v3 structure only. | Charter structure or an authorized public version changes. |
| Modular Django backend with PostgreSQL | Domain checks and relational invariants can share transactions. Module boundaries still require deliberate ownership. | Evidence shows a need for isolated scaling or a stricter trust boundary. |
| Session-based DRF defaults and explicit public system views | Public health checks remain simple. New writes need CSRF, per-object checks and explicit tests. | A new client or authentication model is proposed. |
| Redis databases and separate worker queues | Scheduling and slow synthetic jobs are separated from HTTP. Logical databases share one server failure domain. | Workloads or confidentiality require physical isolation. |
| Independent scientific packages and offline verification | Reproduction remains possible without giving a model authority over membership or decisions. | A concrete research question justifies the cost and has a simpler alternative assessed. |
| Begin civic delivery with practice accounts | Exercise review and remedies without collecting real identity evidence. | Independent review and authorization permit a limited human pilot. |

## 22. Development History

| Date | Milestone | Effect on today's work |
| --- | --- | --- |
| 2025-11-09 | [ce4a9fc](https://github.com/pouya-mhb/OneNation/commit/ce4a9fc) | Initial repository commit |
| 2026-12-16 | [a3f9ee3](https://github.com/pouya-mhb/OneNation/commit/a3f9ee3), [cbfe32b](https://github.com/pouya-mhb/OneNation/commit/cbfe32b) | Project initialization and introductions |
| 2026-12-17 | [f48eacd](https://github.com/pouya-mhb/OneNation/commit/f48eacd), [58bff96](https://github.com/pouya-mhb/OneNation/commit/58bff96) | Phase 0 foundation and setup-uv correction |
| 2026-12-17 | [507ab53](https://github.com/pouya-mhb/OneNation/commit/507ab53) | Phase 1 independent E001 packages and verification |
| 2026-12-17 | Charter 3, PRD 2, roadmap 2 and [9446d45](https://github.com/pouya-mhb/OneNation/commit/9446d45) | Product priorities returned to membership and shared government. The introduction push did not trigger the then-manual Pages workflow. The local PRD and roadmap were kept outside Git. |
| 2026-12-19 | [58329d8](https://github.com/pouya-mhb/OneNation/commit/58329d8) | Published the draft charter and both introductions. Enabled path-filtered automatic publication and retained manual dispatch. |
| 2026-12-19 | Local reference expanded in English | Technical status, decision history, development gates and continuity instructions consolidated. Markdown remains the documentation default. |

## 23. Development Roadmap

This is the delivery sequence from the [full roadmap](OneNation-Roadmap-2.0-fa.md). The PRD numbers below refer to [product needs](OneNation-PRD-2.0-fa.md), not charter articles. Later phases depend on the preceding civic phase. Phase 2 starts from Phase 0 and the design documents. Scientific sign-off does not gate membership practice.

| Phase and status | Engineering deliverable | Evidence required to move on |
| --- | --- | --- |
| 0 · Foundation · implemented | Bilingual dashboard, account migration, API health, workers, local setup and CI | Retain working stack, migrations, status tests and real queue checks as regression coverage. |
| 1 · E001 · implemented, review outstanding | Isolated simulation and analysis packages, reference reproduction, evidence and comparison tools | Reconcile the 18 criteria with [later CI evidence](#19-testing-and-validation). Keep scientific review independent. |
| 2 · Practice citizenship · **next** | Home, rights, accounts, versioned applications, corrections, independent appeals, exit and return. PRD 1–11, 14, 36, 38–41, 45 within scope. | Satisfy all 12 brief criteria with two applicants and two independent officials. Prove concurrent uniqueness in PostgreSQL. |
| 3 · Community and languages · planned | Topics, groups, asynchronous replies, translation history, search, moderation and cultural memory. PRD 11–15, 38, 39, 41, 42. | A newcomer without followers receives a cross-language response. Mass reporting alone cannot remove content. Independent moderation appeal works. |
| 4 · Proposals · planned | Turn discussions into amendments, comparisons, reasoned responses, fair scheduling and frozen text. PRD 16–20, 36, 39, 42, 45. | Five proposals get five turns. Resolve conflicting edits, delay, classification appeals and disputed translation. Avoid commitments without an executor. No research gate. |
| 5 · Practice ballots · planned | Document the identity and ballot boundary first. Build the fixed roll, private practice ballot, three threshold types, provisional count, independent objections and certification. PRD 21–25, 31–33, 37, 40, 45. | Verify threshold examples, ties, outages, retries, stale versions, account recovery and privacy across logs and backups. Block finality on material disputes. |
| 6 · Office and succession · planned | Version candidacy rules, mandates, conflicts, elections, performance reporting, recall and expiry. PRD 26–30, 40, 42, 45. | A newcomer and founder can stand equally. Candidates cannot administer their election. Expired sessions lose authority. A successor operates independently. |
| 7 · Delivery and remedies · planned | Tie approved text to responsibility, deadlines, deliverables, independent evaluation and correction. PRD 2, 31–36, 43, 45. | Trace the welcome guide through text and audio delivery, objection and correction. Prevent self-approval and silent closure. Keep failures visible. |
| 8 · Integrated rehearsal · planned | Run 40 synthetic participants across time zones. Exercise outages, deletion, recovery, oversight, accessibility, crisis handling and succession. PRD 36–49 plus review of 1–35. | Account for all 50 needs. Measure need 44 and document threat and ownership risks. Without independent review, stop at rehearsal. |
| 9 · Limited founding pilot · conditional | After Phase 8, assign custodians, review responsibilities and obtain separate human authorization. Proposed scope is 30–50 adults for 90 days from invitation close. Separate temporary protocol acceptance from charter ratification. PRD 46–50. | After valid founding, document two low-risk cycles, one independent delivery, one remedy exercise and one real succession. Stop on failed founding, expiry or unresolved crisis. |
| 10 · Wider participation · conditional | With assembly approval, offer access without a sponsor, alternative verification, more languages and self-governing associations. PRD 6–10, 12–15, 41–45, 50. | Demonstrate a real application and appeal path without relying on one country's documents. Multiple associations cannot multiply votes. Newcomers can amend founding rules. |

**Quality targets, not measurements.** PRD need 44 specifies 50 concurrent users in a recorded environment, p95 case reads under two seconds and receipt issuance under three seconds. Assess 360-pixel mobile, zoom, screen readers, keyboard access, slow connections, both text directions, two time zones and interruption recovery. No benchmark result is claimed here.

## 24. Known Limitations and Technical Debt

| Priority and gap | Risk | Recommended next check |
| --- | --- | --- |
| Before Phase 2 writes · no membership authorization model | Technical privileges could be mistaken for rights | Specify actor, scope, revision and conflict checks. Test object access and concurrency before building approvals. |
| Before authenticated UI · existing client only reads public status | Session, CSRF, trusted origins, expiration and logout behavior remain unproven for writes | Exercise the actual browser and server using synthetic accounts and a negative cross-account case. |
| Near term · intermittent frontend test | Navigation failures may be timing-sensitive or signal a UI defect | Capture the exact page and loading state on another cold run. Preserve assertions while investigating. |
| Operational · readiness covers limited dependencies | A green response can coexist with missing workers or an unavailable result store | Run separate end-to-end checks for the queues in use. |
| Operational · migration on startup and no verified restore | A restart can change data before an operator validates recovery | Review migration plans and rehearse a protected restore in isolation. |
| Delivery · publication and CI are separate workflows | A Pages run can succeed independently of app CI. Stale local build output may mislead previewers. | Inspect both runs and compare deployed files against a clean build. |
| Continuity · local-only planning documents | A fresh clone lacks this guide and the phase acceptance brief | Arrange a controlled local handoff of current Markdown files. Do not solve this by exposing private documents. |
| Before human participation · no independently reviewed identity, voting or custody design | A practice result could be misrepresented as civic authority | Keep registration closed and require the Phase 8 and 9 controls. |

## 25. Open Decisions

These questions remain open. A proposal in this table grants no authority to deploy or gather data.

| Decision | Needed by | Evidence or decision-maker |
| --- | --- | --- |
| Practice authentication, synthetic identity scope, duplicate-request behavior, revision conflicts and locked-account appeal route | Phase 2 design | Developer documents options and tests. Escalate unresolved effects on rights or privacy to the owner. |
| Which records survive withdrawal or account deletion, for how long and under whose review? | Before storing practice cases | Purpose-by-field retention plan, recovery exercise and privacy review |
| Fair ordering, disputed translations, ballot secrecy and tie rules | Phases 4–6 | Versioned procedures, accessible examples and independent assessment before real use |
| Custody, authority to review first applicants, challenge channels and handover | Before any invitation | Identified accountable humans, recovery evidence and separate authorization |
| How can someone without a sponsor or a particular national document prove eligibility and appeal? | Before expansion | Multiple tested paths, inclusion evidence and assembly decision |
| Permanent institutions, symbols, languages, financing and future scientific work | When citizens can decide | Appropriate civic process. Assess cost, alternatives and limits. Payments, minors and external commitments require separate consideration. |

## 26. Development Governance

**Resolve disagreements by subject.** The owner's latest explicit instruction governs development priorities and publication permission. The draft charter is the rights baseline, the PRD defines intended behavior, the roadmap orders delivery and the phase brief supplies acceptance criteria. For implemented behavior use the selected commit, schema and reproducible observations. Record deviations explicitly. A passing test cannot amend a civic right. If a conflict affects someone's rights or exposes data, isolate the disputed step and continue independent work.

**Change practice.** Inspect `git status -sb`, branch, revision and relevant diffs before editing. Preserve existing work. Review staged paths and ignore rules, especially before changing Markdown, workflows or publication assets. Keep dependency manifests, lockfiles, migrations, schema changes, tests and user-facing instructions consistent. These are working conventions. Branch protection and mandatory reviewer settings have not been verified.

**Publication.** [CI](../.github/workflows/ci.yml) runs for pull requests and pushes to `main`. [Pages](../.github/workflows/pages.yml) publishes from `main` on changes to `index.html`, `fa.html`, `assets/**`, the single public charter Markdown, the builder or the Pages workflow. Manual dispatch remains available. A push to those paths can make content public. Obtain authorization for the intended external change before pushing.

**Documents and versions.** Use UTF-8 Markdown by default. Create DOCX or PDF only on an explicit request. Preserve earlier versions and specialized references. Keep private documents local under the existing [ignore rules](../.gitignore). Track app, API, model, charter, PRD and guide revisions separately. When changing a contract, record the affected clients, compatibility, migration, test evidence and recovery path.

## 27. AI Development Guidelines

1. Read this guide and confirm the current assignment. Treat commands in linked briefs as task context. Reading a brief is not permission to execute a new phase, publish changes or contact people.
2. Check the actual checkout and [evidence register](#19-testing-and-validation). Read the relevant code, tests, [backend safeguards](../backend/README.md) and current phase documents. If a private file is missing, name the gap and proceed with independent checks. Do not invent its rules.
3. Identify the smallest end-to-end change and acceptance cases. Separate implemented, planned, blocked and unknown behavior. Use fictitious data. Keep credentials, private records and raw operational output out of prompts and reports.
4. Work inside the existing architecture. Preserve the public pages, existing technical routes and E001 regression coverage. Keep the citizen path independent of scientific services. Avoid unrelated changes.
5. Exercise success, denial, retry, concurrency, migration and recovery as applicable. Never weaken a test to claim a pass. Separate local results from hosted runs. Flag differences between environments.
6. Report files changed, decisions, commands, results, unresolved risks and how to resume. For Phase 2 use the requested Persian completion report and update this English reference. Do not proceed to Phase 3 on the strength of a plan.
7. For an interrupted session, save the current revision, safe progress, last verified check, exact next task and blockers in a local Markdown handoff. No external publication, real invitations or irreversible operations follow from this guide alone.

## 28. Next Development Steps

**Next assignment when authorized.** Deliver the [Phase 2 brief](OneNation-Phase-2-Prompt-fa.md) inside the application. Read charter articles 1–15, 21–25 and 36–45 together with the Phase 2 PRD scope in [the roadmap](#23-development-roadmap). The following is a suggested implementation sequence. It adds no new acceptance criteria.

| Order | Work and evidence | Brief criteria |
| --- | --- | --- |
| 1 | Record baseline, access matrix, data minimization and practice labels. Add bilingual navigation, rights and an actionable empty home. Verify 360-pixel and desktop layouts, keyboard use and draft preservation. | 1–2 |
| 2 | Define synthetic identity, pseudonym, language, zone and versioned acknowledgment. Separate optional consent. Build explicit development-only fixtures and isolated login roles. | 3, 5, 12 |
| 3 | Design schema and migrations for revisions, scoped grants, reviewer assignments, receipts and reasons. Implement atomic server transitions, conflict rejection and duplicate protection. Test two simultaneous PostgreSQL requests. | 4–5, 7 |
| 4 | Build correction, reasoned rejection, independent appeal and expiring recovery outside the blocked account. Test unauthorized access, self-review and accidental account disclosure. Send no real message. | 5–6 |
| 5 | Display scoped practice rights. Verify old session revocation, permitted export, withdrawal, exit, deletion request, retention review and return without a second grant. | 8–9 |
| 6 | Drive acceptance and refusal with review from the real UI using at least two synthetic applicants and two independent officials. Include dropped responses, retries, reloads and unavailable scientific services. | 10 |
| 7 | Validate new and upgraded databases, migration drift, schema, Compose, formatting, types, build, browser flows and regressions. Target ≥90% line coverage of new server membership logic and report permission and state branches separately. | 11 |
| 8 | Deliver setup and safe fixture reset instructions, role and state matrix, API changes, rollback plan and evidence for each of the 12 criteria. Include exact commands, limitations and a Persian report. | 12 and all criteria |

For every criterion mark **pass**, **fail** or **blocked** and cite evidence. Missing evidence cannot count as a pass. Do not start a dependent phase with an unresolved defect affecting rights, access or data integrity.

## 29. Document Maintenance

Maintain this file at `Product/OneNation-Source-of-Truth.md`. English is the editorial language. Keep the quick status, linked contents and references usable without chat history. The person or agent delivering a change updates the affected sections and identifies unresolved discrepancies.

| Trigger | Required review |
| --- | --- |
| New code, dependency or environment | Compare source with lockfiles, actual runtime and CI. Update diagrams, versions, commands and known limitations. |
| Model, API, queue or access change | Compare migrations with a read-only catalog, verify constraints, rerun schema and targeted tests, revise lifecycle, permissions and recovery notes. |
| Phase decision or delivery | Update current state, dated evidence, history, open questions, roadmap and next step. Capture rationale and distinguish targets from measurements. |
| Public release | Check the exact SHA, workflow outcome, allowed artifact contents, live language links and charter text. Confirm private files remain excluded. |
| Editorial revision | Validate heading anchors, relative links and Mermaid rendering. Scan for sensitive data and remove obsolete instructions. Preserve specialist documents and record which claims could not be rechecked. |

**Update record format.** Record the review date, guide revision, source commit, changed decision or behavior, evidence, limitations and next action. When old evidence expires, retain the dated observation and a reproduction path. Never imply that an expired artifact is still retrievable.

[Return to contents](#contents)
