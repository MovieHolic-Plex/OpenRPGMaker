#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 craft generator for beodeul_city micro-batch bd_eco_b48 (2 sprites).

Generates ONLY the 2 target PNGs into bd_eco_b48/pieces/<id>.png:
  - bd-eco-grove-birch-pine-mix.png (80x64, 5x4 tiles, 버들 자작·청솔 북방 혼효군상)
  - bd-eco-grove-hollow-circle.png  (96x80, 6x5 tiles, 버들 요정고리 감싼 3주 군상)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b48/pieces")


def max_t(c: MaterialCanvas, mat: str) -> int:
    return c.ramp_len(mat) - 1


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with corner notches (zero radial domes)."""
    tone = max(0, min(max_t(c, mat), t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tone)


def draw_cyl_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str,
    lit_bias: int = 0,
    seed: int = 0,
    birch_lenticels: bool = False,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, forked bough, or splayed root buttress."""
    mt = max_t(c, mat)
    painted: set[tuple[int, int]] = set()
    bounds_x: dict[int, tuple[int, int]] = {}
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 3 + px // 2) % 3
                    if rel < 0.26:
                        frac = 0.96
                    elif rel < 0.56:
                        frac = 0.80 if (plate == 0 and rel < 0.42) else 0.66
                    elif rel < 0.82:
                        frac = 0.22 if (not birch_lenticels and rad >= 3.3 and plate == 2 and 0.58 < rel < 0.72) else 0.40
                    else:
                        frac = 0.14 if birch_lenticels else 0.0
                    c.P(px, py, mat, max(0, min(mt, int(round(frac * mt)) + lit_bias)))
                    painted.add((px, py))
                    bounds_x[py] = (px, px) if py not in bounds_x else (min(bounds_x[py][0], px), max(bounds_x[py][1], px))

    if birch_lenticels and bounds_x:
        ys = sorted(bounds_x)
        y_bot = ys[-1]
        for py in ys:
            lx, rx = bounds_x[py]
            w = rx - lx + 1
            if w < 3:
                continue
            if py >= y_bot - 3:
                c.P(lx + w // 2, py, mat, 0)
                if rx - lx >= 3:
                    c.P(rx, py, mat, 0)
                    c.P(rx - 1, py, mat, 1)
            elif (py + seed) % 5 == 0 and w >= 4:
                off = 1 if ((py // 5 + seed) % 2 == 0) else max(1, w - 3)
                dash_w = min(3 if w >= 6 else 2, rx - (lx + off))
                for dx in range(dash_w if dash_w >= 2 else 0):
                    if (lx + off + dx, py) in painted:
                        c.P(lx + off + dx, py, mat, 0 if dx == dash_w - 1 else 1)


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one multi-tuft stepped Keyaki foliage lobe with crisp leaf notches and 45-deg top-left planes."""
    mt = max_t(c, mat)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4), (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry), (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)), (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)), (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4), (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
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
            if g and g[0] == mat:
                c.P(px, py - 1, mat, max(1, g[1] - 1))

    top_hi = mt if sun_crown else mt - 1
    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.56 * nx - 0.80 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = top_hi if score > 0.52 else (mt - 1) if score > 0.15 else max(2, mt - 2) if score > -0.22 else max(1, mt - 3) if score > -0.58 else 1
        _, ct = tex_cluster(qx, qy, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.24)
        tone = max(1, min(mt, ct))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.30:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.35) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.25 and ny <= 0.25:
            tone = max(tone, top_hi - 1)
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(mt, mt + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(mt, mt + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(mt, mt - 1 + tone_shift))),
        (1, -2, 5, 3, max(3, min(mt, mt - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(mt - 1, mt - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(mt - 2, 2 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= mt - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def pine_bough_whorl(
    c: MaterialCanvas, cx: int, y_top: int, top_hw: int, bot_hw: int, h: int, *, fingers: int, top_tier: bool, seed: int
) -> None:
    """Sculpt one layered 3/4 mountain pine bough plate with serrated needle plumes (zero smooth cones)."""
    mat, mt = "pine_teal", max_t(c, "pine_teal")
    for dy in range(h - 1):
        hw = int(round(top_hw + (bot_hw - top_hw) * (dy / max(1.0, float(h - 2)))))
        for dx in range(-hw, hw + 1):
            px, py = cx + dx, y_top + dy
            rel = dx / max(1.0, float(hw))
            base = ((mt - 1) if dy < h - 3 else (mt - 2)) if rel < -0.36 else ((mt - 2) if dy < h - 3 else (mt - 3)) if rel < 0.18 else (2 if dy < h - 3 else 1) if rel < 0.58 else (1 if dy < h - 3 else 0)
            _, ct = tex_cluster((px // 3) * 3, (py // 2) * 2, mat, base, s=seed + 13, scale=3, amt=0.20)
            c.P(px, py, mat, max(1 if (rel < 0.54 and dy < h - 2) else 0, min(mt, ct)))

    total_w, x0 = bot_hw * 2, cx - bot_hw
    for k in range(fingers):
        fx0 = x0 + (k * total_w) // fingers
        fw = max(3, (x0 + ((k + 1) * total_w) // fingers) - fx0 + (1 if k < fingers - 1 else 0))
        rel = ((fx0 + fw * 0.5) - cx) / max(1.0, float(bot_hw))
        tip_y = y_top + h - 2 + int(round((1.0 - min(1.0, abs(rel) ** 1.3)) * 3.0))
        pad(c, fx0 + 1, tip_y, max(2, fw - 1), 2, mat, 0, notch=12)
        if rel < -0.26:
            pad(c, fx0, tip_y - 4, fw, 4, mat, mt - 2, notch=5)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, mt - 1, notch=1)
            pad(c, fx0 + 1, tip_y - 5, max(2, fw - 2), 2, mat, mt, notch=0)
            c.HL(fx0 + 1, tip_y - 1, max(2, fw - 2), mat, 2)
        elif rel < 0.26:
            pad(c, fx0, tip_y - 4, fw, 4, mat, 3, notch=12)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, mt - 2, notch=3)
            pad(c, fx0 + 1, tip_y - 6, max(2, fw - 2), 3, mat, mt - 1, notch=1)
            if top_tier or k == 1:
                c.R(fx0 + 1, tip_y - 6, 2, 2, mat, mt)
        else:
            pad(c, fx0, tip_y - 4, fw, 4, mat, 1, notch=10)
            pad(c, fx0, tip_y - 5, max(2, fw - 1), 3, mat, 2, notch=2)
            if rel < 0.65:
                pad(c, fx0, tip_y - 5, 2, 2, mat, 3, notch=0)
        if k < fingers - 1:
            c.R(fx0 + fw - 1, tip_y - 3, 1, 3, mat, 0)
            c.P(fx0 + fw - 2, tip_y - 2, mat, 1)


def draw_mountain_pine(c: MaterialCanvas, cx: int, y_apex: int, y_base: int, max_hw: int, tiers: int, *, seed: int) -> None:
    """Build a dark blue-green 3/4 mountain pine (`pine_teal` bough plates + `red_cedar` trunk)."""
    crown_bot = y_base - 8
    tw = 3.2 if max_hw >= 15 else 2.3
    draw_cyl_limb(c, [(cx, y_apex + 10, tw * 0.55), (cx, crown_bot, tw * 0.95), (cx, y_base - 2, tw * 1.25)], mat="red_cedar", seed=seed)
    draw_cyl_limb(c, [(cx - 1, y_base - 4, tw * 0.8), (cx - max_hw // 2, y_base - 1, 1.5)], mat="red_cedar", seed=seed + 3)
    draw_cyl_limb(c, [(cx + 1, y_base - 4, tw * 0.75), (cx + max_hw // 2, y_base - 1, 1.5)], mat="red_cedar", lit_bias=-1, seed=seed + 5)
    c.R(cx - int(tw), crown_bot, int(tw) * 2 + 1, 3, "red_cedar", 0)

    span_y = max(14, crown_bot - (y_apex + 4))
    for i in range(tiers):
        f_bot, f_top = 1.0 - (i / float(tiers)), 1.0 - ((i + 1) / float(tiers))
        y_t = y_apex + 4 + int(round(span_y * f_top * 0.88))
        h_w = max(6, int(round(span_y / float(tiers) + 3.3)))
        b_hw = max(4, int(round(3 + (max_hw - 3) * (f_bot ** 0.88))))
        t_hw = max(2, int(round(1.5 + (max_hw - 3) * (f_top ** 0.92))))
        f_cnt = 6 if b_hw >= 15 else 5 if b_hw >= 11 else 4 if b_hw >= 8 else 3
        pine_bough_whorl(c, cx, y_t, t_hw, b_hw, h_w, fingers=f_cnt, top_tier=(i >= tiers - 2), seed=seed + i * 11)
        if i in (1, 3) and b_hw >= 10:
            c.R(cx - 1, y_t + h_w - 2, 2, 2, "red_cedar", 2 if i == 1 else 3)

    mt = max_t(c, "pine_teal")
    pad(c, cx - 2, y_apex + 2, 5, 4, "pine_teal", mt - 2, notch=3)
    c.R(cx - 1, y_apex, 2, 3, "pine_teal", mt - 1)
    c.VL(cx - 2, y_apex + 2, 3, "pine_teal", mt)
    c.P(cx - 1, y_apex, "pine_teal", mt)
    c.VL(cx + 2, y_apex + 3, 3, "pine_teal", 1)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground crown halo for deep 3/4 separation."""
    shaded_mats = {"oak_foliage", "lush_green", "pine_teal", "moss_olive", "oak_bark", "red_cedar", "birch_cream"}
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0 and (g := c.get(px, py)) is not None and g[0] in shaded_mats:
                c.P(px, py, g[0], 0 if d < 0.64 else min(g[1], 1))


def draw_slate_moss_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt a multi-faceted 3/4 slate boulder (~42% visible top plane + stepped front bevel + moss cushion)."""
    t1, t2, mid_x = max(4, int(round(h * 0.40))), max(5, int(round(h * 0.48))), x + (w * 5) // 9
    c.poly(
        [(x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 1, y + 5), (x + w - 1, y + h - 2),
         (x + w - 4, y + h - 1), (x + 3, y + h - 1), (x, y + h - 3), (x + 1, y + 4)],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [(x + 4, y + 1), (mid_x, y), (x + w - 4, y + 2), (x + w - 2, y + t1),
         (mid_x + 1, y + t2), (x + 3, y + t1 + 1), (x + 1, y + 4)],
        lambda px, py: ("slate_stone", 5 if (px - x) + (py - y) < (w // 2 + 3) else 4),
    )
    c.HL(x + 3, y + t1 + 1, max(3, mid_x - x - 3), "slate_stone", 5)
    c.HL(mid_x, y + t2, max(3, x + w - mid_x - 3), "slate_stone", 4)
    c.HL(x + 3, y + t1 + 2, max(3, mid_x - x - 3), "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, max(3, x + w - mid_x - 3), "slate_stone", 0)
    c.line(mid_x - 1, y + t2, mid_x - 2, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 4, y + t1 + 2, 3, max(2, h - t1 - 3), "slate_stone", 0, notch=2)
    pad(c, x + 2, y, max(4, (w * 2) // 5), 3, "moss_olive", 4, notch=3)
    c.R(x + 3, y + 1, 3, 2, "moss_olive", 5)


def draw_rowan_berry_corymb(c: MaterialCanvas, x: int, y: int, big: bool = True) -> None:
    """Paint a chunky 2-5px scarlet-amber rowan berry corymb cluster (zero 1px noise)."""
    w, h = (5, 3) if big else (4, 3)
    pad(c, x, y + 1, w, h - 1, "maple_crimson", 2, notch=12)
    pad(c, x, y, w, h - 1, "maple_crimson", 4, notch=3)
    c.R(x + 1, y, 2, 2, "maple_crimson", 5)
    if big:
        c.R(x + 2, y + 1, 2, 1, "maple_crimson", 6)


def draw_fairy_mushroom(c: MaterialCanvas, cx: int, y_foot: int, *, big: bool, seed: int) -> None:
    """Sculpt one 3/4 red-and-cream Amanita mushroom + bioluminescent cyan spore glow pad at its base."""
    gw = 8 if big else 6
    pad(c, cx - gw // 2, y_foot - 1, gw, 3, "glow_cyan", 2, notch=15)
    c.R(cx - gw // 2 + 1, y_foot, gw - 2, 2, "glow_cyan", 4)
    c.R(cx - 1, y_foot, 2, 1, "glow_cyan", 5)

    sw, sh = (3, 3) if big else (2, 2)
    sx = cx - sw // 2
    for dy in range(sh):
        py = y_foot - dy
        c.P(sx, py, "birch_cream", 6)
        if sw == 3:
            c.P(sx + 1, py, "birch_cream", 5 if dy > 0 else 4)
            c.P(sx + 2, py, "birch_cream", 2)
        else:
            c.P(sx + 1, py, "birch_cream", 3)

    cy = y_foot - sh
    if big:
        pad(c, cx - 4, cy - 2, 9, 3, "maple_crimson", 2, notch=12)
        pad(c, cx - 4, cy - 4, 8, 3, "maple_crimson", 4, notch=3)
        pad(c, cx - 3, cy - 5, 6, 3, "maple_crimson", 5, notch=3)
        c.HL(cx - 3, cy, 7, "fungi_berry", 0)
        c.R(cx + 2, cy - 2, 3, 2, "fungi_berry", 1)
        c.R(cx - 3, cy - 4, 2, 1, "fungi_berry", 5)
        c.R(cx, cy - 3, 2, 2, "fungi_berry", 5)
        c.R(cx + 2, cy - 4, 2, 1, "birch_cream", 5)
    else:
        pad(c, cx - 3, cy - 2, 7, 3, "maple_crimson", 2, notch=12)
        pad(c, cx - 3, cy - 3, 6, 3, "maple_crimson", 4, notch=3)
        pad(c, cx - 2, cy - 4, 4, 2, "maple_crimson", 5, notch=1)
        c.HL(cx - 2, cy, 5, "fungi_berry", 0)
        c.R(cx - 2 + (seed % 2), cy - 3, 2, 1, "fungi_berry", 5)
        c.R(cx + 1, cy - 2, 2, 1, "birch_cream", 5)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and absorb any isolated 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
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


def build_birch_pine_mix(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-birch-pine-mix (80x64, 5x4): Pale cream-bark silver birches against dark blue-green mountain pines."""
    c = MaterialCanvas(80, 64, ramps)
    pad(c, 8, 55, 64, 5, "moss_olive", 1, notch=15)
    pad(c, 11, 52, 58, 5, "moss_olive", 2, notch=15)
    pad(c, 14, 51, 50, 4, "moss_olive", 3, notch=15)
    pad(c, 18, 52, 14, 3, "moss_olive", 4, notch=3)
    c.R(21, 52, 5, 2, "moss_olive", 5)

    # Back-right tall pine + mid-left pine staggered in 3/4 Y-depth
    draw_mountain_pine(c, cx=46, y_apex=2, y_base=53, max_hw=18, tiers=6, seed=11)
    cast_overlap_crevice(c, 31, 31, 9, 16)
    draw_mountain_pine(c, cx=18, y_apex=10, y_base=55, max_hw=14, tiers=5, seed=37)

    # Dark teal shadow backdrop behind foreground pale cream silver birches
    cast_overlap_crevice(c, 31, 34, 12, 16)
    cast_overlap_crevice(c, 61, 39, 11, 15)

    # Foreground-left forked silver birch (cx=30, y_base=58)
    draw_cyl_limb(c, [(30, 58, 3.6), (30, 50, 3.1), (29, 43, 2.7)], mat="birch_cream", seed=17, birch_lenticels=True)
    draw_cyl_limb(c, [(28, 56, 2.3), (22, 59, 1.6)], mat="birch_cream", seed=19)
    draw_cyl_limb(c, [(32, 56, 2.3), (38, 59, 1.6)], mat="birch_cream", lit_bias=-1, seed=23)
    draw_cyl_limb(c, [(28, 44, 2.2), (22, 37, 1.8), (18, 32, 1.5)], mat="birch_cream", seed=29, birch_lenticels=True)
    draw_cyl_limb(c, [(30, 43, 2.1), (35, 36, 1.7), (38, 31, 1.4)], mat="birch_cream", lit_bias=-1, seed=31, birch_lenticels=True)
    pad(c, 22, 56, 6, 3, "moss_olive", 4, notch=3)
    c.R(23, 56, 3, 2, "moss_olive", 5)

    keyaki_lobe(c, 20, 32, 8, 5, mat="lush_green", seed=41, lower_skirt=True)
    keyaki_lobe(c, 35, 32, 8, 5, mat="lush_green", seed=47, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 19, 24, 9, 6, mat="lush_green", seed=53, lower_skirt=False)
    keyaki_lobe(c, 34, 25, 8, 6, mat="lush_green", seed=59, lower_skirt=False)
    keyaki_lobe(c, 26, 19, 9, 6, mat="lush_green", seed=61, lower_skirt=False)
    c.R(27, 29, 2, 3, "birch_cream", 5)
    c.P(28, 30, "birch_cream", 1)

    # Foreground mossy slate boulder + foreground-right leaning silver birch (cx=60, y_base=59)
    cast_overlap_crevice(c, 46, 53, 10, 6)
    draw_slate_moss_boulder(c, 39, 50, 15, 10)

    draw_cyl_limb(c, [(60, 59, 3.0), (62, 51, 2.5), (63, 43, 2.2)], mat="birch_cream", seed=71, birch_lenticels=True)
    draw_cyl_limb(c, [(59, 57, 2.0), (55, 60, 1.5)], mat="birch_cream", seed=73)
    draw_cyl_limb(c, [(62, 57, 2.1), (68, 60, 1.5)], mat="birch_cream", lit_bias=-1, seed=79)
    draw_cyl_limb(c, [(62, 44, 1.9), (58, 38, 1.5)], mat="birch_cream", seed=83)
    draw_cyl_limb(c, [(64, 44, 1.8), (69, 38, 1.5)], mat="birch_cream", lit_bias=-1, seed=89)

    keyaki_lobe(c, 69, 37, 8, 5, mat="lush_green", seed=97, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 58, 36, 8, 5, mat="lush_green", seed=101, lower_skirt=True)
    keyaki_lobe(c, 68, 30, 8, 5, mat="lush_green", seed=103, lower_skirt=False)
    keyaki_lobe(c, 60, 28, 8, 6, mat="lush_green", seed=107, lower_skirt=False)
    c.R(62, 35, 2, 2, "birch_cream", 5)

    for tx, ty, tw, th in ((20, 14, 5, 3), (12, 20, 5, 3), (55, 23, 5, 3), (61, 23, 5, 2)):
        pad(c, tx, ty, tw, th, "lush_green", 6, notch=3)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(8, 58, 31, h=2, mat="pine_teal", t=0)
    c.foot_shadow(38, 59, 18, h=2, mat="pine_teal", t=0)
    c.foot_shadow(54, 59, 18, h=2, mat="pine_teal", t=0)
    return c


def build_hollow_circle(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-hollow-circle (96x80, 6x5): Semicircular 3/4 triad of oak, birch & rowan + fairy ring."""
    c = MaterialCanvas(96, 80, ramps)
    pad(c, 10, 62, 76, 11, "moss_olive", 1, notch=15)
    pad(c, 14, 55, 68, 15, "moss_olive", 2, notch=15)
    pad(c, 20, 52, 56, 14, "moss_olive", 3, notch=15)
    pad(c, 27, 56, 42, 13, "moss_olive", 3, notch=15)
    pad(c, 31, 58, 34, 9, "moss_olive", 4, notch=15)
    pad(c, 36, 59, 18, 6, "moss_olive", 5, notch=15)
    pad(c, 35, 50, 26, 5, "oak_foliage", 0, notch=15)
    pad(c, 12, 60, 15, 6, "oak_foliage", 1, notch=15)
    pad(c, 69, 62, 16, 6, "oak_foliage", 0, notch=15)

    for deg in range(0, 360, 18):
        rad = math.radians(deg)
        gx, gy = int(round(48 + 18 * math.cos(rad))), int(round(63 + 7 * math.sin(rad)))
        pad(c, gx - 2, gy - 1, 4, 2, "glow_cyan", 2 if gy < 63 else 3, notch=0)

    # Tree 1 (Back-center): Ancient Mother Oak (cx=48, y_base=53)
    keyaki_lobe(c, 48, 25, 16, 8, mat="oak_foliage", seed=5, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_cyl_limb(c, [(48, 53, 5.2), (48, 45, 4.5), (47, 37, 4.0)], mat="oak_bark", seed=11)
    draw_cyl_limb(c, [(44, 50, 3.2), (37, 53, 2.3), (32, 55, 1.6)], mat="oak_bark", seed=13)
    draw_cyl_limb(c, [(48, 51, 2.8), (47, 54, 2.0)], mat="oak_bark", seed=15)
    draw_cyl_limb(c, [(52, 50, 3.2), (59, 53, 2.3), (64, 55, 1.6)], mat="oak_bark", lit_bias=-1, seed=17)
    draw_cyl_limb(c, [(45, 38, 3.1), (36, 31, 2.4), (29, 25, 1.9)], mat="oak_bark", seed=21)
    draw_cyl_limb(c, [(47, 37, 3.0), (47, 28, 2.4), (46, 20, 1.9)], mat="oak_bark", seed=23)
    draw_cyl_limb(c, [(50, 38, 3.0), (59, 31, 2.4), (66, 25, 1.8)], mat="oak_bark", lit_bias=-1, seed=27)
    c.R(46, 43, 3, 4, "oak_bark", 0)

    keyaki_lobe(c, 32, 26, 10, 6, mat="oak_foliage", seed=31, lower_skirt=True)
    keyaki_lobe(c, 63, 26, 10, 6, mat="oak_foliage", seed=37, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 48, 26, 11, 6, mat="oak_foliage", seed=41, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 31, 17, 10, 7, mat="oak_foliage", seed=43, lower_skirt=False)
    keyaki_lobe(c, 63, 18, 10, 7, mat="oak_foliage", seed=47, lower_skirt=False)
    keyaki_lobe(c, 47, 17, 12, 7, mat="oak_foliage", seed=53, lower_skirt=False)
    keyaki_lobe(c, 40, 9, 10, 7, mat="oak_foliage", seed=59, lower_skirt=False)
    keyaki_lobe(c, 54, 9, 10, 7, mat="oak_foliage", seed=61, lower_skirt=False)
    for tx, ty in ((35, 3), (45, 2), (24, 12)):
        pad(c, tx, ty, 6, 3, "oak_foliage", 5, notch=3)
    for bx, by in ((39, 21), (55, 21), (47, 13)):
        c.R(bx, by, 2, 2, "oak_bark", 2)

    for mx, my, mbig, mseed in ((38, 57, False, 1), (48, 56, False, 2), (58, 57, False, 3)):
        draw_fairy_mushroom(c, mx, my, big=mbig, seed=mseed)

    # Tree 2 (Mid-left): Pale Cream Silver Birch (cx=19, y_base=64)
    cast_overlap_crevice(c, 27, 27, 10, 13)
    draw_cyl_limb(c, [(19, 64, 3.8), (18, 54, 3.2), (18, 44, 2.8)], mat="birch_cream", seed=67, birch_lenticels=True)
    draw_cyl_limb(c, [(17, 61, 2.4), (11, 65, 1.6)], mat="birch_cream", seed=71)
    draw_cyl_limb(c, [(21, 61, 2.5), (27, 64, 1.7)], mat="birch_cream", lit_bias=-1, seed=73)
    draw_cyl_limb(c, [(17, 45, 2.3), (11, 38, 1.8), (8, 32, 1.5)], mat="birch_cream", seed=79, birch_lenticels=True)
    draw_cyl_limb(c, [(19, 44, 2.2), (25, 37, 1.8), (28, 32, 1.5)], mat="birch_cream", lit_bias=-1, seed=83, birch_lenticels=True)
    pad(c, 11, 62, 6, 3, "moss_olive", 4, notch=3)

    keyaki_lobe(c, 10, 35, 8, 6, mat="lush_green", seed=89, lower_skirt=True)
    keyaki_lobe(c, 25, 36, 9, 6, mat="lush_green", seed=97, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 10, 26, 9, 6, mat="lush_green", seed=101, lower_skirt=False)
    keyaki_lobe(c, 25, 27, 9, 6, mat="lush_green", seed=103, lower_skirt=False)
    keyaki_lobe(c, 17, 19, 10, 6, mat="lush_green", seed=107, lower_skirt=False)
    for tx, ty in ((11, 14), (18, 14), (4, 22)):
        pad(c, tx, ty, 5, 3, "lush_green", 6, notch=3)
    c.R(17, 32, 2, 3, "birch_cream", 5)

    # Tree 3 (Front-right): Berry-Laden Mountain Rowan (cx=77, y_base=66)
    cast_overlap_crevice(c, 68, 29, 10, 13)
    draw_cyl_limb(c, [(77, 66, 3.8), (78, 56, 3.2), (78, 46, 2.8)], mat="red_cedar", seed=113)
    draw_cyl_limb(c, [(75, 63, 2.5), (69, 66, 1.7)], mat="red_cedar", seed=117)
    draw_cyl_limb(c, [(79, 63, 2.4), (85, 67, 1.6)], mat="red_cedar", lit_bias=-1, seed=121)
    draw_cyl_limb(c, [(77, 47, 2.3), (70, 40, 1.8), (67, 34, 1.5)], mat="red_cedar", seed=127)
    draw_cyl_limb(c, [(79, 47, 2.2), (86, 40, 1.8), (89, 34, 1.5)], mat="red_cedar", lit_bias=-1, seed=131)
    pad(c, 70, 64, 5, 2, "moss_olive", 3, notch=1)

    keyaki_lobe(c, 69, 38, 9, 6, mat="moss_olive", seed=137, lower_skirt=True)
    keyaki_lobe(c, 85, 39, 9, 6, mat="moss_olive", seed=139, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 69, 29, 9, 6, mat="moss_olive", seed=149, lower_skirt=False)
    keyaki_lobe(c, 85, 30, 9, 6, mat="moss_olive", seed=151, lower_skirt=False)
    keyaki_lobe(c, 77, 22, 10, 6, mat="moss_olive", seed=157, lower_skirt=False)
    for tx, ty in ((71, 17), (63, 24)):
        pad(c, tx, ty, 5, 3, "moss_olive", 5, notch=3)
    for bx, by, bbig in ((64, 34, True), (74, 27, True), (83, 33, True), (71, 21, False), (80, 23, False), (75, 37, True)):
        draw_rowan_berry_corymb(c, bx, by, big=bbig)

    # Mid & Foreground-arc glowing red-and-cream fairy-ring mushrooms
    for mx, my, mbig, mseed in ((30, 62, False, 4), (66, 62, False, 5), (33, 68, True, 6), (62, 68, True, 7), (48, 71, True, 8)):
        draw_fairy_mushroom(c, mx, my, big=mbig, seed=mseed)
    for gx, gy in ((40, 70), (55, 70), (29, 65), (64, 65)):
        pad(c, gx, gy, 3, 2, "glow_cyan", 3, notch=0)
        c.R(gx + 1, gy, 2, 1, "glow_cyan", 4)

    polish_canvas(c, pinhole_max_y=71)
    c.foot_shadow(10, 66, 20, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(22, 72, 52, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(66, 68, 20, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-birch-pine-mix", build_birch_pine_mix),
        ("bd-eco-grove-hollow-circle", build_hollow_circle),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
