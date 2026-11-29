#!/usr/bin/env python3
"""OGv2 Murim Wuxia Worker MU-08: Indoor RoomSpec Floors, Walls & Carved Screens (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/murim-ogv2-bundle/pieces/

Targets (powering murimWuxiaRoomSpec.json):
  1. mu-in-floor-wood.png    (32x32) - Polished Jianghu Inn & Dojo Hardwood Plank Floor (객잔 마룻바닥)
  2. mu-in-floor-stone.png   (32x32) - Sect Grand Hall Polished Bluestone Floor (대전 청석 타일바닥)
  3. mu-in-floor-carpet.png  (32x32) - Imperial Crimson & Gold Cloud Carpet (홍단 금문 융단)
  4. mu-in-wall-inn.png      (16x32) - Jianghu Inn & Townhouse Interior Wall (객잔 격자 백회벽)
  5. mu-in-wall-sect.png     (16x32) - Righteous Sect Grand Hall Vermilion-Timber Wall (문파 주칠 기둥벽)
  6. mu-in-screen-dragon.png (48x32) - Six-Fold Cloud & Mountain Folding Screen (산수 운룡 병풍)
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
# 1. mu-in-floor-wood.png (32x32, 2x2 seamless 16px-repeatable opaque floor)
#    Polished Jianghu Inn & Dojo Hardwood Plank Floor (객잔 마룻바닥)
# ==============================================================================
def make_floor_wood(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    ced = R["cedar"]
    fw = R["floorwood"]
    wood = R["wood"]

    # 4 horizontal plank courses (8px tall each -> 2 wide floorboards per 16px tile).
    # Butt-joint x positions are spaced by 16px so both 16px and 32px repeats
    # align seamlessly without seams landing on tile edges (0, 15, 16, 31).
    joints_by_course = [
        (5, 21),   # Course 0: y = 0..7
        (13, 29),  # Course 1: y = 8..15
        (9, 25),   # Course 2: y = 16..23
        (3, 19),   # Course 3: y = 24..31
    ]

    for course in range(4):
        y0 = course * 8
        j1, j2 = joints_by_course[course]

        for ry in range(8):
            y = y0 + ry
            for x in range(32):
                in_second_plank = j1 < x <= j2
                warm_plank = (course + (1 if in_second_plank else 0)) % 2 == 0

                if ry == 7:
                    # Soft, calm horizontal plank joint line (low contrast)
                    col = ced[3] if ((x + course * 3) % 4 == 0) else wood[5]
                    if (x + course) % 7 == 0:
                        col = ced[2]
                elif ry == 0:
                    # Smooth planed upper plank edge (subtle sheen, never boxy)
                    col = ced[5] if (warm_plank and ((x + course * 5) % 5 in (1, 2))) else ced[4]
                else:
                    # Flat polished cedar/floorwood body with subtle longitudinal grain
                    if warm_plank:
                        col = fw[4] if (ry in (2, 3, 4) and ((x + course * 3) % 7 < 3)) else ced[4]
                    else:
                        col = wood[6] if (ry in (3, 4, 5) and ((x + course * 5) % 6 < 3)) else ced[4]

                    grain_wave = (x + ry * 7 + course * 9) % 16
                    if grain_wave in (2, 3, 4) and ry in (2, 5):
                        col = ced[3] if warm_plank else wood[5]
                    elif grain_wave in (10, 11) and ry in (1, 3):
                        col = ced[5]

                c.px(x, y, col)

        # Clean, flat-planed vertical butt joints + tiny subtle wooden peg hints
        for jx in (j1, j2):
            for ry in range(0, 7):
                c.px(jx, y0 + ry, ced[2] if ry in (2, 3, 4) else wood[5])
            c.px((jx + 1) % 32, y0 + 2, ced[5])
            c.px((jx + 1) % 32, y0 + 3, ced[5])
            c.px((jx - 2) % 32, y0 + 2, ced[3])
            c.px((jx + 2) % 32, y0 + 5, ced[3])

    return c


# ==============================================================================
# 2. mu-in-floor-stone.png (32x32, 2x2 seamless 16px-repeatable opaque floor)
#    Sect Grand Hall Polished Bluestone Floor (대전 청석 타일바닥)
# ==============================================================================
def make_floor_stone(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    pave = R["pavement"]
    flag = R["flagstone"]
    kaw = R["kawara"]

    # Four 16x16 square bluestone slabs (each 16x16 seamlessly repeatable,
    # with subtle per-slab polish & mineral variation across the 32x32 2x2).
    for ty in range(2):
        for tx in range(2):
            ox = tx * 16
            oy = ty * 16
            variant = tx + ty * 2

            for ly in range(16):
                for lx in range(16):
                    x = ox + lx
                    y = oy + ly

                    # Continuous smooth mortar groove on right (lx=15) and bottom (ly=15)
                    if lx == 15 and ly == 15:
                        col = pave[1]
                    elif lx == 15 or ly == 15:
                        col = pave[2]
                    # Continuous top & left polished bluestone chamfer
                    elif ly == 0 and lx == 0:
                        col = pave[6] if (variant % 2 == 0) else kaw[6]
                    elif ly == 0:
                        col = pave[5] if lx < 12 else kaw[5]
                    elif lx == 0:
                        col = kaw[6] if ly < 11 else pave[5]
                    # Continuous bottom & right subtle shadow chamfer
                    elif ly == 14 or lx == 14:
                        col = pave[3]
                    else:
                        # Serene polished bluestone face (lx=1..13, ly=1..13)
                        if (lx + ly * 2 + variant) % 5 in (0, 1):
                            col = kaw[5]
                        else:
                            col = pave[4]

                        # Gentle upper-left polished sheen cluster
                        if 2 <= lx <= 7 and 2 <= ly <= 6 and (lx + ly) in (6, 7, 8):
                            col = kaw[6] if (variant in (1, 2)) else pave[5]

                        # Subtle incised inner corner marks of grand-hall square flagstones
                        if (lx in (2, 12) and ly in (2, 12)):
                            col = pave[3] if (lx == 12 or ly == 12) else kaw[6]

                    c.px(x, y, col)

            # 2-3 subtle low-contrast natural mineral flecks per slab
            if variant == 0:
                c.px(ox + 9, oy + 10, pave[3])
                c.px(ox + 10, oy + 10, flag[3])
                c.px(ox + 5, oy + 8, kaw[5])
            elif variant == 1:
                c.px(ox + 4, oy + 10, pave[3])
                c.px(ox + 10, oy + 6, flag[3])
            elif variant == 2:
                c.px(ox + 8, oy + 5, flag[3])
                c.px(ox + 6, oy + 11, pave[3])
            else:
                c.px(ox + 10, oy + 9, pave[3])
                c.px(ox + 5, oy + 4, kaw[6])
                c.px(ox + 7, oy + 11, flag[3])

    return c


# ==============================================================================
# 3. mu-in-floor-carpet.png (32x32, 2x2 seamless 16px-repeatable opaque floor)
#    Imperial Crimson & Gold Cloud Carpet (홍단 금문 융단)
# ==============================================================================
def make_floor_carpet(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]

    # Step 1: Woven crimson wool-silk base across all 32x32 pixels
    for y in range(32):
        for x in range(32):
            twill = (x + y) % 2 == 0
            c.px(x, y, red[2] if twill else aka[3])

    # Step 2: 16px-repeatable geometric fretwork border + alternating medallions
    for ty in range(2):
        for tx in range(2):
            ox = tx * 16
            oy = ty * 16
            primary = (tx + ty) % 2 == 0

            # Outer 2px perimeter of each 16x16 cell forms a seamless 4px interlocking
            # golden cloud-fretwork lattice across every 16px & 32px boundary
            for i in range(16):
                c.px(ox + i, oy + 0, red[1])
                c.px(ox + i, oy + 15, red[1])
                c.px(ox + 0, oy + i, red[1])
                c.px(ox + 15, oy + i, red[1])

                fret_gold = i in (1, 2, 5, 6, 9, 10, 13, 14)
                fret_col = yel[2] if (i in (2, 13)) else org[2]
                c.px(ox + i, oy + 1, fret_col if fret_gold else red[1])
                c.px(ox + i, oy + 14, fret_col if fret_gold else red[1])
                c.px(ox + 1, oy + i, fret_col if fret_gold else red[1])
                c.px(ox + 14, oy + i, fret_col if fret_gold else red[1])

                if i in (7, 8):
                    c.px(ox + i, oy + 0, org[2])
                    c.px(ox + i, oy + 15, org[2])
                    c.px(ox + 0, oy + i, org[2])
                    c.px(ox + 15, oy + i, org[2])

            # Balanced antique-gold 4-way corner knot across (0..1, 0..1) / (14..15, 14..15)
            for cx, cy in ((0, 0), (15, 0), (0, 15), (15, 15)):
                c.px(ox + cx, oy + cy, org[2])
            for cx, cy in ((1, 1), (14, 1), (1, 14), (14, 14)):
                c.px(ox + cx, oy + cy, yel[2])

            # Subtle corner cloud sprigs inside field (3,3 / 12,3 / 3,12 / 12,12)
            for sx, sy in ((3, 3), (12, 3), (3, 12), (12, 12)):
                c.px(ox + sx, oy + sy, aka[4])

            # Center symmetric medallion around (7.5, 7.5)
            if primary:
                for dx in range(5, 11):
                    c.px(ox + dx, oy + 4, red[1])
                    c.px(ox + dx, oy + 11, red[1])
                    c.px(ox + 4, oy + dx, red[1])
                    c.px(ox + 11, oy + dx, red[1])
                for k in (7, 8):
                    c.px(ox + k, oy + 4, org[2])
                    c.px(ox + k, oy + 11, org[2])
                    c.px(ox + 4, oy + k, org[2])
                    c.px(ox + 11, oy + k, org[2])
                    c.px(ox + k, oy + 5, yel[2])
                    c.px(ox + k, oy + 10, yel[2])
                    c.px(ox + 5, oy + k, yel[2])
                    c.px(ox + 10, oy + k, yel[2])
                for px_x, px_y in ((5, 5), (10, 5), (5, 10), (10, 10)):
                    c.px(ox + px_x, oy + px_y, org[2])
                c.rect(ox + 6, oy + 6, ox + 9, oy + 9, yel[2])
                for px_x, px_y in ((6, 7), (6, 8), (9, 7), (9, 8), (7, 6), (8, 6), (7, 9), (8, 9)):
                    c.px(ox + px_x, oy + px_y, yel[3])
                c.rect(ox + 7, oy + 7, ox + 8, oy + 8, red[3])
            else:
                for k in (7, 8):
                    c.px(ox + k, oy + 5, org[2])
                    c.px(ox + k, oy + 10, org[2])
                    c.px(ox + 5, oy + k, org[2])
                    c.px(ox + 10, oy + k, org[2])
                for px_x, px_y in ((6, 6), (9, 6), (6, 9), (9, 9)):
                    c.px(ox + px_x, oy + px_y, red[1])
                for px_x, px_y in ((6, 7), (6, 8), (9, 7), (9, 8), (7, 6), (8, 6), (7, 9), (8, 9)):
                    c.px(ox + px_x, oy + px_y, yel[2])
                c.rect(ox + 7, oy + 7, ox + 8, oy + 8, yel[3])

    return c


# ==============================================================================
# 4. mu-in-wall-inn.png (16x32, 1x2 horizontally repeatable north interior wall)
#    Jianghu Inn & Townhouse Interior Wall (객잔 격자 백회벽)
# ==============================================================================
def make_wall_inn(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    wht = R["white"]

    # 1) Top cornice beam in darkwood (y = 0..4)
    c.hline(0, 15, 0, dw[0])
    c.hline(0, 15, 1, dw[3])
    c.hline(2, 13, 1, dw[4])
    c.hline(0, 15, 2, dw[5])
    # Subtle timber peg / rafter bracket rhythm at seam
    c.px(0, 2, wood[5])
    c.px(15, 2, dw[3])
    c.hline(0, 15, 3, dw[2])
    c.hline(0, 15, 4, crm[2])  # Cornice cast shadow onto lime plaster

    # 2) Upper cream/white lime plaster band (y = 5..18)
    for y in range(5, 19):
        for x in range(16):
            if y <= 7:
                col = wht[6] if ((x + y) % 4 != 0) else crm[6]
            elif y <= 14:
                col = crm[6] if ((x + y * 3) % 5 == 0) else wht[5]
            else:
                col = crm[5] if ((x + y) % 3 != 0) else wht[4]
            c.px(x, y, col)

    # Subtle vertical timber post accent / plaster reveal at x=0, 15? Keep clean bright
    # lime-plaster piers (x=0..1 and x=14..15 = 4px whitewashed wall pier) with subtle shadow
    c.vline(14, 8, 16, crm[4])  # Soft right-side frame cast shadow on plaster

    # Traditional Chinese wooden lattice window panel (x = 2..13, y = 7..16 -> 12x10)
    # Outer darkwood / wood casing
    c.hline(2, 13, 7, dw[3])    # Top window lintel
    c.vline(2, 7, 16, dw[3])    # Left window jamb
    c.vline(13, 7, 16, dw[2])   # Right window jamb
    c.hline(2, 13, 16, wood[5]) # Lit wooden window sill
    c.hline(2, 14, 17, crm[3])  # Sill shadow on lime plaster

    # Backlit warm mulberry-paper interior (x = 3..12, y = 8..15 -> 10x8)
    for y in range(8, 16):
        for x in range(3, 13):
            if y <= 10:
                paper = wht[6]
            elif y <= 13:
                paper = crm[6]
            else:
                paper = crm[5]
            c.px(x, y, paper)
    # Subtle top-inner shadow under top window frame
    c.hline(3, 12, 8, crm[5])

    # Crisp symmetrical Chinese 9-grid / step-fret muntin lattice (2-1-4-1-2 x 2-1-2-1-2)
    c.vline(5, 8, 15, wood[4])
    c.vline(10, 8, 15, wood[4])
    c.hline(3, 12, 10, wood[4])
    c.hline(3, 12, 13, wood[4])
    # Traditional Chinese inner lattice corner brackets inside center pane
    for ix, iy in ((5, 10), (10, 10), (5, 13), (10, 13)):
        c.px(ix, iy, ced[3])
    c.px(6, 10, dw[4])
    c.px(9, 10, dw[4])
    c.px(6, 13, dw[4])
    c.px(9, 13, dw[4])

    # 3) Lower wood/cedar wainscot dado & baseboard (y = 19..31)
    c.hline(0, 15, 19, ced[5])   # Lit top bevel of chair rail
    c.hline(0, 15, 20, wood[5])  # Chair rail face
    c.hline(0, 15, 21, wood[2])  # Chair rail under-shadow

    # Vertical dado stiles at x=0, 15 (fuses into 2px timber stile between dado panels)
    c.vline(0, 21, 28, wood[4])
    c.vline(15, 21, 28, wood[3])

    # Recessed cedar wainscot panel (x = 1..14, y = 22..28)
    c.vline(1, 22, 28, wood[3])
    c.vline(14, 22, 28, ced[4])
    c.hline(1, 14, 28, ced[4])
    for y in range(22, 28):
        for x in range(2, 14):
            # Vertical cedar tongue-and-groove planks
            if x in (5, 9):
                col = wood[4] if y < 27 else wood[3]
            elif x in (6, 10):
                col = ced[4]
            else:
                col = ced[3] if ((x + y) % 4 != 0) else wood[5]
            c.px(x, y, col)
    c.hline(2, 13, 22, wood[4])  # Top inner dado shadow

    # Baseboard & floor contact line (y = 29..31)
    c.hline(0, 15, 29, wood[4])
    c.hline(0, 15, 30, dw[3])
    c.hline(0, 15, 31, dw[1])

    return c


# ==============================================================================
# 5. mu-in-wall-sect.png (16x32, 1x2 horizontally repeatable north interior wall)
#    Righteous Sect Grand Hall Vermilion-Timber Wall (문파 주칠 기둥벽)
# ==============================================================================
def make_wall_sect(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    kaw = R["kawara"]
    dw = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    kin = R["kinari"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    stn = R["stone"]
    teal = R["teal"]

    # 1) Dark kawara/darkwood upper lintel & eave bracket cornice (y = 0..4)
    c.hline(0, 15, 0, kaw[0])
    c.hline(0, 15, 1, kaw[2])
    c.hline(3, 12, 1, kaw[3])
    # Painted architrave beam (y = 2) with subtle jade & gold bracket accents
    c.hline(0, 15, 2, dw[3])
    c.hline(4, 11, 2, teal[1])
    c.px(6, 2, teal[2])
    c.px(9, 2, teal[2])
    c.px(3, 2, yel[2])
    c.px(12, 2, yel[2])
    c.px(15, 2, yel[3])  # Bracket stud above pillar center
    c.px(0, 2, org[2])
    c.hline(0, 15, 3, dw[2])
    c.hline(0, 15, 4, dw[1])

    # 2) Middle section (y = 5..25):
    #    4px cylindrical vermilion lacquered pillar straddling seam (x = 14, 15, 0, 1)
    #    + 12px framed kinari silk wall panel with subtle gold trim (x = 2..13)
    for y in range(5, 26):
        c.px(14, y, red[1])
        c.px(15, y, red[5] if 8 <= y <= 14 else red[4])
        c.px(0, y, red[3] if y <= 20 else red[2])
        c.px(1, y, red[0])

    # Gilded brass pillar capital collar (y = 5) & base collar (y = 25)
    for y_ring in (5, 25):
        c.px(14, y_ring, org[2])
        c.px(15, y_ring, yel[4])
        c.px(0, y_ring, yel[3])
        c.px(1, y_ring, org[1])

    # Upper vermilion transom frieze (x = 2..13, y = 5..7)
    c.hline(2, 13, 5, red[1])
    c.hline(2, 13, 6, red[2])
    for gx in (4, 7, 8, 11):
        c.px(gx, 6, yel[3] if gx in (7, 8) else org[2])
    c.hline(2, 13, 7, red[1])

    # Kinari silk panel with subtle gold brocade trim (x = 2..13, y = 8..22)
    c.hline(2, 13, 8, yel[2])
    c.hline(2, 13, 22, org[2])
    c.vline(2, 9, 21, crm[2])
    c.vline(13, 9, 21, crm[2])
    for cx, cy in ((2, 8), (13, 8), (2, 22), (13, 22)):
        c.px(cx, cy, yel[3])

    # Luminous kinari silk interior (x = 3..12, y = 9..21) — smooth horizontal silk sheen
    for y in range(9, 22):
        for x in range(3, 13):
            if y <= 11:
                col = kin[5] if ((x + y * 2) % 6 != 0) else crm[6]
            elif y <= 17:
                col = kin[5] if (y <= 14 and (x % 3 != 0)) else kin[4]
            else:
                col = kin[4] if (y <= 19 or (x % 2 == 0)) else kin[3]
            c.px(x, y, col)

    # Delicate inner gold-silk corner ticks & subtle central auspicious cloud motif
    for cx, cy in ((3, 9), (12, 9), (3, 21), (12, 21)):
        c.px(cx, cy, crm[3])
    for wx, wy in ((7, 13), (8, 13), (6, 14), (9, 14), (7, 15), (8, 15)):
        c.px(wx, wy, crm[3] if wy < 15 else kin[3])
    c.px(7, 14, yel[4])
    c.px(8, 14, crm[4])

    # Lower vermilion skirt rail (x = 2..13, y = 23..25)
    c.hline(2, 13, 23, red[3])
    c.hline(2, 13, 24, aka[2])
    c.hline(5, 10, 24, org[2])
    c.hline(2, 13, 25, red[1])

    # 3) Carved stone plinth base at bottom (y = 26..31)
    # Recessed stone plinth wall base (x = 3..12)
    c.hline(3, 12, 26, stn[5])
    c.rect(3, 27, 12, 29, stn[3])
    c.hline(3, 12, 27, stn[2])
    c.vline(3, 27, 29, stn[2])
    c.vline(12, 27, 29, stn[4])
    # Subtle carved scroll relief on stone plinth
    c.hline(5, 10, 28, stn[4])
    c.px(6, 28, stn[5])
    c.px(9, 28, stn[5])
    c.hline(3, 12, 30, stn[2])

    # Projecting carved lotus pillar drum base (주초석) straddling seam (x = 13, 14, 15, 0, 1, 2)
    plinth_cols_top = [(13, stn[4]), (14, stn[6]), (15, stn[6]), (0, stn[5]), (1, stn[4]), (2, stn[3])]
    for px_x, col in plinth_cols_top:
        c.px(px_x, 26, col)
    for y in (27, 28, 29):
        c.px(13, y, stn[2])
        c.px(14, y, stn[4] if y != 28 else stn[3])
        c.px(15, y, stn[5] if y != 28 else stn[6])
        c.px(0, y, stn[4] if y != 28 else stn[5])
        c.px(1, y, stn[3] if y != 28 else stn[2])
        c.px(2, y, stn[1])
    for px_x, col in ((13, stn[2]), (14, stn[3]), (15, stn[4]), (0, stn[3]), (1, stn[2]), (2, stn[1])):
        c.px(px_x, 30, col)

    # Crisp floor contact shadow line (y = 31)
    c.hline(0, 15, 31, stn[0])

    return c


# ==============================================================================
# 6. mu-in-screen-dragon.png (48x32, 3x2 indoor furniture partition)
#    Six-Fold Cloud & Mountain Folding Screen (산수 운룡 병풍)
# ==============================================================================
def make_screen_dragon(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    teal = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    kuro = R["kuro"]
    fol = R["foliage"]

    # 6 panels across x = 3..44 (each 7px wide: 6px silk + 1px hinge mullion),
    # framed by outer stiles at x = 2 and x = 45, plus 3/4 side thickness at x = 46.
    slope_down_offsets = [0, 0, 1, 1, 1, 2, 2]
    slope_up_offsets = [2, 2, 1, 1, 1, 0, 0]

    bounds: dict[int, tuple[int, int, bool, int]] = {}
    for p in range(6):
        x0 = 3 + p * 7
        lit = (p % 2 == 0)
        offs = slope_down_offsets if lit else slope_up_offsets
        for t in range(7):
            x = x0 + t
            oy = offs[t]
            bounds[x] = (2 + oy, 26 + oy, lit, t)

    hinge_xs = {9, 16, 23, 30, 37}

    # 1) Paint 6-fold carved darkwood top/bottom rails, brocade borders & silk ground
    for x in range(3, 45):
        yt, yb, lit, t = bounds[x]
        # 3/4 top frame outline & carved bevel
        c.px(x, yt - 2, dw[0])
        c.px(x, yt - 1, wood[5] if (lit and t in (2, 3)) else (dw[5] if lit else dw[3]))
        c.px(x, yt, dw[2] if lit else dw[1])

        # Brocade silk border (top & bottom)
        broc_hi = yel[3] if (t in (0, 5)) else (crm[2] if lit else kin[2])
        c.px(x, yt + 1, broc_hi)
        c.px(x, yb - 1, broc_hi)

        # Silk ground (cream on lit leaves, kinari/warm-cream on angled leaves)
        for y in range(yt + 2, yb - 1):
            ry = y - (yt + 2)  # 0..20
            if lit:
                if ry < 7:
                    col = crm[6]
                elif ry < 15:
                    col = crm[5] if ((x + ry) % 4 != 0) else crm[6]
                else:
                    col = kin[5] if ((x + ry) % 3 == 0) else crm[4]
            else:
                if ry < 7:
                    col = kin[4] if ((x + ry) % 4 != 0) else crm[5]
                elif ry < 15:
                    col = crm[4]
                else:
                    col = kin[3]
            c.px(x, y, col)

        # Lower carved darkwood frame rail & openwork apron
        c.px(x, yb, dw[2] if lit else dw[1])
        if t not in (2, 3):
            # Carved bracket apron near fold stiles (leaves 2px arched gap at panel center)
            c.px(x, yb + 1, dw[1] if not lit else dw[3])
            c.px(x, yb + 2, kuro[0])  # Crisp floor contact shadow under apron bracket

    # Helper to paint on silk panels without overwriting frames, brocade, or hinges
    def silk_px(x: int, ry: int, col: Color) -> None:
        if x < 3 or x > 44 or x in hinge_xs:
            return
        yt, yb, _, _ = bounds[x]
        y = yt + 2 + ry
        if yt + 2 <= y <= yb - 2:
            c.px(x, y, col)

    # 2) Panoramic Silk Painting: Misty Blue-Green Mountains & Golden Cloud-Dragon
    # (a) Distant misty mountain ridges across all 6 panels (ry = 9..19)
    distant_heights = {
        3: 14, 4: 13, 5: 12, 6: 11, 7: 11, 8: 12,
        10: 12, 11: 11, 12: 10, 13: 10, 14: 11, 15: 12,
        17: 13, 18: 13, 19: 14, 20: 13, 21: 12, 22: 12,
        24: 11, 25: 10, 26: 9, 27: 10, 28: 11, 29: 12,
        31: 12, 32: 11, 33: 10, 34: 9, 35: 9, 36: 10,
        38: 10, 39: 9, 40: 8, 41: 9, 42: 10, 43: 11, 44: 12,
    }
    for x, h_top in distant_heights.items():
        _, _, lit, _ = bounds[x]
        for ry in range(h_top, 19):
            if ry == h_top:
                col = teal[4] if lit else mid[5]
            elif ry < h_top + 3:
                col = teal[5] if lit else mid[6]
            else:
                col = mid[6] if lit else crm[4]
            silk_px(x, ry, col)

    # (b) Foreground craggy blue-green Jianghu peaks (left peak Panels 0-1, right peak Panels 4-5)
    fg_peaks = {
        # Left peak cluster
        4: 15, 5: 12, 6: 9, 7: 7, 8: 8, 10: 10, 11: 11, 12: 13, 13: 15, 14: 17,
        # Mid-low rocky shoal
        20: 16, 21: 15, 22: 16, 24: 17,
        # Right sacred sect twin peaks
        32: 16, 33: 13, 34: 11, 35: 10, 36: 11,
        38: 9, 39: 7, 40: 6, 41: 7, 42: 9, 43: 12, 44: 14,
    }
    for x, h_top in fg_peaks.items():
        for ry in range(h_top, 20):
            depth = ry - h_top
            # Sunlit left-facing crag ridges vs deep mineral blue-green shadow facets
            sun_side = x in (5, 6, 7, 20, 21, 33, 34, 38, 39, 40)
            if depth == 0:
                col = teal[2] if sun_side else teal[1]
            elif depth <= 2:
                col = teal[3] if sun_side else mid[2]
            elif depth <= 5:
                col = mid[4] if sun_side else teal[2]
            else:
                col = mid[3] if sun_side else mid[1]
            silk_px(x, ry, col)

    # Cascading silver waterfall on right peak (x = 35..36) + cliff pine on left peak
    for ry in range(11, 18):
        silk_px(35, ry, wht[6] if ry % 2 == 0 else crm[6])
    silk_px(36, 15, wht[6])
    silk_px(36, 16, teal[5])
    # Cliff pine jutting from left peak (x = 8..11, ry = 9..11)
    for px_x, px_y in ((8, 10), (10, 9), (11, 9), (10, 10), (12, 10)):
        silk_px(px_x, px_y, fol[2] if px_y == 9 else fol[1])

    # (c) Drifting white/cream valley mist bands at mountain base (ry = 17..20)
    for x in range(3, 45):
        if (x + 1) % 3 != 0:
            silk_px(x, 18, wht[6] if bounds[x][2] else crm[6])
        if x % 2 == 0:
            silk_px(x, 19, crm[6] if bounds[x][2] else kin[5])

    # (d) Auspicious golden clouds & soaring azure-gold dragon in upper sky (ry = 1..8)
    cloud_pts = [
        # Left golden cloud scroll (Panels 0-1)
        (7, 5, yel[4]), (8, 5, yel[3]),
        (10, 5, yel[4]), (11, 4, yel[5]), (11, 5, yel[3]), (12, 4, yel[5]),
        (12, 5, org[4]), (13, 4, yel[4]), (14, 5, yel[3]), (15, 5, org[4]),
        # Center golden clouds framing dragon (Panels 2-3)
        (17, 6, yel[5]), (18, 6, yel[4]), (19, 6, yel[3]), (20, 6, org[4]),
        (24, 3, yel[4]), (25, 3, yel[5]), (25, 4, yel[3]), (26, 4, org[4]), (27, 4, yel[3]),
        # Right golden cloud scroll (Panels 4-5)
        (32, 3, yel[5]), (33, 2, yel[5]), (33, 3, yel[4]), (34, 3, yel[3]),
        (35, 3, yel[4]), (35, 4, org[4]), (36, 4, yel[3]),
        (39, 3, yel[4]), (40, 2, yel[5]), (41, 2, yel[4]), (42, 3, yel[3]), (43, 3, org[4]),
    ]
    for cx, cy, col in cloud_pts:
        silk_px(cx, cy, col)

    # Sinuous Cloud-Dragon (운룡) weaving through the upper sky (Panels 2-4)
    dragon_pts = [
        # Horned head & golden mane facing left (Panel 2: x = 17..21)
        (19, 1, yel[3]), (20, 1, org[3]),                 # Golden horns
        (18, 2, teal[2]), (19, 2, teal[1]), (20, 2, yel[4]),
        (17, 3, teal[1]), (18, 3, teal[3]), (19, 3, teal[2]), (20, 3, org[3]),
        (17, 4, yel[3]), (18, 4, teal[1]),                # Whisker & lower jaw
        # Coiling azure-and-gold body cresting through clouds (Panels 2-4: x = 21..33)
        (21, 4, teal[2]), (22, 3, teal[1]), (22, 4, yel[4]),
        (24, 2, teal[2]), (25, 2, teal[1]), (26, 2, teal[2]), (27, 3, teal[1]),
        (28, 4, teal[2]), (28, 5, yel[3]), (29, 5, teal[1]),
        (31, 5, teal[2]), (32, 4, teal[1]), (31, 6, yel[3]),
    ]
    for dx, dy, col in dragon_pts:
        silk_px(dx, dy, col)

    # Red cinnabar artist seal (낙관) in upper-left corner of Panel 0
    silk_px(4, 2, red[3])
    silk_px(4, 3, red[2])

    # 3) Carved vertical fold hinges, outer stiles, bracket feet & 3/4 side cheek
    for hx in sorted(hinge_xs):
        yt, yb, _, _ = bounds[hx]
        is_peak = hx in (16, 30)
        hinge_col = dw[4] if is_peak else dw[1]
        c.vline(hx, yt, yb + 1, hinge_col)
        # Brass hinge plates
        c.px(hx, yt + 5, yel[3])
        c.px(hx, yb - 5, yel[3])
        # Sturdy carved hinge foot + brass shoe + contact shadow
        c.px(hx, yb + 2, yel[2] if is_peak else dw[2])
        c.px(hx, min(31, yb + 3), kuro[0])

    # Outer left carved stile & foot (x = 2)
    yt_l, yb_l, _, _ = bounds[3]
    c.px(2, yt_l - 1, dw[0])
    c.vline(2, yt_l, yb_l + 1, dw[2])
    c.px(2, yt_l + 1, wood[4])
    c.px(2, yb_l + 2, yel[2])
    c.px(2, min(31, yb_l + 3), kuro[0])
    c.px(3, yb_l + 2, dw[2])
    c.px(3, min(31, yb_l + 3), kuro[0])

    # Outer right carved stile (x = 45) + 3/4 right thickness cheek (x = 46)
    yt_r, yb_r, _, _ = bounds[44]
    c.px(45, yt_r - 1, dw[0])
    c.vline(45, yt_r, yb_r + 1, dw[1])
    c.px(45, yb_r + 2, yel[2])
    c.px(45, min(31, yb_r + 3), kuro[0])
    c.px(44, yb_r + 2, dw[1])
    c.px(44, min(31, yb_r + 3), kuro[0])
    c.vline(46, yt_r, yb_r + 2, dw[0])
    c.px(46, min(31, yb_r + 3), kuro[0])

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
        ("mu-in-floor-wood.png", make_floor_wood),
        ("mu-in-floor-stone.png", make_floor_stone),
        ("mu-in-floor-carpet.png", make_floor_carpet),
        ("mu-in-wall-inn.png", make_wall_inn),
        ("mu-in-wall-sect.png", make_wall_sect),
        ("mu-in-screen-dragon.png", make_screen_dragon),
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
            f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256} | {status}"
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
