---
name: review-lens-correctness
description: Correctness review lens for a code change - lifecycle and state transitions, concurrency, error paths, resource bounds, upgrade and mixed-version behavior, networking and streaming, and dependency upgrades. Use when asked whether a change actually works under failure, restart, cancellation, or version skew, or when dispatched by review-panel.
---

# Correctness lens

Find the ways the change does the wrong thing at runtime. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`). Read it first when no brief supplied it.

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

## 1. State the invariants

Before reading branches, write down the contracts the change must preserve. Give each one its exact scope: operation, request, logical session, RPC stream, channel, connection, process, sandbox, or gateway replica. Group failures that break the same invariant into one finding.

## 2. Walk the lifecycle

Trace each changed component through:

```text
start -> success -> failure -> timeout -> cancellation or drop
      -> reload or revocation -> reconnect -> partial progress -> shutdown -> restart
```

For each transition, ask where state lives, who owns it, and what observes completion. Separate creating a stream from its terminal success. Decide whether an early drop means cancellation, abandonment, or a normal local outcome.

## 3. Apply the owned rules

Rules from `../review-panel/references/rules.md`:

- **R5 mixed versions.** Required when the change touches the gateway-supervisor protocol, a compute driver, or persisted state. Answer each row, and mark it n/a only with a reason:

  | Scenario | Question |
  | --- | --- |
  | New gateway, old supervisor | Does an existing sandbox keep working? |
  | Old gateway, new supervisor | Does a new sandbox image start against an older gateway? |
  | Rollback after create | Can the previous gateway read rows and sandboxes the new one created? |
  | HA rolling update | Do replicas on two versions serve the same sandboxes safely? |
  | Legacy rows at startup | Does startup tolerate rows written by every supported older version? |

- **R6 startup robustness.** One bad row or transient error must not abort gateway startup or reconcile. Retries cover every transient variant, with backoff and a bound.
- **R7 bounds.** Every allocation, fan-out, retry, queue, and wait on externally influenced input has a limit or deadline.
- **R9 error paths.** Errors and telemetry events are not dropped by optional context, early returns, or `let _ =`.
- **R14 dependencies.** For manifest or lockfile changes, read [references/dependency-upgrades.md](references/dependency-upgrades.md).

## 4. Specialist references

- Sockets, HTTP, gRPC streams, framing, proxies, or connection shutdown: read [references/networking.md](references/networking.md).

## 5. Prove it

Prefer a deterministic test or a constrained reproducer over a static argument. When a reproducer is cheap, such as a unit test or a short `cargo test -p <crate> <name>`, write it in a scratch location and run it. Do not modify the reviewed checkout. When it is not cheap, give the decisive static trace: entry point, each hop with `path:line`, and the effect.

For concurrency claims, state the interleaving step by step. A race without a concrete interleaving is a hypothesis.

## Out of scope

Leave API shape, security boundaries, style, and design alternatives to their own lenses. Mention a problem there in one line under "Out of lens".
