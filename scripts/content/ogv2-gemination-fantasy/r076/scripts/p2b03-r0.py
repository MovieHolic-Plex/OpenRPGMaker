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
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def clear_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (0, 0, 0, 0))


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect_fill(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_blanket_pannier():
    """fa-lodge-blanket-pannier: 32x32 px.
    One deep square saddle pannier stands upright, with a folded green plaid
    blanket over half its mouth and two wide mounting loops projecting from the back.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    navy = PAL["navy"]
    midori = PAL["midori"]
    yellow = PAL["yellow"]

    # Soft opaque contact shadow underneath
    hline(img, 5, 26, 30, ink[0])
    hline(img, 7, 24, 30, darkwood[0])
    hline(img, 4, 27, 29, darkwood[0])
    px(img, 4, 29, ink[0])
    px(img, 27, 29, ink[0])

    # Two wide mounting loops projecting from the back edge (y=1..5)
    for lx in (6, 18):
        hline(img, lx + 1, lx + 6, 1, wood[0])
        px(img, lx, 2, wood[0])
        px(img, lx + 1, 2, wood[6])
        px(img, lx + 2, 2, wood[6])
        px(img, lx + 3, 2, wood[5])
        px(img, lx + 4, 2, wood[5])
        px(img, lx + 5, 2, wood[4])
        px(img, lx + 6, 2, wood[3])
        px(img, lx + 7, 2, wood[0])
        for ly in (3, 4):
            px(img, lx, ly, wood[0])
            px(img, lx + 1, ly, wood[5])
            px(img, lx + 2, ly, wood[1])
            clear_px(img, lx + 3, ly)
            clear_px(img, lx + 4, ly)
            px(img, lx + 5, ly, wood[1])
            px(img, lx + 6, ly, wood[3])
            px(img, lx + 7, ly, wood[0])
        # Base of loop joining the back rim at y=5
        px(img, lx, 5, wood[0])
        px(img, lx + 1, 5, wood[4])
        px(img, lx + 2, 5, wood[2])
        px(img, lx + 5, 5, wood[2])
        px(img, lx + 6, 5, wood[3])
        px(img, lx + 7, 5, wood[0])

    # Deep square leather pannier body (x=4..27, y=5..28)
    # Outer silhouette outline in cha[0]
    hline(img, 5, 26, 5, cha[0])
    vline(img, 4, 6, 27, cha[0])
    vline(img, 27, 6, 27, cha[0])
    hline(img, 5, 26, 28, cha[0])
    px(img, 5, 27, cha[0])
    px(img, 26, 27, cha[0])

    # Top plane / open left half of mouth (x=5..15, y=6..13)
    hline(img, 5, 15, 6, cha[6])
    px(img, 5, 6, cha[7])
    hline(img, 12, 15, 6, cha[5])
    # Brass mounting rivets connecting left loop through back leather lip
    px(img, 7, 6, yellow[4])
    px(img, 12, 6, yellow[3])

    vline(img, 5, 7, 12, cha[6])
    vline(img, 6, 7, 11, cha[4])

    # Deep interior cavity of open left mouth (x=7..14, y=7..11)
    rect_fill(img, 7, 7, 14, 11, darkwood[1])
    hline(img, 7, 13, 7, darkwood[3])
    hline(img, 7, 11, 8, darkwood[2])
    vline(img, 7, 8, 11, darkwood[2])
    # Interior rivet backs & deep right shadow under blanket edge
    px(img, 7, 7, yellow[2])
    px(img, 12, 7, yellow[1])
    rect_fill(img, 12, 9, 14, 11, darkwood[0])
    vline(img, 14, 7, 11, darkwood[0])

    # Front lip of uncovered mouth (y=12..13, x=5..14)
    hline(img, 5, 11, 12, cha[6])
    hline(img, 12, 13, 12, cha[5])
    px(img, 14, 12, cha[3])
    hline(img, 5, 13, 13, cha[2])
    px(img, 5, 13, cha[4])
    px(img, 14, 13, cha[1])

    # Front face of square leather pannier (x=5..26, y=14..27)
    for y in range(14, 28):
        for x in range(5, 27):
            if (x == 5 and y == 27) or (x == 26 and y == 27):
                continue
            d = (x - 5) + (y - 14)
            if d < 9:
                col = cha[5]
            elif d < 18:
                col = cha[4]
            elif d < 27:
                col = cha[3]
            else:
                col = cha[2]
            px(img, x, y, col)

    # Top-left vertical highlight bevel & saddle stitching along left/right seams
    vline(img, 5, 14, 23, cha[6])
    for sy in range(15, 25, 2):
        px(img, 7, sy, cha[7])
        px(img, 7, sy + 1, cha[2])
    for sy in range(21, 26, 2):
        px(img, 24, sy, cha[5])
        px(img, 24, sy + 1, cha[1])

    # Recessed front panel border crease
    hline(img, 8, 13, 15, cha[3])
    hline(img, 8, 23, 26, cha[1])

    # Reinforced dark-leather bottom corner bumpers
    rect_fill(img, 5, 24, 8, 27, wood[3])
    hline(img, 5, 8, 24, wood[4])
    vline(img, 8, 24, 27, wood[1])
    px(img, 5, 27, wood[0])
    px(img, 6, 26, yellow[4])

    rect_fill(img, 23, 24, 26, 27, wood[2])
    hline(img, 23, 26, 24, wood[3])
    vline(img, 23, 24, 27, wood[1])
    px(img, 26, 27, wood[0])
    px(img, 25, 26, yellow[3])

    # Horizontal harness cinch strap & brass buckle across lower front
    hline(img, 5, 26, 22, wood[1])
    hline(img, 5, 13, 23, wood[4])
    hline(img, 14, 21, 23, wood[3])
    hline(img, 22, 26, 23, wood[2])
    hline(img, 5, 26, 24, wood[0])

    # Brass buckle on cinch strap (x=9..12, y=21..25)
    rect_fill(img, 9, 21, 12, 25, yellow[3])
    hline(img, 9, 11, 21, yellow[5])
    vline(img, 9, 21, 24, yellow[4])
    hline(img, 9, 12, 25, yellow[0])
    vline(img, 12, 22, 25, yellow[1])
    px(img, 10, 23, wood[2])
    px(img, 11, 23, yellow[5])

    # Cast shadow from overhanging folded blanket onto front leather
    vline(img, 14, 14, 21, cha[1])
    hline(img, 15, 26, 21, cha[1])
    hline(img, 15, 26, 22, wood[0])

    # Folded green plaid blanket draped over right half of mouth (x=15..28, y=5..20)
    # Outline in green[0]
    hline(img, 16, 26, 5, green[0])
    px(img, 15, 6, green[0])
    px(img, 27, 6, green[0])
    vline(img, 15, 6, 19, green[0])
    vline(img, 28, 7, 19, green[0])
    px(img, 15, 20, green[0])
    hline(img, 16, 27, 20, green[0])

    # Base wool fill: top plane (y=6..11) and front drape (y=12..19)
    for y in range(6, 20):
        for x in range(16, 28):
            if y == 6 and x == 27:
                continue
            if y <= 10:
                col = green[4] if x <= 18 else (green[3] if x <= 25 else green[2])
            elif y == 11:
                # Top-to-front rounded fold highlight over pannier rim
                col = green[4] if x <= 25 else green[3]
            else:
                col = green[3] if x == 16 else (green[2] if x <= 25 else green[1])
            px(img, x, y, col)

    # Plaid tartan cross-bands (navy warp/weft + bright overcheck threads)
    for y in range(6, 20):
        for x in range(16, 28):
            if y == 6 and x == 27:
                continue
            in_v_navy = x in (19, 20, 25)
            in_h_navy = y in (8, 14)
            if in_v_navy and in_h_navy:
                px(img, x, y, navy[2] if y <= 11 else navy[1])
            elif in_v_navy or in_h_navy:
                if y == 11:
                    px(img, x, y, navy[4] if x < 25 else navy[3])
                elif y <= 10:
                    px(img, x, y, navy[3])
                else:
                    px(img, x, y, navy[2] if x < 26 else navy[1])

    # Fine tartan overcheck lines (x=22 vertical, y=9 and y=16 horizontal)
    for y in range(6, 20):
        if y == 11:
            px(img, 22, y, green[5])
        elif y <= 10:
            px(img, 22, y, foliage[5])
        else:
            px(img, 22, y, foliage[4])

    for x in range(16, 28):
        if not (x == 27):
            px(img, x, 9, foliage[5] if x <= 24 else midori[4])
        px(img, x, 16, foliage[4] if x <= 25 else green[1])

    # Warm gold plaid intersection knots
    for gx, gy in ((19, 9), (22, 9), (19, 16), (22, 16)):
        px(img, gx, gy, yellow[4] if gy == 9 else yellow[3])

    # Folded blanket double-layer crease near bottom & left rolled fold edge
    hline(img, 16, 27, 17, green[0])
    hline(img, 16, 24, 17, green[1])
    hline(img, 16, 25, 18, green[3])
    px(img, 19, 18, navy[3])
    px(img, 20, 18, navy[3])
    px(img, 25, 18, navy[2])
    px(img, 22, 18, foliage[5])
    vline(img, 16, 7, 11, green[4])
    px(img, 16, 11, green[5])

    return img


def draw_canoe_cradle_shelf():
    """fa-lodge-canoe-cradle-shelf: 48x32 px.
    Two curved red canoe sideboards form the ends of a low firewood rack,
    with split birch logs lying crosswise and their pale bark facing front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    white = PAL["white"]
    cream = PAL["cream"]
    stone = PAL["stone"]
    yellow = PAL["yellow"]

    # Contact shadows under left/right canoe cradle feet and low rack span
    hline(img, 4, 12, 30, ink[0])
    hline(img, 5, 11, 29, darkwood[0])
    hline(img, 35, 43, 30, ink[0])
    hline(img, 36, 42, 29, darkwood[0])
    hline(img, 12, 35, 29, ink[0])
    hline(img, 10, 37, 28, darkwood[0])

    # Low wooden stretcher rail connecting the two canoe ends (y=25..27)
    hline(img, 8, 39, 25, wood[0])
    hline(img, 8, 11, 26, wood[2])
    hline(img, 12, 28, 26, wood[4])
    hline(img, 29, 36, 26, wood[3])
    hline(img, 37, 39, 26, wood[2])
    hline(img, 8, 39, 27, wood[0])

    # Back/inner concave cradle halves of the two canoe sideboards (3/4 depth)
    # Left back sheer tip & inner cedar ribs (x=6..11, y=3..12)
    hline(img, 7, 10, 3, cedar[0])
    hline(img, 7, 10, 4, cedar[5])
    px(img, 6, 4, cedar[0])
    px(img, 11, 4, cedar[0])
    px(img, 8, 4, yellow[4])  # brass deck tack
    rect_fill(img, 6, 5, 10, 12, cedar[3])
    vline(img, 6, 5, 8, maple[0])
    vline(img, 11, 5, 12, cedar[0])
    vline(img, 8, 5, 10, cedar[4])  # inner canoe rib
    vline(img, 10, 5, 10, cedar[2])

    # Right back sheer tip & visible concave cedar-ribbed interior (x=36..41, y=3..13)
    hline(img, 37, 40, 3, cedar[0])
    hline(img, 37, 40, 4, cedar[5])
    px(img, 36, 4, cedar[0])
    px(img, 41, 4, cedar[0])
    px(img, 39, 4, yellow[3])
    rect_fill(img, 37, 5, 41, 13, cedar[3])
    vline(img, 36, 5, 13, cedar[0])
    vline(img, 41, 5, 8, maple[0])
    vline(img, 38, 5, 12, cedar[4])  # inner canoe rib lit from top-left
    vline(img, 40, 6, 12, cedar[5])

    # Split birch logs lying crosswise (x=9..38, y=5..24)
    # 1) Back-top birch log (y=5..8, bark-up top plane)
    hline(img, 9, 38, 5, stone[0])
    hline(img, 9, 28, 6, white[6])
    hline(img, 29, 38, 6, white[5])
    hline(img, 9, 25, 7, white[5])
    hline(img, 26, 38, 7, white[4])
    px(img, 9, 6, white[3])
    px(img, 38, 6, white[3])
    # Bark lenticels on back-top log
    hline(img, 14, 16, 6, stone[1])
    hline(img, 22, 24, 7, wood[1])
    hline(img, 31, 33, 6, stone[1])
    hline(img, 9, 38, 8, stone[1])

    # 2) Front-top SPLIT birch log (y=9..13): angled split inner wood top + front bark rim
    hline(img, 9, 24, 9, cream[6])
    hline(img, 25, 38, 9, cream[5])
    hline(img, 9, 26, 10, cedar[6])
    hline(img, 27, 38, 10, cream[4])
    # Longitudinal split heartwood grain streaks proving logs are split
    hline(img, 13, 19, 10, cedar[4])
    hline(img, 22, 29, 9, cedar[5])
    hline(img, 28, 35, 10, cedar[4])
    hline(img, 9, 38, 11, cedar[4])
    hline(img, 15, 25, 11, cream[3])
    # Pale birch bark rounding onto front-top edge (y=12..13)
    hline(img, 9, 27, 12, white[6])
    hline(img, 28, 38, 12, white[5])
    px(img, 18, 12, cream[5])
    px(img, 31, 12, cream[4])
    hline(img, 14, 15, 12, wood[1])
    hline(img, 25, 27, 12, stone[1])
    hline(img, 9, 38, 13, stone[0])
    hline(img, 12, 21, 13, stone[1])

    # 3) Upper-front split birch log (y=14..19) - pale bark facing front
    hline(img, 9, 26, 14, white[6])
    hline(img, 27, 38, 14, white[5])
    hline(img, 9, 28, 15, white[5])
    hline(img, 29, 38, 15, white[4])
    hline(img, 9, 24, 16, white[5])
    hline(img, 25, 38, 16, white[4])
    hline(img, 9, 26, 17, white[3])
    hline(img, 27, 38, 17, white[2])
    hline(img, 9, 38, 18, white[1])
    # Sharp split bottom wood edge visible along middle of half-log
    hline(img, 16, 31, 18, cedar[4])
    hline(img, 20, 27, 18, cream[4])
    # End shadows near canoe sideboards
    for rx in (9, 10, 37, 38):
        px(img, rx, 14, white[3])
        px(img, rx, 15, white[2])
        px(img, rx, 16, white[2])
        px(img, rx, 17, white[1])
    # Papery bark curls & dark horizontal birch lenticels
    hline(img, 17, 19, 15, cream[5])
    hline(img, 31, 33, 16, cream[4])
    hline(img, 12, 14, 15, wood[0])
    hline(img, 20, 21, 16, stone[1])
    hline(img, 24, 26, 15, wood[0])
    px(img, 27, 15, stone[1])
    hline(img, 33, 35, 15, wood[1])
    hline(img, 15, 16, 17, stone[1])
    hline(img, 28, 30, 17, wood[1])
    # Birch branch eye-scar
    px(img, 18, 16, wood[0])
    px(img, 19, 16, wood[2])
    hline(img, 9, 38, 19, stone[0])

    # 4) Lower-front split birch log (y=20..24) - pale bark facing front
    hline(img, 9, 24, 20, white[5])
    hline(img, 25, 38, 20, white[4])
    # Slight angled split-wood sliver along left-top edge of lower log
    hline(img, 11, 17, 20, cream[5])
    hline(img, 12, 15, 20, cedar[5])
    hline(img, 9, 25, 21, white[4])
    hline(img, 26, 38, 21, white[3])
    hline(img, 9, 23, 22, white[4])
    hline(img, 24, 38, 22, white[3])
    hline(img, 9, 25, 23, white[2])
    hline(img, 26, 38, 23, white[1])
    hline(img, 9, 38, 24, white[0])
    for rx in (9, 10, 37, 38):
        px(img, rx, 20, white[2])
        px(img, rx, 21, white[2])
        px(img, rx, 22, white[1])
        px(img, rx, 23, white[0])
    # Birch bark markings on lower log
    hline(img, 26, 28, 21, cream[4])
    hline(img, 13, 15, 22, wood[0])
    hline(img, 18, 20, 21, stone[1])
    hline(img, 22, 24, 22, wood[1])
    hline(img, 29, 31, 22, wood[0])
    hline(img, 34, 35, 21, stone[1])
    px(img, 16, 23, stone[1])
    px(img, 27, 23, stone[1])

    # Curved Red Canoe Sideboard - LEFT END (x=2..9, y=6..28)
    # Profile of curved canoe hull: bows out to x=2 at mid-height, curves into rocker foot
    left_outer_x = {
        7: 4, 8: 3, 9: 3, 10: 3, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2,
        16: 2, 17: 2, 18: 2, 19: 2, 20: 3, 21: 3, 22: 3, 23: 4,
        24: 4, 25: 4, 26: 5,
    }
    left_inner_x = {
        7: 7, 8: 8, 9: 9, 10: 9, 11: 9, 12: 9, 13: 9, 14: 9, 15: 9,
        16: 9, 17: 9, 18: 9, 19: 9, 20: 9, 21: 9, 22: 9, 23: 9,
        24: 9, 25: 9, 26: 9,
    }
    # Curved tan cedar gunwale dipping from back (6,5) to front upturned bow tip (3..6, 7..8)
    px(img, 5, 6, cedar[0])
    px(img, 6, 6, cedar[5])
    px(img, 7, 6, cedar[4])
    px(img, 8, 6, cedar[0])

    for y in range(7, 27):
        x0 = left_outer_x[y]
        x1 = left_inner_x[y]
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, maple[0])
            elif y == 7:
                px(img, x, y, cedar[6] if x <= 5 else cedar[5])
            elif y == 8:
                px(img, x, y, cedar[5] if x <= 6 else cedar[4])
            elif y == 9:
                # Gold/cedar canoe sheer trim band under gunwale
                px(img, x, y, cream[5] if x <= 5 else cedar[4])
            else:
                # Curved red painted canoe hull with plank shading
                if x == x0 + 1 and y <= 20:
                    col = red[5] if 11 <= y <= 16 else red[4]
                elif x <= x0 + 3 and y <= 22:
                    col = red[3]
                elif y <= 23:
                    col = red[2]
                else:
                    col = red[1]
                # Horizontal canoe plank rib lines
                if y in (13, 17, 21) and x > x0 + 1:
                    col = red[2] if col in (red[4], red[3]) else maple[1]
                px(img, x, y, col)

    # Top outline & brass bow tack on upturned front canoe tip
    hline(img, 4, 7, 6, cedar[0])
    px(img, 6, 6, cedar[5])
    px(img, 5, 7, yellow[4])
    # Brass stem band along front canoe nose curve
    for sy in range(10, 20, 3):
        px(img, left_outer_x[sy] + 1, sy, yellow[3])
    # Left wooden cradle base block (x=4..10, y=27..28)
    hline(img, 4, 10, 27, wood[0])
    hline(img, 5, 9, 27, cedar[4])
    hline(img, 4, 10, 28, wood[0])
    hline(img, 5, 9, 28, wood[3])

    # Curved Red Canoe Sideboard - RIGHT END (x=38..45, y=6..28)
    right_inner_x = {
        7: 40, 8: 39, 9: 38, 10: 38, 11: 38, 12: 38, 13: 38, 14: 38, 15: 38,
        16: 38, 17: 38, 18: 38, 19: 38, 20: 38, 21: 38, 22: 38, 23: 38,
        24: 38, 25: 38, 26: 38,
    }
    right_outer_x = {
        7: 43, 8: 44, 9: 44, 10: 44, 11: 45, 12: 45, 13: 45, 14: 45, 15: 45,
        16: 45, 17: 45, 18: 45, 19: 45, 20: 44, 21: 44, 22: 44, 23: 43,
        24: 43, 25: 43, 26: 42,
    }
    hline(img, 40, 43, 6, cedar[0])
    px(img, 41, 6, cedar[4])

    for y in range(7, 27):
        x0 = right_inner_x[y]
        x1 = right_outer_x[y]
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, maple[0])
            elif y == 7:
                px(img, x, y, cedar[5] if x <= 41 else cedar[4])
            elif y == 8:
                px(img, x, y, cedar[4] if x <= 41 else cedar[3])
            elif y == 9:
                px(img, x, y, cream[4] if x <= 41 else cedar[3])
            else:
                # Top-left lit: inner-left cheek brighter, outer-right hull curve shaded
                if x <= x0 + 2 and y <= 19:
                    col = red[4] if y <= 15 else red[3]
                elif x <= x1 - 2 and y <= 22:
                    col = red[3] if y <= 18 else red[2]
                else:
                    col = red[1] if y >= 21 or x == x1 - 1 else red[2]
                if y in (13, 17, 21) and x < x1 - 1:
                    col = red[2] if col in (red[4], red[3]) else maple[1]
                px(img, x, y, col)

    px(img, 42, 7, yellow[3])
    # Right wooden cradle base block (x=37..43, y=27..28)
    hline(img, 37, 43, 27, wood[0])
    hline(img, 38, 42, 27, cedar[3])
    hline(img, 37, 43, 28, wood[0])
    hline(img, 38, 42, 28, wood[2])

    return img


def draw_syrup_sled():
    """fa-lodge-syrup-sled: 32x16 px.
    Three amber maple-sugar bricks sit under a broad cream strap on a short
    wooden sled, with one chipped brick corner above the upturned front runners.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    steel = PAL["steel"]

    # Soft opaque contact shadow underneath the sled runners (y=15)
    hline(img, 2, 26, 15, darkwood[0])
    px(img, 2, 15, ink[0])
    px(img, 3, 15, ink[0])
    px(img, 25, 15, ink[0])
    px(img, 26, 15, ink[0])

    # Back upturned runner visible in 3/4 view at front-right (x=26..29, y=4..8)
    px(img, 26, 8, wood[4])
    px(img, 27, 7, cedar[4])
    px(img, 27, 6, wood[0])
    px(img, 28, 6, cedar[5])
    px(img, 28, 5, cedar[5])
    px(img, 27, 5, wood[0])
    px(img, 28, 4, wood[0])
    px(img, 29, 5, wood[0])

    # Short wooden sled deck (x=1..26, y=8..11)
    # Visible rear-left slatted top plane (x=1..3, y=8..9)
    px(img, 1, 8, wood[0])
    px(img, 2, 8, wood[0])
    px(img, 3, 8, cedar[5])
    px(img, 1, 9, wood[0])
    px(img, 2, 9, cedar[5])
    px(img, 3, 9, cedar[4])
    # Visible front-right deck nose (x=24..26, y=8..9)
    px(img, 25, 8, wood[0])
    px(img, 24, 9, cedar[4])
    px(img, 25, 9, wood[4])
    px(img, 26, 9, wood[0])

    # Front edge of wooden sled deck (y=10..11)
    px(img, 1, 10, wood[0])
    hline(img, 2, 8, 10, cedar[4])
    hline(img, 9, 17, 10, wood[5])
    hline(img, 18, 25, 10, wood[4])
    px(img, 26, 10, wood[0])
    for notch_x in (6, 11, 17, 22):
        px(img, notch_x, 10, wood[2])
    hline(img, 2, 25, 11, wood[0])

    # Three wooden stanchion risers at y=12 (with open daylight gaps between them)
    for sx, col in ((3, wood[4]), (12, wood[3]), (21, wood[3])):
        px(img, sx, 12, wood[0])
        px(img, sx + 1, 12, col)

    # Bottom sled runner + steel runner shoe (x=1..25, y=13..14)
    px(img, 1, 13, wood[0])
    hline(img, 2, 6, 13, cedar[4])
    hline(img, 7, 18, 13, wood[5])
    hline(img, 19, 25, 13, wood[4])

    hline(img, 2, 25, 14, steel[1])
    px(img, 2, 14, steel[0])
    px(img, 25, 14, steel[0])
    hline(img, 4, 8, 14, steel[3])
    hline(img, 14, 18, 14, steel[3])

    # Upturned front runner curling up on the right (x=26..30, y=6..13)
    px(img, 26, 12, wood[4])
    px(img, 26, 13, steel[1])
    px(img, 27, 13, steel[0])

    px(img, 27, 11, cedar[4])
    px(img, 27, 12, wood[2])
    px(img, 28, 12, wood[0])

    px(img, 28, 10, cedar[4])
    px(img, 28, 11, wood[3])
    px(img, 29, 11, wood[0])

    px(img, 29, 8, cedar[5])
    px(img, 29, 9, wood[4])
    px(img, 29, 10, wood[2])
    px(img, 30, 10, wood[0])

    px(img, 30, 7, cedar[5])
    px(img, 30, 8, wood[3])
    px(img, 30, 9, wood[0])
    px(img, 30, 6, wood[0])
    px(img, 29, 6, wood[0])

    # 3/4 crossbar joining the two upturned front runners
    px(img, 28, 7, wood[2])
    px(img, 29, 7, cedar[5])
    px(img, 28, 8, wood[0])

    # Three amber maple-sugar bricks (Brick 1: x=4..9, Brick 2: x=11..16, Brick 3: x=18..23)
    brick_spans = [(4, 9), (11, 16), (18, 23)]
    vline(img, 3, 2, 9, orange[0])
    vline(img, 10, 2, 9, orange[0])
    vline(img, 17, 2, 9, orange[0])
    vline(img, 24, 4, 9, orange[0])

    for bx0, bx1 in brick_spans:
        hline(img, bx0, bx1, 1, orange[0])
        # Top plane of amber brick (y=2..3)
        for x in range(bx0, bx1 + 1):
            px(img, x, 2, orange[5] if x <= bx0 + 2 else orange[4])
            px(img, x, 3, orange[4] if x <= bx0 + 3 else orange[3])
        # Front face of amber brick visible below strap (y=8..9)
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                px(img, x, 8, orange[4])
            elif x <= bx1 - 1:
                px(img, x, 8, orange[3])
            else:
                px(img, x, 8, orange[2])
            px(img, x, 9, orange[1] if x < bx1 else orange[0])
        # Molded sugar-loaf dimple accent
        px(img, bx0 + 2, 8, orange[4])
        px(img, bx0 + 3, 9, orange[2])

    # Broad cream strap running across all three bricks (y=4..7) & tying down ends
    hline(img, 3, 23, 4, cream[0])
    for x in range(3, 24):
        if x in (10, 17):
            # Subtle tension dip across brick seams
            px(img, x, 5, cream[4])
            px(img, x, 6, cream[2])
        else:
            px(img, x, 5, cream[6] if x <= 15 else cream[5])
            px(img, x, 6, cream[4] if x <= 18 else cream[3])
    hline(img, 3, 23, 7, cream[0])

    # Brass cinch buckle on center of broad cream strap (x=13..14, y=4..7)
    px(img, 13, 4, yellow[2])
    px(img, 14, 4, yellow[2])
    px(img, 13, 5, yellow[5])
    px(img, 14, 5, yellow[4])
    px(img, 13, 6, yellow[4])
    px(img, 14, 6, yellow[2])
    px(img, 13, 7, yellow[0])
    px(img, 14, 7, yellow[0])

    # Left & right vertical strap tie-downs anchoring to sled deck
    vline(img, 2, 5, 9, cream[0])
    vline(img, 3, 5, 9, cream[5])
    px(img, 3, 8, cream[4])
    px(img, 3, 9, cream[3])
    px(img, 3, 10, yellow[3])  # deck tie-down rivet

    vline(img, 24, 5, 9, cream[3])
    px(img, 24, 5, cream[4])
    vline(img, 25, 5, 9, cream[0])
    px(img, 24, 10, yellow[3])

    # Chipped brick corner on Brick 3 directly above the upturned front runners (x=20..24, y=1..4)
    for cx, cy in ((21, 1), (22, 1), (23, 1), (24, 1), (23, 2), (24, 2), (24, 3)):
        clear_px(img, cx, cy)

    # Jagged dark amber fracture outline
    px(img, 20, 1, orange[0])
    px(img, 20, 2, orange[0])
    px(img, 22, 2, orange[0])
    px(img, 23, 3, orange[0])
    px(img, 24, 4, orange[0])

    # Sparkling crystalline pale maple-sugar interior facet
    px(img, 21, 2, yellow[5])
    px(img, 20, 3, yellow[5])
    px(img, 21, 3, orange[5])
    px(img, 22, 3, yellow[5])
    px(img, 21, 4, yellow[4])
    px(img, 22, 4, orange[5])
    px(img, 23, 4, yellow[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-blanket-pannier", 32, 32, draw_blanket_pannier()),
        ("fa-lodge-canoe-cradle-shelf", 48, 32, draw_canoe_cradle_shelf()),
        ("fa-lodge-syrup-sled", 32, 16, draw_syrup_sled()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()