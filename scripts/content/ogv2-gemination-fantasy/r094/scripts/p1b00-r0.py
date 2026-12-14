import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_cooler():
    """fa-dune-rammed-earth-cooler: 32x48 px.
    A squat palmwood food cabinet stands on four feet, with a wet indigo cloth
    dipping into its broad top basin and covering half the slatted front.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(101)

    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    E = PAL["earth"]
    S = PAL["soil"]
    G = PAL["glass"]
    T = PAL["tile"]
    N = PAL["navy"]
    B = PAL["blue"]
    P = PAL["pavement"]

    # 1. Opaque contact shadow on floor under the cabinet & four feet
    hline(img, 5, 26, 42, P[1])
    hline(img, 3, 28, 43, P[1])
    hline(img, 6, 25, 43, P[0])
    hline(img, 2, 29, 44, P[0])
    set_px(img, 2, 44, P[1])
    set_px(img, 29, 44, P[1])
    hline(img, 2, 29, 45, P[0])
    set_px(img, 2, 45, P[1])
    set_px(img, 29, 45, P[1])
    hline(img, 3, 7, 46, P[1])
    hline(img, 24, 28, 46, P[1])
    hline(img, 8, 23, 46, P[1])

    # 2. Four feet (two recessed back feet + two sturdy front corner feet)
    # Back-left foot (peeking behind/under the front apron)
    fill_rect(img, 8, 39, 11, 42, W[0])
    fill_rect(img, 9, 40, 10, 41, W[1])
    set_px(img, 9, 40, W[2])

    # Back-right foot
    fill_rect(img, 20, 39, 23, 42, W[0])
    fill_rect(img, 21, 40, 22, 41, W[1])

    # Front-left foot
    fill_rect(img, 2, 39, 6, 44, W[0])
    hline(img, 3, 5, 45, W[0])
    hline(img, 3, 5, 39, W[1])
    vline(img, 3, 40, 43, C[3])
    set_px(img, 3, 40, C[4])
    set_px(img, 3, 44, W[4])
    vline(img, 4, 40, 43, W[4])
    set_px(img, 4, 42, C[3])
    set_px(img, 4, 44, W[3])
    vline(img, 5, 40, 44, W[2])

    # Front-right foot
    fill_rect(img, 25, 39, 29, 44, W[0])
    hline(img, 26, 28, 45, W[0])
    hline(img, 26, 28, 39, W[1])
    vline(img, 26, 40, 43, C[2])
    set_px(img, 26, 44, W[3])
    vline(img, 27, 40, 43, W[3])
    set_px(img, 27, 44, W[2])
    vline(img, 28, 40, 44, W[1])

    # 3. Main squat cabinet shell (x=2..29, y=4..39)
    # Top plane spans y=4..17 (14px deep ~34% of total height 42px)
    hline(img, 3, 28, 4, W[0])
    fill_rect(img, 2, 5, 29, 39, W[0])

    # Top palmwood rim surrounding the broad top basin
    fill_rect(img, 3, 5, 28, 17, C[3])
    hline(img, 3, 20, 5, C[5])
    hline(img, 21, 28, 5, C[4])
    vline(img, 3, 5, 16, C[4])
    vline(img, 4, 6, 16, C[3])
    vline(img, 27, 6, 16, W[4])
    vline(img, 28, 6, 17, W[3])
    hline(img, 3, 26, 17, C[5])
    hline(img, 25, 28, 17, C[4])
    hline(img, 4, 27, 16, C[4])

    # Fibrous palmwood grain & corner post end-grain details on top rim
    for px_x, px_y in [(4, 5), (27, 5), (4, 16), (27, 16)]:
        set_px(img, px_x, px_y, W[3])
    for gx in (7, 11, 16, 21, 24):
        set_px(img, gx, 5, C[3])
        set_px(img, gx + 1, 16, W[4])

    # Broad recessed top basin (x=5..26, y=6..15) with rammed-earth clay liner
    hline(img, 5, 26, 6, W[1])  # inner rim drop lip
    # Back inner rammed-earth basin wall (3/4 perspective depth)
    hline(img, 5, 26, 7, E[2])
    hline(img, 18, 26, 7, E[3])
    hline(img, 5, 26, 8, S[2])
    hline(img, 18, 26, 8, E[1])
    vline(img, 5, 7, 15, S[1])
    vline(img, 26, 7, 15, E[2])

    # Cool evaporative water filling the broad basin (x=6..25, y=9..15)
    hline(img, 6, 25, 9, G[1])
    fill_rect(img, 6, 10, 25, 11, G[2])
    fill_rect(img, 6, 12, 25, 13, G[3])
    fill_rect(img, 6, 14, 25, 15, G[4])
    # Shaded right & front inner basin edges in water
    vline(img, 24, 10, 14, G[2])
    vline(img, 25, 9, 15, G[1])
    hline(img, 6, 25, 15, T[2])

    # Water surface ripples & top-left specular glints on uncovered right water
    hline(img, 18, 22, 11, G[5])
    hline(img, 19, 20, 11, G[6])
    hline(img, 20, 23, 13, G[5])
    set_px(img, 17, 13, G[4])
    set_px(img, 22, 10, G[4])

    # 4. Front face of the squat palmwood cabinet (y=18..38, x=3..28)
    # Upper beam / rammed-earth insulated frieze band
    hline(img, 3, 20, 18, C[4])
    hline(img, 21, 28, 18, C[3])
    hline(img, 3, 28, 19, W[4])
    for rx in range(5, 27, 3):
        set_px(img, rx, 19, E[2])
        set_px(img, rx + 1, 18, C[3])
    hline(img, 4, 27, 20, W[1])

    # Left corner post (lit from top-left)
    vline(img, 3, 18, 38, C[3])
    vline(img, 4, 19, 38, W[4])
    for gy in (20, 24, 29, 34, 37):
        set_px(img, 3, gy, C[4])
        set_px(img, 4, gy + 1 if gy < 38 else gy, W[3])

    # Right corner post (shaded side)
    vline(img, 27, 19, 38, W[3])
    vline(img, 28, 18, 38, W[2])
    for gy in (21, 26, 31, 36):
        set_px(img, 27, gy, C[2])
        set_px(img, 28, gy, W[1])

    # Bottom palmwood rail
    hline(img, 3, 20, 37, C[3])
    hline(img, 21, 28, 37, W[4])
    hline(img, 3, 20, 38, W[3])
    hline(img, 21, 28, 38, W[2])

    # Center vertical frame divider
    vline(img, 15, 20, 36, W[3])
    vline(img, 16, 20, 36, W[2])

    # Slatted front panels (left panel x=5..14, right panel x=17..26, y=21..36)
    fill_rect(img, 5, 21, 14, 36, DW[0])
    fill_rect(img, 17, 21, 26, 36, DW[0])

    slat_rows = [21, 24, 27, 30, 33]
    for sy in slat_rows:
        # Left panel slats
        hline(img, 5, 14, sy, C[3])
        hline(img, 5, 14, sy + 1, W[3])
        # Right panel slats
        hline(img, 17, 23, sy, C[3])
        hline(img, 24, 26, sy, W[4])
        hline(img, 17, 23, sy + 1, W[3])
        hline(img, 24, 26, sy + 1, W[2])
        # Fibrous palm grain variation along slats
        for sx in (6, 10, 13, 19, 22, 25):
            if rng.random() < 0.65:
                set_px(img, sx, sy, C[4] if sx < 23 else C[2])
            else:
                set_px(img, sx, sy + 1, W[2])
        # Frame stile edge shadow inside gaps
        set_px(img, 5, sy + 2, W[1])
        set_px(img, 17, sy + 2, W[1])
        set_px(img, 26, sy + 2, DW[1])

    # Bottom inner trim strip of doors at y=36
    hline(img, 5, 14, 36, W[2])
    hline(img, 17, 26, 36, W[2])

    # Small wooden turn-button latch on uncovered right slatted door
    set_px(img, 18, 27, C[5])
    set_px(img, 19, 27, C[4])
    set_px(img, 18, 28, C[3])
    set_px(img, 19, 28, W[3])
    set_px(img, 18, 29, W[0])
    set_px(img, 19, 29, W[0])

    # 5. Wet indigo cloth dipping into top basin & covering left half of slatted front
    # Submerged cloth end inside the water basin (x=7..16, y=10..14)
    fill_rect(img, 8, 10, 15, 12, N[1])
    fill_rect(img, 7, 12, 16, 14, N[2])
    hline(img, 8, 15, 10, G[1])
    set_px(img, 8, 11, B[1])
    set_px(img, 11, 11, B[2])
    set_px(img, 14, 11, N[1])
    # Water ripples overlapping the submerged cloth so it clearly dips *into* the water
    hline(img, 8, 10, 11, G[4])
    hline(img, 12, 15, 12, G[4])
    set_px(img, 13, 12, G[5])
    set_px(img, 7, 13, G[3])
    set_px(img, 16, 13, G[3])

    # Cloth rising out of water & draping over the front basin rim (x=6..16, y=14..18)
    vline(img, 6, 15, 33, N[0])
    vline(img, 16, 14, 33, N[0])
    set_px(img, 7, 14, N[0])
    hline(img, 8, 15, 14, B[2])
    set_px(img, 9, 14, B[3])
    set_px(img, 12, 14, B[3])

    # Glossy wet rim crest (y=15..18)
    for y in range(15, 19):
        set_px(img, 7, y, B[3] if y != 16 else B[4])
        set_px(img, 8, y, B[4] if y in (16, 17) else B[3])
        set_px(img, 9, y, N[2] if y == 15 else B[2])
        set_px(img, 10, y, B[2])
        set_px(img, 11, y, B[4] if y in (16, 17) else B[3])
        set_px(img, 12, y, B[4] if y == 16 else B[3])
        set_px(img, 13, y, N[3] if y == 16 else N[2])
        set_px(img, 14, y, B[3] if y == 16 else B[2])
        set_px(img, 15, y, N[2] if y < 18 else N[1])
    # Wet specular highlights on top-left fold crests
    set_px(img, 8, 16, B[5])
    set_px(img, 11, 16, B[5])

    # Hanging cloth pleats covering left half of the slatted front (x=6..16, y=19..34)
    # Pleat profiles: ridges at x=7..8, x=11..12, x=14; valleys at x=9..10, x=13, x=15
    col_profiles = {
        7: (34, [B[3], B[3], B[2], B[2], N[2], N[1]]),
        8: (34, [B[4], B[3], B[3], B[2], N[2], N[1]]),
        9: (33, [N[2], N[2], N[1], N[1], N[1], N[1]]),
        10: (33, [B[2], B[2], N[2], N[2], N[1], N[1]]),
        11: (34, [B[3], B[3], B[2], B[2], N[2], N[1]]),
        12: (34, [B[4], B[3], N[3], B[2], N[2], N[1]]),
        13: (33, [N[2], N[2], N[1], N[1], N[1], N[1]]),
        14: (34, [N[3], B[2], B[2], N[2], N[2], N[1]]),
        15: (33, [N[2], N[1], N[1], N[1], N[1], N[1]]),
    }
    for cx, (hem_y, shades) in col_profiles.items():
        for y in range(19, hem_y):
            idx = min(len(shades) - 1, (y - 19) * len(shades) // (hem_y - 19))
            set_px(img, cx, y, shades[idx])
        set_px(img, cx, hem_y, N[0])

    # Damp shadow cast by the wet cloth onto the center stile & exposed bottom slat
    vline(img, 17, 18, 34, W[0])
    hline(img, 7, 15, 35, DW[1])
    set_px(img, 9, 34, DW[1])
    set_px(img, 10, 34, W[1])
    set_px(img, 13, 34, DW[1])
    set_px(img, 15, 34, DW[1])
    # Tiny glistening water droplets clinging under the wet fold tips
    set_px(img, 8, 35, G[4])
    set_px(img, 12, 35, G[3])

    return img


def draw_lamp_seat():
    """fa-desert-oil-lamp-seat: 48x32 px.
    A hammered brass oil lamp forms a low chair, with a turquoise seat in its
    open belly, a long raised spout and a high loop handle.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    Y = PAL["yellow"]
    O = PAL["orange"]
    TL = PAL["teal"]
    P = PAL["pavement"]
    INK = PAL["ink"]

    # 1. Opaque contact shadow beneath pedestal base and spout overhang
    hline(img, 13, 33, 27, P[1])
    hline(img, 11, 36, 28, P[1])
    hline(img, 13, 32, 28, P[0])
    hline(img, 11, 35, 29, P[0])
    set_px(img, 11, 29, P[1])
    set_px(img, 35, 29, P[1])
    hline(img, 14, 31, 30, P[1])
    # Faint shadow under high handle & raised spout
    hline(img, 6, 10, 28, P[1])
    hline(img, 36, 39, 28, P[1])

    # 2. Flared hammered brass pedestal ring foot (x=13..31, y=25..28)
    hline(img, 15, 29, 25, Y[1])
    set_px(img, 15, 25, Y[0])
    set_px(img, 29, 25, Y[0])

    hline(img, 14, 30, 26, Y[2])
    set_px(img, 14, 26, Y[0])
    hline(img, 15, 19, 26, Y[4])
    hline(img, 20, 24, 26, Y[3])
    hline(img, 25, 29, 26, Y[1])
    set_px(img, 30, 26, Y[0])

    hline(img, 13, 31, 27, Y[2])
    set_px(img, 13, 27, Y[0])
    hline(img, 14, 18, 27, Y[4])
    set_px(img, 15, 27, Y[5])
    set_px(img, 16, 27, Y[5])
    hline(img, 19, 23, 27, Y[3])
    hline(img, 24, 27, 27, O[2])
    hline(img, 28, 30, 27, Y[1])
    set_px(img, 31, 27, Y[0])

    hline(img, 14, 30, 28, Y[0])

    # 3. High loop handle on the left (x=1..12, y=2..21) - 3/4 thick brass strap
    hline(img, 5, 9, 2, Y[0])

    set_px(img, 3, 3, Y[0])
    set_px(img, 4, 3, Y[0])
    hline(img, 5, 8, 3, Y[5])
    set_px(img, 9, 3, Y[4])
    set_px(img, 10, 3, Y[0])

    set_px(img, 2, 4, Y[0])
    hline(img, 3, 5, 4, Y[5])
    hline(img, 6, 9, 4, Y[4])
    set_px(img, 10, 4, Y[3])
    set_px(img, 11, 4, Y[0])

    set_px(img, 2, 5, Y[0])
    hline(img, 3, 4, 5, Y[4])
    set_px(img, 5, 5, Y[3])
    hline(img, 6, 8, 5, Y[0])  # ceiling of open loop hole
    hline(img, 9, 10, 5, Y[4])
    set_px(img, 11, 5, Y[3])
    set_px(img, 12, 5, Y[0])

    # Left vertical/curved outer strap of handle (y=6..16), keeping x=5..8 open hole
    set_px(img, 1, 6, Y[0])
    set_px(img, 2, 6, Y[4])
    set_px(img, 3, 6, Y[3])
    set_px(img, 4, 6, Y[2])
    set_px(img, 5, 6, Y[0])
    # Right upper arch join into chair backrest shoulder
    set_px(img, 9, 6, Y[0])
    hline(img, 10, 11, 6, Y[4])

    set_px(img, 1, 7, Y[0])
    set_px(img, 2, 7, Y[4])
    set_px(img, 3, 7, Y[3])
    set_px(img, 4, 7, Y[1])
    set_px(img, 5, 7, Y[0])
    set_px(img, 9, 7, Y[0])

    for y in range(8, 17):
        set_px(img, 1, y, Y[0])
        set_px(img, 2, y, Y[4] if y <= 12 else Y[3])
        set_px(img, 3, y, Y[3] if y <= 10 else (O[2] if y <= 14 else Y[1]))
        set_px(img, 4, y, Y[0])

    # Lower return curve of loop handle (y=17..21) joining lower-left lamp belly
    set_px(img, 2, 17, Y[0])
    set_px(img, 3, 17, Y[3])
    set_px(img, 4, 17, Y[2])
    set_px(img, 5, 17, Y[0])

    set_px(img, 2, 18, Y[0])
    set_px(img, 3, 18, Y[3])
    hline(img, 4, 5, 18, Y[4])
    set_px(img, 6, 18, Y[0])

    set_px(img, 3, 19, Y[0])
    set_px(img, 4, 19, Y[3])
    hline(img, 5, 6, 19, Y[4])
    hline(img, 7, 8, 19, Y[0])  # floor of open loop hole

    set_px(img, 4, 20, Y[0])
    hline(img, 5, 7, 20, Y[2])
    hline(img, 8, 9, 20, O[2])

    hline(img, 5, 9, 21, Y[0])

    # 4. Long raised spout on the right (x=32..46, y=5..24)
    spout_spans = {
        32: (12, 23),
        33: (12, 23),
        34: (12, 23),
        35: (11, 22),
        36: (11, 22),
        37: (10, 21),
        38: (9, 19),
        39: (8, 18),
        40: (7, 16),
        41: (6, 15),
        42: (5, 13),
        43: (5, 12),
        44: (5, 11),
        45: (5, 10),
        46: (6, 9),
    }
    for sx, (yt, yb) in spout_spans.items():
        if sx == 46:
            vline(img, sx, yt, yb, Y[0])
            continue
        set_px(img, sx, yt, Y[0])
        set_px(img, sx, yb, Y[0])
        span_h = yb - yt - 1
        for sy in range(yt + 1, yb):
            rel = (sy - (yt + 1)) / max(1, span_h - 1)
            # Top 3/4 deck of spout catches light; curved underside shades dark
            if rel < 0.24:
                col = Y[4] if sx < 43 else Y[5]
            elif rel < 0.45:
                col = Y[3]
            elif rel < 0.68:
                col = O[3] if sx < 39 else Y[2]
            elif rel < 0.86:
                col = O[2]
            else:
                col = Y[1]
            set_px(img, sx, sy, col)
        # Central 3/4 top flue channel depression leading up the spout neck
        if 34 <= sx <= 41:
            set_px(img, sx, yt + 1, Y[4])
            set_px(img, sx, yt + 2, Y[2])
            set_px(img, sx, yt + 3, Y[4])

    # 3/4 top-down oval wick nozzle opening at the raised tip of the spout (x=42..45, y=6..8)
    hline(img, 42, 44, 6, Y[5])
    set_px(img, 45, 6, Y[4])
    set_px(img, 42, 7, Y[0])
    set_px(img, 43, 7, INK[0])
    set_px(img, 44, 7, INK[0])
    set_px(img, 45, 7, Y[3])
    set_px(img, 42, 8, Y[4])
    set_px(img, 43, 8, Y[0])
    set_px(img, 44, 8, Y[4])
    set_px(img, 45, 8, Y[3])

    # 5. Main hammered brass lamp belly forming the low chair body (x=9..35, y=6..25)
    belly_spans = {
        6: (12, 23),
        7: (10, 29),
        8: (10, 32),
        9: (9, 33),
        10: (9, 33),
        11: (9, 34),
        12: (9, 34),
        13: (9, 35),
        14: (9, 35),
        15: (9, 35),
        16: (9, 35),
        17: (9, 35),
        18: (9, 35),
        19: (9, 34),
        20: (9, 34),
        21: (10, 34),
        22: (11, 33),
        23: (12, 32),
        24: (13, 31),
    }
    for by, (xl, xr) in belly_spans.items():
        for bx in range(xl, xr + 1):
            # Determine if pixel is on the outer silhouette boundary
            is_top_edge = (by == 6) or (by == 7 and (bx < 12 or bx > 23)) or (by == 8 and bx > 29)
            is_left_edge = (bx == xl) and not (by in (6, 7) and bx <= 11) and not (by in (19, 20) and bx <= 10)
            is_right_edge = (bx == xr) and (by < 12 or by > 23)
            if is_top_edge or is_left_edge or is_right_edge:
                set_px(img, bx, by, Y[0])
                continue

            # Base curved 3D brass shading across horizontal + vertical curvature
            nx = (bx - 9) / 26.0
            ny = (by - 6) / 19.0
            if nx < 0.30 and ny < 0.78:
                col = Y[4]
            elif nx < 0.56 and ny < 0.84:
                col = Y[3]
            elif nx < 0.76:
                col = Y[2] if ny < 0.72 else O[2]
            else:
                col = Y[1] if ny < 0.78 else O[1]
            set_px(img, bx, by, col)

    # Smooth brass join crease where spout emerges from right belly
    for cy, cx in [(13, 33), (14, 34), (15, 34), (16, 34), (17, 34), (18, 34), (19, 33), (20, 33), (21, 32)]:
        set_px(img, cx, cy, O[2] if cy < 18 else Y[1])

    # Rolled upper backrest brass rim highlights
    hline(img, 12, 22, 7, Y[5])
    hline(img, 23, 28, 8, Y[4])
    hline(img, 11, 22, 8, Y[4])
    set_px(img, 10, 9, Y[5])
    set_px(img, 10, 10, Y[5])

    # Hand-hammered brass dimple facets across the rounded front belly & spout neck
    dimples = [
        (12, 20, Y[3], Y[5]),
        (15, 21, Y[3], Y[5]),
        (18, 21, Y[2], Y[4]),
        (21, 21, O[3], Y[4]),
        (24, 21, O[2], Y[3]),
        (27, 21, Y[1], Y[3]),
        (30, 20, O[1], Y[2]),
        (14, 23, Y[2], Y[4]),
        (17, 23, O[3], Y[4]),
        (20, 23, O[2], Y[3]),
        (23, 23, Y[2], Y[3]),
        (26, 23, Y[1], Y[2]),
        (29, 23, O[1], Y[2]),
        (35, 18, O[2], Y[3]),
        (37, 16, O[2], Y[3]),
        (35, 20, Y[1], Y[2]),
    ]
    for dx, dy, pit_col, glint_col in dimples:
        set_px(img, dx, dy, pit_col)
        set_px(img, dx + 1, dy + 1, glint_col)

    # 6. Open belly cavity & plump tufted turquoise seat cushion (x=12..31, y=9..19)
    seat_spans = {
        9: (13, 27),
        10: (12, 29),
        11: (12, 30),
        12: (12, 31),
        13: (12, 31),
        14: (12, 31),
        15: (12, 31),
        16: (12, 30),
        17: (13, 29),
        18: (15, 28),
    }
    for sy, (sxl, sxr) in seat_spans.items():
        for sx in range(sxl, sxr + 1):
            # Recessed dark turquoise tuck crevice against inner brass rim
            if sy == 9 or sx == sxl or sx == sxr:
                set_px(img, sx, sy, TL[0] if (sy == 9 or sx == sxr) else TL[1])
                continue
            if sy == 18:
                set_px(img, sx, sy, TL[1] if sx > 22 else TL[2])
                continue

            # Plump 3/4 cushion dome shading (top-left lit)
            if sy <= 11 and sx <= 22:
                col = TL[5] if (sy == 10 and 14 <= sx <= 20) else TL[4]
            elif sy <= 15 and sx <= 23:
                col = TL[4]
            elif sy <= 15 and sx <= 28:
                col = TL[3]
            elif sy == 16:
                # Front cushion bolster piping seam
                col = TL[2] if sx > 20 else TL[3]
            elif sy == 17:
                # Front bolster roll catching top-left light before dipping into brass lip
                col = TL[4] if sx <= 21 else TL[2]
            else:
                col = TL[2]
            set_px(img, sx, sy, col)

    # Two upholstered chair button tufts on the turquoise seat top
    for tx, ty, hi in [(18, 13, TL[5]), (25, 13, TL[4])]:
        set_px(img, tx, ty, TL[1])
        set_px(img, tx - 1, ty, TL[2])
        set_px(img, tx, ty - 1, TL[2])
        set_px(img, tx + 1, ty, hi)
        set_px(img, tx, ty + 1, hi)
        set_px(img, tx + 1, ty + 1, hi)

    # Rolled front brass rim lip cradling the turquoise seat (y=18..20)
    set_px(img, 12, 17, Y[5])
    set_px(img, 13, 18, Y[5])
    set_px(img, 14, 18, Y[5])
    hline(img, 15, 21, 19, Y[5])
    hline(img, 22, 26, 19, Y[4])
    hline(img, 27, 29, 19, Y[3])
    set_px(img, 30, 18, Y[3])
    set_px(img, 31, 17, Y[2])
    # Crisp shadow crease right beneath the rolled front brass lip
    hline(img, 15, 22, 20, O[3])
    hline(img, 23, 29, 20, O[2])

    return img


def draw_sundial():
    """fa-camel-pack-sundial: 32x32 px.
    An open octagonal brass travel case lies flat on the sand, its upright lid
    shading a thick triangular sundial fin on the lower half.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    Y = PAL["yellow"]
    O = PAL["orange"]
    ST = PAL["straw"]
    CR = PAL["cream"]
    P = PAL["pavement"]

    # 1. Opaque contact shadow under the flat octagonal case (shifted slightly down-right)
    shadow_rows = {
        23: (28, 29, P[1]),
        24: (27, 29, P[1]),
        25: (4, 29, P[1]),
        26: (4, 29, P[0]),
        27: (6, 28, P[0]),
        28: (8, 26, P[0]),
        29: (9, 24, P[0]),
        30: (10, 23, P[1]),
    }
    for sy, (sx0, sx1, scol) in shadow_rows.items():
        hline(img, sx0, sx1, sy, scol)
    set_px(img, 29, 26, P[1])
    set_px(img, 28, 27, P[1])
    set_px(img, 26, 28, P[1])
    set_px(img, 24, 29, P[1])

    # 2. Upper half: Upright octagonal brass lid (x=4..27, y=1..14)
    # Viewed from 3/4 above so its 2px top edge thickness is visible at y=2..4
    lid_spans = {
        1: (10, 21),
        2: (9, 22),
        3: (7, 24),
        4: (6, 25),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (9, 22),
    }
    for ly, (lxl, lxr) in lid_spans.items():
        for lx in range(lxl, lxr + 1):
            if ly == 1 or lx == lxl or lx == lxr:
                set_px(img, lx, ly, Y[0])
            elif ly == 2:
                # Top 3/4 rim thickness of upright lid catching top-left sun
                set_px(img, lx, ly, Y[5] if lx <= 16 else Y[4])
            elif ly == 3 and (lx <= 9 or lx >= 22):
                set_px(img, lx, ly, Y[5] if lx <= 9 else Y[3])
            elif ly == 4 and (lx <= 7 or lx >= 24):
                set_px(img, lx, ly, Y[4] if lx <= 7 else Y[3])
            else:
                # Inner brass frame bezel of the upright lid
                set_px(img, lx, ly, Y[3] if lx <= 14 else Y[2])

    # Inner front bezel step line separating top thickness from front-facing inner lid
    hline(img, 10, 21, 3, Y[1])

    # Recessed octagonal interior panel inside the upright lid (x=7..24, y=4..12)
    lid_inner = {
        4: (10, 21),
        5: (9, 22),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (8, 23),
        12: (10, 21),
    }
    for iy, (ixl, ixr) in lid_inner.items():
        for ix in range(ixl, ixr + 1):
            if iy == 4 or (iy == 5 and (ix == 9 or ix == 22)) or ix == ixl:
                # Recessed overhang shadow at top/left inside lid
                set_px(img, ix, iy, ST[0])
            elif ix == ixr or iy == 12:
                # Bottom/right inner bezel catchlight
                set_px(img, ix, iy, Y[3])
            else:
                set_px(img, ix, iy, ST[1] if (ix + iy) < 25 else Y[1])

    # Subtle engraved desert sun-arc motif inside the lid plate
    hline(img, 14, 17, 9, Y[2])
    hline(img, 15, 16, 8, Y[3])
    set_px(img, 13, 7, Y[2])
    set_px(img, 15, 6, Y[2])
    set_px(img, 16, 6, Y[2])
    set_px(img, 18, 7, Y[2])

    # Small top clasp tab at top center of lid
    hline(img, 15, 16, 1, Y[0])
    set_px(img, 15, 2, Y[5])
    set_px(img, 16, 2, Y[4])
    hline(img, 15, 16, 3, Y[2])

    # 3. Lower half: Flat octagonal brass case (x=3..28, y=14..29)
    # First draw the 3px-tall 3D front vertical wall along the 3 front octagonal facets
    front_rim_y = {
        3: 22,
        4: 23,
        5: 23,
        6: 24,
        7: 24,
        8: 25,
        23: 25,
        24: 24,
        25: 24,
        26: 23,
        27: 23,
        28: 22,
    }
    for fx in range(9, 23):
        front_rim_y[fx] = 26

    for fx in range(3, 29):
        ry = front_rim_y[fx]
        if fx in (3, 28):
            vline(img, fx, ry + 1, ry + 3, Y[0])
            continue
        # Bottom brass outline of case wall
        set_px(img, fx, ry + 3, Y[0])
        for wy in (ry + 1, ry + 2):
            if fx <= 8:
                # Left-front angled octagonal facet (catches top-left light)
                col = Y[4] if fx <= 6 else Y[3]
            elif fx == 9:
                # Crisp corner ridge between left-front and center-front facets
                col = Y[4]
            elif fx <= 21:
                # Center-front horizontal facet
                col = Y[3] if fx <= 14 else Y[2]
            elif fx == 22:
                # Corner ridge into right-front facet
                col = Y[1]
            else:
                # Right-front angled octagonal facet (in shadow)
                col = Y[1] if wy == ry + 1 else O[1]
            set_px(img, fx, wy, col)

    # Matching front brass clasp catch on center-front wall (x=15..16, y=27..28)
    set_px(img, 15, 27, Y[4])
    set_px(img, 16, 27, Y[1])
    set_px(img, 15, 28, Y[1])
    set_px(img, 16, 28, Y[0])

    # Top plane of the flat lower octagonal brass case (y=14..26, x=3..28)
    base_top_spans = {
        14: (9, 22),
        15: (7, 24),
        16: (5, 26),
        17: (4, 27),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (4, 27),
        24: (6, 25),
        25: (8, 23),
        26: (9, 22),
    }

    def in_lid_shadow(px, py):
        # Upright lid at y<=14 blocks top-left sun, casting shadow down-right across upper base
        return py <= (17 + (px - 6) // 6)

    for ty, (txl, txr) in base_top_spans.items():
        for tx in range(txl, txr + 1):
            if ty == 14 or tx == txl or tx == txr:
                set_px(img, tx, ty, Y[0])
                continue
            shaded = in_lid_shadow(tx, ty)
            if ty == front_rim_y.get(tx, -1):
                # Front-most rim bevel separating top plane from front vertical wall
                col = Y[5] if tx <= 14 else (Y[4] if tx <= 22 else Y[3])
            elif shaded:
                col = Y[2] if tx <= 16 else Y[1]
            else:
                col = Y[4] if tx <= 15 else Y[3]
            set_px(img, tx, ty, col)

    # Two brass hinges joining lid and lower case along y=13..15
    for hx in (10, 19):
        fill_rect(img, hx, 13, hx + 2, 15, Y[0])
        set_px(img, hx, 14, Y[4])
        set_px(img, hx + 1, 14, Y[3])
        set_px(img, hx + 2, 14, Y[1])

    # 4. Recessed octagonal sundial dial plate (x=6..25, y=16..24)
    dial_spans = {
        16: (8, 23),
        17: (7, 24),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (10, 21),
    }
    for dy, (dxl, dxr) in dial_spans.items():
        for dx in range(dxl, dxr + 1):
            shaded = in_lid_shadow(dx, dy)
            # 1px sunken inner rim shadow along back/left edge
            if dy == 16 or dx == dxl:
                set_px(img, dx, dy, CR[1] if shaded else CR[3])
                continue
            if shaded:
                set_px(img, dx, dy, CR[2] if dx <= 17 else CR[1])
            elif dy == (18 + (dx - 6) // 6):
                # Soft penumbra edge of the upright lid's shadow
                set_px(img, dx, dy, CR[3])
            else:
                # Sunlit cream/ivory engraved sundial plate
                set_px(img, dx, dy, CR[6] if (dx <= 14 and dy >= 20) else CR[5])

    # Engraved sundial hour tick marks around the lower octagonal dial perimeter
    hour_ticks = [
        (7, 19),
        (7, 21),
        (9, 23),
        (12, 24),
        (15, 24),
        (18, 24),
        (21, 23),
        (24, 21),
        (24, 19),
    ]
    for htx, hty in hour_ticks:
        set_px(img, htx, hty, CR[0])

    # 5. Thick triangular sundial fin (gnomon) on the lower half, shaded at top by the lid
    # Plus the gnomon's own sharp time-reading shadow cast right across the sunlit dial
    hline(img, 18, 22, 20, CR[1])
    hline(img, 18, 23, 21, CR[0])
    hline(img, 19, 21, 22, CR[1])

    # Thick 3D brass triangular fin:
    # Left vertical spine at x=11..12 (y=11..17), front toe at x=18..19 (y=22..23),
    # showing both the triangular left-front side face and a 2px thick sloping top bevel.
    # Upper part (y<=16) is shaded by the upright lid; lower nose (y>=17) catches bright sun.
    vline(img, 11, 12, 16, Y[0])

    # Column x=12
    set_px(img, 12, 11, Y[0])
    vline(img, 12, 12, 15, Y[1])  # shaded by upright lid
    set_px(img, 12, 16, Y[2])
    set_px(img, 12, 17, Y[0])

    # Column x=13
    set_px(img, 13, 11, Y[0])
    vline(img, 13, 12, 13, Y[2])  # thick top bevel (shaded by lid)
    vline(img, 13, 14, 15, Y[1])  # side face (shaded by lid)
    set_px(img, 13, 16, Y[2])
    set_px(img, 13, 17, Y[3])
    set_px(img, 13, 18, Y[0])

    # Column x=14
    vline(img, 14, 12, 13, Y[0])
    vline(img, 14, 14, 15, Y[2])  # thick top bevel (shaded by lid)
    set_px(img, 14, 16, Y[2])
    vline(img, 14, 17, 18, Y[3])  # side face emerging into sun
    set_px(img, 14, 19, Y[0])

    # Column x=15
    vline(img, 15, 14, 15, Y[0])
    set_px(img, 15, 16, Y[3])     # top bevel penumbra
    set_px(img, 15, 17, Y[4])     # top bevel sunlit
    vline(img, 15, 18, 19, Y[3])  # side face sunlit
    set_px(img, 15, 20, Y[0])

    # Column x=16
    vline(img, 16, 16, 17, Y[0])
    set_px(img, 16, 18, Y[5])     # bright sunlit top bevel glint
    set_px(img, 16, 19, Y[4])
    set_px(img, 16, 20, Y[3])     # side face sunlit
    set_px(img, 16, 21, Y[0])

    # Column x=17
    vline(img, 17, 18, 19, Y[0])
    set_px(img, 17, 20, Y[5])     # sunlit top bevel glint
    set_px(img, 17, 21, Y[4])
    set_px(img, 17, 22, Y[0])

    # Column x=18
    vline(img, 18, 20, 21, Y[0])
    set_px(img, 18, 22, Y[4])     # sunlit front nose of thick fin
    set_px(img, 18, 23, Y[0])

    # Column x=19 (front toe outline)
    vline(img, 19, 22, 23, Y[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dune-rammed-earth-cooler", (32, 48), draw_cooler()),
        ("fa-desert-oil-lamp-seat", (48, 32), draw_lamp_seat()),
        ("fa-camel-pack-sundial", (32, 32), draw_sundial()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()