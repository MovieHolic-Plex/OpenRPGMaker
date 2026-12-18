import os
import random
import sys
from PIL import Image

random.seed(42)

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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for shades in RAMPS.values()
    for c in shades
}


def C(ramp, idx):
    return RAMPS[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def validate_image(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_music_box():
    """fa-elven-leaflet-music-box: 32x32 open square wooden music box."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow
    hline(img, 4, 28, 29, C("pavement", 1))
    hline(img, 5, 24, 29, C("pavement", 0))
    hline(img, 6, 22, 30, C("pavement", 1))
    hline(img, 8, 19, 30, C("pavement", 0))

    # 2. Squat corner wooden bracket feet (cabinet style, not creature legs)
    rect(img, 4, 28, 7, 29, C("wood", 0))
    px(img, 5, 28, C("wood", 5))
    px(img, 6, 28, C("wood", 4))

    rect(img, 20, 28, 23, 29, C("wood", 0))
    px(img, 21, 28, C("wood", 3))
    px(img, 22, 28, C("wood", 2))

    # 3. Square wooden box lower body (x=4..23, y=13..27)
    rect(img, 4, 13, 23, 27, C("wood", 0))

    # Front face of wooden box (y=21..26)
    vline(img, 5, 21, 26, C("wood", 5))
    vline(img, 22, 21, 26, C("wood", 2))
    hline(img, 5, 12, 21, C("wood", 3))
    hline(img, 13, 22, 21, C("wood", 2))
    hline(img, 5, 13, 26, C("wood", 4))
    hline(img, 14, 22, 26, C("wood", 3))

    # Recessed carved front panel (x=6..21, y=22..25)
    hline(img, 6, 21, 22, C("wood", 2))
    rect(img, 6, 23, 13, 25, C("wood", 4))
    rect(img, 14, 23, 21, 25, C("wood", 3))
    hline(img, 7, 11, 25, C("wood", 5))
    hline(img, 16, 20, 24, C("wood", 2))
    px(img, 8, 23, C("wood", 5))

    # Subtle elven leaflet inlay on front wooden panel
    px(img, 8, 24, C("moss", 4))
    px(img, 9, 24, C("moss", 3))
    px(img, 10, 23, C("moss", 4))
    px(img, 17, 23, C("moss", 3))
    px(img, 18, 24, C("moss", 2))
    px(img, 19, 24, C("moss", 3))

    # Front brass keyhole escutcheon
    rect(img, 13, 21, 14, 24, C("yellow", 2))
    px(img, 13, 21, C("yellow", 5))
    px(img, 14, 21, C("yellow", 4))
    px(img, 13, 22, C("yellow", 4))
    px(img, 14, 22, C("wood", 0))
    px(img, 13, 23, C("yellow", 3))
    px(img, 14, 23, C("yellow", 1))
    hline(img, 13, 14, 24, C("yellow", 0))

    # 4. 3/4 Top plane of open box rim & interior mechanism (y=13..20)
    hline(img, 5, 13, 13, C("wood", 5))
    hline(img, 14, 22, 13, C("wood", 4))
    vline(img, 5, 13, 20, C("wood", 6))
    vline(img, 22, 13, 20, C("wood", 4))
    hline(img, 5, 12, 20, C("wood", 6))
    hline(img, 15, 22, 20, C("wood", 5))
    px(img, 13, 20, C("yellow", 5))
    px(img, 14, 20, C("yellow", 3))

    # Darkwood interior cavity (x=6..21, y=14..19)
    rect(img, 6, 14, 21, 19, C("darkwood", 1))
    hline(img, 6, 21, 14, C("darkwood", 0))
    vline(img, 6, 14, 19, C("darkwood", 0))
    vline(img, 21, 14, 19, C("darkwood", 2))

    # Left brass bearing & steel axle
    px(img, 7, 15, C("yellow", 4))
    px(img, 7, 16, C("yellow", 2))
    px(img, 8, 15, C("steel", 5))

    # Toothed brass cylinder inside cavity (x=9..17, y=14..16)
    hline(img, 9, 17, 14, C("yellow", 4))
    hline(img, 10, 14, 14, C("yellow", 5))
    hline(img, 9, 17, 15, C("yellow", 3))
    # Cylinder pins
    px(img, 10, 15, C("yellow", 5))
    px(img, 11, 15, C("yellow", 1))
    px(img, 12, 15, C("yellow", 5))
    px(img, 14, 15, C("yellow", 5))
    px(img, 15, 15, C("yellow", 1))
    px(img, 16, 15, C("yellow", 5))
    hline(img, 9, 17, 16, C("yellow", 1))
    px(img, 11, 16, C("yellow", 3))
    px(img, 13, 16, C("yellow", 4))
    px(img, 15, 16, C("yellow", 3))

    # Brass comb clearly separated alongside cylinder (x=9..17, y=17..19)
    hline(img, 9, 17, 17, C("darkwood", 0))
    hline(img, 9, 17, 18, C("darkwood", 0))
    for cx, tip_s, mid_s in [(9, 5, 4), (11, 5, 4), (13, 5, 4), (15, 4, 3), (17, 4, 3)]:
        px(img, cx, 17, C("yellow", tip_s))
        px(img, cx, 18, C("yellow", mid_s))
    hline(img, 9, 17, 19, C("yellow", 3))
    hline(img, 10, 14, 19, C("yellow", 4))
    px(img, 9, 19, C("steel", 5))
    px(img, 17, 19, C("steel", 4))

    # Right winding gear assembly
    px(img, 18, 15, C("steel", 4))
    rect(img, 19, 15, 20, 17, C("yellow", 2))
    px(img, 19, 15, C("yellow", 5))
    px(img, 20, 16, C("yellow", 4))
    px(img, 19, 17, C("yellow", 1))

    # 5. Open square wooden lid standing upright at back (x=4..23, y=2..12)
    rect(img, 5, 3, 22, 12, C("wood", 4))
    hline(img, 5, 22, 2, C("wood", 0))
    vline(img, 4, 3, 12, C("wood", 0))
    vline(img, 23, 3, 12, C("wood", 0))

    # Visible 3/4 top edge thickness of open lid
    hline(img, 5, 14, 3, C("wood", 6))
    hline(img, 15, 22, 3, C("wood", 5))

    # Lid inner wooden frame
    hline(img, 5, 22, 4, C("wood", 4))
    px(img, 13, 4, C("yellow", 5))
    px(img, 14, 4, C("yellow", 3))
    vline(img, 5, 4, 12, C("wood", 5))
    vline(img, 22, 4, 12, C("wood", 3))
    hline(img, 5, 22, 12, C("wood", 2))

    # Brass hinges joining lid and lower box
    px(img, 7, 12, C("yellow", 5))
    px(img, 8, 12, C("yellow", 3))
    px(img, 7, 13, C("yellow", 4))
    px(img, 8, 13, C("yellow", 2))

    px(img, 19, 12, C("yellow", 4))
    px(img, 20, 12, C("yellow", 2))
    px(img, 19, 13, C("yellow", 3))
    px(img, 20, 13, C("yellow", 1))

    # Recessed inner lid panel (x=6..21, y=5..11)
    rect(img, 6, 5, 21, 11, C("darkwood", 2))
    hline(img, 6, 21, 5, C("darkwood", 1))
    vline(img, 6, 5, 11, C("darkwood", 1))
    px(img, 7, 6, C("wood", 4))
    px(img, 20, 6, C("wood", 3))

    # White lily relief carving inside lid
    px(img, 13, 5, C("white", 6))
    px(img, 14, 5, C("white", 5))
    vline(img, 13, 6, 9, C("white", 6))
    vline(img, 14, 6, 9, C("white", 4))

    # Left lily petal
    px(img, 9, 6, C("white", 6))
    px(img, 10, 6, C("white", 5))
    px(img, 10, 7, C("white", 6))
    px(img, 11, 7, C("white", 5))
    px(img, 10, 8, C("white", 4))
    px(img, 11, 8, C("white", 6))
    px(img, 12, 8, C("white", 5))
    px(img, 11, 9, C("white", 3))
    px(img, 12, 9, C("white", 4))

    # Right lily petal
    px(img, 17, 6, C("white", 5))
    px(img, 18, 6, C("white", 4))
    px(img, 16, 7, C("white", 5))
    px(img, 17, 7, C("white", 3))
    px(img, 15, 8, C("white", 4))
    px(img, 16, 8, C("white", 4))
    px(img, 17, 8, C("white", 2))
    px(img, 15, 9, C("white", 3))
    px(img, 16, 9, C("white", 2))

    # Lily golden stamen & green leaflet base
    px(img, 14, 7, C("yellow", 5))
    px(img, 13, 8, C("yellow", 4))
    px(img, 13, 10, C("white", 4))
    px(img, 14, 10, C("white", 3))
    px(img, 10, 10, C("moss", 4))
    px(img, 11, 10, C("moss", 3))
    px(img, 12, 10, C("foliage", 3))
    px(img, 15, 10, C("foliage", 3))
    px(img, 16, 10, C("moss", 3))
    px(img, 17, 10, C("moss", 2))
    px(img, 13, 11, C("moss", 4))
    px(img, 14, 11, C("moss", 3))

    # 6. Winding key projecting from right side wall (x=23..29, y=17..25)
    px(img, 23, 20, C("yellow", 2))
    px(img, 23, 21, C("yellow", 5))
    px(img, 23, 22, C("yellow", 1))

    # Upper bow loop
    hline(img, 26, 28, 17, C("yellow", 0))
    px(img, 25, 18, C("yellow", 0))
    px(img, 26, 18, C("yellow", 5))
    px(img, 27, 18, C("yellow", 4))
    px(img, 28, 18, C("yellow", 3))
    px(img, 29, 18, C("yellow", 0))
    px(img, 25, 19, C("yellow", 0))
    px(img, 26, 19, C("yellow", 4))
    px(img, 27, 19, C("yellow", 0))
    px(img, 28, 19, C("yellow", 3))
    px(img, 29, 19, C("yellow", 0))
    px(img, 24, 20, C("yellow", 0))
    px(img, 25, 20, C("yellow", 0))
    px(img, 26, 20, C("yellow", 4))
    px(img, 27, 20, C("yellow", 3))
    px(img, 28, 20, C("yellow", 2))
    px(img, 29, 20, C("yellow", 0))

    # Key stem
    px(img, 24, 21, C("yellow", 5))
    px(img, 25, 21, C("yellow", 4))
    px(img, 26, 21, C("yellow", 4))
    px(img, 27, 21, C("yellow", 3))
    px(img, 28, 21, C("yellow", 0))

    # Lower bow loop
    px(img, 24, 22, C("yellow", 0))
    px(img, 25, 22, C("yellow", 0))
    px(img, 26, 22, C("yellow", 4))
    px(img, 27, 22, C("yellow", 3))
    px(img, 28, 22, C("yellow", 2))
    px(img, 29, 22, C("yellow", 0))
    px(img, 25, 23, C("yellow", 0))
    px(img, 26, 23, C("yellow", 3))
    px(img, 27, 23, C("yellow", 0))
    px(img, 28, 23, C("yellow", 2))
    px(img, 29, 23, C("yellow", 0))
    px(img, 25, 24, C("yellow", 0))
    px(img, 26, 24, C("yellow", 3))
    px(img, 27, 24, C("yellow", 2))
    px(img, 28, 24, C("yellow", 1))
    px(img, 29, 24, C("yellow", 0))
    hline(img, 26, 28, 25, C("yellow", 0))

    return img


def draw_petal_bath_screen():
    """fa-elven-petal-bath-screen: 48x32 wooden standing screen with pale pink petal robe."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow
    rect(img, 3, 28, 10, 30, C("pavement", 1))
    rect(img, 4, 28, 9, 29, C("pavement", 0))
    img.putpixel((3, 28), (0, 0, 0, 0))
    img.putpixel((3, 30), (0, 0, 0, 0))
    img.putpixel((10, 30), (0, 0, 0, 0))

    rect(img, 37, 28, 44, 30, C("pavement", 1))
    rect(img, 38, 28, 43, 29, C("pavement", 0))
    img.putpixel((44, 28), (0, 0, 0, 0))
    img.putpixel((37, 30), (0, 0, 0, 0))
    img.putpixel((44, 30), (0, 0, 0, 0))

    hline(img, 14, 33, 28, C("pavement", 1))
    hline(img, 17, 30, 28, C("pavement", 0))
    hline(img, 16, 31, 29, C("pavement", 1))

    # 2. Warm light-cedar wooden bath screen frame
    # Lower horizontal crossbar (y=23..26) showing 3/4 top plane
    hline(img, 7, 40, 23, C("cedar", 0))
    hline(img, 7, 40, 24, C("cedar", 5))
    hline(img, 7, 40, 25, C("cedar", 3))
    hline(img, 7, 40, 26, C("cedar", 0))

    # Side screen vertical mullions visible below sleeves
    vline(img, 10, 15, 23, C("cedar", 0))
    vline(img, 11, 15, 23, C("cedar", 5))
    vline(img, 12, 15, 23, C("cedar", 3))
    vline(img, 13, 15, 23, C("cedar", 0))

    vline(img, 34, 15, 23, C("cedar", 0))
    vline(img, 35, 15, 23, C("cedar", 4))
    vline(img, 36, 15, 23, C("cedar", 2))
    vline(img, 37, 15, 23, C("cedar", 0))

    # Middle horizontal screen bar (y=17..20) showing 3/4 top plane
    hline(img, 7, 40, 17, C("cedar", 0))
    hline(img, 7, 40, 18, C("cedar", 5))
    hline(img, 7, 40, 19, C("cedar", 3))
    hline(img, 7, 40, 20, C("cedar", 0))

    # Left & right main vertical frame posts
    vline(img, 5, 3, 25, C("cedar", 0))
    vline(img, 6, 3, 25, C("cedar", 5))
    vline(img, 7, 3, 25, C("cedar", 3))
    vline(img, 8, 7, 17, C("cedar", 0))
    vline(img, 8, 20, 23, C("cedar", 0))
    hline(img, 6, 7, 2, C("cedar", 0))
    px(img, 6, 3, C("cedar", 6))
    px(img, 7, 3, C("cedar", 5))
    px(img, 8, 3, C("cedar", 0))

    vline(img, 39, 7, 17, C("cedar", 0))
    vline(img, 39, 20, 23, C("cedar", 0))
    vline(img, 40, 3, 25, C("cedar", 4))
    vline(img, 41, 3, 25, C("cedar", 2))
    vline(img, 42, 3, 25, C("cedar", 0))
    hline(img, 40, 41, 2, C("cedar", 0))
    px(img, 39, 3, C("cedar", 0))
    px(img, 40, 3, C("cedar", 5))
    px(img, 41, 3, C("cedar", 4))

    # 3/4 depth wooden trestle feet (projecting back-to-front y=22..29)
    hline(img, 6, 7, 22, C("cedar", 0))
    px(img, 5, 23, C("cedar", 0))
    px(img, 6, 23, C("cedar", 5))
    px(img, 7, 23, C("cedar", 4))
    px(img, 8, 23, C("cedar", 0))
    rect(img, 4, 25, 8, 29, C("cedar", 0))
    rect(img, 5, 25, 6, 27, C("cedar", 6))
    vline(img, 7, 25, 27, C("cedar", 5))
    px(img, 5, 28, C("cedar", 4))
    px(img, 6, 28, C("cedar", 3))
    px(img, 7, 28, C("cedar", 2))

    hline(img, 40, 41, 22, C("cedar", 0))
    px(img, 39, 23, C("cedar", 0))
    px(img, 40, 23, C("cedar", 4))
    px(img, 41, 23, C("cedar", 3))
    px(img, 42, 23, C("cedar", 0))
    rect(img, 39, 25, 43, 29, C("cedar", 0))
    rect(img, 40, 25, 41, 27, C("cedar", 5))
    vline(img, 42, 25, 27, C("cedar", 4))
    px(img, 40, 28, C("cedar", 3))
    px(img, 41, 28, C("cedar", 2))
    px(img, 42, 28, C("cedar", 1))

    # Top horizontal crossbar (x=2..45, y=4..7) with bright 3/4 top plane
    rect(img, 2, 4, 45, 7, C("cedar", 0))
    hline(img, 3, 24, 5, C("cedar", 6))
    hline(img, 25, 44, 5, C("cedar", 5))
    hline(img, 3, 24, 6, C("cedar", 4))
    hline(img, 25, 44, 6, C("cedar", 3))

    # Fresh green hazel leaf buds on top bar finials
    px(img, 3, 2, C("midori", 0))
    px(img, 4, 2, C("midori", 0))
    px(img, 2, 3, C("midori", 0))
    px(img, 3, 3, C("midori", 6))
    px(img, 4, 3, C("midori", 5))
    px(img, 3, 4, C("midori", 4))

    px(img, 43, 2, C("midori", 0))
    px(img, 44, 2, C("midori", 0))
    px(img, 45, 3, C("midori", 0))
    px(img, 43, 3, C("midori", 5))
    px(img, 44, 3, C("midori", 6))
    px(img, 44, 4, C("midori", 4))

    # 3. Pale pink petal robe draped flat across frame, sleeves spread
    # Solid base fill for watertight garment interior
    rect(img, 9, 4, 16, 15, C("pink", 4))
    hline(img, 10, 11, 16, C("pink", 4))
    hline(img, 14, 15, 16, C("pink", 4))

    rect(img, 31, 4, 38, 15, C("pink", 4))
    hline(img, 32, 33, 16, C("pink", 4))
    hline(img, 36, 37, 16, C("pink", 4))

    rect(img, 17, 4, 30, 17, C("pink", 4))
    hline(img, 21, 26, 4, C("kinari", 3))
    rect(img, 16, 18, 31, 24, C("pink", 4))
    hline(img, 17, 19, 25, C("pink", 4))
    hline(img, 22, 25, 25, C("pink", 4))
    hline(img, 28, 30, 25, C("pink", 4))

    # Garment perimeter outline using ramp[0] shades (kinari[0] & pink[0])
    hline(img, 10, 20, 3, C("kinari", 0))
    hline(img, 27, 37, 3, C("kinari", 0))
    hline(img, 21, 26, 4, C("kinari", 0))

    px(img, 9, 4, C("kinari", 0))
    vline(img, 8, 5, 15, C("kinari", 0))
    px(img, 9, 16, C("pink", 0))
    hline(img, 10, 11, 17, C("pink", 0))
    hline(img, 12, 13, 16, C("pink", 0))
    hline(img, 14, 15, 17, C("pink", 0))

    px(img, 38, 4, C("pink", 0))
    vline(img, 39, 5, 15, C("pink", 0))
    px(img, 38, 16, C("pink", 0))
    hline(img, 36, 37, 17, C("pink", 0))
    hline(img, 34, 35, 16, C("pink", 0))
    hline(img, 32, 33, 17, C("pink", 0))

    vline(img, 16, 16, 17, C("kinari", 0))
    vline(img, 15, 18, 24, C("kinari", 0))
    vline(img, 31, 16, 17, C("pink", 0))
    vline(img, 32, 18, 24, C("pink", 0))

    px(img, 16, 25, C("kinari", 0))
    hline(img, 17, 19, 26, C("pink", 0))
    hline(img, 20, 21, 25, C("pink", 0))
    hline(img, 22, 25, 26, C("pink", 0))
    hline(img, 26, 27, 25, C("pink", 0))
    hline(img, 28, 30, 26, C("pink", 0))
    px(img, 31, 25, C("pink", 0))

    # 3/4 Top plane across shoulders and upper sleeves wrapping over wooden bar (y=4..6)
    hline(img, 10, 19, 4, C("white", 6))
    hline(img, 10, 19, 5, C("pink", 5))
    hline(img, 10, 19, 6, C("pink", 5))
    vline(img, 13, 4, 6, C("pink", 4))

    hline(img, 28, 37, 4, C("pink", 5))
    hline(img, 28, 34, 5, C("pink", 5))
    hline(img, 35, 37, 5, C("pink", 4))
    hline(img, 28, 33, 6, C("pink", 5))
    hline(img, 34, 37, 6, C("pink", 4))
    vline(img, 34, 4, 6, C("pink", 3))

    # Cream cuff borders at sleeve ends
    vline(img, 9, 5, 9, C("white", 6))
    vline(img, 9, 10, 13, C("kinari", 5))
    vline(img, 9, 14, 15, C("kinari", 4))

    vline(img, 38, 5, 8, C("kinari", 5))
    vline(img, 38, 9, 13, C("kinari", 4))
    vline(img, 38, 14, 15, C("kinari", 3))

    # Left spread sleeve overlapping petals (two soft rows)
    rect(img, 10, 7, 11, 10, C("pink", 5))
    vline(img, 12, 7, 9, C("pink", 4))
    px(img, 10, 11, C("pink", 3))
    px(img, 11, 11, C("pink", 3))
    px(img, 12, 10, C("pink", 3))

    rect(img, 13, 7, 14, 10, C("pink", 5))
    vline(img, 15, 7, 10, C("pink", 4))
    px(img, 13, 10, C("pink", 3))
    px(img, 14, 11, C("pink", 3))
    px(img, 15, 11, C("pink", 3))

    vline(img, 10, 12, 15, C("pink", 5))
    vline(img, 11, 12, 15, C("pink", 4))
    vline(img, 12, 11, 15, C("pink", 3))
    px(img, 10, 16, C("pink", 5))
    px(img, 11, 16, C("pink", 4))

    vline(img, 13, 11, 15, C("pink", 5))
    vline(img, 14, 12, 16, C("pink", 4))
    vline(img, 15, 12, 16, C("pink", 3))

    # Right spread sleeve overlapping petals (two soft rows)
    rect(img, 32, 7, 33, 10, C("pink", 5))
    vline(img, 34, 7, 9, C("pink", 4))
    px(img, 32, 11, C("pink", 3))
    px(img, 33, 11, C("pink", 3))
    px(img, 34, 10, C("pink", 3))

    vline(img, 35, 7, 9, C("pink", 5))
    vline(img, 36, 7, 10, C("pink", 4))
    vline(img, 37, 7, 10, C("pink", 3))
    px(img, 35, 10, C("pink", 3))
    px(img, 36, 11, C("pink", 3))
    px(img, 37, 11, C("pink", 2))

    vline(img, 32, 12, 16, C("pink", 5))
    vline(img, 33, 12, 16, C("pink", 4))
    vline(img, 34, 11, 15, C("pink", 3))

    vline(img, 35, 11, 15, C("pink", 5))
    vline(img, 36, 12, 16, C("pink", 4))
    vline(img, 37, 12, 16, C("pink", 3))

    # Underarm fold creases separating sleeves from bodice
    vline(img, 16, 8, 15, C("pink", 3))
    vline(img, 31, 8, 15, C("pink", 2))

    # Bodice petals & soft folds (x=17..30, y=6..11)
    rect(img, 17, 6, 21, 10, C("pink", 5))
    hline(img, 17, 20, 11, C("pink", 3))
    rect(img, 26, 6, 28, 10, C("pink", 5))
    rect(img, 29, 6, 30, 10, C("pink", 4))
    hline(img, 27, 30, 11, C("pink", 3))

    # Open back neckline & crossed ivory-white kimono collar
    hline(img, 21, 26, 5, C("kinari", 3))
    hline(img, 22, 25, 6, C("kinari", 2))
    # Right lapel (tucking under left)
    for lx, ly in [(27, 4), (27, 5), (26, 6), (26, 7), (25, 8), (25, 9), (24, 10)]:
        px(img, lx, ly, C("white", 5))
        px(img, lx + 1, ly, C("kinari", 5))
    # Left lapel (crossing over right)
    for lx, ly in [(19, 4), (20, 5), (20, 6), (21, 7), (21, 8), (22, 9), (23, 10), (24, 11)]:
        px(img, lx, ly, C("white", 6))
        px(img, lx + 1, ly, C("white", 5))
        px(img, lx - 1, ly + 1, C("kinari", 3))

    # Cream silk waist sash
    hline(img, 17, 24, 12, C("white", 6))
    hline(img, 25, 30, 12, C("kinari", 5))
    hline(img, 17, 24, 13, C("kinari", 5))
    hline(img, 25, 30, 13, C("kinari", 4))
    hline(img, 17, 30, 14, C("pink", 3))

    # Skirt Tier 1 overlapping petals (y=15..18)
    # Left petal
    rect(img, 17, 15, 19, 17, C("pink", 5))
    vline(img, 17, 15, 16, C("white", 5))
    vline(img, 20, 15, 16, C("pink", 4))
    px(img, 17, 17, C("pink", 3))
    hline(img, 18, 19, 18, C("pink", 3))
    px(img, 20, 17, C("pink", 3))

    # Center petal
    rect(img, 21, 15, 23, 17, C("pink", 5))
    rect(img, 24, 15, 25, 17, C("pink", 4))
    vline(img, 26, 15, 16, C("pink", 3))
    px(img, 21, 17, C("pink", 3))
    hline(img, 22, 25, 18, C("pink", 3))
    px(img, 26, 17, C("pink", 2))

    # Right petal
    rect(img, 27, 15, 28, 17, C("pink", 5))
    vline(img, 29, 15, 17, C("pink", 4))
    vline(img, 30, 15, 16, C("pink", 3))
    px(img, 27, 17, C("pink", 3))
    hline(img, 28, 29, 18, C("pink", 2))
    px(img, 30, 17, C("pink", 2))

    # Silk bow knot and draping ribbon tails over Tier 1
    px(img, 22, 12, C("white", 6))
    px(img, 23, 12, C("kinari", 3))
    px(img, 24, 12, C("white", 6))
    px(img, 25, 12, C("kinari", 5))
    px(img, 22, 14, C("white", 6))
    px(img, 22, 15, C("kinari", 5))
    px(img, 21, 16, C("kinari", 5))
    px(img, 25, 14, C("kinari", 5))
    px(img, 25, 15, C("kinari", 4))
    px(img, 26, 16, C("kinari", 4))

    # Skirt Tier 2 staggered overlapping petals (y=19..22)
    # Petal 2A (x=16..18)
    vline(img, 16, 18, 20, C("kinari", 5))
    vline(img, 17, 18, 21, C("pink", 5))
    vline(img, 18, 19, 20, C("pink", 4))
    px(img, 16, 21, C("pink", 3))
    px(img, 17, 22, C("pink", 3))
    px(img, 18, 21, C("pink", 3))

    # Petal 2B (x=19..23)
    vline(img, 19, 19, 20, C("pink", 5))
    vline(img, 20, 18, 21, C("white", 5))
    vline(img, 21, 18, 21, C("pink", 5))
    vline(img, 22, 19, 21, C("pink", 4))
    vline(img, 23, 19, 20, C("pink", 3))
    px(img, 19, 21, C("pink", 3))
    hline(img, 20, 22, 22, C("pink", 3))
    px(img, 23, 21, C("pink", 3))

    # Petal 2C (x=24..28)
    vline(img, 24, 19, 20, C("pink", 5))
    vline(img, 25, 19, 21, C("pink", 5))
    vline(img, 26, 18, 21, C("pink", 4))
    vline(img, 27, 18, 21, C("pink", 4))
    vline(img, 28, 19, 20, C("pink", 3))
    px(img, 24, 21, C("pink", 3))
    hline(img, 25, 27, 22, C("pink", 3))
    px(img, 28, 21, C("pink", 2))

    # Petal 2D (x=29..31)
    vline(img, 29, 19, 20, C("pink", 5))
    vline(img, 30, 19, 21, C("pink", 4))
    vline(img, 31, 18, 20, C("pink", 3))
    px(img, 29, 21, C("pink", 3))
    px(img, 30, 22, C("pink", 2))
    px(img, 31, 21, C("pink", 2))

    # Skirt Tier 3 lower overlapping rose petals & soft vertical folds (y=22..25)
    # Left hem petal (x=16..20)
    vline(img, 16, 22, 24, C("kinari", 5))
    vline(img, 17, 23, 25, C("pink", 5))
    vline(img, 18, 22, 25, C("pink", 5))
    vline(img, 19, 22, 25, C("pink", 4))
    vline(img, 20, 22, 24, C("pink", 3))

    # Center hem petal (x=21..26)
    vline(img, 21, 22, 24, C("white", 5))
    vline(img, 22, 23, 25, C("pink", 5))
    vline(img, 23, 23, 25, C("pink", 5))
    vline(img, 24, 22, 25, C("pink", 4))
    vline(img, 25, 23, 25, C("pink", 4))
    vline(img, 26, 22, 24, C("pink", 3))

    # Right hem petal (x=27..31)
    vline(img, 27, 22, 24, C("pink", 5))
    vline(img, 28, 22, 25, C("pink", 5))
    vline(img, 29, 22, 25, C("pink", 4))
    vline(img, 30, 23, 25, C("pink", 3))
    vline(img, 31, 22, 24, C("pink", 3))

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-leaflet-music-box", (32, 32), draw_music_box()),
        ("fa-elven-petal-bath-screen", (48, 32), draw_petal_bath_screen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()