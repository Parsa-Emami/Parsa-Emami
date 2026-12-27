# Inspect one Attestara passport

Open the [Passport viewer](https://parsa-emami.github.io/Attestara/#passport) and choose **Load example**. No installation is needed. If the button is missing, save the [synthetic passport](https://parsa-emami.github.io/Attestara/example-passport.json) and open it with **Choose passport file**.

Compare what you see with the expected values for this example.

| Viewer field | Expected value |
| --- | --- |
| Reported policy | `pass` |
| Byte integrity | Not checked |
| Signer trust | Not checked |
| Viewer assessment | Unverified |

The passport reports a policy decision. The browser displays it without checking the release files or the signer. To try those checks locally, see the [synthetic CLI walkthrough](https://github.com/Parsa-Emami/Attestara/blob/main/docs/release/USER_GUIDE.md#reproduce-the-c30-cli-result-transcript) or the [v1.0.0 Linux release](https://github.com/Parsa-Emami/Attestara/releases/tag/v1.0.0).

## Independent evaluation

If you want to [report your experience](https://github.com/Parsa-Emami/Attestara/issues/new?template=independent-evaluation.yml), the form asks for the exact version of the viewer. The sample’s **Source revision** (`synthetic-c14-1`) identifies the fictional release.

1. Open [Viewer build](https://parsa-emami.github.io/Attestara/version.json) from the footer in a new tab. Compare `viewer_build` with the ID in the footer.
2. If they differ, refresh both tabs and repeat the walkthrough. If they still differ, skip the form until you can confirm the build.
3. When they match, copy the full 40-character `source_commit` into **Exact source commit**.
4. Include your browser version, operating system, steps and actual observations, including where you got stuck. If you used only the viewer, mark the CLI as untested. Describe your relationship to the project and select the outcome that fits your experience.

The report is public. Use only the synthetic example and omit personal details, credentials and private files. [Report security concerns privately](https://github.com/Parsa-Emami/Attestara/security/policy).
