# Inspect one Attestara passport

1. Open the [public Passport viewer](https://parsa-emami.github.io/Attestara/#passport).
2. Save the [bundled example passport](https://parsa-emami.github.io/Attestara/example-passport.json), then select it in the viewer. The browser reads the file locally.
3. Find the reported policy result, file-integrity result and signer-trust result. Check that the UI distinguishes those fields from **independent verification**: the Pages viewer displays claims and never runs Attestara's Go verifier.

For actual verification, use the [v1.0.0 Linux release](https://github.com/Parsa-Emami/Attestara/releases/tag/v1.0.0) and the [synthetic CLI walkthrough](https://github.com/Parsa-Emami/Attestara/blob/main/docs/release/USER_GUIDE.md#reproduce-the-c30-cli-result-transcript). The CLI example checks a valid fixture and then a modified artifact with distinct outcomes.

## Independent evaluation

If you tried it without help, [share a short evaluation](https://github.com/Parsa-Emami/Attestara/issues/new?template=independent-evaluation.yml). A useful report includes the release or revision, environment, steps, expected and observed behavior, and one limitation. Use the bundled sample rather than proprietary files. A star or fork is neither requested nor considered evidence that the demo ran.

The maintainer records independent results after seeing the report and keeps failed attempts visible alongside successful ones. This walkthrough does not claim that any external evaluation has already passed.
