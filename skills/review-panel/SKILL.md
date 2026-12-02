---
name: review-panel
description: Review a pull request, branch, or commit range by assessing its risk, choosing review lenses, and running one subagent per lens, including optional live verification. Name one lens, such as "security" or "api", to review a single aspect.
disable-model-invocation: true
---

# Review panel

The lead (you) understands the change, rates its risk, picks lenses, and dispatches one subagent per lens. The lead then judges the findings and writes one report. Each lens lives in `lenses/<lens>/LENS.md`. The lead does not read lens files; each subagent reads its own.

When the user names one lens, follow [Single lens](#single-lens) instead of steps 2-7.

All findings follow [references/findings-contract.md](references/findings-contract.md). Recurring checks live in [references/rules.md](references/rules.md). Checks for one part of the codebase live in area checklists under [references/areas/](references/areas/README.md).

## 1. Pin the target

Run the preflight from the repository root. It resolves base and head, computes the diff command, and collects deterministic signals:

```shell
uv run --no-project python <skill-dir>/scripts/preflight.py --pr <n>
uv run --no-project python <skill-dir>/scripts/preflight.py --base origin/main --head <ref>
uv run --no-project python <skill-dir>/scripts/preflight.py --include-worktree
```

Stop here if the diff is empty or the ref does not resolve. For a PR, also read the description, linked issues, and unresolved review threads with `gh`. For a follow-up review, list the earlier findings and their dispositions. Then review only the author's new changes and what those changes newly reach.

Create the review directory `<git-common-dir>/review-panel/<pr-or-branch>-<short-head>/`. Save the preflight output there as `preflight.json`.

When the head is not checked out anywhere, create a detached worktree at the head, next to the main checkout: `git worktree add --detach ../<repo>-review-<pr-or-branch> <head>`. Lenses read from it, and the verify lens builds and runs it. Never switch the branch of the user's checkout.

Completion: base, head, diff command, intent, worktree, and review directory are known.

## 2. Understand the change

Read the PR description, the file list, and the central files of the diff. Write the change summary for the user:

- What behavior changes, for which persona, in 2-4 sentences.
- The mechanism in one short paragraph.
- One concrete example: an actor, a command or request, and the new result.

Read the full diff only for a small change. For a large change, the lenses read it.

## 3. Rate the risk

Rate each factor. Each level needs a one-line reason grounded in preflight signals or the code.

| Factor | Low | Medium | High |
| --- | --- | --- | --- |
| Blast radius: what breaks, for whom, if this is wrong | Dev tooling, docs, tests, or one internal module | One component's runtime behavior, such as one CLI command or one driver | Gateway startup, supervisor or sandbox boundary, auth, policy, persisted state, or every sandbox |
| Maintenance cost: what the codebase carries after merge | No new concepts; under 150 changed lines | New module, trait, config knob, or cross-crate dependency | New subsystem, protocol, or feature-flag matrix; crosses several crates |
| Public API: what must stay compatible after release | None | Additive: new optional field, flag, RPC, or SDK method | Contract-shaping: new service, resource, extension protocol, config schema, persisted format, or any breaking change |

Overall risk is the highest factor. Released contracts need backward compatibility, so the Public API factor alone can make a small diff high risk.

## 4. Choose lenses

| Lens | File | Use when |
| --- | --- | --- |
| Correctness | [lenses/correctness](lenses/correctness/LENS.md) | Any runtime code change. Lifecycle, concurrency, errors, resource bounds, mixed versions. |
| Code | [lenses/code](lenses/code/LENS.md) | Any code change. Tests, structure, crate boundaries, naming, sibling sites, docs drift. |
| API | [lenses/api](lenses/api/LENS.md) | Public API factor is medium or high, or preflight shows `public-api`, `cli`, or `config` areas. |
| Security | [lenses/security](lenses/security/LENS.md) | Preflight shows `security-boundary`, or the change touches auth, credentials, policy, mounts, network egress, or untrusted input. |
| Pragmatism | [lenses/pragmatism](lenses/pragmatism/LENS.md) | Medium or high maintenance cost, or more code than the intent seems to need. |
| Alternatives | [lenses/alternatives](lenses/alternatives/LENS.md) | High overall risk, a new abstraction or protocol, or a design choice the PR does not justify. |
| Verify | [lenses/verify](lenses/verify/LENS.md) | Any user-visible behavior change. It runs the change live and tries to break it. |

Minimum sets by overall risk:

- **Low:** correctness and code. For a small diff, apply them inline without subagents, because dispatch overhead exceeds the benefit.
- **Medium:** add pragmatism, plus every lens whose trigger matches.
- **High:** all lenses.

Show the user the risk table and the chosen lenses in a few lines, then continue without waiting.

## 5. Dispatch

Send all lens subagents in one message so they run in parallel. Build each brief from [references/subagent-brief.md](references/subagent-brief.md). Pass every path in preflight's `signals.area_checklists` to every lens. For a low-risk change reviewed inline, read those checklists yourself. Default limits:

- Small change: 250 words, 2 findings per lens.
- Medium or large change: 400 words, 4 findings per lens.

Each lens writes `<review-dir>/<lens>.md`. After all of them return, confirm that every file exists. A missing file means that lens failed. A failed lens is not a clean result: rerun it once, then report it under "Not checked".

## 6. Gate live verification

In the dispatch message, the verify lens starts in phase 1 and returns a plan with a cost tier. A subagent cannot ask the user, so the lead decides:

- **Cheap tier:** tell the verify subagent to continue with `SendMessage`.
- **Standard or expensive tier:** when the user's request already approved a live run, continue and say so. Otherwise ask the user with the question tool. State the setup estimate, what the run would prove, what CI already covers, and the cheaper alternative. Put the recommended option first. The static lenses keep running while the user decides.

Send the go-ahead through `SendMessage` to the same verify subagent, so it keeps its plan. When the security lens has returned, include its `Probes:` list in that message. If the security lens returns after the go-ahead, forward its probes in a second message.

## 7. Lead judgment

For each finding:

1. Verify every `blocker` and `should` against the source yourself. Open the cited lines.
2. Check R1: run `git grep` at the base revision. Move pre-existing items to follow-ups.
3. Merge findings that share one root cause across lenses. Keep the clearest wording.
4. Re-grade severity against the findings contract and the release phase (R2). Reject overreach, style taste, and speculation, with a one-line reason.

## 8. Report

```markdown
## Review: <title> (<base>..<head>)

<change summary and concrete example from step 2>

Risk: <overall> - blast radius <level>, maintenance <level>, public API <level>
Lenses: <applied>; skipped: <lens - reason>

### Findings
<numbered globally, most severe first, in the findings-contract shape>

### Verification
Verified: <what ran, with commands and results>
Not verified: <what did not run and why>
Live environment: <how to use it, from the verify lens, or "none">

### Follow-ups
<pre-existing and nit items, one line each>

### Rejected
<lens finding - reason, one line each>

Verdict: ship | fix <ids> first | rethink (<one-line reason>)
```

Write findings in plain language. Lead with what the persona observes, then the mechanism. Use a diagram only when it clarifies a flow or state better than prose. Use Mermaid or SVG, never ASCII art.

Do not post comments, approve, or push. Offer to draft PR comments for the accepted findings.

## Single lens

When the user names one lens, such as "review the security of PR 12":

1. Pin the target as in step 1.
2. Skip the risk rating and lens choice.
3. Read `lenses/<lens>/LENS.md` and apply it yourself, without a subagent. Read the area checklists from preflight and the rules the lens owns.
4. For the verify lens, decide its cost tier as in step 6, and ask the user yourself when it needs a go-ahead.
5. Report in the step 8 shape, with only that lens. Omit the risk line.

## 9. Close

Ask the user two things with one question tool call:

- Walk through the change with the `guided-exploration` skill? Offer this first for high-risk changes.
- Record this review's findings for the learning loop?

When the user accepts the second, read [references/learning-loop.md](references/learning-loop.md).

When a review of the author's own PR comes back from a person, treat each comment a lens should have caught as a missed finding. Offer to add it to the matching area checklist, as the learning loop describes.
