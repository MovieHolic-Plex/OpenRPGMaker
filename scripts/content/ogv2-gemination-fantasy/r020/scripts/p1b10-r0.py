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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height and color is not None:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def paint_rows(img, row_specs):
    for y, x0, colors in row_specs:
        for i, c in enumerate(colors):
            if c is not None:
                put(img, x0 + i, y, c)


def paint_ascii(img, x0, y0, lines, cmap):
    for dy, line in enumerate(lines):
        tokens = line.split()
        for dx, tok in enumerate(tokens):
            if tok != ".":
                put(img, x0 + dx, y0 + dy, cmap[tok])


def draw_broom_bundle():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow (opaque dark ramp shades)
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]
    hline(img, 4, 27, 42, SH_OUT)
    hline(img, 3, 28, 43, SH_OUT)
    hline(img, 5, 26, 43, SH_IN)
    hline(img, 2, 29, 44, SH_OUT)
    hline(img, 4, 27, 44, SH_IN)
    hline(img, 3, 28, 45, SH_OUT)
    hline(img, 5, 26, 45, SH_IN)
    hline(img, 4, 10, 46, SH_OUT)
    hline(img, 12, 19, 46, SH_OUT)
    hline(img, 21, 27, 46, SH_OUT)

    # Wood shades for three crooked handles
    W0 = PAL["wood"][0]
    W1 = PAL["wood"][2]
    W2 = PAL["wood"][4]
    W3 = PAL["wood"][5]
    W4 = PAL["wood"][6]
    W5 = PAL["cedar"][5]

    C1 = PAL["cedar"][1]
    C2 = PAL["cedar"][2]
    C3 = PAL["cedar"][3]
    C4 = PAL["cedar"][4]
    C5 = PAL["cedar"][5]

    # Violet binding shades
    V0 = PAL["ink"][0]
    V1 = PAL["ink"][1]
    V2 = PAL["ink"][2]
    V3 = PAL["rooftile"][1]
    V4 = PAL["concrete"][1]
    V5 = PAL["white"][0]
    V6 = PAL["white"][1]

    # Golden bristle shades
    G0 = PAL["yellow"][0]
    G1 = PAL["yellow"][1]
    G2 = PAL["yellow"][2]
    G3 = PAL["yellow"][3]
    G4 = PAL["yellow"][4]
    G5 = PAL["yellow"][5]

    # Back collar of violet binding & dark bundle interior (behind handles)
    hline(img, 8, 23, 19, V0)
    hline(img, 7, 24, 20, V0)
    hline(img, 8, 23, 20, V2)
    hline(img, 6, 25, 21, V0)
    hline(img, 7, 24, 21, V1)

    # Golden straw tufts peeking above binding behind/around handles
    for tx, c_top, c_mid in [(7, G4, G3), (8, G3, G2), (23, G3, G2), (24, G2, G1)]:
        put(img, tx, 19, G0)
        put(img, tx, 20, c_top)
        put(img, tx, 21, c_mid)

    # Left crooked handle (fans top-left with an organic crooked dog-leg)
    left_handle = [
        (3, 3, [W0, W0, W0]),
        (4, 2, [W0, W5, W5, W4, W0]),
        (5, 2, [W0, W4, W3, W2, W0]),
        (6, 3, [W0, W4, W3, W1, W0]),
        (7, 4, [W0, W3, W2, W1, W0]),
        (8, 5, [W0, W3, W2, W1, W0]),
        (9, 6, [W0, W4, W3, W1, W0]),
        (10, 6, [W0, W3, W2, W1, W0]),
        (11, 5, [W0, W4, W3, W1, W0]),
        (12, 5, [W0, W3, W2, W1, W0]),
        (13, 6, [W0, W3, W1, W2, W0]),
        (14, 6, [W0, W3, W2, W1, W0]),
        (15, 7, [W0, W3, W2, W1, W0]),
        (16, 7, [W0, W3, W2, W1, W0]),
        (17, 8, [W0, W3, W2, W1, W0]),
        (18, 8, [W0, W3, W2, W1, W0]),
        (19, 9, [W0, W3, W2, W1, W0]),
        (20, 9, [W0, W3, W2, W1, W0]),
        (21, 9, [W0, W2, W1, W1, W0]),
        (22, 9, [W0, W1, W1, W0]),
    ]
    paint_rows(img, left_handle)

    # Center crooked handle (tallest, S-bend crook + pruned knot)
    center_handle = [
        (1, 14, [W0, W0, W0]),
        (2, 13, [W0, C5, C5, C4, W0]),
        (3, 13, [W0, C4, C3, C2, W0]),
        (4, 13, [W0, C4, C3, C1, W0]),
        (5, 14, [W0, C4, C3, C1, W0]),
        (6, 14, [W0, C3, C2, C1, W0]),
        (7, 15, [W0, C4, C3, C1, W0]),
        (8, 15, [W0, C3, C2, C1, C2, W0]),
        (9, 15, [W0, C3, C2, C1, W0]),
        (10, 14, [W0, C4, C3, C1, W0]),
        (11, 14, [W0, C3, C2, C1, W0]),
        (12, 13, [W0, C4, C3, C1, W0]),
        (13, 13, [W0, C3, C2, C1, W0]),
        (14, 13, [W0, C3, C1, C2, W0]),
        (15, 14, [W0, C4, C3, C1, W0]),
        (16, 14, [W0, C3, C2, C1, W0]),
        (17, 14, [W0, C3, C2, C1, W0]),
        (18, 14, [W0, C3, C2, C1, W0]),
        (19, 14, [W0, C3, C2, C1, W0]),
        (20, 14, [W0, C3, C2, C1, W0]),
        (21, 14, [W0, C2, C1, C1, W0]),
        (22, 14, [W0, C1, C1, C1, W0]),
    ]
    paint_rows(img, center_handle)

    # Right crooked handle (fans top-right with outward dog-leg bend)
    right_handle = [
        (3, 26, [W0, W0, W0]),
        (4, 25, [W0, W5, W4, W3, W0]),
        (5, 25, [W0, W4, W3, W1, W0]),
        (6, 24, [W0, W4, W3, W1, W0]),
        (7, 23, [W0, W3, W2, W1, W0]),
        (8, 23, [W0, W3, W2, W1, W0]),
        (9, 24, [W0, W4, W2, W1, W0]),
        (10, 24, [W0, W3, W1, W2, W0]),
        (11, 23, [W0, W4, W2, W1, W0]),
        (12, 22, [W0, W3, W2, W1, W0]),
        (13, 21, [W0, W3, W2, W1, W0]),
        (14, 21, [W0, W3, W2, W1, W0]),
        (15, 20, [W0, W3, W2, W1, W0]),
        (16, 20, [W0, W3, W2, W1, W0]),
        (17, 19, [W0, W3, W2, W1, W0]),
        (18, 19, [W0, W3, W2, W1, W0]),
        (19, 19, [W0, W3, W2, W1, W0]),
        (20, 19, [W0, W3, W2, W1, W0]),
        (21, 19, [W0, W2, W1, W1, W0]),
        (22, 19, [W0, W1, W1, W0]),
    ]
    paint_rows(img, right_handle)

    # Tiny golden straw flecks wedged between handles at y=20..21
    put(img, 13, 20, G3)
    put(img, 13, 21, G2)
    put(img, 18, 20, G2)
    put(img, 18, 21, G1)

    # Three blunt golden brush heads planted side by side (y=29..45)
    # Drawn before front face of binding so binding cleanly overlaps their upper neck
    for y in range(29, 45):
        # Left brush head: x=2..11 (flares at y=30..32, blunt bottom at y=44)
        lx0 = 5 if y == 29 else (4 if y == 30 else (3 if y in (31, 44) else 2))
        lx1 = 11
        if y <= 43:
            for x in range(lx0, lx1 + 1):
                if x == lx0 or x == 11:
                    c = G0
                elif y == 30:
                    c = G1
                elif y in (31, 32):
                    c = G5 if x <= 5 else (G4 if x <= 8 else G3)
                elif y == 33:
                    c = G4 if x <= 6 else (G3 if x <= 9 else G2)
                elif y == 34:
                    # Stitched twine groove across head
                    c = G1 if (x % 2 == 0) else G2
                elif y == 35:
                    c = G4 if x <= 6 else G3
                else:
                    # Vertical straw bristle strands + blunt tip cuts
                    strand = [G3, G4, G3, G2, G4, G3, G2, G1][(x - 3) % 8]
                    if y >= 42 and x in (5, 8):
                        strand = G1 if y == 42 else G0
                    c = strand
                put(img, x, y, c)
        elif y == 44:
            hline(img, 3, 10, 44, G0)

        # Right brush head: x=20..29 (shaded slightly darker from top-left light)
        rx0 = 20
        rx1 = 26 if y == 29 else (27 if y == 30 else (28 if y in (31, 44) else 29))
        if y <= 43:
            for x in range(rx0, rx1 + 1):
                if x == 20 or x == rx1:
                    c = G0
                elif y == 30:
                    c = G0 if x >= 25 else G1
                elif y in (31, 32):
                    c = G4 if x <= 23 else (G3 if x <= 26 else G2)
                elif y == 33:
                    c = G3 if x <= 24 else (G2 if x <= 26 else G1)
                elif y == 34:
                    c = G1 if (x % 2 == 1) else G0
                elif y == 35:
                    c = G3 if x <= 24 else G2
                else:
                    strand = [G3, G2, G3, G1, G2, G2, G1, G1][(x - 21) % 8]
                    if y >= 42 and x in (23, 26):
                        strand = G1 if y == 42 else G0
                    c = strand
                put(img, x, y, c)
        elif y == 44:
            hline(img, 21, 28, 44, G0)

    # Center brush head: x=11..20, y=30..45 (planted 1px forward in 3/4 view)
    for y in range(30, 46):
        if y <= 44:
            for x in range(11, 21):
                if x in (11, 20):
                    c = G0
                elif y == 30:
                    c = G1
                elif y in (31, 32):
                    c = G5 if x <= 14 else (G4 if x <= 17 else G3)
                elif y == 33:
                    c = G4 if x <= 15 else (G3 if x <= 18 else G2)
                elif y == 34:
                    c = G2 if (x % 2 == 0) else G1
                elif y == 35:
                    c = G5 if x in (13, 14) else (G4 if x <= 17 else G3)
                else:
                    strand = [G3, G4, G3, G2, G4, G3, G2, G1][(x - 12) % 8]
                    if y >= 43 and x in (14, 17):
                        strand = G1 if y == 43 else G0
                    c = strand
                put(img, x, y, c)
        else:
            hline(img, 12, 19, 45, G0)

    # Wide violet binding (y=21..30, x=5..26) with 3/4 top bevel, horizontal pleats & central knot
    binding_map = {
        "0": V0,
        "1": V1,
        "2": V2,
        "3": V3,
        "4": V4,
        "5": V5,
        "6": V6,
    }
    binding_ascii = [
        ". 0 6 6 5 . . . . . . . . . . . . 4 4 2 0 .",
        "0 6 6 6 6 0 0 0 0 0 0 0 0 0 0 0 0 5 4 4 2 0",
        "0 5 6 6 6 6 6 5 6 6 6 6 5 5 4 5 5 4 4 2 1 0",
        "0 5 5 5 4 5 5 4 6 6 5 4 4 2 4 4 4 2 2 2 1 0",
        "0 2 4 2 2 2 2 1 5 5 4 2 1 1 2 2 1 1 1 1 1 0",
        "0 5 6 5 5 5 4 2 4 6 5 4 4 2 4 4 4 2 2 2 1 0",
        "0 4 5 4 4 4 2 1 2 5 4 2 2 1 2 3 2 2 1 1 1 0",
        "0 5 5 4 4 5 4 2 1 0 0 2 4 2 4 4 2 2 2 1 1 0",
        ". 0 0 3 3 3 2 1 3 4 4 3 3 1 3 2 2 1 1 0 0 .",
        ". . . 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 . . .",
    ]
    paint_ascii(img, 5, 21, binding_ascii, binding_map)

    return img


def draw_staff_quiver():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Contact shadow
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]
    hline(img, 6, 25, 43, SH_OUT)
    hline(img, 5, 26, 44, SH_OUT)
    hline(img, 7, 24, 44, SH_IN)
    hline(img, 6, 25, 45, SH_OUT)
    hline(img, 8, 23, 45, SH_IN)
    hline(img, 9, 22, 46, SH_OUT)

    # Blue ceramic ramp + specular glaze
    B0 = PAL["blue"][0]
    B1 = PAL["blue"][1]
    B2 = PAL["blue"][2]
    B3 = PAL["blue"][3]
    B4 = PAL["blue"][4]
    B5 = PAL["blue"][5]
    B6 = PAL["glass"][6]
    K0 = PAL["ink"][0]

    # Cream crescent glaze shades
    CR2 = PAL["cream"][3]
    CR3 = PAL["cream"][4]
    CR4 = PAL["cream"][5]
    CR5 = PAL["cream"][6]

    # Back rim & open dark mouth of squat blue floor jar (3/4 top-down mouth y=22..28)
    hline(img, 10, 21, 22, B0)
    hline(img, 8, 23, 23, B0)
    hline(img, 10, 16, 23, B5)
    hline(img, 17, 21, 23, B4)
    for y in range(24, 29):
        hline(img, 7, 24, y, B0)
        put(img, 8, y, B4)
        put(img, 23, y, B2)
        for x in range(9, 23):
            c = K0 if x <= 14 else (B0 if x <= 19 else B1)
            put(img, x, y, c)

    # Left staff: stout forked wooden staff (wood ramp + cedar top end-grain)
    W0 = PAL["wood"][0]
    W1 = PAL["wood"][2]
    W2 = PAL["wood"][3]
    W3 = PAL["wood"][4]
    W4 = PAL["wood"][5]
    W5 = PAL["wood"][6]
    W6 = PAL["cedar"][5]

    fork_right_prong = [
        (2, 11, [W0, W0, W0]),
        (3, 10, [W0, W6, W5, W4, W0]),
        (4, 10, [W0, W5, W4, W2, W0]),
        (5, 10, [W0, W4, W2, W0]),
        (6, 10, [W0, W4, W2, W0]),
        (7, 9, [W0, W4, W3, W1, W0]),
        (8, 9, [W0, W4, W2, W0]),
        (9, 8, [W0, W4, W3, W1, W0]),
        (10, 8, [W0, W4, W3, W1, W0]),
    ]
    fork_left_prong = [
        (3, 3, [W0, W0, W0]),
        (4, 2, [W0, W6, W5, W4, W0]),
        (5, 2, [W0, W5, W4, W2, W0]),
        (6, 2, [W0, W4, W3, W1, W0]),
        (7, 3, [W0, W4, W2, W0]),
        (8, 3, [W0, W4, W3, W1, W0]),
        (9, 4, [W0, W4, W2, W0]),
        (10, 4, [W0, W4, W3, W2, W0]),
    ]
    fork_shaft = [
        (11, 5, [W0, W4, W3, W5, W4, W3, W1, W0]),
        (12, 6, [W0, W4, W3, W3, W2, W1, W0]),
        (13, 7, [W0, W4, W3, W2, W1, W0]),
        (14, 7, [W0, W4, W3, W2, W1, W0]),
        (15, 8, [W0, W4, W3, W1, W0]),
        (16, 8, [W0, W5, W3, W2, W0]),
        (17, 8, [W0, W4, W3, W2, W1, W0]),
        (18, 8, [W0, W4, W2, W3, W1, W0]),
        (19, 9, [W0, W4, W3, W1, W0]),
        (20, 9, [W0, W4, W3, W1, W0]),
        (21, 9, [W0, W4, W3, W1, W0]),
        (22, 9, [W0, W4, W3, W2, W1, W0]),
        (23, 9, [W0, W3, W2, W2, W1, W0]),
        (24, 10, [W0, W3, W2, W1, W0]),
        (25, 10, [W0, W2, W1, W1, W0]),
        (26, 10, [W0, W2, W1, W1, W0]),
        (27, 10, [W0, W1, W1, W1, W0]),
    ]
    paint_rows(img, fork_right_prong)
    paint_rows(img, fork_left_prong)
    paint_rows(img, fork_shaft)

    # Right staff: stout spiral-tipped wooden staff (warm floorwood/cedar ramp)
    S0 = PAL["wood"][0]
    S1 = PAL["floorwood"][1]
    S2 = PAL["floorwood"][2]
    S3 = PAL["floorwood"][3]
    S4 = PAL["floorwood"][4]
    S5 = PAL["floorwood"][5]
    S6 = PAL["cedar"][6]

    spiral_cmap = {
        "O": S0,
        "S": S1,
        "D": S2,
        "M": S3,
        "L": S4,
        "H": S5,
        "T": S6,
    }
    spiral_head = [
        ". . . . O O O O O O O . . . .",
        ". . . O T H H L L L M O O . .",
        ". . O T L M O O O O L M D O .",
        ". O H L O . . . . . . O M D O",
        ". O L M O . . O O O . . O M O",
        "O H L O . . O T H M O . O M O",
        "O L M O . . O L M D O . O M O",
        "O L M O . . O M O O . . O M O",
        "O L M O . . O L M O . O L D O",
        ". O L M O . . O H L L L D O .",
        ". O L M O . . . O M M D O . .",
        ". O L M D O . . . O O O . . .",
        ". . O H L M O . . . . . . . .",
        ". . O L M D O . . . . . . . .",
    ]
    paint_ascii(img, 15, 1, spiral_head, spiral_cmap)

    spiral_shaft = [
        (15, 17, [S0, S4, S3, S2, S0]),
        (16, 17, [S0, S5, S4, S2, S0]),
        (17, 17, [S0, S4, S3, S2, S0]),
        (18, 17, [S0, S4, S3, S2, S0]),
        (19, 17, [S0, S4, S2, S3, S0]),
        (20, 17, [S0, S4, S3, S2, S0]),
        (21, 17, [S0, S4, S3, S1, S0]),
        (22, 17, [S0, S3, S2, S1, S0]),
        (23, 17, [S0, S3, S2, S1, S0]),
        (24, 16, [S0, S3, S2, S1, S0]),
        (25, 16, [S0, S2, S1, S1, S0]),
        (26, 16, [S0, S2, S1, S1, S0]),
        (27, 16, [S0, S1, S1, S1, S0]),
    ]
    paint_rows(img, spiral_shaft)

    # Squat blue ceramic floor jar front lip, rounded belly & foot ring (occluding staff bases)
    # Front lip curve (y=26..29)
    put(img, 7, 26, B0)
    put(img, 8, 26, B5)
    put(img, 9, 26, B0)
    put(img, 22, 26, B0)
    put(img, 23, 26, B2)
    put(img, 24, 26, B0)

    put(img, 7, 27, B0)
    put(img, 8, 27, B5)
    put(img, 9, 27, B4)
    hline(img, 10, 21, 27, B0)
    put(img, 22, 27, B3)
    put(img, 23, 27, B2)
    put(img, 24, 27, B0)

    lip_28 = [B0, B4, B5, B6, B5, B5, B4, B4, B4, B3, B3, B3, B2, B2, B2, B1, B1, B0]
    paint_rows(img, [(28, 7, lip_28)])

    # Neck groove right under rolled lip (y=29, x=6..25)
    for x in range(6, 26):
        if x in (6, 25):
            c = B0
        elif x <= 10:
            c = B3
        elif x <= 18:
            c = B2
        else:
            c = B1
        put(img, x, y=29, color=c)

    # Squat belly & foot ring (y=30..45)
    belly_spans = {
        30: (5, 26),
        31: (4, 27),
        32: (4, 27),
        33: (4, 27),
        34: (4, 27),
        35: (4, 27),
        36: (4, 27),
        37: (4, 27),
        38: (4, 27),
        39: (4, 27),
        40: (5, 26),
        41: (5, 26),
        42: (6, 25),
        43: (6, 25),
        44: (8, 23),
        45: (10, 21),
    }

    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            if y == 45 or x == x0 or x == x1:
                c = B0
            elif y == 44:
                c = B2 if x <= 13 else B1
            elif y == 43:
                # Ceramic foot ring ridge
                c = B4 if x <= 10 else (B3 if x <= 16 else (B2 if x <= 21 else B1))
            elif y == 42:
                # Recessed crease above foot ring
                c = B2 if x <= 13 else B1
            else:
                # Glossy 3D spherical/cylindrical blue glaze with top-left light & subtle right rim bounce
                if x == x1 - 1 and 33 <= y <= 39:
                    c = B2
                elif x >= x1 - 3 or y >= 41:
                    c = B1
                elif x >= 19 or (y == 40 and x >= 16):
                    c = B2
                elif y <= 32 and 6 <= x <= 10:
                    c = B5
                elif x <= 11 and y <= 37:
                    c = B4
                else:
                    c = B3
            put(img, x, y, c)

    # Specular ceramic glaze sparkle on upper-left shoulder
    put(img, 7, 30, B6)
    put(img, 8, 30, B6)
    put(img, 7, 31, B6)
    put(img, 6, 32, B5)

    # Cream crescent glazed across the jar's belly (x=10..20, y=32..40)
    crescent_lines = [
        ". . C C . . . . . . .",
        ". C C . . . . . . . .",
        "C C C . . . . . . . .",
        "C C C . . . . . . . .",
        "C C C C . . . . . . .",
        ". C C C C . . . . . C",
        ". C C C C C C . . C C",
        ". . C C C C C C C C .",
        ". . . . C C C C C . .",
    ]
    for dy, line in enumerate(crescent_lines):
        y = 32 + dy
        for dx, tok in enumerate(line.split()):
            if tok == "C":
                x = 10 + dx
                if x <= 12 and y <= 36:
                    cc = CR5
                elif x <= 15 and y <= 38:
                    cc = CR4
                elif x <= 18 and y <= 39:
                    cc = CR3
                else:
                    cc = CR2
                put(img, x, y, cc)

    return img


def draw_magic_lantern_projector():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow underneath box & between brass feet
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]
    hline(img, 5, 26, 26, SH_OUT)
    hline(img, 4, 27, 27, SH_OUT)
    hline(img, 7, 24, 27, SH_IN)
    hline(img, 4, 27, 28, SH_OUT)
    hline(img, 6, 25, 28, SH_IN)
    hline(img, 5, 26, 29, SH_OUT)
    hline(img, 9, 22, 29, SH_IN)
    hline(img, 9, 22, 30, SH_OUT)

    # Violet ramp for lantern box & stepped vent
    V0 = PAL["ink"][0]
    V1 = PAL["ink"][1]
    V2 = PAL["ink"][2]
    V3 = PAL["rooftile"][1]
    V4 = PAL["concrete"][1]
    V5 = PAL["white"][0]
    V6 = PAL["white"][1]
    V7 = PAL["white"][2]

    # Brass & glowing yellow glass shades
    B0 = PAL["yellow"][0]
    B1 = PAL["yellow"][1]
    B2 = PAL["yellow"][2]
    B3 = PAL["yellow"][3]
    B4 = PAL["yellow"][4]

    G1 = PAL["orange"][2]
    G2 = PAL["orange"][3]
    G3 = PAL["yellow"][3]
    G4 = PAL["yellow"][4]
    G5 = PAL["orange"][5]
    G6 = PAL["yellow"][5]
    G7 = PAL["cream"][6]

    # Rear brass feet peeking out at sides in 3/4 view (y=21..24)
    for ry in range(21, 25):
        put(img, 3, ry, B0)
        put(img, 4, ry, B0 if ry in (21, 24) else B2)
        put(img, 28, ry, B0)
        put(img, 27, ry, B0 if ry in (21, 24) else B1)

    # Front brass feet (splayed claw/bracket feet, y=25..29)
    front_left_foot = [
        (25, 5, [B0, B3, B3, B2, B0]),
        (26, 4, [B0, B4, B3, B2, B1, B0]),
        (27, 4, [B0, B4, B3, B2, B0]),
        (28, 4, [B0, B3, B2, B1, B0]),
        (29, 4, [B0, B0, B0, B0]),
    ]
    front_right_foot = [
        (25, 22, [B0, B2, B2, B1, B0]),
        (26, 22, [B0, B2, B3, B2, B1, B0]),
        (27, 23, [B0, B3, B2, B1, B0]),
        (28, 23, [B0, B2, B1, B1, B0]),
        (29, 24, [B0, B0, B0, B0]),
    ]
    paint_rows(img, front_left_foot)
    paint_rows(img, front_right_foot)

    # Squat violet lantern box: top plane (y=6..13) + front face (y=14..25)
    hline(img, 6, 25, 6, V0)
    for x in range(5, 27):
        put(img, x, 7, V0 if x in (5, 26) else (V6 if x <= 14 else V5))

    for y in range(8, 13):
        for x in range(4, 28):
            if x in (4, 27):
                c = V0
            elif (x, y) in ((6, 8), (25, 8), (6, 11), (25, 11)):
                # Top corner rivets
                c = V7 if x == 6 else V4
            elif x <= 12 and y <= 11:
                c = V6
            elif x <= 20:
                c = V5
            else:
                c = V4
            put(img, x, y, c)

    # Cast shadow from stepped vent onto right side of box top plane
    for sy in range(8, 11):
        put(img, 24, sy, V2)
    hline(img, 9, 24, 11, V4)

    # Crisp 3/4 front horizontal bevel edge of violet box (y=13)
    for x in range(4, 28):
        if x in (4, 27):
            c = V0
        elif x <= 10:
            c = V7
        elif x <= 21:
            c = V6
        else:
            c = V5
        put(img, x, 13, c)

    # Front vertical face of violet box (y=14..25)
    for y in range(14, 25):
        for x in range(4, 28):
            if x in (4, 27):
                c = V0
            elif y == 14:
                c = V2 if x <= 20 else V1
            elif x == 5:
                c = V6 if y in (16, 23) else V5
            elif x == 6:
                c = V4
            elif x == 7:
                c = V2
            elif x == 24:
                c = V1
            elif x == 25:
                c = V4 if y in (16, 23) else V2
            elif x == 26:
                c = V1
            else:
                # Warm plum glow reflection around the yellow glass lens
                if 16 <= y <= 23 and x in (8, 9, 22, 23):
                    c = V3
                elif x <= 15:
                    c = V4 if y <= 18 else V2
                else:
                    c = V2 if y <= 17 else V1
            put(img, x, y, c)

    hline(img, 4, 27, 25, V0)

    # Stepped vent on top (y=1..10)
    vent_cmap = {
        "0": V0,
        "1": V1,
        "2": V2,
        "4": V4,
        "5": V5,
        "6": V6,
        "7": V7,
        "a": G1,
        "b": G2,
    }
    vent_ascii = [
        ". . . . 0 0 0 0 0 0 0 0 . . . .",
        ". . . 0 7 7 6 6 6 6 5 5 0 . . .",
        ". . . 0 6 6 6 5 5 5 5 4 0 . . .",
        ". . 0 7 7 6 6 6 5 5 4 4 2 0 . .",
        ". 0 0 0 a 0 b 0 0 a 0 0 0 0 0 .",
        "0 6 6 6 0 0 0 0 0 0 0 0 5 5 4 0",
        "0 7 6 6 6 6 6 5 5 5 5 5 5 4 4 0",
        "0 4 0 a 0 4 0 b 0 2 0 a 0 2 1 0",
        "0 4 4 2 2 4 2 2 2 2 1 1 1 2 1 0",
        "0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0",
    ]
    paint_ascii(img, 8, 1, vent_ascii, vent_cmap)

    # Broad projecting lens of yellow glass in brass barrel/bezel (x=9..22, y=12..26)
    lens_cmap = {
        "O": B0,
        "d": B1,
        "m": B2,
        "l": B3,
        "h": B4,
        "1": G1,
        "2": G2,
        "3": G3,
        "4": G4,
        "5": G5,
        "6": G6,
        "7": G7,
    }
    lens_ascii = [
        ". . O O O O O O O O O O . .",
        ". O l h h l l m m d d d O .",
        ". O l h h l l l m m d d O .",
        "O l h d 1 2 2 2 2 1 m m d O",
        "O h d 2 6 7 6 4 4 3 2 m d O",
        "O l 1 6 7 6 4 4 4 4 3 2 d O",
        "O l 2 6 4 4 4 5 5 4 3 2 d O",
        "O m 2 4 4 5 6 6 5 4 4 3 d O",
        "O m 2 3 4 5 6 6 5 5 4 3 d O",
        "O m 2 3 4 4 5 5 6 5 4 3 d O",
        "O d m 2 3 4 4 5 5 4 3 m d O",
        "O d m m 2 3 4 4 3 2 l m d O",
        ". O d m m l l l m m d d O .",
        ". . O O d d d d d d O O . .",
        ". . . . O O O O O O . . . .",
    ]
    paint_ascii(img, 9, 12, lens_ascii, lens_cmap)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-broom-bundle", (32, 48), draw_broom_bundle()),
        ("fa-staff-quiver", (32, 48), draw_staff_quiver()),
        ("fa-magic-lantern-projector", (32, 32), draw_magic_lantern_projector()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()