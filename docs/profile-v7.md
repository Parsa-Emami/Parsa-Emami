# Maintaining the GitHub profile

The current profile uses a short introduction, a [local technology strip](../assets/profile-v8/stack.svg) and links to three demos. The [longer engineering notes](../PROFILE-EVIDENCE.md) and earlier artwork remain available separately.

## Updating the profile

1. Edit [the source](../data/profile-readme.md) and run `python scripts/build.py --only readme`. A scheduled build copies this file into README.md.
2. Keep the first three entries in [showcase.json](../data/showcase.json) and the GitHub pins in the same order. GitHub stores pins and Activity overview in the account settings.
3. To refresh the dated chart, verify public visibility, authorship and merge status for each PR. Update the [table](../CASE-STUDIES.md#contributions-accepted-upstream) and its [reviewed set](../tests/test_case_studies.py), then run `python scripts/upstream_chart.py`. Align the summary, image description and tests with the new data. The chart groups projects beyond the first four when there are more than five.
4. Run `python tools/profile_quality_gate.py`, `python -m unittest discover -s tests`, `node --test tests/theme.test.cjs` and `python tools/verify_profile_links.py`. After publication, the browser job checks eight viewport widths in both color schemes and expands the chart.

## Current pins

1. Backend Failure Atlas
2. Attestara
3. Demian
4. RiskWeft
5. SchemaRehearsal
6. MirageMesh

## Earlier V7 rollout (days 1–10)

The public profile leads with **Software Engineer**. Backend/platform engineering is the focus, and application security is a differentiator. The display name, avatar, username, real location, company and official links stay unchanged. The GitHub Bio and pins are account settings, not generated from this repository.

| Days | Change | Acceptance |
| --- | --- | --- |
| 1–3 | Reviewed the 51 owned repositories and separated public product evidence from private work, early projects, labs and forks. | No private repository identifiers here; no deletion, archive, transfer or visibility change. Public entry points stay in [PROJECTS.md](../PROJECTS.md). |
| 4–5 | Aligned Bio and README on the Software Engineer identity without inventing a job title or publishing additional personal details. | Verify the Bio independently on the signed-out public profile. |
| 6–8 | Lead with Demian, Attestara and Backend Failure Atlas. Keep the original responsive PE signature. Link demos, tests and published assets directly. | Generate README from its source and check alt text, content boundaries, contrast, image budget and browser layout. |
| 9–10 | Choose six public pins with three lead projects. | Verify the settings on the real profile after refresh; updating this document does not set pins. |

### Earlier pin order

1. Demian (public practice only)
2. Attestara (released; demo separate from verification)
3. Backend Failure Atlas (working preview, untagged)
4. RiskWeft (released)
5. MirageMesh (released; substitute until CipherLint has a public release)
6. SchemaRehearsal (experimental)

Review CipherLint after its formal publication; do not label SchemaRehearsal stable without its independent acceptance. The other repositories remain discoverable without filling the profile with near-duplicate cards.

### V7 evidence and rollback

- The Demian figure is a resized WebP of the repository's [captured café walkthrough](../assets/engineering-identity-v4.1/demian-world.png), not a fabricated or live screenshot. Source Git blob and derivative SHA-256 are recorded in [showcase.json](../data/showcase.json). It illustrates the interface, not production readiness.
- Edit [the source Markdown](../data/profile-readme.md), regenerate with `python scripts/build.py --only readme`, then run `python tools/profile_quality_gate.py` and `python -m unittest discover -s tests`. Account settings still require on-site verification.
- The browser gate checks rendered image sources and overflow on eight viewport widths in both color schemes. Those checks are not a timed review by an independent recruiter.
- To roll back the public Markdown, revert the V7 commit and rerun the gates. Revert the Bio or pinned items separately in GitHub profile settings, never by force-pushing.

[Code quality standard (days 36–40)](code-quality-v7.md)
