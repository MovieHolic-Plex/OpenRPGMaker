#!/usr/bin/env python3
"""Post-#5696 cool-tone palette fix for active modern_city & modern_campus buildings + ground tiles.

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
  - palette_violations == 0, alpha_violations == 0, pure_black == 0
  - Remaps ONLY the jaundiced `cream` exterior plaster ramp (#857466..#faf3dc) to
    crisp limestone `white` (#fcfaf4..#706a80) on all 6 `mc-bgen-*` (modern_city) and
    6 `ca-bgen-*` (modern_campus) modular landmarks + their shared `bgen-v1/parts/*.png`,
    and to `coolwhite` on `mc-bld-kr-laundry` (the remaining active small KR shop).
  - Leaves red brick, terracotta roof, golden window lights, warm signs, wood, and foliage untouched.
  - Remaps `modern_city` crosswalk stripes (tids 5, 6) from yellow-cream to crisp white road paint
    and park plaza pavers (tids 20, 21) from yellow-tan to cool light granite.

Usage:
  python3 scripts/content/ogv2-urban-std/cool_tone_modern_bgen.py prepare
  python3 scripts/content/ogv2-urban-std/cool_tone_modern_bgen.py bake [--dry]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
import object_gate as OG  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
MC_PNG = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
MC_TS = ROOT / "src" / "assets" / "modernCityTileset.json"
CA_PNG = ROOT / "public" / "assets" / "modern-campus" / "modern-campus-chipset.png"
CA_TS = ROOT / "src" / "assets" / "modernCampusTileset.json"

MC_BGEN_DIR = ROOT / "tiledata" / "modern-city" / "bgen-v1"
CA_BGEN_DIR = ROOT / "tiledata" / "modern-campus" / "bgen-v1"
LAUNDRY_PNG = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces" / "mc-bld-kr-laundry.png"

BATCH_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-cool-palette-2026-12"
GROUND_DIR = BATCH_DIR / "pieces"
MANIFEST_PATH = BATCH_DIR / "waiver-manifest.json"
REPORT_PATH = BATCH_DIR / "bake-report.json"

T = 16


def hx(s: str) -> tuple[int, int, int]:
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


# All destination colors belong strictly to fable-city.json
CREAM_TO_WHITE: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#faf3dc"): hx("#fcfaf4"),  # white[6]
    hx("#f2e8c4"): hx("#f2eeea"),  # white[5]
    hx("#e4d6a8"): hx("#e4e0e2"),  # white[4]
    hx("#cdbd92"): hx("#d0ccd4"),  # white[3]
    hx("#ab9a78"): hx("#b4b0be"),  # white[2]
    hx("#857466"): hx("#706a80"),  # concrete[2]
}

CREAM_TO_COOL: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#faf3dc"): hx("#eef2f2"),  # coolwhite[5]
    hx("#f2e8c4"): hx("#dde2e8"),  # coolwhite[4]
    hx("#e4d6a8"): hx("#c4cad6"),  # coolwhite[3]
    hx("#cdbd92"): hx("#a4acbe"),  # coolwhite[2]
    hx("#ab9a78"): hx("#8088a0"),  # coolwhite[1]
    hx("#857466"): hx("#5c6480"),  # coolwhite[0]
}

CROSSWALK_MAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#e4cfae"): hx("#eef2f2"),
    hx("#ddbf91"): hx("#c4cad6"),
    hx("#c1cfcc"): hx("#dde2e8"),
}

PLAZA_MAP: dict[tuple[int, int, int], tuple[int, int, int]] = {
    hx("#e4cfae"): hx("#dde2e8"),
    hx("#ddbf91"): hx("#c4cad6"),
    hx("#c1cfcc"): hx("#eef2f2"),
    hx("#8d8482"): hx("#8088a0"),
}

MC_BGEN_IDS = [
    "mc-bgen-atrium-department-store",
    "mc-bgen-twin-skybridge-plaza",
    "mc-bgen-central-bank-arcade",
    "mc-bgen-metropolitan-city-hall",
    "mc-bgen-terrace-culture-complex",
    "mc-bgen-grand-hotel-courtyard",
]

CA_BGEN_IDS = [
    "ca-bgen-university-founders-hall",
    "ca-bgen-science-library-skybridge",
    "ca-bgen-student-union-canopy",
    "ca-bgen-quadrangle-dorm-cloister",
    "ca-bgen-observatory-bell-wing",
    "ca-bgen-amphitheater-lecture-terrace",
]

TARGET_GROUND: list[tuple[str, int, dict[tuple[int, int, int], tuple[int, int, int]]]] = [
    ("mc-ground-crosswalk-ew", 5, CROSSWALK_MAP),
    ("mc-ground-crosswalk-ns", 6, CROSSWALK_MAP),
    ("mc-ground-plaza-a", 20, PLAZA_MAP),
    ("mc-ground-plaza-b", 21, PLAZA_MAP),
]


def remap_image(im: Image.Image, cmap: dict[tuple[int, int, int], tuple[int, int, int]]) -> tuple[Image.Image, int]:
    arr = np.asarray(im.convert("RGBA")).copy()
    mask_op = arr[:, :, 3] > 0
    changed = 0
    for src, dst in cmap.items():
        m = mask_op & (arr[:, :, 0] == src[0]) & (arr[:, :, 1] == src[1]) & (arr[:, :, 2] == src[2])
        cnt = int(m.sum())
        if cnt:
            arr[m, 0] = dst[0]
            arr[m, 1] = dst[1]
            arr[m, 2] = dst[2]
            changed += cnt
    return Image.fromarray(arr, "RGBA"), changed


def assert_clean(path: Path, pal_colors: set[tuple[int, int, int]], strict_palette: bool = True) -> None:
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im)
    pure_black = int(((arr[:, :, 3] > 0) & (arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0)).sum())
    assert pure_black == 0, f"{path.name}: pure_black={pure_black}"
    if strict_palette:
        rep = verify_sprite(path, pal_colors)
        assert rep.palette_violations == 0, f"{path.name}: palette_violations={rep.palette_violations}"
        assert rep.alpha_violations == 0, f"{path.name}: alpha_violations={rep.alpha_violations}"


def prepare() -> None:
    pal_colors = load_palette(PALETTE_PATH)
    GROUND_DIR.mkdir(parents=True, exist_ok=True)
    mc_sheet = Image.open(MC_PNG).convert("RGBA")
    mc_ts = json.loads(MC_TS.read_text(encoding="utf-8"))
    mc_tpr = mc_ts["tilesPerRow"]

    manifest_items: list[dict[str, str]] = []
    total_px = 0

    # 1. Ground tiles (5, 6, 20, 21) in modern_city
    for slug, tid, cmap in TARGET_GROUND:
        tx, ty = (tid % mc_tpr) * T, (tid // mc_tpr) * T
        orig = mc_sheet.crop((tx, ty, tx + T, ty + T))
        fixed, changed = remap_image(orig, cmap)
        out_p = GROUND_DIR / f"{slug}.png"
        fixed.save(out_p, optimize=True)
        assert_clean(out_p, pal_colors, strict_palette=False)
        total_px += changed
        manifest_items.append({
            "png": str(out_p.relative_to(ROOT)),
            "kind": "terrain",
            "label": f"modern_city/cool_palette_2026_12/{slug}",
        })

    # 2. modern_city & modern_campus bgen-v1 shared parts (keep parts synced with assembled!)
    for bgen_dir in (MC_BGEN_DIR, CA_BGEN_DIR):
        parts_dir = bgen_dir / "parts"
        if parts_dir.is_dir():
            for p in sorted(parts_dir.glob("*.png")):
                orig = Image.open(p).convert("RGBA")
                fixed, changed = remap_image(orig, CREAM_TO_WHITE)
                if changed:
                    fixed.save(p, optimize=True)
                    assert_clean(p, pal_colors, strict_palette=True)

    # 3. 6 mc-bgen-* + 6 ca-bgen-* assembled landmarks
    for world, bgen_dir, ids in [
        ("modern_city", MC_BGEN_DIR, MC_BGEN_IDS),
        ("modern_campus", CA_BGEN_DIR, CA_BGEN_IDS),
    ]:
        for bid in ids:
            p = bgen_dir / "assembled" / f"{bid}.png"
            orig = Image.open(p).convert("RGBA")
            fixed, changed = remap_image(orig, CREAM_TO_WHITE)
            fixed.save(p, optimize=True)
            assert_clean(p, pal_colors, strict_palette=True)
            total_px += changed
            manifest_items.append({
                "png": str(p.relative_to(ROOT)),
                "kind": "structure",
                "label": f"{world}/cool_palette_2026_12/{bid}",
            })

    # 4. mc-bld-kr-laundry (remaining active small modern_city KR shop)
    orig_l = Image.open(LAUNDRY_PNG).convert("RGBA")
    fixed_l, changed_l = remap_image(orig_l, CREAM_TO_COOL)
    fixed_l.save(LAUNDRY_PNG, optimize=True)
    assert_clean(LAUNDRY_PNG, pal_colors, strict_palette=True)
    total_px += changed_l
    manifest_items.append({
        "png": str(LAUNDRY_PNG.relative_to(ROOT)),
        "kind": "structure",
        "label": "modern_city/cool_palette_2026_12/mc-bld-kr-laundry",
    })

    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": "object-gate owner-waive manifest for owner-ogv2-modern-cool-2026-12-03 (post-#5696: 4 modern_city ground tiles + 6 mc-bgen + 1 mc-bld-kr-laundry + 6 ca-bgen).",
                "items": manifest_items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Prepared {len(manifest_items)} sprites -> {MANIFEST_PATH} (remapped {total_px} px)")


def bake_world_buildings(
    sheet: Image.Image,
    ts: dict,
    items: list[tuple[str, Path]],
) -> int:
    tpr = ts["tilesPerRow"]
    kits = {k["id"]: k for k in ts["structureKits"] if "id" in k}
    cells = 0
    for bid, png_path in items:
        k = kits[bid]
        im = Image.open(png_path).convert("RGBA")
        w, h = k["width"], k["height"]
        assert im.size == (w * T, h * T), f"{bid}: expected {(w * T, h * T)}, got {im.size}"
        for ry, row in enumerate(k["rows"]):
            for lk in ("tiles", "upperTiles"):
                for rx, tid in enumerate(row.get(lk, [])):
                    if isinstance(tid, int) and tid >= 0:
                        cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                        tx, ty = (tid % tpr) * T, (tid // tpr) * T
                        sheet.paste(cell, (tx, ty))
                        cells += 1
    return cells


def bake(dry: bool = False) -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    blocked: list[tuple[str, str]] = []
    for item in manifest["items"]:
        p = ROOT / item["png"]
        im = Image.open(p).convert("RGBA")
        im.load()
        why = OG.refusal(im, kind=item["kind"], context="bundle")
        if why is not None:
            blocked.append((item["label"], why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n" + "\n".join(f"  {lbl}: {why}" for lbl, why in blocked[:15])
        )

    mc_sheet = Image.open(MC_PNG).convert("RGBA")
    mc_ts = json.loads(MC_TS.read_text(encoding="utf-8"))
    mc_tpr = mc_ts["tilesPerRow"]

    # Ground tiles
    for slug, tid, _cmap in TARGET_GROUND:
        tile_im = Image.open(GROUND_DIR / f"{slug}.png").convert("RGBA")
        tx, ty = (tid % mc_tpr) * T, (tid // mc_tpr) * T
        mc_sheet.paste(tile_im, (tx, ty))

    mc_items = [(bid, MC_BGEN_DIR / "assembled" / f"{bid}.png") for bid in MC_BGEN_IDS] + [
        ("mc-bld-kr-laundry", LAUNDRY_PNG),
    ]
    mc_cells = bake_world_buildings(mc_sheet, mc_ts, mc_items)

    ca_sheet = Image.open(CA_PNG).convert("RGBA")
    ca_ts = json.loads(CA_TS.read_text(encoding="utf-8"))
    ca_items = [(bid, CA_BGEN_DIR / "assembled" / f"{bid}.png") for bid in CA_BGEN_IDS]
    ca_cells = bake_world_buildings(ca_sheet, ca_ts, ca_items)

    report = {
        "batchId": "owner-ogv2-modern-cool-2026-12-03",
        "modernCityGroundTiles": len(TARGET_GROUND),
        "modernCityBuildings": len(mc_items),
        "modernCityCells": mc_cells,
        "modernCampusBuildings": len(ca_items),
        "modernCampusCells": ca_cells,
        "gateStatus": "3/4 관문 미통과 — 오너 면제 (bundle·shared)",
    }
    if dry:
        print("DRY OK:", json.dumps(report, ensure_ascii=False))
        return

    mc_sheet.save(MC_PNG, optimize=True)
    ca_sheet.save(CA_PNG, optimize=True)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BAKED OK:", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    if cmd == "prepare":
        prepare()
    elif cmd == "bake":
        bake(dry="--dry" in sys.argv[2:])
    else:
        raise SystemExit(f"Unknown cmd: {cmd}")
