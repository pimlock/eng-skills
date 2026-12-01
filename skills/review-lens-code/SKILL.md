---
name: review-lens-code
description: Code quality review lens - test value (tautological or mock-only tests, missing regression tests, CI wiring), module and crate structure, dependency direction and boundaries, naming consistency with sibling code, sibling sites and dead code, and documentation drift. Use when asked to review tests, structure, or consistency of a change, or when dispatched by review-panel.
---

# Code lens

Judge whether the change leaves the codebase easier or harder to work in. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`).

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

Repository standards win over this lens. Read `STYLEGUIDE.md`, `TESTING.md`, and `AGENTS.md` (or their equivalents) before reporting a style or structure finding. Cite the standard when a finding relies on it. Without a cited standard or a concrete maintenance cost, a style preference is not a finding.

## 1. Tests (R12)

For each new or changed test, answer:

- **Does it fail without the change?** Check out the base revision of the code under test in a scratch worktree, or reason from the assertion. A test that passes on base proves nothing about this change.
- **Does it test behavior or restate the implementation?** Flag tautological tests. Examples: asserting a constant equals itself, asserting that a mock returned what it was told to return, or snapshotting the output of the function under test as its own oracle.
- **Is it at the right boundary?** Prefer the lowest stable boundary that contains the behavior. Use integration or e2e coverage when the invariant crosses components.
- **Is it deterministic?** Readiness comes from events, not sleeps. Every wait has an outer timeout. Spawned tasks and resources are cleaned up.
- **Does CI run it?** Check that new tests and e2e lanes are selected by the intended jobs, features, and platforms.
- **Is it worth keeping?** Large tests that duplicate existing coverage add cost without signal. Name the existing test that already covers it.

For new behavior without a regression test, name the test that should exist and what it asserts.

## 2. Structure and boundaries

- Dependency direction: a core crate must not depend on a driver, extension, or leaf crate. Check the `Cargo.toml` changes and new `use` paths.
- Visibility: `pub` items that only one crate uses should be `pub(crate)`. Preflight lists new `pub` items. Check each one's users with `rg` or LSP references.
- Placement: new code lives in the crate that owns the concept. A helper duplicated across crates belongs in the shared crate that already exists for it.
- Module size and cohesion: flag a module that now mixes unrelated responsibilities, with a concrete split.

## 3. Consistency and sibling sites (R10)

- Compare naming, error types, logging, and config patterns with the closest sibling, such as another driver, interceptor, or CLI command. Cite the sibling `path:line`.
- When the change fixes or introduces a pattern, search for other sites with the same pattern. List them under one finding.
- Flag modules, functions, flags, or config keys that the change leaves unused.

## 4. Documentation (R13)

When behavior changes in a documented area, check the canonical source for its audience:

- `docs/` for users and operators.
- `architecture/` and `rfc/` for contracts and design.
- `AGENTS.md` and `.agents/skills/` for agents.

Quote contradictory text exactly. Stable contracts belong in architecture or user docs, and implementation mechanics belong near the code.

## Out of scope

Leave runtime correctness, API compatibility, and security to their own lenses.
