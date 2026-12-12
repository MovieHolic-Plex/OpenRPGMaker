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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in P.values()
    for rgba in ramp
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_dwarven_slate_lunch_rack():
    """32x48 px: Freestanding oak pack frame carrying two broad semicircular tin lunch cases
    back to back, with a red blanket wedged across their flat tops."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    steel = P["steel"]
    kawara = P["kawara"]
    red = P["red"]
    maple = P["maple"]
    cha = P["cha"]
    yellow = P["yellow"]
    cwhite = P["coolwhite"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Ground contact shadow (opaque dark ramp shades only)
    fill_ellipse(img, 15.5, 43.2, 12.5, 2.8, pave[0])
    fill_ellipse(img, 6.5, 44.0, 4.0, 2.0, pave[0])
    fill_ellipse(img, 24.5, 44.0, 4.0, 2.0, pave[0])
    fill_ellipse(img, 15.5, 43.2, 9.8, 2.0, ink[0])
    rect(img, 4, 44, 9, 45, ink[0])
    rect(img, 22, 44, 27, 45, ink[0])

    # 2. Rear A-frame trestle struts & rear skids (pushed back in depth)
    rect(img, 6, 34, 9, 39, dwood[0])
    rect(img, 7, 35, 8, 38, dwood[3])
    rect(img, 22, 34, 25, 39, dwood[0])
    rect(img, 23, 35, 24, 38, dwood[2])

    # Upper rear oak crossbar connecting the pack frame posts
    rect(img, 6, 6, 25, 9, wood[0])
    hline(img, 7, 24, 7, wood[5])
    hline(img, 7, 24, 8, wood[3])

    # 3. Rear broad semicircular tin lunch case (back-to-back behind oak posts)
    # Visible lower curved flanks peeking behind frame on left & right
    for y in range(13, 27):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 13.0) / 14.5
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                if d >= 0.91 or x == 2 or x == 29:
                    px(img, x, y, steel[0])
                elif x < 10:
                    px(img, x, y, kawara[4] if d < 0.84 else kawara[3])
                else:
                    px(img, x, y, kawara[2] if d < 0.84 else kawara[1])

    # Rear tin case flat top plane (y=9..14, x=3..28)
    rect(img, 3, 9, 28, 14, steel[0])
    for y in range(10, 14):
        for x in range(4, 28):
            if y == 10:
                col = steel[6] if x < 15 else steel[5]
            elif y in (11, 12):
                col = steel[5] if x < 17 else steel[4]
            else:
                col = steel[4] if x < 19 else steel[3]
            px(img, x, y, col)
    # Rear case crimped rim and left tin carry loop
    hline(img, 4, 20, 13, steel[5])
    px(img, 5, 11, steel[2])
    px(img, 6, 11, steel[6])
    px(img, 25, 11, steel[2])
    px(img, 26, 11, steel[4])

    # 4. Freestanding Oak Pack Frame (between rear and front cases)
    # Joinery tenon pegs jutting past posts
    rect(img, 2, 7, 4, 9, wood[0])
    px(img, 3, 8, wood[5])
    px(img, 4, 8, wood[4])
    rect(img, 27, 7, 29, 9, wood[0])
    px(img, 27, 8, wood[3])
    px(img, 28, 8, wood[2])

    # Forward-projecting freestanding oak skid feet (3/4 perspective)
    # Left foot
    rect(img, 4, 38, 9, 44, wood[0])
    hline(img, 5, 8, 39, cedar[5])
    hline(img, 5, 8, 40, wood[5])
    hline(img, 5, 7, 41, wood[5])
    px(img, 8, 41, wood[3])
    hline(img, 5, 7, 42, wood[4])
    px(img, 8, 42, wood[2])
    hline(img, 5, 7, 43, wood[3])
    px(img, 8, 43, wood[1])

    # Right foot
    rect(img, 22, 38, 27, 44, wood[0])
    hline(img, 23, 26, 39, wood[5])
    hline(img, 23, 26, 40, wood[4])
    hline(img, 23, 25, 41, wood[4])
    px(img, 26, 41, wood[2])
    hline(img, 23, 25, 42, wood[3])
    px(img, 26, 42, wood[1])
    hline(img, 23, 25, 43, wood[2])
    px(img, 26, 43, wood[1])

    # Lower oak stretcher bar connecting legs
    rect(img, 9, 39, 22, 42, wood[0])
    hline(img, 9, 22, 40, wood[4])
    hline(img, 9, 22, 41, wood[2])

    # Left vertical oak stile post (x=5..8, y=3..40)
    rect(img, 5, 3, 8, 40, wood[0])
    # 3/4 top cap of left post
    hline(img, 6, 7, 4, cedar[5])
    hline(img, 6, 7, 5, wood[6])
    for y in range(6, 39):
        px(img, 6, y, wood[5] if y % 5 != 0 else wood[6])
        px(img, 7, y, wood[4] if y % 4 != 0 else wood[3])

    # Right vertical oak stile post (x=23..26, y=3..40)
    rect(img, 23, 3, 26, 40, wood[0])
    # 3/4 top cap of right post
    hline(img, 24, 25, 4, wood[6])
    hline(img, 24, 25, 5, wood[5])
    for y in range(6, 39):
        px(img, 24, y, wood[4] if y % 5 != 0 else wood[3])
        px(img, 25, y, wood[2] if y % 4 != 0 else wood[1])

    # Middle oak crossbar between cases
    rect(img, 8, 14, 23, 16, wood[0])
    hline(img, 9, 22, 15, wood[4])

    # 5. Front Broad Semicircular Tin Lunch Case (x=2..29, y=16..41)
    # 5a. Flat top lid plane of front lunch case (y=16..22, x=3..28)
    rect(img, 3, 16, 28, 22, steel[0])
    px(img, 3, 16, (0, 0, 0, 0))
    px(img, 28, 16, (0, 0, 0, 0))
    px(img, 4, 16, steel[0])
    px(img, 27, 16, steel[0])
    for y in range(17, 21):
        for x in range(4, 28):
            if x + y < 26:
                col = steel[6]
            elif x < 16:
                col = steel[5]
            elif x < 23:
                col = steel[4]
            else:
                col = steel[3]
            px(img, x, y, col)
    # Rolled front lip of flat tin lid (y=21) and overhang shadow (y=22)
    hline(img, 4, 17, 21, steel[6])
    hline(img, 18, 24, 21, steel[5])
    hline(img, 25, 27, 21, steel[4])
    hline(img, 3, 28, 22, steel[1])
    px(img, 2, 22, steel[0])
    px(img, 29, 22, steel[0])

    # 5b. Semicircular front face of tin lunch case (y=23..40, x=2..29)
    mask = set()
    for y in range(23, 42):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.7
            dy = (y - 22.5) / 18.2
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny >= 23 and (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, steel[0])
        else:
            dx = (x - 15.5) / 13.7
            dy = (y - 22.5) / 18.2
            d = math.sqrt(dx * dx + dy * dy)
            # Rolled outer tin bead & recessed crimp line
            if d >= 0.84:
                if x < 12:
                    px(img, x, y, steel[5])
                elif x < 20:
                    px(img, x, y, steel[4] if y < 38 else steel[3])
                else:
                    px(img, x, y, steel[2])
            elif d >= 0.76:
                px(img, x, y, steel[2] if x < 16 else steel[1])
            else:
                # Smooth brushed tin directional shading + diagonal sheen
                light_val = -dx * 0.65 - dy * 0.55
                sheen = abs((x - 7) - (y - 24) * 0.8) < 1.6 and y < 35 and x < 16
                if sheen:
                    px(img, x, y, steel[6])
                elif light_val > 0.22:
                    px(img, x, y, steel[5])
                elif light_val > -0.10:
                    px(img, x, y, steel[4])
                elif light_val > -0.42:
                    px(img, x, y, steel[3])
                else:
                    px(img, x, y, steel[2])

    # Dwarven dark slate ration plaque riveted to front tin belly (x=11..20, y=26..32)
    rect(img, 11, 26, 20, 32, steel[1])
    hline(img, 11, 20, 32, steel[5])
    vline(img, 20, 26, 32, steel[4])
    rect(img, 12, 27, 19, 31, kawara[1])
    hline(img, 12, 18, 27, kawara[0])
    vline(img, 12, 27, 31, kawara[0])
    hline(img, 13, 19, 31, kawara[2])
    # Chalked dwarven tally marks on the slate
    px(img, 13, 28, cwhite[3])
    px(img, 13, 29, cwhite[2])
    px(img, 15, 28, cwhite[3])
    px(img, 15, 29, cwhite[2])
    px(img, 17, 29, cwhite[3])
    px(img, 18, 29, cwhite[2])

    # Brass flip-latches locking the flat tin lid (left x=6..7, right x=24..25)
    for lx in (6, 24):
        rect(img, lx, 21, lx + 1, 25, yellow[0])
        px(img, lx, 21, yellow[5])
        px(img, lx + 1, 21, yellow[4])
        px(img, lx, 22, yellow[4])
        px(img, lx + 1, 22, yellow[3])
        px(img, lx, 23, yellow[3])
        px(img, lx + 1, 23, yellow[2])
        px(img, lx, 24, yellow[2])

    # Side leather mounting loops clamping front case to oak frame
    rect(img, 3, 23, 5, 25, cha[0])
    px(img, 4, 24, cha[4])
    px(img, 5, 24, cha[3])
    rect(img, 26, 23, 28, 25, cha[0])
    px(img, 26, 24, cha[3])
    px(img, 27, 24, cha[2])

    # 6. Red wool blanket wedged across both flat tops between the oak posts (x=8..23, y=7..20)
    # Contact shadow of blanket resting on front tin lid & rear tin lid
    hline(img, 8, 23, 20, steel[2])
    hline(img, 9, 22, 20, steel[1])

    # Layered rolled/folded wool blanket silhouette
    for y in range(7, 20):
        x0, x1 = 8, 23
        if y in (7, 19):
            x0, x1 = 9, 22
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 7
                or y == 19
                or (y == 8 and x in (8, 23))
                or (y == 18 and x in (8, 23))
            )
            if is_border:
                px(img, x, y, red[0])
            else:
                # Three plump wool folds bridging rear flat top (y=8..11), center (y=12..15), front flat top (y=16..18)
                if y in (11, 15):
                    # Fold crease valley
                    px(img, x, y, red[1] if x > 14 else red[2])
                elif y in (8, 12, 16):
                    # Top-lit ridge of each blanket roll
                    if x < 14:
                        px(img, x, y, red[5])
                    elif x < 19:
                        px(img, x, y, red[4])
                    else:
                        px(img, x, y, red[3])
                elif y in (9, 13, 17):
                    if x < 13:
                        px(img, x, y, red[4])
                    elif x < 19:
                        px(img, x, y, red[3])
                    else:
                        px(img, x, y, red[2])
                else:
                    # Underside of roll
                    px(img, x, y, red[2] if x < 16 else maple[1])

    # Woven wool stripe accent & central leather cinch strap holding blanket wedged
    for x in range(10, 22):
        if x not in (15, 16):
            px(img, x, 13, maple[4] if x < 15 else maple[3])
            px(img, x, 9, maple[4] if x < 15 else maple[3])

    # Leather tie-down strap & brass buckle over center of blanket (x=15..16, y=7..20)
    for y in range(7, 20):
        if y in (7, 19):
            px(img, 15, y, cha[0])
            px(img, 16, y, cha[0])
        else:
            px(img, 14, y, red[1] if y not in (7, 19) else red[0])
            px(img, 15, y, cha[4] if y < 15 else cha[3])
            px(img, 16, y, cha[2] if y < 15 else cha[1])
    # Brass buckle on top-front of strap
    rect(img, 14, 14, 17, 16, yellow[0])
    px(img, 15, 14, yellow[5])
    px(img, 16, 14, yellow[4])
    px(img, 15, 15, cha[2])
    px(img, 16, 15, yellow[3])

    return img


def draw_split_cask_shield_sled():
    """48x32 px: A cask split lengthwise rests on two short iron runners,
    its open trough holding a single kite shield with the pointed end jutting forward."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    kuro = P["kuro"]
    blue = P["blue"]
    yellow = P["yellow"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Ground contact shadow under runners, barrel belly, and slightly toward jutting tip
    fill_ellipse(img, 21.0, 27.8, 17.5, 2.5, pave[0])
    fill_ellipse(img, 39.5, 27.5, 4.0, 1.3, pave[0])
    fill_ellipse(img, 20.5, 28.0, 14.0, 1.7, ink[0])
    hline(img, 8, 34, 29, ink[0])

    # 2. Rear short iron runner peeking behind barrel in 3/4 perspective
    # Rear runner heel on left
    rect(img, 6, 20, 8, 22, kuro[0])
    px(img, 7, 21, kuro[3])
    # Rear runner curled front scroll peeking on right (x=34..39, y=18..23)
    for rx, ry, rc in [
        (34, 22, kuro[2]), (35, 22, kuro[2]), (36, 21, kuro[3]),
        (37, 20, kuro[3]), (38, 19, kuro[4]), (37, 18, kuro[4]),
    ]:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, rx + ox, ry + oy, kuro[0])
    for rx, ry, rc in [
        (34, 22, kuro[2]), (35, 22, kuro[2]), (36, 21, kuro[3]),
        (37, 20, kuro[3]), (38, 19, kuro[4]), (37, 18, kuro[4]),
    ]:
        px(img, rx, ry, rc)

    # Helper functions for barrel bilge geometry along x=4..34
    def y_back_rim(x):
        t = (x - 19.0) / 15.0
        b = max(0.0, 1.0 - 0.30 * t * t)
        return int(round(8.2 - 2.4 * b))

    def y_front_rim(x):
        t = (x - 19.0) / 15.0
        b = max(0.0, 1.0 - 0.30 * t * t)
        return int(round(13.8 + 3.4 * b))

    def y_bottom(x):
        t = (x - 19.0) / 15.0
        b = max(0.0, 1.0 - 0.32 * t * t)
        return int(round(19.6 + 5.6 * b))

    # 3. Split Cask Back Rim, Open Hollow Trough Interior & End-Heads (x=3..35)
    for x in range(4, 35):
        yb = y_back_rim(x)
        yf = y_front_rim(x)
        ybot = y_bottom(x)

        # Back rim outline & upward-facing cut stave plank edge
        px(img, x, yb - 1, wood[0])
        px(img, x, yb, cedar[5] if x < 22 else cedar[4])
        px(img, x, yb + 1, dwood[2])

        # Open semicircular trough interior (yb+2 .. yf-1)
        for y in range(yb + 2, yf):
            frac = (y - (yb + 2)) / max(1.0, float(yf - (yb + 2)))
            # Top-left overhang shadow near back wall, slightly warmer lower-right inner bowl
            if frac < 0.32:
                col = dwood[1]
            elif frac < 0.65:
                col = dwood[2] if x < 22 else dwood[3]
            else:
                col = dwood[3] if x < 20 else dwood[4]
            # Interior stave seam line
            if y == yb + 4:
                col = dwood[0]
            px(img, x, y, col)

        # Base fill for lower cask body (will be refined in foreground pass)
        for y in range(yf, ybot + 1):
            px(img, x, y, wood[2])

    # Left semicircular wooden end-head (x=3..5, y=8..21)
    for y in range(8, 21):
        px(img, 3, y, wood[0])
        px(img, 4, y, cedar[4] if y < 11 else (wood[4] if y < 17 else wood[2]))
        px(img, 5, y, dwood[1] if 10 <= y <= 14 else wood[3])
    px(img, 4, 7, wood[0])
    px(img, 4, 21, wood[0])

    # Right semicircular wooden end-head (x=33..35, y=8..21)
    for y in range(8, 21):
        px(img, 35, y, wood[0])
        px(img, 34, y, cedar[4] if y < 10 else (wood[3] if y < 16 else wood[1]))
        px(img, 33, y, dwood[0] if 10 <= y <= 14 else wood[2])
    px(img, 34, 7, wood[0])
    px(img, 34, 21, wood[0])

    # 4. Single Kite Shield nestled inside the open trough, pointed end jutting forward (x=7..45)
    shield_pixels = {}
    for x in range(7, 46):
        # Axis rises slightly from deep left trough (y=12.6) out over front-right rim to tip (45, 11.2)
        cy = 12.6 - 1.4 * ((x - 7.0) / 38.0)
        if x < 13:
            # Rounded Norman kite shield top/rear curve
            u = (x - 13.0) / 6.2
            hw = 5.8 * math.sqrt(max(0.0, 1.0 - u * u * 0.88))
        else:
            # Straight sleek kite taper to sharp point at x=45
            u = (45.0 - x) / 32.0
            hw = 5.8 * (u ** 0.88)

        yt = int(round(cy - hw))
        yb = int(round(cy + hw))
        for y in range(yt, yb + 1):
            shield_pixels[(x, y)] = (cy, hw, yt, yb)

    # Shadow cast by shield inside trough and across right cask rim
    for (x, y) in shield_pixels:
        if 8 <= x <= 35 and y + 2 < 22:
            if (x, y + 1) not in shield_pixels:
                px(img, x, y + 1, dwood[0])
                if x <= 32 and y + 2 < y_front_rim(x):
                    px(img, x, y + 2, dwood[0])

    # 3D thickness edge under the jutting forward portion of the shield (x=33..45)
    for x in range(33, 46):
        ys = [y for (sx, y) in shield_pixels if sx == x]
        if ys:
            yb = max(ys)
            px(img, x, yb + 1, steel[0])
            if x < 43:
                px(img, x, yb, steel[1])

    # Paint kite shield surface, steel rim, gold cross rib, and central steel boss
    for (x, y), (cy, hw, yt, yb) in shield_pixels.items():
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in shield_pixels:
                is_outline = True
                break

        if is_outline:
            # Darkest steel ramp outline on the steel-rimmed kite shield
            px(img, x, y, steel[0])
            continue

        # Check distance to border for 1px steel trim bevel
        is_rim = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            for nnx, nny in ((nx - 1, ny), (nx + 1, ny), (nx, ny - 1), (nx, ny + 1)):
                if (nnx, nny) not in shield_pixels:
                    is_rim = True
                    break
            if is_rim:
                break

        if is_rim and hw >= 1.8:
            if y <= cy:
                col = steel[6] if (x % 5 == 0 or x < 18) else steel[5]
            else:
                col = steel[3] if x < 28 else steel[2]
            px(img, x, y, col)
            continue

        # Gold heraldic cross spine & transverse bar
        cy_i = int(round(cy))
        on_long_rib = (y == cy_i and 9 <= x <= 41)
        on_cross_bar = (x in (15, 16) and (yt + 2 <= y <= yb - 2))
        if on_long_rib or on_cross_bar:
            px(img, x, y, yellow[5] if y <= cy else yellow[3])
            continue

        # Royal blue curved heraldic field with top-left light camber
        rel_y = (y - cy) / max(1.0, hw)
        if rel_y < -0.35:
            col = blue[5] if x < 26 else blue[4]
        elif rel_y < 0.15:
            col = blue[4] if x < 30 else blue[3]
        elif rel_y < 0.55:
            col = blue[3] if x < 25 else blue[2]
        else:
            col = blue[2] if x < 20 else blue[1]
        px(img, x, y, col)

    # Domed steel & brass shield boss (umbo) centered at (16, 12)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                bx, by = 16 + dx, 12 + dy
                if abs(dx) == 2 or abs(dy) == 2 or abs(dx) + abs(dy) == 3:
                    px(img, bx, by, steel[1] if (dx + dy > 0) else steel[3])
                elif dx <= 0 and dy <= 0:
                    px(img, bx, by, steel[6])
                elif dx + dy <= 0:
                    px(img, bx, by, steel[5])
                else:
                    px(img, bx, by, steel[3])

    # 5. Foreground Split-Cask Cut Rim, Front Staves & Cut Iron Hoops
    # Overlaps the lower tucked part of the shield (x=5..32) so the shield sits INSIDE the trough!
    for x in range(4, 35):
        yf = y_front_rim(x)
        ybot = y_bottom(x)

        # On x=33..34, the tapering shield rests RIGHT across the front-right cut notch (y<=14)
        start_y = yf
        if x >= 33:
            ys = [y for (sx, y) in shield_pixels if sx == x]
            if ys:
                start_y = max(yf, max(ys) + 2)

        if start_y == yf:
            # Inner trough lip seam + bright upward-facing cut stave rim
            px(img, x, yf - 1, wood[0])
            if x < 18:
                px(img, x, yf, cedar[6])
            elif x < 28:
                px(img, x, yf, cedar[5])
            else:
                px(img, x, yf, cedar[4])

        # Curved exterior oak barrel staves (start_y+1 .. ybot)
        for y in range(start_y + 1, ybot):
            depth = y - yf
            span = max(1, ybot - yf)
            frac = depth / float(span)
            # Stave plank seam lines curving along barrel
            if depth in (3, 6):
                col = wood[1] if x > 22 else wood[2]
            elif frac < 0.35:
                col = wood[5] if x < 21 else wood[4]
            elif frac < 0.72:
                col = wood[4] if x < 19 else wood[3]
            else:
                col = wood[2] if x < 22 else wood[1]
            px(img, x, y, col)

        # Bottom barrel outline
        px(img, x, ybot, wood[0])

    # Four cut iron barrel hoops clamping the half-cask, riveted at the split rim
    for hx in (7, 15, 24, 31):
        yf = y_front_rim(hx)
        ybot = y_bottom(hx)
        for y in range(yf, ybot + 1):
            if (hx, y) in shield_pixels and hx >= 31:
                continue
            if y == yf:
                # Cut top of iron band flush with split rim
                px(img, hx, y, steel[5])
                px(img, hx + 1, y, steel[4])
            elif y == ybot:
                px(img, hx, y, steel[0])
                px(img, hx + 1, y, steel[0])
            else:
                frac = (y - yf) / max(1.0, float(ybot - yf))
                c_left = steel[4] if frac < 0.45 else (steel[3] if frac < 0.75 else steel[1])
                c_right = ibushi[2] if frac < 0.5 else ibushi[1]
                px(img, hx - 1, y, wood[1] if y < ybot else wood[0])
                px(img, hx, y, c_left)
                px(img, hx + 1, y, c_right)
        # Bright iron rivet just below cut rim
        if yf + 1 < ybot:
            px(img, hx, yf + 1, steel[6])

    # 6. Foreground Short Iron Runner & Mounting Stanchions (x=7..38, y=23..29)
    # Two stout iron stanchion brackets bolting barrel belly to front runner
    for sx in (12, 26):
        y_top = y_bottom(sx)
        rect(img, sx, y_top, sx + 2, 27, steel[0])
        vline(img, sx + 1, y_top, 26, steel[4])
        px(img, sx + 1, y_top + 1, steel[6])

    # Horizontal iron runner blade (x=9..34, y=27..28)
    hline(img, 9, 34, 26, steel[0])
    hline(img, 9, 24, 27, steel[5])
    hline(img, 25, 34, 27, steel[4])
    hline(img, 9, 34, 28, steel[0])

    # Short turned rear runner heel (x=7..9, y=25..27)
    rect(img, 7, 25, 9, 27, steel[0])
    px(img, 8, 25, steel[5])
    px(img, 8, 26, steel[4])
    px(img, 9, 26, steel[4])

    # Curled front iron sled runner toe (x=34..38, y=22..27)
    curl_pts = [
        (35, 27, steel[4]),
        (36, 26, steel[4]),
        (37, 25, steel[5]),
        (38, 24, steel[5]),
        (38, 23, steel[6]),
        (37, 22, steel[6]),
        (36, 23, steel[4]),
    ]
    for cx, cy, _ in curl_pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, cx + ox, cy + oy, steel[0])
    for cx, cy, cc in curl_pts:
        px(img, cx, cy, cc)
    # Restore clean blade connection at x=34
    px(img, 34, 27, steel[4])

    return img


def draw_giants_chess_knight_statue():
    """32x32 px: A black stone chess-knight statue rises from a stepped round plinth,
    its blunt muzzle and three broad mane notches outlined against the floor."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = P["kuro"]
    ibushi = P["ibushi"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Ground contact shadow under stepped round plinth
    fill_ellipse(img, 15.5, 27.3, 12.2, 3.3, pave[0])
    fill_ellipse(img, 15.5, 27.5, 10.5, 2.6, ink[0])

    # 2. Stepped Round Plinth (dark carved stone: ibushi ramp)
    # Step 1 (Lower broad circular plinth: center (15.5, 24.3), rx=10.5 -> x=5..26, ry=2.6, drop=3)
    s1_mask = set()
    s1_top = set()
    for y in range(21, 30):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy_top = (y - 24.2) / 2.6
            if dx * dx + dy_top * dy_top <= 1.0:
                s1_top.add((x, y))
                s1_mask.add((x, y))
            else:
                # Vertical cylinder extrusion down by 3px
                for lift in (1, 2, 3):
                    dy_l = (y - lift - 24.2) / 2.6
                    if dx * dx + dy_l * dy_l <= 1.0:
                        s1_mask.add((x, y))
                        break

    for (x, y) in s1_mask:
        is_edge = any(
            (nx, ny) not in s1_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, ibushi[0])
        elif (x, y) in s1_top:
            # Front lip highlight of lower step
            if (x, y + 1) not in s1_top:
                px(img, x, y, ibushi[5] if x < 17 else (ibushi[4] if x < 22 else ibushi[3]))
            else:
                px(img, x, y, ibushi[4] if x < 16 else ibushi[3])
        else:
            # Cylindrical vertical stone riser with carved block joints
            if x in (10, 18, 23):
                px(img, x, y, ibushi[1])
            elif x < 11:
                px(img, x, y, ibushi[4])
            elif x < 16:
                px(img, x, y, ibushi[3])
            elif x < 21:
                px(img, x, y, ibushi[2])
            else:
                px(img, x, y, ibushi[1])

    # Contact shadow of Step 2 onto Step 1 top plane
    fill_ellipse(img, 15.5, 23.6, 8.2, 2.0, ibushi[1])

    # Step 2 (Upper narrower round plinth step: center (15.5, 21.0), rx=7.5 -> x=8..23, ry=1.9, drop=2)
    s2_mask = set()
    s2_top = set()
    for y in range(19, 26):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.5
            dy_top = (y - 21.0) / 1.9
            if dx * dx + dy_top * dy_top <= 1.0:
                s2_top.add((x, y))
                s2_mask.add((x, y))
            else:
                for lift in (1, 2):
                    dy_l = (y - lift - 21.0) / 1.9
                    if dx * dx + dy_l * dy_l <= 1.0:
                        s2_mask.add((x, y))
                        break

    for (x, y) in s2_mask:
        is_edge = any(
            (nx, ny) not in s2_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, ibushi[0])
        elif (x, y) in s2_top:
            if (x, y + 1) not in s2_top:
                px(img, x, y, ibushi[6] if x < 16 else (ibushi[4] if x < 20 else ibushi[3]))
            else:
                px(img, x, y, ibushi[5] if x < 16 else ibushi[4])
        else:
            if x in (13, 19):
                px(img, x, y, ibushi[1])
            elif x < 14:
                px(img, x, y, ibushi[4])
            elif x < 18:
                px(img, x, y, ibushi[3])
            else:
                px(img, x, y, ibushi[2] if x < 21 else ibushi[1])

    # 3. Black Stone Chess-Knight Statue (kuro ramp)
    # Silhouette designed so the blunt muzzle on the left (x=2..8, y=8..14)
    # and all three broad mane notches on the right (y=4..8, y=10..13, y=15..18)
    # project past the upper structure and stand cleanly outlined against the floor!
    row_spans = {
        2: [(17, 19)],                      # Rear/right ear tip
        3: [(12, 14), (16, 21)],            # Front/left ear tip + crown
        4: [(11, 26)],                      # Skull crown + Mane Notch 1 top shelf
        5: [(9, 27)],                       # Forehead + Mane Notch 1 broad face
        6: [(7, 27)],                       # Snout bridge + Mane Notch 1 broad face
        7: [(5, 27)],                       # Snout bridge + Mane Notch 1 broad face
        8: [(3, 26)],                       # Blunt muzzle top bevel + Mane Notch 1 base
        9: [(2, 23)],                       # Blunt muzzle front + Mane Cleft 1 (indents 4px!)
        10: [(2, 28)],                      # Blunt muzzle front + Mane Notch 2 top shelf
        11: [(2, 29)],                      # Blunt muzzle front + Mane Notch 2 broad face
        12: [(2, 29)],                      # Blunt muzzle mouth + Mane Notch 2 broad face
        13: [(2, 29)],                      # Blunt muzzle jaw + Mane Notch 2 broad face
        14: [(3, 8), (11, 24)],             # Blunt muzzle chin + jaw gap + Mane Cleft 2 (indents 5px!)
        15: [(11, 28)],                     # Neck throat + Mane Notch 3 top shelf
        16: [(10, 28)],                     # Sculpted breast + Mane Notch 3 broad face
        17: [(10, 28)],                     # Sculpted breast + Mane Notch 3 broad face
        18: [(10, 27)],                     # Lower breast + Mane Notch 3 lower block
        19: [(10, 21)],                     # Turned chess-piece base collar (Notch 3 clears floor!)
        20: [(10, 21)],                     # Turned base collar resting on Step 2
        21: [(11, 20)],                     # Rounded front curve of knight collar base
    }

    knight_mask = set()
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                knight_mask.add((x, y))

    # Contact shadow of knight base collar on Step 2 top surface
    hline(img, 10, 21, 21, ibushi[0])
    hline(img, 11, 20, 22, ibushi[1])

    # Paint knight silhouette outline and interior 3D chiseled black-stone planes
    for (x, y) in sorted(knight_mask, key=lambda pt: (pt[1], pt[0])):
        is_outline = any(
            (nx, ny) not in knight_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            px(img, x, y, kuro[0])
            continue

        # A. Turned circular base collar (y=19..20)
        if y in (19, 20):
            if y == 19:
                # Upper collar ring ridge
                col = kuro[5] if x < 14 else (kuro[4] if x < 17 else (kuro[2] if x < 19 else kuro[1]))
            else:
                col = kuro[4] if x < 14 else (kuro[3] if x < 17 else kuro[1])
            px(img, x, y, col)
            continue

        # B. 3/4 Top Planes of Ears, Crown, Snout Bridge, and Blunt Muzzle Top
        # Sloping top plane equation: y_top_line ~ 4.2 + (17 - x) * 0.34
        snout_top_limit = 4.5 + max(0.0, (17.0 - x) * 0.36)
        if x <= 20 and y <= snout_top_limit + 1.4:
            # Polished obsidian ridge catchlight along top-left brow/nasal bridge
            if abs(y - (snout_top_limit + 0.1)) < 0.65 and 4 <= x <= 16:
                px(img, x, y, kuro[7])
            elif x <= 15:
                px(img, x, y, kuro[6] if y <= snout_top_limit + 0.8 else kuro[5])
            else:
                px(img, x, y, kuro[5])
            continue

        # C. Three Broad Mane Notches (x >= 21) & Vertical Neck-Mane Furrow (x == 20..21)
        if x >= 21:
            # Deep chiseled furrow separating arched neck cylinder from broad stone mane blocks
            if x == 21 and 6 <= y <= 18:
                px(img, x, y, kuro[1])
                continue
            # 3/4 top bevels of each broad mane notch catching overhead top-left light!
            if (y == 5 and x >= 22) or (y == 10 and x >= 23) or (y == 15 and x >= 24):
                px(img, x, y, kuro[5] if x < 26 else kuro[4])
                continue
            # Chiseled vertical block faces of the 3 mane notches
            if x <= 23:
                px(img, x, y, kuro[3])
            elif x <= 25:
                px(img, x, y, kuro[2])
            else:
                px(img, x, y, kuro[1])
            continue

        # D. Blunt Muzzle Front, Nostril, Mouth & Cheek (x <= 10, y=9..13)
        if x <= 9 and 9 <= y <= 13:
            if y == 9:
                # Top-front bevel of blunt muzzle
                px(img, x, y, kuro[6] if x <= 6 else kuro[5])
            elif y == 12 and 3 <= x <= 7:
                # Chiseled horizontal mouth cleft
                px(img, x, y, kuro[0] if x <= 5 else kuro[1])
            elif y == 13:
                # Blocky lower jaw lip
                px(img, x, y, kuro[4] if x <= 6 else kuro[3])
            elif x in (3, 4):
                # Flat blunt front facet of muzzle facing left
                px(img, x, y, kuro[4] if y == 10 else kuro[3])
            else:
                px(img, x, y, kuro[3])
            continue

        # E. Sculpted Cheek, Fierce Carved Eye & Arched Neck/Breast Column (x=10..20)
        if y <= 13:
            # Head & cheek facets
            if x < 14:
                px(img, x, y, kuro[4] if y < 12 else kuro[3])
            elif x < 18:
                px(img, x, y, kuro[3] if y < 11 else kuro[2])
            else:
                px(img, x, y, kuro[2])
        else:
            # Sweeping Staunton knight chest & neck (y=14..18)
            if x <= 12:
                # Bright top-left lit breastbone ridge
                px(img, x, y, kuro[5] if x == 11 else kuro[4])
            elif x <= 15:
                px(img, x, y, kuro[4] if y < 17 else kuro[3])
            elif x <= 18:
                px(img, x, y, kuro[3] if x == 16 else kuro[2])
            else:
                px(img, x, y, kuro[1])

    # Explicit crisp carved details on the black stone knight
    # Ear inner bevel highlights so ears don't collapse into outline
    px(img, 13, 4, kuro[5])
    px(img, 18, 3, kuro[5])
    px(img, 18, 4, kuro[4])
    # Nostril pit & rim glint on blunt muzzle
    px(img, 5, 10, kuro[0])
    px(img, 6, 10, kuro[5])
    # Recessed stone eye socket & fierce stone pupil/lid highlight
    px(img, 11, 7, kuro[1])
    px(img, 12, 7, kuro[0])
    px(img, 13, 7, kuro[1])
    px(img, 11, 8, kuro[0])
    px(img, 12, 8, kuro[6])
    px(img, 13, 8, kuro[2])
    # Subtle ancient stone weather/chisel ticks on chest & middle mane notch
    px(img, 14, 16, kuro[2])
    px(img, 14, 17, kuro[5])
    px(img, 25, 12, kuro[1])
    px(img, 26, 12, kuro[3])
    # Collar separation groove at y=18..19
    hline(img, 11, 20, 18, kuro[1])
    px(img, 11, 18, kuro[3])
    px(img, 12, 18, kuro[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-slate-lunch-rack", (32, 48), draw_dwarven_slate_lunch_rack()),
        ("fa-split-cask-shield-sled", (48, 32), draw_split_cask_shield_sled()),
        ("fa-giants-chess-knight-statue", (32, 32), draw_giants_chess_knight_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()