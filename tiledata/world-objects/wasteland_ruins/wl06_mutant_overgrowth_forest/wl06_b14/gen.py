#!/usr/bin/env python3
"""WL06 Micro-Batch 14 generator (wasteland_ruins mutant overgrowth forest).

Generates 4 sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - wl-w06-fungi-amber-giant  (32x32, 2x2 tiles, formClass=A, decal=False)
  - wl-w06-fungi-rad-ring     (48x48, 3x3 tiles, formClass=C, decal=True)
  - wl-w06-fungi-rust-coral   (32x32, 2x2 tiles, formClass=B, decal=False)
  - wl-w06-fungi-puff-cluster (32x16, 2x1 tiles, formClass=B, decal=False)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b14/pieces"


def paint_clay_mass(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 4, 5),
    seed: int = 1,
    open_sunlit_rim: bool = True,
) -> None:
    """Sculpt overlapping multi-lobed 3D clay volumes lit from 45-deg top-left with sel-out."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    all_cx = sum(lb[0] for lb in lobes) / max(1, len(lobes))
    all_cy = sum(lb[1] for lb in lobes) / max(1, len(lobes))
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                wob = ((h32(x // 3, y // 3, seed + k * 13) % 100) / 100.0 - 0.5) * 0.22
                d = dx * dx + dy * dy + wob
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, max(0.0, d))

    t_deep, t_shd, t_mid, t_lit, t_hi = tones
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, d)))
        gx, gy = (x - all_cx) / 14.0, (y - all_cy) / 14.0
        lit = (-0.64 * dx - 0.77 * dy) * 0.62 + (-0.45 * gx - 0.55 * gy) * 0.38 + nz * 0.28
        cl = ((h32(x // 3, y // 2, seed + 71 + k * 7) % 100) / 100.0 - 0.5) * 0.40
        v = lit + cl
        t = t_hi if v > 0.58 else (t_lit if v > 0.18 else (t_mid if v > -0.18 else (t_shd if v > -0.50 else t_deep)))
        c.P(x, y, mat, t)

    for (x, y), (k, dx, dy, _d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and (dy > 0.14 or dx > 0.22):
                g = c.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    c.P(x + ox, y + oy, mat, max(t_deep, g[1] - 2))

    for (x, y) in pts:
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        sun_side = (x - all_cx) + (y - all_cy) < -0.6 and not dn_out
        if dn_out or (rt_out and not up_out):
            c.P(x, y, mat, t_deep if dn_out else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            c.P(x, y, mat, t_shd)
        elif sun_side:
            g = c.get(x, y)
            if g is not None:
                c.P(x, y, mat, max(t_mid, min(t_hi, g[1])))


def paint_thick_stalk(
    c: MaterialCanvas,
    x0: float,
    y_top: int,
    y_bot: int,
    w_top: float,
    w_bot: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    lean: float = 0.0,
) -> None:
    """Paint a chunky (>=3-7px) bulbous 3/4 mushroom stalk with lit left and shaded right."""
    t_deep, t_shd, t_mid, t_lit = tones
    h = max(1, y_bot - y_top)
    for dy in range(h + 1):
        v = dy / float(h)
        half_w = 0.5 * (w_top + (w_bot - w_top) * v) + math.sin(v * math.pi) * 0.85
        cx = x0 + lean * v
        lx, rx = int(round(cx - half_w)), int(round(cx + half_w))
        span = max(2, rx - lx + 1)
        for i in range(span):
            if dy == h and i in (0, span - 1):
                continue
            u = i / float(max(1, span - 1))
            t = (t_deep if u > 0.45 else t_shd) if dy <= 1 else (
                t_lit if u < 0.28 else (t_mid if u < 0.65 else (t_shd if u < 0.86 else t_deep))
            )
            c.P(lx + i, y_top + dy, mat, t)


def paint_thick_arc(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    w_start: float,
    w_end: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
) -> None:
    """Paint a chunky (>=3-5px) branching coral/fungal tuber lit from 45-deg top-left."""
    t_deep, t_shd, t_mid, t_lit = tones
    n_seg = max(1, len(pts) - 1)
    for idx in range(n_seg):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / float(steps)
            prog = (idx + u) / float(n_seg)
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            r = max(1.35, 0.5 * (w_start + (w_end - w_start) * prog))
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    d2 = dx * dx + dy * dy
                    if d2 <= r * r:
                        bias = (-0.65 * dx - 0.75 * dy) / max(1.0, r)
                        t = t_deep if (d2 >= (r - 0.75) ** 2 and (dx > 0.3 or dy > 0.4)) else (
                            t_lit if bias > 0.32 else (t_mid if bias > -0.22 else t_shd)
                        )
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def draw_rock_slab_34(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, mat: str = "stone", *, seed: int = 1
) -> None:
    """Sculpt an irregular 3/4 rubble slab with ~40% top plane, front bevel, and fissure."""
    total_h = top_h + front_h
    for j in range(total_h):
        in_top = j < top_h
        in_l = 2 if j in (0, total_h - 1) else (1 if j in (1, total_h - 2) else 0)
        in_r = 2 if j in (0, 1) else (1 if j in (2, total_h - 1) else 0)
        for i in range(in_l, max(in_l, w - in_r)):
            px, py = x + i, y + j
            if in_top:
                _, t = tex_cluster(px, py, mat, 4, s=seed, scale=3, amt=0.34)
                t = 5 if (j == top_h - 1 and in_l < i < w - in_r - 1) else (3 if (j == 0 and i > w // 2) else t)
            else:
                fj = j - top_h
                base_f = 2 if i < w * 0.58 else 1
                _, t = tex_cluster(px, py, mat, base_f, s=seed + 17, scale=3, amt=0.32)
                t = max(1, t - 1) if fj == 0 else (max(0, base_f - 1) if fj >= front_h - 1 else t)
                if i == in_l and fj < front_h - 1:
                    t = 3
            c.P(px, py, mat, max(0, min(c.ramp_len(mat) - 1, t)))
    if front_h >= 3 and w >= 8:
        c.R(x + w // 2 + (1 if seed % 2 else -1), y + top_h + 1, 2, front_h - 1, mat, 0)


def paint_wart_spot(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str = "yellow", hi: int = 5, shd: int = 3) -> None:
    c.R(x, y, w, h, mat, hi)
    if w >= 2 and h >= 2:
        c.P(x + w - 1, y + h - 1, mat, shd)


def gen_fungi_amber_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fungi-amber-giant (32x32): Three chunky 3/4 bulbous amber-orange & cream mushrooms on mossy rubble."""
    c = MaterialCanvas(32, 32, ramps)
    draw_rock_slab_34(c, 2, 21, 16, 4, 4, "stone", seed=11)
    draw_rock_slab_34(c, 15, 22, 15, 3, 4, "concrete", seed=23)
    paint_clay_mass(
        c,
        [(6.5, 22.0, 4.2, 2.4), (11.5, 23.5, 4.5, 2.3), (18.5, 23.0, 4.0, 2.2), (25.0, 24.5, 3.6, 2.0), (14.5, 26.5, 4.8, 2.0)],
        "moss",
        tones=(0, 1, 2, 3, 4),
        seed=31,
    )

    # 1) Back-right medium bulbous mushroom
    paint_thick_stalk(c, 21.5, 13, 22, 3.6, 4.4, "yellow", tones=(1, 2, 4, 5), lean=0.8)
    c.HL(20, 14, 5, "orange", 1)
    paint_clay_mass(
        c,
        [(20.5, 10.5, 4.8, 3.6), (24.0, 11.2, 4.6, 3.5), (22.0, 8.8, 4.2, 3.0), (18.5, 12.0, 3.4, 2.5), (26.0, 12.2, 3.2, 2.4)],
        "aka",
        tones=(2, 3, 5, 6, 7),
        seed=42,
    )
    paint_wart_spot(c, 20, 8, 2, 2, "yellow", 5, 3)
    paint_wart_spot(c, 24, 10, 2, 2, "yellow", 4, 3)

    # 2) Dominant center-left giant amber-orange mutant mushroom
    paint_thick_stalk(c, 11.5, 12, 25, 5.2, 6.4, "yellow", tones=(1, 2, 4, 5), lean=-0.5)
    c.R(8, 13, 7, 2, "orange", 1)
    c.VL(10, 15, 8, "yellow", 5)
    c.VL(13, 15, 9, "yellow", 2)
    giant_lobes = [(8.0, 8.2, 5.8, 4.4), (14.5, 8.6, 5.8, 4.5), (11.2, 5.6, 5.6, 3.8), (5.5, 10.5, 4.2, 3.0), (17.2, 10.8, 4.4, 3.0), (11.5, 10.5, 6.2, 3.6)]
    paint_clay_mass(c, giant_lobes, "red", tones=(1, 2, 3, 4, 5), seed=57)
    # Golden-amber top-left sunlit dome lobes blending warmly over burnt-orange body
    paint_clay_mass(c, [(8.8, 6.4, 4.8, 3.2), (12.8, 6.2, 4.4, 3.0), (6.5, 8.4, 3.6, 2.6)], "cha", tones=(3, 4, 5, 6, 7), seed=63)
    paint_wart_spot(c, 6, 7, 3, 2, "yellow", 5, 3)
    paint_wart_spot(c, 12, 5, 2, 2, "yellow", 5, 4)
    paint_wart_spot(c, 15, 8, 3, 2, "yellow", 4, 3)
    paint_wart_spot(c, 9, 10, 2, 2, "yellow", 4, 2)

    # 3) Foreground lower-right plump amber mushroom
    paint_thick_stalk(c, 22.0, 20, 27, 3.4, 4.2, "yellow", tones=(1, 2, 4, 5), lean=0.4)
    paint_clay_mass(
        c,
        [(20.5, 18.2, 4.0, 2.8), (23.8, 18.6, 4.0, 2.8), (22.0, 16.8, 3.6, 2.5), (18.8, 19.5, 2.8, 2.1), (25.4, 19.6, 2.8, 2.1)],
        "red",
        tones=(1, 2, 3, 4, 5),
        seed=79,
    )
    c.R(20, 16, 3, 2, "cha", 7)
    paint_wart_spot(c, 23, 17, 2, 2, "yellow", 5, 3)

    c.foot_shadow(3, 28, 26, h=2, mat="ink", t=0)
    c.foot_shadow(8, 27, 18, h=2, mat="ink", t=0)
    return c


def gen_fungi_rad_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fungi-rad-ring (48x48, decal=True): Walkable 3/4 ring of pale lime-green & cream mushrooms circling scorched earth."""
    c = MaterialCanvas(48, 48, ramps)

    # Irregular multi-lobed 3/4 scorched earth patch (decal=True -> NO foot_shadow)
    soil_lobes = [(24.0, 24.5, 16.5, 11.2), (14.0, 21.0, 8.5, 6.5), (34.0, 21.5, 8.5, 6.5), (15.5, 29.5, 9.0, 6.2), (32.5, 29.0, 9.0, 6.2), (24.0, 15.5, 9.5, 5.2), (24.0, 33.5, 10.0, 5.2)]
    paint_clay_mass(c, soil_lobes, "soil", tones=(0, 1, 2, 3, 3), seed=101)
    paint_clay_mass(c, [(24.0, 24.8, 11.2, 7.2), (18.5, 23.5, 6.5, 4.6), (29.5, 24.0, 6.5, 4.6), (23.5, 27.5, 7.5, 4.4), (24.5, 21.5, 7.0, 4.2)], "asphalt", tones=(0, 1, 1, 2, 3), seed=113)
    paint_thick_arc(c, [(17, 24), (23, 25), (30, 23)], 2.2, 2.0, "darkwood", tones=(0, 0, 1, 2))
    paint_thick_arc(c, [(23, 21), (24, 25), (26, 29)], 2.0, 1.8, "darkwood", tones=(0, 0, 1, 2))
    paint_clay_mass(c, [(16.5, 22.5, 2.4, 1.6), (30.5, 21.5, 2.3, 1.6), (21.0, 29.5, 2.6, 1.6), (28.5, 28.5, 2.2, 1.5)], "midori", tones=(1, 2, 3, 4, 5), seed=127)

    stations = [
        (24, 11, 0.82, "midori", (1, 3, 5, 6, 7), True),
        (14, 13, 0.86, "green", (1, 2, 3, 4, 5), False),
        (34, 13, 0.86, "lawn", (1, 2, 3, 4, 5), True),
        (7, 20, 0.95, "midori", (1, 3, 5, 6, 7), True),
        (40, 20, 0.95, "green", (1, 2, 3, 4, 5), False),
        (8, 30, 1.02, "lawn", (1, 2, 3, 4, 5), True),
        (39, 29, 1.02, "midori", (1, 3, 5, 6, 7), True),
        (16, 37, 1.08, "green", (1, 2, 3, 4, 5), True),
        (31, 37, 1.08, "midori", (1, 3, 5, 6, 7), False),
    ]
    for idx, (cx, cy, sc, mat, tones, has_bud) in enumerate(stations):
        st_h = max(3, int(round(4.0 * sc)))
        paint_thick_stalk(c, float(cx), cy, cy + st_h, 2.8 * sc, 3.4 * sc, "yellow", tones=(1, 2, 4, 5))
        rx, ry = 4.2 * sc, 2.9 * sc
        paint_clay_mass(
            c,
            [
                (cx - 1.4 * sc, cy - 0.8 * sc, rx * 0.82, ry * 0.85),
                (cx + 1.5 * sc, cy - 0.5 * sc, rx * 0.82, ry * 0.85),
                (cx, cy - 1.8 * sc, rx * 0.78, ry * 0.78),
                (cx - 2.3 * sc, cy + 0.3 * sc, rx * 0.62, ry * 0.65),
                (cx + 2.3 * sc, cy + 0.4 * sc, rx * 0.62, ry * 0.65),
            ],
            mat,
            tones=tones,
            seed=140 + idx * 9,
        )
        wx = int(cx - 2 + (idx % 3))
        wy = int(cy - 2 + (idx % 2))
        paint_wart_spot(c, wx, wy, 2, 2 if idx % 2 == 0 else 1, "yellow", 5, 3)
        if has_bud:
            bx, by = cx + (4 if cx < 24 else -5), cy + 2
            c.R(bx, by + 1, 2, 2, "yellow", 4)
            bmat = "green" if mat != "green" else "midori"
            paint_clay_mass(
                c,
                [(bx + 0.8, by, 2.4, 1.8), (bx + 2.0, by + 0.3, 2.1, 1.6), (bx + 1.2, by - 0.7, 2.0, 1.5)],
                bmat,
                tones=(1, 2, 3, 4, 5) if bmat == "green" else (2, 3, 5, 6, 7),
                seed=200 + idx,
            )
    return c


def paint_coral_club_34(
    c: MaterialCanvas, cx: int, cy: int, rx: float, ry: float, mat: str, tones: tuple[int, int, int, int, int], seed: int
) -> None:
    """Paint a swollen 3/4 multi-lobed coral-fungus crown tip with bright top-left bevel."""
    paint_clay_mass(
        c,
        [(cx - 1.1, cy - 0.2, rx, ry), (cx + 1.1, cy + 0.3, rx * 0.9, ry * 0.9), (cx - 0.2, cy - 1.1, rx * 0.82, ry * 0.82)],
        mat,
        tones=tones,
        seed=seed,
    )
    c.R(cx - 2, cy - 2, 2, 2, mat, tones[4])


def gen_fungi_rust_coral(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fungi-rust-coral (32x32): Chunky 3/4 branching coral-pink & orange fungal tubers emerging from cracked stone."""
    c = MaterialCanvas(32, 32, ramps)

    # Split 3/4 cracked wasteland stone slabs at base (sealed joint so zero interior holes)
    c.R(12, 20, 8, 8, "stone", 1)
    draw_rock_slab_34(c, 2, 20, 14, 4, 5, "stone", seed=211)
    draw_rock_slab_34(c, 16, 21, 14, 3, 5, "pavement", seed=223)
    c.R(13, 20, 5, 8, "soil", 0)
    c.R(14, 21, 3, 7, "stone", 0)
    paint_clay_mass(c, [(5.5, 22.5, 3.2, 1.9), (26.0, 23.5, 3.0, 1.8)], "moss", tones=(1, 1, 2, 3, 4), seed=229)

    # Dense back-core fungal mass sealing inter-branch pinholes while giving deep 3D shadow
    paint_clay_mass(c, [(15.5, 16.2, 7.2, 5.8), (11.8, 13.0, 4.8, 4.4), (19.6, 13.5, 4.8, 4.4), (15.5, 10.8, 5.0, 4.2)], "brick", tones=(0, 1, 2, 3, 4), seed=231)

    # Back tier coral branches (dusty brick-rose & coral-pink)
    paint_thick_arc(c, [(15, 21), (11, 14), (7, 7)], 4.4, 3.4, "brick", tones=(1, 2, 4, 5))
    paint_coral_club_34(c, 7, 7, 2.8, 2.2, "pink", (1, 2, 3, 4, 5), 233)
    paint_thick_arc(c, [(17, 21), (21, 14), (25, 8)], 4.4, 3.4, "pink", tones=(1, 2, 3, 4))
    paint_coral_club_34(c, 25, 8, 2.8, 2.2, "pink", (1, 2, 3, 4, 5), 239)
    paint_thick_arc(c, [(16, 19), (16, 11), (15, 5)], 4.8, 3.6, "red", tones=(1, 2, 3, 4))
    paint_coral_club_34(c, 15, 5, 3.1, 2.4, "aka", (2, 3, 5, 6, 7), 241)

    # Swollen central fungal tuber core erupting out of the stone breach
    paint_clay_mass(
        c,
        [(13.0, 19.5, 4.6, 3.4), (18.0, 19.8, 4.6, 3.4), (15.5, 17.0, 4.8, 3.4), (10.5, 17.8, 3.6, 2.8), (20.8, 18.2, 3.6, 2.8)],
        "red",
        tones=(1, 2, 3, 4, 5),
        seed=251,
    )

    # Foreground left & right chunky coral-pink and bright rust-orange bifurcated tubers
    paint_thick_arc(c, [(13, 19), (8, 15), (5, 12)], 4.2, 3.4, "pink", tones=(1, 2, 4, 5))
    paint_coral_club_34(c, 5, 12, 2.8, 2.2, "pink", (1, 2, 3, 4, 5), 257)
    paint_thick_arc(c, [(14, 18), (11, 12), (11, 7)], 4.6, 3.5, "aka", tones=(2, 3, 5, 7))
    paint_coral_club_34(c, 11, 7, 3.0, 2.3, "aka", (2, 4, 5, 6, 7), 263)
    paint_thick_arc(c, [(17, 18), (20, 12), (20, 6)], 4.6, 3.5, "pink", tones=(1, 2, 4, 5))
    paint_coral_club_34(c, 20, 6, 3.0, 2.3, "pink", (1, 2, 3, 4, 5), 269)
    paint_thick_arc(c, [(18, 19), (23, 16), (27, 13)], 4.2, 3.4, "red", tones=(1, 2, 4, 5))
    paint_coral_club_34(c, 27, 13, 2.8, 2.2, "aka", (2, 3, 5, 6, 7), 277)

    c.foot_shadow(3, 28, 26, h=2, mat="ink", t=0)
    c.foot_shadow(7, 29, 18, h=2, mat="ink", t=0)
    return c


def gen_fungi_puff_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fungi-puff-cluster (32x16): Pair of 3/4 swollen olive-yellow spore sacs on dark soil."""
    c = MaterialCanvas(32, 16, ramps)
    paint_clay_mass(c, [(9.5, 11.8, 7.2, 2.6), (16.5, 12.0, 6.8, 2.5), (23.0, 11.8, 6.5, 2.6), (5.5, 12.2, 4.0, 2.0), (27.0, 12.2, 3.6, 2.0)], "soil", tones=(0, 0, 1, 2, 3), seed=307)
    c.R(13, 12, 3, 2, "moss", 3)
    c.R(26, 11, 3, 2, "moss", 2)

    # Right secondary swollen olive-yellow spore sac (olive skirt + warm olive-yellow dome)
    paint_clay_mass(c, [(21.0, 9.4, 4.6, 2.8), (24.4, 9.6, 4.2, 2.8)], "lawn", tones=(0, 1, 2, 3, 4), seed=311)
    paint_clay_mass(c, [(21.0, 7.6, 4.4, 3.6), (24.0, 8.0, 4.0, 3.4), (22.2, 5.4, 4.0, 2.8)], "cha", tones=(2, 3, 5, 6, 7), seed=313)
    c.HL(22, 4, 2, "cha", 2)
    c.HL(21, 3, 2, "yellow", 5)
    paint_wart_spot(c, 24, 7, 2, 2, "lawn", 4, 2)

    # Left primary swollen olive-yellow puffball sac
    paint_clay_mass(c, [(8.6, 9.4, 5.2, 3.0), (13.6, 9.6, 5.0, 3.0)], "lawn", tones=(0, 1, 2, 3, 4), seed=329)
    left_sac = [(9.2, 6.6, 5.0, 4.0), (13.2, 7.0, 4.8, 4.0), (11.0, 4.2, 4.6, 3.0), (7.0, 8.2, 3.6, 2.6), (14.8, 8.4, 3.6, 2.6)]
    paint_clay_mass(c, left_sac, "yellow", tones=(0, 1, 2, 3, 4), seed=331)
    c.VL(17, 6, 6, "lawn", 0)
    c.VL(16, 8, 4, "midori", 1)
    c.HL(10, 3, 2, "yellow", 1)
    c.HL(9, 2, 3, "yellow", 5)
    paint_wart_spot(c, 7, 5, 2, 2, "yellow", 5, 3)
    paint_wart_spot(c, 13, 7, 2, 2, "lawn", 4, 2)

    # Small juvenile side bud at lower-left base
    paint_clay_mass(c, [(4.8, 10.5, 2.2, 1.8), (6.0, 10.8, 2.0, 1.6)], "lawn", tones=(1, 2, 3, 4, 5), seed=349)
    c.P(4, 9, "yellow", 4)
    c.foot_shadow(3, 13, 26, h=2, mat="ink", t=0)
    c.foot_shadow(5, 14, 22, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wl-w06-fungi-amber-giant.png": gen_fungi_amber_giant,
        "wl-w06-fungi-rad-ring.png": gen_fungi_rad_ring,
        "wl-w06-fungi-rust-coral.png": gen_fungi_rust_coral,
        "wl-w06-fungi-puff-cluster.png": gen_fungi_puff_cluster,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
