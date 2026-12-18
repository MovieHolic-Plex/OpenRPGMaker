#!/usr/bin/env python3
"""Universal World-Balance Objects Packager, Owner-Waiver Manifest & Strict Append-Only Bundled Baker.

Supports all 18 under-500 OpenRPGMaker worlds under `tiledata/world-objects/<world_id>/<cat_slug>/`.

Commands:
  python3 scripts/content/bake_world_objects.py pack <world_id> [cat_code ...]
  python3 scripts/content/bake_world_objects.py manifest <world_id> [cat_code ...] --batch <waiver_id>
  python3 scripts/content/bake_world_objects.py gate <world_id> [cat_code ...]
  python3 scripts/content/bake_world_objects.py bake <world_id> [cat_code ...] --batch <waiver_id> [--dry]
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

import object_gate as OG  # noqa: E402
from objectgen_v2.pack import build_store_pack  # noqa: E402

T = 16
WORLD_OBJ_ROOT = ROOT / "tiledata" / "world-objects"
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

# Exact tag strings that must NEVER appear standalone in kit.ai.tags so rank-1 lookup
# never collides with story/CI-tested legacy objects.
PROTECTED_EXACT_TAGS: set[str] = {
    "우물", "벤치", "이정표", "빨래", "꽃밭", "입간판", "펌프", "돌벤치", "돌 벤치",
    "맷돌", "포도압착기", "포도 압착기", "모루", "벌통", "묘비", "쇠울타리", "쇠 울타리",
    "뗏목", "부표", "고인돌", "선바위", "징검돌", "큰바위", "큰 바위", "작은바위", "작은 바위",
    "큰그루터기", "큰 그루터기", "통발", "담금구유", "담금 구유", "편자걸이", "편자 걸이",
    "소금가마", "소금 가마", "사과압착기", "사과 압착기", "층분수", "층 분수", "빵집간판", "빵집 간판",
    "족쇄", "벽사슬", "벽 사슬", "감방소품", "감방 소품", "짚침상", "짚 침상", "감옥침상", "감옥 침상",
    "철창", "감옥철창", "철창문", "기록부", "기록장", "장부", "관측작업대", "관측 작업대", "열쇠", "쪽지",
    "봉인제단", "봉인 제단", "제단", "봉인", "화단", "샘", "물이솟는돌샘", "두루마리", "표식", "돌무더기",
    "빛나는파편", "샘의심장", "비문돌", "비문", "통", "나무통", "술통", "게시판", "알림판", "레버",
    "바닥레버", "지하입구", "내려가는계단", "방문", "나무문", "세이브수정", "세이브",
    "보물지도", "보물 지도", "항해일지", "항해 일지", "선장",
}

# world_id -> (asset_stem, chipset_png_rel, theme_ko, default_palette_rel, owned_prefix)
WORLDS: dict[str, tuple[str, str, str, str, str]] = {
    "wizarding_world": ("wizardingWorld", "public/assets/wizarding-world/wizarding-world-chipset.png", "마법 학교", "harness/object-gen-v2/palettes/fable-city.json", "wz-"),
    "sf_station": ("sfStation", "public/assets/sf-station/sf-station-chipset.png", "SF 정거장", "harness/object-gen-v2/palettes/hunter-gate.json", "sf-"),
    "farm_valley": ("farmValley", "public/assets/farm-valley/farm-valley-chipset.png", "농장·목장", "harness/object-gen-v2/palettes/farm-valley.json", "fm-"),
    "cyberpunk_city": ("cyberpunkCity", "public/assets/cyberpunk-city/cyberpunk-city-chipset.png", "사이버펑크", "harness/object-gen-v2/palettes/fable-city.json", "cp-"),
    "murim_wuxia": ("murimWuxia", "public/assets/murim-wuxia/murim-wuxia-chipset.png", "무림 강호", "harness/object-gen-v2/palettes/murim-wuxia.json", "mu-"),
    "occult_zombie": ("occultZombie", "public/assets/occult-zombie/occult-zombie-chipset.png", "K-오컬트", "harness/object-gen-v2/palettes/occult-zombie.json", "oz-"),
    "sengoku_edo": ("sengokuEdo", "public/assets/sengoku-edo/sengoku-edo-chipset.png", "전국·에도", "harness/object-gen-v2/palettes/sengoku-edo.json", "se-"),
    "wasteland_ruins": ("wastelandRuins", "public/assets/wasteland-ruins/wasteland-ruins-chipset.png", "폐허·황무지", "harness/object-gen-v2/palettes/wasteland-ruins.json", "wl-"),
    "hunter_gate": ("hunterGate", "public/assets/hunter-gate/hunter-gate-chipset.png", "헌터 게이트", "harness/object-gen-v2/palettes/hunter-gate.json", "hg-"),
    "prehistoric": ("prehistoric", "public/assets/prehistoric/prehistoric-chipset.png", "선사 시대", "harness/object-gen-v2/palettes/prehistoric.json", "ph-"),
    "snow_north": ("snowNorth", "public/assets/snow-north/snow-north-chipset.png", "북방 설원", "harness/object-gen-v2/palettes/snow-north.json", "sn-"),
    "sky_island": ("skyIsland", "public/assets/sky-island/sky-island-chipset.png", "하늘섬", "harness/object-gen-v2/palettes/sky-island.json", "si-"),
    "gothic_manor": ("gothicManor", "public/assets/gothic-manor/gothic-manor-chipset.png", "고딕 저택", "harness/object-gen-v2/palettes/gothic-manor.json", "gm-"),
    "modern_campus": ("modernCampus", "public/assets/modern-campus/modern-campus-chipset.png", "현대 캠퍼스", "harness/object-gen-v2/palettes/fable-city.json", "mc-"),
    "desert_east": ("desertEast", "public/assets/desert-east/desert-east-chipset.png", "사막·동양", "harness/object-gen-v2/palettes/fable-city.json", "de-"),
    "pirate_isles": ("pirateIsles", "public/assets/pirate-isles/pirate-isles-chipset.png", "해적 군도", "harness/object-gen-v2/palettes/pirate-isles.json", "pi-"),
    "wild_frontier": ("wildFrontier", "public/assets/wild-frontier/wild-frontier-chipset.png", "야생의 대지", "harness/object-gen-v2/palettes/fable-city.json", "wf-"),
    "steampunk_city": ("steampunkCity", "public/assets/steampunk-city/steampunk-city-chipset.png", "스팀펑크", "harness/object-gen-v2/palettes/fable-city.json", "sp-"),
}


def sanitize_tags(tags: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for t in tags:
        t = t.strip()
        if not t or t in PROTECTED_EXACT_TAGS or t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def discover_categories(world_id: str, filter_codes: list[str] | None = None) -> list[dict]:
    wdir = WORLD_OBJ_ROOT / world_id
    if not wdir.exists():
        return []
    cats = []
    for cat_dir in sorted(wdir.iterdir()):
        if not cat_dir.is_dir():
            continue
        cat_json = cat_dir / "catalog.json"
        if not cat_json.exists():
            continue
        meta = json.loads(cat_json.read_text(encoding="utf-8"))
        code = meta["code"].lower()
        if filter_codes and code not in {c.lower() for c in filter_codes}:
            continue
        items = []
        for bname, bmeta in sorted(meta["batches"].items()):
            for it in bmeta["items"]:
                png = cat_dir / bname / "pieces" / f"{it['id']}.png"
                items.append({**it, "batch": bname, "batchTitle": bmeta["title"], "png": png})
        anim_mf_path = cat_dir / "animations" / "manifest.json"
        anim_entries = {}
        if anim_mf_path.is_file():
            anim_entries = json.loads(anim_mf_path.read_text(encoding="utf-8")).get("entries") or {}
        cats.append({
            "dir": cat_dir,
            "slug": meta["slug"],
            "code": code,
            "nameKo": meta["nameKo"],
            "palette": ROOT / meta.get("palette", WORLDS[world_id][3]),
            "items": items,
            "animations": anim_entries,
        })
    return cats


def is_decal(it: dict) -> bool:
    return bool(it.get("decal")) or it.get("formClass") == "C"


def is_wall_hang(it: dict) -> bool:
    return bool(it.get("hang"))


def role_for(it: dict) -> str:
    iid = it["id"]
    if any(tok in iid for tok in ("-tree-", "-grove-", "-elder-", "-arch-")):
        return "tree"
    return "prop"


def solid_cells_for(it: dict) -> list[list[int]]:
    w, h = int(it["w"]), int(it["h"])
    if is_decal(it) or is_wall_hang(it):
        return []
    iid = it["id"]
    # Walkable living canopy / bone / crystal arches: left & right pillars solid on bottom 2 rows, center open
    if "-arch-" in iid and w >= 4 and h >= 4:
        return [[x, y] for y in range(h - 2, h) for x in (0, 1, w - 2, w - 1) if 0 <= x < w]
    # Single trees & multi-tree groves: upper canopy overhang passable, lower trunk/root zone solid
    if any(tok in iid for tok in ("-tree-", "-grove-", "-elder-")) and h >= 3:
        solid_rows = 2 if h >= 5 else 1
        x0 = 1 if w >= 4 else 0
        x1 = (w - 1) if w >= 4 else w
        return [[x, y] for y in range(h - solid_rows, h) for x in range(x0, x1)]
    if h == 1:
        return [[x, 0] for x in range(w)]
    return [[x, y] for y in range(1, h) for x in range(w)]


def cmd_pack(world_id: str, filter_codes: list[str]) -> None:
    cats = discover_categories(world_id, filter_codes or None)
    assert cats, f"No categories found for {world_id}"
    wdir = WORLD_OBJ_ROOT / world_id
    _, _, theme_ko, _, _ = WORLDS[world_id]
    reports = []
    stage_root = Path(tempfile.mkdtemp(prefix=f"world_obj_pack_{world_id}_"))
    try:
        for cat in cats:
            slug = cat["slug"]
            pack_id = f"world-obj-{world_id.replace('_', '-')}-{cat['code']}"
            pal_path = cat["palette"]
            v5_pal = ROOT / "harness" / "object-gen-v2" / "chipsets" / world_id / "palette.json"
            stage_cat = stage_root / slug
            pieces_stage = stage_cat / "pieces"
            pieces_stage.mkdir(parents=True, exist_ok=True)
            pack_pal_path = pal_path
            if v5_pal.exists() and v5_pal.resolve() != pal_path.resolve():
                merged_ramps: dict[str, list[str]] = {}
                for p_idx, p_src in enumerate((pal_path, v5_pal)):
                    pd = json.loads(p_src.read_text(encoding="utf-8"))
                    if isinstance(pd.get("ramps"), dict):
                        for rk, rv in pd["ramps"].items():
                            merged_ramps[f"p{p_idx}_{rk}"] = rv
                    elif isinstance(pd.get("colors"), list):
                        merged_ramps[f"p{p_idx}_colors"] = pd["colors"]
                pack_pal_path = stage_cat / "merged_palette.json"
                pack_pal_path.write_text(json.dumps({"ramps": merged_ramps}, indent=2) + "\n", encoding="utf-8")

            spec_items = []
            cat_tags = [t for t in re.split(r"[·/\s]+", cat["nameKo"]) if t]
            for it in cat["items"]:
                src_png: Path = it["png"]
                assert src_png.exists(), f"Missing sprite: {src_png}"
                im = Image.open(src_png).convert("RGBA")
                exp = (int(it["w"]) * T, int(it["h"]) * T)
                assert im.size == exp, f"{it['id']}: size {im.size} != {exp}"
                arr = np.asarray(im)
                pure_black = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
                assert pure_black == 0, f"{it['id']}: {pure_black} pure-black pixels"
                shutil.copy2(src_png, pieces_stage / f"{it['id']}.png")

                item_spec = {
                    "id": it["id"],
                    "name": it["nameKo"],
                    "w": int(it["w"]),
                    "h": int(it["h"]),
                    "type": "prop",
                    "description": f"{it['nameKo']} ({theme_ko} · {cat['nameKo']}) — {it['brief']}",
                    "rule": "바닥 데칼로 밟고 지나간다." if is_decal(it) else ("벽면 위층에 건다." if is_wall_hang(it) else "키트 단위로 위층에 배치. 낱칸 분할 금지."),
                    "tags": sanitize_tags([world_id, theme_ko, slug, *cat_tags, it["nameKo"]]),
                    "block": solid_cells_for(it),
                }
                if is_decal(it):
                    item_spec["place"] = "decal"
                spec_items.append(item_spec)

            spec = {
                "packId": pack_id,
                "title": f"{theme_ko} {cat['code'].upper()} — {cat['nameKo']} ({len(spec_items)}종)",
                "summary": f"Carbon Medium 1-pass 3/4 {theme_ko} RPG objects ({cat['nameKo']}, {len(spec_items)} sprites)",
                "description": f"{theme_ko} {cat['code'].upper()} ({cat['nameKo']}), {len(spec_items)} blank-slate 1-pass sprites via object-gen-v2 (gemini-4-carbon medium).",
                "tags": sanitize_tags([world_id, theme_ko, cat["code"], "3/4", "object-gen-v2", *cat_tags])[:12],
                "model": "gemini-4-carbon (thought_level: medium)",
                "license": "CC0",
                "palette": str(pal_path.resolve()),
                "piecesDir": "pieces",
                "items": spec_items,
            }
            canonical = dict(spec)
            canonical["palette"] = str(pal_path.relative_to(ROOT))
            canonical["piecesDir"] = "bXX/pieces (batched)"
            (cat["dir"] / "spec.json").write_text(json.dumps(canonical, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            st_spec = stage_cat / "spec.json"
            st_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            dist_dir = cat["dir"] / "dist-pack"
            if dist_dir.exists():
                shutil.rmtree(dist_dir)
            build_store_pack(st_spec, dist_dir, tiles_per_row=24, palette_override=pack_pal_path)

            mf = json.loads((dist_dir / "manifest.json").read_text(encoding="utf-8"))
            ts_id = next(iter(mf["content"]["tilesets"]))
            asset_id = next(iter(mf["content"]["assets"]))
            ts_meta = mf["content"]["tilesets"][ts_id]
            asset_meta = mf["content"]["assets"][asset_id]["meta"]
            reports.append({
                "category": slug,
                "packId": pack_id,
                "nameKo": cat["nameKo"],
                "sprites": len(ts_meta["structureKits"]),
                "tiles": ts_meta["count"],
                "sheetSize": [asset_meta["width"], asset_meta["height"]],
                "distDir": str(dist_dir.relative_to(ROOT)),
            })
            print(f"[PACK OK] {pack_id}: {len(ts_meta['structureKits'])} kits, {ts_meta['count']} tiles, {asset_meta['width']}x{asset_meta['height']}px")
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    packs_rep = wdir / "packs_report.json"
    existing: dict[str, dict] = {}
    if packs_rep.exists():
        for p in json.loads(packs_rep.read_text(encoding="utf-8")).get("packs", []):
            existing[p["packId"]] = p
    for r in reports:
        existing[r["packId"]] = r
    merged = sorted(existing.values(), key=lambda x: x["category"])
    packs_rep.write_text(json.dumps({
        "schema": "oprn-store-pack/1",
        "world": world_id,
        "totalPacks": len(merged),
        "totalSprites": sum(r["sprites"] for r in merged),
        "totalTiles": sum(r["tiles"] for r in merged),
        "packs": merged,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_manifest(world_id: str, filter_codes: list[str], batch_id: str) -> None:
    cats = discover_categories(world_id, filter_codes or None)
    assert cats, f"No categories found for {world_id}"
    items = []
    for cat in cats:
        anim_entries = cat.get("animations") or {}
        for it in cat["items"]:
            items.append({
                "png": str(it["png"].relative_to(ROOT)),
                "kind": "other",
                "chipset": world_id,
                "label": f"{world_id}/world_objects/{cat['slug']}/{it['id']}",
            })
        for iid, aent in sorted(anim_entries.items()):
            for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
                fp = cat["dir"] / rel_f
                if fp.is_file():
                    items.append({
                        "png": str(fp.relative_to(ROOT)),
                        "kind": "other",
                        "chipset": world_id,
                        "label": f"{world_id}/world_objects/{cat['slug']}/{iid}#f{fi}",
                    })
    mpath = WORLD_OBJ_ROOT / world_id / "waiver-manifest.json"
    mpath.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {batch_id} ({len(items)} Carbon Medium 1-pass {world_id} sprites & animation frames).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote waiver manifest ({len(items)} items) -> {mpath}")


def _load_waiver_index() -> dict[str, dict]:
    index: dict[str, dict] = {}
    folder = OG.GATE_DATA / "waivers"
    if not folder.exists():
        return index
    for p in sorted(folder.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        for entry in d.get("items", []):
            h = entry.get("imageHash")
            if h:
                index[h] = entry
    return index


def _check_gate(cats: list[dict]) -> tuple[int, list[tuple[str, str]]]:
    pairs = []
    for cat in cats:
        anim_entries = cat.get("animations") or {}
        for it in cat["items"]:
            pairs.append((Image.open(it["png"]).convert("RGBA"), "other", f"{cat['slug']}/{it['id']}"))
        for iid, aent in sorted(anim_entries.items()):
            for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
                fp = cat["dir"] / rel_f
                if fp.is_file():
                    pairs.append((Image.open(fp).convert("RGBA"), "other", f"{cat['slug']}/{iid}#f{fi}"))
    try:
        got = OG.require_all(pairs, context="bundle")
        return len(got), []
    except Exception as exc:
        return 0, [("batch", str(exc))]


def cmd_gate(world_id: str, filter_codes: list[str]) -> None:
    cats = discover_categories(world_id, filter_codes or None)
    opened, blocked = _check_gate(cats)
    print(f"[GATE] world={world_id} open={opened} blocked={len(blocked)}")
    for lbl, why in blocked[:20]:
        print(f"  BLOCKED {lbl}: {why}")
    if blocked:
        raise SystemExit(1)


def cmd_bake(world_id: str, filter_codes: list[str], batch_id: str, dry: bool = False) -> None:
    cats = discover_categories(world_id, filter_codes or None)
    assert cats, f"No categories found for {world_id}"
    opened, blocked = _check_gate(cats)
    if blocked:
        raise SystemExit(f"3/4 관문 출구 막힘 {len(blocked)}건:\n" + "\n".join(f"  {a}: {b}" for a, b in blocked[:15]))

    stem, png_rel, theme_ko, _, owned_prefix = WORLDS[world_id]
    png_path = ROOT / png_rel
    ts_path = ROOT / "src" / "assets" / f"{stem}Tileset.json"
    sh_path = ROOT / "src" / "assets" / f"{stem}Sheet.json"
    wdir = WORLD_OBJ_ROOT / world_id
    baked_pins_path = wdir / "baked_pins.json"
    bake_report_path = wdir / "bake-report.json"

    sheet = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    own: dict[str, int] = json.loads(baked_pins_path.read_text(encoding="utf-8")) if baked_pins_path.exists() else {}
    count = max([count0] + [v + 1 for v in own.values()])

    waiver_note = f"3/4 관문 미통과 — 오너 면제({batch_id})."
    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []
    new_groups: list[dict] = []
    my_base_tids: set[int] = set()
    new_anim_strips: list[dict] = []
    base_filled_by_id: dict[str, set[tuple[int, int]]] = {}

    for cat in cats:
        slug = cat["slug"]
        code = cat["code"]
        cat_tags = [t for t in re.split(r"[·/\s]+", cat["nameKo"]) if t]
        cat_tids: list[int] = []
        anim_entries = cat.get("animations") or {}

        sorted_items = sorted(cat["items"], key=lambda x: (1 if x.get("variantOf") else 0, x["batch"], x["id"]))

        for it in sorted_items:
            kit_id = it["id"]
            w, h = int(it["w"]), int(it["h"])
            decal = is_decal(it)
            hang = is_wall_hang(it)
            solids = {tuple(rc) for rc in solid_cells_for(it)}
            role = role_for(it)
            im = Image.open(it["png"]).convert("RGBA")
            assert im.size == (w * T, h * T), f"{kit_id}: {im.size}"
            arr = np.asarray(im).copy()
            variant_of = it.get("variantOf")
            if variant_of and variant_of in base_filled_by_id:
                base_occ = base_filled_by_id[variant_of]
                mutated_mask = False
                for ry in range(h):
                    for rx in range(w):
                        if (rx, ry) not in base_occ and int(arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max()) > 0:
                            arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, :] = 0
                            mutated_mask = True
                if mutated_mask and not dry:
                    Image.fromarray(arr, "RGBA").save(it["png"])

            krows = []
            filled_here: set[tuple[int, int]] = set()
            cell_tid_map: dict[tuple[int, int], int] = {}
            base_tags = sanitize_tags([world_id, theme_ko, slug, *cat_tags, *(["decal"] if decal else [])])
            for ry in range(h):
                ups = []
                for rx in range(w):
                    cell_arr = arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]
                    if int(cell_arr[:, :, 3].max()) == 0:
                        ups.append(-1)
                        continue
                    filled_here.add((rx, ry))
                    solid = (rx, ry) in solids
                    pkey = f"{kit_id}:{rx},{ry}"
                    if pkey in own:
                        tid = own[pkey]
                    else:
                        tid = count
                        count += 1
                        own[pkey] = tid
                    count = max(count, tid + 1)
                    cell_tid_map[(rx, ry)] = tid
                    my_base_tids.add(tid)
                    cat_tids.append(tid)
                    mine[tid] = (
                        Image.fromarray(cell_arr, "RGBA"),
                        SOLID if solid else PASS,
                        "lower" if decal else "upper",
                        {
                            "label": f"{it['nameKo']} ({rx},{ry})",
                            "description": f"{it['brief']} ({waiver_note})",
                            "role": role,
                            "passage": "solid" if solid else "passable",
                            "defaultLayer": "upper",
                            "tags": base_tags,
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    ups.append(tid)
                krows.append({"tiles": [-1] * w, "upperTiles": ups})

            if not variant_of:
                base_filled_by_id[kit_id] = filled_here
            elif variant_of in base_filled_by_id:
                assert filled_here.issubset(base_filled_by_id[variant_of]), f"{kit_id}: violates fitsWhereBaseFits vs {variant_of}"

            aent = anim_entries.get(kit_id)
            if aent and len(aent.get("tailFrames") or []) == 3:
                tail_arrs = [np.asarray(Image.open(cat["dir"] / rf).convert("RGBA")) for rf in aent["tailFrames"]]
                cell_fps_lookup = aent.get("cellFps") or {}
                default_fps = float(aent.get("fps") or 3.0)
                for rx, ry in aent.get("changingCells") or []:
                    base_tid = cell_tid_map.get((int(rx), int(ry)))
                    if base_tid is None:
                        continue
                    tkey = f"{kit_id}:{rx},{ry}:tail3"
                    if tkey in own:
                        tail_tid = own[tkey]
                    else:
                        tail_tid = count
                        own[tkey] = tail_tid
                        count += 3
                    count = max(count, tail_tid + 3)
                    solid = (int(rx), int(ry)) in solids
                    for fi_idx, t_arr in enumerate(tail_arrs):
                        ftid = tail_tid + fi_idx
                        f_cell = t_arr[int(ry) * T : (int(ry) + 1) * T, int(rx) * T : (int(rx) + 1) * T]
                        mine[ftid] = (
                            Image.fromarray(f_cell, "RGBA"),
                            SOLID if solid else PASS,
                            "lower" if decal else "upper",
                            {
                                "label": f"{it['nameKo']} ({rx},{ry}) #f{fi_idx + 1}",
                                "description": f"{it['nameKo']} 애니메이션 프레임 {fi_idx + 1} ({waiver_note})",
                                "role": role,
                                "passage": "solid" if solid else "passable",
                                "defaultLayer": "upper",
                                "tags": [*base_tags, "anim-tail"],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                                "layerBacking": "none",
                            },
                        )
                        cat_tids.append(ftid)
                    cfps = float(cell_fps_lookup.get(f"{rx},{ry}", default_fps))
                    new_anim_strips.append({
                        "baseTile": base_tid,
                        "tailTile": tail_tid,
                        "frames": 4,
                        "fps": cfps,
                    })

            kit_ai: dict = {
                "description": f"{it['nameKo']} — {it['brief']} {waiver_note}",
                "placementRules": "바닥 위층에 밟는 데칼로 배치한다." if decal else ("벽면 위층에 걸어 배치한다." if hang else "바닥 위층에 키트째 배치한다(상단 수관 통과, 하단 뿌리/몸통 막힘)."),
                "tags": sanitize_tags([world_id, theme_ko, "object-gen-v2", slug, *cat_tags, it["nameKo"], *(["decal"] if decal else []), *(["animated"] if aent else [])]),
                "role": role,
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": [theme_ko],
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": 0 if (decal or hang) else h - 1},
            }
            if variant_of:
                kit_ai["variantOf"] = str(variant_of)
                kit_ai["variantScope"] = str(it.get("variantScope") or "site")

            new_kits.append({
                "id": kit_id,
                "kind": "section",
                "name": it["nameKo"],
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": kit_ai,
            })

        new_groups.append({
            "id": f"{owned_prefix}obj-{code}",
            "name": f"{theme_ko} {code.upper()} — {cat['nameKo']} ({len(cat['items'])}종)",
            "role": "prop",
            "defaultLayer": "upper",
            "tileIds": sorted(cat_tids),
            "description": f"{theme_ko} {cat['nameKo']} ({len(cat['items'])}종) Carbon Medium 1-Pass. {waiver_note}",
            "placementRules": "키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.",
            "source": "bundled-default",
            "confidence": "high",
            "layerHome": "upper",
        })

    existing_kits = ts.get("structureKits", [])
    retired_json_path = ROOT / "src" / "assets" / "retiredObjects.json"
    retired_for_world: dict = {}
    if retired_json_path.is_file():
        retired_for_world = (json.loads(retired_json_path.read_text(encoding="utf-8")).get("objects") or {}).get(world_id) or {}
    prev_sup_by_id = {
        str(ek.get("id")): (ek.get("ai") or {}).get("supersededBy")
        for ek in existing_kits
        if (ek.get("ai") or {}).get("supersededBy")
    }
    for nk in new_kits:
        nk_id = nk["id"]
        sup = prev_sup_by_id.get(nk_id) or (retired_for_world.get(nk_id) or {}).get("replacedBy")
        if sup and not nk["ai"].get("supersededBy"):
            nk["ai"]["supersededBy"] = str(sup)
    by_new = {k["id"]: k for k in new_kits}
    updated_kits = [by_new[k["id"]] if k.get("id") in by_new else k for k in existing_kits]
    existing_ids = {k.get("id") for k in existing_kits}
    for k in new_kits:
        if k["id"] not in existing_ids:
            updated_kits.append(k)

    rows_n = math.ceil(count / cols)
    new_h = max(sheet.height, rows_n * T)
    assert new_h <= 16384, f"{world_id} sheet height {new_h} exceeds 16384px WebGL2 ceiling!"
    out_sheet = Image.new("RGBA", (cols * T, new_h), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    # Strict append-only check
    a0 = np.asarray(sheet)
    a1 = np.asarray(out_sheet)[: sheet.height]
    prior_slots = min(count0, (sheet.height // T) * cols)
    changed = [
        t for t in range(prior_slots)
        if t not in mine and not np.array_equal(
            a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
        )
    ]
    assert not changed, f"Prior {world_id} tiles mutated: {changed[:10]}"

    while len(ts["passability"]) < count:
        ts["passability"].append(dict(PASS))
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append(None)

    for tid, (_im, p_obj, prio, m_obj) in mine.items():
        ts["passability"][tid] = p_obj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = m_obj

    kept_strips = [s for s in (ts.get("animationStrips") or []) if int(s.get("baseTile", -1)) not in my_base_tids]
    for s in new_anim_strips:
        assert int(s["tailTile"]) + int(s["frames"]) - 2 < count, f"Out-of-bounds strip: {s} vs {count}"
    if kept_strips or new_anim_strips:
        ts["animationStrips"] = kept_strips + new_anim_strips

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count
    ts["structureKits"] = updated_kits
    new_gids = {g["id"] for g in new_groups} | {f"{world_id}:obj-{c['code']}" for c in cats}
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") not in new_gids] + new_groups

    report = {
        "world": world_id,
        "dry": dry,
        "categories": [c["slug"] for c in cats],
        "gate": {
            "bundle_open": opened,
            "owner_waiver": {
                "batch": batch_id,
                "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
                "count": opened,
            },
        },
        "kits_before": len(existing_kits),
        "kits_after": len(updated_kits),
        "kits_added": len(new_kits),
        "variants_added": sum(1 for k in new_kits if k["ai"].get("variantOf")),
        "animation_strips_added": len(new_anim_strips),
        "tileGroups_added": len(new_groups),
        "tiles_before": count0,
        "tiles_after": count,
        "cells_baked": len(mine),
        "sheet_size_before": list(sheet.size),
        "sheet_size_after": list(out_sheet.size),
        "prior_tiles_changed": 0,
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False, indent=2))
        return

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    sh_path.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    baked_pins_path.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    bake_report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"BAKED {world_id} OK:", json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: bake_world_objects.py <pack|manifest|gate|bake> <world_id> [codes...] [--batch ID] [--dry]")
    cmd = sys.argv[1]
    world_id = sys.argv[2]
    assert world_id in WORLDS, f"Unknown world_id: {world_id}"
    raw = sys.argv[3:]
    codes: list[str] = []
    batch_id = f"owner-world-obj-{world_id.replace('_', '-')}-2026-12-11"
    dry = False
    i = 0
    while i < len(raw):
        if raw[i] == "--dry":
            dry = True
        elif raw[i] == "--batch" and i + 1 < len(raw):
            batch_id = raw[i + 1]
            i += 1
        elif not raw[i].startswith("--"):
            codes.append(raw[i])
        i += 1
    if cmd == "pack":
        cmd_pack(world_id, codes)
    elif cmd == "manifest":
        cmd_manifest(world_id, codes, batch_id)
    elif cmd == "gate":
        cmd_gate(world_id, codes)
    elif cmd == "bake":
        cmd_bake(world_id, codes, batch_id, dry=dry)
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
