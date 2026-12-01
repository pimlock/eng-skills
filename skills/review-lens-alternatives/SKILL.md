---
name: review-lens-alternatives
description: Design alternatives review lens - proposes two or three materially different ways to solve the same problem, including doing nothing, and compares them with the chosen approach on correctness, compatibility, maintenance cost, and rollout risk. Use when asked "is this the right approach", "what else could we do", or when dispatched by review-panel for a high-risk change, a new abstraction, or a new protocol.
---

# Alternatives lens

Decide whether the chosen design is the right one, by comparing it with real alternatives. This lens reviews the approach, not the lines. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`), plus the comparison below.

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

## 1. Restate the problem

Write the problem in one or two sentences, without reference to the solution. Name the constraints that come from the issue, the RFC, or the architecture docs, not from the implementation. If the problem statement is unclear or the PR solves a different problem than the issue, report that first.

## 2. Find the alternatives

Produce two or three alternatives that differ in kind, not in detail. Draw from:

- **Do nothing or defer.** What happens if this does not merge? Always include this option.
- **Prior art in the repository.** How do sibling components solve the same problem? Cite `path:line`.
- **Prior art outside.** How do comparable systems solve it, such as Kubernetes controllers, Envoy, gRPC ecosystem patterns, or OCI tooling? Cite a source.
- **Different layer.** Solve it in the client instead of the server, in config instead of code, at build time instead of runtime, or the reverse.
- **Smaller scope.** Ship the core now and the rest after real use.

Discard alternatives that violate a hard constraint, with the constraint named.

## 3. Compare

| | Chosen | A | B | Do nothing |
| --- | --- | --- | --- | --- |
| Solves the stated problem | | | | |
| Compatibility and released-surface cost | | | | |
| Maintenance cost | | | | |
| Rollout and migration risk | | | | |
| Effort to switch from the current PR | | | | |

Fill each cell with a few words grounded in evidence, not a score.

## 4. Recommend

Recommend one option and say what would change the recommendation. When the chosen design wins, say so plainly. Confirming a good design is a valid outcome. Report a finding only when an alternative is clearly better on a dimension that matters for this change. Use `blocker` only when the chosen design would freeze a public contract that an alternative avoids.
