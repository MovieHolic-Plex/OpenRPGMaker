import math
import os
from pathlib import Path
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


def hex_to_rgba(hex_str):
    s = hex_str.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def pget(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return TRANSPARENT

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(int(x0), int(x1) + 1):
            self.pset(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            self.pset(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.pset(x, y, color)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)

    def bline(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.pset(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.pset(x, y, color)

    def ellipse_fill(self, cx, cy, rx, ry, color):
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.pset(x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_snowbound_penny_farthing():
    c = PixelCanvas(48, 48)
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pv = PAL["pavement"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    rd = PAL["red"]
    wd = PAL["wood"]

    # 1. Ground contact shadow under snowbank
    for x in range(4, 45):
        t = (x - 24.0) / 21.0
        yb = int(round(43.5 - 2.2 * (t * t)))
        c.pset(x, yb + 1, pv[1])
        if 7 <= x <= 41:
            c.pset(x, yb + 2, pv[0])
            c.pset(x, yb + 1, pv[0])
            c.pset(x, yb + 3 if yb + 3 < 46 else yb + 2, pv[1])

    # 2. 3/4 Top-down snowbank (wide bright top plane y=16..33 + shaded front face y=33..43)
    top_y = {}
    ridge_y = {}
    bot_y = {}
    for x in range(3, 46):
        # High snowbank drift on right/back, cradling the leaning bicycle
        if x < 8:
            yt = 29 - int((x - 3) * 1.2)
        elif x < 22:
            yt = int(round(23.0 - 1.5 * math.sin((x - 8) / 14.0 * math.pi)))
        else:
            yt = int(round(22.5 - 6.5 * math.sin((x - 20) / 26.0 * math.pi * 0.88)))
        t = (x - 24.5) / 21.5
        yb = int(round(43.2 - 3.5 * (t ** 4) - (1.8 if x < 6 or x > 42 else 0.0)))
        yr = int(round(32.5 + 1.4 * math.sin(x * 0.28) - 2.0 * (t ** 4)))
        yr = max(yt + 3, min(yb - 2, yr))
        top_y[x] = yt
        ridge_y[x] = yr
        bot_y[x] = yb

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 3 or x == 45:
                c.pset(x, y, cw[0])
            elif y <= yr:
                # Top plane of snowbank (3/4 top surface)
                if y <= yt + 3 and x < 39:
                    c.pset(x, y, wh[6])
                elif (x + y * 2) % 11 == 0 and y > yt + 4:
                    c.pset(x, y, cw[4])
                else:
                    c.pset(x, y, cw[5] if x < 36 or y < yt + 6 else cw[4])
            else:
                # Front sculpted face of snowbank
                depth = (y - yr) / max(1.0, float(yb - yr))
                bias = (x - 24) * 0.012
                v = depth + bias
                if v < 0.34:
                    c.pset(x, y, cw[3])
                elif v < 0.72:
                    c.pset(x, y, cw[2])
                else:
                    c.pset(x, y, cw[1])

    # Outline steep steps on snowbank left/right profile
    for x in range(4, 45):
        for y in range(top_y[x], min(top_y[x - 1], top_y[x]) + 1):
            c.pset(x, y, cw[0])
        if top_y[x] < top_y[x - 1]:
            for y in range(top_y[x], top_y[x - 1]):
                c.pset(x, y, cw[0])
        if top_y[x] < top_y[x + 1]:
            for y in range(top_y[x], top_y[x + 1]):
                c.pset(x, y, cw[0])

    # Soft snowbank top-plane contour highlights & bicycle lean shadow cast onto snow
    c.ellipse_fill(20.5, 33.0, 9.5, 2.6, cw[3])
    c.ellipse_fill(21.0, 33.5, 7.2, 1.8, cw[2])
    c.ellipse_fill(38.5, 36.5, 5.2, 1.8, cw[2])
    c.bline(27, 29, 36, 35, cw[3])
    c.bline(28, 30, 36, 36, cw[2])
    for x in range(26, 41):
        c.pset(x, top_y[x] + 1, wh[6])
        c.pset(x, top_y[x] + 2, wh[6])

    # 3. Tiny rear wheel (center 38, 34, radius ~5.2) with 3/4 tread depth
    rcx, rcy = 38.0, 34.0
    # 3/4 back tire tread offset (+0.9, -0.8)
    for y in range(27, 41):
        for x in range(32, 45):
            d_back = math.hypot(x - (rcx + 0.9), y - (rcy - 0.8))
            if 3.2 <= d_back <= 5.3:
                if d_back >= 4.3:
                    c.pset(x, y, kr[0])
                else:
                    c.pset(x, y, kr[3] if (x - rcx) + (y - rcy) < 0 else kr[1])

    # Rear spokes
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(ang)
        c.bline(rcx, rcy, rcx + math.cos(rad) * 3.8, rcy + math.sin(rad) * 3.8, st[3])

    # Front plane of tiny rear rim
    for y in range(27, 41):
        for x in range(32, 45):
            d = math.hypot(x - rcx, y - rcy)
            if 3.3 <= d <= 5.35:
                if d >= 4.45 or d <= 3.85:
                    c.pset(x, y, kr[0])
                else:
                    c.pset(x, y, kr[3] if (x - rcx) + (y - rcy) < -1 else kr[2])
    c.pset(38, 34, st[5])
    c.pset(39, 34, st[1])

    # 4. Enormous dark front wheel (center 18, 26, radius ~12.3) with 3/4 tire tread depth
    fcx, fcy = 18.0, 26.0
    # Offset 3/4 top/back tread plane centered at (19.3, 24.8)
    for y in range(11, 40):
        for x in range(4, 34):
            db = math.hypot(x - 19.3, y - 24.8)
            if 9.5 <= db <= 12.35:
                if db >= 11.4 or db <= 10.1:
                    c.pset(x, y, kr[0])
                else:
                    lit = (x - 19.3) + (y - 24.8)
                    c.pset(x, y, kr[4] if lit < -3 else (kr[3] if lit < 4 else kr[1]))

    # Spokes of enormous front wheel (crisp H/V/45-deg + secondary spokes)
    for i, ang in enumerate(range(0, 360, 30)):
        rad = math.radians(ang)
        col = st[4] if ang in (180, 210, 240, 270, 300) else st[3]
        if i % 2 == 1:
            col = st[2] if col == st[3] else st[3]
        x1 = fcx + math.cos(rad) * 9.6
        y1 = fcy + math.sin(rad) * 9.6
        c.bline(fcx, fcy, x1, y1, col)

    # Back crank & pedal (behind fork)
    c.bline(19, 25, 21, 22, st[2])
    c.rect(20, 21, 22, 22, wd[1])
    c.pset(21, 21, wd[4])

    # Main dark front rim ring
    for y in range(12, 40):
        for x in range(4, 33):
            d = math.hypot(x - fcx, y - fcy)
            if 9.3 <= d <= 12.35:
                if d >= 11.35 or d <= 10.15:
                    c.pset(x, y, kr[0])
                else:
                    lit = (x - fcx) + (y - fcy)
                    if lit < -6:
                        c.pset(x, y, kr[4])
                    elif lit < 2:
                        c.pset(x, y, kr[3])
                    elif lit < 9:
                        c.pset(x, y, kr[2])
                    else:
                        c.pset(x, y, kr[1])

    # 5. Red Penny-Farthing Frame (3/4 twin fork + sweeping curved spine)
    # Far fork blade (3/4 depth)
    c.bline(20, 12, 19, 25, rd[0])
    c.bline(21, 12, 20, 25, rd[0])
    c.bline(20, 13, 19, 24, rd[2])

    # Sweeping curved red backbone spine from head (19,11) over wheel to rear hub (38,34)
    spine_pts = [
        (19, 11), (22, 11), (25, 12), (28, 14),
        (31, 16), (34, 20), (36, 25), (37, 29), (38, 33),
    ]
    dense_spine = []
    for i in range(len(spine_pts) - 1):
        x0, y0 = spine_pts[i]
        x1, y1 = spine_pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        for s in range(steps + 1):
            t = s / float(max(1, steps))
            dense_spine.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))

    # Pass 1: dark red[0] material outline around spine & rear fork
    for sx, sy in dense_spine:
        c.disc(sx, sy, 1.85, rd[0])
    c.bline(37, 29, 39, 33, rd[0])
    c.bline(38, 29, 40, 33, rd[0])
    # Mounting step peg on lower spine
    c.hline(34, 36, 30, st[0])
    c.hline(34, 35, 29, st[5])

    # Pass 2: shaded red tubular volume on spine
    for sx, sy in dense_spine:
        ix, iy = int(round(sx)), int(round(sy))
        c.pset(ix, iy, rd[3])
        c.pset(ix, iy + 1, rd[1])
        c.pset(ix - 1, iy, rd[3])
        c.pset(ix, iy - 1, rd[4])
    for x in range(20, 26):
        c.pset(x, 10, rd[0])
        c.pset(x, 11, rd[5] if x < 24 else rd[4])

    # Near front fork blade (head 19,11 down to front hub 18,26)
    for s in range(32):
        t = s / 31.0
        fx = 19.0 + (18.0 - 19.0) * t
        fy = 11.0 + (26.0 - 11.0) * t
        ix, iy = int(round(fx)), int(round(fy))
        c.pset(ix - 2, iy, rd[0])
        c.pset(ix - 1, iy, rd[4] if s < 18 else rd[3])
        c.pset(ix, iy, rd[3] if s < 20 else rd[2])
        c.pset(ix + 1, iy, rd[0])
    c.pset(18, 12, rd[5])
    c.pset(18, 13, rd[5])

    # Front wheel hub & foreground crank/pedal
    c.rect(17, 25, 19, 27, st[0])
    c.pset(18, 26, st[6])
    c.pset(17, 26, st[5])
    c.pset(18, 25, st[5])
    c.bline(18, 27, 16, 30, st[0])
    c.bline(17, 27, 16, 29, st[5])
    # Foreground 3/4 pedal
    c.rect(13, 29, 17, 31, wd[0])
    c.hline(14, 16, 30, wd[4])
    c.pset(14, 29, st[5])

    # 6. 3/4 Top-down Handlebars (far-right grip 23,6 -> stem 19,8 -> near-left grip 13,10)
    # Stem
    c.rect(18, 7, 20, 11, st[0])
    c.vline(19, 7, 10, st[6])
    # Mustache bar sweeping across in 3/4 perspective
    bar_pts = [(23, 6), (21, 7), (19, 8), (16, 9), (14, 10)]
    for i in range(len(bar_pts) - 1):
        x0, y0 = bar_pts[i]
        x1, y1 = bar_pts[i + 1]
        c.bline(x0, y0 - 1, x1, y1 - 1, st[0])
        c.bline(x0, y0 + 1, x1, y1 + 1, st[0])
        c.bline(x0, y0, x1, y1, st[6] if i >= 2 else st[5])
    # Far wooden grip
    c.rect(22, 5, 25, 7, wd[0])
    c.hline(23, 24, 6, wd[4])
    c.pset(23, 5, wd[5])
    # Near wooden grip
    c.rect(11, 9, 14, 11, wd[0])
    c.hline(12, 13, 10, wd[5])
    c.pset(12, 11, wd[2])

    # 7. Snow-capped Saddle perched on spine (x=23..32, y=9..15)
    # Seat spring under saddle
    c.pset(26, 14, st[0])
    c.pset(27, 14, st[3])
    c.pset(28, 14, st[0])
    # Brown leather saddle base
    c.rect(24, 12, 31, 13, wd[3])
    c.hline(24, 31, 14, wd[0])
    c.pset(23, 12, wd[0])
    c.pset(32, 12, wd[0])
    c.pset(25, 13, wd[4])
    c.pset(26, 13, wd[4])
    # Plump 3/4 snow cap blanketing top of saddle
    c.hline(25, 30, 8, cw[0])
    c.pset(24, 9, cw[0])
    c.pset(31, 9, cw[0])
    c.pset(23, 10, cw[0])
    c.pset(32, 10, cw[0])
    c.pset(23, 11, cw[0])
    c.pset(32, 11, cw[0])
    c.hline(25, 30, 9, wh[6])
    c.hline(24, 31, 10, wh[6])
    c.hline(24, 30, 11, cw[5])
    c.pset(31, 11, cw[3])
    # Snow overhang droplets letting brown leather peek below
    for sx in (24, 25, 28, 29, 30):
        c.pset(sx, 12, cw[3])
    c.pset(26, 12, cw[2])

    # 8. Foreground snowbank mounds burying the lower rims of both wheels
    # Front wheel snow furrow overlap (x=9..27, y=35..41)
    for x in range(9, 28):
        dx = (x - 18.0) / 9.5
        crest = int(round(36.4 - 1.3 * math.cos(dx * math.pi)))
        c.pset(x, crest, cw[0])
        c.pset(x, crest + 1, wh[6] if x < 22 else cw[5])
        c.pset(x, crest + 2, cw[5] if x < 20 else cw[4])
        c.pset(x, crest + 3, cw[3])
        if crest + 4 <= 41:
            c.pset(x, crest + 4, cw[2])

    # Rear wheel snow furrow overlap (x=33..43, y=37..41)
    for x in range(33, 44):
        crest = 37 if 35 <= x <= 41 else 38
        c.pset(x, crest, cw[0])
        c.pset(x, crest + 1, cw[5] if x < 39 else cw[4])
        c.pset(x, crest + 2, cw[3])
        if crest + 3 <= 41:
            c.pset(x, crest + 3, cw[2])

    # Small snow tuft resting against rear spine step
    c.pset(35, 28, cw[0])
    c.pset(35, 29, wh[6])
    c.pset(36, 29, cw[4])

    return c.img


def draw_ice_ribbon_skater():
    c = PixelCanvas(32, 48)
    cn = PAL["concrete"]
    pv = PAL["pavement"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    st = PAL["steel"]
    tl = PAL["tile"]

    # 1. Ground contact shadow under plinth (opaque dark pixels only)
    c.hline(6, 25, 45, pv[0])
    c.hline(8, 23, 46, pv[1])
    c.pset(5, 44, pv[1])
    c.pset(26, 44, pv[1])
    c.pset(5, 45, pv[1])
    c.pset(26, 45, pv[1])

    # 2. Solid Carved Plinth in 3/4 top-down view (top plane y=31..36, front face y=37..44)
    # Top plane (6px tall chamfered rectangle: x=6..25, y=31..36)
    c.hline(8, 23, 31, cn[0])
    c.pset(7, 32, cn[0])
    c.pset(24, 32, cn[0])
    for y in range(32, 37):
        xL = 7 if y == 32 else 6
        xR = 24 if y == 32 else 25
        c.pset(xL, y, cn[0])
        c.pset(xR, y, cn[0])
        for x in range(xL + 1, xR):
            if x + (y - 31) * 2 < 18:
                c.pset(x, y, cn[5])
            elif x < 21:
                c.pset(x, y, cn[4])
            else:
                c.pset(x, y, cn[3])
    # Top-left rim gleam & front bevel highlight of top plane
    c.hline(8, 17, 32, cn[6])
    c.hline(7, 17, 36, cn[6])
    c.hline(18, 24, 36, cn[5])

    # Front vertical face of plinth (y=37..44)
    for y in range(37, 42):
        c.pset(6, y, cn[0])
        c.pset(25, y, cn[0])
        for x in range(7, 25):
            if x < 11:
                c.pset(x, y, cn[3])
            elif x < 21:
                c.pset(x, y, cn[2])
            else:
                c.pset(x, y, cn[1])
    # Carved recessed front panel on plinth
    c.hline(9, 22, 38, cn[1])
    c.hline(9, 22, 40, cn[3])
    for x in range(9, 23):
        c.pset(x, 39, cn[1] if x > 18 else cn[2])
    c.pset(9, 39, cn[1])

    # Plinth wider base molding foot (x=5..26, y=42..44)
    c.pset(5, 42, cn[0])
    c.pset(26, 42, cn[0])
    c.hline(6, 16, 42, cn[5])
    c.hline(17, 25, 42, cn[3])
    c.pset(5, 43, cn[0])
    c.pset(26, 43, cn[0])
    for x in range(6, 26):
        c.pset(x, 43, cn[3] if x < 12 else (cn[2] if x < 20 else cn[1]))
    c.hline(5, 26, 44, cn[0])

    # Cool blue cast shadow + crystalline ice anchor on plinth top plane
    c.ellipse_fill(14.5, 34.5, 5.5, 1.5, tl[2])
    c.hline(10, 17, 35, gl[5])
    c.hline(11, 15, 34, cw[4])

    # 3. Single Balancing Blade & Standing Blue-Ice Leg
    # Single steel/ice skate blade at (x=10..16, y=34..35)
    c.hline(10, 16, 35, st[6])
    c.pset(9, 34, st[6])   # upturned toe pick
    c.pset(10, 34, st[0])
    c.pset(16, 35, st[5])
    c.hline(10, 16, 36, st[0])
    c.pset(12, 34, st[5])  # front stanchion
    c.pset(14, 34, st[4])  # rear stanchion
    c.pset(13, 34, tl[1])  # gap under boot arch

    # Standing skate boot & sculpted vertical leg (y=25..33)
    # Boot (y=31..33)
    c.rect(11, 31, 15, 33, bl[0])
    c.pset(10, 33, bl[0])
    c.pset(11, 33, gl[6])
    c.pset(12, 33, bl[5])
    c.pset(13, 33, bl[4])
    c.pset(14, 33, bl[2])
    c.pset(12, 32, gl[6])
    c.pset(13, 32, bl[4])
    c.pset(14, 32, bl[2])
    # Standing calf/knee rising into skirt center (y=25..31)
    for y in range(25, 32):
        c.pset(11, y, bl[0])
        c.pset(12, y, gl[6] if y < 29 else bl[5])
        c.pset(13, y, bl[4])
        c.pset(14, y, bl[2])
        c.pset(15, y, bl[0])

    # 4. Extended Leg Behind + Angled Rear Skate Blade (x=18..30, y=14..22)
    leg_pts = [(17, 21), (20, 20), (23, 19), (26, 18)]
    for i in range(len(leg_pts) - 1):
        x0, y0 = leg_pts[i]
        x1, y1 = leg_pts[i + 1]
        steps = 12
        for s in range(steps + 1):
            t = s / float(steps)
            lx = int(round(x0 + (x1 - x0) * t))
            ly = int(round(y0 + (y1 - y0) * t))
            c.pset(lx, ly - 2, bl[0])
            c.pset(lx, ly - 1, gl[6] if lx < 24 else bl[5])
            c.pset(lx, ly, bl[4])
            c.pset(lx, ly + 1, bl[2])
            c.pset(lx, ly + 2, bl[0])

    # Extended rear skate boot (x=25..28, y=15..19)
    c.rect(25, 16, 28, 19, bl[0])
    c.pset(26, 15, bl[0])
    c.pset(27, 15, bl[0])
    c.pset(26, 16, gl[6])
    c.pset(27, 16, bl[5])
    c.pset(26, 17, bl[4])
    c.pset(27, 17, bl[3])
    c.pset(26, 18, bl[2])
    c.pset(27, 18, bl[2])
    # Extended rear steel skate blade along sole (x=28..30, y=14..19)
    c.pset(29, 14, st[0])
    c.pset(29, 15, st[6])
    c.pset(29, 16, st[6])
    c.pset(29, 17, st[5])
    c.pset(29, 18, st[5])
    c.pset(28, 19, st[6])
    c.pset(30, 15, st[0])
    c.pset(30, 16, st[0])
    c.pset(30, 17, st[0])
    c.pset(30, 18, st[0])
    c.pset(29, 19, st[0])

    # 5. Broad Skirt Flaring Sideways (x=2..22, y=17..26 in 3/4 top-down bell flare)
    # Waist origin: x=10..15, y=17; flares wide out to x=2..22
    for x in range(2, 23):
        dx = (x - 12.2) / 10.2
        # Upper back/side contour of 3/4 skirt disc
        y_top = int(round(17.5 + 2.8 * (dx * dx)))
        # Wavy scalloped front hem (4 dramatic flare pleats)
        wave = 0.9 * math.sin((x - 2) * 0.95)
        y_bot = int(round(24.6 - 1.8 * (dx * dx) + wave))
        y_top = max(17, y_top)
        y_bot = max(y_top + 2, min(26, y_bot))
        y_rim = y_bot - 2  # boundary between broad 3/4 top surface and front hem folds

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 2 or x == 22:
                c.pset(x, y, bl[0])
            elif y <= y_rim:
                # Broad 3/4 top plane of flaring skirt
                pleat = (x + y) % 4
                if x < 9:
                    c.pset(x, y, cw[5] if pleat == 0 else (gl[6] if pleat < 3 else bl[5]))
                elif x < 15:
                    c.pset(x, y, gl[6] if pleat == 0 else (bl[5] if pleat < 3 else bl[4]))
                else:
                    c.pset(x, y, bl[4] if pleat < 2 else bl[3])
            else:
                # Front ruffle thickness & shaded underside folds
                if y == y_rim + 1 and ((x - 2) % 3 != 0):
                    c.pset(x, y, gl[5] if x < 13 else bl[3])
                else:
                    c.pset(x, y, bl[2] if x < 14 else bl[1])

    # Seal any diagonal outline steps along skirt perimeter
    for x in range(3, 22):
        for y in range(17, 26):
            if c.pget(x, y) != TRANSPARENT and c.pget(x, y) != bl[0]:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if c.pget(nx, ny) == TRANSPARENT:
                        c.pset(x, y, bl[0])
                        break

    # Radiating icy specular pleat lines on top plane of skirt
    c.bline(10, 18, 5, 21, cw[5])
    c.bline(12, 18, 9, 22, cw[5])
    c.bline(13, 18, 15, 22, gl[6])
    c.bline(14, 18, 19, 21, bl[5])

    # 6. Flowing Carved Blue-Ice Ribbon Arc (behind right shoulder, y=3..12, x=16..26)
    ribbon_pts = [(15, 13), (19, 12), (23, 10), (25, 7), (23, 4), (19, 3), (17, 4)]
    for i in range(len(ribbon_pts) - 1):
        x0, y0 = ribbon_pts[i]
        x1, y1 = ribbon_pts[i + 1]
        c.bline(x0, y0 - 1, x1, y1 - 1, gl[1])
        c.bline(x0, y0 + 1, x1, y1 + 1, gl[1])
        c.bline(x0 - 1, y0, x1 - 1, y1, gl[1])
        c.bline(x0 + 1, y0, x1 + 1, y1, gl[1])
    for i in range(len(ribbon_pts) - 1):
        x0, y0 = ribbon_pts[i]
        x1, y1 = ribbon_pts[i + 1]
        c.bline(x0, y0, x1, y1, cw[5] if i >= 3 else gl[6])
    c.pset(24, 6, gl[5])
    c.pset(22, 9, gl[5])

    # 7. Sculpted Blue-Ice Torso & Poised Skater Arms
    # Torso (x=10..15, y=10..17)
    for y in range(10, 18):
        xL = 9 if y <= 13 else 10
        xR = 15 if y <= 14 else 14
        c.pset(xL, y, bl[0])
        c.pset(xR, y, bl[0])
        for x in range(xL + 1, xR):
            if x <= xL + 1:
                c.pset(x, y, cw[5] if y <= 12 else gl[6])
            elif x == xL + 2:
                c.pset(x, y, bl[4])
            else:
                c.pset(x, y, bl[2])

    # Left arm poised gracefully forward-left (x=3..9, y=9..12)
    arm_l = [(9, 11), (7, 11), (5, 10), (3, 9)]
    for i in range(len(arm_l) - 1):
        x0, y0 = arm_l[i]
        x1, y1 = arm_l[i + 1]
        c.bline(x0, y0 - 1, x1, y1 - 1, bl[0])
        c.bline(x0, y0 + 1, x1, y1 + 1, bl[0])
        c.bline(x0, y0, x1, y1, gl[6])
    c.pset(2, 9, bl[0])
    c.pset(3, 8, bl[0])
    c.pset(3, 9, cw[5])

    # Right arm extending back-right (x=15..22, y=8..11)
    arm_r = [(15, 11), (18, 10), (21, 8)]
    for i in range(len(arm_r) - 1):
        x0, y0 = arm_r[i]
        x1, y1 = arm_r[i + 1]
        c.bline(x0, y0 - 1, x1, y1 - 1, bl[0])
        c.bline(x0, y0 + 1, x1, y1 + 1, bl[0])
        c.bline(x0, y0, x1, y1, bl[5])
    c.pset(22, 8, bl[0])
    c.pset(21, 7, bl[0])

    # 8. 3/4 Top-down Carved Ice Head & Hair Bun (x=9..16, y=3..10)
    # Skater hair bun at top-right of crown (14..16, 3..5)
    c.rect(13, 3, 16, 5, bl[0])
    c.pset(14, 3, bl[0])
    c.pset(14, 4, gl[6])
    c.pset(15, 4, bl[4])
    # Head oval (x=9..14, y=3..9)
    c.hline(10, 13, 3, bl[0])
    for y in range(4, 9):
        c.pset(9, y, bl[0])
        c.pset(14, y, bl[0])
        for x in range(10, 14):
            if y <= 5:
                # 3/4 top crown of head
                c.pset(x, y, cw[5] if x <= 12 else gl[6])
            elif y <= 7:
                c.pset(x, y, gl[6] if x == 10 else (bl[4] if x <= 12 else bl[3]))
            else:
                c.pset(x, y, bl[4] if x <= 11 else bl[2])
    c.hline(10, 13, 9, bl[0])
    # Neck transition
    c.pset(11, 9, gl[6])
    c.pset(12, 9, bl[3])

    return c.img


def draw_mitten_bread_bin():
    c = PixelCanvas(32, 32)
    rd = PAL["red"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    pv = PAL["pavement"]

    # 1. Ground contact shadow under mitten, sideways thumb, and pulled-out drawer
    c.hline(3, 21, 22, pv[0])
    c.hline(4, 20, 23, pv[1])
    c.hline(22, 28, 17, pv[0])
    c.hline(23, 29, 18, pv[1])
    c.hline(6, 19, 29, pv[0])
    c.hline(7, 18, 30, pv[1])
    c.pset(5, 29, pv[1])
    c.pset(20, 29, pv[1])

    # 2. Sideways-Jutting Red Mitten Thumb (x=21..30, y=7..16)
    # Distinct V-notch kept transparent at x=22..26, y=2..7 so thumb juts unmistakably sideways!
    for y in range(7, 17):
        if y == 7:
            xL, xR = 25, 28
        elif y == 8:
            xL, xR = 24, 29
        elif y == 9:
            xL, xR = 23, 30
        elif y <= 14:
            xL, xR = 21, 30
        elif y == 15:
            xL, xR = 21, 29
        else:
            xL, xR = 21, 28

        for x in range(xL, xR + 1):
            is_border = (
                x == xR
                or y == 7
                or y == 16
                or (y == 8 and (x == 24 or x == 29))
                or (y == 9 and (x == 23 or x == 30))
                or (y == 10 and x <= 22)
                or (y == 15 and x == 29)
            )
            if is_border:
                c.pset(x, y, rd[0])
            elif y <= 12:
                # 3/4 top plane of jutting thumb
                if y <= 9 and 25 <= x <= 27:
                    c.pset(x, y, rd[5])
                elif y <= 11 and x <= 28:
                    c.pset(x, y, rd[4])
                else:
                    c.pset(x, y, rd[3])
            else:
                # Shaded front/bottom wall of thumb
                c.pset(x, y, rd[2] if y == 13 and x < 27 else rd[1])

    # Crease fold where thumb meets mitten palm
    c.vline(21, 11, 14, rd[1])
    c.pset(22, 10, rd[0])

    # 3. Main Red Mitten Dome Body (x=3..21, y=2..15)
    for y in range(2, 16):
        if y == 2:
            xL, xR = 8, 16
        elif y == 3:
            xL, xR = 6, 18
        elif y == 4:
            xL, xR = 5, 19
        elif y == 5:
            xL, xR = 4, 20
        else:
            xL, xR = 3, 21

        for x in range(xL, xR + 1):
            on_edge = (
                x == xL
                or (x == xR and y <= 10)
                or (x == xR and y >= 15)
                or y == 2
            )
            if on_edge:
                c.pset(x, y, rd[0])
            else:
                # Convex 3/4 top plane of red mitten body lit from top-left
                d_hi = math.hypot((x - 9.0) / 1.3, y - 5.5)
                if d_hi <= 2.3:
                    c.pset(x, y, rd[5])
                elif d_hi <= 6.2 and x <= 17 and y <= 11:
                    c.pset(x, y, rd[4])
                elif x <= 18 and y <= 13:
                    c.pset(x, y, rd[3])
                else:
                    c.pset(x, y, rd[2])

    # Seal rounded shoulder steps on main mitten dome outline
    for x, y in ((6, 3), (7, 3), (17, 3), (18, 3), (5, 4), (19, 4), (4, 5), (20, 5)):
        c.pset(x, y, rd[0])

    # Decorative stitched knit-seam detail along mitten back
    for y in (5, 7, 9, 11):
        c.pset(12, y, rd[2])
        c.pset(11, y, rd[5] if y <= 7 else rd[4])

    # 4. Cuff-Forward Ribbed Mitten Collar at Front (x=2..22, y=13..22)
    # Seam groove behind cuff
    c.hline(3, 21, 13, rd[1])
    c.pset(3, 13, rd[0])
    c.pset(21, 13, rd[0])

    # Chunky 3/4 top plane of ribbed cuff (x=2..22, y=14..16)
    for y in range(14, 17):
        c.pset(2, y, rd[0])
        c.pset(22, y, rd[0])
        for x in range(3, 22):
            rib = (x % 3 == 0)
            if y == 15:
                # Cozy cream winter cuff stripe broken by rib grooves
                c.pset(x, y, cr[3] if rib else (cr[6] if x < 13 else cr[5]))
            elif y == 14:
                c.pset(x, y, rd[2] if rib else (rd[5] if x < 10 else rd[4]))
            else:
                c.pset(x, y, rd[2] if rib else rd[3])

    # Front vertical cuff pillars framing the drawer opening (y=17..22)
    for y in range(17, 22):
        # Left cuff pillar (x=2..5)
        c.pset(2, y, rd[0])
        c.pset(3, y, rd[3] if y < 19 else rd[2])
        c.pset(4, y, rd[2] if y < 20 else rd[1])
        c.pset(5, y, rd[0])
        # Right cuff pillar (x=19..22)
        c.pset(19, y, rd[0])
        c.pset(20, y, rd[2] if y == 17 else rd[1])
        c.pset(21, y, rd[1])
        c.pset(22, y, rd[0])
    c.hline(2, 5, 22, rd[0])
    c.hline(19, 22, 22, rd[0])
    # Top overhang lip of cuff drawer slot
    c.hline(5, 19, 17, rd[0])

    # 5. Half-Open Wooden Drawer Sliding Forward Out of Cuff (x=5..19, y=18..28)
    # Dark interior drawer box cavity
    c.rect(7, 18, 17, 23, wd[0])
    c.rect(7, 19, 17, 23, wd[1])

    # Left & right 3/4 wooden drawer side rails (y=18..23)
    for y in range(18, 24):
        c.pset(5, y, cd[0])
        c.pset(6, y, cd[5] if y < 22 else cd[4])   # lit top edge of left side rail
        c.pset(18, y, cd[4] if y < 22 else cd[3])  # top edge of right side rail
        c.pset(19, y, cd[0])

    # 6. One Golden Loaf Sitting Inside the Half-Open Drawer (x=7..17, y=18..23)
    for y in range(18, 24):
        xL = 8 if y == 18 else 7
        xR = 16 if y == 18 else 17
        for x in range(xL, xR + 1):
            is_edge = (
                (y == 18 and (x == 8 or x == 16))
                or (y == 18)
                or (x == 7 and y <= 20)
                or (x == 17 and y <= 20)
            )
            if is_edge:
                c.pset(x, y, or_[0] if y == 18 else or_[1])
            elif y <= 21:
                # Plump golden baked top crust
                if x <= 12 and y <= 20:
                    c.pset(x, y, or_[5] if (x + y) <= 29 else or_[4])
                elif x <= 15:
                    c.pset(x, y, or_[4])
                else:
                    c.pset(x, y, or_[3])
            else:
                # Lower front curve of loaf tucked behind drawer front board
                c.pset(x, y, or_[3] if x <= 11 else (or_[2] if x <= 15 else or_[1]))

    # Two diagonal golden-cream baker's score slashes on top of the loaf
    c.pset(9, 20, yl[5])
    c.pset(10, 19, cr[6])
    c.pset(11, 19, or_[2])
    c.pset(13, 21, yl[5])
    c.pset(14, 20, cr[5])
    c.pset(15, 20, or_[2])

    # 7. Front Wooden Drawer Face & Knob (x=5..19, y=24..28)
    # Top thickness edge of front wooden board (y=24)
    c.pset(5, 24, cd[0])
    c.pset(19, 24, cd[0])
    c.hline(6, 13, 24, cd[6])
    c.hline(14, 18, 24, cd[5])

    # Front vertical wood grain face (y=25..27)
    for y in range(25, 28):
        c.pset(5, y, cd[0])
        c.pset(19, y, cd[0])
        for x in range(6, 19):
            if y == 25:
                c.pset(x, y, cd[4] if x < 14 else cd[3])
            elif y == 26:
                c.pset(x, y, cd[3] if (x < 15 and x != 9) else cd[2])
            else:
                c.pset(x, y, cd[2] if x < 12 else cd[1])
    c.hline(5, 19, 28, cd[0])

    # Centered round wooden/brass drawer pull knob at (x=11..13, y=26..27)
    c.pset(11, 26, yl[5])
    c.pset(12, 26, yl[3])
    c.pset(11, 27, yl[2])
    c.pset(12, 27, yl[1])
    c.pset(13, 26, cd[1])
    c.pset(13, 27, wd[0])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-penny-farthing", 48, 48, draw_snowbound_penny_farthing()),
        ("fa-ice-ribbon-skater", 32, 48, draw_ice_ribbon_skater()),
        ("fa-mitten-bread-bin", 32, 32, draw_mitten_bread_bin()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()