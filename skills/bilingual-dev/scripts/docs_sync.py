#!/usr/bin/env python3
import os
import re
import subprocess
import sys
from pathlib import Path

LANGS = {"en", "es", "pt", "fr", "de", "it", "ca", "gl", "eu"}
SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "dist", "build", "__pycache__", ".next"}
SUFFIX = re.compile(r"^(?P<stem>.+?)\.(?P<lang>[a-z]{2}(?:[-_][A-Za-z]{2})?)\.md$", re.IGNORECASE)


def markdown_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            if f.lower().endswith(".md"):
                yield Path(dirpath, f).relative_to(root)


def group_key(rel):
    parts = list(rel.parts)
    lang = None
    m = SUFFIX.match(parts[-1])
    if m and m.group("lang").lower()[:2] in LANGS:
        lang = m.group("lang").lower()
        parts[-1] = m.group("stem") + ".md"
    for i, part in enumerate(parts[:-1]):
        if part.lower() in LANGS:
            lang = lang or part.lower()
            parts[i] = "<lang>"
    return "/".join(parts), lang


def find_groups(root):
    groups = {}
    for rel in markdown_files(root):
        key, lang = group_key(rel)
        groups.setdefault(key, []).append((lang, rel))
    result = []
    for key, items in sorted(groups.items()):
        if len(items) < 2:
            continue
        if sum(1 for lang, _ in items if lang is None) > 1:
            continue
        result.append(sorted(items, key=lambda x: (x[0] is not None, x[0] or "")))
    return result


def last_change(root, rel):
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%ct %h %cs", "--", str(rel)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        if out:
            ts, sha, day = out.split(" ", 2)
            dirty = subprocess.run(
                ["git", "-C", str(root), "status", "--porcelain", "--", str(rel)],
                capture_output=True, text=True,
            ).stdout.strip()
            if dirty:
                return max(int(ts), int((root / rel).stat().st_mtime)), f"{sha} {day} + uncommitted changes"
            return int(ts), f"{sha} {day}"
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        pass
    mtime = int((root / rel).stat().st_mtime)
    return mtime, "not committed (file date)"


def structure(text):
    lines = text.splitlines()
    in_code = False
    headings, code_blocks, tables = [], 0, 0
    prose = []
    prev_table = False
    for line in lines:
        if re.match(r"^\s*(```|~~~)", line):
            if not in_code:
                code_blocks += 1
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,6})\s+\S", line)
        if m:
            headings.append(len(m.group(1)))
        is_table = bool(re.match(r"^\s*\|.*\|\s*$", line))
        if is_table and not prev_table:
            tables += 1
        prev_table = is_table
        prose.append(line)
    body = "\n".join(prose)
    images = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", body)
    links = [u for u in re.findall(r"(?<!!)\[[^\]]*\]\(([^)\s]+)", body)]
    return {
        "headings": headings,
        "code blocks": code_blocks,
        "tables": tables,
        "images": sorted(images),
        "external links": sorted(u for u in links if u.startswith("http")),
        "all links": links,
    }


def links_to(struct, rel_from, rel_to):
    target = rel_to.name
    return any(Path(u.split("#")[0]).name == target for u in struct["all links"] if not u.startswith("http"))


def main(argv):
    root = Path(argv[0] if argv else ".").resolve()
    if not root.is_dir():
        print(f"Not a directory: {root}", file=sys.stderr)
        return 2
    groups = find_groups(root)
    if not groups:
        print("No language pairs found (expected e.g. README.md + README.es.md, or docs/en/ + docs/es/).")
        return 0
    problems = 0
    for items in groups:
        names = "  ↔  ".join(f"{rel} [{lang or 'main'}]" for lang, rel in items)
        print(f"\n== {names}")
        info = []
        for lang, rel in items:
            ts, label = last_change(root, rel)
            struct = structure((root / rel).read_text(encoding="utf-8", errors="replace"))
            info.append((lang, rel, ts, label, struct))
            print(f"  {rel}: last change {label}")
        base = info[0]
        before = problems
        for other in info[1:]:
            for field in ("headings", "code blocks", "tables", "images", "external links"):
                a, b = base[4][field], other[4][field]
                if a != b:
                    problems += 1
                    if field == "headings":
                        print(f"  ! headings differ: {base[1]} has {len(a)} ({' '.join('H' + str(x) for x in a)}), {other[1]} has {len(b)} ({' '.join('H' + str(x) for x in b)})")
                    elif isinstance(a, list):
                        only_a = sorted(set(a) - set(b))
                        only_b = sorted(set(b) - set(a))
                        print(f"  ! {field} differ: only in {base[1]}: {only_a or '-'}; only in {other[1]}: {only_b or '-'}")
                    else:
                        print(f"  ! {field} differ: {base[1]} has {a}, {other[1]} has {b}")
        same_structure = problems == before
        pending = any("uncommitted" in i[3] for i in info)
        newest = max(i[2] for i in info)
        if same_structure and pending:
            print("  ok: same structure; uncommitted edits look like a sync in progress, commit them together")
        else:
            for lang, rel, ts, label, struct in info:
                if newest - ts > 60:
                    print(f"  ! {rel} is older than its counterpart: check what changed since {label.split(' ')[0]}")
                    problems += 1
        for lang, rel, ts, label, struct in info:
            others = [o for o in info if o[1] != rel]
            if not any(links_to(struct, rel, o[1]) for o in others):
                print(f"  - {rel} has no link to its other language version")
    print(f"\n{len(groups)} pair(s), {problems} difference(s) to review")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
