# E2E, testkit, conformance, and tmachine

Applies to changes under `tests/testkit/`, `tests/suites/`, `tests/support/`, `tests/tmachine/`, `tests/runner/`, `e2e/`, the E2E workflows, and `TESTING.md`. Read `TESTING.md` and `tests/testkit/README.md` first; they are the standards these items assume.

## Reuse and structure

- **Use the testkit helper, not a local copy** `[code]`. Before accepting a helper in a suite file, search testkit and the other suites for the same thing. Known helpers: `cx.python_sandbox(suffix, policy)` (chain `.providers(..)`, `.create_ready()`), `Sandbox::env_var`, `Sandbox::run_python` (already fails on a nonzero exit, so a following `.success()` is redundant), `testkit::is_placeholder_for` and `PLACEHOLDER_PREFIX`, `testkit::Profile` and `Credential` instead of profile YAML built with `format!`. When a suite needs a helper that two suites share, it belongs in testkit. List every copy under one finding (R10). (#5624)
- **Testkit additions are documented and tested** `[code]`. A new public testkit item has a doc comment saying what it does and fails on. Pure helpers, such as profile setters and placeholder parsing, get a unit test in testkit. Mirror the product's format exactly; cite the `openshell-core` function a parser matches. (#5624)

## Isolation and cleanup

- **Test-owned names only** `[correctness]`. Providers, profiles, workspaces, and sandboxes use `cx.name(..)` IDs. Importing a built-in profile (for example `providers/claude-code.yaml`) under its real ID makes cleanup delete an operator's profile on a shared gateway, and a killed run leaks it. Accept a built-in ID only when the product keys on it, and say so in a comment. (#5624)
- **Cleanup of a sandbox that never became ready** `[correctness]`. A test that creates with `.create()` and never waits leaves cleanup to delete a provisioning sandbox. On some drivers that is slow (about 50s on rootless Podman). Prefer `.create_ready()` unless the test is about the provisioning phase. (#5624)

## Assertions

- **Assert the exact outcome** `[code]`. Error checks accept only the expected codes, such as `EACCES` or `EPERM` for a Landlock refusal, not any errno or a catch-all `ERROR:` prefix. gRPC checks match a `GrpcCode`, plus the message when the message is the contract. (#5624)
- **Cross-driver contracts only in conformance** `[correctness]`. Conformance runs on every driver lane (Docker, Podman rootful and rootless, Kubernetes, VM). An assertion that holds only on some drivers belongs in a feature or driver suite. A known example: the exec user, which Kubernetes and VM pick through driver configuration. (#5624)

## CI wiring and coverage

- **New suites run where intended** `[code]`. A new feature suite needs a row in `.github/workflows/e2e-suites.yml` for each environment it targets. Do not add rows to the legacy Docker E2E workflow or mise tasks that use `e2e/with-docker-gateway.sh` or `e2e/rust`; both are being retired. For conformance, check that `tasks/scripts/check-conformance-program.sh` still lists the same tests as nextest. (#5624)
- **Check lane timings, not just results** `[verify]`. Download the `e2e-results-*` artifacts (`junit.xml`) for the run and compare a new test's time across lanes. A test much slower on one lane usually points at a driver behavior or a missing readiness wait. (#5624)
- **Coverage claims hold up** `[code]`. When a PR removes tests and says they are covered elsewhere, open each cited test. Coverage in a suite that is being deleted (`e2e/rust`, `e2e/python`) or in another repository pinned to an old core release (sdk-python's `tests/e2e`) does not count. Uncovered cases need a port or a tracking issue before merge. (#5624)

## Docs

- **Suite docs stay in step** `[code]`. A new conformance module gets a row in `tests/suites/conformance/README.md`. If it starts host servers, add it to that README's `host.openshell.internal` paragraph. A new feature suite gets a `TESTING.md` section with its `openshell-test-runner` command. (#5624)

## Running it locally

- **Isolate the gateway selection** `[verify]`. mise reads `mise.local.toml` from parent directories, so a review environment's `OPENSHELL_GATEWAY` pin in the main checkout also applies in worktrees under `.claude/worktrees/`. The mise shims for `cargo` then inject it into `e2e/with-docker-gateway.sh` runs, and every test fails with "no metadata found for gateway". Run the wrapper with the mise shims off `PATH`, `MISE_DISABLE=1`, and `OPENSHELL_GATEWAY` unset. (#5624)
