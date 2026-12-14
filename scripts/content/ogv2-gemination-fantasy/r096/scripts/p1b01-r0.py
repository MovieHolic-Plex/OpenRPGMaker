import math
import os
import sys
from pathlib import Path
from PIL import Image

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


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x, y, hex_color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(hex_color)

    def hline(self, x1, x2, y, hex_color):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set_px(x, y, hex_color)

    def vline(self, x, y1, y2, hex_color):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set_px(x, y, hex_color)

    def fill_ellipse(self, cx, cy, rx, ry, hex_color):
        for y in range(self.h):
            for x in range(self.w):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set_px(x, y, hex_color)

    def draw_masked_component(self, mask, outline_color, shade_fn):
        eroded = {
            (x, y)
            for (x, y) in mask
            if (x - 1, y) in mask
            and (x + 1, y) in mask
            and (x, y - 1) in mask
            and (x, y + 1) in mask
        }
        for (x, y) in mask - eroded:
            self.set_px(x, y, outline_color)
        for (x, y) in eroded:
            self.set_px(x, y, shade_fn(x, y))

    def draw_outlined_core(self, core_map, outline_color):
        for (x, y) in core_map:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in core_map:
                    self.set_px(nx, ny, outline_color)
        for (x, y), color in core_map.items():
            self.set_px(x, y, color)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def build_bassinet():
    c = SpriteCanvas(32, 32)
    cream = PALETTE["cream"]
    wood = PALETTE["wood"]
    gold = PALETTE["yellow"]
    blue = PALETTE["blue"]
    shadow = PALETTE["asphalt"]

    # 1. Opaque soft contact shadow under rockers and cradle
    c.fill_ellipse(9.5, 29.0, 4.6, 1.5, shadow[1])
    c.fill_ellipse(21.5, 29.0, 4.6, 1.5, shadow[1])
    c.fill_ellipse(15.5, 28.4, 8.2, 1.5, shadow[1])
    c.hline(7, 12, 29, shadow[0])
    c.hline(8, 11, 28, shadow[0])
    c.hline(19, 24, 29, shadow[0])
    c.hline(20, 23, 28, shadow[0])
    c.hline(11, 20, 28, shadow[0])

    # 2. Short walnut rockers + cross stretcher
    c.hline(10, 21, 25, wood[0])
    c.hline(10, 21, 26, wood[2])
    c.hline(10, 15, 26, wood[3])
    c.hline(10, 21, 27, wood[0])

    left_rocker = {
        (6, 26): wood[5],
        (7, 27): wood[4], (8, 27): wood[4], (9, 27): wood[4], (10, 27): wood[3], (11, 27): wood[3], (12, 27): wood[2],
        (7, 28): wood[3], (8, 28): wood[3], (9, 28): wood[3], (10, 28): wood[2], (11, 28): wood[2], (12, 28): wood[1],
        (13, 27): wood[2],
        (8, 25): wood[4], (8, 26): wood[4],
        (11, 25): wood[3], (11, 26): wood[3],
    }
    c.draw_outlined_core(left_rocker, wood[0])

    right_rocker = {
        (18, 27): wood[3],
        (19, 27): wood[3], (20, 27): wood[3], (21, 27): wood[2], (22, 27): wood[2], (23, 27): wood[2], (24, 27): wood[1],
        (19, 28): wood[2], (20, 28): wood[2], (21, 28): wood[2], (22, 28): wood[1], (23, 28): wood[1], (24, 28): wood[1],
        (25, 26): wood[3],
        (20, 25): wood[3], (20, 26): wood[3],
        (23, 25): wood[2], (23, 26): wood[2],
    }
    c.draw_outlined_core(right_rocker, wood[0])

    # 3. Oval cream bassinet body (3/4 top oval opening + rounded boat hull)
    tub_mask = set()
    for y in range(9, 26):
        for x in range(4, 28):
            in_top = ((x - 15.5) / 10.5) ** 2 + ((y - 13.5) / 3.8) ** 2 <= 1.0
            in_hull = y >= 13.5 and (
                ((x - 15.5) / 10.5) ** 2 + ((y - 13.5) / 11.8) ** 2.2 <= 1.0
            )
            if in_top or in_hull:
                tub_mask.add((x, y))

    def shade_tub(x, y):
        cavity_d = ((x - 15.5) / 8.5) ** 2 + ((y - 13.4) / 2.45) ** 2
        rim_outer_d = ((x - 15.5) / 10.5) ** 2 + ((y - 13.5) / 3.8) ** 2

        # Interior cradle bedding & concave back wall
        if cavity_d <= 1.0:
            if y <= 12:
                if x <= 12:
                    return cream[3]
                if x <= 18:
                    return cream[2]
                return cream[1]
            # Plump head pillow on left
            if x <= 11:
                if x <= 9 and y <= 13:
                    return cream[6]
                return cream[5]
            if x == 12:
                return cream[3]
            # Inner mattress sheet
            return cream[4] if x < 19 else cream[3]

        # Inner rim lip transition
        if cavity_d <= 1.28 and y <= 16:
            return cream[2] if y <= 13 else cream[3]

        # Rolled upper oval rim
        if rim_outer_d <= 1.02 and y <= 17:
            if x <= 13 and y <= 16:
                return cream[6]
            if x <= 19:
                return cream[5]
            if x <= 23:
                return cream[4]
            return cream[3]

        # Molded groove just under the rolled front rim
        front_rim_y = 13.5 + 3.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.5) ** 2))
        if abs(y - (front_rim_y + 0.8)) < 0.55:
            return cream[3] if x < 16 else cream[2]

        # Vertical quilted court panels on front face
        if x == 9 and 17 <= y <= 22:
            return cream[3]
        if x == 10 and 17 <= y <= 20:
            return cream[6]
        if x == 22 and 17 <= y <= 22:
            return cream[1]

        # Smooth 3/4 directional volume shading (light from top-left)
        nx = (x - 15.5) / 10.5
        ny = (y - 15.0) / 10.0
        light = -0.62 * nx - 0.45 * ny + 0.52
        if light > 0.72:
            return cream[6]
        if light > 0.48:
            return cream[5]
        if light > 0.25:
            return cream[4]
        if light > 0.04:
            return cream[3]
        if light > -0.18:
            return cream[2]
        return cream[1]

    c.draw_masked_component(tub_mask, cream[0], shade_tub)

    # Subtle cast shadow from the folded coverlet onto the cream front face
    for sx, sy in ((21, 18), (21, 19), (21, 20), (20, 21), (19, 22), (16, 22), (17, 22), (18, 22)):
        c.set_px(sx, sy, cream[1])
    for sx, sy in ((13, 21), (14, 21), (15, 22)):
        c.set_px(sx, sy, cream[2])

    # 4. Blue coverlet tucked inside and folded over the front rim
    coverlet_core = {}
    # Tucked top plane inside cradle
    for x in range(13, 20):
        coverlet_core[(x, 14)] = blue[4] if x <= 16 else blue[3]
    # Bright rolled fold crest going over the front rim
    for x in range(12, 21):
        coverlet_core[(x, 15)] = blue[5] if x <= 17 else blue[4]
        coverlet_core[(x, 16)] = blue[5] if x <= 14 else (blue[4] if x <= 18 else blue[3])
    # Draped front cloth with vertical pleats and turned hem
    drape_rows = {
        17: [4, 4, 3, 2, 3, 3, 2, 2, 1],
        18: [4, 4, 3, 1, 3, 3, 2, 1, 1],
        19: [4, 3, 2, 1, 3, 2, 2, 1, 1],
        20: [5, 4, 3, 2, 4, 3, 2, 1],
    }
    for y, shades in drape_rows.items():
        for idx, s in enumerate(shades):
            coverlet_core[(12 + idx, y)] = blue[s]
    # Asymmetric draped lower fold point
    coverlet_core[(16, 21)] = blue[2]
    coverlet_core[(17, 21)] = blue[3]
    coverlet_core[(18, 21)] = blue[2]

    c.draw_outlined_core(coverlet_core, blue[0])

    # 5. Two high gold swan-neck loop handles at the left and right ends
    left_handle = {
        (2, 5): gold[5], (3, 5): gold[5], (4, 5): gold[4], (5, 5): gold[4],
        (1, 6): gold[5], (2, 6): gold[5], (5, 6): gold[4], (6, 6): gold[3],
        (1, 7): gold[5], (6, 7): gold[4],
        (1, 8): gold[5], (6, 8): gold[3],
        (1, 9): gold[4], (6, 9): gold[3],
        (1, 10): gold[4], (6, 10): gold[2],
        (1, 11): gold[4], (2, 11): gold[3], (6, 11): gold[2],
        (2, 12): gold[4], (3, 12): gold[3],
        (2, 13): gold[3], (3, 13): gold[4],
        (3, 14): gold[3], (4, 14): gold[4],
        (4, 15): gold[3], (5, 15): gold[4], (6, 15): gold[2],
    }
    c.draw_outlined_core(left_handle, gold[0])

    right_handle = {
        (26, 5): gold[4], (27, 5): gold[5], (28, 5): gold[4], (29, 5): gold[3],
        (25, 6): gold[4], (26, 6): gold[4], (29, 6): gold[3], (30, 6): gold[3],
        (25, 7): gold[4], (30, 7): gold[3],
        (25, 8): gold[4], (30, 8): gold[3],
        (25, 9): gold[3], (30, 9): gold[2],
        (25, 10): gold[3], (30, 10): gold[2],
        (25, 11): gold[2], (29, 11): gold[3], (30, 11): gold[2],
        (28, 12): gold[3], (29, 12): gold[2],
        (28, 13): gold[3], (29, 13): gold[2],
        (27, 14): gold[3], (28, 14): gold[2],
        (25, 15): gold[4], (26, 15): gold[3], (27, 15): gold[2],
    }
    c.draw_outlined_core(right_handle, gold[0])

    return c.img


def build_sugar_pear():
    c = SpriteCanvas(32, 32)
    steel = PALETTE["steel"]
    amber = PALETTE["orange"]
    green = PALETTE["green"]
    wood = PALETTE["wood"]
    shadow = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the low silver platter
    c.fill_ellipse(15.5, 27.6, 12.8, 2.7, shadow[1])
    c.fill_ellipse(15.5, 27.9, 10.6, 1.9, shadow[0])

    # 2. Low silver platter in 3/4 view
    platter_mask = set()
    for y in range(18, 30):
        for x in range(1, 31):
            in_top = ((x - 15.5) / 13.5) ** 2 + ((y - 23.2) / 4.3) ** 2 <= 1.0
            in_lip = ((x - 15.5) / 13.0) ** 2 + ((y - 24.3) / 4.3) ** 2 <= 1.0
            if in_top or in_lip:
                platter_mask.add((x, y))

    def shade_platter(x, y):
        in_top = ((x - 15.5) / 13.5) ** 2 + ((y - 23.2) / 4.3) ** 2 <= 1.0
        well_d = ((x - 15.5) / 9.6) ** 2 + ((y - 23.1) / 2.65) ** 2

        # Front metallic vertical lip below the top rim plane
        if not in_top:
            return steel[2] if x < 14 else steel[1]

        # Bright front-rim metallic edge catchlight right above the lip
        next_in_top = ((x - 15.5) / 13.5) ** 2 + (((y + 1) - 23.2) / 4.3) ** 2 <= 1.0
        if not next_in_top and y >= 24:
            if x <= 16:
                return steel[6] if 7 <= x <= 13 else steel[5]
            return steel[4] if x <= 24 else steel[3]

        # Recessed platter well
        if well_d <= 1.0:
            # Cast shadow directly around and right of the standing pear base
            if ((x - 16.5) / 7.4) ** 2 + ((y - 23.5) / 2.0) ** 2 <= 1.0:
                return steel[1]
            # Concave inner rim step
            if well_d >= 0.72:
                return steel[2] if (x + y < 38) else steel[5]
            return steel[4] if x < 13 else steel[3]

        # Wide silver rim flange with top-left specular gleam
        angle_score = (x - 15.5) * 0.7 + (y - 23.2) * 1.6
        if angle_score < -6.0:
            return steel[6]
        if angle_score < -1.5:
            return steel[5]
        if angle_score < 4.5:
            return steel[4]
        return steel[3]

    c.draw_masked_component(platter_mask, steel[0], shade_platter)

    # 3. Large amber sugar pear with 3/4 crown dimple and front chipped facet
    pear_hw = {
        6: 3,
        7: 4,
        8: 5,
        9: 5,
        10: 5,
        11: 6,
        12: 6,
        13: 7,
        14: 8,
        15: 8,
        16: 9,
        17: 9,
        18: 9,
        19: 9,
        20: 9,
        21: 8,
        22: 8,
        23: 7,
        24: 5,
        25: 3,
    }
    pear_mask = set()
    for y, hw in pear_hw.items():
        for x in range(16 - hw, 15 + hw + 1):
            pear_mask.add((x, y))

    # Polygonal chipped crystal facet across the broad front belly
    facet_spans = {
        15: (14, 18),
        16: (13, 19),
        17: (12, 20),
        18: (12, 20),
        19: (12, 20),
        20: (13, 19),
        21: (14, 18),
    }
    facet_mask = {
        (x, y)
        for y, (x1, x2) in facet_spans.items()
        for x in range(x1, x2 + 1)
    }

    def shade_pear(x, y):
        # 3/4 top crown stem basin dimple
        if y in (7, 8) and 14 <= x <= 17:
            if (x, y) in ((16, 7), (17, 8)):
                return amber[1]
            return amber[2]
        if y == 9 and x in (14, 15, 16):
            return amber[5] if x <= 15 else amber[4]

        # Small cast shadow under the folded green leaf on upper-right shoulder
        if (x, y) in ((18, 9), (19, 9), (19, 10), (20, 10)):
            return amber[1]

        # Crisp chipped crystal facet across broad front
        if (x, y) in facet_mask:
            # Top & left recessed inward fracture cliff step
            if (x, y - 1) not in facet_mask or (x - 1, y) not in facet_mask:
                if (x, y + 1) in facet_mask and (x + 1, y) in facet_mask:
                    return amber[1]
            # Bottom & right upward-facing crystal catchlight ledge
            if (x, y + 1) not in facet_mask or (x + 1, y) not in facet_mask:
                return amber[5] if (x + y <= 38) else amber[4]
            # Sharp internal diagonal cleavage ridge & specular streak
            if x + y == 34 or (x - y == -3 and 14 <= x <= 17):
                return amber[5]
            # Two flat intersecting crystalline sub-planes
            if x + y < 34:
                return amber[3]
            return amber[4]

        # Glossy top-left sugar window highlights
        if (x, y) in ((12, 8), (13, 8), (12, 9), (10, 14), (10, 15), (11, 13), (11, 14), (9, 16)):
            return amber[5]

        # Smooth pear 3D volume + translucent amber subsurface bounce on lower-left
        hw = pear_hw.get(y, 8)
        nx = (x - 15.5) / max(1.0, float(hw))
        ny = (y - 16.0) / 9.5
        light = -0.60 * nx - 0.48 * ny + 0.44

        # Subsurface translucent amber glow inside lower-left curve
        if 9 <= x <= 11 and 19 <= y <= 22:
            return amber[4] if x == 10 else amber[3]

        if light > 0.62:
            return amber[4]
        if light > 0.24:
            return amber[3]
        if light > -0.14:
            return amber[2]
        return amber[1]

    c.draw_masked_component(pear_mask, amber[0], shade_pear)

    # 4. Caramelized wood stem at top crown
    stem_core = {
        (14, 3): wood[5],
        (14, 4): wood[4], (15, 4): wood[2],
        (15, 5): wood[4],
        (15, 6): wood[3],
    }
    c.draw_outlined_core(stem_core, wood[0])

    # 5. One folded green sugar leaf attached at the stem
    leaf_core = {
        # Upper/back lit sugar leaf blade + bright fold crest
        (19, 4): green[5], (20, 4): green[5], (21, 4): green[5], (22, 4): green[4],
        (17, 5): green[4], (18, 5): green[4], (19, 5): green[5], (20, 5): green[5],
        (21, 5): green[5], (22, 5): green[5], (23, 5): green[4], (24, 5): green[4],
        # Dark crease shadow directly beneath fold + pointed tip
        (18, 6): green[3], (19, 6): green[1], (20, 6): green[1], (21, 6): green[1],
        (22, 6): green[1], (23, 6): green[5], (24, 6): green[4], (25, 6): green[3],
        # Folded-over lower front flap catching translucent sheen
        (19, 7): green[3], (20, 7): green[3], (21, 7): green[3], (22, 7): green[2],
        (23, 7): green[2], (24, 7): green[1],
        (20, 8): green[4], (21, 8): green[4], (22, 8): green[2], (23, 8): green[2],
    }
    c.draw_outlined_core(leaf_core, green[0])

    return c.img


def draw_carousel_unit(c, cx, cy, include_back_left=True, include_back_right=True):
    wood = PALETTE["wood"]
    velvet = PALETTE["red"]
    gold = PALETTE["yellow"]

    cx_i = int(round(cx))
    y0 = int(round(cy - 5.5))

    # A. Round walnut shelf (3/4 top ellipse + 2px front walnut rim skirt)
    shelf_mask = set()
    for y in range(int(cy) - 6, int(cy) + 8):
        for x in range(cx_i - 9, cx_i + 10):
            in_top = ((x - cx) / 7.2) ** 2 + ((y - cy) / 3.9) ** 2 <= 1.0
            in_skirt = ((x - cx) / 7.2) ** 2 + ((y - (cy + 2.0)) / 3.9) ** 2 <= 1.0
            if in_top or in_skirt:
                shelf_mask.add((x, y))

    def shade_shelf(x, y):
        in_top = ((x - cx) / 7.2) ** 2 + ((y - cy) / 3.9) ** 2 <= 1.0
        if not in_top:
            return wood[2] if x < cx else wood[1]
        # Cast shadow under and to the right of the square cushion
        if (cx_i - 4 <= x <= cx_i + 5) and (y0 + 7 <= y <= y0 + 8):
            return wood[1]
        if (x == cx_i + 6) and (y0 + 3 <= y <= y0 + 6):
            return wood[1]
        # Top-left & front-left turned rim highlight
        next_in_top = ((x - cx) / 7.2) ** 2 + (((y + 1) - cy) / 3.9) ** 2 <= 1.0
        if not next_in_top and x <= cx + 1:
            return wood[5]
        if x < cx - 2 and y <= cy:
            return wood[5]
        return wood[4] if x < cx + 1 else wood[3]

    c.draw_masked_component(shelf_mask, wood[0], shade_shelf)

    # B. Square crimson velvet cushion in 3/4 perspective (5px top plane + 3px front face)
    cushion_mask = set()
    for dy in range(0, 8):
        hw = 4 if dy in (0, 1, 7) else 5
        for dx in range(-hw, hw + 1):
            cushion_mask.add((cx_i + dx, y0 + dy))

    def shade_cushion(x, y):
        dx = x - cx_i
        dy = y - y0
        # Center gold button tuft & surrounding velvet dimple
        if dx == 0 and dy == 2:
            return gold[4]
        if (dx, dy) in ((0, 3), (1, 2)):
            return velvet[1]
        if (dx, dy) in ((-1, 2), (0, 1), (-1, 3), (1, 3)):
            return velvet[2]

        # Top plane of square cushion (dy = 1..4)
        if dy <= 4:
            if (dx, dy) in ((-3, 1), (-2, 2), (-4, 2)):
                return velvet[5]
            if dy == 4 and dx <= 0:
                return velvet[4]
            if dx <= -1 and dy <= 3:
                return velvet[4]
            if dx >= 3:
                return velvet[2]
            return velvet[3]

        # Front vertical puffed velvet edge (dy = 5..6)
        if dy == 5:
            if dx <= -1:
                return velvet[3]
            if dx <= 2:
                return velvet[2]
            return velvet[1]
        return velvet[2] if dx <= -2 else velvet[1]

    c.draw_masked_component(cushion_mask, velvet[0], shade_cushion)

    # C. Gold corner tassels projecting beyond the round walnut shelf rims
    if include_back_left:
        bl_tassel = {
            (cx_i - 5, y0 + 1): gold[5],
            (cx_i - 6, y0 + 1): gold[4],
            (cx_i - 7, y0 + 1): gold[5],
            (cx_i - 7, y0 + 2): gold[4],
            (cx_i - 8, y0 + 2): gold[3],
        }
        c.draw_outlined_core(bl_tassel, gold[0])

    if include_back_right:
        br_tassel = {
            (cx_i + 5, y0 + 1): gold[4],
            (cx_i + 6, y0 + 1): gold[4],
            (cx_i + 7, y0 + 1): gold[4],
            (cx_i + 7, y0 + 2): gold[3],
            (cx_i + 8, y0 + 2): gold[2],
        }
        c.draw_outlined_core(br_tassel, gold[0])

    fl_tassel = {
        (cx_i - 5, y0 + 6): gold[5],
        (cx_i - 6, y0 + 7): gold[5],
        (cx_i - 7, y0 + 8): gold[5], (cx_i - 6, y0 + 8): gold[4],
        (cx_i - 7, y0 + 9): gold[4], (cx_i - 6, y0 + 9): gold[3],
        (cx_i - 7, y0 + 10): gold[3], (cx_i - 6, y0 + 10): gold[2],
    }
    c.draw_outlined_core(fl_tassel, gold[0])

    fr_tassel = {
        (cx_i + 5, y0 + 6): gold[4],
        (cx_i + 6, y0 + 7): gold[4],
        (cx_i + 6, y0 + 8): gold[4], (cx_i + 7, y0 + 8): gold[3],
        (cx_i + 6, y0 + 9): gold[3], (cx_i + 7, y0 + 9): gold[2],
        (cx_i + 6, y0 + 10): gold[3], (cx_i + 7, y0 + 10): gold[2],
    }
    c.draw_outlined_core(fr_tassel, gold[0])


def draw_walnut_post_segment(c, y_start, y_end, ring_ys):
    wood = PALETTE["wood"]
    for y in range(y_start, y_end + 1):
        c.set_px(14, y, wood[0])
        c.set_px(15, y, wood[4])
        c.set_px(16, y, wood[2])
        c.set_px(17, y, wood[0])
    for ry in ring_ys:
        c.hline(13, 18, ry - 1, wood[0])
        c.set_px(13, ry, wood[0])
        c.set_px(14, ry, wood[5])
        c.set_px(15, ry, wood[4])
        c.set_px(16, ry, wood[3])
        c.set_px(17, ry, wood[1])
        c.set_px(18, ry, wood[0])
        c.hline(13, 18, ry + 1, wood[0])


def build_cushion_carousel():
    c = SpriteCanvas(32, 48)
    wood = PALETTE["wood"]
    shadow = PALETTE["asphalt"]

    # 1. Opaque soft contact shadow under tripod base
    c.fill_ellipse(8.0, 45.2, 3.3, 1.3, shadow[1])
    c.fill_ellipse(23.0, 45.2, 3.3, 1.3, shadow[1])
    c.fill_ellipse(15.5, 45.3, 6.8, 1.8, shadow[1])
    c.hline(7, 9, 45, shadow[0])
    c.hline(22, 24, 45, shadow[0])
    c.fill_ellipse(15.5, 45.3, 4.6, 1.1, shadow[0])

    # 2. Freestanding splayed walnut tripod base
    base_core = {
        # Left scrolled leg
        (6, 43): wood[5], (7, 43): wood[4], (7, 44): wood[3], (8, 44): wood[3],
        (8, 43): wood[4], (9, 43): wood[4], (10, 42): wood[4], (11, 42): wood[4],
        (12, 41): wood[4], (13, 41): wood[4], (13, 42): wood[3], (12, 43): wood[2],
        (9, 44): wood[2], (10, 43): wood[3], (11, 43): wood[2],
        # Right scrolled leg
        (18, 41): wood[3], (18, 42): wood[2], (19, 41): wood[3], (19, 43): wood[1],
        (20, 42): wood[3], (20, 43): wood[2], (21, 42): wood[3], (21, 43): wood[2],
        (22, 43): wood[3], (22, 44): wood[1], (23, 43): wood[2], (23, 44): wood[1],
        (24, 43): wood[3], (24, 44): wood[1], (25, 43): wood[2],
        # Central hub & front projecting leg
        (14, 41): wood[4], (15, 41): wood[4], (16, 41): wood[3], (17, 41): wood[2],
        (14, 42): wood[4], (15, 42): wood[5], (16, 42): wood[3], (17, 42): wood[2],
        (14, 43): wood[3], (15, 43): wood[4], (16, 43): wood[2], (17, 43): wood[1],
        (15, 44): wood[4], (16, 44): wood[2],
        (15, 45): wood[3], (16, 45): wood[1],
    }
    c.draw_outlined_core(base_core, wood[0])

    # Lower central column segment (behind bottom-front shelf)
    draw_walnut_post_segment(c, 15, 40, [18, 30, 40])

    # 3. Bracket 1 & Shelf 1 (Top-Left, slightly behind upper finial shaft)
    bracket_1 = {
        (9, 16): wood[4], (10, 16): wood[3],
        (10, 17): wood[4], (11, 17): wood[3], (12, 17): wood[3],
        (12, 18): wood[3], (13, 18): wood[2], (14, 18): wood[2],
    }
    c.draw_outlined_core(bracket_1, wood[0])
    draw_carousel_unit(c, 9.0, 10.5, include_back_left=True, include_back_right=False)

    # Upper turned walnut column & finial rising cleanly alongside/in front of Shelf 1's back-right edge
    draw_walnut_post_segment(c, 5, 14, [6])
    finial_core = {
        (15, 2): wood[5], (16, 2): wood[3],
        (14, 3): wood[5], (15, 3): wood[4], (16, 3): wood[2], (17, 3): wood[1],
        (15, 4): wood[4], (16, 4): wood[2],
    }
    c.draw_outlined_core(finial_core, wood[0])

    # Re-draw Shelf 1's front-right hanging tassel so it drapes cleanly in front
    gold = PALETTE["yellow"]
    s1_fr_tassel = {
        (14, 11): gold[4],
        (15, 12): gold[4],
        (15, 13): gold[4], (16, 13): gold[3],
        (15, 14): gold[3], (16, 14): gold[2],
        (15, 15): gold[3], (16, 15): gold[2],
    }
    c.draw_outlined_core(s1_fr_tassel, gold[0])

    # 4. Bracket 2 & Shelf 2 (Middle-Right staggered shelf)
    bracket_2 = {
        (22, 28): wood[3], (21, 28): wood[3],
        (21, 29): wood[2], (20, 29): wood[3], (19, 29): wood[3],
        (19, 30): wood[2], (18, 30): wood[2], (17, 30): wood[2],
    }
    c.draw_outlined_core(bracket_2, wood[0])
    draw_carousel_unit(c, 22.0, 22.5, include_back_left=False, include_back_right=True)

    # 5. Bracket 3 & Shelf 3 (Lower-Left front-most staggered shelf)
    bracket_3 = {
        (9, 39): wood[4], (10, 39): wood[3],
        (10, 40): wood[4], (11, 40): wood[3], (12, 40): wood[3],
        (13, 40): wood[2], (14, 40): wood[2],
    }
    c.draw_outlined_core(bracket_3, wood[0])
    draw_carousel_unit(c, 9.0, 33.5, include_back_left=True, include_back_right=True)

    return c.img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-swan-neck-bassinet", (32, 32), build_bassinet()),
        ("fa-royal-sugar-pear", (32, 32), build_sugar_pear()),
        ("fa-court-cushion-carousel", (32, 48), build_cushion_carousel()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()