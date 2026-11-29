#!/usr/bin/env python3
"""OGv2 Murim MU-09: Indoor Sect Hall, Scripture Library & Alchemy Furniture (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/murim-ogv2-bundle/pieces/

Targets:
  1. mu-in-sect-throne.png  (48x48) - Sect Master's Tiger-Skin & Rosewood Throne Dais (장문인 호피 태사의 단상)
  2. mu-in-scroll-shelf.png (48x48) - Martial Arts Secret Manual Bookshelf (장경각 비급 서가)
  3. mu-in-sword-altar.png  (48x48) - Ancestral Master's Sword & Tablet Shrine (조사 패위 보검 제단)
  4. mu-in-herb-cabinet.png (48x48) - Hundred-Herb Apothecary Drawer Cabinet (백초 약장)
  5. mu-in-guqin-table.png  (48x32) - Seven-String Guqin Zither & Incense Table (칠현금 거문고 탁자)
  6. mu-in-scholar-desk.png (48x32) - Sect Strategist's Four-Treasures Calligraphy Desk (문방사우 서안)
"""
from __future__ import annotations

import json
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# 1. mu-in-sect-throne.png (48x48, 3x3 tiles)
#    Sect Master's Tiger-Skin & Rosewood Throne Dais (장문인 호피 태사의 단상)
# ==============================================================================
def _draw_incense_stand(c: Canvas, R: dict[str, list[Color]], cx: int, y_base: int) -> None:
    dw = R["darkwood"]
    wood = R["wood"]
    kuro = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]

    # Contact shadow on dais carpet
    c.hline(cx - 2, cx + 3, y_base + 1, red[0])

    # Tall slender 3/4 rosewood stand (y_base-11 .. y_base)
    y_top = y_base - 11
    # Top square platform (3/4 plane)
    c.hline(cx - 2, cx + 2, y_top, wood[5])
    c.hline(cx - 2, cx + 2, y_top + 1, dw[4])
    c.hline(cx - 2, cx + 2, y_top + 2, dw[1])
    # Four slender legs + mid stretcher (allowing crimson dais carpet to peek around!)
    c.vline(cx - 2, y_top + 2, y_base, dw[3])
    c.vline(cx + 2, y_top + 2, y_base, dw[1])
    c.hline(cx - 2, cx + 2, y_top + 6, dw[3])
    c.px(cx, y_top + 3, yel[4])  # tiny brass apron stud

    # Gleaming round brass tripod censer (향로) on stand
    yc = y_top - 4
    c.hline(cx - 1, cx + 1, y_top - 1, org[2])       # short brass tripod feet
    c.rect(cx - 2, yc + 1, cx + 2, yc + 2, yel[4])   # brass belly
    c.hline(cx - 2, cx + 1, yc + 1, yel[5])          # bright highlight
    c.px(cx - 1, yc + 1, wht[6])                     # specular glint
    c.px(cx + 2, yc + 2, org[3])                     # shaded right curve
    c.px(cx - 3, yc + 1, yel[4])                     # left lion-ear handle
    c.px(cx + 3, yc + 1, org[3])                     # right lion-ear handle
    c.hline(cx - 1, cx + 1, yc, yel[5])              # pierced brass lid
    c.px(cx, yc - 1, yel[4])                         # lid finial

    # Delicate rising incense smoke wisps
    c.px(cx, yc - 2, wht[5])
    c.px(cx - 1, yc - 3, cwh[4])
    c.px(cx, yc - 4, wht[6])
    c.px(cx + 1, yc - 5, cwh[3])


def make_sect_throne(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    ink = R["ink"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    crm = R["cream"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=41..47)
    c.rect(3, 40, 45, 43, pave[0])
    c.hline(4, 44, 41, kuro[0])
    c.rect(8, 44, 40, 47, pave[0])
    c.hline(9, 39, 46, kuro[0])

    # 2) Stepped Rosewood & Red/Gold Carpeted Dais (단상, y=16..46)
    # Upper Dais Top Plane (x=3..44, y=16..35) + 3/4 right cheek
    c.hline(5, 42, 16, dw[0])
    c.px(4, 17, dw[0])
    c.px(43, 17, dw[0])
    # Outer Rosewood Timber Curb around Upper Dais
    c.rect(3, 17, 44, 35, dw[4])
    c.hline(4, 42, 17, wood[5])            # lit rear wood curb
    c.vline(3, 18, 35, dw[0])              # crisp left outline
    c.vline(4, 18, 35, wood[4])            # lit left curb
    c.vline(43, 18, 35, dw[2])             # shaded right curb
    c.vline(44, 18, 39, dw[0])             # crisp right outline
    # Mitered wood corner joints + brass corner plates
    for bx in (4, 42):
        c.px(bx, 17, yel[4])
        c.px(bx, 35, yel[4])

    # Rich Crimson & Imperial Gold Brocade Carpet on Upper Dais (x=6..41, y=18..35)
    c.rect(6, 18, 41, 35, red[2])
    # Inner bright crimson field
    c.rect(8, 20, 39, 34, red[3])
    # Subtle woven damask texture
    for y in range(20, 35):
        for x in range(8, 40):
            if (x + y) % 4 == 0:
                c.px(x, y, aka[3])
            elif (x - y) % 7 == 0:
                c.px(x, y, red[2])
    # Golden brocade border & geometric cloud-fret corners (zero text)
    c.hline(7, 40, 19, yel[4])
    c.hline(7, 40, 34, yel[4])
    c.vline(7, 19, 34, yel[4])
    c.vline(40, 19, 34, yel[3])
    for cx0, cy0 in ((8, 20), (38, 20), (8, 32), (38, 32)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, yel[5])
        c.px(cx0 + 1, cy0 + 1, red[3])

    # Upper Dais Front Riser (y=36..40, x=3..44)
    c.hline(3, 44, 36, wood[5])            # front nosing highlight
    c.rect(4, 37, 43, 39, dw[2])
    c.hline(4, 43, 40, dw[0])
    # Carved gold-inlaid lotus panel moldings on left & right riser wings
    for rx1, rx2 in ((6, 11), (36, 41)):
        c.rect(rx1, 37, rx2, 38, dw[3])
        c.hline(rx1 + 1, rx2 - 1, 38, yel[3])

    # Protruding Lower Front Step (전면 계단, x=9..38, y=38..45)
    c.vline(9, 38, 45, dw[0])
    c.vline(38, 38, 45, dw[0])
    # Top tread of lower step (y=38..41)
    c.rect(10, 38, 37, 41, dw[4])
    c.vline(10, 38, 41, wood[5])
    c.vline(37, 38, 41, dw[2])
    c.hline(10, 37, 42, wood[5])           # lower step front nosing
    # Lower step front riser (y=43..45)
    c.rect(10, 43, 37, 44, dw[2])
    c.hline(10, 37, 45, dw[0])

    # Central Red & Gold Carpet Runner Cascading Down Both Risers (x=14..33, y=35..44)
    c.rect(14, 35, 33, 44, red[3])
    c.hline(14, 33, 36, red[4])            # lit upper nosing roll
    c.hline(14, 33, 37, red[1])            # vertical riser shade
    c.rect(15, 38, 32, 41, red[3])         # lit lower tread carpet
    c.hline(15, 32, 42, red[4])            # lit lower nosing roll
    c.hline(15, 32, 43, red[2])            # lower riser carpet
    c.hline(15, 32, 44, red[1])
    # Gold side trims along carpet runner
    c.vline(14, 35, 44, yel[4])
    c.vline(15, 35, 44, yel[5])
    c.vline(32, 35, 44, yel[4])
    c.vline(33, 35, 44, yel[3])

    # 3) Cast Shadow Under Master Throne & Footstool on Upper Dais Carpet
    c.rect(12, 28, 35, 33, red[0])

    # 4) Wide Carved Rosewood Master Throne (태사의, x=11..36, y=3..32)
    # Winged Top Crest Rail (搭腦, x=11..36, y=3..7) with 3/4 top bevel
    c.hline(13, 34, 3, dw[0])
    c.hline(11, 36, 4, dw[0])
    c.hline(12, 35, 4, wood[5])            # bright 3/4 top edge of carved crest
    c.hline(11, 36, 5, dw[4])
    c.hline(12, 35, 6, dw[2])
    # Upturned dragon/cloud wing tips at x=10..12 and x=35..37
    c.px(10, 3, dw[0])
    c.px(10, 4, yel[5])
    c.px(11, 3, yel[4])
    c.px(37, 3, dw[0])
    c.px(37, 4, yel[4])
    c.px(36, 3, yel[3])
    # Gilded central sect crest finial above backrest (x=22..25, y=2..4)
    c.hline(22, 25, 2, dw[0])
    c.hline(22, 25, 3, yel[5])
    c.hline(23, 24, 4, org[4])

    # Backrest Frame & Openwork Carved Side Splats (x=13..34, y=7..18)
    c.rect(13, 7, 34, 18, dw[2])
    c.vline(13, 6, 18, dw[0])
    c.vline(14, 6, 18, wood[4])            # lit left backrest post
    c.vline(33, 6, 18, dw[3])
    c.vline(34, 6, 18, dw[0])              # right backrest post outline
    # Openwork lattice windows on left (x=15..17) and right (x=30..32) splats
    for sx in (15, 30):
        c.rect(sx, 8, sx + 2, 16, dw[1])
        c.px(sx + 1, 10, yel[4])
        c.px(sx + 1, 13, wood[4])
        c.px(sx + 1, 15, yel[3])

    # Wide 3/4 Horizontal Rosewood Seat Plane (x=12..35, y=18..25)
    c.rect(12, 18, 35, 25, dw[4])
    c.hline(13, 34, 18, wood[4])
    c.hline(12, 35, 25, wood[5])           # front edge of seat frame
    c.hline(12, 35, 26, dw[1])

    # Sweeping 3/4 Carved Armrests (扶手, left x=11..14, right x=33..36, y=13..25)
    # Left armrest (3px wide 3/4 top surface sloping gently forward)
    c.vline(11, 14, 25, dw[0])
    c.rect(12, 13, 14, 21, wood[5])
    c.vline(14, 14, 22, dw[3])
    c.px(12, 21, yel[5])                   # brass front scroll cap
    c.px(13, 21, yel[4])
    c.rect(12, 22, 13, 25, dw[3])          # front arm post

    # Right armrest
    c.vline(36, 14, 25, dw[0])
    c.rect(33, 13, 35, 21, wood[4])
    c.vline(35, 14, 22, dw[2])
    c.px(34, 21, yel[5])                   # brass front scroll cap
    c.px(35, 21, yel[3])
    c.rect(34, 22, 35, 25, dw[2])          # front arm post

    # Throne Carved Apron, Sturdy Legs & Rosewood Footstool (y=26..34)
    c.rect(13, 27, 34, 28, dw[2])
    c.hline(18, 29, 27, yel[4])            # gilded apron trim
    # Left & right throne legs
    c.rect(12, 26, 14, 32, dw[3])
    c.vline(12, 26, 32, dw[0])
    c.px(13, 32, yel[4])                   # brass foot sabot
    c.rect(33, 26, 35, 32, dw[2])
    c.vline(35, 26, 32, dw[0])
    c.px(34, 32, yel[3])
    # Stepped Rosewood Footstool (답대, x=17..30, y=30..34)
    c.rect(17, 30, 30, 32, cedar[3])
    c.hline(17, 30, 30, wood[5])           # 3/4 top tread of footstool
    c.hline(17, 30, 33, dw[1])
    c.px(17, 33, dw[0])
    c.px(30, 33, dw[0])

    # 5) Majestic Striped Tiger Pelt Draped Over Throne (호피, x=16..31, y=5..30)
    # Backrest pelt body (x=18..29, y=7..18)
    for y in range(7, 19):
        for x in range(18, 30):
            if x in (18, 29):
                col = wht[6] if (x + y) % 2 == 0 else crm[5]
            else:
                col = org[4] if (x + y) % 3 != 0 else yel[4]
                if y in (10, 13, 16) and x in (19, 20, 21, 26, 27, 28):
                    col = ink[0]
                elif y in (11, 14, 17) and x in (21, 22, 25, 26):
                    col = dw[0]
            c.px(x, y, col)

    # Fierce Tiger Head resting over top center of backrest (x=20..27, y=5..11)
    # Rounded ears with white inner tuft
    c.px(20, 5, ink[0])
    c.px(21, 5, yel[5])
    c.px(26, 5, ink[0])
    c.px(27, 5, yel[4])
    c.rect(21, 6, 26, 10, org[4])
    c.hline(22, 25, 6, org[5])
    # Cheek white ruff
    c.vline(20, 7, 9, wht[6])
    c.vline(27, 7, 9, wht[5])
    c.hline(21, 26, 10, wht[6])
    # Brow stripes (pure pixel geometry, zero characters)
    c.hline(22, 25, 7, ink[0])
    c.px(23, 6, ink[0])
    c.px(24, 8, ink[0])
    # Gleaming golden/white eyes & crimson nose
    c.px(21, 8, wht[6])
    c.px(22, 8, yel[5])
    c.px(25, 8, yel[5])
    c.px(26, 8, wht[6])
    c.hline(23, 24, 9, red[4])
    c.px(22, 10, wht[6])                   # tiny white fangs
    c.px(25, 10, wht[6])

    # Horizontal Seat Pelt Plane (x=15..32, y=19..25)
    for y in range(19, 26):
        for x in range(15, 33):
            if x in (15, 32):
                col = wht[5] if y % 2 == 0 else crm[5]
            elif y == 19:
                col = org[5]
            else:
                col = org[4] if (x * 2 + y) % 3 != 0 else yel[5]
                # Curved radial tiger stripes across seat cushion
                if (y in (20, 23) and x in (17, 18, 19, 28, 29, 30)) or (
                    y in (21, 24) and x in (19, 20, 27, 28)
                ):
                    col = ink[0]
                elif x in (23, 24) and y in (20, 22):
                    col = dw[1]
            c.px(x, y, col)

    # Splayed Tiger Paws & Hanging Front Apron Pelt (y=25..30)
    # Center scalloped apron flap (x=20..27, y=26..29)
    for y in range(26, 30):
        x_pad = 1 if y == 29 else 0
        for x in range(20 + x_pad, 28 - x_pad):
            if y == 29 or x in (20 + x_pad, 27 - x_pad):
                c.px(x, y, wht[6])
            else:
                c.px(x, y, ink[0] if (x + y) % 3 == 0 else org[4])
    # Left & Right Draped Forepaws (x=16..18 and x=29..31, y=25..29)
    for px0 in (16, 29):
        c.rect(px0, 25, px0 + 2, 27, org[4])
        c.hline(px0, px0 + 2, 26, ink[0])
        c.hline(px0, px0 + 2, 28, wht[6])
        c.px(px0, 29, crm[5])
        c.px(px0 + 2, 29, crm[5])
    # Striped Tiger Tail curling over right edge (x=31..33, y=23..28)
    tail_pts = [(31, 24), (32, 25), (33, 26), (33, 27), (32, 28)]
    for idx, (tx, ty) in enumerate(tail_pts):
        c.px(tx, ty, wht[6] if idx == len(tail_pts) - 1 else (ink[0] if idx % 2 == 1 else org[4]))

    # 6) Flanking Twin Brass Incense Stands on Left & Right Dais Wings
    _draw_incense_stand(c, R, cx=8, y_base=31)
    _draw_incense_stand(c, R, cx=39, y_base=31)

    return c


# ==============================================================================
# 2. mu-in-scroll-shelf.png (48x48, 3x3 tiles)
#    장경각 Martial Arts Secret Manual Bookshelf (장경각 비급 서가)
# ==============================================================================
def _draw_scroll_end(c: Canvas, x: int, y: int, wrap: Color, core: Color, tip: Color) -> None:
    """2x2 or 3x2 rolled silk scroll end facing 3/4 forward."""
    c.rect(x, y, x + 2, y + 1, wrap)
    c.px(x, y, core)
    c.px(x + 1, y + 1, core)
    c.px(x + 1, y, tip)


def make_scroll_shelf(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    grn = R["green"]
    midori = R["midori"]
    wht = R["white"]
    crm = R["cream"]
    cha = R["cha"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=42..46)
    c.rect(3, 42, 46, 46, pave[0])
    c.hline(4, 45, 44, kuro[0])

    # 2) Tall 3/4 Rosewood & Cedar Cabinet Frame + Prominent Top Cornice (y=2..12)
    # Upturned Ming Cornice Top Plane (y=2..9, x=2..45) — clearly visible 3/4 roof surface!
    c.hline(5, 43, 2, dw[0])
    c.px(3, 3, dw[0])
    c.px(4, 2, dw[0])
    c.px(44, 2, dw[0])
    c.px(45, 3, dw[0])
    # Wide visible 3/4 top wooden board (y=3..8)
    c.rect(4, 3, 44, 8, wood[4])
    c.hline(5, 41, 3, cedar[5])            # bright rear-left top bevel
    c.hline(4, 38, 4, wood[5])
    c.hline(6, 42, 5, wood[4])
    c.hline(5, 42, 6, wood[3])
    c.hline(4, 43, 7, wood[5])             # raised front cornice lip
    c.hline(3, 44, 8, cedar[5])            # bright front cornice nosing
    # Mitered top board plank seams & upturned scroll ears
    c.px(2, 4, dw[0])
    c.px(3, 4, wood[5])
    c.px(45, 4, dw[2])
    c.px(46, 4, dw[0])
    c.line(5, 3, 7, 7, wood[3])
    c.line(42, 3, 40, 7, dw[3])
    # Rolled archive tube & wooden sutra case resting on top cornice plane (y=2..6, x=14..29)
    c.rect(14, 3, 21, 5, dw[2])
    c.hline(14, 20, 3, cedar[4])
    c.px(17, 4, yel[5])                    # brass lock on top case
    c.rect(24, 4, 30, 5, blue[3])
    c.hline(25, 29, 4, blue[4])
    c.px(24, 4, crm[6])                    # scroll end on roof

    # Carved Front Cornice Frieze & Overhang Shadow (y=9..12)
    c.hline(2, 45, 9, dw[3])
    c.hline(3, 44, 10, dw[2])
    # Brass central Janggyeonggak cloud medallion & corner studs (zero text!)
    c.rect(21, 9, 25, 10, yel[4])
    c.hline(22, 24, 9, yel[5])
    c.px(6, 9, yel[4])
    c.px(40, 9, yel[4])
    c.hline(3, 44, 11, dw[0])              # deep cornice overhang shadow

    # 3) Main Cabinet Body (x=3..41 front, x=42..44 3/4 right cheek wall, y=11..44)
    # 3/4 Right Side Cheek Wall (gives undeniable 3D cabinet depth!)
    c.vline(42, 9, 43, wood[2])
    c.vline(43, 5, 43, dw[2])
    c.vline(44, 4, 42, dw[0])
    # Recessed decorative wood panels on right cheek
    c.rect(42, 13, 43, 24, dw[3])
    c.rect(42, 27, 43, 37, dw[3])

    # Left & Right Front Pillars
    c.vline(3, 11, 44, dw[0])
    c.vline(4, 11, 43, wood[5])
    c.vline(5, 11, 43, wood[3])
    c.vline(41, 11, 43, wood[3])

    # Deep Interior Recessed Backboard (x=6..40, y=12..36)
    c.rect(6, 12, 40, 36, dw[1])

    # Horizontal Shelf Decks (each with visible 3/4 interior floor + lit front edge + shadow)
    for sy in (19, 28, 36):
        c.hline(6, 40, sy - 1, wood[3])    # visible 3/4 shelf floor plane
        c.hline(5, 41, sy, wood[5])        # lit front shelf edge
        c.hline(5, 41, sy + 1, dw[2])      # shelf thickness
        if sy < 36:
            c.hline(6, 40, sy + 2, dw[0])  # cast shadow into cubby below

    # Vertical Cubby Dividers (staggered Duobaoge / Janggyeonggak grid)
    # Tier 1 (y=12..18): dividers at x=18 and x=28
    for vx in (18, 28):
        c.vline(vx, 12, 18, wood[4])
        c.vline(vx + 1, 12, 18, dw[2])
    # Tier 2 (y=21..27): dividers at x=16 and x=29 (Center Treasure Niche x=18..28!)
    for vx in (16, 29):
        c.vline(vx, 21, 27, wood[4])
        c.vline(vx + 1, 21, 27, dw[2])
    # Tier 3 (y=30..35): divider at x=22
    c.vline(22, 30, 35, wood[4])
    c.vline(23, 30, 35, dw[2])

    # 4) Rich Martial Arts Contents Across All Cubbies
    # --- TIER 1 LEFT (x=6..17, y=12..18): Honeycomb Silk Scroll Cubby (blue/yellow/red) ---
    c.hline(6, 17, 15, dw[2])              # sub-divider
    c.vline(11, 12, 18, dw[2])
    _draw_scroll_end(c, 7, 13, blue[4], wht[6], kuro[1])
    _draw_scroll_end(c, 10, 13, yel[4], crm[6], red[3])
    _draw_scroll_end(c, 13, 13, red[4], wht[6], yel[5])
    _draw_scroll_end(c, 6, 16, yel[5], wht[6], dw[1])
    _draw_scroll_end(c, 9, 16, red[3], crm[6], kuro[1])
    _draw_scroll_end(c, 12, 16, blue[3], wht[6], yel[4])
    _draw_scroll_end(c, 15, 16, blue[5], crm[6], red[4])

    # --- TIER 1 CENTER (x=20..27, y=12..18): Sealed Imperial Brocade Master Case ---
    c.rect(20, 14, 27, 17, red[3])
    c.hline(20, 27, 14, red[4])            # 3/4 top lid of brocade box
    c.hline(20, 27, 16, yel[4])            # gold ribbon band
    c.px(23, 16, wht[6])                   # bone/jade clasp toggle
    c.px(24, 16, yel[5])
    # Rolled yellow scroll perched on top of brocade box
    c.rect(21, 12, 26, 13, yel[4])
    c.px(21, 12, wht[6])

    # --- TIER 1 RIGHT (x=30..40, y=12..18): Upright Thread-Stitched Manuals (선장본) ---
    # Four thick upright indigo/navy & crimson stitched volumes with white binding stitches
    spines = [
        (30, 32, 12, navy[3], navy[4]),
        (33, 34, 13, blue[3], blue[4]),
        (35, 37, 12, navy[2], navy[3]),
        (38, 40, 13, red[2], red[3]),
    ]
    for sx1, sx2, sy1, col_dark, col_lit in spines:
        c.rect(sx1, sy1, sx2, 18, col_dark)
        c.vline(sx1, sy1, 18, col_lit)
        c.hline(sx1, sx2, sy1, wht[5])     # visible 3/4 top page block!
        # Traditional 4-hole white thread spine stitches (선장본 실묶음)
        for wy in (sy1 + 1, sy1 + 3, 17):
            c.px(sx2, wy, wht[6])
        # Tiny vertical cream title slip (1x3 solid pixels, zero text)
        if sx2 - sx1 >= 2:
            c.vline(sx1 + 1, sy1 + 2, sy1 + 4, crm[6])

    # --- TIER 2 LEFT (x=6..15, y=21..27): Flat-Stacked Secret Manuals + Leaning Scroll ---
    # Two stacked 3/4 선장본 showing blue cover + crisp white fore-edge pages
    c.rect(6, 25, 12, 27, navy[3])
    c.hline(6, 12, 26, wht[6])             # bright white page block
    c.hline(6, 12, 27, crm[4])
    c.rect(7, 22, 13, 24, blue[3])
    c.hline(7, 12, 22, blue[4])            # 3/4 top cover
    c.px(8, 22, crm[6])                    # blank cream label strip
    c.px(9, 22, crm[6])
    c.hline(7, 13, 24, wht[6])             # bright white page edges
    # Diagonal crimson scroll leaning at x=14..15
    c.vline(14, 22, 27, red[4])
    c.vline(15, 23, 27, red[2])
    c.px(14, 22, wht[6])

    # --- TIER 2 CENTER (x=18..28, y=21..27): Glowing Jade Slip Box (발광 옥간함) ---
    # Softjade ambient glow on niche back wall
    c.rect(19, 21, 27, 24, teal[1])
    c.hline(20, 26, 21, teal[2])
    c.px(20, 22, teal[4])
    c.px(26, 22, teal[4])
    c.px(23, 21, grn[4])
    # Ornate darkwood & gold-trimmed open casket (x=19..27, y=24..27)
    c.rect(19, 25, 27, 27, dw[3])
    c.hline(19, 27, 25, yel[4])            # gilded rim
    c.px(23, 26, yel[5])                   # front golden lock plate
    # Luminous Jade Martial Slips (옥간) arrayed in 3/4 inside open box (y=22..24)
    c.rect(20, 23, 26, 24, teal[4])
    for jx in (20, 22, 24, 26):
        c.vline(jx, 22, 24, grn[5] if jx in (22, 24) else teal[5])
    c.px(22, 22, wht[6])                   # brilliant jade specular gleam
    c.px(24, 23, midori[7])
    c.px(21, 23, grn[4])

    # --- TIER 2 RIGHT (x=31..40, y=21..27): Packed Rolled Silk Martial Scrolls ---
    # Pyramid stack of colorful silk scrolls seen in 3/4 depth
    for sx, sy, cw, cc in (
        (31, 25, blue[4], wht[6]),
        (34, 25, red[4], crm[6]),
        (37, 25, yel[4], wht[6]),
        (32, 23, yel[5], wht[6]),
        (35, 23, blue[3], crm[6]),
        (38, 23, red[3], wht[6]),
        (34, 21, teal[4], wht[6]),
        (37, 21, yel[4], crm[6]),
    ):
        c.rect(sx, sy, sx + 2, sy + 1, cw)
        c.px(sx, sy, cc)
        c.px(sx + 1, sy, kuro[1])

    # --- TIER 3 LEFT (x=6..21, y=30..35): Upright Manuals + Flat Scroll Bundle ---
    for sx, col1, col2 in (
        (6, navy[3], navy[4]),
        (8, navy[2], blue[3]),
        (10, cha[3], cha[4]),
        (12, navy[3], blue[4]),
        (14, red[2], red[4]),
    ):
        c.rect(sx, 30, sx + 1, 35, col1)
        c.vline(sx, 30, 35, col2)
        c.px(sx, 30, wht[5])
        c.px(sx + 1, 31, wht[6])
        c.px(sx + 1, 34, wht[6])
    # Tied bundle of 3 scrolls at x=17..21
    c.rect(17, 33, 21, 35, yel[4])
    c.rect(17, 31, 20, 32, blue[4])
    c.vline(19, 31, 35, red[4])            # crimson tie ribbon
    c.px(17, 33, wht[6])
    c.px(17, 31, crm[6])

    # --- TIER 3 RIGHT (x=24..40, y=30..35): Diagram Scroll Tubes & Brass-Bound Archive Chest ---
    c.rect(25, 31, 32, 35, dw[3])
    c.hline(25, 32, 31, cedar[4])          # 3/4 chest lid
    c.px(25, 31, yel[4])
    c.px(32, 31, yel[4])
    c.rect(28, 32, 29, 33, yel[5])         # brass padlock
    # Rolled silk scrolls stacked beside chest (x=34..40)
    _draw_scroll_end(c, 34, 33, red[4], wht[6], yel[5])
    _draw_scroll_end(c, 37, 33, blue[4], crm[6], kuro[1])
    _draw_scroll_end(c, 35, 31, yel[5], wht[6], red[3])
    _draw_scroll_end(c, 38, 31, red[3], crm[6], kuro[1])

    # 5) Lower Base Drawers & Bracket Feet (y=38..44)
    c.rect(6, 38, 22, 41, wood[3])
    c.hline(6, 22, 38, cedar[4])
    c.rect(13, 39, 15, 40, yel[5])         # left brass pull
    c.vline(23, 38, 42, dw[1])
    c.rect(24, 38, 40, 41, wood[3])
    c.hline(24, 40, 38, cedar[4])
    c.rect(31, 39, 33, 40, yel[5])         # right brass pull
    c.hline(4, 41, 42, dw[2])
    # Carved bracket feet + dark recessed under-arch
    c.rect(4, 43, 9, 44, dw[3])
    c.rect(36, 43, 41, 44, dw[2])
    c.rect(10, 43, 35, 44, kuro[0])

    return c


# ==============================================================================
# 3. mu-in-sword-altar.png (48x48, 3x3 tiles)
#    Ancestral Master's Sword & Tablet Shrine (조사 패위 보검 제단)
# ==============================================================================
def _draw_altar_candle(c: Canvas, R: dict[str, list[Color]], cx: int, y_base: int) -> None:
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]
    dw = R["darkwood"]

    # Brass lotus candlestick foot (y_base-3 .. y_base)
    c.hline(cx - 2, cx + 2, y_base, dw[0])
    c.hline(cx - 2, cx + 2, y_base - 1, yel[4])
    c.px(cx - 1, y_base - 1, yel[5])
    c.vline(cx, y_base - 3, y_base - 2, yel[3])
    c.hline(cx - 2, cx + 2, y_base - 4, yel[5])     # wide brass wax drip pan
    c.px(cx + 2, y_base - 4, org[3])

    # Tall crimson ceremonial candle (홍초, y_base-10 .. y_base-5)
    c.rect(cx - 1, y_base - 10, cx + 1, y_base - 5, red[3])
    c.vline(cx - 1, y_base - 10, y_base - 5, red[4])  # lit left wax side
    c.vline(cx + 1, y_base - 9, y_base - 5, red[2])   # shaded right wax side
    c.hline(cx - 1, cx + 1, y_base - 10, red[5])      # warm glowing wax rim

    # Luminous candle flame (y_base-14 .. y_base-11)
    c.px(cx, y_base - 11, dw[0])                      # wick
    c.px(cx - 1, y_base - 11, wht[6])
    c.rect(cx - 1, y_base - 12, cx, y_base - 12, wht[6])
    c.px(cx + 1, y_base - 12, yel[5])
    c.hline(cx - 1, cx + 1, y_base - 13, yel[5])
    c.px(cx + 1, y_base - 13, org[4])
    c.px(cx, y_base - 14, org[4])


def make_sword_altar(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wood = R["wood"]
    kuro = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    steel = R["steel"]
    teal = R["teal"]
    blue = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    pink = R["pink"]
    fol = R["foliage"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=41..46)
    c.rect(4, 41, 45, 45, pave[0])
    c.hline(5, 44, 43, kuro[0])
    c.hline(5, 9, 46, pave[0])
    c.hline(39, 44, 46, pave[0])

    # 2) Ming Crimson & Darkwood Everted-Flange Offering Altar (공양 제단, y=17..45)
    # Rear legs glimpsed in 3/4 depth
    c.rect(9, 32, 11, 41, dw[1])
    c.rect(36, 32, 38, 41, dw[0])

    # Wide Visible 3/4 Altar Tabletop (x=3..44, y=18..29)
    c.hline(4, 43, 18, dw[0])
    c.rect(4, 19, 43, 29, dw[4])
    # Upturned Ming scroll wings (翘头 Qiaotou) at left (x=1..4) and right (x=43..46)
    c.rect(2, 16, 4, 20, dw[4])
    c.vline(1, 16, 19, dw[0])
    c.px(2, 16, wood[5])
    c.px(3, 17, yel[4])
    c.rect(43, 16, 45, 20, dw[3])
    c.vline(46, 16, 19, dw[0])
    c.px(44, 16, wood[4])
    c.px(44, 17, yel[3])

    # Crimson-lacquered recessed altar surface (x=6..41, y=20..28)
    c.rect(6, 20, 41, 28, red[2])
    c.hline(6, 41, 20, red[1])
    c.rect(7, 21, 40, 27, red[3])
    # Subtle lacquer luster & gold corner lines
    c.hline(8, 25, 21, aka[4])
    c.hline(6, 41, 29, wood[5])            # bright front tabletop bevel
    c.hline(4, 43, 30, dw[2])              # tabletop front lip
    c.hline(4, 43, 31, dw[0])              # apron shadow

    # Carved Darkwood Altar Legs & Openwork Side Panels (y=31..45)
    # Left front leg assembly (x=4..8)
    c.vline(4, 20, 45, dw[0])
    c.rect(5, 31, 7, 45, dw[3])
    c.vline(5, 31, 44, wood[4])
    c.vline(8, 32, 41, dw[2])
    c.hline(7, 10, 37, dw[3])              # 3/4 side stretcher
    c.px(6, 32, yel[4])                    # brass corner fitting
    c.px(6, 44, yel[4])                    # brass foot cuff

    # Right front leg assembly + 3/4 right cheek (x=39..44)
    c.rect(40, 31, 42, 45, dw[2])
    c.vline(40, 31, 44, dw[3])
    c.vline(43, 20, 44, dw[1])
    c.vline(44, 20, 43, dw[0])
    c.hline(37, 40, 37, dw[2])
    c.px(41, 32, yel[3])
    c.px(41, 44, yel[3])

    # Carved darkwood upper apron flanking the cloth (x=8..14 and x=33..39, y=32..34)
    c.rect(8, 32, 14, 33, dw[3])
    c.hline(9, 13, 33, yel[3])
    c.rect(33, 32, 39, 33, dw[2])
    c.hline(34, 38, 33, yel[3])

    # Hanging Embroidered Crimson & Gold Altar Frontal Cloth (전안보, x=15..32, y=30..42)
    c.rect(15, 30, 32, 40, red[3])
    c.hline(15, 32, 30, red[4])            # cloth folding over tabletop edge
    c.hline(15, 32, 31, red[1])            # crease shadow under edge
    # Gold brocade border
    c.vline(15, 30, 40, yel[4])
    c.vline(32, 30, 40, yel[3])
    c.hline(15, 32, 40, yel[4])
    # Golden tassels along bottom fringe (y=41..42)
    for tx in range(16, 32, 2):
        c.px(tx, 41, yel[5])
        c.px(tx, 42, org[3])
    # Geometric Golden Sect Lotus/Taiji Medallion in center (x=21..26, y=33..38, zero text!)
    c.rect(22, 33, 25, 38, yel[4])
    c.rect(21, 34, 26, 37, yel[4])
    c.rect(22, 34, 25, 37, yel[5])
    c.px(23, 35, red[3])
    c.px(24, 36, red[2])
    c.px(23, 36, wht[6])
    c.px(24, 35, dw[1])

    # 3) Golden Ancestral Spirit Tablet on Raised Lotus Pedestal (조사 패위, x=18..29, y=2..19)
    # Stepped Crimson & Rosewood Pedestal Base (y=15..20)
    c.rect(18, 17, 29, 20, dw[3])
    c.hline(18, 29, 17, wood[5])           # 3/4 pedestal top plane
    c.hline(19, 28, 16, red[3])            # carved red lotus cushion
    c.hline(19, 28, 15, yel[4])            # gilded lotus petals
    c.vline(29, 17, 20, dw[0])

    # Upright Round-Crested Gilded Spirit Tablet (x=20..27, y=2..14)
    c.hline(22, 25, 2, dw[0])
    c.hline(21, 26, 3, dw[0])
    c.vline(20, 4, 14, dw[0])
    c.vline(27, 4, 14, dw[0])              # 3/4 right tablet thickness edge
    c.vline(26, 4, 14, org[3])             # shaded gold right bevel
    # Gilded carved dragon-cloud outer frame
    c.rect(21, 4, 25, 14, yel[4])
    c.hline(22, 25, 3, yel[5])             # bright golden crown
    c.vline(21, 4, 14, yel[5])
    c.px(22, 4, wht[6])                    # gold leaf specular highlight
    # Recessed inner crimson-lacquer shrine face (x=22..24, y=5..13) with purely ornamental gold dots (zero ASCII!)
    c.rect(22, 5, 24, 13, red[1])
    for py in (6, 8, 10, 12):
        c.px(23, py, yel[5])

    # 4) Enshrined Horizontal Ancestral Master Sword on Stand (보검, x=11..36, y=20..26)
    # Twin-post carved darkwood sword stand (검가, x=19 and x=29)
    for sx in (19, 29):
        c.hline(sx - 1, sx + 1, 25, dw[0])
        c.vline(sx, 20, 25, dw[3])
        c.px(sx, 20, yel[4])               # brass cradle notch

    # Ornate Yellow/Teal Hilt on Left (x=11..17, y=20..24)
    c.vline(11, 21, 23, yel[5])            # gilded cloud pommel
    c.px(11, 22, wht[6])
    # Teal jade-silk cord wrapped grip (x=12..15, y=21..23)
    c.rect(12, 21, 15, 23, teal[3])
    for gx in (12, 14):
        c.px(gx, 21, teal[5])
        c.px(gx, 22, teal[4])
    c.hline(12, 15, 23, teal[1])
    # Flowing red & teal sword tassel from pommel (x=10..11, y=24..26)
    c.px(11, 24, yel[4])
    c.px(10, 25, red[4])
    c.px(11, 25, teal[4])
    c.px(10, 26, red[5])
    # Sculpted Gilded Dragon Crossguard (검격, x=16..17, y=19..24)
    c.rect(16, 20, 17, 24, yel[5])
    c.px(16, 19, yel[4])
    c.px(16, 24, org[4])
    c.px(17, 22, teal[4])                  # central jade cabochon in guard!

    # Gleaming Forged Steel Jian Blade (x=18..36, y=21..23) — cleanly separated from candles!
    c.hline(18, 34, 21, cwh[5])            # razor-bright upper bevel
    c.hline(20, 31, 21, wht[6])            # mirror steel glint
    c.hline(18, 35, 22, teal[4])           # spiritual jade-steel central fuller ridge
    c.hline(22, 29, 22, blue[4])
    c.hline(18, 34, 23, steel[3])          # shaded lower bevel
    c.px(35, 21, steel[5])
    c.px(36, 22, wht[6])                   # needle-sharp jian point!
    c.px(35, 23, steel[2])

    # 5) Twin Red Candles on Left & Right Wings of Altar (clean gap from sword!)
    _draw_altar_candle(c, R, cx=7, y_base=23)
    _draw_altar_candle(c, R, cx=40, y_base=23)

    # 6) Offering Fruit Bowls & Golden Libation Cup Along Front of Altar (y=25..29)
    # Left Blue-and-White Porcelain Bowl with Golden Tangerines/Pears (x=10..15, y=25..28)
    c.hline(11, 14, 28, blue[3])
    c.hline(10, 15, 27, wht[5])
    c.px(11, 27, blue[4])
    c.px(14, 27, blue[4])
    c.rect(11, 25, 14, 26, org[4])
    c.px(11, 25, yel[5])
    c.px(13, 25, org[5])
    c.px(12, 24, yel[5])
    c.px(13, 24, fol[4])                   # tiny green citrus leaf

    # Center Golden Libation Chalice / Mini Censer (x=22..25, y=26..28)
    c.hline(22, 25, 28, org[3])
    c.hline(22, 25, 27, yel[5])
    c.hline(23, 24, 26, teal[4])           # jade wine gleam inside cup

    # Right Porcelain Bowl with Longevity Peaches (선도 복숭아, x=32..37, y=25..28)
    c.hline(33, 36, 28, blue[3])
    c.hline(32, 37, 27, wht[5])
    c.px(33, 27, blue[4])
    c.px(36, 27, blue[4])
    c.rect(33, 25, 36, 26, red[4])
    c.px(33, 25, pink[5])
    c.px(35, 25, pink[4])
    c.px(34, 24, pink[5])
    c.px(35, 24, fol[4])                   # green peach leaf

    return c


# ==============================================================================
# 4. mu-in-herb-cabinet.png (48x48, 3x3 tiles)
#    Hundred-Herb Apothecary Drawer Cabinet (백초 약장)
# ==============================================================================
def make_herb_cabinet(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blue = R["blue"]
    teal = R["teal"]
    midori = R["midori"]
    fol = R["foliage"]
    straw = R["straw"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=42..46)
    c.rect(3, 42, 46, 46, pave[0])
    c.hline(4, 45, 44, kuro[0])

    # 2) 3/4 Top Ledge / Counter Plane (x=3..44, y=6..12) + Right Cheek Wall
    # Gallery rail along rear & left/right of top ledge
    c.hline(5, 43, 5, dw[0])
    c.hline(5, 42, 6, wood[5])             # raised back gallery rail
    # Visible 3/4 Cedar Top Counter Surface (y=7..11)
    c.rect(4, 7, 42, 10, cedar[4])
    c.hline(5, 38, 7, cedar[5])
    c.hline(5, 41, 8, cedar[4])
    c.hline(4, 41, 9, cedar[3])
    c.hline(3, 42, 10, cedar[5])           # bright front counter lip
    c.hline(3, 42, 11, wood[3])
    c.hline(4, 41, 12, dw[1])              # shadow under counter lip

    # 3/4 Right Side Cheek Wall (x=42..44, y=6..43)
    c.vline(42, 10, 43, wood[3])
    c.vline(43, 6, 43, wood[2])
    c.vline(44, 6, 42, dw[0])
    # Framed recessed side panels on right cheek
    c.vline(43, 14, 26, wood[1])
    c.vline(43, 29, 39, wood[1])

    # Left & Right Front Uprights (x=3..5 and x=41, y=10..44)
    c.vline(3, 10, 44, dw[0])
    c.vline(4, 7, 44, cedar[5])
    c.vline(5, 11, 43, wood[4])
    c.vline(41, 11, 43, wood[3])

    # 3) Apothecary Props on 3/4 Top Ledge (Porcelain Jars, Celadon Gourd, Brass Mortar)
    # (A) Tall Blue-and-White Porcelain Medicine Jar #1 (청화백자 약단지, x=7..12, y=2..9)
    c.hline(8, 11, 9, wood[2])             # contact shadow on ledge
    c.rect(7, 5, 12, 8, wht[5])
    c.vline(7, 5, 8, cwh[3])
    c.vline(8, 5, 8, wht[6])               # porcelain highlight
    c.vline(12, 5, 8, cwh[2])              # shaded right curve
    # Cobalt-blue floral band + blank cream diamond label
    c.hline(7, 12, 5, blue[3])
    c.hline(7, 12, 8, blue[4])
    c.rect(9, 6, 10, 7, crm[6])
    c.px(9, 6, blue[4])
    # Crimson cloth-tied stopper (약봉, y=2..4)
    c.hline(8, 11, 4, red[2])
    c.rect(8, 2, 11, 3, red[4])
    c.hline(9, 10, 2, red[5])

    # (B) Plump Porcelain Jar #2 (x=14..18, y=3..9)
    c.hline(15, 17, 9, wood[2])
    c.rect(14, 6, 18, 8, wht[5])
    c.vline(15, 6, 8, wht[6])
    c.vline(18, 6, 8, cwh[2])
    c.hline(14, 18, 7, blue[4])
    c.hline(15, 17, 5, cwh[4])
    c.hline(15, 17, 3, red[4])
    c.hline(15, 17, 4, yel[4])             # gold tie cord under red cap

    # (C) Celadon Pill Gourd Bottle (청자 호리병, x=21..25, y=2..9)
    c.hline(22, 24, 9, wood[2])
    c.rect(21, 6, 25, 8, teal[4])          # lower bulb
    c.vline(22, 6, 8, midori[6])           # celadon highlight
    c.vline(25, 6, 8, teal[2])
    c.hline(22, 24, 5, red[4])             # red silk waist cord
    c.rect(22, 3, 24, 4, teal[4])          # upper bulb
    c.px(22, 3, midori[6])
    c.px(23, 2, yel[5])                    # golden cork

    # (D) Gleaming Brass Mortar & Pestle (황동 약절구, x=28..35, y=2..9)
    c.hline(29, 33, 9, wood[2])
    # Tilted brass pestle sticking up-right with crisp dark-bronze shading (x=32..35, y=2..5)
    c.px(35, 2, yel[5])
    c.px(35, 3, org[3])
    c.px(34, 2, wht[6])
    c.px(34, 3, yel[5])
    c.px(34, 4, org[2])
    c.px(33, 4, yel[4])
    c.px(32, 5, yel[3])
    # Flared brass mortar body
    c.hline(28, 34, 5, yel[5])             # bright flared rim
    c.px(29, 5, wht[6])
    c.px(34, 5, org[3])
    c.rect(29, 6, 33, 8, yel[4])
    c.vline(29, 6, 8, yel[5])
    c.vline(33, 6, 8, org[3])
    c.hline(29, 33, 8, org[2])

    # (E) Dried Medicinal Herb Bundle on Cloth Mat (약초 묶음, x=36..40, y=6..9)
    c.rect(36, 8, 40, 9, crm[5])
    c.hline(36, 39, 7, fol[4])
    c.px(37, 6, fol[5])
    c.px(39, 6, straw[4])
    c.px(38, 7, red[4])                    # goji berry / red cord accent

    # 4) Classic 6x5 Grid of Labeled Apothecary Drawers (백초 서랍 30칸, x=6..40, y=13..37)
    # Dark interior frame behind all 30 drawers
    c.rect(6, 13, 40, 37, dw[1])

    # 6 columns (width 5px each: x=6..10, 12..16, 18..22, 24..28, 30..34, 36..40)
    # 5 rows    (height 4px each: y=13..16, 18..21, 23..26, 28..31, 33..36)
    col_xs = [6, 12, 18, 24, 30, 36]
    row_ys = [13, 18, 23, 28, 33]

    # Grid frame stiles & rails in warm wood[2] / dw[2]
    for vx in (11, 17, 23, 29, 35):
        c.vline(vx, 13, 37, dw[2])
    for hy in (17, 22, 27, 32, 37):
        c.hline(6, 40, hy, dw[2])

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            # Subtle natural wood tone variation across cedar drawers
            is_warm = (r_idx + c_idx) % 3 == 0
            face_top = cedar[5] if not is_warm else cedar[4]
            face_mid = cedar[3] if not is_warm else wood[5]
            face_bot = wood[3] if not is_warm else wood[2]

            # Special detail: Row 2, Col 3 (cx=24, ry=23) slightlyajar by 1px revealing green herbs!
            if r_idx == 2 and c_idx == 3:
                c.hline(cx, cx + 4, ry, dw[0])       # open dark drawer slot
                c.px(cx + 1, ry, fol[4])             # green herb peek
                c.px(cx + 3, ry, straw[4])           # ginseng root peek
                c.hline(cx, cx + 4, ry + 1, cedar[5])  # 3/4 protruding top edge
                c.rect(cx, ry + 2, cx + 4, ry + 3, face_mid)
                c.hline(cx + 3, cx + 4, ry + 2, wht[6])  # tiny white paper tag
                c.px(cx + 2, ry + 3, yel[5])             # gleaming brass pull
                c.px(cx + 1, ry + 3, yel[3])
                continue

            c.hline(cx, cx + 4, ry, face_top)
            c.rect(cx, ry + 1, cx + 4, ry + 2, face_mid)
            c.hline(cx, cx + 4, ry + 3, face_bot)

            # Crisp tiny white paper label tag (2x1 solid white/cream, zero text!)
            c.px(cx + 3, ry + 1, wht[6])
            c.px(cx + 4, ry + 1, crm[5])

            # Gleaming yellow brass pull knob + tiny shadow
            c.px(cx + 2, ry + 2, yel[5])
            c.px(cx + 1, ry + 2, yel[3])
            c.px(cx + 2, ry + 3, dw[1])

    # 5) Lower Root-Storage Cupboard Base & Bracket Feet (y=38..44)
    c.hline(5, 41, 38, cedar[5])           # protruding lower waist molding
    # Twin horizontal bulk-herb bottom drawers / doors (x=6..22 and x=24..40, y=39..42)
    c.rect(6, 39, 22, 41, wood[4])
    c.hline(6, 22, 41, wood[2])
    c.hline(13, 15, 40, yel[5])            # brass ring pull
    c.px(11, 39, wht[6])                   # white paper tag
    c.px(12, 39, crm[5])

    c.vline(23, 39, 42, dw[1])

    c.rect(24, 39, 40, 41, wood[4])
    c.hline(24, 40, 41, wood[2])
    c.hline(31, 33, 40, yel[5])            # brass ring pull
    c.px(29, 39, wht[6])
    c.px(30, 39, crm[5])

    # Brass corner reinforcement brackets & sturdy feet (y=42..44)
    c.hline(4, 41, 42, dw[2])
    c.px(5, 42, yel[4])
    c.px(40, 42, yel[4])
    c.rect(4, 43, 9, 44, dw[3])
    c.rect(36, 43, 41, 44, dw[2])
    c.rect(10, 43, 35, 44, kuro[0])

    return c


# ==============================================================================
# 5. mu-in-guqin-table.png (48x32, 3x2 tiles)
#    Seven-String Guqin Zither & Incense Table (칠현금 거문고 탁자)
# ==============================================================================
def make_guqin_table(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    teal = R["teal"]
    midori = R["midori"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    straw = R["straw"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=25..30)
    c.rect(4, 25, 44, 28, pave[0])
    c.hline(5, 43, 27, kuro[0])
    c.hline(4, 8, 29, kuro[0])
    c.hline(40, 44, 29, kuro[0])
    c.hline(4, 8, 30, pave[0])
    c.hline(40, 44, 30, pave[0])

    # 2) Refined Ming-Style Darkwood Narrow Zither Table (금탁, x=3..44, y=6..29)
    # Rear legs visible in 3/4 depth (x=8..9 and x=38..39, y=19..26)
    c.rect(8, 19, 9, 26, dw[1])
    c.rect(38, 19, 39, 26, dw[0])

    # Visible 3/4 Rosewood Tabletop Surface (x=3..44, y=6..16)
    c.hline(5, 42, 6, dw[0])
    c.px(4, 7, dw[0])
    c.px(43, 7, dw[0])
    c.vline(3, 8, 17, dw[0])
    c.vline(44, 8, 17, dw[0])

    # Outer mitered rosewood frame + warm polished floating center panel
    c.rect(4, 7, 43, 16, dw[4])
    c.hline(5, 38, 7, wood[5])             # lit rear-left mitered rail
    c.vline(4, 8, 15, wood[4])             # lit left rail
    c.vline(43, 8, 16, dw[2])              # shaded right rail
    c.rect(6, 8, 41, 15, dw[3])            # recessed resonant sound-chamber panel
    # Subtle rosewood grain streaks on tabletop
    c.hline(8, 20, 9, dw[4])
    c.hline(26, 39, 14, dw[4])
    c.hline(4, 43, 16, wood[5])            # bright front tabletop bevel

    # Recessed Ming Waist (束腰) & Carved Openwork Apron (y=17..20)
    c.hline(4, 43, 17, dw[1])
    c.hline(5, 42, 18, dw[0])              # recessed waist shadow
    c.rect(4, 19, 43, 20, dw[3])
    c.hline(7, 40, 19, wood[3])
    # Brass corner ruyi cloud plates
    c.px(6, 19, yel[4])
    c.px(41, 19, yel[3])
    c.hline(22, 25, 19, yel[4])

    # Slender Ming Horse-Hoof Legs (馬蹄足) & Side Lattice Stretchers (y=19..29)
    # Front-left leg (x=4..6, y=19..29)
    c.vline(4, 19, 29, dw[0])
    c.vline(5, 19, 28, wood[4])
    c.vline(6, 20, 28, dw[2])
    c.hline(5, 6, 29, dw[3])               # inward-turned horse-hoof foot
    c.hline(6, 8, 23, dw[3])               # 3/4 left side stretcher

    # Front-right leg (x=41..43, y=19..29)
    c.vline(41, 20, 28, dw[3])
    c.vline(42, 19, 28, dw[2])
    c.vline(43, 19, 29, dw[0])
    c.hline(41, 42, 29, dw[2])
    c.hline(39, 41, 23, dw[2])             # 3/4 right side stretcher

    # Carved cloud spandrels under apron corners
    c.px(7, 21, dw[3])
    c.px(8, 21, dw[2])
    c.px(40, 21, dw[2])
    c.px(39, 21, dw[1])

    # 3) Lacquered Seven-String Guqin Zither (칠현금, x=7..33, y=8..15)
    # Authentic Guqin silhouette: wider rounded head/shoulder on right (x=24..33, y=8..14),
    # graceful Phoenix-Waist narrowing (x=14..17), tapered tail on left (x=7..13, y=9..13)
    # Contact shadow of guqin on tabletop
    c.hline(8, 33, 15, dw[1])

    for x in range(7, 34):
        if x <= 11:
            yt, yb = 9, 13                 # tapered tail (焦尾)
        elif 14 <= x <= 17:
            yt, yb = 9, 13                 # classical waist indentation (鳳腰)
        else:
            yt, yb = 8, 14                 # broad resonant shoulder & head (額/肩)

        for y in range(yt, yb + 1):
            if y == yb:
                col = kuro[0]              # 3/4 front vertical thickness of lacquered body
            elif y == yt:
                col = kuro[3] if x < 28 else cha[3]  # warm lacquer top edge sheen
            else:
                # Deep lustrous kuro + warm cha paulownia-lacquer undertone
                col = kuro[1] if (x + y) % 3 != 0 else cha[2]
            c.px(x, y, col)

    # Rounded end caps
    c.vline(7, 10, 12, kuro[2])
    c.vline(33, 9, 13, dw[2])

    # Rosewood Forehead Bridge (岳山, x=31, y=8..13) & Dragon Gum Tail Nut (龍齦, x=8, y=9..12)
    c.vline(31, 8, 13, wood[5])
    c.vline(32, 9, 13, cha[4])
    c.vline(8, 9, 12, wood[4])

    # Hanging Crimson Tuning Tassels (軫穗) draping over front-right edge (x=31..33, y=14..18)
    c.px(31, 14, yel[4])
    c.px(32, 15, red[4])
    c.px(32, 16, red[5])
    c.px(31, 17, red[3])
    c.px(33, 17, red[4])

    # Crisp White Jade Hui Position Studs (휘 represented cleanly along upper edge y=8..9)
    for hx in (10, 13, 16, 19, 22, 25, 28, 30):
        hy = 9 if hx <= 17 else 8
        c.px(hx, hy, wht[6])

    # Longitudinal Silk Strings Spanning Horizontally Across Dark Lacquer Soundboard (x=9..30)
    c.hline(9, 30, 10, straw[4])           # upper string group highlight
    c.hline(9, 30, 11, kuro[1])            # deep lacquer soundboard between strings
    c.hline(12, 26, 11, cha[2])            # subtle warm wood-lacquer sheen
    c.hline(9, 30, 12, crm[4])             # middle/lower taut silk string course
    for sx in range(18, 31):
        c.px(sx, 13, straw[3] if sx % 4 != 0 else crm[5])  # bass 7th string along lower shoulder

    # 4) Tiny Teal Celadon Incense Burner on Right End (청자 향로, x=36..41, y=3..14)
    # Small darkwood round stand on tabletop
    c.hline(36, 41, 14, dw[1])
    c.hline(37, 40, 13, wood[4])
    # Plump three-legged teal celadon censer (y=9..12)
    c.rect(36, 10, 41, 12, teal[4])
    c.hline(37, 40, 10, midori[6])         # lustrous pale jade-celadon highlight
    c.px(37, 11, wht[6])                   # porcelain glaze glint
    c.vline(41, 10, 12, teal[2])           # shaded right belly
    c.px(37, 13, teal[3])                  # tiny tripod foot
    c.px(40, 13, teal[2])
    # Pierced brass/silver lid (y=9)
    c.hline(37, 40, 9, yel[5])
    c.px(38, 8, yel[4])
    # Serene vertical ribbon of pale incense smoke rising above table (y=3..7)
    c.px(39, 7, wht[5])
    c.px(38, 6, cwh[5])
    c.px(39, 5, wht[6])
    c.px(40, 4, cwh[4])
    c.px(39, 3, cwh[3])

    return c


# ==============================================================================
# 6. mu-in-scholar-desk.png (48x32, 3x2 tiles)
#    Sect Strategist's Four-Treasures Calligraphy Desk (문방사우 서안)
# ==============================================================================
def make_scholar_desk(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    straw = R["straw"]
    wht = R["white"]
    crm = R["cream"]
    pave = R["pavement"]

    # 1) Grounded Opaque Floor Contact Shadow (y=25..30)
    c.rect(3, 25, 45, 29, pave[0])
    c.hline(4, 44, 27, kuro[0])
    c.hline(4, 14, 30, pave[0])
    c.hline(33, 44, 30, pave[0])

    # 2) Wide Warm Wood & Cedar Master Writing Desk in 3/4 View (x=3..44, y=6..29)
    # Deep Visible 3/4 Desktop Surface (x=3..44, y=6..18)
    c.hline(5, 42, 6, dw[0])
    c.px(4, 7, dw[0])
    c.px(43, 7, dw[0])
    c.vline(3, 8, 19, dw[0])
    c.vline(44, 8, 28, dw[0])

    # Mitered outer wood frame + warm honey-cedar writing panel
    c.rect(4, 7, 43, 17, wood[5])
    c.hline(5, 39, 7, cedar[6])            # bright rear-left wood bevel
    c.vline(4, 8, 16, cedar[5])            # lit left frame rail
    c.vline(43, 8, 17, wood[3])            # shaded right frame rail
    c.rect(6, 8, 41, 16, cedar[4])         # recessed warm cedar desktop board
    # Subtle woodgrain highlights across desktop
    c.hline(7, 18, 9, cedar[5])
    c.hline(25, 40, 15, cedar[3])
    # Crisp front desktop nosing & thickness (y=17..19)
    c.hline(4, 43, 17, cedar[5])
    c.hline(4, 43, 18, wood[3])
    c.hline(4, 43, 19, dw[1])

    # 3/4 Right Side Cheek Wall (x=42..43, y=18..28)
    c.vline(42, 19, 28, wood[3])
    c.vline(43, 18, 28, wood[2])

    # Twin Drawer Pedestals & Central Kneehole With Footrest Stretcher (y=20..29)
    # Left Drawer Pedestal (x=4..14, y=20..29)
    c.vline(4, 19, 29, dw[0])
    c.rect(5, 20, 13, 28, wood[4])
    c.vline(5, 20, 28, cedar[5])
    c.vline(14, 20, 29, dw[1])
    # Two stacked left drawers
    c.rect(6, 20, 12, 23, cedar[4])
    c.hline(6, 12, 23, wood[2])
    c.hline(8, 10, 21, yel[5])             # upper brass pull
    c.rect(6, 24, 12, 27, cedar[3])
    c.hline(6, 12, 27, wood[2])
    c.hline(8, 10, 25, yel[5])             # lower brass pull
    c.hline(5, 7, 29, dw[3])               # left foot
    c.hline(12, 14, 29, dw[2])

    # Right Drawer Pedestal (x=33..42, y=20..29)
    c.vline(33, 20, 29, dw[1])
    c.rect(34, 20, 41, 28, wood[4])
    c.rect(35, 20, 40, 23, cedar[4])
    c.hline(35, 40, 23, wood[2])
    c.hline(37, 38, 21, yel[5])            # upper brass pull
    c.rect(35, 24, 40, 27, cedar[3])
    c.hline(35, 40, 27, wood[2])
    c.hline(37, 38, 25, yel[5])            # lower brass pull
    c.hline(33, 35, 29, dw[2])
    c.hline(40, 42, 29, dw[2])

    # Central Kneehole Carved Apron & Low Footrest Stretcher (x=15..32)
    c.hline(15, 32, 20, wood[4])
    c.hline(21, 26, 20, yel[4])            # brass central apron inlay
    c.px(15, 21, wood[3])
    c.px(16, 21, wood[2])
    c.px(32, 21, wood[3])
    c.px(31, 21, wood[2])
    # Footrest bar in 3/4 depth inside kneehole (y=25..26)
    c.hline(15, 32, 25, cedar[3])
    c.hline(15, 32, 26, dw[2])

    # 3) Four Treasures of the Study & Manuals on Desktop (문방사우)
    # (A) Stacked Thread-Stitched Strategy Manuals on Left (x=6..13, y=5..15)
    # Bottom book (angled slightly in 3/4)
    c.rect(6, 11, 13, 15, navy[3])
    c.hline(6, 13, 14, wht[6])             # crisp white fore-edge pages
    c.hline(6, 13, 15, crm[4])
    c.vline(6, 11, 14, navy[4])
    # Top book
    c.rect(7, 8, 13, 12, blue[3])
    c.hline(7, 12, 8, blue[4])             # 3/4 blue cover
    c.vline(8, 9, 10, crm[6])              # blank cream title slip (zero text!)
    c.px(12, 9, wht[6])                    # spine stitch dot
    c.px(12, 11, wht[6])
    c.hline(7, 13, 12, wht[6])             # white page edges
    # Rolled yellow silk scroll perched atop the stack (x=7..12, y=6..7)
    c.rect(7, 6, 12, 7, yel[4])
    c.hline(8, 11, 6, yel[5])
    c.px(7, 6, wht[6])
    c.px(10, 6, red[4])                    # crimson tie cord

    # (B) Unrolled White Xuan Paper Scroll in Center (화선지 두루마리, x=15..30, y=8..16)
    c.hline(15, 30, 16, wood[3])           # subtle sheet shadow on cedar
    # Left & right rolled paper scroll cylinders
    c.vline(15, 8, 15, wht[5])
    c.vline(16, 8, 15, crm[5])
    c.px(15, 7, red[3])                    # roller dowel tip
    c.px(15, 16, red[3])
    c.vline(29, 8, 15, crm[5])
    c.vline(30, 8, 15, wht[4])
    c.px(30, 7, red[3])
    c.px(30, 16, red[3])

    # Bright flat Xuan paper field (x=17..28, y=9..15)
    c.rect(17, 9, 28, 15, wht[6])
    c.hline(17, 28, 15, crm[6])
    # Jade & brass paperweight bar at top of paper (진지, x=20..25, y=8)
    c.hline(20, 25, 8, teal[4])
    c.px(21, 8, teal[5])
    c.px(23, 8, yel[5])                    # brass knob on paperweight

    # Abstract flowing ink brush rhythm dots (strictly non-character pixel art!)
    for ix, iy, ic in (
        (26, 10, kuro[1]), (26, 11, kuro[3]), (26, 13, kuro[2]),
        (24, 10, kuro[2]), (24, 12, kuro[1]), (24, 13, kuro[3]),
        (22, 11, kuro[2]), (22, 12, kuro[4]),
        (20, 10, kuro[3]), (20, 11, kuro[1]),
    ):
        c.px(ix, iy, ic)
    # Tiny 2x2 vermilion seal stamp impression at bottom-left of scroll (x=18..19, y=13..14)
    c.rect(18, 13, 19, 14, red[4])
    c.px(18, 13, red[3])

    # (C) Upright Rosewood Brush Rack with 3 Hanging Brushes (필가, x=30..40, y=2..9)
    c.hline(30, 32, 9, dw[2])              # left foot on rear-right of desk
    c.hline(38, 40, 9, dw[2])              # right foot on rear-right of desk
    c.vline(31, 3, 9, dw[3])               # slender left rack post
    c.vline(39, 3, 9, dw[2])               # slender right rack post
    c.hline(30, 40, 3, wood[4])            # carved top crossbar
    c.px(30, 2, dw[3])                     # upturned left finial
    c.px(40, 2, dw[2])                     # upturned right finial
    c.px(35, 2, yel[5])                    # golden central finial
    # 3 hanging calligraphy brushes (붓) cleanly spaced at x=33, 35, 37
    for bx, tip_col in ((33, kuro[1]), (35, wht[6]), (37, kuro[2])):
        c.px(bx, 3, yel[4])                # brass hanging loop
        c.vline(bx, 4, 6, straw[4])        # bamboo brush shaft
        c.px(bx, 7, wht[5])                # goat-hair tuft upper
        c.px(bx, 8, tip_col)               # ink-dipped / white brush tip!

    # (D) Carved Kuro Duan Inkstone & Inkstick (벼루와 먹, x=32..36, y=11..15)
    c.rect(32, 11, 36, 15, kuro[2])
    c.hline(32, 36, 11, kuro[3])           # 3/4 stone bevel
    c.hline(32, 36, 15, kuro[0])           # stone front shadow
    c.rect(33, 12, 35, 14, kuro[0])        # wet black ink well
    c.px(33, 12, kuro[4])                  # liquid ink specular glint
    # Slanted gilt-topped inkstick resting across corner (먹, x=35..36, y=10..12)
    c.px(35, 12, kuro[1])
    c.px(36, 11, kuro[2])
    c.px(36, 10, yel[5])                   # gold-leaf top of inkstick

    # (E) Round Red Seal-Paste Box & Jade Chop (인주함과 옥도장, x=38..41, y=11..16)
    # Tiny upright carved jade chop (x=39..40, y=10..12)
    c.rect(39, 11, 40, 12, teal[4])
    c.px(39, 10, teal[5])                  # carved lion finial on chop
    # Plump round crimson/porcelain seal-paste box (인주함, x=38..41, y=13..15)
    c.rect(38, 13, 41, 15, red[4])
    c.hline(39, 40, 13, red[5])            # bright domed lid
    c.px(38, 14, wht[5])                   # porcelain rim accent
    c.px(41, 14, red[2])
    c.hline(38, 41, 15, red[2])

    return c


# ==============================================================================
# Batch Entrypoint & Strict Verification
# ==============================================================================
def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)

    jobs = [
        ("mu-in-sect-throne.png", make_sect_throne),
        ("mu-in-scroll-shelf.png", make_scroll_shelf),
        ("mu-in-sword-altar.png", make_sword_altar),
        ("mu-in-herb-cabinet.png", make_herb_cabinet),
        ("mu-in-guqin-table.png", make_guqin_table),
        ("mu-in-scholar-desk.png", make_scholar_desk),
    ]

    all_ok = True
    for filename, builder in jobs:
        out_path = _stage_dir / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:26s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256[:16]} | {status}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        return 1
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
