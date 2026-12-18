import math
import os
import pathlib
import random
import sys
from PIL import Image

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


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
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


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: out-of-palette color ({r},{g},{b}) at ({x}, {y})")


def draw_kindling_cradle():
    """
    fa-wicker-kindling-cradle (32x32):
    A crescent-shaped wicker carrier sits on two flat feet, with split kindling
    laid crosswise and pale cut ends showing through its open front.
    """
    c = Canvas(32, 32)
    straw = PAL["straw"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under the two feet and cradle belly
    c.hline(4, 27, 29, pavement[0])
    c.hline(5, 11, 30, pavement[0])
    c.hline(20, 26, 30, pavement[0])
    c.hline(5, 11, 29, asphalt[0])
    c.hline(20, 26, 29, asphalt[0])
    c.hline(12, 19, 28, pavement[0])

    # 2. Two flat wooden feet (left skid x=4..11, right skid x=20..27, y=26..29)
    # Left flat foot (3/4 view with slight top lip on outer left)
    c.rect(4, 26, 11, 29, wood[0])
    c.hline(5, 6, 26, wood[5])
    c.hline(7, 10, 26, wood[4])
    c.hline(5, 8, 27, wood[4])
    c.hline(9, 10, 27, wood[3])
    c.hline(5, 8, 28, wood[2])
    c.hline(9, 10, 28, wood[1])

    # Right flat foot (shaded slightly darker on right)
    c.rect(20, 26, 27, 29, wood[0])
    c.hline(21, 24, 26, wood[4])
    c.hline(25, 26, 26, wood[3])
    c.hline(21, 23, 27, wood[3])
    c.hline(24, 26, 27, wood[2])
    c.hline(21, 23, 28, wood[2])
    c.hline(24, 26, 28, wood[1])

    # 3. Crescent wicker carrier geometry (symmetric column curves for x=2..29)
    # Left half indices dx = 0..13 correspond to x = 2..15; mirrored to 31 - x
    y_top_half = [11, 8, 4, 5, 6, 8, 9, 9, 10, 10, 10, 10, 10, 10]
    y_fin_half = [11, 13, 15, 17, 19, 20, 21, 22, 22, 23, 23, 24, 24, 24]
    y_bot_half = [15, 18, 20, 22, 23, 24, 25, 26, 26, 27, 27, 27, 27, 27]

    y_top = {}
    y_fin = {}
    y_bot = {}
    for i in range(14):
        xl = 2 + i
        xr = 29 - i
        y_top[xl] = y_top[xr] = y_top_half[i]
        y_fin[xl] = y_fin[xr] = y_fin_half[i]
        y_bot[xl] = y_bot[xr] = y_bot_half[i]

    # Back/inner woven wicker bed and rising crescent side wings
    for x in range(2, 30):
        yt = y_top[x]
        yb = y_bot[x]
        for y in range(yt, yb + 1):
            weave = ((x // 2) + y) % 2
            if x < 9:
                # Left inner horn wall (in slight inner shadow behind logs, top rim lit)
                col = straw[3] if weave == 0 else straw[2]
                if y <= yt + 2:
                    col = straw[5] if weave == 0 else straw[4]
            elif x > 22:
                # Right inner horn wall (catches top-left light on inner slope, darker outer right)
                if x >= 27:
                    col = straw[3] if weave == 0 else straw[2]
                else:
                    col = straw[4] if weave == 0 else straw[3]
                if y <= yt + 2 and x <= 28:
                    col = straw[4] if weave == 0 else straw[3]
            else:
                # Deep interior cradle floor
                col = straw[2] if weave == 0 else straw[1]
            c.set(x, y, col)

    # Outline back/side horns of wicker carrier
    for x in range(2, 30):
        c.set(x, y_top[x], straw[0])
    c.vline(2, 11, 15, straw[0])
    c.vline(29, 11, 15, straw[0])
    # Rolled 3/4 top rims of the left and right wicker crescent horns
    # Left horn recedes from front (2,11) back-up to (4,4)
    c.line(3, 11, 5, 5, straw[5])
    c.line(4, 12, 6, 6, straw[4])
    c.line(5, 13, 7, 8, straw[1])
    # Right horn recedes from back (27,4) forward-down to (29,11)
    c.line(26, 5, 28, 11, straw[4])
    c.line(25, 6, 27, 12, straw[3])
    c.line(24, 8, 26, 13, straw[1])

    # 4. Helper for split kindling sticks (receding 3/4 shaft + pale cut end at open front)
    def draw_cut_end(x0, y0, w_end, h_end, shape="wedge", lit=True):
        # Dark bark/seam border around cut end so every stick separates cleanly
        for dy in range(-1, h_end + 1):
            for dx in range(-1, w_end + 1):
                px_x, px_y = x0 + dx, y0 + dy
                inside = False
                if shape == "wedge":
                    inside = (0 <= dx < w_end and 0 <= dy < h_end and not (dx == 0 and dy == 0) and not (dx == w_end - 1 and dy == 0))
                elif shape == "tri_l":
                    inside = (0 <= dx < w_end and 0 <= dy < h_end and dx + dy >= 1 and not (dx == w_end - 1 and dy == h_end - 1 and w_end > 3))
                elif shape == "tri_r":
                    inside = (0 <= dx < w_end and 0 <= dy < h_end and (w_end - 1 - dx) + dy >= 1)
                else:
                    inside = (0 <= dx < w_end and 0 <= dy < h_end)
                if inside:
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        c.set(px_x + ox, px_y + oy, wood[0])

        # Fill pale cut face with cream + cedar pith grain
        for dy in range(h_end):
            for dx in range(w_end):
                if shape == "wedge" and ((dx == 0 and dy == 0) or (dx == w_end - 1 and dy == 0)):
                    continue
                if shape == "tri_l" and (dx + dy < 1):
                    continue
                if shape == "tri_r" and ((w_end - 1 - dx) + dy < 1):
                    continue
                if dy == 0 and dx < w_end - 1:
                    col = cream[6] if lit else cream[5]
                elif dx == w_end - 1 or dy == h_end - 1:
                    col = cream[4] if lit else cream[3]
                else:
                    col = cream[5] if lit else cream[4]
                c.set(x0 + dx, y0 + dy, col)
        # Warm split heartwood dot/grain in center of cut face
        c.set(x0 + w_end // 2, y0 + h_end - 1, cedar[4])

    def draw_top_shaft(fx, fy, bx, by, width, mode="bark"):
        steps = max(abs(fx - bx), abs(fy - by), 1)
        for s in range(steps, -1, -1):
            t = s / steps
            cx_s = round(fx + (bx - fx) * t)
            cy_s = round(fy + (by - fy) * t)
            c.set(cx_s - 1, cy_s, wood[0])
            c.set(cx_s + width, cy_s, wood[0])
            for dx in range(width):
                if cy_s == by:
                    c.set(cx_s + dx, cy_s, wood[0])
                else:
                    if mode == "bark":
                        if dx == 0:
                            col = wood[5] if (cy_s % 3 != 0) else wood[4]
                        elif dx < width - 1:
                            col = wood[4] if ((cx_s + cy_s) % 2 == 0) else wood[3]
                        else:
                            col = wood[2]
                    elif mode == "split_cream":
                        if dx == 0:
                            col = cream[5]
                        elif dx == 1:
                            col = cream[4] if (cy_s % 2 == 0) else cedar[5]
                        else:
                            col = wood[3]
                    else:  # split_cedar
                        if dx == 0:
                            col = cedar[6]
                        elif dx == 1:
                            col = cedar[5] if (cy_s % 2 == 0) else cedar[4]
                        else:
                            col = wood[2]
                    c.set(cx_s + dx, cy_s, col)

    # Bottom row of split kindling nestled deep in the cradle (cut ends at y=19..23)
    draw_cut_end(9, 19, 3, 3, "tri_l", lit=True)
    draw_cut_end(13, 20, 5, 3, "wedge", lit=True)
    draw_cut_end(19, 19, 3, 3, "tri_r", lit=False)

    # Middle row of split kindling (receding mid shafts + cut ends across open front y=16..19)
    draw_top_shaft(6, 16, 7, 10, 3, "bark")
    draw_top_shaft(22, 16, 21, 10, 3, "split_cedar")
    draw_cut_end(6, 16, 3, 3, "tri_l", lit=True)
    draw_cut_end(10, 16, 4, 3, "wedge", lit=True)
    draw_cut_end(15, 17, 3, 3, "rect", lit=True)
    draw_cut_end(19, 16, 3, 3, "wedge", lit=False)
    draw_cut_end(23, 16, 3, 3, "tri_r", lit=False)

    # Upper row of split kindling forming the prominent 3/4 top plane (y=5..15)
    draw_top_shaft(8, 13, 9, 6, 3, "bark")
    draw_top_shaft(12, 12, 12, 5, 3, "split_cream")
    draw_top_shaft(16, 12, 16, 5, 4, "bark")
    draw_top_shaft(20, 13, 20, 6, 3, "split_cedar")

    # Crosswise angled split stick resting diagonally across the 3/4 top plane
    for i in range(12):
        sx = 9 + i
        sy = 7 + (i // 4)
        c.set(sx, sy - 1, wood[0])
        c.set(sx, sy, cream[5] if i < 8 else cream[4])
        c.set(sx, sy + 1, cedar[4] if (i % 2 == 0) else cedar[3])
        c.set(sx, sy + 2, wood[1])
    # Pale cut end on the angled top stick
    c.set(8, 7, wood[0])
    c.set(8, 8, wood[0])
    c.set(9, 7, cream[6])
    c.set(9, 8, cream[5])
    c.set(21, 10, cream[5])
    c.set(21, 11, cream[4])
    c.set(22, 10, wood[0])
    c.set(22, 11, wood[0])

    # Upper row front cut ends showing crisply above middle row
    draw_cut_end(8, 13, 3, 3, "wedge", lit=True)
    draw_cut_end(12, 12, 3, 3, "tri_l", lit=True)
    draw_cut_end(16, 12, 4, 3, "wedge", lit=True)
    draw_cut_end(21, 13, 3, 3, "tri_r", lit=False)

    # 5. Front crescent wicker rim & woven belly sweeping under the open front
    for x in range(2, 30):
        yf = y_fin[x]
        yb = y_bot[x]
        for y in range(yf, yb + 1):
            if y == yb:
                c.set(x, y, straw[0])
            elif y == yf:
                # Inner braided U-rim highlight on left/center, slightly shaded far right
                if x <= 6:
                    c.set(x, y, straw[0] if x == 2 else straw[5])
                elif x <= 20:
                    c.set(x, y, straw[5] if (x % 2 == 0) else straw[4])
                elif x <= 27:
                    c.set(x, y, straw[4] if (x % 2 == 0) else straw[3])
                else:
                    c.set(x, y, straw[0] if x == 29 else straw[3])
            else:
                # Woven wicker texture across front crescent arch
                weave = ((x + y) % 2 == 0)
                if x < 10:
                    col = straw[4] if weave else straw[3]
                elif x < 21:
                    if y == yb - 1:
                        col = straw[2] if weave else straw[1]
                    else:
                        col = straw[4] if weave else straw[2]
                else:
                    if y == yb - 1 or x >= 27:
                        col = straw[2] if weave else straw[1]
                    else:
                        col = straw[3] if weave else straw[2]
                c.set(x, y, col)

    # Clean outer wicker outline along left and right curves
    for x in range(2, 10):
        c.set(x, y_bot[x], straw[0])
    for x in range(22, 30):
        c.set(x, y_bot[x], straw[0])
    c.vline(2, 11, 15, straw[0])
    c.vline(29, 11, 15, straw[0])
    c.set(3, 8, straw[0])
    c.set(3, 9, straw[0])
    c.set(3, 10, straw[0])
    c.set(28, 8, straw[0])
    c.set(28, 9, straw[0])
    c.set(28, 10, straw[0])

    return c.img


def draw_hideaway_cupboard():
    """
    fa-forest-hideaway-cupboard (32x48):
    A hollow pine trunk stands flat against the wall, its cutaway front exposing
    two shelves of chunky cream mugs beneath a thick bark rim.
    """
    c = Canvas(32, 48)
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under flared pine trunk base
    c.hline(2, 29, 45, asphalt[0])
    c.hline(1, 30, 44, pavement[0])
    c.hline(4, 27, 46, pavement[0])
    c.hline(11, 20, 46, asphalt[0])

    # 2. Trunk outer silhouette widths per row y=2..44 (flat back at y=2)
    def trunk_span(y):
        if y == 2:
            return (5, 26)
        if y == 3:
            return (3, 28)
        if 4 <= y <= 39:
            return (2, 29)
        if 40 <= y <= 41:
            return (2, 29)
        if 42 <= y <= 43:
            return (1, 30)
        return (2, 29)

    # Fill base bark body from y=2..44
    for y in range(2, 45):
        xl, xr = trunk_span(y)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                c.set(x, y, darkwood[0])
                continue
            # Vertical pine bark plate texture with deep fissures
            plate = (x + (y // 7)) % 4
            fissure = (y % 7 == 0 and (x % 3 == 1)) or (x in (5, 10, 16, 22, 26) and (y % 5 != 2))
            if fissure:
                col = darkwood[1] if x < 22 else darkwood[0]
            elif x <= 6:
                col = wood[4] if plate in (0, 1) else wood[3]
                if x == 3 and (y % 6 in (1, 2, 3)):
                    col = wood[5]
            elif x <= 18:
                col = wood[3] if plate in (0, 1) else wood[2]
                if x < 13 and plate == 0:
                    col = wood[4]
            elif x <= 25:
                col = wood[2] if plate in (0, 1) else darkwood[3]
            else:
                col = darkwood[3] if plate == 0 else darkwood[2]
            if y >= 42:
                # Shade root base darker near ground
                if col in (wood[5], wood[4]):
                    col = wood[3]
                elif col == wood[3]:
                    col = wood[2]
                elif col == wood[2]:
                    col = darkwood[2]
            c.set(x, y, col)

    # Organic root lobes along bottom outline y=44..45
    for x in range(1, 31):
        if x in (1, 30):
            c.set(x, 44, pavement[0])
        elif x in (9, 10, 21, 22):
            # Slight arch notch between root buttresses
            c.set(x, 44, asphalt[0])
            c.set(x, 43, darkwood[0])
        else:
            c.set(x, 44, darkwood[0])
    c.set(1, 42, darkwood[0])
    c.set(1, 43, darkwood[0])
    c.set(30, 42, darkwood[0])
    c.set(30, 43, darkwood[0])

    # 3. 3/4 Top Plane of the Pine Trunk (y=2..13, ~28% of object height)
    # Flat back edge against wall at y=2..3, thick gnarled bark rim around sawn heartwood top
    for y in range(3, 13):
        for x in range(3, 29):
            # Keep 2px outer bark rim around flat back, curved sides, and rounded front
            in_back_bark = (y <= 3)
            in_side_bark = (x <= 4 or x >= 27) or (y == 4 and (x <= 5 or x >= 26))
            front_limit = 11 if (6 <= x <= 25) else 10
            if 10 <= x <= 21:
                front_limit = 11
            in_sawn_wood = (not in_back_bark) and (not in_side_bark) and (y <= front_limit)

            if in_sawn_wood:
                # Concentric tree rings centered near flat back wall (cx=15.5, cy=4.5)
                dx = (x - 15.5) / 1.35
                dy = (y - 4.5) * 1.15
                dist = math.sqrt(dx * dx + dy * dy)
                ring = int(dist * 1.6)
                if dist < 1.6:
                    col = cedar[2]
                elif ring % 2 == 0:
                    col = cedar[6] if (x < 16 and y < 9) else cedar[5]
                else:
                    col = cedar[4] if (x < 20) else cedar[3]
                # Subtle radial age split line
                if x == 19 and 5 <= y <= 8:
                    col = cedar[2]
                c.set(x, y, col)
            else:
                # Top-facing thick bark rim surface (brighter on top-left, chunkier plates)
                if (x + y) % 5 == 0:
                    col = darkwood[2] if x > 18 else wood[2]
                elif x < 16 and y < 10:
                    col = wood[5] if (x % 3 != 0) else wood[4]
                elif x < 23:
                    col = wood[4] if (x % 2 == 0) else wood[3]
                else:
                    col = wood[3] if (y < 8) else darkwood[4]
                c.set(x, y, col)

    # Distinct thick overhanging bark rim / lintel above cutaway (y=12..16)
    for x in range(3, 29):
        # Top edge crease between sawn wood and front bark rim
        if 5 <= x <= 26:
            y_rim_top = 12 if (10 <= x <= 21) else 11
            c.set(x, y_rim_top, wood[5] if x < 17 else wood[4])
        # Rugged overhanging bark plates on y=13..15
        for y in range(13, 16):
            if x in (6, 11, 16, 21, 25):
                col = darkwood[1]
            elif x < 15:
                col = wood[4] if y == 13 else wood[3]
            elif x < 23:
                col = wood[3] if y == 13 else wood[2]
            else:
                col = darkwood[4] if y == 13 else darkwood[2]
            c.set(x, y, col)

    # 4. Hollow Cutaway Interior (x=7..24, y=16..39)
    for y in range(16, 40):
        for x in range(7, 25):
            # Rounded hollow corners
            if (x in (7, 24) and y in (16, 39)):
                continue
            # Vertical carved interior pine heartwood grain
            grain = (x in (10, 14, 18, 22))
            if y == 16:
                col = darkwood[1]  # Deep shadow directly beneath thick bark rim
            elif y == 17:
                col = darkwood[2] if x > 9 else darkwood[1]
            elif x <= 8:
                # Cast shadow from thick left bark wall
                col = darkwood[2] if x == 7 else wood[2]
            elif x >= 23:
                # Curved inner right wall catching warm top-left light on x=23
                col = cedar[3] if x == 23 else wood[2]
            else:
                col = cedar[2] if grain else cedar[3]
            c.set(x, y, col)

    # Thick bark rim underside arch framing the top of the cutaway opening
    for x in range(7, 25):
        c.set(x, 15, darkwood[0])
    for x in (7, 8, 12, 19, 23, 24):
        c.set(x, 16, darkwood[0])
    # Inner cutaway bark edges on left (x=6) and right (x=25, showing 3D bark wall thickness)
    c.vline(6, 16, 39, darkwood[0])
    c.vline(25, 17, 38, wood[3])
    c.vline(26, 16, 39, darkwood[1])

    # 5. Two Wooden Shelves inside the hollow trunk
    def draw_shelf(y_top_plane):
        # 3/4 visible top surface of shelf (2px deep: y_top_plane - 1 .. y_top_plane)
        for x in range(7, 25):
            c.set(x, y_top_plane - 1, cedar[4] if x > 8 else cedar[2])
            c.set(x, y_top_plane, cedar[5] if (9 <= x <= 21) else cedar[3])
        # Front plank thickness of shelf (y_top_plane + 1)
        for x in range(7, 25):
            if x <= 8:
                col = wood[2]
            elif x <= 20:
                col = cedar[3] if (x % 4 != 0) else cedar[2]
            else:
                col = cedar[2]
            c.set(x, y_top_plane + 1, col)
        # Crisp underside shadow line
        c.hline(7, 24, y_top_plane + 2, darkwood[0])

    # Upper shelf at y=24..27; Lower shelf / cutaway sill at y=36..39
    draw_shelf(25)
    # Cast shadow on back wall directly under upper shelf
    c.hline(7, 24, 28, darkwood[1])
    c.hline(7, 9, 29, darkwood[2])
    draw_shelf(37)

    # 6. Chunky Cream Mugs on Both Shelves (showing 3/4 oval mouth openings + handles)
    def draw_mug(x0, y_base, w_body=4, handle_dir=1, stripe=False):
        # Mug body spans x0 .. x0 + w_body - 1, height 6px (y0 = y_base - 5 .. y_base)
        y0 = y_base - 5
        # Soft contact shadow on shelf top surface
        c.hline(x0, x0 + w_body - 1, y_base, cedar[2])

        # Outline around mug body in cream[0] so cream pops cleanly against warm wood
        for y in range(y0, y_base + 1):
            c.set(x0 - 1, y, cream[0] if y > y0 else c.get(x0 - 1, y))
            c.set(x0 + w_body, y, cream[0] if y > y0 else c.get(x0 + w_body, y))

        # Back rim of 3/4 mug mouth (y0)
        c.set(x0, y0, cream[1])
        for dx in range(1, w_body - 1):
            c.set(x0 + dx, y0, cream[4])
        c.set(x0 + w_body - 1, y0, cream[1])

        # 3/4 hollow opening & dark interior (y0 + 1)
        c.set(x0, y0 + 1, cream[5])
        for dx in range(1, w_body - 1):
            c.set(x0 + dx, y0 + 1, darkwood[1] if dx == 1 else cream[0])
        c.set(x0 + w_body - 1, y0 + 1, cream[3])

        # Front lip & chunky ceramic cylinder body (y0 + 2 .. y_base)
        for dy in range(2, 6):
            y = y0 + dy
            for dx in range(w_body):
                if dy == 5 and (dx == 0 or dx == w_body - 1):
                    col = cream[1]
                elif dx == 0:
                    col = cream[5] if dy < 5 else cream[4]
                elif dx == 1:
                    col = cream[6] if dy in (2, 3) else cream[5]
                elif dx == w_body - 1:
                    col = cream[2] if dy >= 3 else cream[3]
                else:
                    col = cream[4] if dy < 5 else cream[3]
                if stripe and dy == 4 and 0 < dx < w_body - 1:
                    col = cream[3] if dx == 1 else cream[2]
                c.set(x0 + dx, y, col)

        # Chunky C-handle on left (-1) or right (+1)
        hx = (x0 - 1) if handle_dir < 0 else (x0 + w_body)
        c.set(hx, y0 + 2, cream[5] if handle_dir < 0 else cream[4])
        c.set(hx, y0 + 3, cream[4] if handle_dir < 0 else cream[3])
        c.set(hx, y0 + 4, cream[2] if handle_dir < 0 else cream[1])

    # Upper shelf: 3 chunky cream mugs (resting at y=24..25)
    draw_mug(8, 24, w_body=4, handle_dir=-1, stripe=False)
    draw_mug(13, 24, w_body=4, handle_dir=1, stripe=True)
    draw_mug(19, 24, w_body=4, handle_dir=1, stripe=False)

    # Lower shelf: 3 chunky cream mugs (including an extra-stout 5px center mug, resting at y=36..37)
    draw_mug(8, 36, w_body=4, handle_dir=-1, stripe=True)
    draw_mug(13, 36, w_body=5, handle_dir=1, stripe=False)
    draw_mug(20, 36, w_body=4, handle_dir=-1, stripe=False)

    # Restore left bark wall edge at x=6 in case left mug handle touched x=6
    c.vline(6, 16, 39, darkwood[0])

    return c.img


def draw_weather_cape():
    """
    fa-ranger-weather-cape (32x48):
    A mustard oilcloth cape spreads over a three-footed forked stand, its pointed
    hood rising above the shoulders and its open front exposing the post.
    """
    c = Canvas(32, 48)
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under the three-footed stand
    c.hline(5, 26, 44, pavement[0])
    c.hline(6, 19, 45, pavement[0])
    c.hline(12, 19, 46, pavement[0])
    c.hline(5, 10, 44, asphalt[0])
    c.hline(21, 26, 43, asphalt[0])
    c.hline(13, 18, 45, asphalt[0])

    # 2. Dark shaded back interior of the cape visible behind the post (y=15..34)
    for y in range(15, 35):
        for x in range(11, 21):
            if y == 34:
                c.set(x, y, yellow[0])  # Back hem curves higher than front wings in 3/4 view
            elif y < 21:
                c.set(x, y, ink[0])
            else:
                c.set(x, y, straw[0] if (x in (12, 13, 18, 19) and y > 26) else yellow[0])

    # 3. Three-Footed Forked Wooden Stand (central post + Y-fork arms + 3 splayed feet)
    # Central vertical post (x=14..17, y=12..41)
    for y in range(12, 42):
        c.set(14, y, wood[0])
        c.set(15, y, cedar[5] if (y % 5 != 0) else wood[5])
        c.set(16, y, wood[4] if (y % 4 != 0) else wood[3])
        c.set(17, y, wood[0])

    # Small top notch/fork finial peeking inside hood throat (y=11..13)
    c.set(14, 12, wood[4])
    c.set(15, 12, ink[0])
    c.set(16, 12, ink[0])
    c.set(17, 12, wood[3])
    c.set(14, 11, wood[0])
    c.set(17, 11, wood[0])

    # Forked shoulder branches emerging from central post inside open front (y=16..22)
    # Left Y-branch sloping up-left under left shoulder
    for i, (bx, by) in enumerate([(13, 21), (12, 19), (11, 18), (10, 17)]):
        c.set(bx, by - 1, wood[0])
        c.set(bx, by, cedar[5])
        c.set(bx, by + 1, wood[3])
        c.set(bx, by + 2, wood[0])
    # Right Y-branch sloping up-right under right shoulder
    for i, (bx, by) in enumerate([(18, 21), (19, 19), (20, 18), (21, 17)]):
        c.set(bx, by - 1, wood[0])
        c.set(bx, by, wood[4])
        c.set(bx, by + 1, wood[2])
        c.set(bx, by + 2, wood[0])

    # Wooden peg on mid-post (adds unmistakable coat-stand silhouette inside open front)
    c.set(13, 27, wood[0])
    c.set(13, 28, cedar[5])
    c.set(13, 29, wood[0])

    # Three distinct splayed feet at bottom of post (3/4 perspective tripod: y=39..46)
    # Foot 1: Left-front foot splaying down-left to (6..9, 43..44)
    left_leg = [(13, 40), (12, 41), (11, 41), (10, 42), (9, 42), (8, 43), (7, 43), (6, 43)]
    for lx, ly in left_leg:
        c.set(lx, ly - 1, wood[0])
        c.set(lx, ly, cedar[5] if lx <= 10 else wood[5])
        c.set(lx, ly + 1, wood[3])
        c.set(lx, ly + 2, wood[0])
    c.vline(5, 43, 44, wood[0])

    # Foot 2: Right-side/back foot splaying down-right to (22..25, 42..43)
    right_leg = [(18, 40), (19, 40), (20, 41), (21, 41), (22, 42), (23, 42), (24, 42), (25, 42)]
    for rx, ry in right_leg:
        c.set(rx, ry - 1, wood[0])
        c.set(rx, ry, wood[4])
        c.set(rx, ry + 1, wood[2])
        c.set(rx, ry + 2, wood[0])
    c.vline(26, 42, 43, wood[0])

    # Foot 3: Center-front foot projecting forward toward viewer (x=14..17, y=41..46)
    c.rect(14, 41, 17, 46, wood[0])
    c.hline(15, 16, 41, cedar[5])
    c.hline(15, 16, 42, cedar[6])
    c.hline(15, 16, 43, wood[5])
    c.hline(15, 16, 44, wood[4])
    c.hline(15, 16, 45, wood[2])

    # 4. Mustard Oilcloth Cape Body & Broad 3/4 Draped Shoulders (y=13..38)
    # Left wing horizontal bounds (x_out .. x_in) for y=13..38; right wing is mirrored (31 - x)
    wing_spans = {
        13: (8, 12),
        14: (6, 12),
        15: (5, 12),
        16: (4, 12),
        17: (4, 12),
        18: (4, 11),
        19: (4, 11),
        20: (3, 11),
        21: (3, 11),  # Ranger storm-mantle / shoulder capelet overhang
        22: (3, 11),
        23: (4, 11),  # Slight tuck directly under shoulder capelet
        24: (4, 11),
        25: (4, 11),
        26: (3, 11),
        27: (3, 11),
        28: (3, 11),
        29: (3, 11),
        30: (2, 11),
        31: (2, 11),
        32: (2, 11),
        33: (2, 11),
        34: (2, 11),
        35: (2, 11),
        36: (2, 11),
    }

    for y, (xo, xi) in wing_spans.items():
        # Left cape panel (lit from top-left)
        for x in range(xo, xi + 1):
            if x == xo or x == xi:
                c.set(x, y, yellow[0])
                continue
            if y <= 21:
                # Broad 3/4 shoulder top plane + waxy oilcloth ridge over forked arm
                if y == 21:
                    col = yellow[4] if x < 10 else yellow[3]
                elif 6 <= x <= 9 and 14 <= y <= 18:
                    col = yellow[5]
                elif x == xo + 1 and y >= 17:
                    col = yellow[3]
                else:
                    col = yellow[4]
            elif y == 22:
                # Storm-mantle bottom seam outline / shadow
                col = yellow[1] if (x % 2 == 0) else yellow[0]
            else:
                # Vertical oilcloth drape folds on hanging left skirt
                if x == xi - 1:
                    col = yellow[4]  # Rolled lapel highlight framing open front
                elif x in (4, 5):
                    col = yellow[4] if y < 33 else yellow[3]
                elif x in (6, 7):
                    col = yellow[2] if x == 6 else yellow[1]
                elif x in (8, 9):
                    col = yellow[4] if x == 9 else yellow[3]
                else:
                    col = yellow[3]
            c.set(x, y, col)

        # Right cape panel (mirrored geometry, shaded 1 step darker on right)
        rxo = 31 - xo
        rxi = 31 - xi
        for x in range(rxi, rxo + 1):
            if x == rxo or x == rxi:
                c.set(x, y, yellow[0])
                continue
            if y <= 21:
                # 3/4 right shoulder top plane (still catches overhead light, darker toward outer right)
                if y == 21:
                    col = yellow[3] if x < 26 else yellow[2]
                elif 21 <= x <= 24 and 14 <= y <= 17:
                    col = yellow[4]
                elif x >= rxo - 2:
                    col = yellow[2]
                else:
                    col = yellow[3]
            elif y == 22:
                col = yellow[1] if (x % 2 == 0) else yellow[0]
            else:
                # Vertical drape folds on hanging right skirt
                if x == rxi + 1:
                    col = yellow[3]  # Lapel edge
                elif x in (22, 23):
                    col = yellow[3] if x == 22 else yellow[2]
                elif x in (24, 25):
                    col = yellow[1]
                elif x in (26, 27):
                    col = yellow[3] if (x == 26 and y < 32) else yellow[2]
                else:
                    col = yellow[1]
            c.set(x, y, col)

    # Top shoulder contour outline at y=13..16
    for y in (13, 14, 15, 16):
        xo, _ = wing_spans[y]
        c.set(xo, y, yellow[0])
        c.set(xo + 1, y - 1 if y > 13 else y, yellow[0])
        c.set(31 - xo, y, yellow[0])
        c.set(30 - xo, y - 1 if y > 13 else y, yellow[0])

    # Wavy draped bottom hem on left (x=2..11) and right (x=20..29) at y=36..38
    left_hem = {2: 36, 3: 37, 4: 38, 5: 38, 6: 37, 7: 37, 8: 38, 9: 38, 10: 37, 11: 36}
    for x, yh in left_hem.items():
        for y in range(36, yh):
            col = yellow[3] if x in (4, 5, 8, 9) else yellow[2]
            if x in (2, 11):
                col = yellow[0]
            c.set(x, y, col)
        c.set(x, yh, yellow[0])
        # Subtle oilcloth stitch trim 2px above hem
        if 3 <= x <= 10:
            c.set(x, yh - 2, yellow[4] if x in (4, 5, 8, 9) else yellow[2])

    for x_l, yh in left_hem.items():
        x = 31 - x_l
        for y in range(36, yh):
            col = yellow[2] if x in (22, 23, 26, 27) else yellow[1]
            if x in (20, 29):
                col = yellow[0]
            c.set(x, y, col)
        c.set(x, yh, yellow[0])
        if 21 <= x <= 28:
            c.set(x, yh - 2, yellow[3] if x in (22, 26) else yellow[1])

    # Small steel/pewter storm clasp snaps at the open collar (y=16)
    c.set(11, 16, steel[5])
    c.set(12, 16, steel[2])
    c.set(19, 16, steel[2])
    c.set(20, 16, steel[4])

    # 5. Pointed Ranger Hood Rising Above the Shoulders (y=2..14)
    # 3/4 top plane of pointed hood slopes forward from peak (15, 2) down to brow arch (y=8..9)
    hood_spans = {
        2: (15, 16),
        3: (14, 17),
        4: (13, 18),
        5: (12, 19),
        6: (11, 20),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
    }

    for y, (hl, hr) in hood_spans.items():
        for x in range(hl, hr + 1):
            if y == 2 or x == hl or x == hr:
                c.set(x, y, yellow[0])
                continue
            if y <= 8:
                # 3/4 visible top surface of the pointed hood
                if x == 15:
                    col = yellow[5]  # Central hood ridge highlight
                elif x < 15:
                    col = yellow[5] if (x >= 13 and y >= 4) else yellow[4]
                elif x <= 18:
                    col = yellow[3]
                else:
                    col = yellow[2]
                c.set(x, y, col)
            else:
                # Lower hood sides framing the recessed hood opening
                if x <= 11:
                    c.set(x, y, yellow[4])
                elif x >= 20:
                    c.set(x, y, yellow[2])

    # Pointed front brow overhang of the hood (y=8..9) + dark hood opening (y=9..13)
    for x in range(12, 20):
        brow_y = 9 if (14 <= x <= 17) else 8
        c.set(x, brow_y, yellow[5] if x <= 16 else yellow[3])
        c.set(x, brow_y + 1, yellow[0])
        for y in range(brow_y + 2, 14):
            # Leave the wooden top post finial peeking at y=12..13
            if y >= 12 and 14 <= x <= 17:
                continue
            if x >= 18:
                c.set(x, y, yellow[1])  # Shaded inner right wall of hood
            else:
                c.set(x, y, ink[0])     # Deep hood shadow

    # Crisp collar transition seam where hood joins the broad shoulders (y=13..14)
    c.set(9, 13, yellow[0])
    c.set(10, 14, yellow[2])
    c.set(11, 14, yellow[1])
    c.set(20, 14, yellow[1])
    c.set(21, 14, yellow[1])
    c.set(22, 13, yellow[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wicker-kindling-cradle", (32, 32), draw_kindling_cradle()),
        ("fa-forest-hideaway-cupboard", (32, 48), draw_hideaway_cupboard()),
        ("fa-ranger-weather-cape", (32, 48), draw_weather_cape()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()