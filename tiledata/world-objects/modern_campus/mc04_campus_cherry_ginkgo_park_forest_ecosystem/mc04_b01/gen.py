#!/usr/bin/env python3
"""mc04_b01 generator: 8 palette-locked 3/4 campus trees, groves, waterfall elder & living arch for MC04.

Items (fable-city.json):
  1. mc-w04-elder-pond-waterfall-zelkova (80x80, 5x5): Centennial zelkova shading stone cascade blue waterfall & pond
  2. mc-w04-elder-founder-sakura         (80x64, 5x4): Monumental founder cherry blossom giant + petal drifts
  3. mc-w04-grove-ginkgo-promenade       (80x64, 5x4): Sunny trio of golden autumn ginkgo trees + leaf carpet
  4. mc-w04-arch-sakura-wisteria-walk    (80x64, 5x4): Walkable sakura & wisteria pergola arch (open x=24..55, y>=28)
  5. mc-w04-tree-quad-zelkova            (64x64, 4x4): Classic sunlit emerald Keyaki-tufted zelkova shade tree
  6. mc-w04-tree-campus-sakura           (64x64, 4x4): Luminous pink blossom tree over banded dark cherry trunk
  7. mc-w04-tree-avenue-ginkgo           (48x64, 3x4): Crisp golden-yellow fan-leaf ginkgo tree
  8. mc-w04-tree-autumn-campus-maple     (64x64, 4x4): Vibrant scarlet-and-orange autumn maple tree
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, petal, moss, or stone cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft_block(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky stepped pixel tuft (2-5px) with clipped diagonal corners when >=4x3."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D root or bough with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
    crevice_mats: tuple[str, ...] = ("foliage", "green", "moss", "midori", "pink", "brick", "yellow", "orange", "maple", "red", "aka"),
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom tuft lobe with serrated 2-5px tufts & top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.5)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in crevice_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(c.ramp_len(main_mat) - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def sculpt_stepped_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: list[tuple[str, int]],
    *,
    crevice: tuple[str, int],
    jog_seed: int = 0,
    undercut_top: bool = False,
) -> None:
    """Sculpt a 3D stepped Keyaki foliage/blossom/ginkgo/maple lobe out of chunky 2-5px tufts."""
    if undercut_top:
        for dx in range(-rx + 2, rx - 1):
            for uy in range(cy - ry - 1, cy - ry + 2):
                if mc.on(cx + dx, uy):
                    mc.P(cx + dx, uy, crevice[0], crevice[1])

    for band in range(-ry, ry + 1, 2):
        ny = band / float(max(1, ry))
        ay = abs(ny)
        if ay < 0.30:
            half_w = rx
        elif ay < 0.58:
            half_w = rx - 2
        elif ay < 0.82:
            half_w = max(4, rx - 4)
        else:
            half_w = max(3, rx - 6)

        b_idx = (band // 2) + jog_seed
        left_jog = 1 if (b_idx % 3 == 0 and ay < 0.75) else 0
        right_jog = 1 if ((b_idx + 1) % 3 == 0 and ay < 0.75) else 0
        x0 = cx - half_w + left_jog
        x1 = cx + half_w - right_jog
        if x1 - x0 < 3:
            continue

        for dy in (0, 1):
            py = cy + band + dy
            if py > cy + ry:
                continue
            span = x1 - x0 + 1
            for i in range(span):
                px = x0 + i
                bx = (px - cx) // 3
                by = (py - cy) // 2
                diag = bx * 0.55 + by * 0.85
                if diag <= -1.9:
                    mat, t = tones[4]
                elif diag <= -0.5:
                    mat, t = tones[3]
                elif diag <= 0.8:
                    mat, t = tones[2]
                elif diag <= 1.9:
                    mat, t = tones[1]
                else:
                    mat, t = tones[0]

                is_bot = py >= cy + ry - 1 or (dy == 1 and ay >= 0.74 and i > span // 3)
                is_rt = i >= span - 1 and ny > -0.10
                if is_bot and i > span // 4:
                    mat, t = tones[0]
                elif is_rt:
                    mat, t = tones[0] if ny > 0.25 else tones[1]
                mc.P(px, py, mat, t)

    tuft_specs = [
        (-rx // 2 - 1, -ry // 2 - 1, 5, 3, tones[4]),
        (-2, -ry + 1, 4, 2, tones[4]),
        (-rx + 2, -2, 4, 3, tones[3]),
        (1, -ry // 2 + 1, 5, 3, tones[3]),
        (-rx // 2, 1, 5, 3, tones[2]),
        (rx // 3 - 1, -2, 4, 3, tones[2]),
        (-3, ry // 2 - 1, 4, 2, tones[1]),
        (rx // 3 - 1, ry // 3, 4, 3, tones[1]),
    ]
    for ox, oy, tw, th, (tmat, tt) in tuft_specs:
        tx, ty = cx + ox, cy + oy
        if mc.on(tx + 1, ty + 1):
            paint_tuft_block(mc, tx, ty, tw, th, tmat, tt)


def paint_mounded_drift(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    *,
    crest_mat: str,
    crest_t: int,
    mid_mat: str,
    mid_t: int,
    lip_mat: str,
    lip_t: int,
) -> None:
    """Paint an organic 3/4 mounded petal/leaf/moss drift cushion (>=3px thick)."""
    mc.HL(x + 2, y, max(3, w - 4), crest_mat, crest_t)
    mc.HL(x + 1, y + 1, w - 2, mid_mat, mid_t)
    mc.HL(x + 1, y + 1, max(2, (w - 2) // 2), crest_mat, crest_t)
    mc.HL(x, y + 2, w, lip_mat, lip_t)
    mc.HL(x, y + 2, 2, mid_mat, mid_t)


def paint_stone_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_top: bool = True,
    seed: int = 13,
) -> None:
    """Paint a 3/4 landscaped granite stone boulder with sunlit top plane & front/right faces."""
    # Top 3/4 sunlit granite slab
    for dy in range(top_h):
        trim = 1 if dy in (0, top_h - 1) and w >= 6 else 0
        for dx in range(trim, w - trim):
            mat = "stone" if (h32(x + dx, y + dy, seed) % 3 != 0) else "flagstone"
            tone = 5 if (dx < w * 0.55 and dy < top_h - 1) else 4
            c.P(x + dx, y + dy, mat, min(c.ramp_len(mat) - 1, tone))
    # 1px sunlit front bevel
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 6)
    # Front & shaded right vertical face
    for dy in range(front_h):
        py = y + top_h + dy
        trim = 1 if dy == front_h - 1 and w >= 6 else 0
        for dx in range(trim, w - trim):
            frac = dx / max(1, w - 1)
            if dy == 0 and frac < 0.72:
                c.P(x + dx, py, "flagstone", 2)
            elif frac < 0.35:
                c.P(x + dx, py, "stone", 3 if dy < front_h - 1 else 2)
            elif frac < 0.72:
                c.P(x + dx, py, "flagstone", 2 if dy < front_h - 1 else 1)
            else:
                c.P(x + dx, py, "stone", 1 if dy < front_h - 1 else 0)
    if moss_top and w >= 6:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), max(2, top_h - 1), "moss", 4)
        c.HL(x + 2, y, max(2, w // 3), "moss", 5)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    crown_mats: set[str] | None = None,
    skip_mats: set[str] | None = None,
) -> None:
    """Eliminate isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    cmats = crown_mats or {
        "foliage", "green", "moss", "midori",
        "pink", "kinari", "cream",
        "yellow", "orange", "straw",
        "red", "maple", "aka",
    }
    skips = skip_mats or {"ink", "blue", "coolwhite", "white"}

    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in skips:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in skips:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in cmats:
                if dn_e or (rt_e and not up_e):
                    min_shd = 1 if mat in ("pink", "kinari", "cream", "yellow", "straw") else 0
                    c.P(x, y, mat, min(tone, min_shd if (dn_e and rt_e) else min_shd + 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(2, min(tone, 3)))


# ── 1. mc-w04-elder-pond-waterfall-zelkova (80x80) ────────────────────────────


def build_elder_pond_waterfall_zelkova(ramps: PaletteRamps) -> MaterialCanvas:
    """80x80: Grand 3/4 centennial campus zelkova shading a stone cascade blue waterfall & reflection pond."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded emerald under-canopy pockets
    sculpt_tuft_lobe(c, 16, 28, 12, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_tuft_lobe(c, 39, 27, 13, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=12)
    sculpt_tuft_lobe(c, 63, 29, 12, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=13)

    # 2. Landscaped 3/4 Granite Cascade Rockery & Blue Reflection Pond Basin (right-front x=33..76, y=41..75)
    # Upper rockery headwall boulders flanking waterfall source basin
    paint_stone_boulder(c, 41, 41, 12, 4, 8, moss_top=True, seed=21)
    paint_stone_boulder(c, 60, 42, 13, 4, 9, moss_top=True, seed=22)
    # Stepped mid-cascade rock shelves framing the waterfall chute
    paint_stone_boulder(c, 39, 50, 12, 4, 11, moss_top=True, seed=23)
    paint_stone_boulder(c, 61, 51, 14, 4, 11, moss_top=True, seed=24)

    # Wet dark granite chute wall behind waterfall (x=49..62, y=44..63)
    c.R(49, 44, 14, 19, "stone", 1)
    c.R(59, 46, 4, 17, "stone", 0)

    # Upper 3/4 water source pool above spillway (x=49..61, y=43..47)
    c.R(50, 43, 11, 4, "blue", 3)
    c.HL(51, 43, 8, "stone", 2)
    c.HL(50, 44, 9, "blue", 4)
    c.HL(51, 45, 7, "blue", 5)

    # 3/4 Stone-rimmed Reflection Pond Basin (x=33..76, y=60..75)
    # Rear pond stone curb
    paint_stone_boulder(c, 34, 58, 13, 3, 5, moss_top=True, seed=25)
    paint_stone_boulder(c, 65, 59, 11, 3, 6, moss_top=True, seed=26)

    # Sunken blue reflection pond water plane (x=36..72, y=62..73)
    for py in range(62, 74):
        trim = 2 if py in (62, 73) else (1 if py in (63, 72) else 0)
        for px in range(36 + trim, 73 - trim):
            # 3/4 water depth & tree-shade gradient (deeper blue under tree overhang on left/top, brighter sky reflection center)
            dist_splash = math.hypot((px - 55) * 0.7, (py - 65) * 1.1)
            if py == 62:
                c.P(px, py, "blue", 1)
            elif dist_splash < 5.2:
                c.P(px, py, "blue", 5 if (px + py) % 3 != 0 else 4)
            elif dist_splash < 9.5:
                c.P(px, py, "blue", 4 if (px // 2 + py) % 2 == 0 else 3)
            elif px < 44 or px > 67:
                c.P(px, py, "blue", 2 if py < 70 else 1)
            else:
                c.P(px, py, "blue", 3 if (px // 3 + py) % 2 == 0 else 2)

    # Cascading BLUE Waterfall (x=50..61, y=46..63 -> 18px tall uninterrupted vertical blue water cascade!)
    for wy in range(46, 64):
        # Stepped rock-shelf bulge at wy=53..54 widens stream slightly by 1px
        widen = 1 if wy >= 54 else 0
        wx0 = 50 - widen
        wx1 = 60 + widen
        for wx in range(wx0, wx1 + 1):
            rel = (wx - wx0) / max(1, wx1 - wx0)
            streak = (wx + wy // 3) % 3
            if rel < 0.28:
                bt = 5 if (wy in (46, 47, 54, 55, 62) or streak == 0) else 4
            elif rel < 0.65:
                bt = 4 if (wy in (46, 54, 62) or streak == 1) else 3
            elif rel < 0.86:
                bt = 3 if streak == 0 else 2
            else:
                bt = 2 if wy < 58 else 1
            c.P(wx, wy, "blue", bt)

    # Crisp 2px foam crests at spillway lip, mid-cascade step & plunge pool (keeping columns x=52..59 pure vertical blue >=16px!)
    c.HL(50, 46, 2, "coolwhite", 5)
    c.HL(49, 54, 2, "coolwhite", 5)
    c.R(49, 63, 13, 2, "blue", 5)
    c.HL(50, 63, 4, "coolwhite", 5)
    c.HL(56, 64, 5, "coolwhite", 5)
    c.HL(52, 64, 3, "white", 6)
    # Horizontal pond reflection ripples & floating emerald lilypads
    c.HL(43, 67, 6, "blue", 5)
    c.HL(57, 69, 7, "blue", 5)
    c.HL(48, 71, 6, "blue", 4)
    stamp_pad(c, 39, 68, 4, 2, "green", 4)
    stamp_pad(c, 64, 67, 4, 2, "foliage", 5)
    c.R(65, 66, 2, 2, "pink", 4)  # tiny waterlily bloom

    # Foreground 3/4 Pond Curb Boulders wrapping lower rim (y=71..76)
    paint_stone_boulder(c, 33, 68, 10, 3, 4, moss_top=True, seed=27)
    paint_stone_boulder(c, 42, 72, 13, 2, 3, moss_top=False, seed=28)
    paint_stone_boulder(c, 54, 72, 13, 2, 3, moss_top=False, seed=29)
    paint_stone_boulder(c, 66, 68, 10, 3, 5, moss_top=True, seed=30)

    # 3. Centennial Campus Keyaki Zelkova Trunk, Vase Boughs & Spreading Roots (x=6..45, y=28..75)
    # Back roots & waterside fern tufts
    thick_limb(c, [(20, 56, 5), (12, 64, 5), (6, 71, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 6, 66, 6, 3, "foliage", 4)
    stamp_pad(c, 13, 62, 5, 3, "moss", 4)

    # Wide broom/vase primary boughs overarching both quad lawn (left) & waterfall (right)
    thick_limb(c, [(22, 41, 6), (14, 33, 5), (8, 27, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(27, 38, 6), (25, 29, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 41, 7), (44, 34, 6), (57, 29, 5), (67, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # Fluted centennial zelkova trunk (x=18..35, y=37..72)
    for y in range(37, 73):
        tf = max(0.0, (y - 52) / 20.0)
        xl = int(round(19 - 5 * tf))
        xr = int(round(33 + 4 * tf))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 4 + x // 3) % 3
            if fx < 0.22:
                c.P(x, y, "cedar" if plate != 1 else "stone", 5 if fx < 0.12 else 4)
            elif fx < 0.52:
                c.P(x, y, "wood" if plate != 0 else "cedar", 4 if plate == 2 else 3)
            elif fx < 0.78:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    c.R(25, 42, 2, 18, "wood", 1)
    c.R(30, 40, 2, 22, "darkwood", 1)
    c.R(16, 65, 6, 8, "darkwood", 0)
    c.R(28, 65, 6, 8, "darkwood", 0)

    # Front spreading buttress roots (left roots on campus grass, right root clasping pond boulder!)
    thick_limb(c, [(20, 57, 6), (14, 66, 5), (10, 74, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 58, 5), (23, 67, 5), (22, 75, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 56, 6), (35, 63, 5), (37, 69, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Velvety moss pads on trunk crotch & root toes
    stamp_pad(c, 19, 44, 6, 4, "moss", 4)
    stamp_pad(c, 20, 43, 4, 2, "moss", 5)
    stamp_pad(c, 13, 71, 6, 4, "moss", 4)
    stamp_pad(c, 25, 71, 6, 4, "foliage", 3)

    # 4. Grand 80px-wide Sunlit Centennial Keyaki Canopy (12 overlapping 3D leaf-tuft lobes)
    sculpt_tuft_lobe(c, 11, 27, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=41)
    sculpt_tuft_lobe(c, 68, 28, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=42)
    sculpt_tuft_lobe(c, 27, 30, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=43)
    sculpt_tuft_lobe(c, 50, 29, 12, 7, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=44)

    sculpt_tuft_lobe(c, 15, 18, 12, 7, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=45)
    sculpt_tuft_lobe(c, 36, 19, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=46)
    sculpt_tuft_lobe(c, 59, 19, 13, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=47)

    sculpt_tuft_lobe(c, 23, 10, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=48)
    sculpt_tuft_lobe(c, 48, 11, 12, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=49)
    sculpt_tuft_lobe(c, 35, 7, 12, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=50)

    cleanup_confetti_and_selout(c)

    # 5. Grounded 2px opaque foot_shadow under left tree roots & right pond stonework
    c.foot_shadow(5, 72, 8, h=2, mat="ink", t=0)
    c.foot_shadow(9, 75, 26, h=2, mat="ink", t=0)
    c.foot_shadow(34, 75, 42, h=2, mat="ink", t=0)
    return c


# ── 2. mc-w04-elder-founder-sakura (80x64) ────────────────────────────────────


def build_elder_founder_sakura(ramps: PaletteRamps) -> MaterialCanvas:
    """80x64: Monumental 3/4 campus quad cherry blossom giant with pink-and-cream shelves & petal drift."""
    mc = MaterialCanvas(80, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]
    hi_blossom = [("pink", 2), ("pink", 3), ("pink", 4), ("kinari", 5), ("cream", 6)]

    # 1. Rear under-canopy blossom shelves
    mc.R(20, 16, 40, 14, "pink", 1)
    sculpt_stepped_lobe(mc, 14, 23, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=1)
    sculpt_stepped_lobe(mc, 65, 24, 11, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 40, 20, 16, 8, back_blossom, crevice=("brick", 1), jog_seed=0)

    # 2. Monumental Gnarled Banded Dark-Cherry Trunk, Wide Horizontal Boughs & Founder Memorial Plaque
    mc.R(31, 51, 17, 6, "darkwood", 1)
    mc.R(33, 56, 13, 3, "ink", 0)

    # Wide spreading root flare across campus lawn
    thick_limb(mc, [(32, 48, 5), (23, 54, 5), (13, 58, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(mc, [(36, 50, 5), (30, 56, 5), (26, 59, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(43, 50, 5), (48, 56, 5), (52, 59, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(mc, [(46, 48, 5), (55, 53, 4), (65, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Banded centennial cherry trunk (x=30..48, y=29..54) with horizontal lenticel bark rings
    for y in range(29, 55):
        sway = -1 if y < 39 else 0
        flare = max(0, (y - 45) // 2)
        lx = 31 + sway - flare
        rx = 46 + sway + flare
        span = rx - lx + 1
        lenticel = (y % 4 == 0)
        for i in range(span):
            px = lx + i
            rel = i / max(1, span - 1)
            if rel < 0.18:
                mc.P(px, y, "cedar", 5 if not lenticel else 3)
            elif rel < 0.44:
                mc.P(px, y, "cedar" if not lenticel else "wood", 4 if not lenticel else 2)
            elif rel < 0.72:
                mc.P(px, y, "wood", 3 if not lenticel else 1)
            else:
                mc.P(px, y, "darkwood", 2 if (rel < 0.88 and not lenticel) else 1)

    # Distinct cherry bark lenticel knots & shaded fork hollow
    mc.R(34, 37, 4, 2, "darkwood", 1)
    mc.R(40, 43, 4, 2, "darkwood", 1)
    mc.R(33, 47, 4, 2, "cedar", 4)
    mc.R(36, 30, 6, 4, "darkwood", 1)

    # Four monumental sweeping cherry boughs supporting outer canopy shelves
    thick_limb(mc, [(32, 34, 6), (21, 29, 5), (10, 25, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(mc, [(36, 32, 5), (30, 24, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(mc, [(42, 32, 5), (48, 24, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(mc, [(45, 34, 6), (57, 29, 5), (69, 26, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)

    # Small 3/4 Campus Founder's Granite Plaque Monument tucked beside right root (x=54..64, y=47..57)
    paint_stone_boulder(mc, 54, 47, 10, 3, 7, moss_top=False, seed=61)
    mc.R(56, 51, 5, 3, "cha", 2)
    mc.HL(56, 51, 4, "yellow", 4)  # glinting bronze founder plaque

    # 3. Multi-Tiered Pink-and-Cream Sakura Canopy Shelves (9 stepped 3D blossom lobes)
    sculpt_stepped_lobe(mc, 11, 25, 10, 7, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 69, 26, 10, 7, mid_blossom, crevice=("brick", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 26, 26, 11, 6, mid_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 53, 26, 11, 6, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(mc, 18, 17, 12, 7, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 61, 18, 12, 7, mid_blossom, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 39, 18, 13, 7, crown_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(mc, 27, 10, 12, 6, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 51, 11, 12, 6, crown_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 38, 7, 12, 5, hi_blossom, crevice=("pink", 2), jog_seed=2, undercut_top=True)

    # Sunlit cream/kinari top-left crown tufts & fresh spring green leaf accents
    for tx, ty, tw, th, mat, tt in [
        (28, 3, 6, 2, "cream", 6),
        (35, 3, 6, 2, "kinari", 5),
        (17, 7, 5, 3, "cream", 6),
        (10, 13, 5, 3, "kinari", 5),
        (22, 13, 5, 3, "cream", 6),
        (45, 8, 5, 2, "kinari", 5),
        (20, 29, 4, 2, "foliage", 4),
        (56, 30, 4, 2, "foliage", 3),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    # 4. Mounded 3/4 Sakura Petal Drifts & Quad Lawn Moss Cushions
    paint_tuft_block(mc, 19, 54, 5, 2, "moss", 4)
    paint_tuft_block(mc, 48, 54, 4, 2, "foliage", 4)
    paint_mounded_drift(mc, 7, 56, 11, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 23, 57, 12, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 42, 57, 11, crest_mat="pink", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 62, 56, 10, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=1)

    cleanup_confetti_and_selout(mc)
    mc.foot_shadow(7, 59, 66, h=2, mat="ink", t=0)
    mc.foot_shadow(20, 61, 38, h=1, mat="ink", t=1)
    return mc


# ── 3. mc-w04-grove-ginkgo-promenade (80x64) ──────────────────────────────────


def _paint_single_ginkgo_trunk(
    c: MaterialCanvas,
    xc: int,
    y_top: int,
    y_bot: int,
    half_w: int,
    *,
    lit_shift: int = 0,
) -> None:
    """Sculpt one furrowed 3/4 ginkgo trunk + flared roots."""
    for y in range(y_top, y_bot + 1):
        flare = max(0, (y - (y_bot - 5)) // 2)
        xl = xc - half_w - flare
        xr = xc + half_w + flare
        span = max(3, xr - xl + 1)
        for i in range(span):
            px = xl + i
            rel = i / max(1, span - 1)
            if y < y_top + 4:
                c.P(px, y, "wood", 2 if rel < 0.5 else 1)
            elif rel < 0.25:
                c.P(px, y, "cedar", min(5, 4 + lit_shift))
            elif rel < 0.55:
                c.P(px, y, "wood", 4 if (y // 3 + i) % 2 == 0 else 3)
            elif rel < 0.82:
                c.P(px, y, "wood", 2)
            else:
                c.P(px, y, "darkwood", 1)
    thick_limb(c, [(xc - half_w, y_bot - 3, 4), (xc - half_w - 5, y_bot + 1, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(xc + half_w, y_bot - 3, 4), (xc + half_w + 5, y_bot + 1, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)


def build_grove_ginkgo_promenade(ramps: PaletteRamps) -> MaterialCanvas:
    """80x64: Sunny 3/4 trio of golden-yellow autumn ginkgo trees with fallen fan-leaf carpet."""
    c = MaterialCanvas(80, 64, ramps)

    rear_gold = [("orange", 1), ("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4)]
    sun_gold = [("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4), ("yellow", 5)]
    amber_gold = [("maple", 1), ("orange", 2), ("orange", 3), ("yellow", 4), ("yellow", 5)]

    # 1. Rear-Center Tall Promenade Ginkgo (staggered deeper at y_bot=53)
    _paint_single_ginkgo_trunk(c, 40, 27, 53, 3, lit_shift=0)
    thick_limb(c, [(39, 31, 4), (33, 25, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 31, 4), (47, 25, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 2. Low 3/4 Campus Promenade Granite Curb Stones (x=12..68, y=52..57)
    paint_stone_boulder(c, 26, 52, 11, 2, 3, moss_top=False, seed=71)
    paint_stone_boulder(c, 45, 52, 11, 2, 3, moss_top=False, seed=72)

    # 3. Front-Left & Front-Right Promenade Ginkgo Trunks (y_bot=57 & y_bot=58)
    _paint_single_ginkgo_trunk(c, 19, 31, 57, 4, lit_shift=1)
    thick_limb(c, [(17, 35, 4), (11, 28, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(21, 35, 4), (27, 29, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    _paint_single_ginkgo_trunk(c, 61, 33, 58, 4, lit_shift=0)
    thick_limb(c, [(59, 37, 4), (53, 30, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(63, 37, 4), (69, 31, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 4. Three Distinct Flame-Spire Stepped Golden Ginkgo Crowns (with clear inter-tree depth notches!)
    # Rear-center tallest ginkgo spire (x=27..53, y=3..31)
    sculpt_stepped_lobe(c, 33, 23, 8, 6, rear_gold, crevice=("orange", 1), jog_seed=1)
    sculpt_stepped_lobe(c, 47, 23, 8, 6, rear_gold, crevice=("orange", 1), jog_seed=2)
    sculpt_stepped_lobe(c, 40, 15, 10, 7, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 40, 7, 7, 5, sun_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    paint_tuft_block(c, 37, 2, 5, 2, "yellow", 5)

    # Front-left sunlit golden ginkgo crown (x=3..34, y=7..36)
    sculpt_stepped_lobe(c, 11, 29, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=2)
    sculpt_stepped_lobe(c, 26, 29, 8, 6, amber_gold, crevice=("orange", 1), jog_seed=0)
    sculpt_stepped_lobe(c, 13, 20, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 21, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 18, 12, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)
    paint_tuft_block(c, 15, 6, 5, 3, "yellow", 5)
    paint_tuft_block(c, 7, 17, 4, 3, "yellow", 5)

    # Front-right warm amber-gold ginkgo crown (x=47..76, y=9..38)
    sculpt_stepped_lobe(c, 54, 31, 8, 6, amber_gold, crevice=("maple", 1), jog_seed=1)
    sculpt_stepped_lobe(c, 68, 31, 8, 6, amber_gold, crevice=("maple", 1), jog_seed=2)
    sculpt_stepped_lobe(c, 56, 22, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 67, 23, 8, 6, amber_gold, crevice=("orange", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 61, 14, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    paint_tuft_block(c, 58, 8, 5, 3, "yellow", 5)

    # 5. Continuous Stepped Golden Fan-Leaf Carpet across the Promenade Floor (y=54..60)
    paint_tuft_block(c, 24, 54, 4, 2, "moss", 3)
    paint_tuft_block(c, 53, 54, 4, 2, "moss", 3)
    paint_mounded_drift(c, 6, 56, 13, crest_mat="yellow", crest_t=5, mid_mat="yellow", mid_t=4, lip_mat="orange", lip_t=3)
    paint_mounded_drift(c, 20, 57, 14, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=4, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 34, 55, 13, crest_mat="yellow", crest_t=4, mid_mat="orange", mid_t=3, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 47, 57, 13, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=4, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 60, 56, 13, crest_mat="orange", crest_t=4, mid_mat="orange", mid_t=3, lip_mat="maple", lip_t=2)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(6, 59, 67, h=2, mat="ink", t=0)
    c.foot_shadow(18, 61, 45, h=1, mat="ink", t=1)
    return c


# ── 4. mc-w04-arch-sakura-wisteria-walk (80x64) ───────────────────────────────


def _paint_wisteria_raceme(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    length: int,
    *,
    lit_left: bool = True,
) -> None:
    """Paint a chunky tapered purple-pink wisteria flower cluster (3-4px wide top -> 2px tip)."""
    for dy in range(length):
        py = y_top + dy
        frac = dy / max(1, length - 1)
        w = 4 if frac < 0.45 else (3 if frac < 0.80 else 2)
        ox = 0 if w >= 3 else 1
        for dx in range(w):
            px = x + ox + dx
            is_l = dx == 0 or (w == 4 and dx == 1 and lit_left)
            if frac < 0.28:
                # Upper sunlit violet-pink florets
                mat, t = ("kinari", 5) if (dx == 0 and lit_left) else (("pink", 4) if is_l else ("navy", 4))
            elif frac < 0.68:
                # Mid periwinkle-purple & pink raceme body
                mat, t = ("pink", 4) if (dx == 0 and dy % 2 == 0) else (("navy", 5) if is_l else ("navy", 3))
            else:
                # Tapered violet-indigo pendant bud tip
                mat, t = ("pink", 3) if (dx == 0 and lit_left) else ("navy", 3 if dx == 0 else 2)
            c.P(px, py, mat, t)


def build_arch_sakura_wisteria_walk(ramps: PaletteRamps) -> MaterialCanvas:
    """80x64: Walkable 3/4 campus pergola/living-bough archway of sakura & wisteria.

    HOOK ENFORCED: Open 2-tile center walkway (x=24..55, y>=28) is 100% transparent!
    """
    c = MaterialCanvas(80, 64, ramps)

    sakura_mid = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    sakura_hi = [("pink", 2), ("pink", 3), ("pink", 4), ("kinari", 5), ("cream", 6)]
    wist_leaf = [("foliage", 1), ("foliage", 2), ("green", 3), ("foliage", 4), ("foliage", 5)]

    # 1. Left Pier (strictly within x=3..23, y=22..61)
    # 3/4 Granite campus pillar plinth
    paint_stone_boulder(c, 5, 50, 14, 3, 6, moss_top=False, seed=81)
    # Cedar pergola timber post (x=7..12, y=22..51) + twining dark-banded sakura trunk (x=13..20, y=22..55)
    for y in range(22, 52):
        c.HL(7, y, 2, "cedar", 5 if y > 26 else 3)
        c.HL(9, y, 2, "wood", 4 if y > 26 else 2)
        c.HL(11, y, 2, "wood", 2)
    for y in range(22, 56):
        sw = int(round(math.sin(y * 0.25) * 1.0))
        lx = max(12, min(15, 13 + sw))
        band = (y % 4 == 0)
        c.HL(lx, y, 2, "cedar", 4 if not band else 2)
        c.HL(lx + 2, y, 3, "wood", 3 if not band else 1)
        c.HL(lx + 5, y, 2, "darkwood", 1)
    # Left base petal drift & moss cushion (x=4..22, y=56..60)
    paint_tuft_block(c, 16, 54, 5, 3, "moss", 4)
    paint_mounded_drift(c, 4, 57, 17, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)

    # 2. Right Pier (strictly within x=56..76, y=22..61)
    paint_stone_boulder(c, 61, 50, 14, 3, 6, moss_top=False, seed=82)
    # Spiraling woody wisteria vine stem (x=59..65, y=22..55) + cedar pergola post (x=66..71, y=22..51)
    for y in range(22, 56):
        sw = int(round(math.cos(y * 0.25) * 1.0))
        lx = max(58, min(61, 59 + sw))
        c.HL(lx, y, 2, "cedar", 4)
        c.HL(lx + 2, y, 3, "wood", 2)
        c.HL(lx + 5, y, 2, "darkwood", 1)
    for y in range(22, 52):
        c.HL(66, y, 2, "cedar", 4 if y > 26 else 2)
        c.HL(68, y, 2, "wood", 3 if y > 26 else 1)
        c.HL(70, y, 2, "darkwood", 1)
    paint_tuft_block(c, 58, 54, 5, 3, "foliage", 3)
    paint_mounded_drift(c, 58, 57, 17, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="navy", lip_t=3)

    # 3. Overhead 3/4 Timber Pergola Beam & Arching Sakura Boughs (y=14..23, spanning x=4..75)
    # Projecting pergola rafter tails & main lintel beam
    c.R(4, 17, 72, 2, "cedar", 5)     # 3/4 sunlit beam top plane
    c.R(4, 19, 72, 2, "wood", 3)      # beam front face
    c.R(5, 21, 70, 2, "darkwood", 1)  # shaded soffit underside
    # Cross-rafter notches every 8px along beam for rich 3/4 architectural pergola craft
    for rx in range(8, 72, 8):
        c.R(rx, 16, 3, 2, "cedar", 6)
        c.R(rx, 18, 3, 3, "wood", 4)
        c.P(rx + 2, 20, "darkwood", 1)

    # Arching cherry boughs weaving over pergola lintel
    thick_limb(c, [(15, 23, 5), (23, 17, 4), (36, 14, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(64, 23, 5), (56, 17, 4), (44, 14, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 4. Overhead Lush Sakura Blossom & Emerald Wisteria-Vine Canopy (y=2..20)
    sculpt_stepped_lobe(c, 13, 16, 10, 6, sakura_mid, crevice=("pink", 1), jog_seed=1)
    sculpt_stepped_lobe(c, 67, 16, 10, 6, sakura_mid, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(c, 28, 13, 11, 6, wist_leaf, crevice=("foliage", 1), jog_seed=0)
    sculpt_stepped_lobe(c, 52, 13, 11, 6, wist_leaf, crevice=("foliage", 1), jog_seed=1)

    sculpt_stepped_lobe(c, 19, 10, 11, 6, sakura_hi, crevice=("pink", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 61, 11, 11, 6, sakura_mid, crevice=("pink", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 40, 9, 13, 6, sakura_hi, crevice=("pink", 2), jog_seed=1, undercut_top=True)

    # Top-left cream blossom highlights & fresh emerald vine-leaf tufts
    paint_tuft_block(c, 31, 3, 6, 2, "cream", 6)
    paint_tuft_block(c, 13, 5, 5, 2, "cream", 6)
    paint_tuft_block(c, 24, 15, 5, 3, "foliage", 5)
    paint_tuft_block(c, 49, 15, 5, 3, "green", 4)

    # 5. Trailing Purple-Pink Wisteria Racemes!
    # Center walkway racemes (x=24..55) strictly hang from y=19..27 (NEVER y>=28!)
    for wx, wy0, wlen in [
        (25, 19, 8),   # y=19..26
        (31, 18, 9),   # y=18..26
        (37, 19, 9),   # y=19..27
        (43, 18, 9),   # y=18..26
        (49, 19, 8),   # y=19..26
    ]:
        _paint_wisteria_raceme(c, wx, wy0, wlen, lit_left=(wx < 45))

    # Longer framing wisteria curtains hugging inner pier shoulders (x<=20 and x>=57, outside x=24..55!)
    _paint_wisteria_raceme(c, 18, 20, 14, lit_left=True)   # x=18..21, y=20..33
    _paint_wisteria_raceme(c, 8, 20, 11, lit_left=True)    # x=8..11, y=20..30
    _paint_wisteria_raceme(c, 58, 20, 14, lit_left=False)  # x=58..61, y=20..33
    _paint_wisteria_raceme(c, 68, 20, 11, lit_left=False)  # x=68..71, y=20..30

    cleanup_confetti_and_selout(c, skip_mats={"ink", "navy"})

    # Grounded 2px foot_shadow under left and right piers ONLY
    c.foot_shadow(4, 60, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 60, 19, h=2, mat="ink", t=0)

    # Hard guarantee: clear x=24..55, y>=28 so center 2-tile walkway is 100% open!
    for py in range(28, 64):
        for px in range(24, 56):
            c.P(px, py, None)
    return c


# ── 5. mc-w04-tree-quad-zelkova (64x64) ───────────────────────────────────────


def build_tree_quad_zelkova(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64: Classic 3/4 sunlit emerald Keyaki-tufted zelkova shade tree."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded Keyaki foliage pockets behind broom boughs
    sculpt_tuft_lobe(c, 15, 25, 11, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=51)
    sculpt_tuft_lobe(c, 49, 26, 11, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=52)

    # 2. Classic Keyaki Broom-Vase Trunk, Ascending Limbs & Spreading Quad Roots
    thick_limb(c, [(26, 49, 4), (18, 54, 4), (10, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 49, 4), (45, 54, 4), (53, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Ascending broom boughs
    thick_limb(c, [(28, 37, 5), (19, 29, 4), (11, 24, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(31, 36, 5), (31, 26, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 37, 5), (44, 30, 4), (52, 25, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Fluted grey-brown Keyaki trunk (x=25..38, y=35..56)
    for y in range(35, 57):
        flare = max(0, (y - 47) // 2)
        xl, xr = 26 - flare, 37 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = (y // 4 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate != 1 else "stone", 5 if fx < 0.14 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)

    c.R(31, 39, 2, 14, "wood", 1)
    c.R(29, 53, 6, 5, "darkwood", 0)
    thick_limb(c, [(28, 50, 5), (24, 56, 4), (21, 59, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 50, 5), (39, 56, 4), (42, 59, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Quad lawn moss & clover tufts around root toes
    stamp_pad(c, 13, 55, 6, 3, "moss", 4)
    stamp_pad(c, 25, 56, 5, 3, "foliage", 3)
    stamp_pad(c, 44, 55, 6, 3, "green", 3)

    # 3. Broad Multi-Lobed Emerald Keyaki Crown (9 distinct overlapping 3D tuft lobes)
    sculpt_tuft_lobe(c, 11, 26, 9, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=61)
    sculpt_tuft_lobe(c, 53, 27, 9, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=62)
    sculpt_tuft_lobe(c, 25, 26, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=63)
    sculpt_tuft_lobe(c, 39, 26, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=64)

    sculpt_tuft_lobe(c, 15, 15, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=65)
    sculpt_tuft_lobe(c, 49, 16, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=66)
    sculpt_tuft_lobe(c, 32, 16, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=67)

    sculpt_tuft_lobe(c, 23, 9, 10, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=68)
    sculpt_tuft_lobe(c, 40, 10, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=4, shd_t=1, seed=69)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 44, h=2, mat="ink", t=0)
    return c


# ── 6. mc-w04-tree-campus-sakura (64x64) ──────────────────────────────────────


def build_tree_campus_sakura(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64: Luminous 3/4 pink blossom tree over banded dark cherry trunk."""
    mc = MaterialCanvas(64, 64, ramps)

    back_blossom = [("brick", 1), ("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4)]
    mid_blossom = [("pink", 1), ("pink", 2), ("pink", 3), ("pink", 4), ("pink", 5)]
    crown_blossom = [("pink", 1), ("pink", 2), ("pink", 4), ("pink", 5), ("kinari", 5)]
    hi_blossom = [("pink", 2), ("pink", 3), ("pink", 4), ("kinari", 5), ("cream", 6)]

    # 1. Rear shaded blossom clouds (occupies top/side cells cleanly)
    mc.R(17, 15, 30, 14, "pink", 1)
    sculpt_stepped_lobe(mc, 13, 21, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=1)
    sculpt_stepped_lobe(mc, 51, 22, 10, 7, back_blossom, crevice=("brick", 1), jog_seed=2)
    sculpt_stepped_lobe(mc, 32, 18, 13, 7, back_blossom, crevice=("brick", 1), jog_seed=0)

    # 2. Banded Dark Cherry Trunk & Sweeping Limbs (distinct darkwood/wood/cedar cherry bark!)
    mc.R(26, 52, 12, 5, "darkwood", 1)
    mc.R(28, 56, 8, 3, "ink", 0)
    thick_limb(mc, [(27, 49, 4), (20, 54, 4), (12, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(30, 51, 4), (25, 57, 4), (22, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(mc, [(34, 51, 4), (39, 57, 4), (42, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(mc, [(36, 49, 4), (43, 54, 4), (51, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    for y in range(30, 55):
        sway = -1 if y < 40 else 0
        flare = max(0, (y - 46) // 2)
        lx, rx = 27 + sway - flare, 36 + sway + flare
        span = rx - lx + 1
        band = (y % 4 == 0)
        for i in range(span):
            px = lx + i
            rel = i / max(1, span - 1)
            if rel < 0.22:
                mc.P(px, y, "cedar" if not band else "wood", 4 if not band else 2)
            elif rel < 0.52:
                mc.P(px, y, "wood", 3 if not band else 1)
            elif rel < 0.78:
                mc.P(px, y, "darkwood", 3 if not band else 1)
            else:
                mc.P(px, y, "darkwood", 1 if not band else 0)

    # Horizontal bright lenticel bark dashes characteristic of Somei-Yoshino cherry trees
    for ly, lx0 in ((36, 28), (41, 29), (45, 28), (49, 29)):
        mc.HL(lx0, ly, 3, "cedar", 5)

    thick_limb(mc, [(28, 34, 5), (20, 29, 4), (12, 24, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(mc, [(32, 32, 4), (31, 24, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(mc, [(35, 34, 5), (43, 29, 4), (51, 25, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)

    # 3. Luminous Pink-and-Cream Sakura Canopy (7 stepped 3D blossom lobes)
    sculpt_stepped_lobe(mc, 11, 27, 9, 7, mid_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 53, 27, 9, 7, mid_blossom, crevice=("brick", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 18, 15, 11, 7, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(mc, 46, 16, 11, 7, crown_blossom, crevice=("pink", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(mc, 32, 23, 10, 6, mid_blossom, crevice=("pink", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(mc, 31, 10, 13, 6, hi_blossom, crevice=("pink", 2), jog_seed=0, undercut_top=True)

    for tx, ty, tw, th, mat, tt in [
        (22, 4, 6, 2, "cream", 6),
        (29, 4, 5, 2, "kinari", 5),
        (11, 10, 5, 3, "cream", 6),
        (48, 11, 5, 2, "kinari", 5),
        (24, 13, 5, 3, "cream", 6),
    ]:
        paint_tuft_block(mc, tx, ty, tw, th, mat, tt)

    # 4. Grounded Sakura Petal Drifts & Spring Grass Tufts
    paint_tuft_block(mc, 18, 54, 4, 2, "moss", 4)
    paint_tuft_block(mc, 43, 54, 4, 2, "foliage", 3)
    paint_mounded_drift(mc, 9, 56, 9, crest_mat="cream", crest_t=6, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 27, 57, 10, crest_mat="kinari", crest_t=5, mid_mat="pink", mid_t=4, lip_mat="pink", lip_t=2)
    paint_mounded_drift(mc, 45, 56, 9, crest_mat="pink", crest_t=5, mid_mat="pink", mid_t=3, lip_mat="pink", lip_t=2)

    cleanup_confetti_and_selout(mc)
    mc.foot_shadow(10, 59, 44, h=2, mat="ink", t=0)
    return mc


# ── 7. mc-w04-tree-avenue-ginkgo (48x64) ──────────────────────────────────────


def build_tree_avenue_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64: Crisp 3/4 golden-yellow fan-leaf ginkgo tree."""
    c = MaterialCanvas(48, 64, ramps)

    back_gold = [("orange", 1), ("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4)]
    sun_gold = [("orange", 2), ("orange", 3), ("yellow", 3), ("yellow", 4), ("yellow", 5)]
    hi_gold = [("orange", 2), ("yellow", 3), ("yellow", 4), ("yellow", 5), ("cream", 6)]

    # 1. Rear golden foliage volume
    sculpt_stepped_lobe(c, 14, 25, 9, 6, back_gold, crevice=("orange", 1), jog_seed=1)
    sculpt_stepped_lobe(c, 34, 26, 9, 6, back_gold, crevice=("maple", 1), jog_seed=2)

    # 2. Straight Furrowed Campus Avenue Ginkgo Trunk & Spreading Roots (x=19..28, y=34..56)
    thick_limb(c, [(20, 49, 4), (14, 54, 4), (9, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 49, 4), (33, 54, 4), (38, 58, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    thick_limb(c, [(21, 37, 4), (14, 30, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 37, 4), (33, 31, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    for y in range(34, 56):
        flare = max(0, (y - 47) // 2)
        xl, xr = 20 - flare, 27 + flare
        span = xr - xl + 1
        for i in range(span):
            px = xl + i
            rel = i / max(1, span - 1)
            if y < 38:
                c.P(px, y, "wood", 2 if rel < 0.5 else 1)
            elif rel < 0.25:
                c.P(px, y, "cedar", 5 if y < 49 else 4)
            elif rel < 0.56:
                c.P(px, y, "wood", 4 if (y // 3 + i) % 2 == 0 else 3)
            elif rel < 0.82:
                c.P(px, y, "wood", 2)
            else:
                c.P(px, y, "darkwood", 1)

    c.R(22, 52, 4, 5, "darkwood", 0)
    thick_limb(c, [(21, 50, 4), (18, 57, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 50, 4), (29, 57, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 3. Upright Flame-Conical Golden Fan-Leaf Crown (occupying all 3x3 upper cells cleanly!)
    sculpt_stepped_lobe(c, 12, 29, 8, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 36, 30, 8, 6, back_gold, crevice=("maple", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 30, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)

    sculpt_stepped_lobe(c, 14, 19, 9, 6, hi_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 34, 20, 9, 6, sun_gold, crevice=("orange", 2), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 19, 10, 6, sun_gold, crevice=("orange", 2), jog_seed=0, undercut_top=True)

    sculpt_stepped_lobe(c, 17, 11, 8, 5, hi_gold, crevice=("yellow", 3), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 31, 12, 8, 5, sun_gold, crevice=("orange", 2), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 24, 6, 7, 4, hi_gold, crevice=("yellow", 3), jog_seed=0, undercut_top=True)

    # Crisp fan-leaf highlight notches along sunlit top-left
    paint_tuft_block(c, 20, 2, 5, 2, "yellow", 5)
    paint_tuft_block(c, 11, 9, 4, 3, "yellow", 5)
    paint_tuft_block(c, 7, 17, 4, 3, "yellow", 5)

    # 4. Fallen Golden Fan-Leaf Drifts at Root Collar
    paint_tuft_block(c, 14, 54, 4, 2, "moss", 3)
    paint_mounded_drift(c, 6, 56, 11, crest_mat="yellow", crest_t=5, mid_mat="yellow", mid_t=4, lip_mat="orange", lip_t=3)
    paint_mounded_drift(c, 19, 57, 10, crest_mat="yellow", crest_t=5, mid_mat="orange", mid_t=4, lip_mat="orange", lip_t=2)
    paint_mounded_drift(c, 31, 56, 11, crest_mat="orange", crest_t=4, mid_mat="orange", mid_t=3, lip_mat="maple", lip_t=2)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 59, 34, h=2, mat="ink", t=0)
    return c


# ── 8. mc-w04-tree-autumn-campus-maple (64x64) ────────────────────────────────


def build_tree_autumn_campus_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64: Vibrant 3/4 scarlet-and-orange autumn maple tree."""
    c = MaterialCanvas(64, 64, ramps)

    deep_crimson = [("maple", 0), ("maple", 1), ("maple", 2), ("red", 2), ("red", 3)]
    scarlet_mid = [("maple", 1), ("maple", 2), ("red", 3), ("red", 4), ("orange", 4)]
    flame_crown = [("maple", 2), ("red", 3), ("red", 4), ("orange", 4), ("yellow", 4)]

    # 1. Deep crimson under-canopy pockets
    sculpt_stepped_lobe(c, 14, 23, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=1)
    sculpt_stepped_lobe(c, 50, 24, 10, 6, deep_crimson, crevice=("maple", 0), jog_seed=2)

    # 2. Graceful Multi-Stem Japanese Campus Maple Trunk & Spreading Roots
    thick_limb(c, [(26, 50, 4), (18, 55, 4), (11, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 50, 4), (45, 55, 4), (52, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Sinuous forked maple trunk splitting at y=40 into sweeping tiered limbs
    for y in range(36, 56):
        sway = int(round(math.sin((y - 36) * 0.22) * 1.2))
        flare = max(0, (y - 47) // 2)
        xl, xr = 27 + sway - flare, 36 + sway + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if fx < 0.25:
                c.P(x, y, "cedar", 4)
            elif fx < 0.55:
                c.P(x, y, "wood", 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    c.R(29, 53, 6, 5, "darkwood", 0)
    thick_limb(c, [(28, 38, 5), (19, 31, 4), (10, 26, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(31, 36, 4), (28, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(35, 38, 5), (44, 31, 4), (53, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(29, 51, 4), (24, 57, 4), (21, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 51, 4), (40, 57, 4), (43, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 3. Layered Palmate Scarlet-and-Orange Autumn Maple Shelves (8 stepped lobes)
    sculpt_stepped_lobe(c, 10, 26, 8, 6, scarlet_mid, crevice=("maple", 1), jog_seed=2, undercut_top=True)
    sculpt_stepped_lobe(c, 54, 27, 8, 6, deep_crimson, crevice=("maple", 0), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 25, 26, 10, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 40, 26, 10, 6, scarlet_mid, crevice=("maple", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(c, 16, 16, 11, 6, flame_crown, crevice=("maple", 1), jog_seed=1, undercut_top=True)
    sculpt_stepped_lobe(c, 48, 17, 11, 6, scarlet_mid, crevice=("maple", 1), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 32, 17, 12, 6, flame_crown, crevice=("maple", 1), jog_seed=2, undercut_top=True)

    sculpt_stepped_lobe(c, 23, 9, 10, 5, flame_crown, crevice=("red", 2), jog_seed=0, undercut_top=True)
    sculpt_stepped_lobe(c, 39, 10, 10, 5, scarlet_mid, crevice=("maple", 1), jog_seed=1, undercut_top=True)

    # Sunlit tangerine-gold top-left leaf-star tufts
    for tx, ty, tw, th, mat, tt in [
        (18, 4, 5, 2, "orange", 5),
        (24, 4, 5, 2, "yellow", 4),
        (9, 12, 5, 3, "orange", 5),
        (13, 14, 4, 3, "red", 4),
        (28, 12, 5, 3, "orange", 4),
    ]:
        paint_tuft_block(c, tx, ty, tw, th, mat, tt)

    # 4. Fallen Scarlet-and-Amber Maple Leaf Drifts & Library Lawn Moss
    paint_tuft_block(c, 17, 54, 4, 2, "moss", 4)
    paint_tuft_block(c, 44, 54, 4, 2, "moss", 3)
    paint_mounded_drift(c, 8, 56, 10, crest_mat="orange", crest_t=4, mid_mat="red", mid_t=3, lip_mat="maple", lip_t=2)
    paint_mounded_drift(c, 26, 57, 11, crest_mat="red", crest_t=4, mid_mat="maple", mid_t=3, lip_mat="maple", lip_t=1)
    paint_mounded_drift(c, 45, 56, 10, crest_mat="red", crest_t=3, mid_mat="maple", mid_t=2, lip_mat="maple", lip_t=1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 46, h=2, mat="ink", t=0)
    return c


# ── Entrypoint & Hook Assertions ──────────────────────────────────────────────


BUILDERS = {
    "mc-w04-elder-pond-waterfall-zelkova": build_elder_pond_waterfall_zelkova,
    "mc-w04-elder-founder-sakura": build_elder_founder_sakura,
    "mc-w04-grove-ginkgo-promenade": build_grove_ginkgo_promenade,
    "mc-w04-arch-sakura-wisteria-walk": build_arch_sakura_wisteria_walk,
    "mc-w04-tree-quad-zelkova": build_tree_quad_zelkova,
    "mc-w04-tree-campus-sakura": build_tree_campus_sakura,
    "mc-w04-tree-avenue-ginkgo": build_tree_avenue_ginkgo,
    "mc-w04-tree-autumn-campus-maple": build_tree_autumn_campus_maple,
}


def _assert_b01_hooks(ramps: PaletteRamps) -> None:
    # Hook 1: cascading blue waterfall (>= 8px vertical water run) on mc-w04-elder-pond-waterfall-zelkova
    wf_path = OUT_DIR / "mc-w04-elder-pond-waterfall-zelkova.png"
    wf_arr = np.array(Image.open(wf_path).convert("RGBA"), dtype=np.uint8)
    blue_rgbs = {
        (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
        for hx in ramps.raw["blue"]
    } if hasattr(ramps, "raw") else {
        (0x10, 0x1A, 0x40), (0x1C, 0x30, 0x68), (0x2C, 0x4C, 0x90),
        (0x44, 0x70, 0xB0), (0x6C, 0x98, 0xCC), (0xA0, 0xC0, 0xE0),
    }
    max_run = 0
    for x in range(wf_arr.shape[1]):
        run = 0
        for y in range(wf_arr.shape[0]):
            r, g, b, a = (int(v) for v in wf_arr[y, x])
            if a == 255 and (r, g, b) in blue_rgbs:
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
    assert max_run >= 8, f"Waterfall hook failed: max vertical blue run = {max_run} (< 8)"

    # Hook 2: open 2-tile center walkway (x=24..55, y>=28) on mc-w04-arch-sakura-wisteria-walk
    arch_path = OUT_DIR / "mc-w04-arch-sakura-wisteria-walk.png"
    arch_arr = np.array(Image.open(arch_path).convert("RGBA"), dtype=np.uint8)
    walkway_alpha = int(arch_arr[28:, 24:56, 3].max())
    assert walkway_alpha == 0, f"Archway walkway hook failed: max alpha in x=24..55, y>=28 is {walkway_alpha}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")
    _assert_b01_hooks(ramps)
    print("Verified mc04_b01 special geometry/material hooks (waterfall >=8px blue run & open 2-tile archway).")


if __name__ == "__main__":
    main()
