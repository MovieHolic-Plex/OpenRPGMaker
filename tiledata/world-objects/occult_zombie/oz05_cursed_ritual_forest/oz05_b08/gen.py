#!/usr/bin/env python3
"""oz05_b08 generator — occult_zombie cursed ritual forest elder spirit hollow tree."""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    seed: int = 19,
) -> None:
    """Sculpt a chunky (>=2-5px) 3D cylindrical trunk/branch/root along control circles."""
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                dx = (px + 0.5 - cx) / max(r, 0.8)
                dy = (py + 0.5 - cy) / max(r, 0.8)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    for (px, py), (dx, dy, _d) in pixels.items():
        lit = -dx * 0.72 - dy * 0.68
        bark_plate = ((h32(px // 3, py // 4, seed) % 5) - 2) * 0.09
        v = lit + bark_plate
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.22):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.72 else 1)
        elif v > 0.42:
            c.P(px, py, lit_mat, 5)
        elif v > 0.14:
            c.P(px, py, lit_mat, 4)
        elif v > -0.16:
            c.P(px, py, lit_mat, 3)
        elif v > -0.46:
            c.P(px, py, shd_mat, 3)
        else:
            c.P(px, py, shd_mat, 1)


def paint_sacred_canopy(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], float, int]],
) -> None:
    """Sculpt 8 overlapping 3D clay canopy masses with open sunlit crown & deep crevices."""
    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, bias, seed) in enumerate(lobes):
        all_x = [b[0] for b in blobs]
        all_y = [b[1] for b in blobs]
        cx_mid = sum(all_x) / len(all_x)
        cy_mid = sum(all_y) / len(all_y)
        span_x = max(6.0, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        span_y = max(5.0, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    scallop = ((h32(px // 3, py // 2, seed + 17) % 5) - 2) * 0.06
                    eff_r = max(1.6, br * (1.0 + scallop))
                    dx = (px + 0.5 - bx) / eff_r
                    dy = (py + 0.5 - by) / eff_r
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, _ld) in list(lobe_pts.items()):
            # Prune isolated 1px scallop spurs lacking 4-connected neighbors
            if sum((px + ox, py + oy) in lobe_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1:
                del lobe_pts[(px, py)]
                continue
            gx = (px + 0.5 - cx_mid) / span_x
            gy = (py + 0.5 - cy_mid) / span_y
            if 0 <= px < c.w and 1 <= py < c.h:
                canvas_pts[(px, py)] = (lobe_idx, gx, gy, ldx, ldy, bias)

    for (px, py), (lobe_idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][2]
        glob_x = (px - 37.0) / 31.0
        glob_y = (py - 18.0) / 16.0
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.72)))

        glob_lit = (-glob_x * 0.45 - glob_y * 0.60) * 0.48
        lobe_lit = (-gx * 0.52 - gy * 0.70) * 0.44 + nz * 0.25
        sub_lit = (-ldx * 0.34 - ldy * 0.54) * 0.18
        cluster = ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.11
        v = glob_lit + lobe_lit + sub_lit + cluster + bias

        if v > 0.74:
            c.P(px, py, "moss", 5)
        elif v > 0.40:
            c.P(px, py, "moss", 4)
        elif v > 0.08:
            c.P(px, py, "moss", 3)
        elif v > -0.22:
            c.P(px, py, "moss", 2)
        elif v > -0.50:
            c.P(px, py, "moss", 1)
        elif v > -0.78:
            c.P(px, py, "foliage", 1)
        else:
            c.P(px, py, "foliage", 0)

    # Clustered inter-lobe overhang shadows (cast under upper lobes)
    for (px, py), (lobe_idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        if up is not None and up[0] > lobe_idx:
            notch = h32(px // 3, py // 2, 91) % 4
            if px < 26 and notch == 0:
                c.shift(px, py, -1)
            elif px < 28:
                c.P(px, py, "moss", 1)
            else:
                c.P(px, py, "moss" if notch == 0 else "foliage", 0 if px > 42 else 1)
        elif up2 is not None and up2[0] > lobe_idx and (h32(px // 3, py // 2, 97) % 2 == 0):
            c.shift(px, py, -1)
        elif lf is not None and lf[0] > lobe_idx and px > 36:
            c.shift(px, py, -1)

    # Selective outer contour: open sunlit top-left crown (rim=None feel), dark bottom/right overhangs
    for (px, py) in canvas_pts:
        up_out = (px, py - 1) not in canvas_pts
        dn_out = (px, py + 1) not in canvas_pts
        lf_out = (px - 1, py) not in canvas_pts
        rt_out = (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        glob_x = (px - 38.0) / 31.0
        glob_y = (py - 19.0) / 15.0
        if dn_out:
            c.P(px, py, "foliage", 0 if glob_x > -0.35 else 1)
        elif rt_out and glob_y > -0.22:
            c.P(px, py, "foliage" if glob_y > 0.14 else "moss", 1)
        elif (up_out or lf_out) and (glob_x + glob_y < 0.18):
            cur = c.get(px, py)
            if cur is not None and cur[0] == "moss":
                c.P(px, py, "moss", max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, "moss", min(cur[1], 2))


def paint_hanging_moss(c: MaterialCanvas, x: int, y0: int, length: int, w: int, *, lit: int = 0) -> None:
    """Chunky 2-3px hanging sacred tree moss curtain."""
    for dy in range(length):
        cur_w = max(2, w - (1 if dy > length * 0.65 and w >= 3 else 0))
        py = y0 + dy
        shade = -1 if dy < 2 or dy >= length - 2 else 0
        for dx in range(cur_w):
            px = x + dx
            if dx == 0:
                c.P(px, py, "moss", max(2, min(5, 3 + lit + shade)))
            elif dx == cur_w - 1:
                c.P(px, py, "foliage" if dy >= length - 2 else "moss", 1)
            else:
                c.P(px, py, "moss", max(1, min(4, 2 + lit + shade)))


def paint_straw_rope(
    c: MaterialCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    sag: float = 0.0,
    thick: int = 3,
) -> None:
    """Paint a chunky 3-4px twisted sacred straw rope (shimenawa) with lit top & shaded bottom."""
    steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 2.0))
    pts: dict[tuple[int, int], int] = {}
    half = thick / 2.0
    for k in range(steps + 1):
        t = k / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t + sag * 4.0 * t * (1.0 - t)
        for dy in range(-int(half) - 1, int(half) + 2):
            for dx in range(-1, 2):
                py = int(round(cy)) + dy
                px = int(round(cx)) + dx
                if abs(py - cy) <= half:
                    # Twist ridge every 4px along rope
                    twist = 1 if ((px + py) // 3) % 2 == 0 else 0
                    if py - cy < -0.25:
                        tone = 4 + twist
                    elif py - cy > 0.40:
                        tone = 1 + twist
                    else:
                        tone = 3 + twist
                    prev = pts.get((px, py))
                    if prev is None or tone > prev:
                        pts[(px, py)] = min(5, tone)

    for (px, py), tone in pts.items():
        c.P(px, py, "straw", tone)


def paint_talisman(c: MaterialCanvas, x: int, y: int, *, w: int = 4, h: int = 7, red_paper: bool = False) -> None:
    """Paint a chunky (>=3-5px) weathered paper talisman with bold 2px cinnabar seal strokes."""
    p_mat = "aka" if red_paper else "yellow"
    hi_t = 6 if red_paper else 5
    mid_t = 5 if red_paper else 4
    shd_t = 2 if red_paper else 2
    ink_mat = "yellow" if red_paper else "red"
    ink_t = 5 if red_paper else 2

    c.R(x, y, w, h, p_mat, mid_t)
    c.HL(x, y, w - 1, p_mat, hi_t)
    c.VL(x, y, h - 1, p_mat, hi_t)
    c.VL(x + w - 1, y + 1, h - 1, p_mat, shd_t)
    c.HL(x + 1, y + h - 1, w - 1, p_mat, shd_t)
    # Chunky 2px cinnabar/seal glyph blocks inside paper
    if w >= 4 and h >= 6:
        c.R(x + 1, y + 1, 2, 2, ink_mat, ink_t)
        c.R(x + 1, y + 4, 2, 2, ink_mat, ink_t + 1)
    else:
        c.R(x + 1, y + 2, max(1, w - 2), 3, ink_mat, ink_t)


def paint_shide(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky 3-4px zigzag white shide ritual paper streamer."""
    c.R(x, y, 3, 3, "white", 6)
    c.VL(x + 2, y, 3, "white", 4)
    c.R(x - 1, y + 3, 3, 3, "white", 5)
    c.VL(x + 1, y + 3, 3, "white", 3)
    c.R(x, y + 6, 3, 2, "white", 4)


def paint_candle(c: MaterialCanvas, x: int, y_base: int, *, w: int = 3, h: int = 5, drip_side: int = -1) -> None:
    """Paint a chunky 3-4px melted wax candle stub with pooled wax & warm flame."""
    y0 = y_base - h
    # Wax cylinder body (lit left, shaded right, 3/4 top cup)
    c.R(x, y0, w, h, "cream", 5)
    c.VL(x, y0, h, "white", 6)
    c.VL(x + w - 1, y0, h, "cream", 3)
    c.HL(x, y0, w, "white", 6)
    # Pooled melted wax apron at base + 2px drip cascading down stone edge
    c.R(x - 1, y_base - 1, w + 2, 2, "cream", 5)
    c.HL(x - 1, y_base - 1, w, "white", 6)
    c.P(x + w, y_base, "cream", 3)
    drip_x = x - 1 if drip_side < 0 else x + w - 1
    c.R(drip_x, y_base + 1, 2, 2, "cream", 4 if drip_side < 0 else 3)

    # Chunky 2x3 warm flame above wick
    fx = x + (w // 2) - 1
    c.R(fx, y0 - 3, 2, 3, "aka", 6)
    c.R(fx, y0 - 2, 2, 2, "aka", 7)
    c.P(fx + 1, y0 - 3, "red", 4)


def paint_mossy_boulder(c: MaterialCanvas, cx: int, cy: int, rx: float, ry: float, *, moss_cap: bool = True) -> None:
    """Sculpt a grounded 3/4 stone boulder with clear 35-40% 3/4 top plane & damp moss cap."""
    c.blob([(cx, cy, rx), (cx + 3, cy + 1, rx * 0.85), (cx - 3, cy + 1, rx * 0.8)], "stone", base=3, s=31, rim=1)
    top_w = max(5, int(rx * 1.5))
    top_h = max(3, int(ry * 0.8))
    c.F(
        cx - top_w // 2,
        cy - int(ry) + 1,
        top_w,
        top_h,
        lambda wx, wy, _lx, _ly: tex_cluster(wx, wy, "stone", 5, s=17, scale=3, amt=0.25),
    )
    c.R(cx - top_w // 2, cy + 2, top_w + 1, 2, "stone", 1)
    if moss_cap:
        c.R(cx - top_w // 2 + 1, cy - int(ry), top_w - 2, 2, "moss", 4)
        c.R(cx - top_w // 2 + 2, cy - int(ry) + 2, top_w - 3, 2, "moss", 3)


def paint_ritual_mushroom(c: MaterialCanvas, x: int, y: int) -> None:
    """Chunky 4x4 crimson ritual mushroom cluster on damp root bark."""
    c.R(x + 1, y + 2, 2, 2, "cream", 5)
    c.P(x + 2, y + 3, "cream", 3)
    c.R(x, y, 4, 2, "red", 3)
    c.R(x, y, 2, 2, "red", 4)
    c.P(x + 3, y + 1, "red", 1)


def build_elder_spirit_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(80, 80, ramps)

    # 1. Deep brooding under-canopy shadow backdrop behind gnarly boughs
    c.blob(
        [(24, 27, 10.5), (40, 26, 12.0), (56, 28, 10.5), (14, 30, 7.5), (66, 31, 7.5)],
        "foliage",
        base=1,
        s=13,
        rim=0,
    )

    # 2. Ancient dead-wood staghorn limbs & upper boughs reaching into crown
    paint_limb(c, [(25, 36, 5.2), (17, 29, 3.8), (10, 23, 2.5), (6, 17, 1.8)], seed=21)
    paint_limb(c, [(55, 37, 5.2), (63, 30, 3.8), (70, 24, 2.5), (74, 19, 1.8)], seed=23)
    paint_limb(c, [(38, 32, 6.0), (35, 22, 4.2), (31, 12, 2.4)], seed=29)

    # 3. Massive 1000-year hollow trunk & spreading buttress root pillars
    # Back-outer spreading buttress roots
    paint_limb(c, [(26, 54, 5.5), (18, 61, 4.4), (11, 68, 3.2), (7, 72, 2.2)], seed=31)
    paint_limb(c, [(54, 54, 5.6), (62, 62, 4.5), (69, 69, 3.2), (73, 73, 2.2)], seed=37)

    # Core massive upper trunk cylinder before splitting around the dark spirit hollow
    paint_limb(c, [(40, 48, 15.5), (39, 41, 13.8), (39, 34, 12.2), (40, 28, 11.0)], seed=41)

    # Left & right thick gnarled hollow wall pillars framing the central dark root cavity
    paint_limb(c, [(28, 44, 6.8), (26, 53, 6.4), (22, 63, 5.6), (17, 72, 4.2), (13, 75, 2.8)], seed=43)
    paint_limb(c, [(52, 44, 7.0), (54, 53, 6.5), (58, 63, 5.8), (63, 72, 4.4), (67, 75, 2.8)], seed=47)

    # Inner gnarled bark arch & foreground root claws with deep root-cleft pockets
    paint_limb(c, [(32, 45, 5.4), (29, 53, 4.6), (27, 63, 4.2), (24, 73, 3.2)], seed=53)
    paint_limb(c, [(48, 45, 5.5), (51, 53, 4.8), (53, 63, 4.4), (56, 73, 3.3)], seed=59)
    c.R(19, 69, 3, 5, "darkwood", 0)
    c.R(20, 71, 2, 3, "ink", 0)
    c.R(58, 69, 3, 5, "darkwood", 0)
    c.R(58, 71, 2, 3, "ink", 0)

    # Chunky sunlit bark plates, vertical bark fissures & creeping moss on upper-left trunk/roots
    for bx, by, bw, bh, tone in (
        (27, 34, 3, 6, 5), (31, 36, 3, 5, 4), (22, 49, 3, 7, 5),
        (19, 58, 3, 7, 5), (24, 55, 2, 6, 4), (15, 66, 3, 4, 4), (35, 35, 2, 6, 4),
    ):
        c.R(bx, by, bw, bh, "wood", tone)
    for cx_f, cy_f, ch_f in ((34, 35, 6), (44, 34, 7), (50, 36, 6), (23, 61, 6), (57, 56, 8), (60, 64, 7)):
        c.R(cx_f, cy_f, 2, ch_f, "darkwood", 1)

    # Damp forest moss blankets on sunlit root shoulders
    c.R(18, 55, 4, 3, "moss", 4)
    c.R(16, 57, 4, 3, "moss", 3)
    c.R(25, 46, 4, 2, "moss", 4)
    c.R(55, 62, 4, 3, "moss", 2)

    # 4. Deep Dark Root Spirit Cavity (x=28..52, y=46..71) — arched hollow mouth
    for py in range(46, 72):
        t_arch = (py - 46) / 25.0
        half_w = int(round(6.5 + 6.0 * math.sin(min(1.0, t_arch * 1.15) * math.pi * 0.62)))
        cx_h = 40
        for px in range(cx_h - half_w - 2, cx_h + half_w + 3):
            dist = abs(px - cx_h)
            if dist <= half_w - 2 and py >= 48:
                c.P(px, py, "ink", 0)
            elif dist <= half_w:
                # Inner recessed bark thickness: left inner wall shaded, right inner wall catches 45-deg light
                if px > cx_h + half_w - 3 and py > 50:
                    c.P(px, py, "wood", 3 if dist == half_w else 2)
                else:
                    c.P(px, py, "darkwood", 0 if py < 52 else 1)
            else:
                # Thick outer callus rim around hollow mouth
                if px < cx_h and py < 66:
                    c.P(px, py, "wood", 5 if dist == half_w + 1 else 4)
                else:
                    c.P(px, py, "darkwood", 2)

    # Subtle sealed-spirit teal wisps deep inside dark cavity (chunky 2x3 clusters, zero 1px noise)
    c.R(36, 56, 3, 4, "teal", 1)
    c.R(37, 57, 2, 2, "teal", 3)
    c.R(42, 60, 3, 3, "teal", 1)
    c.R(42, 61, 2, 2, "teal", 2)

    # 5. Flanking mossy ritual boulders + 3/4 stone threshold altar slab across hollow base
    paint_mossy_boulder(c, 13, 70, 5.2, 4.0, moss_cap=True)
    paint_mossy_boulder(c, 67, 71, 4.8, 3.8, moss_cap=True)
    paint_ritual_mushroom(c, 18, 71)
    paint_ritual_mushroom(c, 59, 71)

    # True 3/4 stone ritual threshold slab at cavity base (top=4px lit plane, front=3px shaded face)
    c.box3(27, 70, 26, 4, 3, "stone", tt=4, ft=2, grain=True, seed=71)
    c.R(28, 70, 7, 2, "moss", 3)

    # 6. Sacred Shimenawa Girdle + Crossed Straw Ropes Sealing the Hollow Cavity
    # Upper trunk shimenawa rope (4px thick) + hanging shide & talismans
    paint_straw_rope(c, 24, 39, 56, 40, sag=2.6, thick=4)
    paint_shide(c, 28, 42)
    paint_shide(c, 50, 42)
    paint_talisman(c, 34, 42, w=4, h=7, red_paper=False)
    paint_talisman(c, 43, 42, w=4, h=7, red_paper=True)

    # Crossed straw sealing ropes stretched across the dark spirit cavity in a bold X + lower bar
    paint_straw_rope(c, 26, 51, 54, 65, sag=0.8, thick=3)
    paint_straw_rope(c, 54, 50, 26, 65, sag=0.8, thick=3)
    paint_straw_rope(c, 27, 61, 53, 61, sag=1.2, thick=3)

    # Talismans pasted over the crossed ropes & hollow bark pillars
    paint_talisman(c, 38, 54, w=5, h=8, red_paper=False)  # Central master seal at rope X-junction
    paint_talisman(c, 29, 54, w=4, h=6, red_paper=True)
    paint_talisman(c, 48, 55, w=4, h=6, red_paper=False)
    paint_talisman(c, 33, 62, w=4, h=6, red_paper=False)
    paint_talisman(c, 44, 62, w=4, h=6, red_paper=True)

    # 7. Melted Wax Candles perched on stone threshold & flanking root ledges
    paint_candle(c, 22, 69, w=3, h=5, drip_side=-1)
    paint_candle(c, 30, 71, w=3, h=5, drip_side=-1)
    paint_candle(c, 36, 72, w=4, h=6, drip_side=-1)
    paint_candle(c, 43, 72, w=3, h=4, drip_side=1)
    paint_candle(c, 49, 71, w=3, h=5, drip_side=1)
    paint_candle(c, 56, 70, w=3, h=5, drip_side=1)

    # 8. 8 Overlapping 3D Clay Sacred Canopy Masses (lit from 45-deg top-left, open sunlit crown)
    paint_sacred_canopy(
        c,
        [
            ([(62, 27, 8.8), (69, 29, 7.2), (55, 28, 8.0)], -0.20, 101),  # Lower-right shaded wing
            ([(17, 26, 9.0), (10, 28, 7.2), (24, 27, 8.2)], 0.06, 103),   # Lower-left sunlit bough
            ([(52, 20, 9.6), (61, 22, 8.0), (45, 22, 8.6)], -0.08, 107),  # Mid-right deep canopy
            ([(25, 18, 10.2), (16, 20, 8.4), (32, 20, 9.0)], 0.14, 109),  # Mid-left sunlit canopy
            ([(40, 25, 9.2), (48, 26, 8.2), (32, 26, 8.4)], 0.02, 113),   # Center-front overhanging apron
            ([(47, 14, 9.2), (55, 16, 7.8), (40, 15, 8.6)], 0.06, 127),   # Upper-right crown shoulder
            ([(22, 13, 8.6), (15, 15, 7.2), (29, 14, 8.0)], 0.20, 131),   # Upper-left sunlit shoulder
            ([(35, 10, 9.0), (28, 11, 7.8), (42, 11, 8.0)], 0.24, 137),   # Apex sunlit sacred crown
        ],
    )

    # Hanging moss strands beneath canopy rim (varied asymmetric lengths, >=2-3px chunky)
    for mx, my, mlen, mw, mlit in (
        (10, 31, 9, 3, 1),
        (17, 31, 12, 3, 1),
        (24, 30, 7, 2, 1),
        (55, 30, 8, 2, 0),
        (62, 31, 13, 3, 0),
        (69, 32, 9, 3, -1),
    ):
        paint_hanging_moss(c, mx, my, mlen, mw, lit=mlit)

    # 9. Grounded 2px opaque contact shadow beneath boulders, roots & stone ritual threshold
    c.foot_shadow(7, 74, 18, h=2, mat="ink", t=0)
    c.foot_shadow(20, 76, 40, h=2, mat="ink", t=0)
    c.foot_shadow(56, 75, 19, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "oz-w05-elder-spirit-hollow.png"
    canvas = build_elder_spirit_hollow(ramps)
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
