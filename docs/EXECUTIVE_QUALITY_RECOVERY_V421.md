# V4.2.1 — Quality Gate Recovery & Final Closure

V4 information architecture and V4.1 layout are frozen. No product source, profile README design, or external account setting is changed.

## Observed failure and evidence

[Run 46584693517](https://github.com/Parsa-Emami/Parsa-Emami/actions/runs/46584693517) reported:

- Static gate passed: active artwork 327253 bytes; all twelve color pairs passed (minimum 5.145:1).
- Online artifact 15457170842: 68 reachable, zero broken, three inconclusive. Two GitHub commit-pinned documents returned 503; the canonical LinkedIn profile returned 999.
- Browser installation failed before executing any viewport test because Playwright 1.56.0 did not support Ubuntu 26.04 on the floating ubuntu-latest label.

## Remediation

All quality jobs pin Ubuntu 24.04; [runner labels](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job) and [Playwright release notes](https://playwright.dev/python/docs/release-notes) document the supported platform. Browser checks use the rendered Markdown container, wait for visible images to decode, capture each viewport and record actual source selection and dimensions. This is a smoke test, not a manual visual or accessibility certification.

Online verification performs bounded HEAD/GET retries, preserves per-attempt status, confirms missing URLs with GET, and prints failures directly in logs. Only the exact canonical LinkedIn URL can be classified manual_required for access restrictions; a confirmed 404/410 still fails. Default CI reports that limitation explicitly; strict mode fails any unresolved link. Neither mode claims complete link acceptance when manual review remains. No network failures are silently classified reachable.

The independent product-capture job captures the actual public Attestara viewer with timestamp and SHA-256 as a workflow artifact, never a mockup. Inspect the artifact before publishing it. Other product screenshots need isolated verified local runtime execution with synthetic data.

## Reproduction

- python tools/profile_quality_gate.py
- python -m unittest discover -s tests -v
- python tools/profile_online_links.py --output profile-qa/online-links.json
- python tools/profile_online_links.py --strict
- python -m playwright install --with-deps chromium
- python tools/profile_browser_gate.py
- python tools/profile_browser_gate.py --capture-attestara

## Closure rule

The machine-readable acceptance register remains open. A green automated run cannot prove independent recruiter review, account pin settings, employer metrics, complete WCAG compliance or current production readiness. Publish only verified captures and claims. Revert this revision to restore the previous gate implementation if necessary.
