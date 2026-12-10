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


def build_palette():
    pal = {}
    valid_rgbs = set()
    for ramp_name, hex_list in PALETTE_HEX.items():
        shades = []
        for h in hex_list:
            r = int(h[1:3], 16)
            g = int(h[3:5], 16)
            b = int(h[5:7], 16)
            shades.append((r, g, b, 255))
            valid_rgbs.add((r, g, b))
        pal[ramp_name] = shades
    return pal, valid_rgbs


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def paint_row_tokens(img, y, x_start, tokens, cmap):
    for i, ch in enumerate(tokens):
        if ch != ".":
            px(img, x_start + i, y, cmap[ch])


def draw_footed_teardrop_flask(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = P["asphalt"]
    green = P["green"]
    midori = P["midori"]
    orange = P["orange"]
    cedar = P["cedar"]
    aka = P["aka"]

    # Opaque contact shadow beneath base and splayed feet
    draw.rectangle([7, 27, 24, 27], fill=asphalt[1])
    draw.rectangle([10, 27, 21, 27], fill=asphalt[0])
    draw.rectangle([4, 28, 27, 28], fill=asphalt[1])
    draw.rectangle([8, 28, 23, 28], fill=asphalt[0])
    draw.rectangle([6, 29, 25, 29], fill=asphalt[1])
    draw.rectangle([10, 29, 21, 29], fill=asphalt[0])
    draw.rectangle([12, 30, 19, 30], fill=asphalt[1])
    draw.rectangle([14, 30, 17, 30], fill=asphalt[0])

    # Green glass teardrop body scanlines (y=10..26)
    glass_bounds = {
        10: (11, 20),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
        14: (8, 23),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (10, 21),
        26: (12, 19),
    }

    region = set()
    for y, (xl, xr) in glass_bounds.items():
        for x in range(xl, xr + 1):
            region.add((x, y))

    # Fill green glass interior with 3/4 top-left lit volume
    for y, (xl, xr) in glass_bounds.items():
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            if u < 0.22:
                col = green[3]
            elif u < 0.48:
                col = green[4]
            elif u < 0.72:
                col = green[3] if y < 17 else green[2]
            else:
                col = green[1]
            px(img, x, y, col)

    # Subtle submerged cork shadow seen through upper glass neck
    hspan(img, 13, 18, 10, green[1])
    hspan(img, 14, 17, 11, green[2])

    # Amber liquid visible across the lower belly, with 3/4 elliptical top meniscus
    amber_rows = {
        16: (11, "3444444333"),
        17: (8, "4455555554443333"),
        18: (7, "455555555544443332"),
        19: (7, "344444444433332222"),
        20: (7, "444433333322221111"),
        21: (7, "444333333222211111"),
        22: (8, "3333333222211111"),
        23: (9, "33332222211111"),
        24: (11, "2222111111"),
    }
    amber_map = {
        "1": orange[1],
        "2": orange[2],
        "3": orange[3],
        "4": orange[4],
        "5": orange[5],
    }
    for y, (xs, pat) in amber_rows.items():
        paint_row_tokens(img, y, xs, pat, amber_map)

    # Crisp green-glass reflections and specular glints over shoulder and belly
    for x, y, col in [
        (11, 11, green[5]),
        (11, 12, green[5]),
        (10, 13, midori[7]),
        (11, 13, green[5]),
        (9, 14, midori[7]),
        (10, 14, green[5]),
        (8, 15, midori[7]),
        (9, 15, green[5]),
        (7, 16, midori[7]),
        (8, 16, green[5]),
        (7, 17, green[5]),
        (6, 18, green[5]),
        (6, 19, green[5]),
        (6, 20, green[5]),
        (7, 19, orange[5]),
        (7, 20, orange[5]),
        (24, 20, green[2]),
        (23, 21, green[2]),
    ]:
        px(img, x, y, col)

    # Leak-free green[0] outline on teardrop body (excluding y=10 neck join)
    for x, y in region:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny < 10:
                continue
            if (nx, ny) not in region:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, green[0])

    # Back/side ears of flared wide glass mouth rim (y=5..7)
    hspan(img, 9, 10, 5, green[0])
    hspan(img, 21, 22, 5, green[0])
    px(img, 8, 6, green[0])
    hspan(img, 9, 10, 6, green[4])
    hspan(img, 21, 22, 6, green[2])
    px(img, 23, 6, green[0])
    px(img, 8, 7, green[0])
    px(img, 9, 7, green[5])
    px(img, 10, 7, green[4])
    hspan(img, 21, 22, 7, green[2])
    px(img, 23, 7, green[0])

    # Wide cork with 3/4 oval top plane (y=1..7)
    cork_map = {
        "0": cedar[0],
        "1": cedar[1],
        "2": cedar[2],
        "3": cedar[3],
        "4": cedar[4],
        "5": cedar[5],
        "6": cedar[6],
    }
    cork_rows = {
        1: (13, "000000"),
        2: (11, "0066665500"),
        3: (10, "066466535440"),
        4: (10, "055666655440"),
        5: (10, "044433322210"),
        6: (11, "0444233220"),
        7: (11, "0333222110"),
    }
    for y, (xs, pat) in cork_rows.items():
        paint_row_tokens(img, y, xs, pat, cork_map)

    # Front arc of wide flared glass lip wrapping in front of cork base (y=8..9)
    lip_map = {
        "0": green[0],
        "1": green[1],
        "2": green[2],
        "3": green[3],
        "4": green[4],
        "5": green[5],
        "7": midori[7],
        "c": cedar[0],
    }
    paint_row_tokens(img, 8, 8, "0457775444332220", lip_map)
    paint_row_tokens(img, 9, 9, "00333322221100", lip_map)
    hspan(img, 12, 19, 7, cedar[0])
    paint_row_tokens(img, 7, 11, "0333222110", cork_map)

    # Copper cradle collar at lower bulb base (y=25..26) + three splayed copper feet
    cu_map = {
        "0": aka[0],
        "1": aka[1],
        "2": aka[2],
        "3": aka[3],
        "4": aka[4],
        "5": aka[5],
        "6": aka[6],
        "7": aka[7],
    }
    # Cradle ring segments linking the three feet around y=25..26
    paint_row_tokens(img, 25, 8, "065544", cu_map)
    paint_row_tokens(img, 25, 18, "443220", cu_map)
    hspan(img, 8, 12, 26, aka[0])
    hspan(img, 19, 23, 26, aka[0])

    # Left splayed copper foot (x=2..8, y=22..28)
    left_foot = {
        22: (6, "00"),
        23: (5, "0650"),
        24: (4, "07640"),
        25: (3, "06540"),
        26: (2, "06520"),
        27: (2, "0540"),
        28: (2, "0000"),
    }
    for y, (xs, pat) in left_foot.items():
        paint_row_tokens(img, y, xs, pat, cu_map)

    # Right splayed copper foot (x=23..29, y=22..28)
    right_foot = {
        22: (24, "00"),
        23: (23, "0540"),
        24: (23, "05420"),
        25: (24, "04530"),
        26: (25, "03420"),
        27: (26, "0420"),
        28: (26, "0000"),
    }
    for y, (xs, pat) in right_foot.items():
        paint_row_tokens(img, y, xs, pat, cu_map)

    # Front-center splayed copper foot (x=13..18, y=23..30) projecting forward in 3/4 view
    front_foot = {
        23: (14, "0000"),
        24: (14, "0750"),
        25: (14, "0650"),
        26: (13, "065420"),
        27: (13, "076420"),
        28: (13, "055420"),
        29: (13, "043210"),
        30: (13, "000000"),
    }
    for y, (xs, pat) in front_foot.items():
        paint_row_tokens(img, y, xs, pat, cu_map)

    return img


def draw_swan_neck_dosing_jug(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = P["asphalt"]
    white = P["white"]
    concrete = P["concrete"]
    kinari = P["kinari"]
    blue = P["blue"]

    # Opaque contact shadow under squat stoneware jug
    draw.rectangle([8, 26, 21, 26], fill=asphalt[1])
    draw.rectangle([7, 27, 22, 27], fill=asphalt[1])
    draw.rectangle([9, 27, 19, 27], fill=asphalt[0])
    draw.rectangle([8, 28, 21, 28], fill=asphalt[1])
    draw.rectangle([10, 28, 18, 28], fill=asphalt[0])
    draw.rectangle([11, 29, 17, 29], fill=asphalt[1])

    # Squat white stoneware jug body scanlines (centered at x=14, y=7..27)
    jug_bounds = {
        7: (11, 17),
        8: (9, 19),
        9: (8, 20),
        10: (8, 20),
        11: (8, 20),
        12: (8, 20),
        13: (7, 21),
        14: (6, 22),
        15: (6, 22),
        16: (6, 22),
        17: (6, 22),
        18: (6, 22),
        19: (6, 22),
        20: (6, 22),
        21: (6, 22),
        22: (7, 21),
        23: (7, 21),
        24: (8, 20),
        25: (9, 19),
        26: (9, 19),
        27: (11, 17),
    }

    jug_region = set()
    for y, (xl, xr) in jug_bounds.items():
        for x in range(xl, xr + 1):
            jug_region.add((x, y))

    # Shade squat stoneware body with broad 3/4 top shoulder and bottom-right form shadow
    for y, (xl, xr) in jug_bounds.items():
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / span
            v = (y - 7) / 20.0
            d = math.hypot((u - 0.25) * 1.15, (v - 0.36) * 1.05)
            if d < 0.24:
                col = white[6]
            elif d < 0.44:
                col = white[5]
            elif d < 0.66:
                col = white[4]
            elif d < 0.85:
                col = white[3]
            elif d < 1.02:
                col = white[2]
            else:
                col = white[1]
            px(img, x, y, col)

    # Subtle stoneware wheel-thrown rib line, clay speckles, and stepped foot ring
    hspan(img, 10, 15, 17, white[3])
    hspan(img, 16, 19, 17, white[2])
    for sx, sy in [(12, 19), (15, 15), (10, 21), (16, 20)]:
        px(img, sx, sy, kinari[3])

    hspan(img, 10, 12, 25, white[4])
    hspan(img, 13, 16, 25, white[3])
    hspan(img, 17, 18, 25, white[1])
    hspan(img, 11, 13, 26, white[3])
    hspan(img, 14, 16, 26, white[2])
    px(img, 17, 26, white[1])

    # Open oval mouth at top (y=8..12) showing thick stoneware rim and hollow interior
    mouth_map = {
        "0": white[0],
        "1": white[1],
        "2": white[2],
        "3": white[3],
        "4": white[4],
        "5": white[5],
        "6": white[6],
        "d": concrete[0],
        "m": concrete[1],
    }
    mouth_rows = {
        8: (9, "06555555540"),
        9: (8, "065ddddmmm440"),
        10: (8, "065dddmmm0430"),
        11: (8, "0556666655430"),
        12: (8, "0444333322220"),
    }
    for y, (xs, pat) in mouth_rows.items():
        paint_row_tokens(img, y, xs, pat, mouth_map)

    # Leak-free white[0] stoneware outline around squat jug body
    for x, y in jug_region:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in jug_region:
                px(img, x, y, white[0])
                break

    # Long upturned swan-neck pouring spout on left (x=0..7, y=5..23)
    spout_rows = {
        5: (1, "000"),
        6: (0, "06d50"),
        7: (0, "06540"),
        8: (1, "0640"),
        9: (1, "0640"),
        10: (1, "0640"),
        11: (1, "0640"),
        12: (1, "0540"),
        13: (1, "0540"),
        14: (1, "0530"),
        15: (1, "0530"),
        16: (1, "0530"),
        17: (2, "0530"),
        18: (2, "05430"),
        19: (2, "054443"),
        20: (3, "04433"),
        21: (3, "03323"),
        22: (4, "0220"),
        23: (5, "00"),
    }
    for y, (xs, pat) in spout_rows.items():
        paint_row_tokens(img, y, xs, pat, mouth_map)

    # Cobalt handle on right with a broad open 4x7 gap beneath its arch (x=20..30, y=8..21)
    cb_map = {
        "0": blue[0],
        "1": blue[1],
        "2": blue[2],
        "3": blue[3],
        "4": blue[4],
        "5": blue[5],
    }
    handle_rows = {
        8: (21, "00000000"),
        9: (20, "0355555440"),
        10: (20, "03455543220"),
        11: (21, "0000004420"),
        12: (27, "0530"),
        13: (27, "0430"),
        14: (27, "0420"),
        15: (27, "0320"),
        16: (27, "0320"),
        17: (27, "0310"),
        18: (27, "0210"),
        19: (22, "000000210"),
        20: (21, "033332210"),
        21: (22, "0000000"),
    }
    for y, (xs, pat) in handle_rows.items():
        paint_row_tokens(img, y, xs, pat, cb_map)

    return img


def draw_lavender_sheaf(P):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = P["asphalt"]
    moss = P["moss"]
    straw = P["straw"]
    midori = P["midori"]
    cream = P["cream"]
    ink = P["ink"]
    navy = P["navy"]
    pink = P["pink"]

    # Opaque elliptical contact shadow beneath splayed stem skirt
    draw.rectangle([7, 26, 24, 26], fill=asphalt[1])
    draw.rectangle([5, 27, 26, 27], fill=asphalt[1])
    draw.rectangle([9, 27, 22, 27], fill=asphalt[0])
    draw.rectangle([5, 28, 26, 28], fill=asphalt[1])
    draw.rectangle([8, 28, 23, 28], fill=asphalt[0])
    draw.rectangle([7, 29, 24, 29], fill=asphalt[1])
    draw.rectangle([10, 29, 21, 29], fill=asphalt[0])
    draw.rectangle([11, 30, 20, 30], fill=asphalt[1])

    # Cut stems splayed against the ground in a 3/4 conical skirt (y=22..29)
    stem_map = {
        "0": moss[0],
        "1": moss[1],
        "2": moss[2],
        "3": moss[3],
        "4": moss[4],
        "5": moss[5],
        "s": straw[3],
    }
    splayed_rows = {
        22: (10, "043433232210"),
        23: (8, "04304313202120"),
        24: (7, "0430430302202110"),
        25: (5, "0430404303020210210"),
        26: (4, "050430403302202021s0"),
        27: (4, "00040430301020220s00"),
        28: (7, "050405003020s0"),
        29: (10, "050050s00s0"),
    }
    for y, (xs, pat) in splayed_rows.items():
        paint_row_tokens(img, y, xs, pat, stem_map)

    # Upper silvery-green lavender stems and narrow foliage bowl above tie (y=11..17)
    fol_map = {
        "0": midori[0],
        "1": midori[1],
        "2": midori[2],
        "3": midori[3],
        "4": midori[4],
        "5": midori[5],
        "6": midori[6],
    }
    upper_foliage = {
        11: (12, "05023040"),
        12: (9, "05604523340430"),
        13: (7, "05605642343430430"),
        14: (5, "06506545323432340320"),
        15: (6, "0654564353243234320"),
        16: (8, "00564543423423200"),
        17: (10, "055443332220"),
    }
    for y, (xs, pat) in upper_foliage.items():
        paint_row_tokens(img, y, xs, pat, fol_map)

    # Broad linen tie wrapping waist in a downward-curving 3/4 cylinder band (y=16..22)
    tie_map = {
        "0": cream[0],
        "1": cream[1],
        "2": cream[2],
        "3": cream[3],
        "4": cream[4],
        "5": cream[5],
        "6": cream[6],
    }
    tie_rows = {
        16: (11, "0........0"),
        17: (10, "050000000020"),
        18: (10, "066666443320"),
        19: (10, "055455332210"),
        20: (10, "045566432210"),
        21: (11, "0444432210"),
        22: (12, "00000000"),
    }
    for y, (xs, pat) in tie_rows.items():
        paint_row_tokens(img, y, xs, pat, tie_map)

    # Five blunt purple flower spikes with rounded 3/4 top caps and whorled florets
    sp_map = {
        "O": ink[0],
        "D": ink[1],
        "M": ink[2],
        "W": pink[1],
        "R": pink[2],
        "V": navy[3],
        "L": navy[4],
        "H": navy[5],
    }

    # Spike 1: outer-left blunt spike (y=7..14)
    spike_1 = {
        7: (2, "OOO"),
        8: (1, "OHHLO"),
        9: (1, "OHLRO"),
        10: (2, "OHLMO"),
        11: (2, "OLRDO"),
        12: (3, "OHLMO"),
        13: (3, "OLWDO"),
        14: (4, "OOO"),
    }
    # Spike 2: mid-left blunt spike (y=3..12)
    spike_2 = {
        3: (8, "OOO"),
        4: (7, "OHHLO"),
        5: (7, "OHLRO"),
        6: (7, "OLMDO"),
        7: (7, "OHHLO"),
        8: (8, "OHRMO"),
        9: (8, "OLVDO"),
        10: (8, "OHLWO"),
        11: (8, "OLMDO"),
        12: (9, "OOO"),
    }
    # Spike 3: tall center blunt spike (y=2..11)
    spike_3 = {
        2: (14, "OOOO"),
        3: (13, "OHHLRO"),
        4: (13, "OHLRMO"),
        5: (13, "OLVWDO"),
        6: (13, "OHHLMO"),
        7: (13, "OLRVDO"),
        8: (13, "OHLWDO"),
        9: (14, "OLMO"),
        10: (14, "OVDO"),
        11: (15, "OO"),
    }
    # Spike 4: mid-right blunt spike (y=3..12)
    spike_4 = {
        3: (21, "OOO"),
        4: (20, "OHLVO"),
        5: (20, "OLRMO"),
        6: (20, "OVWDO"),
        7: (20, "OHLMO"),
        8: (19, "OHLDO"),
        9: (19, "OLWDO"),
        10: (19, "OHVDO"),
        11: (19, "OMDDO"),
        12: (20, "OOO"),
    }
    # Spike 5: outer-right blunt spike (y=7..14)
    spike_5 = {
        7: (27, "OOO"),
        8: (26, "OHLMO"),
        9: (26, "OLRDO"),
        10: (25, "OHVDO"),
        11: (25, "OLWDO"),
        12: (24, "OLVDO"),
        13: (24, "OMWDO"),
        14: (25, "OOO"),
    }

    for spike in (spike_3, spike_1, spike_5, spike_2, spike_4):
        for y, (xs, pat) in spike.items():
            paint_row_tokens(img, y, xs, pat, sp_map)

    return img


def validate_sprite(img, sprite_id, expected_size, valid_rgbs):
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
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    pal, valid_rgbs = build_palette()

    sprites = [
        ("fa-footed-teardrop-flask", (32, 32), draw_footed_teardrop_flask(pal)),
        ("fa-swan-neck-dosing-jug", (32, 32), draw_swan_neck_dosing_jug(pal)),
        ("fa-lavender-sheaf", (32, 32), draw_lavender_sheaf(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size, valid_rgbs)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()