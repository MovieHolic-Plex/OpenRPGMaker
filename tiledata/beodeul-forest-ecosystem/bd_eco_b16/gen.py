#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b16 (1 sprite)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b16/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft/slab pad with optional corner notches."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp stepped Keyaki leaf/moss cluster centered at (cx, cy)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            c.P(x0 + dx, y0 + dy, mat, t)


def draw_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "bark",
    lit_bias: int = 0,
    cast_stone_shadow: bool = False,
) -> None:
    """Sculpt a chunky >=3-9px tapered 3/4 trunk, bough, or cascading root with bark plates."""
    if cast_stone_shadow:
        for idx in range(len(pts) - 1):
            x0, y0, r0 = pts[idx]
            x1, y1, r1 = pts[idx + 1]
            steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
            for s in range(steps + 1):
                u = s / steps
                cx, cy = x0 + (x1 - x0) * u + 1.6, y0 + (y1 - y0) * u + 1.2
                rad = r0 + (r1 - r0) * u
                for py in range(int(cy - rad * 0.6), int(cy + rad * 0.7) + 1):
                    for px in range(int(cx - rad * 0.5), int(cx + rad) + 1):
                        g = c.get(px, py)
                        if g and g[0] in ("stone", "moss"):
                            c.P(px, py, g[0], 0)

    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.8), 2)
        horiz = abs(x1 - x0) > abs(y1 - y0) * 1.15
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span, vspan = max(1.0, float(ix1 - ix0)), max(1.0, float(iy1 - iy0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.72)
                    if nx * nx + ny * ny > 1.04:
                        continue
                    rel = ((py - iy0) / vspan * 0.65 + (px - ix0) / span * 0.35) if horiz else ((px - ix0) / span)
                    plate = ((py // 4) + (px // 3)) % 3
                    if rel < 0.28:
                        tone = 3 + lit_bias
                    elif rel < 0.58:
                        tone = (3 if plate == 0 and rel < 0.44 else 2) + lit_bias
                    elif rel < 0.82:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(3, tone)))


def sculpt_keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt an organic serrated Keyaki/Oak foliage lobe from stepped 3-7px leaf-tuft pads."""
    # Overlapping serrated leaf-tuft pads give rounded-stepped broadleaf silhouette (never boxy bricks)
    sub_pads = [
        (0, 0, int(rx * 1.45), int(ry * 1.35)),
        (-rx // 2, 0, rx, int(ry * 1.05)),
        (rx // 2, 1, rx, int(ry * 1.0)),
        (-2, -ry // 2, int(rx * 1.15), ry),
        (1, ry // 2, int(rx * 1.1), ry - 1),
        (-rx + 3, 2, 6, max(4, ry - 2)),
        (-rx + 5, -3, 6, max(4, ry - 2)),
        (rx - 3, 2, 6, max(4, ry - 2)),
        (rx - 5, -2, 5, max(4, ry - 3)),
        (-rx // 3, -ry + 2, max(5, rx - 3), 4),
        (rx // 4, -ry + 3, max(4, rx - 5), 4),
        (-2, ry - 2, max(5, rx - 3), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, pw, ph) in enumerate(sub_pads):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 1 else 0
        jy = ((seed + idx * 3) % 3) - 1 if idx >= 3 else 0
        bw, bh = max(4, pw), max(3, ph)
        bx, by = cx + ox + jx - bw // 2, cy + oy + jy - bh // 2
        for dy in range(bh):
            for dx in range(bw):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 8 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    lobe_pts.add((px, py))

    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and c.on(px, py - 1):
                g = c.get(px, py - 1)
                if g and g[0] == "foliage":
                    c.P(px, py - 1, "foliage", max(0, g[1] - 2))
                g2 = c.get(px, py - 2)
                if g2 and g2[0] == "foliage":
                    c.P(px, py - 2, "foliage", max(1, g2[1] - 1))
            if (px - 1, py) not in lobe_pts and c.on(px - 1, py) and py > cy - 2:
                g = c.get(px - 1, py)
                if g and g[0] == "foliage":
                    c.P(px - 1, py, "foliage", max(0, g[1] - 2))

    for (px, py) in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + ((py + seed // 2) // 2)) % 4
        score = -0.56 * nx - 0.80 * ny + (jag - 1.5) * 0.14
        t = (5 if sun_crown else 4) if score > 0.62 else 4 if score > 0.18 else 3 if score > -0.20 else 2 if score > -0.55 else 1
        _, ct = tex_cluster(px, py, "foliage", t + tone_shift, s=seed + 19, scale=3, amt=0.30)
        tone = max(1, min(5, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.26) or (is_rt and nx > 0.34 and ny > -0.05):
            tone = 0 if (ny > 0.58 or (nx > 0.58 and ny > 0.22)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "foliage", tone)

    # Stepped foreground Keyaki leaf-tuft clusters (breaks wide zones into crisp 3-5px leaf clumps)
    tufts = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 2, min(5, 5 + tone_shift) if sun_crown else 4),
        (0, -ry // 2 + 1, 4, 2, min(5, 5 + tone_shift) if sun_crown else 4),
        (-rx // 3, -1, 5, 3, max(3, min(4, 4 + tone_shift))),
        (3, -2, 5, 2, max(2, min(4, 3 + tone_shift))),
        (-2, 2, 5, 3, max(2, min(3, 3 + tone_shift))),
        (rx // 2 - 2, 2, 4, 3, max(1, min(3, 2 + tone_shift))),
        (0, ry // 2 + 1, 5, 2, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox, cy + oy) in lobe_pts:
            paint_tuft(c, cx + ox, cy + oy, tw, th, "foliage", tt, shape=seed + idx)


def sculpt_throne_boulder(c: MaterialCanvas) -> None:
    """Sculpt a monumental 3/4 faceted mossy slate boulder with broad exposed sunlit top crown."""
    rock_poly = [
        (14, 59), (24, 54), (44, 52), (60, 53), (68, 58),
        (72, 66), (71, 78), (68, 85), (58, 88), (47, 90),
        (32, 90), (19, 89), (11, 86), (8, 78), (9, 67),
    ]

    def shade_rock(x: int, y: int) -> tuple[str, int]:
        brow_y = 66 + int(round(2.0 * math.sin((x - 16) / 14.0))) - (1 if x < 17 else 0)
        if y <= brow_y:
            # Broad 3/4 sunlit slate top terrace (#d9d2be & #b4c8b0, matching eco-root-boulder-3x3)
            base = 4 if (x < 62 and y < brow_y) else 3
            if x >= 65:
                base = 2
            _, t = tex_cluster(x, y, "stone", base, s=31, scale=4, amt=0.25)
            if y == brow_y and 12 <= x <= 64:
                return ("stone", 4 if x < 58 else 3)
            return ("stone", max(2, min(4, t)))

        if y == brow_y + 1 and 11 <= x <= 68:
            return ("stone", 1 if x < 52 else 0)

        base = 3 if (x < 22 and y < 76) or (47 <= x <= 56 and y < 74) else (2 if x < 58 and y < 81 else 1)
        if x >= 61:
            base = 1 if (y < 79 and x < 68) else 0
        _, t = tex_cluster(x, y, "stone", base, s=47, scale=4, amt=0.26)
        tone = max(0, min(4, t))
        if y >= 88 or (x >= 68 and y >= 71) or (y >= 85 and x >= 60):
            tone = 0
        elif y >= 86 and x >= 19:
            tone = min(tone, 1)
        return ("stone", tone)

    c.poly(rock_poly, shade_rock)

    # Stepped left & mid-right 3/4 rock shelves + diagonal slate fracture crevices
    pad(c, 10, 71, 12, 3, "stone", 4, notch=3)
    pad(c, 10, 74, 12, 2, "stone", 1, notch=0)
    pad(c, 49, 73, 12, 2, "stone", 4, notch=3)
    pad(c, 49, 75, 12, 2, "stone", 1, notch=0)
    for step in range(7):
        c.R(21 + step, 70 + step * 2, 2, 2, "stone", 0)
        c.R(19 + step, 71 + step * 2, 2, 2, "stone", 3 if step < 4 else 2)
    for step in range(6):
        c.R(58 + step, 68 + step * 2, 2, 2, "stone", 0)

    # Natural tapered 3/4 rocky grotto cleft (narrower arched apex y=74, wider base y=89 + 3px lit inner cheek)
    for dy in range(15):
        gy = 74 + dy
        gx0 = 33 - min(3, dy // 3)
        gw = 5 + min(6, (dy * 2) // 3)
        c.HL(gx0, gy, gw, "foliage", 0)
        if dy >= 2:
            c.HL(gx0, gy, 2, "stone", 2 if dy < 11 else 1)  # 3D inner left rock soffit thickness
            c.P(gx0 + 2, gy, "stone", 1 if dy < 9 else 0)

    # Stepped mossy saddle cushion under the off-center trunk (leaving bright right boulder top exposed!)
    pad(c, 19, 55, 25, 9, "moss", 2, notch=15)
    pad(c, 20, 54, 22, 7, "moss", 3, notch=15)
    pad(c, 18, 55, 12, 5, "moss", 4, notch=5)
    pad(c, 20, 55, 6, 3, "moss", 5, notch=1)
    for mx, mh, mt in ((18, 4, 4), (23, 5, 3), (42, 4, 3)):
        pad(c, mx, 63, 4, mh, "moss", mt, notch=12)

    # Mossy left ledge cushion + 2-3px woodland violet blooms
    pad(c, 11, 69, 9, 3, "moss", 3, notch=3)
    pad(c, 12, 68, 5, 2, "moss", 4, notch=1)
    c.R(13, 70, 2, 2, "bloom", 2)
    c.R(15, 70, 2, 2, "bloom", 1)
    c.R(14, 69, 2, 1, "bloom", 3)


def clean_and_polish(c: MaterialCanvas) -> None:
    """Close 1px interior pinholes and merge accidental 1px single-tone confetti."""
    for _ in range(2):
        for y in range(1, c.h - 1):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    nbs = [c.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                    valid = [g for g in nbs if g is not None]
                    if len(valid) == 4:
                        best = max(set(valid), key=valid.count)
                        c.P(x, y, best[0], best[1])
    for _ in range(2):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                nbs = [c.get(x + ox, y + oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
                same = [g for g in nbs if g is not None and g[0] == cur[0]]
                if len(same) >= 3 and all(g[1] != cur[1] for g in same):
                    best_t = max(set(g[1] for g in same), key=lambda t: sum(1 for g in same if g[1] == t))
                    fixes.append((x, y, cur[0], best_t))
        for x, y, mat, t in fixes:
            c.P(x, y, mat, t)


def generate_elder_boulder_throne() -> Path:
    """bd-eco-elder-boulder-throne (80x96 px = 5x6 tiles): Monumental 3/4 forest giant atop mossy boulder."""
    out_path = OUT_DIR / "bd-eco-elder-boulder-throne.png"
    c = MaterialCanvas(80, 96, RAMPS)

    sculpt_throne_boulder(c)

    # Ancient Gnarled Trunk seated slightly left-of-center (x=34) so sunlit right 3/4 boulder brow shines
    draw_limb(c, [(35.0, 35.0, 5.8), (34.0, 44.0, 6.5), (34.5, 51.5, 7.6), (35.0, 57.5, 9.5)])
    draw_limb(c, [(32.0, 41.5, 4.4), (25.0, 34.5, 3.6), (18.5, 29.0, 2.8)])
    draw_limb(c, [(35.5, 37.0, 4.3), (38.0, 27.5, 3.4), (40.0, 20.0, 2.7)])
    draw_limb(c, [(38.5, 42.0, 4.3), (47.5, 35.0, 3.5), (56.0, 29.5, 2.7)], lit_bias=-1)
    # Bark burl knot hollow on trunk
    pad(c, 32, 46, 5, 5, "bark", 1, notch=15)
    pad(c, 32, 46, 2, 4, "bark", 3, notch=1)
    c.R(34, 47, 2, 3, "bark", 0)

    # 5 Cascading Throne Roots gripping across the boulder & plunging to staggered Y-depths (y=86..91)
    draw_limb(c, [(27.5, 56.5, 3.2), (20.0, 60.5, 2.9), (16.0, 67.5, 2.7), (14.5, 77.0, 2.4), (13.5, 86.5, 2.2)], cast_stone_shadow=True)
    draw_limb(c, [(31.0, 57.5, 4.0), (26.5, 64.0, 3.6), (25.5, 73.0, 3.2), (24.5, 82.0, 2.8), (23.0, 89.5, 2.5)], cast_stone_shadow=True)
    draw_limb(c, [(25.5, 80.5, 2.3), (28.0, 86.5, 2.0), (28.5, 89.5, 1.9)], cast_stone_shadow=True)
    draw_limb(c, [(37.5, 58.0, 4.2), (41.5, 65.0, 3.8), (42.5, 74.5, 3.3), (42.0, 83.0, 2.9), (43.0, 90.5, 2.7)], cast_stone_shadow=True)
    draw_limb(c, [(41.5, 57.0, 3.4), (48.5, 62.5, 3.1), (52.0, 71.5, 2.8), (53.5, 80.5, 2.5), (54.5, 88.5, 2.3)], cast_stone_shadow=True)
    draw_limb(c, [(43.5, 55.5, 2.8), (54.5, 59.0, 2.5), (62.5, 66.5, 2.4), (65.0, 76.5, 2.2), (65.5, 85.5, 2.0)], lit_bias=-1, cast_stone_shadow=True)

    # Grounded mossy root-toe tufts & warm woodland toadstools/shelf fungi in the shaded grotto cleft
    for mx, my, mw, mt in ((19, 88, 4, 3), (46, 89, 5, 2), (57, 87, 4, 2)):
        pad(c, mx, my, mw, 2, "moss", mt, notch=3)
    c.R(34, 86, 2, 3, "fungi", 3)
    c.VL(36, 86, 3, "fungi", 2)
    pad(c, 32, 83, 6, 3, "fungi", 2, notch=3)
    c.R(33, 83, 3, 2, "fungi", 3)
    c.HL(32, 85, 6, "fungi", 1)
    c.R(38, 87, 2, 2, "fungi", 2)
    pad(c, 37, 85, 4, 2, "fungi", 1, notch=2)
    pad(c, 44, 77, 5, 2, "fungi", 2, notch=2)
    c.R(44, 77, 3, 1, "fungi", 3)

    c.shift_rect(16, 28, 46, 12, -1)
    c.shift_rect(22, 32, 30, 7, -1)

    # 8 Asymmetric Overlapping Keyaki/Oak Canopy Lobes (organic silhouette + peek-through bough fork)
    sculpt_keyaki_lobe(c, 43, 26, 17, 10, seed=11, tone_shift=-1, sun_crown=False)
    sculpt_keyaki_lobe(c, 14, 32, 11, 9, seed=23, tone_shift=0, sun_crown=True)
    sculpt_keyaki_lobe(c, 64, 29, 12, 10, seed=37, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_keyaki_lobe(c, 21, 20, 13, 10, seed=41, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_keyaki_lobe(c, 56, 18, 13, 9, seed=53, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_keyaki_lobe(c, 40, 12, 16, 9, seed=67, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_keyaki_lobe(c, 26, 27, 12, 8, seed=79, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_keyaki_lobe(c, 50, 27, 12, 8, seed=97, tone_shift=0, crevice_top=True, sun_crown=True)

    # Peek-through shaded fork window linking massive trunk to upper crown
    pad(c, 33, 33, 6, 4, "foliage", 0, notch=3)
    draw_limb(c, [(33.5, 36.5, 2.8), (29.5, 33.5, 2.1)], lit_bias=-1)
    draw_limb(c, [(37.0, 36.5, 2.6), (41.0, 34.0, 2.0)], lit_bias=-1)

    clean_and_polish(c)

    # Grounded 2px opaque contact shadow tucked under staggered boulder & root toes
    c.foot_shadow(10, 87, 13, h=2, mat="foliage", t=0)
    c.foot_shadow(18, 90, 39, h=2, mat="foliage", t=0)
    c.foot_shadow(38, 91, 9, h=2, mat="foliage", t=0)
    c.foot_shadow(56, 88, 13, h=2, mat="foliage", t=0)
    return c.save(out_path)


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Generated {generate_elder_boulder_throne()}")
