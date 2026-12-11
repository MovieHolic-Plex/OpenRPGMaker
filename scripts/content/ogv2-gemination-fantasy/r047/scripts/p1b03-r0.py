import math
import os
import pathlib
import random
import sys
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


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


class SpriteCanvas:
    def __init__(self, width: int = 32, height: int = 32) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = color

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, color)


def ellipse_points(cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(31, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(31, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def inner_outline(pts: set[tuple[int, int]]) -> set[tuple[int, int]]:
    out: set[tuple[int, int]] = set()
    for x, y in pts:
        if (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        ):
            out.add((x, y))
    return out


def draw_forked_pack_stand() -> Image.Image:
    c = SpriteCanvas(32, 32)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    red = RAMP["red"]
    cream = RAMP["cream"]
    yellow = RAMP["yellow"]
    ink = RAMP["ink"]
    pave = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the spreading roots
    shadow_outer = (
        ellipse_points(15.5, 27.3, 12.8, 2.3)
        | ellipse_points(5.5, 27.0, 3.2, 1.4)
        | ellipse_points(11.0, 28.4, 3.0, 1.3)
        | ellipse_points(20.0, 28.4, 3.0, 1.3)
        | ellipse_points(25.5, 27.0, 3.2, 1.4)
    )
    shadow_inner = (
        ellipse_points(15.5, 27.2, 10.2, 1.6)
        | ellipse_points(11.0, 28.0, 2.0, 0.9)
        | ellipse_points(20.0, 28.0, 2.0, 0.9)
    )
    for x, y in shadow_outer:
        c.px(x, y, pave[0])
    for x, y in shadow_inner:
        c.px(x, y, ink[0])

    # 2. Build full rooted stump silhouette (trunk + roots + left/right fork arms)
    stump_pts: set[tuple[int, int]] = set()
    left_arm_rows = {
        8: (6, 9),
        9: (5, 10),
        10: (5, 10),
        11: (5, 10),
        12: (5, 10),
        13: (5, 11),
        14: (5, 11),
        15: (5, 12),
        16: (6, 12),
        17: (6, 13),
    }
    right_arm_rows = {
        8: (22, 25),
        9: (21, 26),
        10: (21, 26),
        11: (21, 26),
        12: (21, 26),
        13: (20, 26),
        14: (20, 26),
        15: (19, 26),
        16: (19, 25),
        17: (18, 25),
    }
    for y, (x1, x2) in left_arm_rows.items():
        for x in range(x1, x2 + 1):
            stump_pts.add((x, y))
    for y, (x1, x2) in right_arm_rows.items():
        for x in range(x1, x2 + 1):
            stump_pts.add((x, y))

    trunk_rows = {
        18: [(6, 25)],
        19: [(7, 24)],
        20: [(7, 24)],
        21: [(6, 25)],
        22: [(6, 25)],
        23: [(5, 26)],
        24: [(4, 27)],
        25: [(3, 28)],
        26: [(3, 7), (9, 14), (17, 22), (24, 28)],
        27: [(3, 6), (9, 13), (18, 22), (25, 28)],
        28: [(10, 12), (19, 21)],
    }
    for y, spans in trunk_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                stump_pts.add((x, y))

    def render_stump_pixels(target_pts: set[tuple[int, int]], full_outline: set[tuple[int, int]]) -> None:
        for x, y in target_pts:
            if (x, y) in full_outline:
                c.px(x, y, wood[0])
                continue
            # Bark shading: top-left lit, vertical grain ridges, darker right & under pack
            if x <= 8:
                col = wood[5] if (x + y) % 3 != 0 else wood[4]
                if x <= 6 and y <= 15:
                    col = wood[6] if y <= 12 else wood[5]
            elif x <= 12:
                col = wood[4] if x % 2 == 0 else wood[3]
                if y >= 25:
                    col = wood[5] if x <= 11 else wood[4]
            elif x <= 18:
                col = wood[3] if x % 3 == 1 else wood[2]
                if 18 <= y <= 20:
                    col = wood[1]
            elif x <= 22:
                col = wood[2] if x % 2 == 0 else wood[3]
                if y >= 26 and x <= 20:
                    col = wood[3]
            else:
                col = wood[1] if x >= 24 else wood[2]

            # Root top highlights on left/front-left flares
            if (y == 24 and 4 <= x <= 6) or (y == 25 and 4 <= x <= 5):
                col = wood[5]
            if y in (25, 26) and x in (10, 11):
                col = wood[4]
            if y in (25, 26) and x in (19, 20):
                col = wood[3]
            c.px(x, y, col)

    stump_outline = inner_outline(stump_pts)
    render_stump_pixels(stump_pts, stump_outline)

    # 3. Single red knapsack sitting inside the deep U-fork
    # Small top carry handle at back-center
    c.hline(14, 17, 2, cream[0])
    c.px(13, 3, cream[0])
    c.px(14, 3, cream[5])
    c.px(15, 3, cream[4])
    c.px(16, 3, cream[3])
    c.px(17, 3, cream[2])
    c.px(18, 3, cream[0])

    pack_rows = {
        3: (12, 19),
        4: (10, 21),
        5: (9, 22),
        6: (9, 22),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (9, 22),
        15: (10, 21),
        16: (10, 21),
        17: (11, 20),
        18: (12, 19),
    }
    pack_pts: set[tuple[int, int]] = set()
    for y, (x1, x2) in pack_rows.items():
        for x in range(x1, x2 + 1):
            pack_pts.add((x, y))
    pack_outline = inner_outline(pack_pts)

    for x, y in pack_pts:
        if (x, y) in pack_outline:
            c.px(x, y, red[0])
            continue
        # 3/4 top plane of knapsack flap (y=4..9), front flap overhang (y=10..12), lower pack belly (y=13..17)
        if y <= 8:
            # Visible top plane of knapsack (about 35% of pack height)
            if x <= 14 and y <= 6:
                col = red[5]
            elif x <= 17:
                col = red[4]
            else:
                col = red[3]
        elif y <= 11:
            # Rounded front face of upper flap
            if x <= 12:
                col = red[4]
            elif x <= 17:
                col = red[3]
            else:
                col = red[2]
        elif y == 12:
            # Flap bottom lip & dark seam groove
            if 11 <= x <= 20:
                col = red[1] if x <= 16 else red[0]
            else:
                col = red[2]
        else:
            # Lower belly nestled into the fork
            if y == 13 and 11 <= x <= 20:
                col = red[1]
            elif x <= 13:
                col = red[3]
            elif x <= 17:
                col = red[2]
            else:
                col = red[1]
        c.px(x, y, col)

    # Extra bright specular & cloth crease details on top plane of red knapsack
    c.hline(11, 14, 4, red[5])
    c.px(10, 5, red[5])
    c.px(13, 8, red[4])
    c.px(14, 8, red[4])
    # Flap curved seam line
    c.px(10, 11, red[1])
    c.hline(11, 14, 12, red[0])
    c.hline(17, 20, 12, red[0])
    c.px(21, 11, red[0])

    # Central cinch strap & golden clasp on knapsack front
    c.rect(15, 10, 16, 11, cream[4])
    c.px(16, 11, cream[3])
    c.px(15, 12, yellow[5])
    c.px(16, 12, yellow[3])
    c.px(15, 13, yellow[3])
    c.px(16, 13, yellow[1])
    c.px(15, 14, cream[4])
    c.px(16, 14, cream[2])
    c.hline(15, 16, 15, cream[0])

    # 4. Re-draw the foreground upper prongs of the wooden fork embracing the knapsack sides
    front_fork_pts: set[tuple[int, int]] = set()
    for y in range(8, 18):
        lx1, lx2 = left_arm_rows[y]
        # Let top of pack overlap inner pixel at y=8..9, while fork prongs cradle y=10..17
        if y <= 9:
            lx2 = min(lx2, 9)
        for x in range(lx1, lx2 + 1):
            front_fork_pts.add((x, y))

        rx1, rx2 = right_arm_rows[y]
        if y <= 9:
            rx1 = max(rx1, 22)
        for x in range(rx1, rx2 + 1):
            front_fork_pts.add((x, y))

    front_fork_outline = inner_outline(front_fork_pts)
    render_stump_pixels(front_fork_pts, front_fork_outline)

    # 3/4 Top cut end-grain planes on both fork prongs
    left_cut = ellipse_points(7.5, 9.5, 2.7, 1.6)
    left_cut_out = inner_outline(left_cut)
    for x, y in left_cut:
        if (x, y) in left_cut_out:
            c.px(x, y, wood[0])
        else:
            c.px(x, y, cedar[6] if x <= 7 else cedar[5])
    c.px(7, 9, cedar[3])
    c.px(8, 10, cedar[4])

    right_cut = ellipse_points(23.5, 9.5, 2.7, 1.6)
    right_cut_out = inner_outline(right_cut)
    for x, y in right_cut:
        if (x, y) in right_cut_out:
            c.px(x, y, wood[0])
        else:
            c.px(x, y, cedar[5] if x <= 23 else cedar[4])
    c.px(23, 9, cedar[2])
    c.px(24, 10, cedar[3])

    # Deep fork crotch shadow notch at y=18..19
    c.hline(14, 17, 18, wood[0])
    c.hline(15, 16, 19, wood[1])

    # 5. Both pale shoulder loops visible below the fork (open loops showing dark bark center)
    def draw_shoulder_loop(x_left: int, lit_bias: int) -> None:
        # x_left..x_left+5 (6 px wide), y=18..24, hollow 2x4 bark center at x_left+2..x_left+3, y=19..22
        top_lit = cream[min(6, 5 + lit_bias)]
        mid_lit = cream[min(6, 4 + lit_bias)]
        right_mid = cream[max(2, 3 + lit_bias)]
        right_dark = cream[max(2, 2 + lit_bias)]

        # Attachment emerging below fork
        c.px(x_left, 18, cream[0])
        c.px(x_left + 1, 18, mid_lit)
        c.px(x_left + 2, 18, wood[0])
        c.px(x_left + 3, 18, wood[0])
        c.px(x_left + 4, 18, right_mid)
        c.px(x_left + 5, 18, cream[0])

        for y in range(19, 23):
            c.px(x_left, y, cream[0])
            c.px(x_left + 1, y, top_lit if y <= 20 else mid_lit)
            # Open loop interior showing dark stump bark
            c.px(x_left + 2, y, wood[0] if y == 19 else wood[1])
            c.px(x_left + 3, y, wood[1] if y <= 21 else wood[0])
            c.px(x_left + 4, y, right_mid if y <= 20 else right_dark)
            c.px(x_left + 5, y, cream[0])

        # Rounded bottom turn of the loop
        c.px(x_left + 1, 23, cream[0])
        c.px(x_left + 2, 23, mid_lit)
        c.px(x_left + 3, 23, right_mid)
        c.px(x_left + 4, 23, cream[0])
        c.px(x_left + 2, 24, cream[0])
        c.px(x_left + 3, 24, cream[0])

    draw_shoulder_loop(9, 1)
    draw_shoulder_loop(17, 0)

    return c.img


def draw_birch_bark_food_cone() -> Image.Image:
    c = SpriteCanvas(32, 32)
    white = RAMP["white"]
    cedar = RAMP["cedar"]
    wood = RAMP["wood"]
    stone = RAMP["stone"]
    bread = RAMP["floorwood"]
    cha = RAMP["cha"]
    ink = RAMP["ink"]
    pave = RAMP["pavement"]

    # 1. Soft opaque contact shadow underneath cone, bottom flap, and mouth
    shadow_outer = (
        ellipse_points(16.5, 25.5, 11.5, 2.5)
        | ellipse_points(8.5, 21.8, 5.0, 1.8)
        | ellipse_points(16.0, 26.8, 6.8, 1.8)
        | ellipse_points(24.0, 23.8, 5.5, 2.0)
    )
    shadow_inner = (
        ellipse_points(16.5, 25.5, 8.8, 1.6)
        | ellipse_points(16.0, 26.6, 4.8, 1.1)
        | ellipse_points(23.5, 23.5, 3.8, 1.2)
    )
    for x, y in shadow_outer:
        c.px(x, y, pave[0])
    for x, y in shadow_inner:
        c.px(x, y, ink[0])

    # 2. Overlapping birch-bark flap underneath the cone
    flap_rows = {
        20: (8, 22),
        21: (8, 23),
        22: (9, 23),
        23: (10, 23),
        24: (11, 22),
        25: (12, 21),
        26: (14, 19),
    }
    flap_pts: set[tuple[int, int]] = set()
    for y, (x1, x2) in flap_rows.items():
        for x in range(x1, x2 + 1):
            flap_pts.add((x, y))
    flap_out = inner_outline(flap_pts)

    for x, y in flap_pts:
        if (x, y) in flap_out:
            # Warm tan cut-bark accent along front edge with dark outline underneath
            if y == 25 and 14 <= x <= 19:
                c.px(x, y, cedar[4])
            else:
                c.px(x, y, white[0])
            continue
        if y <= 22:
            # Cast shadow directly underneath the rolled cone body
            c.px(x, y, white[1] if y == 21 else white[2])
        elif y == 23:
            c.px(x, y, white[4] if x <= 17 else white[3])
        else:
            c.px(x, y, white[5] if x <= 16 else white[4])

    # Warm inner bark edge & birch lenticel fleck on the underneath flap
    c.hline(14, 18, 25, cedar[3])
    c.px(13, 24, cedar[4])
    c.hline(13, 15, 23, wood[1])
    c.px(18, 24, stone[2])

    # 3. Open mouth cavity on the right (warm cinnamon inner birch bark)
    mouth_cx, mouth_cy, mouth_rx, mouth_ry = 22.0, 14.2, 5.4, 8.8
    mouth_pts = ellipse_points(mouth_cx, mouth_cy, mouth_rx, mouth_ry)
    mouth_out = inner_outline(mouth_pts)
    for x, y in mouth_pts:
        if (x, y) in mouth_out:
            c.px(x, y, cedar[0] if x >= 22 else white[0])
        else:
            # Deeper shade in upper-left interior, warmer tan on lower-right inner wall
            dist = (x - 20.0) * 0.35 + (y - 11.0) * 0.25
            if dist < 1.0:
                c.px(x, y, cedar[1])
            elif dist < 2.6:
                c.px(x, y, cedar[2])
            elif dist < 4.2:
                c.px(x, y, cedar[3])
            else:
                c.px(x, y, cedar[4])

    # 4. Three plump round brown rolls nestled inside the open end
    def draw_bread_roll(cx: float, cy: float, rx: float, ry: float) -> None:
        pts = ellipse_points(cx, cy, rx, ry)
        out = inner_outline(pts)
        for x, y in pts:
            if (x, y) in out:
                c.px(x, y, bread[0])
                continue
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Top-left directional light + spherical dome falloff
            light = -0.62 * nx - 0.72 * ny + 0.35 * (1.0 - (nx * nx + ny * ny))
            if light > 0.58:
                col = bread[5]
            elif light > 0.22:
                col = bread[4]
            elif light > -0.14:
                col = bread[3]
            elif light > -0.45:
                col = bread[2]
            else:
                col = bread[1]
            c.px(x, y, col)

        # Crisp glossy highlight & subtle baked score mark on top plane
        hx, hy = int(round(cx - 1.2)), int(round(cy - 1.2))
        c.px(hx, hy, cha[7])
        c.px(hx + 1, hy, bread[5])
        c.px(hx, hy + 1, bread[5])
        c.px(int(round(cx + 0.8)), int(round(cy - 0.3)), bread[2])

    # Draw back-top roll, middle-right roll, then front-bottom roll
    draw_bread_roll(22.6, 10.2, 4.1, 3.5)
    draw_bread_roll(26.0, 15.4, 4.1, 3.5)
    draw_bread_roll(21.6, 18.8, 4.2, 3.6)

    # 5. Broad white birch-bark cone body resting on its side (wrapping around left lip of mouth)
    cone_pts: set[tuple[int, int]] = set()
    for x in range(2, 23):
        t = max(0.0, (x - 2.0) / 20.0)
        y_top = int(round(14.0 - 8.7 * (t ** 0.90)))
        y_bot = int(round(15.2 + 7.6 * (t ** 0.92)))
        for y in range(y_top, y_bot + 1):
            # Cut away pixels to the right of the front mouth lip arc
            dy_norm = (y - mouth_cy) / mouth_ry
            if abs(dy_norm) < 1.0:
                x_front_lip = int(round(mouth_cx - mouth_rx * math.sqrt(1.0 - dy_norm * dy_norm)))
            else:
                x_front_lip = 22
            if x <= x_front_lip:
                cone_pts.add((x, y))

    cone_out = inner_outline(cone_pts)
    for x, y in cone_pts:
        t = max(0.01, (x - 2.0) / 20.0)
        y_top = 14.0 - 8.7 * (t ** 0.90)
        y_bot = 15.2 + 7.6 * (t ** 0.92)
        span = max(1.0, y_bot - y_top)
        v = (y - y_top) / span  # 0.0 at top ridge -> 1.0 at bottom front seam

        if (x, y) in cone_out:
            # Front mouth rim gets a warm inner-bark edge peek next to white[0]
            c.px(x, y, white[0])
            continue

        # 3/4 top plane of cone (upper 42% of cross-section) lit brightly from top-left
        if v < 0.22:
            col = white[6] if x <= 16 else white[5]
        elif v < 0.46:
            col = white[6] if (x <= 12 and v < 0.34) else white[5]
        elif v < 0.68:
            col = white[4]
        elif v < 0.85:
            col = white[3]
        else:
            col = white[2]
        c.px(x, y, col)

    # Crisp 1px bright lip highlight & inner warm bark trim along the front curved mouth rim
    for y in range(6, 23):
        dy_norm = (y - mouth_cy) / mouth_ry
        if abs(dy_norm) < 0.96:
            x_lip = int(round(mouth_cx - mouth_rx * math.sqrt(1.0 - dy_norm * dy_norm)))
            if (x_lip, y) in cone_pts:
                c.px(x_lip, y, cedar[3] if y >= 13 else cedar[4])
            if (x_lip - 1, y) in cone_pts and 7 <= y <= 21:
                c.px(x_lip - 1, y, white[6] if y <= 14 else white[4])

    # Iconic horizontal/curved dark birch-bark lenticel dashes & subtle papery striations
    lenticels = [
        (6, 13, 2, wood[1]),
        (9, 11, 3, wood[1]),
        (10, 15, 2, stone[2]),
        (13, 9, 3, wood[1]),
        (14, 13, 2, wood[1]),
        (12, 18, 3, stone[2]),
        (16, 7, 2, stone[2]),
        (15, 16, 2, wood[1]),
        (7, 16, 2, white[1]),
        (11, 12, 2, white[2]),
    ]
    for lx, ly, length, lcol in lenticels:
        for dx in range(length):
            if (lx + dx, ly) in cone_pts and (lx + dx, ly) not in cone_out:
                c.px(lx + dx, ly, lcol)

    return c.img


def draw_stone_capped_ember_pot() -> Image.Image:
    c = SpriteCanvas(32, 32)
    brick = RAMP["brick"]
    kawara = RAMP["kawara"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    ink = RAMP["ink"]
    pave = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the low clay pot (wider on right under overhanging lid)
    shadow_outer = ellipse_points(15.0, 26.8, 10.5, 2.3) | ellipse_points(22.5, 26.5, 5.2, 1.8)
    shadow_inner = ellipse_points(14.5, 26.8, 8.0, 1.5)
    for x, y in shadow_outer:
        c.px(x, y, pave[0])
    for x, y in shadow_inner:
        c.px(x, y, ink[0])

    # 2. Squat low red clay pot body + 3/4 top rim
    pot_rim_pts = ellipse_points(14.0, 13.0, 11.0, 4.5)
    belly_rows = {
        13: (3, 25),
        14: (3, 25),
        15: (3, 25),
        16: (3, 25),
        17: (3, 25),
        18: (3, 25),
        19: (4, 24),
        20: (4, 24),
        21: (4, 24),
        22: (5, 23),
        23: (6, 22),
        24: (7, 21),
        25: (8, 20),
        26: (10, 18),
    }
    pot_pts = set(pot_rim_pts)
    for y, (x1, x2) in belly_rows.items():
        for x in range(x1, x2 + 1):
            pot_pts.add((x, y))

    pot_out = inner_outline(pot_pts)

    # Shade lower clay belly first
    for x, y in pot_pts:
        if (x, y) in pot_out:
            c.px(x, y, brick[0])
            continue
        nx = (x - 14.0) / 11.0
        ny = (y - 18.0) / 8.0
        # Top-left lighting across curved terracotta cylinder/bowl
        light = -0.72 * nx - 0.32 * ny + 0.22 * (1.0 - nx * nx)
        # Cast shadow on upper-right pot shoulder from overhanging slate lid
        if x >= 17 and y <= 18:
            light -= 0.45
        if light > 0.56:
            col = brick[6]
        elif light > 0.25:
            col = brick[5]
        elif light > -0.08:
            col = brick[4]
        elif light > -0.38:
            col = brick[3]
        elif light > -0.65:
            col = brick[2]
        else:
            col = brick[1]
        c.px(x, y, col)

    # Shade 3/4 rolled clay collar rim and subtle under-rim shadow groove
    rim_out = inner_outline(pot_rim_pts)
    for x, y in pot_rim_pts:
        if (x, y) in pot_out:
            c.px(x, y, brick[0])
            continue
        if (x, y) in rim_out and y >= 14:
            # Bottom edge of the rolled front collar
            c.px(x, y, brick[3] if x <= 15 else brick[2])
            if (x, y + 1) in pot_pts and (x, y + 1) not in pot_out:
                c.px(x, y + 1, brick[1] if x >= 15 else brick[2])
        else:
            if x <= 11 and y <= 12:
                c.px(x, y, brick[6])
            elif x <= 16:
                c.px(x, y, brick[5])
            else:
                c.px(x, y, brick[4] if y <= 12 else brick[3])

    # 3. Three dark vents across the front face of the clay pot
    # Symmetric layout across x=4..24: left (7..8), center (13..15), right (20..21)
    # Left vent
    c.hline(7, 8, 19, brick[0])
    c.rect(7, 20, 8, 22, ink[0])
    c.hline(7, 8, 23, brick[5])

    # Center vent (1px lower following the 3/4 front curve)
    c.px(13, 20, brick[0])
    c.px(14, 20, ink[0])
    c.px(15, 20, brick[0])
    c.rect(13, 21, 15, 23, ink[0])
    c.hline(13, 15, 24, brick[4])

    # Right vent
    c.hline(20, 21, 19, brick[0])
    c.rect(20, 20, 21, 22, ink[0])
    c.hline(20, 21, 23, brick[3])

    # 4. Exposed glowing orange coals inside the pot mouth
    coal_pts = ellipse_points(14.0, 13.0, 8.5, 2.9)
    coal_out = inner_outline(coal_pts)
    for x, y in coal_pts:
        if (x, y) in coal_out and y <= 12:
            # Inner terracotta wall recess at back-left of mouth
            c.px(x, y, brick[1] if x >= 12 else brick[2])
            continue
        # Lumpy glowing coal pattern
        pattern = (x * 7 + y * 13) % 11
        if pattern in (0, 1):
            col = orange[1]
        elif pattern in (2, 3, 4):
            col = orange[3]
        elif pattern in (5, 6, 7):
            col = orange[4]
        elif pattern in (8, 9):
            col = orange[5]
        else:
            col = orange[2]
        c.px(x, y, col)

    # Hand-placed hot ember cores & dark char crevices between individual coals
    hot_spots = [
        (8, 12, yellow[5]),
        (9, 12, orange[5]),
        (11, 13, yellow[5]),
        (12, 13, orange[5]),
        (9, 14, orange[5]),
        (13, 12, orange[4]),
        (7, 13, orange[4]),
        (11, 15, orange[5]),
    ]
    char_gaps = [
        (10, 12, orange[0]),
        (8, 13, orange[1]),
        (10, 14, orange[1]),
        (12, 14, orange[0]),
        (7, 14, orange[1]),
    ]
    for hx, hy, hcol in char_gaps + hot_spots:
        if (hx, hy) in coal_pts:
            c.px(hx, hy, hcol)

    # Cast shadow across the coals immediately left of the pushed-aside slate lid
    for y in range(10, 16):
        for x in (13, 14, 15):
            if (x, y) in coal_pts:
                c.px(x, y, orange[0] if x >= 14 else orange[2])

    # 5. Flat slate lid pushed to one side (shifted right/back-right, overhanging pot edge)
    lid_top_pts = ellipse_points(22.0, 10.4, 8.2, 3.8)
    lid_bot_pts = ellipse_points(22.0, 11.9, 8.2, 3.8)
    lid_all_pts = lid_top_pts | lid_bot_pts
    lid_all_out = inner_outline(lid_all_pts)
    lid_top_out = inner_outline(lid_top_pts)

    # Vertical slab thickness edge first
    for x, y in lid_all_pts:
        if (x, y) in lid_all_out:
            c.px(x, y, kawara[0])
        else:
            c.px(x, y, kawara[2] if x <= 21 else kawara[1])

    # Flat top plane of the blue-grey slate lid
    for x, y in lid_top_pts:
        if (x, y) in lid_all_out:
            c.px(x, y, kawara[0])
            continue
        if (x, y) in lid_top_out and y >= 11:
            # Crisp bevel separating flat top face from 2px slab front edge
            c.px(x, y, kawara[5] if x <= 21 else kawara[3])
            continue

        nx = (x - 22.0) / 8.2
        ny = (y - 10.4) / 3.8
        light = -0.65 * nx - 0.65 * ny
        if light > 0.45:
            col = kawara[6]
        elif light > 0.12:
            col = kawara[5]
        elif light > -0.25:
            col = kawara[4]
        else:
            col = kawara[3]
        c.px(x, y, col)

    # Split-slate cleft texture striations & low flat stone grip lug in center of lid
    c.hline(17, 20, 8, kawara[6])
    c.hline(18, 22, 12, kawara[3])
    c.hline(24, 27, 11, kawara[2])
    c.px(16, 10, kawara[6])

    # Small flat stone handle lug at lid center (x=21..24, y=9..10)
    c.px(21, 9, kawara[6])
    c.hline(22, 23, 9, kawara[5])
    c.px(24, 9, kawara[2])
    c.hline(21, 23, 10, kawara[2])
    c.px(24, 10, kawara[1])

    return c.img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 size, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is outside locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forked-pack-stand": draw_forked_pack_stand(),
        "fa-birch-bark-food-cone": draw_birch_bark_food_cone(),
        "fa-stone-capped-ember-pot": draw_stone_capped_ember_pot(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()