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
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_stone_sleeping_eye():
    """32x16: Flattened violet boulder with heavy overlapping shale upper lid and wide turquoise eye."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Violet boulder ramp
    v_out = PAL["ink"][0]       # #1a1226
    v_drk = PAL["ink"][1]       # #2b203f
    v_mid = PAL["ink"][2]       # #3d2f52
    v_wrm = PAL["stone"][1]     # #4a3a52
    v_lit = PAL["concrete"][1]  # #544c68
    v_top = PAL["white"][0]     # #6e6a84
    v_hi = PAL["white"][1]      # #9490a4

    # Shale ramp (cool dark slate plates)
    s_out = PAL["asphalt"][0]   # #1c1a2c
    s_drk = PAL["pavement"][0]  # #2a2640
    s_shd = PAL["pavement"][1]  # #403a56
    s_mid = PAL["pavement"][2]  # #5a546c
    s_lit = PAL["pavement"][3]  # #767084
    s_hi = PAL["pavement"][4]   # #948e98
    s_rim = PAL["pavement"][5]  # #b2aca8

    # Turquoise eye ramp
    t_out = PAL["teal"][0]      # #0c2a34
    t_drk = PAL["teal"][1]      # #144a50
    t_mid = PAL["teal"][2]      # #20706c
    t_brt = PAL["teal"][3]      # #3c9888
    t_lit = PAL["teal"][4]      # #6cbca0
    t_spc = PAL["teal"][5]      # #a4dcc0

    # Soft opaque contact shadow
    sh0 = PAL["kuro"][0]        # #14121f
    hline(img, 6, 25, 15, sh0)
    hline(img, 3, 28, 14, sh0)
    hline(img, 2, 29, 13, sh0)

    # Flattened violet boulder silhouette & volume (y=2..14)
    boulder_spans = {
        2: (7, 24),
        3: (4, 27),
        4: (3, 28),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (1, 30),
        12: (2, 29),
        13: (3, 28),
        14: (6, 25),
    }

    for y, (x1, x2) in boulder_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 2 or y == 14:
                put(img, x, y, v_out)
            elif y == 13 and (x <= x1 + 2 or x >= x2 - 2):
                put(img, x, y, v_out)
            else:
                # Top plane vs front face shading with top-left light
                if y <= 6:
                    if x < 12:
                        put(img, x, y, v_hi if (y <= 4 and x < 9) else v_top)
                    elif x < 21:
                        put(img, x, y, v_top if y <= 4 else v_lit)
                    else:
                        put(img, x, y, v_lit if y <= 4 else v_mid)
                elif y <= 10:
                    if x < 7:
                        put(img, x, y, v_top if x <= 4 else v_lit)
                    elif x < 22:
                        put(img, x, y, v_lit if x < 14 else v_mid)
                    elif x < 27:
                        put(img, x, y, v_wrm)
                    else:
                        put(img, x, y, v_drk)
                else:
                    if x < 7:
                        put(img, x, y, v_lit if y == 11 else v_mid)
                    elif x < 21:
                        put(img, x, y, v_mid if y <= 12 else v_drk)
                    else:
                        put(img, x, y, v_drk)

    # Subtle violet boulder flank facets & cracks
    put(img, 3, 6, v_hi)
    put(img, 4, 6, v_hi)
    put(img, 2, 7, v_hi)
    put(img, 3, 8, v_top)
    put(img, 5, 10, v_wrm)
    put(img, 4, 11, v_mid)
    put(img, 27, 7, v_mid)
    put(img, 26, 10, v_drk)
    put(img, 28, 10, v_out)
    put(img, 25, 12, v_out)

    # Wide turquoise eye set into forward face (x=7..24, y=8..12)
    # Recessed dark socket outline
    hline(img, 8, 23, 8, t_out)
    hline(img, 7, 24, 9, t_out)
    hline(img, 7, 24, 10, t_out)
    hline(img, 7, 24, 11, t_out)
    hline(img, 9, 22, 12, t_out)

    # Lower violet stone eyelid catchlight cradling the eye
    hline(img, 9, 16, 13, v_top)
    hline(img, 17, 21, 13, v_lit)
    put(img, 7, 12, v_top)
    put(img, 8, 12, v_top)
    put(img, 23, 12, v_mid)
    put(img, 24, 12, v_drk)

    # Turquoise eyeball / glowing gem-like iris interior
    # Row 9 (directly beneath heavy overhanging shale lid: lid shadow + upper glint)
    hline(img, 8, 23, 9, t_drk)
    hline(img, 10, 21, 9, t_mid)
    hline(img, 12, 18, 9, t_brt)

    # Row 10 (widest vivid turquoise band)
    put(img, 8, 10, t_drk)
    put(img, 9, 10, t_mid)
    hline(img, 10, 11, 10, t_brt)
    hline(img, 12, 19, 10, t_lit)
    hline(img, 20, 21, 10, t_brt)
    put(img, 22, 10, t_mid)
    put(img, 23, 10, t_drk)

    # Row 11 (lower curve of wide turquoise eye)
    put(img, 8, 11, t_out)
    put(img, 9, 11, t_drk)
    hline(img, 10, 12, 11, t_brt)
    hline(img, 13, 18, 11, t_lit)
    hline(img, 19, 21, 11, t_brt)
    put(img, 22, 11, t_drk)
    put(img, 23, 11, t_out)

    # Row 12 (bottom turquoise rim highlight)
    hline(img, 10, 12, 12, t_mid)
    hline(img, 13, 18, 12, t_brt)
    hline(img, 19, 21, 12, t_mid)

    # Hooded vertical slit/almond pupil + crisp specular highlight
    for py in (9, 10, 11):
        put(img, 15, py, t_out)
        put(img, 16, py, t_out)
    put(img, 14, 10, t_mid)
    put(img, 17, 10, t_mid)
    put(img, 17, 11, t_brt)
    # Bright turquoise specular glint top-left of pupil
    put(img, 12, 9, t_spc)
    put(img, 13, 9, t_spc)
    put(img, 13, 10, t_spc)
    put(img, 19, 11, t_lit)

    # Heavy upper lid of overlapping shale (3 stepped tiers across top plane & brow y=1..9)
    # Tier 1: Crown back shale plates (y=1..4, x=7..24)
    # Left-back plate (x=7..16) overlapping right-back plate (x=16..24)
    hline(img, 8, 23, 1, s_out)
    put(img, 7, 2, s_out)
    hline(img, 8, 14, 2, s_hi)
    put(img, 15, 2, s_lit)
    put(img, 16, 2, s_out)
    hline(img, 17, 22, 2, s_lit)
    put(img, 23, 2, s_mid)
    put(img, 24, 2, s_out)

    put(img, 6, 3, s_out)
    hline(img, 7, 13, 3, s_lit)
    hline(img, 14, 15, 3, s_mid)
    put(img, 16, 3, s_out)
    hline(img, 17, 22, 3, s_mid)
    hline(img, 23, 24, 3, s_shd)
    put(img, 25, 3, s_out)

    # Tier 2: Mid-top overlapping shale slabs (3 plates stepping across y=3..6, x=4..27)
    # Left mid slab (x=4..11)
    hline(img, 5, 10, 3, s_out)
    put(img, 4, 4, s_out)
    hline(img, 5, 9, 4, s_rim)
    put(img, 10, 4, s_hi)
    put(img, 11, 4, s_out)
    put(img, 4, 5, s_out)
    hline(img, 5, 9, 5, s_lit)
    put(img, 10, 5, s_mid)
    hline(img, 5, 10, 6, s_out)

    # Right mid slab (x=20..27)
    hline(img, 21, 26, 3, s_out)
    put(img, 20, 4, s_out)
    hline(img, 21, 25, 4, s_mid)
    put(img, 26, 4, s_shd)
    put(img, 27, 4, s_out)
    put(img, 21, 5, s_shd)
    hline(img, 22, 26, 5, s_drk)
    put(img, 27, 5, s_out)
    hline(img, 21, 26, 6, s_out)

    # Center mid overlapping slab (x=10..21, overlaps inner edges of left and right mid slabs)
    hline(img, 11, 20, 3, s_out)
    put(img, 10, 4, s_out)
    hline(img, 11, 16, 4, s_hi)
    hline(img, 17, 20, 4, s_lit)
    put(img, 21, 4, s_out)
    put(img, 10, 5, s_out)
    hline(img, 11, 17, 5, s_mid)
    hline(img, 18, 20, 5, s_shd)
    put(img, 21, 5, s_out)

    # Tier 3: Heavy drooping upper eyelid of overlapping shale plates (y=5..9, x=6..25)
    # Left drooping lid plate (x=6..13, y=6..9)
    hline(img, 7, 12, 5, s_out)
    put(img, 6, 6, s_out)
    hline(img, 7, 11, 6, s_hi)
    put(img, 12, 6, s_lit)
    put(img, 6, 7, s_out)
    hline(img, 7, 11, 7, s_mid)
    put(img, 12, 7, s_shd)
    put(img, 6, 8, s_out)
    hline(img, 7, 8, 8, s_drk)
    hline(img, 9, 12, 8, s_out)
    hline(img, 6, 8, 9, s_out)

    # Right drooping lid plate (x=18..25, y=6..9)
    hline(img, 19, 24, 5, s_out)
    put(img, 19, 6, s_lit)
    hline(img, 20, 24, 6, s_mid)
    put(img, 25, 6, s_out)
    put(img, 19, 7, s_shd)
    hline(img, 20, 24, 7, s_drk)
    put(img, 25, 7, s_out)
    hline(img, 19, 22, 8, s_out)
    hline(img, 23, 24, 8, s_drk)
    put(img, 25, 8, s_out)
    hline(img, 23, 25, 9, s_out)

    # Heavy central keystone shale lid plate (x=11..20, y=5..8, overlapping side lid plates)
    hline(img, 12, 19, 5, s_out)
    put(img, 11, 6, s_out)
    hline(img, 12, 15, 6, s_rim)
    hline(img, 16, 19, 6, s_hi)
    put(img, 20, 6, s_out)
    put(img, 11, 7, s_out)
    hline(img, 12, 15, 7, s_mid)
    hline(img, 16, 18, 7, s_shd)
    put(img, 19, 7, s_drk)
    put(img, 20, 7, s_out)
    hline(img, 11, 20, 8, s_out)

    return img


def draw_broom_nest():
    """32x48: Three upturned brooms fanning from a squat blue floor pot, red bindings, chipped star opening."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Material ramps
    b_out = PAL["blue"][0]      # #101a40
    b_drk = PAL["blue"][1]      # #1c3068
    b_mid = PAL["blue"][2]      # #2c4c90
    b_brt = PAL["blue"][3]      # #4470b0
    b_lit = PAL["blue"][4]      # #6c98cc
    b_hi = PAL["blue"][5]       # #a0c0e0
    cav = PAL["navy"][0]        # #0e1030

    chip_hi = PAL["tile"][6]    # #b8c8d0
    chip_md = PAL["tile"][5]    # #92a8b8

    w_out = PAL["wood"][0]      # #1e1420
    w_drk = PAL["wood"][1]      # #33202a
    w_shd = PAL["wood"][2]      # #4a2e2c
    w_mid = PAL["wood"][4]      # #7e5536
    w_lit = PAL["wood"][5]      # #9b6f44
    w_hi = PAL["wood"][6]       # #b88c5c

    st0 = PAL["straw"][0]       # #3c3020
    st1 = PAL["straw"][1]       # #5f5230
    st2 = PAL["straw"][2]       # #857644
    st3 = PAL["straw"][3]       # #aa9c5c
    st4 = PAL["straw"][4]       # #cabe7c
    st5 = PAL["straw"][5]       # #e4dca4

    r0 = PAL["red"][0]          # #3a1030
    r1 = PAL["red"][1]          # #641a30
    r2 = PAL["red"][2]          # #8e2a30
    r3 = PAL["red"][3]          # #b84434
    r4 = PAL["red"][4]          # #d86a44
    r5 = PAL["red"][5]          # #ee9a6a

    sh0 = PAL["kuro"][0]        # #14121f

    # 1. Soft opaque contact shadow under the squat pot
    hline(img, 9, 22, 47, sh0)
    hline(img, 5, 26, 46, sh0)
    hline(img, 8, 23, 46, cav)
    hline(img, 4, 27, 45, sh0)

    # 2. Squat blue pot back rim & open dark interior mouth (3/4 top view, y=25..30)
    hline(img, 9, 22, 25, b_out)
    put(img, 7, 26, b_out)
    put(img, 8, 26, b_out)
    hline(img, 9, 15, 26, b_lit)
    hline(img, 16, 22, 26, b_brt)
    put(img, 23, 26, b_out)
    put(img, 24, 26, b_out)

    for y in range(27, 31):
        hline(img, 5, 26, y, cav)
        put(img, 5, y, b_out)
        put(img, 6, y, b_hi if y <= 28 else b_lit)
        put(img, 25, y, b_mid)
        put(img, 26, y, b_out)
        if y == 27:
            hline(img, 7, 24, 27, b_out)
        elif y == 28:
            hline(img, 8, 16, 28, b_drk)

    # 3. Three wooden broom handles plunging down into the pot mouth (y=17..30)
    # Center vertical handle (x=14..17)
    for y in range(17, 31):
        put(img, 14, y, w_out)
        put(img, 15, y, w_hi)
        put(img, 16, y, w_mid)
        put(img, 17, y, w_out)

    # Left angled handle: from (6..9, y=20) down-right to (10..13, y=30)
    for y in range(20, 31):
        dx = (y - 20) * 4 // 10
        lx = 6 + dx
        put(img, lx, y, w_out)
        put(img, lx + 1, y, w_hi)
        put(img, lx + 2, y, w_lit if y < 26 else w_mid)
        put(img, lx + 3, y, w_out)

    # Right angled handle: from (22..25, y=20) down-left to (18..21, y=30)
    for y in range(20, 31):
        dx = (y - 20) * 4 // 10
        rx = 22 - dx
        put(img, rx, y, w_out)
        put(img, rx + 1, y, w_lit)
        put(img, rx + 2, y, w_shd)
        put(img, rx + 3, y, w_out)

    # 4. Three upturned broad straw broom heads bound in red
    # --- A. Center upright broom head (x=10..21, y=1..18) ---
    # Tufted bristle tips & 3/4 top bristle plane (y=1..5)
    for x in (11, 12, 13, 15, 16, 17, 19, 20):
        put(img, x, 1, st0)
    for y in (2, 3, 4):
        put(img, 10, y, st0)
        put(img, 21, y, st0)
        for x in range(11, 21):
            if y == 2 and x in (14, 18):
                put(img, x, y, st0)
            elif (x + y) % 3 == 0:
                put(img, x, y, st5)
            elif x < 17:
                put(img, x, y, st4)
            else:
                put(img, x, y, st3)
    # Front brow edge of center bristle top plane
    put(img, 10, 5, st0)
    hline(img, 11, 15, 5, st5)
    hline(img, 16, 18, 5, st4)
    hline(img, 19, 20, 5, st3)
    put(img, 21, 5, st0)

    # Broad front straw body (y=6..14)
    for y in range(6, 15):
        x1 = 10 if y <= 12 else 11
        x2 = 21 if y <= 12 else 20
        put(img, x1, y, st0)
        put(img, x2, y, st0)
        for x in range(x1 + 1, x2):
            # Vertical fibrous straw ridges with top-left to right shading
            if x <= 13:
                c = st5 if (x % 2 == 1 and y < 10) else st4
            elif x <= 16:
                c = st4 if (x % 2 == 1) else st3
            elif x <= 18:
                c = st3 if (x % 2 == 0) else st2
            else:
                c = st2 if (y < 9 and x == 19) else st1
            if (x in (13, 16, 18)) and (y == 7 or y == 13):
                c = st2 if x < 17 else st1
            put(img, x, y, c)

    # Center broom red stitched waist binding (y=10..11, curving to y=11..12 in center)
    for x in range(10, 22):
        yb = 11 if (13 <= x <= 18) else 10
        if x == 10 or x == 21:
            put(img, x, yb, r0)
            put(img, x, yb + 1, r0)
        else:
            top_c = r5 if x <= 13 else (r4 if x <= 16 else (r3 if x <= 18 else r2))
            bot_c = r3 if x <= 14 else (r2 if x <= 18 else r1)
            if x % 2 == 0:
                top_c = r5 if x <= 15 else r4
            put(img, x, yb, top_c)
            put(img, x, yb + 1, bot_c)

    # Center broom gathered red neck collar (y=15..17, x=12..19) + straw heel (y=18)
    for y in (15, 16, 17):
        put(img, 12, y, r0)
        put(img, 13, y, r5 if y < 17 else r4)
        put(img, 14, y, r4 if y < 17 else r3)
        put(img, 15, y, r5 if y == 16 else r3)
        put(img, 16, y, r3 if y < 17 else r2)
        put(img, 17, y, r2)
        put(img, 18, y, r1)
        put(img, 19, y, r0)
    put(img, 13, 18, st0)
    put(img, 14, 18, st4)
    put(img, 15, 18, st3)
    put(img, 16, 18, st2)
    put(img, 17, 18, st1)
    put(img, 18, 18, st0)

    # --- B. Left fanned upturned broom head (x=1..11, y=5..21, leaning left) ---
    # 3/4 splayed top bristle plane (y=5..9, tilted left)
    for x in (3, 4, 6, 7, 8):
        put(img, x, 5, st0)
    hline(img, 2, 9, 6, st0)
    hline(img, 3, 5, 6, st5)
    hline(img, 6, 8, 6, st4)

    for y in (7, 8, 9):
        x1 = 1
        x2 = 10
        put(img, x1, y, st0)
        put(img, x2, y, st0)
        for x in range(x1 + 1, x2):
            if y == 7 and x == 5:
                put(img, x, y, st3)
            elif x <= 6:
                put(img, x, y, st5)
            elif x <= 8:
                put(img, x, y, st4)
            else:
                put(img, x, y, st3)

    # Broad angled straw front body (y=10..17)
    left_spans = {
        10: (1, 10),
        11: (1, 11),
        12: (1, 11),
        13: (2, 11),
        14: (2, 11),
        15: (3, 11),
        16: (3, 10),
        17: (4, 10),
    }
    for y, (x1, x2) in left_spans.items():
        put(img, x1, y, st0)
        put(img, x2, y, st0)
        for x in range(x1 + 1, x2):
            stripe = (x * 2 - y) % 3
            if x <= x1 + 3:
                c = st5 if stripe == 0 else st4
            elif x <= x1 + 6:
                c = st4 if stripe == 0 else st3
            else:
                c = st2 if stripe == 0 else st1
            put(img, x, y, c)

    # Left broom angled red waist binding (perpendicular to left-tilted axis, y=13..15)
    for x in range(2, 12):
        yb = 14 if x <= 5 else (13 if x <= 8 else 12)
        if x == 2 or x == 11:
            put(img, x, yb, r0)
            put(img, x, yb + 1, r0)
        else:
            tc = r5 if x <= 5 else (r4 if x <= 8 else r2)
            bc = r3 if x <= 6 else (r2 if x <= 9 else r1)
            put(img, x, yb, tc)
            put(img, x, yb + 1, bc)

    # Left broom tight red neck binding collar (y=17..20, x=4..10)
    for x in range(4, 11):
        yb = 18 if x <= 6 else 17
        if x == 4 or x == 10:
            put(img, x, yb, r0)
            put(img, x, yb + 1, r0)
        else:
            c_hi = r5 if x <= 6 else (r4 if x == 7 else (r3 if x == 8 else r2))
            c_lo = r4 if x <= 6 else (r3 if x == 7 else (r2 if x == 8 else r1))
            put(img, x, yb, c_hi)
            put(img, x, yb + 1, c_lo)
            put(img, x, yb + 2, r0 if x in (5, 9) else c_lo)
    put(img, 5, 20, st0)
    put(img, 6, 20, st4)
    put(img, 7, 20, st3)
    put(img, 8, 20, st1)
    put(img, 9, 20, st0)

    # --- C. Right fanned upturned broom head (x=20..30, y=5..21, leaning right) ---
    # 3/4 splayed top bristle plane (y=5..9, tilted right, shaded for top-left light)
    for x in (23, 24, 25, 27, 28):
        put(img, x, 5, st0)
    hline(img, 22, 29, 6, st0)
    hline(img, 23, 25, 6, st5)
    hline(img, 26, 28, 6, st3)

    for y in (7, 8, 9):
        x1 = 21
        x2 = 30
        put(img, x1, y, st0)
        put(img, x2, y, st0)
        for x in range(x1 + 1, x2):
            if y == 7 and x == 26:
                put(img, x, y, st2)
            elif x <= 24:
                put(img, x, y, st4)
            elif x <= 27:
                put(img, x, y, st3)
            else:
                put(img, x, y, st2)

    # Broad angled straw front body (y=10..17)
    right_spans = {
        10: (21, 30),
        11: (20, 30),
        12: (20, 30),
        13: (20, 29),
        14: (20, 29),
        15: (20, 28),
        16: (21, 28),
        17: (21, 27),
    }
    for y, (x1, x2) in right_spans.items():
        put(img, x1, y, st0)
        put(img, x2, y, st0)
        for x in range(x1 + 1, x2):
            stripe = (x * 2 + y) % 3
            if x <= x1 + 3:
                c = st4 if stripe == 0 else st3
            elif x <= x1 + 5:
                c = st3 if stripe == 0 else st2
            else:
                c = st2 if stripe == 0 else st1
            put(img, x, y, c)

    # Right broom angled red waist binding (y=12..15)
    for x in range(20, 30):
        yb = 12 if x <= 22 else (13 if x <= 25 else 14)
        if x == 20 or x == 29:
            put(img, x, yb, r0)
            put(img, x, yb + 1, r0)
        else:
            tc = r5 if x <= 23 else (r4 if x <= 25 else (r3 if x <= 27 else r2))
            bc = r3 if x <= 23 else (r2 if x <= 26 else r1)
            put(img, x, yb, tc)
            put(img, x, yb + 1, bc)

    # Right broom tight red neck binding collar (y=17..20, x=21..27)
    for x in range(21, 28):
        yb = 17 if x <= 24 else 18
        if x == 21 or x == 27:
            put(img, x, yb, r0)
            put(img, x, yb + 1, r0)
        else:
            c_hi = r4 if x <= 23 else (r3 if x == 24 else r2)
            c_lo = r3 if x == 22 else (r2 if x <= 24 else r1)
            put(img, x, yb, c_hi)
            put(img, x, yb + 1, c_lo)
            put(img, x, yb + 2, r0 if x in (22, 26) else c_lo)
    put(img, 22, 20, st0)
    put(img, 23, 20, st3)
    put(img, 24, 20, st2)
    put(img, 25, 20, st1)
    put(img, 26, 20, st0)

    # 5. Squat Blue Floor Pot front rim & bulbous body (drawn over handle bases at y=30..45)
    pot_spans = {
        30: (5, 26),
        31: (5, 26),
        32: (5, 26),
        33: (4, 27),
        34: (3, 28),
        35: (3, 28),
        36: (3, 28),
        37: (3, 28),
        38: (3, 28),
        39: (3, 28),
        40: (3, 28),
        41: (4, 27),
        42: (4, 27),
        43: (5, 26),
        44: (6, 25),
        45: (8, 23),
    }

    for y, (x1, x2) in pot_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 45:
                put(img, x, y, b_out)
            elif y == 44 and (x <= x1 + 1 or x >= x2 - 1):
                put(img, x, y, b_out)
            elif y == 30:
                # Upper edge of front rim wrapping over broom handles
                if 7 <= x <= 24:
                    put(img, x, y, b_out if (x == 7 or x == 24) else (b_hi if x <= 14 else (b_lit if x <= 20 else b_brt)))
                else:
                    put(img, x, y, b_lit if x < 16 else b_mid)
            elif y == 31:
                # Thick glazed front rim highlight
                if x <= 13:
                    put(img, x, y, b_hi if x >= 7 else b_lit)
                elif x <= 20:
                    put(img, x, y, b_lit)
                else:
                    put(img, x, y, b_brt if x <= 23 else b_mid)
            elif y == 32:
                # Neck crease under front lip
                put(img, x, y, b_mid if x <= 13 else (b_drk if x <= 22 else b_out))
            elif y == 43:
                # Molded base foot groove
                put(img, x, y, b_mid if x <= 12 else b_drk)
            else:
                # Squat round belly cylinder/sphere shading (top-left light)
                if x == x1 + 1:
                    put(img, x, y, b_mid)
                elif x <= 9:
                    put(img, x, y, b_hi if (7 <= x <= 8 and 34 <= y <= 38) else b_lit)
                elif x <= 17:
                    put(img, x, y, b_brt)
                elif x <= 22:
                    put(img, x, y, b_mid)
                else:
                    put(img, x, y, b_drk)

    # 6. Chipped star-shaped opening in the pot's front (centered around x=11..20, y=33..42)
    star_rows = {
        34: [(15, 16)],
        35: [(14, 17)],
        36: [(11, 20)],
        37: [(12, 19)],
        38: [(13, 18)],
        39: [(13, 18)],
        40: [(12, 14), (17, 19)],
        41: [(12, 13), (18, 19)],
        42: [(12, 12), (19, 19)],
    }

    star_set = set()
    for y, segs in star_rows.items():
        for sx1, sx2 in segs:
            for x in range(sx1, sx2 + 1):
                star_set.add((x, y))

    # Outline star opening perimeter on the ceramic body
    for (sx, sy) in star_set:
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in star_set and 33 <= ny <= 43:
                put(img, nx, ny, b_out)

    # Fill star interior with dark cavity + 3/4 upper wall thickness + glimpses of wood stems inside
    for (sx, sy) in sorted(star_set):
        if (sx, sy - 1) not in star_set:
            # 3/4 view reveals 1px underside thickness of the upper ceramic cutout wall
            put(img, sx, sy, b_drk if sx <= 16 else b_out)
        else:
            put(img, sx, sy, cav)
            # Subtle interior broomstick ends glimpsed deep inside the pot
            if sx in (13, 14) and 37 <= sy <= 39:
                put(img, sx, sy, w_shd if sx == 13 else w_drk)
            elif sx in (16, 17) and 36 <= sy <= 39:
                put(img, sx, sy, w_drk)

    # Chipped unglazed ceramic edges & hairline fracture nicks around the star points
    # Bright chipped facets catching top-left light on lower/inner edges
    put(img, 15, 40, chip_hi)
    put(img, 16, 40, chip_md)
    put(img, 11, 37, chip_hi)
    put(img, 12, 38, chip_md)
    put(img, 19, 37, chip_hi)
    put(img, 20, 37, chip_md)
    put(img, 14, 34, chip_md)
    put(img, 14, 41, chip_hi)
    put(img, 20, 41, b_lit)
    # Hairline chip cracks radiating 1-2px from star tips
    put(img, 10, 36, b_out)
    put(img, 9, 35, b_drk)
    put(img, 16, 33, b_out)
    put(img, 20, 42, b_out)
    put(img, 21, 43, b_drk)

    return img


def draw_thunder_fork():
    """16x32: Two blunt cobalt prongs on single brass stem & weighted foot, white lightning inlay."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    # Cobalt ramp
    c_out = PAL["blue"][0]      # #101a40
    c_drk = PAL["blue"][1]      # #1c3068
    c_mid = PAL["blue"][2]      # #2c4c90
    c_brt = PAL["blue"][3]      # #4470b0
    c_lit = PAL["blue"][4]      # #6c98cc
    c_hi = PAL["blue"][5]       # #a0c0e0

    # White inlay ramp
    w_pure = PAL["white"][6]    # #fcfaf4
    w_soft = PAL["coolwhite"][4]# #dde2e8
    w_edge = PAL["coolwhite"][3]# #c4cad6

    # Brass stem ramp
    br_out = PAL["yellow"][0]   # #4a3020
    br_drk = PAL["yellow"][1]   # #7a5420
    br_mid = PAL["yellow"][2]   # #aa8024
    br_brt = PAL["yellow"][3]   # #d4ac38
    br_lit = PAL["yellow"][4]   # #ecd060
    br_spc = PAL["yellow"][5]   # #f8eca0

    # Weighted cast-steel foot ramp
    st_out = PAL["steel"][0]    # #1c1c2c
    st_drk = PAL["steel"][1]    # #30303f
    st_shd = PAL["steel"][2]    # #484a58
    st_mid = PAL["steel"][3]    # #646874
    st_lit = PAL["steel"][4]    # #848a92
    st_hi = PAL["steel"][5]     # #a8aeb0
    st_spc = PAL["steel"][6]    # #cdd2d0

    sh0 = PAL["kuro"][0]        # #14121f

    # 1. Soft opaque contact shadow (y=30..31)
    hline(img, 4, 11, 31, sh0)
    hline(img, 2, 13, 30, sh0)
    hline(img, 3, 12, 30, st_out)

    # 2. Weighted foot in 3/4 top-down perspective (y=22..29, x=1..14)
    # Visible 3/4 top deck (y=22..26)
    hline(img, 4, 11, 22, st_out)
    put(img, 2, 23, st_out)
    put(img, 3, 23, st_out)
    hline(img, 4, 7, 23, st_hi)
    hline(img, 8, 10, 23, st_lit)
    put(img, 11, 23, st_mid)
    put(img, 12, 23, st_out)
    put(img, 13, 23, st_out)

    for y in (24, 25):
        put(img, 1, y, st_out)
        hline(img, 2, 4, y, st_hi)
        hline(img, 5, 9, y, st_lit)
        hline(img, 10, 12, y, st_mid)
        put(img, 13, y, st_shd)
        put(img, 14, y, st_out)

    # Front rim bevel of the weighted foot's top plane (y=26)
    put(img, 1, 26, st_out)
    put(img, 2, 26, st_lit)
    hline(img, 3, 5, 26, st_spc)
    hline(img, 6, 9, 26, st_hi)
    hline(img, 10, 11, 26, st_lit)
    hline(img, 12, 13, 26, st_mid)
    put(img, 14, 26, st_out)

    # Heavy vertical front skirt of the weighted foot (y=27..29)
    for y in (27, 28):
        put(img, 1, y, st_out)
        put(img, 2, y, st_shd)
        put(img, 3, y, st_hi if y == 27 else st_lit)
        put(img, 4, y, st_lit)
        hline(img, 5, 7, y, st_mid)
        hline(img, 8, 10, y, st_shd)
        hline(img, 11, 13, y, st_drk)
        put(img, 14, y, st_out)

    put(img, 2, 29, st_out)
    put(img, 3, 29, st_out)
    hline(img, 4, 6, 29, st_shd)
    hline(img, 7, 10, 29, st_drk)
    hline(img, 11, 13, 29, st_out)

    # 3. Single brass stem rising from the center of the weighted foot (y=19..25)
    # Brass base bushing seated onto the foot's top deck (y=25, x=4..11)
    put(img, 4, 25, br_out)
    put(img, 5, 25, br_lit)
    put(img, 6, 25, br_spc)
    put(img, 7, 25, br_brt)
    put(img, 8, 25, br_mid)
    put(img, 9, 25, br_drk)
    put(img, 10, 25, br_drk)
    put(img, 11, 25, br_out)
    put(img, 12, 25, st_shd)  # small cast shadow on foot deck

    # Cylindrical single brass stem (y=20..24, x=5..10)
    for y in range(20, 25):
        put(img, 5, y, br_out)
        put(img, 6, y, br_spc if y >= 21 else br_lit)
        put(img, 7, y, br_brt)
        put(img, 8, y, br_mid)
        put(img, 9, y, br_drk)
        put(img, 10, y, br_out)

    # Upper brass collar clasping the base of the cobalt fork (y=19, x=4..11)
    put(img, 4, 19, br_out)
    put(img, 5, 19, br_spc)
    put(img, 6, 19, br_lit)
    put(img, 7, 19, br_brt)
    put(img, 8, 19, br_mid)
    put(img, 9, 19, br_drk)
    put(img, 10, 19, br_drk)
    put(img, 11, 19, br_out)

    # 4. Two blunt cobalt prongs & broad fork front (y=1..18, x=1..14)
    # Blunt rectangular 3/4 top planes of left prong (x=1..6) and right prong (x=9..14) at y=1..4
    hline(img, 1, 6, 1, c_out)
    hline(img, 9, 14, 1, c_out)

    for y in (2, 3):
        # Left prong top plane
        put(img, 1, y, c_out)
        put(img, 2, y, c_hi)
        put(img, 3, y, c_hi if y == 2 else c_lit)
        put(img, 4, y, c_lit)
        put(img, 5, y, c_brt)
        put(img, 6, y, c_out)
        # Right prong top plane
        put(img, 9, y, c_out)
        put(img, 10, y, c_hi if y == 2 else c_lit)
        put(img, 11, y, c_lit)
        put(img, 12, y, c_brt)
        put(img, 13, y, c_mid)
        put(img, 14, y, c_out)

    # Front bevel of blunt prong top planes (y=4)
    put(img, 1, 4, c_out)
    hline(img, 2, 4, 4, c_hi)
    put(img, 5, 4, c_lit)
    put(img, 6, 4, c_out)

    put(img, 9, 4, c_out)
    hline(img, 10, 11, 4, c_hi)
    put(img, 12, 4, c_lit)
    put(img, 13, 4, c_brt)
    put(img, 14, 4, c_out)

    # Vertical cobalt prong shafts (y=5..9)
    for y in range(5, 10):
        # Left prong
        put(img, 1, y, c_out)
        put(img, 2, y, c_lit)
        put(img, 3, y, c_brt)
        put(img, 4, y, c_brt)
        put(img, 5, y, c_mid)
        put(img, 6, y, c_out)
        # Right prong
        put(img, 9, y, c_out)
        put(img, 10, y, c_lit)
        put(img, 11, y, c_brt)
        put(img, 12, y, c_mid)
        put(img, 13, y, c_drk)
        put(img, 14, y, c_out)

    # Inner U-saddle top plane connecting the two prongs (x=7..8, y=9..11)
    hline(img, 7, 8, 9, c_out)

    # Broad cobalt fork front / yoke (y=10..18, x=1..14)
    for y in range(10, 18):
        put(img, 1, y, c_out)
        put(img, 2, y, c_lit)
        hline(img, 3, 6, y, c_brt)
        hline(img, 7, 10, y, c_mid)
        hline(img, 11, 12, y, c_mid if y <= 13 else c_drk)
        put(img, 13, y, c_drk)
        put(img, 14, y, c_out)

    # Highlight the 3/4 top saddle plane at y=10..11 between prongs
    put(img, 6, 10, c_lit)
    put(img, 7, 10, c_hi)
    put(img, 8, 10, c_lit)
    put(img, 9, 10, c_brt)
    put(img, 7, 11, c_lit)
    put(img, 8, 11, c_brt)

    # Tapered bottom bevel of cobalt fork meeting the brass collar (y=18, x=2..13)
    put(img, 2, 18, c_out)
    put(img, 3, 18, c_out)
    hline(img, 4, 6, 18, c_mid)
    hline(img, 7, 11, 18, c_drk)
    put(img, 12, 18, c_out)
    put(img, 13, 18, c_out)

    # 5. White lightning-shaped inlay crossing the fork's broad front (y=9..17, x=3..11)
    # Recessed dark cobalt inlay groove border for crisp separation
    inlay_main = [
        (11, 9),
        (10, 10), (11, 10),
        (8, 11), (9, 11),
        (6, 12), (7, 12),
        (5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13),
        (8, 14), (9, 14), (10, 14),
        (6, 15), (7, 15), (8, 15),
        (4, 16), (5, 16), (6, 16),
        (3, 17), (4, 17),
    ]
    inlay_soft = [
        (10, 11),
        (8, 12),
        (11, 13),
        (7, 14),
    ]
    all_inlay = set(inlay_main) | set(inlay_soft)

    # Subtle dark cobalt groove around the inlaid white lightning bolt
    for (ix, iy) in all_inlay:
        for nx, ny in ((ix + 1, iy), (ix, iy + 1), (ix - 1, iy)):
            if (nx, ny) not in all_inlay and 2 <= nx <= 13 and 9 <= ny <= 17:
                if nx >= ix or ny > iy:
                    put(img, nx, ny, c_drk)

    # Crisp dark notch accents inside the lightning Z-corners
    put(img, 9, 12, c_out)
    put(img, 10, 12, c_drk)
    put(img, 5, 14, c_drk)
    put(img, 6, 14, c_out)

    # Fill white lightning inlay pixels
    for (ix, iy) in inlay_soft:
        put(img, ix, iy, w_edge)
    for (ix, iy) in inlay_main:
        if (ix + 1, iy) not in all_inlay and ix > 5:
            put(img, ix, iy, w_soft)
        else:
            put(img, ix, iy, w_pure)
    # Ensure razor-bright core spine along the bolt
    for px, py in ((11, 9), (10, 10), (9, 11), (7, 12), (6, 13), (7, 13), (8, 13), (9, 13), (9, 14), (7, 15), (5, 16), (3, 17)):
        put(img, px, py, w_pure)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-sleeping-eye", (32, 16), draw_stone_sleeping_eye()),
        ("fa-broom-nest", (32, 48), draw_broom_nest()),
        ("fa-thunder-fork", (16, 32), draw_thunder_fork()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()