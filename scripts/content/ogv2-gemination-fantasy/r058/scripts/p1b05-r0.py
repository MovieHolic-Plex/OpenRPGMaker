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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_iris_corner_basin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Shorthands
    SH0, SH1 = PAL["pavement"][0], PAL["pavement"][1]

    # Violet petal ramp (rich purple-violet to pale iris lavender)
    V0 = PAL["ink"][0]       # #1a1226 outline
    V1 = PAL["ink"][1]       # #2b203f deep shadow
    V2 = PAL["ink"][2]       # #3d2f52 dark purple
    V3 = PAL["navy"][3]      # #3a468c royal iris violet
    V4 = PAL["navy"][4]      # #5a68a8 bright iris violet
    V5 = PAL["navy"][5]      # #8690c4 pale iris violet
    V6 = PAL["white"][2]     # #b4b0be lavender highlight

    # Sculpted moonstone washbasin & folded front lip
    B0 = PAL["concrete"][0]  # #3a3452 outline
    B1 = PAL["concrete"][1]  # #544c68 deep shadow
    B2 = PAL["concrete"][2]  # #706a80 dark stone
    B3 = PAL["concrete"][3]  # #908a94 mid stone
    B4 = PAL["concrete"][4]  # #b0aaa6 light stone
    B5 = PAL["concrete"][5]  # #cdc8ba bright stone
    B6 = PAL["concrete"][6]  # #e6e2d0 highlight

    # Silver water surface
    W0 = PAL["steel"][2]     # #484a58 inner basin shadow above water
    W1 = PAL["steel"][4]     # #848a92 shaded silver water
    W2 = PAL["coolwhite"][3] # #c4cad6 mid silver water
    W3 = PAL["coolwhite"][4] # #dde2e8 bright silver water
    W4 = PAL["coolwhite"][5] # #eef2f2 silver sheen
    W5 = PAL["white"][6]     # #fcfaf4 specular ripple

    # Root feet
    R0 = PAL["wood"][0]      # #1e1420 outline
    R1 = PAL["wood"][2]      # #4a2e2c deep root shadow
    R2 = PAL["wood"][3]      # #633f2e dark root
    R3 = PAL["wood"][4]      # #7e5536 mid root
    R4 = PAL["wood"][5]      # #9b6f44 lit root
    R5 = PAL["wood"][6]      # #b88c5c root highlight

    # 1. Contact shadow under the three root feet & basin
    hline(img, 5, 26, 28, SH1)
    hline(img, 4, 27, 29, SH1)
    hline(img, 6, 10, 30, SH1)
    hline(img, 21, 25, 30, SH1)
    hline(img, 5, 10, 29, SH0)
    hline(img, 13, 18, 28, SH0)
    hline(img, 21, 26, 29, SH0)

    # 2. Inner violet cradle backing (prevents pinholes where petals meet basin)
    for y in range(9, 17):
        hline(img, 8, 23, y, V1)

    # 3. Center-back upright iris petal (x=11..20, y=1..13)
    center_petal = {
        1:  (15, 16, [V0, V0]),
        2:  (14, 17, [V0, V6, V5, V0]),
        3:  (13, 18, [V0, V6, V5, V4, V3, V0]),
        4:  (12, 19, [V0, V6, V5, V5, V4, V3, V2, V0]),
        5:  (11, 20, [V0, V5, V5, V4, V6, V4, V3, V2, V1, V0]),
        6:  (11, 20, [V0, V5, V4, V4, V6, V3, V3, V2, V1, V0]),
        7:  (11, 20, [V0, V4, V4, V3, V5, V3, V2, V2, V1, V0]),
        8:  (11, 20, [V0, V4, V3, V3, V5, V2, V2, V1, V1, V0]),
        9:  (12, 19, [V0, V3, V3, V4, V2, V2, V1, V0]),
        10: (12, 19, [V0, V3, V2, V2, V2, V1, V1, V0]),
    }
    for y, (x1, x2, cols) in center_petal.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 4. Left upright iris petal (cradles left side of triangular basin, x=2..11, y=4..19)
    left_petal = {
        4:  (4, 6,  [V0, V0, V0]),
        5:  (3, 8,  [V0, V6, V6, V5, V4, V0]),
        6:  (2, 9,  [V0, V6, V5, V5, V4, V4, V3, V0]),
        7:  (2, 10, [V0, V6, V5, V4, V6, V4, V3, V2, V0]),
        8:  (2, 10, [V0, V5, V5, V4, V6, V3, V3, V2, V0]),
        9:  (2, 10, [V0, V5, V4, V4, V5, V3, V2, V1, V0]),
        10: (2, 10, [V0, V5, V4, V3, V5, V3, V2, V1, V0]),
        11: (2, 9,  [V0, V4, V4, V3, V4, V2, V1, V0]),
        12: (2, 9,  [V0, V4, V3, V3, V3, V2, V1, V0]),
        13: (2, 8,  [V0, V4, V3, V3, V2, V1, V0]),
        14: (3, 8,  [V0, V4, V3, V2, V1, V0]),
        15: (3, 7,  [V0, V3, V2, V1, V0]),
        16: (3, 7,  [V0, V3, V2, V1, V0]),
        17: (4, 6,  [V0, V2, V0]),
        18: (4, 5,  [V0, V0]),
    }
    for y, (x1, x2, cols) in left_petal.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 5. Right upright iris petal (cradles right side, shaded darker on outer right)
    right_petal = {
        4:  (25, 27, [V0, V0, V0]),
        5:  (23, 28, [V0, V5, V5, V4, V3, V0]),
        6:  (22, 29, [V0, V5, V5, V4, V4, V3, V2, V0]),
        7:  (21, 29, [V0, V5, V4, V4, V5, V3, V2, V1, V0]),
        8:  (21, 29, [V0, V4, V4, V3, V5, V3, V2, V1, V0]),
        9:  (21, 29, [V0, V4, V3, V3, V4, V2, V2, V1, V0]),
        10: (21, 29, [V0, V3, V3, V3, V4, V2, V1, V1, V0]),
        11: (22, 29, [V0, V3, V3, V3, V2, V2, V1, V0]),
        12: (22, 29, [V0, V3, V3, V2, V2, V1, V1, V0]),
        13: (23, 29, [V0, V3, V2, V2, V1, V1, V0]),
        14: (23, 28, [V0, V2, V2, V1, V1, V0]),
        15: (24, 28, [V0, V2, V2, V1, V0]),
        16: (24, 28, [V0, V2, V1, V1, V0]),
        17: (25, 27, [V0, V1, V0]),
        18: (26, 27, [V0, V0]),
    }
    for y, (x1, x2, cols) in right_petal.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 6. Three wooden root feet under the basin (y=20..29)
    # Center-back root support visible under the lip
    for y, (x1, cols) in {
        23: (13, [R0, R1, R2, R2, R1, R0]),
        24: (13, [R0, R2, R2, R1, R1, R0]),
        25: (14, [R0, R2, R1, R0]),
        26: (14, [R0, R3, R2, R0]),
        27: (13, [R0, R2, R2, R1, R1, R0]),
        28: (13, [R0, R0, R0, R0, R0, R0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Front-left gnarled root foot (x=4..11, y=21..29)
    for y, (x1, cols) in {
        21: (7, [R0, R3, R2, R1, R0]),
        22: (6, [R0, R4, R3, R2, R1, R0]),
        23: (6, [R0, R5, R4, R3, R2, R0]),
        24: (5, [R0, R5, R4, R3, R2, R3, R0]),
        25: (5, [R0, R4, R3, R2, R0, R2, R1, R0]),
        26: (4, [R0, R5, R4, R2, R0, R0, R2, R0]),
        27: (4, [R0, R4, R3, R2, R1, R0]),
        28: (4, [R0, R3, R2, R1, R0]),
        29: (4, [R0, R0, R0, R0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Front-right gnarled root foot (x=20..27, y=21..29)
    for y, (x1, cols) in {
        21: (20, [R0, R2, R2, R1, R0]),
        22: (20, [R0, R2, R3, R2, R1, R0]),
        23: (20, [R0, R2, R4, R3, R2, R0]),
        24: (20, [R0, R2, R3, R4, R3, R2, R0]),
        25: (19, [R0, R2, R1, R0, R3, R3, R2, R0]),
        26: (19, [R0, R1, R0, R0, R2, R3, R2, R1, R0]),
        27: (22, [R0, R2, R3, R2, R1, R0]),
        28: (23, [R0, R2, R2, R1, R0]),
        29: (24, [R0, R0, R0, R0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 7. Shallow triangular washbasin top plane & silver water surface (y=9..18)
    basin_top = {
        9:  (14, [B0, B0, B0, B0]),
        10: (12, [B0, B6, B6, B5, B5, B4, B4, B0]),
        11: (10, [B0, B6, B6, B5, W0, W0, W0, W0, B4, B4, B3, B0]),
        12: (9,  [B0, B6, B5, W0, W1, W2, W3, W2, W1, W0, B4, B3, B3, B0]),
        13: (8,  [B0, B6, B5, W0, W2, W3, W4, W3, W2, W2, W1, B4, B3, B0]),
        14: (7,  [B0, B6, B5, W0, W2, W4, W5, W5, W4, W3, W2, W1, B4, B3, B0]),
        15: (6,  [B0, B5, B5, W1, W3, W3, W4, W3, W3, W3, W2, W2, W1, B3, B3, B0]),
        16: (5,  [B0, B5, B5, W1, W3, W5, W5, W4, W3, W4, W5, W3, W2, W1, B3, B3, B0]),
        17: (5,  [B0, B6, B5, W2, W3, W4, W3, W3, W4, W4, W3, W3, W2, W2, B4, B3, B0]),
        # Front rim closes on left/right corners while center channels into the folded front lip
        18: (5,  [B0, B5, B5, B6, B6, B6, W4, W5, W5, W4, W4, W3, B5, B5, B4, B4, B3, B0]),
    }
    for y, (x1, cols) in basin_top.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 8. Basin shallow front cheeks flanking the folded front lip (y=19..22)
    basin_bowl = {
        19: (5,  [B0, B4, B4, B5] + [B3] * 14 + [B3, B2, B2, B0]),
        20: (6,  [B0, B3, B4] + [B2] * 14 + [B2, B1, B0]),
        21: (7,  [B0, B2] + [B1] * 14 + [B1, B0]),
        22: (8,  [B0] * 16),
    }
    for y, (x1, cols) in basin_bowl.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 9. Sculpted folded front lip (rolls forward & hangs down over front center, x=9..22, y=18..24)
    # Rolled upper shoulder corners of the fold at y=18
    px(img, 9, 18, B6)
    px(img, 10, 18, B6)
    px(img, 21, 18, B5)
    px(img, 22, 18, B4)

    folded_lip = {
        19: (9,  [B0, B6, B6, B6, B6, B5, B5, B5, B6, B5, B5, B4, B3, B0]),
        20: (9,  [B0, B6, B5, B5, B5, B4, B3, B4, B5, B4, B4, B3, B2, B0]),
        21: (9,  [B0, B5, B5, B4, B4, B3, B2, B3, B4, B3, B3, B2, B1, B0]),
        22: (10, [B0, B4, B4, B3, B3, B2, B2, B3, B3, B2, B1, B0]),
        23: (11, [B0, B3, B3, B2, B2, B1, B2, B2, B1, B0]),
        24: (12, [B0, B0, B0, B0, B0, B0, B0, B0]),
    }
    for y, (x1, cols) in folded_lip.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    return img


def draw_silver_maple_marimba():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Shorthands
    SH0, SH1 = PAL["pavement"][0], PAL["pavement"][1]

    # Silver branch supports
    S0 = PAL["steel"][0]      # #1c1c2c dark silver outline
    S1 = PAL["steel"][1]      # #30303f deep silver shadow
    S2 = PAL["steel"][2]      # #484a58 dark silver
    S3 = PAL["steel"][3]      # #646874 mid-dark silver
    S4 = PAL["steel"][4]      # #848a92 mid silver
    S5 = PAL["steel"][5]      # #a8aeb0 bright silver
    S6 = PAL["coolwhite"][4]  # #dde2e8 silver highlight
    S7 = PAL["coolwhite"][5]  # #eef2f2 specular glint

    # Golden maple wood bars
    G0 = PAL["yellow"][0]     # #4a3020 dark maple outline
    G1 = PAL["yellow"][1]     # #7a5420 front/right shadow edge
    G2 = PAL["yellow"][2]     # #aa8024 warm amber bevel
    GG = PAL["rooftile"][5]   # #e0a04c warm maple wood grain
    G3 = PAL["yellow"][3]     # #d4ac38 rich golden maple body
    G4 = PAL["yellow"][4]     # #ecd060 sunlit golden maple
    G5 = PAL["yellow"][5]     # #f8eca0 bright top-left highlight

    # 1. Soft contact shadows under the left & right branch legs and beneath the frame
    # Left branch foot pad
    hline(img, 2, 7, 28, SH1)
    hline(img, 1, 8, 29, SH1)
    hline(img, 2, 6, 29, SH0)
    # Right branch foot pad
    hline(img, 40, 45, 23, SH1)
    hline(img, 40, 46, 24, SH1)
    hline(img, 41, 45, 24, SH0)
    # Soft grounded shadow under the suspended marimba bars
    for x in range(8, 41):
        sy = 28 - (x - 8) * 5 // 32
        px(img, x, sy, SH1)
        px(img, x, sy + 1, SH1)
        if 9 <= x <= 38:
            px(img, x, sy, SH0)

    # 2. Low silver branch frame legs & side connecting boughs (left & right ends)
    # Back-left foot & side branch connecting back rail (y=8) to front-left leg (y=20)
    for y, (x1, cols) in {
        10: (2, [S0, S4, S2, S0]),
        11: (2, [S0, S5, S3, S0]),
        12: (2, [S0, S4, S2, S0]),
        13: (1, [S0, S4, S3, S2, S0]),
        14: (1, [S0, S0, S5, S3, S0]),
        15: (2, [S0, S5, S3, S0]),
        16: (2, [S0, S4, S2, S0]),
        17: (2, [S0, S5, S3, S0]),
        18: (2, [S0, S5, S4, S0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Back-right foot & side branch connecting back rail (y=10) to front-right leg (y=15)
    for y, (x1, cols) in {
        12: (43, [S0, S4, S2, S0]),
        13: (43, [S0, S5, S3, S0]),
        14: (43, [S0, S4, S2, S0]),
        15: (43, [S0, S4, S3, S2, S0]),
        16: (44, [S0, S2, S0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 3. Back silver branch support rail (runs x=1..46, gently angling y=7..9 -> y=9..11)
    for x in range(1, 47):
        yc = 8 + (x - 2) * 2 // 43
        if x == 1:
            px(img, 1, 6, S0)
            px(img, 1, 7, S6)
            px(img, 1, 8, S0)
        elif x == 2:
            px(img, 2, 6, S0)
            px(img, 2, 7, S7)
            px(img, 2, 8, S5)
            px(img, 2, 9, S0)
        elif x == 46:
            px(img, 46, 9, S0)
            px(img, 46, 10, S5)
            px(img, 46, 11, S0)
        else:
            px(img, x, yc - 1, S0)
            px(img, x, yc, S6 if x < 26 else S5)
            px(img, x, yc + 1, S4 if x < 26 else S3)
            px(img, x, yc + 2, S0)

    # 4. Front silver branch support rail (set back behind the overhanging bar fronts!)
    # Slopes smoothly from y=19 at x=2 up to y=14 at x=45, leaving the open front below it
    front_rail_y = {}
    for x in range(1, 47):
        yc = round(19.0 - (x - 2) * 5.0 / 43.0)
        front_rail_y[x] = yc
        if x == 1:
            px(img, 1, 18, S0)
            px(img, 1, 19, S6)
            px(img, 1, 20, S0)
        elif x == 46:
            px(img, 46, 13, S0)
            px(img, 46, 14, S5)
            px(img, 46, 15, S0)
        else:
            px(img, x, yc - 1, S0)
            px(img, x, yc, S7 if x < 16 else S6)
            px(img, x, yc + 1, S5 if x < 28 else S4)
            px(img, x, yc + 2, S2)
            px(img, x, yc + 3, S0)

    # Small natural silver branch knot/spur under the open front rail between bars 3 & 4
    px(img, 27, 19, S3)
    px(img, 28, 19, S0)
    px(img, 27, 20, S0)

    # Front-left arched silver branch leg (drops from x=2..4, y=20 down to root paw at y=28)
    for y, (x1, cols) in {
        20: (2, [S0, S6, S5, S0]),
        21: (2, [S0, S6, S4, S0]),
        22: (2, [S0, S5, S4, S0]),
        23: (2, [S0, S5, S3, S0]),
        24: (2, [S0, S5, S3, S0]),
        25: (2, [S0, S5, S4, S2, S0]),
        26: (2, [S0, S6, S4, S3, S0]),
        27: (1, [S0, S5, S4, S3, S2, S0]),
        28: (1, [S0, S0, S0, S0, S0, S0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Front-right arched silver branch leg (drops from x=43..45, y=15 down to root paw at y=23)
    for y, (x1, cols) in {
        16: (43, [S0, S5, S3, S0]),
        17: (43, [S0, S5, S3, S0]),
        18: (43, [S0, S4, S3, S0]),
        19: (42, [S0, S5, S4, S2, S0]),
        20: (42, [S0, S5, S3, S2, S0]),
        21: (41, [S0, S5, S4, S3, S2, S0]),
        22: (41, [S0, S4, S3, S2, S1, S0]),
        23: (41, [S0, S0, S0, S0, S0, S0]),
    }.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Cast 1px contact shadow from bars onto the silver rails in each 2px gap
    for gx in (11, 19, 27, 35):
        byc = 8 + (gx - 2) * 2 // 43
        px(img, gx, byc, S3)
        px(img, gx, byc + 1, S1)
        fyc = front_rail_y[gx]
        px(img, gx, fyc, S4)
        px(img, gx, fyc + 1, S2)
        px(img, gx, fyc + 2, S1)

    # 5. Five broad golden maple bars descending in length from left to right
    # Each bar is 6px wide with smooth 2->4->6 rounded back end and 6->4->2 overhanging rounded front end
    bars = [
        (5,  3, 25),  # Bar 1: longest (y=3..27, overhangs front rail at y=19 by 8px)
        (13, 4, 23),  # Bar 2: (y=4..25, overhangs front rail at y=18 by 7px)
        (21, 5, 21),  # Bar 3: (y=5..23, overhangs front rail at y=17 by 6px)
        (29, 6, 19),  # Bar 4: (y=6..21, overhangs front rail at y=16 by 5px)
        (37, 7, 17),  # Bar 5: shortest (y=7..19, overhangs front rail at y=15 by 4px)
    ]

    for idx, (x0, top_y, bot_y) in enumerate(bars):
        # Back rounded end (2 -> 4 -> 6)
        px(img, x0 + 2, top_y, G0)
        px(img, x0 + 3, top_y, G0)

        for i, col in enumerate([G0, G5, G4, G0]):
            px(img, x0 + 1 + i, top_y + 1, col)

        for i, col in enumerate([G0, G5, G5, G4, G3, G0]):
            px(img, x0 + i, top_y + 2, col)

        # Straight broad golden maple top plane
        for y in range(top_y + 3, bot_y - 1):
            rel = y - top_y
            left_hi = G5 if rel < 7 else G4
            # Subtle diagonal warm maple wood grain
            c2 = GG if (rel + idx * 2) % 5 == 0 else G4
            c3 = GG if (rel + idx * 2) % 5 == 1 else G3
            c4 = G2 if rel > (bot_y - top_y) // 2 else G3
            row = [G0, left_hi, c2, c3, c4, G0]
            for i, col in enumerate(row):
                px(img, x0 + i, y, col)

        # Subtle silver nodal mounting pins aligned with the back & front silver branch supports
        back_pin_y = 8 + (x0 + 2 - 2) * 2 // 43
        front_pin_y = front_rail_y[x0 + 2]
        px(img, x0 + 2, back_pin_y, S6)
        px(img, x0 + 3, back_pin_y, S3)
        px(img, x0 + 2, front_pin_y, S6)
        px(img, x0 + 3, front_pin_y, S3)

        # Overhanging rounded front end: curved top bevel + 2px vertical wood thickness
        # y = bot_y - 1: rounded front bevel of top plane
        for i, col in enumerate([G0, G3, G5, G4, G2, G0]):
            px(img, x0 + i, bot_y - 1, col)

        # y = bot_y: upper row of thick rounded front face
        for i, col in enumerate([G0, G2, G3, G2, G1, G0]):
            px(img, x0 + i, bot_y, col)

        # y = bot_y + 1: lower rounded front face (width 4)
        for i, col in enumerate([G0, G2, G1, G0]):
            px(img, x0 + 1 + i, bot_y + 1, col)

        # y = bot_y + 2: bottom rounded tip outline (width 2)
        px(img, x0 + 2, bot_y + 2, G0)
        px(img, x0 + 3, bot_y + 2, G0)

    return img


def draw_leaf_pleated_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Shorthands
    SH0, SH1 = PAL["pavement"][0], PAL["pavement"][1]

    # Botanical green hamper & four pointed leaf tips
    F0 = PAL["foliage"][0]  # #0e2024 deepest green outline & deep fold grooves
    F1 = PAL["foliage"][1]  # #163428 dark shadow green
    F2 = PAL["foliage"][2]  # #204c2c mid-dark leaf green
    F3 = PAL["foliage"][3]  # #2f6a36 rich leaf green
    F4 = PAL["foliage"][4]  # #4b8c3c lit leaf green
    F5 = PAL["foliage"][5]  # #73b83e bright sunlit ridge
    F6 = PAL["foliage"][6]  # #a4d468 crisp leaf highlight

    # Cream linen inside the open mouth
    C0 = PAL["cream"][0]    # #5e4f5c deep linen tuck
    C1 = PAL["cream"][1]    # #857466 dark linen shadow
    C2 = PAL["cream"][2]    # #ab9a78 mid-dark fold crease
    C3 = PAL["cream"][3]    # #cdbd92 warm cream mid
    C4 = PAL["cream"][4]    # #e4d6a8 soft cream
    C5 = PAL["cream"][5]    # #f2e8c4 bright linen puff
    C6 = PAL["cream"][6]    # #faf3dc top linen highlight

    # 1. Grounded contact shadow (y=28..30)
    hline(img, 7, 24, 28, SH1)
    hline(img, 6, 25, 29, SH1)
    hline(img, 8, 23, 30, SH1)
    hline(img, 8, 23, 29, SH0)

    # 2. Back two pointed leaf tips & inner mouth cavity (y=1..11)
    # Dark inner leaf cavity backing so no pinholes exist around the cream linen
    for y in range(6, 13):
        hline(img, 7, 24, y, F1)

    # Back-left pointed leaf tip (tip at (7, 1))
    back_left_leaf = {
        1: (7, [F0]),
        2: (6, [F0, F6, F0]),
        3: (6, [F0, F6, F5, F4, F0]),
        4: (6, [F0, F5, F5, F4, F3, F3, F0]),
        5: (6, [F0, F5, F4, F4, F3, F2, F2, F1, F0, F0]),
        6: (6, [F0, F4, F3, F2, F2, F1, F1, F1, F1, F1]),
        7: (6, [F0, F4, F2, F1]),
        8: (6, [F0, F3, F1]),
    }
    for y, (x1, cols) in back_left_leaf.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Back-right pointed leaf tip (tip at (24, 1))
    back_right_leaf = {
        1: (24, [F0]),
        2: (23, [F0, F5, F0]),
        3: (21, [F0, F5, F4, F3, F0]),
        4: (19, [F0, F4, F4, F3, F3, F2, F0]),
        5: (16, [F0, F0, F3, F3, F2, F2, F2, F1, F1, F0]),
        6: (16, [F1, F1, F1, F1, F2, F2, F1, F1, F2, F0]),
        7: (22, [F1, F1, F2, F0]),
        8: (23, [F1, F2, F0]),
    }
    for y, (x1, cols) in back_right_leaf.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 3. Folded cream linen mounded inside the open mouth (x=8..23, y=5..12)
    linen_rows = {
        5:  (10, [C1, C5, C6, C5, C3, C1, C1, C4, C5, C4, C2, C1]),
        6:  (9,  [C1, C5, C6, C6, C5, C4, C2, C4, C5, C5, C4, C3, C2, C1]),
        7:  (8,  [C1, C4, C6, C6, C5, C4, C2, C3, C5, C5, C4, C4, C3, C2, C1, C0]),
        8:  (8,  [C1, C3, C5, C5, C4, C2, C3, C5, C6, C5, C4, C3, C2, C2, C1, C0]),
        9:  (8,  [C0, C2, C4, C4, C2, C1, C4, C5, C5, C4, C3, C2, C2, C1, C1, C0]),
        10: (9,  [C1, C2, C3, C2, C3, C4, C5, C4, C4, C3, C2, C1, C1]),
        11: (11, [C1, C2, C3, C4, C4, C3, C3, C2, C1]),
        12: (14, [C1, C3, C2, C1]),
    }
    for y, (x1, cols) in linen_rows.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # 4. Tall pleated green front body with deep vertical folds (y=12..29, x=7..24)
    # Four prominent vertical leaf pleats separated by three deep shadow creases (x=11, x=15..16, x=20)
    for y in range(12, 23):
        vein = (y in (16, 20))
        row = [
            F0,                          # x=7  left outline
            F6 if y < 18 else F5,        # x=8  pleat 1 lit slope
            F4 if not vein else F3,      # x=9  pleat 1 crest
            F2,                          # x=10 pleat 1 inner slope
            F0,                          # x=11 DEEP FOLD 1
            F6 if y < 20 else F5,        # x=12 pleat 2 bright sunlit edge
            F5 if not vein else F4,      # x=13 pleat 2 broad lit face
            F3 if not vein else F2,      # x=14 pleat 2 right slope
            F0,                          # x=15 DEEP CENTER FOLD 2 (core)
            F1,                          # x=16 DEEP CENTER FOLD 2 (right wall)
            F5 if y < 17 else F4,        # x=17 pleat 3 grazed left slope
            F3 if not vein else F2,      # x=18 pleat 3 crest
            F2 if not vein else F1,      # x=19 pleat 3 right slope
            F0,                          # x=20 DEEP FOLD 3
            F4 if y < 17 else F3,        # x=21 pleat 4 grazed edge
            F2,                          # x=22 pleat 4 shaded crest
            F1,                          # x=23 pleat 4 cylinder shadow
            F0,                          # x=24 right outline
        ]
        for i, col in enumerate(row):
            # Keep top-center V-notch at y=12 open to show the cream linen tuck
            if y == 12 and 14 <= 7 + i <= 17:
                continue
            px(img, 7 + i, y, col)

    # Lower tapered body (y=23..27, x=8..23) preserving all deep vertical folds
    for y in range(23, 28):
        vein = (y == 24)
        row = [
            F0,                          # x=8  left outline
            F4,                          # x=9  pleat 1
            F2,                          # x=10 pleat 1 inner
            F0,                          # x=11 DEEP FOLD 1
            F5,                          # x=12 pleat 2 lit
            F4 if not vein else F3,      # x=13 pleat 2 mid
            F2,                          # x=14 pleat 2 inner
            F0,                          # x=15 DEEP CENTER FOLD 2
            F1,                          # x=16 DEEP CENTER FOLD 2
            F4,                          # x=17 pleat 3 lit
            F3 if not vein else F2,      # x=18 pleat 3 mid
            F1,                          # x=19 pleat 3 inner
            F0,                          # x=20 DEEP FOLD 3
            F3,                          # x=21 pleat 4 edge
            F1,                          # x=22 pleat 4 shadow
            F0,                          # x=23 right outline
        ]
        for i, col in enumerate(row):
            px(img, 8 + i, y, col)

    # Scalloped 3D pleated bottom hem (y=28..29)
    for i, col in enumerate([F0, F0, F0]):
        px(img, 8 + i, 28, col)          # Pleat 1 toe closes
    for i, col in enumerate([F0, F3, F2, F0]):
        px(img, 11 + i, 28, col)         # Pleat 2 curves forward
    hline(img, 12, 14, 29, F0)
    px(img, 15, 28, F0)                  # Center crease tucked up
    px(img, 16, 28, F0)
    for i, col in enumerate([F0, F2, F1, F0]):
        px(img, 16 + i, 28, col)         # Pleat 3 curves forward
    hline(img, 17, 19, 29, F0)
    for i, col in enumerate([F0, F0, F0]):
        px(img, 21 + i, 28, col)         # Pleat 4 toe closes

    # 5. Front two flared pointed leaf tips sweeping outward around the open mouth
    # Front-left pointed leaf tip (flares from center V-cleft (15, 12) out-left to sharp tip (2, 7))
    front_left_leaf = {
        7:  (2, [F0, F6, F0]),
        8:  (3, [F0, F6, F6, F5, F0]),
        9:  (4, [F0, F5, F6, F6, F5, F4, F0]),
        10: (5, [F0, F4, F5, F6, F5, F4, F4, F0]),
        11: (6, [F0, F3, F4, F5, F5, F4, F4, F3, F0]),
        12: (7, [F0, F2, F3, F4, F4, F4, F3, F2, F0]),
    }
    for y, (x1, cols) in front_left_leaf.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Front-right pointed leaf tip (flares from center V-cleft (16, 12) out-right to sharp tip (29, 7))
    front_right_leaf = {
        7:  (27, [F0, F5, F0]),
        8:  (24, [F0, F5, F4, F4, F0]),
        9:  (21, [F0, F4, F5, F5, F4, F3, F0]),
        10: (19, [F0, F4, F4, F4, F3, F3, F2, F0]),
        11: (17, [F0, F3, F4, F3, F3, F2, F2, F1, F0]),
        12: (16, [F0, F2, F3, F3, F2, F2, F1, F1, F0]),
    }
    for y, (x1, cols) in front_right_leaf.items():
        for i, col in enumerate(cols):
            px(img, x1 + i, y, col)

    # Crisp collar shadow under the two flared front leaves onto the upper pleats
    for x, col in [(8, F1), (9, F1), (10, F0), (11, F0), (12, F2), (13, F0), (14, F0), (15, F0),
                   (16, F0), (17, F0), (18, F0), (19, F1), (20, F0), (21, F0), (22, F1), (23, F0)]:
        px(img, x, 13, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-iris-corner-basin", (32, 32), draw_iris_corner_basin()),
        ("fa-elven-silver-maple-marimba", (48, 32), draw_silver_maple_marimba()),
        ("fa-elven-leaf-pleated-hamper", (32, 32), draw_leaf_pleated_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()