# Projects by Parsa Emami

Start with [three engineering case studies](CASE-STUDIES.md) on reliable event delivery, release verification and game design. Select any project name below to read the source and check its current status.

[Portfolio](https://parsaaemm.dev/projects/) · [LinkedIn](https://www.linkedin.com/in/parsaaemm/) · [پارسا امامی](https://parsaaemm.dev/fa/)

## Demos and ways to contribute

| Project | Try it | Contribute |
| --- | --- | --- |
| [Attestara](https://github.com/Parsa-Emami/Attestara) | [Case study](https://parsaaemm.dev/projects/attestara/) · [Passport viewer](https://parsa-emami.github.io/Attestara/#passport) · [60-second walkthrough](REPRODUCE.md) · [Linux release](https://github.com/Parsa-Emami/Attestara/releases/tag/v1.0.0) | [Viewer feedback](https://github.com/Parsa-Emami/Attestara/discussions/24) |
| [Backend Failure Atlas](https://github.com/Parsa-Emami/backend-failure-atlas) | [Case study](https://parsaaemm.dev/projects/backend-failure-atlas/) · [Duplicate-payment demo](https://parsa-emami.github.io/backend-failure-atlas/cases/bfa-001-duplicate-payment/index.html) (preview) | [Report a clean-checkout test](https://github.com/Parsa-Emami/backend-failure-atlas/issues/7) · [Contributing guide](https://github.com/Parsa-Emami/backend-failure-atlas/blob/main/CONTRIBUTING.md) |
| [RiskWeft](https://github.com/Parsa-Emami/Riskweft) | [Case study](https://parsaaemm.dev/projects/riskweft/) · [v1.0.0 and installation](https://github.com/Parsa-Emami/Riskweft/releases/tag/v1.0.0) | [Document a trust-boundary comparison](https://github.com/Parsa-Emami/Riskweft/issues/53) |
| [Problem Solving Mastery](https://github.com/Parsa-Emami/problem-solving-mastery) (Mastery Lab) | [Practice library](https://parsa-emami.github.io/problem-solving-mastery/#practice) · [Networking track](https://parsa-emami.github.io/problem-solving-mastery/#devops/network) | [Issues](https://github.com/Parsa-Emami/problem-solving-mastery/issues) |
| [SchemaRehearsal](https://github.com/Parsa-Emami/schema-rehearsal) | [Experimental quickstart](https://github.com/Parsa-Emami/schema-rehearsal#quickstart) | [Starter issues](https://github.com/Parsa-Emami/schema-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) |
| [MirageMesh](https://github.com/Parsa-Emami/Miragemesh) | [Case study](https://parsaaemm.dev/projects/miragemesh/) · [Public browser workspace](https://parsa-emami.github.io/Miragemesh/) · [Linux release](https://github.com/Parsa-Emami/Miragemesh/releases) | [Evaluate the release](https://github.com/Parsa-Emami/Miragemesh/issues/21) |
| [Demian](https://github.com/Parsa-Emami/Demian) | [Case study](https://parsaaemm.dev/projects/demian/) · [Play an unranked round](https://parsa-emami.github.io/Demian/) · [Playtest discussion](https://github.com/Parsa-Emami/Demian/discussions/239) | [Review mobile onboarding](https://github.com/Parsa-Emami/Demian/issues/240) |
| [CipherLint](https://github.com/Parsa-Emami/Cipherlint) | [Development preview and quickstart](https://github.com/Parsa-Emami/Cipherlint#quick-start) | [Write a synthetic false-positive report](https://github.com/Parsa-Emami/Cipherlint/issues/53) |
| [KeyHelix](https://github.com/Parsa-Emami/Keyhelix) | [Case study](https://parsaaemm.dev/projects/keyhelix/) · [Linux v1.0.0](https://github.com/Parsa-Emami/Keyhelix/releases/tag/v1.0.0) | [Clarify recovery guidance](https://github.com/Parsa-Emami/Keyhelix/issues/19) |
| [BreachAtlas](https://github.com/Parsa-Emami/Breachatlas) | [Case study](https://parsaaemm.dev/projects/breachatlas/) · [Synthetic case walkthrough](https://github.com/Parsa-Emami/Breachatlas#walk-through-a-synthetic-case) | [Document verifier output](https://github.com/Parsa-Emami/Breachatlas/issues/20) |

Comment before taking an issue, use synthetic data and open a focused draft PR from a fork. Use each project's security policy for vulnerability disclosures.

## Backend reliability and operations

- [ChronoInvariant](https://github.com/Parsa-Emami/chrono-invariant) · Flags missed or duplicate scheduled runs around time-zone and daylight-saving transitions.
- [ConsumerDriftLab](https://github.com/Parsa-Emami/consumer-drift-lab) · Uses recorded API contract usage to identify consumers affected by an interface change.
- [CostReconcile](https://github.com/Parsa-Emami/cost-reconcile) · Checks how allocated, shared and unexplained costs add up to an invoice total.
- [FlowWeft](https://github.com/Parsa-Emami/Flowweft) · Previews CSV and Zeek batches in the browser and analyzes local Parquet data with DuckDB.
- [HookInvariant](https://github.com/Parsa-Emami/hook-invariant) · Reviews webhook delivery records for repeated side effects and invalid state changes.
- [RecoverInvariant](https://github.com/Parsa-Emami/recover-invariant) · Checks backup integrity and records repeatable local recovery experiments.

## Access control, security and privacy

- [AgentActionProof](https://github.com/Parsa-Emami/agent-action-proof) · Compares recorded AI tool decisions against permitted actions and required approvals.
- [AuthZProof](https://github.com/Parsa-Emami/AuthZProof) · Checks recorded API status codes against declared access rules and OpenAPI operations.
- [EgressLedger](https://github.com/Parsa-Emami/egress-ledger) · Compares recorded outbound connections with a list of approved destinations offline.
- [PolicyHelix](https://github.com/Parsa-Emami/Policyhelix) · Evaluates access policies with a local authorization engine and browser workspace. [Case study](https://parsaaemm.dev/projects/policyhelix/).
- [Privattice](https://github.com/Parsa-Emami/Privattice) · Traces access paths in a local inventory graph and produces redacted review reports.
- [RiftRange](https://github.com/Parsa-Emami/Riftrange) · Checks a synthetic environment plan locally in Go with resource provisioning disabled.
- [TelemetryCanary](https://github.com/Parsa-Emami/telemetry-canary) · Checks whether synthetic identifiers survive privacy filters in exported logs and traces.

## Applications and learning

- [AccessPath QA](https://github.com/Parsa-Emami/accesspath-qa) · Pairs automated accessibility findings with manual reviews of browser journeys.
- [Ahang Khatkesh · آهنگ خط‌کش](https://github.com/Parsa-Emami/ahang-khatkesh) · Combines a Persian music library, private playback and playlist management in Laravel and React. [Case study](https://parsaaemm.dev/projects/ahang-khatkesh/).
- [IELTS Mastery](https://github.com/Parsa-Emami/ielts-mastery) · Combines Persian study plans with timed English practice and weekly progress reviews.
- [OnboardKit Studio](https://github.com/Parsa-Emami/onboardkit-studio) · Organizes client onboarding, workspace documents and status updates in a browser.
- [Orbitdesk](https://github.com/Parsa-Emami/Orbitdesk) · Tracks team requests, tasks and approval decisions across isolated workspaces.

[Return to profile](README.md) · [All repositories](https://github.com/Parsa-Emami?tab=repositories)
