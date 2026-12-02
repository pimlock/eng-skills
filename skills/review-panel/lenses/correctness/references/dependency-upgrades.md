# Dependency upgrade review

Use this reference for manifest, lockfile, toolchain, action, base-image, or generated dependency updates.

## Establish the complete delta

Inspect every release between the old and new versions. The behavior change may come from an intermediate release rather than the version named in the change. Include transitive packages whose versions or enabled features move.

Classify relevant upstream changes as API, wire behavior, scheduling, resource limits, cancellation, security hardening, defaults, platform support, or build behavior. Read the upstream patch or regression test when release notes do not define the semantics precisely.

## Check project assumptions

Search project code and tests for assumptions affected by the upstream delta. Pay particular attention to behavior that was previously accidental:

- task scheduling or flush timing;
- iteration and selection order;
- buffered data surviving cancellation or drop;
- implicit defaults and feature unification;
- tolerated malformed input;
- cleanup that depends on destructor order.

Decide whether the dependency introduced a defect or exposed a latent project bug. Do not recommend a downgrade merely because the older behavior hid an invalid assumption.

## Verify the boundary

When practical, test the last known-good version, each intermediate version, and the proposed version with the smallest reproducer. A version bisection is stronger evidence than repeated full-suite runs.

Test cold-cache and warm-cache behavior separately when reviewing CI duration. Bound jobs and potentially hanging tests, but report timeouts as containment, not root-cause fixes.
