#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b10
겨울 스키·눈사람·계절 야외 레저 소품 10종
1-Pass Blank-Slate Pixel Art Generator (fable-city.json 100% locked, binary alpha, 0 pure black)
"""

import json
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
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            rgba = (rgb[0], rgb[1], rgb[2], 255)
            cols.append(rgba)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col):
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[x, y] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, col):
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col):
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def outline_nonzero(self, col, x0=0, y0=0, x1=None, y1=None):
        """Add 4-neighbor dark outline only around existing opaque pixels in region."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        to_set = []
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if self.get(x, y)[3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if self.get(x + dx, y + dy)[3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.set(x, y, col)

    def save(self, out_path: Path):
        # Final assertion check
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Illegal RGB {(r,g,b)} at ({x},{y})"
        self.img.save(out_path, "PNG")


# ==============================================================================
# 1. mo2k-c14-ski-rack-lodge (3x3 = 48x48, Form-Class C)
# Timber alpine ski-lodge outdoor rack lined with colorful racing skis, poles, and graphic snowboards
# ==============================================================================
def make_ski_rack_lodge() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = P["ink"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    red = P["red"]
    blu = P["blue"]
    yel = P["yellow"]
    ora = P["orange"]
    tea = P["teal"]
    pnk = P["pink"]
    nav = P["navy"]
    fol = P["foliage"]

    # Ground snow patches & contact shadows (Class C front/back depth offset)
    c.ellipse(24, 43, 21, 3.2, ink[0])
    c.ellipse(10, 44, 6, 1.8, cw[2])
    c.ellipse(10, 43, 5, 1.3, cw[4])
    c.ellipse(38, 44, 6, 1.8, cw[2])
    c.ellipse(38, 43, 5, 1.3, cw[4])
    c.rect(5, 42, 43, 44, ink[0])

    # Rear base bar & rear A-frame legs (darker & 4px higher for Class C 3/4 depth)
    c.rect(7, 37, 40, 39, dw[1])
    c.hline(7, 40, 37, wood[2])
    # Left & right rear angled timber struts
    for i in range(22):
        yl = 38 - i
        xl = 6 + (i // 5)
        xr = 39 - (i // 5)
        c.rect(xl, yl, xl + 2, yl, dw[2])
        c.set(xl, yl, wood[2])
        c.rect(xr, yl, xr + 2, yl, dw[2])
        c.set(xr, yl, wood[2])

    # Rear upper support rail
    c.rect(6, 17, 41, 19, dw[2])
    c.hline(6, 41, 17, wood[3])

    # Bottom wooden snow trough / base deck between front & rear skids (3/4 top visible)
    c.rect(6, 38, 41, 42, wood[2])
    c.hline(6, 41, 38, cedar[4])
    c.hline(6, 41, 39, cedar[3])
    c.hline(6, 41, 40, wood[3])
    c.hline(6, 41, 42, dw[0])

    # Front base skids (left x=4..8, right x=39..43, extending forward to y=45)
    for sx in (4, 39):
        c.rect(sx, 39, sx + 4, 44, dw[1])
        c.rect(sx + 1, 39, sx + 3, 41, cedar[5])  # 3px 3/4 top face of timber skid
        c.hline(sx + 1, sx + 3, 42, cedar[3])
        c.hline(sx + 1, sx + 3, 43, wood[2])
        c.set(sx + 2, 39, wh[5])  # tiny snow tuft on skid nose

    # --- SKIS & SNOWBOARDS RESTING AGAINST THE RACK (drawn before front crossbar overlap) ---

    # Pair 1: Crimson & White Racing Skis (x=10..15, y=5..41)
    for idx, sx in enumerate((10, 13)):
        # Tip curve
        c.set(sx + 1, 5, red[1])
        c.hline(sx, sx + 1, 6, red[4])
        c.set(sx + 2, 6, red[1])
        # Ski body
        for y in range(7, 41):
            c.set(sx, y, red[4] if y % 7 not in (3, 4) else wh[6])
            c.set(sx + 1, y, red[3] if y % 7 not in (3, 4) else wh[4])
            c.set(sx + 2, y, red[0])
        # Racing tip graphic
        c.hline(sx, sx + 1, 9, wh[6])
        c.hline(sx, sx + 1, 10, yel[4])
        # Ski binding at y=23..28
        c.rect(sx, 23, sx + 1, 28, kr[1])
        c.set(sx, 24, st[5])
        c.set(sx, 27, st[4])
        c.set(sx + 1, 25, red[4])

    # Pair 2: Cobalt Blue & Gold Slalom Skis (x=17..22, y=6..41)
    for sx in (17, 20):
        c.set(sx + 1, 6, blu[1])
        c.hline(sx, sx + 1, 7, blu[4])
        c.set(sx + 2, 7, blu[0])
        for y in range(8, 41):
            stripe = (y in (11, 12, 33, 34))
            c.set(sx, y, yel[4] if stripe else blu[4])
            c.set(sx + 1, y, yel[3] if stripe else blu[3])
            c.set(sx + 2, y, blu[0])
        # Binding
        c.rect(sx, 24, sx + 1, 29, kr[1])
        c.set(sx, 25, st[5])
        c.set(sx + 1, 27, yel[4])

    # Snowboard 1: Teal, Pink & White Alpine Mountain Graphic Board (x=24..30, y=7..41)
    bx = 24
    # Rounded nose (y=7..9)
    c.hline(bx + 2, bx + 4, 7, tea[1])
    c.hline(bx + 1, bx + 5, 8, tea[4])
    c.set(bx, 8, tea[1])
    c.set(bx + 6, 8, tea[1])
    for y in range(9, 40):
        c.set(bx, y, tea[0])
        c.set(bx + 6, y, tea[0])
        for dx in range(1, 6):
            # Mountain chevron & pink diagonal graphic
            if 12 <= y <= 17 and abs(dx - 3) <= (y - 12):
                col = wh[6] if dx <= 3 else cw[4]
            elif 17 < y <= 21 and (dx + y) % 3 == 0:
                col = pnk[4]
            elif 29 <= y <= 33:
                col = pnk[4] if dx <= 3 else pnk[3]
            else:
                col = tea[4] if dx <= 2 else (tea[3] if dx <= 4 else tea[2])
            c.set(bx + dx, y, col)
    c.hline(bx + 1, bx + 5, 40, tea[1])
    # Twin snowboard bindings (y=19..22 and y=31..34)
    for by in (19, 31):
        c.rect(bx + 1, by, bx + 5, by + 2, kr[1])
        c.hline(bx + 1, bx + 4, by, st[4])
        c.set(bx + 2, by + 1, pnk[4])
        c.set(bx + 4, by + 1, kr[3])

    # Snowboard 2: Sunset Orange & Navy Pro Freestyle Board (x=32..38, y=8..41)
    bx2 = 32
    c.hline(bx2 + 2, bx2 + 4, 8, nav[1])
    c.hline(bx2 + 1, bx2 + 5, 9, ora[4])
    c.set(bx2, 9, nav[0])
    c.set(bx2 + 6, 9, nav[0])
    for y in range(10, 40):
        c.set(bx2, y, nav[0])
        c.set(bx2 + 6, y, nav[0])
        for dx in range(1, 6):
            if 13 <= y <= 18:
                col = yel[4] if (dx + y) % 2 == 0 else ora[4]
            elif 24 <= y <= 29:
                col = nav[3] if dx <= 3 else nav[2]
            else:
                col = ora[4] if dx <= 2 else (ora[3] if dx <= 4 else ora[2])
            c.set(bx2 + dx, y, col)
    c.hline(bx2 + 1, bx2 + 5, 40, nav[0])
    for by in (20, 32):
        c.rect(bx2 + 1, by, bx2 + 5, by + 2, kr[1])
        c.hline(bx2 + 1, bx2 + 4, by, st[5])
        c.set(bx2 + 3, by + 1, yel[4])

    # --- FRONT TIMBER POSTS & NOTCHED FRONT RACK BAR ---
    # Left & Right front upright posts (x=5..7 and x=40..42, y=14..42)
    for px in (5, 40):
        c.rect(px, 15, px + 2, 41, wood[2])
        c.vline(px, 15, 41, dw[1])
        c.vline(px + 1, 15, 41, cedar[4])
        c.vline(px + 2, 15, 41, wood[1])
        # Snow cap on post top (3/4 top cap)
        c.rect(px, 13, px + 2, 14, wh[6])
        c.set(px + 2, 14, cw[3])

    # Front notched horizontal retainer bar (y=20..22, wrapping across front with subtle snow dust)
    c.rect(5, 20, 42, 22, wood[1])
    c.hline(5, 42, 20, cedar[5])  # sunlit 3/4 top edge of crossbar
    c.hline(5, 42, 21, cedar[3])
    c.hline(5, 42, 22, dw[1])
    # Snow resting on empty segments of crossbar
    for sx in (6, 7, 8, 9, 16, 23, 31, 39, 40, 41):
        c.set(sx, 19, wh[6])
    # Iron bolt heads on posts
    c.set(6, 21, st[4])
    c.set(41, 21, st[4])

    # Ski poles hanging from left timber peg (x=2..5, y=18..41)
    c.hline(2, 5, 19, dw[2])
    c.set(2, 18, cedar[5])
    # Twin aluminum poles + wrist straps + snow baskets
    for px, grip_c in ((2, red[4]), (4, blu[4])):
        c.vline(px, 18, 21, kr[1])
        c.set(px, 19, grip_c)
        c.vline(px, 22, 40, st[4])
        c.hline(px - 1, px + 1, 38, kr[1])  # snow basket
        c.set(px, 41, st[2])

    # Small Alpine Lodge Plaque on right post ("SKI" / green pine icon, x=38..45, y=12..18)
    c.rect(38, 11, 45, 17, dw[1])
    c.rect(39, 12, 44, 16, P["cream"][5])
    # Tiny green pine tree icon inside sign
    c.set(41, 12, fol[3])
    c.hline(40, 42, 13, fol[4])
    c.hline(40, 43, 14, fol[2])
    c.set(41, 15, wood[2])
    # Snow tuft atop sign
    c.hline(39, 44, 10, wh[6])
    c.set(44, 11, cw[4])

    return c


# ==============================================================================
# 2. mo2k-c14-snowman-scarf (2x2 = 32x32, Form-Class C)
# Jolly plump winter snowman wearing a crimson knit scarf, carrot nose, and bucket hat beside a wooden sled
# ==============================================================================
def make_snowman_scarf() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = P["ink"]
    cw = P["coolwhite"]
    wh = P["white"]
    red = P["red"]
    ora = P["orange"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    crm = P["cream"]
    nav = P["navy"]

    # Ground snow base & contact shadow under snowman + sled
    c.ellipse(11, 28, 9.5, 2.8, cw[0])
    c.ellipse(23, 27, 7.5, 2.5, ink[0])
    c.ellipse(11, 28, 8.5, 2.2, cw[2])
    c.ellipse(9, 28, 6.0, 1.5, cw[4])

    # --- WOODEN TOBOGGAN SLED on right (x=17..30, y=19..28, 3/4 view) ---
    # Snow under sled runners
    c.hline(18, 29, 28, cw[3])
    c.hline(19, 28, 27, ink[0])
    # Bright curved steel runner blade + front curl hook (x=18..30)
    c.hline(18, 28, 27, st[4])
    c.set(18, 26, st[3])
    c.set(29, 26, st[5])
    c.set(30, 24, st[6])
    c.set(30, 25, st[4])
    c.set(29, 23, red[4])  # crimson pull rope tied to front curl!
    c.set(28, 24, red[3])
    # Vertical iron runner knees/struts with open daylight gap between runner & deck!
    for rx in (20, 26):
        c.vline(rx, 24, 26, st[2])
        c.set(rx + 1, 25, kr[0])
    # Open under-sled shadow gap at x=22..25, y=25..26
    c.hline(21, 25, 26, ink[0])
    # 3/4 Slatted Cedar Sled Deck (y=19..23, 5px deep top plane showing 3 distinct slats!)
    c.hline(18, 28, 19, dw[1])
    c.hline(18, 28, 20, cedar[6])  # back cedar slat
    c.hline(18, 28, 21, cedar[4])  # middle cedar slat (separated by cross-cleat ticks)
    c.set(20, 21, dw[2])
    c.set(26, 21, dw[2])
    c.hline(18, 29, 22, cedar[5])  # front cedar slat
    c.hline(18, 29, 23, wood[2])   # front wood thickness edge
    c.hline(18, 28, 24, dw[0])

    # --- PLUMP SNOWMAN on left-center (x=2..19, y=3..28) ---
    # Twig arms (drawn behind/beside upper torso)
    # Left twig arm (x=1..5, y=13..16)
    c.line(5, 16, 1, 13, dw[2])
    c.set(2, 12, dw[3])
    c.set(1, 15, dw[1])
    # Right twig arm reaching cheerfully toward sled (x=16..21, y=13..16)
    c.line(16, 16, 21, 13, dw[2])
    c.set(20, 12, dw[3])
    c.set(21, 14, dw[1])

    # Lower plump snowball body (cx=11, cy=22, rx=7.2, ry=6.0)
    for y in range(15, 29):
        for x in range(3, 19):
            nx = (x - 11.0) / 7.2
            ny = (y - 22.0) / 6.0
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.78:
                    col = cw[0] if (x > 11 or y > 23) else cw[1]
                else:
                    # Top-left sunlight shading
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.35:
                        col = wh[6]
                    elif light > 0.05:
                        col = wh[5]
                    elif light > -0.25:
                        col = cw[4]
                    elif light > -0.52:
                        col = cw[3]
                    else:
                        col = cw[2]
                c.set(x, y, col)

    # Upper head snowball (cx=11, cy=12.5, rx=5.3, ry=4.8)
    for y in range(7, 18):
        for x in range(5, 17):
            nx = (x - 11.0) / 5.3
            ny = (y - 12.5) / 4.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.74:
                    col = cw[0] if (x > 12 or y > 14) else cw[1]
                else:
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.30:
                        col = wh[6]
                    elif light > 0.0:
                        col = wh[5]
                    elif light > -0.30:
                        col = cw[4]
                    else:
                        col = cw[2]
                c.set(x, y, col)

    # Inverted Crimson/Navy Tin Bucket Hat on head (3/4 view with elliptical top cap! y=2..9)
    # Hat brim/lip sitting on snow head
    c.hline(7, 15, 8, nav[0])
    c.hline(6, 15, 7, nav[2])
    # Bucket body tapering slightly upward (inverted pail: x=7..14, y=3..7)
    for y in range(4, 8):
        c.set(7, y, nav[3])
        c.set(8, y, nav[4])
        c.set(9, y, nav[5])
        c.set(10, y, nav[4])
        c.set(11, y, nav[3])
        c.set(12, y, nav[2])
        c.set(13, y, nav[1])
        c.set(14, y, nav[0])
    # 3/4 Elliptical inverted bucket bottom cap at top (y=2..4) with snow tuft!
    c.hline(8, 13, 2, nav[1])
    c.hline(8, 13, 3, nav[4])
    c.hline(9, 12, 4, nav[3])
    # Snow dollop perched on bucket top-left
    c.hline(8, 11, 2, wh[6])
    c.set(8, 3, cw[4])
    # Metal wire bail handle swinging across front of bucket
    c.line(7, 7, 10, 9, st[4])
    c.line(10, 9, 14, 7, st[3])

    # Jolly Face Details: coal eyes, smiling mouth, bright carrot nose!
    c.set(9, 11, kr[0])
    c.set(13, 11, kr[0])
    # Rosy snow reflection / cheek charm & coal smile
    c.set(9, 14, kr[1])
    c.set(10, 15, kr[0])
    c.set(11, 15, kr[0])
    c.set(12, 14, kr[1])
    # Protruding carrot nose pointing forward-right (x=11..15, y=12..13)
    c.set(11, 12, ora[2])
    c.set(12, 12, ora[4])
    c.set(13, 12, ora[5])
    c.set(14, 13, ora[4])
    c.set(12, 13, ora[3])

    # Cozy Crimson Knit Scarf wrapped around neck (y=15..18) + fringed tail hanging down (x=12..15, y=17..24)
    c.hline(7, 15, 16, red[3])
    c.hline(6, 16, 17, red[4])
    c.hline(7, 15, 18, red[1])
    # Ribbed knit highlights & cream stripe accents
    for sx in (8, 10, 12, 14):
        c.set(sx, 16, red[5])
        c.set(sx, 17, crm[5] if sx == 10 else red[3])
    # Dangling scarf tails
    c.rect(12, 18, 14, 23, red[3])
    c.vline(12, 18, 22, red[4])
    c.vline(14, 18, 22, red[1])
    c.hline(12, 14, 21, crm[5])  # cream stripe near end
    c.set(12, 24, crm[4])        # fringe tassels
    c.set(14, 24, crm[4])

    # Coal buttons on plump belly
    c.set(10, 20, kr[0])
    c.set(10, 23, kr[0])
    c.set(10, 26, kr[0])

    return c


# ==============================================================================
# 3. mo2k-c14-fire-brazier-sk (1x3 = 16x48, Form-Class C)
# Tall stainless-steel outdoor winter cafe/plaza mushroom propane patio heater radiating warm amber flame glow
# ==============================================================================
def make_fire_brazier_sk() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = P["ink"]
    st = P["steel"]
    kr = P["kuro"]
    ora = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    wh = P["white"]

    # Ground contact shadow & warm light cast ring
    c.ellipse(7.5, 45.0, 6.2, 2.2, ink[0])

    # Weighted circular steel base disc (y=42..46, 3/4 ellipse)
    c.ellipse(7.5, 44.0, 5.5, 2.0, st[1])
    c.ellipse(7.5, 43.3, 5.2, 1.7, st[4])
    c.hline(4, 9, 42, st[5])
    c.hline(3, 12, 45, kr[0])
    # Tiny rear transport wheel rollers at left/right back of base
    c.rect(2, 42, 3, 43, kr[0])
    c.rect(12, 42, 13, 43, kr[0])

    # Lower cylindrical propane tank housing (x=4..11, y=30..43)
    # Vertical cylinder body with metallic specular highlight column
    for y in range(32, 44):
        c.set(4, y, st[1])
        c.set(5, y, st[4])
        c.set(6, y, st[6])  # brushed steel specular highlight
        c.set(7, y, st[5])
        c.set(8, y, st[4])
        c.set(9, y, st[3])
        c.set(10, y, st[2])
        c.set(11, y, st[0])
    # Louvered ventilation slots & latch seam on tank door
    for vy in (36, 38, 40):
        c.hline(6, 9, vy, st[1])
    # 4px 3/4 Elliptical Top Cap of Tank Housing (y=29..33)
    c.hline(5, 10, 29, st[1])
    c.hline(4, 11, 30, st[5])
    c.hline(5, 9, 30, st[6])
    c.hline(4, 11, 31, st[4])
    c.hline(5, 10, 32, st[5])
    c.hline(5, 10, 33, st[2])

    # Slim stainless center mast pole (x=6..9, y=18..31)
    for y in range(19, 31):
        c.set(6, y, st[2])
        c.set(7, y, st[6])
        c.set(8, y, st[4])
        c.set(9, y, st[1])

    # Control collar & piezo ignition knob at y=19..22
    c.rect(5, 19, 10, 21, kr[1])
    c.hline(6, 9, 19, kr[3])
    c.set(7, 20, red[4])  # red igniter dial
    c.set(9, 20, st[5])

    # Glowing Burner Emitter Mesh Head (x=5..10, y=9..17)
    # Subtle warm amber radiant rim on outer mesh edges
    for y in range(10, 17):
        c.set(4, y, red[2] if y % 2 == 0 else ora[2])
        c.set(11, y, red[2] if y % 2 == 0 else ora[2])
    # Emitter base collar (y=18)
    c.hline(5, 10, 18, st[3])
    c.hline(6, 9, 18, st[5])
    # Blazing white-yellow-amber flame mesh cylinder (x=5..10, y=9..17)
    for y in range(9, 18):
        for x in range(5, 11):
            if x in (5, 10):
                col = st[2] if y % 2 == 0 else ora[3]
            elif (x == 7) and (y % 2 == 1):
                col = ora[3]  # fine mesh grid accent
            else:
                dist = abs(x - 7.5) + abs(y - 13.0) * 0.35
                if dist < 1.5:
                    col = wh[6]
                elif dist < 2.5:
                    col = yel[5]
                else:
                    col = yel[4] if y < 15 else ora[4]
            c.set(x, y, col)

    # Sleek Wide Cafe Mushroom / Umbrella Reflector Canopy (x=1..14, y=3..8, shallow 3/4 saucer hood!)
    # Warm golden reflection under wide saucer brim (y=8)
    c.hline(2, 13, 8, ora[3])
    c.hline(4, 11, 8, yel[4])
    c.set(1, 7, st[1])
    c.set(14, 7, st[1])
    dome_rows = [
        (3, 6, 9),
        (4, 4, 11),
        (5, 2, 13),
        (6, 1, 14),
        (7, 1, 14),
    ]
    for y, x0, x1 in dome_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 3):
                col = st[1] if x == x1 else st[2]
            else:
                t = (x - x0) / max(1, (x1 - x0))
                if t < 0.22:
                    col = st[4]
                elif t < 0.48:
                    col = wh[6] if y in (4, 5, 6) else st[6]
                elif t < 0.72:
                    col = st[5]
                elif t < 0.88:
                    col = st[3]
                else:
                    col = st[2]
            c.set(x, y, col)
    # Top finial cap nut & crisp sunlit front saucer rim
    c.hline(7, 8, 3, st[5])
    c.hline(4, 10, 7, st[6])

    return c


# ==============================================================================
# 4. mo2k-c14-kite-frisbee-set (2x1 = 32x16, Form-Class C)
# Sunny park lawn leisure grouping: diamond kite with ribbon tail, twin badminton rackets, shuttlecock, and frisbee
# ==============================================================================
def make_kite_frisbee_set() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    ink = P["ink"]
    red = P["red"]
    yel = P["yellow"]
    blu = P["blue"]
    tea = P["teal"]
    ora = P["orange"]
    pnk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    wood = P["wood"]
    cedar = P["cedar"]

    # --- 1) Colorful 4-Quadrant Diamond Kite on left (center x=7, y=6, tilted slightly in 3/4) ---
    # Contact shadow under kite
    for y in range(2, 12):
        half = 5 - abs(y - 6)
        if half >= 0:
            c.hline(7 - half, 7 + half + 1, y + 1, ink[0])

    for y in range(1, 12):
        dy = y - 6
        half = 5 - abs(dy)
        if half < 0:
            continue
        for dx in range(-half, half + 1):
            x = 7 + dx
            if abs(dx) == half:
                col = ink[1]
            elif dx == 0 or dy == 0:
                col = cedar[5]  # wooden cross-spars
            elif dx < 0 and dy < 0:
                col = red[4] if dx + dy < -2 else red[5]
            elif dx > 0 and dy < 0:
                col = yel[5] if dx - dy > 2 else yel[4]
            elif dx < 0 and dy > 0:
                col = tea[4]
            else:
                col = blu[4]
            c.set(x, y, col)

    # Curling ribbon tail with tiny colorful bow ties (snaking bottom-left & bottom)
    tail_pts = [(7, 12), (6, 13), (4, 14), (2, 13), (1, 11), (9, 13), (11, 14)]
    c.set(7, 12, wh[5])
    c.set(6, 13, wh[4])
    c.set(5, 14, wh[5])
    c.set(3, 14, wh[4])
    c.set(2, 13, wh[5])
    # Bow tie 1 (pink) at (5,13..14)
    c.set(5, 13, pnk[4])
    c.set(4, 14, pnk[3])
    # Bow tie 2 (yellow) at (2,12..13)
    c.set(2, 12, yel[4])
    c.set(1, 13, yel[3])
    # Small white/red kite string spool at (10..12, 12..14)
    c.rect(10, 12, 12, 14, red[2])
    c.set(11, 12, wh[6])
    c.set(11, 13, cw[4])
    c.set(9, 12, cw[3])

    # --- 2) Twin Crossed Badminton Rackets in center-right (x=13..27, y=1..14) ---
    # Racket A (Blue oval head top-left at cx=16.5, cy=4.8 -> handle bottom-right at 22,13)
    c.line(19, 8, 22, 13, ink[0])  # shadow
    c.line(18, 7, 20, 10, st[4])   # slim steel shaft
    c.line(21, 11, 22, 13, kr[1])  # dark grip
    c.set(21, 11, wh[5])           # grip collar
    for y in range(1, 9):
        for x in range(13, 21):
            nx = (x - 16.5) / 3.4
            ny = (y - 4.8) / 3.0
            d2 = nx * nx + ny * ny
            if 0.60 <= d2 <= 1.05:
                c.set(x, y + 1, ink[0])
    for y in range(1, 9):
        for x in range(13, 21):
            nx = (x - 16.5) / 3.4
            ny = (y - 4.8) / 3.0
            d2 = nx * nx + ny * ny
            if 0.60 <= d2 <= 1.05:
                c.set(x, y, blu[4] if y < 5 else blu[2])
            elif d2 < 0.60:
                # Fine low-glare taut string mesh (coolwhite[3] & coolwhite[2])
                c.set(x, y, cw[4] if (x + y) % 2 == 0 else cw[1])

    # Racket B (Crimson oval head top-right at cx=23.5, cy=4.8 -> handle bottom-left at 17,13)
    c.line(21, 8, 17, 13, ink[0])
    c.line(21, 7, 19, 10, st[5])
    c.line(18, 11, 17, 13, kr[1])
    c.set(18, 11, yel[4])
    for y in range(1, 9):
        for x in range(20, 28):
            nx = (x - 23.5) / 3.4
            ny = (y - 4.8) / 3.0
            d2 = nx * nx + ny * ny
            if 0.60 <= d2 <= 1.05:
                c.set(x, y, red[4] if y < 5 else red[2])
            elif d2 < 0.60:
                c.set(x, y, cw[5] if (x + y) % 2 == 1 else cw[2])

    # White Feathered Shuttlecock at front-center (x=13..15, y=10..14)
    c.hline(13, 15, 14, ink[0])
    c.set(13, 13, ora[4])  # rounded cork tip
    c.set(14, 12, red[4])  # red trim band
    c.set(14, 11, wh[6])
    c.set(15, 10, wh[6])
    c.set(15, 11, cw[5])
    c.set(15, 12, wh[6])

    # --- 3) Bright Coral-Orange & Gold Flying Disc Frisbee at bottom-right (x=24..30, y=9..14) ---
    c.ellipse(27.0, 12.5, 3.6, 2.2, ink[0])  # contact shadow
    c.ellipse(27.0, 11.8, 3.5, 2.1, ora[2])  # 3/4 rim thickness
    c.ellipse(27.0, 11.2, 3.4, 1.9, ora[4])  # upper glossy disc
    c.ellipse(27.0, 11.1, 2.1, 1.1, yel[4])  # inner sport ring
    c.set(26, 10, wh[6])                     # specular highlight
    c.set(27, 11, ora[4])

    return c


# ==============================================================================
# 5. mo2k-c14-park-rock-bench (3x2 = 48x32, Form-Class A)
# Sculpted mossy natural granite park boulder seating block accented with wildflowers and small fern tuft
# ==============================================================================
def make_park_rock_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = P["ink"]
    stn = P["stone"]
    con = P["concrete"]
    mos = P["moss"]
    fol = P["foliage"]
    lwn = P["lawn"]
    yel = P["yellow"]
    pnk = P["pink"]
    wh = P["white"]

    # Ground contact shadow across base
    c.ellipse(24, 27, 20, 3.2, ink[0])
    c.rect(7, 26, 40, 28, ink[0])

    # --- SCULPTED NATURAL GRANITE BOULDER BENCH (Class A: deep flat-split 8px top plane + vertical chiseled front) ---
    # Organic sculpted boulder shoulder rounding at corners while keeping full horizontal seating slab width!
    row_spans = {
        7:  (9, 38),
        8:  (8, 39),
        9:  (7, 40),
        25: (8, 39),
        26: (9, 38),
    }
    for y in range(7, 27):
        lx, rx = row_spans.get(y, (7, 40))
        for x in range(lx, rx + 1):
            is_border = (
                y in (7, 26)
                or x in (lx, rx)
                or (y == 8 and x in (8, 39))
                or (y == 25 and x in (8, 39))
            )
            if is_border:
                c.set(x, y, stn[0])
                continue

            if 8 <= y <= 15:
                # 8px deep flat honed granite seating top slab!
                # Subtle granite crystal speckle & sunlit top-left warmth
                h_val = (x * 13 + y * 29) % 17
                if y == 8:
                    col = stn[4]
                elif h_val == 0:
                    col = con[6]
                elif h_val in (3, 9):
                    col = stn[4]
                elif x < 24:
                    col = stn[6] if y >= 12 else con[5]
                else:
                    col = con[5] if y >= 13 else stn[5]
                c.set(x, y, col)
            elif y == 16:
                # 1px crisp sunlit front chamfer edge of granite seat!
                c.set(x, y, con[6] if x < 34 else stn[5])
            elif y == 17:
                # 1px chiseled under-lip eave shadow separating top plane from front rock face!
                c.set(x, y, stn[1] if (x % 6 != 0) else stn[0])
            else:
                # Chiseled rugged vertical granite front face (y=18..25)
                # Natural vertical rock facets / clefts at x=16, x=28
                if x in (16, 29) and 19 <= y <= 24:
                    col = stn[1]
                elif x in (17, 30) and 19 <= y <= 24:
                    col = stn[4]
                elif y >= 24:
                    col = stn[1] if (x + y) % 3 == 0 else stn[2]
                elif y >= 21:
                    col = con[2] if (x * 7 + y) % 5 == 0 else stn[2]
                else:
                    col = stn[3] if x < 28 else con[2]
                c.set(x, y, col)

    # Velvety Moss Cushions draping left top corner (x=8..15, y=8..19) & creeping up right lower face (x=31..39, y=21..26)
    moss_left = [
        (8, 8, 13), (9, 8, 15), (10, 8, 18), (11, 8, 19),
        (12, 8, 17), (13, 9, 14), (14, 9, 12),
    ]
    for mx, my0, my1 in moss_left:
        for my in range(my0, my1 + 1):
            if my == my1:
                col = mos[1]
            elif my <= 11:
                col = mos[4] if (mx + my) % 2 == 0 else mos[5]
            elif my == 16:
                col = mos[4]
            else:
                col = mos[2] if my > 16 else mos[3]
            c.set(mx, my, col)

    for mx in range(32, 39):
        top_m = 22 + ((mx * 3) % 3)
        for my in range(top_m, 26):
            c.set(mx, my, mos[3] if my == top_m else mos[1])
        c.set(35, 22, mos[4])
        c.set(36, 23, mos[4])

    # Left Fern Tuft fanning from base of boulder (x=1..8, y=17..27)
    fern_fronds = [
        [(7, 25), (5, 23), (3, 21), (1, 20)],
        [(7, 24), (5, 21), (4, 18), (3, 17)],
        [(8, 26), (5, 25), (3, 25), (2, 26)],
        [(8, 23), (7, 20), (6, 18)],
    ]
    for frond in fern_fronds:
        for idx, (fx, fy) in enumerate(frond):
            c.set(fx, fy + 1, fol[0])
            c.set(fx, fy, fol[5] if idx >= 2 else fol[3])
            if idx >= 1:
                c.set(fx + 1, fy, fol[4])

    # Right Wildflower Cluster at base of boulder (x=39..46, y=18..28)
    # Leafy clump
    for lx, ly in ((40, 25), (41, 24), (42, 25), (43, 24), (44, 25), (45, 26), (41, 26), (43, 26)):
        c.set(lx, ly + 1, fol[0])
        c.set(lx, ly, lwn[3] if (lx + ly) % 2 == 0 else fol[4])
    # Stems
    c.vline(41, 20, 24, fol[3])
    c.vline(43, 19, 24, fol[2])
    c.vline(45, 21, 25, fol[3])
    # Sunny yellow & pink blossoms
    # Yellow daisy/buttercup 1 (41, 19)
    c.set(41, 19, yel[5])
    c.set(40, 19, yel[4])
    c.set(41, 18, yel[4])
    c.set(42, 19, yel[3])
    # Pink blossom 2 (43, 18)
    c.set(43, 18, wh[6])
    c.set(43, 17, pnk[4])
    c.set(44, 18, pnk[4])
    c.set(42, 18, pnk[3])
    # Yellow blossom 3 (45, 21)
    c.set(45, 21, yel[5])
    c.set(46, 21, yel[4])
    c.set(45, 20, yel[4])

    return c


# ==============================================================================
# 6. mo2k-c14-stepping-stones (3x1 = 48x16, Form-Class C)
# Organic sequence of flat pale-stone garden stepping stones nestled with tiny emerald moss tufts
# ==============================================================================
def make_stepping_stones() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = P["ink"]
    stn = P["stone"]
    flg = P["flagstone"]
    con = P["concrete"]
    mos = P["moss"]
    fol = P["foliage"]
    yel = P["yellow"]
    wh = P["white"]

    # 4 flat-topped natural garden flagstones in gentle organic path rhythm
    # (cx, cy, rx, ry)
    stones = [
        (6.5,  8.0, 4.6, 3.1),
        (18.0, 5.8, 4.9, 3.0),
        (30.0, 8.8, 5.0, 3.2),
        (41.5, 6.2, 4.6, 3.0),
    ]

    for idx, (cx, cy, rx, ry) in enumerate(stones):
        # 1) Ground contact shadow (shifted +2px down)
        for y in range(0, 16):
            for x in range(0, 48):
                nx = (x - cx) / rx
                ny = (y - (cy + 2.0)) / ry
                if nx * nx + ny * ny <= 1.02:
                    c.set(x, y, stn[0])

        # 2) 2px 3/4 vertical stone thickness rim (shifted +1px down)
        for y in range(0, 16):
            for x in range(0, 48):
                nx = (x - cx) / rx
                ny = (y - (cy + 1.1)) / ry
                if nx * nx + ny * ny <= 1.0:
                    c.set(x, y, stn[2] if x < cx + 1 else stn[1])

        # 3) Flat smooth pale-granite upper stepping face
        for y in range(0, 16):
            for x in range(0, 48):
                nx = (x - cx) / (rx - 0.2)
                ny = (y - cy) / (ry - 0.25)
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.80 and ny < 0:
                        col = stn[2]  # subtle dark back rim
                    elif ny > 0.55:
                        col = stn[6]  # crisp sunlit front bevel edge
                    else:
                        grain = (x * 11 + y * 17 + idx * 7) % 11
                        if grain == 0:
                            col = con[6]
                        elif grain in (3, 7):
                            col = flg[4]
                        else:
                            col = stn[5] if (nx + ny) < 0.2 else con[5]
                    c.set(x, y, col)

    # Tiny emerald moss tufts & clover specks nestled along stone crevices
    moss_clusters = [
        (11, 9), (12, 8), (12, 9),
        (23, 7), (24, 8), (23, 8),
        (25, 10), (26, 11),
        (35, 9), (36, 8), (36, 9),
        (3, 10), (45, 8),
    ]
    for mx, my in moss_clusters:
        c.set(mx, my + 1, fol[1])
        c.set(mx, my, mos[4] if (mx + my) % 2 == 0 else mos[3])
    # Two tiny garden micro-blooms (white clover & yellow buttercup)
    c.set(12, 8, wh[6])
    c.set(36, 8, yel[5])

    return c


# ==============================================================================
# 7. mo2k-c14-outdoor-grill-pk (2x2 = 32x32, Form-Class A)
# Sturdy red-brick public park permanent charcoal barbecue pit topped with a blackened iron grate and glowing coals
# ==============================================================================
def make_outdoor_grill_pk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = P["ink"]
    brk = P["brick"]
    con = P["concrete"]
    stn = P["stone"]
    st = P["steel"]
    kr = P["kuro"]
    red = P["red"]
    ora = P["orange"]
    yel = P["yellow"]
    cedar = P["cedar"]

    # Ground contact shadow & concrete plinth slab (x=3..28, y=26..29)
    c.rect(4, 28, 29, 30, ink[0])
    c.rect(3, 26, 28, 28, con[1])
    c.hline(4, 27, 26, con[4])
    c.hline(4, 27, 27, con[2])
    c.hline(3, 28, 28, stn[0])

    # --- STRICT RECTILINEAR CLASS-A RED-BRICK MASONRY BODY (x=4..27, y=4..26) ---
    # Left & Right outer silhouette vertical edges strictly straight (x=4 and x=27)
    c.rect(4, 4, 27, 26, brk[0])

    # 1) Deep 10px 3/4 Top Zone (y=4..13): U-shaped brick coping walls + sunken glowing firepit + iron grill grate
    # Top brick coping surface (left arm x=5..7, back wall y=5..7, right prep arm x=23..26)
    for y in range(5, 14):
        for x in range(5, 27):
            is_brick_rim = (x <= 7) or (x >= 23) or (y <= 7)
            if is_brick_rim:
                # Mortar joints on 3/4 top brick surface
                if (y == 7 and 8 <= x <= 22):
                    col = brk[1]
                elif (x in (11, 16, 21) and y <= 6) or (y in (9, 12) and (x <= 7 or x >= 23)):
                    col = con[4]  # pale mortar joint
                else:
                    col = brk[5] if (x + y) % 3 != 0 else brk[4]
                c.set(x, y, col)

    # Front brick/stone coping lip under grate & side arms (y=14) + 1px eave shadow (y=15)
    c.hline(5, 26, 14, brk[6])
    c.hline(8, 22, 14, st[4])   # front steel frame bar of cooking grate
    c.hline(5, 26, 15, brk[0])  # crisp 1px under-lip shadow

    # Sunken glowing charcoal bed inside pit (x=8..22, y=7..13)
    for y in range(7, 14):
        for x in range(8, 23):
            dist = abs(x - 15.0) * 0.4 + abs(y - 10.5) * 0.8
            h_ember = (x * 7 + y * 13) % 7
            if y == 7 or x in (8, 22):
                col = kr[0]  # dark inner firepit shadow wall
            elif h_ember == 0 and dist < 3.5:
                col = yel[5]
            elif dist < 2.4:
                col = ora[4] if (x + y) % 2 == 0 else yel[4]
            elif dist < 3.8:
                col = red[4] if h_ember < 4 else ora[3]
            else:
                col = con[2] if h_ember == 2 else red[2]  # hot ash & deep coals
            c.set(x, y, col)

    # Heavy Blackened Iron Grill Grate Bars spanning across pit (x=8..22, y=7..13)
    c.box(8, 7, 22, 13, kr[1])
    for gx in range(10, 22, 2):
        for gy in range(8, 13):
            c.set(gx, gy, kr[2] if gy < 11 else st[2])
    # Sizzling Park BBQ Skewer / Twin Sausages grilling on top of grate!
    c.hline(10, 14, 9, cedar[3])
    c.hline(10, 14, 10, brk[4])
    c.set(11, 9, brk[6])
    c.hline(16, 20, 11, brk[4])
    c.set(17, 11, brk[6])

    # 2) Vertical Running-Bond Red-Brick Front Wall (y=16..25, x=5..26)
    for y in range(16, 26):
        row = (y - 16) // 2
        is_mortar_h = ((y - 16) % 2 == 1) and (y < 25)
        for x in range(5, 27):
            if is_mortar_h:
                col = stn[2]
            else:
                offset = 2 if (row % 2 == 1) else 0
                if (x + offset) % 5 == 0:
                    col = stn[2]  # vertical mortar
                else:
                    shade = ((x + offset) // 5 + row) % 3
                    col = (brk[4], brk[3], brk[2])[shade]
                    if x >= 23:
                        col = brk[2] if col == brk[4] else brk[1]
            c.set(x, y, col)

    # Center Lower Ash Cleanout Hearth Opening (x=11..20, y=20..25)
    c.rect(11, 20, 20, 25, kr[0])
    c.hline(11, 20, 19, stn[3])  # stone lintel above opening
    c.vline(11, 20, 25, brk[0])
    # Warm ember glow & ash heap inside lower cleanout chamber
    c.hline(13, 18, 25, con[2])
    c.hline(14, 17, 24, red[2])
    c.set(15, 24, ora[3])
    c.set(16, 23, red[3])

    # Hanging stainless BBQ tongs on right side hook (x=27..29, y=14..22)
    c.set(28, 14, st[4])
    c.vline(28, 15, 21, st[3])
    c.vline(29, 17, 21, st[2])
    c.set(28, 22, st[5])
    c.set(29, 22, st[4])

    return c


# ==============================================================================
# 8. mo2k-c14-camp-telescope (2x2 = 32x32, Form-Class C)
# Stargazing night-camp corner with tripod spotting scope, star-chart board, red-light lantern, and folding stool
# ==============================================================================
def make_camp_telescope() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = P["ink"]
    wh = P["white"]
    cw = P["coolwhite"]
    nav = P["navy"]
    gls = P["glass"]
    st = P["steel"]
    kr = P["kuro"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    red = P["red"]
    pnk = P["pink"]
    yel = P["yellow"]

    # Ground contact shadows under tripod, lantern, and folding stool
    c.ellipse(10, 28, 7.5, 2.2, ink[0])
    c.ellipse(24, 28, 5.5, 2.0, ink[0])
    c.ellipse(16, 29, 3.0, 1.3, ink[0])

    # --- 1) Tripod Spotting Scope / Refractor Telescope on left (x=2..17, y=2..29) ---
    # Rear tripod leg (higher & darker for Class C 3/4 depth: (10,14) -> (11,26))
    c.line(10, 14, 11, 26, dw[2])
    # Horizontal accessory tray triangle at y=21
    c.hline(7, 13, 21, kr[2])
    c.set(10, 20, kr[4])
    # Front-left & Front-right wooden tripod legs
    c.line(9, 14, 4, 28, dw[1])
    c.line(10, 14, 5, 28, cedar[4])
    c.line(11, 14, 16, 28, cedar[3])
    c.line(10, 15, 15, 28, wood[2])
    # Rubber feet tips
    for fx, fy in ((4, 28), (11, 26), (16, 28)):
        c.set(fx, fy, kr[0])

    # Equatorial mount head & counterweight shaft (x=8..12, y=11..15)
    c.rect(9, 11, 11, 14, kr[1])
    c.set(10, 12, st[5])
    c.line(10, 13, 7, 17, st[2])
    c.rect(6, 16, 7, 17, kr[2])  # counterweight

    # Angled Refractor Optical Tube pointing up-left toward night sky! ((3,3) objective -> (15,11) focuser)
    # Draw crisp thick angled tube with cylindrical shading + navy dew shield
    for step in range(13):
        tx = 3 + step
        ty = 4 + (step * 7) // 12
        if step <= 3:
            # Navy dew shield & glinting glass objective lens at front-left
            c.set(tx, ty - 2, nav[0])
            c.set(tx, ty - 1, nav[4])
            c.set(tx, ty, nav[3])
            c.set(tx, ty + 1, nav[1])
            c.set(tx, ty + 2, nav[0])
        else:
            # Crisp white optical tube with coolwhite lower shade & dark tube rings
            is_ring = step in (6, 9)
            c.set(tx, ty - 2, kr[1] if is_ring else cw[1])
            c.set(tx, ty - 1, kr[3] if is_ring else wh[6])
            c.set(tx, ty, kr[2] if is_ring else cw[4])
            c.set(tx, ty + 1, kr[0] if is_ring else cw[2])
    # Glinting blue objective glass lens at (2..3, 3..5)
    c.set(2, 3, nav[0])
    c.set(2, 4, gls[5])
    c.set(3, 4, gls[6])
    c.set(2, 5, gls[3])
    # Mini finder scope atop tube (x=8..12, y=4..6)
    c.line(8, 4, 12, 6, kr[1])
    c.set(8, 4, gls[5])
    c.set(10, 6, st[3])
    # Brass/black star-diagonal & eyepiece at rear-right (x=15..17, y=9..12)
    c.set(15, 11, kr[1])
    c.set(16, 11, yel[3])
    c.set(16, 10, kr[2])
    c.set(16, 9, yel[4])  # eyepiece rim

    # --- 2) Star-Chart Planisphere Board on grounded wooden easel stand (upper-right x=19..30, y=5..22) ---
    # Ground contact shadow for easel behind stool
    c.hline(20, 29, 22, ink[0])
    # Grounded wooden A-frame easel legs extending down to y=21 behind/beside stool
    c.vline(20, 15, 21, dw[1])
    c.vline(21, 15, 21, cedar[3])
    c.vline(28, 15, 21, cedar[3])
    c.vline(29, 15, 21, dw[1])
    c.line(25, 14, 27, 20, dw[2])  # rear easel prop leg
    c.rect(19, 5, 30, 15, dw[1])
    c.hline(20, 29, 5, cedar[5])   # sunlit top wooden bevel
    c.hline(19, 30, 15, cedar[4])  # easel tray ledge holding star chart
    c.rect(20, 6, 29, 14, nav[0])  # deep night-sky chart background
    # Circular planisphere ring & golden/white constellation dots (Big Dipper / Orion motif)
    c.box(21, 7, 28, 13, nav[2])
    c.set(21, 7, nav[0])
    c.set(28, 7, nav[0])
    c.set(21, 13, nav[0])
    c.set(28, 13, nav[0])
    # Constellation stars & connecting lines
    c.line(22, 9, 25, 10, nav[4])
    c.line(25, 10, 27, 8, nav[4])
    for sx, sy, scol in ((22, 9, yel[5]), (24, 9, wh[6]), (25, 10, yel[4]), (27, 8, wh[6]), (23, 12, cw[5]), (26, 12, yel[5])):
        c.set(sx, sy, scol)

    # --- 3) Folding Camp Stool at lower-right (x=19..29, y=18..29) ---
    # Criss-cross aluminum X-legs (rear legs darker, front legs brighter steel)
    c.line(21, 21, 27, 27, st[2])
    c.line(27, 21, 21, 27, st[2])
    c.line(20, 22, 28, 28, st[4])
    c.line(28, 22, 20, 28, st[5])
    # 4px deep 3/4 Navy Canvas Seat Top (y=18..21) + 1px front hem (y=22)
    c.rect(19, 18, 29, 22, nav[0])
    c.hline(20, 28, 18, st[5])   # rear steel seat bar
    c.rect(20, 19, 28, 20, nav[3])
    c.hline(20, 28, 21, st[6])   # front steel seat bar
    c.hline(20, 28, 22, nav[1])

    # --- 4) Astronomer's Red-Light Camp Lantern at front-center (x=14..18, y=22..29) ---
    # Wire handle
    c.hline(15, 17, 22, st[3])
    # Lantern cap
    c.hline(14, 18, 23, kr[2])
    c.hline(15, 17, 23, kr[4])
    # Glowing ruby-red night-vision glass globe (y=24..27)
    c.rect(15, 24, 17, 27, red[4])
    c.set(16, 25, pnk[5])  # hot ruby filament core
    c.set(16, 26, red[5])
    c.vline(14, 24, 27, red[1])
    c.vline(18, 24, 27, red[1])
    # Lantern base & subtle red ground bounce
    c.hline(14, 18, 28, kr[1])
    c.hline(15, 17, 29, red[1])

    return c


# ==============================================================================
# 9. mo2k-c14-log-bench-camp (3x2 = 48x32, Form-Class A)
# Rustic half-split bark-edged forest log bench sitting naturally beside a small stump side table
# ==============================================================================
def make_log_bench_camp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = P["ink"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    mos = P["moss"]
    fol = P["foliage"]
    tea = P["teal"]
    wh = P["white"]
    red = P["red"]

    # Ground contact shadows under log bench & stump side table
    c.ellipse(17, 27, 15.5, 2.8, ink[0])
    c.ellipse(40, 27, 6.2, 2.4, ink[0])

    # --- 1) HALF-SPLIT FOREST LOG BENCH (x=2..32, y=9..27, Form-Class A) ---
    # Two notched cross-log cradle legs underneath (x=6..10 and x=24..28, y=22..27)
    for lx in (6, 24):
        c.rect(lx, 22, lx + 4, 27, dw[0])
        # Circular/oval cut log end facing front!
        c.rect(lx + 1, 23, lx + 3, 26, cedar[4])
        c.set(lx + 2, 24, crm[4])  # heartwood ring center
        c.set(lx + 2, 25, cedar[5])

    # Under-belly shadow between supports
    c.rect(11, 24, 23, 26, ink[0])

    # Main Half-Split Log Bench Body (x=2..32, y=9..23)
    # 7px deep flat-sawn golden heartwood 3/4 seating top plane (y=10..16)!
    c.hline(3, 31, 9, dw[1])  # 1px rough dark bark back edge
    for y in range(10, 17):
        for x in range(3, 32):
            if x in (3, 31):
                col = dw[2]
            else:
                # Warm longitudinal woodgrain streaks & two organic wood knots
                if (x == 11 and y == 13) or (x == 25 and y == 12):
                    col = wood[3]  # wood knot
                elif (x in (10, 12) and y == 13) or (x in (24, 26) and y == 12):
                    col = cedar[3]
                elif y in (10, 15):
                    col = cedar[5]
                elif (x + y * 3) % 7 == 0:
                    col = cedar[4]
                else:
                    col = crm[4] if y in (12, 13) else cedar[6]
            c.set(x, y, col)

    # 1px crisp sunlit front heartwood edge (y=17)
    c.hline(3, 31, 17, crm[5])
    c.set(2, 11, dw[1])
    c.set(32, 11, dw[1])

    # Rounded rough-bark front belly of half-log (y=18..23, x=2..32)
    for y in range(18, 24):
        x0 = 3 if y in (18, 23) else 2
        x1 = 31 if y in (18, 23) else 32
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 23:
                col = dw[0]
            elif y == 18:
                col = dw[2] if (x % 4 != 0) else wood[2]  # bark lip shadow under flat cut
            else:
                # Rough horizontal & diagonal bark fissures
                b_hash = (x * 5 + y * 9) % 8
                if b_hash == 0:
                    col = dw[0]
                elif b_hash in (2, 5):
                    col = wood[2]
                elif y >= 21:
                    col = dw[1]
                else:
                    col = dw[3]
            c.set(x, y, col)

    # Moss tuft growing on left bark belly & base (x=3..7, y=19..22 and x=4..6, y=26..27)
    for mx, my, mcol in ((4, 19, mos[4]), (5, 19, mos[3]), (4, 20, mos[2]), (6, 20, mos[3]), (5, 26, mos[3]), (4, 27, fol[2])):
        c.set(mx, my, mcol)

    # --- 2) TREE-STUMP SIDE TABLE on right (x=35..45, y=13..27, Form-Class A cylinder) ---
    # Vertical ribbed bark trunk with root flare toes at bottom (y=18..27)
    for y in range(18, 27):
        lx = 35 if y >= 24 else 36
        rx = 45 if y >= 24 else 44
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = dw[0]
            elif x in (38, 41):
                col = dw[1]  # vertical bark furrow
            elif x < 40:
                col = wood[3] if y < 23 else dw[3]
            else:
                col = dw[2] if y < 23 else dw[1]
            c.set(x, y, col)
    c.hline(35, 45, 27, dw[0])

    # 5px deep 3/4 Elliptical Cut-Wood Top Cap showing concentric tree rings! (y=13..17)
    for y in range(13, 18):
        for x in range(36, 45):
            nx = (x - 40.0) / 4.6
            ny = (y - 15.0) / 2.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.08:
                if d2 > 0.76:
                    col = dw[2] if y < 16 else cedar[5]  # bark rim + front bevel
                elif 0.25 <= d2 <= 0.48:
                    col = cedar[4]  # concentric growth ring
                else:
                    col = crm[5]
                c.set(x, y, col)

    # Cozy Teal Enamel Camp Mug with hot coffee sitting atop stump table (x=39..42, y=10..14)
    c.rect(39, 11, 41, 14, tea[3])
    c.vline(39, 11, 14, tea[4])
    c.vline(41, 11, 14, tea[1])
    c.set(42, 12, tea[2])  # mug handle
    c.set(42, 13, tea[1])
    c.hline(39, 41, 10, wh[5])  # enamel rim
    c.set(40, 10, dw[1])        # dark coffee inside
    # Tiny cozy wisp of hot coffee steam above mug
    c.set(40, 8, P["coolwhite"][4])
    c.set(41, 7, wh[5])

    # Cute tiny red-cap forest toadstool & moss at base of stump (x=33..36, y=24..27)
    c.set(34, 26, crm[5])       # mushroom stem
    c.set(34, 27, mos[2])
    c.hline(33, 35, 25, red[4]) # red cap
    c.set(34, 24, red[5])
    c.set(35, 25, wh[6])        # white polka dot!

    return c


# ==============================================================================
# 10. mo2k-c14-park-flower-box (3x2 = 48x32, Form-Class C)
# Lush cedar park-entrance planter overflowing with cheerful yellow marigolds, lavender spikes, and cascading ivy
# ==============================================================================
def make_park_flower_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = P["ink"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    soil = P["soil"]
    st = P["steel"]
    kr = P["kuro"]
    fol = P["foliage"]
    grn = P["green"]
    lwn = P["lawn"]
    mid = P["midori"]
    yel = P["yellow"]
    ora = P["orange"]
    red = P["red"]
    nav = P["navy"]
    pnk = P["pink"]
    wh = P["white"]

    # Ground contact shadow
    c.rect(5, 28, 43, 30, ink[0])

    # --- 1) RECTANGULAR SLATTED CEDAR PLANTER BOX (x=4..43, y=11..28, strictly straight vertical walls) ---
    # Block feet at corners & center (y=27..28)
    for fx in (5, 22, 39):
        c.rect(fx, 27, fx + 3, 28, dw[1])
        c.hline(fx + 1, fx + 2, 27, wood[2])

    # 6px deep 3/4 Top Rim & Rich Dark Potting Soil Bed (y=11..16)
    c.rect(4, 11, 43, 17, dw[1])
    c.hline(5, 42, 11, cedar[4])  # back wooden rim top
    c.vline(5, 11, 16, cedar[5])  # left wooden rim top
    c.vline(42, 11, 16, cedar[3]) # right wooden rim top
    # Dark soil visible inside planter opening
    for y in range(12, 16):
        for x in range(6, 42):
            c.set(x, y, soil[1] if (x + y) % 3 == 0 else soil[0])
    # Front cedar rim top plane (y=16..17)
    c.hline(5, 42, 16, cedar[6])
    c.hline(5, 42, 17, dw[1])  # 1px under-lip eave shadow

    # Front Cedar Horizontal Slats & Corner Posts (y=18..27)
    for y in range(18, 27):
        for x in range(4, 44):
            if x in (4, 43) or y == 26:
                col = dw[0]
            elif x in (5, 6):
                # Left cedar corner post
                col = cedar[5] if x == 5 else cedar[3]
            elif x in (41, 42):
                # Right cedar corner post
                col = cedar[3] if x == 41 else wood[2]
            elif y in (20, 23):
                # Horizontal slat seam groove
                col = dw[2]
            else:
                # Warm cedar plank grain
                grain = (x * 7 + y * 11) % 9
                if grain == 0:
                    col = cedar[5]
                elif grain == 4:
                    col = wood[3]
                else:
                    col = cedar[4] if y in (18, 21, 24) else cedar[3]
            c.set(x, y, col)

    # Dark wrought-iron corner L-brackets (top & bottom of posts)
    for bx in (5, 41):
        for by in (18, 25):
            c.rect(bx, by, bx + 1, by, kr[1])
            c.set(bx, by, st[3])

    # --- 2) LUSH OVERFLOWING BOTANICAL FOLIAGE, LAVENDER SPIKES, MARIGOLDS & CASCADING IVY ---
    # Deep leafy green mound base filling the planter top (x=5..42, y=8..17)
    leaf_blobs = [
        (9, 12, 4.2, 3.2), (15, 11, 4.8, 3.6), (22, 11, 5.2, 3.8),
        (29, 11, 4.8, 3.6), (36, 12, 4.5, 3.3), (39, 13, 3.2, 2.5),
    ]
    for cx, cy, rx, ry in leaf_blobs:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if ny > 0.55:
                        col = fol[1]
                    elif (x + y) % 3 == 0:
                        col = fol[5] if ny < 0 else fol[3]
                    elif (x * 3 + y) % 4 == 0:
                        col = mid[4]
                    else:
                        col = fol[4] if ny < 0.1 else fol[2]
                    c.set(x, y, col)

    # Tall Fragrant Lavender Spikes rising at back-left, center-back, and back-right!
    lavender_spikes = [
        (8, 4, 11), (11, 3, 10), (13, 5, 11),
        (23, 3, 10), (26, 4, 10),
        (35, 3, 10), (38, 4, 11), (40, 5, 12),
    ]
    for lx, y_top, y_bot in lavender_spikes:
        # Stem
        c.vline(lx, y_top + 2, y_bot, mid[3])
        # Layered purple-violet-pink lavender florets (using navy[3..5] + pink[2..4])
        for ly in range(y_top, y_bot - 1):
            if (ly - y_top) % 2 == 0:
                c.set(lx, ly, nav[5] if ly == y_top else nav[4])
                c.set(lx - 1, ly + 1, nav[3])
                c.set(lx + 1, ly + 1, pnk[3] if ly % 3 == 0 else nav[2])
            else:
                c.set(lx, ly, pnk[4] if ly == y_top + 1 else nav[3])

    # Plump Golden-Yellow & Orange Marigold Pom-Pom Blooms across mid/front mound!
    marigolds = [
        (10, 13, True), (14, 11, False), (17, 14, True), (19, 10, True),
        (22, 13, False), (25, 11, True), (28, 14, True), (31, 10, False),
        (33, 13, True), (37, 14, False),
    ]
    for mx, my, is_gold in marigolds:
        # 3x3 ruffled marigold blossom with dark calyx cup underneath
        c.hline(mx - 1, mx + 1, my + 1, fol[1])
        outer = yel[3] if is_gold else ora[3]
        mid_c = yel[4] if is_gold else ora[4]
        hi_c = yel[5] if is_gold else yel[4]
        c.set(mx - 1, my, mid_c)
        c.set(mx + 1, my, outer)
        c.set(mx, my + 1, outer)
        c.set(mx, my - 1, hi_c)
        c.set(mx - 1, my - 1, hi_c)
        c.set(mx, my, ora[4] if is_gold else red[4])  # ruffled center eye

    # Cascading Trailing Ivy Vines spilling gracefully over the front cedar slats!
    ivy_trails = [
        # Left cascade (x=10..15, y=15..25)
        [(12, 15), (11, 17), (12, 19), (11, 21), (12, 23), (11, 24)],
        [(14, 15), (15, 17), (14, 19), (15, 21)],
        # Right-center cascade (x=29..35, y=15..24)
        [(31, 15), (30, 17), (31, 19), (32, 21), (31, 23)],
        [(33, 16), (34, 18), (33, 20)],
    ]
    for trail in ivy_trails:
        for idx, (ix, iy) in enumerate(trail):
            # 1px cast shadow on cedar plank to bottom-right
            c.set(ix + 1, iy + 1, dw[1])
            # Heart/lobed ivy leaf cluster (2-3px)
            c.set(ix, iy, grn[4] if idx % 2 == 0 else fol[5])
            c.set(ix - 1, iy, fol[3])
            if idx < len(trail) - 1:
                c.set(ix, iy + 1, fol[2])

    return c


# ==============================================================================
# BATCH REGISTRY & 4X LABELED QA PREVIEW SHEET
# ==============================================================================
ITEMS = [
    ("mo2k-c14-ski-rack-lodge",  "3x3 | Class C", "스키장 스키·보드 거치대", make_ski_rack_lodge),
    ("mo2k-c14-snowman-scarf",   "2x2 | Class C", "빨간목도리 눈사람 & 썰매", make_snowman_scarf),
    ("mo2k-c14-fire-brazier-sk", "1x3 | Class C", "겨울 야외 우산형 가스난로", make_fire_brazier_sk),
    ("mo2k-c14-kite-frisbee-set","2x1 | Class C", "연·배드민턴·프리스비 소품", make_kite_frisbee_set),
    ("mo2k-c14-park-rock-bench", "3x2 | Class A", "자연석 화강암 바위 벤치", make_park_rock_bench),
    ("mo2k-c14-stepping-stones", "3x1 | Class C", "정원 화강암 디딤돌 4종", make_stepping_stones),
    ("mo2k-c14-outdoor-grill-pk","2x2 | Class A", "공원 공공 벽돌 바비큐 그릴", make_outdoor_grill_pk),
    ("mo2k-c14-camp-telescope",  "2x2 | Class C", "캠핑 별관측 망원경 코너", make_camp_telescope),
    ("mo2k-c14-log-bench-camp",  "3x2 | Class A", "숲속 통나무 벤치 & 그루터기", make_log_bench_camp),
    ("mo2k-c14-park-flower-box", "3x2 | Class C", "공원 사계절 원목 플라워박스", make_park_flower_box),
]


def build_preview_4x(rendered):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c14_b10 (Winter Ski / Snowman / 4-Season Outdoor Leisure | 4x QA Sheet)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, _ko, img) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * cell_w
        cy0 = header_h + pad + row_i * cell_h

        # Card background
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 4, cy0 + cell_h - 4],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
        )

        up_w, up_h = img.width * scale, img.height * scale
        ox = cx0 + (cell_w - up_w) // 2
        oy = cy0 + 16 + (192 - up_h) // 2

        # Checkerboard behind sprite to prove binary transparency
        chk = 8
        for yy in range(0, up_h, chk):
            for xx in range(0, up_w, chk):
                c_bg = (62, 60, 76, 255) if ((xx // chk + yy // chk) % 2 == 0) else (52, 50, 66, 255)
                draw.rectangle([ox + xx, oy + yy, ox + min(up_w, xx + chk) - 1, oy + min(up_h, yy + chk) - 1], fill=c_bg)

        # Subtle 16px tile grid boundary lines (every 64px at 4x)
        for gx in range(0, up_w + 1, 16 * scale):
            draw.line([(ox + gx, oy), (ox + gx, oy + up_h)], fill=(96, 92, 114, 255))
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line([(ox, oy + gy), (ox + up_w, oy + gy)], fill=(96, 92, 114, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (ox, oy))

        # Labels
        short_id = item_id.replace("mo2k-c14-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 40), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 24), f"{meta} ({img.width}x{img.height}px)", fill=(168, 174, 176, 255), font=font)

    sheet.save(PREVIEW_PATH, "PNG")


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for item_id, meta, ko, fn in ITEMS:
        canvas = fn()
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_file)
        rendered.append((item_id, meta, ko, canvas.img))
        print(f"Generated {out_file.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
