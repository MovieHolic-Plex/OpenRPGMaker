#!/usr/bin/env python3
"""gm05_b02 generator: 8 palette-locked 3/4 pixel-art Gothic trees, shrubs & ferns (GM05).

Items (gothic-manor.json):
  1. gm-w05-tree-phantom-birch         (48x64, 3x4) — bone-pale birch trunk w/ eye scars & cool moonlight canopy
  2. gm-w05-tree-ancient-grave-yew     (48x64, 3x4) — dense dark evergreen yew dotted w/ crimson aril berries
  3. gm-w05-tree-raven-deadwood        (48x64, 3x4) — twisted deadwood snag w/ bare branches, raven & red rose vine
  4. gm-w05-tree-spider-silk-pine      (48x64, 3x4) — crooked dark pine draped in pale moonlit cobweb strands
  5. gm-w05-bush-crimson-briar-rose    (32x32, 2x2) — thorny dark-green shrub blooming w/ vivid crimson roses
  6. gm-w05-bush-nightshade-belladonna (32x32, 2x2) — shadowy foliage clump w/ pink-violet bell flowers & dark berries
  7. gm-w05-bush-clipped-boxwood       (32x32, 2x2) — overgrown manor topiary bush w/ mossy stone border
  8. gm-w05-fern-crypt-hartstongue     (32x32, 2x2) — cool dark-teal fern fronds thriving on damp slate
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, moss, or bark cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def stamp_rose(c: MaterialCanvas, cx: int, cy: int, *, big: bool = False, lit_bias: int = 0) -> None:
    """Sculpt a 3x3 or 4x3 crimson Gothic rose blossom with moonlight pink/red petal swirl."""
    if big:
        c.R(cx - 1, cy - 1, 4, 3, "maple", max(1, min(5, 2 + lit_bias)))
        c.R(cx - 1, cy - 1, 3, 2, "red", max(2, min(5, 3 + lit_bias)))
        c.HL(cx - 1, cy - 1, 2, "pink", max(3, min(5, 4 + lit_bias)))
        c.P(cx + 1, cy, "red", max(2, min(5, 4 + lit_bias)))
        c.P(cx + 2, cy + 1, "maple", 1)
    else:
        c.R(cx - 1, cy - 1, 3, 3, "maple", max(1, min(5, 2 + lit_bias)))
        c.R(cx - 1, cy - 1, 2, 2, "red", max(2, min(5, 4 + lit_bias)))
        c.P(cx - 1, cy - 1, "pink", max(3, min(5, 4 + lit_bias)))
        c.P(cx + 1, cy + 1, "maple", 1)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 4,
    mid_t: int = 2,
    shd_t: int = 1,
    horiz: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a curved 2-6px 3D root or gnarled bough with 45-deg top-left moonlight & bark grain."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.1), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                grain = (h32(px // 2, py // 3, seed + idx) % 3) - 1
                if frac <= 0.28:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if grain >= 0 else -1)))
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if grain > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t + (0 if grain >= 0 else -1)))


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    accent_mat: str | None = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated 2-5px tabs & 45-deg top-left light."""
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

    n_tabs = max(6, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 2), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    crease_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "glass"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in crease_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3) == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.50 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        if (h32(x // 2, y // 2, seed + 59) % 4) == 0:
            t = max(0, min(rmax, t + (1 if lit > 0 else -1)))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 3, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (1, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 2, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 3, 2, mid_t, sec_mat),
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


def cleanup_confetti_and_selout(c: MaterialCanvas, *, preserve_bright: set[str] | None = None) -> None:
    """Remove isolated 1px single-tone confetti, then apply Derek Yu v3.1 selective outline."""
    keep_bright = {"coolwhite", "white", "pink", "red", "blue", "glass"} | (preserve_bright or set())
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink" or cur[0] in keep_bright:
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
    foliage_mats = {"foliage", "green", "moss", "midori", "teal", "lawn"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in keep_bright:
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
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.66 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


# ── Item 1: gm-w05-tree-phantom-birch (48x64) ────────────────────────────────


def _paint_birch_column(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    eye_scars: list[tuple[int, int, int]],
) -> None:
    """Sculpt a bone-pale 3/4 birch trunk with dark peeling base and eerie darkwood eye-scar lenticels."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            py = int(round(cy))
            for o in range(-half, -half + w):
                px = int(round(cx)) + o
                frac = (o + half) / max(1, w - 1)
                # Craggy dark peeling bark collar near root base
                if py >= 53 and ((px + py) % 3 != 0 or frac > 0.55):
                    c.P(px, py, "darkwood" if frac > 0.45 else "wood", 1 if frac > 0.65 else 2)
                elif frac <= 0.28:
                    c.P(px, py, "coolwhite", 5 if (py // 3) % 2 == 0 else 4)
                elif frac <= 0.62:
                    c.P(px, py, "cream", 4 if (py // 4) % 2 == 0 else 3)
                elif frac <= 0.84:
                    c.P(px, py, "stone", 3)
                else:
                    c.P(px, py, "stone", 1)

    for sx, sy, sw in eye_scars:
        c.HL(sx, sy, sw, "darkwood", 1)
        if sw >= 3:
            c.P(sx + sw // 2, sy - 1, "kuro", 1)
            c.P(sx + sw // 2, sy, "darkwood", 0)
            c.HL(sx, sy + 1, sw - 1, "stone", 2)


def build_tree_phantom_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 bone-pale birch trunk with dark eye scars and cool blue-green moonlight canopy (48x64)."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded moonlight-teal canopy pockets
    sculpt_tuft_lobe(c, 13, 25, 8, 5, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=1001)
    sculpt_tuft_lobe(c, 35, 26, 8, 5, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=1002)

    # 2. Forked bone-pale phantom birch trunk & roots + eye-scar lenticels
    _paint_birch_column(
        c,
        [(16, 26, 3), (21, 34, 4)],
        eye_scars=[(18, 30, 2)],
    )
    _paint_birch_column(
        c,
        [(33, 27, 3), (27, 35, 4)],
        eye_scars=[(29, 31, 2)],
    )
    _paint_birch_column(
        c,
        [(24, 29, 5), (23, 41, 6), (24, 52, 7), (25, 58, 9)],
        eye_scars=[(21, 35, 3), (23, 40, 4), (21, 45, 3), (24, 49, 4)],
    )
    thick_limb(c, [(21, 53, 4), (14, 58, 3)], "stone", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1005)
    thick_limb(c, [(28, 53, 4), (35, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1006)
    stamp_pad(c, 13, 56, 6, 3, "moss", 4)
    stamp_pad(c, 29, 56, 6, 3, "teal", 3)

    # 3. Cool Blue-Green Moonlight Canopy Lobes (teal / foliage / glass / coolwhite silver-cyan crests)
    sculpt_tuft_lobe(c, 10, 22, 8, 5, main_mat="teal", sec_mat="foliage", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=1011)
    sculpt_tuft_lobe(c, 38, 23, 8, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=4, mid_t=2, shd_t=0, seed=1012)
    sculpt_tuft_lobe(c, 24, 24, 9, 5, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1013)

    sculpt_tuft_lobe(c, 15, 14, 9, 6, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=4, shd_t=1, seed=1014)
    sculpt_tuft_lobe(c, 33, 15, 9, 6, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1015)
    sculpt_tuft_lobe(c, 24, 15, 9, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=4, shd_t=1, seed=1016)

    sculpt_tuft_lobe(c, 19, 7, 8, 5, main_mat="moss", sec_mat="teal", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=1017)
    sculpt_tuft_lobe(c, 29, 8, 8, 5, main_mat="teal", sec_mat="moss", accent_mat="glass", top_t=5, mid_t=3, shd_t=1, seed=1018)

    # Hanging moonlight birch catkins under lower-left & lower-right boughs (balances 3x4 cell occupancy)
    stamp_pad(c, 10, 29, 4, 4, "teal", 4)
    c.R(11, 32, 2, 3, "moss", 4)
    stamp_pad(c, 35, 29, 4, 4, "foliage", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 59, 11, h=2, mat="ink", t=0)
    c.foot_shadow(24, 59, 13, h=2, mat="asphalt", t=0)
    return c


# ── Item 2: gm-w05-tree-ancient-grave-yew (48x64) ────────────────────────────


def build_tree_ancient_grave_yew(ramps: PaletteRamps) -> MaterialCanvas:
    """Dense 3/4 dark evergreen yew tree dotted with tiny crimson aril berries (48x64)."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear dense evergreen yew boughs
    sculpt_tuft_lobe(c, 12, 27, 8, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=1, shd_t=0, seed=1101)
    sculpt_tuft_lobe(c, 36, 28, 8, 6, main_mat="foliage", sec_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=1102)

    # 2. Multi-fluted braided reddish-cedar & darkwood yew trunk + mossy grave marker stone
    c.box3(31, 50, 9, 3, 6, "stone", tt=4, ft=2, seed=1104)
    stamp_pad(c, 32, 50, 6, 2, "moss", 4)

    thick_limb(c, [(20, 34, 4), (20, 46, 5), (17, 55, 5), (12, 58, 4)], "cedar", "floorwood", "wood", lit_t=4, mid_t=2, shd_t=1, seed=1105)
    thick_limb(c, [(24, 33, 5), (24, 47, 5), (23, 58, 5)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1106)
    thick_limb(c, [(28, 35, 4), (28, 47, 5), (31, 55, 4), (35, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0, seed=1107)
    c.R(22, 41, 2, 14, "darkwood", 0)  # deep yew bark flute hollow
    stamp_pad(c, 13, 55, 6, 3, "moss", 4)

    # 3. Brooding Compact Dark Evergreen Yew Crown
    sculpt_tuft_lobe(c, 10, 24, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1111)
    sculpt_tuft_lobe(c, 38, 25, 8, 6, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=1112)
    sculpt_tuft_lobe(c, 24, 26, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1113)

    sculpt_tuft_lobe(c, 14, 15, 9, 6, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1114)
    sculpt_tuft_lobe(c, 34, 16, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=1115)
    sculpt_tuft_lobe(c, 24, 16, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1116)

    sculpt_tuft_lobe(c, 19, 8, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=1117)
    sculpt_tuft_lobe(c, 29, 9, 8, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1118)

    # 4. Tiny Vivid Crimson Yew Aril Berries (2x2 + 1px pink highlight)
    berries = [(13, 12, 5), (21, 9, 5), (29, 13, 4), (9, 22, 4), (19, 21, 5), (28, 23, 4), (37, 21, 3), (23, 28, 4)]
    for bx, by, lt in berries:
        c.R(bx, by, 2, 2, "red", lt)
        c.P(bx, by, "pink", min(5, lt + 1))

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 30, h=2, mat="ink", t=0)
    return c


# ── Item 3: gm-w05-tree-raven-deadwood (48x64) ───────────────────────────────


def _paint_perched_raven(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky 3/4 dark Gothic raven perched facing left on a bare deadwood bough."""
    # Body & folded wing (kuro / steel / tile)
    c.R(x, y, 5, 3, "kuro", 2)
    c.R(x + 1, y + 1, 5, 3, "kuro", 1)
    c.HL(x + 1, y, 3, "tile", 4)  # moonlit blue-slate wing sheen
    # Head & hooked beak facing left
    c.R(x - 1, y - 2, 3, 3, "kuro", 2)
    c.HL(x - 1, y - 2, 2, "steel", 4)
    c.HL(x - 3, y - 1, 2, "steel", 3)  # beak
    c.P(x, y - 1, "coolwhite", 5)      # eerie moonlit raven eye
    # Slanted tail feathers
    c.R(x + 5, y + 3, 2, 2, "kuro", 1)
    c.R(x + 6, y + 4, 2, 2, "kuro", 0)


def build_tree_raven_deadwood(ramps: PaletteRamps) -> MaterialCanvas:
    """Stark 3/4 twisted deadwood snag with chunky bare branches and red rose vine creeping at base (48x64)."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Twisted bleached-ash & darkwood hollow deadwood trunk (x=18..30, y=22..57)
    thick_limb(c, [(24, 56, 8), (22, 44, 7), (25, 32, 6), (23, 22, 5)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1, seed=1201)
    # Deep split hollow cavity & weathered silver-stone chalice knot inside trunk
    c.R(22, 37, 4, 12, "darkwood", 0)
    c.VL(21, 38, 10, "straw", 4)
    # Tiny weathered silver chalice relic resting inside the hollow snag niche!
    c.HL(23, 44, 3, "coolwhite", 4)
    c.P(24, 45, "steel", 4)
    c.HL(23, 46, 3, "steel", 3)

    # 2. Chunky Bare Claw-Like Gothic Branches spanning all 3x4 cells (occupies top/mid left & right tiles!)
    # Left gnarled upper & mid claw branches (reaches x=3..22, y=5..36)
    thick_limb(c, [(23, 24, 4), (15, 16, 4), (9, 10, 3), (5, 7, 2)], "coolwhite", "straw", "wood", lit_t=4, mid_t=3, shd_t=1, seed=1202)
    thick_limb(c, [(15, 16, 3), (18, 8, 2), (21, 4, 2)], "straw", "cedar", "wood", lit_t=4, mid_t=2, shd_t=1, seed=1203)
    thick_limb(c, [(22, 33, 4), (13, 28, 3), (6, 25, 3), (3, 22, 2)], "straw", "cedar", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1204)
    thick_limb(c, [(12, 28, 3), (8, 35, 2), (5, 39, 2)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1205)

    # Right gnarled upper & mid claw branches (reaches x=25..44, y=6..38)
    thick_limb(c, [(25, 25, 4), (33, 18, 4), (40, 13, 3), (44, 9, 2)], "straw", "cedar", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1206)
    thick_limb(c, [(33, 18, 3), (30, 10, 2), (28, 5, 2)], "straw", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1207)
    thick_limb(c, [(25, 34, 4), (35, 30, 3), (42, 28, 3), (45, 25, 2)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1208)
    thick_limb(c, [(36, 30, 3), (40, 36, 2), (43, 40, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0, seed=1209)

    # 3. Clawed Deadwood Roots gripping mossy ground (reaches all 3 bottom cells x=6..41, y=48..58)
    thick_limb(c, [(21, 50, 5), (14, 55, 4), (8, 58, 3)], "straw", "cedar", "wood", lit_t=4, mid_t=3, shd_t=1, seed=1210)
    thick_limb(c, [(24, 52, 4), (24, 59, 5)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, seed=1211)
    thick_limb(c, [(27, 50, 5), (34, 55, 4), (40, 58, 3)], "cedar", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1212)

    # 4. Creeping Thorny Briar Vine & Vivid Red Roses coiling up the deadwood base
    thick_limb(c, [(11, 57, 2), (17, 52, 3), (25, 48, 3), (29, 41, 2)], "foliage", "green", "foliage", lit_t=4, mid_t=3, shd_t=1, seed=1215)
    stamp_pad(c, 12, 54, 6, 4, "foliage", 4)
    stamp_pad(c, 26, 53, 6, 4, "green", 3)
    stamp_pad(c, 33, 55, 5, 3, "moss", 3)
    stamp_rose(c, 15, 54, big=True, lit_bias=1)
    stamp_rose(c, 26, 49, big=False, lit_bias=1)
    stamp_rose(c, 31, 55, big=False, lit_bias=0)

    # 5. Perched Gothic Raven on upper-right deadwood bough
    _paint_perched_raven(c, 34, 14)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(7, 59, 35, h=2, mat="ink", t=0)
    return c


# ── Item 4: gm-w05-tree-spider-silk-pine (48x64) ─────────────────────────────


def _paint_cobweb_drape(c: MaterialCanvas, x0: int, y0: int, x1: int, y1: int, sag: int = 3) -> None:
    """Paint a moonlit 3/4 spider-silk hammock drape with crisp 2px silk nodes (no 1px noise)."""
    span = max(1, abs(x1 - x0))
    for k in range(span + 1):
        u = k / span
        px = int(round(x0 + (x1 - x0) * u))
        py = int(round(y0 + (y1 - y0) * u + math.sin(u * math.pi) * sag))
        mat = "coolwhite" if u < 0.55 else "tile"
        tone = 5 if (k % 4 in (0, 1) and u < 0.5) else 4
        c.P(px, py, mat, tone)
        if k % 3 == 1 and py + 1 < c.h:
            c.P(px, py + 1, "tile", 3)
    # Vertical silk anchor threads + 2x2 dewy web hub
    mx = (x0 + x1) // 2
    my = int(round((y0 + y1) * 0.5 + sag))
    c.R(mx, my - 1, 2, 2, "white", 5)
    c.VL(mx, my + 1, 2, "tile", 4)


def build_tree_spider_silk_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 crooked dark pine draped in pale moonlit cobweb strands (48x64)."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Crooked windswept dark scaly pine trunk & mossy slate stone at base
    c.box3(8, 51, 10, 3, 5, "kawara", tt=4, ft=2, seed=1301)
    stamp_pad(c, 9, 51, 6, 2, "moss", 4)

    thick_limb(
        c,
        [(25, 57, 7), (28, 46, 6), (22, 34, 5), (25, 21, 4), (23, 11, 3)],
        "cedar",
        "wood",
        "darkwood",
        lit_t=4,
        mid_t=2,
        shd_t=0,
        seed=1302,
    )
    thick_limb(c, [(22, 52, 4), (15, 57, 4)], lit_t=4, mid_t=2, shd_t=1, seed=1303)
    thick_limb(c, [(27, 52, 4), (35, 57, 4), (39, 58, 3)], lit_t=3, mid_t=2, shd_t=0, seed=1304)
    # Horizontal crooked pine boughs supporting tiered needle pads
    thick_limb(c, [(23, 36, 4), (11, 34, 3)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=1305)
    thick_limb(c, [(24, 31, 4), (37, 30, 3)], horiz=True, lit_t=3, mid_t=2, shd_t=0, seed=1306)
    thick_limb(c, [(24, 21, 3), (12, 19, 3)], horiz=True, lit_t=4, mid_t=2, shd_t=1, seed=1307)

    # 2. Tiered Horizontal Dark Pine Needle Pads (leaves distinct gaps for cobweb hammocks!)
    sculpt_tuft_lobe(c, 11, 32, 9, 4, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1311)
    sculpt_tuft_lobe(c, 37, 29, 9, 4, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=1312)
    sculpt_tuft_lobe(c, 13, 19, 9, 4, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1313)
    sculpt_tuft_lobe(c, 35, 17, 9, 4, main_mat="foliage", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=1314)
    sculpt_tuft_lobe(c, 23, 9, 11, 5, main_mat="foliage", sec_mat="moss", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=1315)

    cleanup_confetti_and_selout(c)

    # 3. Pale Moonlit Spider-Silk Hammocks & Strands spanning between pine boughs
    _paint_cobweb_drape(c, 9, 22, 22, 27, sag=3)
    _paint_cobweb_drape(c, 26, 20, 39, 25, sag=3)
    _paint_cobweb_drape(c, 10, 35, 25, 42, sag=4)
    _paint_cobweb_drape(c, 28, 32, 41, 38, sag=3)
    # Diagonal silk anchor lines bridging upper crown to lower pads
    c.line(15, 13, 9, 18, "coolwhite", 4)
    c.line(32, 12, 39, 16, "tile", 4)

    c.foot_shadow(8, 58, 33, h=2, mat="ink", t=0)
    return c


# ── Item 5: gm-w05-bush-crimson-briar-rose (32x32) ───────────────────────────


def build_bush_crimson_briar_rose(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 thorny dark-green shrub blooming with vivid crimson roses (32x32)."""
    c = MaterialCanvas(32, 32, ramps)

    # Thorny darkwood briar canes & basal foliage skirt
    thick_limb(c, [(9, 26, 3), (13, 21, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, seed=1401)
    thick_limb(c, [(22, 26, 3), (18, 21, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1402)

    # Multi-lobed 3/4 dark-emerald & moss briar shrub body
    sculpt_tuft_lobe(c, 10, 19, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1411)
    sculpt_tuft_lobe(c, 22, 20, 7, 5, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=1412)
    sculpt_tuft_lobe(c, 16, 21, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1413)
    sculpt_tuft_lobe(c, 12, 12, 7, 5, main_mat="foliage", sec_mat="moss", accent_mat="green", top_t=6, mid_t=4, shd_t=1, seed=1414)
    sculpt_tuft_lobe(c, 20, 13, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1415)

    # Sharp moonlit briar thorns poking from outer skirt
    for tx, ty, dx in ((4, 18, -1), (6, 23, -1), (26, 17, 1), (25, 23, 1)):
        c.P(tx, ty, "straw", 4)
        c.P(tx + dx, ty - 1, "coolwhite", 4)

    # 6 Vivid Crimson Gothic Roses arranged in 3/4 depth across crown & front face
    for rx, ry, big, lb in ((10, 11, True, 1), (18, 10, False, 1), (14, 16, True, 1), (22, 15, True, 0), (8, 19, False, 1), (19, 21, False, 0)):
        stamp_rose(c, rx, ry, big=big, lit_bias=lb)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 27, 7, h=2, mat="asphalt", t=0)
    c.foot_shadow(12, 27, 8, h=2, mat="ink", t=0)
    c.foot_shadow(20, 27, 7, h=2, mat="asphalt", t=0)
    return c


# ── Item 6: gm-w05-bush-nightshade-belladonna (32x32) ────────────────────────


def _paint_bell_flower(c: MaterialCanvas, x: int, y: int, *, lit: bool = True) -> None:
    """Paint a drooping 3x3 pink-violet belladonna bell blossom with dark calyx."""
    c.HL(x, y - 1, 2, "teal", 3)
    c.R(x - 1, y, 3, 2, "pink" if lit else "aka", 4 if lit else 3)
    c.P(x - 1, y, "pink", 5 if lit else 4)
    c.P(x + 1, y + 1, "brick", 2)
    c.P(x - 1, y + 2, "pink", 3)
    c.P(x + 1, y + 2, "aka", 2)


def _paint_dark_berry_clump(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a glossy 2x2 poisonous black-purple nightshade berry cluster with moonlight glint."""
    c.R(x, y, 2, 2, "navy", 1)
    c.P(x + 1, y + 1, "kuro", 0)
    c.P(x, y, "coolwhite", 4)


def build_bush_nightshade_belladonna(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 shadowy foliage clump with pink-violet bell flowers and dark berries (32x32)."""
    c = MaterialCanvas(32, 32, ramps)

    # Shadowy purple-barked woody stems at base
    thick_limb(c, [(12, 26, 3), (14, 20, 3)], "brick", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0, seed=1501)
    thick_limb(c, [(20, 26, 3), (18, 20, 3)], "wood", "darkwood", "darkwood", lit_t=2, mid_t=1, shd_t=0, seed=1502)

    # Dark shadowy teal-indigo foliage clump (pointed poisonous nightshade leaves)
    sculpt_tuft_lobe(c, 9, 19, 6, 5, main_mat="teal", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=1511)
    sculpt_tuft_lobe(c, 23, 20, 6, 5, main_mat="foliage", sec_mat="midori", accent_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=1512)
    sculpt_tuft_lobe(c, 16, 21, 8, 5, main_mat="foliage", sec_mat="teal", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=1513)
    sculpt_tuft_lobe(c, 12, 12, 7, 5, main_mat="teal", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1514)
    sculpt_tuft_lobe(c, 20, 13, 7, 5, main_mat="foliage", sec_mat="teal", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=1515)

    cleanup_confetti_and_selout(c)

    # Drooping pink-violet bell flowers & glossy dark poison berries
    for fx, fy, lt in ((9, 12, True), (16, 10, True), (22, 13, False), (12, 18, True), (20, 19, False)):
        _paint_bell_flower(c, fx, fy, lit=lt)
    for bx, by in ((14, 14), (8, 20), (17, 21), (23, 17)):
        _paint_dark_berry_clump(c, bx, by)

    c.foot_shadow(5, 27, 7, h=2, mat="asphalt", t=0)
    c.foot_shadow(12, 27, 8, h=2, mat="ink", t=0)
    c.foot_shadow(20, 27, 7, h=2, mat="asphalt", t=0)
    return c


# ── Item 7: gm-w05-bush-clipped-boxwood (32x32) ──────────────────────────────


def build_bush_clipped_boxwood(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 overgrown manor topiary bush with mossy stone border (32x32)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. 3/4 Carved Mossy Stone Planter Curbing Border at base (x=5..26, y=20..27)
    c.box3(5, 20, 22, 3, 5, "stone", tt=4, ft=2, seed=1601)
    c.P(5, 20, None)
    c.P(26, 20, None)
    # Masonry joint lines & damp moss patches on stone border
    c.VL(11, 23, 5, "flagstone", 1)
    c.VL(16, 23, 5, "kawara", 1)
    c.VL(21, 23, 5, "flagstone", 1)
    stamp_pad(c, 6, 20, 6, 3, "moss", 4)
    stamp_pad(c, 20, 21, 5, 3, "moss", 3)
    # Dark soil bed visible inside planter rim
    c.R(8, 20, 16, 2, "soil", 1)

    # 2. Clipped 3/4 Two-Tier Victorian Boxwood Topiary Dome + Overgrown Wild Sprouts!
    # Lower clipped drum/dome tier (x=7..24, y=12..21)
    sculpt_tuft_lobe(c, 16, 16, 9, 5, main_mat="midori", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1611)
    # Upper clipped finial tier (x=10..21, y=5..13)
    sculpt_tuft_lobe(c, 16, 9, 6, 4, main_mat="midori", sec_mat="moss", accent_mat="foliage", top_t=6, mid_t=4, shd_t=1, seed=1612)

    # Unkempt stray overgrown boxwood shoots breaking the formal clipped symmetry
    stamp_pad(c, 4, 14, 4, 3, "moss", 5)
    stamp_pad(c, 8, 6, 4, 2, "midori", 6)
    stamp_pad(c, 23, 11, 4, 3, "foliage", 3)
    stamp_pad(c, 24, 17, 4, 3, "midori", 2)
    stamp_pad(c, 12, 19, 5, 3, "foliage", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 7, h=2, mat="asphalt", t=0)
    c.foot_shadow(12, 28, 8, h=2, mat="ink", t=0)
    c.foot_shadow(20, 28, 7, h=2, mat="asphalt", t=0)
    return c


# ── Item 8: gm-w05-fern-crypt-hartstongue (32x32) ────────────────────────────


def _paint_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    lit_mat: str = "teal",
    shd_mat: str = "foliage",
    top_t: int = 5,
    shd_t: int = 1,
) -> None:
    """Paint a broad 3-4px arching hart's-tongue ribbon fern frond with sunlit midrib."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            px, py = int(round(cx)), int(round(cy))
            # Top/left ribbon edge catches moonlight, lower/right edge drops into crypt shadow
            c.P(px, py - 1, lit_mat, top_t if idx == 0 else max(2, top_t - 1))
            c.P(px, py, lit_mat if u < 0.65 else shd_mat, max(2, top_t - 1))
            if w >= 3:
                c.P(px + 1, py + 1, shd_mat, shd_t)


def build_fern_crypt_hartstongue(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 cool dark-teal fern fronds thriving on damp slate (32x32)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp Cracked 3/4 Crypt Slate Outcrop at base (x=4..27, y=18..27)
    c.box3(5, 19, 14, 4, 4, "kawara", tt=4, ft=2, seed=1701)
    c.box3(16, 20, 11, 4, 4, "flagstone", tt=3, ft=1, seed=1702)
    # Damp moonlight water-sheen & moss along slate cracks
    c.HL(7, 20, 5, "tile", 5)
    c.HL(18, 21, 4, "blue", 3)
    stamp_pad(c, 6, 18, 5, 3, "moss", 4)
    stamp_pad(c, 21, 19, 5, 3, "teal", 3)

    # 2. Shaded central fern rosette heart
    sculpt_tuft_lobe(c, 16, 16, 6, 4, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=1710)

    # 3. Radiating Broad Arching Hart's-Tongue Fern Fronds (8 distinct 3/4 ribbon fronds + curled fiddleheads)
    # Rear upward-fanning fronds
    _paint_fern_frond(c, [(15, 15, 3), (11, 9, 3), (7, 6, 2)], lit_mat="teal", shd_mat="foliage", top_t=5, shd_t=1)
    _paint_fern_frond(c, [(16, 15, 3), (16, 8, 3), (15, 4, 2)], lit_mat="moss", shd_mat="teal", top_t=5, shd_t=2)
    _paint_fern_frond(c, [(17, 15, 3), (21, 9, 3), (25, 7, 2)], lit_mat="teal", shd_mat="foliage", top_t=4, shd_t=1)

    # Mid lateral arching fronds
    _paint_fern_frond(c, [(14, 16, 3), (8, 13, 3), (3, 14, 2)], lit_mat="moss", shd_mat="teal", top_t=5, shd_t=1)
    _paint_fern_frond(c, [(18, 16, 3), (24, 13, 3), (28, 15, 2)], lit_mat="teal", shd_mat="foliage", top_t=4, shd_t=1)

    # Foreground drooping 3/4 fronds overlapping the damp slate ledge
    _paint_fern_frond(c, [(14, 17, 3), (9, 19, 3), (5, 22, 2)], lit_mat="teal", shd_mat="foliage", top_t=5, shd_t=1)
    _paint_fern_frond(c, [(16, 17, 3), (15, 21, 3), (13, 24, 2)], lit_mat="green", shd_mat="foliage", top_t=4, shd_t=1)
    _paint_fern_frond(c, [(18, 17, 3), (22, 20, 3), (26, 23, 2)], lit_mat="teal", shd_mat="foliage", top_t=4, shd_t=0)

    # Curled bright fiddlehead shoots rising from rosette center
    c.R(14, 12, 2, 3, "moss", 5)
    c.P(13, 11, "coolwhite", 4)
    c.R(17, 13, 2, 3, "teal", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 27, 7, h=2, mat="asphalt", t=0)
    c.foot_shadow(12, 27, 8, h=2, mat="ink", t=0)
    c.foot_shadow(20, 27, 7, h=2, mat="asphalt", t=0)
    return c


BUILDERS = {
    "gm-w05-tree-phantom-birch": build_tree_phantom_birch,
    "gm-w05-tree-ancient-grave-yew": build_tree_ancient_grave_yew,
    "gm-w05-tree-raven-deadwood": build_tree_raven_deadwood,
    "gm-w05-tree-spider-silk-pine": build_tree_spider_silk_pine,
    "gm-w05-bush-crimson-briar-rose": build_bush_crimson_briar_rose,
    "gm-w05-bush-nightshade-belladonna": build_bush_nightshade_belladonna,
    "gm-w05-bush-clipped-boxwood": build_bush_clipped_boxwood,
    "gm-w05-fern-crypt-hartstongue": build_fern_crypt_hartstongue,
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
