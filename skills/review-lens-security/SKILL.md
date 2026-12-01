---
name: review-lens-security
description: Security review lens for a code change - trust boundaries, sandbox escape, supervisor impersonation, policy bypass, credential exposure, authn and authz before dispatch, least privilege on mounts and RBAC, and resource exhaustion from untrusted input. Use when a change touches sandbox, supervisor, policy, providers, auth, TLS, mounts, network egress, or untrusted input, or when dispatched by review-panel.
---

# Security lens

Ask one question: can an attacker do more after this change than policy and platform intent allow? Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`). A security finding states the attack path, including the attacker's starting position, each step, and what they gain.

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

## Attacker models

Start from the most relevant one:

1. Code already running inside the sandbox as the sandbox user. This is the primary model.
2. A malicious or buggy client calling gateway APIs with valid but low-privilege credentials.
3. A stale or compromised supervisor session.
4. A developer mistake that leaks secrets, weakens policy, or widens a trusted path.

## Method

1. **Map the boundary.** For each changed path, state what was trusted before and after, which process, user, socket, file, header, or RPC carries that trust, and whether the kernel, the runtime, or only convention enforces it.
2. **Trace the evidence chain:**

   ```text
   source -> validation -> normalization -> propagation -> authority decision -> effect -> persistence or revocation
   ```

3. **Try to break it.** Look for alternate paths, such as another binary, protocol, transport, or direct IP. Look for normalization mismatches in paths, DNS, and headers. Look for replayable or observable identifiers, reload races, and fallback or reconnect paths that skip enforcement.
4. **Check authentication and authorization before dispatch** for every network entry point, including unimplemented and unsupported methods. Build a negative matrix from the real trust material: malformed, expired, replaced, wrong audience, wrong issuer, and missing.
5. **Check least privilege (R11).** Mounts are read-only unless a write is required. New RBAC rules, capabilities, groups, devices, and sockets are explicit grants with a reason. Check behavior under externally managed RBAC.
6. **Check bounds on untrusted input (R7).** Size limits, fan-out limits, deadlines, and backoff.

## OpenShell checklist

In an OpenShell checkout, read `.agents/skills/review-security-changes/checklist.md`. It covers the sandbox and supervisor boundary, SSH and relay, providers and secrets, network and policy enforcement, filesystem and process policy, inference routing, and bootstrap trust. Apply the sections the change touches.

## Calibrate

- Separate kernel-enforced properties, runtime limits, conventions, and defense in depth. A label or numeric threshold alone is not a boundary.
- Do not impose multi-tenant controls on single-user code unless the change widens a boundary that matters in the current model.
- Recommend added complexity only when it strengthens an enforced boundary.
- A security-sensitive change with only happy-path tests is a finding. Name the negative test that should exist.

## Live probes

When the verify lens runs, it executes the probes you list. End your report with `Probes:`, at most five commands or steps that would demonstrate or rule out your top findings against a live gateway and sandbox. Write them as concrete `openshell` invocations or in-sandbox commands.
