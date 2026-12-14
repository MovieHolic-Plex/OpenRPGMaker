#!/usr/bin/env python3
"""occult_zombie oz05_b12 micro-batch generator (4 forest logs & ritual stump).

OPRN v5 + Derek Yu v3.1 craft mode:
- Locked palette: harness/object-gen-v2/palettes/occult-zombie.json (zero #000000)
- Multi-lobed 3D clay volumes lit 45 deg top-left, open sunlit crowns (sel-out)
- Contiguous 3-8px value clusters (zero 1px random confetti / dithering)
- Chunky >=2-5px roots/stalks/wax/talismans & clear 30-45% 3/4 top planes
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b12/pieces"


def macro_step(wx: int, wy: int, scale: int = 3, seed: int = 7) -> int:
    """Deterministic 3-4px block cluster offset (-1, 0, +1) with zero 1px speckle."""
    v = h32(wx // scale, wy // scale, seed) % 9
    return -1 if v in (0, 1) else (1 if v in (7, 8) else 0)


def clay_lobes(
    mc: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    base: int = 3,
    seed: int = 11,
    light: tuple[float, float] = (-0.62, -0.78),
    open_crown: bool = True,
) -> None:
    """Sculpt overlapping elliptical 3D clay lobes with directional sel-out."""
    n = mc.ramp_len(mat)
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x + 0.5 - cx) / max(rx, 0.1)
                dy = (y + 0.5 - cy) / max(ry, 0.1)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (dx * light[0] + dy * light[1]) * 0.82 + nz * 0.42
        v = lit + macro_step(x + k * 5, y + k * 3, scale=3, seed=seed + k) * 0.22
        dt = 2 if v > 0.68 else 1 if v > 0.30 else 0 if v > -0.10 else -1 if v > -0.45 else -2
        mc.P(x, y, mat, max(1 if open_crown and dy < 0 else 0, min(n - 1, base + dt)))

    for (x, y), (k, _, _, d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0)):
            nb = pts.get((x + ox, y + oy))
            if nb and nb[0] < k and d > 0.58:
                g = mc.get(x + ox, y + oy)
                if g:
                    mc.P(x + ox, y + oy, g[0], max(0, g[1] - 2))

    for (x, y), (_, _, dy, _) in pts.items():
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        g = mc.get(x, y)
        if not g or not (up_out or dn_out or lf_out or rt_out):
            continue
        if dn_out and not up_out:
            mc.P(x, y, mat, 0 if dy > 0.55 else 1)
        elif rt_out and not lf_out and dy >= -0.15:
            mc.P(x, y, mat, min(g[1], 1))
        elif (up_out or lf_out) and open_crown:
            mc.P(x, y, mat, max(2, g[1]))


def chunky_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float]],
    mat: str,
    *,
    r0: float = 2.2,
    r1: float = 1.3,
    base: int = 3,
) -> None:
    """Sculpt a 2-5px thick tapered 3D root/branch with top-left highlight & bottom-right shade."""
    n = mc.ramp_len(mat)
    total = max(1, len(pts) - 1)
    visited: dict[tuple[int, int], tuple[float, float]] = {}
    for idx in range(total):
        (x0, y0), (x1, y1) = pts[idx], pts[idx + 1]
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        for s in range(steps + 1):
            u = (idx + s / steps) / total
            cx, cy = x0 + (x1 - x0) * (s / steps), y0 + (y1 - y0) * (s / steps)
            rad = r0 + (r1 - r0) * u
            ir = int(math.ceil(rad + 0.5))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist2 = dx * dx + dy * dy
                    if dist2 <= rad * rad:
                        px, py = int(round(cx)) + dx, int(round(cy)) + dy
                        prev = visited.get((px, py))
                        if prev is None or dist2 < prev[0]:
                            visited[(px, py)] = (dist2, (-0.65 * dx - 0.75 * dy) / max(rad, 0.8))
    for (px, py), (_, lit) in visited.items():
        dt = 1 if lit > 0.28 else (0 if lit > -0.25 else -1 if lit > -0.62 else -2)
        mc.P(px, py, mat, max(0, min(n - 1, base + dt)))


def draw_mushroom(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    stalk_h: int,
    *,
    cap_mat: str = "red",
    stalk_mat: str = "kinari",
    spot_mat: str | None = "pink",
) -> None:
    """3/4 chunky mushroom: 2-3px lit/shaded stalk + 3/4 cap plane + dark gill underside."""
    if stalk_h > 0:
        sw = 3 if rx >= 3.4 else 2
        sx = cx - sw // 2
        for dy in range(stalk_h):
            py = int(cy + ry * 0.55) + dy
            for dx in range(sw):
                t = 3 if dx == 0 else (4 if dx == 1 and sw == 3 else 1)
                if not mc.on(sx + dx - 1, py) and dx == 0:
                    t = 2  # crisp material sel-out against bright backgrounds
                mc.P(sx + dx, py, stalk_mat, max(1, t - (1 if dy == 0 else 0)))

    cn = mc.ramp_len(cap_mat)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x + 0.5 - cx) / max(rx, 0.5)
            dy = (y + 0.5 - cy) / max(ry, 0.5)
            eff_dy = dy * (1.25 if dy > 0.2 else 0.95)
            if dx * dx + eff_dy * eff_dy <= 1.0:
                if dy > 0.50:
                    t = 0 if dx > 0 else 1
                else:
                    lit = -0.62 * dx - 0.78 * dy
                    t = 4 if lit > 0.40 else 3 if lit > -0.02 else 2 if lit > -0.42 else 1
                mc.P(x, y, cap_mat, min(cn - 1, t))
    if spot_mat and rx >= 3.3:
        mc.R(cx - 2, cy - 1, 2, 2, spot_mat, min(mc.ramp_len(spot_mat) - 1, 4))


def paint_log_body(
    mc: MaterialCanvas,
    x0: int,
    x1: int,
    y_fn,
    *,
    top_h: int,
    front_h: int,
    top_mat: str = "wood",
    front_mat: str = "darkwood",
    top_base: int = 4,
    front_base: int = 2,
    seed: int = 17,
) -> None:
    """Sculpt a 3/4 fallen trunk with a clear ~40% top plane, bevel ridge, and furrowed bark flank."""
    tn, fn = mc.ramp_len(top_mat), mc.ramp_len(front_mat)
    for x in range(x0, x1):
        yt = int(round(y_fn(x)))
        for dy in range(top_h):
            _, ct = tex_cluster(x, yt + dy, top_mat, top_base, s=seed, scale=4, amt=0.34)
            if dy == 0:
                ct = max(2, top_base - 1)
            elif dy == top_h - 1:
                ct = min(tn - 1, top_base + 1)
            mc.P(x, yt + dy, top_mat, max(2, min(tn - 1, ct)))
        for dy in range(front_h):
            ridge = h32(x // 4, dy // 2, seed + 31) % 6
            if dy == 0:
                t = max(1, front_base - 1) if ridge < 2 else front_base
            elif dy >= front_h - 2:
                t = 0 if dy == front_h - 1 else 1
            else:
                dt = 1 if (dy <= 2 and ridge >= 4) else (-1 if ridge == 0 else 0)
                t = max(1, min(fn - 1, front_base + dt))
            mc.P(x, yt + top_h + dy, front_mat, t)


def gen_uprooted_tomb(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-log-uprooted-tomb (64x48): Storm-felled 3/4 tree exposing tomb bricks & red fungi."""
    mc = MaterialCanvas(64, 48, ramps)

    # 1. Fallen 3/4 mountain trunk extending right (x=23..58)
    paint_log_body(
        mc, 23, 57, lambda x: 18.0 + (x - 23) * 0.11,
        top_h=6, front_h=9, top_mat="wood", front_mat="darkwood",
        top_base=4, front_base=2, seed=21,
    )
    chunky_limb(mc, [(38, 19), (41, 15), (44, 13)], "wood", r0=2.6, r1=1.8, base=3)
    mc.R(43, 12, 3, 2, "cedar", 5)
    mc.P(45, 13, "wood", 2)
    chunky_limb(mc, [(44, 33), (48, 37), (52, 39)], "darkwood", r0=2.3, r1=1.4, base=2)

    # Splintered right heartwood end (x=54..61)
    for j, (sx, sw, mat, t) in enumerate([
        (54, 6, "cedar", 4), (55, 7, "cedar", 5), (54, 5, "wood", 3),
        (55, 6, "darkwood", 1), (54, 7, "cedar", 4), (55, 5, "floorwood", 3), (54, 4, "darkwood", 1),
    ]):
        mc.R(sx, 22 + j * 2, sw, 2, mat, t)
        mc.P(sx + sw - 1, 23 + j * 2, "darkwood", 1)

    # 2. Torn massive 3/4 rootball earth/bark mound on left (8 clay lobes)
    clay_lobes(
        mc,
        [
            (16, 12, 7.5, 5.5), (10, 18, 6.0, 6.5), (22, 17, 6.5, 6.0), (8, 27, 5.5, 6.5),
            (17, 26, 8.0, 7.5), (24, 28, 6.0, 6.5), (13, 34, 7.5, 5.5), (22, 35, 6.5, 5.0),
        ],
        "soil", base=3, seed=41, open_crown=True,
    )

    # 3. Exposed grey tomb masonry & weathered burial bricks inside torn rootball
    mc.box3(10, 14, 11, 4, 5, "stone", tt=4, ft=2, seed=5)
    mc.P(10, 14, "soil", 2)  # chipped stone corner embedded in soil
    mc.box3(8, 22, 7, 3, 5, "flagstone", tt=4, ft=2, seed=9)
    mc.box3(16, 23, 8, 3, 5, "stone", tt=4, ft=2, seed=13)
    mc.box3(11, 30, 9, 4, 4, "flagstone", tt=3, ft=1, seed=17)
    mc.box3(21, 35, 8, 3, 4, "stone", tt=4, ft=2, seed=23)
    mc.VL(15, 16, 6, "stone", 0)
    mc.P(16, 19, "stone", 1)

    # 4. Chunky gnarled torn roots gripping over & around the exposed tomb stones
    chunky_limb(mc, [(17, 7), (13, 10), (9, 14), (6, 20)], "wood", r0=2.3, r1=1.4, base=4)
    chunky_limb(mc, [(23, 10), (21, 16), (19, 21), (26, 25)], "wood", r0=2.4, r1=1.5, base=3)
    chunky_limb(mc, [(11, 27), (7, 33), (4, 38)], "darkwood", r0=2.2, r1=1.3, base=3)
    chunky_limb(mc, [(19, 32), (16, 37), (13, 41)], "darkwood", r0=2.3, r1=1.4, base=2)
    chunky_limb(mc, [(26, 29), (30, 34), (33, 38)], "darkwood", r0=2.4, r1=1.4, base=2)

    # 5. Blue-green forest moss cushions & crimson fungi clusters
    clay_lobes(
        mc, [(17, 9, 4.5, 2.8), (28, 19, 5.2, 2.8), (33, 20, 4.2, 2.5), (13, 14, 3.2, 2.0)],
        "foliage", base=3, seed=63, open_crown=True,
    )
    draw_mushroom(mc, 24, 29, 3.6, 2.2, 3, cap_mat="red", stalk_mat="kinari", spot_mat="pink")
    draw_mushroom(mc, 28, 32, 2.8, 1.8, 2, cap_mat="red", stalk_mat="kinari", spot_mat=None)
    draw_mushroom(mc, 45, 29, 3.4, 2.0, 2, cap_mat="red", stalk_mat="cream", spot_mat="pink")
    draw_mushroom(mc, 49, 31, 2.5, 1.6, 2, cap_mat="maple", stalk_mat="cream", spot_mat=None)

    # 6. Grounded 2px opaque contact shadow hugging trunk & rootball
    for x in range(28, 56):
        yb = int(round(18.0 + (x - 23) * 0.11)) + 15
        mc.foot_shadow(x, yb, 2, h=2, mat="ink", t=0)
    mc.foot_shadow(4, 39, 29, h=2, mat="ink", t=0)
    mc.foot_shadow(12, 41, 18, h=2, mat="ink", t=0)
    return mc


def gen_bloodcap_nurse(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-log-bloodcap-nurse (48x32): Rotting darkwood log with crimson mushrooms & pale lichen."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Damp rotting 3/4 darkwood nurse log (x=5..44, y=12..26)
    y_log = lambda x: 12.0 + (x - 5) * 0.04
    paint_log_body(
        mc, 7, 43, y_log,
        top_h=6, front_h=8, top_mat="darkwood", front_mat="darkwood",
        top_base=4, front_base=2, seed=77,
    )
    for x in range(11, 39):
        yt = int(round(y_log(x))) + 2
        mc.P(x, yt, "darkwood", 1)
        mc.P(x, yt + 1, "darkwood", 2 if (x // 3) % 2 else 1)

    # Left 3/4 angled hollow/rotted cross-section & right weathered taper
    clay_lobes(mc, [(7, 19, 4.2, 6.4)], "wood", base=3, seed=19, open_crown=True)
    clay_lobes(mc, [(7, 19, 2.5, 4.2)], "darkwood", base=1, seed=23, open_crown=False)
    mc.R(6, 18, 2, 4, "ink", 0)
    clay_lobes(mc, [(42, 20, 3.6, 5.2)], "darkwood", base=2, seed=29, open_crown=True)
    chunky_limb(mc, [(15, 24), (13, 26), (10, 27)], "darkwood", r0=2.1, r1=1.3, base=2)
    chunky_limb(mc, [(33, 24), (36, 26), (39, 27)], "darkwood", r0=2.2, r1=1.3, base=2)

    # 2. Multi-lobed pale crusty lichen mats hugging damp bark shoulders
    clay_lobes(
        mc,
        [
            (11, 17, 2.5, 1.6), (13, 18, 2.3, 1.5),
            (25, 18, 2.8, 1.7), (28, 19, 2.4, 1.5),
            (37, 17, 2.6, 1.6), (39, 16, 2.1, 1.4),
        ],
        "midori", base=5, seed=83, open_crown=True,
    )

    # 3. Clusters of crimson bloodcap mushrooms rooted cleanly into the damp rot trough
    draw_mushroom(mc, 19, 8, 4.2, 2.6, 4, cap_mat="red", stalk_mat="kinari", spot_mat="pink")
    draw_mushroom(mc, 14, 10, 3.2, 2.0, 3, cap_mat="red", stalk_mat="kinari", spot_mat=None)
    draw_mushroom(mc, 23, 11, 2.9, 1.8, 3, cap_mat="maple", stalk_mat="cream", spot_mat=None)
    draw_mushroom(mc, 32, 9, 3.8, 2.4, 4, cap_mat="red", stalk_mat="kinari", spot_mat="pink")
    draw_mushroom(mc, 36, 12, 2.8, 1.8, 3, cap_mat="red", stalk_mat="cream", spot_mat=None)
    draw_mushroom(mc, 21, 22, 3.2, 2.0, 3, cap_mat="red", stalk_mat="kinari", spot_mat=None)
    draw_mushroom(mc, 25, 24, 2.5, 1.6, 2, cap_mat="maple", stalk_mat="cream", spot_mat=None)

    # 4. Grounded 2px opaque contact shadow
    mc.foot_shadow(5, 26, 39, h=2, mat="ink", t=0)
    mc.foot_shadow(9, 27, 31, h=2, mat="ink", t=0)
    return mc


def gen_stump_candle_altar(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-stump-candle-altar (32x32): Flat-cut ritual stump with white candles & red talisman."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Vertical furrowed bark trunk body & flaring chunky buttress roots
    for y in range(13, 27):
        for x in range(6, 26):
            nx = (x - 15.5) / 10.0
            furrow = h32(x // 2, y // 4, 53) % 5
            mat = "wood" if nx < 0.35 else "darkwood"
            t = (4 if furrow >= 3 else 3) if nx < -0.3 else ((3 if furrow >= 2 else 2) if nx < 0.35 else (2 if furrow >= 2 else 1))
            mc.P(x, y, "darkwood" if y >= 25 else mat, 1 if y >= 25 else t)

    chunky_limb(mc, [(8, 21), (5, 24), (3, 27)], "wood", r0=2.4, r1=1.5, base=3)
    chunky_limb(mc, [(11, 22), (10, 25), (8, 28)], "wood", r0=2.3, r1=1.5, base=3)
    chunky_limb(mc, [(20, 22), (22, 25), (23, 28)], "darkwood", r0=2.3, r1=1.5, base=2)
    chunky_limb(mc, [(23, 20), (26, 24), (28, 27)], "darkwood", r0=2.4, r1=1.4, base=2)
    clay_lobes(mc, [(7, 25, 2.5, 1.8), (24, 25, 2.6, 1.8)], "moss", base=3, seed=31, open_crown=True)

    # 2. Wide 3/4 flat-cut elliptical ritual table top plane (cx=15.5, cy=13, rx=10.8, ry=5.0)
    for y in range(8, 19):
        for x in range(5, 27):
            dx, dy = (x - 15.5) / 10.8, (y - 13.0) / 5.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.78:
                    mc.P(x, y, "cedar" if (dy > 0.25 and dx < 0.45) else "wood",
                         6 if (dy > 0.25 and dx < 0.45) else (3 if dy < -0.2 else (2 if dx > 0 else 4)))
                else:
                    ring = int(math.sqrt(d) * 5.0)
                    t = (5 if (dx < 0.2 and ring % 2 == 0) else 4) + (0 if macro_step(x, y, 3, 91) >= 0 else -1)
                    mc.P(x, y, "cedar", max(3, min(6, t)))
    mc.line(17, 13, 23, 14, "darkwood", 2)

    # 3. Red ritual talisman papers (angled top slip + 5px wide hanging front sheet)
    mc.R(10, 10, 5, 3, "red", 4)
    mc.HL(10, 10, 5, "red", 5)
    mc.R(11, 11, 2, 1, "yellow", 4)

    mc.R(12, 14, 5, 4, "red", 4)
    mc.HL(12, 17, 5, "red", 5)
    mc.R(12, 18, 5, 6, "red", 3)
    mc.VL(12, 18, 6, "red", 4)
    mc.VL(16, 18, 6, "red", 1)
    mc.VL(17, 18, 6, "darkwood", 0)
    mc.R(13, 15, 2, 2, "yellow", 5)
    mc.R(13, 19, 2, 3, "yellow", 4)
    mc.P(15, 21, "yellow", 4)

    # 4. Three squat melted white candle stubs with coolwhite sel-out contour & front-lip drips
    for cx, cy, cw, ch, lit in [(6, 8, 4, 5, True), (19, 6, 4, 6, True), (23, 9, 3, 5, False)]:
        mc.R(cx - 1, cy + ch - 1, cw + 2, 2, "coolwhite", 3)
        mc.HL(cx, cy + ch - 1, cw, "white", 5)
        for dy in range(ch):
            for dx in range(cw):
                is_border = dx == 0 or dx == cw - 1 or dy == 0
                if is_border and not mc.on(cx + dx, cy + dy):
                    mat, t = "coolwhite", (3 if (dx == 0 or dy == 0) else 1)
                else:
                    mat = "white" if dx < cw - 1 else "coolwhite"
                    t = 6 if (dy == 0 and dx < cw - 1) else (5 if dx <= 1 else 2)
                mc.P(cx + dx, cy + dy, mat, t)
            if cw >= 4:
                mc.P(cx + 1, cy + dy, "white", 6 if dy <= 1 else 5)
        wx = cx + cw // 2
        mc.P(wx, cy - 1, "ink", 1)
        if lit:
            mc.R(wx - 1, cy - 3, 2, 2, "orange", 3)
            mc.P(wx - 1, cy - 3, "yellow", 5)
            mc.P(wx, cy - 2, "orange", 4)

    # Thick 2px wax drips starting at front bevel lip so 3/4 tabletop stays open & readable
    mc.R(7, 16, 2, 5, "white", 5)
    mc.VL(9, 17, 4, "coolwhite", 2)
    mc.R(19, 16, 2, 6, "white", 5)
    mc.VL(21, 16, 5, "coolwhite", 2)

    mc.foot_shadow(3, 27, 26, h=2, mat="ink", t=0)
    mc.foot_shadow(7, 28, 18, h=2, mat="ink", t=0)
    return mc


def gen_hollow_moss(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-log-hollow-moss (48x32): Hollow 3/4 fallen trunk coated in dark blue-green moss."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Fallen 3/4 hollow wood shell (x=6..44, y=10..26)
    paint_log_body(
        mc, 9, 42, lambda x: 10.0 + (x - 6) * 0.06,
        top_h=6, front_h=9, top_mat="wood", front_mat="darkwood",
        top_base=3, front_base=2, seed=105,
    )
    chunky_limb(mc, [(39, 14), (43, 15), (45, 17)], "wood", r0=2.3, r1=1.4, base=3)
    chunky_limb(mc, [(38, 22), (42, 24), (45, 25)], "darkwood", r0=2.4, r1=1.4, base=2)
    mc.R(40, 17, 4, 5, "ink", 0)
    mc.VL(39, 17, 5, "darkwood", 1)

    # 2. Wide 3/4 gaping hollow mouth on left-front (cx=10, cy=18.5)
    clay_lobes(mc, [(10, 18.5, 6.4, 7.5)], "wood", base=3, seed=12, open_crown=True)
    for y in range(11, 26):
        for x in range(4, 17):
            dx, dy = (x - 10.2) / 4.5, (y - 18.5) / 5.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                mc.P(x, y, "darkwood" if (dy > 0.45 and dx < 0.3) else ("darkwood" if (dx > 0.35 and dy > 0.1) else "ink"),
                     (1 if dy < 0.75 else 2) if (dy > 0.45 and dx < 0.3) else 0)
            elif d <= 1.42 and dx < 0.2 and dy < 0.2:
                mc.P(x, y, "cedar", 4)

    # Organic splintered bark breach midway revealing dark hollow interior
    for dy, (sx, sw) in enumerate([(28, 4), (26, 7), (26, 8), (27, 7), (28, 5)]):
        py = 15 + dy
        mc.R(sx, py, sw, 1, "ink", 0)
        mc.P(sx - 1, py, "darkwood", 1)
        mc.P(sx + sw, py, "cedar", 3)
    mc.HL(27, 20, 6, "cedar", 4)

    # 3. Thick 3/4 multi-lobed dark blue-green moss coat & hanging curtains
    clay_lobes(
        mc,
        [
            (13, 10, 5.2, 3.2), (19, 9, 6.0, 3.6), (25, 10, 5.8, 3.5), (31, 11, 5.5, 3.4),
            (37, 12, 5.2, 3.2), (18, 13, 5.2, 3.2), (24, 13, 4.8, 2.8), (36, 15, 4.8, 3.0),
        ],
        "foliage", base=3, seed=131, open_crown=True,
    )
    clay_lobes(
        mc,
        [
            (19, 17, 3.2, 3.6), (23, 16, 2.6, 2.8), (36, 18, 3.0, 3.5),
            (15, 24, 2.6, 1.7), (18, 25, 2.4, 1.5), (30, 24, 2.8, 1.7), (33, 25, 2.3, 1.5),
        ],
        "teal", base=2, seed=149, open_crown=True,
    )

    # 4. Grounded 2px opaque contact shadow hugging hollow mouth & trunk belly
    mc.foot_shadow(5, 25, 39, h=2, mat="ink", t=0)
    mc.foot_shadow(7, 26, 36, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "oz-w05-log-uprooted-tomb": gen_uprooted_tomb,
        "oz-w05-log-bloodcap-nurse": gen_bloodcap_nurse,
        "oz-w05-stump-candle-altar": gen_stump_candle_altar,
        "oz-w05-log-hollow-moss": gen_hollow_moss,
    }
    for sprite_id, fn in targets.items():
        canvas = fn(ramps)
        out_path = canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
