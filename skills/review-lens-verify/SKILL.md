---
name: review-lens-verify
description: Live verification lens for OpenShell changes - builds the change, runs a real gateway and CLI from the worktree, then tries to break it for correctness, UX and consistency, security, and performance, and leaves the environment running for the user. Use when asked to verify, live test, try, or break a change, or when dispatched by review-panel.
---

# Verify lens

Prove what the change does by running it, not by reading it. Then try to break it. Static lenses reason about the code. This lens produces observed evidence. Report in the shape of the review-panel findings contract (`../review-panel/references/findings-contract.md`). Every claim cites a command and its output.

When the brief lists area checklists, read them first. Apply the items tagged with this lens alongside the sections below, and cite the item when a finding relies on it.

Proof standard: evidence you observed in this run, against a binary built from the reviewed head. Green unit tests and mocked runs are not proof that the user path works.

## Phases

This lens runs in two phases, because setup can take a long time and the user decides whether it is worth it.

### Phase 1: plan (always, read-only, under 2 minutes)

1. Confirm that the worktree is at the reviewed head: `git -C <worktree> rev-parse HEAD`.
2. Read the diff and pick the journeys to verify. Use the feature map when it exists, and read only the files for the affected features. Look in the worktree first, then in the main checkout, because the map may be untracked:

   ```shell
   main="$(dirname "$(git -C <worktree> rev-parse --path-format=absolute --git-common-dir)")"
   ls <worktree>/.agents/skills/verify-openshell/features "$main/.agents/skills/verify-openshell/features" "$main/.cursor/skills/verify-openshell/features" 2>/dev/null
   ```

   Without a map, derive the journeys from the PR description, the linked issue, and the CLI help.
3. Run the environment check. `--base` makes it recommend whether images need a rebuild:

   ```shell
   uv run --no-project python <skill-dir>/scripts/review_env.py --worktree <worktree> plan --base <base-sha>
   ```

4. Return the plan to the lead and stop. Keep it under 200 words:

   ```markdown
   ## Verify plan
   Tier: cheap | standard | expensive
   Setup estimate: <from plan, plus any extra builds>
   Journeys: <numbered, one line each: persona, action, expected result>
   Break attempts: <numbered, one line each>
   Security probes: <count, and where they come from>
   Benchmark: <what, base vs head or head only>
   Needs: <missing prerequisites, or none>
   Cheaper alternative: <for example targeted cargo tests only, and what it would not prove>
   ```

Tiers:

- **Cheap:** under about 5 minutes, no gateway. Examples: targeted `cargo test`, CLI-only commands, or local registration journeys. The lead may continue without asking.
- **Standard:** a Docker gateway from this worktree, about 10-45 minutes for the first setup. The lead asks the user.
- **Expensive:** Kubernetes, HA, VM, e2e lanes, load tests, or a mixed-version setup with two builds. The lead asks the user and states what CI already covers.

### Phase 2: run (after the lead says go)

1. **Set up.** Run `review_env.py up`. Add `--rebuild-images` when `plan` recommends it, so sandboxes run the reviewed supervisor code. `up` finishes only after a smoke check: it creates a throwaway sandbox, runs a command in it, and deletes it. Doctor rule: run `review_env.py status --smoke` after anything surprising, and before you blame the change.
   Create the demo sandbox from an image that has common tools. The default image has no curl, Python, or npm:

   ```shell
   openshell sandbox create --name review-demo --from ghcr.io/nvidia/openshell-community/sandboxes/base:latest --policy <skill-dir>/assets/base-policy.yaml --detach
   ```

   Use `--detach` for any sandbox that should stay running. `create -- <command>` leaves the sandbox in phase Completed.
2. **Correctness.** Drive each planned journey through the real CLI, as the persona would. Check side effects with a second read, such as `sandbox get`, a file on disk, a log line, or a database row. Do not trust the command's own success message alone.
3. **Break it.** Run the break attempts from [references/break-it.md](references/break-it.md) that apply to the change.
4. **Fit and UX.** Compare the new behavior with its closest sibling command or flow. Check help text, error messages, exit codes, `--output json` shape, naming, and what a user sees on failure. Each inconsistency cites the sibling's output.
5. **Security.** Run the probes the lead forwarded from the security lens. Then run the matching probes from [references/security-probes.md](references/security-probes.md). Report each probe as blocked as expected, allowed (a finding), or inconclusive.
6. **Performance.** Run the simple benchmark from [references/benchmark.md](references/benchmark.md) that fits the change.
7. **Leave it running.** Do not run `down`. The user gets a working environment, described in `<worktree>/.cache/review-env/USAGE.md`. Delete only sandboxes and resources that would confuse the user, such as half-created ones from failed break attempts. Keep one healthy sandbox named `review-demo` when the change involves sandboxes.

## Environment contract

`review_env.py` gives each worktree its own:

- Gateway name, port, sandbox namespace, and state directory.
- Image tags `openshell/supervisor:review-<slug>` and `openshell/sandbox:review-<slug>`, so parallel reviews do not overwrite each other's `:dev` images.
- `mise.local.toml` (gitignored). It sets `OPENSHELL_GATEWAY`, so `openshell` inside the worktree is the worktree's own CLI (`scripts/bin/openshell`, rebuilt on change) and targets the worktree's gateway. The user's selected gateway is not affected. mise also reads `mise.local.toml` from parent directories, so the pin applies to every worktree nested under that checkout (for example `.claude/worktrees/*`). Write it only in a dedicated review worktree, never in the user's main checkout, and remove it during teardown.
- A shared sccache from the main checkout, so a fresh worktree does not start with a cold build.

- On macOS, a gRPC endpoint through `host.docker.internal`, because Docker Desktop supervisors cannot reach the host through `127.0.0.1`.

Always pass `--gateway <name>` or run inside the worktree. Never touch a gateway, sandbox, or container that this environment did not create. Do not pull or run extra images on the host, such as a curl container to test reachability. Run probes inside a sandbox, or ask the lead first. `review_env.py down` removes everything it created except the evidence. Only the user runs `down`, or the lead at the user's request.

## Evidence

Save each command, its stdout, its stderr, and its exit code under `<worktree>/.cache/review-env/evidence/<step>-<n>.txt`. Use only synthetic data. Never use real credentials or tokens. Write the report to the review directory as `verify.md`.

## Report

Use the findings contract with these sections after the findings:

```markdown
Verified: <journey - result - evidence file>
Broke: <attempt - what happened>
Security probes: <probe - blocked | allowed | inconclusive>
Benchmark: <metric - base vs head - n runs>
Not verified: <journey or probe - reason>
Live environment: gateway <name> on port <port>; cd <worktree> and run `openshell status`; usage notes in .cache/review-env/USAGE.md
```

A failed setup is a result, not a reason to fall back silently. Report the failing command, the log tail, and the cheaper verification that ran instead.
