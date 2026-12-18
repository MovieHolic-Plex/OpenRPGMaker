#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — c09_b01 (Classroom & Hallway 10 items).

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGB, binary alpha, 0 pure black).
Perspective: Strict 3/4 top-down orthographic following Form-Class A/B/C physical depth rules.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def hex_rgb(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_rgb(c) for c in vals] for k, vals in data["ramps"].items()}


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def wood_plane(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        base_idx: int = 5,
        seed: int = 0,
    ) -> None:
        """Render warm top-left lit varnished wood surface with subtle horizontal grain."""
        hi = ramp[min(len(ramp) - 1, base_idx + 1)]
        mid = ramp[base_idx]
        lo = ramp[max(0, base_idx - 1)]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = ((x * 7 + y * 13 + seed) % 11)
                if y == y0 and x < (x0 + x1) // 2 + 3:
                    c = hi
                elif v in (0, 1) and (x + y) % 3 == 0:
                    c = hi if y < (y0 + y1) // 2 + 1 else mid
                elif v in (8, 9):
                    c = lo
                else:
                    c = mid
                self.set(x, y, c)

    def save(self, name: str) -> Path:
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Helper sub-elements for Student Desks & Chairs (Class C)
# ---------------------------------------------------------------------------
def _draw_single_student_desk_and_chair(
    cv: Canvas,
    dx0: int,
    dx1: int,
    chair_y_off: int = 0,
    seed: int = 0,
) -> None:
    cedar = R["cedar"]
    wood = R["wood"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]

    # Ground contact shadow (desk + chair footprint)
    cv.rect(dx0 + 1, 26, dx1 - 1, 28, pave[1])
    cv.rect(dx0 + 4, 28 + chair_y_off, dx1 - 4, 30 + chair_y_off, pave[0])
    cv.hline(dx0 + 3, dx1 - 3, 29 + chair_y_off, pave[1])

    # Rear tubular steel desk legs (darker & ending higher at y=24 for Class C 3/4 depth)
    cv.vline(dx0 + 2, 14, 24, steel[1])
    cv.vline(dx0 + 3, 14, 24, steel[2])
    cv.vline(dx1 - 3, 14, 24, steel[2])
    cv.vline(dx1 - 2, 14, 24, steel[1])
    cv.set(dx0 + 2, 24, kuro[1])
    cv.set(dx1 - 2, 24, kuro[1])

    # Under-desk open-front steel book cubby (y=14..17)
    cv.rect(dx0 + 2, 14, dx1 - 2, 17, steel[2])
    cv.hline(dx0 + 3, dx1 - 3, 14, steel[1])
    cv.rect(dx0 + 3, 15, dx1 - 3, 16, steel[0])
    cv.hline(dx0 + 2, dx1 - 2, 17, steel[3])

    # Front tubular steel desk legs (brighter 2px cylinder shading, reaching y=27)
    cv.vline(dx0 + 1, 13, 26, steel[4])
    cv.vline(dx0 + 2, 13, 26, steel[2])
    cv.hline(dx0 + 1, dx0 + 2, 27, kuro[1])

    cv.vline(dx1 - 2, 13, 26, steel[4])
    cv.vline(dx1 - 1, 13, 26, steel[1])
    cv.hline(dx1 - 2, dx1 - 1, 27, kuro[1])

    # Horizontal side stretcher bar glimpse
    cv.set(dx0 + 2, 22, steel[3])
    cv.set(dx1 - 2, 22, steel[2])

    # Desk tabletop (9px deep 3/4 plane: y=4..12, front edge y=13)
    cv.box_outline(dx0, 4, dx1, 13, wood[2])
    cv.hline(dx0 + 1, dx1 - 1, 4, wood[2])
    cv.wood_plane(dx0 + 1, 5, dx1 - 1, 11, cedar, base_idx=5, seed=seed)
    # Rounded corner softening (top-left/right 1px inset)
    cv.set(dx0, 4, TRANSPARENT)
    cv.set(dx1, 4, TRANSPARENT)
    cv.set(dx0 + 1, 4, wood[2])
    cv.set(dx1 - 1, 4, wood[2])
    # Front desktop bevel & thickness
    cv.hline(dx0 + 1, dx1 - 1, 12, cedar[6])
    cv.hline(dx0 + 1, dx1 - 1, 13, cedar[2])
    cv.set(dx0, 13, wood[2])
    cv.set(dx1, 13, wood[2])

    # Matching student chair in front (facing north into the desk)
    cx0 = dx0 + 4
    cx1 = dx1 - 4
    cy = 15 + chair_y_off

    # Seat pan (3/4 top plane extending north toward desk: cy+3..cy+6)
    cv.rect(cx0, cy + 3, cx1, cy + 6, cedar[4])
    cv.box_outline(cx0, cy + 3, cx1, cy + 6, wood[2])
    cv.hline(cx0 + 1, cx1 - 1, cy + 4, cedar[5])  # lit front-ish seat plane peeking through gap!
    cv.hline(cx0 + 1, cx1 - 1, cy + 5, cedar[3])  # seat shadow under backrest

    # Rear chair legs (closer to desk, darker & shorter)
    cv.vline(cx0 + 1, cy + 7, cy + 11, steel[1])
    cv.vline(cx1 - 1, cy + 7, cy + 11, steel[1])

    # Vertical tubular steel backrest side posts bridging backrest -> seat -> front legs
    cv.vline(cx0 + 1, cy + 1, cy + 13, steel[4])
    cv.vline(cx0 + 2, cy + 3, cy + 13, steel[2])
    cv.set(cx0 + 1, cy + 14, kuro[1])

    cv.vline(cx1 - 2, cy + 3, cy + 13, steel[4])
    cv.vline(cx1 - 1, cy + 1, cy + 13, steel[1])
    cv.set(cx1 - 1, cy + 14, kuro[1])

    # Open 1px gap at cy+3 between backrest slat (cy..cy+2) and seat pan below!
    cv.hline(cx0 + 2, cx1 - 2, cy + 3, cedar[3])

    # Curved 3px wooden backrest slat (cy..cy+2) mounted at top of posts
    cv.rect(cx0, cy, cx1, cy + 2, cedar[4])
    cv.hline(cx0 + 1, cx1 - 1, cy, cedar[6])      # 1px top highlight edge of backrest
    cv.hline(cx0 + 1, cx1 - 1, cy + 1, cedar[5])  # warm wood face
    cv.hline(cx0, cx1, cy + 2, wood[2])           # crisp bottom edge of backrest slat
    cv.vline(cx0, cy, cy + 2, wood[2])
    cv.vline(cx1, cy, cy + 2, wood[2])
    # Two chrome rivets attaching backrest slat to steel posts
    cv.set(cx0 + 2, cy + 1, steel[6])
    cv.set(cx1 - 2, cy + 1, steel[6])

    # Under-seat cross stretcher bar
    cv.hline(cx0 + 3, cx1 - 3, cy + 9, steel[2])


# ---------------------------------------------------------------------------
# 1. mo2k-c09-student-desk-set (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def make_student_desk_set() -> Path:
    cv = Canvas(32, 32)
    _draw_single_student_desk_and_chair(cv, dx0=3, dx1=24, chair_y_off=0, seed=3)

    white = R["white"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    yellow = R["yellow"]
    steel = R["steel"]
    cream = R["cream"]

    # Peek of workbook in under-desk cubby
    cv.hline(7, 13, 15, cream[5])
    cv.hline(15, 20, 15, blue[4])

    # Open textbook on desktop (x=5..15, y=6..10)
    cv.rect(5, 6, 15, 10, blue[2])  # book cover rim
    cv.rect(6, 6, 9, 9, white[6])   # left page
    cv.vline(10, 6, 9, white[3])    # center spine crease
    cv.rect(11, 6, 14, 9, white[5]) # right page
    # Page lines & diagram
    cv.hline(7, 8, 7, steel[4])
    cv.hline(7, 9, 8, steel[4])
    cv.rect(12, 7, 13, 8, blue[4])
    cv.set(10, 10, red[3])          # red bookmark ribbon

    # Pencil & eraser on right side of desk
    cv.hline(17, 21, 8, yellow[4])
    cv.set(17, 8, cream[5])
    cv.set(22, 8, red[4])
    cv.rect(18, 10, 20, 10, white[6])
    cv.set(19, 10, blue[4])

    # Chrome side hook & hanging navy school bookbag (x=25..29, y=11..23)
    cv.set(25, 11, steel[5])
    cv.set(26, 12, navy[1])
    cv.set(25, 13, navy[1])
    # Bag body
    cv.rect(25, 14, 29, 22, navy[2])
    cv.box_outline(25, 14, 29, 22, navy[0])
    # Top flap & gold buckle
    cv.rect(26, 14, 28, 17, navy[3])
    cv.hline(26, 28, 15, navy[4])
    cv.set(27, 17, yellow[4])
    # Lower pocket & red charm
    cv.rect(26, 19, 28, 21, navy[1])
    cv.hline(26, 28, 19, navy[3])
    cv.set(29, 18, red[4])
    cv.set(29, 19, yellow[5])

    return cv.save("mo2k-c09-student-desk-set")


# ---------------------------------------------------------------------------
# 2. mo2k-c09-student-desk-pair (3x2 = 48x32, Class C)
# ---------------------------------------------------------------------------
def make_student_desk_pair() -> Path:
    cv = Canvas(48, 32)
    # Left & right paired student desks pushed side-by-side
    _draw_single_student_desk_and_chair(cv, dx0=4, dx1=23, chair_y_off=0, seed=5)
    _draw_single_student_desk_and_chair(cv, dx0=24, dx1=43, chair_y_off=1, seed=17)

    white = R["white"]
    blue = R["blue"]
    pink = R["pink"]
    teal = R["teal"]
    green = R["green"]
    red = R["red"]
    yellow = R["yellow"]
    cream = R["cream"]
    steel = R["steel"]

    # Cubby book edges
    cv.hline(7, 12, 15, pink[4])
    cv.hline(14, 19, 15, cream[5])
    cv.hline(27, 33, 15, green[4])
    cv.hline(35, 40, 15, yellow[4])

    # Left desk props: open spiral notebook + sky-blue zipper pencil case
    cv.rect(6, 6, 14, 10, white[3])
    cv.rect(6, 6, 9, 9, white[6])
    cv.vline(10, 6, 9, steel[3])
    cv.rect(11, 6, 14, 9, white[5])
    cv.hline(7, 8, 7, pink[3])
    cv.hline(12, 13, 8, steel[4])
    # Sky-blue pencil case
    cv.rect(16, 7, 21, 9, blue[4])
    cv.hline(16, 21, 7, blue[5])
    cv.hline(16, 21, 9, blue[2])
    cv.set(16, 8, yellow[4])

    # Right desk props: green textbook + open pad + coral-red tin pencil box
    cv.rect(26, 6, 31, 10, green[2])
    cv.rect(27, 6, 30, 9, green[3])
    cv.hline(27, 30, 7, green[5])
    cv.rect(28, 7, 34, 10, white[6])
    cv.hline(29, 33, 8, steel[4])
    cv.hline(29, 32, 9, blue[4])
    # Red pencil case + yellow pencil
    cv.rect(36, 6, 41, 8, red[3])
    cv.hline(36, 41, 6, red[4])
    cv.hline(36, 40, 10, yellow[4])

    # Left outer hook: hanging pink/coral backpack (x=0..4, y=11..22)
    cv.set(3, 11, steel[5])
    cv.set(2, 12, pink[1])
    cv.set(3, 12, pink[1])
    cv.rect(0, 14, 4, 22, pink[3])
    cv.box_outline(0, 14, 4, 22, pink[0])
    cv.hline(1, 3, 13, pink[0])
    cv.hline(1, 3, 14, pink[5])       # rounded top shoulder
    cv.rect(1, 15, 3, 17, pink[4])
    cv.rect(1, 19, 3, 21, cream[5])   # lower front zip pouch
    cv.hline(1, 3, 18, pink[1])
    cv.set(2, 18, yellow[4])

    # Right outer hook: hanging teal sporty backpack (x=43..47, y=11..22)
    cv.set(44, 11, steel[5])
    cv.set(44, 12, teal[1])
    cv.set(45, 12, teal[1])
    cv.rect(43, 14, 47, 22, teal[2])
    cv.box_outline(43, 14, 47, 22, teal[0])
    cv.hline(44, 46, 13, teal[0])
    cv.hline(44, 46, 14, teal[4])     # rounded top shoulder
    cv.rect(44, 15, 46, 17, teal[3])
    cv.hline(44, 46, 17, yellow[4])   # sporty yellow stripe
    cv.rect(44, 19, 46, 21, teal[1])
    cv.hline(44, 46, 18, teal[4])

    return cv.save("mo2k-c09-student-desk-pair")


# ---------------------------------------------------------------------------
# 3. mo2k-c09-chalkboard-green (4x2 = 64x32, Class B)
# ---------------------------------------------------------------------------
def make_chalkboard_green() -> Path:
    cv = Canvas(64, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    midori = R["midori"]
    white = R["white"]
    yellow = R["yellow"]
    pink = R["pink"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    cream = R["cream"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]
    glass = R["glass"]

    # Wall drop shadow below chalk tray
    cv.rect(2, 28, 62, 29, pave[1])
    cv.hline(3, 61, 28, pave[0])

    # Slim 2px Class B light-oak wall frame (x=2..61, y=2..25)
    cv.rect(2, 2, 61, 25, cedar[4])
    cv.box_outline(2, 2, 61, 25, wood[1])
    # Top 2px frame moulding (1px bright top edge + 1px front face, NO thick brick top!)
    cv.hline(3, 60, 2, cedar[6])
    cv.hline(3, 60, 3, cedar[5])
    # Left/right slim 2px oak stiles
    cv.vline(3, 3, 24, cedar[5])
    cv.vline(60, 3, 24, cedar[3])

    # Dark-green slate chalkboard surface (x=4..59, y=4..23)
    cv.rect(4, 4, 59, 23, midori[2])
    # Inner frame cast shadow (top & left 1px)
    cv.hline(4, 59, 4, midori[0])
    cv.vline(4, 4, 23, midori[1])
    cv.hline(4, 59, 23, midori[1])

    # Subtle wiped-chalk dust clouds across board
    for y in range(6, 22):
        for x in range(6, 58):
            h = (x * 11 + y * 17) % 23
            if 16 <= x <= 43 and 7 <= y <= 20 and h in (0, 1, 2):
                cv.set(x, y, midori[3])
            elif h == 0:
                cv.set(x, y, midori[1])

    # Left section: Date & Duty column (x=6..14)
    cv.vline(15, 5, 22, midori[4])
    cv.hline(7, 12, 6, yellow[5])  # Date header
    cv.hline(7, 13, 8, midori[4])
    cv.hline(7, 11, 10, white[5])
    cv.hline(7, 13, 12, midori[6])
    cv.hline(7, 10, 15, pink[4])
    cv.hline(7, 12, 17, white[5])
    cv.hline(7, 11, 19, midori[6])

    # Center section: Crisp math geometry & quadratic formula (x=18..43)
    # Coordinate axes
    cv.vline(22, 7, 20, midori[5])
    cv.hline(19, 32, 18, midori[5])
    cv.set(22, 6, white[5])
    cv.set(33, 18, white[5])
    # Chalk right triangle / parabola plot in yellow & cyan
    pts_yellow = [(20, 16), (21, 13), (22, 11), (23, 10), (24, 9), (25, 9), (26, 10), (27, 11), (28, 13), (29, 16), (30, 19)]
    for px, py in pts_yellow:
        cv.set(px, py, yellow[5])
    # Pink tangent / secant line & vertex dot
    for i in range(9):
        cv.set(21 + i, 17 - i, pink[4])
    cv.set(24, 9, white[6])

    # Chalk math equations on right of graph (x=34..43)
    # Top formula: f(x) = ax^2
    cv.hline(34, 36, 8, white[6])
    cv.set(38, 8, midori[6])
    cv.hline(40, 43, 8, yellow[5])
    cv.set(43, 7, white[6])
    # Second formula line
    cv.hline(34, 35, 11, white[5])
    cv.hline(37, 42, 11, white[6])
    # Boxed answer in pink chalk
    cv.box_outline(34, 14, 43, 18, pink[4])
    cv.hline(36, 41, 16, white[6])

    # Right section: Homework column + Magnet-pinned white notice sheet (x=45..58)
    cv.vline(45, 5, 22, midori[4])
    # Pinned white notice slip (x=48..57, y=6..13)
    cv.rect(49, 7, 58, 14, midori[0])  # drop shadow
    cv.rect(48, 6, 57, 13, white[6])
    cv.hline(48, 57, 13, white[4])
    cv.hline(49, 55, 8, steel[3])
    cv.hline(49, 56, 10, steel[4])
    cv.hline(49, 53, 11, red[3])
    # Colorful round magnets
    cv.set(49, 6, red[4])
    cv.set(56, 6, blue[4])
    cv.set(47, 16, yellow[4])
    cv.hline(49, 56, 16, glass[6])
    cv.hline(49, 55, 19, white[5])

    # Protruding 3/4 chalk tray ledge at bottom (x=1..62, y=24..27)
    cv.rect(1, 24, 62, 27, steel[4])
    cv.box_outline(1, 24, 62, 27, steel[1])
    cv.hline(2, 61, 24, steel[6])  # bright top front lip of tray
    cv.hline(2, 61, 25, steel[3])  # inner groove
    cv.hline(2, 61, 26, cedar[5])  # oak/metal front trim strip

    # Classic felt chalkboard eraser resting on tray (x=14..20, y=22..25)
    cv.rect(14, 22, 20, 23, navy[3])
    cv.hline(14, 20, 22, navy[4])
    cv.hline(14, 20, 24, cream[5])
    cv.hline(14, 20, 25, kuro[1])

    # Loose colorful chalk sticks in tray groove
    cv.hline(25, 27, 24, white[6])
    cv.hline(29, 31, 25, yellow[5])
    cv.hline(34, 36, 24, pink[4])
    cv.hline(38, 39, 25, white[6])
    cv.hline(41, 43, 24, glass[6])

    # Wooden teacher's triangle ruler resting on right end of tray (x=49..56, y=19..24)
    for dy in range(6):
        cv.hline(50, 50 + dy, 19 + dy, yellow[4])
    cv.vline(50, 19, 24, yellow[5])
    cv.hline(50, 55, 24, yellow[3])
    cv.set(51, 22, midori[2])
    cv.set(51, 23, midori[2])
    cv.set(52, 23, midori[2])

    return cv.save("mo2k-c09-chalkboard-green")


# ---------------------------------------------------------------------------
# 4. mo2k-c09-teacher-podium-cls (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def make_teacher_podium_cls() -> Path:
    cv = Canvas(32, 32)
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    cha = R["cha"]
    wood = R["wood"]
    navy = R["navy"]
    white = R["white"]
    red = R["red"]
    blue = R["blue"]
    yellow = R["yellow"]
    pink = R["pink"]
    steel = R["steel"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(3, 29, 29, 30, pave[1])
    cv.hline(4, 28, 29, pave[0])

    # Strictly vertical Class A outer wooden cabinet body (x=3..28, y=3..28)
    # Raised back/side lectern book-stop gallery rail (y=3..4)
    cv.rect(3, 3, 28, 12, wood[1])
    cv.hline(4, 27, 3, cedar[6])
    cv.hline(4, 27, 4, cedar[4])

    # 8px deep rectangular 3/4 oak desktop plane (x=4..27, y=4..11)
    cv.wood_plane(4, 4, 27, 11, cedar, base_idx=5, seed=9)
    # Slight raised back lip
    cv.hline(4, 27, 3, cedar[6])
    cv.vline(3, 3, 12, wood[1])
    cv.vline(28, 3, 12, wood[1])
    cv.vline(4, 4, 11, cedar[6])
    # 1px crisp front edge (y=12) + 2px overhanging eave shadow (y=13..14)
    cv.hline(4, 27, 12, cedar[6])
    cv.hline(3, 28, 13, wood[2])
    cv.hline(4, 27, 14, wood[0])

    # Props on podium top plane:
    # 1) Open navy attendance register (출석부, x=6..15, y=5..10)
    cv.rect(6, 5, 15, 10, navy[1])
    cv.rect(7, 5, 10, 9, white[6])
    cv.vline(11, 5, 9, steel[4])
    cv.rect(12, 5, 14, 9, white[5])
    # Attendance grid lines
    cv.hline(8, 9, 6, blue[4])
    cv.hline(8, 9, 8, steel[4])
    cv.hline(12, 13, 6, steel[4])
    cv.hline(12, 13, 8, steel[4])
    # Red grading pen resting diagonally across register
    cv.set(12, 7, red[3])
    cv.set(13, 8, red[4])
    cv.set(14, 9, red[3])
    cv.set(15, 10, red[2])

    # 2) Open blue chalk box on upper right (x=18..24, y=4..7)
    cv.rect(18, 4, 24, 7, blue[2])
    cv.rect(19, 4, 23, 5, blue[4])
    cv.set(19, 5, white[6])
    cv.set(20, 5, yellow[5])
    cv.set(21, 5, pink[4])
    cv.set(22, 5, white[6])
    cv.hline(19, 23, 6, blue[5])

    # 3) Slender bamboo pointer stick (지휘봉, x=17..26, y=9..10)
    cv.hline(17, 25, 10, yellow[5])
    cv.hline(17, 18, 10, floorwood[2])  # grip handle
    cv.set(26, 10, red[4])              # red pointer tip

    # Front vertical panelled podium body (x=4..27, y=15..28 — strictly vertical walls!)
    cv.rect(4, 15, 27, 28, cha[5])
    cv.vline(4, 14, 28, wood[1])
    cv.vline(27, 14, 28, wood[1])
    cv.vline(5, 15, 27, cedar[5])  # left vertical highlight stile

    # Twin recessed warm-oak front panels (left x=7..14, right x=17..24, y=16..25)
    for px0, px1 in ((7, 14), (17, 24)):
        cv.rect(px0, 16, px1, 25, cha[4])
        cv.hline(px0, px1, 16, wood[2])     # upper inner shadow
        cv.vline(px0, 16, 25, wood[2])      # left inner shadow
        cv.hline(px0 + 1, px1, 25, cedar[5])  # lower inner bevel highlight
        cv.vline(px1, 17, 25, cedar[5])
        # Subtle vertical woodgrain inside panel
        cv.vline(px0 + 3, 18, 24, cha[3])
        cv.vline(px0 + 5, 17, 23, cedar[4])

    # Small brass school emblem plaque centered near top of podium front (x=14..17, y=16..18)
    cv.rect(15, 16, 16, 17, yellow[4])
    cv.set(15, 16, yellow[5])

    # Heavy dark-oak recessed plinth base (y=27..28)
    cv.hline(5, 26, 27, wood[2])
    cv.hline(4, 27, 28, wood[1])

    return cv.save("mo2k-c09-teacher-podium-cls")


# ---------------------------------------------------------------------------
# 5. mo2k-c09-classroom-lockers (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def make_classroom_lockers() -> Path:
    cv = Canvas(48, 48)
    cream = R["cream"]
    blue = R["blue"]
    tile = R["tile"]
    steel = R["steel"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    red = R["red"]
    green = R["green"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(3, 45, 45, 46, pave[1])
    cv.hline(4, 44, 45, pave[0])

    # Strictly vertical Class A cabinet carcass (x=3..44, y=6..44)
    # 7px deep 3/4 cream-steel top plane (y=6..12) + 1px front lip (y=13) + 1px eave shadow (y=14)
    cv.rect(3, 6, 44, 44, cream[4])
    cv.box_outline(3, 6, 44, 44, steel[1])

    # Top plane shading
    cv.rect(4, 7, 43, 12, cream[5])
    cv.hline(4, 43, 7, cream[6])
    cv.vline(4, 7, 12, cream[6])
    cv.hline(4, 43, 13, cream[6])  # crisp front edge
    cv.hline(4, 43, 14, cream[1])  # eave overhang shadow

    # Props resting on top of classroom lockers (y=2..11):
    # 1) Stack of colorful student textbooks on left (x=7..17, y=4..10)
    # Bottom book (blue)
    cv.rect(7, 8, 17, 10, blue[2])
    cv.hline(8, 16, 8, blue[4])
    cv.hline(8, 16, 9, white[5])
    # Middle book (red)
    cv.rect(8, 6, 16, 7, red[2])
    cv.hline(9, 15, 6, red[4])
    cv.hline(9, 15, 7, white[6])
    # Top book (green)
    cv.rect(8, 3, 15, 5, green[2])
    cv.rect(9, 3, 14, 4, green[4])
    cv.hline(9, 14, 5, white[6])

    # 2) Yellow recorder / art tube case in middle (x=21..30, y=8..10)
    cv.rect(21, 8, 30, 10, yellow[3])
    cv.hline(21, 30, 8, yellow[5])
    cv.vline(21, 8, 10, yellow[2])
    cv.vline(30, 8, 10, yellow[2])
    cv.set(25, 9, white[6])

    # 3) Classroom sky-blue tissue box on right (x=34..41, y=5..10)
    cv.rect(34, 7, 41, 10, blue[3])
    cv.hline(34, 41, 7, blue[5])
    cv.box_outline(34, 7, 41, 10, blue[1])
    # White tissue tuft popping out
    cv.rect(36, 5, 39, 7, white[6])
    cv.set(37, 4, white[6])
    cv.set(38, 5, white[5])

    # Front face: 6 cubby lockers (3 columns x 2 rows)
    cols = [(5, 16), (18, 29), (31, 42)]
    rows = [(15, 28), (30, 42)]

    # Dividers & frame highlights
    cv.vline(4, 15, 43, cream[5])
    cv.hline(4, 43, 29, cream[3])
    cv.vline(17, 15, 42, cream[3])
    cv.vline(30, 15, 42, cream[3])

    for r_idx, (ry0, ry1) in enumerate(rows):
        for c_idx, (cx0, cx1) in enumerate(cols):
            ajar = (r_idx == 0 and c_idx == 1)  # Locker #2 slightly ajar!
            if not ajar:
                # Powder light-blue painted steel door
                cv.rect(cx0, ry0, cx1, ry1, blue[5])
                cv.hline(cx0, cx1, ry0, tile[6])
                cv.vline(cx0, ry0, ry1, tile[6])
                cv.hline(cx0, cx1, ry1, tile[3])
                cv.vline(cx1, ry0, ry1, tile[3])

                # Crisp white number plate at top center
                mx = (cx0 + cx1) // 2
                cv.rect(mx - 2, ry0 + 2, mx + 1, ry0 + 3, white[6])
                cv.set(mx, ry0 + 2, blue[2])

                # 3 louvered ventilation slits
                for vy in (ry0 + 6, ry0 + 8, ry0 + 10):
                    cv.hline(cx0 + 3, cx1 - 3, vy, tile[3])

                # Recessed chrome latch handle on right
                cv.rect(cx1 - 2, ry0 + 6, cx1 - 1, ry0 + 8, steel[5])
                cv.set(cx1 - 2, ry0 + 7, steel[2])
            else:
                # Slightly ajar cubby door! Dark interior gap on right & top, books peeking inside
                cv.rect(cx0, ry0, cx1, ry1, kuro[1])
                # Books peeking in right gap (x=cx1-2..cx1)
                cv.vline(cx1 - 1, ry0 + 4, ry1 - 1, red[4])
                cv.vline(cx1 - 2, ry0 + 5, ry1 - 1, yellow[4])
                # Swung door panel: hinged flush on left (ry0..ry1), swinging forward 1px lower on right!
                cv.rect(cx0, ry0, cx0 + 3, ry1, blue[5])
                cv.rect(cx0 + 4, ry0 + 1, cx1 - 3, ry1 + 1, blue[5])
                cv.vline(cx0, ry0, ry1, tile[6])
                cv.hline(cx0, cx0 + 3, ry0, tile[6])
                cv.hline(cx0 + 4, cx1 - 3, ry0 + 1, tile[6])
                cv.vline(cx1 - 3, ry0 + 1, ry1 + 1, steel[6])  # bright swung door edge
                cv.hline(cx0, cx0 + 3, ry1, tile[3])
                cv.hline(cx0 + 4, cx1 - 3, ry1 + 1, tile[2])
                # Number plate & vents on ajar door
                mx = (cx0 + cx1 - 3) // 2
                cv.rect(mx - 1, ry0 + 3, mx + 1, ry0 + 4, white[6])
                cv.set(mx, ry0 + 3, blue[2])
                for vy in (ry0 + 7, ry0 + 9, ry0 + 11):
                    cv.hline(cx0 + 2, cx1 - 5, vy, tile[3])
                cv.rect(cx1 - 4, ry0 + 7, cx1 - 4, ry0 + 9, steel[5])

    # Recessed dark steel kickplate plinth (y=43..44)
    cv.hline(4, 43, 43, steel[2])
    cv.hline(3, 44, 44, steel[1])

    return cv.save("mo2k-c09-classroom-lockers")


# ---------------------------------------------------------------------------
# 6. mo2k-c09-shoe-cubby-hall (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def make_shoe_cubby_hall() -> Path:
    cv = Canvas(48, 48)
    cedar = R["cedar"]
    cha = R["cha"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    white = R["white"]
    yellow = R["yellow"]
    blue = R["blue"]
    red = R["red"]
    green = R["green"]
    navy = R["navy"]
    cream = R["cream"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(3, 45, 45, 46, pave[1])
    cv.hline(4, 44, 45, pave[0])

    # Strictly vertical Class A wooden shoe-locker cabinet (x=3..44, y=7..44)
    cv.rect(3, 7, 44, 44, cedar[4])
    cv.box_outline(3, 7, 44, 44, wood[1])

    # 7px deep 3/4 oak top shelf plane (y=7..13) + 1px bright lip (y=14) + 1px eave shadow (y=15)
    cv.wood_plane(4, 8, 43, 13, cedar, base_idx=5, seed=21)
    cv.hline(4, 43, 7, wood[1])
    cv.hline(4, 43, 8, cedar[6])
    cv.hline(4, 43, 14, cedar[6])
    cv.hline(4, 43, 15, wood[1])

    # Trophy shelf vignette on top (y=1..12):
    # 1) Center gleaming gold championship trophy cup (x=20..27, y=1..11)
    # Pedestal base
    cv.rect(21, 9, 26, 11, darkwood[3])
    cv.hline(21, 26, 9, darkwood[5])
    cv.rect(23, 10, 24, 10, yellow[4])  # tiny gold plaque
    # Stem & cup bowl
    cv.rect(23, 7, 24, 8, yellow[3])
    cv.rect(21, 2, 26, 6, yellow[4])
    cv.hline(21, 26, 2, yellow[5])
    cv.vline(22, 2, 5, yellow[5])       # bright specular highlight
    cv.vline(25, 3, 6, yellow[2])
    # Twin handles
    cv.vline(19, 3, 5, yellow[4])
    cv.set(20, 3, yellow[5])
    cv.set(20, 5, yellow[3])
    cv.vline(28, 3, 5, yellow[3])
    cv.set(27, 3, yellow[4])
    cv.set(27, 5, yellow[2])

    # 2) Left framed merit plaque (상장 액자, x=8..15, y=4..11)
    cv.rect(8, 4, 15, 11, wood[2])
    cv.rect(9, 5, 14, 10, cream[6])
    cv.hline(10, 13, 6, cha[4])
    cv.hline(10, 13, 8, cream[3])
    cv.set(13, 9, yellow[4])  # gold foil seal

    # 3) Right commemorative signed soccer ball on stand (x=33..39, y=4..11)
    cv.hline(34, 38, 11, wood[2])
    cv.rect(34, 5, 38, 10, white[6])
    cv.hline(35, 37, 4, white[6])
    cv.vline(33, 6, 9, white[5])
    cv.vline(39, 6, 9, white[4])
    # Pentagon patches
    cv.set(36, 6, navy[2])
    cv.set(34, 8, navy[2])
    cv.set(38, 8, navy[2])
    cv.set(36, 10, navy[2])

    # Open shoe-cubby grid: 4 columns x 3 rows = 12 cubbies (x=5..42, y=16..42)
    cubby_cols = [(5, 12), (15, 22), (25, 32), (35, 42)]
    cubby_rows = [(16, 23), (25, 32), (34, 41)]
    toe_colors = [
        [blue[4], blue[4], red[3], blue[4]],
        [red[3], None, green[3], red[3]],
        [green[3], yellow[4], green[3], "loafer"],
    ]

    # Wooden shelf planks & vertical dividers
    cv.vline(4, 16, 43, cedar[5])
    cv.vline(13, 16, 42, cedar[4])
    cv.vline(14, 16, 42, wood[2])
    cv.vline(23, 16, 42, cedar[4])
    cv.vline(24, 16, 42, wood[2])
    cv.vline(33, 16, 42, cedar[4])
    cv.vline(34, 16, 42, wood[2])

    for r_idx, (ry0, ry1) in enumerate(cubby_rows):
        # Shelf plank directly below each row (ry1+1..ry1+2)
        sy = ry1 + 1
        cv.hline(5, 42, sy, cedar[5])
        if sy + 1 <= 42:
            cv.hline(5, 42, sy + 1, wood[2])

        for c_idx, (cx0, cx1) in enumerate(cubby_cols):
            # Dark recessed cubby interior
            cv.rect(cx0, ry0, cx1, ry1, wood[0])
            cv.hline(cx0, cx1, ry1, wood[2])  # cubby floor glimpse

            # Crisp white student name-strip label on shelf lip below cubby!
            cv.hline(cx0 + 2, cx1 - 2, sy, white[6])

            # Draw paired indoor sneakers (실내화 / uwabaki) inside cubby
            kind = toe_colors[r_idx][c_idx]
            if kind is None:
                continue  # One empty cubby for realism
            elif kind == "loafer":
                # Pair of rounded brown outdoor school loafers
                for sx in (cx0 + 1, cx0 + 4):
                    cv.set(sx + 1, ry1 - 3, wood[2])
                    cv.rect(sx, ry1 - 2, sx + 2, ry1, cha[3])
                    cv.hline(sx, sx + 2, ry1 - 1, cha[5])
                    cv.set(sx + 1, ry1 - 2, wood[1])
            else:
                # Pair of rounded white indoor sneakers with colored toe band (no sharp crown prongs!)
                for sx in (cx0 + 1, cx0 + 4):
                    cv.set(sx + 1, ry1 - 3, white[3])       # rounded heel collar at back
                    cv.rect(sx, ry1 - 2, sx + 2, ry1, white[5])
                    cv.set(sx + 1, ry1 - 2, wood[2])        # dark foot opening
                    cv.hline(sx, sx + 2, ry1 - 1, white[6]) # plump white canvas vamp
                    cv.hline(sx, sx + 2, ry1, kind)         # grade-color rubber toe cap
                    cv.set(sx + 1, ry1, kind)

    # Sturdy base plinth (y=43..44)
    cv.hline(4, 43, 43, wood[2])
    cv.hline(3, 44, 44, wood[1])

    return cv.save("mo2k-c09-shoe-cubby-hall")


# ---------------------------------------------------------------------------
# 7. mo2k-c09-cleaning-closet (2x3 = 32x48, Class A)
# ---------------------------------------------------------------------------
def make_cleaning_closet() -> Path:
    cv = Canvas(32, 48)
    cedar = R["cedar"]
    cha = R["cha"]
    wood = R["wood"]
    straw = R["straw"]
    yellow = R["yellow"]
    blue = R["blue"]
    white = R["white"]
    red = R["red"]
    green = R["green"]
    steel = R["steel"]
    cream = R["cream"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(3, 45, 29, 46, pave[1])
    cv.hline(4, 28, 45, pave[0])

    # Strictly vertical Class A tall wooden janitor cabinet (x=4..27, y=4..44)
    cv.rect(4, 4, 27, 44, cedar[4])
    cv.box_outline(4, 4, 27, 44, wood[1])

    # 6px flat 3/4 top plane (y=4..9) + 1px bright lip (y=10) + 1px eave shadow (y=11)
    cv.wood_plane(5, 5, 26, 9, cedar, base_idx=5, seed=14)
    cv.hline(5, 26, 4, wood[1])
    cv.hline(5, 26, 5, cedar[6])
    cv.hline(5, 26, 10, cedar[6])
    cv.hline(5, 26, 11, wood[1])

    # Folded yellow cleaning cloth & blue-trigger spray bottle neatly inset on top plane
    cv.rect(14, 6, 19, 8, yellow[4])
    cv.hline(14, 19, 6, yellow[5])
    cv.hline(14, 19, 8, yellow[2])
    cv.rect(21, 4, 23, 8, white[6])
    cv.vline(23, 4, 8, white[4])
    cv.hline(21, 23, 8, white[3])
    cv.hline(21, 23, 3, blue[4])
    cv.set(20, 3, blue[5])

    # Left closed wooden door (x=5..14, y=12..42)
    cv.rect(5, 12, 14, 42, cedar[4])
    cv.vline(5, 12, 42, cedar[5])
    cv.vline(14, 12, 42, wood[2])
    # Recessed upper & lower door panels
    for py0, py1 in ((14, 25), (29, 40)):
        cv.rect(7, py0, 12, py1, cha[4])
        cv.hline(7, 12, py0, wood[2])
        cv.vline(7, py0, py1, wood[2])
        cv.hline(8, 12, py1, cedar[5])
    # Green "청소함" nameplate sticker on upper door
    cv.rect(8, 16, 11, 18, green[3])
    cv.hline(8, 11, 17, white[6])
    # Door handle
    cv.vline(13, 26, 28, steel[5])

    # Right compartment: open interior showing janitor supplies + slightly ajar right door edge (x=15..26, y=12..42)
    cv.rect(15, 12, 24, 42, wood[0])
    cv.hline(15, 24, 12, wood[1])
    # Upper interior shelf (y=18) holding chalkboard dusters
    cv.hline(15, 24, 18, cedar[4])
    # Chalkboard dusters stacked on upper shelf (x=16..22, y=15..17)
    cv.rect(16, 16, 19, 17, blue[4])
    cv.hline(16, 19, 15, cream[5])
    cv.rect(20, 16, 23, 17, red[3])
    cv.hline(20, 23, 15, cream[5])

    # Inside lower tall bay (y=19..42):
    # 1) Classic straw broom on left (x=15..18, y=20..42)
    cv.vline(17, 20, 33, cedar[6])
    cv.hline(16, 18, 34, red[3])      # red stitched broom shoulder
    cv.hline(16, 18, 35, red[4])
    cv.rect(15, 36, 18, 42, straw[4]) # flared golden straw bristles
    cv.vline(16, 36, 42, yellow[4])
    cv.vline(18, 37, 42, straw[2])
    cv.set(15, 42, wood[0])

    # 2) Sky-blue handled mop behind bucket (x=20..22, y=21..41)
    cv.vline(20, 21, 34, blue[5])
    cv.rect(19, 35, 21, 41, white[5])
    cv.vline(19, 36, 41, white[6])

    # 3) Bright blue plastic water bucket on right floor (x=19..24, y=35..42)
    cv.rect(19, 36, 24, 42, blue[4])
    cv.hline(19, 24, 35, blue[5])     # upper oval bucket rim
    cv.hline(20, 23, 36, blue[1])     # dark hollow bucket interior opening!
    cv.hline(19, 24, 37, blue[5])     # front bucket lip highlight
    cv.vline(20, 38, 41, blue[5])     # cylinder highlight
    cv.vline(24, 37, 42, blue[2])     # right cylinder shadow
    cv.hline(20, 23, 34, steel[5])    # wire bail handle

    # Slightly ajar narrow right door stile held vertically within cabinet edge (x=24..26)
    cv.rect(25, 12, 26, 43, cedar[5])
    cv.vline(24, 12, 43, wood[2])
    cv.vline(26, 12, 43, cedar[3])
    cv.vline(25, 26, 28, steel[6])    # handle on open edge

    # Base plinth (y=43..44)
    cv.hline(5, 26, 43, wood[2])
    cv.hline(4, 27, 44, wood[1])

    return cv.save("mo2k-c09-cleaning-closet")


# ---------------------------------------------------------------------------
# 8. mo2k-c09-class-bulletin-brd (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def make_class_bulletin_brd() -> Path:
    cv = Canvas(48, 32)
    cedar = R["cedar"]
    cha = R["cha"]
    wood = R["wood"]
    straw = R["straw"]
    white = R["white"]
    cream = R["cream"]
    blue = R["blue"]
    red = R["red"]
    yellow = R["yellow"]
    green = R["green"]
    pink = R["pink"]
    teal = R["teal"]
    glass = R["glass"]
    foliage = R["foliage"]
    steel = R["steel"]
    pave = R["pavement"]

    # Wall drop shadow
    cv.rect(3, 29, 45, 30, pave[1])
    cv.hline(4, 44, 29, pave[0])

    # Slim 2px Class B warm-oak frame (x=2..45, y=2..28)
    cv.rect(2, 2, 45, 28, cedar[4])
    cv.box_outline(2, 2, 45, 28, wood[1])
    cv.hline(3, 44, 2, cedar[6])
    cv.hline(3, 44, 3, cedar[5])
    cv.vline(3, 3, 27, cedar[5])
    cv.vline(44, 3, 27, cedar[3])
    cv.hline(3, 44, 27, cedar[5])

    # Warm corkboard interior (x=4..43, y=4..26)
    for y in range(4, 27):
        for x in range(4, 44):
            v = (x * 5 + y * 9) % 13
            if v in (0, 1):
                c = cha[6]
            elif v in (4, 5):
                c = straw[3]
            else:
                c = cha[5]
            cv.set(x, y, c)
    # 1px inner frame shadow on cork
    cv.hline(4, 43, 4, wood[2])
    cv.vline(4, 4, 26, wood[2])

    # 1) Weekly Timetable (시간표, x=6..17, y=6..15)
    cv.rect(7, 7, 18, 16, cha[3])     # paper drop shadow
    cv.rect(6, 6, 17, 15, white[6])
    cv.hline(6, 17, 6, blue[4])       # blue header bar
    cv.hline(6, 17, 7, blue[5])
    # Colored class-subject grid cells
    grid_cols = [pink[4], yellow[5], green[4], glass[5], cream[5]]
    for gx_i, gx in enumerate(range(7, 17, 2)):
        for gy in range(9, 15, 2):
            cv.set(gx, gy, grid_cols[(gx_i + gy) % len(grid_cols)])
    cv.set(11, 6, red[4])             # red pushpin

    # 2) Duty Chart (당번표, x=6..16, y=18..25)
    cv.rect(7, 19, 17, 26, cha[3])
    cv.rect(6, 18, 16, 25, cream[6])
    cv.hline(6, 16, 18, teal[4])
    for gy in (20, 22, 24):
        cv.hline(7, 10, gy, steel[4])
        cv.hline(12, 15, gy, blue[4])
    cv.set(11, 18, yellow[5])         # yellow pushpin

    # 3) Student Art Drawing #1 — Sunny Landscape (x=20..30, y=6..14)
    cv.rect(21, 7, 31, 15, cha[3])
    cv.rect(20, 6, 30, 14, glass[6])  # sky
    cv.rect(20, 11, 30, 14, foliage[5])  # green hills
    cv.hline(21, 25, 10, foliage[4])
    cv.rect(27, 7, 28, 8, yellow[5])  # bright yellow sun
    # Little red-roof house
    cv.rect(22, 10, 25, 13, cream[6])
    cv.hline(21, 26, 10, red[4])
    cv.hline(22, 25, 9, red[3])
    cv.set(23, 12, blue[4])
    cv.set(25, 6, green[4])           # green pushpin

    # 4) Student Art Drawing #2 — Flower / Poster (x=20..29, y=17..25)
    cv.rect(21, 18, 30, 26, cha[3])
    cv.rect(20, 17, 29, 25, cream[6])
    # Pink flower petals & green stem
    cv.vline(24, 21, 24, green[4])
    cv.set(25, 23, green[3])
    for px, py in ((24, 19), (23, 20), (25, 20), (24, 21)):
        cv.set(px, py, pink[4])
    cv.set(24, 20, yellow[5])
    cv.set(21, 17, blue[4])
    cv.set(28, 17, red[4])

    # 5) Exam Calendar & Sticky Note (학사일정, x=32..42, y=6..23)
    cv.rect(33, 7, 43, 24, cha[3])
    cv.rect(32, 6, 42, 23, white[6])
    cv.rect(32, 6, 42, 8, red[3])     # red calendar header
    cv.hline(33, 41, 7, red[4])
    # Calendar date grid dots + circled red exam day
    for gy in range(10, 22, 2):
        for gx in range(33, 42, 2):
            cv.set(gx, gy, steel[4])
    cv.box_outline(36, 15, 38, 17, red[4])  # red D-Day circle!
    cv.set(37, 6, yellow[5])          # pushpin
    # Overlapping yellow sticky Post-it note at bottom right (x=38..42, y=20..24)
    cv.rect(38, 20, 42, 24, yellow[5])
    cv.hline(38, 42, 24, yellow[4])
    cv.hline(39, 41, 22, red[3])

    return cv.save("mo2k-c09-class-bulletin-brd")


# ---------------------------------------------------------------------------
# 9. mo2k-c09-classroom-tv-wall (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def make_classroom_tv_wall() -> Path:
    cv = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    blue = R["blue"]
    foliage = R["foliage"]
    straw = R["straw"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    green = R["green"]
    teal = R["teal"]
    pave = R["pavement"]

    # Wall drop shadow under display & stylus tray
    cv.rect(3, 28, 45, 29, pave[1])
    cv.hline(6, 42, 29, pave[0])

    # Tiny top-center classroom smart-camera module (x=22..25, y=1..2)
    cv.rect(22, 1, 25, 2, kuro[2])
    cv.set(23, 1, glass[6])
    cv.set(24, 1, glass[4])

    # Slim Class B smart display bezel (x=2..45, y=3..26 — 2px slim bezel, NO CRT forehead!)
    cv.rect(2, 3, 45, 26, kuro[1])
    cv.hline(3, 44, 3, kuro[4])       # 1px top metallic trim highlight
    cv.vline(2, 4, 25, kuro[3])
    cv.vline(45, 4, 25, kuro[0])
    cv.hline(3, 44, 26, kuro[2])
    # Tiny glowing green status LED on bottom-right bezel
    cv.set(43, 25, green[4])
    cv.set(41, 25, kuro[5])

    # Glowing high-res screen canvas (x=4..43, y=5..24)
    # Main World-Geography Map Viewport (x=4..32, y=5..24)
    cv.rect(4, 5, 32, 24, glass[3])
    # Subtle glowing ocean gradient & lat/lon grid lines
    cv.rect(5, 6, 31, 22, glass[4])
    for gx in (10, 17, 24):
        cv.vline(gx, 5, 24, glass[3])
    for gy in (10, 15, 20):
        cv.hline(4, 32, gy, glass[3])
    # Diagonal top-left screen glass sheen
    for i in range(6):
        cv.set(5 + i, 6, glass[5])
        if i < 4:
            cv.set(5, 6 + i, glass[5])
    # White ice caps hint
    cv.hline(7, 28, 5, glass[6])

    # Recognizable pixel World Continents:
    # North & South America (x=6..13, y=7..22)
    for px, py in [
        (7, 8), (8, 8), (9, 8), (10, 8),
        (6, 9), (7, 9), (8, 9), (9, 9), (10, 9),
        (7, 10), (8, 10), (9, 10),
        (8, 11), (9, 11),
        (9, 12),
        (10, 14), (11, 14),
        (10, 15), (11, 15), (12, 15),
        (10, 16), (11, 16), (12, 16),
        (11, 17), (12, 17),
        (11, 18), (11, 19), (10, 20),
    ]:
        cv.set(px, py, foliage[5] if (px + py) % 3 != 0 else straw[4])

    # Europe & Africa (x=15..21, y=7..20)
    for px, py in [
        (16, 8), (17, 8), (18, 8),
        (15, 9), (16, 9), (17, 9), (18, 9),
        (16, 10), (18, 10),
        (15, 12), (16, 12), (17, 12), (18, 12),
        (15, 13), (16, 13), (17, 13), (18, 13), (19, 13),
        (16, 14), (17, 14), (18, 14), (19, 14),
        (17, 15), (18, 15), (19, 15),
        (17, 16), (18, 16),
        (18, 17), (18, 18),
    ]:
        cv.set(px, py, straw[4] if py in (12, 13) else foliage[5])

    # Asia & East Asia + Australia (x=19..30, y=7..21)
    for px, py in [
        (19, 7), (20, 7), (21, 7), (22, 7), (23, 7), (24, 7),
        (19, 8), (20, 8), (21, 8), (22, 8), (23, 8), (24, 8), (25, 8), (26, 8),
        (20, 9), (21, 9), (22, 9), (23, 9), (24, 9), (25, 9), (26, 9), (27, 9),
        (20, 10), (21, 10), (22, 10), (23, 10), (24, 10), (25, 10), (26, 10),
        (21, 11), (22, 11), (24, 11), (25, 11), (26, 11), (28, 11),
        (22, 12), (25, 12), (26, 12),
        (25, 14), (26, 14),
        # Australia
        (27, 17), (28, 17), (29, 17),
        (27, 18), (28, 18), (29, 18), (30, 18),
        (28, 19), (29, 19),
    ]:
        cv.set(px, py, straw[5] if (px in (22, 23) and py in (9, 10)) else foliage[5])

    # Interactive red map pin in East Asia + glowing yellow trajectory arc!
    cv.set(27, 9, red[4])
    cv.set(27, 8, white[6])
    for px, py in ((10, 9), (14, 7), (18, 6), (23, 7)):
        cv.set(px, py, yellow[5])

    # Floating bottom smart-board tool dock bar (x=9..26, y=22..23)
    cv.rect(9, 22, 26, 23, coolwhite[5])
    cv.set(11, 22, red[4])
    cv.set(14, 22, blue[4])
    cv.set(17, 22, yellow[4])
    cv.set(20, 22, green[4])
    cv.set(23, 22, kuro[2])

    # Right Geography Info Slide Sidebar (x=33..43, y=5..24)
    cv.rect(33, 5, 43, 24, coolwhite[5])
    cv.vline(33, 5, 24, coolwhite[3])
    # Slide title header
    cv.rect(34, 6, 42, 8, blue[3])
    cv.hline(35, 40, 7, white[6])
    # Mini climate bar chart
    cv.vline(35, 13, 16, blue[4])
    cv.vline(37, 11, 16, teal[4])
    cv.vline(39, 10, 16, orange[4])
    cv.vline(41, 12, 16, yellow[4])
    cv.hline(34, 42, 17, coolwhite[2])
    # Bullet text lines
    cv.hline(35, 41, 19, steel[3])
    cv.hline(35, 40, 21, steel[4])
    cv.hline(35, 39, 23, red[3])

    # Protruding slim aluminum stylus ledge centered at bottom (x=7..40, y=26..28)
    cv.rect(7, 26, 40, 28, steel[4])
    cv.hline(7, 40, 26, steel[6])
    cv.hline(7, 40, 28, steel[1])
    # Two smart styluses resting on ledge
    cv.hline(12, 18, 27, white[6])
    cv.set(18, 27, blue[4])
    cv.hline(23, 29, 27, kuro[1])
    cv.set(29, 27, red[4])

    return cv.save("mo2k-c09-classroom-tv-wall")


# ---------------------------------------------------------------------------
# 10. mo2k-c09-hallway-water-fnt (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def make_hallway_water_fnt() -> Path:
    cv = Canvas(32, 32)
    steel = R["steel"]
    coolwhite = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    blue = R["blue"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(3, 29, 29, 30, pave[1])
    cv.hline(4, 28, 29, pave[0])

    # Strictly vertical Class A stainless-steel drinking fountain body (x=3..28, y=4..29)
    # Rear low splashback guard lip (y=4..5)
    cv.rect(3, 4, 28, 29, steel[4])
    cv.box_outline(3, 4, 28, 29, steel[1])
    cv.hline(4, 27, 4, coolwhite[5])
    cv.hline(4, 27, 5, steel[5])

    # 8px deep 3/4 top stainless basin deck (y=6..13) + 1px bright bullnose front rim (y=14)
    cv.rect(4, 6, 27, 13, steel[5])
    cv.vline(4, 6, 13, coolwhite[5])
    cv.hline(4, 27, 14, coolwhite[5])  # crisp front bullnose highlight
    cv.hline(4, 27, 15, steel[2])      # eave shadow line under bullnose

    # Twin recessed stainless sink basins inside the 8px top deck:
    # Left basin (x=6..14, y=7..12), Right basin (x=17..25, y=7..12)
    for bx0, bx1 in ((6, 14), (17, 25)):
        cv.rect(bx0, 7, bx1, 12, steel[3])
        # Rounded basin corners
        cv.set(bx0, 7, steel[5])
        cv.set(bx1, 7, steel[5])
        cv.set(bx0, 12, steel[5])
        cv.set(bx1, 12, steel[5])
        # North inner basin vertical drop shadow (3/4 sink depth!)
        cv.hline(bx0 + 1, bx1 - 1, 7, steel[1])
        cv.hline(bx0 + 1, bx1 - 1, 8, steel[2])
        # Basin floor & wet water sheen
        cv.rect(bx0 + 1, 9, bx1 - 1, 11, steel[4])
        cv.set(bx0 + 2, 10, glass[6])
        cv.set(bx0 + 3, 11, glass[5])
        # Center dark drain hole
        mx = (bx0 + bx1) // 2
        cv.set(mx, 10, steel[0])
        cv.set(mx + 1, 10, steel[1])

    # Twin sleek arched chrome bubbler spouts rising from rear corner of each basin!
    for sx in (12, 23):
        # Chrome base collar mounted on deck
        cv.set(sx, 6, steel[2])
        cv.set(sx + 1, 6, steel[3])
        # Slender curved chrome neck (1px crisp arch, no chunky white block!)
        cv.vline(sx + 1, 4, 5, steel[5])
        cv.set(sx, 3, white[6])
        cv.set(sx + 1, 3, coolwhite[4])
        cv.set(sx - 1, 4, coolwhite[5])
        # Sparkling cyan water arc jetting gracefully into basin!
        cv.set(sx - 2, 5, glass[6])
        cv.set(sx - 3, 6, glass[5])
        cv.set(sx - 4, 8, glass[6])

    # Front brushed-steel bullnose apron with twin push-bar buttons (y=16..18)
    cv.rect(4, 16, 27, 18, steel[4])
    cv.vline(4, 16, 27, steel[5])
    for px0, px1 in ((7, 13), (18, 24)):
        cv.rect(px0, 16, px1, 17, steel[5])
        cv.hline(px0, px1, 16, coolwhite[5])
        cv.hline(px0, px1, 18, steel[2])
        cv.set((px0 + px1) // 2, 17, blue[4])  # blue water-drop icon on push bar

    # Lower chiller cabinet front with brushed diagonal sheen & cooling louver vents (y=19..27)
    cv.hline(4, 27, 19, steel[2])
    for y in range(20, 28):
        for x in range(4, 28):
            if 13 <= x + y - 20 <= 16:
                cv.set(x, y, steel[5])
            elif x >= 25:
                cv.set(x, y, steel[3])
            else:
                cv.set(x, y, steel[4])

    # Twin cooling louver slit columns (x=6..12 and x=19..25, y=21..26)
    for vy in (21, 23, 25):
        cv.hline(6, 12, vy, steel[1])
        cv.hline(19, 25, vy, steel[1])

    # Center blue chilled-water badge (x=15..16, y=22..24)
    cv.rect(15, 22, 16, 24, blue[4])
    cv.set(15, 22, glass[6])

    # Dark recessed stainless toe-kick base (y=28..29)
    cv.hline(4, 27, 28, steel[1])
    cv.hline(3, 28, 29, steel[0])

    return cv.save("mo2k-c09-hallway-water-fnt")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c09-student-desk-set", "2x2 Class C", make_student_desk_set),
    ("mo2k-c09-student-desk-pair", "3x2 Class C", make_student_desk_pair),
    ("mo2k-c09-chalkboard-green", "4x2 Class B", make_chalkboard_green),
    ("mo2k-c09-teacher-podium-cls", "2x2 Class A", make_teacher_podium_cls),
    ("mo2k-c09-classroom-lockers", "3x3 Class A", make_classroom_lockers),
    ("mo2k-c09-shoe-cubby-hall", "3x3 Class A", make_shoe_cubby_hall),
    ("mo2k-c09-cleaning-closet", "2x3 Class A", make_cleaning_closet),
    ("mo2k-c09-class-bulletin-brd", "3x2 Class B", make_class_bulletin_brd),
    ("mo2k-c09-classroom-tv-wall", "3x2 Class B", make_classroom_tv_wall),
    ("mo2k-c09-hallway-water-fnt", "2x2 Class A", make_hallway_water_fnt),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 250
    pad = 16
    header_h = 44
    W = pad * 2 + cols * cell_w
    H = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (W, H), (30, 32, 44, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 : c09_b01 (Classroom Desks, Chalkboard, Podium, Lockers - 4x QA Preview)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tag, png_path) in enumerate(saved):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        # Card background + subtle checkerboard inside sprite stage
        dr.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(44, 46, 62, 255), outline=(76, 80, 102, 255))

        sp = Image.open(png_path).convert("RGBA")
        sp4 = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        stage_cx = x0 + cell_w // 2
        stage_cy = y0 + 108
        sx = stage_cx - sp4.width // 2
        sy = stage_cy - sp4.height // 2

        # 16px (=64px at 4x) tile grid backdrop under sprite
        for gy in range(0, sp4.height, 32):
            for gx in range(0, sp4.width, 32):
                chk = (54, 57, 74, 255) if ((gx // 32 + gy // 32) % 2 == 0) else (48, 50, 66, 255)
                dr.rectangle([sx + gx, sy + gy, sx + min(sp4.width, gx + 32) - 1, sy + min(sp4.height, gy + 32) - 1], fill=chk)
        dr.rectangle([sx - 1, sy - 1, sx + sp4.width, sy + sp4.height], outline=(92, 98, 124, 255))

        sheet.alpha_composite(sp4, (sx, sy))

        short_id = item_id.replace("mo2k-c09-", "")
        dr.text((x0 + 12, y0 + cell_h - 42), short_id, fill=(246, 234, 216, 255), font=font)
        dr.text((x0 + 12, y0 + cell_h - 24), f"{tag}  ({sp.width}x{sp.height}px)", fill=(164, 172, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, Path]] = []
    for item_id, tag, fn in ITEMS_META:
        p = fn()
        saved.append((item_id, tag, p))
        print(f"Generated: {p.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(saved)
    print(f"Generated 4x QA sheet: {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
