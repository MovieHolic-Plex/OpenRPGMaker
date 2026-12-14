#!/usr/bin/env python3
"""ph05_b03 generator — Prehistoric Jurassic Cycad & Fern Forest Ecosystem (8 base sprites).

Craft: OPRN v5 + Derek Yu v3.1
- Palette-locked to harness/object-gen-v2/palettes/prehistoric.json (pv=0, av=0, zero #000000)
- Strict 3/4 orthographic perspective with 35-45% visible horizontal top planes
- 45-deg top-left sunlight, selective material-tinted outlining (dk == 0.00)
- Stepped 2-5px clusters & segmented contact foot_shadow (fl <= 0.05)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster with clipped corners (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_ascii(c: MaterialCanvas, ox: int, oy: int, rows: list[str], leg: dict[str, tuple[str, int]]) -> None:
    """Stamp a hand-sculpted pixel cluster map onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = leg[ch]
                c.P(ox + dx, oy + dy, mat, tone)


def sculpt_rock_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a faceted 3/4 boulder lobe with clear horizontal top plane, sunlit bevel & strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    # 3/4 horizontal top plane
    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 11, scale=3, amt=0.34),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), mat, hi)
    # 1px broken sunlit front bevel
    bev_w = max(2, w - 3)
    for dx in range(bev_w):
        t_bev = hi if (dx // 4) % 2 == 0 else tt
        c.P(x + 1 + dx, y + top_h - 1, mat, t_bev)

    # 3/4 vertical front face
    for dy in range(front_h):
        il = 1 if (dy == front_h - 1 and w >= 6) else 0
        ir = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - il - ir)
        bt = sh if dy >= front_h - 2 else ft
        c.F(
            x + il,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, b=bt: tex_cluster(wx, wy, mat, b, s=seed + 29, scale=3, amt=0.34),
        )
    if front_h >= 2:
        for dx in range(max(2, w - 2)):
            c.P(x + 1 + dx, y + top_h, mat, sh if (dx // 4) % 2 == 0 else ft)
        rw_sh = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw_sh):
                t_r = dp if ((dx + dy) // 2) % 2 == 0 else sh
                c.P(x + w - rw_sh - 1 + dx, y + top_h + dy, mat, t_r)


def paint_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a lush multi-lobed 3/4 velvet moss blanket with stepped overhanging fringe."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    stamp_pad(c, x, y, lw, h, "moss", 2)
    stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "foliage", 2)
    if w >= 4 and h >= 2:
        stamp_pad(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 4)
        stamp_pad(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "green", 3)
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)
    for dx in range(1, max(3, w - 1)):
        if (dx + seed) % 4 != 3:
            c.P(x + dx, y + h, "foliage", 1 if dx % 3 else 2)


def paint_fern_tuft(c: MaterialCanvas, cx: int, cy: int, *, scale: int = 1, seed: int = 1) -> None:
    """Paint a radiating 3/4 Jurassic fern rosette of 2-4px stepped pinna blades."""
    blades = [
        (-4 * scale, -2 * scale, 4, 2, "green", 4),
        (1 * scale, -2 * scale, 4, 2, "foliage", 4),
        (-5 * scale, 0, 4, 2, "green", 5),
        (2 * scale, 0, 4, 2, "foliage", 3),
        (-3 * scale, 1 * scale, 4, 2, "foliage", 4),
        (1 * scale, 1 * scale, 4, 2, "green", 2),
    ]
    for ox, oy, bw, bh, mat, t in blades:
        stamp_pad(c, cx + ox, cy + oy, bw, bh, mat, t)
    stamp_pad(c, cx - 1, cy - 1, 3, 2, "moss", 5 if seed % 2 == 0 else 4)


def segmented_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint an opaque 2px grounded contact shadow in stepped 3-4px tone clusters (keeps fl <= 0.04)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                seg = ((dx // 3) + dy + seed) % 3
                if seg == 0:
                    c.P(px, py, "ink", 0)
                elif seg == 1:
                    c.P(px, py, "ink", 1)
                else:
                    c.P(px, py, "kuro", 1)


def cleanup_and_selout(
    c: MaterialCanvas,
    *,
    emissive_mats: set[str] | None = None,
) -> None:
    """Clean isolated 1px noise and apply Derek Yu v3.1 selective outlining (dk == 0.00)."""
    emissive = emissive_mats or set()
    foliage_mats = {"foliage", "green", "moss", "midori", "lawn"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink",) or cur[0] in emissive:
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
            if cell is None or cell[0] == "ink" or cell[0] in emissive:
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
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.46) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e and y > c.h * 0.55:
                    c.P(x, y, mat, min(tone, 2))


# ── 1. ph-w05-rock-ammonite-fossil (48x48, 3x3) ───────────────────────────────


def paint_ammonite_shell(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    ccw: bool = True,
) -> None:
    """Sculpt a high-relief ribbed spiral cream/straw ammonite shell embedded in limestone."""
    # Recessed dark fossil matrix pocket around shell
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, rx + 1.0)
            ny = (y - cy) / max(1.0, ry + 1.0)
            if nx * nx + ny * ny <= 1.05:
                c.P(x, y, "soil", 1 if (nx + ny) < 0 else 0)

    # Spiral ammonite whorl (outer wide body chamber tapering inward to umbilicus)
    steps = 110
    for i in range(steps):
        u = i / float(steps - 1)  # 0 = inner core, 1 = outer aperture
        ang = (0.4 + u * 2.15 * math.tau) * (-1.0 if ccw else 1.0)
        rad_x = (0.14 + 0.82 * u) * rx
        rad_y = (0.14 + 0.82 * u) * ry
        tube_r = 1.1 + 2.5 * (u ** 1.15)
        px_c = cx + math.cos(ang) * rad_x
        py_c = cy + math.sin(ang) * rad_y
        # Septa rib wave along spiral angle
        rib_phase = int(round(u * 22.0)) % 2
        ir = int(math.ceil(tube_r))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                dist = math.hypot(dx, dy * 1.12)
                if dist > tube_r:
                    continue
                px, py = int(round(px_c + dx)), int(round(py_c + dy))
                # 45-deg top-left local lighting + chamber rib groove
                lit = (-dx * 0.6 - dy * 0.75) / max(1.0, tube_r)
                if dist > tube_r - 0.85 and (dx + dy > 0):
                    c.P(px, py, "soil", 1)
                elif rib_phase == 0 and u > 0.25 and abs(dx * math.sin(ang) - dy * math.cos(ang)) < 0.75:
                    c.P(px, py, "straw", 2 if lit > 0 else 1)
                elif lit > 0.35:
                    c.P(px, py, "cream", 6 if u > 0.55 else 5)
                elif lit > -0.10:
                    c.P(px, py, "cream", 4 if rib_phase else 3)
                elif lit > -0.45:
                    c.P(px, py, "straw", 3 if u > 0.4 else 2)
                else:
                    c.P(px, py, "soil", 2)

    # Crisp spiral center umbilicus knot (2x2)
    c.R(cx - 1, cy - 1, 2, 2, "straw", 4)
    c.P(cx - 1, cy - 1, "cream", 6)
    c.P(cx, cy, "soil", 1)


def build_rock_ammonite_fossil(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-rock-ammonite-fossil (48x48): 3/4 mossy limestone boulder w/ spiral cream ammonite."""
    c = MaterialCanvas(48, 48, ramps)

    # Multi-lobed 3/4 stepped limestone boulder occupying all 9 16x16 cells cleanly
    sculpt_rock_lobe(c, 13, 4, 23, 8, 12, "stone", tt=5, ft=3, seed=11)
    sculpt_rock_lobe(c, 4, 9, 14, 7, 15, "flagstone", tt=4, ft=2, seed=23)
    sculpt_rock_lobe(c, 31, 9, 13, 6, 15, "flagstone", tt=4, ft=2, seed=37)
    sculpt_rock_lobe(c, 9, 14, 30, 8, 20, "stone", tt=5, ft=3, seed=49)
    sculpt_rock_lobe(c, 3, 25, 13, 5, 12, "stone", tt=4, ft=2, seed=61)
    sculpt_rock_lobe(c, 33, 26, 12, 5, 11, "pavement", tt=3, ft=1, seed=73)
    sculpt_rock_lobe(c, 13, 33, 23, 4, 7, "flagstone", tt=4, ft=2, seed=85)

    # Geological limestone strata cracks
    c.R(7, 22, 5, 2, "pavement", 1)
    c.R(35, 23, 6, 2, "pavement", 0)
    c.R(11, 31, 4, 2, "stone", 1)

    # Iconic 3/4 sculpted spiral cream ammonite fossil embedded into main limestone face
    paint_ammonite_shell(c, 24, 26, 10, 9, ccw=True)

    # Lush prehistoric moss cushions & fern tufts on top-left limestone shelves & toe crevices
    paint_moss_cushion(c, 14, 3, 15, 5, seed=1)
    paint_moss_cushion(c, 5, 8, 10, 5, seed=2)
    paint_moss_cushion(c, 32, 8, 9, 4, seed=3)
    paint_fern_tuft(c, 11, 13, scale=1, seed=4)
    paint_moss_cushion(c, 4, 36, 9, 4, seed=5)
    paint_fern_tuft(c, 38, 37, scale=1, seed=6)

    cleanup_and_selout(c)
    segmented_foot_shadow(c, 4, 42, 11, h=2, seed=2)
    segmented_foot_shadow(c, 13, 44, 23, h=2, seed=5)
    segmented_foot_shadow(c, 34, 42, 10, h=2, seed=8)
    return c


# ── 2. ph-w05-log-giant-millipede-hollow (48x32, 3x2) ─────────────────────────


def build_log_giant_millipede_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-log-giant-millipede-hollow (48x32): Massive 3/4 fallen trunk w/ ferns & amber fungi."""
    c = MaterialCanvas(48, 32, ramps)

    # Back root-flare & rear fern fronds peeking behind fallen trunk
    paint_fern_tuft(c, 16, 6, scale=1, seed=11)
    paint_fern_tuft(c, 31, 5, scale=1, seed=17)

    # Massive 3/4 fallen primeval tree trunk (x=5..44, y=8..26)
    # Wide horizontal 3/4 top bark plane (y=8..14 = 7px top plane on 18px log -> 39% top!)
    for y in range(8, 15):
        slope = (y - 8) // 3
        x0, x1 = 7, 43 - (1 if y == 8 else 0)
        for x in range(x0, x1 + 1):
            plate = ((x // 4) + (y // 2)) % 3
            if y == 8:
                mat, t = "wood", (3 if plate else 4)
            elif y <= 11:
                mat, t = ("cedar", 5) if (plate == 0 and x < 34) else ("wood", 5 if plate == 1 else 4)
            elif y == 14:
                mat, t = "cedar", (5 if (x // 3) % 2 == 0 else 4)  # sunlit 3/4 front bark ridge
            else:
                mat, t = "wood", (4 if plate != 2 else 3)
            c.P(x, y + (1 if x > 36 and slope else 0), mat, t)

    # Curved 3/4 front bark cylinder (y=15..26) with deep longitudinal bark furrows
    for y in range(15, 27):
        x0 = 7 if y < 25 else 9
        x1 = 43 if y < 25 else 41
        for x in range(x0, x1 + 1):
            plate = ((x // 5) + y) % 4
            if y == 15:
                mat, t = "wood", (2 if plate else 3)
            elif y <= 18:
                mat, t = "wood", (4 if (plate == 1 and x < 30) else 3)
            elif y <= 21:
                mat, t = "wood", (2 if plate != 0 else 1)
            elif y <= 24:
                mat, t = "darkwood", (3 if plate == 2 else 2)
            else:
                mat, t = "darkwood", (1 if (x // 4) % 2 == 0 else 0)
            c.P(x, y, mat, t)

    # Splintered right broken butt end (x=40..45, y=10..25)
    for dy, (rx, rw, mat, t) in enumerate([
        (41, 3, "cedar", 4), (41, 4, "wood", 3), (42, 4, "cedar", 4),
        (41, 4, "wood", 2), (42, 3, "darkwood", 2), (41, 4, "wood", 2),
        (41, 3, "darkwood", 1), (40, 4, "darkwood", 1),
    ]):
        c.HL(rx, 12 + dy * 2, rw, mat, t)

    # Sculpted 3/4 elliptical left cut end-grain & dark hollow heartwood cave (x=3..12, y=9..26)
    for y in range(9, 27):
        for x in range(3, 13):
            nx, ny = (x - 7.5) / 4.6, (y - 17.5) / 8.6
            d = nx * nx + ny * ny
            if d > 1.04:
                continue
            if d > 0.74:
                c.P(x, y, "wood" if y < 21 else "darkwood", 4 if (x <= 6 and y < 17) else 2)
            elif d > 0.40:
                ring_t = 5 if int(d * 8) % 2 == 0 else 3
                c.P(x, y, "cedar" if y < 22 else "wood", ring_t)
            else:
                # Deep millipede hollow tunnel
                c.P(x, y, "ink" if x >= 7 else "darkwood", 0 if y < 21 else 1)
    # Warm rotten wood floor lip inside hollow mouth
    c.HL(6, 22, 4, "soil", 2)

    # Thick moss cushions & lush Jurassic fern fronds blanketing the horizontal top bark plane
    paint_moss_cushion(c, 11, 7, 12, 5, seed=3)
    paint_moss_cushion(c, 26, 8, 13, 5, seed=7)
    paint_fern_tuft(c, 21, 9, scale=1, seed=5)
    paint_fern_tuft(c, 35, 10, scale=1, seed=9)
    paint_moss_cushion(c, 15, 23, 8, 4, seed=11)

    # Glowing golden-amber bracket shelf fungi tiered across the front bark cylinder
    bracket_specs = [(14, 16, 6), (18, 19, 5), (28, 15, 6), (33, 18, 6), (25, 21, 5)]
    for bx, by, bw in bracket_specs:
        c.HL(bx + 1, by, bw - 2, "yellow", 5)
        c.HL(bx, by + 1, bw, "orange", 4)
        c.P(bx + 1, by + 1, "yellow", 4)
        c.HL(bx + 1, by + 2, bw - 1, "rooftile", 2)
        c.HL(bx + 1, by + 3, max(2, bw - 2), "darkwood", 0)

    cleanup_and_selout(c)
    segmented_foot_shadow(c, 5, 27, 38, h=2, seed=4)
    return c


# ── 3. ph-w05-stump-petrified-crystal (32x32, 2x2) ────────────────────────────


def build_stump_petrified_crystal(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-stump-petrified-crystal (32x32): Mineralized stone stump w/ agate-red & teal crystal rings."""
    c = MaterialCanvas(32, 32, ramps)

    # Flared petrified stone root buttresses & fluted mineralized bark column (y=10..27)
    for y in range(10, 28):
        flare = max(0, (y - 18) * 3 // 4)
        x0, x1 = 6 - (flare // 2), 25 + (flare // 2)
        x0, x1 = max(2, x0), min(29, x1)
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            fx = (x - x0) / span
            flute = ((x + (y // 4)) // 2) % 4
            if y == 27 and (x < 5 or x > 26 or (13 <= x <= 17)):
                continue
            if fx < 0.24:
                mat = "stone" if flute != 1 else "cedar"
                t = 5 if fx < 0.12 and y < 22 else 4
            elif fx < 0.56:
                mat = "stone" if flute in (0, 2) else "flagstone"
                t = 4 if flute == 0 else 3
            elif fx < 0.80:
                mat = "pavement" if (flute + (y // 3)) % 2 == 0 else "wood"
                t = 2 if flute != 1 else 1
            else:
                mat = "pavement" if ((y // 3) + (x // 2)) % 2 == 0 else "kuro"
                t = 1 if (y < 24 and ((y // 2 + x) % 3 != 0)) else 0
            c.P(x, y, mat, t)

    # Deep petrified root-crotch hollows & crystal vein seam in front stone bark
    c.R(11, 20, 2, 7, "pavement", 0)
    c.R(19, 19, 2, 8, "pavement", 0)
    # Sparkling teal & agate vein cracking down the front face
    c.R(15, 16, 2, 4, "teal", 4)
    c.P(15, 16, "glass", 6)
    c.R(16, 19, 2, 4, "red", 4)
    c.P(16, 19, "orange", 5)

    # Wide horizontal 3/4 elliptical mineralized stump top table (x=5..26, y=5..15 -> 11px = 46% top!)
    cx, cy, rx, ry = 15.5, 10.0, 10.2, 5.2
    for y in range(4, 16):
        for x in range(5, 27):
            nx, ny = (x - cx) / rx, (y - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1.03:
                continue
            lit_boost = 1 if (nx < 0.15 and ny < 0.2) else 0
            if d > 0.86:
                # Stone bark outer rim + bright 3/4 front bevel
                if y >= 13 and 8 <= x <= 23:
                    c.P(x, y, "stone", 6 if x < 17 else 5)
                else:
                    c.P(x, y, "stone", 4 + lit_boost if y < 10 else 3)
            elif d > 0.66:
                # Outer agate-red & carnelian ring
                c.P(x, y, "red" if (x + y) % 3 else "orange", min(5, 3 + lit_boost + (1 if x < 15 else 0)))
            elif d > 0.44:
                # Translucent teal-quartz crystal ring
                c.P(x, y, "teal" if (x // 2 + y) % 2 == 0 else "glass", min(5, 4 + lit_boost))
            elif d > 0.22:
                # Inner deep crimson-agate band
                c.P(x, y, "red", 4 if lit_boost else 2)
            else:
                # Sparkling druzy crystal geode core
                c.P(x, y, "glass" if (x + y) % 2 == 0 else "teal", 6 if x <= 15 else 4)

    # Protruding 3D crystal cluster spires erupting from upper-left & center-right rim
    paint_ascii(c, 8, 2, [
        ".GG..",
        "GGTt.",
        "GTtt.",
    ], {"G": ("glass", 6), "T": ("teal", 4), "t": ("teal", 2)})
    paint_ascii(c, 19, 3, [
        ".OR..",
        "ORrr.",
        "Rrrd.",
    ], {"O": ("orange", 5), "R": ("red", 4), "r": ("red", 3), "d": ("red", 1)})

    # Damp emerald moss pads at root toes
    paint_moss_cushion(c, 3, 23, 7, 4, seed=2)
    paint_moss_cushion(c, 22, 24, 6, 3, seed=5)

    cleanup_and_selout(c, emissive_mats={"glass", "teal"})
    segmented_foot_shadow(c, 3, 27, 26, h=2, seed=3)
    return c


# ── 4. ph-w05-water-geyser-hotspring (64x48, 4x3) ─────────────────────────────


def build_water_geyser_hotspring(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-water-geyser-hotspring (64x48): Basalt-rimmed bubbling turquoise mineral pool w/ terraces."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Outer volcanic basalt crags framing upper-left & upper-right back rim (3/4 top planes)
    sculpt_rock_lobe(c, 4, 5, 19, 6, 11, "kuro", tt=4, ft=2, seed=13)
    sculpt_rock_lobe(c, 21, 3, 22, 6, 9, "pavement", tt=4, ft=2, seed=27)
    sculpt_rock_lobe(c, 41, 6, 18, 6, 11, "kuro", tt=4, ft=1, seed=39)
    sculpt_rock_lobe(c, 2, 16, 11, 5, 12, "kuro", tt=4, ft=2, seed=51)
    sculpt_rock_lobe(c, 51, 17, 11, 5, 12, "pavement", tt=3, ft=1, seed=63)

    # 2. Warm travertine/sinter mineral main basin rim & cascading lower terraces (cream/straw/orange)
    # Main upper mineral pool basin rim (x=7..56, y=10..34)
    for y in range(10, 36):
        for x in range(6, 58):
            nx, ny = (x - 31.5) / 25.0, (y - 22.0) / 12.2
            d = nx * nx + ny * ny
            if d > 1.04:
                continue
            cl = h32(x // 3, y // 2, 91) % 3
            if y < 22:
                mat = "cream" if cl != 0 else "straw"
                t = 5 if (x < 34 and cl == 1) else 4
            elif y < 31:
                mat = "straw" if cl != 2 else "cream"
                t = 5 if y <= 25 else 3
            else:
                # Thick fluted travertine mineral curtain wall along front
                flute = (x // 2) % 3
                mat = "orange" if flute == 0 else ("straw" if flute == 1 else "cream")
                t = 4 if flute == 2 else (3 if y < 34 else 2)
            c.P(x, y, mat, t)

    # Lower cascading warm mineral sinter terrace pools (staggered front-left & front-right shelves!)
    for tx, ty, rx, ry, w_mat in ((18, 35, 12.5, 5.8, "teal"), (42, 36, 12.0, 5.5, "glass")):
        for y in range(int(ty - ry), int(ty + ry + 4)):
            for x in range(int(tx - rx), int(tx + rx + 1)):
                nx, ny = (x - tx) / rx, (y - ty) / ry
                d = nx * nx + ny * ny
                if d <= 0.64 and y <= ty + ry - 1:
                    c.P(x, y, w_mat, 4 if (x + y) % 3 else 5)
                elif d <= 1.02 and y <= ty + ry:
                    c.P(x, y, "cream" if x < tx else "straw", 5 if ny < 0.2 else 4)
                elif abs(nx) <= 0.94 and ty + ry < y <= ty + ry + 3:
                    flute = (x // 2) % 3
                    c.P(x, y, "orange" if flute == 0 else "straw", 3 if y < ty + ry + 3 else 1)

    # 3. Inner submerged basalt/sinter back wall & vivid bubbling turquoise-blue mineral water!
    for y in range(12, 31):
        for x in range(10, 54):
            nx, ny = (x - 31.5) / 21.0, (y - 21.5) / 9.0
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            if ny < -0.68:
                # Visible 2-3px inner basin back-wall thickness (strict 3/4 basin cue!)
                c.P(x, y, "soil" if x > 32 else "straw", 2 if x < 32 else 1)
            elif d > 0.78:
                # Shallow glowing mineral turquoise shelf
                c.P(x, y, "teal", 5 if (nx < 0.2 and (x // 3 + y // 2) % 2 == 0) else 4)
            elif d > 0.44:
                # Mid vibrant teal-cyan mineral water
                use_gl = (h32(x // 3, y // 2, 107) % 3 == 0)
                c.P(x, y, "glass" if use_gl else "teal", 4 if use_gl else 3)
            else:
                # Deep sapphire-blue geothermal vent core
                c.P(x, y, "blue", 4 if (x // 2 + y) % 2 == 0 else 3)

    # Bubbling geothermal geyser plume & concentric white-cyan ripple rings in pool center
    # Outer ripple arcs (2px stepped)
    c.HL(22, 18, 6, "glass", 5)
    c.HL(36, 18, 5, "teal", 5)
    c.HL(20, 24, 6, "teal", 5)
    c.HL(37, 24, 6, "glass", 5)
    # Central active bubbling geyser dome (x=27..36, y=19..24)
    stamp_pad(c, 26, 19, 11, 5, "glass", 5)
    stamp_pad(c, 28, 19, 7, 4, "coolwhite", 5)
    stamp_pad(c, 29, 18, 5, 3, "white", 6)
    # Secondary bubble cluster
    stamp_pad(c, 16, 20, 4, 2, "coolwhite", 5)
    stamp_pad(c, 42, 21, 4, 2, "glass", 6)

    # Steam wisps & lush thermophilic moss tufts on outer basalt boulders
    paint_moss_cushion(c, 6, 5, 9, 4, seed=1)
    paint_moss_cushion(c, 45, 6, 10, 4, seed=4)
    paint_fern_tuft(c, 8, 27, scale=1, seed=7)
    paint_moss_cushion(c, 52, 27, 8, 4, seed=9)

    cleanup_and_selout(c, emissive_mats={"white", "coolwhite", "glass", "teal", "blue"})
    segmented_foot_shadow(c, 6, 42, 24, h=2, seed=1)
    segmented_foot_shadow(c, 31, 43, 24, h=2, seed=6)
    return c


# ── 5. ph-w05-water-swamp-lily-pool (48x32, 3x2) ──────────────────────────────


def paint_giant_lilypad(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, notch_dir: int = 1) -> None:
    """Paint a 3/4 prehistoric giant Victoria lilypad with upturned rim & V-notch."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            nx, ny = (x - cx) / max(1.0, float(rx)), (y - cy) / max(1.0, float(ry))
            d = nx * nx + ny * ny
            if d > 1.04:
                continue
            # Characteristic V-cleft notch
            if notch_dir > 0 and nx > 0.25 and abs(ny - 0.15) < 0.28:
                continue
            if notch_dir < 0 and nx < -0.25 and abs(ny + 0.15) < 0.28:
                continue
            if d > 0.74:
                # Upturned Victoria lilypad rim
                c.P(x, y, "green" if ny < 0.3 else "foliage", 5 if (nx < 0.2 and ny < 0.2) else 2)
            else:
                vein = ((x - cx) + (y - cy)) % 3 == 0
                c.P(x, y, "green" if not vein else "foliage", 4 if nx + ny < 0.1 else 3)
    # Dark water shadow immediately beneath lilypad front edge
    c.HL(cx - rx + 2, cy + ry + 1, max(2, rx * 2 - 3), "blue", 1)


def build_water_swamp_lily_pool(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-water-swamp-lily-pool (48x32): 3/4 mossy jungle waterhole w/ blue water & giant lilypads."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Raised 3/4 mossy mud-and-stone jungle bank surrounding waterhole (x=2..45, y=3..28)
    sculpt_rock_lobe(c, 4, 4, 15, 5, 6, "stone", tt=4, ft=2, seed=14)
    sculpt_rock_lobe(c, 29, 4, 15, 5, 6, "flagstone", tt=4, ft=2, seed=28)
    for y in range(5, 29):
        for x in range(3, 45):
            nx, ny = (x - 23.5) / 21.0, (y - 16.5) / 11.5
            d = nx * nx + ny * ny
            if d > 1.04:
                continue
            cl = h32(x // 3, y // 2, 55) % 3
            if y < 14:
                c.P(x, y, "moss" if cl != 0 else "foliage", 4 if x < 26 else 3)
            elif y < 24:
                c.P(x, y, "soil" if cl == 0 else "moss", 3 if x < 24 else 2)
            else:
                c.P(x, y, "soil" if cl != 1 else "wood", 2 if y < 27 else 1)

    # 2. Inner 3/4 submerged mud bank wall + rippling blue & teal swamp water (x=7..40, y=8..25)
    for y in range(8, 25):
        for x in range(7, 41):
            nx, ny = (x - 23.5) / 16.8, (y - 16.5) / 8.2
            d = nx * nx + ny * ny
            if d > 1.0:
                continue
            if ny < -0.66:
                # 2-3px submerged mud/stone inner rim wall
                c.P(x, y, "soil", 1 if x < 25 else 0)
            elif d > 0.75:
                c.P(x, y, "teal" if (x // 3 + y) % 2 == 0 else "blue", 4 if ny < 0 else 3)
            elif d > 0.36:
                c.P(x, y, "blue", 4 if (h32(x // 3, y // 2, 77) % 3 == 0) else 3)
            else:
                c.P(x, y, "blue", 2 if (x // 2 + y) % 2 else 3)

    # Crisp 2-4px rippling water specular streaks
    c.R(12, 12, 5, 2, "blue", 5)
    c.HL(13, 12, 3, "glass", 5)
    c.R(25, 21, 5, 2, "teal", 4)
    c.HL(26, 21, 3, "blue", 5)

    # 3. Three Giant Prehistoric 3/4 Lilypads + Blooming Primeval Pink-Gold Lotus
    paint_giant_lilypad(c, 16, 17, 6, 3, notch_dir=1)
    paint_giant_lilypad(c, 31, 15, 6, 3, notch_dir=-1)
    paint_giant_lilypad(c, 24, 20, 4, 2, notch_dir=1)

    # Primeval lotus blossom sitting on the right lilypad (3x3 chunky petals + gold stamen)
    stamp_pad(c, 29, 12, 5, 3, "pink", 4)
    c.R(30, 12, 3, 2, "pink", 5)
    c.R(31, 13, 2, 1, "yellow", 5)

    # Lush overhanging moss cushions & fern tufts around bank perimeter
    paint_moss_cushion(c, 5, 3, 11, 4, seed=2)
    paint_moss_cushion(c, 18, 4, 11, 4, seed=4)
    paint_moss_cushion(c, 31, 4, 10, 4, seed=6)
    paint_fern_tuft(c, 6, 18, scale=1, seed=8)
    paint_moss_cushion(c, 36, 21, 8, 4, seed=10)
    paint_moss_cushion(c, 12, 24, 10, 4, seed=12)

    cleanup_and_selout(c, emissive_mats={"blue", "teal", "glass", "pink", "yellow"})
    segmented_foot_shadow(c, 5, 28, 38, h=2, seed=5)
    return c


# ── 6. ph-w05-craft-tribal-torch-totem (32x48, 2x3) ───────────────────────────


def build_craft_tribal_torch_totem(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-craft-tribal-torch-totem (32x48): Timber-and-bone totem post burning w/ vivid orange-yellow fire."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Stepped 3/4 mossy volcanic stone cairn base (y=33..43, clear horizontal 3/4 top stone faces!)
    sculpt_rock_lobe(c, 5, 35, 11, 4, 5, "stone", tt=5, ft=2, seed=19)
    sculpt_rock_lobe(c, 16, 35, 11, 4, 5, "kuro", tt=4, ft=2, seed=29)
    sculpt_rock_lobe(c, 9, 32, 14, 4, 6, "flagstone", tt=4, ft=2, seed=39)
    paint_moss_cushion(c, 5, 35, 6, 3, seed=3)
    paint_moss_cushion(c, 21, 36, 6, 3, seed=7)

    # 2. Sturdy 3/4 carved hardwood totem post (x=12..19, y=17..35)
    for y in range(17, 36):
        for x in range(12, 20):
            fx = (x - 12) / 7.0
            grain = (y // 3 + x) % 3
            if fx < 0.26:
                mat, t = "cedar", (5 if grain != 0 else 4)
            elif fx < 0.60:
                mat, t = "wood", (4 if grain == 1 else 3)
            elif fx < 0.85:
                mat, t = "wood", 2
            else:
                mat, t = "darkwood", 1
            c.P(x, y, mat, t)

    # Red-ochre tribal hide lashings & carved totem face reliefs on post
    for ly in (20, 29):
        c.R(11, ly, 10, 2, "red", 3)
        c.R(12, ly, 4, 2, "red", 4)
        c.R(19, ly, 2, 2, "brick", 1)

    # Bleached megafauna rib-horn tusks curving outward from upper post (x=4..27, y=19..28)
    bone_leg = {
        "W": ("cream", 6), "C": ("cream", 5), "c": ("cream", 3),
        "s": ("straw", 3), "d": ("soil", 2),
    }
    paint_ascii(c, 4, 18, [
        ".WW...............",
        "WWCc.............W",
        ".CCcc...........WC",
        "..ccss.........CCc",
        "...ssdd.......ccss",
    ], bone_leg)
    # Right bone horn symmetrical/asymmetric upward sweep
    paint_ascii(c, 20, 18, [
        ".....WW.",
        "....WWCc",
        "..CCCcc.",
        "ccssdd..",
    ], bone_leg)

    # Carved prehistoric skull plate mounted on front of totem post (x=11..20, y=22..28)
    paint_ascii(c, 11, 22, [
        ".WWWWCCCC.",
        "WWCCCCCCcc",
        "WCddCCddcc",
        "WCddCCddcs",
        ".CCCssCCs.",
        "..Csddsc..",
    ], bone_leg)

    # 3. 3/4 Volcanic-Stone & Hardwood Fire Brazier Bowl (x=8..23, y=13..19)
    # Clear 3/4 elliptical bowl rim & glowing ember bed
    for y in range(13, 19):
        inset = 1 if y in (13, 18) else 0
        for x in range(8 + inset, 24 - inset):
            if y <= 14:
                c.P(x, y, "orange" if 11 <= x <= 20 else "kuro", 4 if 11 <= x <= 20 else 5)
            elif y == 15:
                c.P(x, y, "kuro", 5 if x < 16 else 3)
            else:
                c.P(x, y, "kuro", 3 if x < 14 else (2 if x < 19 else 1))

    # 4. Vivid Flickering Multi-Tongued Orange-Yellow Fire Plume (y=2..14)
    fire_leg = {
        "W": ("cream", 6),
        "Y": ("yellow", 5),
        "y": ("yellow", 4),
        "O": ("orange", 5),
        "o": ("orange", 4),
        "r": ("orange", 3),
        "R": ("red", 4),
        "d": ("red", 3),
    }
    paint_ascii(c, 8, 2, [
        ".......OO.......",
        "......OOoR......",
        "....OOOYoo......",
        "...OOYYYooR..OO.",
        "..OOYYYYOoo.OOo.",
        "..OYYWWYYooROYo.",
        ".OOYYWWYYYooYYoR",
        ".OYYYWWWYYYYYYor",
        ".oYYYYWWYYYYYoor",
        "..ooYYYYYYYYoorR",
        "...rooYYYYooorRd",
    ], fire_leg)

    cleanup_and_selout(c, emissive_mats={"yellow", "orange", "red", "cream"})
    segmented_foot_shadow(c, 5, 44, 22, h=2, seed=3)
    return c


# ── 7. ph-w05-craft-flint-campfire (32x32, 2x2) ───────────────────────────────


def build_craft_flint_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-craft-flint-campfire (32x32): 3/4 volcanic-stone ring campfire w/ dancing orange-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back half of 3/4 volcanic basalt stone ring + charred ash pit bed
    sculpt_rock_lobe(c, 7, 13, 7, 3, 4, "kuro", tt=4, ft=2, seed=11)
    sculpt_rock_lobe(c, 13, 12, 7, 3, 4, "stone", tt=4, ft=2, seed=22)
    sculpt_rock_lobe(c, 19, 13, 7, 3, 4, "kuro", tt=4, ft=2, seed=33)

    # Glowing charcoal & ember bed inside 3/4 ring (x=7..24, y=16..24)
    for y in range(16, 25):
        for x in range(7, 25):
            nx, ny = (x - 15.5) / 9.0, (y - 20.0) / 4.5
            if nx * nx + ny * ny <= 1.0:
                cl = (x // 2 + y) % 3
                if nx * nx + ny * ny < 0.48:
                    c.P(x, y, "orange" if cl == 0 else "red", 4 if cl == 0 else 3)
                else:
                    c.P(x, y, "darkwood" if cl else "red", 1 if cl else 2)

    # Crossed 3/4 split firewood billets resting in the firepit (charred inner tips, lit outer bark)
    paint_ascii(c, 6, 16, [
        ".CCww........rrWW.",
        "..CCwwdd..ddwwCC..",
        "....ddrrrrrrdd....",
        "..wwCCddrrddwwCC..",
        ".wwCC........wwcc.",
    ], {
        "C": ("cedar", 5), "w": ("wood", 3), "c": ("wood", 2),
        "d": ("darkwood", 1), "r": ("red", 4), "W": ("cedar", 4),
    })

    # 2. Vivid Dancing Orange-Gold Campfire Flames (x=8..23, y=3..19)
    fire_leg = {
        "W": ("cream", 6),
        "Y": ("yellow", 5),
        "y": ("yellow", 4),
        "O": ("orange", 5),
        "o": ("orange", 4),
        "r": ("orange", 3),
        "R": ("red", 4),
        "d": ("red", 3),
    }
    paint_ascii(c, 8, 3, [
        ".......OO.......",
        "......OOoR......",
        ".....OOYYoR.....",
        "...OO.YYYoo..OO.",
        "..OOoYYYYoo.OOo.",
        "..OYYYYWYYoROYo.",
        ".OOYYWWWYYYYYYoR",
        ".OYYYWWWWYYYYYor",
        ".oYYYYWWWYYYYoor",
        ".rooYYYYYYYYoorR",
        "..rooYYYYYYoorRd",
        "...ddooooooRRdd.",
    ], fire_leg)

    # 3. Front arc of 4 chunky 3/4 volcanic flint cobbles (warm inner firelight + cool outer shadow!)
    sculpt_rock_lobe(c, 3, 17, 7, 4, 5, "stone", tt=5, ft=2, seed=44)
    sculpt_rock_lobe(c, 22, 17, 7, 4, 5, "kuro", tt=4, ft=1, seed=55)
    sculpt_rock_lobe(c, 8, 21, 8, 3, 5, "kuro", tt=4, ft=2, seed=66)
    sculpt_rock_lobe(c, 16, 21, 8, 3, 5, "stone", tt=4, ft=2, seed=77)
    # Warm orange firelight rim reflection along inner top edges of front cobbles
    c.HL(9, 21, 5, "orange", 3)
    c.HL(17, 21, 5, "orange", 3)

    cleanup_and_selout(c, emissive_mats={"yellow", "orange", "red", "cream"})
    segmented_foot_shadow(c, 4, 26, 5, h=2, seed=1)
    segmented_foot_shadow(c, 8, 28, 16, h=2, seed=4)
    segmented_foot_shadow(c, 23, 26, 5, h=2, seed=7)
    return c


# ── 8. ph-w05-fungi-spore-biolum (32x32, 2x2) ─────────────────────────────────


def paint_biolum_mushroom(
    c: MaterialCanvas,
    cx: int,
    cap_y: int,
    rx: int,
    ry: int,
    stalk_h: int,
    *,
    stalk_dx: int = 0,
    hue_mode: str = "teal",
) -> None:
    """Sculpt one 3/4 bioluminescent umbrella mushroom w/ glowing gills, spots & teal-lit stalk."""
    # Chunky 2-4px curved stalk illuminated from above by glowing gills
    sw = 4 if rx >= 7 else (3 if rx >= 5 else 2)
    sx0 = cx - sw // 2
    sy0 = cap_y + ry
    for dy in range(stalk_h):
        curve = int(round(stalk_dx * (dy / max(1.0, stalk_h - 1))))
        for dx in range(sw):
            if dy <= 1:
                mat, t = ("teal", 4) if dx < sw - 1 else ("teal", 2)
            elif dx == 0:
                mat, t = "glass", (5 if dy < stalk_h - 2 else 4)
            elif dx == sw - 1:
                mat, t = "teal", (2 if dy < stalk_h - 1 else 1)
            else:
                mat, t = "cream", (5 if dy < stalk_h // 2 else 4)
            c.P(sx0 + curve + dx, sy0 + dy, mat, t)

    # 3/4 umbrella dome cap + luminous gill underside rim
    primary = "teal" if hue_mode == "teal" else "green"
    secondary = "green" if hue_mode == "teal" else "teal"
    for dy in range(-ry, ry + 2):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            if dy <= 0:
                d = nx * nx + (ny * 1.05) ** 2
            else:
                d = nx * nx + (ny * 1.55) ** 2
            if d > 1.04:
                continue
            if dy >= ry and abs(nx) < 0.85:
                # Glowing bioluminescent gill underside
                c.P(cx + dx, cap_y + dy, "glass" if abs(dx) % 2 == 0 else primary, 5 if abs(dx) % 2 == 0 else 4)
                continue
            lit = -nx * 0.55 - ny * 0.80
            if lit > 0.42:
                c.P(cx + dx, cap_y + dy, primary, 5)
            elif lit > 0.02:
                c.P(cx + dx, cap_y + dy, primary, 4)
            elif lit > -0.35:
                c.P(cx + dx, cap_y + dy, secondary, 3)
            else:
                c.P(cx + dx, cap_y + dy, "foliage", 2 if dy < ry else 1)

    # Chunky 2x2 glowing bioluminescent spots on the 3/4 cap top plane
    c.R(cx - rx // 2, cap_y - ry // 2, 2, 2, "glass", 6)
    if rx >= 6:
        c.R(cx + 1, cap_y - ry + 2, 3, 2, "green" if hue_mode == "teal" else "glass", 5)
        c.R(cx + rx // 3, cap_y, 2, 2, "glass", 5)


def build_fungi_spore_biolum(ramps: PaletteRamps) -> MaterialCanvas:
    """ph-w05-fungi-spore-biolum (32x32): 3/4 glowing teal-and-green prehistoric umbrella mushrooms."""
    c = MaterialCanvas(32, 32, ramps)

    # Damp mossy rotting log/humus hummock base (x=4..27, y=22..27)
    for y in range(23, 28):
        inset = 2 if y == 23 else (1 if y == 27 else 0)
        for x in range(4 + inset, 28 - inset):
            cl = (x // 3 + y) % 3
            if y <= 24:
                c.P(x, y, "moss" if cl != 0 else "foliage", 4 if x < 18 else 3)
            else:
                c.P(x, y, "wood" if cl == 1 else "foliage", 2 if y < 27 else 1)

    # Rear medium green-glowing umbrella mushroom (right-back)
    paint_biolum_mushroom(c, 22, 11, 6, 4, 11, stalk_dx=-1, hue_mode="green")
    # Left medium teal-glowing umbrella mushroom
    paint_biolum_mushroom(c, 8, 13, 6, 4, 9, stalk_dx=1, hue_mode="teal")
    # Tall central hero bioluminescent umbrella mushroom
    paint_biolum_mushroom(c, 15, 7, 8, 5, 13, stalk_dx=0, hue_mode="teal")
    # Two foreground young sprout mushrooms (front-left green, front-right teal)
    paint_biolum_mushroom(c, 10, 20, 4, 3, 4, stalk_dx=0, hue_mode="green")
    paint_biolum_mushroom(c, 22, 19, 4, 3, 5, stalk_dx=0, hue_mode="teal")

    # Floating 2x2 glowing spore clusters (never 1px confetti!)
    c.R(3, 7, 2, 2, "teal", 5)
    c.P(3, 7, "glass", 6)
    c.R(26, 5, 2, 2, "green", 5)
    c.P(26, 5, "teal", 5)

    # Bioluminescent teal-green moss sheen on hummock base
    stamp_pad(c, 12, 24, 6, 3, "teal", 3)
    c.HL(13, 24, 4, "green", 4)

    cleanup_and_selout(c, emissive_mats={"glass", "teal", "green"})
    segmented_foot_shadow(c, 4, 28, 24, h=2, seed=2)
    return c


TARGETS = (
    ("ph-w05-rock-ammonite-fossil", build_rock_ammonite_fossil),
    ("ph-w05-log-giant-millipede-hollow", build_log_giant_millipede_hollow),
    ("ph-w05-stump-petrified-crystal", build_stump_petrified_crystal),
    ("ph-w05-water-geyser-hotspring", build_water_geyser_hotspring),
    ("ph-w05-water-swamp-lily-pool", build_water_swamp_lily_pool),
    ("ph-w05-craft-tribal-torch-totem", build_craft_tribal_torch_totem),
    ("ph-w05-craft-flint-campfire", build_craft_flint_campfire),
    ("ph-w05-fungi-spore-biolum", build_fungi_spore_biolum),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in TARGETS:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
