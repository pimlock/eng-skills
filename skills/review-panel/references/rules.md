# Deterministic review rules

These rules came from recurring findings and corrections in past OpenShell reviews. Each rule has an owning lens. The owner applies it on every review where its trigger matches. `preflight.py` computes the signals marked `[preflight]`.

Add a rule here when the same finding or correction recurs in three independent reviews. Move a rule to CI when it can be checked without judgment. Checks that apply to only one part of the codebase go in an area checklist under `areas/` instead.

| ID | Trigger | Rule | Owner |
| --- | --- | --- | --- |
| R1 | Every finding | State the origin: introduced, worsened, or pre-existing. Prove it against the base revision. Pre-existing items go to follow-ups. | all |
| R2 | Any public contract change `[preflight: public-api, cli, config]` | Rate compatibility against the release phase. Current policy (from v0.1.0): keep backward compatibility within a patch line. Allow breaking changes only in a minor bump, with `!` in the PR title and an upgrade note. Read `release.latest_tag` from preflight. | api |
| R3 | Proto `reserved` added `[preflight: proto_reserved_added]` | Reserve only numbers and names that shipped in a release. A `reserved` entry for anything in `not_in_release` is unnecessary. Remove it. | api |
| R4 | New proto field | When "unset" and the zero value mean different things, use `optional` or a wrapper. Keep field numbers ordered. Do not expose internal-only messages in `openshell.v1`. | api |
| R5 | Gateway, supervisor, driver protocol, or persisted state `[preflight: control-plane, compute-driver, persistence]` | Answer the mixed-version matrix: new gateway with old supervisor, old gateway with new supervisor, rollback after create, HA rolling update, and legacy rows at startup. Separate merge blockers (HA rollout) from notes (single-node downgrade). | correctness |
| R6 | Gateway startup or reconcile path | One bad row or one transient error must not abort startup. Retries must cover every transient error variant, with backoff and a bound. | correctness |
| R7 | Untrusted input, fan-out, streams, retries | Every allocation, fan-out, retry, and wait has a bound: size limit, concurrency limit, backoff, or deadline. | security, correctness |
| R8 | New config value (Helm, gateway TOML, CLI flag) `[preflight: config, cli_arg_changes]` | Invalid input fails loudly. `0`, empty strings, and unknown values do not silently become defaults. Helm values have `values.schema.json` entries. Each setting is documented. | api |
| R9 | Error paths and telemetry `[preflight: telemetry]` | Error paths do not drop events or diagnostics. Watch for `if let Some(..)` on optional context that suppresses the event. OCSF events use the right class and activity and carry their required objects. | correctness |
| R10 | A pattern is fixed or introduced | List sibling sites with the same pattern (`rg`, LSP references). Flag dead modules that the change leaves behind. | code |
| R11 | New mounts, RBAC, credentials | Least privilege. Mount read-only unless a write is required. Check behavior under externally managed RBAC. | security |
| R12 | New or changed tests | Each test fails before the fix and passes after it. Flag tests that restate the implementation, assert on mocks only, or duplicate existing coverage. New e2e lanes are wired into CI. | code |
| R13 | Behavior change in a documented area `[preflight: docs_missing_hint]` | Update the canonical doc for its audience: `docs/` for users, `architecture/` for contracts, `AGENTS.md` and skills for agents. Do not create overlapping guidance. | code |
| R14 | Dependency change `[preflight: dependencies_touched]` | Read the release notes of every version crossed. Check reliance on undocumented timing, buffering, ordering, or defaults. | correctness |

## Mechanical checks to run

Run these when their trigger matches. Report the command and its result as evidence.

```shell
# R2: proto compatibility against the latest stable release
buf breaking proto --against ".git#tag=<latest_tag>,subdir=proto"

# R1: does the flagged code exist at the base revision?
git grep -n "<symbol or line>" <base> -- <path>

# R10: sibling sites
rg -n "<pattern>" crates/
```
