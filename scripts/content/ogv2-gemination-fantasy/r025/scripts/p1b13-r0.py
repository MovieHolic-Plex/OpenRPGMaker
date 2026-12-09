import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def stamp_grid(img, x0, y0, rows, legend):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in legend:
                px(img, x0 + dx, y0 + dy, legend[ch])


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


def draw_shut_the_box_game():
    """48x16 px: Open oak game box, green felt bed, hinged ivory tiles (some upright, others flat with red diamonds)."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    W = PAL["wood"]
    G = PAL["green"]
    C = PAL["cream"]
    R = PAL["red"]
    Y = PAL["yellow"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # Opaque soft contact shadow beneath & to the right of the oak box
    hline(img, 3, 45, 15, INK[0])
    px(img, 2, 15, PAV[0])
    px(img, 46, 15, PAV[0])
    vline(img, 46, 3, 14, INK[0])
    px(img, 46, 2, PAV[0])

    # Back oak rim (y = 1..2, x = 2..44)
    hline(img, 2, 44, 1, W[0])
    hline(img, 2, 24, 2, W[6])
    hline(img, 25, 38, 2, W[5])
    hline(img, 39, 44, 2, W[4])
    # Subtle wood grain flecks on back oak rim
    for gx in (8, 17, 29, 37):
        px(img, gx, 2, W[4])

    # Left oak side wall (x = 1..3, y = 2..13)
    vline(img, 1, 2, 13, W[0])
    vline(img, 2, 2, 10, W[6])
    vline(img, 3, 3, 10, W[3])
    px(img, 2, 6, W[5])
    px(img, 2, 9, W[5])

    # Right oak side wall (x = 43..45, y = 2..13)
    vline(img, 43, 3, 10, W[5])
    vline(img, 44, 2, 10, W[3])
    vline(img, 45, 2, 13, W[0])
    px(img, 44, 5, W[2])
    px(img, 44, 8, W[2])

    # Green felt interior bed (x = 4..42, y = 3..10)
    rect(img, 4, 3, 42, 10, G[3])
    # Felt top-left lighting gradient and inner oak wall cast shadows
    rect(img, 5, 6, 26, 9, G[4])
    hline(img, 4, 42, 3, G[1])
    hline(img, 4, 42, 4, G[2])
    vline(img, 4, 3, 10, G[1])   # cast shadow from left oak wall
    vline(img, 42, 3, 10, G[2])  # slight shading near right wall
    hline(img, 5, 41, 10, G[2])  # crease shading behind front oak wall
    # Subtle felt texture dots
    for fx, fy, fc in [(7, 8, G[3]), (10, 9, G[3]), (20, 8, G[3]), (31, 7, G[2]), (39, 8, G[2]), (38, 6, G[3])]:
        px(img, fx, fy, fc)

    # Front oak wall: top plane at y=11, vertical front face at y=12..13, bottom outline at y=14
    hline(img, 2, 25, 11, W[6])
    hline(img, 26, 44, 11, W[5])
    px(img, 2, 11, W[6])
    px(img, 44, 11, W[4])
    for gx in (11, 22, 34):
        px(img, gx, 11, W[4])

    # Front vertical face of oak box (y = 12..13)
    hline(img, 2, 28, 12, W[4])
    hline(img, 29, 44, 12, W[3])
    hline(img, 2, 24, 13, W[3])
    hline(img, 25, 44, 13, W[2])
    # Woodgrain streaks on front oak face
    for gx in (6, 7, 15, 16, 17, 26, 27, 35, 36):
        px(img, gx, 12, W[3] if gx < 28 else W[2])
    for gx in (9, 10, 20, 21, 31, 32, 40):
        px(img, gx, 13, W[2] if gx < 25 else W[1])
    # Brass corner inlays & center clasp detail on oak box
    for bx in (2, 3):
        px(img, bx, 12, Y[4])
        px(img, bx, 13, Y[2])
    for bx in (43, 44):
        px(img, bx, 12, Y[3])
        px(img, bx, 13, Y[1])
    px(img, 23, 12, Y[4])
    px(img, 24, 12, Y[3])

    # Bottom oak outline (y = 14)
    hline(img, 2, 44, 14, W[0])

    # Brass hinge rod running across x = 5..41 at y = 3
    hline(img, 5, 41, 3, Y[2])

    # 6 hinged ivory tiles across x = 5..41 (each 5px wide face with 1px outlines at 5,11,17,23,29,35,41)
    # States: True = tipped flat (shows bold red diamond), False = upright
    tile_states = [False, True, False, True, True, False]

    for idx, is_flat in enumerate(tile_states):
        xL = 5 + idx * 6      # left outline column
        xf = xL + 1           # 5px ivory face: xf .. xf+4
        xR = xf + 5           # right outline column

        if not is_flat:
            # Upright ivory tile rising above back oak rim (y = 0..4)
            hline(img, xf, xf + 4, 0, C[0])
            vline(img, xL, 1, 4, C[0])
            vline(img, xR, 1, 4, C[0])
            # Top thickness catching top-left light
            px(img, xf, 1, C[6])
            px(img, xf + 1, 1, C[6])
            px(img, xf + 2, 1, C[6])
            px(img, xf + 3, 1, C[5])
            px(img, xf + 4, 1, C[5])
            # Upright front face (y = 2..3) with subtle tally mark
            hline(img, xf, xf + 2, 2, C[5])
            hline(img, xf + 3, xf + 4, 2, C[4])
            hline(img, xf, xf + 2, 3, C[4])
            hline(img, xf + 3, xf + 4, 3, C[3])
            px(img, xf + 2, 2, C[2])
            px(img, xf + 2, 3, C[1])
            # Hinge base & shadow on felt (y = 4..5)
            hline(img, xf, xf + 4, 4, C[2])
            px(img, xf, 4, Y[4])
            px(img, xf + 4, 4, Y[3])
            hline(img, xf, xf + 4, 5, G[1])
        else:
            # Tipped-flat ivory tile lying forward on felt bed (y = 3..8)
            vline(img, xL, 3, 8, C[0])
            vline(img, xR, 3, 8, C[0])
            hline(img, xf, xf + 4, 8, C[0])
            # Ivory body (5x5 face at y = 3..7) shaded top-left to bottom-right
            for dy, cols in enumerate([
                [C[6], C[6], C[5], C[5], C[4]],
                [C[6], C[5], C[5], C[5], C[4]],
                [C[5], C[5], C[5], C[4], C[4]],
                [C[5], C[5], C[4], C[4], C[3]],
                [C[4], C[4], C[3], C[3], C[2]],
            ]):
                for dx, col in enumerate(cols):
                    px(img, xf + dx, 3 + dy, col)
            # Brass hinge glints at top corners of tipped tile
            px(img, xL, 3, Y[3])
            px(img, xR, 3, Y[2])
            # Bold 3x3 red diamond centered at (xf + 2, y = 5)
            px(img, xf + 2, 4, R[3])          # top diamond tip
            px(img, xf + 1, 5, R[3])          # left diamond tip
            px(img, xf + 2, 5, R[2])          # bold crimson center
            px(img, xf + 3, 5, R[1])          # shaded right diamond tip
            px(img, xf + 2, 6, R[1])          # bottom diamond tip
            # Cast shadow of tipped tile onto green felt at y = 9
            hline(img, xL, xR, 9, G[1])

    return img


def draw_spilled_pretzel_sack():
    """32x32 px: Tipped flour sack with rolled cuff spilling three thick brown pretzels; largest upright showing 3 openings."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    C = PAL["cream"]
    W = PAL["white"]
    FW = PAL["floorwood"]
    BR = PAL["brick"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Opaque soft contact shadows on ground plane
    sack_shadow_spans = [
        (16, 4, 15),
        (17, 3, 18),
        (18, 4, 20),
        (19, 6, 21),
    ]
    for y, x1, x2 in sack_shadow_spans:
        hline(img, x1, x2, y, PAV[0])
    hline(img, 5, 16, 17, INK[0])
    hline(img, 6, 17, 18, INK[0])

    # Contact shadows under the spilled pretzels
    hline(img, 2, 13, 28, PAV[0])
    hline(img, 3, 11, 29, INK[0])
    px(img, 2, 29, PAV[0])
    px(img, 12, 29, PAV[0])

    hline(img, 14, 26, 22, INK[0])
    hline(img, 18, 29, 29, PAV[0])
    hline(img, 19, 27, 30, INK[0])
    px(img, 18, 30, PAV[0])
    px(img, 28, 30, PAV[0])

    # 2. Tipped flour sack body (upper-left to center, tilted toward front-right)
    sack_spans = {
        2: (6, 8),
        3: (5, 13),
        4: (4, 16),
        5: (4, 18),
        6: (3, 19),
        7: (3, 19),
        8: (2, 19),
        9: (1, 19),
        10: (1, 19),
        11: (2, 18),
        12: (3, 18),
        13: (3, 17),
        14: (4, 16),
        15: (5, 15),
        16: (7, 13),
    }
    # Fill sack interior with 3/4 top-left volume shading
    for y, (x1, x2) in sack_spans.items():
        for x in range(x1, x2 + 1):
            # Distance from top-left lit ridge
            shade_val = (y - 3) * 0.48 + (x - 6) * 0.12
            if shade_val < 1.5:
                col = C[6]
            elif shade_val < 3.0:
                col = C[5]
            elif shade_val < 4.4:
                col = C[4]
            elif shade_val < 5.6:
                col = C[3]
            else:
                col = C[2]
            if y >= 14:
                col = C[1] if y >= 15 else C[2]
            px(img, x, y, col)

    # Vintage red grain-sack mill stripes curving across the sack body
    for y, sx in [(4, 9), (5, 9), (6, 8), (7, 8), (8, 7), (9, 7), (10, 7), (11, 7), (12, 8), (13, 8)]:
        stripe_col = BR[5] if y <= 7 else (BR[4] if y <= 10 else BR[3])
        px(img, sx, y, stripe_col)
        px(img, sx + 2, y, stripe_col)

    # Soft cloth tension folds radiating from tied back corners
    for fx, fy, fc in [
        (6, 4, C[4]), (7, 5, C[4]), (8, 5, C[4]),
        (3, 9, C[3]), (4, 10, C[3]), (5, 10, C[3]), (6, 11, C[2]),
        (11, 8, C[4]), (12, 9, C[3]), (13, 10, C[3]),
    ]:
        px(img, fx, fy, fc)

    # Outline sack body in darkest ramp shade C[0]
    for y, (x1, x2) in sack_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                y not in sack_spans
                or x == x1
                or x == x2
                or (y - 1 not in sack_spans or x < sack_spans[y - 1][0] or x > sack_spans[y - 1][1])
                or (y + 1 not in sack_spans or x < sack_spans[y + 1][0] or x > sack_spans[y + 1][1])
            )
            if is_edge:
                px(img, x, y, C[0])

    # 3. Rolled cloth cuff & open flour-filled mouth at front-right of sack (x = 10..21, y = 6..18)
    cuff_outer = {
        6: (15, 19),
        7: (13, 20),
        8: (12, 21),
        9: (11, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (10, 21),
        14: (10, 20),
        15: (10, 20),
        16: (11, 19),
        17: (12, 18),
        18: (13, 17),
    }
    for y, (x1, x2) in cuff_outer.items():
        for x in range(x1, x2 + 1):
            # Thick rolled collar shading
            if y <= 9:
                col = C[6] if x <= 17 else C[5]
            elif x <= x1 + 2:
                col = C[5] if y <= 13 else C[4]
            elif y >= 16:
                col = C[2]
            else:
                # Open mouth interior: bright rolled cloth & flour spill so upright pretzel openings pop
                col = C[4] if y <= 12 else W[5]
            px(img, x, y, col)

    # Cuff outer & inner crease outlines
    for y, (x1, x2) in cuff_outer.items():
        px(img, x1, y, C[0])
        px(img, x2, y, C[0])
    hline(img, 15, 19, 6, C[0])
    hline(img, 13, 14, 7, C[0])
    hline(img, 13, 17, 18, C[0])
    # Inner mouth shadow pocket at upper-inside of cuff (above Pretzel #1's holes)
    for mx, my, mc in [
        (14, 9, C[2]), (15, 9, C[1]), (16, 9, C[2]), (17, 9, C[2]),
        (13, 10, C[2]), (14, 10, C[1]), (15, 10, C[2]),
        (13, 11, C[3]), (14, 11, C[2]),
    ]:
        px(img, mx, my, mc)

    # White flour drift spilling from the cuff mouth onto the ground (x = 9..22, y = 14..21)
    flour_spans = {
        14: (14, 19),
        15: (13, 20),
        16: (12, 20),
        17: (11, 21),
        18: (10, 21),
        19: (9, 20),
        20: (8, 18),
    }
    for y, (x1, x2) in flour_spans.items():
        for x in range(x1, x2 + 1):
            if y <= 16 and x <= 18:
                px(img, x, y, W[6])
            elif y <= 18 and x <= 19:
                px(img, x, y, W[5])
            else:
                px(img, x, y, W[4])
        px(img, x1, y, W[2])
        px(img, x2, y, W[2])
    hline(img, 8, 18, 20, W[1])
    # Extra scattered flour crumbs
    px(img, 6, 20, W[4])
    px(img, 16, 21, W[4])
    px(img, 23, 21, W[3])

    pretzel_legend = {
        "0": FW[0],
        "1": FW[1],
        "2": FW[2],
        "3": FW[3],
        "4": FW[4],
        "5": FW[5],
        "S": W[6],
    }

    # 4. Pretzel #1 (LARGEST, 17x13 px): resting upright against the rolled cuff so all 3 openings show clearly
    # Placed at (12, 9):
    # - Top-left opening (x=16..18, y=12..13) frames the bright cuff/flour
    # - Top-right opening (x=22..24, y=12..13) opens cleanly past the cuff edge
    # - Lower-center opening (x=18..22, y=15..17) frames the spilled flour & shadow
    pretzel_upright = [
        "..00000...00000..",
        ".0455S40.0454320.",
        "04532003032003320",
        "0430...030...0320",
        "0430...020...0310",
        "03430003420003210",
        ".0234543034S3210.",
        "..002340.032100..",
        "..0320.....0210..",
        "..0210.....0210..",
        "..0032000003200..",
        "...03454S43210...",
        "....000000000....",
    ]
    stamp_grid(img, 12, 9, pretzel_upright, pretzel_legend)

    # 5. Pretzel #2 (13x8 px): spilled flat on ground front-left in foreshortened 3/4 view
    pretzel_flat_left = [
        ".0000...0000.",
        "045S40.045320",
        "040..030..020",
        "0340034300310",
        ".02340.03S20.",
        ".00345433200.",
        "..012211110..",
        "...0000000...",
    ]
    stamp_grid(img, 1, 21, pretzel_flat_left, pretzel_legend)

    # 6. Pretzel #3 (13x8 px): spilled flat on ground front-right, rotated opposite for natural variety
    pretzel_flat_right = [
        "...0000000...",
        "..0455S4320..",
        ".04300.00320.",
        "0434034203S10",
        "040..030..020",
        "034530.034210",
        ".01210.01110.",
        "..000...000..",
    ]
    stamp_grid(img, 17, 22, pretzel_flat_right, pretzel_legend)

    return img


def draw_embers_foot_warmer():
    """32x16 px: Low oval copper foot warmer on two oak skids, domed slotted top, broad bail folded against front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CU = PAL["aka"]
    W = PAL["wood"]
    ST = PAL["steel"]
    OR = PAL["orange"]
    RD = PAL["red"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Opaque contact shadows under the two oak skids & raised center copper belly
    hline(img, 6, 9, 15, INK[0])
    px(img, 5, 15, PAV[0])
    px(img, 10, 15, PAV[0])

    hline(img, 23, 26, 15, INK[0])
    px(img, 22, 15, PAV[0])
    px(img, 27, 15, PAV[0])

    # Recessed shadow beneath the raised center copper body (y = 14, between the two skids)
    hline(img, 10, 21, 14, INK[0])
    vline(img, 29, 8, 12, PAV[0])

    # 2. Back/side runners of the two front-to-back oak skids peeking under outer curves
    # Left skid outer runner
    vline(img, 3, 10, 11, W[0])
    px(img, 4, 10, W[5])
    px(img, 4, 11, W[4])
    px(img, 4, 12, W[0])
    # Right skid outer runner
    vline(img, 28, 10, 11, W[0])
    px(img, 27, 10, W[3])
    px(img, 27, 11, W[2])
    px(img, 27, 12, W[0])

    # 3. Low oval copper body & domed lid (x = 3..28, y = 0..13)
    oval_spans = {
        0: (11, 20),
        1: (7, 24),
        2: (5, 26),
        3: (4, 27),
        4: (3, 28),
        5: (3, 28),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (4, 27),
        11: (5, 26),
        12: (7, 24),
        13: (10, 21),
    }

    # Fill domed lid (y = 1..6) and front oval copper wall (y = 7..12)
    for y in range(1, 13):
        x1, x2 = oval_spans[y]
        for x in range(x1 + 1, x2):
            if y <= 6:
                # Domed top plane lit from top-left
                dx = (x - 12.0) / 11.0
                dy = (y - 2.2) / 4.5
                d = math.sqrt(dx * dx + dy * dy)
                if d < 0.35:
                    col = CU[7]
                elif d < 0.70:
                    col = CU[6]
                elif d < 1.05:
                    col = CU[5]
                elif d < 1.35:
                    col = CU[4]
                else:
                    col = CU[3]
            else:
                # Cylindrical front copper wall shaded left-highlight to right-core-shadow
                if x <= 7:
                    col = CU[4]
                elif x <= 12:
                    col = CU[6] if y <= 9 else CU[5]
                elif x <= 17:
                    col = CU[5] if y <= 9 else CU[4]
                elif x <= 22:
                    col = CU[4] if y <= 9 else CU[3]
                else:
                    col = CU[2] if y <= 10 else CU[1]
                if y == 12:
                    col = CU[3] if x <= 15 else CU[2]
            px(img, x, y, col)

    # Outer copper outline (CU[0])
    hline(img, 11, 20, 0, CU[0])
    hline(img, 7, 10, 1, CU[0])
    hline(img, 21, 24, 1, CU[0])
    hline(img, 5, 6, 2, CU[0])
    hline(img, 25, 26, 2, CU[0])
    px(img, 4, 3, CU[0])
    px(img, 27, 3, CU[0])
    for y in range(4, 10):
        px(img, 3, y, CU[0])
        px(img, 28, y, CU[0])
    px(img, 4, 10, CU[0])
    px(img, 27, 10, CU[0])
    px(img, 5, 11, CU[0])
    px(img, 6, 11, CU[1])
    px(img, 25, 11, CU[1])
    px(img, 26, 11, CU[0])
    hline(img, 10, 21, 13, CU[0])

    # Curved rolled lip separating domed lid from front copper wall
    for x in range(4, 28):
        if x in (4, 27):
            ry = 5
        elif x in (5, 6, 25, 26):
            ry = 6
        else:
            ry = 7
        rim_hi = CU[7] if 8 <= x <= 15 else (CU[6] if x <= 20 else CU[5])
        seam_sh = CU[1] if x >= 18 else CU[2]
        px(img, x, ry, rim_hi)
        px(img, x, ry + 1, seam_sh)

    # 6 symmetric pierced slots across the domed copper lid with warm ember glow inside
    slot_specs = [
        (8, 3, 5, False),
        (11, 2, 5, "dim"),
        (14, 2, 5, "bright"),
        (17, 2, 5, "bright"),
        (20, 2, 5, "dim"),
        (23, 3, 5, False),
    ]
    for sx, sy1, sy2, ember in slot_specs:
        for sy in range(sy1, sy2 + 1):
            px(img, sx, sy, CU[0])
            # Specular copper catchlight along right lip of each pierced slot
            if sy < sy2:
                px(img, sx + 1, sy, CU[7] if sx <= 17 else CU[6])
        if ember == "bright":
            px(img, sx, 4, OR[3])
            px(img, sx, 5, RD[2])
        elif ember == "dim":
            px(img, sx, 4, RD[2])

    # 4. Two projecting front oak skid blocks supporting the copper warmer (y = 12..14)
    # Left oak skid front block (x = 5..9, y = 12..14)
    px(img, 5, 12, W[0])
    px(img, 6, 12, W[6])
    px(img, 7, 12, W[6])
    px(img, 8, 12, W[5])
    px(img, 9, 12, W[1])
    px(img, 5, 13, W[0])
    px(img, 6, 13, W[5])
    px(img, 7, 13, W[4])
    px(img, 8, 13, W[3])
    px(img, 9, 13, W[0])
    hline(img, 5, 9, 14, W[0])

    # Right oak skid front block (x = 22..26, y = 12..14)
    px(img, 22, 12, W[1])
    px(img, 23, 12, W[5])
    px(img, 24, 12, W[4])
    px(img, 25, 12, W[4])
    px(img, 26, 12, W[0])
    px(img, 22, 13, W[0])
    px(img, 23, 13, W[4])
    px(img, 24, 13, W[3])
    px(img, 25, 13, W[2])
    px(img, 26, 13, W[0])
    hline(img, 22, 26, 14, W[0])

    # 5. Broad forged steel bail handle folded forward against the front face
    # Left & right side pivot lugs
    px(img, 2, 6, ST[0])
    px(img, 2, 7, ST[0])
    px(img, 3, 6, ST[5])
    px(img, 3, 7, ST[2])

    px(img, 29, 6, ST[0])
    px(img, 29, 7, ST[0])
    px(img, 28, 6, ST[4])
    px(img, 28, 7, ST[1])

    # Left bail arm sweeping down from left lug (x = 4..8)
    px(img, 4, 7, ST[5])
    px(img, 4, 8, ST[3])
    px(img, 5, 8, ST[6])
    px(img, 5, 9, ST[2])
    hline(img, 6, 8, 9, ST[6])
    hline(img, 6, 8, 10, ST[3])
    hline(img, 6, 8, 11, CU[1])  # shadow cast onto copper body

    # Broad 2px-tall front center bail arch resting across front wall (x = 9..22, y = 10..11)
    hline(img, 9, 14, 10, ST[6])
    hline(img, 15, 18, 10, ST[5])
    hline(img, 19, 22, 10, ST[4])

    hline(img, 9, 13, 11, ST[4])
    hline(img, 14, 18, 11, ST[3])
    hline(img, 19, 22, 11, ST[2])

    # Cast shadow directly beneath the broad folded bail on the lower copper belly (y = 12, x = 10..21)
    hline(img, 10, 21, 12, CU[1])

    # Right bail arm sweeping back up to right lug (x = 23..27)
    hline(img, 23, 25, 9, ST[4])
    hline(img, 23, 25, 10, ST[1])
    px(img, 26, 8, ST[4])
    px(img, 26, 9, ST[1])
    px(img, 27, 7, ST[3])
    px(img, 27, 8, ST[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shut-the-box-game", (48, 16), draw_shut_the_box_game),
        ("fa-spilled-pretzel-sack", (32, 32), draw_spilled_pretzel_sack),
        ("fa-embers-foot-warmer", (32, 16), draw_embers_foot_warmer),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()