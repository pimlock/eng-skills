---
name: review-lens-api
description: API review lens for OpenShell and similar projects - compatibility, contract correctness, data-model quality, protocol behavior, SDK and CLI parity, configuration schemas, and release-phase rules. Use when a change touches protobuf or gRPC, SDK APIs, CLI commands or output, Helm values or gateway config, extension protocols, HTTP endpoints, or event formats, or when dispatched by review-panel.
---

# API lens

Review changed contracts from the consumer's perspective. Find compatibility failures and contract-to-implementation mismatches. A stylistic deviation is not a finding unless the project adopted the standard it violates. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`).

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

## 1. Know the release phase (R2)

Read `release.latest_tag` from the preflight, or run `git describe --tags --abbrev=0 --match 'v[0-9]*' --exclude '*-*' <base>`.

- A surface that shipped in that tag needs backward compatibility within the patch line. A break is acceptable only in a minor bump, with `!` in the PR title and an upgrade note.
- A surface added after that tag is still in its cleanup window. Changing it freely is fine. Getting its shape right now is the priority, because the next release freezes it.

Rate every compatibility finding against this phase. Do not report a break of an unreleased surface as a compatibility issue.

## 2. Inventory the affected contracts

List every changed surface that consumers depend on: gRPC services and messages, SDKs (Rust, Python, Go, TypeScript), CLI commands, flags, output and exit codes, gateway TOML, policy YAML, Helm values, provider profiles, driver, interceptor and middleware protocols, HTTP endpoints, metrics, OCSF events, and persisted forms of public types.

For each surface, record its consumers, its release status from step 1, and whether names are referenced as strings. Method names, enum spellings, and config keys are contracts when consumers reference them as strings.

## 3. Check the mechanical rules

- **Proto compatibility:** when proto changed against a release, run `buf breaking proto --against ".git#tag=<latest_tag>,subdir=proto"` and report its result as evidence.
- **R3 reserved:** for each preflight `proto_reserved_added` entry, items in `not_in_release` never shipped. Recommend removing those reservations.
- **R4 presence:** a new scalar field where unset and zero mean different things needs `optional` or a wrapper. Keep field numbers in order. Keep internal-only messages out of `openshell.v1`.
- **R8 config:** invalid values fail loudly. `0`, empty strings, and unknown enum strings never silently become defaults. New Helm values need `values.schema.json` entries, and every new setting needs documentation.

## 4. Trace contract to behavior

For each material change, follow the path:

```text
declaration -> generated types -> validation and handler -> persistence or downstream protocol
            -> SDK and CLI exposure -> docs and tests
```

Look for:

- Comments that disagree with the implementation.
- Variants or states that no producer emits.
- Handler failure modes the response type cannot express.
- Public messages reused as storage records.
- SDKs that expose different subsets or semantics.
- Validation that runs after a side effect.

## 5. Judge the shape

Read [references/api-checklist.md](references/api-checklist.md) for the schema, domain-model, and service-protocol checks. Apply only the sections the change touches.

Before suggesting a new abstraction or shared type, list the likely ways each consumer will diverge and the compatibility cost of each. Prefer extending an existing pattern in the repository over introducing a new one.

Use standards to confirm findings, not to create them. Apply this precedence:

1. Verified behavior.
2. The project's compatibility policy and architecture decisions.
3. Repository idioms.
4. Protobuf and gRPC guarantees.
5. Adopted external guidance, such as Google AIPs.
6. Reviewer preference.

## 6. Extra output

After the findings, add the affected contract matrix:

| Surface | Consumers | Released in | Change | Compatibility impact |
| --- | --- | --- | --- | --- |

List decisions that need an owner, for example stability classification or product policy, under "Decisions required".

## Out of scope

Security boundaries of the API, such as authz annotations and redaction, belong to the security lens. Mention them in one line under "Out of lens" when you see them.
