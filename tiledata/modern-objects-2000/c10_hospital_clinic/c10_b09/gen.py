#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c10_b09 - 응급구조·혈액원·격리실·방역 기물 10종 (100% locked fable-city.json).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_RAW = json.load(f)["ramps"]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in PAL_RAW.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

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

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = c

    def shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque ground contact shadow biased bottom-right for top-left lighting."""
        self.rect(x0 + 1, y0, x1, y1, P["asphalt"][1])
        self.rect(x0 + 2, y0, x1 - 1, y1 - 1, P["asphalt"][0])


# ---------------------------------------------------------------------------
# 1. mo2k-c10-blood-donor-chr (2x3 = 32x48, Class A)
# Bright red-and-white blood-donation center reclining lounge chair paired
# with compact blood-bag rocker scale
# ---------------------------------------------------------------------------
def gen_blood_donor_chr() -> Image.Image:
    c = Canvas(32, 48)
    red = P["red"]
    maple = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    bl = P["blue"]

    # Ground contact shadow for chair + side rocker pedestal
    c.shadow(3, 44, 20, 46)
    c.shadow(21, 44, 30, 46)

    # Chair heavy clinical white motorized pedestal base (x=5..17, y=38..44)
    c.box(5, 39, 17, 44, cw[3], cw[0])
    c.rect(6, 40, 16, 41, wh[5])
    c.hline(6, 16, 43, st[2])
    c.rect(9, 37, 13, 39, st[3])
    c.vline(10, 37, 39, st[5])
    c.rect(4, 43, 6, 45, ku[2])
    c.rect(16, 43, 18, 45, ku[2])
    c.set(5, 44, st[4])
    c.set(17, 44, st[4])

    # Reclined Backrest (x=4..18, y=2..20) - strict vertical sides
    # Unobstructed 6px flat 3/4 red padded top deck (y=2..7) + front lip (y=8) + eave (y=9)!
    c.box(4, 2, 18, 20, red[3], maple[0])
    c.rect(5, 3, 17, 7, red[4])
    c.hline(5, 16, 3, red[5])
    c.hline(5, 14, 4, red[5])
    c.hline(5, 17, 8, red[5])    # crisp 1px front lip of backrest top deck
    c.hline(5, 17, 9, maple[2])  # 1px eave crease under top lip

    # White sanitary head pillow mounted cleanly on front face of backrest (x=6..16, y=10..16)
    c.box(6, 10, 16, 16, wh[5], cw[1])
    c.hline(7, 15, 11, wh[6])
    c.vline(7, 11, 15, wh[6])
    # Red blood-donor cross emblem on white pillow
    c.hline(10, 12, 13, red[3])
    c.vline(11, 12, 14, red[3])

    # Lower lumbar bolster cushion on backrest front (y=17..19)
    c.rect(5, 17, 17, 19, red[3])
    c.hline(6, 16, 17, red[4])
    c.vline(5, 10, 19, red[4])
    c.vline(17, 10, 19, maple[2])

    # Deep 3/4 Seat Cushion (x=5..17, y=20..28 -> 6px flat top + lip + front thickness)
    c.box(5, 20, 17, 28, red[3], maple[0])
    c.rect(6, 21, 16, 25, red[4])
    c.hline(6, 14, 21, red[5])
    c.hline(6, 16, 26, red[5])  # crisp front edge
    c.hline(6, 16, 27, maple[2])

    # Elevated Legrest / Footrest Pad (x=5..17, y=29..38 -> 6px 3/4 top + front thickness)
    c.box(5, 29, 17, 38, red[3], maple[0])
    c.rect(6, 30, 16, 34, red[4])
    c.hline(6, 15, 30, red[5])
    # White hygienic shoe-rest mat band across lower legrest
    c.rect(6, 32, 16, 34, wh[5])
    c.hline(6, 15, 32, wh[6])
    c.hline(6, 16, 35, cw[3])   # front lip
    c.rect(6, 36, 16, 37, maple[2])

    # Left & Right Phlebotomy Armrests (strictly vertical outer edges x=2..5 and x=17..21)
    c.box(2, 16, 5, 26, wh[5], cw[0])
    c.rect(3, 17, 4, 22, wh[6])  # 6px 3/4 flat top pad
    c.hline(3, 4, 23, cw[3])
    c.rect(3, 24, 4, 25, cw[2])
    c.rect(3, 27, 4, 31, st[2])

    # Right wide phlebotomy blood-draw arm pad (x=17..21, y=16..31)
    c.box(17, 16, 21, 26, wh[5], cw[0])
    c.rect(18, 17, 20, 22, wh[6])  # 6px 3/4 flat top pad
    c.hline(18, 20, 19, bl[3])     # blue tourniquet strap
    c.hline(18, 20, 23, cw[3])
    c.rect(18, 24, 20, 25, cw[2])
    c.rect(18, 27, 20, 31, st[2])

    # Compact Blood-Bag Rocker Scale & Stand on Right (x=21..30, y=23..44)
    c.box(22, 29, 30, 44, cw[3], cw[0])
    c.rect(23, 30, 29, 42, wh[5])
    c.vline(23, 30, 42, wh[6])
    c.vline(29, 30, 42, cw[2])
    # Digital mL/gram weight panel on scale front (y=31..35)
    c.rect(24, 31, 28, 34, ku[1])
    c.set(25, 32, gr[4])
    c.set(26, 32, gr[5])
    c.set(27, 32, gr[4])
    c.set(25, 36, red[3])
    c.set(27, 36, bl[3])
    c.hline(23, 29, 38, cw[1])
    c.hline(25, 27, 40, st[3])

    # Top 3/4 Rocking Cradle Tray (x=21..30, y=23..29 -> 6px 3/4 tray deck)
    c.box(21, 23, 30, 29, st[4], st[1])
    c.rect(22, 24, 29, 27, st[5])
    c.hline(22, 29, 28, st[3])
    # Plump crimson whole-blood bag rocking on tray
    c.rect(23, 24, 28, 27, maple[3])
    c.rect(24, 24, 27, 26, red[3])
    c.set(24, 24, red[5])       # glossy bag specular
    c.rect(25, 25, 27, 26, wh[6])  # white donor barcode label
    c.set(28, 25, st[6])        # clamp clip

    # Flexible crimson collection tubing linking right armrest to blood bag
    c.set(20, 21, maple[3])
    c.set(21, 21, red[3])
    c.set(22, 22, red[3])
    c.set(23, 23, maple[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c10-triage-desk-er (3x2 = 48x32, Class B)
# Emergency-room entry triage counter with red 'ER TRIAGE' header, slim monitor,
# vitals cuff, and color wristband rack
# ---------------------------------------------------------------------------
def gen_triage_desk_er() -> Image.Image:
    c = Canvas(48, 32)
    red = P["red"]
    maple = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]

    # Ground contact shadow
    c.shadow(2, 29, 46, 31)

    # Overhead Class B slim gantry posts + red 'ER TRIAGE' header sign (x=3..44, y=1..7)
    c.box(3, 1, 44, 7, red[3], maple[0])
    c.hline(4, 43, 1, red[4])  # 1px slim top bezel highlight (Class B flat fascia)
    # White medical cross badge on left of header (x=4..8, y=2..6)
    c.rect(4, 2, 8, 6, wh[6])
    c.hline(5, 7, 4, red[3])
    c.vline(6, 3, 5, red[3])

    # Crisp 5px-tall pixel lettering 'ER TRIAGE' (y=2..6)
    # 'E' (x=10..12)
    c.vline(10, 2, 6, wh[6])
    c.hline(10, 12, 2, wh[6])
    c.hline(10, 11, 4, wh[6])
    c.hline(10, 12, 6, wh[6])
    # 'R' (x=14..16)
    c.vline(14, 2, 6, wh[6])
    c.set(15, 2, wh[6])
    c.set(16, 3, wh[6])
    c.set(15, 4, wh[6])
    c.set(16, 5, wh[6])
    c.set(16, 6, wh[6])
    # 'T' (x=19..21)
    c.hline(19, 21, 2, wh[6])
    c.vline(20, 2, 6, wh[6])
    # 'R' (x=23..25)
    c.vline(23, 2, 6, wh[6])
    c.set(24, 2, wh[6])
    c.set(25, 3, wh[6])
    c.set(24, 4, wh[6])
    c.set(25, 5, wh[6])
    c.set(25, 6, wh[6])
    # 'I' (x=27)
    c.vline(27, 2, 6, wh[6])
    # 'A' (x=29..31)
    c.set(30, 2, wh[6])
    c.vline(29, 3, 6, wh[6])
    c.vline(31, 3, 6, wh[6])
    c.set(30, 4, wh[6])
    # 'G' (x=33..36)
    c.hline(34, 36, 2, wh[6])
    c.vline(33, 3, 5, wh[6])
    c.hline(34, 36, 6, wh[6])
    c.vline(36, 4, 6, wh[6])
    c.set(35, 4, wh[5])
    # 'E' (x=38..40)
    c.vline(38, 2, 6, wh[6])
    c.hline(38, 40, 2, wh[6])
    c.hline(38, 39, 4, wh[6])
    c.hline(38, 40, 6, wh[6])
    # Priority triage status dots at right end (x=42)
    c.set(42, 2, yl[4])
    c.set(42, 4, gr[4])
    c.set(42, 6, bl[5])

    # Vertical steel gantry posts + slim clear acrylic partition (y=8..13)
    c.rect(3, 8, 4, 13, st[4])
    c.vline(3, 8, 13, st[5])
    c.rect(43, 8, 44, 13, st[3])
    c.rect(5, 8, 28, 12, gl[4])
    c.hline(5, 28, 8, gl[6])
    for k in range(4):
        c.set(8 + k, 11 - k, gl[6])
        c.set(9 + k, 11 - k, wh[6])
        c.set(20 + k, 11 - k, gl[6])
    c.rect(14, 11, 19, 13, cw[3])  # open voice/hand pass-through cutout

    # Main Counter Body (x=2..45, y=13..29) - strict vertical walls, 7px deep 3/4 counter deck!
    c.box(2, 13, 45, 29, cw[4], cw[0])
    # 7px horizontal countertop deck (y=13..19) shaded distinctly from front wall
    c.rect(3, 14, 44, 18, cw[4])
    c.rect(3, 14, 43, 15, cw[5])
    c.hline(3, 44, 13, cw[1])
    c.hline(3, 44, 19, wh[6])  # 1px bright specular front counter lip
    c.hline(3, 44, 20, cw[1])  # crisp dark overhang shadow separating top from front!
    c.hline(3, 44, 21, cw[3])

    # Counter Front Facade (y=21..28)
    c.rect(3, 21, 44, 28, wh[5])
    c.vline(3, 21, 28, wh[6])
    c.vline(44, 21, 28, cw[2])
    # Bold ER red emergency stripe across front panel (y=22..24)
    c.rect(3, 22, 44, 24, red[3])
    c.hline(3, 44, 22, red[4])
    # Central white clinical emblem shield on front (x=20..27, y=21..27)
    c.box(20, 21, 27, 27, wh[6], cw[1])
    c.hline(22, 25, 24, red[3])
    c.vline(23, 22, 26, red[3])
    c.vline(24, 22, 26, red[3])
    c.hline(22, 25, 23, red[3])
    # Recessed dark steel kickplate (y=28..29)
    c.rect(3, 28, 44, 29, st[1])
    c.hline(4, 43, 28, st[2])

    # Countertop Equipment 1: Slim EMR Monitor (Class B 1-2px slim bezel, x=6..14, y=9..16)
    c.box(6, 9, 14, 15, ku[2], ku[0])
    c.hline(7, 13, 9, st[4])
    c.rect(7, 10, 13, 14, gl[1])
    c.hline(8, 10, 11, red[4])
    c.hline(8, 12, 12, gr[4])
    c.hline(8, 11, 13, bl[4])
    c.rect(9, 15, 11, 16, st[3])
    c.hline(8, 12, 17, ku[3])

    # Countertop Equipment 2: Automatic Vitals Arm-Cuff Tunnel & Oximeter (x=19..28, y=12..18)
    c.box(19, 12, 27, 18, wh[5], cw[0])
    c.rect(20, 13, 26, 14, wh[6])
    c.rect(20, 14, 23, 17, bl[1])
    c.rect(21, 15, 22, 16, ku[0])
    c.rect(24, 14, 26, 16, ku[1])
    c.set(24, 15, red[4])
    c.set(25, 15, gr[4])
    c.rect(28, 16, 29, 17, bl[4])

    # Countertop Equipment 3: 4-Color Triage Wristband Dispenser Rack (x=32..42, y=10..18)
    c.box(32, 10, 42, 18, wh[5], st[1])
    c.hline(33, 41, 11, wh[6])
    c.rect(33, 12, 34, 17, red[3])
    c.set(33, 12, red[4])
    c.rect(35, 12, 36, 17, yl[3])
    c.set(35, 12, yl[4])
    c.rect(38, 12, 39, 17, gr[3])
    c.set(38, 12, gr[4])
    c.rect(40, 12, 41, 17, bl[3])
    c.set(40, 12, bl[4])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c10-negative-press-un (2x3 = 32x48, Class A)
# White-and-blue clinical HEPA negative-pressure air-scrubber tower with
# flexible exhaust duct and gauge panel
# ---------------------------------------------------------------------------
def gen_negative_press_un() -> Image.Image:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    ku = P["kuro"]
    gr = P["green"]
    red = P["red"]
    yl = P["yellow"]

    # Ground contact shadow
    c.shadow(4, 44, 28, 47)

    # Caster wheels at bottom (y=43..46)
    for wx in (6, 23):
        c.rect(wx, 43, wx + 2, 46, ku[2])
        c.set(wx + 1, 44, st[4])

    # Main HEPA Tower Body (x=4..27, y=11..44) - strictly vertical Class A cabinet!
    c.box(4, 11, 27, 44, wh[5], cw[0])

    # 7px deep 3/4 Rectangular Top Deck (y=11..17)
    c.rect(5, 12, 26, 17, cw[4])
    c.rect(5, 12, 25, 14, wh[6])
    c.hline(5, 26, 11, bl[2])
    c.hline(5, 26, 17, bl[4])
    c.hline(5, 26, 18, wh[6])  # 1px crisp front top lip
    c.hline(5, 26, 19, cw[1])  # 1px eave shadow

    # Status beacon light on top-right of top deck (x=22..24, y=11..14)
    c.rect(22, 12, 24, 14, gr[3])
    c.set(22, 12, gr[5])
    c.set(23, 12, wh[6])
    c.hline(22, 24, 14, st[3])

    # Ribbed Flexible Exhaust Duct rising from circular top flange (x=8..19, y=1..15)
    c.ellipse(9, 12, 19, 15, st[2])
    c.ellipse(10, 12, 18, 14, st[4])
    duct_rows = [
        (10, 18, 12),
        (10, 18, 11),
        (9, 18, 10),
        (9, 17, 9),
        (8, 17, 8),
        (8, 16, 7),
        (8, 16, 6),
        (9, 17, 5),
        (9, 18, 4),
    ]
    for idx, (x0, x1, y) in enumerate(duct_rows):
        is_ridge = (idx % 2 == 0)
        c.set(x0, y, st[1])
        c.set(x1, y, st[1])
        for x in range(x0 + 1, x1):
            if x <= x0 + 2:
                col = wh[6] if is_ridge else cw[4]
            elif x >= x1 - 2:
                col = st[3] if is_ridge else st[2]
            else:
                col = cw[5] if is_ridge else st[4]
            c.set(x, y, col)
    # 4px tall 3/4 Elliptical Top Exhaust Flange / Open Collar (x=9..19, y=1..4)
    c.ellipse(9, 1, 19, 4, st[2])
    c.ellipse(10, 1, 18, 4, st[5])
    c.rect(11, 2, 17, 3, ku[1])  # dark open exhaust duct bore
    c.hline(11, 16, 1, st[6])

    # Front Upper Blue Control & Differential-Pressure Gauge Panel (x=5..26, y=20..27)
    c.box(5, 20, 26, 27, bl[3], bl[1])
    c.hline(6, 25, 20, bl[4])
    # Round white Magnehelic differential pressure dial gauge (x=6..11, y=21..26)
    c.box(6, 21, 11, 26, wh[6], st[1])
    c.set(6, 21, bl[3])
    c.set(11, 21, bl[3])
    c.set(6, 26, bl[3])
    c.set(11, 26, bl[3])
    c.set(8, 24, ku[1])
    c.set(9, 23, red[3])
    c.set(10, 22, red[4])
    # Digital '-15 Pa' negative-pressure LED screen (x=13..20, y=21..24)
    c.rect(13, 21, 20, 24, ku[1])
    c.set(14, 22, gr[4])
    c.set(16, 22, gr[5])
    c.set(16, 23, gr[5])
    c.set(18, 22, gr[5])
    c.set(19, 23, gr[4])
    c.set(14, 25, gr[5])
    c.set(16, 25, yl[4])
    c.rect(22, 21, 24, 23, red[3])
    c.set(22, 21, red[4])
    c.rect(22, 24, 24, 26, st[5])

    # Middle Sealed HEPA H14 Filter Chamber Door (x=5..26, y=28..36)
    c.rect(5, 28, 26, 36, wh[5])
    c.vline(5, 28, 36, wh[6])
    c.vline(26, 28, 36, cw[2])
    c.box(7, 29, 24, 35, cw[5], cw[2])
    c.rect(6, 31, 7, 33, st[3])
    c.set(6, 31, st[5])
    c.rect(24, 31, 25, 33, st[3])
    c.set(24, 31, st[5])
    c.rect(11, 30, 20, 32, bl[3])
    c.hline(12, 19, 31, wh[6])
    c.hline(14, 17, 33, bl[4])
    c.hline(15, 16, 34, bl[4])

    # Lower Pre-Filter Intake Grille (x=5..26, y=37..43)
    c.rect(5, 37, 26, 43, cw[3])
    c.box(7, 38, 24, 42, ku[2], st[1])
    for ly in (39, 41):
        c.hline(8, 23, ly, st[4])
    c.hline(5, 26, 43, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c10-ppe-station-rack (2x3 = 32x48, Class A)
# Hospital isolation-entry organizer cabinet stocked with blue nitrile gloves,
# face shields, yellow gowns, and N95 masks
# ---------------------------------------------------------------------------
def gen_ppe_station_rack() -> Image.Image:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    tl = P["teal"]
    red = P["red"]
    ku = P["kuro"]

    # Ground contact shadow
    c.shadow(2, 44, 30, 47)

    # Tall Class A PPE Organizer Cabinet (x=2..29, y=4..45) - strictly vertical outer walls!
    c.box(2, 4, 29, 45, wh[5], cw[0])

    # 6px deep 3/4 flat top deck (y=4..9)
    c.rect(3, 5, 28, 9, cw[4])
    c.rect(3, 5, 26, 7, wh[6])
    c.hline(3, 28, 10, wh[6])  # 1px crisp front edge
    c.hline(3, 28, 11, cw[1])  # 1px eave shadow

    # Hand-sanitizer pump bottle & disinfectant wipes tub sitting on top deck + deck shadows!
    c.rect(7, 7, 10, 8, cw[2])   # bottle shadow on top deck
    c.box(6, 3, 9, 7, gl[5], gl[2])
    c.set(7, 4, wh[6])
    c.vline(7, 1, 2, wh[6])
    c.hline(7, 9, 1, wh[5])

    c.rect(22, 7, 26, 8, cw[2])  # canister shadow on top deck
    c.box(21, 2, 25, 7, wh[5], bl[2])
    c.hline(21, 25, 2, bl[4])
    c.hline(22, 24, 5, bl[3])

    # Blue 'PPE STATION' isolation header bar (x=3..28, y=12..14)
    c.rect(3, 12, 28, 14, bl[2])
    c.hline(3, 28, 12, bl[3])
    c.set(5, 13, wh[6])
    c.hline(8, 14, 13, wh[6])
    c.hline(17, 23, 13, wh[6])
    c.set(26, 13, yl[4])

    # Interior cabinet backing (x=4..27, y=15..42)
    c.rect(4, 15, 27, 42, cw[1])
    c.vline(3, 15, 43, wh[6])
    c.vline(28, 15, 43, cw[3])

    # --- Tier 1 (y=15..21): 3 Nitrile Glove Dispenser Boxes (S / M / L) ---
    for bx, shade in ((4, bl[4]), (12, bl[3]), (20, gl[4])):
        c.box(bx, 15, bx + 7, 21, shade, bl[1])
        c.hline(bx + 1, bx + 6, 16, wh[6])
        c.rect(bx + 2, 18, bx + 5, 19, ku[1])
        c.hline(bx + 3, bx + 4, 18, gl[6])
    c.hline(3, 28, 22, wh[6])

    # --- Tier 2 (y=23..30): Face Shields (left) + N95 Respirators (right) ---
    c.vline(16, 23, 30, wh[5])
    for fx in (5, 10):
        c.rect(fx, 24, fx + 4, 25, bl[4])
        c.rect(fx, 26, fx + 4, 29, gl[5])
        c.vline(fx + 1, 26, 29, wh[6])
        c.vline(fx + 4, 26, 29, gl[3])
    c.box(18, 24, 26, 30, wh[5], tl[1])
    c.rect(18, 24, 26, 26, tl[3])
    c.hline(19, 25, 25, wh[6])
    c.rect(20, 27, 24, 29, wh[6])
    c.hline(20, 24, 28, cw[3])
    c.set(22, 28, yl[4])
    c.hline(3, 28, 31, wh[6])

    # --- Tier 3 (y=32..42): Hanging Yellow Isolation Gown + Folded Gown Stack + Bio-sign ---
    c.vline(20, 32, 42, wh[5])
    # Hanging yellow isolation gown on hook (x=5..11, y=32..42) -> unmistakable gown silhouette!
    c.set(8, 32, st[5])          # chrome coat hook
    c.hline(6, 10, 33, yl[4])    # gown shoulders
    c.set(8, 33, cw[1])          # V-neck collar opening
    c.rect(5, 34, 11, 37, yl[4]) # sleeves & upper torso
    c.vline(5, 34, 38, yl[5])    # left sleeve highlight
    c.vline(11, 34, 38, yl[2])   # right sleeve shadow
    c.rect(6, 37, 10, 42, yl[4]) # hanging gown skirt
    c.vline(7, 35, 42, yl[5])    # bright drape fold
    c.vline(9, 36, 42, yl[2])    # shaded drape crease
    c.hline(6, 10, 37, wh[6])    # white waist tie belt

    # Neatly folded stack of yellow spare gowns beside it (x=13..18, y=34..42)
    c.box(13, 34, 18, 42, yl[4], yl[1])
    c.hline(14, 17, 35, yl[5])
    c.hline(14, 17, 37, yl[2])
    c.hline(14, 17, 38, yl[5])
    c.hline(14, 17, 40, yl[2])
    c.hline(14, 17, 41, yl[5])

    # Right cubby (x=21..27, y=32..42): Red biohazard badge + blue bouffant caps bin
    c.box(21, 33, 27, 37, red[3], red[1])
    c.set(24, 35, yl[4])
    c.set(23, 34, yl[5])
    c.set(25, 34, yl[5])
    c.box(21, 38, 27, 42, gl[4], bl[2])
    c.hline(22, 26, 39, gl[6])

    # Lower cabinet kick-plinth (y=43..45)
    c.rect(3, 43, 28, 44, cw[3])
    c.hline(3, 28, 44, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c10-temp-tent-desk (3x3 = 48x48, Class B)
# Clean white-and-clear acrylic outdoor medical testing booth with built-in
# glove ports and specimen cooler box
# ---------------------------------------------------------------------------
def gen_temp_tent_desk() -> Image.Image:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    red = P["red"]
    yl = P["yellow"]
    ku = P["kuro"]
    gr = P["green"]

    # Ground contact shadow under booth + side cooler cart
    c.shadow(2, 44, 36, 47)
    c.shadow(36, 43, 46, 46)

    # --- Main Walk-Through Acrylic Screening Booth (x=2..35, y=3..45) ---
    c.box(2, 3, 35, 45, wh[5], cw[0])

    # 7px deep 3/4 Horizontal Roof Canopy (y=3..9)
    c.rect(3, 4, 34, 9, cw[4])
    c.rect(3, 4, 33, 6, wh[6])
    # Rooftop positive-pressure HEPA blower unit (x=11..25, y=1..7) with 4px 3/4 top + front grill
    c.box(11, 1, 25, 7, cw[4], cw[0])
    c.rect(12, 2, 24, 4, wh[6])  # 3/4 top plane of blower box
    c.hline(12, 24, 5, cw[2])
    c.hline(13, 20, 6, st[2])    # front louver slot
    c.set(22, 6, gr[4])
    c.set(23, 6, gr[5])

    # Front canopy edge (y=10) + Blue clinical 'TESTING' fascia (y=11..14)
    c.hline(3, 34, 10, wh[6])
    c.rect(3, 11, 34, 14, bl[3])
    c.hline(3, 34, 11, bl[4])
    c.hline(5, 7, 12, wh[6])
    c.vline(6, 11, 13, wh[6])
    for tx in (10, 12, 14, 16, 19, 21, 23, 25):
        c.vline(tx, 12, 13, wh[6])
    c.rect(29, 12, 32, 13, gr[4])

    # Vertical white aluminum booth frame pillars (x=3..4 and x=33..34, y=15..44)
    c.rect(3, 15, 4, 44, wh[6])
    c.rect(33, 15, 34, 44, cw[3])

    # Clear Acrylic Front Window Wall (Class B slim glass plane, x=5..32, y=15..30)
    c.box(5, 15, 32, 30, gl[3], st[2])
    c.hline(8, 29, 16, wh[6])
    c.hline(7, 30, 17, gl[5])
    c.rect(6, 18, 31, 29, gl[4])
    c.rect(7, 19, 12, 27, gl[3])
    c.rect(16, 18, 21, 26, gl[5])
    for k in range(6):
        c.set(7 + k, 24 - k, gl[6])
        c.set(8 + k, 24 - k, wh[6])
        c.set(25 + k, 27 - k, gl[6])

    # Twin Built-in Circular Rubber/Nitrile Glove Ports (x=10..16 and x=21..27, y=20..26)
    for px0 in (10, 21):
        c.ellipse(px0, 20, px0 + 6, 26, ku[1])
        c.ellipse(px0 + 1, 21, px0 + 5, 25, bl[4])
        # Long white protective medical gloves extending forward out of ports
        c.rect(px0 + 1, 22, px0 + 5, 28, wh[5])
        c.hline(px0 + 1, px0 + 5, 22, bl[4])  # blue nitrile wrist seal ring
        c.vline(px0 + 2, 23, 28, wh[6])
        c.vline(px0 + 5, 23, 28, cw[3])
        # Sculpted thumb & fingers reaching over sampling counter
        c.set(px0 + 1, 28, wh[6])
        c.set(px0 + 2, 29, wh[6])
        c.set(px0 + 3, 29, wh[5])
        c.set(px0 + 4, 29, cw[4])

    # Exterior Sampling Shelf / Counter (x=4..33, y=30..35 -> 4px 3/4 shelf + 1px front lip)
    c.box(4, 30, 33, 35, cw[4], cw[0])
    c.rect(5, 31, 32, 33, wh[6])
    c.hline(5, 32, 34, cw[3])
    c.rect(6, 31, 8, 33, st[2])
    c.set(7, 32, st[5])
    c.box(16, 30, 21, 33, st[4], st[1])
    for sx in (17, 19, 20):
        c.set(sx, 29, red[3])
        c.set(sx, 30, wh[6])
    c.rect(29, 29, 31, 33, tl[4])
    c.set(30, 28, wh[6])

    # Booth Lower Insulated White Base Wall (x=5..32, y=36..44)
    c.rect(5, 36, 32, 43, wh[5])
    c.rect(5, 39, 32, 41, bl[3])
    c.hline(5, 32, 39, bl[4])
    c.rect(3, 44, 6, 45, st[2])
    c.rect(31, 44, 34, 45, st[2])

    # --- Right Attached Specimen Cooler Box on Steel Stand (x=36..45, y=24..44) ---
    c.box(36, 35, 45, 44, st[3], st[1])
    c.rect(37, 37, 44, 42, cw[1])
    c.box(38, 37, 43, 42, yl[4], yl[1])
    c.hline(38, 43, 37, red[3])
    c.set(40, 40, red[3])

    c.box(36, 24, 45, 35, bl[3], bl[1])
    c.box(36, 24, 45, 29, wh[5], cw[1])
    c.rect(37, 25, 44, 27, wh[6])
    c.hline(39, 42, 26, bl[3])
    c.rect(37, 30, 44, 34, bl[3])
    c.vline(37, 30, 34, bl[4])
    c.rect(39, 31, 42, 33, wh[6])
    c.set(40, 32, red[3])
    c.set(41, 32, red[3])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c10-ambulance-bag-st (2x2 = 32x32, Class C)
# Bright orange EMS paramedic trauma backpack leaning beside a yellow rigid
# spine-board stretcher and neck collar
# ---------------------------------------------------------------------------
def gen_ambulance_bag_st() -> Image.Image:
    c = Canvas(32, 32)
    org = P["orange"]
    yl = P["yellow"]
    red = P["red"]
    bl = P["blue"]
    wh = P["white"]
    ku = P["kuro"]
    st = P["steel"]
    gr = P["green"]

    # Unified bottom-right contact shadow
    c.shadow(2, 27, 30, 31)

    # --- 1. Rear-Right Yellow Rigid Spine-Board Stretcher (x=15..28, y=1..28) ---
    c.box(15, 1, 28, 28, yl[4], yl[0])
    c.set(15, 1, TRANSPARENT)
    c.set(28, 1, TRANSPARENT)
    c.hline(16, 27, 1, yl[0])
    c.hline(16, 27, 2, yl[5])
    c.vline(16, 3, 26, yl[5])
    c.vline(27, 3, 26, yl[2])
    for hy in (6, 12, 18, 23):
        c.vline(16, hy, hy + 2, ku[1])
        c.vline(27, hy, hy + 2, ku[1])
    # Red foam head-immobilizer blocks strapped near top (x=17..26, y=4..8)
    c.box(17, 4, 20, 8, red[3], red[0])
    c.set(18, 5, red[4])
    c.box(23, 4, 26, 8, red[3], red[0])
    c.set(24, 5, red[4])
    c.hline(17, 26, 6, ku[2])
    # Black spider immobilization straps + orange quick-release buckles
    for sy in (11, 16, 21):
        c.hline(17, 26, sy, ku[1])
        c.set(21, sy, org[4])
        c.set(22, sy, org[3])
    c.vline(21, 9, 23, ku[2])

    # --- 2. Front-Left Bright Orange EMS Trauma Backpack (x=2..17, y=8..29) ---
    # Tucked green portable oxygen cylinder in left side sleeve (x=2..4, y=11..25)
    c.box(2, 13, 4, 25, gr[3], gr[0])
    c.vline(3, 14, 23, gr[4])
    c.hline(2, 4, 19, ku[1])     # black retention strap around O2 tank
    c.rect(2, 11, 4, 13, st[4])  # chrome regulator valve
    c.set(3, 11, yl[4])

    # Top webbing grab handle (x=8..13, y=7..9)
    c.hline(9, 12, 7, ku[1])
    c.set(8, 8, ku[1])
    c.set(13, 8, ku[1])
    # Sculpted orange Cordura trauma pack body with 5px 3/4 rounded top crown (y=9..13)
    c.box(4, 9, 17, 29, org[3], org[0])
    c.set(4, 9, TRANSPARENT)
    c.set(17, 9, TRANSPARENT)
    c.hline(5, 16, 9, org[0])
    c.rect(5, 10, 16, 13, org[4])
    c.hline(6, 14, 10, org[5])
    c.hline(5, 16, 14, ku[1])    # heavy top-compartment U-zipper seam
    c.set(13, 14, st[5])

    # Upper front pocket + hi-vis reflective yellow/white strips + Star-of-Life badge
    c.rect(5, 15, 16, 20, org[3])
    c.vline(5, 15, 27, org[4])
    c.vline(16, 15, 27, org[2])
    c.vline(6, 15, 27, yl[5])
    c.vline(15, 15, 27, wh[6])
    c.box(8, 15, 13, 20, wh[6], bl[2])
    c.hline(9, 12, 17, bl[3])
    c.hline(9, 12, 18, bl[3])
    c.vline(10, 16, 19, bl[3])
    c.vline(11, 16, 19, bl[3])

    # Lower protruding front trauma pouch (x=6..15, y=21..28)
    c.box(6, 21, 15, 28, org[3], org[1])
    c.hline(7, 14, 22, org[4])
    c.hline(7, 14, 24, ku[1])
    c.set(10, 24, st[5])
    c.hline(7, 14, 26, yl[5])

    # --- 3. Foreground Right Cervical Neck Collar (x=17..29, y=22..30) ---
    c.ellipse(17, 22, 29, 29, bl[2])
    c.ellipse(18, 23, 28, 29, wh[5])
    c.rect(20, 23, 26, 25, ku[1])
    c.hline(20, 26, 23, bl[4])
    c.hline(19, 27, 26, wh[6])
    c.rect(22, 27, 24, 28, ku[2])
    c.hline(19, 27, 29, bl[3])
    c.rect(27, 25, 28, 27, ku[1])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c10-organ-cooler-box (2x1 = 32x16, Class A)
# Reinforced red-and-white insulated medical transport cooler stamped with
# red cross and digital cold-chain seal
# ---------------------------------------------------------------------------
def gen_organ_cooler_box() -> Image.Image:
    c = Canvas(32, 16)
    red = P["red"]
    maple = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    gl = P["glass"]

    # Ground contact shadow (y=14..15)
    c.shadow(3, 14, 29, 15)

    # Side heavy-duty swing handles protruding on left (x=2..3) & right (x=28..29)
    c.box(2, 8, 3, 12, red[2], maple[0])
    c.set(2, 9, red[4])
    c.box(28, 8, 29, 12, red[2], maple[0])
    c.set(29, 9, red[3])

    # Main Class A Insulated Cooler Box (x=4..27, y=1..14) - strict vertical walls!
    # 1) 6px deep flat 3/4 Top Hinged Lid (y=1..6) in bright emergency red
    c.box(4, 1, 27, 6, red[3], maple[0])
    c.rect(5, 2, 26, 5, red[4])
    c.hline(5, 24, 2, red[5])
    # Recessed molded top handle trough & white folding bail handle (x=8..19, y=3..4)
    c.rect(8, 3, 19, 4, maple[2])
    c.hline(9, 18, 4, wh[6])
    c.set(8, 4, st[4])
    c.set(19, 4, st[4])
    # Digital Cold-Chain Temperature Logger embedded in right lid (x=21..25, y=2..5)
    c.box(21, 2, 25, 5, ku[2], ku[0])
    c.set(22, 3, gr[5])
    c.set(23, 3, gl[6])
    c.set(24, 3, gl[6])
    c.set(22, 4, bl[4])
    # Crisp 1px front lid highlight bevel (y=6)
    c.hline(5, 26, 6, red[5])

    # 2) Front Insulated White Body (y=7..14)
    c.box(4, 7, 27, 14, wh[5], cw[0])
    c.hline(5, 26, 7, cw[1])   # crisp lid overhang eave shadow
    c.rect(5, 8, 26, 13, wh[5])
    c.vline(6, 8, 13, wh[6])

    # Reinforced dark charcoal impact corner bumpers (x=4..5 and x=26..27)
    c.rect(4, 7, 5, 14, ku[2])
    c.vline(5, 8, 13, ku[3])
    c.rect(26, 7, 27, 14, ku[1])
    c.vline(26, 8, 13, ku[2])

    # Twin stainless compression latches + tamper-evident cold-chain seal tag
    c.rect(8, 7, 9, 9, st[5])
    c.set(8, 9, st[3])
    c.rect(22, 7, 23, 9, st[5])
    c.set(23, 10, bl[4])
    c.set(23, 11, yl[4])

    # Bold Stamped Red Cross Emblem in center (x=13..17, y=8..12)
    c.rect(14, 8, 16, 12, red[3])
    c.rect(13, 9, 17, 11, red[3])
    c.set(14, 9, red[4])
    c.hline(7, 11, 10, bl[3])
    c.hline(7, 10, 12, cw[2])
    c.hline(19, 21, 11, red[3])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c10-uv-disinfect-bot (1x3 = 16x48, Class C)
# Modern cylindrical hospital autonomous UV-C disinfection robot glowing crisp
# violet-blue germicidal lamps on wheels
# ---------------------------------------------------------------------------
def gen_uv_disinfect_bot() -> Image.Image:
    c = Canvas(16, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    pk = P["pink"]
    red = P["red"]
    yl = P["yellow"]
    tl = P["teal"]

    # Elliptical ground contact shadow (x=2..14, y=44..47)
    c.ellipse(2, 44, 14, 47, P["asphalt"][1])
    c.ellipse(3, 45, 13, 46, P["asphalt"][0])

    # Hidden drive wheels peeking beneath robotic base (y=43..45)
    c.rect(3, 43, 4, 45, ku[1])
    c.rect(11, 43, 12, 45, ku[1])

    # --- 1. Sculpted Cylindrical Robotic Base Chassis (x=1..14, y=31..44) ---
    c.ellipse(1, 31, 14, 36, cw[0])
    c.ellipse(2, 31, 13, 35, wh[5])
    c.hline(4, 10, 32, wh[6])
    for y in range(34, 43):
        c.set(1, y, cw[0])
        c.set(2, y, wh[5])
        c.set(3, y, wh[6])
        c.set(4, y, wh[6])
        c.set(5, y, wh[5])
        c.set(6, y, wh[5])
        c.set(7, y, cw[4])
        c.set(8, y, cw[4])
        c.set(9, y, cw[3])
        c.set(10, y, cw[3])
        c.set(11, y, cw[2])
        c.set(12, y, cw[1])
        c.set(13, y, cw[1])
        c.set(14, y, cw[0])
    c.hline(2, 13, 43, cw[1])
    c.hline(3, 12, 44, cw[0])

    # Red E-Stop mushroom button + LiDAR navigation slit + UV warning triangle
    c.rect(7, 34, 8, 35, red[3])
    c.set(7, 34, red[4])
    c.rect(3, 37, 12, 38, ku[1])
    c.set(5, 37, tl[4])
    c.set(7, 37, gl[6])
    c.set(8, 37, gl[5])
    c.set(10, 37, bl[4])
    c.rect(7, 40, 8, 41, yl[4])
    c.set(7, 40, yl[5])

    # --- 2. Glowing Violet-Blue UV-C Quartz Lamp Array Column (x=2..13, y=7..32) ---
    c.rect(3, 8, 12, 31, nv[2])
    for y in range(8, 32):
        c.set(2, y, st[3])     # left outer chrome guard rod
        c.set(3, y, nv[4])     # violet-indigo glow halo
        # Tube 1 (left-front glowing quartz UV-C tube)
        c.set(4, y, bl[5])
        c.set(5, y, wh[6])
        # Central parabolic reflector with subtle violet-pink & cyan-violet germicidal shimmer
        c.set(6, y, nv[5])
        c.set(7, y, pk[4] if (y % 4 == 0) else nv[4])
        c.set(8, y, gl[6])
        c.set(9, y, nv[4])
        # Tube 2 (right-front glowing quartz UV-C tube)
        c.set(10, y, wh[6])
        c.set(11, y, nv[5])
        c.set(12, y, nv[3])
        c.set(13, y, st[2])    # right outer chrome guard rod

    # Horizontal stainless retaining rings at y=15, y=23, y=31
    for ry in (15, 23, 31):
        c.hline(2, 13, ry, st[3])
        c.hline(3, 9, ry, st[5])
        c.set(2, ry, st[1])
        c.set(13, ry, st[1])

    # --- 3. Elliptical 6px 3/4 Top Cap + Safety Motion Puck (x=2..13, y=2..8) ---
    c.ellipse(2, 3, 13, 8, cw[0])
    c.ellipse(3, 3, 12, 7, wh[5])
    c.ellipse(4, 3, 10, 6, wh[6])
    c.hline(4, 11, 7, cw[3])
    c.box(6, 1, 9, 4, ku[2], ku[0])
    c.hline(6, 9, 1, st[5])
    c.set(7, 2, nv[5])
    c.set(8, 2, tl[5])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c10-er-curtain-bay (3x2 = 48x32, Class A)
# Hospital ER trauma bay headboard unit mounting oxygen/suction wall ports
# over a crisp blue-curtained exam stretcher
# ---------------------------------------------------------------------------
def gen_er_curtain_bay() -> Image.Image:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    yl = P["yellow"]
    red = P["red"]
    pk = P["pink"]
    ku = P["kuro"]

    # Ground contact shadow under curtain hem & ER stretcher
    c.shadow(8, 29, 46, 31)
    c.shadow(2, 27, 11, 29)

    # --- 1. Overhead Ceiling Curtain Track Rail (x=2..45, y=1..2) ---
    c.rect(2, 1, 45, 2, st[4])
    c.hline(2, 45, 1, st[6])
    for hx in range(3, 13, 2):
        c.set(hx, 3, st[3])

    # --- 2. Left Pleated Blue ER Privacy Curtain Wing (x=2..11, y=3..28) ---
    c.box(2, 3, 11, 28, bl[3], nv[1])
    for y in range(4, 8):
        for x in range(3, 11):
            c.set(x, y, cw[5] if (x + y) % 2 == 0 else cw[2])
    c.hline(3, 10, 8, wh[5])
    pleat_cols = [bl[5], bl[4], bl[2], bl[4], bl[5], bl[3], bl[2], bl[4]]
    for idx, x in enumerate(range(3, 11)):
        c.vline(x, 9, 26, pleat_cols[idx])
    c.hline(2, 11, 17, wh[6])
    c.hline(2, 11, 18, cw[3])
    for idx, x in enumerate(range(3, 11)):
        c.set(x, 27, nv[1] if idx % 2 == 1 else bl[3])
        c.set(x, 28, TRANSPARENT if idx % 2 == 1 else nv[1])

    # --- 3. Class A Wall-Mounted Medical Gas Headboard Trunk (x=13..45, y=3..14) ---
    # 5px 3/4 horizontal top deck (y=3..7) + crisp front lip (y=8) + brushed medical rail (y=9..14)
    c.box(13, 3, 45, 14, st[3], cw[0])
    c.rect(14, 4, 44, 7, cw[4])
    c.hline(14, 43, 4, wh[5])
    c.hline(14, 44, 8, wh[6])    # 1px bright front lip of headboard console
    c.hline(14, 44, 9, st[2])    # eave shadow under headboard lip
    c.rect(14, 10, 44, 13, cw[4])
    c.hline(14, 44, 11, bl[2])   # recessed dark-blue gas-manifold rail

    # Mounted Medical-Gas & Suction Wall Ports:
    # (a) Green Oxygen Flowmeter + Humidifier Bottle (x=16..19, y=8..14)
    c.rect(16, 8, 18, 10, gr[4])
    c.set(17, 7, st[6])
    c.rect(16, 11, 18, 13, P["glass"][5])
    c.set(17, 12, wh[6])
    # (b) Yellow Vacuum Suction Regulator + Pink Collection Canister (x=22..26, y=8..14)
    c.rect(22, 8, 24, 10, yl[4])
    c.rect(23, 11, 26, 14, pk[4])
    c.hline(23, 26, 11, yl[4])
    c.set(24, 12, pk[2])
    # (c) Red Emergency Power Outlets + Code-Blue Call Plate (x=29..35, y=9..13)
    c.rect(29, 9, 31, 12, red[3])
    c.set(30, 10, wh[5])
    c.rect(33, 9, 35, 12, wh[6])
    c.set(34, 10, bl[4])
    # (d) Coiled Vitals Lead & Examination Light (x=38..43, y=8..13)
    c.rect(38, 9, 40, 12, ku[2])
    c.rect(41, 8, 43, 10, wh[6])
    c.set(42, 11, yl[5])

    # --- 4. Class A ER Trauma Stretcher / Exam Bed (x=9..45, y=15..30) ---
    # Unobstructed 7px 3/4 flat mattress top (y=15..21) + front lip (y=22) + edge (y=23)!
    c.box(9, 15, 45, 24, bl[3], nv[0])
    c.rect(10, 16, 44, 21, bl[4])
    c.hline(10, 43, 16, bl[5])
    # Crisp white pillow at head (x=11..18, y=16..20)
    c.box(11, 16, 18, 20, wh[5], cw[1])
    c.rect(12, 17, 17, 19, wh[6])
    # Clean white exam sheet runner across center of blue mattress (x=21..42, y=17..20)
    c.rect(21, 17, 42, 20, wh[5])
    c.hline(21, 42, 17, wh[6])
    c.hline(10, 44, 22, bl[5])
    c.hline(10, 44, 23, nv[2])

    # Sleek Chrome Safety Side Rail along front edge (x=16..40, y=20..24)
    c.hline(16, 40, 20, st[6])
    for rx in (17, 23, 29, 35, 39):
        c.vline(rx, 21, 24, st[4])

    # Hydraulic Steel Undercarriage + Lower Oxygen Tray + Locking Casters (y=24..30)
    c.rect(11, 24, 43, 25, cw[4])
    c.hline(11, 43, 25, st[3])
    c.rect(13, 25, 15, 28, st[3])
    c.rect(39, 25, 41, 28, st[3])
    c.hline(15, 39, 28, st[4])
    c.rect(18, 26, 26, 27, gr[3])
    c.hline(19, 25, 26, gr[4])
    c.rect(27, 26, 28, 27, st[5])
    c.rect(31, 26, 36, 27, wh[5])

    for cx0 in (11, 41):
        c.rect(cx0, 27, cx0 + 2, 30, ku[2])
        c.set(cx0 + 1, 28, st[5])
        c.set(cx0 + 2, 27, red[3])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c10-decon-shower-cab (2x3 = 32x48, Class A)
# Bright yellow-and-white hospital emergency decontamination stall with
# translucent strip curtain and warning stripe
# ---------------------------------------------------------------------------
def gen_decon_shower_cab() -> Image.Image:
    c = Canvas(32, 48)
    yl = P["yellow"]
    org = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    red = P["red"]
    ku = P["kuro"]

    # Ground contact shadow
    c.shadow(3, 44, 29, 47)

    # Strictly vertical Class A Emergency Decontamination Stall (x=3..28, y=3..45)
    c.box(3, 3, 28, 45, yl[4], yl[0])

    # 1) 8px deep 3/4 Rectangular Roof Canopy (y=3..10)
    c.rect(4, 4, 27, 10, yl[4])
    c.hline(4, 26, 4, yl[5])
    c.box(6, 5, 25, 9, wh[5], cw[2])
    c.rect(7, 6, 24, 7, wh[6])
    # Top stainless water-inlet pipe manifold & red emergency valve wheel (x=12..19, y=1..7)
    c.rect(14, 2, 17, 7, st[4])
    c.vline(15, 2, 7, st[6])
    c.hline(12, 19, 1, red[3])
    c.hline(13, 18, 2, red[4])

    c.hline(4, 27, 11, yl[5])

    # 2) Diagonal Yellow/Charcoal Hazard Warning Fascia + Green ISO Safety-Shower Sign (y=12..16)
    for y in range(12, 17):
        for x in range(4, 28):
            is_dark = ((x + y) // 2) % 2 == 0
            c.set(x, y, ku[1] if is_dark else yl[4])
    c.box(12, 12, 19, 16, gr[3], wh[6])
    c.hline(14, 17, 13, wh[6])
    c.set(15, 14, wh[6])
    c.set(16, 14, wh[6])
    c.set(14, 15, gl[6])
    c.set(17, 15, gl[6])

    # 3) Vertical Yellow & White Structural Side Pillars (x=4..5 and x=26..27, y=17..40)
    c.rect(4, 17, 5, 40, yl[4])
    c.vline(4, 17, 40, yl[5])
    c.vline(5, 17, 40, wh[5])
    c.rect(26, 17, 27, 40, yl[3])
    c.vline(26, 17, 40, wh[5])

    # 4) Stall Interior + Translucent PVC Strip Curtain (x=6..25, y=17..37)
    c.rect(6, 17, 25, 37, cw[3])
    # Overhead bright orange-yellow drench showerhead cone inside top (x=13..18, y=17..20)
    c.hline(15, 16, 17, st[4])
    c.hline(14, 17, 18, org[4])
    c.hline(13, 18, 19, yl[4])
    c.hline(13, 18, 20, yl[5])
    # Interior emergency eye-wash bowl on left inner wall (x=7..11, y=27..30)
    c.rect(7, 28, 11, 30, yl[4])
    c.hline(7, 11, 28, yl[5])
    c.set(8, 27, st[5])
    c.set(10, 27, st[5])
    c.set(24, 24, org[4])
    c.set(24, 31, org[4])

    # 5 Overlapping Translucent PVC Vinyl Curtain Strips (x=6..25, y=21..37)
    strip_specs = [
        (6, 9, True),
        (10, 13, True),
        (14, 17, False),
        (18, 21, True),
        (22, 25, True),
    ]
    for sx0, sx1, full_tint in strip_specs:
        for y in range(21, 38):
            for x in range(sx0, sx1 + 1):
                cur = c.px[x, y]
                if x == sx1:
                    c.set(x, y, gl[3])
                elif full_tint:
                    if cur in (yl[4], yl[5], org[4]):
                        c.set(x, y, yl[5])
                    elif (x + y) % 9 == 0:
                        c.set(x, y, wh[6])
                    elif (x + y) % 9 == 1:
                        c.set(x, y, gl[6])
                    else:
                        c.set(x, y, gl[5] if x == sx0 else gl[4])
                else:
                    if (x + y) % 11 == 0:
                        c.set(x, y, gl[6])
    c.hline(6, 25, 17, st[4])

    # Exterior Pull-Rod Triangle Shower Handle on right pillar (x=25..27, y=18..28)
    c.vline(26, 18, 25, st[5])
    c.hline(25, 27, 26, red[3])
    c.set(25, 27, red[4])
    c.set(27, 27, red[3])
    c.set(26, 28, red[3])

    # 5) 3px Recessed Stainless Floor Grating (y=38..40) + 5px Yellow Sump Curb (y=41..45)
    for y in range(38, 41):
        for gx in range(6, 26):
            c.set(gx, y, st[5] if (gx + y) % 2 == 0 else st[2])
    c.box(3, 41, 28, 45, yl[3], yl[0])
    c.hline(4, 27, 41, yl[5])
    for hx in range(5, 27):
        if (hx // 2) % 2 == 0:
            c.set(hx, 43, ku[1])
    c.rect(28, 42, 29, 43, st[3])

    return c.img


ITEMS = [
    ("mo2k-c10-blood-donor-chr", "2x3 Class A", "Blood Donor Chair", gen_blood_donor_chr),
    ("mo2k-c10-triage-desk-er", "3x2 Class B", "ER Triage Desk", gen_triage_desk_er),
    ("mo2k-c10-negative-press-un", "2x3 Class A", "HEPA Neg-Press Unit", gen_negative_press_un),
    ("mo2k-c10-ppe-station-rack", "2x3 Class A", "PPE Station Rack", gen_ppe_station_rack),
    ("mo2k-c10-temp-tent-desk", "3x3 Class B", "Acrylic Test Booth", gen_temp_tent_desk),
    ("mo2k-c10-ambulance-bag-st", "2x2 Class C", "EMS Bag & Spineboard", gen_ambulance_bag_st),
    ("mo2k-c10-organ-cooler-box", "2x1 Class A", "Organ Cooler Box", gen_organ_cooler_box),
    ("mo2k-c10-uv-disinfect-bot", "1x3 Class C", "UV-C Disinfect Bot", gen_uv_disinfect_bot),
    ("mo2k-c10-er-curtain-bay", "3x2 Class A", "ER Curtain Bay", gen_er_curtain_bay),
    ("mo2k-c10-decon-shower-cab", "2x3 Class A", "Decon Shower Stall", gen_decon_shower_cab),
]


def build_preview(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 260
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b09 (Emergency, Blood Center, Isolation & Decon - 4x QA Sheet)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
        )

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        bx = cx + (cell_w - up.width) // 2
        by = cy + 22 + (192 - up.height) // 2

        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                chk = (58, 56, 72, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [bx + gx, by + gy, min(bx + up.width - 1, bx + gx + 15), min(by + up.height - 1, by + gy + 15)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (bx, by))
        draw.rectangle(
            [bx - 1, by - 1, bx + up.width, by + up.height],
            outline=(112, 106, 128, 255),
        )

        short_id = item_id.replace("mo2k-c10-", "")
        draw.text((cx + 12, cy + cell_h - 42), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 26), f"{meta} ({img.width}x{img.height})", fill=(160, 192, 224, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for item_id, meta, label, fn in ITEMS:
        img = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, meta, label, img))
        print(f"Saved {out_path.name} ({img.width}x{img.height})")
    build_preview(rendered)
    print(f"Saved {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
