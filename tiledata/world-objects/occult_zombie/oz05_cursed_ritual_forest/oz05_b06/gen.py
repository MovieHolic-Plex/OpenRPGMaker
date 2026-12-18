#!/usr/bin/env python3
"""oz05_b06 generator — occult_zombie cursed ritual forest shimenawa tree arch gate.

Generates ONLY `oz-w05-arch-shimenawa-gate.png` (96x80, 6x5 tiles, formClass=A, decal=False)
into `pieces/` without overwriting any other files.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/occult-zombie.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b06/pieces"
)


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    seed: int = 19,
) -> None:
    """Sculpt a chunky (>=2-6px) 3D cylindrical gnarled trunk, limb, or root."""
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
                dx = (px + 0.5 - cx) / max(r, 0.85)
                dy = (py + 0.5 - cy) / max(r, 0.85)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    for (px, py), (dx, dy, _d) in pixels.items():
        lit = -dx * 0.68 - dy * 0.72
        _, tc = tex_cluster(px, py, lit_mat, 3, s=seed, scale=3, amt=0.34)
        v = lit + (tc - 3) * 0.14
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.18):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.66 else 1)
        elif v > 0.38:
            c.P(px, py, lit_mat, 5)
        elif v > 0.10:
            c.P(px, py, lit_mat, 4)
        elif v > -0.20:
            c.P(px, py, lit_mat, 3)
        elif v > -0.48:
            c.P(px, py, shd_mat, 3)
        else:
            c.P(px, py, shd_mat, 1)


def paint_arch_canopy(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], float, int]],
) -> None:
    """Sculpt 9 overlapping 3D clay foliage lobes across left, arch-bridge, and right crowns."""
    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, bias, seed) in enumerate(lobes):
        cx_mid = sum(b[0] for b in blobs) / len(blobs)
        cy_mid = sum(b[1] for b in blobs) / len(blobs)
        span_x = max(5.5, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        span_y = max(4.5, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    scallop = ((h32(px // 4, py // 3, seed + 13) % 5) - 2) * 0.045
                    eff_r = max(1.6, br * (1.0 + scallop))
                    dx, dy = (px + 0.5 - bx) / eff_r, (py + 0.5 - by) / eff_r
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, _ld) in lobe_pts.items():
            gx, gy = (px + 0.5 - cx_mid) / span_x, (py + 0.5 - cy_mid) / span_y
            canvas_pts[(px, py)] = (lobe_idx, gx, gy, ldx, ldy, bias)

    # Prune any 1px isolated cardinal spurs on canopy silhouette
    spurs = [
        pt for pt in canvas_pts
        if sum((pt[0] + ox, pt[1] + oy) in canvas_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))) <= 1
    ]
    for pt in spurs:
        del canvas_pts[pt]

    for (px, py), (lobe_idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][2]
        glob_x, glob_y = (px - 42.0) / 44.0, (py - 16.0) / 16.0
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.72)))
        _, tc = tex_cluster(px, py, "moss", 3, s=seed, scale=3, amt=0.38)
        v = (
            (-glob_x * 0.36 - glob_y * 0.62) * 0.44
            + (-gx * 0.54 - gy * 0.72) * 0.46
            + nz * 0.26
            + (-ldx * 0.34 - ldy * 0.54) * 0.18
            + (tc - 3) * 0.16
            + bias
        )
        if v > 0.70:
            c.P(px, py, "moss", 5)
        elif v > 0.36:
            c.P(px, py, "moss", 4)
        elif v > 0.04:
            c.P(px, py, "moss", 3)
        elif v > -0.24:
            c.P(px, py, "moss", 2)
        elif v > -0.52:
            c.P(px, py, "moss", 1)
        elif v > -0.78:
            c.P(px, py, "foliage", 1)
        else:
            c.P(px, py, "foliage", 0)

    # Inter-lobe overhang crevices (broken clustered pockets, never concentric rings)
    for (px, py), (lobe_idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        if up is not None and up[0] > lobe_idx:
            notch = h32(px // 3, py // 2, 91) % 4
            if px < 22 and notch == 0:
                c.shift(px, py, -1)
            elif px < 28:
                c.P(px, py, "moss", 1)
            else:
                c.P(px, py, "moss" if notch == 0 else "foliage", 0 if px > 54 else 1)
        elif up2 is not None and up2[0] > lobe_idx and (h32(px // 2, py, 97) % 2 == 0):
            c.shift(px, py, -1)
        elif lf is not None and lf[0] > lobe_idx and px > 42:
            c.shift(px, py, -1)

    # Selective outer silhouette rim: open sunlit top-left crowns, dark shaded overhangs
    for (px, py), (_lobe_idx, gx, gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up_out, dn_out = (px, py - 1) not in canvas_pts, (px, py + 1) not in canvas_pts
        lf_out, rt_out = (px - 1, py) not in canvas_pts, (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        if dn_out:
            c.P(px, py, "foliage", 0 if (px > 26 or gy > 0.25) else 1)
        elif rt_out and gy > -0.25:
            c.P(px, py, "foliage" if (gy > 0.12 or px > 68) else "moss", 1)
        elif (up_out or lf_out) and (gx + gy < 0.22) and py < 24:
            cur = c.get(px, py)
            if cur is not None and cur[0] == "moss":
                c.P(px, py, "moss", max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, "moss", min(cur[1], 2))


def paint_moss_strand(c: MaterialCanvas, x: int, y0: int, length: int, width: int, *, lit: int = 0) -> None:
    """Paint a chunky 2-3px hanging moss strand from outer canopy eaves."""
    for dy in range(length):
        w = max(2, width - (1 if dy > length * 0.65 and width >= 3 else 0))
        py = y0 + dy
        for dx in range(w):
            px = x + dx
            if dx == 0:
                c.P(px, py, "moss", max(2, min(4, 3 + lit - (1 if dy < 2 or dy >= length - 2 else 0))))
            elif dx == w - 1:
                c.P(px, py, "foliage" if dy >= length - 2 else "moss", 1)
            else:
                c.P(px, py, "moss", max(1, 2 + lit))


def paint_mossy_boulder(c: MaterialCanvas, cx: int, cy: int, *, flip: bool = False) -> None:
    """Sculpt a 3/4 ritual root-gripped stone boulder with clear 35-40% 3/4 top plane & moss cap."""
    s1, s2 = (-3, 2) if flip else (3, -2)
    c.blob([(cx, cy, 4.8), (cx + s1, cy + 1, 4.0), (cx + s2, cy + 1, 3.6)], "stone", base=3, s=31, rim=1)
    c.R(cx - 4, cy - 3, 7, 2, "stone", 5)
    c.R(cx - 3, cy - 1, 7, 2, "stone", 4)
    c.R(cx - 3, cy - 4, 5, 2, "moss", 4)
    c.R(cx - 2, cy - 2, 4, 2, "moss", 3)
    c.R(cx - 3, cy + 2, 8, 2, "stone", 1)


def paint_cursed_mushrooms(c: MaterialCanvas, x: int, y: int) -> None:
    """Chunky 3/4 ritual red-capped mushrooms nestled in damp root pocket."""
    c.R(x + 1, y + 2, 2, 3, "cream", 4)
    c.VL(x + 2, y + 2, 3, "cream", 2)
    c.R(x, y, 4, 2, "red", 3)
    c.R(x, y - 1, 3, 2, "red", 4)
    c.R(x + 1, y - 1, 2, 1, "cream", 5)
    c.P(x + 3, y + 1, "red", 1)
    c.R(x + 5, y + 3, 2, 2, "cream", 3)
    c.R(x + 4, y + 1, 3, 2, "red", 3)
    c.P(x + 4, y + 1, "cream", 5)
    c.P(x + 6, y + 2, "red", 1)


def paint_trunk_talisman(c: MaterialCanvas, x: int, y: int) -> None:
    """Chunky 4x7 weathered paper talisman with red cinnabar glyph pinned to bark."""
    c.R(x, y, 4, 7, "cream", 4)
    c.VL(x, y, 7, "cream", 5)
    c.VL(x + 3, y, 7, "kinari", 1)
    c.HL(x, y + 6, 4, "kinari", 1)
    c.R(x + 1, y + 1, 2, 2, "red", 3)
    c.R(x + 1, y + 4, 2, 2, "red", 2)


def paint_shimenawa_and_shide(c: MaterialCanvas) -> None:
    """Sculpt thick braided sagging shimenawa straw rope, trunk bindings, and 5 folded shide streamers."""
    for bx, w in ((19, 9), (68, 9)):
        c.R(bx, 33, w, 4, "yellow", 3)
        c.HL(bx, 33, w, "yellow", 5)
        c.HL(bx, 34, w - 1, "yellow", 4)
        c.HL(bx, 36, w, "yellow", 1)
        for tx in range(bx + 2, bx + w - 2, 3):
            c.R(tx, 34, 1, 2, "yellow", 2)
            c.P(tx + 1, 33, "yellow", 5)
        c.VL(bx + w - 1, 33, 4, "yellow", 0)

    # Hanging straw tassel tufts outside left and right knots (chunky 3-4px bundles)
    for kx, sway in ((18, -1), (75, 1)):
        c.R(kx, 35, 3, 3, "yellow", 4 if sway < 0 else 3)
        c.R(kx + sway, 38, 4, 4, "yellow", 3)
        c.VL(kx + sway, 38, 4, "yellow", 4)
        c.VL(kx + sway + 3, 38, 4, "yellow", 1)
        c.R(kx + sway, 42, 2, 2, "yellow", 2)
        c.R(kx + sway + 2, 42, 2, 2, "yellow", 1)

    # Main sagging braided shimenawa catenary (x = 25..71, thick 4-5px center swell)
    rope_bot: dict[int, int] = {}
    for x in range(25, 72):
        u = (x - 48.0) / 23.0
        yc = 39.2 - 5.2 * (u * u)
        thick = 5 if abs(u) < 0.42 else (4 if abs(u) < 0.80 else 3)
        y0 = int(round(yc - thick * 0.45))
        rope_bot[x] = y0 + thick - 1
        is_groove = ((x + y0) % 5) == 0

        for dy in range(thick):
            py = y0 + dy
            if dy == 0:
                c.P(x, py, "yellow", 3 if is_groove else (5 if u < 0.35 else 4))
            elif dy == 1:
                c.P(x, py, "yellow", 2 if is_groove else (4 if u < 0.25 else 3))
            elif dy == thick - 1:
                c.P(x, py, "yellow" if not is_groove else "straw", 0 if dy >= 3 else 1)
            else:
                c.P(x, py, "yellow", 1 if is_groove else 2)

    # Central crimson ritual binding knot sealing the middle of the shimenawa
    c.R(46, 36, 5, 6, "red", 3)
    c.R(46, 36, 4, 2, "red", 4)
    c.VL(46, 36, 5, "red", 5)
    c.VL(50, 36, 6, "red", 1)
    c.HL(46, 41, 5, "red", 0)

    # Five chunky folded white paper streamers (shide / 한지 고헤이) hanging from the rope
    for sx, sh_len, zig_dir in ((30, 9, -1), (38, 11, -1), (48, 12, 1), (58, 11, 1), (66, 9, 1)):
        y_start = 42 if sx == 48 else (rope_bot.get(sx, 39) + 1)
        c.R(sx - 1, y_start, 3, 3, "white", 5)
        c.VL(sx - 1, y_start, 3, "white", 6)
        c.VL(sx + 1, y_start, 3, "coolwhite", 2)
        c.HL(sx - 1, y_start, 3, "coolwhite", 2)

        x2, y2 = sx - 1 + zig_dir * 2, y_start + 3
        c.R(x2, y2, 4, 4, "white", 5)
        c.HL(x2, y2, 3, "white", 6)
        c.VL(x2, y2, 4, "white", 6)
        c.VL(x2 + 3, y2, 4, "coolwhite", 1)
        c.HL(x2, y2 + 3, 4, "coolwhite", 2)
        c.R(min(sx, x2 + 1), y2 - 1, 3, 2, "white", 4)

        if sh_len >= 9:
            x3, y3, h3 = sx - 1, y2 + 4, max(3, sh_len - 6)
            c.R(x3, y3, 3, h3, "white", 4)
            c.VL(x3, y3, h3, "white", 6)
            c.VL(x3 + 2, y3, h3, "coolwhite", 1)
            c.HL(x3, y3 + h3 - 1, 3, "coolwhite", 1)
            if sx == 48:
                c.R(x3, y3 + h3 - 3, 2, 2, "red", 3)


def build_shimenawa_arch_gate(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(96, 80, ramps)

    # 1. Deep brooding under-canopy shadow cavities
    c.blob(
        [(16, 24, 9.0), (27, 20, 8.2), (39, 16, 6.8), (49, 15, 6.8), (60, 17, 7.2), (70, 21, 8.5), (81, 25, 8.8)],
        "foliage",
        base=1,
        s=11,
        rim=0,
    )

    # 2. Back spreading buttress roots on left & right trees
    paint_limb(c, [(20, 60, 3.6), (13, 65, 3.0), (8, 70, 2.3), (5, 73, 1.7)], seed=21)
    paint_limb(c, [(25, 61, 3.4), (30, 67, 2.7), (34, 72, 2.0)], seed=23)
    paint_limb(c, [(71, 61, 3.4), (66, 67, 2.7), (62, 72, 2.0)], seed=25)
    paint_limb(c, [(77, 60, 3.6), (83, 65, 3.0), (88, 70, 2.3), (91, 73, 1.7)], seed=27)

    # 3. Two leaning gnarled 3/4 tree trunks curving inward
    paint_limb(
        c,
        [(19, 71, 6.8), (19, 63, 6.2), (20, 55, 5.6), (21, 47, 5.2), (23, 39, 5.1), (25, 31, 5.2), (24, 24, 4.6)],
        seed=31,
    )
    paint_limb(
        c,
        [(77, 71, 6.8), (77, 63, 6.2), (76, 55, 5.6), (75, 47, 5.2), (73, 39, 5.1), (71, 31, 5.2), (72, 24, 4.6)],
        seed=37,
    )

    # 4. Twisted braided overhead arch branches joining both living trees above the path
    paint_limb(
        c,
        [(70, 29, 3.8), (61, 22, 3.2), (51, 26, 2.8), (41, 20, 2.8), (32, 25, 3.0), (26, 27, 3.3)],
        seed=41,
    )
    paint_limb(
        c,
        [(26, 30, 4.0), (35, 23, 3.4), (46, 25, 3.1), (56, 21, 3.0), (64, 26, 3.3), (70, 30, 3.7)],
        seed=43,
    )
    paint_limb(c, [(22, 31, 3.5), (15, 27, 2.9), (9, 24, 2.3)], seed=47)
    paint_limb(c, [(74, 31, 3.5), (81, 27, 2.9), (87, 25, 2.3)], seed=53)

    # 5. Root-gripped 3/4 mossy ritual boulders & foreground buttress roots
    paint_mossy_boulder(c, 9, 70, flip=False)
    paint_mossy_boulder(c, 87, 70, flip=True)

    paint_limb(c, [(19, 63, 3.6), (15, 69, 3.0), (11, 74, 2.2), (8, 75, 1.7)], seed=59)
    paint_limb(c, [(22, 64, 3.4), (21, 70, 2.8), (20, 75, 2.1)], seed=61)
    paint_limb(c, [(24, 63, 3.5), (27, 69, 2.8), (30, 74, 2.1)], seed=67)

    paint_limb(c, [(72, 63, 3.5), (69, 69, 2.8), (66, 74, 2.1)], seed=71)
    paint_limb(c, [(75, 64, 3.4), (76, 70, 2.8), (77, 75, 2.1)], seed=73)
    paint_limb(c, [(78, 63, 3.6), (82, 69, 3.0), (85, 74, 2.2), (88, 75, 1.7)], seed=79)

    # 6. Cursed hollow bark knots, sunlit bark plates, creeping root moss, mushrooms & trunk talismans
    c.R(22, 53, 3, 5, "darkwood", 0)
    c.R(23, 54, 2, 3, "ink", 0)
    c.R(21, 57, 2, 2, "moss", 4)
    c.R(16, 46, 2, 6, "wood", 5)
    c.R(15, 54, 2, 6, "wood", 5)
    c.R(17, 60, 3, 4, "moss", 3)
    c.R(18, 59, 2, 2, "moss", 4)
    c.R(14, 71, 4, 3, "darkwood", 0)
    c.R(23, 71, 4, 3, "ink", 0)
    paint_trunk_talisman(c, 19, 45)

    c.R(74, 53, 3, 5, "darkwood", 0)
    c.R(75, 54, 2, 3, "ink", 0)
    c.R(71, 46, 2, 5, "wood", 4)
    c.R(71, 55, 2, 5, "wood", 4)
    c.R(72, 61, 3, 3, "moss", 3)
    c.R(69, 71, 4, 3, "darkwood", 0)
    c.R(78, 71, 4, 3, "ink", 0)
    paint_cursed_mushrooms(c, 65, 71)
    paint_trunk_talisman(c, 73, 45)

    # 7. Sagging braided shimenawa rope & 5 white zigzag paper streamers across the archway
    paint_shimenawa_and_shide(c)

    # 8. Nine overlapping 3D clay foliage canopy lobes crowning both trunks & bridging the arch
    paint_arch_canopy(
        c,
        [
            ([(83, 23, 7.2), (89, 25, 5.8), (77, 24, 6.5)], -0.18, 101),
            ([(12, 22, 7.4), (7, 24, 5.8), (18, 23, 6.6)], 0.06, 103),
            ([(67, 18, 7.5), (75, 19, 6.8), (61, 19, 6.2)], -0.08, 107),
            ([(29, 17, 7.6), (22, 18, 6.8), (35, 18, 6.2)], 0.10, 109),
            ([(53, 13, 6.8), (59, 15, 6.0), (47, 14, 6.2)], 0.02, 113),
            ([(42, 12, 7.2), (36, 14, 6.2), (48, 13, 6.4)], 0.14, 127),
            ([(76, 13, 8.0), (83, 15, 6.6), (70, 14, 7.0)], 0.00, 131),
            ([(18, 13, 8.2), (12, 15, 6.6), (24, 14, 7.2)], 0.16, 137),
            ([(23, 8, 7.8), (17, 10, 6.4), (29, 9, 6.8)], 0.24, 139),
        ],
    )

    # 9. Chunky outer pendulous weeping moss strands framing the forest gate eaves
    paint_moss_strand(c, 6, 26, 11, 3, lit=1)
    paint_moss_strand(c, 11, 25, 14, 3, lit=1)
    paint_moss_strand(c, 16, 26, 9, 2, lit=0)
    paint_moss_strand(c, 79, 26, 10, 2, lit=-1)
    paint_moss_strand(c, 84, 26, 14, 3, lit=-1)
    paint_moss_strand(c, 89, 27, 10, 3, lit=-1)

    # 10. Grounded 2px opaque contact shadow under left & right bases (center walkthrough stays clear!)
    c.foot_shadow(4, 74, 12, h=2, mat="ink", t=0)
    c.foot_shadow(11, 75, 22, h=2, mat="ink", t=0)
    c.foot_shadow(64, 75, 22, h=2, mat="ink", t=0)
    c.foot_shadow(81, 74, 12, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_shimenawa_arch_gate(ramps)
    out_path = OUT_DIR / "oz-w05-arch-shimenawa-gate.png"
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
