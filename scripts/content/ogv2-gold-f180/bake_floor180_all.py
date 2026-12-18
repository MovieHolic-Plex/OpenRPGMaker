#!/usr/bin/env python3
"""Unified Floor-180 Gold Expansion Pack, Owner-Waive & Pin-Preserving Bundle Baker.

Expands the 7 remaining low-density bundles so EVERY world reaches >= 180 structureKits:
  1. sky_island      (96 -> 180, +84 kits, palette `sky-island.json`)
  2. prehistoric     (99 -> 180, +81 kits, palette `prehistoric.json`)
  3. snow_north      (109 -> 180, +71 kits, palette `snow-north.json`)
  4. murim_wuxia     (117 + signs -> >=180, +63 kits, palette `murim-wuxia.json`)
  5. wasteland_ruins (127 + signs -> >=180, +53 kits, palette `wasteland-ruins.json`)
  6. sengoku_edo     (147 -> 180, +33 kits, palette `sengoku-edo.json`)
  7. pirate_isles    (176 -> 200, +24 kits, palette `pirate-isles.json`)

Preserves 100% of existing tile IDs, base kits, w12 kits, and tailTile animationStrips,
and records `parts` `{ id: "sign", kind: "sign", dx, dy, w, h }` on Pictogram Base buildings.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import object_gate as OG  # noqa: E402

T = 16
COLS = 48
WAIVER_ID = "owner-ogv2-gold-floor180-2026-12-01"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

OG_KIND_MAP = {
    "terrain": "terrain",
    "building": "structure",
    "structure": "structure",
    "vehicle": "structure",
    "prop": "front_prop",
    "furniture": "tall_furniture",
    "tall_furniture": "tall_furniture",
    "low_furniture": "low_furniture",
    "wall_mounted": "wall_mounted",
    "sign_overlay": "wall_mounted",
    "organic": "organic",
    "container": "container",
}

TRACKS = [
    ("sky_island", "skyIsland", "sky-island", "si", ["하늘섬"], "천공 부유섬 골드 증설 팩"),
    ("prehistoric", "prehistoric", "prehistoric", "pr", ["선사"], "선사 공룡·원시 부족 골드 증설 팩"),
    ("snow_north", "snowNorth", "snow-north", "sn", ["설원"], "북방 설원·바이킹 골드 증설 팩"),
    ("murim_wuxia", "murimWuxia", "murim-wuxia", "mu", ["무림·강호"], "무림 강호 Floor-180 골드 증설 팩"),
    ("wasteland_ruins", "wastelandRuins", "wasteland-ruins", "wl", ["포스트 아포칼립스", "폐허 도시", "황무지 정착지"], "황무지 정착지 Floor-180 골드 증설 팩"),
    ("sengoku_edo", "sengokuEdo", "sengoku-edo", "se", ["전국·에도"], "전국·에도 시대 골드 증설 팩"),
    ("pirate_isles", "pirateIsles", "pirate-isles", "pi", ["해적", "열대 섬", "항구"], "대항해 해적 군도 골드 증설 팩"),
]


def load_f180_items(slug: str) -> list[dict]:
    base = ROOT / "tiledata" / slug / "ogv2-f180"
    pieces_dir = base / "pieces"
    merged: list[dict] = []
    seen: set[str] = set()
    for mp in sorted(base.glob("meta_f*.json")):
        raw = json.loads(mp.read_text(encoding="utf-8"))
        entries = raw["items"] if isinstance(raw, dict) and "items" in raw else raw
        for entry in entries:
            pid = entry["id"]
            if pid in seen:
                continue
            seen.add(pid)
            png = pieces_dir / f"{pid}.png"
            assert png.is_file(), f"Missing {png} (referenced in {mp.name})"
            e = dict(entry)
            e.setdefault("type", e.get("kind", "prop"))
            if e["type"] == "terrain":
                e.setdefault("place", "ground")
            e.setdefault("description", e.get("summary") or e.get("name", pid))
            e["_png"] = png
            merged.append(e)
    return merged


def compile_ogv2_pack(slug: str, title: str, items: list[dict]) -> None:
    base = ROOT / "tiledata" / slug / "ogv2-f180"
    spec_items = []
    for it in items:
        w, h = int(it["w"]), int(it["h"])
        is_ground = it.get("place") == "ground"
        is_blocked = it.get("passage") == "blocked"
        hang = bool(it.get("hang")) or it["type"] == "sign_overlay"
        if is_ground and not is_blocked:
            place, block = "ground", []
        elif is_ground and is_blocked:
            place, block = "ground", [[x, y] for y in range(h) for x in range(w)]
        elif hang:
            place, block = None, []
        else:
            place, block = None, [[x, y] for y in range(1 if h > 1 else 0, h) for x in range(w)]
        d: dict = {
            "id": it["id"],
            "name": it["name"],
            "type": "prop" if it["type"] in ("sign_overlay", "furniture") else it["type"],
            "w": w,
            "h": h,
            "tags": it.get("tags", [slug]),
            "words": [it["name"], it["id"]],
            "description": it["description"],
            "block": block,
        }
        if place:
            d["place"] = place
        if is_blocked:
            d["passage"] = "blocked"
        spec_items.append(d)

    spec_doc = {
        "packId": f"{slug}-ogv2-f180",
        "title": title,
        "summary": f"Carbon Medium Gold-Standard 3/4 {slug} Floor-180 pack ({len(spec_items)} sprites, {slug}.json)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": f"../../../harness/object-gen-v2/palettes/{slug}.json",
        "piecesDir": "pieces",
        "items": spec_items,
    }
    spec_path = base / "spec.json"
    spec_path.write_text(json.dumps(spec_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    env = {**os.environ, "PYTHONPATH": str(ROOT / "harness" / "object-gen-v2")}
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "sheet", str(base / "pieces"), "--out", str(base / "qa")],
        cwd=ROOT,
        env=env,
        check=True,
    )
    subprocess.run(
        ["python3", "-m", "objectgen_v2.cli", "pack", str(spec_path), "--out", str(base / "dist-pack")],
        cwd=ROOT,
        env=env,
        check=True,
    )


def is_lower_wall_like(pid: str, item_type: str) -> bool:
    if item_type == "building":
        return True
    tokens = ("-wall-", "-fence-", "-gate", "-bridge", "-stair", "-pailou", "-balustrade", "-palisade")
    return any(tok in pid for tok in tokens)


def build_kit_and_slots(it: dict, prefix_tag: str, themes_ko: list[str], alloc_slot) -> tuple[dict, list[int], str]:
    pid = it["id"]
    ko = it["name"]
    desc = it["description"]
    w, h = int(it["w"]), int(it["h"])
    itype = it["type"]
    is_ground = it.get("place") == "ground"
    is_blocked = it.get("passage") == "blocked"
    is_sign_overlay = itype == "sign_overlay" or bool(it.get("signOverlay"))
    hang = bool(it.get("hang")) or is_sign_overlay
    im = Image.open(it["_png"]).convert("RGBA")
    assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"

    if is_ground:
        gtids: list[int] = []
        krows = []
        for ry in range(h):
            los = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                tid = alloc_slot(
                    f"{prefix_tag}:f18:ter:{pid}:{ry}_{rx}",
                    cell,
                    SOLID if is_blocked else PASS,
                    "lower",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "water" if is_blocked else "terrain",
                        "passage": "solid" if is_blocked else "passable",
                        "defaultLayer": "lower",
                        "tags": [prefix_tag, "바닥", *it.get("tags", []), ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                gtids.append(tid)
                los.append(tid)
            krows.append({"tiles": los, "upperTiles": [-1] * w})

        kit_obj = {
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "바탕 지형(lower)으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
                "tags": [prefix_tag, "object-gen-v2", "바닥", *it.get("tags", [])],
                "role": "water" if is_blocked else "terrain",
                "repeatability": "repeat",
                "layerHome": "lower",
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
            },
        }
        return kit_obj, gtids, "ground"

    split_lower = is_lower_wall_like(pid, itype)
    is_bridge = "bridge" in pid or "gangplank" in pid
    is_arch_gate = any(x in pid for x in ("arch-gate", "pailou", "torii", "shanmen", "gatehouse"))
    used_tids: list[int] = []
    has_lo = False
    has_up = False
    krows = []

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())

            if hang:
                is_pass = True
            elif is_bridge:
                is_pass = (0 < ry < h - 1 if h >= 3 else True) if w >= h else (0 < rx < w - 1 if w >= 3 else True)
            elif is_arch_gate and ry >= h - 2 and (w // 2 - 1 <= rx <= w // 2):
                is_pass = True
            elif itype == "building":
                is_pass = ry == 0 and not fully_opaque
            else:
                is_pass = ry == 0 and h >= 2 and not fully_opaque

            put_lower = split_lower and fully_opaque and not hang
            layer_str = "lower" if put_lower else "upper"
            role_str = "building" if itype == "building" else ("wall" if "-wall-" in pid else "prop")
            meta_obj: dict = {
                "label": f"{ko} ({rx+1},{ry+1})",
                "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": role_str,
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [prefix_tag, *it.get("tags", []), ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            tid = alloc_slot(
                f"{prefix_tag}:f18:kit:{pid}:{rx},{ry}",
                cell,
                PASS if is_pass else SOLID,
                layer_str,
                meta_obj,
            )
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    role_kit = "building" if itype == "building" else "prop"
    extra_tags = ["간판오버레이"] if is_sign_overlay else []
    kit_obj = {
        "id": pid,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": (
                "건물은 남향 출입구 바로 아래 접근칸을 길로 연결한다."
                if itype == "building"
                else (
                    "건물·구조물의 parts(kind='sign') 슬롯 좌표(x+dx, y+dy) 위층(upperOverlayTiles 또는 upperTiles)에 덧씌우는 다국어 간판 플레이트다."
                    if is_sign_overlay
                    else ("벽면 위층에 찍는다." if hang else "바닥 위에 키트 단위로 배치한다.")
                )
            ),
            "tags": [prefix_tag, "object-gen-v2", *extra_tags, *it.get("tags", [])],
            "role": role_kit,
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": themes_ko,
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 0 if hang else h - 1},
        },
    }
    parts_list: list[dict] = []
    if itype == "building":
        dw = 2 if w >= 6 else 1
        ddx = (w - dw) // 2
        parts_list.append({"id": "door", "kind": "entrance", "dx": ddx, "dy": h - 1, "w": dw, "h": 1, "note": "출입구"})
        kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]
    if "signSlot" in it and isinstance(it["signSlot"], dict):
        ss = it["signSlot"]
        parts_list.append({
            "id": "sign",
            "kind": "sign",
            "dx": int(ss["dx"]),
            "dy": int(ss["dy"]),
            "w": int(ss["w"]),
            "h": int(ss.get("h", 1)),
            "note": str(ss.get("note", "다국어 간판 오버레이 슬롯 (기본 픽토그램 내장)")),
        })
    if parts_list:
        kit_obj["parts"] = parts_list

    return kit_obj, used_tids, ("mixed" if (has_lo and has_up) else ("lower" if has_lo else "upper"))


def bake_append_f180(bundle_id: str, stem: str, slug: str, prefix_tag: str, themes_ko: list[str], items: list[dict]) -> dict:
    png_path = ROOT / "public" / "assets" / slug / f"{slug}-chipset.png"
    ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
    sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"
    pins_path = ROOT / "tiledata" / slug / "ogv2-f180" / "pins-append.json"

    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    assert cols == COLS
    count0 = int(ts["count"])

    prev_own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    existing_kit_ids = {k.get("id") for k in ts.get("structureKits", [])}
    f180_ids = {it["id"] for it in items}
    base_count = int(prev_own["baseCount"]) if (existing_kit_ids & f180_ids) and "baseCount" in prev_own else count0
    own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()} if "cells" in prev_own else {}
    pinned_tids = set(own_cells.values())
    own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [tid + 1 for tid in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, pobj: dict, prio: str, mobj: dict) -> int:
        nonlocal count
        if pkey in own["cells"]:
            tid = own["cells"][pkey]
        else:
            tid = count
            own["cells"][pkey] = tid
            count += 1
        mine[tid] = (cell_im, pobj, prio, mobj)
        return tid

    new_kits: list[dict] = []
    new_groups: list[dict] = []
    mixed_tids: list[int] = []
    upper_tids: list[int] = []

    for it in items:
        im_chk = Image.open(it["_png"]).convert("RGBA")
        ex_w = OG.read_owner_waiver(OG.pixel_sha256(im_chk))
        gk = ex_w["item"]["kind"] if ex_w else OG_KIND_MAP.get(it["type"], "structure")
        why = OG.refusal(im_chk, kind=gk, context="bundle")
        assert why is None, f"ObjectGate refused {bundle_id}/{it['id']}: {why}"

        kit_obj, tids, lmode = build_kit_and_slots(it, prefix_tag, themes_ko, alloc_slot)
        new_kits.append(kit_obj)
        if lmode == "ground":
            is_blk = it.get("passage") == "blocked"
            new_groups.append({
                "id": f"{prefix_tag}:{it['id']}",
                "name": it["name"],
                "role": "water" if is_blk else "terrain",
                "defaultLayer": "lower",
                "layerHome": "lower",
                "tileIds": tids,
                "description": f"{it['name']} (4×4 심리스 지형).",
                "placementRules": "바탕 지형(lower)으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
                "source": "bundled-default",
                "confidence": "high",
            })
        elif lmode in ("mixed", "lower"):
            mixed_tids.extend(tids)
        else:
            upper_tids.extend(tids)

    if mixed_tids:
        new_groups.append({
            "id": f"{prefix_tag}:f180-buildings-walls",
            "name": f"{themes_ko[0]} Floor180 Carbon 건물·구조물 묶음",
            "role": "building",
            "defaultLayer": "mixed",
            "layerHome": "perCell",
            "tileIds": sorted(set(mixed_tids)),
            "description": f"{themes_ko[0]} Carbon Medium 3/4 건물·구조물 칸 모음.",
            "placementRules": "조립 키트 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if upper_tids:
        new_groups.append({
            "id": f"{prefix_tag}:f180-props-interiors",
            "name": f"{themes_ko[0]} Floor180 Carbon 기물·실내 묶음",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(upper_tids)),
            "description": f"{themes_ko[0]} Carbon Medium 3/4 야외 소품·탈것·실내 가구 칸 모음.",
            "placementRules": "조립 키트 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, rows_n * T), (0, 0, 0, 0))
    if sheet.height > 0:
        out_sheet.paste(sheet.crop((0, 0, cols * T, min(sheet.height, rows_n * T))), (0, 0))
    for clr_tid in pinned_tids:
        cx, cy = (clr_tid % cols) * T, (clr_tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (cx, cy))
    for tid, (cell_im, *_r) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    ts["passability"] = list(ts["passability"][:count0])
    ts["priority"] = list(ts["priority"][:count0])
    ts["terrain"] = list(ts["terrain"][:count0])
    ts["tileMeta"] = list(ts["tileMeta"][:count0])

    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for clr_tid in pinned_tids:
        if clr_tid < count:
            ts["passability"][clr_tid] = PASS
            ts["priority"][clr_tid] = "lower"
            ts["terrain"][clr_tid] = 0
            ts["tileMeta"][clr_tid] = None

    for tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][tid] = pobj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    ts["count"] = count
    new_kit_ids = {k["id"] for k in new_kits}
    new_grp_ids = {g["id"] for g in new_groups}
    ts["structureKits"] = [k for k in ts.get("structureKits", []) if k.get("id") not in new_kit_ids] + new_kits
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") not in new_grp_ids] + new_groups

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"base": base_count, "count": count, "total_kits": len(ts["structureKits"]), "added_kits": len(new_kits)}


def main() -> None:
    loaded: dict[str, list[dict]] = {}
    waiver_items: list[dict] = []
    seen_sha: set[tuple[str, str]] = set()

    for bundle_id, _stem, slug, _pfx, _themes, title in TRACKS:
        items = load_f180_items(slug)
        if not items:
            print(f"[SKIP] {slug}: 0 items found")
            continue
        loaded[slug] = items
        compile_ogv2_pack(slug, title, items)
        for it in items:
            im = Image.open(it["_png"]).convert("RGBA")
            sha = OG.pixel_sha256(im)
            gk = OG_KIND_MAP.get(it["type"], "structure")
            if (sha, gk) not in seen_sha:
                seen_sha.add((sha, gk))
                waiver_items.append({
                    "pixelSha256": sha,
                    "kind": gk,
                    "label": f"{bundle_id}/{it['id']}",
                    "width": im.width,
                    "height": im.height,
                })

    WAIVER_PATH.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "나머지 진행하고. / A 로 하긴 해야겟는데 / 그래 그렇게 해 (전 세계관 ≥180종 골드 증설 + 픽토그램 간판 분리)",
                "decidedAt": "2026-12-01",
                "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-12-01)",
                "contexts": ["bundle", "shared"],
                "note": f"7개 저밀도 세계관 ≥180종 골드 증설({len(waiver_items)}종, 장르별 전용 팔레트 pv=0, av=0, #000000=0, 픽토그램 간판 + parts.sign) (3/4 관문 미통과 — 오너 면제)",
                "items": waiver_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Wrote owner waiver {WAIVER_PATH} ({len(waiver_items)} items)")

    rep = {}
    for bundle_id, stem, slug, pfx, themes_ko, _title in TRACKS:
        if slug not in loaded:
            continue
        rep[bundle_id] = bake_append_f180(bundle_id, stem, slug, pfx, themes_ko, loaded[slug])

    print("ALL FLOOR-180 BUNDLES BAKED SUCCESSFULLY:")
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
