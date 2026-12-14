#!/usr/bin/env python3
"""Assemble & bake `pojangmacha-v2` Expansion (11 new modular parts + 5 new 2-Layer compounds).

New Modular Parts (11):
  - 4 Vendor `upper` transparent overlays (1x2):
      mc-poj2-ov-bungeoppang, mc-poj2-ov-skewer, mc-poj2-ov-ramen, mc-poj2-ov-bazaar
  - 1 Courtyard Drum-Table Seating snap (2x2, lower):
      mc-poj2-seat-table
  - 6 West/East Vertical Wing parts (2x1, lower):
      mc-poj2-wing-l-top, mc-poj2-wing-l-mid, mc-poj2-wing-l-end,
      mc-poj2-wing-r-top, mc-poj2-wing-r-mid, mc-poj2-wing-r-end

New Compiled 2-Layer Modular Compounds (5, composed 100% from parts with ZERO extra pixels):
  - mc-poj2-bungeoppang-3x3  (3x3, bungeoppang & skewer corner stall)
  - mc-poj2-ramen-yatai-4x3  (4x3, late-night ramen & skewer yatai stall)
  - mc-poj2-side-wing-2x4    (2x4, vertical East-facing alley wing stall)
  - mc-poj2-lcorner-6x5      (6x5, L-shaped 'ㄱ' corner stall + drum-table courtyard)
  - mc-poj2-ualley-8x5       (8x5, U-shaped 'ㄷ' night-market alley + center drum-table)

Usage:
  python3 scripts/content/modern-campus/assemble_and_bake_poj2_exp.py assemble
  python3 scripts/content/modern-campus/assemble_and_bake_poj2_exp.py manifest
  python3 scripts/content/modern-campus/assemble_and_bake_poj2_exp.py bake
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

import object_gate as OG  # noqa: E402
from building_gen.palette import load_palette, verify_part_image  # noqa: E402

T = 16
POJ2_DIR = ROOT / "tiledata" / "modern-campus" / "pojangmacha-v2"
PARTS_DIR = POJ2_DIR / "parts"
ASSEMBLED_DIR = POJ2_DIR / "assembled"
MANIFEST_PATH = POJ2_DIR / "exp-waiver-manifest.json"
PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
PREVIEW_PATH = ROOT / ".cache" / "pojangmacha-v2-exp" / "sheet_expansion_4x.png"
WAIVER_BATCH_ID = "owner-poj2-exp-2026-12-13"

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

NEW_PARTS: list[dict[str, Any]] = [
    {"id": "mc-poj2-ov-bungeoppang", "file": "parts/mc-poj2-ov-bungeoppang.png", "name": "포장마차 붕어빵 틀·종이봉투 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "bungeoppang", "overlay"]},
    {"id": "mc-poj2-ov-skewer", "file": "parts/mc-poj2-ov-skewer.png", "name": "포장마차 닭꼬치 숯불 그릴 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "skewer", "yakitori", "overlay"]},
    {"id": "mc-poj2-ov-ramen", "file": "parts/mc-poj2-ov-ramen.png", "name": "포장마차 심야 라멘·초롱 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "ramen", "yatai", "overlay"]},
    {"id": "mc-poj2-ov-bazaar", "file": "parts/mc-poj2-ov-bazaar.png", "name": "포장마차 야시장 과일·군밤 바구니 오버레이(2L 상층)", "role": "wall_addon", "layer": "upper", "solid": False, "tags": ["korean", "pojangmacha", "market", "bazaar", "overlay"]},
    {"id": "mc-poj2-seat-table", "file": "parts/mc-poj2-seat-table.png", "name": "포장마차 야외 드럼통 원형 테이블·의자(2×2)", "role": "courtyard_prop", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "table", "drum", "seating"]},
    {"id": "mc-poj2-wing-l-top", "file": "parts/mc-poj2-wing-l-top.png", "name": "포장마차 서측 세로 날개 상단(동향 2×1)", "role": "wing_left_top", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
    {"id": "mc-poj2-wing-l-mid", "file": "parts/mc-poj2-wing-l-mid.png", "name": "포장마차 서측 세로 날개 중앙(동향 2×1)", "role": "wing_left_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
    {"id": "mc-poj2-wing-l-end", "file": "parts/mc-poj2-wing-l-end.png", "name": "포장마차 서측 세로 날개 하단(동향 2×1)", "role": "wing_left_end", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
    {"id": "mc-poj2-wing-r-top", "file": "parts/mc-poj2-wing-r-top.png", "name": "포장마차 동측 세로 날개 상단(서향 2×1)", "role": "wing_right_top", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
    {"id": "mc-poj2-wing-r-mid", "file": "parts/mc-poj2-wing-r-mid.png", "name": "포장마차 동측 세로 날개 중앙(서향 2×1)", "role": "wing_right_mid", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
    {"id": "mc-poj2-wing-r-end", "file": "parts/mc-poj2-wing-r-end.png", "name": "포장마차 동측 세로 날개 하단(서향 2×1)", "role": "wing_right_end", "layer": "lower", "solid": True, "tags": ["korean", "pojangmacha", "wing", "modular"]},
]

NEW_COMPOUNDS: list[dict[str, Any]] = [
    {
        "id": "mc-poj2-bungeoppang-3x3",
        "slug": "bungeoppang-3x3",
        "w": 3,
        "h": 3,
        "name": "한국 2-Layer 붕어빵·꼬치 포장마차(3×3)",
        "desc": "building-gen-v2 조립형 3×3 붕어빵·닭꼬치 포장마차",
        "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
        "tier": "small",
        "lower_ops": [
            ("mc-poj2-roof-l", 0, 0), ("mc-poj2-roof-mA", 1, 0), ("mc-poj2-roof-r", 2, 0),
            ("mc-poj2-bay-l", 0, 1), ("mc-poj2-bay-mA", 1, 1), ("mc-poj2-bay-r", 2, 1),
        ],
        "upper_ops": [
            ("mc-poj2-ov-bungeoppang", 1, 1), ("mc-poj2-ov-crate", 2, 1),
        ],
    },
    {
        "id": "mc-poj2-ramen-yatai-4x3",
        "slug": "ramen-yatai-4x3",
        "w": 4,
        "h": 3,
        "name": "한국 2-Layer 심야 라멘·야타이 포장마차(4×3)",
        "desc": "building-gen-v2 조립형 4×3 심야 라멘·꼬치 야타이",
        "door": {"dx": 1, "dy": 2, "w": 2, "h": 1},
        "tier": "small",
        "lower_ops": [
            ("mc-poj2-roof-l", 0, 0), ("mc-poj2-roof-mA", 1, 0), ("mc-poj2-roof-mB", 2, 0), ("mc-poj2-roof-r", 3, 0),
            ("mc-poj2-bay-l", 0, 1), ("mc-poj2-bay-mA", 1, 1), ("mc-poj2-bay-mB", 2, 1), ("mc-poj2-bay-r", 3, 1),
        ],
        "upper_ops": [
            ("mc-poj2-ov-ramen", 1, 1), ("mc-poj2-ov-skewer", 2, 1), ("mc-poj2-ov-crate", 3, 1),
        ],
    },
    {
        "id": "mc-poj2-side-wing-2x4",
        "slug": "side-wing-2x4",
        "w": 2,
        "h": 4,
        "name": "한국 2-Layer 세로 골목 포장마차(동향 2×4)",
        "desc": "building-gen-v2 조립형 2×4 세로 동향 골목길 포장마차",
        "door": {"dx": 1, "dy": 2, "w": 1, "h": 1},
        "tier": "small",
        "lower_ops": [
            ("mc-poj2-wing-l-top", 0, 0),
            ("mc-poj2-wing-l-mid", 0, 1),
            ("mc-poj2-wing-l-mid", 0, 2),
            ("mc-poj2-wing-l-end", 0, 3),
        ],
        "upper_ops": [],
    },
    {
        "id": "mc-poj2-lcorner-6x5",
        "slug": "lcorner-6x5",
        "w": 6,
        "h": 5,
        "name": "한국 2-Layer ㄱ자 코너 포장마차·드럼통 중정(6×5)",
        "desc": "building-gen-v2 조립형 6×5 ㄱ자 코너 포장마차와 야외 드럼통 좌석 중정",
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tier": "medium",
        "lower_ops": [
            ("mc-poj2-roof-l", 0, 0), ("mc-poj2-roof-mA", 1, 0), ("mc-poj2-roof-mB", 2, 0),
            ("mc-poj2-roof-mA", 3, 0), ("mc-poj2-roof-mB", 4, 0), ("mc-poj2-roof-r", 5, 0),
            ("mc-poj2-bay-l", 0, 1), ("mc-poj2-bay-mA", 1, 1), ("mc-poj2-bay-mB", 2, 1),
            ("mc-poj2-bay-mA", 3, 1), ("mc-poj2-bay-mB", 4, 1), ("mc-poj2-bay-r", 5, 1),
            ("mc-poj2-wing-l-top", 0, 3), ("mc-poj2-wing-l-end", 0, 4),
            ("mc-poj2-seat-table", 3, 3),
        ],
        "upper_ops": [
            ("mc-poj2-ov-bungeoppang", 1, 1), ("mc-poj2-ov-bazaar", 2, 1),
            ("mc-poj2-ov-curtain", 3, 1), ("mc-poj2-ov-ramen", 4, 1), ("mc-poj2-ov-crate", 5, 1),
        ],
    },
    {
        "id": "mc-poj2-ualley-8x5",
        "slug": "ualley-8x5",
        "w": 8,
        "h": 5,
        "name": "한국 2-Layer ㄷ자 야시장 포장마차 골목(8×5)",
        "desc": "building-gen-v2 조립형 8×5 ㄷ자 야시장 포장마차 단지와 중앙 드럼통 좌석",
        "door": {"dx": 2, "dy": 4, "w": 1, "h": 1},
        "tier": "medium",
        "lower_ops": [
            ("mc-poj2-roof-l", 0, 0), ("mc-poj2-roof-mA", 1, 0), ("mc-poj2-roof-mB", 2, 0), ("mc-poj2-roof-mA", 3, 0),
            ("mc-poj2-roof-mB", 4, 0), ("mc-poj2-roof-mA", 5, 0), ("mc-poj2-roof-mB", 6, 0), ("mc-poj2-roof-r", 7, 0),
            ("mc-poj2-bay-l", 0, 1), ("mc-poj2-bay-mA", 1, 1), ("mc-poj2-bay-mB", 2, 1), ("mc-poj2-bay-mA", 3, 1),
            ("mc-poj2-bay-mB", 4, 1), ("mc-poj2-bay-mA", 5, 1), ("mc-poj2-bay-mB", 6, 1), ("mc-poj2-bay-r", 7, 1),
            ("mc-poj2-wing-l-top", 0, 3), ("mc-poj2-wing-l-end", 0, 4),
            ("mc-poj2-wing-r-top", 6, 3), ("mc-poj2-wing-r-end", 6, 4),
            ("mc-poj2-seat-table", 3, 3),
        ],
        "upper_ops": [
            ("mc-poj2-ov-odeng", 1, 1), ("mc-poj2-ov-bungeoppang", 2, 1), ("mc-poj2-ov-bazaar", 3, 1),
            ("mc-poj2-ov-curtain", 4, 1), ("mc-poj2-ov-skewer", 5, 1), ("mc-poj2-ov-ramen", 6, 1),
            ("mc-poj2-ov-crate", 7, 1),
        ],
    },
]


def _load_part(pid: str) -> Image.Image:
    p = PARTS_DIR / f"{pid}.png"
    assert p.exists(), f"Missing part PNG: {p}"
    return Image.open(p).convert("RGBA")


def assemble_all() -> None:
    pal = load_palette(PALETTE_PATH)

    # 1. Verify all 11 new parts
    for p in NEW_PARTS:
        fp = POJ2_DIR / p["file"]
        rep = verify_part_image(fp, pal)
        assert rep.ok, f"Part {p['id']} failed verify_part_image: {rep.errors}"
    print(f"Verified all {len(NEW_PARTS)} new parts: pv=0, av=0, black=0")

    # 2. Assemble all 5 new 2-Layer compounds purely from parts
    flats: list[tuple[str, Image.Image]] = []
    for c in NEW_COMPOUNDS:
        w, h = c["w"] * T, c["h"] * T
        lo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        up = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for pid, gx, gy in c["lower_ops"]:
            lo.alpha_composite(_load_part(pid), (gx * T, gy * T))
        for pid, gx, gy in c["upper_ops"]:
            up.alpha_composite(_load_part(pid), (gx * T, gy * T))
        fl = lo.copy()
        fl.alpha_composite(up, (0, 0))

        cdir = ASSEMBLED_DIR / c["slug"]
        cdir.mkdir(parents=True, exist_ok=True)
        lo.save(cdir / "lower.png")
        up.save(cdir / "upper.png")
        fl.save(cdir / "flat.png")
        fl.save(ASSEMBLED_DIR / f"{c['slug']}.png")

        # Verify flat image palette/alpha
        rep = verify_part_image(cdir / "flat.png", pal)
        assert rep.ok, f"Compound {c['id']} failed verify_part_image: {rep.errors}"
        flats.append((c["id"], fl))

    print(f"Assembled & verified {len(NEW_COMPOUNDS)} 2-Layer modular compounds -> {ASSEMBLED_DIR}")

    # 3. Render 4x night-market showcase preview sheet
    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Row 1: bungeoppang-3x3 (48), ramen-yatai-4x3 (64), side-wing-2x4 (32)
    # Row 2: lcorner-6x5 (96), ualley-8x5 (128)
    W1, H1 = 264, 184
    bg = Image.new("RGBA", (W1, H1), (36, 38, 48, 255))
    dr = ImageDraw.Draw(bg)
    # Subtle night asphalt texture
    for y in range(H1):
        for x in range(W1):
            if ((x * 29 + y * 53) & 31) == 0:
                bg.putpixel((x, y), (46, 48, 58, 255))
    # Subtle road curb along top of each row
    dr.rectangle([0, 0, W1, 10], fill=(74, 72, 86, 255))
    dr.rectangle([0, 82, W1, 90], fill=(74, 72, 86, 255))

    by_id = dict(flats)
    placements = [
        ("mc-poj2-bungeoppang-3x3", 12, 16),
        ("mc-poj2-ramen-yatai-4x3", 76, 16),
        ("mc-poj2-side-wing-2x4", 156, 12),
        ("mc-poj2-lcorner-6x5", 10, 96),
        ("mc-poj2-ualley-8x5", 124, 96),
    ]
    for cid, px, py in placements:
        bg.alpha_composite(by_id[cid], (px, py))

    # Also place mc-poj2-seat-table standalone next to side-wing for scale!
    bg.alpha_composite(_load_part("mc-poj2-seat-table"), (204, 28))

    bg4 = bg.resize((W1 * 4, H1 * 4), Image.NEAREST)
    dr4 = ImageDraw.Draw(bg4)
    labels = [
        ("3x3 Bungeoppang+Skewer", 12 * 4, 4),
        ("4x3 Ramen Yatai", 76 * 4, 4),
        ("2x4 Vertical Wing", 156 * 4, 4),
        ("2x2 Drum Table", 204 * 4, 4),
        ("6x5 L-Corner ('ㄱ') + Courtyard Table", 10 * 4, 83 * 4),
        ("8x5 U-Alley ('ㄷ') + Walkable Center Table", 124 * 4, 83 * 4),
    ]
    for txt, lx, ly in labels:
        dr4.text((lx, ly), txt, fill=(255, 228, 150, 255))
    bg4.save(PREVIEW_PATH)
    print(f"Saved 4x expansion showcase -> {PREVIEW_PATH} ({bg4.size})")


def write_manifest() -> None:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    def add(p: Path, label: str) -> None:
        im = Image.open(p).convert("RGBA")
        if not im.getbbox():
            return  # skip completely empty transparent layer (e.g. side-wing upper)
        sha = OG.pixel_sha256(im)
        if sha in seen:
            return
        seen.add(sha)
        items.append({
            "png": str(p.relative_to(ROOT)),
            "kind": "structure",
            "id": label,
            "label": f"modern_city/{label}",
            "chipset": "modern_city",
        })

    for p in NEW_PARTS:
        add(POJ2_DIR / p["file"], p["id"])
    for c in NEW_COMPOUNDS:
        for fn in ("lower.png", "upper.png", "flat.png"):
            add(ASSEMBLED_DIR / c["slug"] / fn, f"{c['id']}:{fn}")

    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "note": f"object-gate owner-waive manifest for {WAIVER_BATCH_ID} (pojangmacha-v2 expansion: 11 parts + 5 2-layer compounds).",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote waiver manifest ({len(items)} unique non-empty PNGs) -> {MANIFEST_PATH}")


def bake_modern_city() -> None:
    # 1. Verify object-gate opens every non-empty image
    blocked: list[tuple[str, str]] = []
    check_paths: list[tuple[str, Path]] = [(p["id"], POJ2_DIR / p["file"]) for p in NEW_PARTS]
    for c in NEW_COMPOUNDS:
        for fn in ("lower.png", "upper.png", "flat.png"):
            fp = ASSEMBLED_DIR / c["slug"] / fn
            if Image.open(fp).convert("RGBA").getbbox():
                check_paths.append((f"{c['id']}:{fn}", fp))
    for lbl, fp in check_paths:
        why = OG.refusal(str(fp), kind="structure", context="bundle")
        if why is not None:
            blocked.append((lbl, why))
    if blocked:
        raise SystemExit(
            f"3/4 관문 출구에서 막힘 {len(blocked)}:\n"
            + "\n".join(f"  {a}: {b}" for a, b in blocked[:15])
        )

    png_path = ROOT / "public" / "assets" / "modern-city" / "modern-city-chipset.png"
    ts_path = ROOT / "src" / "assets" / "modernCityTileset.json"
    sh_path = ROOT / "src" / "assets" / "modernCitySheet.json"
    pins_path = ROOT / "tiledata" / "modern-city" / "poj2-exp-pins.json"

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
    count = max([count0] + [t + 1 for t in own_cells.values()])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}

    def alloc_dedup(
        cell_im: Image.Image,
        is_pass: bool,
        layer_str: str,
        meta: dict[str, Any],
        unique_door_key: str | None = None,
    ) -> int:
        nonlocal count
        csha = hashlib.sha256(np.asarray(cell_im).tobytes()).hexdigest()[:24]
        if unique_door_key:
            key = f"mc:poj2exp:door:{unique_door_key}:{csha}"
        else:
            key = f"mc:poj2exp:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
        if key in own_cells:
            tid = own_cells[key]
            if tid not in mine:
                mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
            return tid
        tid = count
        own_cells[key] = tid
        count += 1
        mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
        return tid

    themes_ko = ["현대 도시", "서울", "밤거리", "야시장"]
    new_kits: list[dict[str, Any]] = []

    # Bake 11 individual modular parts (matching bake_bgen_v2_r14.py TRUE 2-Layer contract)
    for p in NEW_PARTS:
        im = Image.open(POJ2_DIR / p["file"]).convert("RGBA")
        w, h = im.width // T, im.height // T
        layer_str = p["layer"]
        is_pass = not bool(p["solid"])
        tags = list(dict.fromkeys([
            "mc", "building-gen", "building-gen-v2", "layered-2l", "modular-part", "building", p["role"], *p["tags"]
        ]))
        rows = []
        for ry in range(h):
            lo_r, up_r = [-1] * w, [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not cell.getbbox():
                    continue
                cell_full_opaque = bool((np.asarray(cell)[:, :, 3] == 255).all())
                eff_layer = "upper" if (layer_str == "lower" and not cell_full_opaque) else layer_str
                meta: dict[str, Any] = {
                    "label": f"{p['name']} ({rx + 1},{ry + 1})",
                    "description": f"building-gen-v2 2-Layer 모듈 파츠({eff_layer}) (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                    "role": "building",
                    "passage": "passable" if is_pass else "solid",
                    "defaultLayer": eff_layer,
                    "tags": [*tags, p["name"]],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                }
                if eff_layer == "upper":
                    meta["layerBacking"] = "none"
                tid = alloc_dedup(cell, is_pass, eff_layer, meta)
                if eff_layer == "lower":
                    lo_r[rx] = tid
                else:
                    up_r[rx] = tid
            rows.append({"tiles": lo_r, "upperTiles": up_r})
        new_kits.append({
            "id": p["id"],
            "kind": "section",
            "name": p["name"],
            "width": w,
            "height": h,
            "tileSize": T,
            "rows": rows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"building-gen-v2 2-Layer 조립식 파츠({layer_str}): {p['name']} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "lower 본체·세로 날개 파츠 위에 upper 투명 업종 오버레이 파츠를 겹쳐 임의 폭·ㄱ/ㄷ자 포장마차를 2-Layer로 조립한다.",
                "tags": tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": layer_str,
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    # Bake 5 compiled 2-Layer modular compounds (100% opaque lower -> tiles, transparent silhouette/overlay -> upperTiles)
    for c in NEW_COMPOUNDS:
        lo_im = Image.open(ASSEMBLED_DIR / c["slug"] / "lower.png").convert("RGBA")
        up_im = Image.open(ASSEMBLED_DIR / c["slug"] / "upper.png").convert("RGBA")
        fl_im = Image.open(ASSEMBLED_DIR / c["slug"] / "flat.png").convert("RGBA")
        assert np.array_equal(np.asarray(Image.alpha_composite(lo_im, up_im)), np.asarray(fl_im)), f"{c['id']}: pixelDiff != 0!"
        w, h = c["w"], c["h"]
        door = c["door"]
        tags = list(dict.fromkeys([
            "mc", "building-gen", "building-gen-v2", "layered-2l", "modular-compound",
            "building", "korean", "pojangmacha", "stall", "night-market", f"tier:{c['tier']}", c["tier"],
        ]))
        rows = []
        for ry in range(h):
            lo_r, up_r = [-1] * w, [-1] * w
            for rx in range(w):
                lc = lo_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                uc = up_im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                is_door = bool(door["dx"] <= rx < door["dx"] + door["w"] and door["dy"] <= ry < door["dy"] + door["h"])
                lhas = bool(lc.getbbox())
                uhas = bool(uc.getbbox())
                l_opaque = lhas and bool((np.asarray(lc)[:, :, 3] == 255).all())
                if lhas and l_opaque:
                    meta_l: dict[str, Any] = {
                        "label": f"{c['name']} 하층({rx + 1},{ry + 1})",
                        "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "solid",
                        "defaultLayer": "lower",
                        "tags": [*tags, c["name"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    lo_r[rx] = alloc_dedup(lc, False, "lower", meta_l, unique_door_key=f"{c['id']}:L:{rx},{ry}" if is_door else None)
                    if uhas:
                        meta_u: dict[str, Any] = {
                            "label": f"{c['name']} 상층({rx + 1},{ry + 1})",
                            "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                            "role": "building",
                            "passage": "passable",
                            "defaultLayer": "upper",
                            "layerBacking": "none",
                            "tags": [*tags, c["name"]],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        }
                        up_r[rx] = alloc_dedup(uc, True, "upper", meta_u)
                elif lhas or uhas:
                    merged = Image.alpha_composite(lc, uc) if (lhas and uhas) else (lc if lhas else uc)
                    is_top_overhang = (ry == 0 and not is_door)
                    meta_e: dict[str, Any] = {
                        "label": f"{c['name']} 외곽({rx + 1},{ry + 1})",
                        "description": f"{c['desc']} (3/4 관문 미통과 — 오너 면제 {WAIVER_BATCH_ID})",
                        "role": "building",
                        "passage": "passable" if is_top_overhang else "solid",
                        "defaultLayer": "upper",
                        "layerBacking": "none",
                        "tags": [*tags, c["name"]],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    }
                    up_r[rx] = alloc_dedup(
                        merged, is_top_overhang, "upper", meta_e,
                        unique_door_key=f"{c['id']}:U:{rx},{ry}" if is_door else None,
                    )
            rows.append({"tiles": lo_r, "upperTiles": up_r})
        new_kits.append({
            "id": c["id"],
            "kind": "section",
            "name": c["name"],
            "width": w,
            "height": h,
            "tileSize": T,
            "rows": rows,
            "parts": [{"id": "door", "kind": "entrance", **door, "note": "출입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{c['desc']} — 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID}).",
                "placementRules": "building-gen-v2 진정한 2-Layer 조립식 포장마차다. 남향 출입구 및 ㄱ/ㄷ자 중정 통로를 보행 바닥에 연결한다.",
                "tags": tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "perCell",
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        })

    # Write expanded chipset PNG (append-only, verify prior_tiles_changed == 0)
    need_rows = math.ceil(count / cols)
    need_h = need_rows * T
    assert need_h <= 16384, f"Sheet height {need_h} exceeds 16384px WebGL2 limit!"
    out_sheet = Image.new("RGBA", (cols * T, max(sheet0.height, need_h)), (0, 0, 0, 0))
    out_sheet.paste(sheet0, (0, 0))

    for tid, (cell_im, _p, _pr, _m) in mine.items():
        tx = (tid % cols) * T
        ty = (tid // cols) * T
        out_sheet.paste(Image.new("RGBA", (T, T), (0, 0, 0, 0)), (tx, ty))
        out_sheet.paste(cell_im, (tx, ty), cell_im)

    # Assert prior tiles 0..count0-1 completely unchanged (for tiles not in own_cells from earlier run)
    after_arr = np.asarray(out_sheet)
    changed_prior = 0
    for tid in range(count0):
        if tid in mine:
            continue
        tx, ty = (tid % cols) * T, (tid // cols) * T
        if not np.array_equal(before_arr[ty : ty + T, tx : tx + T], after_arr[ty : ty + T, tx : tx + T]):
            changed_prior += 1
    assert changed_prior == 0, f"prior_tiles_changed={changed_prior} != 0!"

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

    new_ids = {k["id"] for k in new_kits}
    ts["structureKits"] = [k for k in ts["structureKits"] if k["id"] not in new_ids] + new_kits
    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count

    sh = json.loads(sh_path.read_text(encoding="utf-8"))
    sh["count"] = count
    sh["rows"] = need_rows

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    sh_path.write_text(json.dumps(sh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps({"version": 1, "waiverBatch": WAIVER_BATCH_ID, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"BAKED POJ2 EXPANSION OK: kits={len(new_kits)} (11 parts + 5 compounds) | "
        f"tiles {count0}->{count} (+{count - count0} unique) | prior_tiles_changed={changed_prior} | "
        f"sheet={out_sheet.size} | 3/4 관문 미통과 — 오너 면제({WAIVER_BATCH_ID})"
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "assemble"
    if cmd == "assemble":
        assemble_all()
    elif cmd == "manifest":
        write_manifest()
    elif cmd == "bake":
        bake_modern_city()
    else:
        raise SystemExit(f"Unknown command: {cmd}")
