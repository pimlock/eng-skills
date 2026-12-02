# eng-skills

Agent skills for engineering work that I use regularly.

## Install

```bash
npx skills@latest add pimlock/eng-skills
```

## Skills

### [summarize-pr-architecture](./skills/summarize-pr-architecture/SKILL.md)

Turn a GitHub PR or local branch diff into a standalone HTML architecture-review report. The report includes inline SVG diagrams, a file-by-file map, a TL;DR, and narrative sections ordered by system concept rather than file order.

Use when you want to:

- Understand the architectural impact of a large or complex PR
- Share a visual design-review summary with teammates
- Review identity, auth, control-plane, or infrastructure changes end-to-end

Invoke with `/summarize-pr-architecture` or describe the task and the skill triggers automatically.

### [guided-exploration](./skills/guided-exploration/SKILL.md)

Walk through a change, PR review, system, or concept one step at a time. The skill maps the full exploration first, gives each step a visual and concrete example, and waits for acknowledgment before continuing.

Questions stay linked to their steps so you can return to the walkthrough after a detour. At the end, the skill offers an interactive HTML recap with visuals and collapsible side questions.

Invoke with `$guided-exploration` or ask for a guided walkthrough with pauses between steps.

### [review-panel](./skills/review-panel/SKILL.md)

Review a PR, branch, or commit range. The lead rates the change's risk, picks review lenses, and runs one subagent per lens in parallel, then verifies, merges, and grades the findings into one report. Each lens is a file in the skill, and you can name one to run it on its own:

| Lens | Focus |
| --- | --- |
| [correctness](./skills/review-panel/lenses/correctness/LENS.md) | Lifecycle, concurrency, error paths, resource bounds, mixed versions |
| [code](./skills/review-panel/lenses/code/LENS.md) | Test value, structure, crate boundaries, sibling sites, docs drift |
| [api](./skills/review-panel/lenses/api/LENS.md) | Compatibility, protobuf and CLI contracts, config schemas, release-phase rules |
| [security](./skills/review-panel/lenses/security/LENS.md) | Trust boundaries, credentials, policy bypass, least privilege |
| [pragmatism](./skills/review-panel/lenses/pragmatism/LENS.md) | Code that doesn't need to exist or costs more than it's worth |
| [alternatives](./skills/review-panel/lenses/alternatives/LENS.md) | Materially different ways to solve the same problem |
| [verify](./skills/review-panel/lenses/verify/LENS.md) | Builds the change, runs it live, and tries to break it |

The rules and checklists are tuned for [OpenShell](https://github.com/ai-openshell/openshell). Cross-cutting rules live in [`references/rules.md`](./skills/review-panel/references/rules.md). Checks for one part of the codebase live in [area checklists](./skills/review-panel/references/areas/README.md), which preflight selects from the changed paths. The learning loop records findings locally in `learning/findings.jsonl` and proposes new rules and checklist items from them; that trail isn't published here.

Invoke with `/review-panel`, or `/review-panel security PR 12` for one lens. The model does not start it on its own.
