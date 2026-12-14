#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw for hg-w05-arch-crystal-canopy (96x80 px = 6x5 tiles).

Key architectural & pixel-craft fixes over rejected flat-elevation/balloon draft:
1. True 3/4 staggered depth:
   - Foreground left pier sits forward (y_shadow=77..78) on a beveled 3/4 stone/root
     plinth with visible lit top plane, 1px front bevel lip, textured front masonry,
     and shaded inner-right return face.
   - Recessed right pier sits 7px further back in 3/4 depth (y_shadow=70..71) on its
     own beveled 3/4 stone plinth showing top plane, lit-bevel left inner return, and
     front masonry face.
   - Archway shows a visible 3/4 top timber bridge plane (at the parted crown),
     gnarled front arch brow, a 5-6px thick recessed dark inner-arch vault ceiling
     (soffit) and recessed dark inner jamb/back walls along the portal tunnel.
2. Beveled 3/4 mana crystal clusters:
   - Asymmetric 3-facet crystal prisms (crisp 3/4 top/chisel bevel facet, sunlit
     upper-left cyan/teal facet, shaded lower-right sapphire facet, material sel-out).
3. Irregular stepped 2-5px leaf-tuft canopy (zero smooth radial blobs or ellipses):
   - Solid deep-foliage interior bed (zero accidental pinhole gaps) crowned with
     multi-tiered chunky stepped 2-5px leaf-tuft cluster stamps, ragged under-bough
     shadow crevices, and open top-left material-tinted sel-out.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

W, H = 96, 80

REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
OUT_PATH = Path(__file__).resolve().parent / "pieces" / "hg-w05-arch-crystal-canopy.png"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def load_ramps() -> dict[str, list[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for k, vals in data["ramps"].items():
        ramps[k] = [hex_to_rgb(v) for v in vals]
    return ramps


class PixelCanvas:
    """Strict binary-alpha, palette-locked integer pixel canvas (zero anti-aliasing)."""

    def __init__(self, width: int, height: int, allowed: set[tuple[int, int, int]]) -> None:
        self.w = width
        self.h = height
        self.allowed = allowed
        self.buf: list[tuple[int, int, int] | None] = [None] * (width * height)

    def set_px(self, x: int, y: int, rgb: tuple[int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is not None and rgb not in self.allowed:
                raise ValueError(f"Palette violation: {rgb}")
            self.buf[y * self.w + x] = rgb

    def get_px(self, x: int, y: int) -> tuple[int, int, int] | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return None

    def hspan(self, y: int, x0: int, x1: int, rgb: tuple[int, int, int]) -> None:
        if not (0 <= y < self.h):
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.set_px(x, y, rgb)

    def rect(self, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None:
        for yy in range(y, y + h):
            self.hspan(yy, x, x + w - 1, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        """Integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set_px(x, y, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[int, int]], rgb: tuple[int, int, int]) -> None:
        """Integer scanline polygon fill (crisp stepped pixel edges, zero AA)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(xs[k])
                xb = int(round(xs[k + 1]))
                if xb >= xa:
                    self.hspan(y, xa, xb, rgb)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], rgb)

    def stamp_ascii(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        cmap: dict[str, tuple[int, int, int]],
        *,
        flip_x: bool = False,
    ) -> None:
        """Stamp an explicit hand-pixelated cluster grid."""
        for dy, row in enumerate(rows):
            s = row[::-1] if flip_x else row
            for dx, ch in enumerate(s):
                if ch == "." or ch == " ":
                    continue
                rgb = cmap.get(ch)
                if rgb is not None:
                    self.set_px(ox + dx, oy + dy, rgb)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            off = y * self.w
            for x in range(self.w):
                c = self.buf[off + x]
                if c is not None:
                    px[x, y] = (c[0], c[1], c[2], 255)
        return im


# ---------------------------------------------------------------------------
# Hand-authored chunky 3D stepped 2-5px leaf-tuft & crystal cluster stamps
# Modeled on mc-c-city-tree-keyaki.png & hg-w05-tree-crystal-maple.png:
# jagged multi-directional leaf teeth, internal notch crevices, zero balloons.
# ---------------------------------------------------------------------------

CLUMP_CROWN_LARGE = [
    "....3443..33....",
    "..34565433443...",
    ".3566544345432..",
    ".35544332343321.",
    "3444322332232210",
    "3433221232112100",
    ".23211012100100.",
    "..1100..100.....",
]

CLUMP_CROWN_SPIRE = [
    "...3443.....",
    "..356653.33.",
    ".35655433443",
    "345543323432",
    "344332122321",
    ".23321012210",
    ".122100.1100",
    "..100....00.",
]

CLUMP_BOUGH_LEFT = [
    "...3454..343..",
    ".345654334542.",
    "35554332344321",
    "34443223332210",
    "24332112221100",
    ".222100121000.",
    "..110...100...",
]

CLUMP_BOUGH_RIGHT = [
    "..3443..332...",
    ".345443234321.",
    "34443221333210",
    "23332212222100",
    "23321101211000",
    ".121100.11000.",
    "..010....000..",
]

CLUMP_TUFT_COMPACT = [
    "..3454..33.",
    ".3554433431",
    "34433223321",
    "23322112210",
    ".1221001100",
    "..100...00.",
]

CLUMP_UNDER_SHADE = [
    "...2332..221..",
    ".233432223321.",
    "23332211222100",
    "12221100121000",
    ".11100...1000.",
    "..000.....00..",
]

CLUMP_HANG_SPRAY = [
    ".3443..",
    "345431.",
    "3443210",
    ".233210",
    ".12321.",
    "..1210.",
    "...10..",
]

TUFT_MOSS_PAD = [
    ".34432.",
    "3455431",
    ".233210",
]


def draw_grounded_plinths(cv: PixelCanvas, R: dict[str, list[tuple[int, int, int]]]) -> None:
    ink = R["ink"]
    st = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]

    # ------------------------------------------------------------------
    # 1. RIGHT RECESSED PLINTH (set back 7px in Y: y=58..69, shadow=70..71)
    # Shows: 3/4 Top surface + Left inner side face + Front masonry face
    # ------------------------------------------------------------------
    cv.hspan(70, 58, 90, ink[0])
    cv.hspan(71, 60, 89, ink[0])
    cv.set_px(58, 70, ink[1])
    cv.set_px(90, 70, ink[1])
    cv.set_px(60, 71, ink[1])
    cv.set_px(89, 71, ink[1])

    # Left inner return face of right plinth (x=59..64, y=59..69)
    cv.poly([(59, 60), (64, 62), (64, 69), (59, 67)], st[1])
    cv.poly([(60, 60), (63, 62), (63, 68), (60, 66)], st[2])
    cv.line(59, 64, 64, 66, st[0])
    cv.line(60, 60, 63, 62, st[4])

    # Front vertical face of right plinth (x=64..89, y=62..69)
    cv.rect(64, 62, 25, 8, st[2])
    cv.hspan(69, 64, 88, st[0])
    cv.hspan(68, 65, 88, st[1])
    cv.rect(86, 62, 3, 7, st[1])
    cv.line(88, 62, 88, 69, st[0])
    # 1px top-front bevel lip
    cv.hspan(62, 64, 86, st[5])
    cv.hspan(62, 66, 73, st[6])
    # Stepped 2-4px masonry block clusters
    for jx in (71, 79):
        cv.line(jx, 63, jx, 68, st[1])
        cv.set_px(jx + 1, 63, st[4])
    cv.hspan(65, 65, 85, st[1])
    cv.rect(66, 63, 4, 2, st[3])
    cv.rect(73, 63, 5, 2, st[3])
    cv.rect(67, 66, 3, 2, fl[3])
    cv.rect(75, 66, 4, 2, st[2])
    cv.rect(81, 63, 4, 2, fl[2])

    # Visible 3/4 TOP surface plane of right plinth (y=58..61)
    cv.poly([(62, 58), (85, 58), (88, 61), (64, 61)], st[4])
    cv.hspan(58, 62, 84, st[3])
    cv.hspan(59, 63, 78, st[5])
    cv.hspan(60, 64, 74, st[5])
    cv.rect(79, 59, 5, 2, st[3])
    cv.line(73, 58, 75, 61, st[2])

    cv.stamp_ascii(
        63,
        60,
        TUFT_MOSS_PAD,
        {"0": ms[0], "1": ms[1], "2": ms[2], "3": ms[3], "4": ms[4], "5": ms[5]},
    )

    # ------------------------------------------------------------------
    # 2. LEFT FOREGROUND PLINTH (forward: y=65..76, shadow=77..78)
    # Shows: Wide 3/4 Top surface + Front masonry face + Shaded right-inner face
    # ------------------------------------------------------------------
    cv.hspan(77, 5, 36, ink[0])
    cv.hspan(78, 7, 35, ink[0])
    cv.set_px(5, 77, ink[1])
    cv.set_px(36, 77, ink[1])
    cv.set_px(7, 78, ink[1])
    cv.set_px(35, 78, ink[1])

    # Shaded right-inner receding side face of left plinth (x=30..35, y=66..76)
    cv.poly([(30, 69), (35, 66), (35, 74), (30, 76)], st[1])
    cv.poly([(31, 70), (35, 67), (35, 74), (31, 76)], st[0])
    cv.line(30, 72, 35, 70, st[0])
    cv.line(31, 68, 34, 66, st[3])

    # Front vertical masonry face (x=7..30, y=69..76)
    cv.rect(7, 69, 24, 8, st[2])
    cv.hspan(76, 7, 30, st[0])
    cv.hspan(75, 8, 29, st[1])
    # 1px bright bevel lip along front top edge
    cv.hspan(69, 8, 29, st[5])
    cv.hspan(69, 9, 19, st[6])
    cv.set_px(21, 69, st[3])
    # Masonry block clusters
    cv.hspan(72, 8, 29, st[1])
    for jx in (15, 23):
        cv.line(jx, 70, jx, 72, st[1])
    cv.line(19, 73, 19, 75, st[1])
    cv.rect(9, 70, 5, 2, st[4])
    cv.rect(16, 70, 6, 2, st[3])
    cv.rect(24, 70, 5, 2, fl[2])
    cv.rect(10, 73, 4, 2, st[3])
    cv.rect(14, 73, 4, 2, st[2])
    cv.rect(20, 73, 5, 2, fl[3])
    cv.rect(26, 73, 3, 2, st[1])

    # Visible 3/4 TOP surface plane of left plinth (y=65..68)
    cv.poly([(11, 65), (32, 65), (35, 66), (30, 68), (8, 68)], st[4])
    cv.hspan(65, 11, 31, st[3])
    cv.hspan(66, 10, 28, st[5])
    cv.hspan(67, 9, 24, st[5])
    cv.hspan(68, 8, 20, st[6])
    cv.line(18, 65, 16, 68, st[2])
    cv.line(26, 65, 25, 68, st[2])

    cv.stamp_ascii(
        22,
        67,
        TUFT_MOSS_PAD,
        {"0": ms[0], "1": ms[1], "2": ms[2], "3": ms[3], "4": ms[4], "5": ms[5]},
    )


def draw_arch_structure_34(cv: PixelCanvas, R: dict[str, list[tuple[int, int, int]]]) -> None:
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    gl = R["glass"]
    tl = R["teal"]
    ms = R["moss"]

    # ------------------------------------------------------------------
    # LAYER A: RECESSED DARK BACK WALL & INNER-ARCH VAULT CEILING (SOFFIT)
    # ------------------------------------------------------------------
    # 1. Left pier recessed rear buttress / inner tunnel wall (x=25..34, y=39..67)
    left_inner_wall = [
        (25, 39),
        (33, 41),
        (32, 51),
        (33, 60),
        (34, 67),
        (28, 67),
        (25, 55),
    ]
    cv.poly(left_inner_wall, dw[1])
    cv.line(33, 42, 32, 51, dw[0])
    cv.line(32, 51, 34, 66, dw[0])
    cv.line(29, 43, 29, 65, dw[2])
    cv.line(30, 46, 31, 63, wd[1])
    # Subtle glowing mana vein inside left tunnel wall
    cv.line(31, 48, 30, 55, gl[2])
    cv.set_px(31, 50, gl[3])
    cv.set_px(30, 52, gl[4])

    # 2. Right pier visible 3/4 inner tunnel wall (jamb facing left-front, x=58..67, y=36..60)
    right_inner_wall = [
        (58, 38),
        (66, 36),
        (67, 60),
        (60, 60),
        (59, 49),
    ]
    cv.poly(right_inner_wall, dw[2])
    cv.poly([(58, 39), (62, 38), (62, 59), (60, 60), (59, 49)], dw[1])
    cv.line(58, 39, 59, 50, dw[0])
    cv.line(59, 50, 60, 60, dw[0])
    cv.line(63, 39, 64, 59, wd[2])
    cv.line(65, 38, 65, 59, wd[1])
    cv.line(61, 44, 62, 53, gl[2])
    cv.line(62, 46, 62, 50, gl[4])
    cv.set_px(62, 48, tl[4])

    # 3. Recessed Inner-Arch Ceiling Thickness (Vault Soffit Band, y=32..46, x=27..63)
    soffit_poly = [
        (27, 41),
        (34, 35),
        (45, 32),
        (56, 33),
        (62, 38),
        (59, 44),
        (53, 40),
        (45, 39),
        (36, 41),
        (31, 46),
    ]
    cv.poly(soffit_poly, dw[2])
    # Recessed back-wall shadow band along the rear edge of the tunnel vault
    cv.poly(
        [(30, 44), (36, 39), (45, 37), (53, 38), (60, 42), (59, 44), (53, 40), (45, 39), (36, 41), (31, 46)],
        dw[1],
    )
    # Clean continuous dark back-arch opening rim
    cv.line(31, 46, 36, 41, dw[0])
    cv.line(36, 41, 45, 39, dw[0])
    cv.line(45, 39, 53, 40, dw[0])
    cv.line(53, 40, 59, 44, dw[0])
    # Sculpted 3/4 vault timber ribs & keystone cyan bounce glow on ceiling thickness
    for rx0, ry0, rx1, ry1 in ((34, 38, 36, 40), (39, 35, 40, 38), (51, 35, 52, 38), (56, 37, 57, 40)):
        cv.line(rx0, ry0, rx1, ry1, dw[4])
    cv.hspan(36, 43, 49, gl[2])
    cv.hspan(37, 44, 48, gl[3])
    cv.set_px(38, 37, dw[3])
    cv.set_px(53, 37, dw[3])

    # ------------------------------------------------------------------
    # LAYER B: FRONT 3/4 ARCH TRUNKS, ORGANIC BARK & TOP LINTEL BRIDGE
    # ------------------------------------------------------------------
    # 1. Right Pier Front Trunk (recessed: x=65..82, y=31..60)
    right_trunk = [
        (65, 33),
        (75, 30),
        (82, 32),
        (80, 45),
        (81, 55),
        (83, 60),
        (65, 60),
        (66, 47),
    ]
    cv.poly(right_trunk, wd[2])
    cv.poly([(77, 32), (82, 32), (80, 45), (81, 55), (83, 60), (77, 60)], wd[1])
    cv.line(81, 33, 80, 45, wd[0])
    cv.line(80, 45, 83, 60, wd[0])
    # Crisp 3/4 corner ridge separating right pier's inner left jamb from front face
    cv.line(65, 34, 66, 47, wd[4])
    cv.line(66, 47, 65, 59, cd[3])
    # Organic gnarled diagonal/stepped bark strands (not boxy rectangles)
    cv.line(68, 35, 69, 44, cd[3])
    cv.line(69, 36, 70, 45, wd[4])
    cv.line(70, 46, 68, 57, wd[4])
    cv.line(71, 47, 69, 57, wd[3])
    cv.line(73, 34, 72, 46, wd[3])
    cv.line(74, 35, 73, 47, wd[4])
    cv.line(75, 47, 76, 58, wd[3])
    cv.line(72, 36, 71, 57, wd[1])
    cv.line(76, 35, 77, 58, wd[0])
    # Root claws gripping right plinth top plane
    cv.poly([(65, 58), (69, 58), (67, 62), (64, 61)], wd[3])
    cv.poly([(72, 58), (76, 58), (78, 62), (74, 62)], wd[2])
    cv.set_px(66, 61, cd[4])
    cv.set_px(75, 61, wd[4])
    # Glowing mana rift vein winding up right trunk
    cv.line(71, 58, 70, 49, gl[3])
    cv.line(70, 49, 67, 39, gl[4])
    cv.set_px(70, 52, gl[5])
    cv.set_px(69, 45, tl[5])

    # 2. Left Pier Foreground Trunk (forward: x=11..29, y=34..68)
    left_trunk = [
        (13, 35),
        (26, 34),
        (28, 46),
        (27, 58),
        (29, 67),
        (11, 68),
        (13, 55),
        (14, 44),
    ]
    cv.poly(left_trunk, wd[3])
    cv.poly([(13, 36), (19, 35), (18, 56), (15, 67), (11, 68), (13, 55), (14, 44)], wd[4])
    cv.line(14, 38, 13, 55, wd[2])
    cv.line(13, 55, 11, 67, wd[2])
    cv.poly([(24, 36), (27, 36), (28, 48), (27, 60), (29, 67), (25, 67)], wd[1])
    cv.line(27, 41, 28, 66, wd[0])

    # Organic flowing gnarled bark strands curving up into the arch haunch
    for sx, sy, ex, ey, col in (
        (15, 65, 16, 53, cd[4]),
        (16, 65, 17, 52, wd[5]),
        (16, 51, 18, 39, cd[4]),
        (17, 50, 19, 38, cd[3]),
        (14, 63, 15, 45, cd[3]),
        (18, 66, 20, 41, wd[1]),
        (20, 64, 21, 52, wd[4]),
        (21, 51, 23, 38, wd[4]),
        (23, 66, 24, 40, wd[1]),
    ):
        cv.line(sx, sy, ex, ey, col)
    # Gnarled bark knot hollow
    cv.rect(19, 46, 2, 3, wd[0])
    cv.set_px(19, 45, cd[4])
    cv.set_px(18, 47, cd[3])

    # Foreground roots gripping over left plinth's 3/4 top & front lip
    cv.poly([(11, 65), (15, 65), (13, 71), (10, 70)], wd[4])
    cv.line(13, 67, 12, 70, cd[4])
    cv.poly([(18, 66), (22, 66), (23, 71), (20, 71)], wd[3])
    cv.set_px(21, 70, wd[4])
    cv.poly([(25, 66), (29, 66), (29, 69), (26, 69)], wd[1])

    # Glowing mana rift vein ascending foreground left trunk
    cv.line(17, 66, 19, 55, gl[4])
    cv.line(19, 55, 22, 43, gl[5])
    cv.line(22, 43, 29, 35, gl[4])
    cv.set_px(18, 60, gl[6])
    cv.set_px(20, 50, tl[5])
    cv.set_px(24, 40, gl[6])

    # 3. 3/4 Arch Lintel Timber Bridge (Top Plane + Front Brow, x=23..70, y=25..39)
    arch_top_plane = [
        (25, 32),
        (35, 26),
        (47, 25),
        (58, 26),
        (68, 30),
        (65, 33),
        (56, 30),
        (46, 29),
        (35, 30),
        (27, 35),
    ]
    cv.poly(arch_top_plane, cd[4])
    cv.hspan(26, 38, 55, cd[5])
    cv.hspan(27, 35, 57, wd[5])
    cv.hspan(28, 36, 54, cd[3])

    arch_front_brow = [
        (23, 35),
        (34, 29),
        (46, 28),
        (57, 29),
        (67, 33),
        (64, 37),
        (56, 34),
        (46, 33),
        (35, 35),
        (26, 40),
    ]
    cv.poly(arch_front_brow, wd[3])
    # Clean 1px top-front bevel lip along arch brow
    cv.line(25, 34, 35, 29, cd[5])
    cv.line(35, 29, 47, 28, cd[5])
    cv.line(47, 28, 57, 29, wd[5])
    # Clean dark underside edge between front brow and recessed vault soffit
    cv.line(26, 40, 35, 35, wd[1])
    cv.line(35, 35, 46, 33, wd[1])
    cv.line(46, 33, 56, 34, wd[1])
    cv.line(56, 34, 64, 37, wd[0])
    # Bark texture & glowing mana conduit across arch brow
    cv.hspan(31, 37, 43, wd[4])
    cv.hspan(31, 49, 55, wd[2])
    cv.line(31, 34, 41, 31, gl[4])
    cv.line(51, 31, 60, 33, gl[3])
    cv.set_px(38, 32, gl[6])
    cv.set_px(53, 32, gl[5])

    # Gnarled upper branches forking up into canopy crevices
    cv.poly([(27, 31), (31, 22), (35, 23), (31, 32)], wd[2])
    cv.line(28, 30, 31, 23, wd[4])
    cv.poly([(57, 29), (62, 21), (66, 22), (61, 31)], wd[1])
    cv.line(58, 28, 62, 22, wd[3])

    # Moss pads resting on the 3/4 top plane of the arch bridge
    cv.stamp_ascii(
        34,
        26,
        TUFT_MOSS_PAD,
        {"0": ms[0], "1": ms[1], "2": ms[2], "3": ms[3], "4": ms[4], "5": ms[5]},
    )
    cv.stamp_ascii(
        52,
        27,
        TUFT_MOSS_PAD,
        {"0": ms[0], "1": ms[1], "2": ms[2], "3": ms[3], "4": ms[4], "5": ms[5]},
        flip_x=True,
    )


def draw_crystal_prism_34(
    cv: PixelCanvas,
    R: dict[str, list[tuple[int, int, int]]],
    *,
    base_xy: tuple[int, int],
    tip_xy: tuple[int, int],
    half_w: int,
    tint_teal: bool = False,
) -> None:
    """Draw a chunky 3-facet 3/4 hexagonal crystal prism (chisel top + lit left + shaded right)."""
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]

    bx, by = base_xy
    tx, ty = tip_xy

    vx = tx - bx
    vy = ty - by
    length = max(1.0, (vx * vx + vy * vy) ** 0.5)
    px = -vy / length
    py = vx / length
    if px + py > 0:
        px, py = -px, -py

    lx = int(round(bx + px * half_w))
    ly = int(round(by + py * half_w))
    rx = int(round(bx - px * half_w))
    ry = int(round(by - py * half_w))

    chisel_back = min(3.2, max(2.0, length * 0.24))
    sx_l = int(round(tx + px * max(1, half_w - 0.6) - (vx / length) * chisel_back))
    sy_l = int(round(ty + py * max(1, half_w - 0.6) - (vy / length) * chisel_back))
    sx_r = int(round(tx - px * max(1, half_w - 0.6) - (vx / length) * chisel_back))
    sy_r = int(round(ty - py * max(1, half_w - 0.6) - (vy / length) * chisel_back))
    cx_m = int(round(tx - (vx / length) * (chisel_back * 1.15)))
    cy_m = int(round(ty - (vy / length) * (chisel_back * 1.15)))

    c_lit = tl[4] if tint_teal else gl[5]
    c_lit_hi = tl[5] if tint_teal else gl[6]
    c_open_edge = tl[3] if tint_teal else gl[4]
    c_shd = gl[3] if tint_teal else bl[3]
    c_shd_dk = gl[1] if tint_teal else bl[1]

    # 1. Sunlit upper-left prism plane
    cv.poly([(bx, by), (lx, ly), (sx_l, sy_l), (cx_m, cy_m)], c_lit)
    # 2. Shaded lower-right sapphire prism plane
    cv.poly([(bx, by), (cx_m, cy_m), (sx_r, sy_r), (rx, ry)], c_shd)
    # 3. 3/4 Chisel tip/top bevel plane
    cv.poly([(tx, ty), (sx_l, sy_l), (cx_m, cy_m), (sx_r, sy_r)], c_lit_hi)
    cv.line(tx, ty, sx_l, sy_l, cw[5])
    # Material sel-out (open on top-left, deep sapphire/glass on bottom-right)
    cv.line(lx, ly, sx_l, sy_l, c_open_edge)
    cv.line(rx, ry, sx_r, sy_r, c_shd_dk)
    cv.line(bx, by, rx, ry, c_shd_dk)
    # Subtle 2-3px specular ridge cluster near the 3/4 chisel shoulder (no noisy full-line staircase)
    cv.set_px(tx, ty, wh[6])
    cv.set_px(cx_m, cy_m, cw[5])
    cv.set_px((cx_m + bx) // 2, (cy_m + by) // 2, c_lit_hi)


def draw_pre_canopy_crystals(cv: PixelCanvas, R: dict[str, list[tuple[int, int, int]]]) -> None:
    """Draw base, trunk, inner-wall, and keystone hanging crystals."""
    # 1. Foreground Left Plinth Crystal Cluster (chunky 3/4 angled prisms)
    draw_crystal_prism_34(cv, R, base_xy=(13, 73), tip_xy=(4, 57), half_w=3, tint_teal=False)
    draw_crystal_prism_34(cv, R, base_xy=(16, 74), tip_xy=(13, 62), half_w=2, tint_teal=True)
    draw_crystal_prism_34(cv, R, base_xy=(20, 73), tip_xy=(25, 65), half_w=2, tint_teal=False)

    # 2. Left Mid-Trunk Rift Outcrop (jutting across inner-left arch edge)
    draw_crystal_prism_34(cv, R, base_xy=(22, 53), tip_xy=(31, 46), half_w=2, tint_teal=False)
    draw_crystal_prism_34(cv, R, base_xy=(21, 55), tip_xy=(28, 52), half_w=2, tint_teal=True)

    # 3. Recessed Right Inner-Jamb Tunnel Crystal (proves 3D inner tunnel wall!)
    draw_crystal_prism_34(cv, R, base_xy=(62, 54), tip_xy=(56, 48), half_w=2, tint_teal=True)

    # 4. Recessed Right Plinth Outer Crystal Cluster (staggered higher in Y!)
    draw_crystal_prism_34(cv, R, base_xy=(81, 64), tip_xy=(91, 50), half_w=3, tint_teal=False)
    draw_crystal_prism_34(cv, R, base_xy=(78, 65), tip_xy=(83, 55), half_w=2, tint_teal=True)
    draw_crystal_prism_34(cv, R, base_xy=(75, 65), tip_xy=(71, 59), half_w=2, tint_teal=False)

    # 5. Arch Keystone Hanging Stalactite Crystals (in front of dark recessed soffit)
    draw_crystal_prism_34(cv, R, base_xy=(45, 33), tip_xy=(45, 42), half_w=2, tint_teal=False)
    draw_crystal_prism_34(cv, R, base_xy=(49, 34), tip_xy=(51, 40), half_w=2, tint_teal=True)


def draw_stepped_canopy_clusters(cv: PixelCanvas, R: dict[str, list[tuple[int, int, int]]]) -> None:
    """Build cohesive 3/4 canopy strictly from stepped 2-5px pixel-cluster stamps.

    Zero smooth radial blobs, zero ellipses, zero interior pinhole gaps.
    """
    fo = R["foliage"]
    tl = R["teal"]
    ms = R["moss"]

    cmap_deep = {
        "0": fo[0],
        "1": fo[0],
        "2": fo[1],
        "3": fo[2],
        "4": fo[3],
        "5": fo[3],
        "6": fo[4],
    }
    cmap_right_shade = {
        "0": fo[0],
        "1": fo[1],
        "2": fo[1],
        "3": fo[2],
        "4": fo[3],
        "5": fo[4],
        "6": tl[4],
    }
    cmap_mid = {
        "0": fo[0],
        "1": fo[1],
        "2": fo[2],
        "3": fo[3],
        "4": fo[4],
        "5": fo[5],
        "6": tl[5],
    }
    cmap_sun_crown = {
        "0": fo[1],
        "1": fo[2],
        "2": fo[3],
        "3": fo[4],
        "4": fo[5],
        "5": fo[5],
        "6": fo[6],
    }
    cmap_mana_teal = {
        "0": tl[0],
        "1": fo[1],
        "2": tl[2],
        "3": tl[3],
        "4": tl[4],
        "5": fo[5],
        "6": tl[5],
    }

    # ------------------------------------------------------------------
    # TIER 0: Opaque Stepped Deep-Foliage Core Bed (eliminates accidental
    #         transparent pinholes while keeping the 3/4 arch top bridge
    #         exposed at y=25..29 below the dark foliage cleft!)
    # ------------------------------------------------------------------
    canopy_core_bed = [
        (16, 11),
        (26, 7),
        (39, 4),
        (51, 6),
        (63, 8),
        (75, 13),
        (85, 21),
        (88, 30),
        (76, 34),
        (64, 33),
        (56, 26),
        (46, 25),
        (36, 26),
        (28, 34),
        (17, 36),
        (7, 36),
        (5, 27),
        (10, 18),
    ]
    cv.poly(canopy_core_bed, fo[0])

    # ------------------------------------------------------------------
    # TIER 1: Deep Under-Bough Clusters (tucking over both left & right trunks)
    # ------------------------------------------------------------------
    for ox, oy, fx in (
        (5, 27, False),
        (14, 26, False),
        (23, 22, False),
        (34, 15, False),
        (45, 15, True),
        (57, 19, True),
        (65, 24, True),
        (74, 24, True),
    ):
        cv.stamp_ascii(ox, oy, CLUMP_UNDER_SHADE, cmap_deep, flip_x=fx)

    # ------------------------------------------------------------------
    # TIER 2: Lower Overhanging Bough Shelves (3/4 staggered:
    #         foreground left overhang reaches y=41, recessed right stops at y=35!)
    # ------------------------------------------------------------------
    # Left lower foliage shelf (x=2..28, y=22..41)
    cv.stamp_ascii(2, 23, CLUMP_BOUGH_LEFT, cmap_mid)
    cv.stamp_ascii(10, 27, CLUMP_BOUGH_LEFT, cmap_right_shade)
    cv.stamp_ascii(19, 26, CLUMP_TUFT_COMPACT, cmap_right_shade)
    cv.stamp_ascii(5, 33, CLUMP_HANG_SPRAY, cmap_right_shade)
    cv.stamp_ascii(14, 32, CLUMP_HANG_SPRAY, cmap_deep)

    # Right recessed lower foliage shelf (x=63..92, y=19..35 — overhangs right haunch!)
    cv.stamp_ascii(63, 25, CLUMP_TUFT_COMPACT, cmap_deep, flip_x=True)
    cv.stamp_ascii(69, 24, CLUMP_BOUGH_RIGHT, cmap_right_shade)
    cv.stamp_ascii(77, 21, CLUMP_BOUGH_RIGHT, cmap_right_shade)
    cv.stamp_ascii(80, 26, CLUMP_TUFT_COMPACT, cmap_deep, flip_x=True)
    cv.stamp_ascii(85, 28, CLUMP_HANG_SPRAY, cmap_deep, flip_x=True)

    # ------------------------------------------------------------------
    # TIER 3: Mid-Canopy Chunky Leaf-Tuft Shelves
    # ------------------------------------------------------------------
    # Left-mid shelf
    cv.stamp_ascii(7, 15, CLUMP_BOUGH_LEFT, cmap_mid)
    cv.stamp_ascii(16, 17, CLUMP_CROWN_LARGE, cmap_mid)
    cv.stamp_ascii(27, 17, CLUMP_TUFT_COMPACT, cmap_mana_teal)
    cv.stamp_ascii(32, 16, CLUMP_TUFT_COMPACT, cmap_mid)

    # Right-mid shelf
    cv.stamp_ascii(52, 15, CLUMP_TUFT_COMPACT, cmap_mid, flip_x=True)
    cv.stamp_ascii(59, 15, CLUMP_CROWN_LARGE, cmap_right_shade, flip_x=True)
    cv.stamp_ascii(71, 15, CLUMP_BOUGH_RIGHT, cmap_right_shade)
    cv.stamp_ascii(56, 20, CLUMP_TUFT_COMPACT, cmap_mana_teal, flip_x=True)

    # ------------------------------------------------------------------
    # TIER 4: Upper Sunlit Crown Shelves (asymmetric peak left-of-center x=34..48, y=2)
    # ------------------------------------------------------------------
    # Upper-right crown bough (stepped down from main peak, y_top=6)
    cv.stamp_ascii(54, 6, CLUMP_CROWN_LARGE, cmap_mid, flip_x=True)
    cv.stamp_ascii(66, 9, CLUMP_CROWN_SPIRE, cmap_mid, flip_x=True)
    cv.stamp_ascii(48, 9, CLUMP_TUFT_COMPACT, cmap_mid)

    # Upper-left sunlit shoulder bough (y_top=5)
    cv.stamp_ascii(12, 8, CLUMP_CROWN_LARGE, cmap_sun_crown)
    cv.stamp_ascii(22, 5, CLUMP_CROWN_SPIRE, cmap_sun_crown)
    cv.stamp_ascii(21, 12, CLUMP_BOUGH_LEFT, cmap_mid)

    # Main off-center crown peak (x=31..51, y=2..16)
    cv.stamp_ascii(30, 4, CLUMP_CROWN_LARGE, cmap_sun_crown)
    cv.stamp_ascii(36, 2, CLUMP_CROWN_SPIRE, cmap_sun_crown)
    cv.stamp_ascii(43, 4, CLUMP_CROWN_SPIRE, cmap_mana_teal, flip_x=True)
    cv.stamp_ascii(34, 10, CLUMP_CROWN_LARGE, cmap_mid)

    # Small beveled mana crystals peeking cleanly out of mid-canopy bough clefts!
    draw_crystal_prism_34(cv, R, base_xy=(19, 19), tip_xy=(13, 12), half_w=2, tint_teal=True)
    draw_crystal_prism_34(cv, R, base_xy=(75, 18), tip_xy=(81, 11), half_w=2, tint_teal=False)
    cv.stamp_ascii(16, 18, TUFT_MOSS_PAD, {"0": fo[0], "1": fo[1], "2": fo[2], "3": fo[3], "4": fo[4], "5": fo[5]})
    cv.stamp_ascii(
        71,
        17,
        TUFT_MOSS_PAD,
        {"0": fo[0], "1": fo[1], "2": fo[1], "3": fo[2], "4": fo[3], "5": fo[4]},
        flip_x=True,
    )

    # ------------------------------------------------------------------
    # TIER 5: Keystone Rising Crystal Spires & Asymmetric Trailing Vines
    # ------------------------------------------------------------------
    draw_crystal_prism_34(cv, R, base_xy=(45, 28), tip_xy=(42, 18), half_w=2, tint_teal=False)
    draw_crystal_prism_34(cv, R, base_xy=(49, 28), tip_xy=(53, 21), half_w=2, tint_teal=True)

    cv.stamp_ascii(
        37,
        24,
        TUFT_MOSS_PAD,
        {"0": fo[0], "1": fo[1], "2": fo[2], "3": fo[3], "4": fo[4], "5": fo[5]},
    )
    cv.stamp_ascii(
        51,
        25,
        TUFT_MOSS_PAD,
        {"0": fo[0], "1": fo[1], "2": fo[2], "3": ms[3], "4": ms[4], "5": tl[4]},
        flip_x=True,
    )

    # Asymmetric stepped vine/moss tendrils draping over arch haunches
    cv.rect(28, 33, 2, 3, fo[3])
    cv.rect(27, 35, 2, 3, fo[4])
    cv.set_px(27, 38, tl[4])
    cv.set_px(28, 38, fo[1])

    cv.rect(61, 31, 2, 3, fo[2])
    cv.rect(62, 34, 2, 2, fo[3])
    cv.set_px(62, 36, fo[1])

    # Ragged stepped crevice pockets under overlapping bough shelves
    for cx, cy, cw_px in (
        (14, 24, 4),
        (26, 20, 4),
        (37, 17, 5),
        (53, 17, 4),
        (65, 21, 4),
        (75, 24, 4),
    ):
        cv.hspan(cy, cx, cx + cw_px - 1, fo[0])
        cv.hspan(cy + 1, cx + 1, cx + cw_px - 1, fo[1])


def enforce_open_selout(cv: PixelCanvas, R: dict[str, list[tuple[int, int, int]]]) -> None:
    """Seal any 1px internal scanline pinholes and enforce top-left open sel-out."""
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if cv.get_px(x, y) is None:
                nb = [
                    cv.get_px(x - 1, y),
                    cv.get_px(x + 1, y),
                    cv.get_px(x, y - 1),
                    cv.get_px(x, y + 1),
                ]
                if all(c is not None for c in nb):
                    cv.set_px(x, y, nb[2])

    fo = R["foliage"]
    dark_leaf = {fo[0], fo[1]}
    for y in range(0, 34):
        for x in range(0, W):
            c = cv.get_px(x, y)
            if c not in dark_leaf:
                continue
            up_empty = cv.get_px(x, y - 1) is None
            left_empty = cv.get_px(x - 1, y) is None
            down_filled = cv.get_px(x, y + 1) is not None
            right_filled = cv.get_px(x + 1, y) is not None
            if up_empty and left_empty and down_filled and right_filled and x < 70 and y < 28:
                cv.set_px(x, y, fo[3])


def main() -> None:
    ramps = load_ramps()
    allowed: set[tuple[int, int, int]] = set()
    for cols in ramps.values():
        allowed.update(cols)

    cv = PixelCanvas(W, H, allowed)

    draw_grounded_plinths(cv, ramps)
    draw_arch_structure_34(cv, ramps)
    draw_pre_canopy_crystals(cv, ramps)
    draw_stepped_canopy_clusters(cv, ramps)
    enforce_open_selout(cv, ramps)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    cv.to_image().save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({W}x{H})")


if __name__ == "__main__":
    main()
