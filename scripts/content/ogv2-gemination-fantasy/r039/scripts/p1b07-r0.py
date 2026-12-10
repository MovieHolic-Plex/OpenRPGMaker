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
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, col)

    def line(self, x0, y0, x1, y1, col):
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


def is_border_pixel(region, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in region:
            return True
    return False


def draw_peapod_croquet_caddy():
    c = PixelCanvas(32, 32)
    fol = PAL["foliage"]
    grn = PAL["green"]
    mos = PAL["moss"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    stw = PAL["straw"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Opaque contact shadow under block feet and pod belly
    c.hline(5, 12, 29, asp[1])
    c.hline(6, 11, 29, ink[0])
    c.hline(6, 11, 30, asp[1])
    c.hline(10, 21, 28, asp[1])
    c.hline(12, 19, 28, ink[0])
    c.hline(11, 20, 29, asp[1])
    c.hline(19, 26, 29, asp[1])
    c.hline(20, 25, 29, ink[0])
    c.hline(20, 25, 30, asp[1])

    # 2. Wooden block feet (3/4 front + right depth side)
    for fx in (6, 20):
        c.rect(fx, 25, fx + 5, 29, wod[0])
        # Front face (3px wide)
        c.set(fx + 1, 26, ced[5])
        c.set(fx + 2, 26, ced[4])
        c.set(fx + 3, 26, ced[3])
        c.set(fx + 1, 27, ced[4])
        c.set(fx + 2, 27, ced[3])
        c.set(fx + 3, 27, ced[2])
        c.set(fx + 1, 28, ced[3])
        c.set(fx + 2, 28, ced[2])
        c.set(fx + 3, 28, ced[2])
        # Right depth face (1px wide)
        c.set(fx + 4, 26, ced[2])
        c.set(fx + 4, 27, ced[1])
        c.set(fx + 4, 28, wod[2])

    # 3. Pea pod back wall & 3/4 split hollow interior
    pod_span = {
        2: (13, 15),
        3: (13, 18),
        4: (14, 20),
        5: (14, 22),
        6: (15, 24),
        7: (15, 25),
        8: (15, 26),
        9: (15, 26),
        10: (15, 27),
        11: (15, 27),
        12: (15, 27),
        13: (15, 27),
        14: (15, 27),
        15: (15, 27),
        16: (15, 27),
        17: (15, 27),
        18: (15, 27),
        19: (15, 27),
        20: (15, 27),
        21: (15, 27),
        22: (15, 26),
        23: (15, 26),
        24: (15, 25),
        25: (15, 24),
        26: (14, 22),
        27: (14, 20),
        28: (13, 18),
        29: (13, 15),
    }

    # Left stem curl and right calyx point
    c.set(1, 12, fol[0])
    c.set(2, 12, fol[0])
    c.set(1, 13, fol[0])
    c.set(2, 13, fol[5])
    c.set(2, 14, fol[4])
    c.set(30, 13, fol[0])
    c.set(29, 14, fol[3])

    for x, (yt, yb) in pod_span.items():
        c.vline(x, yt, yb, fol[3])
        c.set(x, yt, fol[0])
        c.set(x, yb, fol[0])
        if x in (2, 29):
            c.vline(x, yt, yb, fol[0])
            if x == 2:
                c.set(2, 14, fol[5])
            else:
                c.set(29, 14, fol[3])
            continue

        # Back upper lip of the split pod
        if x <= 13:
            rim_col = fol[6]
        elif x <= 22:
            rim_col = fol[5]
        else:
            rim_col = fol[4]
        c.set(x, yt + 1, rim_col)

        # Open split interior cradle (x = 5..26)
        if 5 <= x <= 26:
            c.set(x, yt + 2, fol[3])
            for y in range(yt + 3, min(yb, 23)):
                if y == yt + 3:
                    c.set(x, y, mos[1])
                elif y == yt + 4:
                    c.set(x, y, mos[2])
                elif y <= 20:
                    c.set(x, y, mos[3])
                else:
                    c.set(x, y, mos[4])

    # 4. Three T-headed twig mallets standing inside the open pod
    def draw_twig_mallet(hx, hy, shaft_top_x, shaft_bot_x, knot_side=0):
        # Shaft descending into the split pod hollow
        y_start = hy + 5
        y_end = 20
        for y in range(y_start, y_end + 1):
            t = (y - y_start) / max(1, (y_end - y_start))
            sx = int(round(shaft_top_x + (shaft_bot_x - shaft_top_x) * t))
            c.set(sx, y, wod[0])
            c.set(sx + 1, y, wod[5] if y < 17 else wod[4])
            c.set(sx + 2, y, wod[3] if y < 17 else wod[2])
            c.set(sx + 3, y, wod[0])
            if knot_side == -1 and y == y_start + 4:
                c.set(sx - 1, y, wod[0])
                c.set(sx, y, wod[4])
            elif knot_side == 1 and y == y_start + 3:
                c.set(sx + 4, y, wod[0])
                c.set(sx + 3, y, wod[3])

        # T-head (9px wide x 6px tall, 3/4 top cylinder + cut end-grain + lashing)
        c.hline(hx + 1, hx + 7, hy, wod[0])
        c.hline(hx + 1, hx + 7, hy + 5, wod[0])
        for dy in range(1, 5):
            c.set(hx, hy + dy, wod[0])
            c.set(hx + 8, hy + dy, wod[0])

        # Row hy+1: visible 3/4 top plane of cylinder
        c.set(hx + 1, hy + 1, ced[6])
        c.set(hx + 2, hy + 1, ced[5])
        c.set(hx + 3, hy + 1, wod[5])
        c.set(hx + 4, hy + 1, stw[5])
        c.set(hx + 5, hy + 1, stw[4])
        c.set(hx + 6, hy + 1, wod[6])
        c.set(hx + 7, hy + 1, wod[5])

        # Row hy+2: circular wood end-grain + bark + vine lashing
        c.set(hx + 1, hy + 2, ced[6])
        c.set(hx + 2, hy + 2, ced[5])
        c.set(hx + 3, hy + 2, wod[2])
        c.set(hx + 4, hy + 2, stw[4])
        c.set(hx + 5, hy + 2, ced[4])
        c.set(hx + 6, hy + 2, wod[5])
        c.set(hx + 7, hy + 2, wod[4])

        # Row hy+3: lower front face
        c.set(hx + 1, hy + 3, ced[4])
        c.set(hx + 2, hy + 3, ced[3])
        c.set(hx + 3, hy + 3, wod[1])
        c.set(hx + 4, hy + 3, ced[3])
        c.set(hx + 5, hy + 3, stw[3])
        c.set(hx + 6, hy + 3, wod[3])
        c.set(hx + 7, hy + 3, wod[2])

        # Row hy+4: cylinder underside shade
        c.set(hx + 1, hy + 4, wod[2])
        c.set(hx + 2, hy + 4, wod[1])
        c.set(hx + 3, hy + 4, wod[1])
        c.set(hx + 4, hy + 4, wod[3])
        c.set(hx + 5, hy + 4, wod[2])
        c.set(hx + 6, hy + 4, wod[1])
        c.set(hx + 7, hy + 4, wod[1])

        # Join shaft seamlessly into bottom of T-head
        c.set(shaft_top_x + 1, hy + 5, wod[4])
        c.set(shaft_top_x + 2, hy + 5, wod[2])

    draw_twig_mallet(2, 3, 5, 6, knot_side=-1)
    draw_twig_mallet(12, 1, 14, 14, knot_side=0)
    draw_twig_mallet(22, 4, 24, 22, knot_side=1)

    # 5. Two plump round peas nestled into the open front split
    def draw_pea(cx, cy):
        row_widths = {
            -3: 1,
            -2: 2,
            -1: 3,
            0: 3,
            1: 3,
            2: 2,
            3: 1,
        }
        pea_pts = set()
        for dy, hw in row_widths.items():
            for dx in range(-hw, hw + 1):
                pea_pts.add((cx + dx, cy + dy))
        for px, py in pea_pts:
            if is_border_pixel(pea_pts, px, py):
                c.set(px, py, fol[0])
            else:
                dx = px - cx
                dy = py - cy
                if dx == -1 and dy == -1:
                    c.set(px, py, grn[5])
                elif (dx, dy) in ((0, -1), (-1, 0), (-1, -2), (0, -2)):
                    c.set(px, py, fol[6])
                elif dx + dy <= 0:
                    c.set(px, py, fol[5])
                elif dx + dy == 1:
                    c.set(px, py, fol[4])
                else:
                    c.set(px, py, fol[3])

    draw_pea(12, 20)
    draw_pea(19, 20)

    # 6. Front split lower lip & curved pod belly cradling the peas
    front_lip_y = {
        3: 15,
        4: 16,
        5: 17,
        6: 19,
        7: 20,
        8: 21,
        9: 22,
        10: 23,
        11: 23,
        12: 23,
        13: 23,
        14: 23,
        15: 22,
        16: 22,
        17: 23,
        18: 23,
        19: 23,
        20: 23,
        21: 23,
        22: 22,
        23: 21,
        24: 20,
        25: 19,
        26: 17,
        27: 16,
        28: 15,
    }

    for x, y_lip in front_lip_y.items():
        _, yb = pod_span[x]
        for y in range(y_lip, yb + 1):
            if y == yb:
                c.set(x, y, fol[0])
            elif y == y_lip:
                # Fleshy split front lip highlight
                if x <= 14:
                    c.set(x, y, fol[6] if 7 <= x <= 12 else fol[5])
                elif x <= 22:
                    c.set(x, y, fol[5])
                else:
                    c.set(x, y, fol[4])
            elif y == yb - 1:
                c.set(x, y, fol[1] if x >= 16 else fol[2])
            elif y == y_lip + 1:
                c.set(x, y, fol[4] if x <= 19 else fol[3])
            else:
                c.set(x, y, fol[3] if x <= 17 else fol[2])

    # Crisp end outlines where pod tapers up
    for x in (3, 4, 27, 28):
        yt, yb = pod_span[x]
        c.set(x, yt, fol[0])
        c.set(x, yb, fol[0])

    return c.img


def draw_bluebell_dancers_statue():
    c = PixelCanvas(32, 48)
    cha = PAL["cha"]
    stn = PAL["stone"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round stone plinth
    c.hline(7, 24, 45, ink[0])
    c.set(5, 45, pav[0])
    c.set(6, 45, pav[0])
    c.set(25, 45, pav[0])
    c.set(26, 45, pav[0])
    c.hline(8, 23, 46, pav[0])
    c.hline(10, 21, 46, ink[0])

    # 2. Round stone plinth (3/4 top-down view with clear elliptical top plane)
    # Stepped circular base ring (y = 42..45)
    base_spans = {
        42: (7, 24),
        43: (6, 25),
        44: (6, 25),
        45: (9, 22),
    }
    base_pts = set()
    for y, (x1, x2) in base_spans.items():
        for x in range(x1, x2 + 1):
            base_pts.add((x, y))
    for px, py in base_pts:
        if is_border_pixel(base_pts, px, py):
            c.set(px, py, stn[0])
        else:
            if px <= 8:
                c.set(px, py, stn[3])
            elif px <= 12:
                c.set(px, py, stn[5])
            elif px <= 16:
                c.set(px, py, stn[4])
            elif px <= 20:
                c.set(px, py, stn[2])
            else:
                c.set(px, py, stn[1])

    # Cylindrical column drum with carved vertical flutes (y = 38..43)
    for y in range(38, 44):
        x1, x2 = (8, 23) if y == 43 else (7, 24)
        for x in range(x1, x2 + 1):
            if x in (7, 24) or (y == 43 and x in (8, 23)):
                c.set(x, y, stn[0])
            elif y == 43:
                c.set(x, y, stn[1])
            elif x in (11, 16, 20):
                # Subtle carved vertical fluting
                c.set(x, y, stn[3] if x == 11 else (stn[2] if x == 16 else stn[1]))
            elif x <= 10:
                c.set(x, y, stn[5] if x >= 9 else stn[4])
            elif x <= 15:
                c.set(x, y, stn[4])
            elif x <= 19:
                c.set(x, y, stn[3])
            else:
                c.set(x, y, stn[2] if x == 21 else stn[1])

    # Molded upper rim & 3/4 elliptical top surface (y = 33..39)
    top_spans = {
        33: (11, 20),
        34: (8, 23),
        35: (7, 24),
        36: (6, 25),
        37: (6, 25),
        38: (8, 23),
        39: (11, 20),
    }
    top_pts = set()
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            top_pts.add((x, y))

    for px, py in top_pts:
        if is_border_pixel(top_pts, px, py):
            c.set(px, py, stn[0])
        elif py == 38 or (py == 37 and px in (7, 24)):
            # Front molded lip thickness
            if px <= 12:
                c.set(px, py, stn[5])
            elif px <= 18:
                c.set(px, py, stn[3])
            else:
                c.set(px, py, stn[2])
        else:
            # Flat elliptical top plane lit from top-left
            if 15 <= px <= 22 and 35 <= py <= 37:
                # Cast shadow from bronze statue across plinth top
                c.set(px, py, stn[3] if px <= 18 else stn[2])
            elif px + py <= 49:
                c.set(px, py, stn[6])
            elif px <= 18:
                c.set(px, py, stn[5])
            else:
                c.set(px, py, stn[4])

    # 3. Two broad cast-bronze fairy wings (drawn behind dancer torso & arms)
    left_wing_rows = {
        6: (4, 7),
        7: (3, 9),
        8: (2, 10),
        9: (2, 11),
        10: (2, 12),
        11: (2, 13),
        12: (3, 13),
        13: (3, 13),
        14: (4, 13),
        15: (5, 13),
        16: (4, 13),
        17: (3, 13),
        18: (3, 12),
        19: (4, 12),
        20: (4, 11),
        21: (5, 10),
        22: (6, 9),
    }
    right_wing_rows = {
        7: (24, 27),
        8: (22, 28),
        9: (21, 29),
        10: (20, 29),
        11: (19, 29),
        12: (18, 29),
        13: (18, 28),
        14: (18, 28),
        15: (18, 27),
        16: (18, 26),
        17: (18, 27),
        18: (18, 28),
        19: (19, 28),
        20: (19, 27),
        21: (20, 27),
        22: (21, 26),
        23: (22, 25),
    }

    lw_pts = {(x, y) for y, (x1, x2) in left_wing_rows.items() for x in range(x1, x2 + 1)}
    rw_pts = {(x, y) for y, (x1, x2) in right_wing_rows.items() for x in range(x1, x2 + 1)}

    for px, py in lw_pts:
        if is_border_pixel(lw_pts, px, py):
            c.set(px, py, cha[0])
        elif (px, py - 1) in lw_pts and is_border_pixel(lw_pts, px, py - 1) and py <= 11:
            # Thick 3/4 top bevel edge lit brightly
            c.set(px, py, cha[7] if px <= 7 else cha[6])
        elif py <= 14:
            c.set(px, py, cha[5] if px <= 7 else cha[4])
        else:
            c.set(px, py, cha[4] if px <= 7 else cha[3])

    # Raised bronze wing veins on left wing
    for vx, vy in ((5, 9), (6, 10), (7, 11), (8, 12), (9, 13), (5, 12), (6, 13), (7, 13), (5, 18), (6, 17), (7, 17), (8, 16)):
        if (vx, vy) in lw_pts and not is_border_pixel(lw_pts, vx, vy):
            c.set(vx, vy, cha[6])
            if (vx, vy + 1) in lw_pts and not is_border_pixel(lw_pts, vx, vy + 1):
                c.set(vx, vy + 1, cha[2])

    for px, py in rw_pts:
        if is_border_pixel(rw_pts, px, py):
            c.set(px, py, cha[0])
        elif (px, py - 1) in rw_pts and is_border_pixel(rw_pts, px, py - 1) and py <= 12:
            # 3/4 top bevel on right wing
            c.set(px, py, cha[6] if px <= 25 else cha[5])
        elif py <= 15:
            c.set(px, py, cha[4] if px <= 23 else cha[3])
        else:
            c.set(px, py, cha[3] if px <= 23 else cha[2])

    # Raised bronze wing veins on right wing
    for vx, vy in ((26, 10), (25, 11), (24, 12), (23, 13), (22, 14), (26, 13), (25, 14), (24, 14), (25, 19), (24, 18), (23, 18), (22, 17)):
        if (vx, vy) in rw_pts and not is_border_pixel(rw_pts, vx, vy):
            c.set(vx, vy, cha[5])
            if (vx, vy + 1) in rw_pts and not is_border_pixel(rw_pts, vx, vy + 1):
                c.set(vx, vy + 1, cha[1])

    # 4. Integral cast-bronze mounting disc & dancer's legs
    c.hline(13, 18, 35, cha[0])
    c.set(12, 36, cha[0])
    c.set(13, 36, cha[6])
    c.set(14, 36, cha[5])
    c.set(15, 36, cha[4])
    c.set(16, 36, cha[3])
    c.set(17, 36, cha[2])
    c.set(18, 36, cha[1])
    c.set(19, 36, cha[0])
    c.hline(13, 18, 37, cha[0])

    # Poised standing leg (x = 13..16, y = 30..36)
    for y in range(30, 36):
        c.set(13, y, cha[0])
        c.set(14, y, cha[6] if y <= 33 else cha[5])
        c.set(15, y, cha[4] if y <= 33 else cha[3])
        c.set(16, y, cha[0])

    # Bent dancing right leg flicked gracefully out-right (y = 30..34)
    leg2_pts = {
        (16, 30), (17, 30), (18, 30),
        (16, 31), (17, 31), (18, 31), (19, 31),
        (17, 32), (18, 32), (19, 32), (20, 32),
        (18, 33), (19, 33), (20, 33), (21, 33),
        (19, 34), (20, 34),
    }
    for px, py in leg2_pts:
        if is_border_pixel(leg2_pts, px, py) and px >= 17:
            c.set(px, py, cha[0])
        else:
            c.set(px, py, cha[5] if py <= 31 else cha[4])

    # 5. Flared bluebell skirt (inverted 4-lobed bluebell blossom cast in bronze)
    skirt_pts = set()
    skirt_rows = {
        19: [(13, 18)],
        20: [(12, 19)],
        21: [(11, 20)],
        22: [(10, 21)],
        23: [(10, 21)],
        24: [(9, 22)],
        25: [(8, 23)],
        26: [(6, 25)],
        27: [(6, 25)],
        28: [(7, 24)],
        29: [(9, 15), (16, 22)],
        30: [(11, 14), (17, 20)],
        31: [(12, 13), (18, 19)],
    }
    for y, segs in skirt_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                skirt_pts.add((x, y))
    # Upturned bluebell side-petal tips
    skirt_pts.add((6, 25))
    skirt_pts.add((25, 25))

    for px, py in skirt_pts:
        if is_border_pixel(skirt_pts, px, py) and py > 19:
            c.set(px, py, cha[0])
        else:
            # 3/4 top-left lit bell dome + vertical floral petal ribs
            if px in (7, 8) and py in (26, 27):
                c.set(px, py, cha[7])
            elif px in (23, 24) and py == 26:
                c.set(px, py, cha[5])
            elif 11 <= px <= 13 and 20 <= py <= 24:
                c.set(px, py, cha[7] if px <= 12 else cha[6])
            elif px == 15 and 21 <= py <= 28:
                # Center recessed petal flute
                c.set(px, py, cha[2])
            elif px == 16 and 21 <= py <= 28:
                # Lit edge of right front petal lobe
                c.set(px, py, cha[5])
            elif px == 11 and 25 <= py <= 28:
                # Left petal flute
                c.set(px, py, cha[3])
            elif px == 20 and 24 <= py <= 28:
                # Right petal flute
                c.set(px, py, cha[1])
            elif px <= 14:
                c.set(px, py, cha[6] if py <= 25 else cha[5])
            elif px <= 19:
                c.set(px, py, cha[4] if py <= 26 else cha[3])
            else:
                c.set(px, py, cha[3] if py <= 25 else cha[2])

    # 6. Bodice, head, one high raised arm, and one lowered balancing arm
    # Slender bronze bodice (y = 13..19, seamlessly fused with bluebell waist)
    for y in range(13, 20):
        c.set(13, y, cha[0])
        c.set(14, y, cha[6] if y <= 16 else cha[5])
        c.set(15, y, cha[5] if y <= 16 else cha[4])
        c.set(16, y, cha[4] if y <= 16 else cha[3])
        c.set(17, y, cha[2])
        c.set(18, y, cha[0])

    # Neck & sculpted fairy head with 3/4 top hair-crown highlight (y = 7..12)
    c.set(14, 12, cha[0])
    c.set(15, 12, cha[5])
    c.set(16, 12, cha[3])
    c.set(17, 12, cha[0])

    head_pts = set()
    for y, (x1, x2) in ((7, (14, 17)), (8, (13, 18)), (9, (13, 18)), (10, (13, 18)), (11, (14, 17))):
        for x in range(x1, x2 + 1):
            head_pts.add((x, y))
    for px, py in head_pts:
        if is_border_pixel(head_pts, px, py) and py < 11:
            c.set(px, py, cha[0])
        elif (px == 13 or px == 18) and py == 10:
            c.set(px, py, cha[0])
        elif py == 8:
            # Top crown plane
            c.set(px, py, cha[7] if px <= 15 else cha[5])
        elif py == 9:
            c.set(px, py, cha[6] if px <= 15 else cha[4])
        elif py == 10:
            if px in (15, 17):
                c.set(px, py, cha[2])
            else:
                c.set(px, py, cha[5] if px == 14 else cha[4])
        else:
            c.set(px, py, cha[0] if px in (14, 17) else (cha[5] if px == 15 else cha[3]))
    c.set(14, 11, cha[5])
    c.set(13, 11, cha[0])
    c.set(18, 11, cha[0])

    # One raised arm sweeping gracefully above head (y = 2..14)
    raised_core = [
        (13, 14), (12, 13), (11, 12), (11, 11), (10, 10),
        (10, 9), (10, 8), (11, 7), (11, 6), (12, 5),
        (12, 4), (13, 3), (14, 3),
    ]
    raised_set = set(raised_core)
    for cx, cy in raised_core:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1)):
            if (nx, ny) not in raised_set and ny <= 13:
                c.set(nx, ny, cha[0])
    for cx, cy in raised_core:
        c.set(cx, cy, cha[7] if cy <= 8 else cha[6])
    # Add 2px thickness on upper arm & forearm
    for ax, ay, col in ((12, 14, cha[5]), (12, 12, cha[4]), (11, 9, cha[5]), (11, 8, cha[5]), (12, 6, cha[5])):
        c.set(ax, ay, col)
        if c.get(ax + 1, ay) == (0, 0, 0, 0):
            c.set(ax + 1, ay, cha[0])

    # Lowered right balancing arm extending down-right (y = 14..19)
    low_core = [(18, 14), (19, 15), (20, 16), (21, 17), (22, 18), (23, 18)]
    low_set = set(low_core)
    for cx, cy in low_core:
        for nx, ny in ((cx, cy - 1), (cx, cy + 1), (cx + 1, cy), (cx - 1, cy + 1)):
            if (nx, ny) not in low_set and nx >= 18:
                c.set(nx, ny, cha[0])
    for cx, cy in low_core:
        c.set(cx, cy, cha[5] if cx <= 21 else cha[6])

    return c.img


def draw_chestnut_pram():
    c = PixelCanvas(32, 32)
    mos = PAL["moss"]
    stw = PAL["straw"]
    crm = PAL["cream"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under all four hazelnut wheels
    c.hline(5, 12, 29, asp[1])
    c.hline(6, 11, 29, ink[0])
    c.hline(6, 10, 30, asp[1])

    c.hline(16, 23, 29, asp[1])
    c.hline(17, 22, 29, ink[0])
    c.hline(17, 21, 30, asp[1])

    c.hline(11, 16, 27, asp[1])
    c.hline(12, 15, 28, asp[1])
    c.hline(21, 26, 26, asp[1])
    c.hline(22, 25, 27, asp[1])

    # Helper for hazelnut wheels (6x6 far wheels, 7x7 near wheels)
    def draw_hazelnut_wheel(x0, y0, size, shaded=False):
        pts = set()
        if size == 6:
            widths = {0: (2, 3), 1: (1, 4), 2: (0, 5), 3: (0, 5), 4: (1, 4), 5: (2, 3)}
            for dy, (xa, xb) in widths.items():
                for dx in range(xa, xb + 1):
                    pts.add((x0 + dx, y0 + dy))
            for px, py in pts:
                if is_border_pixel(pts, px, py):
                    c.set(px, py, flw[0])
                else:
                    dx, dy = px - x0, py - y0
                    if (dx, dy) == (3, 3):
                        c.set(px, py, wod[1])
                    elif (dx, dy) in ((2, 2), (3, 2)):
                        c.set(px, py, ced[4] if shaded else ced[5])
                    elif dx + dy <= 4:
                        c.set(px, py, flw[2] if shaded else flw[4])
                    else:
                        c.set(px, py, flw[1] if shaded else flw[2])
        else:
            widths = {0: (2, 4), 1: (1, 5), 2: (0, 6), 3: (0, 6), 4: (0, 6), 5: (1, 5), 6: (2, 4)}
            for dy, (xa, xb) in widths.items():
                for dx in range(xa, xb + 1):
                    pts.add((x0 + dx, y0 + dy))
            for px, py in pts:
                if is_border_pixel(pts, px, py):
                    c.set(px, py, flw[0])
                else:
                    dx, dy = px - x0, py - y0
                    if (dx, dy) == (3, 3):
                        c.set(px, py, wod[1])
                    elif (dx, dy) in ((2, 3), (3, 2)):
                        c.set(px, py, ced[6])
                    elif (dx, dy) in ((4, 3), (3, 4)):
                        c.set(px, py, ced[4])
                    elif (dx, dy) == (2, 1):
                        c.set(px, py, flw[5])
                    elif dx + dy <= 4:
                        c.set(px, py, flw[4])
                    elif dx + dy <= 6:
                        c.set(px, py, flw[3] if dx <= 3 else flw[2])
                    else:
                        c.set(px, py, flw[1])

    # 2. Far-side pair of hazelnut wheels + wooden undercarriage axles
    draw_hazelnut_wheel(9, 21, 6, shaded=True)
    draw_hazelnut_wheel(20, 21, 6, shaded=False)
    c.rect(7, 22, 21, 23, wod[0])
    c.hline(8, 20, 22, wod[2])

    # 3. Looped twig handle in 3/4 perspective (open transparent hole inside loop)
    # Far twig strut + outer loop bend + near twig strut
    far_core = [(21, 13), (22, 12), (23, 11), (24, 10), (25, 9), (26, 9), (27, 9), (28, 10)]
    bend_core = [(29, 11), (29, 12)]
    near_core = [(28, 13), (27, 14), (26, 14), (25, 15), (24, 15), (23, 16), (22, 16)]
    loop_core = set(far_core + bend_core + near_core)

    for cx, cy in loop_core:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) not in loop_core:
                c.set(nx, ny, wod[0])

    for cx, cy in far_core:
        c.set(cx, cy, wod[5] if cy <= 10 else wod[4])
    for cx, cy in bend_core:
        c.set(cx, cy, wod[5] if cy == 11 else wod[3])
    for cx, cy in near_core:
        c.set(cx, cy, wod[6] if cx >= 26 else wod[5])

    # Ensure crisp transparent interior hole inside the 3D twig loop
    for hx, hy in ((24, 12), (24, 13), (25, 11), (25, 12), (25, 13), (26, 11), (26, 12), (27, 11), (27, 12)):
        c.set(hx, hy, (0, 0, 0, 0))

    # 4. Split chestnut burr pram body & spiky raised hood
    burr_rows = {
        4: (6, 12),
        5: (5, 13),
        6: (4, 14),
        7: (3, 14),
        8: (3, 14),
        9: (3, 14),
        10: (3, 14),
        11: (3, 14),
        12: (3, 20),
        13: (3, 21),
        14: (3, 22),
        15: (3, 22),
        16: (3, 22),
        17: (3, 22),
        18: (4, 22),
        19: (4, 22),
        20: (5, 21),
        21: (6, 20),
        22: (8, 18),
    }
    burr_pts = {(x, y) for y, (x1, x2) in burr_rows.items() for x in range(x1, x2 + 1)}

    # Base 3D shading of raised hood top dome & deep lower basin
    for px, py in burr_pts:
        if is_border_pixel(burr_pts, px, py):
            c.set(px, py, mos[0])
        else:
            if py <= 9 and px <= 13:
                # 3/4 top plane of raised hood strongly lit from top-left
                c.set(px, py, mos[5] if (px + py <= 15) else mos[4])
            elif py <= 14 and px <= 10:
                c.set(px, py, mos[4] if px <= 6 else mos[3])
            elif py >= 20 or px >= 19:
                c.set(px, py, mos[1])
            elif py >= 18:
                c.set(px, py, mos[3] if px <= 10 else mos[2])
            else:
                c.set(px, py, mos[3])

    # Carve cozy 3/4 open top basin & arched hood interior (velvety cream lining + woody split rim)
    hood_cavity = {
        6: (11, 12),
        7: (10, 13),
        8: (10, 13),
        9: (10, 13),
        10: (10, 13),
        11: (10, 13),
        12: (10, 19),
        13: (10, 20),
        14: (10, 21),
        15: (11, 21),
        16: (11, 20),
        17: (13, 19),
    }
    cav_pts = {(x, y) for y, (x1, x2) in hood_cavity.items() for x in range(x1, x2 + 1)}

    for px, py in cav_pts:
        # Woody split chestnut husk rim around the opening
        if (px, py) in (
            (11, 6), (12, 6), (13, 7), (13, 8), (13, 9), (13, 10), (13, 11),
            (14, 12), (15, 12), (16, 12), (17, 12), (18, 12), (19, 12), (20, 13), (21, 14),
        ):
            c.set(px, py, ced[5] if px <= 16 else ced[4])
        elif is_border_pixel(cav_pts, px, py) and py >= 15:
            # Front woody split rim of the deep pram opening (3/4 ellipse front lip)
            c.set(px, py, ced[5] if px <= 16 else ced[4])
            if (px, py + 1) in burr_pts and not is_border_pixel(burr_pts, px, py + 1):
                c.set(px, py + 1, wod[2])
        elif px <= 9 or (px == 10 and py <= 14):
            # Inner hinge rim under hood
            c.set(px, py, ced[3] if py >= 12 else crm[0])
        else:
            # Plush pale interior lining & cozy pillow inside deep split burr
            if py <= 9:
                c.set(px, py, crm[0] if px <= 11 else crm[1])
            elif py <= 11:
                c.set(px, py, crm[1] if px <= 11 else crm[2])
            elif 12 <= px <= 15 and 13 <= py <= 15:
                # Little puffed cream pillow tucked at head of pram
                c.set(px, py, crm[6] if (px + py <= 27) else crm[5])
            elif py == 13 and px >= 16:
                c.set(px, py, crm[3])
            else:
                c.set(px, py, crm[5] if px <= 17 else crm[4])

    # Re-affirm dark top outline over back basin edge
    c.hline(15, 19, 11, mos[0])
    c.set(20, 12, mos[0])
    c.set(21, 13, mos[0])

    # Protruding chestnut-burr silhouette thorns (dark moss[0] outline + bright spine core)
    thorns = [
        # (tip_x, tip_y, core_x, core_y, flanks, core_col)
        (8, 2, 8, 3, [(7, 3), (9, 3)], stw[5]),
        (11, 2, 11, 3, [(10, 3), (12, 3)], stw[5]),
        (5, 3, 5, 4, [(4, 4), (6, 3)], stw[5]),
        (2, 5, 3, 5, [(3, 4), (2, 6)], mos[5]),
        (1, 8, 2, 8, [(2, 7), (2, 9)], mos[5]),
        (1, 11, 2, 11, [(2, 10), (2, 12)], mos[4]),
        (1, 14, 2, 14, [(2, 13), (2, 15)], mos[4]),
        (1, 17, 2, 17, [(2, 16), (2, 18)], mos[3]),
        (2, 20, 3, 19, [(3, 20), (2, 19)], mos[3]),
        (24, 17, 23, 17, [(23, 16), (23, 18)], mos[2]),
        (23, 20, 22, 19, [(22, 20), (23, 19)], mos[2]),
    ]
    for tx, ty, cx, cy, flanks, col in thorns:
        c.set(tx, ty, mos[0])
        for fx, fy in flanks:
            c.set(fx, fy, mos[0])
        c.set(cx, cy, col)

    # Prickly surface spines across hood top dome and front burr hull
    hood_spines = [
        (7, 6, stw[5]), (10, 5, stw[5]), (5, 7, stw[5]),
        (8, 8, mos[5]), (5, 10, mos[5]), (8, 11, mos[5]),
        (5, 13, mos[4]), (8, 13, mos[4]),
    ]
    for sx, sy, scol in hood_spines:
        c.set(sx, sy, scol)
        c.set(sx + 1, sy + 1, mos[2])

    hull_spines = [
        (5, 16, mos[5]), (8, 17, mos[4]), (6, 19, mos[4]),
        (10, 19, mos[4]), (13, 19, mos[4]), (16, 19, mos[3]),
        (19, 18, mos[3]), (11, 21, mos[3]), (15, 21, mos[2]),
    ]
    for sx, sy, scol in hull_spines:
        c.set(sx, sy, scol)
        c.set(sx, sy + 1, mos[1])

    # 5. Foreground pair of hazelnut wheels (7x7 round hazelnuts with pale basal hubcaps)
    draw_hazelnut_wheel(5, 23, 7, shaded=False)
    draw_hazelnut_wheel(16, 23, 7, shaded=False)

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-peapod-croquet-caddy", (32, 32), draw_peapod_croquet_caddy()),
        ("fa-bluebell-dancers-statue", (32, 48), draw_bluebell_dancers_statue()),
        ("fa-chestnut-pram", (32, 32), draw_chestnut_pram()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()