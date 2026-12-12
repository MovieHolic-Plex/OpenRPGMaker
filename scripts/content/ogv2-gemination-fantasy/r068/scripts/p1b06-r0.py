import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def get_alpha(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))[3]
        return 0

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_leaning_book(c, x_base, w_spine, w_cover, y_top, y_bot, tilt_px, ramp, gold_rows, has_emblem=False):
    pages = PAL["cream"]
    gold = PAL["yellow"]
    total_h = max(1, y_bot - y_top)

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / total_h
        shift = int(round((1.0 - t) * (-tilt_px)))
        xs = x_base + shift
        x_crease = xs + w_spine
        xc_end = x_crease + w_cover

        if y == y_top:
            c.hline(xs, xc_end, y, ramp[0])
        elif y in (y_top + 1, y_top + 2):
            c.px(xs, y, ramp[0])
            for x in range(xs + 1, x_crease):
                c.px(x, y, ramp[5] if x == xs + 1 else ramp[4])
            c.px(x_crease, y, ramp[2])
            for x in range(x_crease + 1, xc_end):
                shade = pages[6] if (y == y_top + 1 and x < xc_end - 1) else pages[5]
                if x == xc_end - 1 and y == y_top + 2:
                    shade = pages[4]
                c.px(x, y, shade)
            c.px(xc_end, y, ramp[0])
        elif y == y_top + 3:
            c.px(xs, y, ramp[0])
            for x in range(xs + 1, x_crease):
                c.px(x, y, ramp[4])
            c.hline(x_crease, xc_end - 1, y, ramp[4])
            c.px(xc_end, y, ramp[0])
        else:
            c.px(xs, y, ramp[0])
            is_band = (y - y_top) in gold_rows
            for dx in range(1, w_spine):
                if is_band:
                    c.px(xs + dx, y, gold[5] if dx == 1 else gold[3])
                else:
                    c.px(xs + dx, y, ramp[4] if dx == 1 else ramp[3])
            c.px(x_crease, y, ramp[1])
            for x in range(x_crease + 1, xc_end):
                rel_x = x - (x_crease + 1)
                shade = ramp[3] if (rel_x + (y - y_top)) < w_cover + 4 else ramp[2]
                c.px(x, y, shade)
            c.px(xc_end, y, ramp[0])

            if has_emblem and y_top + 5 <= y <= y_top + 8:
                em_x = x_crease + 2
                if y in (y_top + 5, y_top + 8):
                    c.px(em_x, y, gold[4])
                else:
                    c.px(em_x, y, gold[5])
                    if em_x + 1 < xc_end:
                        c.px(em_x + 1, y, gold[3])


def make_birch_sled_book_bin():
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    birch = PAL["cream"]
    gold = PAL["yellow"]
    steel = PAL["steel"]

    # Soft opaque contact shadow
    c.hline(5, 43, 28, pave[0])
    c.hline(3, 44, 29, pave[0])
    c.hline(6, 41, 29, ink[0])
    c.hline(7, 39, 30, pave[0])

    # Far runner (back plane: rear heel peek + front-right curled runner)
    c.hline(3, 6, 22, wood[0])
    c.hline(3, 6, 21, wood[2])
    c.px(2, 20, wood[0])
    c.px(3, 20, wood[3])
    c.px(2, 19, gold[2])
    c.px(3, 19, wood[0])

    # Far runner extending past right end and curling tightly around x=38..41
    c.hline(33, 39, 22, wood[2])
    c.hline(33, 39, 23, wood[0])
    # Far runner upward curl
    far_curl_outline = [
        (39, 22), (40, 22), (40, 21), (41, 20), (41, 19), (41, 18),
        (41, 17), (41, 16), (40, 15), (39, 14), (38, 14), (37, 15),
        (37, 16), (38, 17), (39, 17), (39, 21)
    ]
    for px_x, px_y in far_curl_outline:
        c.px(px_x, px_y, wood[0])
    for py in range(16, 22):
        c.px(40, py, wood[3])
    c.px(39, 15, gold[2])
    c.px(38, 15, gold[3])
    c.px(38, 16, gold[1])
    # Strut to far runner
    c.vline(36, 20, 21, wood[1])
    c.px(35, 21, wood[0])

    # Birch book bin: back wall and open top cavity (3/4 oblique top plane)
    # Top plane corners: FL(6,15), FR(34,15), BL(10,10), BR(37,10)
    c.poly([(6, 15), (10, 10), (37, 10), (34, 15)], fill=wood[1], outline=birch[0])
    # Inner wood shading along back/left inside walls
    c.hline(11, 35, 11, birch[3])
    c.hline(11, 35, 12, wood[2])
    c.hline(10, 34, 13, wood[2])
    c.hline(9, 34, 14, wood[1])
    # Left angled birch rim (top plane thickness)
    c.line(6, 15, 10, 10, birch[0])
    c.line(7, 15, 11, 10, birch[5])
    c.line(8, 15, 12, 10, birch[3])
    c.hline(10, 37, 10, birch[0])

    # Three large green books leaning above open top
    # Book 1 (left, emerald green)
    draw_leaning_book(
        c, x_base=11, w_spine=3, w_cover=4, y_top=3, y_bot=16,
        tilt_px=2, ramp=PAL["green"], gold_rows=(5, 9), has_emblem=False
    )
    # Book 2 (center, tallest, bright foliage green)
    draw_leaning_book(
        c, x_base=19, w_spine=3, w_cover=4, y_top=2, y_bot=16,
        tilt_px=2, ramp=PAL["foliage"], gold_rows=(5, 8, 11), has_emblem=True
    )
    # Book 3 (right, wider tilt, sage midori green)
    draw_leaning_book(
        c, x_base=27, w_spine=3, w_cover=5, y_top=4, y_bot=16,
        tilt_px=3, ramp=PAL["midori"], gold_rows=(5, 9), has_emblem=True
    )

    # Birch bin right angled 3/4 end-panel: FR_top(34,15), BR_top(37,10), BR_bot(37,19), FR_bot(34,24)
    c.poly([(34, 15), (37, 10), (37, 19), (34, 24)], fill=birch[2], outline=birch[0])
    c.line(35, 14, 36, 12, birch[4])
    c.vline(36, 13, 18, birch[1])
    c.vline(35, 16, 22, birch[2])
    # Birch lenticel marks on right end wall
    c.px(35, 17, birch[0])
    c.px(36, 16, birch[0])
    c.px(35, 20, birch[0])

    # Birch bin front face (x=6..34, y=15..24) covering lower book bases
    c.rect(6, 15, 34, 24, birch[4])
    # Outlines
    c.hline(6, 34, 15, birch[0])
    c.hline(6, 34, 24, birch[0])
    c.vline(6, 15, 24, birch[0])
    c.vline(34, 15, 24, birch[0])

    # Top birch rim bevel & highlight
    c.hline(7, 29, 16, birch[6])
    c.hline(30, 33, 16, birch[5])
    c.hline(7, 33, 17, birch[3])

    # Corner vertical birch framing posts
    c.vline(7, 16, 23, birch[6])
    c.vline(8, 17, 23, birch[3])
    c.vline(32, 17, 23, birch[2])
    c.vline(33, 16, 23, birch[3])

    # Birch bark main planks (x=9..31, y=18..23)
    for y in range(18, 24):
        for x in range(9, 32):
            if y == 18 and x < 24:
                col = birch[5]
            elif y == 20:
                col = birch[2]  # horizontal plank seam
            elif y >= 22 and x > 22:
                col = birch[3]
            elif y == 21 and x < 20:
                col = birch[5]
            else:
                col = birch[4]
            c.px(x, y, col)

    # Characteristic birch bark dark horizontal lenticel dashes + bright lower lip
    lenticels = [
        (11, 18, 3), (20, 18, 2), (27, 19, 3),
        (15, 21, 3), (24, 22, 2), (10, 22, 2), (29, 22, 2),
    ]
    for lx, ly, lw in lenticels:
        c.hline(lx, lx + lw - 1, ly, birch[0])
        if ly + 1 <= 23:
            c.hline(lx, lx + lw - 1, ly + 1, birch[6] if lx < 24 else birch[5])

    # Near runner stanchions & angled front strut
    for sx in (10, 21, 31):
        c.vline(sx - 1, 25, 26, wood[0])
        c.vline(sx, 25, 26, wood[4])
        c.vline(sx + 1, 25, 26, wood[2])
        c.vline(sx + 2, 25, 26, wood[0])
    # Angled diagonal brace out to projecting front runner
    c.line(34, 22, 39, 26, wood[0])
    c.line(34, 23, 38, 26, wood[4])

    # Near runner main beam (projects far past x=34 all the way out to x=46!)
    c.hline(4, 42, 26, wood[0])
    c.hline(4, 42, 27, wood[4])
    c.hline(6, 28, 27, wood[5])
    c.hline(4, 41, 28, steel[3])
    c.hline(8, 34, 28, steel[5])
    c.px(4, 28, wood[0])
    c.px(42, 28, wood[0])

    # Near runner rear heel curl (left: x=1..4, y=23..27)
    c.px(3, 27, wood[4])
    c.px(2, 27, wood[0])
    c.px(2, 26, wood[4])
    c.px(1, 26, wood[0])
    c.px(3, 26, wood[0])
    c.px(1, 25, wood[0])
    c.px(2, 25, wood[5])
    c.px(3, 25, wood[0])
    c.px(1, 24, wood[0])
    c.px(2, 24, gold[4])
    c.px(3, 24, gold[2])
    c.px(2, 23, wood[0])
    c.px(3, 23, wood[0])

    # Projecting front runner grand curl (x=39..46, y=16..27)
    # Outer dark outline
    front_outline = [
        (41, 28), (42, 28), (43, 27), (44, 26), (45, 25), (46, 23), (46, 22),
        (46, 21), (46, 20), (46, 19), (45, 18), (44, 17), (43, 16), (42, 16),
        (41, 16), (40, 17), (39, 18), (39, 19), (40, 20), (41, 21), (42, 21),
        (43, 20), (42, 19), (43, 24), (42, 25), (41, 26)
    ]
    for fx, fy in front_outline:
        c.px(fx, fy, wood[0])

    # Bentwood core of projecting runner curve
    wood_core = [
        (42, 27, wood[3]), (42, 26, wood[4]), (43, 26, wood[3]), (43, 25, wood[4]),
        (44, 25, wood[3]), (44, 24, wood[5]), (45, 24, wood[3]), (45, 23, wood[4]),
        (44, 23, wood[0]), (45, 22, wood[4]), (44, 22, wood[0]), (45, 21, wood[5]),
        (44, 21, wood[0]), (45, 20, wood[5]), (44, 20, wood[3]), (45, 19, wood[4]),
    ]
    for fx, fy, fcol in wood_core:
        c.px(fx, fy, fcol)

    # Brass scroll tip on projecting runner spiral
    brass_tip = [
        (44, 19, gold[4]), (44, 18, gold[5]), (43, 18, gold[4]), (43, 17, gold[5]),
        (42, 17, gold[5]), (41, 17, gold[4]), (40, 18, gold[4]), (41, 18, gold[3]),
        (40, 19, gold[3]), (41, 20, gold[4]), (42, 20, gold[2]), (41, 19, gold[0]),
    ]
    for fx, fy, fcol in brass_tip:
        c.px(fx, fy, fcol)

    return c.img


def draw_acorn_skittle(c, x0, y0):
    dw = PAL["darkwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]

    # Acorn stem nub (dy=0)
    c.px(x0 + 2, y0, dw[0])
    c.px(x0 + 3, y0, wood[4])
    c.px(x0 + 4, y0, dw[0])

    # Acorn cap dome (dy=1..4, 6px wide overhanging cap)
    # dy=1
    c.px(x0 + 1, y0 + 1, dw[0])
    c.px(x0 + 2, y0 + 1, wood[4])
    c.px(x0 + 3, y0 + 1, dw[4])
    c.px(x0 + 4, y0 + 1, dw[0])

    # dy=2..3 textured cross-hatched acorn cupule
    for dy in (2, 3):
        c.px(x0, y0 + dy, dw[0])
        c.px(x0 + 5, y0 + dy, dw[0])
        for dx in range(1, 5):
            checker = (dx + dy) % 2 == 0
            if dx == 1 and dy == 2:
                col = wood[5]
            elif dx <= 2:
                col = wood[4] if checker else dw[3]
            else:
                col = dw[4] if checker else dw[2]
            c.px(x0 + dx, y0 + dy, col)

    # dy=4 overhanging cap rim
    c.px(x0, y0 + 4, dw[0])
    c.px(x0 + 1, y0 + 4, dw[3])
    c.px(x0 + 2, y0 + 4, dw[2])
    c.px(x0 + 3, y0 + 4, dw[1])
    c.px(x0 + 4, y0 + 4, dw[1])
    c.px(x0 + 5, y0 + 4, dw[0])

    # dy=5 cream head peeking below cap (4px wide: x0+1..x0+4)
    c.px(x0 + 1, y0 + 5, cream[0])
    c.px(x0 + 2, y0 + 5, cream[4])
    c.px(x0 + 3, y0 + 5, cream[2])
    c.px(x0 + 4, y0 + 5, cream[0])

    # dy=6..7 pinched lathe-turned neck (4px wide)
    c.px(x0 + 1, y0 + 6, cream[0])
    c.px(x0 + 2, y0 + 6, cream[6])
    c.px(x0 + 3, y0 + 6, cream[3])
    c.px(x0 + 4, y0 + 6, cream[0])

    c.px(x0 + 1, y0 + 7, cream[0])
    c.px(x0 + 2, y0 + 7, cream[5])
    c.px(x0 + 3, y0 + 7, cream[3])
    c.px(x0 + 4, y0 + 7, cream[0])

    # dy=8..12 plump cream wooden skittle belly (6px wide: x0..x0+5)
    for dy in range(8, 13):
        c.px(x0, y0 + dy, cream[0])
        c.px(x0 + 1, y0 + dy, cream[6] if dy <= 10 else cream[5])
        c.px(x0 + 2, y0 + dy, cream[5] if dy <= 11 else cream[4])
        c.px(x0 + 3, y0 + dy, cream[4] if dy == 8 else cream[3])
        c.px(x0 + 4, y0 + dy, cream[2] if dy <= 10 else cream[1])
        c.px(x0 + 5, y0 + dy, cream[0])

    # dy=13..14 tapered lower base seated into tray (4px wide)
    c.px(x0 + 1, y0 + 13, cream[0])
    c.px(x0 + 2, y0 + 13, cream[4])
    c.px(x0 + 3, y0 + 13, cream[2])
    c.px(x0 + 4, y0 + 13, cream[0])

    c.hline(x0 + 1, x0 + 4, y0 + 14, cream[0])


def make_acorn_tip_skittles():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    dw = PAL["darkwood"]
    green = PAL["green"]

    # Contact shadow underneath triangular rootwood tray & front bowling ball
    c.hline(3, 28, 26, pave[0])
    c.hline(2, 29, 27, pave[0])
    c.hline(5, 26, 27, ink[0])
    c.hline(10, 21, 28, pave[0])
    c.hline(12, 19, 28, ink[0])
    c.hline(12, 19, 29, pave[0])

    # Triangular rootwood tray: back apex around (15..16, 9), wide front rail x=2..29, y=21..26
    # Outer triangular body fill
    c.poly([(15, 9), (16, 9), (29, 21), (29, 25), (2, 25), (2, 21)], fill=wood[3], outline=wood[0])

    # Top-left & top-right angled rootwood limbs
    for step in range(13):
        # Left root limb (bright top-left light)
        lx = 15 - step
        ly = 9 + step
        c.px(lx, ly, wood[0])
        c.px(lx + 1, ly, wood[5] if step % 3 != 0 else wood[6])
        c.px(lx + 2, ly, wood[4])
        c.px(lx + 3, ly, wood[2])

        # Right root limb (shaded side)
        rx = 16 + step
        ry = 9 + step
        c.px(rx, ry, wood[0])
        c.px(rx - 1, ry, wood[3])
        c.px(rx - 2, ry, wood[4] if step < 6 else wood[3])
        c.px(rx - 3, ry, wood[1])

    # Gnarled organic rootwood knots along outer angled sides
    c.px(8, 15, wood[0])
    c.px(9, 15, wood[6])
    c.px(4, 19, wood[0])
    c.px(5, 19, wood[5])
    c.px(23, 15, wood[0])
    c.px(22, 15, wood[3])
    c.px(27, 19, wood[0])
    c.px(26, 19, wood[2])

    # Recessed dark interior triangular floor bed
    c.poly([(15, 12), (16, 12), (25, 21), (6, 21)], fill=dw[2], outline=dw[0])
    c.hline(11, 20, 17, dw[3])
    c.hline(9, 22, 19, dw[3])
    c.hline(8, 23, 20, dw[1])

    # Skittle base contact shadows inside tray
    c.hline(13, 18, 16, dw[0])
    c.hline(6, 11, 20, dw[0])
    c.hline(20, 25, 20, dw[0])

    # Three cream wooden skittles with dark acorn-cap heads
    # Back-center skittle
    draw_acorn_skittle(c, 13, 1)
    # Front-left skittle
    draw_acorn_skittle(c, 6, 5)
    # Front-right skittle
    draw_acorn_skittle(c, 20, 5)

    # Front horizontal twisted rootwood rail (x=2..29, y=21..26) with center front notch (x=11..20)
    # Left front rootwood arm (x=2..11)
    c.rect(2, 21, 11, 25, wood[3])
    c.hline(3, 11, 21, wood[5])
    c.hline(4, 9, 21, wood[6])
    c.hline(3, 10, 22, wood[4])
    # Twisted root strands on front face
    c.hline(3, 10, 23, wood[2])
    c.hline(4, 9, 24, wood[3])
    c.hline(3, 10, 25, wood[1])
    c.hline(2, 11, 26, wood[0])
    c.vline(2, 21, 25, wood[0])
    # Organic root toe curl at left corner
    c.px(1, 24, wood[0])
    c.px(2, 24, wood[4])
    c.px(1, 25, wood[0])
    c.px(2, 25, wood[2])

    # Right front rootwood arm (x=20..29)
    c.rect(20, 21, 29, 25, wood[2])
    c.hline(20, 28, 21, wood[4])
    c.hline(21, 26, 21, wood[5])
    c.hline(21, 28, 22, wood[3])
    # Twisted root strands on right front face
    c.hline(21, 28, 23, wood[1])
    c.hline(22, 27, 24, wood[2])
    c.hline(21, 28, 25, wood[1])
    c.hline(20, 29, 26, wood[0])
    c.vline(29, 21, 25, wood[0])
    # Organic root toe curl at right corner
    c.px(30, 24, wood[0])
    c.px(29, 24, wood[3])
    c.px(30, 25, wood[0])
    c.px(29, 25, wood[1])

    # Carved front notch saddle cradling the ball (x=11..20, y=22..27)
    c.vline(11, 22, 25, wood[0])
    c.vline(20, 22, 25, wood[0])
    c.hline(11, 20, 25, dw[1])
    c.hline(11, 20, 26, wood[0])
    c.px(11, 21, wood[4])
    c.px(20, 21, wood[3])

    # Green bowling ball nestled in the front notch (8x8 sphere: x=12..19, y=20..27)
    ball_rows = [
        (20, 14, 17),
        (21, 13, 18),
        (22, 12, 19),
        (23, 12, 19),
        (24, 12, 19),
        (25, 12, 19),
        (26, 13, 18),
        (27, 14, 17),
    ]
    for by, bx0, bx1 in ball_rows:
        for bx in range(bx0, bx1 + 1):
            is_border = (
                by in (20, 27)
                or bx in (bx0, bx1)
                or (by in (21, 26) and bx in (bx0, bx1))
            )
            if is_border:
                c.px(bx, by, green[0])
            else:
                dist = math.hypot(bx - 14.2, by - 22.0)
                if dist < 1.1:
                    col = green[5]
                elif dist < 2.2:
                    col = green[4]
                elif dist < 3.4:
                    col = green[3]
                elif dist < 4.5:
                    col = green[2]
                else:
                    col = green[1]
                c.px(bx, by, col)

    # 3 classic bowling ball finger holes on upper-right sphere face
    c.px(16, 22, green[0])
    c.px(17, 23, green[0])
    c.px(15, 24, green[0])

    return c.img


def draw_pleated_bellows(c, x_left, y_top, y_bot, pleat_ridges, compressed=False):
    green = PAL["green"]
    fol = PAL["foliage"]
    # x_left..x_left+13 (width 14)
    for y in range(y_top, y_bot + 1):
        is_ridge = y in pleat_ridges
        is_crease = (y - 1) in pleat_ridges and y < y_bot
        inset = 0 if is_ridge else 1
        x0 = x_left + inset
        x1 = x_left + 13 - inset

        c.px(x0, y, green[0])
        c.px(x1, y, green[0])
        for x in range(x0 + 1, x1):
            rel = x - x_left
            # Slight chevron depth dip in middle
            center_dip = 1 if 5 <= rel <= 8 else 0
            if is_crease:
                col = fol[0] if center_dip else green[0]
            elif is_ridge:
                if compressed:
                    col = green[3] if rel < 6 else (green[2] if rel < 10 else green[1])
                else:
                    col = green[4] if rel < 6 else (green[3] if rel < 10 else green[2])
            else:
                if compressed:
                    col = green[2] if rel < 7 else green[1]
                else:
                    col = green[3] if rel < 5 else (green[2] if rel < 10 else green[1])
            c.px(x, y, col)


def draw_silver_leaf_board(c, x_left, y_top, depressed=False):
    steel = PAL["steel"]
    cw = PAL["coolwhite"]

    # Broad scalloped elf-leaf silhouette (14px max width: dx in 0..13)
    leaf_spans = [
        (6, 7),    # dy=0: curled stem petiole
        (5, 8),    # dy=1: stem base
        (3, 10),   # dy=2: upper leaf shoulder
        (1, 12),   # dy=3: lobe 1
        (2, 11),   # dy=4: scallop indent
        (0, 13),   # dy=5: broad lobe 2
        (0, 13),   # dy=6: broad lobe 2
        (1, 12),   # dy=7: scallop indent
        (0, 13),   # dy=8: broad lobe 3
        (1, 12),   # dy=9: lower taper
        (2, 11),   # dy=10: lower taper
        (3, 10),   # dy=11: tip taper
        (4, 9),    # dy=12: tip taper
        (5, 8),    # dy=13: pointed tip
        (6, 7),    # dy=14: apex
    ]

    # 1px forged silver rim thickness below front/side edges first
    for dy, (dx0, dx1) in enumerate(leaf_spans):
        if dy >= 5:
            y_rim = y_top + dy + 1
            for dx in range(dx0, dx1 + 1):
                col = steel[0] if (dx in (dx0, dx1) or dy >= 13) else steel[2]
                c.px(x_left + dx, y_rim, col)

    # Main silver leaf top surface
    mask = set()
    for dy, (dx0, dx1) in enumerate(leaf_spans):
        for dx in range(dx0, dx1 + 1):
            mask.add((dx, dy))

    for dy, (dx0, dx1) in enumerate(leaf_spans):
        y = y_top + dy
        for dx in range(dx0, dx1 + 1):
            x = x_left + dx
            is_edge = (
                dx == dx0
                or dx == dx1
                or (dx, dy - 1) not in mask
                or (dx, dy + 1) not in mask
            )
            if is_edge:
                if dy >= 9 and dx > 7:
                    c.px(x, y, steel[0])
                else:
                    c.px(x, y, steel[0])
            else:
                if depressed:
                    # Slightly deeper silver + cast shadow on inner-left edge next to raised board
                    if dx <= 2:
                        col = steel[3]
                    elif dx + dy < 11:
                        col = steel[5]
                    elif dx + dy < 16:
                        col = steel[4]
                    else:
                        col = steel[3]
                else:
                    # Bright direct top-left silver sheen
                    if dx + dy < 9:
                        col = cw[5]
                    elif dx + dy < 14:
                        col = steel[6]
                    elif dx + dy < 18:
                        col = steel[5]
                    else:
                        col = steel[4]
                c.px(x, y, col)

    # Engraved central midrib & branching lateral leaf veins
    for dy in range(1, 14):
        y = y_top + dy
        c.px(x_left + 6, y, steel[2] if depressed else steel[3])
        if 2 <= dy <= 12:
            c.px(x_left + 7, y, steel[6] if depressed else cw[5])

    # 3 pairs of diagonal lateral leaf veins
    vein_origins = [4, 7, 10]
    for idx, vy in enumerate(vein_origins):
        length = 3 if idx < 2 else 2
        for step in range(1, length + 1):
            # Left branching vein (angled up-left)
            lx = x_left + 6 - step
            ly = y_top + vy - (step // 2)
            if (6 - step, vy - (step // 2)) in mask and (6 - step - 1, vy - (step // 2)) in mask:
                c.px(lx, ly, steel[2] if depressed else steel[3])
                if ly + 1 - y_top < 14 and (6 - step, vy - (step // 2) + 1) in mask:
                    c.px(lx, ly + 1, steel[5] if depressed else cw[5])

            # Right branching vein (angled up-right)
            rx = x_left + 7 + step
            ry = y_top + vy - (step // 2)
            if (7 + step, vy - (step // 2)) in mask and (7 + step + 1, vy - (step // 2)) in mask:
                c.px(rx, ry, steel[2] if depressed else steel[3])
                if ry + 1 - y_top < 14 and (7 + step, vy - (step // 2) + 1) in mask:
                    c.px(rx, ry + 1, steel[5] if depressed else steel[6])


def make_silver_leaf_sleigh_bellows():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    gold = PAL["yellow"]

    # Soft opaque contact shadow under bellows base & projecting brass nozzle
    c.hline(3, 28, 25, pave[0])
    c.hline(3, 28, 26, pave[0])
    c.hline(5, 26, 26, ink[0])
    c.hline(12, 19, 27, ink[0])
    c.hline(12, 19, 28, pave[0])
    c.hline(13, 18, 29, pave[0])
    c.hline(13, 18, 30, pave[0])

    # Shared darkwood sleigh-bellows manifold base plate (x=3..28, y=23..25)
    c.rect(3, 23, 28, 25, wood[2])
    c.hline(3, 28, 23, wood[4])
    c.hline(3, 28, 25, wood[0])
    c.vline(3, 23, 25, wood[0])
    c.vline(28, 23, 25, wood[0])
    c.px(5, 24, gold[4])
    c.px(26, 24, gold[3])

    # Right side FIRST (depressed silver leaf footboard + compressed green leather bellows)
    draw_pleated_bellows(
        c, x_left=16, y_top=18, y_bot=23, pleat_ridges=(20, 22), compressed=True
    )
    draw_silver_leaf_board(c, x_left=16, y_top=6, depressed=True)

    # Left side SECOND (raised silver leaf footboard + tall expanded green leather bellows)
    draw_pleated_bellows(
        c, x_left=2, y_top=12, y_bot=23, pleat_ridges=(15, 18, 21), compressed=False
    )
    draw_silver_leaf_board(c, x_left=2, y_top=2, depressed=False)

    # Single central brass nozzle pointing forward (x=11..20 manifold -> x=13..18 tapered nozzle, y=21..30)
    # Y-manifold bridge joining left & right bellows chambers (y=21..22)
    c.hline(11, 20, 21, gold[0])
    c.px(12, 21, gold[4])
    c.px(13, 21, gold[5])
    c.px(14, 21, gold[3])
    c.px(17, 21, gold[3])
    c.px(18, 21, gold[2])
    c.px(19, 21, gold[1])

    c.px(11, 22, gold[0])
    c.px(12, 22, gold[4])
    c.px(13, 22, gold[5])
    c.px(14, 22, gold[4])
    c.px(15, 22, gold[3])
    c.px(16, 22, gold[3])
    c.px(17, 22, gold[2])
    c.px(18, 22, gold[2])
    c.px(19, 22, gold[1])
    c.px(20, 22, gold[0])

    # Raised decorative brass mounting collar ring (y=23..24, x=12..19)
    for y_col in (23, 24):
        c.px(12, y_col, gold[0])
        c.px(13, y_col, gold[5])
        c.px(14, y_col, gold[5] if y_col == 23 else gold[4])
        c.px(15, y_col, gold[4])
        c.px(16, y_col, gold[3])
        c.px(17, y_col, gold[2])
        c.px(18, y_col, gold[1])
        c.px(19, y_col, gold[0])

    # Tapered forward-projecting brass barrel (y=25..27, x=13..18)
    for y_bar in (25, 26, 27):
        c.px(13, y_bar, gold[0])
        c.px(14, y_bar, gold[5])
        c.px(15, y_bar, gold[4])
        c.px(16, y_bar, gold[3] if y_bar < 27 else gold[2])
        c.px(17, y_bar, gold[1])
        c.px(18, y_bar, gold[0])

    # Flared brass nozzle tip & foreshortened bore opening pointing forward (y=28..30)
    # y=28 flared bead
    c.px(13, 28, gold[0])
    c.px(14, 28, gold[5])
    c.px(15, 28, gold[4])
    c.px(16, 28, gold[3])
    c.px(17, 28, gold[2])
    c.px(18, 28, gold[0])

    # y=29 nozzle bore mouth
    c.px(13, 29, gold[0])
    c.px(14, 29, gold[4])
    c.px(15, 29, wood[0])
    c.px(16, 29, wood[0])
    c.px(17, 29, gold[2])
    c.px(18, 29, gold[0])

    # y=30 lower brass lip outline
    c.hline(14, 17, 30, gold[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elf-birch-sled-book-bin", (48, 32), make_birch_sled_book_bin()),
        ("fa-elf-acorn-tip-skittles", (32, 32), make_acorn_tip_skittles()),
        ("fa-elf-silver-leaf-sleigh-bellows", (32, 32), make_silver_leaf_sleigh_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()