#!/usr/bin/env python3
"""FM05 fm05_b06 generator: Hollow Stump, Stepping Brook, Spring Trough, Log Apiary & Kettle Campfire.

Sprites (5):
  - fm-w05-stump-sprout-hollow   (32x32, 2x2, formClass=B)
  - fm-w05-water-stepping-brook  (64x48, 4x3, formClass=B)  [blue water animation hook]
  - fm-w05-water-spring-trough   (48x32, 3x2, formClass=B)  [blue water animation hook]
  - fm-w05-craft-log-apiary      (48x32, 3x2, formClass=B)  [bright yellow honey/hive bee hook]
  - fm-w05-craft-kettle-campfire (32x32, 2x2, formClass=B)  [vivid orange/yellow flame hook]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block."""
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
    """Sculpt a curved 2-5px 3D root, shoot, or iron bar with 45-deg top-left lighting."""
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
                if frac <= 0.34:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_stone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    tt: int = 5,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a flat-topped 3/4 stone with clear horizontal top plane, bevel, and shaded front."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        for dx in range(inset, max(inset + 2, w - inset)):
            _, t = tex_cluster(x + dx, y + dy, mat, tt, s=seed + 11, scale=3, amt=0.30)
            c.P(x + dx, y + dy, mat, max(1, min(n - 1, t)))
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)
    for dy in range(front_h):
        inset = 1 if (dy == front_h - 1 and w >= 6) else 0
        bt = sh if dy == front_h - 1 else ft
        for dx in range(inset, max(inset + 2, w - inset)):
            bias = -1 if dx >= (w * 2) // 3 else 0
            _, t = tex_cluster(x + dx, y + top_h + dy, mat, max(0, bt + bias), s=seed + 29, scale=3, amt=0.30)
            c.P(x + dx, y + top_h + dy, mat, max(0, min(n - 1, t)))


def paint_moss_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Paint a thick 3/4 moss/grass cushion with multi-tone 3px clusters."""
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = "foliage" if (h32(wx // 3, wy // 2, seed) % 3 == 0) else "moss"
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 17, scale=3, amt=0.30)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, "moss", 5)


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/pavement tones."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("ink", 1) if band == 1 else ("pavement", 0))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas) -> None:
    """Remove 1px isolated confetti and apply directional bottom-right sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None:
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
    cy_mid = c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in ("ink", "yellow", "orange"):
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e or (rt_e and not up_e and y >= cy_mid):
                floor_t = 1 if (x // 3) % 2 == 0 else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))


def build_stump_sprout_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-stump-sprout-hollow (32x32): 3/4 hollow mossy stump sprouting shoots & red mushrooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Weathered 3/4 oak stump trunk & spreading mossy roots (x=4..27, y=12..28)
    for y in range(13, 28):
        flare = max(0, (y - 20)) // 2
        xl, xr = 6 - flare, 25 + flare
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if ((x // 3 + y // 4) % 4 == 0) and 0.16 < fx < 0.84:
                c.P(x, y, "darkwood", 1 if fx < 0.6 else 0)
            elif fx < 0.28:
                c.P(x, y, "cedar" if y < 22 else "wood", 4)
            elif fx < 0.60:
                c.P(x, y, "wood", 3 if (x + y) // 3 % 2 == 0 else 2)
            else:
                c.P(x, y, "darkwood" if fx > 0.82 else "wood", 1)

    c.R(11, 25, 4, 3, "darkwood", 0)
    thick_limb(c, [(8, 22, 4), (4, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(16, 23, 4), (16, 28, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(23, 22, 4), (27, 27, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 2. Wide 3/4 horizontal hollow rim + deep shaded hollow interior (center=(15.5, 13.5))
    for y in range(9, 19):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 13.5) / 4.4
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.56:
                    # 3/4 weathered sapwood rim
                    c.P(x, y, "straw" if (dy > 0.3 and dx < 0.4) else "cedar", 5 if dy > 0.2 else 4)
                else:
                    # Deep hollow cavity showing shaded inner back wall at top & dark void below
                    if dy < -0.15:
                        c.P(x, y, "darkwood", 2 if dx > 0 else 1)
                    else:
                        c.P(x, y, "ink" if (x + y) // 2 % 2 == 0 else "darkwood", 0)

    # 3. Velvet moss pads draping over the hollow rim & left shoulder
    paint_moss_pad(c, 6, 10, 9, 5, seed=31)
    paint_moss_pad(c, 18, 9, 7, 4, seed=47)
    paint_moss_pad(c, 5, 22, 6, 4, seed=59)

    # 4. Young green shoots sprouting vigorously from inside the hollow & left rim
    thick_limb(c, [(14, 14, 2), (13, 8, 2), (11, 4, 2)], "green", "foliage", "foliage", lit_t=5, mid_t=4, shd_t=2)
    stamp_pad(c, 7, 3, 5, 3, "green", 5)
    c.HL(8, 5, 4, "foliage", 3)
    stamp_pad(c, 13, 5, 5, 3, "foliage", 6)
    c.HL(13, 7, 4, "green", 3)

    thick_limb(c, [(18, 14, 2), (20, 10, 2)], "green", "foliage", "foliage", lit_t=5, mid_t=3, shd_t=2)
    stamp_pad(c, 19, 8, 5, 3, "green", 4)
    c.HL(20, 8, 3, "green", 5)

    # 5. Charming tiny red-capped toadstools nestled by front-right root pocket
    # Larger mushroom (x=21..26, y=21..26)
    c.R(23, 24, 2, 3, "cream", 5)
    c.HL(22, 21, 4, "red", 4)
    c.HL(21, 22, 6, "red", 3)
    c.HL(22, 21, 2, "white", 6)
    c.HL(21, 23, 6, "red", 2)
    # Smaller companion mushroom (x=26..29, y=24..27)
    c.R(27, 26, 2, 2, "cream", 4)
    c.HL(26, 24, 3, "red", 4)
    c.HL(26, 25, 4, "red", 3)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 27, 8, h=2, seed=4)
    clustered_foot_shadow(c, 9, 28, 15, h=2, seed=8)
    clustered_foot_shadow(c, 22, 27, 8, h=2, seed=12)
    return c


def build_water_stepping_brook(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-water-stepping-brook (64x48): 3/4 sparkling blue brook pool with 3 flat stepping stones & grassy banks."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Sparkling blue meadow brook pool filling central diagonal basin (rich blue water animation pixels!)
    for y in range(6, 43):
        xl = 4 + max(0, (16 - y) // 2)
        xr = 59 - max(0, (y - 31) // 2)
        for x in range(xl, xr + 1):
            band = ((x + y * 2) // 4 + h32(x // 4, y // 3, 19) % 2) % 4
            tone = 2 if y < 12 else (4 if band == 0 else (3 if band in (1, 2) else 5))
            c.P(x, y, "blue", tone)

    # Flowing water current & sky reflection ribbons (2-5px stepped clusters)
    for rx, ry, rw in ((14, 15, 6), (28, 12, 7), (44, 15, 6), (11, 29, 6), (27, 33, 8), (43, 29, 6)):
        c.R(rx, ry, rw, 2, "glass", 5)
        c.HL(rx + 1, ry, max(2, rw - 2), "coolwhite", 5)

    # 2. Upper 3/4 grassy meadow stream bank + visible 3/4 earthen/stone bank wall thickness!
    for x in range(3, 61):
        bank_y = 9 + int(round(math.sin(x * 0.12) * 2.2))
        # Grassy 3/4 top shelf
        for y in range(2, bank_y):
            if (x < 6 or x > 57) and y < 4:
                continue
            mat = "green" if ((x // 4 + y // 2) % 3 == 0) else ("lawn" if (x // 3) % 2 == 0 else "foliage")
            base = 5 if y < 5 else 4
            _, t = tex_cluster(x, y, mat, base, s=31, scale=3, amt=0.30)
            c.P(x, y, mat, max(2, min(c.ramp_len(mat) - 1, t)))
        # Visible 3px 3/4 vertical earthen & fieldstone bank drop into the water
        c.P(x, bank_y, "moss", 3 if (x // 3) % 2 == 0 else 2)
        c.P(x, bank_y + 1, "soil", 3 if (x // 4) % 2 == 0 else 2)
        c.P(x, bank_y + 2, "soil", 1)
        c.P(x, bank_y + 3, "blue", 1 if (x // 3) % 2 == 0 else 2)

    # Upper bank river cobbles & meadow wildflowers
    sculpt_stone_34(c, 5, 7, 10, 4, 3, "stone", tt=5, ft=2, seed=13)
    sculpt_stone_34(c, 48, 6, 11, 4, 3, "flagstone", tt=4, ft=2, seed=27)
    for fx, fy, col in ((18, 4, "yellow"), (25, 5, "white"), (40, 4, "pink")):
        c.R(fx, fy, 3, 2, col, 5)
        c.HL(fx + 1, fy + 1, 2, "yellow" if col != "yellow" else "orange", 4)

    # 3. THREE distinct flat-topped 3/4 stepping stones staggered across the blue brook pool
    stepping_specs = (
        (12, 19, 13, 6, 4, "stone", 41),
        (26, 22, 14, 6, 4, "concrete", 53),
        (41, 18, 13, 6, 4, "stone", 67),
    )
    for sx, sy, sw, st_h, sf_h, smat, sseed in stepping_specs:
        # Upstream & wrap-around white-blue water foam skirt
        stamp_pad(c, sx - 2, sy + 1, sw + 4, st_h + sf_h, "blue", 4)
        c.R(sx - 1, sy, max(4, sw // 2), 2, "coolwhite", 5)
        c.HL(sx + 1, sy + st_h + sf_h, sw - 2, "glass", 5)
        c.HL(sx + 3, sy + st_h + sf_h, max(3, sw // 2), "coolwhite", 5)
        # Flat 3/4 stepping stone body (60% wide flat horizontal top plane!)
        sculpt_stone_34(c, sx, sy, sw, st_h, sf_h, smat, tt=5, ft=2, seed=sseed)
        c.HL(sx + 1, sy + st_h + sf_h - 1, sw - 2, "pavement", 1)  # wet dark waterline
        paint_moss_pad(c, sx + 1, sy + 1, 5, 3, seed=sseed + 5)

    # 4. Foreground lower-left & lower-right grassy meadow shore banks framing the brook
    for bx0, bx1, seed_b in ((3, 24, 71), (39, 60, 83)):
        for x in range(bx0, bx1):
            top_y = 36 + int(round(math.cos(x * 0.15) * 1.8))
            c.P(x, top_y - 1, "glass", 4 if (x // 3) % 2 == 0 else 5)
            for y in range(top_y, 44):
                mat = "green" if ((x // 3 + y // 2) % 3 == 0) else "foliage"
                base = 5 if y <= top_y + 2 else (3 if y < 42 else 2)
                _, t = tex_cluster(x, y, mat, base, s=seed_b, scale=3, amt=0.30)
                c.P(x, y, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    sculpt_stone_34(c, 22, 37, 9, 4, 3, "flagstone", tt=4, ft=2, seed=91)
    sculpt_stone_34(c, 33, 38, 8, 3, 3, "stone", tt=5, ft=2, seed=97)
    c.R(8, 39, 3, 2, "pink", 5)
    c.R(51, 39, 3, 2, "yellow", 5)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 44, 56, h=2, seed=5)
    return c


def build_water_spring_trough(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-water-spring-trough (48x32): 3/4 carved hollow log spring trough overflowing with clear water."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Left mossy spring rock & angled wooden bamboo/cedar feed spout (x=3..15, y=3..18)
    sculpt_stone_34(c, 2, 7, 11, 5, 8, "stone", tt=4, ft=2, seed=15)
    paint_moss_pad(c, 3, 6, 8, 4, seed=21)
    thick_limb(c, [(4, 4, 3), (9, 6, 3), (14, 8, 3)], "straw", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2, horiz=True)
    c.R(13, 7, 2, 3, "darkwood", 1)
    # Pouring blue spring water jet from spout into trough!
    c.R(14, 9, 3, 6, "blue", 4)
    c.VL(14, 9, 5, "coolwhite", 5)
    c.R(13, 14, 5, 2, "coolwhite", 5)

    # 2. Notched cross-log cradles & wet cobble splash pad under trough
    c.R(11, 23, 5, 5, "darkwood", 2)
    c.VL(11, 23, 5, "wood", 4)
    c.R(34, 23, 5, 5, "darkwood", 1)
    c.VL(34, 23, 5, "wood", 3)
    sculpt_stone_34(c, 19, 24, 12, 3, 3, "ibushi", tt=4, ft=2, seed=33)

    # 3. Carved hollow oak log trough (x=7..43, y=9..24): thick 3/4 wooden walls + blue water interior!
    # Back 3/4 log rim (y=9..11)
    for x in range(8, 43):
        c.P(x, 9, "cedar", 4 if (x // 4) % 2 == 0 else 3)
        c.P(x, 10, "floorwood", 5 if (x // 5) % 2 == 0 else 4)
        c.P(x, 11, "wood", 2)

    # Left & right thick sawn log end-walls (3/4 perspective)
    for ex0, ex1, lit_b in ((7, 11, True), (39, 44, False)):
        for y in range(10, 24):
            for x in range(ex0, ex1):
                if y < 17:
                    c.P(x, y, "straw" if lit_b else "cha", 5 if x == ex0 else 4)
                else:
                    c.P(x, y, "wood", 3 if lit_b else 1)

    # Wide 3/4 interior water basin (x=11..39, y=11..17) filled with sparkling blue water!
    for y in range(11, 18):
        for x in range(11, 39):
            band = ((x + y) // 3 + h32(x // 3, y // 2, 49) % 2) % 3
            tone = 3 if y == 11 else (5 if band == 0 else (4 if band == 1 else 3))
            c.P(x, y, "blue", tone)
    # Concentric ripple rings around pouring water jet
    c.HL(12, 13, 8, "glass", 5)
    c.HL(13, 16, 7, "coolwhite", 5)
    c.HL(24, 13, 6, "coolwhite", 5)
    c.HL(29, 15, 6, "glass", 5)

    # Front 3/4 wooden rim bevel (y=17..18) + shaded bark front cylinder (y=18..24)
    for x in range(8, 43):
        c.P(x, 17, "cedar", 5 if (x // 4) % 3 != 0 else 4)
        for y in range(18, 25):
            if (x in (8, 42)) and y == 24:
                continue
            furrow = ((x // 4 + y // 2) % 4 == 0) and y in (20, 22)
            if furrow:
                c.P(x, y, "darkwood", 1)
            else:
                base = 3 if y <= 20 else (2 if y <= 22 else 1)
                _, t = tex_cluster(x, y, "wood", base, s=61, scale=4, amt=0.30)
                c.P(x, y, "wood", max(0, min(5, t)))

    # 4. Overflow cascade spilling over front-center lip into wet splash pool!
    c.R(23, 17, 5, 8, "blue", 4)
    c.VL(24, 17, 8, "coolwhite", 5)
    c.VL(26, 18, 7, "glass", 5)
    c.R(21, 25, 9, 2, "blue", 4)
    c.HL(22, 25, 6, "coolwhite", 5)

    # Damp moss & water-grass accents flanking the trough
    paint_moss_pad(c, 9, 17, 6, 3, seed=73)
    paint_moss_pad(c, 35, 23, 8, 4, seed=85)

    polish_canvas(c)
    clustered_foot_shadow(c, 3, 21, 7, h=2, seed=3)
    clustered_foot_shadow(c, 9, 27, 34, h=2, seed=7)
    return c


def paint_beehive_unit(c: MaterialCanvas, x: int, y: int, w: int, roof_h: int, body_h: int, *, seed: int = 1) -> None:
    """Sculpt one 3/4 straw-thatched wooden beehive dripping bright golden yellow honey."""
    # 1. Carved 3/4 wooden hive box/log body underneath straw roof overhang
    bx, bw = x + 2, w - 4
    by = y + roof_h - 1
    c.box3(bx, by, bw, 3, body_h, "cedar", tt=4, ft=3, seed=seed)
    # Horizontal timber hive super seam & right shadow
    c.HL(bx, by + 3 + body_h // 2, bw, "wood", 2)
    c.R(bx + bw - 3, by + 3, 3, body_h, "wood", 1)

    # Dark entrance slot + wooden landing board
    sx = bx + bw // 2 - 2
    sy = by + 3 + body_h - 4
    c.R(sx, sy, 4, 2, "ink", 0)
    c.HL(sx - 1, sy + 2, 6, "floorwood", 5)

    # 2. Thick conical/domed 3/4 coiled golden straw skep roof (clear sunlit top-left & horizontal bands!)
    for dy in range(roof_h):
        frac = dy / max(1.0, float(roof_h - 1))
        cur_w = max(4, int(round(4 + (w - 4) * (frac ** 0.72))))
        rx0 = x + (w - cur_w) // 2
        coil_tier = dy // 2
        for dx in range(cur_w):
            fx = dx / max(1, cur_w - 1)
            is_seam = (dy % 2 == 1 and dy > 1)
            use_yel = (coil_tier + dx // 3) % 2 == 0
            mat = "yellow" if use_yel else "straw"
            if is_seam:
                tone = 3 if fx < 0.55 else 2
            elif fx < 0.36:
                tone = 5
            elif fx < 0.72:
                tone = 4
            else:
                tone = 2
            c.P(rx0 + dx, y + dy, mat, tone)
    # Top straw finial knot + roof overhang shadow onto hive body
    c.R(x + w // 2 - 1, y - 1, 3, 2, "yellow", 5)
    c.HL(bx, by + 1, bw, "wood", 1)

    # 3. Thick glossy golden YELLOW honey drips oozing under the roof & landing ledge (bee hook!)
    c.R(bx + 1, by + 2, 3, 3, "yellow", 5)
    c.P(bx + 2, by + 4, "orange", 4)
    c.R(sx - 1, sy + 2, 3, 3, "yellow", 5)
    c.HL(sx + 1, sy + 3, 3, "yellow", 4)


def build_craft_log_apiary(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-craft-log-apiary (48x32): 3/4 pair of straw-roofed wooden beehives dripping honey + bees."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Clover & meadow foliage backdrop behind timber apiary stand
    paint_moss_pad(c, 3, 19, 10, 6, seed=11)
    paint_moss_pad(c, 35, 20, 10, 6, seed=23)

    # 2. Raised 3/4 timber apiary bench (x=4..44, y=22..28) with clear 3px plank top plane
    c.box3(4, 22, 40, 3, 3, "floorwood", tt=4, ft=2, seed=37)
    for lx in (7, 22, 38):
        c.R(lx, 25, 3, 4, "wood", 2)
        c.VL(lx, 25, 4, "cedar", 4)

    # 3. Pair of staggered 3/4 straw-roofed wooden beehives dripping golden honey
    paint_beehive_unit(c, 5, 5, 19, roof_h=9, body_h=9, seed=41)
    paint_beehive_unit(c, 24, 7, 19, roof_h=8, body_h=8, seed=59)

    # Small golden honey pot resting between the hives on the stand
    c.R(21, 19, 5, 5, "cha", 5)
    c.HL(21, 19, 5, "yellow", 5)
    c.HL(22, 20, 3, "yellow", 4)
    c.VL(25, 20, 4, "cha", 2)

    # 4. Chunky orbiting honeybees (bright yellow + darkwood stripe + coolwhite wing glint)
    for bx, by in ((3, 6), (23, 3), (42, 6)):
        c.HL(bx, by, 2, "coolwhite", 5)
        c.HL(bx, by + 1, 2, "yellow", 5)
        c.P(bx + 2, by + 1, "darkwood", 1)

    # White/pink clover blossoms at bench feet
    c.R(5, 25, 3, 2, "pink", 5)
    c.R(39, 25, 3, 2, "white", 6)

    polish_canvas(c)
    clustered_foot_shadow(c, 4, 28, 40, h=2, seed=6)
    return c


def build_craft_kettle_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-craft-kettle-campfire (32x32): 3/4 stone-ring campfire with flickering orange flame & iron tea kettle."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back half of 3/4 stone fire ring (y=17..23) + glowing ember bed
    sculpt_stone_34(c, 7, 18, 6, 3, 3, "flagstone", tt=4, ft=2, seed=11)
    sculpt_stone_34(c, 13, 17, 6, 3, 3, "stone", tt=4, ft=2, seed=17)
    sculpt_stone_34(c, 19, 18, 6, 3, 3, "flagstone", tt=4, ft=2, seed=23)
    c.R(9, 20, 14, 6, "darkwood", 1)
    c.R(11, 21, 10, 4, "maple", 4)

    # Crossed charred firewood logs sticking out of stone ring
    thick_limb(c, [(7, 25, 3), (15, 22, 3), (24, 20, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(8, 20, 3), (16, 22, 3), (25, 25, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 2. Vivid flickering 3/4 orange & yellow campfire flames (chunky 2-4px tongues, y=14..24)
    stamp_pad(c, 10, 18, 12, 6, "red", 4)
    stamp_pad(c, 11, 16, 10, 7, "orange", 4)
    c.R(12, 15, 3, 5, "orange", 5)
    c.R(16, 14, 4, 6, "orange", 5)
    c.R(13, 17, 6, 5, "yellow", 4)
    c.R(14, 16, 4, 5, "yellow", 5)
    c.HL(15, 19, 3, "cream", 6)

    # 3. Front half of 3/4 fieldstone ring (clear horizontal 3/4 stone tops catching warm firelight!)
    sculpt_stone_34(c, 4, 21, 6, 3, 4, "stone", tt=5, ft=2, seed=31)
    sculpt_stone_34(c, 22, 21, 6, 3, 4, "pavement", tt=4, ft=2, seed=37)
    sculpt_stone_34(c, 9, 23, 7, 3, 4, "stone", tt=5, ft=3, seed=43)
    sculpt_stone_34(c, 16, 23, 7, 3, 4, "flagstone", tt=5, ft=2, seed=49)
    # Warm firelight rim on inner back edge of front stones
    c.HL(11, 23, 10, "orange", 4)

    # 4. Rustic iron tripod/A-frame spit & plump 3/4 cast-iron tea kettle suspended above flame
    thick_limb(c, [(9, 4, 2), (5, 15, 2), (2, 27, 2)], "steel", "kuro", "kuro", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 4, 2), (26, 15, 2), (29, 27, 2)], "steel", "kuro", "kuro", lit_t=4, mid_t=2, shd_t=1)
    c.R(8, 4, 16, 2, "steel", 4)
    c.HL(8, 4, 16, "steel", 6)
    c.R(15, 5, 2, 3, "kuro", 3)  # iron hanging hook

    # Plump 3/4 iron tea kettle (x=11..21, y=7..15) + arched bail handle + left spout + steam puff
    c.HL(13, 6, 6, "kuro", 4)
    c.VL(12, 7, 3, "kuro", 4)
    c.VL(19, 7, 3, "kuro", 2)
    # Kettle 3/4 top shoulder & round lid
    c.R(12, 9, 8, 2, "steel", 5)
    c.R(14, 8, 4, 2, "steel", 6)
    # Kettle body cylinder
    for y in range(11, 15):
        for x in range(11, 21):
            fx = (x - 11) / 9.0
            if y == 14 and x in (11, 20):
                continue
            if y == 14 and 13 <= x <= 18:
                # Warm orange firelight reflected on kettle belly!
                c.P(x, y, "orange", 3 if fx < 0.6 else 2)
            elif fx < 0.32:
                c.P(x, y, "steel", 5)
            elif fx < 0.70:
                c.P(x, y, "ibushi", 3)
            else:
                c.P(x, y, "kuro", 2)
    # Angled kettle spout on left + 3x2 white steam puff
    c.R(9, 10, 2, 3, "steel", 5)
    c.R(8, 9, 2, 2, "steel", 6)
    c.R(6, 6, 3, 2, "coolwhite", 5)
    c.R(5, 4, 3, 2, "white", 6)

    polish_canvas(c)
    clustered_foot_shadow(c, 2, 27, 28, h=2, seed=9)
    return c


BUILDERS = (
    ("fm-w05-stump-sprout-hollow", build_stump_sprout_hollow),
    ("fm-w05-water-stepping-brook", build_water_stepping_brook),
    ("fm-w05-water-spring-trough", build_water_spring_trough),
    ("fm-w05-craft-log-apiary", build_craft_log_apiary),
    ("fm-w05-craft-kettle-campfire", build_craft_kettle_campfire),
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS:
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
