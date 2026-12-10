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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0, x1, y, col):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x, y0, y1, col):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def ellipse_fill(self, cx, cy, rx, ry, col):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set_px(x, y, col)


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_icicle_wind_chimes():
    c = Canvas(32, 48)
    birch = PAL["cream"]
    kin = PAL["kinari"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["straw"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    sh = PAL["pavement"]
    ink = PAL["ink"]

    # Ground contact shadows under the two dark wooden feet and faint floor shadow droplets
    c.rect(1, 45, 7, 46, sh[0])
    c.hline(2, 6, 47, ink[0])
    c.rect(24, 45, 30, 46, sh[0])
    c.hline(25, 29, 47, ink[0])
    # Small distant drip shadows directly below the hanging pendants without touching their tips
    c.hline(8, 10, 46, sh[1])
    c.hline(14, 17, 46, sh[0])
    c.hline(21, 23, 46, sh[1])

    # Upright birch side posts (x=2..5 on left, x=26..29 on right, y=9..37)
    for px0, is_right in ((2, False), (26, True)):
        c.vline(px0, 9, 37, birch[0])
        c.vline(px0 + 3, 9, 37, birch[0])
        for y in range(9, 38):
            c.set_px(px0 + 1, y, birch[5] if not is_right else birch[4])
            c.set_px(px0 + 2, y, birch[3] if not is_right else birch[2])
        # Birch bark dark lenticel notches
        for ly in (13, 18, 24, 29, 34):
            c.set_px(px0 + 1, ly, wd[1])
            if ly % 2 == 0:
                c.set_px(px0 + 2, ly + 1, birch[0])
        # Shadow immediately under crossbar
        c.hline(px0 + 1, px0 + 2, 10, birch[2])
        c.hline(px0 + 1, px0 + 2, 11, birch[3])

    # Two dark wooden feet in 3/4 top-down view (left: x=1..6, right: x=25..30, y=35..45)
    # Pointed ends of icicles hang cleanly in the open silhouette space x=7..24 between them!
    for fx0, is_right in ((1, False), (25, True)):
        fx1 = fx0 + 5
        # Mortise collar gripping the birch post (y=35..36)
        c.hline(fx0 + 1, fx1 - 1, 35, dw[0])
        c.hline(fx0 + 1, fx1 - 1, 36, dw[4] if not is_right else dw[3])
        c.set_px(fx0, 36, dw[0])
        c.set_px(fx1, 36, dw[0])

        # Broad 3/4 top plane of the stepped wooden foot extending forward (y=37..41)
        c.rect(fx0, 37, fx1, 45, dw[0])
        for y in range(37, 42):
            for x in range(fx0 + 1, fx1):
                if y == 37:
                    col = dw[5] if (x < fx0 + 3 and not is_right) else dw[4]
                elif y <= 39:
                    col = dw[4] if x <= fx0 + 3 else dw[3]
                else:
                    col = dw[3] if x <= fx0 + 2 else dw[2]
                if is_right and col == dw[5]:
                    col = dw[4]
                c.set_px(x, y, col)
        # Front bevel edge (y=41)
        c.hline(fx0 + 1, fx0 + 3, 41, dw[5] if not is_right else dw[4])
        c.hline(fx0 + 4, fx1 - 1, 41, dw[3])
        # Front vertical face of the darkwood foot (y=42..44)
        for y in range(42, 45):
            for x in range(fx0 + 1, fx1):
                if y == 42:
                    col = dw[3] if x <= fx0 + 2 else dw[2]
                elif y == 43:
                    col = dw[2] if x <= fx0 + 3 else dw[1]
                else:
                    col = dw[1]
                c.set_px(x, y, col)
        # Wood grain detail on top & front of foot
        c.set_px(fx0 + 2, 39, dw[5])
        c.set_px(fx0 + 3, 43, dw[3])

    # Freestanding birch crossbar at top in 3/4 top-down perspective (x=1..30, y=2..10)
    # Outline of horizontal birch log
    c.hline(2, 29, 2, birch[0])
    c.hline(2, 29, 10, birch[0])
    c.vline(1, 3, 9, birch[0])
    c.vline(30, 3, 9, birch[0])

    # Top plane of birch crossbar (y=3..6, ~45% of bar height)
    for x in range(2, 30):
        c.set_px(x, 3, birch[5] if x < 24 else birch[4])
        c.set_px(x, 4, birch[6] if x < 22 else birch[5])
        c.set_px(x, 5, birch[5] if x < 25 else birch[4])
        c.set_px(x, 6, kin[4] if x < 20 else birch[3])

    # Front face of birch crossbar (y=7..9)
    for x in range(2, 30):
        c.set_px(x, 7, birch[4] if x < 20 else birch[3])
        c.set_px(x, 8, birch[3] if x < 18 else birch[2])
        c.set_px(x, 9, birch[2] if x < 14 else birch[1])

    # Left cut end-grain of birch log visible in slight 3/4 angle (x=1..3, y=3..9)
    c.vline(2, 4, 8, PAL["cedar"][5])
    c.set_px(2, 6, PAL["cedar"][3])
    c.vline(3, 4, 8, birch[0])

    # Birch bark dark horizontal lenticels across crossbar
    for lx, ly, lw in ((6, 4, 2), (12, 5, 3), (17, 3, 2), (21, 6, 2), (8, 8, 2), (16, 8, 3), (24, 7, 2)):
        c.hline(lx, lx + lw - 1, ly, wd[1] if ly >= 7 else birch[1])
    # Subtle bright bark peeling highlight bits
    c.hline(5, 7, 3, PAL["white"][6])
    c.hline(14, 15, 4, PAL["white"][6])

    # Post tenon caps & twine lashing over crossbar joints (x=3..5 and x=26..28)
    for jx in (3, 26):
        c.rect(jx, 1, jx + 2, 3, birch[0])
        c.hline(jx + 1, jx + 1, 2, birch[6])
        # Twine lashing bands
        c.vline(jx, 3, 9, st[1])
        c.vline(jx + 2, 3, 9, st[0])
        c.vline(jx + 1, 3, 6, st[4])
        c.vline(jx + 1, 7, 9, st[2])

    # Twine wraps on crossbar and hanging cords for the 3 pendants
    # Pendant X spans: Left (7..11, w=5), Center (13..18, w=6), Right (20..24, w=5)
    cords = [
        (9, 9),    # left cord x0..x1
        (15, 16),  # center double cord
        (22, 22),  # right cord
    ]
    for cx0, cx1 in cords:
        # Cord loop wrapped over the birch crossbar
        for cx in range(cx0, cx1 + 1):
            c.set_px(cx, 2, st[0])
            c.set_px(cx, 3, st[5])
            c.set_px(cx, 4, st[4])
            c.set_px(cx, 5, st[3])
            c.set_px(cx, 6, st[3])
            c.set_px(cx, 7, st[2])
            c.set_px(cx, 8, st[1])
            c.set_px(cx, 9, st[0])
            # Free hanging cord segment (y=11..13)
            c.set_px(cx, 11, st[2])
            c.set_px(cx, 12, st[3] if cx == cx0 else st[1])
            c.set_px(cx, 13, st[1])

    # Helper to draw a thick 3/4-perspective blue ice pendant
    def draw_ice_pendant(x0, x1, y_top, y_tip):
        w = x1 - x0 + 1
        taper_start = y_tip - (7 if w == 5 else 9)

        # 3/4 Top facet crown of the thick ice prism (3-4 px tall visible top plane)
        c.hline(x0 + 1, x1 - 1, y_top, gl[0])
        c.hline(x0 + 1, x1 - 1, y_top + 1, cw[5])
        c.set_px(x0, y_top + 1, gl[0])
        c.set_px(x1, y_top + 1, gl[0])
        for x in range(x0 + 1, x1):
            c.set_px(x, y_top + 2, gl[6] if x <= (x0 + x1) // 2 else bl[5])
        c.set_px(x0, y_top + 2, gl[0])
        c.set_px(x1, y_top + 2, bl[0])
        # Front rim of top bevel
        c.hline(x0 + 1, x1 - 1, y_top + 3, cw[5])
        c.set_px(x1 - 1, y_top + 3, gl[5])
        c.set_px(x0, y_top + 3, gl[0])
        c.set_px(x1, y_top + 3, bl[0])
        # Small eyelet peg where cord enters top facet center
        mid_x = (x0 + x1) // 2
        c.set_px(mid_x, y_top + 1, st[2])

        # Main vertical faceted body down to taper_start
        for y in range(y_top + 4, taper_start):
            c.set_px(x0, y, gl[0])
            c.set_px(x1, y, bl[0])
            rib = ((y - y_top) % 6 == 0)
            for x in range(x0 + 1, x1):
                rel = x - (x0 + 1)
                inner_w = w - 2
                if rel == 0:
                    col = cw[5] if rib else gl[6]
                elif rel == 1 and inner_w >= 3:
                    col = gl[5] if not rib else gl[6]
                elif rel == 2 and inner_w >= 4:
                    col = bl[4] if not rib else gl[5]
                else:
                    col = bl[3] if not rib else bl[4]
                    if x == x1 - 1:
                        col = bl[2] if not rib else gl[3]
                c.set_px(x, y, col)
            # Diagonal internal ice refraction glints
            glint_x = x0 + 1 + ((y - y_top) % max(1, (w - 2)))
            if glint_x < x1 - 1 and (y % 5 in (1, 2)):
                c.set_px(glint_x, y, cw[5])

        # Tapered pointed end silhouetted cleanly between the darkwood feet
        span_taper = max(1, y_tip - taper_start)
        for y in range(taper_start, y_tip + 1):
            t = (y - taper_start) / span_taper
            shrink = int(round(t * ((w - 1) / 2.0)))
            lx = x0 + shrink
            rx = x1 - shrink
            if lx >= rx or y == y_tip:
                tx = (x0 + x1) // 2
                c.set_px(tx, y, gl[0] if y == y_tip else bl[1])
                if y == y_tip - 1:
                    c.set_px(tx, y, gl[5])
            else:
                c.set_px(lx, y, gl[0])
                c.set_px(rx, y, bl[0])
                for x in range(lx + 1, rx):
                    if x == lx + 1:
                        c.set_px(x, y, gl[6] if y < y_tip - 2 else gl[5])
                    elif x == rx - 1:
                        c.set_px(x, y, bl[2])
                    else:
                        c.set_px(x, y, bl[4])

    # Three pendants of clearly different lengths, pointed tips between the two darkwood feet (y=35..45)
    draw_ice_pendant(7, 11, 13, 39)    # Left: medium-long (tip y=39)
    draw_ice_pendant(13, 18, 13, 44)   # Center: thickest & longest (tip y=44)
    draw_ice_pendant(20, 24, 13, 35)   # Right: shorter (tip y=35)

    return c.img


def draw_crosscut_yule_cake():
    c = Canvas(32, 16)
    birch = PAL["cream"]
    kin = PAL["kinari"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cha = PAL["cha"]
    wh = PAL["white"]
    sh = PAL["pavement"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the low birch board (y=14..15)
    c.hline(3, 29, 15, ink[0])
    c.hline(2, 30, 14, sh[0])

    # Low birch board in strict 3/4 top-down view (x=1..30, y=8..14)
    # Top plane of the birch board (y=8..11)
    c.hline(3, 28, 8, birch[0])
    c.set_px(2, 9, birch[0])
    c.set_px(29, 9, birch[0])
    c.set_px(1, 10, birch[0])
    c.set_px(30, 10, birch[0])
    c.set_px(1, 11, birch[0])
    c.set_px(30, 11, birch[0])

    for y, x0, x1 in ((9, 3, 28), (10, 2, 29), (11, 2, 29)):
        for x in range(x0, x1 + 1):
            if y == 9:
                col = birch[6] if x < 14 else birch[5]
            elif y == 10:
                col = birch[5] if x < 20 else birch[4]
            else:
                col = kin[4] if x < 18 else birch[4]
            c.set_px(x, y, col)
    # Pale birch grain lines on visible left/right ends of board top
    c.hline(3, 6, 10, birch[4])
    c.hline(26, 28, 10, birch[3])

    # Front thickness edge of the low birch board with birch bark lenticels (y=12..13, bottom outline y=14)
    c.vline(1, 12, 13, birch[0])
    c.vline(30, 12, 13, birch[0])
    c.hline(2, 29, 14, birch[0])
    for x in range(2, 30):
        c.set_px(x, 12, birch[3] if x < 18 else birch[2])
        c.set_px(x, 13, birch[2] if x < 14 else birch[1])
    # Dark birch bark dashes along the low board's natural bark front edge
    for bx in (4, 5, 11, 12, 18, 24, 25):
        c.set_px(bx, 12 if bx % 2 == 0 else 13, wd[1])

    # Cast shadow of the chocolate log cake onto the birch board top
    c.hline(5, 26, 11, birch[2])
    c.hline(6, 25, 12, birch[1])

    # Forked back/upper-left branch stub of the chocolate log cake (x=7..14, y=0..5)
    # Creates the unmistakable forked top silhouette
    c.hline(8, 12, 0, dw[0])
    c.rect(7, 1, 13, 4, dw[0])
    # Small oval angled cut end of the forked branch stub (x=7..9, y=1..3)
    c.set_px(8, 1, birch[4])
    c.set_px(8, 2, cha[6])
    c.set_px(9, 2, wd[3])
    c.set_px(8, 3, cha[5])
    # Chocolate bark on side of forked branch (x=10..13, y=1..4)
    c.hline(10, 12, 1, wh[5])  # forked white icing prong
    c.hline(9, 13, 2, wh[6])
    c.hline(10, 13, 3, wd[3])
    c.hline(11, 14, 4, dw[3])

    # Main chocolate log body lying horizontally on the board (x=4..24, y=2..11)
    # Left rounded end & cylindrical trunk (x=4..21)
    for y in range(2, 12):
        if y == 2:
            lx, rx = 6, 23
        elif y in (3, 10):
            lx, rx = 5, 22
        elif y == 11:
            lx, rx = 6, 23
        else:
            lx, rx = 4, 21

        c.set_px(lx, y, dw[0])
        for x in range(lx + 1, rx + 1):
            if y == 2:
                col = dw[0]
            elif y <= 4:
                # Upper top plane before icing overlay
                col = wd[4] if (x + y) % 3 != 0 else wd[3]
            elif y <= 6:
                # Upper-front chocolate bark ridges
                col = wd[3] if (x % 4 != 0) else wd[4]
            elif y <= 8:
                # Mid-front textured chocolate bark
                col = dw[3] if ((x + y) % 3 != 0) else wd[2]
            elif y == 9:
                col = dw[2] if (x % 3 != 0) else dw[3]
            elif y == 10:
                col = dw[1]
            else:
                col = dw[0]
            c.set_px(x, y, col)

    # Bark ridges along the chocolate log front face for rich bûche texture
    c.hline(7, 11, 6, wd[4])
    c.hline(14, 18, 7, wd[3])
    c.hline(6, 10, 8, dw[2])
    c.hline(12, 17, 9, dw[1])
    c.hline(8, 15, 7, dw[4])

    # White icing draped along the forked top (3/4 top plane: y=1..6, forking at x=8..13)
    # Fork prong icing (upper-left branch)
    c.hline(9, 11, 1, wh[6])
    c.set_px(8, 1, wh[1])
    c.set_px(12, 1, wh[2])
    c.hline(9, 13, 2, wh[6])
    c.set_px(10, 3, wh[5])

    # Main trunk top icing blanket (x=6..23, y=2..5 with scalloped drips at y=5..6)
    c.hline(7, 22, 2, wh[1])
    for x in range(6, 22):
        c.set_px(x, 3, wh[6] if x < 19 else wh[5])
        c.set_px(x, 4, wh[5] if (x % 5 != 0) else wh[6])
    c.set_px(5, 3, wh[1])
    c.set_px(5, 4, wh[0])
    # Scalloped front icing drips along y=5 and y=6
    for x in range(6, 20):
        if x in (7, 8, 11, 12, 13, 16, 17):
            c.set_px(x, 5, wh[4])
            c.set_px(x, 6, wh[0])
        else:
            c.set_px(x, 5, wh[0])
    # Extra deep icing drip highlights
    c.set_px(12, 5, wh[5])
    c.set_px(12, 6, wh[3])
    c.set_px(12, 7, wh[0])
    c.set_px(7, 5, wh[5])
    c.set_px(17, 5, wh[5])

    # Broad cut end facing front-right (x=19..27, y=2..11) filled with a crisp cream spiral!
    # Outer dark chocolate bark outline & coating around the 9x10 oval cut face
    cut_rows = {
        2: (21, 25),
        3: (20, 26),
        4: (19, 27),
        5: (19, 27),
        6: (19, 27),
        7: (19, 27),
        8: (19, 27),
        9: (20, 26),
        10: (21, 25),
    }
    for y, (cx0, cx1) in cut_rows.items():
        for x in range(cx0, cx1 + 1):
            if y in (2, 10) or x in (cx0, cx1):
                c.set_px(x, y, dw[0] if (x >= 25 or y >= 9) else dw[2])
            else:
                # Chocolate sponge base inside cut face
                c.set_px(x, y, wd[2] if (x + y) % 2 == 0 else dw[3])

    # White icing overhanging the top crown of the cut end rim
    c.hline(21, 24, 2, wh[5])
    c.set_px(20, 3, wh[4])

    # Exact 2-turn continuous cream spiral coiled inside x=20..26, y=3..9
    spiral_pts = [
        # Outer top arc
        (21, 3, birch[6]), (22, 3, birch[6]), (23, 3, birch[6]), (24, 3, birch[5]), (25, 3, birch[5]),
        # Outer right descend
        (26, 4, birch[5]), (26, 5, birch[5]), (26, 6, birch[4]), (26, 7, birch[4]), (26, 8, birch[4]),
        # Outer bottom arc
        (25, 9, birch[4]), (24, 9, birch[4]), (23, 9, birch[4]), (22, 9, birch[5]), (21, 9, birch[5]),
        # Inner left ascend
        (20, 8, birch[5]), (20, 7, birch[5]), (20, 6, birch[6]), (20, 5, birch[6]),
        # Inner top turn right
        (21, 5, birch[6]), (22, 5, birch[6]), (23, 5, birch[6]), (24, 5, birch[5]),
        # Inner right descend
        (24, 6, birch[5]), (24, 7, birch[5]),
        # Core center curl
        (23, 7, birch[6]), (22, 7, birch[6]),
    ]
    for sx, sy, scol in spiral_pts:
        c.set_px(sx, sy, scol)

    return c.img


def draw_winter_quilted_tea_cozy():
    c = Canvas(32, 32)
    rd = PAL["red"]
    mp = PAL["maple"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    cr = PAL["cream"]
    sh = PAL["pavement"]
    ink = PAL["ink"]

    # Soft opaque contact shadow beneath the wooden trivet (y=28..30)
    c.ellipse_fill(15.5, 28.5, 11.5, 2.2, sh[0])
    c.hline(8, 23, 30, ink[0])

    # Wooden trivet in 3/4 top-down perspective (x=4..27, y=21..29)
    # Short trivet block feet on front-left and front-right (y=27..29)
    for fx in (7, 22):
        c.rect(fx, 27, fx + 2, 29, wd[0])
        c.set_px(fx + 1, 27, wd[4])
        c.set_px(fx + 1, 28, wd[2])

    # Trivet circular slatted disk: outline + front thickness (y=22..28) + visible top rim (y=21..26)
    for y in range(21, 29):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy_top = (y - 23.8) / 3.4
            dy_bot = (y - 25.2) / 3.4
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0
            if in_top:
                # Border outline of top ellipse
                edge_top = ((dx * dx + dy_top * dy_top) >= 0.80)
                if edge_top and y <= 23:
                    c.set_px(x, y, wd[0])
                else:
                    # Slatted wood grain on trivet top surface
                    if x in (9, 14, 19, 23):
                        col = wd[2]
                    elif x < 15:
                        col = cd[5] if y <= 23 else cd[4]
                    else:
                        col = cd[4] if y <= 23 else fw[3]
                    c.set_px(x, y, col)
            elif in_bot and y >= 24:
                # Front thickness face of the wooden trivet
                edge_bot = ((dx * dx + dy_bot * dy_bot) >= 0.78) or y == 28
                if edge_bot:
                    c.set_px(x, y, wd[0])
                else:
                    c.set_px(x, y, wd[3] if x < 14 else (wd[2] if x < 21 else wd[1]))
    # Crisp front bevel highlight along trivet rim
    for x in range(6, 26):
        dx = (x - 15.5) / 10.5
        if abs(dx) <= 1.0:
            ry = int(round(23.8 + 3.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if 24 <= ry <= 26:
                c.set_px(x, ry, cd[5] if x < 16 else cd[3])

    # Brass gooseneck spout projecting from the left side (x=1..7, y=10..20)
    # Drawn with enclosed kettle brass base peeking from left cozy slit
    spout_outline = [
        (2, 10), (3, 10),
        (1, 11), (4, 11),
        (1, 12), (4, 12),
        (2, 13), (5, 13),
        (2, 14), (5, 14),
        (2, 15), (6, 15),
        (3, 16), (7, 16),
        (3, 17), (7, 17),
        (4, 18), (7, 18),
        (5, 19), (7, 19),
        (6, 20),
    ]
    for sx, sy in spout_outline:
        c.set_px(sx, sy, yl[0])
    # Spout 3/4 top opening (x=2..3, y=11) & gleaming curved brass neck
    c.set_px(2, 11, yl[5])
    c.set_px(3, 11, yl[0])  # dark spout hole interior
    c.set_px(2, 12, yl[5])
    c.set_px(3, 12, yl[4])
    c.set_px(3, 13, yl[5])
    c.set_px(4, 13, yl[3])
    c.set_px(3, 14, yl[4])
    c.set_px(4, 14, yl[3])
    c.set_px(3, 15, yl[4])
    c.set_px(4, 15, yl[3])
    c.set_px(5, 15, yl[2])
    c.set_px(4, 16, yl[4])
    c.set_px(5, 16, yl[3])
    c.set_px(6, 16, yl[2])
    c.set_px(4, 17, yl[3])
    c.set_px(5, 17, yl[4])
    c.set_px(6, 17, yl[2])
    c.set_px(5, 18, yl[2])
    c.set_px(6, 18, yl[1])
    c.set_px(6, 19, yl[1])

    # Black loop handle projecting from the opposite (right) side (x=24..30, y=10..21)
    # Leaving an unmistakable transparent inner loop hole at x=26..27, y=13..18
    for y in range(10, 22):
        for x in range(24, 31):
            in_outer = False
            if y == 10 and 25 <= x <= 28:
                in_outer = True
            elif y == 11 and 24 <= x <= 29:
                in_outer = True
            elif 12 <= y <= 19 and 24 <= x <= 30:
                in_outer = True
            elif y == 20 and 24 <= x <= 29:
                in_outer = True
            elif y == 21 and 25 <= x <= 28:
                in_outer = True

            # Transparent hole inside the loop handle
            in_hole = (26 <= x <= 27 and 13 <= y <= 18) or (x == 25 and 14 <= y <= 17)
            if in_outer and not in_hole:
                # Shade black loop handle with top-left 3/4 bevel highlights
                if y == 10 or y == 21 or x == 30 or (x == 29 and y in (11, 20)):
                    col = ku[0]
                elif x == 28 and 13 <= y <= 18:
                    col = ku[0]  # inner right edge of loop
                elif y == 11 and 25 <= x <= 28:
                    col = ku[4]  # bright top plane of black handle arch
                elif y == 12 and 25 <= x <= 28:
                    col = ku[3]
                elif x == 28 and y == 12:
                    col = ku[3]
                elif x == 29 and 12 <= y <= 16:
                    col = ku[3]  # outer upper bevel
                elif x == 29 and 17 <= y <= 19:
                    col = ku[1]
                elif y == 19 and 25 <= x <= 28:
                    col = ku[2]
                elif y == 20 and 25 <= x <= 28:
                    col = ku[1]
                else:
                    col = ku[2]
                c.set_px(x, y, col)

    # Small glimpse of dark steel kettle wall inside the left & right cozy slits
    c.vline(6, 16, 19, st[3])
    c.vline(24, 12, 13, st[2])
    c.vline(24, 18, 19, st[1])

    # Plump red quilted cover (tea cozy) enclosing the large kettle (x=6..25, y=2..25)
    # Top fabric loop handle tab at the crown of the tea cozy (x=14..17, y=2..5)
    c.hline(14, 17, 2, rd[0])
    c.set_px(13, 3, rd[0])
    c.set_px(18, 3, rd[0])
    c.set_px(14, 3, rd[5])
    c.set_px(15, 3, rd[4])
    c.set_px(16, 3, rd[3])
    c.set_px(17, 3, rd[2])
    c.set_px(13, 4, rd[0])
    c.set_px(14, 4, rd[4])
    c.set_px(15, 4, rd[1])
    c.set_px(16, 4, rd[1])
    c.set_px(17, 4, rd[3])
    c.set_px(18, 4, rd[0])

    # Main plump dome silhouette of the tea cozy (x=6..25, y=5..25)
    # Top 3/4 dome plane occupies y=5..12 (~38% of dome height), front quilted body y=13..25
    row_spans = {
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (10, 21),
    }

    for y, (rx0, rx1) in row_spans.items():
        for x in range(rx0, rx1 + 1):
            # Side notch cutouts where spout (left y=16..19) and handle (right y=11..13, 18..20) project
            if x == 6 and 16 <= y <= 19:
                continue
            if x == 25 and (11 <= y <= 13 or 18 <= y <= 20):
                continue

            is_border = (
                x == rx0
                or x == rx1
                or y == 5
                or y == 25
                or (y - 1 in row_spans and (x < row_spans[y - 1][0] or x > row_spans[y - 1][1]))
                or (y + 1 in row_spans and (x < row_spans[y + 1][0] or x > row_spans[y + 1][1]))
                or (x == 7 and 16 <= y <= 19)
                or (x == 24 and (11 <= y <= 13 or 18 <= y <= 20))
            )

            if is_border:
                # Dark red/maple outline (brighter stitched piping around side slits)
                if (x == 7 and 16 <= y <= 19) or (x == 24 and (11 <= y <= 13 or 18 <= y <= 20)):
                    c.set_px(x, y, rd[1])
                else:
                    c.set_px(x, y, rd[0] if x < 20 and y < 23 else mp[0])
                continue

            # Compute 3D dome lighting (top-left light source, visible top dome y=5..12)
            nx = (x - 13.0) / 9.5
            ny = (y - 10.5) / 11.0
            light = 1.15 - 0.52 * nx - 0.48 * ny - 0.22 * (nx * nx + ny * ny)

            # Bottom quilted hem piping band (y=22..24)
            if y == 22:
                c.set_px(x, y, rd[1] if x > 18 else rd[2])
                continue
            if y in (23, 24):
                if x < 13:
                    c.set_px(x, y, rd[4] if y == 23 else rd[3])
                elif x < 19:
                    c.set_px(x, y, rd[3] if y == 23 else rd[2])
                else:
                    c.set_px(x, y, rd[2] if y == 23 else rd[1])
                continue

            # Diamond quilting stitch lattice across the plump dome
            # Slightly foreshortened vertically on the upper 3/4 top plane (y <= 11)
            qy = int(round(y * 1.25)) if y <= 11 else (y + 3)
            u = (x + qy) % 5
            v = (x - qy) % 5
            is_seam = (u == 0 or v == 0)
            is_puff_peak = (u in (2, 3) and v in (2, 3))

            if light > 0.92:
                base_idx = 4
            elif light > 0.65:
                base_idx = 3
            elif light > 0.35:
                base_idx = 2
            else:
                base_idx = 1

            if is_seam:
                idx = max(1, base_idx - 1)
                col = rd[idx] if base_idx > 1 else mp[1]
                # Tiny cream thread stitch intersections for extra quilted charm
                if u == 0 and v == 0 and 8 <= y <= 20 and 9 <= x <= 22:
                    col = cr[4] if x < 17 else rd[2]
            elif is_puff_peak:
                idx = min(5, base_idx + 1)
                col = rd[idx]
            else:
                col = rd[base_idx]

            c.set_px(x, y, col)

    # Curved 3/4 crown piping seam over the top plane (arc passing through crown loop)
    for x in range(9, 23):
        cy = 6 if 12 <= x <= 19 else 7
        if c.get_px(x, cy)[3] == 255:
            c.set_px(x, cy, rd[2] if x < 17 else rd[1])
            if cy + 1 <= 10 and x < 18:
                c.set_px(x, cy + 1, rd[5] if x < 15 else rd[4])

    # Cast shadow from plump cozy onto wooden trivet top
    for x in range(9, 23):
        if c.get_px(x, 25)[3] == 0:
            c.set_px(x, 25, wd[1])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-icicle-wind-chimes": (32, 48, draw_icicle_wind_chimes),
        "fa-crosscut-yule-cake": (32, 16, draw_crosscut_yule_cake),
        "fa-winter-quilted-tea-cozy": (32, 32, draw_winter_quilted_tea_cozy),
    }

    for sprite_id, (expected_w, expected_h, builder) in sprites.items():
        img = builder()
        if img.mode != "RGBA" or img.size != (expected_w, expected_h):
            raise ValueError(f"{sprite_id}: unexpected mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()