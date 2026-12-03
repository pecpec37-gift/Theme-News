"""Build the task prompt for one theme.

usage: python3 build_prompt.py <app_dir> <theme name or key> <out_prompt_file>
Prints key=..., id=..., label=..., name=... lines (for $GITHUB_OUTPUT).
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

app = Path(sys.argv[1])
want = sys.argv[2].strip()
out = Path(sys.argv[3])

themes = json.loads((app / "themes.json").read_text(encoding="utf-8"))["themes"]
theme = next((t for t in themes if want in (t["key"], t["name"], t["short"])), None)
if theme is None:
    sys.exit(f"unknown theme: {want}")

JST = timezone(timedelta(hours=9))
now = datetime.now(JST)
wd = "月火水木金土日"[now.weekday()]
eid = now.strftime("%Y-%m-%d-%H%M")
label = f"{now.month}月{now.day}日（{wd}）{now.hour}:{now.minute:02d}版"
now_txt = f"{now.year}年{now.month}月{now.day}日（{wd}）{now.hour}:{now.minute:02d}"

cats = "\n".join(f"- {c['key']}（{c['name']}）" for c in theme["cats"])
body = (app / "prompts" / f"{theme['key']}.md").read_text(encoding="utf-8").strip()
# Themes in a group (e.g. "海外から見た日本") share a base prompt placed before their own.
if theme.get("base"):
    base = (app / "prompts" / f"{theme['base']}.md").read_text(encoding="utf-8").strip()
    body = base + "\n\n" + body
text = (app / "prompts" / "common.md").read_text(encoding="utf-8")
for k, v in {
    "{{KEY}}": theme["key"],
    "{{NAME}}": theme["name"],
    "{{ID}}": eid,
    "{{LABEL}}": label,
    "{{NOW}}": now_txt,
    "{{CATS}}": cats,
    "{{THEME_BODY}}": body,
}.items():
    text = text.replace(k, v)
out.write_text(text, encoding="utf-8")

print(f"key={theme['key']}")
print(f"id={eid}")
print(f"label={label}")
print(f"name={theme['name']}")
