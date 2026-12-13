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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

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
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def line(self, x1, y1, x2, y2, color):
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def render_region(self, coords, shade_fn, outline_color):
        region = {(x, y) for (x, y) in coords if 0 <= x < self.w and 0 <= y < self.h}
        for x, y in region:
            is_border = (
                (x - 1, y) not in region
                or (x + 1, y) not in region
                or (x, y - 1) not in region
                or (x, y + 1) not in region
            )
            if is_border:
                self.px(x, y, outline_color)
            else:
                self.px(x, y, shade_fn(x, y))


def scanlines_to_set(spans_by_y):
    pts = set()
    for y, spans in spans_by_y.items():
        if isinstance(spans[0], int):
            spans = [spans]
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pearwood_swan_neck_spinet():
    c = PixelCanvas(48, 32)
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the three curved feet and spinet belly
    c.hline(6, 12, 29, asp[1])
    c.hline(7, 11, 29, asp[0])
    c.hline(7, 10, 30, asp[1])

    c.hline(23, 29, 29, asp[1])
    c.hline(24, 28, 29, asp[0])
    c.hline(25, 28, 30, asp[1])

    c.hline(36, 42, 27, asp[1])
    c.hline(37, 41, 27, asp[0])
    c.hline(38, 41, 28, asp[1])

    c.hline(12, 23, 28, asp[1])
    c.hline(14, 21, 28, asp[0])

    # 2. Three curved cabriole feet
    # Foot 1: Front-left curved foot (flaring left with scrolled pad)
    foot1 = scanlines_to_set({
        21: (8, 11),
        22: (7, 11),
        23: (7, 10),
        24: (7, 10),
        25: (8, 11),
        26: (8, 11),
        27: (6, 11),
        28: (6, 10),
    })
    c.render_region(foot1, lambda x, y: fw[4] if x <= 8 else fw[3], fw[0])
    c.px(8, 22, fw[5])
    c.px(8, 23, fw[5])
    c.px(7, 27, fw[5])
    c.px(8, 27, fw[4])
    c.px(9, 25, fw[3])
    c.px(10, 26, fw[2])

    # Foot 2: Front-middle curved foot (flaring right with scrolled pad)
    foot2 = scanlines_to_set({
        21: (24, 27),
        22: (25, 28),
        23: (25, 29),
        24: (25, 28),
        25: (24, 27),
        26: (24, 27),
        27: (24, 29),
        28: (25, 29),
    })
    c.render_region(foot2, lambda x, y: fw[4] if x <= 26 else fw[2], fw[0])
    c.px(26, 22, fw[4])
    c.px(26, 23, fw[5])
    c.px(27, 27, fw[4])
    c.px(28, 27, fw[3])

    # Foot 3: Far-right rear/tail curved foot
    foot3 = scanlines_to_set({
        18: (37, 40),
        19: (38, 41),
        20: (38, 42),
        21: (38, 41),
        22: (37, 40),
        23: (37, 40),
        24: (37, 42),
        25: (38, 42),
    })
    c.render_region(foot3, lambda x, y: fw[3] if x <= 39 else fw[1], fw[0])
    c.px(39, 19, fw[4])
    c.px(39, 20, fw[4])
    c.px(39, 24, fw[4])
    c.px(40, 24, fw[3])

    # 3. Main honey-colored spinet body + rising curled swan-neck tip at far right
    body_spans = {
        4: (39, 43),
        5: (37, 44),
        6: (36, 45),
        7: (36, 45),
        8: [(36, 39), (41, 45)],
        9: [(36, 39), (41, 45)],
        10: (40, 45),
        11: [(5, 34), (39, 45)],
        12: (4, 44),
        13: (3, 43),
        14: (3, 42),
        15: (3, 41),
        16: (3, 40),
        17: (3, 39),
        18: (3, 37),
        19: (4, 35),
        20: (4, 33),
        21: (5, 31),
        22: (6, 29),
    }
    body_pts = scanlines_to_set(body_spans)

    def body_shader(x, y):
        if x >= 36 and y <= 14:
            # Curled swan-neck shading
            if y <= 6:
                return fw[5] if x <= 41 else fw[4]
            if x <= 39 and y <= 9:
                return fw[4]
            if x <= 42:
                return fw[4] if y <= 11 else fw[3]
            return fw[2]
        # Main front and rounded left pear cheek
        if x <= 6:
            return fw[5] if x <= 4 and y <= 17 else fw[4]
        if y <= 16:
            return fw[4] if x <= 26 else fw[3]
        if y >= 20:
            return fw[1] if x >= 22 else fw[2]
        return fw[3] if x <= 26 else fw[2]

    c.render_region(body_pts, body_shader, fw[0])

    # Sculpted spiral detail on the curled swan-neck tip
    c.px(39, 5, fw[5])
    c.px(40, 5, fw[5])
    c.px(38, 6, fw[5])
    c.px(37, 7, fw[5])
    c.px(38, 7, fw[0])
    c.px(37, 8, fw[4])
    c.px(38, 8, fw[3])
    c.px(42, 7, fw[4])
    c.px(43, 8, fw[3])
    c.px(44, 9, fw[2])
    c.px(44, 10, fw[2])
    c.px(43, 11, fw[3])
    c.px(41, 12, fw[4])
    c.px(40, 13, fw[4])

    # 4. Open soundboard & golden strings visible beneath the propped lid
    for y, (x1, x2) in [
        (11, (16, 34)),
        (12, (6, 36)),
        (13, (5, 37)),
        (14, (5, 36)),
        (15, (5, 35)),
    ]:
        for x in range(x1, x2 + 1):
            c.px(x, y, cd[3] if y == 11 else (cd[5] if x < 24 else cd[4]))

    # Horizontal brass harp strings across the soundboard
    for x in range(15, 34):
        c.px(x, 12, yl[4] if x % 2 == 0 else yl[3])
    for x in range(7, 36):
        c.px(x, 13, yl[5] if x % 3 == 0 else yl[3])
    for x in range(7, 34):
        c.px(x, 14, yl[4] if x % 2 == 1 else cd[4])

    # Soundboard bridge and dark sound-hole rosette
    c.line(13, 15, 30, 12, fw[2])
    c.px(32, 14, fw[1])
    c.px(33, 14, fw[2])

    # Front rail molding separating soundboard from front apron
    c.hline(4, 38, 16, fw[0])
    c.hline(5, 7, 17, fw[5])
    c.hline(24, 34, 17, fw[4])
    c.hline(35, 38, 17, fw[3])

    # Recessed decorative wood panel on right front face
    c.rect(25, 18, 33, 20, fw[2])
    c.hline(25, 32, 18, fw[1])
    c.hline(26, 33, 20, fw[3])
    c.px(25, 19, fw[1])

    # 5. Lid prop stick holding the pear-shaped lid open
    c.line(28, 15, 30, 9, yl[5])
    c.line(29, 15, 31, 9, fw[0])
    c.px(27, 15, fw[0])

    # 6. Propped pear-shaped honey-wood lid (bulbous left, tapered right nose)
    lid_spans = {
        2: (8, 16),
        3: (6, 19),
        4: (4, 22),
        5: (3, 25),
        6: (3, 29),
        7: (3, 32),
        8: (3, 33),
        9: (4, 31),
        10: (5, 26),
        11: (6, 20),
        12: (8, 15),
    }
    lid_pts = scanlines_to_set(lid_spans)

    def lid_shader(x, y):
        # Top-left warm honey sheen and curved wood grain
        if y <= 5 and x <= 17:
            return fw[5]
        if (x + y * 2) % 7 == 0 and x <= 25:
            return fw[5] if x <= 18 else fw[4]
        if x >= 26 or y >= 10:
            return fw[3]
        return fw[4]

    c.render_region(lid_pts, lid_shader, fw[0])
    # Specular honey glint on upper-left pear dome + warm lower rim bevel
    c.hline(8, 12, 4, yl[4])
    c.hline(7, 10, 5, yl[4])
    c.hline(9, 14, 11, fw[5])
    c.hline(15, 19, 10, fw[5])
    c.hline(20, 25, 9, fw[4])
    c.hline(26, 30, 8, fw[4])

    # 7. Short ivory keyboard with scrolled wooden cheek blocks
    # Wooden keybed and cheeks (x=7..23, y=14..20)
    c.hline(7, 23, 14, fw[0])
    for y in range(15, 20):
        c.px(7, y, fw[0])
        c.px(23, y, fw[0])
    c.vline(8, 15, 19, fw[4])
    c.px(8, 15, fw[5])
    c.vline(22, 15, 19, fw[3])
    c.hline(7, 23, 20, fw[0])
    c.hline(8, 22, 19, fw[3])
    c.hline(8, 15, 19, fw[4])

    # Ivory natural keys (x=9..21, y=15..18)
    for x in range(9, 22):
        is_gap = (x - 9) % 2 == 1
        c.px(x, 15, cr[5] if not is_gap else cr[3])
        c.px(x, 16, cr[6] if not is_gap else cr[4])
        c.px(x, 17, cr[6] if not is_gap else cr[4])
        c.px(x, 18, cr[3] if not is_gap else cr[0])

    # Dark ebony sharp keys grouped along the upper row
    for sx in (10, 12, 16, 18, 20):
        c.px(sx, 15, dw[1])
        c.px(sx, 16, dw[2])

    return c.img


def draw_linden_leaf_canopy_chair():
    c = PixelCanvas(32, 48)
    fol = PAL["foliage"]
    mos = PAL["moss"]
    ced = PAL["cedar"]
    wd = PAL["wood"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the two splayed root feet
    c.hline(3, 12, 44, asp[1])
    c.hline(4, 11, 44, asp[0])
    c.hline(2, 12, 45, asp[1])
    c.hline(4, 10, 45, asp[0])
    c.hline(4, 9, 46, asp[1])

    c.hline(19, 28, 44, asp[1])
    c.hline(20, 27, 44, asp[0])
    c.hline(19, 29, 45, asp[1])
    c.hline(21, 27, 45, asp[0])
    c.hline(22, 27, 46, asp[1])

    c.hline(12, 19, 41, asp[1])
    c.hline(11, 13, 42, asp[1])
    c.hline(18, 20, 42, asp[1])

    # 2. Thick stem running down the back + splitting into two splayed root feet
    stem_and_roots = scanlines_to_set({
        15: (13, 18),
        16: (13, 18),
        17: (13, 18),
        18: (13, 18),
        19: (13, 18),
        20: (13, 18),
        21: (13, 18),
        22: (12, 19),
        23: (12, 19),
        24: (12, 19),
        33: (12, 19),
        34: (12, 19),
        35: (11, 20),
        36: (10, 21),
        37: (9, 22),
        38: [(8, 14), (15, 16), (17, 23)],
        39: [(7, 13), (15, 16), (18, 24)],
        40: [(5, 12), (19, 26)],
        41: [(4, 11), (20, 27)],
        42: [(3, 10), (21, 28)],
        43: [(2, 9), (22, 29)],
        44: [(2, 5), (7, 9), (22, 24), (26, 29)],
    })

    def root_shader(x, y):
        if y <= 24:
            # Thick vertical backrest stem with bark volume
            if x == 14:
                return wd[6] if y % 3 != 0 else wd[5]
            if x == 15:
                return wd[5] if (x + y) % 4 != 0 else wd[3]
            if x == 16:
                return wd[3]
            return wd[2]
        if y <= 36:
            # Trunk directly under seat overhang (shaded at top)
            if y == 34:
                return wd[2] if x <= 15 else wd[1]
            if x <= 14:
                return wd[5]
            if x <= 16:
                return wd[4]
            return wd[2]
        # Splayed left and right gnarled root feet
        if x < 15:
            # Left root foot catches top-left light along upper edge
            dist_top = (x + y)
            if x <= 6 and y >= 41:
                return wd[5] if y <= 42 else wd[4]
            return wd[5] if dist_top % 5 in (0, 1, 2) and x <= 10 else wd[3]
        if x > 16:
            # Right root foot shaded slightly deeper on right/lower side
            if x <= 22 and y <= 40:
                return wd[4]
            return wd[3] if y <= 41 and x <= 25 else wd[2]
        return wd[1]

    c.render_region(stem_and_roots, root_shader, wd[0])
    # Extra root highlights and gnarled bark ridges
    c.line(11, 37, 5, 42, wd[5])
    c.px(4, 43, wd[6])
    c.px(3, 43, wd[5])
    c.px(8, 43, wd[4])
    c.line(19, 37, 25, 42, wd[4])
    c.px(27, 43, wd[4])
    c.px(23, 43, wd[3])

    # 3. Pale wooden seat (3/4 top plane y=24..30 + sculpted front thickness y=31..34)
    seat_pts = scanlines_to_set({
        24: (8, 23),
        25: (6, 25),
        26: (5, 26),
        27: (5, 26),
        28: (5, 26),
        29: (5, 26),
        30: (5, 26),
        31: (5, 26),
        32: (5, 26),
        33: (6, 25),
        34: (8, 23),
    })

    def seat_shader(x, y):
        # Top plane of pale wooden seat (y=25..30)
        if y <= 30:
            if y == 25:
                # Subtle cast shadow from overhanging leaf canopy
                return ced[4] if x <= 16 else ced[3]
            if y == 30:
                # Crisp front-top chamfer highlight
                return ced[6] if x <= 19 else ced[5]
            # Ergonomic carved seat scoop grain
            if y in (27, 28) and 10 <= x <= 20 and (x + y) % 3 == 0:
                return ced[4]
            return ced[6] if x <= 16 else ced[5]
        # Front vertical carved edge (y=31..33)
        if y == 31:
            return ced[4] if x <= 14 else (ced[3] if x <= 21 else ced[2])
        if x <= 11:
            return ced[4]
        if x <= 18:
            return ced[3]
        return ced[2] if x <= 22 else ced[1]

    c.render_region(seat_pts, seat_shader, ced[0])

    # Stem socket notch joining into the back edge of the pale wooden seat
    c.hline(13, 18, 24, wd[0])
    c.hline(14, 17, 24, wd[3])
    c.px(14, 24, wd[5])
    c.hline(13, 18, 25, ced[0])

    # 4. Shaded vaulted underside of the curling leaf canopy (flanking the backrest stem)
    underside_pts = scanlines_to_set({
        13: [(5, 12), (19, 26)],
        14: [(5, 13), (18, 26)],
        15: [(6, 13), (18, 25)],
        16: [(7, 13), (18, 24)],
        17: [(8, 13), (18, 23)],
        18: [(10, 13), (18, 21)],
    })
    c.render_region(
        underside_pts,
        lambda x, y: fol[2] if x < 14 and y <= 15 else fol[1],
        fol[0],
    )

    # 5. Single heart-shaped linden leaf curling forward over the seat
    leaf_pts = scanlines_to_set({
        2: [(7, 11), (20, 24)],
        3: [(5, 13), (18, 26)],
        4: [(4, 14), (17, 27)],
        5: (3, 28),
        6: (2, 29),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (6, 25),
        14: (8, 23),
        15: (10, 21),
        16: (12, 20),
        17: (13, 19),
        18: (14, 19),
        19: (15, 18),
        20: (16, 17),
    })

    def leaf_shader(x, y):
        # Top-left lit heart lobe vs shaded right lobe & downward front curl
        if y >= 15:
            return fol[3] if x <= 16 else fol[2]
        if y >= 12:
            return fol[4] if x <= 16 else fol[3]
        if x <= 13:
            if y <= 7 and 5 <= x <= 11:
                return fol[6]
            return fol[5]
        if x <= 18:
            return fol[5] if y <= 8 else fol[4]
        if x <= 24:
            return fol[4] if y <= 8 else fol[3]
        return fol[2]

    c.render_region(leaf_pts, leaf_shader, fol[0])

    # Thick stem crest emerging from the heart cleft at the back of the leaf
    c.vline(14, 3, 5, wd[0])
    c.vline(17, 3, 5, wd[0])
    c.px(15, 3, wd[5])
    c.px(16, 3, wd[3])
    c.px(15, 4, mos[4])
    c.px(16, 4, mos[3])
    c.px(15, 5, mos[5])
    c.px(16, 5, mos[3])

    # Linden leaf central midrib and curving pinnate lateral veins
    for y in range(6, 15):
        c.px(15, y, fol[6] if y <= 11 else fol[5])
        if y <= 13:
            c.px(16, y, fol[4] if y <= 10 else fol[3])
    for y in range(15, 19):
        c.px(16, y, fol[5] if y <= 16 else fol[4])

    # Left sunlit lateral veins
    c.line(14, 7, 8, 4, fol[6])
    c.line(14, 9, 6, 7, fol[6])
    c.line(14, 11, 7, 10, fol[6])
    c.line(14, 13, 10, 12, fol[5])

    # Right lateral veins
    c.line(17, 7, 23, 4, fol[5])
    c.line(17, 9, 25, 7, fol[5])
    c.line(17, 11, 24, 10, fol[4])
    c.line(17, 13, 21, 12, fol[4])

    return c.img


def draw_acorn_cap_ink_desk():
    c = PixelCanvas(48, 32)
    cha = PAL["cha"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    ink = PAL["ink"]
    cw = PAL["coolwhite"]
    st = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Soft opaque ground contact shadows under both carved acorns
    c.hline(6, 16, 28, asp[0])
    c.hline(5, 17, 29, asp[1])
    c.hline(7, 15, 29, asp[0])
    c.hline(8, 14, 30, asp[1])

    c.hline(32, 42, 28, asp[0])
    c.hline(31, 43, 29, asp[1])
    c.hline(33, 41, 29, asp[0])
    c.hline(34, 40, 30, asp[1])

    # 2. Recessed dark oak support stretcher tucked under the slab between the two acorns
    c.rect(16, 17, 32, 21, cha[0])
    c.hline(17, 31, 18, cha[1])
    c.hline(17, 25, 19, cha[2])
    c.hline(26, 31, 19, cha[1])
    c.hline(17, 31, 20, cha[1])

    # 3. Two carved acorn pedestals (smooth plump glossy nuts + rough scaly caps)
    def draw_carved_acorn(cx, is_left):
        # Smooth plump acorn nut (11px wide, tapering to pointed bottom apex)
        nut_pts = scanlines_to_set({
            20: (cx - 5, cx + 5),
            21: (cx - 5, cx + 5),
            22: (cx - 5, cx + 5),
            23: (cx - 5, cx + 5),
            24: (cx - 5, cx + 5),
            25: (cx - 5, cx + 5),
            26: (cx - 5, cx + 5),
            27: (cx - 4, cx + 4),
            28: (cx - 3, cx + 3),
            29: (cx - 1, cx + 1),
        })

        def nut_shader(x, y):
            dx = x - cx
            if y == 21:
                return fw[2] if dx <= 0 else fw[1]
            if is_left:
                if dx in (-3, -2) and 22 <= y <= 25:
                    return fw[5]
                if dx <= 0 and y <= 26:
                    return fw[4]
                if dx <= 2 and y <= 27:
                    return fw[3]
                return fw[2] if dx <= 3 and y <= 27 else fw[1]
            else:
                if dx == -3 and 22 <= y <= 24:
                    return fw[5]
                if dx <= -1 and y <= 26:
                    return fw[4]
                if dx <= 1 and y <= 26:
                    return fw[3]
                return fw[2] if dx <= 2 and y <= 27 else fw[1]

        c.render_region(nut_pts, nut_shader, fw[0])
        c.px(cx, 28, fw[2] if is_left else fw[1])

        # Overhanging rough cross-hatched scaly acorn cap (13px wide)
        cap_pts = scanlines_to_set({
            17: (cx - 6, cx + 6),
            18: (cx - 6, cx + 6),
            19: (cx - 6, cx + 6),
            20: (cx - 6, cx + 6),
        })

        def cap_shader(x, y):
            dx = x - cx
            bump = (x + y) % 2 == 0
            if y == 18 and not bump:
                return wd[2] if dx <= 0 else wd[1]
            if is_left:
                if dx <= -2:
                    return wd[6] if bump else wd[4]
                if dx <= 2:
                    return wd[5] if bump else wd[3]
                return wd[3] if bump else wd[2]
            else:
                if dx <= -2:
                    return wd[5] if bump else wd[3]
                if dx <= 2:
                    return wd[4] if bump else wd[2]
                return wd[2] if bump else wd[1]

        c.render_region(cap_pts, cap_shader, wd[0])
        # Scalloped zigzag lower cap teeth gripping the nut at y=21
        for tx in range(cx - 5, cx + 6, 2):
            c.px(tx, 20, wd[4] if tx < cx else wd[2])
            c.px(tx, 21, wd[0])

    draw_carved_acorn(11, is_left=True)
    draw_carved_acorn(37, is_left=False)

    # 4. Broad oak writing slab (top plane y=5..13 + front plank thickness y=14..17)
    slab_pts = scanlines_to_set({
        5: (5, 33),
        6: (4, 44),
        7: (3, 45),
        8: (2, 45),
        9: (2, 45),
        10: (2, 45),
        11: (2, 45),
        12: (2, 45),
        13: (2, 45),
        14: (2, 45),
        15: (2, 45),
        16: (3, 44),
        17: (4, 43),
    })

    def slab_shader(x, y):
        # Top writing plane (y=6..13)
        if y <= 13:
            if y == 6 or (x == 3 and y <= 12):
                return cha[7] if x <= 28 else cha[6]
            if y == 13:
                # Crisp front-top chamfer edge separating top plane from front face
                if x <= 19:
                    return cha[7]
                return cha[6] if x <= 34 else cha[5]
            return cha[6] if x <= 27 else cha[5]
        # Front vertical oak slab thickness (y=14..16)
        if y == 14:
            if x <= 18:
                return cha[4]
            return cha[3] if x <= 33 else cha[2]
        if y == 15:
            if x <= 18:
                return cha[3]
            return cha[2] if x <= 33 else cha[1]
        return cha[2] if x <= 16 else cha[1]

    c.render_region(slab_pts, slab_shader, cha[0])

    # Oak woodgrain streaks and carved pen-rest groove on the writing slab
    c.hline(8, 24, 7, cha[3])
    c.px(8, 7, cha[2])
    c.px(24, 7, cha[2])
    c.hline(8, 24, 8, cha[7])

    c.hline(6, 15, 10, cha[5])
    c.hline(10, 18, 11, cha[7])
    c.hline(18, 27, 10, cha[5])
    c.hline(14, 24, 12, cha[5])
    c.hline(28, 39, 12, cha[4])
    c.hline(25, 32, 9, cha[5])

    # Small vertical plank grain notches on the thick front oak face
    c.px(11, 15, cha[2])
    c.px(12, 16, cha[1])
    c.px(26, 14, cha[2])
    c.px(26, 15, cha[1])
    c.px(38, 14, cha[1])

    # Subtle cast shadow around the raised acorn-cap inkwell at the back-right corner
    c.vline(30, 7, 9, cha[4])
    c.hline(32, 42, 11, cha[4])
    c.hline(34, 41, 11, cha[3])

    # 5. Raised carved acorn cap at the back-right corner + sunken black ink well
    raised_cap_pts = scanlines_to_set({
        2: (35, 40),
        3: (33, 42),
        4: (32, 43),
        5: (31, 44),
        6: (31, 44),
        7: (31, 44),
        8: (32, 43),
        9: (33, 42),
        10: (34, 41),
    })

    def raised_cap_shader(x, y):
        bump = (x + y) % 2 == 0
        # Upper carved rim surrounding the ink well
        if y == 3:
            return wd[6] if x <= 37 else wd[4]
        if x <= 33 and y <= 7:
            return wd[6] if bump else wd[5]
        # Front scaly turret wall (y=7..9)
        if x <= 36:
            return wd[5] if bump else wd[3]
        if x <= 39:
            return wd[4] if bump else wd[2]
        return wd[3] if bump else wd[1]

    c.render_region(raised_cap_pts, raised_cap_shader, wd[0])

    # Scalloped scaly base teeth sitting into the oak writing slab at y=10
    for sx in (35, 37, 39):
        c.px(sx, 9, wd[4] if sx <= 37 else wd[2])
        c.px(sx, 10, wd[0])

    # Sunken black ink well reservoir inside the raised acorn cap (x=34..41, y=4..7)
    c.hline(35, 40, 4, wd[0])
    c.hline(35, 40, 8, wd[5])
    c.px(39, 8, wd[3])
    c.px(40, 8, wd[2])

    ink_pts = [
        (34, 5), (35, 5), (36, 5), (37, 5), (38, 5), (39, 5), (40, 5), (41, 5),
        (34, 6), (35, 6), (36, 6), (37, 6), (38, 6), (39, 6), (40, 6), (41, 6),
        (35, 7), (36, 7), (37, 7), (38, 7), (39, 7), (40, 7),
    ]
    for ix, iy in ink_pts:
        c.px(ix, iy, ink[0])

    # Glossy dark ink depth + crisp top-left liquid specular glint
    c.px(37, 6, ink[1])
    c.px(38, 6, ink[1])
    c.px(39, 6, ink[1])
    c.px(38, 7, ink[2])
    c.px(39, 7, ink[2])
    c.px(35, 5, cw[4])
    c.px(36, 5, st[4])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pearwood-swan-neck-spinet", (48, 32), draw_pearwood_swan_neck_spinet()),
        ("fa-linden-leaf-canopy-chair", (32, 48), draw_linden_leaf_canopy_chair()),
        ("fa-acorn-cap-ink-desk", (48, 32), draw_acorn_cap_ink_desk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()