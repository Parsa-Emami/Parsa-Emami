# V7 code quality standard (days 36–40)

Use this standard for new and touched code. A green check is evidence for its actual source SHA and scope, not a claim that legacy code, a whole product, or production has been independently accepted. “Not applicable” needs a reason in the PR.

| ID | Review question | Evidence to retain |
| --- | --- | --- |
| CQ-01 | Do names describe intent and units? | Example at the main entry point. |
| CQ-02 | Was unused code removed safely? | Reference search, coverage of dynamic entry points and one focused removal. |
| CQ-03 | Is duplicate policy or behavior consolidated? | One authoritative rule plus a cross-caller regression. Don't abstract coincidental similarity. |
| CQ-04 | Does each module have a clear responsibility? | Call direction and boundary in code or architecture note. |
| CQ-05 | Are expected errors, infrastructure faults and contract failures distinguishable? | One observable test per affected class; no secrets in logs. |
| CQ-06 | Are inputs validated where trust changes? | Accepted valid input and rejected malformed/mismatched input. |
| CQ-07 | Is the internal contract explicit? | Schema or type plus runtime verification when crossing an untyped boundary. |
| CQ-08 | Does the type system help callers express valid states? | Strict check or compiler output on touched code; explain the untyped edge. |
| CQ-09 | Does static analysis cover the relevant change? | Tool, version, command and the exact changed scope. |
| CQ-10 | Is formatting/lint reproducible? | Pinned dev tool, check mode and scope without mass formatting churn. |
| CQ-11 | Is the dependency direction acyclic where required? | Static import/architecture check and its blind spots. |
| CQ-12 | Is tricky behavior documented near its contract? | Decision or user guide with an actual code or test link. |
| CQ-13 | Is unfinished work visible? | Owner, next decision, verification method, and blocker. |
| CQ-14 | Does the supported compatibility matrix still pass? | Runtime, OS/engine, exact SHA and skipped rows. |
| CQ-15 | Does the refactor preserve public behavior? | Before/after contract or generated output comparison. |
| CQ-16 | Are dependencies reproducibly resolved? | Lockfile diff; new tool separated from runtime where possible. |
| CQ-17 | Is a representative failure path asserted? | Observed error and proof that it is not counted as success. |
| CQ-18 | Did an independent reviewer verify the risky parts? | A real non-author review and disposition, or **pending**. CI is not this review. |

## Apply it to the actual stack

- **Demian (Laravel and JavaScript):** start in `demian/`. Use the locked Composer and npm installs in a disposable checkout, then `composer test` and `npm run test:ci`. Use `vendor/bin/pint --test` on the touched PHP files. Select the existing browser/mobile validation relevant to a UI change. Distinguish PHP/API tests, Pages practice, staging acceptance and real device QA; never run a production exercise to prove a code-quality checkbox.
- **Attestara (Go and TypeScript):** use the pinned toolchain in the [installation guide](https://github.com/Parsa-Emami/Attestara/blob/main/docs/engineering/CLONE_TO_RUN.md). Run `go test ./...`, `go vet ./...`, check `gofmt -l` on edited Go files, and use `npm run check` for build/typecheck/tests. Add the browser or package gate only when the touched path warrants it. Do not conflate a test fixture's trust store with publish authority.
- **Backend Failure Atlas (Python):** `uv sync --locked`, `uv run --locked pytest -q`, `uv run --locked bfa verify`, and the [repository's evidence-boundary checks](https://github.com/Parsa-Emami/backend-failure-atlas/blob/3ae05137e1df067873e6870f0c3f96128451c7f2/docs/CODE_QUALITY.md). Report the portable result separately from the optional real PostgreSQL/Redis tests. A modeled broker result does not certify a real broker.

## Acceptance and rollout

On changing a shared contract, test a success path, a rejected failure, and compatibility with the documented caller before merging. Prefer work small enough that an independent reviewer can reproduce it without secrets, prod access or hidden setup. For a short refactor, preserve the before/after fixture result and tag any intentionally changed contract. Do not tick unrun rows retroactively.

Prioritize debt by failure impact: a mismatched evidence pair or tenant boundary comes before a global reformat. Repo-wide style cleanup, dynamic dependency analysis and independent cross-device acceptance remain separate work where not demonstrated. If a reviewer is not available, record “pending” and don't substitute author self-review for CQ-18.
