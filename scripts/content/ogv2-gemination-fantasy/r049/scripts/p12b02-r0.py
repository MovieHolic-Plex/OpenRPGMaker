import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_row(px, y, x_start, colors):
    for i, col in enumerate(colors):
        if col is not None:
            px[x_start + i, y] = col


def fill_span(px, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        px[x, y] = color


def draw_winter_parka_stand():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    px = img.load()

    W = PAL["wood"]
    S = PAL["steel"]
    B = PAL["blue"]
    N = PAL["navy"]
    C = PAL["cream"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    # -------------------------------------------------------------------------
    # 1. Soft opaque contact shadow on floor (y = 44..46)
    # -------------------------------------------------------------------------
    fill_span(px, 44, 10, 12, A[1])
    fill_span(px, 44, 19, 21, A[1])

    px[4, 45] = P[1]
    fill_span(px, 45, 10, 11, A[1])
    fill_span(px, 45, 12, 19, A[0])
    fill_span(px, 45, 20, 21, A[1])
    px[27, 45] = P[1]

    px[5, 46] = P[1]
    fill_span(px, 46, 6, 9, A[0])
    fill_span(px, 46, 10, 12, A[1])
    fill_span(px, 46, 13, 18, P[1])
    fill_span(px, 46, 19, 21, A[1])
    fill_span(px, 46, 22, 25, A[0])
    px[26, 46] = P[1]

    # -------------------------------------------------------------------------
    # 2. Wooden coat stand base below hem (y = 38..45) in 3/4 perspective
    # -------------------------------------------------------------------------
    # Foreshortened back stabilizer spurs
    fill_span(px, 39, 9, 12, W[0])
    put_row(px, 40, 8, [W[0], W[4], W[4], W[3], W[3], W[3]])
    fill_span(px, 41, 8, 9, W[0])

    fill_span(px, 39, 19, 22, W[0])
    put_row(px, 40, 18, [W[2], W[2], W[3], W[3], W[2], W[0]])
    fill_span(px, 41, 22, 23, W[0])

    # Central vertical wooden column & turned base hub (x = 13..18)
    put_row(px, 38, 14, [W[0], W[2], W[1], W[0]])  # hem cast shadow
    put_row(px, 39, 14, [W[0], W[5], W[4], W[0]])
    put_row(px, 40, 14, [W[0], W[5], W[4], W[0]])
    put_row(px, 41, 13, [W[0], W[6], W[5], W[4], W[3], W[0]])
    put_row(px, 42, 13, [W[5], W[5], W[4], W[3], W[2], W[2]])
    put_row(px, 43, 13, [W[3], W[4], W[3], W[2], W[2], W[1]])
    fill_span(px, 44, 13, 18, W[0])

    # Broad splayed front/side wooden stand legs & feet
    fill_span(px, 41, 10, 12, W[0])
    put_row(px, 42, 7, [W[0], W[0], W[0], W[6], W[5], W[5]])
    put_row(px, 43, 5, [W[0], W[0], W[6], W[6], W[5], W[4], W[3], W[3]])
    put_row(px, 44, 5, [W[0], W[5], W[4], W[3], W[2], W[0], W[0], W[0]])
    fill_span(px, 45, 5, 9, W[0])

    fill_span(px, 41, 19, 21, W[0])
    put_row(px, 42, 19, [W[4], W[4], W[3], W[0], W[0], W[0]])
    put_row(px, 43, 19, [W[3], W[2], W[2], W[5], W[4], W[3], W[0], W[0]])
    put_row(px, 44, 19, [W[0], W[0], W[0], W[3], W[3], W[2], W[1], W[0]])
    fill_span(px, 45, 22, 26, W[0])

    # -------------------------------------------------------------------------
    # 3. Wooden coat stand upper pole, turned finial & steel coat hooks (y=1..12)
    # -------------------------------------------------------------------------
    # Turned wooden finial knob (3/4 top disc visible at y=2)
    fill_span(px, 1, 14, 17, W[0])
    put_row(px, 2, 13, [W[0], W[6], W[6], W[5], W[4], W[0]])
    put_row(px, 3, 13, [W[0], W[5], W[4], W[3], W[2], W[0]])
    put_row(px, 4, 14, [W[0], W[3], W[2], W[0]])

    # Upper hook collar hub & vertical pole
    put_row(px, 5, 13, [W[0], W[6], W[5], W[4], W[3], W[0]])
    put_row(px, 6, 13, [W[0], W[5], W[4], W[3], W[2], W[0]])
    put_row(px, 7, 13, [W[2], W[5], W[4], W[3], W[2], W[1]])
    put_row(px, 8, 13, [W[0], W[4], W[3], W[2], W[2], W[0]])
    for y in range(9, 13):
        put_row(px, y, 14, [W[0], W[3], W[2], W[0]])

    # Left empty curved steel J-hook (x = 7..12, y = 4..8)
    fill_span(px, 4, 8, 9, S[0])
    put_row(px, 5, 7, [S[0], S[6], S[4], S[0]])
    put_row(px, 6, 7, [S[0], S[5], S[3], S[0], S[0], S[0]])
    put_row(px, 7, 8, [S[0], S[5], S[5], S[4], S[3]])
    fill_span(px, 8, 9, 12, S[0])

    # Right empty curved steel J-hook (x = 19..24, y = 4..8)
    fill_span(px, 4, 22, 23, S[0])
    put_row(px, 5, 21, [S[0], S[5], S[4], S[0]])
    put_row(px, 6, 19, [S[0], S[0], S[0], S[4], S[3], S[0]])
    put_row(px, 7, 19, [S[3], S[4], S[4], S[3], S[0]])
    fill_span(px, 8, 19, 22, S[0])

    # Front steel hook holding the parka's collar hanging loop (y = 6..12)
    fill_span(px, 6, 15, 16, S[0])
    put_row(px, 7, 14, [S[0], S[6], S[5], S[0]])
    put_row(px, 8, 13, [B[0], B[5], S[5], S[3], B[4], B[0]])
    put_row(px, 9, 13, [B[0], B[5], S[1], S[0], B[4], B[0]])
    for y in range(10, 13):
        # Wooden stand pole (W[3], W[2]) remains visible inside the loop opening
        put_row(px, y, 13, [B[0], B[5], W[3], W[2], B[4], B[0]])

    # -------------------------------------------------------------------------
    # 4. Hood folded down flat behind collar & upper shoulders (NO face opening)
    # -------------------------------------------------------------------------
    # Left side folded cream fur trim & folded blue hood shell behind shoulder
    fill_span(px, 11, 10, 12, C[0])
    put_row(px, 12, 8, [C[0], C[0], C[6], C[5], C[4]])
    put_row(px, 13, 6, [C[0], C[0], C[6], C[6], C[5], C[4], C[3]])
    put_row(px, 14, 6, [C[0], C[5], C[6], C[4], C[5], C[3]])
    put_row(px, 15, 5, [B[0], C[0], C[3], C[4], C[3], C[2]])
    put_row(px, 16, 5, [B[0], B[4], B[4], B[3], B[2]])
    put_row(px, 17, 5, [B[0], B[3], B[2], B[1]])

    # Right side folded cream fur trim & folded blue hood shell behind shoulder
    fill_span(px, 11, 19, 21, C[0])
    put_row(px, 12, 19, [C[4], C[4], C[3], C[0], C[0]])
    put_row(px, 13, 19, [C[4], C[4], C[5], C[3], C[2], C[0], C[0]])
    put_row(px, 14, 20, [C[3], C[4], C[3], C[2], C[2], C[0]])
    put_row(px, 15, 21, [C[2], C[3], C[2], C[1], C[0], B[0]])
    put_row(px, 16, 22, [B[2], B[3], B[2], B[2], B[0]])
    put_row(px, 17, 23, [B[1], B[2], B[1], B[0]])

    # -------------------------------------------------------------------------
    # 5. Blue padded winter parka: closed collar, 3/4 top shoulders, sleeves & body
    # -------------------------------------------------------------------------
    # Closed zipped stand-collar (y = 13..16, solid top plane, zero face opening)
    put_row(px, 13, 11, [B[0], B[0], B[1], B[5], B[0], B[0], B[4], B[1], B[0], B[0]])
    put_row(px, 14, 11, [B[0], B[5], B[5], B[5], S[6], B[4], B[2], B[4], B[3], B[0]])
    put_row(px, 15, 11, [B[0], B[4], B[4], B[3], B[4], B[3], B[1], B[3], B[2], B[0]])
    put_row(px, 16, 10, [B[0], B[3], B[2], B[1], B[1], B[4], B[3], B[1], B[1], B[1], B[2], B[0]])

    # 3/4 top-facing rounded shoulder yoke & upper sleeve caps (y = 17..20)
    put_row(
        px, 17, 8,
        [B[0], B[5], B[5], B[5], B[5], B[4], B[4], B[5], B[4], B[1], B[4], B[4], B[4], B[3], B[3], B[0]]
    )
    put_row(
        px, 18, 6,
        [B[0], B[5], B[4], B[2], B[5], B[5], B[4], B[4], B[4], B[4], B[3], B[1], B[4], B[4], B[3], B[3], B[2], B[3], B[2], B[0]]
    )
    put_row(
        px, 19, 5,
        [B[0], B[5], B[4], B[2], B[4], B[4], B[4], B[4], B[3], B[3], S[6], B[3], B[1], B[3], B[3], B[3], B[2], B[2], B[1], B[3], B[2], B[0]]
    )
    put_row(
        px, 20, 4,
        [B[0], B[5], B[4], B[3], B[1], B[2], B[1], B[1], B[1], B[1], B[1], B[4], B[3], B[1], B[1], B[1], B[1], B[1], B[1], B[1], B[3], B[2], B[2], B[0]]
    )

    # Left quilted padded sleeve & navy ribbed storm cuff (y = 21..32)
    put_row(px, 21, 4, [B[0], B[4], B[3], B[2], B[1]])
    put_row(px, 22, 3, [B[0], B[3], B[2], B[1], B[1]])
    put_row(px, 23, 3, [B[0], B[5], B[4], B[3], B[1]])
    put_row(px, 24, 3, [B[0], B[4], B[4], B[3], B[0]])
    put_row(px, 25, 3, [B[0], B[4], B[3], B[2], B[0]])
    put_row(px, 26, 2, [B[0], B[3], B[2], B[1], B[0]])
    put_row(px, 27, 2, [B[0], B[5], B[4], B[3], B[0]])
    put_row(px, 28, 2, [B[0], B[4], B[3], B[2], B[0]])
    put_row(px, 29, 2, [B[0], B[3], B[2], B[1], B[0]])
    put_row(px, 30, 2, [N[0], N[3], N[2], N[1], N[0]])
    put_row(px, 31, 2, [N[0], N[3], N[2], N[1], N[0]])
    fill_span(px, 32, 2, 6, N[0])

    # Right quilted padded sleeve & navy ribbed storm cuff (y = 21..32)
    put_row(px, 21, 23, [B[1], B[3], B[2], B[1], B[0]])
    put_row(px, 22, 24, [B[1], B[1], B[2], B[1], B[0]])
    put_row(px, 23, 24, [B[1], B[3], B[2], B[1], B[0]])
    put_row(px, 24, 24, [B[0], B[3], B[2], B[1], B[0]])
    put_row(px, 25, 24, [B[0], B[2], B[2], B[1], B[0]])
    put_row(px, 26, 25, [B[0], B[1], B[2], B[1], B[0]])
    put_row(px, 27, 25, [B[0], B[3], B[2], B[1], B[0]])
    put_row(px, 28, 25, [B[0], B[2], B[2], B[1], B[0]])
    put_row(px, 29, 25, [B[0], B[2], B[1], B[1], B[0]])
    put_row(px, 30, 25, [N[0], N[2], N[2], N[1], N[0]])
    put_row(px, 31, 25, [N[0], N[2], N[1], N[1], N[0]])
    fill_span(px, 32, 25, 29, N[0])

    # Torso front: horizontal quilted down baffles, storm-flap placket, snaps & pockets
    # Torso outer vertical seams/outlines at x=8 and x=23 for y=22..35 (x=9..22 interior)
    put_row(px, 21, 9, [B[4], B[5], B[5], B[4], B[4], B[4], B[4], B[3], B[1], B[3], B[4], B[3], B[3], B[2]])
    put_row(px, 22, 8, [B[0], B[4], B[4], B[4], B[3], B[3], B[3], B[4], B[3], B[1], B[3], B[3], B[3], B[2], B[2], B[0]])
    put_row(px, 23, 8, [B[0], B[4], B[3], B[3], B[3], B[3], B[3], B[4], B[3], B[1], B[3], B[3], B[2], B[2], B[1], B[0]])
    put_row(px, 24, 8, [B[0], B[3], B[3], B[2], B[2], B[2], B[2], S[5], B[3], B[1], B[2], B[2], B[2], B[1], B[1], B[0]])
    put_row(px, 25, 8, [B[0], B[2], B[1], B[1], B[1], B[1], B[1], B[4], B[3], B[1], B[1], B[1], B[1], B[1], B[1], B[0]])

    # Lower chest & symmetric front flap pockets (y = 26..33)
    put_row(px, 26, 8, [B[0], B[4], B[5], B[4], B[4], B[4], B[3], B[4], B[3], B[1], B[3], B[3], B[3], B[2], B[2], B[0]])
    put_row(px, 27, 8, [B[0], B[4], B[4], B[3], B[3], B[3], B[3], B[4], B[3], B[1], B[3], B[3], B[2], B[2], B[1], B[0]])
    put_row(px, 28, 8, [B[0], B[5], B[5], B[4], B[4], B[3], B[2], B[4], B[3], B[1], B[4], B[4], B[3], B[3], B[2], B[0]])
    put_row(px, 29, 8, [B[0], B[4], B[4], B[3], B[3], B[2], B[2], B[4], B[3], B[1], B[3], B[3], B[2], B[2], B[1], B[0]])
    put_row(px, 30, 8, [B[0], B[1], B[1], B[1], B[1], B[1], B[2], S[5], B[3], B[1], B[1], B[1], B[1], B[1], B[1], B[0]])
    put_row(px, 31, 8, [B[0], B[4], B[3], B[3], B[3], B[1], B[3], B[4], B[3], B[1], B[1], B[3], B[2], B[2], B[1], B[0]])
    put_row(px, 32, 8, [B[0], B[3], B[3], B[3], B[2], B[1], B[2], B[4], B[3], B[1], B[1], B[2], B[2], B[2], B[1], B[0]])
    put_row(px, 33, 8, [B[0], B[1], B[1], B[1], B[1], B[1], B[1], B[3], B[2], B[1], B[1], B[1], B[1], B[1], B[1], B[0]])

    # Padded bottom hem baffle (y = 34..37)
    put_row(px, 34, 8, [B[0], B[4], B[4], B[3], B[3], B[3], B[2], B[4], B[3], B[1], B[2], B[3], B[2], B[2], B[1], B[0]])
    put_row(px, 35, 8, [B[0], B[3], B[3], B[2], B[2], B[2], B[2], S[5], B[2], B[1], B[2], B[2], B[1], B[1], B[1], B[0]])
    put_row(px, 36, 8, [B[0], B[0], B[2], B[2], B[1], B[1], B[1], B[2], B[1], B[1], B[1], B[1], B[1], B[1], B[0], B[0]])
    fill_span(px, 37, 10, 21, B[0])

    return img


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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-winter-parka-stand"
    img = draw_winter_parka_stand()
    validate_sprite(img, (32, 48))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()