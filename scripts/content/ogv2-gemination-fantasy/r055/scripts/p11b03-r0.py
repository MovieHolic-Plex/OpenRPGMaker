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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

VALID_RGBS = {
    (c[0], c[1], c[2])
    for colors in PALETTE.values()
    for c in colors
}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_cave_chalk_saddlebag():
    """Draw a closed, buckled rust-red leather saddlebag lying flat in 3/4 view,
    with three white chalk sticks lying separately on the ground beside it."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft ground contact shadow under the flat leather saddlebag
    hline(img, 3, 17, 14, C("pavement", 0))
    hline(img, 4, 15, 14, C("ink", 0))
    px(img, 18, 12, C("pavement", 0))
    px(img, 18, 13, C("pavement", 0))

    # Back carry tab and brass D-ring peeking behind the top edge
    px(img, 8, 1, C("wood", 0))
    px(img, 9, 1, C("yellow", 4))
    px(img, 10, 1, C("yellow", 3))
    px(img, 11, 1, C("wood", 0))

    # Saddlebag outer silhouette outlined with darkest leather shade (brick[0])
    hline(img, 3, 16, 2, C("brick", 0))
    hline(img, 2, 17, 3, C("brick", 0))
    draw.rectangle([1, 4, 18, 11], fill=C("brick", 0))
    hline(img, 2, 17, 12, C("brick", 0))
    hline(img, 3, 16, 13, C("brick", 0))

    # Top plane of the closed leather flap (y=3..5), lit from top-left
    hline(img, 3, 11, 3, C("brick", 5))
    hline(img, 3, 7, 3, C("brick", 6))
    hline(img, 12, 16, 3, C("brick", 4))

    draw.rectangle([2, 4, 11, 5], fill=C("brick", 5))
    draw.rectangle([12, 4, 15, 5], fill=C("brick", 4))
    draw.rectangle([16, 4, 17, 5], fill=C("brick", 3))

    # Subtle saddle-stitch / leather grain texture on the top plane
    px(img, 3, 4, C("brick", 4))
    px(img, 8, 4, C("brick", 4))
    px(img, 10, 5, C("brick", 4))
    px(img, 15, 4, C("brick", 3))

    # Front fold highlight where the top plane bends down into the front face (y=6)
    hline(img, 2, 10, 6, C("brick", 6))
    hline(img, 11, 15, 6, C("brick", 5))
    hline(img, 16, 17, 6, C("brick", 4))

    # Vertical front drop of the closed flap (y=7..8)
    hline(img, 2, 10, 7, C("brick", 4))
    hline(img, 11, 15, 7, C("brick", 3))
    hline(img, 16, 17, 7, C("brick", 2))

    hline(img, 3, 9, 8, C("brick", 3))
    hline(img, 10, 16, 8, C("brick", 2))
    px(img, 2, 8, C("brick", 1))
    px(img, 17, 8, C("brick", 1))

    # Tightly closed flap bottom overlap seam (y=9)
    px(img, 2, 9, C("brick", 3))
    hline(img, 3, 16, 9, C("brick", 1))
    px(img, 17, 9, C("brick", 1))

    # Plump lower saddlebag pouch beneath the closed flap (y=10..12)
    hline(img, 2, 8, 10, C("brick", 4))
    hline(img, 9, 12, 10, C("brick", 3))
    hline(img, 13, 15, 10, C("brick", 2))
    hline(img, 16, 17, 10, C("brick", 1))

    hline(img, 2, 8, 11, C("brick", 3))
    hline(img, 9, 14, 11, C("brick", 2))
    hline(img, 15, 17, 11, C("brick", 1))

    hline(img, 3, 8, 12, C("brick", 2))
    hline(img, 9, 16, 12, C("brick", 1))

    # Two dark brown leather straps wrapping over the closed flap (x=5..6 and x=13..14)
    px(img, 5, 2, C("wood", 0))
    px(img, 6, 2, C("wood", 0))
    px(img, 13, 2, C("wood", 0))
    px(img, 14, 2, C("wood", 0))

    for yy in (3, 4, 5):
        px(img, 5, yy, C("wood", 5))
        px(img, 6, yy, C("wood", 3))
        px(img, 13, yy, C("wood", 4))
        px(img, 14, yy, C("wood", 2))

    px(img, 5, 6, C("wood", 6))
    px(img, 6, 6, C("wood", 4))
    px(img, 13, 6, C("wood", 5))
    px(img, 14, 6, C("wood", 3))

    px(img, 5, 7, C("wood", 4))
    px(img, 6, 7, C("wood", 2))
    px(img, 13, 7, C("wood", 3))
    px(img, 14, 7, C("wood", 1))

    # Brass buckles clamping the flap closed across y=8..10
    # Left buckle (x=4..7, y=8..10)
    px(img, 4, 8, C("yellow", 5))
    px(img, 5, 8, C("yellow", 4))
    px(img, 6, 8, C("yellow", 4))
    px(img, 7, 8, C("yellow", 2))
    px(img, 4, 9, C("yellow", 4))
    px(img, 5, 9, C("yellow", 5))
    px(img, 6, 9, C("wood", 1))
    px(img, 7, 9, C("yellow", 2))
    px(img, 4, 10, C("yellow", 3))
    px(img, 5, 10, C("yellow", 2))
    px(img, 6, 10, C("yellow", 2))
    px(img, 7, 10, C("yellow", 0))

    # Right buckle (x=12..15, y=8..10)
    px(img, 12, 8, C("yellow", 5))
    px(img, 13, 8, C("yellow", 4))
    px(img, 14, 8, C("yellow", 3))
    px(img, 15, 8, C("yellow", 1))
    px(img, 12, 9, C("yellow", 4))
    px(img, 13, 9, C("yellow", 4))
    px(img, 14, 9, C("wood", 1))
    px(img, 15, 9, C("yellow", 1))
    px(img, 12, 10, C("yellow", 3))
    px(img, 13, 10, C("yellow", 2))
    px(img, 14, 10, C("yellow", 1))
    px(img, 15, 10, C("yellow", 0))

    # Strap tails extending below the buckles onto the lower front face (y=11..12)
    px(img, 5, 11, C("wood", 3))
    px(img, 6, 11, C("wood", 1))
    px(img, 5, 12, C("wood", 0))
    px(img, 6, 12, C("wood", 0))

    px(img, 13, 11, C("wood", 2))
    px(img, 14, 11, C("wood", 1))
    px(img, 13, 12, C("wood", 0))
    px(img, 14, 12, C("wood", 0))

    # --- Three White Chalk Sticks Lying on the Ground Beside the Bag ---

    # Chalk Stick 1: horizontal rectangular stick at upper right (x=21..29, y=2..6)
    hline(img, 22, 28, 7, C("pavement", 0))
    px(img, 29, 7, C("pavement", 1))
    px(img, 29, 6, C("pavement", 0))

    hline(img, 22, 28, 2, C("white", 0))
    vline(img, 21, 3, 5, C("white", 0))
    vline(img, 29, 3, 5, C("white", 0))
    hline(img, 22, 28, 6, C("white", 0))

    hline(img, 22, 26, 3, C("white", 6))
    px(img, 27, 3, C("white", 5))
    px(img, 28, 3, C("white", 3))

    hline(img, 22, 26, 4, C("white", 5))
    px(img, 27, 4, C("white", 4))
    px(img, 28, 4, C("white", 2))

    hline(img, 22, 26, 5, C("white", 3))
    px(img, 27, 5, C("white", 2))
    px(img, 28, 5, C("white", 1))

    # Chalk Stick 2: north-south stick lying beside the lower-right corner (x=20..23, y=8..14)
    hline(img, 21, 23, 15, C("pavement", 0))
    px(img, 23, 14, C("pavement", 0))

    hline(img, 21, 22, 8, C("white", 0))
    vline(img, 20, 9, 13, C("white", 0))
    vline(img, 23, 9, 13, C("white", 0))
    hline(img, 21, 22, 14, C("white", 0))

    vline(img, 21, 9, 11, C("white", 6))
    vline(img, 22, 9, 11, C("white", 5))
    px(img, 21, 12, C("white", 4))
    px(img, 22, 12, C("white", 3))
    px(img, 21, 13, C("white", 3))
    px(img, 22, 13, C("white", 2))

    # Chalk Stick 3: shorter horizontal chalk stick at bottom right (x=25..30, y=9..13)
    hline(img, 26, 29, 14, C("pavement", 0))
    px(img, 30, 14, C("pavement", 1))
    px(img, 30, 13, C("pavement", 0))

    hline(img, 26, 29, 9, C("white", 0))
    vline(img, 25, 10, 12, C("white", 0))
    vline(img, 30, 10, 12, C("white", 0))
    hline(img, 26, 29, 13, C("white", 0))

    hline(img, 26, 28, 10, C("white", 6))
    px(img, 29, 10, C("white", 3))

    hline(img, 26, 27, 11, C("white", 5))
    px(img, 28, 11, C("white", 4))
    px(img, 29, 11, C("white", 2))

    hline(img, 26, 27, 12, C("white", 3))
    px(img, 28, 12, C("white", 2))
    px(img, 29, 12, C("white", 1))

    return img


def draw_miners_padded_crawl_board():
    """Draw a flat oak wooden creeper board elevated on four small caster wheels
    in 3/4 top-down view, with two rust-leather elbow cushions and a short pull rope."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ground contact shadow underneath wheels and elevated board (leaving y=12..13 air gap)
    px(img, 3, 14, C("pavement", 1))
    hline(img, 4, 10, 14, C("pavement", 0))
    hline(img, 11, 16, 14, C("pavement", 1))
    hline(img, 17, 22, 14, C("pavement", 0))
    hline(img, 5, 6, 15, C("pavement", 0))
    hline(img, 18, 19, 15, C("pavement", 0))

    # --- Flat Oak Wooden Board (x=1..23, y=2..11) ---
    # Material-matched dark outline (cedar[0])
    hline(img, 3, 20, 2, C("cedar", 0))
    px(img, 2, 3, C("cedar", 0))
    hline(img, 21, 22, 3, C("cedar", 0))
    vline(img, 1, 4, 8, C("cedar", 0))
    vline(img, 23, 4, 9, C("cedar", 0))
    px(img, 2, 9, C("cedar", 0))
    px(img, 2, 10, C("cedar", 0))
    px(img, 22, 10, C("cedar", 0))
    hline(img, 3, 21, 11, C("cedar", 0))

    # Top plane of the golden oak deck (y=3..9)
    hline(img, 3, 14, 3, C("cedar", 6))
    hline(img, 15, 20, 3, C("cedar", 5))
    draw.rectangle([2, 4, 18, 8], fill=C("cedar", 5))
    draw.rectangle([19, 4, 22, 8], fill=C("cedar", 4))

    # Plank join groove and subtle wood grain across exposed right deck
    hline(img, 12, 22, 6, C("cedar", 3))
    px(img, 14, 4, C("cedar", 4))
    px(img, 15, 4, C("cedar", 4))
    px(img, 13, 8, C("cedar", 4))
    px(img, 14, 8, C("cedar", 4))

    # Recessed steel caster mounting bolts on the right end of the deck
    px(img, 18, 4, C("steel", 5))
    px(img, 19, 4, C("steel", 3))
    px(img, 18, 8, C("steel", 5))
    px(img, 19, 8, C("steel", 3))

    # Front top bevel highlight (y=9) and shaded vertical front plank face (y=10)
    hline(img, 3, 18, 9, C("cedar", 6))
    hline(img, 19, 21, 9, C("cedar", 5))
    px(img, 22, 9, C("cedar", 3))

    hline(img, 3, 14, 10, C("cedar", 3))
    hline(img, 15, 20, 10, C("cedar", 2))
    px(img, 21, 10, C("cedar", 1))
    px(img, 8, 10, C("cedar", 2))
    px(img, 13, 10, C("cedar", 2))

    # --- Two Padded Leather Elbow Cushions on the Left Half (x=3..11) ---
    # Separated at y=5 by exposed golden oak wood so both pads read distinctly
    for y_top in (1, 6):
        hline(img, 4, 10, y_top, C("brick", 0))

        px(img, 3, y_top + 1, C("brick", 0))
        hline(img, 4, 7, y_top + 1, C("brick", 6))
        hline(img, 8, 9, y_top + 1, C("brick", 5))
        px(img, 10, y_top + 1, C("brick", 4))
        px(img, 11, y_top + 1, C("brick", 0))

        px(img, 3, y_top + 2, C("brick", 0))
        hline(img, 4, 7, y_top + 2, C("brick", 4))
        hline(img, 8, 9, y_top + 2, C("brick", 3))
        px(img, 10, y_top + 2, C("brick", 2))
        px(img, 11, y_top + 2, C("brick", 0))

        hline(img, 4, 10, y_top + 3, C("brick", 0))
        px(img, 11, y_top + 3, C("cedar", 3))

    # --- Four Small Caster Wheels Underneath the Board ---
    # Far-left caster wheel peeking from behind in shadow (x=8..10, y=12..13)
    px(img, 8, 12, C("steel", 1))
    px(img, 9, 12, C("steel", 3))
    px(img, 10, 12, C("asphalt", 0))
    px(img, 8, 13, C("asphalt", 0))
    px(img, 9, 13, C("asphalt", 2))
    px(img, 10, 13, C("asphalt", 0))

    # Far-right caster wheel tucked under the tapered nose (x=21..23, y=11..13)
    px(img, 22, 11, C("steel", 3))
    px(img, 23, 11, C("steel", 0))
    px(img, 21, 12, C("asphalt", 0))
    px(img, 22, 12, C("asphalt", 2))
    px(img, 23, 12, C("asphalt", 0))
    px(img, 21, 13, C("pavement", 0))
    px(img, 22, 13, C("asphalt", 0))
    px(img, 23, 13, C("pavement", 0))

    # Near-left steel swivel caster and dark wheel (x=4..7, y=11..14)
    for x0 in (4, 17):
        px(img, x0, 11, C("steel", 0))
        px(img, x0 + 1, 11, C("steel", 6))
        px(img, x0 + 2, 11, C("steel", 4))
        px(img, x0 + 3, 11, C("steel", 0))

        px(img, x0, 12, C("steel", 0))
        px(img, x0 + 1, 12, C("steel", 5))
        px(img, x0 + 2, 12, C("asphalt", 3))
        px(img, x0 + 3, 12, C("asphalt", 0))

        px(img, x0, 13, C("asphalt", 0))
        px(img, x0 + 1, 13, C("steel", 4))
        px(img, x0 + 2, 13, C("asphalt", 2))
        px(img, x0 + 3, 13, C("asphalt", 0))

        px(img, x0 + 1, 14, C("asphalt", 0))
        px(img, x0 + 2, 14, C("asphalt", 0))

    # --- Steel Nose Eye-Bracket and Short Braided Pull Rope (x=23..30, y=5..14) ---
    px(img, 23, 6, C("steel", 4))
    px(img, 23, 7, C("steel", 2))
    px(img, 24, 5, C("steel", 0))
    px(img, 25, 5, C("steel", 0))
    px(img, 24, 6, C("steel", 6))
    px(img, 25, 6, C("steel", 4))
    px(img, 24, 7, C("steel", 1))
    px(img, 24, 8, C("steel", 0))

    # Ground shadow beneath resting rope end
    px(img, 27, 14, C("pavement", 0))
    px(img, 28, 14, C("pavement", 0))
    px(img, 29, 14, C("pavement", 1))
    px(img, 30, 13, C("pavement", 0))

    # Short twisted hemp pull rope curving down to a knotted grip on the ground
    px(img, 26, 6, C("straw", 0))

    px(img, 25, 7, C("straw", 5))
    px(img, 26, 7, C("straw", 3))
    px(img, 27, 7, C("straw", 0))

    px(img, 25, 8, C("straw", 0))
    px(img, 26, 8, C("straw", 5))
    px(img, 27, 8, C("straw", 4))
    px(img, 28, 8, C("straw", 0))

    px(img, 26, 9, C("straw", 0))
    px(img, 27, 9, C("straw", 3))
    px(img, 28, 9, C("straw", 5))
    px(img, 29, 9, C("straw", 0))

    px(img, 27, 10, C("straw", 0))
    px(img, 28, 10, C("straw", 4))
    px(img, 29, 10, C("straw", 2))
    px(img, 30, 10, C("straw", 0))

    px(img, 27, 11, C("straw", 0))
    px(img, 28, 11, C("straw", 5))
    px(img, 29, 11, C("straw", 4))
    px(img, 30, 11, C("straw", 0))

    px(img, 26, 12, C("straw", 0))
    px(img, 27, 12, C("straw", 4))
    px(img, 28, 12, C("straw", 5))
    px(img, 29, 12, C("straw", 3))
    px(img, 30, 12, C("straw", 0))

    px(img, 26, 13, C("straw", 0))
    px(img, 27, 13, C("straw", 2))
    px(img, 28, 13, C("straw", 1))
    px(img, 29, 13, C("straw", 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-chalk-saddlebag", (32, 16), draw_cave_chalk_saddlebag()),
        ("fa-miners-padded-crawl-board", (32, 16), draw_miners_padded_crawl_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()