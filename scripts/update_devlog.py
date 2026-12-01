"""Rebuild the devlog list in README.md and devlogs/README.md from devlogs/*.md.

Each devlog file is named YYYY-Www.md and starts with front matter:
---
title: Headline
date: YYYY-MM-DD
---
"""
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEVLOGS = ROOT / "devlogs"
LATEST = 5  # how many entries the profile shows
NAME = re.compile(r"^(\d{4})-W(\d{2})\.md$")


def read_entries():
    entries = []
    for f in DEVLOGS.glob("*.md"):
        m = NAME.match(f.name)
        if not m:
            continue
        meta = dict(re.findall(r"^(\w+):\s*(.+)$", f.read_text(encoding="utf-8").split("---")[1], re.M))
        d = date.fromisoformat(meta["date"].strip())
        entries.append({
            "year": m[1], "week": int(m[2]), "file": f.name,
            "title": meta.get("title", "").strip(),
            "date": f"{d:%d %b %Y}".upper(),
        })
    return sorted(entries, key=lambda e: (e["year"], e["week"]), reverse=True)


def profile_line(e):
    return f'<a href="devlogs/{e["file"]}">{e["title"]}</a> &nbsp;<sub>· W{e["week"]} · {e["date"]}</sub><br>'


def line(e, prefix):
    return f"- [{e['title']}]({prefix}{e['file']}) &nbsp;<sub>W{e['week']} · {e['date']}</sub>"


def replace_block(path, body):
    text = path.read_text(encoding="utf-8")
    new = re.sub(r"(<!-- DEVLOG:START -->\n).*?(<!-- DEVLOG:END -->)",
                 lambda m: m[1] + body + "\n" + m[2], text, flags=re.S)
    if new != text:
        path.write_text(new, encoding="utf-8")


def main():
    entries = read_entries()
    replace_block(ROOT / "README.md", "\n".join(profile_line(e) for e in entries[:LATEST]))
    index = DEVLOGS / "README.md"
    if not index.exists():
        index.write_text("# Devlog\n\nEvery week: changes, updates and new games.\n\n"
                         "<!-- DEVLOG:START -->\n<!-- DEVLOG:END -->\n\n<sub>← [Back to profile](../README.md)</sub>\n",
                         encoding="utf-8")
    replace_block(index, "\n".join(line(e, "") for e in entries))


if __name__ == "__main__":
    main()
