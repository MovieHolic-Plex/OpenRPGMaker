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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = {}

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None or col[3] == 0:
                self.px.pop((x, y), None)
            else:
                self.px[(x, y)] = col

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, col)

    def poly(self, pts, col):
        tmp = Image.new("L", (self.w, self.h), 0)
        draw = ImageDraw.Draw(tmp)
        draw.polygon(pts, fill=255)
        m = tmp.load()
        for y in range(self.h):
            for x in range(self.w):
                if m[x, y] > 127:
                    self.put(x, y, col)

    def auto_outline(self, outline_col):
        coords = list(self.px.keys())
        border = []
        for x, y in coords:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in self.px:
                    border.append((x, y))
                    break
        for pos in border:
            self.px[pos] = outline_col

    def blit_to(self, img):
        dst = img.load()
        for (x, y), col in self.px.items():
            dst[x, y] = col


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline_img(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def draw_bronze_pelican_statue():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    Y = PAL["yellow"]
    B = PAL["cha"]
    P = PAL["teal"]
    A = PAL["asphalt"]

    # 1. Soft opaque contact shadow under square ochre plinth
    shadow = Layer(w, h)
    shadow.hline(6, 26, 30, A[0])
    shadow.put(5, 30, A[1])
    shadow.put(27, 30, A[1])
    shadow.hline(8, 25, 31, A[1])
    shadow.vline(27, 23, 29, A[0])
    shadow.put(27, 22, A[1])
    shadow.vline(28, 24, 29, A[1])
    shadow.blit_to(img)

    # 2. Square ochre plinth (3/4 top-down: visible flat top plane y=18..24 + front face y=25..29)
    plinth = Layer(w, h)
    plinth.rect(6, 18, 25, 29, Y[3])
    plinth.rect(5, 19, 26, 28, Y[3])

    # Top plane shading (top-left light)
    for y in range(19, 24):
        for x in range(6, 26):
            s = x + y
            if s < 33:
                plinth.put(x, y, Y[4])
            elif s < 41:
                plinth.put(x, y, Y[3])
            else:
                plinth.put(x, y, Y[2])

    # Top inner slab catchlight
    plinth.hline(7, 17, 19, Y[5])
    plinth.vline(6, 20, 23, Y[5])

    # Pelican cast shadow on plinth top surface
    plinth.rect(11, 20, 23, 22, Y[1])
    plinth.hline(12, 24, 23, Y[2])
    plinth.vline(24, 20, 22, Y[2])
    plinth.put(10, 22, Y[2])

    # Top-front cornice lip (y=24)
    plinth.hline(6, 15, 24, Y[5])
    plinth.hline(16, 21, 24, Y[4])
    plinth.hline(22, 25, 24, Y[3])

    # Front vertical face (y=25..28)
    plinth.hline(6, 16, 25, Y[2])
    plinth.hline(17, 25, 25, Y[1])
    for y in range(26, 29):
        plinth.put(6, y, Y[3])
        plinth.put(7, y, Y[2])
        plinth.put(24, y, Y[1])
        plinth.put(25, y, Y[1])
    # Sunken carved front panel
    plinth.hline(8, 23, 26, Y[1])
    plinth.hline(8, 15, 27, Y[3])
    plinth.hline(16, 22, 27, Y[2])
    plinth.put(8, 27, Y[1])
    plinth.put(23, 27, Y[4])
    plinth.hline(8, 16, 28, Y[4])
    plinth.hline(17, 23, 28, Y[3])
    # Carved ochre studs inside panel
    for sx in (11, 15, 19):
        plinth.put(sx, 27, Y[4] if sx < 19 else Y[3])
        plinth.put(sx + 1, 27, Y[1])

    plinth.auto_outline(Y[0])
    plinth.blit_to(img)

    # 3. Left folded green-patina wing shoulder peeking on viewer's left
    lwing = Layer(w, h)
    for y in range(11, 20):
        x_left = 7 if 12 <= y <= 17 else 8
        for x in range(x_left, 11):
            lwing.put(x, y, P[3] if y < 15 else P[2])
    lwing.put(8, 12, P[5])
    lwing.put(8, 13, P[4])
    lwing.put(9, 12, P[4])
    lwing.put(9, 15, P[1])
    lwing.put(9, 17, P[1])
    lwing.auto_outline(P[0])
    lwing.blit_to(img)

    # 4. Seated bronze pelican body, tail, neck, and head
    body = Layer(w, h)
    # Seated breast and lower body
    for y in range(10, 22):
        for x in range(9, 23):
            dx = (x - 15.2) / 6.2
            dy = (y - 16.0) / 5.8
            if dx * dx + dy * dy <= 1.0:
                body.put(x, y, B[4])
    # Tail extending back-right over plinth
    body.poly([(19, 16), (24, 16), (25, 18), (24, 20), (19, 21)], B[3])

    # Curved neck rising to head
    body.poly([(14, 11), (19, 10), (20, 6), (18, 4), (14, 5), (15, 8)], B[4])

    # Rounded pelican crown & head + small back crest tuft
    for y in range(2, 8):
        for x in range(11, 19):
            dx = (x - 14.8) / 3.6
            dy = (y - 4.6) / 2.6
            if dx * dx + dy * dy <= 1.0:
                body.put(x, y, B[5])
    body.put(19, 3, B[4])
    body.put(20, 4, B[3])
    body.put(19, 4, B[4])

    # Shade bronze body, neck, and head with 3/4 top-left metallic volume
    for (x, y) in list(body.px.keys()):
        if y <= 7:
            # Head & upper neck
            d = (x - 13.5) * 0.6 + (y - 3.2) * 0.9
            if d < 0.8:
                col = B[7]
            elif d < 1.8:
                col = B[6]
            elif d < 3.2:
                col = B[5]
            elif d < 4.5:
                col = B[4]
            else:
                col = B[2]
        elif y <= 10:
            # Neck
            if x <= 15:
                col = B[6]
            elif x <= 17:
                col = B[5]
            elif x == 18:
                col = B[3]
            else:
                col = B[2]
        else:
            # Puffed breast & tail
            if x >= 21:
                col = B[4] if y <= 17 else (B[3] if y == 18 else B[2])
            else:
                d = (x - 12.0) * 0.45 + (y - 12.0) * 0.45
                if d < 1.0:
                    col = B[6]
                elif d < 2.3:
                    col = B[5]
                elif d < 3.8:
                    col = B[4]
                elif d < 5.0:
                    col = B[3]
                else:
                    col = B[2]
        body.put(x, y, col)

    body.auto_outline(B[0])
    # Head details: serene bronze eye & crown sheen
    body.put(14, 3, B[7])
    body.put(15, 3, B[7])
    body.put(15, 4, B[6])
    body.put(15, 5, B[0])  # Eye socket
    body.put(14, 5, B[6])
    body.put(16, 5, B[3])
    # Tail feather grooves
    body.put(23, 18, B[4])
    body.put(23, 19, B[1])
    body.put(22, 19, B[4])
    body.blit_to(img)

    # 5. Webbed bronze feet planted on plinth top plane
    for fx in (10, 15):
        put_px(img, fx, 21, B[3])
        put_px(img, fx + 1, 21, B[5] if fx == 10 else B[4])
        put_px(img, fx + 2, 21, B[4] if fx == 10 else B[3])
        put_px(img, fx - 1, 22, B[0])
        put_px(img, fx, 22, B[6] if fx == 10 else B[5])
        put_px(img, fx + 1, 22, B[4] if fx == 10 else B[3])
        put_px(img, fx + 2, 22, B[5] if fx == 10 else B[4])
        put_px(img, fx + 3, 22, B[0])
        hline_img(img, fx, fx + 2, 23, B[0])

    # 6. Folded green-patina wing (covering 3/4 top back & right flank with tiered feathers)
    wing = Layer(w, h)
    wing.poly([(15, 10), (19, 9), (23, 12), (24, 17), (23, 20), (18, 20), (16, 17), (15, 13)], P[3])
    for (x, y) in list(wing.px.keys()):
        d = (x - 16.0) * 0.45 + (y - 10.0) * 0.5
        if d < 1.3:
            col = P[5]
        elif d < 2.6:
            col = P[4]
        elif d < 4.3:
            col = P[3]
        elif d < 5.8:
            col = P[2]
        else:
            col = P[1]
        wing.put(x, y, col)

    # Tiered feather scallops and channels
    for fx, fy in ((17, 13), (18, 13), (19, 14), (20, 14), (21, 15)):
        wing.put(fx, fy, P[1])
        wing.put(fx, fy - 1, P[4])
    for fx, fy in ((17, 16), (18, 16), (19, 17), (20, 17), (21, 18), (22, 18)):
        wing.put(fx, fy, P[1])
        wing.put(fx, fy - 1, P[3])

    wing.auto_outline(P[0])
    wing.put(16, 10, P[5])
    wing.put(17, 10, P[5])
    wing.put(18, 11, P[4])
    wing.blit_to(img)

    # 7. Long iconic pelican bill + gular pouch resting firmly down against its breast
    # Bright breast highlight right beside the bill crease so the bill stands out sharply
    for y in range(11, 18):
        put_px(img, 14, y, B[6] if y < 15 else B[5])
        put_px(img, 15, y, B[5] if y < 16 else B[4])

    bill = Layer(w, h)
    # Bill & throat pouch silhouette from face (y=5) down front of breast (y=18)
    for y in range(5, 19):
        x0 = 9 if y <= 10 else 10
        x1 = 14 if 7 <= y <= 13 else 13
        for x in range(x0, x1 + 1):
            bill.put(x, y, B[4])
    bill.auto_outline(B[0])

    # Sculpt top metallic ridge (culmen), mandible seam, pleated throat pouch, and hooked nail tip
    for y in range(5, 18):
        rx = 10 if y <= 10 else 11
        bill.put(rx - 1, y, B[0])
        bill.put(rx, y, B[7] if y <= 12 else B[6])
        bill.put(rx + 1, y, B[5] if y <= 9 else B[4])
        if y >= 7 and rx + 2 <= 13:
            bill.put(rx + 2, y, B[3] if y <= 11 else B[2])
        # Dark occlusion crease where bill & pouch press against the puffed breast
        crease_x = 14 if 7 <= y <= 13 else 13
        bill.put(crease_x, y, B[0] if y >= 10 else B[1])

    # Seamless join into front of head at y=5..6
    bill.put(12, 5, B[6])
    bill.put(13, 5, B[5])
    bill.put(13, 6, B[4])
    # Hooked pelican beak nail at tip (y=17..19)
    bill.put(10, 17, B[0])
    bill.put(11, 17, B[7])
    bill.put(12, 17, B[5])
    bill.put(13, 17, B[0])
    bill.put(9, 18, B[0])
    bill.put(10, 18, B[6])
    bill.put(11, 18, B[5])
    bill.put(12, 18, B[0])
    bill.put(10, 19, B[0])
    bill.put(11, 19, B[0])
    # Small cast shadow under beak hook onto lower bronze breast
    put_px(img, 12, 19, B[1])
    put_px(img, 11, 20, B[2])

    bill.blit_to(img)
    return img


def draw_temple_rice_paddle_drum():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    W = PAL["white"]
    C = PAL["cream"]
    G = PAL["yellow"]
    R = PAL["red"]
    A = PAL["asphalt"]

    # 1. Opaque ground contact shadow under red lacquer cradle
    shadow = Layer(w, h)
    shadow.hline(4, 24, 29, A[0])
    shadow.put(3, 29, A[1])
    shadow.put(25, 29, A[1])
    shadow.hline(6, 23, 30, A[1])
    shadow.hline(23, 28, 25, A[0])
    shadow.hline(24, 29, 26, A[1])
    shadow.hline(19, 26, 27, A[0])
    shadow.hline(20, 27, 28, A[1])
    shadow.blit_to(img)

    # 2. Back parts of the red lacquer cradle (back rail, back-left & back-right cradle horns)
    back_cradle = Layer(w, h)
    # Back horizontal rail & far-right foot (strict 3/4 top plane + front thickness)
    back_cradle.rect(7, 19, 28, 23, R[3])
    back_cradle.hline(8, 27, 20, R[4])
    back_cradle.hline(8, 20, 19, R[5])
    back_cradle.rect(24, 21, 28, 25, R[2])
    # Back-left cradle horn curving up beside left side of drum
    back_cradle.rect(2, 12, 5, 24, R[3])
    back_cradle.vline(3, 13, 23, R[4])
    back_cradle.put(3, 13, R[5])
    back_cradle.put(4, 13, R[5])
    back_cradle.vline(4, 14, 23, R[2])
    # Back-right cradle horn tip peeking above upper slope of white rice-grain drum
    back_cradle.rect(16, 3, 19, 9, R[3])
    back_cradle.put(17, 4, R[5])
    back_cradle.put(18, 4, R[4])
    back_cradle.vline(17, 5, 8, R[4])
    back_cradle.vline(18, 5, 8, R[2])
    # Curved cradle U-saddles dipping under the drum
    back_cradle.poly([(4, 20), (16, 23), (16, 26), (4, 24)], R[2])
    back_cradle.poly([(17, 16), (25, 19), (25, 22), (17, 19)], R[1])

    back_cradle.auto_outline(R[0])
    back_cradle.put(3, 12, R[5])
    back_cradle.put(4, 12, R[4])
    back_cradle.put(17, 4, R[5])
    back_cradle.put(18, 4, R[4])
    back_cradle.blit_to(img)

    # 3. White rice-grain-shaped drum body lying diagonally (front-left head -> back-right grain tip)
    drum = Layer(w, h)
    # Axis from (10.5, 15.8) to (28.2, 8.2): foreshortened 3/4 horizontal diagonal (~23 deg)
    x0, y0 = 10.5, 15.8
    x1, y1 = 28.2, 8.2
    ax, ay = x1 - x0, y1 - y0
    alen = math.hypot(ax, ay)
    ux, uy = ax / alen, ay / alen
    # Perpendicular screen vector pointing down-right
    vx, vy = -uy, ux

    for y in range(3, 25):
        for x in range(5, 31):
            px, py = x - x0, y - y0
            t = (px * ux + py * uy) / alen
            s = px * vx + py * vy
            if -0.04 <= t <= 1.02:
                # Plump Japonica rice-grain profile: swells in middle, tapers to rounded grain point
                if t < 0.0:
                    rad_top = 6.2
                    rad_bot = 6.4
                else:
                    swell = math.sin(min(1.0, max(0.0, t)) * math.pi * 0.86 + 0.14 * math.pi)
                    base_r = 6.9 * (swell ** 0.62) * ((1.03 - t) ** 0.28)
                    rad_top = base_r * 1.04
                    rad_bot = base_r * 0.98
                    # Characteristic rice-grain embryo notch near upper-right tapered tip
                    if 0.78 <= t <= 0.96 and s < 0:
                        notch = math.sin(((t - 0.78) / 0.18) * math.pi)
                        rad_top -= 1.35 * notch

                r_lim = rad_top if s < 0 else rad_bot
                if r_lim > 0.6 and abs(s) <= r_lim:
                    ns = s / r_lim  # -1.0 at top-left plane, +1.0 at bottom-right belly
                    if ns < -0.62:
                        col = W[5]
                    elif ns < -0.25:
                        col = W[6]
                    elif ns < 0.12:
                        col = W[5]
                    elif ns < 0.45:
                        col = W[4]
                    elif ns < 0.72:
                        col = W[3]
                    else:
                        col = W[2]

                    # Longitudinal rice-grain shallow furrow along upper-front flank
                    if 0.14 <= t <= 0.80 and -0.10 <= ns <= 0.06:
                        col = W[4]
                    if 0.16 <= t <= 0.76 and 0.06 < ns <= 0.18:
                        col = W[5]
                    # Extra bottom-right core shadow
                    if ns > 0.78 or (t > 0.65 and ns > 0.55):
                        col = W[1]
                    drum.put(x, y, col)

    drum.auto_outline(W[0])
    # Clean bright rice-grain top-plane specular highlight streak
    for x in range(13, 24):
        hy = int(round(10.8 - (x - 13) * 0.42))
        if (x, hy) in drum.px and drum.px[(x, hy)] != W[0]:
            drum.put(x, hy, W[6])
            if (x, hy + 1) in drum.px and drum.px[(x, hy + 1)] != W[0]:
                drum.put(x, hy + 1, W[6])
    drum.blit_to(img)

    # 4. Thick gold rim around the forward-facing drumhead + taut drumhead skin inside
    rim = Layer(w, h)
    # Extrude thick gold collar slightly along drum axis from (11.7, 15.3) to (10.1, 16.1)
    a_out, b_out = 4.9, 6.9
    for y in range(8, 25):
        for x in range(4, 18):
            inside_outer = False
            best_v = 0.0
            best_u = 0.0
            for step in (0.0, 0.5, 1.0):
                cx = 10.1 + step * 1.5
                cy = 16.1 - step * 0.7
                dx, dy = x - cx, y - cy
                eu = dx * ux + dy * uy
                ev = dx * vx + dy * vy
                if (eu / a_out) ** 2 + (ev / b_out) ** 2 <= 1.0:
                    inside_outer = True
                    if step == 0.0:
                        best_u, best_v = eu, ev
                    elif best_u == 0.0 and best_v == 0.0:
                        best_u, best_v = eu, ev
            if inside_outer:
                # Top-left metallic gold sheen, bottom-right warm deep gold
                light = (-best_u * 0.35 - best_v * 0.85) / 6.5
                if light > 0.48:
                    col = G[5]
                elif light > 0.16:
                    col = G[4]
                elif light > -0.22:
                    col = G[3]
                elif light > -0.55:
                    col = G[2]
                else:
                    col = G[1]
                rim.put(x, y, col)

    rim.auto_outline(G[0])

    # Carve forward-facing taut drumhead inside the thick (~2.5-3px) gold rim
    hc_x, hc_y = 9.9, 16.2
    a_in, b_in = 2.45, 3.85
    head_coords = set()
    for y in range(10, 23):
        for x in range(6, 15):
            dx, dy = x - hc_x, y - hc_y
            eu = dx * ux + dy * uy
            ev = dx * vx + dy * vy
            d2 = (eu / a_in) ** 2 + (ev / b_in) ** 2
            if d2 <= 1.0:
                head_coords.add((x, y))
                # Recessed drumhead catches slight overhang shadow at top-left, warm parchment glow below
                if ev < -1.5 or (eu < -1.1 and ev < 0.5):
                    hcol = C[3]
                elif ev < 0.8:
                    hcol = C[5]
                else:
                    hcol = C[6]
                rim.put(x, y, hcol)

    # Inner gold bezel framing the drumhead
    for (x, y) in head_coords:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in head_coords and (nx, ny) in rim.px:
                rim.put(nx, ny, G[1] if ny <= hc_y else G[2])

    # Traditional small temple strike motif in center of drumhead + gleaming gold rim studs
    rim.put(10, 16, C[2])
    rim.put(10, 17, C[3])
    for sx, sy in ((8, 11), (6, 15), (7, 19), (11, 21), (13, 18), (12, 12)):
        if (sx, sy) in rim.px and (sx, sy) not in head_coords and rim.px[(sx, sy)] != G[0]:
            rim.put(sx, sy, G[5] if sy < 17 else G[4])

    rim.blit_to(img)

    # 5. Foreground red lacquer cradle horns & 3/4 base frame cradling the diagonal drum
    fg_cradle = Layer(w, h)
    # Front-left foreground horn rising over lower belly just behind gold rim
    fg_cradle.rect(15, 17, 18, 27, R[3])
    # Back-right foreground horn rising over tapered rear flank of white drum
    fg_cradle.rect(23, 12, 26, 23, R[3])
    # Front 3/4 horizontal lacquer base beam & temple bracket feet
    fg_cradle.rect(3, 24, 24, 27, R[3])
    fg_cradle.rect(4, 27, 8, 28, R[2])
    fg_cradle.rect(15, 27, 21, 28, R[2])
    # Diagonal side stretcher linking front beam to back-right horn foot
    fg_cradle.poly([(21, 24), (27, 20), (27, 24), (21, 27)], R[2])

    # Shade 3/4 top planes and vertical glossy lacquer faces
    for x in range(4, 24):
        fg_cradle.put(x, 25, R[4] if x < 18 else R[3])
        fg_cradle.put(x, 26, R[2] if x < 16 else R[1])
    for x in range(5, 14):
        fg_cradle.put(x, 25, R[5])

    # Foreground horn shading
    for y in range(18, 26):
        fg_cradle.put(16, y, R[4] if y < 23 else R[3])
        fg_cradle.put(17, y, R[2])
    for y in range(13, 22):
        fg_cradle.put(24, y, R[4] if y < 18 else R[3])
        fg_cradle.put(25, y, R[2] if y < 19 else R[1])

    fg_cradle.auto_outline(R[0])
    # Crisp 3/4 flat top bevels on both foreground cradle horn tips
    fg_cradle.put(16, 18, R[5])
    fg_cradle.put(17, 18, R[4])
    fg_cradle.put(24, 13, R[5])
    fg_cradle.put(25, 13, R[4])
    fg_cradle.blit_to(img)

    return img


def draw_rain_vessel_statue():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    S = PAL["cream"]     # Sandstone woman & widening pleated robe
    J = PAL["cedar"]     # Wide terracotta-sandstone water jar
    W = PAL["glass"]     # Rainwater visible in wide 3/4 open top mouth
    B = PAL["stone"]     # Square stone plinth base
    M = PAL["moss"]      # Subtle weathered moss accent on base
    A = PAL["asphalt"]   # Soft opaque contact shadow

    # 1. Soft opaque contact shadow under square base
    shadow = Layer(w, h)
    shadow.hline(4, 28, 46, A[0])
    shadow.put(3, 46, A[1])
    shadow.put(29, 46, A[1])
    shadow.hline(6, 27, 47, A[1])
    shadow.vline(29, 36, 45, A[0])
    shadow.put(29, 35, A[1])
    shadow.vline(30, 38, 45, A[1])
    shadow.blit_to(img)

    # 2. Square stone base (3/4 top-down: deep visible top plane y=31..39 + front face y=40..45)
    base = Layer(w, h)
    base.rect(4, 31, 27, 45, B[4])
    base.rect(3, 32, 28, 44, B[4])

    # Top plane shading (y=32..38)
    for y in range(32, 39):
        for x in range(4, 28):
            if x + y < 46:
                base.put(x, y, B[5])
            elif x + y < 56:
                base.put(x, y, B[4])
            else:
                base.put(x, y, B[3])

    # Top slab inner bevel highlight
    base.hline(5, 18, 32, B[6])
    base.vline(4, 33, 38, B[6])

    # Cast shadow of widening pleated robe onto plinth top plane
    for y in range(34, 39):
        for x in range(6, 27):
            dx = (x - 16.8) / 10.5
            dy = (y - 36.5) / 2.8
            if dx * dx + dy * dy <= 1.0:
                base.put(x, y, B[1] if x < 24 else B[2])

    # Front-top cornice lip (y=39)
    base.hline(4, 14, 39, B[6])
    base.hline(15, 22, 39, B[5])
    base.hline(23, 27, 39, B[4])

    # Stepped front vertical face (y=40..44)
    base.hline(4, 16, 40, B[2])
    base.hline(17, 27, 40, B[1])
    for y in range(41, 44):
        for x in range(4, 16):
            base.put(x, y, B[4] if (y == 41 or x == 4) else B[3])
        base.put(16, y, B[1])  # Stone block vertical joint
        for x in range(17, 28):
            base.put(x, y, B[3] if x == 17 else (B[2] if x < 26 else B[1]))
    # Carved rain-wave frieze across front stone face
    for fx in range(7, 25, 3):
        base.put(fx, 42, B[1])
        base.put(fx + 1, 42, B[5] if fx < 16 else B[4])
    # Lower stepped foot molding (y=44)
    base.hline(4, 15, 44, B[5])
    base.hline(16, 22, 44, B[4])
    base.hline(23, 27, 44, B[2])

    base.auto_outline(B[0])
    base.blit_to(img)

    # Small weathered moss tuft on lower-left stone joint
    moss = Layer(w, h)
    moss.put(5, 43, M[3])
    moss.put(6, 43, M[2])
    moss.put(5, 44, M[1])
    moss.put(6, 44, M[2])
    moss.put(7, 44, M[1])
    moss.put(4, 44, M[0])
    moss.put(5, 45, M[0])
    moss.put(6, 45, M[0])
    moss.blit_to(img)

    # 3. Sandstone woman: torso, resting right arm, head, and deep widening pleated robe
    robe = Layer(w, h)
    pleat_crests = [-0.82, -0.49, -0.16, 0.16, 0.49, 0.82]

    # Flaring deep-pleated skirt from waist (y=24, width 10px) down to wide hem (y=38, width 22px)
    for x in range(5, 27):
        for y in range(24, 39):
            p = max(0.0, (y - 24.0) / 13.0)
            hw = 4.6 + 6.3 * (p ** 0.92)
            u = (x - 15.5) / hw
            if abs(u) <= 1.0:
                # 6 sculptural fanning pleats
                nearest_d = min(abs(u - c) for c in pleat_crests)
                # ridge_val: +1.0 at pleat crest, -1.0 at deep carved valley floor
                ridge_val = math.cos(min(1.0, nearest_d / 0.165) * math.pi)
                # 3/4 curved scalloped hem: bows forward in center & ripples with each pleat
                hem_y = 35.4 + 2.1 * math.sqrt(max(0.0, 1.0 - u * u)) + 0.65 * ridge_val
                if y <= int(round(hem_y)):
                    # Combine global top-left lighting (-u) with sharp local pleat depth
                    base_light = -u * 0.48
                    pleat_strength = 0.35 + 0.65 * min(1.0, p * 1.3)
                    shade_val = base_light + ridge_val * 0.72 * pleat_strength
                    if ridge_val < -0.55 and p > 0.25:
                        col = S[1] if (u < 0.25 and y < hem_y - 1.2) else S[0]
                    elif shade_val > 0.62:
                        col = S[6]
                    elif shade_val > 0.28:
                        col = S[5]
                    elif shade_val > -0.08:
                        col = S[4]
                    elif shade_val > -0.42:
                        col = S[3]
                    else:
                        col = S[2]
                    robe.put(x, y, col)

    # Upper torso / draped bodice (y=18..24) & resting arm on viewer's right (x=20..23, y=19..26)
    for y in range(18, 25):
        x_l = 10 if y <= 21 else 11
        x_r = 21 if y <= 20 else 20
        for x in range(x_l, x_r + 1):
            if x <= 13:
                col = S[5]
            elif x <= 16:
                col = S[4]
            elif x <= 18:
                col = S[3]
            else:
                col = S[2]
            robe.put(x, y, col)

    # Viewer's right arm (woman's left arm) resting gracefully down to hip
    robe.poly([(20, 19), (22, 19), (23, 23), (22, 26), (19, 25), (20, 22)], S[3])
    for y in range(20, 26):
        robe.put(21, y, S[3] if y < 24 else S[4])
        if (22, y) in robe.px:
            robe.put(22, y, S[2])
        if (23, y) in robe.px:
            robe.put(23, y, S[1])

    # Carved sandstone head, hair veil, and neck (y=13..19)
    for y in range(13, 20):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.4
            dy = (y - 16.0) / 3.3
            if dx * dx + dy * dy <= 1.0:
                robe.put(x, y, S[3] if x < 16 else S[2])

    robe.auto_outline(S[0])

    # Re-carve deep inner pleat shadow channels near hem so outer S[0] outline connects cleanly
    for vx in (9, 12, 16, 19, 22):
        for vy in range(29, 37):
            if (vx, vy) in robe.px and robe.px[(vx, vy)] != S[0]:
                robe.put(vx, vy, S[1] if vx < 17 else (S[1] if vy < 33 else S[0]))

    # Bodice diagonal shawl fold & 3/4 curved waist sash (y=23..25)
    robe.put(13, 20, S[6])
    robe.put(14, 20, S[6])
    robe.put(13, 21, S[5])
    robe.put(18, 20, S[2])
    robe.put(17, 21, S[2])
    robe.put(16, 22, S[2])
    # Curved waist sash
    for x in range(12, 20):
        sy = 24 if 13 <= x <= 18 else 23
        robe.put(x, sy, S[6] if x <= 14 else (S[5] if x <= 16 else S[3]))
        robe.put(x, sy + 1, S[2] if x <= 16 else S[1])

    # Serene carved sandstone face details under jar overhang shadow
    robe.hline(13, 18, 14, S[2])
    robe.hline(13, 15, 15, S[4])
    robe.hline(16, 18, 15, S[3])
    robe.put(13, 16, S[5])
    robe.put(14, 16, S[1])  # Left eye
    robe.put(15, 16, S[5])  # Nose bridge
    robe.put(16, 16, S[4])
    robe.put(17, 16, S[1])  # Right eye
    robe.put(18, 16, S[2])
    robe.put(13, 17, S[5])
    robe.put(14, 17, S[5])
    robe.put(15, 17, S[6])  # Nose tip catchlight
    robe.put(16, 17, S[4])
    robe.put(17, 17, S[3])
    robe.hline(14, 16, 18, S[4])
    robe.put(17, 18, S[3])
    robe.hline(14, 17, 19, S[2])  # Chin shadow over neck

    robe.blit_to(img)

    # 4. Wide water jar balanced on her head (y=2..14, x=6..25, 20px wide, clear 3/4 top mouth!)
    jar = Layer(w, h)
    # Woven/carved head-cushion pad at y=13
    jar.rect(11, 12, 20, 13, J[3])
    # Wide rounded belly (y=6..12, x=6..25)
    for y in range(6, 13):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 8.8) / 3.9
            if dx * dx + dy * dy <= 1.0:
                d_light = (x - 10.0) * 0.35 + (y - 7.0) * 0.45
                if d_light < 1.0:
                    col = J[6]
                elif d_light < 2.4:
                    col = J[5]
                elif d_light < 4.2:
                    col = J[4]
                elif d_light < 5.8:
                    col = J[3]
                else:
                    col = J[2]
                jar.put(x, y, col)

    # Wide flared 3/4 top rim ellipse (y=2..8, x=8..23)
    for y in range(2, 9):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.9
            dy = (y - 5.0) / 3.3
            if dx * dx + dy * dy <= 1.0:
                jar.put(x, y, J[5] if x < 15 else (J[4] if x < 19 else J[3]))

    jar.auto_outline(J[0])

    # Carved decorative band & front lip separation on wide jar
    for x in range(8, 24):
        if (x, 10) in jar.px and jar.px[(x, 10)] != J[0]:
            jar.put(x, 10, J[2] if x < 18 else J[1])
        if (x, 11) in jar.px and jar.px[(x, 11)] != J[0] and x % 2 == 0:
            jar.put(x, 11, J[5] if x < 15 else (J[4] if x < 20 else J[2]))
    # Twisted head-ring texture at y=13
    for x in range(12, 20):
        jar.put(x, 13, J[4] if x % 2 == 0 else J[2])
    jar.hline(12, 19, 14, J[0])

    # Front rim lip highlight & neck undercut shadow (y=7..9)
    for x in range(9, 23):
        dy_front = 5.0 + 2.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 7.5) ** 2))
        fy = int(round(dy_front))
        if (x, fy) in jar.px and jar.px[(x, fy)] != J[0]:
            jar.put(x, fy, J[6] if x < 15 else (J[5] if x < 19 else J[3]))
        if (x, fy + 1) in jar.px and jar.px[(x, fy + 1)] != J[0]:
            jar.put(x, fy + 1, J[2] if x < 17 else J[1])

    # Rainwater filling the wide 3/4 elliptical top opening (x=10..21, y=3..7)
    for y in range(3, 8):
        for x in range(10, 22):
            dx = (x - 15.5) / 6.1
            dy = (y - 5.1) / 2.05
            if dx * dx + dy * dy <= 1.0:
                if y == 3 or (y == 4 and x < 15):
                    wcol = W[1] if x < 14 else W[2]
                elif y == 4:
                    wcol = W[3]
                elif y == 5:
                    wcol = W[4]
                else:
                    wcol = W[5]
                jar.put(x, y, wcol)
    # Sparkling horizontal water-surface ripple highlights
    jar.hline(12, 16, 5, W[6])
    jar.put(11, 5, W[5])
    jar.hline(16, 19, 6, W[6])
    jar.put(15, 6, W[5])

    jar.blit_to(img)

    # 5. Raised sandstone arm (viewer's left) bending outward and reaching up to steady the wide jar
    arm = Layer(w, h)
    # Upper arm extending from left shoulder (10,19) out to bent elbow (4..7, 15..17)
    arm.poly([(11, 18), (11, 20), (6, 19), (4, 17), (5, 15), (9, 17)], S[4])
    # Forearm rising from bent elbow (4..7, 16) up to hand cupping left rim/shoulder of jar (6..9, 7..10)
    arm.poly([(4, 17), (4, 12), (6, 8), (9, 7), (9, 10), (7, 12), (7, 17)], S[5])

    for (x, y) in list(arm.px.keys()):
        if y >= 17:
            # Upper arm shading
            arm.put(x, y, S[5] if y <= 18 else S[3])
        else:
            # Raised forearm & steadying hand shading (top-left sunlight)
            arm.put(x, y, S[6] if x <= 5 else (S[5] if x <= 7 else S[4]))

    arm.auto_outline(S[0])
    # Seamless join at left shoulder into draped sandstone bodice
    arm.put(10, 18, S[5])
    arm.put(10, 19, S[5])
    arm.put(11, 19, S[5])
    arm.put(10, 20, S[4])
    arm.put(11, 20, S[4])
    # Crisp sunlit forearm ridge & fingers steadying the jar's upper shoulder/rim
    for fy in range(12, 17):
        arm.put(5, fy, S[6])
        arm.put(6, fy, S[4])
    arm.put(6, 10, S[6])
    arm.put(7, 10, S[5])
    arm.put(7, 9, S[6])
    arm.put(8, 9, S[4])
    arm.put(7, 8, S[6])
    arm.put(8, 8, S[5])

    arm.blit_to(img)
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bronze-pelican-statue", (32, 32), draw_bronze_pelican_statue()),
        ("fa-temple-rice-paddle-drum", (32, 32), draw_temple_rice_paddle_drum()),
        ("fa-rain-vessel-statue", (32, 48), draw_rain_vessel_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()