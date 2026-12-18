#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for OpenRPGMaker Modern Objects 2,000
Batch: c06_b04 (칵테일 바·펍·와인바 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
Perspective: Strict Form-Class Physical-Depth 3/4 Orthographic Top-Down
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def load_palette():
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    pal = {}
    allowed = set()
    for ramp, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette: {h}"
            cols.append(rgb)
            allowed.add(rgb[:3])
        pal[ramp] = cols
    return pal, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int):
        self.w = tw * 16
        self.h = th * 16
        self.px = [[TRANSPARENT for _ in range(self.w)] for _ in range(self.h)]

    def set(self, x: int, y: int, col):
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            if col != TRANSPARENT:
                assert col[:3] in ALLOWED_RGB and col[3] == 255, f"Illegal color {col}"
            self.px[y][x] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, col)

    def box(self, x1: int, y1: int, x2: int, y2: int, col):
        self.hline(x1, x2, y1, col)
        self.hline(x1, x2, y2, col)
        self.vline(x1, y1, y2, col)
        self.vline(x2, y1, y2, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, out_path: Path):
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        img.putdata(flat)
        img.save(out_path, "PNG")
        return img


def draw_bottle(c: Canvas, x: int, y_bottom: int, h: int, ramp_name: str, shape: str = "tall",
                label_col=None, cap_col=None):
    """Draw a miniature glittering backlit bar bottle sitting on shelf at y_bottom."""
    r = P[ramp_name]
    c_dark = r[min(1, len(r) - 1)]
    c_mid = r[min(3, len(r) - 1)]
    c_bright = r[min(4, len(r) - 1)]
    c_glint = r[min(5, len(r) - 1)]
    if cap_col is None:
        cap_col = P["yellow"][4]

    if shape == "tall":  # 3px wide body, h=6..8
        bh = max(4, h - 2)
        y_top = y_bottom - h + 1
        # Neck (1px wide)
        c.set(x + 1, y_top, cap_col)
        c.set(x + 1, y_top + 1, c_bright)
        # Body (3px wide)
        for yy in range(y_top + 2, y_bottom + 1):
            c.set(x, yy, c_glint if yy == y_top + 3 else c_bright)
            c.set(x + 1, yy, c_mid)
            c.set(x + 2, yy, c_dark)
        if label_col and bh >= 4:
            ly = y_bottom - 2
            c.set(x, ly, label_col)
            c.set(x + 1, ly, label_col)
    elif shape == "square":  # 4px wide squat whiskey decanter
        y_top = y_bottom - h + 1
        c.set(x + 1, y_top, cap_col)
        c.set(x + 2, y_top, cap_col)
        for yy in range(y_top + 1, y_bottom + 1):
            c.set(x, yy, c_glint if yy <= y_top + 2 else c_bright)
            c.set(x + 1, yy, c_bright if yy == y_top + 1 else c_mid)
            c.set(x + 2, yy, c_mid)
            c.set(x + 3, yy, c_dark)
        if label_col:
            ly = y_bottom - 2
            c.set(x + 1, ly, label_col)
            c.set(x + 2, ly, label_col)
    elif shape == "flask":  # 4px round cognac/liqueur bottle
        y_top = y_bottom - h + 1
        c.set(x + 1, y_top, cap_col)
        c.set(x + 1, y_top + 1, c_mid)
        for yy in range(y_top + 2, y_bottom + 1):
            is_mid = (y_top + 2 < yy < y_bottom)
            if is_mid:
                c.set(x, yy, c_glint)
                c.set(x + 1, yy, c_bright)
                c.set(x + 2, yy, c_mid)
                c.set(x + 3, yy, c_dark)
            else:
                c.set(x + 1, yy, c_bright)
                c.set(x + 2, yy, c_dark)
        if label_col:
            c.set(x + 1, y_bottom - 1, label_col)


# ---------------------------------------------------------------------------
# 1. mo2k-c06-bar-counter-mahog (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_bar_counter_mahog():
    c = Canvas(4, 2)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    mp = P["maple"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    kr = P["kuro"]

    # Ground contact shadow (bottom-right offset)
    c.rect(3, 29, 62, 30, P["asphalt"][0])
    c.vline(62, 13, 30, P["asphalt"][0])

    # Main cabinet body (x=2..61, y=13..28)
    c.rect(2, 14, 61, 28, dw[1])
    c.vline(2, 13, 29, dw[0])
    c.vline(61, 13, 29, dw[0])
    c.hline(2, 61, 29, dw[0])

    # Glowing under-bar warm amber LED strip (y=14) & warm mahogany wash (y=15..16)
    for x in range(3, 61):
        if x % 6 in (1, 2, 3):
            c.set(x, 14, yl[5])
        elif x % 6 in (0, 4):
            c.set(x, 14, og[4])
        else:
            c.set(x, 14, yl[4])
        c.set(x, 15, mp[3] if x % 6 in (1, 2, 3) else ch[3])

    # 4 recessed mahogany wainscoting panels (y=16..25)
    panel_spans = [(5, 16), (19, 30), (33, 44), (47, 58)]
    # Pilasters between panels with brass accent studs
    for px in [3, 4, 17, 18, 31, 32, 45, 46, 59, 60]:
        for y in range(16, 27):
            col = wd[3] if (px % 2 == 1 and y < 20) else (dw[3] if px % 2 == 1 else dw[2])
            c.set(px, y, col)
    for stud_x in [4, 17, 31, 45, 59]:
        c.set(stud_x, 16, yl[3])

    for (x1, x2) in panel_spans:
        # Outer recessed groove
        c.hline(x1, x2, 16, dw[0])
        c.vline(x1, 16, 25, dw[0])
        c.hline(x1, x2, 25, dw[3])
        c.vline(x2, 16, 25, dw[2])
        # Raised inner mahogany bevel warmed by LED from above
        for y in range(17, 25):
            for x in range(x1 + 1, x2):
                if y == 17:
                    c.set(x, y, ch[4] if (x1 + 2 <= x <= x2 - 2) else wd[3])
                elif y == 18:
                    c.set(x, y, mp[2])
                elif y <= 21:
                    c.set(x, y, dw[3] if (x + y) % 5 != 0 else wd[2])
                else:
                    c.set(x, y, dw[2] if y < 24 else dw[1])

    # Recessed dark kickplate (y=26..28)
    c.rect(3, 26, 60, 28, dw[0])
    c.hline(3, 60, 26, dw[1])

    # Polished Brass Footrail (y=27..28) + 4 Mounting Brackets
    c.hline(3, 60, 27, yl[4])
    c.hline(5, 24, 27, yl[5])
    c.set(8, 27, cr[6])
    c.set(9, 27, cr[6])
    c.hline(3, 60, 28, yl[2])
    for bx in [7, 22, 41, 56]:
        c.set(bx, 26, yl[2])
        c.set(bx, 27, yl[5])
        c.set(bx, 28, yl[3])
        c.set(bx, 29, yl[1])

    # Class A Overhanging Polished Mahogany Countertop (x=1..62, y=5..13 -> 9px total slab!)
    c.box(1, 5, 62, 13, dw[0])
    # Outer trim frame on top plane
    c.hline(2, 61, 5, dw[2])
    c.hline(2, 61, 6, wd[4])
    # Deep glossy dark-mahogany slab interior (y=7..11)
    for y in range(7, 12):
        for x in range(2, 62):
            base = dw[3] if y >= 9 else dw[4]
            # Subtle horizontal mahogany grain & diagonal lacquer gloss bands
            if (x + y * 2) in (18, 19, 20, 38, 39, 53, 54):
                col = ch[4] if y < 10 else wd[4]
            elif (x * 3 + y) % 11 == 0:
                col = mp[2]
            else:
                col = base
            c.set(x, y, col)
    # Recessed bartender brass inlay line at y=7
    c.hline(4, 59, 7, wd[2])
    # Rounded front bullnose highlight (y=12) + underside lip (y=13)
    for x in range(2, 62):
        c.set(x, 12, ch[6] if x < 22 else (ch[5] if x < 46 else wd[5]))
        c.set(x, 13, dw[2])
    # Brass corner caps on bullnose
    for cx in [2, 3, 60, 61]:
        c.set(cx, 12, yl[4])
        c.set(cx, 11, yl[3])

    # --- Bar-Top Props ---
    # 1) Left: Warm glowing pleated brass bar lamp (x=7..11, y=2..9) + olive dish (x=13..16, y=8..10)
    c.hline(8, 10, 9, yl[2])
    c.set(9, 8, yl[4])
    c.set(9, 7, yl[3])
    # Lamp shade (y=2..6)
    c.hline(8, 10, 2, og[3])
    c.rect(7, 3, 11, 5, og[4])
    c.rect(8, 3, 10, 5, yl[5])
    c.set(9, 4, cr[6])
    c.hline(7, 11, 6, og[5])
    # Small ceramic olive bowl
    c.rect(13, 8, 16, 10, wh[4])
    c.set(14, 8, P["moss"][4])
    c.set(15, 8, P["moss"][3])
    c.set(14, 9, P["red"][3])

    # 2) Center-left: Black rubber bartender spill mat (x=20..36, y=7..10)
    c.rect(20, 7, 36, 10, kr[1])
    for mx in range(21, 36, 2):
        c.set(mx, 8, kr[2])
        c.set(mx + 1, 9, kr[2])
    # Stainless Cocktail Shaker on mat (x=22..25, y=1..9)
    c.hline(23, 24, 1, st[5])
    c.rect(22, 2, 25, 3, st[4])
    c.hline(21, 26, 4, wh[6])  # shaker cap rim
    for sy in range(5, 10):
        c.set(21, sy, st[1])
        c.set(22, sy, wh[6] if sy < 8 else st[6])
        c.set(23, sy, st[5])
        c.set(24, sy, st[3])
        c.set(25, sy, st[2])
        c.set(26, sy, st[0])
    # Brass jigger (x=28..30, y=5..9)
    c.hline(28, 30, 5, yl[5])
    c.set(29, 6, yl[4])
    c.set(29, 7, yl[3])
    c.hline(28, 30, 8, yl[4])
    c.hline(28, 30, 9, yl[2])
    # Cut green lime & lemon on mat (x=32..35, y=7..9)
    c.rect(32, 8, 33, 9, P["foliage"][5])
    c.set(32, 8, P["foliage"][6])
    c.rect(34, 7, 35, 8, yl[5])

    # 3) Center-right: Classic V-bowl Martini Glass with olive pick (x=40..46, y=1..10)
    c.hline(40, 46, 2, wh[6])
    c.hline(41, 45, 3, gl[6])
    c.hline(41, 45, 4, cr[5])  # dry martini liquid surface
    c.hline(42, 44, 5, gl[5])
    c.set(43, 6, gl[6])
    c.vline(43, 7, 9, gl[5])
    c.hline(41, 45, 10, gl[6])
    # Olive on brass pick
    c.set(45, 1, yl[4])
    c.set(44, 3, P["moss"][4])
    c.set(43, 3, P["red"][3])

    # 4) Right: Old Fashioned Whiskey Rocks Glass on coaster + cocktail napkins (x=49..59)
    c.hline(50, 55, 10, P["cedar"][4])  # cork coaster
    c.vline(51, 5, 9, gl[6])
    c.vline(54, 5, 9, gl[4])
    c.hline(52, 53, 5, wh[6])
    c.hline(51, 54, 9, gl[5])
    c.rect(52, 7, 53, 8, og[4])
    c.set(52, 8, og[5])
    c.set(52, 6, wh[6])  # crystal ice cube glint
    c.set(54, 5, og[5])  # orange peel twist on rim
    # Stack of dark cocktail napkins with gold monogram dot
    c.rect(57, 8, 59, 10, kr[2])
    c.hline(57, 59, 8, kr[3])
    c.set(58, 9, yl[4])

    return c.save(PIECES_DIR / "mo2k-c06-bar-counter-mahog.png")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-liquor-backbar-lg (4x3 = 64x48, Class A)
# ---------------------------------------------------------------------------
def gen_liquor_backbar_lg():
    c = Canvas(4, 3)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    gl = P["glass"]
    wh = P["white"]
    st = P["steel"]

    # Ground shadow
    c.rect(2, 46, 62, 47, P["asphalt"][0])
    c.vline(62, 34, 47, P["asphalt"][0])

    # --- Class A Top Roof Plane (x=2..61, y=2..8 -> 7px flat top!) ---
    c.box(2, 2, 61, 8, dw[0])
    for y in range(3, 8):
        for x in range(3, 61):
            col = dw[3] if y <= 5 else dw[2]
            if (x + y * 5) % 13 == 0:
                col = wd[3]
            elif y == 3 and x < 45:
                col = wd[3]
            c.set(x, y, col)
    # Overhanging crown cornice edge (y=8..10, x=1..62)
    c.hline(1, 62, 8, ch[5])
    c.hline(2, 35, 8, ch[6])
    c.hline(1, 62, 9, wd[3])
    # Brass dentil frieze dots at y=9
    for dx in range(4, 60, 4):
        c.set(dx, 9, yl[3])
    c.hline(2, 61, 10, dw[0])  # cornice eave shadow

    # --- Upper Backlit Display Section (y=11..31, x=2..61) ---
    c.rect(2, 11, 61, 31, dw[1])
    c.vline(2, 11, 31, dw[0])
    c.vline(61, 11, 31, dw[0])

    bays = [(5, 19), (23, 40), (44, 58)]
    # Backlit amber-mirror panels inside the 3 bays
    for bi, (bx1, bx2) in enumerate(bays):
        for y in range(11, 31):
            for x in range(bx1, bx2 + 1):
                # Warm golden backlight strongest near shelves (y=19, y=28..30)
                if y in (11,):
                    col = dw[2]  # arch shadow under cornice
                elif y in (19, 28, 29):
                    col = cr[6] if (bx1 + 2 <= x <= bx2 - 2) else yl[5]
                elif y in (18, 26, 27):
                    col = yl[5] if (x + y) % 3 != 0 else cr[5]
                elif y in (16, 17, 24, 25):
                    col = cr[4]
                else:
                    # Upper smoky mirror reflection
                    col = gl[4] if (x - y) in (8, 9, 26, 27, 44) else cr[3]
                c.set(x, y, col)
        # Subtle carved wooden arch corners at top of each bay (y=11..12)
        c.set(bx1, 11, dw[1])
        c.set(bx1 + 1, 11, dw[2])
        c.set(bx1, 12, dw[2])
        c.set(bx2, 11, dw[1])
        c.set(bx2 - 1, 11, dw[2])
        c.set(bx2, 12, dw[2])

    # Fluted mahogany pilasters with warm brass sconces/capitals
    for px in [3, 4, 20, 21, 22, 41, 42, 43, 59, 60]:
        for y in range(11, 32):
            c.set(px, y, wd[3] if px in (3, 21, 42, 59) else dw[2])
    for cap_x in [3, 21, 42, 59]:
        c.hline(cap_x, cap_x + 1, 12, yl[4])
        c.set(cap_x, 15, yl[5])  # mini warm pilaster sconce dot
        c.set(cap_x, 16, og[4])

    # Upper glass/wood shelves in Bay 1 & Bay 3 (y=20..21)
    for (bx1, bx2) in [bays[0], bays[2]]:
        c.hline(bx1, bx2, 20, gl[6])
        c.hline(bx1, bx2, 21, wd[3])

    # Center Bay (Bay 2: x=23..40): Hanging brass stemware rack at top (y=11..16)
    for gx in [25, 28, 31, 34, 37]:
        c.set(gx, 11, yl[3])
        c.vline(gx, 12, 13, gl[6])
        c.hline(gx - 1, gx + 1, 14, wh[6])
        c.hline(gx - 1, gx + 1, 15, gl[5])

    # Center Bay stepped illuminated 2-tier liquor risers (back shelf y=23, front shelf y=30)
    c.hline(23, 40, 23, yl[5])
    c.hline(23, 40, 24, wd[3])

    # Lower glowing LED shelf across all 3 bays (y=30..31)
    for (bx1, bx2) in bays:
        c.hline(bx1, bx2, 30, yl[5])
        c.hline(bx1, bx2, 31, dw[3])

    # --- Jewel-Toned Liquor Bottles ---
    # Bay 1 Upper (y_bottom=19)
    draw_bottle(c, 6, 19, 7, "red", "tall", cr[6])
    draw_bottle(c, 10, 19, 6, "orange", "square", cr[5])
    draw_bottle(c, 15, 19, 7, "green", "tall", yl[5])
    # Bay 1 Lower (y_bottom=29)
    draw_bottle(c, 6, 29, 7, "blue", "tall", wh[6], st[5])
    draw_bottle(c, 10, 29, 6, "glass", "square", wh[6], wh[6])
    draw_bottle(c, 15, 29, 7, "orange", "flask", yl[5])

    # Bay 2 Back Tier (y_bottom=22)
    draw_bottle(c, 24, 22, 6, "foliage", "tall", yl[5], yl[4])  # Champagne
    draw_bottle(c, 28, 22, 6, "orange", "tall", cr[6])
    draw_bottle(c, 32, 22, 6, "maple", "square", cr[5])
    draw_bottle(c, 37, 22, 6, "teal", "tall", wh[6], st[5])
    # Bay 2 Front Tier (y_bottom=29)
    draw_bottle(c, 24, 29, 5, "yellow", "square", cr[6])
    draw_bottle(c, 29, 29, 6, "red", "tall", wh[6])
    draw_bottle(c, 33, 29, 5, "blue", "flask", cr[6], st[5])
    draw_bottle(c, 37, 29, 6, "orange", "tall", yl[5])

    # Bay 3 Upper (y_bottom=19)
    draw_bottle(c, 45, 19, 7, "yellow", "tall", P["foliage"][5])  # Chartreuse
    draw_bottle(c, 49, 19, 6, "maple", "flask", cr[6])
    draw_bottle(c, 54, 19, 7, "pink", "tall", wh[6])
    # Bay 3 Lower (y_bottom=29)
    draw_bottle(c, 45, 29, 7, "green", "tall", cr[6])
    draw_bottle(c, 49, 29, 6, "orange", "square", cr[5])
    draw_bottle(c, 54, 29, 7, "glass", "tall", P["blue"][4], st[5])

    # --- Projecting Lower Credenza Counter & Cabinet (x=1..62, y=32..45) ---
    c.box(1, 32, 62, 36, dw[0])
    # 4px visible 3/4 counter ledge (y=32..35) + bullnose lip (y=36)
    for y in range(32, 36):
        for x in range(2, 62):
            c.set(x, y, wd[4] if y == 33 else (dw[4] if y < 35 else wd[3]))
    c.hline(2, 61, 35, ch[5])
    c.hline(2, 61, 36, dw[1])

    # Sculpted silver ice bucket with ice & tongs (left) + copper Moscow Mule mug & menu (right)
    c.hline(7, 11, 29, gl[6])  # glistening ice cubes
    c.set(8, 29, wh[6])
    c.set(10, 29, wh[6])
    for iy in range(30, 35):
        c.set(6, iy, st[1])
        c.set(7, iy, wh[5])
        c.set(8, iy, st[5])
        c.set(9, iy, st[4])
        c.set(10, iy, st[3])
        c.set(11, iy, st[1])
    c.set(6, 31, yl[4])   # brass ring ear
    c.set(11, 31, yl[3])
    # Copper Moscow Mule mug + dark leather menu folder on right credenza
    c.rect(50, 30, 52, 33, og[4])
    c.set(50, 31, yl[5])
    c.set(53, 31, og[3])  # mug handle
    c.set(51, 29, P["foliage"][5])  # mint sprig
    c.rect(55, 32, 59, 34, dw[1])
    c.hline(55, 59, 32, yl[4])

    # Lower 4 mahogany cabinet doors (y=37..45, x=2..61)
    c.rect(2, 37, 61, 45, dw[1])
    c.vline(2, 37, 45, dw[0])
    c.vline(61, 37, 45, dw[0])
    doors = [(4, 16), (18, 30), (33, 45), (47, 59)]
    for di, (dx1, dx2) in enumerate(doors):
        c.box(dx1, 38, dx2, 44, dw[0])
        c.rect(dx1 + 1, 39, dx2 - 1, 43, dw[2])
        c.hline(dx1 + 1, dx2 - 1, 39, dw[3])
        # Brass door handles
        hx = dx2 - 2 if di % 2 == 0 else dx1 + 2
        c.vline(hx, 40, 42, yl[4])
        c.set(hx, 40, yl[5])
    c.hline(2, 61, 45, dw[0])

    return c.save(PIECES_DIR / "mo2k-c06-liquor-backbar-lg.png")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-beer-tap-tower-4 (2x2 = 32x32, Class C)
# ---------------------------------------------------------------------------
def gen_beer_tap_tower_4():
    c = Canvas(2, 2)
    st = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    dw = P["darkwood"]
    wd = P["wood"]
    gl = P["glass"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, P["asphalt"][0])

    # Base mahogany bar pad + recessed brushed stainless drip tray (x=3..28, y=19..29)
    c.box(3, 19, 28, 29, st[0])
    # Back dark-wood mounting collar strip (y=19..21)
    c.rect(4, 19, 20, 21, dw[3])
    c.hline(4, 20, 19, wd[4])
    # Stainless drip tray 3/4 top surface (y=20..26)
    c.rect(4, 21, 27, 26, st[4])
    c.hline(4, 27, 20, st[5])
    # Perforated drain slots on grate
    for sy in [22, 24, 25]:
        for sx in range(6, 26, 3):
            c.set(sx, sy, st[1])
            c.set(sx + 1, sy, st[2])
    # Front stainless bullnose rim (y=27) & front skirt (y=28)
    c.hline(4, 27, 27, st[6])
    c.hline(5, 15, 27, wh[5])
    c.hline(4, 27, 28, st[2])

    # --- Polished Brass T-Tower Column & Crossbar ---
    # Elliptical brass mounting flange on counter (x=9..15, y=21..23)
    c.rect(9, 21, 15, 23, yl[3])
    c.hline(10, 14, 21, yl[5])
    c.hline(9, 15, 23, yl[1])

    # Vertical cylindrical brass column (x=10..14, y=11..22)
    for y in range(11, 22):
        c.set(10, y, yl[1])
        c.set(11, y, cr[6] if y % 3 != 0 else yl[5])
        c.set(12, y, yl[4])
        c.set(13, y, yl[3])
        c.set(14, y, yl[1])

    # Horizontal brass T-crossbar (x=4..20, y=8..11)
    c.box(4, 8, 20, 11, yl[0])
    c.hline(5, 19, 8, yl[5])
    c.hline(6, 14, 8, cr[6])
    c.hline(5, 19, 9, yl[4])
    c.hline(5, 19, 10, yl[3])
    c.hline(5, 19, 11, yl[1])
    # Decorative brass end caps
    c.vline(3, 9, 10, yl[3])
    c.vline(21, 9, 10, yl[2])

    # 4 Craft Beer Tap Handles (y=1..7) + 4 Chrome Pour Faucets (y=12..15)
    taps = [
        (5, P["green"][4], P["green"][2], yl[4]),      # Hop IPA green
        (9, P["cedar"][5], P["cedar"][3], og[4]),      # Amber Ale wood
        (14, P["red"][4], P["red"][2], cr[6]),         # Crimson Sour
        (18, P["blue"][4], P["navy"][2], yl[5]),       # Midnight Porter indigo/gold
    ]
    for tx, col_hi, col_lo, badge_col in taps:
        # Brass finial top cap + sculpted tap handle grip (y=1..6)
        c.set(tx, 1, yl[5])
        c.set(tx + 1, 1, yl[3])
        for ty in range(2, 6):
            c.set(tx, ty, badge_col if ty == 3 else col_hi)
            c.set(tx + 1, ty, col_lo)
        # Brass ferrule joining T-bar (y=6..7)
        c.set(tx, 6, yl[5])
        c.set(tx + 1, 6, yl[3])
        c.set(tx, 7, st[5])
        c.set(tx + 1, 7, st[3])
        # Lower chrome draft faucet & angled spout (y=12..15)
        c.set(tx, 12, st[6])
        c.set(tx + 1, 12, st[3])
        c.set(tx, 13, st[5])
        c.set(tx + 1, 13, st[2])
        c.set(tx, 14, st[4])

    # --- Frothy Golden IPA Pint Glass on right side of drip tray (x=21..27, y=14..25) ---
    # Thick creamy white foam head (3/4 ellipse top y=14..17)
    c.hline(22, 26, 14, wh[6])
    c.rect(21, 15, 27, 17, wh[6])
    c.hline(22, 26, 17, cr[5])
    c.set(27, 16, cr[4])
    # Glowing amber-gold IPA beer body (y=18..24)
    for py in range(18, 25):
        xL = 21 if py < 22 else 22
        xR = 27 if py < 22 else 26
        for px in range(xL, xR + 1):
            if px == xL:
                c.set(px, py, gl[6])
            elif px == xL + 1:
                c.set(px, py, yl[5])
            elif px == xR:
                c.set(px, py, og[2])
            else:
                c.set(px, py, og[4] if py >= 21 else yl[4])
    # Rising carbonation sparkle dots
    c.set(24, 20, cr[6])
    c.set(23, 22, yl[5])
    # Heavy clear glass base (y=25)
    c.hline(22, 26, 25, gl[6])
    c.set(26, 25, gl[4])

    return c.save(PIECES_DIR / "mo2k-c06-beer-tap-tower-4.png")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-wine-cellar-wall (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_wine_cellar_wall():
    c = Canvas(3, 3)
    kr = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    gl = P["glass"]
    wh = P["white"]
    fl = P["foliage"]
    mp = P["maple"]
    rd = P["red"]
    tl = P["teal"]

    # Ground contact shadow
    c.rect(3, 46, 46, 47, P["asphalt"][0])
    c.vline(46, 9, 47, P["asphalt"][0])

    # --- Class A 3/4 Matte-Black Cabinet Top Plane (x=2..45, y=2..8 -> 7px flat top!) ---
    c.box(2, 2, 45, 8, kr[0])
    for y in range(3, 8):
        for x in range(3, 45):
            c.set(x, y, kr[3] if (y <= 4 and x < 34) else kr[2])
    # Flush climate-control top exhaust vent slots
    for vx in range(6, 20, 3):
        c.hline(vx, vx + 1, 4, kr[0])
        c.hline(vx, vx + 1, 6, kr[0])
    # Crisp front top cornice highlight (y=8)
    c.hline(2, 45, 8, kr[5])
    c.hline(3, 26, 8, st[4])

    # Climate control fascia header (y=9..11)
    c.rect(2, 9, 45, 11, kr[1])
    c.vline(2, 9, 45, kr[0])
    c.vline(45, 9, 45, kr[0])
    # Digital temperature controller readout ("13°C" cyan LEDs in center x=19..28)
    c.rect(19, 9, 28, 11, kr[0])
    c.set(21, 10, tl[5])
    c.set(23, 10, gl[6])
    c.set(24, 10, tl[4])
    c.set(26, 10, og[4])  # cooling status amber dot

    # --- 3 Full-Height Black-Mullion Chilled Glass Doors (y=12..43) ---
    c.rect(2, 12, 45, 43, kr[0])
    door_bays = [(4, 14), (17, 30), (33, 43)]

    for bi, (bx1, bx2) in enumerate(door_bays):
        # Inner steel door gasket frame
        c.box(bx1 - 1, 12, bx2 + 1, 43, kr[2])
        # Warm amber LED interior cavity glow
        for y in range(13, 43):
            for x in range(bx1, bx2 + 1):
                if y == 13:
                    c.set(x, y, og[4] if x % 2 == 0 else yl[5])  # top LED strip
                elif (x == bx1 or x == bx2):
                    c.set(x, y, cd[3])  # warm side rack glow
                else:
                    c.set(x, y, wd[1] if y > 36 else dw_or_warm(y))

    # Populate Left Bay (x=4..14): 6 horizontal cedar racks of Bordeaux bottles (necks & punts)
    for row_y in range(16, 42, 4):
        c.hline(4, 14, row_y + 2, cd[4])  # cedar shelf slat
        for bx in [5, 8, 11]:
            # Dark bottle punt / capsule
            is_foil = ((bx + row_y) % 3 == 0)
            b_col = fl[1] if (bx + row_y) % 2 == 0 else mp[1]
            c.rect(bx, row_y, bx + 1, row_y + 1, b_col)
            c.set(bx, row_y, rd[3] if is_foil else yl[4])
            c.set(bx + 1, row_y + 1, wh[5] if is_foil else fl[3])

    # Populate Center Bay (x=17..30): 4 angled display sommelier shelves showing full vintage bottles!
    for tier_i, sy in enumerate([18, 25, 32, 39]):
        c.hline(17, 30, sy + 2, cd[4])
        c.hline(17, 30, sy + 3, wd[2])
        bottles_x = [18, 22, 26]
        for j, bx in enumerate(bottles_x):
            is_champ = ((tier_i + j) % 3 == 1)
            body_hi = P["green"][3] if is_champ else (rd[3] if j == 1 else fl[2])
            body_lo = P["green"][1] if is_champ else mp[1]
            foil = yl[5] if is_champ else (rd[4] if j != 2 else cr[5])
            # Angled 3/4 bottle silhouette (neck up-left, body down-right)
            c.set(bx + 1, sy - 2, foil)
            c.set(bx + 1, sy - 1, foil)
            c.rect(bx, sy, bx + 2, sy + 1, body_lo)
            c.set(bx, sy, body_hi)
            # Crisp parchment vintage label
            c.set(bx + 1, sy, cr[6])
            c.set(bx + 1, sy + 1, cr[5])

    # Populate Right Bay (x=33..43): Clean X-diagonal cedar diamond wine cubbies
    c.rect(33, 14, 43, 41, fl[0])
    # Cluster of bottle ends inside top/mid/left/right diamond quadrants
    for y in range(15, 41):
        for x in range(34, 43):
            u = (x - 33)
            v = (y - 14) % 10
            if (u + v) in (5, 10, 15) or (u - v) in (-5, 0, 5):
                c.set(x, y, cd[4])  # crisp diagonal cedar lattice dividers
            else:
                # Deep emerald/burgundy wine bottle clusters with calm brass/ruby capsules
                if (x + y) % 4 == 0:
                    c.set(x, y, rd[3] if (y // 10) % 2 == 0 else yl[4])
                elif (x + y) % 2 == 0:
                    c.set(x, y, fl[2] if (y // 10) % 2 == 1 else mp[2])
                else:
                    c.set(x, y, mp[1])

    # Subtle Clean Upper-Left Chilled-Glass Glints (never noisy staircase over bottles!)
    for (bx1, bx2) in door_bays:
        for d in range(4):
            c.set(bx1 + 1 + d, 18 - d, gl[6])
            c.set(bx1 + 2 + d, 19 - d, gl[4])
        for d in range(3):
            c.set(bx2 - 3 + d, 35 - d, gl[5])
    # Slim vertical brass door pulls
    for hx in [14, 29, 34]:
        c.vline(hx, 24, 31, yl[4])
        c.set(hx, 24, yl[5])

    # Lower kickplate & condenser grille (y=44..45)
    c.rect(2, 44, 45, 45, kr[1])
    for gx in range(5, 43, 4):
        c.hline(gx, gx + 1, 44, kr[0])
    c.hline(2, 45, 45, kr[0])

    return c.save(PIECES_DIR / "mo2k-c06-wine-cellar-wall.png")


def dw_or_warm(y: int):
    return P["wood"][2] if y % 7 in (1, 2) else P["darkwood"][1]


# ---------------------------------------------------------------------------
# 5. mo2k-c06-wine-barrel-table (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def gen_wine_barrel_table():
    c = Canvas(2, 2)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    fl = P["foliage"]
    rd = P["red"]
    yl = P["yellow"]
    cr = P["cream"]
    gl = P["glass"]
    wh = P["white"]
    mp = P["maple"]

    # Elliptical ground contact shadow (y=28..30)
    c.ellipse_fill(16.0, 29.0, 10.5, 2.0, P["asphalt"][0])

    # --- Bulging Iron-Banded Oak Wine Barrel Body (y=14..29) ---
    for y in range(14, 29):
        # Slight barrel bilge curve: wider in middle (y=19..24 -> halfw=9.5), narrower top/bottom (8.5)
        t = (y - 21.0) / 7.5
        halfw = int(round(9.6 - 1.3 * (t * t)))
        xL = 16 - halfw
        xR = 15 + halfw
        for x in range(xL, xR + 1):
            if x == xL or x == xR or y == 28:
                c.set(x, y, dw[0])
                continue
            # Under-tabletop eave shadow at y=14..15
            if y <= 15:
                c.set(x, y, dw[1] if x < 16 else dw[0])
                continue
            # Cylindrical 3/4 oak stave shading + vertical stave grooves
            rel = (x - xL) / max(1, (xR - xL))
            if x in (10, 14, 18, 22):
                col = dw[2] if rel < 0.6 else dw[1]  # stave seam
            elif rel < 0.18:
                col = wd[4]
            elif rel < 0.48:
                col = cd[4] if y % 4 != 0 else wd[5]
            elif rel < 0.74:
                col = wd[3]
            else:
                col = wd[2] if rel < 0.88 else dw[1]
            c.set(x, y, col)

    # Two curved riveted wrought-iron barrel hoops (following 3/4 cylinder arc!)
    for base_hy in [17, 24]:
        for x in range(7, 25):
            curve = 1 if 11 <= x <= 20 else 0
            hy = base_hy + curve
            if c.get(x, hy) != TRANSPARENT:
                is_edge = (x <= 8 or x >= 23)
                c.set(x, hy, kr[0] if is_edge else (kr[3] if x < 15 else kr[2]))
                c.set(x, hy + 1, kr[0] if is_edge else kr[1])
                if x in (9, 13, 18, 22):
                    c.set(x, hy, st[5] if x < 16 else st[3])  # iron rivets

    # --- Class A Deep Elliptical Round Oak Tabletop (x=4..27, y=5..14 -> 10px ellipse!) ---
    # Thick 2px wooden front rim first (shifted +2px down)
    c.ellipse_fill(15.5, 10.5, 11.8, 4.3, dw[0])
    c.ellipse_fill(15.5, 10.2, 11.0, 3.8, wd[2])
    # Top elliptical oak surface (centered at 15.5, 9.0, rx=11.5, ry=4.2 -> y=5..13)
    c.ellipse_fill(15.5, 9.0, 11.5, 4.2, dw[0])
    for y in range(5, 14):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.7
            dy = (y - 9.0) / 3.5
            if dx * dx + dy * dy <= 1.0:
                if y in (7, 10):
                    col = wd[4] if x < 20 else wd[3]  # plank seam
                elif dy < -0.55 and dx < 0.3:
                    col = cd[6]  # top-left rim highlight
                elif dx < 0.25:
                    col = cd[5]
                else:
                    col = cd[4]
                c.set(x, y, col)

    # --- Wine Bottle, Two Stemmed Glasses & Artisanal Cheese Board on Top ---
    # 1) Rustic dark-wood charcuterie/cheese board (x=17..25, y=8..11)
    c.rect(17, 8, 24, 11, wd[2])
    c.hline(17, 24, 8, wd[3])
    # Golden aged cheddar wedge + white brie + burgundy grapes
    c.rect(18, 8, 20, 10, yl[5])
    c.set(18, 10, P["orange"][4])
    c.rect(21, 9, 22, 10, cr[6])
    c.set(22, 8, mp[3])
    c.set(23, 8, P["pink"][3])
    c.set(23, 9, mp[2])

    # 2) Tall vintage Bordeaux red wine bottle (x=9..12, y=1..10)
    c.hline(10, 11, 1, rd[4])  # crimson foil capsule
    c.hline(10, 11, 2, rd[3])
    c.hline(10, 11, 3, fl[2])
    for by in range(4, 11):
        c.set(9, by, P["green"][4] if by < 7 else fl[3])
        c.set(10, by, fl[2])
        c.set(11, by, fl[1])
        c.set(12, by, fl[0])
    # Parchment label on bottle (y=6..8)
    c.rect(10, 6, 11, 8, cr[6])
    c.set(10, 7, rd[3])

    # 3) Two stemmed crystal red-wine glasses (left x=5..7, y=5..10; center x=14..16, y=6..11)
    for gx, gy in [(5, 5), (14, 6)]:
        c.hline(gx, gx + 2, gy, wh[6])
        c.hline(gx, gx + 2, gy + 1, gl[5])
        c.hline(gx, gx + 2, gy + 2, rd[4])
        c.set(gx + 1, gy + 2, rd[3])
        c.set(gx + 1, gy + 3, gl[5])
        c.set(gx + 1, gy + 4, gl[6])
        c.hline(gx, gx + 2, gy + 5, gl[5])

    return c.save(PIECES_DIR / "mo2k-c06-wine-barrel-table.png")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-bar-stool-leather (1x2 = 16x32, Class C)
# ---------------------------------------------------------------------------
def gen_bar_stool_leather():
    c = Canvas(1, 2)
    ch = P["cha"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    cr = P["cream"]

    # Ground contact shadow ellipse
    c.hline(4, 12, 29, P["asphalt"][0])
    c.hline(3, 13, 30, P["asphalt"][0])

    # Back splayed walnut legs (ending higher at y=26, darker tone for 3/4 depth!)
    c.vline(6, 16, 26, dw[1])
    c.vline(9, 16, 26, dw[0])

    # Circular polished brass footrest ring wrapping OUTSIDE the legs (x=2..13, y=21..24, 3/4 ellipse!)
    c.hline(5, 10, 21, yl[2])  # back arc behind front legs
    c.set(3, 22, yl[4])
    c.set(2, 22, yl[3])
    c.set(12, 22, yl[2])
    c.set(13, 22, yl[1])
    c.set(2, 23, yl[4])
    c.set(3, 23, yl[5])
    c.set(12, 23, yl[3])
    c.set(13, 23, yl[2])

    # Front splayed walnut legs (splaying from x=5..10 down to x=3..12 at y=29 + brass Sabot tips!)
    for y in range(16, 28):
        lx = 5 if y < 19 else (4 if y < 24 else 3)
        rx = 10 if y < 19 else (11 if y < 24 else 12)
        c.set(lx, y, wd[4] if y < 22 else wd[3])
        c.set(lx + 1, y, dw[2])
        c.set(rx - 1, y, dw[2])
        c.set(rx, y, dw[0])

    # Front arc of circular brass footrest ring crossing IN FRONT of front legs! (y=24)
    c.hline(4, 11, 24, yl[4])
    c.hline(5, 8, 24, yl[5])
    c.set(6, 24, cr[6])

    # Gleaming brass leg Sabot tips (y=28..29)
    c.rect(3, 28, 4, 29, yl[4])
    c.set(3, 28, yl[5])
    c.rect(11, 28, 12, 29, yl[3])
    c.set(12, 29, yl[1])

    # Brass swivel column hub under seat (x=6..9, y=16..17)
    c.hline(6, 9, 16, yl[4])
    c.set(7, 16, yl[5])
    c.hline(7, 8, 17, yl[2])

    # --- Sculpted Crescent Low Cognac-Leather Backrest (x=3..12, y=4..10) ---
    c.hline(5, 10, 4, dw[1])
    c.hline(4, 11, 5, ch[6])
    c.set(4, 5, dw[1])
    c.set(11, 5, dw[1])
    for y in range(6, 10):
        c.set(3, y, dw[1])
        c.set(4, y, ch[5])
        for x in range(5, 11):
            if x == 7:
                c.set(x, y, ch[2])  # center vertical quilt seam
            elif x < 7:
                c.set(x, y, ch[3])  # inner shaded curve
            else:
                c.set(x, y, fw[4])  # inner lit curve catching top-left light
        c.set(11, y, ch[3])
        c.set(12, y, dw[0])

    # --- Wider Projecting Round 3/4 Swivel Seat Cushion (x=2..13, y=10..15) ---
    c.hline(4, 11, 10, dw[1])  # shadow crease at back of seat cushion
    for y in range(11, 14):
        xL = 3 if y == 11 else 2
        xR = 12 if y == 11 else 13
        c.set(xL, y, dw[1])
        for x in range(xL + 1, xR):
            if y == 11 and x <= 8:
                c.set(x, y, ch[6])
            elif x <= 9:
                c.set(x, y, fw[4] if y < 13 else fw[3])
            else:
                c.set(x, y, ch[4] if y < 13 else ch[3])
        c.set(xR, y, dw[0])
    c.set(5, 11, cr[5])  # soft cognac leather sheen

    # Curved 2px front bolster & brass upholstery tacks (y=14..15)
    c.hline(3, 12, 14, ch[3])
    c.set(2, 14, dw[1])
    c.set(13, 14, dw[0])
    for sx in [4, 7, 10]:
        c.set(sx, 14, yl[4])
    c.hline(3, 12, 15, dw[0])
    c.hline(5, 10, 15, dw[2])

    return c.save(PIECES_DIR / "mo2k-c06-bar-stool-leather.png")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-cocktail-shaker-s (2x1 = 32x16, Class B)
# ---------------------------------------------------------------------------
def gen_cocktail_shaker_s():
    c = Canvas(2, 1)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    yl = P["yellow"]
    gl = P["glass"]

    # Ground shadow & black rubber bar spill mat (x=1..30, y=5..15)
    c.hline(2, 30, 15, P["asphalt"][0])
    c.box(1, 5, 30, 14, kr[0])
    for y in range(6, 14):
        for x in range(2, 30):
            c.set(x, y, kr[2] if (x + y) % 2 == 0 else kr[1])
    c.hline(2, 29, 14, kr[0])

    # --- Left: Brushed Stainless 4-Bin Garnish Caddy (x=2..18, y=3..13) ---
    # Slim clear flip-back acrylic lid rim along back (y=3..4)
    c.hline(3, 17, 3, gl[6])
    c.hline(2, 18, 4, gl[5])
    # Stainless caddy frame (y=5..13)
    c.box(2, 5, 18, 13, st[0])
    c.hline(3, 17, 5, st[5])
    # 3px front stainless wall (y=11..13)
    c.hline(3, 17, 10, st[6])
    c.hline(3, 17, 11, st[4])
    c.hline(3, 17, 12, st[3])
    # Vertical compartment dividers
    for dx in [6, 10, 14]:
        c.vline(dx, 5, 10, st[4])

    # Bin 1 (x=3..5, y=6..9): Fresh green lime wedges
    c.rect(3, 6, 5, 9, P["foliage"][4])
    c.set(3, 6, P["foliage"][6])
    c.set(4, 7, P["foliage"][5])
    c.set(5, 8, P["green"][2])

    # Bin 2 (x=7..9, y=6..9): Bright lemon slices
    c.rect(7, 6, 9, 9, yl[4])
    c.set(7, 6, P["cream"][6])
    c.set(8, 7, yl[5])
    c.set(9, 9, P["orange"][3])

    # Bin 3 (x=11..13, y=6..9): Ruby maraschino cherries
    c.rect(11, 6, 13, 9, P["red"][3])
    c.set(11, 6, P["pink"][4])
    c.set(13, 7, P["red"][4])
    c.set(12, 9, P["red"][1])

    # Bin 4 (x=15..17, y=6..9): Martini green olives with red pimentos
    c.rect(15, 6, 17, 9, P["moss"][4])
    c.set(15, 7, P["red"][3])
    c.set(17, 8, P["red"][3])
    c.set(16, 6, P["moss"][5])

    # --- Right: Gleaming Stainless Cocktail Shaker, Brass Jigger & Strainer ---
    # 3-piece Cobbler Cocktail Shaker (x=19..24, y=1..13)
    c.hline(21, 22, 1, wh[6])  # top cap
    c.hline(20, 23, 2, st[5])
    c.hline(20, 23, 3, st[4])
    c.hline(19, 24, 4, wh[6])  # gleaming shoulder ring
    for sy in range(5, 13):
        c.set(19, sy, st[1])
        c.set(20, sy, wh[6] if sy < 10 else st[6])
        c.set(21, sy, st[5])
        c.set(22, sy, st[4])
        c.set(23, sy, st[2])
        c.set(24, sy, st[0])
    c.hline(20, 23, 13, st[1])

    # Polished Brass Double Jigger (x=25..26, y=7..12) + Separated Hawthorne Strainer (x=28..29)
    c.hline(25, 26, 7, yl[5])
    c.set(25, 8, yl[4])
    c.set(26, 8, yl[2])
    c.set(25, 9, yl[3])
    c.set(26, 10, yl[3])
    c.hline(25, 26, 11, yl[4])
    c.hline(25, 26, 12, yl[2])

    # Stainless Hawthorne Coil Strainer (x=28..29, y=4..12 — 1px clean gap from jigger!)
    c.rect(28, 4, 29, 6, st[5])  # perforated round strainer head
    c.set(28, 4, wh[6])
    c.set(29, 6, st[3])
    c.vline(28, 7, 12, st[5])
    c.set(28, 12, wh[6])

    return c.save(PIECES_DIR / "mo2k-c06-cocktail-shaker-s.png")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-neon-bar-open (2x1 = 32x16, Class B)
# ---------------------------------------------------------------------------
def gen_neon_bar_open():
    c = Canvas(2, 1)
    kr = P["kuro"]
    nv = P["navy"]
    pk = P["pink"]
    rd = P["red"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    yl = P["yellow"]
    st = P["steel"]

    # Subtle wall drop shadow (y=15)
    c.hline(2, 30, 15, P["ink"][0])

    # Class B Slim Smoked-Acrylic & Matte-Black Wall Backing (x=1..30, y=1..14)
    c.box(1, 1, 30, 14, kr[0])
    # Slim 2px 3/4 top bezel (y=1..2 — strictly Class B slim, NOT a 5px CRT roof!)
    c.hline(2, 29, 1, kr[4])
    c.hline(3, 18, 1, st[3])
    c.hline(2, 29, 2, kr[2])
    # Deep midnight sign face (y=3..13)
    c.rect(2, 3, 29, 13, nv[0])

    # Brass corner standoff bolts
    for bx, by in [(2, 3), (29, 3), (2, 13), (29, 13)]:
        c.set(bx, by, yl[3])

    # Soft ambient neon halo glow across dark acrylic backing
    # Cyan glow behind martini glass (x=3..12, y=4..13)
    for y in range(4, 14):
        for x in range(3, 13):
            if (x - 7.5) ** 2 + (y - 8.5) ** 2 <= 24:
                c.set(x, y, nv[1])
    # Magenta glow behind "BAR" letters (x=13..28, y=3..12)
    for y in range(3, 12):
        for x in range(13, 29):
            c.set(x, y, pk[0] if (x + y) % 2 == 0 else P["maple"][0])
    # Cyan halo behind underline (x=14..28, y=11..13)
    c.hline(14, 27, 11, nv[2])
    c.hline(14, 27, 13, nv[1])

    # --- Left: Electric Cyan & Hot-Magenta Neon Martini Glass (x=4..11, y=3..12) ---
    # V-bowl in electric cyan
    c.set(4, 5, gl[6])
    c.set(11, 5, tl[5])
    c.hline(5, 10, 5, tl[4])
    c.set(5, 6, wh[6])
    c.set(10, 6, gl[6])
    c.set(6, 7, gl[6])
    c.set(9, 7, tl[5])
    c.hline(7, 8, 8, wh[6])
    # Stem & base
    c.vline(7, 9, 11, gl[6])
    c.vline(8, 9, 11, tl[4])
    c.hline(5, 10, 12, gl[6])
    c.set(7, 12, wh[6])
    # Glowing magenta cocktail olive & pick sticking out top-right!
    c.set(10, 3, pk[5])
    c.set(9, 4, wh[6])
    c.set(8, 6, pk[4])
    c.set(7, 6, rd[4])

    # --- Right: Crisp 1x-Readable Glowing Neon "BAR" + Cyan Underline ---
    # Letter 'B' (x=14..17, y=4..10)
    c.vline(14, 4, 10, pk[5])
    c.set(14, 4, wh[6])
    c.hline(15, 16, 4, pk[4])
    c.set(17, 5, pk[4])
    c.set(17, 6, pk[3])
    c.hline(15, 16, 7, pk[5])
    c.set(17, 8, pk[4])
    c.set(17, 9, pk[4])
    c.hline(15, 16, 10, pk[4])

    # Letter 'A' (x=19..22, y=4..10)
    c.hline(20, 21, 4, wh[6])
    c.vline(19, 5, 10, pk[5])
    c.vline(22, 5, 10, pk[4])
    c.hline(20, 21, 7, pk[5])

    # Letter 'R' (x=24..27, y=4..10)
    c.vline(24, 4, 10, pk[5])
    c.set(24, 4, wh[6])
    c.hline(25, 26, 4, pk[4])
    c.set(27, 5, pk[4])
    c.set(27, 6, pk[3])
    c.hline(25, 26, 7, pk[5])
    c.set(26, 8, pk[4])
    c.set(27, 9, pk[4])
    c.set(27, 10, pk[5])

    # Electric cyan neon underline bar (y=12)
    c.hline(14, 27, 12, gl[6])
    c.hline(15, 21, 12, wh[6])

    return c.save(PIECES_DIR / "mo2k-c06-neon-bar-open.png")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-pub-dart-board (2x2 = 32x32, Class B)
# ---------------------------------------------------------------------------
def gen_pub_dart_board():
    c = Canvas(2, 2)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    gn = P["green"]
    fl = P["foliage"]
    wh = P["white"]
    st = P["steel"]

    # Wall drop shadow below cabinet & wing doors
    c.hline(2, 30, 28, P["ink"][0])
    c.hline(8, 24, 29, P["ink"][0])

    # --- Center Shallow Walnut Dart Cabinet (x=8..23, y=6..28) ---
    c.box(8, 6, 23, 28, dw[0])
    # Class B shallow 3/4 cabinet top ledge (y=6..7) warmly bathed in spotlight!
    for x in range(9, 23):
        in_cone = (12 <= x <= 19)
        c.set(x, 6, cd[6] if in_cone else wd[5])
        c.set(x, 7, cd[5] if in_cone else wd[4])
    c.hline(9, 22, 8, wd[2])
    # Dark velvet/cork interior backing (x=9..22, y=9..25)
    for y in range(9, 26):
        for x in range(9, 23):
            # Warm spotlight pool near top of board
            c.set(x, y, dw[3] if (y <= 11 and 12 <= x <= 19) else dw[1])

    # --- Open Left & Right Cabinet Wing Doors with Cricket Chalkboards ---
    for wx1, wx2 in [(1, 7), (24, 30)]:
        c.box(wx1, 7, wx2, 27, dw[0])
        # 2px top door thickness (y=7..8)
        c.hline(wx1 + 1, wx2 - 1, 7, wd[5])
        c.hline(wx1 + 1, wx2 - 1, 8, wd[3])
        # Wooden inner frame
        c.rect(wx1 + 1, 9, wx2 - 1, 26, wd[2])
        # Slate-green chalkboard scoreboard (y=10..23)
        c.rect(wx1 + 2, 10, wx2 - 2, 23, fl[0])
        c.hline(wx1 + 2, wx2 - 2, 12, wh[4])  # chalk header divider
        # White chalk score tallies
        c.set(wx1 + 2, 11, cr[5])
        c.set(wx2 - 2, 11, cr[5])
        for cy in [14, 17, 20]:
            c.set(wx1 + 2, cy, wh[5])
            c.set(wx1 + 3, cy, fl[2])
            c.set(wx2 - 2, cy, wh[4])
        # Spare dart flights slotted into bottom rack of each door (y=24..26)
        c.hline(wx1 + 1, wx2 - 1, 24, wd[4])
        c.set(wx1 + 2, 25, rd[4])
        c.set(wx1 + 4, 25, yl[5])
    # Brass hinges between center cabinet and wing doors
    for hy in [11, 23]:
        c.set(8, hy, yl[4])
        c.set(23, hy, yl[4])

    # --- Overhead Brass Gooseneck Pub Spotlight (x=13..18, y=1..5) ---
    c.hline(15, 16, 1, yl[2])
    c.hline(15, 16, 2, yl[4])
    c.hline(14, 17, 3, yl[5])
    c.hline(13, 18, 4, yl[4])
    c.set(13, 4, yl[2])
    c.set(18, 4, yl[2])
    c.hline(14, 17, 5, cr[6])  # glowing warm lamp bulb

    # --- Crisp 13x13 Hand-Crafted Bristle Sisal Dartboard Target (center x=15, y=17) ---
    # Exact symmetric 8-octant radial sectors so rings & bullseye read razor-sharp at 1x & 4x!
    cx, cy = 15, 17
    for y in range(11, 24):
        for x in range(9, 22):
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy
            if r2 > 39:  # outside radius ~6.2
                continue
            # Clean 8-octant sector parity
            if dx == 0 and dy == 0:
                octant = 0
            else:
                ang = (math.atan2(dy, dx) + math.pi + math.pi / 8) % (2 * math.pi)
                octant = int(ang / (math.pi / 4)) % 2
            if r2 >= 29:
                # Outer black number wire ring with crisp silver ticks on 4 cardinals/diagonals
                is_tick = (dx == 0 or dy == 0 or abs(dx) == abs(dy))
                c.set(x, y, st[5] if is_tick else kr[0])
            elif r2 >= 18:
                # Classic Red & Green outer double ring
                c.set(x, y, rd[4] if octant == 0 else gn[3])
            elif r2 >= 5:
                # Alternating Cream & Charcoal sisal pie sectors (+ subtle inner treble ring at r2 in 8..10)
                if 8 <= r2 <= 10:
                    c.set(x, y, gn[4] if octant == 0 else rd[3])
                else:
                    c.set(x, y, cr[5] if octant == 0 else kr[1])
            elif r2 >= 1:
                # Outer green bull (3x3 cross/ring around bullseye)
                c.set(x, y, gn[3])
            else:
                # Exact center crimson bullseye!
                c.set(x, y, rd[4])

    # --- Two Crisp Thrown Darts Pinned into the Board! ---
    # Dart 1: Pinned at triple-20 just above bullseye, sleek electric-cyan flight angled up-right
    c.set(16, 16, wh[6])          # steel dart barrel/tip
    c.set(17, 15, P["teal"][5])
    c.set(18, 14, gl_or_cyan())
    c.set(18, 15, P["teal"][4])
    # Dart 2: Pinned lower-left single, bright golden flight angled down-left
    c.set(14, 18, wh[6])
    c.set(13, 19, yl[5])
    c.set(12, 20, P["orange"][4])
    c.set(12, 19, yl[4])

    # Projecting lower wooden chalk & wiper shelf (x=8..23, y=26..28)
    c.hline(8, 23, 26, wd[5])
    c.hline(8, 23, 27, wd[3])
    c.hline(8, 23, 28, dw[0])
    # White chalk piece & red duster sitting on ledge
    c.hline(11, 13, 26, wh[6])
    c.hline(18, 20, 26, rd[3])

    return c.save(PIECES_DIR / "mo2k-c06-pub-dart-board.png")


def gl_or_cyan():
    return P["glass"][6]


# ---------------------------------------------------------------------------
# 10. mo2k-c06-keg-barrel-stack (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def draw_steel_keg(c: Canvas, xL: int, xR: int, yTop: int, yBot: int, brewery_stripe: bool = False):
    """Draw a Class A 3/4 brushed stainless beer keg with a 6px deep elliptical chime top cap."""
    st = P["steel"]
    wh = P["white"]
    cx = (xL + xR) / 2.0
    rx = (xR - xL) / 2.0

    # Cylindrical body (yTop+3 .. yBot)
    for y in range(yTop + 3, yBot + 1):
        # Bottom elliptical rounding on last 2 rows
        inset = 0
        if y == yBot:
            inset = 3
        elif y == yBot - 1:
            inset = 1
        for x in range(xL + inset, xR - inset + 1):
            if x == xL + inset or x == xR - inset or y == yBot:
                c.set(x, y, st[0])
                continue
            rel = (x - xL) / max(1.0, (xR - xL))
            if rel < 0.16:
                col = st[4]
            elif rel < 0.36:
                col = wh[5] if (y % 5 != 0 and brewery_stripe) else st[6]
            elif rel < 0.58:
                col = st[4]
            elif rel < 0.80:
                col = st[3]
            else:
                col = st[1]
            c.set(x, y, col)

    # Brewery blue & gold identification band between rolling ribs
    mid_y = (yTop + 5 + yBot) // 2
    if brewery_stripe:
        for x in range(xL + 1, xR):
            curve = 1 if (xL + 3 <= x <= xR - 3) else 0
            rel = (x - xL) / max(1.0, (xR - xL))
            bcol = P["blue"][4] if rel < 0.45 else (P["blue"][3] if rel < 0.75 else P["blue"][1])
            c.set(x, mid_y + curve, bcol)
            if xL + 4 <= x <= xL + 6:
                c.set(x, mid_y + curve, P["yellow"][4])

    # Two curved 3/4 embossed rolling ribs
    for rib_y in [mid_y - 2, mid_y + 2]:
        for x in range(xL + 1, xR):
            curve = 1 if (xL + 3 <= x <= xR - 3) else 0
            ry = rib_y + curve
            rel = (x - xL) / max(1.0, (xR - xL))
            c.set(x, ry, wh[6] if rel < 0.38 else (st[5] if rel < 0.72 else st[2]))
            c.set(x, ry + 1, st[2] if rel < 0.6 else st[1])

    # --- 6px Deep 3/4 Elliptical Chime Top Cap (yTop .. yTop+5) ---
    cap_cy = yTop + 2.5
    c.ellipse_fill(cx, cap_cy, rx + 0.3, 2.8, st[0])      # outer outline
    c.ellipse_fill(cx, cap_cy, rx - 0.5, 2.1, st[5])      # bright rolled chime rim
    c.ellipse_fill(cx, cap_cy + 0.3, rx - 1.7, 1.4, st[2])  # recessed inner top dish
    # Top-left rim highlight & handhold grip slot
    c.hline(int(cx - 2), int(cx + 1), yTop + 1, wh[5])
    c.hline(int(cx - 3), int(cx - 2), yTop + 1, st[0])  # handhold cutout
    # Center Sankey spear neck
    c.rect(int(cx), int(cap_cy), int(cx + 1), int(cap_cy + 1), st[5])


def gen_keg_barrel_stack():
    c = Canvas(2, 2)
    st = P["steel"]
    wh = P["white"]
    yl = P["yellow"]
    gn = P["green"]
    md = P["midori"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadows
    c.ellipse_fill(9.0, 26.0, 7.0, 1.6, P["asphalt"][0])
    c.ellipse_fill(15.0, 29.5, 7.5, 1.5, P["asphalt"][0])
    c.ellipse_fill(26.0, 28.5, 4.2, 1.4, P["asphalt"][0])

    # 1) Back-left 50L Stainless Beer Keg (x=2..14, y=5..25)
    draw_steel_keg(c, 2, 14, 5, 25, brewery_stripe=False)

    # 2) Right Tall Emerald-Green CO2 Gas Cylinder (x=23..29, y=7..28)
    # Rounded 3/4 domed shoulder (y=7..10)
    c.hline(25, 27, 7, gn[0])
    c.hline(24, 28, 8, gn[4])
    c.set(24, 8, gn[0])
    c.set(28, 8, gn[0])
    c.hline(23, 29, 9, gn[3])
    c.set(23, 9, gn[0])
    c.set(29, 9, gn[0])
    c.set(25, 8, gn[5])
    c.set(24, 9, gn[5])
    # Cylinder body (y=10..27)
    for y in range(10, 28):
        for x in range(23, 30):
            if x in (23, 29):
                c.set(x, y, gn[0])
            elif y in (11, 12):
                # Crisp white industrial gas shoulder band
                c.set(x, y, wh[6] if x <= 25 else (wh[4] if x <= 27 else st[3]))
            else:
                if x == 24:
                    c.set(x, y, gn[4])
                elif x == 25:
                    c.set(x, y, md[5] if y < 22 else gn[4])
                elif x == 26:
                    c.set(x, y, gn[3])
                elif x == 27:
                    c.set(x, y, gn[2])
                else:
                    c.set(x, y, gn[1])
    c.hline(24, 28, 28, gn[0])

    # Brass Valve & Dual Pressure Regulator Dials at Top of CO2 Tank (x=21..29, y=1..6)
    c.vline(26, 4, 6, yl[4])
    c.vline(25, 4, 6, yl[5])
    c.hline(23, 27, 4, yl[4])
    c.set(23, 3, yl[4])
    c.set(27, 3, yl[3])
    # Left & Right miniature circular pressure gauges
    for gx in [21, 27]:
        c.box(gx, 1, gx + 2, 3, st[2])
        c.set(gx + 1, 2, wh[6])
        c.set(gx + 2, 2, rd[4])  # tiny red gauge needle!

    # 3) Front-Center Tapped 50L Stainless Beer Keg (x=8..21, y=9..29)
    draw_steel_keg(c, 8, 21, 9, 29, brewery_stripe=True)

    # Tapped Brass Sankey Coupler on Front Keg + Beer & Red CO2 Gas Hoses!
    c.rect(14, 9, 15, 12, yl[4])
    c.set(14, 9, yl[5])
    c.hline(12, 14, 10, kr[1])  # black tap engage lever
    # Clear golden draft beer hose rising cleanly up-left (to under-counter tap)
    c.set(14, 8, yl[5])
    c.set(14, 7, P["glass"][5])
    c.set(13, 6, P["glass"][6])
    # Red braided CO2 pressure hose arching from CO2 regulator (24,5) to keg coupler (16,10)
    hose_pts = [(24, 5), (23, 6), (22, 7), (21, 8), (20, 9), (19, 10), (18, 10), (17, 10), (16, 10)]
    for hx, hy in hose_pts:
        c.set(hx, hy, rd[4] if hx % 2 == 0 else rd[3])

    return c.save(PIECES_DIR / "mo2k-c06-keg-barrel-stack.png")


# ---------------------------------------------------------------------------
# Render 4x Visual QA Preview Sheet (outside pieces/)
# ---------------------------------------------------------------------------
def render_preview_4x(images_by_id: dict):
    scale = 4
    pad = 20
    cols = 4
    cell_w = 64 * scale + 24
    cell_h = 48 * scale + 36
    rows = math.ceil(len(images_by_id) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, img) in enumerate(images_by_id.items()):
        r = idx // cols
        c = idx % cols
        ox = pad + c * cell_w
        oy = pad + r * cell_h

        # Subtle neutral checker card background
        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        bx = ox + (cell_w - up.width) // 2
        by = oy + (cell_h - 24 - up.height) // 2

        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (52, 50, 68, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (44, 42, 58, 255)
                draw.rectangle([bx + cx, by + cy, bx + cx + 7, by + cy + 7], fill=chk)

        sheet.alpha_composite(up, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up.width, by + up.height], outline=(110, 106, 132, 255))

        short_label = item_id.replace("mo2k-c06-", "") + f" ({img.width//16}x{img.height//16})"
        draw.text((ox + 8, oy + cell_h - 20), short_label, fill=(224, 220, 232, 255))

    out_preview = BATCH_DIR / "preview_4x.png"
    sheet.save(out_preview, "PNG")
    return out_preview


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        ("mo2k-c06-bar-counter-mahog", gen_bar_counter_mahog),
        ("mo2k-c06-liquor-backbar-lg", gen_liquor_backbar_lg),
        ("mo2k-c06-beer-tap-tower-4", gen_beer_tap_tower_4),
        ("mo2k-c06-wine-cellar-wall", gen_wine_cellar_wall),
        ("mo2k-c06-wine-barrel-table", gen_wine_barrel_table),
        ("mo2k-c06-bar-stool-leather", gen_bar_stool_leather),
        ("mo2k-c06-cocktail-shaker-s", gen_cocktail_shaker_s),
        ("mo2k-c06-neon-bar-open", gen_neon_bar_open),
        ("mo2k-c06-pub-dart-board", gen_pub_dart_board),
        ("mo2k-c06-keg-barrel-stack", gen_keg_barrel_stack),
    ]
    rendered = {}
    for item_id, fn in builders:
        img = fn()
        rendered[item_id] = img
        print(f"Generated {item_id}.png ({img.width}x{img.height})")

    preview_path = render_preview_4x(rendered)
    print(f"Rendered 4x preview sheet: {preview_path}")


if __name__ == "__main__":
    main()
