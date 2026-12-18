#!/usr/bin/env python3
"""object-gen-v2 Modern City Base Vehicle Bank Overhaul Baker (191 Unified 3/4 `mc-veh-*` Kits).

Allocates dedicated pinned tile slots (`ogv2mcveh:<id>:<rx>,<ry>`) on
`public/assets/modern-city/modern-city-chipset.png` and updates the 191 `mc-veh-*`
`structureKits` in `src/assets/modernCityTileset.json` in-place while leaving legacy
raw tile IDs (`0..14757`) 100% untouched.

Usage:
  python3 scripts/content/ogv2-mc-base-vehicles/bake_mc_base_vehicles.py pack
  python3 scripts/content/ogv2-mc-base-vehicles/bake_mc_base_vehicles.py manifest
  python3 scripts/content/ogv2-mc-base-vehicles/bake_mc_base_vehicles.py gate
  python3 scripts/content/ogv2-mc-base-vehicles/bake_mc_base_vehicles.py bake [--dry]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-kr-regional-w1"))

import object_gate as OG  # noqa: E402
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

BATCH_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-mc-base-vehicles"
PIECES_DIR = BATCH_DIR / "pieces"
SPEC_PATH = BATCH_DIR / "spec.json"
DIST_DIR = BATCH_DIR / "dist-pack"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
OWN_PATH = BATCH_DIR / "baked.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PNG_PATH = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
SH_PATH = ROOT / "src" / "assets" / "modernCitySheet.json"
PINS_PATH = ROOT / "tiledata" / "modern-city" / "pins.json"

WAIVER_BATCH_ID = "owner-ogv2-mc-base-vehicles-typec-2026-12-13"
T = 16


def get_base_veh_kits() -> list[dict]:
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    kits = [k for k in ts["structureKits"] if k["id"].startswith("mc-veh-")]
    assert len(kits) == 191, f"Expected 191 mc-veh-* kits, got {len(kits)}"
    return kits


def verify_all_pieces(kits: list[dict]) -> list[tuple[dict, Path, Image.Image]]:
    allowed = load_palette(PALETTE_PATH)
    out: list[tuple[dict, Path, Image.Image]] = []
    for k in kits:
        kid = k["id"]
        w, h = k["width"], k["height"]
        p = PIECES_DIR / f"{kid}.png"
        assert p.exists(), f"Missing piece: {p}"
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        assert rep.ok, f"{kid} failed verify_sprite: {rep.errors}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (w * T, h * T), f"{kid}: expected {(w * T, h * T)}, got {im.size}"
        out.append((k, p, im))
    return out


def pack_batch() -> None:
    kits = get_base_veh_kits()
    verified = verify_all_pieces(kits)
    items = []
    for k, _p, im in verified:
        kid = k["id"]
        w, h = k["width"], k["height"]
        ko = k["name"]
        block = [
            [x, y]
            for y in range(h)
            for x in range(w)
            if im.crop((x * T, y * T, (x + 1) * T, (y + 1) * T)).getbbox()
        ]
        items.append({
            "id": kid,
            "name": ko,
            "type": "prop",
            "place": "prop",
            "w": w,
            "h": h,
            "block": block,
            "tags": ["modern-city", "prop-vehicle", "차량"],
            "words": [ko, kid],
            "description": f"{ko} ({w}×{h} 통일 3/4 시점 차량).",
        })
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    spec = {
        "packId": "ogv2-mc-base-vehicles",
        "title": "현대 도시 기본 차량 191종 통일 3/4 시점 전면 개편 (세단·정면·후면·트럭·버스·밴·구급차·소방차·경찰차·택시·스쿠터)",
        "summary": "Carbon Medium 1-pass unified 3/4 top-down replacement of all 191 mc-veh-* base kits locked to fable-city.json",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/object-gen-v2/palettes/fable-city.json",
        "piecesDir": "pieces",
        "items": items,
    }
    SPEC_PATH.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run(
        ["npm", "run", "-s", "harness", "--", "object-gen-v2", "pack", str(SPEC_PATH), "--out", str(DIST_DIR), "--tiles-per-row", "24"],
        cwd=ROOT,
        check=True,
    )
    mf_txt = (DIST_DIR / "manifest.json").read_text(encoding="utf-8")
    for blob in (DIST_DIR / "blobs").glob("*.png"):
        if blob.stem not in mf_txt:
            blob.unlink()


def write_manifest() -> None:
    kits = get_base_veh_kits()
    verified = verify_all_pieces(kits)
    seen_sha: set[str] = set()
    items = []
    for k, p, _im in verified:
        kid = k["id"]
        sha = OG.pixel_sha256(str(p))
        if sha in seen_sha:
            continue
        seen_sha.add(sha)
        items.append({
            "png": str(p.relative_to(ROOT)),
            "kind": "structure",
            "label": f"modern_city/ogv2_mc_base_veh/{kid}",
        })
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (191 unified 3/4 mc-veh-* base kits).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest ({len(items)} unique hashes across {len(verified)} kits) -> {MANIFEST_PATH}")


def check_gate() -> tuple[list[str], list[tuple[str, str]], dict[str, Image.Image]]:
    kits = get_base_veh_kits()
    verified = verify_all_pieces(kits)
    opened: list[str] = []
    blocked: list[tuple[str, str]] = []
    images: dict[str, Image.Image] = {}
    for k, p, im in verified:
        kid = k["id"]
        why = OG.refusal(str(p), kind="structure", context="bundle")
        if why is None:
            opened.append(kid)
            images[kid] = im
        else:
            blocked.append((kid, why))
    return opened, blocked, images


def bake(dry: bool = False) -> None:
    opened, blocked, gated_images = check_gate()
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n"
            + "\n".join(f"  {a}: {b}" for a, b in blocked[:15])
        )

    sheet = Image.open(PNG_PATH).convert("RGBA")
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    own = json.loads(OWN_PATH.read_text(encoding="utf-8")) if OWN_PATH.exists() else {"version": 1, "cells": {}}

    cols = ts["tilesPerRow"]
    assert cols == 48, cols
    count0 = ts["count"]
    count = max([count0] + [v + 1 for v in own["cells"].values()])

    PASS = {"up": True, "down": True, "left": True, "right": True}
    SOLID = {"up": False, "down": False, "left": False, "right": False}

    mine: dict[int, tuple[Image.Image, dict, str, dict | None]] = {}

    # Pre-group existing pins by shared tile ID and current cell RGBA bytes so that if a
    # future partial redraw changes one kit's cell while another kit sharing that tile ID
    # stays unchanged, the unchanged pixel group keeps the existing tile ID and divergent
    # groups split cleanly onto new (or matching deduplicated) tile IDs.
    current_cell_bytes: dict[str, bytes] = {}
    for orig_kit in ts["structureKits"]:
        kid = orig_kit["id"]
        if not kid.startswith("mc-veh-"):
            continue
        im = gated_images[kid]
        for ry in range(orig_kit["height"]):
            for rx in range(orig_kit["width"]):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if cell.getbbox():
                    current_cell_bytes[f"ogv2mcveh:{kid}:{rx},{ry}"] = cell.tobytes()

    pins_by_tid: dict[int, list[str]] = {}
    for pk, tid in list(own["cells"].items()):
        if pk in current_cell_bytes:
            pins_by_tid.setdefault(tid, []).append(pk)

    rgba_to_tid: dict[bytes, int] = {}
    sheet_rows = sheet.height // T
    for tid, pks in pins_by_tid.items():
        by_bytes: dict[bytes, list[str]] = {}
        for pk in pks:
            by_bytes.setdefault(current_cell_bytes[pk], []).append(pk)
        tx, ty = (tid % cols) * T, (tid // cols) * T
        sheet_bytes = (
            sheet.crop((tx, ty, tx + T, ty + T)).tobytes()
            if (tid // cols) < sheet_rows
            else None
        )
        keeper_bytes = (
            sheet_bytes
            if sheet_bytes in by_bytes
            else max(by_bytes.items(), key=lambda kv: len(kv[1]))[0]
        )
        if keeper_bytes in rgba_to_tid and rgba_to_tid[keeper_bytes] != tid:
            for pk in pks:
                own["cells"].pop(pk, None)
        else:
            rgba_to_tid[keeper_bytes] = tid
            for b_val, group_pks in by_bytes.items():
                if b_val != keeper_bytes:
                    for pk in group_pks:
                        own["cells"].pop(pk, None)

    def alloc_slot(pin_key: str, cell_im: Image.Image, label: str, desc: str, ko_name: str) -> int:
        nonlocal count
        raw_bytes = cell_im.tobytes()
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
            pins["cells"][pin_key] = tid
        elif raw_bytes in rgba_to_tid:
            tid = rgba_to_tid[raw_bytes]
            own["cells"][pin_key] = tid
            pins["cells"][pin_key] = tid
            if tid in mine:
                return tid
        else:
            tid = count
            count += 1
            own["cells"][pin_key] = tid
            pins["cells"][pin_key] = tid
        rgba_to_tid[raw_bytes] = tid
        if tid not in mine:
            mine[tid] = (
                cell_im,
                SOLID,
                "upper",
                {
                    "label": label,
                    "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                    "role": "prop",
                    "passage": "solid",
                    "defaultLayer": "upper",
                    "tags": ["modern-city", "prop-vehicle", ko_name],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                    "layerBacking": "none",
                },
            )
        return tid

    updated_kits: list[dict] = []
    replaced_cnt = 0
    for orig_kit in ts["structureKits"]:
        kid = orig_kit["id"]
        if not kid.startswith("mc-veh-"):
            updated_kits.append(orig_kit)
            continue
        w, h = orig_kit["width"], orig_kit["height"]
        orig_name = orig_kit["name"]
        im = gated_images[kid]
        krows = []
        for ry in range(h):
            ups = []
            for rx in range(w):
                pin_key = f"ogv2mcveh:{kid}:{rx},{ry}"
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not cell.getbbox():
                    ups.append(-1)
                    continue
                tid = alloc_slot(
                    pin_key,
                    cell,
                    f"{orig_name} ({rx},{ry})",
                    f"{orig_name} 통일 3/4 시점 차량",
                    orig_name,
                )
                ups.append(tid)
            krows.append({"tiles": [-1] * w, "upperTiles": ups})

        orig_ai = dict(orig_kit.get("ai") or {})
        orig_ai["description"] = f"{orig_name} ({w}×{h}칸 통일 3/4 시점 차량) — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID})."
        new_k = dict(orig_kit)
        new_k["rows"] = krows
        new_k["ai"] = orig_ai
        updated_kits.append(new_k)
        replaced_cnt += 1

    assert replaced_cnt == 191, replaced_cnt

    need_rows = math.ceil(count / cols)
    need_h = need_rows * T
    assert need_h <= 16384, f"Sheet height {need_h} exceeds 16384px WebGL2 texture limit!"
    out_sheet = Image.new("RGBA", (cols * T, max(sheet.height, need_h)), (0, 0, 0, 0))
    out_sheet.paste(sheet, (0, 0))

    for tid, (cell_im, _p, _pr, _m) in mine.items():
        tx = (tid % cols) * T
        ty = (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (tx, ty))
        out_sheet.paste(cell_im, (tx, ty), cell_im)

    while len(ts["passability"]) < count:
        ts["passability"].append(PASS)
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
    ts["structureKits"] = updated_kits

    report = {
        "gate": {
            "bundle_open": len(opened),
            "owner_waiver": {
                "batch": WAIVER_BATCH_ID,
                "note": "3/4 관문 미통과 — 오너 면제(통과가 아니다)",
                "count": len(opened),
            },
        },
        "tiles_before": count0,
        "tiles_after": count,
        "unique_tiles_written": len(mine),
        "sheet_size": list(out_sheet.size),
        "mc_veh_kits_replaced": replaced_cnt,
    }

    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    out_sheet.save(PNG_PATH, optimize=True)
    PINS_PATH.write_text(json.dumps(pins, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OWN_PATH.write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    TS_PATH.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    SH_PATH.write_text(f'{{"count": {count},"tilesPerRow": {cols}}}\n', encoding="utf-8")
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    import refs_kr_roads  # noqa: PLC0415
    refs_kr_roads.main()
    print("BAKED MC BASE VEHICLES 191 OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "manifest"
    if cmd == "pack":
        pack_batch()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "gate":
        ou, b, _ims = check_gate()
        print(f"open={len(ou)} blocked={len(b)}")
        if b:
            raise SystemExit(1)
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown command: {cmd}")
