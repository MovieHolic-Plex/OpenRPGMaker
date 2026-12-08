#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for OpenRPGMaker object-gen-v2
Batch: j02_inaka_road_bus / j02_b10 (시골 길가 스토리텔링 마이크로 소품 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in palette {name}"
            cols.append(rgb)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple, thickness: float = 0.34):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d = math.sqrt(nx * nx + ny * ny)
                if abs(d - 1.0) <= thickness / max(1.0, min(rx, ry)) * 2.2:
                    self.set(x, y, col)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                p = self.px[x, y]
                if p[3] != 0:
                    assert p in ALLOWED, f"{piece_id}: illegal pixel {p} at ({x},{y})"
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. jp-j02-bike-rust-ditch (32x32, 2x2, Form-Class C)
# Abandoned rusted bent Japanese mamachari bicycle lying sideways half-buried
# in tall roadside weeds and wildflowers.
# ==============================================================================
def gen_bike_rust_ditch():
    c = Canvas(32, 32)
    fol = P["foliage"]
    lawn = P["lawn"]
    moss = P["moss"]
    soil = P["soil"]
    asph = P["asphalt"]
    kuro = P["kuro"]
    steel = P["steel"]
    tile = P["tile"]
    brick = P["brick"]
    orange = P["orange"]
    yellow = P["yellow"]
    white = P["white"]
    wood = P["wood"]
    dwood = P["darkwood"]

    # 1) Organic ditch soil & deep weed-bed shadow (ragged non-rectangular footprint)
    c.fill_ellipse(15.5, 20.5, 13.5, 8.2, fol[0])
    c.fill_ellipse(15.0, 19.5, 12.5, 7.2, fol[1])
    c.fill_ellipse(10.0, 23.0, 8.0, 4.5, asph[0])
    c.fill_ellipse(22.0, 22.0, 7.5, 4.5, asph[0])

    # Back-layer wild ditch weeds & tall grass blades behind the bicycle (y=5..22)
    back_tufts = [
        (4, 15, 11), (6, 14, 9), (8, 13, 8), (11, 13, 7), (14, 12, 8),
        (17, 12, 6), (20, 11, 7), (23, 12, 7), (26, 14, 9), (28, 16, 11),
        (3, 20, 16), (29, 21, 16),
    ]
    for bx, by_base, by_top in back_tufts:
        lean = -1 if bx < 14 else (1 if bx > 18 else 0)
        for i, yy in enumerate(range(by_base, by_top - 1, -1)):
            xx = bx + (lean if i >= 3 else 0)
            col = fol[2] if i < 2 else (fol[3] if i < 5 else lawn[4])
            c.set(xx, yy, col)
            if i < 3:
                c.set(xx + 1, yy, fol[1])

    # Mottled ditch moss & damp earth clusters under bike
    for mx, my, mc in [
        (6, 24, soil[1]), (7, 25, soil[2]), (15, 25, moss[1]), (16, 26, soil[1]),
        (21, 25, moss[2]), (24, 24, soil[2]), (12, 16, fol[2]), (18, 16, fol[2]),
    ]:
        c.set(mx, my, mc)
        c.set(mx + 1, my, fol[1])

    # 2) Rear Wheel lying sideways in 3/4 oval perspective (center ~ 9.0, 20.5, rx=5.8, ry=3.8)
    c.fill_ellipse(9.0, 21.8, 6.2, 3.8, asph[0])
    c.fill_ellipse(9.0, 20.3, 4.4, 2.7, fol[0])  # dark ditch shadow under spokes so rim pops!
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        tx = int(round(9.0 + 5.7 * math.cos(rad)))
        ty = int(round(20.3 + 3.7 * math.sin(rad)))
        rx_in = int(round(9.0 + 4.5 * math.cos(rad)))
        ry_in = int(round(20.3 + 2.8 * math.sin(rad)))
        c.set(tx, ty, kuro[1] if ty >= 20 else kuro[2])
        rim_col = brick[4] if (tx + ty) % 4 == 0 else (steel[6] if ty <= 19 else steel[4])
        c.set(rx_in, ry_in, rim_col)
    # Spokes & rear hub
    c.line(6, 19, 12, 21, steel[4])
    c.line(7, 22, 11, 18, steel[3])
    c.set(9, 20, brick[4]); c.set(10, 20, steel[6])

    # Rusted rear mudguard & rear wire luggage carrier (x=2..8, y=14..18)
    c.line(4, 18, 8, 16, tile[5])
    c.set(6, 17, brick[4])
    c.hline(2, 6, 15, steel[5])
    c.set(4, 15, brick[4])
    c.hline(2, 5, 17, brick[3])
    c.vline(2, 15, 17, steel[4])
    c.vline(5, 15, 17, brick[3])

    # 3) Front Wheel lying bent/warped at slight tilt! (center ~ 23.5, 20.5, rx=5.4, ry=3.6)
    c.fill_ellipse(23.8, 21.8, 5.8, 3.6, asph[0])
    c.fill_ellipse(23.5, 20.4, 4.1, 2.5, fol[0])  # dark background inside rim so wheel oval reads at 1x!
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        wobble = 0.7 if 25 < deg < 110 else 0.0
        tx = int(round(23.5 + (5.3 + wobble) * math.cos(rad)))
        ty = int(round(20.4 + (3.5 - wobble * 0.35) * math.sin(rad)))
        rx_in = int(round(23.5 + (4.2 + wobble * 0.5) * math.cos(rad)))
        ry_in = int(round(20.4 + 2.6 * math.sin(rad)))
        c.set(tx, ty, kuro[1] if ty >= 20 else kuro[2])
        rim_col = orange[3] if (tx + ty) % 4 == 0 else (steel[6] if ty <= 19 else steel[4])
        c.set(rx_in, ry_in, rim_col)
    c.line(20, 20, 27, 20, steel[4])
    c.line(22, 18, 25, 22, steel[3])
    c.set(23, 20, steel[6]); c.set(24, 20, brick[4])

    # 4) Mamachari Step-Through Frame, Chain Guard, Saddle & Bent Basket
    # Rusted chain case (x=9..16, y=19..21)
    c.hline(9, 15, 19, tile[6])
    c.hline(9, 16, 20, tile[4])
    c.set(11, 20, brick[4]); c.set(13, 20, orange[3])
    c.hline(10, 15, 21, brick[2])
    # Pedal crank sticking up in 3/4 (x=15..16, y=16..20)
    c.vline(15, 17, 20, steel[6])
    c.hline(14, 16, 16, kuro[2])

    # Step-through curved frame tubes (bright sky-blue mamachari paint + rust flakes)
    c.line(12, 14, 15, 19, tile[6])  # seat tube
    c.set(13, 16, brick[4])
    c.line(15, 19, 21, 15, tile[6])  # curved downtube bright top
    c.line(15, 20, 21, 16, tile[4])  # twin tube thickness
    c.set(18, 17, orange[3]); c.set(17, 18, brick[4])
    # Front fork going from headtube (21,15) to front axle (23,20)
    c.line(21, 15, 23, 20, tile[6])
    c.line(22, 16, 24, 20, brick[4])

    # Cracked dark-brown mamachari saddle (x=10..14, y=12..14)
    c.hline(10, 13, 12, wood[5])
    c.hline(10, 14, 13, dwood[3])
    c.set(13, 14, steel[4])

    # Swept-back chrome handlebars & dark rubber grips (x=18..22, y=9..14)
    c.line(21, 14, 21, 11, steel[6])
    c.line(21, 11, 18, 9, steel[6])
    c.line(21, 11, 19, 14, steel[5])
    c.hline(17, 18, 9, kuro[2])
    c.hline(18, 19, 14, kuro[1])

    # Crushed wire front basket tilted right of headtube (x=23..28, y=11..16)
    c.rect(23, 11, 28, 15, fol[1])
    c.hline(23, 28, 11, steel[6])
    c.hline(23, 28, 13, brick[4])
    c.hline(24, 28, 15, steel[4])
    for wx in (23, 25, 27, 28):
        c.vline(wx, 11, 15, steel[5] if wx < 27 else brick[3])

    # 5) Selective Foreground Weeds tucking around lower ditch edges WITHOUT obscuring wheels!
    fg_blades = [
        (4, 25, 21, lawn[4]), (5, 26, 22, fol[5]), (12, 26, 23, lawn[5]),
        (16, 26, 20, fol[5]), (17, 26, 22, lawn[4]), (20, 26, 23, fol[5]),
        (27, 25, 22, fol[5]), (28, 25, 21, lawn[4]),
    ]
    for fx, fy0, fy1, fcol in fg_blades:
        c.vline(fx, fy1, fy0, fcol)
        c.set(fx, fy0, fol[2])

    # Bright yellow ditch dandelions & tiny white wild daisies around rim
    for dx, dy in [(4, 13), (17, 23), (28, 18)]:
        c.set(dx, dy, yellow[5])
        c.set(dx + 1, dy, yellow[4])
        c.set(dx, dy + 1, orange[3])
    for wx, wy in [(8, 11), (13, 24), (23, 9), (28, 23)]:
        c.set(wx, wy, white[6])
        c.set(wx + 1, wy + 1, yellow[4])

    return c.save("jp-j02-bike-rust-ditch")


# ==============================================================================
# 2. jp-j02-trash-net-blue (32x16, 2x1, Form-Class C)
# Quintessential Japanese morning curb scene: translucent white trash bags
# neatly tucked under a bright blue anti-crow net.
# ==============================================================================
def gen_trash_net_blue():
    c = Canvas(32, 16)
    asph = P["asphalt"]
    white = P["white"]
    cool = P["coolwhite"]
    blue = P["blue"]
    teal = P["teal"]
    yellow = P["yellow"]
    orange = P["orange"]
    pink = P["pink"]
    green = P["green"]
    conc = P["concrete"]

    # 1) Grounded curb contact shadow (y=13..14, x=2..30)
    c.hline(4, 29, 14, asph[0])
    c.hline(3, 30, 13, asph[0])

    # 2) Three plump translucent white municipal trash bags huddled together
    # Left bag (cx=8.5, cy=9.0), Center tall bag (cx=15.0, cy=8.2), Right bag (cx=21.5, cy=9.2)
    bags = [
        (8.5, 9.2, 4.6, 4.0),
        (15.0, 8.3, 5.2, 4.8),
        (21.5, 9.4, 4.5, 3.8),
    ]
    for cx, cy, rx, ry in bags:
        for y in range(3, 14):
            for x in range(3, 27):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    # 3/4 top-left lit translucent plastic bag shading
                    if ny < -0.35 and nx < 0.35:
                        col = white[6]
                    elif ny < 0.2 and nx < 0.45:
                        col = white[5]
                    elif ny < 0.55:
                        col = cool[4]
                    else:
                        col = cool[2]
                    c.set(x, y, col)

    # Subtle creases between bags & faint muted colors of household packages inside translucent plastic
    c.vline(11, 6, 12, cool[2])
    c.vline(19, 6, 12, cool[2])
    # Faint colored contents inside translucent white bags
    c.set(7, 9, pink[5]); c.set(8, 9, pink[4])
    c.set(14, 8, orange[5]); c.set(15, 9, yellow[5])
    c.set(16, 10, green[5])
    c.set(21, 9, orange[5]); c.set(22, 10, pink[5])

    # Tied bunny-ear plastic bag knots at the top peaks!
    # Center bag knot peeking at (14..16, y=2..3)
    c.set(14, 2, white[6]); c.set(16, 2, white[5])
    c.hline(14, 16, 3, cool[4])
    # Left bag knot (8..9, y=4) & Right bag knot (21..22, y=4)
    c.set(8, 4, white[6]); c.set(9, 4, cool[4])
    c.set(21, 4, white[6]); c.set(22, 4, cool[4])

    # 3) Iconic Bright-Blue Anti-Crow Mesh Net (カラスよけネット) draped over the bags!
    # Drapes smoothly from x=3..27, y=3..13; diamond mesh lets the white bags shine through!
    for y in range(3, 14):
        # Net dome profile following the 3-bag mound
        if y == 3:
            x0, x1 = 11, 18
        elif y == 4:
            x0, x1 = 7, 23
        elif y == 5:
            x0, x1 = 5, 25
        elif y <= 10:
            x0, x1 = 4, 26
        else:
            x0, x1 = 3, 27

        for x in range(x0, x1 + 1):
            on_border = (x == x0 or x == x1 or (y == 3 and 11 <= x <= 18))
            existing = c.get(x, y)
            has_bag = existing[3] != 0 and existing != asph[0]

            if on_border:
                c.set(x, y, blue[3] if y < 9 else blue[1])
            elif (x + y) % 2 == 0:
                # Blue diamond mesh cord pixel! Bright cyan-blue on top, deep blue in lower folds
                if y <= 6 and x <= 19:
                    net_col = blue[5] if (x % 4 == 0) else blue[4]
                elif y <= 10:
                    net_col = blue[3] if x < 22 else blue[2]
                else:
                    net_col = blue[2]
                c.set(x, y, net_col)
            else:
                # Mesh opening! If over white bag, tint slightly cool-blue edge or leave crisp white bag shining through
                if not has_bag:
                    # Empty skirt of net near ground
                    c.set(x, y, blue[1])
                elif y >= 11:
                    c.set(x, y, cool[3])

    # Extra crisp top highlight folds on the blue net
    c.set(12, 4, teal[5]); c.set(16, 4, blue[5]); c.set(9, 5, blue[5])

    # 4) Weighted Yellow Lead-Rope Skirt Border pinning net around bottom curb (y=12..14)
    skirt_pts = [
        (2, 12), (3, 13), (4, 13), (5, 13), (6, 14), (7, 14), (8, 14), (9, 13),
        (10, 13), (11, 14), (12, 14), (13, 14), (14, 14), (15, 14), (16, 14),
        (17, 13), (18, 13), (19, 14), (20, 14), (21, 14), (22, 13), (23, 13),
        (24, 13), (25, 13),
    ]
    for idx, (sx, sy) in enumerate(skirt_pts):
        col = yellow[5] if idx % 3 == 0 else (yellow[4] if idx % 3 == 1 else orange[3])
        c.set(sx, sy, col)

    # 5) Concrete Corner Weight Block holding down right tail of net (x=25..29, y=10..13)
    # 3/4 small concrete brick sitting on the blue net corner
    c.hline(25, 29, 13, blue[2])  # net tail peeking under stone
    c.set(30, 13, yellow[4])
    c.rect(25, 10, 29, 12, conc[1])
    c.hline(25, 28, 10, conc[5])  # 3/4 top face of weight stone
    c.hline(25, 28, 11, conc[6])  # front top edge highlight
    c.hline(25, 28, 12, conc[3])  # front vertical face
    c.vline(29, 10, 12, conc[1])  # shaded right edge

    return c.save("jp-j02-trash-net-blue")


# ==============================================================================
# 3. jp-j02-milk-crates-empty (32x16, 2x1, Form-Class C)
# Nostalgic rural shop-alley stack of yellow and red plastic Japanese
# beer-bottle crates filled with empty amber glass bottles.
# ==============================================================================
def gen_milk_crates_empty():
    c = Canvas(32, 16)
    asph = P["asphalt"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    maple = P["maple"]
    wood = P["wood"]
    fwood = P["floorwood"]
    cream = P["cream"]
    white = P["white"]
    glass = P["glass"]

    # Ground contact shadow (y=14..15)
    c.hline(2, 30, 14, asph[0])
    c.hline(4, 29, 15, asph[0])

    # ------------------------------------------------------------------
    # A) Left Yellow Japanese Beer Crate (x=2..15, y=3..13)
    #    3/4 open top compartment (y=4..7) + ribbed plastic front (y=8..13)
    # ------------------------------------------------------------------
    # Crate outer shell
    c.rect(2, 4, 15, 13, yellow[1])
    # 3/4 top rim frame (y=4..7)
    c.hline(2, 15, 4, yellow[4])
    c.hline(2, 15, 7, yellow[5])  # crisp bright front rim lip
    c.vline(2, 4, 7, yellow[4])
    c.vline(15, 4, 7, orange[2])
    # Dark interior crate grid cells (x=3..14, y=5..6)
    c.rect(3, 5, 14, 6, wood[0])

    # Packed empty amber glass beer bottles protruding from crate (2 rows of 4!)
    # Back row bottle mouths (y=2..4) at x=4, 7, 10, 13
    for bx in (4, 7, 10, 13):
        c.set(bx, 2, cream[6])        # glinting bottle rim highlight!
        c.set(bx + 1, 2, fwood[4])
        c.set(bx, 3, fwood[3])
        c.set(bx + 1, 3, wood[2])
        c.set(bx, 4, fwood[2])
        c.set(bx + 1, 4, wood[1])
    # Front row bottle necks/shoulders (y=4..6) at x=3, 6, 9, 12
    for bx in (3, 6, 9, 12):
        c.set(bx, 4, white[6])        # crisp glass lip specular glint!
        c.set(bx + 1, 4, fwood[4])
        c.set(bx, 5, fwood[3])
        c.set(bx + 1, 5, wood[2])
        c.set(bx, 6, fwood[2])
        c.set(bx + 1, 6, wood[1])

    # Vertical molded plastic front face of yellow crate (y=8..13, x=2..15)
    c.hline(2, 15, 8, orange[2])  # 1px under-lip shadow
    for y in range(9, 14):
        for x in range(2, 16):
            if x in (2, 15):
                col = yellow[2] if x == 2 else yellow[0]
            elif x in (5, 8, 11):
                col = orange[2]   # vertical structural crate rib groove
            else:
                col = yellow[4] if y < 12 else yellow[3]
            c.set(x, y, col)
    # Dark ergonomic hand-grip slot in center of front wall (x=7..10, y=9..10)
    c.hline(7, 10, 9, wood[0])
    # Faded white brewery logo band (x=6..11, y=11)
    c.hline(6, 11, 11, cream[6])
    c.set(8, 11, red[3]); c.set(9, 11, red[3])
    c.hline(2, 15, 13, yellow[1])  # bottom base rail

    # ------------------------------------------------------------------
    # B) Right Red Japanese Beer / Milk Crate (x=16..27, y=5..14)
    #    Slightly offset forward by 1px for natural alley depth!
    # ------------------------------------------------------------------
    c.rect(16, 5, 27, 14, red[0])
    # 3/4 open top rim (y=5..8)
    c.hline(16, 27, 5, red[3])
    c.hline(16, 27, 8, red[4])    # bright front rim edge
    c.vline(16, 5, 8, red[3])
    c.vline(27, 5, 8, maple[1])
    c.rect(17, 6, 26, 7, wood[0])

    # Mixed bottles inside red crate: 2 amber beer bottles on left + 3 clear glass milk bottles on right!
    for bx in (17, 20):
        c.set(bx, 3, cream[6])
        c.set(bx + 1, 3, fwood[4])
        c.set(bx, 4, fwood[3]); c.set(bx + 1, 4, wood[2])
        c.set(bx, 5, fwood[2]); c.set(bx + 1, 5, wood[1])
        c.set(bx, 6, fwood[3]); c.set(bx, 7, wood[2])
    # Clear nostalgic rural glass milk bottles (牛乳瓶) on right side of red crate!
    for mx, my_top in [(23, 4), (25, 5)]:
        c.set(mx, my_top, white[6])       # wide glass milk-bottle lip
        c.set(mx + 1, my_top, glass[6])
        c.set(mx, my_top + 1, glass[5])
        c.set(mx + 1, my_top + 1, glass[3])
        c.set(mx, my_top + 2, glass[4])

    # Vertical molded front face of red crate (y=9..14, x=16..27)
    c.hline(16, 27, 9, maple[1])  # 1px under-rim shadow
    for y in range(10, 14):
        for x in range(16, 28):
            if x in (16, 27):
                col = red[2] if x == 16 else maple[0]
            elif x in (19, 22, 24):
                col = maple[2]    # vertical rib shadow
            else:
                col = red[3] if y < 12 else red[2]
            c.set(x, y, col)
    # Hand-grip cutout & white milk/brewery stencil
    c.hline(20, 23, 10, wood[0])
    c.hline(19, 24, 12, white[5])
    c.hline(16, 27, 14, maple[1])

    # ------------------------------------------------------------------
    # C) Single Stray Empty Brown Beer Bottle standing beside crate (x=28..30, y=7..14)
    # ------------------------------------------------------------------
    c.set(29, 7, cream[6])            # bottle mouth glint
    c.vline(29, 8, 9, fwood[3])       # slender neck
    c.rect(28, 10, 30, 13, wood[2])   # amber bottle body
    c.vline(28, 10, 13, fwood[4])     # left amber glass highlight
    c.hline(28, 29, 11, cream[5])     # cream paper label wrap!
    c.set(29, 11, red[3])             # tiny red star/seal on label
    c.hline(28, 30, 14, wood[0])      # bottle base

    return c.save("jp-j02-milk-crates-empty")


# ==============================================================================
# 4. jp-j02-vinyl-umbrellas (16x32, 1x2, Form-Class C)
# Compact rusted metal Japanese doorway stand brimming with clear vinyl
# umbrellas and a folded navy commuter umbrella.
# ==============================================================================
def gen_vinyl_umbrellas():
    c = Canvas(16, 32)
    asph = P["asphalt"]
    steel = P["steel"]
    brick = P["brick"]
    orange = P["orange"]
    glass = P["glass"]
    cool = P["coolwhite"]
    white = P["white"]
    navy = P["navy"]
    cedar = P["cedar"]
    wood = P["wood"]
    red = P["red"]

    # Ground contact shadow (y=29..30, x=2..14)
    c.hline(3, 14, 30, asph[0])
    c.hline(2, 14, 29, asph[0])

    # 1) Back rim of rusted tubular umbrella stand (y=16..17, x=3..12)
    c.hline(4, 11, 16, steel[3])
    c.set(6, 16, brick[3]); c.set(10, 16, brick[2])

    # 2) Umbrellas standing & leaning inside the rack (drawn before front rack bars!)
    # (a) Left Clear Konbini Vinyl Umbrella (leaning slightly left: handle at x=2..5, y=4..8 -> tip at x=5, y=27)
    # White plastic J-hook handle (x=2..5, y=4..7)
    c.hline(3, 4, 4, white[6])
    c.set(2, 5, white[6]); c.set(2, 6, cool[4])
    c.set(5, 5, white[6]); c.vline(5, 6, 8, cool[4])
    # Rolled translucent clear vinyl canopy (x=4..7, y=9..26)
    for y in range(9, 27):
        cx = 5 if y < 18 else 6
        c.set(cx - 1, y, glass[5] if y % 3 != 0 else white[6])  # specular vinyl highlight crease
        c.set(cx, y, cool[4] if y % 2 == 0 else glass[6])
        c.set(cx + 1, y, glass[3])

    # (b) Center-Back Tall Clear Vinyl Umbrella (handle at x=6..9, y=2..6 -> shaft down x=8)
    c.hline(7, 8, 2, white[6])
    c.set(6, 3, white[5]); c.set(6, 4, cool[3])
    c.vline(9, 3, 7, white[6])
    for y in range(8, 27):
        c.set(7, y, white[6] if y % 4 == 0 else cool[5])
        c.set(8, y, glass[5])
        c.set(9, y, glass[3])
    # Snap band around center vinyl umbrella
    c.hline(7, 9, 15, white[6])

    # (c) Peek of small red umbrella handle on inner-left (x=5..6, y=7..14)
    c.hline(5, 6, 7, red[4])
    c.vline(6, 8, 15, red[3])

    # (d) Right Folded Dark-Navy Commuter Umbrella with Wooden J-Handle (x=10..14, y=5..27)
    # Warm curved wooden J-hook handle (x=11..14, y=5..8)
    c.hline(12, 13, 5, cedar[5])
    c.set(14, 6, cedar[4]); c.set(14, 7, wood[3])
    c.vline(11, 6, 9, cedar[4])
    # Crisp folded dark-navy cloth canopy (x=9..12, y=10..26)
    for y in range(10, 27):
        xx = 11 if y < 17 else 10
        c.set(xx - 1, y, navy[3])     # lit cloth fold
        c.set(xx, y, navy[2])         # mid navy body
        c.set(xx + 1, y, navy[0])     # deep navy crease
    # Neat button strap around navy umbrella
    c.hline(10, 12, 15, navy[5])

    # 3) Foreground Rusted Metal Doorway Umbrella Stand Frame (x=3..13, y=17..29)
    # 3/4 Front horizontal top bar of stand (y=18, x=3..12) with rust patches!
    c.hline(3, 12, 18, steel[5])
    c.set(5, 18, brick[4]); c.set(9, 18, orange[2]); c.set(12, 18, steel[2])
    c.hline(3, 12, 19, brick[1])  # 1px under-bar shadow

    # Middle horizontal retaining ring (y=23, x=3..12)
    c.hline(3, 12, 23, steel[4])
    c.set(7, 23, brick[3]); c.set(8, 23, brick[4])

    # Left, center-divider, and right vertical rusted tubular legs (y=17..28)
    for y in range(17, 28):
        c.set(3, y, steel[4] if y % 3 != 0 else brick[3])
        c.set(8, y, steel[2] if y % 2 == 0 else brick[2])  # center divider rod
        c.set(12, y, steel[2] if y % 3 != 0 else brick[2])
        c.set(13, y, steel[0])

    # Bottom Drip-Tray Base Pan filled with rainwater sheen (x=3..13, y=26..29)
    c.hline(4, 11, 26, glass[4])   # pooled rainwater glint inside tray!
    c.set(6, 26, glass[6]); c.set(9, 26, glass[5])
    c.hline(3, 12, 27, steel[5])   # front lip of metal drip pan
    c.set(7, 27, brick[3]); c.set(10, 27, brick[4])  # rust along pan rim
    c.hline(3, 12, 28, brick[2])   # vertical front base skirt
    c.set(3, 29, steel[1]); c.set(12, 29, steel[0])  # tiny corner rubber feet

    return c.save("jp-j02-vinyl-umbrellas")


# ==============================================================================
# 5. jp-j02-stray-cats-alley (32x16, 2x1, Form-Class C)
# Heartwarming Japanese neighborhood scene: ginger tabby and tuxedo stray cats
# eating beside tiny tin bowls on newspaper.
# ==============================================================================
def gen_stray_cats_alley():
    c = Canvas(32, 16)
    asph = P["asphalt"]
    cool = P["coolwhite"]
    white = P["white"]
    conc = P["concrete"]
    steel = P["steel"]
    orange = P["orange"]
    roof = P["rooftile"]
    cream = P["cream"]
    yellow = P["yellow"]
    kuro = P["kuro"]
    blue = P["blue"]
    red = P["red"]
    pink = P["pink"]
    fwood = P["floorwood"]
    wood = P["wood"]

    # Ground contact shadows under cats & newspaper
    c.hline(3, 12, 13, asph[0])
    c.hline(10, 22, 14, asph[0])
    c.hline(21, 29, 13, asph[0])

    # 1) Crinkled Japanese Newspaper Sheet laid on the ground (x=10..21, y=8..13)
    for y in range(8, 14):
        x0 = 11 if y < 10 else 10
        x1 = 21 if y < 12 else 20
        for x in range(x0, x1 + 1):
            if y == 13 or x == x1:
                col = cool[2]
            elif (x + y) % 3 == 0:
                col = conc[3]  # tiny newsprint columns/ink lines
            else:
                col = cool[5] if y < 11 else cool[4]
            c.set(x, y, col)
    # Tiny blue/grey newspaper header photo block
    c.set(18, 9, blue[3]); c.set(19, 9, conc[2])

    # 2) Two Tiny Round 3/4 Feeding Bowls on the Newspaper
    # Left Tin Bowl with Brown Kibble (x=11..14, y=9..11)
    c.hline(11, 14, 9, steel[5])
    c.set(11, 10, steel[6]); c.set(14, 10, steel[2])
    c.set(12, 9, fwood[3]); c.set(13, 9, wood[3])    # dry cat kibble mound!
    c.set(12, 10, fwood[2]); c.set(13, 10, fwood[4])
    c.hline(11, 14, 11, steel[2])

    # Right Ceramic Dish with Water/Milk (x=16..19, y=10..12)
    c.hline(16, 19, 10, red[4])
    c.set(16, 11, red[3]); c.set(19, 11, red[1])
    c.set(17, 10, white[6]); c.set(18, 10, blue[5])  # fresh water/milk glint
    c.set(17, 11, blue[4]); c.set(18, 11, white[5])
    c.hline(16, 19, 12, red[2])

    # 3) Left Cat: Plump Ginger Tabby (茶トラ) crouched eating from the kibble bowl! (x=2..12, y=4..12)
    # Curled tabby tail rising on far left (x=2..4, y=5..10)
    c.set(2, 6, orange[4]); c.set(2, 7, roof[3])     # striped tail tip
    c.set(3, 8, orange[4]); c.set(3, 9, roof[3]); c.set(4, 10, orange[3])

    # Plump rounded arched back & haunches (x=4..9, y=6..12)
    c.hline(5, 8, 6, orange[4])
    c.hline(4, 9, 7, orange[5])
    c.hline(4, 9, 8, orange[4])
    c.hline(4, 9, 9, orange[4])
    c.hline(4, 9, 10, orange[3])
    c.hline(4, 8, 11, orange[2])
    # Warm tabby M-stripes across ginger back!
    for sx in (5, 7):
        c.vline(sx, 6, 8, roof[3])
    # Tucked white paws & belly edge (y=12)
    c.set(5, 12, cream[6]); c.set(6, 12, cream[5])
    c.set(9, 12, cream[6]); c.set(10, 12, white[6])  # front paw beside bowl

    # Lowered ginger head dipped right at the food bowl (x=8..12, y=6..10)
    # Pointy ears at (9, 5) and (11, 5)
    c.set(9, 5, roof[3]); c.set(11, 5, orange[4])
    c.set(9, 6, pink[4]); c.set(11, 6, pink[4])      # cute inner ear pink
    c.rect(9, 7, 11, 9, orange[4])
    c.set(10, 7, roof[3])                            # forehead tabby stripe
    c.set(10, 8, wood[0])                            # happy closed/eating eye
    c.set(12, 8, orange[5]); c.set(12, 9, cream[6])  # muzzle dipping into kibble!

    # 4) Right Cat: Sleek Black-and-White Tuxedo Cat (ハチワレ) sitting in 3/4 profile facing left! (x=21..30, y=2..12)
    # Expressive upright S-curved cat tail curling up behind haunch (x=28..30, y=5..11)
    c.set(30, 5, white[6])  # cute white tail-tip!
    c.set(30, 6, kuro[2]); c.set(29, 7, kuro[2])
    c.set(29, 8, kuro[1]); c.set(28, 9, kuro[1]); c.set(28, 10, kuro[0])

    # Seated cat body + rounded rear haunch facing left (x=22..27, y=8..12) — glossy dark kuro[1..3], ZERO #000000!
    c.hline(23, 26, 8, kuro[2])
    c.rect(22, 9, 27, 11, kuro[1])
    c.hline(23, 27, 12, kuro[0])
    c.set(25, 9, kuro[2]); c.set(26, 10, kuro[2])    # rounded thigh highlight
    # Small neat V-shaped white chest locket + cute white front mittens (NOT a wide penguin belly!)
    c.set(22, 8, white[6]); c.set(23, 8, white[5])
    c.set(22, 9, white[6])
    c.set(21, 12, white[6]); c.set(22, 12, cool[4])  # tucked white front paws!

    # Round cat head with prominent 2px pointy cat ears (x=20..26, y=2..7)
    # Left ear (21,2..3) & Right ear (25,2..3) with clear dip at x=23..24!
    c.set(21, 2, kuro[2]); c.set(21, 3, kuro[2]); c.set(22, 3, pink[4])
    c.set(25, 2, kuro[2]); c.set(24, 3, kuro[2]); c.set(25, 3, pink[3])
    # Rounded cat skull & cheeks (y=4..7, x=20..25)
    c.hline(21, 25, 4, kuro[3])
    c.rect(20, 5, 25, 6, kuro[2])
    c.vline(25, 4, 7, kuro[1])
    # Iconic Hachiware white muzzle blaze + bright golden cat eyes!
    c.set(21, 5, yellow[5]); c.set(23, 5, yellow[5]) # bright golden eyes!
    c.set(22, 5, white[5])                           # narrow bridge blaze
    c.hline(20, 23, 6, white[6])                     # puffy white cat whisker pads
    c.set(21, 6, pink[4])                            # tiny pink nose
    c.hline(21, 23, 7, cool[4])                      # chin

    return c.save("jp-j02-stray-cats-alley")


# ==============================================================================
# 6. jp-j02-asphalt-puddle-lf (32x16, 2x1, Form-Class C)
# Poetic after-rain rural road detail: sky-reflecting clear rain puddle nestled
# in cracked asphalt with floating autumn leaves.
# ==============================================================================
def gen_asphalt_puddle_lf():
    c = Canvas(32, 16)
    asph = P["asphalt"]
    tarm = P["tarmac"]
    glass = P["glass"]
    blue = P["blue"]
    cool = P["coolwhite"]
    white = P["white"]
    maple = P["maple"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]

    # 1) Organic weathered wet-asphalt depression skirt (transparent outside so it blends on roads)
    for y in range(2, 15):
        for x in range(2, 30):
            # Two overlapping lobes forming a natural irregular road pothole/puddle
            d1 = ((x - 12.5) / 10.2) ** 2 + ((y - 8.2) / 5.4) ** 2
            d2 = ((x - 20.5) / 8.2) ** 2 + ((y - 8.6) / 4.8) ** 2
            d = min(d1, d2)
            if d <= 1.0:
                # Damp wet asphalt outer collar
                col = tarm[2] if (x + y) % 3 == 0 else asph[2]
                if d <= 0.78:
                    col = asph[1]  # dark wet rim immediately bordering water
                c.set(x, y, col)

    # Branching hairline asphalt road cracks radiating from the pothole!
    c.line(5, 4, 2, 2, asph[1]); c.set(1, 2, tarm[2])
    c.line(25, 4, 29, 2, asph[1]); c.set(30, 2, tarm[1])
    c.line(26, 11, 30, 13, asph[1]); c.set(28, 12, asph[0])
    c.line(7, 12, 3, 14, asph[1]); c.set(5, 13, asph[0])
    c.set(15, 2, tarm[1]); c.set(16, 1, tarm[2])

    # 2) Recessed Clear Sky-Reflecting Rain Puddle (3/4 inner asphalt lip at north edge!)
    for y in range(4, 13):
        for x in range(5, 27):
            d1 = ((x - 12.5) / 7.8) ** 2 + ((y - 8.3) / 3.9) ** 2
            d2 = ((x - 20.2) / 6.0) ** 2 + ((y - 8.6) / 3.4) ** 2
            d = min(d1, d2)
            if d <= 1.0:
                # Check if north pixel wasn't water -> 1px recessed dark asphalt thickness!
                n1 = ((x - 12.5) / 7.8) ** 2 + ((y - 1 - 8.3) / 3.9) ** 2
                n2 = ((x - 20.2) / 6.0) ** 2 + ((y - 1 - 8.6) / 3.4) ** 2
                if min(n1, n2) > 1.0:
                    c.set(x, y, asph[0])  # 3/4 recessed north pothole wall!
                else:
                    # Sky & white cloud reflection diagonally across clear puddle water
                    band = x + y * 2
                    if 24 <= band <= 29:
                        col = cool[5] if band in (26, 27) else glass[6]
                    elif 30 <= band <= 34:
                        col = glass[5]
                    elif y <= 6:
                        col = blue[3]
                    else:
                        col = glass[4] if (x + y) % 2 == 0 else blue[4]
                    c.set(x, y, col)

    # Crisp sky/cloud specular sparkles & gentle concentric raindrop ripple ring
    c.set(13, 7, white[6]); c.set(14, 7, white[6]); c.set(12, 8, white[6])
    # Tiny ripple oval around (16, 9)
    for rx, ry in [(15, 9), (17, 9), (16, 8), (16, 10)]:
        c.set(rx, ry, glass[6])

    # 3) Floating Autumn Leaves (Momiji crimson maple + Golden ginkgo + damp edge leaf)
    # (a) Crimson maple leaf floating at (8..10, y=6..8)
    c.set(9, 6, red[4])
    c.hline(8, 10, 7, maple[4])
    c.set(9, 7, red[5])
    c.set(8, 8, blue[2]); c.set(9, 8, maple[3]); c.set(10, 8, glass[6])  # water meniscus glint!

    # (b) Golden-amber ginkgo leaf floating on right lobe (19..22, y=7..9)
    c.set(20, 7, yellow[5]); c.set(21, 7, yellow[4])
    c.set(19, 8, orange[4]); c.set(20, 8, yellow[5]); c.set(21, 8, orange[3])
    c.set(20, 9, blue[2]); c.set(22, 8, glass[6])  # dark reflection + ripple highlight

    # (c) Damp russet leaf stuck to wet asphalt rim at (25..27, y=5..6)
    c.set(25, 5, orange[4]); c.set(26, 5, red[3])
    c.set(26, 6, maple[2]); c.set(27, 6, asph[0])

    # (d) Tiny fallen yellow petal/leaf near lower-left curb (6..7, y=10..11)
    c.set(6, 10, yellow[4]); c.set(7, 11, orange[3])

    return c.save("jp-j02-asphalt-puddle-lf")


# ==============================================================================
# 7. jp-j02-roadside-weeds-fl (32x16, 2x1, Form-Class C)
# Natural Japanese countryside curb tuft of bright yellow dandelions,
# white daisies, and feathery green foxtail grass.
# ==============================================================================
def gen_roadside_weeds_fl():
    c = Canvas(32, 16)
    fol = P["foliage"]
    lawn = P["lawn"]
    moss = P["moss"]
    green = P["green"]
    soil = P["soil"]
    yellow = P["yellow"]
    orange = P["orange"]
    white = P["white"]
    cool = P["coolwhite"]
    pink = P["pink"]

    # 1) Organic grounded soil/moss base crumbs & deep foliage root shadow (y=12..15)
    c.hline(3, 28, 14, fol[0])
    c.hline(5, 26, 15, soil[0])
    for sx, sy, scol in [
        (4, 14, soil[2]), (8, 14, moss[1]), (13, 15, soil[1]),
        (18, 14, moss[2]), (23, 14, soil[2]), (27, 14, soil[1]),
    ]:
        c.set(sx, sy, scol)

    # Low basal rosettes & dense dark-green under-leaves (y=9..13, x=2..29)
    for x in range(3, 29):
        top_y = 10 if (x % 5 in (1, 2, 3)) else 11
        for y in range(top_y, 14):
            col = fol[1] if y == 13 else (fol[2] if (x + y) % 2 == 0 else lawn[2])
            c.set(x, y, col)

    # Serrated dandelion basal leaves radiating outward near left & center
    leaves = [
        (5, 13, 2, 10, lawn[4]), (6, 12, 3, 8, fol[4]),
        (9, 12, 8, 7, fol[5]), (11, 12, 13, 8, lawn[4]),
        (15, 13, 14, 7, fol[3]), (17, 12, 16, 5, fol[4]),
        (20, 12, 22, 6, lawn[3]), (24, 12, 26, 8, fol[4]),
        (26, 13, 29, 10, lawn[4]),
    ]
    for x0, y0, x1, y1, lcol in leaves:
        c.line(x0, y0, x1, y1, lcol)
        c.set(x1, y1, fol[5])

    # 2) Feathery Green Foxtail Grass Plumes (エノコログサ / 강아지풀) arching in center-right!
    # Plume 1 arching left-up at x=15..17, y=2..5
    c.line(17, 11, 16, 4, lawn[3])
    for px, py, pc in [
        (15, 2, fol[6]), (16, 2, moss[5]), (14, 3, fol[6]), (15, 3, lawn[5]),
        (16, 3, fol[4]), (14, 4, moss[4]), (15, 4, fol[5]),
    ]:
        c.set(px, py, pc)

    # Plume 2 arching right-up at x=19..22, y=3..6
    c.line(18, 12, 20, 5, fol[4])
    for px, py, pc in [
        (20, 3, fol[6]), (21, 3, moss[5]), (20, 4, lawn[5]), (21, 4, fol[6]),
        (22, 4, moss[4]), (21, 5, fol[5]), (22, 5, moss[5]),
    ]:
        c.set(px, py, pc)

    # 3) Bright Yellow Dandelions (タンポポ) + 1 Fluffy White Seed Puffball!
    # Dandelion 1 (left prominent: cx=6, cy=7)
    c.vline(6, 8, 12, green[3])
    c.hline(5, 7, 6, yellow[5])
    c.hline(5, 7, 7, yellow[4])
    c.set(6, 7, orange[4])  # warm golden core
    c.set(6, 8, fol[3])     # green calyx cup

    # Dandelion 2 (lower left-center: cx=10, cy=9)
    c.vline(10, 10, 13, fol[4])
    c.set(9, 9, yellow[5]); c.set(10, 9, orange[4]); c.set(11, 9, yellow[4])
    c.set(10, 8, yellow[5])

    # Fluffy White Dandelion Seed Puffball (綿毛) at (12..13, y=4..5)!
    c.vline(12, 6, 11, moss[3])
    c.set(12, 4, white[6]); c.set(13, 4, cool[4])
    c.set(11, 5, cool[5]); c.set(12, 5, cool[3]); c.set(13, 5, white[6])

    # Dandelion 3 (right side: cx=28, cy=8)
    c.line(26, 12, 28, 9, fol[4])
    c.set(27, 8, yellow[5]); c.set(28, 8, orange[4]); c.set(29, 8, yellow[4])
    c.set(28, 7, yellow[5])

    # 4) Delicate White Wild Daisies / Harujion (ハルジオン / 개망초) cluster on right (x=22..27, y=4..10)
    # Tall daisy 1 at (24, 5)
    c.vline(24, 6, 12, green[2])
    c.set(24, 4, white[6]); c.set(23, 5, white[6]); c.set(25, 5, pink[5])
    c.set(24, 6, cool[4]); c.set(24, 5, yellow[4])  # yellow center + faint pink-white petals!

    # Daisy 2 at (26, 10)
    c.set(26, 9, white[6]); c.set(25, 10, white[6]); c.set(27, 10, cool[5])
    c.set(26, 10, yellow[4])

    # Tiny daisy bud on far left (3, 9)
    c.set(3, 9, white[6]); c.set(4, 9, yellow[4])

    return c.save("jp-j02-roadside-weeds-fl")


# ==============================================================================
# 8. jp-j02-trail-milepost-st (16x32, 1x2, Form-Class C)
# Weathered mossy carved-granite Edo/Showa roadside directional stone marker
# (doshirube) flanked by tiny wild ferns.
# ==============================================================================
def gen_trail_milepost_st():
    c = Canvas(16, 32)
    stone = P["stone"]
    conc = P["concrete"]
    asph = P["asphalt"]
    moss = P["moss"]
    fol = P["foliage"]
    midori = P["midori"]
    lawn = P["lawn"]
    soil = P["soil"]
    brick = P["brick"]

    # 1) Ground contact shadow & mossy earth pedestal base (y=26..30, x=1..14)
    c.hline(2, 14, 30, asph[0])
    c.hline(1, 14, 29, asph[0])
    c.hline(3, 12, 28, soil[1])
    c.hline(2, 13, 29, fol[0])

    # Back wild fern fronds behind the granite pillar (y=20..27)
    # Left arching fern fronds (x=1..4)
    c.line(4, 27, 1, 22, fol[3])
    c.set(1, 21, fol[5]); c.set(2, 22, lawn[4]); c.set(2, 24, fol[4])
    c.line(4, 28, 1, 25, fol[2])
    c.set(1, 24, midori[5]); c.set(2, 26, fol[4])

    # Right arching fern fronds (x=11..14)
    c.line(11, 27, 14, 22, fol[2])
    c.set(14, 21, fol[5]); c.set(13, 22, lawn[4]); c.set(13, 24, fol[3])
    c.line(11, 28, 14, 26, fol[1])
    c.set(14, 25, midori[4]); c.set(12, 25, fol[4])

    # 2) Carved Granite Doshirube (道標) Stone Pillar (x=4..11, y=5..28)
    # 3/4 Chiseled Pyramidal Top Cap (y=5..9: 5px deep 3/4 top cap!)
    c.hline(6, 9, 5, stone[0])
    c.hline(5, 10, 6, stone[6])          # bright sunlit apex facet
    c.hline(4, 11, 7, stone[5])          # upper 3/4 sloped stone cap plane
    c.set(10, 7, stone[3]); c.set(11, 7, stone[1])
    c.hline(4, 11, 8, stone[5])          # lower 3/4 cap plane
    c.set(9, 8, stone[4]); c.set(10, 8, stone[2]); c.set(11, 8, stone[0])
    # Crisp 3/4 front eave edge of stone cap (y=9) + 1px shadow lip (y=10)
    c.hline(4, 10, 9, stone[6])
    c.set(11, 9, stone[1])
    c.hline(4, 11, 10, stone[1])

    # Velvety green moss patch resting on right/left cap shoulder (y=7..9)
    c.set(5, 7, moss[4]); c.set(6, 7, moss[3]); c.set(5, 8, moss[3])
    c.set(9, 9, moss[2]); c.set(10, 9, moss[1])

    # Vertical Granite Pillar Shaft (x=4..11, y=11..28)
    # Strict vertical side outlines: x=4 left edge, x=5..9 front carved face, x=10..11 shaded right chamfer
    for y in range(11, 29):
        c.set(4, y, stone[2] if y < 24 else moss[1])
        for x in range(5, 10):
            # Coarse weathered Edo/Showa granite speckle
            if (x * 3 + y * 5) % 7 == 0:
                col = conc[4]
            elif (x + y) % 4 == 0:
                col = stone[4]
            else:
                col = stone[5] if y < 21 else stone[4]
            c.set(x, y, col)
        c.set(10, y, stone[2] if y < 23 else moss[1])
        c.set(11, y, stone[0])

    # Faded vermilion-red directional pointer mark / Jizo seal carved near top (x=6..8, y=12..13)
    c.hline(6, 8, 12, brick[4])
    c.set(6, 13, brick[3])  # pointing left arrow tip

    # Deeply Chiseled Vertical Kanji Inscription Column down front center (x=7..8, y=15..24)
    # Crisp dark incised character strokes + 1px lit stone bevel for authentic carved depth
    kanji_rows = [
        (15, True, True),
        (16, False, True),
        (17, True, True),
        (19, True, False),
        (20, True, True),
        (21, False, True),
        (23, True, True),
        (24, True, False),
    ]
    for ky, left_on, right_on in kanji_rows:
        if left_on:
            c.set(7, ky, stone[1])
        if right_on:
            c.set(8, ky, stone[2])
        c.set(7, ky + 1, stone[6] if ky < 23 else stone[5])

    # Damp green moss creeping up the lower granite base & foreground pebble/fern tips (y=24..28)
    moss_pixels = [
        (5, 25, moss[3]), (6, 26, moss[4]), (5, 27, moss[3]), (6, 27, moss[2]),
        (7, 27, moss[3]), (8, 26, moss[2]), (9, 25, moss[3]), (9, 27, moss[2]),
        (5, 28, moss[1]), (6, 28, lawn[2]), (8, 28, moss[1]), (10, 27, moss[1]),
    ]
    for mx, my, mcol in moss_pixels:
        c.set(mx, my, mcol)

    # Tiny foreground wild fern tips overlapping base corners
    c.set(3, 27, fol[5]); c.set(4, 28, lawn[4])
    c.set(11, 28, fol[3]); c.set(12, 27, fol[4])

    return c.save("jp-j02-trail-milepost-st")


# ==============================================================================
# 9. jp-j02-roadwork-drum-cn (32x32, 2x2, Form-Class C)
# Small rural Japanese road-repair cluster: weathered striped drum,
# two crimson safety cones, and amber battery flasher.
# ==============================================================================
def gen_roadwork_drum_cn():
    c = Canvas(32, 32)
    asph = P["asphalt"]
    steel = P["steel"]
    kuro = P["kuro"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    maple = P["maple"]
    white = P["white"]
    cool = P["coolwhite"]
    cream = P["cream"]
    brick = P["brick"]
    straw = P["straw"]
    wood = P["wood"]

    # 1) Grounded contact shadows for drum, sandbag, and twin cones
    c.fill_ellipse(10.5, 24.5, 7.5, 3.2, asph[0])
    c.fill_ellipse(24.0, 22.0, 5.2, 2.5, asph[0])
    c.fill_ellipse(20.0, 27.5, 5.8, 2.5, asph[0])

    # ------------------------------------------------------------------
    # A) Weathered Striped Roadwork Steel Drum (left-back: x=3..16, y=4..24)
    # ------------------------------------------------------------------
    # Cylindrical Drum Body (x=3..16, y=7..23)
    for y in range(7, 24):
        # Curved bottom contour of cylinder at y=22..23
        x0, x1 = (4, 15) if y == 23 else (3, 16)
        # Japanese orange-and-white reflective hazard bands on drum
        in_orange_band = (9 <= y <= 12) or (17 <= y <= 20)
        is_rib = y in (13, 17)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = brick[0] if in_orange_band else steel[1]
            elif is_rib:
                # Raised horizontal steel rolling hoop rib!
                col = steel[5] if x < 10 else (steel[3] if x < 14 else steel[1])
            elif in_orange_band:
                if x <= 6:
                    col = orange[4]
                elif x <= 11:
                    col = orange[3]
                elif x <= 14:
                    col = red[2]
                else:
                    col = brick[1]
            else:
                # Weathered white reflective band
                if x <= 6:
                    col = white[6]
                elif x <= 11:
                    col = cream[5]
                elif x <= 14:
                    col = cool[2]
                else:
                    col = steel[2]
            c.set(x, y, col)

    # Gritty rust streaks & chipped paint dents on steel drum
    for rx, ry, rcol in [
        (7, 11, brick[3]), (8, 12, brick[2]), (8, 14, brick[3]),
        (12, 15, brick[3]), (13, 16, wood[2]), (6, 20, brick[2]),
        (11, 21, brick[3]), (9, 22, brick[2]),
    ]:
        c.set(rx, ry, rcol)

    # 3/4 Elliptical Recessed Steel Drum Top Lid (x=3..16, y=4..9 — 6px deep ellipse cap!)
    c.fill_ellipse(9.5, 6.5, 6.6, 2.7, steel[4])
    c.fill_ellipse(9.5, 6.6, 5.4, 1.9, steel[2])  # recessed inner lid pan
    # Top outer rim highlight & front lip highlight
    c.hline(6, 13, 4, steel[5])
    c.hline(5, 14, 8, steel[6])
    c.hline(6, 13, 9, steel[1])
    # Bung plug cap & rust stain pooled in recessed top lid
    c.set(7, 6, steel[6]); c.set(7, 7, steel[1])
    c.set(11, 7, brick[3]); c.set(12, 7, orange[2])

    # Weighted Tan Sandbag (土嚢袋) leaning against drum front-left base (x=2..9, y=22..26)
    c.fill_ellipse(5.5, 24.3, 3.8, 2.0, straw[2])
    c.hline(3, 7, 23, straw[4])
    c.hline(4, 7, 24, straw[3])
    c.hline(3, 8, 25, straw[1])
    c.set(8, 24, wood[2])  # tied sack neck

    # ------------------------------------------------------------------
    # B) Back-Right Crimson Safety Cone (x=21..28, y=10..22)
    # ------------------------------------------------------------------
    # 3/4 Square Red Rubber Base Flange (x=20..29, y=20..22)
    c.hline(21, 28, 20, red[3])
    c.hline(20, 29, 21, red[4])
    c.hline(20, 29, 22, maple[1])
    # Tapered Cone Body (y=10..20, center x=24.5)
    for y in range(10, 21):
        half = 0.7 + (y - 10) * 0.25
        x0 = int(round(24.5 - half))
        x1 = int(round(24.5 + half))
        reflective = 13 <= y <= 15
        for x in range(x0, x1 + 1):
            if reflective:
                col = white[6] if x <= 24 else (cool[4] if x == 25 else cool[2])
            else:
                col = red[4] if x <= 24 else (red[3] if x <= 25 else maple[2])
            c.set(x, y, col)

    # Diagonal Yellow-and-Black Tiger Bar (トラバー) bridging Drum -> Back Cone -> Front Cone!
    c.line(13, 14, 24, 12, yellow[4])
    for bx in range(13, 25):
        by = 14 - (bx - 13) * 2 // 11
        col = yellow[5] if (bx % 3 != 0) else kuro[1]
        c.set(bx, by, col)
        c.set(bx, by + 1, yellow[3] if (bx % 3 != 0) else kuro[0])

    # ------------------------------------------------------------------
    # C) Front-Center Crimson Safety Cone + Glowing Amber Battery Flasher!
    #    (Cone at x=15..24, y=15..28; Amber Flasher mounted on top y=10..15!)
    # ------------------------------------------------------------------
    # 3/4 Square Rubber Base Flange (x=15..25, y=25..28)
    c.hline(16, 24, 25, red[3])
    c.hline(15, 25, 26, red[4])
    c.hline(15, 25, 27, red[2])
    c.hline(16, 24, 28, maple[0])

    # Tapered Front Cone Body (y=15..26, center x=20)
    for y in range(15, 27):
        half = 0.9 + (y - 15) * 0.26
        x0 = int(round(20.0 - half))
        x1 = int(round(20.0 + half))
        reflective = 18 <= y <= 20
        for x in range(x0, x1 + 1):
            if reflective:
                col = white[6] if x < 20 else (cool[5] if x == 20 else cool[2])
            else:
                col = red[5] if x < 20 else (red[3] if x <= 21 else maple[2])
            c.set(x, y, col)

    # Glowing Amber Battery Roadwork Flasher (工事灯) mounted on cone apex (x=18..21, y=9..15)!
    # Yellow cylindrical battery collar fitted onto cone top (x=19..21, y=14..15)
    c.hline(19, 21, 14, yellow[4])
    c.hline(19, 21, 15, orange[3])
    # Compact circular red-rimmed amber beacon lens (x=18..21, y=10..13) + metal wire bail (y=9)
    c.hline(19, 20, 9, steel[5])
    c.hline(19, 20, 10, red[3])
    c.hline(18, 21, 11, orange[5])
    c.hline(18, 21, 12, orange[4])
    c.hline(19, 20, 13, red[3])
    # Bright glowing amber-yellow core + white specular glint
    c.set(19, 11, white[6]); c.set(20, 11, yellow[5])
    c.set(19, 12, yellow[5]); c.set(20, 12, orange[5])

    return c.save("jp-j02-roadwork-drum-cn")


# ==============================================================================
# 10. jp-j02-dumped-tire-box (32x16, 2x1, Form-Class C)
# Gritty roadside micro-detail: mossy discarded black car tire leaning against
# a slumped rain-soaked cardboard carton.
# ==============================================================================
def gen_dumped_tire_box():
    c = Canvas(32, 16)
    asph = P["asphalt"]
    kuro = P["kuro"]
    cedar = P["cedar"]
    earth = P["earth"]
    wood = P["wood"]
    dwood = P["darkwood"]
    soil = P["soil"]
    cream = P["cream"]
    moss = P["moss"]
    fol = P["foliage"]
    lawn = P["lawn"]
    glass = P["glass"]
    red = P["red"]
    blue = P["blue"]

    # 1) Ground contact shadow & damp ditch weeds (y=13..15)
    c.hline(3, 29, 14, asph[0])
    c.hline(5, 28, 15, asph[0])

    # Back grass tufts peeking behind carton & tire
    c.vline(15, 2, 5, fol[3]); c.set(14, 2, lawn[4])
    c.vline(29, 8, 13, fol[3]); c.set(30, 9, fol[4])

    # ------------------------------------------------------------------
    # A) Right: Slumped Rain-Soaked Corrugated Cardboard Carton (x=15..29, y=4..14)
    # ------------------------------------------------------------------
    # 3/4 Slumped Top & Collapsed Wet Flaps (x=15..28, y=4..8)
    c.rect(16, 4, 27, 8, wood[1])  # dark hollow interior gap between sagging flaps!
    # Left/back upper flap (dry lighter kraft tan: cedar[4..5])
    c.hline(16, 22, 4, cedar[5])
    c.hline(15, 21, 5, cedar[4])
    c.hline(15, 20, 6, earth[3])
    # Right folded flap slumped inward (y=5..8, x=22..28)
    c.hline(23, 28, 5, cedar[4])
    c.hline(22, 28, 6, earth[3])
    c.hline(21, 28, 7, earth[2])
    # Front drooping cardboard edge & peeling packing tape strip (y=7..8)
    c.hline(16, 28, 8, cedar[5])
    c.set(21, 8, wood[1]); c.set(22, 8, wood[2])  # soggy dent dip in middle!
    # Peeling beige vinyl packing tape dangling off front edge
    c.hline(19, 24, 7, cream[4])
    c.set(23, 9, cream[5]); c.set(23, 10, cream[3])

    # Slumped Vertical Front & Shaded Right Side of Carton (x=15..29, y=9..13)
    # Upper half dry kraft brown (cedar[3..4]), bottom half dark water-soaked brown (wood[1..2])!
    for y in range(9, 14):
        wet = y >= 11
        for x in range(15, 29):
            if x >= 26:
                # Shaded right face edge of slumped box
                col = dwood[2] if wet else wood[2]
            elif wet:
                # Rain-soaked dark wicking stain line (irregular height!)
                col = wood[2] if (x + y) % 2 == 0 else dwood[3]
            else:
                col = cedar[3] if x < 23 else earth[2]
            c.set(x, y, col)
        # Irregular wet capillary line at y=10
        if y == 10:
            for wx in (17, 18, 21, 22, 25):
                c.set(wx, 10, wood[2])

    # Faded red/blue shipping print mark on front of carton
    c.set(18, 9, red[3]); c.set(19, 9, red[2])
    c.set(24, 10, blue[2]); c.set(25, 10, blue[1])
    # Buckled soggy bottom crease (y=13..14)
    c.hline(16, 27, 13, dwood[2])
    c.hline(18, 26, 14, dwood[1])

    # ------------------------------------------------------------------
    # B) Left: Mossy Discarded Black Car Tire leaning in 3/4 against box!
    #    (x=3..17, y=2..14 — tilted 3/4 torus, zero #000000, using kuro[0..4] & asphalt)
    # ------------------------------------------------------------------
    # Back/upper-left thick rubber tread shoulder + front tilted sidewall face
    for y in range(2, 15):
        for x in range(3, 18):
            # Tilted ellipse coordinates (leaning right against the box)
            dx = (x - 10.2) + (y - 8.2) * 0.22
            dy = (y - 8.2) - (x - 10.2) * 0.14
            # Outer tire profile (rx=6.4, ry=5.8) and inner rim hole (rx=2.8, ry=2.4)
            d_out = (dx / 6.4) ** 2 + (dy / 5.8) ** 2
            # Offset tread thickness to upper-left for 3/4 volume!
            d_tread = ((dx + 1.1) / 6.3) ** 2 + ((dy + 0.7) / 5.7) ** 2
            d_hole = ((dx - 0.5) / 2.7) ** 2 + ((dy - 0.3) / 2.4) ** 2

            if d_tread <= 1.0 and d_out > 0.90 and (dx + dy < 2.6):
                # 3/4 Thick Tire Tread Band with rugged diagonal tread grooves!
                groove = (x + y) % 3 == 0
                col = kuro[1] if groove else (kuro[5] if y < 7 else kuro[4])
                c.set(x, y, col)
            elif d_out <= 1.0:
                if d_hole <= 1.0:
                    # Hollow inside of tire! Deep shadow + stagnant rainwater puddle at bottom!
                    if y >= 9 and 9 <= x <= 12:
                        c.set(x, y, glass[5] if (x == 10 and y == 9) else glass[3])
                    else:
                        c.set(x, y, kuro[0])
                elif d_hole <= 1.55:
                    # Crisp raised inner tire bead ring so donut hole reads clearly at 1x!
                    c.set(x, y, kuro[4] if y < 9 else kuro[2])
                else:
                    # Smooth rubber sidewall shading
                    if y <= 5:
                        col = kuro[3]
                    elif y <= 10 and x <= 13:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                    c.set(x, y, col)

    # Crisp mossy patches & mud splatters clinging to the dumped tire & damp box corner!
    moss_spots = [
        (5, 11, moss[3]), (6, 12, moss[4]), (7, 12, moss[3]), (8, 13, moss[2]),
        (6, 13, lawn[2]), (13, 12, moss[3]), (14, 13, moss[4]), (15, 13, moss[2]),
        (7, 4, moss[3]), (8, 3, moss[2]),
        (2, 13, fol[3]), (3, 12, lawn[3]), (4, 13, fol[2]),
    ]
    for mx, my, mcol in moss_spots:
        c.set(mx, my, mcol)
    # Dried mud specks on lower tire
    c.set(11, 13, soil[2]); c.set(12, 13, soil[3])

    return c.save("jp-j02-dumped-tire-box")


# ==============================================================================
# 4x Nearest-Neighbor QA Contact Sheet Builder (with 1x Corner Thumbnails)
# ==============================================================================
SPECS = [
    ("jp-j02-bike-rust-ditch", "2x2 (32x32) | Class C", gen_bike_rust_ditch),
    ("jp-j02-trash-net-blue", "2x1 (32x16) | Class C", gen_trash_net_blue),
    ("jp-j02-milk-crates-empty", "2x1 (32x16) | Class C", gen_milk_crates_empty),
    ("jp-j02-vinyl-umbrellas", "1x2 (16x32) | Class C", gen_vinyl_umbrellas),
    ("jp-j02-stray-cats-alley", "2x1 (32x16) | Class C", gen_stray_cats_alley),
    ("jp-j02-asphalt-puddle-lf", "2x1 (32x16) | Class C", gen_asphalt_puddle_lf),
    ("jp-j02-roadside-weeds-fl", "2x1 (32x16) | Class C", gen_roadside_weeds_fl),
    ("jp-j02-trail-milepost-st", "1x2 (16x32) | Class C", gen_trail_milepost_st),
    ("jp-j02-roadwork-drum-cn", "2x2 (32x32) | Class C", gen_roadwork_drum_cn),
    ("jp-j02-dumped-tire-box", "2x1 (32x16) | Class C", gen_dumped_tire_box),
]


def build_preview(paths):
    scale = 4
    cols, rows = 5, 2
    card_w, card_h = 280, 250
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (22, 23, 30, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        font_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception:
        font_title = font_label = font_sub = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02_B10 - Japanese Rural Roadside Storytelling Micro-Props (4x Nearest-Neighbor + 1x Corner QA)",
        fill=(230, 232, 240, 255),
        font=font_title,
    )

    for idx, ((name, meta, _), png_path) in enumerate(zip(SPECS, paths)):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        # Card box
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(33, 35, 46, 255), outline=(66, 70, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        up = sp.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)

        # Center 4x 16px-grid checkerboard stage inside card
        stage_x = cx + (card_w - sw * scale) // 2
        stage_y = cy + (186 - sh * scale) // 2 + 12

        tile_px = 16 * scale
        for ty in range(sh // 16):
            for tx in range(sw // 16):
                chk = (52, 56, 70, 255) if (tx + ty) % 2 == 0 else (45, 48, 61, 255)
                bx0 = stage_x + tx * tile_px
                by0 = stage_y + ty * tile_px
                draw.rectangle([bx0, by0, bx0 + tile_px - 1, by0 + tile_px - 1], fill=chk)

        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sw * scale, stage_y + sh * scale],
            outline=(92, 98, 120, 255),
        )
        sheet.alpha_composite(up, (stage_x, stage_y))

        # 1x Corner Thumbnail (top-right inside card)
        thumb_pad = 6
        tx0 = cx + card_w - sw - thumb_pad * 2 - 8
        ty0 = cy + 8
        draw.rectangle(
            [tx0, ty0, tx0 + sw + thumb_pad * 2, ty0 + sh + thumb_pad * 2],
            fill=(46, 50, 64, 255),
            outline=(86, 92, 114, 255),
        )
        sheet.alpha_composite(sp, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0 - 18, ty0 + 2), "1x", fill=(142, 148, 170, 255), font=font_sub)

        short_name = name.replace("jp-j02-", "")
        draw.text((cx + 12, cy + card_h - 46), f"{idx + 1}. {short_name}", fill=(238, 240, 246, 255), font=font_label)
        draw.text((cx + 12, cy + card_h - 26), meta, fill=(158, 164, 184, 255), font=font_sub)

    sheet.save(PREVIEW_PATH)


def main():
    paths = []
    for name, meta, fn in SPECS:
        p = fn()
        paths.append(p)
        print(f"Generated {p.name} ({meta})")
    build_preview(paths)
    print(f"Saved 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
