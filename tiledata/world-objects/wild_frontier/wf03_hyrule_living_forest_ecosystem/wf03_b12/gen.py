#!/usr/bin/env python3
"""wf03_b12 generator: Korok Living Mossy Oak Arch Tunnel (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-arch-korok-tunnel",)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, moss, or bark cluster (never 1px confetti)."""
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
    """Sculpt a curved 3-8px 3D root or arching oak bough with 45-deg top-left lighting."""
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
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tufts & own top-left light."""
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

    # Deep inter-lobe cast crease onto previously painted lobes below/right
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori"):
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
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat),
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


def draw_vine_garland(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    width: int = 2,
    mat_l: str = "moss",
    mat_r: str = "foliage",
    lit_t: int = 4,
    shd_t: int = 1,
) -> None:
    """Paint a swaying 2-3px hanging moss vine garland with lit/shaded sides."""
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x = int(round(x0 + (x1 - x0) * s / dy_tot))
            y = int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w >= 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)


def draw_yellow_bloom(c: MaterialCanvas, x: int, y: int, *, lit: int = 5, shd: int = 3, wide: bool = False) -> None:
    """Paint a chunky 3x3 or 4x3 forest yellow bloom cluster with 2px+ contiguous tones."""
    w = 4 if wide else 3
    c.HL(x, y - 1, w - 1, "moss", 3 if lit >= 5 else 2)
    c.R(x, y, w - 1, 2, "yellow", lit)
    c.HL(x + 1, y + 1, w - 1, "yellow", max(2, lit - 1))
    c.HL(x + 1, y + 2, w - 1, "yellow", shd)
    c.P(x, y + 2, "moss", 2)


def paint_gnarled_trunk(
    c: MaterialCanvas,
    x_center: float,
    y_top: int,
    y_bot: int,
    half_w_top: float,
    half_w_bot: float,
    *,
    lit_bias: float = 0.0,
    seed: int = 7,
) -> None:
    """Sculpt a thick gnarled ancient oak trunk with vertical bark plates & crevices."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span_y
        flare = ty * ty * 1.15
        hw = half_w_top + (half_w_bot - half_w_top) * min(1.0, flare * 0.75 + ty * 0.35)
        sway = math.sin(ty * 3.0 + seed) * 1.1
        xl = int(round(x_center + sway - hw))
        xr = int(round(x_center + sway + hw))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1) - lit_bias
            plate = h32(x // 3, y // 5, seed) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.13 else 4)
            elif fx < 0.54:
                c.P(x, y, "wood", 4 if plate == 0 else 3)
            elif fx < 0.80:
                c.P(x, y, "wood", 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.90 else "wood", 1)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Eliminate any isolated 1px confetti, then apply Derek Yu v3.1 selective outline."""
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

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori"}
    bloom_mats = {"yellow", "straw", "cream"}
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
            if mat in bloom_mats:
                if dn_e and rt_e:
                    c.P(x, y, mat, min(tone, 2))
                elif dn_e:
                    c.P(x, y, mat, min(tone, 3))
            elif mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.42) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e and x < 30:
                    c.P(x, y, mat, max(2, min(tone, 3)))


def build_korok_tunnel(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-arch-korok-tunnel (96x80): Two ancient 3/4 mossy oaks arching into a living green tunnel."""
    c = MaterialCanvas(96, 80, ramps)

    # 1. Deep rear canopy pockets behind the twin oak boughs
    sculpt_tuft_lobe(c, 16, 26, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 36, 23, 11, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=102)
    sculpt_tuft_lobe(c, 58, 24, 11, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=103)
    sculpt_tuft_lobe(c, 80, 26, 10, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=104)

    # 2. Recessed 3/4 Inner Tunnel Barrel Walls & Shaded Overhead Soffit (staggered 6-7px deeper!)
    # Left inner receding tunnel wall & curved rear arch rib (grounded at y=69 vs front y=76)
    for y in range(34, 70):
        curve_in = int(round(max(0.0, (46 - y) * 0.42))) + int(round(max(0.0, (y - 58) * 0.25)))
        xr = 33 + curve_in
        for x in range(23, xr + 1):
            t_bark = 2 if x < 28 else 1
            mat_b = "wood" if (x < 29 and (x + y) % 5 != 0) else "darkwood"
            c.P(x, y, mat_b, t_bark if y > 40 else max(0, t_bark - 1))
    thick_limb(c, [(28, 50, 5), (31, 60, 5), (34, 69, 5)], "wood", "wood", "darkwood", lit_t=2, mid_t=1, shd_t=0)
    stamp_pad(c, 27, 45, 6, 5, "foliage", 1)
    stamp_pad(c, 28, 56, 6, 4, "moss", 2)
    stamp_pad(c, 30, 66, 6, 3, "green", 1)

    # Right inner receding tunnel wall & curved rear arch pier (grounded at y=65 vs front y=72)
    for y in range(33, 66):
        curve_in = int(round(max(0.0, (45 - y) * 0.42))) + int(round(max(0.0, (y - 55) * 0.25)))
        xl = 63 - curve_in
        for x in range(xl, 73):
            c.P(x, y, "darkwood", 1 if (x < xl + 3 and y > 42) else 0)
    thick_limb(c, [(65, 48, 5), (63, 57, 5), (61, 65, 5)], "wood", "darkwood", "darkwood", lit_t=2, mid_t=1, shd_t=0)
    stamp_pad(c, 62, 43, 6, 5, "green", 1)
    stamp_pad(c, 59, 62, 6, 3, "foliage", 1)

    # Recessed overhead barrel-vault soffit boughs & damp under-arch moss ceiling (y=29..43, x=26..69)
    soffit_wood = [(26, 43, 7), (35, 36, 7), (48, 34, 7), (60, 36, 7), (68, 42, 7)]
    thick_limb(c, soffit_wood, "wood", "darkwood", "darkwood", lit_t=2, mid_t=1, shd_t=0, horiz=True)
    soffit_moss = [(28, 39, 6), (39, 33, 6), (50, 32, 6), (62, 34, 6)]
    thick_limb(c, soffit_moss, "foliage", "green", "foliage", lit_t=2, mid_t=1, shd_t=0, horiz=True)

    # 3. Left Foreground Ancient Oak Pier (tucked up into canopy y=26..75, grounded forward at y=76..77)
    thick_limb(c, [(16, 56, 5), (10, 63, 5), (5, 69, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 5, 65, 6, 3, "foliage", 3)
    stamp_pad(c, 6, 64, 4, 2, "moss", 4)

    paint_gnarled_trunk(c, 20.0, 26, 75, 5.2, 8.0, lit_bias=0.04, seed=11)
    # Deep bark grooves & cozy ancient Korok knot-hollow + shelf fungus
    c.R(22, 36, 2, 25, "wood", 1)
    c.R(25, 38, 2, 30, "darkwood", 1)
    c.R(17, 53, 5, 7, "darkwood", 0)
    c.HL(17, 52, 4, "cedar", 4)
    c.VL(16, 53, 6, "cedar", 4)
    c.HL(18, 60, 4, "wood", 3)
    stamp_pad(c, 12, 57, 5, 2, "straw", 5)
    c.HL(13, 59, 4, "orange", 2)

    # Sweeping front 3D buttress roots on left oak (staggered Y toes at y=75..77)
    thick_limb(c, [(16, 58, 6), (12, 68, 5), (9, 76, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    c.R(13, 70, 5, 6, "darkwood", 0)
    thick_limb(c, [(20, 59, 5), (19, 69, 5), (18, 77, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    c.R(22, 70, 5, 6, "darkwood", 0)
    thick_limb(c, [(24, 58, 5), (27, 68, 5), (29, 75, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Thick moss blankets & root-pocket blooms on left oak
    stamp_pad(c, 14, 42, 7, 5, "moss", 4)
    stamp_pad(c, 15, 41, 5, 3, "moss", 5)
    stamp_pad(c, 12, 72, 6, 4, "moss", 3)
    stamp_pad(c, 22, 72, 6, 4, "foliage", 2)
    draw_yellow_bloom(c, 13, 70, lit=5, shd=3)

    # 4. Right Staggered Ancient Oak Pier (tucked into canopy y=26..71, grounded 4-5px higher at y=71..73!)
    thick_limb(c, [(80, 52, 5), (86, 59, 4), (90, 65, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    stamp_pad(c, 85, 61, 6, 3, "green", 2)

    paint_gnarled_trunk(c, 75.0, 26, 71, 5.0, 7.5, lit_bias=-0.02, seed=29)
    # Warm sunlit catchlight along right oak's tunnel-facing front-left bark edge (contrasts dark inner wall!)
    c.R(69, 40, 2, 22, "cedar", 4)
    c.R(75, 36, 2, 25, "wood", 1)
    c.R(79, 39, 2, 26, "darkwood", 1)
    stamp_pad(c, 79, 54, 5, 2, "straw", 4)
    c.HL(79, 56, 4, "wood", 1)

    # Front buttress roots of right oak (grounded at y=71..73)
    thick_limb(c, [(70, 54, 5), (67, 64, 5), (65, 72, 5)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    c.R(69, 66, 5, 6, "darkwood", 0)
    thick_limb(c, [(75, 55, 5), (76, 64, 5), (76, 73, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    c.R(80, 65, 4, 6, "darkwood", 0)
    thick_limb(c, [(79, 54, 5), (84, 63, 5), (87, 71, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    stamp_pad(c, 71, 41, 7, 4, "moss", 3)
    stamp_pad(c, 72, 41, 4, 2, "moss", 4)
    stamp_pad(c, 68, 68, 6, 4, "moss", 3)
    stamp_pad(c, 80, 67, 5, 4, "green", 2)
    draw_yellow_bloom(c, 69, 67, lit=4, shd=2)

    # 5. Intertwined Front Overhead Arching Oak Boughs & Lateral Wing Limbs
    thick_limb(c, [(17, 38, 5), (9, 31, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(78, 37, 5), (87, 30, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Braided main front arch boughs spanning the living tunnel mouth (y=26..42)
    arch_l = [(19, 43, 7), (25, 34, 6), (36, 28, 6), (49, 27, 5), (60, 29, 4)]
    thick_limb(c, arch_l, "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    arch_r = [(75, 41, 7), (69, 33, 6), (58, 28, 6), (45, 29, 5), (34, 31, 4)]
    thick_limb(c, arch_r, "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    # Lush moss cushions bridging the braided arch boughs
    stamp_pad(c, 28, 28, 8, 4, "moss", 4)
    stamp_pad(c, 43, 26, 10, 4, "moss", 4)
    stamp_pad(c, 45, 26, 6, 2, "moss", 5)
    stamp_pad(c, 60, 28, 8, 4, "moss", 3)

    # 6. Hanging Moss Vine Garlands (varied depths from front arch & inner soffit, keeping x=34..60 walk-clear!)
    draw_vine_garland(c, [(8, 29), (9, 36), (8, 43)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, shd_t=1)
    draw_vine_garland(c, [(31, 33), (32, 40), (31, 47)], width=3, mat_l="moss", mat_r="foliage", lit_t=4, shd_t=1)
    draw_vine_garland(c, [(39, 30), (40, 37), (39, 43)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, shd_t=1)
    draw_vine_garland(c, [(48, 35), (49, 40), (48, 45)], width=2, mat_l="foliage", mat_r="green", lit_t=3, shd_t=1)
    draw_vine_garland(c, [(56, 30), (55, 37), (56, 43)], width=2, mat_l="moss", mat_r="foliage", lit_t=4, shd_t=1)
    draw_vine_garland(c, [(64, 33), (63, 40), (64, 46)], width=3, mat_l="moss", mat_r="green", lit_t=4, shd_t=1)
    draw_vine_garland(c, [(87, 29), (86, 35), (87, 42)], width=2, mat_l="moss", mat_r="green", lit_t=4, shd_t=1)

    # 7. Multi-Lobed Stepped Keyaki Living Tunnel Canopy (11 overlapping 3D tuft lobes)
    # Lower lateral & arch-rim canopy lobes
    sculpt_tuft_lobe(c, 10, 24, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_tuft_lobe(c, 86, 24, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=202)
    sculpt_tuft_lobe(c, 24, 24, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=203)
    sculpt_tuft_lobe(c, 72, 23, 10, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=204)
    sculpt_tuft_lobe(c, 48, 22, 12, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=205)

    # Mid-tier billowing oak canopy bridge lobes
    sculpt_tuft_lobe(c, 17, 15, 11, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=206)
    sculpt_tuft_lobe(c, 36, 15, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=207)
    sculpt_tuft_lobe(c, 59, 16, 11, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=208)
    sculpt_tuft_lobe(c, 78, 16, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=209)

    # Asymmetric sunlit 3/4 upper crown apex lobes (left oak slightly taller/forward than right oak)
    sculpt_tuft_lobe(c, 27, 8, 11, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=210)
    sculpt_tuft_lobe(c, 48, 9, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 68, 10, 10, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=212)

    # 8. Tiny Yellow Forest Blooms hung along tunnel garlands & nestled in mossy canopy pockets
    draw_yellow_bloom(c, 7, 41, lit=5, shd=3)
    draw_yellow_bloom(c, 31, 38, lit=5, shd=3)
    draw_yellow_bloom(c, 30, 45, lit=5, shd=3, wide=True)
    draw_yellow_bloom(c, 38, 35, lit=5, shd=3)
    draw_yellow_bloom(c, 39, 41, lit=5, shd=3)
    draw_yellow_bloom(c, 47, 43, lit=4, shd=2, wide=True)  # deeper inner-soffit bloom
    draw_yellow_bloom(c, 55, 36, lit=5, shd=3)
    draw_yellow_bloom(c, 55, 41, lit=4, shd=2)
    draw_yellow_bloom(c, 63, 44, lit=4, shd=2, wide=True)
    draw_yellow_bloom(c, 86, 40, lit=4, shd=2)

    # Canopy-brow flower tufts catching 45-deg sunlight
    draw_yellow_bloom(c, 21, 21, lit=5, shd=3, wide=True)
    draw_yellow_bloom(c, 35, 19, lit=5, shd=3)
    draw_yellow_bloom(c, 51, 20, lit=5, shd=3, wide=True)
    draw_yellow_bloom(c, 70, 20, lit=4, shd=3)

    cleanup_confetti_and_selout(c)

    # 9. Grounded 2px opaque foot_shadow under left & right staggered piers ONLY (keeps tunnel opening clean)
    c.foot_shadow(4, 70, 7, h=2, mat="ink", t=0)
    c.foot_shadow(29, 70, 7, h=2, mat="ink", t=0)
    c.foot_shadow(8, 77, 23, h=2, mat="ink", t=0)

    c.foot_shadow(60, 66, 7, h=2, mat="ink", t=0)
    c.foot_shadow(85, 66, 7, h=2, mat="ink", t=0)
    c.foot_shadow(64, 73, 25, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "wf-w03-arch-korok-tunnel": build_korok_tunnel,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
