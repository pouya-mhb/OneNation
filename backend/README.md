# Module boundaries and governance safeguards

## What exists

Django owns application services and transaction boundaries. The only domain
table in Phase 0 is `accounts.User`. Its UUID identifies a login. Django
manages credentials, active status, groups and administrative permissions.
Preferred language and time zone are profile settings. Timestamps on this
record do not replace an independent audit log.

`apps.simulations.services` dispatches one trusted, bounded synthetic job.
The Celery adapter invokes `onenation_sim`, passes the v1 aggregate result
to `onenation_research`, then returns a `SimulationCompleted` result with
both the simulation and its analysis. The packages share a JSON contract
and have no runtime imports of each other or the backend. Neither package
can write decisions. The policy and metric protocols are independent
extension points. A future Mesa adapter can provide a policy or engine
integration after an experiment demonstrates a need.

Use `transaction.on_commit` for jobs that refer to newly written database
records. The current record-free smoke job can be called immediately.
The worker executes explicit JSON tasks only. Deterministic calculations
have no automatic retries. Heartbeat writes have at most two retries with
backoff for transient Redis failures. The heartbeat is a short-lived Redis
key. The live test exercises the general and simulation queues separately.
Limit broker access to trusted producers. There is no task submission API.

## HTTP contract

The six public read endpoints are listed in the [root guide](../README.md).
New DRF views require authenticated sessions by default. Page-number
pagination defaults to 25 items and Django Filter is available. Views
should validate transport input and call an owning service. Keep reusable
read queries in selectors and authorization rules in policies when they
become necessary. Use the ORM directly within a module.

Pass an optional UUID in `X-Request-ID`. Missing or invalid values are
replaced. The response and request log carry the resulting identifier.
With debugging disabled, errors use the following shape.

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The submitted data is invalid.",
    "details": {"seed": ["A valid integer is required."]},
    "request_id": "bd211fe6-0890-4ea6-9aa9-05d60230fab2"
  }
}
```

A successful readiness check includes `checks.database`, `checks.redis` and
`checks.worker`. On HTTP 503 these fields appear in `error.details`. Missing
worker evidence is null. A positive default-worker heartbeat cannot prove
that a particular simulation or research job will complete. Logs and public
errors must exclude credentials, submitted ballot content and private data.

## Reserved ownership and enforcement

These boundaries are design constraints for future modules. They do not
constitute implemented eligibility, ballot privacy or an audit protocol.

| Owner | Required control before enabling the capability |
| --- | --- |
| Accounts and citizenship | Keep authentication, human identity checks and one-per-decision eligibility issuance separate. Account recovery must not produce an extra right. Synthetic and AI agents cannot receive human credentials. |
| Communities and discussions | Separate voluntary membership from research consent. Preserve access to a complete chronological list, meaningful dissent and accessible translations. |
| Proposals and governance | Freeze the approved proposal version and applicable rules when voting opens. Reference the exact version from decisions and reports. Material edits require a fresh review. |
| Voting | One eligible human has one effective vote. Wealth, donations, technical roles and reputation have no effect on eligibility or weight. Separate credential issuance from receipt of a private ballot. Never retain a join from identity to choice. |
| Appeals and notifications | Provide reasons, notice, accessible independent review, deadlines, conflict checks and remedies to members and affected people. Do not put sensitive evidence in notifications. |
| Projects | Keep commitments, delivery evidence and independent acceptance separate. Trace each action to the approved version, mandate and accountable owner. |
| Simulations and research | Use synthetic inputs, versioned models, preregistered seeds, explicit assumptions, uncertainty, limitations and failed runs. Require independent human review and retain dissent and corrections. Findings can inform deliberation only. |
| Audit and administration | Record privileged changes independently with time-limited authority and dual approval for sensitive actions. Maintainers cannot approve political outcomes, replace an independent reviewer or grant themselves extra rights. |
| Every data owner | Document purpose, access, retention, deletion and recovery before collection. Verify deletion after restoration. Keep private choices out of logs, exports and research. |

## Future integration contracts

| Transfer | Permitted information |
| --- | --- |
| Social to Research | Question, proposal identifier, fixed version and evaluation criteria |
| Research to Simulation | Reviewed scenario, synthetic population parameters, run configuration and seeds |
| Simulation to Research | Run identifier, model and schema versions, configuration, aggregate measurements, status and reproducibility metadata |
| Research to Social | Reviewed findings tied to the same proposal version, assumptions, limitations, strength of evidence and report version |

Only the in-process v1 result and Celery completion payload are implemented.
Future events may include `ProposalSubmitted`, `ResearchRequested`,
`ExperimentScheduled`, `SimulationCompleted`, `SimulationFailed`,
`ResearchReportPublished`, `DecisionApproved` and `DecisionEvaluated`.
Add event ID, schema version, case ID, origin, occurrence time and correlation
ID at dispatch. Keep delivery metadata separate from deterministic scientific
output. Preserve failed attempts and cancellation reasons. A published report
cannot trigger approval. A research outage cannot decide a proposal.

Before a human pilot, establish independent custodians, a valid decision
protocol, privacy and recovery reviews, a tested appeal route and a plan
for succession. Phase 0 grants no authority to open a binding vote.
