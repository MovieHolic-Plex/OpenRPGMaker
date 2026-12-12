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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in P.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def draw_book(img, x1, x2, y_top, y_bot, ramp, band_color=None, page_shade=5):
    # 3/4 top page surface
    for x in range(x1, x2 + 1):
        top_c = P["cream"][page_shade] if x < x2 else P["cream"][max(2, page_shade - 1)]
        px(img, x, y_top, top_c)
    # Vertical book spine
    for y in range(y_top + 1, y_bot + 1):
        for x in range(x1, x2 + 1):
            if x == x1:
                c = ramp[4] if y < y_bot else ramp[3]
            elif x == x2:
                c = ramp[1]
            else:
                c = ramp[3] if y < y_bot else ramp[2]
            px(img, x, y, c)
    if band_color is not None and y_top + 2 < y_bot:
        for x in range(x1, max(x1, x2 - 1) + 1):
            px(img, x, y_top + 2, band_color)


def build_cutwater_bookcase():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow at foot of bookcase
    hline(img, 3, 28, 45, P["pavement"][0])
    hline(img, 4, 27, 45, P["ink"][0])
    hline(img, 6, 25, 46, P["pavement"][0])
    hline(img, 9, 22, 46, P["ink"][0])

    # 2. Boat-bow outer contour & 3/4 top-down hull hood geometry
    # Distance d from center (d=0 -> x=15,16; d=11 -> x=4,27)
    y_back_by_d = {
        0: 2,
        1: 3,
        2: 3,
        3: 4,
        4: 4,
        5: 5,
        6: 6,
        7: 7,
        8: 8,
        9: 9,
        10: 11,
        11: 13,
    }
    # Front gunwale arch shifted down by 9px to expose 3/4 top-down curved boat-bow hood
    y_front_by_d = {d: yb + 9 for d, yb in y_back_by_d.items()}

    # Fill darkwood interior back wall inside bookcase cavity first
    for d in range(0, 9):
        xl = 15 - d
        xr = 16 + d
        yc = y_front_by_d[d] + 2
        for x in (xl, xr):
            for y in range(yc, 42):
                # Subtle vertical plank grooves on dark wood interior backing
                if x % 4 == 0:
                    c = P["darkwood"][0]
                elif x < 16:
                    c = P["darkwood"][1]
                else:
                    c = P["darkwood"][2]
                px(img, x, y, c)

    # 3. Draw 3/4 top-down sloped boat-bow hull roof (wood clinker planks + teal hull strake)
    for d in range(0, 12):
        xl = 15 - d
        xr = 16 + d
        yb = y_back_by_d[d]
        yf = y_front_by_d[d]

        # Left slope (lit from top-left)
        for y in range(yb, yf):
            rel = y - yb
            if y == yb or d == 11:
                c = P["wood"][0]
            elif rel in (1, 2):
                c = P["cedar"][5] if d <= 6 else P["cedar"][4]
            elif rel == 3:
                c = P["wood"][3]
            elif rel in (4, 5):
                c = P["teal"][4] if d <= 6 else P["teal"][3]
            elif rel == 6:
                c = P["teal"][2]
            elif rel == 7:
                c = P["wood"][2]
            else:
                c = P["cedar"][6] if d <= 5 else P["cedar"][5]
            px(img, xl, y, c)

        # Right slope (shaded away from top-left light)
        for y in range(yb, yf):
            rel = y - yb
            if y == yb or d == 11:
                c = P["wood"][0]
            elif rel in (1, 2):
                c = P["wood"][4] if d <= 5 else P["wood"][3]
            elif rel == 3:
                c = P["wood"][1]
            elif rel in (4, 5):
                c = P["teal"][2] if d <= 5 else P["teal"][1]
            elif rel == 6:
                c = P["teal"][0]
            elif rel == 7:
                c = P["wood"][1]
            else:
                c = P["cedar"][4] if d <= 4 else P["wood"][4]
            px(img, xr, y, c)

        # Front arched wooden gunwale molding (2px thick) + under-arch shadow
        px(img, xl, yf, P["wood"][0] if d == 11 else P["cedar"][5])
        px(img, xl, yf + 1, P["wood"][0] if d == 11 else P["wood"][5])
        px(img, xr, yf, P["wood"][0] if d == 11 else P["wood"][4])
        px(img, xr, yf + 1, P["wood"][0] if d == 11 else P["wood"][2])
        if d <= 8:
            px(img, xl, yf + 2, P["darkwood"][0])
            px(img, xr, yf + 2, P["darkwood"][0])

    # Clean outer contour along upper sloped boat hull
    for y in range(2, 14):
        row_xs = [x for x in range(32) if img.getpixel((x, y))[3] == 255]
        if row_xs:
            px(img, min(row_xs), y, P["wood"][0])
            px(img, max(row_xs), y, P["wood"][0])

    # Central raised wooden keel / stem-post spine on top plane + brass bow cutwater cap
    px(img, 15, 2, P["wood"][0])
    px(img, 16, 2, P["wood"][0])
    for y in range(3, 9):
        px(img, 15, y, P["cedar"][6] if y < 7 else P["cedar"][5])
        px(img, 16, y, P["wood"][4] if y < 7 else P["wood"][3])

    # Brass bow cutwater bracket at front peak (y=9..12)
    px(img, 15, 9, P["yellow"][4])
    px(img, 16, 9, P["yellow"][2])
    px(img, 14, 10, P["yellow"][0])
    px(img, 15, 10, P["yellow"][5])
    px(img, 16, 10, P["yellow"][3])
    px(img, 17, 10, P["yellow"][0])
    px(img, 14, 11, P["yellow"][0])
    px(img, 15, 11, P["yellow"][4])
    px(img, 16, 11, P["yellow"][2])
    px(img, 17, 11, P["yellow"][0])
    px(img, 15, 12, P["yellow"][0])
    px(img, 16, 12, P["yellow"][0])

    # 4. Vertical wooden boat-frame side pillars (x=4..6 left, x=25..27 right)
    for y in range(18, 42):
        if y >= y_front_by_d[11]:
            px(img, 4, y, P["wood"][0])
            px(img, 27, y, P["wood"][0])
        if y >= y_front_by_d[10]:
            px(img, 5, y, P["cedar"][4] if y not in (27, 35) else P["wood"][3])
            px(img, 26, y, P["wood"][2] if y not in (27, 35) else P["wood"][1])
        if y >= y_front_by_d[9]:
            px(img, 6, y, P["wood"][4])
            px(img, 25, y, P["wood"][3])

    # 5. Straight horizontal wooden shelves & rows of colorful book spines
    def draw_shelf_board(y_top):
        for x in range(7, 25):
            top_c = P["cedar"][3] if x < 16 else P["wood"][4]
            front_c = P["cedar"][5] if x < 14 else (P["cedar"][4] if x < 20 else P["wood"][3])
            px(img, x, y_top, top_c)
            px(img, x, y_top + 1, front_c)
            if y_top + 2 < 42:
                px(img, x, y_top + 2, P["darkwood"][0])

    # Shelf 1 (upper arch horizontal shelf at y=20..21)
    draw_shelf_board(20)
    draw_book(img, 10, 11, 16, 19, P["blue"], page_shade=4)
    draw_book(img, 12, 13, 15, 19, P["red"], P["yellow"][4], page_shade=5)
    draw_book(img, 14, 15, 14, 19, P["green"], page_shade=5)
    draw_book(img, 16, 17, 15, 19, P["yellow"], P["orange"][2], page_shade=5)
    draw_book(img, 18, 19, 15, 19, P["orange"], page_shade=4)
    draw_book(img, 20, 21, 16, 19, P["pink"], page_shade=4)

    # Shelf 2 (mid-upper full straight horizontal shelf at y=28..29)
    draw_shelf_board(28)
    draw_book(img, 7, 8, 23, 27, P["red"], P["yellow"][4], page_shade=5)
    draw_book(img, 9, 10, 24, 27, P["blue"], page_shade=4)
    draw_book(img, 11, 13, 23, 27, P["green"], P["yellow"][4], page_shade=5)
    draw_book(img, 14, 15, 24, 27, P["yellow"], page_shade=5)
    draw_book(img, 16, 17, 23, 27, P["navy"], P["coolwhite"][4], page_shade=4)
    draw_book(img, 18, 19, 23, 27, P["orange"], page_shade=5)
    draw_book(img, 20, 21, 24, 27, P["maple"], P["yellow"][3], page_shade=4)
    draw_book(img, 22, 23, 23, 27, P["teal"], page_shade=3)

    # Shelf 3 (mid-lower full straight horizontal shelf at y=35..36)
    draw_shelf_board(35)
    draw_book(img, 7, 9, 30, 34, P["navy"], P["yellow"][4], page_shade=5)
    draw_book(img, 10, 11, 31, 34, P["orange"], page_shade=4)
    draw_book(img, 12, 13, 30, 34, P["teal"], P["cream"][4], page_shade=5)
    draw_book(img, 14, 15, 30, 34, P["red"], page_shade=5)
    # 1px natural gap at x=16 exposing darkwood back & shelf top
    draw_book(img, 17, 18, 31, 34, P["yellow"], page_shade=4)
    draw_book(img, 19, 21, 30, 34, P["maple"], P["yellow"][3], page_shade=4)
    # Leaning green book on right end (x=22..24)
    px(img, 22, 31, P["cream"][4])
    px(img, 23, 31, P["cream"][3])
    px(img, 22, 32, P["green"][4])
    px(img, 23, 32, P["green"][2])
    px(img, 22, 33, P["green"][4])
    px(img, 23, 33, P["green"][3])
    px(img, 24, 33, P["green"][1])
    px(img, 23, 34, P["green"][3])
    px(img, 24, 34, P["green"][1])

    # Shelf 4 (bottom shelf books resting behind protruding 3/4 plinth ledge at y=42)
    draw_book(img, 7, 8, 37, 41, P["green"], page_shade=4)
    draw_book(img, 9, 11, 37, 41, P["red"], P["yellow"][4], page_shade=5)
    draw_book(img, 12, 13, 38, 41, P["blue"], page_shade=4)
    draw_book(img, 14, 15, 37, 41, P["yellow"], P["orange"][2], page_shade=5)
    draw_book(img, 16, 17, 38, 41, P["pink"], page_shade=4)
    draw_book(img, 18, 19, 37, 41, P["navy"], page_shade=4)
    # Two horizontally stacked books at bottom-right (x=20..24, y=38..41)
    hline(img, 20, 23, 38, P["cream"][4])
    hline(img, 20, 22, 39, P["orange"][4])
    px(img, 23, 39, P["cream"][3])
    px(img, 24, 39, P["orange"][2])
    hline(img, 20, 23, 40, P["blue"][4])
    px(img, 24, 40, P["cream"][3])
    hline(img, 20, 23, 41, P["blue"][2])
    px(img, 24, 41, P["blue"][1])

    # 6. Sturdy protruding wooden plinth base (3/4 top ledge at y=42, front face y=43..44)
    px(img, 3, 42, P["wood"][0])
    px(img, 28, 42, P["wood"][0])
    for x in range(4, 28):
        ledge_c = P["cedar"][5] if x < 13 else (P["cedar"][4] if x < 21 else P["wood"][4])
        px(img, x, 42, ledge_c)

    for y in (43, 44):
        px(img, 3, y, P["wood"][0])
        px(img, 28, y, P["wood"][0])
        for x in range(4, 28):
            if y == 43:
                c = P["wood"][5] if x < 15 else (P["wood"][4] if x < 22 else P["wood"][3])
            else:
                c = P["wood"][3] if x < 15 else P["wood"][2]
            px(img, x, y, c)

    # Brass corner rivets on plinth
    px(img, 5, 43, P["yellow"][4])
    px(img, 26, 43, P["yellow"][3])

    # Bracket feet & bottom wood outline at y=44..45
    hline(img, 10, 21, 44, P["wood"][0])
    hline(img, 3, 9, 45, P["wood"][0])
    hline(img, 22, 28, 45, P["wood"][0])

    return img


def build_salvaged_trophy_cup():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the sandy base
    hline(img, 7, 24, 30, P["pavement"][0])
    hline(img, 10, 21, 30, P["ink"][0])
    hline(img, 5, 26, 29, P["pavement"][0])

    # 2. 3/4 Top-Down Sandy Mound Base (y=21..29, x=3..28)
    sand_spans = {
        21: (11, 20),
        22: (8, 23),
        23: (6, 25),
        24: (4, 27),
        25: (3, 28),
        26: (3, 28),
        27: (4, 27),
        28: (6, 25),
        29: (9, 22),
    }
    for y, (x1, x2) in sand_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (21, 29)
                or x in (x1, x2)
                or (y - 1 in sand_spans and (x < sand_spans[y - 1][0] or x > sand_spans[y - 1][1]))
                or (y + 1 in sand_spans and (x < sand_spans[y + 1][0] or x > sand_spans[y + 1][1]))
            )
            if is_border:
                c = P["straw"][0] if (y <= 24 and x <= 14) else P["soil"][0]
            else:
                # Cast shadow of trophy cup on right half of sand
                if 19 <= x <= 25 and 23 <= y <= 26:
                    c = P["cream"][1] if x <= 22 else P["straw"][2]
                elif y <= 24 and x <= 13:
                    c = P["cream"][5]
                elif y <= 26 and x <= 18:
                    c = P["cream"][4]
                elif y <= 27 and x <= 22:
                    c = P["cream"][3]
                else:
                    c = P["straw"][3] if (x + y) % 2 == 0 else P["cream"][2]
            px(img, x, y, c)

    # Subtle sand grain texture & sunlit crest highlights
    for gx, gy, gc in [
        (7, 24, P["cream"][6]),
        (9, 25, P["cream"][6]),
        (14, 27, P["cream"][5]),
        (6, 26, P["cream"][3]),
        (17, 27, P["straw"][2]),
        (24, 26, P["straw"][1]),
    ]:
        px(img, gx, gy, gc)

    # Tiny secondary snippet of washed-up green seaweed on right sand
    px(img, 23, 26, P["foliage"][0])
    px(img, 24, 26, P["foliage"][3])
    px(img, 25, 26, P["foliage"][2])
    px(img, 24, 27, P["foliage"][0])

    # 3. Two Open-Loop Tarnished Silver Handles (clear transparent interiors)
    # Left handle (lit from top-left)
    hline(img, 4, 6, 6, P["steel"][0])
    px(img, 3, 7, P["steel"][0])
    px(img, 4, 7, P["coolwhite"][5])
    px(img, 5, 7, P["steel"][6])
    px(img, 6, 7, P["steel"][5])
    px(img, 7, 7, P["steel"][4])
    px(img, 7, 8, P["steel"][0])

    for y, core_c in [(8, P["coolwhite"][5]), (9, P["steel"][6]), (10, P["steel"][5]), (11, P["steel"][5])]:
        px(img, 2, y, P["steel"][0])
        px(img, 3, y, core_c)
        px(img, 4, y, P["steel"][0])

    for y, core_c in [(12, P["steel"][5]), (13, P["steel"][4])]:
        px(img, 3, y, P["steel"][0])
        px(img, 4, y, core_c)
        px(img, 5, y, P["steel"][0])

    px(img, 4, 14, P["steel"][0])
    px(img, 5, 14, P["steel"][4])
    hline(img, 6, 9, 14, P["steel"][0])
    px(img, 5, 15, P["steel"][0])
    hline(img, 6, 9, 15, P["steel"][4])
    hline(img, 6, 9, 16, P["steel"][0])

    # Right handle (shaded, open transparent loop x=23..26, y=8..13)
    hline(img, 25, 27, 6, P["steel"][0])
    px(img, 24, 7, P["steel"][3])
    px(img, 25, 7, P["steel"][4])
    px(img, 26, 7, P["steel"][5])
    px(img, 27, 7, P["steel"][3])
    px(img, 28, 7, P["steel"][0])
    px(img, 24, 8, P["steel"][0])

    for y, core_c in [(8, P["steel"][4]), (9, P["steel"][3]), (10, P["steel"][3]), (11, P["steel"][2])]:
        px(img, 27, y, P["steel"][0])
        px(img, 28, y, core_c)
        px(img, 29, y, P["steel"][0])

    for y in (12, 13):
        px(img, 26, y, P["steel"][0])
        px(img, 27, y, P["steel"][2])
        px(img, 28, y, P["steel"][0])

    hline(img, 22, 25, 14, P["steel"][0])
    px(img, 26, 14, P["steel"][2])
    px(img, 27, 14, P["steel"][0])
    hline(img, 22, 25, 15, P["steel"][2])
    px(img, 26, 15, P["steel"][0])
    hline(img, 22, 25, 16, P["steel"][0])

    # 4. Upright Trophy Pedestal Foot & Pinched Chalice Stem (y=19..25)
    # Foot buried slightly in sand (y=22..25)
    foot_rows = {
        22: (12, 19),
        23: (10, 21),
        24: (10, 21),
        25: (12, 19),
    }
    for y, (x1, x2) in foot_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or (y == 25 and 13 <= x <= 18):
                c = P["steel"][0]
            elif y == 22:
                # 3/4 top collar of pedestal foot
                c = P["coolwhite"][4] if x <= 14 else (P["steel"][4] if x <= 16 else P["steel"][2])
            else:
                if x <= 12:
                    c = P["steel"][5]
                elif x <= 14:
                    c = P["coolwhite"][4] if y == 23 else P["steel"][5]
                elif x <= 16:
                    c = P["steel"][3]
                elif x <= 18:
                    c = P["ibushi"][3]
                else:
                    c = P["steel"][1]
            px(img, x, y, c)

    # Lap a couple grains of warm beach sand slightly over front foot edge so it sits IN the sand
    px(img, 15, 25, P["cream"][4])
    px(img, 16, 25, P["cream"][3])
    px(img, 19, 25, P["cream"][3])
    px(img, 20, 24, P["cream"][2])

    # Stem neck & decorative knop (y=19..21)
    # y=21 lower stem
    for x, c in [(13, P["steel"][0]), (14, P["steel"][5]), (15, P["steel"][4]), (16, P["ibushi"][3]), (17, P["steel"][1]), (18, P["steel"][0])]:
        px(img, x, 21, c)
    # y=20 round knop ring
    for x, c in [
        (12, P["steel"][0]),
        (13, P["coolwhite"][5]),
        (14, P["steel"][5]),
        (15, P["steel"][4]),
        (16, P["steel"][3]),
        (17, P["steel"][2]),
        (18, P["steel"][1]),
        (19, P["steel"][0]),
    ]:
        px(img, x, 20, c)
    # y=19 pinched upper stem waist
    for x, c in [(13, P["steel"][0]), (14, P["steel"][4]), (15, P["steel"][3]), (16, P["steel"][2]), (17, P["steel"][1]), (18, P["steel"][0])]:
        px(img, x, 19, c)

    # 5. Tarnished Silver Bowl Body (y=8..18)
    bowl_spans = {
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (10, 21),
        15: (10, 21),
        16: (11, 20),
        17: (12, 19),
        18: (13, 18),
    }
    for y, (x1, x2) in bowl_spans.items():
        w = x2 - x1
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c = P["steel"][0]
            elif y == 18 and x in (x1 + 1, x2 - 1):
                c = P["steel"][0]
            else:
                t = (x - x1) / float(w)
                if t < 0.16:
                    c = P["steel"][4]
                elif t < 0.34:
                    c = P["coolwhite"][5] if y <= 13 else P["steel"][6]
                elif t < 0.50:
                    c = P["steel"][5]
                elif t < 0.68:
                    c = P["steel"][4] if (x + y) % 3 != 0 else P["ibushi"][4]
                elif t < 0.84:
                    c = P["steel"][2] if y % 2 == 0 else P["ibushi"][2]
                else:
                    c = P["steel"][1]
            px(img, x, y, c)

    # Tarnish patina, small salvaged dent crease, and faint engraved shield emblem on bowl
    px(img, 14, 11, P["steel"][6])
    px(img, 15, 11, P["ibushi"][3])
    px(img, 14, 12, P["ibushi"][4])
    px(img, 15, 12, P["ibushi"][3])
    # Small weathered dent & greenish marine tarnish on lower bowl
    px(img, 15, 15, P["steel"][1])
    px(img, 16, 15, P["steel"][5])
    px(img, 16, 16, P["midori"][2])
    px(img, 17, 16, P["midori"][1])

    # 6. 3/4 Top-Down Elliptical Open Cup Mouth & Hollow Interior (y=2..9)
    rim_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (9, 22),
        5: (8, 23),
        6: (8, 23),
        7: (8, 23),
        8: (8, 23),
    }
    for y, (x1, x2) in rim_spans.items():
        for x in range(x1, x2 + 1):
            if y == 2 or x in (x1, x2):
                px(img, x, y, P["steel"][0])
            elif y == 3:
                if x in (10, 11, 20, 21):
                    px(img, x, y, P["steel"][0] if x in (10, 21) else P["steel"][5])
                else:
                    px(img, x, y, P["steel"][5] if x < 16 else P["steel"][4])
            elif y in (4, 5, 6, 7):
                # Rolled rim left/right thickness
                if x == x1 + 1:
                    px(img, x, y, P["coolwhite"][5] if y >= 5 else P["steel"][5])
                elif x == x2 - 1:
                    px(img, x, y, P["steel"][3])
                elif y == 7 and x in (10, 21):
                    px(img, x, y, P["coolwhite"][5] if x == 10 else P["steel"][4])
                else:
                    # Concave hollow interior (shadow on inside-left, lit on inside-right)
                    if x <= 12:
                        ic = P["steel"][1]
                    elif x <= 15:
                        ic = P["steel"][2]
                    elif x <= 18:
                        ic = P["steel"][3]
                    elif x <= 20:
                        ic = P["steel"][4]
                    else:
                        ic = P["steel"][5]
                    px(img, x, y, ic)

    # Gleaming front lip of elliptical rim across y=8 & under-rim groove at y=9
    for x in range(9, 23):
        if x <= 10:
            rc = P["steel"][5]
        elif x <= 13:
            rc = P["coolwhite"][5]
        elif x <= 16:
            rc = P["steel"][6]
        elif x <= 19:
            rc = P["steel"][5]
        else:
            rc = P["steel"][3]
        px(img, x, 8, rc)

    for x in range(10, 22):
        if x <= 14:
            px(img, x, 9, P["steel"][3])
        elif x <= 18:
            px(img, x, 9, P["ibushi"][3])
        else:
            px(img, x, 9, P["steel"][2])

    # 7. Wet Green Seaweed Draped Over Upper-Right Rim & Bowl Side
    seaweed_pixels = [
        (19, 6, P["foliage"][1]),
        (18, 7, P["foliage"][0]),
        (19, 7, P["foliage"][3]),
        (20, 7, P["foliage"][2]),
        (19, 8, P["foliage"][0]),
        (20, 8, P["foliage"][5]),
        (21, 8, P["foliage"][3]),
        (19, 9, P["foliage"][0]),
        (20, 9, P["foliage"][4]),
        (21, 9, P["foliage"][2]),
        (18, 10, P["foliage"][0]),
        (19, 10, P["foliage"][5]),
        (20, 10, P["foliage"][3]),
        (21, 10, P["foliage"][0]),
        (18, 11, P["foliage"][0]),
        (19, 11, P["foliage"][4]),
        (20, 11, P["foliage"][2]),
        (21, 11, P["foliage"][0]),
        (17, 12, P["foliage"][0]),
        (18, 12, P["foliage"][3]),
        (19, 12, P["foliage"][1]),
        (20, 12, P["foliage"][4]),
        (21, 12, P["foliage"][0]),
        (17, 13, P["foliage"][2]),
        (18, 13, P["foliage"][0]),
        (20, 13, P["foliage"][3]),
        (21, 13, P["foliage"][2]),
        (22, 13, P["foliage"][0]),
        (20, 14, P["foliage"][0]),
        (21, 14, P["foliage"][3]),
        (22, 14, P["foliage"][0]),
        (21, 15, P["foliage"][0]),
    ]
    for sx, sy, sc in seaweed_pixels:
        px(img, sx, sy, sc)

    # 8. Small Ribbed Coral-Orange Scallop Shell Stuck to Lower-Left Foot/Base (x=8..13, y=20..24)
    hline(img, 10, 12, 20, P["brick"][0])
    px(img, 9, 21, P["brick"][0])
    px(img, 10, 21, P["orange"][5])
    px(img, 11, 21, P["orange"][4])
    px(img, 12, 21, P["orange"][3])
    px(img, 13, 21, P["brick"][0])

    px(img, 8, 22, P["brick"][0])
    px(img, 9, 22, P["orange"][5])
    px(img, 10, 22, P["orange"][3])
    px(img, 11, 22, P["orange"][4])
    px(img, 12, 22, P["brick"][4])
    px(img, 13, 22, P["brick"][0])

    px(img, 9, 23, P["brick"][0])
    px(img, 10, 23, P["orange"][4])
    px(img, 11, 23, P["orange"][3])
    px(img, 12, 23, P["brick"][3])
    px(img, 13, 23, P["brick"][0])

    hline(img, 10, 12, 24, P["brick"][0])
    px(img, 11, 25, P["straw"][2])
    px(img, 12, 25, P["straw"][1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cutwater-bookcase", (32, 48), build_cutwater_bookcase()),
        ("fa-salvaged-trophy-cup", (32, 32), build_salvaged_trophy_cup()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()