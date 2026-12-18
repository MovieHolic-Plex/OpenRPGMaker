#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 variant generator for Beodeul Great Forest bd_eco_b110 (6 sprites).

Generates genuinely distinct sibling variants (-v2 & -v3) into pieces/:
  - bd-eco-fungi-redcap-family-v2.png   (32x32, 2x2, formClass=B, decal=False)
  - bd-eco-fungi-redcap-family-v3.png   (32x32, 2x2, formClass=B, decal=False)
  - bd-eco-fungi-moonlight-glow-v2.png  (32x32, 2x2, formClass=B, decal=False)
  - bd-eco-fungi-moonlight-glow-v3.png  (32x32, 2x2, formClass=B, decal=False)
  - bd-eco-fungi-morel-cluster-v2.png   (32x16, 2x1, formClass=B, decal=False)
  - bd-eco-fungi-morel-cluster-v3.png   (32x16, 2x1, formClass=B, decal=False)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b110/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def save_with_base_cell_mask(mc: MaterialCanvas, out_path: Path, base_rel: str) -> Path:
    """Enforce kitLook.ts fitsWhereBaseFits 16x16 cell mask against basePng before saving."""
    base_img = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    img = mc.to_image()
    if img.size != base_img.size:
        raise ValueError(f"Size mismatch for {out_path.name}: got {img.size}, expected {base_img.size}")

    px = img.load()
    cols, rows = img.width // 16, img.height // 16
    for ry in range(rows):
        for rx in range(cols):
            box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            base_alpha_max = base_img.crop(box).getchannel("A").getextrema()[1]
            if base_alpha_max == 0:
                for y in range(ry * 16, (ry + 1) * 16):
                    for x in range(rx * 16, (rx + 1) * 16):
                        px[x, y] = (0, 0, 0, 0)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel cluster (zero smooth circles, zero 1px speckles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def carve_crevice(
    mc: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 0, mats: Sequence[str] | None = None
) -> None:
    """Darken an inter-cap or inter-lobe occlusion crease strictly on existing material pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = mc.get(x + dx, y + dy)
            if cur is not None and (mats is None or cur[0] in mats):
                mc.P(x + dx, y + dy, cur[0], min(cur[1], tone))


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-fungi-redcap-family (-v2 & -v3)
#    Base ref: bd_eco_b29/pieces/bd-eco-fungi-redcap-family.png (32x32, 2x2)
# ═══════════════════════════════════════════════════════════════════════════


def draw_redcap_stalk(
    mc: MaterialCanvas, x: int, y0: int, y1: int, w: int, *, lean_dx: int = 0, ring: bool = False
) -> None:
    """Sculpt a chunky 3-5px 3/4 cream toadstool stalk with top-left light, under-cap shadow & bulbous base."""
    span = max(1, y1 - y0)
    for py in range(y0, y1):
        v = (py - y0) / float(span)
        shift = int(round(lean_dx * v))
        bulb = 1 if (py >= y1 - 3 and w >= 4) else 0
        sx, sw = x + shift - (bulb // 2), w + bulb
        for dx in range(sw):
            if py <= y0 + 1:
                mat, t = ("oak_bark", 1) if dx >= sw - 2 else ("oak_bark", 2 if dx == 0 else 1)
            elif dx == 0:
                mat, t = ("fungi_berry", 5) if py < y1 - 1 else ("slate_stone", 5)
            elif dx < sw - 2:
                mat, t = ("slate_stone", 5)
            elif dx == sw - 2:
                mat, t = ("oak_bark", 3)
            else:
                mat, t = ("oak_bark", 2) if py < y1 - 2 else ("oak_bark", 1)
            mc.P(sx + dx, py, mat, t)

    if ring and (y1 - y0) >= 6:
        ry = y0 + 3
        rx = x + int(round(lean_dx * (3.0 / float(span))))
        mc.R(rx - 1, ry, w + 1, 1, "fungi_berry", 5)
        mc.R(rx + w - 1, ry, 2, 1, "slate_stone", 5)
        mc.R(rx, ry + 1, w, 1, "oak_bark", 2)


def draw_redcap_dome(
    mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, spots: Sequence[tuple[int, int, int, int, bool]]
) -> None:
    """Sculpt a stepped 3/4 beveled crimson toadstool cap (40% top plane, sel-out top-left, 2-3px cream spots)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        if dy == 0:
            ins = 4 if w >= 12 else (3 if w >= 9 else 2)
        elif dy == 1:
            ins = 2 if w >= 10 else 1
        elif (dy == 2 and w >= 12) or dy == h - 1:
            ins = 1
        else:
            ins = 0

        ny = dy / max(1.0, h - 1)
        for dx in range(ins, w - ins):
            nx = dx / max(1.0, w - 1)
            if dy == h - 1:
                mat, t = ("oak_bark", 0 if nx > 0.45 else 1)
            elif (dy == h - 2 and nx > 0.65) or (nx > 0.86 and ny > 0.38):
                mat, t = ("oak_bark", 1)
            elif ny < 0.24 and nx < 0.36:
                mat, t = ("fungi_berry", 4)
            elif (ny < 0.38 and nx < 0.48) or (nx < 0.24 and ny < 0.62):
                mat, t = ("fungi_berry", 2)
            else:
                mat, t = ("fungi_berry", 1)
            mc.P(x0 + dx, y0 + dy, mat, t)

    for sx, sy, sw, sh, lit_spot in spots:
        for dy in range(sh):
            for dx in range(sw):
                px, py = x0 + sx + dx, y0 + sy + dy
                if mc.on(px, py):
                    use_cream = lit_spot and not (dx == sw - 1 and dy == sh - 1 and sw >= 3)
                    mc.P(px, py, "fungi_berry" if use_cream else "slate_stone", 5 if use_cream else 5)


def build_redcap_family_v2() -> MaterialCanvas:
    """Variant B: Right-hero mother toadstool + leaning left sibling + foreground twin buttons & bark root."""
    mc = MaterialCanvas(32, 32, RAMPS)
    for cx, cy, w, h, t, sh in (
        (9, 24, 9, 5, 3, 1),
        (16, 24, 10, 5, 2, 2),
        (23, 25, 9, 5, 2, 0),
        (7, 26, 7, 4, 4, 3),
        (14, 27, 11, 4, 2, 1),
        (23, 27, 8, 4, 1, 2),
    ):
        paint_tuft(mc, cx, cy, w, h, "oak_foliage", t, shape=sh)
    mc.R(4, 25, 4, 2, "oak_foliage", 5)
    mc.R(15, 23, 4, 2, "oak_foliage", 3)
    # Chunky mossy bark root chip tucked on left flank
    mc.R(5, 26, 4, 2, "oak_bark", 2)
    mc.R(7, 27, 3, 1, "oak_bark", 0)
    mc.R(7, 28, 8, 1, "oak_foliage", 1)
    mc.R(15, 28, 12, 1, "oak_foliage", 0)

    # 1. Medium mid-left sibling leaning slightly outward-left (cx=9, cy=13, 11x7 cap)
    draw_redcap_stalk(mc, 8, 16, 25, 4, lean_dx=1, ring=False)
    draw_redcap_dome(
        mc, 9, 13, 11, 7,
        spots=((2, 1, 3, 2, True), (7, 2, 2, 2, True), (4, 4, 3, 2, False)),
    )

    # 2. Tall right-center hero mother toadstool (cx=20, cy=9, 15x9 cap, ringed bulbous stalk)
    draw_redcap_stalk(mc, 18, 13, 26, 5, lean_dx=-1, ring=True)
    carve_crevice(mc, 13, 12, 2, 4, 0, mats=("fungi_berry", "oak_bark"))
    draw_redcap_dome(
        mc, 20, 9, 15, 9,
        spots=((3, 1, 3, 2, True), (8, 1, 3, 2, True), (2, 4, 2, 2, True), (6, 4, 3, 2, True), (11, 4, 2, 2, False)),
    )

    # 3. Plump foreground left-center toddler button (cx=13, cy=20, 8x5) + tiny right sprout (cx=25, cy=21, 6x4)
    draw_redcap_stalk(mc, 12, 22, 27, 3, ring=False)
    mc.R(11, 26, 5, 1, "oak_foliage", 1)
    draw_redcap_dome(mc, 13, 20, 8, 5, spots=((2, 1, 2, 2, True), (5, 2, 2, 2, False)))

    draw_redcap_stalk(mc, 24, 22, 26, 2, ring=False)
    draw_redcap_dome(mc, 25, 21, 6, 4, spots=((1, 1, 2, 2, True),))

    mc.R(6, 24, 3, 2, "oak_foliage", 4)
    mc.R(16, 25, 3, 2, "oak_foliage", 3)
    mc.R(21, 26, 4, 2, "oak_foliage", 1)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    return mc


def build_redcap_family_v3() -> MaterialCanvas:
    """Variant C: Compact multi-tiered 4-cap colony crowned by a broad central patriarch dome."""
    mc = MaterialCanvas(32, 32, RAMPS)
    for cx, cy, w, h, t, sh in (
        (10, 24, 8, 5, 3, 2),
        (16, 23, 12, 5, 3, 0),
        (22, 24, 9, 5, 2, 1),
        (8, 26, 8, 4, 4, 0),
        (16, 27, 12, 4, 2, 2),
        (23, 27, 8, 4, 1, 3),
    ):
        paint_tuft(mc, cx, cy, w, h, "oak_foliage", t, shape=sh)
    mc.R(5, 24, 3, 2, "oak_foliage", 5)
    mc.R(10, 22, 4, 2, "oak_foliage", 4)
    mc.R(7, 28, 9, 1, "oak_foliage", 1)
    mc.R(16, 28, 10, 1, "oak_foliage", 0)

    # 1. Broad central-back patriarch toadstool (cx=16, cy=9, 14x8 cap, stout ringed stalk)
    draw_redcap_stalk(mc, 14, 13, 25, 5, ring=True)
    draw_redcap_dome(
        mc, 16, 9, 14, 8,
        spots=((3, 1, 3, 2, True), (8, 1, 2, 2, True), (2, 4, 2, 2, True), (6, 4, 3, 2, True), (10, 4, 2, 2, False)),
    )

    # 2. Mid-left bell-capped youth overlapping left shoulder in 3/4 Y-depth (cx=8, cy=15, 9x6 cap)
    draw_redcap_stalk(mc, 7, 17, 25, 3, ring=False)
    carve_crevice(mc, 11, 13, 2, 4, 0, mats=("fungi_berry", "oak_bark", "slate_stone"))
    draw_redcap_dome(mc, 8, 15, 9, 6, spots=((2, 1, 2, 2, True), (5, 2, 2, 2, False)))

    # 3. Mid-right wider sibling staggered slightly lower (cx=23, cy=16, 10x6 cap)
    draw_redcap_stalk(mc, 21, 18, 26, 4, ring=False)
    carve_crevice(mc, 18, 15, 2, 4, 0, mats=("fungi_berry", "oak_bark", "slate_stone"))
    draw_redcap_dome(mc, 23, 16, 10, 6, spots=((2, 1, 3, 2, True), (6, 2, 2, 2, False)))

    # 4. Foreground low button toadstool nestled forward-center (cx=14, cy=21, 8x5 cap)
    draw_redcap_stalk(mc, 13, 23, 27, 3, ring=False)
    draw_redcap_dome(mc, 14, 21, 8, 5, spots=((2, 1, 2, 2, True), (5, 2, 2, 1, False)))

    mc.R(8, 25, 4, 2, "oak_foliage", 4)
    mc.R(17, 25, 4, 2, "oak_foliage", 2)
    mc.R(23, 25, 3, 2, "oak_foliage", 2)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-fungi-moonlight-glow (-v2 & -v3)
#    Base ref: bd_eco_b85/pieces/bd-eco-fungi-moonlight-glow.png (32x32, 2x2)
# ═══════════════════════════════════════════════════════════════════════════


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str,
    tones: tuple[int, int, int, int] = (2, 1, 0, 0),
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical gnarled root segment."""
    t_hi, t_mid, t_sh, t_rim = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.08:
                        continue
                    rel = (px - ix0) / span
                    grain = ((py // 3) + (px // 2)) % 3
                    tone = (
                        t_hi if rel < 0.30 else
                        (t_hi if (grain == 0 and rel < 0.45) else t_mid) if rel < 0.62 else
                        t_sh if rel < 0.85 else t_rim
                    )
                    mc.P(px, py, mat, tone)


def draw_glow_mushroom(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    stem_pts: Sequence[tuple[float, float, float]],
    *,
    seed: int,
) -> None:
    """Sculpt a stepped 3/4 fluted bioluminescent cyan-teal mushroom (beveled cap + dark gill rim + glowing stem)."""
    y_min = min(p[1] for p in stem_pts)
    y_span = max(1.0, max(p[1] for p in stem_pts) - y_min)
    for idx in range(len(stem_pts) - 1):
        x0, y0, r0 = stem_pts[idx]
        x1, y1, r1 = stem_pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            sx, sy, sr = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            vy = (sy - y_min) / y_span
            ix0, ix1 = int(round(sx - sr)), int(round(sx + sr))
            span = max(1.0, float(ix1 - ix0))
            py = int(round(sy))
            for px in range(ix0, ix1 + 1):
                rel = (px - ix0) / span
                tone = (
                    (5 if rel < 0.55 else 3)
                    if vy < 0.30
                    else ((4 if rel < 0.55 else 2) if vy < 0.70 else (3 if rel < 0.50 else 1))
                )
                mc.P(px, py, "glow_cyan", tone)

    cap_pts: set[tuple[int, int]] = set()
    for ox, oy, bw, bh in (
        (0, 0, rx * 2, max(2, ry * 2 - 2)),
        (0, -1, max(4, rx * 2 - 2), max(2, ry * 2 - 1)),
        (-rx // 2, 1, max(3, rx), max(2, ry)),
        (rx // 2, 1, max(3, rx), max(2, ry)),
    ):
        bx, by = cx + ox - bw // 2, cy + oy - bh // 2
        for dy in range(bh):
            for dx in range(bw):
                if dy == 0 and (dx == 0 or dx == bw - 1 or (bw >= 8 and (dx == 1 or dx == bw - 2))):
                    continue
                px, py = bx + dx, by + dy
                if dy == bh - 1 and ((px + seed) // 2) % 2 == 1 and bh >= 4:
                    continue
                if 0 <= px < mc.w and 0 <= py < mc.h:
                    cap_pts.add((px, py))

    for px, py in cap_pts:
        for ox, oy in ((0, 1), (1, 0), (-1, 0)):
            if (px + ox, py + oy) not in cap_pts and mc.on(px + ox, py + oy):
                g = mc.get(px + ox, py + oy)
                if g and g[0] in ("glow_cyan", "spring_water"):
                    mc.P(px + ox, py + oy, "glow_cyan", 0 if oy == 1 else 1)

    for px, py in cap_pts:
        nx, ny = (px - cx) / max(1.0, float(rx)), (py - cy) / max(1.0, float(ry))
        score = -0.50 * nx - 0.84 * ny + ((((px + seed) // 2) % 2) * 0.16 if ny > -0.1 else 0.0)
        if (px, py + 1) not in cap_pts and ny >= 0.22:
            mc.P(px, py, "glow_cyan", 2 if (((px + seed) // 2) % 2 == 0 and nx < 0.35) else 0)
        elif (px + 1, py) not in cap_pts and nx > 0.45 and ny > -0.25:
            mc.P(px, py, "glow_cyan", 1)
        else:
            mc.P(px, py, "glow_cyan", 5 if score > 0.42 else (4 if score > 0.02 else (3 if score > -0.40 else 2)))

    if rx >= 4:
        mc.R(cx - rx // 2, cy - max(1, ry // 2), min(3, rx - 2), 1, "spring_water", 6)
        if ry >= 3:
            mc.R(cx - rx // 2, cy - max(1, ry // 2) + 1, 2, 1, "spring_water", 6)


def build_moonlight_fungi_v2() -> MaterialCanvas:
    """Variant B: Left-peak 6-cap diagonal crescent cascade rising from an asymmetric left root knee."""
    mc = MaterialCanvas(32, 32, RAMPS)
    draw_cyl_limb(
        mc,
        [(1.5, 25.5, 2.2), (8.0, 20.5, 3.4), (15.5, 22.5, 3.1), (24.0, 23.5, 2.9), (29.5, 26.5, 1.9)],
        mat="oak_bark",
        tones=(2, 1, 0, 0),
    )
    draw_cyl_limb(mc, [(8.0, 21.5, 2.6), (5.5, 26.5, 2.1), (3.5, 28.5, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(14.5, 23.0, 2.3), (12.0, 27.5, 2.0), (10.0, 29.0, 1.4)], mat="oak_bark", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(22.0, 23.5, 2.5), (25.0, 27.5, 2.1), (27.5, 29.0, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0))
    mc.R(8, 24, 5, 4, "red_cedar", 0)
    mc.R(16, 25, 6, 3, "red_cedar", 0)

    for cx, cy, tw, th, mat, t in (
        (8, 20, 7, 3, "oak_foliage", 2),
        (15, 22, 8, 3, "oak_foliage", 1),
        (23, 22, 7, 3, "oak_foliage", 2),
        (5, 26, 5, 2, "oak_foliage", 1),
        (9, 19, 4, 2, "pine_teal", 3),
        (16, 21, 4, 2, "glow_cyan", 2),
        (24, 21, 4, 2, "pine_teal", 3),
    ):
        paint_tuft(mc, cx, cy, tw, th, mat, t, shape=cx + cy)

    # 6 Y-staggered bioluminescent caps cascading from tall upper-left sovereign down to lower-right
    draw_glow_mushroom(mc, 10, 5, 6, 3, [(10.0, 7.0, 0.9), (9.5, 13.5, 0.9), (9.0, 19.5, 1.1)], seed=13)
    draw_glow_mushroom(mc, 19, 8, 4, 3, [(19.0, 10.0, 0.8), (18.0, 16.0, 0.8), (17.0, 21.5, 1.0)], seed=27)
    draw_glow_mushroom(mc, 25, 11, 5, 3, [(25.0, 13.0, 0.8), (24.0, 17.5, 0.9), (23.0, 22.0, 1.0)], seed=39)
    draw_glow_mushroom(mc, 6, 13, 4, 3, [(6.5, 15.0, 0.7), (7.0, 19.5, 0.8), (7.5, 24.0, 0.9)], seed=51)
    draw_glow_mushroom(mc, 15, 15, 5, 3, [(15.0, 17.0, 0.8), (14.5, 21.0, 0.9), (14.0, 24.5, 1.1)], seed=63)
    draw_glow_mushroom(mc, 22, 19, 4, 2, [(22.0, 20.5, 0.7), (21.5, 23.0, 0.8), (21.0, 25.5, 0.9)], seed=75)

    mc.R(8, 20, 3, 1, "glow_cyan", 3)
    mc.R(13, 25, 3, 1, "glow_cyan", 3)
    mc.R(20, 25, 3, 1, "glow_cyan", 2)
    mc.R(23, 22, 3, 1, "pine_teal", 4)
    mc.foot_shadow(3, 28, 25, h=2, mat="glow_cyan", t=0)
    mc.foot_shadow(8, 29, 18, h=2, mat="oak_foliage", t=0)
    return mc


def build_moonlight_fungi_v3() -> MaterialCanvas:
    """Variant C: Sunken V-hollow root cradle sprouting a central lantern umbrella & wide flanking caps."""
    mc = MaterialCanvas(32, 32, RAMPS)
    draw_cyl_limb(
        mc,
        [(2.0, 24.5, 2.4), (7.5, 21.0, 3.1), (13.0, 23.5, 2.7), (19.0, 23.5, 2.7), (25.0, 21.0, 3.1), (29.5, 25.5, 2.1)],
        mat="oak_bark",
        tones=(2, 1, 0, 0),
    )
    draw_cyl_limb(mc, [(7.5, 22.0, 2.4), (6.0, 27.0, 2.0), (4.0, 29.0, 1.5)], mat="red_cedar", tones=(2, 1, 0, 0))
    draw_cyl_limb(mc, [(15.5, 24.0, 2.6), (16.0, 28.0, 2.2)], mat="red_cedar", tones=(1, 1, 0, 0))
    draw_cyl_limb(mc, [(24.5, 22.0, 2.4), (26.0, 27.0, 2.0), (28.0, 29.0, 1.5)], mat="oak_bark", tones=(2, 1, 0, 0))
    mc.R(11, 23, 10, 5, "red_cedar", 0)

    for cx, cy, tw, th, mat, t in (
        (8, 20, 6, 3, "oak_foliage", 2),
        (16, 23, 9, 3, "oak_foliage", 1),
        (24, 20, 6, 3, "oak_foliage", 2),
        (10, 25, 6, 2, "oak_foliage", 1),
        (22, 25, 6, 2, "oak_foliage", 1),
        (8, 19, 4, 2, "pine_teal", 3),
        (16, 22, 5, 2, "glow_cyan", 2),
        (24, 19, 4, 2, "pine_teal", 3),
    ):
        paint_tuft(mc, cx, cy, tw, th, mat, t, shape=cx + cy)

    # Central tall lantern sovereign + 4 cleanly separated multi-tiered radial sibling caps
    draw_glow_mushroom(mc, 15, 5, 6, 3, [(15.0, 7.0, 0.9), (15.0, 14.5, 0.9), (15.5, 22.5, 1.1)], seed=17)
    draw_glow_mushroom(mc, 24, 9, 5, 3, [(24.0, 11.0, 0.8), (23.0, 16.0, 0.8), (22.5, 20.5, 1.0)], seed=31)
    draw_glow_mushroom(mc, 6, 12, 4, 3, [(6.5, 14.0, 0.8), (7.5, 18.5, 0.9), (8.0, 23.0, 1.0)], seed=59)
    draw_glow_mushroom(mc, 14, 14, 5, 3, [(14.0, 16.0, 0.8), (14.0, 20.0, 0.9), (14.5, 23.5, 1.0)], seed=43)
    draw_glow_mushroom(mc, 23, 17, 5, 3, [(23.0, 19.0, 0.8), (22.0, 22.5, 0.9), (21.5, 25.5, 1.0)], seed=71)

    mc.R(14, 23, 3, 1, "glow_cyan", 3)
    mc.R(8, 24, 3, 1, "glow_cyan", 2)
    mc.R(20, 25, 3, 1, "glow_cyan", 3)
    mc.R(7, 19, 3, 1, "pine_teal", 4)
    mc.foot_shadow(3, 28, 26, h=2, mat="glow_cyan", t=0)
    mc.foot_shadow(8, 29, 17, h=2, mat="oak_foliage", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-fungi-morel-cluster (-v2 & -v3)
#    Base ref: bd_eco_b87/pieces/bd-eco-fungi-morel-cluster.png (32x16, 2x1)
# ═══════════════════════════════════════════════════════════════════════════


def draw_moss_bed_low(mc: MaterialCanvas, tufts: Sequence[tuple[int, int, int, int, str, int]], shadow_y: int) -> None:
    """Build a jagged stepped 3/4 forest-floor moss & humus bed for 32x16 fungi clusters."""
    for idx, (cx, cy, w, h, mat, tone) in enumerate(tufts):
        paint_tuft(mc, cx, cy, w, h, mat, tone, shape=idx)
    xs = [x for x in range(mc.w) if any(mc.on(x, y) for y in range(max(0, shadow_y - 3), min(mc.h, shadow_y + 1)))]
    if xs:
        x0, x1 = min(xs), max(xs)
        for px in range(x0 + 1, x1):
            if not mc.on(px, shadow_y):
                mc.P(px, shadow_y, "oak_foliage", 0)
            elif shadow_y + 1 < mc.h and not mc.on(px, shadow_y + 1) and (px - x0) % 5 != 0:
                mc.P(px, shadow_y + 1, "oak_foliage", 0)


def draw_morel(mc: MaterialCanvas, cx: int, base_y: int, cap_w: int, cap_h: int, stem_h: int, seed: int) -> None:
    """Sculpt one chunky 3/4 honeycomb-pitted warm-tan morel mushroom on a stout cream stem."""
    for dx in range(-cap_w // 2, cap_w // 2 + 1):
        if mc.on(cx + dx, base_y):
            mc.P(cx + dx, base_y, "oak_foliage", 0 if dx >= 0 else 1)

    stem_w = 3 if cap_w <= 6 else 4
    sx0, sy0 = cx - stem_w // 2, base_y - stem_h
    for dy in range(stem_h):
        for dx in range(stem_w):
            rel = dx / max(1.0, float(stem_w - 1))
            t = (3 if rel < 0.4 else 1) if dy == 0 else (6 if rel < 0.34 else (4 if rel < 0.72 else 2))
            mc.P(sx0 + dx, sy0 + dy, "birch_cream", t)

    cap_bot, cap_top = sy0, sy0 - cap_h + 1
    cap_pts: set[tuple[int, int]] = set()
    for py in range(cap_top, cap_bot + 1):
        v = (py - cap_top) / max(1.0, float(cap_h - 1))
        half_w = max(1.5, (cap_w * 0.53) * math.sin(min(1.0, v * 0.84 + 0.20) * math.pi * 0.78))
        rib = 0.42 if ((py + seed) // 2) % 2 == 1 and 0.18 < v < 0.90 else 0.0
        for px in range(int(math.ceil(cx - half_w - rib)), int(math.floor(cx + half_w + rib)) + 1):
            if 0 <= px < mc.w and 0 <= py < mc.h:
                cap_pts.add((px, py))

    for px, py in cap_pts:
        nx = (px - cx) / max(1.0, cap_w * 0.5)
        ny = (py - (cap_top + cap_bot) * 0.5) / max(1.0, cap_h * 0.5)
        lit = -0.60 * nx - 0.55 * ny
        is_bot, is_rt = (px, py + 1) not in cap_pts, (px + 1, py) not in cap_pts
        if is_bot and nx > -0.25:
            mc.P(px, py, "oak_bark", 1 if nx < 0.3 else 0)
        elif is_rt and nx > 0.45 and ny > -0.25:
            mc.P(px, py, "red_cedar", 1)
        elif lit > 0.36:
            mc.P(px, py, "birch_cream", 4)
        else:
            mc.P(px, py, "red_cedar", 6 if lit > -0.02 else (5 if lit > -0.38 else 3))

    for r_idx, py in enumerate(range(cap_top + 1, cap_bot, 2)):
        offset = ((r_idx + seed) % 2) - (cap_w // 2) + 1
        for px in range(cx + offset, cx + cap_w // 2, 3):
            if (px + 1, py) in cap_pts and (px + 2, py) in cap_pts:
                cells = [(px, py), (px + 1, py)]
                if all(c in cap_pts and (c[0], c[1] - 1) in cap_pts and (c[0], c[1] + 1) in cap_pts for c in cells):
                    nx = (px - cx) / max(1.0, cap_w * 0.5)
                    mc.P(px, py, "oak_bark", 1 if nx < -0.1 else 0)
                    mc.P(px + 1, py, "red_cedar", 2 if nx < -0.1 else 1)


def build_morel_cluster_v2() -> MaterialCanvas:
    """Variant B: Right-dominant hero morel + mid-left sibling + foreground trio (5 staggered morels)."""
    mc = MaterialCanvas(32, 16, RAMPS)
    draw_moss_bed_low(
        mc,
        [
            (9, 11, 8, 3, "moss_olive", 3),
            (20, 11, 9, 3, "moss_olive", 2),
            (6, 13, 7, 3, "moss_olive", 4),
            (15, 13, 10, 3, "oak_foliage", 3),
            (25, 13, 8, 3, "oak_foliage", 2),
            (9, 14, 8, 2, "oak_foliage", 2),
            (18, 14, 10, 2, "oak_foliage", 1),
            (6, 14, 5, 2, "oak_bark", 0),
        ],
        shadow_y=15,
    )
    draw_morel(mc, cx=9, base_y=12, cap_w=7, cap_h=7, stem_h=2, seed=2)
    draw_morel(mc, cx=21, base_y=12, cap_w=8, cap_h=8, stem_h=3, seed=1)
    draw_morel(mc, cx=5, base_y=14, cap_w=6, cap_h=5, stem_h=2, seed=0)
    draw_morel(mc, cx=15, base_y=14, cap_w=8, cap_h=7, stem_h=2, seed=3)
    draw_morel(mc, cx=26, base_y=14, cap_w=6, cap_h=5, stem_h=2, seed=4)
    paint_tuft(mc, 10, 14, 4, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 21, 14, 4, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 15, 15, 6, 1, "oak_foliage", 1, shape=2)
    return mc


def build_morel_cluster_v3() -> MaterialCanvas:
    """Variant C: Tall central-king spire quartet flanked by compact siblings & mossy bark root chip."""
    mc = MaterialCanvas(32, 16, RAMPS)
    draw_moss_bed_low(
        mc,
        [
            (10, 11, 8, 3, "moss_olive", 3),
            (19, 11, 9, 3, "moss_olive", 2),
            (6, 13, 7, 3, "moss_olive", 4),
            (16, 13, 11, 3, "oak_foliage", 3),
            (25, 13, 8, 3, "oak_foliage", 2),
            (8, 14, 8, 2, "oak_foliage", 2),
            (17, 14, 9, 2, "oak_foliage", 1),
            (24, 14, 6, 2, "oak_bark", 1),
        ],
        shadow_y=15,
    )
    draw_morel(mc, cx=7, base_y=12, cap_w=7, cap_h=7, stem_h=2, seed=3)
    draw_morel(mc, cx=15, base_y=13, cap_w=9, cap_h=9, stem_h=2, seed=0)
    draw_morel(mc, cx=24, base_y=13, cap_w=7, cap_h=7, stem_h=2, seed=2)
    draw_morel(mc, cx=11, base_y=14, cap_w=6, cap_h=5, stem_h=2, seed=1)
    # Chunky mossy oak-bark twig chip anchoring foreground right
    mc.R(19, 13, 4, 2, "oak_bark", 1)
    mc.R(19, 13, 2, 1, "oak_bark", 2)
    paint_tuft(mc, 7, 14, 4, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 17, 14, 4, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 25, 14, 4, 2, "moss_olive", 3, shape=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("bd-eco-fungi-redcap-family-v2.png", build_redcap_family_v2(), "bd_eco_b29/pieces/bd-eco-fungi-redcap-family.png"),
        ("bd-eco-fungi-redcap-family-v3.png", build_redcap_family_v3(), "bd_eco_b29/pieces/bd-eco-fungi-redcap-family.png"),
        ("bd-eco-fungi-moonlight-glow-v2.png", build_moonlight_fungi_v2(), "bd_eco_b85/pieces/bd-eco-fungi-moonlight-glow.png"),
        ("bd-eco-fungi-moonlight-glow-v3.png", build_moonlight_fungi_v3(), "bd_eco_b85/pieces/bd-eco-fungi-moonlight-glow.png"),
        ("bd-eco-fungi-morel-cluster-v2.png", build_morel_cluster_v2(), "bd_eco_b87/pieces/bd-eco-fungi-morel-cluster.png"),
        ("bd-eco-fungi-morel-cluster-v3.png", build_morel_cluster_v3(), "bd_eco_b87/pieces/bd-eco-fungi-morel-cluster.png"),
    ]
    for fname, canvas, base_rel in targets:
        p = save_with_base_cell_mask(canvas, OUT_DIR / fname, base_rel)
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
