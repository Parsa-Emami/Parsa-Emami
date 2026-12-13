# Security policy

This repository contains Parsa Emami's public profile and a static GitHub Pages mirror. It does not run the featured projects or host their private data. To report an issue in a featured project, use that project's own security policy.

If GitHub offers **Report a vulnerability** in this repository's [Security tab](https://github.com/Parsa-Emami/Parsa-Emami/security), use it for nonpublic findings. Otherwise use the maintainer's contact route on the [official site](https://parsaaemm.dev/). State the affected commit or public URL, impact, and minimal redacted reproduction. Please do not open a public issue with details of an unresolved vulnerability, personal data, tokens or passwords.

## Verification boundaries

- Workflows from pull requests run without deploy rights. The Pages deployment job consumes the reviewed static package without a source checkout. [Build and smoke-check design](docs/testing-and-security-v7.md).
- `published-build.json` identifies the deployed source and file hashes. It is a delivery integrity aid, not a signature, an SBOM or a separate supply-chain attestation.
- This repository has no binary release channel. Do not infer endorsement or release publisher trust from a pin on the public profile.
