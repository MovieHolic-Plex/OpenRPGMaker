#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b49 (2 sprites).

Generates ONLY the 2 target sprites into bd_eco_b49/pieces/<id>.png:
  - bd-eco-grove-fallen-giant-stand.png (96x64, 6x4 tiles, 버들 도복거목과 후계림 군상)
  - bd-eco-arch-wisteria-tunnel.png     (96x80, 6x5 tiles, 버들 보라 등나무 생목 꽃터널)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
sys.path.insert(0, f"{REPO_ROOT}/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b49/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
    birch: bool = False,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, twisting vine, or root flare."""
    hi = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.68)), int(math.ceil(cy + rad * 0.68))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.72)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if birch:
                        base = 6 if rel < 0.28 else 5 if rel < 0.56 else 3 if rel < 0.78 else 1
                        if plate == 1 and 0.32 < rel < 0.62:
                            base -= 1
                        c.P(px, py, mat, max(0, min(hi, base + lit_bias)))
                    else:
                        if rel < 0.26:
                            base = hi
                        elif rel < 0.56:
                            base = hi if (plate == 0 and rel < 0.42) else hi - 1
                        elif rel < 0.82:
                            base = 1 if (rad >= 3.0 and plate == 2 and 0.55 < rel < 0.72) else max(1, hi - 3)
                        else:
                            base = 0
                        c.P(px, py, mat, max(0, min(hi, base + lit_bias)))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "oak_foliage",
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one jagged 3D multi-tuft Keyaki/Broadleaf/Blossom lobe with stepped 2-5px shelves."""
    hi = c.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green", "wisteria_violet"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.56 * nx - 0.80 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = (hi if sun_crown else hi - 1) if score > 0.50 else (hi - 1) if score > 0.14 else max(2, hi - 2) if score > -0.22 else max(1, hi - 3) if score > -0.58 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 2 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/trunks inside an overlapping foreground volume halo for 3/4 depth."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None:
                if g[0] in ("oak_foliage", "lush_green", "moss_olive", "wisteria_violet", "oak_bark", "red_cedar", "birch_cream"):
                    c.P(px, py, g[0], 0 if d < 0.56 else min(g[1], 1))


def draw_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, mossy: bool = True) -> None:
    """Sculpt an organic multi-faceted 3/4 woodland slate stone (~40% sunlit top plane + front bevel)."""
    t1, t2, mid_x = max(3, int(round(h * 0.40))), max(4, int(round(h * 0.48))), x + (w * 5) // 9
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 1, y + 4), (x + w - 1, y + h - 2), (x + w - 3, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x, y + 4)],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [(x + 3, y + 1), (mid_x, y), (x + w - 3, y + 1), (x + w - 2, y + t1), (mid_x + 1, y + t2), (x + 2, y + t1), (x + 1, y + 3)],
        lambda px, py: ("slate_stone", 5 if (px - x) + (py - y) < (w // 2 + 2) else 4),
    )
    c.HL(x + 2, y + t1, max(2, mid_x - x - 2), "slate_stone", 4)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + t1 + 1, max(2, mid_x - x - 2), "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, max(2, x + w - mid_x - 2), "slate_stone", 0)
    c.HL(x + 2, y + h - 1, max(3, w - 4), "slate_stone", 0)
    if mossy and w >= 9:
        pad(c, x + 1, y, max(4, w // 2), 3, "moss_olive", 3, notch=3)
        c.R(x + 2, y, max(2, w // 3), 2, "moss_olive", 4)


def draw_fallen_patriarch_log(c: MaterialCanvas) -> None:
    """Sculpt a massive 3/4 diagonally-bridged cylindrical fallen patriarch trunk across x=5..90, y=38..59."""
    spine = [(14, 47, 7.6), (28, 47, 6.8), (45, 48, 6.5), (63, 50, 6.3), (79, 51, 5.9), (86, 51, 5.4)]
    for idx in range(len(spine) - 1):
        x0, y0, r0 = spine[idx]
        x1, y1, r1 = spine[idx + 1]
        steps = max(3, int(abs(x1 - x0) * 2.2))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ry = rad * 0.92
            for py in range(int(cy - ry), int(cy + ry) + 1):
                for px in range(int(cx - 2), int(cx + 3)):
                    if ((px - cx) / 2.6) ** 2 + ((py - cy) / max(1.0, ry)) ** 2 > 1.05:
                        continue
                    rel_y = (py - (cy - ry)) / max(1.0, 2.0 * ry)
                    furrow = ((px // 4) + (py // 2)) % 3
                    t = (4 if px < 68 else 3) if rel_y < 0.22 else (4 if (furrow == 0 and px < 58) else 3) if rel_y < 0.44 else (3 if furrow == 1 else 2) if rel_y < 0.68 else (0 if (furrow == 2 and 0.72 < rel_y < 0.84) else 1) if rel_y < 0.86 else 0
                    c.P(px, py, "oak_bark", t)

    # Uprooted left root-buttress plate, splayed ground roots, & snapped upper-right branch stub
    draw_limb(c, [(17, 44, 3.8), (10, 39, 2.8), (6, 37, 1.8)], mat="oak_bark", seed=5)
    draw_limb(c, [(16, 48, 4.0), (9, 48, 3.0), (5, 50, 2.0)], mat="oak_bark", seed=9)
    draw_limb(c, [(18, 52, 3.6), (11, 55, 2.7), (6, 57, 1.8)], mat="oak_bark", lit_bias=-1, seed=13)
    draw_limb(c, [(25, 52, 3.1), (23, 58, 2.2)], mat="oak_bark", lit_bias=-1, seed=17)
    draw_limb(c, [(58, 46, 2.5), (62, 42, 1.8)], mat="oak_bark", seed=21)
    c.R(61, 41, 3, 2, "red_cedar", 5)
    draw_limb(c, [(69, 54, 2.8), (73, 58, 2.1)], mat="oak_bark", lit_bias=-1, seed=25)

    # 3/4 Foreshortened fractured heartwood cross-section on right end (x=82..90, y=45..56)
    for py in range(45, 57):
        for px in range(82, 91):
            d = ((px - 86.0) / 3.8) ** 2 + ((py - 50.8) / 5.4) ** 2
            if d <= 1.05:
                mat_t = ("oak_bark", 1 if py < 50 else 0) if d > 0.76 else ("red_cedar", 6 if (py < 50 and px < 87) else 5 if py < 53 else 4) if d > 0.42 else ("red_cedar", 4 if py < 51 else 3) if d > 0.14 else ("red_cedar", 2)
                c.P(px, py, mat_t[0], mat_t[1])
    pad(c, 80, 45, 5, 2, "red_cedar", 6, notch=1)
    pad(c, 81, 47, 4, 2, "red_cedar", 5, notch=0)

    # Thick stepped 3/4 moss cushions blanketing the sunlit top plane of the fallen patriarch
    for idx, (mx, my, mw, mh) in enumerate([(17, 41, 13, 5), (27, 41, 16, 6), (41, 42, 15, 5), (54, 43, 13, 5), (66, 45, 12, 4)]):
        pad(c, mx, my + 1, mw, mh, "moss_olive", 2, notch=15)
        pad(c, mx + 1, my, mw - 2, mh - 1, "moss_olive", 3, notch=15)
        pad(c, mx + 1, my, max(4, mw - 5), max(2, mh - 2), "moss_olive", 4, notch=3)
        pad(c, mx + 2, my, max(3, mw // 3), 2, "moss_olive", 5, notch=1)
        pad(c, mx + 3 + (idx % 2) * 2, my + mh, 4, 2, "moss_olive", 1, notch=12)

    # Nurse-log sapling sprout + chunky 3/4 shelf bracket fungi (conks) on shaded front bark
    c.VL(41, 38, 5, "oak_bark", 2)
    c.VL(40, 39, 4, "oak_bark", 3)
    pad(c, 37, 35, 5, 3, "lush_green", 5, notch=3)
    pad(c, 38, 34, 4, 2, "lush_green", 6, notch=1)
    pad(c, 41, 36, 5, 3, "lush_green", 4, notch=2)
    for fx, fy in ((29, 48), (33, 50), (63, 52)):
        pad(c, fx, fy, 5, 2, "fungi_berry", 4, notch=3)
        c.R(fx + 1, fy, 3, 1, "fungi_berry", 5)
        c.HL(fx + 1, fy + 2, 3, "fungi_berry", 1)


def draw_wisteria_raceme(
    c: MaterialCanvas, cx: int, y_top: int, length: int, *, base_w: int = 5, lit: int = 0, inner: bool = False
) -> None:
    """Sculpt a chunky tapered hanging wisteria flower raceme from stepped 2-5px petal tiers (zero 1px beads)."""
    hi = c.ramp_len("wisteria_violet") - 1
    dy, step_idx = 0, 0
    while dy < length:
        prog = dy / max(1.0, float(length))
        w = max(2, int(round(base_w * (1.0 - 0.58 * prog))))
        th = 3 if (length - dy >= 4 and step_idx % 2 == 0) else 2
        x0 = cx - w // 2 + (-1 if (step_idx % 3 == 1 and w >= 3) else 0)
        if inner:
            t_main = 2 if prog < 0.35 else 1 if prog < 0.72 else 0
            t_hi, t_lo = min(3, t_main + 1), max(0, t_main - 1)
        else:
            raw = (hi if prog < 0.24 else hi - 1 if prog < 0.52 else hi - 2 if prog < 0.78 else hi - 3) + lit
            t_main = max(1, min(hi - 1, raw))
            t_hi, t_lo = max(2, min(hi, t_main + 1)), max(0, t_main - 1)

        pad(c, x0, y_top + dy, w, th, "wisteria_violet", t_main, notch=(3 if w >= 4 else 0))
        c.R(x0, y_top + dy, max(1, (w + 1) // 2), max(1, th - 1), "wisteria_violet", t_hi)
        if w >= 3:
            c.VL(x0 + w - 1, y_top + dy + (1 if th >= 3 else 0), max(1, th - 1), "wisteria_violet", t_lo)
        if step_idx > 0 and w >= 3 and not inner:
            c.HL(x0 + 1, y_top + dy, max(2, w - 2), "wisteria_violet", max(1, t_main - 1))
        dy += th
        step_idx += 1


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int, keep_open_rect: tuple[int, int, int, int] | None = None) -> None:
    """Close accidental 1px interior pinholes (outside portal openings) and remove 1px orphan confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if keep_open_rect and keep_open_rect[0] <= x <= keep_open_rect[2] and keep_open_rect[1] <= y <= keep_open_rect[3]:
                    continue
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                if (cur := c.get(x, y)) is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_fallen_giant_stand(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-fallen-giant-stand (96x64, 6x4): Mossy fallen patriarch bridged before young birches & oaks."""
    c = MaterialCanvas(96, 64, ramps)

    # 1. Woodland Floor Moss & Shaded Under-Bridge Fern Hollow (y=44..58)
    pad(c, 15, 45, 67, 6, "moss_olive", 1, notch=15)
    pad(c, 18, 44, 60, 4, "moss_olive", 2, notch=15)
    pad(c, 34, 53, 25, 5, "oak_foliage", 0, notch=15)
    for fx, ft in ((37, 2), (49, 1)):
        pad(c, fx, 54, 7, 3, "lush_green", ft, notch=3)
        c.R(fx + 1, 54, 4, 2, "lush_green", ft + 1)

    # 2. Back-Center Tall Twin Silver Birches (y_base=45..47, cx=46 & cx=57) + Crisp 2-3px Dark Lenticel Dashes
    keyaki_lobe(c, 53, 19, 10, 7, mat="lush_green", seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_limb(c, [(47, 46, 2.8), (46, 36, 2.4), (45, 25, 2.0), (43, 16, 1.6)], mat="birch_cream", seed=11, birch=True)
    draw_limb(c, [(45, 27, 1.8), (39, 20, 1.5)], mat="birch_cream", seed=15, birch=True)
    draw_limb(c, [(46, 26, 1.7), (52, 19, 1.4)], mat="birch_cream", lit_bias=-1, seed=19, birch=True)
    draw_limb(c, [(56, 47, 2.4), (58, 38, 2.1), (60, 28, 1.7)], mat="birch_cream", seed=23, birch=True)
    draw_limb(c, [(59, 30, 1.6), (65, 23, 1.3)], mat="birch_cream", lit_bias=-1, seed=27, birch=True)
    for lx, ly, lw in ((46, 31, 3), (45, 36, 3), (47, 40, 2), (57, 34, 2), (56, 39, 3)):
        c.HL(lx, ly, lw, "oak_bark", 1)
    c.R(45, 43, 5, 3, "oak_bark", 0)
    c.R(55, 44, 4, 3, "oak_bark", 0)

    for lx, ly, rx, ry, sd, ts, sun, sk in (
        (40, 20, 9, 6, 31, 0, True, True),
        (61, 24, 9, 6, 37, -1, False, True),
        (52, 14, 10, 6, 41, 0, True, False),
        (43, 11, 10, 7, 43, 0, True, False),
        (61, 17, 9, 6, 47, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, sun_crown=sun, lower_skirt=sk)
    c.R(45, 19, 2, 2, "birch_cream", 4)
    c.R(58, 22, 2, 2, "birch_cream", 3)

    # 3. Left-Mid & Right-Mid Vigorous Young Oaks (staggered forward in Y-depth at cx=22 & cx=76)
    cast_overlap_crevice(c, 33, 21, 8, 10)
    draw_limb(c, [(23, 47, 3.4), (22, 39, 2.9), (22, 31, 2.5)], mat="oak_bark", seed=53)
    draw_limb(c, [(21, 32, 2.2), (14, 25, 1.8)], mat="oak_bark", seed=57)
    draw_limb(c, [(23, 32, 2.1), (29, 25, 1.7)], mat="oak_bark", lit_bias=-1, seed=61)
    c.R(21, 33, 3, 2, "oak_bark", 0)
    for lx, ly, rx, ry, sd, ts, sun, sk in (
        (13, 26, 9, 6, 67, 0, True, True),
        (28, 26, 9, 6, 71, -1, False, True),
        (13, 18, 9, 6, 73, 0, True, False),
        (28, 18, 9, 6, 79, 0, True, False),
        (20, 12, 10, 6, 83, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, rx, ry, mat="oak_foliage", seed=sd, tone_shift=ts, sun_crown=sun, lower_skirt=sk)
    c.R(19, 22, 2, 2, "oak_bark", 2)

    cast_overlap_crevice(c, 67, 27, 8, 9)
    draw_limb(c, [(75, 49, 3.0), (76, 41, 2.6), (77, 34, 2.2)], mat="oak_bark", seed=89)
    draw_limb(c, [(75, 35, 1.9), (70, 29, 1.5)], mat="oak_bark", seed=93)
    draw_limb(c, [(78, 35, 1.9), (83, 30, 1.5)], mat="oak_bark", lit_bias=-1, seed=97)
    for lx, ly, rx, ry, sd, ts, sun, sk in (
        (83, 31, 8, 6, 101, -1, False, True),
        (71, 31, 8, 6, 103, 0, True, True),
        (82, 24, 8, 6, 107, 0, True, False),
        (73, 22, 9, 6, 109, 0, True, False),
    ):
        keyaki_lobe(c, lx, ly, rx, ry, mat="oak_foliage", seed=sd, tone_shift=ts, sun_crown=sun, lower_skirt=sk)
    c.R(76, 28, 2, 2, "oak_bark", 2)

    for tx, ty, tw, th, tm, tt in ((38, 5, 6, 3, "lush_green", 6), (45, 5, 5, 2, "lush_green", 6), (14, 7, 6, 3, "oak_foliage", 5), (7, 14, 5, 3, "oak_foliage", 5), (68, 17, 5, 3, "oak_foliage", 5)):
        pad(c, tx, ty, tw, th, tm, tt, notch=3)

    # 4. Deep Overlap Crevice + Foreground Massive Mossy Fallen Patriarch Trunk
    for sx in (22, 38, 54, 72):
        cast_overlap_crevice(c, sx, 46, 12, 6)
    draw_fallen_patriarch_log(c)
    draw_moss_boulder(c, 11, 50, 12, 8, mossy=True)
    pad(c, 74, 56, 7, 3, "lush_green", 3, notch=3)
    pad(c, 75, 55, 5, 2, "lush_green", 5, notch=1)

    polish_canvas(c, pinhole_max_y=53)
    c.foot_shadow(5, 57, 29, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(59, 58, 29, h=2, mat="oak_foliage", t=0)
    return c


def build_wisteria_tunnel(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-arch-wisteria-tunnel (96x80, 6x5): Walkable 3/4 living archway of intertwined trunks & wisteria curtains."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Recessed Back Tunnel Arch Rib (y_base=66, inner piers & deep indigo interior wisteria curtains)
    pad(c, 23, 63, 13, 4, "moss_olive", 1, notch=15)
    pad(c, 60, 63, 13, 4, "moss_olive", 1, notch=15)
    draw_limb(
        c,
        [(29, 65, 3.0), (28, 54, 2.8), (30, 42, 2.7), (37, 33, 2.6), (48, 30, 2.6), (59, 33, 2.6), (66, 42, 2.7), (68, 54, 2.8), (67, 65, 3.0)],
        mat="oak_bark",
        lit_bias=-2,
        seed=7,
    )
    for rx, ry, rlen in ((31, 34, 15), (36, 31, 14), (41, 29, 13), (47, 28, 12), (53, 29, 13), (59, 31, 14), (65, 34, 15)):
        draw_wisteria_raceme(c, rx, ry, rlen, base_w=4, inner=True)

    # 2. Foreground Braided Living Arch Pillars (staggered 9px lower at y_base=75, clear portal x=33..63!)
    for mx, mw in ((10, 22), (64, 22)):
        pad(c, mx, 71, mw, 5, "moss_olive", 1, notch=15)
        pad(c, mx + 2, 69, mw - 4, 5, "moss_olive", 2, notch=15)
        pad(c, mx + 3, 69, mw // 2, 3, "moss_olive", 4, notch=3)
    draw_moss_boulder(c, 22, 69, 9, 6, mossy=True)
    draw_moss_boulder(c, 65, 69, 9, 6, mossy=True)

    # Helical intertwined oak_bark trunks + red_cedar wisteria liana vines with crossover crevices
    draw_limb(c, [(14, 75, 2.4), (19, 73, 4.0), (17, 63, 3.5), (22, 52, 3.3), (18, 41, 3.2), (24, 31, 3.1), (35, 24, 3.0), (48, 22, 2.9)], mat="oak_bark", seed=17)
    draw_limb(c, [(20, 72, 2.6), (25, 75, 1.9)], mat="oak_bark", lit_bias=-1, seed=19)
    draw_limb(c, [(23, 74, 2.4), (22, 65, 2.3), (16, 56, 2.3), (23, 46, 2.2), (19, 36, 2.2), (29, 27, 2.1), (43, 24, 2.0)], mat="red_cedar", seed=23)
    draw_limb(c, [(82, 75, 2.2), (77, 73, 4.0), (79, 63, 3.5), (74, 52, 3.3), (78, 41, 3.2), (72, 31, 3.1), (61, 24, 3.0), (48, 22, 2.9)], mat="oak_bark", lit_bias=-1, seed=29)
    draw_limb(c, [(75, 72, 2.5), (70, 75, 1.8)], mat="oak_bark", seed=31)
    draw_limb(c, [(73, 74, 2.4), (74, 65, 2.3), (80, 56, 2.3), (73, 46, 2.2), (77, 36, 2.2), (67, 27, 2.1), (53, 24, 2.0)], mat="red_cedar", lit_bias=-1, seed=37)
    for cx_s, cy_s in ((19, 60), (20, 50), (76, 60), (75, 50)):
        c.HL(cx_s, cy_s, 3, "oak_bark", 0)

    # 3. Broad 3/4 Vaulted Living Canopy & Blossom Roof Top Plane (y=5..31, ~35% visible top plane!)
    for lx, ly, rx, ry, mat, sd, sk in (
        (17, 27, 10, 6, "oak_foliage", 41, True),
        (79, 28, 10, 6, "oak_foliage", 43, True),
        (24, 18, 11, 7, "lush_green", 47, False),
        (72, 19, 11, 7, "oak_foliage", 53, False),
        (38, 13, 12, 7, "lush_green", 59, False),
        (58, 14, 12, 7, "oak_foliage", 61, False),
        (48, 11, 12, 6, "lush_green", 67, False),
    ):
        keyaki_lobe(c, lx, ly, rx, ry, mat=mat, seed=sd, lower_skirt=sk)

    for wx, wy, rx, ry, sd, ts, sun in (
        (18, 23, 9, 6, 71, 0, True),
        (78, 24, 9, 6, 73, -1, False),
        (31, 18, 10, 6, 79, 0, True),
        (65, 19, 10, 6, 83, -1, False),
        (43, 16, 11, 6, 89, 0, True),
        (54, 17, 10, 6, 97, 0, False),
    ):
        keyaki_lobe(c, wx, wy, rx, ry, mat="wisteria_violet", seed=sd, tone_shift=ts, sun_crown=sun, lower_skirt=False)

    # 4. Dripping Foreground Wisteria Curtains + Overlapping Pinnate Brow Leaf Tufts (zero comb teeth!)
    curtains = [
        (12, 28, 21, 5, 1), (17, 26, 27, 5, 1), (22, 24, 24, 5, 0), (27, 23, 20, 5, 0),
        (32, 22, 18, 5, 1), (37, 20, 16, 5, 1), (42, 21, 14, 4, 0), (47, 19, 14, 5, 0),
        (52, 21, 15, 4, 0), (57, 20, 16, 5, 0), (62, 22, 18, 5, -1),
        (67, 24, 20, 5, -1), (72, 25, 24, 5, -1), (77, 26, 27, 5, -1), (82, 28, 20, 5, -1),
    ]
    for rx, ry, rlen, bw, lit in curtains:
        draw_wisteria_raceme(c, rx, ry, rlen, base_w=bw, lit=lit, inner=False)

    # Jagged overlapping pinnate foliage & blossom brow tufts draping organically over raceme stems
    for gx, gy, gw, tm, gt in (
        (14, 26, 6, "lush_green", 5), (24, 22, 6, "lush_green", 5), (34, 19, 7, "lush_green", 5),
        (45, 18, 7, "lush_green", 5), (56, 19, 6, "oak_foliage", 4), (66, 22, 6, "oak_foliage", 4),
        (75, 25, 6, "oak_foliage", 3), (29, 20, 6, "wisteria_violet", 6), (40, 17, 7, "wisteria_violet", 6),
        (51, 18, 6, "wisteria_violet", 5), (61, 20, 6, "wisteria_violet", 4),
    ):
        pad(c, gx, gy, gw, 3, tm, gt, notch=3)
        c.HL(gx + 1, gy + 2, gw - 2, tm, max(1, gt - 2))

    for bx, by, bt in ((27, 23, 3), (38, 20, 3), (50, 20, 2), (63, 22, 2)):
        c.R(bx, by, 3, 2, "oak_bark", bt)
        c.P(bx + 2, by + 1, "oak_bark", max(0, bt - 2))

    for tx, ty, tw, th, tm, tt in ((33, 6, 6, 3, "lush_green", 6), (43, 5, 6, 3, "lush_green", 6), (20, 12, 5, 3, "lush_green", 6), (27, 13, 6, 3, "wisteria_violet", 6), (39, 11, 6, 3, "wisteria_violet", 6), (14, 18, 5, 3, "wisteria_violet", 6)):
        pad(c, tx, ty, tw, th, tm, tt, notch=3)

    pad(c, 15, 62, 5, 3, "lush_green", 4, notch=3)
    pad(c, 75, 63, 5, 3, "lush_green", 3, notch=2)

    polish_canvas(c, pinhole_max_y=72, keep_open_rect=(32, 46, 64, 79))
    c.foot_shadow(24, 66, 12, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(60, 66, 12, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(11, 75, 21, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(64, 75, 21, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-fallen-giant-stand", build_fallen_giant_stand),
        ("bd-eco-arch-wisteria-tunnel", build_wisteria_tunnel),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
