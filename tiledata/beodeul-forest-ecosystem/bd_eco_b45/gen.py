#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b45 (2 sprites).

Generates ONLY the 2 target grove sprites into bd_eco_b45/pieces/<id>.png:
  - bd-eco-grove-deep-fir-wall.png    (96x80, 6x5 tiles, 버들 심산 전나무·삼나무 밀림)
  - bd-eco-grove-cypress-colonade.png (80x64, 5x4 tiles, 버들 로마풍 사이프러스 숲열)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b45/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with corner notches (zero radial rings)."""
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
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, gnarled olive bough, or root buttress."""
    top_idx = min(4, c.ramp_len(mat) - 2)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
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
                    if rel < 0.28:
                        tone = top_idx + lit_bias
                    elif rel < 0.58:
                        tone = (top_idx if (plate == 0 and rel < 0.44) else top_idx - 1) + lit_bias
                    elif rel < 0.82:
                        tone = (1 if (rad >= 3.0 and plate == 2 and 0.56 < rel < 0.70) else max(1, top_idx - 2)) + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(top_idx + 1, tone)))


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage/bark inside an overlapping foreground halo for crisp 3/4 Y-depth separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in ("pine_teal", "moss_olive", "oak_foliage", "lush_green"):
                    c.P(px, py, g[0], 0 if d < 0.62 else min(g[1], 1))
                elif g and g[0] in ("oak_bark", "red_cedar"):
                    c.P(px, py, g[0], 0)


def fir_bough_whorl(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    top_hw: int,
    bot_hw: int,
    h: int,
    *,
    mat: str = "pine_teal",
    fingers: int,
    sun_tier: bool,
    tone_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt one 3/4 sweeping fir/cedar bough plate with serrated drooping needle tufts (zero smooth cones)."""
    max_t = c.ramp_len(mat) - 1
    for dy in range(max(2, h - 1)):
        hw = int(round(top_hw + (bot_hw - top_hw) * (dy / max(1.0, float(h - 2)))))
        for dx in range(-hw, hw + 1):
            px, py = cx + dx, y_top + dy
            rel = dx / max(1.0, float(hw))
            upper = dy < h - 3
            base = (
                (5 if upper else 4) if rel < -0.38
                else (4 if upper else 3) if rel < 0.14
                else (3 if upper else 2) if rel < 0.56
                else (1 if upper else 0)
            ) + tone_bias
            _, ct = tex_cluster(px, py, mat, base, s=seed + 13, scale=3, amt=0.22)
            c.P(px, py, mat, max(1 if (rel < 0.52 and dy < h - 2) else 0, min(max_t - 1, ct)))

    total_w, x0 = bot_hw * 2, cx - bot_hw
    for k in range(fingers):
        fx0 = x0 + (k * total_w) // fingers
        fw = max(3, (x0 + ((k + 1) * total_w) // fingers) - fx0 + (1 if k < fingers - 1 else 0))
        rel = ((fx0 + fw * 0.5) - cx) / max(1.0, float(bot_hw))
        tip_y = y_top + h - 2 + int(round((1.0 - min(1.0, abs(rel) ** 1.35)) * 3.0)) + ((k + seed) % 2)
        pad(c, fx0 + 1, tip_y, max(2, fw - 1), 2, mat, 0, notch=12)

        if rel < -0.26:
            tm, th = max(2, min(max_t - 1, 4 + tone_bias)), max(3, min(max_t, (6 if sun_tier else 5) + tone_bias))
            pad(c, fx0, tip_y - 4, fw, 4, mat, tm - 1, notch=5)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, tm, notch=1)
            pad(c, fx0 + 1, tip_y - 5, max(2, fw - 2), 2, mat, th, notch=0)
            c.HL(fx0 + 1, tip_y - 1, max(2, fw - 2), mat, max(1, tm - 2))
        elif rel < 0.25:
            tm, th = max(2, min(max_t - 1, 3 + tone_bias)), max(3, min(max_t, (5 if sun_tier else 4) + tone_bias))
            pad(c, fx0, tip_y - 4, fw, 4, mat, tm - 1, notch=12)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, mat, tm, notch=3)
            pad(c, fx0 + 1, tip_y - 6, max(2, fw - 2), 3, mat, th, notch=1)
        else:
            ts = max(1, min(max_t - 2, 2 + tone_bias))
            pad(c, fx0, tip_y - 4, fw, 4, mat, max(1, ts - 1), notch=10)
            pad(c, fx0, tip_y - 5, max(2, fw - 1), 3, mat, ts, notch=2)
            if rel < 0.62:
                pad(c, fx0, tip_y - 5, 2, 2, mat, ts + 1, notch=0)

        if k < fingers - 1:
            c.R(fx0 + fw - 1, tip_y - 3, 1, 3, mat, 0)
            c.P(fx0 + fw - 2, tip_y - 2, mat, 1)


def draw_fir_cedar_tree(
    c: MaterialCanvas,
    cx: int,
    y_apex: int,
    y_base: int,
    max_hw: int,
    tiers: int,
    *,
    bark_mat: str = "red_cedar",
    tone_bias: int = 0,
    seed: int = 0,
) -> None:
    """Build a 3/4 tiered fir/red-cedar conifer (sturdy cylindrical trunk + root buttresses + serrated whorls)."""
    crown_bot = y_base - 7
    tw = 3.5 if max_hw >= 16 else 2.9
    draw_limb(c, [(cx, y_apex + 9, tw * 0.55), (cx, crown_bot - 1, tw * 1.0), (cx, y_base, tw * 1.3)], mat=bark_mat, seed=seed)
    draw_limb(c, [(cx - 1, y_base - 4, tw * 0.85), (cx - max_hw // 2, y_base + 1, 1.7)], mat=bark_mat, seed=seed + 3)
    draw_limb(c, [(cx + 1, y_base - 4, tw * 0.8), (cx + max_hw // 2, y_base + 1, 1.6)], mat=bark_mat, lit_bias=-1, seed=seed + 5)
    c.R(cx - int(tw), crown_bot - 1, int(tw) * 2 + 1, 3, bark_mat, 0)

    span_y = max(14, crown_bot - (y_apex + 4))
    for i in range(tiers):
        f_bot, f_top = 1.0 - (i / float(tiers)), 1.0 - ((i + 1) / float(tiers))
        y_t = y_apex + 4 + int(round(span_y * f_top * 0.87))
        h_w = max(6, int(round(span_y / float(tiers) + 3.4)))
        b_hw = max(4, int(round(3 + (max_hw - 3) * (f_bot ** 0.86))))
        t_hw = max(2, int(round(1.5 + (max_hw - 3) * (f_top ** 0.92))))
        f_cnt = 6 if b_hw >= 16 else 5 if b_hw >= 12 else 4 if b_hw >= 8 else 3
        fir_bough_whorl(
            c, cx, y_t, t_hw, b_hw, h_w,
            fingers=f_cnt, sun_tier=(i >= tiers - 2 and tone_bias >= 0), tone_bias=tone_bias, seed=seed + i * 11,
        )
        if i in (1, 3) and b_hw >= 11:
            c.R(cx - 1, y_t + h_w - 2, 2, 2, bark_mat, 2 if i == 1 else 3)
            c.P(cx, y_t + h_w - 1, bark_mat, 0)

    hi = min(6, 6 + tone_bias)
    pad(c, cx - 2, y_apex + 2, 5, 4, "pine_teal", max(3, hi - 2), notch=3)
    c.R(cx - 1, y_apex, 2, 3, "pine_teal", max(4, hi - 1))
    c.VL(cx - 2, y_apex + 2, 3, "pine_teal", hi)
    c.P(cx - 1, y_apex, "pine_teal", hi)
    c.VL(cx + 2, y_apex + 3, 3, "pine_teal", 1)


def draw_mossy_nurse_log(
    c: MaterialCanvas, x0: int, y0: int, x1: int, y1: int, rad: float, *, cut_left: bool = True, sapling_x: int | None = None, seed: int = 0
) -> None:
    """Sculpt a 3/4 decaying red-cedar nurse log (~42% mossy/sunlit top plane + elliptical cut heartwood face)."""
    steps = max(4, abs(x1 - x0))
    ry = max(3, int(round(rad)))
    for s in range(steps + 1):
        u = s / float(steps)
        cx, cy = int(round(x0 + (x1 - x0) * u)), int(round(y0 + (y1 - y0) * u))
        for dy in range(-ry, ry + 1):
            vn = dy / float(ry)
            furrow = ((cx + seed) // 4 + dy) % 3
            tone = (4 if furrow != 2 else 3) if vn < -0.42 else (3 if furrow == 0 else 2) if vn < 0.08 else (1 if furrow != 1 else 2) if vn < 0.58 else 0
            c.P(cx, cy + dy, "red_cedar", tone)

    ex, ey = (x0, y0) if cut_left else (x1, y1)
    for dy in range(-ry, ry + 1):
        for dx in range(-2, 3):
            d = (dx / 2.2) ** 2 + (dy / float(ry + 0.3)) ** 2
            if d <= 1.0:
                if d > 0.68:
                    c.P(ex + dx, ey + dy, "red_cedar", 3 if dy < 0 else 1)
                elif d < 0.22:
                    c.P(ex + dx, ey + dy, "red_cedar", 0)
                else:
                    c.P(ex + dx, ey + dy, "birch_cream", 4 if (dx <= 0 and dy <= 0) else 2)

    span = abs(x1 - x0)
    for k in range(3):
        mx = min(x0, x1) + 3 + (k * max(6, span - 10)) // 3
        my = int(round(y0 + (y1 - y0) * ((k + 0.35) / 3.0))) - ry
        mw = max(6, span // 3 - 1)
        pad(c, mx, my, mw, 4, "moss_olive", 2, notch=12)
        pad(c, mx + 1, my - 1, mw - 1, 3, "moss_olive", 3, notch=3)
        pad(c, mx + 1, my - 1, max(3, mw - 3), 2, "moss_olive", 4, notch=1)
        c.R(mx + 2, my - 1, 2, 1, "moss_olive", 5)

    fx, fy = min(x0, x1) + span // 2 - 2, int(round((y0 + y1) * 0.5)) + 1
    c.R(fx, fy, 4, 2, "fungi_berry", 4)
    c.HL(fx, fy, 3, "fungi_berry", 5)
    c.HL(fx + 1, fy + 1, 3, "fungi_berry", 2)

    if sapling_x is not None:
        sy = int(round(y0 + (y1 - y0) * 0.35)) - ry - 1
        c.VL(sapling_x, sy - 2, 3, "red_cedar", 2)
        pad(c, sapling_x - 3, sy - 5, 7, 3, "pine_teal", 3, notch=3)
        pad(c, sapling_x - 2, sy - 7, 5, 3, "pine_teal", 5, notch=3)
        c.R(sapling_x - 1, sy - 8, 2, 2, "pine_teal", 6)
        c.P(sapling_x + 2, sy - 4, "pine_teal", 1)


def draw_port_cypress(c: MaterialCanvas, cx: int, y_apex: int, y_base: int, max_hw: int, *, seed: int = 0) -> None:
    """Sculpt a continuous slender flame-columnar Mediterranean port cypress from tightly overlapping scale plumes."""
    crown_bot = y_base - 5
    draw_limb(c, [(cx, y_apex + 6, 1.5), (cx, crown_bot - 1, 1.9), (cx, y_base - 1, 2.4)], mat="oak_bark", seed=seed)
    draw_limb(c, [(cx - 1, y_base - 3, 1.6), (cx - 4, y_base, 1.2)], mat="oak_bark", seed=seed + 2)
    draw_limb(c, [(cx + 1, y_base - 3, 1.5), (cx + 4, y_base, 1.2)], mat="oak_bark", lit_bias=-1, seed=seed + 4)
    c.R(cx - 2, crown_bot, 5, 2, "oak_bark", 0)

    # Tight 3px vertical step with 6px tall overlapping ascending flame-scale pads -> ZERO transparent gaps!
    h_crown = max(18, crown_bot - y_apex)
    n_tiers = max(9, h_crown // 3)
    for i in range(n_tiers):
        u = i / float(max(1, n_tiers - 1))  # 0.0 bottom skirt -> 1.0 flame apex
        if u < 0.14:
            prof = 0.70 + (u / 0.14) * 0.25
        elif u < 0.56:
            prof = 0.95 + 0.05 * math.sin((u - 0.14) / 0.42 * math.pi)
        else:
            prof = max(0.18, math.cos(((u - 0.56) / 0.44) * math.pi * 0.46) ** 1.15)
        hw = max(2, int(round(1.4 + (max_hw - 1.4) * prof)))
        ty = crown_bot - 4 - int(round(u * (h_crown - 6)))
        th = 6 if i < n_tiers - 2 else 5

        l_jut = 1 if ((i + seed) % 2 == 0 and 0.12 < u < 0.84) else 0
        r_jut = 1 if ((i + seed + 1) % 2 == 0 and 0.10 < u < 0.80) else 0
        x_l, x_r = cx - hw - l_jut, cx + hw + r_jut
        wt = x_r - x_l + 1
        w_sun, w_mid = max(2, int(round(wt * 0.40))), max(2, int(round(wt * 0.34)))
        w_shd = max(2, wt - w_sun - w_mid + 2)

        pad(c, x_r - w_shd + 1, ty, w_shd, th, "pine_teal", 1 if u > 0.16 else 0, notch=10)
        pad(c, x_l + w_sun - 1, ty, w_mid + 1, th, "pine_teal", 3 if u > 0.18 else 2, notch=3)
        pad(c, x_l, ty, w_sun, th, "pine_teal", 5 if u > 0.26 else 4, notch=1)

        # Sunlit top-left ascending plume highlight (open to sky, zero dark top-left ring)
        if u > 0.34 and w_sun >= 3:
            c.R(x_l + 1, ty + 1, 2, 2, "pine_teal", 6 if u > 0.60 else 5)
        # Chunky 2-3px upward-cupped dark scale-pocket notches giving true cypress texture
        if i % 2 == 1 and hw >= 4:
            cx_c = cx + (1 if ((i // 2 + seed) % 2 == 0) else -1)
            c.R(cx_c, ty + th - 2, 2, 2, "pine_teal", 1)
            c.P(cx_c + 1, ty + th - 1, "pine_teal", 0)
        if i == 0:
            c.HL(x_l + 1, ty + th - 1, max(3, wt - 2), "pine_teal", 0)

    # Pointed flame spire tip
    c.R(cx - 1, y_apex + 1, 3, 4, "pine_teal", 4)
    c.VL(cx - 1, y_apex, 4, "pine_teal", 5)
    c.P(cx - 1, y_apex, "pine_teal", 6)
    c.VL(cx + 1, y_apex + 2, 3, "pine_teal", 2)


def olive_keyaki_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int, sun_crown: bool = True, lower_skirt: bool = False
) -> None:
    """Sculpt a gnarled Mediterranean silvery-olive broadleaf lobe from stepped 2-5px Keyaki leaf tufts."""
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(5, rx - 1), 3),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        score = -0.58 * nx - 0.78 * ny + ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        t = (5 if sun_crown else 4) if score > 0.50 else 4 if score > 0.14 else 3 if score > -0.22 else 2 if score > -0.58 else 1
        _, ct = tex_cluster(px, py, "moss_olive", t, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(5, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.44:
            tone = min(tone, 2 if (((px + seed) // 4) % 2 == 0) else 3)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, "moss_olive", tone)

    for idx, (ox, oy, tw, th, mat_t, tt) in enumerate((
        (-rx // 2, -ry // 2, 5, 3, "moss_olive", 5 if sun_crown else 4),
        (-1, -ry // 2, 4, 2, "pine_teal", 6 if sun_crown else 5),
        (-rx // 2 - 1, 0, 5, 3, "moss_olive", 4),
        (1, 0, 4, 3, "moss_olive", 3),
        (rx // 2 - 2, 1, 4, 3, "moss_olive", 2),
    )):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat_t, tt, notch=(1 + (idx % 3)))
            if idx == 2 and (cx + ox + 2, cy + oy + 3) in pts:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, "moss_olive", 1, notch=0)


def draw_crumbling_marble_block(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt a crumbling mossy 3/4 Roman ashlar/cornice marble block (~42% visible top plane + carved front)."""
    top_h = max(5, int(round(h * 0.42)))
    front_h, side_w = h - top_h, 5

    c.box3(x, y, w - side_w, top_h, front_h, "roman_marble", tt=5, ft=3, back=False, edge=True, grain=True, seed=41)
    c.HL(x + 1, y, w - side_w - 3, "roman_marble", 5)
    c.VL(x, y + 1, top_h - 1, "roman_marble", 6)
    c.HL(x + 1, y + top_h - 1, w - side_w - 2, "roman_marble", 6)

    for dx in range(side_w):
        ry_off = -(dx // 2)
        c.VL(x + w - side_w + dx, y + 1 + max(0, -ry_off), top_h - 1, "roman_marble", 4 if dx < 2 else 3)
        c.VL(x + w - side_w + dx, y + top_h + ry_off, front_h, "roman_marble", 1 if dx < side_w - 1 else 0)

    c.R(x + w - side_w - 3, y, 8, 2, None, 0)
    pad(c, x + w - side_w - 4, y + 2, 5, 3, "roman_marble", 4, notch=2)
    c.HL(x + w - side_w - 3, y + 4, 4, "roman_marble", 2)

    px0, py0, pw = x + 3, y + top_h + 2, max(6, w - side_w - 6)
    c.HL(px0, py0, pw, "roman_marble", 1)
    c.R(px0, py0 + 1, pw, max(2, front_h - 5), "roman_marble", 2)
    c.HL(px0 + 1, py0 + max(2, front_h - 4), pw - 1, "roman_marble", 4)
    c.VL(px0, py0 + 1, max(2, front_h - 4), "roman_marble", 1)

    cx_cr = x + (w - side_w) // 2 + 2
    c.R(cx_cr, y + top_h - 1, 2, 2, "roman_marble", 1)
    c.R(cx_cr - 1, y + top_h + 1, 2, 3, "roman_marble", 0)
    c.R(cx_cr - 2, y + top_h + 4, 2, 2, "roman_marble", 1)
    c.HL(x + 1, y + h - 1, w - 3, "roman_marble", 0)

    c.R(x + w + 1, y + h - 4, 5, 2, "roman_marble", 5)
    c.HL(x + w + 1, y + h - 3, 4, "roman_marble", 6)
    c.R(x + w + 1, y + h - 2, 5, 2, "roman_marble", 2)
    c.HL(x + w + 1, y + h - 1, 5, "roman_marble", 0)

    pad(c, x + 1, y, 8, 4, "moss_olive", 3, notch=5)
    pad(c, x + 2, y, 6, 3, "moss_olive", 4, notch=3)
    c.R(x + 3, y + 1, 3, 2, "moss_olive", 5)
    pad(c, cx_cr - 1, y + 1, 6, 3, "moss_olive", 3, notch=3)
    c.R(cx_cr, y + 1, 3, 2, "moss_olive", 4)
    pad(c, x + 2, y + h - 2, 7, 2, "moss_olive", 2, notch=1)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and merge any isolated 1px single-tone speckles."""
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
                cur = c.get(x, y)
                if cur is None:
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


def build_deep_fir_wall(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-deep-fir-wall (96x80, 6x5): Dense 3/4 dark-teal fir & cedar stand over mossy nurse logs."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Organic scalloped woodland shadow & moss bed tucked strictly under the 5-tree stand (zero rectangular tray!)
    for bx, by, bw, bh, mat, mt in (
        (16, 61, 64, 11, "oak_foliage", 0),
        (20, 58, 56, 12, "pine_teal", 0),
        (15, 65, 34, 8, "moss_olive", 1),
        (48, 66, 31, 8, "moss_olive", 1),
        (18, 64, 22, 5, "moss_olive", 2),
        (53, 65, 22, 5, "moss_olive", 2),
    ):
        pad(c, bx, by, bw, bh, mat, mt, notch=15)

    # 2. BACK ROW CONIFER WALL (3 tall deep-mountain fir & cedar spires staggered at y_base=63..65)
    draw_fir_cedar_tree(c, cx=23, y_apex=7, y_base=64, max_hw=15, tiers=5, bark_mat="red_cedar", tone_bias=0, seed=11)
    cast_overlap_crevice(c, 36, 36, 9, 22)
    draw_fir_cedar_tree(c, cx=50, y_apex=2, y_base=62, max_hw=18, tiers=6, bark_mat="oak_bark", tone_bias=0, seed=29)
    cast_overlap_crevice(c, 64, 38, 9, 20)
    draw_fir_cedar_tree(c, cx=75, y_apex=9, y_base=65, max_hw=15, tiers=5, bark_mat="red_cedar", tone_bias=-1, seed=47)

    # 3. FOREGROUND STAGGERED FIR & RED-CEDAR TREES (y_base=70..71, visible cylindrical trunks gripping nurse logs)
    cast_overlap_crevice(c, 36, 44, 15, 22)
    draw_fir_cedar_tree(c, cx=36, y_apex=16, y_base=70, max_hw=14, tiers=5, bark_mat="red_cedar", tone_bias=0, seed=67)

    cast_overlap_crevice(c, 63, 48, 14, 20)
    draw_fir_cedar_tree(c, cx=63, y_apex=21, y_base=71, max_hw=13, tiers=4, bark_mat="oak_bark", tone_bias=0, seed=89)

    # Deep woodland under-canopy shadow pockets between visible foreground trunks
    pad(c, 22, 65, 11, 5, "pine_teal", 0, notch=15)
    pad(c, 41, 64, 19, 7, "oak_foliage", 0, notch=15)
    pad(c, 67, 65, 10, 5, "pine_teal", 0, notch=15)

    # 4. MOSSY NURSE LOGS in the shaded foreground woodland floor (3/4 cylinders + cut heartwood + sapling)
    draw_mossy_nurse_log(c, 13, 69, 47, 73, rad=3.6, cut_left=True, sapling_x=27, seed=103)
    draw_mossy_nurse_log(c, 54, 72, 81, 69, rad=3.2, cut_left=False, sapling_x=None, seed=131)

    for mx, my, mw, mt in ((17, 73, 7, 3), (44, 73, 8, 2), (50, 71, 6, 3), (68, 73, 7, 3)):
        pad(c, mx, my, mw, 3, "moss_olive", mt, notch=3)
        c.R(mx + 1, my, 3, 2, "moss_olive", mt + 1)

    polish_canvas(c, pinhole_max_y=72)
    c.foot_shadow(13, 74, 37, h=2, mat="pine_teal", t=0)
    c.foot_shadow(47, 75, 34, h=2, mat="pine_teal", t=0)
    return c


def build_cypress_colonade(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-cypress-colonade (80x64, 5x4): Staggered 3/4 row of 3 port cypresses + olive tree + marble block."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Shared 3/4 Mediterranean mossy stone-terrace & grass verge tying colonnade, olive roots & marble ruin
    pad(c, 7, 52, 65, 7, "moss_olive", 1, notch=15)
    pad(c, 10, 50, 59, 6, "moss_olive", 2, notch=15)
    pad(c, 13, 49, 25, 4, "moss_olive", 3, notch=15)
    pad(c, 48, 50, 19, 4, "moss_olive", 3, notch=15)

    # 2. BACK-MOST PORT CYPRESS #1 (receding 3/4 colonnade end at cx=37, apex y=2, base y=51)
    draw_port_cypress(c, cx=37, y_apex=2, y_base=51, max_hw=6, seed=11)

    # 3. GNARLED MEDITERRANEAN OLIVE TREE on the right flank (cx=59, base y=55, staggered behind marble block)
    cast_overlap_crevice(c, 44, 30, 4, 11)
    olive_keyaki_lobe(c, 58, 26, 11, 8, seed=19, sun_crown=False, lower_skirt=True)
    draw_limb(c, [(58, 55, 3.8), (57, 48, 3.3), (59, 40, 2.8)], mat="oak_bark", seed=23)
    draw_limb(c, [(55, 53, 2.5), (50, 56, 1.8)], mat="oak_bark", seed=29)
    draw_limb(c, [(61, 53, 2.5), (67, 56, 1.8)], mat="oak_bark", lit_bias=-1, seed=31)
    draw_limb(c, [(57, 41, 2.3), (50, 34, 1.8)], mat="oak_bark", seed=37)
    draw_limb(c, [(60, 41, 2.2), (67, 34, 1.8)], mat="oak_bark", lit_bias=-1, seed=41)
    c.R(57, 42, 3, 3, "oak_bark", 0)
    olive_keyaki_lobe(c, 67, 31, 9, 7, seed=47, sun_crown=False, lower_skirt=True)
    olive_keyaki_lobe(c, 50, 30, 9, 7, seed=53, sun_crown=True, lower_skirt=True)
    olive_keyaki_lobe(c, 64, 23, 9, 7, seed=59, sun_crown=True, lower_skirt=False)
    olive_keyaki_lobe(c, 53, 21, 10, 7, seed=67, sun_crown=True, lower_skirt=False)
    c.R(58, 29, 2, 2, "oak_bark", 2)

    # 4. MID PORT CYPRESS #2 (staggered forward-left along 3/4 colonnade diagonal: cx=24, apex y=6, base y=55)
    # Tight overlap crevice right at seam x=30..33 so Cypress #1 keeps its sunlit upper-left flame spire!
    cast_overlap_crevice(c, 31, 32, 3, 18)
    draw_port_cypress(c, cx=24, y_apex=6, y_base=55, max_hw=6, seed=73)

    # 5. FRONT-LEFT PORT CYPRESS #3 (closest left in 3/4 colonnade row: cx=11, apex y=10, base y=59)
    cast_overlap_crevice(c, 18, 36, 3, 18)
    draw_port_cypress(c, cx=11, y_apex=10, y_base=59, max_hw=6, seed=97)
    pad(c, 6, 56, 5, 2, "moss_olive", 4, notch=1)

    # 6. CRUMBLING MOSSY ROMAN MARBLE BLOCK in foreground-center (x=31..53, y=45..59, ~42% 3/4 top plane)
    cast_overlap_crevice(c, 43, 51, 14, 7)
    draw_crumbling_marble_block(c, 31, 45, 22, 14)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(5, 58, 14, h=2, mat="pine_teal", t=0)
    c.foot_shadow(19, 55, 13, h=2, mat="pine_teal", t=0)
    c.foot_shadow(30, 58, 30, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(53, 55, 17, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-deep-fir-wall", build_deep_fir_wall),
        ("bd-eco-grove-cypress-colonade", build_cypress_colonade),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
