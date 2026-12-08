import sys
import os
import math
import random
from pathlib import Path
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = set()
for ramp in PAL.values():
    for c in ramp:
        VALID_RGBS.add(c[:3])

def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)

def fill_rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, c)

def draw_stocks():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    br = PAL["brick"]
    ch = PAL["cha"]
    ink = PAL["ink"]

    # Contact shadow
    fill_rect(img, 2, 27, 45, 29, ink[0])
    fill_rect(img, 4, 29, 13, 30, ink[0])
    fill_rect(img, 34, 29, 43, 30, ink[0])
    put(img, 1, 28, ink[0])
    put(img, 46, 28, ink[0])

    # Splayed feet bases (3/4 top-down)
    # Left foot: x=3..12, y=22..29 (top plane y=22..25, front face y=26..29)
    fill_rect(img, 3, 22, 12, 29, dw[0])
    fill_rect(img, 4, 23, 11, 25, dw[3])
    fill_rect(img, 4, 23, 10, 23, dw[4])
    fill_rect(img, 4, 26, 11, 28, dw[2])
    fill_rect(img, 4, 28, 11, 28, dw[1])
    # Splayed flare on left
    put(img, 2, 25, dw[0])
    put(img, 2, 26, dw[2])
    put(img, 2, 27, dw[1])
    put(img, 2, 28, dw[0])

    # Right foot: x=35..44, y=22..29
    fill_rect(img, 35, 22, 44, 29, dw[0])
    fill_rect(img, 36, 23, 43, 25, dw[3])
    fill_rect(img, 36, 23, 42, 23, dw[4])
    fill_rect(img, 36, 26, 43, 28, dw[2])
    fill_rect(img, 36, 28, 43, 28, dw[1])
    # Splayed flare on right
    put(img, 45, 25, dw[0])
    put(img, 45, 26, dw[2])
    put(img, 45, 27, dw[1])
    put(img, 45, 28, dw[0])

    # Squat vertical side posts (back parts & structure)
    # Left post: x=5..10, y=3..25
    fill_rect(img, 5, 3, 10, 25, dw[0])
    fill_rect(img, 6, 4, 9, 6, dw[4])   # Post top plane (3/4 view)
    put(img, 6, 4, dw[5])
    fill_rect(img, 6, 7, 9, 24, dw[2])  # Post front face
    fill_rect(img, 6, 7, 7, 24, dw[3])  # Left highlight on post
    fill_rect(img, 9, 7, 9, 24, dw[1])  # Right shadow on post

    # Right post: x=37..42, y=3..25
    fill_rect(img, 37, 3, 42, 25, dw[0])
    fill_rect(img, 38, 4, 41, 6, dw[4]) # Post top plane
    put(img, 38, 4, dw[5])
    fill_rect(img, 38, 7, 41, 24, dw[2])
    fill_rect(img, 38, 7, 39, 24, dw[3])
    fill_rect(img, 41, 7, 41, 24, dw[1])

    # Two black oak planks clamped together (x=8..39, y=5..24)
    # Using kuro + darkwood for rich black oak
    # Top plane of upper plank: y=5..9
    fill_rect(img, 8, 5, 39, 24, kr[0])
    fill_rect(img, 9, 6, 38, 9, kr[3])
    fill_rect(img, 9, 6, 37, 6, kr[4])  # Top-left rim highlight
    fill_rect(img, 9, 9, 38, 9, kr[4])  # Front bevel highlight of top plank
    # Wood grain on top plane
    for gx in [12, 13, 19, 20, 28, 29, 34]:
        put(img, gx, 7, kr[2])
        put(img, gx + 1, 8, kr[2])

    # Upper plank front face: y=10..15
    fill_rect(img, 9, 10, 38, 15, kr[2])
    fill_rect(img, 9, 10, 38, 11, kr[3])
    # Wood grain texture on upper plank
    for gx in range(10, 37, 4):
        put(img, gx, 12, kr[1])
        put(img, gx + 1, 12, kr[1])
        put(img, gx + 2, 14, dw[1])

    # Clamped seam line between upper and lower plank at y=16
    fill_rect(img, 8, 16, 39, 16, kr[0])
    # Top lip highlight of lower plank just below seam
    fill_rect(img, 9, 17, 38, 17, kr[3])

    # Lower plank front face: y=18..23
    fill_rect(img, 9, 18, 38, 23, kr[1])
    fill_rect(img, 9, 18, 38, 20, kr[2])
    for gx in range(11, 36, 5):
        put(img, gx, 19, dw[1])
        put(img, gx + 1, 21, kr[0])
        put(img, gx + 2, 22, kr[0])

    # Carve out the 3 holes along the seam (y=16):
    # 1. Left wrist hole: center x=14, y=16 (width 4, height 5: x=13..16, y=14..18)
    # 2. Large center neck hole: center x=23.5, y=16 (width 8, height 7: x=20..27, y=13..19)
    # 3. Right wrist hole: center x=33, y=16 (width 4, height 5: x=32..35, y=14..18)

    # Helper to draw 3/4 depth hole (shows inner thickness of plank at top/left, opening at bottom/right)
    # Left wrist hole (x=13..16, y=14..18)
    fill_rect(img, 12, 13, 17, 19, kr[0]) # outline around hole
    fill_rect(img, 13, 14, 16, 15, dw[1]) # inner upper wood thickness visible in 3/4
    fill_rect(img, 13, 16, 16, 18, (0, 0, 0, 0)) # actual transparent pass-through hole
    fill_rect(img, 13, 19, 16, 19, kr[3]) # bottom inner rim highlight catching top-left light

    # Right wrist hole (x=31..34, y=14..18)
    fill_rect(img, 30, 13, 35, 19, kr[0])
    fill_rect(img, 31, 14, 34, 15, dw[1])
    fill_rect(img, 31, 16, 34, 18, (0, 0, 0, 0))
    fill_rect(img, 31, 19, 34, 19, kr[3])

    # Large center neck hole (x=20..27, y=12..19)
    fill_rect(img, 19, 12, 28, 19, kr[0])
    fill_rect(img, 20, 11, 27, 20, kr[0])
    # Top arch thickness
    fill_rect(img, 21, 12, 26, 13, dw[1])
    fill_rect(img, 20, 13, 27, 14, dw[1])
    put(img, 20, 15, dw[2])
    put(img, 20, 16, dw[2])
    # Transparent hole interior
    fill_rect(img, 21, 15, 27, 18, (0, 0, 0, 0))
    fill_rect(img, 22, 19, 25, 19, (0, 0, 0, 0))
    # Bottom collar bevel catching light
    fill_rect(img, 21, 19, 21, 19, kr[4])
    fill_rect(img, 26, 19, 26, 19, kr[3])
    fill_rect(img, 22, 20, 25, 20, kr[4])

    # Rusty hinge across the left front corner (x=6..11, y=12..19)
    # Hinge wraps around left post/plank corner and spans upper + lower planks
    fill_rect(img, 6, 12, 11, 19, br[0]) # dark rust outline
    fill_rect(img, 7, 13, 10, 15, br[3]) # upper strap
    fill_rect(img, 7, 17, 10, 18, br[2]) # lower strap
    fill_rect(img, 6, 15, 8, 16, br[4])  # corner knuckle joint
    put(img, 7, 13, ch[5])               # rusty orange highlight
    put(img, 7, 15, ch[6])               # knuckle highlight
    put(img, 9, 14, st[4])               # metallic rivet
    put(img, 9, 18, st[3])               # metallic rivet

    # Iron clasp / lock latch on right side (x=37..40, y=14..18)
    fill_rect(img, 37, 14, 40, 18, st[0])
    fill_rect(img, 38, 15, 39, 17, st[2])
    put(img, 38, 15, st[4])
    put(img, 38, 16, br[2]) # touch of rust

    return img

def draw_plague_mask_idol():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    kr = PAL["kuro"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]

    # Contact shadow at bottom
    fill_rect(img, 2, 29, 14, 30, ink[0])
    fill_rect(img, 3, 30, 13, 31, ink[0])

    # Square black foot (x=3..13, y=24..29)
    # 3/4 view: top ledge y=24..25, front face y=26..29
    fill_rect(img, 3, 24, 13, 29, kr[0])
    fill_rect(img, 4, 25, 12, 25, kr[3]) # Top plane of square foot
    fill_rect(img, 4, 25, 7, 25, kr[4])  # Top-left highlight
    fill_rect(img, 4, 26, 12, 28, kr[2]) # Front face of foot
    fill_rect(img, 4, 26, 5, 28, kr[3])  # Left lit edge
    fill_rect(img, 10, 26, 12, 28, kr[1]) # Right shadow edge

    # Hunched wooden idol cloaked body (x=4..13, y=13..24)
    # Hunched right-back profile: rises higher on right/back, hunches forward toward left
    fill_rect(img, 4, 13, 13, 24, wd[0])
    put(img, 4, 13, (0, 0, 0, 0)) # round off top-left shoulder

    # Hunched upper back / cloak top plane (y=12..15 on right side x=7..12)
    fill_rect(img, 7, 12, 13, 15, wd[0])
    fill_rect(img, 8, 13, 12, 15, wd[4])
    fill_rect(img, 8, 13, 10, 14, wd[5])

    # Cloaked front and vertical carved wood folds (y=15..23)
    fill_rect(img, 5, 14, 12, 23, wd[2])
    fill_rect(img, 5, 15, 7, 23, wd[4])  # Lit left-front cloak fold
    fill_rect(img, 6, 16, 6, 22, wd[5])  # Highlight ridge on wooden cloak
    fill_rect(img, 8, 15, 9, 23, wd[3])  # Mid wood tone
    fill_rect(img, 10, 16, 10, 23, wd[1]) # Carved fold crevice
    fill_rect(img, 11, 15, 12, 23, wd[2])
    fill_rect(img, 12, 17, 12, 23, wd[1]) # Dark right side

    # Carved wooden wing/arm tucked on front cloak
    fill_rect(img, 7, 17, 9, 20, cd[2])
    put(img, 7, 17, cd[3])
    put(img, 7, 18, cd[3])
    put(img, 9, 20, wd[0])

    # Hood under the broad hat (x=5..12, y=8..13)
    fill_rect(img, 5, 8, 12, 13, dw[0])
    fill_rect(img, 6, 9, 11, 12, dw[2])
    fill_rect(img, 10, 9, 11, 12, dw[3]) # Hood side

    # Long ivory mask beak jutting left from its cloaked front (x=0..9, y=9..15)
    # Outline in cream[0]
    fill_rect(img, 2, 9, 9, 14, cr[0])
    fill_rect(img, 1, 10, 5, 14, cr[0])
    put(img, 0, 12, cr[0])
    put(img, 0, 13, cr[0])
    put(img, 1, 14, cr[0])

    # Ivory beak top plane (3/4 view catching top-left light)
    fill_rect(img, 4, 10, 8, 11, cr[5])
    fill_rect(img, 2, 11, 5, 12, cr[5])
    put(img, 1, 12, cr[4])
    put(img, 5, 10, cr[6])
    put(img, 6, 10, cr[6])

    # Ivory beak side/underside shading
    fill_rect(img, 2, 13, 5, 13, cr[2])
    fill_rect(img, 5, 12, 8, 13, cr[3])
    put(img, 6, 13, cr[2])
    put(img, 8, 13, cr[1])

    # Dark goggle eye socket on the mask (x=6..7, y=10..11)
    put(img, 7, 10, kr[0])
    put(img, 7, 11, kr[1])
    put(img, 8, 10, cr[4]) # Eye rim highlight

    # Broad hat over its hood (x=2..14, y=2..9)
    # 3/4 view: wide brim + flat/low crown on top
    # Brim outline
    fill_rect(img, 2, 5, 14, 8, dw[0])
    fill_rect(img, 3, 4, 13, 9, dw[0])
    # Brim top plane
    fill_rect(img, 3, 5, 13, 7, dw[3])
    fill_rect(img, 3, 6, 12, 7, dw[4])
    fill_rect(img, 4, 8, 12, 8, dw[2]) # Front brim edge

    # Hat crown rising from center of brim (x=5..11, y=2..6)
    fill_rect(img, 5, 2, 11, 6, dw[0])
    fill_rect(img, 6, 2, 10, 4, dw[4]) # Top plane of crown (3/4 perspective)
    fill_rect(img, 6, 2, 8, 3, dw[5])  # Crown top-left highlight
    fill_rect(img, 6, 5, 10, 5, dw[2]) # Crown front band
    put(img, 6, 5, cd[3])              # Wooden hatband buckle detail

    return img

def draw_raven_trap():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    kr = PAL["kuro"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]

    # Contact shadow & dark cavity under the tilted trap (x=3..28, y=11..14)
    fill_rect(img, 3, 12, 28, 14, ink[0])
    fill_rect(img, 5, 11, 26, 14, ink[0])
    fill_rect(img, 7, 14, 24, 15, ink[0])

    # Interior dark shadow under raised front rim (x=6..23, y=9..12)
    fill_rect(img, 6, 9, 23, 12, kr[0])
    fill_rect(img, 8, 10, 21, 12, ink[1])

    # Pale bait bone visible beneath its raised front rim (x=11..19, y=10..13)
    # Outline in cream[0]
    fill_rect(img, 10, 10, 20, 13, cr[0])
    # Bone shaft & knobby ends
    put(img, 11, 10, cr[5])
    put(img, 11, 12, cr[4])
    put(img, 12, 11, cr[5])
    fill_rect(img, 13, 11, 17, 11, cr[6]) # Bright shaft highlight
    fill_rect(img, 13, 12, 17, 12, cr[3]) # Lower shaft shadow
    put(img, 18, 11, cr[5])
    put(img, 19, 10, cr[6])
    put(img, 19, 12, cr[4])

    # Low black wicker dome tilting up on the left-front, resting down on the right-back
    # Left side rim sits at y=8..9 (raised on stick); right side touches ground at y=12..13
    for x in range(5, 28):
        # Tilt offset: rises on left (x=5), drops on right (x=27)
        tilt = (x - 5) * 0.18
        dx = (x - 16.0) / 11.5
        arch = math.sqrt(max(0.0, 1.0 - dx * dx))
        top_y = int(round(6.5 - arch * 4.8 + tilt * 0.55))
        rim_y = int(round(8.2 + tilt + (1.0 - arch) * 1.2))
        if rim_y > 13:
            rim_y = 13
        if top_y < 2:
            top_y = 2

        for y in range(top_y, rim_y + 1):
            if y == top_y or y == rim_y or x == 5 or x == 27:
                put(img, x, y, kr[0])
            else:
                # 3/4 top-down lighting + wicker basket weave texture
                rel_y = (y - top_y) / max(1, (rim_y - top_y))
                weave = (x + y) % 2 == 0
                rib = (x % 3 == 0)
                if rel_y < 0.45:
                    # Top plane of dome
                    if x < 16:
                        c = kr[4] if weave else kr[3]
                        if rib:
                            c = kr[5]
                    else:
                        c = kr[3] if weave else kr[2]
                else:
                    # Front/side face of wicker dome
                    if x < 15:
                        c = kr[3] if weave else kr[2]
                    elif x < 22:
                        c = kr[2] if weave else kr[1]
                    else:
                        c = kr[1] if weave else kr[0]
                put(img, x, y, c)

    # Thick braided front rim along the tilted bottom edge of the wicker dome
    for x in range(6, 27):
        tilt = (x - 5) * 0.18
        dx = (x - 16.0) / 11.5
        arch = math.sqrt(max(0.0, 1.0 - dx * dx))
        rim_y = int(round(8.2 + tilt + (1.0 - arch) * 1.2))
        if rim_y > 13:
            rim_y = 13
        put(img, x, rim_y, kr[0])
        put(img, x, rim_y - 1, kr[4] if (x % 2 == 0 and x < 20) else kr[2])
        if x < 18:
            put(img, x, rim_y - 2, kr[1])

    # Stiff woven knob on top of the tilted dome (centered around x=14..17, y=0..3)
    fill_rect(img, 14, 0, 17, 3, kr[0])
    fill_rect(img, 15, 1, 16, 2, kr[4])
    put(img, 15, 1, kr[5]) # Top-left knob highlight
    put(img, 16, 2, kr[2]) # Bottom-right knob shadow

    # Forked prop stick holding up the raised left-front rim (x=4..9, y=7..14)
    # Outline in wood[0]
    fill_rect(img, 5, 7, 8, 14, wd[0])
    put(img, 4, 7, wd[0])
    put(img, 4, 8, wd[0])
    put(img, 9, 7, wd[0])
    put(img, 9, 8, wd[0])
    # Main prop shaft
    for y in range(9, 14):
        put(img, 6, y, cd[4]) # Lit left side of stick
        put(img, 7, y, wd[3]) # Shaded right side of stick
    # Y-fork branches propping the wicker rim at y=7..8
    put(img, 5, 7, cd[5])
    put(img, 5, 8, cd[4])
    put(img, 8, 7, cd[3])
    put(img, 8, 8, wd[3])
    put(img, 6, 8, wd[1]) # Notch between fork prongs

    return img

def verify_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")

def main():
    random.seed(42)
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stocks", draw_stocks(), (48, 32)),
        ("fa-plague-mask-idol", draw_plague_mask_idol(), (16, 32)),
        ("fa-raven-trap", draw_raven_trap(), (32, 16)),
    ]

    for sid, img, size in sprites:
        verify_sprite(img, sid, size)
        img.save(os.path.join(out_dir, f"{sid}.png"))

if __name__ == "__main__":
    main()