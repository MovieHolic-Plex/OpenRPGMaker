#!/usr/bin/env python3
"""1-shot OPRN v5 + Derek Yu v3.1 generator for wasteland_ruins batch wl06_b15 (<= 480 lines)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b15/pieces"
)


def coarse_noise(x: int, y: int, scale: int = 3, seed: int = 7) -> float:
    """Block-quantized value in [-0.5, 0.5] so clusters stay >= scale px (zero 1px confetti)."""
    return (h32(x // scale, y // scale, seed) & 0xFFFF) / 65535.0 - 0.5


def sculpt_lobes(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    seed: int = 11,
    crevice_t: int = 0,
) -> None:
    """Sculpt overlapping 3D clay lobes (cx, cy, rx, ry) lit from 45-deg top-left (open sunlit crown)."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(mc.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(cx + rx + 2))):
                dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    t0, t1, t2, t3 = tones
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.62 * dx - 0.78 * dy) * 0.80 + nz * 0.36 + coarse_noise(x, y, 3, seed + k * 13) * 0.28
        mc.P(x, y, mat, t3 if lit > 0.54 else t2 if lit > 0.14 else t1 if lit > -0.26 else t0)

    for (x, y), (k, dx, dy, d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and d > 0.58 and (dx < 0.2 or dy < 0.2):
                g = mc.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    mc.P(x + ox, y + oy, mat, max(crevice_t, min(g[1] - 2, t0)))
        if (x, y + 1) not in pts and dy > 0.25:
            mc.P(x, y, mat, crevice_t if dy > 0.62 else t0)
        elif (x + 1, y) not in pts and dx > 0.35 and dy > -0.15:
            mc.P(x, y, mat, t0)


def sculpt_boulder(
    mc: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str = "stone",
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    seed: int = 19,
) -> None:
    """Sculpt an angular 3/4 boulder with a clear 35-45% top plane and chiseled front facets."""
    t0, t1, t2, t3 = tones
    for y in range(max(0, int(cy - ry - 1)), min(mc.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(mc.w, int(cx + rx + 2))):
            dx, dy = (x + 0.5 - cx) / max(1.0, rx), (y + 0.5 - cy) / max(1.0, ry)
            ang = max(abs(dx) * 0.85 + abs(dy) * 0.55, abs(dy) * 0.95, abs(dx) * 0.96)
            if ang + coarse_noise(x, y, 3, seed) * 0.16 > 0.96:
                continue
            top_line = -0.14 + 0.12 * dx + coarse_noise(x, int(cy), 3, seed + 3) * 0.12
            cn = coarse_noise(x, y, 3, seed + 9)
            if dy <= top_line:
                t = t3 if (dx < 0.25 and cn > -0.15) or (abs(dy - top_line) < 0.16 and dx < 0.45) else t2
            elif dx < -0.22:
                t = t2 if cn > -0.1 else t1
            elif dx < 0.32:
                t = max(0, t1 - 1) if (dy - top_line < 0.18) else (t1 if dy < 0.55 else t0)
            else:
                t = t0
            mc.P(x, y, mat, t)


def draw_thick_root(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float]],
    *,
    width: int = 3,
    mat: str = "wood",
    tones: tuple[int, int, int] = (1, 3, 5),
) -> None:
    """Draw a gnarled 3-4px 3D root strand with lit top-left ridge, shaded belly, and cast shadow."""
    t_sh, t_mid, t_lit = tones
    r_lo, r_hi = -(width // 2), -(width // 2) + width
    spine: list[tuple[int, int]] = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for k in range(steps + 1):
            px, py = int(round(x0 + (x1 - x0) * k / steps)), int(round(y0 + (y1 - y0) * k / steps))
            if not spine or spine[-1] != (px, py):
                spine.append((px, py))

    for sx, sy in spine:
        for dy in range(r_lo + 1, r_hi + 1):
            for dx in range(r_lo + 1, r_hi + 1):
                mc.shift(sx + dx, sy + dy, -1, keep=("ink", mat))

    body = {
        (sx + dx, sy + dy)
        for sx, sy in spine
        for dy in range(r_lo, r_hi)
        for dx in range(r_lo, r_hi)
        if not (width >= 4 and abs(dx) == abs(r_lo) and abs(dy) == abs(r_lo))
        and 0 <= sx + dx < mc.w
        and 0 <= sy + dy < mc.h
    }
    for x, y in body:
        if (x, y + 1) not in body or (x + 1, y) not in body:
            mc.P(x, y, mat, t_sh)
        elif (x, y - 1) not in body or (x - 1, y) not in body:
            mc.P(x, y, mat, t_lit)
        else:
            mc.P(x, y, mat, t_mid)


def weather_concrete(mc: MaterialCanvas, x0: int, y0: int, x1: int, y1: int, skip_y: set[int], seed: int) -> None:
    """Apply contiguous 3-4px concrete weathering blocks without touching bevel/lip rows."""
    for y in range(y0, y1):
        if y in skip_y:
            continue
        for x in range(x0, x1):
            g = mc.get(x, y)
            if g and g[0] == "concrete":
                cn = coarse_noise(x, y, 4, seed)
                if cn > 0.23:
                    mc.P(x, y, "concrete", min(6, g[1] + 1))
                elif cn < -0.24:
                    mc.P(x, y, "concrete", max(1, g[1] - 1))


def finalize_prop(mc: MaterialCanvas, sx: int, sy: int, sw: int) -> MaterialCanvas:
    """Clean accidental 1px speckles, apply open-crown sel-out, and add 2px opaque foot shadow."""
    for _ in range(2):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [mc.get(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in nbs if nb is not None]
                if len(valid) >= 3 and all(nb != cur for nb in valid):
                    same = sorted(nb[1] for nb in valid if nb[0] == cur[0])
                    if len(same) >= 3:
                        fixes.append((x, y, cur[0], same[len(same) // 2]))
        for x, y, m, t in fixes:
            mc.P(x, y, m, t)

    snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
    for y in range(mc.h):
        for x in range(mc.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, t = cur
            up = y == 0 or snap[y - 1][x] is None
            dn = y == mc.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == mc.w - 1 or snap[y][x + 1] is None
            if dn:
                mc.P(x, y, mat, min(t, 1))
            elif rt and not up:
                mc.P(x, y, mat, min(t, 1 if y > mc.h // 2 else 2))
            elif lf and not up and y > (mc.h * 2) // 3:
                mc.P(x, y, mat, min(t, 2))
    mc.foot_shadow(sx, sy, sw, h=2, mat="ink", t=0)
    return mc


def gen_fungi_cap_single(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fungi-cap-single (16x16): Chunky 3/4 red-orange spotted wasteland toadstool."""
    mc = MaterialCanvas(16, 16, ramps)
    for y in range(9, 15):
        shift_x = 1 if y == 14 else 0
        w = 5 if y >= 12 else 4
        for dx in range(w):
            t = 1 if y == 9 or dx == w - 1 else (4 if dx == 0 else 5 if dx == 1 else 3) - (1 if y >= 13 else 0)
            mc.P(6 + dx + shift_x, y, "yellow", max(1, t))

    sculpt_lobes(
        mc,
        [(7.8, 6.2, 5.8, 3.6), (5.2, 6.8, 3.6, 2.7), (10.6, 7.0, 3.7, 2.7), (7.2, 4.5, 4.2, 2.5), (8.6, 7.6, 4.6, 2.3)],
        "red",
        tones=(1, 2, 3, 4),
        seed=31,
        crevice_t=0,
    )
    for px, py in ((5, 3), (6, 3), (7, 3), (4, 4), (5, 4), (6, 4), (4, 5), (5, 5)):
        if mc.on(px, py):
            mc.P(px, py, "red", 5)
    for px in range(4, 13):
        if mc.on(px, 9):
            mc.P(px, 9, "red", 1 if px < 8 else 0)
    for sx, sy, sw, sh, st in ((4, 5, 2, 2, 5), (8, 3, 2, 2, 4), (9, 6, 3, 2, 3)):
        for dy in range(sh):
            for dx in range(sw):
                if mc.on(sx + dx, sy + dy):
                    mc.P(sx + dx, sy + dy, "yellow", st - (1 if dx == sw - 1 and dy == sh - 1 else 0))
    for px, py, mt in ((4, 13, 4), (5, 13, 4), (4, 14, 2), (5, 14, 3), (6, 14, 1)):
        mc.P(px, py, "moss", mt)
    return finalize_prop(mc, 4, 14, 9)


def gen_rock_concrete_roots(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-rock-concrete-roots (48x48): Stacked 3/4 concrete blocks + boulder bound by banyan roots & moss."""
    mc = MaterialCanvas(48, 48, ramps)
    # Dark natural 3/4 boulders contrasting clearly against pale weathered concrete slabs
    sculpt_boulder(mc, 13.5, 28.5, 10.5, 12.5, "kuro", tones=(2, 3, 5, 6), seed=41)
    sculpt_boulder(mc, 35.0, 21.0, 9.5, 9.5, "pavement", tones=(1, 2, 4, 5), seed=53)
    sculpt_boulder(mc, 11.0, 38.0, 7.5, 5.5, "kuro", tones=(2, 3, 4, 5), seed=67)

    # Lower 3/4 broken concrete block (top plane y=23..30, front face y=31..42)
    mc.box3(18, 23, 24, top=8, front=12, mat="concrete", tt=4, ft=2, grain=False)
    weather_concrete(mc, 18, 23, 42, 43, {30, 31}, seed=71)
    for y in range(23, 28):
        mc.R(39 + (y - 23), y, 4, 1, None)
    for y in range(25, 42):
        mc.R(29 + (y - 25) // 4, y, 2, 1, "concrete", 0 if y >= 31 else 2)

    # Upper cantilevered 3/4 concrete block (top plane y=7..14, front face y=15..22)
    mc.box3(11, 7, 23, top=8, front=8, mat="concrete", tt=5, ft=3, grain=False)
    weather_concrete(mc, 11, 7, 34, 23, {14, 15}, seed=89)
    for y in range(7, 23):
        mc.R(31 + ((y * 3) % 3) - (2 if y > 17 else 0), y, 6, 1, None)
    mc.R(31, 11, 5, 2, "cha", 4)
    mc.HL(31, 12, 5, "cha", 2)
    mc.R(30, 18, 5, 2, "cha", 3)
    mc.HL(30, 19, 5, "cha", 1)
    mc.shift_rect(14, 23, 19, 3, -1, keep=("ink",))

    # Moss cushions nestled onto horizontal concrete ledges BEFORE roots wrap over them
    sculpt_lobes(
        mc,
        [(13.5, 8.5, 4.8, 2.8), (18.5, 9.2, 4.4, 2.6), (25.5, 24.5, 5.4, 2.8), (31.5, 25.2, 4.8, 2.8)],
        "midori",
        tones=(2, 3, 5, 6),
        seed=101,
        crevice_t=1,
    )

    # Gnarled S-curved 3-4px banyan roots physically hugging slab corners & gripping down to soil
    draw_thick_root(mc, [(19, 8), (22, 13), (22, 19), (19, 25), (16, 34), (13, 43)], width=4, mat="wood", tones=(1, 3, 5))
    draw_thick_root(mc, [(21, 21), (24, 26), (27, 31), (26, 38), (29, 43)], width=3, mat="wood", tones=(1, 3, 5))
    draw_thick_root(mc, [(13, 15), (9, 20), (8, 28), (6, 36), (5, 42)], width=3, mat="cedar", tones=(1, 3, 5))
    draw_thick_root(mc, [(28, 13), (33, 17), (36, 23), (39, 31), (41, 41)], width=3, mat="wood", tones=(1, 2, 4))

    # Small tucked moss tufts at root forks & ground crevices
    sculpt_lobes(
        mc,
        [(10.0, 11.0, 3.4, 2.3), (35.5, 26.5, 3.8, 2.4), (21.5, 41.0, 4.4, 2.2), (35.0, 41.5, 4.2, 2.2)],
        "moss",
        tones=(1, 2, 4, 5),
        seed=113,
        crevice_t=0,
    )
    return finalize_prop(mc, 5, 43, 38)


def gen_water_rad_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-water-rad-spring (48x48): 3/4 broken concrete & rock basin holding moss-filtered teal water."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_boulder(mc, 12.5, 16.5, 8.5, 7.5, "stone", tones=(1, 2, 4, 5), seed=131)
    sculpt_boulder(mc, 36.0, 17.5, 8.5, 7.5, "concrete", tones=(1, 2, 4, 5), seed=137)
    sculpt_boulder(mc, 24.5, 13.0, 10.0, 5.5, "concrete", tones=(1, 3, 4, 5), seed=149)
    sculpt_boulder(mc, 8.5, 27.5, 5.8, 7.5, "concrete", tones=(1, 2, 4, 5), seed=157)
    sculpt_boulder(mc, 39.5, 28.0, 5.8, 7.5, "stone", tones=(1, 2, 3, 4), seed=163)

    # Sunken inner wall + 3/4 horizontal teal-green spring water plane
    for y in range(14, 36):
        for x in range(9, 40):
            dx, dy = (x - 24.0) / 15.2, (y - 25.0) / 10.2
            if dx * dx + dy * dy + coarse_noise(x, y, 4, 173) * 0.14 > 1.0:
                continue
            dy_top = (y - 21.5) / 9.2
            if not ((dx * dx * 1.08 + dy_top * dy_top) <= 0.88 and y >= 17):
                mc.P(x, y, "pavement", 2 if dx < -0.2 else 1 if dx < 0.35 else 0)
            elif y <= 19 or dx > 0.58:
                mc.P(x, y, "teal", 1 if y == 17 else 2)
            elif y <= 23:
                mc.P(x, y, "teal", 3)
            else:
                mc.P(x, y, "teal", 4 if (dx < 0.25 and coarse_noise(x, y, 4, 181) > -0.1) else 3)

    for rx, ry, rw, rt in ((15, 20, 6, 4), (16, 21, 5, 4), (14, 25, 8, 5), (15, 26, 6, 4), (25, 23, 6, 4), (24, 28, 7, 5), (18, 30, 5, 4)):
        mc.HL(rx, ry, rw, "teal", rt)

    # Front 3/4 broken concrete basin rim wall with water overflow notch
    for x in range(8, 41):
        cy = int(round(31 + 1.8 * math.sin((x - 8) / 32.0 * math.pi)))
        if 28 <= x <= 31:
            mc.R(x, cy + 1, 1, 3, "teal", 4 if x < 30 else 3)
            mc.R(x, cy + 4, 1, 6, "teal", 3 if x < 30 else 2)
            continue
        mat = "concrete" if x < 34 else "stone"
        cn = coarse_noise(x, cy, 4, 191)
        tt, ft = (5 if x < 24 and cn > -0.2 else 4), (3 if x < 22 else 2)
        mc.R(x, cy, 1, 4, mat, tt)
        mc.P(x, cy + 3, mat, min(6, tt + 1))
        mc.P(x, cy + 4, mat, max(1, ft - 1))
        mc.R(x, cy + 5, 1, 5, mat, ft if cn > -0.2 else max(1, ft - 1))
        mc.P(x, cy + 9, mat, 1)

    mc.box3(13, 9, 6, top=3, front=4, mat="concrete", tt=5, ft=3, grain=False)
    mc.R(15, 13, 3, 5, "teal", 4)
    mc.VL(15, 13, 5, "teal", 5)

    # 3 Asymmetric connected multi-lobed moss banks (inflow bank, right bank, front spill bank — not spaced pearls)
    sculpt_lobes(
        mc,
        [
            (9.5, 14.5, 4.4, 3.0), (12.5, 16.5, 3.8, 2.8), (11.0, 19.2, 3.4, 2.5),
            (21.5, 12.2, 4.8, 2.6), (25.5, 13.0, 4.0, 2.5),
            (36.5, 16.5, 4.6, 3.2), (39.5, 19.5, 4.2, 3.2), (38.0, 22.8, 3.5, 2.6),
        ],
        "midori",
        tones=(2, 3, 5, 6),
        seed=197,
        crevice_t=1,
    )
    sculpt_lobes(
        mc,
        [
            (10.5, 31.8, 4.6, 2.8), (14.2, 33.2, 4.2, 2.6), (17.5, 34.0, 3.4, 2.2),
            (33.2, 33.2, 4.0, 2.6), (36.5, 32.5, 3.8, 2.6),
        ],
        "moss",
        tones=(1, 2, 4, 5),
        seed=211,
        crevice_t=0,
    )
    return finalize_prop(mc, 7, 42, 34)


def gen_rock_mossy_jersey(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-rock-mossy-jersey (48x32): 3/4 cracked concrete Jersey divider half-swallowed by moss & roots."""
    mc = MaterialCanvas(48, 32, ramps)
    sculpt_boulder(mc, 38.5, 15.5, 7.5, 8.5, "kuro", tones=(2, 3, 5, 6), seed=223)

    for seg_x0, seg_x1, y_off in ((5, 24, 0), (25, 41, 1)):
        w = seg_x1 - seg_x0
        mc.box3(seg_x0, 6 + y_off, w, top=5, front=7, mat="concrete", tt=5, ft=3, grain=False)
        mc.box3(seg_x0 - 1, 18 + y_off, w + 2, top=4, front=6, mat="concrete", tt=4, ft=2, grain=False)
        weather_concrete(mc, seg_x0 - 1, 6 + y_off, seg_x1 + 1, 28 + y_off, {10 + y_off, 11 + y_off, 21 + y_off, 22 + y_off}, 233 + seg_x0)

    for y in range(6, 18):
        mc.P(4, y + 1, "concrete", 4 if y < 12 else 3)
    for x in range(3, 6):
        for y in range(19, 28):
            mc.P(x, y, "concrete", 4 if y < 22 else 3)

    for k in range(3):
        bx = 8 + k * 5
        for dy in range(5):
            mc.R(bx - dy // 2, 13 + dy, 3, 1, "cha", 6 if dy < 2 else 5)

    mc.R(12, 25, 4, 3, "asphalt", 0)
    mc.R(31, 26, 4, 3, "asphalt", 0)
    for y in range(7, 28):
        mc.R(23 + (y % 2), y, 2, 1, "pavement", 0 if y > 12 else 1)
    mc.R(22, 14, 5, 2, "cha", 4)
    mc.HL(22, 15, 5, "cha", 2)

    draw_thick_root(mc, [(21, 7), (23, 12), (24, 18), (21, 23), (18, 28)], width=3, mat="wood", tones=(1, 3, 5))
    draw_thick_root(mc, [(33, 8), (35, 14), (38, 21), (41, 28)], width=3, mat="cedar", tones=(1, 3, 5))

    # Connected multi-lobed moss blanket swallowing right half & base crack
    sculpt_lobes(
        mc,
        [(26.0, 7.5, 4.8, 2.8), (30.5, 8.5, 5.2, 3.2), (35.5, 10.5, 5.0, 3.4), (29.5, 12.8, 4.6, 3.0)],
        "midori",
        tones=(2, 3, 5, 6),
        seed=251,
        crevice_t=1,
    )
    sculpt_lobes(
        mc,
        [
            (33.5, 18.5, 5.2, 3.2), (38.5, 21.5, 4.8, 3.4), (28.0, 21.2, 4.4, 2.8),
            (17.5, 25.5, 3.6, 2.2), (20.5, 26.2, 3.2, 2.0),
        ],
        "moss",
        tones=(1, 2, 4, 5),
        seed=269,
        crevice_t=0,
    )
    return finalize_prop(mc, 3, 28, 42)


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, builder in (
        ("wl-w06-fungi-cap-single", gen_fungi_cap_single),
        ("wl-w06-rock-concrete-roots", gen_rock_concrete_roots),
        ("wl-w06-water-rad-spring", gen_water_rad_spring),
        ("wl-w06-rock-mossy-jersey", gen_rock_mossy_jersey),
    ):
        mc = builder(ramps)
        mc.save(OUT_DIR / f"{slug}.png")


if __name__ == "__main__":
    main()
