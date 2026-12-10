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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def pset(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(px, w, h, x, y, col)


def vline(px, w, h, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(px, w, h, x, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_scoop_chair():
    """32x32 angled 3/4 chair made from a rusty iron shovel scoop on 4 short wooden legs."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Contact shadow colors
    sh_out = PAL["asphalt"][1]
    sh_core = PAL["ink"][0]

    # Wood ramp (legs & timber cradle skids)
    w0 = PAL["darkwood"][0]
    w1 = PAL["wood"][1]
    w2 = PAL["wood"][2]
    w3 = PAL["wood"][3]
    w4 = PAL["wood"][4]
    w5 = PAL["wood"][5]

    # Rust-red iron ramp + worn steel accents
    r0 = PAL["brick"][0]
    r1 = PAL["brick"][1]
    r2 = PAL["brick"][2]
    r3 = PAL["brick"][3]
    r4 = PAL["brick"][4]
    r5 = PAL["brick"][5]
    r6 = PAL["brick"][6]
    rust_ochre = PAL["rooftile"][4]
    rust_pit = PAL["orange"][1]

    st0 = PAL["steel"][0]
    st1 = PAL["steel"][1]
    st2 = PAL["steel"][2]
    st3 = PAL["steel"][3]
    st4 = PAL["steel"][4]
    st5 = PAL["steel"][5]

    # Tan leather cushion ramp
    l0 = PAL["cedar"][0]
    l1 = PAL["cedar"][1]
    l2 = PAL["cedar"][2]
    l3 = PAL["cedar"][3]
    l4 = PAL["cedar"][4]
    l5 = PAL["cedar"][5]
    l6 = PAL["cedar"][6]

    # 1. Ground contact shadows under each of the 4 legs (leaving clear gap between front legs)
    # Back-left leg shadow
    hline(px, w, h, 4, 8, 24, sh_out)
    hline(px, w, h, 3, 9, 25, sh_out)
    hline(px, w, h, 4, 8, 25, sh_core)
    hline(px, w, h, 5, 9, 26, sh_out)

    # Back-right leg shadow
    hline(px, w, h, 19, 23, 22, sh_out)
    hline(px, w, h, 18, 24, 23, sh_out)
    hline(px, w, h, 19, 23, 23, sh_core)
    hline(px, w, h, 19, 23, 24, sh_out)

    # Soft cast shadow beneath back/left skid only (x=14..21, y=25..30 stays open floor gap)
    hline(px, w, h, 9, 18, 23, sh_out)
    hline(px, w, h, 10, 17, 24, sh_out)
    hline(px, w, h, 7, 10, 27, sh_out)

    # Front-left leg shadow
    hline(px, w, h, 9, 13, 28, sh_out)
    hline(px, w, h, 8, 14, 29, sh_out)
    hline(px, w, h, 9, 13, 29, sh_core)
    hline(px, w, h, 9, 13, 30, sh_out)

    # Front-right leg shadow
    hline(px, w, h, 23, 27, 26, sh_out)
    hline(px, w, h, 22, 28, 27, sh_out)
    hline(px, w, h, 23, 27, 27, sh_core)
    hline(px, w, h, 23, 27, 28, sh_out)

    # 2. Rear short wooden legs & timber support blocks under scoop
    # Back-right leg
    draw.rectangle([19, 17, 22, 23], fill=w2, outline=w0)
    vline(px, w, h, 20, 18, 22, w3)
    vline(px, w, h, 21, 18, 22, w1)

    # Back-left leg
    draw.rectangle([4, 18, 7, 25], fill=w3, outline=w0)
    vline(px, w, h, 5, 19, 24, w4)
    vline(px, w, h, 6, 19, 24, w2)
    pset(px, w, h, 5, 19, w5)
    pset(px, w, h, 5, 22, w3)

    # Left timber block skid connecting back-left leg to front-left leg
    draw.polygon([(6, 19), (12, 22), (12, 24), (6, 21)], fill=w3, outline=w0)
    draw.line([(7, 20), (11, 22)], fill=w4)

    # Under-pan timber cross-block
    draw.polygon([(12, 21), (23, 20), (23, 22), (12, 23)], fill=w1, outline=w0)
    draw.line([(13, 22), (22, 21)], fill=w2)

    # 3. Shovel handle socket collar riveted at upper-back-left of scoop
    draw.polygon([(3, 3), (5, 2), (9, 4), (7, 7), (3, 5)], fill=st2, outline=r0)
    draw.line([(5, 3), (8, 4)], fill=st4)
    pset(px, w, h, 5, 3, st5)
    pset(px, w, h, 4, 4, st0)
    pset(px, w, h, 4, 3, st1)
    pset(px, w, h, 7, 5, r3)
    pset(px, w, h, 8, 5, r4)

    # 4. Rust-red iron shovel blade scoop (angled 3/4 view facing bottom-right)
    scoop_poly = [
        (7, 5), (11, 3), (16, 3), (20, 4), (22, 6),
        (25, 11), (28, 17), (28, 19), (25, 21), (20, 23),
        (14, 23), (10, 22), (7, 20), (4, 16), (4, 9), (5, 7),
    ]
    draw.polygon(scoop_poly, fill=r3, outline=r0)

    # Outer-left convex side wall of the shovel scoop (lit from top-left)
    outer_left_poly = [
        (7, 5), (8, 9), (9, 13), (10, 17), (11, 21),
        (10, 22), (7, 20), (4, 16), (4, 9), (5, 7),
    ]
    draw.polygon(outer_left_poly, fill=r4, outline=r0)
    draw.polygon([(5, 7), (7, 6), (8, 10), (8, 15), (5, 13), (5, 8)], fill=r5)
    draw.line([(5, 16), (7, 19), (10, 21)], fill=r2)
    pset(px, w, h, 6, 10, rust_ochre)
    pset(px, w, h, 7, 11, rust_ochre)
    pset(px, w, h, 6, 15, rust_ochre)
    pset(px, w, h, 8, 17, rust_pit)

    # Inner concave backrest bowl (self-shadowed on left curve, lit on right curve)
    draw.polygon([(8, 5), (13, 4), (13, 14), (9, 15), (8, 9)], fill=r1)
    draw.polygon([(12, 4), (15, 4), (15, 13), (12, 14)], fill=r2)
    draw.polygon([(15, 4), (18, 4), (18, 13), (15, 13)], fill=r3)
    draw.polygon([(18, 4), (21, 6), (25, 12), (26, 16), (19, 14), (18, 9)], fill=r4)
    draw.polygon([(19, 6), (21, 7), (23, 11), (20, 11)], fill=r5)

    # Rust mottling inside concave backrest
    pset(px, w, h, 20, 8, rust_ochre)
    pset(px, w, h, 22, 10, rust_ochre)
    pset(px, w, h, 21, 11, rust_pit)
    pset(px, w, h, 17, 7, rust_ochre)
    pset(px, w, h, 11, 8, r2)

    # Embossed shovel spine / frog plate down center of backrest with steel rivets
    vline(px, w, h, 14, 5, 11, r4)
    vline(px, w, h, 15, 5, 11, st3)
    vline(px, w, h, 16, 5, 11, r1)
    pset(px, w, h, 15, 12, r4)
    pset(px, w, h, 15, 6, st5)
    pset(px, w, h, 15, 7, r1)
    pset(px, w, h, 15, 9, st4)
    pset(px, w, h, 15, 10, r1)

    # Open front shovel-blade pan & worn metallic cutting edge extending past cushion
    draw.polygon([(12, 18), (24, 16), (25, 18), (14, 21)], fill=r1)
    draw.polygon([(12, 20), (26, 17), (27, 19), (24, 21), (19, 22), (13, 22)], fill=r3)
    hline(px, w, h, 13, 18, 21, r4)
    pset(px, w, h, 17, 21, rust_ochre)
    pset(px, w, h, 22, 20, rust_ochre)

    # Chipped steel-and-rust shovel cutting bevel along front lip
    draw.line([(11, 21), (14, 22), (20, 22), (25, 20), (27, 18)], fill=st4)
    draw.line([(15, 21), (20, 21), (24, 19)], fill=st3)
    pset(px, w, h, 18, 22, r5)
    pset(px, w, h, 19, 22, rust_ochre)
    draw.line([(10, 22), (14, 23), (20, 23), (25, 21), (28, 19)], fill=r0)
    hline(px, w, h, 15, 20, 23, st0)

    # Rolled top backrest rim & right swept armrest wing
    draw.line([(7, 5), (11, 3), (16, 3), (20, 4)], fill=r0)
    draw.line([(8, 5), (11, 4), (16, 4), (19, 5)], fill=r6)
    pset(px, w, h, 12, 4, st5)
    pset(px, w, h, 13, 4, st4)
    draw.line([(20, 5), (22, 7), (25, 12), (27, 17)], fill=r5)
    draw.line([(21, 5), (23, 7), (26, 12), (28, 17)], fill=r0)

    # 5. Single square tufted leather cushion nestled inside the scoop seat pan
    draw.polygon([(11, 13), (20, 11), (25, 15), (25, 17), (14, 20), (11, 15)], fill=l2, outline=l0)
    draw.polygon([(11, 13), (20, 11), (25, 15), (14, 18)], fill=l4, outline=l0)

    # Top-left leather puff & gleam
    draw.polygon([(12, 13), (19, 12), (18, 14), (13, 15)], fill=l5)
    draw.line([(13, 13), (17, 12)], fill=l6)
    pset(px, w, h, 12, 14, l6)
    pset(px, w, h, 13, 14, l6)

    # Plump front welt shading
    draw.line([(14, 18), (19, 17)], fill=l5)
    draw.line([(14, 19), (18, 18)], fill=l3)
    draw.line([(19, 18), (24, 16)], fill=l2)
    pset(px, w, h, 23, 16, l1)
    pset(px, w, h, 24, 16, l1)
    draw.line([(11, 15), (14, 20), (25, 17)], fill=l0)

    # Central tufted leather button & stitch pull-creases
    pset(px, w, h, 18, 14, l1)
    pset(px, w, h, 17, 14, l3)
    pset(px, w, h, 16, 13, l3)
    pset(px, w, h, 19, 13, l3)
    pset(px, w, h, 19, 15, l3)
    pset(px, w, h, 16, 16, l3)
    pset(px, w, h, 18, 15, l6)
    pset(px, w, h, 17, 15, l5)

    # Foreground left raised iron scoop rim overlapping the left edge of the cushion
    draw.line([(7, 5), (8, 9), (9, 13), (10, 17), (11, 21)], fill=r6)
    draw.line([(8, 10), (9, 14), (10, 18), (11, 20)], fill=r5)
    draw.line([(9, 12), (10, 16), (11, 19)], fill=r1)
    # Outer left rivets
    for rx, ry in ((6, 8), (6, 12), (8, 16)):
        pset(px, w, h, rx, ry, st4)
        pset(px, w, h, rx, ry + 1, r1)

    # 6. Foreground two short stout wooden legs
    # Front-left leg
    draw.rectangle([9, 22, 13, 29], fill=w3, outline=w0)
    vline(px, w, h, 10, 23, 28, w5)
    pset(px, w, h, 10, 28, w4)
    vline(px, w, h, 11, 23, 28, w4)
    vline(px, w, h, 12, 23, 28, w2)
    hline(px, w, h, 10, 12, 22, w1)
    pset(px, w, h, 11, 26, w2)

    # Front-right leg
    draw.rectangle([23, 20, 26, 27], fill=w2, outline=w0)
    vline(px, w, h, 24, 21, 26, w4)
    vline(px, w, h, 25, 21, 26, w1)
    pset(px, w, h, 24, 21, w2)
    pset(px, w, h, 24, 24, w3)

    return img


def draw_drip_fan():
    """32x32 pale cave flowstone curtain with rippled wavy folds and drips over a charcoal rock ledge."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Ground contact shadow
    sh_out = PAL["asphalt"][1]
    sh_core = PAL["ink"][0]

    # Charcoal boulder / rock ledge ramp
    k0 = PAL["kuro"][0]
    k1 = PAL["kuro"][1]
    k2 = PAL["kuro"][2]
    k3 = PAL["kuro"][3]
    k4 = PAL["kuro"][4]
    k5 = PAL["kuro"][5]
    k6 = PAL["kuro"][6]

    # Creamy flowstone mineral ramp + wet calcite sparkle
    c0 = PAL["cream"][0]
    c1 = PAL["cream"][1]
    c2 = PAL["cream"][2]
    c3 = PAL["cream"][3]
    c4 = PAL["cream"][4]
    c5 = PAL["cream"][5]
    c6 = PAL["cream"][6]
    gleam = PAL["white"][6]

    # 1. Ground contact shadow
    hline(px, w, h, 4, 27, 28, sh_out)
    hline(px, w, h, 5, 26, 29, sh_out)
    hline(px, w, h, 7, 23, 29, sh_core)
    hline(px, w, h, 7, 18, 30, sh_out)

    # 2. Charcoal cave boulder & overhanging rock ledge
    rock_outer = [
        (6, 3), (12, 2), (20, 2), (26, 4), (29, 8),
        (29, 16), (28, 24), (26, 27), (5, 27), (3, 24),
        (2, 15), (3, 7),
    ]
    draw.polygon(rock_outer, fill=k2, outline=k0)

    # 3/4 Top plane of the dark rock shelf ( ~35% of object height )
    rock_top = [
        (6, 3), (12, 2), (20, 2), (26, 4),
        (28, 8), (26, 11), (5, 11), (3, 7),
    ]
    draw.polygon(rock_top, fill=k4, outline=k0)
    draw.polygon([(18, 3), (25, 4), (28, 8), (25, 10), (19, 8)], fill=k3)

    # Top-left rock ridge highlights & surface cracks
    draw.line([(6, 4), (12, 3), (18, 3)], fill=k5)
    draw.line([(4, 7), (6, 4)], fill=k6)
    draw.line([(4, 8), (7, 10)], fill=k5)
    draw.line([(6, 6), (8, 8)], fill=k2)
    draw.line([(22, 5), (25, 7)], fill=k2)

    # Left exposed craggy rock buttress
    draw.polygon([(3, 9), (6, 11), (6, 19), (3, 16)], fill=k3)
    draw.line([(3, 10), (4, 14)], fill=k4)
    pset(px, w, h, 4, 11, k5)
    draw.polygon([(4, 18), (6, 20), (6, 26), (4, 24)], fill=k2)
    draw.line([(4, 18), (6, 19)], fill=k3)
    draw.line([(4, 17), (6, 18)], fill=k1)

    # Right shaded craggy rock buttress
    draw.polygon([(25, 10), (28, 9), (28, 23), (26, 26), (24, 22)], fill=k1)
    draw.polygon([(25, 11), (27, 10), (27, 16), (25, 17)], fill=k2)
    pset(px, w, h, 26, 11, k3)

    # Deep recessed cave undercut shadow beneath the rock shelf (contrasts with hanging drips)
    draw.polygon([(6, 12), (25, 12), (25, 27), (6, 27)], fill=k0)
    hline(px, w, h, 6, 8, 26, k1)
    hline(px, w, h, 18, 24, 26, k1)
    hline(px, w, h, 19, 23, 25, k1)
    pset(px, w, h, 22, 25, k2)

    # 3. 3/4 Top-plane terraced travertine / rimstone pools feeding the curtain
    # Upper crescent terrace pool
    draw.polygon([(10, 5), (14, 4), (19, 5), (21, 7), (16, 8), (9, 7)], fill=c3, outline=c1)
    hline(px, w, h, 11, 18, 5, c2)
    hline(px, w, h, 10, 19, 6, c3)
    draw.line([(9, 7), (13, 8), (18, 8), (21, 7)], fill=c5)
    hline(px, w, h, 11, 15, 8, c6)

    # Lower fanning spillover terrace at front lip of rock shelf
    draw.polygon([(7, 9), (11, 8), (20, 8), (24, 9), (25, 11), (6, 11)], fill=c4)
    pset(px, w, h, 6, 10, c0)
    pset(px, w, h, 25, 10, c0)
    draw.line([(8, 9), (14, 10), (22, 9)], fill=c3)
    draw.line([(6, 11), (10, 10), (15, 11), (20, 10), (25, 11)], fill=c6)
    pset(px, w, h, 9, 10, gleam)
    pset(px, w, h, 19, 10, gleam)

    # 4. Rippled hanging flowstone curtain with asymmetric wavy folds & sharp stalactite drip tips
    # Staggered pointed icicle hemline across x = 6..25 (6 slender asymmetric folds, never chunky teeth)
    hem_by_x = {
        6: 18,
        7: 21,   # Pointed drip tip 1
        8: 18,
        9: 22,
        10: 26,
        11: 28,  # Continuous cascade into small floor splash apron
        12: 27,
        13: 21,
        14: 26,  # Pointed drip tip 3
        15: 20,
        16: 24,
        17: 27,  # Pointed drip tip 4
        18: 23,
        19: 19,
        20: 22,
        21: 25,  # Pointed drip tip 5
        22: 19,
        23: 17,
        24: 21,  # Pointed drip tip 6
        25: 16,
    }

    # Fold wave centers at top (y=11) that fan & undulate downward
    for x in range(6, 26):
        y_end = hem_by_x[x]
        for y in range(11, y_end + 1):
            dy = y - 11
            # Subtle S-wave + outward fan displacement for organic cave drapery pleats
            fan_shift = (x - 15.5) * 0.06 * dy
            s_wave = math.sin(dy * 0.55 + x * 0.35) * 0.65
            eff_x = x - fan_shift + s_wave

            # Periodic wavy pleat phase across the curtain width
            pleat = math.sin((eff_x - 6.2) * (2.0 * math.pi / 3.45))
            # Horizontal concentric mineral growth ripples
            ripple = math.sin(dy * 1.15 + math.sin(eff_x * 0.9) * 1.1)

            shade_val = pleat * 0.72 + ripple * 0.28
            # Shade right side slightly cooler/deeper per top-left lighting
            shade_val -= (x - 6) * 0.018

            if shade_val > 0.52:
                col = c6
            elif shade_val > 0.18:
                col = c5
            elif shade_val > -0.18:
                col = c4
            elif shade_val > -0.50:
                col = c3
            elif shade_val > -0.78:
                col = c2
            else:
                col = c1

            pset(px, w, h, x, y, col)

    # Reinforce diagonal S-curved deep fold valleys so individual wavy curtain pleats read crisply at 1x
    crease_paths = [
        [(8, 12), (8, 14), (9, 16), (8, 18)],
        [(13, 12), (12, 15), (13, 18), (13, 21)],
        [(15, 12), (15, 15), (16, 18), (15, 20)],
        [(19, 12), (19, 15), (20, 17), (19, 19)],
        [(22, 12), (23, 15), (22, 18)],
    ]
    for path in crease_paths:
        draw.line(path, fill=c1)
        for cx, cy in path:
            if cx + 1 <= 24 and cy <= hem_by_x.get(cx + 1, 0):
                pset(px, w, h, cx + 1, cy, c5)

    # Reinforce bright top-left ridges & gleaming wet stalactite tips
    ridge_highlights = [
        [(6, 12), (7, 15), (7, 19), (7, 21)],
        [(10, 12), (10, 16), (11, 20), (11, 25)],
        [(14, 14), (14, 19), (14, 24), (14, 26)],
        [(16, 13), (17, 17), (17, 22), (17, 27)],
        [(20, 13), (21, 18), (21, 23), (21, 25)],
        [(24, 13), (24, 17), (24, 21)],
    ]
    for rpath in ridge_highlights:
        draw.line(rpath, fill=c5)
        tx, ty = rpath[-1]
        pset(px, w, h, tx, ty, c6)
        pset(px, w, h, rpath[0][0], rpath[0][1], c6)

    # Pinpoint wet mineral sparkles on top-left drapery crests
    for gx, gy in ((7, 13), (10, 14), (11, 18), (17, 16), (7, 21), (17, 27)):
        pset(px, w, h, gx, gy, gleam)

    # Flowstone material outlines on outer curtain edges and high recessed arch valleys (cream[0])
    vline(px, w, h, 5, 11, 16, c0)
    pset(px, w, h, 6, 19, c0)
    vline(px, w, h, 26, 11, 15, c0)
    pset(px, w, h, 25, 17, c0)
    for vx in (8, 13, 15, 19, 22, 23):
        pset(px, w, h, vx, hem_by_x[vx] + 1, c0)

    # Small terraced cream mineral splash-apron on the cave floor beneath the longest fold
    hline(px, w, h, 8, 14, 28, c5)
    pset(px, w, h, 10, 28, c6)
    pset(px, w, h, 11, 28, c6)
    hline(px, w, h, 7, 15, 29, c3)
    hline(px, w, h, 9, 13, 29, c4)
    pset(px, w, h, 7, 29, c0)
    pset(px, w, h, 15, 29, c0)
    hline(px, w, h, 8, 14, 30, c0)

    # Distinct falling / clinging calcite drips at the lower edge (against dark k0 cave undercut)
    # Drip below left tip (7, 21)
    pset(px, w, h, 7, 23, gleam)
    pset(px, w, h, 7, 24, c4)

    # Tiny splash stalagmite bead below center-right tip (17, 27)
    pset(px, w, h, 17, 29, c6)
    pset(px, w, h, 18, 29, c2)

    # Suspended droplet below right-mid tip (21, 25)
    pset(px, w, h, 21, 27, c6)

    # Suspended droplet below far-right tip (24, 21)
    pset(px, w, h, 24, 23, c5)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cave-scoop-chair": (draw_scoop_chair(), (32, 32)),
        "fa-cave-drip-fan": (draw_drip_fan(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()