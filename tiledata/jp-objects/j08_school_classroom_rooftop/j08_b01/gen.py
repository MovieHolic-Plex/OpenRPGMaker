#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b01
(교실 책걸상·교탁·칠판·청소함 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# Shared Classroom Furniture Helpers
# ==============================================================================
def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = True,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_jis_student_desk_and_chair(
    c: Canvas,
    dx1: int,
    dy1: int,
    dx2: int,
    desk_top_h: int = 10,
    chair_y_offset: int = 0,
    cubby_book_col: RGBA | None = None,
) -> None:
    """
    Draws a classic Japanese JIS classroom single wooden-top desk on grey steel tube legs
    with its matching plywood-and-steel chair tucked neatly in front (3/4 view).
    """
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    ku = P["kuro"]
    pv = P["pavement"]

    dy2 = dy1 + desk_top_h - 1  # e.g., dy1=5, dy2=14 (8px top + 1px bevel + 1px overhang)
    chair_y1 = dy2 - 1 + chair_y_offset
    leg_bot = dy1 + 22
    chair_bot = chair_y1 + 15

    # Floor contact shadow under desk + chair
    c.fill_rect(dx1 + 1, leg_bot - 1, dx2 + 1, leg_bot + 1, pv[0])
    cx1 = dx1 + 3
    cx2 = dx2 - 3
    c.fill_rect(cx1, chair_bot - 1, cx2 + 1, chair_bot, pv[0])

    # Rear steel desk legs (depth-offset higher & darker)
    c.vline(dx1 + 1, dy2 + 1, leg_bot - 3, st[1])
    c.vline(dx1 + 2, dy2 + 1, leg_bot - 3, st[2])
    c.vline(dx2 - 2, dy2 + 1, leg_bot - 3, st[1])
    c.vline(dx2 - 1, dy2 + 1, leg_bot - 3, st[2])
    # Rubber tips on rear legs
    c.hline(dx1 + 1, dx1 + 2, leg_bot - 2, ku[1])
    c.hline(dx2 - 2, dx2 - 1, leg_bot - 2, ku[1])

    # Under-desk steel book cubby box (y = dy2+1 .. dy2+4)
    cub_y1 = dy2 + 1
    cub_y2 = dy2 + 4
    c.fill_rect(dx1 + 2, cub_y1, dx2 - 2, cub_y2, st[2])
    c.hline(dx1 + 2, dx2 - 2, cub_y1, st[1])
    c.hline(dx1 + 2, dx2 - 2, cub_y2, st[4])
    # Dark interior cubby slot
    c.fill_rect(dx1 + 4, cub_y1 + 1, dx2 - 4, cub_y2 - 1, ku[1])
    if cubby_book_col is not None:
        c.hline(dx1 + 5, dx1 + 10, cub_y1 + 2, cubby_book_col)
        c.hline(dx2 - 10, dx2 - 5, cub_y1 + 2, P["white"][5])

    # Front steel desk legs (brighter cylinder shading, reaching leg_bot)
    c.vline(dx1 + 1, dy2 + 1, leg_bot - 1, st[1])
    c.vline(dx1 + 2, dy2 + 1, leg_bot - 1, st[5])
    c.vline(dx1 + 3, cub_y2 + 1, leg_bot - 1, st[3])
    c.hline(dx1 + 1, dx1 + 3, leg_bot, ku[1])

    c.vline(dx2 - 3, cub_y2 + 1, leg_bot - 1, st[2])
    c.vline(dx2 - 2, dy2 + 1, leg_bot - 1, st[4])
    c.vline(dx2 - 1, dy2 + 1, leg_bot - 1, st[1])
    c.hline(dx2 - 3, dx2 - 1, leg_bot, ku[1])

    # Side hook pegs protruding 1px left and right
    c.set(dx1, cub_y1 + 1, st[3])
    c.set(dx2, cub_y1 + 1, st[4])

    # Desk wooden top surface (warm laminated Japanese birch/beech)
    _draw_top_plane(
        c,
        dx1,
        dy1,
        dx2,
        dy2,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[2],
    )
    # Subtle top pencil-groove line near rear of desktop
    c.hline(dx1 + 3, dx2 - 3, dy1 + 2, cd[3])
    c.set(dx1 + 2, dy1 + 1, cr[5])

    # --- Matching Japanese Classroom Chair tucked in front ---
    # Plywood seat frame peeking below backrest (y = chair_y1 + 6 .. chair_y1 + 9)
    sy1 = chair_y1 + 6
    sy2 = chair_y1 + 9
    # Dark under-desk recess visible through the open gap between backrest and seat
    c.fill_rect(cx1 + 1, chair_y1 + 4, cx2 - 1, sy1, ku[1])

    c.fill_rect(cx1, sy1, cx2, sy2, cd[4])
    c.stroke_rect(cx1, sy1, cx2, sy2, wd[1])
    c.hline(cx1 + 1, cx2 - 1, sy1 + 1, cd[5])
    c.hline(cx1 + 1, cx2 - 1, sy2 - 1, cd[3])

    # Chair steel pipe legs below seat
    for lx in (cx1 + 1, cx2 - 2):
        # Rear chair leg stub
        c.vline(lx + 1, sy2 + 1, chair_bot - 3, st[1])
        # Front chair leg
        c.vline(lx, sy2 + 1, chair_bot - 1, st[1])
        c.vline(lx + 1, sy2 + 1, chair_bot - 1, st[5])
        c.hline(lx, lx + 1, chair_bot, ku[1])
    # Horizontal chair stretcher bar
    c.hline(cx1 + 2, cx2 - 2, chair_bot - 3, st[3])

    # Chair steel vertical backrest posts bridging across the 2px open gap (y = chair_y1 + 4 .. sy1)
    c.vline(cx1 + 1, chair_y1 + 4, sy1, st[1])
    c.vline(cx1 + 2, chair_y1 + 4, sy1, st[5])
    c.vline(cx2 - 2, chair_y1 + 4, sy1, st[4])
    c.vline(cx2 - 1, chair_y1 + 4, sy1, st[1])

    # Curved wooden backrest (facing north into desk; viewer sees back + top thickness edge)
    by1 = chair_y1
    by2 = chair_y1 + 4
    c.stroke_rect(cx1, by1, cx2, by2, wd[1])
    # Rounded top corners
    c.set(cx1, by1, TRANSPARENT)
    c.set(cx2, by1, TRANSPARENT)
    c.hline(cx1 + 1, cx2 - 1, by1, wd[1])
    # Top 3/4 thickness highlight of backrest
    c.hline(cx1 + 1, cx2 - 1, by1 + 1, cr[5])
    # Wood backrest face + two silver steel rivets
    c.fill_rect(cx1 + 1, by1 + 2, cx2 - 1, by2 - 1, cd[4])
    c.hline(cx1 + 1, cx2 - 1, by1 + 2, cd[5])
    c.set(cx1 + 2, by1 + 2, st[6])
    c.set(cx2 - 2, by1 + 2, st[6])


# ==============================================================================
# 1. jp-j08-student-desk-sgl (32x32, 2x2, Class B)
# Classic Japanese high school single wooden-top desk on grey steel tube legs
# with matching wooden chair tucked in and a dark leather school bag on side hook.
# ==============================================================================
def gen_student_desk_sgl() -> None:
    c = Canvas(32, 32)
    _draw_jis_student_desk_and_chair(
        c, dx1=4, dy1=5, dx2=24, desk_top_h=10, chair_y_offset=0, cubby_book_col=P["blue"][4]
    )

    # Subtle pencil + small white eraser resting neatly on top-left corner of desk
    c.hline(7, 11, 8, P["yellow"][4])
    c.set(6, 8, P["pink"][4])
    c.set(12, 8, P["wood"][1])
    c.fill_rect(7, 10, 8, 10, P["white"][6])

    # Dark navy-black leather high-school bag (sukuba) hanging from right hook (x=24..29, y=13..26)
    ku = P["kuro"]
    nv = P["navy"]
    st = P["steel"]
    pv = P["pavement"]

    # Contact shadow under low-hanging bag
    c.fill_rect(24, 26, 29, 27, pv[0])

    # Strap looping up to side steel hook at (24, 16)
    c.set(24, 15, st[5])
    c.line(24, 15, 26, 13, ku[2])
    c.line(26, 13, 28, 16, ku[1])

    # Leather bag 3/4 body (x=24..29, y=16..25)
    c.fill_rect(24, 16, 29, 25, ku[1])
    c.stroke_rect(24, 16, 29, 25, ku[0])
    # Top 3/4 gusset & zipper line of bag
    c.hline(25, 28, 17, nv[2])
    c.set(25, 17, ku[4])
    c.hline(25, 28, 18, st[4])
    # Front leather sheen + handle straps + silver corner protectors
    c.fill_rect(25, 19, 28, 24, nv[1])
    c.vline(25, 19, 23, nv[2])
    c.vline(26, 19, 24, ku[2])
    c.vline(28, 19, 24, ku[1])
    c.set(25, 24, st[5])
    c.set(28, 24, st[4])
    # Cute tiny yellow/red charm dangling on bag zipper
    c.set(29, 19, P["red"][4])
    c.set(29, 20, P["yellow"][5])

    c.save("jp-j08-student-desk-sgl")


# ==============================================================================
# 2. jp-j08-student-desk-pair (48x32, 3x2, Class B)
# Two Japanese classroom student desks placed side by side with open notebook,
# textbooks, pencil case and cloth shoe-bag hanging from hook. NO people.
# ==============================================================================
def gen_student_desk_pair() -> None:
    c = Canvas(48, 32)
    # Left desk (x=3..21) and Right desk (x=22..40) pushed flush together
    _draw_jis_student_desk_and_chair(
        c, dx1=3, dy1=5, dx2=21, desk_top_h=10, chair_y_offset=0, cubby_book_col=P["red"][3]
    )
    _draw_jis_student_desk_and_chair(
        c, dx1=22, dy1=5, dx2=40, desk_top_h=10, chair_y_offset=0, cubby_book_col=P["green"][3]
    )

    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    st = P["steel"]
    nv = P["navy"]

    # --- Left desktop supplies: blue textbook + open two-page spiral notebook ---
    # Closed blue textbook top-left (x=5..10, y=6..9)
    c.fill_rect(5, 6, 10, 9, bl[3])
    c.hline(5, 10, 6, bl[4])
    c.hline(5, 10, 9, wh[5])  # page thickness edge
    c.fill_rect(6, 7, 8, 7, wh[6])  # title label

    # Open white notebook (x=10..19, y=7..12)
    c.fill_rect(10, 7, 19, 12, wh[6])
    c.stroke_rect(10, 7, 19, 12, cw[2])
    c.vline(14, 7, 12, st[3])  # center spiral binding
    # Ruled page lines
    c.hline(11, 13, 9, cw[3])
    c.hline(11, 13, 11, cw[3])
    c.hline(16, 18, 9, cw[3])
    c.hline(16, 17, 11, rd[3])  # red study underline

    # --- Right desktop supplies: green textbook, open study sheet & zippered pencil case ---
    # Closed green textbook (x=24..30, y=6..10)
    c.fill_rect(24, 6, 30, 10, gr[2])
    c.hline(24, 30, 6, gr[4])
    c.vline(24, 6, 10, gr[1])
    c.hline(25, 30, 10, wh[5])  # page edge
    c.fill_rect(26, 7, 28, 8, wh[6])

    # White worksheet (x=31..37, y=8..12)
    c.fill_rect(31, 8, 37, 12, wh[6])
    c.hline(32, 36, 9, bl[4])
    c.hline(32, 35, 11, cw[3])

    # Red/navy zippered canvas pencil case top-right (x=32..38, y=6..8)
    c.fill_rect(32, 6, 38, 7, rd[3])
    c.hline(32, 38, 6, rd[4])
    c.hline(33, 37, 7, nv[2])
    c.set(38, 7, yl[4])  # brass zipper tab

    # --- Hanging cloth uwabaki indoor-shoe drawstring bag on right hook (x=41..45, y=13..25) ---
    c.fill_rect(41, 25, 45, 26, P["pavement"][0])
    # Red drawstring cords looping from hook at (40, 16)
    c.set(40, 16, st[5])
    c.line(40, 16, 42, 14, rd[3])
    c.line(42, 14, 44, 17, rd[2])
    # Striped cotton shoe bag body (x=41..45, y=17..24)
    c.fill_rect(41, 17, 45, 24, cw[5])
    c.stroke_rect(41, 17, 45, 24, cw[1])
    # Top gathered drawstring collar
    c.hline(42, 44, 17, rd[3])
    c.hline(42, 44, 18, cw[4])
    # Vertical sky-blue woven stripe & navy bottom reinforcement band
    c.vline(43, 18, 22, bl[4])
    c.hline(42, 44, 23, nv[3])
    c.set(42, 19, wh[6])

    c.save("jp-j08-student-desk-pair")


# ==============================================================================
# 3. jp-j08-student-desk-lunch (32x32, 2x2, Class B)
# Japanese student classroom desk at lunchtime topped with colorful bento box,
# carton of white milk with straw, chopsticks and folded cloth handkerchief.
# ==============================================================================
def gen_student_desk_lunch() -> None:
    c = Canvas(32, 32)
    # Slightly deeper desktop (11px: y=4..14) with chair pushed back 2px for wide clear view of lunch
    _draw_jis_student_desk_and_chair(
        c, dx1=3, dy1=4, dx2=28, desk_top_h=11, chair_y_offset=2, cubby_book_col=P["navy"][3]
    )

    wh = P["white"]
    pk = P["pink"]
    ku = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    fo = P["foliage"]
    bl = P["blue"]
    cd = P["cedar"]
    tl = P["teal"]

    # Unfolded pastel pink-and-white gingham lunch cloth mat (x=5..20, y=5..12)
    for y in range(5, 13):
        for x in range(5, 21):
            col = pk[5] if ((x + y) % 2 == 0) else wh[6]
            if y == 12 or x == 20:
                col = pk[3]
            c.set(x, y, col)

    # Open two-compartment Japanese bento box (x=7..18, y=6..10)
    c.fill_rect(7, 6, 18, 10, ku[1])
    c.hline(7, 18, 10, rd[2])  # red lacquer outer rim front
    # Left compartment: fluffy white rice + central red umeboshi plum (x=8..12, y=7..9)
    c.fill_rect(8, 7, 12, 9, wh[6])
    c.set(12, 9, wh[4])
    c.set(10, 8, rd[3])  # iconic hinomaru umeboshi!
    # Divider wall
    c.vline(13, 7, 9, rd[2])
    # Right compartment: golden tamagoyaki omelet, green broccoli, red octo-wiener (x=14..17, y=7..9)
    c.fill_rect(14, 7, 15, 8, yl[4])
    c.set(14, 7, yl[5])
    c.fill_rect(16, 7, 17, 8, fo[4])
    c.set(16, 7, fo[5])
    c.fill_rect(14, 9, 16, 9, rd[4])
    c.set(17, 9, P["orange"][4])

    # Wooden chopsticks resting horizontally below bento on cloth (x=8..17, y=11)
    c.hline(8, 17, 11, cd[6])
    c.set(8, 11, rd[3])  #箸置き chopstick rest

    # Folded teal handkerchief / bento lid corner tucked at top-left (x=5..7, y=5..6)
    c.fill_rect(5, 5, 6, 7, tl[4])
    c.set(5, 5, tl[5])

    # Classic Japanese school mini gable-top white & blue milk carton with straw (x=22..26, y=4..11)
    # Red drinking straw poking diagonally up-right from carton spout
    c.set(24, 3, rd[4])
    c.set(25, 2, rd[4])
    c.set(26, 2, yl[5])
    # Gable roof top of milk carton (y=4..5)
    c.hline(23, 25, 4, wh[6])
    c.hline(22, 26, 5, wh[5])
    c.set(22, 5, bl[4])
    # Milk carton body (x=22..26, y=6..10) + contact shadow on desktop
    c.fill_rect(22, 6, 26, 10, wh[6])
    c.vline(26, 6, 10, P["coolwhite"][3])
    c.hline(22, 25, 8, bl[4])  # classic blue school milk stripe
    c.hline(22, 25, 9, bl[3])
    c.set(23, 8, wh[6])
    c.hline(23, 27, 11, cd[3])  # shadow on wood top

    c.save("jp-j08-student-desk-lunch")


# ==============================================================================
# 4. jp-j08-teacher-podium-lg (48x32, 3x2, Class B)
# Raised wooden Japanese classroom teaching dais platform with dark timber teacher
# lectern desk holding attendance roster, chalk box and wooden pointer. NO people.
# ==============================================================================
def gen_teacher_podium_lg() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]
    nv = P["navy"]
    wh = P["white"]
    cr = P["cream"]

    # Floor contact shadow around wide dais platform
    c.fill_rect(3, 29, 46, 30, pv[0])
    c.vline(46, 17, 30, pv[0])

    # --- 1. Raised Wooden Teaching Dais Platform (教壇, x=2..45, y=15..29) ---
    # 3/4 planked platform deck top (y=15..24, 10px deep!)
    _draw_top_plane(
        c,
        2,
        15,
        45,
        26,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[1],
        grain=False,
    )
    # Horizontal plank seams & staggered end-joints across the dais deck
    for py in (18, 21):
        c.hline(3, 44, py, cd[3])
    for jx, jy in ((12, 16), (34, 17), (22, 19), (39, 20), (9, 22), (29, 23)):
        c.vline(jx, jy, jy + 1, cd[3])

    # Dais vertical front riser skirt (y=26..29)
    c.fill_rect(2, 26, 45, 29, fw[2])
    c.stroke_rect(2, 26, 45, 29, wd[0])
    c.hline(3, 44, 27, cd[3])
    c.hline(3, 44, 28, wd[2])
    # Subtle recessed step-grip grooves / rubber corner bumpers
    c.fill_rect(3, 26, 4, 28, dw[2])
    c.fill_rect(43, 26, 44, 28, dw[2])

    # Shadow cast by central lectern onto the wooden dais deck
    c.fill_rect(12, 22, 37, 24, wd[2])

    # --- 2. Dark Timber Teacher Lectern Desk (教卓, x=12..35, y=3..23) ---
    # Deep 3/4 dark walnut/mahogany top plane (y=3..11: 7px top + 1px bevel + 1px overhang)
    _draw_top_plane(
        c,
        12,
        3,
        35,
        11,
        out=dw[0],
        dk=dw[3],
        md=dw[4],
        lt=dw[5],
        hi=wd[5],
        eave=dw[1],
    )
    # Raised 1px wooden book-stop lip along top/rear edge
    c.hline(13, 34, 3, wd[5])
    c.hline(13, 34, 4, dw[2])

    # Lectern front paneled façade facing students (x=13..34, y=12..23)
    c.fill_rect(13, 12, 34, 23, dw[3])
    c.stroke_rect(13, 12, 34, 23, dw[0])
    # Left & right recessed modesty panels
    for px1, px2 in ((15, 22), (25, 32)):
        c.stroke_rect(px1, 13, px2, 21, dw[1])
        c.fill_rect(px1 + 1, 14, px2 - 1, 20, wd[2])
        c.hline(px1 + 1, px2 - 1, 14, dw[2])
        c.hline(px1 + 1, px2 - 1, 20, wd[4])
    # Center vertical stile & base plinth
    c.vline(23, 12, 22, wd[3])
    c.vline(24, 12, 22, dw[2])
    c.hline(14, 33, 22, dw[1])

    # --- 3. Teacher Props on Lectern Top ---
    # Navy cloth-bound Class Attendance Roster (出席簿, x=14..20, y=5..9)
    c.fill_rect(14, 5, 20, 9, nv[2])
    c.hline(14, 20, 5, nv[3])
    c.vline(14, 5, 9, nv[1])
    c.hline(15, 20, 9, wh[5])  # paper pages edge
    c.fill_rect(16, 6, 18, 7, wh[6])  # white vertical title slip

    # Open small colorful chalk box (x=23..27, y=4..7)
    c.fill_rect(23, 4, 27, 7, cr[4])
    c.stroke_rect(23, 4, 27, 7, wd[2])
    c.set(24, 5, wh[6])
    c.set(25, 5, P["yellow"][5])
    c.set(26, 5, P["pink"][4])
    c.hline(24, 26, 6, cr[6])

    # Long slender wooden teaching pointer (指示棒) with red tip cap (x=22..33, y=8)
    c.hline(23, 33, 8, cr[5])
    c.hline(23, 33, 9, dw[2])  # pointer shadow
    c.set(22, 8, P["red"][4])  # red pointer tip!
    c.set(33, 8, wd[4])  # grip end

    c.save("jp-j08-teacher-podium-lg")


# ==============================================================================
# 5. jp-j08-chalkboard-green-lg (64x48, 4x3, Class A)
# Wide dark-green Japanese classroom blackboard framed in oak with chalk tray,
# yellow-orange duster erasers, white chalk notes/math diagram and duty column.
# ==============================================================================
def gen_chalkboard_green_lg() -> None:
    c = Canvas(64, 48)
    cd = P["cedar"]
    wd = P["wood"]
    fo = P["foliage"]
    md = P["midori"]
    gr = P["green"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    pk = P["pink"]
    og = P["orange"]
    nv = P["navy"]
    pv = P["pavement"]

    # Wall drop shadow under deep cabinet-framed blackboard & protruding chalk tray
    c.fill_rect(4, 42, 62, 44, pv[1])
    c.vline(62, 7, 44, pv[1])

    # Top metal wall-mounting brackets
    for bx in (12, 50):
        c.fill_rect(bx, 2, bx + 2, 4, st[3])
        c.set(bx + 1, 2, st[5])

    # --- Class A 3/4 Boxed Oak Top Frame (5px top surface y=4..8 + y=9 bevel + y=10 overhang) ---
    _draw_top_plane(
        c,
        2,
        4,
        61,
        10,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[2],
    )

    # Vertical left & right oak side frames (y=10..37)
    c.fill_rect(2, 10, 4, 37, cd[4])
    c.vline(2, 10, 37, wd[1])
    c.vline(3, 10, 37, cd[5])
    c.vline(4, 10, 37, wd[2])

    c.fill_rect(59, 10, 61, 37, cd[3])
    c.vline(59, 10, 37, wd[2])
    c.vline(60, 10, 37, cd[4])
    c.vline(61, 10, 37, wd[1])

    # --- Dark-Green Classroom Slate Surface (x=5..58, y=11..36) ---
    for y in range(11, 37):
        for x in range(5, 59):
            # Subtle erased chalk patina bands (smooth multi-pixel clusters, zero 1px noise)
            band = (x // 6 + y // 4) % 4
            col = md[1] if band in (0, 2) else fo[1]
            if 18 <= x <= 42 and 14 <= y <= 31 and ((x + y) % 7 in (0, 1, 2)):
                col = md[2]  # softly wiped chalk cloud in main writing area
            c.set(x, y, col)
    # Inner frame shadow cast onto top and left of green slate
    c.hline(5, 58, 11, fo[0])
    c.vline(5, 11, 36, fo[0])

    # --- Chalk Writing & Math Geometry Diagram ---
    # 1. Left column (x=8..23): Lesson title box & linear function equations
    c.stroke_rect(8, 13, 16, 16, yl[4])
    c.hline(10, 14, 14, wh[6])
    # Chalk equations
    c.hline(8, 12, 19, wh[6])
    c.set(14, 19, wh[5])
    c.hline(16, 21, 19, wh[6])

    c.hline(8, 10, 23, wh[5])
    c.hline(12, 19, 22, cw[4])
    c.hline(12, 20, 24, wh[6])  # fraction bar
    c.hline(14, 18, 26, cw[4])

    c.hline(8, 15, 30, pk[4])  # pink chalk highlight underline
    c.hline(8, 18, 29, wh[6])

    # 2. Center section (x=25..44): Crisp Math Geometry Diagram (Triangle + Circle + Axes)
    # Coordinate axes
    c.hline(25, 44, 32, cw[3])
    c.vline(27, 14, 34, cw[3])
    # Inscribed/intersecting circle
    c.stroke_ellipse(35, 24, 6, 6, wh[5])
    # Crisp right triangle inside/around circle
    c.line(28, 31, 42, 31, wh[6])
    c.line(42, 31, 42, 16, wh[6])
    c.line(28, 31, 42, 16, yl[5])  # yellow hypotenuse
    # Pink dashed altitude line
    for py in range(18, 31, 2):
        c.set(35, py, pk[4])
    # Right-angle square marker at (42, 31)
    c.set(40, 31, wh[5])
    c.set(40, 29, wh[5])
    c.set(41, 29, wh[5])
    # Vertex dots
    for vx, vy in ((28, 31), (42, 31), (42, 16)):
        c.set(vx, vy, yl[5])

    # 3. Right section (x=47..56): Vertical Date & Class Duty Column (日直)
    c.vline(47, 12, 35, wh[5])
    c.hline(48, 57, 16, wh[5])
    c.hline(48, 57, 25, wh[5])
    # Date digits top right (12 / 8)
    c.vline(50, 13, 14, wh[6])
    c.vline(53, 13, 14, wh[6])
    c.set(55, 14, yl[4])
    # Duty student kanji/strokes
    for ry in (18, 20, 22, 27, 29, 32):
        c.hline(50, 55, ry, wh[6] if ry % 4 != 0 else cw[4])
    # Small colourful magnetic buttons holding a tiny white memo at bottom-right of board
    c.fill_rect(51, 31, 56, 35, wh[6])
    c.set(53, 31, P["red"][4])

    # --- Protruding 3/4 Chalk Tray & Duster Erasers (x=2..61, y=37..42) ---
    # 3/4 aluminum + oak chalk ledge protruding forward from wall
    c.fill_rect(2, 37, 61, 39, st[5])
    c.hline(2, 61, 37, st[2])
    c.hline(3, 60, 38, st[6])
    # Front lip of chalk tray (y=40..41)
    c.fill_rect(2, 40, 61, 41, cd[4])
    c.hline(2, 61, 40, cd[5])
    c.stroke_rect(2, 37, 61, 41, wd[1])

    # Two iconic Japanese orange corduroy blackboard duster erasers (黒板消し)
    for ex in (14, 41):
        c.fill_rect(ex, 35, ex + 5, 37, og[4])
        c.hline(ex, ex + 5, 35, og[5])
        c.hline(ex, ex + 5, 38, nv[1])  # dark felt wiping pad
        c.fill_rect(ex + 2, 35, ex + 3, 36, nv[2])  # navy finger strap!

    # Loose colorful chalk sticks resting in tray
    c.hline(24, 26, 38, wh[6])
    c.hline(28, 30, 38, yl[5])
    c.hline(32, 33, 38, pk[4])

    # Yellow wooden teacher triangle ruler hanging under left side of tray
    c.line(8, 36, 12, 36, yl[4])
    c.line(8, 36, 8, 39, yl[5])
    c.line(8, 39, 12, 36, yl[4])

    c.save("jp-j08-chalkboard-green-lg")


# ==============================================================================
# 6. jp-j08-classroom-locker-r (64x32, 4x2, Class B)
# Long row of waist-high classroom cubby lockers in cream-grey steel with
# textbooks, gym bag and spare books tucked inside open compartments.
# ==============================================================================
def gen_classroom_locker_r() -> None:
    c = Canvas(64, 32)
    cw = P["coolwhite"]
    co = P["concrete"]
    st = P["steel"]
    ku = P["kuro"]
    pv = P["pavement"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    nv = P["navy"]
    pk = P["pink"]

    # Floor contact shadow
    c.fill_rect(3, 28, 62, 29, pv[0])
    c.vline(62, 6, 29, pv[0])

    # --- 3/4 Top Counter Plane of Waist-High Steel Locker Bank (x=2..61, y=4..12) ---
    # 7px top plane (y=4..10) + 1px bevel (y=11) + 1px overhang shadow (y=12)
    _draw_top_plane(
        c,
        2,
        4,
        61,
        12,
        out=st[1],
        dk=co[4],
        md=cw[3],
        lt=cw[4],
        hi=cw[5],
        eave=st[2],
        grain=False,
    )
    # Subtle steel unit join seams across top plane (3 joined 20px-wide locker modules)
    for sx in (21, 41):
        c.vline(sx, 5, 10, cw[2])

    # Small neat stack of spare textbooks & pastel origami box resting on top-right corner
    c.fill_rect(49, 5, 56, 8, bl[3])
    c.hline(49, 56, 5, bl[4])
    c.hline(50, 56, 8, wh[6])
    c.fill_rect(50, 4, 55, 6, rd[3])
    c.hline(50, 55, 4, rd[4])
    c.hline(51, 55, 6, wh[5])

    # --- Front 2x5 Grid of Open Student Cubby Compartments (x=2..61, y=13..28) ---
    c.fill_rect(2, 13, 61, 28, cw[3])
    c.stroke_rect(2, 13, 61, 28, st[1])
    # Base steel kickplate plinth (y=27..28)
    c.fill_rect(3, 27, 60, 28, st[2])
    c.hline(3, 60, 26, cw[4])

    # 5 columns x 2 rows of recessed student cubbies
    col_bounds = [(4, 13), (15, 24), (26, 36), (38, 47), (49, 59)]
    row_bounds = [(14, 19), (21, 25)]

    # Horizontal shelf divider between upper and lower cubby rows (y=20)
    c.hline(3, 60, 20, cw[4])

    for c_idx, (cx1, cx2) in enumerate(col_bounds):
        for r_idx, (ry1, ry2) in enumerate(row_bounds):
            # Dark recessed cubby interior
            c.fill_rect(cx1, ry1, cx2, ry2, ku[1])
            c.hline(cx1, cx2, ry1, ku[0])  # inner ceiling shadow
            c.hline(cx1, cx2, ry2, st[3])  # inner cubby floor lip
            # Tiny white student name-plate sticker on divider above cubby
            ny = ry1 - 1
            c.hline(cx1 + 3, cx1 + 6, ny, wh[6])

            # Populate each cubby with distinct Japanese student items!
            idx = r_idx * 5 + c_idx
            if idx == 0:
                # Upright colorful textbooks + flat workbook
                c.fill_rect(cx1 + 1, ry1 + 1, cx1 + 2, ry2 - 1, rd[3])
                c.fill_rect(cx1 + 3, ry1 + 1, cx1 + 4, ry2 - 1, bl[4])
                c.fill_rect(cx1 + 5, ry1 + 2, cx1 + 6, ry2 - 1, yl[4])
                c.hline(cx1 + 7, cx2 - 1, ry2 - 1, wh[5])
            elif idx == 1:
                # Navy & white cloth gym bag (体操服袋) stuffed inside
                c.fill_rect(cx1 + 2, ry1 + 2, cx2 - 2, ry2 - 1, nv[3])
                c.hline(cx1 + 3, cx2 - 3, ry1 + 2, nv[4])
                c.hline(cx1 + 2, cx2 - 2, ry2 - 2, wh[5])
                c.set(cx1 + 1, ry2 - 1, rd[4])  # drawstring knot
            elif idx == 2:
                # Pastel pink melodica (피아니카) hard plastic case lying flat
                c.fill_rect(cx1 + 1, ry1 + 2, cx2 - 2, ry2 - 1, pk[4])
                c.hline(cx1 + 1, cx2 - 2, ry1 + 2, pk[5])
                c.set(cx1 + 5, ry1 + 3, wh[6])
            elif idx == 3:
                # Neat flat stack of notebooks & green dictionary
                c.hline(cx1 + 1, cx1 + 6, ry2 - 1, wh[6])
                c.hline(cx1 + 1, cx1 + 6, ry2 - 2, bl[4])
                c.fill_rect(cx2 - 3, ry1 + 1, cx2 - 1, ry2 - 1, gr[3])
            elif idx == 4:
                # Yellow safety hat / art sketchbooks
                c.fill_rect(cx1 + 2, ry1 + 2, cx1 + 6, ry2 - 1, yl[4])
                c.hline(cx1 + 3, cx1 + 5, ry1 + 1, yl[5])
                c.hline(cx1 + 7, cx2 - 1, ry2 - 1, wh[5])
            elif idx == 5:
                # Sky-blue melodica case + red textbook
                c.fill_rect(cx1 + 1, ry1 + 2, cx1 + 6, ry2 - 1, bl[4])
                c.hline(cx1 + 1, cx1 + 6, ry1 + 2, bl[5])
                c.fill_rect(cx2 - 2, ry1 + 1, cx2 - 1, ry2 - 1, rd[4])
            elif idx == 6:
                # Stack of spare white B5 notebooks
                c.fill_rect(cx1 + 2, ry1 + 2, cx2 - 2, ry2 - 1, wh[5])
                c.hline(cx1 + 2, cx2 - 2, ry1 + 2, gr[3])
            elif idx == 7:
                # White/red gym clothes pouch & calligraphy case
                c.fill_rect(cx1 + 1, ry1 + 2, cx1 + 5, ry2 - 1, wh[6])
                c.hline(cx1 + 2, cx1 + 4, ry1 + 3, rd[3])
                c.fill_rect(cx1 + 7, ry1 + 2, cx2 - 1, ry2 - 1, ku[3])
            elif idx == 8:
                # Upright binders (green, navy, orange, white)
                c.vline(cx1 + 1, ry1 + 1, ry2 - 1, gr[4])
                c.vline(cx1 + 2, ry1 + 1, ry2 - 1, nv[4])
                c.vline(cx1 + 3, ry1 + 1, ry2 - 1, P["orange"][4])
                c.vline(cx1 + 4, ry1 + 1, ry2 - 1, wh[6])
            elif idx == 9:
                # Spare gym bag in teal + stacked textbook
                c.fill_rect(cx1 + 2, ry1 + 2, cx1 + 7, ry2 - 1, P["teal"][4])
                c.hline(cx1 + 3, cx1 + 6, ry1 + 2, P["teal"][5])
                c.hline(cx1 + 8, cx2 - 1, ry2 - 1, yl[5])

    c.save("jp-j08-classroom-locker-r")


# ==============================================================================
# 7. jp-j08-cleaning-locker-cl (32x48, 2x3, Class A)
# Tall narrow Japanese classroom cleaning supply cabinet with door slightly ajar
# showing bamboo broom, floor mop, dustpan and blue water bucket.
# ==============================================================================
def gen_cleaning_locker_cl() -> None:
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    pv = P["pavement"]
    cd = P["cedar"]
    sr = P["straw"]
    bl = P["blue"]
    wh = P["white"]
    tl = P["teal"]
    rd = P["red"]

    # Floor contact shadow (including under slightly ajar right door)
    c.fill_rect(5, 43, 28, 45, pv[0])
    c.vline(28, 8, 45, pv[0])

    # --- Class A 3/4 Steel Locker Roof (6px top plane y=3..8 + y=9 bevel + y=10 overhang) ---
    _draw_top_plane(
        c,
        4,
        3,
        27,
        10,
        out=st[1],
        dk=st[4],
        md=cw[3],
        lt=cw[4],
        hi=cw[5],
        eave=st[2],
        grain=False,
    )

    # Outer locker body shell (x=4..27, y=11..43)
    c.fill_rect(4, 11, 27, 43, cw[3])
    c.stroke_rect(4, 11, 27, 43, st[1])
    # Base plinth
    c.fill_rect(5, 42, 26, 43, st[2])

    # --- Left Door Closed (x=5..14, y=11..41) ---
    c.fill_rect(5, 11, 14, 41, cw[4])
    c.stroke_rect(5, 11, 14, 41, st[2])
    c.vline(6, 12, 40, cw[5])  # top-left vertical highlight
    # Upper & lower stamped louver air vents
    for vy in (14, 16, 18, 36, 38):
        c.hline(7, 12, vy, st[2])
        c.hline(7, 12, vy + 1, cw[5])
    # Top white label plate ("掃除用具")
    c.fill_rect(7, 21, 12, 22, wh[6])
    c.hline(8, 11, 21, bl[3])
    # Recessed vertical chrome door handle
    c.fill_rect(12, 25, 13, 29, st[2])
    c.vline(13, 25, 29, st[6])

    # --- Right Bay Interior Open / Ajar (x=15..23, y=11..41) ---
    c.fill_rect(15, 11, 23, 41, ku[1])
    c.hline(15, 23, 11, ku[0])
    c.vline(15, 11, 41, ku[0])
    # Top inner shelf ledge inside locker (y=15) holding yellow sponge & green detergent bottle
    c.hline(15, 23, 15, st[3])
    c.fill_rect(16, 13, 18, 14, P["yellow"][4])
    c.fill_rect(20, 12, 21, 14, P["green"][4])
    c.set(20, 11, wh[6])

    # Hanging teal-green metal dustpan (ちりとり) on inner wall (x=16..18, y=18..23)
    c.vline(17, 17, 19, st[4])
    c.fill_rect(16, 20, 18, 23, tl[3])
    c.hline(16, 18, 20, tl[4])

    # Bamboo broom standing upright (x=16..19, y=17..40): wooden shaft + straw fan bristles
    c.vline(17, 18, 32, cd[5])
    c.vline(18, 18, 32, cd[3])
    # Red woven binding cap + flared golden straw broom head (y=32..40)
    c.hline(16, 18, 32, rd[3])
    c.fill_rect(16, 33, 19, 40, sr[4])
    c.vline(16, 34, 40, sr[5])
    c.vline(19, 34, 40, sr[2])
    c.hline(16, 19, 35, rd[4])  # red stitching thread across straw!

    # Floor mop standing beside broom (x=20..22, y=17..35): silver shaft + white mop head tucked behind bucket
    c.vline(21, 17, 33, st[5])
    c.fill_rect(20, 32, 22, 35, wh[5])

    # Bright Blue Plastic Cleaning Bucket at bottom of open bay (x=18..23, y=34..41)
    c.fill_rect(18, 35, 23, 41, bl[3])
    c.vline(19, 36, 40, bl[4])
    c.vline(23, 36, 40, bl[2])
    # Elliptical bucket top rim + soapy water peek + white bail wire handle
    c.hline(18, 23, 34, bl[5])
    c.hline(19, 22, 35, P["glass"][5])
    c.hline(18, 23, 36, bl[4])
    c.set(17, 36, wh[5])  # white rag/handle rim

    # --- Right Door Hinged at x=26 and Swung Forward-Ajar (x=23..26, y=11..44) ---
    # Hinged at right edge x=26 (y=11..42), swinging forward to free edge x=23 (stepped down 2px to y=13..44!)
    c.fill_rect(24, 12, 26, 43, cw[3])
    c.vline(23, 13, 44, st[5])  # illuminated free inner edge of ajar door
    c.vline(24, 13, 44, cw[5])
    c.vline(26, 11, 42, st[2])  # right hinge seam flush inside cabinet frame
    # Stepped 3/4 top edge & bottom edge of swung-forward door
    c.set(26, 11, cw[4])
    c.set(25, 12, cw[5])
    c.hline(23, 24, 13, cw[5])
    c.hline(23, 25, 44, st[1])
    # Louvers & handle foreshortened on ajar door
    for vy in (16, 18, 20, 38, 40):
        c.hline(25, 25, vy, st[2])
    c.vline(24, 27, 31, st[6])

    c.save("jp-j08-cleaning-locker-cl")


# ==============================================================================
# 8. jp-j08-bulletin-board-cls (48x32, 3x2, Class A)
# Cork classroom noticeboard framed in wood pinned with class timetable,
# lunch menu, cultural festival flyer and colorful magnet pins.
# ==============================================================================
def gen_bulletin_board_cls() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    so = P["soil"]
    ch = P["cha"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    og = P["orange"]
    pk = P["pink"]
    pv = P["pavement"]

    # Wall drop shadow below & right of deep boxed wooden noticeboard
    c.fill_rect(4, 27, 45, 29, pv[1])
    c.vline(45, 7, 29, pv[1])

    # --- Class A 3/4 Oak Box Frame Top Ledge (4px top plane y=3..6 + y=7 bevel + y=8 overhang) ---
    _draw_top_plane(
        c,
        3,
        3,
        44,
        8,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[2],
    )

    # Outer wooden side & bottom frame (x=3..44, y=8..27)
    c.fill_rect(3, 8, 5, 27, cd[4])
    c.vline(3, 8, 27, wd[1])
    c.vline(4, 8, 26, cd[5])

    c.fill_rect(42, 8, 44, 27, cd[3])
    c.vline(44, 8, 27, wd[1])

    c.fill_rect(3, 25, 44, 27, cd[4])
    c.hline(4, 43, 25, cd[5])
    c.hline(3, 44, 27, wd[1])

    # --- Warm Corkboard Surface (x=6..41, y=9..24) ---
    for y in range(9, 25):
        for x in range(6, 42):
            v = (x * 3 + y * 5) % 7
            col = cd[3] if v in (0, 1, 2) else (ch[5] if v in (3, 4) else so[3])
            c.set(x, y, col)
    # Inner frame recessed shadow onto cork
    c.hline(6, 41, 9, wd[2])
    c.vline(6, 9, 24, wd[2])

    # --- Pinned Notice 1 (Left): Class Timetable (時間割, x=8..18, y=11..22) ---
    c.fill_rect(9, 12, 19, 23, wd[2])  # paper shadow
    c.fill_rect(8, 11, 18, 22, wh[6])
    c.hline(9, 17, 12, bl[4])  # blue header bar
    # Subject color grid cells (Mon-Fri timetable!)
    grid_cols = [
        [rd[4], bl[4], gr[4], yl[4]],
        [bl[4], yl[4], rd[4], pk[4]],
        [gr[4], rd[4], bl[4], cw[3]],
    ]
    for r_i, row_c in enumerate(grid_cols):
        gy = 14 + r_i * 2
        for c_i, cell_col in enumerate(row_c):
            gx = 9 + c_i * 2
            c.set(gx, gy, cell_col)
            c.set(gx + 1, gy, cw[4])
        c.hline(9, 17, gy + 1, cw[3])
    # Red & yellow round magnet pins at top corners
    c.set(9, 11, rd[4])
    c.set(17, 11, yl[5])

    # --- Pinned Notice 2 (Top-Center): School Lunch Menu (給食献立表, x=21..29, y=10..17) ---
    c.fill_rect(22, 11, 30, 18, wd[2])
    c.fill_rect(21, 10, 29, 17, cr[6])
    c.hline(22, 28, 11, gr[4])  # green header
    c.hline(22, 27, 13, cw[3])
    c.hline(22, 25, 15, cw[3])
    c.fill_rect(27, 14, 28, 15, og[4])  # cute little curry/bread icon
    c.set(25, 10, bl[4])  # blue magnet pin

    # --- Pinned Notice 3 (Bottom-Center): Club / Cleaning Duty Memo (x=22..28, y=19..23) ---
    c.fill_rect(23, 20, 29, 24, wd[2])
    c.fill_rect(22, 19, 28, 23, pk[5])
    c.hline(23, 27, 21, pk[3])
    c.set(25, 19, gr[4])  # green magnet pin

    # --- Pinned Notice 4 (Right): Vibrant Cultural Festival Poster (文化祭, x=31..40, y=11..23) ---
    c.fill_rect(32, 12, 41, 24, wd[2])
    c.fill_rect(31, 11, 40, 23, nv[2])
    # Bright festive yellow-orange arch & confetti graphic on poster!
    c.hline(33, 38, 13, yl[5])
    c.set(32, 14, og[4])
    c.set(39, 14, og[4])
    # Festive star / emblem in center
    c.fill_rect(34, 16, 37, 19, og[4])
    c.fill_rect(35, 17, 36, 18, yl[5])
    c.hline(33, 38, 21, wh[6])
    # Red & pink corner magnets
    c.set(31, 11, rd[4])
    c.set(40, 11, pk[4])

    c.save("jp-j08-bulletin-board-cls")


# ==============================================================================
# 9. jp-j08-classroom-window-s (48x48, 3x3, Class A)
# Tall Japanese school classroom sliding aluminum window panes with soft sheer
# white curtains billowing slightly inward in afternoon sunlight.
# ==============================================================================
def gen_classroom_window_s() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    fo = P["foliage"]
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    pv = P["pavement"]

    # Wall drop shadow under protruding wooden window sill & right casing
    c.fill_rect(4, 43, 45, 45, pv[1])
    c.vline(45, 7, 44, pv[1])

    # --- Class A 3/4 Top Window Lintel & Curtain Pelmet Box (y=3..9: 5px top + bevel + track shadow) ---
    _draw_top_plane(
        c,
        3,
        3,
        44,
        9,
        out=st[2],
        dk=cw[2],
        md=cw[3],
        lt=cw[4],
        hi=cw[5],
        eave=st[2],
        grain=False,
    )

    # Outer window casing vertical jambs (x=3..5 and x=42..44, y=9..39)
    c.fill_rect(3, 9, 5, 39, cw[3])
    c.vline(3, 9, 39, st[2])
    c.vline(4, 9, 39, cw[5])

    c.fill_rect(42, 9, 44, 39, cw[2])
    c.vline(44, 9, 39, st[2])

    # --- Aluminum Sliding Window Frame & Afternoon Sky Glass (x=6..41, y=9..38) ---
    c.fill_rect(6, 9, 41, 38, st[4])
    c.stroke_rect(6, 9, 41, 38, st[2])

    # Paint sunlit outdoor sky, soft white cloud & distant green schoolyard treetops inside glass area (x=7..40, y=10..37)
    for y in range(10, 38):
        for x in range(7, 41):
            if y < 15:
                col = bl[4]
            elif y < 22:
                col = bl[5]
            elif y < 31:
                col = gl[5]
            else:
                col = gl[6]
            c.set(x, y, col)

    # Soft cumulus cloud across mid-sky (y=19..24)
    c.fill_ellipse(21, 22, 6, 2.5, wh[6])
    c.fill_ellipse(26, 23, 5, 2.0, wh[5])
    c.hline(16, 29, 24, cw[4])

    # Distant lush green schoolyard tree canopy peeking along bottom of glass (y=32..37)
    for tx, rx, ry, tcol in (
        (18, 6, 3.5, fo[4]),
        (25, 5, 3.0, fo[5]),
        (32, 6, 3.5, fo[3]),
        (21, 4, 2.2, fo[5]),
    ):
        c.fill_ellipse(tx, 36, rx, ry, tcol)

    # Crisp diagonal glass reflection streaks
    c.line(15, 13, 20, 18, wh[6])
    c.line(17, 22, 24, 29, wh[6])
    c.line(19, 22, 25, 28, gl[6])

    # --- Aluminum Mullions: Upper Transom Sash (y=18..19) & Center Sliding Sash Stile (x=23..24) ---
    # Transom horizontal bar
    c.hline(6, 41, 17, st[2])
    c.hline(6, 41, 18, st[5])
    c.hline(6, 41, 19, st[3])
    # Center vertical overlapping sliding sash stiles
    c.vline(23, 10, 37, st[5])
    c.vline(24, 10, 37, st[2])
    # Right sash slid slightly open (3px fresh-air gap on right edge x=38..40, y=20..37!)
    c.vline(37, 20, 37, st[5])
    c.vline(38, 20, 37, st[2])
    # Tiny silver crescent window lock latch at center (23, 28)
    c.fill_rect(22, 27, 24, 28, st[1])
    c.set(23, 27, st[6])

    # --- Protruding 3/4 Warm Wooden Interior Window Sill (x=2..45, y=38..43) ---
    _draw_top_plane(
        c,
        2,
        38,
        45,
        43,
        out=wd[1],
        dk=cd[4],
        md=cd[5],
        lt=cd[6],
        hi=cr[5],
        eave=wd[2],
    )
    # Bright afternoon sunbeam patch falling diagonally onto center-left of wooden sill!
    c.fill_rect(14, 39, 28, 41, cr[6])
    c.hline(14, 28, 41, wh[6])

    # --- Soft White Sheer Classroom Curtains (レースカーテン) ---
    # Curtain rail track shadow & tiny runner hooks at y=9
    for hx in range(7, 17, 2):
        c.set(hx, 9, st[5])
    for hx in range(31, 42, 2):
        c.set(hx, 9, st[5])

    # 1. Left curtain (x=6..15, y=10..39): smoothly gathered with a fabric tieback band at y=26
    for y in range(10, 40):
        dist = abs(y - 26)
        if dist <= 2:
            rx = 12
        elif dist <= 6:
            rx = 13
        elif dist <= 11:
            rx = 14
        else:
            rx = 15
        for x in range(6, rx + 1):
            fold = (x - 6) % 3
            col = wh[6] if fold == 0 else (wh[5] if fold == 1 else cw[4])
            if x == 6 or x == rx:
                col = cw[2]
            c.set(x, y, col)
    # Left curtain tieback strap (y=26..27) + scalloped bottom hem
    c.hline(6, 12, 26, cw[2])
    c.hline(6, 12, 27, wh[6])
    for x in range(7, 15, 2):
        c.set(x, 39, cw[3])

    # 2. Right curtain (y=10..38): billowing gracefully inward toward the left in an afternoon breeze!
    for y in range(10, 39):
        # Billow curve: top starts x=32..41, swells out leftward to x=26..40 around y=27..33, lifts at hem!
        t = (y - 10) / 28.0  # 0.0 -> 1.0
        swell = int(round(6.5 * (4 * t * (1.05 - t))))  # smooth parabolic breeze curve (max ~6px inward)
        lx = 33 - swell
        rx = 41 - (1 if y > 26 else 0)
        for x in range(lx, rx + 1):
            # Curved pleat lines following the billow!
            pleat = (x - lx) % 4
            if x == lx:
                col = cw[2]
            elif x == lx + 1:
                col = wh[6]  # bright sunlit leading edge of billowing sheer curtain!
            elif x == rx:
                col = cw[2]
            elif pleat == 1:
                col = wh[6]
            elif pleat == 2:
                col = wh[5]
            else:
                col = cw[4]
            c.set(x, y, col)
    # Gentle fluttering wavy bottom hem of right curtain (y=37..39)
    for idx_x, hx in enumerate(range(29, 41)):
        hy = 38 if (idx_x % 3 != 1) else 39
        c.set(hx, hy, cw[3])
        if hy == 38:
            c.set(hx, 39, TRANSPARENT)

    c.save("jp-j08-classroom-window-s")


# ==============================================================================
# 10. jp-j08-tv-cart-school (32x48, 2x3, Class A)
# Tall wheeled steel school AV cart holding a boxy grey CRT television on upper
# tier and VHS/DVD player with tape cases on middle shelf.
# ==============================================================================
def gen_tv_cart_school() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    ku = P["kuro"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    nv = P["navy"]
    pv = P["pavement"]

    # Floor contact shadow under wheeled AV rack
    c.fill_rect(5, 43, 27, 45, pv[0])

    # --- 1. Upper Tier Boxy Grey School CRT Television (x=7..24, y=3..19) ---
    # Class A 3/4 CRT boxy top surface (5px top plane y=3..7 + y=8 front bezel bevel)
    _draw_top_plane(
        c,
        7,
        3,
        24,
        9,
        out=ku[1],
        dk=ku[4],
        md=ku[5],
        lt=st[4],
        hi=st[5],
        eave=ku[2],
        grain=False,
    )
    # Rear cooling vent slots on CRT top
    for vx in range(10, 22, 2):
        c.set(vx, 4, ku[2])

    # CRT front plastic cabinet face (x=7..24, y=9..19)
    c.fill_rect(7, 9, 24, 19, ku[4])
    c.stroke_rect(7, 9, 24, 19, ku[1])
    c.vline(8, 9, 18, st[4])

    # Recessed dark curved 4:3 CRT glass tube (x=9..20, y=10..17)
    c.stroke_rect(9, 10, 20, 17, ku[1])
    for y in range(11, 17):
        for x in range(10, 20):
            col = gl[1] if (x + y < 25) else gl[0]
            if 11 <= x <= 18 and 12 <= y <= 15 and (x + y >= 24):
                col = tl[1]
            c.set(x, y, col)
    # Curved glass phosphor sheen highlight in top-left of CRT screen
    c.hline(11, 13, 11, gl[5])
    c.set(10, 12, gl[5])
    c.set(11, 12, wh[6])

    # Right speaker grille & power controls on CRT bezel (x=21..23)
    for sy in (11, 13, 15):
        c.hline(22, 23, sy, ku[2])
    c.set(22, 17, gr[4])  # green power indicator LED
    c.set(20, 18, st[5])  # silver brand badge

    # Black safety strap securing CRT over top (optional subtle school detail on side hooks!)
    c.vline(7, 4, 19, ku[1])
    c.vline(24, 4, 19, ku[1])

    # --- 2. Tall Wheeled Grey Steel School AV Cart Frame (x=5..26, y=19..45) ---
    # Top steel shelf tray supporting CRT (x=5..26, y=19..22)
    c.fill_rect(5, 19, 26, 22, st[4])
    c.stroke_rect(5, 19, 26, 22, st[1])
    c.hline(6, 25, 20, st[6])  # bright front rim highlight
    c.hline(6, 25, 21, st[3])
    # Curved steel side push-handles protruding 1px left/right at top shelf
    c.vline(4, 19, 21, st[3])
    c.vline(27, 19, 21, st[3])

    # Rear steel vertical legs (depth-offset inward & darker: x=8, 23, y=23..40)
    c.vline(8, 23, 40, st[2])
    c.vline(23, 23, 40, st[2])
    # Rear small caster wheels (higher Y = further back in 3/4!)
    c.fill_rect(8, 41, 9, 42, ku[1])
    c.fill_rect(22, 41, 23, 42, ku[1])

    # --- Middle Shelf (y=29..32) + VHS/DVD Deck ---
    # 3/4 visible middle steel shelf floor (y=28..31)
    c.fill_rect(6, 28, 25, 31, st[3])
    c.hline(6, 25, 30, st[5])
    c.hline(6, 25, 31, st[1])

    # Boxy silver-charcoal VHS/DVD VCR deck sitting on middle shelf (x=9..22, y=25..29)
    c.fill_rect(9, 25, 22, 26, st[4])  # 3/4 top of VCR deck!
    c.hline(9, 22, 25, st[2])
    c.fill_rect(9, 27, 22, 29, ku[2])  # VCR front faceplate
    c.stroke_rect(9, 25, 22, 29, ku[1])
    c.hline(11, 16, 28, ku[0])  # VHS tape loading slot
    c.hline(18, 19, 28, tl[5])  # glowing cyan digital clock counter
    c.set(21, 28, st[6])  # eject button

    # --- Lower Shelf (y=36..41) + Educational VHS Tape Cases & AV Cable ---
    c.fill_rect(6, 37, 25, 41, st[3])
    c.hline(6, 25, 37, st[2])
    c.hline(6, 25, 40, st[5])
    c.hline(6, 25, 41, st[1])

    # Upright colorful VHS educational video cassette cases on lower shelf (x=9..18, y=34..39)
    tapes = [
        (9, bl[3], wh[6]),
        (11, bl[4], yl[5]),
        (13, rd[3], wh[6]),
        (15, gr[3], wh[6]),
        (17, nv[3], cw[5]),
    ]
    for tx, tcol, lcol in tapes:
        c.fill_rect(tx, 34, tx + 1, 39, tcol)
        c.set(tx, 34, cw[4])  # 3/4 top edge of VHS case!
        c.vline(tx, 36, 37, lcol)  # white spine label

    # Flat remote control / spare black VHS tape lying on right side of lower shelf
    c.fill_rect(20, 37, 23, 39, ku[1])
    c.hline(20, 23, 37, ku[3])
    c.set(21, 38, rd[4])

    # --- Front Vertical Steel Corner Posts (x=6..7 and x=24..25, y=22..42) ---
    c.vline(6, 22, 42, st[1])
    c.vline(7, 22, 42, st[5])
    c.vline(24, 22, 42, st[4])
    c.vline(25, 22, 42, st[1])

    # Front swivel caster wheels (y=42..45)
    for wx in (6, 24):
        c.hline(wx, wx + 1, 42, st[5])  # chrome caster fork
        c.fill_rect(wx, 43, wx + 1, 45, ku[1])
        c.set(wx, 44, ku[3])

    c.save("jp-j08-tv-cart-school")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-student-desk-sgl", 2, 2, "B"),
    ("jp-j08-student-desk-pair", 3, 2, "B"),
    ("jp-j08-student-desk-lunch", 2, 2, "B"),
    ("jp-j08-teacher-podium-lg", 3, 2, "B"),
    ("jp-j08-chalkboard-green-lg", 4, 3, "A"),
    ("jp-j08-classroom-locker-r", 4, 2, "B"),
    ("jp-j08-cleaning-locker-cl", 2, 3, "A"),
    ("jp-j08-bulletin-board-cls", 3, 2, "A"),
    ("jp-j08-classroom-window-s", 3, 3, "A"),
    ("jp-j08-tv-cart-school", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J08 Japanese School Classroom - Batch j08_b01 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j08-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_student_desk_sgl()
    gen_student_desk_pair()
    gen_student_desk_lunch()
    gen_teacher_podium_lg()
    gen_chalkboard_green_lg()
    gen_classroom_locker_r()
    gen_cleaning_locker_cl()
    gen_bulletin_board_cls()
    gen_classroom_window_s()
    gen_tv_cart_school()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
