#!/usr/bin/env python3
"""Bake Beodeul City v5 — 50 Worldbuilding Buildings, Biome Trees, Caves, Bridges,
Modular Ruin/Palisade Enclosures & 『변경 용병과 잿빛 마녀』·『천년여정』·『괴물사냥꾼』 Signature Kits
into `public/assets/beodeul-city/beodeul-city-chipset.png` and `src/assets/beodeulCityTileset.json`.

Allocates deterministically across the empty pixel-transparent ranges inside `61,824`:
  1) `[44,792 .. 46,463]` (1,672 slots — unused tail of v4 block before ref-buildings `46,464`)
  2) `[36,192 .. 38,271]` (2,080 row-aligned slots — unused gap before v4 `38,272`)
  3) `[60,416 .. 60,799]` (384 row-aligned emergency overflow slots)
keeping `sheet.count = 61,824` unchanged and shifting ZERO existing tiles!
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))

import object_gate as OG  # noqa: E402
import rtp_check  # noqa: E402

T = 16
COLS = 128

# Contiguous empty slot pool owned exclusively by v5 (`44,792 .. 46,463` = 1,672 slots)
OWNED_RANGES: list[tuple[int, int]] = [
    (44800, 46464),  # 1,664 row-aligned slots (rows 350..362)
]
INITIAL_SPARE_SINGLES: list[int] = list(range(44792, 44800))

WAIVER_ID = "owner-ogv2-beodeul-v5-worlds-2026-12-01"
GATE_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v5"
KIT_FRAMES_DIR = BUNDLE_DIR / "kit_frames"
KIT_MANIFEST_PATH = BUNDLE_DIR / "kits_manifest.json"
PINS_PATH = BUNDLE_DIR / "pins.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"

OPEN_PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID_PASS = {"up": False, "down": False, "left": False, "right": False}


def _all_owned_slots() -> set[int]:
    out = set(INITIAL_SPARE_SINGLES)
    for lo, hi in OWNED_RANGES:
        out.update(range(lo, hi))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--reset-pins", action="store_true")
    args = ap.parse_args()

    kits_manifest = json.loads(KIT_MANIFEST_PATH.read_text(encoding="utf-8"))["kits"]
    for k in kits_manifest:
        kid = k["kit_id"]
        nf = int(k["frames"])
        g_kind = "structure" if (k["width"] >= 3 and k["height"] >= 3) else "other"
        if nf == 1:
            OG.require_pass(str(KIT_FRAMES_DIR / f"{kid}.png"), kind=g_kind, context="bundle", label=f"beodeul_city/v5/kits/{kid}")
        else:
            for f in range(nf):
                OG.require_pass(str(KIT_FRAMES_DIR / f"{kid}-f{f}.png"), kind=g_kind, context="bundle", label=f"beodeul_city/v5/kits/{kid}-f{f}")

    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    owned_set = _all_owned_slots()
    foreign = [
        n for n in sorted(owned_set)
        if ts["tileMeta"][n].get("label")
        and ts["tileMeta"][n].get("label") not in ("", "빈 칸")
        and not str(ts["tileMeta"][n].get("label")).startswith("버들항 v5")
    ]
    if foreign:
        raise RuntimeError(f"v5 owned slot {foreign[0]} contains foreign tile: {ts['tileMeta'][foreign[0]]}")

    if args.reset_pins and PINS_PATH.is_file():
        PINS_PATH.unlink()

    pins: dict[str, int] = json.loads(PINS_PATH.read_text(encoding="utf-8"))["cells"] if PINS_PATH.is_file() else {}
    used_slots: set[int] = set()
    # Mark already-pinned strips/singles if not reset
    for k in kits_manifest:
        kid = k["kit_id"]
        nf = int(k["frames"])
        for cy in range(int(k["height"])):
            for cx in range(int(k["width"])):
                pk = f"bdv5:kit:{kid}:{cx},{cy}"
                if pk in pins:
                    used_slots.add(pins[pk])

    pool_idx = 0
    cur_ptr = OWNED_RANGES[0][0]
    spare_singles: list[int] = [s for s in INITIAL_SPARE_SINGLES if s not in used_slots]

    def _advance_strip(length: int) -> int:
        nonlocal pool_idx, cur_ptr
        while pool_idx < len(OWNED_RANGES):
            lo, hi = OWNED_RANGES[pool_idx]
            if cur_ptr < lo:
                cur_ptr = lo
            # Ensure single-row alignment
            if (cur_ptr % COLS) + length > COLS:
                next_row = ((cur_ptr // COLS) + 1) * COLS
                for s in range(cur_ptr, min(next_row, hi)):
                    if s not in used_slots:
                        spare_singles.append(s)
                cur_ptr = next_row
            if cur_ptr + length <= hi:
                base = cur_ptr
                cur_ptr += length
                return base
            # Move remainder of current range into spare_singles and advance pool
            for s in range(cur_ptr, hi):
                if s not in used_slots:
                    spare_singles.append(s)
            pool_idx += 1
            if pool_idx < len(OWNED_RANGES):
                cur_ptr = OWNED_RANGES[pool_idx][0]
        raise RuntimeError("Exhausted all v5 owned slot pools!")

    writes: dict[int, Image.Image] = {}
    meta_writes: dict[int, tuple[dict, bool, str]] = {}
    anim_strips: list[dict] = []

    def alloc_single(key: str, im: Image.Image, label: str, desc: str, tags: list[str], *, role: str, solid: bool, prio: str, layer_home: str) -> int:
        if key in pins:
            tid = pins[key]
        elif spare_singles:
            tid = spare_singles.pop(0)
            pins[key] = tid
        else:
            tid = _advance_strip(1)
            pins[key] = tid
        writes[tid] = im
        meta_writes[tid] = (
            {
                "label": f"버들항 v5 · {label}",
                "description": f"{desc} ({GATE_NOTE})",
                "role": role,
                "passage": "blocked" if solid else ("upper" if prio == "upper" else "passable"),
                "defaultLayer": layer_home,
                "tags": tags,
            },
            solid,
            prio,
        )
        return tid

    def alloc_strip(key: str, frames: list[Image.Image], fps: int, label: str, desc: str, tags: list[str], *, role: str, solid: bool, prio: str, layer_home: str) -> int:
        nf = len(frames)
        if key in pins:
            base = pins[key]
        else:
            base = _advance_strip(nf)
            pins[key] = base
        assert base // COLS == (base + nf - 1) // COLS, f"Strip {key} wraps row!"
        for i, fim in enumerate(frames):
            tid = base + i
            writes[tid] = fim
            meta_writes[tid] = (
                {
                    "label": f"버들항 v5 · {label}" if i == 0 else f"버들항 v5 · {label} (장면 {i+1}/{nf})",
                    "description": f"{desc} ({nf}프레임 @ {fps}fps). ({GATE_NOTE})",
                    "role": role,
                    "passage": "blocked" if solid else ("upper" if prio == "upper" else "passable"),
                    "defaultLayer": layer_home,
                    "tags": tags if i == 0 else ["애니프레임", *tags],
                },
                solid,
                prio,
            )
        anim_strips.append({"baseTile": base, "frames": nf, "fps": fps})
        return base

    built_kits: list[dict] = []
    for k in kits_manifest:
        kid = k["kit_id"]
        w, h = int(k["width"]), int(k["height"])
        nf = int(k["frames"])
        fps = int(k["fps"])
        passable_set = {(int(p[0]), int(p[1])) for p in k["passable_cells"]}
        star_set = {(int(p[0]), int(p[1])) for p in k["star_cells"]}
        lower_set = {(int(p[0]), int(p[1])) for p in k["lower_cells"]}
        entrances = k.get("entrances", [])

        if nf == 1:
            frame_imgs = [Image.open(KIT_FRAMES_DIR / f"{kid}.png").convert("RGBA")]
        else:
            frame_imgs = [Image.open(KIT_FRAMES_DIR / f"{kid}-f{f}.png").convert("RGBA") for f in range(nf)]

        rows_out = []
        blocked_coords: list[str] = []
        for cy in range(h):
            row_lower: list[int] = []
            row_upper: list[int] = []
            for cx in range(w):
                crops = [fim.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T)) for fim in frame_imgs]
                if all(max(px[3] for px in cim.getdata()) == 0 for cim in crops):
                    row_lower.append(-1)
                    row_upper.append(-1)
                    continue

                in_lower = (cx, cy) in lower_set
                is_star = (cx, cy) in star_set
                is_passable = is_star or ((cx, cy) in passable_set)
                solid = not is_passable
                prio = "upper" if is_star else "lower"
                layer_home = "lower" if in_lower else "upper"
                cell_role = "floor" if (in_lower and is_passable) else ("building" if entrances else "prop")
                if solid:
                    blocked_coords.append(f"({cx},{cy})")

                cell_tags = list(k["tags"])
                first_bytes = crops[0].tobytes()
                if nf == 1 or all(cim.tobytes() == first_bytes for cim in crops[1:]):
                    tid = alloc_single(
                        f"bdv5:kit:{kid}:{cx},{cy}",
                        crops[0],
                        f"{k['short_label']} ({cx+1},{cy+1})",
                        k["description"],
                        cell_tags,
                        role=cell_role,
                        solid=solid,
                        prio=prio,
                        layer_home=layer_home,
                    )
                else:
                    tid = alloc_strip(
                        f"bdv5:kit:{kid}:{cx},{cy}",
                        crops,
                        fps,
                        f"{k['short_label']} ({cx+1},{cy+1})",
                        k["description"],
                        cell_tags,
                        role=cell_role,
                        solid=solid,
                        prio=prio,
                        layer_home=layer_home,
                    )

                if in_lower:
                    row_lower.append(tid)
                    row_upper.append(-1)
                else:
                    row_lower.append(-1)
                    row_upper.append(tid)
            rows_out.append({"tiles": row_lower, "upperTiles": row_upper})

        surface = k["surface"]
        if surface == "water":
            p_rule = "물가에 걸쳐 말뚝 줄이 물 위에 오도록 놓는다."
        elif surface == "bridge":
            p_rule = "다리는 물을 건너야 한다 — 다리 상판의 절반 이상이 물 위여야 한다."
        elif entrances:
            e0 = entrances[0]
            p_rule = f"지상 뭍 위에 놓는 출입 가능 건물·소굴이다(입구 ({e0['dx']},{e0['dy']}) 앞 칸을 비워 둔다)."
        else:
            p_rule = "지상·바닥 위에 놓는다(stamp_object 또는 에디터 기물 스탬프)."

        blk_txt = f"막힌 칸 {' '.join(blocked_coords)}" if blocked_coords else "전 칸 통행 가능"
        kit_obj: dict = {
            "id": kid,
            "name": k["ko_name"],
            "kind": "building" if entrances else "section",
            "width": w,
            "height": h,
            "tileSize": 16,
            "learnedFrom": "pack-preset",
            "rows": rows_out,
            "ai": {
                "role": "building" if entrances else "prop",
                "repeatability": "fixed",
                "layerHome": "mixed" if lower_set else "upper",
                "tags": k["tags"],
                "themes": k["themes"],
                "description": f"{k['description']} — {blk_txt}. {GATE_NOTE}",
                "placementRules": p_rule,
            },
        }
        if entrances:
            kit_obj["parts"] = [
                {
                    "id": str(e["id"]),
                    "kind": "entrance",
                    "dx": int(e["dx"]),
                    "dy": int(e["dy"]),
                    "w": int(e.get("w", 1)),
                    "h": int(e.get("h", 1)),
                }
                for e in entrances
            ]
        built_kits.append(kit_obj)

    print(
        f"[bake-v5] Total written slot cells={len(writes)} / {len(owned_set)} available; "
        f"animStrips={len(anim_strips)}; kits={len(built_kits)}"
    )
    if args.dry:
        return

    sheet_im = Image.open(SHEET_PNG).convert("RGBA")
    blank_tile = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for tid in sorted(owned_set):
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(blank_tile, (rx * T, ry * T))
        ts["passability"][tid] = dict(OPEN_PASS)
        ts["priority"][tid] = "lower"
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = {"label": "빈 칸", "description": "", "role": "empty", "passage": "passable", "defaultLayer": "lower", "tags": []}

    for tid, cim in writes.items():
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(cim, (rx * T, ry * T))

    for tid, (mobj, solid, prio) in meta_writes.items():
        ts["passability"][tid] = dict(SOLID_PASS if solid else OPEN_PASS)
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    kept_strips = [s for s in ts.get("animationStrips", []) if s["baseTile"] not in owned_set]
    ts["animationStrips"] = kept_strips + anim_strips

    kept_kits = [k for k in ts.get("structureKits", []) if not str(k.get("id", "")).startswith("bd-v5-")]
    ts["structureKits"] = kept_kits + built_kits

    orig_sheet_bytes = SHEET_PNG.read_bytes()
    try:
        sheet_im.save(SHEET_PNG, optimize=True)
        rtp_check.require_credit(SHEET_PNG)
    except Exception:
        SHEET_PNG.write_bytes(orig_sheet_bytes)
        raise

    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PINS_PATH.write_text(
        json.dumps({"version": 1, "ownedPools": OWNED_RANGES, "cells": dict(sorted(pins.items(), key=lambda kv: kv[1]))}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"BAKED {len(built_kits)} v5 kits ({len(writes)} total slots) -> {SHEET_PNG.relative_to(ROOT)} ({GATE_NOTE})")


if __name__ == "__main__":
    main()
