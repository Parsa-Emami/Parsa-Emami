# Executive Recruiter Experience V4.1

V4 remains the official 12-section information architecture. Revision 4.1 is an optimization, not a new information architecture.

| Item | Implementation / acceptance |
| --- | --- |
| UX-01 | Compact first-view artwork; name, role, value and direct résumé access remain selectable. |
| UX-02 | Six full-width decorative product cards replaced by compact source-linked rows; previous art retained. |
| UX-03 | Original compact editorial hero in four variants, using canonical site palette tokens. |
| UX-04 | Two authentic historical captures, pinned to source commits and copied byte-for-byte. Other four featured products retain documentation links; no fabricated screenshots. |
| UX-05 | Four source-attributed public engineering outcomes; historical test results are not current CI or employer business impact. |
| UX-06 | Six recommended pins match featured order. Account-level pin mutation/verification requires the owner UI. |
| UX-07 | Canonical website source palette and existing LinkedIn identity links aligned. No direct changes to external website or LinkedIn account. |
| UX-08 | Three compact conceptual architecture flows with commit-pinned evidence. |
| UX-09 | Four-mode SVG structural regression tests added; actual GitHub browser acceptance remains pending. |
| UX-10 | Human evaluation protocol below; no recruiter or engineering manager feedback fabricated. |

## Owner acceptance

Recommended pin order: Attestara, Keyhelix, Policyhelix, Miragemesh, Breachatlas, Demian. On the GitHub profile, choose Customize your pins, select these six and reorder them. Record the resulting profile screenshot.

Check the actual GitHub profile at 390 × 844 and 1440 × 900, each in light and dark mode. Confirm title, role and résumé links are visible early; no overflow, clipping, broken images, or unreadable text. Verify keyboard navigation and each evidence destination. Save screenshots with date, browser and commit. Structural checks are not a substitute for rendered visual QA.

## Human review

Ask at least two recruiters and two engineering managers (voluntary, no unsolicited contact) to examine the profile without coaching. After five seconds, ask for role and specialty; after 30 seconds, ask for relevant work and how to contact the candidate; after two minutes, ask which technical evidence they trust and why. Record anonymous scores for clarity, relevance, credibility, navigation and visual quality (1–5), observed problems, and recommended changes. No results yet. Do not claim hiring conversion without measured data.

## Screenshot provenance

- MirageMesh: [source](https://github.com/Parsa-Emami/Miragemesh/blob/b4bd30b23c59f4ec436507b49cff57476f187b6f/docs/evidence/C40/public-pages.jpg) — original Git blob 068b29630667949acf894ecfa271594016c94349; historical repository capture.
- Demian: [source](https://github.com/Parsa-Emami/Demian/blob/2d225ecbc12ea20550d2da6f52b982e29cab4d0f/demian/docs/cafe-walkthrough/desktop-main.png) — original Git blob e255ad961346ab55a378da17f744095e556d2308; historical repository capture.

## Maintenance

Source content stays in data/readme.json and the V4 renderer/template. The 32 V4 SVGs remain preserved. The new compact SVGs and original captures live in assets/engineering-identity-v4.1. Rebuild with the existing build command, run existing tests and the V4.1 regression suite. The website and LinkedIn account are unchanged. Roll back by reverting the revision commit.
