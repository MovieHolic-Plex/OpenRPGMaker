#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b04
(교무실·도서실·방송실·학생회실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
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
# Shared 3/4 Top-Plane Helper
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
    grain: bool = False,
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


# ==============================================================================
# 1. jp-j08-staffroom-desk-cl (48x32, 3x2, Class B)
# Cluttered grey steel Japanese teachers' room desk stacked with exam paper
# bundles, red grading pens, green tea mug, desk calendar and chair. NO people.
# ==============================================================================
def gen_staffroom_desk_cl() -> None:
    c = Canvas(48, 32)
    ib = P["ibushi"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    md_g = P["midori"]
    gr = P["green"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Grey Steel Desk & Teacher's Chair ---
    c.fill_rect(3, 27, 44, 29, pv[0])

    # --- 2. Unoccupied Charcoal Office Swivel Chair tucked behind Desk (x=16..29, y=2..9) ---
    c.fill_rect(18, 3, 27, 7, ku[3])
    c.hline(19, 26, 2, ku[1])
    c.hline(19, 26, 3, ku[5])  # 3/4 rounded chair backrest top highlight
    c.vline(18, 3, 7, ku[1])
    c.vline(27, 3, 7, ku[1])
    c.fill_rect(19, 4, 26, 6, ku[3])
    c.vline(25, 4, 6, ku[2])
    c.hline(19, 26, 7, ku[1])
    c.fill_rect(22, 7, 23, 8, st[3])  # spine post
    # Loop armrests peeking on left & right behind desktop
    c.fill_rect(16, 6, 17, 8, ku[2])
    c.set(16, 6, ku[4])
    c.fill_rect(28, 6, 29, 8, ku[2])
    c.set(28, 6, ku[4])

    # --- 3. Lower Grey Steel Desk Pedestals, Center Drawer & Knee-Space (x=4..43, y=18..28) ---
    # Deep recessed knee-space modesty panel (x=13..31, y=18..25)
    c.fill_rect(13, 18, 31, 24, ib[1])
    # Chair 5-star caster legs peeking underneath knee-space (x=18..27, y=24..28)
    c.vline(22, 24, 26, st[4])
    c.hline(19, 26, 26, st[4])
    for cx in (18, 22, 26):
        c.fill_rect(cx, 27, cx + 1, 28, ku[1])

    # Left 2-drawer grey steel cabinet column (x=4..12, y=18..28)
    c.fill_rect(4, 18, 12, 28, ib[4])
    c.stroke_rect(4, 18, 12, 28, st[0])
    c.vline(5, 18, 27, ib[6])
    c.hline(5, 11, 22, st[2])
    c.hline(7, 9, 20, st[6])  # top left drawer pull
    c.hline(7, 9, 25, st[6])  # lower file drawer pull

    # Center shallow pencil/attendance drawer (x=13..31, y=18..20)
    c.fill_rect(13, 18, 31, 20, ib[4])
    c.stroke_rect(13, 18, 31, 20, st[1])
    c.hline(21, 24, 19, st[6])

    # Right 3-drawer grey steel pedestal (x=32..43, y=18..28)
    c.fill_rect(32, 18, 43, 28, ib[4])
    c.stroke_rect(32, 18, 43, 28, st[0])
    c.vline(33, 18, 27, ib[6])
    c.vline(42, 18, 27, ib[3])
    for dy in (21, 24):
        c.hline(33, 42, dy, st[1])
    for hy in (19, 22, 26):
        c.hline(36, 39, hy, st[6])  # recessed chrome pulls
    c.set(41, 19, wh[6])  # tiny keyhole / label plate

    # --- 4. Classic Japanese Shokuinshitsu Grey-Top / Steel-Edge 3/4 Desktop (x=3..44, y=8..17) ---
    # 8px 3/4 top surface (y=8..15) + 1px aluminum front edge bevel (y=16) + 1px overhang shadow (y=17)
    _draw_top_plane(
        c,
        3,
        8,
        44,
        17,
        out=st[0],
        dk=ib[4],
        md=ib[5],
        lt=ib[6],
        hi=st[6],
        eave=st[1],
    )
    # Classic dark-green translucent vinyl teacher's desk mat (デスクマット, x=15..30, y=9..15)
    c.fill_rect(15, 9, 30, 15, md_g[3])
    c.hline(15, 30, 9, md_g[2])
    c.vline(15, 9, 15, md_g[4])
    # Tiny timetable memo tucked under left corner of green vinyl mat
    c.fill_rect(16, 10, 18, 11, cr[6])

    # --- 5. Cluttered Teacher's Desk Props (NO people!) ---
    # (A) Left: Tall Double Stack of B4 Exam Paper Bundles! (試験答案束, x=5..14, y=4..14)
    # Lower thick bundle (x=5..13, y=7..14): 4px 3/4 paper top + 4px layered white/grey sheet edges
    c.fill_rect(5, 11, 13, 14, cw[3])  # paper stack side/front thickness
    c.hline(5, 13, 12, wh[5])          # alternating ream riffle line
    c.hline(5, 13, 14, cw[2])
    # Upper slightly-offset B4 exam bundle (x=6..14, y=4..11)
    c.fill_rect(6, 8, 14, 10, cw[4])
    c.hline(6, 14, 9, wh[6])
    c.fill_rect(6, 4, 14, 7, wh[6])    # crisp white B4 top exam sheet
    c.stroke_rect(6, 4, 14, 10, cw[2])
    c.fill_rect(7, 5, 13, 7, wh[6])
    # Printed test header lines + red ink "済" / score mark & twine band
    c.hline(8, 12, 5, cw[3])
    c.hline(8, 11, 6, cw[3])
    c.set(12, 6, rd[4])                # red graded stamp on top bundle!
    c.vline(10, 4, 10, cr[3])          # kraft paper belly band holding exam bundle

    # (B) Center on Green Mat: Open Exam Sheet Being Graded + Red Grading Pens! (x=18..28, y=10..14)
    c.fill_rect(18, 10, 26, 14, wh[6])
    c.vline(26, 10, 14, cw[4])
    # Tiny grey student answer lines + bright red teacher checkmarks / circle (花丸)!
    c.hline(19, 22, 11, cw[3])
    c.hline(19, 23, 13, cw[3])
    c.set(24, 11, rd[4])               # red grading circle
    c.set(25, 11, rd[3])
    c.set(24, 12, rd[3])
    c.set(21, 12, rd[4])               # red checkmark
    # Two iconic Red Grading Pens (赤ペン) resting beside the test sheet (x=27..29, y=11..14)
    c.line(27, 11, 29, 14, rd[4])
    c.set(27, 11, rd[2])               # red pen cap
    c.line(16, 13, 18, 14, rd[3])      # spare red pen on left of sheet

    # (C) Back-Right: Triangular Stand-Up Desk Calendar (卓上カレンダー, x=31..37, y=4..10)
    c.fill_rect(31, 5, 37, 10, wh[6])
    c.stroke_rect(31, 5, 37, 10, cw[2])
    c.hline(31, 37, 4, ku[2])          # spiral wire ring binding at top ridge
    c.fill_rect(32, 6, 36, 9, wh[6])
    c.vline(32, 7, 9, rd[4])           # red Sunday column!
    c.hline(33, 35, 7, cw[3])          # weekday grid dots
    c.hline(33, 35, 8, cw[3])
    c.vline(36, 7, 9, bl[4])           # blue Saturday column!

    # (D) Far Back-Right: Pen Cup stuffed with Red Pens & Ruler (x=39..42, y=4..10)
    c.fill_rect(39, 7, 42, 10, st[3])
    c.vline(39, 7, 10, st[5])
    c.vline(42, 7, 10, st[1])
    c.vline(39, 4, 6, rd[4])           # red grading marker sticking up
    c.vline(40, 5, 6, ku[2])           # black pen
    c.vline(41, 4, 6, P["yellow"][4])  # wooden/yellow ruler sticking up

    # (E) Front-Right: Ceramic Yunomi Green Tea Mug (緑茶の湯呑み, x=34..38, y=10..15)
    c.fill_rect(34, 11, 38, 14, cr[5])
    c.stroke_rect(34, 10, 38, 14, P["stone"][2])
    c.hline(35, 37, 10, wh[6])         # ceramic rim
    c.hline(35, 37, 11, gr[4])         # bright Japanese green tea inside!
    c.hline(35, 37, 13, P["teal"][2])  # traditional indigo/teal stripe around yunomi cup

    c.save("jp-j08-staffroom-desk-cl")


# ==============================================================================
# 2. jp-j08-mimeograph-copier (48x32, 3x2, Class B)
# Boxy beige-grey school Risograph handout duplicator copier machine with stacks
# of freshly printed B4 exam sheets in the output tray.
# ==============================================================================
def gen_mimeograph_copier() -> None:
    c = Canvas(48, 32)
    cr = P["cream"]
    kn = P["kinari"]
    sn = P["stone"]
    st = P["steel"]
    ib = P["ibushi"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    og = P["orange"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Wheeled Risograph Duplicator Cabinet ---
    c.fill_rect(11, 27, 41, 29, pv[0])
    c.fill_rect(3, 25, 11, 27, pv[0])  # subtle shadow under overhanging left catch tray

    # --- 2. Four Heavy Swivel Casters at Base of Machine (y=27..29) ---
    for cx in (14, 37):
        c.hline(cx, cx + 1, 27, st[4])
        c.fill_rect(cx, 28, cx + 1, 29, ku[1])
        c.set(cx, 28, ku[3])

    # --- 3. Left Projecting Metal Catch-Tray Piled with Freshly Printed B4 Exam Sheets! (x=2..12, y=13..23) ---
    # Angled dark-grey steel catch-tray bed & end-stop lip (排紙トレイ)
    c.fill_rect(2, 16, 12, 22, ku[2])
    c.stroke_rect(2, 16, 12, 22, ku[0])
    c.vline(2, 15, 22, st[4])          # raised left paper-stopper wire/lip
    c.hline(3, 12, 22, ku[1])          # tray underside thickness
    c.line(5, 23, 12, 25, st[2])       # diagonal under-tray support bracket

    # Thick Crisp Stack of Freshly Printed White B4 Exam Handouts in Output Tray! (x=4..12, y=14..21)
    c.fill_rect(4, 18, 12, 21, cw[3])  # thick layered ream front edge
    c.hline(4, 12, 19, wh[5])          # paper sheet strata highlight
    c.hline(4, 12, 20, cw[4])
    c.fill_rect(4, 14, 12, 18, wh[6])  # 3/4 top printed B4 exam sheet!
    c.stroke_rect(4, 14, 12, 18, cw[2])
    c.fill_rect(5, 15, 11, 17, wh[6])
    # Tiny crisp black/grey printed exam columns & geometry box on top sheet
    c.hline(6, 10, 15, st[3])
    c.hline(6, 8, 16, st[4])
    c.hline(6, 10, 17, st[4])
    c.fill_rect(9, 16, 10, 17, st[3])  # printed figure diagram on exam sheet

    # --- 4. Right Fold-Out Master Paper Feed Tray with Blank White B4 Stack (x=39..46, y=11..18) ---
    c.fill_rect(39, 13, 46, 18, sn[3])
    c.stroke_rect(39, 13, 46, 18, sn[1])
    c.hline(40, 45, 17, sn[2])
    # Fresh blank white B4 paper stack feeding into right slot (x=39..44, y=11..16)
    c.fill_rect(39, 11, 44, 15, wh[6])
    c.hline(39, 44, 15, cw[3])
    c.vline(44, 11, 15, cw[4])
    c.hline(40, 43, 13, st[4])         # green/metal side paper-guide slider

    # --- 5. Main Boxy Beige-Grey Risograph Duplicator Body (x=12..39, y=4..27) ---
    # Upper Scanner / Platen Lid in 3/4 Perspective (x=12..39, y=4..12)
    # 7px 3/4 flat putty-beige top lid (y=4..10) + 1px front bevel (y=11) + dark scanner platen seam (y=12)
    _draw_top_plane(
        c,
        12,
        4,
        39,
        12,
        out=sn[1],
        dk=kn[2],
        md=kn[3],
        lt=cr[5],
        hi=cr[6],
        eave=ku[1],
    )
    # ADF / Original document feeder raised pad on left-center of lid (x=14..28, y=3..8)
    c.fill_rect(14, 3, 28, 8, cr[5])
    c.stroke_rect(14, 3, 28, 8, sn[2])
    c.hline(15, 27, 4, cr[6])
    c.fill_rect(15, 5, 25, 7, kn[4])
    c.vline(26, 4, 7, sn[3])           # ADF document feed throat

    # Operator Control Panel along front-right of 3/4 top deck (x=29..38, y=8..10)
    c.fill_rect(29, 8, 38, 10, ib[2])
    c.fill_rect(30, 8, 33, 9, tl[5])   # glowing green/cyan print-count LCD ("150")
    c.set(35, 9, gr[4])                # bright green START key!
    c.set(37, 9, rd[4])                # red STOP/RESET key!
    c.set(34, 9, og[4])                # master-make amber button

    # --- 6. Front Two-Tone Beige & Slate-Grey Duplicator Chassis (x=12..39, y=13..27) ---
    c.fill_rect(12, 13, 39, 27, kn[3])
    c.stroke_rect(12, 13, 39, 27, sn[1])
    c.vline(13, 13, 26, cr[6])         # left vertical highlight edge
    c.vline(38, 13, 26, sn[3])         # right vertical shade edge

    # Upper front slate-grey control fascia band (x=13..38, y=13..15)
    c.fill_rect(13, 13, 38, 15, ib[3])
    c.hline(13, 38, 15, sn[1])
    c.hline(15, 19, 14, wh[6])         # crisp RISO / brand badge strip
    c.set(36, 14, gr[4])               # ready status LED

    # Center Double-Door Master Drum & Ink Cartridge Bay (x=17..34, y=16..24)
    c.fill_rect(17, 16, 34, 24, ib[4])
    c.stroke_rect(17, 16, 34, 24, sn[1])
    c.vline(25, 16, 24, sn[1])         # double-door vertical seam
    c.vline(26, 17, 23, ib[5])
    # Recessed dark vertical finger pulls & internal rotary drum window accent
    c.fill_rect(23, 19, 24, 21, ku[1])
    c.fill_rect(27, 19, 28, 21, ku[1])
    # Paper exit slot on left wall feeding into output tray (x=12..13, y=16..18)
    c.fill_rect(12, 16, 13, 18, ku[0])
    # Cooling louver vents on lower-left panel (x=14..15, y=18..22)
    for vy in (18, 20, 22):
        c.hline(14, 15, vy, sn[2])

    # Lower Paper Supply Base Plinth & B4 Size Indicator (x=13..38, y=25..26)
    c.fill_rect(13, 25, 38, 26, ib[2])
    c.fill_rect(18, 25, 21, 26, wh[6])  # crisp white "B4" tray label tag
    c.set(19, 25, bl[3])

    c.save("jp-j08-mimeograph-copier")


# ==============================================================================
# 3. jp-j08-staff-mailbox-wall (48x48, 3x3, Class A)
# Tall wooden faculty room pigeonhole organizer labeled by class holding colored
# attendance binders, chalk boxes and notice envelopes.
# ==============================================================================
def gen_staff_mailbox_wall() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    yl = P["yellow"]
    pk = P["pink"]
    tl = P["teal"]
    st = P["steel"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Faculty Pigeonhole Cabinet ---
    c.fill_rect(4, 44, 44, 46, pv[0])
    c.vline(44, 9, 45, pv[0])

    # --- 2. Class A 3/4 Warm Wooden Cabinet Roof (7px top plane y=4..10 + bevel y=11 + eave y=12) ---
    _draw_top_plane(
        c,
        4,
        4,
        43,
        12,
        out=dw[0],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=dw[1],
        grain=True,
    )

    # Small Faculty Supplies Resting on Top of Cabinet Roof (y=1..7, adds crisp 3/4 silhouette!)
    # Left: White bulk chalk carton box ("白墨 CHALK", x=7..15, y=2..7)
    c.hline(7, 15, 7, cd[3])
    c.fill_rect(7, 2, 15, 6, wh[6])
    c.stroke_rect(7, 2, 15, 6, cw[2])
    c.hline(8, 14, 3, cw[5])           # 3/4 lid top plane
    c.hline(8, 14, 5, bl[4])           # classic blue stripe on Japanese chalk carton!
    # Right: Wooden class-key / megaphone / bell tray + brass handbell (x=33..40, y=2..7)
    c.fill_rect(33, 4, 40, 7, wd[4])
    c.stroke_rect(33, 4, 40, 7, dw[1])
    c.hline(34, 39, 5, cd[5])
    c.fill_rect(35, 2, 37, 4, yl[4])   # small brass chime bell on top
    c.set(36, 1, dw[2])                # bell wooden handle tip

    # --- 3. Main Wooden Pigeonhole Cabinet Body (x=4..43, y=13..44) ---
    c.fill_rect(4, 13, 43, 44, wd[4])
    c.stroke_rect(4, 13, 43, 44, dw[0])
    c.vline(5, 13, 43, cd[5])          # left outer oakstile highlight
    c.vline(42, 13, 43, wd[2])         # right outer oakstile shade

    # --- 4. 3x3 Class Pigeonhole Grid (1年 / 2年 / 3年 x A/B/C組, x=6..41, y=13..36) ---
    # Column ranges: Col 0 (x=6..16), Col 1 (x=18..29), Col 2 (x=31..41)
    # Vertical wooden dividers at x=17 and x=30
    col_ranges = [(6, 16), (18, 29), (31, 41)]
    # Row ranges (each 8px tall: 2px class header label bar + 5px deep cubby + 1px wooden shelf):
    # Row 0 (1st Grade - Red pip): y=13..20
    # Row 1 (2nd Grade - Blue pip): y=21..28
    # Row 2 (3rd Grade - Green pip): y=29..36
    grade_colors = [rd[4], bl[4], gr[4]]

    # Per-cubby contents specification so every class pigeonhole looks distinct & lived-in!
    # (binder_ramp_1, binder_ramp_2, extra_type)
    cubby_specs = [
        # Row 0 (1-A, 1-B, 1-C)
        (nv, rd, "chalk_yl"),
        (nv, bl, "envelope"),
        (gr, nv, "chalk_pk"),
        # Row 1 (2-A, 2-B, 2-C)
        (rd, nv, "envelope"),
        (bl, tl, "chalk_wh"),
        (nv, rd, "papers"),
        # Row 2 (3-A, 3-B, 3-C)
        (gr, bl, "chalk_yl"),
        (nv, gr, "envelope"),
        (rd, nv, "chalk_pk"),
    ]

    for r_idx in range(3):
        ry = 13 + r_idx * 8
        g_pip = grade_colors[r_idx]
        # Wooden horizontal header rail (ry..ry+1) & bottom shelf (ry+7)
        c.hline(6, 41, ry, wd[3])
        c.hline(6, 41, ry + 1, cd[4])
        c.hline(6, 41, ry + 7, cd[5])  # bright wooden shelf front edge

        for c_idx, (cx1, cx2) in enumerate(col_ranges):
            spec_idx = r_idx * 3 + c_idx
            b1, b2, extra = cubby_specs[spec_idx]

            # Crisp white class label tag ("1-A", "1-B"...) centered on wooden header rail!
            lx1 = cx1 + 2
            lx2 = cx2 - 2
            c.hline(lx1, lx2, ry, wh[6])
            c.set(lx1, ry, g_pip)      # grade color indicator pip!
            c.set(lx1 + 2, ry, st[3])  # class letter tick
            c.set(lx2 - 1, ry, st[3])

            # Deep recessed dark 3/4 cubby hole interior (ry+2..ry+6)
            c.fill_rect(cx1, ry + 2, cx2, ry + 6, dw[0])
            c.hline(cx1, cx2, ry + 6, wd[2])  # inner cubby floor depth

            # (1) Left side of cubby: Upright/slanted Class Attendance Binders (出席簿, cx1+1..cx1+4)
            c.fill_rect(cx1 + 1, ry + 2, cx1 + 2, ry + 6, b1[3])
            c.set(cx1 + 1, ry + 2, cr[6])     # 1px top page edge in 3/4!
            c.set(cx1 + 1, ry + 4, wh[6])     # white spine title sticker!

            c.fill_rect(cx1 + 3, ry + 2, cx1 + 4, ry + 6, b2[4])
            c.set(cx1 + 3, ry + 2, wh[5])
            c.set(cx1 + 4, ry + 4, wh[6])

            # (2) Right side of cubby: Chalk Boxes & Kraft Notice Envelopes!
            if extra == "chalk_yl":
                # Small yellow chalk box sitting on cubby floor
                c.fill_rect(cx1 + 6, ry + 4, cx2 - 1, ry + 6, yl[4])
                c.hline(cx1 + 6, cx2 - 1, ry + 4, wh[6])
            elif extra == "chalk_pk":
                # Pink/white color chalk box
                c.fill_rect(cx1 + 6, ry + 4, cx2 - 1, ry + 6, pk[4])
                c.hline(cx1 + 6, cx2 - 1, ry + 4, wh[6])
            elif extra == "chalk_wh":
                # Blue-striped white chalk box
                c.fill_rect(cx1 + 6, ry + 4, cx2 - 1, ry + 6, wh[6])
                c.hline(cx1 + 6, cx2 - 1, ry + 5, bl[4])
            elif extra == "envelope":
                # Tan kraft PTA/faculty notice envelope (茶封筒) sticking slightly out over shelf edge!
                c.fill_rect(cx1 + 6, ry + 3, cx2 - 1, ry + 6, cr[4])
                c.hline(cx1 + 6, cx2 - 1, ry + 3, cr[6])
                c.set(cx1 + 7, ry + 5, rd[3])  # tiny red urgent/seal dot
            elif extra == "papers":
                # Flat stack of white class handouts tucked in cubby
                c.fill_rect(cx1 + 6, ry + 4, cx2 - 1, ry + 6, wh[6])
                c.hline(cx1 + 6, cx2 - 1, ry + 6, cw[3])

    # Vertical wooden dividers drawn crisp & continuous across pigeonhole section (x=17 and x=30)
    for vx in (17, 30):
        c.vline(vx, 13, 36, cd[4])
        c.set(vx, 13, wd[2])

    # --- 5. Lower Sliding Wooden Storage Cupboard Base (x=6..41, y=37..43) ---
    c.hline(5, 42, 37, dw[1])
    # Left sliding door (x=6..23, y=38..42) & Right sliding door (x=24..41, y=38..42)
    c.fill_rect(6, 38, 23, 42, wd[3])
    c.stroke_rect(6, 38, 23, 42, dw[1])
    c.fill_rect(24, 38, 41, 42, cd[3])
    c.stroke_rect(24, 38, 41, 42, dw[1])
    c.hline(7, 22, 38, cd[4])
    c.hline(25, 40, 38, cd[5])
    # Recessed oval wooden sliding-door finger pulls
    c.vline(21, 39, 41, dw[0])
    c.vline(26, 39, 41, dw[0])
    # Bottom plinth kickboard (y=43..44)
    c.hline(5, 42, 43, dw[2])
    c.hline(4, 43, 44, dw[0])

    c.save("jp-j08-staff-mailbox-wall")


# ==============================================================================
# 4. jp-j08-library-shelf-tall (48x48, 3x3, Class A)
# Tall warm-oak school library bookshelf packed tightly with colorful hardcover
# novels, encyclopedias and white classification header labels.
# ==============================================================================
def gen_library_shelf_tall() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    og = P["orange"]
    pk = P["pink"]
    st = P["steel"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Heavy Oak Bookcase ---
    c.fill_rect(4, 44, 44, 46, pv[0])
    c.vline(44, 9, 45, pv[0])

    # --- 2. Class A 3/4 Warm-Oak Bookcase Crown Top (7px top plane y=3..9 + bevel y=10 + eave y=11) ---
    _draw_top_plane(
        c,
        4,
        3,
        43,
        11,
        out=dw[0],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=dw[1],
        grain=True,
    )

    # --- 3. Main Warm-Oak Double-Bay Bookcase Frame (x=4..43, y=12..44) ---
    c.fill_rect(4, 12, 43, 44, cd[4])
    c.stroke_rect(4, 12, 43, 44, dw[0])
    # Outer vertical oak pillars (left x=4..5, center divider x=23..24, right x=42..43)
    c.vline(5, 12, 43, cd[6])
    c.vline(42, 12, 43, wd[3])

    # Upper Oak Fascia Band (y=12..14) with Crisp White Classification Header Plates!
    # ("900 文学" on left bay, "400 自然科学 / 百科" on right bay)
    c.fill_rect(6, 12, 41, 14, wd[4])
    # Left white classification sign plate (x=9..19, y=12..13)
    c.fill_rect(9, 12, 19, 13, wh[6])
    c.fill_rect(9, 12, 11, 13, rd[4])   # red category number block ("913")
    c.hline(13, 18, 12, st[2])          # crisp kanji label ticks
    # Right white classification sign plate (x=28..38, y=12..13)
    c.fill_rect(28, 12, 38, 13, wh[6])
    c.fill_rect(28, 12, 30, 13, bl[4])  # blue category number block ("031")
    c.hline(32, 37, 12, st[2])

    # --- 4. Helper to Populate a Rich 3/4 Shelf Bay with Tightly Packed Books! ---
    def populate_book_bay(bx1: int, bx2: int, sy1: int, sy2: int, pattern: list[tuple[int, int, list[RGBA], RGBA]]) -> None:
        """
        Draws dark 3/4 upper shelf recess + tightly packed books with 1px 3/4 top page edge
        and vertical spine shading + shelf edge below.
        pattern entries: (width, top_drop, color_ramp, band_color)
        """
        # Dark recessed oak back wall inside shelf bay
        c.fill_rect(bx1, sy1, bx2, sy2, dw[0])
        c.hline(bx1, bx2, sy1, dw[1])

        cur_x = bx1
        for bw, drop, ramp, band_c in pattern:
            if cur_x > bx2:
                break
            ex = min(bx2, cur_x + bw - 1)
            b_top = sy1 + 1 + drop
            # 1px 3/4 top page-block thickness (vital view34-pairs bookshelf cue!)
            c.hline(cur_x, ex, b_top, cr[6] if drop % 2 == 0 else wh[5])
            # Vertical hardcover spine body (b_top+1 .. sy2)
            for x in range(cur_x, ex + 1):
                spine_c = ramp[4] if (x == cur_x and bw >= 2) else ramp[3]
                if bw >= 3 and x == ex:
                    spine_c = ramp[2]
                c.vline(x, b_top + 1, sy2, spine_c)
            # Spine title/volume band & white library call-number sticker near bottom!
            if sy2 - b_top >= 5:
                c.hline(cur_x, ex, b_top + 2, band_c)
                c.set(cur_x, sy2 - 1, wh[6])  # tiny white call-number spine label!
            cur_x = ex + 1

    # Three Tall Shelf Tiers:
    # Tier 1: y=15..22 (oak shelf at y=23..24)
    # Tier 2: y=25..32 (oak shelf at y=33..34)
    # Tier 3: y=35..41 (oak bottom shelf & plinth at y=42..44)

    # --- TIER 1 (y=15..22): Colorful Hardcover Novels & Literature Series ---
    populate_book_bay(
        6,
        22,
        15,
        22,
        [
            (2, 1, rd, yl[4]),
            (2, 1, mp, wh[6]),
            (3, 0, nv, yl[5]),
            (2, 1, gr, wh[6]),
            (1, 0, wh, rd[4]),   # protruding white shelf-classification divider card!
            (2, 1, bl, cw[5]),
            (2, 2, og, wh[6]),
            (3, 1, tl, cr[6]),
        ],
    )
    populate_book_bay(
        25,
        41,
        15,
        22,
        [
            (3, 0, bl, wh[6]),
            (2, 1, pk, wh[6]),
            (2, 1, yl, dw[2]),
            (2, 0, nv, yl[4]),
            (2, 1, rd, cr[6]),
            (1, 0, wh, bl[4]),   # white classification divider tab!
            (3, 1, gr, yl[5]),
            (2, 2, fw, wh[6]),
        ],
    )

    # Oak Shelf 1 (y=23..24)
    c.hline(6, 41, 23, cd[6])
    c.hline(6, 41, 24, wd[3])

    # --- TIER 2 (y=25..32): Matching Multi-Volume Encyclopedias & Dictionaries! ---
    # Left Bay: Matching 5-volume Crimson & Gold Encyclopedia Set + Green/Blue Reference Books
    populate_book_bay(
        6,
        22,
        25,
        32,
        [
            (3, 0, mp, yl[5]),
            (3, 0, mp, yl[5]),
            (3, 0, mp, yl[5]),
            (3, 0, mp, yl[5]),
            (1, 0, wh, rd[4]),   # white classification tab
            (2, 1, tl, wh[6]),
            (2, 1, nv, cw[5]),
        ],
    )
    # Right Bay: Matching 4-volume Navy & Gold World Encyclopedia + Leaning Book & Grey Bookend!
    populate_book_bay(
        25,
        36,
        25,
        32,
        [
            (3, 0, nv, yl[4]),
            (3, 0, nv, yl[4]),
            (3, 0, nv, yl[4]),
            (3, 0, nv, yl[4]),
        ],
    )
    # Dark cav + slightly leaning green book & steel L-bookend on right end of Tier 2 (x=37..41, y=25..32)
    c.fill_rect(37, 25, 41, 32, dw[0])
    c.line(37, 27, 39, 32, gr[4])
    c.line(38, 27, 40, 32, gr[3])
    c.set(37, 26, cr[6])
    c.vline(40, 29, 32, st[5])         # grey metal L-bookend!

    # Oak Shelf 2 (y=33..34)
    c.hline(6, 41, 33, cd[6])
    c.hline(6, 41, 34, wd[3])

    # --- TIER 3 (y=35..41): Heavy Oversized Atlases, Artbooks & Hardcovers ---
    populate_book_bay(
        6,
        22,
        35,
        41,
        [
            (3, 0, dw, yl[4]),
            (3, 0, gr, wh[6]),
            (2, 1, og, cr[6]),
            (3, 0, bl, yl[5]),
            (3, 0, rd, wh[6]),
            (3, 1, fw, cr[6]),
        ],
    )
    populate_book_bay(
        25,
        41,
        35,
        41,
        [
            (3, 0, tl, yl[5]),
            (3, 0, tl, yl[5]),
            (2, 1, pk, wh[6]),
            (3, 0, nv, cw[5]),
            (3, 0, mp, yl[4]),
            (3, 1, cd, wh[6]),
        ],
    )

    # Center Vertical Oak Divider Pillar drawn continuous (x=23..24, y=12..42)
    c.vline(23, 12, 42, cd[5])
    c.vline(24, 12, 42, wd[3])

    # Bottom Oak Shelf & Solid Plinth Base (y=42..44)
    c.hline(6, 41, 42, cd[6])
    c.hline(5, 42, 43, wd[3])
    c.hline(4, 43, 44, dw[0])

    c.save("jp-j08-library-shelf-tall")


# ==============================================================================
# 5. jp-j08-library-reading-tb (64x32, 4x2, Class B)
# Long wooden library study table topped with two classic emerald-shade reading
# lamps, open reference books and four wooden chairs neatly tucked. NO people.
# ==============================================================================
def gen_library_reading_tb() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Long Study Table & 4 Tucked Oak Chairs ---
    c.fill_rect(4, 27, 59, 29, pv[0])
    c.fill_rect(12, 28, 24, 30, pv[0])
    c.fill_rect(39, 28, 51, 30, pv[0])

    # --- 2. Two Back Wooden Library Chairs Tucked Behind Table (x=13..23 & x=40..50, y=2..8) ---
    for cx1 in (13, 40):
        cx2 = cx1 + 10
        # Warm oak chair backrest top rail with 2px 3/4 top edge + vertical slats (NO people!)
        c.fill_rect(cx1, 2, cx2, 8, wd[4])
        c.stroke_rect(cx1, 2, cx2, 8, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 3, cd[6])  # 3/4 top rail highlight
        c.hline(cx1 + 1, cx2 - 1, 4, cd[4])
        # Open gaps between vertical oak backrest slats
        for gx in (cx1 + 3, cx1 + 5, cx1 + 7):
            c.vline(gx, 5, 7, dw[1])

    # --- 3. Table Under-Frame, Stretcher Rail & Corner Oak Legs (x=5..58, y=19..28) ---
    # Recessed dark oak under-table apron & center stretcher beam
    c.fill_rect(8, 19, 55, 21, dw[1])
    c.hline(8, 55, 24, wd[2])          # horizontal footrest stretcher bar
    # Back inner table legs glimpsed in 3/4 depth (x=9..10 & x=53..54, y=21..26)
    for blx in (9, 53):
        c.fill_rect(blx, 21, blx + 1, 26, dw[2])

    # Sturdy square front oak corner legs (x=5..7 and x=56..58, y=19..28)
    for flx in (5, 56):
        c.fill_rect(flx, 19, flx + 2, 28, wd[4])
        c.vline(flx, 19, 28, dw[0])
        c.vline(flx + 1, 19, 27, cd[5])
        c.vline(flx + 2, 19, 28, dw[1])
        c.hline(flx, flx + 2, 28, dw[0])

    # --- 4. Long Warm-Oak 3/4 Library Study Tabletop (x=4..59, y=8..18) ---
    # 9px 3/4 top surface (y=8..16) + 1px bright oak bevel (y=17) + 1px overhang shadow (y=18)
    _draw_top_plane(
        c,
        4,
        8,
        59,
        18,
        out=dw[0],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=dw[1],
        grain=True,
    )
    # Recessed brass/dark-wood central library divider strip running along middle of table (y=11)
    c.hline(8, 55, 11, wd[3])

    # --- 5. Hero Tabletop Props: Twin Emerald Banker's Lamps & Open Reference Books! ---
    # Warm golden reading-light glow pools cast onto oak tabletop around both lamps
    c.fill_rect(14, 10, 24, 15, cd[6])
    c.fill_rect(38, 10, 48, 15, cd[6])

    # (A) Open Illustrated Reference Encyclopedia on Left Seat Zone (x=11..19, y=11..15)
    c.fill_rect(11, 11, 19, 15, nv[2])  # dark navy hardcover binding edge
    c.fill_rect(12, 11, 15, 14, wh[6])  # left open white page
    c.fill_rect(16, 11, 18, 14, cr[6])  # right open page
    c.vline(15, 11, 14, cw[3])          # center spine gutter
    c.hline(13, 14, 12, cw[3])          # text lines
    c.fill_rect(16, 12, 17, 13, bl[4])  # color map/diagram plate
    c.vline(14, 14, 15, rd[4])          # tiny red ribbon bookmark!

    # (B) Center Stack of Thick Hardcover Dictionaries (x=28..35, y=9..14)
    c.fill_rect(28, 11, 35, 14, rd[3])
    c.hline(28, 35, 13, cr[6])          # page block edge
    c.fill_rect(29, 9, 34, 11, nv[3])
    c.hline(29, 34, 9, nv[5])           # 3/4 top cover highlight
    c.hline(29, 34, 11, wh[6])          # page block edge

    # (C) Open Study Notebook & Pencil on Right Seat Zone (x=45..53, y=11..15)
    c.fill_rect(45, 11, 52, 15, gr[2])
    c.fill_rect(46, 11, 48, 14, wh[6])
    c.fill_rect(49, 11, 51, 14, wh[5])
    c.vline(48, 11, 14, cw[3])
    c.hline(46, 47, 12, cw[3])
    c.hline(50, 51, 13, cw[3])
    c.line(53, 12, 54, 14, yl[4])       # wooden pencil resting beside notebook

    # (D) TWO ICONIC EMERALD-SHADE BANKER'S READING LAMPS (エメラルド読書灯)!
    # Placed symmetrically at x=20..26 and x=37..43 (y=5..13)
    for lx in (20, 37):
        # Weighted round brass lamp base on desktop (y=11..13)
        c.fill_rect(lx + 1, 12, lx + 5, 13, yl[2])
        c.hline(lx + 2, lx + 4, 11, yl[4])
        # Brass vertical stem (y=9..11)
        c.vline(lx + 3, 9, 11, yl[5])
        # Warm golden incandescent bulb glow peeking just under emerald glass hood (y=9)
        c.hline(lx + 1, lx + 5, 9, yl[5])
        # Rounded cylindrical Emerald-Green Glass Shade (lx..lx+6, y=5..8)
        c.fill_rect(lx, 5, lx + 6, 8, gr[3])
        c.stroke_rect(lx, 5, lx + 6, 8, gr[1])
        c.hline(lx + 1, lx + 5, 5, gr[5])  # bright emerald glass top highlight!
        c.hline(lx + 1, lx + 5, 6, tl[4])  # rich translucent emerald body
        c.hline(lx + 2, lx + 3, 6, wh[6])  # crisp glass specular glint!
        c.hline(lx + 1, lx + 5, 7, gr[3])
        # Brass side end-caps holding glass shade
        c.vline(lx, 6, 7, yl[4])
        c.vline(lx + 6, 6, 7, yl[3])

    # --- 6. Two Front Wooden Library Chairs Neatly Tucked Along South Edge (x=13..23 & x=40..50, y=18..29) ---
    # Viewed from behind in 3/4: backrest top rail sits cleanly at y=18..19 (never blocking desktop props!)
    for cx1 in (13, 40):
        cx2 = cx1 + 10
        # Chair backrest top rail (y=18..19)
        c.fill_rect(cx1, 18, cx2, 19, cd[5])
        c.stroke_rect(cx1, 18, cx2, 24, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 18, cd[6])  # 3/4 top rail highlight
        # Vertical slatted oak backrest (y=20..23)
        c.fill_rect(cx1 + 1, 20, cx2 - 1, 23, wd[4])
        for gx in (cx1 + 3, cx1 + 5, cx1 + 7):
            c.vline(gx, 20, 22, dw[1])        # open slat gaps showing dark under-table shadow
        # Chair seat rim & four legs reaching y=28..29
        c.hline(cx1 + 1, cx2 - 1, 24, cd[4])
        # Inner/front chair legs slightly higher in 3/4 (y=25..27)
        c.vline(cx1 + 2, 25, 27, dw[2])
        c.vline(cx2 - 2, 25, 27, dw[2])
        # Outer/back chair legs closest to viewer reaching y=25..29
        c.fill_rect(cx1, 25, cx1 + 1, 29, wd[4])
        c.vline(cx1, 25, 29, dw[0])
        c.fill_rect(cx2 - 1, 25, cx2, 29, wd[3])
        c.vline(cx2, 25, 29, dw[0])

    c.save("jp-j08-library-reading-tb")


# ==============================================================================
# 6. jp-j08-library-counter-un (48x32, 3x2, Class B)
# Unmanned wooden school library checkout desk with barcode scanner, book-return
# bin, date stamp, library card tray and monitor. NO people.
# ==============================================================================
def gen_library_counter_un() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    pk = P["pink"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Library Circulation Counter ---
    c.fill_rect(3, 27, 45, 29, pv[0])
    c.vline(45, 13, 28, pv[0])

    # --- 2. Warm-Oak Checkout Counter Front Body & Book-Return Drop Bin (x=3..44, y=18..28) ---
    c.fill_rect(3, 18, 44, 28, wd[4])
    c.stroke_rect(3, 18, 44, 28, dw[0])
    c.vline(4, 18, 27, cd[5])
    c.vline(43, 18, 27, wd[2])

    # Left & Center Classic Recessed Oak Wainscot Panels (x=6..16 and x=18..28, y=19..26)
    for px1, px2 in ((6, 16), (18, 28)):
        c.fill_rect(px1, 19, px2, 26, cd[4])
        c.stroke_rect(px1, 19, px2, 26, dw[1])
        c.hline(px1 + 1, px2 - 1, 20, wd[3])
        c.vline(px1 + 1, 20, 25, wd[3])

    # Right Built-In Book-Return Drop Bin Cabinet (返却ポスト, x=30..42, y=18..27)
    c.vline(29, 18, 27, dw[0])
    c.fill_rect(30, 18, 42, 26, cd[3])
    # Crisp white "返却口 / RETURN" label plate above slot (x=33..39, y=19)
    c.hline(33, 39, 19, wh[6])
    c.set(34, 19, gr[3])
    # Brushed stainless-steel book-drop mail slot & dark chute opening (x=32..40, y=21..23)
    c.fill_rect(32, 21, 40, 23, st[4])
    c.stroke_rect(32, 21, 40, 23, ku[1])
    c.hline(33, 39, 21, st[6])         # chrome upper slot lip
    c.hline(33, 39, 22, ku[0])         # dark book-drop slot opening!
    # Lower return-bin retrieval door seam & tiny lock
    c.stroke_rect(32, 24, 40, 26, dw[1])
    c.set(39, 25, st[5])

    # Recessed dark oak toe-kick plinth along bottom (y=27..28)
    c.hline(4, 43, 27, dw[2])
    c.hline(3, 44, 28, dw[0])

    # --- 3. Deep 3/4 Warm-Oak Checkout Countertop (x=3..44, y=8..17) ---
    # 8px 3/4 top surface (y=8..15) + 1px bright oak bevel (y=16) + 1px overhang shadow (y=17)
    _draw_top_plane(
        c,
        3,
        8,
        44,
        17,
        out=dw[0],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=dw[1],
        grain=True,
    )

    # --- 4. Unmanned Self-Checkout Props on Countertop (Class B — Slim LCD Monitor, Scanner, Stamp, Card Tray!) ---
    # (A) Left: Slim Flat LCD Library Self-Checkout Monitor (x=5..14, y=3..13)
    # Monitor stand foot on counter (x=8..11, y=12..13)
    c.fill_rect(8, 12, 11, 13, ku[2])
    c.vline(9, 11, 12, ku[3])
    # Class B slim 1-2px flat monitor bezel (NO thick CRT brow!)
    c.fill_rect(5, 3, 14, 11, ku[1])
    c.hline(6, 13, 3, ku[4])           # slim 1px top bezel highlight
    # Glowing sky-blue library self-checkout screen UI (x=6..13, y=4..10)
    c.fill_rect(6, 4, 13, 10, gl[5])
    c.hline(6, 13, 4, bl[3])           # blue header bar
    c.fill_rect(7, 6, 10, 9, wh[6])    # white book-scan dialog box
    c.fill_rect(11, 6, 12, 8, gr[4])   # green "OK" scan button on screen

    # (B) Left-Center: Handheld Barcode Scanner on Gooseneck Cradle! (バーコードリーダー, x=15..19, y=7..14)
    c.fill_rect(16, 12, 19, 14, ku[2])  # weighted scanner cradle base
    c.vline(18, 9, 12, ku[3])           # flexible stand neck
    c.fill_rect(15, 7, 18, 9, ku[1])    # scanner gun head angled down-left
    c.hline(15, 17, 7, ku[4])           # glossy scanner top highlight
    c.set(15, 10, rd[4])                # red laser scan beam dot hitting counter!
    c.set(16, 11, rd[5])

    # (C) Center: Wooden Library Card Index Box (貸出カード箱, x=21..27, y=9..14)
    c.fill_rect(21, 10, 27, 14, wd[3])
    c.stroke_rect(21, 9, 27, 14, dw[1])
    # Colorful tabbed library borrower cards packed front-to-back inside wooden tray!
    c.hline(22, 26, 9, pk[5])           # pink card tab
    c.hline(22, 26, 10, wh[6])          # white card
    c.hline(22, 26, 11, bl[5])          # pale-blue card tab
    c.hline(22, 26, 12, cr[6])          # cream due-date card
    c.hline(22, 26, 13, cd[5])          # front wooden rim of tray

    # (D) Center-Right: Classic Rotary Date Stamp & Open Ink Pad! (日付印・スタンプ台, x=29..34, y=8..14)
    # Open blue/red metal stamp pad box (x=29..32, y=11..14)
    c.fill_rect(29, 11, 32, 14, cw[5])
    c.stroke_rect(29, 11, 32, 14, st[2])
    c.fill_rect(30, 12, 31, 13, bl[3])  # blue stamp ink pad
    # Upright rotary date stamp standing beside pad (x=33..34, y=8..13)
    c.fill_rect(33, 11, 34, 13, st[5])  # chrome stamp frame cage
    c.vline(33, 8, 10, rd[3])           # classic red/maroon wooden stamp knob handle!
    c.set(34, 8, dw[2])

    # (E) Far Right above Return Bin: Returned Books Stack & "無人貸出" Acrylic Sign (x=36..42, y=6..14)
    # Small upright white/green instruction tent card at back-right (x=36..40, y=6..10)
    c.fill_rect(36, 6, 40, 10, wh[6])
    c.stroke_rect(36, 6, 40, 10, cw[2])
    c.hline(37, 39, 7, gr[4])          # green "SELF" header stripe
    c.hline(37, 39, 9, st[3])
    # Two returned hardcover books stacked neatly at front-right corner (x=36..42, y=11..15)
    c.fill_rect(36, 11, 42, 13, rd[4])
    c.hline(36, 42, 13, wh[6])         # white page thickness
    c.hline(36, 42, 14, bl[3])         # bottom blue book spine

    c.save("jp-j08-library-counter-un")


# ==============================================================================
# 7. jp-j08-book-return-cart (32x32, 2x2, Class B)
# Wheeled pale-grey steel two-shelf library book return trolley slanted with
# neatly lined colorful returned books.
# ==============================================================================
def gen_book_return_cart() -> None:
    c = Canvas(32, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    st = P["steel"]
    ib = P["ibushi"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    og = P["orange"]
    pk = P["pink"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under 4-Caster Book Return Trolley ---
    c.fill_rect(5, 27, 27, 29, pv[0])

    # --- 2. Back Frame Posts & Back Swivel Casters (3/4 Depth Offset, y=6..26) ---
    for bx in (7, 24):
        c.vline(bx, 6, 24, st[3])
        c.fill_rect(bx, 25, bx + 1, 26, ku[2])  # back casters higher in Y!

    # --- 3. Lower Slanted Steel V-Shelf & Oversized Returned Books (x=6..25, y=16..25) ---
    # Angled back stop plate of lower shelf (y=16..23)
    c.fill_rect(6, 16, 25, 23, ib[2])
    c.hline(6, 25, 16, st[4])

    # Books lined on lower slanted shelf (x=7..24, y=17..23):
    # Left half: thick oversized encyclopedias & artbooks with 1-2px slanted 3/4 top page edge!
    lower_books = [
        (7, 8, nv, yl[4], 0),
        (9, 10, nv, yl[4], 0),
        (11, 12, mp, wh[6], 0),
        (13, 14, gr, yl[5], 1),
        (15, 16, tl, wh[6], 1),
    ]
    for x1, x2, ramp, band_c, drop in lower_books:
        ty = 17 + drop
        c.hline(x1, x2, ty, cr[6])          # slanted 3/4 book top pages
        c.vline(x1, ty + 1, 23, ramp[4])
        c.vline(x2, ty + 1, 23, ramp[3])
        c.hline(x1, x2, ty + 2, band_c)
        c.set(x1, 22, wh[6])                # white library spine label!

    # Right half of lower shelf: neat flat stack of returned magazines/atlases (x=18..24, y=20..23)
    c.fill_rect(18, 20, 24, 21, og[4])
    c.hline(18, 24, 20, wh[6])
    c.fill_rect(18, 22, 24, 23, bl[4])
    c.hline(18, 24, 22, cr[6])

    # Pale-grey enameled steel front lip of lower slanted V-trough (y=23..25)
    c.hline(6, 25, 23, wh[6])               # bright 3/4 shelf lip highlight
    c.hline(6, 25, 24, cw[4])               # front enameled steel lip face
    c.hline(6, 25, 25, st[2])               # bottom shadow edge

    # --- 4. Upper Slanted Steel V-Shelf Packed with Colorful Returned Books! (x=6..25, y=5..15) ---
    # Angled pale-grey steel backplate of upper V-trough (y=5..13)
    c.fill_rect(6, 5, 25, 13, cw[3])
    c.hline(6, 25, 5, st[2])
    c.hline(6, 25, 6, wh[6])                # top edge of slanted steel backplate

    # Tightly lined colorful returned novels & textbooks across upper trough (x=7..21, y=7..13)
    upper_books = [
        (7, 8, rd, yl[5], 0),
        (9, 10, bl, wh[6], 1),
        (11, 11, yl, rd[3], 1),
        (12, 13, gr, wh[6], 0),
        (14, 15, nv, cw[5], 0),
        (16, 17, pk, wh[6], 1),
        (18, 19, tl, yl[4], 0),
    ]
    for x1, x2, ramp, band_c, drop in upper_books:
        ty = 7 + drop
        c.hline(x1, x2, ty, wh[6] if drop == 0 else cr[6])  # 3/4 top page edge!
        c.vline(x1, ty + 1, 13, ramp[4])
        if x2 > x1:
            c.vline(x2, ty + 1, 13, ramp[3])
        c.hline(x1, x2, ty + 2, band_c)
        c.set(x1, 12, wh[6])                # tiny call-number sticker

    # Iconic diagonally leaning book at right end of upper shelf! (x=20..23, y=8..13)
    c.line(20, 8, 22, 13, og[4])
    c.line(21, 8, 23, 13, og[3])
    c.set(20, 7, cr[6])                     # top corner of tilted book

    # Front lip of upper slanted V-trough shelf (y=13..15)
    c.hline(6, 25, 13, wh[6])               # 3/4 front lip highlight
    c.hline(6, 25, 14, cw[4])               # pale-grey steel trough front face
    c.hline(6, 25, 15, st[2])               # under-shelf shadow
    # Tiny white "返却車" label sticker on center of upper steel lip (x=14..17, y=14)
    c.hline(14, 17, 14, wh[6])
    c.set(15, 14, bl[4])

    # --- 5. Pale-Grey Tubular Steel Side End-Frames, Curved Push-Handles & Front Casters ---
    # Left push-handle loop (x=3..4, y=7..12) & Right push-handle loop (x=27..28, y=7..12)
    c.vline(3, 8, 11, cw[5])
    c.set(4, 7, wh[6])
    c.set(4, 12, st[4])
    c.vline(28, 8, 11, st[4])
    c.set(27, 7, wh[6])
    c.set(27, 12, st[3])

    # Front tubular steel vertical corner legs (x=5..6 and x=25..26, y=6..26) + Front Casters (y=27..29)
    for fx in (5, 25):
        c.vline(fx, 6, 26, st[2])
        c.vline(fx + 1, 6, 26, cw[5] if fx == 5 else cw[4])
        c.set(fx + 1, 6, wh[6])             # rounded post top cap
        # Chrome caster bracket + dark rubber wheel
        c.hline(fx, fx + 1, 26, st[5])
        c.fill_rect(fx, 27, fx + 1, 29, ku[1])
        c.set(fx, 27, ku[4])

    c.save("jp-j08-book-return-cart")


# ==============================================================================
# 8. jp-j08-broadcast-console (48x32, 3x2, Class B)
# Japanese school broadcasting club studio console desk with fader mixer board,
# gooseneck desk microphone, glowing ON-AIR sign and CD deck. NO people.
# ==============================================================================
def gen_broadcast_console() -> None:
    c = Canvas(48, 32)
    ku = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Broadcast Studio Desk & Chair ---
    c.fill_rect(3, 27, 45, 29, pv[0])

    # --- 2. Unoccupied Padded Studio Swivel Chair tucked behind Mixer/Center (x=13..23, y=2..8) ---
    c.fill_rect(14, 3, 22, 7, ku[2])
    c.hline(15, 21, 2, ku[0])
    c.hline(15, 21, 3, ku[5])              # 3/4 top cushion rim highlight
    c.vline(14, 3, 7, ku[0])
    c.vline(22, 3, 7, ku[0])
    c.fill_rect(15, 4, 21, 6, ku[3])
    c.fill_rect(17, 7, 19, 8, st[3])       # chair stem
    # Chair armrests
    c.fill_rect(12, 6, 13, 8, ku[2])
    c.fill_rect(23, 6, 24, 8, ku[2])

    # --- 3. Lower Studio Rack Bays (CD/MD Deck + Amp Rack) & Knee-Space (x=4..43, y=19..28) ---
    # Dark recessed knee-space & studio chair 5-star casters (x=16..31, y=19..28)
    c.fill_rect(16, 19, 31, 24, ku[0])
    c.vline(19, 24, 26, st[4])
    c.hline(17, 23, 26, st[4])
    for cx in (17, 20, 23):
        c.fill_rect(cx, 27, cx + 1, 28, ku[1])

    # Left 19-Inch Studio Equipment Rack Bay housing Dual CD/MD Broadcast Deck! (x=4..15, y=19..28)
    c.fill_rect(4, 19, 15, 28, dw[2])
    c.stroke_rect(4, 19, 15, 28, dw[0])
    c.vline(5, 19, 27, wd[4])
    # Rack Unit 1 (y=20..23): Broadcast CD Deck (CDデッキ)
    c.fill_rect(6, 20, 14, 23, ku[1])
    c.hline(7, 10, 21, ku[4])              # CD tray slot line
    c.fill_rect(11, 21, 13, 22, tl[5])     # glowing cyan track time LCD!
    c.set(7, 22, gr[4])                    # green PLAY button LED
    c.set(9, 22, yl[4])                    # amber CUE button LED
    # Rack Unit 2 (y=24..27): Cassette / Chime Generator Unit (チャイム機)
    c.fill_rect(6, 24, 14, 27, st[2])
    c.fill_rect(7, 25, 10, 26, ku[0])      # cassette window
    c.set(12, 25, rd[4])                   # power pilot lamp
    c.set(13, 25, st[6])                   # rotary output knob

    # Right Studio Amp Rack & Hanging Monitor Headphones (x=32..45, y=19..28)
    c.fill_rect(32, 19, 43, 28, dw[2])
    c.stroke_rect(32, 19, 43, 28, dw[0])
    c.vline(33, 19, 27, wd[4])
    # Power Amplifier & Analog VU Meters inside right rack (x=34..41, y=20..27)
    c.fill_rect(34, 20, 41, 23, ku[1])
    c.fill_rect(35, 21, 37, 22, yl[5])     # glowing left VU meter window!
    c.fill_rect(38, 21, 40, 22, yl[5])     # glowing right VU meter window!
    c.fill_rect(34, 24, 41, 27, ku[2])
    c.hline(35, 40, 25, st[4])
    # Studio monitor headphones hanging on side hook of right rack (x=43..45, y=19..24)
    c.set(44, 19, st[5])                   # metal side hook
    c.vline(44, 20, 22, ku[3])             # headband
    c.fill_rect(44, 22, 45, 24, ku[1])     # earcup
    c.set(44, 23, bl[4])                   # studio blue earcup ring

    # --- 4. Deep 3/4 Charcoal-Slate Broadcast Studio Console Desktop with Wood Trim (x=3..44, y=8..18) ---
    # 9px 3/4 matte-charcoal desktop (y=8..16) + warm wood bullnose front edge (y=17) + overhang shadow (y=18)
    _draw_top_plane(
        c,
        3,
        8,
        44,
        18,
        out=ku[0],
        dk=ku[2],
        md=ku[2],
        lt=ku[3],
        hi=ku[4],
        eave=dw[0],
    )
    # Warm walnut padded/wood wrist-rest front bullnose trim along y=16..17!
    c.hline(4, 43, 16, cd[5])
    c.hline(4, 43, 17, wd[3])

    # --- 5. Hero Broadcast Equipment on 3/4 Console Top! ---
    # (A) Left-Center: Multi-Channel Fader Mixing Console Board! (ミキサー卓, x=5..21, y=7..15)
    c.fill_rect(5, 7, 21, 15, ku[1])
    c.stroke_rect(5, 7, 21, 15, ku[0])
    c.hline(6, 20, 7, st[4])               # angled upper meter bridge rim
    # Glowing stereo LED level meter bar across top of mixer (x=7..19, y=8)
    c.hline(7, 13, 8, gr[4])               # green signal LEDs
    c.hline(14, 16, 8, yl[4])              # yellow peak LEDs
    c.hline(17, 18, 8, rd[4])              # red clip LEDs!
    # Row of tiny rotary gain/EQ knobs (y=9..10)
    for kx in range(7, 20, 2):
        c.set(kx, 9, st[5])
        c.set(kx, 10, bl[4] if kx % 4 == 1 else cw[4])
    # 6 Vertical Channel Fader Tracks with Staggered Slider Caps! (y=11..14)
    fader_specs = [
        (7, 12, wh[6]),
        (9, 13, wh[6]),
        (11, 11, wh[6]),
        (13, 12, yl[4]),
        (15, 13, wh[6]),
        (18, 11, rd[4]),   # red MASTER stereo fader on right!
    ]
    for fx, cap_y, cap_c in fader_specs:
        c.vline(fx, 11, 14, ku[0])         # dark vertical fader slot
        c.set(fx, cap_y, cap_c)            # bright fader slider cap!

    # (B) Center-Right: Broadcast Script Sheet & Gooseneck Studio Desk Microphone! (x=23..32, y=4..15)
    # White lunch-broadcast script paper lying in front of mic (放送原稿, x=23..30, y=11..15)
    c.fill_rect(23, 11, 30, 15, wh[6])
    c.vline(30, 11, 15, cw[3])
    c.hline(24, 28, 12, cw[3])
    c.hline(24, 29, 13, cw[3])
    c.hline(24, 27, 14, rd[4])             # red underlined cue line on script!

    # Weighted Desk Microphone Base & Curved Gooseneck Mic (卓上マイク, x=25..31, y=3..10)
    # Silhouetted cleanly in open air above console (no overlap with chair!)
    c.fill_rect(27, 9, 31, 10, ku[1])      # heavy matte-black mic stand base
    c.hline(28, 30, 9, ku[4])
    c.set(29, 10, rd[4])                   # glowing red TALK/ON indicator LED on mic base!
    # Chrome gooseneck rising from base and curving forward-left toward presenter
    c.vline(29, 5, 8, st[5])
    c.hline(27, 28, 4, st[6])
    # Foam-windscreen condenser mic capsule angled at tip (x=25..27, y=4..5)
    c.fill_rect(25, 4, 26, 5, ku[2])
    c.set(25, 4, ku[4])
    c.set(27, 5, rd[4])                    # classic red broadcast mic active ring!

    # (C) Back-Right: Iconic Glowing Red "ON AIR" Studio Light Box! (ON-AIR ランプ, x=32..43, y=3..10)
    # Subtle warm crimson glow reflected onto charcoal console top directly in front of sign (y=10..11)
    c.hline(33, 42, 10, rd[1])
    c.hline(34, 41, 11, rd[0])
    # Slim Class-B 2px dark metal lightbox housing top (y=3..4) + bright illuminated red front face (y=5..9)
    c.fill_rect(32, 3, 43, 10, ku[1])
    c.hline(33, 42, 3, ku[4])              # 3/4 top metal bezel highlight
    c.hline(33, 42, 4, ku[2])
    # Glowing crimson-orange illuminated acrylic sign panel (x=33..42, y=5..9)
    c.fill_rect(33, 5, 42, 9, rd[3])
    c.hline(33, 42, 5, rd[4])
    # Crisp glowing white pixel lettering: "O" (x=34..36, y=6..8) + "N" (x=38..41, y=6..8)!
    c.stroke_rect(34, 6, 36, 8, wh[6])
    c.set(35, 7, rd[4])                    # hollow center of 'O'
    c.vline(38, 6, 8, wh[6])               # left stem of 'N'
    c.set(39, 6, yl[5])                    # upper diagonal of 'N'
    c.set(40, 7, yl[5])                    # lower diagonal of 'N'
    c.vline(41, 6, 8, wh[6])               # right stem of 'N'

    c.save("jp-j08-broadcast-console")


# ==============================================================================
# 9. jp-j08-student-council-tb (64x32, 4x2, Class B)
# Long wooden student-council conference table strewn with budget binders,
# stamp box, teapot with teacups and six chairs around it. NO people.
# ==============================================================================
def gen_student_council_tb() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    ku = P["kuro"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadow under Conference Table & All 6 Chairs ---
    c.fill_rect(4, 27, 59, 29, pv[0])
    for cx1 in (9, 27, 45):
        c.fill_rect(cx1, 28, cx1 + 9, 30, pv[0])

    # --- 2. Three Back Upholstered Conference Chairs along North Edge (x=9..18, 27..36, 45..54, y=2..8) ---
    for cx1 in (9, 27, 45):
        cx2 = cx1 + 9
        # Formal dark-wood frame with navy-blue padded backrest cushion (NO people!)
        c.fill_rect(cx1, 2, cx2, 8, nv[3])
        c.stroke_rect(cx1, 2, cx2, 8, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 3, cd[5])  # 3/4 wooden top frame highlight
        c.fill_rect(cx1 + 1, 4, cx2 - 1, 7, nv[4])
        c.vline(cx2 - 1, 4, 7, nv[2])

    # --- 3. Conference Table Under-Frame & Sturdy Walnut Legs (x=5..58, y=19..28) ---
    c.fill_rect(8, 19, 55, 22, dw[1])
    for flx in (5, 31, 56):
        w_leg = 1 if flx == 31 else 2
        c.fill_rect(flx, 19, flx + w_leg, 28, wd[3])
        c.vline(flx, 19, 28, dw[0])
        c.vline(flx + 1, 19, 27, wd[5])
        c.hline(flx, flx + w_leg, 28, dw[0])

    # --- 4. Long Polished Walnut Student-Council Conference Tabletop (x=4..59, y=8..18) ---
    # 9px 3/4 polished walnut top plane (y=8..16) + 1px bevel highlight (y=17) + 1px dark apron (y=18)
    _draw_top_plane(
        c,
        4,
        8,
        59,
        18,
        out=dw[0],
        dk=wd[3],
        md=wd[4],
        lt=wd[5],
        hi=cd[5],
        eave=dw[1],
        grain=True,
    )

    # --- 5. Student-Council Tabletop Props: Budget Binders, Stamp Box, Teapot & Teacups! ---
    # (A) Left Section (x=8..22, y=9..15): Club Budget Binders & Open Proposal Ledger (生徒会予算案)
    # Stacked closed crimson & navy ring binders on far left (x=8..14, y=9..14)
    c.fill_rect(8, 11, 14, 14, rd[3])
    c.hline(8, 14, 13, wh[6])              # white paper block edge
    c.fill_rect(9, 9, 14, 11, nv[3])
    c.hline(9, 14, 9, nv[5])               # 3/4 binder cover highlight
    c.set(11, 10, wh[6])                   # white spine/cover title label!
    c.hline(9, 14, 11, cr[6])
    # Open budget ledger spreadsheet + ballpoint pen next to stack (x=15..23, y=10..15)
    c.fill_rect(15, 10, 22, 15, bl[2])
    c.fill_rect(16, 10, 18, 14, wh[6])
    c.fill_rect(19, 10, 21, 14, wh[5])
    c.vline(18, 10, 14, cw[3])
    c.hline(16, 17, 11, bl[4])             # blue budget chart header
    c.hline(16, 17, 13, cw[3])
    c.hline(20, 21, 12, rd[4])             # red budget correction line
    c.line(23, 12, 24, 14, ku[1])          # pen

    # (B) Center Section (x=27..38, y=9..15): Official Student-Council Stamp Box (印鑑箱) & Stamped Document!
    # Lacquered dark-red/wood Hanko Stamp Box (x=27..32, y=9..13)
    c.fill_rect(27, 9, 32, 13, dw[2])
    c.stroke_rect(27, 9, 32, 13, dw[0])
    c.hline(28, 31, 10, mp[4])             # 3/4 lacquer box interior/top rim
    c.fill_rect(28, 11, 29, 12, rd[4])     # bright vermilion sh肉 (shu-niku) stamp pad!
    c.fill_rect(30, 10, 31, 12, cd[6])     # boxwood hanko seal resting inside!
    c.set(32, 11, yl[5])                   # tiny brass clasp
    # Official white approval sheet stamped with a red hanko seal! (決裁書, x=33..38, y=10..15)
    c.fill_rect(33, 10, 38, 15, wh[6])
    c.vline(38, 10, 15, cw[3])
    c.hline(34, 37, 11, cw[3])
    c.hline(34, 36, 12, cw[3])
    c.set(36, 14, rd[4])                   # crisp red hanko approval stamp dot!

    # (C) Right Section (x=42..55, y=9..15): Wooden Tea Tray with Kyusu Teapot & Three Green Teacups!
    # Round/rectangular dark lacquer tea tray (茶盆, x=42..54, y=10..15)
    c.fill_rect(42, 10, 54, 15, dw[2])
    c.stroke_rect(42, 10, 54, 15, dw[0])
    c.hline(43, 53, 10, mp[3])             # vermilion-rimmed tray inner lip
    # Dark ceramic Japanese side-handle Kyusu Teapot (急須, x=43..47, y=8..13)
    c.fill_rect(44, 9, 47, 13, ku[2])
    c.hline(44, 47, 9, ku[4])              # domed teapot lid
    c.set(45, 8, ku[5])                    # lid finial knob
    c.set(43, 11, ku[3])                   # teapot spout on left
    c.hline(47, 48, 10, cd[5])             # side wooden kyusu handle!
    # Three tiny ceramic Yunomi Teacups filled with emerald green tea! (x=49..53, y=11..14)
    for tx, ty in ((49, 11), (52, 11), (50, 13)):
        c.fill_rect(tx, ty, tx + 1, ty + 1, wh[6])
        c.set(tx, ty, gr[4])               # emerald green tea surface!

    # --- 6. Three Front Upholstered Conference Chairs along South Edge (x=9..18, 27..36, 45..54, y=18..29) ---
    # Viewed from behind in 3/4: backrest top sits cleanly at y=18..19 so zero tabletop props are covered!
    for cx1 in (9, 27, 45):
        cx2 = cx1 + 9
        c.fill_rect(cx1, 18, cx2, 24, nv[3])
        c.stroke_rect(cx1, 18, cx2, 24, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 18, cd[5])  # 3/4 wooden top backrest rail
        c.hline(cx1 + 1, cx2 - 1, 19, nv[5])  # navy upholstery top bevel
        c.fill_rect(cx1 + 1, 20, cx2 - 1, 23, nv[3])
        c.vline(cx2 - 1, 20, 23, nv[2])
        # Four chair legs (inner front legs y=25..27, outer rear legs y=25..29)
        c.vline(cx1 + 2, 25, 27, dw[2])
        c.vline(cx2 - 2, 25, 27, dw[2])
        c.fill_rect(cx1, 25, cx1 + 1, 29, wd[3])
        c.vline(cx1, 25, 29, dw[0])
        c.fill_rect(cx2 - 1, 25, cx2, 29, wd[2])
        c.vline(cx2, 25, 29, dw[0])

    c.save("jp-j08-student-council-tb")


# ==============================================================================
# 10. jp-j08-principal-sofa-set (48x32, 3x2, Class B)
# Formal principal office dark black vinyl-leather sofa behind a low glass
# coffee table with white doily and green tea cups. NO people.
# ==============================================================================
def gen_principal_sofa_set() -> None:
    c = Canvas(48, 32)
    ku = P["kuro"]
    st = P["steel"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gr = P["green"]
    pk = P["pink"]
    pv = P["pavement"]

    # --- 1. Ground Contact Shadows under Principal's Leather Sofa & Low Glass Coffee Table ---
    c.fill_rect(3, 17, 44, 18, pv[0])
    c.fill_rect(8, 29, 39, 30, pv[0])

    # ==========================================================================
    # BACK / UPPER ZONE: Formal Black Vinyl-Leather 3-Seater Principal's Sofa (x=3..44, y=1..18)
    # Uses kuro[0..5] (#14121f..#727685) — ZERO #000000 pure black!
    # ==========================================================================
    # Short dark-mahogany wooden block legs under sofa corners (y=17..18)
    for lx in (4, 42):
        c.fill_rect(lx, 17, lx + 1, 18, dw[2])

    # Plump 3/4 Tufted Black Vinyl-Leather Backrest (x=6..41, y=1..9)
    # 4px 3/4 rolled leather top plane (y=1..4) + tufted backrest cushions (y=5..9)
    c.fill_rect(6, 1, 41, 9, ku[2])
    c.stroke_rect(6, 1, 41, 9, ku[0])
    c.hline(7, 40, 2, ku[5])               # glossy black vinyl-leather top specular roll!
    c.hline(7, 40, 3, ku[3])
    c.hline(7, 40, 4, ku[1])               # crease between top roll and tufted front face

    # 3 Cushion Divisions on Backrest (x=18 and x=29) + Diamond Button-Tuft Dimples!
    for dx in (18, 29):
        c.vline(dx, 2, 9, ku[0])
        c.vline(dx + 1, 3, 8, ku[3])
    for tx in (12, 23, 35):
        c.set(tx, 6, ku[0])                # deep leather button-tuft dimple
        c.set(tx - 1, 5, ku[4])            # glossy vinyl tension highlight next to tuft!
        c.set(tx + 1, 5, ku[3])

    # Deep 3/4 Three-Cushion Black Leather Seat Deck (x=9..38, y=9..16)
    # 5px 3/4 leather seat top surface (y=9..13) + glossy front piping highlight (y=14) + front skirt (y=15..16)
    c.fill_rect(9, 9, 38, 13, ku[2])
    c.hline(9, 38, 9, ku[1])               # shadow tucked under backrest
    for sx in (9, 19, 30):
        c.hline(sx + 1, sx + 7, 11, ku[3]) # soft leather seat sheen on each cushion
    c.hline(9, 38, 14, ku[4])              # crisp 3/4 front cushion piping highlight!
    c.fill_rect(9, 15, 38, 16, ku[1])      # vertical front leather apron
    for dx in (18, 29):
        c.vline(dx, 9, 16, ku[0])
    # Polished mahogany wood base trim rail along bottom of sofa (y=16..17)
    c.hline(4, 43, 16, dw[3])
    c.hline(4, 43, 17, dw[0])

    # Boxy Padded Black Leather Armrests on Left (x=3..8, y=5..16) & Right (x=39..44, y=5..16)
    for ax1, ax2 in ((3, 8), (39, 44)):
        # 5px 3/4 leather armrest top plane (y=5..9) + front leather face (y=10..15) + wooden accent plate!
        c.fill_rect(ax1, 5, ax2, 16, ku[2])
        c.stroke_rect(ax1, 5, ax2, 16, ku[0])
        c.hline(ax1 + 1, ax2 - 1, 6, ku[5])   # bright glossy vinyl top highlight
        c.hline(ax1 + 1, ax2 - 1, 7, ku[3])
        c.hline(ax1 + 1, ax2 - 1, 9, ku[4])   # front armrest knuckle highlight
        c.fill_rect(ax1 + 1, 10, ax2 - 1, 15, ku[1])
        # Classic Japanese formal reception-armchair mahogany wood trim plate on armrest front (y=11..14)
        c.fill_rect(ax1 + 2, 11, ax2 - 2, 14, wd[3])
        c.hline(ax1 + 2, ax2 - 2, 11, cd[4])

    # ==========================================================================
    # FOREGROUND ZONE: Low Mahogany & Tempered-Glass Reception Coffee Table (x=8..39, y=19..30)
    # Separated by 1px floor shadow row y=18 from sofa base!
    # ==========================================================================
    # Four short mahogany coffee-table legs + lower slatted magazine rack (y=26..30)
    c.hline(11, 36, 28, dw[2])             # lower under-glass wooden magazine shelf bar
    for blx in (11, 35):
        c.vline(blx, 26, 28, dw[2])        # inner/back table legs
    for flx in (8, 38):
        c.fill_rect(flx, 25, flx + 1, 30, wd[3])
        c.vline(flx, 25, 30, dw[0])
        c.set(flx + 1, 26, cd[4])

    # Low Coffee Table Top Frame & Translucent Glass Panel (x=8..39, y=19..26)
    # Mahogany outer perimeter frame (8px 3/4 top y=19..24 + front bevel y=25 + apron y=26)
    c.fill_rect(8, 19, 39, 26, wd[4])
    c.stroke_rect(8, 19, 39, 26, dw[0])
    c.hline(9, 38, 19, cd[4])              # back wooden rim top
    c.hline(9, 38, 25, cd[5])              # 3/4 front mahogany bevel highlight!
    c.hline(9, 38, 26, dw[1])              # front wooden apron

    # Inset Tempered Blue-Tinted Glass Tabletop Panel (x=10..37, y=20..24)
    for y in range(20, 25):
        for x in range(10, 38):
            d = x + y * 2
            if d in (53, 54, 71):
                col = gl[6]                # diagonal glass specular sheen!
            elif d in (55, 72):
                col = gl[5]
            else:
                col = gl[4] if x < 26 else gl[3]
            c.set(x, y, col)
    c.hline(10, 37, 20, gl[2])             # recessed inner glass rim line

    # --- Intricate Crisp White Lace Doily Centered on Glass Table! (白いレース敷き, x=15..32, y=20..24) ---
    # Solid white lace center runner (x=17..30, y=21..23) + delicate scalloped pixel-lace border dots!
    c.fill_rect(17, 21, 30, 23, wh[6])
    for lx in range(16, 32, 2):
        c.set(lx, 20, cw[5])               # top scalloped lace picot tips
        c.set(lx + 1, 24, cw[5])           # bottom scalloped lace picot tips
    c.set(15, 22, cw[5])                   # left lace point
    c.set(32, 22, cw[5])                   # right lace point
    # Tiny delicate openwork eyelet pattern inside white lace doily
    for ox in (18, 24, 29):
        c.set(ox, 22, cw[4])

    # --- Two Guest Green Tea Cups on Saucers + Wagashi Sweet Dish on White Lace Doily! ---
    # Left porcelain green teacup (x=19..21, y=20..22)
    c.hline(19, 21, 22, cw[3])             # tiny saucer shadow
    c.fill_rect(19, 20, 21, 21, cr[6])     # cream ceramic cup
    c.set(20, 20, gr[4])                   # bright green tea inside!

    # Center tiny dark-lacquer wagashi sweet plate (菓子皿, x=23..24, y=21..22)
    c.fill_rect(23, 21, 24, 22, dw[1])
    c.set(23, 21, pk[4])                   # pink sakura wagashi confection!

    # Right porcelain green teacup (x=26..28, y=20..22)
    c.hline(26, 28, 22, cw[3])
    c.fill_rect(26, 20, 28, 21, cr[6])
    c.set(27, 20, gr[4])                   # bright green tea inside!

    c.save("jp-j08-principal-sofa-set")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-staffroom-desk-cl", 3, 2, "B"),
    ("jp-j08-mimeograph-copier", 3, 2, "B"),
    ("jp-j08-staff-mailbox-wall", 3, 3, "A"),
    ("jp-j08-library-shelf-tall", 3, 3, "A"),
    ("jp-j08-library-reading-tb", 4, 2, "B"),
    ("jp-j08-library-counter-un", 3, 2, "B"),
    ("jp-j08-book-return-cart", 2, 2, "B"),
    ("jp-j08-broadcast-console", 3, 2, "B"),
    ("jp-j08-student-council-tb", 4, 2, "B"),
    ("jp-j08-principal-sofa-set", 3, 2, "B"),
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
        "J08 Japanese School Staffroom, Library, Broadcast & Council - Batch j08_b04 (4x Nearest-Neighbor QA + 1x | fable-city.json)",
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
    gen_staffroom_desk_cl()
    gen_mimeograph_copier()
    gen_staff_mailbox_wall()
    gen_library_shelf_tall()
    gen_library_reading_tb()
    gen_library_counter_un()
    gen_book_return_cart()
    gen_broadcast_console()
    gen_student_council_tb()
    gen_principal_sofa_set()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
