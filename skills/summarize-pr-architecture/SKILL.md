---
name: summarize-pr-architecture
description: Create a visual static HTML architecture-review summary from a GitHub PR, branch diff, or large local diff. Use when asked to explain a complex PR like a design review, summarize architectural impact, create an HTML report, make diagrams from a diff, review identity/auth/control-plane changes, or produce something similar to a visual PR summary page.
---

# PR Architecture Summary

Create a standalone HTML report that turns a complex diff into an architecture-review narrative with diagrams, tables, code snippets, and a file-by-file map.

## Source Pattern

- A single HTML file with embedded CSS and inline SVG diagrams.
- A concise header: PR number, title, branch/base, commit/subject, diff size, affected components, and protocol/domain badges.
- A TL;DR card that explains the current behavior, the new behavior, where the logic runs, and the main invariant.
- A table of contents with numbered sections.
- A narrative ordered by system concepts, not by file order.
- Diagrams for identity planes, request flows, deployment wiring, resolution logic, isolation boundaries, and comparisons to related work.
- Tables for planes, configuration, trade-offs, file map, and related proposal comparisons.
- A footer naming the source command and repository. E.g. "Generated from `gh pr diff 1784` ... for architecture review"

For more concrete section and visual patterns, read `references/html-report-pattern.md`.

## Workflow

1. Gather source material:

```shell
gh pr view <number> --json number,title,body,author,baseRefName,headRefName,state,isDraft,additions,deletions,changedFiles,commits,files,reviews,comments
gh pr diff <number>
gh issue view <related-issue> --json title,body,comments,labels
```

For local branches, find the fork point with `git merge-base HEAD <base-branch>` first, then use `git diff --stat <fork-point>`, `git diff --name-status <fork-point>`, and `git diff <fork-point>`.

2. Build a concept map before writing HTML:

- Identify the old model, new model, and unchanged invariants.
- Name the actors and trust boundaries: users, gateway, worker, supervisor, sandboxed workload, upstream service, identity provider, scheduler, datastore, policy engine, or external API.
- Trace the primary end-to-end flow from trigger to final effect.
- Find where configuration enters and where it is validated, transformed, stored, and consumed.
- Group changed files by subsystem and responsibility.
- Read related issues, RFCs, architecture docs, and tests when the PR references them.

3. Choose the story shape:

- Use identity/control-plane sections when the diff introduces auth, credentials, sandbox boundaries, policy, routing, or tenancy.
- Use sequence sections when the diff changes request, job, lifecycle, provisioning, or reconciliation flow.
- Use deployment sections when Helm, Kubernetes, Docker, networking, volumes, or runtime wiring changes.
- Use configuration sections when new TOML, YAML, protobuf, CLI, or provider profile fields appear.
- Use comparison sections when the PR overlaps with earlier issues, proposals, or alternative mechanisms.

4. Draft the report content in this order:

- Header metadata and badges.
- TL;DR, written as one compact paragraph.
- Numbered TOC.
- Architecture sections with diagrams, explanatory lead text, and supporting tables.
- Configuration examples and operational notes.
- Related-work comparison if relevant.
- File-by-file map.
- Footer with source commands.

5. Build the HTML as a self-contained artifact:

- Embed CSS in `<style>`.
- Use inline SVG for diagrams.
- Keep all links optional; the file should render offline.
- Never embed credentials, bearer tokens, API keys, private tokens, or secrets from the diff - even in comments or code snippets. Redact sensitive values with `<redacted>`.
- Write to an ignored or user-approved output path, such as `architecture/plans/pr-<number>-summary.html`, unless the user asks for another location.

6. Verify and preview:

- Run `open <output-path>` (macOS) or `xdg-open <output-path>` (Linux) to open the file in a browser.
- Check all section anchors and TOC links.
- Confirm SVG viewboxes fit without clipping at desktop width.
- Confirm file counts, additions/deletions, branches, and PR number match `gh pr view`.
- Skim for overclaiming: mark inferred behavior as inferred unless verified from code, docs, tests, or issue text.

## Diagram Guidance

Use inline SVG because it keeps the result portable and allows precise architecture diagrams without external tooling.

Prefer these diagram types:

- Identity or trust plane: boxes for actors, colored arrows per credential or trust relationship, and a table mapping who-to-who, credential, validator, and PR impact.
- Sequence flow: vertical lifelines, numbered messages, cache/branch callouts, and success/failure return arrows.
- Deployment view: cluster/node/pod boundaries, mounted volumes, environment variables, labels, and external services.
- Resolution pipeline: configuration source to normalized map to runtime match to injected/produced effect.
- Isolation boundary: two side-by-side namespaces/process views showing what is visible and what is hidden.
- Comparison matrix: two axes plus cards for old PRs/issues/current PR, or a table comparing mechanisms.

Keep diagrams explanatory, not decorative. If a diagram does not reveal a boundary, flow, or trade-off, replace it with a table.

## Writing Rules

- Write for reviewers who need to understand architectural impact quickly.
- Lead each section with the concept, then show evidence.
- Use precise component names and file names, but avoid dumping raw diff hunks.
- Mention what stayed unchanged when that is important for review confidence.
- Use "new", "modified", and "unchanged" labels consistently.
- Separate facts from interpretation: "The diff adds..." versus "This appears intended to...".
- Call out unresolved questions, blockers, and convergence choices.
- Include code snippets only for configuration or protocol payloads that clarify behavior.

## Output Checklist

Before finishing, make sure the report includes:

- PR/diff metadata and source command.
- TL;DR.
- TOC.
- At least one architecture or flow diagram for complex PRs.
- Tables for changed files and key mechanisms.
- Configuration surface if the diff adds settings or schemas.
- Security and privacy notes when credentials, sandboxing, auth, policy, networking, logging, or tenancy are touched.
- Verification notes in the final response.

## Publishing

Single HTML file can be published as a GitHub gist and then previewed with `https://gistpreview.github.io/?<GIST_ID>/<FILE_NAME>.html`. Ask the user if they want to get it published. Always publish as a secret gist, using `gh gist create <file> --desc <description>`
