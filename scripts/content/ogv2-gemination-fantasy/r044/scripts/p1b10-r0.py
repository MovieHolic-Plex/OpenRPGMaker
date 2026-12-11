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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgba[:3] for cols in P.values() for rgba in cols}
TRANSPARENT = (0, 0, 0, 0)


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def blit_map(img, x0, y0, rows, legend):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Missing legend key: {ch!r}")
            pset(img, x0 + dx, y0 + dy, legend[ch])


def fill_ellipse(img, cx, cy, rx, ry, color):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                pset(img, x, y, color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count < 100:
        raise ValueError(f"{sprite_id}: sprite appears empty ({opaque_count} px)")


def draw_rum_bottle(img, x0, y0):
    legend = {
        "c": P["wood"][1],
        "S": P["straw"][5],
        "s": P["straw"][3],
        "G": P["green"][0],
        "5": P["green"][5],
        "4": P["green"][4],
        "3": P["green"][3],
        "2": P["green"][2],
        "1": P["green"][1],
        "0": P["foliage"][0],
        "W": P["coolwhite"][5],
    }
    rows = [
        "..cccc..",
        "..cSsc..",
        ".G5432G.",
        "..G42G..",
        ".G5W43G.",
        "G4W5321G",
        "G453321G",
        "G343221G",
        "G332211G",
        "G232110G",
        "G221110G",
        ".GGGGGG.",
    ]
    blit_map(img, x0, y0, rows, legend)


def make_barnacle_bottle_rack():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow matching the triangular carrier base
    draw.polygon([(3, 21), (29, 21), (22, 30), (11, 30)], fill=P["pavement"][0])
    draw.polygon([(4, 21), (28, 21), (21, 29), (12, 29)], fill=P["asphalt"][0])
    draw.polygon([(6, 21), (26, 21), (19, 28), (13, 28)], fill=P["ink"][0])

    # 2. Back horizontal teak carrier wall and shadowed interior cavity
    hline(img, 3, 28, 10, P["wood"][0])
    hline(img, 3, 15, 11, P["cedar"][5])
    hline(img, 16, 28, 11, P["floorwood"][4])
    pset(img, 2, 11, P["wood"][0])
    pset(img, 29, 11, P["wood"][0])
    hline(img, 3, 28, 12, P["floorwood"][3])
    pset(img, 2, 12, P["wood"][0])
    pset(img, 29, 12, P["wood"][0])

    for y in range(13, 22):
        inset = max(0, y - 13)
        xl = 3 + inset
        xr = 28 - inset
        if xl <= xr:
            hline(img, xl, xr, y, P["darkwood"][0])

    # 3. Back-left and back-right squat green rum bottles
    draw_rum_bottle(img, 3, 4)
    draw_rum_bottle(img, 21, 4)

    # 4. High cutout teak handle rising from central divider
    handle_legend = {
        "_": TRANSPARENT,
        "O": P["wood"][0],
        "C": P["cedar"][5],
        "5": P["floorwood"][5],
        "4": P["floorwood"][4],
        "3": P["floorwood"][3],
        "2": P["wood"][3],
        "1": P["wood"][2],
    }
    handle_rows = [
        ".OOOOOOOO.",
        "OC5544432O",
        "O44OOOO32O",
        "O4O____O2O",
        "O4O____O2O",
        "O3OOOOOO2O",
        "O44C54432O",
        "O43333221O",
        ".O333221O.",
        ".O332211O.",
        "..O3221O..",
    ]
    blit_map(img, 11, 1, handle_rows, handle_legend)

    # 3-way internal teak divider slats separating the three bottle slots
    for i in range(6):
        pset(img, 11 - i, 12 + (i // 2), P["cedar"][4])
        pset(img, 11 - i, 13 + (i // 2), P["wood"][0])
        pset(img, 20 + i, 12 + (i // 2), P["floorwood"][3])
        pset(img, 20 + i, 13 + (i // 2), P["wood"][0])

    # 5. Front-center squat green rum bottle sitting in the front pocket
    draw_rum_bottle(img, 12, 9)

    # 6. Triangular teak carrier 3/4 top rim, angled plank walls, and feet
    for x in range(2, 30):
        if x <= 13:
            y_rim = 13 + ((x - 2) * 7) // 11
        elif x <= 18:
            y_rim = 20
        else:
            y_rim = 20 - ((x - 18) * 7) // 11

        # Top inner outline and 3/4 lit top plane of carrier rim
        pset(img, x, y_rim, P["wood"][0])
        if x == 2 or x == 29:
            vline(img, x, y_rim, y_rim + 8, P["wood"][0])
            continue

        if x <= 13:
            pset(img, x, y_rim + 1, P["cedar"][5])
        elif x <= 18:
            pset(img, x, y_rim + 1, P["floorwood"][5] if x <= 15 else P["floorwood"][4])
        else:
            pset(img, x, y_rim + 1, P["floorwood"][4] if x <= 23 else P["floorwood"][3])

        # Vertical front faces of left plank, front foot post, and right plank
        wall_h = 8 if 13 <= x <= 18 else 6
        for dy in range(2, wall_h + 1):
            yy = y_rim + dy
            if x < 13:
                if dy == 4:
                    col = P["wood"][2]
                elif dy < 4:
                    col = P["floorwood"][4] if (x + dy) % 3 != 0 else P["floorwood"][5]
                else:
                    col = P["floorwood"][3]
            elif x <= 18:
                if x == 13:
                    col = P["wood"][2]
                elif x == 14:
                    col = P["floorwood"][4]
                elif x <= 16:
                    col = P["floorwood"][3] if dy != 5 else P["wood"][2]
                else:
                    col = P["wood"][3] if dy != 5 else P["wood"][1]
            else:
                if dy == 4:
                    col = P["wood"][1]
                elif dy < 4:
                    col = P["floorwood"][2] if x < 24 else P["wood"][4]
                else:
                    col = P["wood"][3] if x < 24 else P["wood"][2]
            pset(img, x, yy, col)

        pset(img, x, y_rim + wall_h + 1, P["wood"][0])

    # Small side corner feet at back-left and back-right + brass corner rivets
    for fx in (3, 4, 5):
        pset(img, fx, 20, P["floorwood"][3])
        pset(img, fx, 21, P["wood"][0])
    pset(img, 6, 20, P["wood"][0])
    for fx in (26, 27, 28):
        pset(img, fx, 20, P["wood"][2])
        pset(img, fx, 21, P["wood"][0])
    pset(img, 25, 20, P["wood"][0])

    pset(img, 5, 16, P["yellow"][4])
    pset(img, 11, 20, P["yellow"][4])
    pset(img, 20, 20, P["yellow"][2])
    pset(img, 26, 16, P["yellow"][2])

    # 7. White cluster of volcano-cone barnacles encrusted on the front foot
    barnacle_legend = {
        "o": P["white"][0],
        "s": P["stone"][1],
        "p": P["stone"][0],
        "6": P["white"][6],
        "5": P["white"][5],
        "4": P["white"][4],
        "3": P["white"][3],
        "2": P["white"][2],
    }
    barnacle_rows = [
        ".ooo......",
        "o6p4ooo...",
        "o6546p4oo.",
        "oo466546po",
        "o5o654353s",
        "o3so43s32s",
        ".ss.sss.ss",
    ]
    blit_map(img, 12, 23, barnacle_rows, barnacle_legend)

    return img


def make_coconut_split_basket():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Ground contact shadow under low oval wicker basket
    fill_ellipse(img, 15.5, 28.5, 12.0, 2.2, P["pavement"][0])
    fill_ellipse(img, 15.5, 28.3, 10.5, 1.7, P["asphalt"][0])
    fill_ellipse(img, 15.5, 28.0, 8.5, 1.2, P["ink"][0])

    # 2. Low tarred wicker basket back rim, side loop handles, and dark bowl
    fill_ellipse(img, 15.5, 15.5, 13.2, 5.2, P["darkwood"][0])
    fill_ellipse(img, 15.5, 15.5, 12.2, 4.2, P["asphalt"][2])
    fill_ellipse(img, 15.5, 16.0, 11.2, 3.6, P["darkwood"][0])

    # Braided tar texture along exposed back rim
    for x in range(4, 28):
        for y in range(10, 15):
            if img.getpixel((x, y)) == P["asphalt"][2]:
                col = P["darkwood"][3] if (x + y) % 3 == 0 else (
                    P["asphalt"][3] if x < 16 else P["darkwood"][2]
                )
                pset(img, x, y, col)

    # Tarred wicker side ear handles
    ear_left = [
        ".OO",
        "O32",
        "O21",
        "O12",
        ".OO",
    ]
    ear_right = [
        "OO.",
        "22O",
        "12O",
        "11O",
        "OO.",
    ]
    ear_legend = {
        "O": P["darkwood"][0],
        "3": P["asphalt"][3],
        "2": P["darkwood"][3],
        "1": P["darkwood"][1],
    }
    blit_map(img, 1, 14, ear_left, ear_legend)
    blit_map(img, 28, 14, ear_right, ear_legend)

    # Background brown coconut shell domes tucked behind the 3 main halves
    fill_ellipse(img, 10.5, 10.5, 3.5, 3.0, P["wood"][0])
    fill_ellipse(img, 10.5, 10.8, 2.6, 2.2, P["wood"][2])
    fill_ellipse(img, 20.5, 10.5, 3.5, 3.0, P["wood"][0])
    fill_ellipse(img, 20.5, 10.8, 2.6, 2.2, P["wood"][2])

    # 3. Three coconut halves on edge with three broad white crescents
    # breaking the brown outline above the basket rim
    coco_legend = {
        "W": P["white"][0],
        "6": P["white"][6],
        "5": P["white"][5],
        "4": P["white"][4],
        "3": P["white"][3],
        "2": P["white"][2],
        "c": P["cream"][2],
        "m": P["cream"][1],
        "O": P["wood"][0],
        "H": P["cha"][5],
        "h": P["cha"][4],
        "b": P["cha"][3],
        "B": P["wood"][3],
        "d": P["wood"][2],
        "k": P["wood"][1],
    }

    left_coco = [
        "..WWWWW..",
        ".W66665W.",
        "W6666554W",
        "W654cc34W",
        "W54cmm3dO",
        "OH43bbBdO",
        "OHhbbBBdO",
        "OhhbBBddO",
        "OhbBBddkO",
        "ObBBddkkO",
        ".OBddkkO.",
        ".OBdkkkO.",
        "..OOOOO..",
    ]
    right_coco = [
        "..WWWWW..",
        ".W66655W.",
        "W6555543W",
        "W54cc343W",
        "Obcmm343W",
        "OhbbB32dO",
        "OhbBBBddO",
        "ObBBdddkO",
        "OBBdddkkO",
        "OBdddkkkO",
        ".OddkkkO.",
        ".OdkkkkO.",
        "..OOOOO..",
    ]
    center_coco = [
        "..WWWWWW..",
        ".W666665W.",
        "W66666554W",
        "W66554454W",
        "W65ccmm43W",
        "W54cmmm34W",
        "OH4bbbB3dO",
        "OHhhbbBBdO",
        "OHhbbBBddO",
        "OhhbBBddkO",
        "OhbBBddkkO",
        "ObBBddkkkO",
        ".OBddkkkO.",
        ".OBdkkkkO.",
        "..OOOOOO..",
    ]

    blit_map(img, 3, 6, left_coco, coco_legend)
    blit_map(img, 20, 6, right_coco, coco_legend)
    blit_map(img, 11, 4, center_coco, coco_legend)

    # 4. Front braided tarred rim, red woven front band, and tarred wicker base
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        y_rim = int(round(18.4 - 2.8 * (dx * dx)))

        if x == 3 or x == 28:
            vline(img, x, y_rim, y_rim + 6, P["darkwood"][0])
            continue

        # Top outline of front rim
        pset(img, x, y_rim, P["darkwood"][0])

        # 2px braided tarred wicker rim
        for rdy in (1, 2):
            phase = (x + rdy) % 3
            if x < 16:
                col = P["asphalt"][3] if phase == 0 else (
                    P["darkwood"][4] if phase == 1 else P["darkwood"][2]
                )
            else:
                col = P["darkwood"][3] if phase == 0 else (
                    P["asphalt"][2] if phase == 1 else P["darkwood"][1]
                )
            pset(img, x, y_rim + rdy, col)

        # Upper seam of red woven front band
        pset(img, x, y_rim + 3, P["red"][0])

        # 4px tall red woven front band
        for bdy in range(4, 8):
            yy = y_rim + bdy
            weave = (x + 2 * bdy) % 4
            if x < 15:
                if weave == 0:
                    col = P["red"][1]
                elif weave == 1:
                    col = P["red"][5] if bdy == 4 else P["red"][4]
                else:
                    col = P["red"][3]
            elif x < 22:
                if weave == 0:
                    col = P["red"][1]
                elif weave == 1:
                    col = P["red"][4] if x < 18 else P["red"][3]
                else:
                    col = P["red"][2]
            else:
                if weave == 0:
                    col = P["red"][0]
                elif weave == 1:
                    col = P["red"][2]
                else:
                    col = P["red"][1]
            pset(img, x, yy, col)

        # Lower seam below red band
        pset(img, x, y_rim + 8, P["darkwood"][0])

        # Tapered tarred wicker base rows
        taper = 1 if (x == 4 or x == 27) else 0
        if not taper:
            for tdy in (9, 10):
                yy = y_rim + tdy
                if (x == 5 or x == 26) and tdy == 10:
                    pset(img, x, yy, P["darkwood"][0])
                else:
                    chk = (x + tdy) % 2
                    if x < 16:
                        col = P["darkwood"][3] if chk == 0 else P["asphalt"][2]
                    else:
                        col = P["darkwood"][2] if chk == 0 else P["darkwood"][1]
                    pset(img, x, yy, col)
            if x not in (5, 26):
                pset(img, x, y_rim + 11, P["darkwood"][0])

    return img


def make_captains_cabin_fan():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Soft opaque contact shadow under the squat teak pedestal
    fill_ellipse(img, 11.5, 28.5, 8.8, 2.1, P["pavement"][0])
    fill_ellipse(img, 11.5, 28.4, 7.6, 1.6, P["asphalt"][0])
    fill_ellipse(img, 11.5, 28.2, 6.0, 1.1, P["ink"][0])

    # 2. Squat teak pedestal: wide 3/4 oval/octagonal base + central gear housing
    # Top cap of rear support post peeking above brass hub
    hline(img, 10, 12, 4, P["wood"][0])
    pset(img, 9, 5, P["wood"][0])
    hline(img, 10, 12, 5, P["cedar"][5])
    pset(img, 13, 5, P["wood"][0])

    # Wide 3/4 base top plane (y=22..25) and front plinth face (y=25..29)
    hline(img, 6, 16, 22, P["wood"][0])
    hline(img, 4, 5, 23, P["wood"][0])
    hline(img, 6, 11, 23, P["cedar"][5])
    hline(img, 12, 16, 23, P["floorwood"][4])
    hline(img, 17, 18, 23, P["wood"][0])

    pset(img, 3, 24, P["wood"][0])
    hline(img, 4, 10, 24, P["floorwood"][5])
    hline(img, 11, 15, 24, P["floorwood"][4])
    hline(img, 16, 18, 24, P["floorwood"][3])
    pset(img, 19, 24, P["wood"][0])

    pset(img, 3, 25, P["wood"][0])
    hline(img, 4, 6, 25, P["floorwood"][4])
    hline(img, 7, 15, 25, P["cedar"][5])
    hline(img, 16, 18, 25, P["floorwood"][3])
    pset(img, 19, 25, P["wood"][0])

    # Vertical moulded plinth front face
    for y in (26, 27, 28):
        for x in range(3, 20):
            if x == 3 or x == 19:
                pset(img, x, y, P["wood"][0])
                continue
            if y == 28 and (x <= 5 or x >= 17):
                pset(img, x, y, P["wood"][0])
                continue
            if x < 9:
                col = P["floorwood"][4] if y == 26 else P["floorwood"][3]
            elif x < 14:
                col = P["floorwood"][3] if y == 26 else P["wood"][4]
            else:
                col = P["wood"][3] if y == 26 else P["wood"][2]
            pset(img, x, y, col)

    hline(img, 6, 16, 29, P["wood"][0])
    # Small brass nameplate on front of teak pedestal base
    pset(img, 10, 27, P["yellow"][4])
    pset(img, 11, 27, P["yellow"][3])
    pset(img, 12, 27, P["yellow"][2])

    # Squat teak gear-box column sitting on the base top plane
    for y in range(13, 24):
        pset(img, 7, y, P["wood"][0])
        pset(img, 15, y, P["wood"][0])
        for x in range(8, 15):
            if y == 23:
                col = P["wood"][2] if x >= 12 else P["floorwood"][2]
            elif x <= 9:
                col = P["floorwood"][4]
            elif x <= 12:
                col = P["floorwood"][3]
            else:
                col = P["wood"][3] if x == 13 else P["wood"][2]
            pset(img, x, y, col)
    hline(img, 8, 14, 24, P["wood"][1])

    # 3. Bent hand crank projecting from the right side of the pedestal
    crank_legend = {
        "Y": P["yellow"][0],
        "y": P["yellow"][4],
        "g": P["yellow"][2],
        "S": P["steel"][0],
        "5": P["steel"][5],
        "4": P["steel"][4],
        "2": P["steel"][2],
        "O": P["wood"][0],
        "C": P["cedar"][5],
        "F": P["floorwood"][3],
        "w": P["wood"][3],
    }
    crank_rows = [
        "..........OOOOY.",
        "........SSCCFFyY",
        "........S54FFwgY",
        "........S5SOOOOY",
        "........S5S.....",
        "........S4S.....",
        "YYY.....S4S.....",
        "yySSSSSSS4S.....",
        "gg55544442S.....",
        "YYSSSSSSSSS.....",
    ]
    blit_map(img, 15, 13, crank_rows, crank_legend)

    # 4. Four broad blue paddle blades + brass clamps + central 3/4 brass hub
    fan_legend = {
        "O": P["blue"][0],
        "5": P["blue"][5],
        "4": P["blue"][4],
        "3": P["blue"][3],
        "2": P["blue"][2],
        "1": P["blue"][1],
        "Y": P["yellow"][0],
        "B": P["yellow"][5],
        "y": P["yellow"][4],
        "g": P["yellow"][3],
        "d": P["yellow"][2],
        "k": P["yellow"][1],
    }

    blade_tl = [
        "..OOOO...",
        ".O5554O..",
        "O544443O.",
        "O544343O.",
        "O443332O.",
        ".O333322O",
        "..O222ygY",
        "...OOOOdY",
    ]
    blade_tr = [
        "...OOOO..",
        "..O5443O.",
        ".O543332O",
        ".O433232O",
        ".O433221O",
        "O332221O.",
        "Ygd221O..",
        "YdOOOO...",
    ]
    blade_bl = [
        "...OOOOyY",
        "..O443ygY",
        ".O543332O",
        "O543332O.",
        "O433232O.",
        "O432221O.",
        ".O3221O..",
        "..OOOO...",
    ]
    blade_br = [
        "YdOOOO...",
        "Ygd332O..",
        "O433222O.",
        ".O432221O",
        ".O322121O",
        ".O322111O",
        "..O211O..",
        "...OOOO..",
    ]
    brass_hub = [
        "..YYY..",
        ".YyByY.",
        "YyBBygY",
        "YBygdgY",
        "YydBgdY",
        "YggkdkY",
        ".YddkY.",
        "..YYY..",
    ]

    blit_map(img, 1, 1, blade_tl, fan_legend)
    blit_map(img, 13, 1, blade_tr, fan_legend)
    blit_map(img, 1, 12, blade_bl, fan_legend)
    blit_map(img, 13, 12, blade_br, fan_legend)
    blit_map(img, 8, 6, brass_hub, fan_legend)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-barnacle-bottle-rack": make_barnacle_bottle_rack(),
        "fa-coconut-split-basket": make_coconut_split_basket(),
        "fa-captains-cabin-fan": make_captains_cabin_fan(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()