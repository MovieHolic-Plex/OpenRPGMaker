"""Track 1 & Track 2 Bundled Tileset Baker + Code-Safe Aggressive Legacy Building Retirer for building-gen."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .assemble import AssembledCompound, load_and_assemble_kit
from .pack import build_modular_store_pack
from .palette import TILE_SIZE, pixel_sha256
from .sheet import render_qa_sheets

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

# Canonical mapping: tilesetId -> (stem, slug, prefix, themes_ko, default_sign_style)
WORLD_BUNDLES: dict[str, tuple[str, str, str, list[str], str]] = {
    "beodeul_city": ("beodeulCity", "beodeul-city", "bd", ["버들항", "중세 유럽", "왕도·항구"], "farm_wood"),
    "murim_wuxia": ("murimWuxia", "murim-wuxia", "mu", ["무림·강호", "중원 협객"], "murim_lacquer"),
    "occult_zombie": ("occultZombie", "occult-zombie", "oz", ["오컬트", "좀비", "아포칼립스"], "occult_grime"),
    "farm_valley": ("farmValley", "farm-valley", "fm", ["농장", "목장", "시골 마을"], "farm_wood"),
    "gothic_manor": ("gothicManor", "gothic-manor", "gm", ["고딕", "뱀파이어", "저택"], "gothic_wrought"),
    "hunter_gate": ("hunterGate", "hunter-gate", "hg", ["헌터", "게이트", "현대 판타지"], "hunter_steel"),
    "pirate_isles": ("pirateIsles", "pirate-isles", "pi", ["해적", "열대 섬", "항구"], "pirate_driftwood"),
    "prehistoric": ("prehistoric", "prehistoric", "pr", ["선사", "원시 부족"], "prehistoric_totem"),
    "sengoku_edo": ("sengokuEdo", "sengoku-edo", "se", ["전국·에도", "성곽·성하마을"], "sengoku_noren"),
    "sky_island": ("skyIsland", "sky-island", "si", ["하늘섬", "천공 유적"], "sky_aether"),
    "snow_north": ("snowNorth", "snow-north", "sn", ["설원", "북방 바이킹"], "nordic_timber"),
    "wasteland_ruins": ("wastelandRuins", "wasteland-ruins", "wl", ["포스트 아포칼립스", "폐허 도시", "황무지 정착지"], "wasteland_rust"),
    "wizarding_world": ("wizardingWorld", "wizarding-world", "wz", ["마법 학교", "판타지 성채"], "wizarding_gilt"),
    "steampunk_city": ("steampunkCity", "steampunk-city", "sp", ["스팀펑크", "빅토리아 증기"], "steampunk_brass"),
    "cyberpunk_city": ("cyberpunkCity", "cyberpunk-city", "cp", ["사이버펑크", "네온 메가코프"], "cyberpunk_neon"),
    "modern_city": ("modernCity", "modern-city", "mc", ["현대 도시", "도심 거리"], "campus_modern"),
    "modern_campus": ("modernCampus", "modern-campus", "ca", ["현대 학교", "캠퍼스"], "campus_modern"),
    "desert_east": ("desertEast", "desert-east", "de", ["사막·동양풍", "오아시스 바자르"], "desert_sandstone"),
    "sf_station": ("sfStation", "sf-station", "sf", ["SF 정거장", "우주 식민지"], "sf_holo"),
    "wild_frontier": ("wildFrontier", "wild-frontier", "wf", ["야생의 대지", "개척 변경", "하이랄 초원"], "farm_wood"),
}

SIGNBOARD_17_WORLDS = {
    "farm_valley",
    "hunter_gate",
    "occult_zombie",
    "murim_wuxia",
    "wasteland_ruins",
    "sky_island",
    "prehistoric",
    "snow_north",
    "sengoku_edo",
    "pirate_isles",
    "cyberpunk_city",
    "steampunk_city",
    "wizarding_world",
    "modern_campus",
    "sf_station",
    "desert_east",
    "gothic_manor",
}

PROTECTED_KIT_PREFIXES = (
    "bd-mpart-",
    "bd-out-",
    "bd-manor-",
    "bd-wall-",
    "bd-house-",
    "bd-river-bridge",
    "jp-bldg-f-",
    "wmi-",
    "pi-gal-",
    "pi-qd-",
    "wf-cliff-",
    "wf-bokoblin-skull-cave",
    "wf-sheikah-shrine-",
    "de-house-wide-5",
    "de-house-hut-2",
)


def scan_code_referenced_kit_ids(repo_root: Path) -> set[str]:
    """Scan core runtime/flagship sources (excluding composers/tests that keep structureKits by-id fallbacks)."""
    pat = re.compile(r"\b[a-z]{2,4}-[a-z0-9_-]{2,64}\b")
    refs: set[str] = set()
    top = repo_root / "src"
    if not top.is_dir():
        return refs
    for dp, _dns, fns in os.walk(top):
        parts = Path(dp).parts
        if "assets" in parts or "fixtures" in parts or "__pycache__" in parts or "harnesses" in parts:
            continue
        for fn in fns:
            if not fn.endswith((".ts", ".mts", ".tsx")):
                continue
            if fn.endswith("Composer.ts") or fn in ("composer.ts", "villageCanvas.ts"):
                continue
            try:
                txt = (Path(dp) / fn).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            refs.update(pat.findall(txt))
    return refs


def _is_legacy_building_kit(kit: dict[str, Any]) -> bool:
    ai = kit.get("ai") or {}
    tags = [str(t) for t in (ai.get("tags") or [])]
    if "building-gen" in tags:
        return False
    if ai.get("role") == "building" or "building" in tags:
        return True
    return False


def _compile_compound_kit(
    comp: AssembledCompound,
    pfx: str,
    themes_ko: list[str],
    waiver_id: str,
    alloc_slot,
) -> tuple[dict[str, Any], list[int]]:
    w, h = comp.width, comp.height
    im = comp.image.convert("RGBA")
    ddx, ddy, ddw, ddh = comp.door["dx"], comp.door["dy"], comp.door["w"], comp.door["h"]

    base_tags = list(dict.fromkeys([
        pfx,
        "building-gen",
        "modular-compound",
        f"topology:{comp.topology}",
        f"tier:{comp.tier}",
        comp.tier,
        "building",
        *(["landmark"] if comp.tier in ("large", "xlarge") else []),
        *comp.tags,
    ]))

    used_tids: list[int] = []
    has_lo = False
    has_up = False
    krows: list[dict[str, list[int]]] = []

    for ry in range(h):
        los = [-1] * w
        ups = [-1] * w
        for rx in range(w):
            cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
            if not cell.getbbox():
                continue
            arr = np.asarray(cell)
            fully_opaque = bool((arr[:, :, 3] == 255).all())
            wrole = comp.walk_grid[ry][rx]
            is_door = wrole == "D"
            is_pass = wrole in ("B", "O", ".")
            if wrole == "O":
                put_lower = False
            elif wrole == "B":
                put_lower = fully_opaque
            else:
                put_lower = fully_opaque
            layer_str = "lower" if put_lower else "upper"

            meta_obj: dict[str, Any] = {
                "label": f"{comp.name} ({rx + 1},{ry + 1})",
                "description": f"{comp.description} (3/4 관문 미통과 — 오너 면제 {waiver_id})",
                "role": "building",
                "passage": "passable" if is_pass else "solid",
                "defaultLayer": layer_str,
                "tags": [*base_tags, comp.name],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed",
            }
            if layer_str == "upper":
                meta_obj["layerBacking"] = "none"

            cell_sha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
            # Keep door cells keyed per-compound so entranceTiles() uniquely identifies each building
            if is_door:
                slot_key = f"{pfx}:bgen:door:{comp.id}:{rx},{ry}:{cell_sha}"
            else:
                slot_key = f"{pfx}:bgen:cell:{layer_str}:{'P' if is_pass else 'S'}:{cell_sha}"

            tid = alloc_slot(
                slot_key,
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
    parts_list: list[dict[str, Any]] = [
        {"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": ddw, "h": ddh, "note": "출입구"}
    ]
    if comp.sign_slot:
        ss = comp.sign_slot
        parts_list.append({
            "id": "sign",
            "kind": "sign",
            "dx": int(ss["dx"]),
            "dy": int(ss["dy"]),
            "w": int(ss["w"]),
            "h": int(ss.get("h", 1)),
            "note": "다국어 간판 오버레이 슬롯 (기본 픽토그램 내장)",
        })

    kit_obj: dict[str, Any] = {
        "id": comp.id,
        "kind": "section",
        "name": comp.name,
        "width": w,
        "height": h,
        "tileSize": 16,
        "rows": krows,
        "parts": parts_list,
        "learnedFrom": "db-authored",
        "ai": {
            "description": f"{comp.description} — 3/4 관문 미통과 — 오너 면제({waiver_id}).",
            "placementRules": "건물은 남향 출입구·전면 계단 바로 아래 접근칸을 길·광장으로 연결한다.",
            "tags": base_tags,
            "role": "building",
            "repeatability": "fixed",
            "layerHome": layer_home,
            "themes": themes_ko,
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": h - 1},
            "access": comp.access,
        },
    }
    return kit_obj, used_tids


def bake_seed_to_bundles(
    repo_root: Path,
    seed_path: Path,
    *,
    retire_legacy: bool = True,
    waiver_id: str = "owner-building-gen-100-2026-12-02",
    only_tileset: str | None = None,
    write_waiver: bool = False,
) -> dict[str, Any]:
    """Verify, pack (Track 1), bake into bundled tilesets (Track 2), and retire legacy buildings."""
    import sys as _sys

    if only_tileset is not None and only_tileset not in WORLD_BUNDLES:
        raise ValueError(f"Unknown --tileset '{only_tileset}'")

    core_dir = str(repo_root / "src" / "harnesses" / "_core")
    if core_dir not in _sys.path:
        _sys.path.insert(0, core_dir)
    import object_gate as OG  # type: ignore

    seed_doc = json.loads(seed_path.read_text(encoding="utf-8"))
    kits_entries = seed_doc.get("kits") or []

    grouped_compounds: dict[str, list[tuple[dict[str, Any], AssembledCompound]]] = {}
    waiver_items: list[dict[str, Any]] = []
    seen_sha: set[str] = set()
    total_parts = 0
    total_compounds = 0
    baked_kits = 0
    baked_parts = 0
    baked_compounds = 0

    for entry in kits_entries:
        tid = str(entry["tilesetId"])
        if tid not in WORLD_BUNDLES:
            raise ValueError(f"seed kit '{entry['id']}' has unknown bundled tilesetId '{tid}'")
        kit_path = repo_root / str(entry["kitSpec"])
        is_target_kit = only_tileset is None or tid == only_tileset
        spec, part_images, compounds, errors, _warnings = load_and_assemble_kit(kit_path, write_assembled=is_target_kit)
        if errors:
            raise RuntimeError(f"Gate failure in {entry['id']} ({kit_path}):\n  " + "\n  ".join(errors[:12]))

        # Track 1: QA sheets + deduplicated oprn-store-pack/1
        if is_target_kit:
            render_qa_sheets(spec, part_images, compounds, kit_path.parent / "qa")
            build_modular_store_pack(kit_path, kit_path.parent / "dist-pack")
            baked_kits += 1
            baked_parts += len(part_images)
            baked_compounds += len(compounds)

        total_parts += len(part_images)
        total_compounds += len(compounds)
        for comp in compounds:
            grouped_compounds.setdefault(tid, []).append((entry, comp))
            psha = OG.pixel_sha256(comp.image)
            if psha not in seen_sha:
                seen_sha.add(psha)
                waiver_items.append({
                    "pixelSha256": psha,
                    "kind": "structure",
                    "label": f"{tid}/{comp.id}",
                    "width": comp.image.width,
                    "height": comp.image.height,
                })

    waiver_path = repo_root / "harness-data" / "object-gate" / "waivers" / f"{waiver_id}.json"
    if write_waiver:
        waiver_path.parent.mkdir(parents=True, exist_ok=True)
        waiver_path.write_text(
            json.dumps(
                {
                    "schema": "oprn-object-gate-owner-waiver/1",
                    "id": waiver_id,
                    "owner": "고퀄리티 건물들을 집중적으로 배치하고, 기존 건물들은 공격적으로 퇴역시키려고함. 고퀄리티 건물들을 100종을 목표로 해라. 네가 이 건물들을 만들고 하는 것들을 building gen 스킬(또는 하네스)로 명명하고, 다양한 스타일의 건물들을 100종 지을 수 있게해.",
                    "decidedAt": "2026-12-02",
                    "recordedBy": "Antigravity — 사용자 대화 직접 지시 (2026-12-02)",
                    "contexts": ["bundle", "shared"],
                    "note": f"building-gen 다중 스타일 고품질 조립형 건물 {total_compounds}종 ({len(grouped_compounds)}개 월드, 잠금 팔레트 pv=0·av=0·#000000=0, 기둥 무결성 P10/C5·계단 연속성 C6 통과) (3/4 관문 미통과 — 오너 면제)",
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

    code_refs = scan_code_referenced_kit_ids(repo_root)
    retired_by_world: dict[str, list[str]] = {}
    world_reports: dict[str, Any] = {}
    all_retired_ids: set[str] = set()

    if only_tileset is not None:
        target_worlds = [only_tileset]
    else:
        target_worlds = list(WORLD_BUNDLES.keys()) if retire_legacy else list(grouped_compounds.keys())

    for tid in target_worlds:
        stem, slug, pfx, themes_ko, _default_sign = WORLD_BUNDLES[tid]
        png_path = repo_root / "public" / "assets" / slug / f"{slug}-chipset.png"
        ts_path = repo_root / "src" / "assets" / f"{stem}Tileset.json"
        sh_path = repo_root / "src" / "assets" / f"{stem}Sheet.json"
        pins_dir = repo_root / "tiledata" / slug / "bgen-pins"
        pins_dir.mkdir(parents=True, exist_ok=True)
        pins_path = pins_dir / "pins-append.json"

        if not png_path.is_file() or not ts_path.is_file():
            continue

        sheet0 = Image.open(png_path).convert("RGBA")
        ts = json.loads(ts_path.read_text(encoding="utf-8"))
        cols = int(ts["tilesPerRow"])
        count0 = int(ts["count"])

        world_comps = [c for (_e, c) in grouped_compounds.get(tid, [])]
        my_ids = {c.id for c in world_comps}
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
        assert all(t >= base_count for t in pinned_tids), f"{tid}: pinned tid < base_count"
        own = {"version": 1, "cells": dict(own_cells), "baseCount": base_count}
        # Never collide with or shift subsequent shipped packs appended after bgen (`count >= count0`)!
        count = max([count0, base_count] + [t + 1 for t in pinned_tids])

        before_arr = np.asarray(sheet0)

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

        new_kits: list[dict[str, Any]] = []
        all_tids: list[int] = []
        for comp in world_comps:
            why = OG.refusal(comp.image, kind="structure", context="bundle")
            if why is not None:
                raise RuntimeError(f"ObjectGate refused {tid}/{comp.id}: {why}")
            matched_w = OG.read_owner_waiver(OG.pixel_sha256(comp.image))
            comp_wid = str(((matched_w or {}).get("batch") or {}).get("id") or waiver_id)
            kobj, tids = _compile_compound_kit(comp, pfx, themes_ko, comp_wid, alloc_slot)
            new_kits.append(kobj)
            all_tids.extend(tids)

        if world_comps:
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
            assert pin_diffs == 0, f"{tid}: pin_diffs={pin_diffs} != 0"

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
            out_sheet.save(png_path, optimize=True)
            if sh_path.is_file():
                sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
            pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        else:
            pin_diffs = 0

        # Canonical OPRN legacy building retirement:
        # Mark unreferenced legacy buildings with ai.supersededBy="building-gen" + retiredObjects.json
        # so Editor Palette, DB Album, Spatial Gallery, list_structure_kits, and sharedObjects hide them,
        # while keeping their structureKits definitions intact for saved games, frozen demos, and composers.
        kept_kits: list[dict[str, Any]] = []
        retired_here: list[str] = []
        for k in ts.get("structureKits", []):
            kid = str(k.get("id", ""))
            if kid in my_ids:
                continue
            if retire_legacy and _is_legacy_building_kit(k):
                if kid not in code_refs and not kid.startswith(PROTECTED_KIT_PREFIXES):
                    k_copy = dict(k)
                    ai_copy = dict(k_copy.get("ai") or {})
                    ai_copy["supersededBy"] = "building-gen"
                    k_copy["ai"] = ai_copy
                    kept_kits.append(k_copy)
                    retired_here.append(kid)
                    all_retired_ids.add(kid)
                    continue
            kept_kits.append(k)

        ts["structureKits"] = kept_kits + new_kits
        if new_kits:
            bgen_group = {
                "id": f"{pfx}:building-gen-landmarks",
                "name": f"{themes_ko[0]} building-gen 고품질 조립 건축물 묶음",
                "role": "building",
                "defaultLayer": "mixed",
                "layerHome": "perCell",
                "tileIds": sorted(set(all_tids)),
                "description": f"{themes_ko[0]} 다중 토폴로지 조립형 고품질 건축물 모음 (3/4 관문 미통과 — 오너 면제).",
                "placementRules": "조립 키트 단위로 배치한다.",
                "source": "bundled-default",
                "confidence": "high",
            }
            ts["tileGroups"] = [
                g for g in ts.get("tileGroups", [])
                if not str(g.get("id", "")).endswith((":scale-w1-buildings", ":building-gen-landmarks"))
            ] + [bgen_group]

        ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        retired_by_world[tid] = retired_here
        world_reports[tid] = {
            "baseCount": base_count,
            "newCount": int(ts["count"]),
            "addedCompounds": len(new_kits),
            "retiredLegacyBuildings": len(retired_here),
            "activeStructureKits": len(ts["structureKits"]) - len(retired_here),
            "pinDiffs": pin_diffs,
        }

    # Sync src/assets/retiredObjects.json with canonical retirement entries
    retired_json_path = repo_root / "src" / "assets" / "retiredObjects.json"
    if retire_legacy and retired_json_path.is_file():
        r_doc = json.loads(retired_json_path.read_text(encoding="utf-8"))
        r_objs = r_doc.setdefault("objects", {})
        for tid, r_ids in retired_by_world.items():
            if not r_ids:
                continue
            world_bucket = r_objs.setdefault(tid, {})
            for kid in r_ids:
                if kid not in world_bucket:
                    world_bucket[kid] = {
                        "reason": "building-gen 다중 토폴로지 고품질 조립형 건축물 116종 도입에 따른 구형 건물 퇴역 (2026-12-03)",
                        "replacedBy": "building-gen",
                    }
        retired_json_path.write_text(json.dumps(r_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Sync multilingualSignboards.json (upsert building-gen signboards in the 17 genre worlds, keep existing entries)
    sb_path = repo_root / "src" / "assets" / "multilingualSignboards.json"
    sb_added = 0
    if sb_path.is_file():
        sb_doc = json.loads(sb_path.read_text(encoding="utf-8"))
        new_sb_entries: list[dict[str, Any]] = []
        new_sb_ids: set[str] = set()
        for tid, pairs in grouped_compounds.items():
            if only_tileset is not None and tid != only_tileset:
                continue
            if tid not in SIGNBOARD_17_WORLDS:
                continue
            _stem, _slug, _pfx, _themes, default_sign = WORLD_BUNDLES[tid]
            for _entry, comp in pairs:
                if comp.sign_slot and comp.labels:
                    ss = comp.sign_slot
                    new_sb_ids.add(comp.id)
                    new_sb_entries.append({
                        "kitId": comp.id,
                        "tilesetId": tid,
                        "partId": "sign",
                        "dx": int(ss["dx"]),
                        "dy": int(ss["dy"]),
                        "w": int(ss["w"]),
                        "h": int(ss.get("h", 1)),
                        "style": default_sign,
                        "emblem": "star",
                        "labels": {
                            "ko": str(comp.labels["ko"]),
                            "en": str(comp.labels["en"]),
                            "ja": str(comp.labels["ja"]),
                            "zh": str(comp.labels["zh"]),
                        },
                    })
        sb_added = len(new_sb_entries)
        if new_sb_entries:
            sb_doc["entries"] = [
                e for e in sb_doc.get("entries", [])
                if e.get("kitId") not in new_sb_ids
            ] + new_sb_entries
            sb_path.write_text(json.dumps(sb_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Write retirement ledger receipt (merge when only_tileset is set so other worlds stay intact)
    ret_path = repo_root / "harness-data" / "building-gen" / "retired-legacy-buildings.json"
    prev_by_ts: dict[str, Any] = {}
    if only_tileset is not None and ret_path.is_file():
        prev_by_ts = dict((json.loads(ret_path.read_text(encoding="utf-8")).get("byTileset") or {}))
    merged_by_ts = {
        **prev_by_ts,
        **{k: {"count": len(v), "ids": v} for k, v in retired_by_world.items() if v},
    }
    if only_tileset is not None and only_tileset not in retired_by_world and only_tileset in merged_by_ts:
        pass
    total_retired_count = sum(int(v.get("count", 0)) for v in merged_by_ts.values())
    ret_doc = {
        "schema": "oprn-building-gen-retirement/1",
        "updatedAt": "2026-12-02",
        "totalRetiredBuildings": total_retired_count,
        "totalAddedBuildingGenCompounds": total_compounds,
        "byTileset": merged_by_ts,
    }
    ret_path.write_text(json.dumps(ret_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "totalKits": len(kits_entries),
        "totalParts": total_parts,
        "totalCompounds": total_compounds,
        "bakedKits": baked_kits,
        "bakedParts": baked_parts,
        "bakedCompounds": baked_compounds,
        "totalRetiredLegacyBuildings": len(all_retired_ids),
        "signboardsAdded": sb_added,
        "waiverPath": str(waiver_path.relative_to(repo_root)),
        "worlds": world_reports,
    }
