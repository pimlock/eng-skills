# HTML Report Pattern

Use this reference when creating a report similar to the SPIFFE-backed Provider Token Grants page.

## Anatomy

The example page is a single static HTML file:

1. `<head>` with embedded CSS variables, dark GitHub-like colors, table styling, badge styling, callout styles, and SVG text font rules.
2. `<header>` containing:
   - H1 feature title.
   - PR number, repository, conventional-commit subject, base branch, head branch.
   - Badges for additions/deletions, file count, affected subsystems, standards/protocols, and draft/stability state.
3. First `<section>` containing:
   - TL;DR card.
   - Two-column TOC.
4. Numbered architecture sections.
5. Footer line: generated from source command, repo, and review purpose.

## Section Pattern

Good sections combine:

- `h2` with a numbered concept title.
- One lead paragraph naming why the section matters.
- A figure containing inline SVG and a concise figcaption.
- A table or list that turns the diagram into reviewable claims.
- A note or warning callout when a design invariant, limitation, or blocker matters.

## Useful Section Types

For auth, sandbox, policy, gateway, provider, or networking PRs, consider:

- `1. Three identity planes` or equivalent trust-boundary map.
- `2. End-to-end flow` for the primary runtime behavior.
- `3. Component & deployment view` for how runtime pieces are wired.
- `4. Endpoint/config/resource resolution` for data normalization and matching.
- `5. Isolation model` for what untrusted code can and cannot see.
- `6. Configuration surface` with schema/profile/CLI examples.
- `7. Composition with existing flows` for unchanged systems and compatibility.
- `8. Identity landscape / related proposals` for overlaps with prior issues.
- `9. File-by-file map` for reviewer navigation.

For non-auth PRs, adapt the section nouns:

- Planes -> control/data/error planes.
- Token grant flow -> request/job/lifecycle flow.
- Deployment view -> runtime topology.
- Credential resolution -> routing/policy/config resolution.
- Identity landscape -> related proposals and alternatives.

## Visual Style

- Use a dark background (`#0d1117`) with panels around `#161b22`.
- Use muted gray for secondary text, blue for primary flow, green for success/returns, amber for modified/legacy, red for blocked/denied/risk, purple or teal for alternate planes.
- Keep SVG canvas widths around `1080` and use explicit `viewBox`.
- Put labels inside boxes and keep arrows labeled.
- Include a legend when colors have semantic meaning.

## Evidence To Extract

From `gh pr view`:

- PR title, author, draft state, base/head branches.
- Additions, deletions, changed file count.
- Related issues and PR body claims.

From `gh pr diff`:

- New schemas, config fields, CLI flags, protocol constants.
- New modules and modified call sites.
- Runtime flow changes.
- Tests and examples that prove the intended behavior.

From source files and docs:

- Existing architecture boundaries.
- Existing authentication, policy, routing, logging, or deployment invariants.
- Related issue/RFC language that explains intent.

## File Map Table

Use a table like:

| File | Delta | Role |
|---|---:|---|
| `proto/example.proto` | +47 | Adds schema fields that carry the new config. |
| `crates/example/src/runtime.rs` | +389 / -12 | Consumes the config and changes request flow. |
| `deploy/helm/...` | +94 | Renders deployment wiring and flags. |

Group files by responsibility when the PR is large; do not list every tiny generated or snapshot file unless it helps review.

## HTML Skeleton

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>PR #123 - Short Feature Name</title>
<style>
  :root { --bg:#0d1117; --panel:#161b22; --ink:#e6edf3; --muted:#9aa7b4; --line:#30363d; --accent:#58a6ff; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.6 -apple-system, "Segoe UI", sans-serif; }
  header { padding:32px 40px 24px; border-bottom:1px solid var(--line); }
  main { max-width:1180px; margin:0 auto; padding:28px 40px 80px; }
  .card, .fig { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px 22px; margin:16px 0; }
  .badge { font-size:12px; padding:3px 10px; border-radius:999px; border:1px solid var(--line); color:var(--muted); }
  table { border-collapse:collapse; width:100%; }
  th, td { border:1px solid var(--line); padding:8px 10px; vertical-align:top; }
</style>
</head>
<body>
<header>...</header>
<main>
  <section>
    <div class="card"><strong>TL;DR.</strong> ...</div>
  </section>
  <section id="flow">
    <h2>1. End-to-end flow</h2>
    <p class="lead">...</p>
    <figure class="fig">
      <svg viewBox="0 0 1080 480" width="1080" role="img" aria-label="...">...</svg>
      <figcaption>Figure 1 - ...</figcaption>
    </figure>
  </section>
</main>
</body>
</html>
```
