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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def draw_cargo_sled():
    """
    fa-scallop-back-cargo-sled: 48x32 px.
    Low teal cargo sled with open plank bed, scalloped backboard,
    and two blunt runners curling up at the front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    _ = draw  # explicit pixel/shape ops used below

    teal = PAL["teal"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low bed and two ground runners
    hline(img, 14, 33, 26, asphalt[0])
    hline(img, 15, 32, 27, asphalt[1])
    hline(img, 6, 15, 29, asphalt[0])
    hline(img, 7, 14, 30, asphalt[1])
    hline(img, 32, 41, 29, asphalt[0])
    hline(img, 33, 40, 30, asphalt[1])

    # 2. Scalloped teal backboard across the back (x=4..43, y=1..11)
    # 5 symmetrical rounded scallops across 40 columns
    scallop_profile = [
        5,                          # x=4 left post shoulder
        4, 3, 2, 2, 2, 3, 4,        # x=5..11 scallop 1
        5,                          # x=12 dip 1
        4, 3, 2, 1, 2, 3, 4,        # x=13..19 scallop 2
        5,                          # x=20 dip 2
        4, 2, 1, 1, 2, 4,           # x=21..26 scallop 3 (center)
        5,                          # x=27 dip 3
        4, 3, 2, 1, 2, 3, 4,        # x=28..34 scallop 4
        5,                          # x=35 dip 4
        4, 3, 2, 2, 2, 3, 4,        # x=36..42 scallop 5
        5,                          # x=43 right post shoulder
    ]
    y_top = {4 + i: scallop_profile[i] for i in range(40)}

    for x in range(4, 44):
        yt = y_top[x]
        # Fill backboard body down to y=11
        for y in range(yt, 12):
            if x in (4, 43) or y == yt or y == 11:
                put_px(img, x, y, teal[0])
            elif y == yt + 1:
                # Top scalloped bevel lit from top-left
                prev_y = y_top.get(x - 1, yt + 1)
                next_y = y_top.get(x + 1, yt + 1)
                if prev_y > yt:
                    c = teal[5] if x < 34 else teal[4]
                elif next_y > yt:
                    c = teal[3] if x < 34 else teal[2]
                else:
                    c = teal[5] if x < 24 else teal[4]
                put_px(img, x, y, c)
            else:
                # Shaded vertical teal face
                if y >= 10:
                    c = teal[1]
                elif y == 9:
                    c = teal[3] if x < 28 else teal[2]
                else:
                    if x < 16:
                        c = teal[3]
                    elif x < 32:
                        c = teal[2]
                    else:
                        c = teal[1] if y >= 7 else teal[2]
                put_px(img, x, y, c)

    # Ensure solid 4-connected outline along steep scallop steps
    for x in range(5, 43):
        yt = y_top[x]
        for nx in (x - 1, x + 1):
            nyt = y_top[nx]
            if nyt > yt + 1:
                for y in range(yt + 1, nyt):
                    put_px(img, x, y, teal[0])

    # Vertical tongue-and-groove panel lines & small steel rivets on backboard
    for gx in (12, 20, 27, 35):
        vline(img, gx, 6, 10, teal[1])
        if gx + 1 < 42:
            vline(img, gx + 1, 6, 8, teal[3] if gx < 28 else teal[2])
    for rx in (8, 16, 23, 31, 39):
        put_px(img, rx, 9, steel[4] if rx < 25 else steel[3])

    # 3. Under-bed cavity, longitudinal runners underneath, and teal cross-bolsters
    # Open gaps between planks will reveal these structural beams & dark clearance
    fill_rect(img, 6, 12, 41, 23, asphalt[0])
    # Under-bed runners aligned with front upturned runners
    fill_rect(img, 8, 12, 13, 23, teal[1])
    fill_rect(img, 34, 12, 39, 23, teal[1])
    # Three teal cross-bolsters (rear, middle, front) supporting the open planks
    for by in (13, 18, 22):
        hline(img, 6, 24, by, teal[2])
        hline(img, 25, 41, by, teal[1])

    # 4. Low teal side-rails framing left (x=3..5) and right (x=42..44) of bed
    for y in range(10, 26):
        # Left side-rail (top-left lit)
        put_px(img, 3, y, teal[0])
        if y == 10 or y == 25:
            put_px(img, 4, y, teal[0])
            put_px(img, 5, y, teal[0])
        elif y == 11:
            put_px(img, 4, y, teal[5])
            put_px(img, 5, y, teal[4])
        elif y <= 22:
            put_px(img, 4, y, teal[4])
            put_px(img, 5, y, teal[3])
        else:
            put_px(img, 4, y, teal[2])
            put_px(img, 5, y, teal[1])

        # Right side-rail (shaded darker on right)
        put_px(img, 44, y, teal[0])
        if y == 10 or y == 25:
            put_px(img, 42, y, teal[0])
            put_px(img, 43, y, teal[0])
        elif y == 11:
            put_px(img, 42, y, teal[4])
            put_px(img, 43, y, teal[3])
        elif y <= 22:
            put_px(img, 42, y, teal[3])
            put_px(img, 43, y, teal[2])
        else:
            put_px(img, 42, y, teal[1])
            put_px(img, 43, y, teal[1])

    # Inner dark seam next to side rails
    vline(img, 6, 12, 23, teal[0])
    vline(img, 41, 12, 23, teal[0])

    # 5. Open plank bed: 7 longitudinal cedar planks (4px wide each) with 1px open gaps
    plank_starts = [7, 12, 17, 22, 27, 32, 37]
    rng = random.Random(101)
    for idx, px0 in enumerate(plank_starts):
        # Top plane of plank: y=12..21
        for y in range(12, 22):
            for dx in range(4):
                x = px0 + dx
                if y == 12:
                    # Subtle shadow cast by backboard onto far ends of planks
                    c = cedar[3] if dx < 2 else cedar[2]
                elif y == 21:
                    # Bright front-top plank bevel
                    c = cedar[6] if (dx < 2 and idx < 4) else (cedar[5] if dx < 3 else cedar[4])
                else:
                    if dx == 0:
                        c = cedar[5] if idx < 5 else cedar[4]
                    elif dx in (1, 2):
                        c = cedar[4] if idx < 5 else cedar[3]
                    else:
                        c = cedar[3] if idx < 4 else cedar[2]
                    # Subtle wood grain variation
                    if (y + idx * 3 + dx) % 7 == 0 and dx in (1, 2):
                        c = cedar[3] if c == cedar[4] else cedar[5]
                put_px(img, x, y, c)

        # Nail heads fastening planks over the cross-bolsters
        nail_c = steel[3] if idx < 4 else steel[2]
        put_px(img, px0 + 1, 13, nail_c)
        put_px(img, px0 + 2, 20, nail_c)

        # Plank front end-grain face: y=22..23
        for dx in range(4):
            x = px0 + dx
            put_px(img, x, 22, cedar[2] if dx < 3 else cedar[1])
            put_px(img, x, 23, cedar[0])
    _ = rng

    # 6. Low front teal cross-bolster beneath plank ends (y=24..25)
    for x in range(4, 44):
        put_px(img, x, 24, teal[3] if x < 18 else (teal[2] if x < 34 else teal[1]))
        put_px(img, x, 25, teal[0])

    # 7. Two blunt runners curling up at the front (Left: x=6..14, Right: x=33..41)
    # Cast shadow on planks right behind the upturned curls
    fill_rect(img, 13, 18, 15, 22, cedar[1])
    vline(img, 6, 18, 22, cedar[1])
    fill_rect(img, 40, 18, 41, 22, cedar[1])

    # --- Left blunt upturned runner (front face x=6..12, inner J-scroll cheek x=13..14) ---
    # Ground skid base & steel wear-shoe (y=27..29)
    hline(img, 7, 13, 29, teal[0])
    hline(img, 7, 12, 28, steel[3])
    put_px(img, 6, 28, teal[0])
    put_px(img, 13, 28, teal[0])
    hline(img, 7, 11, 27, steel[4])
    put_px(img, 6, 27, teal[0])
    put_px(img, 12, 27, teal[0])

    # Curved front face sweeping forward and curling upward (y=16..26)
    for y in range(16, 27):
        put_px(img, 6, y, teal[0])
        put_px(img, 12, y, teal[0])
        if y == 16:
            # Blunt squared-off top outline
            hline(img, 6, 12, 16, teal[0])
        elif y in (17, 18):
            # Bright upturned crest rolling over at top
            put_px(img, 7, y, teal[5])
            put_px(img, 8, y, teal[5])
            put_px(img, 9, y, teal[5] if y == 17 else teal[4])
            put_px(img, 10, y, teal[4])
            put_px(img, 11, y, teal[4] if y == 17 else teal[3])
        elif y in (19, 20):
            hline(img, 7, 9, y, teal[4])
            hline(img, 10, 11, y, teal[3])
        elif y in (21, 22, 23):
            hline(img, 7, 8, y, teal[4] if y == 21 else teal[3])
            hline(img, 9, 11, y, teal[3] if y <= 22 else teal[2])
        elif y in (24, 25):
            hline(img, 7, 11, y, teal[2])
        else:  # y == 26
            hline(img, 7, 11, y, teal[1])

    # Left runner inner 3D J-scroll profile cheek (x=13..14) hooking back toward bed
    put_px(img, 13, 17, teal[0])
    put_px(img, 13, 18, teal[2])
    put_px(img, 14, 18, teal[0])
    put_px(img, 13, 19, teal[1])
    put_px(img, 14, 19, teal[0])
    put_px(img, 13, 20, teal[0])  # curled hook underside
    # Pocket at y=21..23 shows open curl gap before lower skid connects back under bed
    for y in range(24, 28):
        put_px(img, 13, y, teal[1])
        put_px(img, 14, y, teal[0])
    put_px(img, 9, 19, steel[4])  # small runner hardware rivet

    # --- Right blunt upturned runner (inner J-scroll cheek x=33..34, front face x=35..41) ---
    hline(img, 34, 40, 29, teal[0])
    hline(img, 35, 40, 28, steel[2])
    put_px(img, 34, 28, teal[0])
    put_px(img, 41, 28, teal[0])
    hline(img, 36, 40, 27, steel[3])
    put_px(img, 35, 27, teal[0])
    put_px(img, 41, 27, teal[0])

    for y in range(16, 27):
        put_px(img, 35, y, teal[0])
        put_px(img, 41, y, teal[0])
        if y == 16:
            hline(img, 35, 41, 16, teal[0])
        elif y in (17, 18):
            put_px(img, 36, y, teal[5] if y == 17 else teal[4])
            put_px(img, 37, y, teal[5] if y == 17 else teal[4])
            put_px(img, 38, y, teal[4])
            put_px(img, 39, y, teal[4] if y == 17 else teal[3])
            put_px(img, 40, y, teal[3])
        elif y in (19, 20):
            hline(img, 36, 38, y, teal[3])
            hline(img, 39, 40, y, teal[2])
        elif y in (21, 22, 23):
            hline(img, 36, 38, y, teal[3] if y == 21 else teal[2])
            hline(img, 39, 40, y, teal[2] if y == 21 else teal[1])
        elif y in (24, 25):
            hline(img, 36, 38, y, teal[2] if y == 24 else teal[1])
            hline(img, 39, 40, y, teal[1])
        else:  # y == 26
            hline(img, 36, 40, y, teal[1])

    # Right runner inner 3D J-scroll profile cheek (x=33..34, facing top-left light)
    put_px(img, 34, 17, teal[0])
    put_px(img, 34, 18, teal[3])
    put_px(img, 33, 18, teal[0])
    put_px(img, 34, 19, teal[2])
    put_px(img, 33, 19, teal[0])
    put_px(img, 34, 20, teal[0])
    for y in range(24, 28):
        put_px(img, 34, y, teal[2] if y <= 25 else teal[1])
        put_px(img, 33, y, teal[0])
    put_px(img, 38, 19, steel[3])

    return img


def draw_nested_cork_sheets():
    """
    fa-nested-cork-sheets: 32x16 px.
    Three thick slabs of tan cork bark nest hollow-side up, with a broad blue strap
    crossing the top and three ragged arcs visible at the near end.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under lowest curved bark slab
    hline(img, 10, 21, 15, asphalt[0])
    put_px(img, 8, 15, asphalt[1])
    put_px(img, 9, 15, asphalt[1])
    put_px(img, 22, 15, asphalt[1])
    put_px(img, 23, 15, asphalt[1])
    put_px(img, 7, 14, asphalt[1])
    put_px(img, 24, 14, asphalt[1])

    # U-curve rise profile across x=0..31 (0 at center trough, rising smoothly toward rims)
    front_rise = [
        9, 7, 6, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1, 0, 0, 0,
        0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 7, 9,
    ]

    # 2. Hollow-side-up top plane & outer side rims extending to far (north) edge
    # Far edge also dips gently in center to convey concave U-shaped trough
    for x in range(1, 31):
        fr = front_rise[x]
        if x in (1, 2, 29, 30):
            # Outer side walls of bottom slab (Slab 1) tapering back slightly
            y_top = 3 if x in (2, 29) else 4
            y_bot = 14 - fr
            for y in range(y_top, y_bot + 1):
                if x in (1, 30) or y == y_top or y == y_bot:
                    put_px(img, x, y, cedar[0])
                else:
                    put_px(img, x, y, cedar[5] if x < 16 else cedar[1])
        elif x in (3, 4, 27, 28):
            # Stepped side rims of middle slab (Slab 2)
            y_top = 1 if x in (4, 27) else 2
            y_bot = 14 - fr
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    put_px(img, x, y, cedar[0])
                else:
                    put_px(img, x, y, cedar[5] if x < 16 else cedar[2])
        else:
            # Hollow-side-up concave interior of top slab (x=5..26)
            if x <= 8 or x >= 23:
                y_back = 0
            elif x <= 12 or x >= 19:
                y_back = 1
            else:
                y_back = 1

            y_front_lip = 8 - fr
            for y in range(y_back, y_front_lip + 1):
                if y == y_back:
                    put_px(img, x, y, cedar[0])
                else:
                    # Concave trough lighting from top-left:
                    # Left inner slope faces away (shaded), right inner slope faces light (bright)
                    if x in (5, 6):
                        c = cedar[5]  # top-left rim highlight
                    elif x <= 10:
                        c = cedar[1] if y == y_back + 1 else cedar[2]
                    elif x <= 14:
                        c = cedar[2] if (x + y) % 3 == 0 else cedar[3]
                    elif x <= 18:
                        c = cedar[3] if (x + y) % 4 == 0 else cedar[4]
                    elif x <= 23:
                        c = cedar[5] if (x + y) % 3 != 0 else cedar[4]
                    else:
                        c = cedar[6] if x == 24 else cedar[4]
                    put_px(img, x, y, c)

    # Extra concave U-dip shadow along center far rim
    hline(img, 13, 18, 2, cedar[2])
    put_px(img, 10, 2, cedar[1])
    put_px(img, 20, 2, cedar[5])

    # 3. Broad blue strap crossing the top (x=2..29), following the concave bundle & wrapping sides
    for x in range(2, 30):
        # Strap dips 1px into the hollow trough across the middle
        ys = 2 if (x <= 6 or x >= 25) else 3
        if x in (2, 29):
            # Strap wrapping down the outer left and right bark walls
            vline(img, x, 3, 6, blue[0])
            put_px(img, x, 4, blue[3] if x == 2 else blue[1])
            put_px(img, x, 5, blue[2] if x == 2 else blue[1])
        else:
            put_px(img, x, ys, blue[0])
            # Bright top weave row
            if x <= 9:
                c1 = blue[5]
            elif x <= 21:
                c1 = blue[4] if x % 2 == 0 else blue[5]
            else:
                c1 = blue[3]
            put_px(img, x, ys + 1, c1)
            # Lower shaded weave row
            if x <= 9:
                c2 = blue[3]
            elif x <= 21:
                c2 = blue[3] if x % 2 == 1 else blue[2]
            else:
                c2 = blue[2] if x < 26 else blue[1]
            put_px(img, x, ys + 2, c2)
            put_px(img, x, ys + 3, blue[0])

            # Cast shadow from strap onto hollow cork right in front of it
            if 6 <= x <= 25 and ys + 4 < 9 - front_rise[x]:
                put_px(img, x, ys + 4, cedar[1] if x < 16 else cedar[2])

    # 4. Three thick ragged nested cork arcs visible at the near (front/south) end
    ragged1 = {6: -1, 12: -1, 19: -1, 25: -1}
    ragged2 = {7: -1, 15: -1, 22: -1}
    ragged3 = {8: 1, 14: -1, 20: 1}

    # --- Arc 1: Bottom / outermost cork slab (x=1..30) ---
    y1_map = {}
    for x in range(1, 31):
        yb = 14 - front_rise[x] + ragged1.get(x, 0)
        y1_map[x] = yb
        put_px(img, x, yb, cedar[0])
        c_body = cedar[4] if x < 10 else (cedar[3] if x < 21 else cedar[2])
        if x in (5, 11, 17, 24):
            c_body = cedar[1]  # rough bark fissure
        put_px(img, x, yb - 1, c_body)
        if x in (1, 2, 29, 30):
            put_px(img, x, yb - 2, cedar[5] if x < 16 else cedar[2])
            put_px(img, x, yb - 3, cedar[0])

    for x in range(2, 30):
        if abs(y1_map[x] - y1_map[x - 1]) > 1:
            ylo, yhi = min(y1_map[x], y1_map[x - 1]), max(y1_map[x], y1_map[x - 1])
            vline(img, x, ylo, yhi, cedar[0])

    # --- Arc 2: Middle nested cork slab (x=3..28) ---
    y2_map = {}
    for x in range(3, 29):
        yb = 12 - front_rise[x] + ragged2.get(x, 0)
        y2_map[x] = yb
        put_px(img, x, yb, cedar[0])
        c_body = cedar[5] if x < 11 else (cedar[4] if x < 21 else cedar[3])
        if x in (8, 14, 21, 26):
            c_body = cedar[2]
        put_px(img, x, yb - 1, c_body)
        if x in (3, 4, 27, 28):
            put_px(img, x, yb - 2, cedar[0])

    # --- Arc 3: Top / innermost nested cork slab (x=5..26) ---
    for x in range(5, 27):
        yb = 10 - front_rise[x]
        put_px(img, x, yb, cedar[0])
        c_body = cedar[6] if x < 11 else (cedar[5] if x < 20 else cedar[4])
        if x in (9, 16, 23):
            c_body = cedar[2]  # ragged bark crack
        put_px(img, x, yb - 1, c_body)
        # Ragged front upper lip of top slab
        lip_y = yb - 2 + ragged3.get(x, 0)
        if lip_y >= 4:
            lip_c = cedar[6] if x < 18 else cedar[5]
            if x in (10, 17, 22):
                lip_c = cedar[3]
            put_px(img, x, lip_y, lip_c)
    put_px(img, 5, 4, cedar[0])
    put_px(img, 26, 4, cedar[0])

    return img


def draw_quayside_boothtub():
    """
    fa-quayside-boothtub: 32x32 px.
    Low oval tub of tarred oak holds bunched blue sailcloth under two broad
    wooden treadles whose square ends project over the front rim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow under the oval tub base
    for y in range(21, 31):
        for x in range(2, 31):
            dx = (x - 16.0) / 13.8
            dy = (y - 24.5) / 5.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, asphalt[0] if d2 < 0.78 else asphalt[1])

    # 2. Coopered tarred oak tub body (splayed oval wall between top ellipse and bottom ellipse)
    # Top outer ellipse: center (15.5, 10.5), rx=14.5, ry=5.5 -> y=5..16
    # Base outer ellipse: center (15.5, 22.2), rx=12.6, ry=5.2 -> y=17..27
    stave_xs = (4, 8, 12, 16, 20, 24, 27)

    for x in range(1, 31):
        # Compute top outer rim y range at column x
        nx_top = abs(x - cx) / 14.5
        if nx_top > 1.0:
            continue
        half_top = 5.5 * math.sqrt(max(0.0, 1.0 - nx_top * nx_top))
        y_top_back = int(round(10.5 - half_top))
        y_top_front = int(round(10.5 + half_top))

        # Compute base bottom y at column x (tapers inward slightly toward bottom)
        nx_bot = abs(x - cx) / 12.8
        if nx_bot <= 1.0:
            y_base = int(round(22.2 + 5.2 * math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))))
        else:
            # Tapered side slant connecting widest rim (x=1,2,29,30) down to base edge
            y_base = y_top_front + (2 if x in (1, 30) else 6)

        # Draw front stave wall from y_top_front down to y_base
        for y in range(y_top_front, y_base + 1):
            is_side_edge = (x in (1, 30)) or (nx_bot > 1.0 and y >= y_base - 1)
            if y == y_base or is_side_edge:
                put_px(img, x, y, darkwood[0])
                continue

            # Slight perspective taper on vertical stave seams
            t = (y - 11.0) / 16.0
            x_unwarped = cx + (x - cx) / (1.0 - 0.10 * max(0.0, t))
            is_seam = any(abs(x_unwarped - sx) < 0.42 for sx in stave_xs)

            if is_seam:
                c = darkwood[0]
            else:
                # Cylindrical top-left lit tarred oak shading
                if x < 5:
                    c = darkwood[2]
                elif x < 11:
                    c = darkwood[5] if y < y_top_front + 3 else darkwood[4]
                elif x < 17:
                    c = darkwood[4] if y < y_top_front + 2 else darkwood[3]
                elif x < 23:
                    c = darkwood[2]
                else:
                    c = darkwood[1]
                if y >= y_base - 1 and c != darkwood[0]:
                    c = darkwood[1]
            put_px(img, x, y, c)

        # Ensure crisp darkwood[0] left/right outer silhouette along tapered sides
        if x in (2, 29):
            vline(img, x, y_base - 2, y_base, darkwood[0])

        # Fill top oval rim plane (y_top_back .. y_top_front) as base oak rim before inner cut
        for y in range(y_top_back, y_top_front + 1):
            if y == y_top_back or y == y_top_front or x in (1, 30):
                put_px(img, x, y, darkwood[0])
            else:
                if x < 12 and y < 12:
                    put_px(img, x, y, darkwood[5])
                elif x < 20:
                    put_px(img, x, y, darkwood[4])
                else:
                    put_px(img, x, y, darkwood[3] if y < 12 else darkwood[2])

    # 3. Two riveted steel cooperage hoops wrapping the curved front staves
    for hoop_cy, hoop_rx in ((14.6, 13.9), (19.6, 13.0)):
        for x in range(2, 30):
            nx = abs(x - cx) / hoop_rx
            if nx > 0.98:
                continue
            hy = int(round(hoop_cy + 5.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Only draw on visible front wall below top front rim
            nx_top = abs(x - cx) / 14.5
            y_rim_f = int(round(10.5 + 5.5 * math.sqrt(max(0.0, 1.0 - nx_top * nx_top))))
            if hy <= y_rim_f:
                continue
            if x < 5:
                hc = steel[2]
            elif x < 12:
                hc = steel[4]
            elif x < 19:
                hc = steel[3]
            elif x < 25:
                hc = steel[2]
            else:
                hc = steel[1]
            if x in (6, 14, 22):
                hc = steel[5] if x < 18 else steel[3]  # iron hoop rivets
            put_px(img, x, hy, hc)
            put_px(img, x, hy + 1, steel[0])

    # 4. Inner tub cavity & bunched blue sailcloth inside the oval rim
    # Inner ellipse: center (15.5, 10.6), rx=12.4, ry=4.1
    for y in range(6, 16):
        for x in range(3, 29):
            dx = (x - cx) / 12.4
            dy = (y - 10.6) / 4.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.82:
                    put_px(img, x, y, darkwood[0])
                elif y == 7 and d2 >= 0.55:
                    # Glimpse of dark inner tarred staves along far upper wall
                    put_px(img, x, y, darkwood[1] if x < 16 else darkwood[2])
                else:
                    # Base folded blue sailcloth filling tub
                    wave = math.sin(x * 0.75 + y * 0.9) + 0.5 * math.cos(x * 0.4 - y * 1.1)
                    if wave > 0.65:
                        bc = blue[5] if x < 20 else blue[4]
                    elif wave > 0.1:
                        bc = blue[4] if x < 22 else blue[3]
                    elif wave > -0.45:
                        bc = blue[3] if x < 22 else blue[2]
                    else:
                        bc = blue[1]
                    put_px(img, x, y, bc)

    # Sculpt prominent bunched cloth mounds (left side, center gap between treadles, right side)
    # Left bunched cloth mound (x=4..6, y=8..13)
    put_px(img, 5, 8, blue[0])
    put_px(img, 6, 8, blue[4])
    put_px(img, 4, 9, blue[4])
    put_px(img, 5, 9, blue[5])
    put_px(img, 6, 9, blue[3])
    put_px(img, 4, 10, blue[3])
    put_px(img, 5, 10, blue[4])
    put_px(img, 6, 10, blue[1])
    put_px(img, 5, 11, blue[2])
    put_px(img, 6, 11, blue[3])
    put_px(img, 6, 12, blue[2])

    # Center bunched sailcloth billowing up between the two treadles (x=14..17, y=7..14)
    hline(img, 14, 17, 7, blue[0])
    for y in range(8, 15):
        put_px(img, 14, y, blue[2] if y % 3 == 0 else blue[4])
        put_px(img, 15, y, blue[5] if y in (8, 9, 12) else blue[4])
        put_px(img, 16, y, blue[4] if y != 10 else blue[1])
        put_px(img, 17, y, blue[1] if y % 3 == 0 else blue[3])
    hline(img, 14, 16, 10, blue[1])  # deep cloth fold crease in middle bunch
    put_px(img, 15, 11, blue[5])

    # Right bunched cloth mound (x=25..27, y=8..13)
    put_px(img, 25, 8, blue[4])
    put_px(img, 26, 8, blue[0])
    put_px(img, 25, 9, blue[4])
    put_px(img, 26, 9, blue[3])
    put_px(img, 27, 9, blue[2])
    put_px(img, 25, 10, blue[1])
    put_px(img, 26, 10, blue[3])
    put_px(img, 27, 10, blue[2])
    put_px(img, 25, 11, blue[3])
    put_px(img, 26, 11, blue[2])

    # Compressed cloth shadow pockets right behind & beside where treadles press down
    hline(img, 7, 13, 7, blue[1])
    hline(img, 18, 24, 7, blue[1])

    # 5. Two broad wooden treadles pressing the sailcloth, square ends projecting over front rim
    # Left treadle: x=7..13 (7px broad), Right treadle: x=18..24 (7px broad)
    for tx0, tx1 in ((7, 13), (18, 24)):
        is_left = tx0 < 15
        # Cast shadow on front rim & tarred oak staves beneath overhanging square end
        hline(img, tx0 + 1, tx1 + 1, 22, darkwood[0])
        vline(img, tx1 + 1, 15, 21, darkwood[0])

        # Back edge resting on sailcloth inside tub (y=8)
        hline(img, tx0, tx1, 8, cedar[0])

        # Broad top plank plane (y=9..17) crossing over front rim (y=15..16)
        for y in range(9, 18):
            put_px(img, tx0, y, cedar[0])
            put_px(img, tx1, y, cedar[0])
            for x in range(tx0 + 1, tx1):
                rel = x - (tx0 + 1)  # 0..4
                if y in (11, 14):
                    # Foot-grip tread grooves across plank
                    c = cedar[2] if rel < 4 else cedar[1]
                elif y in (12, 15):
                    c = cedar[6] if (rel < 3 and is_left) else cedar[5]
                else:
                    if rel == 0:
                        c = cedar[6] if is_left else cedar[5]
                    elif rel in (1, 2):
                        c = cedar[5] if is_left else cedar[4]
                    elif rel == 3:
                        c = cedar[4]
                    else:
                        c = cedar[3]
                put_px(img, x, y, c)

        # Sharp square projecting front-top ridge (y=18)
        put_px(img, tx0, 18, cedar[0])
        put_px(img, tx1, 18, cedar[0])
        for x in range(tx0 + 1, tx1):
            put_px(img, x, 18, cedar[6] if x < tx1 - 1 else cedar[5])

        # Square vertical front end-grain face projecting in front of rim (y=19..20)
        for y in (19, 20):
            put_px(img, tx0, y, cedar[0])
            put_px(img, tx1, y, cedar[0])
            for x in range(tx0 + 1, tx1):
                rel = x - (tx0 + 1)
                if y == 19:
                    c = cedar[3] if rel % 2 == 0 else cedar[4]
                else:
                    c = cedar[2] if rel < 3 else cedar[1]
                put_px(img, x, y, c)

        # Crisp straight horizontal bottom outline of square end (y=21)
        hline(img, tx0, tx1, 21, cedar[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-scallop-back-cargo-sled", (48, 32), draw_cargo_sled()),
        ("fa-nested-cork-sheets", (32, 16), draw_nested_cork_sheets()),
        ("fa-quayside-boothtub", (32, 32), draw_quayside_boothtub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()