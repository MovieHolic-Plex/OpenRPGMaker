#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b07
옥상 감성 쉼터·발코니·테라스 생활 10종 (Blank-slate 1-Pass Carbon Medium pixel art)
Locked 100% to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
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
            h_clean = h.lstrip("#")
            rgb = (int(h_clean[0:2], 16), int(h_clean[2:4], 16), int(h_clean[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in palette: {name}"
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

    def set(self, x: int, y: int, c: tuple):
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                assert c in ALLOWED, f"Color {c} not in fable-city.json"
                self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: tuple):
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple):
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, fill=None, outline=None):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        inside = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        if fill is not None:
            for x, y in inside:
                self.set(x, y, fill)
        if outline is not None:
            for x, y in inside:
                if any((x + dx, y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.set(x, y, outline)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, c=None):
        col = c if c is not None else P["asphalt"][1]
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.set_if_empty(x, y, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. mo2k-c20-rooftop-table-lt (3x2 = 48x32, Form-Class A)
# Korean rooftop-room (옥탑방) wooden pyeongsang deck platform topped with a
# folding low table, sliced watermelon bowl, and small electric fan.
# ==============================================================================
def gen_rooftop_table_lt():
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    fl = P["foliage"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    sh = P["asphalt"][0]
    sh2 = P["asphalt"][1]

    # Ground shadow shifted bottom-right (parallel rectangular cast shadow)
    c.rect(4, 28, 45, 30, sh2)
    c.rect(5, 29, 44, 30, sh)

    # Pyeongsang (평상) Class A 3/4 rectangular top deck (x=2..44, y=9..21 -> 13px deep top!)
    c.box_outline(2, 9, 44, 21, wd[1])
    c.hline(3, 43, 9, cd[3])
    c.vline(2, 10, 20, wd[2])
    c.vline(44, 10, 20, wd[0])

    # Horizontal wooden planks across the top deck (slatted pyeongsang top)
    plank_rows = [
        (10, cd[4], cd[5]),
        (11, cd[3], cd[4]),
        (12, wd[3], wd[4]),  # plank seam line
        (13, cd[4], cd[5]),
        (14, cd[4], cd[3]),
        (15, wd[3], wd[4]),  # plank seam line
        (16, cd[5], cd[4]),
        (17, cd[4], cd[3]),
        (18, wd[3], wd[4]),  # plank seam line
        (19, cd[5], cd[6]),
        (20, cd[4], cd[5]),
    ]
    for y, base_col, hi_col in plank_rows:
        c.hline(3, 43, y, base_col)
        if base_col != wd[3]:
            for gx in range(5, 42, 7):
                c.set(gx, y, hi_col)
                if gx + 1 <= 42:
                    c.set(gx + 1, y, hi_col)
        else:
            for sx in range(4, 43, 2):
                c.set(sx, y, wd[2])

    # Nail heads along left/center/right cross-beams on top deck
    for ny in (11, 14, 17, 20):
        for nx in (5, 23, 41):
            c.set(nx, ny, wd[2])

    # 1px Crisp Front Lip (y=21..22) + Eave Shadow (y=23) + Front Apron (y=24..25)
    c.hline(2, 44, 21, cd[6])
    c.set(2, 21, wd[2])
    c.set(44, 21, wd[1])
    c.hline(2, 44, 22, cd[4])
    c.set(2, 22, wd[1])
    c.set(44, 22, wd[0])

    # Eave shadow & recessed front rail apron (x=3..43, y=23..25)
    c.hline(3, 43, 23, wd[1])
    c.hline(3, 43, 24, wd[3])
    c.hline(3, 43, 25, wd[1])

    # 4 Sturdy vertical wooden legs (left, mid-left, mid-right, right)
    legs_x = [(3, 6), (15, 17), (29, 31), (40, 43)]
    for lx0, lx1 in legs_x:
        c.rect(lx0, 23, lx1, 29, wd[3])
        c.vline(lx0, 23, 29, wd[1])
        c.vline(lx1, 23, 29, wd[0])
        if lx1 - lx0 >= 2:
            c.vline(lx0 + 1, 24, 28, cd[3])
        c.hline(lx0, lx1, 29, wd[0])

    # Cozy summer seat cushion on left side of pyeongsang (x=4..11, y=13..19)
    c.hline(5, 11, 19, wd[3])  # subtle warm wood shadow
    c.rect(4, 13, 11, 18, tl[3])
    c.box_outline(4, 13, 11, 18, tl[1])
    c.hline(5, 10, 14, tl[4])
    c.hline(5, 10, 17, tl[2])
    c.set(4, 13, cd[4])  # rounded cushion corners
    c.set(11, 13, cd[4])
    c.set(7, 15, yl[4])
    c.set(8, 15, yl[5])
    c.set(7, 16, yl[3])
    c.set(8, 16, yl[4])

    # Folding Korean Low Table (양은 밥상) in center (x=13..31, y=5..18)
    # Warm natural wood-toned shadow on planks directly between the short legs
    c.ellipse(22.2, 16.0, 7.5, 2.5, fill=cd[2])
    # 4 short folded metal table legs neatly under table rim
    for tx, ty_end in ((15, 17), (28, 17), (17, 15), (26, 15)):
        c.vline(tx, 13, ty_end, st[2])
        c.vline(tx + 1, 13, ty_end, st[4])
    # Silver-aluminum crimped round low table (양은 밥상) 3/4 elliptical top
    c.ellipse(22.0, 12.0, 8.8, 4.4, fill=st[2], outline=st[1])
    c.ellipse(22.0, 11.2, 8.8, 4.2, fill=st[5], outline=st[2])
    c.ellipse(22.0, 11.2, 7.4, 3.3, fill=st[4], outline=cw[5])
    # Specular sheen on crimped aluminum tabletop
    c.hline(16, 21, 9, cw[5])
    c.hline(16, 19, 10, wh[6])
    c.hline(18, 25, 14, cw[5])

    # Sliced Watermelon Bowl on the low table (x=17..26, y=5..12)
    c.ellipse(21.5, 10.5, 4.6, 2.2, fill=cw[3], outline=cw[1])
    c.ellipse(21.5, 9.8, 4.4, 1.9, fill=wh[6], outline=cw[2])
    # Left watermelon wedge
    c.line(18, 9, 20, 6, rd[3])
    c.line(19, 9, 20, 7, rd[4])
    c.hline(18, 20, 10, fl[4])
    c.set(17, 9, fl[3])
    # Center-front prominent watermelon slice
    c.rect(20, 7, 23, 9, rd[4])
    c.set(21, 5, rd[5])
    c.hline(20, 22, 6, rd[4])
    c.set(21, 6, rd[5])
    c.hline(19, 24, 10, fl[5])  # green rind
    c.hline(20, 23, 9, wh[5])   # white inner rind
    c.hline(20, 23, 8, rd[3])
    # Tiny dark watermelon seeds
    c.set(21, 7, P["ink"][0])
    c.set(22, 8, P["ink"][0])
    c.set(19, 8, P["ink"][0])
    # Right watermelon wedge
    c.line(23, 9, 25, 7, rd[3])
    c.set(24, 8, rd[4])
    c.set(25, 9, fl[4])
    c.set(24, 10, fl[3])

    # Small brass cup beside bowl on low table
    c.rect(15, 10, 16, 12, yl[4])
    c.set(15, 10, wh[6])

    # Small Retro Sky-Blue Electric Fan on right of pyeongsang (x=33..42, y=3..18)
    c.ellipse(37.8, 17.5, 3.6, 1.5, fill=cd[2])  # warm wood contact shadow
    c.ellipse(37.5, 16.5, 3.5, 1.8, fill=bl[4], outline=bl[1])
    c.hline(36, 39, 16, cw[5])
    c.set(36, 17, rd[4])   # stop button
    c.set(38, 17, bl[5])   # speed button
    c.vline(37, 11, 15, cw[4])
    c.vline(38, 11, 15, cw[2])
    c.rect(38, 7, 41, 10, bl[3])
    c.set(41, 8, bl[1])
    c.ellipse(36.5, 8.0, 4.3, 4.3, fill=cw[4], outline=cw[1])
    c.ellipse(36.5, 8.0, 3.3, 3.3, fill=cw[5])
    # Spinning sky-blue fan blades
    c.rect(35, 6, 36, 7, bl[4])
    c.rect(37, 9, 38, 10, bl[4])
    c.rect(37, 6, 38, 7, bl[3])
    c.rect(35, 9, 36, 10, bl[3])
    c.rect(36, 7, 37, 8, bl[2])
    c.set(36, 7, wh[6])
    c.hline(33, 40, 8, cw[3])
    c.vline(36, 4, 11, cw[3])
    c.set(35, 5, wh[6])

    return c.save("mo2k-c20-rooftop-table-lt")


# ==============================================================================
# 2. mo2k-c20-balcony-bistro-2 (3x2 = 48x32, Form-Class C)
# Sunny apartment balcony bistro corner: petite marble cafe table with two iced
# lattes flanked by slim rattan chairs and potted monstera.
# ==============================================================================
def gen_balcony_bistro_2():
    c = Canvas(48, 32)
    cd = P["cedar"]
    sw = P["straw"]
    wd = P["wood"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    ch = P["cha"]
    fl = P["foliage"]
    gr = P["green"]
    br = P["brick"]
    or_ = P["orange"]
    sh = P["asphalt"][1]
    sh0 = P["asphalt"][0]

    # Ground shadows under left chair, table pedestal, right chair, monstera pot
    c.shadow_ellipse(10.0, 28.5, 5.8, 2.0, sh)
    c.shadow_ellipse(22.0, 28.5, 4.6, 1.8, sh0)
    c.shadow_ellipse(33.5, 28.5, 5.5, 2.0, sh)
    c.shadow_ellipse(42.0, 29.0, 4.2, 1.8, sh0)

    # --- Left 3/4 Woven Rattan Cafe Chair angled 3/4 front-right (x=3..15, y=8..29) ---
    # 4 slender iron legs with clear 3/4 depth offset (NOT a 2-leg side profile!)
    c.line(6, 20, 5, 26, kr[1])     # back-left leg (higher, darker)
    c.line(12, 19, 12, 25, kr[1])   # back-right leg (higher, darker)
    # 3/4 Curved wrap-around woven rattan shell backrest (x=4..13, y=8..17)
    c.ellipse(8.2, 13.0, 4.6, 5.0, fill=cd[4], outline=wd[2])
    for ry in range(9, 17):
        for rx in range(5, 12):
            if c.get(rx, ry)[3] > 0 and c.get(rx, ry) != wd[2]:
                c.set(rx, ry, cd[5] if (rx + ry) % 2 == 0 else sw[2])
    # Curved wrap-around rattan side rim showing 3/4 bucket depth
    c.line(4, 12, 6, 18, cd[6])
    c.line(12, 11, 14, 17, cd[3])
    # 3/4 Elliptical woven seat + plump cream cushion pad (4px deep top + 1px rattan front rim)
    c.ellipse(9.5, 19.2, 5.2, 2.4, fill=wd[2])
    c.ellipse(9.5, 18.6, 5.0, 2.2, fill=cd[4], outline=wd[2])
    c.ellipse(9.5, 18.0, 4.2, 1.7, fill=cr[5])
    c.hline(7, 12, 17, cr[6])
    # Front slim iron legs (lower, brighter)
    c.line(6, 21, 5, 29, kr[2])
    c.set(5, 24, kr[4])
    c.line(13, 21, 14, 29, kr[2])
    c.set(14, 25, kr[3])

    # --- Right 3/4 Woven Rattan Cafe Chair angled 3/4 front-left (x=28..39, y=8..29) ---
    c.line(31, 19, 31, 25, kr[1])   # back-left leg
    c.line(37, 20, 38, 26, kr[1])   # back-right leg
    # 3/4 Curved wrap-around woven rattan backrest
    c.ellipse(34.2, 13.0, 4.5, 5.0, fill=cd[4], outline=wd[2])
    for ry in range(9, 17):
        for rx in range(31, 38):
            if c.get(rx, ry)[3] > 0 and c.get(rx, ry) != wd[2]:
                c.set(rx, ry, cd[5] if (rx + ry) % 2 == 0 else sw[2])
    c.line(30, 11, 29, 17, cd[5])
    c.line(38, 12, 37, 18, cd[3])
    # 3/4 Elliptical seat + cream cushion pad
    c.ellipse(33.5, 19.2, 5.0, 2.4, fill=wd[2])
    c.ellipse(33.5, 18.6, 4.8, 2.2, fill=cd[4], outline=wd[2])
    c.ellipse(33.5, 18.0, 4.0, 1.7, fill=cr[5])
    c.hline(31, 36, 17, cr[6])
    # Front slim iron legs
    c.line(30, 21, 29, 29, kr[2])
    c.set(29, 25, kr[4])
    c.line(36, 21, 37, 29, kr[2])

    # --- Center Petite Marble Cafe Table (x=16..28, y=10..29) ---
    c.ellipse(22.0, 27.5, 4.0, 1.5, fill=kr[2], outline=kr[0])
    c.hline(20, 24, 27, kr[4])
    c.vline(21, 16, 27, kr[3])
    c.vline(22, 16, 27, kr[1])
    # Petite round marble tabletop (13x6 px 3/4 ellipse with warm brass rim)
    c.ellipse(21.8, 13.8, 6.2, 3.0, fill=sw[3], outline=sw[1])
    c.ellipse(21.8, 13.0, 6.1, 2.8, fill=wh[5], outline=cw[2])
    c.ellipse(21.8, 12.8, 5.1, 2.0, fill=wh[6])
    c.line(18, 13, 21, 12, cw[3])
    c.line(23, 14, 25, 13, cw[3])

    # Two Iced Lattes on the marble table
    # Left iced latte (x=18..20, y=7..13)
    c.rect(18, 8, 20, 12, cr[5])
    c.hline(18, 20, 9, ch[4])
    c.hline(18, 20, 10, ch[5])
    c.hline(18, 20, 8, wh[6])
    c.vline(18, 8, 12, cw[5])
    c.set(19, 13, cw[2])
    c.line(19, 7, 18, 5, gr[4])
    # Right iced latte (x=23..25, y=8..14)
    c.rect(23, 9, 25, 13, cr[5])
    c.hline(23, 25, 10, ch[3])
    c.hline(23, 25, 11, ch[5])
    c.hline(23, 25, 9, wh[6])
    c.vline(23, 9, 13, cw[5])
    c.set(24, 14, cw[2])
    c.line(24, 8, 25, 6, or_[4])

    # --- Hand-Sculpted Potted Monstera Deliciosa on Right (x=36..47, y=4..29) ---
    # Terracotta cylinder pot (4px elliptical cap + ribbed terracotta cylinder)
    c.rect(39, 22, 45, 28, br[4])
    c.vline(39, 22, 28, br[2])
    c.vline(40, 22, 28, br[5])
    c.vline(41, 22, 28, br[6])
    c.vline(44, 22, 28, br[3])
    c.vline(45, 22, 28, br[1])
    c.hline(39, 45, 28, br[2])
    c.hline(40, 44, 29, br[1])
    c.ellipse(42.0, 21.5, 3.6, 1.8, fill=P["soil"][1], outline=br[2])
    c.hline(39, 44, 23, br[5])
    c.hline(40, 43, 23, br[6])

    # Graceful green petioles fanning from soil
    c.line(42, 21, 39, 12, fl[2])
    c.line(42, 21, 43, 9, fl[2])
    c.line(42, 21, 44, 16, fl[1])
    c.line(41, 21, 38, 17, fl[1])

    # Crisp pixel-sculpted heart-shaped split Monstera leaves (no dark rings around balls!)
    # 1. Crown tall leaf (x=41..46, y=4..10) with split ribs
    for lx, ly, lcol in (
        (42, 4, fl[5]), (43, 4, fl[6]), (44, 4, fl[4]),
        (41, 5, fl[4]), (42, 5, fl[5]), (43, 5, fl[6]), (45, 5, fl[4]),  # x=44 split notch!
        (41, 6, fl[4]), (42, 6, fl[5]), (43, 6, fl[4]), (44, 6, fl[4]), (45, 6, fl[3]), (46, 6, fl[2]),
        (41, 7, fl[3]), (43, 7, fl[4]), (44, 7, fl[3]), (45, 7, fl[2]),  # x=42 fenestration!
        (41, 8, fl[3]), (42, 8, fl[4]), (43, 8, fl[3]), (44, 8, fl[2]), (45, 8, fl[2]),
        (42, 9, fl[2]), (43, 9, fl[3]), (44, 9, fl[1]),
    ):
        c.set(lx, ly, lcol)

    # 2. Upper-left broad notched monstera leaf (x=36..41, y=7..13)
    for lx, ly, lcol in (
        (37, 7, fl[5]), (38, 7, fl[6]), (39, 7, fl[5]),
        (36, 8, fl[4]), (37, 8, fl[5]), (38, 8, fl[6]), (40, 8, fl[4]),  # x=39 notch!
        (36, 9, fl[4]), (37, 9, fl[5]), (38, 9, fl[4]), (39, 9, fl[4]), (40, 9, fl[3]),
        (37, 10, fl[4]), (38, 10, fl[5]), (39, 10, fl[3]), (40, 10, fl[2]),  # x=36 notch!
        (36, 11, fl[3]), (37, 11, fl[4]), (38, 11, fl[3]), (39, 11, fl[2]),
        (37, 12, fl[2]), (38, 12, fl[3]),
    ):
        c.set(lx, ly, lcol)

    # 3. Lower-left arching monstera leaf (x=36..40, y=15..19)
    for lx, ly, lcol in (
        (37, 15, gr[4]), (38, 15, fl[5]), (39, 15, gr[3]),
        (36, 16, gr[3]), (37, 16, fl[5]), (38, 16, gr[4]), (39, 16, fl[3]),
        (36, 17, fl[3]), (38, 17, gr[3]), (39, 17, fl[2]),  # x=37 split!
        (37, 18, fl[2]), (38, 18, fl[3]),
    ):
        c.set(lx, ly, lcol)

    # 4. Mid-right lush monstera leaf (x=42..47, y=12..17)
    for lx, ly, lcol in (
        (43, 12, fl[4]), (44, 12, fl[5]), (45, 12, fl[4]),
        (42, 13, fl[3]), (43, 13, fl[5]), (44, 13, fl[4]), (46, 13, fl[3]),  # x=45 split!
        (42, 14, fl[3]), (43, 14, fl[4]), (44, 14, fl[4]), (45, 14, fl[3]), (46, 14, fl[2]),
        (43, 15, fl[3]), (44, 15, fl[2]), (46, 15, fl[2]),
        (44, 16, fl[2]), (45, 16, fl[1]),
    ):
        c.set(lx, ly, lcol)

    return c.save("mo2k-c20-balcony-bistro-2")


# ==============================================================================
# 3. mo2k-c20-rooftop-bbq-mini (3x2 = 48x32, Form-Class C)
# Cozy rooftop evening party corner with red portable charcoal grill, glowing
# embers, tongs, iced beer bucket, and warm string light pole.
# ==============================================================================
def gen_rooftop_bbq_mini():
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    gr = P["green"]
    cd = P["cedar"]
    sh = P["asphalt"][0]
    sh2 = P["asphalt"][1]

    # Ground shadows for pole base, BBQ tripod, and beer bucket
    c.shadow_ellipse(6.5, 28.5, 4.0, 1.8, sh)
    c.shadow_ellipse(21.5, 28.5, 7.5, 2.3, sh2)
    c.shadow_ellipse(38.0, 28.5, 5.8, 2.2, sh)

    # --- Warm String Light Pole (x=3..9, y=1..29) + Overhead Festoon Cable ---
    c.rect(3, 25, 9, 28, kr[2])
    c.hline(4, 8, 29, kr[0])
    c.ellipse(6.0, 25.0, 3.2, 1.5, fill=kr[4], outline=kr[1])
    c.vline(5, 2, 25, kr[3])
    c.vline(6, 2, 25, kr[1])
    c.set(5, 1, kr[5])

    # Overhead festoon string cable drooping across x=6..45
    cable_pts = [
        (7, 2), (9, 3), (11, 3), (13, 4), (15, 4), (17, 5), (19, 5), (21, 5),
        (23, 5), (25, 5), (27, 5), (29, 4), (31, 4), (33, 3), (35, 3), (37, 2),
        (39, 3), (41, 4), (43, 4), (45, 3)
    ]
    for cx, cy in cable_pts:
        c.set(cx, cy, kr[2])

    # 5 Glowing Warm Edison Bulbs hanging along the string
    bulbs = [(11, 4), (18, 6), (25, 6), (32, 4), (40, 4)]
    for bx, by in bulbs:
        c.set(bx, by, kr[1])
        c.set(bx, by + 1, yl[5])
        c.set(bx, by + 2, yl[4])
        c.set_if_empty(bx - 1, by + 1, or_[4])
        c.set_if_empty(bx + 1, by + 1, or_[4])

    # --- Center Red Portable Kettle Charcoal Grill (x=13..29, y=8..29) ---
    c.line(21, 20, 21, 26, st[1])
    c.hline(16, 26, 25, st[2])
    c.hline(17, 25, 24, st[3])
    c.line(17, 19, 14, 28, st[4])
    c.line(18, 19, 15, 28, st[1])
    c.rect(13, 27, 15, 29, kr[1])
    c.set(14, 28, st[4])
    c.line(25, 19, 28, 28, st[3])
    c.line(24, 19, 27, 28, st[1])
    c.set(28, 29, kr[1])

    # Open glossy red kettle lid hooked angled at back-left of bowl (x=11..19, y=8..15)
    c.ellipse(14.5, 11.5, 3.8, 3.2, fill=rd[3], outline=rd[0])
    c.set(13, 10, rd[5])
    c.set(14, 10, rd[4])
    c.set(12, 9, st[5])

    # Red enamel spherical firebowl lower body (x=14..28, y=13..21)
    c.ellipse(21.0, 16.5, 7.2, 4.5, fill=rd[2], outline=rd[0])
    c.rect(16, 16, 20, 19, rd[3])
    c.hline(16, 19, 17, rd[4])
    c.set(17, 17, rd[5])
    c.set(21, 19, st[4])

    # 3/4 Elliptical Charcoal Bed & Wire Grill Grate Top (x=14..28, y=11..16 -> 6px deep!)
    c.ellipse(21.0, 13.5, 7.0, 2.8, fill=kr[0], outline=st[2])
    # Vivid glowing charcoal embers inside the bed
    ember_pixels = [
        (17, 13, or_[4]), (18, 13, yl[5]), (19, 13, or_[4]), (20, 13, yl[5]),
        (21, 13, or_[4]), (22, 13, rd[4]), (23, 13, yl[5]), (24, 13, or_[3]),
        (16, 14, rd[3]), (18, 14, or_[4]), (19, 14, yl[5]), (20, 14, or_[4]),
        (22, 14, yl[4]), (23, 14, or_[4]), (25, 14, rd[3]),
        (19, 12, or_[4]), (21, 12, yl[4]), (23, 12, or_[3]),
    ]
    for ex, ey, ecol in ember_pixels:
        c.set(ex, ey, ecol)

    # Silver wire grill grate bars + sizzling meat skewers
    for gx in range(16, 27, 3):
        c.line(gx, 12, gx - 1, 15, st[4])
    c.ellipse(21.0, 13.5, 7.0, 2.8, fill=None, outline=st[5])
    c.hline(17, 20, 12, cd[4])
    c.set(18, 12, cd[6])
    c.hline(21, 24, 14, P["brick"][5])
    c.set(22, 14, P["brick"][6])

    # Crisp V-shaped Stainless BBQ Tongs resting across right rim (x=24..31, y=9..14)
    c.line(24, 12, 30, 9, st[6])   # upper tong arm
    c.line(25, 14, 30, 11, st[4])  # lower open tong arm (clear V gap!)
    c.set(30, 10, rd[4])           # red hinge grip
    c.set(31, 9, rd[3])

    # --- Right Iced Beer Bucket Tub (x=32..44, y=13..29) ---
    for y in range(20, 28):
        c.hline(33, 43, y, st[3])
        c.set(33, y, st[1])
        c.set(34, y, st[4])
        c.set(35, y, st[5])
        c.set(36, y, st[4])
        c.set(42, y, st[2])
        c.set(43, y, st[1])
    c.hline(34, 42, 28, st[1])
    c.hline(34, 42, 23, st[2])
    c.hline(35, 38, 24, st[5])
    c.set(32, 21, st[2])
    c.set(32, 22, st[4])
    c.set(44, 21, st[1])
    c.set(44, 22, st[3])

    # 3/4 Elliptical Bucket Rim brimming with sparkling ice cubes
    c.ellipse(38.0, 19.5, 5.5, 2.3, fill=gl[5], outline=st[5])
    c.hline(34, 42, 21, st[6])  # bright front rim lip of galvanized bucket
    c.ellipse(38.0, 19.5, 4.6, 1.6, fill=gl[6])
    for ix, iy in ((35, 19), (37, 20), (39, 19), (41, 20), (38, 18)):
        c.set(ix, iy, wh[6])

    # Chilled Beer Bottles & Gold Can poking out of the ice
    c.rect(35, 16, 36, 19, gr[3])
    c.vline(35, 14, 16, gr[4])
    c.set(35, 13, yl[4])
    c.set(35, 17, wh[6])
    c.rect(38, 16, 39, 19, cd[2])
    c.vline(38, 13, 16, cd[3])
    c.set(38, 13, or_[4])
    c.set(38, 17, P["cream"][5])
    c.rect(40, 16, 42, 19, yl[3])
    c.vline(40, 16, 19, yl[4])
    c.hline(40, 42, 16, st[6])

    return c.save("mo2k-c20-rooftop-bbq-mini")


# ==============================================================================
# 4. mo2k-c20-rooftop-projector (3x3 = 48x48, Form-Class B)
# Romantic rooftop open-air cinema setup featuring a tripod white pull-up movie
# screen glowing a starry night film scene beside a mini projector.
# ==============================================================================
def gen_rooftop_projector():
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]
    rd = P["red"]
    sh = P["asphalt"][0]
    sh2 = P["asphalt"][1]

    # Ground shadows for screen tripod & projector side-table
    c.shadow_ellipse(19.0, 43.0, 11.0, 2.6, sh2)
    c.rect(31, 43, 45, 45, sh2)
    c.rect(32, 44, 44, 45, sh)

    # --- Pull-Up Tripod Movie Screen (x=4..34, y=2..43) — Form-Class B ---
    c.rect(18, 2, 20, 4, kr[2])
    c.set(19, 2, st[5])

    # Tripod stand below the screen housing
    c.vline(18, 27, 39, kr[3])
    c.vline(19, 27, 39, kr[1])
    c.rect(17, 33, 21, 35, kr[2])
    c.set(18, 34, st[5])
    c.line(19, 35, 20, 40, kr[1])
    c.rect(19, 40, 21, 41, kr[0])
    c.line(18, 34, 10, 42, kr[3])
    c.line(18, 35, 11, 42, kr[1])
    c.rect(9, 42, 11, 43, kr[0])
    c.line(20, 34, 28, 42, kr[2])
    c.line(19, 35, 27, 42, kr[1])
    c.rect(27, 42, 29, 43, kr[0])

    # Slim 2px upper hanger bar (Form-Class B thin flat panel top)
    c.rect(4, 4, 34, 5, kr[1])
    c.hline(5, 33, 4, kr[3])
    c.set(19, 4, st[5])

    # Screen matte black masking border + crisp white projection canvas
    c.box_outline(5, 6, 33, 24, kr[1])
    c.box_outline(6, 6, 32, 23, wh[5])
    c.hline(6, 32, 6, wh[6])

    # Glowing Starry Night Film Scene inside canvas (x=7..31, y=7..22)
    for sy in range(7, 23):
        if sy <= 10:
            col = nv[1]
        elif sy <= 14:
            col = nv[2]
        elif sy <= 17:
            col = bl[2]
        elif sy <= 19:
            col = bl[3]
        else:
            col = nv[0]
        c.hline(7, 31, sy, col)

    # Crescent moon
    for mx, my in ((11, 8), (12, 8), (10, 9), (11, 9), (10, 10), (11, 10), (11, 11), (12, 11)):
        c.set(mx, my, yl[5])
    c.set(12, 9, bl[3])

    # Twinkling stars & shooting star
    stars = [
        (16, 8, wh[6]), (21, 9, yl[5]), (26, 8, wh[6]), (29, 10, yl[4]),
        (14, 12, wh[5]), (19, 11, wh[6]), (24, 12, gl[6]), (28, 13, wh[6]),
        (8, 13, yl[4]), (17, 14, gl[5])
    ]
    for sx, sy, scol in stars:
        c.set(sx, sy, scol)
    c.line(22, 9, 25, 11, gl[6])
    c.set(25, 11, wh[6])

    # Romantic city skyline silhouette
    buildings = [
        (7, 18, 9), (10, 17, 13), (14, 19, 16), (17, 15, 20),
        (21, 17, 24), (25, 16, 28), (29, 18, 31)
    ]
    for bx0, by0, bx1 in buildings:
        c.rect(bx0, by0, bx1, 22, nv[0])
    for wx, wy in ((11, 18), (12, 20), (18, 16), (19, 18), (18, 20), (22, 19), (26, 17), (27, 19), (30, 20)):
        c.set(wx, wy, yl[4] if (wx + wy) % 2 == 0 else or_[4])

    # Lower cylindrical black pull-up roller housing (x=4..34, y=24..26)
    c.rect(4, 24, 34, 26, kr[2])
    c.hline(4, 34, 24, kr[4])
    c.hline(4, 34, 26, kr[0])
    c.vline(4, 24, 26, kr[1])
    c.vline(34, 24, 26, kr[0])

    # --- Foreground Mini Projector on Wooden Side-Table Box (x=30..45, y=24..44) ---
    # Form-Class B lower box: 5px deep parallel 3/4 wooden tabletop (y=30..34)
    c.rect(30, 30, 44, 34, cd[4])
    c.box_outline(30, 30, 44, 34, wd[2])
    c.hline(31, 43, 31, cd[5])
    c.hline(31, 43, 33, cd[4])
    c.hline(30, 44, 35, cd[6])  # 1px crisp front lip
    c.set(30, 35, wd[2])
    c.set(44, 35, wd[1])
    c.hline(31, 43, 36, wd[1])  # 1px eave shadow
    c.rect(31, 37, 43, 43, cd[3])
    c.vline(31, 36, 44, wd[1])
    c.vline(43, 36, 44, wd[0])
    c.rect(33, 38, 41, 41, wd[2])
    c.hline(33, 41, 40, cd[2])
    c.hline(32, 42, 43, wd[2])
    c.rect(31, 43, 33, 44, wd[1])
    c.rect(41, 43, 43, 44, wd[0])

    # Sleek Smart Mini Projector on wooden stand (x=31..39, y=24..31)
    c.hline(32, 39, 32, wd[2])  # contact shadow on table top
    # Projector 4px 3/4 top face (y=24..27)
    c.rect(31, 24, 39, 27, wh[6])
    c.box_outline(31, 24, 39, 27, cw[2])
    c.hline(32, 38, 25, wh[5])
    c.set(35, 25, gl[5])  # green/cyan status LED
    c.set(37, 25, cw[3])  # power button
    # Projector front face (y=28..31) with glowing lens & clean horizontal micro-louvers
    c.rect(31, 28, 39, 31, cw[4])
    c.vline(31, 28, 31, cw[2])
    c.vline(39, 28, 31, cw[1])
    c.hline(31, 39, 31, cw[1])
    # Optical projection lens with bright glowing beam core
    c.rect(32, 28, 34, 30, kr[1])
    c.set(32, 29, gl[6])
    c.set(33, 28, yl[5])
    # Neat horizontal speaker/vent slat on right front
    c.hline(36, 38, 29, cw[2])
    c.hline(36, 38, 30, cw[3])

    # Red-and-White Striped Popcorn Tub beside projector (x=40..43, y=26..32)
    for px in range(40, 44):
        col = rd[4] if px % 2 == 0 else wh[5]
        c.vline(px, 28, 31, col)
    c.hline(40, 43, 32, rd[2])
    c.hline(40, 43, 27, yl[5])
    c.set(41, 26, wh[6])
    c.set(42, 26, yl[4])

    return c.save("mo2k-c20-rooftop-projector")


# ==============================================================================
# 5. mo2k-c20-rooftop-beanbag (3x2 = 48x32, Form-Class A)
# Chill rooftop lounge corner with plush mustard and teal oversized beanbag
# loungers resting on an outdoor woven rug with warm lantern.
# ==============================================================================
def gen_rooftop_beanbag():
    c = Canvas(48, 32)
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    kr = P["kuro"]
    wd = P["wood"]
    sh = P["asphalt"][1]

    # --- Outdoor Woven Boho Rug (x=2..45, y=13..30) ---
    c.rect(3, 14, 44, 29, cr[4])
    c.box_outline(3, 14, 44, 29, sw[2])
    c.hline(3, 44, 30, sw[1])
    c.hline(4, 43, 15, sw[3])
    c.hline(4, 43, 28, sw[3])
    c.hline(4, 43, 27, cr[5])
    for rx in range(5, 43, 4):
        c.set(rx, 28, or_[3])
        c.set(rx + 2, 15, tl[3])
    for fy in range(15, 29, 2):
        c.set(2, fy, cr[5])
        c.set(45, fy, cr[3])

    # Helper to sculpt an authentic, continuous pear/wedge 3/4 beanbag lounger (Class A!)
    # Smooth continuous outer hull (NO constricted snowman neck!) with plump wrap-around
    # side bolsters, sunken 7px 3/4 sitting scoop, and soft rounded front pouf wall.
    def draw_plush_beanbag(x0: int, y0: int, ramp_main, ramp_shade, has_pillow: bool):
        # x0..x0+15 (16px wide), y0..y0+20 (21px tall)
        # Soft oval shadow on woven rug
        c.ellipse(x0 + 8.0, y0 + 19.8, 8.2, 2.4, fill=sw[1])

        # Continuous smooth pear/lounger silhouette row-by-row (widens smoothly from top backrest to plush base)
        row_spans = [
            (0, 4, 11),   # rounded wide top crest (8px)
            (1, 2, 13),   # 12px
            (2, 2, 13),
            (3, 1, 14),   # 14px smooth taper
            (4, 1, 14),
            (5, 1, 14),
            (6, 1, 14),
            (7, 0, 15),   # 16px full plush lounge width (NO neck pinch!)
            (8, 0, 15),
            (9, 0, 15),
            (10, 0, 15),
            (11, 0, 15),
            (12, 0, 15),
            (13, 0, 15),
            (14, 0, 15),
            (15, 0, 15),
            (16, 0, 15),
            (17, 1, 14),
            (18, 1, 14),
            (19, 3, 12),
        ]
        for dy, lx, rx in row_spans:
            y = y0 + dy
            for dx in range(lx, rx + 1):
                x = x0 + dx
                is_left = (dx == lx)
                is_right = (dx == rx)
                if dy == 0 or is_left:
                    col = ramp_shade[1]
                elif dy == 19 or is_right:
                    col = ramp_shade[0]
                elif dy <= 5:
                    # Sloped puffy backrest 3/4 top dome (6px deep!)
                    col = ramp_main[5] if (dy <= 3 and dx <= 11) else ramp_main[4]
                elif dy <= 12:
                    # Wide 7px deep 3/4 lounge seat plane + side arm bolsters!
                    if dx <= 2:
                        col = ramp_main[5]  # sunlit left bolster arm
                    elif dx >= 13:
                        col = ramp_main[3]  # right bolster arm
                    elif dy <= 8:
                        col = ramp_main[3]  # deep cozy sunken seat crease
                    elif dy <= 11:
                        col = ramp_main[4]  # broad 3/4 seat cushion plane
                    else:
                        col = ramp_main[5]  # 1px bright 3/4 front seat roll crest!
                elif dy == 13:
                    # Piping seam separating 3/4 seat top from vertical front pouf wall
                    col = ramp_shade[2] if 2 <= dx <= 13 else ramp_main[3]
                else:
                    # Plump vertical front pouf wall (6px tall: dy=14..19)
                    if dy == 14:
                        col = ramp_main[2]  # soft under-seam shadow
                    elif dy <= 16 and 3 <= dx <= 11:
                        col = ramp_main[3]
                    else:
                        col = ramp_main[2]
                c.set(x, y, col)

        # U-shaped stitched lounge scoop seam & plump front fabric gather pleats
        c.hline(x0 + 4, x0 + 11, y0 + 6, ramp_shade[2])
        c.vline(x0 + 3, y0 + 7, y0 + 11, ramp_shade[2])
        c.vline(x0 + 12, y0 + 7, y0 + 11, ramp_shade[2])
        # Soft fabric gather folds on front pouf face
        c.vline(x0 + 5, y0 + 15, y0 + 18, ramp_shade[1])
        c.vline(x0 + 10, y0 + 15, y0 + 18, ramp_shade[1])

        if has_pillow:
            # Cozy cream throw cushion nestled inside the teal beanbag's sunken seat scoop!
            c.rect(x0 + 4, y0 + 6, x0 + 11, y0 + 10, cr[5])
            c.box_outline(x0 + 4, y0 + 6, x0 + 11, y0 + 10, cr[2])
            c.set(x0 + 4, y0 + 6, ramp_main[4])
            c.set(x0 + 11, y0 + 6, ramp_main[4])
            c.hline(x0 + 5, x0 + 10, y0 + 7, cr[6])

    # Left: Oversized Plush Mustard Beanbag Lounger (x=5..20, y=5..24)
    draw_plush_beanbag(5, 5, yl, or_, has_pillow=False)

    # Right: Oversized Plush Teal Beanbag Lounger (x=22..37, y=6..25)
    draw_plush_beanbag(22, 6, tl, tl, has_pillow=True)

    # --- Warm Rattan / Iron Outdoor Lantern on Right Corner (x=39..44, y=16..28) ---
    c.shadow_ellipse(42.0, 28.0, 3.2, 1.4, sh)
    c.hline(41, 42, 16, kr[2])
    c.set(40, 17, kr[2])
    c.set(43, 17, kr[2])
    c.rect(39, 18, 44, 20, kr[2])
    c.hline(40, 43, 18, kr[4])
    c.rect(39, 21, 44, 26, or_[3])
    c.vline(39, 21, 26, kr[1])
    c.vline(44, 21, 26, kr[0])
    c.rect(41, 22, 42, 25, yl[5])
    c.set(40, 23, yl[4])
    c.set(43, 24, yl[4])
    c.rect(39, 26, 44, 27, kr[1])
    c.hline(40, 43, 26, kr[3])

    return c.save("mo2k-c20-rooftop-beanbag")


# ==============================================================================
# 6. mo2k-c20-balcony-plant-sh (2x3 = 32x48, Form-Class C)
# Airy white wire 3-tier apartment balcony plant stand crowded with terracotta
# succulents, trailing pothos, and a brass mister bottle.
# ==============================================================================
def gen_balcony_plant_sh():
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    br = P["brick"]
    fl = P["foliage"]
    gr = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    pk = P["pink"]
    sl = P["soil"]
    sh = P["asphalt"][1]

    # Ground shadow under 4 wire legs
    c.shadow_ellipse(16.5, 45.0, 12.5, 2.2, sh)

    # --- Airy White Wire 3-Tier Shelf Frame (x=4..27, y=6..45, Class C) ---
    c.vline(6, 6, 42, cw[2])
    c.vline(25, 6, 42, cw[1])
    c.hline(7, 24, 6, cw[4])
    c.hline(7, 24, 8, cw[2])

    # Airy 3/4 white wire-grid shelf tray (4px deep visible top wire mesh + bright front lip)
    def draw_wire_tier(y_top: int):
        c.hline(6, 25, y_top, cw[2])
        # Wire mesh interior bars showing clear 3/4 shelf tray plane
        for sy in range(y_top + 1, y_top + 3):
            for sx in range(6, 26):
                if sx % 2 == 0:
                    c.set(sx, sy, cw[3])
        c.line(6, y_top, 4, y_top + 3, cw[4])
        c.line(25, y_top, 27, y_top + 3, cw[2])
        # Crisp bright white front wire rail + 1px underside wire shadow
        c.hline(4, 27, y_top + 3, wh[6])
        c.hline(4, 27, y_top + 4, cw[1])

    draw_wire_tier(37)
    draw_wire_tier(24)
    draw_wire_tier(12)

    # Front vertical white wire posts (x=4..5 and x=26..27)
    for y in range(8, 45):
        c.set(4, y, cw[1])
        c.set(5, y, wh[6] if y % 4 != 0 else cw[4])
        c.set(26, y, cw[4])
        c.set(27, y, cw[0])
    c.rect(4, 44, 5, 45, cw[0])
    c.rect(26, 44, 27, 45, cw[0])

    # --- BOTTOM TIER ITEMS (deck y=37..40, items y=29..39) ---
    # Left: Terracotta pot with lush leafy Calathea/Fern
    c.rect(9, 35, 14, 39, br[4])
    c.vline(9, 35, 39, br[2])
    c.vline(10, 35, 39, br[5])
    c.vline(14, 35, 39, br[2])
    c.hline(8, 15, 34, br[5])
    c.hline(9, 14, 33, sl[1])
    for fx, fy, fcol in (
        (7, 31, gr[3]), (8, 30, fl[5]), (9, 31, fl[4]), (10, 29, fl[6]),
        (11, 30, gr[4]), (12, 29, fl[5]), (13, 31, fl[4]), (14, 30, gr[3]),
        (15, 32, fl[3]), (8, 32, fl[3]), (11, 32, fl[3]), (13, 32, fl[2])
    ):
        c.set(fx, fy, fcol)

    # Right: Stacked spare terracotta pots + mint mini watering can
    c.rect(17, 34, 20, 39, br[4])
    c.hline(16, 21, 34, br[6])
    c.hline(16, 21, 36, br[5])
    c.vline(20, 34, 39, br[2])
    c.rect(21, 35, 24, 39, tl[4])
    c.vline(21, 35, 39, tl[5])
    c.hline(21, 24, 34, tl[2])
    c.line(21, 36, 19, 34, tl[5])

    # --- MIDDLE TIER ITEMS (deck y=24..27, items y=17..32) ---
    # Left: Terracotta pot with lush cascading Golden Pothos heart-leaf vines!
    c.rect(8, 22, 13, 26, br[4])
    c.vline(8, 22, 26, br[2])
    c.vline(9, 22, 26, br[5])
    c.hline(7, 14, 21, br[6])
    pothos_clusters = [
        # Crown leaves
        (7, 19, fl[4]), (8, 18, fl[5]), (9, 18, fl[6]), (10, 18, fl[4]),
        (11, 19, fl[5]), (12, 18, fl[6]), (13, 19, fl[3]),
        (7, 20, fl[3]), (9, 19, fl[5]), (10, 20, fl[5]), (12, 20, fl[4]),
        # Left cascading vine (2px lush leaf clusters!)
        (6, 21, fl[4]), (7, 21, fl[5]), (6, 23, fl[5]), (7, 23, fl[6]),
        (5, 25, fl[4]), (6, 25, fl[5]), (6, 27, fl[5]), (7, 27, fl[6]),
        (5, 29, fl[3]), (6, 29, fl[5]), (6, 31, fl[4]),
        (6, 22, fl[2]), (6, 24, fl[3]), (6, 26, fl[3]), (6, 28, fl[2]), (6, 30, fl[3]),
        # Center-front cascading vine over white wire bar
        (9, 24, fl[5]), (10, 24, fl[6]), (9, 26, fl[4]), (10, 26, fl[5]),
        (8, 28, fl[5]), (9, 28, fl[6]), (9, 30, fl[4]),
        (9, 25, fl[3]), (9, 27, fl[3]), (9, 29, fl[2]),
        # Right short vine
        (12, 25, fl[4]), (13, 26, fl[5]), (12, 27, fl[6]),
    ]
    for px, py, pcol in pothos_clusters:
        c.set(px, py, pcol)

    # Right: Flowering Barrel Cactus & Jade Succulent in terracotta pots
    c.rect(16, 23, 19, 26, br[4])
    c.hline(16, 19, 22, br[5])
    c.rect(16, 19, 19, 21, gr[3])
    c.vline(17, 19, 21, fl[5])
    c.set(17, 18, pk[4])
    c.set(18, 18, pk[5])

    c.rect(21, 23, 24, 26, br[3])
    c.hline(21, 24, 22, br[5])
    c.rect(21, 20, 24, 21, tl[4])
    c.set(22, 19, tl[5])
    c.set(23, 20, tl[3])

    # --- TOP TIER ITEMS (deck y=12..15, items y=3..14) ---
    # Left: Terracotta rosette Echeveria succulent
    c.rect(7, 11, 11, 14, br[4])
    c.hline(6, 11, 10, br[6])
    c.set(8, 11, br[5])
    c.rect(7, 8, 10, 9, tl[4])
    c.set(8, 7, tl[5])
    c.set(9, 7, P["midori"][6])
    c.set(7, 9, tl[3])
    c.set(10, 9, tl[2])

    # Center: White ribbed ceramic pot with variegated Snake Plant
    c.rect(13, 10, 18, 14, wh[5])
    c.vline(13, 10, 14, cw[2])
    c.vline(14, 10, 14, wh[6])
    c.vline(18, 10, 14, cw[2])
    c.hline(13, 18, 10, wh[6])
    c.vline(14, 5, 9, fl[4])
    c.set(14, 4, yl[4])
    c.vline(15, 3, 9, fl[5])
    c.set(15, 3, yl[5])
    c.vline(16, 4, 9, fl[3])
    c.vline(17, 6, 9, fl[4])
    c.set(17, 5, yl[4])

    # Right: Gleaming Brass Plant Mister Bottle (x=20..24, y=6..14)
    c.rect(20, 11, 24, 14, yl[3])
    c.vline(20, 11, 14, yl[2])
    c.vline(21, 11, 14, yl[5])
    c.vline(24, 11, 14, yl[1])
    c.hline(21, 23, 10, yl[4])
    c.vline(22, 7, 9, yl[4])
    c.set(22, 6, yl[5])
    c.set(20, 8, yl[5])
    c.set(21, 8, yl[3])
    c.set(24, 8, yl[2])

    return c.save("mo2k-c20-balcony-plant-sh")


# ==============================================================================
# 7. mo2k-c20-rooftop-green-tb (3x3 = 48x48, Form-Class C)
# Classic Korean building rooftop patio table shaded by a bright cream market
# umbrella with four stackable chairs.
# ==============================================================================
def gen_rooftop_green_tb():
    c = Canvas(48, 48)
    cr = P["cream"]
    gr = P["green"]
    wd = P["wood"]
    kr = P["kuro"]
    wh = P["white"]
    or_ = P["orange"]
    sh = P["asphalt"][0]
    sh2 = P["asphalt"][1]

    # Ground cast shadow under umbrella/table & 4 chairs
    c.shadow_ellipse(24.0, 42.5, 18.0, 4.2, sh2)
    c.shadow_ellipse(24.0, 42.5, 11.5, 3.0, sh)

    def draw_patio_chair(x0: int, y0: int, facing: str):
        if facing in ("back_l", "back_r"):
            c.rect(x0 + 1, y0, x0 + 7, y0 + 7, gr[3])
            c.box_outline(x0 + 1, y0, x0 + 7, y0 + 7, gr[1])
            c.hline(x0 + 2, x0 + 6, y0 + 1, gr[4])
            for sx in (x0 + 3, x0 + 5):
                c.vline(sx, y0 + 2, y0 + 5, gr[1])
            c.rect(x0, y0 + 7, x0 + 8, y0 + 9, gr[2])
            c.vline(x0 + 1, y0 + 10, y0 + 15, gr[1])
            c.vline(x0 + 7, y0 + 10, y0 + 15, gr[0])
        elif facing == "front_l":
            c.vline(x0 + 1, y0 + 11, y0 + 16, gr[1])
            c.vline(x0 + 6, y0 + 11, y0 + 15, gr[1])
            c.rect(x0, y0, x0 + 4, y0 + 9, gr[3])
            c.box_outline(x0, y0, x0 + 4, y0 + 9, gr[1])
            c.vline(x0 + 1, y0 + 1, y0 + 8, gr[4])
            c.vline(x0 + 2, y0 + 2, y0 + 7, gr[2])
            c.rect(x0 + 1, y0 + 8, x0 + 9, y0 + 11, gr[3])
            c.hline(x0 + 2, x0 + 8, y0 + 8, gr[4])
            c.hline(x0 + 1, y0 + 9, y0 + 11, gr[1])
            c.hline(x0 + 2, x0 + 7, y0 + 5, gr[4])
            c.vline(x0 + 7, y0 + 6, y0 + 8, gr[2])
            c.vline(x0 + 2, y0 + 12, y0 + 18, gr[3])
            c.vline(x0 + 8, y0 + 12, y0 + 18, gr[2])
            c.set(x0 + 2, y0 + 18, gr[0])
            c.set(x0 + 8, y0 + 18, gr[0])
        elif facing == "front_r":
            c.vline(x0 + 3, y0 + 11, y0 + 15, gr[1])
            c.vline(x0 + 8, y0 + 11, y0 + 16, gr[0])
            c.rect(x0 + 5, y0, x0 + 9, y0 + 9, gr[3])
            c.box_outline(x0 + 5, y0, x0 + 9, y0 + 9, gr[1])
            c.vline(x0 + 8, y0 + 1, y0 + 8, gr[2])
            c.vline(x0 + 6, y0 + 2, y0 + 7, gr[4])
            c.rect(x0, y0 + 8, x0 + 8, y0 + 11, gr[3])
            c.hline(x0 + 1, x0 + 7, y0 + 8, gr[4])
            c.hline(x0, x0 + 8, y0 + 11, gr[1])
            c.hline(x0 + 2, x0 + 7, y0 + 5, gr[4])
            c.vline(x0 + 2, y0 + 6, y0 + 8, gr[2])
            c.vline(x0 + 1, y0 + 12, y0 + 18, gr[3])
            c.vline(x0 + 7, y0 + 12, y0 + 18, gr[2])
            c.set(x0 + 1, y0 + 18, gr[0])
            c.set(x0 + 7, y0 + 18, gr[0])

    draw_patio_chair(10, 19, "back_l")
    draw_patio_chair(29, 19, "back_r")

    # Heavy cast-iron umbrella base under table
    c.ellipse(23.5, 41.5, 4.0, 1.6, fill=kr[2], outline=kr[0])
    c.vline(23, 33, 41, wd[2])
    c.vline(24, 33, 41, wd[1])

    # Classic Korean Rooftop Molded Green Patio Table (x=13..34, y=23..43)
    c.line(16, 33, 15, 42, gr[2])
    c.line(17, 33, 16, 42, gr[1])
    c.line(31, 33, 32, 42, gr[2])
    c.line(30, 33, 31, 42, gr[0])
    c.vline(19, 33, 39, gr[1])
    c.vline(28, 33, 39, gr[0])

    # 10px deep 3/4 Patio Tabletop
    c.ellipse(23.5, 28.5, 10.8, 4.8, fill=gr[1], outline=gr[0])
    c.ellipse(23.5, 27.5, 10.6, 4.5, fill=gr[3], outline=gr[1])
    c.ellipse(23.5, 27.2, 8.8, 3.4, fill=gr[2])
    c.hline(15, 21, 25, gr[4])
    c.hline(15, 22, 30, gr[4])
    # Cold drinks on the patio table
    c.rect(17, 25, 18, 28, wh[6])
    c.set(17, 26, or_[4])
    c.rect(28, 26, 29, 29, wh[6])
    c.set(28, 27, P["glass"][5])

    # Umbrella wooden pole descending into center grommet
    c.ellipse(23.5, 27.5, 1.8, 1.0, fill=gr[1])
    c.vline(23, 18, 27, wd[4])
    c.vline(24, 18, 27, wd[2])

    draw_patio_chair(4, 26, "front_l")
    draw_patio_chair(34, 26, "front_r")

    # Bright Cream Octagonal Market Umbrella Canopy overhead (x=5..42, y=2..19)
    for y in range(4, 17):
        t = (y - 4) / 12.0
        half_w = int(round(3 + 15.5 * (t ** 0.72)))
        x_left = 24 - half_w
        x_right = 23 + half_w
        for x in range(x_left, x_right + 1):
            rel = (x - 23.5) / max(half_w, 1)
            if rel < -0.52:
                col = cr[5]
            elif rel < -0.15:
                col = cr[6]
            elif rel < 0.22:
                col = cr[5]
            elif rel < 0.58:
                col = cr[4]
            else:
                col = cr[3]
            c.set(x, y, col)
        c.set(x_left, y, cr[1])
        c.set(x_right, y, cr[0])

    c.hline(21, 26, 4, cr[6])
    c.set(20, 4, cr[2])
    c.set(27, 4, cr[1])
    c.rect(23, 2, 24, 3, wd[4])
    c.set(23, 2, wd[5])

    for rx in (10, 17, 24, 30, 37):
        c.line(23 if rx <= 24 else 24, 4, rx, 16, cr[3] if rx < 25 else cr[2])

    c.hline(6, 41, 16, cr[2])
    valance_segments = [
        (6, 10, cr[4]),
        (11, 17, cr[5]),
        (18, 29, cr[4]),
        (30, 36, cr[3]),
        (37, 41, cr[2]),
    ]
    for vx0, vx1, vcol in valance_segments:
        c.rect(vx0, 17, vx1, 18, vcol)
        c.hline(vx0, vx1, 19, cr[1])
        c.vline(vx0, 17, 19, cr[1])
    c.vline(41, 17, 19, cr[0])

    return c.save("mo2k-c20-rooftop-green-tb")


# ==============================================================================
# 8. mo2k-c20-balcony-swing-ch (2x3 = 32x48, Form-Class C)
# Boho woven-wicker teardrop hanging egg swing chair suspended from a curved
# dark-iron stand with plump cream cushion.
# ==============================================================================
def gen_balcony_swing_ch():
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    sw = P["straw"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    or_ = P["orange"]
    sh2 = P["asphalt"][1]

    # Ground shadow under circular iron ring base
    c.shadow_ellipse(16.0, 43.0, 12.0, 3.8, sh2)

    # --- 1. Heavy 3/4 Circular Dark-Iron Base Ring on floor (x=4..27, y=38..46) ---
    for y in range(38, 47):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 42.0) / 4.0
            d = nx * nx + ny * ny
            nx_in = (x - 15.5) / 8.5
            ny_in = (y - 42.2) / 2.5
            d_in = nx_in * nx_in + ny_in * ny_in
            if d <= 1.0 and d_in > 1.0:
                col = kr[3] if y <= 41 else kr[2]
                if d > 0.82:
                    col = kr[0] if y >= 43 else kr[1]
                c.set(x, y, col)
    c.hline(14, 18, 39, kr[2])
    for fx, fy in ((6, 44), (25, 44), (9, 39), (22, 39)):
        c.rect(fx, fy, fx + 1, fy + 1, kr[0])

    # --- 2. Curved Dark-Iron C-Arm Stand Pole + Top Suspension Chain ---
    for y in range(8, 39):
        px = 25 if 14 <= y <= 33 else (24 if 10 <= y <= 36 else 22)
        c.set(px, y, kr[3])
        c.set(px + 1, y, kr[1])
    arch_pixels = [
        (23, 8), (22, 6), (21, 5), (20, 4), (19, 3), (18, 3), (17, 3), (16, 3), (15, 4), (15, 5)
    ]
    for ax, ay in arch_pixels:
        c.set(ax, ay, kr[4])
        c.set(ax, ay + 1, kr[1])
        c.set_if_empty(ax + 1, ay, kr[2])

    # Silver suspension spring & chain link
    c.set(15, 6, st[5])
    c.set(16, 7, st[3])
    c.set(15, 8, st[6])
    c.set(16, 9, st[4])
    c.rect(14, 10, 17, 11, cd[3])

    # --- 3. Boho Woven-Wicker Teardrop Hanging Egg Basket (x=5..25, y=11..36) ---
    for y in range(11, 37):
        t = (y - 11) / 25.0
        if t < 0.62:
            hw = 2.0 + 8.2 * math.sin((t / 0.62) * (math.pi / 2))
        else:
            u = (t - 0.62) / 0.38
            hw = 10.2 * math.sqrt(max(0.0, 1.0 - 0.78 * u * u))
        x0 = int(round(15.0 - hw))
        x1 = int(round(15.0 + hw))
        for x in range(x0, x1 + 1):
            is_outer = (x <= x0 + 1) or (x >= x1 - 1) or (y <= 12) or (y >= 35)
            if x == x0 or y == 11:
                c.set(x, y, wd[2])
            elif x == x1 or y == 36:
                c.set(x, y, wd[1])
            elif is_outer:
                c.set(x, y, cd[5] if (x + y) % 2 == 0 else sw[3])
            else:
                # Deep hollow interior wicker lattice back wall!
                if (x + y) % 2 == 0:
                    c.set(x, y, wd[2])
                else:
                    c.set(x, y, cd[2] if x < 15 else wd[1])

    for y in range(15, 32, 2):
        for x in range(6, 11):
            if c.get(x, y) in (cd[5], sw[3]):
                c.set(x, y, cd[6])
                break

    # --- 4. Plump Tufted Cream Cushion + Headrest Pillow inside Hollow Cocoon ---
    # Headrest pillow tied inside upper back (x=11..18, y=15..19)
    c.rect(11, 15, 18, 19, cr[5])
    c.box_outline(11, 15, 18, 19, cr[2])
    c.hline(12, 17, 16, cr[6])
    c.set(14, 17, cr[3])

    # Plump lounge cushion nestled inside lower basket while leaving 2px dark hollow wall
    # visible along the right interior rim so 3D egg-cocoon depth reads unmistakably!
    for y in range(22, 34):
        hw_c = 6 if 24 <= y <= 31 else 5
        cx0 = 14 - hw_c
        cx1 = 14 + hw_c  # shifted 1px left -> exposes hollow right wicker inner wall!
        for x in range(cx0, cx1 + 1):
            if y == 22 or x == cx0:
                col = cr[4]
            elif y == 33 or x == cx1:
                col = cr[2]
            elif y <= 26:
                col = cr[5]  # backrest cushion curve
            elif y <= 30:
                col = cr[6] if x < 17 else cr[5]  # bright 3/4 seat lap top!
            else:
                col = cr[4]  # front plump bolster roll
            c.set(x, y, col)

    # Button tufts & front seat roll highlight
    c.set(11, 25, cr[3])
    c.set(16, 25, cr[3])
    c.set(14, 28, cr[3])
    c.hline(10, 18, 30, wh[6])
    # Cozy boho terracotta accent pillow tucked on right side of seat (x=16..20, y=24..28)
    c.rect(16, 24, 20, 28, or_[3])
    c.hline(17, 19, 25, or_[4])
    c.vline(16, 25, 28, or_[2])
    c.hline(16, 20, 28, or_[1])

    # Braided wicker front basket lip cradling the bottom of the cream cushion
    c.hline(10, 20, 34, cd[5])
    c.hline(11, 19, 35, sw[3])

    return c.save("mo2k-c20-balcony-swing-ch")


# ==============================================================================
# 9. mo2k-c20-rooftop-dog-pool (3x2 = 48x32, Form-Class A)
# Cheerful sky-blue and white striped inflatable summer kiddie/terrace wading
# pool brimming with sparkling water and a yellow rubber duck.
# ==============================================================================
def gen_rooftop_dog_pool():
    c = Canvas(48, 32)
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    sh = P["asphalt"][1]
    sh0 = P["asphalt"][0]

    # Ground shadow on terrace floor
    c.shadow_ellipse(24.5, 23.0, 21.5, 8.0, sh)
    c.shadow_ellipse(24.5, 24.0, 20.0, 6.8, sh0)

    def stadium_dist(x: float, y: float, cy: float, rx_cap: float, ry: float, half_straight: float) -> float:
        dx = max(0.0, abs(x - 23.5) - half_straight)
        nx = dx / rx_cap
        ny = (y - cy) / ry
        return nx * nx + ny * ny

    # --- 1. Lower Vertical 2-Ring Sky-Blue & White Striped Inflatable Wall (y=14..28) ---
    for y in range(14, 29):
        for x in range(3, 45):
            d = stadium_dist(x, y, 19.5, 9.5, 8.8, 11.0)
            if d <= 1.0:
                dx = max(0.0, abs(x - 23.5) - 11.0)
                y_bot = 19.5 + 8.8 * math.sqrt(max(0.0, 1.0 - (dx / 9.5) ** 2))
                rel_from_bot = y_bot - y

                if rel_from_bot < 1.0:
                    col = bl[1]
                elif rel_from_bot < 4.2:
                    col = bl[4] if x < 34 else bl[3]
                    if 2.2 <= rel_from_bot <= 3.3 and 8 <= x <= 32:
                        col = bl[5]
                elif rel_from_bot < 5.3:
                    col = cw[2] if x < 34 else cw[1]
                elif rel_from_bot < 8.2:
                    col = wh[5] if x < 35 else cw[3]
                    if 6.3 <= rel_from_bot <= 7.3 and 8 <= x <= 33:
                        col = wh[6]
                else:
                    col = bl[4] if x < 35 else bl[3]

                if x <= 4:
                    col = bl[2] if col in bl else cw[2]
                elif x >= 43:
                    col = bl[1] if col in bl else cw[1]
                c.set(x, y, col)

    # --- 2. Broad 3/4 Top Plane (y=5..19 -> 15px deep puffy top ring + brimming water!) ---
    for y in range(5, 20):
        for x in range(3, 45):
            d_outer = stadium_dist(x, y, 12.0, 9.5, 7.2, 11.0)
            if d_outer <= 1.0:
                d_inner = stadium_dist(x, y, 12.2, 6.5, 4.5, 11.0)
                if d_inner > 1.0:
                    if d_outer > 0.80:
                        col = bl[2] if y >= 13 else cw[2]
                    elif d_outer > 0.45 and y <= 14:
                        col = wh[6] if x < 34 else wh[5]
                    else:
                        col = wh[5] if y < 16 else cw[4]
                    c.set(x, y, col)
                else:
                    if y <= 9:
                        col = bl[3]
                    elif y == 10:
                        col = gl[4]
                    elif y <= 13:
                        col = gl[5]
                    else:
                        col = tl[4] if (x + y) % 5 == 0 else gl[5]
                    c.set(x, y, col)

    for x in range(7, 41):
        for y in range(7, 18):
            if c.get(x, y) in (gl[4], gl[5], bl[3], tl[4]):
                if c.get(x, y - 1) in (wh[5], wh[6], cw[4]):
                    c.set(x, y - 1, cw[3])

    # Sparkling water surface highlights & ripples
    for rx, ry in (
        (10, 11), (11, 11), (16, 10), (17, 10), (19, 14), (20, 14), (21, 14),
        (34, 11), (35, 11), (37, 13), (11, 14), (12, 14), (22, 10)
    ):
        c.set(rx, ry, gl[6])
    c.set(17, 10, wh[6])
    c.set(20, 14, wh[6])
    c.set(35, 11, wh[6])

    # Cute Pink Mini Swim-Ring / Dog Toy floating on left water (x=12..16, y=11..13)
    c.hline(13, 15, 11, pk[5])
    c.set(12, 12, pk[4])
    c.set(16, 12, pk[3])
    c.hline(13, 15, 13, pk[4])
    c.set(14, 12, gl[5])  # center ring hole showing pool water!

    # --- 3. Cheerful Yellow Rubber Duck Floating on Right Water (x=24..32, y=7..14) ---
    c.hline(25, 32, 14, wh[6])
    c.set(24, 13, gl[6])
    c.set(33, 13, gl[6])
    c.rect(26, 10, 31, 13, yl[4])
    c.hline(27, 30, 11, yl[5])
    c.set(31, 9, yl[4])
    c.hline(26, 31, 13, yl[3])
    c.rect(26, 7, 29, 10, yl[5])
    c.set(29, 7, yl[4])
    c.set(27, 8, P["ink"][0])
    c.set(24, 9, or_[4])
    c.set(25, 9, or_[4])
    c.set(25, 8, or_[5])

    # Tiny white inflation valve cap on front-right lower ring
    c.rect(36, 24, 37, 25, wh[6])
    c.set(37, 25, cw[2])

    return c.save("mo2k-c20-rooftop-dog-pool")


# ==============================================================================
# 10. mo2k-c20-balcony-storage (3x2 = 48x32, Form-Class A)
# Clean charcoal-and-wood weatherproof outdoor terrace deck storage bench box
# topped with striped throw pillows.
# ==============================================================================
def gen_balcony_storage():
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    or_ = P["orange"]
    sh = P["asphalt"][0]
    sh2 = P["asphalt"][1]

    # Ground shadow shifted bottom-right
    c.rect(4, 28, 45, 30, sh2)
    c.rect(5, 29, 44, 30, sh)

    # --- Form-Class A Rectangular 3/4 Deck Storage Bench Box (x=3..44, y=8..29) ---
    # 1. 8px Deep Parallel Horizontal Wooden Slat Lid (x=3..44, y=8..15)
    c.box_outline(3, 8, 44, 15, kr[1])
    c.hline(4, 43, 8, kr[3])
    c.vline(3, 9, 15, kr[2])
    c.vline(44, 9, 15, kr[0])

    lid_rows = [
        (9, cd[4], cd[5]),
        (10, cd[5], cd[6]),
        (11, wd[3], wd[4]),
        (12, cd[4], cd[5]),
        (13, cd[5], cd[6]),
        (14, cd[4], cd[3]),
    ]
    for ly, base_c, hi_c in lid_rows:
        c.hline(4, 43, ly, base_c)
        if base_c != wd[3]:
            for gx in range(7, 41, 8):
                c.set(gx, ly, hi_c)
                c.set(gx + 1, ly, hi_c)

    # 2. 1px Crisp Front Overhanging Lid Lip (y=15..16)
    c.hline(3, 44, 15, cd[6])
    c.set(3, 15, kr[2])
    c.set(44, 15, kr[0])
    c.hline(3, 44, 16, kr[2])
    c.set(44, 16, kr[0])

    # 3. 1px Eave Shadow (y=17) + Vertical Charcoal-and-Wood Front Face (x=4..43, y=18..28)
    c.hline(4, 43, 17, kr[0])
    c.rect(4, 18, 43, 27, kr[2])
    c.vline(4, 17, 28, kr[1])
    c.vline(43, 17, 28, kr[0])
    for sx0, sx1 in ((5, 6), (23, 24), (41, 42)):
        c.rect(sx0, 18, sx1, 27, cd[3])
        c.vline(sx0, 18, 27, cd[4])

    for px0, px1 in ((8, 21), (26, 39)):
        c.box_outline(px0, 19, px1, 26, kr[1])
        for py in range(20, 26):
            c.hline(px0 + 1, px1 - 1, py, kr[3] if py % 2 == 0 else kr[1])
        c.hline(px0 + 1, px1 - 1, 26, kr[4])

    # Center recessed chrome handle & lid latch
    c.rect(22, 16, 25, 18, st[4])
    c.hline(22, 25, 16, st[6])
    c.hline(23, 24, 17, kr[1])

    c.hline(4, 43, 27, kr[1])
    c.rect(4, 28, 8, 29, kr[1])
    c.hline(5, 7, 28, kr[3])
    c.rect(39, 28, 43, 29, kr[0])
    c.hline(40, 42, 28, kr[2])

    # --- 4. Plush Rounded-Square Striped Throw Pillows on left & right of deck lid ---
    # Left Plump Pillow: Cream & Blue Nautical Stripes (x=6..15, y=5..12)
    c.hline(7, 15, 13, wd[2])  # contact shadow on wood lid
    for y in range(5, 13):
        for x in range(6, 16):
            # Soft rounded corners (no detached 1px antenna pixels!)
            if (x in (6, 15) and y in (5, 12)):
                continue
            is_edge = (y in (5, 12) or x in (6, 15) or (x in (7, 14) and y in (5, 12)))
            stripe = ((x + y) // 2) % 2 == 0
            if is_edge:
                col = cr[3] if stripe else nv[2]
            else:
                if stripe:
                    col = cr[6] if y <= 8 else cr[5]
                else:
                    col = bl[4] if y <= 8 else bl[3]
            c.set(x, y, col)

    # Right Plump Pillow: Cream & Terracotta Striped Cushion (x=32..41, y=5..12)
    c.hline(32, 40, 13, wd[2])
    for y in range(5, 13):
        for x in range(32, 42):
            if (x in (32, 41) and y in (5, 12)):
                continue
            is_edge = (y in (5, 12) or x in (32, 41) or (x in (33, 40) and y in (5, 12)))
            stripe = ((y - 5) // 2) % 2 == 0
            if is_edge:
                col = cr[3] if stripe else or_[2]
            else:
                if stripe:
                    col = cr[6] if x <= 37 else cr[5]
                else:
                    col = or_[4] if x <= 37 else or_[3]
            c.set(x, y, col)

    return c.save("mo2k-c20-balcony-storage")


# ==============================================================================
# 4x QA Contact Sheet Builder (preview_4x.png)
# ==============================================================================
ITEMS = [
    ("mo2k-c20-rooftop-table-lt", "3x2 Class A", gen_rooftop_table_lt),
    ("mo2k-c20-balcony-bistro-2", "3x2 Class C", gen_balcony_bistro_2),
    ("mo2k-c20-rooftop-bbq-mini", "3x2 Class C", gen_rooftop_bbq_mini),
    ("mo2k-c20-rooftop-projector", "3x3 Class B", gen_rooftop_projector),
    ("mo2k-c20-rooftop-beanbag", "3x2 Class A", gen_rooftop_beanbag),
    ("mo2k-c20-balcony-plant-sh", "2x3 Class C", gen_balcony_plant_sh),
    ("mo2k-c20-rooftop-green-tb", "3x3 Class C", gen_rooftop_green_tb),
    ("mo2k-c20-balcony-swing-ch", "2x3 Class C", gen_balcony_swing_ch),
    ("mo2k-c20-rooftop-dog-pool", "3x2 Class A", gen_rooftop_dog_pool),
    ("mo2k-c20-balcony-storage", "3x2 Class A", gen_balcony_storage),
]


def build_preview(paths):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 250
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (38, 38, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c20_urban_nature_life / c20_b07 (4x Nearest-Neighbor QA Sheet)",
        fill=(240, 236, 224, 255),
        font=font,
    )

    for idx, ((name, meta, _), path) in enumerate(zip(ITEMS, paths)):
        r = idx // cols
        col_i = idx % cols
        cx = pad + col_i * cell_w
        cy = header_h + pad + r * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6], fill=(54, 54, 68, 255), outline=(88, 88, 108, 255))

        sprite = Image.open(path).convert("RGBA")
        sw, sh = sprite.size
        up = sprite.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)

        ox = cx + (cell_w - sw * scale) // 2
        oy = cy + 20 + (192 - sh * scale) // 2
        for ty in range(sh // 16):
            for tx in range(sw // 16):
                gx0 = ox + tx * 16 * scale
                gy0 = oy + ty * 16 * scale
                bg = (68, 70, 84, 255) if (tx + ty) % 2 == 0 else (60, 62, 76, 255)
                draw.rectangle([gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1], fill=bg)
        draw.rectangle([ox - 1, oy - 1, ox + sw * scale, oy + sh * scale], outline=(112, 116, 138, 255))

        sheet.alpha_composite(up, (ox, oy))

        short_name = name.replace("mo2k-c20-", "")
        draw.text((cx + 12, cy + cell_h - 36), f"{idx + 1}. {short_name}", fill=(245, 242, 232, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 21), f"{sw}x{sh}px ({meta})", fill=(176, 184, 204, 255), font=font)

    sheet.save(PREVIEW_PATH)
    print(f"Saved 4x QA sheet: {PREVIEW_PATH}")


def main():
    paths = []
    for name, meta, fn in ITEMS:
        p = fn()
        paths.append(p)
        print(f"Generated {p.name} ({meta})")
    build_preview(paths)


if __name__ == "__main__":
    main()
