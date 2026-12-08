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
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x},{y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-pirate-ballast-pig (32x16)
# Three long iron ballast weights stacked two below and one above,
# slate-blue top faces, deep rectangular grip notches in blunt front ends.
# ---------------------------------------------------------------------------
def draw_single_pig(img, x0, y0, cast_shadow_left=False):
    tile = PAL["tile"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # Back top edge (chamfered 1px inward at x0+1..x0+10 for receding ingot taper)
    hline(img, x0 + 1, x0 + 10, y0, tile[0])

    # Slate-blue top face (y0+1 .. y0+4, 4px + back edge = 5px top plane)
    for dy in range(1, 5):
        y = y0 + dy
        put(img, x0, y, tile[0])
        put(img, x0 + 11, y, steel[0])
        # Left sunlit chamfer
        put(img, x0 + 1, y, tile[5] if dy < 4 else tile[6])
        # Right shaded chamfer
        put(img, x0 + 10, y, tile[2])
        # Flat slate-blue top table (x0+2 .. x0+9)
        for dx in range(2, 10):
            if dy == 1:
                col = tile[4] if dx < 7 else tile[3]
            elif dy == 4:
                # Front-top sunlit bevel ridge
                col = tile[6] if dx < 6 else tile[5]
            else:
                col = tile[4] if dx < 7 else tile[3]
            put(img, x0 + dx, y, col)

    # Foundry stamp / longitudinal ingot groove on top plane
    put(img, x0 + 4, y0 + 2, tile[2])
    put(img, x0 + 5, y0 + 2, tile[2])
    put(img, x0 + 6, y0 + 2, tile[2])
    put(img, x0 + 7, y0 + 2, tile[5])
    put(img, x0 + 5, y0 + 3, tile[5])
    put(img, x0 + 6, y0 + 3, tile[5])

    # If the upper pig sits on the left side of this lower-right pig, cast diagonal shadow
    if cast_shadow_left:
        for dy in range(1, 5):
            y = y0 + dy
            for dx in range(1, 5):
                put(img, x0 + dx, y, tile[1] if dx < 4 else tile[2])
            put(img, x0 + 5, y, tile[2] if dy < 4 else tile[3])

    # Blunt cast-iron front end (y0+5 .. y0+9, 5px tall, full 12px width x0..x0+11)
    # Row y0+5: top shoulder of blunt front face
    y_f0 = y0 + 5
    put(img, x0, y_f0, steel[0])
    put(img, x0 + 11, y_f0, steel[0])
    for dx in range(1, 11):
        if dx <= 2:
            col = steel[4]
        elif dx <= 8:
            col = steel[3]
        else:
            col = steel[2]
        if cast_shadow_left and dx <= 4:
            col = steel[1]
        put(img, x0 + dx, y_f0, col)

    # Rows y0+6 .. y0+7: blunt front cheeks flanking deep rectangular grip notch (x0+4..x0+7)
    for row_idx, y_fn in enumerate((y0 + 6, y0 + 7)):
        put(img, x0, y_fn, steel[0])
        put(img, x0 + 11, y_fn, steel[0])
        # Left blunt iron pillar (dx = 1..3)
        put(img, x0 + 1, y_fn, steel[3] if not cast_shadow_left else steel[1])
        put(img, x0 + 2, y_fn, steel[3] if not cast_shadow_left else steel[2])
        put(img, x0 + 3, y_fn, steel[1])  # left inner rim of notch
        # Deep rectangular grip notch cavity (dx = 4..7, 4px wide x 2px tall)
        if row_idx == 0:
            for dx in range(4, 8):
                put(img, x0 + dx, y_fn, kuro[0])
        else:
            put(img, x0 + 4, y_fn, kuro[0])
            put(img, x0 + 5, y_fn, steel[0])
            put(img, x0 + 6, y_fn, steel[1])
            put(img, x0 + 7, y_fn, steel[1])
        # Right inner wall of notch catches top-left light (dx = 8)
        put(img, x0 + 8, y_fn, steel[4] if row_idx == 0 else steel[3])
        # Right blunt iron pillar (dx = 9..10)
        put(img, x0 + 9, y_fn, steel[2])
        put(img, x0 + 10, y_fn, steel[1])

    # Row y0+8: solid lower iron sill beneath the rectangular grip notch
    y_f3 = y0 + 8
    put(img, x0, y_f3, steel[0])
    put(img, x0 + 11, y_f3, steel[0])
    put(img, x0 + 1, y_f3, steel[2])
    put(img, x0 + 2, y_f3, steel[2])
    put(img, x0 + 3, y_f3, steel[2])
    # Sunlit bottom lip of the grip notch
    put(img, x0 + 4, y_f3, steel[4])
    put(img, x0 + 5, y_f3, steel[4])
    put(img, x0 + 6, y_f3, steel[3])
    put(img, x0 + 7, y_f3, steel[3])
    put(img, x0 + 8, y_f3, steel[2])
    put(img, x0 + 9, y_f3, steel[1])
    put(img, x0 + 10, y_f3, steel[1])

    # Row y0+9: heavy blunt bottom outline
    hline(img, x0, x0 + 11, y0 + 9, steel[0])


def build_ballast_pig():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    tile = PAL["tile"]

    # Soft opaque ground contact shadow under the stacked iron pigs
    hline(img, 3, 29, 15, asphalt[0])
    put(img, 2, 15, pavement[0])
    put(img, 30, 15, pavement[0])
    put(img, 30, 14, pavement[0])

    # Dark shadowed tunnel gap between the two lower pigs (x = 14..17)
    fill_rect(img, 14, 9, 17, 12, kuro[0])
    fill_rect(img, 14, 13, 17, 14, asphalt[0])

    # Two lower ballast pigs (left x=2..13, right x=18..29, y=5..14)
    draw_single_pig(img, 2, 5, cast_shadow_left=False)
    draw_single_pig(img, 18, 5, cast_shadow_left=True)

    # Shade inner right edge of bottom-left pig where top pig overhangs
    vline(img, 9, 6, 9, tile[2])

    # Upper ballast pig centered atop the two below (x=10..21, y=1..10)
    draw_single_pig(img, 10, 1, cast_shadow_left=False)

    # Crisp 1px occlusion shadow directly under the upper pig's blunt front base
    hline(img, 10, 13, 11, steel[1])
    hline(img, 18, 21, 11, steel[1])
    put(img, 13, 11, steel[0])
    put(img, 18, 11, steel[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-pirate-handbarrow (48x32)
# Low oak dock barrow on two feet and a single solid wheel,
# scarlet canvas bale on the slatted bed, two thick handles projecting behind.
# ---------------------------------------------------------------------------
def build_handbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    red = PAL["red"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadows (opaque dark ramp shades only)
    hline(img, 4, 12, 28, asphalt[0])
    hline(img, 5, 11, 29, pavement[0])
    put(img, 3, 28, pavement[0])
    put(img, 13, 28, pavement[0])
    # Soft under-bed & far-foot shadow
    hline(img, 13, 33, 26, pavement[0])
    hline(img, 27, 32, 25, asphalt[0])
    # Near-foot contact shadow
    hline(img, 29, 35, 28, asphalt[0])
    hline(img, 30, 35, 29, pavement[0])
    put(img, 36, 28, pavement[0])

    # 2. Far (back/north) oak foot (x=28..31, y=18..25, offset up for 3/4 depth)
    vline(img, 28, 18, 25, wood[0])
    vline(img, 29, 18, 24, wood[2])
    vline(img, 30, 18, 24, wood[1])
    vline(img, 31, 18, 25, wood[0])
    hline(img, 28, 31, 25, wood[0])

    # 3. Far (back/north) wheel fork, side-rail, and upper thick handle
    # Far fork arm reaching behind the top-right of the wheel
    hline(img, 8, 13, 13, wood[0])
    hline(img, 8, 13, 14, wood[4])
    hline(img, 9, 13, 15, wood[2])
    # Far side-rail behind the slatted bed (x=13..35, y=11..13)
    hline(img, 13, 35, 11, wood[0])
    hline(img, 13, 35, 12, cedar[4])
    hline(img, 13, 35, 13, wood[3])
    # Far thick handle projecting behind the bed (x=35..45, y=11..14, 4px thick)
    hline(img, 35, 44, 11, wood[0])
    hline(img, 35, 44, 12, cedar[4])
    hline(img, 35, 44, 13, wood[3])
    hline(img, 35, 44, 14, wood[0])
    put(img, 44, 12, wood[5])
    put(img, 45, 12, wood[0])
    put(img, 45, 13, wood[0])

    # 4. Single solid wheel on the left (3/4 top-down thick cylinder + solid oak disk)
    # Back/top tyre thickness centered at (7.0, 20.5) and front disk centered at (8.5, 21.5)
    for y in range(14, 28):
        for x in range(2, 15):
            # Distance to back rim ellipse (top-left tire depth)
            db = ((x - 7.2) / 5.2) ** 2 + ((y - 20.6) / 6.1) ** 2
            # Distance to front wheel face ellipse
            df = ((x - 8.5) / 5.2) ** 2 + ((y - 21.3) / 6.2) ** 2

            if df <= 1.0:
                if df >= 0.72:
                    # Outer iron hoop tire rim of solid wheel
                    if df >= 0.86:
                        put(img, x, y, steel[0])
                    else:
                        put(img, x, y, steel[3] if (x + y) < 29 else steel[1])
                else:
                    # Solid joined oak disk face (no spokes!)
                    if x + y < 28:
                        col = cedar[4] if y != 20 else wood[4]
                    elif x + y < 31:
                        col = wood[5] if y != 22 else wood[3]
                    else:
                        col = wood[3] if y != 24 else wood[2]
                    # Subtle horizontal plank join seams across the solid wooden wheel
                    if y in (19, 23):
                        col = wood[2] if x < 9 else wood[1]
                    put(img, x, y, col)
            elif db <= 1.0 and (x <= 9 or y <= 18):
                # 3/4 top-left visible tire tread thickness
                if db >= 0.76:
                    put(img, x, y, steel[0])
                else:
                    put(img, x, y, steel[5] if y <= 17 else steel[3])

    # Solid wheel iron hub boss at (8..9, 20..22)
    fill_rect(img, 7, 20, 9, 22, steel[0])
    put(img, 8, 20, steel[5])
    put(img, 7, 21, steel[4])
    put(img, 8, 21, steel[3])
    put(img, 9, 21, steel[2])
    put(img, 8, 22, steel[1])

    # 5. Slatted oak bed (top plane x=13..35, y=13..18)
    # End cross-beams at x=13..14 and x=34..35, with 2px cross-slats & 1px dark gaps
    vline(img, 13, 12, 19, wood[0])
    vline(img, 14, 13, 18, cedar[4])
    vline(img, 35, 12, 19, wood[0])

    slat_starts = [15, 18, 21, 24, 27, 30, 33]
    # Dark structural under-rail & gaps between slats
    for gx in [17, 20, 23, 26, 29, 32]:
        vline(img, gx, 13, 15, wood[0])
        vline(img, gx, 16, 18, asphalt[0])

    for sx in slat_starts:
        for sy in range(13, 19):
            c_left = cedar[4] if sy <= 15 else wood[5]
            c_right = wood[5] if sy <= 14 else wood[4]
            # Cast shadow from the bale onto right-hand slats
            if sx >= 30 and sy <= 17:
                c_left = wood[3] if sx == 33 else wood[2]
                c_right = wood[2] if sx == 33 else wood[1]
            put(img, sx, sy, c_left)
            if sx + 1 <= 34:
                put(img, sx + 1, sy, c_right)

    # 6. Near (front/south) wheel fork, front oak beam, near thick handle, and near foot
    # Front fork arm bolting onto the wheel axle (x=8..13, y=19..22)
    hline(img, 8, 13, 19, wood[0])
    hline(img, 8, 13, 20, cedar[4])
    hline(img, 8, 13, 21, wood[3])
    hline(img, 9, 13, 22, wood[0])
    put(img, 8, 20, wood[0])
    put(img, 8, 21, steel[4])  # axle bolt head

    # Near oak side-rail front face (x=13..35, y=19..22)
    hline(img, 13, 35, 19, cedar[5])
    hline(img, 24, 35, 19, cedar[4])
    hline(img, 13, 35, 20, wood[4])
    hline(img, 13, 35, 21, wood[2])
    hline(img, 13, 35, 22, wood[0])
    # Wood grain texture & iron bolts on front beam
    put(img, 15, 20, steel[3])
    put(img, 18, 20, wood[5])
    put(img, 19, 20, wood[5])
    put(img, 25, 20, wood[3])
    put(img, 32, 20, steel[3])

    # Near thick handle projecting behind the bed (x=35..45, y=19..22, 4px thick)
    hline(img, 36, 44, 19, wood[0])
    hline(img, 35, 44, 20, cedar[4])
    hline(img, 35, 44, 21, wood[3])
    hline(img, 35, 44, 22, wood[0])
    put(img, 44, 20, wood[5])
    put(img, 45, 20, wood[0])
    put(img, 45, 21, wood[0])

    # Near sturdy oak foot + diagonal gusset brace (x=29..34, y=22..28)
    put(img, 29, 23, wood[0])
    put(img, 30, 23, wood[3])
    put(img, 30, 24, wood[0])
    vline(img, 31, 22, 28, wood[0])
    vline(img, 32, 22, 27, wood[4])
    vline(img, 33, 22, 27, wood[2])
    vline(img, 34, 22, 28, wood[0])
    hline(img, 31, 34, 28, wood[0])
    put(img, 32, 23, wood[3])  # under-rail shadow on leg top

    # 7. Scarlet canvas bale resting on the slatted bed (x=17..30, y=3..17)
    # Occlusion shadow on the slats right along the bale's front/right base
    hline(img, 18, 31, 18, wood[1])
    vline(img, 31, 13, 17, wood[1])

    # Bale silhouette with slight 1px rope cinch indentations at x=21 and x=26
    for y in range(3, 18):
        for x in range(17, 31):
            # Rounded stuffed canvas corners
            if y == 3 and (x in (17, 30) or x in (21, 26)):
                continue
            if y == 17 and (x in (17, 30) or x in (21, 26)):
                continue

            # Outer material-matched outline (red[0])
            is_top_edge = (y == 3) or (y == 4 and x in (17, 30, 21, 26))
            is_bot_edge = (y == 17) or (y == 16 and x in (17, 30, 21, 26))
            is_side_edge = x in (17, 30)
            if is_top_edge or is_bot_edge or is_side_edge:
                put(img, x, y, red[0])
                continue

            # Top plane of scarlet canvas bale (y = 4..10)
            if y <= 10:
                if y <= 6 and x <= 23:
                    col = red[5] if (x <= 20 and y <= 5) else red[4]
                elif y == 10:
                    # Rounded front-top canvas bolster catching light
                    col = red[4] if x <= 25 else red[3]
                else:
                    col = red[4] if x <= 22 else (red[3] if x <= 27 else red[2])
            else:
                # Front & shaded right canvas face (y = 11..16)
                if x >= 28:
                    col = red[1]
                elif y >= 15:
                    col = red[1] if x >= 24 else red[2]
                else:
                    col = red[3] if (x <= 20 and y <= 13) else red[2]
            put(img, x, y, col)

    # Canvas fold highlights on top-left & front bolster
    put(img, 19, 5, red[5])
    put(img, 20, 5, red[5])
    put(img, 23, 6, red[5])
    put(img, 19, 11, red[3])
    put(img, 23, 11, red[3])
    put(img, 24, 12, red[3])

    # Hemp rope bindings cinched tightly around the scarlet canvas bale
    for rx in (21, 26):
        put(img, rx, 4, straw[0])
        for ry in range(5, 11):
            put(img, rx, ry, straw[4] if ry <= 8 else straw[5])
        for ry in range(11, 16):
            put(img, rx, ry, straw[3] if ry <= 13 else straw[1])
        put(img, rx, 16, straw[0])

    # Longitudinal cross-twine across top plane & knot
    for tx in range(18, 30):
        put(img, tx, 7, straw[4] if tx <= 24 else straw[2])
    put(img, 21, 7, straw[5])
    put(img, 26, 7, straw[4])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-pirate-coopers-cask (32x32)
# Unfinished honey-colored cask staves flare apart like a crown around an open top,
# while one broad black hoop holds their squared lower ends together.
# ---------------------------------------------------------------------------
def build_coopers_cask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath the squared lower ends
    hline(img, 8, 24, 29, asphalt[0])
    hline(img, 7, 25, 30, pavement[0])
    put(img, 6, 29, pavement[0])
    put(img, 25, 29, asphalt[0])
    put(img, 26, 29, pavement[0])
    put(img, 26, 28, pavement[0])

    # 2. Dark lower interior core of the cask (behind front V-gaps, below y=10)
    for y in range(10, 21):
        half_w = int(round(9.5 - (y - 10) * 0.25))
        hline(img, 16 - half_w, 16 + half_w, y, wood[0] if y >= 15 else floorwood[1])

    # 3. Back half of the flared stave crown (6 back staves seen from inside open top)
    # Each tuple: (top_x0, top_x1, bot_x0, bot_x1, y_top)
    back_staves = [
        (4, 6, 7, 9, 5),
        (8, 11, 10, 12, 3),
        (13, 15, 13, 15, 2),
        (17, 19, 17, 19, 2),
        (21, 24, 20, 22, 3),
        (26, 28, 23, 25, 5),
    ]
    y_back_bot = 15
    for idx, (tx0, tx1, bx0, bx1, y_top) in enumerate(back_staves):
        for y in range(y_top, y_back_bot + 1):
            t = (y - y_top) / max(1, (y_back_bot - y_top))
            lx = int(round(tx0 + (bx0 - tx0) * t))
            rx = int(round(tx1 + (bx1 - tx1) * t))
            for x in range(lx, rx + 1):
                if y == y_top:
                    # Top outer outline of each crown stave tooth
                    put(img, x, y, floorwood[0])
                elif y == y_top + 1:
                    if x == lx or x == rx:
                        put(img, x, y, floorwood[0])
                    else:
                        # Squared top end-grain thickness catching top light
                        put(img, x, y, cedar[6] if idx >= 2 else cedar[5])
                else:
                    if x == lx or x == rx:
                        put(img, x, y, floorwood[0] if y <= y_top + 5 else floorwood[1])
                    else:
                        # Concave interior lighting: top-left light illuminates right-inner wall
                        if y >= 13:
                            col = wood[1]
                        elif idx <= 1:
                            col = floorwood[1]
                        elif idx == 2:
                            col = floorwood[2]
                        elif idx == 3:
                            col = floorwood[3] if y <= 10 else floorwood[2]
                        else:
                            col = floorwood[4] if y <= 9 else floorwood[3]
                        put(img, x, y, col)

    # 4. Front half of the crown: 7 honey-colored staves flaring apart at top (x=2..30),
    # converging tightly together at the lower hoop (y=20) & squared lower ends (y=26..28).
    # Tuple: (top_x0, top_x1, base_x0, base_x1, y_top, y_bot, light_tier)
    front_staves = [
        (2, 4, 6, 8, 7, 26, 0),     # F0: far-left sunlit crown profile
        (6, 8, 9, 11, 9, 27, 1),    # F1: front-left stave
        (10, 13, 12, 14, 11, 28, 2),  # F2: front-mid-left stave
        (15, 17, 15, 17, 12, 28, 3),  # F3: front-center stave
        (19, 22, 18, 20, 11, 28, 4),  # F4: front-mid-right stave
        (24, 26, 21, 23, 9, 27, 5),   # F5: front-right stave
        (28, 30, 24, 26, 7, 26, 6),   # F6: far-right shaded crown profile
    ]

    y_converge = 19
    for idx, (tx0, tx1, bx0, bx1, y_top, y_bot, tier) in enumerate(front_staves):
        # Pick honey-wood ramp shades by top-left lighting across the curved front
        if tier == 0:
            c_end, c_hi, c_mid, c_sh = yellow[5], yellow[4], floorwood[5], yellow[3]
        elif tier == 1:
            c_end, c_hi, c_mid, c_sh = cedar[6], yellow[4], floorwood[5], floorwood[4]
        elif tier == 2:
            c_end, c_hi, c_mid, c_sh = cedar[6], floorwood[5], yellow[3], floorwood[4]
        elif tier == 3:
            c_end, c_hi, c_mid, c_sh = cedar[6], floorwood[5], floorwood[4], floorwood[3]
        elif tier == 4:
            c_end, c_hi, c_mid, c_sh = cedar[5], floorwood[4], floorwood[3], floorwood[2]
        elif tier == 5:
            c_end, c_hi, c_mid, c_sh = cedar[4], floorwood[3], floorwood[2], floorwood[1]
        else:
            c_end, c_hi, c_mid, c_sh = cedar[3], floorwood[2], floorwood[1], wood[1]

        for y in range(y_top, y_bot + 1):
            if y <= y_converge:
                t = (y - y_top) / max(1, (y_converge - y_top))
                lx = int(round(tx0 + (bx0 - tx0) * t))
                rx = int(round(tx1 + (bx1 - tx1) * t))
            else:
                lx, rx = bx0, bx1

            for x in range(lx, rx + 1):
                # Outer left/right silhouette outlines & squared bottom edge
                is_outer_left = (idx == 0 and x == lx)
                is_outer_right = (idx == 6 and x == rx)
                if y == y_top or y == y_bot or is_outer_left or is_outer_right:
                    put(img, x, y, wood[0] if (y == y_bot or is_outer_right) else floorwood[0])
                    continue

                # Squared top end-grain face of each flared front stave (2px rim detail)
                if y == y_top + 1:
                    if x == lx or x == rx:
                        put(img, x, y, floorwood[0])
                    else:
                        put(img, x, y, c_end)
                    continue
                if y == y_top + 2 and lx < x < rx:
                    put(img, x, y, c_hi)
                    continue

                # Flared stave edges & converged lower stave seams
                if x == lx:
                    if y < y_converge - 1:
                        put(img, x, y, floorwood[0])
                    else:
                        # Tightly pressed vertical seam line between lower staves
                        put(img, x, y, floorwood[1] if idx <= 3 else floorwood[0])
                elif x == rx and y < y_converge - 1:
                    put(img, x, y, floorwood[0])
                else:
                    # Unfinished honey-wood grain shading
                    col = c_hi if (x == lx + 1 and tier <= 4) else c_mid
                    if x == rx and tier >= 3:
                        col = c_sh
                    # Subtle raw wood vertical grain streaks
                    if (x + y) % 5 == 0 and y > y_top + 3:
                        col = c_sh if col == c_mid else c_mid
                    put(img, x, y, col)

    # 5. One broad black iron hoop holding the squared lower ends together
    # Wraps across x=5..27 with gentle 3/4 cylindrical curve (+1..2px lower in center)
    for x in range(5, 28):
        dist = abs(x - 16)
        if dist >= 9:
            hy0 = 19
        elif dist >= 5:
            hy0 = 20
        else:
            hy0 = 21

        # 5px broad hoop height: hy0 .. hy0+4
        for dy in range(5):
            y = hy0 + dy
            if x in (5, 27):
                if 1 <= dy <= 3:
                    put(img, x, y, kuro[0])
                continue

            if dy == 0 or dy == 4:
                # Top and bottom iron hoop edges
                put(img, x, y, kuro[0])
            elif dy == 1:
                # Upper sheen of broad black hoop catching top-left light
                if x <= 11:
                    col = kuro[4]
                elif x <= 18:
                    col = kuro[3]
                elif x <= 23:
                    col = kuro[2]
                else:
                    col = kuro[1]
                put(img, x, y, col)
            elif dy == 2:
                # Broad black iron body
                if x <= 10:
                    col = kuro[3]
                elif x <= 18:
                    col = kuro[2]
                elif x <= 23:
                    col = kuro[1]
                else:
                    col = kuro[0]
                put(img, x, y, col)
            else:
                # Lower shaded half of broad black hoop
                if x <= 11:
                    col = kuro[2]
                elif x <= 20:
                    col = kuro[1]
                else:
                    col = kuro[0]
                put(img, x, y, col)

        # Crisp 1px drop shadow directly onto the squared lower stave ends below the hoop
        if 7 <= x <= 25:
            y_under = hy0 + 5
            r_u, g_u, b_u, a_u = img.getpixel((x, y_under))
            if a_u == 255 and (r_u, g_u, b_u) != (wood[0][0], wood[0][1], wood[0][2]):
                put(img, x, y_under, floorwood[1] if x <= 17 else floorwood[0])

    # Cooper's overlapped strap seam & two iron rivets on the broad black hoop
    vline(img, 14, 22, 24, kuro[0])
    put(img, 15, 22, kuro[5])
    put(img, 15, 24, kuro[4])

    return img


def main():
    random.seed(1720)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-ballast-pig", 32, 16, build_ballast_pig()),
        ("fa-pirate-handbarrow", 48, 32, build_handbarrow()),
        ("fa-pirate-coopers-cask", 32, 32, build_coopers_cask()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()