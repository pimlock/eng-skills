#!/usr/bin/env -S uv run --no-project python
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

AREAS = [
    ("proto/", "public-api"),
    ("sdk/", "public-api"),
    ("python/openshell/", "public-api"),
    ("crates/openshell-sdk/", "public-api"),
    ("crates/openshell-cli/", "cli"),
    ("crates/openshell-tui/", "cli"),
    ("deploy/helm/", "config"),
    ("deploy/", "packaging"),
    ("crates/openshell-server/migrations/", "persistence"),
    ("crates/openshell-sandbox", "security-boundary"),
    ("crates/openshell-supervisor", "security-boundary"),
    ("crates/openshell-policy", "security-boundary"),
    ("crates/openshell-providers/", "security-boundary"),
    ("crates/openshell-bootstrap/", "security-boundary"),
    ("crates/openshell-isolation-interface/", "security-boundary"),
    ("crates/openshell-driver-", "compute-driver"),
    ("crates/openshell-server", "control-plane"),
    ("crates/openshell-gateway", "control-plane"),
    ("crates/openshell-extension-core/", "extension-protocol"),
    ("crates/openshell-ocsf/", "telemetry"),
    ("crates/openshell-otel/", "telemetry"),
    (".github/workflows/", "ci"),
    ("tasks/", "dev-tooling"),
    ("e2e/", "tests"),
    ("tests/", "tests"),
    ("docs/", "docs"),
    ("architecture/", "docs"),
    ("rfc/", "docs"),
    ("Cargo.lock", "dependencies"),
    ("uv.lock", "dependencies"),
    ("package-lock.json", "dependencies"),
]

# Area checklists in references/areas/, selected when a changed path starts
# with one of the prefixes. See references/areas/README.md.
CHECKLISTS = [
    (
        (
            "tests/testkit/",
            "tests/suites/",
            "tests/support/",
            "tests/tmachine/",
            "tests/runner/",
            "e2e/",
            ".github/workflows/e2e-",
            "TESTING.md",
        ),
        "e2e-testkit.md",
    ),
]

DOC_TRIGGER_AREAS = {"public-api", "cli", "config", "control-plane", "security-boundary", "extension-protocol"}
PUBLIC_ITEM = re.compile(r"^\+\s*pub\s+(fn|struct|enum|trait|type|const|mod)\s+(\w+)")
PROTO_DECL = re.compile(r"^\+\s*(rpc|message|enum|service)\s+(\w+)")
PROTO_FIELD = re.compile(r"^\+\s*(optional\s+|repeated\s+)?[\w.<>, ]+\s+(\w+)\s*=\s*\d+")
RESERVED = re.compile(r"^\+\s*reserved\s+([^;]+);")
CLI_ARG = re.compile(r"^\+.*#\[(arg|command)\(")


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def resolve_target(args):
    if args.pr:
        out = subprocess.run(
            ["gh", "pr", "view", str(args.pr), "--json", "number,title,url,baseRefName,headRefOid,isDraft"],
            capture_output=True,
            text=True,
        )
        if out.returncode != 0:
            raise SystemExit(f"gh pr view failed: {out.stderr.strip()}")
        pr = json.loads(out.stdout)
        git("fetch", "--quiet", "origin", pr["baseRefName"], f"pull/{pr['number']}/head")
        head = pr["headRefOid"]
        base = git("merge-base", f"origin/{pr['baseRefName']}", head)
        return {"kind": "pr", "pr": pr, "base": base, "head": head}
    head = git("rev-parse", args.head)
    base_ref = args.base or "origin/main"
    base = git("merge-base", base_ref, head)
    return {"kind": "range", "base_ref": base_ref, "base": base, "head": head}


def area_of(path):
    for prefix, area in AREAS:
        if path.startswith(prefix):
            return area
    if path.startswith("crates/"):
        return "internal"
    return "other"


def checklists_for(paths):
    areas_dir = Path(__file__).resolve().parent.parent / "references" / "areas"
    selected = []
    for prefixes, name in CHECKLISTS:
        if any(path.startswith(prefixes) for path in paths):
            selected.append(str(areas_dir / name))
    return selected


def released_proto_text(tag, path):
    text = subprocess.run(["git", "show", f"{tag}:{path}"], capture_output=True, text=True).stdout
    return text


def main():
    parser = argparse.ArgumentParser(description="Collect deterministic review signals for a change.")
    parser.add_argument("--pr", type=int, help="GitHub PR number")
    parser.add_argument("--base", help="Base ref (default origin/main)")
    parser.add_argument("--head", default="HEAD", help="Head ref (default HEAD)")
    parser.add_argument("--include-worktree", action="store_true", help="Diff the working tree instead of head")
    args = parser.parse_args()

    root = git("rev-parse", "--show-toplevel")
    target = resolve_target(args)
    base, head = target["base"], target["head"]
    diff_range = [base] if args.include_worktree else [base, head]
    diff_cmd = "git diff " + (base if args.include_worktree else f"{base}...{head}")

    numstat = git("diff", "--numstat", *diff_range)
    files, areas = [], Counter()
    added = deleted = 0
    for line in numstat.splitlines():
        a, d, path = line.split("\t", 2)
        a = int(a) if a.isdigit() else 0
        d = int(d) if d.isdigit() else 0
        added += a
        deleted += d
        area = area_of(path)
        areas[area] += a + d
        files.append({"path": path, "area": area, "added": a, "deleted": d})

    if not files:
        print(json.dumps({"error": "empty diff", "base": base, "head": head}))
        sys.exit(1)

    patch = git("diff", "--unified=0", *diff_range)
    public_items, proto_decls, proto_fields, reserved, cli_args = [], [], [], [], 0
    current = None
    for line in patch.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
            continue
        if current is None or not line.startswith("+") or line.startswith("+++"):
            continue
        if current.endswith(".rs") and "/tests/" not in current and (m := PUBLIC_ITEM.match(line)):
            public_items.append(f"{current}: pub {m.group(1)} {m.group(2)}")
        if current.endswith(".rs") and CLI_ARG.match(line):
            cli_args += 1
        if current.endswith(".proto"):
            if m := PROTO_DECL.match(line):
                proto_decls.append(f"{current}: {m.group(1)} {m.group(2)}")
            elif m := RESERVED.match(line):
                reserved.append({"file": current, "reserved": m.group(1).strip()})
            elif m := PROTO_FIELD.match(line):
                proto_fields.append(f"{current}: {m.group(2)}")

    release = git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*", "--exclude", "*-*", base, check=False) or None
    for entry in reserved:
        if release:
            released = released_proto_text(release, entry["file"])
            items = [t.strip().strip('"') for t in entry["reserved"].split(",") if t.strip()]
            entry["not_in_release"] = [
                n
                for n in items
                if not (
                    re.search(rf"=\s*{n}\s*[;\[]", released)
                    if n.isdigit()
                    else n.isidentifier() and re.search(rf"\b{re.escape(n)}\s*=", released)
                )
                and " to " not in n
            ]
        else:
            entry["not_in_release"] = None

    touched_areas = set(areas)
    docs_touched = "docs" in touched_areas
    signals = {
        "lines_changed": added + deleted,
        "files_changed": len(files),
        "size": "small" if added + deleted < 150 else "medium" if added + deleted < 600 else "large",
        "areas": dict(areas.most_common()),
        "new_pub_rust_items": public_items[:40],
        "new_proto_declarations": proto_decls,
        "new_proto_fields": proto_fields[:40],
        "cli_arg_changes": cli_args,
        "proto_reserved_added": reserved,
        "persistence_touched": "persistence" in touched_areas,
        "docs_missing_hint": bool(touched_areas & DOC_TRIGGER_AREAS) and not docs_touched,
        "dependencies_touched": "dependencies" in touched_areas,
        "ci_touched": "ci" in touched_areas,
        "tests_only": touched_areas <= {"tests", "docs"},
        "area_checklists": checklists_for([f["path"] for f in files]),
    }

    out = {
        "repo": root,
        "target": target,
        "diff_command": diff_cmd,
        "release": {"latest_tag": release, "breaking_since_release_check": f"buf breaking proto --against '.git#tag={release},subdir=proto'" if release and proto_decls + proto_fields + [r["file"] for r in reserved] else None},
        "signals": signals,
        "files": files,
        "repo_standards": [p for p in ("AGENTS.md", "STYLEGUIDE.md", "TESTING.md", "CONTRIBUTING.md", "proto/README.md") if (Path(root) / p).exists()],
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
