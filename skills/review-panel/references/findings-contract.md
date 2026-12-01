# Findings contract

Every lens and the orchestrator use this contract. It is the single source for severity, evidence, and output shape.

## Rules

- No case, no finding. A finding names a reachable scenario: who does what, with which input or state, and what they observe.
- Attribute to the change. Check the base revision before reporting. A pre-existing defect is a follow-up unless the change makes it newly reachable or worse.
- Show a concrete example. Name the actor, the exact input or command, and the observed result. A reader should not need to ask "what does this look like in practice?"
- Group by root cause. One invariant, one finding, with every affected site listed under it.
- Read callers and siblings, not only the diff. Claims of inconsistency cite the sibling `path:line`.
- Separate evidence from inference. Label what you ran, what you read, and what you infer.
- No style taste, no "consider", no vague worry. Documented repository standards override lens heuristics.
- Stay in your lens. Note an out-of-lens problem in one line under `Out of lens` and stop there.
- Never edit files, post comments, approve, or push. The report is the deliverable.

## Severity

| Severity | Meaning | Blocks merge |
| --- | --- | --- |
| `blocker` | The intended case is wrong, security or data loss is reachable, or a public contract ships in a shape that will need a breaking change. | yes |
| `should` | A real defect or maintenance cost that callers, operators, or maintainers will hit, with a proportionate fix. | author decides, with reason |
| `nit` | Small improvement. Goes to the follow-up list, never to the main findings. | no |

A proposed `blocker` without a concrete scenario and evidence is downgraded to `should` and labeled `hypothesis`.

## Finding shape

```markdown
### <LENS>-<n> [<severity>] <one-line claim> (`path:line`)
- Origin: introduced | worsened | pre-existing, with the base-revision evidence (`git show <base>:<path>` line or `git grep` result).
- Before: <affected persona> experienced <base behavior>.
- With this change: <new behavior>, so <observable impact>.
- Evidence: <test, reproduction, command output, or decisive static trace>.
- Fix: <smallest robust correction>.
- If we skip it: <cost of deferral>.
```

Personas: sandbox user, sandbox creator, operator, administrator, SDK consumer, CLI user, extension author, maintainer.

Use the base revision as the "Before" baseline. For new behavior with no base, write `Before: not available`.

## Lens report

Return at most 400 words unless the orchestrator sets another limit. Cap findings at 4 for a large change and 2 for a small one; keep the most severe.

```markdown
## <lens name>
Verdict: clean | concerns | blocking
<findings, most severe first>
Follow-ups: <nits and adjacent work, one line each>
Out of lens: <one line each, or none>
Not checked: <what this lens did not cover and why>
```
