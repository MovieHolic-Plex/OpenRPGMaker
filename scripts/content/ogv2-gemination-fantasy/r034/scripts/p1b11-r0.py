import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades}
CLEAR = (0, 0, 0, 0)


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def ellipse_mask(x0, y0, x1, y1):
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0) / 2.0 + 0.35
    ry = (y1 - y0) / 2.0 + 0.35
    pts = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def fill_ellipse(img, x0, y0, x1, y1, col):
    for x, y in ellipse_mask(x0, y0, x1, y1):
        px(img, x, y, col)


def is_edge(pt, mask):
    x, y = pt
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_punch_bowl():
    img = Image.new("RGBA", (32, 32), CLEAR)
    S = [c("steel", i) for i in range(7)]
    O = [c("orange", i) for i in range(6)]
    Y = [c("yellow", i) for i in range(6)]
    F = [c("foliage", i) for i in range(7)]
    G = [c("green", i) for i in range(6)]
    W6 = c("white", 6)
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # Soft opaque contact shadow shifted slightly down-right from top-left light
    fill_ellipse(img, 7, 26, 25, 30, SH1)
    fill_ellipse(img, 9, 26, 24, 29, SH0)

    # Flared pedestal foot (y=22..28)
    foot_spans = {
        22: (12, 19),
        23: (12, 19),
        24: (10, 21),
        25: (9, 22),
        26: (8, 23),
        27: (9, 22),
        28: (11, 20),
    }
    for y, (xl, xr) in foot_spans.items():
        if y == 28:
            hline(img, xl, xr, y, S[0])
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, S[0])
            else:
                t = (x - xl) / max(1.0, float(xr - xl))
                if y == 22:
                    # Bright turned collar ring
                    col = S[6] if t < 0.35 else (S[5] if t < 0.6 else S[3])
                elif y == 23:
                    # Shaded waist under bowl overhang
                    col = S[2] if t < 0.4 else S[1]
                elif y == 27:
                    # Lower rim of flared foot
                    col = S[5] if t < 0.3 else (S[4] if t < 0.55 else (S[2] if t < 0.8 else S[1]))
                else:
                    if t < 0.16:
                        col = S[4]
                    elif t < 0.36:
                        col = S[6]
                    elif t < 0.56:
                        col = S[4]
                    elif t < 0.78:
                        col = S[2]
                    elif t < 0.9:
                        col = S[1]
                    else:
                        col = S[3]
                px(img, x, y, col)
    # Foot specular gleam and crisp base contour touches
    px(img, 11, 25, W6)
    px(img, 11, 26, W6)
    hline(img, 9, 10, 27, S[0])
    hline(img, 21, 22, 27, S[0])

    # Two large loop handles flanking the belly (left x=1..6, right x=25..30)
    left_handle = {
        (2, 10): S[0], (3, 10): S[0], (4, 10): S[0],
        (1, 11): S[0], (2, 11): S[6], (3, 11): S[6], (4, 11): S[5], (5, 11): S[0],
        (1, 12): S[0], (2, 12): S[6], (3, 12): S[0], (4, 12): S[0],
        (1, 13): S[0], (2, 13): S[5], (3, 13): S[0],
        (1, 14): S[0], (2, 14): S[5], (3, 14): S[0],
        (1, 15): S[0], (2, 15): S[4], (3, 15): S[0],
        (1, 16): S[0], (2, 16): S[4], (3, 16): S[0],
        (1, 17): S[0], (2, 17): S[3], (3, 17): S[0], (6, 17): S[0],
        (2, 18): S[0], (3, 18): S[4], (4, 18): S[4], (5, 18): S[3], (6, 18): S[4], (7, 18): S[3],
        (3, 19): S[0], (4, 19): S[0], (5, 19): S[0], (6, 19): S[0], (7, 19): S[0],
    }
    for (lx, ly), col in left_handle.items():
        px(img, lx, ly, col)
    px(img, 2, 11, W6)

    right_shade_map = {
        S[0]: S[0],
        S[6]: S[5],
        S[5]: S[4],
        S[4]: S[3],
        S[3]: S[2],
    }
    for (lx, ly), col in left_handle.items():
        rx = 31 - lx
        px(img, rx, ly, right_shade_map[col])
    px(img, 29, 11, S[5])
    px(img, 29, 16, S[1])
    px(img, 29, 17, S[1])

    # Broad silver bowl belly (y=9..21)
    belly_spans = {
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (7, 24),
        18: (8, 23),
        19: (9, 22),
        20: (11, 20),
        21: (12, 19),
    }
    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, S[0])
                continue
            if y == 21 and (x <= xl + 1 or x >= xr - 1):
                px(img, x, y, S[1])
                continue
            t = (x - xl) / max(1.0, float(xr - xl))
            # Spherical + cylindrical silver shading with top-left light and right reflected rim
            if t < 0.12:
                col = S[4]
            elif t < 0.30:
                col = S[6] if y <= 17 else S[5]
            elif t < 0.48:
                col = S[5] if y <= 18 else S[4]
            elif t < 0.66:
                col = S[4] if y <= 18 else S[3]
            elif t < 0.84:
                col = S[2] if y <= 19 else S[1]
            elif t < 0.93:
                col = S[1]
            else:
                col = S[3]
            px(img, x, y, col)

    # Specular reflection band & subtle engraved shipboard belly molding at y=16
    for y in (14, 15, 17):
        px(img, 9, y, W6)
        px(img, 10, y, S[6])
    for x in range(7, 25):
        if x % 2 == 0:
            cur = img.getpixel((x, 16))
            if cur in (S[6], S[5]):
                px(img, x, 16, S[4])
            elif cur == S[4]:
                px(img, x, 16, S[3])
            elif cur in (S[2], S[3]):
                px(img, x, 16, S[1])
        else:
            if 8 <= x <= 13:
                px(img, x, 16, W6 if x == 9 else S[6])

    # Top plane: 3/4 rim ellipse (x=5..26, y=3..14) -> 12 px tall top plane
    outer_rim = ellipse_mask(5, 3, 26, 14)
    inner_rim = ellipse_mask(7, 5, 24, 12)

    for (x, y) in outer_rim:
        if is_edge((x, y), outer_rim):
            if y >= 11:
                # Crisp bevel under front rolled silver lip
                px(img, x, y, S[1] if 8 <= x <= 17 else S[0])
            else:
                px(img, x, y, S[0])
        elif (x, y) not in inner_rim:
            # Rolled silver lip shaded by top-left light
            if x + y <= 19:
                px(img, x, y, W6 if (x in (9, 10, 11) and y in (4, 5)) else S[6])
            elif x <= 17 and y >= 12:
                px(img, x, y, S[6] if x <= 13 else S[5])
            elif x >= 22:
                px(img, x, y, S[3] if y <= 8 else S[2])
            else:
                px(img, x, y, S[5] if x <= 18 else S[4])

    # Concave inner silver wall visible above the liquid level (y=5..7)
    for (x, y) in inner_rim:
        if is_edge((x, y), inner_rim) and y <= 7:
            px(img, x, y, S[1] if x < 16 else S[2])
        else:
            # Inside bowl: top-left wall is in overhang shadow, inner right catches light
            if x < 13:
                px(img, x, y, S[2])
            elif x < 18:
                px(img, x, y, S[3])
            elif x < 22:
                px(img, x, y, S[4])
            else:
                px(img, x, y, S[5])

    # Amber punch liquid filling the bowl interior (clipped to inner_rim, y >= 6)
    liquid_mask = ellipse_mask(7, 6, 24, 13) & inner_rim
    for (x, y) in liquid_mask:
        if y == 6 or (y == 7 and (x <= 9 or x >= 22)):
            px(img, x, y, O[1])
        else:
            # Deep amber under top-left rim, luminous golden-amber toward front/right
            d = (x - 17) * 0.4 + (y - 9) * 0.8
            if x <= 9 and y <= 8:
                col = O[1]
            elif d < -1.8:
                col = O[2]
            elif d < 0.8:
                col = O[3]
            else:
                col = O[4]
            px(img, x, y, col)

    # Golden meniscus highlights on the punch surface
    for gx, gy in ((13, 7), (14, 7), (15, 7), (16, 12), (17, 12), (21, 11), (22, 10)):
        if (gx, gy) in liquid_mask:
            px(img, gx, gy, O[5])

    # Three floating lime halves on the amber surface
    def draw_lime_half(lx, ly):
        # Submerged dark rind & bright green rind edge + pale juicy citrus face
        px(img, lx, ly + 1, G[1])
        px(img, lx + 1, ly + 2, G[1])
        px(img, lx + 2, ly + 2, G[2])
        px(img, lx + 3, ly + 1, F[2])
        px(img, lx, ly, F[4])
        px(img, lx + 3, ly, F[4])
        px(img, lx + 1, ly, Y[5])
        px(img, lx + 2, ly, F[6])
        px(img, lx + 1, ly + 1, F[6])
        px(img, lx + 2, ly + 1, F[5])

    draw_lime_half(9, 7)
    draw_lime_half(18, 8)
    draw_lime_half(13, 9)

    # Liquid surface ripples cradling the lime halves
    for rx, ry in ((8, 8), (13, 8), (17, 9), (22, 9), (12, 11), (17, 11)):
        if (rx, ry) in liquid_mask:
            px(img, rx, ry, O[5])

    # Re-reinforce front inner silver rim edge so punch sits cleanly inside the bowl
    for x in range(9, 23):
        if (x, 13) in outer_rim and (x, 12) in inner_rim:
            px(img, x, 13, W6 if 10 <= x <= 14 else (S[6] if x <= 17 else S[4]))

    return img


def draw_shaving_stand():
    img = Image.new("RGBA", (32, 48), CLEAR)
    WD0 = c("wood", 0)
    M = [c("brick", i) for i in range(7)]  # Rich reddish-brown mahogany ramp
    W = [c("white", i) for i in range(7)]  # White porcelain basin ramp
    B = [c("blue", i) for i in range(6)]   # Folded blue towel ramp
    GL = [c("glass", i) for i in range(7)] # Mirror glass & basin water glint
    YL = [c("yellow", i) for i in range(6)]  # Small shipboard brass fittings
    ST = [c("steel", i) for i in range(7)]
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # Ground contact shadow under legs and lower frame
    fill_ellipse(img, 4, 41, 28, 46, SH1)
    rect(img, 5, 44, 8, 45, SH0)
    rect(img, 24, 44, 27, 45, SH0)
    rect(img, 7, 42, 25, 43, SH0)

    # Recessed back legs (x=8..9 and x=22..23, y=27..42)
    for lx in (8, 22):
        vline(img, lx, 27, 42, WD0)
        vline(img, lx + 1, 27, 42, M[1])
        vline(img, lx + 2 if lx == 8 else lx - 1, 27, 41, WD0)
        px(img, lx + 1, 42, WD0)

    # Lower mahogany stretcher shelf in 3/4 view (y=36..41) showing depth
    rect(img, 6, 36, 25, 41, WD0)
    for y in range(37, 40):
        for x in range(7, 25):
            # Slatted shelf top plane shaded under the washstand deck
            if x % 4 == 0:
                px(img, x, y, M[0])
            elif x < 13:
                px(img, x, y, M[3] if y == 37 else M[2])
            else:
                px(img, x, y, M[2] if x < 19 else M[1])
    # Front edge thickness of lower shelf
    hline(img, 7, 15, 40, M[2])
    hline(img, 16, 24, 40, M[1])

    # Upper mahogany apron / basin skirt (x=5..26, y=27..33)
    rect(img, 5, 27, 26, 33, WD0)
    for y in range(28, 33):
        for x in range(8, 24):
            if y == 28:
                px(img, x, y, M[0])  # Overhang shadow under tabletop lip
            else:
                px(img, x, y, M[3] if x < 13 else (M[2] if x < 19 else M[1]))
    hline(img, 7, 24, 33, WD0)

    # Sturdy front mahogany legs (left x=5..7, right x=24..26, y=27..45)
    for y in range(27, 46):
        # Left front leg (lit from top-left)
        px(img, 5, y, WD0)
        px(img, 7, y, WD0)
        if y == 45:
            px(img, 6, y, WD0)
        elif y in (43, 44):
            px(img, 6, y, YL[3] if y == 43 else YL[2])  # Brass foot ferrule
        elif y in (33, 40):
            px(img, 6, y, M[5])  # Turned leg ring highlight
        elif y in (34, 41):
            px(img, 6, y, M[1])
        else:
            px(img, 6, y, M[4] if y < 36 else M[3])

        # Right front leg (shaded side)
        px(img, 24, y, WD0)
        px(img, 26, y, WD0)
        if y == 45:
            px(img, 25, y, WD0)
        elif y in (43, 44):
            px(img, 25, y, YL[2] if y == 43 else YL[1])
        elif y in (33, 40):
            px(img, 25, y, M[4])
        elif y in (34, 41):
            px(img, 25, y, M[0])
        else:
            px(img, 25, y, M[3] if y < 35 else M[2])

    # Mahogany washstand 3/4 top plane (x=4..27, y=16..27 -> 12 px tall horizontal deck)
    rect(img, 4, 16, 27, 27, WD0)
    for y in range(17, 26):
        for x in range(5, 27):
            if y == 17:
                col = M[6] if x < 10 else (M[5] if x < 20 else M[4])
            elif x == 5:
                col = M[5]
            elif x == 26:
                col = M[2]
            else:
                if x + y < 31:
                    col = M[4]
                elif x < 21:
                    col = M[3]
                else:
                    col = M[2]
                # Subtle horizontal mahogany woodgrain
                if (y in (19, 23) and (x + y) % 5 == 0):
                    col = M[4] if col == M[3] else M[2]
            px(img, x, y, col)

    # Front thickness bevel of mahogany tabletop (y=26, bottom outline y=27)
    for x in range(5, 27):
        px(img, x, 26, M[4] if x < 11 else (M[3] if x < 19 else M[2]))
    hline(img, 4, 27, 27, WD0)

    # Low shipboard gallery curb along rear edge of washstand deck (y=15..16)
    rect(img, 5, 15, 26, 16, WD0)
    hline(img, 6, 17, 15, M[5])
    hline(img, 18, 25, 15, M[4])
    hline(img, 6, 16, 16, M[3])
    hline(img, 17, 25, 16, M[2])

    # White porcelain basin sunk into the top deck (x=8..23, y=18..25)
    basin_outer = ellipse_mask(8, 18, 23, 25)
    basin_cavity = ellipse_mask(10, 19, 21, 24)

    for (x, y) in basin_outer:
        if is_edge((x, y), basin_outer):
            px(img, x, y, W[0])  # Porcelain dark outline ramp[0]
        elif (x, y) not in basin_cavity:
            # Thin porcelain rim sitting flush on mahogany deck
            if x + y <= 31 or (y >= 24 and x <= 17):
                px(img, x, y, W[6])
            elif x >= 21:
                px(img, x, y, W[3])
            else:
                px(img, x, y, W[5])

    for (x, y) in basin_cavity:
        # Sunken concave bowl: inner top-left wall cast in shadow, bottom-right wall lit!
        dx = x - 15.5
        dy = y - 21.5
        light_val = dx * 0.45 + dy * 0.9
        if y == 19 or (y == 20 and x <= 17):
            col = W[1] if x <= 15 else W[2]
        elif light_val < -0.8:
            col = W[2]
        elif light_val < 0.4:
            col = W[3]
        elif light_val < 1.5:
            col = W[4]
        else:
            col = W[5] if x < 19 else W[6]
        px(img, x, y, col)

    # Sunken drain & subtle water puddle glint at bottom of white basin
    px(img, 14, 22, GL[5])
    px(img, 17, 22, GL[6])
    px(img, 15, 23, GL[6])
    px(img, 16, 23, GL[5])
    px(img, 15, 22, ST[1])
    px(img, 16, 22, ST[2])

    # Front towel rail running horizontally across front of stand (x=6..25, y=29..31)
    # Brass mounting brackets at x=7 and x=24, mahogany/brass rail bar
    hline(img, 6, 25, 29, WD0)
    hline(img, 6, 25, 30, M[4])
    hline(img, 19, 25, 30, M[3])
    hline(img, 6, 25, 31, WD0)
    px(img, 7, 29, YL[0])
    px(img, 7, 30, YL[4])
    px(img, 24, 29, YL[0])
    px(img, 24, 30, YL[3])

    # Shadow cast by folded towel onto apron & lower shelf behind it
    vline(img, 22, 30, 39, M[0])
    hline(img, 12, 22, 39, M[0])

    # Folded blue towel draped cleanly across the center of the front rail (x=10..21, y=28..39)
    # Back folded cloth layer peeking 1px below/right (y=38..39)
    hline(img, 12, 21, 38, B[1])
    px(img, 12, 38, B[0])
    px(img, 21, 38, B[0])
    hline(img, 12, 21, 39, B[0])

    # Front folded towel flap (x=10..21, y=28..37)
    hline(img, 11, 20, 28, B[0])
    for y in range(29, 37):
        px(img, 10, y, B[0])
        px(img, 21, y, B[0])
        for x in range(11, 21):
            if y == 29:
                # Rounded top fold over the rail catching top-left light
                col = B[5] if x <= 16 else B[4]
            elif y == 35:
                # Woven light-blue nautical border stripe near bottom hem
                col = B[5] if x <= 17 else B[4]
            elif y == 36:
                col = B[3] if x <= 15 else B[2]
            else:
                if x <= 13:
                    col = B[4]
                elif x == 14:
                    col = B[3]
                elif x == 15:
                    col = B[2]  # Soft vertical fabric crease
                elif x == 16:
                    col = B[4] if y <= 33 else B[3]
                elif x <= 18:
                    col = B[3]
                else:
                    col = B[2] if x == 19 else B[1]
            px(img, x, y, col)
    hline(img, 10, 21, 37, B[0])

    # Two turned mahogany mirror uprights rising from rear of washstand (y=8..16)
    for y in range(8, 17):
        # Left upright (x=7..9)
        px(img, 7, y, WD0)
        px(img, 8, y, M[4] if y < 13 else M[3])
        px(img, 9, y, WD0)
        # Right upright (x=22..24)
        px(img, 22, y, WD0)
        px(img, 23, y, M[3] if y < 13 else M[2])
        px(img, 24, y, WD0)
    px(img, 8, 7, WD0)
    px(img, 23, 7, WD0)
    # Brass mirror swivel pins
    px(img, 8, 9, YL[4])
    px(img, 23, 9, YL[3])

    # Small round mirror in mahogany frame (x=9..22, y=2..15 -> 14x14 px)
    mirror_outer = ellipse_mask(9, 2, 22, 15)
    mirror_glass = ellipse_mask(11, 4, 20, 13)

    for (x, y) in mirror_outer:
        if is_edge((x, y), mirror_outer):
            px(img, x, y, WD0)
        elif (x, y) not in mirror_glass:
            if x + y <= 21:
                px(img, x, y, M[5])
            elif x + y <= 26:
                px(img, x, y, M[4])
            elif x + y <= 30:
                px(img, x, y, M[3])
            else:
                px(img, x, y, M[2] if x < 20 else M[1])

    for (x, y) in mirror_glass:
        # Shaded top-left inner frame bevel + bright reflective glass gradient
        if (x - 1, y) not in mirror_glass or (x, y - 1) not in mirror_glass:
            px(img, x, y, GL[2] if x + y < 24 else GL[3])
        else:
            d = (x - 12) + (y - 5)
            if d < 4:
                col = GL[3]
            elif d < 8:
                col = GL[4]
            else:
                col = GL[5]
            px(img, x, y, col)

    # Diagonal mirror glass specular reflections
    for rx, ry, rcol in (
        (13, 6, W[6]), (14, 7, W[6]), (15, 8, W[6]), (16, 9, GL[6]), (17, 10, GL[6]),
        (13, 7, GL[6]), (14, 8, GL[6]), (15, 9, GL[6]),
        (16, 6, GL[6]), (17, 7, W[6]), (18, 8, GL[6]),
    ):
        if (rx, ry) in mirror_glass:
            px(img, rx, ry, rcol)

    return img


def draw_reef_tube_sponge():
    img = Image.new("RGBA", (32, 32), CLEAR)
    # Reef rock ramp (flagstone + moss accents)
    RK = [c("flagstone", i) for i in range(6)]
    MS = [c("moss", i) for i in range(6)]
    # Violet & purple tube sponge shades (all exact palette colors, outlined with ink[0])
    V0 = c("ink", 0)       # #1a1226 outline & deepest osculum abyss
    V1 = c("ink", 1)       # #2b203f deep violet cavity & under-shadow
    V2 = c("ink", 2)       # #3d2f52 dark violet shadow & pores
    P2 = c("rooftile", 1)  # #562945 deep plum-purple lower base shadow
    V3 = c("concrete", 1)  # #544c68 mid-dark cool violet
    P3 = c("pink", 1)      # #6a3050 rich purple continuous base body
    V4 = c("white", 0)     # #6e6a84 mid violet-lavender tube body
    P4 = c("pink", 2)      # #984c6a warm orchid-purple highlight accent
    V5 = c("white", 1)     # #9490a4 lit violet-lavender
    V6 = c("white", 2)     # #b4b0be bright lilac rim highlight
    SH0 = c("asphalt", 0)
    SH1 = c("asphalt", 1)

    # Soft opaque seabed contact shadow beneath low reef rock
    fill_ellipse(img, 2, 26, 30, 30, SH1)
    fill_ellipse(img, 4, 27, 29, 29, SH0)

    # Low craggy reef rock (x=2..29, y=20..29) with visible 3/4 top shelves and rocky front face
    rock_spans = {
        20: (4, 8),
        21: (3, 28),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (3, 29),
        27: (4, 28),
        28: (6, 26),
        29: (10, 22),
    }
    rock_mask = set()
    for ry, (xl, xr) in rock_spans.items():
        for rx in range(xl, xr + 1):
            rock_mask.add((rx, ry))

    for (x, y) in rock_mask:
        if is_edge((x, y), rock_mask):
            px(img, x, y, RK[0])
            continue
        # 3/4 top shelves of reef rock (y <= 24 on sides, y == 25..26 front crag ledges)
        if y <= 23:
            col = RK[5] if x < 9 else (RK[4] if x < 22 else RK[3])
        elif y == 24:
            col = RK[4] if x < 12 else (RK[3] if x < 24 else RK[2])
        elif y == 25:
            col = RK[4] if (7 <= x <= 14) else (RK[3] if x < 22 else RK[2])
        elif y == 26:
            col = RK[3] if x < 15 else (RK[2] if x < 23 else RK[1])
        else:
            col = RK[2] if x < 14 else RK[1]
        px(img, x, y, col)

    # Craggy reef crevices, limestone pits, and tiny moss/algae touches on rock
    for rx, ry, rcol in (
        (4, 22, RK[5]), (5, 22, RK[5]), (3, 24, MS[2]), (4, 24, MS[3]), (4, 25, MS[1]),
        (6, 26, RK[1]), (11, 27, RK[1]), (12, 27, RK[0]), (13, 27, RK[1]),
        (17, 26, RK[4]), (18, 26, RK[4]), (20, 27, RK[1]), (21, 27, RK[1]),
        (26, 23, RK[4]), (27, 23, RK[3]), (26, 25, MS[1]), (27, 25, RK[1]),
        (25, 26, RK[1]), (8, 27, RK[3]), (9, 27, RK[3]),
    ):
        if (rx, ry) in rock_mask and not is_edge((rx, ry), rock_mask):
            px(img, rx, ry, rcol)

    # Build unified silhouette mask for the 3 thick tubes + 1 continuous purple base
    # Tube 1 (Left, Tallest): mouth y=2..7, x=4..12 (9 px thick)
    # Tube 2 (Right, Medium): mouth y=6..11, x=19..27 (9 px thick)
    # Tube 3 (Center-front, Shortest): mouth y=10..15, x=11..20 (10 px thick)
    # Continuous purple base facing forward: y=18..25, x=5..26 (22 px wide)
    t1_mask = set()
    t1_mouth_outer = ellipse_mask(4, 2, 12, 7)
    t1_mask |= t1_mouth_outer
    for y in range(5, 21):
        xl = 3 if y in (9, 10, 11, 15, 16) else 4
        xr = 12 if y < 18 else 13
        for x in range(xl, xr + 1):
            t1_mask.add((x, y))

    t2_mask = set()
    t2_mouth_outer = ellipse_mask(19, 6, 27, 11)
    t2_mask |= t2_mouth_outer
    for y in range(9, 21):
        xl = 19 if y < 18 else 18
        xr = 28 if y in (13, 14, 15) else 27
        for x in range(xl, xr + 1):
            t2_mask.add((x, y))

    t3_mask = set()
    t3_mouth_outer = ellipse_mask(11, 10, 20, 15)
    t3_mask |= t3_mouth_outer
    for y in range(13, 21):
        xl = 11 if y < 18 else 10
        xr = 20 if y < 18 else 21
        for x in range(xl, xr + 1):
            t3_mask.add((x, y))

    base_mask = set()
    base_spans = {
        18: (4, 27),
        19: (4, 27),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
    }
    for y, (xl, xr) in base_spans.items():
        for x in range(xl, xr + 1):
            base_mask.add((x, y))
    # Organic gripping sponge base lobes along y=25..26 across front of reef rock
    for x in (6, 7, 8, 9, 12, 13, 14, 15, 16, 17, 18, 21, 22, 23, 24):
        base_mask.add((x, 25))
    for x in (13, 14, 15, 16, 17):
        base_mask.add((x, 26))

    sponge_mask = t1_mask | t2_mask | t3_mask | base_mask

    def shade_cylinder_col(x, xl, xr, y, is_lower_base=False):
        t = (x - xl) / max(1.0, float(xr - xl))
        if is_lower_base:
            # Continuous purple base facing forward: unified 3D volume across x=5..26
            if y <= 20:
                if t < 0.22:
                    return V5
                elif t < 0.45:
                    return P4 if (x + y) % 3 == 0 else V4
                elif t < 0.70:
                    return P3
                elif t < 0.88:
                    return P2
                else:
                    return V2
            elif y <= 23:
                if t < 0.20:
                    return V4
                elif t < 0.48:
                    return P3
                elif t < 0.75:
                    return P2 if (x + y) % 2 == 0 else V3
                else:
                    return V2 if t < 0.9 else V1
            else:
                if t < 0.35:
                    return P2
                elif t < 0.72:
                    return V2
                else:
                    return V1
        else:
            # Thick violet tube cylindrical shading with top-left light
            if t < 0.16:
                return V4
            elif t < 0.38:
                return V5
            elif t < 0.60:
                return V4 if (x + y) % 4 != 0 else P4
            elif t < 0.80:
                return V3 if y < 16 else P3
            else:
                return V2

    # 1) Paint Tube 1 (left) and Tube 2 (right) shafts first
    for (x, y) in t1_mask:
        px(img, x, y, shade_cylinder_col(x, 4, 12, y, False))
    for (x, y) in t2_mask:
        px(img, x, y, shade_cylinder_col(x, 19, 27, y, False))

    # 2) Paint Tube 3 (center-front) upper shaft (y <= 18) sitting slightly forward
    for (x, y) in t3_mask:
        if y <= 18:
            px(img, x, y, shade_cylinder_col(x, 11, 20, y, False))

    # 3) Paint ONE continuous purple base facing forward (y=19..26) blending all 3 tubes smoothly
    for (x, y) in base_mask:
        if y >= 19:
            px(img, x, y, shade_cylinder_col(x, 5, 26, y, True))

    # Smooth transition blend zone at y=17..19 where the 3 violet tubes fuse into the continuous purple base
    for x in range(5, 27):
        if (x, 18) in sponge_mask and not is_edge((x, 18), sponge_mask):
            if 5 <= x <= 10:
                px(img, x, 18, V5 if x <= 7 else V4)
            elif 11 <= x <= 18:
                px(img, x, 18, V5 if x <= 14 else P3)
            else:
                px(img, x, 18, V3 if x <= 22 else V2)

    # Short vertical overlap creases ONLY on upper tubes (y=11..17) where center tube overlaps side tubes
    for y in range(12, 18):
        px(img, 11, y, V1 if y < 16 else V2)
        px(img, 20, y, V0 if y < 16 else V1)
    # Soft muscle/root fold lines fading out into the continuous base (never splitting it!)
    px(img, 11, 18, P3)
    px(img, 20, 18, P2)

    # Sponge porous texture dimples & bumps across tubes and continuous purple base
    pores = [
        # Left tall tube pores
        (6, 9, V3, V6), (9, 11, V2, V4), (6, 14, V3, V5), (9, 16, V2, V4),
        # Right medium tube pores
        (22, 13, V3, V5), (25, 15, V1, V3), (23, 17, V2, V4),
        # Center short tube pores
        (14, 16, V3, V5), (17, 17, V2, P4),
        # Continuous purple base pores & organic bumps across front face
        (8, 21, P2, P4), (12, 22, V2, P4), (16, 21, P2, P4),
        (15, 23, V1, P3), (20, 22, V1, P3), (23, 21, V1, V3), (9, 23, V2, P3),
    ]
    for px_x, px_y, dark_c, lit_c in pores:
        if (px_x, px_y) in sponge_mask and not is_edge((px_x, px_y), sponge_mask):
            px(img, px_x, px_y, dark_c)
        if (px_x, px_y + 1) in sponge_mask and not is_edge((px_x, px_y + 1), sponge_mask):
            px(img, px_x, px_y + 1, lit_c)

    # Outer outline of the unified violet/purple sponge organism in V0 (ink[0])
    for (x, y) in sponge_mask:
        if is_edge((x, y), sponge_mask):
            px(img, x, y, V0)

    # Draw the 3 staggered 3/4 oval tube rims and dark oval mouths (oscula) on top!
    def draw_tube_mouth(x0, y0, x1, y1):
        rim = ellipse_mask(x0, y0, x1, y1)
        mouth = ellipse_mask(x0 + 2, y0 + 1, x1 - 2, y1 - 2)
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0

        for (x, y) in rim:
            if is_edge((x, y), rim):
                if y <= cy + 0.5:
                    px(img, x, y, V0)
                else:
                    # Front lip outer edge blends softly into lit tube front with V2/V3 bevel
                    px(img, x, y, V0 if (x == x0 or x == x1) else (V3 if x < cx else V2))
            elif (x, y) not in mouth:
                # Fleshy top plane of tube rim
                if x <= cx and y <= cy + 1:
                    px(img, x, y, V6)
                elif x <= cx + 1:
                    px(img, x, y, V5)
                else:
                    px(img, x, y, V4 if y <= cy else V3)

        # Dark oval mouth interior at staggered heights
        for (x, y) in mouth:
            if x >= cx + 1.0 and y >= cy - 0.5:
                # Subtle deep violet inner-right wall glimpse
                px(img, x, y, V2 if is_edge((x, y), mouth) else V1)
            elif y == y0 + 1 or x <= cx - 0.5:
                px(img, x, y, V0)
            else:
                px(img, x, y, V0 if y <= cy else V1)

    # Staggered heights: tall left (y=2..7), medium right (y=6..11), short front-center (y=10..15)
    draw_tube_mouth(4, 2, 12, 7)
    draw_tube_mouth(19, 6, 27, 11)
    # Re-outline front-center tube upper rim overlap cleanly before painting its mouth
    for (x, y) in t3_mouth_outer:
        if is_edge((x, y), t3_mouth_outer) and y <= 13:
            px(img, x, y, V0)
    draw_tube_mouth(11, 10, 20, 15)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shipboard-punch-bowl", (32, 32), draw_punch_bowl()),
        ("fa-ships-shaving-stand", (32, 48), draw_shaving_stand()),
        ("fa-reef-tube-sponge", (32, 32), draw_reef_tube_sponge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()