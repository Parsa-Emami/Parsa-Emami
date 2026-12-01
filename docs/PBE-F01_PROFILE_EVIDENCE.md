# PBE-F01 profile evidence recovery

On 2026-12-01, [quality run 46586207700](https://github.com/Parsa-Emami/Parsa-Emami/actions/runs/46586207700) at commit 34530b5 passed static, browser and Attestara capture jobs; the online job reported 57 reachable, 0 confirmed broken, 13 HTTP 503 and one manual LinkedIn check. No current-head acceptance is claimed.

The checker now probes the exact public raw file for inconclusive owned GitHub blob links. A successful raw probe establishes only source availability, not a working browser-facing link; unresolved links still fail the online gate. Review the browser matrix and actual Attestara capture artifact before publishing. The three local product captures must use supported installed runtime with synthetic data. Do not substitute diagrams or generated screenshots. Account pinning and independent reviewer feedback require owner-side evidence.

Run `python -m unittest discover -s tests -p test_profile_quality_v42.py -v` and `python tools/profile_online_links.py --strict`. Keep V4.1 layout and V4.2.1 acceptance register intact.
