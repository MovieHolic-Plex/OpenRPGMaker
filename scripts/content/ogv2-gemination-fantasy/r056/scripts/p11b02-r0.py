import math
import os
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


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {
    hex_to_rgb(hex_code)
    for shades in PALETTE.values()
    for hex_code in shades
}


def px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, rgba)


def vline(img, x, y1, y2, rgba):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, rgba)


def rect(draw, x1, y1, x2, y2, rgba):
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_hunting_horn_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque ground contact shadow under bottom & right side
    px(img, 4, 30, c("pavement", 0))
    hline(img, 5, 28, 30, c("ink", 0))
    px(img, 29, 30, c("pavement", 0))
    px(img, 30, 26, c("pavement", 0))
    vline(img, 30, 27, 29, c("ink", 0))

    # 2. Open Lid lying hinged open above the lower case (x=3..28, y=2..11)
    hline(img, 6, 25, 2, c("wood", 0))
    hline(img, 4, 5, 3, c("wood", 0))
    hline(img, 6, 17, 3, c("floorwood", 3))
    hline(img, 18, 25, 3, c("floorwood", 2))
    hline(img, 26, 27, 3, c("darkwood", 0))

    # Lid side leather rims
    vline(img, 3, 4, 10, c("wood", 0))
    vline(img, 4, 4, 7, c("floorwood", 3))
    vline(img, 4, 8, 10, c("floorwood", 2))
    vline(img, 27, 4, 10, c("floorwood", 1))
    vline(img, 28, 4, 10, c("darkwood", 0))

    # Lid interior green baize lining with asymmetric horn-shaped recess
    hline(img, 5, 26, 4, c("green", 0))
    rect(draw, 5, 5, 26, 10, c("green", 1))
    rect(draw, 6, 5, 16, 7, c("green", 2))
    hline(img, 7, 12, 5, c("green", 3))

    # Asymmetric fitted mold depression inside lid (narrow left, wider right bell pocket)
    hline(img, 7, 11, 8, c("green", 0))
    rect(draw, 13, 6, 17, 9, c("green", 0))
    rect(draw, 19, 6, 24, 9, c("green", 0))
    rect(draw, 20, 7, 23, 8, c("foliage", 0))

    # Upper brass latch catches sticking onto top rim of open lid
    for lx, hi, lo in ((8, 4, 2), (22, 3, 1)):
        px(img, lx, 2, c("yellow", 0))
        px(img, lx + 1, 2, c("yellow", 0))
        px(img, lx, 3, c("yellow", hi))
        px(img, lx + 1, 3, c("yellow", lo))

    # Hinge spine between open lid and lower box (y=11)
    hline(img, 3, 28, 11, c("wood", 0))
    hline(img, 5, 26, 11, c("floorwood", 0))

    # 3. Lower Case Box — Top Plane (x=2..29, y=12..24)
    px(img, 3, 12, c("wood", 0))
    hline(img, 4, 17, 12, c("floorwood", 2))
    hline(img, 18, 27, 12, c("floorwood", 1))
    px(img, 28, 12, c("darkwood", 0))

    # Left & right leather case walls
    vline(img, 2, 13, 23, c("wood", 0))
    vline(img, 3, 13, 18, c("floorwood", 4))
    vline(img, 3, 19, 23, c("floorwood", 3))
    vline(img, 28, 13, 18, c("floorwood", 2))
    vline(img, 28, 19, 23, c("floorwood", 1))
    vline(img, 29, 13, 23, c("darkwood", 0))

    # Front horizontal leather lip catching top-left light (y=24)
    px(img, 2, 24, c("wood", 0))
    hline(img, 3, 16, 24, c("floorwood", 4))
    hline(img, 17, 25, 24, c("floorwood", 3))
    hline(img, 26, 28, 24, c("floorwood", 2))
    px(img, 29, 24, c("darkwood", 0))

    # Brass hinges & left brass lid-stay arm connecting open lid to box
    px(img, 8, 11, c("yellow", 4))
    px(img, 9, 11, c("yellow", 2))
    px(img, 8, 12, c("yellow", 3))
    px(img, 9, 12, c("yellow", 1))

    px(img, 22, 11, c("yellow", 3))
    px(img, 23, 11, c("yellow", 1))
    px(img, 22, 12, c("yellow", 2))
    px(img, 23, 12, c("yellow", 0))

    px(img, 5, 9, c("yellow", 3))
    px(img, 5, 10, c("yellow", 2))
    px(img, 4, 11, c("yellow", 3))
    px(img, 4, 12, c("yellow", 1))

    # Fitted green velvet lining inside lower tray (x=4..27, y=13..23)
    rect(draw, 4, 13, 27, 23, c("green", 2))
    hline(img, 4, 27, 13, c("green", 1))
    vline(img, 4, 13, 22, c("green", 1))
    rect(draw, 5, 14, 14, 19, c("green", 3))
    hline(img, 5, 27, 23, c("green", 1))
    vline(img, 27, 14, 23, c("green", 1))

    # Raised green velvet cradle pad supporting the narrow horn leadpipe on left
    px(img, 7, 14, c("green", 4))
    px(img, 8, 14, c("green", 4))
    px(img, 7, 15, c("green", 3))
    px(img, 8, 15, c("green", 2))
    px(img, 7, 19, c("green", 4))
    px(img, 8, 19, c("green", 3))
    px(img, 7, 20, c("green", 3))
    px(img, 8, 20, c("green", 1))

    # Deep green recess shadow cradling the horn inside the fitted lining
    rect(draw, 11, 14, 17, 22, c("green", 0))
    rect(draw, 18, 16, 25, 22, c("green", 0))
    rect(draw, 21, 13, 26, 23, c("foliage", 0))
    hline(img, 5, 10, 18, c("green", 0))

    # 4. Lower Case Box — Front Vertical Leather Face (x=2..29, y=25..29)
    vline(img, 2, 25, 28, c("wood", 0))
    vline(img, 29, 25, 28, c("darkwood", 0))

    hline(img, 3, 15, 25, c("wood", 4))
    hline(img, 16, 23, 25, c("wood", 3))
    hline(img, 24, 28, 25, c("wood", 2))
    for sx in (5, 7, 11, 13, 18, 20, 25, 27):
        px(img, sx, 25, c("wood", 5))

    hline(img, 3, 14, 26, c("wood", 3))
    hline(img, 15, 23, 26, c("wood", 2))
    hline(img, 24, 28, 26, c("wood", 1))

    hline(img, 3, 13, 27, c("wood", 2))
    hline(img, 14, 22, 27, c("floorwood", 0))
    hline(img, 23, 28, 27, c("wood", 1))

    hline(img, 3, 15, 28, c("floorwood", 0))
    hline(img, 16, 28, 28, c("wood", 1))
    hline(img, 3, 28, 29, c("darkwood", 0))

    # Brass front corner reinforcements
    px(img, 2, 23, c("yellow", 0))
    px(img, 3, 23, c("yellow", 4))
    px(img, 2, 24, c("yellow", 2))
    px(img, 3, 24, c("yellow", 5))
    px(img, 3, 25, c("yellow", 2))

    px(img, 28, 23, c("yellow", 3))
    px(img, 29, 23, c("yellow", 0))
    px(img, 28, 24, c("yellow", 2))
    px(img, 29, 24, c("yellow", 0))
    px(img, 28, 25, c("yellow", 1))

    # Two brass snap latches on front wall
    px(img, 8, 24, c("yellow", 5))
    px(img, 9, 24, c("yellow", 3))
    px(img, 8, 25, c("yellow", 4))
    px(img, 9, 25, c("yellow", 2))
    px(img, 8, 26, c("yellow", 2))
    px(img, 9, 26, c("yellow", 1))
    px(img, 8, 27, c("yellow", 0))
    px(img, 9, 27, c("yellow", 0))

    px(img, 22, 24, c("yellow", 4))
    px(img, 23, 24, c("yellow", 2))
    px(img, 22, 25, c("yellow", 3))
    px(img, 23, 25, c("yellow", 1))
    px(img, 22, 26, c("yellow", 1))
    px(img, 23, 26, c("yellow", 0))
    px(img, 22, 27, c("yellow", 0))
    px(img, 23, 27, c("yellow", 0))

    # Center leather carrying handle with brass D-ring mounts
    px(img, 12, 26, c("yellow", 3))
    px(img, 12, 27, c("yellow", 1))
    px(img, 19, 26, c("yellow", 2))
    px(img, 19, 27, c("yellow", 0))
    hline(img, 13, 16, 26, c("floorwood", 4))
    hline(img, 17, 18, 26, c("floorwood", 3))
    hline(img, 13, 16, 27, c("floorwood", 2))
    hline(img, 17, 18, 27, c("floorwood", 1))
    hline(img, 13, 18, 28, c("darkwood", 0))

    # 5. Curled Brass Hunting Horn resting inside fitted green lining (x=5..26, y=12..23)
    # Restore lush green center hole inside the horn's single central coil (x=12..15, y=16..19)
    rect(draw, 12, 16, 15, 19, c("green", 2))
    hline(img, 12, 15, 16, c("green", 0))
    vline(img, 12, 16, 19, c("green", 0))
    px(img, 14, 18, c("green", 3))
    px(img, 15, 18, c("green", 3))

    # Central single coil — left & right curved brass tubing
    px(img, 10, 14, c("yellow", 0))
    px(img, 11, 14, c("yellow", 5))
    px(img, 9, 15, c("yellow", 0))
    px(img, 10, 15, c("yellow", 4))
    px(img, 11, 15, c("yellow", 2))
    px(img, 9, 16, c("yellow", 1))
    px(img, 10, 16, c("yellow", 5))
    px(img, 11, 16, c("yellow", 3))
    px(img, 10, 18, c("yellow", 3))
    px(img, 11, 18, c("yellow", 1))
    px(img, 9, 19, c("yellow", 0))
    px(img, 10, 19, c("yellow", 2))
    px(img, 11, 19, c("yellow", 1))
    px(img, 10, 20, c("yellow", 0))

    # Right ascending side of coil
    px(img, 16, 14, c("yellow", 4))
    px(img, 17, 14, c("yellow", 0))
    px(img, 16, 15, c("yellow", 4))
    px(img, 17, 15, c("yellow", 2))
    px(img, 18, 15, c("yellow", 0))
    px(img, 16, 16, c("yellow", 3))
    px(img, 17, 16, c("yellow", 2))
    px(img, 18, 16, c("yellow", 0))
    px(img, 16, 17, c("yellow", 3))
    px(img, 17, 17, c("yellow", 1))
    px(img, 18, 17, c("yellow", 0))
    px(img, 16, 18, c("yellow", 2))
    px(img, 17, 18, c("yellow", 1))
    px(img, 16, 19, c("yellow", 0))
    px(img, 17, 19, c("yellow", 0))

    # Top of coil wrapped in classic burgundy leather hand-grip (x=12..15, y=13..15)
    hline(img, 12, 15, 12, c("maple", 0))
    px(img, 12, 13, c("maple", 4))
    px(img, 13, 13, c("maple", 5))
    px(img, 14, 13, c("maple", 4))
    px(img, 15, 13, c("maple", 3))
    px(img, 12, 14, c("maple", 3))
    px(img, 13, 14, c("maple", 4))
    px(img, 14, 14, c("maple", 2))
    px(img, 15, 14, c("maple", 2))
    hline(img, 12, 15, 15, c("maple", 0))

    # Mouthpiece cup (left, x=5..6) & narrow brass leadpipe (x=7..11)
    px(img, 5, 15, c("yellow", 0))
    px(img, 5, 16, c("yellow", 5))
    px(img, 5, 17, c("yellow", 4))
    px(img, 5, 18, c("yellow", 0))
    px(img, 6, 16, c("yellow", 3))
    px(img, 6, 17, c("yellow", 2))
    px(img, 6, 18, c("yellow", 0))

    px(img, 7, 16, c("yellow", 0))
    px(img, 8, 16, c("yellow", 0))
    px(img, 9, 16, c("yellow", 0))
    px(img, 7, 17, c("yellow", 4))
    px(img, 8, 17, c("yellow", 5))
    px(img, 9, 17, c("yellow", 4))
    px(img, 10, 17, c("yellow", 4))
    px(img, 11, 17, c("yellow", 2))
    px(img, 7, 18, c("yellow", 1))
    px(img, 8, 18, c("yellow", 1))
    px(img, 9, 18, c("yellow", 0))

    # Lower brass tube sweeping out of the coil into the wide flared bell
    px(img, 11, 20, c("yellow", 3))
    px(img, 12, 20, c("yellow", 4))
    px(img, 13, 20, c("yellow", 4))
    px(img, 14, 20, c("yellow", 5))
    px(img, 15, 20, c("yellow", 4))
    px(img, 16, 20, c("yellow", 4))
    px(img, 17, 20, c("yellow", 5))

    px(img, 11, 21, c("yellow", 1))
    px(img, 12, 21, c("yellow", 2))
    px(img, 13, 21, c("yellow", 3))
    px(img, 14, 21, c("yellow", 3))
    px(img, 15, 21, c("yellow", 2))
    px(img, 16, 21, c("yellow", 2))
    px(img, 17, 21, c("yellow", 3))
    hline(img, 11, 17, 22, c("yellow", 0))

    # Expanding conical brass bell (x=18..22)
    bell_cols = {
        18: [(18, 0), (19, 4), (20, 5), (21, 2), (22, 0)],
        19: [(17, 0), (18, 4), (19, 5), (20, 3), (21, 2), (22, 0)],
        20: [(16, 1), (17, 5), (18, 4), (19, 3), (20, 2), (21, 1), (22, 0)],
        21: [(14, 0), (15, 3), (16, 5), (17, 4), (18, 3), (19, 3), (20, 2), (21, 1), (22, 0)],
        22: [
            (12, 0), (13, 4), (14, 5), (15, 5), (16, 4), (17, 3),
            (18, 4), (19, 3), (20, 2), (21, 1), (22, 1), (23, 0),
        ],
    }
    for bx, col_data in bell_cols.items():
        for by, shade in col_data:
            px(img, bx, by, c("yellow", shade))

    # Wide flared open mouth & warm copper-shaded interior bell throat (x=23..26, y=12..23)
    px(img, 23, 12, c("yellow", 4))
    px(img, 23, 13, c("yellow", 5))
    for by in range(14, 18):
        px(img, 23, by, c("yellow", 0))
    for by in range(18, 21):
        px(img, 23, by, c("orange", 1))
    px(img, 23, 21, c("orange", 2))
    px(img, 23, 22, c("yellow", 2))
    px(img, 23, 23, c("yellow", 0))

    px(img, 24, 12, c("yellow", 0))
    px(img, 24, 13, c("yellow", 3))
    px(img, 24, 14, c("orange", 1))
    px(img, 24, 15, c("orange", 1))
    px(img, 24, 16, c("orange", 2))
    px(img, 24, 17, c("orange", 2))
    px(img, 24, 18, c("orange", 2))
    px(img, 24, 19, c("orange", 3))
    px(img, 24, 20, c("orange", 3))
    px(img, 24, 21, c("yellow", 2))
    px(img, 24, 22, c("yellow", 1))
    px(img, 24, 23, c("yellow", 0))

    # Far rolled brass rim of the bell opening + dark brass outer outline
    px(img, 25, 13, c("yellow", 0))
    px(img, 25, 14, c("yellow", 2))
    for by in range(15, 20):
        px(img, 25, by, c("yellow", 3))
    px(img, 25, 20, c("yellow", 2))
    px(img, 25, 21, c("yellow", 1))
    px(img, 25, 22, c("yellow", 0))
    vline(img, 26, 14, 21, c("yellow", 0))

    return img


def draw_berry_strip_drying_wheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadows under the three splayed wooden tripod feet
    hline(img, 5, 10, 28, c("pavement", 0))
    hline(img, 6, 9, 28, c("ink", 0))

    hline(img, 21, 26, 28, c("pavement", 0))
    hline(img, 22, 25, 28, c("ink", 0))

    hline(img, 11, 20, 28, c("pavement", 0))
    hline(img, 13, 18, 29, c("pavement", 0))
    hline(img, 13, 18, 30, c("pavement", 0))
    hline(img, 14, 17, 30, c("ink", 0))

    # 2. Short Central Wooden Post & Three Splayed Wooden Legs (y=12..29)
    # Upper post glimpsed beneath wheel center behind front rim
    rect(draw, 14, 12, 17, 14, c("cedar", 0))

    # Main vertical cylinder of the short wooden post (x=14..17, y=16..21)
    vline(img, 14, 16, 21, c("cedar", 0))
    vline(img, 15, 16, 21, c("cedar", 4))
    vline(img, 16, 16, 21, c("cedar", 2))
    vline(img, 17, 16, 21, c("wood", 0))
    px(img, 15, 17, c("cedar", 2))
    px(img, 16, 17, c("cedar", 1))

    # Wooden tripod joint collar (x=13..18, y=22..23)
    collar_rows = {
        22: [c("cedar", 0), c("cedar", 5), c("cedar", 4), c("cedar", 3), c("cedar", 1), c("wood", 0)],
        23: [c("cedar", 0), c("cedar", 4), c("cedar", 3), c("cedar", 2), c("cedar", 1), c("wood", 0)],
    }
    for cy_row, cols in collar_rows.items():
        for i, col in enumerate(cols):
            px(img, 13 + i, cy_row, col)

    # Leg 1: Left splayed wooden leg (lands at x=6..9, y=27)
    left_leg = [
        (23, 11, [c("cedar", 0), c("cedar", 5), c("cedar", 3)]),
        (24, 9, [c("cedar", 0), c("cedar", 5), c("cedar", 4), c("cedar", 2), c("wood", 0)]),
        (25, 8, [c("cedar", 0), c("cedar", 5), c("cedar", 3), c("cedar", 1), c("wood", 0)]),
        (26, 6, [c("cedar", 0), c("cedar", 5), c("cedar", 4), c("cedar", 2), c("wood", 0)]),
        (27, 6, [c("cedar", 0), c("cedar", 3), c("cedar", 1), c("wood", 0)]),
    ]
    for ly, sx, cols in left_leg:
        for i, col in enumerate(cols):
            px(img, sx + i, ly, col)

    # Leg 2: Right splayed wooden leg (lands at x=22..25, y=27)
    right_leg = [
        (23, 18, [c("cedar", 3), c("cedar", 2), c("wood", 0)]),
        (24, 18, [c("cedar", 0), c("cedar", 4), c("cedar", 3), c("cedar", 1), c("wood", 0)]),
        (25, 19, [c("cedar", 0), c("cedar", 4), c("cedar", 2), c("cedar", 1), c("wood", 0)]),
        (26, 21, [c("cedar", 0), c("cedar", 3), c("cedar", 2), c("cedar", 1), c("wood", 0)]),
        (27, 22, [c("cedar", 0), c("cedar", 2), c("cedar", 1), c("wood", 0)]),
    ]
    for ly, sx, cols in right_leg:
        for i, col in enumerate(cols):
            px(img, sx + i, ly, col)

    # Leg 3: Front wooden leg stepping forward toward viewer (lands at x=14..17, y=29)
    front_leg = {
        24: [c("cedar", 0), c("cedar", 6), c("cedar", 4), c("wood", 0)],
        25: [c("cedar", 0), c("cedar", 5), c("cedar", 3), c("wood", 0)],
        26: [c("cedar", 0), c("cedar", 5), c("cedar", 3), c("wood", 0)],
        27: [c("cedar", 0), c("cedar", 4), c("cedar", 2), c("wood", 0)],
        28: [c("cedar", 0), c("cedar", 3), c("cedar", 1), c("wood", 0)],
        29: [c("cedar", 0), c("cedar", 1), c("cedar", 0), c("wood", 0)],
    }
    for ly, cols in front_leg.items():
        for i, col in enumerate(cols):
            px(img, 14 + i, ly, col)

    # 3. Shaded back-hanging plum strip undersides visible behind back rim (y=6..8)
    for bx in (9, 10, 11, 20, 21, 22):
        px(img, bx, 6, c("pink", 0))
        px(img, bx, 7, c("ink", 1))
        px(img, bx, 8, c("aka", 0))
    vline(img, 8, 6, 8, c("aka", 0))
    vline(img, 11, 6, 8, c("aka", 0))
    vline(img, 20, 6, 8, c("aka", 0))
    vline(img, 23, 6, 8, c("aka", 0))

    # 4. Horizontal Spoked Wooden Wheel lying flat in 3/4 view (x=2..29, y=4..16)
    cx, cy = 15.5, 9.2
    rx_out, ry_out = 13.8, 5.3
    rx_in, ry_in = 10.2, 3.4

    top_rim_pixels = set()
    for y in range(4, 16):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
            d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                top_rim_pixels.add((x, y))

    # Vertical 2px front/inner rim depth drawn underneath top rim surface
    for x, y in sorted(top_rim_pixels, key=lambda p: p[1]):
        out_col = c("cedar", 0) if x < 16 else c("wood", 0)
        px(img, x, y + 2, out_col)
        if x in (7, 15, 23):
            side_col = c("cedar", 0)
        elif x < 12:
            side_col = c("cedar", 3)
        elif x < 21:
            side_col = c("cedar", 2)
        else:
            side_col = c("cedar", 1)
        px(img, x, y + 1, side_col)

    # Clear open spoke interior before drawing crisp spokes (preserving back strip peeks & post)
    for y in range(6, 14):
        for x in range(5, 27):
            dx = x - cx
            dy = y - cy
            if (dx / rx_in) ** 2 + (dy / ry_in) ** 2 < 1.0 and (x, y) not in top_rim_pixels:
                # Keep back hanging strip peeks at x=8..11, 20..23 (y=6..8) and center post (x=14..17, y=12..13)
                if not ((y <= 8 and (8 <= x <= 11 or 20 <= x <= 23)) or (y >= 12 and 14 <= x <= 17)):
                    img.putpixel((x, y), (0, 0, 0, 0))

    # Re-apply 1px inner back vertical rim thickness along back arc inside open spoke windows
    for x, y in top_rim_pixels:
        if y <= 7 and (x, y + 1) not in top_rim_pixels:
            px(img, x, y + 1, c("cedar", 2) if x < 16 else c("cedar", 1))

    # 8 Wooden Spokes radiating from central hub to outer rim
    # Vertical spokes (270 deg back & 90 deg front)
    for y in range(6, 14):
        px(img, 14, y, c("cedar", 0))
        px(img, 15, y, c("cedar", 5))
        px(img, 16, y, c("cedar", 3))
        px(img, 17, y, c("cedar", 0))

    # Horizontal spokes (180 deg left & 0 deg right)
    for x in range(5, 27):
        px(img, x, 9, c("cedar", 5) if x < 16 else c("cedar", 4))
        px(img, x, 10, c("cedar", 2) if x < 16 else c("cedar", 1))

    # 4 Diagonal spokes
    diag_spokes = [
        # Back-left (225 deg)
        [(13, 8, 5), (12, 8, 5), (11, 7, 5), (10, 7, 4), (9, 6, 4),
         (12, 7, 0), (11, 8, 2), (10, 8, 2), (9, 7, 2)],
        # Back-right (315 deg)
        [(18, 8, 4), (19, 8, 4), (20, 7, 4), (21, 7, 3), (22, 6, 3),
         (19, 7, 0), (20, 8, 1), (21, 8, 1), (22, 7, 1)],
        # Front-left (135 deg)
        [(13, 10, 5), (12, 11, 5), (11, 11, 4), (10, 12, 4), (9, 12, 3),
         (13, 11, 2), (12, 12, 1), (11, 12, 1)],
        # Front-right (45 deg)
        [(18, 10, 4), (19, 11, 4), (20, 11, 3), (21, 12, 3), (22, 12, 2),
         (18, 11, 1), (19, 12, 1), (20, 12, 0)],
    ]
    for spoke in diag_spokes:
        for sx, sy, shade in spoke:
            if (sx, sy) not in top_rim_pixels:
                px(img, sx, sy, c("cedar", shade))

    # Top horizontal plane of outer wooden wheel rim + dark wood outlines
    for x, y in top_rim_pixels:
        is_outer_edge = any(
            (x + ox, y + oy) not in top_rim_pixels
            and ((x + ox - cx) / rx_out) ** 2 + ((y + oy - cy) / ry_out) ** 2 > 1.0
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner_edge = any(
            (x + ox, y + oy) not in top_rim_pixels
            and ((x + ox - cx) / rx_in) ** 2 + ((y + oy - cy) / ry_in) ** 2 < 1.0
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_edge and (y <= 5 or x <= 2 or x >= 29):
            px(img, x, y, c("cedar", 0) if x < 22 else c("wood", 0))
        elif is_inner_edge and y >= 12:
            px(img, x, y, c("cedar", 2))
        else:
            # Top-left directional lighting across the flat wooden ring
            light_score = -(x - cx) * 0.6 - (y - cy) * 1.4
            if light_score > 4.0:
                shade = 6
            elif light_score > 0.5:
                shade = 5
            elif light_score > -3.5:
                shade = 4
            else:
                shade = 3
            px(img, x, y, c("cedar", shade))

        # Subtle radial wood felloe join lines on top rim
        if x in (7, 24) and 5 <= y <= 13 and not is_outer_edge:
            px(img, x, y, c("cedar", 2))

    # Raised Central Wooden Wheel Hub with Steel Hub Band (x=13..18, y=7..11)
    px(img, 14, 7, c("cedar", 0))
    px(img, 15, 7, c("cedar", 6))
    px(img, 16, 7, c("cedar", 4))
    px(img, 17, 7, c("cedar", 0))

    hub_rows = {
        8: [c("cedar", 0), c("cedar", 6), c("cedar", 5), c("cedar", 4), c("cedar", 3), c("wood", 0)],
        9: [c("cedar", 0), c("cedar", 5), c("cedar", 4), c("cedar", 3), c("cedar", 2), c("wood", 0)],
        10: [c("steel", 0), c("steel", 5), c("steel", 4), c("steel", 3), c("steel", 1), c("steel", 0)],
    }
    for hy, cols in hub_rows.items():
        for i, col in enumerate(cols):
            px(img, 13 + i, hy, col)
    hline(img, 14, 17, 11, c("cedar", 0))

    # 5. Broad Plum Fruit-Leather Strips sagging between spokes & hanging at 6 even 60-deg gaps
    # (A) Back-left draped strip (x=8..11, y=4..6)
    px(img, 8, 5, c("aka", 0))
    px(img, 9, 4, c("aka", 0))
    px(img, 10, 4, c("aka", 0))
    px(img, 11, 4, c("aka", 0))
    px(img, 9, 5, c("pink", 3))
    px(img, 10, 5, c("pink", 2))
    px(img, 11, 5, c("pink", 1))
    px(img, 12, 5, c("aka", 0))
    px(img, 9, 6, c("rooftile", 1))
    px(img, 10, 6, c("pink", 0))
    px(img, 11, 6, c("aka", 0))

    # (B) Back-right draped strip (x=20..23, y=4..6)
    px(img, 20, 4, c("aka", 0))
    px(img, 21, 4, c("aka", 0))
    px(img, 22, 4, c("aka", 0))
    px(img, 19, 5, c("aka", 0))
    px(img, 20, 5, c("pink", 2))
    px(img, 21, 5, c("pink", 1))
    px(img, 22, 5, c("rooftile", 1))
    px(img, 23, 5, c("aka", 0))
    px(img, 20, 6, c("aka", 0))
    px(img, 21, 6, c("rooftile", 1))
    px(img, 22, 6, c("pink", 0))

    # (C) Far-left rim hanging strip (x=2..4, sagging from spoke x=5..6 at y=8..9, hanging to y=21)
    px(img, 5, 9, c("rooftile", 1))
    px(img, 6, 9, c("aka", 0))
    px(img, 5, 10, c("pink", 0))
    px(img, 2, 9, c("pink", 0))
    px(img, 3, 9, c("pink", 3))
    px(img, 4, 9, c("pink", 2))
    px(img, 2, 10, c("pink", 0))
    px(img, 3, 10, c("pink", 2))
    px(img, 4, 10, c("pink", 1))
    for sy in range(11, 21):
        px(img, 2, sy, c("pink", 0) if sy < 16 else c("aka", 0))
        mid = c("pink", 2) if sy < 14 else (c("pink", 1) if sy < 19 else c("rooftile", 1))
        px(img, 3, sy, mid)
        px(img, 4, sy, c("aka", 0))
    hline(img, 2, 4, 21, c("aka", 0))

    # (D) Far-right rim hanging strip (x=27..29, sagging from spoke x=25..26, hanging to y=21)
    px(img, 25, 9, c("aka", 0))
    px(img, 26, 9, c("rooftile", 1))
    px(img, 26, 10, c("pink", 0))
    px(img, 27, 9, c("pink", 1))
    px(img, 28, 9, c("pink", 2))
    px(img, 29, 9, c("aka", 0))
    px(img, 27, 10, c("rooftile", 1))
    px(img, 28, 10, c("pink", 1))
    px(img, 29, 10, c("aka", 0))
    for sy in range(11, 21):
        px(img, 27, sy, c("aka", 0))
        mid = c("pink", 1) if sy < 15 else (c("rooftile", 1) if sy < 19 else c("ink", 2))
        px(img, 28, sy, mid)
        px(img, 29, sy, c("aka", 0))
    hline(img, 27, 29, 21, c("aka", 0))

    # (E) Front-left broad plum strip (4px wide x=9..12: drapes over left spoke, sags in gap, folds over near rim, hangs to y=23)
    front_left_rows = {
        9:  [c("pink", 0), c("pink", 2), c("pink", 2), c("aka", 0)],
        10: [c("pink", 0), c("pink", 1), c("rooftile", 1), c("aka", 0)],
        11: [c("aka", 0),  c("pink", 0), c("ink", 1), c("aka", 0)],
        12: [c("aka", 0),  c("rooftile", 1), c("pink", 0), c("aka", 0)],
        13: [c("pink", 0), c("pink", 3), c("pink", 2), c("pink", 0)],
        14: [c("pink", 0), c("pink", 2), c("pink", 2), c("aka", 0)],
        15: [c("pink", 0), c("pink", 2), c("pink", 1), c("aka", 0)],
        16: [c("pink", 0), c("pink", 2), c("pink", 1), c("aka", 0)],
        17: [c("pink", 0), c("pink", 1), c("pink", 1), c("aka", 0)],
        18: [c("pink", 0), c("pink", 2), c("rooftile", 1), c("aka", 0)],
        19: [c("aka", 0),  c("pink", 1), c("ink", 2), c("aka", 0)],
        20: [c("aka", 0),  c("pink", 1), c("rooftile", 1), c("aka", 0)],
        21: [c("aka", 0),  c("rooftile", 1), c("pink", 0), c("aka", 0)],
        22: [c("aka", 0),  c("rooftile", 1), c("pink", 0), c("aka", 0)],
        23: [c("aka", 0),  c("aka", 0),  c("aka", 0),  c("aka", 0)],
    }
    for sy, cols in front_left_rows.items():
        for i, col in enumerate(cols):
            px(img, 9 + i, sy, col)

    # (F) Front-right broad plum strip (4px wide x=19..22: drapes over right spoke, sags in gap, folds over near rim, hangs to y=23)
    front_right_rows = {
        9:  [c("aka", 0),  c("pink", 2), c("pink", 1), c("aka", 0)],
        10: [c("aka", 0),  c("pink", 1), c("rooftile", 1), c("aka", 0)],
        11: [c("aka", 0),  c("pink", 0), c("ink", 1), c("aka", 0)],
        12: [c("aka", 0),  c("rooftile", 1), c("pink", 0), c("aka", 0)],
        13: [c("pink", 0), c("pink", 3), c("pink", 2), c("aka", 0)],
        14: [c("pink", 0), c("pink", 2), c("pink", 1), c("aka", 0)],
        15: [c("pink", 0), c("pink", 1), c("rooftile", 1), c("aka", 0)],
        16: [c("pink", 0), c("pink", 2), c("rooftile", 1), c("aka", 0)],
        17: [c("pink", 0), c("pink", 1), c("rooftile", 1), c("aka", 0)],
        18: [c("aka", 0),  c("pink", 1), c("rooftile", 1), c("aka", 0)],
        19: [c("aka", 0),  c("rooftile", 1), c("ink", 2), c("aka", 0)],
        20: [c("aka", 0),  c("rooftile", 1), c("ink", 2), c("aka", 0)],
        21: [c("aka", 0),  c("rooftile", 1), c("pink", 0), c("aka", 0)],
        22: [c("aka", 0),  c("pink", 0), c("pink", 0), c("aka", 0)],
        23: [c("aka", 0),  c("aka", 0),  c("aka", 0),  c("aka", 0)],
    }
    for sy, cols in front_right_rows.items():
        for i, col in enumerate(cols):
            px(img, 19 + i, sy, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hunting-horn-case": draw_hunting_horn_case(),
        "fa-berry-strip-drying-wheel": draw_berry_strip_drying_wheel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()