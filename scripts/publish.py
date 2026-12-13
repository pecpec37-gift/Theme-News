"""Validate a new edition and update the theme's index.json.

usage: python3 publish.py <app_dir> <work_dir> <theme key> <edition id> <label>
Exits non-zero (and changes nothing) if the edition is missing or malformed.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

app, work, key, eid, label = Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:6]
MAX = 30

themes = json.loads((app / "themes.json").read_text(encoding="utf-8"))["themes"]
theme = next(t for t in themes if t["key"] == key)
cats = {c["key"] for c in theme["cats"]}

base = work / "data" / key
path = base / "editions" / f"{eid}.json"
if not path.exists():
    sys.exit(f"edition not written: {path}")

e = json.loads(path.read_text(encoding="utf-8"))
errors = []
def need(cond, msg):
    if not cond:
        errors.append(msg)

need(isinstance(e.get("points"), list) and len(e["points"]) == 4, "points must have exactly 4 lines")
items = e.get("items")
need(isinstance(items, list) and 1 <= len(items) <= 8, "items must have 1-8 entries")
for i, it in enumerate(items or []):
    for f in ("cat", "headline", "body", "why", "src", "url"):
        need(isinstance(it.get(f), str) and it[f].strip(), f"items[{i}].{f} missing")
    need(it.get("cat") in cats, f"items[{i}].cat '{it.get('cat')}' not in {sorted(cats)}")
    need(str(it.get("url", "")).startswith(("http://", "https://")), f"items[{i}].url not http(s)")
for i, c in enumerate(e.get("calendar") or []):
    need(c.get("cat") in cats, f"calendar[{i}].cat '{c.get('cat')}' not in {sorted(cats)}")
    need(c.get("when") and c.get("what"), f"calendar[{i}] needs when/what")
if errors:
    sys.exit("invalid edition:\n- " + "\n- ".join(errors))

# The quiz is a bonus: keep only well-formed questions, and never fail the edition over it.
quiz = []
for q in e.get("quiz") or []:
    ch = q.get("choices") if isinstance(q, dict) else None
    ok = (isinstance(q, dict) and isinstance(q.get("q"), str) and q["q"].strip()
          and isinstance(ch, list) and len(ch) == 4 and all(isinstance(c, str) and c.strip() for c in ch)
          and isinstance(q.get("answer"), int) and 0 <= q["answer"] <= 3
          and isinstance(q.get("exp"), str))
    if ok:
        quiz.append({"q": q["q"], "choices": ch, "answer": q["answer"], "exp": q["exp"]})
    else:
        print(f"warning: dropped malformed quiz entry: {q!r}"[:300])
if quiz:
    e["quiz"] = quiz[:3]
else:
    e.pop("quiz", None)

# Pin the fields the app relies on, then rewrite tidily.
e["id"], e["theme"], e["label"] = eid, key, label
e.setdefault("minutes", 5)
e.setdefault("calendar", [])
path.write_text(json.dumps(e, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

idx_path = base / "index.json"
idx = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"editions": []}
eds = [x for x in idx.get("editions", []) if x.get("id") != eid]
eds.insert(0, {"id": eid, "label": label})
eds.sort(key=lambda x: x["id"], reverse=True)
keep, drop = eds[:MAX], eds[MAX:]
for old in drop:
    (base / "editions" / f"{old['id']}.json").unlink(missing_ok=True)
idx = {
    "theme": key,
    "updated": datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="seconds"),
    "editions": keep,
}
idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"published {key}/{eid} ({len(items)} items); index has {len(keep)} editions")
