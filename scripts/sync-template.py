#!/usr/bin/env python3
"""Refresh the generated parts of templates/tofa.xml from their owners.

The template's <Changes> come from tofa's CHANGELOG.md (the newest released
versions), its <Date> from the newest of them, and the platform sentence in
<Overview> from the CLIENTS list of the tofa.tv site
(tofa-connect apps/www/src/data/content.ts). Hand-editing those parts let
the listing fall months behind (drift board words-outside-apps-26).

    python3 scripts/sync-template.py --tofa ../tofa --connect ../tofa-connect
    python3 scripts/sync-template.py ... --check   # exit 1 when out of date

Both repos are read at origin/main (fetch them first). Run it with every
server release, after the version bump lands on tofa main.
"""
import argparse
import datetime
import html
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "tofa.xml"
VERSIONS = 3
BULLETS = 3


def releases(changelog: str):
    """[(version, [bullet, ...])] newest first; Unreleased skipped."""
    out = []
    for block in re.split(r"^## ", changelog, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        version = head.strip()
        if not re.fullmatch(r"\d+\.\d+\.\d+", version):
            continue
        bullets = [line[2:].strip() for line in body.splitlines() if line.startswith("- ")]
        out.append((version, bullets[:BULLETS]))
    return out


def release_date(tofa: Path, version: str) -> str:
    """The day tofa's version bump to `version` landed (Cargo.toml), else today."""
    try:
        log = subprocess.run(
            ["git", "-C", str(tofa), "log", "--format=%cs", "-S", f'version = "{version}"',
             "--reverse", "origin/main", "--", "Cargo.toml"],
            capture_output=True, text=True, check=True,
        ).stdout.split()
        if log:
            return log[0]
    except (OSError, subprocess.CalledProcessError):
        pass
    return datetime.date.today().isoformat()


def platforms(content_ts: str) -> str:
    clients = re.search(r"export const CLIENTS[^=]*=\s*\[(.*?)\];", content_ts, re.S)
    if not clients:
        sys.exit("CLIENTS not found in content.ts")
    names = re.findall(r'name:\s*"([^"]+)"', clients.group(1))
    names = ["the web" if n == "Web" else n.replace(" & ", " and ") for n in names]
    return ", ".join(names[:-1]) + ", and " + names[-1]


def show(repo: Path, path: str) -> str:
    """`path` as it is on the repo's origin/main (a checkout may be behind)."""
    return subprocess.run(["git", "-C", str(repo), "show", f"origin/main:{path}"],
                          capture_output=True, text=True, check=True).stdout


def render(template: str, tofa: Path, connect: Path) -> str:
    changelog = show(tofa, "CHANGELOG.md")
    rel = releases(changelog)[:VERSIONS]
    changes = []
    for version, bullets in rel:
        changes.append(f"### {version}")
        changes.extend(f"- {html.escape(b, quote=False)}" for b in bullets)
        changes.append("")
    changes_text = "\n" + "\n".join(changes).rstrip() + "\n  "
    template = re.sub(r"<Changes>.*?</Changes>", lambda _: f"<Changes>{changes_text}</Changes>",
                      template, flags=re.S)
    template = re.sub(r"<Date>.*?</Date>", f"<Date>{release_date(tofa, rel[0][0])}</Date>", template)
    words = platforms(show(connect, "apps/www/src/data/content.ts"))
    template = re.sub(r"(and watch on )[^.]*(\.&#xD;)", lambda m: m.group(1) + html.escape(words, quote=False) + m.group(2),
                      template, count=1)
    return template


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tofa", type=Path, required=True)
    ap.add_argument("--connect", type=Path, required=True)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    current = TEMPLATE.read_text()
    fresh = render(current, args.tofa, args.connect)
    if args.check:
        if fresh != current:
            print("templates/tofa.xml is out of date: run scripts/sync-template.py", file=sys.stderr)
            return 1
        return 0
    TEMPLATE.write_text(fresh)
    return 0


if __name__ == "__main__":
    sys.exit(main())
