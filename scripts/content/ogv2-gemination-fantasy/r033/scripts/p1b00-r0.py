import os
import random
import sys
from PIL import Image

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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hammer_back_settle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    steel = PAL["steel"]
    oak = PAL["cha"]
    seat = PAL["darkwood"]

    # Soft opaque contact shadow on floor
    hline(img, 4, 13, 29, ink[1])
    hline(img, 5, 12, 29, ink[0])
    hline(img, 5, 12, 30, ink[1])

    hline(img, 34, 43, 29, ink[1])
    hline(img, 35, 42, 29, ink[0])
    hline(img, 35, 42, 30, ink[1])

    hline(img, 13, 34, 29, ink[0])
    hline(img, 14, 33, 30, ink[1])

    # Lower upright oak hammer handles & iron pommel ferrules (y=24..29)
    for x0 in (6, 36):
        for y in range(24, 27):
            px(img, x0 + 0, y, oak[0])
            px(img, x0 + 1, y, oak[5] if y != 25 else oak[3])
            px(img, x0 + 2, y, oak[6] if y != 25 else oak[4])
            px(img, x0 + 3, y, oak[4] if y != 25 else oak[2])
            px(img, x0 + 4, y, oak[2] if y != 25 else oak[1])
            px(img, x0 + 5, y, oak[0])
        # Flared iron hammer-grip pommel cap at base (y=27..29)
        fx = x0 - 1
        px(img, fx + 0, 27, steel[0])
        px(img, fx + 1, 27, steel[4])
        px(img, fx + 2, 27, steel[5])
        px(img, fx + 3, 27, steel[5])
        px(img, fx + 4, 27, steel[3])
        px(img, fx + 5, 27, steel[2])
        px(img, fx + 6, 27, steel[1])
        px(img, fx + 7, 27, steel[0])

        px(img, fx + 0, 28, steel[0])
        px(img, fx + 1, 28, steel[3])
        px(img, fx + 2, 28, steel[4])
        px(img, fx + 3, 28, steel[3])
        px(img, fx + 4, 28, steel[2])
        px(img, fx + 5, 28, steel[1])
        px(img, fx + 6, 28, steel[1])
        px(img, fx + 7, 28, steel[0])

        hline(img, fx + 1, fx + 6, 29, steel[0])

    # Oak support corbels under seat
    px(img, 12, 25, oak[4])
    px(img, 13, 25, oak[3])
    px(img, 14, 25, oak[0])
    px(img, 12, 26, oak[2])
    px(img, 13, 26, oak[0])

    px(img, 33, 25, oak[0])
    px(img, 34, 25, oak[4])
    px(img, 35, 25, oak[3])
    px(img, 34, 26, oak[0])
    px(img, 35, 26, oak[2])

    # Long dark seat (3/4 top plane y=16..21, front face y=22..24)
    hline(img, 3, 44, 16, seat[0])
    vline(img, 2, 17, 23, seat[0])
    vline(img, 45, 17, 23, seat[0])
    hline(img, 3, 44, 24, seat[0])

    # Top surface of dark seat planks
    hline(img, 3, 22, 17, seat[5])
    hline(img, 23, 44, 17, seat[4])
    hline(img, 3, 30, 18, seat[4])
    hline(img, 31, 44, 18, seat[3])
    # Plank groove across seat
    hline(img, 3, 44, 19, seat[1])
    hline(img, 3, 28, 20, seat[4])
    hline(img, 29, 44, 20, seat[3])
    # Wood grain details on top plane
    for gx in (15, 16, 24, 25, 33):
        px(img, gx, 18, seat[3])
    for gx in (13, 14, 21, 22):
        px(img, gx, 20, seat[5])
    # Front-top catchlight edge of seat
    hline(img, 3, 31, 21, seat[5])
    hline(img, 32, 44, 21, seat[4])

    # Front apron face of dark seat
    hline(img, 3, 30, 22, seat[3])
    hline(img, 31, 44, 22, seat[2])
    hline(img, 3, 22, 23, seat[2])
    hline(img, 23, 44, 23, seat[1])
    # Iron corner rivets on seat apron
    for rx in (4, 8, 39, 43):
        px(img, rx, 22, steel[5] if rx < 24 else steel[4])
        px(img, rx, 23, steel[2] if rx < 24 else steel[1])

    # Upright oak hammer handles rising from mortise joints in back of seat (y=12..18)
    for x0 in (6, 36):
        hline(img, x0 + 1, x0 + 4, 18, oak[0])
        # Subtle shadow cast right of posts on seat top
        px(img, x0 + 6, 17, seat[2])
        px(img, x0 + 6, 18, seat[2])
        for y in range(12, 18):
            under_head = y <= 13
            px(img, x0 + 0, y, oak[0])
            px(img, x0 + 1, y, oak[3] if under_head else oak[5])
            px(img, x0 + 2, y, oak[4] if under_head else oak[6])
            px(img, x0 + 3, y, oak[2] if under_head else oak[4])
            px(img, x0 + 4, y, oak[1] if under_head else oak[2])
            px(img, x0 + 5, y, oak[0])

    # Oversized iron hammer heads meeting at x=23|24 across the top (y=1..13)
    # --- Left Hammer Head (x=2..23) ---
    # Outer poll (x=2..5, y=3..11)
    vline(img, 2, 4, 10, steel[0])
    hline(img, 3, 5, 3, steel[0])
    hline(img, 3, 5, 4, steel[5])
    px(img, 3, 4, steel[6])
    hline(img, 3, 5, 5, steel[4])
    hline(img, 3, 5, 6, steel[6])
    rect(img, 3, 7, 5, 8, steel[4])
    rect(img, 3, 9, 5, 10, steel[2])
    hline(img, 3, 5, 11, steel[0])

    # Left socket collar around oak handle (x=6..11, y=1..12)
    hline(img, 7, 10, 1, oak[0])
    px(img, 6, 2, steel[0])
    px(img, 7, 2, oak[6])
    px(img, 8, 2, oak[7])
    px(img, 9, 2, oak[5])
    px(img, 10, 2, oak[3])
    px(img, 11, 2, steel[0])
    # Top plane of socket with visible oak tenon & iron cross-wedge
    for y in (3, 4):
        px(img, 6, y, steel[5])
        px(img, 7, y, oak[5])
        px(img, 8, y, steel[2] if y == 3 else oak[6])
        px(img, 9, y, steel[1] if y == 3 else oak[4])
        px(img, 10, y, oak[3])
        px(img, 11, y, steel[0] if y == 3 else steel[3])
    hline(img, 6, 11, 5, steel[4])
    px(img, 6, 5, steel[5])
    hline(img, 6, 11, 6, steel[6])
    rect(img, 6, 7, 9, 9, steel[4])
    rect(img, 10, 7, 11, 9, steel[3])
    px(img, 8, 8, steel[6])
    px(img, 9, 8, steel[1])
    rect(img, 6, 10, 9, 11, steel[2])
    rect(img, 10, 10, 11, 11, steel[1])
    hline(img, 6, 11, 12, steel[0])

    # Left cinched hammer neck (x=12..14, y=4..10)
    hline(img, 12, 14, 4, steel[0])
    hline(img, 12, 14, 5, steel[4])
    hline(img, 12, 14, 6, steel[5])
    rect(img, 12, 7, 14, 8, steel[3])
    vline(img, 12, 7, 9, steel[1])
    hline(img, 13, 14, 9, steel[2])
    hline(img, 12, 14, 10, steel[0])

    # Left oversized striking block (x=15..23, y=2..13)
    px(img, 15, 3, steel[0])
    vline(img, 15, 4, 5, steel[5])
    px(img, 15, 6, steel[6])
    vline(img, 15, 7, 10, steel[4])
    px(img, 15, 11, steel[2])
    px(img, 15, 12, steel[0])

    hline(img, 16, 23, 2, steel[0])
    hline(img, 16, 19, 3, steel[6])
    hline(img, 20, 22, 3, steel[5])
    hline(img, 16, 22, 4, steel[4])
    hline(img, 17, 21, 4, steel[3])
    hline(img, 16, 22, 5, steel[4])
    hline(img, 16, 20, 6, steel[6])
    hline(img, 21, 22, 6, steel[5])

    rect(img, 16, 7, 22, 8, steel[4])
    vline(img, 16, 7, 9, steel[5])
    rect(img, 16, 9, 22, 10, steel[3])
    # Stamped dwarven face trim
    rect(img, 18, 8, 20, 10, steel[2])
    px(img, 18, 8, steel[5])
    px(img, 19, 9, steel[4])
    hline(img, 16, 22, 11, steel[2])
    hline(img, 16, 22, 12, steel[1])
    hline(img, 16, 23, 13, steel[0])
    # Center vertical meeting seam
    vline(img, 23, 2, 13, steel[0])

    # --- Right Hammer Head (x=24..45) ---
    # Right oversized striking block (x=24..32, y=2..13)
    hline(img, 24, 31, 2, steel[0])
    vline(img, 24, 3, 5, steel[5])
    px(img, 24, 6, steel[6])
    vline(img, 24, 7, 10, steel[4])
    vline(img, 24, 11, 12, steel[2])
    hline(img, 24, 31, 13, steel[0])

    hline(img, 25, 28, 3, steel[5])
    hline(img, 29, 31, 3, steel[4])
    hline(img, 25, 31, 4, steel[4])
    hline(img, 26, 30, 4, steel[3])
    hline(img, 25, 29, 5, steel[4])
    hline(img, 30, 31, 5, steel[3])
    hline(img, 25, 31, 6, steel[5])

    rect(img, 25, 7, 31, 8, steel[3])
    rect(img, 25, 9, 31, 10, steel[2])
    rect(img, 27, 8, 29, 10, steel[1])
    px(img, 27, 8, steel[4])
    px(img, 28, 9, steel[3])
    hline(img, 25, 31, 11, steel[1])
    hline(img, 25, 31, 12, steel[1])

    px(img, 32, 3, steel[0])
    vline(img, 32, 4, 5, steel[3])
    px(img, 32, 6, steel[4])
    vline(img, 32, 7, 10, steel[2])
    px(img, 32, 11, steel[1])
    px(img, 32, 12, steel[0])

    # Right cinched hammer neck (x=33..35, y=4..10)
    hline(img, 33, 35, 4, steel[0])
    hline(img, 33, 35, 5, steel[3])
    hline(img, 33, 35, 6, steel[4])
    rect(img, 33, 7, 35, 8, steel[2])
    vline(img, 33, 7, 9, steel[1])
    hline(img, 34, 35, 9, steel[1])
    hline(img, 33, 35, 10, steel[0])

    # Right socket collar around oak handle (x=36..41, y=1..12)
    hline(img, 37, 40, 1, oak[0])
    px(img, 36, 2, steel[0])
    px(img, 37, 2, oak[6])
    px(img, 38, 2, oak[7])
    px(img, 39, 2, oak[5])
    px(img, 40, 2, oak[3])
    px(img, 41, 2, steel[0])
    for y in (3, 4):
        px(img, 36, y, steel[0] if y == 3 else steel[4])
        px(img, 37, y, oak[5])
        px(img, 38, y, steel[2] if y == 3 else oak[6])
        px(img, 39, y, steel[1] if y == 3 else oak[4])
        px(img, 40, y, oak[3])
        px(img, 41, y, steel[2])
    hline(img, 36, 40, 5, steel[4])
    px(img, 41, 5, steel[2])
    hline(img, 36, 40, 6, steel[5])
    px(img, 41, 6, steel[3])
    rect(img, 36, 7, 38, 9, steel[3])
    rect(img, 39, 7, 41, 9, steel[2])
    px(img, 38, 8, steel[5])
    px(img, 39, 8, steel[1])
    rect(img, 36, 10, 38, 11, steel[2])
    rect(img, 39, 10, 41, 11, steel[1])
    hline(img, 36, 41, 12, steel[0])

    # Right outer poll (x=42..45, y=3..11)
    hline(img, 42, 44, 3, steel[0])
    rect(img, 42, 4, 44, 5, steel[3])
    hline(img, 42, 44, 6, steel[4])
    rect(img, 42, 7, 44, 8, steel[2])
    rect(img, 42, 9, 44, 10, steel[1])
    hline(img, 42, 44, 11, steel[0])
    vline(img, 45, 4, 10, steel[0])

    return img


def oct_offset(x):
    if x in (3, 28):
        return 0
    if x in (4, 5, 26, 27):
        return 1
    if x in (6, 7, 24, 25):
        return 2
    if x in (8, 9, 22, 23):
        return 3
    return 4


def draw_octagonal_icebox():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    copper = PAL["orange"]
    steel = PAL["steel"]
    ice = PAL["glass"]

    # Octagonal floor contact shadow (y=26..30)
    hline(img, 3, 7, 26, ink[1])
    hline(img, 24, 28, 26, ink[1])
    hline(img, 3, 28, 27, ink[1])
    hline(img, 5, 26, 27, ink[0])
    hline(img, 5, 26, 28, ink[1])
    hline(img, 8, 23, 28, ink[0])
    hline(img, 7, 24, 29, ink[1])
    hline(img, 8, 12, 29, ink[0])
    hline(img, 19, 23, 29, ink[0])
    hline(img, 8, 11, 30, ink[1])
    hline(img, 20, 23, 30, ink[1])

    # Four sturdy block feet (2 outer-corner feet + 2 front-corner feet)
    # 1) Outer-left block foot (x=3..6, y=22..26)
    rect(img, 3, 22, 6, 26, steel[0])
    vline(img, 4, 23, 25, steel[4])
    vline(img, 5, 23, 25, steel[2])
    # 2) Outer-right block foot (x=25..28, y=22..26)
    rect(img, 25, 22, 28, 26, steel[0])
    vline(img, 26, 23, 25, steel[3])
    vline(img, 27, 23, 25, steel[1])
    # 3) Front-left block foot (x=8..11, y=25..29)
    rect(img, 8, 25, 11, 29, steel[0])
    vline(img, 9, 26, 28, steel[4])
    px(img, 9, 26, steel[5])
    vline(img, 10, 26, 28, steel[2])
    # 4) Front-right block foot (x=20..23, y=25..29)
    rect(img, 20, 25, 23, 29, steel[0])
    vline(img, 21, 26, 28, steel[3])
    px(img, 21, 26, steel[4])
    vline(img, 22, 26, 28, steel[1])

    # Open cavity & Pale Blue Ice Slab (between lifted octagonal lid and squat copper tub)
    # Side hinge/prop struts at x=4 and x=27
    vline(img, 3, 8, 13, steel[0])
    vline(img, 4, 9, 13, steel[2])
    vline(img, 27, 9, 13, steel[1])
    vline(img, 28, 8, 13, steel[0])

    # Cold dark insulated interior walls at outer corners (x=5..6 and x=25..26)
    for x in (5, 6, 25, 26):
        d = oct_offset(x)
        y_top = 8 + d
        y_bot = 13 + d
        for y in range(y_top, y_bot + 1):
            px(img, x, y, ice[0] if x in (5, 26) else ice[1])

    # Pale blue ice slab inside open mouth (x=7..24)
    for x in range(7, 25):
        d = oct_offset(x)
        y_open_top = 8 + d
        y_tub_rim = 13 + d
        for y in range(y_open_top, y_tub_rim):
            if x == 7 or x == 24:
                px(img, x, y, ice[1])
            elif x <= 9:
                # Left lit facet of ice slab
                if y == y_open_top + 1:
                    px(img, x, y, ice[6])
                else:
                    px(img, x, y, ice[5])
            elif x >= 22:
                # Right shaded facet of ice slab
                if y == y_open_top + 1:
                    px(img, x, y, ice[5])
                else:
                    px(img, x, y, ice[3])
            else:
                # Center wide block of pale blue ice (y=12..16)
                if y == 12:
                    px(img, x, y, ice[4])
                elif y == 13:
                    px(img, x, y, ice[6])  # Frosty top ridge catchlight
                elif y == 14:
                    px(img, x, y, ice[5])
                else:
                    px(img, x, y, ice[4] if x < 18 else ice[3])
    # Ice crystal specular glints on slab front
    px(img, 10, 14, ice[6])
    px(img, 11, 15, ice[6])
    px(img, 15, 14, ice[6])
    px(img, 20, 14, ice[5])

    # Squat octagonal copper body (three visible vertical facets: left 3..9, center 10..21, right 22..28)
    for x in range(3, 29):
        d = oct_offset(x)
        yt = 13 + d
        yb = 22 + d
        if x in (3, 28):
            vline(img, x, yt, yb, copper[0])
            continue
        px(img, x, yt, copper[0])
        px(img, x, yb, copper[0])
        for y in range(yt + 1, yb):
            rel = y - yt
            if x <= 9:
                # Left angled facet (lit from top-left)
                if rel == 1:
                    col = copper[5]
                elif rel <= 4:
                    col = copper[4]
                else:
                    col = copper[3]
                if x == 4 and 1 <= rel <= 5:
                    col = copper[5]
                px(img, x, y, col)
            elif x <= 21:
                # Center flat facet
                if x == 10:
                    col = copper[4] if rel <= 5 else copper[3]
                elif x == 21:
                    col = copper[2] if rel <= 3 else copper[1]
                else:
                    if rel == 1:
                        col = copper[4]
                    elif rel <= 5:
                        col = copper[3]
                    else:
                        col = copper[2]
                px(img, x, y, col)
            else:
                # Right angled facet (shaded)
                if rel == 1:
                    col = copper[3]
                elif rel <= 4:
                    col = copper[2]
                else:
                    col = copper[1]
                px(img, x, y, col)

    # Copper rivets on body panels
    px(img, 6, 22, copper[5])
    px(img, 11, 24, copper[4])
    px(img, 20, 24, copper[3])
    px(img, 25, 22, copper[2])

    # Lifted octagonal copper lid (top plane y=1..11, front rim y=12 at center)
    for x in range(3, 29):
        d = oct_offset(x)
        yb = 1 + (4 - d)
        yf = 7 + d
        y_rim = yf + 1
        if x in (3, 28):
            vline(img, x, yb, y_rim, copper[0])
            continue
        px(img, x, yb, copper[0])
        px(img, x, y_rim, copper[0])
        for y in range(yb + 1, yf + 1):
            if y == yf:
                # Vertical front thickness of lifted copper lid
                px(img, x, y, copper[2] if x <= 17 else copper[1])
            elif y == yf - 1:
                # Crisp front-top bevel edge of octagonal lid
                if x <= 16:
                    px(img, x, y, copper[5])
                elif x <= 22:
                    px(img, x, y, copper[4])
                else:
                    px(img, x, y, copper[3])
            elif y == yb + 1:
                px(img, x, y, copper[5] if x <= 19 else copper[4])
            else:
                px(img, x, y, copper[4] if x <= 15 else copper[3])

    # Recessed inner octagon detail on lid top plane
    hline(img, 10, 21, 3, copper[2])
    px(img, 8, 4, copper[2])
    px(img, 9, 4, copper[2])
    px(img, 22, 4, copper[2])
    px(img, 23, 4, copper[2])
    vline(img, 7, 5, 6, copper[2])
    vline(img, 24, 5, 6, copper[4])
    px(img, 8, 7, copper[4])
    px(img, 9, 7, copper[5])
    px(img, 22, 7, copper[4])
    px(img, 23, 7, copper[4])
    hline(img, 10, 17, 8, copper[5])
    hline(img, 18, 21, 8, copper[4])
    # Rivets on lid
    px(img, 11, 5, copper[5])
    px(img, 20, 5, copper[4])

    # Thick square front latch (8x8 exact square: x=12..19, y=16..23)
    # Overlaps y=16 in front of the exposed pale blue ice slab
    vline(img, 20, 18, 24, copper[1])
    hline(img, 13, 20, 24, copper[1])

    rect(img, 12, 16, 19, 23, steel[0])
    rect(img, 13, 17, 18, 22, steel[3])
    hline(img, 13, 18, 17, steel[5])
    vline(img, 13, 17, 21, steel[5])
    px(img, 13, 17, steel[6])
    hline(img, 14, 18, 22, steel[1])
    vline(img, 18, 18, 22, steel[1])
    # Raised inner square bolt catch
    px(img, 15, 18, steel[6])
    px(img, 16, 18, steel[4])
    px(img, 15, 19, steel[4])
    px(img, 16, 19, steel[2])
    px(img, 15, 20, steel[0])
    px(img, 16, 20, steel[0])

    return img


def bellows_bottom_y(x):
    if x <= 13:
        return 28
    return 28 - ((x - 10) // 4)


def draw_bellows_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    oak = PAL["cha"]
    red = PAL["red"]
    leather = PAL["kuro"]
    brass = PAL["yellow"]

    # Ground contact shadow (tapering right beneath rising wedge & overhanging nozzle)
    hline(img, 2, 26, 28, ink[0])
    hline(img, 27, 40, 28, ink[1])
    hline(img, 2, 22, 29, ink[0])
    hline(img, 23, 36, 29, ink[1])
    hline(img, 3, 18, 30, ink[1])

    # Broad wedge of pleated black leather (x=8..39)
    # 1) Back rim peeking out behind the short red mattress (y=5, x=9..33)
    hline(img, 9, 33, 5, leather[0])

    # 2) Exposed 3/4 top plane of the tapering leather bellows nose at foot of mattress (x=33..39)
    top_bounds = {
        33: (5, 15),
        34: (6, 15),
        35: (6, 15),
        36: (7, 14),
        37: (8, 14),
        38: (8, 14),
        39: (9, 14),
    }
    for x, (yt, y_fold) in top_bounds.items():
        px(img, x, yt, leather[0])
        for y in range(yt + 1, y_fold + 1):
            if x in (35, 37):
                # Accordion pleat crease across top of leather wedge
                col = leather[1] if y < y_fold else leather[2]
            elif x in (34, 36):
                col = leather[4] if y <= yt + 3 else leather[3]
            else:
                col = leather[3]
            px(img, x, y, col)

    # 3) Front face of broad pleated black leather wedge (x=8..39)
    crease_anchors = [
        (20.5, 15.5),
        (23.5, 17.2),
        (26.2, 19.0),
    ]
    for x in range(8, 40):
        yb = bellows_bottom_y(x)
        yt = 18 if x <= 33 else top_bounds[x][1] + 1
        t = (x - 8) / 31.0
        creases = [round(y0 + (y1 - y0) * t) for (y0, y1) in crease_anchors]

        for y in range(yt, yb + 1):
            if y == yb:
                px(img, x, y, leather[0])
            elif y in creases:
                px(img, x, y, leather[0])
            elif (y - 1) in creases or y == yt:
                px(img, x, y, leather[4] if x <= 28 else leather[3])
            elif (y + 1) in creases or y == yb - 1:
                px(img, x, y, leather[1])
            else:
                px(img, x, y, leather[2])

    # Indent right/foot accordion valleys slightly & reinforce outline
    px(img, 35, 6, (0, 0, 0, 0))
    px(img, 35, 7, leather[0])

    # Short red mattress (x=9..33, top plane y=6..14, front face y=15..17)
    hline(img, 9, 32, 6, red[0])
    vline(img, 33, 7, 16, red[0])
    hline(img, 9, 32, 17, red[0])

    # Mattress top plane (y=7..14)
    for y in range(7, 15):
        # Head bolster roll (x=9..13)
        px(img, 9, y, red[2])
        px(img, 10, y, red[5] if y <= 12 else red[4])
        px(img, 11, y, red[4])
        px(img, 12, y, red[3])
        px(img, 13, y, red[1])  # Stitched bolster seam
        # Main quilted cushion top (x=14..32)
        for x in range(14, 33):
            if y == 7:
                col = red[4] if x <= 26 else red[3]
            elif y == 14:
                col = red[5] if x <= 25 else red[4]
            elif x == 32:
                col = red[2]
            else:
                col = red[3]
            px(img, x, y, col)

    # Quilted button-tuft dimples (3x2 grid)
    for tx in (17, 22, 27):
        for ty in (9, 12):
            px(img, tx, ty, red[1])
            px(img, tx + 1, ty, red[4])
            px(img, tx, ty + 1, red[4])

    # Mattress front vertical face (y=15..16)
    hline(img, 9, 25, 15, red[3])
    hline(img, 26, 32, 15, red[2])
    hline(img, 9, 22, 16, red[2])
    hline(img, 23, 32, 16, red[1])
    for sx in (13, 17, 22, 27):
        px(img, sx, 15, red[2])
        px(img, sx, 16, red[1])

    # Raised oak headboard (x=2..9, y=1..28)
    # Back post cap (y=1..3, x=2..7)
    hline(img, 3, 6, 1, oak[0])
    px(img, 2, 2, oak[0])
    px(img, 3, 2, oak[7])
    px(img, 4, 2, oak[6])
    px(img, 5, 2, oak[6])
    px(img, 6, 2, oak[5])
    px(img, 7, 2, oak[0])

    px(img, 2, 3, oak[0])
    px(img, 3, 3, oak[6])
    px(img, 4, 3, oak[6])
    px(img, 5, 3, oak[5])
    px(img, 6, 3, oak[5])
    px(img, 7, 3, oak[0])

    # Headboard spanning rail top plane (y=4..9, x=2..7)
    for y in range(4, 10):
        px(img, 2, y, oak[0])
        px(img, 3, y, oak[6])
        px(img, 4, y, oak[5] if y != 6 else oak[4])
        px(img, 5, y, oak[5] if y != 8 else oak[4])
        px(img, 6, y, oak[4])
        px(img, 7, y, oak[0])

    # Visible inner right face of raised headboard above mattress (x=8..9, y=2..6)
    vline(img, 8, 2, 6, oak[3])
    vline(img, 9, 2, 6, oak[0])

    # Front post top cap (x=2..8, y=9..12)
    hline(img, 2, 8, 9, oak[0])
    px(img, 2, 10, oak[0])
    px(img, 3, 10, oak[7])
    px(img, 4, 10, oak[7])
    px(img, 5, 10, oak[6])
    px(img, 6, 10, oak[6])
    px(img, 7, 10, oak[5])
    px(img, 8, 10, oak[0])

    px(img, 2, 11, oak[0])
    hline(img, 3, 5, 11, oak[6])
    hline(img, 6, 7, 11, oak[5])
    px(img, 8, 11, oak[0])

    px(img, 2, 12, oak[0])
    hline(img, 3, 6, 12, oak[7])
    px(img, 7, 12, oak[5])
    px(img, 8, 12, oak[0])

    # Front oak post vertical face (x=2..8, y=13..28)
    vline(img, 2, 13, 28, oak[0])
    vline(img, 8, 13, 28, oak[0])
    hline(img, 2, 8, 28, oak[0])
    for y in range(13, 28):
        px(img, 3, y, oak[6] if y <= 21 else oak[5])
        px(img, 4, y, oak[4] if y <= 22 else oak[3])
        px(img, 5, y, oak[4] if y <= 22 else oak[3])
        px(img, 6, y, oak[4] if y <= 22 else oak[3])
        px(img, 7, y, oak[2])
    # Carved recessed post panel
    vline(img, 4, 15, 24, oak[2])
    px(img, 5, 15, oak[2])
    vline(img, 6, 16, 24, oak[5])
    px(img, 5, 24, oak[5])

    # Blunt brass bellows nozzle at the foot (x=39..46, y=9..21)
    # 1) Clamping brass collar flange (x=39..41, y=9..21)
    hline(img, 39, 41, 9, brass[0])
    hline(img, 39, 41, 21, brass[0])
    vline(img, 39, 10, 20, brass[0])
    # Top plane of collar (y=10..13)
    px(img, 40, 10, brass[5])
    px(img, 41, 10, brass[4])
    for y in (11, 12):
        px(img, 40, y, brass[4])
        px(img, 41, y, brass[4])
    px(img, 40, 12, brass[5])
    px(img, 40, 13, brass[5])
    px(img, 41, 13, brass[5])
    # Front face of collar (y=14..20)
    rect(img, 40, 14, 41, 16, brass[3])
    px(img, 40, 15, brass[5])  # Rivet
    rect(img, 40, 17, 41, 18, brass[2])
    px(img, 40, 18, brass[4])  # Rivet
    rect(img, 40, 19, 41, 20, brass[1])

    # 2) Stout blunt brass barrel & muzzle lip (x=42..46, y=10..20)
    hline(img, 42, 45, 10, brass[0])
    hline(img, 42, 45, 20, brass[0])
    # Top plane of blunt snout (y=11..13)
    hline(img, 42, 45, 11, brass[4])
    px(img, 42, 11, brass[5])
    px(img, 45, 11, brass[5])
    hline(img, 42, 45, 12, brass[4])
    hline(img, 42, 45, 13, brass[5])
    px(img, 44, 13, brass[4])
    # Front face of blunt snout (y=14..19)
    rect(img, 42, 14, 44, 15, brass[3])
    rect(img, 42, 16, 44, 17, brass[2])
    rect(img, 42, 18, 44, 19, brass[1])
    # Blunt reinforced muzzle rim at x=45..46
    px(img, 45, 14, brass[3])
    px(img, 45, 15, brass[1])
    px(img, 45, 16, brass[1])
    px(img, 45, 17, brass[2])
    px(img, 45, 18, brass[1])
    px(img, 45, 19, brass[1])
    vline(img, 46, 11, 19, brass[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-hammer-back-settle", (48, 32), draw_hammer_back_settle()),
        ("fa-dwarven-octagonal-icebox", (32, 32), draw_octagonal_icebox()),
        ("fa-dwarven-bellows-bed", (48, 32), draw_bellows_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()