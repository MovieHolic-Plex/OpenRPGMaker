#!/usr/bin/env python3
"""mc04_b02 generator: 8 palette-locked 3/4 campus avenue trees & flowering garden shrubs for MC04.

Items (fable-city.json):
  1. mc-w04-tree-metasequoia-tall    (48x80, 3x5): Tall conical feathery fresh-green metasequoia avenue tree
  2. mc-w04-tree-white-magnolia      (48x64, 3x4): Spring tree studded with chunky upright cream-white magnolia blooms
  3. mc-w04-tree-pond-weeping-willow (64x64, 4x4): Drooping emerald willow curtains beside campus pond stones
  4. mc-w04-tree-silver-birch-duo    (48x64, 3x4): Clean twin cream-white birch trunks with bright spring foliage
  5. mc-w04-bush-azalea-border       (32x32, 2x2): Neatly mounded campus shrub covered in pink azalea blossoms
  6. mc-w04-bush-forsythia-spring    (32x32, 2x2): Cheerful bright-yellow spring forsythia bush
  7. mc-w04-bush-hydrangea-blue      (32x32, 2x2): Rounded garden bush loaded with sky-blue hydrangea clusters
  8. mc-w04-bush-trimmed-boxwood     (32x32, 2x2): Crisp sculpted emerald-green park hedge shrub
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def paint_tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a chunky >=2px stepped leaf/blossom tuft block (never 1px isolated confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a rounded 2-5px chunky moss/stone/leaf pad."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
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
    """Sculpt a curved 3-6px 3D root or bough with 45-deg top-left lighting."""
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
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tufts & top-left light."""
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

    n_tabs = max(6, (rx + ry) // 2 + 1)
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
                if g and g[0] in ("foliage", "green", "moss", "midori", "yellow", "orange"):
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
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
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


def sculpt_foliage_lobe_32(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    hi: tuple[str, int],
    mid_hi: tuple[str, int],
    mid: tuple[str, int],
    sh: tuple[str, int],
    deep: tuple[str, int],
    crown_lit: bool = True,
    crevice_top: bool = False,
) -> None:
    """Sculpt a compact stepped Keyaki 3/4 shrub foliage lobe for 32x32 garden bushes."""
    if crevice_top:
        paint_tuft(c, cx - rx + 1, cy - ry - 1, max(3, rx * 2 - 2), 2, deep[0], deep[1])

    tiers = [
        (-ry, -rx + 2, rx * 2 - 4, 2),
        (-ry + 1, -rx + 1, rx * 2 - 2, 3),
        (-2, -rx, rx * 2, max(2, ry)),
        (1, -rx + 1, rx * 2 - 1, max(2, ry - 1)),
        (ry - 2, -rx + 2, max(3, rx * 2 - 4), 2),
    ]
    for dy, ox, tw, th in tiers:
        if tw >= 2 and th >= 2:
            paint_tuft(c, cx + ox, cy + dy, tw, th, sh[0], sh[1])

    paint_tuft(c, cx - rx - 1, cy - 1, 3, 3, mid[0], mid[1] if crown_lit else sh[1])
    paint_tuft(c, cx + rx - 1, cy, 3, 2, sh[0], sh[1])
    paint_tuft(c, cx - 2, cy - ry - 1, 4, 2, mid_hi[0], mid_hi[1] if crown_lit else mid[1])
    paint_tuft(c, cx - rx + 2, cy + ry - 1, 3, 2, deep[0], deep[1])
    paint_tuft(c, cx + 1, cy + ry - 1, 3, 2, deep[0], deep[1])

    paint_tuft(c, cx - rx + 3, cy + ry - 2, max(3, rx * 2 - 4), 2, deep[0], deep[1])
    paint_tuft(c, cx + rx - 3, cy - 1, 3, max(2, ry), deep[0], deep[1])
    paint_tuft(c, cx - rx + 1, cy - ry + 1, max(3, rx * 2 - 3), max(2, ry), mid[0], mid[1])
    paint_tuft(c, cx - rx, cy - 2, max(3, rx + 2), max(2, ry - 1), mid[0], mid[1])

    if crown_lit:
        paint_tuft(c, cx - rx + 1, cy - ry, max(3, rx + 2), max(2, ry - 1), mid_hi[0], mid_hi[1])
        paint_tuft(c, cx - rx + 3, cy - ry + 2, max(2, rx), 2, mid_hi[0], mid_hi[1])
        paint_tuft(c, cx - rx + 2, cy - ry, max(2, rx - 1), max(2, ry // 2 + 1), hi[0], hi[1])
        paint_tuft(c, cx - 1, cy - ry + 1, 3, 2, hi[0], hi[1])
    else:
        paint_tuft(c, cx - rx + 1, cy - ry + 1, max(3, rx + 1), max(2, ry - 2), mid_hi[0], mid_hi[1])


def paint_stone_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_top: bool = True,
    seed: int = 19,
) -> None:
    """Paint a 3/4 landscaped granite pond/garden boulder with lit top slab & front/right faces."""
    for dy in range(top_h):
        trim = 1 if dy in (0, top_h - 1) and w >= 6 else 0
        for dx in range(trim, w - trim):
            mat = "stone" if (h32(x + dx, y + dy, seed) % 3 != 0) else "flagstone"
            tone = 5 if (dx < w * 0.55 and dy < top_h - 1) else 4
            c.P(x + dx, y + dy, mat, min(c.ramp_len(mat) - 1, tone))
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 6)
    for dy in range(front_h):
        py = y + top_h + dy
        trim = 1 if dy == front_h - 1 and w >= 6 else 0
        for dx in range(trim, w - trim):
            frac = dx / max(1, w - 1)
            if frac < 0.36:
                c.P(x + dx, py, "stone", 3 if dy < front_h - 1 else 2)
            elif frac < 0.72:
                c.P(x + dx, py, "flagstone", 2 if dy < front_h - 1 else 1)
            else:
                c.P(x + dx, py, "stone", 1 if dy < front_h - 1 else 0)
    if moss_top and w >= 6:
        stamp_pad(c, x + 1, y, max(3, w // 2 - 1), max(2, top_h - 1), "moss", 4)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    skip_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outline."""
    skips = skip_mats or {"ink", "white", "coolwhite", "blue", "navy"}
    foliage_mats = {"foliage", "green", "moss", "midori", "yellow", "orange", "pink", "kinari", "cream"}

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
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    min_shd = 1 if mat in ("pink", "kinari", "cream", "yellow") else 0
                    c.P(x, y, mat, min(tone, min_shd if (dn_e and rt_e) else min_shd + 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.48) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(2, min(tone, 3)))


# ── 1. mc-w04-tree-metasequoia-tall (48x80) ───────────────────────────────────


def build_tree_metasequoia_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """48x80: Tall conical 3/4 feathery fresh-green metasequoia avenue tree."""
    c = MaterialCanvas(48, 80, ramps)

    # 1. Fluted Reddish-Brown Dawn Redwood Trunk & Buttressed Root Base (x=13..34, y=52..75)
    thick_limb(c, [(20, 65, 4), (15, 71, 4), (11, 75, 3)], "cedar", "brick", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 65, 4), (32, 71, 4), (36, 75, 3)], "wood", "brick", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    for y in range(44, 75):
        flare = max(0, (y - 61) // 2)
        xl, xr = 20 - flare, 27 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            flute = (x - xl) % 3
            if y < 56:
                c.P(x, y, "wood", 2 if fx < 0.45 else 1)
            elif fx < 0.24:
                c.P(x, y, "cedar", 5 if flute == 0 else 4)
            elif fx < 0.54:
                c.P(x, y, "brick" if flute == 1 else "wood", 3 if flute != 2 else 2)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    c.R(22, 69, 4, 6, "darkwood", 0)
    thick_limb(c, [(21, 66, 4), (18, 73, 4), (17, 75, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 66, 4), (29, 73, 4), (30, 75, 4)], "wood", "brick", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # Campus path moss & fallen russet-green needles around fluted base
    stamp_pad(c, 12, 72, 5, 3, "moss", 4)
    stamp_pad(c, 31, 72, 5, 3, "foliage", 3)

    # 2. Six Stacked Conical Feathery Fresh-Green Metasequoia Whorl Tiers (bottom-up painter's order!)
    # Tier 1 (lowest widest feathery skirt, y=49..60, x=3..44)
    sculpt_tuft_lobe(c, 12, 53, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=101)
    sculpt_tuft_lobe(c, 36, 54, 9, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=102)
    sculpt_tuft_lobe(c, 24, 55, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=103)

    # Tier 2 (y=40..51, x=5..42)
    sculpt_tuft_lobe(c, 14, 44, 9, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=104)
    sculpt_tuft_lobe(c, 34, 45, 9, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=105)
    sculpt_tuft_lobe(c, 24, 46, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=106)

    # Tier 3 (y=31..42, x=7..40)
    sculpt_tuft_lobe(c, 15, 35, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=107)
    sculpt_tuft_lobe(c, 33, 36, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=108)
    sculpt_tuft_lobe(c, 24, 37, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=109)

    # Tier 4 (y=22..33, x=10..37)
    sculpt_tuft_lobe(c, 17, 26, 7, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=110)
    sculpt_tuft_lobe(c, 31, 27, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 24, 28, 7, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=112)

    # Tier 5 (y=13..24, x=13..34)
    sculpt_tuft_lobe(c, 19, 18, 6, 4, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 29, 19, 6, 4, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=114)
    sculpt_tuft_lobe(c, 24, 19, 6, 4, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=115)

    # Tier 6 (Conical Spire Apex, y=3..15, x=17..30)
    sculpt_tuft_lobe(c, 24, 11, 6, 4, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=116)
    paint_tuft(c, 21, 5, 5, 4, "foliage", 5)
    paint_tuft(c, 21, 5, 3, 3, "foliage", 6)
    paint_tuft(c, 22, 3, 3, 3, "moss", 5)

    # Feathery wing-tip shoots jutting out 2-3px on each conical tier
    for wx, wy, mat, tt in [
        (3, 53, "foliage", 5), (5, 44, "foliage", 6), (8, 35, "foliage", 6), (11, 26, "moss", 5),
        (42, 54, "green", 3), (39, 45, "green", 3), (37, 36, "green", 4),
    ]:
        paint_tuft(c, wx, wy, 3, 2, mat, tt)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 75, 28, h=2, mat="ink", t=0)
    return c


# ── 2. mc-w04-tree-white-magnolia (48x64) ─────────────────────────────────────


def _paint_magnolia_chalice(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """Paint an upright 4x4 chalice/tulip-shaped cream-white magnolia blossom with warm blush calyx."""
    # Left & center upright sunlit ivory-white tepals
    c.R(x, y + 1, 2, 2, "white" if bright else "cream", 6)
    c.R(x + 1, y, 2, 3, "cream", 6 if bright else 5)
    # Right softly shaded cream/kinari tepal
    c.R(x + 2, y + 1, 2, 2, "kinari", 5 if bright else 4)
    # Warm pink-russet magnolia calyx cup at base
    c.HL(x + 1, y + 3, 2, "pink", 3 if bright else 2)


def build_tree_white_magnolia(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64: 3/4 spring tree studded with chunky upright cream-white magnolia blooms over green leaves."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear emerald foliage pockets
    sculpt_tuft_lobe(c, 13, 24, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=121)
    sculpt_tuft_lobe(c, 35, 25, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=122)

    # 2. Smooth Pale Silvery-Grey Magnolia Trunk & Candelabrum Branches (stone/concrete/wood)
    thick_limb(c, [(20, 49, 4), (14, 55, 4), (10, 58, 3)], "stone", "concrete", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 49, 4), (33, 55, 4), (37, 58, 3)], "concrete", "stone", "stone", lit_t=4, mid_t=2, shd_t=0)

    # Upright candelabrum boughs
    thick_limb(c, [(21, 38, 4), (14, 31, 4), (10, 25, 3)], "stone", "concrete", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 36, 4), (24, 26, 3)], "stone", "concrete", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 38, 4), (33, 31, 4), (37, 26, 3)], "concrete", "stone", "stone", lit_t=4, mid_t=2, shd_t=1)

    for y in range(36, 57):
        flare = max(0, (y - 48) // 2)
        xl, xr = 20 - flare, 27 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if fx < 0.28:
                c.P(x, y, "stone", 5)
            elif fx < 0.58:
                c.P(x, y, "concrete", 3)
            elif fx < 0.82:
                c.P(x, y, "stone", 2)
            else:
                c.P(x, y, "stone", 1)

    c.R(22, 53, 4, 5, "stone", 0)
    thick_limb(c, [(21, 51, 4), (18, 58, 3)], "stone", "concrete", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 51, 4), (29, 58, 3)], "concrete", "stone", "stone", lit_t=4, mid_t=2, shd_t=1)

    # 3. Fresh Spring Green Leaf Canopy (7 overlapping lobes)
    sculpt_tuft_lobe(c, 10, 26, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=123)
    sculpt_tuft_lobe(c, 38, 27, 8, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=124)
    sculpt_tuft_lobe(c, 24, 27, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=125)

    sculpt_tuft_lobe(c, 14, 17, 9, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=126)
    sculpt_tuft_lobe(c, 34, 18, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=127)
    sculpt_tuft_lobe(c, 24, 17, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=128)
    sculpt_tuft_lobe(c, 23, 9, 9, 5, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=129)

    cleanup_confetti_and_selout(c)

    # 4. Chunky Upright Cream-White Magnolia Chalice Blooms studded across branch tips!
    for bx, by, br in [
        (21, 4, True),
        (14, 8, True),
        (28, 8, True),
        (8, 14, True),
        (18, 13, True),
        (25, 14, True),
        (34, 14, False),
        (6, 22, True),
        (14, 21, True),
        (22, 22, True),
        (30, 21, False),
        (38, 23, False),
        (19, 28, False),
    ]:
        _paint_magnolia_chalice(c, bx, by, bright=br)

    # Fallen white-cream magnolia petals & spring moss on campus lawn
    stamp_pad(c, 13, 55, 5, 3, "moss", 4)
    stamp_pad(c, 31, 55, 5, 3, "foliage", 3)
    paint_tuft(c, 9, 57, 4, 2, "cream", 6)
    paint_tuft(c, 22, 57, 4, 2, "kinari", 5)
    paint_tuft(c, 35, 57, 4, 2, "cream", 5)

    c.foot_shadow(9, 59, 30, h=2, mat="ink", t=0)
    return c


# ── 3. mc-w04-tree-pond-weeping-willow (64x64) ────────────────────────────────


def draw_willow_curtain(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    width: int,
    length: int,
    tones: list[tuple[str, int]],
    *,
    sway_dir: int = 0,
) -> None:
    """Paint an organic stepped 2-4px drooping emerald willow frond curtain with gentle sway & leaf nodes."""
    for dy in range(length):
        shift = sway_dir if dy >= (length * 3) // 5 else 0
        w = width if dy < length - 4 else max(2, width - 1)
        bulge = 1 if (3 <= dy <= length - 5 and (dy % 5 in (0, 1))) else 0
        py = y_top + dy
        for dx in range(-bulge if sway_dir <= 0 else 0, w + (bulge if sway_dir > 0 else 0)):
            px = x + shift + dx
            is_left = dx <= (0 if bulge == 0 or sway_dir > 0 else -1)
            if dy < 3:
                mat, t = tones[3] if is_left else tones[2]
            elif dy < length - 4:
                mat, t = tones[3] if (is_left and bulge) else (tones[2] if is_left else (tones[1] if dx < w - 1 else tones[0]))
            else:
                mat, t = tones[1] if is_left else tones[0]
            c.P(px, py, mat, t)


def build_tree_pond_weeping_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64: Graceful 3/4 drooping emerald willow curtains beside campus pond stones."""
    c = MaterialCanvas(64, 64, ramps)

    back_tones = [("foliage", 0), ("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4)]
    emer_tones = [("foliage", 1), ("green", 2), ("foliage", 3), ("foliage", 4), ("foliage", 5)]
    sun_tones = [("foliage", 1), ("foliage", 3), ("foliage", 4), ("foliage", 5), ("moss", 5)]

    # 1. Deep rear willow canopy & rear drooping curtains
    c.R(16, 17, 30, 12, "foliage", 1)
    for cx, y0, w, ln, sw in [
        (6, 22, 3, 23, -1),
        (11, 20, 4, 27, -1),
        (17, 22, 3, 24, 0),
        (39, 23, 3, 21, 0),
        (45, 21, 4, 25, 1),
        (51, 21, 4, 25, 1),
        (56, 23, 3, 20, 1),
    ]:
        draw_willow_curtain(c, cx, y0, w, ln, back_tones, sway_dir=sw)

    # 2. Landscaped Campus Pond-Edge Granite Boulders & Damp Waterside Reeds/Ripple Cushion (right-front x=37..57, y=48..59)
    paint_stone_boulder(c, 39, 48, 12, 4, 6, moss_top=True, seed=131)
    paint_stone_boulder(c, 48, 51, 10, 3, 5, moss_top=True, seed=132)
    # Cool blue-teal pond water edge lapping against pond boulders
    stamp_pad(c, 42, 56, 13, 3, "blue", 3)
    c.HL(44, 57, 8, "blue", 5)
    c.HL(46, 56, 5, "teal", 4)

    # 3. Gracefully Leaning Gnarled Willow Trunk & Bank Roots (x=10..39, y=27..59)
    c.R(22, 52, 13, 5, "darkwood", 1)
    thick_limb(c, [(24, 49, 4), (17, 54, 4), (10, 58, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 51, 4), (22, 57, 4), (19, 59, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 51, 4), (36, 56, 4), (39, 58, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    for y in range(28, 54):
        lean = int(round((54 - y) * 0.12))  # leans gently right toward pond water
        flare = max(0, (y - 46) // 2)
        xl = 23 + lean - flare
        xr = 33 + lean + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            ridge = (x // 3 + y // 5) % 3
            if fx < 0.24:
                c.P(x, y, "cedar", 5 if y < 44 else 4)
            elif fx < 0.56:
                c.P(x, y, "wood", 4 if ridge == 0 else 3)
            elif fx < 0.82:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood", 1)

    c.R(29, 35, 2, 12, "wood", 1)
    stamp_pad(c, 23, 36, 4, 3, "moss", 4)
    stamp_pad(c, 13, 55, 5, 3, "moss", 4)
    stamp_pad(c, 34, 54, 5, 3, "teal", 3)

    # Arching willow boughs
    thick_limb(c, [(26, 31, 5), (18, 25, 4), (11, 21, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(33, 31, 5), (42, 25, 4), (50, 22, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 4. Multi-Lobed Emerald Willow Crown + Cascading Front Frond Curtains
    sculpt_tuft_lobe(c, 13, 21, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=133)
    sculpt_tuft_lobe(c, 50, 22, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=134)
    sculpt_tuft_lobe(c, 22, 15, 11, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=135)
    sculpt_tuft_lobe(c, 42, 16, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=136)
    sculpt_tuft_lobe(c, 31, 10, 12, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=137)

    # Front drooping emerald willow curtains framing the trunk & trailing over pond boulders
    for fx, fy, fw, fl, sw in [
        (4, 24, 3, 21, -1),
        (9, 25, 3, 25, -1),
        (14, 25, 3, 23, 0),
        (19, 24, 3, 17, 0),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, sun_tones, sway_dir=sw)

    for fx, fy, fw, fl, sw in [
        (36, 25, 3, 14, 0),
        (41, 26, 3, 20, 0),
        (47, 26, 3, 22, 1),
        (52, 25, 3, 22, 1),
        (57, 25, 3, 17, 1),
    ]:
        draw_willow_curtain(c, fx, fy, fw, fl, emer_tones, sway_dir=sw)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(9, 59, 49, h=2, mat="ink", t=0)
    return c


# ── 4. mc-w04-tree-silver-birch-duo (48x64) ───────────────────────────────────


def _draw_birch_stem(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    is_front: bool,
    notches: list[tuple[int, int, int]],
) -> None:
    """Paint a clean cream-white silver birch trunk with dark bark lenticel notches & basal fissure."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(1, abs(y1 - y0))
        for s in range(steps + 1):
            u = s / steps
            yc = int(round(y0 + (y1 - y0) * u))
            xc = int(round(x0 + (x1 - x0) * u))
            wc = max(3, int(round(w0 + (w1 - w0) * u)))
            lx = xc - wc // 2
            for dx in range(wc):
                rel = dx / max(1.0, wc - 1)
                if yc <= 29:
                    m, tn = ("cream", 4) if rel < 0.45 else ("cream", 2)
                elif is_front:
                    m, tn = (
                        ("white", 6)
                        if rel < 0.30
                        else (("cream", 5) if rel < 0.62 else (("coolwhite", 3) if rel < 0.84 else ("stone", 2)))
                    )
                else:
                    m, tn = ("cream", 5) if rel < 0.34 else (("cream", 3) if rel < 0.70 else ("stone", 1))
                c.P(lx + dx, yc, m, tn)
    bx, by, bw = pts[-1]
    c.R(bx - bw // 2, by - 2, bw, 3, "darkwood", 2 if is_front else 1)
    c.R(bx - bw // 2 + 1, by - 3, max(2, bw - 2), 2, "wood", 2)
    for nx, ny, nw in notches:
        c.HL(nx, ny, nw, "darkwood", 1)
        c.HL(nx, ny + 1, max(2, nw - 1), "stone", 2)


def build_tree_silver_birch_duo(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64: Clean 3/4 twin cream-white birch trunks with bright spring foliage."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear spring foliage pocket
    sculpt_tuft_lobe(c, 24, 23, 10, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=141)

    # 2. Sculpture-Park Granite Accent Stone & Twin Cream-White Silver Birch Trunks
    paint_stone_boulder(c, 31, 52, 9, 3, 4, moss_top=True, seed=142)

    # Companion right-leaning silver birch stem (rooted x=27, y=57 -> arching right to x=34, y=26)
    _draw_birch_stem(
        c,
        [(34, 26, 3), (31, 35, 4), (29, 46, 4), (27, 54, 5), (27, 57, 6)],
        is_front=False,
        notches=[(31, 34, 2), (29, 41, 3), (27, 48, 3)],
    )
    # Primary front-left silver birch stem (rooted x=19, y=59 -> arching gracefully left-up to x=15, y=22)
    _draw_birch_stem(
        c,
        [(15, 22, 4), (16, 32, 5), (17, 43, 5), (18, 53, 6), (19, 59, 7)],
        is_front=True,
        notches=[(15, 30, 2), (15, 37, 3), (16, 44, 3), (17, 50, 3), (17, 54, 3)],
    )

    stamp_pad(c, 10, 56, 6, 3, "moss", 4)
    stamp_pad(c, 22, 57, 6, 3, "foliage", 4)

    # 3. Airy Multi-Lobed Bright Spring Foliage Crown
    sculpt_tuft_lobe(c, 11, 25, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=143)
    sculpt_tuft_lobe(c, 37, 27, 8, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=144)
    sculpt_tuft_lobe(c, 15, 15, 9, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=145)
    sculpt_tuft_lobe(c, 33, 17, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=146)
    sculpt_tuft_lobe(c, 24, 16, 9, 6, main_mat="foliage", sec_mat="moss", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=147)
    sculpt_tuft_lobe(c, 21, 8, 9, 5, main_mat="moss", sec_mat="foliage", accent_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=148)

    paint_tuft(c, 16, 4, 5, 2, "foliage", 6)
    paint_tuft(c, 8, 12, 4, 3, "foliage", 6)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 30, h=2, mat="ink", t=0)
    return c


# ── 5. mc-w04-bush-azalea-border (32x32) ──────────────────────────────────────


def _paint_shrub_shadow(c: MaterialCanvas) -> None:
    """Paint a 2-tone stepped 3/4 contact shadow under 32x32 shrubs (avoids flat single-tone bar)."""
    c.HL(5, 28, 7, "ink", 1)
    c.HL(12, 28, 8, "ink", 0)
    c.HL(20, 28, 7, "ink", 1)
    c.HL(7, 29, 7, "ink", 1)
    c.HL(14, 29, 6, "ink", 0)
    c.HL(20, 29, 5, "ink", 1)


def _paint_shrub_wood_base(c: MaterialCanvas, x: int = 12, y: int = 23, w: int = 8) -> None:
    """Paint a sturdy woody shrub stem base & root flare."""
    c.R(x, y, w, 5, "wood", 2)
    c.R(x, y + 1, 2, 4, "cedar", 4)
    c.VL(x + w // 2, y + 1, 4, "darkwood", 1)
    c.R(x + w - 2, y + 1, 2, 4, "darkwood", 1)
    c.R(x - 2, y + 3, 3, 2, "wood", 3)
    c.R(x + w - 1, y + 3, 3, 2, "darkwood", 1)


def _paint_azalea_cluster(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """Paint a chunky 5x3 or 4x3 multi-petal pink azalea blossom cluster."""
    c.R(x, y, 4, 3, "pink", 4 if bright else 3)
    c.HL(x + 1, y, 3, "pink", 5 if bright else 4)
    if bright:
        c.R(x, y, 2, 2, "cream", 6)
        c.P(x + 2, y, "kinari", 5)
    else:
        c.R(x, y, 2, 2, "pink", 5)
    c.HL(x + 1, y + 2, 3, "pink", 2)
    c.P(x + 2, y + 1, "brick", 2)  # rich magenta-rose azalea throat


def build_bush_azalea_border(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 neatly mounded campus shrub covered in pink azalea blossoms."""
    c = MaterialCanvas(32, 32, ramps)
    _paint_shrub_wood_base(c, 12, 23, 8)

    # Mounded dark-emerald evergreen azalea foliage cushion (6 overlapping lobes)
    lobes = [
        (10, 12, 6, 5, True, False),
        (21, 13, 6, 5, True, False),
        (8, 20, 6, 5, True, True),
        (23, 20, 6, 5, False, True),
        (16, 21, 7, 5, False, True),
        (15, 11, 7, 5, True, False),
    ]
    for cx, cy, rx, ry, lit, cr in lobes:
        sculpt_foliage_lobe_32(
            c, cx, cy, rx, ry,
            hi=("foliage", 5), mid_hi=("foliage", 4), mid=("green", 3),
            sh=("foliage", 2), deep=("green", 0), crown_lit=lit, crevice_top=cr,
        )

    # Lavish blanket of chunky pink azalea flower clusters across 3/4 dome & skirt
    for ax, ay, br in [
        (11, 6, True),
        (17, 7, True),
        (6, 10, True),
        (13, 11, True),
        (21, 10, False),
        (4, 16, True),
        (10, 16, True),
        (17, 15, True),
        (23, 16, False),
        (7, 21, False),
        (14, 20, False),
        (21, 21, False),
    ]:
        _paint_azalea_cluster(c, ax, ay, bright=br)

    cleanup_confetti_and_selout(c)
    _paint_shrub_shadow(c)
    paint_tuft(c, 4, 27, 3, 2, "pink", 4)
    paint_tuft(c, 24, 27, 3, 2, "pink", 3)
    return c


# ── 6. mc-w04-bush-forsythia-spring (32x32) ───────────────────────────────────


def build_bush_forsythia_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 cheerful bright-yellow spring forsythia bush."""
    c = MaterialCanvas(32, 32, ramps)
    _paint_shrub_wood_base(c, 12, 23, 8)

    # Fountain-arching golden-yellow forsythia blossom lobes
    lobes = [
        (9, 11, 6, 5, ("cream", 6), ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 1), True, False),
        (22, 12, 6, 5, ("yellow", 5), ("yellow", 4), ("orange", 4), ("orange", 2), ("orange", 1), True, False),
        (7, 19, 6, 5, ("yellow", 5), ("yellow", 4), ("yellow", 3), ("orange", 2), ("orange", 1), True, True),
        (24, 20, 6, 5, ("yellow", 4), ("orange", 4), ("orange", 3), ("orange", 2), ("maple", 1), False, True),
        (16, 21, 7, 5, ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 2), ("orange", 1), False, True),
        (15, 10, 7, 5, ("cream", 6), ("yellow", 5), ("yellow", 4), ("orange", 3), ("orange", 1), True, False),
    ]
    for cx, cy, rx, ry, hi, mh, mid, sh, dp, lit, cr in lobes:
        sculpt_foliage_lobe_32(c, cx, cy, rx, ry, hi=hi, mid_hi=mh, mid=mid, sh=sh, deep=dp, crown_lit=lit, crevice_top=cr)

    # Arching spring spray tips & fresh emerald leaf sprouts interleaved between yellow bells
    for tx, ty, tw, th, mat, tt in [
        (3, 9, 4, 2, "yellow", 5),
        (11, 4, 5, 2, "yellow", 5),
        (25, 10, 4, 2, "yellow", 4),
        (2, 17, 3, 2, "yellow", 5),
        (27, 18, 3, 2, "orange", 3),
        (9, 14, 3, 2, "foliage", 5),
        (16, 13, 4, 2, "foliage", 4),
        (21, 15, 3, 2, "green", 3),
        (12, 21, 3, 2, "foliage", 4),
        (19, 22, 3, 2, "green", 2),
    ]:
        paint_tuft(c, tx, ty, tw, th, mat, tt)

    cleanup_confetti_and_selout(c)
    _paint_shrub_shadow(c)
    paint_tuft(c, 5, 27, 3, 2, "yellow", 4)
    paint_tuft(c, 23, 27, 3, 2, "orange", 3)
    return c


# ── 7. mc-w04-bush-hydrangea-blue (32x32) ─────────────────────────────────────


def _paint_hydrangea_globe(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, bright: bool = True) -> None:
    """Sculpt a plump 3D spherical sky-blue & periwinkle hydrangea flower head (5x4 or 6x5)."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            if abs(dx) == rx and abs(dy) == ry:
                continue
            px, py = cx + dx, cy + dy
            diag = dx * 0.6 + dy * 0.85
            if diag < -1.1:
                mat, t = ("coolwhite", 5) if bright else ("blue", 5)
            elif diag < -0.1:
                mat, t = "blue", 5 if bright else 4
            elif diag < 0.9:
                mat, t = "blue", 4 if (px + py) % 2 == 0 else 3
            else:
                mat, t = ("navy", 4) if dy < ry else ("navy", 2)
            c.P(px, py, mat, t)


def build_bush_hydrangea_blue(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 rounded garden bush loaded with sky-blue hydrangea clusters."""
    c = MaterialCanvas(32, 32, ramps)
    _paint_shrub_wood_base(c, 12, 23, 8)

    # Broad-leaved dark emerald & cool teal-green hydrangea foliage mound
    lobes = [
        (10, 13, 6, 5, True, False),
        (21, 13, 6, 5, True, False),
        (8, 20, 6, 5, True, True),
        (23, 20, 6, 5, False, True),
        (16, 21, 7, 5, False, True),
        (15, 11, 7, 5, True, False),
    ]
    for cx, cy, rx, ry, lit, cr in lobes:
        sculpt_foliage_lobe_32(
            c, cx, cy, rx, ry,
            hi=("green", 4), mid_hi=("foliage", 4), mid=("green", 2),
            sh=("teal", 1), deep=("green", 0), crown_lit=lit, crevice_top=cr,
        )

    cleanup_confetti_and_selout(c)

    # Plump 3D Sky-Blue Hydrangea Globes nestled into the lush green leaves
    for gx, gy, grx, gry, br in [
        (13, 8, 3, 2, True),
        (20, 9, 3, 2, True),
        (7, 13, 3, 2, True),
        (15, 14, 3, 2, True),
        (24, 15, 3, 2, False),
        (10, 20, 3, 2, True),
        (20, 20, 3, 2, False),
    ]:
        _paint_hydrangea_globe(c, gx, gy, grx, gry, bright=br)

    _paint_shrub_shadow(c)
    return c


# ── 8. mc-w04-bush-trimmed-boxwood (32x32) ────────────────────────────────────


def build_bush_trimmed_boxwood(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32: 3/4 crisp sculpted emerald-green park hedge shrub."""
    c = MaterialCanvas(32, 32, ramps)

    # Neat 3/4 sculpted granite garden-edging curb blocks & woody stem shadow at base
    paint_stone_boulder(c, 5, 24, 8, 2, 3, moss_top=False, seed=181)
    paint_stone_boulder(c, 19, 24, 8, 2, 3, moss_top=False, seed=182)
    c.R(12, 23, 8, 5, "darkwood", 1)
    c.R(13, 24, 3, 4, "wood", 3)

    # Crisp 3/4 Topiary Cushion-Dome Silhouette (x=4..27, y=6..24):
    # Distinct flat-domed sunlit 3/4 top plane (y=6..14) + sculpted vertical front/right hedge wall (y=15..24)
    for y in range(6, 25):
        if y <= 8:
            trim = 9 - y  # clipped top dome curve: trim=3,2,1
        elif y >= 23:
            trim = y - 21  # clipped lower tuck: trim=2,3
        else:
            trim = 0
        x0, x1 = 4 + trim, 27 - trim
        for x in range(x0, x1 + 1):
            bx, by = x // 3, y // 2
            tex = h32(bx, by, 199) % 3
            if y <= 13:
                # 3/4 sunlit top plane of trimmed boxwood
                if x < 17 and y <= 11:
                    mat, t = ("foliage", 6) if tex == 0 else (("moss", 5) if tex == 1 else ("foliage", 5))
                elif x < 22:
                    mat, t = ("foliage", 5) if tex != 2 else ("green", 4)
                else:
                    mat, t = ("foliage", 4) if tex == 0 else ("green", 3)
            elif y == 14:
                # Crisp 3/4 top-to-front clipped brow ridge!
                mat, t = (("moss", 5) if tex != 2 else ("foliage", 6)) if x < 16 else (("foliage", 5) if x < 22 else ("green", 3))
            else:
                # Sculpted vertical front & shaded right topiary wall
                rel_x = (x - x0) / max(1, x1 - x0)
                if y >= 23:
                    mat, t = ("green", 1) if rel_x < 0.5 else ("foliage", 0)
                elif rel_x < 0.36:
                    mat, t = ("foliage", 4) if tex == 0 else ("green", 3)
                elif rel_x < 0.72:
                    mat, t = ("foliage", 3) if tex != 1 else ("green", 2)
                else:
                    mat, t = ("green", 1) if tex == 0 else ("foliage", 1)
            c.P(x, y, mat, t)

    # Stepped 2-4px clipped Keyaki leaf-tuft clusters breaking up the topiary planes organically
    for tx, ty, tw, th, mat, tt in [
        (8, 7, 4, 2, "foliage", 6),
        (14, 8, 4, 2, "moss", 5),
        (10, 10, 3, 2, "moss", 5),
        (6, 11, 4, 2, "foliage", 6),
        (12, 12, 5, 2, "foliage", 5),
        (19, 10, 4, 2, "foliage", 5),
        (6, 16, 4, 3, "foliage", 4),
        (12, 17, 4, 3, "green", 3),
        (18, 16, 4, 3, "foliage", 2),
        (9, 20, 4, 2, "green", 2),
        (16, 20, 4, 2, "foliage", 1),
        (11, 23, 3, 2, "foliage", 1),
        (20, 22, 3, 2, "green", 0),
    ]:
        paint_tuft(c, tx, ty, tw, th, mat, tt)

    cleanup_confetti_and_selout(c)
    _paint_shrub_shadow(c)
    return c


# ── Entrypoint ────────────────────────────────────────────────────────────────


BUILDERS = {
    "mc-w04-tree-metasequoia-tall": build_tree_metasequoia_tall,
    "mc-w04-tree-white-magnolia": build_tree_white_magnolia,
    "mc-w04-tree-pond-weeping-willow": build_tree_pond_weeping_willow,
    "mc-w04-tree-silver-birch-duo": build_tree_silver_birch_duo,
    "mc-w04-bush-azalea-border": build_bush_azalea_border,
    "mc-w04-bush-forsythia-spring": build_bush_forsythia_spring,
    "mc-w04-bush-hydrangea-blue": build_bush_hydrangea_blue,
    "mc-w04-bush-trimmed-boxwood": build_bush_trimmed_boxwood,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
