#!/usr/bin/env python3
"""si05_b01 generator: 8 palette-locked 3/4 sky-island celestial trees, grove, and archway.

Items (sky-island.json):
  1. si-w05-elder-cloud-waterfall-tree (80x80, 5x5) — cascading blue/teal waterfall (>= 8px vertical run)
  2. si-w05-elder-aether-prism-banyan  (80x80, 5x5) — glowing teal/blue crystal core inside white marble roots
  3. si-w05-grove-celestial-ginkgo     (80x64, 5x4) — overlapping 4-tree golden-amber & emerald grove over white stone
  4. si-w05-arch-marble-gold-bough     (80x64, 5x4) — fluted white marble archway w/ open 2-tile walkway (x=24..55, y>=28)
  5. si-w05-tree-golden-sky-oak        (64x64, 4x4) — tiered golden-yellow & amber Keyaki canopy over cream-white bark
  6. si-w05-tree-cloud-sakura          (64x64, 4x4) — airy soft-pink & coolwhite blossom crown over pale-wood trunk
  7. si-w05-tree-azure-aether-pine     (64x64, 4x4) — turquoise-and-emerald cloud-pad pine anchored to mossy sky boulder
  8. si-w05-tree-silver-wing-birch     (48x64, 3x4) — slender gleaming white birch w/ spring-green & gold leaf clusters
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

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "si-w05-elder-cloud-waterfall-tree",
    "si-w05-elder-aether-prism-banyan",
    "si-w05-grove-celestial-ginkgo",
    "si-w05-arch-marble-gold-bough",
    "si-w05-tree-golden-sky-oak",
    "si-w05-tree-cloud-sakura",
    "si-w05-tree-azure-aether-pine",
    "si-w05-tree-silver-wing-birch",
)

ALL_CROWN_MATS = {
    "foliage",
    "green",
    "moss",
    "midori",
    "teal",
    "yellow",
    "orange",
    "cha",
    "pink",
    "coolwhite",
    "red",
    "aka",
    "maple",
}


# ── Shared Sculpting Primitives (OPRN v5 + Derek Yu v3.1) ────────────────────


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf, blossom, moss, or stone cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    rmax = c.ramp_len(mat) - 1
    tone = max(0, min(rmax, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tone)


def draw_leaf_fan(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    mat: str,
    top_t: int,
    bot_t: int | None = None,
) -> None:
    """Paint a crisp 3-5px stepped leaf/blossom fan with sunlit top crest and shaded belly."""
    rmax = c.ramp_len(mat) - 1
    tt = max(0, min(rmax, top_t))
    bt = max(0, min(rmax, (top_t - 1) if bot_t is None else bot_t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        trim = 1 if (dy in (0, h - 1) and w >= 4) else 0
        tone = tt if dy < max(1, (h + 1) // 2) else bt
        for dx in range(trim, max(trim + 2, w - trim)):
            c.P(x0 + dx, y0 + dy, mat, tone)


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
    l_max = c.ramp_len(mat_lit) - 1
    m_max = c.ramp_len(mat_mid) - 1
    s_max = c.ramp_len(mat_shd) - 1
    lt = max(0, min(l_max, lit_t))
    mt = max(0, min(m_max, mid_t))
    st = max(0, min(s_max, shd_t))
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
                if frac <= 0.32:
                    c.P(px, py, mat_lit, lt)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mt)
                else:
                    c.P(px, py, mat_shd, st)


def paint_white_trunk(
    c: MaterialCanvas,
    x_center: float,
    y_top: int,
    y_bot: int,
    hw_top: float,
    hw_bot: float,
    *,
    sway_amp: float = 0.9,
    seed: int = 7,
    birch_eyes: bool = False,
) -> None:
    """Sculpt a smooth cream-white / celestial marble-bark trunk with 45-deg top-left cylindrical shading."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span
        flare = ty * ty * 1.15
        hw = hw_top + (hw_bot - hw_top) * min(1.0, flare * 0.72 + ty * 0.34)
        sway = math.sin(ty * 3.1 + seed) * sway_amp
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(3, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if fx < 0.24:
                c.P(x, y, "white" if plate != 2 else "cream", 6 if fx < 0.12 else 5)
            elif fx < 0.52:
                c.P(x, y, "cream" if plate == 0 else "kinari", 5 if fx < 0.36 else 4)
            elif fx < 0.78:
                c.P(x, y, "kinari" if plate == 1 else "stone", 3)
            else:
                c.P(x, y, "stone", 1 if fx > 0.88 else 2)
        if birch_eyes and (y - y_top) % 6 in (2, 3) and w >= 5:
            ey_y = y
            if (y - y_top) % 6 == 2:
                ex = xl + 1 + ((y // 6 + seed) % max(2, w - 3))
                c.HL(ex, ey_y, min(3, xr - ex), "stone", 1)
                if ex + 1 <= xr:
                    c.P(ex + 1, ey_y, "kuro", 2)


def paint_pale_wood_trunk(
    c: MaterialCanvas,
    x_center: float,
    y_top: int,
    y_bot: int,
    hw_top: float,
    hw_bot: float,
    *,
    sway_amp: float = 1.4,
    seed: int = 13,
) -> None:
    """Sculpt a warm pale-cedar / cherry sky-wood trunk."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span
        hw = hw_top + (hw_bot - hw_top) * (ty * ty * 0.75 + ty * 0.25)
        sway = math.sin(ty * 3.4 + seed) * sway_amp
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(3, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if fx < 0.26:
                c.P(x, y, "cedar", 6 if fx < 0.12 else 5)
            elif fx < 0.56:
                c.P(x, y, "cedar" if plate != 2 else "floorwood", 4)
            elif fx < 0.80:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            else:
                c.P(x, y, "wood", 1 if fx > 0.90 else 2)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "orange",
    sec_mat: str = "cha",
    crest_mat: str | None = "yellow",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
    crease_mats: set[str] | None = None,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom lobe with serrated 2-5px tufts & top-left light."""
    cmats = crease_mats or ALL_CROWN_MATS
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

    # Serrated 3-5px outer leaf-tuft tabs so silhouette reads as stepped pixel-art leaves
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

    # Deep inter-lobe cast crease onto previously painted crown lobes below/right
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cmats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main = c.ramp_len(main_mat)
    n_sec = c.ramp_len(sec_mat)
    c_mat = crest_mat or main_mat
    n_crest = c.ramp_len(c_mat)

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.15
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        if lit >= 0.42 and crest_mat is not None and (h32(bx, by, seed + 47) % 3 != 0):
            c.P(x, y, c_mat, min(n_crest - 1, top_t))
            continue
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    # Crisp 2-5px overlapping leaf-fan clusters inside EVERY lobe (breaks up flat rects + reads 3D)
    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, c_mat),
        (-2, -ry + 2, 4, 2, top_t, c_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 3, max(mid_t, top_t - 1), main_mat),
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


def draw_curved_vine(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "yellow",
    mat_r: str = "cha",
    lit_t: int = 4,
    shd_t: int = 1,
    tuft_at: tuple[int, int] | None = None,
) -> None:
    """Paint an organically swaying 2-3px hanging aerial root, blossom strand, or golden vine."""
    l_max = c.ramp_len(mat_l) - 1
    r_max = c.ramp_len(mat_r) - 1
    lt = min(l_max, lit_t)
    st = min(r_max, shd_t)
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lt if idx == 0 else max(1, lt - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(1, lt - 1))
            c.P(x + w - 1, y, mat_r, st)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lt)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, st)


def cleanup_confetti_and_selout(
    c: MaterialCanvas,
    *,
    crown_mats: set[str] | None = None,
    protect_mats: set[str] | None = None,
) -> None:
    """Remove isolated 1px confetti and apply Derek Yu v3.1 material-tinted selective outlining."""
    cmats = crown_mats or ALL_CROWN_MATS
    pmats = protect_mats or {"ink", "glass"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in pmats:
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
            if cell is None or cell[0] in pmats:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            rmax = c.ramp_len(mat) - 1
            if mat in cmats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(rmax - 1, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 3))


# ── Sprite Builders (si05_b01) ───────────────────────────────────────────────


def build_elder_cloud_waterfall_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-elder-cloud-waterfall-tree (80x80): Golden giant tree over marble ledge w/ sky-blue waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded golden-bronze bough pockets behind wide limbs
    sculpt_tuft_lobe(c, 20, 33, 12, 7, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 58, 34, 12, 7, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=2, shd_t=0, seed=102)

    # 2. Floating Carved White Marble Sanctuary Ledge (x=8..72, y=46..76)
    # 3/4 Top marble terrace plane (y=46..58, 13px deep top surface!)
    for y in range(46, 59):
        inset = max(0, (50 - y) * 2) + max(0, (y - 56))
        xl, xr = 9 + inset, 70 - inset
        for x in range(xl, xr + 1):
            t_base = 5 if (x < 38 and y < 53) else (4 if x < 54 else 3)
            mat_m = "white" if ((x // 5 + y // 3) % 3 != 0) else "coolwhite"
            c.P(x, y, mat_m, min(c.ramp_len(mat_m) - 1, t_base))
    # Marble slab joint seams on 3/4 top terrace
    c.HL(14, 51, 24, "kinari", 3)
    c.HL(12, 55, 28, "stone", 4)
    c.VL(24, 48, 9, "kinari", 3)
    c.VL(61, 48, 9, "stone", 3)
    # Sunlit front-top 1px marble cornice bevel & overhang shadow
    c.HL(10, 58, 32, "white", 6)
    c.HL(57, 58, 13, "coolwhite", 5)
    c.HL(10, 59, 60, "stone", 2)

    # Carved Fluted Front Marble Cliff Face & Tapered Sky-Island Rock Belly (y=60..75)
    for y in range(60, 76):
        taper = max(0, (y - 68) * 2)
        xl, xr = 10 + taper, 69 - taper
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, xr - xl)
            flute = (x - 10) % 6
            if y >= 71:
                # Tapered floating stone underside ribs
                c.P(x, y, "stone" if fx < 0.6 else "flagstone", 2 if (fx < 0.4 and flute < 3) else (1 if y < 74 else 0))
            elif fx < 0.35:
                c.P(x, y, "white" if flute in (1, 2) else "kinari", 5 if flute == 1 else 3)
            elif fx < 0.72:
                c.P(x, y, "coolwhite" if flute in (1, 2) else "stone", 3 if flute in (1, 2) else 2)
            else:
                c.P(x, y, "stone" if flute < 3 else "flagstone", 2 if flute == 1 else 1)

    # Upper Azure Spring Basin inlaid in right-center marble terrace (x=39..59, y=49..58)
    for y in range(49, 58):
        inset = 2 if y in (49, 57) else 0
        for x in range(39 + inset, 60 - inset):
            if y == 49:
                c.P(x, y, "stone", 2)  # recessed inner pool north rim
            else:
                band = (x // 3 + y // 2) % 3
                c.P(x, y, "teal" if band == 0 else "blue", 4 if (x < 50 and band != 2) else 3)
    stamp_pad(c, 42, 51, 5, 2, "teal", 5)
    stamp_pad(c, 50, 53, 4, 2, "coolwhite", 5)

    # Emerald & golden moss pads hugging marble ledge corners
    stamp_pad(c, 10, 48, 7, 4, "foliage", 4)
    stamp_pad(c, 11, 48, 4, 2, "foliage", 5)
    stamp_pad(c, 61, 49, 8, 4, "moss", 4)
    stamp_pad(c, 62, 49, 4, 2, "teal", 4)
    stamp_pad(c, 12, 67, 6, 4, "foliage", 3)
    stamp_pad(c, 60, 66, 6, 4, "moss", 2)

    # 3. Majestic White-Barked Celestial Giant Trunk & Buttress Roots (x=16..42, y=28..64)
    thick_limb(c, [(25, 39, 6), (16, 33, 5), (9, 29, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(35, 39, 6), (47, 34, 5), (59, 31, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    paint_white_trunk(c, 29.0, 29, 56, 5.2, 7.8, sway_amp=0.8, seed=19)
    # Sculptural bark flutes & dark root hollow
    c.R(29, 38, 2, 16, "kinari", 2)
    c.R(34, 37, 2, 18, "stone", 1)
    c.R(25, 51, 6, 6, "stone", 0)

    # Sweeping white marble-bark buttress roots clamping OVER the terrace bevel & framing the spring!
    thick_limb(c, [(24, 48, 5), (19, 54, 5), (17, 62, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(29, 50, 5), (28, 57, 5), (27, 65, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 49, 5), (38, 55, 4), (40, 62, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    stamp_pad(c, 22, 54, 5, 3, "yellow", 4)
    stamp_pad(c, 33, 54, 4, 3, "foliage", 4)

    # Swaying golden aerial root / blossom tendrils under wide celestial boughs
    draw_curved_vine(c, [(9, 31), (10, 39), (9, 46)], width=2, mat_l="yellow", mat_r="orange", lit_t=5, shd_t=2, tuft_at=(9, 38))
    draw_curved_vine(c, [(67, 32), (66, 40), (67, 46)], width=2, mat_l="orange", mat_r="cha", lit_t=4, shd_t=1, tuft_at=(66, 39))

    # 4. Cascading Sky-Blue & Teal Waterfall (x=42..56, y=56..76 -> 21px continuous vertical run >= 8px!)
    # Carved spillway notch at y=56..59
    c.R(42, 57, 15, 3, "stone", 1)
    for y in range(56, 76):
        for x in range(43, 56):
            dx = x - 43
            streak = (dx // 2 + y // 4) % 4
            if dx in (0, 12):
                c.P(x, y, "blue", 2 if dx == 12 else 3)
            elif dx in (2, 3, 7, 8):
                c.P(x, y, "teal", 5 if (y < 63 or streak == 0) else 4)
            elif dx in (4, 5):
                c.P(x, y, "coolwhite" if (y in (57, 58, 64, 65, 71, 72)) else "blue", 5)
            else:
                c.P(x, y, "blue", 4 if streak != 3 else 3)

    # Waterfall spillway foam lip & billowing cloud-mist splash pillows at base (y=72..77)
    stamp_pad(c, 44, 56, 5, 2, "white", 6)
    stamp_pad(c, 49, 57, 5, 2, "teal", 5)
    stamp_pad(c, 39, 73, 8, 4, "coolwhite", 5)
    stamp_pad(c, 41, 73, 5, 2, "white", 6)
    stamp_pad(c, 46, 74, 9, 4, "teal", 5)
    stamp_pad(c, 48, 73, 6, 3, "white", 6)
    stamp_pad(c, 53, 73, 7, 4, "blue", 5)
    c.HL(41, 77, 17, "blue", 3)

    # 5. Multi-Tiered Golden-Yellow & Amber Celestial Keyaki Canopy (11 overlapping 3D tuft lobes)
    sculpt_tuft_lobe(c, 12, 27, 10, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 67, 28, 10, 7, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 30, 30, 12, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 49, 30, 12, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=4, mid_t=3, shd_t=1, seed=114)

    sculpt_tuft_lobe(c, 18, 19, 12, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 60, 20, 12, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=116)
    sculpt_tuft_lobe(c, 39, 20, 13, 7, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=117)

    sculpt_tuft_lobe(c, 25, 11, 11, 6, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=118)
    sculpt_tuft_lobe(c, 52, 12, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=119)
    sculpt_tuft_lobe(c, 37, 8, 11, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=120)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "blue", "teal"})

    # Reinforce crisp waterfall foam highlights & grounded shadow
    c.R(45, 57, 3, 2, "white", 6)
    c.R(47, 63, 2, 4, "teal", 5)
    c.R(45, 69, 2, 4, "coolwhite", 5)
    c.foot_shadow(18, 76, 21, h=2, mat="ink", t=0)
    c.foot_shadow(58, 76, 8, h=2, mat="ink", t=0)
    return c


def build_elder_aether_prism_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-elder-aether-prism-banyan (80x80): Grand sky banyan cradling glowing cyan-teal crystal core."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded banyan bough pockets & wide lateral prop-root limbs
    sculpt_tuft_lobe(c, 18, 30, 11, 6, main_mat="foliage", sec_mat="teal", crest_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 62, 31, 11, 6, main_mat="foliage", sec_mat="teal", crest_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=202)
    thick_limb(c, [(28, 34, 6), (17, 31, 5), (9, 31, 4)], "white", "cream", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(52, 34, 6), (63, 32, 5), (71, 32, 4)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # Outer hanging aerial prop roots grounding onto flanking white marble root pads
    thick_limb(c, [(11, 30, 3), (12, 45, 3), (10, 59, 4), (9, 70, 5)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(13, 55, 3), (15, 69, 3)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 6, 69, 9, 4, "white", 4)
    stamp_pad(c, 7, 68, 6, 2, "foliage", 4)

    thick_limb(c, [(69, 32, 3), (68, 46, 3), (70, 59, 4), (71, 69, 5)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(67, 55, 3), (65, 68, 3)], "kinari", "stone", "flagstone", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 65, 68, 9, 4, "stone", 4)
    stamp_pad(c, 67, 67, 6, 2, "moss", 3)

    # 2. Stepped 3/4 White Marble Sanctuary Plinth (x=17..63, y=56..75 -> 10px 3/4 top deck!)
    for y in range(56, 66):
        inset = max(0, 59 - y) * 2
        for x in range(18 + inset, 62 - inset + 1):
            mat_p = "white" if ((x // 4 + y // 2) % 3 != 0) else "coolwhite"
            c.P(x, y, mat_p, 5 if x < 42 else 4)
    c.HL(18, 65, 44, "white", 6)
    c.HL(18, 66, 44, "stone", 2)
    for y in range(67, 76):
        for x in range(17, 64):
            flute = (x - 17) % 5
            if x < 34:
                c.P(x, y, "white" if flute in (1, 2) else "kinari", 5 if flute == 1 else 3)
            elif x < 50:
                c.P(x, y, "coolwhite" if flute in (1, 2) else "stone", 4 if flute == 1 else 2)
            else:
                c.P(x, y, "stone", 2 if flute == 1 else 1)
    # Inlaid cyan-gold sanctum frieze along marble plinth
    c.HL(26, 70, 28, "orange", 4)
    c.R(37, 69, 6, 3, "teal", 4)
    stamp_pad(c, 18, 57, 7, 4, "foliage", 4)
    stamp_pad(c, 55, 58, 7, 4, "moss", 3)

    # 3. Recessed Dark Root-Shrine Hollow + Rear Marble Root Ribs (x=26..54, y=36..63)
    for y in range(37, 63):
        hw = 10 + int(round(math.sin((y - 37) / 25.0 * math.pi) * 4))
        for x in range(40 - hw, 40 + hw + 1):
            c.P(x, y, "navy" if ((x + y) % 3 == 0) else "stone", 0 if y < 52 else 1)

    # 4. Glowing Cyan-Teal Aether Crystal Prism Core (x=30..50, y=40..62)
    # Left angled secondary prism shard (x=30..35, y=49..61)
    for y in range(49, 62):
        w_s = min(3, max(1, (y - 48) // 2 + 1))
        cx_s = 33 - (61 - y) // 5
        for dx in range(-w_s, w_s + 1):
            c.P(cx_s + dx, y, "teal" if dx <= 0 else "blue", 5 if dx < 0 else (4 if dx == 0 else 3))

    # Right angled secondary prism shard (x=45..50, y=48..61)
    for y in range(48, 62):
        w_s = min(3, max(1, (y - 47) // 2 + 1))
        cx_s = 47 + (61 - y) // 5
        for dx in range(-w_s, w_s + 1):
            c.P(cx_s + dx, y, "teal" if dx < 0 else "blue", 4 if dx < 0 else (3 if dx == 0 else 2))

    # Towering Hexagonal Central Aether Prism (x=35..45, y=40..62 -> 23px tall glowing core!)
    for y in range(40, 63):
        if y < 45:
            hw = 1 + (y - 40)
        elif y > 58:
            hw = max(2, 5 - (y - 58))
        else:
            hw = 5
        for x in range(40 - hw, 40 + hw + 1):
            dx = x - 40
            if dx <= -2:
                # Sunlit & self-luminous left crystal facet
                c.P(x, y, "glass" if (dx == -3 and 44 <= y <= 55) else "teal", 6 if dx == -3 else 5)
            elif dx <= 1:
                # Forward luminous cyan-azure heart facet
                c.P(x, y, "teal" if ((y // 3 + dx) % 2 == 0) else "blue", 5 if y < 53 else 4)
            else:
                # Refracting deep sky-blue right crystal facet
                c.P(x, y, "blue", 4 if dx == 2 else 3)
    # Specular pure-white crystal ridge & glowing base aura pool
    c.R(37, 45, 2, 7, "white", 6)
    c.R(39, 43, 2, 3, "coolwhite", 5)
    stamp_pad(c, 33, 60, 14, 3, "teal", 4)
    stamp_pad(c, 36, 61, 8, 2, "glass", 6)

    # 5. Braided White-Marble Banyan Strangler Roots Cradling the Crystal Core (framing, NOT hiding it!)
    # Left cathedral root arch (reflecting cyan aether glow on inner edge!)
    thick_limb(c, [(33, 33, 6), (27, 41, 6), (25, 51, 5), (23, 62, 5), (21, 74, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(26, 51, 4), (30, 59, 4), (31, 66, 4)], "cream", "teal", "teal", lit_t=5, mid_t=4, shd_t=3)
    c.VL(28, 43, 12, "teal", 4)  # cyan inner bounce light on root

    # Right cathedral root arch
    thick_limb(c, [(47, 33, 6), (53, 41, 6), (55, 51, 5), (57, 62, 5), (59, 74, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(54, 51, 4), (50, 59, 4), (49, 66, 4)], "teal", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    c.VL(51, 43, 12, "teal", 4)  # cyan inner bounce light on right root

    # Upper braided banyan crown collar
    thick_limb(c, [(32, 35, 5), (40, 33, 6), (48, 35, 5)], "white", "cream", "stone", lit_t=5, mid_t=4, shd_t=2, horiz=True)

    # 6. Broad Scalloped Celestial Golden-and-Emerald Sky Banyan Canopy (11 lobes)
    sculpt_tuft_lobe(c, 10, 25, 9, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 70, 26, 9, 6, main_mat="foliage", sec_mat="teal", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 25, 27, 10, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=213)
    sculpt_tuft_lobe(c, 55, 27, 10, 6, main_mat="foliage", sec_mat="teal", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=214)
    sculpt_tuft_lobe(c, 40, 26, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=215)

    sculpt_tuft_lobe(c, 17, 17, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=216)
    sculpt_tuft_lobe(c, 63, 18, 11, 6, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=217)
    sculpt_tuft_lobe(c, 40, 17, 13, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=218)

    sculpt_tuft_lobe(c, 27, 10, 11, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=219)
    sculpt_tuft_lobe(c, 53, 11, 11, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=220)
    sculpt_tuft_lobe(c, 40, 7, 11, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=221)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "teal", "blue", "glass"})

    c.R(37, 45, 2, 7, "white", 6)
    c.foot_shadow(6, 72, 10, h=2, mat="ink", t=0)
    c.foot_shadow(65, 71, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 76, 47, h=2, mat="ink", t=0)
    return c


def build_grove_celestial_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-grove-celestial-ginkgo (80x64): Overlapping 4-trunk golden-amber & emerald sky grove over white stone."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Staggered 3/4 White Sky-Stone Outcrop Terrace (x=7..73, y=44..59)
    # Upper-rear stone shelf (y=44..52) + forward marble outcrop (y=49..59)
    for y in range(44, 54):
        inset = max(0, 47 - y) * 2
        for x in range(10 + inset, 70 - inset):
            c.P(x, y, "coolwhite" if ((x // 4 + y // 2) % 2 == 0) else "kinari", 4 if x < 44 else 3)
    for y in range(50, 60):
        taper = max(0, y - 56) * 2
        for x in range(8 + taper, 72 - taper):
            if y <= 54:
                c.P(x, y, "white" if ((x // 5 + y) % 3 != 0) else "coolwhite", 5 if x < 46 else 4)
            else:
                fl = (x // 3) % 3
                c.P(x, y, "stone" if (x > 46 or fl == 2) else "kinari", 3 if (x < 38 and fl == 0) else (2 if y < 58 else 1))
    c.HL(11, 54, 57, "white", 6)
    # Golden fallen ginkgo leaf drifts & emerald moss cushions across the white stone terrace
    stamp_pad(c, 12, 49, 8, 4, "foliage", 4)
    stamp_pad(c, 26, 52, 9, 3, "yellow", 4)
    stamp_pad(c, 28, 52, 5, 2, "orange", 4)
    stamp_pad(c, 45, 51, 8, 3, "foliage", 4)
    stamp_pad(c, 58, 52, 9, 3, "orange", 4)

    # 2. Trunk 1 (Back-left emerald sky tree, rooted deeper at x=19, y=26..50)
    paint_white_trunk(c, 19.0, 26, 50, 2.5, 4.2, sway_amp=0.7, seed=31)
    thick_limb(c, [(17, 46, 3), (13, 51, 3)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)

    # 3. Trunk 2 (Back-right tall golden ginkgo, rooted at x=52, y=22..51)
    paint_white_trunk(c, 52.0, 22, 51, 2.8, 4.6, sway_amp=0.9, seed=32)
    thick_limb(c, [(54, 46, 3), (58, 51, 3)], "kinari", "stone", "stone", lit_t=4, mid_t=2, shd_t=1)

    # Rear-tier canopies (painted BEFORE foreground trunks so front trees overlap cleanly in 3/4 depth!)
    sculpt_tuft_lobe(c, 12, 24, 9, 6, main_mat="foliage", sec_mat="teal", crest_mat="green", top_t=5, mid_t=3, shd_t=1, seed=301)
    sculpt_tuft_lobe(c, 22, 18, 10, 6, main_mat="foliage", sec_mat="green", crest_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=302)
    sculpt_tuft_lobe(c, 16, 13, 8, 5, main_mat="foliage", sec_mat="teal", crest_mat="green", top_t=6, mid_t=4, shd_t=1, seed=303)

    sculpt_tuft_lobe(c, 47, 19, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=304)
    sculpt_tuft_lobe(c, 58, 17, 10, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=305)
    sculpt_tuft_lobe(c, 52, 10, 10, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=306)

    # 4. Trunk 3 (Front-center-left hero golden ginkgo, rooted forward at x=34, y=24..57)
    thick_limb(c, [(32, 31, 4), (24, 26, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(36, 31, 4), (44, 27, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    paint_white_trunk(c, 34.0, 25, 56, 3.2, 5.2, sway_amp=0.8, seed=33)
    thick_limb(c, [(31, 49, 4), (26, 57, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(37, 49, 4), (41, 57, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)

    # 5. Trunk 4 (Front-right emerald & gold companion sky tree, rooted at x=65, y=30..56)
    paint_white_trunk(c, 65.0, 30, 56, 2.4, 4.0, sway_amp=1.0, seed=34)
    thick_limb(c, [(63, 50, 3), (60, 56, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(67, 50, 3), (70, 56, 3)], "kinari", "stone", "stone", lit_t=4, mid_t=2, shd_t=1)

    # Foreground hero golden ginkgo canopy & front-right emerald-gold crown
    sculpt_tuft_lobe(c, 25, 25, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=311)
    sculpt_tuft_lobe(c, 43, 25, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=312)
    sculpt_tuft_lobe(c, 34, 18, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=313)
    sculpt_tuft_lobe(c, 29, 10, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=314)
    sculpt_tuft_lobe(c, 39, 9, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=315)

    sculpt_tuft_lobe(c, 61, 28, 8, 5, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=316)
    sculpt_tuft_lobe(c, 70, 27, 8, 5, main_mat="foliage", sec_mat="green", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=317)
    sculpt_tuft_lobe(c, 65, 21, 8, 5, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=318)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 60, h=2, mat="ink", t=0)
    return c


def build_arch_marble_gold_bough(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-arch-marble-gold-bough (80x64): Walkable fluted marble arch w/ open 2-tile walkway (x=24..55, y>=28)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left Fluted White Marble Pillar (strictly x=4..23 for y>=28!)
    # Stepped 3/4 marble plinth base (x=4..23, y=52..60)
    c.R(4, 52, 19, 3, "white", 5)
    c.HL(4, 54, 16, "white", 6)
    c.R(19, 52, 4, 9, "stone", 2)  # recessed 3/4 inner right plinth jamb
    for y in range(55, 61):
        for x in range(4, 20):
            c.P(x, y, "white" if x < 11 else ("kinari" if x < 17 else "stone"), 5 if x < 9 else (3 if y < 59 else 2))
    # Fluted pillar shaft (x=6..19) + 3/4 shaded inner right tunnel jamb (x=19..23)
    for y in range(25, 52):
        for x in range(6, 20):
            fl = (x - 6) % 4
            if x < 10:
                c.P(x, y, "white", 6 if fl in (1, 2) else 4)
            elif x < 16:
                c.P(x, y, "coolwhite" if fl in (1, 2) else "kinari", 4 if fl in (1, 2) else 3)
            else:
                c.P(x, y, "stone", 3 if fl == 1 else 2)
        for x in range(20, 24):
            c.P(x, y, "stone" if x < 22 else "flagstone", 2 if (y > 32 and x == 20) else 1)
    # Carved marble capital collar (x=5..23, y=24..27)
    c.R(5, 24, 15, 2, "white", 6)
    c.R(5, 26, 18, 2, "kinari", 3)
    c.HL(6, 38, 13, "orange", 4)  # inlaid golden temple ring

    # Spiraling living golden-leaf bough wrapping left pillar (strictly x <= 23!)
    thick_limb(c, [(6, 53, 3), (12, 45, 3), (17, 37, 3), (11, 28, 3)], "cedar", "wood", "stone", lit_t=5, mid_t=3, shd_t=2)
    draw_leaf_fan(c, 7, 48, 4, 3, "orange", 5, 3)
    draw_leaf_fan(c, 15, 42, 5, 3, "yellow", 5, 4)
    draw_leaf_fan(c, 18, 34, 4, 3, "orange", 4, 2)
    draw_leaf_fan(c, 8, 31, 4, 3, "foliage", 5, 3)

    # 2. Right Fluted White Marble Pillar (strictly x=56..75 for y>=28, staggered 1px higher for 3/4 depth!)
    c.R(56, 51, 19, 3, "coolwhite", 4)
    c.HL(59, 53, 15, "white", 5)
    c.R(56, 51, 4, 9, "stone", 2)  # recessed inner left jamb
    for y in range(54, 60):
        for x in range(60, 76):
            c.P(x, y, "coolwhite" if x < 66 else ("kinari" if x < 71 else "stone"), 4 if x < 65 else (3 if y < 58 else 1))
    for y in range(25, 51):
        for x in range(56, 60):
            # Inner left jamb catching subtle sky bounce on front corner
            c.P(x, y, "coolwhite" if x == 59 else "stone", 3 if x >= 58 else 2)
        for x in range(60, 74):
            fl = (x - 60) % 4
            if x < 65:
                c.P(x, y, "white" if fl in (1, 2) else "coolwhite", 5 if fl == 1 else 4)
            elif x < 70:
                c.P(x, y, "kinari", 3 if fl in (1, 2) else 2)
            else:
                c.P(x, y, "stone", 2 if fl == 1 else 1)
    c.R(57, 24, 17, 2, "coolwhite", 5)
    c.R(56, 26, 18, 2, "stone", 3)
    c.HL(60, 37, 13, "orange", 3)

    # Spiraling living golden-leaf bough wrapping right pillar (strictly x >= 56!)
    thick_limb(c, [(73, 51, 3), (66, 44, 3), (61, 36, 3), (68, 28, 3)], "cedar", "wood", "stone", lit_t=4, mid_t=3, shd_t=1)
    draw_leaf_fan(c, 71, 47, 4, 3, "orange", 4, 2)
    draw_leaf_fan(c, 63, 40, 5, 3, "yellow", 5, 3)
    draw_leaf_fan(c, 61, 33, 4, 3, "foliage", 4, 2)
    draw_leaf_fan(c, 71, 30, 4, 3, "orange", 4, 2)

    # 3. Overhead Carved White Marble Architrave, Shaded Soffit & Cyan Keystone (y=17..27 ONLY across center!)
    for y in range(18, 28):
        for x in range(16, 64):
            # Curved arch soffit rises to y=24 across the center span so y>=28 is 100% open!
            dx_c = abs(x - 39.5)
            arch_bot = 25 if dx_c < 11 else (26 if dx_c < 16 else 27)
            if y > arch_bot:
                continue
            if y <= 20:
                c.P(x, y, "white" if x < 45 else "coolwhite", 6 if y == 20 else 5)
            elif y <= arch_bot - 2:
                c.P(x, y, "kinari" if ((x // 4) % 2 == 0) else "coolwhite", 4 if x < 44 else 3)
            else:
                # Recessed 3/4 underside arch soffit vault
                c.P(x, y, "stone", 1 if y == arch_bot else 2)

    # Carved Celestial Wing & Glowing Aether Keystone Medallion at arch crown (x=36..43, y=18..25)
    c.R(36, 18, 8, 7, "orange", 4)
    c.R(37, 19, 6, 5, "teal", 4)
    c.R(38, 19, 3, 3, "teal", 5)
    c.P(38, 20, "white", 6)
    c.P(39, 20, "white", 6)

    # 4. Braided Living Golden-Leaf Boughs & Multi-Lobed Celestial Arch Canopy (y=2..24)
    thick_limb(c, [(13, 23, 4), (27, 17, 4), (40, 16, 4), (54, 17, 4), (66, 23, 4)], "white", "cream", "stone", lit_t=5, mid_t=4, shd_t=2, horiz=True)

    sculpt_tuft_lobe(c, 11, 17, 8, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=401)
    sculpt_tuft_lobe(c, 69, 17, 8, 5, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=402)
    sculpt_tuft_lobe(c, 24, 15, 9, 5, main_mat="foliage", sec_mat="teal", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=403)
    sculpt_tuft_lobe(c, 56, 15, 9, 5, main_mat="foliage", sec_mat="teal", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=404)

    sculpt_tuft_lobe(c, 18, 10, 9, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=405)
    sculpt_tuft_lobe(c, 62, 10, 9, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=406)
    sculpt_tuft_lobe(c, 33, 9, 10, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=407)
    sculpt_tuft_lobe(c, 47, 9, 10, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=408)
    sculpt_tuft_lobe(c, 40, 6, 9, 4, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=409)

    # Strictly enforce 100% open 2-tile center walkway (x=24..55, y>=28) BEFORE selout!
    for y in range(28, 64):
        for x in range(24, 56):
            c.P(x, y, None)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "teal"})

    # Grounded 2px opaque foot_shadow under left & right marble plinths ONLY
    c.foot_shadow(4, 61, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 60, 19, h=2, mat="ink", t=0)
    for y in range(28, 64):
        for x in range(24, 56):
            c.P(x, y, None)
    return c


def build_tree_golden_sky_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-golden-sky-oak (64x64): Luminous 3/4 tiered golden-yellow & amber Keyaki canopy over cream-white bark."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded amber-bronze canopy pockets
    sculpt_tuft_lobe(c, 18, 28, 10, 6, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=2, shd_t=0, seed=501)
    sculpt_tuft_lobe(c, 46, 29, 10, 6, main_mat="cha", sec_mat="orange", crest_mat="orange", top_t=3, mid_t=1, shd_t=0, seed=502)

    # 2. Flared smooth cream-white trunk, upper Y-boughs, & staggered 3/4 buttress roots (y=31..60)
    thick_limb(c, [(28, 36, 5), (19, 30, 4), (11, 26, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(36, 36, 5), (45, 31, 4), (53, 27, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # Back roots (higher Y = deeper 3/4 ground plane)
    thick_limb(c, [(27, 46, 4), (19, 53, 4), (13, 57, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 46, 4), (45, 53, 4), (50, 57, 3)], "kinari", "stone", "flagstone", lit_t=4, mid_t=2, shd_t=1)

    paint_white_trunk(c, 32.0, 32, 58, 4.2, 6.8, sway_amp=0.8, seed=51)
    c.R(32, 39, 2, 14, "kinari", 2)
    c.R(36, 38, 2, 16, "stone", 1)
    c.R(25, 53, 5, 6, "stone", 0)
    c.R(35, 53, 5, 6, "stone", 0)

    # Front staggered 3D buttress roots + emerald & golden moss cushions
    thick_limb(c, [(28, 47, 5), (23, 55, 5), (19, 60, 4)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(32, 49, 4), (31, 56, 4), (31, 60, 5)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 48, 5), (41, 55, 4), (45, 59, 4)], "cream", "kinari", "stone", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 12, 55, 6, 3, "foliage", 4)
    stamp_pad(c, 23, 57, 6, 3, "yellow", 4)
    stamp_pad(c, 45, 56, 6, 3, "moss", 3)

    # 3. Tiered Golden-Yellow & Amber Keyaki Crown (9 distinct overlapping 3D lobes)
    sculpt_tuft_lobe(c, 11, 25, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=511)
    sculpt_tuft_lobe(c, 53, 26, 9, 6, main_mat="orange", sec_mat="cha", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=512)
    sculpt_tuft_lobe(c, 32, 28, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=513)

    sculpt_tuft_lobe(c, 17, 17, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=514)
    sculpt_tuft_lobe(c, 47, 18, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=515)
    sculpt_tuft_lobe(c, 32, 18, 11, 6, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=516)

    sculpt_tuft_lobe(c, 23, 10, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=517)
    sculpt_tuft_lobe(c, 41, 11, 9, 5, main_mat="orange", sec_mat="cha", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=518)
    sculpt_tuft_lobe(c, 32, 7, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=519)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 58, 7, h=2, mat="ink", t=0)
    c.foot_shadow(45, 58, 7, h=2, mat="ink", t=0)
    c.foot_shadow(18, 60, 28, h=2, mat="ink", t=0)
    return c


def build_tree_cloud_sakura(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-cloud-sakura (64x64): Airy 3/4 soft-pink and coolwhite blossom crown over pale-wood trunk."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Deep shaded plum-rose rear blossom pockets
    sculpt_tuft_lobe(c, 18, 28, 10, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=2, shd_t=0, seed=601)
    sculpt_tuft_lobe(c, 46, 29, 10, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=3, mid_t=1, shd_t=0, seed=602)

    # 2. Graceful S-curved Pale-Wood Trunk & Visible Dark Bough Forks
    thick_limb(c, [(29, 36, 5), (19, 29, 4), (10, 25, 3)], "cedar", "floorwood", "wood", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(35, 36, 5), (45, 30, 4), (53, 26, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    paint_pale_wood_trunk(c, 32.0, 32, 58, 3.8, 6.2, sway_amp=1.6, seed=61)
    # Cherry bark horizontal lenticel bands
    c.HL(30, 42, 4, "wood", 2)
    c.HL(31, 47, 4, "wood", 1)
    c.HL(29, 51, 3, "cedar", 6)

    # Flared pale-wood roots + fallen sakura petal drifts & emerald sky turf
    thick_limb(c, [(28, 48, 4), (21, 55, 4), (15, 59, 4)], "cedar", "floorwood", "wood", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(33, 50, 4), (33, 59, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 48, 4), (43, 55, 4), (48, 58, 4)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 13, 56, 6, 3, "foliage", 4)
    stamp_pad(c, 18, 58, 6, 2, "pink", 5)
    stamp_pad(c, 42, 57, 7, 3, "pink", 4)
    stamp_pad(c, 46, 55, 5, 3, "moss", 3)

    # Airy hanging sakura blossom strands under lateral wings
    draw_curved_vine(c, [(9, 28), (10, 35), (9, 41)], width=2, mat_l="coolwhite", mat_r="pink", lit_t=5, shd_t=2)
    draw_curved_vine(c, [(54, 29), (53, 36), (54, 42)], width=2, mat_l="pink", mat_r="pink", lit_t=4, shd_t=1)

    # 3. Floating Cloud-Sakura Blossom Crown (soft-pink + coolwhite + pure white sunlit crests)
    sculpt_tuft_lobe(c, 11, 24, 9, 6, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=611)
    sculpt_tuft_lobe(c, 53, 25, 9, 6, main_mat="pink", sec_mat="aka", crest_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=612)
    sculpt_tuft_lobe(c, 31, 27, 11, 6, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=613)

    sculpt_tuft_lobe(c, 18, 16, 11, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=614)
    sculpt_tuft_lobe(c, 46, 17, 11, 6, main_mat="pink", sec_mat="pink", crest_mat="coolwhite", top_t=5, mid_t=3, shd_t=1, seed=615)
    sculpt_tuft_lobe(c, 32, 17, 11, 6, main_mat="pink", sec_mat="coolwhite", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=616)

    sculpt_tuft_lobe(c, 23, 9, 9, 5, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=4, shd_t=2, seed=617)
    sculpt_tuft_lobe(c, 40, 10, 9, 5, main_mat="pink", sec_mat="coolwhite", crest_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=618)
    sculpt_tuft_lobe(c, 31, 7, 9, 4, main_mat="coolwhite", sec_mat="pink", crest_mat="white", top_t=6, mid_t=5, shd_t=3, seed=619)

    cleanup_confetti_and_selout(c, crown_mats=ALL_CROWN_MATS | {"white"})
    c.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    return c


def build_tree_azure_aether_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-azure-aether-pine (64x64): Sculpted 3/4 turquoise-and-emerald cloud-pad pine anchored to mossy sky boulder."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Sculpted 3/4 Mossy Sky Boulder Base (x=13..51, y=42..59 -> 9px 3/4 top plane + 9px chiseled front rock!)
    for y in range(42, 51):
        inset = max(0, 46 - y) * 2
        for x in range(15 + inset, 49 - inset):
            c.P(x, y, "white" if ((x // 4 + y // 2) % 3 == 0) else "coolwhite", 5 if x < 34 else 4)
    c.HL(16, 50, 29, "white", 6)
    for y in range(51, 60):
        taper = max(0, y - 56) * 2
        for x in range(14 + taper, 50 - taper):
            fx = (x - 14) / 35.0
            facet = (x // 5 + y // 4) % 3
            if fx < 0.34:
                c.P(x, y, "kinari" if facet == 0 else "stone", 5 if facet == 0 else 4)
            elif fx < 0.70:
                c.P(x, y, "stone", 3 if facet != 2 else 2)
            else:
                c.P(x, y, "flagstone" if facet == 1 else "stone", 1 if y < 58 else 0)
    # Glowing cyan aether vein embedded in sky boulder + lush moss caps
    c.R(29, 53, 5, 3, "teal", 4)
    c.R(30, 53, 3, 2, "teal", 5)
    stamp_pad(c, 15, 43, 10, 4, "moss", 4)
    stamp_pad(c, 16, 43, 6, 2, "foliage", 5)
    stamp_pad(c, 39, 44, 9, 4, "foliage", 3)
    stamp_pad(c, 15, 56, 7, 3, "moss", 3)

    # 2. Windswept Gnarled Pine Trunk & Horizontal Niwaki Limbs Clamping Over Boulder!
    # Roots gripping over boulder bevel
    thick_limb(c, [(27, 43, 5), (23, 49, 4), (22, 58, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(33, 44, 4), (38, 50, 4), (40, 58, 3)], "floorwood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Winding bonsai-monument trunk sweeping left -> right -> apex with clear open limb windows!
    thick_limb(c, [(29, 44, 6), (25, 35, 6), (31, 25, 5), (34, 15, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(26, 35, 4), (15, 32, 4), (9, 31, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(30, 27, 4), (43, 25, 4), (52, 25, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 19, 4), (20, 17, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # 3. Sculpted Turquoise-and-Emerald Cloud-Pad Needle Shelves (distinct horizontal niwaki tiers!)
    # Lower-left cloud pad (x=3..24, y=25..34)
    sculpt_tuft_lobe(c, 13, 29, 10, 5, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=701)
    # Mid-right sweeping cloud pad (x=37..60, y=19..28)
    sculpt_tuft_lobe(c, 49, 23, 11, 5, main_mat="teal", sec_mat="foliage", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=702)
    # Mid-left upper cloud pad (x=8..29, y=12..21)
    sculpt_tuft_lobe(c, 18, 16, 10, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=5, mid_t=4, shd_t=1, seed=703)
    # Upper-right shoulder cloud pad (x=33..53, y=11..19)
    sculpt_tuft_lobe(c, 43, 14, 9, 4, main_mat="foliage", sec_mat="teal", crest_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=704)
    # Crown apex cloud pad (x=20..45, y=4..13)
    sculpt_tuft_lobe(c, 32, 8, 11, 5, main_mat="teal", sec_mat="foliage", crest_mat="glass", top_t=6, mid_t=4, shd_t=1, seed=705)

    cleanup_confetti_and_selout(c, protect_mats={"ink", "glass"})
    c.foot_shadow(15, 60, 34, h=2, mat="ink", t=0)
    return c


def build_tree_silver_wing_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """si-w05-tree-silver-wing-birch (48x64): Slender 3/4 gleaming white birch w/ spring-green & gold leaf clusters."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. White Sky-Pebble & Mossy Root Base (x=12..36, y=54..60)
    stamp_pad(c, 12, 55, 8, 4, "coolwhite", 4)
    stamp_pad(c, 28, 56, 8, 4, "stone", 3)
    stamp_pad(c, 14, 54, 6, 3, "green", 4)
    stamp_pad(c, 27, 55, 6, 3, "moss", 3)

    # 2. Slender Gleaming White Birch Trunk + Secondary Wing Fork (with dark birch lenticel eyes!)
    # Secondary graceful right birch fork
    thick_limb(c, [(24, 41, 3), (30, 33, 3), (36, 26, 3)], "white", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    # Left wing bough
    thick_limb(c, [(22, 35, 3), (14, 28, 3), (9, 23, 2)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)

    paint_white_trunk(c, 23.0, 21, 59, 2.2, 4.4, sway_amp=1.2, seed=81, birch_eyes=True)
    thick_limb(c, [(21, 52, 3), (17, 59, 3)], "white", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(25, 52, 3), (29, 59, 3)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)

    # 3. Wing-Swept Spring-Green & Celestial Gold Leaf Clusters (7 airy layered lobes)
    sculpt_tuft_lobe(c, 11, 27, 8, 6, main_mat="green", sec_mat="foliage", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=801)
    sculpt_tuft_lobe(c, 37, 27, 8, 6, main_mat="green", sec_mat="foliage", crest_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=802)
    sculpt_tuft_lobe(c, 23, 27, 8, 5, main_mat="foliage", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=803)

    sculpt_tuft_lobe(c, 14, 16, 9, 6, main_mat="green", sec_mat="midori", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=804)
    sculpt_tuft_lobe(c, 34, 17, 9, 6, main_mat="orange", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=3, shd_t=1, seed=805)
    sculpt_tuft_lobe(c, 24, 15, 8, 6, main_mat="yellow", sec_mat="green", crest_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=806)

    sculpt_tuft_lobe(c, 23, 8, 9, 5, main_mat="yellow", sec_mat="orange", crest_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=807)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 60, 23, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "si-w05-elder-cloud-waterfall-tree": build_elder_cloud_waterfall_tree,
    "si-w05-elder-aether-prism-banyan": build_elder_aether_prism_banyan,
    "si-w05-grove-celestial-ginkgo": build_grove_celestial_ginkgo,
    "si-w05-arch-marble-gold-bough": build_arch_marble_gold_bough,
    "si-w05-tree-golden-sky-oak": build_tree_golden_sky_oak,
    "si-w05-tree-cloud-sakura": build_tree_cloud_sakura,
    "si-w05-tree-azure-aether-pine": build_tree_azure_aether_pine,
    "si-w05-tree-silver-wing-birch": build_tree_silver_wing_birch,
}


def _assert_hooks(out_dir: Path, ramps: PaletteRamps) -> None:
    """Verify mandatory domain hooks on si05_b01 sprites."""
    water_rgbs = set(ramps.ramps["blue"]) | set(ramps.ramps["teal"])

    # Hook 1: cascading blue/teal waterfall (>= 8px vertical water run) on elder-cloud-waterfall-tree
    wf_arr = np.array(Image.open(out_dir / "si-w05-elder-cloud-waterfall-tree.png").convert("RGBA"))
    max_run = 0
    for x in range(wf_arr.shape[1]):
        run = 0
        for y in range(wf_arr.shape[0]):
            r, g, b, a = (int(v) for v in wf_arr[y, x])
            if a == 255 and (r, g, b) in water_rgbs:
                run += 1
                max_run = max(max_run, run)
            else:
                run = 0
    assert max_run >= 8, f"Waterfall vertical blue/teal run too short: {max_run}px < 8px"

    # Hook 2: glowing teal/blue crystal core on elder-aether-prism-banyan
    bn_arr = np.array(Image.open(out_dir / "si-w05-elder-aether-prism-banyan.png").convert("RGBA"))
    core_water_px = 0
    for y in range(38, 65):
        for x in range(28, 52):
            r, g, b, a = (int(v) for v in bn_arr[y, x])
            if a == 255 and (r, g, b) in water_rgbs:
                core_water_px += 1
    assert core_water_px >= 120, f"Aether crystal core teal/blue pixels too small: {core_water_px}"

    # Hook 3: open 2-tile center walkway (x=24..55, y>=28) on arch-marble-gold-bough
    ar_arr = np.array(Image.open(out_dir / "si-w05-arch-marble-gold-bough.png").convert("RGBA"))
    blocked = int((ar_arr[28:, 24:56, 3] > 0).sum())
    assert blocked == 0, f"Archway center walkway (x=24..55, y>=28) has {blocked} opaque pixels!"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id in TARGETS:
        canvas = BUILDERS[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")
    _assert_hooks(OUT_DIR, ramps)
    print("All si05_b01 domain hooks verified!")


if __name__ == "__main__":
    main()
