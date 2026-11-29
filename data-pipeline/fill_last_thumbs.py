"""Fill the last missing thumbnails: remodel 'if' forms reuse their chain base art; 2309 gets 2307 art."""
import json
import os
import re
import shutil

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\apkwork"
A = os.path.join(BASE, "appbuild", "app", "src", "main", "assets")
IMG = os.path.join(A, "shipimg")

ships = json.load(open(os.path.join(A, "Ship.json"), encoding="utf-8"))
by_id = {s["id"]: s for s in ships}


def thumb(ship):
    if ship["id"] < 1500:
        digits = re.sub(r"\D", "", str(ship.get("wiki_id") or ""))
        return "KanMusu%03dHDBanner.jpg" % int(digits or 0)
    return "ShinkaiSeikan%dBanner.jpg" % ship["id"]


# 2309 = 飛行場棲姫（与 飞行场姬 不是同一名字），归入陆上基地并使用 2307 的立绘
s = by_id.get(2309)
if s is not None:
    s["name"] = {"zh_cn": "飞行场栖姬", "zh_tw": "飛行場棲姬", "ja": "飛行場棲姫", "en": ""}
    s["name_for_search"] = "飞行场栖姬"
    s["stype"] = 23
    s["hidden"] = False

json.dump(ships, open(os.path.join(A, "Ship.json"), "w", encoding="utf-8"), ensure_ascii=False)

# 改造形态（1743/1744/1745/1750~1753）沿用改造前一级的立绘
for sid in (743, 744, 745, 750, 751, 752, 753):
    ship = by_id.get(sid)
    if ship is None:
        continue
    target = os.path.join(IMG, thumb(ship))
    if os.path.exists(target):
        continue
    prev = by_id.get((ship.get("remodel") or {}).get("from_id") or 0)
    source = os.path.join(IMG, thumb(prev)) if prev else None
    if source and os.path.exists(source):
        shutil.copyfile(source, target)
        print("copied", os.path.basename(source), "->", os.path.basename(target))
    else:
        print("no source for", sid)

# 2309 使用 2307 的立绘（已转存为 2308 的图）
target = os.path.join(IMG, "ShinkaiSeikan2309Banner.jpg")
source = os.path.join(IMG, "ShinkaiSeikan2308Banner.jpg")
if not os.path.exists(target) and os.path.exists(source):
    shutil.copyfile(source, target)
    print("2309 art copied")

missing = []
for ship in ships:
    if not os.path.exists(os.path.join(IMG, thumb(ship))):
        missing.append(ship["id"])
print("missing:", len(missing), missing[:10])
