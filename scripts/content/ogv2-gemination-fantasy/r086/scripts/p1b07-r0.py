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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def draw_square_end_block(img, x0, y0, ramp, scuff_col, socket_side=None):
    """
    Draws a chunky 9x7 3/4-view broad square wooden dumbbell end block at (x0..x0+8, y0..y0+6).
    Top plane: y0+1..y0+3 (with front bevel at y0+3), Front/side planes: y0+4..y0+5, Outlines: y0 & y0+6.
    """
    c_out = ramp[0]
    c_dark = ramp[1]
    c_mid = ramp[2]
    c_lit = ramp[3]
    c_hi = ramp[4]
    c_spec = ramp[5]

    # Outer silhouette with rounded/chamfered pixel corners
    hline(img, x0 + 1, x0 + 7, y0, c_out)
    hline(img, x0 + 1, x0 + 7, y0 + 6, c_out)
    vline(img, x0, y0 + 1, y0 + 5, c_out)
    vline(img, x0 + 8, y0 + 1, y0 + 5, c_out)

    # Top plane (y0+1..y0+2) + lit bevel (y0+3) => ~43% top plane height
    fill_rect(img, x0 + 1, y0 + 1, x0 + 7, y0 + 2, c_lit)
    hline(img, x0 + 1, x0 + 4, y0 + 1, c_hi)
    put_px(img, x0 + 1, y0 + 2, c_hi)
    put_px(img, x0 + 1, y0 + 1, c_spec)
    put_px(img, x0 + 7, y0 + 1, c_mid)
    put_px(img, x0 + 7, y0 + 2, c_mid)

    # Bevel edge between top and front/right faces
    hline(img, x0 + 1, x0 + 5, y0 + 3, c_hi)
    put_px(img, x0 + 5, y0 + 3, c_lit)
    hline(img, x0 + 6, x0 + 7, y0 + 3, c_mid)

    # Front face (x0+1..x0+5, y0+4..y0+5)
    fill_rect(img, x0 + 1, x0 + 4 if False else y0 + 4, x0 + 5, y0 + 5, c_mid)
    hline(img, x0 + 1, x0 + 5, y0 + 5, c_dark)
    put_px(img, x0 + 1, y0 + 5, c_mid)
    put_px(img, x0 + 2, y0 + 4, c_lit)

    # Shaded right face (x0+6..x0+7, y0+4..y0+5)
    fill_rect(img, x0 + 6, y0 + 4, x0 + 7, y0 + 5, c_dark)

    # Small exposed wood scuff / tooth nick for painted-wood texture
    put_px(img, x0 + 3, y0 + 3, scuff_col)

    # Dark wood dowel/socket hint if grip attaches on visible inner side
    if socket_side == "right":
        put_px(img, x0 + 7, y0 + 3, c_dark)
        put_px(img, x0 + 8, y0 + 3, PAL["darkwood"][0])
        put_px(img, x0 + 8, y0 + 4, PAL["darkwood"][0])
    elif socket_side == "left":
        put_px(img, x0, y0 + 2, PAL["darkwood"][0])
        put_px(img, x0, y0 + 3, PAL["darkwood"][0])


def make_hound_training_dumbbells():
    """
    fa-lodge-hound-training-dumbbells (32x16):
    Two chunky wooden retrieving dumbbells lie crossed on the floor, each with a short
    dark grip between broad square ends painted ochre or pine green.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    grn = PAL["green"]
    och = PAL["yellow"]
    dw = PAL["darkwood"]
    ced = PAL["cedar"]
    wd = PAL["wood"]

    # 1. Floor contact shadows (opaque dark ramp shades only)
    # Back-left green block shadow
    hline(img, 3, 10, 8, sh0)
    put_px(img, 2, 7, sh1)
    # Back-right ochre block shadow
    hline(img, 20, 27, 8, sh0)
    put_px(img, 28, 7, sh1)
    # Suspended crossed grips shadow on floor (1-2px gap beneath grips shows block elevation)
    hline(img, 12, 19, 11, sh1)
    hline(img, 13, 18, 12, sh0)
    put_px(img, 11, 10, sh1)
    put_px(img, 20, 10, sh1)
    # Front-left ochre block shadow
    hline(img, 5, 12, 15, sh0)
    put_px(img, 4, 14, sh1)
    put_px(img, 13, 14, sh1)
    # Front-right green block shadow
    hline(img, 21, 28, 15, sh0)
    put_px(img, 20, 14, sh1)
    put_px(img, 29, 14, sh1)

    # 2. Lower Dumbbell (Pine Green painted broad square ends, angled top-left -> bottom-right)
    # Back-left square block: x=2..10, y=1..7
    draw_square_end_block(img, 2, 1, grn, ced[4], socket_side="right")

    # Short dark wooden grip connecting (10, 4..6) to (20, 9..11)
    for x in range(9, 22):
        t = (x - 9) / 12.0
        yc = int(round(4.4 + t * 4.8))
        put_px(img, x, yc - 1, dw[0])
        put_px(img, x, yc, dw[5] if (x % 2 == 0) else dw[4])
        put_px(img, x, yc + 1, dw[3] if (x % 2 == 0) else dw[2])
        put_px(img, x, yc + 2, dw[0])
    # End collar shadow at left block join
    vline(img, 9, 3, 6, dw[0])
    put_px(img, 9, 4, dw[3])
    put_px(img, 9, 5, dw[1])

    # Front-right square block: x=20..28, y=8..14
    draw_square_end_block(img, 20, 8, grn, ced[4], socket_side="left")
    # Clean collar join where grip enters front-right block
    put_px(img, 20, 9, dw[3])
    put_px(img, 20, 10, dw[1])

    # 3. Upper Dumbbell (Ochre painted broad square ends, crossing OVER lower dumbbell)
    # Back-right square block: x=19..27, y=1..7
    draw_square_end_block(img, 19, 1, och, wd[4], socket_side=None)
    # Extra warm ochre richness on shaded side
    put_px(img, 24, 5, PAL["orange"][1])
    put_px(img, 25, 5, och[1])

    # Cast shadow of upper grip onto lower green grip at crossing center (x=13..18)
    for sx, sy in [(14, 8), (15, 9), (16, 9), (17, 9)]:
        put_px(img, sx, sy, dw[0])
    put_px(img, 13, 6, dw[1])
    put_px(img, 18, 8, dw[1])

    # Upper short dark wooden grip crossing from front-left (12, 9..11) up-right to (20, 4..6)
    for x in range(11, 21):
        t = (x - 11) / 9.0
        yc = int(round(9.0 - t * 4.6))
        put_px(img, x, yc - 1, dw[0])
        # Turned grip ring highlights + subtle canine tooth mark in center
        top_c = ced[3] if x == 15 else (dw[5] if (x % 2 == 1) else dw[4])
        mid_c = dw[3] if (x % 2 == 1) else dw[2]
        put_px(img, x, yc, top_c)
        put_px(img, x, yc + 1, mid_c)
        put_px(img, x, yc + 2, dw[0])
    # End collar join at back-right ochre block
    put_px(img, 20, 4, dw[4])
    put_px(img, 20, 5, dw[2])
    put_px(img, 21, 4, dw[0])
    put_px(img, 21, 5, dw[0])

    # Front-left square block: x=4..12, y=8..14
    draw_square_end_block(img, 4, 8, och, wd[4], socket_side="right")
    put_px(img, 9, 12, PAL["orange"][1])
    # Clean socket join where upper grip emerges from right face of front-left ochre block
    put_px(img, 11, 10, dw[0])
    put_px(img, 11, 11, dw[0])
    put_px(img, 12, 9, dw[4])
    put_px(img, 12, 10, dw[2])

    return img


def make_berry_funnel_crock():
    """
    fa-lodge-berry-funnel-crock (32x32):
    A broad wooden funnel sits in the mouth of a squat blue crock, with a mound of
    dark berries visible above its rim and two clay ears projecting from the pot.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    blu = PAL["blue"]
    til = PAL["tile"]
    nav = PAL["navy"]
    ink = PAL["ink"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    ear = PAL["earth"]
    soi = PAL["soil"]
    crm = PAL["cream"]
    fol = PAL["foliage"]
    rft = PAL["rooftile"]
    brk = PAL["brick"]
    pnk = PAL["pink"]

    # 1. Soft opaque contact shadow beneath crock base
    hline(img, 9, 22, 30, sh0)
    hline(img, 7, 24, 29, sh0)
    put_px(img, 6, 29, sh1)
    put_px(img, 25, 29, sh1)
    hline(img, 6, 25, 28, sh1)

    # 2. Squat Blue Crock Body (y=13..29, belly x=5..26)
    crock_spans = {
        13: (7, 24),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (7, 24),
        28: (8, 23),
        29: (10, 21),
    }

    for y, (xl, xr) in crock_spans.items():
        for x in range(xl, xr + 1):
            if y == 29 or (y == 28 and (x <= 9 or x >= 22)) or x == xl or x == xr:
                put_px(img, x, y, blu[0])
                continue
            # Normalized horizontal cylinder coordinate (-1..+1)
            nx = (x - 15.5) / 10.5
            if nx < -0.72:
                c = blu[2]
            elif nx < -0.25:
                c = blu[4]
            elif nx < 0.22:
                c = blu[3]
            elif nx < 0.58:
                c = blu[2]
            else:
                c = blu[1]
            # Darken toward underside of squat belly & base foot
            if y >= 27:
                if c == blu[4]:
                    c = blu[3]
                elif c == blu[3]:
                    c = blu[2]
                elif c == blu[2] and nx > 0.1:
                    c = blu[1]
            if y == 28:
                c = blu[1] if nx > -0.2 else blu[2]
            put_px(img, x, y, c)

    # Neck shadow crease directly under rolled crock lip (y=16..17 curving down across front)
    for x in range(7, 25):
        curve = 1 if 10 <= x <= 21 else 0
        put_px(img, x, 16 + curve, blu[1] if x < 19 else blu[0])

    # Glossy ceramic specular gleam on upper-left belly
    for gx, gy in [(9, 18), (10, 18), (9, 19), (10, 19), (9, 20), (9, 23)]:
        put_px(img, gx, gy, blu[5])

    # Traditional stoneware decorative slip band curving around belly (3/4 ellipse)
    for x in range(6, 26):
        dy = int(round(1.4 * math.sin(math.pi * (x - 5) / 21.0)))
        yb = 20 + dy
        if x <= 6 or x >= 25:
            continue
        if x < 13:
            bc = til[5]
        elif x < 18:
            bc = til[4]
        elif x < 22:
            bc = til[3]
        else:
            bc = til[2]
        put_px(img, x, yb, bc)
        put_px(img, x, yb + 2, bc)
        # Folk cobalt dash motif between the twin slip lines
        if x in (9, 10, 14, 15, 19, 20):
            put_px(img, x, yb + 1, blu[1] if x >= 19 else nav[2])
        else:
            put_px(img, x, yb + 1, til[4] if x < 15 else til[2])

    # Stoneware foot ring subtle highlight at y=27
    for x in range(9, 16):
        put_px(img, x, 27, blu[3] if x < 13 else blu[2])

    # 3. Two Clay Ears (un-glazed stoneware lug handles) projecting from left and right sides
    # Left clay ear (x=2..5, y=17..22)
    hline(img, 3, 5, 17, soi[0])
    vline(img, 2, 18, 21, soi[0])
    hline(img, 3, 5, 22, soi[0])
    put_px(img, 3, 18, crm[3])
    put_px(img, 4, 18, ear[5])
    put_px(img, 5, 18, ear[3])
    put_px(img, 3, 19, ear[5])
    put_px(img, 4, 19, ear[3])
    put_px(img, 5, 19, ear[1])
    put_px(img, 3, 20, ear[3])
    put_px(img, 4, 20, soi[2])  # recessed molded thumb hollow
    put_px(img, 5, 20, soi[1])
    put_px(img, 3, 21, ear[1])
    put_px(img, 4, 21, ear[0])
    put_px(img, 5, 21, soi[1])
    # Cast shadow of left ear on crock wall
    put_px(img, 6, 22, blu[0])
    put_px(img, 6, 21, blu[1])

    # Right clay ear (x=26..29, y=17..22)
    hline(img, 26, 28, 17, soi[0])
    vline(img, 29, 18, 21, soi[0])
    hline(img, 26, 28, 22, soi[0])
    put_px(img, 26, 18, ear[3])
    put_px(img, 27, 18, ear[3])
    put_px(img, 28, 18, ear[1])
    put_px(img, 26, 19, ear[1])
    put_px(img, 27, 19, ear[2])
    put_px(img, 28, 19, ear[0])
    put_px(img, 26, 20, soi[1])
    put_px(img, 27, 20, soi[1])  # recessed molded hollow
    put_px(img, 28, 20, ear[0])
    put_px(img, 26, 21, soi[1])
    put_px(img, 27, 21, soi[2])
    put_px(img, 28, 21, soi[1])
    put_px(img, 25, 22, blu[0])

    # 4. Broad Wooden Funnel Cone sitting down inside the crock's mouth (y=7..15)
    funnel_cone = {
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (9, 22),
        14: (10, 21),
        15: (11, 20),
    }
    for y, (xl, xr) in funnel_cone.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put_px(img, x, y, wd[0])
                continue
            t = (x - xl) / max(1.0, float(xr - xl))
            if t < 0.22:
                c = ced[5]
            elif t < 0.44:
                c = ced[4]
            elif t < 0.65:
                c = ced[3]
            elif t < 0.82:
                c = wd[3]
            else:
                c = wd[2]
            # Turned horizontal coopering groove around mid-cone
            if y == 12 and xl + 1 < x < xr - 1:
                c = wd[3] if t < 0.5 else wd[1]
            put_px(img, x, y, c)

    # Diagonal stave lines converging down the wooden cone
    for y in range(10, 15):
        put_px(img, 9 + (y - 10) // 2, y, ced[3])
        put_px(img, 14, y, wd[4])
        put_px(img, 19 - (y - 10) // 2, y, wd[2])
    # Tiny berry juice trickle stain on funnel wood
    put_px(img, 12, 11, rft[1])
    put_px(img, 12, 12, brk[1])

    # 5. Front Arc of Blue Crock's Rolled Rim wrapping IN FRONT of funnel base (y=13..16)
    for x in range(6, 26):
        if x in (6, 25):
            ry = 14
        elif x in (7, 8, 23, 24):
            ry = 14
        elif x in (9, 10, 21, 22):
            ry = 15
        else:
            ry = 15
        # Dark inner mouth crease where wooden funnel meets ceramic rim
        put_px(img, x, ry - 1, blu[0] if x >= 20 or x in (6, 25) else wd[0])
        # Thick glazed rolled rim top & front
        if x in (6, 25):
            rc_top, rc_bot = blu[0], blu[0]
        elif x < 12:
            rc_top, rc_bot = blu[5] if x in (8, 9, 10) else blu[4], blu[3]
        elif x < 18:
            rc_top, rc_bot = blu[4], blu[2]
        elif x < 22:
            rc_top, rc_bot = blu[3], blu[1]
        else:
            rc_top, rc_bot = blu[2], blu[1]
        put_px(img, x, ry, rc_top)
        put_px(img, x, ry + 1, rc_bot)

    # 6. Broad Wooden Funnel Elliptical Top Mouth (x=4..27, y=4..10)
    # Draw outer rim ellipse and dark interior bowl before mounding berries
    cx, cy, rx, ry = 15.5, 7.0, 11.5, 3.2
    for y in range(4, 11):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.08:
                if d >= 0.80:
                    put_px(img, x, y, wd[0])
                elif d >= 0.54:
                    # Wooden rim thickness
                    if x < 13:
                        put_px(img, x, y, ced[6] if y >= 7 else ced[5])
                    elif x < 20:
                        put_px(img, x, y, ced[5] if y >= 8 else ced[4])
                    else:
                        put_px(img, x, y, ced[3])
                else:
                    # Funnel interior wood shadow
                    put_px(img, x, y, wd[1] if x < 16 else wd[0])

    # 7. Mound of Dark Berries heaped inside funnel & rising above back rim (y=2..8)
    # Small green berry leaves tucked at left and right edges of the mound
    for lx, ly, lc in [
        (7, 5, fol[1]), (8, 5, fol[3]), (8, 6, fol[4]), (7, 6, fol[2]),
        (23, 5, fol[1]), (22, 5, fol[3]), (23, 6, fol[2]),
    ]:
        put_px(img, lx, ly, lc)

    # Dark interstitial berry shadow mass (mounded up to y=2 at center)
    mound_rows = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (8, 23),
        8: (10, 21),
    }
    for y, (xl, xr) in mound_rows.items():
        hline(img, xl, xr, y, ink[0])

    # Individual plump 3x3 dark berries (back-to-front order so front berries overlap cleanly)
    # Each tuple: (center_x, center_y, variant) where variant 0=blue-black bilberry, 1=plum-blackberry
    berries = [
        (13, 3, 0), (16, 3, 1), (18, 3, 0),
        (10, 4, 1), (12, 4, 0), (15, 4, 0), (17, 4, 1), (20, 4, 0),
        (8, 5, 0), (11, 5, 1), (14, 5, 0), (16, 5, 1), (19, 5, 0), (22, 5, 1),
        (9, 6, 1), (12, 6, 0), (15, 6, 1), (18, 6, 0), (21, 6, 0),
        (11, 7, 0), (14, 7, 0), (17, 7, 1), (20, 7, 0),
        (13, 8, 1), (16, 8, 0), (18, 8, 1),
    ]
    for bx, by, var in berries:
        if var == 0:
            c_out, c_sh, c_mid, c_hi = nav[0], nav[1], nav[2], nav[4]
        else:
            c_out, c_sh, c_mid, c_hi = ink[0], brk[1], rft[1], pnk[2]
        # 3x3 rounded berry cluster
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                if abs(ox) == 1 and abs(oy) == 1:
                    if ox == -1 and oy == -1:
                        put_px(img, bx + ox, by + oy, c_mid)
                    else:
                        put_px(img, bx + ox, by + oy, c_out)
                else:
                    put_px(img, bx + ox, by + oy, c_mid if (ox <= 0 and oy <= 0) else c_sh)
        put_px(img, bx, by, c_mid)
        put_px(img, bx - 1, by - 1, c_hi)

    # 8. Re-assert crisp Front Lip of Broad Wooden Funnel wrapping in front of berry mound (y=8..10)
    front_rim_pts = [
        (4, 7), (5, 8), (6, 8), (7, 9), (8, 9), (9, 9), (10, 9), (11, 10),
        (12, 10), (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10),
        (19, 10), (20, 10), (21, 9), (22, 9), (23, 9), (24, 9), (25, 8), (26, 8), (27, 7),
    ]
    for fx, fy in front_rim_pts:
        if fx in (4, 27):
            put_px(img, fx, fy, wd[0])
            continue
        if fx < 13:
            lip_c = ced[6]
            und_c = ced[4]
        elif fx < 19:
            lip_c = ced[5]
            und_c = ced[3]
        elif fx < 24:
            lip_c = ced[4]
            und_c = wd[3]
        else:
            lip_c = ced[3]
            und_c = wd[2]
        put_px(img, fx, fy - 1, lip_c)
        put_px(img, fx, fy, und_c)
        put_px(img, fx, fy + 1, wd[0] if fx in (5, 26) else und_c)
    # Outer dark outline along bottom of overhanging front wooden rim bevel
    for fx in range(10, 22):
        put_px(img, fx, 11, ced[4] if fx < 15 else (ced[3] if fx < 19 else wd[3]))

    return img


def make_strap_hinge_bread_bin():
    """
    fa-lodge-strap-hinge-bread-bin (32x32):
    A semicircular pine bread chest rests on its flat side, with the curved lid
    rolled back under two leather straps to show a round loaf at the open front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["asphalt"][1]
    ced = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    crm = PAL["cream"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    cha = PAL["cha"]

    # 1. Soft opaque contact shadow under the flat base
    hline(img, 4, 27, 29, sh0)
    put_px(img, 3, 29, sh1)
    put_px(img, 28, 29, sh1)
    hline(img, 3, 28, 28, sh0)
    put_px(img, 2, 28, sh1)
    put_px(img, 29, 28, sh1)

    # 2. Semicircular Arched Pine Chest Silhouette (resting on flat bottom y=27)
    # Width tapers smoothly up the semicircular arch from flat bottom (x=2..29) to crown (x=8..23 at y=4)
    arch_spans = {
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (2, 29),
        27: (2, 29),
    }

    # Draw upper curved pine roof & semicircular side cheeks
    for y, (xl, xr) in arch_spans.items():
        for x in range(xl, xr + 1):
            # Outer boundary outline in dark wood/pine shade
            if y == 4 or y == 27 or x == xl or x == xr:
                put_px(img, x, y, wd[0])
                continue
            if y == 5 and (x <= xl + 1 or x >= xr - 1):
                put_px(img, x, y, wd[0])
                continue

            # Semicircular pine side cheeks (3px thick end-walls framing the chest)
            if x <= xl + 2:
                # Lit left pine semicircular cheek
                c = ced[6] if (x == xl + 1 and y < 18) else (ced[5] if x == xl + 1 else ced[4])
                if y >= 23:
                    c = ced[4] if x == xl + 1 else ced[3]
                put_px(img, x, y, c)
            elif x >= xr - 2:
                # Shaded right pine semicircular cheek
                c = ced[3] if (x == xr - 2 and y < 16) else (ced[2] if x == xr - 2 else ced[1])
                put_px(img, x, y, c)
            elif y <= 13:
                # Curved top pine staves (back arch visible above/around rolled lid)
                if x < 13:
                    c = ced[6] if y in (5, 6) else ced[5]
                elif x < 20:
                    c = ced[5] if y in (5, 6) else ced[4]
                else:
                    c = ced[4] if y == 5 else ced[3]
                if y == 6:
                    c = ced[3] if x >= 19 else ced[4]  # stave seam
                put_px(img, x, y, c)

    # 3. Open Front Cavity (x=6..25, y=14..24) & Flat Pine Bottom Base Rail (y=25..27)
    # Inner frame outline of semicircular end cheeks bordering the open front
    vline(img, 5, 14, 24, ced[1])
    vline(img, 26, 14, 24, wd[0])

    # Deep warm interior shadow inside the open bread chest
    for y in range(14, 23):
        for x in range(6, 26):
            if y <= 15:
                c = dw[0]
            elif y <= 18:
                c = dw[1] if (x % 5 != 0) else dw[0]
            else:
                c = dw[2] if (x % 5 != 0) else dw[1]
            # Extra corner shadow on left/right inside cavity
            if x in (6, 25):
                c = dw[0]
            put_px(img, x, y, c)

    # Interior flat pine floor shelf (y=23..24, x=6..25)
    for x in range(6, 26):
        c23 = ced[3] if x < 15 else ced[2]
        c24 = ced[4] if x < 14 else (ced[3] if x < 21 else ced[2])
        put_px(img, x, 23, c23)
        put_px(img, x, 24, c24)

    # Sturdy flat bottom pine sill resting on the table/floor (y=25..27, x=2..29)
    for x in range(3, 29):
        # Top edge of front sill (y=25)
        if x < 13:
            put_px(img, x, 25, ced[6] if x < 8 else ced[5])
        elif x < 21:
            put_px(img, x, 25, ced[4])
        else:
            put_px(img, x, 25, ced[3])
        # Front vertical face of flat base board (y=26)
        if x < 12:
            put_px(img, x, 26, ced[4])
        elif x < 22:
            put_px(img, x, 26, ced[3])
        else:
            put_px(img, x, 26, ced[2] if x < 26 else ced[1])
    # Carpentry wooden pegs at bottom corners of semicircular cheeks
    put_px(img, 4, 25, wd[3])
    put_px(img, 27, 25, wd[1])

    # 4. Curved Slatted Pine Lid Rolled Back on Upper Arch (x=6..25, y=7..14)
    # Top recess seam where rolled-back lid rests on pine roof
    hline(img, 6, 25, 7, ced[1])
    for y in range(8, 13):
        is_groove = (y in (9, 11))
        for x in range(6, 26):
            if is_groove:
                c = ced[3] if x < 14 else (ced[2] if x < 21 else ced[1])
            else:
                if x < 12:
                    c = crm[4] if (y == 8 and x < 10) else ced[6]
                elif x < 19:
                    c = ced[5]
                else:
                    c = ced[4] if x < 23 else ced[3]
            put_px(img, x, y, c)

    # Chunky front handle batten of the rolled-back lid (y=13..14)
    for x in range(5, 27):
        if x in (5, 26):
            put_px(img, x, 13, wd[0])
            put_px(img, x, 14, wd[0])
            continue
        put_px(img, x, 13, ced[6] if x < 13 else (ced[5] if x < 20 else ced[3]))
        put_px(img, x, 14, wd[0])

    # Small central wooden finger-pull tab on the lid lip (x=14..17, y=13..15)
    hline(img, 14, 17, 13, crm[4])
    hline(img, 14, 17, 14, ced[4])
    put_px(img, 13, 14, wd[0])
    put_px(img, 18, 14, wd[0])
    hline(img, 14, 17, 15, wd[0])

    # 5. Two Leather Straps arching OVER the rolled-back lid (x=8..10 and x=21..23, y=4..14)
    for sx in (8, 21):
        for y in range(4, 15):
            if y == 4 or y == 14:
                hline(img, sx, sx + 2, y, dw[0])
                continue
            # Left dark edge, rich saddle-leather middle with upper-arch sheen, right shadow edge
            put_px(img, sx, y, dw[1] if y < 11 else dw[0])
            if 6 <= y <= 9:
                mid_l = cha[4] if sx == 8 else wd[4]
            elif y < 6:
                mid_l = wd[3]
            else:
                mid_l = wd[3] if sx == 8 else wd[2]
            put_px(img, sx + 1, y, mid_l)
            put_px(img, sx + 2, y, wd[1] if y < 10 else dw[0])
            # 1px cast shadow of strap onto the pine lid slats immediately to its right
            if 7 <= y <= 13 and sx + 3 <= 25:
                put_px(img, sx + 3, y, ced[2] if sx == 8 else ced[1])

        # Brass hinge/retainer rivets at back crown (y=5) and front strap tip (y=12..13)
        put_px(img, sx + 1, 5, yel[4] if sx == 8 else yel[3])
        put_px(img, sx + 1, 12, yel[4] if sx == 8 else yel[3])
        put_px(img, sx + 1, 13, yel[2])

    # 6. Round Golden Crusty Loaf visible at the open front (x=10..21, y=16..24)
    # Contact shadow of loaf on the pine chest floor
    hline(img, 10, 22, 24, wd[1])
    hline(img, 11, 21, 25, ced[3])

    loaf_spans = {
        16: (13, 18),
        17: (11, 20),
        18: (10, 21),
        19: (10, 21),
        20: (9, 22),
        21: (9, 22),
        22: (9, 22),
        23: (10, 21),
        24: (11, 20),
    }
    for y, (xl, xr) in loaf_spans.items():
        for x in range(xl, xr + 1):
            if y == 16 or y == 24 or x == xl or x == xr:
                put_px(img, x, y, fw[0])
                continue
            if y == 17 and (x == xl + 1 or x == xr - 1):
                # Smooth dome outline transition
                put_px(img, x, y, fw[1] if x == xl + 1 else fw[0])
                continue
            # Spherical top-left warm crust lighting
            dx = (x - 13.5) / 6.0
            dy = (y - 18.5) / 4.5
            d = math.sqrt(dx * dx + dy * dy)
            if d < 0.48:
                c = fw[5]
            elif d < 0.85:
                c = fw[4]
            elif d < 1.18:
                c = org[3] if y < 21 else fw[3]
            elif d < 1.48:
                c = fw[2]
            else:
                c = fw[1]
            put_px(img, x, y, c)

    # Crisp flour-dusted baker's slash / ear score across the round boule top
    for sx, sy, sc in [
        (12, 19, crm[4]), (13, 18, crm[5]), (14, 18, crm[5]), (15, 18, crm[4]),
        (16, 19, crm[4]), (17, 19, crm[3]),
        (13, 19, fw[3]), (14, 19, org[4]), (15, 19, fw[3]),
        (16, 20, crm[4]), (17, 20, crm[3]),
        # Subtle flour dusting flecks on crust
        (11, 20, crm[3]), (18, 18, fw[4]),
    ]:
        put_px(img, sx, sy, sc)

    # Two tiny bread crumbs resting on the open pine front sill beside the loaf
    put_px(img, 8, 24, fw[4])
    put_px(img, 23, 24, crm[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Ensure ImageDraw is available per contract (explicit operations used above)
    _ = ImageDraw

    sprites = [
        ("fa-lodge-hound-training-dumbbells", (32, 16), make_hound_training_dumbbells()),
        ("fa-lodge-berry-funnel-crock", (32, 32), make_berry_funnel_crock()),
        ("fa-lodge-strap-hinge-bread-bin", (32, 32), make_strap_hinge_bread_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()