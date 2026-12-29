#!/usr/bin/env python3
"""Check that every localization export matches the string table master.

Compares Language/localization_Overthrow.st with each runtime .conf that addon.gproj
registers. Read-only: the .conf files are Workbench exports, so the fix for a stale one is
always a re-export, never an edit.

Usage:
    tools/check-localization.py [--root DIR] [--quiet]

Exit 0 = every export is current; 1 = problems found (stdout, one per line);
2 = an input could not be read or parsed.
"""
import argparse
import collections
import os
import re
import sys

ST_PATH = "Language/localization_Overthrow.st"
SOURCE_LANG = "en_us"

# A long string is split over several lines as "part"\ + newline + "part".
CONTINUATION = re.compile(r'"[ \t]*\\[ \t]*\r?\n[ \t]*"')
JOIN = "\x01"
VALID_BODY = re.compile(r'(?:[^"\\]|\\.)*', re.S)
PLACEHOLDER = re.compile(r"%\d+")


class InputError(Exception):
    pass


def read(root, rel):
    try:
        with open(os.path.join(root, rel), encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"cannot read {rel}: {exc}") from exc


def unquote(text):
    text = text.strip()
    if len(text) < 2 or text[0] != '"' or text[-1] != '"':
        raise InputError(f"not a quoted string: {text[:80]}")
    return text[1:-1]


def show(text):
    text = text.replace(JOIN, " ")
    return text if len(text) <= 60 else text[:57] + "..."


def parse_master(text):
    """Return ({id: {lang: text}}, duplicate ids, duplicate GUIDs)."""
    entries, ids, guids = {}, collections.Counter(), collections.Counter()
    current = None
    for line in CONTINUATION.sub(JOIN, text).splitlines():
        m = re.match(r'\s*CustomStringTableItem "(\{\w+\})"', line)
        if m:
            guids[m[1]] += 1
            current = None
            continue
        m = re.match(r"\s*Id (\".*)", line)
        if m:
            key = unquote(m[1])
            ids[key] += 1
            current = entries.setdefault(key, {})
            continue
        m = re.match(r"\s*Target_(\w+) (\".*)", line)
        if m and current is not None:
            current[m[1]] = unquote(m[2])
    if not entries:
        raise InputError(f"no entries parsed from {ST_PATH}")
    return entries, [k for k, n in ids.items() if n > 1], [k for k, n in guids.items() if n > 1]


def parse_export(text, rel):
    parts = re.split(r"\n\s*Texts \{", CONTINUATION.sub(JOIN, text), maxsplit=1)
    if len(parts) != 2:
        raise InputError(f"no Texts block in {rel}")
    ids, texts = ([unquote(l) for l in p.splitlines() if l.lstrip().startswith('"')] for p in parts)
    if len(ids) != len(texts):
        raise InputError(f"{rel} has {len(ids)} ids but {len(texts)} texts")
    return dict(zip(ids, texts))


def parse_languages(text):
    """Return {code: (guid, path) or None} from the gproj LanguageDefinition blocks."""
    found = {}
    for body in re.findall(r'LanguageDefinition "\{\w+\}" \{(.*?)\}\s*\n\s*(?=LanguageDefinition|\})', text, re.S):
        code = re.search(r'Code "(\w+)"', body)
        runtime = re.search(r'StringTableRuntime "(\{\w+\})([^"]+)"', body)
        if code:
            found[code[1]] = (runtime[1], runtime[2]) if runtime else None
    if SOURCE_LANG not in found:
        raise InputError(f"addon.gproj has no {SOURCE_LANG} LanguageDefinition")
    return found


def check(root):
    entries, dup_ids, dup_guids = parse_master(read(root, ST_PATH))
    languages = parse_languages(read(root, "addon.gproj"))
    errors, notes = [], []

    errors += [f"{ST_PATH}: duplicate Id {i}" for i in dup_ids]
    errors += [f"{ST_PATH}: duplicate entry GUID {g}" for g in dup_guids]
    for key, targets in entries.items():
        source = sorted(PLACEHOLDER.findall(targets.get(SOURCE_LANG, "")))
        for lang, text in targets.items():
            if not VALID_BODY.fullmatch(text):
                errors.append(f"{ST_PATH}: {key} [{lang}] has broken quote escaping")
            if text and sorted(PLACEHOLDER.findall(text)) != source:
                notes.append(f"{key} [{lang}] placeholders differ from {SOURCE_LANG}")

    counts = collections.Counter(lang for t in entries.values() for lang, text in t.items() if text)
    for lang in sorted(set(counts) - set(languages)):
        # A handful of stray strings is not a language someone expects to see in game.
        target = errors if counts[lang] * 2 >= len(entries) else notes
        target.append(f"addon.gproj: {lang} has {counts[lang]} translations but no LanguageDefinition")

    for lang, runtime in sorted(languages.items()):
        if runtime is None:
            errors.append(f"addon.gproj: {lang} has no StringTableRuntime")
            continue
        guid, rel = runtime
        if not os.path.isfile(os.path.join(root, rel)):
            errors.append(f"addon.gproj: {lang} points to a missing file {rel}")
            continue
        if not os.path.isfile(os.path.join(root, rel + ".meta")):
            errors.append(f"{rel}.meta: missing")
        elif f'"{guid}' not in read(root, rel + ".meta"):
            errors.append(f"{rel}.meta: GUID differs from {guid} in addon.gproj")

        export = parse_export(read(root, rel), rel)
        for key in sorted(set(entries) - set(export)):
            errors.append(f"{rel}: {key} is missing, re-export needed")
        for key in sorted(set(export) - set(entries)):
            errors.append(f"{rel}: {key} is not in the master, re-export needed")
        for key in sorted(set(entries) & set(export)):
            want = entries[key].get(lang) or entries[key].get(SOURCE_LANG, "")
            if export[key] != want:
                errors.append(f"{rel}: {key} is stale, re-export needed: {show(export[key])}")
        if counts[lang] < len(entries):
            notes.append(f"{lang}: {len(entries) - counts[lang]} of {len(entries)} strings show in English")
    return errors, notes, len(entries), len(languages)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--quiet", action="store_true", help="summary line only")
    args = ap.parse_args()
    try:
        errors, notes, n_strings, n_langs = check(args.root)
    except InputError as exc:
        print(f"check-localization: INDETERMINATE ({exc})", file=sys.stderr)
        return 2
    if not args.quiet:
        for line in errors:
            print(f"error: {line}")
        for line in notes:
            print(f"note: {line}")
    verdict = "FAIL" if errors else "OK"
    print(f"check-localization: {verdict} ({n_strings} strings, {n_langs} languages, "
          f"{len(errors)} errors, {len(notes)} notes)", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
