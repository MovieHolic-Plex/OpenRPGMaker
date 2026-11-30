#!/usr/bin/env python3
"""Fallen Star (chrono-bell) P1 31종 object-gen-v2 통합 append-only 굽기.

대상 번들 2종 (strict append-only, 기존 칸 < count0 화소 변경 0):
  1) atlas_biome_interior (15종): handInteriorSpec.json objects[oid].cells + structureKits 포인터 교체
  2) beodeul_city         (16종): beodeulCityTileset.json structureKits 포인터 교체 +
                                  src/project/flagship/fallen/frozenTowns.json (서리나루) 타일 치환

사용법:
  python3 scripts/content/bake_ogv2_fallen_p1.py spec
  python3 scripts/content/bake_ogv2_fallen_p1.py manifest
  python3 scripts/content/bake_ogv2_fallen_p1.py gate
  python3 scripts/content/bake_ogv2_fallen_p1.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "ogv2-fallen-p1"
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

WAIVER_BATCH_ID = "owner-ogv2-fallen-p1-2026-11-29"
T = 16

# (tileset, kit_id, piece_id, gate_kind, w, h)
ITEMS: list[tuple[str, str, str, str, int, int]] = [
    # atlas_biome_interior (15)
    ("atlas_biome_interior", "hand-interior:great telescope", "fs-p1-great-telescope", "structure", 5, 6),
    ("atlas_biome_interior", "hand-interior:star lens", "fs-p1-star-lens", "structure", 4, 5),
    ("atlas_biome_interior", "hand-interior:lens bench", "fs-p1-lens-bench", "low_furniture", 3, 2),
    ("atlas_biome_interior", "hand-interior:map case", "fs-p1-map-case", "low_furniture", 2, 1),
    ("atlas_biome_interior", "hand-interior:case scroll", "fs-p1-case-scroll", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:magitek engine", "fs-p1-magitek-engine", "structure", 3, 3),
    ("atlas_biome_interior", "hand-interior:control console", "fs-p1-control-console", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:gauge panel", "fs-p1-gauge-panel", "wall_mounted", 1, 2),
    ("atlas_biome_interior", "hand-interior:rune stone", "fs-p1-rune-stone", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:seal stone", "fs-p1-seal-stone", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:statue", "fs-p1-statue", "tall_furniture", 1, 3),
    ("atlas_biome_interior", "hand-interior:marble bust", "fs-p1-marble-bust", "tall_furniture", 1, 2),
    ("atlas_biome_interior", "hand-interior:sarcophagus", "fs-p1-sarcophagus", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:lion statue", "fs-p1-lion-statue", "low_furniture", 2, 2),
    ("atlas_biome_interior", "hand-interior:hint tablet", "fs-p1-hint-tablet", "tall_furniture", 1, 2),
    # beodeul_city (16)
    ("beodeul_city", "bd-pick-wizard-tower-starmap", "fs-p1-wizard-starmap", "wall_mounted", 2, 2),
    ("beodeul_city", "bd-pick-walled-market-wagon", "fs-p1-wagon", "structure", 4, 3),
    ("beodeul_city", "bd-pick-dungeon-theme-frozen-warrior", "fs-p1-frozen-warrior", "tall_furniture", 1, 2),
    ("beodeul_city", "bd-pick-snowfield-pine", "fs-p1-snowfield-pine", "organic", 2, 4),
    ("beodeul_city", "bd-pick-snowfield-lamp", "fs-p1-snowfield-lamp", "tall_furniture", 1, 3),
    ("beodeul_city", "bd-pick-snowfield-rock", "fs-p1-snowfield-rock", "organic", 2, 2),
    ("beodeul_city", "bd-pick-snowfield-ice-hole", "fs-p1-snowfield-ice-hole", "other", 2, 1),
    ("beodeul_city", "bd-pick-snowfield-sled", "fs-p1-snowfield-sled", "low_furniture", 2, 1),
    ("beodeul_city", "bd-pick-snowfield-stool", "fs-p1-snowfield-stool", "low_furniture", 1, 2),
    ("beodeul_city", "bd-pick-snowfield-bollard", "fs-p1-snowfield-bollard", "other", 1, 1),
    ("beodeul_city", "bd-pick-snowfield-fishcrates", "fs-p1-snowfield-fishcrates", "container", 2, 1),
    ("beodeul_city", "bd-pick-snowfield-mound", "fs-p1-snowfield-mound", "organic", 1, 1),
    ("beodeul_city", "bd-pick-snowfield-bench", "fs-p1-snowfield-bench", "low_furniture", 2, 1),
    ("beodeul_city", "bd-pick-snowfield-fence", "fs-p1-snowfield-fence", "structure", 3, 1),
    ("beodeul_city", "bd-pick-snowfield-firewood", "fs-p1-snowfield-firewood", "other", 2, 1),
    ("beodeul_city", "bd-pick-snowfield-pile", "fs-p1-snowfield-pile", "other", 2, 1),
]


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
        ts = abi_ts if ts_id == "atlas_biome_interior" else bd_ts
        k = (abi_kits if ts_id == "atlas_biome_interior" else bd_kits)[kid]
        block = []
        for ry, r in enumerate(k["rows"]):
            for rx, tid in enumerate(r.get("upperTiles") or []):
                if isinstance(tid, int) and 0 <= tid < len(ts["passability"]):
                    if not all(ts["passability"][tid].values()):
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
            "tags": [ts_id, "fallen-star", "P1"],
        })
    spec_obj = {
        "packId": "ogv2-fallen-p1",
        "title": "Fallen Star P1 Landmarks, Observatory, Ruins & Snowfield Remake (object-gen-v2 Carbon Medium)",
        "summary": "31 hero landmark & environment object remakes across atlas_biome_interior (15) and beodeul_city (16).",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "tags": ["fantasy", "observatory", "ruins", "snowfield", "fallen-star", "object-gen-v2", "3/4"],
        "items": spec_items,
    }
    SPEC_PATH.write_text(json.dumps(spec_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(spec_items)} items -> {SPEC_PATH}")


def write_manifest() -> None:
    m_items = []
    for ts_id, kid, pid, gk, w, h in ITEMS:
        png_rel = f"tiledata/ogv2-fallen-p1/pieces/{pid}.png"
        p = ROOT / png_rel
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        check_pixels(im, pid, w, h)
        m_items.append({"png": png_rel, "kind": gk, "label": f"{ts_id}/{kid}"})
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (31 Fallen Star P1 remakes across atlas_biome_interior + beodeul_city).",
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

    # ── 1) atlas_biome_interior (15 kits) ────────────────────────────────────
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
                pkey = f"ogv2fp1:{pid}:{rx},{ry}"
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
        # Clear animated flag on replaced objects since new tiles are static crisp frames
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
    for tid, (_im, p_obj, prio, m_obj) in abi_mine.items():
        abi_ts["passability"][tid] = p_obj
        abi_ts["priority"][tid] = prio
        abi_ts["terrain"][tid] = 0
        abi_ts["tileMeta"][tid] = m_obj
    abi_ts["count"] = abi_count
    abi_ts["structureKits"] = [abi_repointed.get(k["id"], k) for k in abi_ts.get("structureKits", [])]

    # ── 2) beodeul_city (16 kits) + frozenTowns.json tile upgrade ────────────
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
    # Track per-kit old -> new grid mapping to safely upgrade frozenTowns.json (fs2_frostford)
    bd_kit_upgrade_specs: list[tuple[str, int, int, list[list[int]], list[list[int]]]] = []

    for ts_id, kid, pid, _gk, w, h in ITEMS:
        if ts_id != "beodeul_city":
            continue
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        existing = bd_kits_by_id[kid]
        assert int(existing["width"]) == w and len(existing["rows"]) == h, (kid, existing["width"], len(existing["rows"]), w, h)
        ko = existing.get("name", kid)
        old_grid = [[(r.get("upperTiles") or [-1] * w)[rx] for rx in range(w)] for r in existing["rows"]]
        new_grid = [[-1] * w for _ in range(h)]
        krows = []

        for ry in range(h):
            ups = []
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, rx * T + T, ry * T + T))
                old_tid = old_grid[ry][rx]
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                if isinstance(old_tid, int) and 0 <= old_tid < len(bd_ts["passability"]):
                    p_obj = dict(bd_ts["passability"][old_tid])
                    prio = bd_ts["priority"][old_tid]
                else:
                    # Newly populated upper cell (e.g. top of snowfield-pine or snowfield-rock): overhead passable!
                    is_foot = (ry == h - 1)
                    p_obj = dict(SOLID if is_foot else PASS)
                    prio = "upper" if not is_foot else "lower"
                solid = not all(p_obj.values())
                pkey = f"ogv2fp1:{pid}:{rx},{ry}"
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
                ups.append(tid)
                new_grid[ry][rx] = tid
            krows.append({"tiles": list(existing["rows"][ry].get("tiles") or [-1] * w), "upperTiles": ups})

        upd = dict(existing)
        upd["rows"] = krows
        bd_repointed[kid] = upd
        bd_kit_upgrade_specs.append((kid, w, h, old_grid, new_grid))

    bd_rows_n = math.ceil(bd_count / bd_cols)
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
    for tid, (_im, p_obj, prio, m_obj) in bd_mine.items():
        bd_ts["passability"][tid] = p_obj
        bd_ts["priority"][tid] = prio
        bd_ts["terrain"][tid] = 0
        bd_ts["tileMeta"][tid] = m_obj
    bd_ts["count"] = bd_count
    bd_ts["structureKits"] = [bd_repointed.get(k["id"], k) for k in bd_ts.get("structureKits", [])]

    # ── 3) Upgrade frozenTowns.json (fs2_frostford) placements ───────────────
    ft_data = json.loads(FROZEN_TOWNS.read_text(encoding="utf-8"))
    ft_replaced_cells = 0
    ft_filled_upper_cells = 0
    for tid_name, town in (ft_data.get("towns") or {}).items():
        if town.get("tilesetId") != "beodeul_city":
            continue
        m = town["map"]
        W, H = int(m["width"]), int(m["height"])
        up = m.get("upperTiles")
        if not isinstance(up, list):
            continue
        # Match kit instances in 2D first (handles newly-populated top cells like pine/rock!)
        for kid, kw, kh, old_g, new_g in bd_kit_upgrade_specs:
            # Find an anchor cell in old_g
            old_cells = [(rx, ry, old_g[ry][rx]) for ry in range(kh) for rx in range(kw) if old_g[ry][rx] >= 0]
            if not old_cells:
                continue
            arx, ary, atid = old_cells[0]
            for idx in range(W * H):
                if up[idx] != atid:
                    continue
                x0 = (idx % W) - arx
                y0 = (idx // W) - ary
                # Verify all old_cells match at (x0, y0)
                ok = True
                for rx, ry, ot in old_cells:
                    cx, cy = x0 + rx, y0 + ry
                    if not (0 <= cx < W and 0 <= cy < H) or up[cy * W + cx] != ot:
                        ok = False
                        break
                if not ok:
                    continue
                # Replace old cells + fill newly populated empty upper cells (e.g. top of snowfield-pine)
                for ry in range(kh):
                    for rx in range(kw):
                        nt = new_g[ry][rx]
                        ot = old_g[ry][rx]
                        cx, cy = x0 + rx, y0 + ry
                        if not (0 <= cx < W and 0 <= cy < H):
                            continue
                        cidx = cy * W + cx
                        if ot >= 0 and nt >= 0:
                            up[cidx] = nt
                            ft_replaced_cells += 1
                        elif ot < 0 and nt >= 0 and up[cidx] < 0:
                            up[cidx] = nt
                            ft_filled_upper_cells += 1
        # Also catch any partial leftover tile IDs via 1:1 map
        tile_map = {}
        for _kid, kw, kh, old_g, new_g in bd_kit_upgrade_specs:
            for ry in range(kh):
                for rx in range(kw):
                    if old_g[ry][rx] >= 0 and new_g[ry][rx] >= 0:
                        tile_map[old_g[ry][rx]] = new_g[ry][rx]
        for layer in ("upperTiles", "upperOverlayTiles", "lowerOverlayTiles"):
            arr = m.get(layer)
            if not isinstance(arr, list):
                continue
            for i, t in enumerate(arr):
                if isinstance(t, int) and t in tile_map:
                    arr[i] = tile_map[t]
                    ft_replaced_cells += 1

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

        OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(("DRY OK:" if dry else "BAKED FALLEN P1 OK:"), json.dumps(summary, ensure_ascii=False))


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
