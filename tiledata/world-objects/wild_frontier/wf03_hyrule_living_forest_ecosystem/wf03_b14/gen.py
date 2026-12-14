#!/usr/bin/env python3
"""wf03_b14 generator: wf-w03-grove-faron-jungle (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = ("wf-w03-grove-faron-jungle",)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if not (w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1)):
                c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas, pts: list[tuple[float, float, int]], mat_lit: str, mat_mid: str, mat_shd: str,
    *, lit_t: int = 5, mid_t: int = 3, shd_t: int = 1, horiz: bool = False,
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                c.P(px, py, mat_lit if frac <= 0.30 else mat_mid if frac <= 0.66 else mat_shd,
                    lit_t if frac <= 0.30 else mid_t if frac <= 0.66 else shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, main_mat: str = "foliage",
    sec_mat: str = "green", accent_mat: str | None = None, top_t: int = 5, mid_t: int = 3,
    shd_t: int = 1, seed: int = 1,
) -> None:
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span >= 2:
            band = (row + ry) // 2
            for x in range(cx - span + (h32(band, 1, seed) % 3) - 1, cx + span + (h32(band, 2, seed) % 3)):
                mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 1)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx, ty = int(round(cx + math.cos(ang) * (rx - 0.5))), int(round(cy + math.sin(ang) * (ry - 0.5)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if not (tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1)):
                    mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "moss", "midori", "teal"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx, ny = (x - cx) / max(1.0, float(rx)), (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        lit = -0.52 * nx - 0.80 * ny + ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat, rmax = (sec_mat, n_sec - 1) if use_sec else (main_mat, n_main - 1)
        t = (shd_t if (ny > 0.52 or lit < -0.45) else max(shd_t, mid_t - 1) if lit < -0.08
             else mid_t if lit < 0.34 else max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, min(rmax, t)))

    fans = (
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat), (-2, -ry + 2, 4, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, mid_t + (1 if top_t >= 5 else 0), main_mat), (1, 1, 4, 2, mid_t, sec_mat),
    )
    for ox, oy, fw, fh, ft, fmat in fans:
        tone = max(1, min(c.ramp_len(fmat) - 1, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if not (dx in (0, fw - 1) and dy == fh - 1) and (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_curved_vine(
    c: MaterialCanvas, pts: list[tuple[int, int]], *, width: int = 2, mat_l: str = "moss",
    mat_r: str = "foliage", lit_t: int = 4, shd_t: int = 1, tuft_at: tuple[int, int] | None = None,
) -> None:
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        dy_tot = max(1, abs(y1 - y0))
        for s in range(dy_tot + 1):
            x, y = int(round(x0 + (x1 - x0) * s / dy_tot)), int(round(y0 + (y1 - y0) * s / dy_tot))
            w = 2 if (width == 3 and idx == len(pts) - 2 and s > dy_tot - 3) else width
            c.P(x, y, mat_l, lit_t if idx == 0 else max(2, lit_t - 1))
            if w == 3:
                c.P(x + 1, y, mat_l, max(2, lit_t - 1))
            c.P(x + w - 1, y, mat_r, shd_t)
    if tuft_at is not None:
        stamp_pad(c, tuft_at[0] - 1, tuft_at[1], 4, 3, mat_l, lit_t)
        c.HL(tuft_at[0], tuft_at[1] + 2, 3, mat_r, shd_t)


def draw_curved_palm_trunk(
    c: MaterialCanvas, pts: list[tuple[float, float, float]], *, ring_period: int = 4,
    ring_phase: int = 0, cast_shadow_y_max: int = 0,
) -> None:
    steps, n_seg = 48, len(pts) - 1
    samples: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        u = (i / steps) * n_seg
        k = min(n_seg - 1, int(u))
        t = u - k
        x0, y0, w0 = pts[k]
        x1, y1, w1 = pts[k + 1]
        samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t))

    trunk_px: dict[tuple[int, int], tuple[float, float]] = {}
    arc, px0, py0 = 0.0, samples[0][0], samples[0][1]
    for sx, sy, hw in samples:
        arc += math.hypot(sx - px0, sy - py0)
        px0, py0, r = sx, sy, max(1.6, hw)
        for py in range(int(math.floor(sy - 1.2)), int(math.ceil(sy + 1.2)) + 1):
            for px in range(int(math.floor(sx - r - 0.5)), int(math.ceil(sx + r + 0.5)) + 1):
                dx, dy = (px + 0.5) - sx, (py + 0.5) - sy
                if abs(dx) <= r and abs(dy) <= 1.15 and ((px, py) not in trunk_px or abs(dy) < 0.65):
                    trunk_px[(px, py)] = (dx / max(1.0, r), arc)

    for (px, py), (nx, s_arc) in trunk_px.items():
        if py <= cast_shadow_y_max:
            mat, tone = "wood", (3 if nx < -0.25 else 2 if nx < 0.35 else 1)
        elif int(round(s_arc + ring_phase)) % ring_period == 0:
            mat, tone = ("cedar" if nx < -0.35 else "wood"), (3 if nx < 0.30 else 1)
        elif nx < -0.58:
            mat, tone = "cedar", 4
        elif nx < -0.15:
            mat, tone = "cedar", 5 if (int(s_arc) // 2) % 2 == 0 else 4
        elif nx < 0.32:
            mat, tone = "cedar", 3
        else:
            mat, tone = "wood", (2 if nx < 0.68 else 1)
        c.P(px, py, mat, tone)


def draw_frond_lobe(
    c: MaterialCanvas, hx: float, hy: float, tx: float, ty: float, *, arch_lift: float,
    width_mid: float, droop_pinnae: int = 3, lit_bias: int = 0, is_back: bool = False,
    main_mat: str = "foliage", shd_mat: str = "green",
) -> None:
    steps = 16
    spine = [
        (hx + (tx - hx) * (i / steps),
         hy + (ty - hy) * (i / steps) - 4.0 * arch_lift * (i / steps) * (1.0 - i / steps),
         max(1.4, width_mid * math.sin(math.pi * min(1.0, 0.14 + 0.86 * (i / steps)))))
        for i in range(steps + 1)
    ]
    vx, vy = tx - hx, ty - hy
    vlen = max(1.0, math.hypot(vx, vy))
    nx_p, ny_p = -vy / vlen, vx / vlen
    if nx_p * (-0.7) + ny_p * (-0.7) < 0:
        nx_p, ny_p = -nx_p, -ny_p

    rmax, smax = c.ramp_len(main_mat) - 1, c.ramp_len(shd_mat) - 1
    if droop_pinnae > 0:
        for idx in range(2, steps, 3):
            t, (sx, sy, hw) = idx / steps, spine[idx]
            px, py = int(round(sx - nx_p * (hw * 0.55))), int(round(sy + max(1.1, hw * 0.52)))
            drop = max(2, min(4, int(round(droop_pinnae * (0.65 + 0.5 * math.sin(math.pi * t))))))
            wt = 3 if idx < steps - 3 else 2
            c.R(px, py, wt, drop, shd_mat, min(smax, 1 if is_back else max(1, 2 + lit_bias)))
            c.HL(px, py + drop - 1, wt, shd_mat, 0 if is_back else 1)

    blade_px: dict[tuple[int, int], tuple[float, float]] = {}
    for idx, (sx, sy, hw) in enumerate(spine):
        t, rx = idx / steps, int(math.ceil(hw + 1))
        for dy in range(-rx, rx + 1):
            for dx in range(-rx, rx + 1):
                along, across = (dx * vx + dy * vy) / vlen, dx * nx_p + dy * ny_p
                if abs(along) <= 1.35 and -hw * 0.95 <= across <= hw * 0.85:
                    px, py = int(round(sx)) + dx, int(round(sy)) + dy
                    if (px, py) not in blade_px or across > blade_px[(px, py)][0]:
                        blade_px[(px, py)] = (across / max(1.0, hw), t)

    for (px, py), (na, t) in blade_px.items():
        if is_back:
            mat = main_mat if na > -0.22 else shd_mat
            tone = min(rmax, (4 if (na > 0.28 and t < 0.78) else 3) + max(0, lit_bias)) if na > -0.22 else (min(smax, 2) if na > -0.68 else 1)
        elif -0.16 <= na <= 0.24 and 0.08 <= t <= 0.84:
            mat, tone = main_mat, min(rmax, 6 if (t < 0.54 and lit_bias >= 0) else 5 + max(0, lit_bias))
        elif na > 0.24:
            mat, tone = main_mat, min(rmax, 5 if (t < 0.65 and lit_bias >= 0) else 4)
        elif na > -0.45:
            mat, tone = main_mat, min(rmax, max(2, 3 + lit_bias))
        else:
            mat, tone = shd_mat, min(smax, max(1, 2 + min(0, lit_bias)))
        c.P(px, py, mat, tone)

    if not is_back and lit_bias >= 0:
        for idx in (4, 8):
            sx, sy, hw = spine[idx]
            c.R(int(round(sx + nx_p * (hw * 0.22))), int(round(sy + ny_p * (hw * 0.22))), 3, 2, main_mat, min(rmax, 6 if idx == 4 else 5))


def draw_palm_crown(c: MaterialCanvas, hx: int, hy: int, *, scale: float = 0.88) -> None:
    s = scale
    c.R(hx - int(6 * s), hy - int(3 * s), int(12 * s), int(6 * s), "green", 1)
    specs = (
        (-1, -1, -12, -8, 3.2, 3.0, 2, 1, True), (0, -2, 2, -10, 2.4, 3.2, 2, 1, True),
        (1, -1, 12, -7, 3.1, 3.0, 2, 0, True), (-1, 0, -15, 2, 4.4, 3.5, 3, 1, False),
        (1, 0, 14, 3, 4.2, 3.4, 3, -1, False), (-1, 1, -11, 9, 3.0, 3.1, 3, 0, False),
        (2, 1, 11, 10, 2.9, 3.0, 3, -1, False), (0, -1, -6, -5, 2.5, 3.3, 2, 1, False),
        (1, 0, 7, 4, 2.5, 2.9, 2, 0, False),
    )
    for ox, oy, dx, dy, lift, wm, dp, lb, bk in specs:
        draw_frond_lobe(c, hx + ox, hy + oy, hx + round(dx * s), hy + round(dy * s),
                        arch_lift=lift * s, width_mid=wm * s, droop_pinnae=dp, lit_bias=lb, is_back=bk)
    for ox, oy in ((-4, 2), (0, 3), (3, 1)):
        nx, ny = hx + ox, hy + oy
        stamp_pad(c, nx, ny, 4, 4, "wood", 3)
        c.HL(nx + 1, ny + 3, 2, "darkwood", 1)
        c.R(nx + 1, ny, 2, 2, "cedar", 4)
        c.P(nx + 1, ny + 1, "cedar", 5)
    stamp_pad(c, hx - 2, hy - 2, 5, 3, "foliage", 5)
    c.HL(hx - 1, hy - 2, 3, "foliage", 6)


def draw_giant_fern_rosette(
    c: MaterialCanvas, cx: int, cy: int, *, scale: float = 1.0, main_mat: str = "foliage",
    shd_mat: str = "green", lit_shift: int = 0, bloom_mat: str | None = None,
) -> None:
    s = scale
    stamp_pad(c, cx - round(6 * s), cy - round(3 * s), round(12 * s), round(6 * s), shd_mat, 1)
    specs = (
        (-1, -1, -11, -7, 2.4, 2.7, 0, 0 + lit_shift, True), (1, -1, 10, -6, 2.3, 2.7, 0, -1 + lit_shift, True),
        (0, -2, -1, -9, 1.8, 2.8, 0, 1 + lit_shift, True), (-1, 0, -13, 1, 3.2, 3.1, 2, 1 + lit_shift, False),
        (1, 0, 13, 2, 3.0, 3.0, 2, 0 + lit_shift, False), (-1, 1, -8, 5, 2.0, 2.9, 0, 1 + lit_shift, False),
        (1, 1, 8, 5, 1.9, 2.8, 0, 0 + lit_shift, False),
    )
    for ox, oy, dx, dy, lift, wm, dp, lb, bk in specs:
        draw_frond_lobe(c, cx + ox, cy + oy, cx + round(dx * s), cy + round(dy * s), arch_lift=lift * s,
                        width_mid=wm * s, droop_pinnae=dp, lit_bias=lb, is_back=bk, main_mat=main_mat, shd_mat=shd_mat)
    stamp_pad(c, cx - 2, cy - 2, 4, 3, "moss", 4)
    c.R(cx - 1, cy - 2, 2, 2, "moss", 5)
    if bloom_mat is not None:
        stamp_pad(c, cx + 2, cy - 3, 3, 3, bloom_mat, 4)
        c.R(cx + 2, cy - 3, 2, 2, "yellow", 5)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [snap[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "midori", "teal"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e, dn_e = (y == 0 or snap[y - 1][x] is None), (y == c.h - 1 or snap[y + 1][x] is None)
            lf_e, rt_e = (x == 0 or snap[y][x - 1] is None), (x == c.w - 1 or snap[y][x + 1] is None)
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.72 and y < c.h * 0.48) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            elif dn_e:
                c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, 1))
            elif lf_e and not up_e:
                c.P(x, y, mat, min(tone, 2))


def paint_kapok_trunk(c: MaterialCanvas, cx: int, y_top: int, y_bot: int, half_w: int, *, shaded: bool = False) -> None:
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        tf = max(0.0, (y - (y_top + span_y * 0.32)) / max(1.0, span_y * 0.68))
        xl, xr = int(round(cx - half_w - 4 * tf)), int(round(cx + half_w + 4 * tf))
        w = max(4, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx, plate = (x - xl) / max(1, w - 1), (y // 5 + x // 3) % 3
            if fx < 0.24:
                c.P(x, y, "wood" if shaded else ("cedar" if plate == 0 else "wood"),
                    (4 if fx < 0.14 else 3) if shaded else (5 if fx < 0.14 else 4))
            elif fx < 0.54:
                c.P(x, y, "wood", (3 if plate == 1 else 2) if shaded else (4 if plate == 1 else 3))
            elif fx < 0.78:
                c.P(x, y, "wood", 1 if shaded else 2)
            else:
                c.P(x, y, "darkwood", 0 if shaded else 1)


def build_faron_jungle_grove(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(96, 80, ramps)

    # 1. Rear-Right Secondary Kapok Tree (staggered deeper base y=69)
    sculpt_tuft_lobe(c, 49, 36, 12, 8, main_mat="midori", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 78, 32, 10, 7, main_mat="green", sec_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=102)
    thick_limb(c, [(61, 41, 5), (53, 33, 4), (47, 29, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(67, 41, 5), (76, 34, 4), (83, 30, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0, horiz=True)
    paint_kapok_trunk(c, 64, 35, 69, 5, shaded=True)
    c.R(57, 62, 6, 8, "darkwood", 0)
    c.R(66, 62, 6, 8, "darkwood", 0)
    thick_limb(c, [(61, 52, 5), (56, 61, 5), (52, 69, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(65, 53, 4), (64, 62, 4), (64, 70, 5)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(68, 53, 5), (73, 62, 4), (77, 69, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    stamp_pad(c, 61, 46, 4, 3, "moss", 3)
    draw_curved_vine(c, [(56, 34), (57, 44), (56, 54)], width=2, mat_l="moss", mat_r="green", lit_t=4, tuft_at=(56, 43))
    draw_curved_vine(c, [(85, 31), (86, 40), (85, 48)], width=2, mat_l="moss", mat_r="midori", lit_t=3, tuft_at=(85, 39))

    sculpt_tuft_lobe(c, 52, 27, 11, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 79, 28, 10, 6, main_mat="midori", sec_mat="green", top_t=4, mid_t=2, shd_t=0, seed=112)
    sculpt_tuft_lobe(c, 65, 28, 11, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 57, 19, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=114)
    sculpt_tuft_lobe(c, 74, 20, 10, 6, main_mat="green", sec_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 65, 12, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=116)

    # 2. Grounded Left Understory Fan-Palm Stem & 3/4 Mossy Stone Outcropping (42% top plane)
    thick_limb(c, [(19, 61, 4), (18, 56, 4), (17, 51, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    draw_frond_lobe(c, 17, 51, 5, 44, arch_lift=2.8, width_mid=3.0, droop_pinnae=2, lit_bias=1, main_mat="foliage", shd_mat="green")
    draw_frond_lobe(c, 17, 52, 4, 52, arch_lift=3.2, width_mid=3.2, droop_pinnae=3, lit_bias=1, main_mat="foliage", shd_mat="green")
    draw_frond_lobe(c, 18, 52, 11, 58, arch_lift=2.0, width_mid=2.8, droop_pinnae=2, lit_bias=0, main_mat="green", shd_mat="foliage")

    c.box3(5, 58, 16, 6, 8, "flagstone", tt=4, ft=2, seed=55)
    c.P(5, 58, None)
    c.P(20, 58, None)
    c.F(6, 59, 14, 4, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "flagstone", 4, s=33, scale=3, amt=0.30))
    c.HL(6, 63, 14, "stone", 5)
    c.HL(5, 64, 15, "flagstone", 1)
    stamp_pad(c, 6, 58, 7, 4, "moss", 4)
    stamp_pad(c, 7, 58, 4, 2, "moss", 5)

    # 3. Towering Patriarch Faron Kapok Tree (cx=32, base y=75 staggered forward)
    sculpt_tuft_lobe(c, 16, 33, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=121)
    sculpt_tuft_lobe(c, 45, 34, 11, 7, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=122)
    thick_limb(c, [(26, 52, 5), (19, 59, 5), (14, 63, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 53, 5), (45, 63, 5), (51, 71, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(28, 41, 6), (18, 33, 5), (10, 28, 4)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(36, 41, 6), (45, 34, 5), (52, 29, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    paint_kapok_trunk(c, 32, 35, 75, 6, shaded=False)
    c.R(31, 43, 2, 16, "wood", 1)
    c.R(35, 41, 2, 20, "darkwood", 1)
    c.R(21, 66, 7, 10, "darkwood", 0)
    c.R(36, 66, 7, 10, "darkwood", 0)

    thick_limb(c, [(27, 53, 6), (22, 64, 6), (18, 73, 5), (16, 75, 5)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 55, 5), (31, 66, 5), (30, 75, 6)], "wood", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 54, 6), (41, 64, 5), (45, 72, 5), (47, 74, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    stamp_pad(c, 26, 44, 5, 4, "moss", 3)
    stamp_pad(c, 27, 43, 3, 2, "moss", 4)
    stamp_pad(c, 29, 62, 4, 3, "moss", 3)
    stamp_pad(c, 22, 72, 6, 4, "foliage", 2)
    stamp_pad(c, 23, 72, 4, 2, "moss", 3)
    stamp_pad(c, 36, 72, 6, 4, "green", 1)

    draw_curved_vine(c, [(7, 31), (8, 40), (7, 48)], width=2, mat_l="moss", mat_r="foliage", lit_t=5, tuft_at=(7, 39))
    draw_curved_vine(c, [(15, 34), (16, 41), (15, 47)], width=3, mat_l="foliage", mat_r="green", lit_t=4, tuft_at=(15, 40))
    draw_curved_vine(c, [(45, 35), (46, 46), (45, 56)], width=3, mat_l="moss", mat_r="foliage", lit_t=4, tuft_at=(45, 45))

    sculpt_tuft_lobe(c, 12, 27, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=201)
    sculpt_tuft_lobe(c, 50, 29, 10, 7, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=202)
    sculpt_tuft_lobe(c, 31, 31, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=203)
    sculpt_tuft_lobe(c, 17, 18, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=204)
    sculpt_tuft_lobe(c, 45, 20, 11, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=205)
    sculpt_tuft_lobe(c, 31, 20, 12, 7, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=206)
    sculpt_tuft_lobe(c, 21, 10, 10, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=207)
    sculpt_tuft_lobe(c, 40, 11, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=208)
    sculpt_tuft_lobe(c, 30, 6, 10, 5, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=209)

    # 4. Foreground-Right Leaning Ringed Jungle Palm (base (71, 74) -> hub (78, 38))
    stamp_pad(c, 67, 71, 11, 4, "soil", 3)
    c.HL(68, 71, 7, "cedar", 4)
    draw_curved_palm_trunk(
        c, [(71.5, 74.0, 3.3), (72.8, 65.0, 2.8), (74.8, 56.0, 2.5), (76.8, 47.0, 2.2), (78.0, 38.5, 2.0)],
        ring_period=4, ring_phase=1, cast_shadow_y_max=43,
    )
    draw_palm_crown(c, 78, 38, scale=0.88)

    # 5. Three Giant Broad Fern Rosettes & Warm Faron Understory Blooms
    draw_giant_fern_rosette(c, 15, 71, scale=0.84, main_mat="foliage", shd_mat="green")
    draw_giant_fern_rosette(c, 53, 71, scale=1.06, main_mat="foliage", shd_mat="green", bloom_mat="orange")
    draw_giant_fern_rosette(c, 82, 72, scale=0.84, main_mat="foliage", shd_mat="green", lit_shift=-1, bloom_mat="yellow")

    cleanup_confetti_and_selout(c)

    # 6. Grounded 2px Opaque Contact Shadow
    c.foot_shadow(5, 74, 18, h=2, mat="ink", t=0)
    c.foot_shadow(16, 76, 34, h=2, mat="ink", t=0)
    c.foot_shadow(44, 76, 20, h=2, mat="ink", t=0)
    c.foot_shadow(67, 75, 24, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {"wf-w03-grove-faron-jungle": build_faron_jungle_grove}
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
