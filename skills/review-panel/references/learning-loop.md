# Learning loop

The trail lives in the review-panel repository, outside the installed skills. Resolve it with:

```shell
echo "$(cd "$(dirname "$(realpath <skill-dir>/SKILL.md)")/../.." && pwd)/learning"
```

## Record

Append one JSON line per accepted or rejected finding to `learning/findings.jsonl`:

```json
{"date": "2026-10-27", "target": "NVIDIA/OpenShell#4320", "lens": "correctness", "rule": "R6", "category": "startup-abort-on-bad-row", "severity": "should", "disposition": "accepted", "source": "agent", "summary": "one line"}
```

- `rule` is the matching R-id from `rules.md`, or `null` for a new pattern.
- `category` is a short kebab-case slug. Reuse an existing slug when the root cause is the same.
- `disposition` is `accepted`, `rejected`, `deferred`, or `user-correction`.
- `source` is `user` when the user raised or corrected it, `reviewer` when a human reviewer raised it on a PR the panel did not catch, and `agent` otherwise.

Record each correction of the review output itself as `user-correction`, for example "this is pre-existing" or "too long". These records improve the skills, not the reviewed code.

## Promote

After recording, count by category:

```shell
jq -r 'select(.rule == null) | .category' learning/findings.jsonl | sort | uniq -c | sort -rn | head
```

Propose a promotion when either condition holds:

- A category with `rule: null` appears in three independent reviews.
- A `user-correction` appears twice.

Propose the rule text, its trigger, and its owning lens. Ask before editing `rules.md` or a lens skill. Promote a rule to a preflight signal or a CI check when it needs no judgment.

## Area checklists

Some findings are specific to one part of the codebase, such as testkit helpers or a CI lane. When a finding, including a human reviewer's comment that the panel missed, applies only to paths an area checklist covers, add it to that checklist under `areas/` right away. Area items need one occurrence, not three, because only reviews of that area read them. Follow the item format in `areas/README.md`. Record the finding in `findings.jsonl` as well, with `"checklist": "<file>"`.

Ask before editing a checklist, as for `rules.md`.

Do not record raw transcripts, one-off implementation facts, or unverified speculation.
