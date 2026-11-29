#!/usr/bin/env python3
"""Fallen Star (chrono-bell) P0 36종 atlas_biome_interior object-gen-v2 append-only 굽기.

동작 방식 (modern-city-int/bake_ogv2_wave2.py A-track 과 동일):
  - 기존 시트 칸 (< count0) 화소 변경 0개 (strict append-only, 기존 저장본 100% 호환)
  - 36종 Carbon Medium 1× PNG 를 시트 끝 새 슬롯으로 할당 (원래 각 (rx, dy) 셀의 passability/priority/layer 100% 보존)
  - src/assets/handInteriorSpec.json 의 objects[oid].cells 포인터 및
    src/assets/atlasBiomeInteriorTileset.json 의 structureKits (hand-interior:<oid>) 포인터 교체
  - public/assets/atlas-interior/interior-chipset.png · src/assets/atlasBiomeInteriorSheet.json 갱신
  - tiledata/atlas-biome-interior/ogv2-fallen-p0/spec.json (object-gen-v2 pack 용) 생성

사용법:
  python3 scripts/content/hand-interior/bake_ogv2_fallen_p0.py spec
  python3 scripts/content/hand-interior/bake_ogv2_fallen_p0.py manifest
  python3 scripts/content/hand-interior/bake_ogv2_fallen_p0.py gate
  python3 scripts/content/hand-interior/bake_ogv2_fallen_p0.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
import numpy as np  # noqa: E402
import object_gate as OG  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "atlas-biome-interior" / "ogv2-fallen-p0"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

PNG_PATH = ROOT / "public" / "assets" / "atlas-interior" / "interior-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "atlasBiomeInteriorTileset.json"
SH_PATH = ROOT / "src" / "assets" / "atlasBiomeInteriorSheet.json"
RS_PATH = ROOT / "src" / "assets" / "handInteriorSpec.json"

WAIVER_BATCH_ID = "owner-ogv2-fallen-p0-2026-11-29"
T = 16

# (hand-interior oid, piece id without .png, gate_kind, w_tiles, h_tiles)
ITEMS: list[tuple[str, str, str, int, int]] = [
    # W1: 수납·통·상자
    ("barrel", "fs-p0-barrel", "container", 1, 1),
    ("quench barrel", "fs-p0-quench-barrel", "container", 1, 1),
    ("crate", "fs-p0-crate", "container", 1, 1),
    ("chest", "fs-p0-chest", "container", 1, 1),
    ("cupboard", "fs-p0-cupboard", "tall_furniture", 1, 2),
    ("apothecary drawers", "fs-p0-apothecary-drawers", "tall_furniture", 1, 2),
    # W2: 의자·스툴·안락의자
    ("stool", "fs-p0-stool", "low_furniture", 1, 1),
    ("chair N", "fs-p0-chair-n", "low_furniture", 1, 1),
    ("chair S", "fs-p0-chair-s", "low_furniture", 1, 1),
    ("chair W", "fs-p0-chair-w", "low_furniture", 1, 1),
    ("chair E", "fs-p0-chair-e", "low_furniture", 1, 1),
    ("armchair", "fs-p0-armchair", "low_furniture", 1, 1),
    # W3: 벤치·소파·침대
    ("bench 2", "fs-p0-bench-2", "low_furniture", 2, 1),
    ("bench 3", "fs-p0-bench-3", "low_furniture", 3, 1),
    ("sofa", "fs-p0-sofa", "low_furniture", 2, 1),
    ("child bed", "fs-p0-child-bed", "low_furniture", 1, 2),
    ("bed blue", "fs-p0-bed-blue", "low_furniture", 1, 3),
    ("bed green", "fs-p0-bed-green", "low_furniture", 1, 3),
    # W4: 대형 가구·책장·시계·2층침대
    ("bed red", "fs-p0-bed-red", "low_furniture", 1, 3),
    ("bunk bed", "fs-p0-bunk-bed", "tall_furniture", 2, 3),
    ("bookshelf 3w", "fs-p0-bookshelf-3w", "tall_furniture", 3, 3),
    ("wardrobe", "fs-p0-wardrobe", "tall_furniture", 1, 2),
    ("dresser", "fs-p0-dresser", "low_furniture", 2, 2),
    ("clock", "fs-p0-clock", "tall_furniture", 1, 2),
    # W5: 카운터·성경대·작업대
    ("lectern", "fs-p0-lectern", "tall_furniture", 1, 2),
    ("counter 3x1", "fs-p0-counter-3x1", "low_furniture", 3, 2),
    ("counter 4x1", "fs-p0-counter-4x1", "low_furniture", 4, 2),
    ("work 2x1", "fs-p0-work-2x1", "low_furniture", 2, 1),
    ("work 3x1", "fs-p0-work-3x1", "low_furniture", 3, 1),
    ("work 3x2", "fs-p0-work-3x2", "low_furniture", 3, 2),
    # W6: 식탁·책상
    ("dining 1x1", "fs-p0-dining-1x1", "low_furniture", 1, 1),
    ("dining 2x1", "fs-p0-dining-2x1", "low_furniture", 2, 1),
    ("dining 3x1", "fs-p0-dining-3x1", "low_furniture", 3, 1),
    ("desk 2x1", "fs-p0-desk-2x1", "low_furniture", 2, 1),
    ("desk 3x1", "fs-p0-desk-3x1", "low_furniture", 3, 1),
    ("desk 3x2", "fs-p0-desk-3x2", "low_furniture", 3, 2),
]


def check_pixels(im: Image.Image, label: str, w: int, h: int) -> None:
    assert im.size == (w * T, h * T), f"{label}: size {im.size} != {(w * T, h * T)}"
    arr = np.asarray(im.convert("RGBA"))
    semi = int(((arr[:, :, 3] > 0) & (arr[:, :, 3] < 255)).sum())
    assert semi == 0, f"{label}: {semi} semi-transparent pixels"
    blk = int(((arr[:, :, 3] == 255) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
    assert blk == 0, f"{label}: {blk} pure #000000 pixels"


def write_spec() -> None:
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    spec_items = []
    for oid, pid, _gk, w, h in ITEMS:
        orig = rs["objects"][oid]
        ys = [c[1] for c in orig["cells"]]
        top = min(ys)
        block = []
        for c in orig["cells"]:
            rx, dy, tid, _layer = c
            ry = dy - top
            if 0 <= tid < len(ts["passability"]):
                p = ts["passability"][tid]
                if not all(p.values()):
                    block.append([rx, ry])
        if not block:
            block = [[x, h - 1] for x in range(w)]
        spec_items.append({
            "id": pid,
            "replaces": f"hand-interior:{oid}",
            "name": orig.get("ko", oid),
            "w": w,
            "h": h,
            "block": sorted(block, key=lambda b: (b[1], b[0])),
            "tags": list(orig.get("tags") or ["실내", "가구"]),
        })
    spec_obj = {
        "packId": "ogv2-fallen-p0",
        "title": "Fallen Star P0 Medieval Interior Furniture Remake (object-gen-v2 Carbon Medium)",
        "summary": "36 high-frequency medieval fantasy RPG interior furniture & container remakes for atlas_biome_interior (Fallen Star P0).",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "tags": ["fantasy", "medieval", "interior", "fallen-star", "object-gen-v2", "3/4"],
        "items": spec_items,
    }
    SPEC_PATH.write_text(json.dumps(spec_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(spec_items)} items -> {SPEC_PATH}")


def write_manifest() -> None:
    m_items = []
    for oid, pid, gk, w, h in ITEMS:
        png_rel = f"tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces/{pid}.png"
        p = ROOT / png_rel
        assert p.exists(), f"Missing {p}"
        im = Image.open(p).convert("RGBA")
        check_pixels(im, pid, w, h)
        m_items.append({"png": png_rel, "kind": gk, "label": f"atlas_biome_interior/hand-interior:{oid}"})
    MANIFEST_PATH.write_text(json.dumps({
        "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (36 Fallen Star P0 atlas_biome_interior remakes).",
        "items": m_items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(m_items)} PNGs -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]]]:
    opened, blocked = [], []
    for oid, pid, gk, w, h in ITEMS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        why = OG.refusal(im, kind=gk, context="bundle")
        label = f"atlas_biome_interior/hand-interior:{oid}"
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

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    rs = json.loads(RS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    cols = int(ts["tilesPerRow"])
    assert cols == 48, cols
    count0 = int(ts["count"])
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}
    repointed_kits: dict[str, dict] = {}

    a0 = np.asarray(sheet)

    def tile_matches(tid: int, cell_im: Image.Image) -> bool:
        py, px = (tid // cols) * T, (tid % cols) * T
        if py + T > a0.shape[0] or px + T > a0.shape[1]:
            return False
        return bool(np.array_equal(a0[py : py + T, px : px + T], np.asarray(cell_im.convert("RGBA"))))

    def alloc_slot(pin_key: str, cell_im: Image.Image, p_obj: dict, prio: str, meta_obj: dict) -> int:
        nonlocal count
        prev = own["cells"].get(pin_key)
        if prev is not None and (prev >= count0 or tile_matches(prev, cell_im)):
            tid = prev
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
        mine[tid] = (cell_im, p_obj, prio, meta_obj)
        return tid

    kit_by_id = {k["id"]: k for k in ts.get("structureKits", [])}

    for oid, pid, _gk, w, h in ITEMS:
        im = Image.open(PIECES_DIR / f"{pid}.png").convert("RGBA")
        check_pixels(im, pid, w, h)
        orig = rs["objects"][oid]
        assert int(orig["w"]) == w, (oid, orig["w"], w)
        ys = [c[1] for c in orig["cells"]]
        top = min(ys)
        bot = max(ys)
        assert (bot - top + 1) == h, (oid, top, bot, h)

        ko = orig.get("ko", oid)
        desc = orig.get("desc", ko)
        tags = list(orig.get("tags") or [])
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
                    # If original object had a cell here, preserve empty or skip
                    ups.append(-1)
                    continue
                if 0 <= old_tid < len(ts["passability"]):
                    p_obj = dict(ts["passability"][old_tid])
                    prio = ts["priority"][old_tid]
                else:
                    is_walk = (dy < 0)
                    p_obj = PASS if is_walk else SOLID
                    prio = "upper"
                solid = not all(p_obj.values())
                tid = alloc_slot(
                    f"ogv2fp0:{pid}:{rx},{ry}",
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

        rs["objects"][oid]["cells"] = new_cells

        kid = f"hand-interior:{oid}"
        existing = kit_by_id.get(kid)
        assert existing is not None, f"Missing structureKit {kid}"
        updated_kit = dict(existing)
        updated_kit["width"] = w
        updated_kit["height"] = h
        updated_kit["rows"] = krows
        repointed_kits[kid] = updated_kit

    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, rows_n * T)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))
    for tid, (cell_im, *_r) in mine.items():
        px_x, px_y = (tid % cols) * T, (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    # Strict append-only guarantee: ZERO prior tiles (< count0) mutated
    a1 = np.asarray(out_sheet)[: sheet.height]
    changed = [
        t for t in range(min(count0, (sheet.height // T) * cols))
        if not np.array_equal(
            a0[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
            a1[(t // cols) * T : (t // cols) * T + T, (t % cols) * T : (t % cols) * T + T],
        )
    ]
    assert not changed, f"atlas_biome_interior: mutated existing tiles {changed[:10]}"

    while len(ts["passability"]) < count:
        ts["passability"].append(dict(PASS))
    while len(ts["priority"]) < count:
        ts["priority"].append("lower")
    while len(ts["terrain"]) < count:
        ts["terrain"].append(0)
    while len(ts["tileMeta"]) < count:
        ts["tileMeta"].append({"label": "", "description": ""})

    for tid, (_im, p_obj, prio, m_obj) in mine.items():
        ts["passability"][tid] = p_obj
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = m_obj

    ts["count"] = count
    ts["structureKits"] = [repointed_kits.get(k["id"], k) for k in ts.get("structureKits", [])]

    summary = {
        "waiver": WAIVER_BATCH_ID,
        "tileset": "atlas_biome_interior",
        "before_count": count0,
        "after_count": count,
        "new_tiles": len(mine),
        "repointed_kits": len(repointed_kits),
        "prior_tiles_mutated": 0,
    }
    if not dry:
        out_sheet.save(PNG_PATH, optimize=True)
        TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        RS_PATH.write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        SH_PATH.write_text(f'{{"count": {count}, "tilesPerRow": {cols}}}\n', encoding="utf-8")
        OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(("DRY OK:" if dry else "BAKED FALLEN P0 OK:"), json.dumps(summary, ensure_ascii=False))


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
