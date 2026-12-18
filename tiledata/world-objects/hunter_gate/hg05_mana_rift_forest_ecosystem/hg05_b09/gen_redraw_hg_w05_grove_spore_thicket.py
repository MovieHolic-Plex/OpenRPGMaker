#!/usr/bin/env python3
"""Blank-slate fresh redraw of hg-w05-grove-spore-thicket (96x80 px = 6x5 tiles).

Sculpts a 3/4 hunter_gate mana-rift spore thicket grove exclusively from crisp
stepped 2-5px pixel clusters, polygonal facets, and integer scanlines locked
100% to hunter-gate.json (zero smooth ellipses, zero radial distance blobs).
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
OUT_PNG = (
    REPO_ROOT
    / "tiledata"
    / "world-objects"
    / "hunter_gate"
    / "hg05_mana_rift_forest_ecosystem"
    / "hg05_b09"
    / "pieces"
    / "hg-w05-grove-spore-thicket.png"
)

W, H = 96, 80


# ---------------------------------------------------------------------------
# Cohesive 3-6px stepped leaf-tuft cluster stamps (ZERO internal pinholes,
# zero single-pixel salt-and-pepper speckle; 2-5px tonal planes per tuft!)
# Legend:
#   '.' = outer notch transparency
#   'd' = deep under-tuft crease
#   's' = shaded lower-right leaf plane
#   'm' = mid-tone leaf cluster body (2-4px contiguous)
#   'l' = sunlit upper-left leaf cluster (2-4px contiguous)
#   'h' = top-left catchlight tip (2px contiguous)
# ---------------------------------------------------------------------------
LEAF_CLUSTERS: list[list[str]] = [
    # 0: 6x4 serrated crown wedge (coherent 2-4px tonal blocks)
    [
        ".hh.ll",
        "hllmmm",
        "lmmmss",
        ".ssdd.",
    ],
    # 1: 5x4 swept-left bough tuft
    [
        "hhll.",
        "lllmm",
        ".mmss",
        "..sdd",
    ],
    # 2: 6x5 notched double-tip bough cluster
    [
        ".hl..l",
        "hlllmm",
        "llmmms",
        ".mmssd",
        "..sdd.",
    ],
    # 3: 5x4 compact stepped shelf tuft
    [
        ".hll.",
        "llmmm",
        "mmmss",
        ".sdd.",
    ],
    # 4: 6x4 drooping right-shoulder leaf cluster
    [
        ".llmm.",
        "lmmmss",
        ".mmssd",
        "..ssdd",
    ],
    # 5: 4x4 pointed spear-sprig tuft
    [
        ".hl.",
        "llmm",
        "mmss",
        ".sdd",
    ],
    # 6: 6x4 wide overhanging bough fringe
    [
        "hhll..",
        "lllmmm",
        ".mmmss",
        "..dd.d",
    ],
]


def stamp_leaf_cluster(
    cv: MaterialCanvas,
    x: int,
    y: int,
    variant: int,
    mat: str,
    base_t: int,
    *,
    flip_x: bool = False,
    mana_tip: bool = False,
) -> None:
    """Stamp a cohesive 3-6px jagged leaf tuft with clean 2-4px tonal planes."""
    pat = LEAF_CLUSTERS[variant % len(LEAF_CLUSTERS)]
    n = cv.ramp_len(mat)
    tone_map = {
        "d": max(0, base_t - 2),
        "s": max(1, base_t - 1),
        "m": max(1, min(n - 1, base_t)),
        "l": max(1, min(n - 1, base_t + 1)),
        "h": max(2, min(n - 1, base_t + 2)),
    }
    for dy, row in enumerate(pat):
        chars = row[::-1] if flip_x else row
        for dx, ch in enumerate(chars):
            if ch == ".":
                continue
            px, py = x + dx, y + dy
            if not (0 <= px < cv.w and 0 <= py < cv.h):
                continue
            if mana_tip and ch == "h":
                cv.P(px, py, "teal", min(cv.ramp_len("teal") - 1, base_t + 1))
            else:
                cv.P(px, py, mat, tone_map[ch])


def draw_mossy_rock_slab(
    cv: MaterialCanvas,
    *,
    y_top: int,
    top_spans: list[tuple[int, int]],
    front_h: int,
    seed: int,
    moss_cover: float = 0.65,
) -> None:
    """Sculpt a 3/4 faceted granite boulder slab with 1px bevel, lip, fractures, and moss carpets."""
    n_top = len(top_spans)
    # 1) 3/4 Sunlit planar rock top + crisp 1px front bevel
    for r_idx, (xl, xr) in enumerate(top_spans):
        y = y_top + r_idx
        is_back = r_idx == 0
        is_front_bevel = r_idx == n_top - 1
        for x in range(xl, xr + 1):
            h_val = h32(x // 3, y // 2, seed) % 6
            t = 4 + (1 if h_val == 0 else -1 if h_val == 5 else 0)
            if x < xl + (xr - xl) // 3:
                t = min(6, t + 1)
            elif x > xl + 2 * (xr - xl) // 3:
                t = max(2, t - 1)
            if is_back:
                t = max(2, t - 1)
            if is_front_bevel:
                # Stepped bevel broken by rock facet split
                t = 6 if x < xl + int((xr - xl) * 0.55) else 5
            cv.P(x, y, "stone", max(1, min(6, t)))

    # 2) Faceted vertical 3/4 front rock faces with stepped jagged bottom edge
    base_xl, base_xr = top_spans[-1]
    y_front0 = y_top + n_top
    split1 = base_xl + int((base_xr - base_xl) * 0.38)
    split2 = base_xl + int((base_xr - base_xl) * 0.72)
    for dy in range(front_h):
        y = y_front0 + dy
        inset_l = (1 if dy >= front_h - 2 else 0) + (1 if dy == front_h - 1 else 0)
        inset_r = (1 if dy >= front_h - 2 else 0) + (2 if dy == front_h - 1 else 0)
        xl = base_xl + inset_l
        xr = base_xr - inset_r
        for x in range(xl, xr + 1):
            # Stepped bottom rock contour (middle facet juts 1px lower than corners)
            if dy == front_h - 1 and (x < split1 - 2 or x > split2 + 2):
                continue
            facet = 0 if x < split1 else (1 if x < split2 else 2)
            base_ft = 3 if facet == 0 else (3 if facet == 1 and dy < 3 else 2)
            if facet == 2:
                base_ft = 2 if dy < 3 else 1
            c_hash = h32(x // 3, dy // 2, seed + 19) % 5
            t = base_ft + (1 if c_hash == 0 and facet == 0 else -1 if c_hash == 4 else 0)
            if dy == 0:
                # 1px overhang lip crease directly below front bevel
                t = 2 if facet == 0 else 1
            if x in (split1, split2) and dy > 0:
                t = 1  # vertical rock fracture seam
            elif x == split1 + 1 and 0 < dy < front_h - 1:
                t = min(5, t + 1)
            cv.P(x, y, "stone", max(1, min(5, t)))

    # 3) Cohesive 2-5px moss turf pads draped over top plane and spilling over front bevel
    for r_idx, (xl, xr) in enumerate(top_spans):
        y = y_top + r_idx
        for gx in range(xl + 1, xr - 2, 4):
            mh = h32(gx, r_idx, seed + 43) % 100
            if mh < int(moss_cover * 100):
                mw = 3 + (mh % 2)
                mt = 4 if gx < (xl + xr) // 2 else 3
                if r_idx == 0:
                    mt = max(2, mt - 1)
                for dx in range(mw):
                    if gx + dx <= xr - 1:
                        tone = mt + (1 if dx <= 1 and r_idx > 0 else -1 if dx == mw - 1 else 0)
                        cv.P(gx + dx, y, "moss", max(1, min(5, tone)))
                if r_idx == n_top - 1 and (mh % 2 == 0):
                    cv.P(gx, y + 1, "moss", 4 if gx < (xl + xr) // 2 else 3)
                    cv.P(gx + 1, y + 1, "moss", 3 if gx < (xl + xr) // 2 else 2)
                    if mh % 3 == 0:
                        cv.P(gx + 1, y + 2, "moss", 2)


def draw_gnarled_trunks_and_roots(cv: MaterialCanvas) -> None:
    """Sculpt 3 gnarled mana-rift trunks, exposed branch forks, roots, and branching cyan rift fissures."""
    # --- Tree 1 (Left understory sapling trunk, x=15..22, y=36..64) ---
    for y in range(36, 65):
        dy = y - 36
        shift = -1 if dy < 9 else 0
        flare_l = 2 if dy > 22 else (1 if dy > 18 else 0)
        flare_r = 2 if dy > 23 else (1 if dy > 19 else 0)
        xl = 16 + shift - flare_l
        xr = 21 + shift + flare_r
        for x in range(xl, xr + 1):
            rel = x - xl
            w = max(1, xr - xl)
            ridge = h32(x, y // 4, 101) % 4
            if y < 42:
                t = 1 if rel > w // 2 else 2
            else:
                t = 4 if rel == 1 else (3 if rel <= w // 2 else (2 if rel < w else 1))
                if ridge == 0 and 1 <= rel < w:
                    t = max(1, t - 1)
            cv.P(x, y, "wood", t)

    # --- Tree 2 (Dominant center-left ancient mana-rift trunk, x=30..50, y=29..68) ---
    for y in range(29, 69):
        dy = y - 29
        curve = 0 if dy < 14 else (-1 if dy < 26 else -2)
        flare_l = max(0, (dy - 26) // 2)
        flare_r = max(0, (dy - 25) // 2 + (1 if dy > 33 else 0))
        xl = 34 + curve - flare_l
        xr = 45 + curve + flare_r
        for x in range(xl, xr + 1):
            rel = x - xl
            w = max(1, xr - xl)
            bark_col = (x + (y // 4)) % 4
            if y < 37:
                t = 2 if rel in (1, 2) else 1
                mat = "darkwood" if rel > w // 2 else "wood"
            else:
                mat = "wood"
                if rel == 0:
                    t = 2
                elif rel <= 2:
                    t = 5 if bark_col in (1, 2) else 4
                elif rel <= w // 2:
                    t = 4 if bark_col == 1 else 3
                elif rel <= w - 2:
                    t = 2 if bark_col != 3 else 3
                else:
                    t = 1
            cv.P(x, y, mat, t)

    # Organic diagonal/forking glowing mana-rift bark fissure on Tree 2 (like style-sheet anchor)
    fissure_pts = [
        (38, 36), (38, 37), (39, 38), (39, 39), (40, 40), (40, 41), (41, 42),
        (41, 43), (42, 44), (42, 55), (42, 56), (43, 57), (43, 58), (44, 59),
        (44, 60), (45, 61), (45, 62), (46, 63),
    ]
    for idx, (fx, fy) in enumerate(fissure_pts):
        cv.P(fx - 1, fy, "darkwood", 1)
        cv.P(fx, fy, "glass", 6 if idx % 3 == 1 else 5)
        cv.P(fx + 1, fy, "teal" if idx % 2 == 0 else "blue", 4 if idx % 2 == 0 else 3)

    # --- Tree 3 (Right-side leaning gnarled trunk, x=61..76, y=33..66) ---
    for y in range(33, 67):
        dy = y - 33
        lean = dy // 8
        flare_l = max(0, (dy - 22) // 3)
        flare_r = max(0, (dy - 21) // 2)
        xl = 63 + lean - flare_l
        xr = 71 + lean + flare_r
        for x in range(xl, xr + 1):
            rel = x - xl
            w = max(1, xr - xl)
            ridge = h32(x, y // 4, 203) % 4
            if y < 39:
                t = 1 if rel > 2 else 2
                mat = "darkwood"
            else:
                mat = "wood"
                t = 4 if rel in (1, 2) else (3 if rel <= w // 2 else (2 if rel < w else 1))
                if ridge == 0:
                    t = max(1, t - 1)
            cv.P(x, y, mat, t)

    # Diagonal cyan mana fissure trace on Tree 3 lower bark
    for step, (fx, fy) in enumerate([(67, 40), (68, 41), (68, 42), (69, 43), (70, 56), (70, 57), (71, 58), (72, 59)]):
        cv.P(fx - 1, fy, "darkwood", 1)
        cv.P(fx, fy, "glass", 5 if step % 2 == 0 else 4)

    # Gnarled crawling roots bridging across mossy rock crevices
    root_runs = [
        [(28, 63), (26, 64), (24, 65), (22, 66)],
        [(46, 63), (48, 64), (50, 65), (52, 66), (54, 67)],
        [(61, 62), (59, 63), (57, 64), (55, 65)],
        [(74, 62), (76, 63), (78, 64), (80, 65)],
    ]
    for run in root_runs:
        for px, py in run:
            cv.P(px, py - 1, "wood", 4)
            cv.P(px + 1, py - 1, "wood", 3)
            cv.P(px, py, "wood", 2)
            cv.P(px + 1, py, "darkwood", 1)


def draw_jagged_grove_canopy(cv: MaterialCanvas) -> None:
    """Sculpt a lush, pinhole-free multi-tree canopy out of stepped 3-6px leaf tuft clusters.

    1) Jagged hand-stepped polygonal bough silhouettes provide a solid dark leaf core
       with V-notched outer contours (zero smooth circles/ellipses, zero internal pinholes).
    2) Cohesive 3-6px stepped leaf-tuft clusters build directional bough shelves with
       bold 3D dark creases under overhanging upper boughs.
    """
    # 1) Jagged stepped scanline core for Left Sapling + Main Rift Crown (y=4..38)
    left_main_core: list[tuple[int, int, int]] = [
        # (y, xl, xr) — explicit serrated integer steps with notches
        (4, 30, 38),
        (5, 27, 41),
        (6, 25, 44),
        (7, 22, 46),
        (8, 20, 48),
        (9, 21, 50),
        (10, 19, 51),
        (11, 17, 52),
        (12, 18, 53),
        (13, 16, 54),
        (14, 15, 53),
        (15, 14, 55),
        (16, 15, 55),
        (17, 13, 54),
        (18, 12, 53),
        (19, 10, 52),
        (20, 9, 53),
        (21, 10, 52),
        (22, 8, 51),
        (23, 6, 51),
        (24, 5, 50),
        (25, 4, 50),
        (26, 5, 49),
        (27, 4, 50),
        (28, 6, 49),
        (29, 5, 48),
        (30, 6, 49),
        (31, 7, 48),
        (32, 8, 47),
        (33, 9, 46),
        (34, 8, 45),
        (35, 10, 43),
        (36, 11, 41),
        (37, 12, 23),
        (38, 14, 21),
    ]
    # Jagged stepped scanline core for Right Grove Tree (y=8..39)
    right_tree_core: list[tuple[int, int, int]] = [
        (8, 59, 67),
        (9, 56, 71),
        (10, 55, 74),
        (11, 53, 76),
        (12, 54, 78),
        (13, 52, 80),
        (14, 52, 82),
        (15, 53, 83),
        (16, 52, 85),
        (17, 53, 86),
        (18, 54, 87),
        (19, 53, 88),
        (20, 54, 87),
        (21, 53, 89),
        (22, 54, 90),
        (23, 55, 89),
        (24, 54, 91),
        (25, 55, 90),
        (26, 54, 89),
        (27, 55, 90),
        (28, 54, 91),
        (29, 55, 90),
        (30, 56, 89),
        (31, 55, 88),
        (32, 56, 89),
        (33, 57, 87),
        (34, 58, 86),
        (35, 59, 85),
        (36, 61, 83),
        (37, 63, 81),
        (38, 72, 79),
    ]

    for y, xl, xr in left_main_core:
        for x in range(xl, xr + 1):
            # Cluster-grained deep under-foliage bed (tones 1..2, zero flat blocks)
            cl = h32(x // 4, y // 3, 17) % 4
            t = 2 if (x < (xl + xr) // 2 and cl != 0) else (1 if cl != 3 else 2)
            if y >= 33 or x >= xr - 3:
                t = 1
            cv.P(x, y, "foliage", t)

    for y, xl, xr in right_tree_core:
        for x in range(xl, xr + 1):
            cl = h32(x // 4, y // 3, 31) % 4
            t = 2 if (x < (xl + xr) // 2 and cl != 0) else 1
            if y >= 33 or x >= xr - 4:
                t = 1
            cv.P(x, y, "foliage", t)

    # Carve a natural sky notch between Main Tree and Right Tree (x=48..57, y=28..36)
    sky_notch = [
        (29, 51, 53),
        (30, 50, 54),
        (31, 49, 55),
        (32, 48, 56),
        (33, 47, 56),
        (34, 47, 57),
        (35, 46, 58),
        (36, 46, 59),
    ]
    for ny, nxl, nxr in sky_notch:
        for nx in range(nxl, nxr + 1):
            cv.P(nx, ny, None)

    # Ragged hanging under-canopy leaf tufts so lower bough edges drape naturally over trunks
    under_fringes = [
        (9, 35, 5, 1, False), (15, 36, 5, 1, True), (25, 34, 3, 2, False),
        (31, 35, 4, 1, False), (38, 35, 5, 1, True), (42, 34, 5, 1, False),
        (59, 34, 5, 1, False), (64, 35, 3, 1, True), (70, 35, 4, 1, False),
        (77, 35, 5, 1, True), (82, 33, 5, 1, False),
    ]
    for fx, fy, fvar, fbt, fflp in under_fringes:
        stamp_leaf_cluster(cv, fx, fy, fvar, "foliage", fbt, flip_x=fflp)

    # 2) Stamp mid-layer & lower-bough 3-6px leaf tuft shelves
    lower_and_mid_boughs = [
        # Left sapling lower bough tufts (x=3..24, y=22..35)
        (4, 24, 1, 4, False, True), (9, 23, 0, 4, False, False), (15, 24, 3, 3, False, False),
        (5, 28, 3, 3, False, False), (10, 28, 2, 3, False, False), (16, 29, 4, 2, False, False),
        (7, 32, 6, 2, False, False), (13, 33, 4, 2, True, False), (18, 33, 4, 1, False, False),

        # Main tree wide lower bough tier (x=15..48, y=20..33)
        (14, 19, 1, 4, False, True), (19, 18, 0, 4, False, False), (25, 19, 2, 4, False, False),
        (31, 20, 3, 3, False, False), (36, 20, 0, 3, True, False), (42, 21, 4, 2, False, False),
        (18, 24, 3, 4, False, False), (23, 24, 0, 3, False, False), (29, 25, 2, 3, False, False),
        (35, 25, 4, 2, False, False), (41, 26, 4, 2, True, False), (45, 26, 5, 1, False, False),
        (23, 29, 6, 2, False, False), (29, 30, 3, 2, False, False), (35, 30, 4, 2, True, False),
        (40, 30, 4, 1, False, False),

        # Right tree lower bough tier (x=54..89, y=21..35)
        (55, 22, 1, 4, False, True), (60, 21, 0, 4, False, False), (66, 22, 2, 3, False, False),
        (72, 23, 3, 3, False, False), (78, 23, 4, 2, False, False), (83, 24, 4, 2, True, False),
        (57, 27, 3, 3, False, False), (62, 27, 0, 3, False, False), (68, 28, 4, 2, False, False),
        (74, 28, 2, 2, True, False), (80, 29, 4, 1, False, False), (85, 28, 5, 1, True, False),
        (60, 32, 6, 2, False, False), (66, 32, 4, 2, False, False), (72, 33, 4, 1, True, False),
        (78, 32, 4, 1, False, False),
    ]
    for tx, ty, var, bt, flp, mana in lower_and_mid_boughs:
        stamp_leaf_cluster(cv, tx, ty, var, "foliage", bt, flip_x=flp, mana_tip=mana)

    # 3) Deep dark under-bough separation creases (2px stepped shadow shelves like keyaki & maple anchors!)
    bough_creases = [
        # Main tree mid-crown overhang shadow shelf
        [(17, 17, 4), (21, 18, 6), (27, 19, 7), (34, 19, 6), (40, 18, 6), (46, 19, 4)],
        # Left sapling separation crease under main bough
        [(13, 23, 4), (17, 25, 5), (21, 27, 4)],
        # Seam pocket separating Main Crown and Right Tree Crown
        [(49, 14, 3), (50, 16, 4), (51, 18, 4), (51, 20, 4), (50, 22, 4), (49, 24, 4)],
        # Right tree mid-crown overhang shadow shelf
        [(56, 20, 5), (61, 21, 6), (67, 22, 6), (73, 22, 6), (79, 23, 5)],
    ]
    for crease in bough_creases:
        for cx, cy, cw in crease:
            for dx in range(cw):
                cv.P(cx + dx, cy, "foliage", 0 if 0 < dx < cw - 1 else 1)
                if dx % 2 == 0:
                    cv.P(cx + dx, cy + 1, "foliage", 1)

    # Glimpses of dark gnarled wood fork inside deep bough crevices
    cv.R(23, 28, 3, 2, "wood", 2)
    cv.P(23, 28, "wood", 3)
    cv.R(50, 22, 3, 2, "darkwood", 2)
    cv.R(70, 23, 3, 2, "darkwood", 1)

    # 4) Upper sun-catching crown bough tiers (bold 3-6px stepped tufts with top-left emerald & mana-teal catchlights)
    upper_crown_tufts = [
        # Main tree apex & upper sunlit crown (x=15..48, y=2..17)
        (28, 3, 1, 5, False, True), (33, 3, 0, 5, False, True), (39, 5, 3, 4, False, False),
        (21, 6, 1, 5, False, True), (26, 6, 0, 5, False, False), (32, 7, 2, 4, False, True),
        (38, 8, 3, 3, False, False), (43, 9, 4, 3, False, False),
        (16, 11, 1, 5, False, True), (21, 11, 0, 5, False, True), (27, 11, 3, 4, False, False),
        (33, 12, 2, 4, False, False), (39, 12, 4, 3, False, False), (45, 13, 4, 2, True, False),
        (19, 14, 3, 4, False, False), (25, 14, 0, 4, False, False), (31, 15, 3, 3, False, False),
        (37, 15, 4, 2, True, False),

        # Right tree sunlit upper crown (x=53..84, y=7..20)
        (57, 7, 1, 5, False, True), (62, 7, 0, 5, False, True), (68, 9, 3, 4, False, False),
        (73, 11, 4, 3, False, False),
        (53, 11, 1, 4, False, True), (58, 11, 0, 5, False, False), (64, 12, 2, 4, False, False),
        (70, 13, 3, 3, False, False), (76, 14, 4, 2, False, False), (81, 16, 4, 2, True, False),
        (56, 15, 3, 4, False, False), (62, 16, 0, 3, False, False), (68, 17, 4, 3, False, False),
        (74, 18, 4, 2, True, False), (80, 19, 5, 1, False, False),
    ]
    for tx, ty, var, bt, flp, mana in upper_crown_tufts:
        stamp_leaf_cluster(cv, tx, ty, var, "foliage", bt, flip_x=flp, mana_tip=mana)


def draw_mana_crystal_cluster(
    cv: MaterialCanvas,
    cx: int,
    by: int,
    shards: list[tuple[int, int, int, int]],
) -> None:
    """Sculpt faceted hexagonal 3/4 mana crystal prisms (dx, w, h, tilt)."""
    for dx, sw, sh, tilt in shards:
        x0 = cx + dx
        for row in range(sh):
            y = by - row
            top_rem = (sh - 1) - row
            taper = max(0, 2 - top_rem)
            sx = x0 + (row * tilt) // max(1, sh) + (1 if taper >= 2 and sw >= 4 else 0)
            cur_w = max(1, sw - taper)
            for i in range(cur_w):
                px = sx + i
                if top_rem == 0:
                    cv.P(px, y, "coolwhite", 5)
                elif top_rem == 1:
                    cv.P(px, y, "glass", 6 if i == 0 else 5)
                else:
                    if i == 0:
                        cv.P(px, y, "glass", 6 if row > sh // 2 else 5)
                    elif i < (cur_w + 1) // 2:
                        cv.P(px, y, "glass", 4 if (row + i) % 3 != 0 else 5)
                    elif i < cur_w - 1:
                        cv.P(px, y, "blue", 3)
                    else:
                        cv.P(px, y, "blue", 2 if row > 2 else 1)


def draw_faceted_sapphire_mushroom(
    cv: MaterialCanvas,
    *,
    cap_y: int,
    cap_spans: list[tuple[int, int]],
    gill_spans: list[tuple[int, int]],
    stalk_rows: list[tuple[int, int]],
    stalk_y0: int,
    spots: list[tuple[int, int, str]],
    has_skirt: bool = True,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 foreshortened polygonal/faceted sapphire mushroom.

    Includes:
      1) Curved 3D shaded stalk with vertical fiber clusters & optional spore skirt
      2) Visible dark gill underside cavity with radiating 1px gill lamellae
      3) Stepped polygonal/faceted 3/4 cap (flat plateau, angled side facets, scalloped polygonal rim)
      4) Multi-pixel foreshortened bioluminescent spotted clusters
    """
    # 1) Curved 3D stalk
    n_stalk = len(stalk_rows)
    skirt_row = n_stalk // 3 if has_skirt else -99
    for idx, (xl, xr) in enumerate(stalk_rows):
        y = stalk_y0 + idx
        w = max(1, xr - xl + 1)
        under_gill_cast = idx <= 2
        for x in range(xl, xr + 1):
            rel = x - xl
            grain = h32(x, idx // 2, seed + 31) % 5
            if under_gill_cast:
                if rel <= 1:
                    mat, t = "tile", 3
                elif rel < w - 1:
                    mat, t = "tile", 2
                else:
                    mat, t = "tile", 1
            else:
                if rel == 0:
                    mat, t = "tile", 4
                elif rel <= max(1, w // 3):
                    mat, t = "coolwhite", (5 if grain != 0 else 4)
                elif rel <= (2 * w) // 3:
                    mat, t = "coolwhite", (3 if grain != 4 else 4)
                elif rel < w - 1:
                    mat, t = "tile", (3 if grain != 0 else 2)
                else:
                    mat, t = "tile", 1
                if idx >= n_stalk - 2:
                    mat, t = "tile", max(1, t - 2)
            cv.P(x, y, mat, t)

        if idx == skirt_row:
            for sx in range(xl - 1, xr + 2):
                rel = sx - (xl - 1)
                cv.P(sx, y, "coolwhite" if rel < (w + 2) // 2 else "tile", 4 if rel < (w + 2) // 2 else 3)
                if (sx + seed) % 2 == 0:
                    cv.P(sx, y + 1, "tile", 2 if rel >= (w + 2) // 2 else 4)

    # 2) Visible 3/4 Dark Gill Underside Cavity (radiating lamellae ribs)
    gill_y0 = cap_y + len(cap_spans) - 1
    for g_idx, (xl, xr) in enumerate(gill_spans):
        y = gill_y0 + g_idx
        mid_x = (xl + xr) // 2
        for x in range(xl, xr + 1):
            is_outer = (x <= xl + 1) or (x >= xr - 1) or (g_idx == len(gill_spans) - 1)
            dist_from_mid = x - mid_x
            rib = ((dist_from_mid + (g_idx if dist_from_mid < 0 else -g_idx)) % 3 == 0)
            if is_outer:
                cv.P(x, y, "navy", 1 if x > mid_x else 2)
            elif rib:
                cv.P(x, y, "blue" if x < mid_x else "tile", 2)
            else:
                cv.P(x, y, "navy", 0 if x >= mid_x else 1)

    # 3) Foreshortened 3/4 Stepped Polygonal/Faceted Cap
    n_cap = len(cap_spans)
    plateau_end = max(2, int(n_cap * 0.44))
    for r_idx, (xl, xr) in enumerate(cap_spans):
        y = cap_y + r_idx
        w = max(1, xr - xl + 1)
        f1 = xl + max(2, int(w * 0.24))
        f2 = xl + max(4, int(w * 0.54))
        f3 = xl + max(6, int(w * 0.79))
        is_front_rim = r_idx == n_cap - 1
        is_bevel_row = r_idx == n_cap - 2
        for x in range(xl, xr + 1):
            # Polygonal facet step on front rim: center-left facet dips 1px lower than side facets
            if is_front_rim and w >= 14 and (x < xl + 2 or x > xr - 2):
                continue
            c_var = h32(x // 3, r_idx // 2, seed + 77) % 5
            if r_idx <= 1:
                if x < f2:
                    mat, t = "blue", (5 if x < f1 and r_idx == 1 else 4)
                elif x < f3:
                    mat, t = "blue", 3
                else:
                    mat, t = "navy", 2
            elif r_idx <= plateau_end:
                if x < f1:
                    mat, t = "glass", (5 if c_var != 0 else 6)
                elif x < f2:
                    mat, t = "blue", (5 if c_var in (0, 1) else 4)
                elif x < f3:
                    mat, t = "blue", (3 if c_var != 4 else 4)
                else:
                    mat, t = "navy", (3 if c_var == 0 else 2)
            elif is_bevel_row:
                if x < f1:
                    mat, t = "glass", 6
                elif x < f2:
                    mat, t = "blue", 5
                elif x < f3:
                    mat, t = "blue", 4
                else:
                    mat, t = "blue", 2
            elif is_front_rim:
                if x < f1:
                    mat, t = "blue", 4
                elif x < f2:
                    mat, t = "blue", 3
                elif x < f3:
                    mat, t = "blue", 2
                else:
                    mat, t = "navy", 1
            else:
                if x < f1:
                    mat, t = "blue", (4 if c_var != 0 else 5)
                elif x < f2:
                    mat, t = "blue", (4 if r_idx < n_cap - 3 else 3)
                elif x < f3:
                    mat, t = "blue", (3 if c_var == 0 else 2)
                else:
                    mat, t = "navy", (2 if x < xr - 1 else 1)

            # Crisp 1px polygonal facet ridge lines
            if x == f1 and 1 < r_idx < n_cap - 1:
                mat, t = "glass", 5
            elif x == f2 and 1 < r_idx < n_cap - 1:
                mat, t = "blue", 4 if r_idx <= plateau_end else 3
            elif x == f3 and 1 < r_idx < n_cap - 1:
                mat, t = "navy", 2

            cv.P(x, y, mat, t)

    # 4) Textured Bioluminescent Spotted Clusters
    spot_shapes: dict[str, list[tuple[int, int, str, int]]] = {
        "lg": [
            (0, 0, "coolwhite", 5), (1, 0, "coolwhite", 5), (2, 0, "glass", 6),
            (0, 1, "glass", 6), (1, 1, "glass", 5), (2, 1, "glass", 4),
        ],
        "md": [
            (0, 0, "coolwhite", 5), (1, 0, "glass", 6),
            (0, 1, "glass", 5), (1, 1, "glass", 4),
        ],
        "flat": [
            (0, 0, "coolwhite", 5), (1, 0, "glass", 6), (2, 0, "glass", 5),
        ],
        "rt": [
            (0, 0, "glass", 5), (1, 0, "glass", 4),
            (0, 1, "blue", 4), (1, 1, "blue", 3),
        ],
    }
    for sx, sy, kind in spots:
        for dx, dy, smat, st in spot_shapes[kind]:
            if cv.on(sx + dx, sy + dy):
                cv.P(sx + dx, sy + dy, smat, st)


def apply_directional_selout(cv: MaterialCanvas) -> None:
    """Apply open top-left material-tinted sel-out & crisp grounded bottom-right contour."""
    snap_m = [row[:] for row in cv.m_grid]
    snap_t = [row[:] for row in cv.t_grid]
    for y in range(cv.h):
        for x in range(cv.w):
            m_idx = snap_m[y][x]
            if m_idx < 0:
                continue
            mat = cv.mats[m_idx]
            if mat == "ink":
                continue
            cur_t = snap_t[y][x]
            n = cv.nt[m_idx]

            up = y == 0 or snap_m[y - 1][x] < 0
            dn = y == cv.h - 1 or snap_m[y + 1][x] < 0
            lf = x == 0 or snap_m[y][x - 1] < 0
            rt = x == cv.w - 1 or snap_m[y][x + 1] < 0
            if not (up or dn or lf or rt):
                continue

            if dn or (rt and not up):
                target_t = 0 if dn and y >= 70 else (1 if n >= 6 else 0)
                cv.P(x, y, mat, min(cur_t, target_t))
            elif up or lf:
                open_floor = 2 if n >= 6 else 1
                open_ceil = 3 if n >= 7 else 2
                cv.P(x, y, mat, max(open_floor, min(cur_t, open_ceil)))


def draw_contour_grounded_shadow(cv: MaterialCanvas) -> None:
    """Paint a 2px opaque grounded contact shadow following the staggered rock/root base contour."""
    # For each column in the base footprint, drop a crisp 2px opaque shadow below the lowest base pixel
    snap_m = [row[:] for row in cv.m_grid]
    for x in range(6, 91):
        max_y = -1
        for y in range(58, cv.h - 2):
            if snap_m[y][x] >= 0:
                max_y = y
        if max_y >= 68:
            if max_y + 1 < cv.h and snap_m[max_y + 1][x] < 0:
                cv.P(x, max_y + 1, "ink", 1 if x < 24 else 0)
            if max_y + 2 < cv.h and 8 <= x <= 88 and snap_m[max_y + 2][x] < 0:
                cv.P(x, max_y + 2, "ink", 0)


def build_sprite() -> MaterialCanvas:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cv = MaterialCanvas(W, H, ramps)

    # 1) Back-layer mossy granite ledges & forest floor bed (y=57..72)
    draw_mossy_rock_slab(
        cv,
        y_top=58,
        top_spans=[
            (13, 49),
            (11, 51),
            (10, 52),
            (11, 51),
        ],
        front_h=6,
        seed=11,
        moss_cover=0.72,
    )
    draw_mossy_rock_slab(
        cv,
        y_top=57,
        top_spans=[
            (51, 84),
            (49, 86),
            (48, 87),
            (49, 86),
        ],
        front_h=7,
        seed=29,
        moss_cover=0.68,
    )

    # 2) Gnarled mana-rift tree trunks, exposed branch forks, glowing rift veins, and roots
    draw_gnarled_trunks_and_roots(cv)

    # 3) Multi-tree jagged 3-6px leaf-tuft canopy (zero pinholes, zero smooth ovals / radial blobs)
    draw_jagged_grove_canopy(cv)

    # 4) Staggered 3/4 Foreground Mossy Granite Rock Slabs (organic staggered depths, zero holes!)
    # Left mossy boulder outcrop (y=63..73)
    draw_mossy_rock_slab(
        cv,
        y_top=63,
        top_spans=[
            (7, 25),
            (6, 27),
            (5, 28),
            (6, 27),
        ],
        front_h=7,
        seed=47,
        moss_cover=0.75,
    )
    # Center-left recessed mossy flagstone ledge beneath hero mushroom (y=66..75, bridges x=24..46 seamlessly)
    draw_mossy_rock_slab(
        cv,
        y_top=66,
        top_spans=[
            (25, 45),
            (24, 46),
            (24, 47),
            (25, 46),
        ],
        front_h=6,
        seed=53,
        moss_cover=0.68,
    )
    # Center-right mossy boulder slab (y=64..74)
    draw_mossy_rock_slab(
        cv,
        y_top=64,
        top_spans=[
            (45, 69),
            (44, 71),
            (43, 72),
            (44, 71),
        ],
        front_h=7,
        seed=61,
        moss_cover=0.70,
    )
    # Far-right slightly higher mossy rock shelf (y=62..72)
    draw_mossy_rock_slab(
        cv,
        y_top=62,
        top_spans=[
            (71, 89),
            (70, 91),
            (69, 91),
            (70, 90),
        ],
        front_h=7,
        seed=83,
        moss_cover=0.64,
    )

    # Stepped 3/4 bracket shelf fungi clinging cleanly to tree trunks
    shelf_specs = [
        (33, 39, 6),
        (14, 46, 5),
        (71, 45, 6),
    ]
    for sx, sy, sw in shelf_specs:
        cv.HL(sx + 1, sy, sw - 2, "glass", 5)
        cv.HL(sx, sy + 1, sw, "blue", 4)
        cv.HL(sx + 1, sy + 2, sw - 1, "navy", 1)

    # Faceted sapphire/cyan mana crystal prisms jutting from root/rock crevices
    draw_mana_crystal_cluster(
        cv,
        cx=51,
        by=66,
        shards=[(-3, 3, 8, -2), (0, 4, 11, 0), (4, 3, 7, 2)],
    )
    draw_mana_crystal_cluster(
        cv,
        cx=24,
        by=65,
        shards=[(-2, 3, 7, -2), (1, 3, 9, 1)],
    )

    # 5) Giant & Companion 3/4 Faceted Sapphire Spore Mushrooms
    # (A) Mid-Right Tall Leaning Sapphire Mushroom (x=54..78, y=40..70)
    draw_faceted_sapphire_mushroom(
        cv,
        cap_y=40,
        cap_spans=[
            (60, 71),
            (57, 74),
            (55, 76),
            (54, 77),
            (54, 78),
            (54, 78),
            (55, 77),
            (56, 76),
            (57, 75),
        ],
        gill_spans=[
            (57, 75),
            (59, 73),
            (61, 71),
        ],
        stalk_y0=50,
        stalk_rows=[
            (63, 68),
            (63, 68),
            (64, 69),
            (64, 69),
            (64, 70),
            (65, 70),
            (65, 70),
            (64, 70),
            (64, 70),
            (63, 70),
            (63, 71),
            (62, 71),
            (62, 72),
            (62, 72),
        ],
        spots=[
            (58, 42, "lg"),
            (65, 41, "flat"),
            (62, 45, "md"),
            (70, 44, "rt"),
            (56, 45, "md"),
        ],
        has_skirt=True,
        seed=301,
    )

    # (B) Hero Giant Foreground Sapphire Spore-Cap (x=20..48, y=43..73)
    draw_faceted_sapphire_mushroom(
        cv,
        cap_y=43,
        cap_spans=[
            (28, 40),
            (25, 43),
            (22, 46),
            (21, 47),
            (20, 48),
            (20, 48),
            (20, 48),
            (21, 47),
            (22, 46),
            (23, 45),
        ],
        gill_spans=[
            (22, 46),
            (24, 44),
            (26, 42),
            (29, 39),
        ],
        stalk_y0=55,
        stalk_rows=[
            (31, 37),
            (31, 37),
            (31, 37),
            (30, 36),
            (30, 36),
            (30, 36),
            (30, 37),
            (30, 37),
            (31, 38),
            (31, 38),
            (31, 39),
            (30, 39),
            (30, 40),
            (29, 40),
            (29, 41),
            (28, 41),
            (28, 42),
            (29, 41),
        ],
        spots=[
            (24, 45, "lg"),
            (32, 44, "flat"),
            (29, 47, "lg"),
            (22, 48, "md"),
            (37, 46, "md"),
            (42, 47, "rt"),
            (35, 50, "rt"),
        ],
        has_skirt=True,
        seed=409,
    )

    # (C) Front-Right Medium Companion Sapphire Mushroom (x=70..87, y=52..71)
    draw_faceted_sapphire_mushroom(
        cv,
        cap_y=52,
        cap_spans=[
            (74, 82),
            (72, 84),
            (71, 86),
            (70, 87),
            (70, 87),
            (71, 86),
            (72, 85),
        ],
        gill_spans=[
            (72, 85),
            (74, 83),
        ],
        stalk_y0=59,
        stalk_rows=[
            (76, 80),
            (76, 80),
            (77, 81),
            (77, 81),
            (77, 82),
            (76, 82),
            (76, 82),
            (75, 82),
            (75, 83),
            (75, 83),
            (76, 82),
        ],
        spots=[
            (73, 54, "md"),
            (78, 53, "flat"),
            (81, 55, "rt"),
        ],
        has_skirt=False,
        seed=517,
    )

    # (D) Left Foreground Angled Juvenile Sapphire Mushroom (x=7..23, y=51..70)
    draw_faceted_sapphire_mushroom(
        cv,
        cap_y=51,
        cap_spans=[
            (11, 18),
            (9, 20),
            (8, 22),
            (7, 23),
            (7, 23),
            (8, 22),
            (9, 21),
        ],
        gill_spans=[
            (9, 21),
            (11, 19),
        ],
        stalk_y0=58,
        stalk_rows=[
            (13, 17),
            (13, 17),
            (12, 16),
            (12, 16),
            (12, 17),
            (13, 17),
            (13, 18),
            (13, 18),
            (12, 19),
            (12, 19),
        ],
        spots=[
            (10, 53, "md"),
            (15, 52, "flat"),
            (17, 54, "rt"),
        ],
        has_skirt=False,
        seed=623,
    )

    # (E) Juvenile Spore Sprout nestled beside hero mushroom base (x=42..50, y=62..72)
    draw_faceted_sapphire_mushroom(
        cv,
        cap_y=62,
        cap_spans=[
            (44, 48),
            (43, 49),
            (42, 50),
            (43, 49),
        ],
        gill_spans=[
            (43, 49),
        ],
        stalk_y0=66,
        stalk_rows=[
            (45, 47),
            (45, 47),
            (45, 48),
            (44, 48),
            (44, 48),
            (45, 48),
        ],
        spots=[
            (44, 63, "md"),
        ],
        has_skirt=False,
        seed=733,
    )

    # Foreground fern/moss clusters & glowing 2x2 spore buds anchoring mushroom bases
    fern_clusters = [
        (9, 68), (19, 68), (27, 72), (40, 72), (55, 70), (63, 70), (73, 69), (83, 69),
    ]
    for fx, fy in fern_clusters:
        cv.P(fx, fy - 1, "foliage", 5)
        cv.P(fx - 1, fy, "foliage", 4)
        cv.P(fx, fy, "foliage", 3)
        cv.P(fx + 1, fy, "foliage", 2)
        cv.P(fx + 2, fy - 1, "foliage", 4)
        cv.P(fx + 2, fy, "foliage", 1)

    spore_buds = [(17, 66), (38, 70), (58, 67), (68, 68), (85, 66)]
    for bx, by in spore_buds:
        cv.P(bx, by, "coolwhite", 5)
        cv.P(bx + 1, by, "glass", 5)
        cv.P(bx, by + 1, "blue", 3)
        cv.P(bx + 1, by + 1, "navy", 1)

    # 6) Open top-left directional material sel-out
    apply_directional_selout(cv)

    # 7) Grounded 2px opaque contour-hugging contact shadow
    draw_contour_grounded_shadow(cv)

    return cv


def main() -> None:
    cv = build_sprite()
    cv.save(OUT_PNG)
    print(f"Saved {OUT_PNG} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
