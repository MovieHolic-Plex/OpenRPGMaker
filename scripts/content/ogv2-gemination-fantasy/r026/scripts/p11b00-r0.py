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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color_hex: str) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(color_hex))


def draw_pattern(img: Image.Image, ox: int, oy: int, rows: list[str], mapping: dict[str, str]) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in mapping:
                px(img, ox + dx, oy + dy, mapping[ch])


def draw_iron_block(
    img: Image.Image,
    x0: int,
    x1: int,
    yt0: int,
    yt1: int,
    yf1: int,
    notches: int,
) -> None:
    ib = PALETTE["ibushi"]
    ch = PALETTE["cha"]
    w = x1 - x0 + 1
    yf0 = yt1 + 1

    # Chamfered outer silhouette outline in darkest iron ramp shade
    for x in range(x0 + 1, x1):
        px(img, x, yt0, ib[0])
        px(img, x, yf1, ib[0])
    for y in range(yt0 + 1, yf1):
        px(img, x0, y, ib[0])
        px(img, x1, y, ib[0])

    # Lit 3/4 top face (dull grey iron, bright top-left lighting)
    for y in range(yt0 + 1, yt1):
        for x in range(x0 + 1, x1):
            if x <= x0 + (w // 2) and y <= yt0 + 2:
                col = ib[6]
            elif x >= x1 - 1:
                col = ib[4]
            else:
                col = ib[5]
            px(img, x, y, col)

    # Front-top bevel ridge across the front edge of the top face
    for x in range(x0 + 1, x1):
        if x == x0 + 1:
            px(img, x, yt1, ch[5])  # subtle rusty bevel fleck on front-left corner
        elif x == x1 - 1:
            px(img, x, yt1, ib[4])
        elif x <= x1 - 3:
            px(img, x, yt1, ib[7])
        else:
            px(img, x, yt1, ib[6])

    # Shaded front face showing heavy cast volume, corner bevels, and stamped marks
    for y in range(yf0, yf1):
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                col = ib[4] if y < yf0 + 3 else ib[3]
            elif x >= x1 - 2:
                col = ib[1]
            elif y == yf1 - 1:
                col = ib[1]
            elif y == yf0 and x <= x0 + (w // 2) + 1:
                col = ib[3]
            else:
                col = ib[2]
            px(img, x, y, col)

    # Subtle weathered rusty bevel accents along front corners
    if yf1 - yf0 >= 4:
        px(img, x0 + 1, yf0, ch[4])
        px(img, x0 + 1, yf0 + 2, ch[3])
        px(img, x1 - 1, yf0 + 1, ch[2])
        if yf1 - yf0 >= 7:
            px(img, x0 + 2, yf0, ch[4])
            px(img, x1 - 1, yf1 - 3, ch[2])

    # Cast surface pit/mottle texture and recessed weight-mark bars on front face
    mid_x = (x0 + x1) // 2
    mid_y = (yf0 + yf1) // 2
    if w >= 12 and (yf1 - yf0) >= 8:
        rect_fill(img, x0 + 3, yf0 + 2, x1 - 3, yf1 - 3, ib[1])
        rect_fill(img, x0 + 4, yf0 + 3, x1 - 3, yf1 - 3, ib[2])
        for x in range(x0 + 3, x1 - 2):
            px(img, x, yf1 - 3, ib[3])
        start_nx = mid_x - notches + 1
        for i in range(notches):
            nx = start_nx + i * 2
            if x0 + 3 < nx < x1 - 3:
                px(img, nx, mid_y - 1, ib[4])
                px(img, nx, mid_y, ib[3])
    else:
        # Compact weight stamp on smallest front face
        px(img, mid_x - 1, mid_y - 1, ib[1])
        px(img, mid_x, mid_y - 1, ib[1])
        px(img, mid_x + 1, mid_y - 1, ib[1])
        px(img, mid_x, mid_y, ib[4])


def build_casting_flask_weights() -> Image.Image:
    """fa-casting-flask-weights: 32x32 px.
    Three heavy square iron weights of different sizes stacked/stepped like stairs,
    each with a big ring handle on top, dull grey iron with lit top faces.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ib = PALETTE["ibushi"]
    ku = PALETTE["kuro"]
    st = PALETTE["steel"]

    ring_map = {
        "O": st[0],
        "S": st[1],
        "D": st[2],
        "B": st[3],
        "M": st[4],
        "L": st[5],
        "H": st[6],
    }

    # Opaque soft ground contact shadows beneath the three stepped blocks
    rect_fill(img, 2, 24, 16, 25, ku[0])
    px(img, 1, 24, ib[0])
    rect_fill(img, 11, 27, 24, 28, ku[0])
    rect_fill(img, 20, 29, 30, 30, ku[0])
    px(img, 19, 29, ib[0])
    px(img, 30, 29, ib[0])

    # 1. LARGE WEIGHT (Back-Left step: 15px wide x 19px tall block, top y=6..12)
    draw_iron_block(img, x0=2, x1=16, yt0=6, yt1=12, yf1=24, notches=3)
    # Handle shadow cast to bottom-right onto Large lit top face
    rect_fill(img, 10, 8, 14, 10, ib[4])
    px(img, 11, 9, ib[3])
    px(img, 12, 9, ib[3])
    # Big 9x8 iron ring handle on top (3x2 transparent hole at x=8..10, y=4..5)
    large_ring = [
        "..OOOOO..",
        ".OHLLLMO.",
        "OHOOOOODO",
        "OLO...ODO",
        "OLO...OSO",
        "OMOOOOOSO",
        ".OMDBDSO.",
        "..OBBBO..",
    ]
    draw_pattern(img, 5, 1, large_ring, ring_map)

    # 2. MEDIUM WEIGHT (Middle step: 13px wide x 16px tall block, top y=12..17)
    draw_iron_block(img, x0=11, x1=23, yt0=12, yt1=17, yf1=27, notches=2)
    # Cast shadow from Medium block onto Large block's front face to its left
    for y in range(13, 25):
        px(img, 10, y, ib[1])
    # Handle shadow cast onto Medium lit top face
    rect_fill(img, 18, 14, 21, 15, ib[4])
    px(img, 19, 15, ib[3])
    # Big 8x8 iron ring handle on top (2x2 transparent hole at x=17..18, y=10..11)
    medium_ring = [
        "..OOOO..",
        ".OHLLMO.",
        "OHOOOODO",
        "OLO..ODO",
        "OMO..OSO",
        "OMOOOOSO",
        ".ODBBSO.",
        "..OBBO..",
    ]
    draw_pattern(img, 14, 7, medium_ring, ring_map)

    # 3. SMALL WEIGHT (Front-Right step: 10px wide x 12px tall block, top y=18..21)
    draw_iron_block(img, x0=20, x1=29, yt0=18, yt1=21, yf1=29, notches=1)
    # Cast shadow from Small block onto Medium block's front face to its left
    for y in range(19, 27):
        px(img, 19, y, ib[1])
    # Handle shadow cast onto Small lit top face
    px(img, 26, 19, ib[4])
    px(img, 27, 19, ib[4])
    px(img, 26, 20, ib[3])
    # Big 7x7 iron ring handle on top (1x2 transparent hole at x=25, y=16..17)
    small_ring = [
        "..OOO..",
        ".OHLMO.",
        "OHOOODO",
        "OLO.ODO",
        "OMO.OSO",
        ".ODOSO.",
        "..OBO..",
    ]
    draw_pattern(img, 22, 13, small_ring, ring_map)

    return img


def build_forge_leaf_springs() -> Image.Image:
    """fa-forge-leaf-springs: 32x16 px.
    A stack of 5 long curved blue-steel leaf-spring plates of decreasing length
    clamped together in the middle with an iron band, lying on a wooden block;
    bow shape and curled end eyes clear in 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    tl = PALETTE["tile"]
    st = PALETTE["steel"]
    fl = PALETTE["flagstone"]
    wd = PALETTE["wood"]
    cd = PALETTE["cedar"]
    dw = PALETTE["darkwood"]

    # 1. STOUT 3/4 WOODEN SUPPORT BLOCK UNDER CENTER BELLY (x=8..23, y=10..15)
    # Soft contact shadow around base
    px(img, 7, 15, dw[0])
    px(img, 24, 15, dw[0])
    for x in range(8, 24):
        px(img, x, 15, wd[0])
    for x in range(9, 23):
        px(img, x, 10, wd[0])
    for y in range(11, 15):
        px(img, 8, y, wd[0])
        px(img, 23, y, wd[0])

    # Lit 3/4 top plane of wooden block (y=11..12, visible flanking the spring belly)
    for x in range(9, 23):
        px(img, x, 11, cd[5] if x < 16 else cd[4])
        px(img, x, 12, cd[6] if x < 15 else (cd[5] if x < 21 else cd[4]))

    # Front vertical face of wooden block with warm wood grain (y=13..14)
    for x in range(9, 23):
        if x == 9:
            c13, c14 = cd[4], cd[4]
        elif x >= 21:
            c13, c14 = wd[3], wd[2]
        elif x < 16:
            c13, c14 = wd[5], wd[5]
        else:
            c13, c14 = wd[4], wd[4]
        px(img, x, 13, c13)
        px(img, x, 14, c14)

    # Wood grain lines and cast shadow under the spring belly
    for x in (11, 12, 19):
        px(img, x, 14, wd[3])
    px(img, 20, 14, wd[2])
    for x in range(12, 20):
        px(img, x, 13, wd[2] if 13 <= x <= 18 else wd[3])

    # 2. STACK OF 5 CURVED BLUE-STEEL LEAF-SPRING PLATES (x=1..30)
    # Bow curve top outline y-offset for columns x=5..26
    def top_y(x: int) -> int:
        d = min(x, 31 - x)
        if d <= 5:
            return 1
        if d <= 7:
            return 2
        if d <= 10:
            return 3
        return 4

    # Draw curved span x=5..26 (Plates 1..5 stepping shorter toward bottom)
    # Plate spans:
    #   Plate 1 (top + curled eyes): x=1..30 (30 px)
    #   Plate 2:                     x=5..26 (22 px)
    #   Plate 3:                     x=7..24 (18 px)
    #   Plate 4:                     x=9..22 (14 px)
    #   Plate 5 (bottom):            x=11..20 (10 px)
    for x in range(5, 27):
        ty = top_y(x)
        is_right = x >= 19

        # Top outline of top leaf
        px(img, x, ty, tl[0])
        # Broad 3/4 top face of Leaf 1 (2px tall across the curved strip)
        px(img, x, ty + 1, tl[4] if is_right else tl[5])
        if x <= 10:
            bevel_col = st[6]
        elif x <= 22:
            bevel_col = tl[6]
        else:
            bevel_col = tl[5]
        px(img, x, ty + 2, bevel_col)

        # Plate 1 front edge (light blue-steel)
        e1 = ty + 3
        px(img, x, e1, tl[3] if x >= 23 else tl[4])

        # Plate 2 (x=5..26, dark blue-steel for crisp plate separation, bright stepped tips)
        e2 = ty + 4
        if x in (5, 26):
            px(img, x, e2, tl[0])
            px(img, x, e2 + 1, tl[0])
        elif x == 6:
            px(img, x, e2, tl[6])
            px(img, x, e2 + 1, tl[0])
        elif x == 25:
            px(img, x, e2, tl[5])
            px(img, x, e2 + 1, tl[0])
        else:
            px(img, x, e2, tl[1] if x >= 22 else tl[2])

        # Plate 3 (x=7..24, light blue-steel, bright stepped tips)
        if 7 <= x <= 24:
            e3 = ty + 5
            if x in (7, 24):
                px(img, x, e3, tl[0])
                px(img, x, e3 + 1, tl[0])
            elif x == 8:
                px(img, x, e3, st[6])
                px(img, x, e3 + 1, tl[0])
            elif x == 23:
                px(img, x, e3, tl[5])
                px(img, x, e3 + 1, tl[0])
            else:
                px(img, x, e3, tl[4] if is_right else tl[5])

        # Plate 4 (x=9..22, dark blue-steel, bright stepped tips)
        if 9 <= x <= 22:
            e4 = ty + 6
            if x in (9, 22):
                px(img, x, e4, tl[0])
                px(img, x, e4 + 1, tl[0])
            elif x == 10:
                px(img, x, e4, tl[6])
                px(img, x, e4 + 1, tl[0])
            elif x == 21:
                px(img, x, e4, tl[4])
                px(img, x, e4 + 1, tl[0])
            else:
                px(img, x, e4, tl[1] if is_right else tl[2])

        # Plate 5 (x=11..20, shortest bottom leaf resting on wood top plane, light steel)
        if 11 <= x <= 20:
            e5 = ty + 7  # y = 11
            if x in (11, 20):
                px(img, x, e5, tl[0])
            elif x == 12:
                px(img, x, e5, st[6])
            elif x == 19:
                px(img, x, e5, tl[5])
            else:
                px(img, x, e5, tl[4] if x >= 18 else tl[5])
            px(img, x, e5 + 1, tl[0])

    # Rolled / Curled Eyes at both raised ends of Plate 1 (x=1..4 and x=27..30, y=0..5)
    left_eye_map = {
        "O": tl[0],
        "2": tl[2],
        "3": tl[3],
        "4": tl[4],
        "5": tl[5],
        "6": tl[6],
        "H": st[6],
    }
    left_eye = [
        ".OO.",
        "OH6O",
        "O565",
        "O4O6",
        "O234",
        ".OOO",
    ]
    draw_pattern(img, 1, 0, left_eye, left_eye_map)

    right_eye_map = {
        "O": tl[0],
        "1": tl[1],
        "2": tl[2],
        "3": tl[3],
        "4": tl[4],
        "5": tl[5],
        "6": tl[6],
    }
    right_eye = [
        ".OO.",
        "O65O",
        "553O",
        "5O2O",
        "321O",
        "OOO.",
    ]
    draw_pattern(img, 27, 0, right_eye, right_eye_map)

    # 3. CENTRAL FORGED IRON CLAMP BAND (x=14..17, y=3..12, proud of stack)
    for x in range(14, 18):
        px(img, x, 3, fl[0])
        px(img, x, 12, fl[0])
    for y in range(4, 12):
        px(img, 14, y, fl[0])
        px(img, 17, y, fl[0])

    # Clamp 3/4 lit top plane (y=4..5) and crisp front-top bevel (y=6)
    px(img, 15, 4, fl[5])
    px(img, 16, 4, fl[4])
    px(img, 15, 5, st[6])  # clamp bolt/rivet highlight on top
    px(img, 16, 5, fl[4])
    px(img, 15, 6, fl[5])
    px(img, 16, 6, fl[5])

    # Clamp vertical front strap clamping all 5 plates (y=7..11)
    for y in range(7, 12):
        if y == 9:
            px(img, 15, y, fl[2])
            px(img, 16, y, fl[1])
        elif y >= 10:
            px(img, 15, y, fl[2])
            px(img, 16, y, fl[1])
        else:
            px(img, 15, y, fl[3])
            px(img, 16, y, fl[2])

    # 1px cast shadow to the right of the proud clamp band across the leaves
    px(img, 18, 5, tl[3])
    px(img, 18, 6, tl[4])
    px(img, 18, 7, tl[2])
    px(img, 18, 9, tl[3])
    px(img, 18, 11, tl[3])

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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(0)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-casting-flask-weights", (32, 32), build_casting_flask_weights()),
        ("fa-forge-leaf-springs", (32, 16), build_forge_leaf_springs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()