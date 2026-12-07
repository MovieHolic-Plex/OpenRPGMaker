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


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_tobacco_press():
    """
    fa-smuggler-tobacco-press (32x32):
    Two squat bales of tobacco sit crosswise, with broad ochre leaves folded
    over the top and dark rope biting deep grooves into the rust-brown front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fw = PAL["floorwood"]
    org = PAL["orange"]
    brk = PAL["brick"]
    yel = PAL["yellow"]
    rt = PAL["rooftile"]
    dw = PAL["darkwood"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadow beneath lower bale
    hline(img, 4, 27, 29, soil[0])
    hline(img, 5, 26, 29, dw[0])
    for x in range(8, 15):
        px(img, x, 30, soil[0])
    for x in range(17, 24):
        px(img, x, 30, soil[0])

    # 2. Lower squat bale (oriented East-West: x=2..29, y=13..28)
    # Rope grooves bite vertically at x=6..7, 15..16, 24..25 and horizontally at y=24
    lower_ropes_x = {6, 7, 15, 16, 24, 25}

    # Lower bale top plane (y=13..19, visible on left wing x=3..9 and right wing x=22..28)
    for y in range(13, 20):
        for x in range(3, 29):
            if y == 13 and (x in (3, 28) or x in lower_ropes_x):
                continue
            # Base ochre leaf fill on exposed wings
            if x < 16:
                col = yel[3] if (x + y) % 3 != 0 else rt[5]
                if y >= 17:
                    col = yel[2]
            else:
                col = yel[2] if y < 17 else yel[1]
                if x >= 26:
                    col = yel[1]
            px(img, x, y, col)

    # Left wing broad ochre leaf details & folded drape over y=19..20
    hline(img, 4, 5, 13, yel[0])
    hline(img, 8, 9, 13, yel[0])
    vline(img, 3, 14, 18, yel[0])
    px(img, 4, 14, yel[4])
    px(img, 5, 14, yel[4])
    px(img, 4, 15, yel[4])
    # Leaf vein & overlap crease on left wing
    px(img, 4, 16, yel[3])
    px(img, 5, 16, yel[4])
    px(img, 5, 17, yel[1])
    px(img, 8, 15, yel[4])
    px(img, 8, 16, yel[3])
    # Folded leaf tip draping over front top edge (left wing)
    hline(img, 4, 5, 19, yel[3])
    px(img, 4, 20, yel[1])
    px(img, 5, 20, yel[0])

    # Right wing broad ochre leaf details & folded drape
    hline(img, 22, 23, 13, yel[0])
    hline(img, 26, 27, 13, yel[0])
    vline(img, 28, 14, 18, yel[0])
    px(img, 26, 15, rt[4])
    px(img, 27, 15, yel[2])
    px(img, 26, 16, yel[1])
    # Folded leaf tip draping over front top edge (right wing)
    hline(img, 26, 27, 19, yel[2])
    px(img, 26, 20, yel[0])
    px(img, 27, 20, yel[0])

    # Top ropes wrapping over lower bale's left & right wings
    for rx in (6, 24):
        for y in range(14, 19):
            px(img, rx, y, dw[3] if y % 2 == 0 else dw[2])
            px(img, rx + 1, y, dw[1])
            if rx - 1 >= 3:
                px(img, rx - 1, y, yel[1] if rx == 6 else yel[0])
            if rx + 2 <= 28:
                px(img, rx + 2, y, yel[1] if rx == 6 else yel[0])
        px(img, rx, 13, dw[0])
        px(img, rx + 1, 13, dw[0])

    # Lower bale rust-brown front face (y=19..28, x=2..29) with plump cushions between biting ropes
    cushions_lower = [(3, 5), (8, 14), (17, 23), (26, 28)]
    for x1, x2 in cushions_lower:
        for y in range(19, 29):
            for x in range(x1, x2 + 1):
                # Do not overwrite folded ochre leaf tips on y=19..20
                if y in (19, 20) and ((4 <= x <= 5) or (26 <= x <= 27)):
                    continue
                if y == 24:
                    continue
                # Global + local cushion volume shading (top-left light)
                dx_left = x - x1
                dx_right = x2 - x
                in_upper_half = y < 24
                dy_top = (y - 19) if in_upper_half else (y - 25)
                dy_bot = (23 - y) if in_upper_half else (28 - y)

                if dy_bot == 0 and y == 28:
                    col = fw[0]
                elif dx_right == 0 or dy_bot == 0:
                    col = org[1] if x < 24 else fw[1]
                elif dx_left == 0 or dy_top == 0:
                    col = org[2] if x > 23 else org[3]
                else:
                    if x < 15 and in_upper_half and dy_top == 1 and dx_left <= 2:
                        col = org[4]
                    elif x < 22:
                        col = org[3] if (x + y) % 2 == 0 else brk[4]
                    else:
                        col = org[2] if (x + y) % 2 == 0 else fw[2]
                # Horizontal compressed tobacco fiber texture
                if y in (21, 26) and 1 <= dx_left and 1 <= dx_right and (x % 3 == 0):
                    col = fw[3] if x < 20 else org[1]
                px(img, x, y, col)

    # Outer left and right vertical edges of lower bale front (notched inward at y=24 rope!)
    for y in range(19, 28):
        if y == 24:
            px(img, 3, y, dw[0])
            px(img, 28, y, dw[0])
        else:
            px(img, 2, y, fw[0] if y >= 25 else org[0])
            px(img, 29, y, fw[0])

    # Deep rope grooves on lower bale front: horizontal rope at y=24, vertical ropes at x=6..7, 15..16, 24..25
    for x in range(3, 29):
        px(img, x, 23, org[0] if x < 22 else fw[0])
        px(img, x, 24, dw[3] if x % 2 == 0 else dw[2])
        if x < 28:
            px(img, x, 25, org[1] if x < 16 else fw[0])
    px(img, 3, 24, dw[1])
    px(img, 28, 24, dw[0])

    for rx in (6, 15, 24):
        for y in range(19, 28):
            px(img, rx, y, dw[3] if y % 2 == 1 else dw[2])
            px(img, rx + 1, y, dw[1] if y < 25 else dw[0])
            if rx - 1 >= 3 and y != 24 and y < 28:
                px(img, rx - 1, y, org[0] if y > 20 else org[1])
            if rx + 2 <= 28 and y != 24 and y < 28:
                px(img, rx + 2, y, fw[0] if y > 22 else org[1])
        # Biting notch at bottom y=28 (pinched up 1px so y=28 is shadow/transparent notch)
        px(img, rx, 27, dw[0])
        px(img, rx + 1, 27, dw[0])
        px(img, rx, 28, soil[0])
        px(img, rx + 1, 28, soil[0])
        # Rope cross-knot highlight at y=24
        px(img, rx, 24, dw[4])
        px(img, rx + 1, 24, dw[2])

    # 3. Cast shadow from crosswise upper bale onto lower bale
    for x in range(8, 25):
        if x not in lower_ropes_x:
            px(img, x, 19, fw[0])
            px(img, x, 20, org[0] if x < 16 else fw[0])
    for y in range(14, 20):
        px(img, 23, y, yel[0] if y < 18 else fw[0])
        if y >= 15:
            px(img, 24, y, dw[0])

    # 4. Upper squat bale sitting CROSSWISE (oriented North-South: x=8..23, y=2..18)
    # Front face of upper bale: y=11..18, x=8..23
    cushions_upper = [(9, 11), (14, 17), (20, 22)]
    for x1, x2 in cushions_upper:
        for y in range(11, 19):
            for x in range(x1, x2 + 1):
                if y == 15:
                    continue
                dx_left = x - x1
                dx_right = x2 - x
                in_top = y < 15
                dy_bot = (14 - y) if in_top else (18 - y)

                if y == 18:
                    col = fw[0]
                elif dx_right == 0 or dy_bot == 0:
                    col = org[1] if x < 19 else fw[1]
                elif dx_left == 0:
                    col = org[4] if (x < 16 and in_top) else org[3]
                else:
                    if x < 18 and in_top:
                        col = org[4] if (x + y) % 2 == 0 else org[3]
                    elif x < 18:
                        col = org[3]
                    else:
                        col = org[2] if in_top else fw[2]
                px(img, x, y, col)

    # Outer side walls of upper bale front (notched inward at y=15 horizontal rope)
    for y in range(11, 18):
        if y != 15:
            px(img, 8, y, org[0])
            px(img, 23, y, fw[0])

    # Horizontal cinch rope biting into upper bale front at y=15
    px(img, 9, 15, dw[1])
    for x in range(10, 22):
        px(img, x, 14, org[0] if x < 18 else fw[0])
        px(img, x, 15, dw[3] if x % 2 == 0 else dw[2])
        px(img, x, 16, org[1] if x < 18 else fw[0])
    px(img, 22, 15, dw[0])

    # Vertical binding ropes biting deep grooves on upper bale front at x=12..13 and x=18..19
    for rx in (12, 18):
        for y in range(11, 18):
            px(img, rx, y, dw[3] if y % 2 == 0 else dw[2])
            px(img, rx + 1, y, dw[1] if y < 16 else dw[0])
        px(img, rx, 17, dw[0])
        px(img, rx + 1, 17, dw[0])
        # Knotted intersection at y=15
        px(img, rx, 15, dw[5] if rx == 12 else dw[4])
        px(img, rx + 1, 15, dw[2])

    # 5. Broad ochre leaves folded over the top plane of the upper bale (x=8..23, y=2..11)
    for y in range(2, 11):
        for x in range(8, 24):
            # Rounded shoulders & rope pinch notches along outer contour
            if y == 2 and (x in (8, 23) or x in (12, 13, 18, 19)):
                continue
            if x in (8, 23) and y in (5, 8):
                continue

            if x == 8 or x == 23 or y == 2:
                col = yel[0]
            else:
                # Layered broad ochre leaf shading (brightest top-left)
                if x <= 15 and y <= 7:
                    col = yel[4] if (x + y) % 3 == 0 else yel[3]
                elif x <= 17 and y <= 9:
                    col = yel[3] if x < 15 else rt[5]
                else:
                    col = yel[2] if y < 8 else rt[4]
                if x == 22 or y == 10:
                    col = yel[1]
            px(img, x, y, col)

    # Distinct overlapping broad leaf edges, midribs, and folded tips draping over y=11..12
    # Diagonal leaf overlap seam & central midrib vein
    px(img, 10, 3, yel[4])
    px(img, 11, 4, yel[4])
    px(img, 14, 4, yel[4])
    px(img, 15, 6, yel[4])
    px(img, 16, 7, yel[1])
    px(img, 17, 7, yel[1])
    px(img, 20, 4, yel[3])
    px(img, 21, 6, yel[1])

    # Broad ochre leaf tips folded over the front lip (draping between the ropes!)
    # Left folded leaf tip (x=9..11, y=10..12)
    hline(img, 9, 11, 10, yel[4])
    hline(img, 9, 11, 11, yel[3])
    px(img, 9, 12, yel[1])
    px(img, 10, 12, yel[2])
    px(img, 11, 12, yel[0])

    # Center broad folded leaf tip (x=14..17, y=10..13)
    hline(img, 14, 17, 10, yel[3])
    hline(img, 14, 17, 11, rt[5])
    px(img, 15, 11, yel[4])
    px(img, 14, 12, yel[1])
    px(img, 15, 12, yel[3])
    px(img, 16, 12, yel[2])
    px(img, 17, 12, yel[0])
    px(img, 15, 13, yel[0])
    px(img, 16, 13, yel[0])

    # Right folded leaf tip (x=20..22, y=10..12)
    hline(img, 20, 22, 10, yel[2])
    hline(img, 20, 21, 11, rt[4])
    px(img, 22, 11, yel[0])
    px(img, 20, 12, yel[0])
    px(img, 21, 12, yel[0])

    # Crosswise & lengthwise ropes biting across the ochre leaf top of upper bale
    # East-West top ropes at y=5 and y=8
    for ry in (5, 8):
        for x in range(9, 23):
            px(img, x, ry - 1, yel[1] if x < 17 else yel[0])
            px(img, x, ry, dw[3] if x % 2 == 1 else dw[2])
        px(img, 9, ry, dw[1])
        px(img, 22, ry, dw[0])

    # North-South top ropes at x=12..13 and x=18..19
    for rx in (12, 18):
        px(img, rx, 3, dw[0])
        px(img, rx + 1, 3, dw[0])
        for y in range(3, 11):
            px(img, rx, y, dw[4] if y % 2 == 0 else dw[3])
            px(img, rx + 1, y, dw[2] if y < 8 else dw[1])
        for ry in (5, 8):
            px(img, rx, ry, dw[5] if rx == 12 else dw[4])
            px(img, rx + 1, ry, dw[2])

    return img


def draw_sailcloth_rolls():
    """
    fa-sailcloth-rolls (32x16):
    Two fat rolls of cream and oxblood sailcloth lie side by side, with a broad
    stripe across the upper roll and dark spiral ends facing forward.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    crm = PAL["cream"]
    mpl = PAL["maple"]
    brk = PAL["brick"]
    dw = PAL["darkwood"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadows under both rolls
    hline(img, 4, 15, 14, dw[0])
    hline(img, 5, 13, 15, soil[0])
    hline(img, 17, 28, 15, dw[0])
    px(img, 16, 14, dw[0])
    px(img, 17, 15, soil[0])
    px(img, 28, 15, soil[0])

    # 2. Lower / Right fat roll: Oxblood sailcloth (x=16..29, y=1..14)
    # Top cylindrical barrel (y=1..6)
    hline(img, 18, 26, 1, mpl[0])
    px(img, 17, 2, mpl[0])
    px(img, 27, 2, mpl[0])
    px(img, 28, 2, mpl[0])
    px(img, 29, 3, mpl[0])

    for y in range(2, 7):
        for x in range(17, 29):
            if y == 2 and x in (17, 27, 28):
                continue
            if x <= 18:
                col = mpl[1] if x == 17 else mpl[2]
            elif x <= 22:
                col = mpl[5] if (y <= 3 and 19 <= x <= 21) else mpl[4]
            elif x <= 25:
                col = mpl[3]
            elif x <= 27:
                col = mpl[2]
            else:
                col = mpl[1]
            px(img, x, y, col)
        if y >= 4:
            px(img, 29, y, mpl[0])

    # Subtle cream selvedge thread near front cuff of oxblood barrel
    for x in range(19, 27):
        if x % 2 == 0:
            px(img, x, 5, brk[5] if x < 24 else mpl[3])

    # Front face of Right/Lower roll: 14x9 oval (x=16..29, y=6..14) with dark spiral end
    ox_oval_bounds = [
        (3, 10),  # dy=0 (y=6)
        (1, 12),  # dy=1 (y=7)
        (0, 13),  # dy=2 (y=8)
        (0, 13),  # dy=3 (y=9)
        (0, 13),  # dy=4 (y=10)
        (0, 13),  # dy=5 (y=11)
        (1, 12),  # dy=6 (y=12)
        (2, 11),  # dy=7 (y=13)
        (4, 9),   # dy=8 (y=14)
    ]
    ox_spiral = {
        (6, 4), (7, 4),
        (8, 3),
        (7, 2), (6, 2), (5, 2),
        (4, 3),
        (3, 4), (3, 5),
        (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6),
        (10, 5),
        (11, 4), (11, 3),
        (10, 2),
        (9, 1),
    }

    for dy, (dx1, dx2) in enumerate(ox_oval_bounds):
        y = 6 + dy
        for dx in range(dx1, dx2 + 1):
            x = 16 + dx
            is_rim = (
                dy in (0, 8)
                or dx in (dx1, dx2)
                or (dy == 1 and dx in (1, 2, 11, 12))
                or (dy == 7 and dx in (2, 3, 10, 11))
            )
            if (dx, dy) in ox_spiral:
                col = dw[0] if (dy >= 4 or dx <= 6) else mpl[0]
            elif is_rim:
                if dy == 0:
                    col = mpl[5] if dx <= 7 else mpl[3]
                elif dy <= 2 and dx <= 3:
                    col = mpl[4]
                elif dy >= 7 or dx >= 12:
                    col = mpl[0]
                else:
                    col = mpl[1]
            else:
                # Rolled sailcloth layers with top-left lighting + peek of cream lining
                if (dx, dy) in ((5, 3), (6, 3), (4, 2)):
                    col = mpl[5]
                elif (dx, dy) in ((7, 3), (5, 4)):
                    col = crm[3]
                elif dx + dy <= 9:
                    col = mpl[4]
                elif dx + dy <= 13:
                    col = mpl[3]
                else:
                    col = mpl[2]
            px(img, x, y, col)

    # Crease behind front cuff of right roll so top barrel & spiral face separate cleanly
    hline(img, 19, 26, 5, mpl[2])
    hline(img, 20, 23, 5, mpl[3])

    # 3. Upper / Left fat roll: Cream sailcloth with broad oxblood stripe (x=2..16, y=0..13)
    # Top cylindrical barrel (y=0..5)
    hline(img, 5, 13, 0, crm[0])
    px(img, 3, 1, crm[0])
    px(img, 4, 1, crm[0])
    px(img, 14, 1, crm[0])
    px(img, 15, 1, crm[0])
    px(img, 2, 2, crm[0])
    px(img, 16, 2, crm[0])

    for y in range(1, 6):
        for x in range(2, 17):
            if y == 1 and (x <= 4 or x >= 14):
                continue
            if y == 2 and x in (2, 16):
                continue

            # Broad oxblood stripe curving across the upper roll's top barrel
            in_stripe = (
                (4 <= x <= 14 and y in (2, 3))
                or (x in (3, 15) and y in (3, 4))
                or (x in (2, 16) and y in (3, 4))
            )

            if x in (2, 16):
                col = mpl[0] if in_stripe else crm[0]
            elif in_stripe:
                if x <= 4:
                    col = mpl[3]
                elif x <= 9:
                    col = mpl[5] if y == 2 else mpl[4]
                elif x <= 12:
                    col = mpl[3]
                elif x <= 14:
                    col = mpl[2]
                else:
                    col = mpl[1]
            else:
                if x <= 4:
                    col = crm[4]
                elif x <= 9:
                    col = crm[6] if (y == 1 and 6 <= x <= 8) else crm[5]
                elif x <= 12:
                    col = crm[4]
                elif x <= 14:
                    col = crm[3]
                else:
                    col = crm[2]
            px(img, x, y, col)

    # Front face of Upper/Left roll: 15x9 oval (x=2..16, y=5..13) with dark spiral end
    crm_oval_bounds = [
        (3, 11),  # dy=0 (y=5)
        (1, 13),  # dy=1 (y=6)
        (0, 14),  # dy=2 (y=7)
        (0, 14),  # dy=3 (y=8)
        (0, 14),  # dy=4 (y=9)
        (0, 14),  # dy=5 (y=10)
        (1, 13),  # dy=6 (y=11)
        (2, 12),  # dy=7 (y=12)
        (4, 10),  # dy=8 (y=13)
    ]
    crm_spiral = {
        (7, 4), (8, 4),
        (9, 3),
        (8, 2), (7, 2), (6, 2), (5, 2),
        (4, 3),
        (3, 4), (3, 5),
        (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6),
        (11, 5),
        (12, 4), (12, 3),
        (11, 2),
        (10, 1),
    }

    for dy, (dx1, dx2) in enumerate(crm_oval_bounds):
        y = 5 + dy
        for dx in range(dx1, dx2 + 1):
            x = 2 + dx
            is_rim = (
                dy in (0, 8)
                or dx in (dx1, dx2)
                or (dy == 1 and dx in (1, 2, 12, 13))
                or (dy == 7 and dx in (2, 3, 11, 12))
            )
            if (dx, dy) in crm_spiral:
                col = dw[1] if (3 <= dx <= 10 and 2 <= dy <= 6) else crm[0]
            elif is_rim:
                if dy == 0:
                    col = crm[6] if dx <= 8 else crm[4]
                elif dy <= 3 and dx <= 2:
                    col = crm[5] if dy <= 1 else crm[1]
                elif dy >= 7 or dx >= 13:
                    col = crm[0]
                else:
                    col = crm[1]
            else:
                if (dx, dy) in ((6, 3), (7, 3), (5, 3), (4, 2)):
                    col = crm[6]
                elif dx + dy <= 10:
                    col = crm[5]
                elif dx + dy <= 14:
                    col = crm[4]
                else:
                    col = crm[2]
            px(img, x, y, col)

    # Subtle shadow cast by upper roll onto left shoulder of lower roll
    for y in range(6, 13):
        if img.getpixel((17, y))[3] == 255:
            px(img, 17, y, mpl[0] if y >= 10 else mpl[1])

    return img


def draw_salvaged_ship_screw():
    """
    fa-salvaged-ship-screw (32x32):
    A detached bronze ship propeller leans back in the sand, its three broad
    blades framing a black axle hole and its upper blade tipped with green patina.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    yel = PAL["yellow"]
    fw = PAL["floorwood"]
    rt = PAL["rooftile"]
    teal = PAL["teal"]
    mid = PAL["midori"]
    crm = PAL["cream"]
    ced = PAL["cedar"]
    soil = PAL["soil"]
    dw = PAL["darkwood"]
    kuro = PAL["kuro"]

    # 1. Sculpted coastal sand mound base (x=1..30, y=17..30)
    for y in range(17, 31):
        for x in range(1, 31):
            # Two soft sand drifts cradling the heavy leaning screw
            nx = (x - 15.5) / 14.8
            crest_y = 18.2 - 1.2 * math.sin(max(0.0, 1.0 - abs(x - 8.0) / 7.0) * math.pi * 0.5)
            crest_y -= 0.7 * math.sin(max(0.0, 1.0 - abs(x - 24.0) / 6.0) * math.pi * 0.5)
            bot_y = 30.2 - 3.6 * (nx * nx)
            top_y = crest_y + 3.2 * (nx ** 4)

            if top_y <= y <= bot_y:
                is_top = (y - 1) < top_y
                is_bot = (y + 1) > bot_y
                is_side = x in (1, 30) or ((x - 1 - 15.5) / 14.8) ** 2 * 3.6 > (30.2 - y)

                if is_bot or (is_side and x > 16):
                    col = soil[0]
                elif is_top or (is_side and x <= 16):
                    col = ced[1] if x < 18 else soil[1]
                else:
                    # Depressed shadow trough where the leaning screw rests in the sand
                    dist_hub = math.hypot((x - 16.0) * 0.8, (y - 22.0) * 1.3)
                    if dist_hub < 6.2:
                        col = soil[1] if dist_hub < 4.2 else soil[2]
                    elif x < 13 and y < 25:
                        col = crm[4] if (x + y) % 3 == 0 else crm[3]
                    elif x < 18 and y < 27:
                        col = ced[5] if y < 25 else ced[4]
                    elif x < 23:
                        col = ced[4] if y < 24 else ced[3]
                    else:
                        col = ced[3] if y < 23 else soil[2]
                px(img, x, y, col)

    # Small sand grains / shell pebbles for crisp 1x ground detail
    px(img, 5, 25, crm[5])
    px(img, 6, 25, crm[4])
    px(img, 7, 27, ced[2])
    px(img, 14, 28, crm[4])
    px(img, 15, 28, ced[5])
    px(img, 24, 27, soil[1])

    # 2. Rear cylindrical bronze hub barrel (leaning back in 3/4 view: x=12..20, y=9..15)
    for y in range(10, 16):
        for x in range(12, 21):
            if y == 10 and x in (12, 20):
                continue
            if x == 12 or x == 20 or y == 10:
                col = yel[0]
            elif x <= 14:
                col = yel[4]
            elif x <= 16:
                col = yel[3]
            elif x <= 18:
                col = yel[2]
            else:
                col = yel[1]
            px(img, x, y, col)

    # 3. Three broad marine propeller blades (with 2px 3/4 top-bevel thickness!)
    # Angles reflect 3/4 backward tilt: upper (-87 deg), lower-right (+32 deg), lower-left (+148 deg)
    cx, cy = 16.0, 16.0
    blade_specs = [
        ("upper", -87.0, 14.6, 0.7),
        ("left", 148.0, 14.8, -0.6),
        ("right", 32.0, 14.4, 0.6),
    ]

    def point_in_blade(px_x, px_y, ang_deg, length, skew_dir):
        rad = math.radians(ang_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        vx, vy = -uy, ux
        dx, dy = px_x - cx, px_y - cy
        u = dx * ux + dy * uy
        v = dx * vx + dy * vy
        if u < 2.2 or u > length:
            return False
        t = (u - 2.2) / (length - 2.2)
        v_center = skew_dir * (t ** 1.5)
        half_w = 1.9 * (1.0 - t) + 8.9 * (t ** 0.58) * ((1.0 - t) ** 0.40)
        return abs(v - v_center) <= half_w

    front_mask = {}
    bevel_mask = {}

    for bname, ang, blen, skew in blade_specs:
        for y in range(1, 29):
            for x in range(1, 31):
                if point_in_blade(x, y, ang, blen, skew):
                    front_mask[(x, y)] = bname
                # Shifted 2px upward/back to create thick cast-metal 3/4 top plane
                if point_in_blade(x, y + 1.8, ang, blen, skew):
                    if (x, y) not in front_mask:
                        bevel_mask[(x, y)] = bname

    all_blade = {}
    for pos, bname in bevel_mask.items():
        all_blade[pos] = (bname, True)
    for pos, bname in front_mask.items():
        all_blade[pos] = (bname, False)

    def is_patina_pixel(x, y, bname):
        if bname != "upper":
            return False
        # Upper blade tip encrusted in green sea patina across y=1..6 with ragged edge at y=7..8
        if y <= 5:
            return True
        if y == 6:
            return x != 13
        if y == 7:
            return x in (11, 12, 16, 17, 19, 20, 21)
        if y == 8:
            return x in (18, 20)
        return False

    # Contact shadows cast by lower blades onto the sand mound
    for (x, y), (bname, _) in all_blade.items():
        if bname in ("left", "right"):
            for sy in (y + 1, y + 2):
                if (x, sy) not in all_blade and 18 <= sy <= 29:
                    if img.getpixel((x, sy))[3] == 255:
                        px(img, x, sy, soil[0] if sy == y + 1 else soil[1])

    # Render all three blades with material-specific outlines, 3/4 top bevels, and top-left lighting
    for (x, y), (bname, is_bevel) in all_blade.items():
        patina = is_patina_pixel(x, y, bname)

        # 4-connected silhouette / blade boundary check
        neighbors_same = sum(
            1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if (nx, ny) in all_blade and all_blade[(nx, ny)][0] == bname
        )
        is_outline = neighbors_same < 4

        if patina:
            if is_outline:
                col = teal[0] if (x >= 16 or y >= 6) else mid[1]
            elif is_bevel or y <= 3:
                col = teal[5] if x <= 16 else teal[4]
            else:
                if x <= 14:
                    col = teal[4]
                elif x <= 18:
                    col = teal[3] if (x + y) % 2 == 0 else mid[4]
                else:
                    col = teal[2] if y <= 5 else mid[2]
        else:
            if is_outline:
                if y >= 22 or x >= 25 or (bname == "right" and y >= 19):
                    col = fw[0]
                else:
                    col = yel[0]
            elif is_bevel:
                # Bright top-facing cast bronze thickness plane
                if bname == "left":
                    col = yel[5] if 5 <= x <= 9 else yel[4]
                elif bname == "upper":
                    col = yel[4]
                else:
                    col = yel[4] if x <= 23 else yel[3]
            else:
                # Pitched front faces of the three broad bronze blades
                if bname == "upper":
                    if x <= 14:
                        col = yel[4] if y <= 9 else yel[3]
                    elif x <= 17:
                        col = yel[3] if y <= 9 else rt[4]
                    else:
                        col = yel[2] if y <= 9 else yel[1]
                elif bname == "left":
                    if y <= 18 and x <= 10:
                        col = yel[4] if (x + y) % 3 == 0 else yel[3]
                    elif y <= 21:
                        col = rt[5] if x <= 7 else yel[2]
                    else:
                        col = yel[2] if x <= 6 else yel[1]
                else:  # right blade tilted slightly away from top-left light
                    if y <= 17 and x <= 24:
                        col = yel[3]
                    elif y <= 20:
                        col = rt[4] if x <= 25 else yel[2]
                    else:
                        col = yel[1] if x <= 26 else fw[2]
        px(img, x, y, col)

    # 4. Central front hub boss & pitch-dark axle hole (center ~ 16, 16)
    for y in range(12, 21):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.8
            dy = (y - 16.2) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.72:
                    # Outer cast bronze boss rim
                    if dx + dy < -0.3:
                        col = yel[4]
                    elif dx + dy > 0.5:
                        col = yel[0] if dy > 0.4 else yel[1]
                    else:
                        col = yel[2]
                else:
                    # Machined bronze collar framing the axle hole
                    if dx + dy < -0.2:
                        col = yel[5] if (x == 13 and y == 14) else yel[4]
                    elif dx + dy < 0.25:
                        col = yel[3]
                    else:
                        col = yel[2] if dx < 0 else yel[1]
                px(img, x, y, col)

    # Black axle hole (using darkest palette shades darkwood[0] & kuro[0..1], never #000000)
    axle_core = [
        (15, 15), (16, 15),
        (14, 16), (15, 16), (16, 16), (17, 16),
        (14, 17), (15, 17), (16, 17), (17, 17),
        (15, 18), (16, 18),
    ]
    for ax, ay in axle_core:
        if ax == 17 or ay == 18:
            # Subtle inner shaft wall depth on bottom-right bore rim
            px(img, ax, ay, kuro[1] if (ax == 17 and ay == 17) else kuro[0])
        else:
            px(img, ax, ay, dw[0])
    # Keyway slot notch at top of axle bore
    px(img, 16, 14, dw[0])

    # 5. Foreground displaced sand lapping over the buried lower blade tips
    # Left buried tip overlap (x=3..9, y=24..26)
    hline(img, 4, 8, 24, soil[1])
    hline(img, 3, 9, 25, ced[4])
    hline(img, 4, 7, 25, crm[3])
    hline(img, 4, 8, 26, ced[5])

    # Right buried tip overlap (x=22..28, y=23..26)
    hline(img, 23, 27, 23, soil[1])
    hline(img, 22, 28, 24, ced[3])
    hline(img, 23, 28, 25, soil[2])
    hline(img, 24, 27, 26, ced[2])

    return img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-smuggler-tobacco-press", (32, 32), draw_tobacco_press),
        ("fa-sailcloth-rolls", (32, 16), draw_sailcloth_rolls),
        ("fa-salvaged-ship-screw", (32, 32), draw_salvaged_ship_screw),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()