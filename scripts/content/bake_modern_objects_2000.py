#!/usr/bin/env python3
"""Modern Objects 2000 (20 categories x 100 = 2,000 Carbon Medium sprites):
  1) `pack`     — Compile 20 category `oprn-store-pack/1` folders (`tiledata/modern-objects-2000/<cat>/dist-pack/`).
  2) `manifest` — Write `object-gate owner-waive` manifest (`tiledata/modern-objects-2000/waiver-manifest.json`).
  3) `gate`     — Verify all 2,000 sprites pass `object_gate.refusal(..., context="bundle")`.
  4) `bake`     — Strict append-only bake into `modern_city` (`public/assets/modern-city/modern-city-chipset.png`,
                  `src/assets/modernCityTileset.json`, `src/assets/modernCitySheet.json`, `tiledata/modern-city/pins.json`).

Usage:
  python3 scripts/content/bake_modern_objects_2000.py pack
  python3 scripts/content/bake_modern_objects_2000.py manifest
  npm run harness -- object-gate owner-waive \
    --manifest tiledata/modern-objects-2000/waiver-manifest.json \
    --batch owner-mo2k-2026-12-07 \
    --owner "백지가 훨낫다. 이런식으로 현대 오브젝트 잘 나눠 carbon 으로 2000개쯤 그려. / 1,2,3 진행하면 될듯." \
    --decided-at 2026-12-07 \
    --recorded-by "Antigravity (owner explicit instruction 2026-12-07)" \
    --contexts bundle,shared
  python3 scripts/content/bake_modern_objects_2000.py gate
  python3 scripts/content/bake_modern_objects_2000.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import os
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
MO2K_DIR = ROOT / "tiledata" / "modern-objects-2000"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
MANIFEST_PATH = MO2K_DIR / "waiver-manifest.json"
BAKED_PINS_PATH = MO2K_DIR / "baked_pins.json"
PACKS_REPORT_PATH = MO2K_DIR / "packs_report.json"
BAKE_REPORT_PATH = MO2K_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-mo2k-2026-12-07"
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

# Disambiguate 2 Korean kit names that already exist in legacy modern_city
NAME_OVERRIDES: dict[str, str] = {
    "mo2k-c04-privacy-curtain-sp": "스파 탈의실 커튼 부스",
    "mo2k-c06-burger-order-cnt": "버거·패스트푸드 주문 카운터",
}

# Flat ground-decal items walkable on lower layer
DECAL_IDS: set[str] = {
    "mo2k-c20-sakura-petals-b",
    "mo2k-c20-chalk-hopscotch",
}

# Category metadata tags for search/AI classification
CAT_TAGS: dict[str, list[str]] = {
    "c01_living_dining": ["실내", "거실", "다이닝", "가구"],
    "c02_kitchen_utility": ["실내", "주방", "가전", "다용도실"],
    "c03_bedroom_study": ["실내", "침실", "서재", "원룸"],
    "c04_bath_spa": ["실내", "욕실", "스파", "사우나"],
    "c05_cafe_bakery": ["상업", "카페", "베이커리", "디저트"],
    "c06_dining_bar": ["상업", "식당", "주점", "포차"],
    "c07_retail_mart": ["상업", "편의점", "마트", "쇼핑"],
    "c08_office_cowork": ["업무", "오피스", "회의실", "스타트업"],
    "c09_school_lab": ["교육", "학교", "도서관", "연구실"],
    "c10_hospital_clinic": ["의료", "병원", "약국", "클리닉"],
    "c11_civic_police": ["공공", "경찰", "소방", "은행"],
    "c12_transit_airport": ["교통", "지하철", "기차역", "공항"],
    "c13_street_infra": ["야외", "거리", "도로", "인프라"],
    "c14_park_camping": ["야외", "공원", "놀이터", "캠핑"],
    "c15_gym_entertain": ["여가", "피트니스", "스포츠", "오락실"],
    "c16_hotel_gallery": ["문화", "호텔", "웨딩", "미술관"],
    "c17_salon_studio": ["스튜디오", "미용실", "방송", "공방"],
    "c18_industrial_port": ["산업", "공장", "창고", "항만"],
    "c19_vehicles_garage": ["차량", "모빌리티", "정비소", "주유소"],
    "c20_urban_nature_life": ["야외", "가로수", "축제", "생활"],
}


def load_all_categories() -> list[dict]:
    cats = []
    for cat_dir in sorted(MO2K_DIR.iterdir()):
        if not cat_dir.is_dir() or not cat_dir.name.startswith("c"):
            continue
        cat_json = cat_dir / "catalog.json"
        if not cat_json.exists():
            continue
        data = json.loads(cat_json.read_text(encoding="utf-8"))
        slug = cat_dir.name
        code = slug.split("_")[0]
        items = []
        for batch_id in sorted(data.get("batches", {}).keys()):
            batch_obj = data["batches"][batch_id]
            for it in batch_obj.get("items", []):
                sid = it["id"]
                png = cat_dir / batch_id / "pieces" / f"{sid}.png"
                if not png.exists():
                    raise SystemExit(f"Missing sprite PNG: {png}")
                name_ko = NAME_OVERRIDES.get(sid, it["nameKo"])
                items.append({
                    "id": sid,
                    "nameKo": name_ko,
                    "w": int(it["w"]),
                    "h": int(it["h"]),
                    "formClass": it.get("formClass", "A"),
                    "urbanClass": it.get("urbanClass"),
                    "brief": it.get("brief", ""),
                    "batch": batch_id,
                    "batchTitle": batch_obj.get("title", ""),
                    "png": png,
                    "category": slug,
                    "categoryKo": data.get("nameKo", slug),
                })
        cats.append({
            "slug": slug,
            "code": code,
            "nameKo": data.get("nameKo", slug),
            "dir": cat_dir,
            "items": items,
        })
    assert len(cats) == 20, f"Expected 20 categories, got {len(cats)}"
    assert sum(len(c["items"]) for c in cats) == 2000, "Expected 2,000 items"
    return cats


def solid_cells_for(it: dict) -> list[list[int]]:
    w, h = it["w"], it["h"]
    if it["id"] in DECAL_IDS:
        return []
    uc = it.get("urbanClass")
    if uc in ("car-side", "truck-side", "bus-side"):
        return [[x, y] for y in range(h) for x in range(w)]
    if uc in ("car-nose", "truck-nose", "bus-nose"):
        return [[x, y] for y in range(max(0, h - 2), h) for x in range(w)]
    if uc in ("tree-boulevard", "tree-sidewalk"):
        return [[w // 2, h - 1]]
    return [[x, h - 1] for x in range(w)]


def cmd_pack() -> None:
    cats = load_all_categories()
    reports = []
    stage_root = Path(tempfile.mkdtemp(prefix="mo2k-pack-stage-"))
    try:
        for cat in cats:
            slug = cat["slug"]
            pack_id = f"mo2k-{slug.replace('_', '-')}"
            cat_tags = CAT_TAGS.get(slug, [])
            spec_items = []
            stage_cat = stage_root / slug
            stage_pieces = stage_cat / "pieces"
            stage_pieces.mkdir(parents=True, exist_ok=True)

            for it in cat["items"]:
                dst = stage_pieces / f"{it['id']}.png"
                os.symlink(it["png"].resolve(), dst)
                item_spec = {
                    "id": it["id"],
                    "name": it["nameKo"],
                    "w": it["w"],
                    "h": it["h"],
                    "type": "prop",
                    "description": f"{it['nameKo']} ({cat['nameKo']} · {it['batch']}) — {it['brief']}",
                    "rule": "바닥 위층에 키트 단위로 배치. 낱칸 분할 금지.",
                    "tags": ["modern-city", "mo2k", slug, *cat_tags, it["nameKo"]],
                    "block": solid_cells_for(it),
                }
                if it["id"] in DECAL_IDS:
                    item_spec["place"] = "decal"
                if it.get("urbanClass"):
                    item_spec["urbanClass"] = it["urbanClass"]
                spec_items.append(item_spec)

            spec = {
                "packId": pack_id,
                "title": f"현대 오브젝트 2000 {cat['code'].upper()} — {cat['nameKo']} (100종)",
                "summary": f"Carbon Medium 1-pass 3/4 modern RPG objects ({cat['nameKo']}, 100 sprites, fable-city palette locked)",
                "description": f"Modern Objects 2000 category {cat['code'].upper()} ({cat['nameKo']}), 100 blank-slate 1-pass sprites generated with gemini-4-carbon (medium) and 100% locked to fable-city.json.",
                "tags": ["modern-city", "mo2k", cat["code"], "3/4", "object-gen-v2", *cat_tags][:12],
                "model": "gemini-4-carbon (thought_level: medium)",
                "license": "CC0",
                "palette": str(PALETTE_PATH.resolve()),
                "piecesDir": "pieces",
                "items": spec_items,
            }

            # Save canonical spec.json in category folder (relative palette path)
            canonical_spec = dict(spec)
            canonical_spec["palette"] = "../../../harness/object-gen-v2/palettes/fable-city.json"
            canonical_spec["piecesDir"] = "cXX_bYY/pieces (batched)"
            (cat["dir"] / "spec.json").write_text(json.dumps(canonical_spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            # Run official objectgen_v2.pack.build_store_pack from staged dir
            stage_spec_path = stage_cat / "spec.json"
            stage_spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            dist_dir = cat["dir"] / "dist-pack"
            if dist_dir.exists():
                shutil.rmtree(dist_dir)
            build_store_pack(stage_spec_path, dist_dir, tiles_per_row=24, palette_override=PALETTE_PATH)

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
                "sheetSha256": mf["content"]["assets"][asset_id]["blob"],
                "previewSha256": mf["previews"][0],
                "distDir": str(dist_dir.relative_to(ROOT)),
            })
            print(f"[PACK OK] {pack_id}: {len(ts_meta['structureKits'])} kits, {ts_meta['count']} tiles, {asset_meta['width']}x{asset_meta['height']}px")
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    summary = {
        "schema": "oprn-store-pack/1",
        "totalPacks": len(reports),
        "totalSprites": sum(r["sprites"] for r in reports),
        "totalTiles": sum(r["tiles"] for r in reports),
        "packs": reports,
    }
    PACKS_REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ALL {len(reports)} PACKS COMPILED -> {PACKS_REPORT_PATH} (totalSprites={summary['totalSprites']}, totalTiles={summary['totalTiles']})")


def cmd_manifest() -> None:
    cats = load_all_categories()
    items = []
    for cat in cats:
        for it in cat["items"]:
            items.append({
                "png": str(it["png"].relative_to(ROOT)),
                "kind": "other",
                "chipset": "modern_city",
                "label": f"modern_city/mo2k/{cat['slug']}/{it['id']}",
            })
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (Modern Objects 2000: 20 categories x 100 Carbon Medium 1-pass sprites).",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote waiver manifest ({len(items)} items) -> {MANIFEST_PATH}")


def _load_waiver_index() -> dict[str, dict]:
    index: dict[str, dict] = {}
    folder = OG.GATE_DATA / "waivers"
    if not folder.exists():
        return index
    for path in sorted(folder.glob("*.json")):
        batch = json.loads(path.read_text(encoding="utf-8"))
        if batch.get("schema") != "oprn-object-gate-owner-waiver/1" or not isinstance(batch.get("items"), list):
            continue
        header = {k: batch.get(k) for k in ("schema", "id", "owner", "decidedAt", "recordedBy", "contexts", "extensions")}
        for item in batch["items"]:
            sha = item.get("pixelSha256")
            if sha and sha not in index:
                index[sha] = {"batch": header, "item": item}
    return index


def check_gate(cats: list[dict]) -> tuple[int, list[tuple[str, str]], dict[str, Image.Image]]:
    waiver_idx = _load_waiver_index()
    cal_final = OG.calibrated_final_profiles()
    opened = 0
    blocked: list[tuple[str, str]] = []
    images: dict[str, Image.Image] = {}
    flat_items = [(cat, it) for cat in cats for it in cat["items"]]

    # End-to-end spot check via uncached OG.refusal on first and last sprite
    for _cat, spot in (flat_items[0], flat_items[-1]):
        spot_im = Image.open(spot["png"]).convert("RGBA")
        spot_im.load()
        why_spot = OG.refusal(spot_im, kind="other", context="bundle")
        if why_spot is not None:
            blocked.append((spot["id"], why_spot))

    for _cat, it in flat_items:
        im = Image.open(it["png"]).convert("RGBA")
        im.load()
        assert im.size == (it["w"] * T, it["h"] * T), f"Size mismatch {it['id']}: {im.size}"
        sha = OG.pixel_sha256(im)
        final = OG.read_final(sha)
        if final and final.get("profileHash") in cal_final and OG.final_applies(final, sha):
            why = OG.refusal(im, kind="other", context="bundle")
        else:
            waiver = waiver_idx.get(sha)
            if OG.owner_waiver_applies(waiver, sha, "other", "bundle"):
                held = OG.read_hold_decision(sha)
                if held and OG.human_decision(held, {"pixelSha256": sha, "kind": held.get("kind")}) == "reject":
                    why = f"사람이 검토 화면에서 거절했다({held.get('decidedBy')})"
                else:
                    why = None
            else:
                why = "오너 면제 묶음 미일치 또는 3/4 영수증 없음"
        if why is None:
            opened += 1
            images[it["id"]] = im
        else:
            blocked.append((it["id"], why))
    return opened, blocked, images


def cmd_gate() -> None:
    cats = load_all_categories()
    opened, blocked, _ = check_gate(cats)
    print(f"object-gate bundle check: open={opened}, blocked={len(blocked)}")
    if blocked:
        for sid, why in blocked[:10]:
            print(f"  BLOCKED {sid}: {why}")
        raise SystemExit(1)


def cmd_bake(dry: bool = False) -> None:
    cats = load_all_categories()
    opened, blocked, images = check_gate(cats)
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구 막힘 {len(blocked)}건:\n"
            + "\n".join(f"  {sid}: {why}" for sid, why in blocked[:10])
        )

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(BAKED_PINS_PATH.read_text(encoding="utf-8")) if BAKED_PINS_PATH.exists() else {"version": 1, "cells": {}}

    cols = int(ts["tilesPerRow"])
    assert cols == 48, f"Expected modern_city tilesPerRow=48, got {cols}"
    count0 = int(ts["count"])
    count = max(
        [count0]
        + [int(v) + 1 for v in pins.get("cells", {}).values()]
        + [int(v) + 1 for v in own.get("cells", {}).values()]
    )

    waiver_note = f"3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID})."
    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []
    new_groups: list[dict] = []

    def alloc_slot(pin_key: str, cell_im: Image.Image, pass_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = int(own["cells"][pin_key])
        elif pin_key in pins["cells"]:
            tid = int(pins["cells"][pin_key])
            own["cells"][pin_key] = tid
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
            pins["cells"][pin_key] = tid
        mine[tid] = (cell_im, pass_obj, prio, meta_obj)
        return tid

    for cat in cats:
        slug = cat["slug"]
        code = cat["code"]
        cat_tags = CAT_TAGS.get(slug, [])
        cat_tids: list[int] = []

        for it in cat["items"]:
            sid = it["id"]
            ko = it["nameKo"]
            w, h = it["w"], it["h"]
            im = images[sid]
            decal = sid in DECAL_IDS
            solid_set = {(c[0], c[1]) for c in solid_cells_for(it)}

            krows = []
            for ry in range(h):
                lows = []
                ups = []
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    if not np.asarray(cell)[:, :, 3].any():
                        lows.append(-1)
                        ups.append(-1)
                        continue
                    is_solid = (rx, ry) in solid_set
                    if decal:
                        prio, pass_obj, passage, home = "lower", PASS, "walkable", "lower"
                    elif is_solid:
                        prio, pass_obj, passage, home = "lower", SOLID, "blocked", "upper"
                    else:
                        prio, pass_obj, passage, home = "upper", PASS, "overhead", "upper"

                    tid = alloc_slot(
                        f"mo2k:{sid}:{rx},{ry}",
                        cell,
                        dict(pass_obj),
                        prio,
                        {
                            "label": f"{ko} ({rx + 1},{ry + 1})",
                            "description": f"{ko} ({cat['nameKo']}) — 키트 {sid}로 찍는다(낱칸 분할 금지). {waiver_note}",
                            "role": "prop",
                            "passage": passage,
                            "defaultLayer": home,
                            "tags": ["modern-city", "mo2k", code, *cat_tags, sid],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    cat_tids.append(tid)
                    if decal:
                        lows.append(tid)
                        ups.append(-1)
                    else:
                        lows.append(-1)
                        ups.append(tid)
                krows.append({"tiles": lows, "upperTiles": ups})

            tags = list(dict.fromkeys(["modern-city", "mo2k", "Carbon 그림", code, *cat_tags, ko]))
            if it.get("urbanClass"):
                tags.append(f"urban:{it['urbanClass']}")

            new_kits.append({
                "id": sid,
                "kind": "section",
                "name": ko,
                "width": w,
                "height": h,
                "tileSize": T,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{ko} ({cat['nameKo']}) — Carbon Medium(object-gen-v2) 1-Pass. {waiver_note}",
                    "placementRules": "바닥 위층에 키트 단위로 배치. 낱칸으로 칠하지 않는다." if not decal else "바닥 아래층에 데칼로 배치.",
                    "tags": tags,
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "lower" if decal else "upper",
                    "themes": ["현대 도시", cat["nameKo"]],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": w // 2, "dy": h - 1},
                },
            })

        new_groups.append({
            "id": f"mc:mo2k-{code}",
            "name": f"현대 오브젝트 2000 {code.upper()} — {cat['nameKo']} (100종)",
            "role": "prop",
            "defaultLayer": "upper",
            "tileIds": sorted(cat_tids),
            "description": f"Modern Objects 2000 {cat['nameKo']} 100종 Carbon Medium 1-Pass. {waiver_note}",
            "placementRules": "키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.",
            "source": "bundled-default",
            "confidence": "high",
            "layerHome": "upper",
        })

    # Verify zero ID/name collisions with existing modern_city kits
    by_new = {k["id"]: k for k in new_kits}
    existing_kits = ts.get("structureKits", [])
    existing_names = {k.get("name") for k in existing_kits if k.get("id") not in by_new}
    seen_new_names: set[str] = set()
    for k in new_kits:
        nm = k["name"]
        assert nm not in existing_names, f"Name collision with existing kit: {nm} ({k['id']})"
        assert nm not in seen_new_names, f"Duplicate MO2K kit name: {nm} ({k['id']})"
        seen_new_names.add(nm)

    updated_kits = [by_new[k["id"]] if k.get("id") in by_new else k for k in existing_kits]
    existing_ids = {k.get("id") for k in existing_kits}
    for k in new_kits:
        if k["id"] not in existing_ids:
            updated_kits.append(k)

    # Render append-only sheet PNG
    rows_n = math.ceil(count / cols)
    new_h = max(sheet.height, rows_n * T)
    assert new_h <= 16384, f"Sheet height {new_h} exceeds 16384px WebGL ceiling!"
    out_sheet = Image.new("RGBA", (cols * T, new_h), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    # Strict append-only pixel verification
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
    assert not changed, f"Prior existing tiles mutated: {changed[:10]}"

    # Extend tile metadata arrays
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

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count
    ts["structureKits"] = updated_kits

    new_gids = {g["id"] for g in new_groups}
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") not in new_gids] + new_groups

    report = {
        "dry": dry,
        "gate": {
            "bundle_open": opened,
            "owner_waiver": {
                "batch": WAIVER_BATCH_ID,
                "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
                "count": opened,
            },
        },
        "kits_before": len(existing_kits),
        "kits_after": len(updated_kits),
        "kits_added": len(new_kits),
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

    out_sheet.save(PNG_PATH, optimize=True)
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    BAKED_PINS_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    BAKE_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED MO2K 2000 OK:", json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pack"
    if cmd == "pack":
        cmd_pack()
    elif cmd == "manifest":
        cmd_manifest()
    elif cmd == "gate":
        cmd_gate()
    elif cmd == "bake":
        cmd_bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
