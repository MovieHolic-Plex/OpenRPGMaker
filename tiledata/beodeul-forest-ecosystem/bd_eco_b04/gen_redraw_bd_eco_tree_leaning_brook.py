#!/usr/bin/env python3
"""Standalone fresh redraw for bd-eco-tree-leaning-brook (48x48 px = 3x3 tiles).

Sculpts a dynamic 3/4 waterside broadleaf tree leaning gracefully rightward from
a sturdy left-side counter-balanced 3/4 root buttress and faceted mossy slate
bank stone (y=28..45, 2px base shadow), topped by 5 overlapping jagged serrated
Keyaki/Oak leaf-tuft bough clusters sweeping rightward.
100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0).
"""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from PIL import Image


ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_PATH = ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b04/pieces/bd-eco-tree-leaning-brook.png"

W, H = 48, 48

# Exact palette tokens from palette_oak_ecosystem_24.json
F5 = "#94b353"  # sunlit top-left leaf highlight
F4 = "#587937"  # bright mid-light leaf tuft
F3 = "#366324"  # core mid-green leaf tuft
F2 = "#254d2c"  # cool forest mid-dark leaf tuft
F1 = "#133120"  # deep under-bough shade & crevice pocket
F0 = "#071d1b"  # darkest overhang crevice, bottom-right sel-out & 2px ground shadow

B3 = "#967042"  # sunlit top-left bark ridge
B2 = "#70502e"  # warm mid-brown furrowed bark core
B1 = "#4c3620"  # shaded right/lower bark turn & diagonal furrow
B0 = "#2e2016"  # deepest bark underside & root crevice sel-out

S4 = "#d9d2be"  # sunlit top-left slate facet highlight
S3 = "#b4c8b0"  # cool mossy-tinted top slate plane
S2 = "#929491"  # angled mid-gray left-front slate facet
S1 = "#6f7c78"  # shaded right-front vertical slate facet
S0 = "#2b3934"  # deep slate joint & bottom-right stone sel-out


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# Chunky 2-5px stepped leaf-tuft pads (zero 1px spikes, zero smooth ovals/blobs).
# Modeled directly after tree-oak-3x4-3, mc-c-city-tree-keyaki, and bd-eco-tree-forked-twin.
TUFT_PADS: dict[str, list[str]] = {
    # Serrated crown crest pad (9x5) with stepped dual leaf notches
    "crest_w": [
        "..###.##.",
        ".########",
        "#########",
        "########.",
        ".######..",
    ],
    # Sweeping rightward jagged bough pad (9x6)
    "sweep_r": [
        "..#####..",
        ".#######.",
        "#########",
        "#########",
        ".#######.",
        "..#####..",
    ],
    # Jagged windward tip pad stepping right (7x5)
    "tip_r": [
        ".####..",
        "######.",
        "#######",
        ".######",
        "..####.",
    ],
    # Jagged counter-left leaf pad stepping left (7x5)
    "tip_l": [
        "..####.",
        ".######",
        "#######",
        "######.",
        ".####..",
    ],
    # Chunky lower foliage cluster with stepped 3-4px leaf lobes (10x5)
    "under_lobe": [
        ".########.",
        "##########",
        "##########",
        ".####.####",
        "..###..##.",
    ],
    # Stepped diagonal leaf shingle cluster (7x4) for internal value planes
    "leaf_step": [
        ".#####.",
        "#######",
        "#####..",
        "..###..",
    ],
    # Compact 3-5px serrated leaf tuft (5x3)
    "tuft_s": [
        ".###.",
        "#####",
        "..###",
    ],
    # Deep diagonal under-bough shadow pocket (7x4)
    "shade_cup": [
        "...###.",
        ".######",
        "#######",
        ".#####.",
    ],
}


class Grid:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[str | None]] = [[None for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: str | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def hspan(self, y: int, x0: int, x1: int, col: str) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def pts(self, coords: list[tuple[int, int]], col: str, mask: set[tuple[int, int]] | None = None) -> None:
        for x, y in coords:
            if mask is None or (x, y) in mask:
                self.set(x, y, col)

    def stamp(
        self,
        ox: int,
        oy: int,
        name: str,
        col: str,
        mask: set[tuple[int, int]] | None = None,
    ) -> None:
        rows = TUFT_PADS[name]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    x, y = ox + dx, oy + dy
                    if 0 <= x < self.w and 0 <= y < self.h:
                        if mask is None or (x, y) in mask:
                            self.px[y][x] = col


def build_solid_bough_mask(
    stamps: list[tuple[int, int, str]],
    extra_spans: list[tuple[int, int, int]] | None = None,
    notches: list[tuple[int, int]] | None = None,
) -> set[tuple[int, int]]:
    """Assemble a jagged serrated bough mask from tuft pads and seal any interior pinholes."""
    pts: set[tuple[int, int]] = set()
    for ox, oy, name in stamps:
        rows = TUFT_PADS[name]
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    x, y = ox + dx, oy + dy
                    if 0 <= x < W and 0 <= y < H:
                        pts.add((x, y))
    if extra_spans:
        for y, x0, x1 in extra_spans:
            for x in range(x0, x1 + 1):
                if 0 <= x < W and 0 <= y < H:
                    pts.add((x, y))

    # Flood-fill exterior from canvas border and close any trapped interior holes
    exterior: set[tuple[int, int]] = set()
    q: deque[tuple[int, int]] = deque()
    for x in range(W):
        for y in (0, H - 1):
            if (x, y) not in pts and (x, y) not in exterior:
                exterior.add((x, y))
                q.append((x, y))
    for y in range(H):
        for x in (0, W - 1):
            if (x, y) not in pts and (x, y) not in exterior:
                exterior.add((x, y))
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in pts and (nx, ny) not in exterior:
                exterior.add((nx, ny))
                q.append((nx, ny))

    for y in range(H):
        for x in range(W):
            if (x, y) not in exterior:
                pts.add((x, y))

    if notches:
        for x, y in notches:
            pts.discard((x, y))
    return pts


def draw_ground_and_mossy_slate(g: Grid) -> None:
    """Draw 2px grounded contact shadow and natural 3/4 faceted mossy slate bank stone (y=35..45)."""
    # 1. Stepped organic 2px ground contact shadow (F0 = #071d1b) matching 3/4 stone + splayed roots
    g.hspan(43, 3, 15, F0)
    g.hspan(44, 4, 24, F0)
    g.hspan(45, 10, 23, F0)
    # Rightward brace-root 2px contact shadow (y=42..43)
    g.hspan(42, 23, 30, F0)
    g.hspan(43, 23, 29, F0)

    # 2. Wide, grounded 3/4 Faceted Mossy Slate Bank Boulder (x=2..14, y=35..43)
    # Top plane (S4/S3) -> 1px bevel & angled front-left facet (S2) -> shaded right facet (S1/S0)
    stone_rows: dict[int, list[tuple[int, int, str]]] = {
        36: [(5, 9, S4), (10, 12, S3)],
        37: [(3, 8, S4), (9, 12, S3), (13, 14, S2)],
        38: [(2, 5, S3), (6, 9, S3), (10, 12, S2), (13, 14, S1)],
        39: [(2, 6, S2), (7, 10, S2), (11, 13, S1), (14, 14, S0)],
        40: [(2, 5, S2), (6, 9, S1), (10, 12, S1), (13, 14, S0)],
        41: [(3, 6, S2), (7, 10, S1), (11, 13, S0)],
        42: [(3, 7, S1), (8, 12, S0)],
        43: [(5, 10, S0)],
    }
    for y, spans in stone_rows.items():
        for x0, x1, col in spans:
            g.hspan(y, x0, x1, col)

    # Stepped diagonal slate facet break across front plane (2-3px clusters, zero horizontal slot)
    g.pts([(7, 39), (8, 39), (8, 40), (9, 40)], S1)
    g.pts([(10, 41), (11, 41), (9, 42), (10, 42)], S0)

    # 3. Diagonal lush moss mantle draped naturally over top-left shoulder of the slate boulder
    moss_rows: dict[int, list[tuple[int, int, str]]] = {
        35: [(5, 8, F5), (9, 10, F4)],
        36: [(3, 6, F5), (7, 8, F4), (9, 10, F3)],
        37: [(2, 4, F4), (5, 6, F3), (7, 8, F2)],
        38: [(2, 3, F3), (4, 5, F2)],
    }
    for y, spans in moss_rows.items():
        for x0, x1, col in spans:
            g.hspan(y, x0, x1, col)


def draw_leaning_trunk_and_roots(g: Grid) -> None:
    """Sculpt sturdy left-anchored 3/4 root buttress & gracefully rightward-leaning oak trunk."""
    # Continuous diagonal bark furrows following the lean angle (ZERO vertical stripes, ZERO 2x2 holes!).
    bark_rows: dict[int, list[tuple[int, int, str]]] = {
        # Upper fork branches entering canopy boughs
        20: [(16, 18, B3), (19, 20, B1), (24, 26, B3), (27, 29, B2), (30, 31, B0)],
        21: [(17, 19, B3), (20, 21, B2), (23, 25, B3), (26, 28, B2), (29, 30, B1)],
        22: [(18, 20, B3), (21, 22, B1), (23, 25, B3), (26, 28, B2), (29, 30, B0)],
        # Primary fork + long rightward-sweeping limb supporting overhanging brook boughs (x=28..38)
        23: [(19, 21, B3), (22, 24, B2), (25, 27, B1), (28, 29, B0), (30, 32, B2), (33, 35, B1)],
        24: [(19, 21, B3), (22, 24, B2), (25, 26, B1), (27, 29, B0), (30, 32, B3), (33, 35, B2), (36, 37, B1)],
        25: [(19, 20, B3), (21, 23, B2), (24, 26, B1), (27, 28, B0), (31, 33, B2), (34, 36, B1), (37, 38, B0)],
        26: [(18, 20, B3), (21, 23, B2), (24, 25, B1), (26, 27, B0), (33, 37, B0)],
        # Main leaning trunk curving gracefully up-right with continuous diagonal bark furrow
        27: [(18, 19, B3), (20, 22, B2), (23, 24, B1), (25, 26, B0)],
        28: [(17, 19, B3), (20, 21, B2), (22, 23, B1), (24, 26, B0)],
        29: [(17, 18, B3), (19, 21, B2), (22, 23, B1), (24, 25, B0)],
        30: [(16, 18, B3), (19, 20, B2), (21, 22, B1), (23, 24, B0)],
        31: [(16, 17, B3), (18, 19, B2), (20, 21, B1), (22, 22, B2), (23, 24, B0)],
        32: [(15, 17, B3), (18, 19, B2), (20, 20, B1), (21, 22, B1), (23, 23, B0)],
        33: [(14, 16, B3), (17, 18, B2), (19, 21, B1), (22, 23, B0)],
        34: [(14, 16, B3), (17, 18, B2), (19, 21, B1), (22, 22, B0)],
        # Counter-balanced root flare + upper-left tension root clamping over slate stone shoulder
        35: [(11, 13, B3), (14, 15, B3), (16, 18, B2), (19, 20, B1), (21, 22, B0)],
        36: [(10, 12, B3), (13, 14, B2), (15, 16, B3), (17, 19, B2), (20, 21, B1), (22, 22, B0)],
        37: [(10, 11, B2), (12, 13, B1), (14, 16, B3), (17, 18, B2), (19, 21, B1), (22, 23, B0)],
        # Splayed 3/4 Root Buttress Toes (Over-stone grip + Front-left toe + Center-front toe + Right brace)
        38: [(9, 11, B2), (12, 12, B1), (13, 15, B3), (16, 18, B2), (19, 20, B1), (21, 22, B0), (23, 25, B2)],
        39: [(9, 11, B1), (12, 14, B3), (15, 16, B2), (17, 18, B3), (19, 20, B2), (21, 22, B0), (23, 26, B2), (27, 28, B1)],
        40: [(11, 13, B3), (14, 15, B2), (16, 16, B1), (17, 19, B3), (20, 21, B2), (22, 23, B0), (24, 27, B1), (28, 30, B0)],
        41: [(10, 12, B3), (13, 14, B2), (15, 16, B0), (17, 19, B3), (20, 21, B2), (22, 23, B1), (24, 30, B0)],
        42: [(9, 12, B2), (13, 14, B1), (15, 16, B0), (17, 19, B2), (20, 22, B1), (23, 23, B0)],
        43: [(9, 12, B1), (13, 14, B0), (16, 19, B2), (20, 22, B1), (23, 23, B0)],
        44: [(16, 19, B1), (20, 22, B0)],
    }
    for y, spans in bark_rows.items():
        for x0, x1, col in spans:
            g.hspan(y, x0, x1, col)


def shade_bough_planes(
    g: Grid,
    mask: set[tuple[int, int]],
    f2_stamps: list[tuple[int, int, str]],
    f3_stamps: list[tuple[int, int, str]],
    f4_stamps: list[tuple[int, int, str]],
    f5_stamps: list[tuple[int, int, str]],
    f1_cups: list[tuple[int, int, str]] | None = None,
    stepped_crevices: list[tuple[list[tuple[int, int]], str]] | None = None,
) -> None:
    """Shade one solid serrated bough with rich 5-step Beodeul forest depth & open top-left sel-out."""
    # Deep shadow base across entire solid bough
    for x, y in mask:
        g.set(x, y, F1)

    # Layer stepped 2-5px jagged leaf tufts: F2 -> F3 -> F4 -> F5
    for ox, oy, name in f2_stamps:
        g.stamp(ox, oy, name, F2, mask)
    for ox, oy, name in f3_stamps:
        g.stamp(ox, oy, name, F3, mask)
    for ox, oy, name in f4_stamps:
        g.stamp(ox, oy, name, F4, mask)
    for ox, oy, name in f5_stamps:
        g.stamp(ox, oy, name, F5, mask)

    # Restore lush deep F1 leaf shadow cups on lower-right underside (matches forked-twin exemplar!)
    if f1_cups:
        for ox, oy, name in f1_cups:
            g.stamp(ox, oy, name, F1, mask)

    # Organic stepped diagonal internal leaf-tier crevices (NEVER flat horizontal bars!)
    if stepped_crevices:
        for coords, col in stepped_crevices:
            g.pts(coords, col, mask)

    # Directional 45-deg bottom-right sel-out & overhang shadow (strictly open top-left sel-out!)
    xs = [p[0] for p in mask]
    ys = [p[1] for p in mask]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    mid_x = (min_x + max_x) / 2.0
    mid_y = (min_y + max_y) / 2.0

    for x, y in sorted(mask):
        top_out = (x, y - 1) not in mask
        left_out = (x - 1, y) not in mask
        below_out = (x, y + 1) not in mask
        right_out = (x + 1, y) not in mask

        if top_out and x <= max_x - 3:
            if g.get(x, y) in (F0, F1):
                g.set(x, y, F3)
            continue
        if left_out and y <= max_y - 3:
            if g.get(x, y) == F0:
                g.set(x, y, F2)
            continue

        if below_out and y >= min_y + 4:
            g.set(x, y, F0)
            if (x, y - 1) in mask and g.get(x, y - 1) in (F5, F4, F3):
                g.set(x, y - 1, F1)
        elif right_out and y >= mid_y - 1:
            g.set(x, y, F0)
            if (x - 1, y) in mask and g.get(x - 1, y) in (F5, F4, F3):
                g.set(x - 1, y, F2)
        elif right_out and x >= mid_x + 2:
            g.set(x, y, F1)


def draw_five_jagged_boughs(g: Grid) -> None:
    """Sculpt 5 lush overlapping jagged serrated Keyaki/Oak boughs sweeping rightward."""

    # =========================================================================
    # 1. BOUGH 1 (Back-Left Counter-Crown Bough, x=2..19, y=10..24)
    # =========================================================================
    b1_mask = build_solid_bough_mask(
        stamps=[
            (6, 10, "crest_w"),
            (2, 13, "tip_l"),
            (9, 13, "sweep_r"),
            (3, 16, "tip_l"),
            (4, 18, "under_lobe"),
            (9, 18, "under_lobe"),
        ],
        notches=[
            (2, 16), (3, 16),
            (8, 10),
            (8, 22), (9, 22),
            (4, 21),
        ],
    )
    shade_bough_planes(
        g,
        b1_mask,
        f2_stamps=[(3, 15, "tip_l"), (6, 16, "sweep_r"), (4, 18, "leaf_step")],
        f3_stamps=[(3, 13, "tip_l"), (7, 13, "leaf_step"), (4, 15, "tuft_s")],
        f4_stamps=[(6, 10, "leaf_step"), (3, 13, "leaf_step"), (9, 11, "tuft_s")],
        f5_stamps=[(7, 10, "leaf_step"), (4, 13, "tuft_s")],
        f1_cups=[(9, 18, "shade_cup")],
        stepped_crevices=[
            ([(6, 18), (7, 18), (8, 19), (9, 19), (10, 20)], F1),
        ],
    )

    # =========================================================================
    # 2. BOUGH 3 (Upper-Right Windward Sweeping Crown Bough, x=25..44, y=5..19)
    # =========================================================================
    b3_mask = build_solid_bough_mask(
        stamps=[
            (27, 5, "crest_w"),
            (33, 7, "sweep_r"),
            (37, 9, "tip_r"),
            (26, 9, "sweep_r"),
            (31, 11, "sweep_r"),
            (34, 13, "under_lobe"),
            (28, 13, "under_lobe"),
        ],
        extra_spans=[(12, 42, 44), (13, 42, 44)],
        notches=[
            (32, 5),
            (42, 10), (43, 10),
            (43, 14), (44, 14),
            (39, 17),
        ],
    )
    shade_bough_planes(
        g,
        b3_mask,
        f2_stamps=[(27, 11, "sweep_r"), (33, 11, "sweep_r"), (37, 11, "tip_r")],
        f3_stamps=[(27, 8, "sweep_r"), (33, 8, "leaf_step"), (37, 10, "tuft_s")],
        f4_stamps=[(27, 5, "crest_w"), (33, 7, "leaf_step"), (37, 9, "tuft_s")],
        f5_stamps=[(28, 5, "leaf_step"), (33, 7, "tuft_s")],
        f1_cups=[(35, 13, "shade_cup"), (29, 14, "shade_cup")],
        stepped_crevices=[
            ([(31, 11), (32, 11), (33, 12), (34, 12), (35, 13), (36, 13)], F2),
        ],
    )

    # =========================================================================
    # 3. BOUGH 2 (High Crown Apex Bough, x=10..30, y=2..16)
    # =========================================================================
    b2_mask = build_solid_bough_mask(
        stamps=[
            (16, 2, "crest_w"),
            (11, 4, "tip_l"),
            (21, 4, "sweep_r"),
            (10, 7, "tip_l"),
            (16, 7, "sweep_r"),
            (22, 8, "tip_r"),
            (12, 10, "under_lobe"),
            (18, 10, "under_lobe"),
        ],
        notches=[
            (21, 2),
            (10, 9),
            (28, 7), (29, 7),
            (17, 14),
        ],
    )
    shade_bough_planes(
        g,
        b2_mask,
        f2_stamps=[(12, 9, "sweep_r"), (18, 8, "sweep_r"), (22, 8, "leaf_step")],
        f3_stamps=[(11, 6, "tip_l"), (16, 6, "leaf_step"), (21, 6, "tuft_s")],
        f4_stamps=[(16, 2, "crest_w"), (12, 4, "leaf_step"), (20, 4, "tuft_s"), (11, 7, "tuft_s")],
        f5_stamps=[(17, 2, "leaf_step"), (13, 4, "leaf_step")],
        f1_cups=[(21, 10, "shade_cup")],
        stepped_crevices=[
            ([(16, 8), (17, 8), (18, 9), (19, 9), (20, 10), (21, 10)], F2),
        ],
    )

    # =========================================================================
    # 4. BOUGH 5 (Low Far-Right Brook-Overhanging Bough, x=28..46, y=15..31)
    # =========================================================================
    b5_mask = build_solid_bough_mask(
        stamps=[
            (31, 15, "crest_w"),
            (37, 17, "sweep_r"),
            (28, 18, "tip_l"),
            (33, 19, "sweep_r"),
            (39, 20, "tip_r"),
            (29, 23, "under_lobe"),
            (34, 24, "under_lobe"),
            (37, 25, "under_lobe"),
        ],
        extra_spans=[(22, 44, 46), (23, 44, 46), (24, 43, 45)],
        notches=[
            (36, 15),
            (45, 20), (46, 20),
            (45, 25), (46, 25),
            (34, 28), (35, 28),
            (41, 29),
        ],
    )
    shade_bough_planes(
        g,
        b5_mask,
        f2_stamps=[(29, 21, "sweep_r"), (35, 21, "sweep_r"), (39, 22, "leaf_step")],
        f3_stamps=[(29, 18, "leaf_step"), (34, 19, "leaf_step"), (39, 20, "tuft_s")],
        f4_stamps=[(31, 15, "crest_w"), (37, 17, "leaf_step"), (30, 18, "tuft_s")],
        f5_stamps=[(32, 15, "leaf_step"), (37, 17, "tuft_s")],
        f1_cups=[(37, 24, "shade_cup"), (30, 24, "shade_cup")],
        stepped_crevices=[
            ([(35, 21), (36, 21), (37, 22), (38, 22), (39, 23), (40, 23)], F2),
        ],
    )

    # =========================================================================
    # 5. BOUGH 4 (Mid-Foreground Central-Right Heart Bough, x=13..34, y=11..25)
    # =========================================================================
    b4_mask = build_solid_bough_mask(
        stamps=[
            (16, 11, "crest_w"),
            (22, 12, "sweep_r"),
            (13, 14, "tip_l"),
            (18, 15, "sweep_r"),
            (25, 15, "tip_r"),
            (14, 18, "under_lobe"),
            (21, 18, "under_lobe"),
        ],
        notches=[
            (21, 11),
            (13, 17),
            (21, 22), (22, 22),
            (28, 22),
        ],
    )
    shade_bough_planes(
        g,
        b4_mask,
        f2_stamps=[(14, 17, "sweep_r"), (21, 16, "sweep_r"), (25, 16, "leaf_step")],
        f3_stamps=[(14, 14, "tip_l"), (18, 15, "leaf_step"), (24, 15, "tuft_s")],
        f4_stamps=[(16, 11, "crest_w"), (22, 12, "leaf_step"), (14, 14, "tuft_s")],
        f5_stamps=[(17, 11, "leaf_step"), (14, 13, "tuft_s"), (22, 13, "tuft_s")],
        f1_cups=[(23, 18, "shade_cup"), (15, 19, "shade_cup")],
        stepped_crevices=[
            ([(17, 16), (18, 16), (19, 17), (20, 17), (21, 18)], F2),
        ],
    )

    # =========================================================================
    # Peeking interior woody branchlets inside diagonal canopy pockets (4-connected 3px clusters!)
    # =========================================================================
    # Glimpse 1: forked limb peeking inside Bough 4 lower pocket (x=20..22, y=19..21)
    g.pts([(19, 18), (20, 18), (21, 18)], F0)
    g.pts([(20, 19), (21, 19), (20, 20)], B2)
    g.pts([(21, 20), (22, 20), (22, 21)], B1)

    # Glimpse 2: sweeping right limb peeking inside Bough 5 pocket (x=32..35, y=23..25)
    g.pts([(32, 22), (33, 22), (34, 22)], F0)
    g.pts([(32, 23), (33, 23), (33, 24)], B2)
    g.pts([(34, 23), (34, 24), (35, 24)], B1)


def clean_open_selout_and_speckles(g: Grid) -> None:
    """Guarantee open top-left sel-out and zero 1px interior hash-noise speckles."""
    for y in range(1, 24):
        for x in range(2, 42):
            c = g.get(x, y)
            if c in (F0, F1):
                if g.get(x, y - 1) is None and g.get(x - 1, y) is None:
                    below = g.get(x, y + 1)
                    right = g.get(x + 1, y)
                    if below in (F5, F4, F3) or right in (F5, F4, F3):
                        g.set(x, y, F4)

    for _ in range(5):
        changed = False
        for y in range(g.h):
            for x in range(g.w):
                c = g.get(x, y)
                if c is None:
                    continue
                n4 = [g.get(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                if c in n4:
                    continue
                n8 = [
                    g.get(x + dx, y + dy)
                    for dx in (-1, 0, 1)
                    for dy in (-1, 0, 1)
                    if (dx, dy) != (0, 0)
                ]
                is_boundary = any(nb is None for nb in n4)
                if (c not in n8) or (not is_boundary):
                    non_none = [nb for nb in n4 if nb is not None]
                    if non_none:
                        best = max(set(non_none), key=non_none.count)
                        g.set(x, y, best)
                        changed = True
        if not changed:
            break


def assert_zero_interior_holes(g: Grid) -> None:
    """Assert the sprite silhouette has zero accidental trapped transparent pinholes."""
    exterior: set[tuple[int, int]] = set()
    q: deque[tuple[int, int]] = deque()
    for x in range(g.w):
        for y in (0, g.h - 1):
            if g.get(x, y) is None and (x, y) not in exterior:
                exterior.add((x, y))
                q.append((x, y))
    for y in range(g.h):
        for x in (0, g.w - 1):
            if g.get(x, y) is None and (x, y) not in exterior:
                exterior.add((x, y))
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < g.w and 0 <= ny < g.h and g.get(nx, ny) is None and (nx, ny) not in exterior:
                exterior.add((nx, ny))
                q.append((nx, ny))

    holes = [
        (x, y)
        for y in range(g.h)
        for x in range(g.w)
        if g.get(x, y) is None and (x, y) not in exterior
    ]
    assert not holes, f"Found trapped transparent pinholes: {holes}"


def main() -> None:
    palette_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed_hex = {c.lower() for c in palette_data["colors"]}
    assert "#000000" not in allowed_hex

    g = Grid(W, H)
    draw_ground_and_mossy_slate(g)
    draw_leaning_trunk_and_roots(g)
    draw_five_jagged_boughs(g)
    clean_open_selout_and_speckles(g)
    assert_zero_interior_holes(g)

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pix = img.load()
    used_colors: set[str] = set()
    opaque_count = 0

    for y in range(H):
        for x in range(W):
            hx = g.get(x, y)
            if hx is not None:
                low = hx.lower()
                assert low in allowed_hex, f"Illegal color {hx} at ({x},{y})"
                pix[x, y] = hex_to_rgba(low)
                used_colors.add(low)
                opaque_count += 1

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Saved {OUT_PATH} ({W}x{H}, opaque={opaque_count}, unique_colors={len(used_colors)})")


if __name__ == "__main__":
    main()
