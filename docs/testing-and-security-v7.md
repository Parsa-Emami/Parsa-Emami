# V7 testing, CI/CD and security (days 41–50)

## Release evidence standard

| Check | Evidence required | Limit |
| --- | --- | --- |
| Unit, integration and contract | Exact commit, lockfiles, tool versions, test counts with explicit failures/skips and known flaky runs | Installed optional providers are an independent scope, not implied by portable mocks. |
| End-to-end, compatibility and accessibility | Browser or OS matrix, real user path, focus and readable controls | Browser emulation is not physical-device or cafe evidence. |
| Property and mutation checks | Bounded synthetic inputs or a controlled local contract mutation with recorded verdict | A missing destructive or externally targeted test must not be replaced with a false pass. |
| Coverage | Measure the named high-impact code and goal (roadmap: 80% line coverage in that scope) | An unmeasured baseline is unknown, not 0% or 80%. |
| Performance, soak and recovery | Authorized isolated environment, time budget, redacted evidence, data restore/reconciliation if stateful | Do not target shared/public infrastructure for pressure tests. Separate CI from real staging. |
| Build and deploy | Verified exact source SHA, least-privilege build, retained artifact, dated readback/smoke or explicit blocker | CI success does not authorize publishing or load testing. |
| Dependency and release trust | Pinned versions, SBOM/licenses, review dependency changes, verify signatures/attestation before consuming sensitive artifacts when applicable | A manifest/hash list is not a signer identity, SBOM, or attestation. |

Keep branch policy separate from repository commits. On the actual default branch, record the names and source app of uniquely observed green checks. Don't enforce a context that is duplicated, missing for docs/forks or tied only to a different SHA. A required reviewer is separate; confirm an independent, eligible reviewer before enabling it. Use a harmless PR to prove that a failed or missing check blocks the intended path.

## Profile mirror pipeline

1. The read-only job checks out the exact Actions SHA, checks the profile and fixture tests, and packages only `site/` plus `published-build.json` (no symlinks, no stale files). Manifest entries include lengths and SHA-256. PRs receive a review artifact but cannot deploy it.
2. Only the upstream protected workflow path on `main` can proceed to the Pages environment. The separate deploy job has no checkout/build of repository code and checks that main still matches the verified source before publishing.
3. The post-deploy job tries the fixed public mirror endpoint with a bounded retry window. It compares the manifest's source and the delivered homepage bytes. A successful packaging job without public readback is not a successful smoke check.
4. To roll back, review a revert to known-good content on main and publish a fresh verified artifact. Do not force-push the branch or reuse a stale artifact. A deployment job is not a database or user-data restore.

```sh
python -m unittest discover -s tests -p 'test_pages_bundle.py'
python tools/profile_quality_gate.py
node --test tests/theme.test.cjs
```

## Security baseline to review before release

- At the account boundary, check 2FA and recovery readiness, PAT scopes and SSH or signing keys in GitHub settings. Review metadata privately and rotate only with an identified owner and migration path. Never copy tokens, recovery codes, private keys, or deployment credentials into a PR or CI artifact.
- Check dependency graph, alerts and security updates. Review active private reporting, secret scanning, push protection, and the first successful CodeQL result for supported languages. Version updates and security updates are separate. Default scanner setup alone is not a passing scan. A time-bound post-merge watch can help; it does not prove protection by itself.
- Restrict workflow permissions by job, avoid unreviewed credentials in fork jobs, pin actions to full Git commits, review version updates and keep release workflows distinct from artifact preparation. Scope published attestations/SBOMs, license notices and signing to actual downloadable artifacts.
- Keep threat models current. Inspect real availability, origin trust, secret and data boundaries, impact of unknown verification and rollback. See the [profile reporting policy](../SECURITY.md), [Demian release/operations gate](https://github.com/Parsa-Emami/Demian/issues/117), [Attestara threat model](https://github.com/Parsa-Emami/Attestara/blob/main/docs/security/THREAT_MODEL.md) and [Atlas security policy](https://github.com/Parsa-Emami/backend-failure-atlas/blob/main/SECURITY.md).
- Independent review and an exact-source report are release gates where applicable. Use [GitHub Secure Use](https://docs.github.com/en/actions/reference/security/secure-use), [ruleset rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) and [OpenSSF Scorecard](https://scorecard.dev/) as policy references, not as blanket approval.
