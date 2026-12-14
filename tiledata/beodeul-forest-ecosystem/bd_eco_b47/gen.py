#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b47 (2 sprites).

Generates ONLY the 2 target PNGs into bd_eco_b47/pieces/<id>.png:
  - bd-eco-grove-marsh-alders.png    (96x64, 6x4 tiles, 버들 습지 오리나무·부들 군상)
  - bd-eco-grove-moss-ruin-stand.png (96x80, 6x5 tiles, 버들 고대기둥 삼킨 숲군상)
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
OUT_DIR = Path(f"{REPO_ROOT}/tiledata/beodeul-forest-ecosystem/bd_eco_b47/pieces")


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial domes)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_cyl_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    shade_mat: str | None = None,
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, stilt root, or strangler root."""
    top_n = c.ramp_len(mat) - 1
    sh_m = shade_mat if shade_mat is not None else mat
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
                    if rel < 0.28:
                        c.P(px, py, mat, max(1, min(top_n, top_n - 1 + lit_bias)))
                    elif rel < 0.58:
                        t_mid = (top_n - 1 if (plate == 0 and rel < 0.44) else top_n - 2) + lit_bias
                        c.P(px, py, mat, max(1, min(top_n, t_mid)))
                    elif rel < 0.82:
                        t_sh = (2 if plate == 0 else 1) if shade_mat else max(0, min(top_n, 1 + min(0, lit_bias)))
                        c.P(px, py, sh_m if shade_mat else mat, t_sh)
                    else:
                        c.P(px, py, sh_m, 0)


def crown_tuft_lobe(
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
    """Sculpt one jagged stepped 2-5px Keyaki/Alder/Oak leaf-tuft lobe (zero smooth ellipses, open top-left)."""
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
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green", "pine_teal", "moss_olive"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (hi if sun_crown else hi - 1) if score > 0.50 else (hi - 1) if score > 0.14 else max(2, hi - 2) if score > -0.24 else max(1, hi - 3) if score > -0.60 else 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.55 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.26:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 2, -1, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (1, -2, 5, 3, max(3, min(hi, hi - 1 + tone_shift))),
        (-3, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def cast_overlap_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mats: Sequence[str]) -> None:
    """Darken background foliage/stone/bark behind a foreground element for crisp 3/4 depth separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in mats:
                    c.P(px, py, g[0], 0 if d < 0.56 else min(g[1], 1))


def draw_flat_puddle(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int) -> None:
    """Paint a flat 2:1 foreshortened 3/4 spring-water puddle disc (1px upper meniscus, flat lit top, zero dome)."""
    pts: set[tuple[int, int]] = set()
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / max(1.0, float(ry))
        wobble = (((y + seed) // 2) % 3 - 1) * 1.4
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - dy * dy * 0.94)) + wobble))
        if span >= 3:
            for x in range(cx - span, cx + span + 1):
                if 1 <= x < c.w - 1 and 1 <= y < c.h - 1:
                    pts.add((x, y))

    for (x, y) in pts:
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        if up_out or (lf_out and y < cy):
            c.P(x, y, "spring_water", 1 if x < cx else 0)
        elif dn_out or rt_out:
            c.P(x, y, "spring_water", 2 if x < cx else 1)
        else:
            band = ((x + seed) // 6 + (y // 2)) % 4
            c.P(x, y, "spring_water", 4 if (band in (0, 1) and x < cx + rx // 2) else 3)

    c.HL(cx - rx // 2, cy - 1, max(4, rx // 2), "spring_water", 5)
    c.HL(cx - rx // 2 + 1, cy - 1, 3, "spring_water", 6)
    c.HL(cx - 1, cy + max(1, ry // 2 - 1), max(4, rx // 2), "spring_water", 5)
    pad(c, cx - rx // 3, cy, 4, 2, "glow_cyan", 3, notch=0)


def draw_cattail_clump(c: MaterialCanvas, bx: int, by: int, *, spikes: Sequence[tuple[int, int, int]]) -> None:
    """Paint a 3/4 marsh reed tussock with chunky 2-3px sedge blades & velvety cylindrical cattail spikes."""
    pad(c, bx - 5, by - 2, 11, 3, "moss_olive", 2, notch=12)
    pad(c, bx - 4, by - 3, 8, 2, "moss_olive", 4, notch=3)
    c.HL(bx - 4, by + 1, 9, "spring_water", 1)
    c.HL(bx - 3, by + 2, 6, "spring_water", 5)

    for ox, h_off, lean, mat, t_lit, t_sh in (
        (-5, 9, -2, "lush_green", 5, 3),
        (-2, 12, -1, "lush_green", 6, 4),
        (2, 11, 1, "moss_olive", 4, 2),
        (4, 8, 2, "lush_green", 4, 2),
    ):
        for k in range(h_off + 1):
            u = k / max(1.0, float(h_off))
            px, py = bx + int(round(ox * (0.35 + 0.65 * u) + lean * (u * u))), by - 2 - k
            c.P(px, py, mat, t_lit if k > h_off // 3 else t_lit - 1)
            c.P(px + 1, py, mat, t_sh)

    for ox, stem_h, sp_h in spikes:
        sx, sy0 = bx + ox, by - 2 - stem_h - sp_h
        for y in range(by - 2 - stem_h, by - 1):
            c.P(sx, y, "moss_olive", 4)
            c.P(sx + 1, y, "oak_foliage", 2)
        c.R(sx, sy0 - 2, 2, 2, "moss_olive", 5)
        c.R(sx - 1, sy0, 2, 2, "birch_cream", 5)
        for y in range(sy0 + 1, sy0 + sp_h + 1):
            c.P(sx - 1, y, "red_cedar", 4 if y < sy0 + 3 else 3)
            c.P(sx, y, "oak_bark", 2)
            c.P(sx + 1, y, "oak_bark", 0)


def draw_weeping_willow_crown(c: MaterialCanvas, cx: int, y_top: int, *, seed: int) -> None:
    """Sculpt a lush 3/4 domed weeping-willow crown cascading into staggered multi-tuft drooping curtains."""
    # Deep under-canopy shadow core behind the trunk & hanging frond veil (zero hollow comb gaps!)
    crown_tuft_lobe(c, cx, y_top + 13, 12, 8, mat="oak_foliage", seed=seed + 1, tone_shift=-2, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, cx - 5, y_top + 7, 10, 6, mat="lush_green", seed=seed + 5, lower_skirt=False)
    crown_tuft_lobe(c, cx + 5, y_top + 8, 10, 6, mat="lush_green", seed=seed + 11, tone_shift=-1, lower_skirt=False)
    crown_tuft_lobe(c, cx - 1, y_top + 3, 9, 5, mat="lush_green", seed=seed + 17, lower_skirt=False)

    # Arching stepped 3-4px wide willow frond plumes of varied lengths sweeping outward & downward
    plumes = [
        (-12, 6, 17, -1, 6, 4),
        (-9, 4, 23, -1, 6, 4),
        (-5, 5, 20, 0, 5, 3),
        (-2, 6, 15, 0, 5, 3),
        (2, 6, 22, 0, 5, 2),
        (6, 7, 18, 1, 4, 2),
        (10, 8, 21, 1, 3, 1),
    ]
    for idx, (ox, y_off, length, drift, t_hi, t_lo) in enumerate(plumes):
        y0 = y_top + y_off
        for dy in range(length):
            u = dy / max(1.0, float(length))
            px = cx + ox + int(round(drift * (u ** 1.4) * 1.6))
            py = y0 + dy
            step_t = t_hi if dy < 5 else (t_hi - 1 if ((dy + idx * 2) // 4) % 2 == 0 else max(t_lo, t_hi - 2))
            w_p = 3 if dy < length - 4 else 2
            pad(c, px, py, w_p, 2, "lush_green", step_t, notch=0)
            if dy > 3 and idx < len(plumes) - 1:
                c.P(px + w_p, py, "oak_foliage", 1 if dy < length // 2 else 0)


def draw_fluted_roman_column(
    c: MaterialCanvas, cx: int, y_top: int, y_base: int, hw: int, *, with_capital: bool, seed: int
) -> None:
    """Sculpt a 3/4 fluted Roman marble column with unmistakable ~38% top plane (Doric abacus or broken ellipse)."""
    pw = hw * 2 + 5
    c.box3(cx - pw // 2, y_base - 6, pw, 3, 4, "roman_marble", tt=5, ft=3, seed=seed)
    pad(c, cx - hw - 1, y_base - 8, hw * 2 + 3, 3, "roman_marble", 4, notch=3)
    c.HL(cx - hw, y_base - 8, hw + 2, "roman_marble", 6)
    c.HL(cx - hw, y_base - 6, hw * 2 + 1, "roman_marble", 1)

    shaft_y0, shaft_y1 = (y_top + 8) if with_capital else (y_top + 4), y_base - 8
    flutes = (-hw + 2, -1, hw - 3) if hw >= 6 else (-hw + 2, 1)
    for py in range(shaft_y0, shaft_y1 + 1):
        drum_seam = (py - shaft_y0) in (9, 18)
        for dx in range(-hw, hw + 1):
            rel = (dx + hw) / max(1.0, float(hw * 2))
            t = 6 if rel < 0.18 else 5 if rel < 0.42 else 4 if rel < 0.65 else 2 if rel < 0.86 else 1
            if dx in flutes and -hw + 1 < dx < hw - 1:
                t = max(1, t - 2)
            elif (dx - 1) in flutes and dx < hw:
                t = min(6, t + (1 if rel < 0.55 else 0))
            c.P(cx + dx, py, "roman_marble", max(1, t - 1) if drum_seam else t)

    if with_capital:
        pad(c, cx - hw - 1, y_top + 6, hw * 2 + 3, 3, "roman_marble", 3, notch=12)
        c.HL(cx - hw - 1, y_top + 6, hw + 2, "roman_marble", 5)
        c.HL(cx - hw, y_top + 8, hw * 2 + 1, "roman_marble", 1)
        aw, ax = hw * 2 + 6, cx - (hw * 2 + 6) // 2
        c.box3(ax, y_top, aw, 4, 2, "roman_marble", tt=5, ft=3, back=False, seed=seed + 7)
        c.R(ax + 1, y_top, aw - 4, 3, "roman_marble", 6)
        c.R(ax + aw - 2, y_top, 2, 2, None, 0)
        c.R(ax + aw - 3, y_top + 1, 2, 2, "roman_marble", 4)
    else:
        ry = 3
        for dy in range(-ry, ry + 2):
            for dx in range(-hw, hw + 1):
                if (dx / max(1.0, float(hw))) ** 2 + (dy / float(ry + 0.4)) ** 2 <= 1.05:
                    py = y_top + 3 + dy + (1 if (dx > 1 and dy < 1) else 0)
                    t = (6 if dx < 0 else 4) if dy == ry else (6 if (dx <= 1 and dy <= 0) else 5 if dx < hw - 2 else 4)
                    c.P(cx + dx, py, "roman_marble", t)
        c.HL(cx + 1, y_top + 3, hw - 2, "roman_marble", 2)
        c.VL(cx + 1, y_top + 2, 2, "roman_marble", 2)
        c.HL(cx - hw + 1, y_top + 7, hw * 2 - 1, "roman_marble", 2)


def draw_fallen_marble_drum(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a fallen 3/4 fluted Roman column drum half-sunken in moss (left 3/4 elliptical face + fluted barrel)."""
    for dy in range(9):
        t = 5 if dy <= 2 else 4 if dy <= 4 else 2 if dy <= 6 else 1
        c.HL(x + 4 + (1 if dy in (0, 8) else 0), y + dy, 11 - (1 if dy in (0, 8) else 0), "roman_marble", max(1, t - (1 if dy in (3, 6) else 0)))
    c.HL(x + 5, y + 1, 7, "roman_marble", 6)
    for dy in range(1, 8):
        for dx in range(4 if 2 <= dy <= 6 else 3):
            c.P(x + 1 + dx, y + dy, "roman_marble", 6 if (dx < 2 and dy < 5) else 5)
    c.VL(x + 5, y + 2, 6, "roman_marble", 2)


def draw_ivy_vine(c: MaterialCanvas, pts: Sequence[tuple[int, int]], *, seed: int) -> None:
    """Paint a continuous sinuous 2-4px climbing ivy vine ribbon with overlapping stepped leaf clusters."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, max(abs(x1 - x0), abs(y1 - y0)))
        for s in range(steps + 1):
            px, py = round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps)
            c.R(px - 1, py, 3, 2, "oak_foliage", 2)
            c.P(px - 1, py, "lush_green", 4 if (s + i) % 2 == 0 else 3)
            c.P(px + 1, py + 1, "oak_foliage", 0)
    for idx, (ix, iy) in enumerate(pts):
        pad(c, ix - 2, iy - 1, 4, 3, "lush_green", 4 if (idx + seed) % 2 else 5, notch=6)
        c.R(ix - 2, iy - 1, 2, 2, "lush_green", 6 if idx < 2 else 5)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and merge isolated 1px single-tone pixels into >=2px clusters."""
    for _ in range(2):
        fills = [
            (x, y, max(set(v), key=v.count)[0], max(set(v), key=v.count)[1])
            for y in range(1, min(c.h - 1, pinhole_max_y))
            for x in range(1, c.w - 1)
            if not c.on(x, y)
            and len(v := [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]) >= 3
        ]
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


def build_marsh_alders(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-marsh-alders (96x64, 6x4): Stilt-rooted alders, weeping willow boughs, cattail reeds & spring puddles."""
    c = MaterialCanvas(96, 64, ramps)

    # 1. Flat 2:1 Foreshortened Shallow Spring Puddles & Winding Marsh Channel (y=44..60)
    draw_flat_puddle(c, cx=48, cy=49, rx=18, ry=5, seed=7)
    draw_flat_puddle(c, cx=59, cy=55, rx=26, ry=5, seed=19)
    draw_flat_puddle(c, cx=34, cy=55, rx=14, ry=4, seed=31)

    for hx, hy, hw, hh in ((8, 51, 22, 7), (31, 45, 16, 5), (63, 47, 19, 6), (44, 54, 12, 5)):
        pad(c, hx, hy + 2, hw, hh - 1, "moss_olive", 1, notch=15)
        pad(c, hx + 1, hy, hw - 2, hh - 1, "moss_olive", 3, notch=15)
        pad(c, hx + 2, hy, max(5, hw // 2), max(2, hh - 3), "moss_olive", 4, notch=3)
    c.R(11, 51, 5, 2, "moss_olive", 5)
    c.R(66, 47, 5, 2, "moss_olive", 5)
    for lx, ly in ((63, 56), (72, 54)):
        pad(c, lx, ly, 5, 2, "lush_green", 5, notch=2)
        c.HL(lx + 1, ly + 2, 4, "spring_water", 1)

    # 2. BACK-CENTER STILT-ROOTED ALDER (cx=43, unified deep oak_foliage crown + arched stilt roots in water)
    for idx, leg in enumerate((
        [(41, 37, 2.5), (34, 43, 1.9), (31, 49, 1.5)],
        [(42, 38, 2.4), (38, 45, 1.8), (37, 52, 1.4)],
        [(44, 38, 2.3), (45, 45, 1.8), (46, 52, 1.4)],
        [(45, 37, 2.2), (51, 43, 1.7), (54, 49, 1.4)],
    )):
        draw_cyl_limb(c, leg, mat="red_cedar", shade_mat="oak_bark", lit_bias=(0 if idx < 2 else -1), seed=11 + idx * 5)
        ex, ey, _ = leg[-1]
        c.HL(int(ex) - 1, int(ey) + 1, 3, "spring_water", 0)
        c.HL(int(ex) - 2, int(ey) + 2, 3, "spring_water", 5)

    draw_cyl_limb(c, [(43, 39, 3.6), (42, 31, 3.1), (41, 23, 2.6)], mat="red_cedar", shade_mat="oak_bark", seed=23)
    draw_cyl_limb(c, [(41, 29, 2.4), (34, 22, 1.9)], mat="red_cedar", shade_mat="oak_bark", seed=29)
    draw_cyl_limb(c, [(44, 29, 2.3), (51, 22, 1.8)], mat="red_cedar", shade_mat="oak_bark", lit_bias=-1, seed=31)

    crown_tuft_lobe(c, 34, 25, 9, 6, mat="oak_foliage", seed=37, lower_skirt=True)
    crown_tuft_lobe(c, 50, 25, 10, 6, mat="oak_foliage", seed=41, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 52, 16, 10, 7, mat="oak_foliage", seed=43, lower_skirt=False)
    crown_tuft_lobe(c, 33, 16, 10, 7, mat="oak_foliage", seed=47, lower_skirt=False)
    crown_tuft_lobe(c, 43, 17, 11, 7, mat="oak_foliage", seed=53, lower_skirt=False)
    crown_tuft_lobe(c, 38, 9, 10, 6, mat="oak_foliage", seed=59, lower_skirt=False)
    crown_tuft_lobe(c, 47, 9, 9, 6, mat="oak_foliage", seed=61, lower_skirt=False)
    for kx, ky in ((36, 22), (46, 20), (42, 13)):
        c.R(kx, ky, 2, 3, "red_cedar", 2)
        c.P(kx, ky, "autumn_amber", 3)

    # 3. MID-RIGHT SECONDARY STILT-ROOTED ALDER (cx=72, unified cool pine_teal river-alder crown)
    cast_overlap_crevice(c, 61, 26, 8, 11, mats=("oak_foliage", "red_cedar"))
    for idx, leg in enumerate((
        [(71, 42, 2.2), (65, 47, 1.7), (62, 53, 1.4)],
        [(72, 43, 2.1), (70, 49, 1.6), (69, 55, 1.3)],
        [(74, 42, 2.0), (78, 48, 1.6), (81, 53, 1.3)],
    )):
        draw_cyl_limb(c, leg, mat="red_cedar", shade_mat="oak_bark", lit_bias=(0 if idx == 0 else -1), seed=67 + idx * 5)
        c.HL(int(leg[-1][0]) - 1, int(leg[-1][1]) + 1, 3, "spring_water", 0)
    draw_cyl_limb(c, [(72, 43, 3.0), (73, 35, 2.5), (72, 28, 2.1)], mat="red_cedar", shade_mat="oak_bark", seed=73)

    crown_tuft_lobe(c, 65, 31, 8, 6, mat="pine_teal", seed=79, lower_skirt=True)
    crown_tuft_lobe(c, 79, 31, 9, 6, mat="pine_teal", seed=83, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 78, 23, 9, 6, mat="pine_teal", seed=89, lower_skirt=False)
    crown_tuft_lobe(c, 68, 21, 10, 6, mat="pine_teal", seed=97, lower_skirt=False)
    c.R(73, 27, 2, 3, "red_cedar", 2)
    c.P(73, 27, "autumn_amber", 3)

    # 4. FOREGROUND-LEFT WEEPING WILLOW (cx=18, leaning oak_bark trunk + domed cascading frond curtains)
    cast_overlap_crevice(c, 28, 27, 8, 13, mats=("oak_foliage", "red_cedar"))
    draw_cyl_limb(c, [(17, 55, 3.8), (18, 46, 3.2), (19, 34, 2.7)], mat="oak_bark", seed=101)
    draw_cyl_limb(c, [(15, 53, 2.4), (10, 56, 1.7)], mat="oak_bark", seed=103)
    draw_cyl_limb(c, [(19, 53, 2.3), (24, 56, 1.6)], mat="oak_bark", lit_bias=-1, seed=107)
    draw_weeping_willow_crown(c, cx=18, y_top=14, seed=109)

    # 5. THREE STAGGERED CATTAIL REED CLUMPS (부들)
    draw_cattail_clump(c, bx=29, by=53, spikes=[(-2, 7, 5), (2, 5, 4)])
    draw_cattail_clump(c, bx=50, by=57, spikes=[(-3, 8, 6), (1, 6, 5), (4, 4, 4)])
    draw_cattail_clump(c, bx=84, by=54, spikes=[(-2, 8, 5), (2, 6, 5)])

    for tx, ty, tw, mat in ((34, 4, 5, "oak_foliage"), (41, 3, 5, "oak_foliage"), (64, 15, 5, "pine_teal"), (13, 12, 5, "lush_green")):
        pad(c, tx, ty, tw, 3, mat, c.ramp_len(mat) - 1, notch=3)

    polish_canvas(c, pinhole_max_y=56)
    c.foot_shadow(8, 57, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(44, 58, 14, h=2, mat="oak_foliage", t=0)
    return c


def build_moss_ruin_stand(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-grove-moss-ruin-stand (96x80, 6x5): Three 3/4 ancient oaks & ivy vines swallowing fluted Roman columns."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Staggered 3/4 Mossy Forest Ruin Floor & Broken Marble Stylobate Slabs
    for mx, my, mw, mh in ((9, 66, 28, 8), (33, 61, 33, 9), (60, 66, 29, 9)):
        pad(c, mx, my + 2, mw, mh - 1, "moss_olive", 1, notch=15)
        pad(c, mx + 2, my, mw - 4, mh - 1, "moss_olive", 2, notch=15)
        pad(c, mx + 3, my, max(6, mw // 2), max(3, mh - 4), "moss_olive", 3, notch=3)
    c.box3(23, 66, 16, 3, 3, "slate_stone", tt=4, ft=2, seed=5)
    c.box3(66, 68, 14, 3, 3, "roman_marble", tt=4, ft=2, seed=9)
    pad(c, 25, 66, 7, 2, "moss_olive", 4, notch=1)

    # 2. OAK 1: BACK-CENTER PATRIARCH ANCIENT OAK (cx=47, dense deep back-canopy + massive strangler roots)
    crown_tuft_lobe(c, 47, 29, 13, 8, mat="oak_foliage", seed=9, tone_shift=-2, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 34, 28, 11, 7, mat="oak_foliage", seed=11, lower_skirt=True)
    crown_tuft_lobe(c, 60, 27, 11, 7, mat="oak_foliage", seed=13, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_cyl_limb(c, [(47, 63, 5.3), (47, 50, 4.6), (46, 38, 4.1)], mat="oak_bark", seed=17)
    draw_cyl_limb(c, [(44, 40, 3.2), (37, 31, 2.5), (31, 23, 2.0)], mat="oak_bark", seed=19)
    draw_cyl_limb(c, [(49, 40, 3.1), (57, 31, 2.4), (62, 24, 1.9)], mat="oak_bark", lit_bias=-1, seed=23)
    draw_cyl_limb(c, [(44, 59, 3.2), (39, 64, 2.5), (34, 68, 1.9)], mat="oak_bark", seed=29)
    draw_cyl_limb(c, [(50, 59, 3.1), (56, 63, 2.4), (61, 66, 1.8)], mat="oak_bark", lit_bias=-1, seed=31)
    c.R(45, 48, 3, 5, "oak_bark", 0)

    crown_tuft_lobe(c, 61, 18, 11, 7, mat="oak_foliage", seed=37, lower_skirt=False)
    crown_tuft_lobe(c, 34, 18, 11, 7, mat="oak_foliage", seed=41, lower_skirt=False)
    crown_tuft_lobe(c, 47, 19, 12, 8, mat="oak_foliage", seed=43, lower_skirt=False)
    crown_tuft_lobe(c, 40, 10, 11, 7, mat="oak_foliage", seed=47, lower_skirt=False)
    crown_tuft_lobe(c, 53, 11, 11, 7, mat="oak_foliage", seed=53, lower_skirt=False)
    for bx, by in ((41, 24), (52, 22), (46, 14)):
        c.R(bx, by, 2, 2, "oak_bark", 2)
        c.P(bx + 1, by + 1, "oak_bark", 0)

    # 3. MID-RIGHT FLUTED ROMAN COLUMN WITH CLEAR 3/4 DORIC CAPITAL & ABACUS (cx=61, y=35..67)
    cast_overlap_crevice(c, 61, 38, 10, 7, mats=("oak_foliage", "oak_bark"))
    draw_fluted_roman_column(c, cx=61, y_top=35, y_base=67, hw=5, with_capital=True, seed=59)
    draw_cyl_limb(c, [(50, 56, 2.4), (56, 59, 2.0), (60, 62, 1.5)], mat="oak_bark", seed=61)
    draw_ivy_vine(c, [(56, 39), (60, 45), (64, 52), (60, 58)], seed=67)
    pad(c, 54, 35, 5, 2, "moss_olive", 4, notch=1)

    # 4. MID-LEFT-FRONT BROKEN FLUTED ROMAN COLUMN (cx=33, y=41..71, stepped 3/4 broken elliptical top)
    cast_overlap_crevice(c, 33, 45, 10, 7, mats=("oak_foliage", "oak_bark"))
    draw_fluted_roman_column(c, cx=33, y_top=41, y_base=71, hw=6, with_capital=False, seed=71)

    # 5. OAK 2: MID-LEFT LEANING ANCIENT OAK (cx=17, crown y=14..48, bough & root embracing left column)
    cast_overlap_crevice(c, 25, 29, 9, 14, mats=("oak_foliage", "oak_bark"))
    draw_cyl_limb(c, [(16, 70, 4.2), (16, 58, 3.6), (18, 45, 3.1)], mat="oak_bark", seed=73)
    draw_cyl_limb(c, [(14, 66, 2.7), (8, 71, 1.9)], mat="oak_bark", seed=79)
    draw_cyl_limb(c, [(19, 64, 2.6), (26, 67, 2.1), (32, 69, 1.6)], mat="oak_bark", seed=83)
    draw_cyl_limb(c, [(19, 45, 2.5), (26, 42, 2.0), (30, 43, 1.5)], mat="oak_bark", seed=89)
    draw_cyl_limb(c, [(16, 45, 2.5), (11, 37, 2.0)], mat="oak_bark", seed=97)

    crown_tuft_lobe(c, 11, 37, 9, 6, mat="oak_foliage", seed=101, lower_skirt=True)
    crown_tuft_lobe(c, 24, 36, 9, 6, mat="oak_foliage", seed=103, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 24, 26, 9, 6, mat="moss_olive", seed=107, lower_skirt=False)
    crown_tuft_lobe(c, 11, 26, 9, 7, mat="oak_foliage", seed=109, lower_skirt=False)
    crown_tuft_lobe(c, 17, 19, 10, 6, mat="moss_olive", seed=113, lower_skirt=False)
    draw_ivy_vine(c, [(29, 46), (34, 52), (37, 58), (32, 63)], seed=127)

    # 6. FOREGROUND FALLEN FLUTED MARBLE DRUM (x=41..57, y=64..73) cushioned in moss & oak roots
    draw_fallen_marble_drum(c, x=41, y=64)
    pad(c, 46, 63, 6, 3, "moss_olive", 4, notch=3)
    c.R(47, 63, 3, 2, "moss_olive", 5)
    draw_cyl_limb(c, [(47, 60, 2.2), (49, 65, 1.7), (52, 71, 1.4)], mat="oak_bark", seed=131)

    # 7. OAK 3: FRONT-RIGHT COMPANION ANCIENT OAK (cx=80, shifted right so Doric capital 3/4 top stays unobstructed!)
    cast_overlap_crevice(c, 71, 43, 7, 10, mats=("oak_foliage", "roman_marble"))
    draw_cyl_limb(c, [(80, 72, 3.6), (79, 61, 3.0), (78, 51, 2.6)], mat="oak_bark", seed=137)
    draw_cyl_limb(c, [(77, 68, 2.4), (71, 72, 1.8)], mat="oak_bark", seed=139)
    draw_cyl_limb(c, [(82, 68, 2.3), (88, 73, 1.7)], mat="oak_bark", lit_bias=-1, seed=149)
    draw_cyl_limb(c, [(77, 52, 2.2), (73, 45, 1.8)], mat="oak_bark", seed=151)
    draw_cyl_limb(c, [(80, 52, 2.1), (86, 45, 1.7)], mat="oak_bark", lit_bias=-1, seed=157)

    crown_tuft_lobe(c, 74, 46, 8, 6, mat="oak_foliage", seed=163, lower_skirt=True)
    crown_tuft_lobe(c, 85, 46, 8, 6, mat="oak_foliage", seed=167, tone_shift=-1, sun_crown=False, lower_skirt=True)
    crown_tuft_lobe(c, 84, 37, 8, 6, mat="oak_foliage", seed=173, lower_skirt=False)
    crown_tuft_lobe(c, 75, 36, 8, 6, mat="lush_green", seed=179, lower_skirt=False)
    crown_tuft_lobe(c, 79, 29, 8, 6, mat="lush_green", seed=181, lower_skirt=False)

    for tx, ty, tw, mat in (
        (35, 4, 6, "oak_foliage"),
        (45, 3, 6, "oak_foliage"),
        (12, 14, 5, "moss_olive"),
        (74, 24, 5, "lush_green"),
    ):
        pad(c, tx, ty, tw, 3, mat, c.ramp_len(mat) - 1, notch=3)

    polish_canvas(c, pinhole_max_y=72)
    c.foot_shadow(8, 73, 28, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(37, 73, 24, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(65, 74, 24, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-grove-marsh-alders", build_marsh_alders),
        ("bd-eco-grove-moss-ruin-stand", build_moss_ruin_stand),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
