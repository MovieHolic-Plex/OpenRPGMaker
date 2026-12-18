import math
import os
from pathlib import Path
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def stamp_grid(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                px(img, ox + dx, oy + dy, cmap[ch])


def draw_moon_rabbit_drum() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = RAMPS["red"]
    cream = RAMPS["cream"]
    wood = RAMPS["wood"]
    gold = RAMPS["yellow"]
    shad = RAMPS["pavement"]

    # Soft opaque ground contact shadow under flat heel
    draw.rectangle([7, 27, 24, 27], fill=shad[1])
    draw.rectangle([5, 28, 26, 29], fill=shad[1])
    draw.rectangle([7, 28, 24, 29], fill=shad[0])
    draw.rectangle([8, 30, 23, 30], fill=shad[1])
    draw.rectangle([10, 30, 21, 30], fill=shad[0])

    # Front-face geometry for thick red crescent stand + flat heel
    def in_front_crescent(x: int, y: int) -> bool:
        dx = x - 15.5
        outer = (dx / 12.1) ** 2 + ((y - 16.5) / 11.8) ** 2 <= 1.0
        inner = (dx / 7.0) ** 2 + ((y - 13.0) / 9.6) ** 2 < 1.0
        tips = (y == 6 and x in (11, 20))
        heel_front = (27 <= y <= 29 and 7 <= x <= 24) and not (y == 29 and x in (7, 24))
        return (outer and not inner) or tips or heel_front

    def in_heel_top(x: int, y: int) -> bool:
        return 24 <= y <= 26 and 7 <= x <= 24 and not (y == 24 and x in (7, 24))

    # Extrude backward by dz in 0..4 (upward in screen space) for 3/4 top-down depth
    crescent_3d: set[tuple[int, int]] = set()
    crescent_front: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            if in_front_crescent(x, y):
                crescent_front.add((x, y))
                crescent_3d.add((x, y))
            elif in_heel_top(x, y) or any(in_front_crescent(x, y + dz) for dz in range(1, 5)):
                crescent_3d.add((x, y))

    # Render thick red crescent stand with 3/4 top planes, directional shading, and red[0] outline
    for (x, y) in crescent_3d:
        is_border = any(
            (x + nx, y + ny) not in crescent_3d
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, red[0])
            continue

        if (x, y) not in crescent_front:
            # 3/4 top-facing surface of crescent horns, shoulders, inner cradle, and flat heel ledge
            if x < 14:
                c = red[5] if y < 14 or y >= 24 else red[4]
            elif x < 21:
                c = red[4]
            else:
                c = red[4] if y < 10 else red[3]
            px(img, x, y, c)
        else:
            # Front vertical face of crescent and flat heel
            top_ridge = (x, y - 1) in crescent_3d and (x, y - 1) not in crescent_front
            if top_ridge:
                c = red[5] if x < 16 else red[4]
            elif y >= 27:
                # Flat heel front step
                if y == 27:
                    c = red[4] if x < 14 else (red[3] if x < 20 else red[2])
                else:
                    c = red[2] if x < 15 else red[1]
            else:
                # Curved front volume of thick crescent arms & belly
                light = (15.5 - x) * 0.45 + (17.0 - y) * 0.55
                if light > 4.5:
                    c = red[4]
                elif light > 0.5:
                    c = red[3]
                elif light > -4.0:
                    c = red[2]
                else:
                    c = red[1]
            px(img, x, y, c)

    # Crisp step line defining the flat heel platform
    hline(img, 8, 12, 26, red[4])
    hline(img, 19, 23, 26, red[3])
    hline(img, 8, 23, 29, red[0])

    # Drum geometry nestled inside the crescent hollow (tips at y=2 reach 4px above drum at y=6)
    def in_front_drum(x: int, y: int) -> bool:
        return ((x - 15.5) / 7.1) ** 2 + ((y - 16.0) / 6.3) ** 2 <= 1.0

    drum_front: set[tuple[int, int]] = {
        (x, y) for y in range(32) for x in range(32) if in_front_drum(x, y)
    }
    drum_barrel: set[tuple[int, int]] = {
        (x, y)
        for y in range(32)
        for x in range(32)
        if (x, y) not in drum_front
        and any(in_front_drum(x, y + dz) for dz in range(1, 5))
    }

    # Render 3/4 top barrel plane of the drum (lacquered dark wood + stretched cream hide collar)
    for (x, y) in drum_barrel:
        is_top_edge = any(
            (x + nx, y + ny) not in drum_barrel and (x + nx, y + ny) not in drum_front
            for nx, ny in ((-1, 0), (1, 0), (0, -1))
        )
        near_head = (x, y + 1) in drum_front or (x, y + 2) in drum_front
        if is_top_edge:
            # Use wood[0] along exposed upper barrel edge, red[0] where tucked into cradle
            px(img, x, y, wood[0] if y <= 9 else red[0])
        elif near_head:
            # Cream rawhide collar stretched back over top rim
            px(img, x, y, cream[4] if x < 15 else (cream[3] if x < 19 else cream[2]))
        else:
            # Curved wooden drum shell top plane
            px(img, x, y, wood[5] if x < 14 else (wood[4] if x < 18 else wood[3]))

    # Brass drum tacks along the top rawhide collar
    for tx, ty, tc in ((12, 9, gold[4]), (14, 8, gold[5]), (17, 8, gold[4]), (19, 9, gold[3])):
        if (tx, ty) in drum_barrel:
            px(img, tx, ty, tc)

    # Side brass mounting brackets locking drum into crescent arms
    px(img, 8, 15, gold[3])
    px(img, 8, 16, gold[1])
    px(img, 23, 15, gold[2])
    px(img, 23, 16, gold[0])

    # Render front cream drumhead filling the hollow
    for (x, y) in drum_front:
        is_rim = any(
            (x + nx, y + ny) not in drum_front
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_rim:
            px(img, x, y, cream[0])
            continue

        # Top-left lit spherical/drumskin shading across 5 cream tones
        dx = x - 13.5
        dy = y - 14.0
        dist = math.hypot(dx, dy)
        if dist < 2.6:
            c = cream[6]
        elif dist < 5.0:
            c = cream[5]
        elif dist < 6.8:
            c = cream[4]
        elif dist < 8.3:
            c = cream[3]
        else:
            c = cream[2]
        px(img, x, y, c)

    # Subtle cream-toned moon-rabbit stamp in center of cream drumhead
    rabbit_rows = [
        "..2.3.",
        "...22.",
        ".223..",
        ".2332.",
        "..2333",
        "..223.",
    ]
    stamp_grid(img, 13, 13, rabbit_rows, {"2": cream[2], "3": cream[3]})

    return img


def draw_lily_bulb_offering() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Plum ramp using pink[0] (#3c1c38) dark outline + deep plum tones
    plum = [
        RAMPS["pink"][0],      # 0: #3c1c38 darkest plum outline
        RAMPS["rooftile"][1],  # 1: #562945 deep plum shadow
        RAMPS["pink"][1],      # 2: #6a3050 mid-dark plum
        RAMPS["pink"][2],      # 3: #984c6a mid-light plum rim
        RAMPS["pink"][3],      # 4: #c47088 bright plum rim
        RAMPS["pink"][4],      # 5: #e09aa8 specular plum glint
    ]
    cream = RAMPS["cream"]
    ivory_hi = RAMPS["white"][6]  # #fcfaf4 crisp ivory highlight
    shad = RAMPS["pavement"]

    # Soft ground contact shadow beneath low offering plate
    hline(img, 3, 28, 13, shad[1])
    hline(img, 5, 26, 14, shad[1])
    hline(img, 7, 24, 14, shad[0])
    hline(img, 9, 22, 15, shad[1])

    # Low pedestal ring-foot of the plum plate
    hline(img, 8, 23, 13, plum[0])
    hline(img, 9, 15, 13, plum[2])
    hline(img, 16, 22, 13, plum[1])
    hline(img, 9, 22, 14, plum[0])

    # Low plum offering plate: 3/4 top ellipse + curved front lip thickness
    for y in range(6, 14):
        for x in range(2, 30):
            dx = x - 15.5
            in_top = (dx / 13.6) ** 2 + ((y - 9.0) / 3.1) ** 2 <= 1.0
            in_lip = y >= 9 and (dx / 13.1) ** 2 + ((y - 10.1) / 3.0) ** 2 <= 1.0
            if not (in_top or in_lip):
                continue

            # Check outer plate silhouette
            edge = False
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ndx = (x + nx) - 15.5
                nt = (ndx / 13.6) ** 2 + (((y + ny) - 9.0) / 3.1) ** 2 <= 1.0
                nl = (y + ny) >= 9 and (ndx / 13.1) ** 2 + (((y + ny) - 10.1) / 3.0) ** 2 <= 1.0
                if not (nt or nl):
                    edge = True
                    break

            if edge:
                px(img, x, y, plum[0])
            elif not in_top:
                # Front thickness face of the low dish
                px(img, x, y, plum[2] if x < 14 else (plum[1] if x < 24 else plum[0]))
            else:
                # Top surface of plate: raised outer rim + recessed inner offering well
                well = (dx / 10.2) ** 2 + ((y - 9.2) / 1.9) ** 2 <= 1.0
                if well:
                    px(img, x, y, plum[1] if x < 17 else plum[0])
                else:
                    if y <= 8 and x < 12:
                        c = plum[5] if (6 <= x <= 9 and y == 7) else plum[4]
                    elif x < 19 and y <= 10:
                        c = plum[3]
                    elif x < 25:
                        c = plum[2]
                    else:
                        c = plum[1]
                    px(img, x, y, c)

    # Front rim highlight separating plate top plane from front lip
    hline(img, 6, 14, 11, plum[4])
    hline(img, 15, 22, 11, plum[3])
    hline(img, 23, 26, 11, plum[2])

    # Ivory lily bulb pixel maps: overlapping fleshy scales rising into blunt points
    bulb_cmap = {
        "O": cream[0],
        "1": cream[1],
        "2": cream[2],
        "3": cream[3],
        "4": cream[4],
        "5": cream[5],
        "6": cream[6],
        "7": ivory_hi,
    }

    bulb_back = [
        "....OO....",
        ".OO.65.OO.",
        "O65165143O",
        "O76514253O",
        "O65416523O",
        "O54276542O",
        ".O426543O.",
        ".O324432O.",
        "..OOOOOO..",
    ]

    bulb_left = [
        "...OOO....",
        ".OO675OOO.",
        "O65164153O",
        "O76515423O",
        "O65176542O",
        "O54165432O",
        ".O425543O.",
        ".O324332O.",
        "..OOOOOO..",
    ]

    bulb_right = [
        "....OOO...",
        ".OOO654OO.",
        "O65154143O",
        "O76414253O",
        "O65265423O",
        "O54265432O",
        ".O425432O.",
        ".O323321O.",
        "..OOOOOO..",
    ]

    # Contact shadow in dish well under bulbs
    draw.rectangle([6, 9, 25, 10], fill=plum[0])

    # Stamp back-center bulb first, then slightly overlapping front-left and front-right bulbs
    stamp_grid(img, 11, 1, bulb_back, bulb_cmap)
    stamp_grid(img, 4, 2, bulb_left, bulb_cmap)
    stamp_grid(img, 18, 2, bulb_right, bulb_cmap)

    return img


def draw_waveback_pew() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = RAMPS["cedar"]
    blue = RAMPS["blue"]
    shad = RAMPS["pavement"]

    # Ground contact shadow beneath bench legs and span
    draw.rectangle([4, 28, 13, 30], fill=shad[1])
    draw.rectangle([5, 29, 10, 30], fill=shad[0])
    draw.rectangle([34, 28, 43, 30], fill=shad[1])
    draw.rectangle([37, 29, 42, 30], fill=shad[0])
    hline(img, 13, 34, 29, shad[1])

    # Recessed back cedar legs (3/4 depth)
    for lx in (10, 35):
        draw.rectangle([lx, 24, lx + 2, 27], fill=cedar[0])
        vline(img, lx + 1, 24, 26, cedar[2] if lx < 24 else cedar[1])

    # Under-seat cedar apron rail
    draw.rectangle([8, 24, 39, 25], fill=cedar[0])
    hline(img, 9, 25, 24, cedar[3])
    hline(img, 26, 38, 24, cedar[2])

    # Front pale cedar legs with 3D front + right-side faces
    # Left front leg
    draw.rectangle([5, 23, 9, 29], fill=cedar[0])
    draw.rectangle([6, 24, 7, 28], fill=cedar[5])
    vline(img, 7, 25, 28, cedar[4])
    vline(img, 8, 24, 28, cedar[2])

    # Right front leg
    draw.rectangle([38, 23, 42, 29], fill=cedar[0])
    draw.rectangle([39, 24, 40, 28], fill=cedar[4])
    vline(img, 40, 25, 28, cedar[3])
    vline(img, 41, 24, 28, cedar[2])

    # Broad bare pale cedar seat: 3/4 top plane (y=15..21) + front plank thickness (y=22..23)
    draw.rectangle([3, 15, 44, 23], fill=cedar[0])
    px(img, 3, 15, (0, 0, 0, 0))
    px(img, 44, 15, (0, 0, 0, 0))
    px(img, 4, 15, cedar[0])
    px(img, 43, 15, cedar[0])

    # Fill broad bare seat top plane (y=16..20) + front top bevel (y=21)
    for y in range(16, 21):
        for x in range(4, 44):
            if x < 14 and y <= 18:
                c = cedar[6]
            elif x < 34:
                c = cedar[5]
            elif x < 41:
                c = cedar[4]
            else:
                c = cedar[3]
            px(img, x, y, c)

    # Subtle planed cedar plank seams & grain on bare seat
    hline(img, 5, 21, 18, cedar[4])
    hline(img, 25, 42, 18, cedar[4])
    hline(img, 10, 17, 17, cedar[6])
    hline(img, 27, 33, 19, cedar[6])
    hline(img, 37, 42, 20, cedar[3])

    # Bright top-front bevel edge of seat (y=21) and shaded front plank thickness (y=22)
    hline(img, 4, 29, 21, cedar[6])
    hline(img, 30, 40, 21, cedar[5])
    hline(img, 41, 43, 21, cedar[4])

    hline(img, 4, 24, 22, cedar[4])
    hline(img, 25, 38, 22, cedar[3])
    hline(img, 39, 43, 22, cedar[2])

    # Subtle shadow cast along back of seat, broken by bright light under the open wave crest
    hline(img, 5, 19, 16, cedar[4])
    hline(img, 20, 32, 16, cedar[6])
    hline(img, 33, 42, 16, cedar[4])

    # Pale cedar backrest end-posts (left x=4..7, right x=40..43) with 3/4 top caps
    draw.rectangle([4, 5, 7, 15], fill=cedar[0])
    hline(img, 5, 6, 6, cedar[6])
    hline(img, 5, 6, 7, cedar[5])
    vline(img, 5, 8, 14, cedar[5])
    vline(img, 6, 8, 14, cedar[4])

    draw.rectangle([40, 5, 43, 15], fill=cedar[0])
    hline(img, 41, 42, 6, cedar[6])
    hline(img, 41, 42, 7, cedar[5])
    vline(img, 41, 8, 14, cedar[5])
    vline(img, 42, 8, 14, cedar[3])

    # Blue carved backrest: single curling wave with 3/4 top plane & open space beneath crest
    wave_cmap = {
        "0": blue[0],
        "1": blue[1],
        "2": blue[2],
        "3": blue[3],
        "4": blue[4],
        "5": blue[5],
    }
    wave_rows = [
        "..........0000000000............",
        ".......0005555554444000.........",
        ".....00555444555544444200.......",
        "...00554433325333344333420......",
        "..0554333254333000001233420.....",
        ".05433254333200.....0123320.....",
        "0543325332530........02320......",
        "043325332530........02420....000",
        "04325332530.........0000...00544",
        "03325325320...............054333",
        "032532533200.............0054233",
        "03532533345500000000000005543532",
        "01223322334455544444333344322221",
        "00000000000000000000000000000000",
    ]
    stamp_grid(img, 8, 2, wave_rows, wave_cmap)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size {img.size}; expected {expected_size}")
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Out-of-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-moon-rabbit-drum", (32, 32), draw_moon_rabbit_drum()),
        ("fa-temple-lily-bulb-offering", (32, 16), draw_lily_bulb_offering()),
        ("fa-temple-waveback-pew", (48, 32), draw_waveback_pew()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()