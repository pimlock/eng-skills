# Area checklists

An area checklist holds the things to remember when a change touches one part of the codebase, such as "when reviewing testkit, check X". Rules in `../rules.md` apply across the codebase. Area checklists apply only when the diff touches their paths.

`scripts/preflight.py` maps changed paths to checklists and lists the files it selects in `signals.area_checklists`. The lead passes those paths to every lens in the brief. Each lens reads them and applies the items that fall in its scope. The lens that owns the item reports it; the others skip it.

## Checklists

| File | Paths |
| --- | --- |
| [e2e-testkit.md](e2e-testkit.md) | `tests/testkit/`, `tests/suites/`, `tests/support/`, `tests/tmachine/`, `tests/runner/`, `e2e/`, `.github/workflows/e2e-*.yml`, `TESTING.md` |

## Adding an item

Add an item when a review, from a person or an agent, raises something an earlier review of the same area should have caught. One occurrence is enough. Area checklists are cheap because only reviews of that area read them. Promote an item to `../rules.md` once it recurs across areas.

Each item:

- Starts with a short bold label, then says what to check and why, in one or two sentences.
- Names its owning lens in brackets: `[code]`, `[correctness]`, `[verify]`, and so on.
- Cites where it came from, such as a PR, so a later reader can judge whether it still holds.
- Names the concrete helper, file, or command to use, not just the principle.

Remove an item when the codebase makes it impossible to get wrong, for example through a lint, a CI check, or a deleted legacy path.

## Adding a checklist

Create `<area>.md` here with the same item format. Add a row to the table above and a `(prefixes, file)` entry to `CHECKLISTS` in `scripts/preflight.py`.
