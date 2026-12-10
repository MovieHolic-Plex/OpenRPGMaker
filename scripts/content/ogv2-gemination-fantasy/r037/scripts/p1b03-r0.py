import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(int(x0), int(x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(int(y0), int(y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        hline(img, x0, x1, y, color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.01, rx)
            dy = (y - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def line_px(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_birch_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    birch = PAL["cream"]       # pale birch wood
    bark = PAL["wood"]         # dark birch lenticels & deep wood outline
    red = PAL["red"]           # red leather folds
    copper = PAL["orange"]     # copper nozzle
    shadow = PAL["ink"][0]     # opaque soft ground contact shadow
    shadow2 = PAL["pavement"][0]

    # Ground contact shadow underneath the bellows (opaque pixels)
    hline(img, 4, 29, 14, shadow2)
    hline(img, 6, 27, 15, shadow)
    hline(img, 2, 7, 13, shadow2)
    hline(img, 23, 30, 12, shadow2)

    # Back/lower birch grip (spread upward-left in 3/4 view)
    # Grip 1 (top-left handle, angled slightly up)
    draw.polygon([(1, 2), (7, 3), (8, 5), (2, 5)], fill=birch[4])
    hline(img, 2, 6, 2, birch[0])
    put(img, 1, 3, birch[0])
    put(img, 1, 4, birch[0])
    hline(img, 2, 7, 3, birch[5])
    put(img, 3, 3, birch[6])
    hline(img, 2, 7, 4, birch[3])
    hline(img, 2, 7, 5, bark[1])  # front thickness of upper handle
    put(img, 4, 3, bark[2])       # birch bark fleck

    # Lower leather hinge / dark rear pocket between spread grips
    rect(img, 6, 6, 9, 10, red[1])
    vline(img, 5, 7, 9, red[0])

    # Lower/front birch grip (spread downward-left toward viewer)
    draw.polygon([(1, 10), (8, 8), (9, 11), (2, 13)], fill=birch[4])
    line_px(img, 1, 10, 7, 8, birch[0])
    line_px(img, 2, 10, 8, 9, birch[5])
    put(img, 3, 10, birch[6])
    line_px(img, 2, 11, 8, 10, birch[3])
    line_px(img, 2, 12, 8, 11, birch[1])
    line_px(img, 2, 13, 8, 12, bark[1])  # bottom front edge
    put(img, 1, 11, birch[0])
    put(img, 1, 12, bark[0])
    put(img, 5, 10, bark[2])  # birch bark mark

    # Red leather folds facing forward (front vertical face between top & bottom boards)
    # Teardrop footprint spans x=8..23; front folds visible at y=8..13
    fold_top =    [8, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9]
    fold_bottom = [12, 13, 13, 14, 14, 14, 14, 14, 13, 13, 13, 12, 12, 11, 11, 10]
    for i, x in enumerate(range(8, 24)):
        yt = fold_top[i]
        yb = fold_bottom[i]
        for y in range(yt, yb + 1):
            # Accordion pleats (alternating lit ridges and deep creases)
            rel = y - yt
            if y == yb:
                c = red[0]
            elif rel % 2 == 1:
                c = red[4] if x < 17 else red[3]
            else:
                c = red[1] if x > 14 else red[2]
            put(img, x, y, c)
    # Bright red leather highlights on forward-facing fold crests
    hline(img, 10, 15, 9, red[4])
    put(img, 11, 9, red[5])
    put(img, 13, 9, red[5])
    hline(img, 10, 16, 11, red[4])
    put(img, 12, 11, red[5])
    hline(img, 11, 15, 13, red[3])
    # Bottom wooden board lip peeking under the leather folds
    hline(img, 9, 17, 14, bark[1])
    hline(img, 18, 21, 13, bark[1])
    hline(img, 10, 16, 13, red[1])

    # Broad teardrop top birch paddle (3/4 top plane clearly visible: ~40% height, y=2..9)
    top_y0 = [4, 3, 2, 2, 2, 2, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]
    top_y1 = [8, 8, 9, 9, 9, 9, 9, 9, 8, 8, 8, 8, 7, 7, 7, 7]
    for i, x in enumerate(range(8, 24)):
        y0 = top_y0[i]
        y1 = top_y1[i]
        for y in range(y0, y1 + 1):
            if y == y0:
                c = birch[0]  # dark cream/birch outline on back edge
            elif y == y1:
                c = birch[1]  # front rim bevel of top board
            elif y == y0 + 1:
                c = birch[6] if 10 <= x <= 16 else birch[5]
            elif y == y1 - 1:
                c = birch[3] if x > 16 else birch[4]
            else:
                c = birch[5] if x < 15 else birch[4]
            put(img, x, y, c)

    # Left shoulder outline of teardrop paddle
    vline(img, 8, 4, 7, birch[0])
    put(img, 8, 8, birch[1])

    # Characteristic birch bark horizontal lenticels & air valve hole on top board
    hline(img, 11, 12, 4, bark[3])
    hline(img, 16, 18, 5, bark[3])
    put(img, 14, 7, birch[2])
    # Brass/copper tack studs along paddle edge & leather collar
    for tx, ty in [(10, 7), (13, 8), (16, 8), (19, 7)]:
        put(img, tx, ty, copper[3])
    # Center breather valve on top plane
    put(img, 14, 5, bark[1])
    put(img, 15, 5, bark[2])

    # Leather collar binding before copper nozzle (x=23..24)
    vline(img, 23, 6, 10, red[0])
    vline(img, 24, 6, 10, red[2])
    put(img, 24, 7, red[4])

    # Blunt copper nozzle at right end (x=25..30, y=6..11)
    # Flared ferrule + stout blunt cylindrical snout
    vline(img, 25, 5, 11, copper[0])
    put(img, 25, 6, copper[4])
    put(img, 25, 7, copper[5])
    put(img, 25, 8, copper[3])
    put(img, 25, 9, copper[2])
    put(img, 25, 10, copper[1])

    for x in range(26, 30):
        put(img, x, 6, copper[0])   # top outline
        put(img, x, 7, copper[5] if x < 28 else copper[4])  # top-left highlight
        put(img, x, 8, copper[3])   # mid copper body
        put(img, x, 9, copper[2])   # lower shade
        put(img, x, 10, copper[1])  # deep shade
        put(img, x, 11, copper[0])  # bottom outline

    # Blunt copper tip face & dark bore opening at x=30
    vline(img, 30, 7, 10, copper[0])
    put(img, 30, 8, copper[1])
    put(img, 29, 8, copper[4])
    put(img, 29, 9, copper[1])

    return img


def draw_sock_tree():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]         # forked branch stick & bark
    birch = PAL["cedar"]       # split-log pale heartwood top plane
    wool = PAL["kinari"]       # thick off-white/warm wool socks
    wool_s = PAL["white"]      # crisp highlights & ribbing
    red = PAL["red"]           # red heels (and toe/cuff trim accents)
    shadow = PAL["ink"][0]
    shadow2 = PAL["pavement"][0]

    # Contact shadow under split-log foot (y=27..30)
    ellipse_fill(img, 16, 28, 12, 2, shadow2)
    ellipse_fill(img, 16, 29, 10, 1, shadow)

    # Split-log foot lying flat on ground (x=5..26, y=22..29)
    # 3/4 view: flat split heartwood top face (split log flat side up OR half-round up with split face/end grain)
    # Half-log resting flat on ground with split flat top / rounded bark sides & split end grain:
    # Let's make a chunky split-log base: flat split-wood top deck (y=22..25) + thick bark front & end grain!
    # Top plane of split log (x=6..25, y=22..25)
    for y in range(22, 26):
        for x in range(6, 26):
            if (x == 6 or x == 25) and (y == 22 or y == 25):
                continue
            if y == 22:
                c = wood[0]
            elif x == 6:
                c = wood[0]
            elif x == 25:
                c = wood[0]
            elif y == 23:
                c = birch[6] if x < 18 else birch[5]
            elif y == 24:
                c = birch[5] if x < 16 else birch[4]
            else:
                c = birch[3]
            put(img, x, y, c)
    # Wood grain lines & split crack on top plane of split-log foot
    hline(img, 8, 13, 24, birch[4])
    hline(img, 18, 23, 23, birch[4])
    hline(img, 7, 10, 25, wood[3])
    hline(img, 21, 24, 24, wood[2])

    # Front bark & split end-grain face of the log foot (y=26..29)
    for y in range(26, 30):
        for x in range(6, 26):
            if y == 29 and (x < 8 or x > 23):
                continue
            if y == 29 or x == 6 or x == 25:
                c = wood[0]
            elif x < 10:
                # Left end-grain cut face (semi-circular split log cross-section)
                c = birch[4] if y == 26 else (birch[3] if y == 27 else birch[2])
            else:
                # Rough dark bark front face
                if y == 26:
                    c = wood[3] if (x % 3 != 0) else wood[2]
                elif y == 27:
                    c = wood[2] if (x % 4 != 0) else wood[1]
                else:
                    c = wood[1]
            put(img, x, y, c)
    # End-grain ring detail on left cut face (x=7..9, y=25..28)
    vline(img, 10, 25, 28, wood[1])
    put(img, 8, 26, birch[5])
    put(img, 8, 27, birch[2])
    put(img, 7, 25, birch[5])

    # Socket hole & wooden wedge where forked stick stands in the split-log foot
    hline(img, 14, 18, 24, wood[0])
    hline(img, 13, 18, 25, wood[1])

    # Short forked stick trunk rising from (15..17, 24) up to fork crotch at y=16
    for y in range(15, 25):
        put(img, 14, y, wood[0])
        put(img, 15, y, wood[5] if y < 21 else wood[4])
        put(img, 16, y, wood[3])
        put(img, 17, y, wood[2] if y < 20 else wood[1])
        put(img, 18, y, wood[0])
    # Small bark knot on trunk
    put(img, 16, 20, wood[1])
    put(img, 15, 19, wood[6])

    # Fork crotch (y=13..16) splitting left to x=11 and right to x=21
    # Left branch segment visible below left sock cuff (from (15,16) to (11,13))
    for step in range(5):
        bx = 14 - step
        by = 16 - (step * 3) // 4
        put(img, bx - 1, by, wood[0])
        put(img, bx, by - 1, wood[5])
        put(img, bx, by, wood[4])
        put(img, bx + 1, by + 1, wood[1])
        put(img, bx, by + 1, wood[0])

    # Right branch segment visible below right sock cuff (from (17,16) to (21,13))
    for step in range(5):
        bx = 17 + step
        by = 16 - (step * 3) // 4
        put(img, bx + 1, by, wood[0])
        put(img, bx, by - 1, wood[4])
        put(img, bx, by, wood[3])
        put(img, bx - 1, by + 1, wood[1])
        put(img, bx, by + 1, wood[0])

    # Center V-notch outline at fork
    put(img, 15, 14, wood[0])
    put(img, 16, 14, wood[0])
    put(img, 16, 15, wood[4])

    # LEFT THICK WOOL SOCK pulled upside-down over left branch tip!
    # Toe rounded at top-left/top (around x=8..13, y=2..6), foot tube angled down-right,
    # RED HEEL jutting out strongly on the LEFT side (x=2..6, y=7..12),
    # ribbed ankle cuff hanging down around the branch at x=7..13, y=13..18.
    left_sock_mask = set()
    # Upper foot / toe dome pulled over branch tip (3/4 top dome clearly visible)
    for y in range(2, 16):
        for x in range(4, 14):
            # Rounded toe cap at top (x=7..13, y=2..7)
            in_toe = ((x - 9.5) / 3.8) ** 2 + ((y - 5.2) / 3.5) ** 2 <= 1.0
            # Ankle tube descending to cuff (x=6..12, y=7..16)
            in_leg = (6 <= x <= 12) and (7 <= y <= 16)
            # Bulging heel pocket on outer left (x=2..7, y=7..12)
            in_heel = ((x - 5.0) / 3.2) ** 2 + ((y - 9.5) / 2.8) ** 2 <= 1.0
            if in_toe or in_leg or in_heel:
                left_sock_mask.add((x, y))
    # Flared ribbed wool cuff at bottom of left sock (y=15..17, x=6..13)
    for y in range(15, 18):
        for x in range(6, 13):
            if y == 17 and (x == 6 or x == 12):
                continue
            left_sock_mask.add((x, y))

    for (x, y) in left_sock_mask:
        is_edge = any((x + dx, y + dy) not in left_sock_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        # Check if pixel belongs to the jutting LEFT RED HEEL (x <= 6 and 7 <= y <= 12, curved patch)
        heel_dist = ((x - 4.3) / 3.0) ** 2 + ((y - 9.5) / 2.7) ** 2
        is_heel = heel_dist <= 1.0 and x <= 6
        # Optional subtle red toe-tip stripe or keep pure thick wool + bold red heel so red heels read unmistakably!
        if is_heel:
            if is_edge:
                c = red[0]
            elif y <= 8 and x <= 5:
                c = red[5]
            elif y <= 9:
                c = red[4]
            elif y <= 11 and x >= 4:
                c = red[3]
            else:
                c = red[2]
        else:
            if is_edge:
                c = wool[0]
            else:
                # 3/4 top-left lighting on thick wool sock
                if y <= 4:
                    c = wool_s[6] if x <= 10 else wool[5]
                elif y <= 6:
                    c = wool[5] if x <= 10 else wool[4]
                elif y >= 15:
                    # Ribbed wool cuff texture (vertical knit ribs)
                    c = wool[4] if (x % 2 == 0) else wool[2]
                else:
                    if x <= 8:
                        c = wool[5]
                    elif x <= 10:
                        c = wool[4] if (x + y) % 3 != 0 else wool[3]
                    else:
                        c = wool[2]
        put(img, x, y, c)
    # Extra top highlight on rounded 3/4 top plane of left sock toe & red heel top
    put(img, 8, 3, wool_s[6])
    put(img, 9, 3, wool_s[6])
    put(img, 3, 8, red[5])
    put(img, 4, 8, red[5])
    # Dark cuff opening underside showing branch entering left sock
    hline(img, 8, 11, 17, wool[0])
    put(img, 10, 16, wood[1])

    # RIGHT THICK WOOL SOCK pulled upside-down over right branch tip!
    # Symmetrical/organic counterpart: toe dome at top (x=18..24, y=2..7),
    # RED HEEL jutting out strongly on the RIGHT side (x=25..29, y=7..12),
    # ribbed cuff hanging down at x=19..25, y=15..18.
    right_sock_mask = set()
    for y in range(2, 16):
        for x in range(18, 30):
            in_toe = ((x - 21.5) / 3.8) ** 2 + ((y - 5.2) / 3.5) ** 2 <= 1.0
            in_leg = (19 <= x <= 25) and (7 <= y <= 16)
            in_heel = ((x - 26.2) / 3.2) ** 2 + ((y - 9.5) / 2.8) ** 2 <= 1.0
            if in_toe or in_leg or in_heel:
                right_sock_mask.add((x, y))
    for y in range(15, 18):
        for x in range(19, 26):
            if y == 17 and (x == 19 or x == 25):
                continue
            right_sock_mask.add((x, y))

    for (x, y) in right_sock_mask:
        is_edge = any((x + dx, y + dy) not in right_sock_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        heel_dist = ((x - 26.9) / 3.0) ** 2 + ((y - 9.5) / 2.7) ** 2
        is_heel = heel_dist <= 1.0 and x >= 25
        if is_heel:
            if is_edge:
                c = red[0]
            elif y <= 8 and x <= 27:
                c = red[4]
            elif y <= 9:
                c = red[3]
            elif y <= 11:
                c = red[2]
            else:
                c = red[1]
        else:
            if is_edge:
                c = wool[0]
            else:
                if y <= 4:
                    c = wool_s[6] if x <= 21 else wool[5]
                elif y <= 6:
                    c = wool[5] if x <= 21 else wool[4]
                elif y >= 15:
                    # Ribbed wool cuff
                    c = wool[4] if (x % 2 == 1) else wool[2]
                else:
                    if x <= 20:
                        c = wool[5]
                    elif x <= 22:
                        c = wool[4] if (x + y) % 3 != 0 else wool[3]
                    else:
                        c = wool[2]
        put(img, x, y, c)

    put(img, 20, 3, wool_s[6])
    put(img, 21, 3, wool_s[6])
    put(img, 26, 8, red[4])
    put(img, 27, 8, red[4])
    hline(img, 20, 23, 17, wool[0])
    put(img, 21, 16, wood[1])

    return img


def draw_kettle_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ash = PAL["cream"]         # pale ash wood sled slats & runners
    ash_d = PAL["straw"]       # warm ash grain undertones
    wood_o = PAL["wood"]       # deep wood outline & struts
    copper = PAL["orange"]     # broad copper kettle
    copper_r = PAL["brick"]    # deep copper shadow undertones
    strap = PAL["darkwood"]    # dark leather strap across kettle belly
    iron = PAL["kuro"]         # forged dark handle / buckle hardware
    shadow = PAL["ink"][0]
    shadow2 = PAL["pavement"][0]

    # Ground contact shadow underneath sled runners (y=28..30)
    hline(img, 6, 40, 29, shadow2)
    hline(img, 8, 38, 30, shadow)
    hline(img, 4, 42, 26, shadow2)

    # --- BACK ASH RUNNER (3/4 depth behind deck, upturned curl on right front x=38..44) ---
    # Back runner rail at y=22..23
    hline(img, 4, 38, 22, ash[3])
    hline(img, 4, 38, 23, wood_o[1])
    # Back upturned runner tip curling up at right (x=38..43, y=15..22)
    back_curl = [(38, 22), (40, 21), (41, 20), (42, 18), (42, 16), (41, 15)]
    for i in range(len(back_curl) - 1):
        x0, y0 = back_curl[i]
        x1, y1 = back_curl[i + 1]
        line_px(img, x0, y0, x1, y1, ash[3])
        line_px(img, x0, y0 - 1, x1, y1 - 1, wood_o[0])
        line_px(img, x0 + 1, y0, x1 + 1, y1, wood_o[1])
    put(img, 40, 15, wood_o[0])
    put(img, 41, 14, wood_o[0])

    # --- LOW ASH SLED DECK (3/4 top plane clearly visible around kettle base, y=19..25, x=3..39) ---
    # Three lengthwise ash slats in 3/4 view so top plane of sled is unmistakable
    # Back slat (y=19..20)
    hline(img, 5, 37, 18, wood_o[0])
    hline(img, 4, 38, 19, ash[5])
    hline(img, 4, 38, 20, ash[4])
    # Gap/groove line between slats
    hline(img, 4, 38, 21, wood_o[2])
    # Middle slat (y=22..23)
    hline(img, 3, 39, 22, ash[5])
    hline(img, 3, 39, 23, ash[4])
    hline(img, 3, 39, 24, wood_o[2])
    # Front slat (y=24..25)
    hline(img, 2, 39, 24, ash[6])
    hline(img, 2, 39, 25, ash[4])
    hline(img, 2, 38, 26, wood_o[1])  # front edge thickness of deck
    # Left tail ends of slats & crossbars
    vline(img, 3, 19, 21, wood_o[0])
    vline(img, 2, 22, 25, wood_o[0])
    # Cross-batten beams under/across slats at x=8..10 and x=32..34
    for bx in (8, 33):
        vline(img, bx, 19, 25, ash_d[2])
        vline(img, bx + 1, 19, 25, ash[3])

    # Short vertical stanchions connecting front runner to sled deck (at x=7, 19, 32)
    for sx in (7, 19, 32):
        vline(img, sx, 26, 28, wood_o[0])
        vline(img, sx + 1, 26, 28, ash[3])
        vline(img, sx + 2, 26, 28, wood_o[1])

    # --- FRONT ASH RUNNER with bold upturned curl at right (x=2..45, y=17..29) ---
    # Horizontal runner ski along ground (x=3..38, y=28..29)
    hline(img, 3, 37, 27, wood_o[1])
    hline(img, 2, 38, 28, ash[5])
    hline(img, 3, 38, 29, wood_o[0])
    put(img, 2, 27, wood_o[0])
    put(img, 1, 27, wood_o[0])
    put(img, 2, 26, ash[4])  # slight rear heel kick

    # Upturned front runner curve rising gracefully at right (x=38..46, y=17..28)
    runner_pts = [
        (38, 28), (39, 28), (40, 27), (41, 27), (42, 26),
        (43, 25), (44, 23), (45, 21), (45, 19), (44, 18), (43, 18)
    ]
    for (rx, ry) in runner_pts:
        put(img, rx, ry, ash[5])
        put(img, rx, ry - 1, wood_o[0])
        put(img, rx + 1, ry, wood_o[0])
        put(img, rx, ry + 1, wood_o[0])
        if ry >= 21:
            put(img, rx - 1, ry, ash[6])
            put(img, rx - 1, ry - 1, wood_o[0])
    # Smooth runner curl tip & tie crossbar connecting front & back runner curls
    put(img, 43, 17, wood_o[0])
    put(img, 44, 17, wood_o[0])
    put(img, 44, 19, ash[6])
    line_px(img, 41, 16, 44, 18, ash[4])
    line_px(img, 41, 17, 43, 19, wood_o[1])

    # Contact shadow of kettle sitting on the ash sled deck
    ellipse_fill(img, 21, 23, 12, 3, wood_o[1])

    # --- BROAD COPPER KETTLE (x=9..32, y=7..24) ---
    # Squat, wide camping kettle with clearly visible 3/4 top shoulder plane & round inset lid (y=7..14)
    # and plump curved belly front face (y=14..24).
    cx, cy = 20.5, 16.5
    for y in range(8, 25):
        for x in range(9, 33):
            # Broad pear/squat-dome silhouette: wider across lower-mid belly (rx=11.5), domed shoulder top
            if y < 15:
                rx = 10.5 - ((15 - y) ** 1.5) * 0.35
            else:
                rx = 11.6 - ((y - 17.5) ** 2) * 0.14
            if rx <= 1:
                continue
            dx = abs(x - cx)
            if dx <= rx:
                put(img, x, y, copper[3])

    # Extract kettle mask for clean outline & 3/4 shading
    kettle_mask = {
        (x, y)
        for y in range(8, 25)
        for x in range(9, 33)
        if img.getpixel((x, y))[3] == 255 and 9 <= x <= 32 and y <= 24
        # only pixels drawn by kettle pass? Wait—sled pixels were already at y>=18!
    }
    # Let's compute exact geometric kettle_mask cleanly without reading existing sled pixels:
    kettle_mask = set()
    for y in range(8, 25):
        if y < 14:
            rx = 9.8 - ((14 - y) ** 1.65) * 0.36
        else:
            # Elliptical bottom rim in 3/4 perspective
            if y <= 20:
                rx = 11.4 - ((y - 17.0) ** 2) * 0.08
            else:
                # 3/4 rounded base curve (y=21..24)
                dy_b = (y - 20.0) / 4.2
                rx = 10.8 * math.sqrt(max(0.0, 1.0 - dy_b * dy_b))
        for x in range(9, 33):
            if rx > 0.5 and abs(x - cx) <= rx:
                kettle_mask.add((x, y))

    for (x, y) in kettle_mask:
        is_edge = any((x + dx, y + dy) not in kettle_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put(img, x, y, copper[0])
            continue

        # 3/4 Top shoulder plane (y=8..14) vs Belly front face (y=15..24)
        # Top shoulder ellipse boundary curves downward across front: y_rim ~ 13 + 2.2 * sqrt(1 - ((x-cx)/10.5)^2)
        norm_x = (x - cx) / 11.0
        shoulder_y = 12.2 + 2.6 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))

        if y <= shoulder_y:
            # Top plane of broad copper kettle (lit from top-left)
            if x < 18 and y < 13:
                c = copper[5]
            elif x < 24:
                c = copper[4]
            else:
                c = copper[3]
        else:
            # Front belly face with cylindrical specular sheen on left & warm deep shadow on right/bottom
            if y >= 22:
                c = copper[1] if x > 16 else copper[2]
            elif x <= 13:
                c = copper[3]
            elif x <= 17:
                c = copper[5] if y <= 18 else copper[4]
            elif x <= 23:
                c = copper[3] if y <= 20 else copper[2]
            elif x <= 27:
                c = copper[2]
            else:
                c = copper[1]
        put(img, x, y, c)

    # Shoulder bevel seam accent separating top plane from belly
    for x in range(12, 30):
        norm_x = (x - cx) / 10.5
        sy = int(round(12.4 + 2.4 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
        if (x, sy) in kettle_mask:
            put(img, x, sy, copper[4] if x < 22 else copper[2])

    # Inset circular copper lid in 3/4 perspective on top plane (center ~(20.5, 11), rx=6.5, ry=2.6)
    for y in range(8, 15):
        for x in range(13, 29):
            d = ((x - 20.5) / 6.3) ** 2 + ((y - 11.0) / 2.5) ** 2
            if 0.72 <= d <= 1.05:
                # Lid rim groove
                put(img, x, y, copper[1] if y < 11 else copper[0])
            elif d < 0.72:
                # Domed lid surface
                if x < 19 and y <= 11:
                    put(img, x, y, copper[5])
                elif x < 23:
                    put(img, x, y, copper[4])
                else:
                    put(img, x, y, copper[3])
    # Wooden/dark knob on center of kettle lid (x=19..22, y=8..10)
    rect(img, 19, 9, 21, 10, iron[1])
    hline(img, 19, 21, 8, iron[4])
    put(img, 19, 8, iron[6])
    put(img, 18, 9, iron[0])
    put(img, 22, 9, iron[0])

    # --- BLUNT SIDE SPOUT rising on right/left side above the strap ---
    # Placed on the right-front shoulder (x=29..37, y=9..16), rising stout and blunt above the belly strap!
    spout_poly = [
        (29, 13), (33, 10), (36, 10), (37, 12), (34, 16), (30, 17)
    ]
    draw.polygon(spout_poly, fill=copper[3])
    # Spout outline & cylindrical shading
    line_px(img, 29, 12, 33, 9, copper[0])   # top-left edge
    line_px(img, 30, 13, 33, 10, copper[5])  # bright top highlight
    line_px(img, 31, 14, 34, 11, copper[4])
    line_px(img, 31, 15, 35, 12, copper[3])
    line_px(img, 31, 16, 35, 13, copper[2])
    line_px(img, 31, 17, 35, 15, copper[0])  # underside outline
    # Blunt open spout mouth in 3/4 oval at (34..37, 9..12)
    rect(img, 34, 9, 36, 12, copper[0])
    put(img, 34, 10, copper[5])
    put(img, 35, 10, iron[0])  # dark spout bore opening
    put(img, 35, 11, iron[0])
    put(img, 36, 11, copper[2])
    put(img, 37, 11, copper[0])

    # --- DARK STRAP ACROSS THE BELLY tying kettle down to the sled ---
    # Curves snugly over the broad copper kettle belly (below spout & handle lugs) and down onto sled rails!
    # Vertical/diagonal hold-down strap OR horizontal belly cinch + tie-down?
    # "rising above a dark strap across the belly" -> a horizontal/arched strap wrapping across the kettle's front belly
    # anchored down to the sled sides at left (x=8..10) and right (x=31..33)!
    for x in range(10, 32):
        # Curves downward across the rounded belly in 3/4 perspective (y ~ 17..19)
        norm_x = (x - 20.5) / 11.5
        sy = int(round(16.8 + 1.8 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
        put(img, x, sy - 1, strap[0])
        put(img, x, sy, strap[4] if x < 19 else strap[3])
        put(img, x, sy + 1, strap[2] if x < 22 else strap[1])
        put(img, x, sy + 2, strap[0])

    # Strap tie-down ends angling down to sled frame on left (x=8..10, y=18..25) & right (x=31..33, y=18..25)
    for step in range(7):
        # Left strap end anchored to front sled rail
        lx = 10 - step // 3
        ly = 18 + step
        put(img, lx - 1, ly, strap[0])
        put(img, lx, ly, strap[3])
        put(img, lx + 1, ly, strap[1])
        # Right strap end anchored to front sled rail
        rx_s = 31 + step // 3
        ry_s = 18 + step
        put(img, rx_s - 1, ry_s, strap[1])
        put(img, rx_s, ry_s, strap[2])
        put(img, rx_s + 1, ry_s, strap[0])

    # Small steel buckle on center-left of the dark belly strap (x=17..19, y=18..20)
    rect(img, 17, 18, 19, 20, PAL["steel"][4])
    put(img, 17, 18, PAL["steel"][6])
    put(img, 18, 19, strap[1])
    put(img, 19, 20, PAL["steel"][2])

    # --- HIGH ARCHED BAIL HANDLE rising high above kettle lid (y=1..12, x=11..30) ---
    # Riveted copper lugs on left (x=11..12, y=11..13) and right (x=28..29, y=11..13)
    rect(img, 11, 11, 12, 13, copper[0])
    put(img, 11, 12, copper[4])
    rect(img, 28, 11, 29, 13, copper[0])
    put(img, 28, 12, copper[3])

    # High forged iron bail arch rising up to y=1..3
    for x in range(11, 30):
        nx = (x - 20.0) / 9.2
        hy = int(round(2.0 + 9.0 * (nx * nx)))
        if hy <= 11:
            put(img, x, hy, iron[3] if x < 22 else iron[2])
            put(img, x, hy - 1, iron[0])
            put(img, x, hy + 1, iron[0])
            if abs(nx) > 0.65:
                put(img, x - (1 if nx < 0 else -1), hy, iron[0])

    # Thick wrapped wooden/iron grip sleeve at top crest of high handle (x=16..24, y=1..3)
    hline(img, 16, 24, 1, iron[0])
    hline(img, 16, 24, 2, iron[5])
    put(img, 17, 2, iron[6])
    put(img, 18, 2, iron[6])
    hline(img, 16, 24, 3, iron[2])
    hline(img, 17, 23, 4, iron[0])
    put(img, 15, 2, iron[0])
    put(img, 25, 2, iron[0])

    return img


def verify_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-birch-bellows", (32, 16), draw_birch_bellows()),
        ("fa-camp-sock-tree", (32, 32), draw_sock_tree()),
        ("fa-trail-kettle-sled", (48, 32), draw_kettle_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()