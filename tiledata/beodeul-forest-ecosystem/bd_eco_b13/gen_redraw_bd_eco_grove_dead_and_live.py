#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw for bd-eco-grove-dead-and-live (80x64 px = 5x4 tiles).

Sculpts an 80x64 Beodeul forest regeneration copse:
- Foreground chunky angled 3/4 mossy hollow nurse log (y=39..59) with shattered dead
  snag limb, elliptical 3/4 hollow wood cut face, lush moss ridge, nurse seedling,
  amber polypore shelf fungi brackets, and 2px grounded contact shadow.
- 3 vigorous young broadleaf trees at staggered Y depths & asymmetric triad heights
  (apexes y=02, y=10, y=18), with crowns sculpted 100% from overlapping jagged
  stepped 2-5px Keyaki/Oak leaf-tuft lobes (zero smooth ellipses/blobs/radial
  gradients) over cylindrical 45-deg top-left shaded forked stems and splayed 3/4 roots.
- 100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

W, H = 80, 64

# Locked 24-color Beodeul oak ecosystem palette
PAL = {
    # Foliage & moss ramp (darkest -> brightest)
    "F0": (0x07, 0x1D, 0x1B, 255),  # #071d1b deepest 1-2px overhang crease & 2px foot shadow
    "F1": (0x13, 0x31, 0x20, 255),  # #133120 deep forest crevice / bottom-right shade
    "F2": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool deep green lower-right tuft plane
    "F3": (0x36, 0x63, 0x24, 255),  # #366324 rich forest green core tuft plane
    "F4": (0x58, 0x79, 0x37, 255),  # #587937 warm olive upper-mid bevel & open sel-out
    "F5": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit top-left leaf-tuft cap
    # Bark & deadwood ramp
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 deepest bark contour / hollow void
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right bark / furrow / inner wall
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e warm mid-brown bark core
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge
    # Mossy slate stone ramp
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 dark slate shadow
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 shaded slate face
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 mid stone top
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 mossy lit stone bevel
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be pale dry wood / lichen highlight
    # Fungi / warm heartwood accents
    "M0": (0x8C, 0x2A, 0x24, 255),  # #8c2a24 deep rust under-gill
    "M1": (0xA2, 0x5A, 0x30, 255),  # #a25a30 terracotta shelf fungus mid
    "M2": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c golden amber fungus top / cut sapwood
    "M3": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 pale cream fungus rim highlight
}

TRANSPARENT = (0, 0, 0, 0)


class GridCanvas:
    def __init__(self, w: int = W, h: int = H) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def put(self, x: int, y: int, key: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = PAL[key]

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hspan(self, y: int, x0: int, x1: int, key: str) -> None:
        if y < 0 or y >= self.h:
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        col = PAL[key]
        row = self.px[y]
        for x in range(xa, xb + 1):
            row[x] = col

    def stamp_rows(self, ox: int, oy: int, rows: list[str], legend: dict[str, str]) -> None:
        """Stamp an explicit pixel-cluster glyph where '.' or ' ' is transparent."""
        for dy, line in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line):
                if ch in (".", " "):
                    continue
                key = legend.get(ch)
                if key is not None:
                    self.put(ox + dx, y, key)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        return im


def paint_serrated_lobe(
    cv: GridCanvas,
    y_top: int,
    row_spans: list[tuple[int, int]],
    col_steps: list[tuple[int, int]],
    *,
    tone_shift: float = 0.0,
    cast_crevice: bool = True,
    shaded_tier: bool = False,
    dimples: list[tuple[int, int, int]] | None = None,
) -> None:
    """Sculpt a volumetric 3/4 jagged leaf-tuft lobe matching Beodeul 8.9 craft anchors.

    - Outer silhouette comes strictly from explicit stepped/serrated `row_spans` (2-5px leaf notches).
    - Internal shading uses chunky 3-5px tall stepped 45-deg top-left planes (`F5 -> F4 -> F3 -> F2`),
      keeping `F1` and `F0` strictly as a crisp 1-2px bottom-right overhang & inter-lobe crease
      (never filling half the crown with pitch-black voids!).
    """
    nrows = len(row_spans)
    if nrows == 0:
        return
    min_x = min(x0 for x0, _ in row_spans)
    max_x = max(x1 for _, x1 in row_spans)
    width = max(1, max_x - min_x + 1)

    # Partition X into 3-5px wide discrete leaf-tuft columns with stepped vertical offsets
    x_tuft_off: dict[int, float] = {}
    x_col_idx: dict[int, int] = {}
    cx = min_x
    idx = 0
    while cx <= max_x:
        cw, coff = col_steps[idx % len(col_steps)]
        for dx in range(cw):
            if cx + dx <= max_x:
                x_tuft_off[cx + dx] = float(coff)
                x_col_idx[cx + dx] = idx
        cx += cw
        idx += 1
    max_col_idx = max(1, idx - 1)

    mask: set[tuple[int, int]] = set()
    for ry, (x0, x1) in enumerate(row_spans):
        y = y_top + ry
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    # Cast soft graduated 1px inter-lobe crease onto rear foliage (F2 left -> F1 mid -> F0 right pocket)
    # Prevents harsh full-width black collars under upper lobes while keeping crisp 3D lobe separation!
    if cast_crevice:
        foliage_set = {PAL[k] for k in ("F5", "F4", "F3", "F2", "F1")}
        for (x, y) in mask:
            rel_x = (x - min_x) / max(1.0, width - 1.0)
            if (x, y + 1) not in mask and cv.get(x, y + 1) in foliage_set:
                if rel_x < 0.34:
                    crease_k = "F2"
                elif rel_x < 0.68:
                    crease_k = "F1"
                else:
                    crease_k = "F0"
                cv.put(x, y + 1, crease_k)
            if (x + 1, y) not in mask and cv.get(x + 1, y) in foliage_set:
                cv.put(x + 1, y, "F1" if rel_x < 0.65 else "F0")
            if (x + 1, y + 1) not in mask and cv.get(x + 1, y + 1) in foliage_set and rel_x >= 0.55:
                cv.put(x + 1, y + 1, "F0")

    # Fill chunky stepped 45-deg top-left planes with interlocking 2-4px horizontal leaf-tuft fingers
    jag_pattern = (0.0, 0.05, -0.04, -0.04, 0.04, 0.04, -0.03, 0.03)
    for ry, (x0, x1) in enumerate(row_spans):
        y = y_top + ry
        yn = ry / max(1.0, nrows - 1.0)
        row_jag = jag_pattern[ry % len(jag_pattern)]
        for x in range(x0, x1 + 1):
            cn = x_col_idx.get(x, 0) / float(max_col_idx)
            toff = x_tuft_off.get(x, 0.0) * 0.065
            # Interlocking 45-deg top-left stepped plane coordinate
            s = (0.64 * yn) + (0.38 * cn) + toff + row_jag - tone_shift

            if shaded_tier:
                if s < 0.24:
                    key = "F4"
                elif s < 0.56:
                    key = "F3"
                elif s < 0.82:
                    key = "F2"
                elif s < 0.95:
                    key = "F1"
                else:
                    key = "F0"
            else:
                if s < 0.35:
                    key = "F5"
                elif s < 0.58:
                    key = "F4"
                elif s < 0.80:
                    key = "F3"
                elif s < 0.94:
                    key = "F2"
                else:
                    key = "F1"
            cv.put(x, y, key)

    # Add intentional 2-3px horizontal leaf-dimple accents inside large F5 sunlit caps (like duo-overlap!)
    if dimples:
        for dx, dy, dw in dimples:
            py = y_top + dy
            for k in range(dw):
                px = min_x + dx + k
                if (px, py) in mask and cv.get(px, py) == PAL["F5"]:
                    cv.put(px, py, "F4")

    # Open top-left sel-out & graduated bottom-right overhang lip (F0 strictly on true outer-bottom / right overhang!)
    for ry, (x0, x1) in enumerate(row_spans):
        y = y_top + ry
        rel_y = ry / max(1.0, nrows - 1.0)
        for x in range(x0, x1 + 1):
            rel_x = (x - min_x) / max(1.0, width - 1.0)
            up_out = (x, y - 1) not in mask
            dn_out = (x, y + 1) not in mask
            lf_out = (x - 1, y) not in mask
            rt_out = (x + 1, y) not in mask
            if not (up_out or dn_out or lf_out or rt_out):
                continue

            # Bottom edge of lobe: if overhanging empty air/trunk -> dark F0/F1; if resting on foliage -> F2/F1/F0
            below_empty = cv.get(x, y + 1) in (TRANSPARENT, PAL["B0"], PAL["B1"], PAL["B2"], PAL["B3"])
            if dn_out and rel_y >= 0.68:
                if below_empty:
                    cv.put(x, y, "F0" if (rel_x >= 0.30 or rel_y >= 0.85) else "F1")
                else:
                    if rel_x >= 0.64:
                        cv.put(x, y, "F0" if rel_y >= 0.88 else "F1")
                    elif rel_x >= 0.30:
                        cv.put(x, y, "F2" if rel_y < 0.86 else "F1")
                    else:
                        cv.put(x, y, "F3" if not shaded_tier else "F2")
            elif rt_out and not up_out:
                right_empty = cv.get(x + 1, y) == TRANSPARENT
                if rel_y >= 0.62:
                    cv.put(x, y, "F0" if (rel_y >= 0.82 and right_empty) else "F1")
                elif rel_y >= 0.28:
                    cv.put(x, y, "F2" if not shaded_tier else "F1")
                else:
                    cv.put(x, y, "F3" if not shaded_tier else "F2")
            elif up_out and rel_x > 0.72:
                cv.put(x, y, "F3" if (rel_x > 0.86 or shaded_tier) else "F4")
            elif (up_out or lf_out) and rel_y < 0.62 and rel_x <= 0.72:
                cur = cv.get(x, y)
                if shaded_tier:
                    if cur not in (PAL["F4"], PAL["F3"]):
                        cv.put(x, y, "F4" if rel_y < 0.32 else "F3")
                else:
                    if up_out and lf_out and rel_y > 0.30:
                        cv.put(x, y, "F4")
                    elif cur not in (PAL["F5"], PAL["F4"]):
                        cv.put(x, y, "F4")
            elif lf_out and rel_y >= 0.62:
                cv.put(x, y, "F3" if rel_y < 0.82 else "F2")


def stamp_leaf_tuft_accent(cv: GridCanvas, ox: int, oy: int, variant: int = 0) -> None:
    """Stamp crisp 2-5px overlapping leaf-shingle cluster accents inside a crown."""
    legend = {
        "5": "F5",
        "4": "F4",
        "3": "F3",
        "2": "F2",
        "1": "F1",
        "0": "F0",
    }
    glyphs = [
        # 0: sunlit stepped leaf-tuft shelf with thin 1px dark under-crease (7x5)
        [
            ".5555..",
            "555544.",
            "4443332",
            ".332221",
            "..100..",
        ],
        # 1: compact sunlit left leaf-cluster step (6x4)
        [
            ".5554.",
            "555443",
            ".44332",
            "..211.",
        ],
        # 2: rich mid-green core leaf fan (7x4)
        [
            ".4443..",
            "443332.",
            ".332221",
            "..110..",
        ],
        # 3: shaded right-side serrated leaf cluster (6x4)
        [
            ".4332.",
            "333221",
            ".22110",
            "..100.",
        ],
    ]
    cv.stamp_rows(ox, oy, glyphs[variant % len(glyphs)], legend)


def draw_forest_floor_base(cv: GridCanvas) -> None:
    """Sculpt irregular 3/4 mossy forest floor mounds & 2px grounded contact shadows."""
    # Left tree root moss pad (x=6..24, y=49..57)
    for y, x0, x1, k in [
        (49, 10, 21, "F3"),
        (50, 8, 22, "F4"),
        (51, 7, 23, "F3"),
        (52, 6, 23, "F3"),
        (53, 6, 22, "F2"),
        (54, 7, 21, "F2"),
        (55, 8, 20, "F1"),
        (56, 9, 19, "F0"),
        (57, 11, 17, "F0"),
    ]:
        cv.hspan(y, x0, x1, k)
    cv.hspan(50, 9, 12, "F5")
    cv.hspan(51, 8, 11, "F4")
    cv.hspan(52, 7, 10, "F4")

    # Center-back moss connection behind nurse log (x=24..54, y=45..48)
    for y, x0, x1, k in [
        (45, 27, 46, "F2"),
        (46, 24, 50, "F2"),
        (47, 22, 52, "F1"),
    ]:
        cv.hspan(y, x0, x1, k)

    # Foreground under-log mossy bed & 2px dark contact shadow (x=16..60, y=53..60)
    for y, x0, x1, k in [
        (53, 17, 25, "F2"),
        (54, 16, 29, "F1"),
        (55, 17, 59, "F1"),
        (56, 19, 60, "F1"),
        (57, 22, 59, "F0"),
        (58, 25, 58, "F0"),
        (59, 34, 57, "F0"),
        (60, 45, 55, "F0"),
    ]:
        cv.hspan(y, x0, x1, k)

    # Right tree root moss pad (x=57..75, y=50..58)
    for y, x0, x1, k in [
        (50, 59, 69, "F3"),
        (51, 58, 71, "F4"),
        (52, 57, 73, "F3"),
        (53, 57, 74, "F3"),
        (54, 58, 75, "F2"),
        (55, 58, 75, "F2"),
        (56, 59, 74, "F1"),
        (57, 60, 73, "F0"),
        (58, 61, 72, "F0"),
    ]:
        cv.hspan(y, x0, x1, k)
    cv.hspan(51, 67, 70, "F5")
    cv.hspan(52, 68, 72, "F4")
    cv.hspan(52, 58, 60, "F4")
    cv.hspan(53, 57, 60, "F3")

    # Small mossy slate forest stone tucked under right root (x=69..75, y=53..58)
    cv.stamp_rows(
        69,
        53,
        [
            ".3322..",
            "332221.",
            "221110.",
            ".11000f",
            "..ffff.",
        ],
        {"3": "S3", "2": "S2", "1": "S1", "0": "S0", "f": "F0"},
    )

    # Foreground fern blades & moss cluster along nurse log belly (x=23..31, y=53..58)
    cv.stamp_rows(
        23,
        53,
        [
            ".54...45.",
            "5432.432.",
            ".3223221.",
            "..21110..",
            "...000...",
        ],
        {"5": "F5", "4": "F4", "3": "F3", "2": "F2", "1": "F1", "0": "F0"},
    )


def draw_center_back_tree(cv: GridCanvas) -> None:
    """Tree 1: Tallest vigorous broadleaf oak/keyaki rising behind nurse log (apex y=02)."""
    # --- Forked Y-branches & cylindrical trunk (x=27..45, y=25..44) ---
    trunk_legend = {"3": "B3", "2": "B2", "1": "B1", "0": "B0"}
    cv.stamp_rows(
        27,
        25,
        [
            ".000........000..",  # y=25 wide Y-boughs under canopy
            "..0210.....0120..",  # y=26
            "..32210...02210..",  # y=27 sunlit left bough & shaded right bough
            "...32210.02210...",  # y=28
            "....3221022110...",  # y=29 fork convergence
            ".....33222110....",  # y=30
            ".....33221110....",  # y=31 sturdy cylindrical trunk
            ".....3321210.....",  # y=32 diagonal bark furrow
            "......332210.....",  # y=33
            "......3222110....",  # y=34
            "......3321110....",  # y=35 diagonal furrow step
            "......3322210....",  # y=36
            "......3222110....",  # y=37
            ".....33322110....",  # y=38 root flare begins behind nurse log
            ".....33221210....",  # y=39
            "....3322211100...",  # y=40
            "....3222111100...",  # y=41
            "...33221012110...",  # y=42
            "...32210..1100...",  # y=43 tucked behind mossy nurse log spine
        ],
        trunk_legend,
    )

    # --- 7 Volumetric Jagged Serrated Leaf-Tuft Lobes (y=02..29) ---
    # 1. Back-right lower lobe (x=39..55, y=15..27) — rich F3/F2 volume, crisp 1px F0 lip
    paint_serrated_lobe(
        cv,
        15,
        [
            (43, 50),
            (41, 53),
            (40, 54),
            (39, 55),
            (39, 54),
            (40, 55),
            (39, 54),
            (40, 53),
            (40, 52),
            (41, 50),
            (42, 48),
            (44, 46),
        ],
        [(4, 0), (3, 1), (4, -1), (3, 2)],
        tone_shift=-0.04,
        shaded_tier=True,
    )

    # 2. Lower-center bough above trunk Y-fork (x=26..44, y=18..28) — lush green tufts, NOT black void!
    paint_serrated_lobe(
        cv,
        18,
        [
            (29, 41),
            (27, 43),
            (26, 44),
            (26, 44),
            (26, 43),
            (27, 44),
            (26, 43),
            (27, 42),
            (28, 40),
            (30, 38),
            (33, 36),
        ],
        [(4, 0), (3, 2), (4, -1), (3, 2)],
        tone_shift=0.02,
        shaded_tier=True,
    )

    # 3. Lower-left sweeping sunlit bough (x=18..34, y=15..27)
    paint_serrated_lobe(
        cv,
        15,
        [
            (22, 30),
            (20, 32),
            (19, 34),
            (18, 34),
            (18, 33),
            (19, 34),
            (18, 33),
            (19, 32),
            (20, 31),
            (21, 29),
            (23, 27),
        ],
        [(4, -1), (3, 1), (4, 0), (3, 2)],
        tone_shift=0.06,
        dimples=[(3, 2, 2)],
    )

    # 4. Right-mid projecting serrated bough (x=36..54, y=9..21)
    paint_serrated_lobe(
        cv,
        9,
        [
            (40, 47),
            (38, 50),
            (37, 52),
            (36, 54),
            (36, 53),
            (37, 54),
            (36, 53),
            (37, 52),
            (38, 51),
            (38, 49),
            (40, 47),
            (42, 44),
        ],
        [(4, 0), (3, 2), (4, 0), (3, 2)],
        tone_shift=0.01,
        dimples=[(4, 2, 2)],
    )

    # 5. Upper-left jutting sunlit shoulder lobe (x=18..34, y=8..19)
    paint_serrated_lobe(
        cv,
        8,
        [
            (23, 30),
            (20, 32),
            (19, 33),
            (18, 34),
            (18, 34),
            (19, 33),
            (18, 33),
            (19, 32),
            (20, 31),
            (22, 29),
            (24, 27),
        ],
        [(4, -1), (3, 1), (4, -1), (3, 2)],
        tone_shift=0.10,
        dimples=[(3, 2, 2)],
    )

    # 6. Center heart sunlit bough (x=25..44, y=10..22)
    paint_serrated_lobe(
        cv,
        10,
        [
            (29, 38),
            (27, 41),
            (25, 43),
            (25, 44),
            (25, 43),
            (26, 44),
            (25, 43),
            (26, 42),
            (27, 41),
            (29, 39),
            (31, 36),
        ],
        [(4, -1), (4, 1), (3, -1), (4, 2)],
        tone_shift=0.08,
        dimples=[(4, 2, 2), (9, 3, 2)],
    )

    # 7. Apex sunlit crown crest with serrated top notches (x=24..46, y=2..13)
    paint_serrated_lobe(
        cv,
        2,
        [
            (30, 34),
            (27, 41),
            (25, 44),
            (24, 45),
            (24, 46),
            (24, 45),
            (25, 46),
            (25, 44),
            (26, 43),
            (28, 40),
            (31, 37),
        ],
        [(4, -1), (4, 1), (3, -1), (4, 2), (3, 1)],
        tone_shift=0.12,
        dimples=[(5, 2, 2), (11, 2, 2)],
    )
    # Twin serrated crown leaf tabs at y=2 (like duo-overlap & oak-copse-triad)
    cv.hspan(2, 36, 39, "F5")
    cv.put(40, 2, "F4")

    # Crisp foreground 2-5px leaf-tuft accents & peek-through brown branch glimpses
    stamp_leaf_tuft_accent(cv, 27, 13, variant=0)
    stamp_leaf_tuft_accent(cv, 38, 14, variant=2)
    stamp_leaf_tuft_accent(cv, 29, 20, variant=2)

    branch_glimpse = {"2": "B2", "1": "B1", "0": "F0", "f": "F1"}
    cv.stamp_rows(
        35,
        18,
        [
            ".00.",
            "0210",
            "f10.",
        ],
        branch_glimpse,
    )
    cv.stamp_rows(
        26,
        20,
        [
            "021",
            "f10",
        ],
        branch_glimpse,
    )


def draw_left_sapling_tree(cv: GridCanvas) -> None:
    """Tree 2: Compact vigorous young broadleaf sapling on left (apex y=17, y=17..54)."""
    # --- Cylindrical stem & splayed 3/4 root toes (x=8..22, y=36..54) ---
    trunk_legend = {"3": "B3", "2": "B2", "1": "B1", "0": "B0"}
    cv.stamp_rows(
        8,
        36,
        [
            "..00....00....",  # y=36 forked twigs under crown
            "..310..0210...",  # y=37
            "...3200210....",  # y=38 Y-collar
            "....32210.....",  # y=39
            "....33210.....",  # y=40 sunlit left ridge
            "....322110....",  # y=41 gentle organic curve
            "....332210....",  # y=42
            ".....33210....",  # y=43
            ".....322110...",  # y=44
            ".....332210...",  # y=45
            ".....332110...",  # y=46
            "....3322210...",  # y=47 root flare begins
            "....33221110..",  # y=48
            "...3322112110.",  # y=49 right root arm clasps toward nurse log
            "..332102210110",  # y=50 splayed 3/4 root toes
            ".33210.3210.10",  # y=51
            "33210..3210...",  # y=52
            "3210...210....",  # y=53
            ".10.....00....",  # y=54
        ],
        trunk_legend,
    )

    # --- 4 Asymmetric Volumetric Serrated Leaf-Tuft Lobes (x=3..27, y=17..37) ---
    # 1. Lower-right bough overlapping in front of Tree 1's lower-left flank (x=11..27, y=26..37)
    paint_serrated_lobe(
        cv,
        26,
        [
            (14, 24),
            (12, 26),
            (11, 27),
            (11, 27),
            (12, 26),
            (11, 27),
            (12, 26),
            (12, 25),
            (13, 24),
            (14, 22),
            (16, 20),
        ],
        [(3, 0), (4, 2), (3, 1)],
        tone_shift=0.01,
    )

    # 2. Lower-left sweeping sunlit bough (x=3..18, y=25..37)
    paint_serrated_lobe(
        cv,
        25,
        [
            (7, 16),
            (5, 18),
            (4, 18),
            (3, 18),
            (3, 17),
            (4, 18),
            (3, 17),
            (4, 17),
            (5, 16),
            (6, 15),
            (8, 14),
        ],
        [(4, -1), (3, 1), (4, 0)],
        tone_shift=0.07,
        dimples=[(3, 2, 2)],
    )

    # 3. Mid-right overlapping tuft (x=14..26, y=19..29)
    paint_serrated_lobe(
        cv,
        19,
        [
            (17, 23),
            (15, 25),
            (14, 26),
            (14, 26),
            (15, 25),
            (14, 26),
            (15, 25),
            (16, 24),
            (17, 22),
        ],
        [(3, 0), (4, 2), (3, 1)],
        tone_shift=0.05,
    )

    # 4. Upper-left sunlit crown lobe with serrated leaf crest (x=5..22, y=17..28)
    paint_serrated_lobe(
        cv,
        17,
        [
            (10, 14),
            (8, 19),
            (6, 21),
            (5, 22),
            (5, 22),
            (6, 21),
            (5, 21),
            (6, 20),
            (7, 18),
            (9, 16),
        ],
        [(4, -1), (3, 1), (4, 0), (3, 2)],
        tone_shift=0.11,
        dimples=[(4, 2, 2)],
    )
    cv.hspan(17, 16, 18, "F5")

    stamp_leaf_tuft_accent(cv, 7, 23, variant=1)
    cv.stamp_rows(
        15,
        28,
        [
            "021",
            "010",
        ],
        {"2": "B2", "1": "B1", "0": "F0"},
    )


def draw_hollow_nurse_log(cv: GridCanvas) -> None:
    """Foreground chunky angled 3/4 mossy hollow nurse log (x=18..58, y=35..58)."""
    # 1. Shattered angled dead branch snag rising from upper-left log spine (x=20..28, y=35..44)
    snag_legend = {
        "4": "S4",  # pale dry splinter tip
        "m": "M2",  # warm dry heartwood splinter
        "3": "B3",
        "2": "B2",
        "1": "B1",
        "0": "B0",
    }
    cv.stamp_rows(
        20,
        35,
        [
            ".4m.....",
            ".432....",
            "..332.m1",
            "..322021",
            "..332210",
            "...32210",
            "...32210",
            "...22100",
        ],
        snag_legend,
    )

    # 2. Main angled 3/4 cylindrical log trunk (tilted from x=18,y=42..53 down-right to x=53,y=46..57)
    for x in range(18, 53):
        t = (x - 18) / 34.0
        y_top = int(round(42.3 + 3.6 * t))
        y_bot = y_top + 11

        if x == 18:
            y_top += 2
            y_bot -= 2
        elif x == 19:
            y_top += 1
            y_bot -= 1

        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            furrow = ((x + dy * 2) // 4) % 3
            if dy <= 1:
                key = "B3"
            elif dy <= 4:
                key = "B3" if (furrow == 0 and dy <= 3) else "B2"
            elif dy <= 7:
                key = "B2" if furrow != 2 else "B1"
            elif dy <= 9:
                key = "B1" if furrow != 1 else "B0"
            else:
                key = "B0"
            cv.put(x, y, key)

    # Splintered dark hollow cleft at left broken end of log (x=18..22, y=45..51)
    cv.stamp_rows(
        18,
        45,
        [
            ".332.",
            "30012",
            "20001",
            ".1001",
            "..100",
        ],
        {"3": "B3", "2": "B2", "1": "B1", "0": "B0"},
    )

    # 3. Thick 3/4 Mossy Blanket & Hanging Moss Fringes along top ridge (x=23..51, y=41..48)
    moss_legend = {
        "5": "F5",
        "4": "F4",
        "3": "F3",
        "2": "F2",
        "1": "F1",
        "0": "F0",
    }
    cv.stamp_rows(
        23,
        41,
        [
            "...55544....................",
            ".555544433.55544............",
            "554443332255544433.5544.....",
            "44333221144433322255544433..",
            ".322110..332221114443332221.",
            "..110.....2110...33221132210",
            "..................110..2110.",
        ],
        moss_legend,
    )

    # Tiny live 2-leaf nurse seedling sprouting out of the mossy dead log (x=38..43, y=38..43)
    cv.stamp_rows(
        38,
        38,
        [
            "55..54",
            "544.43",
            ".3433.",
            "..32..",
            "..21..",
        ],
        moss_legend,
    )

    # 4. Elliptical 3/4 Hollow Wood Cut Face at right-front end (x=47..58, y=45..57)
    cut_legend = {
        "s": "S4",
        "m": "M2",
        "3": "B3",
        "2": "B2",
        "1": "B1",
        "0": "B0",
        "k": "F0",
        "4": "F4",
    }
    cv.stamp_rows(
        47,
        45,
        [
            "...44311....",
            "..1smmm31...",
            ".1sm333321..",
            ".1m30kkk321.",
            "1m30kkkkk320",
            "1m2kkkkkk220",
            "132kkkkk0220",
            "1320kkk01210",
            "032000112210",
            "022111122110",
            ".0223332210.",
            "..01222110..",
            "...000000...",
        ],
        cut_legend,
    )

    # 5. Tiered Amber Shelf Fungi (Polypore Brackets) on shaded log flank (x=30..46, y=48..55)
    fungi_legend = {
        "c": "M3",
        "a": "M2",
        "t": "M1",
        "r": "M0",
        "0": "B0",
    }
    cv.stamp_rows(
        30,
        48,
        [
            ".ccaaa..",
            "caaaatt.",
            ".ttrrr0.",
            "..000ccaa.",
            "....caaat.",
            ".....trr0.",
        ],
        fungi_legend,
    )
    cv.stamp_rows(
        42,
        52,
        [
            ".ccaa",
            "caatt",
            ".trr0",
        ],
        fungi_legend,
    )


def draw_right_sapling_tree(cv: GridCanvas) -> None:
    """Tree 3: Mid-tall vigorous young broadleaf rising on right (apex y=10, y=10..55)."""
    # --- Cylindrical trunk & splayed 3/4 root toes beside hollow log end (x=58..73, y=32..55) ---
    trunk_legend = {"3": "B3", "2": "B2", "1": "B1", "0": "B0"}
    cv.stamp_rows(
        58,
        32,
        [
            ".00......000....",  # y=32 forked branches reaching into canopy
            ".0210...0120....",  # y=33
            "..3210.02210....",  # y=34
            "...32202210.....",  # y=35 Y-fork convergence
            "...3322210......",  # y=36
            "...3322110......",  # y=37
            "...3321210......",  # y=38 diagonal bark grain
            "...3222110......",  # y=39
            "....332210......",  # y=40
            "....332110......",  # y=41
            "....322210......",  # y=42
            "....332210......",  # y=43
            "....332110......",  # y=44
            "....3222110.....",  # y=45
            "...33322110.....",  # y=46 root collar flare
            "...33221210.....",  # y=47
            "..3322211110....",  # y=48
            "..32212211110...",  # y=49
            ".3321023210210..",  # y=50 splayed 3/4 root toes
            ".32210.32102110.",  # y=51 right root clasps over mossy slate stone
            "33210..3210.2110",  # y=52
            "3210...3210..110",  # y=53
            ".10....210....00",  # y=54
        ],
        trunk_legend,
    )

    # --- 5 Asymmetric Volumetric Serrated Leaf-Tuft Lobes (x=48..77, y=10..36) ---
    # 1. Lower-right hanging serrated bough (x=58..77, y=24..36)
    paint_serrated_lobe(
        cv,
        24,
        [
            (61, 72),
            (59, 75),
            (58, 76),
            (58, 77),
            (58, 76),
            (59, 77),
            (58, 75),
            (59, 74),
            (60, 73),
            (61, 71),
            (63, 68),
        ],
        [(4, 0), (3, 2), (4, 0), (3, 2)],
        tone_shift=-0.02,
    )

    # 2. Lower-left sunlit bough overhanging above nurse log right end (x=48..64, y=22..34)
    paint_serrated_lobe(
        cv,
        22,
        [
            (52, 61),
            (50, 63),
            (49, 64),
            (48, 64),
            (48, 63),
            (49, 64),
            (48, 63),
            (49, 62),
            (50, 61),
            (52, 60),
            (54, 59),
        ],
        [(4, -1), (3, 1), (4, 0), (3, 2)],
        tone_shift=0.07,
        dimples=[(3, 2, 2)],
    )

    # 3. Mid-right projecting serrated bough (x=60..77, y=15..27)
    paint_serrated_lobe(
        cv,
        15,
        [
            (64, 71),
            (62, 74),
            (60, 76),
            (60, 77),
            (60, 76),
            (61, 77),
            (60, 75),
            (61, 74),
            (62, 73),
            (63, 71),
            (65, 68),
        ],
        [(3, 0), (4, 2), (3, 0), (4, 2)],
        tone_shift=0.03,
        dimples=[(4, 2, 2)],
    )

    # 4. Mid-left sunlit bough popping cleanly in front of Tree 1's shaded flank (x=49..66, y=15..26)
    paint_serrated_lobe(
        cv,
        15,
        [
            (53, 61),
            (51, 64),
            (50, 65),
            (49, 66),
            (49, 66),
            (50, 65),
            (49, 64),
            (50, 63),
            (52, 62),
            (54, 59),
        ],
        [(4, -1), (4, 1), (3, 0), (4, 2)],
        tone_shift=0.09,
        dimples=[(4, 2, 2)],
    )

    # 5. Upper sunlit crown crest (x=52..71, y=10..20)
    paint_serrated_lobe(
        cv,
        10,
        [
            (57, 62),
            (54, 67),
            (53, 69),
            (52, 70),
            (52, 71),
            (53, 70),
            (53, 69),
            (54, 68),
            (56, 65),
            (58, 62),
        ],
        [(4, -1), (4, 1), (3, -1), (4, 2)],
        tone_shift=0.12,
        dimples=[(4, 2, 2), (9, 2, 2)],
    )
    cv.hspan(10, 64, 66, "F5")
    cv.put(67, 10, "F4")

    # Foreground leaf-tuft accents & interior branch glimpse
    stamp_leaf_tuft_accent(cv, 53, 18, variant=0)
    stamp_leaf_tuft_accent(cv, 64, 20, variant=2)
    cv.stamp_rows(
        60,
        24,
        [
            "021",
            "010",
        ],
        {"2": "B2", "1": "B1", "0": "F0"},
    )


def clean_single_pixel_orphans(cv: GridCanvas) -> None:
    """Eliminate any accidental 1px same-color orphan inside foliage so all clusters are >=2px."""
    foliage_colors = {PAL[k] for k in ("F0", "F1", "F2", "F3", "F4", "F5")}
    for _ in range(2):
        updates: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(cv.h):
            for x in range(cv.w):
                c = cv.px[y][x]
                if c not in foliage_colors:
                    continue
                nbrs = []
                same = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nc = cv.get(x + dx, y + dy)
                    if nc == c:
                        same += 1
                    elif nc in foliage_colors:
                        nbrs.append(nc)
                for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    if cv.get(x + dx, y + dy) == c:
                        same += 1
                if same == 0 and nbrs:
                    best = max(set(nbrs), key=nbrs.count)
                    updates.append((x, y, best))
        for x, y, best in updates:
            cv.px[y][x] = best


def build_sprite() -> Image.Image:
    cv = GridCanvas(W, H)
    draw_forest_floor_base(cv)
    draw_center_back_tree(cv)
    draw_left_sapling_tree(cv)
    draw_hollow_nurse_log(cv)
    draw_right_sapling_tree(cv)
    clean_single_pixel_orphans(cv)
    return cv.to_image()


def main() -> None:
    out_path = (
        Path(__file__).resolve().parent / "pieces" / "bd-eco-grove-dead-and-live.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    assert im.size == (W, H), f"Expected {W}x{H}, got {im.size}"
    im.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
