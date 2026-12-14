#!/usr/bin/env python3
"""Packager, object-gate manifest generator, and strict append-only baker for
Beodeul's 300-Asset Living Forest Master Ecosystem (`tiledata/beodeul-forest-ecosystem/`).

Commands:
  python3 scripts/content/bake_beodeul_forest_ecosystem.py pack
  python3 scripts/content/bake_beodeul_forest_ecosystem.py manifest --batch <waiver_id>
  python3 scripts/content/bake_beodeul_forest_ecosystem.py gate
  python3 scripts/content/bake_beodeul_forest_ecosystem.py bake --batch <waiver_id> [--dry]
"""
from __future__ import annotations

import json
import math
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
COLS = 128
ECO_DIR = ROOT / "tiledata" / "beodeul-forest-ecosystem"
CAT_JSON = ECO_DIR / "catalog.json"
PINS_JSON = ECO_DIR / "baked_pins.json"
REPORT_JSON = ECO_DIR / "bake-report.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
SHEET_JSON = ROOT / "src" / "assets" / "beodeulCitySheet.json"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

PROTECTED_EXACT_TAGS: set[str] = {
    "우물", "벤치", "이정표", "빨래", "꽃밭", "입간판", "펌프", "돌벤치", "돌 벤치",
    "맷돌", "포도압착기", "모루", "벌통", "묘비", "쇠울타리", "뗏목", "부표", "고인돌",
    "선바위", "징검돌", "큰바위", "작은바위", "큰그루터기", "통발", "봉인제단", "제단",
    "봉인", "화단", "샘", "물이솟는돌샘", "두루마리", "표식", "돌무더기", "빛나는파편",
    "샘의심장", "비문돌", "비문", "통", "나무통", "술통", "게시판", "알림판", "레버",
}


def sanitize_tags(tags: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in tags:
        t = raw.strip()
        if not t or t in PROTECTED_EXACT_TAGS or t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def load_items() -> tuple[dict, Path, list[dict]]:
    meta = json.loads(CAT_JSON.read_text(encoding="utf-8"))
    pal_path = ROOT / meta["palette"]
    items: list[dict] = []
    for bname, bmeta in sorted(meta["batches"].items()):
        for it in bmeta["items"]:
            png = ECO_DIR / bname / "pieces" / f"{it['id']}.png"
            items.append({**it, "batch": bname, "png": png})
    return meta, pal_path, items


def is_decal(it: dict) -> bool:
    return bool(it.get("decal")) or it.get("formClass") == "C"


def solid_cells_for(it: dict) -> list[list[int]]:
    w, h = int(it["w"]), int(it["h"])
    if is_decal(it):
        return []
    iid = it["id"]
    # Walkable living canopy / briar arches: left & right pillars solid on bottom 2 rows, center open!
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


def role_for(it: dict) -> str:
    iid = it["id"]
    if any(tok in iid for tok in ("-tree-", "-grove-", "-elder-", "-arch-")):
        return "tree"
    return "prop"


def semantic_tags_for(it: dict) -> list[str]:
    iid = it["id"]
    extra = ["beodeul_city", "버들항", "forest-ecosystem", "수림생태계"]
    for tok in ("tree", "grove", "elder", "arch", "log", "stump", "rock", "fern", "bush", "bramble", "flora", "fungi", "water", "ruin", "craft", "fauna", "sprout"):
        if f"-{tok}-" in iid:
            extra.append(tok)
    return sanitize_tags([*extra, it["nameKo"]])


def cmd_pack() -> None:
    meta, pal_path, items = load_items()
    stage = Path(tempfile.mkdtemp(prefix="bd_forest_eco_pack_"))
    try:
        pstage = stage / "pieces"
        pstage.mkdir(parents=True, exist_ok=True)
        spec_items = []
        for it in items:
            src: Path = it["png"]
            assert src.exists(), f"Missing PNG: {src}"
            im = Image.open(src).convert("RGBA")
            exp = (int(it["w"]) * T, int(it["h"]) * T)
            assert im.size == exp, f"{it['id']}: {im.size} != {exp}"
            arr = np.asarray(im)
            blk = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
            assert blk == 0, f"{it['id']}: {blk} pure-black pixels"
            shutil.copy2(src, pstage / f"{it['id']}.png")
            entry = {
                "id": it["id"],
                "name": it["nameKo"],
                "w": int(it["w"]),
                "h": int(it["h"]),
                "type": "prop",
                "description": f"{it['nameKo']} (버들항 대삼림 생태계) — {it['brief']}",
                "rule": "바닥 데칼로 밟고 지나간다." if is_decal(it) else "키트 단위로 위층에 배치(상단 수관 통과, 하단 뿌리/몸통 막힘).",
                "tags": semantic_tags_for(it),
                "block": solid_cells_for(it),
            }
            if is_decal(it):
                entry["place"] = "decal"
            spec_items.append(entry)

        pack_id = f"beodeul-forest-ecosystem-{len(spec_items)}"
        spec = {
            "packId": pack_id,
            "title": f"버들항 살아있는 대삼림 마스터 생태계 ({len(spec_items)}종)",
            "summary": f"OPRN v5 + Derek Yu v3.1 3/4 Beodeul Living Forest Master Ecosystem ({len(spec_items)} sprites)",
            "description": meta["nameKo"],
            "tags": ["beodeul_city", "버들항", "forest", "ecosystem", "3/4", "object-gen-v2"],
            "model": "gemini-4-carbon (thought_level: medium)",
            "license": "CC0",
            "palette": str(pal_path.resolve()),
            "piecesDir": "pieces",
            "items": spec_items,
        }
        canon = dict(spec)
        canon["palette"] = str(pal_path.relative_to(ROOT))
        canon["piecesDir"] = "bd_eco_bXX/pieces (batched)"
        (ECO_DIR / "spec.json").write_text(json.dumps(canon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        st_spec = stage / "spec.json"
        st_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        dist_dir = ECO_DIR / "dist-pack"
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        build_store_pack(st_spec, dist_dir, tiles_per_row=24, palette_override=pal_path)
        mf = json.loads((dist_dir / "manifest.json").read_text(encoding="utf-8"))
        ts_id = next(iter(mf["content"]["tilesets"]))
        ts_meta = mf["content"]["tilesets"][ts_id]
        print(f"[PACK OK] {pack_id}: {len(ts_meta['structureKits'])} kits, {ts_meta['count']} tiles -> {dist_dir}")
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def load_anim_manifest() -> dict:
    anim_mf = ECO_DIR / "animations" / "manifest.json"
    if not anim_mf.is_file():
        return {}
    return json.loads(anim_mf.read_text(encoding="utf-8")).get("entries") or {}


def cmd_manifest(batch_id: str) -> None:
    _, _, items = load_items()
    anim_entries = load_anim_manifest()
    manifest_items = [
        {
            "png": str(it["png"].relative_to(ROOT)),
            "kind": "organic",
            "chipset": "beodeul_city",
            "label": f"beodeul_city/forest_ecosystem/{it['id']}",
        }
        for it in items
    ]
    for iid, aent in sorted(anim_entries.items()):
        for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
            fp = ECO_DIR / rel_f
            if fp.is_file():
                manifest_items.append({
                    "png": str(fp.relative_to(ROOT)),
                    "kind": "organic",
                    "chipset": "beodeul_city",
                    "label": f"beodeul_city/forest_ecosystem/{iid}#f{fi}",
                })
    out = ECO_DIR / "waiver-manifest.json"
    out.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {batch_id} ({len(manifest_items)} Beodeul forest ecosystem sprites & animation frames).",
        "items": manifest_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote waiver manifest ({len(manifest_items)} items) -> {out}")


def cmd_gate() -> int:
    _, _, items = load_items()
    anim_entries = load_anim_manifest()
    pairs = [
        (Image.open(it["png"]).convert("RGBA"), "organic", f"beodeul_city/forest_ecosystem/{it['id']}")
        for it in items
    ]
    for iid, aent in sorted(anim_entries.items()):
        for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
            fp = ECO_DIR / rel_f
            if fp.is_file():
                pairs.append((Image.open(fp).convert("RGBA"), "organic", f"beodeul_city/forest_ecosystem/{iid}#f{fi}"))
    got = OG.require_all(pairs, context="bundle")
    print(f"[GATE OK] beodeul_city forest ecosystem: {len(got)}/{len(pairs)} bundle-open")
    return len(got)


def cmd_bake(batch_id: str, dry: bool = False) -> None:
    opened = cmd_gate()
    meta, _, items = load_items()
    anim_entries = load_anim_manifest()
    waiver_note = f"3/4 관문 미통과 — 오너 면제 ({batch_id})"

    sheet = Image.open(SHEET_PNG).convert("RGBA")
    sheet_meta = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    assert int(sheet_meta["tilesPerRow"]) == COLS

    own: dict[str, int] = json.loads(PINS_JSON.read_text(encoding="utf-8")) if PINS_JSON.exists() else {}
    count0 = int(ts["count"])
    count = count0

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []
    all_tids: list[int] = []
    my_base_tids: set[int] = set()
    new_anim_strips: list[dict] = []
    base_filled_by_id: dict[str, set[tuple[int, int]]] = {}

    # Sort items so base items (no variantOf) always come before their variants
    sorted_items = sorted(items, key=lambda x: (1 if x.get("variantOf") else 0, x["batch"], x["id"]))

    for it in sorted_items:
        im = Image.open(it["png"]).convert("RGBA")
        w, h = int(it["w"]), int(it["h"])
        arr = np.asarray(im).copy()
        variant_of = it.get("variantOf")
        if variant_of and variant_of in base_filled_by_id:
            base_occ = base_filled_by_id[variant_of]
            # Strictly enforce fitsWhereBaseFits: empty cells in base remain empty in variant
            mutated_mask = False
            for ry in range(h):
                for rx in range(w):
                    if (rx, ry) not in base_occ and int(arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max()) > 0:
                        arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, :] = 0
                        mutated_mask = True
            if mutated_mask and not dry:
                Image.fromarray(arr, "RGBA").save(it["png"])

        decal = is_decal(it)
        solids = {tuple(rc) for rc in solid_cells_for(it)}
        role = role_for(it)
        tags = semantic_tags_for(it)
        krows = []
        filled_here: set[tuple[int, int]] = set()
        cell_tid_map: dict[tuple[int, int], int] = {}

        for ry in range(h):
            ups = []
            for rx in range(w):
                cell_arr = arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T]
                if int(cell_arr[:, :, 3].max()) == 0:
                    ups.append(-1)
                    continue
                filled_here.add((rx, ry))
                pin_key = f"{it['id']}:{rx},{ry}"
                if pin_key in own:
                    tid = own[pin_key]
                else:
                    tid = count
                    own[pin_key] = tid
                    count += 1
                count = max(count, tid + 1)
                cell_tid_map[(rx, ry)] = tid
                my_base_tids.add(tid)
                solid = (rx, ry) in solids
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
                        "tags": [*tags, "decal"] if decal else tags,
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
                all_tids.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        if not variant_of:
            base_filled_by_id[it["id"]] = filled_here
        else:
            assert filled_here.issubset(base_filled_by_id[variant_of]), f"{it['id']}: violates fitsWhereBaseFits vs {variant_of}"

        # Bake tailTile 3-frame animation strips for changing cells ONLY
        aent = anim_entries.get(it["id"])
        if aent and len(aent.get("tailFrames") or []) == 3:
            tail_arrs = [np.asarray(Image.open(ECO_DIR / rf).convert("RGBA")) for rf in aent["tailFrames"]]
            cell_fps_lookup = aent.get("cellFps") or {}
            default_fps = float(aent.get("fps") or 3.0)
            for rx, ry in aent.get("changingCells") or []:
                base_tid = cell_tid_map.get((int(rx), int(ry)))
                if base_tid is None:
                    continue
                tail_key = f"{it['id']}:{rx},{ry}:tail3"
                if tail_key in own:
                    tail_tid = own[tail_key]
                else:
                    tail_tid = count
                    own[tail_key] = tail_tid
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
                            "tags": [*tags, "anim-tail", *(["decal"] if decal else [])],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    all_tids.append(ftid)
                cfps = float(cell_fps_lookup.get(f"{rx},{ry}", default_fps))
                new_anim_strips.append({
                    "baseTile": base_tid,
                    "tailTile": tail_tid,
                    "frames": 4,
                    "fps": cfps,
                })

        kit_ai: dict = {
            "description": f"{it['nameKo']} — {it['brief']} ({waiver_note})",
            "placementRules": "바닥 위층에 밟는 데칼로 배치한다." if decal else "수림·숲 가장자리 풀밭 위층에 키트 단위로 배치한다(상단 수관 통과, 하단 뿌리/줄기 막힘).",
            "tags": [*tags, *(["decal"] if decal else []), *(["animated"] if aent else [])],
            "role": role,
            "repeatability": "fixed",
            "layerHome": "upper",
            "themes": ["버들항", "숲", "생태계"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": 0, "dy": 0 if decal else h - 1},
        }
        if variant_of:
            kit_ai["variantOf"] = str(variant_of)
            kit_ai["variantScope"] = str(it.get("variantScope") or "site")

        new_kits.append({
            "id": it["id"],
            "kind": "section",
            "name": it["nameKo"],
            "width": w,
            "height": h,
            "tileSize": T,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": kit_ai,
        })

    rows_n = math.ceil(count / COLS)
    new_h = max(sheet.height, rows_n * T)
    assert new_h <= 16384, f"beodeul_city height {new_h} exceeds 16384 WebGL2 ceiling!"

    out_sheet = Image.new("RGBA", (COLS * T, new_h), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (tid % COLS) * T, (tid // COLS) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    a0 = np.asarray(sheet)
    a1 = np.asarray(out_sheet)[: sheet.height]
    prior_slots = min(count0, (sheet.height // T) * COLS)
    changed = [
        t for t in range(prior_slots)
        if t not in mine and not np.array_equal(
            a0[(t // COLS) * T : (t // COLS) * T + T, (t % COLS) * T : (t % COLS) * T + T],
            a1[(t // COLS) * T : (t // COLS) * T + T, (t % COLS) * T : (t % COLS) * T + T],
        )
    ]
    assert not changed, f"Prior beodeul_city tiles mutated: {changed[:10]}"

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

    by_new = {k["id"]: k for k in new_kits}
    existing_kits = ts.get("structureKits", [])
    updated_kits = [by_new[k["id"]] if k.get("id") in by_new else k for k in existing_kits]
    existing_ids = {k.get("id") for k in existing_kits}
    for k in new_kits:
        if k["id"] not in existing_ids:
            updated_kits.append(k)

    # Update animationStrips cleanly (replace any strips belonging to our ecosystem base tiles)
    kept_strips = [s for s in (ts.get("animationStrips") or []) if int(s.get("baseTile", -1)) not in my_base_tids]
    for s in new_anim_strips:
        assert int(s["tailTile"]) + int(s["frames"]) - 2 < count, f"Out-of-bounds strip: {s} vs {count}"
    ts["animationStrips"] = kept_strips + new_anim_strips

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count
    sheet_meta["count"] = count
    ts["structureKits"] = updated_kits

    eco_group = {
        "id": "bd:living-forest-ecosystem-420",
        "name": f"버들항 살아있는 대삼림 마스터 생태계 ({len(new_kits)}종 · 모션 {len(new_anim_strips)}칸)",
        "role": "prop",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(all_tids)),
        "description": f"{meta['nameKo']} ({waiver_note})",
        "placementRules": "키트 단위로 수림·가장자리 풀밭 위층에 배치한다. 낱칸 분할 금지.",
        "source": "bundled-default",
        "confidence": "high",
    }
    ts["tileGroups"] = [
        g for g in ts.get("tileGroups", [])
        if g.get("id") not in ("bd:living-forest-ecosystem-120", "bd:living-forest-ecosystem-300", "bd:living-forest-ecosystem-420")
    ] + [eco_group]

    report = {
        "world": "beodeul_city",
        "dry": dry,
        "gate": {"bundle_open": opened, "owner_waiver": {"batch": batch_id, "note": waiver_note}},
        "kits_added": len(new_kits),
        "variants_added": sum(1 for k in new_kits if k["ai"].get("variantOf")),
        "animation_strips_added": len(new_anim_strips),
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

    out_sheet.save(SHEET_PNG, optimize=True)
    SHEET_JSON.write_text(json.dumps(sheet_meta) + "\n", encoding="utf-8")
    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PINS_JSON.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED beodeul_city forest ecosystem OK:", json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: bake_beodeul_forest_ecosystem.py <pack|manifest|gate|bake> [--batch ID] [--dry]")
    cmd = sys.argv[1]
    batch_id = "owner-beodeul-forest-ecosystem-2026-12-13"
    dry = "--dry" in sys.argv[2:]
    if "--batch" in sys.argv:
        bi = sys.argv.index("--batch")
        if bi + 1 < len(sys.argv):
            batch_id = sys.argv[bi + 1]
    if cmd == "pack":
        cmd_pack()
    elif cmd == "manifest":
        cmd_manifest(batch_id)
    elif cmd == "gate":
        cmd_gate()
    elif cmd == "bake":
        cmd_bake(batch_id, dry=dry)
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
