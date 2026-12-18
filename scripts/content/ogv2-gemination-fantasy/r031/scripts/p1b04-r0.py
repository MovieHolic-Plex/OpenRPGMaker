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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE.values() for c in shades
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def draw_curled_copper_sheet() -> Image.Image:
    """32x16: Broad copper sheet lying flat on left and curling upward on right with dark front-edge spiral."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    out_void = C("cha", 0)      # #24142a deepest dark outline & spiral void
    out_cop = C("orange", 0)    # #4a2028 dark copper outline
    cop1 = C("orange", 1)       # #783420 deep copper shadow
    cop2 = C("orange", 2)       # #a85420 mid-dark copper
    cop3 = C("orange", 3)       # #d07a2c main copper
    cop4 = C("orange", 4)       # #e8a448 bright lit copper
    cop5 = C("orange", 5)       # #f6cc7c specular highlight
    aka4 = C("aka", 4)          # #ac5640 warm patina variation
    aka5 = C("aka", 5)          # #c87850 soft warm copper
    sh0 = C("ink", 0)           # #1a1226 contact shadow core
    sh1 = C("asphalt", 0)       # #1c1a2c soft contact shadow edge

    # Ground contact shadow (opaque dark ramp shades)
    hline(img, 2, 26, 14, sh0)
    put(img, 1, 14, sh1)
    hline(img, 27, 28, 14, sh1)
    hline(img, 27, 29, 13, sh0)
    put(img, 30, 13, sh1)
    hline(img, 28, 29, 12, sh1)

    # Flat copper sheet on the left (x=1..20, y=4..13) in 3/4 top-down perspective
    hline(img, 3, 19, 4, out_cop)

    # Fill top surface rows with perspective skew on left edge
    left_edges = {5: 3, 6: 2, 7: 2, 8: 2, 9: 1, 10: 1, 11: 1}
    for y, lx in left_edges.items():
        put(img, lx, y, out_cop if y < 11 else out_void)
        hline(img, lx + 1, 19, y, cop3)

    # Diagonal top-left specular sheen & warm hammered variation on flat sheet
    hline(img, 4, 9, 5, cop4)
    hline(img, 5, 6, 5, cop5)
    hline(img, 3, 4, 6, cop4)
    hline(img, 6, 11, 6, cop4)
    hline(img, 7, 8, 6, cop5)
    hline(img, 8, 13, 7, cop4)
    hline(img, 9, 10, 7, cop5)
    hline(img, 3, 6, 8, aka5)
    hline(img, 10, 14, 8, cop4)
    hline(img, 11, 15, 9, cop4)
    hline(img, 4, 8, 10, aka5)
    hline(img, 12, 14, 10, cop3)

    # Bright top-front rim catchlight along flat sheet
    hline(img, 2, 14, 11, cop4)
    hline(img, 15, 16, 11, cop3)

    # Concave shadow trough where flat sheet tucks under and curves up into the roll
    for y in range(5, 12):
        put(img, 16, y, cop2 if y >= 7 else cop3)
        put(img, 17, y, cop2)
        put(img, 18, y, cop1)
        put(img, 19, y, cop1)

    # Hammered copper dimples & corner rivets on flat end
    put(img, 4, 6, cop5)
    put(img, 5, 6, cop2)
    put(img, 3, 10, cop5)
    put(img, 4, 10, cop2)
    put(img, 7, 9, aka4)
    put(img, 13, 6, aka5)

    # Front thickness edge of flat sheet (y=12) & bottom outline (y=13)
    put(img, 1, 12, out_void)
    hline(img, 2, 11, 12, cop2)
    hline(img, 4, 7, 12, cop3)
    hline(img, 12, 18, 12, cop1)
    hline(img, 1, 26, 13, out_void)

    # 3/4 Top barrel of the upward-curled roll (x=19..30, y=1..10)
    hline(img, 22, 27, 1, out_cop)
    put(img, 21, 2, out_cop)
    hline(img, 22, 26, 2, cop5)
    put(img, 27, 2, cop4)
    put(img, 28, 2, out_cop)

    put(img, 20, 3, out_cop)
    hline(img, 21, 26, 3, cop4)
    hline(img, 27, 28, 3, cop3)
    put(img, 29, 3, out_void)

    put(img, 19, 4, out_cop)
    put(img, 20, 4, cop3)
    hline(img, 21, 22, 4, cop4)
    put(img, 28, 4, cop3)
    put(img, 29, 4, out_void)

    # Left overhanging barrel edge curving down into crease
    put(img, 19, 5, out_cop)
    put(img, 20, 5, cop3)
    put(img, 21, 5, cop2)
    for y in (6, 7, 8):
        put(img, 19, y, out_void)
        put(img, 20, y, cop2 if y < 8 else cop1)
    put(img, 20, 9, cop1)
    put(img, 20, 10, cop1)
    put(img, 20, 11, cop2)

    # Fill front-edge spiral interior disc with deep dark void (#24142a)
    draw.rectangle([21, 5, 29, 11], fill=out_void)

    # Outer right boundary & outer wall thickness of curl
    put(img, 29, 5, cop2)
    vline(img, 30, 5, 9, out_void)
    put(img, 29, 10, out_void)
    hline(img, 28, 29, 11, out_void)
    hline(img, 27, 28, 12, out_void)

    # Continuous copper spiral ribbon exposed along the front edge
    # 1. Bottom sweep from flat sheet into outer right rise
    put(img, 19, 12, cop2)
    hline(img, 20, 21, 12, cop3)
    hline(img, 22, 24, 12, cop4)
    hline(img, 25, 26, 12, cop3)
    put(img, 27, 11, cop3)
    put(img, 28, 10, cop3)
    put(img, 29, 9, cop3)
    vline(img, 29, 6, 8, cop4)
    put(img, 28, 5, cop4)

    # 2. Top-front arch of spiral
    hline(img, 24, 27, 4, cop5)
    put(img, 23, 4, cop4)

    # 3. Inner-left descending turn
    put(img, 22, 5, cop4)
    vline(img, 21, 6, 7, cop4)
    vline(img, 21, 8, 9, cop3)
    put(img, 22, 10, cop3)

    # 4. Inner-bottom sweep
    put(img, 23, 10, cop3)
    put(img, 24, 10, cop4)
    put(img, 25, 10, cop3)
    put(img, 26, 10, cop2)

    # 5. Inner-right ascending turn
    vline(img, 27, 8, 9, cop3)
    put(img, 27, 7, cop4)
    put(img, 26, 6, cop4)

    # 6. Inner-top & central spiral tip
    put(img, 25, 6, cop4)
    put(img, 24, 6, cop3)
    put(img, 23, 7, cop3)
    put(img, 23, 8, cop4)
    put(img, 24, 8, cop5)

    return img


def draw_giants_buckle() -> Image.Image:
    """32x32: Shield-sized brass belt buckle on the ground, clipped corners & thick central tongue."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    b0 = C("straw", 0)      # #3c3020 deepest dark brass outline
    b1 = C("yellow", 0)     # #4a3020 dark brass shadow / inner crease
    b2 = C("yellow", 1)     # #7a5420 shaded front brass wall
    b3 = C("yellow", 2)     # #aa8024 mid-dark brass bevel
    b4 = C("yellow", 3)     # #d4ac38 main rich brass top plane
    b5 = C("yellow", 4)     # #ecd060 lit top-left brass highlight
    b6 = C("yellow", 5)     # #f8eca0 bright specular brass glint
    st2 = C("straw", 2)     # #857644 weathered antique brass accent
    sh0 = C("ink", 0)       # #1a1226 contact shadow core
    sh1 = C("asphalt", 0)   # #1c1a2c soft contact shadow edge

    def in_outer_oct(x: int, y: int) -> bool:
        if not (2 <= x <= 29 and 1 <= y <= 24):
            return False
        if (x - 2) + (y - 1) < 5:
            return False
        if (29 - x) + (y - 1) < 5:
            return False
        if (x - 2) + (24 - y) < 5:
            return False
        if (29 - x) + (24 - y) < 5:
            return False
        return True

    def in_inner_hole(x: int, y: int) -> bool:
        return 8 <= x <= 23 and 5 <= y <= 20

    # Bottom Y of top plane for each X column (2..29)
    y_bot_map: dict[int, int] = {}
    for x in range(2, 30):
        ys = [y for y in range(1, 25) if in_outer_oct(x, y)]
        if ys:
            y_bot_map[x] = max(ys)

    # 1. Ground contact shadow beneath the heavy outer front face
    for x, yb in y_bot_map.items():
        put(img, x, yb + 5, sh0 if 5 <= x <= 26 else sh1)
        if 7 <= x <= 24:
            put(img, x, yb + 6, sh1)

    # 2. Outer 3D front vertical faces (3px brass wall + 1px dark outline)
    for x, yb in y_bot_map.items():
        for dy in (1, 2, 3):
            wy = yb + dy
            if x in (2, 29):
                col = b0
            elif x < 7:
                # Front-left clipped corner facet catches top-left light
                col = b4 if dy == 1 else b3
            elif x == 7 or x == 24:
                # Vertical corner facet seam
                col = b1
            elif x < 24:
                # Broad front vertical wall
                col = b3 if (dy == 1 and x < 16) else b2
            else:
                # Front-right clipped corner facet turned away from light
                col = b2 if dy == 1 else b1
            put(img, x, wy, col)
        put(img, x, yb + 4, b0)

    # Battle nicks & texture on the front wall
    put(img, 12, 25, b1)
    put(img, 12, 26, b3)
    put(img, 19, 26, b1)
    put(img, 20, 27, b1)

    # 3. Inner back vertical wall of the open rectangle (x=8..23, y=5..7)
    for x in range(8, 24):
        for y in (5, 6):
            if x <= 10:
                col = b3 if y == 5 else b2
            elif x <= 20:
                col = b2
            else:
                col = b1
            put(img, x, y, col)
        put(img, x, 7, b0)

    # 4. Top plane of the clipped-corner brass buckle frame
    for y in range(1, 25):
        for x in range(2, 30):
            if not in_outer_oct(x, y) or in_inner_hole(x, y):
                continue

            is_top_out = not in_outer_oct(x, y - 1)
            is_bot_out = not in_outer_oct(x, y + 1)
            is_left_out = not in_outer_oct(x - 1, y)
            is_right_out = not in_outer_oct(x + 1, y)

            # Outer silhouette outline (top, left, right, upper chamfers)
            if is_top_out or (is_left_out and not is_bot_out) or (is_right_out and not is_bot_out):
                put(img, x, y, b0)
                continue
            if (is_left_out or is_right_out) and x in (2, 29):
                put(img, x, y, b0)
                continue

            # Inner rectangular cutout rim outlines
            if x == 7 and 5 <= y <= 20:
                put(img, x, y, b0)
                continue
            if x == 24 and 5 <= y <= 20:
                put(img, x, y, b0)
                continue
            if y == 4 and 7 <= x <= 24:
                put(img, x, y, b1)
                continue
            if y == 21 and 7 <= x <= 24:
                put(img, x, y, b0)
                continue

            # Base brass top fill
            col = b4

            # Top-left bright outer bevel highlights
            if not in_outer_oct(x, y - 2) and x <= 22:
                col = b5
            if not in_outer_oct(x - 2, y) and y <= 18:
                col = b5
            if (x - 2) + (y - 1) == 6:
                col = b6

            # Front junction bevel highlight where top plane meets front vertical wall
            if y == y_bot_map[x]:
                if x < 7:
                    col = b5
                elif x <= 19:
                    col = b5
                elif x <= 24:
                    col = b4
                else:
                    col = b3

            # Inner catchlights facing top-left light
            if y == 22 and 8 <= x <= 22:
                col = b5
            if x == 25 and 6 <= y <= 20:
                col = b5

            # Subtle recessed decorative track on broad side & top/bottom bars
            if (x in (4, 5) and 8 <= y <= 18) or (x in (26, 27) and 8 <= y <= 18):
                if x in (4, 26):
                    col = st2
            if y == 3 and 9 <= x <= 22:
                col = b4 if x < 16 else b3

            put(img, x, y, col)

    # Specular gleam along top-left rim & 4 shield-scale corner bosses
    hline(img, 8, 14, 2, b6)
    bosses = [(5, 5, True), (25, 5, False), (5, 19, True), (25, 19, False)]
    for bx, by, bright in bosses:
        put(img, bx, by, b6 if bright else b5)
        put(img, bx + 1, by, b4 if bright else b3)
        put(img, bx, by + 1, b3 if bright else b2)
        put(img, bx + 1, by + 1, b1)

    # Battle dent on top-right & bottom-left frame
    put(img, 20, 2, b2)
    put(img, 21, 2, b5)
    put(img, 15, 23, b2)
    put(img, 16, 23, b5)

    # 5. Thick central tongue crossing horizontally across the open rectangle
    # Hinge barrel wrapping the right frame bar (x=23..28, y=10..17)
    hline(img, 23, 28, 10, b0)
    hline(img, 23, 28, 17, b0)
    for y in range(11, 17):
        put(img, 23, y, b0 if y in (11, 15, 16) else b1)
        put(img, 28, y, b0)
    hline(img, 24, 27, 11, b5)
    put(img, 25, 11, b6)
    hline(img, 24, 27, 12, b4)
    hline(img, 24, 27, 13, b4)
    hline(img, 24, 27, 14, b3)
    hline(img, 24, 27, 15, b2)
    hline(img, 24, 27, 16, b1)
    # Folded strap seam groove on hinge collar
    vline(img, 26, 11, 15, b2)
    put(img, 26, 16, b0)

    # Thick tongue shaft spanning the open cutout (x=6..23, y=11..16)
    hline(img, 6, 22, 11, b0)
    hline(img, 6, 22, 12, b5)
    hline(img, 8, 16, 12, b6)
    hline(img, 5, 22, 13, b4)
    hline(img, 6, 22, 14, b3)
    hline(img, 7, 15, 14, b4)
    hline(img, 6, 22, 15, b2)
    hline(img, 19, 22, 15, b1)
    hline(img, 6, 22, 16, b0)

    # Sword nick on central tongue
    put(img, 14, 12, b3)
    put(img, 14, 13, b2)
    put(img, 15, 13, b5)

    # Heavy chisel-pointed tip resting atop the left frame bar (x=3..6, y=11..16)
    put(img, 5, 11, b0)
    put(img, 5, 12, b6)
    put(img, 5, 13, b4)
    put(img, 5, 14, b2)
    put(img, 5, 15, b0)

    put(img, 4, 12, b0)
    put(img, 4, 13, b5)
    put(img, 4, 14, b2)
    put(img, 4, 15, b0)

    put(img, 3, 13, b0)

    # Cast shadow of tongue tip onto the left brass bar
    hline(img, 4, 5, 16, b1)
    put(img, 6, 17, b2)

    return img


def draw_iron_stirrup_pair() -> Image.Image:
    """32x32: Two broad iron stirrups standing on flat treads; right one turned sideways showing deep footplate."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    i0 = C("kuro", 0)       # #14121f darkest forged iron outline
    i1 = C("kuro", 1)       # #201e30 deep iron shadow
    i2 = C("kuro", 2)       # #2f2e42 dark iron shaded face
    i3 = C("kuro", 3)       # #414257 mid-dark iron
    i4 = C("kuro", 4)       # #575a6c mid iron top surface
    i5 = C("kuro", 5)       # #727685 bright iron bevel
    i6 = C("kuro", 6)       # #949aa2 forged highlight
    i7 = C("kuro", 7)       # #b9bdbc top-left glint
    sh0 = C("ink", 0)       # #1a1226 contact shadow core
    sh1 = C("asphalt", 0)   # #1c1a2c soft contact shadow edge

    # =========================================================================
    # STIRRUP 1 (Left, x=1..14, y=2..24) — Front-facing 3/4 view
    # =========================================================================
    # Contact shadow
    hline(img, 2, 13, 23, sh0)
    hline(img, 3, 12, 24, sh1)

    # Flat tread top plane (y=17..19) & front edge thickness (y=20..22)
    hline(img, 3, 12, 17, i0)
    hline(img, 3, 12, 18, i4)
    for rx in (5, 7, 9, 11):
        put(img, rx, 18, i2)
    hline(img, 3, 12, 19, i5)
    hline(img, 10, 12, 19, i4)
    hline(img, 2, 7, 20, i3)
    hline(img, 8, 13, 20, i2)
    hline(img, 2, 6, 21, i2)
    hline(img, 7, 13, 21, i1)
    hline(img, 2, 13, 22, i0)

    # Top strap-eye apex block (x=5..10, y=2..6) with visible 3/4 top plane
    hline(img, 5, 10, 2, i0)
    put(img, 5, 3, i0)
    put(img, 6, 3, i7)
    hline(img, 7, 8, 3, i6)
    put(img, 9, 3, i5)
    put(img, 10, 3, i0)

    put(img, 5, 4, i0)
    hline(img, 6, 8, 4, i4)
    put(img, 9, 4, i3)
    put(img, 10, 4, i0)

    put(img, 5, 5, i0)
    put(img, 6, 5, i3)
    hline(img, 7, 8, 5, i0)  # horizontal strap slot
    put(img, 9, 5, i2)
    put(img, 10, 5, i0)

    put(img, 4, 6, i0)
    put(img, 5, 6, i5)
    hline(img, 6, 9, 6, i3)
    put(img, 10, 6, i2)
    put(img, 11, 6, i0)

    # Left & right sloping broad iron arms framing the open triangular loop
    left_arm_rows = {
        7: [(4, i0), (5, i6), (6, i0)],
        8: [(4, i0), (5, i6), (6, i0)],
        9: [(3, i0), (4, i6), (5, i4), (6, i0)],
        10: [(3, i0), (4, i6), (5, i0)],
        11: [(3, i0), (4, i5), (5, i0)],
        12: [(2, i0), (3, i6), (4, i4), (5, i0)],
        13: [(2, i0), (3, i5), (4, i0)],
        14: [(2, i0), (3, i5), (4, i0)],
        15: [(1, i0), (2, i6), (3, i4), (4, i0)],
        16: [(1, i0), (2, i5), (3, i0)],
        17: [(1, i0), (2, i5), (3, i3)],
        18: [(1, i0), (2, i5), (3, i4)],
        19: [(1, i0), (2, i4), (3, i5)],
        20: [(1, i0), (2, i3)],
        21: [(1, i0), (2, i2)],
    }
    right_arm_rows = {
        7: [(9, i0), (10, i4), (11, i0)],
        8: [(9, i0), (10, i4), (11, i0)],
        9: [(9, i0), (10, i4), (11, i2), (12, i0)],
        10: [(10, i0), (11, i3), (12, i0)],
        11: [(10, i0), (11, i3), (12, i0)],
        12: [(10, i0), (11, i4), (12, i2), (13, i0)],
        13: [(11, i0), (12, i3), (13, i0)],
        14: [(11, i0), (12, i3), (13, i0)],
        15: [(11, i0), (12, i4), (13, i2), (14, i0)],
        16: [(12, i0), (13, i3), (14, i0)],
        17: [(12, i3), (13, i2), (14, i0)],
        18: [(12, i3), (13, i2), (14, i0)],
        19: [(12, i3), (13, i2), (14, i0)],
        20: [(13, i1), (14, i0)],
        21: [(13, i1), (14, i0)],
    }
    for y, pixels in left_arm_rows.items():
        for x, col in pixels:
            put(img, x, y, col)
    for y, pixels in right_arm_rows.items():
        for x, col in pixels:
            put(img, x, y, col)

    # =========================================================================
    # STIRRUP 2 (Right, x=15..30, y=6..29) — Turned sideways in 3/4 view
    # showing the deep toe-to-heel footplate beneath its triangular loop
    # =========================================================================
    # 1. Ground contact shadow under deep footplate
    put(img, 16, 25, sh1)
    put(img, 17, 26, sh0)
    put(img, 18, 27, sh0)
    hline(img, 19, 29, 28, sh0)
    put(img, 30, 28, sh1)
    hline(img, 20, 28, 29, sh1)

    # 2. Deep footplate (14px deep toe-to-heel x=15..30, y=19..27)
    hline(img, 16, 28, 19, i0)

    # Row 20: broad flat top plane back strip
    put(img, 15, 20, i0)
    hline(img, 16, 17, 20, i5)
    hline(img, 18, 28, 20, i4)
    put(img, 29, 20, i0)

    # Row 21: top plane with anti-slip iron tread ribs + left heel edge start
    put(img, 15, 21, i0)
    put(img, 16, 21, i3)
    hline(img, 17, 29, 21, i4)
    for gx in (19, 21, 23, 28):
        put(img, gx, 21, i2)
    put(img, 30, 21, i0)

    # Row 22: deep top plane middle + left heel wall
    put(img, 15, 22, i0)
    hline(img, 16, 17, 22, i2)
    hline(img, 18, 29, 22, i4)
    for gx in (20, 22, 28):
        put(img, gx, 22, i2)
    put(img, 30, 22, i0)

    # Row 23: deep top plane lower + left heel wall
    put(img, 16, 23, i0)
    hline(img, 17, 18, 23, i2)
    hline(img, 19, 29, 23, i4)
    for gx in (21, 23, 29):
        put(img, gx, 23, i3)
    put(img, 30, 23, i0)

    # Row 24: crisp front-top bevel across the deep footplate
    put(img, 17, 24, i0)
    put(img, 18, 24, i2)
    hline(img, 19, 29, 24, i5)
    put(img, 30, 24, i0)

    # Rows 25..26: thick forged front vertical edge of footplate; Row 27: bottom outline
    put(img, 18, 25, i0)
    hline(img, 19, 24, 25, i3)
    hline(img, 25, 29, 25, i2)
    put(img, 30, 25, i0)

    put(img, 18, 26, i0)
    hline(img, 19, 23, 26, i2)
    hline(img, 24, 29, 26, i1)
    put(img, 30, 26, i0)

    hline(img, 19, 29, 27, i0)

    # 3. Far arm of triangular loop (rising from back-mid edge of deep footplate to apex)
    far_arm_rows = {
        9: [(20, i0), (21, i5)],
        10: [(20, i0), (21, i5), (22, i0)],
        11: [(19, i0), (20, i5), (21, i0)],
        12: [(19, i0), (20, i5), (21, i0)],
        13: [(18, i0), (19, i5), (20, i0)],
        14: [(18, i0), (19, i4), (20, i0)],
        15: [(18, i0), (19, i4), (20, i0)],
        16: [(17, i0), (18, i5), (19, i0)],
        17: [(17, i0), (18, i4), (19, i0)],
        18: [(17, i0), (18, i4), (19, i0)],
        19: [(17, i0), (18, i4), (19, i3)],
        20: [(18, i4), (19, i2)],  # weld & slight shadow onto back of footplate
    }
    for y, pixels in far_arm_rows.items():
        for x, col in pixels:
            put(img, x, y, col)

    # 4. Turned top strap-eye apex (x=20..25, y=6..9)
    hline(img, 21, 24, 6, i0)
    put(img, 20, 7, i0)
    put(img, 21, 7, i7)
    hline(img, 22, 23, 7, i6)
    put(img, 24, 7, i5)
    put(img, 25, 7, i0)

    put(img, 20, 8, i0)
    put(img, 21, 8, i5)
    hline(img, 22, 23, 8, i0)  # angled strap slot
    put(img, 24, 8, i4)
    put(img, 25, 8, i0)

    # 5. Near arm of triangular loop (sloping down-right to front-mid edge of deep footplate,
    # leaving both heel side x=16..23 and toe side x=28..29 of the deep footplate visible)
    near_arm_rows = {
        9: [(22, i3), (23, i6), (24, i4), (25, i0)],
        10: [(23, i6), (24, i4), (25, i2), (26, i0)],
        11: [(23, i0), (24, i6), (25, i4), (26, i0)],
        12: [(23, i0), (24, i6), (25, i4), (26, i0)],
        13: [(23, i0), (24, i6), (25, i4), (26, i2), (27, i0)],
        14: [(24, i0), (25, i6), (26, i4), (27, i0)],
        15: [(24, i0), (25, i5), (26, i4), (27, i0)],
        16: [(24, i0), (25, i6), (26, i4), (27, i2), (28, i0)],
        17: [(24, i0), (25, i5), (26, i3), (27, i0)],
        18: [(24, i0), (25, i5), (26, i3), (27, i0)],
        19: [(24, i0), (25, i5), (26, i3), (27, i0)],
        20: [(24, i0), (25, i5), (26, i3), (27, i0)],
        21: [(24, i0), (25, i5), (26, i3), (27, i0)],
        22: [(24, i0), (25, i5), (26, i3), (27, i0)],
        23: [(24, i0), (25, i5), (26, i3), (27, i0)],
        24: [(24, i6), (25, i5), (26, i4), (27, i3)],
        25: [(24, i4), (25, i3), (26, i2), (27, i2)],
    }
    for y, pixels in near_arm_rows.items():
        for x, col in pixels:
            put(img, x, y, col)

    # Shadow cast by near arm onto the top plane of the deep footplate (left of arm)
    vline(img, 23, 21, 23, i2)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-curled-copper-sheet", (32, 16), draw_curled_copper_sheet()),
        ("fa-giants-buckle", (32, 32), draw_giants_buckle()),
        ("fa-iron-stirrup-pair", (32, 32), draw_iron_stirrup_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()