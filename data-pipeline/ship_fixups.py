"""Rebuild enemy ship data with 2307 merged into 2308, keep curated chains and land-base type."""
import json
import os

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\apkwork"
A = os.path.join(BASE, "appbuild", "app", "src", "main", "assets")

path = os.path.join(A, "Ship.json")
ships = json.load(open(path, encoding="utf-8"))
by_id = {s["id"]: s for s in ships}

# ------------------------------------------------ 陆上基地分支
LAND_KEYWORDS = ("离岛栖鬼", "离岛栖姬", "飞行场姬", "港湾栖姬", "港湾夏姬", "港湾水鬼", "北方栖姬",
                 "中间栖姬", "泊地水鬼", "集积地栖姬", "集积地夏姬", "彼岸栖姬", "中枢栖姬",
                 "北端上陆姬", "北方栖妹", "炮台小鬼", "战舰型陆上基地", "运河栖姬")
for s in ships:
    if s["id"] < 1500:
        continue
    if any(k in (s["name"]["zh_cn"] or "") for k in LAND_KEYWORDS):
        s["stype"] = 23

# ------------------------------------------------ 2307 / 2308 同名（飞行场姬），归入陆上基地
for sid in (2307, 2308):
    ship = by_id.get(sid)
    if ship is None:
        continue
    ship["name"] = {"zh_cn": "飞行场姬", "zh_tw": "飛行場姬", "ja": "飛行場姫", "en": ""}
    ship["name_for_search"] = "飞行场姬"
    ship["stype"] = 23
    ship["hidden"] = False

# ------------------------------------------------ 改造链（详情页）
CHAINS = {
    978: (973, 40, [("高速建造材", 10), ("开发资材", 20)]),
    1034: (710, 82, [("改装设计图", 1), ("开发资材", 82), ("新型兵装资材", 2)]),
    745: (1034, 92, [("高速建造材", 48), ("开发资材", 36), ("工厂资源", 2)]),
    1035: (426, 95, [("改装设计图", 1), ("战斗详报", 1), ("新型兵装资材", 5),
                     ("高速建造材", 800), ("开发资材", 280)]),
    1040: (1035, 95, [("改装设计图", 1), ("海外舰最新技术", 5), ("工厂资源", 5),
                      ("高速建造材", 1946), ("开发资材", 320)]),
}
for sid, (from_id, level, materials) in CHAINS.items():
    ship = by_id.get(sid)
    if ship is None:
        continue
    remodel = ship.setdefault("remodel", {})
    remodel["from_id"] = from_id
    remodel["level"] = level
    remodel["materials"] = [{"name": n, "count": c} for n, c in materials]

# 列表隐藏改造形态
for sid in (978, 745, 1040):
    if sid in by_id:
        by_id[sid]["hidden"] = True

json.dump(ships, open(path, "w", encoding="utf-8"), ensure_ascii=False)
print("fixups done; ships=%d" % len(ships))
