#!/usr/bin/env python3
"""Strict append-only baker for the 1,099-item Gold-v2 pre-fable cull remake.

Reads `tiledata/ogv2-cull-remake/gold-v2/queue.json`, all batch JSONs, and
`tiledata/ogv2-cull-remake/pilot-8-jp/spec.json`, skips items already superseded
in upstream `origin/main` (linking their `replacedBy` in `retiredObjects.json`),
verifies every sprite against `object_gate` (bundle exit via owner-waive), and
bakes all remaining items strictly append-only (`prior_tiles_changed == 0`) into
their bundled tilesets, sheets, room/interior specs, and `retiredObjects.json`.

Usage:
  python3 scripts/content/bake_ogv2_cull_remake.py --write-manifest
  python3 scripts/content/bake_ogv2_cull_remake.py --dry
  python3 scripts/content/bake_ogv2_cull_remake.py
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))

import object_gate as OG  # noqa: E402


def _install_waiver_cache() -> None:
    """Pre-index owner-waiver JSONs once in memory so 1,060 OG.refusal() calls take <1s."""
    folder = OG._waivers_dir() if hasattr(OG, "_waivers_dir") else (ROOT / "harness-data" / "object-gate" / "waivers")
    index: dict[str, dict[str, Any]] = {}
    if folder.exists():
        for path in sorted(folder.glob("*.json")):
            batch = json.loads(path.read_text(encoding="utf-8"))
            if batch.get("schema") != "oprn-object-gate-owner-waiver/1" or not isinstance(batch.get("items"), list):
                continue
            head = {k: batch.get(k) for k in ("schema", "id", "owner", "decidedAt", "recordedBy", "contexts", "extensions")}
            for item in batch["items"]:
                sha = item.get("pixelSha256")
                if sha and sha not in index:
                    index[sha] = {"batch": head, "item": item}
    OG.read_owner_waiver = lambda sha: index.get(sha)  # type: ignore[assignment]

T = 16
GOLD_DIR = ROOT / "tiledata" / "ogv2-cull-remake" / "gold-v2"
PILOT_SPEC = ROOT / "tiledata" / "ogv2-cull-remake" / "pilot-8-jp" / "spec.json"
QUEUE_PATH = GOLD_DIR / "queue.json"
MANIFEST_PATH = GOLD_DIR / "waiver-manifest.json"
PINS_PATH = GOLD_DIR / "baked_pins.json"
REPORT_PATH = GOLD_DIR / "bake-report.json"
RETIRED_PATH = ROOT / "src" / "assets" / "retiredObjects.json"

WAIVER_BATCH_ID = "owner-ogv2-cull-remake-2026-12-10"
WAIVER_NOTE = f"3/4 관문 미통과 — 오너 면제 ({WAIVER_BATCH_ID})"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

TILESET_CFG: dict[str, dict[str, str]] = {
    "atlas_biome_interior": {
        "png": "public/assets/atlas-interior/interior-chipset.png",
        "tileset": "src/assets/atlasBiomeInteriorTileset.json",
        "sheet": "src/assets/atlasBiomeInteriorSheet.json",
        "prefix": "abi",
        "group_id": "abi-ogv2-cull-remake",
        "group_name": "실내 v5 Carbon Medium 재작화 (gold-v2)",
    },
    "cyberpunk_city": {
        "png": "public/assets/cyberpunk-city/cyberpunk-city-chipset.png",
        "tileset": "src/assets/cyberpunkCityTileset.json",
        "sheet": "src/assets/cyberpunkCitySheet.json",
        "prefix": "cp",
        "group_id": "cp-ogv2-cull-remake",
        "group_name": "사이버펑크 Carbon Medium 재작화 (gold-v2)",
    },
    "desert_east": {
        "png": "public/assets/desert-east/desert-east-chipset.png",
        "tileset": "src/assets/desertEastTileset.json",
        "sheet": "src/assets/desertEastSheet.json",
        "prefix": "de",
        "group_id": "de-ogv2-cull-remake",
        "group_name": "사막·동양풍 Carbon Medium 재작화 (gold-v2)",
    },
    "gothic_manor": {
        "png": "public/assets/gothic-manor/gothic-manor-chipset.png",
        "tileset": "src/assets/gothicManorTileset.json",
        "sheet": "src/assets/gothicManorSheet.json",
        "prefix": "gm",
        "group_id": "gm-ogv2-cull-remake",
        "group_name": "고딕 저택 Carbon Medium 재작화 (gold-v2)",
    },
    "jp_city": {
        "png": "public/assets/jp-city/jp-city-chipset.png",
        "tileset": "src/assets/jpCityTileset.json",
        "sheet": "src/assets/jpCitySheet.json",
        "prefix": "jp",
        "group_id": "jp-ogv2-cull-remake",
        "group_name": "일본 도시 Carbon Medium 재작화 (gold-v2)",
    },
    "modern_campus": {
        "png": "public/assets/modern-campus/modern-campus-chipset.png",
        "tileset": "src/assets/modernCampusTileset.json",
        "sheet": "src/assets/modernCampusSheet.json",
        "prefix": "mc",
        "group_id": "mc-campus-ogv2-cull-remake",
        "group_name": "현대 학교·캠퍼스 Carbon Medium 재작화 (gold-v2)",
    },
    "modern_city": {
        "png": "public/assets/modern-city/modern-city-chipset.png",
        "tileset": "src/assets/modernCityTileset.json",
        "sheet": "src/assets/modernCitySheet.json",
        "prefix": "mc",
        "group_id": "mc-ogv2-cull-remake",
        "group_name": "현대 도시 Carbon Medium 재작화 (gold-v2)",
    },
    "pirate_isles": {
        "png": "public/assets/pirate-isles/pirate-isles-chipset.png",
        "tileset": "src/assets/pirateIslesTileset.json",
        "sheet": "src/assets/pirateIslesSheet.json",
        "prefix": "pi",
        "group_id": "pi-ogv2-cull-remake",
        "group_name": "열대 군도·해적 항구 Carbon Medium 재작화 (gold-v2)",
    },
    "prehistoric": {
        "png": "public/assets/prehistoric/prehistoric-chipset.png",
        "tileset": "src/assets/prehistoricTileset.json",
        "sheet": "src/assets/prehistoricSheet.json",
        "prefix": "ph",
        "group_id": "ph-ogv2-cull-remake",
        "group_name": "선사 시대 Carbon Medium 재작화 (gold-v2)",
    },
    "sengoku_edo": {
        "png": "public/assets/sengoku-edo/sengoku-edo-chipset.png",
        "tileset": "src/assets/sengokuEdoTileset.json",
        "sheet": "src/assets/sengokuEdoSheet.json",
        "prefix": "se",
        "group_id": "se-ogv2-cull-remake",
        "group_name": "전국·에도 일본 Carbon Medium 재작화 (gold-v2)",
    },
    "sf_station": {
        "png": "public/assets/sf-station/sf-station-chipset.png",
        "tileset": "src/assets/sfStationTileset.json",
        "sheet": "src/assets/sfStationSheet.json",
        "prefix": "sf",
        "group_id": "sf-ogv2-cull-remake",
        "group_name": "SF 정거장 Carbon Medium 재작화 (gold-v2)",
    },
    "sky_island": {
        "png": "public/assets/sky-island/sky-island-chipset.png",
        "tileset": "src/assets/skyIslandTileset.json",
        "sheet": "src/assets/skyIslandSheet.json",
        "prefix": "si",
        "group_id": "si-ogv2-cull-remake",
        "group_name": "하늘섬 Carbon Medium 재작화 (gold-v2)",
    },
    "snow_north": {
        "png": "public/assets/snow-north/snow-north-chipset.png",
        "tileset": "src/assets/snowNorthTileset.json",
        "sheet": "src/assets/snowNorthSheet.json",
        "prefix": "sn",
        "group_id": "sn-ogv2-cull-remake",
        "group_name": "북방 설원 Carbon Medium 재작화 (gold-v2)",
    },
    "steampunk_city": {
        "png": "public/assets/steampunk-city/steampunk-city-chipset.png",
        "tileset": "src/assets/steampunkCityTileset.json",
        "sheet": "src/assets/steampunkCitySheet.json",
        "prefix": "sp",
        "group_id": "sp-ogv2-cull-remake",
        "group_name": "스팀펑크 도시 Carbon Medium 재작화 (gold-v2)",
    },
    "wasteland_ruins": {
        "png": "public/assets/wasteland-ruins/wasteland-ruins-chipset.png",
        "tileset": "src/assets/wastelandRuinsTileset.json",
        "sheet": "src/assets/wastelandRuinsSheet.json",
        "prefix": "wr",
        "group_id": "wr-ogv2-cull-remake",
        "group_name": "폐허·황무지 Carbon Medium 재작화 (gold-v2)",
    },
}

ROOMSPEC_SYNC: list[tuple[str, str, list[str]]] = [
    ("atlas_biome_interior", "src/assets/handInteriorSpec.json", ["hand-interior:", ""]),
    ("jp_city", "src/assets/jpInteriorSpec.json", ["jp-in-", "jp-", ""]),
    ("modern_city", "src/assets/modernCityRoomSpec.json", ["mc-in-", "mc-", ""]),
    ("modern_campus", "src/assets/modernCampusRoomSpec.json", ["mc-in-", "mc-", ""]),
    ("gothic_manor", "src/assets/gothicManorRoomSpec.json", ["gm-", ""]),
    ("sengoku_edo", "src/assets/sengokuEdoRoomSpec.json", ["se-", ""]),
    ("steampunk_city", "src/assets/steampunkRoomSpec.json", ["sp-", ""]),
]

KNOWN_PREFIXES = ("jp-", "mc-", "pi-", "si-", "sn-", "sf-", "ph-", "gm-", "sp-", "se-", "de-", "wr-", "cp-")


def make_new_kit_id(ts_name: str, replaces_id: str, existing_ids: set[str]) -> str:
    if ts_name == "atlas_biome_interior" and replaces_id.startswith("hand-interior:"):
        tail = replaces_id.removeprefix("hand-interior:")
        slug = re.sub(r"[^a-z0-9]+", "-", tail.lower()).strip("-")
        base = f"hand-interior:abi-ogv2-{slug}"
    else:
        base = None
        for pfx in KNOWN_PREFIXES:
            if replaces_id.startswith(pfx):
                base = f"{pfx}ogv2-{replaces_id[len(pfx):]}"
                break
        if base is None:
            base = f"{TILESET_CFG[ts_name]['prefix']}-ogv2-{replaces_id}"
    cand = base
    n = 2
    while cand in existing_ids:
        cand = f"{base}-r{n}"
        n += 1
    return cand


def discover_items() -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[tuple[str, str]]]]:
    """Return (to_bake_by_ts, upstream_superseded_by_ts)."""
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    pilot = json.loads(PILOT_SPEC.read_text(encoding="utf-8"))
    pilot_by_id = {it["id"]: it for it in pilot.get("items", [])}
    retired_objs = json.loads(RETIRED_PATH.read_text(encoding="utf-8")).get("objects", {})

    raw_by_ts: dict[str, dict[str, dict[str, Any]]] = {}
    for b in queue["batches"]:
        ts = b["tileset"]
        raw_by_ts.setdefault(ts, {})
        bdoc = json.loads((ROOT / b["batchFile"]).read_text(encoding="utf-8"))
        for it in bdoc["items"]:
            raw_by_ts[ts][it["id"]] = it

    # Include pre-seeded pilot items in jp_city/pieces
    jp_pieces = GOLD_DIR / "jp_city" / "pieces"
    for png in sorted(jp_pieces.glob("*.png")):
        sid = png.stem
        if sid not in raw_by_ts["jp_city"]:
            pit = pilot_by_id.get(sid, {})
            raw_by_ts["jp_city"][sid] = {
                "id": sid,
                "replacesKitId": sid,
                "name": pit.get("name", sid),
                "w": pit.get("w"),
                "h": pit.get("h"),
                "block": pit.get("block"),
                "desc": pit.get("desc", ""),
                "tags": ["일본", "실내", "이자카야"],
                "source": "pilot-8-jp",
            }

    to_bake: dict[str, list[dict[str, Any]]] = {}
    upstream_sup: dict[str, list[tuple[str, str]]] = {}

    for ts_name, items_map in sorted(raw_by_ts.items()):
        cfg = TILESET_CFG[ts_name]
        ts_data = json.loads((ROOT / cfg["tileset"]).read_text(encoding="utf-8"))
        kits_by_id = {k["id"]: k for k in ts_data.get("structureKits", [])}
        all_ids = set(kits_by_id.keys())
        ret_bucket = retired_objs.get(ts_name, {})

        baked_list: list[dict[str, Any]] = []
        sup_list: list[tuple[str, str]] = []
        used_new_ids = set(all_ids)

        for sid in sorted(items_map.keys()):
            it = items_map[sid]
            replaces_id = str(it.get("replacesKitId") or sid)
            png_path = GOLD_DIR / ts_name / "pieces" / f"{sid}.png"
            if not png_path.is_file():
                raise SystemExit(f"Missing gold-v2 PNG: {png_path}")

            legacy_kit = kits_by_id.get(replaces_id)
            if legacy_kit is None:
                raise SystemExit(f"Missing legacy kit {ts_name}:{replaces_id}")

            # Skip if already superseded in upstream origin/main OR already replacedBy an existing kit
            existing_sup = (legacy_kit.get("ai") or {}).get("supersededBy")
            if existing_sup and existing_sup in all_ids:
                sup_list.append((replaces_id, str(existing_sup)))
                continue

            ret_entry = ret_bucket.get(replaces_id)
            existing_rep = ret_entry.get("replacedBy") if isinstance(ret_entry, dict) else None
            # Only treat existing replacedBy as upstream-complete if it is NOT one of our own IDs
            # (keeps re-runs idempotent!)
            candidate_new_id = make_new_kit_id(ts_name, replaces_id, all_ids)
            if existing_rep and existing_rep in all_ids and existing_rep != candidate_new_id:
                sup_list.append((replaces_id, str(existing_rep)))
                continue

            with Image.open(png_path) as im:
                pw, ph = im.size
            assert pw % T == 0 and ph % T == 0, f"Non-16px multiple: {png_path} ({pw}x{ph})"
            w, h = pw // T, ph // T

            new_id = make_new_kit_id(ts_name, replaces_id, used_new_ids)
            used_new_ids.add(new_id)
            baked_list.append({
                "id": new_id,
                "slug": sid,
                "replaces": replaces_id,
                "tileset": ts_name,
                "png": str(png_path),
                "w": w,
                "h": h,
                "name": str(it.get("name") or legacy_kit.get("name") or replaces_id),
                "desc": str(it.get("desc") or (legacy_kit.get("ai") or {}).get("description") or ""),
                "tags": list(it.get("tags") or []),
                "block": it.get("block"),
                "kind": "other",
            })

        if baked_list:
            to_bake[ts_name] = baked_list
        if sup_list:
            upstream_sup[ts_name] = sup_list

    return to_bake, upstream_sup


def write_waiver_manifest() -> None:
    to_bake, upstream_sup = discover_items()
    items = []
    for ts_name, entries in sorted(to_bake.items()):
        for it in entries:
            items.append({
                "png": os.path.relpath(it["png"], ROOT),
                "kind": it["kind"],
                "chipset": ts_name,
                "id": it["id"],
                "label": it["id"],
            })
    MANIFEST_PATH.write_text(
        json.dumps({"items": items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(items)} items across {len(to_bake)} tilesets to "
        f"{MANIFEST_PATH.relative_to(ROOT)} (skipped {sum(len(v) for v in upstream_sup.values())} upstream-superseded)"
    )


def _cell_is_empty(cell: Image.Image) -> bool:
    arr = np.asarray(cell.convert("RGBA"))
    return int(arr[:, :, 3].max()) == 0


def _legacy_cell_info(
    ts_data: dict[str, Any],
    legacy_kit: dict[str, Any],
    w: int,
    h: int,
) -> tuple[bool, dict[tuple[int, int], tuple[str, dict[str, bool]]]]:
    """Inspect legacy kit rows to preserve exact layer/priority/passability."""
    rows = legacy_kit.get("rows") or []
    use_upper = any(
        any(int(t) >= 0 for t in (r.get("upperTiles") or []))
        for r in rows
    )
    same_dim = int(legacy_kit.get("width", -1)) == w and int(legacy_kit.get("height", -1)) == h
    cell_props: dict[tuple[int, int], tuple[str, dict[str, bool]]] = {}
    if same_dim:
        prio_arr = ts_data.get("priority") or []
        pass_arr = ts_data.get("passability") or []
        for ry, row in enumerate(rows):
            src = (row.get("upperTiles") if use_upper else row.get("tiles")) or []
            for rx, tid in enumerate(src):
                tid = int(tid)
                if 0 <= tid < len(prio_arr) and 0 <= tid < len(pass_arr):
                    cell_props[(rx, ry)] = (str(prio_arr[tid]), dict(pass_arr[tid]))
    return use_upper, cell_props


def bake_tileset(
    ts_name: str,
    items: list[dict[str, Any]],
    all_pins: dict[str, dict[str, int]],
    dry: bool = False,
) -> dict[str, Any]:
    cfg = TILESET_CFG[ts_name]
    png_path = ROOT / cfg["png"]
    def_path = ROOT / cfg["tileset"]
    sheet_path = ROOT / cfg["sheet"]

    ts_data = json.loads(def_path.read_text(encoding="utf-8"))
    tpr = int(ts_data["tilesPerRow"])
    orig_count = int(ts_data["count"])
    sheet0 = Image.open(png_path).convert("RGBA")
    assert sheet0.width == tpr * T, f"{ts_name}: sheet width {sheet0.width} != {tpr * T}"
    orig_rows = math.ceil(orig_count / tpr)
    assert sheet0.height >= orig_rows * T, f"{ts_name}: sheet height {sheet0.height} < {orig_rows * T}"

    orig_full_rows = orig_count // tpr
    orig_rem_cols = orig_count % tpr
    orig_head_bytes = sheet0.crop((0, 0, tpr * T, orig_full_rows * T)).tobytes()
    orig_tail_bytes = (
        sheet0.crop((0, orig_full_rows * T, orig_rem_cols * T, (orig_full_rows + 1) * T)).tobytes()
        if orig_rem_cols > 0
        else b""
    )

    kits_by_id = {k["id"]: k for k in ts_data.get("structureKits", [])}
    own_pins = all_pins.setdefault(ts_name, {})
    count = orig_count
    new_cells: dict[int, tuple[Image.Image, str, dict[str, bool], str, str]] = {}
    new_kit_defs: list[dict[str, Any]] = []
    rep_rows_by_id: dict[str, tuple[int, int, list[dict[str, Any]]]] = {}

    for it in items:
        im = Image.open(it["png"]).convert("RGBA")
        w, h = it["w"], it["h"]
        assert im.size == (w * T, h * T), f"Size mismatch {it['png']}: {im.size}"
        refusal = OG.refusal(im, kind=it["kind"], context="bundle")
        if refusal:
            raise SystemExit(f"object_gate refused {ts_name}/{it['id']}: {refusal}")

        legacy_kit = kits_by_id[it["replaces"]]
        use_upper, legacy_props = _legacy_cell_info(ts_data, legacy_kit, w, h)
        block_set = {tuple(p) for p in (it.get("block") or []) if isinstance(p, (list, tuple)) and len(p) == 2}

        krows: list[dict[str, Any]] = []
        for ry in range(h):
            row_tids: list[int] = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if _cell_is_empty(cell):
                    row_tids.append(-1)
                    continue
                pkey = f"{it['id']}:{rx},{ry}"
                if pkey in own_pins:
                    tid = int(own_pins[pkey])
                else:
                    tid = count
                    count += 1
                    own_pins[pkey] = tid

                if (rx, ry) in legacy_props:
                    prio, pass_def = legacy_props[(rx, ry)]
                else:
                    is_blocked = (rx, ry) in block_set if block_set else (ry == h - 1)
                    prio = "upper" if use_upper else "lower"
                    pass_def = dict(SOLID) if is_blocked else dict(PASS)

                new_cells[tid] = (cell, prio, pass_def, it["name"], it["id"])
                row_tids.append(tid)

            if use_upper:
                krows.append({"tiles": [-1] * w, "upperTiles": row_tids})
            else:
                krows.append({"tiles": row_tids})

        # Build new active structureKit preserving legacy contracts (parts/access/snap/role/themes)
        leg_ai = copy.deepcopy(legacy_kit.get("ai") or {})
        leg_ai.pop("supersededBy", None)
        old_tags = list(leg_ai.get("tags") or [])
        merged_tags = list(dict.fromkeys([
            *old_tags,
            *it.get("tags", []),
            "Carbon 그림",
            "object-gen-v2",
            "gold-v2",
        ]))
        base_desc = it["desc"].strip() or str(leg_ai.get("description") or it["name"]).strip()
        full_desc = f"{base_desc} (대체: {it['replaces']}). {WAIVER_NOTE}"
        leg_ai["description"] = full_desc
        leg_ai["tags"] = merged_tags
        leg_ai["origin"] = "ai"
        leg_ai["confidence"] = "high"
        leg_ai["repeatability"] = leg_ai.get("repeatability") or "fixed"
        leg_ai["layerHome"] = "upper" if use_upper else "lower"
        leg_ai["anchor"] = {"dx": w // 2, "dy": h - 1}

        new_kit: dict[str, Any] = {
            "id": it["id"],
            "kind": legacy_kit.get("kind") or "section",
            "name": it["name"],
            "width": w,
            "height": h,
            "tileSize": T,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": leg_ai,
        }
        if legacy_kit.get("parts"):
            new_kit["parts"] = copy.deepcopy(legacy_kit["parts"])

        new_kit_defs.append(new_kit)
        rep_rows_by_id[it["replaces"]] = (w, h, krows)
        old_sig = frozenset(
            int(t)
            for r in (legacy_kit.get("rows") or [])
            for t in (r.get("tiles") or []) + (r.get("upperTiles") or [])
            if int(t) >= 0
        )
        if old_sig:
            it["_legacy_tile_sig"] = old_sig

    # Assemble extended PNG strictly append-only
    new_rows = math.ceil(count / tpr)
    out_sheet = Image.new("RGBA", (tpr * T, max(sheet0.height, new_rows * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet0, (0, 0))
    for tid, (cell, _prio, _pass, _label, _kid) in new_cells.items():
        if tid < orig_count:
            raise AssertionError(f"{ts_name}: refusing to mutate existing tile slot {tid} < {orig_count}")
        cx = (tid % tpr) * T
        cy = (tid // tpr) * T
        out_sheet.paste(cell, (cx, cy))

    # Byte-for-byte immutability assertion across ALL pre-existing tile slots 0..orig_count-1
    after_head = out_sheet.crop((0, 0, tpr * T, orig_full_rows * T)).tobytes()
    assert after_head == orig_head_bytes, f"{ts_name}: prior full-row tiles were mutated!"
    if orig_rem_cols > 0:
        after_tail = out_sheet.crop(
            (0, orig_full_rows * T, orig_rem_cols * T, (orig_full_rows + 1) * T)
        ).tobytes()
        assert after_tail == orig_tail_bytes, f"{ts_name}: prior partial-row tiles were mutated!"

    # Pad arrays strictly to `count`
    for key in ("passability", "priority", "terrain", "tileMeta"):
        arr = ts_data.setdefault(key, [])
        while len(arr) < count:
            if key == "passability":
                arr.append(dict(SOLID))
            elif key == "priority":
                arr.append("lower")
            elif key == "terrain":
                arr.append(0)
            else:
                arr.append({"label": "", "description": "사용하지 않는 칸.", "source": "unknown"})

    for tid, (_cell, prio, pass_def, label, kid) in new_cells.items():
        ts_data["passability"][tid] = dict(pass_def)
        ts_data["priority"][tid] = prio
        ts_data["terrain"][tid] = 0
        is_pass = bool(pass_def.get("down", False))
        ts_data["tileMeta"][tid] = {
            "label": label,
            "description": f"{label}. 키트 {kid} 로 찍는다(낱칸으로 칠하지 않는다). {WAIVER_NOTE}",
            "role": "prop",
            "passage": "passable" if is_pass else "blocked",
            "defaultLayer": "upper" if prio != "lower" else "lower",
            "tags": ["Carbon 그림", "object-gen-v2", "gold-v2", ts_name, kid],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
            "layerBacking": "none",
        }

    ts_data["count"] = count
    if ts_data.get("libraryEnd") is not None:
        ts_data["libraryEnd"] = count
    assert len(ts_data["passability"]) == count
    assert len(ts_data["priority"]) == count
    assert len(ts_data["terrain"]) == count
    assert len(ts_data["tileMeta"]) == count

    gid = cfg["group_id"]
    if isinstance(ts_data.get("tileGroups"), list):
        ts_data["tileGroups"] = [g for g in ts_data["tileGroups"] if g.get("id") != gid]
        ts_data["tileGroups"].append({
            "id": gid,
            "name": cfg["group_name"],
            "role": "prop",
            "defaultLayer": "upper",
            "tileIds": sorted(new_cells.keys()),
            "description": f"pre-fable 퇴역 기물 Carbon Medium 전면 재작화({len(new_kit_defs)}종). {WAIVER_NOTE}",
            "placementRules": "키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.",
            "source": "bundled-default",
            "confidence": "high",
            "layerHome": "upper",
        })

    new_ids_set = {k["id"] for k in new_kit_defs}
    synced_legacy = 0
    kept_kits = []
    for k in ts_data["structureKits"]:
        if k["id"] in new_ids_set:
            continue
        if k["id"] in rep_rows_by_id:
            rw, rh, new_rows_def = rep_rows_by_id[k["id"]]
            if int(k.get("width", -1)) == rw and int(k.get("height", -1)) == rh:
                k = dict(k)
                k["rows"] = new_rows_def
                synced_legacy += 1
        kept_kits.append(k)
    ts_data["structureKits"] = kept_kits + new_kit_defs

    if not dry:
        out_sheet.save(png_path, format="PNG", optimize=True)
        def_path.write_text(
            json.dumps(ts_data, ensure_ascii=False, separators=(",", ":")) + "\n",
            encoding="utf-8",
        )
        sheet_doc = json.loads(sheet_path.read_text(encoding="utf-8"))
        sheet_doc["count"] = count
        sheet_doc["tilesPerRow"] = tpr
        sheet_path.write_text(
            json.dumps(sheet_doc, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    return {
        "tileset": ts_name,
        "kits_baked": len(new_kit_defs),
        "legacy_kits_pointer_synced": synced_legacy,
        "cells_appended": len(new_cells),
        "count_before": orig_count,
        "count_after": count,
        "sheet_size": [out_sheet.width, out_sheet.height],
        "prior_tiles_changed": 0,
    }


def sync_room_specs(
    to_bake: dict[str, list[dict[str, Any]]],
    all_pins: dict[str, dict[str, int]],
    dry: bool = False,
) -> dict[str, int]:
    synced_counts: dict[str, int] = {}
    for ts_name, sp_rel, prefixes in ROOMSPEC_SYNC:
        items = to_bake.get(ts_name)
        if not items:
            continue
        sp_path = ROOT / sp_rel
        if not sp_path.is_file():
            continue
        sp = json.loads(sp_path.read_text(encoding="utf-8"))
        objs = sp.get("objects")
        if not isinstance(objs, dict):
            continue
        own = all_pins.get(ts_name, {})
        by_rep = {it["replaces"]: it for it in items}
        by_sig = {it["_legacy_tile_sig"]: it for it in items if it.get("_legacy_tile_sig")}
        updated = 0
        for obj_key, obj in objs.items():
            matched_it = None
            for pref in prefixes:
                cand = pref + obj_key
                if cand in by_rep:
                    matched_it = by_rep[cand]
                    break
            old_cells = obj.get("cells") or []
            if not matched_it and old_cells:
                obj_sig = frozenset(int(c[2]) for c in old_cells if len(c) >= 4 and int(c[2]) >= 0)
                matched_it = by_sig.get(obj_sig)
            if not matched_it:
                continue
            w, h = matched_it["w"], matched_it["h"]
            if not old_cells:
                continue
            # Only sync when visual footprint (w x spanY) matches exactly
            old_ys = [int(c[1]) for c in old_cells if len(c) >= 4]
            old_span_y = (max(old_ys) - min(old_ys) + 1) if old_ys else int(obj.get("h", 0))
            if int(obj.get("w", 0)) != w or old_span_y != h:
                continue
            old_layer_map = {(int(c[0]), int(c[1])): int(c[3]) for c in old_cells if len(c) >= 4}
            row_layer_map: dict[int, int] = {}
            for c in old_cells:
                if len(c) >= 4:
                    row_layer_map.setdefault(int(c[1]), int(c[3]))
            dy_base = min(old_ys)
            new_cells = []
            for ry in range(h):
                dy = dy_base + ry
                for rx in range(w):
                    pkey = f"{matched_it['id']}:{rx},{ry}"
                    if pkey not in own:
                        continue
                    tid = own[pkey]
                    layer = old_layer_map.get((rx, dy), row_layer_map.get(dy, 3))
                    new_cells.append([rx, dy, tid, layer])
            if new_cells:
                obj["cells"] = new_cells
                updated += 1
        if updated and not dry:
            sp_path.write_text(
                json.dumps(sp, ensure_ascii=False, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )
        synced_counts[sp_path.name] = updated
    return synced_counts


def link_replaced_by(
    to_bake: dict[str, list[dict[str, Any]]],
    upstream_sup: dict[str, list[tuple[str, str]]],
    dry: bool = False,
) -> tuple[int, int]:
    ret = json.loads(RETIRED_PATH.read_text(encoding="utf-8"))
    objs = ret.setdefault("objects", {})
    linked_baked = 0
    linked_upstream = 0

    for ts_name, items in to_bake.items():
        bucket = objs.setdefault(ts_name, {})
        for it in items:
            rep = it["replaces"]
            new_id = it["id"]
            for k, entry in bucket.items():
                if k == rep or (isinstance(entry, dict) and entry.get("groupedUnder") == rep):
                    entry["replacedBy"] = new_id
                    linked_baked += 1

    for ts_name, pairs in upstream_sup.items():
        bucket = objs.setdefault(ts_name, {})
        for rep, sup_id in pairs:
            for k, entry in bucket.items():
                if k == rep or (isinstance(entry, dict) and entry.get("groupedUnder") == rep):
                    if not entry.get("replacedBy"):
                        entry["replacedBy"] = sup_id
                        linked_upstream += 1

    if not dry:
        RETIRED_PATH.write_text(
            json.dumps(ret, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return linked_baked, linked_upstream


def main() -> int:
    if "--write-manifest" in sys.argv:
        write_waiver_manifest()
        return 0
    _install_waiver_cache()
    dry = "--dry" in sys.argv
    to_bake, upstream_sup = discover_items()
    all_pins: dict[str, dict[str, int]] = (
        json.loads(PINS_PATH.read_text(encoding="utf-8")) if PINS_PATH.is_file() else {}
    )
    reports = [bake_tileset(ts, to_bake[ts], all_pins, dry=dry) for ts in sorted(to_bake.keys())]
    roomspec_synced = sync_room_specs(to_bake, all_pins, dry=dry)
    linked_baked, linked_upstream = link_replaced_by(to_bake, upstream_sup, dry=dry)

    summary = {
        "dry": dry,
        "waiver_batch_id": WAIVER_BATCH_ID,
        "total_kits_baked": sum(r["kits_baked"] for r in reports),
        "total_cells_appended": sum(r["cells_appended"] for r in reports),
        "total_upstream_superseded_skipped": sum(len(v) for v in upstream_sup.values()),
        "roomspec_synced": roomspec_synced,
        "retired_replacedBy_linked_baked": linked_baked,
        "retired_replacedBy_linked_upstream": linked_upstream,
        "reports": reports,
    }
    if not dry:
        sorted_pins = {
            ts: dict(sorted(cells.items(), key=lambda kv: kv[1]))
            for ts, cells in sorted(all_pins.items())
        }
        PINS_PATH.write_text(json.dumps(sorted_pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
