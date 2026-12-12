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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def px(img, x, y, c):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img, x, y0, y1, c):
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


def validate_sprite(img, expected_size, sprite_id):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def draw_crossed_sledgeheads():
    """Draw 32x16 sprite: two heavy blue-gray iron sledgehammer heads crossed on a wooden block."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # --- 1. Ground contact shadow under wooden block ---
    hline(img, 3, 29, 15, col("ink", 0))
    px(img, 29, 14, col("ink", 0))
    vline(img, 30, 13, 14, col("asphalt", 0))

    # --- 2. Heavy wooden block (3/4 top-down) ---
    # Outlines in wood[0]
    hline(img, 3, 27, 4, col("wood", 0))
    px(img, 2, 5, col("wood", 0))
    px(img, 28, 5, col("wood", 0))
    vline(img, 1, 6, 13, col("wood", 0))
    vline(img, 29, 6, 13, col("wood", 0))
    hline(img, 2, 28, 14, col("wood", 0))

    # Top plane of wooden block (warm tan cedar/wood for crisp contrast with blue-gray iron)
    hline(img, 3, 14, 5, col("cedar", 6))
    hline(img, 15, 27, 5, col("cedar", 5))
    rect(img, 2, 6, 20, 10, col("cedar", 5))
    rect(img, 21, 6, 28, 10, col("cedar", 4))
    vline(img, 2, 6, 10, col("cedar", 6))

    # Subtle wood top grain lines
    hline(img, 3, 7, 7, col("cedar", 4))
    hline(img, 3, 11, 9, col("cedar", 4))
    hline(img, 23, 27, 8, col("wood", 6))
    hline(img, 22, 27, 10, col("wood", 6))

    # Front-top bevel of wooden block
    hline(img, 2, 15, 11, col("cedar", 6))
    hline(img, 16, 28, 11, col("cedar", 4))

    # Front face of wooden block (depth & grain)
    hline(img, 2, 14, 12, col("wood", 4))
    hline(img, 15, 24, 12, col("wood", 3))
    hline(img, 25, 28, 12, col("wood", 2))
    px(img, 2, 12, col("wood", 5))

    hline(img, 2, 10, 13, col("wood", 3))
    hline(img, 11, 23, 13, col("wood", 2))
    hline(img, 24, 28, 13, col("wood", 1))

    # Vertical wood-grain checks on front face
    px(img, 6, 12, col("wood", 2))
    px(img, 6, 13, col("wood", 1))
    vline(img, 13, 12, 13, col("wood", 1))
    vline(img, 22, 12, 13, col("wood", 1))

    # --- 3. Lower Iron Sledgehammer Head (Head 1: horizontal thick block, x=5..26, y=2..9) ---
    # Contact shadow on wooden block top
    hline(img, 6, 25, 10, col("wood", 2))
    px(img, 5, 9, col("wood", 3))
    px(img, 26, 9, col("wood", 3))

    # Outer dark iron outline (kawara[0])
    hline(img, 6, 25, 2, col("kawara", 0))
    hline(img, 6, 25, 9, col("kawara", 0))
    vline(img, 5, 3, 8, col("kawara", 0))
    vline(img, 26, 3, 8, col("kawara", 0))

    # Blue-gray top surface (y=3..6)
    hline(img, 7, 24, 3, col("tile", 5))
    rect(img, 7, 4, 24, 5, col("tile", 4))
    hline(img, 7, 15, 6, col("tile", 5))
    hline(img, 16, 24, 6, col("tile", 4))

    # Front vertical face of Head 1 (y=7..8)
    hline(img, 7, 15, 7, col("tile", 3))
    hline(img, 16, 24, 7, col("kawara", 3))
    hline(img, 7, 24, 8, col("kawara", 2))

    # Subtle forged waist/neck lines defining thick striking ends
    px(img, 8, 3, col("tile", 4))
    vline(img, 8, 4, 5, col("tile", 3))
    vline(img, 8, 7, 8, col("kawara", 2))
    px(img, 23, 3, col("tile", 4))
    vline(img, 23, 4, 5, col("tile", 3))
    vline(img, 23, 7, 8, col("kawara", 2))

    # Bright bevel around Head 1's left blunt striking end (x=6..7)
    vline(img, 6, 3, 6, col("steel", 6))
    vline(img, 6, 7, 8, col("tile", 6))
    px(img, 7, 3, col("steel", 6))
    px(img, 7, 6, col("steel", 6))

    # Bright bevel around Head 1's right blunt striking end (x=24..25)
    vline(img, 25, 3, 5, col("steel", 6))
    vline(img, 25, 6, 7, col("tile", 6))
    px(img, 25, 8, col("tile", 5))
    px(img, 24, 3, col("tile", 6))
    px(img, 24, 6, col("tile", 5))

    # Square handle hole #1 in Head 1's blue-gray top (2x2 at x=11..12, y=4..5)
    px(img, 11, 4, col("ink", 0))
    px(img, 12, 4, col("ink", 0))
    px(img, 11, 5, col("ink", 0))
    px(img, 12, 5, col("kawara", 1))
    # Hole #1 bevel rim highlights
    vline(img, 10, 4, 5, col("tile", 3))
    vline(img, 13, 4, 5, col("tile", 5))
    hline(img, 11, 12, 6, col("steel", 6))

    # --- 4. Upper Iron Sledgehammer Head (Head 2: crosswise thick block resting over Head 1) ---
    # Cast shadows from Head 2 onto Head 1 and wooden block
    vline(img, 15, 3, 8, col("kawara", 1))
    vline(img, 14, 7, 8, col("kawara", 1))
    vline(img, 23, 3, 8, col("kawara", 1))
    vline(img, 22, 7, 8, col("kawara", 1))
    px(img, 14, 10, col("wood", 2))
    px(img, 20, 11, col("wood", 2))
    px(img, 21, 10, col("wood", 2))

    # Row y=0: back outline of Head 2
    hline(img, 18, 22, 0, col("kawara", 0))

    # Row y=1: bright bevel around back blunt striking end
    px(img, 17, 1, col("kawara", 0))
    hline(img, 18, 21, 1, col("steel", 6))
    px(img, 22, 1, col("tile", 6))
    px(img, 23, 1, col("kawara", 0))

    # Row y=2: back top face & neck transition
    px(img, 16, 2, col("kawara", 0))
    px(img, 17, 2, col("tile", 6))
    hline(img, 18, 20, 2, col("tile", 5))
    px(img, 21, 2, col("tile", 3))
    px(img, 22, 2, col("kawara", 2))
    px(img, 23, 2, col("kawara", 0))

    # Rows y=3..4: middle barrel & Square Handle Hole #2 (2x2 at x=18..19, y=3..4)
    for ry in (3, 4):
        px(img, 16, ry, col("kawara", 0))
        px(img, 17, ry, col("tile", 5))
        px(img, 20, ry, col("tile", 4))
        px(img, 21, ry, col("kawara", 2))
        px(img, 22, ry, col("kawara", 0))
    px(img, 18, 3, col("ink", 0))
    px(img, 19, 3, col("ink", 0))
    px(img, 18, 4, col("ink", 0))
    px(img, 19, 4, col("kawara", 1))

    # Row y=5: lower catch-light rim of Square Handle Hole #2
    px(img, 15, 5, col("kawara", 0))
    px(img, 16, 5, col("tile", 5))
    px(img, 17, 5, col("tile", 4))
    hline(img, 18, 19, 5, col("steel", 6))
    px(img, 20, 5, col("tile", 4))
    px(img, 21, 5, col("kawara", 2))
    px(img, 22, 5, col("kawara", 0))

    # Row y=6: subtle forged neck before front blunt striking head
    px(img, 15, 6, col("kawara", 0))
    px(img, 16, 6, col("tile", 5))
    hline(img, 17, 19, 6, col("tile", 3))
    px(img, 20, 6, col("kawara", 3))
    px(img, 21, 6, col("kawara", 0))

    # Row y=7: bright top bevel around front blunt striking end
    px(img, 14, 7, col("kawara", 0))
    hline(img, 15, 19, 7, col("steel", 6))
    px(img, 20, 7, col("tile", 5))
    px(img, 21, 7, col("kawara", 0))

    # Rows y=8..9: flat blunt front striking face framed by bright bevels
    px(img, 14, 8, col("kawara", 0))
    px(img, 15, 8, col("steel", 6))
    px(img, 16, 8, col("kawara", 5))
    px(img, 17, 8, col("tile", 3))
    px(img, 18, 8, col("kawara", 3))
    px(img, 19, 8, col("tile", 5))
    px(img, 20, 8, col("kawara", 2))
    px(img, 21, 8, col("kawara", 0))

    px(img, 14, 9, col("kawara", 0))
    px(img, 15, 9, col("tile", 6))
    px(img, 16, 9, col("tile", 3))
    hline(img, 17, 18, 9, col("kawara", 3))
    px(img, 19, 9, col("tile", 4))
    px(img, 20, 9, col("kawara", 2))
    px(img, 21, 9, col("kawara", 0))

    # Row y=10: lower bevel of front blunt striking end
    px(img, 14, 10, col("kawara", 0))
    px(img, 15, 10, col("tile", 5))
    hline(img, 16, 17, 10, col("tile", 4))
    hline(img, 18, 19, 10, col("kawara", 4))
    px(img, 20, 10, col("kawara", 0))

    # Row y=11: front bottom outline of Head 2
    hline(img, 15, 19, 11, col("kawara", 0))

    return img


def draw_copper_helmet_plumestand():
    """Draw 32x48 sprite: wrought-iron stool with upside-down crested copper helmet seat,
    black leather cushion, and yellow feather plume draped across the seat."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # --- 1. Wrought-Iron Stool Base: Rear Legs & Back Stretcher Hoop (y=28..41) ---
    # Rear contact shadows
    hline(img, 8, 11, 40, col("ink", 0))
    hline(img, 9, 10, 41, col("asphalt", 0))
    hline(img, 20, 23, 40, col("ink", 0))
    hline(img, 21, 22, 41, col("asphalt", 0))

    # Rear-left iron leg
    for ry in range(28, 38):
        lx = 10 if ry < 33 else 9
        px(img, lx, ry, col("steel", 0))
        px(img, lx + 1, ry, col("steel", 2))
        px(img, lx + 2, ry, col("steel", 0))
    # Rear-left foot
    rect(img, 8, 38, 11, 39, col("steel", 0))
    px(img, 9, 38, col("steel", 2))
    px(img, 10, 38, col("steel", 1))

    # Rear-right iron leg
    for ry in range(28, 38):
        rx = 19 if ry < 33 else 20
        px(img, rx, ry, col("steel", 0))
        px(img, rx + 1, ry, col("steel", 1))
        px(img, rx + 2, ry, col("steel", 0))
    # Rear-right foot
    rect(img, 20, 38, 23, 39, col("steel", 0))
    px(img, 21, 38, col("steel", 2))
    px(img, 22, 38, col("steel", 1))

    # Back arc of 3D iron stretcher ring (y=32..34)
    hline(img, 11, 20, 32, col("steel", 0))
    hline(img, 11, 15, 33, col("steel", 2))
    hline(img, 16, 20, 33, col("steel", 1))
    hline(img, 11, 20, 34, col("steel", 0))

    # --- 2. Wrought-Iron Stool Base: Front Legs, Stretcher Ring & Splayed Front Feet ---
    # Contact shadows under front splayed iron feet
    hline(img, 3, 9, 45, col("ink", 0))
    hline(img, 4, 8, 46, col("asphalt", 0))
    px(img, 10, 44, col("ink", 0))

    hline(img, 22, 28, 45, col("ink", 0))
    hline(img, 23, 27, 46, col("asphalt", 0))
    px(img, 21, 44, col("ink", 0))

    # Front-left forged iron leg shaft (y=27..40)
    for ry in range(27, 41):
        if ry <= 30:
            lx = 8
        elif ry <= 35:
            lx = 7
        else:
            lx = 6
        px(img, lx, ry, col("steel", 0))
        px(img, lx + 1, ry, col("steel", 5) if ry < 36 else col("steel", 4))
        px(img, lx + 2, ry, col("steel", 3))
        px(img, lx + 3, ry, col("steel", 0))

    # Front-left splayed scrolled iron foot (y=41..44, x=2..9)
    px(img, 5, 41, col("steel", 0))
    px(img, 6, 41, col("steel", 5))
    px(img, 7, 41, col("steel", 3))
    px(img, 8, 41, col("steel", 2))
    px(img, 9, 41, col("steel", 0))

    hline(img, 3, 4, 42, col("steel", 0))
    px(img, 5, 42, col("steel", 6))
    px(img, 6, 42, col("steel", 5))
    hline(img, 7, 8, 42, col("steel", 3))
    px(img, 9, 42, col("steel", 0))

    px(img, 2, 43, col("steel", 0))
    px(img, 3, 43, col("steel", 5))
    px(img, 4, 43, col("steel", 4))
    hline(img, 5, 7, 43, col("steel", 3))
    px(img, 8, 43, col("steel", 2))
    px(img, 9, 43, col("steel", 0))

    hline(img, 3, 8, 44, col("steel", 0))

    # Front-right forged iron leg shaft (y=27..40)
    for ry in range(27, 41):
        if ry <= 30:
            rx = 20
        elif ry <= 35:
            rx = 21
        else:
            rx = 22
        px(img, rx, ry, col("steel", 0))
        px(img, rx + 1, ry, col("steel", 4) if ry < 35 else col("steel", 3))
        px(img, rx + 2, ry, col("steel", 2))
        px(img, rx + 3, ry, col("steel", 0))

    # Front-right splayed scrolled iron foot (y=41..44, x=22..29)
    px(img, 22, 41, col("steel", 0))
    px(img, 23, 41, col("steel", 4))
    px(img, 24, 41, col("steel", 2))
    px(img, 25, 41, col("steel", 1))
    px(img, 26, 41, col("steel", 0))

    px(img, 22, 42, col("steel", 0))
    px(img, 23, 42, col("steel", 3))
    px(img, 24, 42, col("steel", 2))
    px(img, 25, 42, col("steel", 4))
    px(img, 26, 42, col("steel", 3))
    hline(img, 27, 28, 42, col("steel", 0))

    px(img, 22, 43, col("steel", 0))
    px(img, 23, 43, col("steel", 2))
    hline(img, 24, 26, 43, col("steel", 2))
    px(img, 27, 43, col("steel", 3))
    px(img, 28, 43, col("steel", 2))
    px(img, 29, 43, col("steel", 0))

    hline(img, 23, 28, 44, col("steel", 0))

    # Front arc of 3D iron stretcher ring (y=35..38, leaving transparent gap at y=35)
    px(img, 10, 35, col("steel", 0))
    px(img, 9, 35, col("steel", 4))
    px(img, 21, 35, col("steel", 0))
    px(img, 22, 35, col("steel", 3))

    hline(img, 11, 20, 36, col("steel", 0))
    hline(img, 10, 13, 37, col("steel", 5))
    hline(img, 14, 17, 37, col("steel", 4))
    hline(img, 18, 21, 37, col("steel", 2))
    px(img, 9, 37, col("steel", 0))
    px(img, 22, 37, col("steel", 0))
    hline(img, 10, 21, 38, col("steel", 0))

    # Upper forged iron cradle ring holding the upside-down helmet bowl (y=25..28)
    hline(img, 8, 23, 25, col("steel", 0))
    px(img, 8, 26, col("steel", 0))
    hline(img, 9, 12, 26, col("steel", 5))
    hline(img, 13, 17, 26, col("steel", 4))
    hline(img, 18, 22, 26, col("steel", 2))
    px(img, 23, 26, col("steel", 0))

    px(img, 9, 27, col("steel", 0))
    hline(img, 10, 13, 27, col("steel", 4))
    hline(img, 14, 18, 27, col("steel", 3))
    hline(img, 19, 21, 27, col("steel", 1))
    px(img, 22, 27, col("steel", 0))
    hline(img, 10, 21, 28, col("steel", 0))

    # --- 3. Broad Copper Helmet Crest & Stepped Brass Ridge (y=2..11) ---
    # Stepped brass ridge along top (3 distinct stepped tiers in straw brass ramp)
    # Tier 3 (top center step)
    hline(img, 12, 19, 2, col("straw", 0))
    px(img, 12, 3, col("straw", 0))
    hline(img, 13, 15, 3, col("straw", 5))
    hline(img, 16, 18, 3, col("straw", 4))
    px(img, 19, 3, col("straw", 0))

    # Tier 2 (middle step)
    hline(img, 9, 11, 4, col("straw", 0))
    px(img, 12, 4, col("straw", 5))
    hline(img, 13, 16, 4, col("straw", 4))
    hline(img, 17, 19, 4, col("straw", 3))
    hline(img, 20, 22, 4, col("straw", 0))

    px(img, 9, 5, col("straw", 0))
    hline(img, 10, 12, 5, col("straw", 5))
    hline(img, 13, 16, 5, col("straw", 3))
    hline(img, 17, 21, 5, col("straw", 2))
    px(img, 22, 5, col("straw", 0))

    # Tier 1 (outer step & brass seam)
    hline(img, 6, 8, 6, col("straw", 0))
    hline(img, 9, 11, 6, col("straw", 4))
    hline(img, 12, 19, 6, col("straw", 0))
    hline(img, 20, 22, 6, col("straw", 2))
    hline(img, 23, 25, 6, col("straw", 0))

    px(img, 6, 7, col("straw", 0))
    hline(img, 7, 9, 7, col("straw", 5))
    hline(img, 22, 24, 7, col("straw", 2))
    px(img, 25, 7, col("straw", 0))
    hline(img, 7, 9, 8, col("straw", 0))
    hline(img, 22, 24, 8, col("straw", 0))

    # Broad copper helmet crest wall rising behind the leather seat (y=7..11)
    hline(img, 10, 13, 7, col("orange", 2))
    hline(img, 14, 18, 7, col("orange", 3))
    hline(img, 19, 21, 7, col("brick", 4))

    px(img, 5, 8, col("orange", 0))
    px(img, 6, 8, col("orange", 4))
    hline(img, 10, 13, 8, col("orange", 2))
    hline(img, 14, 19, 8, col("orange", 3))
    hline(img, 20, 21, 8, col("orange", 2))
    px(img, 25, 8, col("orange", 2))
    px(img, 26, 8, col("orange", 0))

    for ry in (9, 10):
        px(img, 4, ry, col("orange", 0))
        px(img, 5, ry, col("orange", 5))
        px(img, 6, ry, col("orange", 4))
        hline(img, 7, 24, ry, col("orange", 3))
        px(img, 25, ry, col("orange", 2))
        px(img, 26, ry, col("orange", 1))
        px(img, 27, ry, col("orange", 0))

    # --- 4. Upside-Down Copper Helmet Bowl (y=11..25) ---
    bowl_spans = {
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (10, 21),
    }

    for ry, (x0, x1) in bowl_spans.items():
        px(img, x0, ry, col("orange", 0))
        px(img, x1, ry, col("orange", 0))
        width = x1 - x0 - 1
        for ix in range(x0 + 1, x1):
            t = (ix - (x0 + 1)) / max(1, width - 1)
            if t < 0.16:
                c = col("orange", 4)
            elif t < 0.34:
                c = col("orange", 5) if 18 <= ry <= 21 else col("orange", 4)
            elif t < 0.56:
                c = col("brick", 6) if ry <= 20 else col("orange", 3)
            elif t < 0.76:
                c = col("orange", 3) if ry <= 18 else col("orange", 2)
            elif t < 0.90:
                c = col("orange", 1)
            else:
                c = col("brick", 2)
            px(img, ix, ry, c)

    # Central underside brass crest keel on lower inverted dome (single vertical strip, zero face cues)
    for ry in range(19, 26):
        px(img, 14, ry, col("orange", 2))
        px(img, 15, ry, col("straw", 4) if ry < 23 else col("straw", 3))
        px(img, 16, ry, col("straw", 2))
        px(img, 17, ry, col("orange", 1))

    # --- 5. Black Leather Seat Cushion (3/4 oval top plane inside open helmet mouth, y=9..16) ---
    seat_spans = {
        9: (10, 21),
        10: (7, 24),
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (7, 24),
        16: (10, 21),
    }
    for ry, (sx0, sx1) in seat_spans.items():
        for sx in range(sx0, sx1 + 1):
            if ry == 9 or ry == 16 or sx == sx0 or sx == sx1:
                px(img, sx, ry, col("ink", 0))
            else:
                # Top-left lit curved black leather cushion shading
                if sx <= 13 and 10 <= ry <= 13:
                    px(img, sx, ry, col("asphalt", 3))
                elif sx <= 18 and ry <= 14:
                    px(img, sx, ry, col("asphalt", 2))
                else:
                    px(img, sx, ry, col("asphalt", 1))

    # Leather specular sheen & diagonal upholstery stitch line on visible left half
    hline(img, 8, 11, 11, col("asphalt", 4))
    hline(img, 7, 10, 12, col("asphalt", 4))
    px(img, 10, 14, col("asphalt", 0))
    px(img, 11, 14, col("asphalt", 0))
    px(img, 12, 15, col("asphalt", 0))

    # Rolled front copper rim of upside-down helmet wrapping in front of the leather seat
    rim_front = [
        (4, 14), (4, 15),
        (5, 15), (6, 15),
        (6, 16), (7, 16), (8, 16), (9, 16),
        (10, 17), (11, 17), (12, 17), (13, 17), (14, 17), (15, 17),
        (16, 17), (17, 17), (18, 17), (19, 17), (20, 17), (21, 17),
        (22, 16), (23, 16), (24, 16), (25, 16),
        (26, 15), (27, 15), (27, 14),
    ]
    for rx, ry in rim_front:
        if rx <= 14:
            rc = col("orange", 5)
        elif rx <= 21:
            rc = col("orange", 4)
        else:
            rc = col("orange", 3)
        px(img, rx, ry, rc)
        # Rim underside crease separating rolled lip from inverted dome
        if ry + 1 <= 24:
            px(img, rx, ry + 1, col("orange", 1) if rx > 16 else col("orange", 2))

    # --- 6. Yellow Plume of Feathers Lying Diagonally Across the Seat (x=8..29, y=9..20) ---
    # Cast shadow of plume onto black leather cushion & right copper rim
    hline(img, 10, 21, 15, col("ink", 0))
    hline(img, 14, 20, 16, col("ink", 0))
    px(img, 23, 17, col("orange", 0))
    px(img, 24, 18, col("orange", 0))
    px(img, 25, 19, col("orange", 0))
    px(img, 26, 20, col("orange", 0))

    # Quill stem clasp on left side of seat (x=8..10, y=12..13)
    px(img, 8, 12, col("straw", 0))
    px(img, 8, 13, col("straw", 0))
    px(img, 9, 12, col("straw", 5))
    px(img, 9, 13, col("straw", 2))
    px(img, 10, 12, col("straw", 4))

    # Layered feather body rows with notched feather-barb silhouette (yellow[0] outline)
    plume_rows = {
        9: (16, 19),
        10: (11, 22),
        11: (10, 24),
        12: (10, 25),
        13: (10, 26),
        14: (11, 27),
        15: (14, 28),
        16: (19, 28),
        17: (22, 29),
        18: (24, 29),
        19: (25, 29),
        20: (27, 28),
    }

    for ry, (px0, px1) in plume_rows.items():
        for fx in range(px0, px1 + 1):
            is_edge = (
                fx == px0
                or fx == px1
                or (ry - 1 not in plume_rows or not (plume_rows[ry - 1][0] <= fx <= plume_rows[ry - 1][1]))
                or (ry + 1 not in plume_rows or not (plume_rows[ry + 1][0] <= fx <= plume_rows[ry + 1][1]))
            )
            if is_edge:
                px(img, fx, ry, col("yellow", 0))
            else:
                px(img, fx, ry, col("yellow", 3))

    # Feather barb notches along top & bottom edges so individual feather tufts read clearly
    px(img, 15, 10, col("yellow", 0))
    px(img, 20, 10, col("yellow", 0))
    px(img, 24, 11, col("yellow", 0))
    px(img, 15, 14, col("yellow", 0))
    px(img, 20, 15, col("yellow", 0))

    # Upper lit feather barbs (yellow[4..5])
    hline(img, 12, 14, 11, col("yellow", 4))
    hline(img, 16, 19, 10, col("yellow", 5))
    hline(img, 16, 19, 11, col("yellow", 4))
    hline(img, 21, 23, 11, col("yellow", 4))
    hline(img, 21, 24, 12, col("yellow", 4))
    hline(img, 24, 25, 13, col("yellow", 4))
    hline(img, 25, 26, 14, col("yellow", 4))

    # Diagonal barb texture ticks
    px(img, 15, 11, col("yellow", 3))
    px(img, 19, 11, col("yellow", 3))
    px(img, 23, 12, col("yellow", 3))

    # Lower shaded feather barbs (yellow[2] and yellow[1])
    hline(img, 12, 14, 13, col("yellow", 2))
    hline(img, 16, 19, 14, col("yellow", 2))
    hline(img, 21, 23, 15, col("yellow", 2))
    px(img, 18, 14, col("yellow", 1))
    px(img, 22, 15, col("yellow", 1))
    hline(img, 23, 25, 16, col("yellow", 2))
    hline(img, 24, 26, 17, col("yellow", 2))
    hline(img, 25, 27, 18, col("yellow", 2))
    px(img, 26, 18, col("yellow", 1))
    px(img, 27, 19, col("yellow", 2))

    # Central curved bright feather spine (rachis)
    rachis = [
        (11, 12), (12, 12), (13, 12), (14, 12), (15, 12), (16, 12), (17, 12),
        (18, 13), (19, 13), (20, 13), (21, 13),
        (22, 14), (23, 14),
        (24, 15), (25, 15),
        (26, 16), (27, 17), (28, 18),
    ]
    for idx, (qx, qy) in enumerate(rachis):
        px(img, qx, qy, col("cream", 5) if 2 <= idx <= 6 else col("yellow", 5))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crossed-sledgeheads", (32, 16), draw_crossed_sledgeheads()),
        ("fa-copper-helmet-plumestand", (32, 48), draw_copper_helmet_plumestand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()