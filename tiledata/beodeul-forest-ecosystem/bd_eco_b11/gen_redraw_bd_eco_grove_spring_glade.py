#!/usr/bin/env python3
"""Blank-slate fresh redraw of bd-eco-grove-spring-glade (96x80 px = 6x5 tiles).

Sculpts a serene semicircular 3/4 woodland spring sanctuary in the beodeul_city
style using ONLY palette_oak_ecosystem_24.json:
- 3 overlapping jagged Keyaki/Beodeul stepped leaf-tuft oak trees (tall
  central-back oak + asymmetrical left and right flanking oaks with cylindrical
  45-deg top-left bark shading and splayed 3/4 root buttresses, zero interior
  canopy pinholes, tight 2-3px deep forest-green bough crevices).
- Gentle diagonal 3/4 stepped mossy stone trickle channel feeding from between
  mossy slate headstones at the central oak's roots (zero flat vertical
  waterfall bar).
- Wide, unbroken 3/4 elliptical beveled-stone clear blue spring pool in the
  open south foreground (y=47..75) with smooth 3-step deep-teal to bright-cyan
  water, 2 subtle pale-blue horizontal ripple arcs, and 1 floating sunlit
  lilypad.
- Zero blob()/fillEllipse/radial distance fields, zero 1px speckle noise,
  open top-left sel-out, and crisp 2px dark grounded base contact shadow.
"""
from __future__ import annotations

from collections import Counter, deque
from pathlib import Path
from PIL import Image

W, H = 96, 80

# Locked 24-color palette from palette_oak_ecosystem_24.json
PAL = {
    # Foliage & moss (6)
    "F0": (0x07, 0x1D, 0x1B, 255),  # #071d1b - ONLY bottom-right overhangs & 2px foot shadow
    "F1": (0x13, 0x31, 0x20, 255),  # #133120 - deep crevice forest green
    "F2": (0x25, 0x4D, 0x2C, 255),  # #254d2c - shaded forest green
    "F3": (0x36, 0x63, 0x24, 255),  # #366324 - mid core leaf green
    "F4": (0x58, 0x79, 0x37, 255),  # #587937 - bright olive leaf green
    "F5": (0x94, 0xB3, 0x53, 255),  # #94b353 - sunlit top-left yellow-green
    # Bark & wood (4)
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 - deep right/under bark shadow
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 - shaded right bark & furrow
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e - mid-brown furrowed center
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 - sunlit left bark ridge
    # Mossy slate stone (5)
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 - deep slate crevice / shaded base face
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 - mid-dark front stone face & joint
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 - neutral stone bevel / upper inner wall
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 - cool lit slate top slab
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be - warm sunlit stone top cap
    # Accents & blooms (6)
    "C3": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 - sunlit water glint & lily bud
    "A2": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c
    "A1": (0xA2, 0x5A, 0x30, 255),  # #a25a30
    "A0": (0x8C, 0x2A, 0x24, 255),  # #8c2a24
    "BL2": (0x7A, 0x92, 0xC0, 255), # #7a92c0 - soft periwinkle petal
    "BL1": (0x52, 0x4C, 0xB1, 255), # #524cb1
    # Forest spring water (3 + C3 glint)
    "W2": (0x80, 0xB0, 0xDC, 255),  # #80b0dc - sunlit bright cyan-blue water & pale ripple
    "W1": (0x50, 0x88, 0xC4, 255),  # #5088c4 - clear mid spring blue
    "W0": (0x1C, 0x4A, 0x44, 255),  # #1c4a44 - deep cool waterline shade
}

TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def put(self, x: int, y: int, c: str | tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = PAL[c] if isinstance(c, str) else c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hrun(self, x0: int, x1: int, y: int, c: str) -> None:
        if x1 < x0:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def fill_poly(self, pts: list[tuple[float, float]], c: str) -> set[tuple[int, int]]:
        """Deterministic scanline polygon fill (for faceted stones, trunks, water)."""
        filled: set[tuple[int, int]] = set()
        if len(pts) < 3:
            return filled
        ys = [p[1] for p in pts]
        y_min = max(0, int(min(ys)))
        y_max = min(self.h - 1, int(max(ys)) + 1)
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(xs[k] + 0.5))
                xb = min(self.w - 1, int(xs[k + 1] - 0.5))
                for x in range(xa, xb + 1):
                    self.put(x, y, c)
                    filled.add((x, y))
        return filled

    def stamp(self, x0: int, y0: int, pattern: list[str], c: str) -> set[tuple[int, int]]:
        """Stamp an explicit jagged stepped pixel cluster (# = opaque)."""
        out: set[tuple[int, int]] = set()
        for dy, row in enumerate(pattern):
            for dx, ch in enumerate(row):
                if ch == "#":
                    x, y = x0 + dx, y0 + dy
                    if 0 <= x < self.w and 0 <= y < self.h:
                        self.put(x, y, c)
                        out.add((x, y))
        return out


# Hand-authored jagged stepped Keyaki/Beodeul leaf-tuft stamps (2-5px stepped runs).
# Solid interiors prevent pinholes; outer borders have serrated 1-2px leaf notches!
TUFTS: dict[str, list[str]] = {
    "crown_xl": [
        "...####..####...",
        ".##############.",
        "################",
        "###############.",
        ".######..#####..",
    ],
    "crown_l": [
        "..####..####..",
        ".############.",
        "##############",
        ".############.",
        "..####...###..",
    ],
    "crown_m": [
        ".####..###..",
        "###########.",
        "############",
        ".#########..",
        "..####.##...",
    ],
    "left_wing": [
        "..######..",
        "#########.",
        "##########",
        ".#########",
        "...#####..",
    ],
    "left_tip": [
        ".#####..",
        "#######.",
        ".#######",
        "..#####.",
    ],
    "right_wing": [
        "..######..",
        ".#########",
        "##########",
        "#########.",
        "..#####...",
    ],
    "right_tip": [
        "..#####.",
        ".#######",
        "#######.",
        ".#####..",
    ],
    "shelf_w": [
        "..########..",
        ".##########.",
        "############",
        ".##########.",
    ],
    "shelf_m": [
        ".######..",
        "#########",
        "########.",
        ".######..",
    ],
    "hang_w": [
        "###########",
        "##########.",
        ".####.####.",
        "..###..##..",
    ],
    "sun_l": [
        "..####..###.",
        ".##########.",
        "###########.",
        ".#####.###..",
    ],
    "sun_m": [
        ".#####..",
        "#######.",
        "######..",
        ".####...",
    ],
    "sun_s": [
        ".####.",
        "######",
        ".###..",
    ],
    "cap_4": [
        "####.",
        ".####",
    ],
}


def stamp_mask(x0: int, y0: int, name: str) -> set[tuple[int, int]]:
    pat = TUFTS[name]
    pts: set[tuple[int, int]] = set()
    for dy, row in enumerate(pat):
        for dx, ch in enumerate(row):
            if ch == "#":
                x, y = x0 + dx, y0 + dy
                if 0 <= x < W and 0 <= y < H:
                    pts.add((x, y))
    return pts


def draw_jagged_bough(
    cv: PixelCanvas,
    tree_foliage: set[tuple[int, int]],
    all_foliage: set[tuple[int, int]],
    base_stamps: list[tuple[int, int, str]],
    mid_stamps: list[tuple[int, int, str]],
    olive_stamps: list[tuple[int, int, str]],
    sun_stamps: list[tuple[int, int, str]],
    vein_notches: list[tuple[int, int, int]] | None = None,
) -> set[tuple[int, int]]:
    """Sculpt one jagged Keyaki/Beodeul leafy lobe out of stepped 2-5px tuft clusters."""
    bough: set[tuple[int, int]] = set()
    for grp in (base_stamps, mid_stamps, olive_stamps, sun_stamps):
        for x0, y0, nm in grp:
            bough |= stamp_mask(x0, y0, nm)

    if not bough:
        return bough

    xs = [p[0] for p in bough]
    ys = [p[1] for p in bough]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5

    # 1. Cast tight 1-2px deep forest-green crevice pocket (F1/F2) onto rear boughs
    if all_foliage:
        for (x, y) in bough:
            for dx, dy in ((1, 1), (0, 1), (1, 0), (-1, 1), (2, 1), (0, 2)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in bough and (nx, ny) in all_foliage:
                    if abs(dx) <= 1 and dy <= 1:
                        cv.put(nx, ny, "F1")
                    elif cv.get(nx, ny) in (PAL["F5"], PAL["F4"], PAL["F3"]):
                        cv.put(nx, ny, "F2")

    # 2. Shadow bed inside bough (F2 upper/left, F1 lower-right pocket)
    for (x, y) in bough:
        if (x - cx) * 0.65 + (y - cy) * 1.15 > 3.2:
            cv.put(x, y, "F1")
        else:
            cv.put(x, y, "F2")

    # 3. Mid-green core tufts (F3)
    mid_pts: set[tuple[int, int]] = set()
    for x0, y0, nm in mid_stamps:
        mid_pts |= (stamp_mask(x0, y0, nm) & bough)
    for (x, y) in mid_pts:
        cv.put(x, y, "F3")

    # 4. Bright olive tufts (F4)
    olive_pts: set[tuple[int, int]] = set()
    for x0, y0, nm in olive_stamps:
        olive_pts |= (stamp_mask(x0, y0, nm) & bough)
    for (x, y) in olive_pts:
        cv.put(x, y, "F4")

    # 5. Sunlit top-left leaf clusters (F5) — open top-left sel-out!
    sun_pts: set[tuple[int, int]] = set()
    for x0, y0, nm in sun_stamps:
        sun_pts |= (stamp_mask(x0, y0, nm) & bough)
    for (x, y) in sun_pts:
        cv.put(x, y, "F5")

    # 6. Crisp 2-3px horizontal olive leaf-step accents inside broad F5 caps
    if vein_notches:
        for vx, vy, vw in vein_notches:
            for dx in range(vw):
                if (vx + dx, vy) in sun_pts:
                    cv.put(vx + dx, vy, "F4")

    tree_foliage |= bough
    all_foliage |= bough
    return bough


def seal_crown_and_overhang(
    cv: PixelCanvas,
    tree_foliage: set[tuple[int, int]],
) -> None:
    """Seal any interior pinholes (holes=0) and place darkest shade F0 (#071d1b)
    ONLY on exterior bottom / bottom-right overhangs.
    """
    if not tree_foliage:
        return

    outside: set[tuple[int, int]] = set()
    q: deque[tuple[int, int]] = deque()
    for x in range(W):
        for y in (0, H - 1):
            if (x, y) not in tree_foliage:
                outside.add((x, y))
                q.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if (x, y) not in tree_foliage and (x, y) not in outside:
                outside.add((x, y))
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in tree_foliage and (nx, ny) not in outside:
                outside.add((nx, ny))
                q.append((nx, ny))

    for y in range(H):
        for x in range(W):
            if (x, y) not in tree_foliage and (x, y) not in outside:
                cv.put(x, y, "F2")
                tree_foliage.add((x, y))

    xs = [p[0] for p in tree_foliage]
    ys = [p[1] for p in tree_foliage]
    mid_x = (min(xs) + max(xs)) * 0.5
    mid_y = (min(ys) + max(ys)) * 0.5
    max_y = max(ys)

    for (x, y) in list(tree_foliage):
        below_out = (x, y + 1) not in tree_foliage
        right_out = (x + 1, y) not in tree_foliage
        up_out = (x, y - 1) not in tree_foliage
        left_out = (x - 1, y) not in tree_foliage
        if up_out or left_out:
            continue
        if below_out and (y >= mid_y + 3 or y >= max_y - 3):
            cv.put(x, y, "F0")
        elif right_out and y >= mid_y + 1 and x >= mid_x + 4:
            cv.put(x, y, "F0")


def shade_trunk_region(
    cv: PixelCanvas,
    trunk_pts: set[tuple[int, int]],
    under_canopy_y: int,
) -> None:
    """Apply cylindrical 45-deg top-left bark shading + diagonal bark furrows
    across a unified organic trunk + splayed 3/4 root buttress silhouette.
    """
    by_row: dict[int, list[int]] = {}
    for (x, y) in trunk_pts:
        by_row.setdefault(y, []).append(x)

    for y, row_xs in by_row.items():
        row_xs.sort()
        spans: list[tuple[int, int]] = []
        s0 = row_xs[0]
        prev = s0
        for x in row_xs[1:]:
            if x == prev + 1:
                prev = x
            else:
                spans.append((s0, prev))
                s0 = prev = x
        spans.append((s0, prev))

        for xl, xr in spans:
            w = xr - xl + 1
            for x in range(xl, xr + 1):
                rel = (x - xl) / max(1, w - 1)
                if y <= under_canopy_y:
                    c = "B0" if rel >= 0.42 else "B1"
                elif y == under_canopy_y + 1:
                    c = "B0" if rel >= 0.62 else ("B1" if rel >= 0.28 else "B2")
                else:
                    furrow = ((y + (x // 2)) % 6 == 0)
                    deep_furrow = ((y - x) % 8 == 0)
                    if w <= 2:
                        c = "B3" if x == xl else "B1"
                    elif w <= 4:
                        if x == xl:
                            c = "B3" if not furrow else "B2"
                        elif x == xr:
                            c = "B0" if y < under_canopy_y + 14 else "B1"
                        else:
                            c = "B2" if not deep_furrow else "B1"
                    else:
                        if x == xl:
                            c = "B2" if furrow else "B3"
                        elif rel < 0.36:
                            c = "B3" if not furrow else "B2"
                        elif rel < 0.64:
                            c = "B2" if not deep_furrow else "B1"
                        elif rel < 0.84:
                            c = "B1"
                        else:
                            c = "B0"
                cv.put(x, y, c)


def draw_moss_banks(cv: PixelCanvas) -> None:
    """Sculpt lush stepped 2-5px woodland moss cushions around the sanctuary floor."""
    # Back-center mossy earth bank under central oak (x=25..70, y=40..51)
    cv.fill_poly([(26, 45), (38, 40), (58, 40), (70, 45), (69, 51), (26, 51)], "F2")
    cv.fill_poly([(27, 45), (39, 41), (56, 41), (66, 45), (65, 49), (28, 49)], "F3")
    cv.stamp(28, 43, [".######.", "########", ".######."], "F4")
    cv.stamp(30, 43, ["####.", ".###."], "F5")
    cv.stamp(60, 44, [".######.", "#######.", "..#####."], "F4")
    cv.stamp(61, 44, ["###.", ".##."], "F5")

    # Left flanking woodland moss cushion cradling left oak roots (x=6..25, y=53..68)
    cv.fill_poly([(9, 53), (25, 53), (24, 66), (12, 67), (6, 64), (7, 58)], "F2")
    cv.fill_poly([(9, 53), (23, 53), (22, 63), (8, 63), (7, 58)], "F3")
    cv.stamp(8, 55, [".#####.", "#######", ".#####."], "F4")
    cv.stamp(9, 55, ["####", ".###"], "F5")
    cv.stamp(9, 61, ["######.", ".#####."], "F4")
    cv.stamp(10, 61, ["###.", ".##."], "F5")
    cv.stamp(7, 64, ["###########", ".##########"], "F1")
    cv.hrun(7, 19, 66, "F0")
    cv.hrun(9, 19, 67, "F0")

    # Right flanking woodland moss cushion cradling right oak roots (x=71..90, y=54..69)
    cv.fill_poly([(71, 54), (86, 55), (90, 60), (89, 65), (83, 68), (71, 66)], "F2")
    cv.fill_poly([(72, 54), (85, 55), (87, 62), (72, 63)], "F3")
    cv.stamp(80, 56, [".#####.", "#######", "..####."], "F4")
    cv.stamp(81, 56, ["###.", ".##."], "F5")
    cv.stamp(74, 62, ["#######", ".#####."], "F3")
    cv.stamp(77, 65, ["###########", ".#########."], "F1")
    cv.hrun(76, 88, 67, "F0")
    cv.hrun(77, 87, 68, "F0")


def draw_central_oak_trunk(cv: PixelCanvas) -> None:
    """Draw central-back ancient oak trunk & roots BEFORE headstones."""
    pts: set[tuple[int, int]] = set()
    pts |= cv.fill_poly([(37, 28), (43, 28), (48, 35), (43, 36)], "B2")
    pts |= cv.fill_poly([(52, 28), (58, 28), (53, 36), (47, 35)], "B2")
    pts |= cv.fill_poly(
        [
            (43, 33), (53, 33), (54, 38), (61, 43),
            (59, 45), (51, 43), (48, 44), (44, 43),
            (35, 45), (33, 43), (42, 38),
        ],
        "B2",
    )
    shade_trunk_region(cv, pts, under_canopy_y=31)


def draw_flanking_trunks_and_roots(cv: PixelCanvas) -> None:
    """Draw left and right flanking oak trunks BEFORE the stone rim (or clasping
    the outer stone shoulder cleanly) so the 3/4 stone basin rim stays unbroken
    and zero roots poke into the water!
    """
    # Left Flanking Oak Trunk + 3 Splayed 3/4 Root Buttresses (x=7..24, y=37..66)
    l_pts: set[tuple[int, int]] = set()
    l_pts |= cv.fill_poly([(10, 37), (15, 37), (18, 43), (13, 43)], "B2")
    l_pts |= cv.fill_poly([(20, 38), (25, 38), (22, 44), (17, 43)], "B2")
    l_pts |= cv.fill_poly([(13, 42), (22, 42), (23, 55), (12, 55)], "B2")
    # Left outer root toe sweeping onto left moss bank
    l_pts |= cv.fill_poly([(12, 53), (15, 55), (10, 62), (7, 62), (8, 59)], "B2")
    # Center-front 3/4 root buttress toe
    l_pts |= cv.fill_poly([(15, 54), (19, 54), (17, 65), (14, 65), (14, 61)], "B2")
    # Inner-right root buttress hugging outer shoulder of west stone rim (stops at x=24!)
    l_pts |= cv.fill_poly([(19, 53), (23, 53), (25, 57), (23, 59), (19, 56)], "B2")
    shade_trunk_region(cv, l_pts, under_canopy_y=40)
    cv.hrun(7, 10, 63, "F0")
    cv.hrun(14, 17, 66, "F0")

    # Right Flanking Oak Trunk + 3 Splayed 3/4 Root Buttresses (x=71..89, y=40..67)
    r_pts: set[tuple[int, int]] = set()
    r_pts |= cv.fill_poly([(71, 40), (76, 40), (79, 46), (74, 46)], "B2")
    r_pts |= cv.fill_poly([(81, 40), (86, 40), (83, 46), (78, 46)], "B2")
    r_pts |= cv.fill_poly([(74, 45), (83, 45), (84, 56), (73, 56)], "B2")
    # Inner-left root buttress hugging outer shoulder of east stone rim (stops at x=71!)
    r_pts |= cv.fill_poly([(73, 54), (77, 55), (73, 59), (71, 58), (71, 56)], "B2")
    # Center-front 3/4 root buttress toe
    r_pts |= cv.fill_poly([(77, 55), (81, 55), (82, 66), (79, 66), (78, 61)], "B2")
    # Outer-right root toe sweeping onto right moss bank
    r_pts |= cv.fill_poly([(81, 54), (84, 54), (89, 61), (89, 63), (86, 63)], "B2")
    shade_trunk_region(cv, r_pts, under_canopy_y=43)
    cv.hrun(79, 82, 67, "F0")
    cv.hrun(86, 89, 64, "F0")


def draw_spring_basin_and_trickle(cv: PixelCanvas) -> None:
    """Sculpt the wide 3/4 elliptical beveled-stone clear blue spring pool
    (y=47..76) and gentle diagonal 3/4 stepped mossy stone trickle channel.
    """
    # ==================================================================
    # 1. Outer 3/4 Elliptical Beveled-Stone Basin Rim + Vertical Faces
    # ==================================================================
    cv.fill_poly(
        [
            (21, 71), (75, 71), (74, 74), (63, 76),
            (33, 76), (22, 74),
        ],
        "F0",
    )

    cv.fill_poly(
        [
            (19, 58), (77, 58), (76, 67), (72, 71),
            (61, 74), (35, 74), (24, 71), (20, 67),
        ],
        "S1",
    )
    cv.fill_poly(
        [
            (48, 71), (74, 69), (72, 72), (61, 74), (35, 74), (30, 73),
        ],
        "S0",
    )

    # Broad 3/4 Elliptical Top Beveled Stone Rim Cap (x=19..77, y=47..71)
    rim_top_poly = [
        (33, 47), (63, 47), (72, 50), (76, 55),
        (77, 61), (74, 67), (62, 71), (34, 71),
        (22, 67), (19, 61), (20, 55), (24, 50),
    ]
    cv.fill_poly(rim_top_poly, "S3")

    # Warm sunlit top-left & south-west stone slabs (#d9d2be)
    cv.fill_poly(
        [
            (33, 47), (46, 47), (46, 52), (28, 54),
            (25, 64), (56, 66), (55, 70), (34, 70),
            (22, 67), (19, 61), (20, 55), (24, 50),
        ],
        "S4",
    )
    cv.stamp(28, 67, ["######", ".####."], "S3")
    cv.stamp(41, 68, ["######", ".#####"], "S3")
    cv.stamp(63, 66, ["#####.", ".####."], "S4")
    cv.hrun(24, 34, 69, "S2")
    cv.hrun(34, 62, 71, "S2")
    cv.hrun(62, 72, 69, "S2")

    # Subtle 1px stone masonry block joints around the curved rim
    for (jx, jy0, jy1, jc) in (
        (29, 48, 51, "S2"),
        (66, 48, 51, "S1"),
        (21, 61, 64, "S2"),
        (74, 61, 64, "S1"),
        (34, 67, 70, "S2"),
        (34, 71, 73, "S0"),
        (48, 67, 70, "S2"),
        (48, 71, 73, "S0"),
        (61, 67, 70, "S1"),
        (61, 71, 73, "S0"),
    ):
        for jy in range(jy0, jy1 + 1):
            cv.put(jx, jy, jc)

    # ==================================================================
    # 2. Recessed 3/4 Inner Basin Wall (North) + Clear Blue Spring Water
    # ==================================================================
    cv.fill_poly(
        [
            (26, 52), (34, 50), (62, 50), (70, 52),
            (71, 56), (25, 56),
        ],
        "S2",
    )
    cv.fill_poly(
        [
            (26, 53), (34, 51), (62, 51), (70, 53),
            (71, 56), (25, 56),
        ],
        "S1",
    )
    cv.fill_poly([(53, 51), (63, 51), (71, 53), (71, 56), (53, 55)], "S0")

    # Inner Water Surface Polygon (x=24..72, y=52..67)
    water_poly = [
        (34, 52), (62, 52), (69, 55), (72, 60),
        (69, 64), (61, 67), (35, 67), (27, 64),
        (24, 60), (27, 55),
    ]
    # Step 2: Rich clear mid spring blue (#5088c4)
    cv.fill_poly(water_poly, "W1")

    # Step 1: Deep cool waterline shade (#1c4a44) tucked under north & east stone walls
    cv.fill_poly(
        [
            (27, 55), (34, 52), (62, 52), (69, 55),
            (71, 58), (66, 57), (60, 54), (35, 54), (26, 57),
        ],
        "W0",
    )
    cv.fill_poly([(67, 55), (72, 59), (71, 63), (68, 62), (67, 58)], "W0")

    # Step 3: Smooth sunlit bright cyan-blue pool foreground crescent (#80b0dc)
    cv.fill_poly(
        [
            (32, 62), (57, 62), (64, 63), (63, 65),
            (59, 67), (36, 67), (29, 65), (28, 63),
        ],
        "W2",
    )

    # ==================================================================
    # 3. Gentle Diagonal 3/4 Stepped Mossy Stone Trickle Channel
    # ==================================================================
    # Left mossy slate headstone (x=33..42, y=43..51)
    cv.fill_poly([(33, 44), (40, 43), (42, 46), (34, 47)], "S4")
    cv.fill_poly([(34, 47), (42, 46), (42, 51), (34, 51)], "S2")
    cv.hrun(35, 41, 50, "S1")
    cv.hrun(35, 41, 51, "S1")
    cv.stamp(32, 43, ["#####.", ".#####"], "F4")
    cv.stamp(33, 43, ["###", ".##"], "F5")

    # Right mossy slate headstone (x=51..62, y=43..51)
    cv.fill_poly([(50, 43), (59, 43), (61, 46), (52, 46)], "S3")
    cv.fill_poly([(52, 46), (61, 46), (61, 51), (53, 51)], "S1")
    cv.stamp(51, 44, ["####", ".###"], "S4")
    cv.hrun(54, 60, 50, "S0")
    cv.hrun(54, 60, 51, "S0")
    cv.stamp(57, 42, [".#####", "######", "..###."], "F3")
    cv.stamp(58, 42, ["####", ".##."], "F4")

    # Stepped diagonal slate bed between headstones
    cv.fill_poly([(41, 43), (50, 43), (54, 51), (43, 51)], "S1")
    cv.stamp(41, 43, ["######", ".#####"], "W0")
    cv.hrun(42, 46, 44, "W1")
    cv.hrun(43, 46, 45, "W2")
    cv.hrun(41, 43, 46, "S2")
    cv.stamp(44, 46, ["######", ".#####", "..####"], "W1")
    cv.hrun(45, 48, 47, "W2")
    cv.hrun(46, 49, 48, "W2")
    cv.hrun(43, 46, 49, "S2")
    cv.hrun(44, 46, 50, "S1")
    cv.stamp(47, 49, ["######", "######", ".#####"], "W1")
    cv.hrun(48, 51, 50, "W2")
    cv.hrun(49, 52, 51, "W2")
    cv.hrun(49, 52, 52, "W2")

    # Moss cushions hugging outer west/east rim shoulders
    cv.stamp(22, 53, ["#####.", ".####."], "F4")
    cv.stamp(23, 53, ["###", ".##"], "F5")
    cv.stamp(70, 53, [".#####", ".####."], "F3")
    cv.stamp(71, 53, ["###", ".##"], "F4")

    # ==================================================================
    # 4. 2 Subtle Pale-Blue Horizontal Ripple Arcs + Floating Sunlit Lilypad
    # ==================================================================
    # Pale-blue Horizontal Ripple Arc 1 (below trickle inflow, x=43..56, y=55..56)
    cv.hrun(46, 53, 55, "W2")
    cv.hrun(43, 46, 56, "W2")
    cv.hrun(53, 56, 56, "W2")
    cv.hrun(49, 51, 53, "C3")  # 3px sunlit inflow glint right at trickle entry

    # Pale-blue Horizontal Ripple Arc 2 (serene mid-left pool arc, x=31..45, y=58..59)
    cv.hrun(34, 42, 58, "W2")
    cv.hrun(31, 34, 59, "W2")
    cv.hrun(42, 45, 59, "W2")

    # Floating Sunlit Lilypad (x=55..63, y=59..63) — crisp 3/4 notched pad + bloom
    cv.stamp(
        55,
        60,
        [
            "..######.",
            ".####.###",
            ".########",
            "..######.",
        ],
        "F4",
    )
    cv.stamp(
        56,
        60,
        [
            ".###",
            "####",
            "###.",
        ],
        "F5",
    )
    cv.hrun(60, 62, 62, "F3")
    cv.hrun(57, 61, 63, "W0")
    cv.hrun(58, 60, 59, "C3")
    cv.hrun(58, 59, 60, "C3")
    cv.hrun(60, 61, 60, "BL2")


def draw_three_oak_crowns(cv: PixelCanvas) -> None:
    """Sculpt the 3 overlapping semicircular sanctuary oak crowns out of jagged
    stepped 2-5px Keyaki/Beodeul leaf-tuft clusters (holes=0, tight 2px bough
    crevices, open top-left sel-out, F0 ONLY on exterior bottom-right overhangs).
    """
    all_foliage: set[tuple[int, int]] = set()

    # ==================================================================
    # CROWN 1: Tall Central-Back Ancient Oak (x=23..72, y=2..35)
    # ==================================================================
    c1: set[tuple[int, int]] = set()
    c1 |= cv.fill_poly(
        [(31, 9), (60, 9), (67, 21), (63, 30), (32, 30), (27, 20)],
        "F2",
    )
    all_foliage |= c1

    # 1A. Lower-right bough (x=50..71, y=18..33)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (51, 18, "crown_m"), (59, 20, "right_wing"), (63, 23, "right_tip"),
            (51, 23, "shelf_w"), (57, 26, "hang_w"),
        ],
        mid_stamps=[
            (51, 18, "crown_m"), (58, 20, "right_tip"), (51, 22, "shelf_m"),
        ],
        olive_stamps=[
            (51, 18, "sun_m"), (57, 20, "sun_s"),
        ],
        sun_stamps=[
            (52, 18, "cap_4"),
        ],
    )

    # 1B. Lower-left bough (x=23..45, y=16..32)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (28, 16, "crown_m"), (23, 19, "left_wing"), (25, 23, "left_tip"),
            (29, 22, "shelf_w"), (31, 26, "hang_w"),
        ],
        mid_stamps=[
            (28, 16, "crown_m"), (23, 19, "left_wing"), (28, 22, "shelf_m"),
        ],
        olive_stamps=[
            (28, 16, "sun_m"), (24, 19, "sun_m"), (31, 20, "sun_s"),
        ],
        sun_stamps=[
            (29, 16, "sun_s"), (25, 19, "cap_4"),
        ],
        vein_notches=[(30, 17, 2)],
    )

    # 1C. Center-front lower bough overhanging the Y-fork (x=37..58, y=19..33)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (39, 19, "crown_l"), (37, 23, "shelf_w"), (45, 23, "shelf_w"),
            (39, 27, "hang_w"), (46, 27, "hang_w"),
        ],
        mid_stamps=[
            (39, 19, "crown_l"), (38, 23, "shelf_m"), (45, 23, "shelf_m"),
        ],
        olive_stamps=[
            (39, 19, "sun_l"), (38, 22, "sun_m"),
        ],
        sun_stamps=[
            (40, 19, "sun_m"), (46, 20, "cap_4"),
        ],
        vein_notches=[(42, 21, 2)],
    )

    # 1C-mid. Central heart bough bridging apex and lower-center (eliminates wide dark band!)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (38, 12, "crown_l"), (44, 13, "shelf_w"), (39, 15, "shelf_w"),
        ],
        mid_stamps=[
            (38, 12, "crown_l"), (44, 13, "shelf_m"), (39, 15, "shelf_m"),
        ],
        olive_stamps=[
            (39, 12, "sun_l"), (44, 13, "sun_s"),
        ],
        sun_stamps=[
            (40, 12, "sun_s"),
        ],
    )

    # 1D. Upper-right shoulder bough (x=50..69, y=9..22)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (51, 9, "crown_m"), (58, 11, "right_wing"), (61, 15, "right_tip"),
            (51, 14, "shelf_w"), (55, 17, "hang_w"),
        ],
        mid_stamps=[
            (51, 9, "crown_m"), (57, 11, "right_tip"), (51, 14, "shelf_m"),
        ],
        olive_stamps=[
            (51, 9, "sun_m"), (56, 11, "sun_s"), (51, 13, "sun_s"),
        ],
        sun_stamps=[
            (52, 9, "sun_s"), (56, 11, "cap_4"),
        ],
    )

    # 1E. Upper-left sunlit shoulder bough (x=27..47, y=7..21)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (31, 7, "crown_m"), (27, 10, "left_wing"), (28, 14, "left_tip"),
            (32, 13, "shelf_w"), (33, 16, "hang_w"),
        ],
        mid_stamps=[
            (31, 7, "crown_m"), (27, 10, "left_wing"), (31, 13, "shelf_m"),
        ],
        olive_stamps=[
            (31, 7, "sun_l"), (27, 10, "sun_m"), (33, 12, "sun_s"),
        ],
        sun_stamps=[
            (31, 7, "sun_m"), (28, 10, "sun_s"),
        ],
        vein_notches=[(33, 9, 3)],
    )

    # 1F. Tall Apex Crown Bough of Central Oak (x=36..58, y=2..14)
    draw_jagged_bough(
        cv, c1, all_foliage,
        base_stamps=[
            (39, 2, "crown_xl"), (36, 5, "left_wing"), (47, 5, "right_wing"),
            (38, 8, "shelf_w"), (45, 8, "shelf_w"),
        ],
        mid_stamps=[
            (39, 2, "crown_xl"), (36, 5, "left_wing"), (46, 5, "right_tip"),
            (38, 8, "shelf_m"), (44, 8, "shelf_m"),
        ],
        olive_stamps=[
            (39, 2, "crown_l"), (36, 5, "sun_m"), (45, 5, "sun_m"),
        ],
        sun_stamps=[
            (40, 2, "sun_l"), (37, 5, "sun_m"), (44, 5, "sun_s"),
        ],
        vein_notches=[(43, 4, 3), (39, 6, 2)],
    )

    seal_crown_and_overhang(cv, c1)
    cv.stamp(47, 18, ["###", ".##"], "B2")
    cv.stamp(53, 24, ["##", "##"], "B1")

    # ==================================================================
    # CROWN 2: Left Flanking Oak (x=3..37, y=10..42)
    # ==================================================================
    c2: set[tuple[int, int]] = set()
    c2 |= cv.fill_poly(
        [(9, 14), (29, 14), (34, 26), (29, 38), (9, 38), (5, 26)],
        "F2",
    )
    all_foliage |= c2

    # 2A. Inner-right bough overlapping central oak (x=21..37, y=21..37)
    draw_jagged_bough(
        cv, c2, all_foliage,
        base_stamps=[
            (21, 21, "crown_m"), (27, 23, "right_wing"), (29, 27, "right_tip"),
            (21, 26, "shelf_w"), (23, 31, "hang_w"),
        ],
        mid_stamps=[
            (21, 21, "crown_m"), (26, 23, "right_tip"), (21, 26, "shelf_m"),
        ],
        olive_stamps=[
            (21, 21, "sun_m"), (25, 23, "sun_s"),
        ],
        sun_stamps=[
            (22, 21, "sun_s"),
        ],
    )

    # 2B. Lower-left overhanging bough above left trunk fork (x=3..26, y=26..41)
    draw_jagged_bough(
        cv, c2, all_foliage,
        base_stamps=[
            (6, 26, "crown_l"), (3, 29, "left_wing"), (5, 33, "left_tip"),
            (9, 31, "shelf_w"), (14, 32, "shelf_w"), (8, 36, "hang_w"),
            (14, 36, "hang_w"),
        ],
        mid_stamps=[
            (6, 26, "crown_l"), (3, 29, "left_wing"), (8, 31, "shelf_m"),
            (13, 31, "shelf_m"),
        ],
        olive_stamps=[
            (6, 26, "sun_l"), (3, 29, "sun_m"), (9, 30, "sun_s"),
        ],
        sun_stamps=[
            (7, 26, "sun_m"), (4, 29, "sun_s"),
        ],
        vein_notches=[(8, 28, 2)],
    )

    # 2C-core. Mid-right heart bough of left oak (bridges upper & lower boughs!)
    draw_jagged_bough(
        cv, c2, all_foliage,
        base_stamps=[
            (14, 18, "crown_m"), (19, 19, "right_tip"), (14, 22, "shelf_w"),
        ],
        mid_stamps=[
            (14, 18, "crown_m"), (14, 21, "shelf_m"),
        ],
        olive_stamps=[
            (14, 18, "sun_m"), (18, 20, "sun_s"),
        ],
        sun_stamps=[
            (15, 18, "cap_4"),
        ],
    )

    # 2C. Mid-left sunlit bough (x=4..23, y=17..29)
    draw_jagged_bough(
        cv, c2, all_foliage,
        base_stamps=[
            (7, 17, "crown_m"), (4, 20, "left_wing"),
            (8, 22, "shelf_w"), (9, 24, "hang_w"),
        ],
        mid_stamps=[
            (7, 17, "crown_m"), (4, 20, "left_wing"), (8, 22, "shelf_m"),
        ],
        olive_stamps=[
            (7, 17, "sun_m"), (4, 20, "sun_m"), (10, 21, "sun_s"),
        ],
        sun_stamps=[
            (8, 17, "sun_s"), (5, 20, "sun_s"),
        ],
        vein_notches=[(8, 19, 2)],
    )

    # 2D. Upper apex bough of left oak (x=9..30, y=10..21)
    draw_jagged_bough(
        cv, c2, all_foliage,
        base_stamps=[
            (11, 10, "crown_xl"), (9, 13, "left_wing"), (20, 13, "right_wing"),
            (12, 16, "shelf_w"),
        ],
        mid_stamps=[
            (11, 10, "crown_l"), (9, 13, "left_tip"), (19, 13, "right_tip"),
            (12, 15, "shelf_m"),
        ],
        olive_stamps=[
            (11, 10, "sun_l"), (9, 13, "sun_m"), (16, 13, "sun_s"),
        ],
        sun_stamps=[
            (12, 10, "sun_l"), (10, 13, "sun_s"),
        ],
        vein_notches=[(14, 12, 3)],
    )

    seal_crown_and_overhang(cv, c2)
    cv.stamp(18, 29, ["##", "##"], "B2")

    # ==================================================================
    # CROWN 3: Right Flanking Oak (x=59..93, y=14..44)
    # ==================================================================
    c3: set[tuple[int, int]] = set()
    c3 |= cv.fill_poly(
        [(65, 18), (85, 18), (90, 30), (86, 41), (65, 40), (61, 29)],
        "F2",
    )
    all_foliage |= c3

    # 3A. Lower-right outer bough (x=72..93, y=28..44)
    draw_jagged_bough(
        cv, c3, all_foliage,
        base_stamps=[
            (73, 28, "crown_m"), (81, 30, "right_wing"), (84, 34, "right_tip"),
            (73, 33, "shelf_w"), (78, 35, "shelf_w"), (75, 39, "hang_w"),
            (80, 39, "hang_w"),
        ],
        mid_stamps=[
            (73, 28, "crown_m"), (80, 30, "right_tip"), (73, 33, "shelf_m"),
        ],
        olive_stamps=[
            (73, 28, "sun_m"), (78, 30, "sun_s"),
        ],
        sun_stamps=[
            (74, 28, "cap_4"),
        ],
    )

    # 3B. Lower-left inner bough overhanging right trunk fork (x=59..79, y=25..42)
    draw_jagged_bough(
        cv, c3, all_foliage,
        base_stamps=[
            (62, 25, "crown_m"), (59, 28, "left_wing"), (61, 32, "left_tip"),
            (64, 31, "shelf_w"), (68, 33, "shelf_w"), (64, 37, "hang_w"),
        ],
        mid_stamps=[
            (62, 25, "crown_m"), (59, 28, "left_wing"), (63, 31, "shelf_m"),
            (67, 32, "shelf_m"),
        ],
        olive_stamps=[
            (62, 25, "sun_m"), (59, 28, "sun_m"), (64, 30, "sun_s"),
        ],
        sun_stamps=[
            (63, 25, "sun_s"), (60, 28, "sun_s"),
        ],
        vein_notches=[(63, 27, 2)],
    )

    # 3C. Mid-right bough (x=68..91, y=20..33)
    draw_jagged_bough(
        cv, c3, all_foliage,
        base_stamps=[
            (69, 20, "crown_l"), (79, 22, "right_wing"), (82, 25, "right_tip"),
            (70, 24, "shelf_w"), (75, 25, "shelf_w"), (72, 27, "hang_w"),
        ],
        mid_stamps=[
            (69, 20, "crown_l"), (78, 22, "right_tip"), (70, 24, "shelf_m"),
            (75, 25, "shelf_m"),
        ],
        olive_stamps=[
            (69, 20, "sun_l"), (77, 22, "sun_s"), (70, 23, "sun_m"),
        ],
        sun_stamps=[
            (70, 20, "sun_m"), (75, 21, "cap_4"),
        ],
        vein_notches=[(72, 22, 2)],
    )

    # 3D. Upper apex bough of right oak (x=63..86, y=14..25)
    draw_jagged_bough(
        cv, c3, all_foliage,
        base_stamps=[
            (65, 14, "crown_xl"), (63, 17, "left_wing"), (75, 17, "right_wing"),
            (66, 19, "shelf_w"),
        ],
        mid_stamps=[
            (65, 14, "crown_l"), (63, 17, "left_tip"), (74, 17, "right_tip"),
            (66, 19, "shelf_m"),
        ],
        olive_stamps=[
            (65, 14, "sun_l"), (63, 17, "sun_m"), (71, 17, "sun_s"),
        ],
        sun_stamps=[
            (66, 14, "sun_l"), (64, 17, "sun_s"),
        ],
        vein_notches=[(68, 16, 3)],
    )

    seal_crown_and_overhang(cv, c3)
    cv.stamp(75, 32, ["##", "##"], "B2")


def clean_single_pixel_speckles(cv: PixelCanvas) -> None:
    """Guarantee ZERO 1px isolated opaque dust and ZERO 1px color hash noise."""
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.px[y][x][3] == 0:
                continue
            nbrs = [
                cv.get(x - 1, y),
                cv.get(x + 1, y),
                cv.get(x, y - 1),
                cv.get(x, y + 1),
            ]
            if all(n[3] == 0 for n in nbrs):
                cv.px[y][x] = TRANSPARENT

    for y in range(42):
        for x in range(cv.w):
            if cv.px[y][x] == PAL["F0"]:
                if cv.get(x, y - 1)[3] == 0 or cv.get(x - 1, y)[3] == 0:
                    cv.px[y][x] = PAL["F2"]

    ramp_groups = [
        {PAL["F0"], PAL["F1"], PAL["F2"], PAL["F3"], PAL["F4"], PAL["F5"]},
        {PAL["B0"], PAL["B1"], PAL["B2"], PAL["B3"]},
        {PAL["S0"], PAL["S1"], PAL["S2"], PAL["S3"], PAL["S4"]},
        {PAL["W0"], PAL["W1"], PAL["W2"], PAL["C3"]},
    ]

    for _ in range(5):
        visited = [[False] * cv.w for _ in range(cv.h)]
        changed = False
        for y in range(cv.h):
            for x in range(cv.w):
                c = cv.px[y][x]
                if c[3] == 0 or visited[y][x]:
                    continue
                q = deque([(x, y)])
                visited[y][x] = True
                comp = [(x, y)]
                while q:
                    cx, cy = q.popleft()
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < cv.w and 0 <= ny < cv.h and not visited[ny][nx]:
                            if cv.px[ny][nx] == c:
                                visited[ny][nx] = True
                                q.append((nx, ny))
                                comp.append((nx, ny))
                if len(comp) == 1:
                    sx, sy = comp[0]
                    nbr_cols = [
                        cv.get(nx, ny)
                        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1))
                        if cv.get(nx, ny)[3] == 255
                    ]
                    if not nbr_cols:
                        cv.px[sy][sx] = TRANSPARENT
                        changed = True
                        continue
                    same_ramp = [
                        nc for nc in nbr_cols
                        if any(c in g and nc in g for g in ramp_groups)
                    ]
                    pool = same_ramp if same_ramp else nbr_cols
                    cv.px[sy][sx] = Counter(pool).most_common(1)[0][0]
                    changed = True
        if not changed:
            break


def build_sprite() -> Image.Image:
    cv = PixelCanvas(W, H)
    draw_moss_banks(cv)
    draw_central_oak_trunk(cv)
    draw_flanking_trunks_and_roots(cv)
    draw_spring_basin_and_trickle(cv)
    draw_three_oak_crowns(cv)
    clean_single_pixel_speckles(cv)

    im = Image.new("RGBA", (W, H))
    im.putdata([cv.px[y][x] for y in range(H) for x in range(W)])
    return im


def main() -> None:
    out_path = (
        Path(__file__).resolve().parent
        / "pieces"
        / "bd-eco-grove-spring-glade.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    im.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
