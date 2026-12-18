import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def rgba(self, color):
        if color is None:
            return (0, 0, 0, 0)
        r, g, b = hex_to_rgb(color)
        return (r, g, b, 255)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), self.rgba(color))

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=self.rgba(color))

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


def draw_foldout_tackle_box():
    c = PixelCanvas(32, 32)
    moss = PALETTE["moss"]
    cedar = PALETTE["cedar"]
    wood = PALETTE["wood"]
    dwood = PALETTE["darkwood"]
    yellow = PALETTE["yellow"]
    steel = PALETTE["steel"]
    red = PALETTE["red"]
    white = PALETTE["white"]
    orange = PALETTE["orange"]
    teal = PALETTE["teal"]
    foliage = PALETTE["foliage"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # Soft opaque contact shadow beneath main box
    c.hline(5, 26, 28, asphalt[0])
    c.hline(4, 27, 29, asphalt[0])
    c.hline(6, 25, 29, ink[0])
    c.hline(7, 24, 30, ink[0])
    c.px(6, 30, asphalt[0])
    c.px(25, 30, asphalt[0])

    # Main olive wooden box base (x=5..26, y=12..28)
    c.rect(5, 13, 26, 27, moss[0])
    c.hline(6, 25, 28, moss[0])
    c.hline(6, 25, 12, moss[0])

    # Olive top side & back walls around deep central compartment
    c.hline(6, 25, 13, moss[3])
    c.vline(6, 13, 19, moss[4])
    c.vline(7, 13, 19, moss[3])
    c.vline(24, 13, 19, moss[2])
    c.vline(25, 13, 19, moss[1])

    # Deep central compartment interior (x=8..23, y=13..19)
    c.rect(8, 13, 23, 19, dwood[0])
    # Recessed wooden back wall inside central well
    c.rect(9, 13, 22, 15, dwood[2])
    c.hline(9, 22, 16, dwood[1])
    c.vline(15, 13, 18, dwood[0])  # interior divider shadow
    # Right inner wall catches top-left light
    c.vline(22, 14, 18, wood[2])
    c.vline(23, 14, 18, wood[3])
    # Left inner wall stays in deep shadow
    c.vline(8, 14, 18, dwood[1])

    # Tackle visible deep inside the central compartment
    # Red-and-white round bobber on left side of central well
    c.px(11, 17, red[2])
    c.px(12, 16, red[4])
    c.px(12, 17, red[3])
    c.px(13, 16, white[5])
    c.px(13, 17, white[3])
    c.px(11, 18, red[1])
    c.px(12, 18, white[1])
    # Coiled line spool / steel reel in right side of central well
    c.rect(17, 16, 20, 18, steel[2])
    c.hline(18, 19, 16, steel[4])
    c.px(18, 17, steel[5])
    c.px(19, 17, steel[3])
    # Small brass spinner glimpsed at bottom
    c.px(14, 18, yellow[2])
    c.px(16, 18, yellow[3])

    # Front rim & olive wooden front face of main box (x=6..25, y=19..27)
    c.hline(8, 23, 19, moss[0])
    c.hline(6, 19, 20, moss[4])
    c.hline(20, 25, 20, moss[3])
    c.px(6, 20, moss[5])

    # Front olive wood planks with top-left lighting and wood grain
    c.rect(6, 21, 14, 23, moss[3])
    c.rect(15, 21, 22, 23, moss[2])
    c.rect(23, 21, 25, 23, moss[1])
    c.px(7, 21, moss[4])
    c.px(8, 21, moss[4])
    c.px(10, 22, moss[2])
    c.px(11, 22, moss[2])
    c.px(20, 22, moss[1])

    # Horizontal plank join groove at y=24
    c.hline(6, 14, 24, moss[1])
    c.hline(15, 25, 24, moss[0])

    # Lower olive plank (y=25..27)
    c.rect(6, 25, 13, 26, moss[2])
    c.rect(14, 25, 21, 26, moss[1])
    c.rect(22, 25, 25, 26, moss[1])
    c.px(7, 25, moss[3])
    c.px(8, 25, moss[3])
    c.px(24, 26, moss[0])
    c.px(25, 26, moss[0])
    c.hline(6, 17, 27, moss[1])
    c.hline(18, 25, 27, moss[0])

    # Brass corner protectors at bottom corners
    c.px(6, 26, yellow[3])
    c.px(6, 27, yellow[2])
    c.px(7, 27, yellow[2])
    c.px(25, 26, yellow[2])
    c.px(25, 27, yellow[1])
    c.px(24, 27, yellow[1])

    # Broad brass front clasp (x=12..19, y=20..26)
    c.rect(12, 20, 19, 26, yellow[0])
    c.hline(13, 19, 27, moss[0])  # clasp drop shadow
    c.rect(13, 21, 18, 25, yellow[3])
    c.hline(13, 17, 21, yellow[4])
    c.vline(13, 21, 24, yellow[4])
    c.px(13, 21, yellow[5])
    c.px(14, 21, yellow[5])
    c.vline(18, 22, 25, yellow[2])
    c.hline(14, 18, 25, yellow[2])
    c.px(18, 25, yellow[1])
    # Clasp latch slot & toggle detail
    c.hline(15, 16, 20, yellow[4])  # top catch lip over rim
    c.hline(15, 16, 22, yellow[4])
    c.hline(15, 16, 23, yellow[0])
    c.px(15, 24, yellow[5])
    c.px(16, 24, yellow[1])

    # Drop shadow cast by lower stepped trays onto main box rim
    c.hline(6, 11, 16, dwood[0])
    c.hline(20, 25, 16, dwood[0])

    # Helper to draw a stepped side tray (3/4 top open cedar compartments + olive front wall)
    def draw_tray(x1, y1, x2, y2, is_left, is_upper):
        # Outer dark moss outline
        c.rect(x1, y1, x2, y2, moss[0])
        # Front olive wooden face (bottom 3 rows: y2-2 .. y2)
        fy1 = y2 - 2
        fy2 = y2 - 1
        top_shade = moss[4] if (is_left and is_upper) else moss[3]
        mid_shade = moss[3] if is_left else moss[2]
        dark_shade = moss[2] if is_left else moss[1]
        c.hline(x1 + 1, x2 - 1, fy1, top_shade)
        c.hline(x1 + 1, x2 - 1, fy2, mid_shade)
        c.px(x2 - 1, fy1, mid_shade)
        c.px(x2 - 1, fy2, dark_shade)
        if not is_left:
            c.px(x2 - 2, fy2, dark_shade)

        # Open 3/4 top cedar frame (y1+1 .. fy1-1)
        ty1 = y1 + 1
        ty2 = fy1 - 1
        c.hline(x1 + 1, x2 - 1, ty1, cedar[5] if is_left else cedar[4])
        c.hline(x1 + 1, x2 - 1, ty2, cedar[5] if is_left else cedar[4])
        c.vline(x1 + 1, ty1, ty2, cedar[6] if is_left else cedar[5])
        c.vline(x2 - 1, ty1, ty2, cedar[3] if is_left else cedar[2])

        # Recessed tray interior compartments
        ix1, ix2 = x1 + 2, x2 - 2
        iy1, iy2 = ty1 + 1, ty2 - 1
        c.rect(ix1, iy1, ix2, iy2, dwood[1])
        mid_x = (ix1 + ix2) // 2
        c.vline(mid_x, iy1, iy2, cedar[3])
        return ix1, iy1, mid_x, ix2, iy2

    # Lower stepped trays (inner left x=3..11, y=8..15; inner right x=20..28, y=8..15)
    lx1, ly1, lmx, lx2, ly2 = draw_tray(3, 8, 11, 15, is_left=True, is_upper=False)
    # Lures in lower-left tray
    c.px(lx1, ly2, orange[4])
    c.px(lx1 + 1, ly2, orange[3])
    c.px(lmx + 1, ly2, steel[5])
    c.px(lx2, ly2, steel[3])

    rx1, ry1, rmx, rx2, ry2 = draw_tray(20, 8, 28, 15, is_left=False, is_upper=False)
    # Lures in lower-right tray
    c.px(rx1, ry2, foliage[5])
    c.px(rx1 + 1, ry2, yellow[4])
    c.px(rmx + 1, ry2, steel[4])
    c.px(rx2, ry2, steel[2])

    # Cast shadow from upper trays onto lower trays
    c.hline(4, 9, 10, cedar[0])
    c.hline(22, 27, 10, cedar[0])

    # Upper stepped trays (outer left x=1..9, y=2..9; outer right x=22..30, y=2..9)
    ulx1, uly1, ulmx, ulx2, uly2 = draw_tray(1, 2, 9, 9, is_left=True, is_upper=True)
    c.px(ulx1, uly1, teal[4])
    c.px(ulx1 + 1, uly2, teal[3])
    c.px(ulmx + 1, uly1, red[4])
    c.px(ulx2, uly2, yellow[4])

    urx1, ury1, urmx, urx2, ury2 = draw_tray(22, 2, 30, 9, is_left=False, is_upper=True)
    c.px(urx1, ury1, red[4])
    c.px(urx1 + 1, ury2, white[5])
    c.px(urmx + 1, ury1, yellow[5])
    c.px(urx2, ury2, yellow[3])

    # Brass cantilever linkage arms connecting box and stepped trays
    # Left outer & inner linkage bars
    c.line(2, 8, 4, 14, yellow[4])
    c.line(4, 14, 6, 18, yellow[3])
    c.line(8, 8, 10, 14, yellow[3])
    for px_x, px_y in [(2, 8), (4, 14), (6, 18), (8, 8), (10, 14)]:
        c.px(px_x, px_y, yellow[5])
        if px_y + 1 < 32:
            c.px(px_x, px_y + 1, yellow[0])

    # Right outer & inner linkage bars
    c.line(29, 8, 27, 14, yellow[3])
    c.line(27, 14, 25, 18, yellow[2])
    c.line(23, 8, 21, 14, yellow[2])
    for px_x, px_y in [(29, 8), (27, 14), (25, 18), (23, 8), (21, 14)]:
        c.px(px_x, px_y, yellow[4])
        if px_y + 1 < 32:
            c.px(px_x, px_y + 1, yellow[0])

    return c.img


def draw_skittle_return():
    c = PixelCanvas(48, 16)
    cedar = PALETTE["cedar"]
    wood = PALETTE["wood"]
    dwood = PALETTE["darkwood"]
    fwood = PALETTE["floorwood"]
    cream = PALETTE["cream"]
    steel = PALETTE["steel"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # Ground contact shadows under high-end chock and low-end log/forked stop
    c.hline(3, 10, 15, ink[0])
    c.hline(4, 9, 14, asphalt[0])
    c.hline(29, 45, 15, ink[0])
    c.px(28, 15, asphalt[0])
    c.px(46, 15, asphalt[0])

    # High-end wooden support chock/trestle under left side of sloping log (x=4..9, y=10..14)
    c.rect(4, 11, 9, 14, wood[0])
    c.vline(5, 11, 13, wood[4])
    c.vline(6, 11, 13, wood[3])
    c.vline(7, 11, 13, wood[2])
    c.vline(8, 11, 13, wood[1])

    # Back prong of the tall forked stop (drawn behind log end, x=38..41, y=1..8)
    c.line(40, 7, 39, 2, wood[3])
    c.line(39, 7, 38, 2, wood[0])
    c.line(41, 7, 40, 2, wood[0])
    c.vline(39, 2, 6, wood[4])
    c.px(38, 1, wood[0])
    c.px(39, 1, wood[6])  # 3/4 top end-grain cap
    c.px(40, 1, wood[0])
    c.px(39, 2, wood[5])

    # Slope helper: high on left (y_top=2 at x=2..11), descending to y_top=5 at right (x=32..43)
    def slope_dy(x):
        if x <= 11:
            return 0
        if x <= 21:
            return 1
        if x <= 31:
            return 2
        return 3

    # Sloping split-log channel (x=2..43)
    for x in range(2, 44):
        yt = 2 + slope_dy(x)
        # 3/4 top split plane + hollowed U-channel (5px) above curved bark front face (4px)
        c.px(x, yt + 0, cedar[0])
        c.px(x, yt + 1, cedar[6] if x < 18 else cedar[5])  # flat split back rim
        c.px(x, yt + 2, cedar[1] if (x % 7 != 0) else cedar[2])  # shaded upper inner groove wall
        c.px(x, yt + 3, cedar[2] if x > 20 else cedar[3])  # deep channel center
        c.px(x, yt + 4, cedar[4])  # lit lower inner groove wall
        c.px(x, yt + 5, cedar[6] if x < 22 else cedar[5])  # flat split front rim
        # Curved rough bark front belly
        bark_hi = dwood[4] if ((x + yt) % 4 != 0) else dwood[5]
        bark_mid = dwood[2] if ((x * 3) % 5 != 0) else dwood[3]
        c.px(x, yt + 6, bark_hi)
        c.px(x, yt + 7, bark_mid)
        c.px(x, yt + 8, dwood[1])
        c.px(x, yt + 9, dwood[0])

    # 3/4 left end-grain cap of the split log (x=1..3, y=2..11) showing U-hollowed cross-section
    c.vline(1, 4, 9, dwood[0])
    c.px(2, 3, cedar[0])
    c.px(2, 4, cedar[5])
    c.px(2, 5, cedar[1])  # hollowed notch dip
    c.px(3, 5, cedar[1])
    c.px(2, 6, cedar[2])
    c.px(2, 7, cedar[5])
    c.px(2, 8, cedar[4])
    c.px(2, 9, cedar[3])
    c.px(2, 10, dwood[1])
    c.px(2, 11, dwood[0])

    # Helper to draw a 7x7 polished hardwood skittle ball nestled in the channel
    def draw_polished_ball(cx, cy):
        # Cast shadow in channel to the right/bottom-right
        for sy in range(cy - 1, cy + 3):
            c.px(cx + 4, sy, cedar[0])
        c.px(cx + 3, cy + 2, cedar[0])

        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if d2 > 11:
                    continue
                x, y = cx + dx, cy + dy
                # Outer perimeter outline using darkest floorwood shade
                if d2 >= 8:
                    if dx < 0 and dy < 0:
                        c.px(x, y, fwood[1])
                    else:
                        c.px(x, y, fwood[0])
                else:
                    # Top-left spherical lighting + glossy specular pinpoint
                    if dx == -1 and dy == -1:
                        c.px(x, y, cream[6])
                    elif (dx == -1 and dy == -2) or (dx == -2 and dy == -1):
                        c.px(x, y, fwood[5])
                    elif dx + dy <= -1:
                        c.px(x, y, fwood[4])
                    elif dx + dy <= 1:
                        c.px(x, y, fwood[3])
                    elif dx == 1 and dy == 2:
                        c.px(x, y, fwood[1])
                    else:
                        c.px(x, y, fwood[2])

        # Re-draw split-log front inner bevel & rim across bottom row so ball sits INSIDE channel
        yt_here = 2 + slope_dy(cx)
        rim_y = yt_here + 5
        for rx in range(cx - 1, cx + 2):
            c.px(rx, rim_y, cedar[5] if rx < 24 else cedar[4])
            c.px(rx, rim_y + 1, dwood[4])

    # Three polished wooden balls queued along the sloping channel toward the low-end stop
    draw_polished_ball(21, 5)  # Ball 3 (uphill, y=2..8)
    draw_polished_ball(28, 6)  # Ball 2 (middle, y=3..9)
    draw_polished_ball(35, 7)  # Ball 1 (lowest, resting against forked stop, y=4..10)

    # Tall forked stop base post & front prong at the low right end (x=40..46, y=1..14)
    # Stout vertical mortised base post (x=40..44, y=8..14)
    c.rect(40, 8, 44, 14, wood[0])
    c.vline(41, 8, 13, wood[4])
    c.vline(42, 8, 13, wood[3])
    c.vline(43, 8, 13, wood[1])

    # Forged iron strap clamping the stop post to the split-log end (y=11..12)
    c.hline(39, 44, 11, steel[0])
    c.px(40, 11, steel[4])
    c.px(41, 11, steel[5])
    c.px(42, 11, steel[3])
    c.px(43, 11, steel[2])
    c.hline(39, 44, 12, steel[1])

    # Fork crotch saddle at y=7..8 catching Ball 1
    c.px(40, 7, wood[5])
    c.px(41, 7, wood[5])
    c.px(42, 7, wood[4])
    c.px(41, 8, wood[4])

    # Tall front-right prong rising to y=1..2 (leaving open V-fork gap at x=41..42, y=1..6)
    c.line(42, 7, 43, 2, wood[0])
    c.line(43, 7, 44, 2, wood[5])
    c.line(44, 8, 45, 2, wood[3])
    c.line(45, 8, 46, 3, wood[0])
    c.px(45, 7, wood[1])
    c.px(45, 6, wood[1])
    # 3/4 top end-grain cap on front prong
    c.hline(43, 45, 1, wood[0])
    c.px(44, 2, wood[6])
    c.px(45, 2, wood[5])
    c.px(46, 2, wood[0])

    return c.img


def draw_berry_strainer_bag():
    c = PixelCanvas(32, 32)
    wood = PALETTE["wood"]
    dwood = PALETTE["darkwood"]
    cream = PALETTE["cream"]
    kinari = PALETTE["kinari"]
    pink = PALETTE["pink"]
    rooftile = PALETTE["rooftile"]
    straw = PALETTE["straw"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # Contact shadows under back tripod leg, cream crock, and front tripod legs
    c.hline(5, 8, 24, asphalt[0])
    c.hline(6, 7, 24, ink[0])
    c.hline(1, 4, 29, ink[0])
    c.px(5, 29, asphalt[0])
    c.hline(26, 29, 29, ink[0])
    c.px(25, 29, asphalt[0])
    c.hline(9, 21, 29, ink[0])
    c.hline(10, 20, 30, ink[0])
    c.px(9, 30, asphalt[0])
    c.px(21, 30, asphalt[0])

    # 1. Third (back) stout wooden tripod leg (top post x=12..15, y=1..4 -> foot x=5..8, y=23)
    for y in range(1, 24):
        xl = int(round(12 - (y - 1) * 7.0 / 22.0))
        c.px(xl, y, dwood[0])
        c.px(xl + 1, y, wood[3])
        c.px(xl + 2, y, wood[2])
        c.px(xl + 3, y, dwood[0])
    # 3/4 top end-grain cap on back leg
    c.hline(12, 15, 1, dwood[0])
    c.px(13, 2, wood[5])
    c.px(14, 2, wood[4])
    c.hline(5, 8, 23, dwood[0])

    # 2. Cream stoneware crock centered at x=15 (x=9..21, y=20..29)
    # Rolled top rim and dark berry-juice-filled open 3/4 mouth (y=20..23)
    c.hline(11, 19, 20, cream[0])
    c.px(10, 21, cream[0])
    c.px(20, 21, cream[0])
    c.hline(11, 19, 21, cream[4])
    c.px(11, 21, cream[5])
    c.px(19, 21, cream[2])

    # Open crock mouth at y=21..22 showing pooled dark purple strained juice
    c.hline(12, 18, 21, ink[1])
    c.px(9, 22, cream[0])
    c.px(10, 22, cream[6])
    c.hline(11, 19, 22, pink[0])
    c.hline(13, 17, 22, pink[1])
    c.px(15, 22, pink[3])  # concentric glint where juice drips in
    c.px(14, 22, pink[2])
    c.px(20, 22, cream[3])
    c.px(21, 22, cream[0])

    # Front rolled rim of crock (y=23)
    c.px(9, 23, cream[0])
    c.hline(10, 13, 23, cream[6])
    c.hline(14, 17, 23, cream[5])
    c.hline(18, 19, 23, cream[3])
    c.px(20, 23, cream[2])
    c.px(21, 23, cream[0])

    # Small stoneware lug handles on sides of crock (y=24..25)
    c.px(8, 24, cream[0])
    c.px(8, 25, cream[0])
    c.px(9, 24, cream[5])
    c.px(9, 25, cream[3])
    c.px(22, 24, cream[0])
    c.px(22, 25, cream[0])
    c.px(21, 24, cream[2])
    c.px(21, 25, cream[1])

    # Crock cylindrical body (y=24..28) shaded left-to-right with glaze highlight
    for y in range(24, 29):
        is_band = (y == 26)
        c.px(9, y, cream[0])
        c.px(10, y, cream[3] if is_band else cream[4])
        c.px(11, y, cream[5] if (is_band or y == 28) else cream[6])
        c.px(12, y, cream[5] if (is_band or y == 28) else cream[6])
        c.px(13, y, cream[4] if is_band else cream[5])
        c.px(14, y, cream[4] if is_band else cream[5])
        c.px(15, y, cream[4] if is_band else cream[5])
        c.px(16, y, cream[3] if is_band else cream[4])
        c.px(17, y, cream[3] if is_band else cream[4])
        c.px(18, y, cream[2] if is_band else cream[3])
        c.px(19, y, cream[1] if is_band else cream[2])
        c.px(20, y, cream[1])
        c.px(21, y, cream[0])

    # Rounded crock base at y=28..29
    c.px(9, 28, None)
    c.px(21, 28, None)
    c.px(10, 28, cream[0])
    c.px(20, 28, cream[0])
    c.hline(11, 14, 28, cream[4])
    c.hline(15, 17, 28, cream[3])
    c.hline(18, 19, 28, cream[2])
    c.hline(11, 19, 29, cream[0])

    # 3. Plump purple-stained cloth bag sagging between the 3 legs (x=8..22, y=4..18)
    # Pointed bottom lands at (15, 18), leaving y=19 cleanly above crock mouth (y=20..22)
    bag_spans = {
        4: (10, 20),
        5: (9, 21),
        6: (9, 21),
        7: (9, 21),
        8: (8, 22),
        9: (8, 22),
        10: (8, 22),
        11: (8, 22),
        12: (8, 22),
        13: (8, 22),
        14: (9, 21),
        15: (11, 19),
        16: (13, 17),
        17: (14, 16),
        18: (15, 15),
    }

    for y, (bx1, bx2) in bag_spans.items():
        for x in range(bx1, bx2 + 1):
            is_edge = (x == bx1 or x == bx2)
            # Irregular purple juice wicking line around y=7..8
            stain_top = 8 + ((x * 5) % 2) - (1 if x in (13, 14, 17) else 0)
            if y < stain_top:
                # Unstained / lightly damp natural linen rim at top of bag
                if is_edge or y == 4:
                    c.px(x, y, kinari[0])
                elif x < 13:
                    c.px(x, y, kinari[4])
                elif x < 18:
                    c.px(x, y, kinari[3])
                else:
                    c.px(x, y, kinari[2])
            else:
                # Plump purple berry-stained cloth belly & pointed bottom
                if y == 18:
                    c.px(x, y, pink[0])
                elif is_edge:
                    c.px(x, y, pink[0] if x < 16 else ink[1])
                elif y == stain_top:
                    c.px(x, y, pink[4] if x < 15 else pink[3])
                else:
                    # Spherical plump shading + converging vertical folds
                    rel = (x - bx1) / max(1, (bx2 - bx1))
                    if rel < 0.25 and y <= 13:
                        c.px(x, y, pink[4] if (y in (10, 11) and x in (10, 11)) else pink[3])
                    elif rel < 0.52:
                        c.px(x, y, pink[2])
                    elif rel < 0.76:
                        c.px(x, y, pink[1])
                    else:
                        c.px(x, y, rooftile[1] if y < 14 else pink[0])

    #Cloth tension creases converging toward pointed dripping bottom (15, 18)
    c.line(12, 12, 14, 16, pink[1])
    c.line(16, 11, 15, 17, rooftile[1])
    c.px(15, 17, pink[1])
    c.px(15, 18, pink[0])  # sharp pointed bottom right above crock mouth

    # Open 3/4 mouth of cloth bag filled with dark crushed purple berries (x=10..20, y=5..6)
    c.hline(11, 19, 5, ink[0])
    c.hline(10, 20, 6, pink[0])
    c.px(12, 5, pink[1])
    c.px(13, 6, pink[2])
    c.px(15, 5, ink[2])
    c.px(16, 6, pink[1])
    c.px(18, 5, pink[0])
    c.hline(11, 19, 7, kinari[2])
    c.hline(12, 16, 7, kinari[4])  # front cloth rim catching top-left light

    # Gathered cloth ears pulled toward the 3 tripod legs
    c.px(8, 5, kinari[3])
    c.px(8, 6, kinari[1])
    c.px(22, 5, kinari[2])
    c.px(22, 6, kinari[0])
    c.px(14, 4, kinari[3])

    # 4. Front-left & front-right stout wooden tripod legs
    # Front-left leg: top x=4..7, y=3 -> foot x=1..4, y=28
    for y in range(3, 29):
        xl = int(round(4 - (y - 3) * 3.0 / 25.0))
        c.px(xl, y, wood[0])
        c.px(xl + 1, y, wood[5] if y < 18 else wood[4])
        c.px(xl + 2, y, wood[3] if (y % 5 != 0) else wood[4])
        c.px(xl + 3, y, wood[0])
    c.hline(4, 7, 3, wood[0])
    c.px(5, 4, wood[6])  # 3/4 top end-grain cap
    c.px(6, 4, wood[5])
    c.hline(1, 4, 28, wood[0])

    # Front-right leg: top x=23..26, y=3 -> foot x=26..29, y=28
    for y in range(3, 29):
        xr = int(round(23 + (y - 3) * 3.0 / 25.0))
        c.px(xr, y, wood[0])
        c.px(xr + 1, y, wood[4] if y < 16 else wood[3])
        c.px(xr + 2, y, wood[2] if (y % 6 != 0) else wood[1])
        c.px(xr + 3, y, wood[0])
    c.hline(23, 26, 3, wood[0])
    c.px(24, 4, wood[6])  # 3/4 top end-grain cap
    c.px(25, 4, wood[4])
    c.hline(26, 29, 28, wood[0])

    # 5. Hemp twine lashings tying the sagging bag corners to all three stout wooden legs
    # Left leg lashing & cord
    c.hline(4, 7, 5, straw[2])
    c.px(5, 5, straw[4])
    c.px(6, 5, straw[3])
    c.px(7, 5, straw[4])
    c.px(8, 5, straw[3])
    # Right leg lashing & cord
    c.hline(23, 26, 5, straw[1])
    c.px(24, 5, straw[3])
    c.px(25, 5, straw[2])
    c.px(23, 5, straw[3])
    c.px(22, 5, straw[2])
    # Back leg lashing & cord
    c.hline(12, 15, 3, straw[1])
    c.px(13, 3, straw[4])
    c.px(14, 3, straw[3])
    c.px(14, 4, straw[3])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-foldout-tackle-box", (32, 32), draw_foldout_tackle_box()),
        ("fa-lodge-skittle-return", (48, 16), draw_skittle_return()),
        ("fa-lodge-berry-strainer-bag", (32, 32), draw_berry_strainer_bag()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()