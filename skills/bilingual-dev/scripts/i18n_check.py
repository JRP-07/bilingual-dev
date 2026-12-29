#!/usr/bin/env python3
import json
import re
import sys
from collections import Counter
from pathlib import Path

PLACEHOLDER = re.compile(
    r"\{\{\s*[\w.]+\s*\}\}"
    r"|\{\s*\w+\s*,\s*(?:plural|select|selectordinal)\b"
    r"|%\{\w+\}"
    r"|\{[\w.]+\}"
    r"|%\(\w+\)[sdif]"
    r"|%\d+\$[sdif@]"
    r"|%[sdif@]"
)
LOCALE_ROOT = re.compile(r"^[a-z]{2,3}([-_][A-Za-z]{2,4})?$")


def normalize(ph):
    m = re.match(r"\{\s*(\w+)\s*,\s*(plural|select|selectordinal)", ph)
    if m:
        return "{" + m.group(1) + ", " + m.group(2) + "}"
    return re.sub(r"\s+", "", ph)


def placeholders(text):
    return Counter(normalize(p) for p in PLACEHOLDER.findall(text or ""))


def flatten(data, prefix=""):
    out = {}
    if isinstance(data, dict):
        for k, v in data.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            out.update(flatten(v, key))
    elif isinstance(data, list):
        for i, v in enumerate(data):
            out.update(flatten(v, f"{prefix}[{i}]"))
    elif data is not None:
        out[prefix] = str(data)
    return out


def strip_locale_root(data):
    if isinstance(data, dict) and len(data) == 1:
        (k, v), = data.items()
        if LOCALE_ROOT.match(str(k)) and isinstance(v, dict):
            return v
    return data


def parse_po_string(lines):
    return "".join(json.loads(line) for line in lines)


def load_po(path):
    entries = {}
    current = {}
    field = None
    buf = []

    def flush_field():
        nonlocal field, buf
        if field is not None:
            current[field] = parse_po_string(buf)
        field, buf = None, []

    def flush_entry():
        flush_field()
        if "msgid" in current and current["msgid"] != "":
            ctx = current.get("msgctxt")
            key = f"{ctx}\x04{current['msgid']}" if ctx else current["msgid"]
            plural = [current[k] for k in sorted(current) if k.startswith("msgstr[")]
            value = " | ".join(plural) if plural else current.get("msgstr", "")
            entries[key] = (current["msgid"] + (" | " + current["msgid_plural"] if "msgid_plural" in current else ""), value)
        current.clear()

    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            if not line:
                flush_entry()
            continue
        m = re.match(r'^(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\s+(".*")$', line)
        if m:
            if m.group(1) in ("msgctxt", "msgid") and field and field.startswith("msgstr"):
                flush_entry()
            flush_field()
            field, buf = m.group(1), [m.group(2)]
        elif line.startswith('"'):
            buf.append(line)
    flush_entry()
    return entries


def load(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".json", ".arb"):
        data = json.loads(p.read_text(encoding="utf-8"))
        flat = flatten(strip_locale_root(data))
        if ext == ".arb":
            flat = {k: v for k, v in flat.items() if not k.split(".")[0].startswith("@")}
        return flat
    if ext in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError:
            sys.exit(f"{path}: YAML needs PyYAML (pip install pyyaml)")
        return flatten(strip_locale_root(yaml.safe_load(p.read_text(encoding="utf-8")) or {}))
    sys.exit(f"{path}: unsupported format (use .json, .arb, .yaml, .yml or .po)")


def load_allowlist(path):
    if path is None:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(
        not isinstance(reason, str) or not reason.strip()
        for reason in data.values()
    ):
        sys.exit(f"{path}: allowlist must map message keys to non-empty reasons")
    return data


def looks_translatable(text):
    return len(re.sub(r"[\W\d_]", "", PLACEHOLDER.sub("", text))) > 3


def report(title, items, limit=50):
    if not items:
        return
    print(f"\n{title} ({len(items)})")
    for item in items[:limit]:
        print(f"  {item}")
    if len(items) > limit:
        print(f"  … and {len(items) - limit} more")


def check_pairs(pairs, allowlist=None):
    allowlist = allowlist or {}
    errors = 0
    missing = [k for k, (s, t) in pairs.items() if t is None]
    empty = [k for k, (s, t) in pairs.items() if t is not None and t.strip() == "" and s.strip() != ""]
    same = [
        k for k, (s, t) in pairs.items()
        if k not in allowlist and t and t == s and looks_translatable(s)
    ]
    mismatch = []
    for k, (s, t) in pairs.items():
        if t is None or t.strip() == "":
            continue
        ps, pt = placeholders(s), placeholders(t)
        if ps != pt:
            lost = sorted((ps - pt).elements())
            extra = sorted((pt - ps).elements())
            detail = []
            if lost:
                detail.append("missing " + ", ".join(lost))
            if extra:
                detail.append("unexpected " + ", ".join(extra))
            mismatch.append(f"{k}: {'; '.join(detail)}")
    report("Missing keys", missing)
    report("Empty values", empty)
    report("Placeholder mismatches", mismatch)
    report("Identical to source (maybe untranslated)", same)
    errors += len(missing) + len(empty) + len(mismatch)
    return errors, len(same)


def main(argv):
    allowlist_path = None
    if "--allowlist" in argv:
        index = argv.index("--allowlist")
        if index + 1 >= len(argv):
            print("--allowlist needs a file path", file=sys.stderr)
            return 2
        allowlist_path = argv[index + 1]
        argv = argv[:index] + argv[index + 2:]
        if "--allowlist" in argv:
            print("--allowlist can only be used once", file=sys.stderr)
            return 2
    if len(argv) < 1 or argv[0] in ("-h", "--help"):
        print("Usage: i18n_check.py [--allowlist FILE] SOURCE TARGET [TARGET…]\n       i18n_check.py [--allowlist FILE] FILE.po [FILE.po…]")
        return 0 if argv else 2
    allowlist = load_allowlist(allowlist_path)
    total_errors = 0
    if all(a.lower().endswith(".po") for a in argv):
        for path in argv:
            print(f"== {path} (msgid vs msgstr)")
            entries = load_po(path)
            pairs = {k: (src, val) for k, (src, val) in entries.items()}
            errors, warnings = check_pairs(pairs, allowlist)
            print(f"\n{len(pairs)} strings, {errors} errors, {warnings} warnings")
            total_errors += errors
        return 1 if total_errors else 0
    if len(argv) < 2:
        print("Give a source file and at least one target file.", file=sys.stderr)
        return 2
    source = load(argv[0])
    for path in argv[1:]:
        print(f"== {argv[0]} -> {path}")
        target = load(path)
        pairs = {k: (v, target.get(k)) for k, v in source.items()}
        errors, warnings = check_pairs(pairs, allowlist)
        extra = sorted(set(target) - set(source))
        report("Keys not in source (stale)", extra)
        print(f"\n{len(source)} source keys, {errors} errors, {warnings + len(extra)} warnings")
        total_errors += errors
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
