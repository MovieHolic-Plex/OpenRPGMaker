#!/usr/bin/env python3
"""Bake Beodeul City v2 4x4 calm floor textures & 47-blob 8-direction autotiles
into `public/assets/beodeul-city/beodeul-city-chipset.png` and `src/assets/beodeulCityTileset.json`.

- Allocates new 4x4 & 47-blob cells deterministically inside the reserved free block
  `[59776 .. 60799]` (1,024 slots inside the existing 61,376-tile sheet, so sheet height
  stays 7680 <= 8192 WebGL limit and zero existing `tileGrafts` shift!).
- Preserves `beodeulLooks.json` `targets.ground` & `targets.paved` cells (and `#737` / `#1509`
  contracts tested by `beodeulGrassGrain.test.ts` & `beodeulPfx23.test.ts`), while updating
  non-look legacy autotile cells (`farmland`, `farmland_watered`, `beodeul_farm_lane`,
  `beodeul_yard_cobble`, `beodeul_yard_dirt`, `beodeul_yard_flag`, `beodeul_yard_flag_dirt`)
  in-place and upgrading all 11 outdoor floor brushes to full 47-blob + 4x4 `phaseVariants`.
- Verifies `object_gate.require_pass(..., context="bundle")` and `rtp_check.require_credit(...)`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import object_gate as OG  # noqa: E402
import rtp_check  # noqa: E402
import autotile_engine as AT  # noqa: E402

T = 16
COLS = 128
BASE = 59776
RESERVED = 1024
END = BASE + RESERVED  # 60800 (right before BIG=60800)

WAIVER_ID = "owner-ogv2-beodeul-v2-floors-2026-11-29"
GATE_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2"
PIECES_DIR = BUNDLE_DIR / "pieces"
AUTOTILE_DIR = BUNDLE_DIR / "autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"
PINS_PATH = BUNDLE_DIR / "pins.json"
LEGACY_MAP_PATH = BUNDLE_DIR / "legacy-map.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"
LOOKS_JSON = ROOT / "src" / "assets" / "beodeulLooks.json"

PASS = {"up": True, "down": True, "left": True, "right": True}

# (at_slug, autotile_id, tile_group_id, ko_name, edge_connects, role_str, extra_tags)
AUTOTILE_TARGETS: list[tuple[str, str, str | None, str, bool, str, list[str]]] = [
    ("paving-road", "beodeul_road_autotile", "beodeul:paving", "버들항 길 포석", True, "path", ["road", "길", "포석"]),
    ("plaza-flagstone", "beodeul_plaza_autotile", None, "버들항 광장 판석 (오토타일)", True, "path", ["plaza", "광장", "판석"]),
    ("sand-path", "beodeul_sand_autotile", "beodeul:sand", "버들항 모랫길", True, "path", ["sand", "모랫길", "길"]),
    ("farm-lane", "beodeul_farm_lane", "beodeul:farm_lane", "버들항 농장 흙길", True, "path", ["farm_lane", "흙길", "길"]),
    ("farmland-dry", "farmland", "beodeul:farmland", "버들항 경작지(마른 흙)", False, "path", ["farmland", "경작지", "밭"]),
    ("farmland-wet", "farmland_watered", "beodeul:farmland_watered", "버들항 경작지(물 준 흙)", False, "path", ["farmland", "경작지", "밭"]),
    ("yard-cobble", "beodeul_yard_cobble", "beodeul:yard_cobble", "버들항 마당 — 자갈", False, "ground", ["yard", "마당", "자갈"]),
    ("yard-dirt", "beodeul_yard_dirt", "beodeul:yard_dirt", "버들항 마당 — 다진 흙", False, "ground", ["yard", "마당", "다진흙"]),
    ("yard-flag", "beodeul_yard_flag", "beodeul:yard_flag", "버들항 마당 — 판석", False, "ground", ["yard", "마당", "판석"]),
    ("yard-flag-dirt", "beodeul_yard_flag_dirt", None, "버들항 마당 — 무너진 판석(흙 마당 안)", False, "ground", ["yard", "마당", "판석"]),
]


def _convex_canon_for_4bit(m4: int) -> int:
    n, e, s, w = m4 & 1, m4 & 2, m4 & 4, m4 & 8
    m = m4
    if n and e:
        m |= 16
    if s and e:
        m |= 32
    if s and w:
        m |= 64
    if n and w:
        m |= 128
    return AT.canon(m)


def _capture_or_load_legacy_map(ts: dict) -> dict:
    if LEGACY_MAP_PATH.is_file():
        return json.loads(LEGACY_MAP_PATH.read_text(encoding="utf-8"))

    at_by_id = {g["id"]: g for g in ts.get("autotileGroups", [])}
    tg_by_id = {g["id"]: g for g in ts.get("tileGroups", [])}
    snap: dict[str, dict] = {"autotiles": {}, "tileGroups": {}}
    for _slug, aid, tgid, *_ in AUTOTILE_TARGETS:
        if aid in at_by_id:
            g = at_by_id[aid]
            snap["autotiles"][aid] = {
                "neighborhood": g.get("neighborhood", 4),
                "variantMap": dict(g.get("variantMap") or {}),
                "memberTileIds": list(g.get("memberTileIds") or []),
                "connectTileIds": list(g.get("connectTileIds") or []),
                "interiorVariants": g.get("interiorVariants"),
            }
        if tgid and tgid in tg_by_id:
            snap["tileGroups"][tgid] = list(tg_by_id[tgid].get("tileIds") or [])
    for gid in ("beodeul:grass", "beodeul:plaza"):
        if gid in tg_by_id:
            snap["tileGroups"][gid] = list(tg_by_id[gid].get("tileIds") or [])

    LEGACY_MAP_PATH.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return snap


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    for png in sorted(PIECES_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v2/{png.stem}")
    for png in sorted(ASSEMBLED_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v2/assembled/{png.stem}")

    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    looks_doc = json.loads(LOOKS_JSON.read_text(encoding="utf-8"))
    looks_protected = set(looks_doc["targets"]["ground"]) | set(looks_doc["targets"]["paved"])
    legacy = _capture_or_load_legacy_map(ts)

    foreign = [
        n for n in range(BASE, END)
        if ts["tileMeta"][n].get("label")
        and ts["tileMeta"][n].get("label") not in ("", "빈 칸")
        and not str(ts["tileMeta"][n].get("label")).startswith("버들항 v2 바닥")
    ]
    if foreign:
        raise RuntimeError(f"Reserved block {BASE}..{END-1} contains foreign tile {foreign[0]}: {ts['tileMeta'][foreign[0]]}")

    pins: dict[str, int] = json.loads(PINS_PATH.read_text(encoding="utf-8"))["cells"] if PINS_PATH.is_file() else {}
    nxt = max(pins.values(), default=BASE - 1) + 1

    writes: dict[int, Image.Image] = {}
    meta_writes: dict[int, dict] = {}

    def alloc_slot(key: str, im: Image.Image, label: str, desc: str, tags: list[str], role: str = "terrain") -> int:
        nonlocal nxt
        if key in pins:
            tid = pins[key]
        else:
            tid = nxt
            pins[key] = tid
            nxt += 1
        if tid >= END:
            raise RuntimeError(f"Exceeded reserved slice {BASE}..{END-1} at {key}")
        writes[tid] = im
        meta_writes[tid] = {
            "label": f"버들항 v2 바닥 · {label}",
            "description": f"{desc} ({GATE_NOTE})",
            "role": role,
            "passage": "passable",
            "defaultLayer": "lower",
            "tags": ["버들항", *tags],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "auto",
        }
        return tid

    # ------------------------------------------------------------------
    # A) 4x4 Seamless Meadow Grass (`beodeul_meadow_4x4` — independent of #737!)
    # ------------------------------------------------------------------
    grass_im = Image.open(PIECES_DIR / "bd-v2-ter-meadow-grass.png").convert("RGBA")
    grass_cells = [
        grass_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
        for cy in range(4)
        for cx in range(4)
    ]
    grass_tids: list[int] = []
    for idx in range(16):
        cx, cy = idx % 4, idx // 4
        tid = alloc_slot(
            f"bdv2:ter:grass:{cy}_{cx}",
            grass_cells[idx],
            f"풀밭 4×4 ({cx+1},{cy+1})",
            "4×4(64px) 주기로 심리스 이어지는 저대비 버들항 풀밭 바탕.",
            ["grass", "풀밭", "잔디", "바닥"],
            role="ground",
        )
        grass_tids.append(tid)

    legacy_grass_all = legacy["tileGroups"].get("beodeul:grass", [737])
    meadow_autotile = {
        "id": "beodeul_meadow_4x4",
        "name": "버들항 풀밭 (4×4)",
        "neighborhood": 8,
        "memberTileIds": list(grass_tids),
        "connectTileIds": sorted(set(grass_tids) | set(legacy_grass_all)),
        "variantMap": {str(m): grass_tids[0] for m in range(256)},
        "interiorVariants": [grass_tids],
        "phaseVariants": {
            "w": 4,
            "h": 4,
            "maps": [{str(cm): grass_tids[p] for cm in AT.CANON} for p in range(16)],
        },
        "layer": "lower",
        "edgeConnects": True,
    }

    # ------------------------------------------------------------------
    # B) 10 47-Blob + 4x4 (16-body) Outdoor Autotiles
    # ------------------------------------------------------------------
    built_autotiles: dict[str, dict] = {"beodeul_meadow_4x4": meadow_autotile}
    built_group_tids: dict[str, list[int]] = {}
    saved_bodies_by_slug: dict[str, list[int]] = {}

    for at_slug, aid, tgid, ko_name, edge_conn, role_str, extra_tags in AUTOTILE_TARGETS:
        at_dir = AUTOTILE_DIR / at_slug
        canon_imgs = {m: Image.open(at_dir / f"m{m:03d}.png").convert("RGBA") for m in AT.CANON}
        body_imgs = [Image.open(at_dir / f"b{i:02d}.png").convert("RGBA") for i in range(16)]

        if at_slug == "yard-flag-dirt":
            bodies_tids = list(saved_bodies_by_slug["yard-flag"])
        else:
            bodies_tids = []
            for b_idx in range(16):
                tid = alloc_slot(
                    f"bdv2:at:{at_slug}:b{b_idx:02d}",
                    body_imgs[b_idx],
                    f"{ko_name} 속칸 ({b_idx % 4 + 1},{b_idx // 4 + 1})",
                    f"{ko_name} 4×4(64px) 심리스 속칸 변형.",
                    ["오토타일", *extra_tags, "바닥"],
                    role=role_str,
                )
                bodies_tids.append(tid)
            saved_bodies_by_slug[at_slug] = bodies_tids

        tmap: dict[int, int] = {}
        for m in AT.CANON:
            if m == 255:
                tmap[255] = bodies_tids[0]
                continue
            tid = alloc_slot(
                f"bdv2:at:{at_slug}:m{m:03d}",
                canon_imgs[m],
                f"{ko_name} (모양 {m})",
                f"{ko_name} 8방 47-블롭 오토타일 가장자리/모서리 칸.",
                ["오토타일", *extra_tags, "바닥"],
                role=role_str,
            )
            tmap[m] = tid

        # In-place update ONLY for legacy cells NOT protected by `beodeulLooks.json`!
        old_info = legacy["autotiles"].get(aid)
        old_members: list[int] = list(old_info["memberTileIds"]) if old_info else []
        old_connect: list[int] = list(old_info["connectTileIds"]) if old_info else []
        if old_info:
            old_nb = old_info.get("neighborhood", 4)
            old_vm = old_info.get("variantMap") or {}
            old_iv = (old_info.get("interiorVariants") or [[]])[0] if old_info.get("interiorVariants") else []
            written_legacy: set[int] = set()
            for bi, old_btid in enumerate(old_iv):
                if isinstance(old_btid, int) and old_btid >= 0 and old_btid not in looks_protected:
                    writes[old_btid] = body_imgs[bi % 16]
                    written_legacy.add(old_btid)
            if old_nb == 4:
                for m4 in range(16):
                    ltid = old_vm.get(str(m4))
                    if isinstance(ltid, int) and ltid >= 0 and ltid not in written_legacy and ltid not in looks_protected:
                        cm = _convex_canon_for_4bit(m4)
                        writes[ltid] = body_imgs[0] if cm == 255 else canon_imgs[cm]
                        written_legacy.add(ltid)
            else:
                for m in AT.CANON:
                    ltid = old_vm.get(str(m))
                    if isinstance(ltid, int) and ltid >= 0 and ltid not in written_legacy and ltid not in looks_protected:
                        writes[ltid] = body_imgs[0] if m == 255 else canon_imgs[m]
                        written_legacy.add(ltid)

        new_core_members = set(tmap.values()) | set(bodies_tids)
        all_members = sorted(new_core_members | set(old_members))
        all_connect = sorted(set(all_members) | set(old_connect))

        at_entry: dict = {
            "id": aid,
            "name": ko_name,
            "neighborhood": 8,
            "memberTileIds": all_members,
            "connectTileIds": all_connect,
            "variantMap": {str(m): tmap[AT.canon(m)] for m in range(256)},
            "interiorVariants": [bodies_tids],
            "phaseVariants": {
                "w": 4,
                "h": 4,
                "maps": [{"255": bodies_tids[p]} for p in range(16)],
            },
            "layer": "lower",
        }
        if edge_conn:
            at_entry["edgeConnects"] = True

        built_autotiles[aid] = at_entry
        if tgid:
            old_tg_tids = legacy["tileGroups"].get(tgid, [])
            ordered = list(dict.fromkeys(bodies_tids + [tmap[m] for m in AT.CANON if m != 255] + old_tg_tids))
            built_group_tids[tgid] = ordered

    # Cross-connect road <-> plaza (including legacy beodeul:plaza #1509!)
    legacy_plaza_tids = legacy["tileGroups"].get("beodeul:plaza", [1509])
    road_at = built_autotiles["beodeul_road_autotile"]
    plaza_at = built_autotiles["beodeul_plaza_autotile"]
    road_and_plaza = sorted(set(road_at["connectTileIds"]) | set(plaza_at["memberTileIds"]) | set(legacy_plaza_tids))
    road_at["connectTileIds"] = road_and_plaza
    plaza_at["connectTileIds"] = road_and_plaza

    built_autotiles["beodeul_yard_dirt"]["connectTileIds"] = sorted(
        set(built_autotiles["beodeul_yard_dirt"]["connectTileIds"])
        | set(built_autotiles["beodeul_yard_flag"]["memberTileIds"])
        | set(built_autotiles["beodeul_yard_flag_dirt"]["memberTileIds"])
    )
    built_autotiles["beodeul_yard_flag_dirt"]["connectTileIds"] = sorted(
        set(built_autotiles["beodeul_yard_flag_dirt"]["connectTileIds"])
        | set(built_autotiles["beodeul_yard_flag"]["memberTileIds"])
    )

    print(f"Allocated {nxt - BASE}/{RESERVED} slots ({BASE}..{nxt - 1}); total sheet cell writes={len(writes)}")
    if args.dry:
        return

    sheet_im = Image.open(SHEET_PNG).convert("RGBA")
    for tid, cim in writes.items():
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(cim, (rx * T, ry * T))

    for tid, mobj in meta_writes.items():
        ts["passability"][tid] = dict(PASS)
        ts["priority"][tid] = "lower"
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    seen_at: set[str] = set()
    next_ats: list[dict] = [built_autotiles["beodeul_meadow_4x4"]]
    seen_at.add("beodeul_meadow_4x4")
    for g in ts.get("autotileGroups", []):
        gid = g["id"]
        if gid in seen_at:
            continue
        if gid in built_autotiles:
            next_ats.append(built_autotiles[gid])
            seen_at.add(gid)
            if gid == "beodeul_road_autotile" and "beodeul_plaza_autotile" not in seen_at:
                next_ats.append(built_autotiles["beodeul_plaza_autotile"])
                seen_at.add("beodeul_plaza_autotile")
        else:
            next_ats.append(g)
            seen_at.add(gid)
    for gid, ag in built_autotiles.items():
        if gid not in seen_at:
            next_ats.append(ag)
    ts["autotileGroups"] = next_ats

    for g in ts.get("tileGroups", []):
        gid = g["id"]
        if gid in built_group_tids:
            g["tileIds"] = built_group_tids[gid]

    orig_sheet_bytes = SHEET_PNG.read_bytes()
    try:
        sheet_im.save(SHEET_PNG, optimize=True)
        rtp_check.require_credit(SHEET_PNG)
    except Exception:
        SHEET_PNG.write_bytes(orig_sheet_bytes)
        raise
    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PINS_PATH.write_text(
        json.dumps({"version": 1, "base": BASE, "reserved": RESERVED, "cells": dict(sorted(pins.items(), key=lambda kv: kv[1]))}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"BAKED Beodeul v2 outdoor floors & 47-blob autotiles -> {SHEET_PNG.relative_to(ROOT)} (credit verified, {GATE_NOTE})")


if __name__ == "__main__":
    main()
