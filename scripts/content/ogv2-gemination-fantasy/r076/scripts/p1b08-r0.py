import math
import os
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def build_paddle_peg_table() -> Image.Image:
    """32x32: Round pine tabletop between two broad upright paddle blades, pale blade-tip feet, dark crossbar."""
    img = Image.Image.new(Image.new("RGBA", (32, 32), (0, 0, 0, 0))) if False else Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under feet and subtle floor shadow under table
    hline(img, 2, 8, 29, asp[1])
    hline(img, 3, 7, 29, asp[0])
    hline(img, 3, 7, 30, asp[1])
    hline(img, 4, 6, 30, asp[0])

    hline(img, 23, 29, 29, asp[1])
    hline(img, 24, 28, 29, asp[0])
    hline(img, 24, 28, 30, asp[1])
    hline(img, 25, 27, 30, asp[0])

    hline(img, 10, 21, 29, asp[1])
    hline(img, 13, 18, 29, asp[0])

    # 2. Left upright paddle blade (x=2..8, y=4..29), tip-down so pale blade tip forms the foot
    # Cut throat top plane (3/4 view)
    hline(img, 3, 6, 4, fw[0])
    put(img, 3, 5, fw[0])
    put(img, 4, 5, fw[5])
    put(img, 5, 5, fw[4])
    put(img, 6, 5, fw[0])
    # Throat neck (y=6..7)
    for y in (6, 7):
        put(img, 3, y, fw[0])
        put(img, 4, y, fw[4])
        put(img, 5, y, fw[3])
        put(img, 6, y, fw[0])
    # Shoulder flare (y=8)
    put(img, 2, 8, fw[0])
    put(img, 3, 8, fw[5])
    put(img, 4, 8, fw[4])
    put(img, 5, 8, fw[3])
    put(img, 6, 8, fw[2])
    put(img, 7, 8, fw[0])
    # Broad upright paddle blade body (y=9..23)
    for y in range(9, 24):
        put(img, 2, y, fw[0])
        put(img, 3, y, fw[5] if y < 18 else fw[4])
        put(img, 4, y, fw[4] if y < 20 else fw[3])
        # Central raised paddle spine ridge at x=5
        put(img, 5, y, fw[5] if y < 16 else fw[4])
        put(img, 6, y, fw[2])
        put(img, 7, y, fw[1] if y < 19 else fw[2])
        put(img, 8, y, fw[0])
    # Transition stripe into pale blade tip (y=24)
    put(img, 2, 24, cr[0])
    put(img, 3, 24, cr[3])
    put(img, 4, 24, cr[3])
    put(img, 5, 24, cr[4])
    put(img, 6, 24, cr[2])
    put(img, 7, 24, cr[1])
    put(img, 8, 24, cr[0])
    # Pale blade-tip foot (y=25..29)
    for y in (25, 26):
        put(img, 2, y, cr[0])
        put(img, 3, y, cr[5])
        put(img, 4, y, cr[4])
        put(img, 5, y, cr[6] if y == 25 else cr[5])
        put(img, 6, y, cr[3])
        put(img, 7, y, cr[2])
        put(img, 8, y, cr[0])
    for y in (27, 28):
        put(img, 3, y, cr[0])
        put(img, 4, y, cr[5] if y == 27 else cr[4])
        put(img, 5, y, cr[4] if y == 27 else cr[3])
        put(img, 6, y, cr[2])
        put(img, 7, y, cr[0])
    hline(img, 4, 6, 29, cr[0])

    # 3. Right upright paddle blade (x=23..29, y=4..29)
    hline(img, 25, 28, 4, fw[0])
    put(img, 25, 5, fw[0])
    put(img, 26, 5, fw[4])
    put(img, 27, 5, fw[3])
    put(img, 28, 5, fw[0])
    for y in (6, 7):
        put(img, 25, y, fw[0])
        put(img, 26, y, fw[3])
        put(img, 27, y, fw[2])
        put(img, 28, y, fw[0])
    put(img, 24, 8, fw[0])
    put(img, 25, 8, fw[4])
    put(img, 26, 8, fw[3])
    put(img, 27, 8, fw[2])
    put(img, 28, 8, fw[1])
    put(img, 29, 8, fw[0])
    for y in range(9, 24):
        put(img, 23, y, fw[0])
        put(img, 24, y, fw[2] if y >= 18 else fw[1])
        put(img, 25, y, fw[3] if y >= 17 else fw[2])
        # Central raised paddle spine ridge at x=26
        put(img, 26, y, fw[4])
        put(img, 27, y, fw[2])
        put(img, 28, y, fw[1])
        put(img, 29, y, fw[0])
    put(img, 23, 24, cr[0])
    put(img, 24, 24, cr[2])
    put(img, 25, 24, cr[3])
    put(img, 26, 24, cr[3])
    put(img, 27, 24, cr[2])
    put(img, 28, 24, cr[1])
    put(img, 29, 24, cr[0])
    for y in (25, 26):
        put(img, 23, y, cr[0])
        put(img, 24, y, cr[3])
        put(img, 25, y, cr[4])
        put(img, 26, y, cr[5] if y == 25 else cr[4])
        put(img, 27, y, cr[2])
        put(img, 28, y, cr[1])
        put(img, 29, y, cr[0])
    for y in (27, 28):
        put(img, 24, y, cr[0])
        put(img, 25, y, cr[4] if y == 27 else cr[3])
        put(img, 26, y, cr[3] if y == 27 else cr[2])
        put(img, 27, y, cr[1])
        put(img, 28, y, cr[0])
    hline(img, 25, 27, 29, cr[0])

    # 4. Dark crossbar beneath the front edge (x=8..23, y=17..21) + external through-pegs
    hline(img, 8, 23, 17, dw[0])
    for x in range(8, 24):
        in_center_shadow = 11 <= x <= 20
        put(img, x, 18, dw[1] if in_center_shadow else (dw[4] if x < 16 else dw[3]))
        put(img, x, 19, dw[4] if x < 14 else (dw[3] if x < 20 else dw[2]))
        put(img, x, 20, dw[2] if x < 16 else dw[1])
        put(img, x, 21, dw[0])

    # Pegged tenon ends on outer faces of both paddle blades (upper tabletop pegs & lower crossbar pegs)
    for px, py in ((3, 11), (4, 19)):
        put(img, px, py, dw[4])
        put(img, px + 1, py, dw[2])
        put(img, px, py + 1, dw[2])
        put(img, px + 1, py + 1, dw[0])
    for px, py in ((27, 11), (26, 19)):
        put(img, px, py, dw[3])
        put(img, px + 1, py, dw[1])
        put(img, px, py + 1, dw[1])
        put(img, px + 1, py + 1, dw[0])

    # 5. Round pine tabletop (3/4 ellipse top plane y=3..14, x=6..25 + 3px front rim y=15..17)
    top_spans = {
        3: (11, 20),
        4: (9, 22),
        5: (8, 23),
        6: (7, 24),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (9, 22),
        14: (11, 20),
    }
    col_top = {}
    col_bot = {}
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            col_top[x] = min(col_top.get(x, 99), y)
            col_bot[x] = max(col_bot.get(x, -1), y)

    # Cast shadow under tabletop overhang onto blades
    for x in (6, 7, 8):
        put(img, x, col_bot[x] + 4, fw[1])
    for x in (23, 24, 25):
        put(img, x, col_bot[x] + 4, fw[1])

    # Draw front thickness apron of tabletop (3px deep below top plane)
    for x in range(6, 26):
        yb = col_bot[x]
        if x in (6, 25):
            vline(img, x, yb + 1, yb + 3, cd[0])
        else:
            c_hi = cd[4] if x < 12 else (cd[3] if x < 19 else cd[2])
            c_lo = cd[3] if x < 12 else (cd[2] if x < 19 else cd[1])
            put(img, x, yb + 1, c_hi)
            put(img, x, yb + 2, c_lo)
            put(img, x, yb + 3, cd[0])
            # Plank seam ticks continuing down the front edge
            if x in (11, 19):
                put(img, x, yb + 1, cd[2])
                put(img, x, yb + 2, cd[1])

    # Draw 3/4 top surface of pine tabletop
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            is_top_outline = (y == col_top[x]) or (x in (6, 25))
            is_front_bevel = (y == col_bot[x]) and (x not in (6, 25))
            if is_top_outline:
                put(img, x, y, cd[0])
            elif is_front_bevel:
                put(img, x, y, cd[6] if x < 17 else cd[5])
            else:
                # Top-left lighting across pine planks
                if x + y <= 21:
                    col = cd[6]
                elif x + y >= 31:
                    col = cd[4]
                else:
                    col = cd[5]
                # Top-left inner rim specular highlight
                if y == col_top[x] + 1 and x <= 17:
                    col = cr[5]
                put(img, x, y, col)

    # Pine plank seams & wood grain details on top plane
    hline(img, 8, 23, 7, cd[4])
    hline(img, 9, 14, 8, cr[5])
    hline(img, 8, 23, 10, cd[4])
    hline(img, 14, 19, 11, cd[6])
    # Subtle pine knot
    put(img, 18, 8, cd[3])
    put(img, 19, 8, cd[4])
    put(img, 12, 5, cd[5])

    return img


def build_racket_press() -> Image.Image:
    """48x16: Low cedar chest clamping a pair of oval webbed snowshoes beneath its lid."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    cha = PAL["cha"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    st = PAL["steel"]
    sw = PAL["straw"]
    cr = PAL["cream"]
    br = PAL["brick"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow under chest and soft floor shadows under projecting snowshoes
    hline(img, 13, 34, 14, asp[1])
    hline(img, 14, 33, 14, asp[0])
    hline(img, 14, 33, 15, asp[1])
    hline(img, 15, 32, 15, asp[0])

    hline(img, 3, 12, 14, asp[1])
    hline(img, 35, 43, 14, asp[1])

    # 2. Lower cedar chest base (x=14..33, y=10..14)
    for x in range(14, 34):
        if x in (14, 33):
            vline(img, x, 9, 14, cha[0])
        else:
            put(img, x, 10, cha[1] if x >= 24 else cha[2])
            put(img, x, 11, cha[4] if x < 24 else cha[3])
            put(img, x, 12, cha[3] if x < 24 else cha[2])
            if x in (15, 16, 31, 32):
                # Sturdy corner block feet
                put(img, x, 13, cha[3] if x < 20 else cha[2])
                put(img, x, 14, cha[0])
            else:
                put(img, x, 13, cha[0])
    # Cedar grain accent on front base
    hline(img, 19, 22, 11, cha[5])
    hline(img, 25, 28, 12, cha[1])

    # 3. Back snowshoe of the pair (rounded toe left x=3..13, y=2..8; narrow tail right x=34..45, y=3..7)
    back_toe = {
        2: (7, 13),
        3: (5, 13),
        4: (4, 13),
        5: (3, 13),
        6: (3, 13),
        7: (4, 13),
        8: (5, 13),
    }
    for y, (x1, x2) in back_toe.items():
        for x in range(x1, x2 + 1):
            if y in (2, 8) or x == x1 or (y in (3, 7) and x <= x1 + 1):
                if y == 3 and x >= 7:
                    put(img, x, y, cd[5])
                elif y == 7 and x >= 7:
                    put(img, x, y, cd[3])
                else:
                    put(img, x, y, cd[0])
            elif x == x1 + 1:
                put(img, x, y, cd[5])
            elif x == 11:
                put(img, x, y, cd[4])
            else:
                put(img, x, y, sw[4] if (x + y) % 2 == 0 else wd[1])

    # Back snowshoe right narrow tail
    hline(img, 34, 37, 3, cd[0])
    hline(img, 34, 37, 4, cd[5])
    hline(img, 38, 43, 4, cd[0])
    for x in range(34, 37):
        put(img, x, 5, sw[4] if (x + 5) % 2 == 0 else wd[1])
    put(img, 37, 5, cd[4])
    hline(img, 38, 44, 5, cd[4])
    put(img, 40, 5, br[1])  # rawhide tail lashing
    put(img, 45, 5, cd[0])
    hline(img, 34, 37, 6, cd[3])
    hline(img, 38, 44, 6, cd[0])
    hline(img, 34, 37, 7, cd[0])

    # 4. Front snowshoe of the pair (overlapping in 3/4 depth: rounded toe x=1..13, y=5..12; tail x=34..46, y=6..12)
    front_toe = {
        5: (5, 13),
        6: (3, 13),
        7: (2, 13),
        8: (1, 13),
        9: (1, 13),
        10: (2, 13),
        11: (3, 13),
        12: (5, 13),
    }
    for y, (x1, x2) in front_toe.items():
        for x in range(x1, x2 + 1):
            if y in (5, 12) or x == x1 or (y in (6, 11) and x <= x1 + 1):
                if y == 6 and x >= 5:
                    put(img, x, y, cd[6] if x <= 10 else cd[5])
                elif y == 11 and x >= 5:
                    put(img, x, y, cd[3] if x >= 9 else cd[4])
                else:
                    put(img, x, y, cd[0])
            elif x == x1 + 1 or (x == x1 + 2 and y in (7, 10)):
                put(img, x, y, cd[6] if y <= 8 else cd[4])
            elif x == 10:
                # Wooden toe mortise crossbar
                put(img, x, y, cd[4] if y <= 8 else cd[3])
            elif x in (12, 13) and y in (8, 9):
                # Leather harness binding strap peeking near chest
                put(img, x, y, br[4] if y == 8 else br[2])
            else:
                mesh_light = cr[5] if (x <= 6 and y <= 8) else cr[4]
                put(img, x, y, mesh_light if (x + y) % 2 == 0 else wd[0])

    # Front snowshoe right narrow tail
    hline(img, 34, 37, 6, cd[0])
    hline(img, 34, 37, 7, cd[5])
    hline(img, 38, 39, 7, cd[0])
    # y=8: heel crossbar + webbing + converging ash frame
    put(img, 34, 8, cd[4])
    for x in range(35, 38):
        put(img, x, 8, cr[4] if (x + 8) % 2 == 0 else wd[0])
    hline(img, 38, 39, 8, cd[5])
    hline(img, 40, 45, 8, cd[0])
    # y=9: webbing + upper narrow tail strip
    put(img, 34, 9, cd[3])
    for x in range(35, 38):
        put(img, x, 9, cr[4] if (x + 9) % 2 == 0 else wd[0])
    hline(img, 38, 39, 9, cd[4])
    hline(img, 40, 45, 9, cd[5])
    put(img, 41, 9, br[2])  # rawhide tail lashing
    put(img, 46, 9, cd[0])
    # y=10: lower converging rail + lower narrow tail strip
    hline(img, 34, 36, 10, cd[4])
    hline(img, 37, 39, 10, cd[3])
    hline(img, 40, 45, 10, cd[3])
    put(img, 41, 10, br[0])
    put(img, 46, 10, cd[0])
    # y=11..12: bottom outline of tail & heel curve
    hline(img, 34, 37, 11, cd[2])
    hline(img, 38, 45, 11, cd[0])
    hline(img, 34, 37, 12, cd[0])

    # 5. Clamped snowshoe frames/webbing visible inside the chest press seam (y=9, x=15..32)
    for x in range(15, 33):
        if x % 3 == 0:
            put(img, x, 9, cha[0])
        elif x % 2 == 0:
            put(img, x, 9, cd[4])
        else:
            put(img, x, 9, cr[3])

    # 6. Upper cedar chest lid (3/4 top plane y=1..6 + front lip y=7..8, x=14..33)
    hline(img, 14, 33, 1, cha[0])
    for y in range(2, 9):
        put(img, 14, y, cha[0])
        put(img, 33, y, cha[0])

    # 3/4 Top plane of chest lid (y=2..6, x=15..32)
    for y in range(2, 7):
        for x in range(15, 33):
            if y == 2:
                col = cha[7] if x < 22 else (cha[6] if x < 29 else cha[5])
            elif x == 15:
                col = cha[7] if y <= 4 else cha[6]
            elif x == 32:
                col = cha[4]
            elif y == 4:
                # Cedar lid plank seam
                col = cha[4] if x < 25 else cha[3]
            else:
                col = cha[6] if (y == 3 and x < 24) else cha[5]
            put(img, x, y, col)
    hline(img, 19, 25, 5, cha[6])

    # Front rim of lid (y=7..8)
    for x in range(15, 33):
        put(img, x, 7, cha[6] if x < 24 else cha[4])
        put(img, x, 8, cha[3] if x < 24 else cha[2])

    # 7. Steel clamping straps & front press latches (x=17..18 and x=29..30)
    for sx in (17, 29):
        for y in range(2, 7):
            put(img, sx, y, st[5] if y in (2, 5) else st[4])
            put(img, sx + 1, y, st[2])
        put(img, sx, 3, st[6])
        # Front clamping buckle spanning lid and base (y=7..11)
        put(img, sx, 7, st[5])
        put(img, sx + 1, 7, st[3])
        put(img, sx, 8, st[6])
        put(img, sx + 1, 8, st[2])
        put(img, sx, 9, st[4])
        put(img, sx + 1, 9, st[1])
        put(img, sx, 10, st[3])
        put(img, sx + 1, 10, st[1])
        put(img, sx, 11, st[0])
        put(img, sx + 1, 11, st[0])

    return img


def build_berry_pancake_board() -> Image.Image:
    """32x16: Paddle-shaped serving board flat beneath a short stack of golden oatcakes with dark berry filling."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = PAL["wood"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    rd = PAL["red"]
    br = PAL["brick"]
    rt = PAL["rooftile"]
    pk = PAL["pink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under paddle blade and handle
    hline(img, 3, 19, 15, asp[1])
    hline(img, 5, 18, 15, asp[0])
    hline(img, 21, 26, 13, asp[1])
    hline(img, 27, 29, 14, asp[1])

    # 2. Paddle-shaped serving board resting flat in 3/4 view (x=1..30, y=5..14)
    # Column map: x -> (y_top_outline, y_top_surface_bot)
    board_cols = {
        2: (7, 10),
        3: (6, 11),
        4: (5, 11),
        **{x: (5, 12) for x in range(5, 19)},
        19: (6, 11),
        20: (7, 10),
        **{x: (8, 10) for x in range(21, 27)},  # paddle handle neck
        27: (7, 11),                             # flared paddle grip
        28: (7, 11),
        29: (7, 11),
    }
    # Left & right end outlines
    vline(img, 1, 8, 11, wd[0])
    vline(img, 30, 8, 12, wd[0])

    for x, (yt, yb) in board_cols.items():
        # Top outline
        put(img, x, yt, wd[0])
        # 3/4 Top wood plane
        for y in range(yt + 1, yb + 1):
            if x <= 5 and y <= yt + 2:
                col = wd[6]
            elif x >= 22:
                col = wd[5] if y == yt + 1 else wd[4]
            elif x >= 17 and y >= 8:
                col = wd[3]
            else:
                col = wd[5]
            put(img, x, y, col)
        # Front vertical thickness edge & bottom outline
        edge_col = wd[3] if x < 8 else (wd[2] if x < 21 else wd[1])
        put(img, x, yb + 1, edge_col)
        put(img, x, yb + 2, wd[0])

    # Wood grain streaks on visible paddle blade & handle
    hline(img, 3, 5, 9, wd[4])
    hline(img, 22, 26, 9, wd[6])
    # Small hang-hole punched through flared paddle grip (x=28, y=9..10)
    put(img, 28, 9, wd[0])
    img.putpixel((28, 10), (0, 0, 0, 0))

    # Cast shadow of oatcake stack on the wooden board
    hline(img, 10, 18, 12, wd[2])
    hline(img, 18, 19, 10, wd[2])
    hline(img, 18, 19, 11, wd[2])

    # 3. Short stack of 3 golden oatcakes with dark berry filling between uneven front edges (x=5..18, y=1..12)
    # Base contact shadow / dark toasted bottom outline on board (y=12)
    hline(img, 7, 15, 12, yl[0])
    hline(img, 16, 17, 12, wd[1])

    # Bottom oatcake (#1) uneven front edge (y=10..11, x=5..18)
    put(img, 6, 11, yl[0])
    put(img, 7, 11, yl[4])
    put(img, 8, 11, og[4])
    put(img, 9, 11, yl[3])
    put(img, 10, 11, og[3])
    put(img, 11, 11, yl[3])
    put(img, 12, 11, og[3])
    put(img, 13, 11, yl[3])
    put(img, 14, 11, yl[2])
    put(img, 15, 11, og[2])
    put(img, 16, 11, yl[1])
    put(img, 17, 11, yl[0])

    # Dark berry filling layer 2 + uneven puffs of bottom oatcake (y=10)
    put(img, 5, 10, yl[0])
    put(img, 6, 10, yl[4])
    put(img, 7, 10, rd[0])
    put(img, 8, 10, rt[1])
    put(img, 9, 10, rd[1])
    put(img, 10, 10, br[0])
    put(img, 11, 10, yl[4])  # uneven upward puff of bottom oatcake edge
    put(img, 12, 10, og[4])
    put(img, 13, 10, rd[2])  # glossy berry highlight
    put(img, 14, 10, rt[1])
    put(img, 15, 10, rd[0])
    put(img, 16, 10, br[0])
    put(img, 17, 10, yl[2])
    put(img, 18, 10, yl[0])

    # Middle oatcake (#2) lower scallops + upper berry pockets of layer 2 (y=9)
    put(img, 5, 9, yl[0])
    put(img, 6, 9, og[4])
    put(img, 7, 9, og[3])
    put(img, 8, 9, yl[3])
    put(img, 9, 9, pk[2])   # plump berry highlight peeking between uneven edges
    put(img, 10, 9, rd[0])
    put(img, 11, 9, yl[3])
    put(img, 12, 9, og[3])
    put(img, 13, 9, rt[1])
    put(img, 14, 9, rd[0])
    put(img, 15, 9, og[2])
    put(img, 16, 9, yl[2])
    put(img, 17, 9, yl[1])
    put(img, 18, 9, yl[0])

    # Middle oatcake (#2) main uneven front edge + dark berry drip from layer 1 (y=8)
    put(img, 5, 8, yl[0])
    put(img, 6, 8, yl[5])
    put(img, 7, 8, yl[4])
    put(img, 8, 8, og[4])
    put(img, 9, 8, yl[4])
    put(img, 10, 8, yl[3])
    put(img, 11, 8, rd[0])  # juicy berry filling bulge dripping over middle cake
    put(img, 12, 8, rt[1])
    put(img, 13, 8, yl[4])
    put(img, 14, 8, og[3])
    put(img, 15, 8, yl[3])
    put(img, 16, 8, yl[2])
    put(img, 17, 8, og[2])
    put(img, 18, 8, yl[0])

    # Dark berry filling layer 1 (y=7, between top oatcake #3 and middle oatcake #2)
    put(img, 6, 7, rd[0])
    put(img, 7, 7, br[0])
    put(img, 8, 7, rt[1])
    put(img, 9, 7, rd[2])   # berry sheen
    put(img, 10, 7, rd[0])
    put(img, 11, 7, rd[1])
    put(img, 12, 7, br[0])
    put(img, 13, 7, rt[1])
    put(img, 14, 7, pk[2])  # plump berry highlight
    put(img, 15, 7, rd[1])
    put(img, 16, 7, rd[0])
    put(img, 17, 7, br[0])

    # Top oatcake (#3) uneven wavy front edge + berry filling glimpses (y=6)
    put(img, 6, 6, yl[0])
    put(img, 7, 6, yl[4])
    put(img, 8, 6, og[4])
    put(img, 9, 6, yl[4])
    put(img, 10, 6, rd[0])  # uneven notch revealing dark berry filling
    put(img, 11, 6, pk[2])
    put(img, 12, 6, rt[1])
    put(img, 13, 6, og[3])
    put(img, 14, 6, yl[3])
    put(img, 15, 6, og[3])
    put(img, 16, 6, rd[0])
    put(img, 17, 6, yl[0])

    # Top oatcake (#3) 3/4 top plane (y=1..5, x=6..17): toasted griddle center, oat flecks, pale golden rim
    hline(img, 9, 15, 1, yl[0])

    # y=2
    hline(img, 7, 8, 2, yl[0])
    put(img, 9, 2, yl[5])
    put(img, 10, 2, yl[5])
    put(img, 11, 2, yl[4])
    put(img, 12, 2, og[3])
    put(img, 13, 2, yl[3])
    put(img, 14, 2, og[3])
    put(img, 15, 2, yl[4])
    put(img, 16, 2, yl[0])

    # y=3
    put(img, 6, 3, yl[0])
    put(img, 7, 3, yl[5])
    put(img, 8, 3, og[3])
    put(img, 9, 3, cr[4])   # toasted oat fleck
    put(img, 10, 3, og[3])
    put(img, 11, 3, og[2])
    put(img, 12, 3, yl[4])  # oat fleck
    put(img, 13, 3, og[3])
    put(img, 14, 3, cr[4])  # oat fleck
    put(img, 15, 3, og[3])
    put(img, 16, 3, yl[3])
    put(img, 17, 3, yl[0])

    # y=4
    put(img, 6, 4, yl[0])
    put(img, 7, 4, yl[4])
    put(img, 8, 4, yl[4])
    put(img, 9, 4, og[3])
    put(img, 10, 4, yl[3])
    put(img, 11, 4, cr[4])  # oat fleck
    put(img, 12, 4, og[3])
    put(img, 13, 4, og[2])
    put(img, 14, 4, yl[3])
    put(img, 15, 4, yl[3])
    put(img, 16, 4, yl[2])
    put(img, 17, 4, yl[0])

    # y=5 (front rim bevel of top plane)
    put(img, 6, 5, yl[0])
    put(img, 7, 5, yl[5])
    put(img, 8, 5, yl[5])
    put(img, 9, 5, yl[4])
    put(img, 10, 5, yl[4])
    put(img, 11, 5, og[4])
    put(img, 12, 5, yl[4])
    put(img, 13, 5, yl[4])
    put(img, 14, 5, yl[3])
    put(img, 15, 5, yl[3])
    put(img, 16, 5, yl[2])
    put(img, 17, 5, yl[0])

    return img


def main() -> None:
    random.seed(1634)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-paddle-peg-table", (32, 32), build_paddle_peg_table()),
        ("fa-lodge-racket-press", (48, 16), build_racket_press()),
        ("fa-lodge-berry-pancake-board", (32, 16), build_berry_pancake_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()