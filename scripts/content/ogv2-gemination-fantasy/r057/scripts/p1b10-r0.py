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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img.putpixel((ix, iy), col)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.img.getpixel((ix, iy))
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        lo, hi = min(int(x1), int(x2)), max(int(x1), int(x2))
        for x in range(lo, hi + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        lo, hi = min(int(y1), int(y2)), max(int(y1), int(y2))
        for y in range(lo, hi + 1):
            self.px(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(min(int(y1), int(y2)), max(int(y1), int(y2)) + 1):
            self.hline(x1, x2, y, col)


def inner_border(mask):
    border = set()
    for x, y in mask:
        if (x - 1, y) not in mask or (x + 1, y) not in mask or (x, y - 1) not in mask or (x, y + 1) not in mask:
            border.add((x, y))
    return border


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


# ---------------------------------------------------------------------------
# Sprite 1: fa-market-flower-butter-board (32x16)
# ---------------------------------------------------------------------------
def build_butter_flower_masks(cx, cy, cut_front=False):
    top_spans = {
        -4: [(-3, -1), (1, 3)],
        -3: [(-4, 4)],
        -2: [(-3, 3)],
        -1: [(-5, 5)],
        0: [(-5, 5)],
        1: [(-3, 3)],
        2: [(-3, 3)],
        3: [(-2, 2)],
    }
    top_mask = set()
    for dy, spans in top_spans.items():
        if cut_front and dy >= 1:
            continue
        for x0, x1 in spans:
            for dx in range(x0, x1 + 1):
                top_mask.add((cx + dx, cy + dy))

    if cut_front:
        for dx in (-4, 4):
            top_mask.add((cx + dx, cy))

    full_mask = set()
    for x, y in top_mask:
        full_mask.add((x, y))
        full_mask.add((x, y + 1))
        full_mask.add((x, y + 2))

    cut_mask = set()
    if cut_front:
        for dx in range(-3, 4):
            for dy in range(1, 5):
                full_mask.add((cx + dx, cy + dy))
                if dy in (1, 2, 3):
                    cut_mask.add((cx + dx, cy + dy))

    return top_mask, full_mask, cut_mask


def draw_butter_flower(c, cx, cy, cut_front=False):
    yel = P["yellow"]
    crm = P["cream"]
    top_mask, full_mask, cut_mask = build_butter_flower_masks(cx, cy, cut_front=cut_front)
    border = inner_border(full_mask)

    for x, y in full_mask:
        if (x, y) in border:
            c.px(x, y, yel[0])
            continue

        dx = x - cx
        dy = y - cy

        if cut_front and (x, y) in cut_mask:
            if dy == 1:
                c.px(x, y, crm[6] if dx <= 1 else yel[5])
            else:
                if dx <= -1:
                    c.px(x, y, crm[6] if (dx == -3 and dy == 2) else crm[5])
                elif dx <= 1:
                    c.px(x, y, yel[5])
                else:
                    c.px(x, y, yel[4])
            continue

        if (x, y) in top_mask:
            if dx <= 0 and dy <= -1:
                col = yel[5] if (dy <= -3 or dx <= -4) else yel[4]
            elif dx >= 3 or dy >= 2:
                col = yel[3]
            else:
                col = yel[4]
            c.px(x, y, col)
        else:
            if dx < -1:
                c.px(x, y, yel[2])
            elif dx <= 1:
                c.px(x, y, yel[2])
            else:
                c.px(x, y, yel[1])

    # Sculpted scalloped petal creases & central butter dimple
    c.px(cx, cy - 1, yel[1])
    c.px(cx - 1, cy - 1, yel[2])
    c.px(cx, cy - 2, crm[6])
    c.px(cx - 2, cy - 2, yel[3])
    c.px(cx + 2, cy - 2, yel[3])
    c.px(cx - 3, cy, yel[3])
    c.px(cx + 3, cy, yel[2])
    c.px(cx - 2, cy - 3, yel[5])
    c.px(cx + 1, cy - 3, yel[5])

    if not cut_front:
        c.px(cx - 2, cy + 1, yel[3])
        c.px(cx + 2, cy + 1, yel[2])
        c.px(cx, cy + 1, yel[3])
    else:
        # Crisp vertical corner creases framing the flat sliced butter face
        for dy in (1, 2, 3):
            c.px(cx - 4, cy + dy, yel[2] if dy < 3 else yel[0])
            c.px(cx + 4, cy + dy, yel[1] if dy < 3 else yel[0])
        c.hline(cx - 3, cx + 3, cy + 4, yel[0])


def make_flower_butter_board():
    c = PixelCanvas(32, 16)
    kuro = P["kuro"]
    ink = P["ink"]

    # Soft opaque contact shadow beneath dark oval slate
    c.hline(5, 27, 14, kuro[0])
    c.hline(8, 25, 15, ink[0])
    c.px(4, 14, ink[0])
    c.px(28, 14, ink[0])
    c.hline(11, 22, 15, kuro[0])

    # Dark oval slate top plane + 2px chipped front thickness
    slate_top_spans = {
        4: (8, 23),
        5: (5, 26),
        6: (3, 28),
        7: (2, 29),
        8: (1, 30),
        9: (2, 29),
        10: (3, 28),
        11: (5, 26),
        12: (8, 23),
    }
    slate_top = set()
    for y, (x0, x1) in slate_top_spans.items():
        for x in range(x0, x1 + 1):
            slate_top.add((x, y))

    slate_full = set()
    for x, y in slate_top:
        slate_full.add((x, y))
        slate_full.add((x, y + 1))
        slate_full.add((x, y + 2))

    slate_border = inner_border(slate_full)
    slate_top_border = inner_border(slate_top)

    for x, y in slate_full:
        if (x, y) in slate_border:
            c.px(x, y, kuro[0])
        elif (x, y) in slate_top:
            if (x, y) in slate_top_border and (y <= 8 and x <= 18):
                c.px(x, y, kuro[4] if x <= 10 else kuro[3])
            elif (x, y) in slate_top_border and y >= 11:
                c.px(x, y, kuro[3] if x <= 15 else kuro[2])
            else:
                base = kuro[3] if (x + y < 20) else kuro[2]
                c.px(x, y, base)
        else:
            # Chipped vertical slate edge
            c.px(x, y, kuro[2] if x < 14 else kuro[1])

    # Subtle slate surface texture & chipped rim highlights
    c.px(6, 6, kuro[4])
    c.px(7, 5, kuro[4])
    c.px(4, 9, kuro[3])
    c.px(26, 9, kuro[1])
    c.px(24, 10, kuro[1])
    c.px(9, 13, kuro[3])
    c.px(10, 13, kuro[3])

    # Cast shadows under the three butter flowers on the slate
    c.hline(4, 13, 9, kuro[1])
    c.hline(5, 13, 10, kuro[0])
    c.hline(19, 28, 9, kuro[1])
    c.hline(20, 27, 10, kuro[0])

    # Back-left and back-right butter flowers (broad scalloped petals clear of slate edge)
    draw_butter_flower(c, 7, 4, cut_front=False)
    draw_butter_flower(c, 24, 4, cut_front=False)

    # Cast shadow under front-center flower
    c.hline(12, 21, 12, kuro[0])
    c.hline(13, 20, 13, kuro[0])

    # Front-center butter flower with one cut face showing at the front
    draw_butter_flower(c, 16, 7, cut_front=True)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-market-baguette-saddlebag (32x32)
# ---------------------------------------------------------------------------
def draw_baguette(c, x_bot, y_bot, x_top, y_top, half_w, slash_ys):
    org = P["orange"]
    crm = P["cream"]
    mask = set()
    steps = max(abs(y_bot - y_top), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        cx = x_bot + (x_top - x_bot) * t
        cy = y_bot + (y_top - y_bot) * t
        taper = 1.0 if t < 0.82 else max(0.45, 1.0 - (t - 0.82) * 2.6)
        hw = half_w * taper
        for x in range(int(math.floor(cx - hw)), int(math.ceil(cx + hw)) + 1):
            for y in range(int(math.floor(cy - 0.6)), int(math.ceil(cy + 0.6)) + 1):
                if abs(x - cx) <= hw + 0.15:
                    mask.add((x, y))

    border = inner_border(mask)
    for x, y in mask:
        if (x, y) in border:
            c.px(x, y, org[0])
            continue
        t = (y_bot - y) / max(1, (y_bot - y_top))
        cx = x_bot + (x_top - x_bot) * t
        dx = x - cx
        if dx < -0.5:
            c.px(x, y, org[4])
        elif dx <= 0.6:
            c.px(x, y, org[3])
        else:
            c.px(x, y, org[2])

    # Diagonal pale baked score slashes across the loaf crust
    for sy in slash_ys:
        t = (y_bot - sy) / max(1, (y_bot - y_top))
        cx = int(round(x_bot + (x_top - x_bot) * t))
        if (cx - 1, sy) in mask and (cx - 1, sy) not in border:
            c.px(cx - 1, sy, crm[5])
        if (cx, sy) in mask and (cx, sy) not in border:
            c.px(cx, sy, crm[6])
        if (cx, sy + 1) in mask and (cx, sy + 1) not in border:
            c.px(cx, sy + 1, org[5])
        if (cx + 1, sy + 1) in mask and (cx + 1, sy + 1) not in border:
            c.px(cx + 1, sy + 1, org[4])


def make_baguette_saddlebag():
    c = PixelCanvas(32, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    red = P["red"]
    maple = P["maple"]
    yel = P["yellow"]
    kuro = P["kuro"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under bags and central oak block
    c.hline(3, 28, 29, kuro[0])
    c.hline(2, 29, 28, ink[0])
    c.hline(4, 27, 28, kuro[0])
    c.hline(9, 22, 30, ink[0])
    c.hline(11, 20, 30, kuro[0])

    # 2. Back portion of low oak block peeking behind the saddle bridge
    c.rect(11, 9, 20, 12, wood[0])
    c.rect(12, 10, 19, 12, cedar[3])
    c.hline(12, 16, 10, cedar[4])
    c.px(14, 11, wood[4])
    c.px(17, 11, wood[3])

    # 3. Back collar & dark interior of open left red leather pocket
    c.rect(2, 12, 12, 16, maple[0])
    c.rect(3, 13, 11, 16, maple[1])
    c.hline(3, 10, 12, red[2])
    c.px(2, 12, transparent := (0, 0, 0, 0))
    c.px(2, 12, (0, 0, 0, 0))
    c.hline(3, 11, 11, maple[0])

    # 4. Three long scored loaves rising out of the left saddlebag pocket
    draw_baguette(c, 4.2, 16, 3.0, 3, 2.0, [5, 8, 11])
    draw_baguette(c, 7.3, 16, 7.0, 1, 2.1, [3, 6, 9, 12])
    draw_baguette(c, 10.2, 16, 10.8, 4, 2.0, [6, 9, 12])

    # 5. Red leather saddle bridge straddling the low oak block
    c.rect(10, 11, 21, 16, maple[0])
    c.hline(11, 20, 12, red[4])
    c.hline(11, 16, 12, red[5])
    c.hline(11, 20, 13, red[3])
    c.hline(11, 20, 14, red[2])
    c.hline(11, 20, 15, maple[2])
    for sx in (12, 14, 16, 18, 20):
        c.px(sx, 12, red[5])
        c.px(sx, 15, red[3])

    # 6. Front portion of the low oak block (top beam + end-grain block face + base feet)
    oak_mask = set()
    for y in range(17, 29):
        for x in range(11, 21):
            oak_mask.add((x, y))
    for y in range(26, 29):
        oak_mask.add((10, y))
        oak_mask.add((21, y))
    for x in range(11, 21):
        oak_mask.add((x, 29))
    oak_border = inner_border(oak_mask)

    for x, y in oak_mask:
        if (x, y) in oak_border and y >= 17:
            c.px(x, y, wood[0])
        elif y <= 19:
            # Visible 3/4 top plane of oak block in front of leather strap
            c.px(x, y, cedar[5] if x <= 14 else (cedar[4] if x <= 17 else cedar[3]))
        elif y == 20:
            # Chamfered top-front edge of oak block
            c.px(x, y, cedar[5] if x <= 16 else cedar[4])
        else:
            # Front oak end-grain face
            if x <= 13:
                c.px(x, y, wood[4])
            elif x <= 17:
                c.px(x, y, wood[3])
            else:
                c.px(x, y, wood[2])

    # Oak wood grain lines & end-grain rings
    c.vline(14, 17, 19, cedar[3])
    c.vline(17, 17, 19, wood[4])
    c.hline(13, 17, 23, wood[4])
    c.hline(14, 16, 24, cedar[3])
    c.hline(14, 17, 25, wood[2])
    c.px(15, 24, wood[1])
    c.px(16, 24, wood[1])
    c.vline(13, 23, 26, wood[3])
    c.vline(18, 22, 27, wood[1])
    c.hline(11, 20, 17, maple[0])

    # 7. Left Red Leather Saddlebag (front pouch & rolled open mouth holding loaves)
    left_bag = set()
    for y in range(15, 29):
        for x in range(2, 13):
            if y == 15 and x in (2, 12):
                continue
            if y == 28 and x in (2, 3, 11, 12):
                continue
            if y == 27 and x in (2, 12):
                continue
            left_bag.add((x, y))

    left_border = inner_border(left_bag)
    for x, y in left_bag:
        if (x, y) in left_border:
            c.px(x, y, maple[0])
        elif y == 16:
            # Thick rolled open leather pocket rim
            c.px(x, y, red[5] if x <= 7 else red[4])
        elif y == 17:
            c.px(x, y, maple[2] if x >= 9 else red[3])
        else:
            if x <= 4:
                c.px(x, y, red[4] if y <= 23 else red[3])
            elif x <= 8:
                c.px(x, y, red[3] if y <= 21 else red[2])
            elif x <= 10:
                c.px(x, y, maple[3] if y <= 23 else maple[2])
            else:
                c.px(x, y, maple[1])

    # Slight dip in open collar + corner brass rivets & side gusset stitching
    c.hline(5, 9, 15, maple[0])
    c.hline(5, 8, 16, red[4])
    c.px(4, 18, yel[4])
    c.px(10, 18, yel[3])
    for sy in (20, 22, 24):
        c.px(4, sy, red[5])

    # 8. Right Red Leather Saddlebag (lower belly + arched top flap buckled shut)
    right_bag = set()
    for y in range(18, 29):
        for x in range(19, 30):
            if y == 28 and x in (19, 20, 28, 29):
                continue
            if y == 27 and x in (19, 29):
                continue
            right_bag.add((x, y))

    right_border = inner_border(right_bag)
    for x, y in right_bag:
        if (x, y) in right_border:
            c.px(x, y, maple[0])
        elif y <= 23:
            c.px(x, y, maple[1])
        else:
            if x <= 22:
                c.px(x, y, red[3])
            elif x <= 26:
                c.px(x, y, red[2])
            else:
                c.px(x, y, maple[2] if x == 27 else maple[1])

    # Closed top flap folded over the right pocket
    flap_mask = set()
    for y in range(11, 23):
        for x in range(19, 30):
            if y == 11 and x in (19, 20, 28, 29):
                continue
            if y == 12 and x in (19, 29):
                continue
            if y == 21 and x in (19, 29):
                continue
            if y == 22 and x in (19, 20, 28, 29):
                continue
            flap_mask.add((x, y))

    flap_border = inner_border(flap_mask)
    for x, y in flap_mask:
        if (x, y) in flap_border:
            c.px(x, y, maple[0])
        elif y <= 15:
            # 3/4 top surface of closed arched leather flap
            if x <= 23 and y <= 13:
                c.px(x, y, red[5])
            elif x <= 26:
                c.px(x, y, red[4])
            else:
                c.px(x, y, red[3])
        else:
            # Front hanging face of closed flap
            if x <= 22:
                c.px(x, y, red[3])
            elif x <= 26:
                c.px(x, y, red[2])
            else:
                c.px(x, y, maple[2])

    # Flap stitching details
    for sx in (21, 23, 26):
        c.px(sx, 16, red[4])
    c.px(21, 18, red[4])
    c.px(21, 20, red[4])

    # Vertical leather billet strap & gleaming brass buckle shutting the flap
    c.rect(24, 18, 25, 26, maple[0])
    c.px(24, 18, maple[2])
    c.px(24, 19, red[2])
    c.px(24, 25, maple[2])
    c.px(24, 26, maple[1])

    # Brass buckle (4x4 at x=23..26, y=20..23)
    c.rect(23, 20, 26, 23, yel[3])
    c.hline(23, 25, 20, yel[5])
    c.vline(23, 20, 22, yel[4])
    c.vline(26, 21, 23, yel[2])
    c.hline(24, 26, 23, yel[2])
    c.px(24, 21, yel[5])  # buckle prong
    c.px(24, 22, yel[4])
    c.px(25, 21, maple[1])
    c.px(25, 22, maple[0])
    c.hline(23, 26, 24, maple[0])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-market-cherry-handcart (48x32)
# ---------------------------------------------------------------------------
def draw_oversized_cherry(c, cx, cy, r, is_back=False):
    red = P["red"]
    maple = P["maple"]
    pink = P["pink"]
    wht = P["white"]

    mask = set()
    ir = int(math.ceil(r)) + 1
    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            if dx * dx + (dy * 1.04) ** 2 <= r * r:
                mask.add((int(round(cx)) + dx, int(round(cy)) + dy))

    border = inner_border(mask)
    for x, y in mask:
        if (x, y) in border:
            c.px(x, y, maple[0])
            continue

        nx = (x - cx) / r
        ny = (y - cy) / r
        d_light = math.hypot(nx + 0.38, ny + 0.38)

        if is_back:
            if d_light < 0.42:
                col = red[4]
            elif d_light < 0.85:
                col = red[3]
            elif d_light < 1.25:
                col = red[2]
            else:
                col = maple[1]
        else:
            if d_light < 0.28:
                col = wht[6]
            elif d_light < 0.48:
                col = pink[5] if nx < -0.2 else red[4]
            elif d_light < 0.86:
                col = red[3]
            elif d_light < 1.22:
                col = red[2]
            elif d_light < 1.48:
                col = red[1]
            else:
                col = maple[1]
        c.px(x, y, col)


def draw_wide_wheel(c, cx, cy, r, tread_w, back_only_top=None):
    stl = P["steel"]
    wood = P["wood"]
    kuro = P["kuro"]

    face_mask = set()
    ir = int(math.ceil(r))
    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            if dx * dx + dy * dy <= r * r:
                x, y = cx + dx, cy + dy
                if back_only_top is not None and y > back_only_top:
                    continue
                face_mask.add((x, y))

    # Wide 3D cylindrical tire tread extending to the right of the wheel face
    tread_mask = set()
    for x, y in face_mask:
        for tw in range(1, tread_w + 1):
            tread_mask.add((x + tw, y))

    tread_border = inner_border(tread_mask)
    for x, y in tread_mask:
        if (x, y) in face_mask:
            continue
        if (x, y) in tread_border:
            c.px(x, y, stl[0])
        else:
            dy = y - cy
            if dy < -2:
                c.px(x, y, stl[3] if not back_only_top else stl[2])
            elif dy <= 2:
                c.px(x, y, stl[2] if not back_only_top else stl[1])
            else:
                c.px(x, y, stl[1])
            if dy in (-3, 0, 3):
                c.px(x, y, wood[2] if not back_only_top else wood[1])

    face_border = inner_border(face_mask)
    for x, y in face_mask:
        dx, dy = x - cx, y - cy
        dist = math.hypot(dx, dy)
        if (x, y) in face_border and (back_only_top is None or y < back_only_top):
            c.px(x, y, stl[0])
        elif dist >= r - 1.15:
            # Outer iron rim
            c.px(x, y, stl[4] if (dx + dy < 0 and not back_only_top) else stl[2])
        elif dist >= r - 2.35:
            # Broad wooden felloe ring
            if back_only_top is not None:
                c.px(x, y, wood[3] if dx < 0 else wood[2])
            else:
                c.px(x, y, wood[6] if (dx + dy < -2) else (wood[5] if (dx + dy <= 2) else wood[3]))
        elif dist <= 1.75:
            # Protruding central wheel hub
            if dx <= 0 and dy <= 0:
                c.px(x, y, stl[6] if (dx == -1 and dy == -1) else stl[4])
            else:
                c.px(x, y, stl[2])
        else:
            # Spokes (vertical, horizontal, and 45-degree diagonals) vs dark under-cart recess
            is_spoke = (dx == 0) or (dy == 0) or (abs(dx) == abs(dy))
            if is_spoke:
                c.px(x, y, wood[5] if (dx + dy <= 0 and not back_only_top) else wood[3])
            else:
                c.px(x, y, wood[1] if y <= 23 else kuro[0])


def make_cherry_handcart():
    c = PixelCanvas(48, 32)
    grn = P["green"]
    mid = P["midori"]
    fol = P["foliage"]
    wood = P["wood"]
    cedar = P["cedar"]
    stl = P["steel"]
    maple = P["maple"]
    kuro = P["kuro"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under wide front wheel, cart frame, and prop leg
    c.hline(6, 36, 30, ink[0])
    c.hline(7, 21, 31, ink[0])
    c.hline(8, 19, 31, kuro[0])
    c.hline(7, 35, 30, kuro[0])
    c.hline(17, 35, 29, kuro[0])
    c.hline(19, 36, 28, ink[0])

    # 2. Second wheel peeking above/behind the back-left corner (two-wheeled cart)
    draw_wide_wheel(c, 11, 14, 6.1, tread_w=2, back_only_top=12)

    # 3. Back wooden handle shaft & connecting handle crossbar
    for x in range(35, 45):
        y_top = 13 if x < 40 else 12
        c.px(x, y_top - 1, wood[0])
        c.px(x, y_top, cedar[4] if x >= 41 else wood[4])
        c.px(x, y_top + 1, wood[2])
        c.px(x, y_top + 2, wood[0])
    c.vline(45, 12, 13, wood[0])
    # Crossbar linking back handle to front handle
    c.rect(42, 14, 44, 18, wood[0])
    c.vline(43, 14, 18, wood[4])

    # 4. Shallow green cart back rail, side rims, and dark tray interior
    c.rect(4, 11, 36, 18, grn[0])
    c.hline(5, 35, 12, mid[5])
    c.hline(5, 22, 12, grn[4])
    # Left 3/4 side rim
    c.rect(3, 12, 5, 18, grn[0])
    c.vline(4, 12, 17, grn[5])
    c.vline(5, 13, 17, grn[4])
    # Right 3/4 side rim
    c.rect(35, 12, 37, 18, grn[0])
    c.vline(35, 13, 17, grn[3])
    c.vline(36, 13, 17, mid[3])
    # Dark interior tray floor so no gaps appear between cherries
    c.rect(6, 13, 34, 18, mid[0])

    # 5. Mound of oversized red cherries heaped inside the shallow green cart
    back_cherries = [
        (15, 11, 3.6),
        (21, 10, 3.9),
        (27, 11, 3.6),
        (32, 13, 3.3),
    ]
    for cx, cy, r in back_cherries:
        draw_oversized_cherry(c, cx, cy, r, is_back=True)

    mid_cherries = [
        (9.5, 15, 3.7),
        (31.5, 15, 3.6),
        (17, 12, 4.2),   # Hero cherry A (left stem base)
        (25, 12, 4.2),   # Hero cherry B (right stem base)
    ]
    for cx, cy, r in mid_cherries:
        draw_oversized_cherry(c, cx, cy, r, is_back=False)

    front_cherries = [
        (13.5, 16, 3.8),
        (27.5, 16, 3.8),
        (20.8, 16, 4.1),
    ]
    for cx, cy, r in front_cherries:
        draw_oversized_cherry(c, cx, cy, r, is_back=False)

    # 6. Two joined green stems arcing cleanly above the cherry load
    left_stem = [
        (17, 10, fol[3]),
        (17, 9, fol[3]),
        (17, 8, fol[4]),
        (18, 7, fol[4]),
        (18, 6, fol[5]),
        (19, 5, fol[5]),
        (20, 4, fol[5]),
        (21, 3, fol[6]),
    ]
    right_stem = [
        (25, 10, fol[2]),
        (25, 9, fol[3]),
        (25, 8, fol[3]),
        (24, 7, fol[4]),
        (24, 6, fol[4]),
        (23, 5, fol[4]),
        (22, 4, fol[5]),
        (22, 3, fol[5]),
    ]
    apex_knot = [
        (21, 2, fol[6]),
        (22, 2, fol[4]),
        (23, 2, fol[5]),
        (21, 1, fol[6]),
        (22, 1, fol[5]),
    ]
    stem_pixels = {(x, y): col for x, y, col in (left_stem + right_stem + apex_knot)}

    # Stem attachment dimples on the two crown cherries
    c.px(16, 11, maple[1])
    c.px(17, 11, fol[0])
    c.px(18, 11, maple[1])
    c.px(24, 11, maple[1])
    c.px(25, 11, fol[0])
    c.px(26, 11, maple[1])

    for sx, sy in stem_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = sx + dx, sy + dy
            if (nx, ny) not in stem_pixels and ny <= 10:
                c.px(nx, ny, fol[0])
    for (sx, sy), col in stem_pixels.items():
        c.px(sx, sy, col)

    # 7. Shallow front green cart plank wall & iron corner brackets
    c.rect(3, 18, 37, 24, grn[0])
    # Top lip of shallow front wall (with center cherry slightly nestling over inner edge)
    c.hline(4, 18, 18, grn[5])
    c.hline(19, 29, 18, grn[4])
    c.hline(30, 36, 18, mid[5])
    # Painted green horizontal planks
    for y in (19, 20):
        c.hline(4, 27, y, grn[3])
        c.hline(28, 36, y, grn[2])
    c.hline(4, 36, 21, grn[1])  # horizontal plank seam
    for y in (22, 23):
        c.hline(4, 25, y, grn[2])
        c.hline(26, 36, y, grn[1])
    # Cast shadow zone near front-left wheel on cart body
    c.rect(17, 19, 20, 23, grn[1])
    c.vline(19, 20, 23, grn[0])
    # Steel corner brackets on front-left & front-right of shallow cart box
    c.rect(4, 19, 5, 23, stl[2])
    c.px(4, 19, stl[4])
    c.px(4, 22, stl[4])
    c.rect(35, 19, 36, 23, stl[2])
    c.px(35, 19, stl[4])
    c.px(35, 22, stl[4])
    c.vline(36, 19, 23, stl[1])

    # Let center front cherry crown overhang 1px at y=18 for lush volume
    c.hline(19, 22, 18, maple[0])
    c.hline(20, 21, 17, P["red"][1])

    # 8. Sturdy wooden prop leg & front wooden push/pull handle
    c.rect(31, 24, 34, 29, wood[0])
    c.vline(32, 25, 28, wood[5])
    c.vline(33, 25, 28, wood[3])
    c.hline(32, 33, 24, wood[2])

    for x in range(36, 47):
        y_top = 19 if x < 41 else 18
        c.px(x, y_top - 1, wood[0])
        c.px(x, y_top, cedar[5] if x >= 43 else wood[6])
        c.px(x, y_top + 1, wood[4] if x < 43 else wood[3])
        c.px(x, y_top + 2, wood[0])
    c.vline(46, 18, 19, wood[0])

    # 9. Wide spoked wheel prominently visible at the front-left corner
    draw_wide_wheel(c, 11, 24, 6.1, tread_w=3, back_only_top=None)

    return c.img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-flower-butter-board", (32, 16), make_flower_butter_board()),
        ("fa-market-baguette-saddlebag", (32, 32), make_baguette_saddlebag()),
        ("fa-market-cherry-handcart", (48, 32), make_cherry_handcart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()