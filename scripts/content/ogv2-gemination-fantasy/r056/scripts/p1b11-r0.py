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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_cedar_blanket_drum() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    cha = PAL["cha"]
    steel = PAL["steel"]

    # Soft opaque ground contact shadow under feet and drum belly
    hspan(img, 5, 11, 30, ink[0])
    put(img, 4, 30, ink[1])
    hspan(img, 20, 26, 30, ink[0])
    put(img, 27, 30, ink[1])
    hspan(img, 12, 19, 28, ink[0])
    hspan(img, 12, 19, 29, ink[1])
    put(img, 3, 29, ink[1])
    put(img, 28, 29, ink[1])

    # Two flat wooden cradle feet underneath left and right sides
    # Left flat foot (x=3..11, y=24..29)
    hspan(img, 4, 8, 24, wood[0])
    vspan(img, 3, 25, 28, wood[0])
    hspan(img, 4, 10, 29, wood[0])
    vspan(img, 11, 26, 28, wood[0])
    # Left foot top plane
    hspan(img, 4, 6, 25, wood[6])
    hspan(img, 7, 10, 25, wood[5])
    hspan(img, 4, 6, 26, wood[5])
    hspan(img, 7, 10, 26, wood[4])
    # Left foot front face
    hspan(img, 4, 6, 27, wood[4])
    hspan(img, 7, 10, 27, wood[3])
    hspan(img, 4, 6, 28, wood[3])
    hspan(img, 7, 9, 28, wood[2])
    put(img, 10, 28, wood[1])

    # Right flat foot (x=20..28, y=24..29)
    hspan(img, 23, 27, 24, wood[0])
    vspan(img, 28, 25, 28, wood[0])
    hspan(img, 21, 27, 29, wood[0])
    vspan(img, 20, 26, 28, wood[0])
    # Right foot top plane
    hspan(img, 21, 24, 25, wood[3])
    hspan(img, 25, 27, 25, wood[4])
    hspan(img, 21, 24, 26, wood[3])
    hspan(img, 25, 27, 26, wood[4])
    # Right foot front face
    hspan(img, 21, 23, 27, wood[2])
    hspan(img, 24, 27, 27, wood[3])
    hspan(img, 21, 23, 28, wood[1])
    hspan(img, 24, 27, 28, wood[2])

    # Contact shadow of cylinder resting onto the two feet
    hspan(img, 6, 10, 25, wood[2])
    hspan(img, 8, 10, 26, wood[2])
    hspan(img, 21, 25, 25, wood[1])
    hspan(img, 21, 23, 26, wood[1])

    # 3/4 horizontal cedar cylinder curves (smooth 1px-step ellipses)
    y_rear_top = {
        5: 11, 6: 10, 7: 9, 8: 8, 9: 7, 10: 7, 11: 6, 12: 6,
        13: 5, 14: 5, 15: 5, 16: 5, 17: 5, 18: 5,
        19: 6, 20: 6, 21: 7, 22: 7, 23: 8, 24: 9, 25: 10, 26: 11,
    }
    y_front_top = {x: y_rear_top[x] + 8 for x in range(5, 27)}
    y_front_bot = {x: 40 - y_front_top[x] for x in range(5, 27)}

    # Draw receding top & upper-side cedar barrel plane
    stave_seams = {8, 12, 16, 20, 23}
    for x in range(5, 27):
        yt = y_rear_top[x]
        yf = y_front_top[x]
        nx = (x - 15.5) / 10.5
        if nx < -0.65:
            base_idx = 4
        elif nx < -0.15:
            base_idx = 6
        elif nx < 0.25:
            base_idx = 5
        elif nx < 0.60:
            base_idx = 4
        elif nx < 0.85:
            base_idx = 3
        else:
            base_idx = 2

        for y in range(yt, yf):
            if x in (5, 26) or y == yt:
                put(img, x, y, cedar[0])
            else:
                idx = base_idx
                # Cedar retaining bands near rear and front rims
                if y == yt + 2 or y == yf - 2:
                    idx = max(1, idx - 1)
                elif x in stave_seams:
                    idx = max(2, idx - 1)
                put(img, x, y, cedar[idx])

    # Draw open front circular/elliptical end of cedar cylinder
    for x in range(5, 27):
        yft = y_front_top[x]
        yfb = y_front_bot[x]
        for y in range(yft, yfb + 1):
            # Outer perimeter outline of front rim
            if x in (5, 26) or y == yfb:
                put(img, x, y, cedar[0])
            elif y == yft:
                # Front-top edge separating barrel top plane from front rim face
                if x <= 16:
                    put(img, x, y, cedar[6])
                elif x <= 21:
                    put(img, x, y, cedar[5])
                else:
                    put(img, x, y, cedar[3])
            elif x in (6, 25) or y == yft + 1 or y == yfb - 1:
                # Beveled cedar drum wall thickness
                dx = x - 15.5
                dy = y - 20.0
                if dx + dy < -4:
                    c = cedar[5]
                elif dx + dy < 3:
                    c = cedar[4]
                elif dx + dy < 8:
                    c = cedar[3]
                else:
                    c = cedar[2]
                put(img, x, y, c)
            else:
                # Interior cavity filled with rolled red wool blanket
                if y == yft + 2 and x in range(10, 22):
                    put(img, x, y, red[1])
                else:
                    dx = x - 15.5
                    dy = y - 20.0
                    if dx + dy < -3:
                        put(img, x, y, red[4])
                    elif dx + dy < 4:
                        put(img, x, y, red[3])
                    else:
                        put(img, x, y, red[2])

    # Recessed shadow lip inside top-left of cedar cavity
    for x in range(7, 25):
        y_in = y_front_top[x] + 2
        if y_in <= y_front_bot[x] - 2:
            if x <= 19:
                put(img, x, y_in, cedar[1] if y_in == 15 and x in (13, 14) else red[1])

    # Explicit hand-pixeled red wool blanket spiral inside open end (x=7..24, y=15..25)
    wool_highlights = [
        # Outer upper-left wool coil highlights
        (13, 15, 4), (14, 15, 5), (15, 15, 5), (16, 15, 5), (17, 15, 4), (18, 15, 4),
        (11, 17, 4), (10, 18, 4), (9, 19, 5), (9, 20, 4), (9, 21, 3),
        (8, 19, 4), (8, 20, 4),
        # Middle coil wool highlights
        (14, 17, 5), (15, 17, 5), (16, 17, 5), (17, 17, 4),
        (12, 18, 5), (11, 19, 5), (11, 20, 4), (12, 19, 4), (12, 20, 4), (12, 21, 3),
        (18, 18, 4), (19, 19, 4), (19, 20, 3),
        # Inner core wool highlights
        (14, 19, 5), (15, 19, 5), (16, 19, 5), (14, 20, 4),
        (14, 21, 4), (15, 21, 4), (16, 21, 3), (17, 21, 3), (18, 21, 3),
        # Lower wool coils
        (13, 23, 3), (14, 23, 4), (15, 23, 4), (16, 23, 3), (17, 23, 3), (18, 23, 3),
        (21, 18, 3), (21, 19, 3), (21, 20, 3), (21, 21, 2), (22, 19, 3), (22, 20, 2),
    ]
    for wx, wy, shade in wool_highlights:
        if 7 <= wx <= 24 and y_front_top[wx] + 2 <= wy <= y_front_bot[wx] - 2:
            put(img, wx, wy, red[shade])

    spiral_crease = [
        # Center start
        (15, 20, 0), (16, 20, 0), (17, 20, 0),
        # Inner turn curving up-left and down-right
        (17, 19, 1), (16, 18, 0), (15, 18, 0), (14, 18, 0),
        (13, 19, 0), (13, 20, 0), (13, 21, 0),
        (14, 22, 0), (15, 22, 0), (16, 22, 0), (17, 22, 0), (18, 22, 0), (19, 21, 0),
        # Second turn curving right-up, across top, down-left, and across bottom
        (20, 20, 0), (20, 19, 0), (19, 18, 0), (18, 17, 0),
        (17, 16, 0), (16, 16, 0), (15, 16, 0), (14, 16, 0), (13, 16, 1),
        (12, 17, 0), (11, 18, 0), (10, 19, 0), (10, 20, 0), (10, 21, 0),
        (11, 22, 1), (12, 23, 1),
        (13, 24, 0), (14, 24, 0), (15, 24, 0), (16, 24, 0), (17, 24, 0), (18, 24, 0),
        (19, 23, 1), (20, 23, 1), (21, 22, 1),
    ]
    for sx, sy, shade in spiral_crease:
        if 7 <= sx <= 24 and y_front_top[sx] + 2 <= sy <= y_front_bot[sx] - 2:
            put(img, sx, sy, red[shade])

    # Subtle shadow cast on top of cedar barrel under the leather carrying loop
    hspan(img, 13, 18, 6, cedar[3])
    hspan(img, 13, 18, 7, cedar[4])

    # Broad leather carrying loop strapped to top of cylinder (x=9..22, y=1..9)
    # Arch top outline
    hspan(img, 12, 19, 1, cha[0])
    put(img, 10, 2, cha[0])
    put(img, 11, 2, cha[0])
    hspan(img, 12, 16, 2, cha[6])
    hspan(img, 17, 19, 2, cha[5])
    put(img, 20, 2, cha[0])
    put(img, 21, 2, cha[0])

    # Broad strap body (y=3..4)
    put(img, 9, 3, cha[0])
    hspan(img, 10, 13, 3, cha[5])
    hspan(img, 14, 18, 3, cha[4])
    hspan(img, 19, 20, 3, cha[3])
    put(img, 21, 3, cha[2])
    put(img, 22, 3, cha[0])

    put(img, 9, 4, cha[0])
    put(img, 10, 4, cha[5])
    put(img, 11, 4, cha[4])
    put(img, 12, 4, cha[3])
    hspan(img, 13, 18, 4, cha[0])  # Inner bottom outline of arch above open loop window
    put(img, 19, 4, cha[3])
    put(img, 20, 4, cha[2])
    put(img, 21, 4, cha[2])
    put(img, 22, 4, cha[0])

    # Side pillars & anchor pads (leaving x=13..18, y=5..6 open so cedar barrel shows through loop)
    for y in (5, 6, 7, 8):
        # Left leather anchor strap
        put(img, 9, y, cha[0])
        put(img, 10, y, cha[4] if y < 8 else cha[3])
        put(img, 11, y, cha[3] if y < 8 else cha[2])
        put(img, 12, y, cha[0])
        # Right leather anchor strap
        put(img, 19, y, cha[0])
        put(img, 20, y, cha[3] if y < 8 else cha[2])
        put(img, 21, y, cha[2] if y < 8 else cha[1])
        put(img, 22, y, cha[0])

    hspan(img, 9, 12, 9, cha[0])
    hspan(img, 19, 22, 9, cha[0])

    # Steel rivets fastening the leather loop pads
    put(img, 10, 7, steel[6])
    put(img, 11, 7, steel[2])
    put(img, 20, 7, steel[5])
    put(img, 21, 7, steel[1])

    return img


def draw_carved_beaver_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    plinth = PAL["darkwood"]
    beaver = PAL["floorwood"]
    log = PAL["cream"]

    # Ground contact shadow
    hspan(img, 5, 26, 30, ink[0])
    put(img, 4, 30, ink[1])
    put(img, 27, 30, ink[1])
    put(img, 2, 29, ink[1])
    put(img, 29, 29, ink[1])

    # Squared 3/4 plinth (x=3..28, top plane y=20..24, bevel y=25, front face y=26..29)
    hspan(img, 3, 28, 20, plinth[0])
    hspan(img, 3, 28, 29, plinth[0])
    vspan(img, 3, 20, 29, plinth[0])
    vspan(img, 28, 20, 29, plinth[0])

    # Plinth top plane
    hspan(img, 4, 27, 21, plinth[5])
    for y in range(22, 25):
        put(img, 4, y, plinth[5])
        hspan(img, 5, 19, y, plinth[4])
        hspan(img, 20, 27, y, plinth[3])

    # Contact shadow of statue and log on plinth top
    hspan(img, 7, 25, 23, plinth[2])
    hspan(img, 12, 25, 24, plinth[3])

    # Plinth front corner bevel ridge (y=25)
    hspan(img, 4, 19, 25, plinth[5])
    hspan(img, 20, 27, 25, plinth[4])

    # Plinth front vertical face (y=26..28)
    hspan(img, 4, 19, 26, plinth[3])
    hspan(img, 20, 27, 26, plinth[2])
    hspan(img, 4, 17, 27, plinth[2])
    hspan(img, 18, 27, 27, plinth[1])
    hspan(img, 15, 19, 27, plinth[3])  # Wood grain highlight
    hspan(img, 4, 27, 28, plinth[1])

    # Upright pale log on right side of plinth (x=18..25, y=6..23)
    # Top 3/4 circular cut plane of log (y=6..10)
    hspan(img, 20, 23, 6, log[0])
    put(img, 19, 7, log[0])
    hspan(img, 20, 21, 7, log[6])
    hspan(img, 22, 23, 7, log[5])
    put(img, 24, 7, log[0])

    put(img, 18, 8, log[0])
    hspan(img, 19, 20, 8, log[6])
    hspan(img, 21, 22, 8, log[3])  # Tree-ring pith center
    hspan(img, 23, 24, 8, log[5])
    put(img, 25, 8, log[0])

    put(img, 18, 9, log[0])
    put(img, 19, 9, log[6])
    hspan(img, 20, 23, 9, log[5])
    put(img, 24, 9, log[4])
    put(img, 25, 9, log[0])

    put(img, 18, 10, log[0])
    hspan(img, 19, 20, 10, log[4])
    hspan(img, 21, 23, 10, log[3])
    put(img, 24, 10, log[2])
    put(img, 25, 10, log[0])

    # Upright pale log cylindrical trunk (y=11..23)
    for y in range(11, 23):
        put(img, 18, y, log[0])
        put(img, 19, y, log[5])
        put(img, 20, y, log[6])
        put(img, 21, y, log[5])
        put(img, 22, y, log[4])
        put(img, 23, y, log[3])
        put(img, 24, y, log[2] if y < 19 else log[1])
        put(img, 25, y, log[0])

    # Subtle wood grain & bark knot details on pale log
    vspan(img, 21, 13, 14, log[3])
    put(img, 22, 17, log[2])
    vspan(img, 23, 18, 20, log[2])
    vspan(img, 20, 19, 21, log[4])
    hspan(img, 19, 24, 23, log[0])

    # Beaver's back right paw bracing the upper-left side of the pale log (x=17..19, y=10..13)
    hspan(img, 17, 18, 10, beaver[0])
    hspan(img, 17, 18, 11, beaver[4])
    put(img, 19, 11, beaver[0])
    hspan(img, 17, 18, 12, beaver[3])
    put(img, 19, 12, beaver[0])
    hspan(img, 17, 19, 13, beaver[0])

    # Honey-brown wooden beaver head (3/4 top-down view, y=3..11)
    # Ears & top skull plane
    hspan(img, 7, 8, 3, beaver[0])
    hspan(img, 15, 16, 3, beaver[0])

    put(img, 6, 4, beaver[0])
    put(img, 7, 4, beaver[5])
    put(img, 8, 4, beaver[4])
    hspan(img, 9, 14, 4, beaver[0])
    put(img, 15, 4, beaver[4])
    put(img, 16, 4, beaver[3])
    put(img, 17, 4, beaver[0])

    put(img, 6, 5, beaver[0])
    put(img, 7, 5, beaver[4])
    put(img, 8, 5, beaver[2])
    hspan(img, 9, 12, 5, beaver[5])
    hspan(img, 13, 15, 5, beaver[4])
    put(img, 16, 5, beaver[3])
    put(img, 17, 5, beaver[0])

    put(img, 7, 6, beaver[0])
    hspan(img, 8, 12, 6, beaver[5])
    hspan(img, 13, 15, 6, beaver[4])
    put(img, 16, 6, beaver[0])

    # Eyes & upper snout bridge
    put(img, 7, 7, beaver[0])
    hspan(img, 8, 9, 7, beaver[5])
    put(img, 10, 7, beaver[0])  # Left eye
    hspan(img, 11, 13, 7, beaver[5])
    put(img, 14, 7, beaver[4])
    put(img, 15, 7, beaver[0])  # Right eye
    put(img, 16, 7, beaver[3])
    put(img, 17, 7, beaver[0])

    # Muzzle, carved dark nose & cheeks
    put(img, 7, 8, beaver[0])
    hspan(img, 8, 10, 8, beaver[4])
    hspan(img, 11, 12, 8, beaver[5])
    hspan(img, 13, 14, 8, beaver[0])  # Dark carved nose tip
    hspan(img, 15, 16, 8, beaver[3])
    put(img, 17, 8, beaver[0])

    put(img, 7, 9, beaver[0])
    hspan(img, 8, 9, 9, beaver[4])
    hspan(img, 10, 12, 9, beaver[5])
    hspan(img, 13, 14, 9, beaver[4])
    put(img, 15, 9, beaver[3])
    put(img, 16, 9, beaver[2])
    put(img, 17, 9, beaver[0])

    # Carved pale incisors (buck teeth)
    put(img, 8, 10, beaver[0])
    hspan(img, 9, 11, 10, beaver[3])
    put(img, 12, 10, beaver[1])
    hspan(img, 13, 14, 10, log[5])  # Pale wooden teeth
    put(img, 15, 10, beaver[1])
    put(img, 16, 10, beaver[0])

    # Chin & neck transition
    put(img, 7, 11, beaver[0])
    hspan(img, 8, 10, 11, beaver[4])
    hspan(img, 11, 15, 11, beaver[0])
    put(img, 16, 11, beaver[0])

    # Plump carved beaver torso & hind foot (y=12..23)
    torso_rows = [
        (12, 7, [(8, 10, 5), (11, 14, 4), (15, 16, 3)], 17),
        (13, 6, [(7, 9, 5), (10, 14, 4), (15, 16, 3)], 17),
        (14, 6, [(7, 9, 5), (10, 14, 4), (15, 16, 3)], 17),
        (15, 6, [(7, 9, 4), (10, 14, 4), (15, 16, 3)], 17),
        (16, 6, [(7, 9, 4), (10, 14, 3), (15, 16, 2)], 17),
        (17, 6, [(7, 9, 4), (10, 13, 3), (14, 15, 2)], 16),
        (18, 6, [(7, 9, 4), (10, 13, 3), (14, 15, 2)], 16),
        (19, 6, [(7, 9, 3), (10, 13, 3), (14, 15, 2)], 16),
        (20, 6, [(7, 10, 3), (11, 14, 2), (15, 15, 1)], 16),
    ]
    for y, xl, spans, xr in torso_rows:
        put(img, xl, y, beaver[0])
        for s0, s1, c_idx in spans:
            hspan(img, s0, s1, y, beaver[c_idx])
        put(img, xr, y, beaver[0])

    # Carved hind foot on plinth (x=12..16, y=21..23)
    hspan(img, 12, 13, 21, beaver[4])
    put(img, 14, 21, beaver[3])
    put(img, 15, 21, beaver[2])
    put(img, 16, 21, beaver[0])
    put(img, 13, 22, beaver[3])
    put(img, 14, 22, beaver[2])
    put(img, 15, 22, beaver[1])
    put(img, 16, 22, beaver[0])
    hspan(img, 13, 15, 23, beaver[0])

    # Front left arm reaching across to brace the pale log upright (x=10..21, y=14..18)
    hspan(img, 10, 15, 14, beaver[0])
    hspan(img, 10, 15, 15, beaver[5])
    hspan(img, 16, 20, 15, beaver[0])

    hspan(img, 10, 15, 16, beaver[4])
    hspan(img, 16, 19, 16, beaver[5])
    put(img, 20, 16, beaver[4])
    put(img, 21, 16, beaver[0])

    hspan(img, 10, 15, 17, beaver[0])
    hspan(img, 16, 19, 17, beaver[3])
    put(img, 20, 17, beaver[3])
    put(img, 21, 17, beaver[0])

    hspan(img, 16, 20, 18, beaver[0])

    # Broad flat beaver tail carved across the front-left corner of the squared plinth (x=3..13, y=21..28)
    tail_spans = {
        21: (6, 11),
        22: (5, 12),
        23: (4, 13),
        24: (3, 13),
        25: (3, 13),
        26: (4, 12),
        27: (5, 10),
        28: (6, 9),
    }
    for y, (tx0, tx1) in tail_spans.items():
        for x in range(tx0, tx1 + 1):
            is_edge = (
                x == tx0
                or x == tx1
                or y == 28
                or (y == 21 and x <= 7)
                or (y - 1 in tail_spans and (x < tail_spans[y - 1][0] or x > tail_spans[y - 1][1]))
                or (y + 1 in tail_spans and (x < tail_spans[y + 1][0] or x > tail_spans[y + 1][1]))
            )
            # Keep smooth connection at tail root where it joins beaver hip
            if y == 21 and 7 <= x <= 10:
                is_edge = False
            if is_edge:
                put(img, x, y, beaver[0])
            else:
                # Cross-hatched scale texture across top plane, corner bend, and front overhang
                hatch = (x + y) % 2 == 1
                if y <= 24:
                    c = beaver[2] if hatch else (beaver[5] if x <= 8 else beaver[4])
                elif y == 25:
                    c = beaver[2] if hatch else beaver[5]
                else:
                    c = beaver[1] if hatch else beaver[3]
                put(img, x, y, c)

    # Subtle shadow cast by tail overhang onto plinth front face
    put(img, 13, 26, plinth[1])
    put(img, 11, 27, plinth[0])
    put(img, 12, 27, plinth[1])
    hspan(img, 10, 11, 28, plinth[0])

    return img


def draw_ranger_sock_forms() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    base = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    cream = PAL["cream"]

    # Ground contact shadow
    hspan(img, 4, 27, 30, ink[0])
    put(img, 3, 30, ink[1])
    put(img, 28, 30, ink[1])
    put(img, 1, 29, ink[1])
    put(img, 30, 29, ink[1])

    # Common 3/4 rectangular wooden base (x=2..29, top plane y=19..25, front face y=26..29)
    hspan(img, 3, 28, 19, base[0])
    hspan(img, 3, 28, 29, base[0])
    vspan(img, 2, 20, 28, base[0])
    vspan(img, 29, 20, 28, base[0])
    put(img, 2, 19, base[0])
    put(img, 29, 19, base[0])
    put(img, 2, 29, base[0])
    put(img, 29, 29, base[0])

    # Base top plane (y=20..24) + front bevel highlight ridge (y=25)
    hspan(img, 3, 25, 20, base[6])
    hspan(img, 26, 28, 20, base[5])
    for y in range(21, 25):
        put(img, 3, y, base[6])
        hspan(img, 4, 19, y, base[5])
        hspan(img, 20, 28, y, base[4])

    # Subtle wood grain streaks and contact shadow around rising forms on base deck
    hspan(img, 7, 13, 24, base[3])
    hspan(img, 18, 26, 24, base[3])
    hspan(img, 5, 13, 22, base[3])
    hspan(img, 17, 26, 22, base[3])

    hspan(img, 3, 16, 25, base[6])
    hspan(img, 17, 28, 25, base[5])

    # Base front vertical face (y=26..28)
    hspan(img, 3, 19, 26, base[3])
    hspan(img, 20, 28, 26, base[2])
    hspan(img, 3, 17, 27, base[2])
    hspan(img, 18, 28, 27, base[1])
    hspan(img, 7, 13, 27, base[3])
    hspan(img, 3, 28, 28, base[1])

    # LEFT FORM: Bare broad 3D stocking-shaped wooden form (x=4..14, y=4..23)
    # 3/4 oval top plane of bare wooden shaft (x=5..10, y=4..7)
    hspan(img, 6, 9, 4, cedar[0])
    put(img, 5, 5, cedar[0])
    hspan(img, 6, 7, 5, cedar[6])
    hspan(img, 8, 9, 5, cedar[5])
    put(img, 10, 5, cedar[0])

    put(img, 5, 6, cedar[0])
    put(img, 6, 6, cedar[6])
    put(img, 7, 6, cedar[4])  # Carved dowel grain mark on top plane
    hspan(img, 8, 9, 6, cedar[5])
    put(img, 10, 6, cedar[0])

    put(img, 5, 7, cedar[0])
    hspan(img, 6, 8, 7, cedar[6])
    put(img, 9, 7, cedar[5])
    put(img, 10, 7, cedar[0])

    # Bare wooden leg shaft (y=8..14)
    for y in range(8, 15):
        put(img, 5, y, cedar[0])
        put(img, 6, y, cedar[5])
        put(img, 7, y, cedar[6])
        put(img, 8, y, cedar[5] if y not in (11, 12) else cedar[4])
        put(img, 9, y, cedar[3])
        put(img, 10, y, cedar[0])

    # Bare wooden ankle, heel bulge, 3/4 instep top plane, and rounded toe (y=15..23)
    put(img, 5, 15, cedar[0])
    put(img, 6, 15, cedar[5])
    put(img, 7, 15, cedar[6])
    put(img, 8, 15, cedar[5])
    put(img, 9, 15, cedar[4])
    hspan(img, 10, 11, 15, cedar[0])

    put(img, 5, 16, cedar[0])
    put(img, 6, 16, cedar[5])
    hspan(img, 7, 8, 16, cedar[5])
    hspan(img, 9, 11, 16, cedar[6])  # Lit 3/4 top plane of wooden instep
    hspan(img, 12, 13, 16, cedar[0])

    put(img, 4, 17, cedar[0])
    put(img, 5, 17, cedar[5])
    hspan(img, 6, 8, 17, cedar[4])
    hspan(img, 9, 12, 17, cedar[6])  # Broad lit top plane of wooden foot
    put(img, 13, 17, cedar[4])
    put(img, 14, 17, cedar[0])

    put(img, 4, 18, cedar[0])
    hspan(img, 5, 6, 18, cedar[5])
    hspan(img, 7, 10, 18, cedar[4])
    hspan(img, 11, 12, 18, cedar[5])
    put(img, 13, 18, cedar[3])
    put(img, 14, 18, cedar[0])

    put(img, 4, 19, cedar[0])
    hspan(img, 5, 6, 19, cedar[4])
    hspan(img, 7, 11, 19, cedar[4])
    put(img, 12, 19, cedar[3])
    put(img, 13, 19, cedar[2])
    put(img, 14, 19, cedar[0])

    put(img, 4, 20, cedar[0])
    hspan(img, 5, 6, 20, cedar[3])
    hspan(img, 7, 11, 20, cedar[3])
    hspan(img, 12, 13, 20, cedar[2])
    put(img, 14, 20, cedar[0])

    put(img, 4, 21, cedar[0])
    hspan(img, 5, 7, 21, cedar[3])
    hspan(img, 8, 12, 21, cedar[2])
    put(img, 13, 21, cedar[1])
    put(img, 14, 21, cedar[0])

    put(img, 5, 22, cedar[0])
    hspan(img, 6, 12, 22, cedar[1])
    put(img, 13, 22, cedar[0])

    hspan(img, 6, 12, 23, cedar[0])

    # RIGHT FORM: Wooden form covered by red wool sock with contrasting cream heel (x=16..27, y=3..23)
    # Bare wooden form top plane peeking slightly out of the wool cuff (x=18..22, y=3..5)
    hspan(img, 19, 21, 3, cedar[0])
    put(img, 18, 4, cedar[0])
    hspan(img, 19, 20, 4, cedar[6])
    put(img, 21, 4, cedar[5])
    put(img, 22, 4, cedar[0])
    hspan(img, 19, 21, 5, cedar[5])

    # Thick ribbed red wool cuff wrapping the top (x=17..24, y=5..9)
    put(img, 17, 5, red[0])
    put(img, 18, 5, red[0])
    put(img, 22, 5, red[0])
    put(img, 23, 5, red[0])

    put(img, 17, 6, red[0])
    put(img, 18, 6, red[5])
    hspan(img, 19, 21, 6, red[4])
    hspan(img, 22, 23, 6, red[3])
    put(img, 24, 6, red[0])

    for y in (7, 8):
        put(img, 17, y, red[0])
        put(img, 18, y, red[5])
        put(img, 19, y, red[3])  # Rib-knit vertical groove
        put(img, 20, y, red[5])
        put(img, 21, y, red[3])  # Rib-knit vertical groove
        put(img, 22, y, red[4])
        put(img, 23, y, red[2])
        put(img, 24, y, red[0])

    put(img, 17, 9, red[0])
    hspan(img, 18, 20, 9, red[2])
    hspan(img, 21, 23, 9, red[1])
    put(img, 24, 9, red[0])

    # Red wool sock shaft (x=18..23, y=10..14)
    for y in range(10, 15):
        put(img, 18, y, red[0])
        put(img, 19, y, red[4] if y % 2 == 0 else red[5])
        put(img, 20, y, red[5])
        put(img, 21, y, red[4] if y % 2 == 1 else red[3])
        put(img, 22, y, red[2])
        put(img, 23, y, red[0])

    # Red wool ankle, 3/4 instep top plane, foot & rounded toe (y=15..23)
    put(img, 18, 15, red[0])
    put(img, 19, 15, red[4])
    put(img, 20, 15, red[5])
    put(img, 21, 15, red[4])
    put(img, 22, 15, red[3])
    hspan(img, 23, 24, 15, red[0])

    put(img, 18, 16, red[0])
    hspan(img, 19, 21, 16, red[4])
    hspan(img, 22, 24, 16, red[5])  # Lit 3/4 top plane of red wool instep
    hspan(img, 25, 26, 16, red[0])

    hspan(img, 20, 21, 17, red[3])
    hspan(img, 22, 25, 17, red[5])  # Broad lit top plane of red wool foot
    put(img, 26, 17, red[4])
    put(img, 27, 17, red[0])

    put(img, 21, 18, red[3])
    hspan(img, 22, 24, 18, red[4])
    put(img, 25, 18, red[4])
    put(img, 26, 18, red[3])
    put(img, 27, 18, red[0])

    hspan(img, 22, 24, 19, red[3])
    put(img, 25, 19, red[3])
    put(img, 26, 19, red[2])
    put(img, 27, 19, red[0])

    hspan(img, 22, 24, 20, red[3])
    hspan(img, 25, 26, 20, red[2])
    put(img, 27, 20, red[0])

    hspan(img, 22, 25, 21, red[2])
    put(img, 26, 21, red[1])
    put(img, 27, 21, red[0])

    hspan(img, 22, 25, 22, red[1])
    put(img, 26, 22, red[0])

    hspan(img, 21, 25, 23, red[0])

    # Contrasting cream wool heel cup on the red sock (x=16..21, y=17..23)
    put(img, 17, 17, cream[0])
    hspan(img, 18, 19, 17, cream[5])
    put(img, 20, 17, cream[3])

    put(img, 16, 18, cream[0])
    hspan(img, 17, 18, 18, cream[6])
    put(img, 19, 18, cream[5])
    put(img, 20, 18, cream[3])

    put(img, 16, 19, cream[0])
    put(img, 17, 19, cream[6])
    hspan(img, 18, 19, 19, cream[5])
    put(img, 20, 19, cream[4])
    put(img, 21, 19, cream[2])

    put(img, 16, 20, cream[0])
    hspan(img, 17, 18, 20, cream[5])
    hspan(img, 19, 20, 20, cream[4])
    put(img, 21, 20, cream[2])

    put(img, 16, 21, cream[0])
    hspan(img, 17, 18, 21, cream[4])
    hspan(img, 19, 20, 21, cream[3])
    put(img, 21, 21, cream[2])

    put(img, 17, 22, cream[0])
    hspan(img, 18, 20, 22, cream[2])
    put(img, 21, 22, cream[1])

    hspan(img, 18, 20, 23, cream[0])

    return img


def validate_sprite(name: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cedar-blanket-drum": draw_cedar_blanket_drum(),
        "fa-carved-beaver-statue": draw_carved_beaver_statue(),
        "fa-ranger-sock-forms": draw_ranger_sock_forms(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()