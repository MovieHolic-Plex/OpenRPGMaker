#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c09_b02 - 대학교 강의실·교무실·강당·학생회 10종 (fable-city.json 100% locked).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}) in {name}: {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}) in {name}: {(r,g,b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {name}"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c09-lecture-bench-row (4x2 = 64x32, Class A)
# Continuous university lecture-hall birch desk bench with 3 attached
# fold-down seats, open laptop, and iced coffee
# ---------------------------------------------------------------------------
def gen_lecture_bench_row() -> Image.Image:
    c = Canvas(64, 32)
    ced = R["cedar"]
    wod = R["wood"]
    stl = R["steel"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 62, 30, asp[0])
    c.hline(4, 61, 31, asp[1])

    # Desk main structure (strictly vertical left/right x=2..61)
    c.hline(2, 61, 3, wod[1])
    # 7px flat birch desktop surface (y=4..9 + front bevel y=10)
    c.rect(3, 4, 60, 9, ced[5])
    c.hline(3, 59, 4, crm[5])
    c.hline(3, 46, 5, ced[6])
    for gx, gy in [(7, 6), (18, 8), (32, 7), (44, 8), (53, 6)]:
        c.hline(gx, gx + 4, gy, ced[4])
    # Neat recessed pen grooves per station along back of desk
    for px0, px1 in [(8, 16), (27, 36), (46, 54)]:
        c.hline(px0, px1, 4, ced[3])

    # Front 1px specular bevel + 1px front lip thickness
    c.hline(3, 60, 10, crm[6])
    c.hline(3, 60, 11, ced[3])
    # Strict vertical outer desk walls
    c.vline(2, 3, 27, wod[0])
    c.vline(61, 3, 27, wod[0])

    # 2px eave shadow below desktop overhang
    c.rect(3, 12, 60, 13, wod[1])

    # Front birch modesty panel (y=14..23)
    c.rect(4, 14, 59, 22, ced[3])
    c.hline(4, 59, 14, ced[2])
    c.hline(4, 59, 22, wod[2])
    c.hline(4, 59, 23, wod[0])
    c.rect(4, 24, 59, 27, asp[1])

    # Heavy steel vertical stanchion legs & bolted floor footplates (4 pillars)
    for sx in (3, 21, 41, 59):
        c.vline(sx, 12, 29, kur[1])
        c.vline(sx + 1, 12, 29, stl[3] if sx < 50 else stl[2])
        c.rect(sx - 1, 28, sx + 2, 29, stl[2])
        c.hline(sx - 1, sx + 2, 30, kur[0])

    # 3 attached fold-down seats:
    # Seats 1 & 2 folded DOWN; Seat 3 folded UP showing curved birch underside & pivot brackets
    seat_xs = [(6, 18, False), (25, 38, False), (44, 56, True)]
    for x0, x1, folded_up in seat_xs:
        mx = (x0 + x1) // 2
        c.rect(mx - 1, 23, mx + 1, 29, kur[1])
        c.vline(mx, 24, 28, stl[3])
        c.hline(mx - 2, mx + 2, 29, stl[1])

        if not folded_up:
            # Ergonomic backrest pad against modesty panel
            c.rect(x0 + 1, 14, x1 - 1, 18, nav[1])
            c.rect(x0 + 2, 15, x1 - 2, 17, nav[3])
            c.hline(x0 + 2, x1 - 3, 15, nav[4])
            # 5px deep horizontal 3/4 seat cushion top (y=19..23)
            c.frame(x0, 19, x1, 26, nav[0])
            c.rect(x0 + 1, 19, x1 - 1, 23, nav[3])
            c.hline(x0 + 1, x1 - 2, 19, nav[4])
            c.hline(x0 + 2, x1 - 3, 20, blu[3])
            c.hline(x0 + 1, x1 - 1, 24, nav[5])
            c.hline(x0 + 1, x1 - 1, 25, nav[2])
            c.hline(x0 + 1, x1 - 1, 26, nav[0])
        else:
            # Sculpted flip-up seat showing top navy cushion lip + rounded birch underside + side hinges
            c.hline(x0 + 2, x1 - 2, 14, nav[0])
            c.hline(x0 + 2, x1 - 2, 15, nav[4])
            c.frame(x0 + 1, 16, x1 - 1, 23, wod[0])
            c.rect(x0 + 2, 17, x1 - 2, 22, ced[4])
            c.hline(x0 + 2, x1 - 2, 17, ced[6])
            c.vline(x0 + 2, 17, 22, ced[5])
            # Curved bottom contour & metal pivot brackets
            c.set(x0 + 1, 23, asp[1])
            c.set(x1 - 1, 23, asp[1])
            c.hline(x0 + 3, x1 - 3, 24, wod[0])
            c.rect(x0, 19, x0 + 1, 21, stl[4])
            c.rect(x1 - 1, 19, x1, 21, stl[2])
            # Perforated acoustic holes on birch underside
            for hx in (x0 + 4, mx, x1 - 4):
                c.set(hx, 20, wod[2])

    # Props on birch desktop:
    # 1) Open spiral notebook + yellow highlighter (x=7..17, y=5..9)
    c.rect(7, 5, 15, 9, kur[2])
    c.rect(8, 5, 11, 8, wht[6])
    c.rect(12, 5, 14, 8, wht[5])
    c.vline(11, 5, 8, stl[3])
    c.hline(8, 10, 6, blu[4])
    c.hline(8, 10, 7, stl[4])
    c.hline(12, 14, 6, stl[4])
    c.hline(16, 17, 7, yel[4])
    c.set(18, 7, kur[1])

    # 2) Clear iced-coffee cup with dome lid & green straw (x=20..23, y=1..8)
    c.rect(20, 4, 22, 8, R["darkwood"][2])
    c.vline(20, 4, 7, ced[3])
    c.hline(20, 22, 3, wht[6])
    c.hline(20, 22, 4, gls[6])
    c.set(21, 1, grn[4])
    c.set(21, 2, grn[3])
    c.set(23, 8, wod[2])

    # 3) Open silver slim laptop (x=27..37, y=1..9) + wireless mouse
    c.frame(27, 1, 36, 5, kur[1])
    c.hline(27, 36, 1, stl[4])
    c.rect(28, 2, 35, 4, blu[2])
    c.rect(28, 2, 31, 3, gls[6])
    c.hline(32, 34, 2, wht[6])
    c.hline(32, 35, 3, R["orange"][4])
    c.rect(27, 6, 36, 9, stl[5])
    c.rect(28, 6, 35, 7, kur[2])
    c.rect(31, 8, 32, 8, stl[3])
    c.hline(27, 36, 9, stl[6])
    c.rect(38, 7, 39, 8, wht[5])

    # 4) Closed crimson textbook + smartphone (x=46..57, y=4..8)
    c.rect(46, 4, 53, 8, red[1])
    c.rect(47, 4, 52, 7, red[3])
    c.hline(47, 51, 4, red[4])
    c.hline(47, 52, 8, wht[5])
    c.set(49, 8, yel[4])
    c.rect(55, 6, 57, 8, kur[0])
    c.set(56, 7, gls[4])

    c.save("mo2k-c09-lecture-bench-row")
    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c09-lecture-desk-prof (3x2 = 48x32, Class B)
# Modern university smart lectern desk with recessed slim monitor,
# gooseneck mic, document camera, and laser pointer
# ---------------------------------------------------------------------------
def gen_lecture_desk_prof() -> Image.Image:
    c = Canvas(48, 32)
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    wod = R["wood"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground shadow
    c.rect(4, 29, 45, 30, asp[0])
    c.hline(5, 44, 31, asp[1])

    # Main smart lectern body (strictly vertical x=3..44)
    c.frame(3, 7, 44, 29, kur[0])
    # Deep 7px 3/4 desktop plane (y=7..13) + 1px front bevel (y=14)
    c.rect(4, 8, 43, 13, kur[3])
    c.hline(4, 43, 7, kur[1])
    c.hline(4, 42, 8, stl[3])
    c.rect(6, 9, 41, 13, ced[3])
    c.hline(6, 41, 9, ced[4])
    c.hline(4, 43, 14, ced[5])
    c.hline(4, 43, 15, kur[0])

    # Two dark steel side pilasters
    c.rect(4, 16, 12, 28, kur[2])
    c.vline(4, 16, 28, stl[3])
    c.rect(35, 16, 43, 28, kur[1])
    c.vline(35, 16, 28, kur[2])

    # Left pilaster AV rack vents & status LEDs
    for vy in (19, 21, 23, 25):
        c.hline(6, 10, vy, kur[0])
        c.hline(6, 10, vy + 1, stl[2])
    c.set(7, 17, grn[5])
    c.set(9, 17, blu[4])

    # Right pilaster locked media cabinet bay
    c.frame(37, 18, 41, 26, kur[0])
    c.vline(37, 18, 25, kur[2])
    c.set(38, 22, stl[5])

    # Walnut center front panel with top-left bevel & academic shield crest
    c.rect(13, 16, 34, 28, ced[3])
    c.vline(13, 16, 28, wod[1])
    c.vline(34, 16, 28, wod[1])
    c.hline(14, 33, 16, wod[2])
    c.rect(14, 17, 33, 27, ced[4])
    c.hline(14, 32, 17, ced[5])
    c.vline(14, 17, 26, ced[5])

    # Crisp gold-bordered university shield crest (x=21..26, y=19..25)
    c.rect(21, 19, 26, 23, yel[4])
    c.hline(22, 25, 24, yel[3])
    c.hline(23, 24, 25, yel[3])
    c.rect(22, 20, 25, 23, nav[2])
    c.hline(23, 24, 24, nav[1])
    c.hline(22, 23, 20, wht[6])  # open book highlight inside shield
    c.set(24, 22, yel[5])

    # Recessed steel plinth
    c.rect(4, 28, 43, 29, kur[1])
    c.hline(5, 42, 29, kur[0])

    # --- Class B Slim Upper Tech Components ---
    # 1) Document Camera over illuminated handout sheet (x=6..13, y=1..12)
    c.rect(7, 9, 13, 12, wht[6])
    c.hline(8, 12, 10, blu[4])
    c.hline(8, 11, 11, stl[4])
    c.rect(6, 10, 7, 12, kur[1])
    c.vline(6, 2, 10, kur[1])
    c.vline(7, 2, 9, stl[4])
    c.rect(6, 1, 12, 2, kur[1])
    c.hline(7, 12, 1, stl[5])
    c.set(11, 3, gls[6])

    # 2) Recessed Slim Touch Preview Monitor (x=16..31, y=3..12) - 1px bezel
    c.frame(16, 3, 31, 11, kur[0])
    c.hline(16, 31, 3, stl[4])
    c.rect(17, 4, 30, 10, nav[1])
    c.hline(17, 30, 4, blu[3])
    c.rect(18, 6, 23, 9, wht[6])
    c.vline(19, 8, 9, red[4])
    c.vline(20, 7, 9, yel[4])
    c.vline(21, 6, 9, grn[4])
    c.hline(25, 29, 6, gls[6])
    c.hline(25, 28, 8, gls[5])
    c.hline(18, 29, 12, kur[1])

    # 3) Smooth 1px Curved Gooseneck Microphone (x=32..35, y=2..11)
    c.rect(33, 10, 35, 11, kur[1])
    c.vline(34, 4, 9, kur[0])
    c.set(33, 3, kur[0])
    c.set(32, 2, kur[1])
    c.set(31, 2, red[4])  # live mic ring tip

    # 4) Touch Room-Control Pad & Silver Laser Pointer (x=36..42, y=9..12)
    c.rect(37, 9, 41, 11, kur[1])
    c.set(38, 10, grn[4])
    c.set(40, 10, yel[4])
    c.hline(36, 40, 12, stl[6])
    c.set(35, 12, red[4])

    c.save("mo2k-c09-lecture-desk-prof")
    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c09-faculty-desk-clut (3x2 = 48x32, Class B)
# Busy school faculty-room grey desk piled high with graded exam stacks,
# textbooks, slim PC monitor, and red pen cup
# ---------------------------------------------------------------------------
def gen_faculty_desk_clut() -> Image.Image:
    c = Canvas(48, 32)
    stl = R["steel"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]
    crm = R["cream"]

    # Ground shadow
    c.rect(3, 29, 46, 30, asp[0])
    c.hline(4, 45, 31, asp[1])

    # Steel-grey faculty office desk (strictly vertical x=2..45)
    c.hline(2, 45, 8, stl[2])
    c.rect(3, 9, 44, 14, cwh[3])
    c.hline(3, 43, 9, cwh[5])
    c.hline(3, 35, 10, cwh[4])
    c.hline(3, 44, 15, cwh[5])
    c.hline(3, 44, 16, stl[2])
    c.vline(2, 8, 29, kur[1])
    c.vline(45, 8, 29, kur[1])

    # Left steel leg panel + dark kneehole + tucked swivel chair
    c.rect(3, 17, 4, 29, stl[3])
    c.rect(5, 17, 26, 28, asp[0])
    c.rect(5, 17, 26, 19, stl[3])
    c.hline(5, 26, 17, kur[1])
    c.hline(14, 17, 18, stl[1])

    # Tucked navy faculty chair (4px 3/4 seat top + front edge + 5-star base)
    c.frame(9, 20, 21, 25, nav[0])
    c.rect(10, 21, 20, 23, nav[3])
    c.hline(10, 19, 21, nav[4])
    c.hline(10, 20, 24, nav[2])
    c.vline(15, 26, 28, kur[2])
    c.hline(11, 19, 28, kur[2])
    c.set(11, 29, kur[0])
    c.set(19, 29, kur[0])

    # Right 3-drawer locking steel pedestal (x=27..44, y=17..29)
    c.rect(27, 17, 44, 29, stl[3])
    c.vline(27, 17, 29, kur[1])
    for dy0, dy1 in [(17, 20), (21, 24), (25, 28)]:
        c.frame(28, dy0, 43, dy1, stl[2])
        c.hline(29, 42, dy0, stl[4])
        c.hline(34, 37, dy0 + 1, stl[1])
        c.hline(34, 37, dy0 + 2, stl[5])
    c.set(42, 18, stl[6])
    c.rect(30, 18, 32, 18, wht[5])

    # --- Class B Slim PC Monitor & Faculty Clutter ---
    # 1) Slim LCD PC monitor (x=15..28, y=1..10) - 1px slim bezel
    c.frame(15, 1, 28, 9, kur[0])
    c.hline(15, 28, 1, stl[3])
    c.rect(16, 2, 27, 8, wht[6])
    c.hline(16, 27, 2, blu[3])
    c.vline(19, 3, 8, cwh[3])
    c.hline(16, 27, 4, grn[5])
    c.hline(16, 27, 6, cwh[4])
    c.set(25, 5, red[4])
    c.rect(20, 10, 23, 11, kur[2])
    c.hline(19, 24, 11, stl[2])
    c.rect(16, 12, 26, 13, kur[2])
    c.hline(17, 25, 12, stl[4])
    c.rect(28, 12, 29, 13, kur[2])

    # 2) True 3/4 Double Pile of Graded White Exam Paper Stacks (x=3..14, y=3..14)
    # Back tall 3/4 paper block (x=3..9, y=3..12): 4px flat top sheet + horizontal page-layers front!
    c.rect(3, 3, 9, 6, wht[6])
    c.hline(3, 9, 2, cwh[2])
    c.vline(2, 3, 11, cwh[2])
    # Red grading circle & tick marks on top sheet
    c.set(5, 4, red[4])
    c.set(6, 4, red[3])
    c.hline(4, 7, 5, stl[4])
    c.hline(3, 9, 6, wht[6])  # crisp front edge of top sheet
    for py in range(7, 13):
        c.hline(3, 9, py, cwh[2] if py % 2 == 1 else wht[4])

    # Front shorter 3/4 paper stack (x=7..13, y=7..14) overlapping cleanly
    c.vline(6, 7, 13, cwh[1])
    c.vline(14, 7, 13, cwh[1])
    c.hline(7, 13, 6, cwh[2])
    c.rect(7, 7, 13, 10, wht[6])
    c.rect(8, 8, 9, 9, red[4])  # red 'A+' / circle score mark
    c.hline(10, 12, 8, stl[4])
    c.hline(10, 11, 9, red[3])
    for py in range(11, 15):
        c.hline(7, 13, py, cwh[2] if py % 2 == 1 else wht[5])

    # 3) Standing row of textbooks & binders on right (x=34..44, y=2..12)
    spines = [
        (34, 35, 3, blu[2], blu[4]),
        (36, 37, 2, grn[2], grn[4]),
        (38, 39, 4, org[2], org[4]),
        (40, 41, 2, nav[1], nav[3]),
        (42, 43, 3, R["maple"][2], R["maple"][4]),
    ]
    for sx0, sx1, sy0, dark, mid in spines:
        c.rect(sx0, sy0, sx1, 12, mid)
        c.vline(sx1, sy0, 12, dark)
        c.hline(sx0, sx1, sy0, wht[5])
        c.hline(sx0, sx1, sy0 + 3, wht[6])
    c.vline(44, 6, 12, stl[2])

    # 4) Red grading-pen cup & warm tea mug (x=30..39, y=5..14)
    c.rect(30, 9, 32, 13, nav[2])
    c.vline(30, 9, 13, nav[3])
    c.vline(30, 6, 8, red[4])
    c.vline(31, 5, 8, yel[4])
    c.vline(32, 6, 8, red[3])
    c.rect(36, 11, 38, 14, crm[5])
    c.hline(36, 38, 11, R["wood"][3])
    c.set(39, 12, crm[4])

    c.save("mo2k-c09-faculty-desk-clut")
    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c09-auditorium-seats (4x2 = 64x32, Class A)
# Row of 4 crimson plush-upholstered university auditorium/theater folding
# chairs with wooden armrests
# ---------------------------------------------------------------------------
def gen_auditorium_seats() -> Image.Image:
    c = Canvas(64, 32)
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    ced = R["cedar"]
    wod = R["wood"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    wht = R["white"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 62, 30, asp[0])
    c.hline(4, 61, 31, asp[1])

    seats = [(5, 16), (19, 30), (33, 44), (47, 58)]
    arms = [(2, 4), (17, 18), (31, 32), (45, 46), (59, 61)]

    for idx, (x0, x1) in enumerate(seats):
        # Ergonomically arched theater chair wooden crown & plush top shoulder (y=2..6)
        c.hline(x0 + 1, x1 - 1, 2, wod[1])
        c.hline(x0 + 1, x1 - 1, 3, ced[5])
        c.set(x0, 3, wod[1])
        c.set(x1, 3, wod[1])
        c.hline(x0, x1, 4, ced[4])
        c.hline(x0, x1, 5, red[4])
        c.hline(x0, x1, 6, aka[5])

        # Plush tufted crimson velvet backrest front face (y=7..14)
        c.rect(x0, 7, x1, 14, red[2])
        c.rect(x0 + 1, 7, x1 - 1, 13, red[3])
        c.hline(x0 + 1, x1 - 2, 7, red[4])
        c.vline(x0 + 3, 8, 13, mpl[2])
        c.vline(x1 - 3, 8, 13, mpl[2])
        c.hline(x0, x1, 14, mpl[0])

        # Class A 6px deep horizontal 3/4 seat cushion top plane (y=15..20)
        c.rect(x0, 15, x1, 20, red[3])
        c.rect(x0 + 1, 15, x1 - 2, 19, red[4])
        c.hline(x0 + 1, x1 - 2, 16, aka[5])
        c.hline(x0, x1, 21, aka[6])  # 1px front cushion piping
        c.rect(x0, 22, x1, 23, mpl[2])
        c.hline(x0, x1, 24, mpl[0])
        c.rect(x0, 25, x1, 26, kur[1])
        c.hline(x0, x1, 27, asp[0])

        # Forgotten event program brochure on Seat 3
        if idx == 2:
            c.rect(x0 + 3, 16, x0 + 8, 19, wht[6])
            c.hline(x0 + 4, x0 + 7, 17, blu[3])
            c.hline(x0 + 4, x0 + 6, 18, yel[4])

    # 5 wooden armrests + cast-iron vertical theater end-standards
    for a_idx, (ax0, ax1) in enumerate(arms):
        is_outer = a_idx in (0, len(arms) - 1)
        c.rect(ax0, 5, ax1, 12, wod[1])
        if is_outer:
            # Strict vertical outer end standard (x=2 or x=61)
            c.vline(ax0 if a_idx == 0 else ax1, 5, 29, kur[0])
            c.vline(ax0 + 1, 6, 12, ced[3])
        # 6px horizontal oak armrest top plane (y=13..18)
        c.rect(ax0, 13, ax1, 18, ced[5])
        c.vline(ax0, 13, 28, kur[0] if a_idx == 0 else wod[1])
        c.vline(ax1, 13, 28, kur[0] if a_idx == len(arms) - 1 else wod[1])
        if ax1 - ax0 >= 2:
            c.vline(ax0 + 1, 13, 18, ced[6])
        c.hline(ax0, ax1, 19, yel[4])  # brass seat-number plate
        c.hline(ax0, ax1, 20, wod[2])
        c.rect(ax0, 21, ax1, 28, kur[2])
        if is_outer:
            c.vline(ax0 + 1, 21, 27, ced[3])  # decorative wood inlay on end standard
        c.rect(max(1, ax0 - 1), 28, min(62, ax1 + 1), 29, stl[2])
        c.hline(max(1, ax0 - 1), min(62, ax1 + 1), 30, kur[0])

    c.save("mo2k-c09-auditorium-seats")
    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c09-trophy-case-sch (3x3 = 48x48, Class A)
# Illuminated wood-and-glass school corridor trophy display case bursting
# with gold cups, plaques, and signed balls
# ---------------------------------------------------------------------------
def gen_trophy_case_sch() -> Image.Image:
    c = Canvas(48, 48)
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    red = R["red"]
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground shadow
    c.rect(4, 45, 45, 46, asp[0])
    c.hline(5, 44, 47, asp[1])

    # Strict vertical cabinet outer silhouette (x=3..44, y=2..45)
    c.frame(3, 2, 44, 45, dwd[0])

    # Class A 7px flat walnut cabinet top deck (y=2..8) + 1px front bevel (y=9) + 2px cornice/eave (y=10..11)
    c.rect(4, 3, 43, 8, wod[4])
    c.hline(4, 42, 3, ced[5])
    c.hline(4, 34, 4, wod[5])
    for gx, gy in [(8, 5), (21, 6), (33, 5), (14, 7)]:
        c.hline(gx, gx + 5, gy, wod[3])
    c.hline(4, 43, 9, ced[6])
    c.hline(4, 43, 10, wod[2])
    c.hline(4, 43, 11, dwd[1])

    # Wooden side stiles
    c.rect(4, 12, 5, 44, wod[3])
    c.vline(4, 12, 44, wod[5])
    c.rect(42, 12, 43, 44, wod[2])

    # Illuminated interior backdrop
    c.rect(6, 12, 41, 36, wod[2])
    c.hline(6, 41, 12, yel[5])
    c.hline(6, 41, 13, crm[4])
    c.rect(6, 14, 41, 22, crm[1])
    c.rect(6, 25, 41, 35, crm[1])

    # Middle glass shelf & lower wood deck
    c.hline(6, 41, 23, gls[6])
    c.hline(6, 41, 24, wod[1])
    c.hline(6, 41, 36, ced[4])
    c.hline(6, 41, 37, dwd[1])

    # --- Shelf 1 Trophies (unobstructed!) ---
    # 1) Grand gold championship goblet cup (x=8..14, y=14..22)
    c.hline(9, 13, 15, yel[5])
    c.rect(9, 16, 13, 18, yel[4])
    c.vline(10, 15, 18, yel[5])
    c.set(8, 16, yel[3]); c.set(8, 17, yel[4])   # left handle
    c.set(14, 16, yel[3]); c.set(14, 17, yel[2]) # right handle
    c.vline(11, 19, 20, yel[4])
    c.rect(9, 21, 13, 22, dwd[2])
    c.set(11, 21, yel[5])

    # 2) Crimson pennant shield & hanging gold/silver medals (x=16..21, y=15..22)
    c.rect(16, 16, 21, 21, red[2])
    c.hline(17, 20, 17, red[4])
    c.hline(17, 19, 18, yel[4])
    c.rect(18, 20, 19, 21, stl[6])

    # 3) Twin-column tournament trophy (x=26..32, y=14..22)
    c.rect(27, 21, 31, 22, dwd[2])
    c.vline(28, 17, 20, yel[4])
    c.vline(30, 17, 20, yel[3])
    c.rect(27, 15, 31, 16, yel[5])
    c.set(29, 14, yel[5])

    # 4) Walnut shield plaque & bronze cup (x=34..40, y=16..22)
    c.rect(34, 16, 38, 21, dwd[3])
    c.rect(35, 17, 37, 20, yel[4])
    c.set(36, 18, yel[5])
    c.rect(39, 19, 40, 22, org[3])

    # --- Shelf 2 Trophies & Signed Balls ---
    # 1) Signed white baseball on stand (x=8..11, y=31..35)
    c.rect(8, 31, 11, 34, wht[6])
    c.set(11, 33, wht[4])
    c.set(9, 32, red[3])
    c.set(10, 33, kur[2])
    c.hline(8, 11, 35, dwd[2])

    # 2) Gold-framed championship certificate (x=13..21, y=27..35)
    c.frame(13, 27, 21, 35, yel[3])
    c.rect(14, 28, 20, 34, wht[5])
    c.hline(15, 19, 29, nav[3])
    c.hline(15, 18, 31, stl[4])
    c.set(19, 33, red[3])

    # 3) Signed orange basketball on pedestal (x=26..31, y=29..35)
    c.rect(26, 29, 31, 34, org[3])
    c.rect(27, 29, 29, 31, org[4])
    c.set(27, 30, org[5])
    c.hline(26, 31, 32, dwd[2])
    c.vline(29, 29, 34, dwd[2])
    c.hline(27, 30, 35, kur[2])

    # 4) Folded ceremonial navy school flag with gold fringe (x=33..40, y=28..35)
    c.rect(33, 28, 40, 34, nav[2])
    c.rect(34, 29, 39, 33, nav[3])
    c.rect(36, 30, 37, 31, yel[5])
    c.hline(33, 40, 35, yel[4])

    # Sliding glass center mullion, lock & subtle corner glass glints (clear of goblet!)
    c.vline(23, 12, 37, stl[3])
    c.vline(24, 12, 37, stl[5])
    c.rect(23, 25, 24, 26, stl[6])
    for i in range(4):
        c.set(6 + i, 29 - i, gls[6])
        c.set(25 + i, 18 - i, gls[6])
        c.set(37 + i, 27 - i, gls[5])

    # Lower walnut storage base cabinet (y=38..45)
    c.rect(6, 38, 41, 43, wod[3])
    c.frame(7, 39, 22, 42, wod[1])
    c.rect(8, 40, 21, 41, wod[4])
    c.frame(25, 39, 40, 42, wod[1])
    c.rect(26, 40, 39, 41, wod[4])
    c.set(21, 40, yel[4])
    c.set(26, 40, yel[4])
    c.hline(4, 43, 44, dwd[2])

    c.save("mo2k-c09-trophy-case-sch")
    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c09-campus-notice-ksk (3x3 = 48x48, Class B)
# Outdoor/hallway university student club poster board layered with colorful
# festival flyers, band posters, and sign-up sheets
# ---------------------------------------------------------------------------
def gen_campus_notice_ksk() -> Image.Image:
    c = Canvas(48, 48)
    nav = R["navy"]
    blu = R["blue"]
    stl = R["steel"]
    kur = R["kuro"]
    ced = R["cedar"]
    wht = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]
    stn = R["stone"]

    # Ground contact shadows
    c.rect(2, 45, 11, 46, asp[0])
    c.rect(37, 45, 46, 46, asp[0])
    c.rect(10, 45, 38, 46, asp[1])

    # Class B Weather Canopy Roof (6px deep 3/4 top hood y=2..7 + 1px front lip y=8)
    c.frame(2, 2, 45, 8, nav[0])
    c.rect(3, 3, 44, 7, nav[3])
    c.hline(3, 43, 3, nav[4])
    c.hline(4, 34, 4, blu[4])
    c.hline(3, 44, 8, stl[5])
    c.hline(4, 43, 9, kur[0])

    # Vertical kiosk posts & corner brackets
    c.rect(4, 9, 6, 42, kur[2])
    c.vline(5, 9, 42, stl[3])
    c.rect(41, 9, 43, 42, kur[1])
    c.vline(42, 9, 42, kur[2])
    c.set(7, 10, stl[3])
    c.set(40, 10, stl[2])

    # 3/4 Stone Anchor Plinth Blocks at feet
    for bx0, bx1 in [(2, 9), (38, 45)]:
        c.frame(bx0, 41, bx1, 45, stn[0])
        c.rect(bx0 + 1, 42, bx1 - 1, 43, stn[5])
        c.hline(bx0 + 1, bx1 - 1, 44, stn[3])

    # Header sign fascia
    c.rect(7, 10, 40, 13, nav[1])
    c.hline(7, 40, 13, kur[0])
    c.rect(9, 11, 12, 12, grn[4])
    for lx in range(15, 38, 2):
        c.set(lx, 11, wht[6])
        if lx % 4 == 1:
            c.set(lx, 12, yel[4])

    # Framed cork bulletin board body
    c.frame(6, 14, 41, 37, stl[3])
    c.hline(6, 41, 37, stl[5])
    c.hline(6, 41, 38, kur[1])
    c.rect(7, 15, 40, 36, ced[3])

    # 1) Big white 대자보 / Campus Festival Main Poster (x=8..18, y=16..27)
    c.rect(8, 16, 18, 27, wht[6])
    c.vline(18, 17, 27, wht[3])
    c.hline(8, 18, 27, wht[3])
    c.rect(9, 17, 17, 19, red[3])
    c.set(10, 18, wht[6]); c.set(13, 18, yel[5]); c.set(15, 18, wht[6])
    for ty in (21, 23, 25):
        c.hline(9, 16, ty, nav[2])
    c.set(9, 16, red[4]); c.set(17, 16, red[4])
    # Tiny overlapping yellow sticky-note memo on corner of poster 1
    c.rect(16, 25, 19, 28, yel[5])
    c.hline(16, 19, 28, yel[3])

    # 2) Dark Rock Band Club Live Concert Poster (x=20..28, y=15..25)
    c.rect(20, 15, 28, 25, kur[0])
    c.hline(21, 27, 16, yel[4])
    # Diagonal electric guitar silhouette
    c.rect(22, 20, 24, 22, red[4])
    c.set(23, 21, wht[6])
    c.set(25, 19, org[5])
    c.set(26, 18, org[5])
    c.hline(21, 27, 24, tel[4])
    c.set(24, 15, yel[5])

    # 3) Pink Spring Club Fair Poster (x=30..39, y=16..23)
    c.rect(30, 16, 39, 23, pnk[4])
    c.rect(31, 17, 38, 18, wht[6])
    c.rect(32, 20, 37, 21, pnk[2])
    c.set(34, 16, blu[4])

    # 4) Yellow Recruitment Flyer with tear-off phone number tabs (x=9..17, y=29..35)
    c.rect(9, 29, 17, 33, yel[4])
    c.hline(10, 16, 30, red[3])
    c.hline(10, 15, 32, kur[2])
    for tx in (9, 11, 13, 15, 17):
        c.vline(tx, 34, 35, yel[5])

    # 5) Teal Coding / Study Group Poster (x=19..28, y=27..35)
    c.rect(19, 27, 28, 35, tel[3])
    c.hline(20, 27, 28, wht[6])
    c.rect(21, 30, 26, 33, nav[1])
    c.hline(22, 25, 31, grn[5])
    c.set(23, 27, red[4])

    # 6) Sign-up Sheet Clipboard + Hanging Pen (x=30..39, y=25..35)
    c.rect(30, 25, 38, 35, wht[5])
    c.rect(33, 25, 35, 26, stl[4])
    for sy in (28, 30, 32, 34):
        c.hline(31, 37, sy, stl[4])
    c.vline(33, 27, 34, blu[4])
    c.vline(39, 28, 31, kur[2])
    c.vline(39, 32, 34, blu[3])

    c.save("mo2k-c09-campus-notice-ksk")
    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c09-student-council-t (3x2 = 48x32, Class A)
# Lively club-room wooden table cluttered with festival banners, megaphone,
# scissors, notebooks, and snack bags
# ---------------------------------------------------------------------------
def gen_student_council_t() -> Image.Image:
    c = Canvas(48, 32)
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 27, 45, 29, asp[0])
    c.hline(5, 44, 30, asp[1])

    # Back recessed table legs
    c.rect(7, 18, 8, 25, wod[1])
    c.rect(39, 18, 40, 25, wod[1])

    # Tucked club-room stools underneath table
    for sx0, sx1, cols in [(12, 20, blu), (27, 35, tel)]:
        c.frame(sx0, 20, sx1, 24, kur[0])
        c.rect(sx0 + 1, 20, sx1 - 1, 22, cols[4])
        c.hline(sx0 + 1, sx1 - 1, 23, cols[2])
        c.vline(sx0 + 1, 25, 28, stl[2])
        c.vline(sx1 - 1, 25, 28, stl[1])

    # Class A Wooden Meeting Table (strictly vertical outer edges x=3..44)
    c.frame(3, 5, 44, 17, wod[0])
    c.rect(4, 6, 43, 14, ced[4])
    c.hline(4, 42, 6, ced[6])
    c.hline(4, 36, 7, ced[5])
    c.hline(4, 43, 10, ced[3])
    c.hline(4, 43, 15, ced[6])
    c.hline(4, 43, 16, flw[3])
    c.hline(4, 43, 17, wod[2])
    c.hline(6, 41, 18, wod[0])

    # Sturdy front vertical wooden table legs
    c.rect(4, 18, 6, 29, wod[2])
    c.vline(4, 18, 28, wod[0])
    c.vline(5, 18, 28, ced[4])
    c.hline(4, 6, 29, wod[0])

    c.rect(41, 18, 43, 29, wod[2])
    c.vline(41, 18, 28, wod[1])
    c.vline(42, 18, 28, ced[3])
    c.hline(41, 43, 29, wod[0])

    # --- Lively Student-Council & Festival Clutter ---
    # 1) Half-unrolled cloth festival banner with organic hand-painted calligraphy glyphs!
    c.rect(6, 7, 8, 13, wht[4])
    c.vline(7, 7, 13, wht[6])
    c.set(7, 13, R["cream"][3])
    c.rect(9, 8, 25, 12, wht[6])
    c.hline(9, 25, 13, wht[3])
    # Hand-painted festival characters ('축', '제', star, exclamation)
    # Glyph 1 (red)
    c.hline(10, 12, 9, red[3]); c.set(11, 10, red[4]); c.hline(10, 12, 11, red[3])
    # Glyph 2 (blue)
    c.vline(14, 9, 11, blu[3]); c.set(15, 10, blu[4]); c.vline(16, 9, 11, blu[3])
    # Glyph 3 (red)
    c.hline(18, 20, 9, red[4]); c.set(19, 10, red[3]); c.set(18, 11, red[3]); c.set(20, 11, red[3])
    # Gold star & exclamation accent
    c.rect(22, 9, 23, 10, org[4]); c.set(22, 9, yel[5])
    c.set(24, 9, blu[3]); c.set(24, 11, blu[3])

    # 2) Stack of council minutes notebooks & paint markers (x=10..23, y=4..7)
    c.rect(10, 4, 16, 6, nav[2])
    c.hline(10, 15, 4, nav[4])
    c.hline(10, 16, 7, wht[5])
    c.hline(19, 22, 6, red[4]); c.set(23, 6, kur[0])
    c.hline(20, 23, 7, blu[4])

    # 3) Sculpted Red-and-White Handheld Megaphone (x=27..36, y=2..8)
    c.vline(27, 2, 7, red[4])      # red rubber horn rim
    c.rect(28, 2, 29, 7, wht[6])   # wide horn front
    c.rect(30, 3, 32, 6, wht[5])   # tapered horn middle
    c.hline(28, 32, 3, wht[6])
    c.rect(33, 4, 35, 6, red[3])   # red battery housing
    c.hline(33, 35, 4, red[4])
    c.set(36, 5, kur[1])           # rear mouthpiece
    c.rect(32, 7, 33, 8, red[2])   # pistol grip handle

    # 4) Orange-handle scissors & masking tape roll (x=27..34, y=10..13)
    c.rect(27, 11, 28, 12, org[4])
    c.hline(29, 31, 11, stl[6])
    c.set(30, 12, stl[4])
    c.rect(32, 10, 34, 12, R["cream"][5])
    c.set(33, 11, ced[4])

    # 5) Crinkled snack chip bag & soda can on right (x=37..41, y=5..13)
    c.rect(37, 9, 41, 13, yel[4])
    c.hline(37, 41, 9, red[4])
    c.rect(38, 10, 40, 11, red[3])
    c.hline(37, 41, 13, org[3])
    c.rect(39, 5, 41, 8, grn[3])
    c.hline(39, 41, 5, stl[6])

    c.save("mo2k-c09-student-council-t")
    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c09-school-bell-pa (2x3 = 32x48, Class A)
# School broadcast-room PA audio rack cabinet with zone switches,
# cassette/CD deck, and glowing green VU meters
# ---------------------------------------------------------------------------
def gen_school_bell_pa() -> Image.Image:
    c = Canvas(32, 48)
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    tel = R["teal"]
    wht = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 29, 46, asp[0])
    c.hline(5, 28, 47, asp[1])

    # Strict vertical 19-inch PA audio rack cabinet (x=3..28, y=3..45)
    c.frame(3, 3, 28, 45, kur[0])

    # Class A 6px deep rectangular steel rack roof (y=3..8) + 1px front bevel (y=9) + 1px eave (y=10)
    c.rect(4, 4, 27, 8, kaw[4])
    c.hline(4, 26, 4, stl[5])
    for vx in (7, 11, 15):
        c.hline(vx, vx + 2, 6, kaw[2])
    # Glowing red/amber "ON AIR" beacon dome on top right
    c.rect(21, 4, 24, 5, kur[1])
    c.rect(21, 2, 24, 3, red[4])
    c.set(22, 2, org[5])
    c.hline(22, 23, 1, red[3])

    c.hline(4, 27, 9, stl[6])
    c.hline(4, 27, 10, kur[0])

    # Vertical rack mounting rails with silver rack screws
    c.rect(4, 11, 5, 43, kaw[3])
    c.rect(26, 11, 27, 43, kaw[2])
    for ry in range(12, 43, 5):
        c.set(4, ry, stl[6])
        c.set(27, ry, stl[5])

    # --- Unit 1 (y=11..17): Dual Glowing Green VU Meters & Master Power ---
    c.rect(6, 11, 25, 16, kur[1])
    c.hline(6, 25, 17, kur[0])
    for mx0 in (7, 15):
        c.rect(mx0, 12, mx0 + 6, 15, grn[1])
        c.hline(mx0 + 1, mx0 + 4, 12, grn[5])
        c.hline(mx0 + 1, mx0 + 4, 14, grn[4])
        c.set(mx0 + 3, 13, wht[6])  # bright VU needle highlight
        c.set(mx0 + 5, 13, yel[4])
        c.set(mx0 + 5, 12, red[4])
    c.rect(23, 13, 24, 15, red[4])

    # --- Unit 2 (y=18..24): School Bell Chime & Classroom Zone Switch Matrix ---
    c.rect(6, 18, 25, 23, stl[4])
    c.hline(6, 25, 18, stl[5])
    c.hline(6, 25, 24, kur[0])
    for zx in range(8, 22, 3):
        c.set(zx, 19, wht[6])
        c.set(zx, 20, grn[5] if zx != 17 else kur[2])
        c.set(zx, 22, kur[1])
    c.rect(22, 20, 24, 22, yel[4])  # brass CHIME trigger button

    # --- Unit 3 (y=25..31): Broadcast CD / Cassette Player Deck ---
    c.rect(6, 25, 25, 30, kur[2])
    c.hline(6, 25, 31, kur[0])
    c.rect(7, 26, 13, 29, kur[0])
    c.set(9, 27, wht[5])
    c.set(11, 27, wht[5])
    c.hline(8, 12, 28, org[3])
    c.rect(15, 26, 23, 27, tel[1])
    c.hline(16, 21, 26, tel[5])
    c.hline(15, 24, 29, kur[0])
    c.set(24, 27, grn[4])

    # --- Unit 4 (y=32..38): Multi-Channel Power Amp & Coiled Paging Handset ---
    c.rect(6, 32, 25, 37, kur[1])
    c.hline(6, 25, 38, kur[0])
    for kx in (8, 12, 16):
        c.rect(kx, 34, kx + 1, 35, stl[5])
        c.set(kx, 34, wht[6])
    # Hand-held paging mic docked on front right bracket + coiled cord
    c.rect(20, 33, 22, 35, kur[3])
    c.set(21, 33, stl[6])
    c.set(21, 36, kur[0])
    c.set(20, 37, kur[0])
    c.vline(24, 34, 36, grn[4])
    c.set(24, 33, yel[4])

    # --- Unit 5 (y=39..43): Lower Amp Cooling Louvers & Plinth ---
    c.rect(6, 39, 25, 43, kaw[2])
    for ly in (40, 42):
        c.hline(8, 23, ly, kur[0])
    c.rect(4, 44, 27, 45, kur[1])
    c.rect(5, 45, 7, 46, kur[0])
    c.rect(24, 45, 26, 46, kur[0])

    c.save("mo2k-c09-school-bell-pa")
    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c09-exam-clock-banner (2x1 = 32x16, Class B)
# Classic school front-wall pairing of a round classroom clock beside a
# framed calligraphy motto plaque
# ---------------------------------------------------------------------------
def gen_exam_clock_banner() -> Image.Image:
    c = Canvas(32, 16)
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    crm = R["cream"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    red = R["red"]
    ink = R["ink"]
    pav = R["pavement"]

    # --- Left: Hand-pixeled Symmetric 11x11 Round Analog Clock (x=1..11, y=2..12) ---
    # Classic clean 5-7-9-11-11-11-11-11-9-7-5 pixel circle (zero jagged cardinal spikes!)
    spans = [
        (2, 4, 8),
        (3, 3, 9),
        (4, 2, 10),
        (5, 1, 11),
        (6, 1, 11),
        (7, 1, 11),
        (8, 1, 11),
        (9, 1, 11),
        (10, 2, 10),
        (11, 3, 9),
        (12, 4, 8),
    ]
    span_map = {y: (x0, x1) for y, x0, x1 in spans}
    cx, cy = 6, 7
    for y, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or (y - 1 not in span_map)
                or (x < span_map[y - 1][0] or x > span_map[y - 1][1])
                or (y + 1 not in span_map)
                or (x < span_map[y + 1][0] or x > span_map[y + 1][1])
            )
            if is_border:
                if x + y <= cx + cy - 2:
                    c.set(x, y, stl[5])  # top-left brushed chrome rim highlight
                elif x + y >= cx + cy + 3:
                    c.set(x, y, kur[0])  # bottom-right dark rim
                else:
                    c.set(x, y, kur[2])
            else:
                c.set(x, y, wht[6] if (x + y <= cx + cy + 1) else wht[5])

    # Crisp 1px bottom-right wall drop shadow behind round clock
    for sx, sy in [(5, 13), (6, 13), (7, 13), (8, 13), (9, 12), (10, 11), (11, 10), (12, 7), (12, 8), (12, 9)]:
        if c.px[sx, sy][3] == 0:
            c.set(sx, sy, pav[1])

    # Clock 12/3/6/9 ticks + 10:10 hands + red second hand
    c.set(cx, cy - 3, kur[3])
    c.set(cx + 3, cy, kur[3])
    c.set(cx, cy + 3, kur[3])
    c.set(cx - 3, cy, kur[3])
    c.set(cx, cy, kur[0])
    c.set(cx - 1, cy - 1, kur[0])
    c.set(cx - 2, cy - 1, kur[1])
    c.set(cx + 1, cy - 1, kur[0])
    c.set(cx + 2, cy - 2, kur[0])
    c.set(cx, cy + 1, red[3])
    c.set(cx, cy + 2, red[4])

    # --- Right: Framed Calligraphy Motto Plaque '급훈' (x=14..30, y=2..13) ---
    c.hline(15, 30, 14, pav[1])
    c.vline(31, 3, 14, pav[1])

    # Hanging cord peak above center
    c.set(21, 1, stl[3])
    c.set(22, 1, stl[3])

    # Slim Class B 1-2px dark walnut & gold-fillet frame
    c.frame(14, 2, 30, 13, wod[0])
    c.hline(14, 29, 2, ced[5])
    c.hline(15, 29, 3, wod[3])
    c.vline(15, 3, 12, wod[4])
    c.vline(29, 3, 12, wod[2])
    c.hline(15, 29, 12, wod[2])

    # Gold inner mat fillet & warm rice-paper calligraphy field (x=16..28, y=4..11)
    c.frame(16, 4, 28, 11, yel[3])
    c.hline(16, 27, 4, yel[4])
    c.rect(17, 5, 27, 10, crm[6])
    c.hline(17, 27, 5, wht[6])

    # 3 distinct brush calligraphy glyphs + red square artist seal
    # Glyph 1 (x=18..19, y=6..9)
    c.set(18, 6, ink[0]); c.set(19, 6, ink[1])
    c.set(18, 7, ink[0]); c.set(19, 8, ink[0]); c.hline(18, 19, 9, ink[0])
    # Glyph 2 (x=21..22, y=6..9)
    c.hline(21, 22, 6, ink[0]); c.set(21, 7, ink[0]); c.set(22, 8, ink[0]); c.set(21, 9, ink[1])
    # Glyph 3 (x=24..25, y=6..9)
    c.set(24, 6, ink[0]); c.hline(24, 25, 7, ink[0]); c.set(24, 9, ink[0]); c.set(25, 9, ink[1])
    # Red artist seal stamp at lower-right (x=26, y=8..9)
    c.vline(26, 8, 9, red[3])

    c.save("mo2k-c09-exam-clock-banner")
    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c09-campus-cert-kiosk (2x3 = 32x48, Class B)
# University admin hall automated transcript & student-ID certificate
# dispenser kiosk with slim touchscreen
# ---------------------------------------------------------------------------
def gen_campus_cert_kiosk() -> Image.Image:
    c = Canvas(32, 48)
    nav = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    tel = R["teal"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 28, 46, asp[0])
    c.hline(6, 27, 47, asp[1])

    # Upper touchscreen housing (strictly vertical x=5..26, y=2..22)
    c.frame(5, 2, 26, 22, nav[0])
    # Class B Upper Cap: 5px top plane (y=2..6) + 1px front bevel (y=7)
    c.rect(6, 3, 25, 6, nav[3])
    c.hline(6, 24, 3, nav[4])
    c.hline(6, 25, 7, blu[5])

    # Illuminated university header fascia (y=8..10)
    c.rect(6, 8, 25, 10, nav[1])
    c.rect(7, 9, 8, 9, yel[5])
    for hx in range(11, 24, 2):
        c.set(hx, 9, wht[6])

    # Sleek cool-white side cheeks flanking slim recessed touchscreen (y=11..22)
    c.rect(6, 11, 7, 22, cwh[4])
    c.vline(6, 11, 22, cwh[5])
    c.rect(24, 11, 25, 22, cwh[3])

    # Slim touchscreen with 1px dark bezel (x=8..23, y=11..22)
    c.frame(8, 11, 23, 22, kur[0])
    c.rect(9, 12, 22, 21, blu[1])
    c.hline(9, 22, 12, blu[4])
    c.rect(10, 14, 15, 18, wht[6])
    c.hline(11, 14, 15, blu[3])
    c.hline(11, 13, 17, stl[4])
    c.rect(16, 14, 21, 18, tel[4])
    c.hline(17, 20, 15, wht[6])
    c.hline(17, 19, 17, nav[1])
    c.rect(12, 19, 19, 20, org[4])
    c.set(10, 13, gls[6])
    c.set(11, 12, gls[6])

    # --- Class B Deep Protruding Lower Console & A4 Printer Cabinet (x=4..27, y=23..45) ---
    c.frame(4, 23, 27, 45, kur[0])
    # 5px deep horizontal 3/4 console counter deck (y=23..27) + 1px front bevel (y=28)
    c.rect(5, 23, 26, 27, cwh[4])
    c.hline(5, 25, 23, cwh[5])
    c.hline(5, 26, 28, wht[6])

    # Console peripherals: green fingerprint reader, card slot & blue student-ID RFID pad
    c.rect(7, 24, 10, 26, kur[1])
    c.rect(8, 25, 9, 25, grn[5])
    c.hline(13, 16, 25, kur[0])
    c.rect(19, 24, 24, 26, nav[2])
    c.rect(20, 25, 23, 25, blu[5])

    # Front lower cabinet with navy side accent stripes & white center body
    c.rect(5, 29, 6, 43, nav[2])
    c.vline(5, 29, 43, nav[3])
    c.rect(25, 29, 26, 43, nav[1])
    c.rect(7, 29, 24, 43, cwh[3])
    c.hline(7, 24, 29, cwh[2])

    # Recessed dark A4 certificate dispenser bay (x=8..23, y=31..37)
    c.frame(8, 31, 23, 37, kur[2])
    c.rect(9, 32, 22, 36, kur[0])
    c.hline(10, 21, 32, grn[4])

    # Freshly printed white official transcript sticking out with red university seal!
    c.rect(10, 33, 21, 38, wht[6])
    c.vline(21, 34, 38, cwh[3])
    c.hline(10, 21, 38, cwh[4])
    c.hline(12, 19, 34, nav[3])
    c.hline(12, 17, 36, stl[4])
    c.rect(18, 36, 19, 37, red[4])

    # Lower maintenance door seam & lock
    c.frame(8, 40, 23, 43, cwh[2])
    c.set(21, 41, stl[5])
    c.rect(5, 44, 26, 45, kur[1])

    c.save("mo2k-c09-campus-cert-kiosk")
    return c.img


def build_preview_4x(items: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 290
    cell_h = 250
    pad = 20
    header_h = 56
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 18),
        "Modern Objects 2000 - c09_b02 (University Lecture / Faculty / Auditorium / Student Council) - 4x QA Sheet",
        fill=(240, 238, 232, 255),
        font=font,
    )

    for idx, (item_id, meta, img) in enumerate(items):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + row * cell_h

        draw.rounded_rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            radius=8,
            fill=(48, 50, 64, 255),
            outline=(78, 82, 100, 255),
        )

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        ix = x0 + (cell_w - up.width) // 2
        iy = y0 + 24 + (180 - up.height) // 2

        for cy in range(0, up.height, 16):
            for cx in range(0, up.width, 16):
                chk = (60, 63, 78, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (53, 56, 70, 255)
                draw.rectangle(
                    [ix + cx, iy + cy, ix + min(up.width, cx + 16) - 1, iy + min(up.height, cy + 16) - 1],
                    fill=chk,
                )

        sheet.alpha_composite(up, (ix, iy))
        draw.rectangle([ix - 1, iy - 1, ix + up.width, iy + up.height], outline=(110, 116, 138, 255))

        short_id = item_id.replace("mo2k-c09-", "")
        draw.text((x0 + 14, y0 + cell_h - 38), short_id, fill=(245, 242, 230, 255), font=font)
        draw.text((x0 + 14, y0 + cell_h - 22), meta, fill=(176, 184, 204, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    specs = [
        ("mo2k-c09-lecture-bench-row", "4x2 (64x32) | Class A", gen_lecture_bench_row()),
        ("mo2k-c09-lecture-desk-prof", "3x2 (48x32) | Class B", gen_lecture_desk_prof()),
        ("mo2k-c09-faculty-desk-clut", "3x2 (48x32) | Class B", gen_faculty_desk_clut()),
        ("mo2k-c09-auditorium-seats", "4x2 (64x32) | Class A", gen_auditorium_seats()),
        ("mo2k-c09-trophy-case-sch", "3x3 (48x48) | Class A", gen_trophy_case_sch()),
        ("mo2k-c09-campus-notice-ksk", "3x3 (48x48) | Class B", gen_campus_notice_ksk()),
        ("mo2k-c09-student-council-t", "3x2 (48x32) | Class A", gen_student_council_t()),
        ("mo2k-c09-school-bell-pa", "2x3 (32x48) | Class A", gen_school_bell_pa()),
        ("mo2k-c09-exam-clock-banner", "2x1 (32x16) | Class B", gen_exam_clock_banner()),
        ("mo2k-c09-campus-cert-kiosk", "2x3 (32x48) | Class B", gen_campus_cert_kiosk()),
    ]
    build_preview_4x(specs)
    print(f"Generated {len(specs)} sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
