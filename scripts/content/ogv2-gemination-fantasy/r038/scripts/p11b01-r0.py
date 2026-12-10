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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    if x0 <= x1 and y0 <= y1:
        draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_single_club(img: Image.Image, x_off: int, y0: int) -> None:
    cedar = PAL["cedar"]
    steel = PAL["steel"]

    # 1. Flared pommel knob at far left (6px tall at x=2+x_off, 4px end cap at x=1+x_off)
    px1 = 1 + x_off
    px2 = 2 + x_off
    put(img, px1, y0 + 2, cedar[0])
    put(img, px1, y0 + 3, cedar[5])
    put(img, px1, y0 + 4, cedar[2])
    put(img, px1, y0 + 5, cedar[0])

    put(img, px2, y0 + 1, cedar[0])
    put(img, px2, y0 + 2, cedar[6])
    put(img, px2, y0 + 3, cedar[5])
    put(img, px2, y0 + 4, cedar[3])
    put(img, px2, y0 + 5, cedar[1])
    put(img, px2, y0 + 6, cedar[0])

    # 2. Long wooden handle (4px tall, x = 3+x_off .. 16+x_off)
    for x in range(3 + x_off, 17 + x_off):
        put(img, x, y0 + 2, cedar[0])
        put(img, x, y0 + 5, cedar[0])
        if x in (5 + x_off, 7 + x_off):
            # Subtle carved grip grooves on handle
            put(img, x, y0 + 3, cedar[3])
            put(img, x, y0 + 4, cedar[1])
        elif x < 10 + x_off:
            put(img, x, y0 + 3, cedar[6] if x % 3 == 0 else cedar[5])
            put(img, x, y0 + 4, cedar[3])
        else:
            put(img, x, y0 + 3, cedar[5])
            put(img, x, y0 + 4, cedar[2])

    # 3. Swelling neck & iron clamping ring (6px tall, x = 17+x_off .. 18+x_off)
    nx1 = 17 + x_off
    put(img, nx1, y0 + 1, cedar[0])
    put(img, nx1, y0 + 2, cedar[5])
    put(img, nx1, y0 + 3, cedar[4])
    put(img, nx1, y0 + 4, cedar[3])
    put(img, nx1, y0 + 5, cedar[1])
    put(img, nx1, y0 + 6, cedar[0])

    # Iron reinforcement band right where neck swells into heavy head
    nx2 = 18 + x_off
    put(img, nx2, y0 + 1, steel[0])
    put(img, nx2, y0 + 2, steel[6])
    put(img, nx2, y0 + 3, steel[4])
    put(img, nx2, y0 + 4, steel[2])
    put(img, nx2, y0 + 5, steel[1])
    put(img, nx2, y0 + 6, steel[0])

    # 4. Thick round wooden head (11px wide x 8px tall, x = 19+x_off .. 29+x_off, y = y0 .. y0+7)
    hx = 19 + x_off
    # Column vertical bounds (dy_min, dy_max) for bulbous spherical club head
    col_bounds = {
        0: (1, 6),
        1: (0, 7),
        2: (0, 7),
        3: (0, 7),
        4: (0, 7),
        5: (0, 7),
        6: (0, 7),
        7: (0, 7),
        8: (1, 6),
        9: (1, 6),
        10: (2, 5),
    }

    inside = set()
    for dx, (dmin, dmax) in col_bounds.items():
        for dy in range(dmin, dmax + 1):
            inside.add((dx, dy))

    cx_light = 3.2
    cy_light = 2.0

    for dx, dy in inside:
        px = hx + dx
        py = y0 + dy
        # Determine if boundary pixel (except left join at dx==0 where dy in 2..5 joins neck)
        is_edge = False
        for ndx, ndy in ((dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)):
            if (ndx, ndy) not in inside:
                if dx == 0 and ndx == -1 and 2 <= dy <= 5:
                    continue
                is_edge = True
                break

        if is_edge:
            put(img, px, py, cedar[0])
        else:
            dist = math.hypot(dx - cx_light, dy - cy_light)
            if dist < 1.6:
                col = cedar[6]
            elif dist < 3.0:
                col = cedar[5]
            elif dist < 4.4:
                col = cedar[4]
            elif dist < 5.8:
                col = cedar[3]
            elif dist < 7.0:
                col = cedar[2]
            else:
                col = cedar[1]
            put(img, px, py, col)

    # 5. Prominent iron studs on the thick round wooden head
    # Top protruding stud bump
    if y0 - 1 >= 0:
        put(img, hx + 4, y0 - 1, steel[0])
    put(img, hx + 4, y0, steel[6])
    put(img, hx + 5, y0, steel[2])

    # Right end protruding nose stud
    put(img, hx + 10, y0 + 3, steel[5])
    put(img, hx + 10, y0 + 4, steel[2])
    put(img, hx + 11, y0 + 3, steel[0])
    put(img, hx + 11, y0 + 4, steel[0])

    # Bottom-right edge stud glint
    put(img, hx + 7, y0 + 6, steel[4])
    put(img, hx + 7, y0 + 7, steel[0])

    # Three 2x2 raised 3D iron studs across the round wooden surface
    stud_coords = [
        (hx + 2, y0 + 2, True),
        (hx + 6, y0 + 2, True),
        (hx + 4, y0 + 4, False),
    ]
    for sx, sy, bright in stud_coords:
        put(img, sx, sy, steel[6] if bright else steel[5])
        put(img, sx + 1, sy, steel[3])
        put(img, sx, sy + 1, steel[2])
        put(img, sx + 1, sy + 1, steel[0])


def build_club_rack() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dw = PAL["darkwood"]
    wd = PAL["wood"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp pixels only)
    fill_rect(draw, 4, 30, 9, 30, asphalt[0])
    put(img, 3, 29, asphalt[1])
    fill_rect(draw, 9, 28, 21, 28, asphalt[0])
    fill_rect(draw, 10, 29, 20, 29, asphalt[1])
    fill_rect(draw, 21, 30, 27, 30, asphalt[0])
    put(img, 28, 29, asphalt[1])

    # 2. Low wooden rack 3/4 top plane & recessed interior (y = 4..21)
    # Recessed slatted bottom inside the rack frame
    fill_rect(draw, 9, 7, 16, 21, dw[0])
    fill_rect(draw, 10, 8, 12, 20, dw[2])
    fill_rect(draw, 13, 8, 13, 20, dw[0])
    fill_rect(draw, 14, 8, 15, 20, dw[1])

    # Back horizontal cross-rail connecting side cradle beams
    fill_rect(draw, 9, 5, 16, 8, dw[0])
    fill_rect(draw, 9, 6, 16, 6, dw[5])
    fill_rect(draw, 9, 7, 16, 7, dw[3])

    # Left side cradle beam (x = 5..9, y = 4..21) - top plane clearly visible
    fill_rect(draw, 5, 4, 9, 21, dw[0])
    for y in range(5, 21):
        put(img, 6, y, wd[5] if y < 14 else dw[5])
        put(img, 7, y, dw[5])
        put(img, 8, y, dw[4])
    # Carved semicircular cradle notch shadows on left beam
    for ny in (6, 7, 14, 15):
        put(img, 6, ny, dw[2])
        put(img, 7, ny, dw[1])
        put(img, 8, ny, dw[1])

    # Right side cradle beam (x = 16..21, y = 4..21) supporting the heavy necks
    fill_rect(draw, 16, 4, 21, 21, dw[0])
    for y in range(5, 21):
        put(img, 17, y, dw[5])
        put(img, 18, y, dw[4])
        put(img, 19, y, dw[4])
        put(img, 20, y, dw[3])
    for ny in (6, 7, 14, 15):
        put(img, 17, ny, dw[1])
        put(img, 18, ny, dw[1])
        put(img, 19, ny, dw[2])

    # 3. Low wooden rack front face (y = 21..29) showing depth, joinery & chunky legs
    # Front horizontal apron plank (x = 8..22, y = 21..26)
    fill_rect(draw, 8, 21, 22, 26, dw[0])
    for x in range(8, 22):
        put(img, x, 22, wd[5] if x < 15 else dw[5])  # Top front bevel edge
        put(img, x, 23, dw[4] if x < 17 else dw[3])
        put(img, x, 24, dw[3])
        put(img, x, 25, dw[2])
    # Subtle wood grain highlight & central iron bolt on front apron
    fill_rect(draw, 10, 23, 13, 23, dw[5])
    put(img, 15, 24, steel[4])
    put(img, 16, 24, steel[1])
    # Mortised corner gussets under apron arch
    put(img, 9, 27, dw[2])
    put(img, 10, 27, dw[0])
    put(img, 20, 27, dw[0])
    put(img, 21, 27, dw[1])

    # Left chunky wooden corner leg (x = 4..8, y = 21..29)
    fill_rect(draw, 4, 21, 8, 29, dw[0])
    fill_rect(draw, 5, 22, 7, 22, wd[5])
    for y in range(23, 29):
        put(img, 5, y, dw[5])
        put(img, 6, y, dw[4])
        put(img, 7, y, dw[2])
    # Riveted iron bracket on left leg
    put(img, 5, 23, steel[5])
    put(img, 6, 23, steel[3])
    put(img, 7, 23, steel[1])
    put(img, 5, 24, steel[2])
    put(img, 6, 24, steel[0])

    # Right chunky wooden corner leg (x = 22..26, y = 22..29)
    fill_rect(draw, 22, 22, 26, 29, dw[0])
    for y in range(23, 29):
        if y <= 25:
            # Drop shadow cast by overhanging front club head
            put(img, 23, y, dw[1])
            put(img, 24, y, dw[1])
            put(img, 25, y, dw[0])
        else:
            put(img, 23, y, dw[4])
            put(img, 24, y, dw[3])
            put(img, 25, y, dw[1])
    put(img, 24, 26, steel[4])
    put(img, 24, 27, steel[1])

    # 4. Three heavy studded wooden clubs lying horizontally back-to-front
    draw_single_club(img, 0, 1)
    draw_single_club(img, 1, 9)
    draw_single_club(img, 0, 17)

    return img


def build_beer_barrel_fountain() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cha = PAL["cha"]
    dw = PAL["darkwood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    white = PAL["white"]
    cream = PAL["cream"]
    kawara = PAL["kawara"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under stand legs and mug (opaque dark ramp pixels)
    fill_rect(draw, 3, 27, 8, 27, asphalt[0])
    fill_rect(draw, 4, 28, 7, 28, asphalt[1])
    fill_rect(draw, 22, 27, 27, 27, asphalt[0])
    fill_rect(draw, 23, 28, 26, 28, asphalt[1])
    fill_rect(draw, 11, 29, 19, 29, asphalt[1])
    fill_rect(draw, 12, 30, 18, 30, asphalt[0])

    # 2. Wooden barrel stand: recessed crossbar & chunky 3/4 cradle legs
    # Deeply shadowed under-barrel wooden stretcher (provides dark backdrop behind pouring beer)
    fill_rect(draw, 7, 17, 23, 21, dw[0])
    fill_rect(draw, 8, 18, 22, 19, dw[1])
    fill_rect(draw, 8, 20, 22, 20, dw[2])

    # Left cradle shoulder (3/4 top plane at y=14..15) & chunky front leg (x=3..7, y=16..26)
    fill_rect(draw, 2, 14, 7, 16, dw[0])
    fill_rect(draw, 3, 14, 4, 14, dw[5])
    fill_rect(draw, 3, 15, 5, 15, dw[5])
    fill_rect(draw, 3, 16, 7, 26, dw[0])
    for y in range(16, 26):
        put(img, 4, y, dw[5] if y < 22 else dw[4])
        put(img, 5, y, dw[4] if y < 23 else dw[3])
        put(img, 6, y, dw[2])
    # Iron bolt on left stand leg
    put(img, 5, 20, steel[5])
    put(img, 5, 21, steel[1])

    # Right cradle shoulder (3/4 top plane at y=14..15) & chunky front leg (x=23..27, y=16..26)
    fill_rect(draw, 23, 14, 28, 16, dw[0])
    fill_rect(draw, 26, 14, 27, 14, dw[4])
    fill_rect(draw, 25, 15, 27, 15, dw[4])
    fill_rect(draw, 23, 16, 27, 26, dw[0])
    for y in range(16, 26):
        put(img, 24, y, dw[4] if y < 21 else dw[3])
        put(img, 25, y, dw[3] if y < 22 else dw[2])
        put(img, 26, y, dw[1])
    # Iron bolt on right stand leg
    put(img, 25, 20, steel[4])
    put(img, 25, 21, steel[1])

    # 3. Big wooden beer barrel lying horizontally on the stand (x = 2..28, y = 1..18)
    barrel_Span = {}
    for x in range(2, 29):
        dx = abs(x - 15)
        if dx <= 5:
            y_top, y_bot = 1, 18
        elif dx <= 9:
            y_top, y_bot = 2, 17
        elif dx <= 11:
            y_top, y_bot = 3, 16
        elif dx == 12:
            y_top, y_bot = 4, 15
        else:
            y_top, y_bot = 6, 13
        barrel_Span[x] = (y_top, y_bot)

    barrel_mask = set()
    for x, (yt, yb) in barrel_Span.items():
        for y in range(yt, yb + 1):
            barrel_mask.add((x, y))

    for x, y in barrel_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in barrel_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, cha[0])
            continue

        # 3/4 top-down cylindrical barrel volume + horizontal stave seams
        # Top plane spans y = 2..8 (~44% of barrel height), front face spans y = 9..17
        dx_right = max(0, x - 14) / 14.0
        if y <= 3:
            idx = 7 if x < 16 else (6 if x < 22 else 5)
        elif y == 4:
            # Upper top-plane stave seam
            idx = 4 if x < 21 else 3
        elif y <= 7:
            idx = 7 if (y == 5 and 6 <= x <= 14) else (6 if x < 19 else 5)
            if dx_right > 0.65:
                idx -= 1
        elif y == 8:
            # Seam dividing 3/4 top plane from front stave face
            idx = 3 if x < 21 else 2
        elif y <= 11:
            idx = 5 if x < 18 else (4 if x < 23 else 3)
            if y == 9 and 6 <= x <= 16:
                idx = 6  # Top edge catch-light on upper front stave
        elif y == 12:
            # Front stave seam
            idx = 2 if x < 21 else 1
        elif y <= 14:
            idx = 4 if x < 16 else (3 if x < 22 else 2)
        elif y == 15:
            idx = 2 if x < 18 else 1
        else:
            idx = 2 if (y == 16 and x < 14) else 1

        put(img, x, y, cha[max(1, min(7, idx))])

    # Recessed end-chime shadow accent on left & right barrel heads for 3D depth
    for y in range(6, 13):
        put(img, 3, y, cha[3] if y < 9 else cha[2])
        put(img, 27, y, cha[1])

    # Top-plane wooden bung stopper at center-top (x = 14..16, y = 3..4)
    put(img, 14, 3, cha[1])
    put(img, 15, 3, straw[4])
    put(img, 16, 3, straw[2])
    put(img, 14, 4, straw[3])
    put(img, 15, 4, straw[2])
    put(img, 16, 4, cha[1])

    # Four curved vertical iron hoops wrapping around the bulging barrel
    hoop_defs = [
        (5, -1),   # Outer-left hoop curves left around bulge
        (10, -1),  # Inner-left hoop curves left around bulge
        (20, 1),   # Inner-right hoop curves right around bulge
        (25, 1),   # Outer-right hoop curves right around bulge
    ]
    for base_x, bulge_dir in hoop_defs:
        yt, yb = barrel_Span[base_x]
        for y in range(yt, yb + 1):
            shift = bulge_dir if 7 <= y <= 12 else 0
            hx0 = base_x + shift if bulge_dir > 0 else base_x - 1 + shift
            # Keep 2px hoop width
            for sub in (0, 1):
                hx = hx0 + sub
                if (hx, y) not in barrel_mask:
                    continue
                hyt, hyb = barrel_Span[hx]
                if y == hyt or y == hyb:
                    col = steel[0]
                elif y <= 4:
                    col = steel[6] if (sub == 0 and base_x < 18) else steel[5]
                elif y <= 7:
                    col = steel[5] if sub == 0 else steel[4]
                elif y == 9 and sub == 0:
                    col = steel[6]  # Rivet highlight on front face
                elif y <= 12:
                    col = steel[4] if sub == 0 else steel[3]
                elif y <= 14:
                    col = steel[2] if sub == 0 else steel[1]
                else:
                    col = steel[1]
                put(img, hx, y, col)

    # 4. Gleaming golden-brass tap at front center of barrel (x = 12..18, y = 10..17)
    # T-handle at top (y = 10..11)
    fill_rect(draw, 13, 9, 17, 9, yellow[0])
    put(img, 12, 10, yellow[0])
    put(img, 13, 10, yellow[5])
    put(img, 14, 10, yellow[5])
    put(img, 15, 10, yellow[4])
    put(img, 16, 10, yellow[4])
    put(img, 17, 10, yellow[3])
    put(img, 18, 10, yellow[0])
    put(img, 13, 11, yellow[0])
    put(img, 14, 11, yellow[0])
    put(img, 15, 11, yellow[4])
    put(img, 16, 11, yellow[0])
    put(img, 17, 11, yellow[0])

    # Brass mounting collar & forward valve body (y = 12..14)
    fill_rect(draw, 13, 12, 17, 14, yellow[0])
    put(img, 14, 12, yellow[5])
    put(img, 15, 12, yellow[4])
    put(img, 16, 12, yellow[2])
    put(img, 14, 13, yellow[4])
    put(img, 15, 13, yellow[5])
    put(img, 16, 13, yellow[3])
    put(img, 14, 14, yellow[2])
    put(img, 15, 14, yellow[4])
    put(img, 16, 14, yellow[2])

    # Downward brass spout nozzle (y = 15..17)
    for y_sp in (15, 16):
        put(img, 14, y_sp, yellow[0])
        put(img, 15, y_sp, yellow[4] if y_sp == 15 else yellow[3])
        put(img, 16, y_sp, yellow[0])
    put(img, 14, 17, yellow[0])
    put(img, 15, 17, yellow[3])
    put(img, 16, 17, yellow[0])

    # 5. Foamy mug below (x = 11..20, y = 20..29) + pouring amber beer stream (y = 18..21)
    # Sturdy pewter/steel-blue dwarven mug body (x = 11..18, y = 23..29)
    for y in range(23, 29):
        put(img, 11, y, kawara[0])
        put(img, 12, y, kawara[5])
        put(img, 13, y, kawara[7])
        put(img, 14, y, kawara[6])
        put(img, 15, y, kawara[4])
        put(img, 16, y, kawara[3])
        put(img, 17, y, kawara[2])
        put(img, 18, y, kawara[0])

    # Brass decorative base band on mug (y = 28) & curved 3/4 bottom outline (y = 29)
    put(img, 12, 28, yellow[3])
    put(img, 13, 28, yellow[5])
    put(img, 14, 28, yellow[4])
    put(img, 15, 28, yellow[3])
    put(img, 16, 28, yellow[2])
    put(img, 17, 28, yellow[1])
    fill_rect(draw, 12, 29, 17, 29, kawara[0])

    # Loop handle on right side of mug (x = 19..20, y = 24..27) with open hole inside
    put(img, 19, 23, kawara[0])
    put(img, 19, 24, kawara[6])
    put(img, 20, 24, kawara[0])
    put(img, 20, 25, kawara[5])
    put(img, 21, 25, kawara[0])
    put(img, 20, 26, kawara[3])
    put(img, 21, 26, kawara[0])
    put(img, 19, 27, kawara[2])
    put(img, 20, 27, kawara[0])
    put(img, 19, 28, kawara[0])

    # Billowing white/cream beer foam head crowning the mug (x = 11..18, y = 20..23)
    # Top outline & puffy bubble crown
    fill_rect(draw, 12, 19, 17, 19, white[0])
    put(img, 11, 20, white[0])
    put(img, 12, 20, white[6])
    put(img, 13, 20, white[6])
    put(img, 14, 20, white[5])
    put(img, 15, 20, cream[5])
    put(img, 16, 20, white[5])
    put(img, 17, 20, white[4])
    put(img, 18, 20, white[0])

    for y in (21, 22):
        put(img, 10, y, white[0])
        put(img, 11, y, white[6] if y == 21 else white[5])
        put(img, 12, y, white[6])
        put(img, 13, y, white[6])
        put(img, 14, y, cream[6])
        put(img, 15, y, cream[5])
        put(img, 16, y, white[4])
        put(img, 17, y, white[3])
        put(img, 18, y, white[2])
        put(img, 19, y, white[0])

    # Lower scalloped foam rim & overflowing drip down front-left of mug
    put(img, 11, 23, white[0])
    put(img, 12, 23, white[5])
    put(img, 13, 23, white[6])
    put(img, 14, 23, cream[5])
    put(img, 15, 23, white[4])
    put(img, 16, 23, white[3])
    put(img, 17, 23, white[2])
    put(img, 18, 23, white[0])

    # Foam drip cascading over mug lip
    put(img, 13, 24, white[6])
    put(img, 14, 24, white[3])
    put(img, 13, 25, white[4])

    # Pouring golden-amber beer stream from brass tap spout (y = 18..21) into foam
    for y_st in (18, 19, 20):
        put(img, 15, y_st, orange[5] if y_st != 19 else yellow[4])
        put(img, 16, y_st, orange[3])
    # Amber splash & golden swirl where stream plunges into foam
    put(img, 15, 21, orange[4])
    put(img, 16, 21, orange[3])
    put(img, 15, 22, cream[4])
    put(img, 13, 19, white[6])  # Tiny foam bubble splash left
    put(img, 17, 19, cream[5])  # Tiny foam bubble splash right

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-iron-club-rack": build_club_rack(),
        "fa-dwarven-beer-jug-fountain": build_beer_barrel_fountain(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()