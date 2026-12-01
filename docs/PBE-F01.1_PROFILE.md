# PBE-F01.1 — Post-refresh quality acceptance

The prior quality gate tested 6e20624 while the automated profile refresh advanced main to e73c209. Deployment passed but there was no matching exact-head quality run. The quality workflow now also runs after a successful trusted main Update profile workflow, checks out the event SHA and runs the focused profile gate tests. Never use an untrusted workflow-run source ref. Scheduled and manual checks remain available. Source SHA must match current main before acceptance.

Prior run 46598360868: static, browser and Attestara capture passed; online 61 reachable, 0 confirmed missing, 9 inconclusive GitHub HTTP 503 (all nine raw-source probes reachable), one LinkedIn access restriction. Raw file availability is not browser link acceptance. Full approval remains false. Actual product screenshots must be visually inspected before publishing, account pins must be owner-verified, and independent reviewer feedback remains separate.
