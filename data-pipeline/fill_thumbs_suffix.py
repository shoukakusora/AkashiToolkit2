"""Rebuild ship thumbnail names to KanMusu<wiki_id>HDBanner.jpg (keep letter suffix), fetch or copy."""
import concurrent.futures
import hashlib
import io
import json
import os
import re
import shutil
import ssl
import threading
import urllib.error
import urllib.request

from PIL import Image

BASE = r"C:\Users\Administrator\Documents\deepseek-harness\default-workspace\apkwork"
A = os.path.join(BASE, "appbuild", "app", "src", "main", "assets")
IMG = os.path.join(A, "shipimg")
CTX = ssl._create_unverified_context()
HDR = {"User-Agent": "Mozilla/5.0 (AkashiToolkit data pipeline)", "Referer": "https://zh.kcwiki.cn/"}
lock = threading.Lock()
stat = {"new": 0, "copy": 0, "fail": 0}

path = os.path.join(A, "Ship.json")
ships = json.load(open(path, encoding="utf-8"))

# 1500/1501 属于玩家编号范围之外，移到空号
RELOCATE = {1500: 1491, 1501: 1492}
for ship in ships:
    if ship["id"] in RELOCATE:
        ship["id"] = RELOCATE[ship["id"]]
    remodel = ship.get("remodel") or {}
    if remodel.get("from_id") in RELOCATE:
        remodel["from_id"] = RELOCATE[remodel["from_id"]]
    if remodel.get("to_id") in RELOCATE:
        remodel["to_id"] = RELOCATE[remodel["to_id"]]
ships.sort(key=lambda s: s["id"])
json.dump(ships, open(path, "w", encoding="utf-8"), ensure_ascii=False)


def key_of(wiki_id):
    key = re.sub(r"[^0-9A-Za-z]", "", str(wiki_id or ""))
    if not key:
        return "000"
    m = re.match(r"^(\d+)(.*)$", key)
    if m:
        digits = m.group(1)
        if len(digits) < 3:
            digits = "%03d" % int(digits)
        return digits + m.group(2)
    return key


def names_for(ship):
    if ship["id"] >= 1500:
        return "ShinkaiSeikan%dBanner.jpg" % ship["id"], []
    key = key_of(ship.get("wiki_id"))
    sources = ["KanMusu%sHDBanner.png" % key, "KanMusu%sHDBanner.jpg" % key,
               "KanMusu%sBanner.png" % key, "KanMusu%sBanner.jpg" % key,
               "KanMusu%sHDIllust.png" % key, "KanMusu%sIllust.png" % key]
    return "KanMusu%sHDBanner.jpg" % key, sources


def fetch(name):
    md5 = hashlib.md5(name.encode()).hexdigest()
    url = "https://upload.kcwiki.org/commons/%s/%s/%s" % (md5[0], md5[:2], name)
    with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=30, context=CTX) as r:
        return r.read()


def save(data, target):
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if im.width > 360:
        im = im.resize((360, max(1, im.height * 360 // im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=72, optimize=True, progressive=True)
    open(target, "wb").write(buf.getvalue())


def task(ship):
    target_name, sources = names_for(ship)
    target = os.path.join(IMG, target_name)
    if os.path.exists(target) and os.path.getsize(target) > 500:
        return
    for name in sources:
        try:
            data = fetch(name)
        except Exception:
            continue
        try:
            save(data, target)
            with lock:
                stat["new"] += 1
            return
        except Exception:
            continue
    # 回退：复制基础图鉴号的图
    if ship["id"] < 1500:
        base = "KanMusu%sHDBanner.jpg" % re.sub(r"\D", "", str(ship.get("wiki_id") or "")).zfill(3)
        source = os.path.join(IMG, base)
        if os.path.exists(source):
            shutil.copyfile(source, target)
            with lock:
                stat["copy"] += 1
            return
    with lock:
        stat["fail"] += 1


with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    list(pool.map(task, ships))

need = {names_for(s)[0] for s in ships}
for name in os.listdir(IMG):
    if name not in need:
        os.remove(os.path.join(IMG, name))

files = os.listdir(IMG)
print("ships=%d new=%d copy=%d fail=%d | files=%d missing=%d" % (
    len(ships), stat["new"], stat["copy"], stat["fail"], len(files), len(need - set(files))))
