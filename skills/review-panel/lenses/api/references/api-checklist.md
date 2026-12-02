# API shape checklist

Apply only the sections the change touches. Each item is a question; a "no" becomes a finding only with a concrete consumer scenario.

## Compatibility dimensions

| Dimension | Question |
| --- | --- |
| Wire | Can old and new peers decode each other's messages and negotiate capabilities? |
| Source | Do generated and curated SDK clients still compile, and do they stay idiomatic? |
| Behavioral | Did defaults, validation, errors, ordering, retries, lifecycle, or failure behavior change? |
| Persistence | Is a public type stored durably, and do old records still load? |
| Operational | Do config files, scripts, Helm values, probes, telemetry queries, or automation break? |
| Ecosystem | Are names or values consumed as strings, through reflection, docs, or extensions? |

Preserving a proto tag and type does not preserve generated accessors, JSON field names, descriptors, or reflection consumers. Regenerate and check every affected SDK.

## Schema

- No field-number or enum-value reuse. Reservations exist for removed released fields only (R3).
- Type, presence, `oneof`, repeated-vs-scalar, and default changes are deliberate and compatible.
- Names do not collide with keywords in a target SDK language.
- A shared request or response type does not couple operations that will need to evolve separately.
- Public, internal, admin, storage, and extension messages are separate when they need different stability promises.
- Time, duration, identity, naming, scope, and version counters use the same representation as existing messages.

## Domain model

- Mutual exclusion, presence, and precedence rules are encoded in the schema, not only in comments.
- One concept has one representation. Parallel maps or fields do not have to stay in sync by convention.
- A closed set is an enum. An intentionally extensible vocabulary is a documented string.
- A boolean that represents several intents, or is likely to gain states, is an enum.
- Implementation details, such as driver or runtime specifics, do not leak into public resources.
- Addressing and tenancy use the same identity and presence semantics as sibling resources.

## Service protocol

- Mutations are idempotent or have a deduplication story. Retries are safe.
- Errors use the right gRPC codes, structured details, and field violations. Clients can tell retryable from terminal.
- Pagination is complete: tokens, limits, and behavior under concurrent mutation.
- Streams define handshake, ordering, termination, lag, resumption, half-close, liveness, and version skew.
- Clients can observe asynchronous completion and failure reliably.
- Deadlines and cancellation propagate to downstream calls.
- Capability negotiation uses feature flags, not version comparisons, when behavior is optional. Plan the removal version.

## Tests that prove the contract

- Old and new serialization, and old persisted records.
- Generated-client compilation and SDK parity.
- Handler behavior matches schema comments.
- Defaults, validation failures, and migration behavior.
- CI enforcement for mechanically detectable rules, such as `buf breaking` and schema checks.
