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
