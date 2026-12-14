#!/usr/bin/env python3
"""wf03_b10 generator: Hyrule Broadleaf Oak Triad (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-grove-oak-triad",)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, fern, moss, or bark cluster (zero 1px confetti)."""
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
    """Sculpt a curved 2-6px 3D oak trunk, bough, or root flare with 45-deg top-left light."""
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
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_oak_trunk(
    c: MaterialCanvas,
    x_top: float,
    x_bot: float,
    y_top: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    *,
    lit_mat: str = "cedar",
    mid_mat: str = "wood",
    shd_mat: str = "darkwood",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a sturdy gnarled 3/4 oak trunk column with chunky bark plates & root flare."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span_y
        flare = max(0.0, (u - 0.55) / 0.45) ** 1.35
        cx = x_top + (x_bot - x_top) * u
        w = int(round(w_top + (w_bot - w_top) * flare + u * 1.2))
        xl = int(round(cx - w * 0.48))
        xr = xl + max(3, w) - 1
        actual_w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, actual_w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if fx < 0.26:
                c.P(x, y, lit_mat if plate != 2 else mid_mat, lit_t if fx < 0.14 else max(2, lit_t - 1))
            elif fx < 0.56:
                c.P(x, y, mid_mat, mid_t + (1 if plate == 0 and u > 0.25 else 0))
            elif fx < 0.80:
                c.P(x, y, mid_mat, max(1, mid_t - 1))
            else:
                c.P(x, y, shd_mat, shd_t)
    # Under-canopy cast shadow collar at top of trunk
    for dy in range(3):
        y = y_top + dy
        for x in range(int(x_top - w_top), int(x_top + w_top + 2)):
            g = c.get(x, y)
            if g and g[0] in (lit_mat, mid_mat, shd_mat):
                c.P(x, y, g[0], max(0, g[1] - (2 if dy < 2 else 1)))


def sculpt_keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    crease_t: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt one multi-tufted 3D Keyaki broadleaf lobe with stepped leaf fans & cast crease."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    # Serrated 3-5px outer oak leaf-cluster tabs around perimeter (breaks smooth ellipses)
    n_tabs = max(8, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.06
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                px, py = tx - tw // 2 + dx, ty - th // 2 + dy
                if 0 <= px < c.w and 0 <= py < c.h:
                    mask.add((px, py))

    # Deep inter-lobe / inter-tree cast shadow crease onto underlying canopy pixels
    canopy_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1), (1, 2)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in canopy_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, crease_t)))

    # Chunky 3x2 stepped directional 3D volume shading (4 distinct value zones)
    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 19) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 37) % 3 == 0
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
        c.P(x, y, mat, max(0, t))

    # Crisp stepped 3-5px broadleaf fans inside the lobe for authentic Keyaki tuft crispness
    acc = accent_mat or main_mat
    fan_specs = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 5, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), acc),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
        (-3, 2, 3, 2, max(shd_t + 1, mid_t), main_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_specs:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        # 1px dark tuck under leaf fan
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_fern_clump(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True) -> None:
    """Paint a chunky 2-4px multi-frond forest understory fern clump."""
    hi = 4 if bright else 3
    lo = 2 if bright else 1
    stamp_pad(c, cx - 4, cy, 5, 2, "foliage", hi)
    stamp_pad(c, cx, cy, 5, 2, "green", hi - 1)
    stamp_pad(c, cx - 2, cy - 2, 4, 2, "moss", hi)
    c.HL(cx - 3, cy + 2, 7, "foliage", lo)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Fill 1px canopy pinholes, eliminate 1px confetti, and apply Derek Yu v3.1 sel-out."""
    # 1. Seal any accidental 1px transparent pinholes completely surrounded by opaque pixels
    snap0 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap0[y][x] is None:
                orth = [snap0[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in orth if nb is not None]
                if len(valid) == 4:
                    best = max(set(valid), key=valid.count)
                    c.P(x, y, best[0], best[1])

    # 2. Remove isolated 1px single-tone confetti
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    # 3. Selective outlining (NEVER wrap sunlit top-left crowns in dark rings)
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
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
                    floor_t = 3 if (x < c.w * 0.72 and y < c.h * 0.50) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, min(tone, 2))


def build_grove_oak_triad(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-oak-triad (80x64): Three overlapping 3/4 broadleaf oaks of varied heights."""
    c = MaterialCanvas(80, 64, ramps)

    # ── 1. Rear shaded bough pockets behind the three oak forks ──
    sculpt_keyaki_lobe(c, 27, 27, 10, 6, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_keyaki_lobe(c, 45, 27, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=12)
    sculpt_keyaki_lobe(c, 61, 32, 11, 6, main_mat="green", sec_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=13)

    # ── 2. OAK A (Tall Veteran Central-Left Oak — deepest ground base y=55, tallest apex y=2) ──
    thick_limb(c, [(34, 34, 5), (25, 27, 4), (19, 23, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(39, 34, 5), (47, 28, 4), (52, 24, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    sculpt_oak_trunk(c, 36.0, 36.5, 31, 54, 9, 13, seed=101)
    c.R(36, 37, 2, 13, "wood", 1)
    c.R(40, 35, 2, 15, "darkwood", 1)
    # 3D flared roots of Veteran Oak A (y=46..56)
    thick_limb(c, [(33, 46, 5), (29, 52, 4), (25, 55, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 48, 4), (36, 55, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(40, 47, 5), (44, 52, 4), (47, 55, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    c.R(31, 52, 4, 4, "darkwood", 0)
    c.R(39, 52, 4, 4, "darkwood", 0)
    stamp_pad(c, 33, 41, 4, 3, "moss", 3)
    stamp_pad(c, 33, 40, 3, 2, "moss", 4)

    # ── 3. OAK B (Medium Mature Right Oak — mid-forward ground base y=58, apex y=10) ──
    thick_limb(c, [(58, 38, 4), (51, 32, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(62, 38, 4), (69, 33, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    sculpt_oak_trunk(c, 60.0, 58.5, 35, 57, 7, 11, seed=202)
    c.R(59, 40, 2, 12, "darkwood", 1)
    c.R(51, 55, 16, 4, "darkwood", 0)
    thick_limb(c, [(56, 49, 4), (52, 55, 4), (49, 58, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(59, 50, 4), (59, 58, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(62, 49, 4), (66, 55, 4), (69, 58, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 56, 45, 3, 3, "moss", 3)

    # ── 4. Forest Floor Understory (3/4 mossy boulder, ferns & mushrooms linking the 3 bases) ──
    # Linking mossy forest boulder between Oak A & Oak B (x=44..52, y=52..58 -> 3px top + 4px front = 43% top!)
    c.box3(44, 52, 8, 3, 4, "flagstone", tt=4, ft=2, seed=55)
    c.P(44, 52, None)
    c.P(51, 52, None)
    stamp_pad(c, 45, 51, 5, 3, "moss", 4)
    c.HL(46, 51, 3, "moss", 5)
    draw_fern_clump(c, 43, 54, bright=True)
    # Warm Hyrule forest mushroom pair beside the mossy boulder (2-4px chunky caps + 2px stalks)
    c.R(51, 56, 2, 2, "cream", 5)
    stamp_pad(c, 50, 54, 4, 2, "orange", 4)
    c.HL(50, 54, 2, "orange", 5)

    # Mossy stone & lush fern pocket between Oak C (front-left) and Oak A (center)
    c.box3(23, 53, 8, 3, 4, "stone", tt=4, ft=2, seed=66)
    c.P(23, 53, None)
    c.P(30, 53, None)
    stamp_pad(c, 24, 52, 4, 2, "moss", 4)
    draw_fern_clump(c, 29, 55, bright=True)
    draw_fern_clump(c, 67, 56, bright=False)

    # ── 5. OAK C (Younger Front-Left Oak — closest ground base y=60, apex y=19) ──
    thick_limb(c, [(16, 41, 3), (10, 36, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(19, 41, 3), (24, 36, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    sculpt_oak_trunk(c, 16.5, 18.0, 39, 59, 6, 9, seed=303)
    c.R(18, 44, 2, 10, "wood", 1)
    c.R(12, 57, 12, 4, "darkwood", 0)
    thick_limb(c, [(15, 52, 4), (12, 57, 4), (10, 60, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(18, 53, 3), (18, 60, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(20, 52, 4), (23, 57, 3), (25, 60, 3)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    draw_fern_clump(c, 10, 58, bright=True)

    # ── 6. Overlapping Multi-Lobed Broadleaf Canopies (Back-to-Front Depth Order!) ──
    # 6A. OAK B Canopy (Medium Mature Right Oak — rich emerald-green contrast, apex y=10)
    sculpt_keyaki_lobe(c, 51, 29, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=51)
    sculpt_keyaki_lobe(c, 69, 30, 8, 6, main_mat="green", sec_mat="midori", accent_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=52)
    sculpt_keyaki_lobe(c, 60, 32, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=53)
    sculpt_keyaki_lobe(c, 53, 21, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=54)
    sculpt_keyaki_lobe(c, 67, 22, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=55)
    sculpt_keyaki_lobe(c, 60, 15, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=56)

    # 6B. OAK A Canopy (Tall Veteran Central-Left Oak — casts crisp crease onto Oak B's left shoulder!)
    sculpt_keyaki_lobe(c, 22, 24, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=61)
    sculpt_keyaki_lobe(c, 47, 24, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=4, mid_t=3, shd_t=0, crease_t=0, seed=62)
    sculpt_keyaki_lobe(c, 35, 26, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=63)
    sculpt_keyaki_lobe(c, 24, 16, 10, 6, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=64)
    sculpt_keyaki_lobe(c, 45, 17, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, crease_t=0, seed=65)
    sculpt_keyaki_lobe(c, 34, 16, 10, 6, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=66)
    sculpt_keyaki_lobe(c, 29, 9, 9, 5, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=67)
    sculpt_keyaki_lobe(c, 40, 10, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=68)
    sculpt_keyaki_lobe(c, 34, 6, 8, 4, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=69)

    # 6C. OAK C Canopy (Younger Sunlit Front-Left Oak — pops brightly in front of Oak A's shaded belly!)
    sculpt_keyaki_lobe(c, 10, 35, 7, 5, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, crease_t=0, seed=71)
    sculpt_keyaki_lobe(c, 23, 36, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, crease_t=0, seed=72)
    sculpt_keyaki_lobe(c, 16, 37, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, crease_t=0, seed=73)
    sculpt_keyaki_lobe(c, 12, 28, 8, 5, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, crease_t=0, seed=74)
    sculpt_keyaki_lobe(c, 21, 29, 7, 5, main_mat="foliage", sec_mat="moss", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, crease_t=0, seed=75)
    sculpt_keyaki_lobe(c, 16, 24, 7, 5, main_mat="foliage", sec_mat="lawn", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, crease_t=0, seed=76)

    cleanup_confetti_and_selout(c)

    # ── 7. Grounded 2px opaque foot_shadow across staggered 3/4 root bases ──
    c.foot_shadow(25, 56, 23, h=2, mat="ink", t=0)
    c.foot_shadow(22, 57, 32, h=2, mat="ink", t=0)
    c.foot_shadow(48, 59, 23, h=2, mat="ink", t=0)
    c.foot_shadow(8, 61, 19, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-grove-oak-triad": build_grove_oak_triad,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
