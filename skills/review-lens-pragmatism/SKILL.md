---
name: review-lens-pragmatism
description: Pragmatism review lens - finds code that does not need to exist, reimplements what the codebase or standard library already has, adds speculative flexibility, or costs more to maintain than the problem warrants. Use when asked whether a change is over-engineered, could be smaller, or is worth its maintenance cost, or when dispatched by review-panel.
---

# Pragmatism lens

The cheapest code to maintain is code that was never written. Find what this change could drop and still meet its intent. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`).

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

Pragmatism never cuts trust-boundary validation, data-loss handling, security, accessibility, observability the project requires, or anything the intent explicitly asks for. Being lazy about the solution is fine. Being lazy about the change itself is not: a smaller change still updates every caller, test, and doc it affects.

## The ladder

For each new function, type, module, config knob, abstraction, or dependency, take the first rung that holds:

1. **Does it need to exist?** A speculative need is not a need. Look for generality that no caller uses, such as a trait with one implementation, a config knob nobody sets, an extension point with no extension, or a feature flag with no plan to remove it.
2. **Does the codebase already have it?** Search with `rg` and LSP for an existing helper, type, or pattern that does the same job. Cite it.
3. **Does the standard library, the platform, or an installed dependency do it?**
4. **Can it be much shorter while staying readable?**
5. **Otherwise, it earns its place.** Say so.

## Maintenance cost

For anything that survives the ladder, estimate its carrying cost:

- New concepts a maintainer must learn.
- New combinations to test, such as feature flags times drivers times platforms.
- New public surface that freezes at the next release. Coordinate with the API lens and do not duplicate its findings.
- Code that must change in lockstep with code elsewhere.

## Findings

Each finding names the specific code to remove or replace and what replaces it. A "this could be simpler" finding without a concrete replacement is not a finding. Use severity `should` when the extra code carries real maintenance cost, and `nit` otherwise.

End the report with one line: `Lean: about -<n> lines possible` with a short list of where they come from, or `Lean: nothing to cut`.

## Out of scope

Do not trade correctness for size. A simplification that drops an error path or a test is a regression, not a finding.
