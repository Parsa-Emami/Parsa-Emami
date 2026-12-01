# Executive Engineering Identity V4

## Intent

A compact recruiter-first identity, followed by public product proof and technical depth. The visual vocabulary combines editorial typography, a restrained engineering palette and original conceptual product illustrations. GitSkins is inspiration only; no paid template assets or exported code are copied.

## Design and delivery

- The twelve requested sections are represented by the identity hero and eleven ordered Markdown headings.
- Every important claim is selectable Markdown; SVG artwork is complementary, with accessible titles/descriptions and light/dark desktop/mobile variants.
- The curated project cards show six public repositories. Architecture flows are conceptual summaries rather than screenshots. Scope and release limitations remain explicit.
- The observatory uses official GitHub workflow badges for named workflows. A passing Scorecard workflow is not a score or independent security assessment.
- Career history uses the public profile source. No revenue, performance improvement, external adoption, client identities, or independent review claims are invented.
- Existing canonical website source and historical attributed Seyi artwork are preserved.

## Sources and upkeep

- [GitHub: profile for job search](https://docs.github.com/en/account-and-profile/tutorials/using-your-github-profile-to-enhance-your-resume)
- [GitHub: Markdown and theme-aware images](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github)
- [GitSkins: Recruiter-ready](https://www.gitskins.com/templates/recruiter)
- [GitSkins: template catalog](https://www.gitskins.com/templates)

Edit `data/readme.json` for curation, exact release tags and named workflows; verify against repository releases and workflow paths before changing. Experience and technical writing come from `data/profile.json`. Layout resides in `scripts/templates/executive-readme.md`; the renderer is `scripts/executive_readme.py`. Artwork lives in `assets/engineering-identity-v4/`. Keep visual project names synchronized with the curation. No third-party badge service is required.

## Acceptance

Run the normal build, Python tests, link checker and Node theme tests. Verify the generated README is unchanged after rebuilding. Open the actual GitHub profile on desktop and mobile in both themes, and confirm every link. Owner UI actions: pin the same six repositories and verify public visibility. Recruiter feedback and quantified outcomes remain separate acceptance items; the design is not a guarantee of hiring outcomes.

Rollback: revert the V4 implementation commit; previous V3 assets and renderer remain intact.
