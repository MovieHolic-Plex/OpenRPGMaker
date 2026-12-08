#!/usr/bin/env python3
"""Strict Append-Only Steampunk Overhaul Baker & Aggressive Legacy Retirer.

Bakes into `steampunk_city` (`public/assets/steampunk-city/steampunk-city-chipset.png`,
`src/assets/steampunkCityTileset.json`, `src/assets/steampunkCitySheet.json`,
`src/assets/steampunkRoomSpec.json`):
  1. `steampunk-city-bgen-v2`: 30 modular 16px architectural parts (`sp-bgen-part-*`)
     + 8 Small/Medium assembled Victorian-Steampunk town buildings (`sp-bgen-*`),
     tile-deduplicated across parts & compounds.
  2. `ogv2-indoor-remake`: 36 Carbon Medium 1:1 indoor furniture remakes (`sp-ogv2-in-*`)
     replacing all 36 legacy `sp-v2-in-*` indoor kits.
  3. Aggressive `ai.supersededBy` retirement of ~206 messy/duplicate/legacy Steampunk kits
     (NEVER deletes or mutates any existing tile slot — strict append-only contract;
     preserves all 6 story objects & stairs tested by `steampunkCityStoryObjects.test.ts`).
  4. Owner-waive manifest `harness-data/object-gate/waivers/owner-sp-overhaul-2026-12-08.json`
     (`contexts: ["bundle", "shared"]`, honest `3/4 관문 미통과 — 오너 면제` reporting).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p in (BGEN_ROOT, OGV2_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from building_gen.assemble import load_and_assemble_kit  # noqa: E402
from building_gen.bake import PASS, SOLID, _compile_compound_kit  # noqa: E402
from building_gen.palette import TILE_SIZE, pixel_sha256  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

WAIVER_ID = "owner-sp-overhaul-2026-12-08"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
ROOM_SPEC_JSON = REPO_ROOT / "src" / "assets" / "steampunkRoomSpec.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
BGEN_V2_KIT = REPO_ROOT / "tiledata" / "steampunk-city" / "bgen-v2" / "kit.json"
REMAKE_PIECES_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-remake" / "pieces"
REMAKE_BAKED_JSON = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-remake" / "baked.json"
SP_PALETTE = REPO_ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
WAIVER_JSON = REPO_ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PROTECTED_STORY_IDS = frozenset({
    "sp-ledger-desk",
    "sp-stop-lever",
    "sp-lever-wall",
    "sp-hatch-down",
    "sp-room-door",
    "sp-great-heart",
    "sp-stairs-up",
    "sp-stairs-down",
})

# Aggressive retirement map for legacy/duplicate/rough kits -> crisp replacement ID
LEGACY_SUPERSEDE_MAP: dict[str, str] = {
    # 1) 20 Legacy rough buildings -> new sp-bgen-* (v2 S/M + v1 L/XL) / sp-v4-*
    "sp-row-3": "sp-bgen-town-rowhouse",
    "sp-row-4": "sp-bgen-town-rowhouse",
    "sp-row-flush-3": "sp-bgen-town-rowhouse",
    "sp-row-soot-3": "sp-bgen-terrace-cottage",
    "sp-row-soot-4": "sp-bgen-terrace-cottage",
    "sp-shop-gears": "sp-bgen-brass-gear-shop",
    "sp-shop-apoth": "sp-bgen-royal-apothecary",
    "sp-shop-bakery": "sp-bgen-steam-bakery",
    "sp-inn": "sp-bgen-victorian-pub-hotel",
    "sp-tavern": "sp-bgen-gaslamp-tavern",
    "sp-factory": "sp-bgen-boiler-foundry-courtyard",
    "sp-boiler-house": "sp-bgen-boiler-foundry-courtyard",
    "sp-warehouse": "sp-bgen-canal-warehouse",
    "sp-dock-warehouse": "sp-bgen-canal-warehouse",
    "sp-station": "sp-bgen-steam-station-arcade",
    "sp-clock-tower": "sp-bgen-clockwork-parliament-spire",
    "sp-guild-hall": "sp-bgen-crystal-exhibition-portico",
    "sp-workshop": "sp-bgen-clockwork-workshop",
    "sp-lab": "sp-bgen-royal-apothecary",
    "sp-pump-house": "sp-v4-steam-pumpworks",

    # 2) 36 Exact legacy duplicates -> existing sp-ogv2-* / sp-c-*
    "sp-barrels": "sp-ogv2-barrels",
    "sp-barrel": "sp-ogv2-barrel",
    "sp-coal-heap": "sp-ogv2-coal-heap",
    "sp-stall-fruit": "sp-ogv2-stall-fruit",
    "sp-stall-fish": "sp-ogv2-stall-fish",
    "sp-steam-vent": "sp-ogv2-steam-vent",
    "sp-stack-smoke": "sp-ogv2-stack-smoke",
    "sp-locomotive": "sp-ogv2-locomotive",
    "sp-tender": "sp-ogv2-tender",
    "sp-coach": "sp-ogv2-coach",
    "sp-wagon-coal": "sp-ogv2-wagon-coal",
    "sp-wagon-box": "sp-ogv2-wagon-box",
    "sp-steam-tram": "sp-ogv2-steam-tram",
    "sp-rowboat": "sp-ogv2-rowboat",
    "sp-minecart": "sp-ogv2-minecart",
    "sp-hydrant": "sp-ogv2-hydrant",
    "sp-airship-docked": "sp-ogv2-airship-docked",
    "sp-terminal": "sp-ogv2-terminal",
    "sp-furnace": "sp-ogv2-furnace",
    "sp-gauge-wall": "sp-ogv2-gauge-wall",
    "sp-valve-wheel": "sp-ogv2-valve-wheel",
    "sp-tool-rack": "sp-ogv2-tool-rack",
    "sp-workbench": "sp-ogv2-workbench",
    "sp-anvil": "sp-ogv2-anvil",
    "sp-lathe": "sp-ogv2-lathe",
    "sp-drill-press": "sp-ogv2-drill-press",
    "sp-curio-cabinet": "sp-ogv2-curio-cabinet",
    "sp-inn-counter": "sp-ogv2-inn-counter",
    "sp-sack": "sp-ogv2-sack",
    "sp-barge": "sp-c-barge",
    "sp-crates": "sp-c-crates",
    "sp-c-fence-v": "sp-fence-v",
    "sp-chair": "sp-c-chair",
    "sp-crate-in": "sp-c-crate-in",
    "sp-nightstand": "sp-c-nightstand",
    "sp-wardrobe": "sp-c-wardrobe",

    # 3) 29 Rough legacy props -> crisp sp-ogv2-in-* / sp-ogv2-v3-* / sp-v4-*
    "sp-gas-lamp": "sp-ogv2-gaslamp-gauge-pillar",
    "sp-plaza-lamp": "sp-v4-banner-gaslamp",
    "sp-bench": "sp-ogv2-in-station-oak-bench",
    "sp-coal-bunker": "sp-ogv2-in-coal-hopper-bin",
    "sp-coal-bin": "sp-ogv2-in-coal-hopper-bin",
    "sp-handcart": "sp-ogv2-handcart-tools",
    "sp-pillar-box": "sp-ogv2-v3-pneumatic-post-pillar",
    "sp-kiosk": "sp-ogv2-newsboy-kiosk-brass",
    "sp-plane-tree": "sp-ogv2-v3-tree-copper-beech",
    "sp-planter": "sp-v4-shrub-planter-1w",
    "sp-rail-signal": "sp-v4-rail-semaphore",
    "sp-mooring-mast": "sp-v4-airship-mooring-pylon",
    "sp-stall-parts": "sp-ogv2-v3-stall-antiquarian-books",
    "sp-rug": "sp-ogv2-in-gas-chandelier-rug",
    "sp-boiler": "sp-ogv2-in-boiler-furnace-core",
    "sp-engine": "sp-ogv2-in-steam-turbine-dynamo",
    "sp-dynamo": "sp-ogv2-aether-tesla-dynamo",
    "sp-pipe-wall": "sp-ogv2-in-brass-pressure-manifold",
    "sp-wall-clock-gear": "sp-ogv2-in-grandfather-gear-clock",
    "sp-shelf-wall": "sp-ogv2-in-parts-pigeonhole-shelf",
    "sp-lab-bench": "sp-ogv2-in-alchemical-glass-distiller",
    "sp-tesla-coil": "sp-ogv2-in-voltaic-coil-rack",
    "sp-drafting-table": "sp-ogv2-in-blueprint-drafting-table",
    "sp-bar-counter": "sp-ogv2-in-mahogany-brass-bar",
    "sp-barrel-rack": "sp-ogv2-v3-pub-barrel-vignette",
    "sp-tavern-table": "sp-ogv2-in-pub-round-table-set",
    "sp-fireplace": "sp-ogv2-in-cast-iron-potbelly-stove",
    "sp-bed": "sp-ogv2-in-iron-frame-bunk-bed",
    "sp-dresser": "sp-ogv2-in-oak-wardrobe-trunk",

    # 4) All 30 remaining active sp-v2-house-* + sp-v2-bld-rotunda-pump-house
    "sp-v2-bld-rotunda-pump-house": "sp-v4-steam-pumpworks",
    "sp-v2-house-01": "sp-bgen-terrace-cottage",
    "sp-v2-house-02": "sp-bgen-clockwork-workshop",
    "sp-v2-house-03": "sp-bgen-clockwork-workshop",
    "sp-v2-house-04": "sp-bgen-royal-apothecary",
    "sp-v2-house-05": "sp-bgen-steam-bakery",
    "sp-v2-house-07": "sp-bgen-gaslamp-tavern",
    "sp-v2-house-09": "sp-bgen-brass-gear-shop",
    "sp-v2-house-10": "sp-bgen-brass-gear-shop",
    "sp-v2-house-11": "sp-bgen-town-rowhouse",
    "sp-v2-house-12": "sp-bgen-brass-gear-shop",
    "sp-v2-house-13": "sp-bgen-royal-apothecary",
    "sp-v2-house-14": "sp-bgen-town-rowhouse",
    "sp-v2-house-15": "sp-v4-rowhouse-terrace-a",
    "sp-v2-house-16": "sp-v4-rowhouse-terrace-b",
    "sp-v2-house-20": "sp-bgen-boiler-foundry-courtyard",
    "sp-v2-house-21": "sp-bgen-gaslamp-tavern",
    "sp-v2-house-23": "sp-bgen-crystal-exhibition-portico",
    "sp-v2-house-24": "sp-bgen-boiler-foundry-courtyard",
    "sp-v2-house-25": "sp-bgen-victorian-pub-hotel",
    "sp-v2-house-26": "sp-bgen-canal-warehouse",
    "sp-v2-house-27": "sp-bgen-crystal-exhibition-portico",
    "sp-v2-house-30": "sp-bgen-gaslamp-tavern",
    "sp-v2-house-31": "sp-bgen-clockwork-parliament-spire",
    "sp-v2-house-32": "sp-bgen-steam-station-arcade",
    "sp-v2-house-33": "sp-bgen-clockwork-parliament-spire",
    "sp-v2-house-34": "sp-bgen-canal-warehouse",
    "sp-v2-house-35": "sp-v4-steam-pumpworks",
    "sp-v2-house-37": "sp-bgen-crystal-exhibition-portico",
    "sp-v2-house-38": "sp-bgen-crystal-exhibition-portico",
    "sp-v2-house-40": "sp-bgen-clockwork-parliament-spire",

    # 5) All 20 exposed sp-v2-* raw building fragments -> new modular sp-bgen-part-*
    "sp-v2-win-factory-arch": "sp-bgen-part-sp2_win_arch_brass",
    "sp-v2-win-victorian-sash": "sp-bgen-part-sp2_win_arch_brass",
    "sp-v2-win-brass-clock": "sp-bgen-part-sp2_turret_clock_top",
    "sp-v2-win-brass-porthole": "sp-bgen-part-sp2_win_arch_brass",
    "sp-v2-bay-clockmaker": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-bay-automaton": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-bay-apothecary": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-bay-bakery": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-bay-bookshop": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-bay-haberdasher": "sp-bgen-part-sp2_win_shop_bay",
    "sp-v2-door-iron-double": "sp-bgen-part-sp2_portal_town_3w",
    "sp-v2-door-victorian-pub": "sp-bgen-part-sp2_canopy_shop_4w",
    "sp-v2-door-shop-brass": "sp-bgen-part-sp2_portal_town_3w",
    "sp-v2-door-arcade-glass": "sp-bgen-part-sp2_arcade_loading_3w",
    "sp-v2-roof-dormer": "sp-bgen-part-sp2_dormer_copper",
    "sp-v2-roof-smokestack-brick": "sp-bgen-part-sp2_chimney_brick",
    "sp-v2-roof-exhaust-brass": "sp-bgen-part-sp2_prop_steam_pipes",
    "sp-v2-wall-steam-pipe": "sp-bgen-part-sp2_prop_steam_pipes",
    "sp-v2-turret-belfry-copper": "sp-bgen-part-sp2_turret_clock_top",
    "sp-v2-sign-gear-hanging": "sp-bgen-part-sp2_prop_sign_gear",

    # 6) 35 Redundant sp-v2-prop-* / sp-v2-nat-* superseded by sp-ogv2-* / sp-ogv2-v3-* / sp-v4-*
    "sp-v2-prop-canal-iron-bridge": "sp-v4-canal-iron-bridge-8w",
    "sp-v2-prop-iron-arch-gate": "sp-v4-iron-gear-gate",
    "sp-v2-prop-brass-airship-dirigible": "sp-ogv2-airship-docked",
    "sp-v2-prop-scout-steam-skiff": "sp-ogv2-mini-airship-skiff",
    "sp-v2-prop-steam-locomotive": "sp-ogv2-locomotive",
    "sp-v2-prop-coal-tender-car": "sp-ogv2-tender",
    "sp-v2-prop-pullman-coach": "sp-ogv2-coach",
    "sp-v2-prop-steam-coupe-r": "sp-ogv2-v3-royal-coupe-cobalt-r",
    "sp-v2-prop-steam-coupe-n": "sp-ogv2-v3-royal-coupe-nose",
    "sp-v2-prop-steam-lorry-r": "sp-ogv2-v3-foundry-lorry-copper-r",
    "sp-v2-prop-steam-lorry-n": "sp-ogv2-v3-royal-coupe-nose",
    "sp-v2-prop-canal-steam-barge": "sp-ogv2-canal-coal-barge",
    "sp-v2-prop-overhead-pipe-arch": "sp-ogv2-v3-over-copper-pipe-gantry-4w",
    "sp-v2-prop-steam-pipe-run-h": "sp-v4-pipe-cross-valve",
    "sp-v2-prop-tesla-transformer": "sp-ogv2-aether-tesla-dynamo",
    "sp-v2-prop-gaslight-double": "sp-ogv2-gaslamp-gauge-pillar",
    "sp-v2-prop-gaslight-single": "sp-ogv2-gaslamp-gauge-pillar",
    "sp-v2-prop-pillar-postbox": "sp-ogv2-v3-pneumatic-post-pillar",
    "sp-v2-prop-newsstand-kiosk": "sp-ogv2-newsboy-kiosk-brass",
    "sp-v2-prop-market-gear-stall": "sp-ogv2-v3-stall-antiquarian-books",
    "sp-v2-prop-market-roast-stall": "sp-ogv2-v3-stall-pie-samovar",
    "sp-v2-prop-park-iron-bench": "sp-ogv2-in-station-oak-bench",
    "sp-v2-prop-coal-ore-cart": "sp-ogv2-coal-hopper-cart",
    "sp-v2-prop-crate-barrel-cluster": "sp-v4-crate-barrel-yard",
    "sp-v2-prop-steam-vent-grate": "sp-ogv2-steam-vent-manhole",
    "sp-v2-prop-brass-hydrant-meter": "sp-ogv2-hydrant",
    "sp-v2-nat-london-plane-tree": "sp-ogv2-v3-tree-copper-beech",
    "sp-v2-nat-autumn-elm-tree": "sp-ogv2-v3-tree-botanical-linden",
    "sp-v2-nat-sidewalk-sapling": "sp-v4-rose-tree-planter",
    "sp-v2-nat-victorian-hedge": "sp-v4-shrub-flowerbed-3w",
    "sp-v2-nat-brass-conservatory-urn": "sp-v4-shrub-planter-1w",
}


def build_sheet_allocator(
    sheet_img: Image.Image,
    ts: dict[str, Any],
    pinned_slots: dict[str, int],
) -> tuple[Any, Any, int]:
    """Strict append-only 16px tile allocator with pixel-hash dedup."""
    cols = int(ts["tilesPerRow"])
    orig_count = int(ts["count"])
    pass_arr: list[dict[str, bool]] = list(ts["passability"])
    prio_arr: list[str] = list(ts["priority"])
    terr_arr: list[int] = list(ts.get("terrain") or [])
    while len(terr_arr) < orig_count:
        terr_arr.append(0)
    meta_arr: list[Any] = list(ts.get("tileMeta") or [])
    while len(meta_arr) < orig_count:
        meta_arr.append(None)

    # Snapshot all existing tiles (0..orig_count-1) to guarantee 0 pixel mutations
    orig_rows = math.ceil(orig_count / cols)
    assert sheet_img.width == cols * TILE_SIZE
    assert sheet_img.height >= orig_rows * TILE_SIZE
    orig_full_rows = orig_count // cols
    orig_rem_cols = orig_count % cols
    orig_head_bytes = sheet_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes()
    orig_tail_bytes = (
        sheet_img.crop((0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)).tobytes()
        if orig_rem_cols > 0
        else b""
    )

    state: dict[str, Any] = {
        "count": orig_count,
        "new_tiles": [],  # list of (tid, PIL.Image)
        "slot_map": dict(pinned_slots),
        "reused": 0,
        "appended": 0,
    }

    def _tile_bytes_at(tid: int) -> bytes:
        if tid < orig_count:
            cx = (tid % cols) * TILE_SIZE
            cy = (tid // cols) * TILE_SIZE
            return sheet_img.crop((cx, cy, cx + TILE_SIZE, cy + TILE_SIZE)).tobytes()
        for ntid, nim in state["new_tiles"]:
            if ntid == tid:
                return nim.tobytes()
        raise KeyError(f"Tile {tid} not found")

    def alloc_slot(
        slot_key: str,
        cell_img: Image.Image,
        pass_def: dict[str, bool],
        layer_str: str,
        meta_obj: dict[str, Any],
    ) -> int:
        cell_rgba = cell_img.convert("RGBA")
        cell_bytes = cell_rgba.tobytes()
        existing = state["slot_map"].get(slot_key)
        if existing is not None and 0 <= existing < state["count"]:
            if _tile_bytes_at(existing) == cell_bytes:
                state["reused"] += 1
                return existing
        tid = state["count"]
        state["count"] += 1
        state["new_tiles"].append((tid, cell_rgba))
        state["slot_map"][slot_key] = tid
        pass_arr.append(dict(pass_def))
        prio_arr.append(layer_str)
        terr_arr.append(0)
        meta_arr.append(meta_obj)
        state["appended"] += 1
        return tid

    def finalize() -> Image.Image:
        new_count = state["count"]
        new_rows = math.ceil(new_count / cols)
        out_img = Image.new("RGBA", (cols * TILE_SIZE, new_rows * TILE_SIZE), (0, 0, 0, 0))
        out_img.paste(sheet_img, (0, 0))
        for tid, nim in state["new_tiles"]:
            assert tid >= orig_count, f"Refusing to mutate existing tile {tid} < {orig_count}"
            cx = (tid % cols) * TILE_SIZE
            cy = (tid // cols) * TILE_SIZE
            out_img.paste(nim, (cx, cy))
        # Verify ZERO existing pixel mutations on tiles 0..orig_count-1
        after_head = out_img.crop((0, 0, cols * TILE_SIZE, orig_full_rows * TILE_SIZE)).tobytes()
        assert after_head == orig_head_bytes, "Existing tileset pixels (full rows) were mutated!"
        if orig_rem_cols > 0:
            after_tail = out_img.crop(
                (0, orig_full_rows * TILE_SIZE, orig_rem_cols * TILE_SIZE, (orig_full_rows + 1) * TILE_SIZE)
            ).tobytes()
            assert after_tail == orig_tail_bytes, "Existing tileset pixels (partial row) were mutated!"
        ts["count"] = new_count
        ts["passability"] = pass_arr
        ts["priority"] = prio_arr
        ts["terrain"] = terr_arr
        ts["tileMeta"] = meta_arr
        assert len(ts["passability"]) == new_count
        assert len(ts["priority"]) == new_count
        assert len(ts["terrain"]) == new_count
        assert len(ts["tileMeta"]) == new_count
        return out_img

    return alloc_slot, finalize, state


def compile_modular_part_kit(
    part_def: dict[str, Any],
    part_img: Image.Image,
    alloc_slot,
) -> tuple[dict[str, Any], list[int]]:
    pid = str(part_def["id"])
    kit_id = f"sp-bgen-part-{pid}"
    role = str(part_def.get("role", "prop_addon"))
    label = str(part_def.get("label") or pid)
    im = part_img.convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    is_stair = role == "terrace_stair"
    is_addon = role in ("prop_addon", "dormer_34", "chimney_topdown")

    base_tags = list(dict.fromkeys([
        "sp",
        "steampunk",
        "building-gen",
        "modular-part",
        f"part-role:{role}",
        role,
    ]))

    krows: list[dict[str, list[int]]] = []
    used_tids: list[int] = []
    has_lo = False
    has_up = False
    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())
            is_pass = is_stair
            put_lower = fully_opaque and not is_addon
            layer_str = "lower" if put_lower else "upper"
            meta_obj: dict[str, Any] = {
                "label": f"{label} ({rx + 1},{ry + 1})",
                "description": f"스팀펑크 조립형 건축 부품({role}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*base_tags, label],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"
            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"sp:bgen:cell:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    kit_obj: dict[str, Any] = {
        "id": kit_id,
        "kind": "section",
        "name": f"스팀펑크 모듈 부품 · {label}",
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"스팀펑크 조립형 건축 부품({role}, {w}x{h}) — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": "조립형 건물 외벽·지붕·개구부·부속 조합용 16px 격자 부품.",
            "tags": base_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["스팀펑크", "빅토리아 증기"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }
    return kit_obj, used_tids


def compile_indoor_remake(
    slug: str,
    png_path: Path,
    legacy_spec: dict[str, Any],
    legacy_kit: dict[str, Any],
    alloc_slot,
) -> tuple[dict[str, Any], dict[str, Any], list[int]]:
    legacy_id = f"sp-v2-in-{slug}"
    new_id = f"sp-ogv2-in-{slug}"
    im = Image.open(png_path).convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    assert w == int(legacy_kit["width"]) and h == int(legacy_kit["height"]), (
        f"{new_id}: dim {w}x{h} != legacy {legacy_kit['width']}x{legacy_kit['height']}"
    )

    kind = str(legacy_spec.get("kind", "floor"))
    up_px = int(legacy_spec.get("up", 16))
    up_rows = round(up_px / 16)
    ko = str(legacy_spec.get("ko") or legacy_kit.get("name") or slug)
    is_flat = kind == "flat"
    orig_tags = [str(t) for t in (legacy_spec.get("tags") or [])]
    kit_tags = list(dict.fromkeys([
        "sp",
        "steampunk",
        "indoor",
        "object-gen-v2",
        "remake",
        *orig_tags,
        str(legacy_spec.get("category") or "sp-indoor"),
    ]))

    # Determine layer code map from legacy roomSpec cells so overhang/footprint layering matches 1:1
    legacy_layer_by_grid: dict[tuple[int, int], int] = {}
    for cell_entry in legacy_spec.get("cells") or []:
        dx, dy, _tid, lcode = int(cell_entry[0]), int(cell_entry[1]), int(cell_entry[2]), int(cell_entry[3])
        gx = dx
        gy = dy + up_rows
        if 0 <= gx < w and 0 <= gy < h:
            legacy_layer_by_grid[(gx, gy)] = lcode

    krows: list[dict[str, list[int]]] = []
    spec_cells: list[list[int]] = []
    used_tids: list[int] = []
    has_lo = False
    has_up = False

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        dy = ry - up_rows
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            default_lcode = 1 if is_flat else (3 if dy < 0 else 2)
            lcode = legacy_layer_by_grid.get((rx, ry), default_lcode)
            is_pass = is_flat or lcode in (0, 1, 3)
            # In roomSpec: 0/1 = lower / lowerOverlay, 2/3 = upper / upperAbove
            # In structureKit: flat opaque cells can go lower/upper; keep upper for transparent props
            put_lower = is_flat and bool((arr[:, :, 3] == 255).all())
            layer_str = "lower" if put_lower else "upper"

            meta_obj: dict[str, Any] = {
                "label": f"{ko} ({rx + 1},{ry + 1})",
                "description": f"{ko} (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
                "role": "prop",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*kit_tags, ko],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            slot_key = f"sp:ogv2in:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"
            tid = alloc_slot(slot_key, cell, PASS if is_pass else SOLID, layer_str, meta_obj)
            used_tids.append(tid)
            if put_lower:
                los[rx] = tid
                has_lo = True
            else:
                ups[rx] = tid
                has_up = True
            spec_cells.append([rx, dy, tid, lcode])
        krows.append({"tiles": los, "upperTiles": ups})

    layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
    kit_obj: dict[str, Any] = {
        "id": new_id,
        "kind": "section",
        "name": ko,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{ko} — 스팀펑크 실내 기물 리메이크 (대체: {legacy_id}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": str(legacy_spec.get("place") or "실내 바닥/벽면 배치."),
            "tags": kit_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["스팀펑크", "빅토리아 증기"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
        },
    }

    spec_obj: dict[str, Any] = {
        "ko": ko,
        "w": int(legacy_spec.get("w", w)),
        "h": int(legacy_spec.get("h", max(1, h - up_rows))),
        "up": up_px,
        "kind": kind,
        "surface": bool(legacy_spec.get("surface", False)),
        "use": list(legacy_spec.get("use") or ["view"]),
        "desc": f"{ko} — object-gen-v2 스팀펑크 실내 기물 (대체: {legacy_id}).",
        "tags": list(dict.fromkeys([*orig_tags, "steampunk", "ogv2"])),
        "place": str(legacy_spec.get("place") or "실내 배치."),
        "category": str(legacy_spec.get("category") or "sp-indoor"),
        "category_ko": str(legacy_spec.get("category_ko") or "스팀펑크 실내 기물"),
        "cells": spec_cells,
    }
    if legacy_spec.get("stairs"):
        spec_obj["stairs"] = legacy_spec["stairs"]
    return kit_obj, spec_obj, used_tids


def upsert_kit(kits: list[dict[str, Any]], new_kit: dict[str, Any]) -> None:
    for idx, k in enumerate(kits):
        if k["id"] == new_kit["id"]:
            kits[idx] = new_kit
            return
    kits.append(new_kit)


def main() -> int:
    ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    sheet_doc = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    room_spec = json.loads(ROOM_SPEC_JSON.read_text(encoding="utf-8"))
    sheet_img = Image.open(CHIPSET_PNG).convert("RGBA")

    pinned: dict[str, int] = {}
    if REMAKE_BAKED_JSON.is_file():
        prev = json.loads(REMAKE_BAKED_JSON.read_text(encoding="utf-8"))
        pinned.update({str(k): int(v) for k, v in (prev.get("slotMap") or {}).items()})

    alloc_slot, finalize, state = build_sheet_allocator(sheet_img, ts, pinned)
    orig_count = int(ts["count"])
    kits: list[dict[str, Any]] = list(ts["structureKits"])
    kit_by_id = {k["id"]: k for k in kits}

    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()

    def record_waiver(im: Image.Image, kind: str, label: str) -> None:
        psha = pixel_sha256(im)
        if psha not in seen_sha:
            seen_sha.add(psha)
            waiver_items.append({
                "pixelSha256": psha,
                "kind": kind,
                "label": label,
                "width": im.width,
                "height": im.height,
            })

    # 1. Verify & bake steampunk-city-bgen-v2 (30 modular parts + 8 S/M compounds)
    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(BGEN_V2_KIT, write_assembled=False)
    if errors:
        raise RuntimeError("bgen-v2 verification failed:\n" + "\n".join(errors))
    for w in warnings:
        print(f"[WARN bgen-v2] {w}")

    baked_parts = 0
    for pdef in spec["parts"]:
        pid = str(pdef["id"])
        pim = part_images[pid]
        pkit, _ = compile_modular_part_kit(pdef, pim, alloc_slot)
        upsert_kit(kits, pkit)
        record_waiver(pim, "prop", f"steampunk_city/{pkit['id']}")
        baked_parts += 1

    baked_compounds = 0
    for comp in compounds:
        ckit, _ = _compile_compound_kit(
            comp,
            "sp",
            ["스팀펑크", "빅토리아 증기"],
            WAIVER_ID,
            alloc_slot,
        )
        upsert_kit(kits, ckit)
        record_waiver(comp.image, "structure", f"steampunk_city/{comp.id}")
        baked_compounds += 1

    # 2. Verify & bake all 36 sp-ogv2-in-* indoor remakes
    allowed_rgb = load_palette(SP_PALETTE)
    legacy_in_ids = sorted(k["id"] for k in kits if k["id"].startswith("sp-v2-in-"))
    assert len(legacy_in_ids) == 36, f"Expected 36 sp-v2-in-* kits, found {len(legacy_in_ids)}"

    baked_indoor = 0
    for legacy_id in legacy_in_ids:
        slug = legacy_id.removeprefix("sp-v2-in-")
        png_path = REMAKE_PIECES_DIR / f"sp-ogv2-in-{slug}.png"
        assert png_path.is_file(), f"Missing remake PNG: {png_path}"
        rep = verify_sprite(png_path, allowed_rgb, forbid_pure_black=True)
        assert rep.ok, f"verify_sprite failed for {png_path}: {rep}"
        assert legacy_id in room_spec["objects"], f"Missing {legacy_id} in steampunkRoomSpec.json"
        new_kit, new_spec, _ = compile_indoor_remake(
            slug,
            png_path,
            room_spec["objects"][legacy_id],
            kit_by_id[legacy_id],
            alloc_slot,
        )
        upsert_kit(kits, new_kit)
        room_spec["objects"][new_kit["id"]] = new_spec
        record_waiver(Image.open(png_path).convert("RGBA"), "prop", f"steampunk_city/{new_kit['id']}")
        baked_indoor += 1

    # 3. Aggressive Retirement (ai.supersededBy) — NEVER touch protected story objects
    full_retire_map = dict(LEGACY_SUPERSEDE_MAP)
    for legacy_id in legacy_in_ids:
        slug = legacy_id.removeprefix("sp-v2-in-")
        full_retire_map[legacy_id] = f"sp-ogv2-in-{slug}"

    all_ids_now = {k["id"] for k in kits}
    for old_id, new_id in full_retire_map.items():
        assert old_id not in PROTECTED_STORY_IDS, f"Refusing to retire protected story object {old_id}"
        assert new_id in all_ids_now, f"Retirement target {new_id} (for {old_id}) not found!"
        assert new_id not in full_retire_map, f"Chained retirement target {new_id} (for {old_id})!"

    retired_newly = 0
    retired_total = 0
    for k in kits:
        kid = k["id"]
        if kid in full_retire_map:
            ai = k.setdefault("ai", {})
            if not ai.get("supersededBy"):
                retired_newly += 1
            ai["supersededBy"] = full_retire_map[kid]
        if (k.get("ai") or {}).get("supersededBy"):
            retired_total += 1

    # Verify story object order invariant (`sp-stairs-down` before `sp-hatch-down`)
    order = [k["id"] for k in kits]
    assert order.index("sp-stairs-down") < order.index("sp-hatch-down")
    for pid in PROTECTED_STORY_IDS:
        pk = next(k for k in kits if k["id"] == pid)
        assert not (pk.get("ai") or {}).get("supersededBy"), f"Protected kit {pid} was superseded!"

    # 4. Finalize & save sheet + JSONs + waiver
    out_img = finalize()
    ts["structureKits"] = kits
    out_img.save(CHIPSET_PNG, format="PNG", optimize=True)

    # Update sheet JSON metadata
    sheet_doc["count"] = ts["count"]
    sheet_doc["tilesPerRow"] = int(ts["tilesPerRow"])

    TILESET_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SHEET_JSON.write_text(json.dumps(sheet_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ROOM_SPEC_JSON.write_text(json.dumps(room_spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    WAIVER_JSON.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_JSON.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "waiverId": WAIVER_ID,
                "issuedAt": "2026-12-08T13:35:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit Steampunk overhaul approval 2026-12-08)",
                "note": (
                    "오너 명시 지시(2026-12-08: '공격적으로 쳐내고 저것들 다시 만드는게 낫겠다. "
                    "건물들은 building gen v2 carbon으로 타일 + 오브젝트로 따로 만들어서 조립형으로 하고, "
                    "오브젝트는 object gen v2 carbon medium으로 하면 될거고'). "
                    "3/4 관문 미통과 — 오너 면제 (bundle·shared 전용, store 출구 불가)."
                ),
                "contexts": ["bundle", "shared"],
                "items": waiver_items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    REMAKE_BAKED_JSON.parent.mkdir(parents=True, exist_ok=True)
    REMAKE_BAKED_JSON.write_text(
        json.dumps(
            {
                "waiverId": WAIVER_ID,
                "origCount": orig_count,
                "newCount": ts["count"],
                "appendedTiles": state["appended"],
                "reusedTiles": state["reused"],
                "bakedParts": baked_parts,
                "bakedCompounds": baked_compounds,
                "bakedIndoorRemakes": baked_indoor,
                "retiredNewly": retired_newly,
                "retiredTotal": retired_total,
                "activeTotal": len(kits) - retired_total,
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Steampunk overhaul baked! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"new kits: {baked_parts} modular parts + {baked_compounds} S/M bgen buildings + {baked_indoor} indoor remakes | "
        f"kits: {len(kits)} total, {retired_total} superseded (+{retired_newly} newly retired), "
        f"{len(kits) - retired_total} active clean kits"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
