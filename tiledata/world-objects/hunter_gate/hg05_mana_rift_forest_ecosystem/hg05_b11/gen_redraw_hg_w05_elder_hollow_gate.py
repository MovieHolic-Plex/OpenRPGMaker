#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-cluster redraw for hg-w05-elder-hollow-gate (80x80).

Sculpts an asymmetric colossal 3/4 ancient mana-rift hollow gate tree:
- Keyaki-style stepped 2-5px diagonal/fan leaf-tuft clusters across 6 asymmetric
  overlapping bough tiers (zero radial blobs, zero smooth ellipses, zero
  concentric rings, zero horizontal bar streaks).
- Organic asymmetric gnarled living-wood hollow opening (skewed teardrop/cleft,
  NOT a boxy post-and-lintel rectangle or 0-deg flat arch) with a projecting 3/4
  moss-draped brow shelf above and explicit 5-7px recessed 3/4 inner cavern
  side-wall thickness curving down to a glowing cyan floor pool.
- Flowing vertical & diagonal twisted bark ridges (zero horizontal zebra bars)
  sweeping continuously into deep 3/4 forward-projecting buttress roots that
  overlap onto an asymmetric beveled 3/4 mossy stone threshold slab + angled
  faceted cyan mana crystal prisms + 2px grounded opaque base shadow.
- 100% locked to hunter-gate.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
OUT_PATH = Path(__file__).resolve().parent / "pieces" / "hg-w05-elder-hollow-gate.png"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


class LockedPalette:
    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int]]] = {}
        self.allowed: set[tuple[int, int, int]] = set()
        for name, hexes in raw["ramps"].items():
            cols = [hex_to_rgb(c) for c in hexes]
            self.ramps[name] = cols
            self.allowed.update(cols)

    def c(self, ramp: str, idx: int) -> tuple[int, int, int]:
        arr = self.ramps[ramp]
        if idx < 0:
            idx = 0
        elif idx >= len(arr):
            idx = len(arr) - 1
        return arr[idx]


class PixelCanvas:
    """Strict binary-alpha pixel canvas locked 100% to hunter-gate.json."""

    def __init__(self, width: int, height: int, pal: LockedPalette) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.px: list[list[tuple[int, int, int] | None]] = [
            [None for _ in range(width)] for _ in range(height)
        ]

    def set(self, x: int, y: int, rgb: tuple[int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is not None:
                if rgb not in self.pal.allowed:
                    raise ValueError(f"Palette violation RGB: {rgb}")
                if rgb == (0, 0, 0):
                    raise ValueError("Pure black forbidden")
            self.px[y][x] = rgb

    def get(self, x: int, y: int) -> tuple[int, int, int] | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def hspan(self, y: int, x0: int, x1: int, rgb: tuple[int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, rgb)

    def vspan(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, rgb)

    def rect(self, x0: int, y0: int, w: int, h: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.set(x, y, rgb)

    def polyline_thick(
        self,
        pts: list[tuple[int, int]],
        widths: list[tuple[int, int]],
        cols: list[tuple[int, int, int]],
    ) -> None:
        """Draw a stepped organic wood ridge path where each point has (w_left, w_right) & ramp slices."""
        for (px, py), (wl, wr) in zip(pts, widths):
            total = wl + wr + 1
            for i, dx in enumerate(range(-wl, wr + 1)):
                c_idx = min(len(cols) - 1, (i * len(cols)) // max(1, total))
                self.set(px + dx, py, cols[c_idx])

    def stamp_ascii(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        cmap: dict[str, tuple[int, int, int] | None],
        *,
        flip_x: bool = False,
    ) -> None:
        for dy, row in enumerate(rows):
            line = row[::-1] if flip_x else row
            for dx, ch in enumerate(line):
                if ch == "." or ch == " ":
                    continue
                if ch in cmap:
                    self.set(ox + dx, oy + dy, cmap[ch])

    def fill_rows(self, y0: int, spans: list[tuple[int, int]], rgb: tuple[int, int, int]) -> None:
        for dy, (x0, x1) in enumerate(spans):
            self.hspan(y0 + dy, x0, x1, rgb)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        pix = im.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    pix[x, y] = (c[0], c[1], c[2], 255)
        return im


# ---------------------------------------------------------------------------
# Hand-authored Keyaki-style stepped 2-5px diagonal/fan leaf-tuft stamps
# Notice: staggered 2-4px clusters (no long horizontal bars!), jagged serrated
# outer fingers, and tucked bottom-right shadow pockets ('S').
# ---------------------------------------------------------------------------
TUFT_FAN_A = [
    "...HH..LL.",
    ".LLHHLLML.",
    "LLHLLMMMD.",
    ".LMMMDDMDD",
    "..MDDSSDDD",
    "...SS..SS.",
]

TUFT_FAN_B = [
    "..LL.HH...",
    ".LHHLLLLM.",
    "LLHMMMLLMD",
    "LMMDDMMMDD",
    ".DDDSSDDDS",
    "..SS..SSS.",
]

TUFT_LEFT_SPUR = [
    "...LLH....",
    ".LLHHLLL..",
    "LLHLLMMMD.",
    ".LLMMDDMD.",
    "LLMMDDDDD.",
    ".DDSSSS...",
]

TUFT_RIGHT_SPUR = [
    "..LLL.ML..",
    ".LLMMLLMM.",
    "LLMMMDDMMD",
    ".MMMDDDDDD",
    "..DDSSSDDS",
    "...SSS.SS.",
]

TUFT_CROWN_DOME = [
    "...HH...LL..",
    ".LLHHLLLHLL.",
    "LLHLLMMLLMML",
    "LMMMDDMMMMDD",
    ".MDDSSDDMDDS",
    "..SS...SSSS.",
]

TUFT_CASCADE = [
    ".LLH.MML..",
    "LLHMMLLMMD",
    "LMMMDDMMDD",
    ".DDMDSSDDD",
    "..DSD..SSS",
    "..SS....S.",
]

TUFT_CLUSTER_SM = [
    "..HLL...",
    ".LHLLMM.",
    "LLMMMDDD",
    ".MDDSSDS",
    "..SS.SS.",
]

TUFT_UNDER_BOUGH = [
    "..MML.MM..",
    ".MMMDDMMD.",
    "MMMDDDDDDD",
    ".DDSSSSDDD",
    "..SSSSSSSS",
]


def make_tuft_cmap(
    pal: LockedPalette, tier: str
) -> dict[str, tuple[int, int, int] | None]:
    f = [pal.c("foliage", i) for i in range(7)]
    if tier == "apex":
        return {"H": f[6], "L": f[5], "M": f[4], "D": f[3], "S": f[1]}
    if tier == "sun":
        return {"H": f[6], "L": f[5], "M": f[4], "D": f[2], "S": f[1]}
    if tier == "mid":
        return {"H": f[5], "L": f[4], "M": f[3], "D": f[2], "S": f[0]}
    if tier == "low":
        return {"H": f[4], "L": f[3], "M": f[2], "D": f[1], "S": f[0]}
    return {"H": f[3], "L": f[2], "M": f[1], "D": f[1], "S": f[0]}


def draw_threshold_and_shadow(cv: PixelCanvas, pal: LockedPalette) -> None:
    """Sculpt grounded 2px opaque base shadow + asymmetric beveled 3/4 mossy stone threshold slab."""
    sh0 = pal.c("ink", 0)      # #0e1724
    sh1 = pal.c("asphalt", 0)  # #161d27
    st = [pal.c("stone", i) for i in range(7)]
    ms = [pal.c("moss", i) for i in range(6)]
    gl = [pal.c("glass", i) for i in range(7)]

    # 1. Grounded 2px opaque contact shadow hugging stepped stone dais & projecting roots
    cv.hspan(74, 7, 22, sh0)
    cv.hspan(75, 8, 66, sh0)
    cv.hspan(76, 15, 64, sh0)
    cv.hspan(77, 25, 52, sh0)  # projecting center-left threshold step shadow
    cv.hspan(77, 16, 24, sh1)
    cv.hspan(77, 53, 62, sh1)
    cv.hspan(78, 26, 51, sh1)
    cv.hspan(73, 62, 74, sh0)
    cv.hspan(74, 61, 73, sh1)

    # 2. Asymmetric 3/4 Horizontal Stone Threshold Top Plane (y=63..71)
    # Main dais top plane (y=63..69) + projecting center-front step apron (x=26..51, y=70..71)
    top_spans = [
        (20, 58),  # 63
        (18, 60),  # 64
        (16, 61),  # 65
        (16, 62),  # 66
        (16, 62),  # 67
        (17, 61),  # 68
        (17, 60),  # 69
    ]
    cv.fill_rows(63, top_spans, st[3])
    # Projecting center-front threshold apron top plane (y=70..71, x=26..51)
    cv.hspan(70, 26, 51, st[4])
    cv.hspan(71, 26, 51, st[5])

    # Individual 3/4 flagstone top plates with 2-4px cluster lighting
    cv.rect(18, 65, 6, 3, st[4])
    cv.hspan(65, 19, 23, st[5])
    cv.set(20, 65, st[6])

    cv.rect(25, 64, 8, 3, st[4])
    cv.hspan(64, 26, 31, st[5])
    cv.hspan(65, 27, 29, st[6])

    cv.rect(27, 68, 7, 3, st[4])
    cv.hspan(68, 28, 32, st[5])

    cv.rect(46, 64, 7, 3, st[4])
    cv.hspan(64, 47, 51, st[5])

    cv.rect(54, 65, 7, 3, st[3])
    cv.hspan(65, 55, 58, st[4])

    cv.rect(45, 68, 7, 3, st[4])
    cv.hspan(68, 46, 50, st[5])

    # Broken/stepped mortar seams across top plane
    for x, y in [
        (24, 65), (24, 66), (24, 67),
        (21, 67), (22, 67), (25, 67), (26, 67), (31, 67), (32, 67),
        (33, 64), (33, 65), (33, 68), (33, 69),
        (45, 64), (45, 65), (44, 68), (44, 69),
        (53, 65), (53, 66), (53, 67),
        (48, 67), (49, 67), (50, 67), (55, 67), (56, 67),
    ]:
        cv.set(x, y, st[2])
    cv.set(24, 67, st[1])
    cv.set(53, 67, st[1])

    # Carved center mana-spillway channel on threshold top plane (x=34..44, y=63..71)
    for y in range(63, 72):
        cv.hspan(y, 34, 44, st[1])
        cv.hspan(y, 35, 43, gl[2])
    cv.hspan(64, 36, 42, gl[3])
    cv.hspan(65, 35, 42, gl[4])
    cv.hspan(66, 36, 41, gl[4])
    cv.hspan(67, 36, 42, gl[3])
    cv.hspan(68, 35, 41, gl[4])
    cv.hspan(69, 36, 42, gl[4])
    cv.hspan(70, 36, 41, gl[3])
    # Horizontal stepped 2-4px mana ripples on spillway
    cv.hspan(65, 37, 40, gl[5])
    cv.hspan(66, 38, 40, gl[6])
    cv.hspan(68, 37, 39, gl[5])
    cv.hspan(69, 38, 40, gl[6])

    # 1px crisp top-front bevel lips:
    # Side wings bevel at y=69; projecting center apron bevel at y=71!
    cv.hspan(69, 17, 25, st[5])
    cv.hspan(69, 19, 23, st[6])
    cv.hspan(69, 52, 60, st[4])
    cv.hspan(69, 54, 57, st[5])

    cv.hspan(71, 26, 33, st[6])
    cv.set(34, 71, st[2])
    cv.hspan(71, 35, 43, gl[4])
    cv.hspan(71, 37, 40, gl[5])
    cv.set(44, 71, st[2])
    cv.hspan(71, 45, 51, st[5])
    cv.hspan(71, 46, 49, st[6])

    # 3. 4px Front Vertical Stone Risers (wings y=70..74, center apron y=72..76)
    for y in range(70, 74):
        cv.hspan(y, 17, 25, st[2])
        cv.hspan(y, 52, 60, st[1])
    cv.rect(18, 70, 6, 2, st[3])
    cv.hspan(74, 17, 25, st[0])
    cv.hspan(74, 52, 60, st[0])
    cv.vspan(16, 67, 73, st[1])
    cv.vspan(61, 67, 73, st[0])

    # Center projecting apron riser (y=72..76, x=26..51)
    for y in range(72, 76):
        cv.hspan(y, 26, 51, st[2])
    cv.rect(27, 72, 6, 2, st[3])
    cv.hspan(72, 28, 31, st[4])
    cv.rect(45, 72, 5, 2, st[3])
    cv.vspan(26, 72, 75, st[1])
    cv.vspan(34, 72, 75, st[0])
    cv.vspan(44, 72, 75, st[0])
    cv.vspan(51, 72, 75, st[0])
    cv.hspan(75, 26, 51, st[1])
    cv.hspan(76, 26, 51, st[0])

    # Glowing cyan trickle down center apron riser
    cv.rect(36, 72, 7, 3, gl[2])
    cv.hspan(72, 37, 41, gl[4])
    cv.hspan(73, 38, 40, gl[5])
    cv.hspan(74, 37, 40, gl[3])
    cv.hspan(75, 37, 41, gl[1])

    # 4. Stepped 2-4px Moss Tufts creeping over threshold blocks
    mcmap = {"H": ms[5], "L": ms[4], "M": ms[3], "D": ms[2], "S": ms[1]}
    cv.stamp_ascii(17, 65, [".HL.", "LMMM", ".MDD"], mcmap)
    cv.stamp_ascii(28, 69, [".HL..", "LMMMD", ".DDS."], mcmap)
    cv.stamp_ascii(48, 69, ["..LL.", ".MMMD", "DDSS."], mcmap)
    cv.stamp_ascii(56, 66, [".LM.", "MMDD", ".DS."], mcmap)


# Organic asymmetric hollow contour (y=36..63): (left_open_x, right_open_x)
# Skewed gnarled living-tree hollow — narrow asymmetric gothic cleft at top-left
# (x=35..41 at y=37), curving wider toward the base pool (x=28..52 at y=61)!
HOLLOW_CONTOUR: dict[int, tuple[int, int]] = {
    37: (36, 41),
    38: (34, 43),
    39: (33, 45),
    40: (32, 46),
    41: (31, 47),
    42: (31, 48),
    43: (30, 49),
    44: (30, 49),
    45: (29, 50),
    46: (29, 50),
    47: (29, 51),
    48: (29, 51),
    49: (29, 51),
    50: (28, 52),
    51: (28, 52),
    52: (28, 52),
    53: (28, 52),
    54: (28, 52),
    55: (28, 52),
    56: (28, 52),
    57: (28, 52),
    58: (28, 52),
    59: (28, 52),
    60: (29, 52),
    61: (29, 52),
    62: (30, 51),
    63: (31, 50),
}


def draw_recessed_rift_cavern(cv: PixelCanvas, pal: LockedPalette) -> None:
    """Sculpt organic asymmetric 3/4 recessed cavern with 6-7px curved side-wall thickness & cyan pool."""
    gl = [pal.c("glass", i) for i in range(7)]
    nv = [pal.c("navy", i) for i in range(6)]
    bl = [pal.c("blue", i) for i in range(6)]
    tl = [pal.c("tile", i) for i in range(7)]
    st = [pal.c("stone", i) for i in range(7)]
    wd = [pal.c("wood", i) for i in range(7)]
    dw = [pal.c("darkwood", i) for i in range(6)]
    cw5 = pal.c("coolwhite", 5)
    wh6 = pal.c("white", 6)

    # 1. Fill hollow interior back-wall & 3/4 curved side-wall thickness!
    # Notice: right inner wall is 6-7px thick (rx - 6 .. rx), curving organically
    # with the hollow arch and meeting the glowing cyan floor pool along an angled
    # 3/4 diagonal seam from (45, 57) down-right to (52, 63)!
    for y, (lx, rx) in HOLLOW_CONTOUR.items():
        # Deep back cavern wall
        cv.hspan(y, lx, rx, gl[0])

        # Left inner jamb undercut thickness (3px curved rim)
        cv.set(lx, y, dw[1])
        if lx + 1 <= rx:
            cv.set(lx + 1, y, dw[2] if y < 56 else gl[1])
        if lx + 2 <= rx and y > 41:
            cv.set(lx + 2, y, gl[2] if (y % 3 != 0) else tl[1])

        # Right 3/4 visible receding inner cavern side-wall thickness (6-7px wide!)
        inner_back_rx = max(lx + 4, rx - 6)
        for wx in range(inner_back_rx, rx + 1):
            depth = rx - wx  # 0 at front bark rim, 6 at deep back cavern seam
            if depth == 0:
                col = wd[2]
            elif depth in (1, 2):
                # Outer-mid inner bark rib catching 45-deg top-left sun
                col = wd[3] if (y < 51 and depth == 1) else st[1]
            elif depth in (3, 4):
                # Mid inner cavern stone/heartwood catching cyan mana bounce
                col = tl[2] if ((wx + y // 3) % 2 == 0) else tl[1]
            else:
                # Deep inner corner glowing from nearby rift tear
                col = gl[2] if (42 <= y <= 57) else tl[1]
            cv.set(wx, y, col)

        # Recessed upper arch soffit thickness (3px underside under curved brow)
        if y <= 41:
            cv.hspan(y, lx, min(rx, lx + 3), dw[1])
            cv.hspan(y, max(lx, rx - 3), rx, dw[2])

    # Vertical heartwood ribs on deep back wall & 3/4 right inner wall
    cv.vspan(33, 42, 56, nv[0])
    cv.vspan(34, 41, 56, tl[0])
    cv.vspan(44, 41, 56, tl[1])
    cv.vspan(48, 43, 58, tl[3])
    cv.vspan(49, 45, 57, gl[3])

    # 2. Asymmetric Forked Mana Rift Fissure inside Back Cavern (x=35..43, y=39..57)
    rift_rows = [
        (39, 37, 39, bl[1], gl[3], None),
        (40, 36, 40, gl[2], gl[4], gl[5]),
        (41, 36, 41, gl[2], gl[5], gl[6]),
        (42, 35, 41, gl[3], gl[5], cw5),
        (43, 35, 40, gl[2], gl[5], gl[6]),
        (44, 35, 41, gl[3], gl[5], wh6),
        (45, 36, 42, gl[2], gl[5], cw5),
        (46, 36, 42, gl[3], gl[5], gl[6]),
        (47, 35, 41, gl[2], gl[5], cw5),
        (48, 35, 41, gl[3], gl[5], wh6),
        (49, 34, 40, gl[2], gl[4], cw5),
        (50, 35, 41, gl[3], gl[5], gl[6]),
        (51, 35, 42, gl[2], gl[5], cw5),
        (52, 36, 42, gl[3], gl[5], wh6),
        (53, 35, 41, gl[2], gl[5], cw5),
        (54, 35, 41, gl[3], gl[4], gl[6]),
        (55, 34, 42, gl[2], gl[4], gl[5]),
        (56, 34, 42, gl[2], gl[3], gl[5]),
    ]
    for ry, x0, x1, c_out, c_mid, c_core in rift_rows:
        cv.hspan(ry, x0 - 1, x1 + 1, bl[1])
        cv.hspan(ry, x0, x1, c_out)
        if x1 - x0 >= 2:
            cv.hspan(ry, x0 + 1, x1 - 1, c_mid)
        if c_core is not None:
            midx = (x0 + x1) // 2
            cv.set(midx, ry, c_core)
            if (ry % 2 == 0) and midx + 1 <= x1 - 1:
                cv.set(midx + 1, ry, gl[6])

    # Lightning side-fork & floating 2px mana sparks
    cv.set(34, 45, gl[4])
    cv.set(33, 46, gl[5])
    cv.set(42, 43, gl[4])
    cv.set(43, 42, gl[5])
    cv.hspan(51, 32, 33, gl[5])
    cv.hspan(48, 44, 45, gl[4])

    # 3. Horizontal 3/4 Glowing Cyan Cavern Floor Pool (y=57..63)
    # Angled 3/4 floor-to-right-wall seam: widens from x=31..45 at y=57 to x=29..51 at y=62!
    pool_bounds = [
        (57, 32, 45),
        (58, 31, 46),
        (59, 30, 48),
        (60, 29, 49),
        (61, 29, 50),
        (62, 30, 50),
        (63, 32, 47),
    ]
    for py, px0, px1 in pool_bounds:
        cv.hspan(py, px0, px1, gl[2])
        cv.hspan(py, px0 + 1, px1 - 1, gl[3])
        if px1 - px0 >= 7:
            cv.hspan(py, px0 + 3, px1 - 3, gl[4])

    # Foreshortened horizontal 2-5px water ripple clusters
    cv.hspan(57, 35, 41, gl[5])
    cv.hspan(58, 34, 42, gl[5])
    cv.hspan(58, 37, 40, gl[6])
    cv.hspan(59, 33, 39, gl[5])
    cv.hspan(59, 38, 40, cw5)
    cv.hspan(60, 36, 44, gl[5])
    cv.hspan(60, 38, 41, gl[6])
    cv.hspan(61, 32, 37, gl[5])
    cv.hspan(61, 40, 46, gl[4])
    cv.hspan(62, 35, 43, gl[5])
    cv.hspan(62, 37, 40, gl[6])
    cv.hspan(63, 35, 43, gl[4])


def draw_trunk_arch_and_roots(cv: PixelCanvas, pal: LockedPalette) -> None:
    """Sculpt flowing vertical/diagonal bark ridges, 3/4 mossy brow, & projecting buttress roots."""
    wd = [pal.c("wood", i) for i in range(7)]
    cd = [pal.c("cedar", i) for i in range(7)]
    ms = [pal.c("moss", i) for i in range(6)]
    gl = [pal.c("glass", i) for i in range(7)]
    te = [pal.c("teal", i) for i in range(6)]
    cw5 = pal.c("coolwhite", 5)

    # 1. Base solid wood silhouette of trunk + organic hollow arch frame (y=26..63)
    # Left outer contour bulges asymmetrically with a gnarly burl at y=39..46;
    # Right outer contour tapers then flares into a dramatic deadwood crystal snag at y=26..36!
    outer_bounds: dict[int, tuple[int, int]] = {
        26: (17, 63),
        27: (16, 64),
        28: (15, 65),
        29: (15, 66),
        30: (14, 66),
        31: (14, 67),
        32: (14, 67),
        33: (14, 66),
        34: (14, 66),
        35: (13, 65),
        36: (13, 65),
        37: (13, 65),
        38: (12, 64),
        39: (12, 64),
        40: (11, 64),
        41: (11, 63),
        42: (11, 63),
        43: (11, 63),
        44: (12, 64),
        45: (12, 64),
        46: (13, 64),
        47: (13, 65),
        48: (13, 65),
        49: (12, 66),
        50: (12, 66),
        51: (11, 67),
        52: (11, 67),
        53: (10, 68),
        54: (10, 68),
        55: (10, 69),
        56: (9, 69),
        57: (9, 69),
        58: (10, 68),
        59: (11, 68),
        60: (13, 67),
        61: (15, 65),
        62: (18, 63),
    }

    for y, (ox0, ox1) in outer_bounds.items():
        if y < 37:
            # Upper trunk & projecting 3/4 arch brow mass above hollow opening
            cv.hspan(y, ox0, ox1, wd[3])
        else:
            hx0, hx1 = HOLLOW_CONTOUR[y]
            # Left trunk pillar (ox0 .. hx0 - 1)
            cv.hspan(y, ox0, hx0 - 1, wd[3])
            # Right trunk pillar (hx1 + 1 .. ox1)
            cv.hspan(y, hx1 + 1, ox1, wd[2])

    # 2. Flowing Vertical & Diagonal Bark Ridges (ZERO horizontal zebra stripes!)
    # Left Pillar Ridge 1 (sunlit outer-left gnarled bark rib flowing down into outer-left root)
    ridge_l1 = [
        (17, 27), (16, 29), (16, 31), (15, 33), (15, 35), (14, 37), (13, 39),
        (13, 41), (13, 43), (14, 45), (14, 47), (14, 49), (13, 51), (12, 53),
        (12, 55), (11, 57),
    ]
    for rx, ry in ridge_l1:
        ox0 = outer_bounds[ry][0]
        cv.set(ox0, ry, wd[2] if ry < 51 else wd[1])  # open material sel-out
        cv.hspan(ry, ox0 + 1, rx + 2, wd[5])
        cv.hspan(ry, ox0 + 2, rx + 1, wd[6])
        if 39 <= ry <= 44:
            cv.set(ox0 + 2, ry, cd[5])
        cv.set(rx + 3, ry, wd[4])
        cv.set(rx + 4, ry, wd[1])  # deep vertical bark fissure!
    # Interpolate odd rows smoothly so ridge_l1 is a continuous vertical flowing plate
    for idx in range(len(ridge_l1) - 1):
        x_a, y_a = ridge_l1[idx]
        x_b, _ = ridge_l1[idx + 1]
        ry = y_a + 1
        rx = (x_a + x_b) // 2
        ox0 = outer_bounds[ry][0]
        cv.set(ox0, ry, wd[2] if ry < 51 else wd[1])
        cv.hspan(ry, ox0 + 1, rx + 2, wd[5])
        cv.set(ox0 + 2, ry, wd[6])
        cv.set(rx + 3, ry, wd[4])
        cv.set(rx + 4, ry, wd[1])

    # Left Pillar Ridge 2 (inner twisted heartwood rib curving up around hollow arch!)
    for y in range(30, 61):
        if y < 37:
            rx = 23 + (37 - y) // 2
        else:
            hx0 = HOLLOW_CONTOUR[y][0]
            rx = hx0 - 5
        cv.hspan(y, rx, rx + 2, wd[4])
        cv.set(rx, y, wd[5])
        if y >= 37:
            hx0 = HOLLOW_CONTOUR[y][0]
            cv.set(hx0 - 2, y, wd[2])
            cv.set(hx0 - 1, y, wd[0])  # crisp dark inner hollow bark rim
        # Dark bark fissure to left of Ridge 2
        cv.set(rx - 1, y, wd[1])

    # Gnarly knot whorl on left trunk (x=19..23, y=34..38)
    cv.stamp_ascii(18, 34, [
        ".LLM.",
        "LMSSD",
        "LSDML",
        ".DDM.",
    ], {"L": wd[5], "M": wd[4], "D": wd[2], "S": wd[0]})

    # Glowing cyan mana sap vein splitting diagonally down left pillar!
    for mx, my, mc in [
        (19, 41, gl[4]), (19, 42, gl[5]), (20, 43, gl[5]), (20, 44, gl[6]),
        (21, 45, gl[5]), (21, 46, gl[4]), (21, 47, gl[5]), (22, 48, gl[5]),
        (22, 49, gl[6]), (23, 50, gl[5]), (23, 51, gl[4]), (23, 52, gl[3]),
    ]:
        cv.set(mx - 1, my, wd[1])
        cv.set(mx, my, mc)

    # Right Pillar Flowing Vertical Bark Ridges (curving from upper-right arch down to roots)
    for y in range(28, 62):
        ox1 = outer_bounds[y][1]
        cv.set(ox1, y, wd[0])
        cv.hspan(y, ox1 - 2, ox1 - 1, wd[1])
        if y >= 37:
            hx1 = HOLLOW_CONTOUR[y][1]
            # Lit front-left bark rib of right trunk pillar
            cv.set(hx1 + 1, y, wd[1])
            cv.hspan(y, hx1 + 2, min(ox1 - 3, hx1 + 4), wd[4])
            if hx1 + 2 <= ox1 - 4:
                cv.set(hx1 + 2, y, wd[5] if y < 50 else wd[4])
            # Deep vertical bark fissure separating inner rib from outer flank
            if hx1 + 5 <= ox1 - 2:
                cv.set(hx1 + 5, y, wd[1])
            if hx1 + 6 <= ox1 - 3:
                cv.hspan(y, hx1 + 6, ox1 - 3, wd[3])
            if hx1 + 8 <= ox1 - 3:
                cv.set(hx1 + 8, y, wd[1])

    # Glowing cyan mana vein pulsing up right trunk fissure
    for mx, my, mc in [
        (57, 44, gl[3]), (57, 45, gl[5]), (58, 46, gl[5]), (58, 47, gl[4]),
        (58, 48, gl[5]), (59, 49, gl[6]), (59, 50, gl[5]), (60, 51, gl[4]),
        (60, 52, gl[3]),
    ]:
        cv.set(mx, my, mc)

    # Asymmetric Gnarled Deadwood Snag & Crystal Sprout on Right Flank (x=65..74, y=28..36)
    snag_rows = [
        (28, 71, 73, wd[5], wd[2]),
        (29, 70, 74, wd[5], wd[2]),
        (30, 68, 74, wd[4], wd[1]),
        (31, 67, 73, wd[4], wd[1]),
        (32, 66, 72, wd[4], wd[1]),
        (33, 65, 71, wd[3], wd[1]),
        (34, 65, 70, wd[3], wd[0]),
        (35, 65, 68, wd[2], wd[0]),
    ]
    for sy, sx0, sx1, c_top, c_bot in snag_rows:
        cv.hspan(sy, sx0, sx1, c_bot)
        cv.hspan(sy, sx0, max(sx0, sx1 - 2), c_top)
        cv.set(sx1, sy, wd[0])
    # Embedded glowing crystal shard sprouting cleanly from snag fork (solidly attached)
    cv.hspan(27, 71, 72, gl[6])
    cv.hspan(28, 70, 72, gl[5])
    cv.set(72, 29, gl[3])

    # Under-canopy cast shadow pocket & vertical/diagonal bark grain across upper trunk (y=27..41)
    for ux, uy0, uy1 in [
        (27, 27, 30), (31, 27, 29), (38, 27, 30), (43, 28, 33),
        (47, 28, 35), (51, 28, 37), (55, 28, 40), (59, 29, 42),
    ]:
        for uy in range(uy0, uy1 + 1):
            jx = ux + ((uy - uy0) // 3)
            cv.set(jx, uy, wd[1])
            if uy < uy1:
                cv.set(jx + 1, uy, wd[4] if jx < 52 else wd[3])
    # Dark under-foliage occlusion band directly under overhanging boughs
    cv.hspan(27, 17, 63, wd[0])
    cv.hspan(28, 17, 25, wd[1])
    cv.hspan(28, 43, 63, wd[1])
    cv.hspan(29, 48, 63, wd[1])
    # Secondary moss tuft clinging to upper-right bark shoulder
    cv.stamp_ascii(46, 31, [
        ".LL..",
        "LMMMD",
        ".DDD.",
    ], {"L": ms[4], "M": ms[3], "D": ms[2]})

    # 3. Projecting 3/4 Twisted Root-Arch Brow Shelf & Moss Blanket (x=24..55, y=28..39)
    # Top 3/4 horizontal shelf plane (y=29..33) + curving organic root-arch ribs (y=34..39)
    cv.stamp_ascii(26, 29, [
        "...HHLLLL...LLL.......",
        ".LLHHMMMMLLLMMMMLL....",
        "LLMMMMDDDDMMMMMMDDD...",
        ".DDMMMDDD..DDDDMDDD...",
    ], {"H": ms[5], "L": ms[4], "M": ms[3], "D": ms[2]})

    # Curved twisted wood brow beams wrapping over the skewed hollow apex (x=36..41)
    cv.hspan(33, 25, 34, wd[5])
    cv.hspan(34, 27, 36, wd[4])
    cv.hspan(35, 30, 39, wd[4])
    cv.hspan(36, 34, 42, wd[3])
    cv.hspan(34, 43, 52, wd[4])
    cv.hspan(35, 41, 49, wd[3])
    cv.hspan(36, 42, 47, wd[2])
    # Crisp dark under-arch outline following the skewed organic hollow curve!
    cv.hspan(36, 36, 41, wd[0])
    cv.hspan(37, 34, 35, wd[0])
    cv.hspan(37, 42, 43, wd[0])
    cv.set(33, 38, wd[0])
    cv.set(44, 38, wd[0])
    cv.set(32, 39, wd[0])
    cv.set(46, 39, wd[0])

    # Asymmetric hanging moss & heartwood tendril drooping over left side of hollow
    cv.vspan(32, 33, 38, ms[3])
    cv.set(32, 39, ms[2])
    cv.set(33, 35, ms[4])
    cv.vspan(43, 34, 37, ms[2])
    cv.set(43, 38, ms[1])

    # 4. Deep 3/4 Forward-Projecting Buttress Roots Overlapping Threshold Slab
    # (A) Inner-left buttress root sweeping diagonally forward-right onto stone threshold!
    left_claw = [
        (58, 20, 27),
        (59, 20, 28),
        (60, 20, 28),
        (61, 20, 29),
        (62, 21, 29),
        (63, 21, 30),
        (64, 21, 30),
        (65, 22, 31),
        (66, 22, 31),
        (67, 23, 31),
        (68, 24, 30),
        (69, 25, 29),
        (70, 26, 28),
    ]
    for ry, rx0, rx1 in left_claw:
        cv.hspan(ry, rx0, rx1, wd[3])
        cv.set(rx0, ry, wd[2])
        cv.hspan(ry, rx0 + 1, min(rx0 + 3, rx1 - 1), wd[5])
        cv.set(rx0 + 2, ry, wd[6] if ry < 67 else cd[5])
        cv.set(rx1 - 1, ry, wd[2])
        cv.set(rx1, ry, wd[0])
    cv.hspan(71, 26, 29, wd[0])
    cv.set(30, 70, wd[0])
    cv.set(31, 69, wd[0])

    # (B) Outer-left colossal forward buttress root sweeping to y=73 (x=7..19)
    outer_left_root = [
        (57, 9, 19),
        (58, 9, 19),
        (59, 8, 19),
        (60, 8, 18),
        (61, 8, 18),
        (62, 7, 18),
        (63, 7, 17),
        (64, 7, 17),
        (65, 7, 17),
        (66, 7, 17),
        (67, 8, 17),
        (68, 8, 16),
        (69, 8, 16),
        (70, 9, 16),
        (71, 9, 15),
        (72, 10, 15),
        (73, 10, 14),
    ]
    for ry, rx0, rx1 in outer_left_root:
        cv.hspan(ry, rx0, rx1, wd[3])
        cv.set(rx0, ry, wd[2] if ry < 67 else wd[1])
        cv.hspan(ry, rx0 + 1, min(rx0 + 3, rx1 - 1), wd[5])
        if ry < 69:
            cv.set(rx0 + 2, ry, wd[6])
        cv.set(rx1 - 1, ry, wd[1])
        cv.set(rx1, ry, wd[0])
    cv.stamp_ascii(9, 59, [".HL..", "LMMMD", ".DDD."], {"H": ms[5], "L": ms[4], "M": ms[3], "D": ms[2]})

    # (C) Inner-right buttress root claw gripping right threshold flagstones (x=49..59, y=59..69)
    right_claw = [
        (59, 53, 60),
        (60, 52, 60),
        (61, 52, 60),
        (62, 51, 59),
        (63, 51, 59),
        (64, 50, 58),
        (65, 50, 58),
        (66, 50, 57),
        (67, 51, 57),
        (68, 52, 56),
        (69, 53, 55),
    ]
    for ry, rx0, rx1 in right_claw:
        cv.hspan(ry, rx0, rx1, wd[2])
        cv.set(rx0, ry, wd[1])
        cv.hspan(ry, rx0 + 1, min(rx0 + 3, rx1 - 1), wd[4] if ry < 66 else wd[5])
        cv.set(rx1 - 1, ry, wd[1])
        cv.set(rx1, ry, wd[0])
    cv.hspan(70, 52, 56, wd[0])

    # (D) Outer-right sweeping root spur (x=60..73, y=56..72)
    outer_right_root = [
        (56, 60, 69),
        (57, 60, 70),
        (58, 61, 70),
        (59, 61, 71),
        (60, 61, 71),
        (61, 62, 72),
        (62, 62, 72),
        (63, 62, 73),
        (64, 63, 73),
        (65, 63, 73),
        (66, 63, 72),
        (67, 63, 72),
        (68, 64, 71),
        (69, 64, 71),
        (70, 65, 70),
        (71, 65, 69),
        (72, 66, 68),
    ]
    for ry, rx0, rx1 in outer_right_root:
        cv.hspan(ry, rx0, rx1, wd[2])
        cv.hspan(ry, rx0 + 1, min(rx0 + 3, rx1 - 2), wd[4])
        cv.hspan(ry, max(rx0 + 2, rx1 - 2), rx1 - 1, wd[1])
        cv.set(rx1, ry, wd[0])

    # 5. Diagonal Faceted 3/4 Mana Crystal Prisms Erupting from Roots (style-sheet match!)
    crystal_cmap = {
        "W": cw5,
        "H": gl[6],
        "L": gl[5],
        "T": te[4],
        "M": gl[4],
        "D": gl[3],
        "S": gl[2],
        "K": gl[1],
    }
    # Left angled diagonal crystal cluster jutting up-left at 45-deg (x=9..22, y=59..72)
    left_crystal = [
        ".WH..........",
        "WHHL.........",
        "HLLMD........",
        ".HLLMDK..WH..",
        "..LLMMDKWHLD.",
        "...LMMMDHLLDK",
        "..WTLLMDLLMMD",
        ".WHLLMDKSLLSD",
        "WHLLMMDKSLLSK",
        ".HLLMDK..LSK.",
        "..LMSDK..KK..",
        "...KSK.......",
    ]
    cv.stamp_ascii(10, 60, left_crystal, crystal_cmap)

    # Right angled diagonal crystal prism cluster jutting up-right (x=61..74, y=58..70)
    right_crystal = [
        ".........WH..",
        "........WHLD.",
        "...WH..HLLMDK",
        "..WHLDHLLMMDK",
        ".WHLLDLLMMMDK",
        ".HLLMDLLMSDK.",
        "..TLMDKSSDK..",
        "...LSDK.KK...",
        "...KSK.......",
    ]
    cv.stamp_ascii(61, 59, right_crystal, crystal_cmap)


def draw_stepped_tuft_canopy(cv: PixelCanvas, pal: LockedPalette) -> None:
    """Sculpt asymmetric colossal canopy using ONLY stepped 2-5px diagonal/fan leaf-tuft stamps."""
    f = [pal.c("foliage", i) for i in range(7)]
    wd = [pal.c("wood", i) for i in range(7)]
    ms = [pal.c("moss", i) for i in range(6)]
    te = [pal.c("teal", i) for i in range(6)]
    gl = [pal.c("glass", i) for i in range(7)]

    c_deep = make_tuft_cmap(pal, "deep")
    c_low = make_tuft_cmap(pal, "low")
    c_mid = make_tuft_cmap(pal, "mid")
    c_sun = make_tuft_cmap(pal, "sun")
    c_apex = make_tuft_cmap(pal, "apex")

    # 1. Supporting Gnarled Upper Branches Reaching Up Into Dark Under-Canopy Gaps
    for dy, (x0, x1) in enumerate([(15, 24), (13, 22), (12, 20), (11, 18)]):
        cv.hspan(24 + dy, x0, x1, wd[2])
        cv.hspan(24 + dy, x0, x0 + 2, wd[4])
    for dy, (x0, x1) in enumerate([(53, 62), (55, 64), (57, 66), (59, 67)]):
        cv.hspan(23 + dy, x0, x1, wd[1])
        cv.hspan(23 + dy, x0, x0 + 2, wd[3])

    # 2. Solid interior foliage core behind overlapping boughs (eliminates accidental pinholes
    # while keeping outer silhouette 100% controlled by serrated tuft stamps!)
    core_spans = [
        (24, 42),  # 8
        (16, 44),  # 9
        (14, 62),  # 10
        (12, 65),  # 11
        (10, 67),  # 12
        (9, 69),   # 13
        (8, 70),   # 14
        (8, 71),   # 15
        (8, 71),   # 16
        (8, 72),   # 17
        (7, 72),   # 18
        (7, 72),   # 19
        (6, 73),   # 20
        (6, 73),   # 21
        (6, 73),   # 22
        (5, 73),   # 23
        (5, 73),   # 24
        (5, 72),   # 25
        (5, 71),   # 26
        (5, 53),   # 27
        (5, 25),   # 28
        (5, 22),   # 29
        (5, 19),   # 30
        (6, 18),   # 31
    ]
    cv.fill_rows(8, core_spans, f[1])
    # Carve crisp asymmetric V-notch sky gap between main apex and right sub-crown!
    for ny, nx0, nx1 in [(8, 43, 52), (9, 44, 51), (10, 45, 49), (11, 46, 48)]:
        for nx in range(nx0, nx1 + 1):
            cv.set(nx, ny, None)

    # 3. BOUGH TIER 1: Deep Back-Right & Under-Crown Mass (x=46..76, y=18..34)
    for ox, oy, tmpl, cm in [
        (47, 20, TUFT_UNDER_BOUGH, c_deep),
        (55, 19, TUFT_UNDER_BOUGH, c_deep),
        (62, 19, TUFT_RIGHT_SPUR, c_low),
        (66, 22, TUFT_RIGHT_SPUR, c_low),
        (57, 24, TUFT_CASCADE, c_deep),
        (64, 25, TUFT_CASCADE, c_low),
        (50, 24, TUFT_UNDER_BOUGH, c_deep),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # 4. BOUGH TIER 2: Asymmetric Cascading Lower-Left Bough (x=3..27, y=19..41)
    for ox, oy, tmpl, cm in [
        (13, 22, TUFT_UNDER_BOUGH, c_deep),
        (19, 23, TUFT_UNDER_BOUGH, c_deep),
        (4, 21, TUFT_LEFT_SPUR, c_mid),
        (10, 21, TUFT_CROWN_DOME, c_mid),
        (3, 26, TUFT_LEFT_SPUR, c_mid),
        (9, 27, TUFT_CASCADE, c_low),
        (16, 26, TUFT_CASCADE, c_low),
        (4, 31, TUFT_CASCADE, c_low),
        (11, 32, TUFT_CLUSTER_SM, c_low),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # Hanging mossy foliage tendrils below left cascade (macro-asymmetry!)
    cv.vspan(6, 36, 40, f[1])
    cv.set(6, 41, f[0])
    cv.set(7, 37, ms[2])
    cv.vspan(12, 37, 41, f[1])
    cv.set(12, 42, f[0])
    cv.set(11, 38, f[2])

    # 5. BOUGH TIER 3: Right-Upper Stepped Sub-Crown (x=48..75, y=7..25)
    for ox, oy, tmpl, cm in [
        (50, 14, TUFT_UNDER_BOUGH, c_deep),
        (58, 15, TUFT_UNDER_BOUGH, c_low),
        (52, 7, TUFT_FAN_A, c_sun),
        (59, 8, TUFT_FAN_B, c_sun),
        (48, 11, TUFT_LEFT_SPUR, c_sun),
        (54, 11, TUFT_CROWN_DOME, c_mid),
        (64, 12, TUFT_RIGHT_SPUR, c_mid),
        (66, 16, TUFT_RIGHT_SPUR, c_low),
        (52, 16, TUFT_FAN_B, c_low),
        (59, 17, TUFT_CASCADE, c_low),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # 6. BOUGH TIER 4: Broad Sunlit Left-Upper Bough Shelf (x=6..34, y=8..25)
    for ox, oy, tmpl, cm in [
        (15, 16, TUFT_UNDER_BOUGH, c_deep),
        (23, 17, TUFT_UNDER_BOUGH, c_deep),
        (12, 8, TUFT_FAN_A, c_apex),
        (18, 9, TUFT_FAN_B, c_sun),
        (7, 12, TUFT_LEFT_SPUR, c_apex),
        (13, 12, TUFT_CROWN_DOME, c_sun),
        (5, 16, TUFT_LEFT_SPUR, c_sun),
        (11, 17, TUFT_FAN_A, c_mid),
        (18, 16, TUFT_FAN_B, c_mid),
        (14, 20, TUFT_CASCADE, c_low),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # 7. BOUGH TIER 5: Central 3/4 Overhanging Brow Bough (x=22..54, y=14..31)
    for ox, oy, tmpl, cm in [
        (24, 21, TUFT_UNDER_BOUGH, c_deep),
        (34, 21, TUFT_UNDER_BOUGH, c_deep),
        (43, 21, TUFT_UNDER_BOUGH, c_deep),
        (22, 16, TUFT_FAN_A, c_sun),
        (29, 14, TUFT_FAN_B, c_sun),
        (36, 17, TUFT_FAN_A, c_sun),
        (43, 16, TUFT_RIGHT_SPUR, c_mid),
        (21, 20, TUFT_LEFT_SPUR, c_mid),
        (27, 20, TUFT_CROWN_DOME, c_mid),
        (37, 20, TUFT_CROWN_DOME, c_mid),
        (46, 21, TUFT_RIGHT_SPUR, c_low),
        (25, 24, TUFT_CASCADE, c_low),
        (34, 24, TUFT_CASCADE, c_low),
        (42, 24, TUFT_CLUSTER_SM, c_low),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # 8. BOUGH TIER 6: Main Colossal Apex Crown (shifted left-of-center x=19..47, y=2..17)
    for ox, oy, tmpl, cm in [
        (23, 11, TUFT_UNDER_BOUGH, c_deep),
        (33, 11, TUFT_UNDER_BOUGH, c_deep),
        (26, 2, TUFT_FAN_A, c_apex),
        (33, 3, TUFT_FAN_B, c_apex),
        (20, 5, TUFT_LEFT_SPUR, c_apex),
        (27, 5, TUFT_CROWN_DOME, c_apex),
        (37, 6, TUFT_RIGHT_SPUR, c_sun),
        (18, 9, TUFT_LEFT_SPUR, c_apex),
        (24, 9, TUFT_FAN_B, c_sun),
        (31, 9, TUFT_FAN_A, c_sun),
        (38, 10, TUFT_RIGHT_SPUR, c_mid),
        (28, 12, TUFT_CLUSTER_SM, c_mid),
    ]:
        cv.stamp_ascii(ox, oy, tmpl, cm)

    # 9. Diagonal Stepped Branch-Cleft Crevices (Keyaki Y-clefts, max 3px per step so zero flat bars!)
    cleft_steps = [
        # Under apex crown
        (25, 14, 3), (28, 15, 3), (34, 14, 3), (37, 15, 3), (41, 14, 2),
        # Between left-upper shelf and lower-left cascade
        (8, 22, 3), (11, 23, 3), (16, 22, 3), (19, 23, 2),
        # Between right-upper crown and back-right bough
        (53, 21, 3), (56, 22, 3), (62, 21, 3), (65, 22, 3),
    ]
    for cx, cy, cw in cleft_steps:
        cv.hspan(cy, cx, cx + cw - 1, f[0])
        cv.hspan(cy - 1, cx + 1, cx + cw - 1, f[1])

    # 10. Subtle Mana-Infused Canopy Crystal/Blossom Glints (2x2 stepped clusters)
    for bx, by in [(22, 18), (47, 19), (60, 14)]:
        cv.set(bx, by, te[5])
        cv.set(bx + 1, by, gl[5])
        cv.set(bx, by + 1, te[3])
        cv.set(bx + 1, by + 1, te[2])

    # 11. Open Top-Left Material Sel-Out & Crisp Bottom-Right Tinted Contour Pass
    snap = [row[:] for row in cv.px]
    for y in range(1, 43):
        for x in range(1, cv.w - 1):
            cur = snap[y][x]
            if cur is None or cur not in f:
                continue
            up_empty = snap[y - 1][x] is None
            left_empty = snap[y][x - 1] is None
            down_empty = snap[y + 1][x] is None
            right_empty = snap[y][x + 1] is None

            if (up_empty or left_empty) and not (down_empty or right_empty):
                if cur in (f[0], f[1]):
                    cv.set(x, y, f[3] if (x < 44 and y < 22) else f[2])
            elif down_empty or right_empty:
                if down_empty and right_empty:
                    cv.set(x, y, f[0])
                elif down_empty and y > 14:
                    cv.set(x, y, f[0] if x > 22 else f[1])


def remove_isolated_specks(cv: PixelCanvas) -> None:
    """Clean any 1px disconnected orphan pixels so every silhouette cluster is >=2px coherent."""
    for _ in range(2):
        snap = [row[:] for row in cv.px]
        for y in range(cv.h):
            for x in range(cv.w):
                if snap[y][x] is None:
                    continue
                nbrs = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < cv.w and 0 <= ny < cv.h and snap[ny][nx] is not None:
                        nbrs += 1
                if nbrs == 0:
                    cv.set(x, y, None)


def build_sprite() -> Image.Image:
    pal = LockedPalette(PALETTE_PATH)
    cv = PixelCanvas(80, 80, pal)

    draw_threshold_and_shadow(cv, pal)
    draw_recessed_rift_cavern(cv, pal)
    draw_trunk_arch_and_roots(cv, pal)
    draw_stepped_tuft_canopy(cv, pal)
    remove_isolated_specks(cv)

    return cv.to_image()


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    im.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({im.width}x{im.height})")


if __name__ == "__main__":
    main()
