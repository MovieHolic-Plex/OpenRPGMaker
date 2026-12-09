#!/usr/bin/env python3
"""Japanese Rural/Urban Objects (J01..J03, extensible to J30):
  1) `pack [j01 ...]`     — Compile category `oprn-store-pack/1` folders (`tiledata/jp-objects/<cat>/dist-pack/`).
  2) `manifest [j01 ...]` — Write `object-gate owner-waive` manifest (`tiledata/jp-objects/waiver-manifest.json`).
  3) `gate [j01 ...]`     — Verify all sprites pass `object_gate` bundle exit.
  4) `bake [j01 ...] [--dry]` — Strict append-only bake into `jp_city` (`public/assets/jp-city/jp-city-chipset.png`,
                                `src/assets/jpCityTileset.json`, `src/assets/jpCitySheet.json`, `tiledata/jp-city/pins.json`).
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
JP_OBJ_DIR = ROOT / "tiledata" / "jp-objects"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
MANIFEST_PATH = JP_OBJ_DIR / "waiver-manifest.json"
BAKED_PINS_PATH = JP_OBJ_DIR / "baked_pins.json"
PACKS_REPORT_PATH = JP_OBJ_DIR / "packs_report.json"
BAKE_REPORT_PATH = JP_OBJ_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "jp-city" / "jp-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "jpCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "jpCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "jp-city" / "pins.json"

WAIVER_BATCH_ID = "owner-jp-objects-j19-j20-2026-12-09"
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

DECAL_IDS: set[str] = {
    "jp-j02-fumikiri-planks",
    "jp-j02-asphalt-puddle-lf",
    "jp-j02-roadside-weeds-fl",
    "jp-j03-gravel-rake-pat",
    "jp-j03-dropped-omikuji",
    "jp-j04-hanabi-mat-blue",
    "jp-j04-hanabi-mat-straw",
    "jp-j04-cable-ramp-fest",
    "jp-j04-sparkler-ash-spot",
    "jp-j04-festival-confetti",
    "jp-j05-tidepool-starfish",
    "jp-j05-submerged-rail",
    "jp-j06-onsen-stone-bridge",
    "jp-j07-stepping-stones-p",
    "jp-j07-stepping-slab-ent",
    "jp-j07-tatami-mat-spare",
    "jp-j07-rotted-tatami-hl",
    "jp-j07-drum-bridge-red",
    "jp-j08-rooftop-drain-pdl",
    "jp-j08-stair-13th-decal",
    "jp-j08-sakura-petals-fl",
    "jp-j09-pool-lane-divider",
    "jp-j09-pool-footbath-dip",
    "jp-j09-sandpit-longjump",
    "jp-j09-tug-of-war-rope",
    "jp-j10-gacha-floor-mat",
    "jp-j10-maid-check-carpet",
    "jp-j10-akiba-manhole-cvr",
    "jp-j11-scramble-zebra-dc",
    "jp-j11-wet-neon-puddle",
    "jp-j11-disco-floor-light",
    "jp-j11-bowling-gutter-dc",
    "jp-j11-subway-vent-grate",
    "jp-j11-rooftop-helipad-h",
    "jp-j12-brick-arcade-tile",
    "jp-j12-kissaten-check-flr",
    "jp-j12-hopscotch-chalk-d",
    "jp-j12-park-sandbox-toy",
    "jp-j13-grease-floor-mat",
    "jp-j13-kitchen-drain-gr",
    "jp-j14-konbini-entry-mt",
    "jp-j14-konbini-wheel-st",
    "jp-j14-konbini-wheel-dc",
    "jp-j14-parking-flap-dc",
    "jp-j14-road-manhole-jp",
    "jp-j15-plat-tactile-ln",
    "jp-j15-inaka-cracked-pl",
    "jp-j15-train-floor-st",
    "jp-j15-rail-track-str",
    "jp-j15-rail-track-crs",
    "jp-j15-guide-arrow-fl",
    "jp-j15-crosswalk-st-d",
    "jp-j16-oil-stain-floor",
    "jp-j16-road-stop-mark",
    "jp-j16-road-zebra-jp",
    "jp-j16-asphalt-tire-sk",
    "jp-j17-grave-petals-dc",
    "jp-j17-salt-circle-dc",
    "jp-j17-summon-chalk-dc",
    "jp-j17-wet-footprint-dc",
    "jp-j17-chalk-outline-dc",
    "jp-j17-fog-wisp-decal",
    "jp-j17-scattered-ofuda",
    "jp-j17-black-sludge-dc",
    "jp-j17-broken-glass-dc",
    "jp-j18-exit8-tactile-t",
    "jp-j18-exit8-puddle-r",
    "jp-j18-exit8-tile-crk",
    "jp-j18-hosp-tile-stn",
    "jp-j18-hosp-broken-t",
    "jp-j18-school-leaf-fl",
    "jp-j18-ruin-rubble-dc",
    "jp-j18-ruin-weeds-crk",
    "jp-j18-ruin-puddle-oil",
    "jp-j18-urbex-chalk-arw",
    "jp-j19-house-gutter-dc",
    "jp-j19-danchi-sand-dc",
    "jp-j19-roji-drain-dc",
    "jp-j19-apato-mat-dc",
    "jp-j19-room-rug-dc",
    "jp-j19-roof-puddle-dc",
    "jp-j19-roof-drain-dc",
    "jp-j19-yard-brick-dc",
    "jp-j19-park-chalk-dc",
    "jp-j20-sakura-petal-dc",
    "jp-j20-clover-turf-dc",
    "jp-j20-rain-puddle-dc",
    "jp-j20-bamboo-shd-dc",
    "jp-j20-pebble-str-dc",
    "jp-j20-autumn-leaf-dc",
    "jp-j20-acorn-pine-dc",
    "jp-j20-snow-track-dc",
    "jp-j20-frost-cobble-dc",
}

CAT_TAGS: dict[str, list[str]] = {
    "j01_inaka_farm": ["일본", "시골", "이나카", "농업", "논밭", "허수아비"],
    "j02_inaka_road_bus": ["일본", "시골", "도로", "건널목", "폐버스", "정류장"],
    "j03_shrine_temple_jizo": ["일본", "신사", "절", "도리이", "지장보살", "오컬트"],
    "j04_matsuri_yatai": ["일본", "마츠리", "축제", "야타이", "포장마차", "미코시", "불꽃놀이"],
    "j05_coast_kamakura_port": ["일본", "해안", "가마쿠라", "에노덴", "바다의집", "어항", "등대"],
    "j06_onsen_ryokan_sento": ["일본", "온천", "료칸", "노천탕", "센토", "목욕탕", "족욕"],
    "j07_tatami_kominka_garden": ["일본", "다다미", "고민가", "코타츠", "일본정원", "툇마루"],
    "j08_school_classroom_rooftop": ["일본", "학교", "교실", "신발장", "보건실", "옥상"],
    "j09_school_clubs_pool_fest": ["일본", "부활동", "수영장", "운동장", "문화제"],
    "j10_akihabara_otaku_maid": ["일본", "아키하바라", "오타쿠", "게임샵", "가챠", "메이드카페"],
    "j11_shibuya_shinjuku_night": ["일본", "시부야", "신주쿠", "라이브하우스", "교번", "유흥가"],
    "j12_showa_shotengai_kissaten": ["일본", "쇼와", "상점가", "다가시야", "킷사텐"],
    "j13_ramen_izakaya_sushi": ["일본", "라멘", "이자카야", "스시", "야키토리", "오코노미"],
    "j14_konbini_vending_infra": ["일본", "콘비니", "편의점", "자판기", "생활인프라"],
    "j15_train_station_interior": ["일본", "전철", "무인역", "승강장", "개찰구", "객차"],
    "j16_jp_vehicles_keitora_cub": ["일본", "차량", "경트럭", "파토카", "택시", "슈퍼커브"],
    "j17_jp_horror_grave_occult": ["일본", "공포", "괴담", "묘지", "오컬트", "저주"],
    "j18_exit8_abandoned_ruins": ["일본", "8번출구", "지하보도", "폐교", "폐병원", "폐허"],
    "j19_jp_danchi_alley_rooftop": ["일본", "주택가", "단지", "골목", "옥상"],
    "j20_jp_seasons_nature_vignette": ["일본", "사계절", "벚꽃", "대숲", "수국", "눈사람"],
}


def discover_categories(filter_codes: list[str] | None = None) -> list[dict]:
    cats = []
    for cat_dir in sorted(JP_OBJ_DIR.iterdir()):
        if not cat_dir.is_dir() or not cat_dir.name.startswith("j"):
            continue
        cat_json = cat_dir / "catalog.json"
        if not cat_json.exists():
            continue
        code = cat_dir.name.split("_")[0]
        if filter_codes and code not in filter_codes and cat_dir.name not in filter_codes:
            continue
        data = json.loads(cat_json.read_text(encoding="utf-8"))
        items = []
        for bid in sorted(data.get("batches", {}).keys()):
            bobj = data["batches"][bid]
            for it in bobj.get("items", []):
                sid = it["id"]
                png = cat_dir / bid / "pieces" / f"{sid}.png"
                if not png.exists():
                    raise SystemExit(f"Missing PNG: {png}")
                items.append({
                    "id": sid,
                    "nameKo": it["nameKo"],
                    "w": int(it["w"]),
                    "h": int(it["h"]),
                    "formClass": it.get("formClass", "A"),
                    "urbanClass": it.get("urbanClass"),
                    "brief": it.get("brief", ""),
                    "batch": bid,
                    "png": png,
                    "category": cat_dir.name,
                    "categoryKo": data.get("nameKo", cat_dir.name),
                })
        cats.append({
            "slug": cat_dir.name,
            "code": code,
            "nameKo": data.get("nameKo", cat_dir.name),
            "dir": cat_dir,
            "items": items,
        })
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
    # Torii / arches / noren / open gates allow walking through center!
    sid = it["id"]
    if any(k in sid for k in ("torii", "chinowa-ring", "-arch", "noren", "wood-gate-kabuki", "school-gate-brick", "classroom-door-sign", "clubroom-door-sign", "ticket-gate-1w")):
        if w <= 2:
            return []
        return [[0, h - 1], [w - 1, h - 1]]
    return [[x, h - 1] for x in range(w)]


def cmd_pack(filter_codes: list[str]) -> None:
    cats = discover_categories(filter_codes or None)
    reports = []
    stage_root = Path(tempfile.mkdtemp(prefix="jp-obj-pack-"))
    try:
        for cat in cats:
            slug = cat["slug"]
            pack_id = f"jp-{slug.replace('_', '-')}"
            cat_tags = CAT_TAGS.get(slug, ["일본", "시골"])
            stage_cat = stage_root / slug
            stage_pieces = stage_cat / "pieces"
            stage_pieces.mkdir(parents=True, exist_ok=True)
            spec_items = []
            for it in cat["items"]:
                os.symlink(it["png"].resolve(), stage_pieces / f"{it['id']}.png")
                item_spec = {
                    "id": it["id"],
                    "name": it["nameKo"],
                    "w": it["w"],
                    "h": it["h"],
                    "type": "prop",
                    "description": f"{it['nameKo']} ({cat['nameKo']} · {it['batch']}) — {it['brief']}",
                    "rule": "키트 단위로 위층에 배치. 낱칸 분할 금지.",
                    "tags": ["jp-city", "jp-objects", slug, *cat_tags, it["nameKo"]],
                    "block": solid_cells_for(it),
                }
                if it["id"] in DECAL_IDS:
                    item_spec["place"] = "decal"
                if it.get("urbanClass"):
                    item_spec["urbanClass"] = it["urbanClass"]
                spec_items.append(item_spec)

            spec = {
                "packId": pack_id,
                "title": f"일본 오브젝트 {cat['code'].upper()} — {cat['nameKo']} ({len(spec_items)}종)",
                "summary": f"Carbon Medium 1-pass 3/4 Japanese urban/rural RPG objects ({cat['nameKo']}, {len(spec_items)} sprites, fable-city locked)",
                "description": f"Japanese Objects {cat['code'].upper()} ({cat['nameKo']}), {len(spec_items)} blank-slate 1-pass sprites generated via object-gen-v2 (gemini-4-carbon medium) locked to fable-city.json.",
                "tags": ["jp-city", "japan", cat["code"], "3/4", "object-gen-v2", *cat_tags][:12],
                "model": "gemini-4-carbon (thought_level: medium)",
                "license": "CC0",
                "palette": str(PALETTE_PATH.resolve()),
                "piecesDir": "pieces",
                "items": spec_items,
            }
            canonical = dict(spec)
            canonical["palette"] = "../../../harness/object-gen-v2/palettes/fable-city.json"
            canonical["piecesDir"] = "jXX_bYY/pieces (batched)"
            (cat["dir"] / "spec.json").write_text(json.dumps(canonical, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

            st_spec = stage_cat / "spec.json"
            st_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            dist_dir = cat["dir"] / "dist-pack"
            if dist_dir.exists():
                shutil.rmtree(dist_dir)
            build_store_pack(st_spec, dist_dir, tiles_per_row=24, palette_override=PALETTE_PATH)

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

    # Merge with existing packs_report.json so subset pack calls don't drop earlier packs
    existing_packs: dict[str, dict] = {}
    if PACKS_REPORT_PATH.exists():
        try:
            prev = json.loads(PACKS_REPORT_PATH.read_text(encoding="utf-8"))
            for p in prev.get("packs", []):
                if p.get("packId"):
                    existing_packs[p["packId"]] = p
        except Exception:
            pass
    for r in reports:
        existing_packs[r["packId"]] = r
    merged = sorted(existing_packs.values(), key=lambda x: x["category"])
    PACKS_REPORT_PATH.write_text(json.dumps({
        "schema": "oprn-store-pack/1",
        "totalPacks": len(merged),
        "totalSprites": sum(r["sprites"] for r in merged),
        "totalTiles": sum(r["tiles"] for r in merged),
        "packs": merged,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cmd_manifest(filter_codes: list[str]) -> None:
    cats = discover_categories(filter_codes or None)
    items = []
    for cat in cats:
        for it in cat["items"]:
            items.append({
                "png": str(it["png"].relative_to(ROOT)),
                "kind": "other",
                "chipset": "jp_city",
                "label": f"jp_city/jp_objects/{cat['slug']}/{it['id']}",
            })
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} ({len(items)} Carbon Medium 1-pass Japanese rural/shrine sprites).",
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
    flat = [(cat, it) for cat in cats for it in cat["items"]]
    for _cat, spot in (flat[0], flat[-1]):
        im_s = Image.open(spot["png"]).convert("RGBA")
        im_s.load()
        why_s = OG.refusal(im_s, kind="other", context="bundle")
        if why_s is not None:
            blocked.append((spot["id"], why_s))
    for _cat, it in flat:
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


def cmd_gate(filter_codes: list[str]) -> None:
    cats = discover_categories(filter_codes or None)
    opened, blocked, _ = check_gate(cats)
    print(f"object-gate jp_city bundle check: open={opened}, blocked={len(blocked)}")
    if blocked:
        for sid, why in blocked[:10]:
            print(f"  BLOCKED {sid}: {why}")
        raise SystemExit(1)


def cmd_bake(filter_codes: list[str], dry: bool = False) -> None:
    cats = discover_categories(filter_codes or None)
    opened, blocked, images = check_gate(cats)
    if blocked:
        raise SystemExit(f"3/4 관문 출구 막힘 {len(blocked)}건:\n" + "\n".join(f"  {s}: {w}" for s, w in blocked[:10]))

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(BAKED_PINS_PATH.read_text(encoding="utf-8")) if BAKED_PINS_PATH.exists() else {"version": 1, "cells": {}}

    cols = int(ts["tilesPerRow"])
    assert cols == 96, f"Expected jp_city tilesPerRow=96, got {cols}"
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

    existing_kits = ts.get("structureKits", [])
    existing_names = {k.get("name") for k in existing_kits}

    for cat in cats:
        slug = cat["slug"]
        code = cat["code"]
        cat_tags = CAT_TAGS.get(slug, ["일본", "시골"])
        cat_tids: list[int] = []

        for it in cat["items"]:
            sid = it["id"]
            ko = it["nameKo"]
            if ko in existing_names:
                ko = f"{ko} ({code.upper()})"
            w, h = it["w"], it["h"]
            im = images[sid]
            decal = sid in DECAL_IDS
            solid_set = {(c[0], c[1]) for c in solid_cells_for(it)}

            krows = []
            for ry in range(h):
                lows, ups = [], []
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
                        f"jpobj:{sid}:{rx},{ry}",
                        cell,
                        dict(pass_obj),
                        prio,
                        {
                            "label": f"{ko} ({rx + 1},{ry + 1})",
                            "description": f"{ko} ({cat['nameKo']}) — 키트 {sid}로 찍는다(낱칸 분할 금지). {waiver_note}",
                            "role": "prop",
                            "passage": passage,
                            "defaultLayer": home,
                            "tags": ["jp-city", "jp-objects", code, *cat_tags, sid],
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

            tags = list(dict.fromkeys(["jp-city", "jp-objects", "Carbon 그림", code, *cat_tags, ko]))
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
                    "placementRules": "키트 단위로 위층에 배치. 낱칸으로 칠하지 않는다." if not decal else "바닥 아래층 데칼로 배치.",
                    "tags": tags,
                    "role": "prop",
                    "repeatability": "fixed",
                    "layerHome": "lower" if decal else "upper",
                    "themes": ["일본 도시", cat["nameKo"]],
                    "origin": "ai",
                    "confidence": "high",
                    "snap": "floor",
                    "anchor": {"dx": w // 2, "dy": h - 1},
                },
            })

        new_groups.append({
            "id": f"jp:obj-{code}",
            "name": f"일본 오브젝트 {code.upper()} — {cat['nameKo']} ({len(cat['items'])}종)",
            "role": "prop",
            "defaultLayer": "upper",
            "tileIds": sorted(cat_tids),
            "description": f"Japanese Objects {cat['nameKo']} ({len(cat['items'])}종) Carbon Medium 1-Pass. {waiver_note}",
            "placementRules": "키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.",
            "source": "bundled-default",
            "confidence": "high",
            "layerHome": "upper",
        })

    by_new = {k["id"]: k for k in new_kits}
    updated_kits = [by_new[k["id"]] if k.get("id") in by_new else k for k in existing_kits]
    existing_ids = {k.get("id") for k in existing_kits}
    for k in new_kits:
        if k["id"] not in existing_ids:
            updated_kits.append(k)

    rows_n = math.ceil(count / cols)
    new_h = max(sheet.height, rows_n * T)
    assert new_h <= 16384, f"jp_city sheet height {new_h} exceeds 16384px WebGL2 ceiling!"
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
    assert not changed, f"Prior jp_city tiles mutated: {changed[:10]}"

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
    pins["count"] = count

    report = {
        "dry": dry,
        "categories": [c["slug"] for c in cats],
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
    print("BAKED JP OBJECTS OK:", json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pack"
    raw = sys.argv[2:]
    args: list[str] = []
    dry = False
    i = 0
    while i < len(raw):
        if raw[i] == "--dry":
            dry = True
        elif raw[i] == "--batch" and i + 1 < len(raw):
            WAIVER_BATCH_ID = raw[i + 1]
            i += 1
        elif not raw[i].startswith("--"):
            args.append(raw[i])
        i += 1
    if cmd == "pack":
        cmd_pack(args)
    elif cmd == "manifest":
        cmd_manifest(args)
    elif cmd == "gate":
        cmd_gate(args)
    elif cmd == "bake":
        cmd_bake(args, dry=dry)
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
