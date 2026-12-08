# PE-README-V6 — Signature Engineering Identity

The public README uses native GitHub headings, searchable text, links and a single responsive signature illustration. Its canonical source is `data/profile-readme.md`. Historical engineering evidence remains at `PROFILE-EVIDENCE.md`. The portfolio website and historical artwork are unchanged.

| Scope | Implementation / acceptance |
| --- | --- |
| S01–S05 | Original PE monogram, editorial signature, restrained typography, portfolio palette, light/dark artwork |
| S06 | Desktop 760px and mobile 360px artwork; native content wraps |
| S07, S12 | Native monochrome stack labels; repository-owned original SVGs only, no external image sources |
| S08–S09 | Three concise product entries, concrete engineering positioning |
| S10 | Real contribution activity and merged-PR search; no unverified external contribution claims |
| S11 | Suggested pins: Attestara, Cipherlint, Demian; existing account pin configuration is not changed or verified by this commit |
| S13 | Native readable content, alt descriptions, passive SVG checks, contrast and 20 KB combined artwork budget |
| S14 | Uses the portfolio's recorded palette and canonical website/LinkedIn links; external account visual changes are not included |
| S15 | Live GitHub browser gate: eight viewports × two themes, required links, artwork source selection, image decoding and overflow checks. Independent aesthetic review remains manual. |

## Verification

- `python scripts/build.py --only readme` — reproduce public README.
- `python tools/profile_quality_gate.py` — static identity and legacy evidence checks.
- `python -m unittest discover -s tests -v` — regression suite.
- `python tools/profile_browser_gate.py` — live browser matrix with screenshots.

CI and browser runs provide technical evidence, not an objective S-tier design certification.
