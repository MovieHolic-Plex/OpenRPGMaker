#!/usr/bin/env python3
"""Fallen Star (chrono-bell) P2 65종 object-gen-v2 통합 append-only 굽기.

대상 번들 3종 (strict append-only, 기존 칸 < count0 화소 변경 0):
  1) atlas_biome_interior (21종): handInteriorSpec.json objects[oid].cells + structureKits 포인터 교체
  2) beodeul_city         (43종): beodeulCityTileset.json structureKits 포인터 교체 (stone-bridge 하단 tiles 보존) +
                                  src/project/flagship/fallen/frozenTowns.json 타일 치환
  3) workshop:fallen-star-vessel (1종): src/project/flagship/fallenStarVessel.ts FS_VESSEL_PNG 교체

사용법:
  python3 scripts/content/bake_ogv2_fallen_p2.py spec
  python3 scripts/content/bake_ogv2_fallen_p2.py manifest
  python3 scripts/content/bake_ogv2_fallen_p2.py gate
  python3 scripts/content/bake_ogv2_fallen_p2.py bake [--dry]
"""
from __future__ import annotations

import base64
import io
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "ogv2-fallen-p2"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

ABI_PNG = ROOT / "public" / "assets" / "atlas-interior" / "interior-chipset.png"
ABI_TS = ROOT / "src" / "assets" / "atlasBiomeInteriorTileset.json"
ABI_SH = ROOT / "src" / "assets" / "atlasBiomeInteriorSheet.json"
ABI_RS = ROOT / "src" / "assets" / "handInteriorSpec.json"

BD_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
BD_TS = ROOT / "src" / "assets" / "beodeulCityTileset.json"
BD_SH = ROOT / "src" / "assets" / "beodeulCitySheet.json"

FROZEN_TOWNS = ROOT / "src" / "project" / "flagship" / "fallen" / "frozenTowns.json"
VESSEL_TS = ROOT / "src" / "project" / "flagship" / "fallenStarVessel.ts"

WAIVER_BATCH_ID = "owner-ogv2-fallen-p2-2026-11-29"
T = 16

# (tileset, kit_id, piece_id, gate_kind, w, h)
ITEMS: list[tuple[str, str, str, str, int, int]] = [
    # atlas_biome_interior (21)
    ("atlas_biome_interior", "hand-interior:wall sconce", "fs-p2-hi-wall-sconce", "wall_mounted", 1, 1),
    ("atlas_biome_interior", "hand-interior:hanging lantern", "fs-p2-hi-hanging-lantern", "wall_mounted", 1, 1),
    ("atlas_biome_interior", "hand-interior:stove", "fs-p2-hi-stove", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:kcounter 1x1", "fs-p2-hi-kcounter-1x1", "low_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:kcounter 2x1", "fs-p2-hi-kcounter-2x1", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:chopping block", "fs-p2-hi-chopping-block", "low_furniture", 1, 1),
    ("atlas_biome_interior", "hand-interior:armor bench", "fs-p2-hi-armor-bench", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:armor stand", "fs-p2-hi-armor-stand", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:shield wall", "fs-p2-hi-shield-wall", "wall_mounted", 2, 2),
    ("atlas_biome_interior", "hand-interior:bow rack", "fs-p2-hi-bow-rack", "tall_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:training dummy", "fs-p2-hi-training-dummy", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:grindstone", "fs-p2-hi-grindstone", "low_furniture", 1, 1),
    ("atlas_biome_interior", "hand-interior:keg rack", "fs-p2-hi-keg-rack", "container", 2, 2),
    ("atlas_biome_interior", "hand-interior:display potion", "fs-p2-hi-display-potion", "other", 1, 1),
    ("atlas_biome_interior", "hand-interior:globe", "fs-p2-hi-globe", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:stone bench", "fs-p2-hi-stone-bench", "low_furniture", 2, 1),
    ("atlas_biome_interior", "hand-interior:firewood bundle", "fs-p2-hi-firewood-bundle", "other", 1, 1),
    ("atlas_biome_interior", "hand-interior:firewood rack", "fs-p2-hi-firewood-rack", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:old doll", "fs-p2-hi-old-doll", "other", 1, 1),
    ("atlas_biome_interior", "hand-interior:cheese wheels", "fs-p2-hi-cheese-wheels", "other", 1, 1),
    ("atlas_biome_interior", "hand-interior:drip puddle", "fs-p2-hi-drip-puddle", "other", 1, 1),
    # beodeul_city (43)
    ("beodeul_city", "bd-pick-deep-forest-path-wild-b", "fs-p2-bd-deep-forest-path-wild-b", "organic", 1, 1),
    ("beodeul_city", "bd-pick-deep-forest-path-wild-c", "fs-p2-bd-deep-forest-path-wild-c", "organic", 1, 1),
    ("beodeul_city", "bd-pick-wheat-roman-road-wild-a", "fs-p2-bd-wheat-roman-road-wild-a", "organic", 1, 1),
    ("beodeul_city", "bd-pick-wheat-roman-road-wild-b", "fs-p2-bd-wheat-roman-road-wild-b", "organic", 1, 1),
    ("beodeul_city", "bd-pick-deep-forest-path-fern-a", "fs-p2-bd-deep-forest-path-fern-a", "organic", 1, 1),
    ("beodeul_city", "bd-pick-deep-forest-path-fern-b", "fs-p2-bd-deep-forest-path-fern-b", "organic", 1, 1),
    ("beodeul_city", "bd-pick-deep-forest-path-stump", "fs-p2-bd-deep-forest-path-stump", "organic", 1, 1),
    ("beodeul_city", "bd-pick-deep-forest-path-campfire", "fs-p2-bd-deep-forest-path-campfire", "other", 1, 1),
    ("beodeul_city", "bd-pick-swamp-stilt-snag", "fs-p2-bd-swamp-stilt-snag", "organic", 3, 4),
    ("beodeul_city", "bd-pick-riverside-mill-waterwheel", "fs-p2-bd-riverside-mill-waterwheel", "structure", 3, 4),
    ("beodeul_city", "bd-pick-riverside-mill-wheat-stooks-a", "fs-p2-bd-riverside-mill-wheat-stooks-a", "organic", 2, 2),
    ("beodeul_city", "bd-pick-sea-cave-fish-net", "fs-p2-bd-sea-cave-fish-net", "other", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-torch-wall", "fs-p2-bd-aqueduct-sewer-torch-wall", "wall_mounted", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-barrel", "fs-p2-bd-aqueduct-sewer-barrel", "container", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-crate", "fs-p2-bd-aqueduct-sewer-crate", "container", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-crate-stack", "fs-p2-bd-aqueduct-sewer-crate-stack", "container", 1, 2),
    ("beodeul_city", "bd-pick-mining-valley-crates", "fs-p2-bd-mining-valley-crates", "container", 2, 2),
    ("beodeul_city", "bd-pick-aqueduct-sewer-bucket", "fs-p2-bd-aqueduct-sewer-bucket", "container", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-valve-wheel", "fs-p2-bd-aqueduct-sewer-valve-wheel", "other", 1, 2),
    ("beodeul_city", "bd-pick-aqueduct-sewer-pipe-copper", "fs-p2-bd-aqueduct-sewer-pipe-copper", "structure", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-manifold-3", "fs-p2-bd-aqueduct-sewer-manifold-3", "structure", 3, 2),
    ("beodeul_city", "bd-pick-aqueduct-sewer-bones", "fs-p2-bd-aqueduct-sewer-bones", "other", 1, 1),
    ("beodeul_city", "bd-pick-aqueduct-sewer-rubble", "fs-p2-bd-aqueduct-sewer-rubble", "organic", 1, 1),
    ("beodeul_city", "bd-pick-dungeon-theme-rubble-heap", "fs-p2-bd-dungeon-theme-rubble-heap", "organic", 2, 2),
    ("beodeul_city", "bd-pick-dungeon-theme-armor-stand", "fs-p2-bd-dungeon-theme-armor-stand", "tall_furniture", 1, 2),
    ("beodeul_city", "bd-pick-dungeon-theme-waystone", "fs-p2-bd-dungeon-theme-waystone", "tall_furniture", 1, 2),
    ("beodeul_city", "bd-pick-dungeon-theme-cracked-floor", "fs-p2-bd-dungeon-theme-cracked-floor", "other", 2, 2),
    ("beodeul_city", "bd-pick-castle-catacombs-anvil-table", "fs-p2-bd-castle-catacombs-anvil-table", "low_furniture", 2, 2),
    ("beodeul_city", "bd-prop-bench_wood", "fs-p2-bd-prop-bench-wood", "low_furniture", 2, 1),
    ("beodeul_city", "bd-prop-lamp_crook", "fs-p2-bd-prop-lamp-crook", "tall_furniture", 1, 3),
    ("beodeul_city", "bd-pick-walled-market-hitching-rail", "fs-p2-bd-walled-market-hitching-rail", "structure", 3, 2),
    ("beodeul_city", "bd-pick-walled-market-trough", "fs-p2-bd-walled-market-trough", "container", 2, 2),
    ("beodeul_city", "bd-pick-walled-market-toll-booth", "fs-p2-bd-walled-market-toll-booth", "structure", 2, 4),
    ("beodeul_city", "bd-pick-fishing-port-drying-rack-b", "fs-p2-bd-fishing-port-drying-rack-b", "structure", 3, 2),
    ("beodeul_city", "bd-pick-fishing-port-upturned-boat", "fs-p2-bd-fishing-port-upturned-boat", "structure", 2, 2),
    ("beodeul_city", "bd-pick-mountain-pass-stone-bridge", "fs-p2-bd-mountain-pass-stone-bridge", "structure", 5, 4),
    ("beodeul_city", "bd-pick-snowfield-hut", "fs-p2-bd-snowfield-hut", "structure", 4, 5),
    ("beodeul_city", "bd-pick-snowfield-s2", "fs-p2-bd-snowfield-s2", "structure", 4, 5),
    ("beodeul_city", "bd-pick-snowfield-w3", "fs-p2-bd-snowfield-w3", "structure", 4, 5),
    ("beodeul_city", "bd-pick-swamp-stilt-pierhut", "fs-p2-bd-swamp-stilt-pierhut", "structure", 4, 5),
    ("beodeul_city", "bd-pick-snowfield-bath", "fs-p2-bd-snowfield-bath", "structure", 5, 6),
    ("beodeul_city", "bd-pick-snowfield-shed", "fs-p2-bd-snowfield-shed", "structure", 6, 6),
    ("beodeul_city", "bd-pick-wizard-tower-wizard-tower", "fs-p2-bd-wizard-tower-wizard-tower", "structure", 11, 16),
    # workshop (1)
    ("workshop", "workshop:fallen-star-vessel", "fs-p2-ws-fallen-star-vessel", "structure", 3, 2),
]

assert len(ITEMS) == 65, len(ITEMS)


def check_pixels(im: Image.Image, label: str, w: int, h: int) -> None:
    assert im.size == (w * T, h * T), f"{label}: size {im.size} != {(w * T, h * T)}"
    arr = np.asarray(im.convert("RGBA"))
    semi = int(((arr[:, :, 3] > 0) & (arr[:, :, 3] < 255)).sum())
    assert semi == 0, f"{label}: {semi} semi-transparent pixels"
    blk = int(((arr[:, :, 3] == 255) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
    assert blk == 0, f"{label}: {blk} pure #000000 pixels"


def write_spec() -> None:
    abi_ts = json.loads(ABI_TS.read_text(encoding="utf-8"))
    bd_ts = json.loads(BD_TS.read_text(encoding="utf-8"))
    abi_kits = {k["id"]: k for k in abi_ts["structureKits"]}
    bd_kits = {k["id"]: k for k in bd_ts["structureKits"]}
    spec_items = []
    for ts_id, kid, pid, _gk, w, h in ITEMS:
        if ts_id == "workshop":
            spec_items.append({
                "id": pid,
                "replaces": kid,
                "name": "떨어진 별의 관",
                "w": w,
                "h": h,
                "block": [[x, y] for y in range(h) for x in range(w)],
                "tags": ["workshop", "fallen-star", "P2"],
            })
            continue
        ts = abi_ts if ts_id == "atlas_biome_interior" else bd_ts
        k = (abi_kits if ts_id == "atlas_biome_interior" else bd_kits)[kid]
        block = []
        for ry, r in enumerate(k["rows"]):
            for layer_key in ("upperTiles", "tiles"):
                for rx, tid in enumerate(r.get(layer_key) or []):
                    if isinstance(tid, int) and 0 <= tid < len(ts["passability"]):
                        if not all(ts["passability"][tid].values()) and [rx, ry] not in block:
                            block.append([rx, ry])
        if not block:
            block = [[x, h - 1] for x in range(w)]
        spec_items.append({
            "id": pid,
            "replaces": f"{ts_id}/{kid}",
            "name": k.get("name", pid),
            "w": w,
            "h": h,
            "block": sorted(block, key=lambda b: (b[1], b[0])),
            "tags": [ts_id, "fallen-star", "P2"],
        })
    spec_obj = {
        "packId": "ogv2-fallen-p2",
        "title": "Fallen Star P2 Environment Props, Village Buildings & Hero Vessel Remake (object-gen-v2 Carbon Medium)",
        "summary": "65 object remakes across atlas_biome_interior (21), beodeul_city (43), and workshop:fallen-star-vessel (1).",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "tags": ["fantasy", "forest", "sewer", "interior", "snowfield", "buildings", "fallen-star", "object-gen-v2", "3/4"],
        "items": spec_items,
    }
    SPEC_PATH.write_text(json.dumps(spec_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(spec_items)} items -> {SPEC_PATH}")


def write_manifest() -> None:
    m_items = []
    for ts_id, kid, pid, gk, w, h in ITEMS:
        png_rel = f"tiledata/ogv2-fallen-p2/pieces/{pid}.png"
        p = ROOT / png_rel
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        check_pixels(im, pid, w, h)
        m_items.append({"png": png_rel, "kind": gk, "label": f"{ts_id}/{kid}"})
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (65 Fallen Star P2 remakes across atlas_biome_interior + beodeul_city + fallen-star-vessel).",
        "items": m_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(m_items)} PNGs -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for ts_id, kid, pid, gk, w, h in ITEMS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        why = OG.refusal(im, kind=gk, context="bundle")
        label = f"{ts_id}/{kid}"
        if why is None:
            opened.append(label)
        else:
            blocked.append((label, why))
    return opened, blocked


def bake(dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}건:\n"
            + "\n".join(f"  {lbl}: {why}" for lbl, why in blocked[:10])
        )

    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "abi": {}, "bd": {}}
    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    # ── 1) atlas_biome_interior (21 kits) ────────────────────────────────────
    abi_sheet = Image.open(ABI_PNG).convert("RGBA")
    a0 = np.asarray(abi_sheet)
    abi_ts = json.loads(ABI_TS.read_text(encoding="utf-8"))
    abi_rs = json.loads(ABI_RS.read_text(encoding="utf-8"))
    abi_cols = int(abi_ts["tilesPerRow"])
    assert abi_cols == 48, abi_cols
    abi_count0 = int(abi_ts["count"])
    abi_own: dict[str, int] = own.setdefault("abi", {})
    abi_count = max([abi_count0] + [v + 1 for v in abi_own.values()])
    abi_mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    abi_kits_by_id = {k["id"]: k for k in abi_ts.get("structureKits", [])}
    abi_repointed: dict[str, dict] = {}

    def tile_matches(arr: np.ndarray, cols: int, tid: int, cell_im: Image.Image) -> bool:
        py, px = (tid // cols) * T, (tid % cols) * T
        if py + T > arr.shape[0] or px + T > arr.shape[1]:
            return False
        return bool(np.array_equal(arr[py : py + T, px : px + T], np.asarray(cell_im.convert("RGBA"))))

    for ts_id, kid, pid, _gk, w, h in ITEMS:
        if ts_id != "atlas_biome_interior":
            continue
        oid = kid.replace("hand-interior:", "")
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        orig = abi_rs["objects"][oid]
        ys = [c[1] for c in orig["cells"]]
        top = min(ys)
        bot = max(ys)
        assert (bot - top + 1) == h, (oid, top, bot, h)

        ko = orig.get("ko", oid)
        desc = orig.get("desc", ko)
        tags = list(orig.get("tags") or [])
        kind = orig.get("kind", "floor")
        orig_cell_map = {(c[0], c[1]): (c[2], c[3]) for c in orig["cells"]}

        new_cells = []
        krows = []
        for ry in range(h):
            dy = top + ry
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                old_tid, layer_num = orig_cell_map.get((rx, dy), (-1, 3))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if 0 <= old_tid < len(abi_ts["passability"]):
                    p_obj = dict(abi_ts["passability"][old_tid])
                    prio = abi_ts["priority"][old_tid]
                else:
                    is_walk = (kind == "hang") or (dy < 0)
                    p_obj = dict(PASS if is_walk else SOLID)
                    prio = "upper"
                solid = not all(p_obj.values())
                pkey = f"ogv2fp2:{pid}:{rx},{ry}"
                prev = abi_own.get(pkey)
                if prev is not None and (prev >= abi_count0 or tile_matches(a0, abi_cols, prev, cell)):
                    tid = prev
                else:
                    tid = abi_count
                    abi_count += 1
                    abi_own[pkey] = tid
                abi_mine[tid] = (
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx},{dy})",
                        "description": f"{desc} (object-gen-v2 Carbon Medium 리메이크 · 3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": prio,
                        "tags": ["손 도트 실내", "object-gen-v2", *tags],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                new_cells.append([rx, dy, tid, layer_num])
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        abi_rs["objects"][oid]["cells"] = new_cells
        if abi_rs["objects"][oid].get("animated"):
            abi_rs["objects"][oid]["animated"] = False
        existing = abi_kits_by_id[kid]
        upd = dict(existing)
        upd["width"] = w
        upd["height"] = h
        upd["rows"] = krows
        abi_repointed[kid] = upd

    abi_rows_n = math.ceil(abi_count / abi_cols)
    abi_out = Image.new("RGBA", (abi_cols * T, max(abi_sheet.height, abi_rows_n * T)), (0, 0, 0, 0))
    abi_out.paste(abi_sheet, (0, 0))
    for tid, (cell_im, *_r) in abi_mine.items():
        px_x, px_y = (tid % abi_cols) * T, (tid // abi_cols) * T
        abi_out.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        abi_out.paste(cell_im, (px_x, px_y))

    a1 = np.asarray(abi_out)[: abi_sheet.height]
    abi_changed = [
        t for t in range(min(abi_count0, (abi_sheet.height // T) * abi_cols))
        if not np.array_equal(
            a0[(t // abi_cols) * T : (t // abi_cols) * T + T, (t % abi_cols) * T : (t % abi_cols) * T + T],
            a1[(t // abi_cols) * T : (t // abi_cols) * T + T, (t % abi_cols) * T : (t % abi_cols) * T + T],
        )
    ]
    assert not abi_changed, f"atlas_biome_interior mutated existing tiles: {abi_changed[:10]}"

    while len(abi_ts["passability"]) < abi_count:
        abi_ts["passability"].append(dict(PASS))
    while len(abi_ts["priority"]) < abi_count:
        abi_ts["priority"].append("lower")
    while len(abi_ts["terrain"]) < abi_count:
        abi_ts["terrain"].append(0)
    while len(abi_ts["tileMeta"]) < abi_count:
        abi_ts["tileMeta"].append({"label": "", "description": ""})
    abi_ts["tileMeta"] = [m if m is not None else {"label": "", "description": ""} for m in abi_ts["tileMeta"]]
    for tid, (_im, p_obj, prio, m_obj) in abi_mine.items():
        abi_ts["passability"][tid] = p_obj
        abi_ts["priority"][tid] = prio
        abi_ts["terrain"][tid] = 0
        abi_ts["tileMeta"][tid] = m_obj
    abi_ts["count"] = abi_count
    abi_ts["structureKits"] = [abi_repointed.get(k["id"], k) for k in abi_ts.get("structureKits", [])]

    # ── 2) beodeul_city (43 kits) + frozenTowns.json tile upgrade ────────────
    bd_sheet = Image.open(BD_PNG).convert("RGBA")
    b0 = np.asarray(bd_sheet)
    bd_ts = json.loads(BD_TS.read_text(encoding="utf-8"))
    bd_cols = int(bd_ts["tilesPerRow"])
    assert bd_cols == 128, bd_cols
    bd_count0 = int(bd_ts["count"])
    bd_own: dict[str, int] = own.setdefault("bd", {})
    bd_count = max([bd_count0] + [v + 1 for v in bd_own.values()])
    bd_mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    bd_kits_by_id = {k["id"]: k for k in bd_ts.get("structureKits", [])}
    bd_repointed: dict[str, dict] = {}
    # (kid, w, h, old_upper, new_upper, old_lower, new_lower)
    bd_kit_upgrade_specs: list[tuple[str, int, int, list[list[int]], list[list[int]], list[list[int]], list[list[int]]]] = []

    for ts_id, kid, pid, _gk, w, h in ITEMS:
        if ts_id != "beodeul_city":
            continue
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        existing = bd_kits_by_id[kid]
        assert int(existing["width"]) == w and len(existing["rows"]) == h, (kid, existing["width"], len(existing["rows"]), w, h)
        ko = existing.get("name", kid)
        old_upper = [[(r.get("upperTiles") or [-1] * w)[rx] for rx in range(w)] for r in existing["rows"]]
        old_lower = [[(r.get("tiles") or [-1] * w)[rx] for rx in range(w)] for r in existing["rows"]]
        new_upper = [[-1] * w for _ in range(h)]
        new_lower = [[-1] * w for _ in range(h)]
        krows = []

        for ry in range(h):
            lows = []
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                old_u = old_upper[ry][rx]
                old_l = old_lower[ry][rx]
                use_lower = isinstance(old_l, int) and old_l >= 0
                old_tid = old_l if use_lower else old_u

                if not cell.getbbox():
                    lows.append(-1)
                    ups.append(-1)
                    continue

                if isinstance(old_tid, int) and 0 <= old_tid < len(bd_ts["passability"]):
                    p_obj = dict(bd_ts["passability"][old_tid])
                    prio = bd_ts["priority"][old_tid]
                else:
                    is_foot = (ry == h - 1)
                    p_obj = dict(SOLID if is_foot else PASS)
                    prio = "upper" if not is_foot else "lower"
                solid = not all(p_obj.values())
                pkey = f"ogv2fp2:{pid}:{rx},{ry}"
                prev = bd_own.get(pkey)
                if prev is not None and (prev >= bd_count0 or tile_matches(b0, bd_cols, prev, cell)):
                    tid = prev
                else:
                    tid = bd_count
                    bd_count += 1
                    bd_own[pkey] = tid
                bd_mine[tid] = (
                    cell,
                    p_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{ko} — object-gen-v2 Carbon Medium 리메이크 · 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID})",
                        "role": "prop",
                        "passage": "solid" if solid else "passable",
                        "defaultLayer": prio,
                        "tags": ["beodeul_city", "object-gen-v2", "fallen-star"],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                if use_lower:
                    lows.append(tid)
                    ups.append(-1)
                    new_lower[ry][rx] = tid
                else:
                    lows.append(-1)
                    ups.append(tid)
                    new_upper[ry][rx] = tid
            krows.append({"tiles": lows, "upperTiles": ups})

        upd = dict(existing)
        upd["rows"] = krows
        bd_repointed[kid] = upd
        bd_kit_upgrade_specs.append((kid, w, h, old_upper, new_upper, old_lower, new_lower))

    # Pad beodeul_city count to an exact multiple of tilesPerRow (128) so relocateLocalTail shift matches BEODEUL_CITY_TILE_COUNT - end
    bd_rows_n = math.ceil(bd_count / bd_cols)
    bd_count = bd_rows_n * bd_cols
    assert bd_rows_n * T <= 8192, f"beodeul_city height exceeded 8192px: {bd_rows_n * T}"
    bd_out = Image.new("RGBA", (bd_cols * T, max(bd_sheet.height, bd_rows_n * T)), (0, 0, 0, 0))
    bd_out.paste(bd_sheet, (0, 0))
    for tid, (cell_im, *_r) in bd_mine.items():
        px_x, px_y = (tid % bd_cols) * T, (tid // bd_cols) * T
        bd_out.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        bd_out.paste(cell_im, (px_x, px_y))

    b1 = np.asarray(bd_out)[: bd_sheet.height]
    bd_changed = [
        t for t in range(min(bd_count0, (bd_sheet.height // T) * bd_cols))
        if not np.array_equal(
            b0[(t // bd_cols) * T : (t // bd_cols) * T + T, (t % bd_cols) * T : (t % bd_cols) * T + T],
            b1[(t // bd_cols) * T : (t // bd_cols) * T + T, (t % bd_cols) * T : (t % bd_cols) * T + T],
        )
    ]
    assert not bd_changed, f"beodeul_city mutated existing tiles: {bd_changed[:10]}"

    while len(bd_ts["passability"]) < bd_count:
        bd_ts["passability"].append(dict(PASS))
    while len(bd_ts["priority"]) < bd_count:
        bd_ts["priority"].append("lower")
    while len(bd_ts["terrain"]) < bd_count:
        bd_ts["terrain"].append(0)
    while len(bd_ts["tileMeta"]) < bd_count:
        bd_ts["tileMeta"].append({"label": "", "description": ""})
    bd_ts["tileMeta"] = [m if m is not None else {"label": "", "description": ""} for m in bd_ts["tileMeta"]]
    for tid, (_im, p_obj, prio, m_obj) in bd_mine.items():
        bd_ts["passability"][tid] = p_obj
        bd_ts["priority"][tid] = prio
        bd_ts["terrain"][tid] = 0
        bd_ts["tileMeta"][tid] = m_obj
    bd_ts["count"] = bd_count
    bd_ts["structureKits"] = [bd_repointed.get(k["id"], k) for k in bd_ts.get("structureKits", [])]

    # ── 3) Upgrade frozenTowns.json placements (upperTiles + tiles for bridge) ─
    ft_data = json.loads(FROZEN_TOWNS.read_text(encoding="utf-8"))
    ft_replaced_cells = 0
    ft_filled_upper_cells = 0
    for tid_name, town in (ft_data.get("towns") or {}).items():
        if town.get("tilesetId") != "beodeul_city":
            continue
        m = town["map"]
        W, H = int(m["width"]), int(m["height"])
        up = m.get("upperTiles")
        lo = m.get("tiles")
        if not isinstance(up, list):
            continue
        # Match kit instances in 2D first (handles newly-populated empty cells!)
        for kid, kw, kh, old_u, new_u, old_l, new_l in bd_kit_upgrade_specs:
            old_cells = [(rx, ry, old_u[ry][rx]) for ry in range(kh) for rx in range(kw) if old_u[ry][rx] >= 0]
            if not old_cells:
                continue
            arx, ary, atid = old_cells[0]
            for idx in range(W * H):
                if up[idx] != atid:
                    continue
                x0 = (idx % W) - arx
                y0 = (idx // W) - ary
                ok = True
                for rx, ry, ot in old_cells:
                    cx, cy = x0 + rx, y0 + ry
                    if not (0 <= cx < W and 0 <= cy < H) or up[cy * W + cx] != ot:
                        ok = False
                        break
                if not ok:
                    continue
                for ry in range(kh):
                    for rx in range(kw):
                        cx, cy = x0 + rx, y0 + ry
                        if not (0 <= cx < W and 0 <= cy < H):
                            continue
                        cidx = cy * W + cx
                        otu, ntu = old_u[ry][rx], new_u[ry][rx]
                        if otu >= 0 and ntu >= 0:
                            up[cidx] = ntu
                            ft_replaced_cells += 1
                        elif otu < 0 and ntu >= 0 and up[cidx] < 0:
                            up[cidx] = ntu
                            ft_filled_upper_cells += 1
                        elif otu >= 0 and ntu < 0:
                            up[cidx] = -1
                            ft_replaced_cells += 1
                        otl, ntl = old_l[ry][rx], new_l[ry][rx]
                        if isinstance(lo, list) and otl >= 0 and ntl >= 0 and lo[cidx] == otl:
                            lo[cidx] = ntl
                            ft_replaced_cells += 1

        # 1:1 fallback map for any partial leftover tile IDs across all layers
        tile_map = {}
        for _kid, kw, kh, old_u, new_u, old_l, new_l in bd_kit_upgrade_specs:
            for ry in range(kh):
                for rx in range(kw):
                    if old_u[ry][rx] >= 0 and new_u[ry][rx] >= 0:
                        tile_map[old_u[ry][rx]] = new_u[ry][rx]
                    if old_l[ry][rx] >= 0 and new_l[ry][rx] >= 0:
                        tile_map[old_l[ry][rx]] = new_l[ry][rx]
        for layer in ("tiles", "upperTiles", "upperOverlayTiles", "lowerOverlayTiles"):
            arr = m.get(layer)
            if not isinstance(arr, list):
                continue
            for i, t in enumerate(arr):
                if isinstance(t, int) and t in tile_map:
                    arr[i] = tile_map[t]
                    ft_replaced_cells += 1

    # ── 4) Update workshop:fallen-star-vessel in fallenStarVessel.ts ─────────
    vessel_im = Image.open(PIECES_DIR / "fs-p2-ws-fallen-star-vessel.png").convert("RGBA")
    check_pixels(vessel_im, "fs-p2-ws-fallen-star-vessel", 3, 2)
    buf = io.BytesIO()
    vessel_im.save(buf, format="PNG", optimize=True)
    vessel_b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    vessel_data_url = f"data:image/png;base64,{vessel_b64}"
    vessel_src = VESSEL_TS.read_text(encoding="utf-8")
    new_vessel_src, n1 = re.subn(
        r'export const FS_VESSEL_PNG = "data:image/png;base64,[^"]+";',
        f'export const FS_VESSEL_PNG = "{vessel_data_url}";',
        vessel_src,
        count=1,
    )
    assert n1 == 1, "Failed to replace FS_VESSEL_PNG in fallenStarVessel.ts"
    new_vessel_src, n2 = re.subn(
        r'gridHash: "[^"]+"',
        'gridHash: "fallen-star-vessel-ogv2"',
        new_vessel_src,
        count=1,
    )
    assert n2 == 1, "Failed to replace gridHash in fallenStarVessel.ts"
    new_vessel_src, n3 = re.subn(
        r'tool: "[^"]+"',
        f'tool: "object-gen-v2 Carbon Medium (tiledata/ogv2-fallen-p2/pieces/fs-p2-ws-fallen-star-vessel.png); 3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID}"',
        new_vessel_src,
        count=1,
    )
    assert n3 == 1, "Failed to replace provenance.tool in fallenStarVessel.ts"

    summary = {
        "waiver": WAIVER_BATCH_ID,
        "atlas_biome_interior": {
            "before_count": abi_count0,
            "after_count": abi_count,
            "new_tiles": len(abi_mine),
            "repointed_kits": len(abi_repointed),
            "prior_tiles_mutated": 0,
        },
        "beodeul_city": {
            "before_count": bd_count0,
            "after_count": bd_count,
            "new_tiles": len(bd_mine),
            "repointed_kits": len(bd_repointed),
            "sheet_height_px": bd_out.height,
            "prior_tiles_mutated": 0,
        },
        "frozen_towns": {
            "replaced_cells": ft_replaced_cells,
            "filled_new_upper_cells": ft_filled_upper_cells,
        },
        "workshop_vessel": {
            "updated": True,
            "png_bytes": len(buf.getvalue()),
        },
    }

    if not dry:
        abi_out.save(ABI_PNG, optimize=True)
        ABI_TS.write_text(json.dumps(abi_ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        ABI_RS.write_text(json.dumps(abi_rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        ABI_SH.write_text(f'{{"count": {abi_count}, "tilesPerRow": {abi_cols}}}\n', encoding="utf-8")

        FROZEN_TOWNS.write_text(json.dumps(ft_data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

        bd_out.save(BD_PNG, optimize=True)
        BD_TS.write_text(json.dumps(bd_ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        BD_SH.write_text(f'{{"count": {bd_count}, "tilesPerRow": {bd_cols}}}\n', encoding="utf-8")
        VESSEL_TS.write_text(new_vessel_src, encoding="utf-8")

        OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(("DRY OK:" if dry else "BAKED FALLEN P2 OK:"), json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "spec"
    if cmd == "spec":
        write_spec()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        o, b = check_gate()
        print(f"open={len(o)} blocked={len(b)}")
        for lbl, why in b[:10]:
            print(f"  BLOCKED {lbl}: {why}")
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
