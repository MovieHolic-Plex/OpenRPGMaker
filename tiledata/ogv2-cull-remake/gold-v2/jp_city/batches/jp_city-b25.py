#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b25 (10 Japanese Regional `jp-rg-*` items)
Palette: harness/object-gen-v2/palettes/fable-city.json (locked, pv=0, av=0, pure_black=0)

Every one of the 10 sprites is individually hand-crafted at the pixel level (explicit
pixel grids, custom hand-authored leaf/needle/banner stamps, per-stalk bamboo node shading,
scanline hull curvature, and Form-Class Physical-Depth 3/4 orthographic perspective —
zero generic box34() or framed_rect() flat templates).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "jp_city-b25.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b25_out"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hexes:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class PixelCanvas:
    """Bounds-safe 1x pixel canvas locked strictly to fable-city RGBA tuples."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[RGBA]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.ramps[ramp][idx]

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            xa = max(0, min(x0, x1))
            xb = min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def vspan(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            ya = max(0, min(y0, y1))
            yb = min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.px[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        legend: dict[str, tuple[str, int]],
        flip_x: bool = False,
    ) -> None:
        for dy, row in enumerate(rows):
            line = row[::-1] if flip_x else row
            for dx, ch in enumerate(line):
                if ch != ".":
                    rname, idx = legend[ch]
                    self.put(ox + dx, oy + dy, self.ramps[rname][idx])


def render_grid(
    rows: list[str],
    legend: dict[str, tuple[str, int]],
    ramps: dict[str, list[RGBA]],
    expected_size: tuple[int, int],
    sprite_id: str,
) -> Image.Image:
    w, h = expected_size
    if len(rows) != h:
        raise ValueError(f"{sprite_id}: expected {h} rows, got {len(rows)}")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(
                f"{sprite_id} row {y}: expected width {w}, got {len(row)} ({row!r})"
            )
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                if ch not in legend:
                    raise KeyError(f"{sprite_id} ({x},{y}): unknown symbol {ch!r}")
                rname, idx = legend[ch]
                px[x, y] = ramps[rname][idx]
    return img


# =============================================================================
# SHARED BAMBOO ARTISAN STAMPS (for #1 jp-rg-bamboo-grove-b & #2 jp-rg-bamboo-grove)
# Hand-authored lance-shaped drooping `笹` (sasa bamboo leaf) sprays, bamboo shoots,
# and fallen dry leaf tufts — never puffy round deciduous spheres!
# =============================================================================
SASA_DEEP_LEGEND: dict[str, tuple[str, int]] = {
    "k": ("foliage", 0),
    "d": ("midori", 1),
    "m": ("midori", 2),
    "l": ("foliage", 2),
    "h": ("midori", 3),
}

SASA_MID_LEGEND: dict[str, tuple[str, int]] = {
    "k": ("foliage", 0),
    "d": ("foliage", 1),
    "m": ("foliage", 3),
    "l": ("foliage", 4),
    "h": ("green", 4),
}

SASA_LIT_LEGEND: dict[str, tuple[str, int]] = {
    "k": ("foliage", 1),
    "d": ("foliage", 2),
    "m": ("foliage", 4),
    "l": ("foliage", 5),
    "h": ("foliage", 6),
    "y": ("moss", 5),
}

# Drooping 4-blade lush sasa fan (2-3px wide pointed bamboo blades, not 1px hairlines)
SASA_FAN_WIDE = [
    "....khhmmhk....",
    "..khhllmmllhk..",
    ".hhllmmkmmllhh.",
    "hllmmk.hllkmmlh",
    "llmk..hllmk.klm",
    "mk....mlk....km",
    "k.....mk......k",
]

# Drooping 5-blade dense cascade sasa cluster (`처진 笹 잎 덩이`)
SASA_CASCADE = [
    ".....khhhmmhk.....",
    "...khhlllmmlllhk..",
    "..hhlllmmddmmlllhh",
    ".hllmmk.hhllk.kmll",
    "hllmk..hhllmk..klm",
    "llk....hllmk....km",
    "mk.....mlk.......k",
    "k......mk.........",
]

# Compact upper-tip sasa spray
SASA_TIP_SPRAY = [
    "...khhlhk...",
    ".khhllmmllk.",
    "hllmmkmmllhh",
    "llmk.mlk.klm",
    "mk...mk...km",
]

# Bamboo shoot (`죽순`) stamp (5x7)
SHOOT_LEGEND: dict[str, tuple[str, int]] = {
    "k": ("darkwood", 0),
    "d": ("cha", 2),
    "c": ("cha", 4),
    "s": ("straw", 4),
    "h": ("straw", 5),
    "g": ("moss", 4),
}
SHOOT_STAMP = [
    "..k..",
    ".kgk.",
    ".ksk.",
    "khcdk",
    "kscdk",
    "khddk",
    ".kkk.",
]


def _paint_bamboo_bed(
    cv: PixelCanvas,
    y_top: int,
    litter_density: int,
    seed_offset: int,
) -> None:
    """Paint grounded 3/4 forest floor: opaque cast shadow, dry sasa leaf bed & moss."""
    w = cv.w
    cx = w // 2 + 2  # bottom-right cast shadow shift
    # 1. Two-tone grounded shadow ellipse footprint (y = y_top+3 .. 94)
    for y in range(y_top + 2, 95):
        ry = (94 - (y_top + 2)) / 2.0
        cy = (y_top + 2 + 94) / 2.0
        ny = (y - cy) / max(1.0, ry)
        if abs(ny) <= 1.0:
            half = int((w * 0.45) * math.sqrt(max(0.0, 1.0 - ny * ny)))
            x0 = max(2, cx - half - 1)
            x1 = min(w - 2, cx + half)
            cv.hspan(x0, x1, y, cv.c("ink", 1))
            if half > 3:
                cv.hspan(x0 + 2, x1 - 1, y, cv.c("ink", 0))

    # 2. Earth & moss rootbed mound (y = y_top .. 92)
    for y in range(y_top, 93):
        ry = (92 - y_top) / 2.0
        cy = (y_top + 92) / 2.0
        ny = (y - cy) / max(1.0, ry)
        if abs(ny) <= 1.0:
            half = int((w * 0.42) * math.sqrt(max(0.0, 1.0 - ny * ny)))
            for x in range(max(2, (w // 2) - half), min(w - 2, (w // 2) + half + 1)):
                hval = ((x * 17 + y * 31 + seed_offset) ^ (x * 7)) % 13
                if y >= 91:
                    col = cv.c("soil", 0) if hval < 8 else cv.c("darkwood", 1)
                elif hval in (0, 1):
                    col = cv.c("moss", 2)
                elif hval == 2:
                    col = cv.c("moss", 3)
                elif hval in (3, 4, 5):
                    col = cv.c("soil", 2)
                elif hval in (6, 7):
                    col = cv.c("straw", 1)
                else:
                    col = cv.c("soil", 1)
                cv.put(x, y, col)

    # 3. Crisp diagonal fallen dry bamboo leaves (`마른 댓잎`) across the rootbed
    for i in range(litter_density):
        lx = 4 + ((i * 11 + seed_offset * 3) % (w - 12))
        ly = y_top + 1 + ((i * 7 + seed_offset) % 10)
        slant = 1 if (i % 2 == 0) else -1
        hi = cv.c("straw", 5 if (i % 4 == 0) else 4)
        mid = cv.c("straw", 3) if (i % 2 == 0) else cv.c("cedar", 4)
        sh = cv.c("straw", 1)
        cv.put(lx, ly, hi)
        cv.put(lx + slant, ly, hi)
        cv.put(lx + slant, ly + 1, mid)
        cv.put(lx + 2 * slant, ly + 1, mid)
        cv.put(lx + 3 * slant, ly + 1, sh)


def _paint_bamboo_culm(
    cv: PixelCanvas,
    x_base: int,
    y_base: int,
    y_tip: int,
    width: int,
    lean_px: float,
    tier: str,
    node_period: int,
    node_phase: int,
) -> list[tuple[int, int]]:
    """
    Hand-paint a single cylindrical bamboo stalk with distinct horizontal node rings (`마디`)
    and gentle natural upper bend. Returns (x_center, y_node) coordinates for twig/leaf attachment.
    """
    if tier == "back":
        c_out_l = cv.c("midori", 0)
        c_hi = cv.c("midori", 4)
        c_mid = cv.c("midori", 3)
        c_sh = cv.c("midori", 1)
        c_out_r = cv.c("foliage", 0)
        c_node_hi = cv.c("midori", 5)
        c_node_sh = cv.c("foliage", 0)
    elif tier == "gold":
        c_out_l = cv.c("foliage", 1)
        c_hi = cv.c("straw", 5)
        c_mid = cv.c("moss", 4)
        c_sh = cv.c("moss", 2)
        c_out_r = cv.c("foliage", 0)
        c_node_hi = cv.c("cream", 5)
        c_node_sh = cv.c("moss", 1)
    else:  # "front" luminous jade bamboo
        c_out_l = cv.c("foliage", 1)
        c_hi = cv.c("foliage", 6)
        c_mid = cv.c("foliage", 4)
        c_sh = cv.c("green", 2)
        c_out_r = cv.c("foliage", 0)
        c_node_hi = cv.c("moss", 5)
        c_node_sh = cv.c("foliage", 0)

    nodes: list[tuple[int, int]] = []
    span = max(1, y_base - y_tip)
    for y in range(y_base, y_tip - 1, -1):
        t = (y_base - y) / span  # 0 at root -> 1 at tip
        cx = int(round(x_base + lean_px * (t * t)))
        # Taper gently near soaring tip
        cur_w = width
        if t > 0.88:
            cur_w = max(1, width - 2)
        elif t > 0.74:
            cur_w = max(2, width - 1)

        is_node_hi = ((y + node_phase) % node_period == 0) and (y_tip + 3 < y < y_base - 2)
        is_node_sh = ((y + node_phase - 1) % node_period == 0) and (y_tip + 3 < y < y_base - 2)

        if cur_w == 1:
            cv.put(cx, y, c_hi if t < 0.95 else c_mid)
        elif cur_w == 2:
            cv.put(cx, y, c_node_hi if is_node_hi else c_hi)
            cv.put(cx + 1, y, c_node_sh if is_node_sh else c_out_r)
        elif cur_w == 3:
            if is_node_hi:
                cv.put(cx - 1, y, c_node_hi)
                cv.put(cx, y, c_node_hi)
                cv.put(cx + 1, y, c_mid)
                nodes.append((cx, y))
            elif is_node_sh:
                cv.put(cx - 1, y, c_out_l)
                cv.put(cx, y, c_node_sh)
                cv.put(cx + 1, y, c_out_r)
            else:
                cv.put(cx - 1, y, c_hi)
                cv.put(cx, y, c_mid)
                cv.put(cx + 1, y, c_out_r if tier == "back" else c_sh)
                if tier != "back":
                    cv.put(cx + 2, y, c_out_r)
        else:  # width == 4 (hero foreground culm)
            if is_node_hi:
                cv.put(cx - 2, y, c_mid)
                cv.put(cx - 1, y, c_node_hi)
                cv.put(cx, y, c_node_hi)
                cv.put(cx + 1, y, c_mid)
                cv.put(cx + 2, y, c_out_r)
                nodes.append((cx, y))
            elif is_node_sh:
                cv.put(cx - 1, y, c_out_l)
                cv.put(cx, y, c_node_sh)
                cv.put(cx + 1, y, c_node_sh)
                cv.put(cx + 2, y, c_out_r)
            else:
                cv.put(cx - 1, y, c_out_l)
                cv.put(cx, y, c_hi)
                cv.put(cx + 1, y, c_mid)
                cv.put(cx + 2, y, c_sh)
                cv.put(cx + 3, y, c_out_r)

    # Root flare & culm base dark anchor
    cv.put(x_base - 1, y_base, cv.c("moss", 2))
    cv.put(x_base, y_base + 1, cv.c("foliage", 0))
    cv.put(x_base + 1, y_base + 1, cv.c("ink", 0))
    return nodes


# =============================================================================
# 1. jp-rg-bamboo-grove-b (48x96, 3x6)
# 대숲(竹林) 좁은 덩이(줄기 아홉·높이 솟은 끝, 3×6)
# =============================================================================
def build_bamboo_grove_b(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(48, 96, ramps)

    # Deep upper canopy silhouette pockets behind the 9 culms
    back_sprays = [
        (3, 18, False), (15, 11, True), (27, 15, False),
        (6, 30, True), (20, 25, False), (31, 29, True),
        (10, 43, False), (25, 41, True),
    ]
    for sx, sy, fx in back_sprays:
        cv.stamp(sx, sy, SASA_CASCADE, SASA_DEEP_LEGEND, flip_x=fx)

    _paint_bamboo_bed(cv, y_top=80, litter_density=22, seed_offset=5)

    # 4 back-row culms (deep blue-green Sagano depth)
    back_culms = [
        # (x_base, y_base, y_tip, width, lean_px, tier, period, phase)
        (9,  84, 9,  3, -3.0, "back", 9, 2),
        (18, 83, 4,  3, -1.5, "back", 8, 5),
        (28, 83, 6,  3,  1.8, "back", 9, 1),
        (38, 85, 11, 3,  3.2, "back", 8, 4),
    ]
    for spec in back_culms:
        _paint_bamboo_culm(cv, *spec)

    # Mid-canopy sasa sprays behind front culms so stalks stay readable
    mid_sprays = [
        (1, 22, False), (13, 16, False), (24, 18, True), (33, 23, True),
        (4, 36, False), (18, 33, True), (30, 37, True),
        (2, 50, False), (32, 49, True),
    ]
    for sx, sy, fx in mid_sprays:
        cv.stamp(sx, sy, SASA_FAN_WIDE, SASA_MID_LEGEND, flip_x=fx)

    # 5 front-row culms -> Total = EXACTLY 9 distinct bamboo culms (`줄기 아홉`)!
    front_culms = [
        (6,  89, 13, 3, -3.5, "front", 9, 4),
        (14, 91, 5,  4, -2.0, "front", 10, 2),
        (23, 92, 2,  4,  0.5, "gold",  9, 6),
        (32, 91, 5,  4,  2.2, "front", 10, 3),
        (41, 89, 14, 3,  3.5, "front", 9, 0),
    ]
    for spec in front_culms:
        _paint_bamboo_culm(cv, *spec)

    # Soaring sunlit crown & side sasa leaf sprays (`높이 솟은 끝`)
    crown_tips = [
        (16, 1, False), (21, 2, True), (9, 5, False), (27, 4, True),
        (3, 11, False), (34, 11, True),
    ]
    for sx, sy, fx in crown_tips:
        cv.stamp(sx, sy, SASA_TIP_SPRAY, SASA_LIT_LEGEND, flip_x=fx)

    lit_fans = [
        (6, 14, False), (18, 10, True), (28, 14, True),
        (1, 27, False), (14, 24, False), (29, 26, True),
        (3, 42, False), (32, 43, True),
    ]
    for sx, sy, fx in lit_fans:
        cv.stamp(sx, sy, SASA_FAN_WIDE, SASA_LIT_LEGEND, flip_x=fx)

    # Two cute bamboo shoots (`죽순`) at the mossy base
    cv.stamp(9, 85, SHOOT_STAMP, SHOOT_LEGEND)
    cv.stamp(35, 86, SHOOT_STAMP, SHOOT_LEGEND, flip_x=True)

    return cv.img


# =============================================================================
# 2. jp-rg-bamboo-grove (64x96, 4x6)
# 대숲(竹林) 한 덩이(줄기 열하나·마디·처진 笹 잎 덩이·마른 댓잎 발치, 4×6)
# =============================================================================
def build_bamboo_grove(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(64, 96, ramps)

    # Deep forest shadow canopy sprays
    back_sprays = [
        (3, 17, False), (15, 10, False), (28, 9, True), (42, 14, True),
        (5, 29, True), (19, 24, False), (33, 23, True), (46, 28, True),
        (7, 42, False), (24, 39, True), (39, 41, False), (48, 44, True),
        (11, 55, False), (43, 56, True),
    ]
    for sx, sy, fx in back_sprays:
        cv.stamp(sx, sy, SASA_CASCADE, SASA_DEEP_LEGEND, flip_x=fx)

    _paint_bamboo_bed(cv, y_top=79, litter_density=34, seed_offset=13)

    # 5 back-row culms
    back_culms = [
        (9,  84, 10, 3, -3.5, "back", 9, 1),
        (19, 83, 5,  3, -2.0, "back", 8, 4),
        (30, 82, 3,  3, -0.5, "back", 9, 7),
        (41, 83, 5,  3,  1.8, "back", 8, 2),
        (52, 84, 9,  3,  3.5, "back", 9, 5),
    ]
    for spec in back_culms:
        _paint_bamboo_culm(cv, *spec)

    # Mid-layer drooping sasa cascades (`처진 笹 잎 덩이`)
    mid_sprays = [
        (1, 20, False), (14, 15, False), (27, 14, True), (40, 16, True), (49, 22, True),
        (2, 34, False), (17, 31, True), (32, 30, False), (47, 35, True),
        (1, 48, False), (21, 46, False), (38, 47, True), (49, 50, True),
        (3, 60, False), (48, 61, True),
    ]
    for sx, sy, fx in mid_sprays:
        cv.stamp(sx, sy, SASA_CASCADE, SASA_MID_LEGEND, flip_x=fx)

    # 6 front-row culms -> Total = EXACTLY 11 distinct bamboo culms (`줄기 열하나`)!
    front_culms = [
        (6,  89, 13, 3, -4.0, "front", 9,  3),
        (14, 91, 6,  4, -2.5, "front", 10, 6),
        (24, 92, 3,  4, -1.0, "gold",  9,  1),
        (35, 92, 2,  4,  0.8, "front", 10, 5),
        (46, 91, 6,  4,  2.4, "gold",  9,  2),
        (56, 89, 12, 3,  3.8, "front", 9,  7),
    ]
    for spec in front_culms:
        _paint_bamboo_culm(cv, *spec)

    # Sunlit top-left crown sprays & drooping sasa leaf clusters
    crown_tips = [
        (18, 1, False), (28, 1, True), (36, 2, True),
        (10, 4, False), (44, 5, True), (3, 10, False), (52, 10, True),
    ]
    for sx, sy, fx in crown_tips:
        cv.stamp(sx, sy, SASA_TIP_SPRAY, SASA_LIT_LEGEND, flip_x=fx)

    lit_cascades = [
        (5, 13, False), (18, 9, False), (31, 10, True), (44, 14, True),
        (1, 26, False), (13, 23, False), (27, 21, True), (43, 25, True),
        (2, 40, False), (16, 37, False), (37, 38, True), (48, 41, True),
        (4, 54, False), (47, 55, True),
    ]
    for sx, sy, fx in lit_cascades:
        cv.stamp(sx, sy, SASA_FAN_WIDE, SASA_LIT_LEGEND, flip_x=fx)

    # Three emerging bamboo shoots (`죽순`) nestled in the dry leaf litter
    cv.stamp(9, 85, SHOOT_STAMP, SHOOT_LEGEND)
    cv.stamp(29, 87, SHOOT_STAMP, SHOOT_LEGEND)
    cv.stamp(50, 86, SHOOT_STAMP, SHOOT_LEGEND, flip_x=True)

    return cv.img


# =============================================================================
# 3. jp-rg-doshirube (16x32, 1x2)
# 등산로 이정표(道標) - 나무 기둥·화살표 판 둘(1×2)
# Explicit hand-authored 16x32 pixel grid
# =============================================================================
DOSHIRUBE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # crisp dark wood outline
    "D": ("darkwood", 1),   # deep eave/cast shadow on post
    "O": ("wood", 1),       # top-left dark wood contour
    "w": ("wood", 2),       # dark weathered wood shade
    "u": ("wood", 3),       # right post face shade
    "m": ("cedar", 3),      # mid cedar grain
    "c": ("cedar", 4),      # warm cedar plank face
    "C": ("cedar", 5),      # lit left cedar post / plank
    "H": ("cedar", 6),      # bright 3/4 top bevel highlight
    "W": ("cream", 6),      # sunlit whitewashed signpost top edge
    "E": ("cream", 5),      # whitewashed arrow board face
    "e": ("cream", 3),      # weathered lower board edge
    "R": ("red", 4),        # bright trail-blazer arrow tip
    "r": ("red", 3),        # shaded red arrow tip
    "B": ("steel", 4),      # iron mounting bolt highlight
    "b": ("steel", 2),      # iron bolt shadow
    "M": ("moss", 4),       # lit moss on base
    "g": ("moss", 2),       # shaded moss on base
    "S": ("stone", 5),      # trail pebble highlight
    "s": ("stone", 3),      # trail pebble mid
    "t": ("stone", 1),      # trail pebble dark
    "n": ("soil", 2),       # trail soil
    "X": ("ink", 0),        # inner grounded shadow
    "x": ("ink", 1),        # outer grounded shadow
}

DOSHIRUBE_ROWS = [
    "................",  # 00
    "......OOOK......",  # 01 post apex
    ".....OHHHcK.....",  # 02 3/4 pyramid wooden cap top-left lit
    ".....OHCCmK.....",  # 03 3/4 cap plane
    ".....OHHHCK.....",  # 04 3/4 cap front lip (4px cap depth)
    ".....ODDDDK.....",  # 05 under-cap shadow
    ".....OCcmuK.....",  # 06 upper post neck
    "...OOOOOOOOOK...",  # 07 upper left-pointing arrow board top outline
    "..OWWWWWWWWWcK..",  # 08 1px 3/4 top plank thickness highlight
    ".ORREwEwEwEEcK..",  # 09 left arrow point + fine sumi calligraphy
    "ORRrEEwEBEwEcK..",  # 10 sharp red arrow tip + central iron bolt
    ".ORrEEEEwEEEeK..",  # 11 lower board face + weathered rim
    "..OKKKKKKKKKK...",  # 12 bottom board outline
    ".....ODDDDK.....",  # 13 drop shadow cast onto post
    ".....OCmCuK.....",  # 14 mid post grain
    "...OOOOOOOOOK...",  # 15 lower right-pointing arrow board top outline
    "...OHHHHHHHHHOK.",  # 16 1px 3/4 top cedar plank thickness
    "...OCCwCwCwmCRRO",  # 17 warm cedar face + ink strokes + red tip
    "...OCCwCBcCwCRrK",  # 18 central bolt + sharp right arrowhead
    "...OcmmmcmmcmrK.",  # 19 lower plank shade
    "...OKKKKKKKKKK..",  # 20 bottom board outline
    ".....ODDDDK.....",  # 21 drop shadow cast onto post
    ".....OCcmuK.....",  # 22 lower post shaft
    ".....OCmCuK.....",  # 23 lower post shaft
    ".....OCcwuK.....",  # 24 weathered lower post
    ".....OMgmuK.....",  # 25 creeping trail moss on post
    "....OSsMgwKst...",  # 26 mossy foot + trail pebbles
    "...OStgMggKSsK..",  # 27 grounded stones & moss
    "...KttnnnnKttXx.",  # 28 mountain earth & cast shadow right
    "....xXXXXXXXXxx.",  # 29 opaque 2-tone grounded shadow
    ".....xxxxxxxx...",  # 30 shadow rim
    "................",  # 31
]


# =============================================================================
# 4. jp-rg-fishing-boat (96x48, 6x3)
# 어선(漁船) - 흰 선체·쪽빛 띠·조타실·大漁旗(6×3)
# Bespoke pixel-by-pixel coastal Japanese fishing boat with 3/4 recessed deck,
# wheelhouse roof + beacon + radar + reflective bridge glass + lifebuoy,
# indigo hull stripe, rubber fenders, and hand-authored 24x16 大漁旗 banner!
# =============================================================================
TAIRYO_BATA_LEGEND: dict[str, tuple[str, int]] = {
    "N": ("navy", 1),       # dark indigo flag outline
    "n": ("navy", 2),       # deep indigo border
    "b": ("navy", 3),       # rich indigo field
    "B": ("blue", 4),       # lit cobalt wave / border
    "T": ("teal", 4),       # turquoise wave crest
    "W": ("white", 6),      # crisp white sun-ray / wave foam
    "E": ("cream", 6),      # warm ivory cloth highlight
    "Y": ("yellow", 5),     # bright gold emblem / border trim
    "y": ("yellow", 3),     # shaded gold cloth fold
    "O": ("orange", 4),     # vermilion-orange sun ray
    "R": ("red", 4),        # festive crimson sun & ray
    "r": ("red", 3),        # shaded crimson cloth fold
    "a": ("red", 2),        # deep crimson shadow fold
}

# 24x15 billowing Big-Catch Banner (`大漁旗`) with wave-rippled top/bottom cloth contour
TAIRYO_BATA_ROWS = [
    "..NNNNNN......NNNNNNN...",  # 00 rippled top edge
    ".NBBBBBBNNNNNNbbbbbbbN..",  # 01 indigo top border
    "NBYYYYWWRROOWWRRYYYYbbN.",  # 02 gold trim + rising sun rays
    "NBYWWRRROOWWWORRRWWYybN.",  # 03 sun rays fanning from center
    "NBWRROOEEWWWWEEOORRWybN.",  # 04 bright sun halo
    "NBROOEERRRRRRRREEOORybN.",  # 05 crimson rising sun disc
    "NBWWERRRRRRRRRRRREWWybN.",  # 06 crimson sun core
    "NBRROEERRRRRRRREEOORabN.",  # 07 crimson sun disc
    "NBWRROOEEWWWWEEOORRWybN.",  # 08 lower sun rays + gold fish accent
    "NBYYWWROYYWWYYORWWYYbbN.",  # 09 golden lucky emblem strokes
    "NBTWWBBTWWWWWWTTBBWWbbN.",  # 10 stylized crashing sea waves
    "NBTTTWBTTTWWTTTTBWTTbbN.",  # 11 turquoise wave curls
    "NbbbbBTTbbWWbbTTBbbbbNN.",  # 12 deep indigo wave troughs
    ".NNNNNNbbbbbbbbNNNNNNN..",  # 13 rippled lower border
    ".......NNNNNNNN.........",  # 14 lower wave dip
]


def build_fishing_boat(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(96, 48, ramps)

    # 1. Harbour waterline cast shadow & crisp bow/stern wake foam (y=42..46)
    for y, (x0, x1) in [
        (42, (11, 91)),
        (43, (9, 93)),
        (44, (10, 94)),
        (45, (14, 92)),
        (46, (22, 87)),
    ]:
        cv.hspan(x0, x1, y, cv.c("navy", 0))
        if y in (43, 44):
            cv.hspan(x0 + 3, x1 - 3, y, cv.c("ink", 0))
    # Crisp non-alpha foam wake pixels at bow & stern
    for fx, fy, col in [
        (7, 42, ("glass", 6)), (8, 42, ("white", 6)), (9, 43, ("glass", 5)),
        (11, 43, ("glass", 6)), (15, 44, ("glass", 4)), (24, 44, ("glass", 4)),
        (88, 43, ("glass", 5)), (90, 43, ("white", 6)), (91, 42, ("glass", 5)),
    ]:
        cv.put(fx, fy, cv.c(*col))

    # Helper: hull sheer curve (top of near gunwale) and bow/stern x-limits
    def sheer_y(x: int) -> int:
        if x < 26:
            # High sweeping Japanese fishing prow (`x=2 -> y=19` down to `x=26 -> y=29`)
            t = (26 - x) / 24.0
            return int(round(29.0 - 10.5 * (t ** 1.35)))
        if x <= 74:
            return 29
        # Gentle stern rise `x=74..91` -> `y=29..27`
        t = (x - 74) / 17.0
        return int(round(29.0 - 2.0 * t))

    def keel_y(x: int) -> int:
        if x < 16:
            # Cutwater bow rake `x=2..16` -> `y=22..42`
            t = (x - 2) / 14.0
            return int(round(21.0 + 21.0 * (t ** 0.78)))
        if x <= 87:
            return 42
        # Transom tuck `x=88..91`
        return 42 - (x - 87)

    # 2. 3/4 Far-Side Gunwale & Open Recessed Working Deck (`x=7..89`, visible from 3/4 top!)
    for x in range(6, 91):
        sy = sheer_y(x)
        # Far-side gunwale is 7..8px higher (further back in 3/4 view) than near gunwale,
        # tapering cleanly at bow (x<24) and stern transom (x>84)
        if x < 24:
            deck_depth = max(2, int((x - 4) * 0.36))
        elif x <= 84:
            deck_depth = 8
        else:
            deck_depth = max(5, 8 - (x - 84) // 2)
        fy = sy - deck_depth
        cv.put(x, fy - 1, cv.c("coolwhite", 0))      # far rail outer contour
        cv.put(x, fy, cv.c("white", 6))              # far rail 3/4 lit top rim
        cv.put(x, fy + 1, cv.c("coolwhite", 2))      # inner bulwark drop wall
        # Recessed wooden/non-slip working deck floor
        for dy in range(fy + 2, sy):
            plank = ((dy - fy) % 2 == 0)
            if (x % 8 == 0):
                dcol = cv.c("wood", 2)
            else:
                dcol = cv.c("cedar", 4 if plank else 3)
            cv.put(x, dy, dcol)
    # Close far-to-near stern transom rail cleanly at x=90
    cv.vspan(90, sheer_y(90) - 5, sheer_y(90), cv.c("coolwhite", 3))

    # 3. Authentic Foredeck & Aft-Deck 3/4 Props (hatches, coiled rope, fish crates, floats)
    # Coiled hawser rope on foredeck (x=14..19, y=20..23)
    for rx in range(15, 19):
        for ry in range(20, 23):
            cv.put(rx, ry, cv.c("straw", 5 if (rx + ry) % 2 == 0 else 3))
    cv.put(16, 21, cv.c("straw", 1))

    # Two 3/4 raised blue live-fish hold hatches on foredeck (x=22..29 and x=32..39, y=23..28)
    for hx0 in (22, 32):
        cv.hspan(hx0, hx0 + 6, 23, cv.c("navy", 2))
        cv.hspan(hx0, hx0 + 6, 24, cv.c("blue", 5))   # 3/4 hatch lid top highlight
        cv.hspan(hx0, hx0 + 6, 25, cv.c("blue", 4))   # 3/4 hatch lid plane
        cv.hspan(hx0, hx0 + 6, 26, cv.c("blue", 3))   # hatch front lip
        cv.hspan(hx0, hx0 + 6, 27, cv.c("navy", 1))   # hatch shadow

    # Aft deck stacked yellow & cyan fish crates + round orange buoys (x=67..86, y=22..28)
    # Yellow fish crate stack (3/4 top + front)
    cv.hspan(68, 74, 21, cv.c("yellow", 1))
    cv.hspan(68, 74, 22, cv.c("yellow", 5))
    cv.hspan(68, 74, 23, cv.c("yellow", 4))
    cv.hspan(69, 73, 23, cv.c("yellow", 2))  # crate hollow
    cv.hspan(68, 74, 24, cv.c("yellow", 5))  # front rim
    cv.hspan(68, 74, 25, cv.c("yellow", 3))
    cv.hspan(68, 74, 26, cv.c("yellow", 2))
    # Teal/blue fish crate next to it
    cv.hspan(76, 81, 23, cv.c("teal", 5))
    cv.hspan(76, 81, 24, cv.c("teal", 3))
    cv.hspan(76, 81, 25, cv.c("teal", 4))
    cv.hspan(76, 81, 26, cv.c("teal", 2))
    # Two plump orange vinyl floats (`浮き玉`) at stern (x=83..87, y=23..27)
    for bx, by in [(83, 24), (86, 25)]:
        cv.put(bx, by, cv.c("orange", 5))
        cv.put(bx + 1, by, cv.c("orange", 4))
        cv.put(bx, by + 1, cv.c("orange", 3))
        cv.put(bx + 1, by + 1, cv.c("red", 2))

    # 4. Wheelhouse / Bridge Cabin (`조타실`, x=41..65, y=7..29) in strict 3/4 perspective!
    # Roof top: 6px deep flat 3/4 fiberglass roof (y=10..15, x=43..65)
    cv.hspan(43, 65, 9, cv.c("coolwhite", 0))         # roof back outline
    cv.hspan(43, 65, 10, cv.c("white", 6))            # roof back-left highlight
    for ry in range(11, 15):
        cv.hspan(43, 65, ry, cv.c("coolwhite", 5 if ry < 13 else 4))
        cv.put(43, ry, cv.c("white", 6))
        cv.put(65, ry, cv.c("coolwhite", 1))
    # Inner roof equipment seam
    cv.hspan(46, 62, 12, cv.c("coolwhite", 3))
    cv.hspan(42, 65, 15, cv.c("white", 6))            # crisp 1px overhanging front roof lip!
    cv.hspan(42, 65, 16, cv.c("navy", 1))             # 1px under-eave shadow

    # Rotary orange beacon (x=45..46, y=7..9) & white marine radar scanner (x=51..59, y=6..9)
    cv.put(45, 7, cv.c("orange", 5))
    cv.put(46, 7, cv.c("orange", 4))
    cv.put(45, 8, cv.c("orange", 4))
    cv.put(46, 8, cv.c("red", 3))
    cv.hspan(45, 46, 9, cv.c("steel", 2))

    cv.hspan(51, 59, 6, cv.c("coolwhite", 1))
    cv.hspan(51, 59, 7, cv.c("white", 6))
    cv.hspan(52, 58, 8, cv.c("coolwhite", 3))
    cv.hspan(54, 56, 9, cv.c("steel", 3))
    cv.hspan(54, 56, 10, cv.c("steel", 2))

    # Cabin walls & angled forward bridge windshield (y=17..28, x=41..64)
    for y in range(17, 29):
        x_front = 42 if y < 20 else 41  # subtle 1px forward windshield rake at top
        cv.put(x_front - 1, y, cv.c("coolwhite", 0))
        for x in range(x_front, 65):
            # Right aft wall shaded slightly cooler
            col = cv.c("white", 5) if x < 58 else cv.c("coolwhite", 3)
            if y == 28:
                col = cv.c("coolwhite", 2)
            cv.put(x, y, col)
        cv.put(65, y, cv.c("navy", 1))

    # Bridge windows (forward pane x=42..45, side panes x=47..52, x=54..58, aft pane x=60..63; y=18..22)
    window_spans = [(42, 45), (47, 52), (54, 58), (60, 63)]
    for wx0, wx1 in window_spans:
        for wy in range(18, 23):
            for wx in range(wx0, wx1 + 1):
                if wy == 18:
                    gcol = cv.c("glass", 1)
                elif (wx + wy) % 5 == 0:
                    gcol = cv.c("glass", 6)
                elif (wx + wy) % 5 == 1:
                    gcol = cv.c("glass", 4)
                else:
                    gcol = cv.c("glass", 2)
                cv.put(wx, wy, gcol)
        cv.hspan(wx0, wx1, 23, cv.c("coolwhite", 2))  # window sill

    # Sliding cabin door frame (x=54..59, y=23..28)
    cv.vspan(54, 23, 28, cv.c("coolwhite", 1))
    cv.vspan(59, 23, 28, cv.c("coolwhite", 1))
    cv.put(58, 25, cv.c("steel", 2))

    # Iconic Red/White Circular Lifebuoy (`救命浮環`, x=46..50, y=24..28)
    lifebuoy = [
        (47, 24, ("red", 4)), (48, 24, ("white", 6)), (49, 24, ("red", 4)),
        (46, 25, ("white", 6)), (50, 25, ("white", 6)),
        (46, 26, ("red", 4)), (50, 26, ("red", 3)),
        (46, 27, ("white", 5)), (50, 27, ("coolwhite", 3)),
        (47, 28, ("red", 3)), (48, 28, ("coolwhite", 3)), (49, 28, ("red", 2)),
    ]
    for lx, ly, lcol in lifebuoy:
        cv.put(lx, ly, cv.c(*lcol))

    # 5. Aft Mast, Stay Rigging, Squid Bulbs & Billowing `大漁旗` Banner!
    # Tripod mast behind cabin at x=66..67, y=1..27
    cv.vspan(66, 2, 27, cv.c("white", 6))
    cv.vspan(67, 2, 27, cv.c("coolwhite", 2))
    cv.put(66, 1, cv.c("orange", 5))  # masthead light
    # Stay cable slanting forward from mast top (65, 3) to cabin roof (48, 10) + glowing bulbs
    for i in range(18):
        cx = 65 - i
        cy = 3 + (i * 7) // 17
        cv.put(cx, cy, cv.c("steel", 3))
        if i in (4, 9, 14):
            cv.put(cx, cy + 1, cv.c("yellow", 5))

    # Stamp the 24x15 `大漁旗` big-catch flag flying proudly aft (x=68..91, y=2..16)
    cv.stamp(68, 2, TAIRYO_BATA_ROWS, TAIRYO_BATA_LEGEND)

    # 6. Exterior White Hull, Bold Indigo Stripe (`쪽빛 띠`) & Red Boot-Top (x=2..91)
    for x in range(2, 92):
        sy = sheer_y(x)
        ky = keel_y(x)
        if ky < sy:
            continue
        # Leftward bow receives brightest top-left sunlight; stern shades gently right
        in_sun = x < 62
        for y in range(sy, ky + 1):
            dy = y - sy
            if y == sy:
                # Crisp bright 3/4 near gunwale cap rail
                col = cv.c("white", 6) if x < 78 else cv.c("coolwhite", 5)
            elif y == sy + 1:
                # Under-gunwale rub-rail shadow
                col = cv.c("coolwhite", 2 if in_sun else 1)
            elif dy in (4, 5, 6) and y <= ky - 2:
                # Iconic Indigo/Cobalt Hull Stripe (`쪽빛 띠`) following the sheer!
                if dy == 4:
                    col = cv.c("blue", 4 if in_sun else 3)
                elif dy == 5:
                    col = cv.c("navy", 3 if in_sun else 2)
                else:
                    col = cv.c("navy", 2 if in_sun else 1)
            elif y >= ky - 1 and x >= 11:
                # Red-oxide anti-fouling lower waterline boot-top
                col = cv.c("red", 3 if y == ky - 1 else 2)
            elif y == ky:
                col = cv.c("navy", 1)
            else:
                # Clean white fiberglass freeboard with subtle chine shading
                if dy < 4:
                    col = cv.c("white", 6 if x < 34 else (5 if in_sun else 4))
                else:
                    col = cv.c("coolwhite", 4 if in_sun else 2)
            cv.put(x, y, col)

        # Crisp dark marine contour along bow cutwater & stern transom
        if x <= 15:
            cv.put(x, ky, cv.c("navy", 1))
        if x == 91:
            cv.vspan(91, sy, ky, cv.c("navy", 1))

    # Wooden stem post protector on high prow (x=2..5, y=17..22)
    cv.put(2, 18, cv.c("cedar", 6))
    cv.put(3, 18, cv.c("cedar", 5))
    cv.put(3, 19, cv.c("cedar", 4))
    cv.put(4, 20, cv.c("wood", 3))
    # Bow mooring bollard (x=8..9, y=18..20)
    cv.put(8, 19, cv.c("steel", 5))
    cv.put(9, 19, cv.c("steel", 2))

    # Four hanging dark rubber bumpers/fenders along the near side (x=28, 42, 58, 74)
    for fx in (28, 42, 58, 74):
        sy = sheer_y(fx)
        cv.put(fx, sy, cv.c("straw", 3))  # rope tie
        for fy in range(sy + 1, sy + 6):
            cv.put(fx, fy, cv.c("asphalt", 3 if fy < sy + 4 else 1))
            cv.put(fx + 1, fy, cv.c("asphalt", 0))

    return cv.img


# =============================================================================
# 5. jp-rg-hazakake (64x32, 4x2)
# 볏단 걸이(はざ掛け) - 나무 장대·가로대·말리는 볏단(4×2)
# Explicit hand-crafted pixel painter with 3/4 depth-offset A-frame cedar poles,
# protruding bamboo ridge bar, and 10 individually tied golden rice sheaves!
# =============================================================================
def build_hazakake(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(64, 32, ramps)

    # 1. Grounded bottom-right shadow across paddy soil (y=27..30)
    cv.hspan(5, 60, 28, cv.c("ink", 1))
    cv.hspan(7, 59, 29, cv.c("ink", 0))
    cv.hspan(11, 57, 30, cv.c("ink", 1))

    # 2. Rear 3/4 depth-offset A-frame support legs (planted higher at y=25, darker wood)
    for x_top, x_bot in [(8, 13), (32, 35), (55, 50)]:
        steps = 25 - 6
        for i in range(steps + 1):
            y = 6 + i
            x = int(round(x_top + (x_bot - x_top) * (i / steps)))
            cv.put(x, y, cv.c("wood", 3))
            cv.put(x + 1, y, cv.c("darkwood", 1))

    # Lower horizontal cross-pole (`가로대`, y=17..18) visible at ends and gaps
    cv.hspan(3, 60, 17, cv.c("cedar", 4))
    cv.hspan(3, 60, 18, cv.c("wood", 2))
    cv.put(2, 17, cv.c("wood", 1))
    cv.put(61, 18, cv.c("darkwood", 0))

    # Upper horizontal bamboo/cedar ridge pole (`가로대`, x=1..62, y=6..8)
    cv.hspan(1, 62, 5, cv.c("wood", 1))
    cv.hspan(1, 62, 6, cv.c("cedar", 6))
    cv.hspan(1, 62, 7, cv.c("cedar", 4))
    cv.hspan(1, 62, 8, cv.c("wood", 2))
    cv.put(0, 6, cv.c("wood", 1))
    cv.put(0, 7, cv.c("wood", 1))
    cv.put(63, 6, cv.c("darkwood", 0))
    cv.put(63, 7, cv.c("darkwood", 0))

    # 3. Ten plump golden drying rice sheaves (`말리는 볏단`, x=10..53, each 4..5px wide)
    # 5-6px rounded 3/4 saddle over the ridge pole (y=4..9) + straw rope tie (y=10..11)
    # + heavy drooping golden grain panicles (`벼 이삭`, y=12..25)
    sheaf_starts = [10, 14, 19, 23, 28, 33, 37, 42, 46, 50]
    sheaf_widths = [4,  5,  4,  5,  4,  4,  5,  4,  4,  4]

    for idx, (sx, sw) in enumerate(zip(sheaf_starts, sheaf_widths)):
        tassel_drop = 25 if (idx % 2 == 0) else 24
        for dx in range(sw):
            x = sx + dx
            is_left_seam = (dx == 0)
            is_right_seam = (dx == sw - 1)
            is_lit_col = (dx == 1) or (dx == 0 and idx == 0)

            # Top outline (y=3 or 4)
            top_y = 4 if (is_left_seam or is_right_seam) else 3
            cv.put(x, top_y, cv.c("straw", 0))

            # 3/4 Top saddle plane where bound straw arches over the top pole (y=4..9)
            for y in range(top_y + 1, 10):
                if is_right_seam:
                    col = cv.c("straw", 2 if y < 7 else 1)
                elif is_lit_col and y <= 6:
                    col = cv.c("yellow", 5) if y == 4 else cv.c("straw", 5)
                elif y <= 6:
                    col = cv.c("straw", 4)
                elif y == 9:
                    # 1px front shoulder highlight before vertical hang
                    col = cv.c("straw", 5) if not is_left_seam else cv.c("straw", 3)
                else:
                    col = cv.c("straw", 3)
                cv.put(x, y, col)

            # Tight horizontal straw twine binding (`묶음 끈`, y=10..11)
            cv.put(x, 10, cv.c("straw", 1) if is_right_seam else cv.c("orange", 4 if is_lit_col else 3))
            cv.put(x, 11, cv.c("wood", 2) if is_right_seam else cv.c("straw", 1))

            # Upper & lower hanging golden rice-grain heads (`벼 이삭`, y=12..tassel_drop)
            jagged = ((dx * 3 + idx * 5) % 2)
            col_drop = tassel_drop - (1 if (is_left_seam or is_right_seam) else 0) + (1 if (jagged and not is_right_seam) else 0)
            for y in range(12, col_drop + 1):
                grain_tex = ((x * 5 + y * 3 + idx) % 5)
                if y == col_drop:
                    col = cv.c("straw", 0) if is_right_seam else cv.c("straw", 2)
                elif is_right_seam:
                    col = cv.c("straw", 1) if y < 19 else cv.c("straw", 0)
                elif y == 17:
                    # Subtle second tier overlap shadow halfway down
                    col = cv.c("straw", 1 if dx == sw - 2 else 2)
                elif is_lit_col and grain_tex in (0, 1, 2):
                    col = cv.c("yellow", 4 if y < 20 else 3)
                elif grain_tex == 0:
                    col = cv.c("orange", 3)
                elif grain_tex in (1, 2):
                    col = cv.c("yellow", 3)
                else:
                    col = cv.c("straw", 3 if y < 21 else 2)
                cv.put(x, y, col)

    # Outer left/right sheaf silhouette contour
    cv.vspan(9, 5, 23, cv.c("straw", 0))
    cv.vspan(54, 5, 23, cv.c("darkwood", 0))

    # 4. Front 3/4 A-frame cedar poles (stepping forward/down to y=29, brightly top-left lit!)
    front_legs = [
        (7, 3, 4, 29),     # left outer front leg
        (56, 60, 4, 29),   # right outer front leg
        (31, 31, 5, 28),   # center upright post peeking at top & bottom
    ]
    for x_top, x_bot, y0, y1 in front_legs:
        steps = y1 - y0
        for i in range(steps + 1):
            y = y0 + i
            if x_top == 31 and 9 <= y <= 22:
                continue  # covered by central rice sheaves
            x = int(round(x_top + (x_bot - x_top) * (i / steps)))
            cv.put(x - 1, y, cv.c("wood", 1))
            cv.put(x, y, cv.c("cedar", 5))
            cv.put(x + 1, y, cv.c("cedar", 3))
            cv.put(x + 2, y, cv.c("darkwood", 0))

    # Straw rope X-lashings at the left & right A-frame forks (y=5..8)
    for lx in (6, 56):
        cv.put(lx, 6, cv.c("yellow", 5))
        cv.put(lx + 1, 6, cv.c("straw", 5))
        cv.put(lx, 7, cv.c("straw", 4))
        cv.put(lx + 1, 7, cv.c("orange", 3))

    return cv.img


# =============================================================================
# 6. jp-rg-pine (64x80, 4x5)
# 곰솔(黒松) - 굽은 줄기·층층 솔잎 구름(4×5)
# Hand-sculpted gnarled Kuromatsu trunk with tortoise-shell plated bark +
# 7 layered cloud-pruned pine needle pads (`仕立松` cloud tufts, open branch gaps)
# =============================================================================
PINE_TUFT_DEEP: dict[str, tuple[str, int]] = {
    "k": ("foliage", 0),
    "d": ("midori", 0),
    "m": ("midori", 1),
    "l": ("foliage", 2),
    "h": ("midori", 2),
    "y": ("foliage", 3),
}
PINE_TUFT_MID: dict[str, tuple[str, int]] = {
    "k": ("foliage", 0),
    "d": ("foliage", 1),
    "m": ("foliage", 3),
    "l": ("foliage", 4),
    "h": ("foliage", 5),
    "y": ("foliage", 5),
}
PINE_TUFT_LIT: dict[str, tuple[str, int]] = {
    "k": ("foliage", 1),
    "d": ("foliage", 2),
    "m": ("foliage", 4),
    "l": ("foliage", 5),
    "h": ("foliage", 6),
    "y": ("moss", 5),
}

# Upward-radiating spiky pine needle fan cluster (11x6)
PINE_NEEDLE_CLUSTER = [
    "..h..y..l..",
    ".hlm.hl.ml.",
    "hllmmllmmlk",
    "mllmdmmldmk",
    ".kddmkmdkk.",
    "..kkkkkkk..",
]


def _paint_pine_cloud_pad(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    brightness: str,
) -> None:
    """
    Sculpt a traditional cloud-pruned Japanese pine pad (`솔잎 구름`):
    domed spiky needle crown on top, flat/scalloped dark shadow underside!
    """
    # 1. Core pad silhouette with domed top & flattened scalloped bottom
    for dy in range(-ry - 1, ry + 2):
        y = cy + dy
        if dy < 0:
            ny = dy / max(1.0, float(ry))
        else:
            # Flatter bottom half (`仕立松` cloud-pad pruning)
            ny = dy / max(1.0, float(ry * 0.62))
        if abs(ny) > 1.05:
            continue
        scallop = 1 if ((y * 3 + cx) % 4 == 0) else 0
        span = int(rx * math.sqrt(max(0.0, 1.0 - min(1.0, ny * ny)))) + scallop
        if span <= 0:
            continue
        for dx in range(-span, span + 1):
            x = cx + dx
            # Needle-cluster texture hash (radiating 2-3px needle bursts)
            nh = ((x * 7 - y * 11 + cx * 3) % 9)
            light_bias = (-dx / max(1.0, float(rx))) * 0.45 + (-dy / max(1.0, float(ry))) * 0.65

            if abs(dx) == span or dy >= int(ry * 0.52):
                col = cv.c("foliage", 0)
            elif dy >= int(ry * 0.30):
                col = cv.c("midori", 1 if (nh < 4 and dx < 0) else 0)
            elif brightness == "back":
                col = cv.c("midori", 2 if (light_bias > 0.1 and nh < 5) else 1)
            else:
                if light_bias > 0.38 and nh in (0, 1, 2, 3):
                    col = cv.c("foliage", 6 if (nh == 0 and brightness == "crown") else 5)
                elif light_bias > 0.12:
                    col = cv.c("foliage", 4 if nh < 6 else 3)
                elif light_bias > -0.18:
                    col = cv.c("foliage", 3 if nh < 5 else 2)
                else:
                    col = cv.c("midori", 1 if nh < 5 else 2)
            cv.put(x, y, col)

    # 2. Overlay crisp radiating pine-needle fan tufts along the crown so silhouette bristles!
    leg = PINE_TUFT_DEEP if brightness == "back" else (
        PINE_TUFT_LIT if brightness == "crown" else PINE_TUFT_MID
    )
    tuft_offsets = [(-rx + 2, -ry // 2), (-rx // 2, -ry + 1), (1, -ry), (rx // 2 - 4, -ry // 2)]
    for ox, oy in tuft_offsets:
        cv.stamp(cx + ox, cy + oy, PINE_NEEDLE_CLUSTER, leg)


def _paint_gnarled_limb(
    cv: PixelCanvas,
    pts: list[tuple[int, int, int]],
) -> None:
    """Paint a curved gnarled Kuromatsu branch/trunk segment through (x, y, radius) control points."""
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(1, max(abs(x1 - x0), abs(y1 - y0)) * 2)
        for s in range(steps + 1):
            t = s / steps
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            rad = max(1, int(round(r0 + (r1 - r0) * t)))
            for dx in range(-rad, rad + 1):
                x = cx + dx
                # Tortoise-shell Kuromatsu dark grey-brown bark plates + irregular diagonal fissures
                fissure = (((x * 7 + cy * 5) ^ (x * 3)) % 9 == 0) and (abs(dx) < rad)
                if dx == -rad:
                    col = cv.c("darkwood", 1)
                elif dx == rad:
                    col = cv.c("darkwood", 0)
                elif fissure:
                    col = cv.c("cha", 3 if dx < 0 else 1) if (cy % 2 == 0) else cv.c("darkwood", 0)
                elif dx < -rad // 3:
                    col = cv.c("stone", 3) if ((cy + x) % 3 != 0) else cv.c("wood", 4)
                elif dx <= rad // 3:
                    col = cv.c("stone", 2) if ((cy + x) % 2 == 0) else cv.c("wood", 3)
                else:
                    col = cv.c("kuro", 2)
                cv.put(x, cy, col)


def build_pine(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(64, 80, ramps)

    # 1. Grounded 2-tone bottom-right shadow & mossy garden rocks (y=68..78)
    for y in range(69, 79):
        ry = 4.5
        ny = (y - 73.5) / ry
        if abs(ny) <= 1.0:
            half = int(23 * math.sqrt(max(0.0, 1.0 - ny * ny)))
            cv.hspan(34 - half, 35 + half, y, cv.c("ink", 1))
            if half > 3:
                cv.hspan(36 - half, 33 + half, y, cv.c("ink", 0))

    # Mossy garden stone & pine-needle earth mound at base (x=14..49, y=67..75)
    for y in range(68, 76):
        half = 17 - abs(y - 72) * 2
        for x in range(30 - half, 31 + half):
            h = (x * 13 + y * 7) % 9
            if y == 75:
                col = cv.c("darkwood", 0)
            elif x < 23 and y < 74:
                # Moss-draped garden rock on left of roots
                col = cv.c("moss", 4 if y < 70 else 2) if h < 4 else cv.c("stone", 4 if x < 19 else 2)
            elif h in (0, 1):
                col = cv.c("moss", 3)
            elif h in (2, 3):
                col = cv.c("cha", 2)  # fallen brown pine needles
            else:
                col = cv.c("soil", 1 if y > 72 else 2)
            cv.put(x, y, col)

    # 2. Deep back-layer pine needle pads (creating rich 3/4 depth behind trunk)
    _paint_pine_cloud_pad(cv, 22, 22, 13, 6, "back")
    _paint_pine_cloud_pad(cv, 42, 24, 13, 6, "back")
    _paint_pine_cloud_pad(cv, 31, 34, 14, 6, "back")

    # 3. Dramatic S-curved Kuromatsu (`黒松`) trunk & heavy sculptural boughs!
    # Flaring surface roots gripping the earth
    _paint_gnarled_limb(cv, [(19, 74, 2), (25, 71, 3), (30, 69, 5)])
    _paint_gnarled_limb(cv, [(42, 74, 2), (36, 71, 3), (31, 69, 5)])
    _paint_gnarled_limb(cv, [(29, 75, 2), (30, 70, 4)])

    # Main sinuous trunk: sweeps left (x=30 -> 22), then arches right (x=22 -> 35 -> 32)
    _paint_gnarled_limb(
        cv,
        [
            (30, 69, 5),
            (26, 61, 5),
            (22, 52, 4),
            (24, 43, 4),
            (31, 34, 3),
            (35, 24, 3),
            (33, 14, 2),
        ],
    )
    # Lower-left sweeping cascade bough
    _paint_gnarled_limb(cv, [(23, 51, 3), (16, 46, 2), (11, 44, 2)])
    # Lower-right sweeping bough
    _paint_gnarled_limb(cv, [(26, 46, 3), (38, 43, 3), (48, 41, 2)])
    # Upper-left bough
    _paint_gnarled_limb(cv, [(28, 36, 2), (19, 27, 2), (15, 23, 2)])
    # Upper-right bough
    _paint_gnarled_limb(cv, [(34, 28, 2), (45, 22, 2), (50, 19, 1)])

    # 4. Seven distinct layered foreground/mid pine needle cloud pads (`층층 솔잎 구름`)
    # Lower-left sweeping bough pad
    _paint_pine_cloud_pad(cv, 14, 43, 12, 6, "mid")
    # Lower-right sweeping cascade pad
    _paint_pine_cloud_pad(cv, 47, 40, 13, 6, "mid")
    # Mid-right bridging cloud pad (fills canopy volume harmoniously)
    _paint_pine_cloud_pad(cv, 39, 29, 12, 6, "mid")
    # Mid-center forward cloud pad (partially overlapping trunk curve)
    _paint_pine_cloud_pad(cv, 24, 32, 12, 6, "crown")
    # Upper-left cloud pad
    _paint_pine_cloud_pad(cv, 16, 21, 12, 6, "crown")
    # Upper-right cloud pad
    _paint_pine_cloud_pad(cv, 46, 19, 12, 6, "mid")
    # Grand apex crown cloud pad
    _paint_pine_cloud_pad(cv, 31, 11, 15, 7, "crown")

    return cv.img


# =============================================================================
# 7. jp-rg-sugi (48x96, 3x6)
# 삼나무(杉) 한 그루 - 원뿔 층 잎·붉은 줄기(3×6)
# Sacred straight reddish-bark Japanese Cedar (`杉`) with 7 scalloped conical
# drooping cryptomeria bough tiers and mossy shrine-forest buttress roots!
# =============================================================================
def build_sugi(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(48, 96, ramps)

    # 1. Grounded bottom-right shadow & mossy shrine forest root mound (y=83..94)
    for y in range(84, 95):
        ny = (y - 89.0) / 5.2
        if abs(ny) <= 1.0:
            half = int(18 * math.sqrt(max(0.0, 1.0 - ny * ny)))
            cv.hspan(26 - half, 26 + half, y, cv.c("ink", 1))
            if half > 3:
                cv.hspan(28 - half, 24 + half, y, cv.c("ink", 0))

    # 2. Tall straight reddish-cinnamon fibrous trunk (`붉은 줄기`, x=20..27, y=10..91)
    for y in range(12, 91):
        half_w = 1 if y < 25 else (2 if y < 48 else (3 if y < 74 else 4))
        cx = 23
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            strip = ((y + dx * 3) % 7 == 0)
            if dx == -half_w:
                col = cv.c("wood", 1)
            elif dx == half_w:
                col = cv.c("darkwood", 0)
            elif strip:
                col = cv.c("wood", 2)  # vertical fibrous cedar bark furrow
            elif y <= 77:
                # Deep canopy overhang shadow cast onto upper red trunk collar
                col = cv.c("brick", 2) if dx < 0 else cv.c("wood", 1)
            elif dx < 0:
                col = cv.c("brick", 5) if (y % 4 != 0) else cv.c("cha", 5)
            elif dx == 0:
                col = cv.c("brick", 4) if (y % 3 != 0) else cv.c("cha", 4)
            else:
                col = cv.c("brick", 2)
            cv.put(x, y, col)

    # Flaring reddish-cedar buttress roots + green moss tufts at base (y=82..92)
    root_arms = [
        [(20, 82), (17, 86), (13, 90)],
        [(22, 84), (20, 89), (18, 92)],
        [(25, 84), (27, 89), (29, 92)],
        [(27, 82), (30, 86), (34, 90)],
    ]
    for arm in root_arms:
        for i in range(len(arm) - 1):
            x0, y0 = arm[i]
            x1, y1 = arm[i + 1]
            steps = max(1, abs(y1 - y0) * 2)
            for s in range(steps + 1):
                t = s / steps
                rx = int(round(x0 + (x1 - x0) * t))
                ry = int(round(y0 + (y1 - y0) * t))
                cv.put(rx - 1, ry, cv.c("brick", 4))
                cv.put(rx, ry, cv.c("cha", 3))
                cv.put(rx + 1, ry, cv.c("darkwood", 0))
                if (rx + ry) % 3 == 0:
                    cv.put(rx - 1, ry - 1, cv.c("moss", 3))

    # Small mossy shrine trail stone beside right root (x=31..36, y=87..91)
    for sx in range(31, 36):
        cv.put(sx, 88, cv.c("moss", 4 if sx < 34 else 2))
        cv.put(sx, 89, cv.c("stone", 4 if sx < 33 else 2))
        cv.put(sx, 90, cv.c("stone", 1))

    # 3. Seven overlapping conical layered Cryptomeria bough tiers (`원뿔 층 잎`)
    # Painted bottom-to-top so each upper conical tier casts crisp scalloped overhang
    # shadow onto the tier below, while leaving small shadowy glimpses of the red trunk!
    # Tier tuple: (y_top, y_bot, top_half_w, bot_half_w, lobes, reveal_trunk_gap)
    tiers = [
        (61, 75, 11, 20, 5, True),   # Tier 7: wide lower drooping skirt
        (49, 63, 9,  18, 5, True),   # Tier 6
        (38, 51, 8,  16, 4, True),   # Tier 5
        (28, 40, 6,  13, 4, False),  # Tier 4
        (19, 30, 5,  11, 3, False),  # Tier 3
        (10, 20, 3,  8,  3, False),  # Tier 2
        (2,  12, 1,  5,  2, False),  # Tier 1: pointed spire apex
    ]
    cx = 23
    for t_idx, (yt, yb, hw_top, hw_bot, n_lobes, trunk_gap) in enumerate(tiers):
        h_span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            frac = (y - yt) / h_span
            # Gentle drooping outward flare of cedar branches + organic needle bristle
            bristle = 1 if ((y + t_idx) % 3 == 0 and 0.25 < frac < 0.92) else 0
            hw = int(round(hw_top + (hw_bot - hw_top) * (frac ** 0.85))) + bristle
            for dx in range(-hw, hw + 1):
                x = cx + dx
                # Scalloped plumose bottom edge with `n_lobes` hanging bough tips
                norm_x = (dx + hw) / max(1.0, 2.0 * hw)
                lobe_wave = math.sin(norm_x * n_lobes * math.pi)
                lobe_drop = int(round(2.4 * abs(lobe_wave)))
                eff_yb = yb - 2 + lobe_drop

                if y > eff_yb:
                    continue

                # Optional tiny central negative-space pocket near bottom of lower tiers
                # so the distinctive red trunk (`붉은 줄기`) peeks authentically through!
                if trunk_gap and abs(dx) <= 1 and y >= yb - 3:
                    continue

                nh = ((x * 9 + y * 5 + t_idx * 7) % 11)
                is_edge = (abs(dx) == hw) or (y == eff_yb) or (y == yt and abs(dx) >= hw - 1)
                light = (-dx / max(1.0, float(hw))) * 0.55 + (1.0 - frac) * 0.55

                if is_edge:
                    col = cv.c("foliage", 0) if (dx >= 0 or y >= eff_yb - 1) else cv.c("foliage", 1)
                elif y >= eff_yb - 1:
                    col = cv.c("midori", 0 if dx >= 0 else 1)
                elif light > 0.52 and nh < 7:
                    col = cv.c("foliage", 6 if (nh in (0, 1) and t_idx >= 3) else 5)
                elif light > 0.25:
                    col = cv.c("foliage", 4 if nh < 7 else 3)
                elif light > -0.05:
                    col = cv.c("foliage", 3 if nh < 5 else 2)
                elif light > -0.30:
                    col = cv.c("midori", 2 if nh < 5 else 1)
                else:
                    col = cv.c("midori", 1 if nh < 4 else 0)
                cv.put(x, y, col)

    # Crisp spire tip needlepixels at y=1..3
    cv.put(23, 1, cv.c("foliage", 2))
    cv.put(23, 2, cv.c("foliage", 6))
    cv.put(24, 2, cv.c("foliage", 1))

    return cv.img


# =============================================================================
# 8. jp-rg-wakimizu (32x32, 2x2)
# 약수터(湧き水) - 대나무 대롱·돌 물받이·국자(2×2)
# Explicit hand-authored 32x32 pixel grid
# =============================================================================
WAKIMIZU_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("stone", 0),      # #2b203f crisp dark stone outline
    "D": ("stone", 1),      # #4a3a52 wet dark inner wall / crevice
    "s": ("stone", 2),      # #6d6363 shaded granite face
    "m": ("stone", 3),      # #928484 mid granite block
    "S": ("stone", 4),      # #aa9a94 lit granite face
    "L": ("stone", 5),      # #c4b8ac 3/4 top stone rim
    "H": ("stone", 6),      # #dcd4c4 bright chiseled front/top-left lip
    "G": ("moss", 4),       # #98a85e sunlit green moss cushion
    "g": ("moss", 3),       # #768644 mid moss
    "f": ("moss", 1),       # #3a4526 dark damp moss outline
    "B": ("foliage", 6),    # #a4d468 bamboo spout top highlight
    "b": ("foliage", 4),    # #4b8c3c bamboo spout green body
    "v": ("foliage", 2),    # #204c2c bamboo spout underside
    "k": ("foliage", 0),    # #0e2024 dark bamboo/moss outline
    "N": ("cream", 5),      # #f2e8c4 bamboo node ring / ladle rim
    "C": ("cedar", 6),      # #e6c898 wooden hishaku ladle highlight
    "c": ("cedar", 4),      # #b88e5c wooden ladle body & handle
    "w": ("wood", 2),       # #4a2e2c bamboo stake / handle shadow
    "O": ("darkwood", 0),   # #140c14 dark wood stake outline
    "W": ("white", 6),      # #fcfaf4 sparkling spring water jet & ripple
    "I": ("glass", 6),      # #c4e0e4 bright splash / cyan sheen
    "A": ("glass", 4),      # #5490a8 clear water reflection
    "T": ("teal", 4),       # #6cbca0 turquoise spring water surface
    "t": ("teal", 3),       # #3c9888 mid spring water
    "u": ("teal", 1),       # #144a50 deep wet shadow / overflow stain
    "X": ("ink", 0),        # #1a1226 inner grounded shadow
    "x": ("ink", 1),        # #2b203f outer grounded shadow
}

WAKIMIZU_ROWS = [
    "................................",  # 00
    "................................",  # 01
    ".....fffKK......................",  # 02 mossy spring boulder apex
    "...ffGGGSLK.OO..................",  # 03 mossy boulder + bamboo stake top
    "..fGGggHSSLKOwO.................",  # 04 boulder + crossed stake
    "..fgkBBbNbbKOwO.................",  # 05 bamboo spout (`筧`) emerging!
    ".fGgkvvbbBBbNwK.................",  # 06 angled bamboo pipe + rope lashing
    ".fggSSmkvvbbBBbK................",  # 07 spout projecting toward basin
    ".fSSmmDsDkvvbbBBk...............",  # 08 spout mouth over stone basin
    ".KmmDsDKKKKkvvbbWK..............",  # 09 sparkling water jet at tip!
    ".KDsDKHLLLLLLLLIWLLLLKff........",  # 10 3/4 stone basin back rim + moss
    "..KDKKHLSSSSSSSIWSSLLGGgf.......",  # 11 3/4 thick chiseled back rim (top)
    "..KKKKHLSDDDDDDIWDDDDbLGGf......",  # 12 inner dark wet basin drop-wall
    ".....KHLSuttttWIWttOOOOOGf......",  # 13 water + splash + ladle cup top rim!
    ".....KHLSttTWWWIWWtOCtCOLK......",  # 14 concentric splash ripple + water-filled cedar cup
    ".....KHLStTWAAATAAWOCccOLK......",  # 15 shimmering turquoise water + cedar cup body
    ".....KfGSttTWWTTTtTOOCCOLK......",  # 16 ripple ring + ladle cup base & handle joint
    ".....KfGgSuutttttttuLLOcCKO.....",  # 17 wet inner front wall + crisp diagonal ladle handle
    ".....KfgGHHHHHHHHHHHHHLOcCKO....",  # 18 1px bright chiseled 3/4 front lip + handle!
    ".....KDDsSSmmmmuummSSsDDKOcO....",  # 19 1px outer lip bevel + ladle handle end
    ".....KSmmSSsDsmuumsSSmmsSKOO....",  # 20 chiseled granite front face
    ".....KSSmsssSmmuumSsssmmSK......",  # 21 vertical wet overflow streak center
    ".....KmsDsSSmmsuusmmSSsDsK......",  # 22 dressed stone blocks
    ".....KssmmssSDsuuSDssmmssK......",  # 23 lower granite wall
    "....fGgsSmmssmsuusmssmmSsgf.....",  # 24 damp moss creeping up basin base
    "...fGGggsDsggsmuusmsggsDsGGf....",  # 25 mossy base & drain pebbles
    "...KSSLggsssssDuuDsssssggSmSK...",  # 26 solid grounded stone & moss plinth
    "..KSsmKKKKKKKKKuuKKKKKKKKKmsSKx.",  # 27 cobbles & cast shadow
    "..KttxXXXXXXXXXXXXXXXXXXXXttXXx.",  # 28 2-tone bottom-right grounded shadow
    "....xxxxxxxxxxxxxxxxxxxxxxxxxx..",  # 29 shadow rim
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 9. jp-rg-yatai (64x48, 4x3)
# 축제 포장마차(屋台) - 주홍·흰 줄무늬 차양·초롱·쪽빛 노렌·나무 매대(4×3)
# Strict Form-Class A/B/C 3/4 orthographic perspective:
# - Parallel horizontal wooden ridge + 8px deep 3/4 striped canopy roof + scalloped valance
# - Pair of glowing paper lanterns (`提灯`) + 4-panel split indigo noren (`暖簾`) with crests
# - 6px deep 3/4 cedar countertop packed with yakisoba teppan, takoyaki trays & bottles
# - Framed vertical-plank cedar cart front + spoked wooden cart wheels + grounded shadow
# =============================================================================
def build_yatai(ramps: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixelCanvas(64, 48, ramps)

    # 1. Grounded bottom-right shadow (y=44..47, x=5..61)
    cv.hspan(6, 60, 44, cv.c("ink", 1))
    cv.hspan(5, 61, 45, cv.c("ink", 0))
    cv.hspan(6, 61, 46, cv.c("ink", 0))
    cv.hspan(9, 59, 47, cv.c("ink", 1))

    # 2. Warm stall interior backdrop (x=8..55, y=15..27)
    for y in range(15, 28):
        cv.hspan(8, 55, y, cv.c("darkwood", 1 if y < 23 else 2))
    # Back prep shelf inside stall (x=12..51, y=23..25) with condiment jars & stacked bowls
    cv.hspan(12, 51, 24, cv.c("wood", 3))
    cv.hspan(12, 51, 25, cv.c("darkwood", 0))
    # Little jars & stacked white bowls on back shelf (y=21..23)
    for bx in (15, 18, 45, 48):
        cv.put(bx, 22, cv.c("white", 6))
        cv.put(bx + 1, 22, cv.c("coolwhite", 3))
        cv.put(bx, 23, cv.c("coolwhite", 4))
        cv.put(bx + 1, 23, cv.c("coolwhite", 2))
    for jx, col_r in [(27, "red"), (30, "yellow"), (37, "teal")]:
        cv.put(jx, 21, cv.c("cream", 5))
        cv.put(jx, 22, cv.c(col_r, 4))
        cv.put(jx, 23, cv.c(col_r, 2))
    # Little rising steam wisps above the sizzling yakisoba griddle (y=23..26)
    for wx, wy, wcol in [
        (14, 25, ("coolwhite", 4)), (15, 24, ("white", 6)), (15, 23, ("coolwhite", 3)),
        (21, 25, ("white", 6)), (22, 24, ("coolwhite", 4)), (22, 23, ("coolwhite", 2)),
    ]:
        cv.put(wx, wy, cv.c(*wcol))

    # 3. Sturdy vertical cedar corner & rear support posts (strictly vertical 3/4!)
    for px0 in (6, 55):
        cv.vspan(px0, 14, 43, cv.c("darkwood", 0))
        cv.vspan(px0 + 1, 14, 43, cv.c("cedar", 5))
        cv.vspan(px0 + 2, 14, 43, cv.c("wood", 3))
        cv.vspan(px0 + 3, 14, 27, cv.c("darkwood", 0))

    # 4. 4-panel Split Indigo Noren (`쪽빛 노렌`, x=11..52, y=15..21)
    # Four 9px-wide panels separated by 2px dark open slits: x=11..19, 22..30, 33..41, 44..52
    panel_starts = [11, 22, 33, 44]
    for p_idx, px0 in enumerate(panel_starts):
        for dy in range(7):
            y = 15 + dy
            for dx in range(9):
                x = px0 + dx
                if dy == 0:
                    col = cv.c("navy", 1)  # under-eave shadow top
                elif dy == 6:
                    col = cv.c("navy", 1) if dx in (0, 8) else cv.c("navy", 2)
                elif dx == 0:
                    col = cv.c("blue", 3) if p_idx < 2 else cv.c("navy", 4)
                elif dx == 8:
                    col = cv.c("navy", 1)
                else:
                    col = cv.c("navy", 3 if (dx + dy) % 4 != 0 else 4)
                cv.put(x, y, col)
        # Crisp white traditional circular `丸紋` crest centered on each indigo panel (no garbled text!)
        cx, cy = px0 + 4, 18
        for ox, oy, wc in [
            (-1, -1, ("white", 6)), (0, -1, ("white", 6)), (1, -1, ("coolwhite", 4)),
            (-1,  0, ("white", 6)),                        (1,  0, ("coolwhite", 4)),
            (-1,  1, ("coolwhite", 4)), (0, 1, ("white", 5)), (1, 1, ("coolwhite", 3)),
        ]:
            cv.put(cx + ox, cy + oy, cv.c(*wc))

    # 5. Two Glowing Matsuri Paper Lanterns (`초롱 / 提灯`, hanging at x=1..6 and x=57..62, y=15..24)
    lantern_rows = [
        "..kk..",  # 00 hook & top cap
        ".kKKk.",  # 01 black lacquer cap
        "kROORk",  # 02 upper red ribs
        "kOYWOk",  # 03 glowing warm core
        "kRYYRk",  # 04 rib band
        "kOYWOk",  # 05 glowing warm core
        "kROrRk",  # 06 lower red ribs
        ".kKKk.",  # 07 lower lacquer cap
        "..yy..",  # 08 gold tassel
    ]
    lantern_leg: dict[str, tuple[str, int]] = {
        "k": ("darkwood", 0),
        "K": ("kuro", 2),
        "R": ("red", 4),
        "r": ("red", 2),
        "O": ("orange", 4),
        "Y": ("yellow", 5),
        "W": ("cream", 6),
        "y": ("yellow", 3),
    }
    cv.stamp(1, 15, lantern_rows, lantern_leg)
    cv.stamp(57, 15, lantern_rows, lantern_leg)

    # 6. 3/4 Sloped Vermilion & White Striped Canopy (`주홍·흰 줄무늬 차양`, x=2..61, y=1..14)
    # Wooden ridge pole at top (y=1..3, x=4..59) with brass end-caps
    cv.hspan(4, 59, 1, cv.c("darkwood", 0))
    cv.hspan(5, 58, 2, cv.c("cedar", 6))
    cv.hspan(5, 58, 3, cv.c("cedar", 4))
    for bx in (4, 59):
        cv.put(bx, 2, cv.c("yellow", 5))
        cv.put(bx, 3, cv.c("yellow", 3))

    # 9 alternating 6px-wide stripes across x=5..58 (width 54px = 9 * 6px), framed by 2px border
    # 8px deep 3/4 sloped canopy plane (y=4..11) + 1px bright eave crease (y=11) +
    # 3px scalloped vertical front valance (`y=12..14`)
    cv.hspan(3, 60, 4, cv.c("darkwood", 0))
    for y in range(4, 15):
        cv.put(2, y, cv.c("darkwood", 0))
        cv.put(61, y, cv.c("darkwood", 0))
        for x in range(3, 61):
            stripe_idx = (x - 3) // 6  # 0..9 -> even=vermilion red, odd=warm cream-white
            in_stripe_x = (x - 3) % 6
            is_red = (stripe_idx % 2 == 0)
            is_seam = (in_stripe_x == 5) and (x < 60)
            sun_left = (x < 36)

            if y == 4:
                col = cv.c("red", 2) if is_red else cv.c("cream", 3)
            elif y <= 10:
                # 3/4 Top canopy plane (7px interior + y=11 front lip = 8px 3/4 roof!)
                if is_red:
                    if is_seam:
                        col = cv.c("red", 2)
                    elif y <= 6 and sun_left:
                        col = cv.c("orange", 4) if in_stripe_x == 1 else cv.c("red", 5)
                    elif y <= 8:
                        col = cv.c("red", 4)
                    else:
                        col = cv.c("red", 3)
                else:
                    if is_seam:
                        col = cv.c("cream", 3)
                    elif y <= 6 and sun_left:
                        col = cv.c("white", 6)
                    elif y <= 8:
                        col = cv.c("cream", 6)
                    else:
                        col = cv.c("cream", 5)
            elif y == 11:
                # Crisp 1px 3/4 front eave fold highlight
                col = cv.c("red", 5) if is_red else cv.c("white", 6)
            elif y in (12, 13):
                # Vertical hanging front valance flap (shaded 1 step deeper than top plane)
                if is_seam:
                    col = cv.c("darkwood", 1)
                elif is_red:
                    col = cv.c("red", 3 if y == 12 else 2)
                else:
                    col = cv.c("cream", 4 if y == 12 else 3)
            else:  # y == 14 scalloped valance bottom tabs!
                if in_stripe_x in (0, 5):
                    col = cv.c("darkwood", 0)
                else:
                    col = cv.c("red", 1) if is_red else cv.c("cream", 1)
            cv.put(x, y, col)

    # 7. Class A 3/4 Wooden Counter (`나무 매대`, x=5..58, y=27..43)
    # 6px deep 3/4 planed cedar countertop (y=27..31 + y=32 bright front lip + y=33 shadow)
    cv.hspan(5, 58, 26, cv.c("darkwood", 0))
    for y in range(27, 32):
        cv.put(5, y, cv.c("wood", 1))
        for x in range(6, 58):
            grain = ((x + y * 3) % 7 == 0)
            cv.put(x, y, cv.c("cedar", 4 if grain else 5))
        cv.put(58, y, cv.c("darkwood", 0))
    cv.hspan(5, 58, 32, cv.c("cedar", 6))      # crisp 1px bright 3/4 counter front lip!
    cv.put(5, 32, cv.c("wood", 1))
    cv.put(58, 32, cv.c("darkwood", 0))
    cv.hspan(5, 58, 33, cv.c("darkwood", 0))   # 1px under-counter lip shadow

    # Countertop Matsuri Food Props (sizzling teppan griddle, yakisoba/takoyaki, trays, bottles):
    # (a) Left cast-iron teppan griddle (x=10..26, y=27..31)
    cv.hspan(10, 26, 27, cv.c("steel", 4))
    for gy in range(28, 31):
        cv.hspan(10, 26, gy, cv.c("kuro", 1))
        cv.put(10, gy, cv.c("steel", 3))
        cv.put(26, gy, cv.c("steel", 1))
    cv.hspan(10, 26, 31, cv.c("steel", 2))
    # Sizzling yakisoba noodles + green aonori + red pickled ginger (`紅生姜`) on teppan!
    for nx, ny, ncol in [
        (12, 28, ("orange", 4)), (13, 28, ("cha", 5)), (14, 28, ("foliage", 5)),
        (15, 28, ("orange", 3)), (16, 28, ("red", 4)), (18, 28, ("yellow", 4)),
        (19, 28, ("orange", 4)), (21, 28, ("cha", 5)), (22, 28, ("foliage", 5)),
        (23, 28, ("orange", 3)), (12, 29, ("cha", 4)), (13, 29, ("orange", 5)),
        (14, 29, ("cha", 5)), (15, 29, ("red", 4)), (16, 29, ("orange", 4)),
        (18, 29, ("cha", 4)), (19, 29, ("yellow", 5)), (20, 29, ("orange", 4)),
        (22, 29, ("cha", 5)), (23, 29, ("yellow", 4)), (24, 29, ("orange", 3)),
        (13, 30, ("cha", 3)), (15, 30, ("orange", 3)), (20, 30, ("cha", 4)), (22, 30, ("orange", 3)),
    ]:
        cv.put(nx, ny, cv.c(*ncol))

    # (b) Center two wooden takoyaki boat-trays (`舟皿`, x=29..35 and x=37..43, y=28..30)
    for tx in (29, 37):
        cv.hspan(tx, tx + 5, 28, cv.c("cream", 6))
        cv.hspan(tx, tx + 5, 29, cv.c("cream", 5))
        cv.hspan(tx, tx + 5, 30, cv.c("cedar", 3))
        # Golden takoyaki balls + sauce & mayo dots
        for bx in (tx + 1, tx + 3, tx + 4):
            cv.put(bx, 28, cv.c("orange", 4))
            cv.put(bx, 29, cv.c("wood", 2))
        cv.put(tx + 2, 28, cv.c("white", 6))

    # (c) Right sauce & mayo squeeze bottles + wooden price/cash box (x=46..55, y=25..30)
    # Red sauce bottle & cream mayo bottle standing up (y=25..29)
    cv.put(46, 25, cv.c("red", 5))
    cv.vspan(46, 26, 29, cv.c("red", 4))
    cv.put(47, 27, cv.c("red", 2))
    cv.put(49, 25, cv.c("white", 6))
    cv.vspan(49, 26, 29, cv.c("cream", 5))
    # Small wooden cash/menu box (x=51..55, y=27..30)
    cv.hspan(51, 55, 27, cv.c("cedar", 6))
    cv.hspan(51, 55, 28, cv.c("cedar", 4))
    cv.hspan(51, 55, 29, cv.c("wood", 3))
    cv.hspan(51, 55, 30, cv.c("darkwood", 1))

    # 8. Vertical Cedar Plank Cart Front Apron (`y=34..43, x=6..57`)
    for y in range(34, 44):
        cv.put(6, y, cv.c("darkwood", 0))
        cv.put(57, y, cv.c("darkwood", 0))
        for x in range(7, 57):
            if y in (34, 42):
                # Horizontal timber rails
                col = cv.c("wood", 3 if x < 45 else 2)
            elif y == 43:
                col = cv.c("darkwood", 0)
            elif x in (7, 8, 31, 32, 55, 56):
                # Framing stiles
                col = cv.c("cedar", 4) if x in (7, 31, 55) else cv.c("wood", 2)
            else:
                # Tongue-and-groove vertical cedar boards (4px pitch)
                seam = ((x - 9) % 4 == 3)
                lit = ((x - 9) % 4 == 0)
                if seam:
                    col = cv.c("wood", 2)
                elif lit and y < 40:
                    col = cv.c("cedar", 5 if x < 38 else 4)
                else:
                    col = cv.c("cedar", 4 if x < 42 else 3)
            cv.put(x, y, col)

    # Brass corner fittings on cart apron
    for bx, by in [(8, 35), (55, 35), (8, 41), (55, 41)]:
        cv.put(bx, by, cv.c("yellow", 4))

    # 9. Pair of sturdy wooden/iron-rimmed yatai cart wheels at bottom (x=11..17 & x=46..52, y=40..45)
    wheel_rows = [
        ".kSSSk.",
        "kSwwwSk",
        "SwcYcwS",
        "SwcccwS",
        "kSwwwSk",
        ".kkkkk.",
    ]
    wheel_leg: dict[str, tuple[str, int]] = {
        "k": ("darkwood", 0),
        "S": ("steel", 3),
        "w": ("wood", 2),
        "c": ("cedar", 4),
        "Y": ("yellow", 4),
    }
    cv.stamp(11, 40, wheel_rows, wheel_leg)
    cv.stamp(46, 40, wheel_rows, wheel_leg)

    return cv.img


# =============================================================================
# 10. jp-rg-yukemuri (32x48, 2x3)
# 湯けむり 김 기둥(온천 도랑·湯畑에서 오르는 흰 김, 2×3)
# Explicit hand-authored 32x48 pixel grid:
# - Grounded 3/4 `湯畑` wooden & volcanic-stone hot-spring mineral chute with
#   creamy yellow `湯の花` sulfur crust, hinoki wood slats, and emerald spring water
# - Soft, voluminous, billowing opaque white steam column (`湯けむり`) contoured in
#   airy slate-lavender (`coolwhite[0..2]`) — zero harsh black smoke outline!
# =============================================================================
YUKEMURI_LEGEND: dict[str, tuple[str, int]] = {
    # Airy white geothermal steam ramp (`湯けむり`)
    "W": ("white", 6),      # #fcfaf4 sunlit pure steam crest
    "P": ("white", 5),      # #f2eeea bright warm steam dome
    "E": ("coolwhite", 5),  # #eef2f2 luminous cool mist
    "e": ("coolwhite", 4),  # #dde2e8 soft steam midtone
    "m": ("coolwhite", 3),  # #c4cad6 cloud fold shade
    "a": ("coolwhite", 2),  # #a4acbe inner curl shadow
    "q": ("coolwhite", 1),  # #8088a0 soft outer right/bottom mist contour
    "z": ("coolwhite", 0),  # #5c6480 deepest slate steam tuck
    # 3/4 Hot-spring `湯畑` stone & hinoki trough
    "K": ("stone", 0),      # #2b203f dark volcanic stone outline
    "D": ("stone", 1),      # #4a3a52 wet dark inner stone drop wall
    "s": ("stone", 2),      # #6d6363 shaded volcanic rock
    "S": ("stone", 3),      # #928484 dressed stone block
    "L": ("stone", 4),      # #aa9a94 3/4 top stone curb
    "H": ("stone", 5),      # #c4b8ac bright front stone lip
    "C": ("cedar", 6),      # #e6c898 hinoki wood louver top highlight
    "c": ("cedar", 4),      # #b88e5c hinoki wood frame
    "w": ("wood", 2),       # #4a2e2c wet timber shadow
    "O": ("darkwood", 0),   # #140c14 dark timber outline
    "Y": ("straw", 5),      # #e4dca4 creamy `湯の花` sulfur mineral crust
    "y": ("straw", 3),      # #aa9c5c damp sulfur stain
    "G": ("moss", 3),       # #768644 warm mineral moss
    "I": ("glass", 6),      # #c4e0e4 bubbling hot water shimmer
    "T": ("teal", 4),       # #6cbca0 mineral turquoise hot spring water
    "t": ("teal", 3),       # #3c9888 mid mineral water
    "u": ("teal", 1),       # #144a50 wet spillway trickle shadow
    "X": ("ink", 0),        # #1a1226 inner grounded shadow
    "x": ("ink", 1),        # #2b203f outer grounded shadow
}

YUKEMURI_ROWS = [
    "................................",  # 00
    "..............mWWP..............",  # 01 high drifting steam wisp
    ".............WWWWPe...mWm.......",  # 02 sunlit upper puff + tiny wisp
    "............mWWPPeeqq.WWPq......",  # 03 airy detached top-right wisp
    "......mWWm...mPPeeaqq..eeq......",  # 04 secondary left wisp
    ".....WWWWPe...qaaqq.............",  # 05 curl gap giving airy lift!
    ".....mPPeeq....mWWWWPPm.........",  # 06 upper billowing steam crown
    "......qqq....mWWWWWWPPPem.......",  # 07 top-left sunlit dome
    "...........mWWWWWWPPPPeeemq.....",  # 08 lush rounded cloud puff
    ".........mWWWWPPPPeeemmmaaq.....",  # 09 inner puff fold
    "........WWWWPPPEEEeemmmWWPPm....",  # 10 overlapping right steam curl
    ".......WWWWPPPEeeeaaqqWWWWPPm...",  # 11 crisp internal curl shadow `a/q`
    ".......mWWPPEeeemaaqzWWWWPPee...",  # 12 double-lobed steam column
    "........mPPEeemmaqz.WWWWPPeeeq..",  # 13 billowing right lobe
    "......mWWWWPPeeeaq..mWWPPEeemq..",  # 14 S-curve leftward swell
    ".....WWWWWWPPPeeemWWWWWPPeeaaq..",  # 15 thick unified steam plume
    "....WWWWWWWPPPPeeWWWWPPPEeemqz..",  # 16 radiant white crest
    "....mWWWWWPPPEeeeWWPPPeeemaaq...",  # 17 soft pearlescent midtone
    ".....mWWWPPPEeeemmPPPeeemaaqz...",  # 18 curling under-belly
    "......qmmPPEeemaaqmmmeemaaqz....",  # 19 waist pinch between puffs
    ".....mWWWWPPeeaaqz.mWWWWPPm.....",  # 20 lower-mid surging puff
    "....WWWWWWPPPeemqzWWWWWWPPem....",  # 21 broad billowing steam body
    "....WWWWWWPPPPeeeWWWWWWPPPeeq...",  # 22 bright hot-vapor core
    "....mWWWWPPPEeeemWWWWWPPeeemq...",  # 23 layered vapor folds
    ".....mWWPPPEeeemaaWWWPPeeemqz...",  # 24 shaded right steam contour
    "......qmPPEeemaaqzWWPPEeemaqz...",  # 25 rising neck above hot trough
    ".......mWWWPPeemqzWWPPeeemqz....",  # 26 dense steam surge
    "......WWWWWWPPPeeWWPPPeeaaq.....",  # 27 fresh vapor boiling up
    "......mWWWWWPPPEeWWPPeeemqz.....",  # 28 lower steam puff
    ".......mWWWPPPEeeWPPeeemaqz.....",  # 29 steam meeting trough rim
    "........mWPPPEeeemPeeemaqz......",  # 30 vapor rising out of water
    "...KKKKKKmWPPEeeemeeemaqKKKKK...",  # 31 3/4 `湯畑` stone & wood back curb!
    "..KHLLLLLLWWPPEeeeeemaaLLLLLHK..",  # 32 3/4 wide stone top rim (8px top)
    "..KLSYYYYYYWWPPEeeemaaYYYYYSLK..",  # 33 creamy `湯の花` sulfur inner rim
    "..KLSDCCCCcWWPPEeemaTItttuDSLK..",  # 34 hinoki wood chute slat 1 + steaming water
    "..KLSYttttIWWWPPeemTTWIWTtYSLK..",  # 35 hot turquoise water slot between slats!
    "..KLSDCCCCcIIWWPeeamTtIIttDSLK..",  # 36 hinoki wood chute slat 2 + hot water
    "..KLSYttttTTIWWeeTTtTIWTttYSLK..",  # 37 mineral emerald pool + vapor base
    "..KLSDYYYYttttIWWITttttYYYYDSLK.",  # 38 sulfur deposit along front inner wall
    "..KHHHHHHHHHHIWWIIHHHHHHHHHHHK..",  # 39 1px bright 3/4 front rim + spillway!
    "..KDDsSSSySSSuTTTuSSSySSSsDDsK..",  # 40 1px lip shadow + hot overflow notch
    "..KSSmSSSySSSuTIuuSSSySSSmSSsK..",  # 41 dressed volcanic stone front wall
    "..KSsDSSsKSSsuutuuSSsKSSsDSssK..",  # 42 stone block joints + hot trickle
    "..KmmSSmmKmmGsuuusGmmKmmSSmmsK..",  # 43 mineral moss & sulfur weathering
    "..KsDDDDsKssGGuuuGGssKsDDDDssKx.",  # 44 wet stone plinth
    "..KKKKKKKKKKKKuuuKKKKKKKKKKKKXXx",  # 45 bottom outline + cast shadow right
    "...xXXXXXXXXXXXXXXXXXXXXXXXXXXxx",  # 46 opaque 2-tone grounded shadow
    "....xxxxxxxxxxxxxxxxxxxxxxxxxx..",  # 47 shadow rim
]


def build_all() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "jp-rg-bamboo-grove-b": lambda: build_bamboo_grove_b(ramps),
        "jp-rg-bamboo-grove": lambda: build_bamboo_grove(ramps),
        "jp-rg-doshirube": lambda: render_grid(
            DOSHIRUBE_ROWS, DOSHIRUBE_LEGEND, ramps, (16, 32), "jp-rg-doshirube"
        ),
        "jp-rg-fishing-boat": lambda: build_fishing_boat(ramps),
        "jp-rg-hazakake": lambda: build_hazakake(ramps),
        "jp-rg-pine": lambda: build_pine(ramps),
        "jp-rg-sugi": lambda: build_sugi(ramps),
        "jp-rg-wakimizu": lambda: render_grid(
            WAKIMIZU_ROWS, WAKIMIZU_LEGEND, ramps, (32, 32), "jp-rg-wakimizu"
        ),
        "jp-rg-yatai": lambda: build_yatai(ramps),
        "jp-rg-yukemuri": lambda: render_grid(
            YUKEMURI_ROWS, YUKEMURI_LEGEND, ramps, (32, 48), "jp-rg-yukemuri"
        ),
    }

    expected_ids = [it["id"] for it in spec["items"]]
    assert set(builders.keys()) == set(expected_ids), (
        f"Mismatch between builders {set(builders.keys())} and spec {set(expected_ids)}"
    )

    for item in spec["items"]:
        sid = item["id"]
        ew, eh = item["w"] * 16, item["h"] * 16
        img = builders[sid]()
        if img.size != (ew, eh):
            raise ValueError(f"{sid}: size {img.size} != expected {(ew, eh)}")
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({ew}x{eh})")


if __name__ == "__main__":
    build_all()
