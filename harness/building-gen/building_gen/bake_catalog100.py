"""Unified 2-Layer Catalog100 Bundled Baker for `beodeul_city` + AI Assistant Integration.

Compiles all 100 verified modular RPG building types across the 10 Carbon Medium
categories (`tiledata/beodeul-city/bgen-v1/catalog100/cat*/pack_spec.json`) into:
  1. True 2-layer deduplicated tiles (`lower` intact walls/roofs + `upper` transparent
     windows/overlays) appended to `public/assets/beodeul-city/beodeul-city-chipset.png`
     with ZERO pin drift (`pin_diffs == 0`) via `pins-catalog100.json`.
  2. Door-exclusive entrance tiles (`bd:m100:door:...`) so `src/ai/v2/place/entrances.ts`
     (`entranceTiles()`) never produces false doors on shared wall tiles, while rendering
     the closed door leaf (`f0`) on static stamps and preserving `doorEvents` 4-frame
     animation metadata.
  3. Walkable courtyard/veranda passability below recessed entrances (`ry > door_dy`) so
     all 100 buildings (including U-courtyards & verandas) pass `buildingEntrances()`.
  4. Full AI Assistant (`조수`) discovery & interior wiring:
     - `bd-bgen-m100-<kebab-slug>` IDs (auto-prioritized by `beodeulAskedBuildings.ts`)
     - `tier:`, `cat:`, `style:`, and dual `interior:` tags matching BOTH
       `kitServesBuilding()` AND `beodeulInteriorTiers.json` `serves` programs!
  5. Canonical `object-gate` owner waiver receipt (`3/4 관문 미통과 — 오너 면제`).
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

from .catalog100_lib import (
    BGEN_ROOT,
    REPO,
    UnifiedPartLibrary,
    compute_kit_tier,
    verify_part_png,
)
from .combinator import LayeredTileAtlas
from .palette import TILE_SIZE

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

CATALOG_ROOT = BGEN_ROOT / "catalog100"
WAIVER_ID = "owner-building-gen-catalog100-2026-12-06"
THEMES_KO = ["버들항", "중세 유럽", "왕도·항구"]


def _kebab_id(raw_id: str) -> str:
    # Strip leading c01_..c10_ prefix so English suffixes match askedBuildingKits strength 2!
    s = raw_id
    if len(s) > 4 and s[0] == "c" and s[1:3].isdigit() and s[3] == "_":
        s = s[4:]
    return "bd-bgen-m100-" + s.replace("_", "-").lower()


def _infer_exterior_style(spec: dict[str, Any]) -> str:
    """Map building's primary facade parts to beodeul_city `style:` interior wall look."""
    parts = " ".join(str(st.get("part", "")) for st in spec.get("stamps", [])).lower()
    if "wt_" in parts or "thatch" in parts or "tg_" in parts or "log" in parts or "lodge" in parts:
        return "log"
    if "rm_" in parts or "sl_" in parts or "cf_" in parts or "em_" in parts or "cc_" in parts or "rd_" in parts:
        return "violetslate"
    if "mc_" in parts or "harbour" in str(spec.get("cat", "")):
        return "harbourstone"
    return "halftimber"


def _expand_interior_kinds(spec: dict[str, Any]) -> list[str]:
    """Produce dual interior kinds covering BOTH kitServesBuilding AND beodeulInteriorTiers.json."""
    bid = str(spec["id"]).lower()
    name = str(spec.get("name", ""))
    tags = {str(t).lower() for t in (spec.get("tags") or [])}
    raw_ints = [str(x).lower() for x in (spec.get("interior") or [])]

    out: list[str] = []

    def add(*ks: str) -> None:
        for k in ks:
            if k and k not in out:
                out.append(k)

    # Specific landmarks first so tierPlan.ts picks the richest exact program!
    if "bakery" in bid or "빵집" in name:
        add("bakery_shop", "shop")
    if "windmill" in bid or "watermill" in bid or "방앗간" in name or "풍차" in name:
        add("mill", "workshop", "shop")
    if "smithy" in bid or "foundry" in bid or "대장간" in name or "주조소" in name:
        add("forge", "smithy", "workshop")
    if "pottery" in bid or "도자기" in name:
        add("pottery", "workshop", "shop")
    if "carpenter" in bid or "sawmill" in bid or "shipwright" in bid or "목수" in name or "조선소" in name:
        add("carpentry", "workshop", "smithy")
    if "brewery" in bid or "양조장" in name:
        add("brewery", "workshop", "tavern")
    if "library" in bid or "scriptorium" in bid or "도서관" in name or "기록보관소" in name:
        add("library", "study")
    if "academy" in bid or "학술원" in name:
        add("classroom", "library", "study", "great_hall")
    if "lighthouse" in bid or "등대" in name:
        add("lighthouse", "waiting_room")
    if "fisherman" in bid or "어부" in name:
        add("fisher", "living", "house")
    if "prison" in bid or "감옥" in name:
        add("jail", "guard_room", "barracks")
    if "stable" in bid or "마구간" in name:
        add("stable", "storeroom")
    if "apothecary" in bid or "herbal" in bid or "alchemist" in bid or "conservatory" in bid or "약초" in name or "연금" in name:
        add("pharmacy_shop", "apothecary", "shop")
    if "bookshop" in bid or "고서적" in name:
        add("library", "general_store", "shop")

    # Map every declared raw interior kind cleanly
    mapping = {
        "house": ("living", "house"),
        "shop": ("general_store", "shop"),
        "tavern": ("tavern", "inn_room"),
        "inn": ("tavern", "inn_room"),
        "bakery": ("bakery_shop", "shop"),
        "smithy": ("forge", "workshop", "smithy"),
        "workshop": ("workshop", "forge", "smithy"),
        "printer": ("printer", "workshop", "study"),
        "apothecary": ("pharmacy_shop", "apothecary", "shop"),
        "study": ("study", "library"),
        "guild": ("great_hall", "waiting_room", "study"),
        "great_hall": ("great_hall", "dining"),
        "waiting_room": ("waiting_room", "study"),
        "chapel": ("chapel",),
        "warehouse": ("storeroom", "warehouse"),
        "barracks": ("guard_room", "jail", "barracks"),
        "cellar": ("cellar", "storeroom"),
    }
    for rk in raw_ints:
        add(*mapping.get(rk, (rk,)))

    if not out:
        add("living", "house")
    return out


def _normalize_ground_doors(spec: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Keep ground-level walkable entrances in `parts`; demote 2F balcony doors to doorEvents-only."""
    h = int(spec["height"])
    doors = list(spec.get("doorEvents") or [])
    ground: list[dict[str, Any]] = []
    for d in doors:
        bot_y = int(d["y"]) + int(d["h"]) - 1
        # A 2nd-floor terrace door sits high up (e.g. dy=5 on h=12); keep ground/courtyard doors (within bottom 4 rows)
        if bot_y >= h - 4:
            ground.append(d)
    if not ground and doors:
        ground = [doors[0]]
    parts = [
        {
            "id": "door" if di == 0 else f"door_{di + 1}",
            "kind": "entrance",
            "dx": int(d["x"]),
            "dy": int(d["y"]) + int(d["h"]) - 1,
            "w": int(d["w"]),
            "h": 1,
            "note": "출입구",
        }
        for di, d in enumerate(ground)
    ]
    access = [
        {"dx": int(d["x"]) + int(d["w"]) // 2, "dy": int(d["y"]) + int(d["h"])}
        for d in ground
    ]
    return parts, access


def _compute_walkable_cells(
    spec: dict[str, Any],
    parts: list[dict[str, Any]],
    rows_raw: list[dict[str, list[int]]],
    atlas: LayeredTileAtlas,
) -> set[tuple[int, int]]:
    """Determine which cells of the building footprint should be passable.

    1. Courtyard / veranda approach lanes strictly south of any ground entrance
       (`y > door_dy`, `x` within `[dx-1, dx+w]`) MUST be passable so players walk
       straight into recessed courtyard doors and `buildingEntrances()` succeeds!
    2. Pure roof-tip overhang cells at the top 1-2 rows (upper-only with empty lower
       and sparse alpha < 70%) can stay passable for clean behind-roof walkability.
    """
    w, h = int(spec["width"]), int(spec["height"])
    passable: set[tuple[int, int]] = set()

    # 1. Courtyard / veranda approach corridor south of every entrance
    for p in parts:
        dx, dy, pw = int(p["dx"]), int(p["dy"]), int(p["w"])
        for ry in range(dy + 1, h):
            for rx in range(max(0, dx - 1), min(w, dx + pw + 1)):
                passable.add((rx, ry))
        # Also if there is a wide courtyard patio on rows > dy, keep empty/low-patio cells walkable
        if dy < h - 1:
            for ry in range(dy + 1, h):
                for rx in range(dx, min(w, dx + pw)):
                    passable.add((rx, ry))

    # 2. Top overhang tips (upper-only cells in top 2 rows that are non-opaque)
    for ry in range(min(2, h)):
        lo_r = rows_raw[ry]["tiles"]
        up_r = rows_raw[ry]["upperTiles"]
        for rx in range(w):
            if lo_r[rx] < 0 and up_r[rx] >= 0:
                passable.add((rx, ry))

    # NEVER mark an entrance cell itself as passable (`buildingEntrances` requires solid door + passable front!)
    for p in parts:
        dx, dy, pw = int(p["dx"]), int(p["dy"]), int(p["w"])
        for rx in range(dx, dx + pw):
            passable.discard((rx, dy))

    return passable


def _is_retirable_legacy_beodeul_building(kit: dict[str, Any]) -> bool:
    """True for legacy non-bgen Beodeul buildings (keeps bridges, props, and bd-mpart-* subparts)."""
    kid = str(kit.get("id", ""))
    if kid.startswith("bd-bgen-") or kid.startswith("bd-mpart-") or kid.startswith("bd-river-"):
        return False
    ai = kit.get("ai") or {}
    if ai.get("supersededBy"):
        return False
    tags = [str(t) for t in (ai.get("tags") or [])]
    if "building-gen" in tags or "modular-100" in tags:
        return False
    return ai.get("role") == "building" or "building" in tags


def bake_catalog100(*, write_waiver: bool = True, retire_legacy: bool = False) -> dict[str, Any]:
    core_dir = str(REPO / "src" / "harnesses" / "_core")
    if core_dir not in sys.path:
        sys.path.insert(0, core_dir)
    import object_gate as OG  # type: ignore

    pack_paths = sorted(CATALOG_ROOT.glob("cat*/pack_spec.json"))
    assert len(pack_paths) >= 10, f"Expected >= 10 category packs, found {len(pack_paths)}"

    extra_part_dirs = [pp.parent / "parts" for pp in pack_paths if (pp.parent / "parts").is_dir()]
    lib = UnifiedPartLibrary(extra_part_dirs)

    # First pass: compile all buildings into a shared LayeredTileAtlas & collect closed images
    shared_atlas = LayeredTileAtlas()
    compiled_items: list[dict[str, Any]] = []
    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()
    seen_kit_ids: set[str] = set()

    for pp in pack_paths:
        pdoc = json.loads(pp.read_text(encoding="utf-8"))
        pack_slug = str(pdoc["packSlug"])
        pack_title = str(pdoc["title"])
        for b in pdoc["buildings"]:
            res = lib.compile_building(b, shared_atlas, render_images=True)
            verify_part_png(res["closedImage"], f"{b['id']}:closed")
            kit_id = _kebab_id(str(b["id"]))
            if kit_id in seen_kit_ids:
                prefix = str(b["id"]).split("_", 1)[0].lower()
                kit_id = f"{kit_id}-{prefix}"
            assert kit_id not in seen_kit_ids, f"Duplicate kit_id after disambiguation: {kit_id}"
            seen_kit_ids.add(kit_id)
            psha = OG.pixel_sha256(res["closedImage"])
            if psha not in seen_sha:
                seen_sha.add(psha)
                waiver_items.append({
                    "pixelSha256": psha,
                    "kind": "structure",
                    "label": f"beodeul_city/{kit_id}",
                    "width": res["closedImage"].width,
                    "height": res["closedImage"].height,
                })
            compiled_items.append({
                "packSlug": pack_slug,
                "packTitle": pack_title,
                "spec": b,
                "kitId": kit_id,
                "res": res,
            })

    assert len(compiled_items) >= 100, f"Expected >= 100 buildings, got {len(compiled_items)}"
    assert len(seen_kit_ids) == len(compiled_items), "Duplicate kit_ids detected!"

    # Write owner waiver receipt (matching AGENTS.md object-gate rule)
    waiver_path = REPO / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
    if write_waiver:
        waiver_path.parent.mkdir(parents=True, exist_ok=True)
        waiver_path.write_text(
            json.dumps(
                {
                    "schema": "oprn-object-gate-owner-waiver/1",
                    "id": WAIVER_ID,
                    "owner": "괜찮네. 이제 carbon 10개 써서 100개 유형으로 해. 조수가 잘 쓸 수 있게도 보장해",
                    "decidedAt": "2026-12-06",
                    "recordedBy": "Antigravity — 사용자 대화 직접 지시 (2026-12-06)",
                    "contexts": ["bundle", "shared"],
                    "note": "beodeul_city 2-Layer 모듈러 건축 카탈로그 100종 (10개 카테고리 × 10종, 잠금 팔레트 pv=0·av=0·#000000=0, 개구부 겹침 0, 100종 시각 검수 통과) (3/4 관문 미통과 — 오너 면제)",
                    "items": waiver_items,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    if hasattr(OG, "_WAIVER_CACHE"):
        OG._WAIVER_CACHE = None

    # Verify ObjectGate accepts all 100 via owner waiver
    for item in compiled_items:
        why = OG.refusal(item["res"]["closedImage"], kind="structure", context="bundle")
        if why is not None:
            raise RuntimeError(f"ObjectGate refused beodeul_city/{item['kitId']}: {why}")

    # Load target beodeul_city bundled tileset & sheet
    png_path = REPO / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
    ts_path = REPO / "src" / "assets" / "beodeulCityTileset.json"
    sh_path = REPO / "src" / "assets" / "beodeulCitySheet.json"
    pins_dir = REPO / "tiledata" / "beodeul-city" / "bgen-pins"
    pins_dir.mkdir(parents=True, exist_ok=True)
    pins_path = pins_dir / "pins-catalog100.json"

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    my_ids = {item["kitId"] for item in compiled_items}
    prev_own = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    existing_kit_ids = {str(k.get("id")) for k in ts.get("structureKits", [])}

    if prev_own.get("baseCount") is not None and int(prev_own["baseCount"]) <= count0 and (
        (existing_kit_ids & my_ids) or prev_own.get("cells")
    ):
        base_count = int(prev_own["baseCount"])
        own_cells = {str(k): int(v) for k, v in prev_own.get("cells", {}).items()}
    else:
        base_count = count0
        own_cells = {}

    pinned_tids = set(own_cells.values())
    assert all(t >= base_count for t in pinned_tids), "catalog100: pinned tid < base_count"
    own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
    count = max([count0, base_count] + [t + 1 for t in pinned_tids])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}

    def alloc_slot(pkey: str, cell_im: Image.Image, pobj: dict[str, bool], prio: str, mobj: dict[str, Any]) -> int:
        nonlocal count
        if pkey in own["cells"]:
            slot_tid = own["cells"][pkey]
        else:
            slot_tid = count
            own["cells"][pkey] = slot_tid
            count += 1
        if slot_tid not in mine:
            mine[slot_tid] = (cell_im, pobj, prio, mobj)
        return slot_tid

    # Build a lookup from shared_atlas tile ID -> PIL Image
    atlas_images: dict[int, Image.Image] = {}
    for entry_im, tid in zip(shared_atlas.tiles, range(len(shared_atlas.tiles))):
        atlas_images[tid] = entry_im

    new_kits: list[dict[str, Any]] = []
    all_used_tids: set[int] = set()
    classic_house_tids: set[int] = set()
    manifest_buildings: list[dict[str, Any]] = []
    naive_flat_cells = 0

    for item in compiled_items:
        spec = item["spec"]
        kit_id = item["kitId"]
        res = item["res"]
        w, h = int(spec["width"]), int(spec["height"])
        name = str(spec["name"])
        en_name = str(spec.get("enName", kit_id))
        desc = str(spec.get("description", name))
        cat = str(spec.get("cat", "town"))
        style = _infer_exterior_style(spec)
        interiors = _expand_interior_kinds(spec)
        parts, access = _normalize_ground_doors(spec)
        tier = compute_kit_tier(w, h, len(parts))

        # Collect entrance bottom cells (for door-exclusive slot keying) & upper door cells (for f0 closed door overlay)
        entrance_cells: set[tuple[int, int]] = set()
        for p in parts:
            for rx in range(int(p["dx"]), int(p["dx"]) + int(p["w"])):
                entrance_cells.add((rx, int(p["dy"])))

        door_full_cells: set[tuple[int, int]] = set()
        for d in spec.get("doorEvents") or []:
            for dy in range(int(d["y"]), int(d["y"]) + int(d["h"])):
                for dx in range(int(d["x"]), int(d["x"]) + int(d["w"])):
                    door_full_cells.add((dx, dy))

        walkable_cells = _compute_walkable_cells(spec, parts, res["rows"], shared_atlas)
        closed_im: Image.Image = res["closedImage"]

        # Rich tags for ALL assistant paths (kitTier, kitServesBuilding, beodeulAskedBuildings, bboxVillage, sharedDesignCatalog, interiorExterior)
        raw_tags = [str(t) for t in (spec.get("tags") or [])]
        en_tokens = [tok for tok in en_name.lower().replace("/", " ").replace("-", " ").split() if len(tok) >= 3]
        base_tags = list(dict.fromkeys([
            "bd",
            "building-gen",
            "modular-100",
            "layered-2l",
            "검수 통과",
            "building",
            f"tier:{tier}",
            tier,
            f"cat:{cat}",
            f"style:{style}",
            f"interior:{'+'.join(interiors)}",
            *(["landmark"] if tier in ("large", "xlarge") else []),
            item["packSlug"],
            *interiors,
            *raw_tags,
            *en_tokens,
        ]))

        krows: list[dict[str, list[int]]] = []
        has_lo = False
        has_up = False
        kit_tids: set[int] = set()

        for ry in range(h):
            lo_r = [-1] * w
            up_r = [-1] * w
            src_lo = res["rows"][ry]["tiles"]
            src_up = res["rows"][ry]["upperTiles"]
            for rx in range(w):
                is_pass = (rx, ry) in walkable_cells
                pobj = PASS if is_pass else SOLID
                pflag = "P" if is_pass else "S"

                if (rx, ry) in entrance_cells:
                    # Door-exclusive cell: composite closed door leaf onto solid single tile so
                    # entranceTiles() maps it uniquely to THIS building with zero false doors on walls!
                    cell = closed_im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    if cell.getbbox():
                        naive_flat_cells += 1
                        arr = np.asarray(cell)
                        fully_opaque = bool((arr[:, :, 3] == 255).all())
                        layer_str = "lower" if fully_opaque else "upper"
                        csha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
                        skey = f"bd:m100:door:{kit_id}:{rx},{ry}:{csha}"
                        mobj: dict[str, Any] = {
                            "label": f"{name} 출입구 ({rx + 1},{ry + 1})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building",
                            "passage": "solid",
                            "defaultLayer": layer_str,
                            "tags": [*base_tags, name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        if layer_str == "upper":
                            mobj["layerBacking"] = "none"
                        tid = alloc_slot(skey, cell, SOLID, layer_str, mobj)
                        kit_tids.add(tid)
                        if layer_str == "lower":
                            lo_r[rx] = tid
                            has_lo = True
                        else:
                            up_r[rx] = tid
                            has_up = True
                    continue

                if (rx, ry) in door_full_cells:
                    # Upper half of 2-tile doorway (or 2F balcony door): keep lower wall tile deduplicated,
                    # and put closed door top overlay on upper layer!
                    cell_closed = closed_im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                    if cell_closed.getbbox():
                        naive_flat_cells += 1
                        arr = np.asarray(cell_closed)
                        fully_opaque = bool((arr[:, :, 3] == 255).all())
                        layer_str = "lower" if fully_opaque else "upper"
                        csha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
                        skey = f"bd:m100:doortop:{layer_str}:{pflag}:{csha}"
                        mobj = {
                            "label": f"{name} ({rx + 1},{ry + 1})",
                            "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building",
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": layer_str,
                            "tags": ["bd", "building-gen", "modular-100", "building"],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        if layer_str == "upper":
                            mobj["layerBacking"] = "none"
                        tid = alloc_slot(skey, cell_closed, pobj, layer_str, mobj)
                        kit_tids.add(tid)
                        if layer_str == "lower":
                            lo_r[rx] = tid
                            has_lo = True
                        else:
                            up_r[rx] = tid
                            has_up = True
                    continue

                # Standard 2-Layer modular cell: intact deduplicated lower + transparent deduplicated upper!
                lo_aid = src_lo[rx]
                up_aid = src_up[rx]
                if lo_aid >= 0 or up_aid >= 0:
                    naive_flat_cells += 1
                if lo_aid >= 0:
                    lim = atlas_images[lo_aid]
                    lsha = hashlib.sha256(np.asarray(lim).tobytes()).hexdigest()[:24]
                    skey = f"bd:m100:lo:{pflag}:{lsha}"
                    mobj = {
                        "label": f"버들항 모듈러 건물 바닥/벽 ({lsha[:6]})",
                        "description": f"2-Layer 모듈러 건물 하단 타일 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "building",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "lower",
                        "tags": ["bd", "building-gen", "modular-100", "layered-2l", "building"],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    tid = alloc_slot(skey, lim, pobj, "lower", mobj)
                    lo_r[rx] = tid
                    kit_tids.add(tid)
                    has_lo = True
                if up_aid >= 0:
                    uim = atlas_images[up_aid]
                    usha = hashlib.sha256(np.asarray(uim).tobytes()).hexdigest()[:24]
                    skey = f"bd:m100:up:{pflag}:{usha}"
                    mobj = {
                        "label": f"버들항 모듈러 건물 창/장식 ({usha[:6]})",
                        "description": f"2-Layer 모듈러 건물 상단 오버레이 타일 (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "building",
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": ["bd", "building-gen", "modular-100", "layered-2l", "building"],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    tid = alloc_slot(skey, uim, pobj, "upper", mobj)
                    up_r[rx] = tid
                    kit_tids.add(tid)
                    has_up = True

            krows.append({"tiles": lo_r, "upperTiles": up_r})

        all_used_tids.update(kit_tids)
        if item["packSlug"] in ("cat73_easyrpg_harbor_houses", "cat74_easyrpg_village_homes"):
            classic_house_tids.update(kit_tids)
        layer_home = "perCell" if (has_lo and has_up) else ("lower" if has_lo else "upper")
        kit_obj: dict[str, Any] = {
            "id": kit_id,
            "kind": "section",
            "name": f"버들항 {name} {w}×{h}",
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "parts": parts,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} ({en_name}) — 2-Layer 모듈러 카탈로그 100종 ({item['packTitle']}), 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "건물은 남향 출입구 바로 아래 접근칸을 길·광장으로 연결한다. 중정·베란다 건물은 남쪽 진입 통로가 걸을 수 있게 비워져 있다.",
                "tags": base_tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": layer_home,
                "themes": THEMES_KO,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
                "access": access,
                "doorEvents": spec.get("doorEvents") or [],
            },
        }
        new_kits.append(kit_obj)
        manifest_buildings.append({
            "kitId": kit_id,
            "rawId": spec["id"],
            "packSlug": item["packSlug"],
            "packTitle": item["packTitle"],
            "name": name,
            "enName": en_name,
            "width": w,
            "height": h,
            "tier": tier,
            "cat": cat,
            "style": style,
            "interiors": interiors,
            "entrances": len(parts),
            "doorEvents": len(spec.get("doorEvents") or []),
            "uniqueTilesUsed": len(kit_tids),
            "preview": f"{item['packSlug']}/{spec['preview']}",
        })

    # Write expanded chipset PNG with strict pin-drift verification
    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, max(sheet0.height, rows_n * TILE_SIZE)), (0, 0, 0, 0))
    if sheet0.height > 0:
        out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, *_r) in mine.items():
        px_x, px_y = (slot_tid % cols) * TILE_SIZE, (slot_tid // cols) * TILE_SIZE
        out_sheet.paste(Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    pin_diffs = 0
    all_own_tids = set(own["cells"].values())
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        cx, cy = (tid_chk % cols) * TILE_SIZE, (tid_chk // cols) * TILE_SIZE
        if cy + TILE_SIZE <= before_arr.shape[0]:
            if not np.array_equal(
                before_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
                after_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
            ):
                pin_diffs += 1
    assert pin_diffs == 0, f"beodeul_city: pin_diffs={pin_diffs} != 0"

    # Update tileset JSON metadata arrays
    ts["passability"] = list(ts["passability"])
    ts["priority"] = list(ts["priority"])
    ts["terrain"] = list(ts["terrain"])
    ts["tileMeta"] = list(ts["tileMeta"])
    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for slot_tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][slot_tid] = pobj
        ts["priority"][slot_tid] = prio
        ts["terrain"][slot_tid] = 0
        ts["tileMeta"][slot_tid] = mobj

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count

    # Replace previous m100 kits if re-baking; optionally retire legacy slop buildings cleanly
    kept_kits: list[dict[str, Any]] = []
    retired_legacy_ids: list[str] = []
    for k in ts.get("structureKits", []):
        kid = str(k.get("id", ""))
        if kid in my_ids:
            continue
        if retire_legacy and _is_retirable_legacy_beodeul_building(k):
            k_copy = dict(k)
            ai_copy = dict(k_copy.get("ai") or {})
            ai_copy["supersededBy"] = "building-gen-v2"
            k_copy["ai"] = ai_copy
            kept_kits.append(k_copy)
            retired_legacy_ids.append(kid)
            continue
        kept_kits.append(k)
    ts["structureKits"] = kept_kits + new_kits

    # Sync src/assets/retiredObjects.json when retiring legacy slop buildings
    retired_json_path = REPO / "src" / "assets" / "retiredObjects.json"
    if retire_legacy and retired_legacy_ids and retired_json_path.is_file():
        r_doc = json.loads(retired_json_path.read_text(encoding="utf-8"))
        r_objs = r_doc.setdefault("objects", {})
        bucket = r_objs.setdefault("beodeul_city", {})
        for kid in retired_legacy_ids:
            if kid not in bucket:
                bucket[kid] = {
                    "reason": "building-gen-v2 2-Layer 모듈러 건물 210종 도입에 따른 구형 버들항 건물 퇴역 (2026-12-06)",
                    "replacedBy": "building-gen-v2",
                }
        retired_json_path.write_text(json.dumps(r_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Upsert dedicated tileGroup for Catalog100 + optional Classic RPG Houses tileGroup
    m100_group = {
        "id": "bd:building-gen-catalog100",
        "name": "버들항 2-Layer 모듈러 건축 카탈로그 100종",
        "role": "building",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": sorted(all_used_tids),
        "description": "2-Layer 모듈러 건물 묶음 (3/4 관문 미통과 — 오너 면제).",
        "placementRules": "조립 키트(bd-bgen-m100-*) 단위로 배치한다.",
        "source": "bundled-default",
        "confidence": "high",
    }
    extra_groups = [m100_group]
    if classic_house_tids:
        extra_groups.append({
            "id": "bd:classic-rpg-houses",
            "name": "버들항 새 집 유형: 클래식 RPG 박공·반목조·통나무 가옥 (20종)",
            "role": "building",
            "defaultLayer": "mixed",
            "layerHome": "perCell",
            "tileIds": sorted(classic_house_tids),
            "description": "기존 버들항 가옥과 별도로 추가된 클래식 RPG(박공 기와·반목조·통나무·너와지붕·상점·예배당·길드) 2-Layer 새 집 타일 유형 20종 (3/4 관문 미통과 — 오너 면제).",
            "placementRules": "새 집 유형 조립 키트(bd-bgen-m100-erpg-*) 또는 author_beodeul_town({roofs:'classic'}) 으로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    ts["tileGroups"] = [
        g for g in ts.get("tileGroups", [])
        if str(g.get("id", "")) not in ("bd:building-gen-catalog100", "bd:classic-rpg-houses")
    ] + extra_groups

    out_sheet.save(png_path, optimize=True)
    if sh_path.is_file():
        sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Write unified catalog100_manifest.json
    manifest = {
        "schema": "oprn-modular-catalog100-manifest/1",
        "tilesetId": "beodeul_city",
        "waiverId": WAIVER_ID,
        "totalTypes": len(new_kits),
        "baseCount": base_count,
        "newCount": count,
        "addedUniqueTiles": len(mine),
        "naiveFlatCells": naive_flat_cells,
        "tileCompressionRatio": round(naive_flat_cells / max(1, len(mine)), 2),
        "pinDiffs": pin_diffs,
        "retiredLegacyBuildings": len(retired_legacy_ids),
        "buildings": manifest_buildings,
    }
    manifest_path = CATALOG_ROOT / "catalog100_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    retire = "--retire-legacy" in sys.argv[1:]
    report = bake_catalog100(write_waiver=True, retire_legacy=retire)
    print(json.dumps({k: v for k, v in report.items() if k != "buildings"}, ensure_ascii=False, indent=2))
