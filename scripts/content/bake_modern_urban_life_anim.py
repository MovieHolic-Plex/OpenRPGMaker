#!/usr/bin/env python3
"""Packager, object-gate waiver manifest generator, gate verifier, and strict
append-only baker for `modern_city` Urban Greenery & Street-Life Variant +
4-Frame Animation Pack (`tiledata/modern-urban-life/`).

Commands:
  python3 scripts/content/bake_modern_urban_life_anim.py pack
  python3 scripts/content/bake_modern_urban_life_anim.py manifest [--batch <waiver_id>]
  python3 scripts/content/bake_modern_urban_life_anim.py gate
  python3 scripts/content/bake_modern_urban_life_anim.py bake [--batch <waiver_id>] [--dry]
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
COLS = 48
MAX_NEW_SLOTS = 420
DEFAULT_BATCH_ID = "owner-modern-urban-life-2026-12-14"

UL_DIR = ROOT / "tiledata" / "modern-urban-life"
CAT_JSON = UL_DIR / "catalog.json"
ANIM_MANIFEST_JSON = UL_DIR / "animations" / "manifest.json"
WAIVER_MANIFEST_JSON = UL_DIR / "waiver-manifest.json"
BAKED_PINS_JSON = UL_DIR / "baked_pins.json"
BAKE_REPORT_JSON = UL_DIR / "bake-report.json"

SHEET_PNG = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
SHEET_JSON = ROOT / "src" / "assets" / "modernCitySheet.json"
TS_JSON = ROOT / "src" / "assets" / "modernCityTileset.json"
CITY_PINS_JSON = ROOT / "tiledata" / "modern-city" / "pins.json"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}


def load_items() -> tuple[dict, Path, list[dict]]:
    meta = json.loads(CAT_JSON.read_text(encoding="utf-8"))
    pal_path = ROOT / meta["palette"]
    items: list[dict] = []
    for bname, bmeta in sorted(meta["batches"].items()):
        for it in bmeta["items"]:
            png = UL_DIR / bname / "pieces" / f"{it['id']}.png"
            if not png.is_file():
                raise SystemExit(f"Missing piece PNG: {png}")
            items.append({**it, "batch": bname, "png": png})
    return meta, pal_path, items


def load_anim_manifest() -> dict:
    if not ANIM_MANIFEST_JSON.is_file():
        return {}
    return json.loads(ANIM_MANIFEST_JSON.read_text(encoding="utf-8")).get("entries") or {}


def is_decal(it: dict) -> bool:
    return bool(it.get("decal")) or it.get("formClass") == "C"


def gate_kind_for(sid: str) -> str:
    if any(tok in sid for tok in ("-tree-", "-planter-", "-clover-")):
        return "organic"
    return "other"


def role_for(it: dict) -> str:
    if "-tree-" in it["id"]:
        return "tree"
    return "prop"


def solid_cells_for(it: dict) -> list[list[int]]:
    w, h = int(it["w"]), int(it["h"])
    if is_decal(it):
        return []
    sid = it["id"]
    if "-water-" in sid:
        return [[x, y] for y in range(h) for x in range(w)]
    if h >= 2:
        # Bottom ground-footprint row blocks; upper canopy/flag/umbrella/head rows render overhead
        return [[x, h - 1] for x in range(w)]
    return [[x, 0] for x in range(w)]


def semantic_tags_for(it: dict, animated: bool) -> list[str]:
    sid = it["id"]
    tags = ["modern-city", "modern_city", "현대 도시", "urban-life", "object-gen-v2"]
    for tok, ko in (
        ("tree", "가로수"),
        ("planter", "화단"),
        ("water", "수경"),
        ("street", "거리"),
        ("park", "공원"),
        ("decal", "데칼"),
    ):
        if f"-{tok}-" in sid:
            tags.extend([tok, ko])
    if is_decal(it):
        tags.append("decal")
    if animated:
        tags.append("animated")
    if it.get("urbanClass"):
        tags.append(f"urban:{it['urbanClass']}")
    tags.append(it["nameKo"])
    return list(dict.fromkeys(tags))


def cmd_pack() -> None:
    meta, pal_path, items = load_items()
    anim_entries = load_anim_manifest()
    stage = Path(tempfile.mkdtemp(prefix="mc_urban_life_pack_"))
    try:
        pstage = stage / "pieces"
        pstage.mkdir(parents=True, exist_ok=True)
        spec_items = []
        for it in items:
            src: Path = it["png"]
            im = Image.open(src).convert("RGBA")
            exp = (int(it["w"]) * T, int(it["h"]) * T)
            assert im.size == exp, f"{it['id']}: {im.size} != {exp}"
            arr = np.asarray(im)
            blk = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
            assert blk == 0, f"{it['id']}: {blk} pure-black pixels"
            shutil.copy2(src, pstage / f"{it['id']}.png")

            decal = is_decal(it)
            entry: dict = {
                "id": it["id"],
                "name": it["nameKo"],
                "w": int(it["w"]),
                "h": int(it["h"]),
                "type": "prop",
                "description": f"{it['nameKo']} (현대 도시 녹지·거리 활력) — {it['brief']}",
                "rule": "바닥 위층에 밟고 지나가는 데칼로 배치한다." if decal else "바닥 위층에 키트 단위로 배치(상단 통과, 하단 막힘).",
                "tags": semantic_tags_for(it, it["id"] in anim_entries),
                "block": solid_cells_for(it),
            }
            if decal:
                entry["place"] = "decal"
            if it.get("urbanClass"):
                entry["urbanClass"] = it["urbanClass"]
            if it.get("variantOf"):
                entry["variantOf"] = it["variantOf"]
                entry["variantScope"] = it.get("variantScope", "site")
            spec_items.append(entry)

        pack_id = f"modern-urban-life-{len(spec_items)}"
        spec = {
            "packId": pack_id,
            "title": f"현대 도시 녹지·거리 활력 & 4프레임 모션 팩 ({len(spec_items)}종)",
            "summary": f"Carbon Medium 3/4 modern_city Urban Greenery & Street-Life Pack ({len(spec_items)} sprites, fable-city locked)",
            "description": meta["nameKo"],
            "tags": ["modern-city", "urban-life", "가로수", "거리", "공원", "3/4", "object-gen-v2"],
            "model": "gemini-4-carbon (thought_level: medium)",
            "license": "CC0",
            "palette": str(pal_path.resolve()),
            "piecesDir": "pieces",
            "items": spec_items,
        }
        canon = dict(spec)
        canon["palette"] = str(pal_path.relative_to(ROOT))
        canon["piecesDir"] = "ul_bXX|ul_vXX/pieces (batched)"
        (UL_DIR / "spec.json").write_text(json.dumps(canon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        st_spec = stage / "spec.json"
        st_spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        dist_dir = UL_DIR / "dist-pack"
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
        build_store_pack(st_spec, dist_dir, tiles_per_row=24, palette_override=pal_path)
        mf = json.loads((dist_dir / "manifest.json").read_text(encoding="utf-8"))
        ts_id = next(iter(mf["content"]["tilesets"]))
        ts_meta = mf["content"]["tilesets"][ts_id]
        print(f"[PACK OK] {pack_id}: {len(ts_meta['structureKits'])} kits, {ts_meta['count']} base tiles -> {dist_dir}")
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def cmd_manifest(batch_id: str) -> None:
    _, _, items = load_items()
    anim_entries = load_anim_manifest()
    manifest_items: list[dict] = []
    for it in items:
        sid = it["id"]
        manifest_items.append({
            "png": str(it["png"].relative_to(ROOT)),
            "kind": gate_kind_for(sid),
            "chipset": "modern_city",
            "label": f"modern_city/urban_life/{sid}",
        })
    for sid, aent in sorted(anim_entries.items()):
        for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
            fp = UL_DIR / rel_f
            if fp.is_file():
                manifest_items.append({
                    "png": str(fp.relative_to(ROOT)),
                    "kind": gate_kind_for(sid),
                    "chipset": "modern_city",
                    "label": f"modern_city/urban_life/{sid}#f{fi}",
                })
    WAIVER_MANIFEST_JSON.write_text(
        json.dumps(
            {
                "note": (
                    f"object-gate owner-waive manifest for {batch_id} "
                    f"({len(items)} modern_city urban-life base/variant sprites + "
                    f"{len(manifest_items) - len(items)} 4-frame animation tail PNGs = {len(manifest_items)} items)."
                ),
                "items": manifest_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[MANIFEST OK] Wrote {len(manifest_items)} items ({len(items)} base/variants + {len(manifest_items) - len(items)} tail frames) -> {WAIVER_MANIFEST_JSON}")


def check_gate() -> tuple[int, list[tuple[str, str]]]:
    _, _, items = load_items()
    anim_entries = load_anim_manifest()
    opened = 0
    blocked: list[tuple[str, str]] = []

    targets: list[tuple[str, Path, str]] = [
        (it["id"], it["png"], gate_kind_for(it["id"])) for it in items
    ]
    for sid, aent in sorted(anim_entries.items()):
        k = gate_kind_for(sid)
        for fi, rel_f in enumerate(aent.get("tailFrames") or [], start=1):
            fp = UL_DIR / rel_f
            if fp.is_file():
                targets.append((f"{sid}#f{fi}", fp, k))

    for label_id, png_p, kind in targets:
        im = Image.open(png_p).convert("RGBA")
        im.load()
        why = OG.refusal(im, kind=kind, context="bundle")
        if why is None:
            opened += 1
        else:
            blocked.append((label_id, why))
    return opened, blocked


def cmd_gate() -> int:
    opened, blocked = check_gate()
    print(f"[GATE] modern_city urban-life bundle check: open={opened}, blocked={len(blocked)}")
    if blocked:
        for sid, why in blocked[:10]:
            print(f"  BLOCKED {sid}: {why}")
        raise SystemExit(1)
    return opened


def cmd_bake(batch_id: str, dry: bool = False) -> None:
    opened, blocked = check_gate()
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구 막힘 {len(blocked)}건 (먼저 owner-waive 실행 필요):\n"
            + "\n".join(f"  {sid}: {why}" for sid, why in blocked[:10])
        )

    meta, _, items = load_items()
    anim_entries = load_anim_manifest()
    waiver_note = f"3/4 관문 미통과 — 오너 면제 ({batch_id})"

    sheet = Image.open(SHEET_PNG).convert("RGBA")
    sheet_meta = json.loads(SHEET_JSON.read_text(encoding="utf-8"))
    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    city_pins = json.loads(CITY_PINS_JSON.read_text(encoding="utf-8"))
    own = (
        json.loads(BAKED_PINS_JSON.read_text(encoding="utf-8"))
        if BAKED_PINS_JSON.exists()
        else {"version": 1, "cells": {}}
    )

    cols = int(ts["tilesPerRow"])
    assert cols == COLS and int(sheet_meta["tilesPerRow"]) == COLS, f"Expected tilesPerRow={COLS}"
    count0 = int(ts["count"])
    count = max(
        [count0]
        + [int(v) + 1 for v in city_pins.get("cells", {}).values()]
        + [int(v) + 1 for v in own.get("cells", {}).values()]
    )

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    new_kits: list[dict] = []
    all_tids: list[int] = []
    my_base_tids: set[int] = set()
    new_anim_strips: list[dict] = []
    base_filled_by_id: dict[str, set[tuple[int, int]]] = {}

    def alloc_single(pin_key: str) -> int:
        nonlocal count
        if pin_key in own["cells"]:
            tid = int(own["cells"][pin_key])
        elif pin_key in city_pins["cells"]:
            tid = int(city_pins["cells"][pin_key])
            own["cells"][pin_key] = tid
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
            city_pins["cells"][pin_key] = tid
        count = max(count, tid + 1)
        return tid

    def alloc_tail3(pin_prefix: str) -> int:
        nonlocal count
        k1, k2, k3 = f"{pin_prefix}:f1", f"{pin_prefix}:f2", f"{pin_prefix}:f3"
        if k1 in own["cells"]:
            t0 = int(own["cells"][k1])
            assert int(own["cells"].get(k2, t0 + 1)) == t0 + 1
            assert int(own["cells"].get(k3, t0 + 2)) == t0 + 2
        elif k1 in city_pins["cells"]:
            t0 = int(city_pins["cells"][k1])
            for idx, kk in enumerate((k1, k2, k3)):
                own["cells"][kk] = t0 + idx
        else:
            t0 = count
            count += 3
            for idx, kk in enumerate((k1, k2, k3)):
                own["cells"][kk] = t0 + idx
                city_pins["cells"][kk] = t0 + idx
        count = max(count, t0 + 3)
        return t0

    # Base kits always processed before their `-v2`/`-v3` variants
    sorted_items = sorted(items, key=lambda x: (1 if x.get("variantOf") else 0, x["batch"], x["id"]))

    for it in sorted_items:
        sid = it["id"]
        ko = it["nameKo"]
        w, h = int(it["w"]), int(it["h"])
        im = Image.open(it["png"]).convert("RGBA")
        assert im.size == (w * T, h * T), f"{sid}: size {im.size} != {(w * T, h * T)}"
        arr = np.asarray(im)

        variant_of = it.get("variantOf")
        decal = is_decal(it)
        solids = {tuple(rc) for rc in solid_cells_for(it)}
        role = role_for(it)
        aent = anim_entries.get(sid)
        tags = semantic_tags_for(it, bool(aent))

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
                is_solid = (rx, ry) in solids
                if decal:
                    prio, pass_obj, passage = "lower", dict(PASS), "walkable"
                elif is_solid:
                    prio, pass_obj, passage = "lower", dict(SOLID), "blocked"
                else:
                    prio, pass_obj, passage = "upper", dict(PASS), "overhead"

                tid = alloc_single(f"mcul:{sid}:{rx},{ry}")
                cell_tid_map[(rx, ry)] = tid
                my_base_tids.add(tid)
                all_tids.append(tid)
                mine[tid] = (
                    Image.fromarray(cell_arr, "RGBA"),
                    pass_obj,
                    prio,
                    {
                        "label": f"{ko} ({rx + 1},{ry + 1})",
                        "description": f"{it['brief']} ({waiver_note})",
                        "role": role,
                        "passage": passage,
                        "defaultLayer": "upper",
                        "tags": [*tags, sid],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        if not variant_of:
            base_filled_by_id[sid] = filled_here
        else:
            assert variant_of in base_filled_by_id, f"{sid}: missing base {variant_of}"
            assert filled_here == base_filled_by_id[variant_of], (
                f"{sid}: violates strict fitsWhereBaseFits cell-mask lock vs {variant_of} "
                f"({filled_here} != {base_filled_by_id[variant_of]})"
            )

        # Allocate 3-frame tailTile strips for animated changingCells
        if aent and len(aent.get("tailFrames") or []) == 3:
            tail_arrs = [np.asarray(Image.open(UL_DIR / rf).convert("RGBA")) for rf in aent["tailFrames"]]
            cell_fps_lookup = aent.get("cellFps") or {}
            default_fps = float(aent.get("fps") or 3.0)
            for rx, ry in aent.get("changingCells") or []:
                rx_i, ry_i = int(rx), int(ry)
                base_tid = cell_tid_map.get((rx_i, ry_i))
                if base_tid is None:
                    continue
                tail_tid = alloc_tail3(f"mcul:{sid}:{rx_i},{ry_i}:tail3")
                is_solid = (rx_i, ry_i) in solids
                if decal:
                    prio, pass_obj, passage = "lower", dict(PASS), "walkable"
                elif is_solid:
                    prio, pass_obj, passage = "lower", dict(SOLID), "blocked"
                else:
                    prio, pass_obj, passage = "upper", dict(PASS), "overhead"

                for fi_idx, t_arr in enumerate(tail_arrs):
                    ftid = tail_tid + fi_idx
                    f_cell = t_arr[ry_i * T : (ry_i + 1) * T, rx_i * T : (rx_i + 1) * T]
                    assert int(f_cell[:, :, 3].max()) > 0, f"{sid}#f{fi_idx + 1} empty animated cell ({rx_i},{ry_i})"
                    mine[ftid] = (
                        Image.fromarray(f_cell, "RGBA"),
                        dict(pass_obj),
                        prio,
                        {
                            "label": f"{ko} ({rx_i + 1},{ry_i + 1}) #f{fi_idx + 1}",
                            "description": f"{ko} 애니메이션 프레임 {fi_idx + 1} ({waiver_note})",
                            "role": role,
                            "passage": passage,
                            "defaultLayer": "upper",
                            "tags": [*tags, "anim-tail", sid],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    all_tids.append(ftid)

                cfps = float(cell_fps_lookup.get(f"{rx_i},{ry_i}", default_fps))
                new_anim_strips.append({
                    "baseTile": base_tid,
                    "tailTile": tail_tid,
                    "frames": 4,
                    "fps": cfps,
                })

        kit_ai: dict = {
            "description": f"{ko} — {it['brief']} ({waiver_note})",
            "placementRules": (
                "바닥 위층에 밟고 지나가는 데칼로 배치한다."
                if decal
                else "인도·광장·공원 위층에 키트 단위로 배치한다(상단 통과, 하단 막힘)."
            ),
            "tags": tags,
            "role": role,
            "repeatability": "fixed",
            "layerHome": "upper",
            "themes": ["현대 도시", "가로수·공원·거리 활력"],
            "origin": "ai",
            "confidence": "high",
            "snap": "floor",
            "anchor": {"dx": w // 2, "dy": 0 if decal else h - 1},
        }
        if variant_of:
            kit_ai["variantOf"] = str(variant_of)
            kit_ai["variantScope"] = str(it.get("variantScope") or "site")

        new_kits.append({
            "id": sid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": T,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": kit_ai,
        })

    new_slots_used = count - count0
    assert len(mine) <= MAX_NEW_SLOTS and new_slots_used <= MAX_NEW_SLOTS, (
        f"Slot budget exceeded: cells_baked={len(mine)}, new_slots_used={new_slots_used} > {MAX_NEW_SLOTS}"
    )

    # Verify zero Korean name collisions with non-owned modern_city kits
    by_new = {k["id"]: k for k in new_kits}
    existing_kits = ts.get("structureKits", [])
    existing_names = {k.get("name") for k in existing_kits if k.get("id") not in by_new}
    seen_names: set[str] = set()
    for k in new_kits:
        nm = k["name"]
        assert nm not in existing_names, f"Name collision with existing modern_city kit: {nm} ({k['id']})"
        assert nm not in seen_names, f"Duplicate kit name in pack: {nm} ({k['id']})"
        seen_names.add(nm)

    updated_kits = [by_new[k["id"]] if k.get("id") in by_new else k for k in existing_kits]
    existing_ids = {k.get("id") for k in existing_kits}
    for k in new_kits:
        if k["id"] not in existing_ids:
            updated_kits.append(k)

    rows_n = math.ceil(count / cols)
    new_h = max(sheet.height, rows_n * T)
    assert new_h <= 16384, f"modern_city sheet height {new_h} exceeds 16384px WebGL2 ceiling!"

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
        t
        for t in range(prior_slots)
        if t not in mine
        and not np.array_equal(
            a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
        )
    ]
    assert not changed, f"Prior modern_city tiles mutated: {changed[:10]}"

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
        assert int(s["tailTile"]) + int(s["frames"]) - 2 < count, f"Out-of-bounds tailTile strip: {s} vs {count}"
    ts["animationStrips"] = kept_strips + new_anim_strips

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count
    sheet_meta["count"] = count
    city_pins["count"] = max(int(city_pins.get("count", 0)), count)
    ts["structureKits"] = updated_kits

    ul_group = {
        "id": "mc:urban-life-anim-36",
        "name": f"현대 도시 녹지·거리 활력 & 4프레임 모션 ({len(new_kits)}종 · 모션 {len(new_anim_strips)}칸)",
        "role": "prop",
        "defaultLayer": "upper",
        "layerHome": "upper",
        "tileIds": sorted(set(all_tids)),
        "description": f"{meta['nameKo']} ({waiver_note})",
        "placementRules": "키트 단위로 인도·광장·공원 위층에 배치한다. 낱칸 분할 금지.",
        "source": "bundled-default",
        "confidence": "high",
    }
    ts["tileGroups"] = [g for g in ts.get("tileGroups", []) if g.get("id") != "mc:urban-life-anim-36"] + [ul_group]

    report = {
        "world": "modern_city",
        "dry": dry,
        "gate": {
            "bundle_open": opened,
            "owner_waiver": {"batch": batch_id, "note": waiver_note},
        },
        "kits_before": len(existing_kits),
        "kits_after": len(updated_kits),
        "kits_added": len(new_kits),
        "base_kits": sum(1 for k in new_kits if not k["ai"].get("variantOf")),
        "variants_added": sum(1 for k in new_kits if k["ai"].get("variantOf")),
        "animation_strips_added": len(new_anim_strips),
        "tiles_before": count0,
        "tiles_after": count,
        "new_tile_slots": count - count0,
        "cells_baked": len(mine),
        "sheet_size_before": list(sheet.size),
        "sheet_size_after": list(out_sheet.size),
        "prior_tiles_changed": len(changed),
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False, indent=2))
        return

    out_sheet.save(SHEET_PNG, optimize=True)
    SHEET_JSON.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    CITY_PINS_JSON.write_text(json.dumps(city_pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    BAKED_PINS_JSON.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    BAKE_REPORT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED modern_city urban-life OK:", json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: bake_modern_urban_life_anim.py <pack|manifest|gate|bake> [--batch ID] [--dry]"
        )
    cmd = sys.argv[1]
    batch_id = DEFAULT_BATCH_ID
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
        raise SystemExit(f"Unknown subcommand: {cmd}")
