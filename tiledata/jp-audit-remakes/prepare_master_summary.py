#!/usr/bin/env python3
"""Build unified 544-object waiver_manifest, retire_map, and verification summary across Waves 1-4."""
import hashlib, json, os, sys
from PIL import Image

WAVES = [
    ("w1_sengoku", "sengoku_edo", "wave1_items.json"),
    ("w2_modern", "modern_city", "wave2_items.json"),
    ("w3_jp_outdoor", "jp_city", "wave_items.json"),
    ("w4_jp_interior", "jp_city", "wave_items.json"),
]

ROOT = "tiledata/jp-audit-remakes"
waiver_items = []
retire_map = {"sengoku_edo": [], "modern_city": [], "jp_city": []}
stats = {}

def guess_kind(it):
    oid = it["old_id"]
    role = it.get("role", "prop")
    if role == "building" or any(t in oid for t in ("-bldg-", "-sf-", "-recipe-", "-subway-a", "-subway-b", "-subway-c", "-nakamise-", "-kiosk-", "-shelter-", "-metro-exit", "-torii")):
        return "structure"
    if any(t in oid for t in ("-tree", "-conifer", "-shrub", "-bamboo", "-azalea", "-tsutsuji", "-sunflower", "-hedge", "-fujidana", "-planter", "-bigpot", "-pots", "-pot")):
        return "organic"
    if any(t in oid for t in ("-bike", "-moto", "-boat", "-car-")):
        return "other"
    return "other"

total_ok = 0
total_want = 0
for wdir, chipset, items_fn in WAVES:
    full_w = os.path.join(ROOT, wdir)
    with open(os.path.join(full_w, items_fn)) as f:
        items = json.load(f)
    all_dir = os.path.join(full_w, "all_pieces")
    ok, miss = 0, 0
    for it in items:
        total_want += 1
        png_rel = os.path.join(ROOT, wdir, "all_pieces", it["new_id"] + ".png")
        if not os.path.exists(png_rel):
            miss += 1
            continue
        ok += 1
        total_ok += 1
        waiver_items.append({
            "png": png_rel,
            "kind": guess_kind(it),
            "chipset": chipset,
            "id": it["new_id"],
        })
        retire_map[chipset].append({
            "old_id": it["old_id"],
            "new_id": it["new_id"],
            "png": png_rel,
            "w": it["w"],
            "h": it["h"],
            "verdict": it["verdict"],
            "name": it["name"],
        })
    stats[wdir] = {"chipset": chipset, "ok": ok, "missing": miss, "total": len(items)}

with open(os.path.join(ROOT, "waiver_manifest_jp_544.json"), "w", encoding="utf-8") as f:
    json.dump({"items": waiver_items}, f, ensure_ascii=False, indent=2)

with open(os.path.join(ROOT, "retire_map_jp_544.json"), "w", encoding="utf-8") as f:
    json.dump({"stats": stats, "total_ok": total_ok, "total_want": total_want, "bundles": retire_map}, f, ensure_ascii=False, indent=2)

print(json.dumps({"total_ok": total_ok, "total_want": total_want, "waves": stats}, ensure_ascii=False, indent=2))
