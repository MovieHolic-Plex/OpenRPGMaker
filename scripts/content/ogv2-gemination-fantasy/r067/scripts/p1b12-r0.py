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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= y < img.height:
        xa = max(0, x0)
        xb = min(img.width - 1, x1)
        for x in range(xa, xb + 1):
            img.putpixel((x, y), color)


def box(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int] | None = None,
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            is_edge = x == x0 or x == x1 or y == y0 or y == y1
            if is_edge and outline is not None:
                px(img, x, y, outline)
            elif fill is not None:
                px(img, x, y, fill)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in palette"
                )


def draw_rope_braider_statue() -> Image.Image:
    """32x48 px: Seated sandstone monk bending over a thick carved rope in his lap,
    with a large coil spilling over one knee onto the square stone base."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["stone"]   # 7 shades: 0..6 (square stone base)
    ch = PAL["cha"]     # 8 shades: 0..7 (warm sandstone monk)
    rw = PAL["straw"]   # 6 shades: 0..5 (carved braided rope & coil)
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the square stone base
    hspan(img, 44, 4, 29, sh1)
    hspan(img, 45, 4, 29, sh1)
    hspan(img, 46, 6, 27, sh1)
    hspan(img, 44, 5, 28, sh0)
    hspan(img, 45, 5, 27, sh0)
    for sy in range(41, 45):
        px(img, 28, sy, sh0)
        px(img, 29, sy, sh1)

    # 2. Square stone base (3/4 top-down: top plane y=30..38, front plinth y=39..44)
    hspan(img, 30, 4, 26, st[0])
    for y in range(31, 44):
        px(img, 3, y, st[0])
        px(img, 27, y, st[0])
    hspan(img, 44, 4, 26, st[0])

    # Stone base top surface (y=31..37)
    for y in range(31, 38):
        for x in range(4, 27):
            if x <= 11:
                c = st[5]
            elif x <= 19:
                c = st[4]
            else:
                c = st[3]
            px(img, x, y, c)
    # Stone joints & cast shadow on base top
    hspan(img, 34, 4, 7, st[3])
    px(img, 7, 35, st[3])
    hspan(img, 32, 23, 26, st[2])
    box(img, 7, 32, 23, 36, fill=st[1])
    hspan(img, 36, 6, 15, st[2])

    # Top-front chiseled lip of square base (y=38)
    hspan(img, 38, 4, 13, st[6])
    hspan(img, 38, 14, 20, st[5])
    hspan(img, 38, 21, 26, st[4])

    # Front face of square stone plinth (y=39..43)
    hspan(img, 39, 4, 5, st[4])
    hspan(img, 39, 6, 24, st[2])
    hspan(img, 39, 25, 26, st[1])

    for y in range(40, 43):
        px(img, 4, y, st[5])
        px(img, 5, y, st[4])
        px(img, 6, y, st[2])  # carved inset border
        for x in range(7, 15):
            px(img, x, y, st[4])
        for x in range(15, 21):
            px(img, x, y, st[3])
        for x in range(21, 25):
            px(img, x, y, st[2])
        px(img, 25, y, st[2])
        px(img, 26, y, st[1])

    # Weathered stone crack detail on front plinth
    px(img, 10, 40, st[2])
    px(img, 10, 41, st[2])
    px(img, 11, 42, st[2])

    # Lower plinth moulding step (y=43)
    hspan(img, 43, 4, 12, st[5])
    hspan(img, 43, 13, 20, st[4])
    hspan(img, 43, 21, 26, st[2])

    # 3. Seated sandstone monk (cross-legged knees, hunched shoulders/back, arms, bowed head)
    # 3a. Cross-legged lower robes & knees (y=25..35)
    leg_spans = {
        25: (7, 23),
        26: (6, 24),
        27: (5, 25),
        28: (5, 25),
        29: (5, 25),
        30: (5, 25),
        31: (5, 25),
        32: (5, 25),
        33: (6, 24),
        34: (7, 22),
        35: (9, 18),
    }
    for y, (xa, xb) in leg_spans.items():
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == 35 or (y == 34 and (x <= 8 or x >= 19)) or (y == 33 and (x == 6 or x >= 23)):
                px(img, x, y, ch[0])
            elif x <= 11:
                if y <= 28:
                    c = ch[6]
                elif y <= 31:
                    c = ch[5] if x <= 9 else ch[4]
                else:
                    c = ch[3] if y == 32 else ch[2]
                px(img, x, y, c)
            elif x <= 17:
                # Recessed lap hollow & tucked robe hem
                c = ch[2] if y <= 31 else ch[3]
                px(img, x, y, c)
            else:
                # Viewer-right knee (shaded side, rope spills over it)
                if y <= 28:
                    c = ch[4] if x <= 21 else ch[3]
                elif y <= 31:
                    c = ch[3] if x <= 21 else ch[2]
                else:
                    c = ch[2] if x <= 20 else ch[1]
                px(img, x, y, c)

    # Left knee sandstone highlight & robe fold creases
    px(img, 7, 27, ch[7])
    px(img, 8, 27, ch[7])
    px(img, 6, 28, ch[6])
    draw.line([(8, 29), (12, 31)], fill=ch[3])
    draw.line([(8, 28), (12, 30)], fill=ch[6])
    # Tucked carved sandal/foot peeking under center robe fold
    hspan(img, 33, 12, 15, ch[5])
    hspan(img, 34, 12, 15, ch[3])
    px(img, 11, 33, ch[1])
    px(img, 16, 33, ch[1])

    # 3b. Hunched torso, wide monk robe shoulders & sleeves bending over lap (y=5..24)
    torso_spans = {
        5: (12, 18),
        6: (9, 21),
        7: (8, 22),
        8: (7, 23),
        9: (7, 23),
        10: (6, 24),
        11: (6, 24),
        12: (6, 24),
        13: (6, 24),
        14: (6, 24),
        15: (6, 24),
        16: (6, 24),
        17: (6, 24),
        18: (6, 24),
        19: (6, 24),
        20: (7, 23),
        21: (7, 23),
        22: (8, 22),
        23: (9, 21),
        24: (10, 20),
    }
    for y, (xa, xb) in torso_spans.items():
        for x in range(xa, xb + 1):
            is_border = (
                x == xa
                or x == xb
                or y == 5
                or (y == 6 and (x <= 11 or x >= 19))
                or (y == 7 and (x == 8 or x == 22))
                or (y == 10 and (x == 6 or x == 24))
            )
            if is_border:
                px(img, x, y, ch[0])
            else:
                # Top-left directional sandstone shading across hunched back & sleeves
                if x <= 10:
                    c = ch[6] if y <= 14 else ch[5]
                elif x <= 15:
                    c = ch[5] if y <= 13 else ch[4]
                elif x <= 19:
                    c = ch[4] if y <= 13 else ch[3]
                else:
                    c = ch[3] if (y <= 11 and x <= 21) else ch[2]
                px(img, x, y, c)

    # Top-left shoulder specular sandstone highlight
    for hx, hy in [(9, 7), (10, 7), (8, 8), (9, 8), (8, 9), (7, 11), (7, 12)]:
        px(img, hx, hy, ch[7])

    # Monk robe lapel / kasaya folds & deep chest hollow under bowed head
    box(img, 12, 16, 18, 21, fill=ch[2])
    draw.line([(9, 9), (12, 18)], fill=ch[3])
    draw.line([(10, 9), (13, 18)], fill=ch[6])
    draw.line([(21, 9), (18, 18)], fill=ch[1])

    # Left & right sleeves bending inward as forearms to braid the rope
    # Inner arm creases
    for y in range(14, 20):
        px(img, 11, y, ch[2])
        px(img, 19, y, ch[1])
    # Left forearm & sleeve cuff (x=7..11, y=19..23)
    hspan(img, 19, 7, 11, ch[6])
    hspan(img, 20, 7, 11, ch[5])
    hspan(img, 21, 8, 11, ch[4])
    hspan(img, 22, 8, 11, ch[3])
    hspan(img, 23, 8, 11, ch[0])
    for y in range(19, 23):
        px(img, 11, y, ch[2])
    # Right forearm & sleeve cuff (x=19..23, y=19..23)
    hspan(img, 19, 19, 23, ch[4])
    hspan(img, 20, 19, 23, ch[3])
    hspan(img, 21, 19, 22, ch[2])
    hspan(img, 22, 19, 22, ch[1])
    hspan(img, 23, 19, 22, ch[0])
    for y in range(19, 23):
        px(img, 19, y, ch[1])

    # Carved hands meeting at center of lap (y=20..23)
    box(img, 12, 20, 14, 22, fill=ch[5])
    px(img, 12, 20, ch[6])
    px(img, 13, 20, ch[6])
    box(img, 16, 20, 18, 22, fill=ch[4])
    px(img, 16, 20, ch[5])

    # 3c. Bowed bald sandstone monk head (forward of shoulders: x=11..19, y=7..17)
    hspan(img, 7, 13, 17, ch[0])  # collar crease separating bowed head from hunched back
    head_spans = {
        8: (12, 18),
        9: (11, 19),
        10: (11, 19),
        11: (11, 19),
        12: (11, 19),
        13: (11, 19),
        14: (11, 19),
        15: (12, 18),
        16: (13, 17),
    }
    for y, (xa, xb) in head_spans.items():
        for x in range(xa, xb + 1):
            if x == xa or x == xb or (y == 8 and (x == 12 or x == 18)):
                px(img, x, y, ch[0])
            else:
                # Spherical shading on bald cranium
                dist_tl = math.hypot(x - 13.3, y - 9.5)
                if dist_tl < 1.5:
                    c = ch[7]
                elif dist_tl < 3.2:
                    c = ch[6]
                elif dist_tl < 4.7:
                    c = ch[5]
                elif dist_tl < 6.0:
                    c = ch[4]
                else:
                    c = ch[3]
                px(img, x, y, c)
    hspan(img, 17, 14, 16, ch[0])
    hspan(img, 18, 13, 17, ch[1])  # head cast shadow onto upper chest

    # Carved ears on bowed head
    px(img, 10, 11, ch[5])
    px(img, 10, 12, ch[4])
    px(img, 9, 11, ch[0])
    px(img, 9, 12, ch[0])
    px(img, 10, 10, ch[0])
    px(img, 10, 13, ch[0])

    px(img, 20, 11, ch[3])
    px(img, 20, 12, ch[2])
    px(img, 21, 11, ch[0])
    px(img, 21, 12, ch[0])
    px(img, 20, 10, ch[0])
    px(img, 20, 13, ch[0])

    # Peaceful downcast facial features (y=14..16)
    px(img, 13, 14, ch[1])
    px(img, 14, 14, ch[1])
    px(img, 16, 14, ch[1])
    px(img, 17, 14, ch[1])
    px(img, 15, 14, ch[6])  # nose bridge
    px(img, 15, 15, ch[6])  # nose tip
    px(img, 15, 16, ch[2])  # mouth/chin shadow

    # 4. Thick carved braided rope in lap & large coil spilling over knee onto base
    # 4a. Working tail strands on left side of lap (x=8..13, y=22..25)
    box(img, 8, 22, 12, 25, fill=rw[3], outline=rw[0])
    px(img, 9, 23, rw[5])
    px(img, 10, 23, rw[4])
    px(img, 11, 22, rw[5])
    px(img, 11, 24, rw[4])

    # 4b. Thick braided rope across lap & draping down over right knee (x=13..24, y=21..32)
    rope_path = [
        (13, 22, 24),
        (14, 21, 24),
        (15, 21, 25),
        (16, 22, 25),
        (17, 22, 26),
        (18, 22, 26),
        (19, 23, 27),
        (20, 23, 29),
        (21, 24, 31),
        (22, 25, 32),
        (23, 26, 32),
        (24, 28, 32),
    ]
    for rx, ry0, ry1 in rope_path:
        px(img, rx, ry0, rw[0])
        px(img, rx, ry1, rw[0])
        for ry in range(ry0 + 1, ry1):
            twist = (rx + ry) % 3
            if twist == 0:
                c = rw[1]
            elif ry == ry0 + 1:
                c = rw[5]
            else:
                c = rw[4] if rx <= 20 else rw[3]
            px(img, rx, ry, c)
    # Left/right outlines along the vertical drop over the knee
    for ry in range(27, 32):
        px(img, 19, ry, rw[0])
    for ry in range(28, 32):
        px(img, 25, ry, rw[0])

    # Overlap upper fingers of monk's hands clasping the rope
    px(img, 13, 21, ch[6])
    px(img, 14, 21, ch[5])
    px(img, 14, 22, ch[4])
    px(img, 16, 21, ch[5])
    px(img, 17, 21, ch[4])
    px(img, 16, 22, ch[3])
    px(img, 15, 21, ch[0])

    # 4c. Large coiled rope pile resting on the square stone base (x=13..27, y=30..41)
    # Cast shadow of the rope coil onto the stone base front face
    hspan(img, 41, 15, 26, st[1])
    px(img, 27, 37, st[1])
    px(img, 27, 38, st[1])
    px(img, 27, 39, st[1])
    px(img, 27, 40, st[1])

    # Bottom wide outer coil ring (cx=20.0, cy=36.5, rx=6.8, ry=4.3)
    for y in range(32, 42):
        for x in range(13, 28):
            d = math.hypot((x - 20.0) / 6.8, (y - 36.5) / 4.3)
            if d <= 1.0:
                if d >= 0.83:
                    px(img, x, y, rw[0])
                else:
                    # Braided strand twists around outer coil
                    angle_step = int((math.atan2(y - 36.5, x - 20.0) + math.pi) * 4.5)
                    if angle_step % 3 == 0 and d > 0.55:
                        c = rw[1]
                    elif y <= 35 and x <= 20:
                        c = rw[5]
                    elif y <= 38:
                        c = rw[4] if x <= 22 else rw[3]
                    else:
                        c = rw[3] if x <= 19 else rw[2]
                    px(img, x, y, c)

    # Upper stacked second coil ring (cx=20.0, cy=34.2, rx=4.9, ry=3.3)
    for y in range(30, 39):
        for x in range(15, 26):
            d = math.hypot((x - 20.0) / 4.9, (y - 34.2) / 3.3)
            if 0.34 <= d <= 1.0:
                if d >= 0.80:
                    # Dark crease separating upper ring from lower ring
                    px(img, x, y, rw[0] if y >= 35 or y <= 31 else rw[1])
                else:
                    twist = (x + y) % 3
                    if twist == 0:
                        c = rw[1]
                    elif x <= 20 and y <= 34:
                        c = rw[5]
                    else:
                        c = rw[4] if x <= 22 else rw[3]
                    px(img, x, y, c)
            elif d < 0.34:
                # Deep shadowed center eye of the coil
                px(img, x, y, rw[0])

    # Crisp braid highlight accents & loose carved rope tip at front-left of coil
    for hx, hy in [(15, 35), (17, 38), (20, 38), (17, 32), (19, 32), (16, 34)]:
        px(img, hx, hy, rw[5])
    box(img, 11, 36, 13, 38, fill=rw[4], outline=rw[0])
    px(img, 12, 37, rw[5])
    px(img, 13, 37, rw[4])

    return img


def draw_crown_font() -> Image.Image:
    """32x32 px: Five blunt white marble crown points rise around a broad pool of
    blue water, with the nearest point dipping low above a short gold-banded foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wh = PAL["white"]   # 7 shades: 0..6 (white marble)
    bl = PAL["blue"]    # 6 shades: 0..5 (blue water pool)
    gd = PAL["yellow"]  # 6 shades: 0..5 (gold foot band)
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the pedestal foot
    hspan(img, 28, 8, 23, sh1)
    hspan(img, 29, 7, 24, sh1)
    hspan(img, 30, 10, 21, sh1)
    hspan(img, 29, 9, 22, sh0)
    hspan(img, 30, 12, 19, sh0)

    # 2. Short gold-banded white marble foot (y=21..29, x=9..22)
    # Upper marble neck under bowl (y=21..23)
    for y in range(21, 24):
        px(img, 11, y, wh[0])
        px(img, 20, y, wh[0])
        for x in range(12, 20):
            px(img, x, y, wh[2] if x <= 15 else wh[1])

    # Lower flared white marble foot base (y=26..29)
    hspan(img, 26, 10, 21, wh[0])
    for x in range(11, 21):
        px(img, x, 26, wh[5] if x <= 14 else (wh[4] if x <= 18 else wh[2]))
    for y in (27, 28):
        px(img, 9, y, wh[0])
        px(img, 22, y, wh[0])
        for x in range(10, 22):
            if y == 27:
                c = wh[6] if x <= 12 else (wh[5] if x <= 16 else (wh[3] if x <= 19 else wh[2]))
            else:
                c = wh[4] if x <= 14 else (wh[3] if x <= 17 else wh[1])
            px(img, x, y, c)
    px(img, 10, 28, wh[0])
    px(img, 21, 28, wh[0])
    hspan(img, 29, 11, 20, wh[0])

    # Curved gold band wrapping the short foot waist (y=23..26, x=10..21)
    for x in range(10, 22):
        dy = 1 if 13 <= x <= 18 else 0
        if x in (10, 21):
            px(img, x, 23, gd[0])
            px(img, x, 24, gd[0])
        else:
            px(img, x, 22 + dy, gd[1] if x <= 18 else gd[0])
            if x == 11:
                body = gd[3]
            elif x in (12, 13):
                body = gd[5]
            elif x in (14, 15):
                body = gd[4]
            elif x in (16, 17):
                body = gd[3]
            elif x in (18, 19):
                body = gd[2]
            else:
                body = gd[1]
            px(img, x, 23 + dy, body)
            px(img, x, 24 + dy, gd[4] if x in (12, 13) else (gd[1] if x >= 19 else body))
            px(img, x, 25 + dy, gd[0])

    # 3. Broad white marble crown basin exterior (y=7..22)
    bowl_spans = {
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (3, 28),
        17: (4, 27),
        18: (5, 26),
        19: (7, 24),
        20: (9, 22),
        21: (11, 20),
        22: (13, 18),
    }
    for y, (xa, xb) in bowl_spans.items():
        for x in range(xa, xb + 1):
            is_outer = (
                x == xa
                or x == xb
                or y == 22
                or (y == 21 and (x <= 12 or x >= 19))
                or (y == 20 and (x <= 10 or x >= 21))
                or (y == 19 and (x <= 8 or x >= 23))
                or (y == 18 and (x == 6 or x == 25))
            )
            if is_outer:
                px(img, x, y, wh[0])
            else:
                if x <= 7:
                    c = wh[6] if y <= 15 else wh[5]
                elif x <= 13:
                    c = wh[5] if y <= 18 else wh[4]
                elif x <= 18:
                    c = wh[4] if y <= 19 else wh[3]
                elif x <= 23:
                    c = wh[3] if y <= 18 else wh[2]
                elif x <= 26:
                    c = wh[2]
                else:
                    c = wh[1]
                px(img, x, y, c)

    # Back rim arch & back saddles connecting the 4 upper crown points
    hspan(img, 6, 13, 18, wh[0])
    hspan(img, 7, 13, 15, wh[5])
    hspan(img, 7, 16, 18, wh[4])
    hspan(img, 8, 12, 15, wh[3])
    hspan(img, 8, 16, 19, wh[2])

    # Saddles between back points and side points
    px(img, 6, 6, wh[0])
    px(img, 6, 7, wh[5])
    px(img, 25, 6, wh[0])
    px(img, 25, 7, wh[3])

    # Point 1: Back-Left blunt white marble crown point (x=7..12, y=2..8)
    hspan(img, 2, 8, 11, wh[0])
    for y in range(3, 8):
        if y <= 5:
            px(img, 7, y, wh[0])
        if y <= 5:
            px(img, 12, y, wh[0])
        for x in range(8, 12):
            if y == 3:
                c = wh[6]
            elif y == 4:
                c = wh[5] if x <= 10 else wh[4]
            else:
                c = wh[4] if x <= 9 else wh[3]
            px(img, x, y, c)
    px(img, 12, 6, wh[2])
    px(img, 12, 7, wh[2])

    # Point 2: Back-Right blunt white marble crown point (x=19..24, y=2..8)
    hspan(img, 2, 20, 23, wh[0])
    for y in range(3, 8):
        if y <= 5:
            px(img, 19, y, wh[0])
        if y <= 5:
            px(img, 24, y, wh[0])
        for x in range(20, 24):
            if y == 3:
                c = wh[5]
            elif y == 4:
                c = wh[4] if x <= 22 else wh[3]
            else:
                c = wh[3] if x <= 21 else wh[2]
            px(img, x, y, c)
    px(img, 19, 6, wh[4])
    px(img, 19, 7, wh[3])

    # Point 3: Side-Left blunt white marble crown point (x=2..6, y=4..9)
    hspan(img, 4, 3, 5, wh[0])
    for y in range(5, 9):
        px(img, 2, y, wh[0])
        if y == 5:
            px(img, 6, y, wh[0])
        for x in range(3, 6):
            if y in (5, 6):
                c = wh[6]
            else:
                c = wh[6] if x <= 4 else wh[3]
            px(img, x, y, c)
    px(img, 5, 8, wh[3])
    px(img, 5, 9, wh[3])

    # Point 4: Side-Right blunt white marble crown point (x=25..29, y=4..9)
    hspan(img, 4, 26, 28, wh[0])
    for y in range(5, 9):
        px(img, 29, y, wh[0])
        if y == 5:
            px(img, 25, y, wh[0])
        for x in range(26, 29):
            if y == 5:
                c = wh[5]
            elif y == 6:
                c = wh[4]
            else:
                c = wh[4] if x == 26 else (wh[2] if x == 27 else wh[1])
            px(img, x, y, c)
    px(img, 26, 8, wh[4])
    px(img, 26, 9, wh[4])

    # 4. Broad pool of blue water (y=8..15, x=5..26)
    water_spans = {
        8: (9, 22),
        9: (7, 24),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (6, 25),
        15: (8, 23),
    }
    for y, (xa, xb) in water_spans.items():
        for x in range(xa, xb + 1):
            if y == 8:
                c = bl[0] if (x <= 10 or x >= 20) else bl[1]
            elif y == 9:
                c = bl[1] if (x <= 8 or x >= 22) else bl[2]
            elif x <= xa + 1 or x >= xb - 1:
                c = bl[2]
            else:
                dist = math.hypot((x - 13.5) / 6.5, (y - 12.0) / 2.6)
                c = bl[4] if dist < 0.85 else bl[3]
            px(img, x, y, c)

    # Crisp surface water ripples & highlights
    for wx, wy in [
        (10, 10), (11, 10), (12, 10), (13, 10),
        (17, 11), (18, 11), (19, 11),
        (8, 12), (9, 12),
        (10, 14), (11, 14),
        (20, 13), (21, 13),
    ]:
        px(img, wx, wy, bl[5])

    # Front rim marble bevel lips flanking the nearest crown point (y=15..16)
    px(img, 6, 15, wh[6])
    px(img, 7, 15, wh[6])
    hspan(img, 16, 8, 12, wh[6])
    hspan(img, 16, 19, 23, wh[4])
    px(img, 24, 15, wh[4])
    px(img, 25, 15, wh[3])

    # 5. Point 5: Nearest front-center blunt crown point dipping low above the foot (x=13..18, y=12..21)
    # Dark marble outline against the blue water pool behind it so all 5 points read clearly
    hspan(img, 12, 14, 17, wh[0])
    for y in (13, 14, 15):
        px(img, 13, y, wh[0])
        px(img, 18, y, wh[0])
    # Blunt flat top facet of the dipped front crown point (y=13..14)
    hspan(img, 13, 14, 15, wh[6])
    hspan(img, 13, 16, 17, wh[5])
    hspan(img, 14, 14, 15, wh[6])
    hspan(img, 14, 16, 17, wh[5])
    # Sculpted vertical front facet descending from the dipped blunt tip toward the foot
    for y in range(15, 21):
        px(img, 14, y, wh[5])
        px(img, 15, y, wh[5] if y <= 18 else wh[4])
        px(img, 16, y, wh[4] if y <= 18 else wh[3])
        px(img, 17, y, wh[3] if y <= 18 else wh[2])

    return img


def draw_temple_lantern_litter() -> Image.Image:
    """48x32 px: A squat amber glass lantern sits in a red lacquer carrying frame
    on four feet, with two stout poles projecting past the front and back."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    wd = PAL["wood"]    # 7 shades: 0..6 (stout wooden carrying poles)
    rd = PAL["red"]     # 6 shades: 0..5 (red lacquer carrying frame & four feet)
    gd = PAL["yellow"]  # 6 shades: 0..5 (gold pole ferrules, rivets, finial)
    kr = PAL["kuro"]    # 8 shades: 0..7 (dark bronze pagoda lantern roof & base)
    am = PAL["orange"]  # 6 shades: 0..5 (squat amber glass lantern)
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    def draw_stout_pole(y0: int) -> None:
        # Timber beam x=4..43, height 5px (y0..y0+4: top plane + front face)
        hspan(img, y0, 2, 45, wd[0])
        hspan(img, y0 + 4, 2, 45, wd[0])
        for x in range(4, 44):
            # Top plane of stout pole
            top_c = wd[6] if x <= 16 else (wd[5] if x <= 34 else wd[4])
            mid_c = wd[5] if x <= 15 else (wd[4] if x <= 33 else wd[3])
            bot_c = wd[3] if x <= 20 else wd[2]
            # Subtle wood grain ticks
            if x in (8, 9, 25, 38):
                top_c = wd[5] if x <= 16 else wd[4]
            if x in (6, 22, 39, 40):
                bot_c = wd[2] if x <= 20 else wd[1]
            px(img, x, y0 + 1, top_c)
            px(img, x, y0 + 2, mid_c)
            px(img, x, y0 + 3, bot_c)

        # Left gold end-ferrule (x=1..3)
        for y in range(y0 + 1, y0 + 4):
            px(img, 1, y, gd[0])
        px(img, 2, y0, gd[0])
        px(img, 3, y0, gd[0])
        px(img, 2, y0 + 4, gd[0])
        px(img, 3, y0 + 4, gd[0])
        px(img, 2, y0 + 1, gd[5])
        px(img, 3, y0 + 1, gd[4])
        px(img, 2, y0 + 2, gd[4])
        px(img, 3, y0 + 2, gd[3])
        px(img, 2, y0 + 3, gd[2])
        px(img, 3, y0 + 3, gd[1])

        # Right gold end-ferrule (x=44..46)
        for y in range(y0 + 1, y0 + 4):
            px(img, 46, y, gd[0])
        px(img, 44, y0, gd[0])
        px(img, 45, y0, gd[0])
        px(img, 44, y0 + 4, gd[0])
        px(img, 45, y0 + 4, gd[0])
        px(img, 44, y0 + 1, gd[4])
        px(img, 45, y0 + 1, gd[3])
        px(img, 44, y0 + 2, gd[3])
        px(img, 45, y0 + 2, gd[2])
        px(img, 44, y0 + 3, gd[2])
        px(img, 45, y0 + 3, gd[1])

    # 1. Opaque contact shadow under carriage, four feet, and overhanging poles
    hspan(img, 29, 4, 43, sh1)
    hspan(img, 27, 16, 31, sh1)
    hspan(img, 27, 18, 21, sh0)
    hspan(img, 27, 26, 29, sh0)
    hspan(img, 28, 12, 35, sh1)
    hspan(img, 28, 13, 34, sh0)
    hspan(img, 29, 12, 17, sh0)
    hspan(img, 29, 30, 35, sh0)
    hspan(img, 30, 12, 17, sh1)
    hspan(img, 30, 30, 35, sh1)

    # 2. Far stout carrying pole (y=11..15, x=1..46)
    draw_stout_pole(11)

    # 3. Recessed back pair of red lacquer feet (visible beneath frame arch, separated from front feet)
    # Back-left foot (x=18..21, y=24..27)
    box(img, 18, 24, 21, 27, fill=rd[1], outline=rd[0])
    for y in range(24, 27):
        px(img, 19, y, rd[2])
        px(img, 20, y, rd[1])
    # Back-right foot (x=26..29, y=24..27)
    box(img, 26, 24, 29, 27, fill=rd[1], outline=rd[0])
    for y in range(24, 27):
        px(img, 27, y, rd[2])
        px(img, 28, y, rd[1])

    # 4. Red lacquer carrying frame back rail, side rails & top platform deck (x=13..34, y=9..18)
    # Back gallery rail (y=10..12) & corner posts (y=9..13)
    hspan(img, 10, 16, 31, rd[0])
    hspan(img, 11, 16, 23, rd[4])
    hspan(img, 11, 24, 31, rd[3])
    hspan(img, 12, 16, 31, rd[2])

    box(img, 13, 9, 15, 13, fill=rd[4], outline=rd[0])
    px(img, 14, 10, gd[5])
    px(img, 14, 11, rd[5])

    box(img, 32, 9, 34, 13, fill=rd[2], outline=rd[0])
    px(img, 33, 10, gd[3])
    px(img, 33, 11, rd[3])

    # Frame top deck & side gallery rails (y=12..18, x=13..34)
    for y in range(12, 19):
        px(img, 13, y, rd[0])
        px(img, 34, y, rd[0])
        # Left lacquer rail top
        px(img, 14, y, rd[5])
        px(img, 15, y, rd[4])
        # Right lacquer rail top
        px(img, 32, y, rd[3])
        px(img, 33, y, rd[2])
        # Interior red lacquer deck (warmed by amber lantern glow)
        if y >= 13:
            for x in range(16, 32):
                c = rd[4] if (17 <= x <= 30 and y >= 16) else (rd[3] if x <= 22 else rd[2])
                px(img, x, y, c)

    # 5. Squat amber glass lantern centered in the red lacquer frame (x=15..32, y=1..17)
    # 5a. Dark bronze base collar sitting in the frame deck (x=17..30, y=16..17)
    px(img, 17, 16, kr[0])
    px(img, 30, 16, kr[0])
    hspan(img, 16, 18, 23, kr[3])
    hspan(img, 16, 24, 29, kr[2])
    hspan(img, 17, 17, 30, kr[0])

    # 5b. Squat amber glass chamber (14px wide x 8px high: x=17..30, y=8..15)
    for y in range(8, 16):
        px(img, 17, y, am[0])
        px(img, 30, y, am[0])
        for x in range(18, 30):
            if x in (21, 26):
                # Vertical lantern mullions framing 3 glass panes
                c = am[0] if y in (9, 15) else am[1]
            elif y == 9:
                # Subtle eave shadow along top of glass
                c = am[3] if x <= 25 else am[2]
            elif y == 15:
                c = am[3] if 22 <= x <= 25 else am[2]
            elif x <= 20:
                # Left pane
                c = am[5] if x == 20 and 11 <= y <= 13 else (am[4] if y <= 13 else am[3])
            elif x <= 25:
                # Wide glowing center pane
                if x in (23, 24) and y in (11, 12):
                    c = gd[5]
                elif 22 <= x <= 25 and 10 <= y <= 13:
                    c = am[5]
                else:
                    c = am[4]
            else:
                # Right pane
                c = am[4] if x == 27 and y <= 13 else (am[3] if x == 28 else am[2])
            px(img, x, y, c)

    # Top-left glass reflection glint
    px(img, 18, 9, am[5])
    px(img, 19, 9, am[5])
    px(img, 18, 10, am[5])

    # 5c. Squat dark-bronze pagoda lantern roof (18px wide, visible top plane y=3..8)
    hspan(img, 3, 20, 27, kr[0])
    roof_rows = {
        4: (18, 29),
        5: (17, 30),
        6: (15, 32),
        7: (15, 32),
    }
    for y, (xa, xb) in roof_rows.items():
        px(img, xa, y, kr[0])
        px(img, xb, y, kr[0])
        if y == 6:
            px(img, 16, y, kr[0])
            px(img, 31, y, kr[0])
        for x in range(xa + (2 if y == 6 else 1), xb - (1 if y == 6 else 0)):
            if y == 7:
                c = kr[6] if x <= 21 else (kr[5] if x <= 25 else (kr[3] if x <= 28 else kr[2]))
            elif x <= 20:
                c = kr[6] if y == 5 else kr[5]
            elif x <= 23:
                c = kr[5] if y <= 5 else kr[4]
            elif x <= 27:
                c = kr[3]
            else:
                c = kr[2]
            px(img, x, y, c)
    hspan(img, 8, 15, 32, kr[0])
    hspan(img, 8, 16, 22, kr[1])

    # Gold finial knob on top of lantern cap (x=22..25, y=1..3)
    hspan(img, 1, 23, 24, gd[0])
    for y in (2, 3):
        px(img, 22, y, gd[0])
        px(img, 25, y, gd[0])
    px(img, 23, 2, gd[5])
    px(img, 24, 2, gd[3])
    px(img, 23, 3, gd[4])
    px(img, 24, 3, gd[2])

    # 6. Near stout carrying pole (y=18..22, x=1..46) — leaves 2px clear gap y=16..17 from far pole
    draw_stout_pole(18)

    # 7. Front red-lacquer corner posts, pole brackets, under-frame arch & front two feet
    # Under-frame red lacquer arch beam between front feet (y=23..24, x=17..30)
    hspan(img, 23, 17, 23, rd[3])
    hspan(img, 23, 24, 30, rd[2])
    hspan(img, 24, 17, 30, rd[0])

    # Front-left corner post, pole strap & front-left foot (x=13..16, y=16..29)
    box(img, 13, 16, 16, 29, fill=rd[3], outline=rd[0])
    px(img, 14, 17, gd[5])
    px(img, 15, 17, rd[5])
    for y in range(18, 28):
        px(img, 14, y, rd[5] if y <= 23 else rd[4])
        px(img, 15, y, rd[4] if y <= 21 else rd[3])
    # Gold bracket rivet & gold foot cuff
    px(img, 14, 20, gd[5])
    px(img, 15, 20, gd[3])
    px(img, 14, 28, gd[4])
    px(img, 15, 28, gd[2])

    # Front-right corner post, pole strap & front-right foot (x=31..34, y=16..29)
    box(img, 31, 16, 34, 29, fill=rd[2], outline=rd[0])
    px(img, 32, 17, gd[3])
    px(img, 33, 17, rd[3])
    for y in range(18, 28):
        px(img, 32, y, rd[3])
        px(img, 33, y, rd[2] if y <= 21 else rd[1])
    # Gold bracket rivet & gold foot cuff
    px(img, 32, 20, gd[4])
    px(img, 33, 20, gd[2])
    px(img, 32, 28, gd[3])
    px(img, 33, 28, gd[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rope-braider-statue", (32, 48), draw_rope_braider_statue()),
        ("fa-crown-font", (32, 32), draw_crown_font()),
        ("fa-temple-lantern-litter", (48, 32), draw_temple_lantern_litter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()