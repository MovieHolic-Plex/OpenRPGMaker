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


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def hline(self, x0, x1, y, col):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x, y0, y1, col):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def ellipse_points(self, cx, cy, rx, ry):
        pts = set()
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
        return pts

    def fill_mask_with_outline(self, pts, outline_col, shade_fn):
        for x, y in pts:
            is_edge = (
                (x - 1, y) not in pts
                or (x + 1, y) not in pts
                or (x, y - 1) not in pts
                or (x, y + 1) not in pts
            )
            if is_edge:
                self.px(x, y, outline_col)
            else:
                self.px(x, y, shade_fn(x, y))

    def stamp(self, ox, oy, rows, cmap):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in cmap:
                    self.px(ox + dx, oy + dy, cmap[ch])


def draw_mallet_head(c, x0, y0, w, h, ramp, end_ramp, stripe_ramp, stripe_x_offset):
    pts = set()
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if (x in (x0, x0 + w - 1)) and (y in (y0, y0 + h - 1)):
                continue
            pts.add((x, y))

    def shade(x, y):
        rx = x - x0
        ry = y - y0
        if rx <= 2:
            if ry <= 2:
                return end_ramp[6] if len(end_ramp) > 6 else end_ramp[5]
            if ry <= 4:
                return end_ramp[5]
            return end_ramp[3]
        if rx == 3:
            return ramp[2] if ry >= 4 else ramp[4]
        if stripe_x_offset <= rx <= stripe_x_offset + 1:
            if ry <= 2:
                return stripe_ramp[5]
            if ry <= 4:
                return stripe_ramp[4]
            return stripe_ramp[2]
        if ry == 1:
            return ramp[6] if len(ramp) > 6 else ramp[5]
        if ry <= 3:
            return ramp[5] if rx < w - 3 else ramp[4]
        if ry == 4:
            return ramp[4] if rx < w - 3 else ramp[3]
        if ry == 5:
            return ramp[3] if rx < w - 3 else ramp[2]
        return ramp[2]

    c.fill_mask_with_outline(pts, ramp[0], shade)
    c.px(x0 + 4, y0 + 1, ramp[6] if len(ramp) > 6 else ramp[5])
    c.px(x0 + 5, y0 + 1, ramp[6] if len(ramp) > 6 else ramp[5])


def build_daisy_croquet_mallet_cart():
    c = SpriteCanvas(32, 48)
    asph = PAL["asphalt"]
    grn = PAL["green"]
    fol = PAL["foliage"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    yel = PAL["yellow"]
    ora = PAL["orange"]
    red = PAL["red"]
    wht = PAL["white"]

    # Soft stepped opaque contact shadow
    for x, y in c.ellipse_points(16.0, 43.8, 12.2, 2.7):
        c.px(x, y, asph[1])
    for x, y in c.ellipse_points(16.5, 43.8, 8.8, 1.7):
        c.px(x, y, asph[0])
    for x, y in c.ellipse_points(23.0, 43.8, 5.2, 1.9):
        c.px(x, y, asph[0])

    # Far-side daisy wheel petals peeking on lower-left
    far_wheel = [
        "..oo.",
        ".oMMo",
        ".oSSo",
        "..oo.",
        ".oSSo",
        ".oDDo",
        "..oo.",
    ]
    c.stamp(2, 32, far_wheel, {"o": wht[0], "M": wht[4], "S": wht[3], "D": wht[2]})

    # Wooden rear push-handle bar on upper-left of cart
    handle_rows = [
        ".oooo..",
        "oLLLLo.",
        "oMo..oo",
        ".oo..oM",
    ]
    c.stamp(2, 15, handle_rows, {"o": wd[0], "L": ced[5], "M": wd[4]})

    # Cart upper rim back half & dark interior mouth (drawn behind mallet shafts)
    rim_pts = c.ellipse_points(15.0, 19.8, 9.6, 3.6)
    c.fill_mask_with_outline(
        rim_pts,
        grn[0],
        lambda x, y: grn[5] if (x < 13 and y < 19) else (grn[4] if y < 20 else grn[3]),
    )
    mouth_pts = c.ellipse_points(15.0, 20.0, 7.6, 2.2)
    for x, y in mouth_pts:
        c.px(x, y, fol[0] if y <= 20 else grn[1])
    c.vline(14, 18, 21, grn[1])
    c.vline(15, 18, 21, grn[2])

    # Left upright chunky T-shaped mallet (taller)
    for y in range(8, 22):
        c.px(7, y, wd[0])
        c.px(8, y, ced[5])
        c.px(9, y, ced[3])
        c.px(10, y, wd[0])
    c.hline(8, 9, 8, yel[4])
    c.hline(8, 9, 9, yel[2])
    draw_mallet_head(c, 3, 1, 12, 8, wd, ced, red, 8)

    # Right upright chunky T-shaped mallet (stepped lower-right for 3/4 depth)
    for y in range(12, 22):
        c.px(19, y, flw[0])
        c.px(20, y, ced[6])
        c.px(21, y, flw[3])
        c.px(22, y, flw[0])
    c.hline(20, 21, 12, yel[4])
    c.hline(20, 21, 13, yel[2])
    draw_mallet_head(c, 16, 5, 12, 8, flw, ced, yel, 8)

    # Narrow green cart main body (3/4 front plane + shaded right side plane)
    body_pts = set()
    for y in range(21, 41):
        x_left = 6 if y < 24 else 7
        x_right = 24 if y < 24 else 23
        if y == 40:
            x_left, x_right = 8, 22
        for x in range(x_left, x_right + 1):
            body_pts.add((x, y))

    def cart_body_shade(x, y):
        if y <= 22:
            return grn[5] if x < 15 else grn[4]
        if y == 23:
            return grn[2] if x >= 18 else grn[4]
        if x == 8:
            return grn[4]
        if x < 17:
            return grn[3] if y < 37 else grn[2]
        if x == 17:
            return grn[4] if y < 35 else grn[3]
        if x <= 20:
            return grn[2]
        return grn[1]

    c.fill_mask_with_outline(body_pts, grn[0], cart_body_shade)

    # Redraw crisp front rolled rim lip overlapping the mallet shafts
    for x in range(6, 25):
        dy = int(round(1.8 * math.sin(math.pi * (x - 6) / 18.0)))
        ry = 21 + dy
        c.px(x, ry - 1, grn[0])
        c.px(x, ry, grn[5] if x < 16 else grn[4])
        c.px(x, ry + 1, grn[4] if x < 15 else grn[3])
        c.px(x, ry + 2, grn[1] if x >= 18 else grn[2])
    c.px(6, 21, grn[0])
    c.px(24, 21, grn[0])
    # Brass corner rivets on cart collar
    c.px(8, 24, yel[4])
    c.px(17, 25, yel[4])
    c.px(22, 24, yel[3])

    # Small front resting stand leg under pocket
    c.rect(8, 40, 11, 43, wd[0])
    c.px(9, 41, wd[4])
    c.px(10, 41, wd[3])
    c.px(9, 42, wd[3])
    c.px(10, 42, wd[2])

    # Pocket dark interior lip before ball
    c.hline(6, 15, 29, grn[0])
    c.hline(7, 14, 30, fol[0])

    # Plump yellow croquet ball nestled inside front pocket
    ball_pts = c.ellipse_points(10.5, 28.5, 4.3, 4.3)

    def ball_shade(x, y):
        dist = math.hypot(x - 9.2, y - 26.8)
        if dist < 1.3:
            return yel[5]
        if dist < 2.8:
            return yel[4]
        if dist < 4.2:
            return yel[3]
        return yel[2]

    c.fill_mask_with_outline(ball_pts, yel[0], ball_shade)
    c.px(9, 26, yel[5])

    # Bulging front pocket overlapping lower part of the yellow ball
    pocket_pts = set()
    for y in range(30, 41):
        for x in range(5, 17):
            if y == 30 and 7 <= x <= 14:
                continue
            if y == 40 and x in (5, 6, 15, 16):
                continue
            if y == 39 and x in (5, 16):
                continue
            pocket_pts.add((x, y))

    def pocket_shade(x, y):
        if y == 31 and 7 <= x <= 14:
            return grn[5] if x <= 11 else grn[4]
        if x <= 7 and y <= 36:
            return grn[4]
        if x >= 14 or y >= 38:
            return grn[2] if x < 15 else grn[1]
        return grn[3]

    c.fill_mask_with_outline(pocket_pts, grn[0], pocket_shade)
    # Pocket top rim highlight & subtle stitch dots
    c.px(6, 30, grn[5])
    c.hline(7, 11, 31, grn[5])
    c.hline(12, 14, 31, grn[4])
    for sy in (33, 35, 37):
        c.px(7, sy, grn[4])
        c.px(14, sy, grn[1])

    # Large white daisy wheel mounted on the cart side (with 3/4 back-rim depth)
    daisy_rows = [
        "......ooo......",
        "..oo.oLLLo.oo..",
        ".oLLooLLLooWWo.",
        ".oLLWDWWWDWWMo.",
        "..oLWMWMWWMMo..",
        ".ooDMWbbbMMSoo.",
        "oLLWWbYYYbWMSSo",
        "oLLWWbYygbMMSSo",
        "oLWWMbgyabMSSSo",
        ".ooDMSbbbSDSoo.",
        "..oMWMSMSSSMo..",
        ".oMWWDSSSDSSSo.",
        ".oMMooSSSooSSo.",
        "..oo.oSSSo.oo..",
        "......ooo......",
    ]
    # 1px 3/4 wheel tire depth behind upper-left of daisy wheel
    c.stamp(
        15,
        28,
        daisy_rows,
        {
            "o": wht[0],
            "L": wht[2],
            "W": wht[2],
            "M": wht[1],
            "S": wht[1],
            "D": wht[0],
            "b": yel[0],
            "Y": yel[2],
            "y": yel[2],
            "g": yel[1],
            "a": ora[2],
        },
    )
    c.stamp(
        16,
        29,
        daisy_rows,
        {
            "o": wht[0],
            "L": wht[6],
            "W": wht[5],
            "M": wht[4],
            "S": wht[3],
            "D": wht[1],
            "b": yel[0],
            "Y": yel[5],
            "y": yel[4],
            "g": yel[3],
            "a": ora[3],
        },
    )

    return c.img


def draw_twig_leg(c, nodes, spurs, wd):
    pts = set()
    for i in range(len(nodes) - 1):
        x0, y0 = nodes[i]
        x1, y1 = nodes[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + (x1 - x0) * t))
            py = int(round(y0 + (y1 - y0) * t))
            for dx in (-1, 0, 1):
                for dy in (-1, 0):
                    pts.add((px + dx, py + dy))
            pts.add((px, py + 1))

    def leg_shade(x, y):
        if (x - 1, y) not in pts or (x, y - 1) not in pts:
            return wd[5]
        if (x + 1, y) not in pts:
            return wd[2]
        return wd[4] if x < 16 else wd[3]

    c.fill_mask_with_outline(pts, wd[0], leg_shade)
    for sx0, sy0, sx1, sy1 in spurs:
        c.px(sx0, sy0, wd[4])
        c.px(sx1, sy1, wd[0])
        c.px(sx0, sy0 - 1, wd[0])
        c.px(sx0, sy0 + 1, wd[0])


def build_pear_bellows_camera():
    c = SpriteCanvas(32, 48)
    asph = PAL["asphalt"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    wd = PAL["wood"]
    dwd = PAL["darkwood"]
    cha = PAL["cha"]
    yel = PAL["yellow"]
    gls = PAL["glass"]
    wht = PAL["white"]

    # Soft stepped opaque contact shadow under the three twig legs
    for x, y in c.ellipse_points(15.5, 43.0, 12.2, 3.0):
        c.px(x, y, asph[1])
    for cx, cy, rx, ry in ((5.0, 44.5, 3.2, 1.5), (15.0, 41.5, 3.0, 1.4), (26.5, 44.5, 3.2, 1.5)):
        for x, y in c.ellipse_points(cx, cy, rx, ry):
            c.px(x, y, asph[1])
    for x, y in c.ellipse_points(15.5, 43.0, 8.2, 1.8):
        c.px(x, y, asph[0])
    for cx, cy in ((5, 44), (15, 41), (26, 44)):
        c.hline(cx - 1, cx + 1, cy, asph[0])

    # Three crooked wooden twig tripod legs (rear leg first, then front-left and front-right)
    draw_twig_leg(c, [(15, 30), (14, 36), (15, 41)], [(13, 36, 12, 35)], dwd)
    draw_twig_leg(c, [(10, 30), (7, 36), (4, 44)], [(5, 36, 3, 35)], wd)
    draw_twig_leg(c, [(20, 30), (24, 37), (27, 44)], [(26, 37, 28, 36)], wd)

    # Wooden tripod mounting plate under pear base
    plate_pts = c.ellipse_points(14.5, 30.2, 5.8, 2.2)
    c.fill_mask_with_outline(
        plate_pts, wd[0], lambda x, y: wd[5] if x < 13 else (wd[4] if x < 17 else wd[2])
    )

    # Pear-shaped green camera body
    pear_spans = {
        6: (11, 17),
        7: (10, 18),
        8: (9, 19),
        9: (9, 19),
        10: (9, 19),
        11: (8, 20),
        12: (8, 20),
        13: (7, 21),
        14: (7, 21),
        15: (6, 22),
        16: (5, 23),
        17: (5, 23),
        18: (4, 24),
        19: (4, 24),
        20: (4, 24),
        21: (4, 24),
        22: (4, 24),
        23: (4, 24),
        24: (5, 23),
        25: (5, 23),
        26: (6, 22),
        27: (7, 21),
        28: (8, 20),
        29: (10, 18),
    }
    pear_pts = set()
    for y, (x0, x1) in pear_spans.items():
        for x in range(x0, x1 + 1):
            pear_pts.add((x, y))

    def pear_shade(x, y):
        # Top plane crown & stem dimple (y = 7..14)
        if 7 <= y <= 9 and 12 <= x <= 16:
            return fol[2] if x <= 14 else fol[4]
        d_top = math.hypot((x - 10.5) * 0.9, (y - 10.0) * 1.1)
        d_belly = math.hypot((x - 9.5) * 0.85, (y - 19.0) * 0.95)
        d = min(d_top, d_belly * 0.95)
        if d < 3.0:
            return fol[6]
        if d < 6.2:
            return fol[5]
        if d < 9.5:
            return fol[4]
        if d < 12.2:
            return fol[3]
        if d < 14.5:
            return fol[2]
        return fol[1]

    c.fill_mask_with_outline(pear_pts, fol[0], pear_shade)

    # Organic pear speckles and top-left glossy fruit highlight
    c.px(10, 8, fol[6])
    c.px(11, 8, fol[6])
    c.px(7, 18, fol[6])
    c.px(7, 19, fol[6])
    for sx, sy, scol in ((8, 15, mos[4]), (6, 22, fol[3]), (9, 25, fol[2]), (16, 11, mos[4]), (11, 13, fol[6])):
        c.px(sx, sy, scol)

    # Tiny brass shutter button on upper-left pear shoulder
    c.rect(7, 11, 9, 12, yel[0])
    c.px(8, 11, yel[5])
    c.px(8, 12, yel[3])

    # Curved brown pear stem on top
    stem_rows = [
        "...ooo.",
        "..oLLPo",
        ".oLLMo.",
        ".oLMo..",
        "oLMo...",
        "oLMo...",
        "oMMo...",
        ".oo....",
    ]
    c.stamp(13, 1, stem_rows, {"o": wd[0], "L": wd[5], "P": wd[6], "M": wd[3]})

    # Short square accordion bellows stepping forward-right in 3/4 top-down view
    pleat_boxes = [
        (10, 16, 23, 29, True),
        (11, 17, 23, 30, False),
        (11, 18, 24, 31, True),
        (12, 19, 24, 32, False),
        (12, 20, 25, 33, True),
    ]
    for x0, y0, x1, y1, is_ridge in pleat_boxes:
        c.rect(x0, y0, x1, y1, cha[0])
        top_c = cha[5] if is_ridge else cha[2]
        left_c = cha[4] if is_ridge else cha[1]
        right_c = cha[3] if is_ridge else cha[1]
        c.hline(x0 + 1, x1 - 1, y0 + 1, top_c)
        c.vline(x0 + 1, y0 + 1, y1 - 1, left_c)
        c.vline(x1 - 1, y0 + 2, y1 - 1, right_c)

    # Square front lens-board standard (14x14 square: x=12..25, y=21..34)
    fx0, fy0, fx1, fy1 = 12, 21, 25, 34
    c.rect(fx0, fy0, fx1, fy1, dwd[0])
    c.rect(fx0 + 1, fy0 + 1, fx1 - 1, fy1 - 1, cha[3])
    c.hline(fx0 + 1, fx1 - 1, fy0 + 1, cha[5])
    c.vline(fx0 + 1, fy0 + 1, fy1 - 1, cha[4])
    c.hline(fx0 + 2, fx1 - 1, fy1 - 1, cha[1])
    c.vline(fx1 - 1, fy0 + 2, fy1 - 1, cha[1])

    # Brass L-brackets on all 4 corners to accentuate the square bellows front
    for bx, by, dx, dy in ((fx0 + 1, fy0 + 1, 1, 1), (fx1 - 1, fy0 + 1, -1, 1), (fx0 + 1, fy1 - 1, 1, -1), (fx1 - 1, fy1 - 1, -1, -1)):
        col = yel[5] if (dx == 1 and dy == 1) else (yel[4] if dy == 1 or dx == 1 else yel[2])
        c.px(bx, by, col)
        c.px(bx + dx, by, col)
        c.px(bx, by + dy, col)

    # Broad round brass lens barrel (3/4 top rim + front bezel)
    barrel_back = c.ellipse_points(18.5, 27.2, 5.4, 5.4)
    c.fill_mask_with_outline(
        barrel_back,
        yel[0],
        lambda x, y: yel[5] if (x + y < 44) else (yel[4] if x < 20 else yel[2]),
    )
    barrel_front = c.ellipse_points(18.5, 28.0, 5.3, 5.3)
    c.fill_mask_with_outline(
        barrel_front,
        yel[0],
        lambda x, y: yel[5] if (x < 18 and y < 27) else (yel[4] if (x + y < 47) else (yel[3] if y < 31 else yel[1])),
    )

    # Broad round optical glass lens aperture
    lens_pts = c.ellipse_points(18.5, 28.0, 3.9, 3.9)

    def lens_shade(x, y):
        if x >= 19 and y >= 29 and (x + y >= 49):
            return gls[5]
        if x + y >= 47:
            return gls[3]
        if x + y <= 44:
            return gls[1]
        return gls[2]

    c.fill_mask_with_outline(lens_pts, gls[0], lens_shade)
    # Crisp optical specular highlight glint
    c.px(16, 26, wht[6])
    c.px(17, 26, gls[6])
    c.px(16, 27, gls[6])
    c.px(20, 30, gls[5])

    return c.img


def draw_cork_foot(c, x0, y0, w, h, ced):
    pts = set()
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y == y0 + h - 1 and x in (x0, x0 + w - 1):
                continue
            pts.add((x, y))

    def foot_shade(x, y):
        rx = x - x0
        if rx == 1:
            return ced[5] if y < y0 + h - 2 else ced[4]
        if rx == 2:
            return ced[4] if y < y0 + h - 2 else ced[3]
        return ced[2]

    c.fill_mask_with_outline(pts, ced[0], foot_shade)


def draw_plugged_buttonhole(c, x0, y0, nav, blu, ced):
    hole_rows = [
        ".DD.",
        "DCcB",
        "DckB",
        ".BB.",
    ]
    c.stamp(
        x0,
        y0,
        hole_rows,
        {
            "D": nav[0],
            "B": blu[0],
            "C": ced[6],
            "c": ced[4],
            "k": ced[2],
        },
    )


def build_fairy_button_washboard():
    c = SpriteCanvas(32, 32)
    asph = PAL["asphalt"]
    blu = PAL["blue"]
    nav = PAL["navy"]
    ced = PAL["cedar"]
    yel = PAL["yellow"]

    # Soft stepped opaque contact shadow on ground
    for x, y in c.ellipse_points(15.5, 27.5, 13.0, 2.8):
        c.px(x, y, asph[1])
    for cx, cy in ((5.5, 26.2), (11.5, 29.0), (19.5, 29.0), (25.5, 26.2)):
        for x, y in c.ellipse_points(cx, cy, 2.8, 1.4):
            c.px(x, y, asph[1])
    for x, y in c.ellipse_points(15.5, 27.4, 9.8, 1.7):
        c.px(x, y, asph[0])
    for cx, cy in ((6, 26), (11, 29), (20, 29), (25, 26)):
        c.hline(cx - 1, cx + 1, cy, asph[0])

    # Four round cork feet protruding underneath the blue button basin
    draw_cork_foot(c, 4, 21, 4, 6, ced)
    draw_cork_foot(c, 24, 21, 4, 6, ced)
    draw_cork_foot(c, 10, 24, 4, 6, ced)
    draw_cork_foot(c, 18, 24, 4, 6, ced)

    # Broad blue button basin exterior side wall + top oval rim
    top_pts = c.ellipse_points(15.5, 15.0, 14.5, 8.0)
    bot_pts = c.ellipse_points(15.5, 17.6, 14.5, 8.0)
    basin_pts = set(top_pts) | set(bot_pts)
    for x, y in list(top_pts):
        for ey in range(y, y + 4):
            basin_pts.add((x, ey))

    inner_pts = c.ellipse_points(15.5, 15.3, 11.3, 5.7)

    def basin_shade(x, y):
        # Front/side exterior wall below the top button rim
        if (x, y) not in top_pts:
            if x < 8:
                return blu[3]
            if x < 18:
                return blu[2]
            return blu[1]
        # Top raised button rim
        if (x, y) not in inner_pts:
            if x < 14 and y < 13:
                return blu[5]
            if x + y < 31:
                return blu[4]
            if x > 22 and y > 16:
                return blu[2]
            return blu[3]
        # Recessed button dish interior wall & floor (inverted inner bevel shading)
        if (x, y - 1) not in inner_pts or (x - 1, y) not in inner_pts:
            if x < 19 and y < 16:
                return blu[0] if (y <= 11 and x < 15) else blu[1]
        if (x, y - 2) not in inner_pts and y <= 13 and x < 20:
            return blu[1]
        if (x, y + 1) not in inner_pts or (x + 1, y) not in inner_pts:
            if x > 13 and y > 15:
                return blu[4]
        return blu[3] if (x > 14 and y > 15) else blu[2]

    c.fill_mask_with_outline(basin_pts, blu[0], basin_shade)

    # Crisp rim separation highlight along the lower front lip of the button top plane
    for x in range(3, 29):
        top_ys = [y for (px, y) in top_pts if px == x]
        if top_ys:
            ym = max(top_ys)
            if (x, ym + 1) in basin_pts:
                c.px(x, ym, blu[4] if x < 18 else blu[3])
                c.px(x, ym + 1, blu[1] if x >= 17 else blu[2])

    # Four dark buttonholes on the basin floor plugged from underneath by the round corks
    draw_plugged_buttonhole(c, 4, 13, nav, blu, ced)
    draw_plugged_buttonhole(c, 24, 13, nav, blu, ced)
    draw_plugged_buttonhole(c, 10, 17, nav, blu, ced)
    draw_plugged_buttonhole(c, 18, 17, nav, blu, ced)

    # Subtle contact shadow cast by the leaning washboard inside the basin floor
    c.hline(10, 21, 15, blu[1])
    c.hline(11, 20, 16, blu[1])

    # Corrugated brass washboard leaning inside the back of the button basin
    # Shows 3/4 top plane of header block (y=1..3), 3/4 right side edge (x=20), and corrugated brass plate
    wb_rows = [
        ".oooooooooo.",
        "oLLLLLLLLMMo",
        "oHHHHMMMMDSo",
        "oLBBBBBBMDSo",
        "oLddddddMDSo",
        "oLHHLLMMMDSo",
        "oLggggggMDSo",
        "oLLHHLMMMDSo",
        "oLggggggMDSo",
        "oLLLHHLMMDSo",
        "oLggggggMDSo",
        "oLLLLHHLMDSo",
        "oLddddddMDSo",
        "oLMo....oDSo",
        ".oo......oo.",
    ]
    c.stamp(
        10,
        1,
        wb_rows,
        {
            "o": yel[0],
            "H": yel[5],
            "L": yel[4],
            "M": yel[3],
            "B": yel[3],
            "D": yel[2],
            "S": yel[1],
            "d": yel[1],
            "g": yel[1],
        },
    )
    # Extra metallic gleam & ridge depth on the brass washboard
    c.px(13, 4, yel[4])
    c.px(14, 4, yel[4])
    for gy in (7, 9, 11):
        c.px(12, gy, yel[2])
        c.px(17, gy, yel[2])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-daisy-croquet-mallet-cart", (32, 48), build_daisy_croquet_mallet_cart()),
        ("fa-pear-bellows-camera", (32, 48), build_pear_bellows_camera()),
        ("fa-fairy-button-washboard", (32, 32), build_fairy_button_washboard()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()