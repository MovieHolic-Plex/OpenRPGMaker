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


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x1, x2, y, color):
    lo, hi = (x1, x2) if x1 <= x2 else (x2, x1)
    for x in range(int(lo), int(hi) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    lo, hi = (y1, y2) if y1 <= y2 else (y2, y1)
    for y in range(int(lo), int(hi) + 1):
        px(img, x, y, color)


def fill_rect(draw, x1, y1, x2, y2, fill, outline=None):
    draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=fill, outline=outline)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_fin_blade(img, x_tip_l, x_tip_r, y_tip, x_ank_l, x_ank_r, y_ank_start, light_bias=0):
    G = PAL["green"]
    y_end = 31
    for y in range(y_tip, y_end + 1):
        if y <= y_tip + 3:
            t = 0.0
        elif y >= y_ank_start:
            t = 1.0
        else:
            t = (y - (y_tip + 3)) / float(y_ank_start - (y_tip + 3))
        xl = int(round(x_tip_l + (x_ank_l - x_tip_l) * t))
        xr = int(round(x_tip_r + (x_ank_r - x_tip_r) * t))
        xm = (xl + xr) // 2

        if y == y_tip:
            # Flared outer rib tips with scalloped V-dip center
            hline(img, xl, xl + 2, y, G[0])
            hline(img, xr - 2, xr, y, G[0])
        elif y == y_tip + 1:
            px(img, xl, y, G[0])
            px(img, xl + 1, y, G[5])
            px(img, xl + 2, y, G[5 if light_bias >= 0 else 4])
            hline(img, xl + 3, xr - 3, y, G[0])
            px(img, xr - 2, y, G[4])
            px(img, xr - 1, y, G[4 if light_bias >= 0 else 3])
            px(img, xr, y, G[0])
        elif y == y_tip + 2:
            # 3/4 top bevel plane of the angled blade tip
            px(img, xl, y, G[0])
            px(img, xr, y, G[0])
            for x in range(xl + 1, xr):
                c = G[5] if x <= xm else G[4]
                if light_bias < 0 and x > xm + 1:
                    c = G[3]
                px(img, x, y, c)
        elif y == y_tip + 3:
            px(img, xl, y, G[0])
            px(img, xr, y, G[0])
            for x in range(xl + 1, xr):
                if x == xl + 1:
                    px(img, x, y, G[5])
                elif x == xr - 1:
                    px(img, x, y, G[3])
                else:
                    px(img, x, y, G[4 if x <= xm else 3])
        else:
            px(img, xl, y, G[0])
            px(img, xr, y, G[0])
            # Raised left and right thruster side-rails
            left_rib = G[5] if y < y_tip + 10 and light_bias >= 0 else (G[4] if y < 24 else G[3])
            right_rib = G[2] if y < 21 else G[1]
            px(img, xl + 1, y, left_rib)
            px(img, xr - 1, y, right_rib)

            # Interior flexible thrust web
            for x in range(xl + 2, xr - 1):
                if y >= 28:
                    c = G[1]
                elif y >= 24:
                    c = G[2]
                elif y < y_tip + 11 and x <= xm:
                    c = G[4]
                else:
                    c = G[3] if x <= xm + 1 else G[2]
                px(img, x, y, c)

            # Central hydro-channel rib and lower foot-pocket arch
            if y_tip + 5 <= y <= 21 and xr - xl >= 6:
                px(img, xm - 1, y, G[5 if y < y_tip + 9 else 4])
                px(img, xm, y, G[2 if y < 18 else 1])
            elif y == 22 and xr - xl >= 5:
                px(img, xm - 1, y, G[4])
                px(img, xm, y, G[3])
            elif 23 <= y <= 26 and xr - xl >= 5:
                px(img, xl + 2, y, G[3 if y < 25 else 2])
                if xr - 2 > xl + 2:
                    px(img, xr - 2, y, G[1])


def build_flipper_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    T = PAL["floorwood"]
    G = PAL["green"]
    K = PAL["kuro"]
    S = PAL["asphalt"]

    # Soft stepped opaque contact shadow
    fill_rect(draw, 3, 45, 28, 46, S[1])
    hline(img, 2, 29, 44, S[1])
    fill_rect(draw, 4, 44, 27, 45, S[0])

    # Low teak rack: rear rail and rear posts (3/4 top-down open box top)
    hline(img, 4, 27, 23, T[0])
    hline(img, 5, 16, 24, T[5])
    hline(img, 17, 26, 24, T[4])
    hline(img, 5, 26, 25, T[2])
    fill_rect(draw, 5, 26, 26, 30, T[1])
    vline(img, 4, 24, 39, T[0])
    vline(img, 27, 24, 39, T[0])

    # Slotted bottom teak deck (3/4 top plane visible at y=38..41 + front plinth y=42..43)
    draw.polygon([(4, 38), (27, 38), (29, 41), (2, 41)], fill=T[3])
    hline(img, 4, 27, 38, T[1])
    hline(img, 3, 28, 39, T[2])
    hline(img, 3, 16, 41, T[5])
    hline(img, 17, 28, 41, T[4])
    # Slat groove lines on deck
    vline(img, 11, 38, 41, T[1])
    vline(img, 12, 38, 41, T[0])
    vline(img, 19, 38, 41, T[1])
    vline(img, 20, 38, 41, T[0])

    # Bottom front plinth and block feet
    hline(img, 3, 17, 42, T[3])
    hline(img, 18, 28, 42, T[2])
    hline(img, 2, 29, 43, T[0])
    vline(img, 2, 41, 43, T[0])
    vline(img, 29, 41, 43, T[0])

    # Left and right short teak feet
    fill_rect(draw, 3, 43, 7, 45, T[0])
    hline(img, 4, 6, 43, T[3])
    hline(img, 4, 6, 44, T[2])
    fill_rect(draw, 24, 43, 28, 45, T[0])
    hline(img, 25, 27, 43, T[2])
    hline(img, 25, 27, 44, T[1])

    # Three staggered broad green diving fin blades standing blade-up
    draw_fin_blade(img, 2, 11, 5, 5, 10, 26, light_bias=1)
    draw_fin_blade(img, 20, 29, 7, 21, 26, 26, light_bias=-1)
    draw_fin_blade(img, 11, 20, 2, 13, 18, 26, light_bias=0)

    # Internal teak slot dividers receding front-to-back (3/4 top planes)
    for dx in (11, 19):
        vline(img, dx, 25, 30, T[0])
        vline(img, dx + 1, 25, 30, T[4 if dx == 11 else 3])
        px(img, dx + 1, 25, T[5 if dx == 11 else 4])
        # Lower recessed divider shadow between heel pockets
        vline(img, dx, 35, 40, T[0])
        vline(img, dx + 1, 35, 40, T[1])

    # Left and right stepped 3/4 side arms connecting back rail (y=24) to front rail (y=30)
    for i, y in enumerate(range(24, 31)):
        xl = 4 - (i // 3)
        px(img, xl, y, T[0])
        px(img, xl + 1, y, T[5 if i < 4 else 4])
        px(img, xl + 2, y, T[4 if i < 4 else 3])
        px(img, xl + 3, y, T[0])

        xr = 27 + (i // 3)
        px(img, xr - 3, y, T[0])
        px(img, xr - 2, y, T[4 if i < 3 else 3])
        px(img, xr - 1, y, T[3 if i < 3 else 2])
        px(img, xr, y, T[0])

    # Three foot pockets projecting below the front rail, exposing dark heel openings
    for xl, xr, shade in ((5, 10, 1), (13, 18, 0), (21, 26, -1)):
        # Upper green/rubber foot-pocket arch emerging under front rail
        px(img, xl, 35, G[0])
        px(img, xl + 1, 35, G[3 if shade >= 0 else 2])
        hline(img, xl + 2, xr - 2, 35, G[2 if shade >= 0 else 1])
        px(img, xr - 1, 35, G[1])
        px(img, xr, 35, G[0])

        # Rubber heel-cup walls and deep dark heel opening cavity (y=36..39)
        for y in range(36, 40):
            px(img, xl, y, K[0])
            px(img, xr, y, K[0])
            px(img, xl + 1, y, K[3 if y <= 37 and shade >= 0 else 2])
            for x in range(xl + 2, xr):
                px(img, x, y, K[0])
            if y >= 38:
                px(img, xr - 1, y, K[1 if y == 38 else 2])

        # Curved bottom heel-strap / sole rim resting on teak shelf at y=40
        px(img, xl, 40, K[0])
        px(img, xl + 1, 40, K[3])
        px(img, xl + 2, 40, K[3 if shade >= 0 else 2])
        px(img, xl + 3, 40, K[2])
        px(img, xl + 4, 40, K[1])
        px(img, xr, 40, K[0])

    # Front horizontal teak rail (2px bright top plane + 2px front face)
    hline(img, 2, 29, 30, T[0])
    hline(img, 3, 20, 31, T[5])
    hline(img, 21, 28, 31, T[4])
    hline(img, 3, 18, 32, T[4])
    hline(img, 19, 28, 32, T[3])
    hline(img, 3, 15, 33, T[3])
    hline(img, 16, 28, 33, T[2])
    # Teak dowel joinery accents on front rail face
    for dx in (4, 11, 20, 27):
        px(img, dx, 33, T[5 if dx < 16 else 4])
    hline(img, 2, 29, 34, T[0])
    vline(img, 2, 30, 34, T[0])
    vline(img, 29, 30, 34, T[0])

    # Front left and right vertical teak posts supporting the front rail
    for y in range(35, 42):
        px(img, 2, y, T[0])
        px(img, 3, y, T[4 if y < 39 else 3])
        px(img, 4, y, T[0])

        px(img, 27, y, T[0])
        px(img, 28, y, T[2 if y < 39 else 1])
        px(img, 29, y, T[0])

    return img


def draw_curved_runner(img, x0, dark_shift=0):
    W = PAL["wood"]

    def sh(idx):
        return W[max(1, min(6, idx - dark_shift))]

    # Rear upturned rocker tail (x0+0 .. x0+3, y=22..25)
    px(img, x0 + 0, 22, W[0])
    px(img, x0 + 1, 22, W[0])
    px(img, x0 + 0, 23, W[0])
    px(img, x0 + 1, 23, sh(5))
    px(img, x0 + 2, 23, W[0])
    px(img, x0 + 0, 24, W[0])
    px(img, x0 + 1, 24, sh(4))
    px(img, x0 + 2, 24, sh(5))
    px(img, x0 + 3, 24, W[0])

    # Downward mid-curve to belly (y=25..27)
    px(img, x0 + 1, 25, W[0])
    px(img, x0 + 2, 25, sh(3))
    px(img, x0 + 3, 25, sh(5))
    px(img, x0 + 4, 25, W[0])

    px(img, x0 + 1, 26, W[0])
    px(img, x0 + 2, 26, sh(2))
    px(img, x0 + 3, 26, sh(4))
    px(img, x0 + 4, 26, sh(5))
    px(img, x0 + 5, 26, W[0])

    # Lowest curved rocker belly touching ground + front upturned scroll toe
    px(img, x0 + 2, 27, W[0])
    px(img, x0 + 3, 27, sh(3))
    px(img, x0 + 4, 27, sh(4))
    px(img, x0 + 5, 27, sh(5))
    px(img, x0 + 6, 27, sh(5))
    px(img, x0 + 7, 27, sh(4))
    px(img, x0 + 8, 27, sh(4))
    px(img, x0 + 9, 27, sh(2))
    px(img, x0 + 10, 27, W[0])

    px(img, x0 + 3, 28, W[0])
    px(img, x0 + 4, 28, sh(2))
    px(img, x0 + 5, 28, sh(3))
    px(img, x0 + 6, 28, sh(3))
    px(img, x0 + 7, 28, sh(2))
    px(img, x0 + 8, 28, W[0])
    px(img, x0 + 9, 28, W[0])

    # Ground-contact bottom outline (middle belly only, ends curl UP off ground!)
    hline(img, x0 + 4, x0 + 7, 29, W[0])

    # Front upturned rocker scroll toe (x0+7 .. x0+10, y=25..26)
    px(img, x0 + 7, 26, W[0])
    px(img, x0 + 8, 26, sh(6))
    px(img, x0 + 9, 26, sh(5))
    px(img, x0 + 10, 26, W[0])

    px(img, x0 + 8, 25, W[0])
    px(img, x0 + 9, 25, sh(6))
    px(img, x0 + 10, 25, W[0])
    px(img, x0 + 8, 24, W[0])
    px(img, x0 + 9, 24, W[0])


def build_conch_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    P = PAL["aka"]
    C = PAL["teal"]
    W = PAL["wood"]
    S = PAL["asphalt"]

    # Soft contact shadow beneath the two rocker bellies (leaving air under upturned tips)
    hline(img, 5, 27, 29, S[1])
    hline(img, 6, 11, 30, S[1])
    hline(img, 21, 26, 30, S[1])
    hline(img, 6, 10, 29, S[0])
    hline(img, 21, 25, 29, S[0])

    # Horizontal wooden cross-stretcher tying the two runners together
    hline(img, 8, 22, 26, W[0])
    hline(img, 8, 22, 27, W[3])
    hline(img, 16, 22, 27, W[2])
    hline(img, 8, 22, 28, W[0])

    # Two curved wooden runners (left x=3..13, right x=18..28)
    draw_curved_runner(img, 18, dark_shift=1)
    draw_curved_runner(img, 3, dark_shift=0)

    # Rear teal legs landing on mid-back of runners
    for lx, dark in ((5, 0), (20, 1)):
        vline(img, lx, 21, 24, C[0])
        vline(img, lx + 1, 21, 24, C[3 - dark])
        vline(img, lx + 2, 21, 24, C[0])

    # High peach conch spiral back (y=1..17, x=4..25)
    # Row-by-row conch silhouette with asymmetric pointed spire & flared shell lip wings
    conch_rows = {
        1: (13, 14),
        2: (11, 16),
        3: (9, 18),
        4: (8, 19),
        5: (7, 21),
        6: (6, 22),
        7: (5, 24),
        8: (4, 25),
        9: (4, 25),
        10: (4, 25),
        11: (4, 25),
        12: (4, 25),
        13: (4, 25),
        14: (5, 25),
        15: (5, 24),
        16: (6, 23),
    }
    for y, (xl, xr) in conch_rows.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or y == 1
                or y == 16
                or (y - 1 in conch_rows and (x < conch_rows[y - 1][0] or x > conch_rows[y - 1][1]))
                or (y + 1 in conch_rows and (x < conch_rows[y + 1][0] or x > conch_rows[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, P[0])
            else:
                # Base dome lighting (top-left bright peach -> right/lower warm coral)
                if y <= 9:
                    if x <= 11:
                        c = P[7 if y <= 6 else 6]
                    elif x <= 17:
                        c = P[6 if y <= 7 else 5]
                    else:
                        c = P[5 if y <= 7 else 4]
                else:
                    # Concave inner shell aperture framed by bright rolled peach lip
                    if x <= xl + 2 or x >= xr - 2:
                        c = P[7 if x < 14 else 6]
                    elif y >= 13:
                        c = P[3]
                    elif y >= 11:
                        c = P[4]
                    else:
                        c = P[5]
                px(img, x, y, c)

    # Crown conch knobs / tubercles along upper whorl shoulders
    for kx, ky in ((9, 3), (18, 3), (6, 5), (21, 5), (4, 8), (25, 7)):
        px(img, kx, ky, P[0])
    for kx, ky in ((10, 3), (7, 5), (5, 8)):
        px(img, kx, ky, P[7])

    # Crisp spiral whorl suture & bright ridge coiling into the high conch crown
    # Upper spire suture
    for sx, sy in ((11, 3), (12, 4), (13, 4), (14, 4), (15, 3)):
        px(img, sx, sy, P[3])
    for sx, sy in ((12, 3), (13, 3), (14, 3)):
        px(img, sx, sy, P[7])

    # Main logarithmic spiral whorl wrapping 1.5 turns into crown eye
    spiral_dark = [
        (7, 8), (8, 7), (9, 6), (10, 5), (11, 5), (12, 5), (13, 5), (14, 5), (15, 5),
        (16, 5), (17, 6), (18, 6), (19, 7), (19, 8), (18, 9), (17, 9), (16, 10),
        (15, 10), (14, 10), (13, 9), (12, 9), (11, 8), (12, 7), (13, 7), (14, 7), (15, 8),
    ]
    for i, (sx, sy) in enumerate(spiral_dark):
        px(img, sx, sy, P[2 if i > 12 else 3])

    spiral_light = [
        (8, 8), (9, 7), (10, 6), (11, 6), (12, 6), (13, 6), (14, 6), (15, 6),
        (16, 6), (17, 7), (18, 7), (18, 8), (13, 8), (14, 8),
    ]
    for sx, sy in spiral_light:
        px(img, sx, sy, P[7])

    # Rolled flared peach shell lip rim and radial aperture ribs
    for rx, ry in ((6, 9), (6, 10), (6, 11), (6, 12), (7, 13), (23, 8), (23, 9), (23, 10), (23, 11), (22, 12)):
        px(img, rx, ry, P[7 if rx < 15 else 6])
    for rx in (10, 14, 18):
        vline(img, rx, 11, 14, P[3 if rx >= 14 else 4])

    # Broad teal seat projecting forward from the shell lip (3/4 top plane y=14..20, front apron y=21..23)
    for y in range(14, 21):
        xl = 8
        xr = 22 + ((y - 14) // 2)
        px(img, xl, y, C[0])
        px(img, xr, y, C[0])
        for x in range(xl + 1, xr):
            if y == 14:
                c = C[1]  # Tucked shadow inside peach shell lip mouth
            elif y == 15:
                c = C[2 if x > 16 else 3]
            elif y == 20:
                c = C[5 if x <= 17 else 4]  # Bright front-top seat bevel
            else:
                # Broad seat top plane with subtle sculpted cushion contour
                if 11 <= x <= 20 and 17 <= y <= 18:
                    c = C[3]
                else:
                    c = C[4 if x <= 18 else 3]
            px(img, x, y, c)
    # Specular highlight corner on front-left of broad seat
    hline(img, 9, 15, 19, C[5])

    # Seat front face / apron (y=21..23)
    hline(img, 8, 25, 21, C[0])
    hline(img, 9, 17, 21, C[3])
    hline(img, 18, 24, 21, C[2])
    px(img, 8, 22, C[0])
    hline(img, 9, 16, 22, C[2])
    hline(img, 17, 24, 22, C[1])
    px(img, 25, 22, C[0])
    hline(img, 8, 25, 23, C[0])

    # Curved teal armrests emerging from the flared peach shell lip
    # Left armrest (x=5..9, y=13..20)
    for y, (al, ar, col) in enumerate(
        [(5, 7, 5), (5, 8, 5), (6, 8, 4), (6, 9, 4), (7, 9, 3), (7, 9, 3), (7, 9, 2)], start=13
    ):
        px(img, al, y, C[0])
        for x in range(al + 1, ar):
            px(img, x, y, C[col])
        px(img, ar, y, C[0])
    hline(img, 5, 7, 12, C[0])

    # Right armrest (x=22..26, y=13..20)
    for y, (al, ar, col) in enumerate(
        [(22, 24, 4), (22, 25, 4), (23, 25, 3), (23, 26, 3), (23, 26, 2), (23, 26, 2), (23, 26, 1)], start=13
    ):
        px(img, al, y, C[0])
        for x in range(al + 1, ar):
            px(img, x, y, C[col])
        px(img, ar, y, C[0])
    hline(img, 22, 24, 12, C[0])

    # Front teal legs connecting broad seat down to the two curved wooden runners
    for y in range(23, 27):
        px(img, 8, y, C[0])
        px(img, 9, y, C[4 if y < 25 else 3])
        px(img, 10, y, C[0])

        px(img, 23, y, C[0])
        px(img, 24, y, C[2 if y < 25 else 1])
        px(img, 25, y, C[0])
    hline(img, 8, 10, 27, C[0])
    hline(img, 23, 25, 27, C[0])

    return img


def draw_round_biscuit(img, cx, cy, rx, ry):
    CK = PAL["orange"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            nx = (x - cx) / float(rx + 0.35)
            ny = (y - cy) / float(ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.64:
                    px(img, x, y, CK[0 if ny > 0 or nx > 0.3 else 1])
                else:
                    if nx + ny < -0.35:
                        c = CK[5]
                    elif nx + ny < 0.35:
                        c = CK[4]
                    else:
                        c = CK[3]
                    px(img, x, y, c)
    # Crisp biscuit docker pinholes
    px(img, cx - 1, cy, CK[2])
    px(img, cx + 1, cy - 1, CK[1])


def build_galleon_jar():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["blue"]
    W = PAL["white"]
    S = PAL["asphalt"]

    # Soft stepped opaque contact shadow beneath flat keel and leaning sail lid
    hline(img, 5, 30, 28, S[1])
    hline(img, 4, 30, 29, S[1])
    hline(img, 6, 29, 30, S[1])
    hline(img, 6, 19, 29, S[0])
    hline(img, 22, 29, 29, S[0])

    # 1. Back rim and dark open-top interior of the hull-shaped blue biscuit jar (3/4 top-down)
    # Raised aft stern back rim (x=17..22, y=7..9) & midships far gunwale (x=3..17, y=8..10)
    hline(img, 18, 21, 7, B[0])
    px(img, 17, 8, B[0])
    hline(img, 18, 21, 8, B[4])
    px(img, 22, 8, B[0])

    hline(img, 5, 17, 8, B[0])
    px(img, 3, 9, B[0])
    px(img, 4, 9, B[0])
    hline(img, 5, 14, 9, B[5])
    hline(img, 15, 21, 9, B[4])
    px(img, 22, 9, B[0])

    # Pointed left bowsprit / prow peak (x=1..4, y=9..12)
    px(img, 1, 10, B[0])
    px(img, 2, 9, B[0])
    px(img, 2, 10, B[5])
    px(img, 3, 10, B[5])
    px(img, 4, 10, B[4])
    px(img, 1, 11, B[0])
    px(img, 2, 11, B[4])

    # Deep dark ceramic jar cavity (y=10..15) behind the biscuits
    for y in range(10, 16):
        hline(img, 3, 21, y, B[0 if y <= 12 else 1])
        px(img, 22, y, B[0])

    # 2. Round golden biscuits piled inside and peeking through the open top
    draw_round_biscuit(img, 7, 10, 2, 2)
    draw_round_biscuit(img, 16, 9, 3, 2)
    draw_round_biscuit(img, 11, 8, 3, 2)
    draw_round_biscuit(img, 9, 12, 3, 2)
    draw_round_biscuit(img, 14, 12, 3, 2)

    # 3. Front gunwale rim & curved galleon hull body overlapping lower biscuit edges
    # Front rim curve: high at left prow (y=11..12) & right stern (y=11..12), dipping across waist (y=14..15)
    front_rim_y = {
        2: 11, 3: 12, 4: 13, 5: 13, 6: 14, 7: 14, 8: 14, 9: 15, 10: 15, 11: 15,
        12: 15, 13: 15, 14: 15, 15: 14, 16: 14, 17: 14, 18: 13, 19: 12, 20: 12, 21: 11, 22: 11,
    }
    hull_bounds = {
        11: (1, 22),
        12: (2, 22),
        13: (2, 22),
        14: (3, 22),
        15: (3, 22),
        16: (3, 21),
        17: (4, 21),
        18: (4, 21),
        19: (4, 21),
        20: (5, 20),
        21: (5, 20),
        22: (5, 20),
        23: (6, 19),
        24: (6, 19),
        25: (6, 19),
    }

    for x, ry in front_rim_y.items():
        # Inner dark edge separating rim from biscuits
        if 4 <= x <= 20:
            px(img, x, ry - 1, B[0])
        # Glossy 3/4 front ceramic lip
        px(img, x, ry, B[5 if x <= 14 else 4])

    for y in range(12, 26):
        xl, xr = hull_bounds[y]
        for x in range(xl, xr + 1):
            ry = front_rim_y.get(x, 11)
            if y < ry:
                continue
            if x == xl or x == xr:
                px(img, x, y, B[0])
            elif y == ry:
                px(img, x, y, B[5 if x <= 14 else 4])
            else:
                # Curved ceramic hull shading (top-left highlight, dark stern shadow next to leaning lid)
                if y == 25:
                    c = B[1]
                elif x >= 18:
                    c = B[1]
                elif x >= 15 or y >= 23:
                    c = B[2]
                elif x <= 8 and y <= 18:
                    c = B[5 if (x <= 6 and y <= 16) else 4]
                elif x <= 12 and y <= 20:
                    c = B[4 if x <= 9 else 3]
                else:
                    c = B[3]
                px(img, x, y, c)

    # Ensure continuous bow cutwater & stern outlines
    for y in range(11, 25):
        xl, xr = hull_bounds[y]
        nxl, nxr = hull_bounds[y + 1]
        if nxl > xl:
            hline(img, xl, nxl, y, B[0])
        if nxr < xr:
            hline(img, nxr, xr, y, B[0])

    # Molded galleon strake (planking rib) curving across the blue ceramic hull
    for x in range(5, 19):
        sy = 20 if 8 <= x <= 15 else 19
        px(img, x, sy, B[4 if x <= 12 else 3])
        px(img, x, sy + 1, B[1])

    # Three molded round ceramic galleon portholes along the upper hull waist
    for px_c in (7, 12, 16):
        py_c = 17 if px_c != 12 else 18
        px(img, px_c, py_c - 1, B[2])
        px(img, px_c - 1, py_c, B[2])
        px(img, px_c, py_c, B[1])
        px(img, px_c + 1, py_c, B[4 if px_c < 16 else 3])
        px(img, px_c, py_c + 1, B[5 if px_c == 7 else 4])

    # 4. Flat horizontal keel base at bottom of hull (x=5..19, y=26..28)
    px(img, 5, 26, B[0])
    hline(img, 6, 12, 26, B[4])
    hline(img, 13, 18, 26, B[3])
    px(img, 19, 26, B[0])

    px(img, 5, 27, B[0])
    hline(img, 6, 11, 27, B[3])
    hline(img, 12, 16, 27, B[2])
    hline(img, 17, 18, 27, B[1])
    px(img, 19, 27, B[0])

    hline(img, 5, 19, 28, B[0])

    # Cast shadow on right flank of blue hull where white sail lid leans against it
    for y in range(13, 25):
        hx = hull_bounds[y][1] - 1
        px(img, hx, y, B[0 if y >= 18 else 1])

    # 5. White sail-shaped ceramic lid leaning beside the jar (x=19..30, y=5..28)
    # Top mast-finial lid knob (x=21..23, y=5..7)
    hline(img, 21, 23, 5, W[0])
    px(img, 20, 6, W[0])
    px(img, 21, 6, W[6])
    px(img, 22, 6, W[5])
    px(img, 23, 6, W[3])
    px(img, 24, 6, W[0])
    px(img, 21, 7, W[0])
    px(img, 22, 7, W[4])
    px(img, 23, 7, W[0])

    # Two-tier billowing square-rigged galleon sail silhouette leaning down-right + flanged lid base
    sail_rows = {
        8: (20, 26),
        9: (20, 27),
        10: (19, 28),
        11: (19, 28),
        12: (19, 29),
        13: (19, 29),
        14: (19, 29),
        15: (20, 29),
        16: (20, 28),  # Mid-sail yardarm reef tuck
        17: (20, 29),
        18: (20, 30),
        19: (20, 30),
        20: (20, 30),
        21: (21, 30),
        22: (21, 30),
        23: (21, 30),
        24: (21, 29),
        25: (20, 30),  # Flanged ceramic lid base rim
        26: (20, 30),
        27: (21, 30),
        28: (21, 29),
    }

    for y, (xl, xr) in sail_rows.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or y == 8
                or y == 28
                or (y - 1 in sail_rows and (x < sail_rows[y - 1][0] or x > sail_rows[y - 1][1]))
                or (y + 1 in sail_rows and (x < sail_rows[y + 1][0] or x > sail_rows[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, W[0])
            else:
                if y == 9:
                    # Sculpted upper yardarm spar ridge
                    c = W[6 if x <= 24 else 4]
                elif y == 16:
                    # Sculpted mid-yardarm reef shadow crease
                    c = W[2 if x >= 24 else 3]
                elif y == 17:
                    c = W[6 if x <= 25 else 4]
                elif y == 25:
                    # Flanged lid rim top bevel catching light
                    c = W[6 if x <= 25 else 5]
                elif y == 26:
                    c = W[4 if x <= 25 else 3]
                elif y == 27:
                    c = W[2 if x <= 25 else 1]
                else:
                    # Billowing wind-filled ceramic sail curvature
                    rel = (x - xl) / float(max(1, xr - xl))
                    if rel < 0.38 and y not in (15, 24):
                        c = W[6]
                    elif rel < 0.65:
                        c = W[5]
                    elif rel < 0.82:
                        c = W[4 if y < 22 else 3]
                    else:
                        c = W[2]
                px(img, x, y, c)

    # Subtle vertical sail seam / wind crease lines for unmistakable sail read
    for sy in range(10, 15):
        px(img, 24, sy, W[4])
    for sy in range(18, 24):
        px(img, 25, sy, W[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-reef-divers-flipper-rack", (32, 48), build_flipper_rack()),
        ("fa-conch-back-rocker", (32, 32), build_conch_rocker()),
        ("fa-galleon-cookie-jar", (32, 32), build_galleon_jar()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()