#!/usr/bin/env python3
"""Blank-slate fresh redraw for beodeul_city 3/4 sprite:
bd-eco-elder-boulder-throne (80x96 px = 5x6 tiles).

Sculpts an ancient twisted elder oak enthroned atop a 2-tier 3/4 faceted mossy
slate boulder gripped by 4 thick cylindrical gnarled roots that hug the 3/4 rock
ledges and cascade into the soil, crowned with deeply serrated Keyaki/Oak stepped
2-5px leaf-tuft canopy shelves.
100% locked to palette_oak_ecosystem_24.json, zero blob()/fillEllipse, zero 1px noise.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

W, H = 80, 96

HEX_PALETTE = {
    # Foliage / Moss (6)
    "F0": "#071d1b",
    "F1": "#133120",
    "F2": "#254d2c",
    "F3": "#366324",
    "F4": "#587937",
    "F5": "#94b353",
    # Bark / Wood (4)
    "B0": "#2e2016",
    "B1": "#4c3620",
    "B2": "#70502e",
    "B3": "#967042",
    # Mossy Slate Stone (5)
    "S0": "#2b3934",
    "S1": "#6f7c78",
    "S2": "#929491",
    "S3": "#b4c8b0",
    "S4": "#d9d2be",
    # Fungi (4)
    "M0": "#8c2a24",
    "M1": "#a25a30",
    "M2": "#dc9f5c",
    "M3": "#fff0c0",
    # Woodland Blooms (3 + M3)
    "W0": "#1c4a44",
    "W1": "#524cb1",
    "W2": "#7a92c0",
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {k: hex_to_rgba(v) for k, v in HEX_PALETTE.items()}
TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set_px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = col

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return TRANSPARENT

    def fill_poly(
        self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]
    ) -> None:
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[k] + 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.grid[y][x] = col

    def stamp_rows(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        mapping: dict[str, tuple[int, int, int, int]],
        only_over_opaque: bool = False,
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                col = mapping.get(ch)
                if col is None:
                    continue
                px, py = ox + dx, oy + dy
                if 0 <= px < self.w and 0 <= py < self.h:
                    if only_over_opaque and self.grid[py][px][3] == 0:
                        continue
                    self.grid[py][px] = col

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        img.putdata([px for row in self.grid for px in row])
        return img


# ---------------------------------------------------------------------------
# Cohesive stepped 2-5px pixel leaf-tuft stamps (serrated notched edges,
# solid interior cores so zero Swiss-cheese pinholes appear!)
# ---------------------------------------------------------------------------
TUFT_STAMPS: list[list[str]] = [
    # 0: Broad serrated keyaki shingle (8x5)
    [
        "..####..",
        "#######.",
        "########",
        ".######.",
        "..####..",
    ],
    # 1: Left-jutting notched oak tuft (7x5)
    [
        ".#####.",
        "######.",
        "#######",
        ".#####.",
        "..###..",
    ],
    # 2: Right-flaring stepped leaf pad (8x5)
    [
        ".#####..",
        "#######.",
        ".#######",
        "..######",
        "...###..",
    ],
    # 3: Twin-tooth serrated leaf cluster (9x5)
    [
        ".###.###.",
        "########.",
        "#########",
        ".#######.",
        "..#####..",
    ],
    # 4: Compact stepped highlight shingle (6x3)
    [
        ".####.",
        "######",
        ".###..",
    ],
    # 5: Jagged right overhanging bough tip (7x4)
    [
        "#####..",
        "######.",
        ".######",
        "..####.",
    ],
    # 6: Jagged left serrated leaf spray (7x4)
    [
        "..#####",
        ".######",
        "######.",
        ".####..",
    ],
]


def stamp_mask(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    stamp_idx: int,
    col: tuple[int, int, int, int],
    only_over_set: set[tuple[int, int]] | None = None,
) -> set[tuple[int, int]]:
    rows = TUFT_STAMPS[stamp_idx % len(TUFT_STAMPS)]
    sh = len(rows)
    sw = len(rows[0])
    ox = cx - sw // 2
    oy = cy - sh // 2
    placed: set[tuple[int, int]] = set()
    for dy, r in enumerate(rows):
        for dx, ch in enumerate(r):
            if ch == "#":
                px, py = ox + dx, oy + dy
                if 0 <= px < cv.w and 0 <= py < cv.h:
                    if only_over_set is None or (px, py) in only_over_set:
                        cv.set_px(px, py, col)
                        placed.add((px, py))
    return placed


# ---------------------------------------------------------------------------
# 1. Monumental 2-Tier 3/4 Mossy Slate Boulder Throne (y = 49..91)
#    Broad sunlit horizontal 3/4 top planes + clean monotonic angled rock facets
# ---------------------------------------------------------------------------
def build_boulder_throne(cv: PixelCanvas) -> set[tuple[int, int]]:
    boulder_pixels: set[tuple[int, int]] = set()

    def poly_rock(pts: list[tuple[float, float]], key: str) -> None:
        cv.fill_poly(pts, C[key])

    # === TIER 2 (LOWER STEPPED TERRACE & BUTTRESS PLINTH, x=8..72, y=66..90) ===

    # 2A. Left Sunlit Buttress Block (x=8..27, y=66..89)
    # Left-facing 45-deg sunlit cheek facet (#b4c8b0 upper, #929491 lower)
    poly_rock([(8, 72), (15, 67), (16, 88), (9, 87), (8, 80)], "S2")
    poly_rock([(8, 72), (15, 67), (16, 78), (8, 79)], "S3")
    # Front-left vertical slate slab (#929491 upper, #6f7c78 lower bevel band)
    poly_rock([(15, 73), (27, 74), (27, 89), (15, 88)], "S2")
    poly_rock([(14, 84), (27, 85), (27, 89), (12, 88)], "S1")
    # Broad horizontal 3/4 TOP PLANE of Left Buttress (y=66..73)
    poly_rock([(9, 71), (16, 66), (28, 67), (27, 74), (15, 73)], "S3")
    poly_rock([(10, 71), (16, 66), (25, 67), (24, 72), (14, 72)], "S4")
    # Crisp 1px front bevel lip
    poly_rock([(14, 72), (26, 73), (26, 74), (14, 73)], "S4")

    # 2B. Center Monumental Throne Plinth (x=25..53, y=69..90)
    # Broad front vertical slate cliff face: monotonic top-left (#929491) -> bottom-right (#6f7c78)
    poly_rock([(25, 75), (52, 75), (52, 90), (25, 90)], "S2")
    # Angled diagonal rock facet plane stepping cleanly to #6f7c78 on right/lower half
    poly_rock([(39, 76), (52, 75), (52, 90), (31, 90)], "S1")
    # Crisp 2px chiseled vertical corner chamfer on right edge of center plinth
    poly_rock([(48, 76), (53, 75), (53, 90), (47, 90)], "S0")
    # Broad 3/4 Horizontal TOP TERRACE of Center Plinth (y=69..76)
    poly_rock([(25, 70), (53, 70), (52, 76), (25, 76)], "S3")
    poly_rock([(26, 71), (45, 71), (44, 75), (26, 75)], "S4")
    # Crisp 1-2px front sunlit lip across center terrace
    poly_rock([(26, 75), (46, 75), (46, 77), (26, 76)], "S4")
    poly_rock([(46, 75), (52, 75), (52, 76), (46, 76)], "S3")

    # 2C. Right Stepped Outcrop Block (x=52..72, y=67..89)
    # Front-right vertical facet (#6f7c78) & far-right shaded cliff wall (#2b3934)
    poly_rock([(52, 73), (65, 73), (65, 89), (52, 89)], "S1")
    poly_rock([(63, 71), (72, 70), (72, 82), (70, 88), (63, 89)], "S0")
    poly_rock([(53, 85), (65, 84), (65, 89), (53, 89)], "S0")
    # Small lit top-left bevel corner on front-right face
    poly_rock([(53, 74), (59, 74), (58, 79), (53, 80)], "S2")
    # Broad 3/4 Horizontal TOP PLANE of Right Outcrop (y=67..74)
    poly_rock([(52, 68), (64, 67), (72, 70), (64, 74), (52, 74)], "S2")
    poly_rock([(53, 68), (63, 67), (64, 73), (53, 73)], "S3")

    # === TIER 1 (UPPER THRONE BLOCK, x=13..66, y=49..71) ===

    # Grounding shadow cast by Tier 1 cliff base onto back of Tier 2 top terraces
    poly_rock([(17, 67), (63, 68), (61, 71), (25, 72), (18, 69)], "S0")
    poly_rock([(24, 71), (52, 71), (51, 73), (25, 73)], "S1")

    # U1. Left-facing sunlit upper cheek facet (x=13..23, y=53..68)
    poly_rock([(13, 55), (22, 51), (23, 68), (15, 67), (13, 62)], "S2")
    poly_rock([(13, 55), (22, 51), (22, 61), (13, 60)], "S3")

    # U2. Broad front-left & center upper vertical slate cliff (x=22..48, y=58..70)
    poly_rock([(22, 58), (48, 58), (48, 70), (22, 69)], "S2")
    # Clean angled lower-right rock cleavage facet (#6f7c78)
    poly_rock([(36, 59), (48, 58), (48, 70), (30, 70)], "S1")
    poly_rock([(22, 66), (34, 67), (34, 70), (22, 69)], "S1")

    # U3. Right-facing upper shaded slate cliff wall (x=48..66, y=54..70)
    poly_rock([(48, 58), (58, 57), (58, 70), (48, 70)], "S1")
    poly_rock([(56, 57), (66, 54), (66, 66), (62, 69), (55, 70)], "S0")
    # Deep 2px under-ledge overhang shadow between Tier 1 & Tier 2 on right
    poly_rock([(46, 69), (62, 68), (61, 71), (46, 71)], "F0")

    # Broad Unmistakable 3/4 Horizontal TOP TABLE of Upper Throne (x=14..65, y=49..59)
    poly_rock(
        [(14, 55), (23, 50), (55, 50), (65, 54), (63, 58), (52, 59), (22, 58)],
        "S3",
    )
    # Wide sunlit upper-left & front-center horizontal slate table slabs (#d9d2be)
    poly_rock([(15, 55), (24, 50), (45, 50), (44, 58), (22, 58)], "S4")
    # Crisp 1-2px front sunlit bevel lip of Upper Throne
    poly_rock([(21, 57), (47, 57), (47, 59), (21, 58)], "S4")
    poly_rock([(47, 57), (56, 57), (56, 59), (47, 59)], "S3")
    # Dappled right-rear top table plane
    poly_rock([(49, 51), (57, 51), (65, 54), (63, 58), (54, 58), (50, 56)], "S2")

    # Flat 3/4 dark contact socket on upper throne seat where trunk base rests (y=52..56)
    poly_rock([(32, 52), (49, 52), (50, 56), (32, 56)], "S1")
    poly_rock([(35, 53), (49, 53), (49, 56), (36, 56)], "S0")

    # === FOREGROUND FACETED CORNER STONES ===
    # Left nestled stone (x=15..22, y=86..90)
    poly_rock([(15, 88), (18, 86), (22, 87), (22, 90), (15, 90)], "S2")
    poly_rock([(16, 87), (19, 86), (21, 87), (19, 88), (16, 88)], "S4")
    poly_rock([(19, 88), (22, 87), (22, 90), (19, 90)], "S1")

    # Right nestled stone (x=56..63, y=86..90)
    poly_rock([(56, 87), (60, 86), (63, 87), (63, 90), (56, 90)], "S1")
    poly_rock([(56, 87), (60, 86), (61, 88), (56, 88)], "S3")
    poly_rock([(60, 88), (63, 87), (63, 90), (60, 90)], "S0")

    # === LUSH 3/4 MOSS CUSHIONS ON BOULDER SHOULDERS & ALTAR LEDGE ===
    moss_map = {
        "5": C["F5"],
        "4": C["F4"],
        "3": C["F3"],
        "2": C["F2"],
        "1": C["F1"],
    }
    # Left upper throne rim moss pad (leaves bright #d9d2be top table clearly visible!)
    cv.stamp_rows(
        13,
        51,
        [
            "..5544..",
            ".554433.",
            "5443322.",
            ".33221..",
        ],
        moss_map,
    )
    # Right upper throne shoulder moss cushion
    cv.stamp_rows(
        56,
        53,
        [
            ".44433..",
            "4454332.",
            ".3322211",
            "..2211..",
        ],
        moss_map,
    )
    # Center lower terrace mossy sanctuary pad draping over front bevel lip (x=34..46, y=72..79)
    cv.stamp_rows(
        34,
        72,
        [
            "..55544433..",
            ".5544433322.",
            "54443332221.",
            ".4433222111.",
            "..33222111..",
            "...22211....",
        ],
        moss_map,
    )
    # Lower-left terrace moss tuft
    cv.stamp_rows(
        9,
        68,
        [
            ".5544.",
            "544332",
            ".3321.",
        ],
        moss_map,
    )

    for y in range(48, 92):
        for x in range(6, 75):
            if cv.get_px(x, y)[3] > 0:
                boulder_pixels.add((x, y))
    return boulder_pixels


# ---------------------------------------------------------------------------
# 2. Cylindrical 45-deg Top-Left Bark Limbs, Enthroned Trunk & 4 Knuckled Roots
# ---------------------------------------------------------------------------
def sample_polyline(
    pts: list[tuple[float, float, float]], steps_per_seg: int = 24
) -> list[tuple[float, float, float]]:
    raw: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        for s in range(steps_per_seg):
            t = s / steps_per_seg
            raw.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    raw.append(pts[-1])
    return raw


def draw_cylindrical_limb(
    cv: PixelCanvas,
    control_pts: list[tuple[float, float, float]],
    boulder_pixels: set[tuple[int, int]] | None = None,
    cast_rock_shadow: bool = False,
    shade_bias: float = 0.0,
    max_y_clip: int = 95,
) -> set[tuple[int, int]]:
    samples = sample_polyline(control_pts, steps_per_seg=28)

    min_x = max(0, int(min(s[0] - s[2] - 3 for s in samples)))
    max_x = min(cv.w - 1, int(max(s[0] + s[2] + 3 for s in samples)))
    min_y = max(0, int(min(s[1] - s[2] - 3 for s in samples)))
    max_y = min(cv.h - 1, max_y_clip, int(max(s[1] + s[2] + 3 for s in samples)))

    limb_mask: dict[tuple[int, int], float] = {}
    for py in range(min_y, max_y + 1):
        for px in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_s = None
            for sx, sy, sr in samples:
                dx = px + 0.5 - sx
                dy = py + 0.5 - sy
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = (sx, sy, sr)
            if best_s is None:
                continue
            sx, sy, sr = best_s
            if math.sqrt(best_d2) <= sr:
                dx = (px + 0.5 - sx) / max(sr, 0.8)
                dy = (py + 0.5 - sy) / max(sr, 0.8)
                illum = (dx * 0.74 + dy * 0.67) + shade_bias
                limb_mask[(px, py)] = illum

    if cast_rock_shadow and boulder_pixels is not None:
        dark_stone_map = {
            C["S4"]: C["S1"],
            C["S3"]: C["S0"],
            C["S2"]: C["S0"],
            C["S1"]: C["F0"],
            C["S0"]: C["F0"],
            C["F5"]: C["F2"],
            C["F4"]: C["F1"],
            C["F3"]: C["F0"],
            C["F2"]: C["F0"],
        }
        for (px, py) in limb_mask:
            for ox, oy in ((1, 1), (2, 1), (1, 2)):
                sx, sy = px + ox, py + oy
                if (sx, sy) not in limb_mask and (sx, sy) in boulder_pixels:
                    cur = cv.get_px(sx, sy)
                    if cur in dark_stone_map:
                        cv.set_px(sx, sy, dark_stone_map[cur])

    for (px, py), illum in limb_mask.items():
        if illum < -0.34:
            col = C["B3"]
        elif illum < 0.24:
            col = C["B2"]
        elif illum < 0.66:
            col = C["B1"]
        else:
            col = C["B0"]
        cv.set_px(px, py, col)

    return set(limb_mask.keys())


def build_trunk_and_roots(
    cv: PixelCanvas, boulder_pixels: set[tuple[int, int]]
) -> set[tuple[int, int]]:
    bark_pixels: set[tuple[int, int]] = set()

    # --- Ancient Twisted Elder Trunk Enthroned Flatly on Upper Stone Table (y=34..55) ---
    # Clipped cleanly at y=55 so the trunk sits ON the stone seat (no hanging pouch!)
    bark_pixels |= draw_cylindrical_limb(
        cv,
        [
            (40.5, 53.5, 7.6),
            (39.5, 48.0, 6.9),
            (38.2, 42.5, 6.5),
            (39.5, 36.5, 6.4),
        ],
        shade_bias=-0.02,
        max_y_clip=55,
    )

    # --- 4 Thick Cylindrical Gnarled Roots Hugging the 2-Tier 3/4 Rock Ledges ---
    # Notice how each root hugs horizontally across the 3/4 top planes, knuckles sharply
    # over the rock bevel lips, drops down the cliff facets, and splays into 3/4 toes!

    # Root 1: Far-left buttress root (leaves left #d9d2be upper table exposed at x=16..24!)
    bark_pixels |= draw_cylindrical_limb(
        cv,
        [
            (34.5, 52.0, 3.1),
            (26.5, 53.5, 2.8),  # hugs upper throne seat leftwards
            (23.0, 57.5, 2.7),  # knuckles over upper cliff lip
            (21.5, 67.0, 2.6),  # drops down upper cliff face
            (13.5, 70.5, 2.5),  # crawls horizontally across left lower terrace!
            (12.0, 74.0, 2.5),  # knuckles over lower terrace front lip
            (11.5, 87.5, 2.2),  # grips down lower left rock face
        ],
        boulder_pixels=boulder_pixels,
        cast_rock_shadow=True,
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(11.5, 87.5, 2.1), (7.8, 89.5, 1.5)], shade_bias=-0.05
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(12.0, 87.5, 2.0), (14.5, 90.0, 1.5)], shade_bias=0.10
    )

    # Root 2: Front-left throne gripper root
    bark_pixels |= draw_cylindrical_limb(
        cv,
        [
            (37.0, 53.5, 3.2),
            (33.0, 58.0, 2.9),  # knuckles over front-left upper throne lip
            (31.5, 69.5, 2.7),  # descends upper cliff
            (27.5, 73.5, 2.7),  # hugs across bright center-left terrace shelf
            (26.0, 76.5, 2.6),  # knuckles over lower plinth lip
            (25.0, 88.5, 2.3),  # descends to soil
        ],
        boulder_pixels=boulder_pixels,
        cast_rock_shadow=True,
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(24.8, 88.2, 2.1), (21.2, 90.5, 1.5)], shade_bias=-0.05
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(25.3, 88.2, 2.0), (28.5, 90.8, 1.5)], shade_bias=0.12
    )

    # Root 3: Front-right knuckled altar root (frames central moss cushion & blooms!)
    bark_pixels |= draw_cylindrical_limb(
        cv,
        [
            (43.5, 53.5, 3.2),
            (46.5, 58.0, 2.9),  # knuckles over upper front-right lip
            (47.2, 69.5, 2.7),  # descends upper cliff
            (50.2, 74.0, 2.6),  # steps across right-center terrace shelf
            (50.8, 88.5, 2.3),  # descends lower front-right seam
        ],
        boulder_pixels=boulder_pixels,
        cast_rock_shadow=True,
        shade_bias=0.06,
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(50.5, 88.2, 2.0), (47.2, 90.8, 1.5)], shade_bias=0.04
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(51.3, 88.2, 2.0), (54.8, 90.5, 1.5)], shade_bias=0.18
    )

    # Root 4: Far-right clamping anchor root (leaves right upper table visible at x=50..58!)
    bark_pixels |= draw_cylindrical_limb(
        cv,
        [
            (46.5, 52.0, 3.0),
            (54.0, 54.0, 2.7),  # hugs upper throne seat rightwards
            (58.5, 58.5, 2.6),  # hooks over upper-right cliff lip
            (59.5, 68.5, 2.5),  # drops onto right lower outcrop shelf
            (65.5, 72.5, 2.5),  # crawls across right outcrop top plane
            (66.5, 87.5, 2.1),  # clamps down right cliff wall
        ],
        boulder_pixels=boulder_pixels,
        cast_rock_shadow=True,
        shade_bias=0.14,
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(66.2, 87.5, 1.9), (63.8, 89.8, 1.4)], shade_bias=0.12
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(67.0, 87.5, 1.9), (70.5, 89.5, 1.4)], shade_bias=0.22
    )

    # --- Sweeping Primary Boughs Supporting Canopy Tiers ---
    bark_pixels |= draw_cylindrical_limb(
        cv, [(37.5, 39.5, 4.5), (28.5, 35.0, 3.4), (19.5, 31.0, 2.5)], shade_bias=-0.04
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(38.5, 36.8, 4.7), (33.0, 28.5, 3.5), (27.0, 21.0, 2.5)], shade_bias=-0.02
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(41.0, 36.8, 4.5), (46.0, 28.0, 3.4), (51.0, 20.5, 2.5)], shade_bias=0.08
    )
    bark_pixels |= draw_cylindrical_limb(
        cv, [(42.5, 40.2, 4.3), (52.0, 36.5, 3.3), (60.5, 33.5, 2.4)], shade_bias=0.14
    )

    # Flowing 45-deg twisted bark ridges & furrows on trunk (zero 0-deg poles, zero 2x2 holes)
    bark_detail_map = {"3": C["B3"], "2": C["B2"], "1": C["B1"], "0": C["B0"]}
    cv.stamp_rows(
        34,
        39,
        [
            ".33..11..00.",
            "3322..11..00",
            "32211..11.00",
            ".2211...110.",
            ".33211..110.",
            "332211...100",
            "3221122..100",
            ".211..22.110",
            ".3322..11100",
            "332211..1100",
            ".2211....100",
        ],
        bark_detail_map,
        only_over_opaque=True,
    )

    return bark_pixels


# ---------------------------------------------------------------------------
# 3. Deeply Serrated Keyaki/Oak Stepped Leaf-Tuft Canopy Shelves (y = 3..49)
#    Matches bd-eco-elder-split-sanctuary.png (8.9) & bd-eco-grove-duo-overlap.png (8.9)!
# ---------------------------------------------------------------------------
def fill_canopy_pinholes(cv: PixelCanvas, y_max: int = 50) -> None:
    """Eliminate tiny 1-4px accidental sky pinholes inside leaf lobes while
    preserving intentional outer serrations and bough windows."""
    for _ in range(3):
        to_fill: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(2, y_max):
            for x in range(2, cv.w - 2):
                if cv.get_px(x, y)[3] != 0:
                    continue
                n4 = [
                    cv.get_px(x - 1, y),
                    cv.get_px(x + 1, y),
                    cv.get_px(x, y - 1),
                    cv.get_px(x, y + 1),
                ]
                opaque = [c for c in n4 if c[3] > 0]
                if len(opaque) >= 3:
                    counts: dict[tuple[int, int, int, int], int] = {}
                    for c in opaque:
                        counts[c] = counts.get(c, 0) + 1
                    best = max(counts.items(), key=lambda kv: kv[1])[0]
                    to_fill.append((x, y, best))
        for x, y, col in to_fill:
            cv.set_px(x, y, col)


def draw_serrated_canopy_shelf(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    half_w: int,
    half_h: int,
    sun_exposure: float = 1.0,
    seed: int = 0,
) -> None:
    """Sculpt a dense, deeply serrated 3/4 oak/keyaki foliage shelf from stepped
    2-5px leaf-tuft stamps with Beodeul's crisp shingle value rhythm:
      - 1px open #587937 / #94b353 top-left rim (zero dark outline ring)
      - #94b353 sunlit leaf-tuft caps starting 1px below top rim + stepped 2-4px gleams
      - Interlocking 2-5px #587937, #366324 & #254d2c shingled leaf clusters (zero flat seas!)
      - Crisp #254d2c -> #133120 -> #071d1b right-flank & under-shelf crevice shadow
        so overlapping shelves carve deep 3D valleys between left & right bough crowns!
    """
    tuft_nodes: list[tuple[int, int, int, float, float, float]] = []
    idx = seed * 17 + 5
    for ry in range(-half_h, half_h + 1, 2):
        ny = ry / max(half_h, 1)
        span_ratio = max(0.36, 1.0 - 0.48 * (ny * ny) + (0.10 if ny > 0 else 0.0))
        row_hw = max(4, int(round(half_w * span_ratio)))
        stagger = ((ry // 2) & 1) * 2
        for rx in range(-row_hw + stagger, row_hw + 1, 3):
            nx = rx / max(half_w, 1)
            jx = ((idx * 7 + 1) % 3) - 1
            jy = ((idx * 11 + 3) % 3) - 1
            arch_y = int(round(-1.4 * (1.0 - nx * nx)))
            tx = cx + rx + jx
            ty = cy + ry + jy + arch_y
            # Stronger 45-deg top-left directional gradient + local shingle wave
            shingle_wave = 0.14 if (((rx // 3) + (ry // 2) + seed) % 3 == 0) else -0.06
            illum = 0.56 * nx + 0.84 * ny + shingle_wave - 0.10 * (sun_exposure - 0.80)
            st_id = (idx + abs(rx)) % 4
            tuft_nodes.append((tx, ty, st_id, illum, nx, ny))
            idx += 1

    # Protruding outer serrated leaf-tip tufts around shelf perimeter
    outer_notches = [
        (-1.08, -0.12, 6),
        (-0.88, -0.60, 1),
        (-0.44, -0.96, 4),
        (0.06, -1.00, 4),
        (0.56, -0.86, 2),
        (0.98, -0.42, 5),
        (1.08, 0.10, 5),
        (-0.98, 0.36, 6),
        (0.88, 0.50, 5),
    ]
    for k, (ax, ay, st_id) in enumerate(outer_notches):
        if ((k + seed) % 5) == 4:
            continue
        tx = cx + int(round(ax * (half_w - 1)))
        ty = cy + int(round(ay * (half_h - 1)))
        illum = 0.56 * ax + 0.84 * ay - 0.10 * (sun_exposure - 0.80)
        tuft_nodes.append((tx, ty, st_id, illum, ax, ay))

    # 1. Under-shelf & right-valley deep shadow pockets (F0 & F1)
    for tx, ty, st_id, illum, _, _ in sorted(tuft_nodes, key=lambda t: -t[3]):
        if illum >= 0.48:
            stamp_mask(cv, tx, ty + 1, st_id, C["F0"])
        elif illum >= 0.20:
            stamp_mask(cv, tx, ty + 1, st_id, C["F1"])

    # 2. Cool & rich forest-green core leaf tufts (F2 & F3 — covers main mid body!)
    for tx, ty, st_id, illum, _, _ in sorted(tuft_nodes, key=lambda t: -t[3]):
        if 0.06 <= illum < 0.44:
            stamp_mask(cv, tx, ty, st_id, C["F2"])
        elif -0.38 <= illum < 0.12:
            stamp_mask(cv, tx, ty, st_id, C["F3"])

    # 3. Sunlit mid-olive upper-left leaf tufts (F4 = #587937 — tight upper-left crescent!)
    for tx, ty, st_id, illum, _, _ in sorted(tuft_nodes, key=lambda t: -t[3]):
        if illum < -0.32:
            col = C["F4"] if sun_exposure >= 0.42 else C["F3"]
            stamp_mask(cv, tx, ty, 4 if (st_id & 1) else 1, col)

    # 4. Crisp stepped #94b353 (F5) sunlit leaf-tuft shingles starting 1px below
    #    actual topmost serrated shelf crest (cy - half_h - 2) + interlocking
    #    #587937 / #366324 leaf notches (exact 1:1 bd-eco-elder-split-sanctuary parity!)
    top_y = cy - half_h - 2
    if sun_exposure >= 0.60:
        shingle_map = {
            "5": C["F5"],
            "4": C["F4"],
            "3": C["F3"],
            "2": C["F2"],
            "1": C["F1"],
        }
        if half_w >= 11:
            cv.stamp_rows(
                cx - half_w + 2,
                top_y,
                [
                    "...5555...4444.....",
                    ".45555554.555544...",
                    "55555545555554433..",
                    "45554434555443332..",
                    ".455433.4554332244.",
                    "..44332..443322.554",
                    "...3322..44553..332",
                    "....332...3322..221",
                ],
                shingle_map,
                only_over_opaque=True,
            )
        else:
            cv.stamp_rows(
                cx - half_w + 2,
                top_y,
                [
                    "..5555..44..",
                    ".5555554554.",
                    "45554455543.",
                    ".4554344332.",
                    "..4432.5532.",
                    "...332..332.",
                ],
                shingle_map,
                only_over_opaque=True,
            )


def build_elder_canopy(cv: PixelCanvas) -> None:
    """Layer 11 serrated architectural Keyaki/Oak leaf-tuft shelves with a deep
    3D crown valley between left & right boughs and visible gnarled bough forks."""

    # --- Tier A: Rear Central Crest & Outer Wing Backdrop Shelves ---
    # 1. Rear-center deep crown crest (sits behind left & right upper crowns, y=3..17)
    draw_serrated_canopy_shelf(
        cv, cx=41, cy=10, half_w=10, half_h=6, sun_exposure=0.72, seed=1
    )
    # 2. Far-right upper-mid sweeping wing (x=50..76, y=11..25)
    draw_serrated_canopy_shelf(
        cv, cx=62, cy=18, half_w=12, half_h=6, sun_exposure=0.70, seed=2
    )
    # 3. Far-left wide drooping bough pad (x=3..27, y=24..40)
    draw_serrated_canopy_shelf(
        cv, cx=15, cy=32, half_w=11, half_h=6, sun_exposure=0.84, seed=3
    )
    # 4. Far-right drooping outer oak bough pad (x=53..77, y=24..41)
    draw_serrated_canopy_shelf(
        cv, cx=65, cy=32, half_w=11, half_h=6, sun_exposure=0.58, seed=4
    )

    # Deep dark interior canopy hollow & vertical central valley behind boughs
    cv.fill_poly([(25, 22), (55, 22), (57, 37), (23, 37)], C["F0"])
    cv.fill_poly([(35, 11), (46, 11), (47, 23), (34, 23)], C["F1"])
    cv.fill_poly([(37, 13), (44, 13), (45, 23), (36, 23)], C["F0"])

    # Re-draw upper gnarled bough forks emerging into the dark canopy hollow!
    draw_cylindrical_limb(
        cv, [(38.5, 36.8, 3.8), (32.5, 28.5, 2.8)], shade_bias=0.08
    )
    draw_cylindrical_limb(
        cv, [(41.2, 36.8, 3.6), (47.2, 29.0, 2.7)], shade_bias=0.20
    )
    draw_cylindrical_limb(
        cv, [(36.5, 38.8, 3.4), (27.0, 34.2, 2.5)], shade_bias=0.05
    )
    draw_cylindrical_limb(
        cv, [(43.2, 39.8, 3.3), (53.8, 35.2, 2.4)], shade_bias=0.22
    )

    # --- Tier B: Lower Flanking Foliage Clusters Framing the Trunk ---
    # 5. Lower-left front bough tuft (x=10..29, y=33..46)
    draw_serrated_canopy_shelf(
        cv, cx=19, cy=39, half_w=9, half_h=5, sun_exposure=0.90, seed=5
    )
    # 6. Lower-right drooping foliage skirt (x=51..71, y=34..48)
    draw_serrated_canopy_shelf(
        cv, cx=60, cy=40, half_w=9, half_h=6, sun_exposure=0.68, seed=6
    )

    # --- Tier C: Upper-Right & Mid-Right Layered Keyaki Shelves ---
    # (Drawn BEFORE left shelves so left shelves cast a crisp 3D valley over center!)
    # 7. Upper-right sunlit crown shelf (x=44..69, y=7..20)
    draw_serrated_canopy_shelf(
        cv, cx=56, cy=13, half_w=11, half_h=5, sun_exposure=0.92, seed=11
    )
    # 8. Mid-right broad layered shelf (x=44..71, y=18..32)
    draw_serrated_canopy_shelf(
        cv, cx=57, cy=24, half_w=12, half_h=6, sun_exposure=0.88, seed=7
    )

    # --- Tier D: Central Bridge & Monumental Sunlit Left Crown Shelves ---
    # 9. Central-front crown shelf bridging above trunk fork (x=31..54, y=20..33)
    draw_serrated_canopy_shelf(
        cv, cx=43, cy=26, half_w=10, half_h=5, sun_exposure=0.94, seed=9
    )
    # 10. Grand sunlit upper-left hero crown shelf (x=13..39, y=4..18)
    draw_serrated_canopy_shelf(
        cv, cx=25, cy=11, half_w=12, half_h=6, sun_exposure=1.08, seed=10
    )
    # 11. Prominent sunlit mid-left hero shelf (x=8..37, y=17..32)
    draw_serrated_canopy_shelf(
        cv, cx=22, cy=24, half_w=13, half_h=6, sun_exposure=1.04, seed=8
    )

    # Close any accidental 1-3px pinholes inside canopy shelves
    fill_canopy_pinholes(cv, y_max=49)

    # Enforce strict open top-left sel-out: ZERO dark F0/F1/F2 outline pixels on
    # exposed top/left sky edges of the crown!
    dark_foliage = {C["F0"], C["F1"], C["F2"]}
    for y in range(2, 36):
        for x in range(2, 62):
            cur = cv.get_px(x, y)
            if cur not in dark_foliage:
                continue
            sky_up = cv.get_px(x, y - 1)[3] == 0
            sky_left = cv.get_px(x - 1, y)[3] == 0
            sky_ul = cv.get_px(x - 1, y - 1)[3] == 0
            if (sky_up or sky_left or sky_ul) and (x + y < 70):
                cv.set_px(x, y, C["F4"] if (x + y < 46) else C["F3"])


# ---------------------------------------------------------------------------
# 4. Ecosystem Storytelling Details & Crisp 2px Grounded Base Shadow
# ---------------------------------------------------------------------------
def add_ecosystem_accents_and_ground_shadow(cv: PixelCanvas) -> None:
    # Warm bracket shelf fungi on shaded right trunk side (x=46..52, y=43..49)
    fungi_map = {"3": C["M3"], "2": C["M2"], "1": C["M1"], "0": C["M0"]}
    cv.stamp_rows(
        46,
        43,
        [
            "..333.",
            ".22211",
            "..000.",
            "3333..",
            "22111.",
            ".000..",
        ],
        fungi_map,
    )

    # Tiny woodland bluebell pair on central mossy altar terrace (x=37..44, y=70..73)
    bloom_map = {"W": C["M3"], "2": C["W2"], "1": C["W1"]}
    cv.stamp_rows(
        37,
        70,
        [
            ".22..22.",
            ".11..11.",
            ".WW..WW.",
        ],
        bloom_map,
    )

    # Continuous 2px opaque grounded base contact shadow (#071d1b)
    bottom_y_by_x: dict[int, int] = {}
    for x in range(7, 73):
        lowest = -1
        for y in range(83, 92):
            if cv.get_px(x, y)[3] > 0:
                lowest = y
        if lowest != -1:
            bottom_y_by_x[x] = lowest

    for x, by in bottom_y_by_x.items():
        y1 = min(92, by + 1)
        y2 = min(93, by + 2)
        cv.set_px(x, y1, C["F0"])
        cv.set_px(x, y2, C["F0"])

    for y in range(89, 94):
        for x in range(9, 71):
            if cv.get_px(x, y)[3] == 0:
                left_sh = cv.get_px(x - 1, y) == C["F0"]
                right_sh = cv.get_px(x + 1, y) == C["F0"]
                above_op = cv.get_px(x, y - 1)[3] > 0
                if (left_sh and right_sh) or (above_op and (left_sh or right_sh)):
                    cv.set_px(x, y, C["F0"])


# ---------------------------------------------------------------------------
# 5. Strict 4-Connected >=2px Cluster Enforcer (ZERO 1px speckle noise!)
# ---------------------------------------------------------------------------
def eliminate_1px_speckles(cv: PixelCanvas, passes: int = 4) -> None:
    for _ in range(passes):
        updates: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(cv.h):
            for x in range(cv.w):
                cur = cv.get_px(x, y)
                if cur[3] == 0:
                    continue
                n4 = [
                    cv.get_px(x - 1, y),
                    cv.get_px(x + 1, y),
                    cv.get_px(x, y - 1),
                    cv.get_px(x, y + 1),
                ]
                opaque_n4 = [c for c in n4 if c[3] > 0]
                if not opaque_n4:
                    updates.append((x, y, TRANSPARENT))
                    continue
                if cur in opaque_n4:
                    continue
                counts: dict[tuple[int, int, int, int], int] = {}
                for c in opaque_n4:
                    counts[c] = counts.get(c, 0) + 1
                best_col = max(counts.items(), key=lambda kv: kv[1])[0]
                updates.append((x, y, best_col))
        if not updates:
            break
        for x, y, col in updates:
            cv.set_px(x, y, col)


def generate() -> Path:
    cv = PixelCanvas(W, H)
    boulder_px = build_boulder_throne(cv)
    build_trunk_and_roots(cv, boulder_px)
    build_elder_canopy(cv)
    add_ecosystem_accents_and_ground_shadow(cv)
    eliminate_1px_speckles(cv, passes=4)

    out_path = (
        Path(__file__).resolve().parent / "pieces" / "bd-eco-elder-boulder-throne.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv.to_image().save(out_path, format="PNG")
    print(f"Wrote {out_path} ({W}x{H})")
    return out_path


if __name__ == "__main__":
    generate()
