#!/usr/bin/env python3
"""
버들항(beodeul_city) 나무·덤불 전용 속이 꽉 찬 2톤 투영 그림자 베이커.

왜:
- BEODEUL_NATURE.shadows[treeKitId] 는 원본 1종 알파 실루엣을 오려내어(sh[full]=0) 수종 교체(tileset.look.stand) 시
  속이 빈 초승달 껍질이 옆에 붕 떴다.
- 대안으로 썼던 beodeul-ground 의 bdg-light-tree / bdg-root-shadow 는 녹색 기운 + 알파 34~86(평균 53~57)으로
  집·모닥불 그림자(RGB (26,30,40), 알파 128/66, 평균 100+) 대비 절반 수준이라 나무 쪽 그림자가 지나치게 약해 보였다
  (사용자 실측 2026-12-02: "아니 근데 그림자가 좀 약한거같은데 ..... 나무쪽은").

무엇:
- 집·모닥불과 동일한 차가운 슬레이트-네이비 톤(RGB (22, 26, 38), 코어 알파 142 / 외곽 알파 74)으로
  왼쪽 위 광원 → 오른쪽 아래 투영 방향을 맞춘 5종 크기별 솔리드 2톤 타원 그림자를 16×16 격자로 굽는다.
- 점묘/노이즈/낙엽 잡티 없이 깨끗한 2px 계단 유기 윤곽만 사용하며, 안쪽이 꽉 차 있어 어떤 수종(소나무·전나무·
  참나무·자작나무·버드나무·덤불)으로 바뀌어도 빈 틈이나 붕 뜨는 초승달이 생기지 않는다.

출력:
- public/assets/beodeul-tree-shadows/chipset.png (128×64, 8열×4행 = 32칸)
- src/assets/beodeulTreeShadows.json

사용법:
  python3 scripts/content/beodeul-water/bake_tree_shadows.py
  python3 scripts/content/beodeul-water/bake_tree_shadows.py --check
  python3 scripts/content/beodeul-water/bake_tree_shadows.py --verify-sheet /path/to/verify.png
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
OUT_PNG = ROOT / "public/assets/beodeul-tree-shadows/chipset.png"
OUT_JSON = ROOT / "src/assets/beodeulTreeShadows.json"

T = 16
COLS = 8
SHADOW_RGB = (22, 26, 38)
A_CORE = 142
A_OUTER = 74

# 5종 크기 프리셋 (모두 하단 2줄: row 0 = 나무 밑동 줄, row 1 = 나무 바로 아래 1칸)
PRESETS: tuple[dict[str, Any], ...] = (
    {
        "id": "bush_xs",
        "label": "작은 덤불 그림자 (1×1)",
        "width": 2,
        "height": 2,
        "dx": 0,
        "dyOffset": -1,
        "cx": 11.5,
        "cy": 14.0,
        "rx": 9.2,
        "ry": 4.8,
        "ccx": 10.0,
        "ccy": 13.0,
        "crx": 6.2,
        "cry": 3.2,
        "seed": 31,
    },
    {
        "id": "tree_narrow",
        "label": "좁은 침엽수 그림자 (1×3)",
        "width": 2,
        "height": 2,
        "dx": 0,
        "dyOffset": -1,
        "cx": 13.0,
        "cy": 14.2,
        "rx": 10.8,
        "ry": 5.4,
        "ccx": 11.2,
        "ccy": 13.0,
        "crx": 7.4,
        "cry": 3.6,
        "seed": 17,
    },
    {
        "id": "tree_small",
        "label": "작은 나무·덤불 그림자 (2×2)",
        "width": 3,
        "height": 2,
        "dx": 0,
        "dyOffset": -1,
        "cx": 21.5,
        "cy": 14.0,
        "rx": 15.0,
        "ry": 6.8,
        "ccx": 19.5,
        "ccy": 13.0,
        "crx": 10.6,
        "cry": 4.7,
        "seed": 19,
    },
    {
        "id": "tree_large",
        "label": "큰 나무 그림자 (3×3~3×4)",
        "width": 4,
        "height": 2,
        "dx": 0,
        "dyOffset": -1,
        "cx": 31.0,
        "cy": 14.5,
        "rx": 22.8,
        "ry": 9.2,
        "ccx": 28.5,
        "ccy": 13.0,
        "crx": 16.6,
        "cry": 6.3,
        "seed": 11,
    },
    {
        "id": "tree_giant",
        "label": "거목 그림자 (4×4+)",
        "width": 5,
        "height": 2,
        "dx": 0,
        "dyOffset": -1,
        "cx": 39.5,
        "cy": 15.0,
        "rx": 29.8,
        "ry": 10.8,
        "ccx": 36.5,
        "ccy": 13.5,
        "crx": 22.2,
        "cry": 7.5,
        "seed": 23,
    },
)


def hsh(x: np.ndarray, y: np.ndarray, s: int) -> np.ndarray:
    v = (
        np.asarray(x, dtype=np.int64) * 374761393
        + np.asarray(y, dtype=np.int64) * 668265263
        + s * 2147483647
    ) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v & 0xFFFF) / 65535.0


def render_preset_rgba(p: dict[str, Any]) -> np.ndarray:
    w_px = p["width"] * T
    h_px = p["height"] * T
    yy, xx = np.mgrid[0:h_px, 0:w_px].astype(np.float64)
    # 2px 계단 유기 윤곽 (점묘/노이즈 없이 깔끔한 도트 곡선)
    jit = (hsh(xx // 2, yy // 2, p["seed"]) - 0.5) * 0.16
    outer = ((xx - p["cx"]) / p["rx"]) ** 2 + ((yy - p["cy"]) / p["ry"]) ** 2 <= 1.0 + jit
    core = ((xx - p["ccx"]) / p["crx"]) ** 2 + ((yy - p["ccy"]) / p["cry"]) ** 2 <= 1.0 + jit * 0.50
    rgba = np.zeros((h_px, w_px, 4), dtype=np.uint8)
    rgba[outer, :3] = SHADOW_RGB
    rgba[outer, 3] = A_OUTER
    rgba[core, :3] = SHADOW_RGB
    rgba[core, 3] = A_CORE
    return rgba


def build_artifacts() -> tuple[bytes, str, np.ndarray, dict[str, Any]]:
    tiles: list[np.ndarray] = []
    tile_index: dict[bytes, int] = {}
    presets_out: dict[str, Any] = {}

    for p in PRESETS:
        rgba = render_preset_rgba(p)
        rows: list[list[int]] = []
        for ty in range(p["height"]):
            row: list[int] = []
            for tx in range(p["width"]):
                patch = rgba[ty * T : (ty + 1) * T, tx * T : (tx + 1) * T]
                if int(patch[..., 3].max()) == 0:
                    row.append(-1)
                    continue
                key = patch.tobytes()
                if key not in tile_index:
                    tile_index[key] = len(tiles)
                    tiles.append(patch.copy())
                row.append(tile_index[key])
            rows.append(row)
        presets_out[p["id"]] = {
            "id": p["id"],
            "label": p["label"],
            "width": p["width"],
            "height": p["height"],
            "dx": p["dx"],
            "dyOffset": p["dyOffset"],
            "rows": rows,
        }

    tile_count = len(tiles)
    rows_count = (tile_count + COLS - 1) // COLS
    sheet = np.zeros((rows_count * T, COLS * T, 4), dtype=np.uint8)
    for idx, patch in enumerate(tiles):
        r, c = divmod(idx, COLS)
        sheet[r * T : (r + 1) * T, c * T : (c + 1) * T] = patch

    buf = io.BytesIO()
    Image.fromarray(sheet, "RGBA").save(buf, format="PNG", optimize=True)
    png_bytes = buf.getvalue()

    catalog = {
        "version": 1,
        "texture": "tex_beodeul_tree_shadows",
        "path": "assets/beodeul-tree-shadows/chipset.png",
        "tileSize": T,
        "tilesPerRow": COLS,
        "count": rows_count * COLS,
        "usedTiles": tile_count,
        "shadowRgb": list(SHADOW_RGB),
        "alpha": {"core": A_CORE, "outer": A_OUTER},
        "presets": presets_out,
    }
    json_text = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    return png_bytes, json_text, sheet, catalog


def render_verify_sheet(sheet: np.ndarray, catalog: dict[str, Any], out_path: Path) -> None:
    city_img = np.array(Image.open(ROOT / "public/assets/beodeul-city/beodeul-city-chipset.png").convert("RGBA"))
    city_ts = json.loads((ROOT / "src/assets/beodeulCityTileset.json").read_text(encoding="utf-8"))
    nat_cat = json.loads((ROOT / "src/assets/beodeulNatureCatalog.json").read_text(encoding="utf-8"))
    nat_img = np.array(Image.open(ROOT / "public/assets/beodeul-nature/chipset.png").convert("RGBA"))
    stands_cat = json.loads((ROOT / "src/assets/beodeulStands.json").read_text(encoding="utf-8"))
    stands_img = np.array(Image.open(ROOT / "public/assets/beodeul-stands/chipset.png").convert("RGBA"))
    kits = {k["id"]: k for k in city_ts["structureKits"]}

    def over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
        sa = src[..., 3:4].astype(np.float32) / 255.0
        da = dst[..., 3:4].astype(np.float32) / 255.0
        oa = sa + da * (1.0 - sa)
        out = np.zeros_like(dst, dtype=np.float32)
        m = oa[..., 0] > 0
        out[m, :3] = (src[m, :3] * sa[m] + dst[m, :3] * da[m] * (1.0 - sa[m])) / oa[m]
        out[..., 3:4] = oa * 255.0
        return np.clip(np.round(out), 0, 255).astype(np.uint8)

    def city_tile(n: int) -> np.ndarray:
        return city_img[(n // 128) * T : (n // 128 + 1) * T, (n % 128) * T : (n % 128 + 1) * T]

    def sh_tile(n: int) -> np.ndarray:
        return sheet[(n // COLS) * T : (n // COLS + 1) * T, (n % COLS) * T : (n % COLS + 1) * T]

    def nat_tile(n: int) -> np.ndarray:
        tpr = nat_cat["tilesPerRow"]
        return nat_img[(n // tpr) * T : (n // tpr + 1) * T, (n % tpr) * T : (n % tpr + 1) * T]

    def stand_tile(n: int) -> np.ndarray:
        tpr = stands_cat["tilesPerRow"]
        return stands_img[(n // tpr) * T : (n // tpr + 1) * T, (n % tpr) * T : (n % tpr + 1) * T]

    # Build a pinewood stand remap dict (city tile -> stands tile) to test swapped pine species!
    pine = stands_cat["stands"]["pinewood"]
    pine_map = {pine["pairs"][i]: pine["pairs"][i + 1] for i in range(0, len(pine["pairs"]), 2)}

    PW, PH = 20, 11
    grass = city_tile(737)
    canvas = np.tile(grass, (PH, PW, 1))

    # Layout: broadleaf 3x4, pinewood-swapped 3x4, cypress 1x3, small pine 2x2, bush 2x2, campfire ref, small house ref
    scene_items = [
        ("bd-tree-1a786c", 1, 1, "tree_large", False),
        ("bd-tree-03a8f7", 6, 1, "tree_large", True),
        ("bd-tree-eef4bc", 11, 1, "tree_narrow", False),
        ("bd-tree-f4f319", 1, 7, "tree_small", True),
        ("bd-obj-berry-bush", 5, 7, "bush_xs", False),
        ("bd-pick-deep-forest-path-campfire", 8, 6, None, False),
        ("bd-house-h109_0", 13, 3, None, False),
    ]

    # 1) Shadows
    for kid, ox, oy, preset_id, _use_pine in scene_items:
        if kid not in kits:
            continue
        k = kits[kid]
        if preset_id is None:
            sh = nat_cat["shadows"].get(kid)
            if not sh:
                continue
            for j, row in enumerate(sh["rows"]):
                for i, t in enumerate(row):
                    if t < 0:
                        continue
                    tx, ty = (ox + sh["dx"] + i) * T, (oy + sh["dy"] + j) * T
                    if 0 <= tx < PW * T and 0 <= ty < PH * T:
                        canvas[ty : ty + T, tx : tx + T] = over(canvas[ty : ty + T, tx : tx + T], nat_tile(t))
        else:
            p = catalog["presets"][preset_id]
            dx = (k["width"] - (p["width"] - 1)) // 2 if k["width"] >= 3 else 0
            dy = k["height"] + p["dyOffset"]
            for j, row in enumerate(p["rows"]):
                for i, t in enumerate(row):
                    if t < 0:
                        continue
                    tx, ty = (ox + dx + i) * T, (oy + dy + j) * T
                    if 0 <= tx < PW * T and 0 <= ty < PH * T:
                        canvas[ty : ty + T, tx : tx + T] = over(canvas[ty : ty + T, tx : tx + T], sh_tile(t))

    # 2) Sprites on top
    for kid, ox, oy, _preset_id, use_pine in scene_items:
        if kid not in kits:
            continue
        k = kits[kid]
        for j, r in enumerate(k["rows"]):
            for layer in (r.get("tiles") or [], r.get("upperTiles") or []):
                for i, t in enumerate(layer):
                    if t is None or t < 0:
                        continue
                    patch = stand_tile(pine_map[t]) if (use_pine and t in pine_map) else city_tile(t)
                    tx, ty = (ox + i) * T, (oy + j) * T
                    if 0 <= tx < PW * T and 0 <= ty < PH * T:
                        canvas[ty : ty + T, tx : tx + T] = over(canvas[ty : ty + T, tx : tx + T], patch)

    scale = 3
    hdr = 28
    out = Image.new("RGBA", (PW * T * scale, PH * T * scale + hdr), (24, 28, 34, 255))
    draw = ImageDraw.Draw(out)
    draw.text(
        (10, 7),
        "Beodeul Solid Tree Shadows (RGB 22,26,38 · A 142/74) vs Campfire & House Reference — Oak, Pinewood Stand, Cypress, Small Pine, Bush",
        fill=(235, 240, 248, 255),
    )
    out.paste(Image.fromarray(canvas, "RGBA").resize((PW * T * scale, PH * T * scale), Image.Resampling.NEAREST), (0, hdr))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_path, optimize=True)
    print(f"검수 시트 저장: {out_path} ({out.size[0]}×{out.size[1]})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--verify-sheet", type=Path, default=None)
    args = ap.parse_args()

    png_bytes, json_text, sheet, catalog = build_artifacts()
    if args.check:
        ok = True
        if not OUT_PNG.exists() or OUT_PNG.read_bytes() != png_bytes:
            print(f"다름: {OUT_PNG}", file=sys.stderr)
            ok = False
        if not OUT_JSON.exists() or OUT_JSON.read_text(encoding="utf-8") != json_text:
            print(f"다름: {OUT_JSON}", file=sys.stderr)
            ok = False
        if not ok:
            sys.exit(1)
        print(f"같다 — {OUT_PNG.relative_to(ROOT)} ({sheet.shape[1]}×{sheet.shape[0]}, {catalog['count']}칸) · {OUT_JSON.relative_to(ROOT)}")
        return

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    OUT_PNG.write_bytes(png_bytes)
    OUT_JSON.write_text(json_text, encoding="utf-8")
    print(f"썼다: {OUT_PNG.relative_to(ROOT)} ({len(png_bytes)} B, {catalog['count']}칸) · {OUT_JSON.relative_to(ROOT)} ({len(json_text)} B)")
    if args.verify_sheet:
        render_verify_sheet(sheet, catalog, args.verify_sheet)


if __name__ == "__main__":
    main()
