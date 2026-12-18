#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c08_office_cowork — Batch c08_b05 (OA 복합기·문서파쇄기·캐비닛·우편 10종)

100% locked to fable-city.json palette, binary alpha (0 or 255), zero #000000,
strict Form-Class A/C 3/4 top-down orthographic perspective.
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

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.dot(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.dot(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.dot(x, y, c)

    def box(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x1, y1, x2, y2, fill)
        self.hline(x1, x2, y1, outline)
        self.hline(x1, x2, y2, outline)
        self.vline(x1, y1, y2, outline)
        self.vline(x2, y1, y2, outline)


# ---------------------------------------------------------------------------
# 1. mo2k-c08-copier-mfp-lg (2x2 = 32x32, Class A)
# Commercial white-and-charcoal office multifunction copier/printer with
# top document feeder, tilted touch panel, and 4 paper trays
# ---------------------------------------------------------------------------
def gen_copier_mfp_lg() -> Image.Image:
    c = Canvas(32, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    tl = P["teal"]

    # Ground shadow (top-left light -> bottom-right contact shadow)
    c.rect(4, 30, 30, 31, ku[1])
    c.dot(3, 30, ku[2])
    c.dot(30, 29, ku[1])

    # Caster feet at base
    c.rect(4, 29, 6, 30, ku[0])
    c.rect(25, 29, 27, 30, ku[0])

    # Main vertical outer silhouette: x=2..28, y=4..29 (ADF rises to y=1..4)
    # 3/4 Top Scanner Lid / Platen Deck: y=3..9 (7px deep 3/4 top deck)
    c.rect(3, 3, 27, 9, cw[4])
    c.hline(3, 27, 3, ku[2])  # back top edge (clean corners at x=2,28)
    c.vline(2, 4, 28, cw[0])  # strict vertical left wall outline
    c.vline(28, 4, 28, ku[1])  # strict vertical right wall outline
    c.rect(3, 4, 27, 8, cw[5])
    c.hline(3, 18, 4, wh[6])  # top-left light on deck
    c.vline(3, 4, 8, wh[6])

    # Top ADF (Automatic Document Feeder) unit on left-center of top deck
    c.rect(5, 1, 15, 6, cw[4])
    c.hline(5, 15, 1, cw[1])
    c.vline(4, 2, 6, cw[1])
    c.vline(16, 2, 6, ku[2])
    c.rect(5, 2, 11, 5, wh[5])  # ADF roller cover
    c.hline(5, 11, 2, wh[6])
    c.rect(11, 2, 15, 5, ku[3])  # dark charcoal feed chute
    c.vline(11, 2, 5, ku[1])
    # Crisp white A4 document stack sitting in ADF feeder tray
    c.rect(13, 2, 22, 6, ku[2])  # feeder tray base
    c.rect(13, 3, 21, 5, wh[6])  # paper stack in feeder
    c.hline(14, 19, 4, cw[3])  # text lines on sheet

    # Front lip of scanner lid (y=9) + dark scanner glass seam (y=10)
    c.hline(3, 27, 9, wh[6])
    c.hline(23, 27, 9, cw[4])
    c.hline(3, 27, 10, ku[1])  # scanner gap / eave shadow

    # Middle zone (y=11..16): Left recessed charcoal output cavity + Right tilted touch console
    # Left pillar (x=2..4)
    c.rect(3, 11, 4, 16, cw[5])
    c.vline(4, 11, 16, cw[3])
    # Recessed charcoal paper output bay (x=5..19, y=11..16)
    c.rect(5, 11, 19, 16, ku[1])
    c.hline(5, 19, 11, ku[0])
    c.rect(6, 12, 18, 15, ku[2])
    c.hline(5, 19, 16, ku[3])  # output tray lip
    # Freshly printed color-chart A4 sheet resting in output bay
    c.rect(7, 13, 15, 15, wh[6])
    c.hline(8, 11, 14, bl[4])  # blue bar chart pixel
    c.dot(12, 14, rd[3])       # red chart accent
    c.dot(13, 14, gr[4])       # green chart accent

    # Right front body & Tilted Touchscreen Control Panel (x=20..28, y=9..16)
    c.rect(20, 11, 27, 16, cw[4])
    # Tilted charcoal touch panel bezel overhanging slightly inside body bounds (x=19..27, y=9..14)
    c.rect(19, 9, 27, 14, ku[1])
    c.rect(20, 10, 26, 13, ku[2])
    # Glowing color LCD screen (x=20..24, y=10..12)
    c.rect(20, 10, 24, 12, gl[5])
    c.hline(20, 23, 10, gl[6])
    c.dot(21, 11, wh[6])
    c.dot(23, 11, bl[3])
    # Hardware Start/Stop buttons on right of screen
    c.dot(25, 10, or_[4])  # orange stop/clear
    c.dot(25, 12, gr[4])   # green start button
    c.hline(20, 26, 13, ku[4])  # lower bevel of tilted panel

    # Lower Cabinet with 4 Stacked Paper Trays (y=17..28)
    c.rect(3, 17, 27, 28, cw[4])
    c.vline(3, 17, 28, wh[5])   # warm top-left vertical highlight
    c.vline(27, 17, 28, cw[2])  # right side shade
    c.hline(2, 28, 29, ku[1])   # bottom chassis frame

    # 4 distinct paper trays: y=17..19, 20..22, 23..25, 26..28
    tray_accents = [tl[4], bl[4], bl[3], or_[4]]
    for idx, ty in enumerate([17, 20, 23, 26]):
        c.hline(4, 26, ty, wh[6] if idx < 2 else wh[5])  # top bevel of drawer
        c.hline(4, 26, ty + 1, cw[4])
        c.hline(4, 26, ty + 2, cw[1])  # drawer bottom seam
        # Paper size label tag on left (A4 / A3 / B4 / LTR)
        c.dot(5, ty + 1, tray_accents[idx])
        c.dot(6, ty + 1, wh[6])
        # Recessed charcoal center pull handle
        c.rect(12, ty + 1, 17, ty + 1, ku[1])
        c.hline(12, 17, ty + 2, ku[3])
        # Paper level gauge slot on right
        c.dot(24, ty + 1, ku[1])
        c.dot(25, ty + 1, wh[6])

    # Vertical seam dividing left service door edge
    c.vline(8, 17, 28, cw[2])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c08-shredder-comm (1x2 = 16x32, Class A)
# Heavy-duty grey corporate paper shredder with document feeding into top slot
# and translucent window showing white strips
# ---------------------------------------------------------------------------
def gen_shredder_comm() -> Image.Image:
    c = Canvas(16, 32)
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    gr = P["green"]
    rd = P["red"]

    # Ground contact shadow & 4 casters
    c.rect(3, 30, 14, 31, ku[1])
    c.dot(3, 29, ku[0])
    c.dot(12, 29, ku[0])

    # Strictly vertical shredder body: x=2..13, y=6..29
    # 3/4 Top Deck: y=6..11 (6px deep flat 3/4 top surface)
    c.rect(3, 6, 12, 29, st[3])
    c.hline(3, 12, 6, st[1])  # back top outline (clean corners)
    c.vline(2, 7, 28, st[0])  # left vertical outline
    c.vline(13, 7, 28, ku[0])  # right vertical outline
    c.hline(2, 13, 29, ku[0])  # bottom outline

    # Top surface fill
    c.rect(3, 7, 12, 10, st[5])
    c.hline(3, 11, 7, st[6])
    c.vline(3, 7, 10, st[6])
    # Dark paper-entry throat across top deck (y=9)
    c.hline(4, 11, 9, ku[0])
    c.hline(4, 11, 8, st[3])

    # LED status indicators on right of top deck
    c.dot(11, 10, gr[4])  # ready green LED
    c.dot(12, 10, rd[3])  # stop button

    # Crisp white A4 document actively feeding vertically into top slot (y=1..8)
    c.box(4, 1, 10, 8, cw[1], wh[6])
    c.vline(10, 2, 8, cw[3])
    c.hline(5, 8, 3, cw[2])  # printed text line 1
    c.hline(5, 9, 5, cw[2])  # printed text line 2
    c.hline(5, 7, 7, bl_line := P["blue"][4])  # signature / header line

    # Front top bevel (y=11) + eave shadow (y=12)
    c.hline(3, 12, 11, st[6])
    c.dot(12, 11, st[4])
    c.hline(3, 12, 12, ku[1])

    # Front vertical body (y=13..28)
    c.rect(3, 13, 12, 28, st[4])
    c.vline(3, 13, 28, st[5])  # left lit edge
    c.vline(12, 13, 28, st[2])  # right shaded edge

    # Pull-out bin seam & recessed chrome grip handle (y=14..16)
    c.hline(3, 12, 13, st[3])
    c.rect(5, 14, 10, 15, ku[1])
    c.hline(5, 10, 15, st[5])

    # Translucent dark inspection window (x=4..11, y=17..26) showing shredded white strips
    c.box(4, 17, 11, 26, ku[1], gl[0])
    c.vline(4, 18, 25, ku[0])
    c.hline(5, 10, 17, ku[0])
    # Mound of crisscrossing shredded paper strips inside window (y=20..25)
    strips = [
        (5, 22, wh[5]), (6, 21, wh[6]), (7, 20, wh[6]), (8, 20, cw[4]), (9, 21, wh[5]), (10, 23, cw[3]),
        (5, 23, cw[4]), (6, 22, cr[5]), (7, 21, wh[5]), (8, 21, wh[6]), (9, 22, cw[4]), (10, 24, wh[5]),
        (5, 24, wh[6]), (6, 23, wh[6]), (7, 22, cw[3]), (8, 22, cr[6]), (9, 23, wh[6]), (10, 25, cw[3]),
        (5, 25, cw[3]), (6, 24, cw[4]), (7, 23, wh[6]), (8, 23, wh[5]), (9, 24, cw[3]),
        (6, 25, wh[5]), (7, 24, cr[5]), (8, 24, wh[6]), (9, 25, wh[5]),
        (7, 25, cw[4]), (8, 25, cw[3]),
    ]
    for sx, sy, sc in strips:
        c.dot(sx, sy, sc)
    # Subtle diagonal glass highlight at top-left of window
    c.dot(5, 18, gl[4])
    c.dot(6, 19, gl[3])

    # Lower steel skirting
    c.hline(4, 11, 27, st[3])
    c.hline(3, 12, 28, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c08-plotter-printer (3x2 = 48x32, Class C)
# Wide-format architectural blueprint plotter printer on wheeled legs with
# printed cyan-and-white roll sheet emerging
# ---------------------------------------------------------------------------
def gen_plotter_printer() -> Image.Image:
    c = Canvas(48, 32)
    ku = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]

    # Ground contact shadows under wheeled T-legs & catch basket
    c.rect(5, 29, 13, 30, ku[1])
    c.rect(35, 29, 43, 30, ku[1])
    c.hline(12, 36, 29, ku[2])

    # Class C Wheeled T-Stand Legs (front/back depth offset!)
    # Rear crossbar & rear legs (higher y=25..26, darker steel/kuro)
    c.hline(8, 39, 24, ku[2])
    c.rect(6, 25, 8, 26, ku[1])   # back-left T-foot + caster
    c.rect(39, 25, 41, 26, ku[1]) # back-right T-foot + caster
    c.dot(6, 27, ku[0])
    c.dot(41, 27, ku[0])

    # Main vertical stand columns (x=7..9 and x=38..40, y=15..28)
    for lx in (7, 38):
        c.vline(lx, 15, 28, ku[1])
        c.vline(lx + 1, 15, 28, st[4])
        c.vline(lx + 2, 15, 28, ku[2])
    # Front protruding T-stabilizer feet & bright front casters (lower y=28..30)
    for fx in (5, 36):
        c.rect(fx, 27, fx + 6, 28, st[3])
        c.hline(fx + 1, fx + 5, 27, st[5])
        c.rect(fx, 29, fx + 1, 30, ku[0])       # front caster wheel
        c.dot(fx + 1, 29, st[4])
        c.rect(fx + 5, 29, fx + 6, 30, ku[0])   # second front caster

    # Fabric / Wire Catch Basket slung between legs (x=10..37, y=19..27)
    c.hline(10, 37, 26, ku[2])
    c.hline(11, 36, 27, ku[1])
    for bx in (10, 18, 29, 37):
        c.vline(bx, 18, 26, ku[2])
    c.rect(11, 22, 36, 26, ku[1])  # dark fabric pouch interior behind sheet

    # Upper Wide-Format Plotter Head Body (x=2..45, y=3..15)
    c.rect(2, 4, 45, 14, ku[2])
    c.hline(3, 44, 3, ku[1])
    c.vline(2, 4, 14, ku[0])
    c.vline(45, 4, 14, ku[0])
    c.hline(2, 45, 15, ku[0])

    # Left & silver top deck shoulders (3/4 top deck y=4..9)
    c.rect(3, 4, 9, 10, st[5])
    c.hline(3, 9, 4, st[6])
    c.rect(3, 11, 9, 14, ku[3])

    # Center Smoked-Glass Roll Cover & Print Carriage Bay (x=10..35, y=4..10)
    c.rect(10, 4, 35, 9, gl[1])
    c.hline(10, 35, 4, st[4])
    # Visible white media roll + metal guide rail + printhead inside window
    c.hline(12, 33, 6, wh[5])
    c.hline(12, 33, 7, st[4])
    c.rect(21, 5, 25, 8, ku[3])  # moving ink printhead carriage
    c.dot(22, 6, tl[4])
    c.dot(24, 6, yl[4])
    # Diagonal glass specular reflections
    for gx, gy in [(13, 5), (14, 5), (12, 6), (29, 5), (30, 5), (28, 6)]:
        c.dot(gx, gy, gl[5])

    # Silver platen output lip (y=10..11)
    c.hline(10, 35, 10, st[6])
    c.hline(10, 35, 11, ku[1])

    # Right Control Module & CMYK Ink Bay (x=36..44, y=4..14)
    c.rect(36, 4, 44, 10, st[5])
    c.hline(36, 43, 4, st[6])
    c.rect(36, 11, 44, 14, ku[2])
    # Glowing cyan touch LCD on top-right deck (x=37..40, y=5..8)
    c.rect(37, 5, 40, 8, ku[0])
    c.rect(38, 6, 39, 7, gl[6])
    # CMYK ink tank level indicators (x=41..44, y=11..13)
    c.vline(38, 12, 13, tl[4])  # Cyan
    c.vline(40, 12, 13, pk[3])  # Magenta
    c.vline(42, 12, 13, yl[4])  # Yellow
    c.vline(43, 12, 13, wh[5])  # Matte Black / White label

    # Emerging Wide Architectural Blueprint Sheet (x=12..34, y=11..26)
    # Curves down from platen slot into catch basket with soft curl at bottom!
    c.rect(12, 11, 34, 24, wh[6])
    c.hline(12, 34, 11, cw[3])  # shadow right under platen lip
    c.hline(12, 34, 23, cw[4])  # curve shading into basket
    c.rect(13, 24, 33, 25, cw[5])  # rolled curl resting in catch basket
    c.hline(14, 32, 24, wh[6])     # specular cylinder roll highlight
    c.hline(14, 32, 26, cw[3])
    c.vline(12, 11, 24, cw[2])
    c.vline(34, 11, 24, cw[2])

    # Crisp Cyan & Blue Architectural Floorplan Linework printed on sheet!
    c.box(14, 13, 32, 22, bl[4])           # outer blueprint border
    c.vline(21, 13, 22, bl[4])             # interior structural wall
    c.hline(14, 27, 17, bl[4])             # horizontal room partition
    c.vline(27, 13, 19, gl[4])             # secondary wing wall
    c.dot(18, 17, wh[6])                   # doorway gap 1
    c.dot(21, 19, wh[6])                   # doorway gap 2
    c.dot(19, 16, gl[5])                   # door swing arc pixel
    c.rect(16, 14, 19, 15, gl[5])          # blueprint room hatching
    c.rect(29, 19, 31, 21, bl[3])          # architectural title block stamp
    c.dot(30, 20, wh[6])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c08-file-cabinet-4d (1x3 = 16x48, Class A)
# Tall classic light-grey steel 4-drawer vertical filing cabinet with label
# slots and slightly open folder drawer
# ---------------------------------------------------------------------------
def gen_file_cabinet_4d() -> Image.Image:
    c = Canvas(16, 48)
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cr = P["cream"]
    gr = P["green"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(3, 45, 14, 46, ku[1])
    c.dot(14, 44, ku[1])

    # Strictly vertical cabinet silhouette: x=2..13, y=2..45
    c.rect(3, 2, 12, 45, cw[3])
    c.hline(3, 12, 2, st[2])
    c.vline(2, 3, 44, st[1])   # strict vertical left wall
    c.vline(13, 3, 44, ku[1])  # strict vertical right wall
    c.hline(2, 13, 45, ku[0])

    # 3/4 Top Deck: y=3..8 (6px deep rectangular top surface)
    c.rect(3, 3, 12, 7, cw[4])
    c.hline(3, 11, 3, cw[5])
    c.vline(3, 3, 7, wh[5])
    c.hline(3, 12, 8, wh[6])   # 1px crisp front bevel
    c.dot(12, 8, cw[4])
    c.hline(3, 12, 9, st[2])   # 1px eave shadow

    # Front vertical body background (y=10..44)
    c.rect(3, 10, 12, 43, cw[3])
    c.vline(3, 10, 43, cw[5])  # left frame highlight
    c.vline(12, 10, 43, cw[2]) # right frame shade
    c.rect(3, 44, 12, 44, st[1])  # recessed toe kick

    # Helper for standard closed drawer (8px tall)
    def draw_closed_drawer(y0: int, has_lock: bool = False) -> None:
        c.rect(4, y0, 11, y0 + 6, cw[4])
        c.hline(4, 11, y0, cw[5])
        c.hline(4, 11, y0 + 7, st[2])  # bottom gap seam
        # Chrome label frame + white card
        c.rect(6, y0 + 1, 9, y0 + 2, st[3])
        c.hline(7, 8, y0 + 1, wh[6])
        # Recessed steel handle bar
        c.hline(6, 9, y0 + 4, ku[1])
        c.hline(6, 9, y0 + 5, st[5])
        if has_lock:
            c.dot(11, y0 + 1, st[5])

    # Drawer 1 (y=10..17): closed with cylinder lock
    draw_closed_drawer(10, has_lock=True)

    # Drawer 2 (y=18..26): Slightly pulled open forward in pure 3/4 orthographic view!
    # Dark interior drawer cavity + packed colorful file folders visible from above (y=18..20)
    c.rect(4, 18, 11, 20, ku[1])
    c.hline(4, 11, 18, gr[4])   # green hanging folder tab row
    c.dot(5, 18, wh[6])         # white index tab
    c.hline(4, 11, 19, cr[5])   # manila folder stack
    c.dot(9, 19, rd[4])         # red urgent folder tab
    c.hline(4, 11, 20, bl[4])   # blue folder + white sheets
    c.hline(6, 8, 20, wh[6])
    # Pulled-forward Drawer 2 front face (y=21..26), staying strictly inside x=3..12
    c.vline(3, 19, 26, st[2])
    c.vline(12, 19, 26, ku[1])
    c.rect(4, 21, 11, 26, cw[4])
    c.hline(4, 11, 21, wh[6])   # bright top lip of open drawer front
    c.rect(6, 22, 9, 23, st[3]) # label slot
    c.hline(7, 8, 22, yl[4])    # yellow active label
    c.hline(6, 9, 25, ku[1])    # handle shadow
    c.hline(6, 9, 26, st[5])    # handle lip highlight
    c.hline(4, 11, 27, ku[1])   # cast shadow under protruding open drawer!

    # Drawer 3 (y=28..35): closed
    draw_closed_drawer(28)

    # Drawer 4 (y=36..43): closed
    draw_closed_drawer(36)

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c08-file-cabinet-wide (2x2 = 32x32, Class A)
# Wide matte-white lateral office filing cabinet topped with labeled ring
# binders, inbox tray, and small potted succulent
# ---------------------------------------------------------------------------
def gen_file_cabinet_wide() -> Image.Image:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    tl = P["teal"]
    yl = P["yellow"]
    gr = P["green"]
    fo = P["foliage"]
    br = P["brick"]

    # Ground contact shadow
    c.rect(3, 30, 30, 31, ku[1])
    c.dot(30, 29, ku[1])

    # Strictly vertical wide lateral cabinet: x=2..29, y=7..29
    c.rect(3, 7, 28, 29, wh[4])
    c.hline(3, 28, 7, cw[2])
    c.vline(2, 8, 28, cw[0])
    c.vline(29, 8, 28, ku[1])
    c.hline(2, 29, 29, ku[1])

    # 3/4 Top Deck: y=8..13 (6px deep matte-white top deck)
    c.rect(3, 8, 28, 12, wh[5])
    c.hline(3, 27, 8, wh[6])
    c.vline(3, 8, 12, wh[6])
    c.hline(3, 28, 13, wh[6])  # crisp 1px front bevel
    c.hline(3, 28, 14, cw[2])  # 1px eave shadow

    # Top Props:
    # 1) Cluster of 4 standing labeled ring binders on left (x=4..13, y=2..11)
    binders = [
        (4, nv[1], nv[3], nv[4]),
        (6, rd[1], rd[3], rd[4]),
        (8, tl[1], tl[3], tl[4]),
        (10, yl[2], yl[3], yl[4]),
    ]
    c.rect(4, 11, 13, 11, cw[3])  # contact shadow on top deck
    for bx, b_dark, b_mid, b_lit in binders:
        c.rect(bx, 2, bx + 1, 10, b_mid)
        c.hline(bx, bx + 1, 2, b_lit)   # 3/4 top thickness of binder
        c.vline(bx, 3, 10, b_lit)
        c.vline(bx + 1, 3, 10, b_dark)
        # White spine label + finger hole
        c.rect(bx, 4, bx + 1, 5, wh[6])
        c.dot(bx, 8, ku[1])
    # Angled front cover plane of rightmost binder (x=12, y=3..10)
    c.vline(12, 3, 10, yl[2])

    # 2) Wire/metal letter inbox tray with A4 sheets & sticky note (x=15..22, y=6..11)
    c.rect(15, 7, 22, 11, st[2])
    c.rect(16, 7, 21, 10, wh[6])  # crisp A4 documents inside tray
    c.hline(17, 20, 8, cw[3])
    c.rect(19, 8, 20, 9, yl[4])   # yellow sticky note on sheet
    c.hline(15, 22, 11, st[4])    # front tray wire lip
    c.vline(15, 6, 11, st[4])
    c.vline(22, 6, 11, st[2])

    # 3) Small terracotta potted succulent on right (x=24..27, y=4..11)
    c.dot(28, 11, cw[3])          # pot shadow
    # Rosette succulent leaves (y=4..7)
    c.rect(25, 4, 26, 7, gr[4])
    c.hline(24, 27, 5, gr[3])
    c.hline(24, 27, 6, fo[4])
    c.dot(25, 4, gr[5])
    c.dot(24, 5, gr[5])
    c.dot(26, 5, gr[2])
    # Small terracotta pot (y=8..11)
    c.hline(24, 27, 8, br[5])
    c.rect(24, 9, 27, 10, br[4])
    c.dot(24, 9, br[6])
    c.hline(25, 26, 11, br[2])

    # Front Elevation: 3 wide horizontal lateral drawers (y=15..28)
    c.rect(3, 15, 28, 28, wh[5])
    c.vline(3, 15, 28, wh[6])
    c.vline(28, 15, 28, cw[3])

    for idx, dy in enumerate([15, 20, 24]):
        h_d = 4 if idx < 2 else 4
        c.hline(4, 27, dy, wh[6])              # drawer top highlight
        c.hline(5, 26, dy + 1, cw[2])          # full-width recessed pull channel
        c.rect(4, dy + 2, 27, dy + h_d - 1, wh[5])
        if dy + h_d <= 28:
            c.hline(4, 27, dy + h_d, cw[1])    # seam shadow between drawers
        # Blue/white index label card on left of each drawer
        c.dot(6, dy + 2, bl[4])
        c.hline(7, 9, dy + 2, cw[4])
        if idx == 0:
            c.dot(26, dy + 2, st[4])           # central key lock on top drawer

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c08-supply-cabinet (2x3 = 32x48, Class A)
# Tall office stationery cupboard with sliding glass doors revealing reams
# of A4 paper, color binders, and tape boxes
# ---------------------------------------------------------------------------
def gen_supply_cabinet() -> Image.Image:
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    cd = P["cedar"]

    # Ground shadow
    c.rect(3, 46, 30, 47, ku[1])
    c.dot(30, 45, ku[1])

    # Strictly vertical tall cupboard: x=2..29, y=2..45
    c.rect(3, 2, 28, 45, cw[3])
    c.hline(3, 28, 2, st[2])
    c.vline(2, 3, 44, st[1])
    c.vline(29, 3, 44, ku[1])
    c.hline(2, 29, 45, ku[0])

    # 3/4 Top Deck: y=3..7 (5px deep flat top surface)
    c.rect(3, 3, 28, 7, cw[4])
    c.hline(3, 27, 3, cw[5])
    c.vline(3, 3, 7, wh[6])
    c.hline(3, 28, 8, wh[6])   # 1px front bevel
    c.hline(3, 28, 9, st[2])   # 1px eave shadow

    # Upper Sliding Glass Door Section (y=10..33)
    c.rect(3, 10, 28, 33, cw[4])
    # Dark interior glass cabinet cavity (x=4..27, y=11..32)
    c.rect(4, 11, 27, 32, gl[0])

    # Interior Shelves (y=17, y=24, y=32)
    for sy in (17, 24, 32):
        c.hline(4, 27, sy, st[4])

    # Shelf 1 (y=11..16): Color ring binders (left) + tape/clip boxes (right)
    binder_cols = [
        (5, bl[3], bl[5]),
        (7, bl[2], bl[4]),
        (9, rd[2], rd[4]),
        (11, gr[2], gr[4]),
        (13, yl[2], yl[4]),
    ]
    for bx, bd, blt in binder_cols:
        c.rect(bx, 12, bx + 1, 16, blt)
        c.vline(bx + 1, 12, 16, bd)
        c.dot(bx, 14, wh[5])  # spine label
    # Stacked tape & supply boxes on right of Shelf 1 (x=18..26)
    c.rect(18, 14, 21, 16, or_[3])
    c.hline(18, 21, 14, or_[5])
    c.rect(19, 12, 21, 13, yl[4])
    c.rect(23, 13, 26, 16, tl[3])
    c.hline(23, 26, 13, tl[5])
    c.dot(24, 15, wh[5])

    # Shelf 2 (y=18..23): Stationery boxes, sticky-note cubes, kraft tape cartons
    c.rect(5, 20, 9, 23, cd[4])     # kraft box of envelopes
    c.hline(5, 9, 20, cd[6])
    c.dot(7, 21, wh[5])
    c.rect(10, 21, 12, 23, yl[4])   # yellow sticky note cube
    c.rect(10, 19, 12, 20, P["pink"][4])  # pink sticky note pad
    c.rect(18, 19, 22, 23, bl[3])   # blue marker/pen supply box
    c.hline(18, 22, 19, wh[5])
    c.rect(23, 20, 26, 23, gr[3])   # green tape dispenser box
    c.hline(23, 26, 20, gr[5])

    # Shelf 3 (y=25..31): Neat stacks of wrapped A4 Copy Paper Reams!
    # Left stack (x=5..13) & Right stack (x=18..26), 3 reams high each
    for rx in (5, 18):
        for ry, band in [(25, bl[4]), (27, rd[3]), (29, bl[3])]:
            c.rect(rx, ry, rx + 7, ry + 1, wh[5])
            c.hline(rx, rx + 7, ry, wh[6])
            # Wrapper belly band in center
            c.rect(rx + 2, ry, rx + 4, ry + 1, band)
        c.hline(rx, rx + 7, 31, cw[3])

    # Sliding Glass Door Mullions, Recessed Handles & Subtle Specular Glints
    # Center overlapping sliding frame (x=15..16)
    c.vline(15, 10, 33, st[4])
    c.vline(16, 10, 33, st[2])
    c.vline(4, 10, 33, st[3])
    c.vline(27, 10, 33, st[2])
    c.hline(4, 27, 10, st[3])
    c.hline(4, 27, 33, st[4])
    # Recessed door pulls on sliding glass stiles
    c.vline(14, 20, 22, st[5])
    c.vline(17, 20, 22, st[5])
    # Clean diagonal glass sheen dots (restrained, non-X!)
    for gx, gy in [(6, 13), (7, 12), (20, 14), (21, 13), (22, 12), (8, 27), (9, 26)]:
        c.dot(gx, gy, gl[5])

    # Lower Solid Steel Cupboard Doors (y=34..44)
    c.hline(3, 28, 34, wh[5])
    c.rect(4, 35, 15, 43, cw[4])
    c.rect(16, 35, 27, 43, cw[3])
    c.vline(15, 35, 43, st[2])
    c.vline(16, 35, 43, cw[5])
    # Recessed vertical finger slots on lower sliding steel doors
    c.vline(6, 38, 40, ku[1])
    c.vline(7, 38, 40, wh[5])
    c.vline(25, 38, 40, ku[1])
    c.vline(26, 38, 40, cw[5])
    # Dark steel plinth (y=44)
    c.hline(3, 28, 44, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c08-print-station-tbl (3x2 = 48x32, Class A)
# Office print-room prep table holding paper guillotine trimmer, spiral
# binding machine, A4 reams, and stapler
# ---------------------------------------------------------------------------
def gen_print_station_tbl() -> Image.Image:
    c = Canvas(48, 32)
    cr = P["cream"]
    cd = P["cedar"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    tl = P["tile"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]
    gr = P["green"]

    # Ground contact shadow
    c.rect(4, 30, 46, 31, ku[1])
    c.dot(46, 29, ku[1])

    # Strictly vertical prep-table cabinet silhouette: x=2..45, y=6..29
    # Warm birch/cream laminate 3/4 Tabletop Deck: y=6..14 (9px deep Class A top!)
    c.rect(3, 6, 44, 15, cr[4])
    c.hline(3, 44, 6, cd[2])   # back top outline
    c.vline(2, 7, 29, ku[1])   # vertical left outer edge
    c.vline(45, 7, 29, ku[0])  # vertical right outer edge
    c.rect(3, 7, 44, 13, cr[5])
    c.hline(3, 43, 7, cr[6])
    c.vline(3, 7, 13, cr[6])
    # Front tabletop bevel (y=14) + wood edge band (y=15) + under-lip shadow (y=16)
    c.hline(3, 44, 14, cr[6])
    c.hline(3, 44, 15, cd[4])
    c.hline(3, 44, 16, ku[1])

    # Lower Print-Room Storage Base (y=17..29): Steel frame + Left sliding cabinet + Right open paper shelf
    c.rect(3, 17, 44, 28, cw[3])
    c.hline(2, 45, 29, ku[0])
    # Left enclosed supply cabinet doors (x=4..22, y=17..27)
    c.rect(4, 17, 22, 27, cw[4])
    c.vline(13, 17, 27, st[2])
    c.vline(11, 21, 23, st[2])
    c.vline(15, 21, 23, st[2])
    # Right open paper-stock cubby (x=24..43, y=17..27)
    c.rect(24, 17, 43, 27, ku[1])
    c.hline(24, 43, 22, st[4])  # middle shelf divider
    # Upper cubby: color cardstock packs + white A4 reams
    c.rect(25, 19, 30, 21, wh[5])
    c.dot(27, 20, bl[4])
    c.rect(32, 19, 37, 21, yl[4])
    c.rect(38, 19, 42, 21, P["teal"][4])
    # Lower cubby: brown kraft bulk paper carton + white A3 ream stack
    c.rect(25, 24, 33, 27, cd[4])
    c.hline(25, 33, 24, cd[5])
    c.rect(28, 25, 30, 26, wh[5])
    c.rect(35, 24, 42, 27, wh[5])
    c.hline(35, 42, 25, rd[3])
    c.hline(3, 44, 28, st[2])

    # --- OA Equipment arranged on the 3/4 Tabletop (y=2..13) ---
    # 1) Left: Paper Guillotine Trimmer (x=5..16, y=3..12)
    c.rect(5, 6, 15, 12, tl[2])     # dark base edge
    c.rect(5, 5, 14, 11, tl[4])     # slate-blue alignment grid bed
    c.hline(5, 14, 5, st[5])        # top ruler guide bar
    # Fine grid markings + white sheet being trimmed
    c.vline(8, 6, 11, tl[3])
    c.hline(5, 14, 8, tl[3])
    c.rect(7, 6, 13, 10, wh[6])     # crisp white paper on bed
    c.vline(13, 6, 10, cw[3])
    # Raised curved steel guillotine blade arm + dark grip handle on right (x=14..16, y=2..11)
    c.vline(14, 4, 11, st[6])       # steel cutting rail
    c.dot(15, 4, st[6])
    c.dot(15, 3, st[5])
    c.rect(15, 2, 16, 3, ku[0])     # ergonomic raised blade handle
    c.dot(16, 2, rd[3])             # red safety tip

    # 2) Center: Spiral / Comb Binding Machine (x=19..30, y=3..12)
    c.rect(19, 6, 29, 11, ku[2])    # heavy charcoal punch base
    c.rect(20, 5, 28, 8, st[4])     # brushed silver top body
    c.hline(20, 28, 5, st[6])
    # Comb teeth spine rack (y=7..8)
    for tx in range(21, 28, 2):
        c.dot(tx, 7, ku[0])
    # Upright vertical punch lever arm on right of machine (x=29..30, y=2..8)
    c.vline(29, 3, 8, st[5])
    c.rect(29, 2, 30, 3, rd[3])     # red lever knob
    # Freshly bound blue-cover report resting on front apron (x=20..27, y=9..12)
    c.rect(20, 9, 27, 12, bl[4])
    c.hline(20, 27, 9, ku[0])       # black spiral rings along top edge
    c.rect(22, 10, 25, 11, wh[6])   # white title window on report cover

    # 3) Right: Stacked A4 Paper Reams + Office Stapler + Sticky Notes (x=33..43, y=4..12)
    # 2 stacked wrapped A4 reams (x=33..41, y=4..9)
    c.rect(33, 4, 41, 9, cw[4])
    c.rect(33, 4, 41, 6, wh[6])     # top face of top ream
    c.hline(33, 41, 7, cw[2])       # seam between 2 reams
    c.hline(33, 41, 9, cw[3])
    c.rect(36, 4, 38, 9, bl[3])     # blue brand wrapper band
    c.dot(37, 5, wh[6])
    # Classic dark-navy Stapler in front-right (x=38..43, y=10..12)
    c.hline(38, 42, 12, ku[1])      # stapler base
    c.hline(39, 41, 11, st[5])      # metal staple channel
    c.hline(38, 42, 10, nv[3])      # navy top cap
    c.dot(38, 10, nv[4])
    # Small yellow sticky note pad & green highlighter (x=33..36, y=10..12)
    c.rect(33, 10, 35, 12, yl[4])
    c.hline(33, 35, 10, yl[5])
    c.hline(36, 36, 10, gr[4])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c08-archive-box-rack (3x3 = 48x48, Class C)
# Steel office archive shelving loaded with neat numbered white-and-kraft
# banker document storage boxes
# ---------------------------------------------------------------------------
def gen_archive_box_rack() -> Image.Image:
    c = Canvas(48, 48)
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    cr = P["cream"]
    bl = P["blue"]
    rd = P["red"]
    tl = P["teal"]
    gr = P["green"]

    # Ground contact shadow under open Class C rack
    c.rect(4, 45, 45, 46, ku[1])
    c.hline(5, 44, 44, ku[2])

    # Rear vertical posts (offset inward/higher & darker for Class C 3/4 depth)
    for rx in (5, 24, 42):
        c.vline(rx, 3, 43, st[2])
    c.dot(5, 43, ku[0])
    c.dot(24, 43, ku[0])
    c.dot(42, 43, ku[0])

    # Dark back shadow backdrop behind packed tiers so open steel frame pops
    for sy1, sy2 in [(10, 19), (22, 31), (34, 42)]:
        c.rect(5, sy1, 42, sy2, ku[1])

    # Helper to draw a detailed 3/4 Banker Document Storage Box (width=8, height=7)
    def draw_banker_box(
        bx: int,
        by: int,
        is_kraft: bool,
        accent: tuple[int, int, int, int],
        show_top: bool = True,
    ) -> None:
        body_lit = cd[5] if is_kraft else cw[5]
        body_mid = cd[4] if is_kraft else cw[4]
        body_shd = cd[2] if is_kraft else cw[2]
        lid_top = wh[6] if not is_kraft else cr[6]
        lid_front = wh[5] if not is_kraft else wh[6]

        # Main box body (bx..bx+7, by+2..by+7)
        c.rect(bx, by + 2, bx + 7, by + 7, body_mid)
        c.vline(bx, by + 2, by + 7, body_lit)
        c.vline(bx + 7, by + 2, by + 7, body_shd)
        c.hline(bx, bx + 7, by + 7, body_shd)

        # Overhanging Banker Lid (3/4 visible top + 2px front rim)
        if show_top:
            c.hline(bx, bx + 7, by, lid_top)
        c.hline(bx, bx + 7, by + 1, lid_front)
        c.hline(bx, bx + 7, by + 2, cw[2] if not is_kraft else cd[3])  # lid under-shadow

        # Oval hand-grip cutout in upper center + numbered index label below
        c.hline(bx + 3, bx + 4, by + 3, ku[0])
        c.rect(bx + 2, by + 5, bx + 5, by + 6, wh[6])
        c.hline(bx + 2, bx + 3, by + 5, accent)  # color-coded fiscal year tag

    # Top open shelf deck (y=6..9, 4px 3/4 steel shelf plane) + items stored on top!
    c.rect(4, 6, 43, 8, st[4])
    c.hline(4, 43, 6, st[3])
    c.hline(4, 43, 8, st[5])
    c.hline(4, 43, 9, ku[1])

    # Top-tier loose archive boxes & rolled blueprint tubes (y=1..7, full 3/4 tops!)
    draw_banker_box(7, 1, is_kraft=True, accent=rd[3], show_top=True)
    draw_banker_box(15, 1, is_kraft=False, accent=bl[4], show_top=True)
    # Rolled blueprint tubes + flat binder stack on right top bay (x=26..41)
    c.rect(26, 2, 33, 7, cd[4])
    c.rect(26, 2, 33, 3, wh[6])  # 3/4 white lid top
    c.hline(28, 30, 5, bl[4])
    # Two stacked blueprint mailing tubes (x=35..41, y=4..7)
    c.rect(35, 5, 41, 7, cr[5])
    c.hline(35, 41, 5, cr[6])
    c.vline(41, 5, 7, bl[4])     # blue plastic end-cap
    c.rect(36, 3, 40, 4, cr[4])
    c.vline(40, 3, 4, rd[3])     # red plastic end-cap

    # 3 Interior Packed Tiers of Numbered Banker Boxes (4 boxes per tier = 12 boxes)
    tier_configs = [
        # (y_box, [(x, is_kraft, accent), ...])
        (11, [(5, False, bl[4]), (14, False, bl[3]), (25, True, rd[3]), (34, True, rd[4])]),
        (23, [(5, True, tl[4]), (14, False, bl[4]), (25, False, tl[3]), (34, True, gr[4])]),
        (35, [(5, False, gr[3]), (14, True, rd[3]), (25, True, bl[4]), (34, False, bl[3])]),
    ]
    for by, boxes in tier_configs:
        for bx, is_k, acc in boxes:
            draw_banker_box(bx, by, is_kraft=is_k, accent=acc, show_top=True)

    # Front Horizontal Steel Shelf Beams (y=19..20, y=31..32, y=43..44)
    for sy in (19, 31, 43):
        c.hline(3, 44, sy, st[5])
        c.hline(3, 44, sy + 1, st[2])

    # Front Slotted-Angle Vertical Steel Posts (x=3..4, x=23..24, x=43..44, y=3..45)
    for px in (3, 23, 43):
        c.hline(px, px + 1, 2, ku[1])
        c.hline(px, px + 1, 3, st[6])
        c.vline(px, 4, 45, st[5])
        c.vline(px + 1, 4, 45, st[3])
        if px == 3:
            c.vline(2, 3, 45, ku[1])
        if px == 43:
            c.vline(45, 3, 45, ku[0])
        # Slotted angle bolt-hole texture every 4px
        for hy in range(5, 44, 4):
            c.dot(px + 1, hy, ku[1])
        # Rubber floor foot cap at y=45
        c.rect(px, 45, px + 1, 45, ku[0])

    # Corner diagonal gusset plates at top-front corners
    c.dot(5, 9, st[4])
    c.dot(22, 9, st[4])
    c.dot(25, 9, st[4])
    c.dot(42, 9, st[4])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c08-paper-recycle-bin (2x2 = 32x32, Class A)
# Pair of clean corporate recycling & locked confidential paper-shred bins
# with blue/green sorting icons
# ---------------------------------------------------------------------------
def gen_paper_recycle_bin() -> Image.Image:
    c = Canvas(32, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]

    # Shared ground contact shadow
    c.rect(3, 30, 30, 31, ku[1])
    c.dot(30, 29, ku[1])

    # --- LEFT BIN (x=2..15, y=4..29): Locked Confidential Document Shred Bin ---
    c.rect(3, 4, 14, 29, cw[3])
    c.hline(3, 14, 4, nv[1])
    c.vline(2, 5, 28, st[1])
    c.vline(15, 5, 28, ku[1])
    c.hline(2, 15, 29, ku[0])

    # 3/4 Top Navy Security Lid: y=5..9 (5px deep flat/hooded top deck)
    c.rect(3, 5, 14, 9, nv[3])
    c.hline(3, 13, 5, nv[4])
    c.vline(3, 5, 9, nv[4])
    # Narrow confidential paper drop slot + white paper corner slipping inside
    c.hline(5, 12, 7, ku[0])
    c.hline(5, 12, 6, nv[2])
    c.rect(7, 5, 10, 6, wh[6])  # confidential sheet corner entering slot
    c.hline(3, 14, 10, bl[5])   # 1px crisp front lid bevel
    c.hline(3, 14, 11, ku[1])   # 1px lid overhang eave shadow

    # Front steel cabinet body (y=12..28) + brass padlock clasp at top center!
    c.rect(3, 12, 14, 28, cw[4])
    c.vline(3, 12, 28, cw[5])
    c.vline(14, 12, 28, cw[2])
    # Security hasp & brass padlock (x=8..9, y=11..14)
    c.rect(8, 11, 9, 12, st[5])
    c.rect(8, 13, 9, 14, yl[4])
    c.dot(8, 13, yl[5])

    # Blue Confidential / Document Shred Badge (x=5..12, y=17..24)
    c.box(5, 17, 12, 24, bl[2], bl[3])
    c.hline(6, 11, 17, bl[4])
    # White document + shred-lines icon inside blue badge
    c.rect(7, 18, 10, 20, wh[6])
    c.dot(10, 18, bl[4])        # folded page corner
    c.vline(7, 22, 23, wh[6])   # shred strip 1
    c.vline(9, 22, 23, wh[6])   # shred strip 2
    c.vline(10, 22, 23, cw[5])  # shred strip 3
    c.hline(3, 14, 28, st[2])

    # --- RIGHT BIN (x=16..29, y=4..29): Clean Office Paper Recycling Bin ---
    c.rect(17, 4, 28, 29, wh[4])
    c.hline(17, 28, 4, gr[1])
    c.vline(16, 5, 28, st[2])
    c.vline(29, 5, 28, ku[1])
    c.hline(16, 29, 29, ku[0])

    # 3/4 Top Green Recycling Lid: y=5..9 (5px deep 3/4 top deck)
    c.rect(17, 5, 28, 9, gr[3])
    c.hline(17, 27, 5, gr[4])
    c.vline(17, 5, 9, gr[4])
    # Rectangular paper-recycling slot (x=19..26, y=7..8) with clean sheets peeking
    c.rect(19, 7, 26, 8, gr[0])
    c.hline(20, 23, 7, wh[6])
    c.dot(24, 7, tl[5])
    c.hline(17, 28, 10, gr[5])  # 1px crisp front lid bevel
    c.hline(17, 28, 11, cw[2])  # 1px eave shadow

    # Matte-white front body (y=12..28)
    c.rect(17, 12, 28, 28, wh[5])
    c.vline(17, 12, 28, wh[6])
    c.vline(28, 12, 28, cw[3])

    # Green Recycling Sorting Icon Plaque (x=19..26, y=17..24)
    c.box(19, 17, 26, 24, gr[2], gr[3])
    c.hline(20, 25, 17, gr[4])
    # Crisp white 3-arrow recycling triangle loop
    c.hline(22, 23, 19, wh[6])
    c.dot(21, 20, wh[6])
    c.dot(24, 20, wh[6])
    c.dot(20, 22, wh[6])
    c.dot(25, 22, wh[6])
    c.hline(21, 24, 22, wh[6])
    c.dot(22, 22, gr[3])        # break in bottom arrow for crisp loop
    c.hline(17, 28, 28, cw[2])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c08-mail-trolley-off (2x2 = 32x32, Class C)
# Rolling chrome 2-tier office mailroom cart loaded with hanging file folders,
# kraft courier envelopes, and packages
# ---------------------------------------------------------------------------
def gen_mail_trolley_off() -> Image.Image:
    c = Canvas(32, 32)
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    cr = P["cream"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]

    # Ground contact shadow under open rolling cart
    c.rect(4, 29, 29, 30, ku[1])
    c.hline(6, 27, 28, ku[2])

    # Rear legs & rear swivel casters (Class C depth offset: higher y=25..27, darker)
    c.vline(6, 15, 25, st[2])
    c.vline(25, 15, 25, st[2])
    c.rect(5, 26, 7, 27, ku[1])
    c.rect(24, 26, 26, 27, ku[1])

    # Lower Basket / Parcel Shelf (x=4..27, y=19..25)
    c.rect(5, 19, 26, 24, st[2])  # rear/floor wire mesh plane
    # Loaded Parcels on Lower Tier:
    # 1) Corrugated kraft parcel box on left (x=6..16, y=18..24) with 3/4 top & shipping label
    c.rect(6, 18, 16, 24, cd[4])
    c.rect(6, 18, 16, 19, cd[6])  # 3/4 box top plane
    c.hline(10, 12, 18, cr[5])    # packing tape across top
    c.vline(11, 18, 22, cr[5])    # tape flap down front
    c.vline(16, 19, 24, cd[2])    # shaded right edge
    c.rect(7, 21, 10, 23, wh[6])  # white courier barcode label
    c.dot(8, 22, ku[2])
    # 2) Crisp white/blue courier padded mailer stack on right (x=17..25, y=19..24)
    c.rect(17, 19, 25, 21, wh[6])
    c.hline(17, 25, 20, bl[4])    # express courier blue stripe
    c.rect(17, 22, 25, 24, cd[5]) # flat kraft document box underneath
    c.dot(23, 23, rd[3])

    # Front chrome wire rail of lower tray (y=24..25)
    c.hline(4, 27, 24, st[5])
    c.hline(4, 27, 25, st[2])
    for wx in range(7, 26, 3):
        c.dot(wx, 23, st[4])

    # Upper Wire Mail Basket (x=4..27, y=7..16)
    c.hline(5, 26, 7, st[3])      # rear chrome rim of upper basket
    c.rect(5, 8, 26, 15, ku[2])   # basket interior

    # Hanging File Folders (left-center x=5..18, y=5..14) + Tall Kraft Courier Envelopes (right x=19..25, y=3..14)
    # Packed color-coded suspension folders with white index tabs
    folder_stripes = [
        (6, 13, 5, tl[4], tl[3]),
        (7, 14, 6, tl[5], tl[4]),
        (9, 16, 5, bl[4], bl[3]),
        (10, 17, 7, yl[4], yl[3]),
        (12, 18, 8, gr[4], gr[3]),
        (6, 17, 9, cr[5], cr[4]),
    ]
    for fx1, fx2, fy, f_top, f_body in folder_stripes:
        c.hline(fx1, fx2, fy, f_top)
        c.rect(fx1, fy + 1, fx2, min(14, fy + 4), f_body)
        c.vline(fx2, fy, min(14, fy + 4), ku[2])  # crisp folder separation
    # Crisp white index tabs staggered across folder tops
    c.hline(7, 9, 4, wh[6])
    c.hline(12, 14, 5, wh[6])
    c.hline(8, 10, 7, wh[6])
    c.hline(14, 16, 8, rd[4])

    # Tall upright Kraft Manila Courier Envelopes & Padded Mailer on right (x=19..25, y=3..14)
    c.rect(19, 3, 24, 13, cd[5])
    c.hline(19, 24, 3, cd[6])
    c.vline(24, 4, 13, cd[3])
    c.rect(20, 5, 23, 7, wh[6])   # white address label
    c.dot(22, 6, rd[3])           # red priority stamp
    # Second white express envelope tucked in front-right (x=21..25, y=6..14)
    c.rect(21, 6, 25, 14, wh[6])
    c.hline(21, 25, 7, bl[4])     # blue airmail/courier header
    c.hline(22, 24, 9, cw[3])

    # Front Open Chrome Wire Basket Frame of Upper Tier (x=4..27, y=10..16)
    c.hline(4, 27, 10, st[6])     # bright chrome front top rim
    c.hline(4, 27, 15, st[5])     # bright chrome basket bottom rail
    c.hline(4, 27, 16, ku[1])     # under-rail shadow
    # Vertical chrome wire ribs letting folder/envelope colors show through!
    for wx in range(6, 27, 3):
        c.vline(wx, 11, 14, st[4])

    # Tubular Chrome Push Handles & Front Vertical Frame Tubes (x=2..4 & x=27..29)
    # Left curved push handle (x=2..4, y=5..10) + front left leg (x=3..4, y=8..28)
    c.hline(2, 4, 5, st[6])
    c.vline(2, 6, 9, ku[2])       # black foam push-grip sleeve
    c.hline(2, 3, 10, st[4])
    c.vline(3, 6, 27, ku[1])
    c.vline(4, 6, 27, st[6])

    # Right curved push handle (x=27..29, y=5..10) + front right leg (x=27..28, y=8..28)
    c.hline(27, 29, 5, st[6])
    c.vline(29, 6, 9, ku[1])      # foam grip
    c.hline(28, 29, 10, st[3])
    c.vline(27, 6, 27, st[5])
    c.vline(28, 6, 27, ku[1])

    # Front Swivel Caster Wheels (lower y=28..30, brighter forks)
    for cx in (3, 26):
        c.hline(cx, cx + 2, 28, st[4])
        c.rect(cx, 29, cx + 1, 30, ku[0])
        c.dot(cx + 1, 29, st[3])

    return c.img


# ---------------------------------------------------------------------------
# Batch Manifest & QA Contact Sheet Renderer
# ---------------------------------------------------------------------------
SPECS = [
    ("mo2k-c08-copier-mfp-lg", "2x2 (32x32)", "Class A", gen_copier_mfp_lg),
    ("mo2k-c08-shredder-comm", "1x2 (16x32)", "Class A", gen_shredder_comm),
    ("mo2k-c08-plotter-printer", "3x2 (48x32)", "Class C", gen_plotter_printer),
    ("mo2k-c08-file-cabinet-4d", "1x3 (16x48)", "Class A", gen_file_cabinet_4d),
    ("mo2k-c08-file-cabinet-wide", "2x2 (32x32)", "Class A", gen_file_cabinet_wide),
    ("mo2k-c08-supply-cabinet", "2x3 (32x48)", "Class A", gen_supply_cabinet),
    ("mo2k-c08-print-station-tbl", "3x2 (48x32)", "Class A", gen_print_station_tbl),
    ("mo2k-c08-archive-box-rack", "3x3 (48x48)", "Class C", gen_archive_box_rack),
    ("mo2k-c08-paper-recycle-bin", "2x2 (32x32)", "Class A", gen_paper_recycle_bin),
    ("mo2k-c08-mail-trolley-off", "2x2 (32x32)", "Class C", gen_mail_trolley_off),
]


def verify_local(name: str, img: Image.Image) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{name}: pure black #000000 at ({x},{y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{name}: palette violation {(r,g,b)} at ({x},{y})")


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 268
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c08_b05 (OA / Copier / Shredder / Cabinets / Mailroom) - 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, dim_label, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        # Card background
        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(44, 46, 62, 255),
            outline=(78, 82, 104, 255),
            width=1,
        )

        # Scaled sprite stage with 16px*4 = 64px checker tile grid
        up_w, up_h = img.width * scale, img.height * scale
        sx = cx + (cell_w - up_w) // 2
        sy = cy + 16 + (196 - up_h) // 2

        for ty in range(0, up_h, 16 * scale):
            for tx in range(0, up_w, 16 * scale):
                checker = ((tx // 64) + (ty // 64)) % 2 == 0
                bg_c = (58, 62, 80, 255) if checker else (50, 54, 70, 255)
                draw.rectangle(
                    [sx + tx, sy + ty, sx + min(tx + 64, up_w) - 1, sy + min(ty + 64, up_h) - 1],
                    fill=bg_c,
                )
        draw.rectangle([sx - 1, sy - 1, sx + up_w, sy + up_h], outline=(98, 104, 128, 255), width=1)

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx, sy))

        # Labels
        short_id = sid.replace("mo2k-c08-", "")
        draw.text((cx + 12, cy + 218), short_id, fill=(252, 250, 244, 255), font=font)
        badge_col = (134, 184, 200, 255) if fclass == "Class A" else (164, 220, 192, 255)
        draw.text((cx + 12, cy + 236), f"{dim_label} | {fclass}", fill=badge_col, font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, dim_label, fclass, fn in SPECS:
        img = fn()
        verify_local(sid, img)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, dim_label, fclass, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height}, {fclass})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
