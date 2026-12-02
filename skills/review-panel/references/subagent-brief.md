# Lens subagent brief

Fill every `<...>` and send one brief per lens. Pass commands and paths, not file contents. The subagent reads its lens file itself.

```text
You are the <lens> reviewer on a review panel. Read <skill-dir>/lenses/<lens>/LENS.md and follow it. Resolve its relative links from that file's directory.

Target: <PR URL and title, or branch/commit range>
Repository: <repo root or worktree path>
Base: <base sha>   Head: <head sha>
Diff: run `<diff_command>`; for one file add `-- <path>`
Latest stable release: <latest_tag>

Intent (from the PR description and linked issue, not from the code):
<2-4 sentences>

Risk assessment from the lead:
- Blast radius: <level> - <reason>
- Maintenance cost: <level> - <reason>
- Public API: <level> - <reason>

Preflight signals relevant to this lens:
<only the signals this lens needs, e.g. new proto declarations, reserved entries, areas>

Rules you own this run (full text in <skill-dir>/references/rules.md): <R-ids>
Area checklists (read each; apply the items tagged with your lens): <paths from signals.area_checklists, or "none">
Repository standards to respect: <AGENTS.md, STYLEGUIDE.md, TESTING.md, ...>
Findings contract: <skill-dir>/references/findings-contract.md - read it first; your report must follow it.

Limits: <word limit>, at most <n> findings. Do not edit files, post comments, or push.
Write your report to <review_dir>/<lens>.md, then return the same report as your final message.
```

Do not include the lead's own tentative findings or expected answers. Independent reviewers catch different things only when they start without the lead's conclusions.
