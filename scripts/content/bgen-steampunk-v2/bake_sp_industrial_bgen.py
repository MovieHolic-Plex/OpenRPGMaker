#!/usr/bin/env python3
"""Strict Append-Only Baker for `steampunk-city-bgen-v2-industrial`.

Appends to `steampunk_city` (`public/assets/steampunk-city/steampunk-city-chipset.png`,
`src/assets/steampunkCityTileset.json`, `src/assets/steampunkCitySheet.json`):
  1. 31 modular 16px Industrial Boiler & Airship Dock parts (`sp-bgen-part-spi2_*`).
  2. 2 standalone `upper`-layer lit-window overlay stamps
     (`sp-bgen-part-spi2_win_foundry_arch_lit`, `sp-bgen-part-spi2_win_workshop_bay_lit`)
     that snap pixel-for-pixel over daytime building windows for night/furnace lighting.
  3. 8 daytime S/M Industrial & Airship Dock buildings (`sp-bgen-*`), tile-deduplicated.
  4. Owner-waive receipt `harness-data/object-gate/waivers/owner-sp-industrial-bgen-2026-12-09.json`
     (`contexts: ["bundle", "shared"]`, honest `3/4 관문 미통과 — 오너 면제`).

Strict append-only contract: NEVER mutates existing tile indices `0..orig_count-1`.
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

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import load_and_assemble_kit  # noqa: E402
from building_gen.bake import PASS, SOLID, _compile_compound_kit  # noqa: E402
from building_gen.palette import TILE_SIZE, load_palette, pixel_sha256  # noqa: E402

WAIVER_ID = "owner-sp-industrial-bgen-2026-12-09"
TILESET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCityTileset.json"
SHEET_JSON = REPO_ROOT / "src" / "assets" / "steampunkCitySheet.json"
CHIPSET_PNG = REPO_ROOT / "public" / "assets" / "steampunk-city" / "steampunk-city-chipset.png"
KIT_DIR = REPO_ROOT / "tiledata" / "steampunk-city" / "bgen-v2-industrial"
KIT_JSON = KIT_DIR / "kit.json"
OVERLAYS_JSON = KIT_DIR / "overlays" / "overlays.json"
BAKED_JSON = KIT_DIR / "baked.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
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

# Option B (owner decision 2026-12-09): unify Steampunk street/dock/industrial buildings on
# cohesive `sp-bgen-*` riveted brick/copper pixel art by superseding flat `sp-v4` & high-contrast
# `sp-ogv2-v3` street buildings to their `sp-bgen-*` equivalents (append-only; 0 deleted tiles).
OPTION_B_SUPERSEDE_MAP: dict[str, str] = {
    "sp-v4-rowhouse-terrace-a": "sp-bgen-town-rowhouse",
    "sp-v4-rowhouse-terrace-b": "sp-bgen-terrace-cottage",
    "sp-v4-rowhouse-narrow-4w": "sp-bgen-town-rowhouse",
    "sp-v4-brick-annex-5w": "sp-bgen-boiler-pumphouse",
    "sp-v4-steam-pumpworks": "sp-bgen-boiler-pumphouse",
    "sp-v4-foreman-canteen": "sp-bgen-foundry-smithy",
    "sp-ogv2-bld-airship-mooring": "sp-bgen-airship-berth-office",
    "sp-ogv2-bld-locomotive-depot": "sp-bgen-guild-rail-foundry",
    "sp-ogv2-v3-bld-royal-apothecary": "sp-bgen-royal-apothecary",
    "sp-ogv2-v3-bld-crimson-tavern": "sp-bgen-gaslamp-tavern",
    "sp-ogv2-v3-bld-cobalt-telegraph": "sp-bgen-pressure-gauge-tower",
    "sp-ogv2-v3-bld-bathstone-bakery": "sp-bgen-steam-bakery",
    "sp-ogv2-v3-bld-prussian-haberdasher": "sp-bgen-brass-gear-shop",
    "sp-ogv2-v3-bld-copper-foundry-hall": "sp-bgen-foundry-smithy",
}


def build_sheet_allocator(
    sheet_img: Image.Image,
    ts: dict[str, Any],
    pinned_slots: dict[str, int],
) -> tuple[Any, Any, dict[str, Any]]:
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
        "new_tiles": [],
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
    *,
    force_upper: bool = False,
) -> tuple[dict[str, Any], list[int]]:
    pid = str(part_def["id"])
    kit_id = f"sp-bgen-part-{pid}"
    role = str(part_def.get("role", "prop_addon"))
    label = str(part_def.get("label") or part_def.get("name") or pid)
    im = part_img.convert("RGBA")
    w = im.width // TILE_SIZE
    h = im.height // TILE_SIZE
    is_stair = role == "terrace_stair"
    is_overlay = force_upper or role in ("prop_addon", "dormer_34", "chimney_topdown", "window")

    extra_tags = [str(t) for t in (part_def.get("tags") or [])]
    base_tags = list(dict.fromkeys([
        "sp",
        "steampunk",
        "industrial",
        "building-gen",
        "modular-part",
        f"part-role:{role}",
        role,
        *extra_tags,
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
            put_lower = fully_opaque and not is_overlay
            layer_str = "lower" if put_lower else "upper"
            meta_obj: dict[str, Any] = {
                "label": f"{label} ({rx + 1},{ry + 1})",
                "description": f"스팀펑크 산업·비행선 조립 부품({role}) · 3/4 관문 미통과 — 오너 면제({WAIVER_ID})",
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
    placement_rules = (
        "주간 건물 외벽 창문 위에 upper 레이어로 덮어씌워 야간·용광로 점등 연출용으로 배치."
        if force_upper
        else "조립형 산업·비행선 건물 외벽·지붕·개구부·부속 조합용 16px 격자 부품."
    )
    kit_obj: dict[str, Any] = {
        "id": kit_id,
        "kind": "section",
        "name": f"스팀펑크 공창 오버레이 · {label}" if force_upper else f"스팀펑크 모듈 부품 · {label}",
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"스팀펑크 산업·비행선 건축 부품({role}, {w}x{h}) — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
            "placementRules": placement_rules,
            "tags": base_tags,
            "role": "prop",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": ["스팀펑크", "빅토리아 증기", "산업·비행선"],
            "origin": "ai",
            "confidence": "high",
            "snap": "wall" if role == "window" else "floor",
        },
    }
    return kit_obj, used_tids


def upsert_kit(kits: list[dict[str, Any]], new_kit: dict[str, Any]) -> None:
    for idx, k in enumerate(kits):
        if k["id"] == new_kit["id"]:
            kits[idx] = new_kit
            return
    kits.append(new_kit)


def main() -> int:
    ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
    sheet_doc = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    sheet_img = Image.open(CHIPSET_PNG).convert("RGBA")
    pal = load_palette(PALETTE_PATH)

    pinned: dict[str, int] = {}
    if BAKED_JSON.is_file():
        prev = json.loads(BAKED_JSON.read_text(encoding="utf-8"))
        pinned.update({str(k): int(v) for k, v in (prev.get("slotMap") or {}).items()})

    alloc_slot, finalize, state = build_sheet_allocator(sheet_img, ts, pinned)
    orig_count = int(ts["count"])
    kits: list[dict[str, Any]] = list(ts["structureKits"])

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

    # 1. Verify & bake 31 modular industrial parts + 8 daytime S/M buildings
    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(KIT_JSON, write_assembled=False)
    if errors:
        raise RuntimeError("bgen-v2-industrial verification failed:\n" + "\n".join(errors))
    for w in warnings:
        print(f"[WARN] {w}")

    baked_parts = 0
    for pdef in spec["parts"]:
        pid = str(pdef["id"])
        pim = part_images[pid]
        pkit, _ = compile_modular_part_kit(pdef, pim, alloc_slot)
        upsert_kit(kits, pkit)
        record_waiver(pim, "prop", f"steampunk_city/{pkit['id']}")
        baked_parts += 1

    # 2. Verify & bake 2 standalone upper-layer lit-window overlays
    ov_doc = json.loads(OVERLAYS_JSON.read_text(encoding="utf-8"))
    baked_overlays = 0
    for odef in ov_doc["overlays"]:
        oid = str(odef["id"])
        opath = KIT_DIR / "overlays" / str(odef["file"])
        assert opath.is_file(), f"Missing overlay PNG: {opath}"
        oim = Image.open(opath).convert("RGBA")
        arr = np.asarray(oim)
        assert bool(((arr[:, :, 3] == 0) | (arr[:, :, 3] == 255)).all()), f"{oid}: non-binary alpha"
        for rgb in {tuple(int(v) for v in px) for px in arr[arr[:, :, 3] == 255][:, :3]}:
            assert rgb != (0, 0, 0), f"{oid}: pure black pixel"
            assert rgb in pal.allowed_rgb, f"{oid}: off-palette color {rgb}"
        okit, _ = compile_modular_part_kit(odef, oim, alloc_slot, force_upper=True)
        assert okit["ai"]["layerHome"] == "upper", f"{oid}: expected upper layerHome"
        upsert_kit(kits, okit)
        record_waiver(oim, "prop", f"steampunk_city/{okit['id']}")
        baked_overlays += 1

    # 3. Bake 8 daytime assembled compounds
    baked_compounds = 0
    for comp in compounds:
        ckit, _ = _compile_compound_kit(
            comp,
            "sp",
            ["스팀펑크", "빅토리아 증기", "산업·비행선"],
            WAIVER_ID,
            alloc_slot,
        )
        upsert_kit(kits, ckit)
        record_waiver(comp.image, "structure", f"steampunk_city/{comp.id}")
        baked_compounds += 1

    # 3b. Option B unification: retire mismatched flat/high-contrast street buildings & collapse 2-hop chains
    all_ids_now = {k["id"] for k in kits}
    for old_id, target_id in OPTION_B_SUPERSEDE_MAP.items():
        assert old_id not in PROTECTED_STORY_IDS, f"Refusing to retire protected story object {old_id}"
        assert target_id in all_ids_now, f"Supersede target {target_id} missing!"
        assert target_id not in OPTION_B_SUPERSEDE_MAP, f"Chained supersede target {target_id}!"

    retired_option_b = 0
    repointed_chains = 0
    for k in kits:
        kid = k["id"]
        ai = k.setdefault("ai", {})
        if kid in OPTION_B_SUPERSEDE_MAP:
            ai["supersededBy"] = OPTION_B_SUPERSEDE_MAP[kid]
            retired_option_b += 1
        elif ai.get("supersededBy") in OPTION_B_SUPERSEDE_MAP:
            ai["supersededBy"] = OPTION_B_SUPERSEDE_MAP[ai["supersededBy"]]
            repointed_chains += 1

    # Verify zero chained supersededBy pointers across entire tileset
    sup_by = {k["id"]: (k.get("ai") or {}).get("supersededBy") for k in kits}
    for kid, tgt in sup_by.items():
        if tgt and tgt in all_ids_now:
            assert not sup_by.get(tgt), f"Chained supersededBy {kid} -> {tgt} -> {sup_by.get(tgt)}"

    # Verify story object order & protection invariants
    order = [k["id"] for k in kits]
    assert order.index("sp-stairs-down") < order.index("sp-hatch-down")
    for pid in PROTECTED_STORY_IDS:
        pk = next(k for k in kits if k["id"] == pid)
        assert not (pk.get("ai") or {}).get("supersededBy"), f"Protected kit {pid} was superseded!"

    # 4. Finalize & write outputs
    out_img = finalize()
    ts["structureKits"] = kits
    out_img.save(CHIPSET_PNG, format="PNG", optimize=True)

    sheet_doc["count"] = ts["count"]
    sheet_doc["tilesPerRow"] = int(ts["tilesPerRow"])

    TILESET_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SHEET_JSON.write_text(json.dumps(sheet_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    WAIVER_JSON.parent.mkdir(parents=True, exist_ok=True)
    WAIVER_JSON.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "waiverId": WAIVER_ID,
                "issuedAt": "2026-12-09T04:05:00Z",
                "issuedBy": "owner (standing Carbon/Fable waiver + explicit pilot approval with lit-window overlays 2026-12-09)",
                "note": (
                    "오너 승인(2026-12-09: 스팀펑크 산업·비행선 공창 파일럿 8건물 주간 유리창본 + "
                    "독립 upper 점등 창문 오버레이 2종 별도 추가 후 굽기). "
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

    BAKED_JSON.write_text(
        json.dumps(
            {
                "waiverId": WAIVER_ID,
                "origCount": orig_count,
                "newCount": ts["count"],
                "appendedTiles": state["appended"],
                "reusedTiles": state["reused"],
                "bakedParts": baked_parts,
                "bakedLitOverlays": baked_overlays,
                "bakedCompounds": baked_compounds,
                "slotMap": state["slot_map"],
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print(
        f"[OK] Baked steampunk-city-bgen-v2-industrial! tiles: {orig_count} -> {ts['count']} "
        f"(+{state['appended']} appended, {state['reused']} dedup-reused) | "
        f"kits added: {baked_parts} parts + {baked_overlays} lit-window upper overlays + {baked_compounds} buildings"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
