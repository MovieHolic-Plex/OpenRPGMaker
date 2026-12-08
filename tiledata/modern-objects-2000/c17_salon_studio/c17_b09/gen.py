#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b09
인쇄소·문구출력실·복사방·인테리어 쇼룸 10종 (Euljiro Print Shop & Seongsu Design Studio)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
BATCH_DIR = ROOT / "tiledata/modern-objects-2000/c17_salon_studio/c17_b09"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    _raw_pal = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in _raw_pal.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, name: str) -> Image.Image:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")
        return self.img


# ---------------------------------------------------------------------------
# 1. mo2k-c17-plotter-printer (3x2 = 48x32, Class A)
# Wide-format architectural plotter printer on wheeled stand outputting
# blue-line building blueprint into a fabric catch basket
# ---------------------------------------------------------------------------
def draw_plotter_printer() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    ku, st, cw, wh, gl, bl, asph, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"],
        P["glass"], P["blue"], P["asphalt"], P["pavement"]
    )

    # Ground contact shadow (opaque dark pavement tone, shifted slightly right-down)
    c.rect(4, 29, 44, 30, pav[0])
    c.hline(5, 43, 31, asph[0])

    # Wheeled steel stand legs & side feet (3/4 depth: rear caster higher, front caster lower)
    # Left leg assembly
    c.rect(4, 26, 8, 29, st[2])
    c.hline(4, 8, 26, st[4])
    c.rect(5, 16, 7, 27, st[2])
    c.vline(5, 16, 27, st[4])
    c.vline(7, 16, 27, ku[1])
    # Left casters
    c.rect(3, 27, 4, 28, ku[1])
    c.rect(7, 29, 8, 30, ku[0])
    c.set(7, 29, st[4])

    # Right leg assembly
    c.rect(39, 26, 43, 29, st[2])
    c.hline(39, 43, 26, st[4])
    c.rect(40, 16, 42, 27, st[2])
    c.vline(40, 16, 27, st[4])
    c.vline(42, 16, 27, ku[1])
    # Right casters
    c.rect(39, 29, 40, 30, ku[0])
    c.set(39, 29, st[4])
    c.rect(43, 27, 44, 28, ku[1])

    # Rear horizontal stabilizer bar
    c.hline(8, 39, 20, ku[2])
    c.hline(8, 39, 21, ku[1])

    # Suspended fabric catch basket (hammock sling between legs)
    c.rect(8, 21, 39, 27, asph[1])
    c.rect(9, 22, 38, 26, asph[2])
    c.hline(9, 38, 27, ku[0])
    # Vertical fabric pleats in basket
    for px_x in (13, 19, 24, 29, 34):
        c.vline(px_x, 22, 26, asph[1])
        c.vline(px_x + 1, 23, 26, asph[3])
    # Front steel basket support rod
    c.hline(7, 40, 23, st[4])
    c.hline(7, 40, 24, ku[1])

    # Upper Wide-Format Plotter Body (Class A: 7px flat 3/4 top deck y=2..8)
    c.box_outline(2, 2, 45, 16, ku[1])
    # Top 3/4 plane (y=3..8)
    c.rect(3, 3, 44, 8, ku[3])
    c.hline(3, 44, 3, ku[4])
    # Left & right light-grey industrial end-caps on top plane
    c.rect(3, 3, 7, 8, cw[3])
    c.hline(3, 7, 3, cw[4])
    c.rect(38, 3, 44, 8, cw[3])
    c.hline(38, 44, 3, cw[4])

    # Smoked blue-glass roll cover window on top plane (x=9..36, y=3..7)
    c.rect(9, 3, 36, 7, gl[1])
    c.hline(9, 36, 3, gl[2])
    # Visible white paper roll + steel spindle + CMYK ink carriage inside cover!
    c.hline(11, 34, 5, wh[5])
    c.hline(11, 34, 6, cw[3])
    c.hline(10, 35, 4, st[4])  # carriage rail
    # Ink printhead carriage at x=24..28
    c.rect(24, 4, 28, 6, ku[1])
    c.set(25, 5, bl[4])             # Cyan
    c.set(26, 5, P["pink"][3])      # Magenta
    c.set(27, 5, P["yellow"][4])    # Yellow

    # Right top touchscreen LCD panel (x=39..43, y=4..7)
    c.rect(39, 4, 43, 7, ku[0])
    c.rect(40, 5, 42, 6, gl[4])
    c.set(40, 5, gl[6])
    c.set(43, 4, P["green"][4])  # Ready LED

    # Crisp 1px front edge highlight (y=9) + 1px eave shadow (y=10)
    c.hline(3, 44, 9, ku[5])
    c.hline(3, 7, 9, cw[5])
    c.hline(38, 44, 9, cw[5])
    c.hline(3, 44, 10, ku[1])

    # Front vertical housing apron (y=11..15)
    c.rect(3, 11, 44, 15, cw[3])
    c.rect(3, 14, 44, 15, cw[2])
    c.rect(8, 11, 37, 15, ku[2])
    # Paper output throat slot
    c.rect(9, 12, 36, 13, ku[0])
    c.hline(9, 36, 11, st[4])

    # Crisp Blue-Line Architectural Blueprint feeding down into catch basket!
    # Sheet spans x=11..34, y=13..25 (draping over basket rod & curling inside)
    c.rect(11, 13, 34, 25, cw[5])
    c.hline(11, 34, 13, cw[3])  # shadow right under slot
    c.vline(11, 13, 25, bl[5])
    c.vline(34, 13, 25, cw[3])
    # Curled bottom edge resting inside catch basket
    c.hline(12, 33, 25, bl[5])
    c.hline(12, 33, 26, cw[4])

    # Architectural floor-plan blue-line drawing details on the sheet!
    c.box_outline(13, 14, 32, 24, bl[3])
    # Building floorplan rooms, corridors, stairwell & title block
    c.box_outline(14, 15, 22, 20, bl[2])
    c.vline(18, 15, 20, bl[3])
    c.hline(14, 22, 18, bl[4])
    c.box_outline(24, 15, 31, 19, bl[2])
    # Diagonal roof/stair hatching ticks
    c.set(25, 16, bl[4])
    c.set(27, 17, bl[4])
    c.set(29, 18, bl[4])
    # Title block in bottom-right of blueprint
    c.rect(25, 21, 31, 23, bl[3])
    c.hline(26, 30, 22, cw[5])
    # Elevation grid lines on bottom-left
    c.hline(14, 23, 22, bl[4])
    c.vline(16, 21, 23, bl[3])
    c.vline(20, 21, 23, bl[3])

    # Re-draw front basket rod slightly overlapping the curled bottom sheet so sheet sits IN basket
    c.hline(8, 10, 23, st[4])
    c.hline(35, 39, 23, st[4])
    c.hline(11, 34, 24, st[4])

    return c.save("mo2k-c17-plotter-printer")


# ---------------------------------------------------------------------------
# 2. mo2k-c17-pro-press-copy (4x2 = 64x32, Class A)
# Long commercial print-shop production digital press with multi-tray paper
# feeders, touch console, and booklet stapler finisher
# ---------------------------------------------------------------------------
def draw_pro_press_copy() -> Image.Image:
    c = Canvas(4, 2)  # 64x32
    ku, st, cw, wh, gl, bl, pk, yl, rd, gr, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["glass"],
        P["blue"], P["pink"], P["yellow"], P["red"], P["green"], P["pavement"]
    )

    # Ground shadow across all 3 docked modules
    c.rect(3, 29, 62, 30, pav[0])
    c.hline(7, 61, 31, ku[0])

    # =======================================================================
    # MODULE 1 (LEFT, x=2..19): Booklet Stapler Finisher & Output Stacker
    # =======================================================================
    # Finisher cabinet x=8..19, y=6..29 (6px flat 3/4 top y=6..11)
    c.box_outline(8, 6, 19, 29, ku[1])
    c.rect(9, 7, 18, 11, ku[3])
    c.hline(9, 18, 7, ku[4])
    # Top escape hatch vent grilles
    c.hline(11, 16, 9, ku[2])
    # Front lip (y=12) + eave (y=13)
    c.hline(9, 18, 12, ku[5])
    c.hline(9, 18, 13, ku[1])
    # Front vertical door (y=14..28)
    c.rect(9, 14, 18, 28, cw[3])
    c.vline(9, 14, 28, cw[4])
    c.box_outline(10, 15, 17, 26, cw[2])
    # Booklet staple status window + handle
    c.rect(11, 16, 15, 19, gl[1])
    c.set(12, 17, gl[4])
    c.set(14, 18, yl[4])
    c.vline(16, 20, 23, ku[1])
    c.rect(9, 27, 18, 28, ku[2])

    # Side cantilevered saddle-stitched booklet catch tray (x=1..8, y=14..22)
    c.rect(1, 18, 8, 21, ku[2])
    c.hline(1, 8, 18, ku[4])
    c.hline(2, 8, 22, ku[1])
    # Neat jogged stack of colorful printed booklets resting on output tray
    c.rect(3, 15, 8, 18, wh[5])
    c.hline(3, 8, 15, wh[6])
    c.rect(4, 15, 7, 16, rd[3])  # printed red magazine cover header
    c.set(5, 16, yl[4])
    c.hline(3, 8, 18, cw[3])     # page stack thickness lines

    # =======================================================================
    # MODULE 2 (CENTER, x=19..44): Main Production Press Engine + Touch Console
    # =======================================================================
    c.box_outline(19, 4, 44, 29, ku[1])
    # 7px flat 3/4 top deck (y=5..10)
    c.rect(20, 5, 43, 10, ku[3])
    c.hline(20, 43, 5, ku[4])
    # Upper ADF / scanner feeder unit sitting on left-center of top deck
    c.box_outline(22, 2, 35, 8, ku[1])
    c.rect(23, 3, 34, 7, cw[4])
    c.hline(23, 34, 3, cw[5])
    c.hline(23, 34, 7, cw[2])
    c.rect(23, 2, 30, 4, cw[3])  # ADF top paper bridge
    c.hline(23, 30, 2, cw[5])
    c.rect(31, 4, 34, 6, wh[6])  # crisp white paper stack in ADF feeder
    # Front lip (y=11) + eave shadow (y=12)
    c.hline(20, 43, 11, ku[5])
    c.hline(20, 43, 12, ku[1])

    # Front vertical body of main press (y=13..28)
    c.rect(20, 13, 43, 28, ku[2])
    # Upper CMYK Toner Bay smoked window (x=22..35, y=13..18)
    c.rect(21, 13, 36, 18, ku[0])
    # 4 distinct C-M-Y-K industrial toner bottles/drums visible!
    c.rect(23, 14, 24, 17, bl[4])  # Cyan
    c.hline(23, 24, 14, bl[5])
    c.rect(26, 14, 27, 17, pk[3])  # Magenta
    c.hline(26, 27, 14, pk[4])
    c.rect(29, 14, 30, 17, yl[4])  # Yellow
    c.hline(29, 30, 14, yl[5])
    c.rect(32, 14, 33, 17, st[3])  # Black (K)
    c.hline(32, 33, 14, st[5])
    # Accent red brand stripe across center press
    c.hline(20, 43, 19, rd[3])

    # Twin lower front service doors (y=20..27)
    c.rect(21, 20, 31, 27, cw[3])
    c.vline(21, 20, 27, cw[4])
    c.rect(32, 20, 42, 27, cw[3])
    c.vline(32, 20, 27, cw[2])
    # Recessed vertical door latches
    c.vline(30, 22, 25, ku[1])
    c.vline(33, 22, 25, ku[1])
    c.rect(20, 28, 43, 28, ku[1])

    # Articulated Operator Touchscreen Console Arm (x=37..45, y=1..9)
    c.vline(38, 7, 12, st[3])  # swivel post
    c.box_outline(37, 1, 45, 7, ku[0])
    c.rect(38, 2, 44, 6, gl[1])
    # UI waveform / CMYK density bars on operator screen
    c.vline(39, 3, 5, bl[4])
    c.vline(40, 4, 5, pk[3])
    c.vline(41, 3, 5, yl[4])
    c.rect(42, 3, 43, 5, wh[5])
    # Status beacon tower light at x=21, y=1..3
    c.set(21, 1, gr[4])
    c.set(21, 2, yl[4])
    c.set(21, 3, st[3])

    # =======================================================================
    # MODULE 3 (RIGHT, x=44..61): High-Capacity Multi-Tray Paper Deck Feeder
    # =======================================================================
    c.box_outline(44, 6, 61, 29, ku[1])
    # 6px flat 3/4 top deck (y=7..11)
    c.rect(45, 7, 60, 11, cw[4])
    c.hline(45, 60, 7, cw[5])
    # Recessed paper-pack staging tray on top
    c.rect(48, 8, 57, 10, cw[3])
    c.rect(49, 8, 54, 9, wh[6])  # spare ream of SRA3 paper on top
    # Front lip (y=12) + eave (y=13)
    c.hline(45, 60, 12, wh[5])
    c.hline(45, 60, 13, cw[1])

    # 3 Stacked High-Capacity Vacuum Paper Feed Drawers (y=14..27)
    for idx, ty in enumerate((14, 19, 24)):
        th = 4 if idx < 2 else 3
        c.rect(45, ty, 60, ty + th, cw[3])
        c.hline(45, 60, ty, cw[4])
        if ty + th < 28:
            c.hline(45, 60, ty + th, ku[1])
        # Drawer pull pocket
        c.rect(50, ty + 1, 55, ty + 2, ku[1])
        c.hline(50, 55, ty + 1, ku[0])
        # Paper size badge (A3 / A4 / B4) & green active LED
        c.rect(46, ty + 1, 47, ty + 2, bl[3])
        c.set(58, ty + 1, gr[4] if idx < 2 else yl[4])

    c.hline(45, 60, 28, ku[2])

    return c.save("mo2k-c17-pro-press-copy")


# ---------------------------------------------------------------------------
# 3. mo2k-c17-paper-guillotine (2x2 = 32x32, Class A)
# Heavy industrial light-grey print-shop electric paper-stack guillotine cutter
# with orange safety shield and stacked white reams
# ---------------------------------------------------------------------------
def draw_paper_guillotine() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    ku, st, cw, wh, cr, orng, rd, gr, yl, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["orange"], P["red"], P["green"], P["yellow"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(3, 29, 29, 30, pav[0])
    c.hline(5, 28, 31, ku[0])

    # Lower Heavy Cast-Iron Base Cabinet (x=4..27, y=20..29)
    c.box_outline(4, 20, 27, 29, ku[1])
    c.rect(5, 21, 26, 28, cw[2])
    c.vline(5, 21, 28, cw[3])
    c.vline(26, 21, 28, cw[1])
    # Open central ream storage cubby under bed (x=8..23, y=22..28)
    c.rect(8, 22, 23, 28, ku[0])
    # Neat stacked white & cream uncut paper reams inside cubby
    c.rect(9, 24, 15, 27, wh[5])
    c.hline(9, 15, 24, wh[6])
    c.hline(9, 15, 26, cw[3])
    c.rect(17, 23, 22, 27, cr[5])
    c.hline(17, 22, 23, cr[6])
    c.hline(17, 22, 25, cr[3])

    # Extended Precision Polished Steel Cutting Table Bed (x=2..29, y=15..20)
    # 5px deep 3/4 workbed surface (y=15..18) + front lip (y=19) + apron (y=20)
    c.box_outline(2, 14, 29, 20, st[1])
    c.rect(3, 15, 28, 18, st[5])
    c.hline(3, 28, 15, st[6])
    # Side air-table extension wings with measurement guide lines
    c.vline(7, 15, 18, st[3])
    c.vline(24, 15, 18, st[3])
    # Front lip highlight & dual two-hand safety activation buttons on front apron!
    c.hline(3, 28, 19, wh[5])
    c.hline(3, 28, 20, st[2])
    c.rect(4, 19, 6, 20, orng[4])   # Left palm safety switch
    c.rect(25, 19, 27, 20, orng[4]) # Right palm safety switch
    c.set(15, 20, rd[4])            # Central emergency E-stop mushroom

    # Thick White Paper Stack resting inside throat on cutting bed (x=10..21, y=12..17)
    c.rect(10, 12, 21, 17, wh[6])
    c.rect(10, 15, 21, 17, wh[4])
    c.hline(10, 21, 16, cw[3])
    # Glowing red optical cut-line laser across the paper stack!
    c.hline(10, 21, 14, rd[4])

    # Upper Guillotine Bridge Arch (x=4..27, y=2..15, Class A: 6px flat 3/4 top y=2..7)
    c.box_outline(4, 2, 27, 9, st[1])
    # Left & right heavy vertical pillars down to bed (y=9..15)
    c.rect(4, 9, 8, 15, cw[3])
    c.vline(4, 2, 15, st[1])
    c.vline(8, 9, 15, st[2])
    c.vline(5, 3, 14, cw[4])

    c.rect(23, 9, 27, 15, cw[3])
    c.vline(27, 2, 15, st[1])
    c.vline(23, 9, 15, st[2])
    c.vline(26, 3, 14, cw[2])

    # 6px 3/4 flat top crown (y=3..7)
    c.rect(5, 3, 26, 7, cw[4])
    c.hline(5, 26, 3, cw[5])
    c.rect(9, 4, 22, 6, cw[3])  # top motor access plate
    # Front lip of arch (y=8) + front control fascia (y=9..10)
    c.hline(5, 26, 8, wh[6])
    c.rect(5, 9, 26, 10, st[2])
    # Digital backgauge readout LCD in center of arch fascia (x=11..20, y=7..9)
    c.rect(11, 7, 20, 9, ku[0])
    c.hline(12, 16, 8, gr[4])  # green mm digits "420.0"
    c.set(18, 8, yl[4])
    c.set(19, 8, cw[4])

    # Diagonal Shear Blade & Orange Safety Acrylic Guard Shield (x=8..23, y=10..15)
    # Angled steel guillotine blade edge above paper
    c.hline(9, 15, 11, st[6])
    c.hline(16, 22, 12, st[5])
    # Distinctive Orange Safety Shield with vertical safety ribs
    c.box_outline(8, 10, 23, 15, orng[3])
    c.hline(9, 22, 10, orng[4])
    for sx in (10, 14, 18, 21):
        c.vline(sx, 11, 14, orng[4])
    c.set(9, 11, orng[5])
    c.set(22, 14, orng[2])

    # Handwheel fine-adjustment knob on right side pillar
    c.rect(28, 8, 29, 11, ku[1])
    c.set(28, 9, st[5])

    return c.save("mo2k-c17-paper-guillotine")


# ---------------------------------------------------------------------------
# 4. mo2k-c17-binding-station (3x2 = 48x32, Class A)
# Copy-shop finishing table equipped with a spiral coil punch binder,
# thermal pouch laminator, and neat bins of colored binding spines
# ---------------------------------------------------------------------------
def draw_binding_station() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    ku, st, cw, wh, cr, wd, cd, gl, rd, yl, bl, tl, pk, gr, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["wood"], P["cedar"], P["glass"], P["red"], P["yellow"],
        P["blue"], P["teal"], P["pink"], P["green"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(3, 29, 45, 30, pav[0])
    c.hline(4, 44, 31, ku[0])

    # Sturdy steel table legs & lower storage shelf (y=18..29)
    c.rect(3, 19, 5, 29, ku[1])
    c.vline(4, 19, 28, st[2])
    c.rect(42, 19, 44, 29, ku[1])
    c.vline(43, 19, 28, st[2])

    # Lower supply shelf (x=5..42, y=23..28)
    c.rect(5, 24, 42, 28, ku[2])
    c.hline(5, 42, 24, st[3])
    c.hline(5, 42, 28, ku[0])
    # Supplies stored on lower shelf:
    # 1) Clear PVC binding cover packs (left, x=7..16)
    c.rect(7, 21, 16, 26, gl[4])
    c.hline(7, 16, 21, gl[6])
    c.hline(8, 15, 23, gl[5])
    c.box_outline(7, 21, 16, 26, gl[2])
    # 2) Wrapped A4 copy paper ream boxes (center, x=18..30)
    c.rect(18, 21, 24, 26, wh[5])
    c.hline(18, 24, 22, bl[3])  # blue wrapper band
    c.rect(25, 22, 31, 26, wh[4])
    c.hline(25, 31, 23, rd[3])  # red wrapper band
    # 3) Black leatherette thesis hardcovers (right, x=33..40)
    c.rect(33, 21, 40, 26, ku[1])
    c.hline(33, 40, 21, ku[3])
    c.set(36, 23, yl[4])  # gold foil stamp

    # Copy-Shop Laminated Worktable Top (Class A: deep 10px 3/4 top y=8..17)
    c.box_outline(2, 8, 45, 19, cd[1])
    c.rect(3, 9, 44, 16, cr[5])
    c.hline(3, 44, 9, cr[6])
    # Crisp front edge highlight (y=17) + oak apron (y=18)
    c.hline(3, 44, 17, wh[6])
    c.hline(3, 44, 18, cd[3])

    # -----------------------------------------------------------------------
    # EQUIPMENT 1 (LEFT, x=4..17, y=3..15): Spiral Coil Punch & Binder Machine
    # -----------------------------------------------------------------------
    # Standing white report sheet inserted vertically in punch slot (x=7..13, y=2..8)
    c.rect(7, 2, 13, 8, wh[6])
    c.box_outline(7, 2, 13, 8, cw[2])
    c.hline(8, 12, 4, bl[3])  # report cover title bar
    c.hline(8, 11, 6, cw[3])

    # Heavy punch body (x=4..16, y=6..15) with 4px top deck
    c.box_outline(4, 6, 16, 15, st[1])
    c.rect(5, 7, 15, 10, st[4])
    c.hline(5, 15, 7, st[5])
    c.hline(6, 14, 8, ku[0])  # vertical paper punch throat
    # Row of silver punch pins
    for px_x in range(6, 15, 2):
        c.set(px_x, 9, st[6])
    c.hline(5, 15, 11, st[6])  # front edge of binder
    c.rect(5, 12, 15, 14, ku[2])
    # Spiral coil roller bar on front with black coil
    c.hline(6, 14, 13, ku[0])
    for px_x in range(6, 15, 2):
        c.set(px_x, 14, st[5])
    # Upright chrome punch handle lever on right side of machine (x=17, y=2..11)
    c.vline(17, 4, 11, st[5])
    c.set(16, 11, ku[1])
    c.rect(16, 2, 18, 3, rd[3])  # red ergonomic ball knob
    c.set(16, 2, rd[4])

    # -----------------------------------------------------------------------
    # EQUIPMENT 2 (CENTER, x=20..33, y=6..16): Thermal Pouch Laminator
    # -----------------------------------------------------------------------
    c.box_outline(20, 6, 33, 13, ku[0])
    # 4px 3/4 top hood (y=7..10)
    c.rect(21, 7, 32, 10, P["navy"][2])
    c.hline(21, 32, 7, P["navy"][3])
    c.rect(23, 8, 30, 9, ku[2])  # heat vent grille
    c.set(31, 8, gr[4])          # green READY LED
    c.set(31, 9, P["orange"][4]) # amber HEAT LED
    # Front lip & feed exit slot
    c.hline(21, 32, 11, st[5])
    c.rect(21, 12, 32, 13, ku[1])
    # Glossy laminated menu/poster card emerging forward onto tabletop (x=23..30, y=12..16)
    c.rect(23, 12, 30, 16, gl[5])
    c.hline(23, 30, 16, gl[6])
    c.rect(24, 13, 29, 15, wh[6])
    c.rect(25, 13, 27, 14, pk[3])
    c.set(28, 14, yl[4])
    c.set(24, 12, gl[6])  # diagonal plastic sheen

    # -----------------------------------------------------------------------
    # EQUIPMENT 3 (RIGHT, x=35..43, y=5..15): Slotted Bin of Colored Binding Spines
    # -----------------------------------------------------------------------
    # Small scissors / corner-rounder punch tool on table at x=18, y=13..15
    c.set(18, 13, st[5])
    c.set(18, 14, rd[4])
    c.set(19, 14, rd[3])

    c.box_outline(35, 5, 43, 15, ku[1])
    c.rect(36, 6, 42, 14, ku[2])
    c.hline(36, 42, 10, ku[4])  # 2-tier divider
    # Top tier colorful plastic comb/coil spines with spiral rib highlights
    c.rect(36, 6, 37, 9, rd[3])
    c.set(36, 7, rd[5]); c.set(36, 9, rd[5])
    c.rect(38, 6, 39, 9, yl[3])
    c.set(38, 7, yl[5]); c.set(38, 9, yl[5])
    c.rect(40, 6, 42, 9, tl[3])
    c.set(40, 7, tl[5]); c.set(40, 9, tl[5])
    # Bottom tier colorful spines (blue, white, pink)
    c.rect(36, 11, 37, 14, bl[3])
    c.set(36, 12, bl[5]); c.set(36, 14, bl[5])
    c.rect(38, 11, 39, 14, cw[4])
    c.set(38, 12, wh[6]); c.set(38, 14, wh[6])
    c.rect(40, 11, 42, 14, pk[3])
    c.set(40, 12, pk[5]); c.set(40, 14, pk[5])

    return c.save("mo2k-c17-binding-station")


# ---------------------------------------------------------------------------
# 5. mo2k-c17-paper-swatch-wl (3x3 = 48x48, Class A)
# Graphic-design studio tall cubby wall neatly organized with gradient-sorted
# pastel and vivid cardstock paper reams
# ---------------------------------------------------------------------------
def draw_paper_swatch_wl() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    cd, wd, dw, wh, cr, ki, cw, yl, orng, pk, rd, mp, br, tl, gr, md, bl, nv, ku, pav = (
        P["cedar"], P["wood"], P["darkwood"], P["white"], P["cream"], P["kinari"],
        P["coolwhite"], P["yellow"], P["orange"], P["pink"], P["red"], P["maple"],
        P["brick"], P["teal"], P["green"], P["midori"], P["blue"], P["navy"],
        P["kuro"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(2, 45, 46, 46, pav[0])
    c.hline(3, 45, 47, ku[0])

    # Outer Wooden Cabinet Shell (x=2..45, y=2..45)
    c.box_outline(2, 2, 45, 45, dw[1])

    # Class A 3/4 Top Plank Surface (y=3..8, 6px deep interior + top border = 7px top!)
    c.rect(3, 3, 44, 7, cd[4])
    c.hline(3, 44, 3, cd[5])
    c.hline(3, 44, 5, cd[3])  # horizontal two-board joinery seam
    # Subtle natural oak wood grain streaks on top plane
    c.hline(7, 16, 4, cd[5])
    c.hline(24, 35, 6, cd[3])
    c.hline(14, 22, 7, cd[5])
    # Crisp 1px front lip highlight (y=8) + 1px eave shadow (y=9)
    c.hline(3, 44, 8, cd[6])
    c.hline(3, 44, 9, dw[2])

    # Side cabinet walls (x=3..4 and x=43..44)
    c.rect(3, 10, 4, 43, cd[3])
    c.rect(43, 10, 44, 43, cd[2])

    # Base toe-kick plinth (y=43..44)
    c.rect(3, 43, 44, 44, wd[2])
    c.hline(3, 44, 43, cd[2])

    # 4 Columns x 5 Tiers = 20 Flat-File Specialty Paper Cubbies!
    # Interior x=5..42 (38px): 4 cols of 8px width + 3 vertical dividers of 2px width:
    # Col 0: 5..12 | div 13..14 | Col 1: 15..22 | div 23..24 | Col 2: 25..32 | div 33..34 | Col 3: 35..42
    col_x = [(5, 12), (15, 22), (25, 32), (35, 42)]
    for dx in (13, 23, 33):
        c.vline(dx, 10, 42, cd[3])
        c.vline(dx + 1, 10, 42, wd[2])

    # 5 Tiers between y=10..42 (each tier 6px cavity + 1px wooden shelf lip):
    # Tier y0: 10, 17, 24, 31, 38 (heights: 5px cavity + shelf at 15/16, etc.)
    # Let's space 5 tiers cleanly across y=10..42 (33px):
    # Tiers at y = 10..15 (shelf 16), 17..22 (shelf 23), 24..29 (shelf 30), 31..35 (shelf 36), 37..41 (shelf 42)
    tier_ranges = [
        (10, 15, 16),
        (17, 22, 23),
        (24, 29, 30),
        (31, 35, 36),
        (37, 41, 42),
    ]

    # Designer 20-color specialty cardstock spectrum (each entry = (top_face_tone, cut_edge_bright, lower_shade))
    swatches = [
        # Row 0: Pure Whites, Ivory, Kinari, Cool Grey
        [(wh[5], wh[6], wh[3]), (cr[5], cr[6], cr[3]), (ki[4], ki[5], ki[2]), (cw[4], cw[5], cw[2])],
        # Row 1: Sunshine Yellow, Ochre Gold, Tangerine, Coral Blush
        [(yl[4], yl[5], yl[3]), (yl[2], yl[4], yl[1]), (orng[3], orng[5], orng[2]), (pk[4], pk[5], pk[3])],
        # Row 2: Rose Pink, Vermilion Red, Wine Burgundy, Terracotta Kraft
        [(pk[2], pk[4], pk[1]), (rd[3], rd[5], rd[2]), (mp[3], mp[5], mp[2]), (br[4], br[6], br[3])],
        # Row 3: Mint Pastel, Emerald Green, Sage Midori, Deep Teal
        [(tl[4], tl[5], tl[3]), (gr[3], gr[5], gr[2]), (md[5], md[6], md[3]), (tl[2], tl[4], tl[1])],
        # Row 4: Sky Blue, Royal Cobalt, Midnight Navy, Matte Anthracite Black
        [(bl[4], bl[5], bl[3]), (bl[2], bl[4], bl[1]), (nv[2], nv[4], nv[1]), (ku[3], ku[5], ku[1])],
    ]

    for r_idx, (y0, y1, shelf_y) in enumerate(tier_ranges):
        # Shelf plank across entire width
        c.hline(5, 42, shelf_y, cd[4])
        for c_idx, (x0, x1) in enumerate(col_x):
            top_c, edge_c, shade_c = swatches[r_idx][c_idx]
            # Dark recessed cubby ceiling shadow (1-2px)
            c.rect(x0, y0, x1, y1, dw[0])
            # Paper ream stack sitting inside cubby (leaves 1-2px dark shadow at top)
            ream_top = y0 + (2 if (y1 - y0) >= 5 else 1)
            c.rect(x0, ream_top, x1, y1, shade_c)
            c.hline(x0, x1, ream_top, top_c)
            c.hline(x0, x1, ream_top + 1, edge_c)  # bright precision-cut paper front edge!
            # Tiny 2px white GSM spec label on the wooden shelf lip below each cubby
            c.hline(x0 + 3, x0 + 4, shelf_y, wh[5])

    return c.save("mo2k-c17-paper-swatch-wl")


# ---------------------------------------------------------------------------
# 6. mo2k-c17-architect-model (3x2 = 48x32, Class A)
# Architect's studio table showcasing an intricate white foamcore modern
# skyscraper scale model surrounded by scale rulers and X-Acto knives
# ---------------------------------------------------------------------------
def draw_architect_model() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    ku, st, cw, wh, cr, cd, wd, md, gr, fl, gl, rd, yl, bl, orng, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["cedar"], P["wood"], P["midori"], P["green"], P["foliage"],
        P["glass"], P["red"], P["yellow"], P["blue"], P["orange"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(3, 29, 45, 30, pav[0])
    c.hline(4, 44, 31, ku[0])

    # Matte-black architectural steel trestle legs & under-table foamcore rack (y=21..29)
    c.rect(4, 21, 6, 29, ku[1])
    c.vline(4, 21, 29, ku[3])
    c.rect(41, 21, 43, 29, ku[1])
    c.vline(41, 21, 29, ku[3])
    # Rear depth legs (3/4 offset)
    c.vline(8, 21, 27, ku[0])
    c.vline(39, 21, 27, ku[0])

    # Lower storage stretcher shelf (x=6..41, y=25..27) holding spare white foamcore sheets & rolled plans
    c.hline(6, 41, 27, ku[2])
    c.rect(9, 24, 26, 26, wh[5])
    c.hline(9, 26, 24, wh[6])
    c.hline(9, 26, 26, cw[3])
    # Rolled blueprint tubes on lower right shelf
    c.rect(29, 24, 38, 26, cr[4])
    c.set(29, 25, ku[0])  # tube hollow end
    c.set(33, 25, ku[0])

    # Wide Architect's Studio Worktable (Class A: deep 11px 3/4 tabletop y=9..19)
    c.box_outline(2, 9, 45, 21, wd[1])
    c.rect(3, 10, 44, 19, cd[4])
    c.hline(3, 44, 10, cd[5])
    # Crisp 1px front birch lip (y=20) + dark shadow apron (y=21)
    c.hline(3, 44, 20, cd[6])
    c.hline(3, 44, 21, wd[2])

    # Large Self-Healing Green Cutting Mat covering tabletop (x=4..43, y=11..18)
    c.rect(4, 11, 43, 18, md[3])
    c.box_outline(4, 11, 43, 18, md[4])
    # Crisp subtle cutting-mat grid ticks
    for gx in range(9, 42, 6):
        c.vline(gx, 12, 17, md[4])
    c.hline(5, 42, 14, md[4])

    # Drafting & Model-Making Tools on Left & Right of Cutting Mat:
    # Left: White triangular scale ruler + X-Acto precision knife + glue bottle
    c.hline(5, 11, 16, wh[6])  # triangular scale ruler
    c.set(7, 16, rd[3])        # red color groove
    c.hline(6, 10, 13, st[5])  # silver X-Acto knife
    c.set(11, 13, st[6])       # pointed blade tip
    c.rect(5, 12, 6, 14, wh[5])
    c.set(5, 11, orng[4])      # glue nozzle cap

    # Right: Steel L-square + yellow tape dispenser + white foamcore offcut
    c.hline(36, 41, 12, st[5])  # L-square horizontal arm
    c.vline(41, 12, 16, st[5])  # L-square vertical arm
    c.rect(36, 15, 38, 17, yl[4])  # yellow tape dispenser
    c.set(37, 16, ku[1])
    c.rect(39, 16, 40, 17, wh[6])  # foamcore scrap

    # =======================================================================
    # CENTERPIECE: Intricate White Foamcore Skyscraper & Podium Scale Model!
    # =======================================================================
    # Basswood/cork architectural site plinth board (x=13..34, y=12..18)
    c.rect(13, 12, 34, 17, cr[4])
    c.hline(13, 34, 12, cr[5])
    c.hline(13, 34, 17, cr[6])
    c.hline(13, 34, 18, cd[2])  # 1px plinth thickness edge
    # Miniature architectural plaza paving & green scale trees on plinth!
    c.rect(14, 14, 17, 16, cw[4])
    c.rect(14, 13, 15, 14, fl[5])  # tiny scale tree 1
    c.set(15, 14, fl[3])
    c.rect(31, 14, 33, 16, fl[4])  # tiny scale tree cluster 2
    c.set(31, 14, fl[6])

    # Lower Cantilevered Podium Wing (x=24..31, y=7..16)
    c.box_outline(24, 7, 31, 16, cw[1])
    # 3px 3/4 flat roof terrace with miniature green roof garden!
    c.rect(25, 8, 30, 9, wh[6])
    c.hline(26, 29, 8, fl[5])      # rooftop eco-garden strip!
    c.hline(25, 30, 10, wh[6])     # crisp front roof edge
    # Podium facade with recessed ribbon glass slits
    c.rect(25, 11, 30, 15, wh[4])
    c.hline(26, 29, 12, gl[3])
    c.hline(26, 29, 14, gl[3])

    # Main Tall Stepped Modernist Foamcore Skyscraper Tower (x=16..25, y=1..16)
    c.box_outline(16, 1, 25, 16, cw[1])
    # 3px 3/4 flat roof slab with parapet rim + mechanical penthouse core (y=1..4)
    c.rect(17, 2, 24, 3, cw[4])    # recessed roof deck
    c.hline(17, 24, 2, wh[6])      # back parapet highlight
    c.hline(17, 24, 4, wh[6])      # crisp front roof parapet edge!
    c.rect(19, 1, 22, 2, wh[5])    # crown mechanical core
    c.hline(19, 22, 1, wh[6])
    # Front elevation of skyscraper (y=5..15): crisp white foamcore mullions + recessed blue-grey window bands!
    c.rect(17, 5, 24, 15, wh[5])
    c.vline(24, 5, 15, cw[3])      # right-side subtle shading
    for wy in (6, 8, 10, 12):
        c.hline(18, 23, wy, gl[3])
        c.set(20, wy, wh[5])       # central vertical structural mullion!
    # Double-height entrance lobby cutout at base of tower (y=14..15)
    c.rect(19, 14, 22, 15, gl[2])
    c.set(20, 14, yl[5])           # tiny warm lit atrium glow!

    return c.save("mo2k-c17-architect-model")


# ---------------------------------------------------------------------------
# 7. mo2k-c17-tile-sample-rack (3x3 = 48x48, Class A)
# Interior-design showroom sliding display rack showcasing vertical sample
# boards of herringbone oak, terrazzo, and veined marble
# ---------------------------------------------------------------------------
def draw_tile_sample_rack() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    ku, st, cw, wh, cr, sn, fw, cd, wd, br, tl, yl, ti, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["stone"], P["floorwood"], P["cedar"], P["wood"], P["brick"],
        P["teal"], P["yellow"], P["tile"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(2, 45, 46, 46, pav[0])
    c.hline(3, 45, 47, ku[0])

    # Outer Matte-Black Architectural Steel Showroom Display Frame (x=2..45, y=2..45)
    c.box_outline(2, 2, 45, 45, ku[0])

    # Class A 3/4 Top Canopy Header (y=2..8, 7px deep!)
    c.rect(3, 3, 44, 7, ku[3])
    c.hline(3, 44, 3, ku[4])
    # Embedded top sliding track grooves on roof deck
    c.hline(5, 42, 5, ku[1])
    c.hline(5, 42, 6, ku[2])
    # Crisp 1px front lip highlight (y=8) + showroom fascia bar with warm track spotlights (y=9..11)
    c.hline(3, 44, 8, ku[5])
    c.rect(3, 9, 44, 11, ku[1])
    # 3 Warm showroom LED downlight spots above the 3 sample boards!
    for lx in (9, 22, 35):
        c.hline(lx, lx + 3, 10, yl[5])
        c.hline(lx, lx + 3, 11, cr[4])

    # Side frame pillars & recessed dark interior backing
    c.rect(3, 12, 44, 39, ku[1])
    c.vline(3, 12, 40, ku[3])
    c.vline(44, 12, 40, ku[2])

    # Lower 3/4 Slotted Track Base Platform (y=40..44, 5px deep base!)
    c.rect(3, 40, 44, 42, ku[3])
    c.hline(5, 42, 41, ku[1])  # lower sliding rail channel
    c.hline(3, 44, 42, ku[4])  # front base lip
    c.rect(3, 43, 44, 44, ku[1])

    # =======================================================================
    # BOARD 1 (LEFT, x=5..16, y=12..40): Herringbone Natural Oak Parquet Board
    # =======================================================================
    c.box_outline(5, 12, 16, 40, ku[0])
    for py in range(13, 39):
        for px_x in range(6, 16):
            # Classic chevron / herringbone zigzag pattern
            col_half = (px_x - 6) // 3
            zig = (py + (px_x if col_half % 2 == 0 else -px_x)) % 4
            if zig == 0:
                tone = wd[2]  # crisp parquet plank seam
            elif zig == 1:
                tone = fw[5] if col_half % 2 == 0 else cd[5]
            elif zig == 2:
                tone = fw[4] if col_half % 2 == 0 else cd[4]
            else:
                tone = fw[3] if col_half % 2 == 0 else cd[3]
            c.set(px_x, py, tone)
    # Spec label badge + silver sliding handle on Board 1
    c.rect(7, 36, 10, 38, wh[5])
    c.set(8, 37, ku[2])
    c.vline(15, 24, 28, st[5])

    # =======================================================================
    # BOARD 2 (CENTER, pulled slightly forward! x=18..29, y=13..41): Venetian Terrazzo
    # =======================================================================
    # Cast shadow on right of pulled-forward board
    c.vline(30, 14, 41, ku[0])
    c.box_outline(18, 13, 29, 41, ku[2])
    c.rect(19, 14, 28, 40, cr[5])
    c.vline(19, 14, 40, cr[6])
    # Hand-placed multi-color terrazzo aggregate chips (terracotta, jade, ochre, charcoal, white)
    chips = [
        (20, 15, br[4]), (23, 16, tl[3]), (26, 15, ku[3]), (21, 18, yl[3]),
        (25, 18, br[5]), (27, 20, tl[4]), (20, 21, ku[2]), (23, 22, br[3]),
        (26, 23, yl[4]), (21, 25, tl[3]), (24, 26, ku[3]), (27, 26, br[4]),
        (20, 28, yl[3]), (22, 29, wh[6]), (25, 30, tl[3]), (27, 32, ku[2]),
        (20, 33, br[4]), (23, 34, yl[4]), (26, 35, br[3]), (21, 37, tl[4]),
    ]
    for cx, cy, cc in chips:
        c.set(cx, cy, cc)
        if (cx + cy) % 2 == 0 and cx + 1 <= 27:
            c.set(cx + 1, cy, cc)
    # Spec label badge + silver handle
    c.rect(20, 37, 23, 39, wh[5])
    c.set(21, 38, ku[2])
    c.vline(28, 25, 29, st[6])

    # =======================================================================
    # BOARD 3 (RIGHT, x=31..42, y=12..40): Calacatta Veined Marble & Navy Ceramic Tile
    # =======================================================================
    c.box_outline(31, 12, 42, 40, ku[0])
    # Upper swatch (y=13..27): White Calacatta marble with diagonal grey veins
    c.rect(32, 13, 41, 27, wh[6])
    c.rect(39, 13, 41, 27, wh[5])
    vein_pts = [
        (32, 15, cw[2]), (33, 16, cw[1]), (34, 16, cw[3]), (35, 17, cw[2]),
        (36, 18, sn[3]), (37, 19, cw[2]), (38, 19, cw[3]), (39, 20, cw[1]),
        (40, 21, cw[2]), (35, 19, cw[3]), (34, 20, cw[2]), (33, 22, cw[3]),
        (36, 23, cw[3]), (37, 24, cw[2]), (38, 25, sn[3]), (40, 25, cw[3]),
    ]
    for vx, vy, vc in vein_pts:
        c.set(vx, vy, vc)

    # Divider strip (y=28)
    c.hline(32, 41, 28, ku[2])

    # Lower swatch (y=29..39): Glazed Deep Slate-Blue Subway Tile Grid
    c.rect(32, 29, 41, 39, ti[3])
    for gy in (32, 35, 38):
        c.hline(32, 41, gy, cw[5])  # crisp white grout lines
    for row_idx, ry in enumerate((29, 33, 36)):
        offset = 2 if row_idx % 2 == 1 else 0
        for gx in range(34 + offset, 41, 4):
            c.vline(gx, ry, min(39, ry + 2), cw[5])
    # Spec label badge + handle
    c.rect(33, 36, 36, 38, wh[5])
    c.set(34, 37, ku[2])
    c.vline(41, 24, 28, st[5])

    return c.save("mo2k-c17-tile-sample-rack")


# ---------------------------------------------------------------------------
# 8. mo2k-c17-paint-mixer-shop (3x3 = 48x48, Class A)
# Paint-store automated tinting dispenser machine flanked by a vibrant rainbow
# wall of hundreds of paint color-chip swatches
# ---------------------------------------------------------------------------
def draw_paint_mixer_shop() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    ku, st, cw, wh, cr, gl, nv, rd, br, orng, yl, fl, tl, bl, pk, gr, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["glass"], P["navy"], P["red"], P["brick"], P["orange"],
        P["yellow"], P["foliage"], P["teal"], P["blue"], P["pink"],
        P["green"], P["pavement"]
    )

    # Ground contact shadow
    c.rect(2, 45, 46, 46, pav[0])
    c.hline(3, 45, 47, ku[0])

    # =======================================================================
    # LEFT UNIT (x=2..21, y=4..45): Automated Paint Tinting Dispenser Machine
    # =======================================================================
    c.box_outline(2, 4, 21, 45, ku[1])
    # Class A 6px flat 3/4 top housing cap (y=5..9) + front lip (y=10)
    c.rect(3, 5, 20, 9, cw[4])
    c.hline(3, 20, 5, cw[5])
    c.rect(6, 6, 17, 8, st[3])  # circular carousel motor cap on top
    c.hline(7, 16, 6, st[5])
    c.hline(3, 20, 10, wh[6])
    c.hline(3, 20, 11, st[2])

    # Upper Transparent Pigment Carousel Chamber (x=3..20, y=12..21)
    c.rect(3, 12, 20, 21, cw[3])
    c.rect(4, 12, 19, 20, gl[1])
    c.box_outline(4, 12, 19, 20, st[2])
    # Ring of colorful vertical tinting pigment canisters inside chamber!
    canisters = [
        (6, rd[4]), (8, orng[4]), (10, yl[4]),
        (12, gr[4]), (14, bl[4]), (16, pk[3])
    ]
    for cx, col in canisters:
        c.rect(cx, 14, cx + 1, 18, col)
        c.hline(cx, cx + 1, 13, wh[5])  # canister cap
        c.hline(cx, cx + 1, 19, st[4])  # dosing pump base
    c.vline(5, 13, 18, gl[5])  # glass reflection streak

    # Dispensing Alcove & Metal Gallon Paint Can (y=22..33)
    c.rect(3, 22, 20, 33, nv[2])
    c.rect(5, 23, 18, 32, ku[0])
    # Precision multi-nozzle tinting head at top of alcove
    c.rect(9, 23, 14, 24, st[5])
    c.set(11, 25, tl[4])  # tiny drop of fresh teal pigment!
    # Cylindrical 1-Gallon Steel Paint Can on shelf (x=8..15, y=26..32)
    c.rect(8, 27, 15, 32, st[4])
    c.vline(9, 27, 32, st[6])
    c.vline(14, 27, 32, st[2])
    # Open ellipse top of paint can showing fresh tinted sky-teal paint!
    c.hline(9, 14, 26, st[6])
    c.hline(9, 14, 27, tl[4])
    # Brand label on paint can
    c.rect(9, 29, 14, 31, wh[6])
    c.hline(10, 13, 30, bl[3])

    # Lower Shaker & Control Base Cabinet (y=34..44)
    c.hline(3, 20, 34, st[5])
    c.rect(3, 35, 20, 44, nv[1])
    c.box_outline(5, 36, 14, 43, nv[2])
    # Digital keypad & red E-stop switch on right panel
    c.rect(16, 36, 18, 38, gl[4])
    c.set(17, 40, rd[4])
    c.set(17, 41, yl[4])

    # =======================================================================
    # RIGHT UNIT (x=22..45, y=2..45): Rainbow Pantone Color-Chip Swatch Wall
    # =======================================================================
    c.box_outline(22, 2, 45, 45, ku[1])
    # Class A 6px flat 3/4 top canopy box (y=3..7) + crisp bright front lip (y=8) + eave/LED valance (y=9..10)
    c.rect(23, 3, 44, 7, cw[3])
    c.hline(23, 44, 3, cw[4])
    c.hline(25, 42, 5, cw[2])  # top canopy panel seam
    c.hline(23, 44, 8, wh[6])  # bright 1px front edge highlight!
    c.hline(23, 44, 9, cw[1])  # 1px eave shadow
    c.hline(23, 44, 10, yl[5]) # warm gallery LED wash light!

    # White display frame backing (x=23..44, y=10..35)
    c.rect(23, 10, 44, 35, cw[4])

    # 10 Rainbow Columns x 6 Shade Rows = 60 Crisp Paint Color-Chip Swatches!
    # Columns at x = 24, 26, 28, 30, 32, 34, 36, 38, 40, 42 (each 2px wide? Let's do 7 columns of 2px with 1px gap = 7*3 - 1 = 20px -> x=24..43!)
    # 7 columns x 3px stride: 24..25, 27..28, 30..31, 33..34, 36..37, 39..40, 42..43 -> fits 24..43 with crisp 1px white grid dividers!
    ramps_7 = [
        [rd[5], rd[4], rd[3], rd[2], rd[1]],           # Crimson Red
        [orng[5], orng[4], orng[3], orng[2], br[3]],   # Tangerine & Terracotta
        [yl[5], yl[4], yl[3], yl[2], yl[1]],           # Sunshine Gold
        [fl[6], fl[5], fl[4], fl[3], fl[2]],           # Botanical Green
        [tl[5], tl[4], tl[3], tl[2], tl[1]],           # Mint & Teal
        [bl[5], bl[4], bl[3], bl[2], nv[2]],           # Sky to Navy
        [pk[5], pk[4], pk[3], pk[2], pk[1]],           # Blush to Berry Pink
    ]
    # 5 rows of 4px tall chips + 1px divider across y=11..34:
    # y = 11..14, 16..19, 21..24, 26..29, 31..34
    for col_i, ramp_cols in enumerate(ramps_7):
        sx = 24 + col_i * 3
        for row_i, chip_col in enumerate(ramp_cols):
            sy = 11 + row_i * 5
            c.rect(sx, sy, sx + 1, sy + 3, chip_col)
            c.hline(sx, sx + 1, sy + 3, wh[6] if row_i == 0 else chip_col)

    # Consultation Counter Ledge (y=36..38) with fanned Pantone deck
    c.hline(23, 44, 36, wh[6])
    c.hline(23, 44, 37, cw[3])
    c.rect(26, 35, 31, 36, yl[4])  # fanned color deck on ledge
    c.set(27, 35, rd[4])
    c.set(29, 35, bl[4])

    # Lower Open Shelf stocked with Takeaway Gallon Paint Tins (y=38..44)
    c.rect(23, 38, 44, 44, ku[1])
    for tx, lbl_c in ((25, rd[3]), (31, tl[4]), (37, yl[4])):
        c.rect(tx, 39, tx + 4, 43, st[4])
        c.hline(tx, tx + 4, 39, wh[6])
        c.vline(tx, 39, 43, st[5])
        c.rect(tx + 1, 41, tx + 3, 42, lbl_c)
    c.hline(23, 44, 44, cw[3])

    return c.save("mo2k-c17-paint-mixer-shop")


# ---------------------------------------------------------------------------
# 9. mo2k-c17-frame-shop-wall (3x2 = 48x32, Class B)
# Custom framing-shop wall display board lined with angled L-shaped corner
# samples of gold, walnut, oak, and matte-black picture frames
# ---------------------------------------------------------------------------
def draw_frame_shop_wall() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    ku, st, cw, wh, cr, wd, cd, dw, br, yl, orng, nv, tl, pk, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["cream"],
        P["wood"], P["cedar"], P["darkwood"], P["brick"], P["yellow"],
        P["orange"], P["navy"], P["teal"], P["pink"], P["pavement"]
    )

    # Wall/ledge drop shadow (y=30)
    c.rect(3, 30, 45, 30, pav[0])

    # Form-Class B: Slim Mounted Wall Display Board (3px top wooden crown bevel y=2..4)
    # + Velvet Sample Backing (y=5..24) + 4px Projecting Lower Matboard Shelf (y=24..29)
    c.box_outline(2, 2, 45, 29, dw[1])

    # Slim 3px Walnut Top Crown Molding (y=2..4)
    c.hline(3, 44, 2, wd[5])
    c.hline(3, 44, 3, wd[6])
    c.hline(3, 44, 4, dw[2])

    # Side wooden frame stiles
    c.vline(3, 5, 24, wd[4])
    c.vline(44, 5, 24, wd[3])

    # Deep Charcoal Velvet / Slate Felt Display Backing (x=4..43, y=5..23)
    c.rect(4, 5, 43, 23, pav[1])
    c.hline(4, 43, 5, pav[0])

    # Helper to draw crisp L-shaped 45-degree mitered picture-frame corner sample (7x7 px)
    # Shape: top horizontal leg + left vertical leg forming an "┏" corner moulding
    # with 45-deg miter seam at top-left, outer shadow, raised moulding ridge, and inner rabbet lip!
    def draw_corner_sample(x0: int, y0: int, outer_c, mid_c, hi_c, inner_lip_c):
        # Drop shadow on felt
        c.hline(x0 + 1, x0 + 7, y0 + 3, ku[0])
        c.vline(x0 + 3, y0 + 3, y0 + 7, ku[0])
        # Top horizontal moulding arm (7px wide x 3px thick)
        c.hline(x0, x0 + 6, y0, outer_c)
        c.hline(x0 + 1, x0 + 6, y0 + 1, hi_c)
        c.hline(x0 + 2, x0 + 6, y0 + 2, inner_lip_c)
        # Left vertical moulding arm (3px thick x 7px tall)
        c.vline(x0, y0, y0 + 6, outer_c)
        c.vline(x0 + 1, y0 + 1, y0 + 6, mid_c)
        c.vline(x0 + 2, y0 + 2, y0 + 6, inner_lip_c)
        # Crisp 45-degree miter joint line at (x0,y0)..(x0+2,y0+2)
        c.set(x0, y0, outer_c)
        c.set(x0 + 1, y0 + 1, outer_c)
        c.set(x0 + 2, y0 + 2, hi_c)

    # 2 Rows x 4 Columns = 8 Custom Picture-Frame Corner Moulding Samples!
    # Columns at x = 6, 16, 26, 35
    # Row 1 (y=6): Antique Gold, Dark Walnut, Natural Oak, Brushed Silver
    draw_corner_sample(6, 6, orng[2], yl[3], yl[5], orng[4])     # 1. Ornate Antique Gold Leaf
    draw_corner_sample(16, 6, dw[1], dw[4], wd[5], cr[4])        # 2. Rich Dark Walnut + gilt lip
    draw_corner_sample(26, 6, cd[2], cd[4], cd[6], cd[3])        # 3. Natural Blonde Oak
    draw_corner_sample(35, 6, st[2], st[4], st[6], wh[6])        # 4. Brushed Pewter Silver

    # Row 2 (y=15): Matte Black, Cherry Mahogany, Champagne Cream, Gallery Navy
    draw_corner_sample(6, 15, ku[0], ku[2], ku[4], wh[6])        # 5. Matte Black + white inner lip
    draw_corner_sample(16, 15, br[1], br[3], br[5], yl[4])       # 6. Warm Cherry Mahogany
    draw_corner_sample(26, 15, cr[2], cr[4], cr[6], wh[6])       # 7. Vintage Champagne Ivory
    draw_corner_sample(35, 15, nv[1], nv[3], nv[4], yl[4])       # 8. Gallery Navy + gold inner lip

    # Projecting Lower 4px 3/4 Wooden Sample Ledge (x=2..45, y=24..29)
    c.rect(3, 24, 44, 26, wd[4])
    c.hline(3, 44, 24, wd[5])
    c.hline(3, 44, 27, wd[6])  # crisp front shelf edge
    c.hline(3, 44, 28, dw[2])  # shelf apron

    # Fanned Acid-Free Matboard Swatch Pack & Brass Corner Clamp on Lower Ledge!
    c.rect(7, 23, 12, 26, yl[3])   # brass miter clamp / sample catalog
    c.hline(8, 11, 24, wh[5])
    # Fanned pastel & museum matboard corner swatches on right side of ledge
    for mx, mc in ((27, wh[6]), (30, cr[5]), (33, tl[4]), (36, pk[4]), (39, nv[3])):
        c.rect(mx, 23, mx + 2, 26, mc)
        c.vline(mx, 23, 26, wh[6])

    return c.save("mo2k-c17-frame-shop-wall")


# ---------------------------------------------------------------------------
# 10. mo2k-c17-sign-vinyl-cut (3x2 = 48x32, Class A)
# Signmaker's studio vinyl roll-cutter plotter feeding bright yellow adhesive
# lettering film beside stacked colorful acrylic sheets
# ---------------------------------------------------------------------------
def draw_sign_vinyl_cut() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    ku, st, cw, wh, wd, cd, gl, yl, orng, rd, bl, gr, tl, pav = (
        P["kuro"], P["steel"], P["coolwhite"], P["white"], P["wood"],
        P["cedar"], P["glass"], P["yellow"], P["orange"], P["red"],
        P["blue"], P["green"], P["teal"], P["pavement"]
    )

    # Ground contact shadow for both plotter stand & acrylic rack
    c.rect(3, 29, 31, 30, pav[0])
    c.rect(33, 29, 46, 30, pav[0])

    # =======================================================================
    # LEFT UNIT (x=2..31, y=3..30): Wide Roll-Fed Vinyl Cutting Plotter (Class A)
    # =======================================================================
    # Heavy T-frame wheeled steel stand legs
    c.rect(3, 27, 7, 29, ku[2])
    c.hline(3, 7, 27, st[4])
    c.rect(4, 15, 6, 27, ku[2])
    c.vline(4, 15, 27, st[3])
    c.set(3, 29, ku[0])
    c.set(7, 29, ku[0])

    c.rect(26, 27, 30, 29, ku[2])
    c.hline(26, 30, 27, st[4])
    c.rect(27, 15, 29, 27, ku[2])
    c.vline(27, 15, 27, st[3])
    c.set(26, 29, ku[0])
    c.set(30, 29, ku[0])

    # Lower supply roller holding bright yellow vinyl media roll (x=7..26, y=21..24)
    c.hline(6, 27, 22, st[4])
    c.rect(8, 21, 25, 24, yl[3])
    c.hline(8, 25, 21, yl[5])
    c.hline(8, 25, 24, yl[1])

    # Upper Vinyl Cutter Head Body (x=2..31, y=3..15 — Class A: 6px flat 3/4 top y=3..8)
    c.box_outline(2, 3, 31, 15, ku[0])
    c.rect(3, 4, 30, 8, ku[3])
    c.hline(3, 30, 4, ku[4])
    # Roland/Graphtec cobalt-blue industrial accent trim on left & right end-housings
    c.rect(3, 4, 6, 8, bl[2])
    c.hline(3, 6, 4, bl[3])
    c.rect(25, 4, 30, 8, bl[2])
    c.hline(25, 30, 4, bl[3])
    # Right-side operator LCD & speed/force arrow buttons
    c.rect(26, 5, 29, 7, ku[0])
    c.hline(27, 28, 6, tl[5])
    c.set(26, 7, yl[4])

    # Crisp 1px front lip (y=9) + open cutting carriage bay (y=10..14)
    c.hline(3, 30, 9, ku[5])
    c.rect(3, 10, 6, 14, ku[2])
    c.rect(25, 10, 30, 14, ku[2])
    c.rect(7, 10, 24, 14, ku[1])
    # Gleaming aluminum grit roller & drag-knife carriage rail
    c.hline(7, 24, 11, st[5])
    # Pinch rollers at left & right of vinyl sheet
    c.rect(8, 10, 9, 12, ku[0])
    c.rect(22, 10, 23, 12, ku[0])
    # Active vinyl drag-knife cutter head at x=16..18
    c.rect(16, 10, 18, 12, rd[4])
    c.set(17, 13, st[6])  # precision tungsten blade tip!

    # Bright Yellow Adhesive Vinyl Film draping down from platen (x=8..24, y=13..22)
    c.rect(8, 13, 24, 22, yl[4])
    c.hline(8, 24, 13, yl[3])
    c.vline(8, 13, 22, yl[5])
    c.hline(8, 24, 22, yl[5])
    # Crisp Die-Cut Sign Lettering "OPEN" revealing white release liner!
    # 'O' (x=9..11, y=15..19)
    c.box_outline(9, 15, 11, 19, wh[6])
    # 'P' (x=13..15, y=15..19)
    c.vline(13, 15, 19, wh[6])
    c.hline(13, 15, 15, wh[6])
    c.hline(13, 15, 17, wh[6])
    c.set(15, 16, wh[6])
    # 'E' (x=17..19, y=15..19)
    c.vline(17, 15, 19, wh[6])
    c.hline(17, 19, 15, wh[6])
    c.hline(17, 18, 17, wh[6])
    c.hline(17, 19, 19, wh[6])
    # 'N' (x=21..23, y=15..19)
    c.vline(21, 15, 19, wh[6])
    c.set(22, 16, wh[6])
    c.set(22, 17, wh[6])
    c.vline(23, 15, 19, wh[6])

    # =======================================================================
    # RIGHT UNIT (x=33..45, y=6..29): Slotted Colorful Cast-Acrylic Sheet Rack (Class A)
    # =======================================================================
    c.box_outline(33, 6, 45, 29, wd[1])
    # 5px flat 3/4 wooden top deck (y=7..11) + front lip (y=12)
    c.rect(34, 7, 44, 11, cd[4])
    c.hline(34, 44, 7, cd[5])
    c.hline(34, 44, 12, cd[6])
    c.hline(34, 44, 13, wd[2])

    # Vertical slotted rack interior (x=34..44, y=14..28) packed with glossy 2px-thick colorful acrylic sheets!
    c.rect(34, 14, 44, 28, ku[0])
    # 5 Vertical Cast-Acrylic Sheets standing side-by-side with glowing translucent edges:
    acrylics = [
        (34, gl[4], gl[6], 15),       # Translucent Cyan Glass Acrylic
        (36, orng[4], orng[5], 14),   # Fluorescent Neon-Orange Acrylic
        (38, rd[3], rd[5], 15),       # Ruby Sign-Red Acrylic
        (40, gr[3], gr[5], 16),       # Emerald Green Acrylic
        (42, wh[4], wh[6], 14),       # Milky Diffuser White Sign Acrylic
    ]
    for ax, body_c, edge_c, top_y in acrylics:
        c.vline(ax, top_y, 27, edge_c)       # bright polished front acrylic edge!
        c.vline(ax + 1, top_y, 27, body_c)   # rich acrylic sheet body
        c.set(ax + 1, top_y, edge_c)         # top bevel glint
    c.hline(34, 44, 28, cd[3])               # bottom wooden rail

    return c.save("mo2k-c17-sign-vinyl-cut")


# ---------------------------------------------------------------------------
# Build 4x Labeled QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c17-plotter-printer", "3x2 Class A", "Plotter Printer", draw_plotter_printer),
    ("mo2k-c17-pro-press-copy", "4x2 Class A", "Digital Press & Finisher", draw_pro_press_copy),
    ("mo2k-c17-paper-guillotine", "2x2 Class A", "Paper Guillotine Cutter", draw_paper_guillotine),
    ("mo2k-c17-binding-station", "3x2 Class A", "Coil Binder & Laminator", draw_binding_station),
    ("mo2k-c17-paper-swatch-wl", "3x3 Class A", "Cardstock Swatch Wall", draw_paper_swatch_wl),
    ("mo2k-c17-architect-model", "3x2 Class A", "Architect Skyscraper Model", draw_architect_model),
    ("mo2k-c17-tile-sample-rack", "3x3 Class A", "Tile & Marble Sample Rack", draw_tile_sample_rack),
    ("mo2k-c17-paint-mixer-shop", "3x3 Class A", "Paint Mixer & Pantone Wall", draw_paint_mixer_shop),
    ("mo2k-c17-frame-shop-wall", "3x2 Class B", "Frame Corner Sample Wall", draw_frame_shop_wall),
    ("mo2k-c17-sign-vinyl-cut", "3x2 Class A", "Vinyl Cutter & Acrylics", draw_sign_vinyl_cut),
]


def build_preview(rendered: list[tuple[str, str, str, Image.Image]]):
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 260
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 54 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 27, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c17_b09 (Print Shop, Copy Room & Interior Design Showroom) | 4x QA Sheet | Palette: fable-city",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, cls_tag, title, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = 50 + row * cell_h

        # Card container
        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
            width=1,
        )

        # Subtle 16px-tile checkerboard stage at 4x (64px per tile)
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx + (cell_w - up.width) // 2
        sy = cy + 20 + (192 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (54, 52, 70, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle([sx + tx, sy + ty, sx + tx + 15, sy + ty + 15], fill=chk)

        # Tile boundary grid lines (every 64px = 16px * 4)
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(112, 106, 128, 255), width=1)
        sheet.alpha_composite(up, (sx, sy))

        # Labels
        draw.text((cx + 12, cy + cell_h - 44), f"{item_id}", fill=(242, 238, 234, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 26), f"{title} [{cls_tag}]", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main():
    rendered = []
    for item_id, cls_tag, title, fn in ITEMS_META:
        img = fn()
        rendered.append((item_id, cls_tag, title, img))
    build_preview(rendered)
    print(f"Generated {len(rendered)} sprites into {PIECES_DIR} and QA preview at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
