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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def mask_ellipse(mask, cx, cy, rx, ry):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True


def outline_and_fill_mask(img, mask, outline_col, shade_fn):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px(img, x, y, outline_col)
            else:
                px(img, x, y, shade_fn(x, y))


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_mole_pick_cart_statue():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pavement = PAL["pavement"]
    stone = PAL["stone"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]
    asphalt = PAL["asphalt"]
    steel = PAL["steel"]
    concrete = PAL["concrete"]

    # 1. Ground contact shadow beneath rectangular plinth
    hline(img, 4, 45, 30, ink[0])
    hline(img, 3, 45, 29, pavement[0])
    vline(img, 45, 21, 29, ink[0])
    px(img, 46, 29, ink[0])

    # 2. Rectangular carved stone plinth (3/4 top-down: top plane y=18..23, front face y=24..29)
    hline(img, 4, 43, 18, stone[0])
    hline(img, 4, 43, 29, stone[0])
    vline(img, 3, 19, 28, stone[0])
    vline(img, 44, 19, 28, stone[0])

    # Plinth top plane
    rect(img, 4, 19, 43, 23, stone[4])
    rect(img, 4, 19, 26, 21, stone[5])
    hline(img, 4, 19, 19, stone[6])
    vline(img, 4, 19, 23, stone[5])
    # Top slab masonry joints
    for sx in (16, 31):
        vline(img, sx, 19, 23, stone[3])
    # Front bevel lip of plinth
    hline(img, 4, 33, 24, stone[6])
    hline(img, 34, 43, 24, stone[5])
    # Front face of plinth
    hline(img, 4, 37, 25, stone[3])
    hline(img, 38, 43, 25, stone[2])
    rect(img, 4, 26, 43, 27, stone[2])
    hline(img, 4, 43, 28, stone[1])
    vline(img, 43, 25, 28, stone[1])
    # Recessed decorative panels & block seams on plinth front face
    rect(img, 6, 26, 14, 27, stone[1])
    hline(img, 7, 14, 27, stone[3])
    rect(img, 18, 26, 29, 27, stone[1])
    hline(img, 19, 29, 27, stone[3])
    rect(img, 33, 26, 41, 27, stone[1])
    hline(img, 34, 40, 27, stone[2])
    vline(img, 16, 24, 28, stone[1])
    vline(img, 31, 24, 28, stone[1])
    # Subtle moss in weathered plinth crevices
    px(img, 15, 27, moss[2])
    px(img, 16, 28, moss[1])
    px(img, 17, 28, moss[2])
    px(img, 4, 28, moss[1])
    px(img, 5, 28, moss[3])
    px(img, 31, 28, moss[1])

    # Cast shadows on plinth top surface under mole, cart leg, and front wheel
    rect(img, 6, 21, 19, 22, stone[2])
    hline(img, 7, 18, 22, stone[1])
    rect(img, 24, 21, 30, 22, stone[2])
    hline(img, 25, 29, 22, stone[1])
    rect(img, 37, 21, 43, 22, stone[2])
    hline(img, 38, 42, 22, stone[1])

    # 3. Far handle & far wheel strut of stone wheelbarrow (behind mole snout/wheel)
    rect(img, 18, 11, 25, 13, ibushi[0])
    hline(img, 19, 25, 12, ibushi[4])
    # Mole's far arm gripping far handle
    rect(img, 16, 10, 21, 12, kuro[0])
    hline(img, 17, 19, 11, kuro[3])
    px(img, 20, 11, kuro[5])
    px(img, 21, 11, kuro[5])
    px(img, 20, 12, kuro[4])

    # Far axle bracket & far support leg peek
    rect(img, 28, 18, 30, 21, ibushi[0])
    vline(img, 29, 19, 20, ibushi[1])
    rect(img, 35, 13, 39, 15, ibushi[0])
    hline(img, 36, 38, 14, ibushi[2])

    # 4. Solid stone wheel completely exposed in front (x=37..44, y=12..22)
    # 3/4 back rim thickness (top-left offset disc)
    fill_ellipse(img, 39.7, 16.8, 3.2, 4.9, ibushi[0])
    fill_ellipse(img, 39.7, 16.8, 2.3, 3.9, ibushi[5])
    px(img, 38, 13, ibushi[6])
    px(img, 39, 12, ibushi[0])
    px(img, 39, 13, ibushi[6])
    px(img, 40, 13, ibushi[6])
    px(img, 38, 14, ibushi[6])
    # Solid front circular/elliptical stone wheel disc face
    wheel_mask = [[False] * w for _ in range(h)]
    mask_ellipse(wheel_mask, 41.0, 17.2, 3.2, 4.9)

    def shade_wheel(x, y):
        d = (x - 40.3) * 0.6 + (y - 15.8) * 0.5
        if d < -1.0:
            return ibushi[5]
        if d < 0.3:
            return ibushi[4]
        if d < 1.6:
            return ibushi[3]
        if d < 2.8:
            return ibushi[2]
        return ibushi[1]

    outline_and_fill_mask(img, wheel_mask, ibushi[0], shade_wheel)
    # Crisp 3/4 bevel highlight separating top cylinder rim from front wheel face
    px(img, 38, 14, ibushi[5])
    px(img, 38, 15, ibushi[5])
    px(img, 39, 13, ibushi[6])
    px(img, 40, 13, ibushi[5])
    px(img, 37, 15, ibushi[0])
    px(img, 37, 16, ibushi[0])
    px(img, 38, 16, ibushi[4])
    # Raised central solid stone axle hub on wheel face
    px(img, 40, 16, ibushi[6])
    px(img, 41, 16, ibushi[5])
    px(img, 40, 17, ibushi[4])
    px(img, 41, 17, ibushi[2])
    px(img, 41, 18, ibushi[1])

    # Near axle bracket connecting tub front to solid wheel hub
    rect(img, 34, 15, 39, 17, ibushi[0])
    hline(img, 35, 39, 16, ibushi[4])
    px(img, 38, 16, ibushi[5])
    px(img, 39, 17, ibushi[2])

    # 5. Stone wheelbarrow support leg & hopper tub (x=23..37, y=7..22)
    # Near carved stone support leg resting on plinth
    rect(img, 24, 18, 28, 22, ibushi[0])
    vline(img, 25, 19, 21, ibushi[4])
    vline(img, 26, 19, 21, ibushi[3])
    vline(img, 27, 19, 21, ibushi[2])

    # Wheelbarrow exterior hopper side/front wall
    draw.polygon([(23, 12), (37, 10), (35, 19), (24, 19)], fill=ibushi[0])
    draw.polygon([(24, 13), (36, 11), (34, 18), (25, 18)], fill=ibushi[3])
    # Top-left lit stone wall & right sloped shadow
    rect(img, 24, 13, 29, 15, ibushi[4])
    vline(img, 35, 12, 16, ibushi[2])
    vline(img, 34, 14, 18, ibushi[2])
    hline(img, 25, 34, 18, ibushi[1])
    # Recessed carved stone panel on wheelbarrow side
    rect(img, 26, 15, 32, 17, ibushi[2])
    hline(img, 26, 32, 15, ibushi[1])
    vline(img, 26, 15, 17, ibushi[1])

    # 3/4 open top plane & thick carved rim of wheelbarrow
    draw.polygon([(24, 8), (35, 8), (37, 11), (35, 13), (24, 13), (23, 11)], fill=ibushi[0])
    draw.polygon([(25, 9), (34, 9), (36, 11), (34, 12), (25, 12), (24, 11)], fill=ibushi[5])
    # Rubble & basalt ore chunks inside wheelbarrow top plane
    fill_ellipse(img, 27.5, 10.2, 2.6, 1.8, kuro[0])
    fill_ellipse(img, 31.8, 10.0, 3.0, 1.9, asphalt[0])
    rect(img, 26, 9, 34, 11, asphalt[2])
    px(img, 26, 9, kuro[4])
    px(img, 27, 9, kuro[5])
    px(img, 27, 10, kuro[3])
    px(img, 28, 10, kuro[1])
    px(img, 30, 8, asphalt[4])
    px(img, 31, 8, asphalt[5])
    px(img, 32, 9, asphalt[4])
    px(img, 33, 10, asphalt[3])
    px(img, 34, 10, kuro[2])
    # Crisp front & left carved stone rim highlights overlapping bottom of ore load
    hline(img, 24, 31, 13, ibushi[6])
    hline(img, 32, 35, 12, ibushi[5])
    px(img, 23, 10, ibushi[5])
    px(img, 23, 11, ibushi[6])
    px(img, 24, 12, ibushi[6])

    # Carved pickaxe resting atop the rubble load inside the cart
    # Pickaxe handle (diagonal stone/wood shaft)
    for step, (hx, hy) in enumerate([(25, 11), (26, 10), (27, 10), (28, 9), (29, 8), (31, 7), (32, 6)]):
        px(img, hx, hy, concrete[5] if step < 5 else concrete[6])
        px(img, hx, hy + 1, concrete[1])
        if hx == 25:
            px(img, hx - 1, hy, concrete[0])
    px(img, 32, 5, concrete[0])
    px(img, 33, 6, concrete[0])
    # Curved iron/basalt pickaxe head
    pick_pts = [
        (27, 5, steel[0]), (28, 5, steel[0]), (29, 5, steel[0]), (30, 5, steel[0]),
        (26, 6, steel[0]), (27, 6, steel[6]), (28, 6, steel[6]), (29, 6, steel[5]), (30, 6, steel[4]), (31, 6, steel[0]),
        (27, 7, steel[0]), (28, 7, steel[3]), (29, 7, steel[2]), (30, 7, steel[5]), (31, 7, steel[5]), (32, 7, steel[0]),
        (30, 8, steel[0]), (31, 8, steel[3]), (32, 8, steel[5]), (33, 8, steel[0]),
        (31, 9, steel[0]), (32, 9, steel[2]), (33, 9, steel[4]), (34, 9, steel[0]),
        (32, 10, steel[0]), (33, 10, steel[3]), (34, 10, steel[0]),
        (33, 11, steel[0]),
    ]
    for qx, qy, qcol in pick_pts:
        px(img, qx, qy, qcol)

    # 6. Stout basalt mole statue on left of plinth (x=3..22, y=4..22)
    # Build unified silhouette mask for hunched stout torso, broad digging shoulders, head & pointed snout
    mole_mask = [[False] * w for _ in range(h)]
    mask_ellipse(mole_mask, 10.5, 14.5, 5.4, 5.6)   # stout rear haunches
    mask_ellipse(mole_mask, 12.2, 10.2, 5.2, 5.6)   # broad hunched digging shoulders
    mask_ellipse(mole_mask, 15.8, 8.4, 3.8, 3.9)    # mole skull dome
    # Conical pointed snout extending right behind the handles (x=18..22, y=6..11)
    for y in range(6, 12):
        mole_mask[y][18] = True
    for y in range(7, 11):
        mole_mask[y][19] = True
        mole_mask[y][20] = True
    for y in range(8, 11):
        mole_mask[y][21] = True
    for y in range(8, 10):
        mole_mask[y][22] = True

    def shade_mole(x, y):
        # Top-left lit basalt statue planes
        val = (x - 10.0) * 0.28 + (y - 5.5) * 0.55
        if y <= 6 and 9 <= x <= 13:
            return kuro[6]
        if val < 1.5:
            return kuro[5]
        if val < 3.0:
            return kuro[4]
        if val < 4.7:
            return kuro[3]
        if val < 6.4:
            return kuro[2]
        return kuro[1]

    outline_and_fill_mask(img, mole_mask, kuro[0], shade_mole)

    # Stubby upturned basalt mole tail at rear-left
    rect(img, 3, 16, 5, 18, kuro[0])
    px(img, 4, 16, kuro[4])
    px(img, 4, 17, kuro[3])
    px(img, 5, 17, kuro[3])

    # Stout hind legs & clawed pushing feet planted on plinth
    # Rear left braced foot
    rect(img, 6, 19, 11, 22, kuro[0])
    rect(img, 7, 19, 10, 20, kuro[3])
    px(img, 7, 19, kuro[4])
    px(img, 9, 21, kuro[5])
    px(img, 10, 21, kuro[5])
    px(img, 11, 21, kuro[4])
    # Front-side stout foot
    rect(img, 12, 19, 17, 22, kuro[0])
    rect(img, 13, 19, 16, 20, kuro[2])
    px(img, 13, 19, kuro[3])
    px(img, 15, 21, kuro[5])
    px(img, 16, 21, kuro[5])

    # Sculpted mole head, squinted eye, and pointed snout details (snout behind handles)
    hline(img, 18, 21, 8, kuro[5])       # lit top bridge of pointed snout
    px(img, 21, 8, kuro[6])              # bright carved nose tip highlight
    px(img, 22, 9, kuro[5])              # pointed snout tip pixel
    px(img, 22, 8, kuro[0])
    px(img, 23, 9, kuro[0])              # sharp tip outline right behind handles
    px(img, 21, 9, kuro[4])
    hline(img, 19, 21, 10, kuro[1])      # shaded underside of snout
    hline(img, 15, 17, 6, kuro[5])       # sculpted brow ridge
    px(img, 16, 7, kuro[0])              # deeply carved squinted mole eye
    px(img, 17, 7, kuro[0])
    px(img, 16, 8, kuro[4])              # lower cheek chisel plane
    # Chiseled basalt facets & tiny moss speck on statue back
    px(img, 9, 9, kuro[5])
    px(img, 10, 9, kuro[5])
    px(img, 8, 14, kuro[3])
    px(img, 9, 14, kuro[3])
    px(img, 7, 17, moss[2])

    # 7. Near stone handle of wheelbarrow & Mole's stout clawed digging arm gripping it
    rect(img, 17, 14, 24, 17, ibushi[0])
    hline(img, 18, 24, 15, ibushi[6])
    hline(img, 18, 24, 16, ibushi[3])

    # Mole's muscular near forearm & huge clawed spade paw wrapped over near handle
    arm_pts = [
        (11, 12, kuro[4]), (12, 12, kuro[5]), (13, 12, kuro[5]), (14, 12, kuro[0]),
        (11, 13, kuro[3]), (12, 13, kuro[4]), (13, 13, kuro[4]), (14, 13, kuro[5]), (15, 13, kuro[0]),
        (11, 14, kuro[0]), (12, 14, kuro[3]), (13, 14, kuro[3]), (14, 14, kuro[4]), (15, 14, kuro[4]), (16, 14, kuro[5]), (17, 14, kuro[0]),
        (12, 15, kuro[0]), (13, 15, kuro[2]), (14, 15, kuro[3]), (15, 15, kuro[4]), (16, 15, kuro[4]), (17, 15, kuro[5]),
        (14, 16, kuro[0]), (15, 16, kuro[2]), (16, 16, kuro[3]), (17, 16, kuro[4]),
        (15, 17, kuro[0]), (16, 17, kuro[0]), (17, 17, kuro[0]),
    ]
    for ax, ay, acol in arm_pts:
        px(img, ax, ay, acol)
    # Three large basalt mole digging claws gripping the stone handle
    for cx in (18, 19, 20):
        px(img, cx, 14, kuro[0])
        px(img, cx, 15, kuro[6] if cx < 20 else kuro[5])
        px(img, cx, 16, kuro[5] if cx == 18 else kuro[4])
        px(img, cx, 17, kuro[0])
    px(img, 21, 15, ibushi[6])  # clean handle continuation past claws

    return img


def draw_buckled_map_quiver():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    pavement = PAL["pavement"]
    steel = PAL["steel"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]

    # 1. Ground contact shadow under the flat iron shoe
    fill_ellipse(img, 13.5, 28.6, 8.8, 2.2, ink[0])
    fill_ellipse(img, 13.0, 28.0, 8.5, 2.0, pavement[0])
    hline(img, 6, 20, 30, ink[0])

    # 2. Flat iron shoe at base (broad flat flanged iron foot + riveted socket collar)
    # Flat base flange (3/4 ellipse + 2px vertical iron plate edge)
    shoe_mask = [[False] * w for _ in range(h)]
    mask_ellipse(shoe_mask, 12.5, 26.2, 8.5, 2.8)
    mask_ellipse(shoe_mask, 12.5, 27.0, 8.5, 2.6)

    def shade_shoe(x, y):
        if y >= 28:
            return steel[1] if x > 12 else steel[2]
        if y == 27 and (x < 6 or x > 19):
            return steel[2] if x < 12 else steel[1]
        if x <= 9 and y <= 26:
            return steel[5]
        if x <= 13 and y <= 26:
            return steel[4]
        if x <= 17:
            return steel[3]
        return steel[2]

    outline_and_fill_mask(img, shoe_mask, steel[0], shade_shoe)
    # Specular glint on flat top-left flange of iron shoe
    px(img, 6, 25, steel[6])
    px(img, 7, 25, steel[6])
    px(img, 8, 24, steel[5])
    # Distinct front thickness bevel line on flat iron shoe
    hline(img, 6, 13, 27, steel[3])
    hline(img, 14, 19, 27, steel[2])
    hline(img, 7, 18, 28, steel[1])

    # Iron socket collar gripping bottom of wide leather tube (x=6..19, y=22..26)
    for y in range(22, 27):
        for x in range(6, 20):
            if y == 26 and (x == 6 or x == 19):
                continue
            if x in (6, 19):
                px(img, x, y, steel[0])
            elif y == 22:
                px(img, x, y, steel[0])
            else:
                if x <= 8:
                    col = steel[4]
                elif x <= 10:
                    col = steel[5]
                elif x <= 13:
                    col = steel[3]
                elif x <= 16:
                    col = steel[2]
                else:
                    col = steel[1]
                px(img, x, y, col)
    hline(img, 7, 18, 26, steel[0])
    # Iron shoe rivets
    for rx, ry in ((8, 24), (13, 24), (17, 24)):
        px(img, rx, ry, steel[6] if rx < 15 else steel[4])
        px(img, rx, ry + 1, steel[1])

    # 3. Side quiver brass D-ring on left flank (x=3..5, y=15..18)
    rect(img, 3, 15, 5, 18, yellow[0])
    px(img, 4, 15, yellow[4])
    px(img, 3, 16, yellow[5])
    px(img, 3, 17, yellow[3])
    px(img, 4, 18, yellow[2])
    img.putpixel((4, 16), (0, 0, 0, 0))  # clean 1px hole inside D-ring

    # 4. Wide leather map tube cylinder (x=6..19, y=9..22)
    cylinder_shades = {
        7: cha[4],
        8: cha[6],
        9: cha[6],
        10: cha[5],
        11: cha[5],
        12: cha[4],
        13: cha[4],
        14: cha[3],
        15: cha[3],
        16: cha[2],
        17: cha[2],
        18: cha[1],
    }
    for y in range(9, 23):
        px(img, 6, y, cha[0])
        px(img, 19, y, cha[0])
        for x in range(7, 19):
            col = cylinder_shades[x]
            if x == 9 and 11 <= y <= 15:
                col = cha[7]
            px(img, x, y, col)

    # Reinforced upper leather collar seam & vertical stitched leather seam
    hline(img, 7, 18, 13, cha[2])
    hline(img, 8, 11, 13, cha[4])
    for sy in range(14, 22):
        px(img, 16, sy, cha[4] if sy % 2 == 0 else cha[1])

    # 5. Wide buckled leather strap & gleaming brass front buckle
    rect(img, 5, 16, 20, 19, wood[0])
    for x in range(6, 20):
        if x <= 8:
            scol = wood[4]
        elif x <= 12:
            scol = wood[3]
        elif x <= 16:
            scol = wood[2]
        else:
            scol = wood[1]
        px(img, x, 17, scol)
        px(img, x, 18, wood[2] if x <= 11 else wood[1])

    # Dangling punched leather strap tongue below buckle
    rect(img, 12, 19, 15, 22, wood[0])
    rect(img, 13, 19, 14, 21, wood[3])
    px(img, 13, 21, wood[0])

    # Heavy rectangular brass buckle on front (x=10..15, y=15..20)
    rect(img, 10, 15, 15, 20, yellow[0])
    rect(img, 11, 16, 14, 19, yellow[3])
    # Buckle frame highlights
    px(img, 11, 16, yellow[5])
    px(img, 12, 16, yellow[4])
    px(img, 13, 16, yellow[4])
    px(img, 11, 17, yellow[4])
    px(img, 11, 18, yellow[4])
    px(img, 14, 18, yellow[2])
    px(img, 14, 19, yellow[2])
    # Dark leather inside buckle & brass center prong
    rect(img, 12, 17, 13, 18, wood[1])
    px(img, 12, 17, yellow[4])
    px(img, 13, 17, yellow[5])

    # 6. 3/4 Open top mouth of map tube (x=6..19, y=6..12)
    mouth_mask = [[False] * w for _ in range(h)]
    mask_ellipse(mouth_mask, 12.5, 9.0, 6.6, 3.0)
    outline_and_fill_mask(
        img,
        mouth_mask,
        cha[0],
        lambda x, y: cha[6] if x <= 11 else (cha[5] if x <= 15 else cha[4]),
    )
    # Dark hollow interior of mouth
    fill_ellipse(img, 12.5, 9.0, 5.0, 1.9, ink[0])
    px(img, 16, 9, cha[1])
    px(img, 17, 9, cha[1])
    # Small brass catch stud on left rim (for cap strap when closed)
    px(img, 5, 10, yellow[0])
    px(img, 6, 10, yellow[4])
    px(img, 6, 11, yellow[2])

    # 7. One thick parchment roll rising above the mouth (x=9..16, y=1..10)
    # Cylindrical parchment shaft
    roll_shades = {
        10: cream[5],
        11: cream[6],
        12: cream[5],
        13: cream[4],
        14: cream[3],
        15: cream[2],
    }
    for y in range(3, 11):
        px(img, 9, y, cream[0])
        px(img, 16, y, cream[0])
        for x in range(10, 16):
            px(img, x, y, roll_shades[x])
        # Subtle vertical outer paper edge seam
        px(img, 13, y, cream[2] if y >= 6 else cream[3])

    # Crimson ribbon tie & knot around protruding parchment roll
    hline(img, 9, 16, 7, red[0])
    px(img, 10, 7, red[3])
    px(img, 11, 7, red[4])
    px(img, 12, 7, red[3])
    px(img, 13, 7, red[2])
    px(img, 14, 7, red[2])
    px(img, 15, 7, red[1])
    px(img, 12, 8, red[3])
    px(img, 12, 9, red[1])

    # Rolled parchment 3/4 top plane with spiral coil detail (x=9..16, y=1..5)
    top_roll_mask = [[False] * w for _ in range(h)]
    mask_ellipse(top_roll_mask, 12.5, 3.0, 3.7, 2.1)
    outline_and_fill_mask(
        img,
        top_roll_mask,
        cream[0],
        lambda x, y: cream[6] if x <= 13 else cream[5],
    )
    # Spiral paper coil inside top plane
    px(img, 11, 3, cream[1])
    px(img, 12, 2, cream[1])
    px(img, 13, 2, cream[1])
    px(img, 14, 3, cream[0])
    px(img, 13, 4, cream[1])
    px(img, 12, 4, cream[2])
    px(img, 12, 3, cream[6])
    px(img, 13, 3, cream[0])

    # Re-draw front leather lip of tube mouth overlapping base of parchment roll for 3D containment
    hline(img, 8, 17, 11, cha[6])
    hline(img, 13, 17, 11, cha[5])
    px(img, 9, 11, cha[7])
    px(img, 10, 11, cha[7])
    hline(img, 8, 17, 12, cha[0])
    hline(img, 9, 16, 10, cha[0])

    # 8. Brass hinge & round leather cap flopped open to the right side (x=18..30, y=9..19)
    # Brass hinge on right mouth rim
    rect(img, 18, 9, 21, 11, yellow[0])
    px(img, 19, 9, yellow[5])
    px(img, 20, 9, yellow[4])
    px(img, 19, 10, yellow[4])
    px(img, 20, 10, yellow[3])

    # Flopped-open round cap exterior domed body (hanging down-right)
    cap_body_mask = [[False] * w for _ in range(h)]
    mask_ellipse(cap_body_mask, 24.8, 15.2, 4.3, 3.9)

    def shade_cap_body(x, y):
        d = (x - 23.0) * 0.4 + (y - 13.5) * 0.5
        if d < 0.8:
            return cha[4]
        if d < 1.8:
            return cha[3]
        if d < 2.8:
            return cha[2]
        return cha[1]

    outline_and_fill_mask(img, cap_body_mask, cha[0], shade_cap_body)

    # Open circular/elliptical inner mouth of the flopped cap facing up-left/viewer
    cap_rim_mask = [[False] * w for _ in range(h)]
    mask_ellipse(cap_rim_mask, 24.2, 13.2, 4.2, 3.0)
    outline_and_fill_mask(
        img,
        cap_rim_mask,
        cha[0],
        lambda x, y: cha[6] if (x + y) <= 37 else cha[5],
    )
    # Dark concave hollow interior of the open round cap
    fill_ellipse(img, 24.3, 13.3, 2.7, 1.8, ink[0])
    px(img, 25, 14, cha[1])
    px(img, 26, 14, cha[2])
    px(img, 26, 13, cha[1])

    # Little dangling leather fastener tab with brass eyelet on outer cap edge
    rect(img, 28, 14, 30, 18, cha[0])
    px(img, 29, 15, wood[3])
    px(img, 29, 16, yellow[4])
    px(img, 29, 17, wood[2])

    return img


def draw_sunken_copper_funnel():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    soil = PAL["soil"]
    stone = PAL["stone"]
    brick = PAL["brick"]
    orange = PAL["orange"]
    teal = PAL["teal"]

    # 1. Ground contact shadow under clay mound (y=14..15)
    hline(img, 4, 28, 15, ink[0])
    hline(img, 2, 29, 14, soil[0])
    px(img, 3, 15, soil[0])
    px(img, 29, 15, ink[0])

    # 2. Base clay mound (left bank + main back-right mound cradling the funnel)
    clay_mask = [[False] * w for _ in range(h)]
    mask_ellipse(clay_mask, 6.5, 11.2, 5.6, 3.6)     # left clay bank
    mask_ellipse(clay_mask, 15.0, 11.8, 9.5, 3.2)    # central clay bed
    mask_ellipse(clay_mask, 23.2, 10.2, 7.2, 4.6)    # higher back-right clay mound

    def shade_clay(x, y):
        # Top plane of clay mound (y <= 9 on right, y <= 10 on left) vs front earthy slope
        if y <= 7:
            return soil[5] if x <= 21 or (24 <= x <= 26) else soil[4]
        if y <= 9:
            return soil[4] if x <= 25 else soil[3]
        if y == 10:
            return soil[4] if x <= 6 else soil[3]
        if y == 11:
            return soil[3] if x <= 10 else soil[2]
        if y == 12:
            return soil[2] if x <= 18 else soil[1]
        return soil[1]

    outline_and_fill_mask(img, clay_mask, soil[0], shade_clay)
    # Sculpted damp clay clod highlights & crevices on back mound
    px(img, 3, 9, soil[5])
    px(img, 4, 9, soil[5])
    px(img, 20, 6, soil[5])
    px(img, 21, 6, soil[5])
    px(img, 26, 8, soil[4])
    px(img, 27, 8, soil[4])
    px(img, 25, 11, stone[1])
    px(img, 26, 11, stone[1])

    # 3. Bent narrow copper spout poking out of the clay mound at the back (x=21..29, y=1..6)
    # Recessed dark clay pocket where spout emerges
    hline(img, 21, 24, 6, soil[0])
    px(img, 20, 6, soil[1])
    px(img, 25, 6, soil[1])

    # Spout outline in darkest copper-brick ramp shade
    spout_outline = [
        (21, 4), (21, 3), (22, 2), (23, 1), (24, 1), (25, 1), (26, 1), (27, 1), (28, 1),
        (29, 2), (29, 3), (28, 4), (27, 4), (26, 4), (25, 4), (24, 5), (23, 6), (21, 5),
    ]
    for sx, sy in spout_outline:
        px(img, sx, sy, brick[0])

    # Spout metallic copper interior & sharp elbow bend
    spout_fill = [
        (22, 3, orange[4]), (23, 2, orange[5]), (24, 2, orange[5]), (25, 2, orange[4]),
        (26, 2, orange[4]), (27, 2, orange[3]),
        (22, 4, orange[3]), (23, 3, orange[3]), (24, 3, orange[2]), (25, 3, orange[2]),
        (26, 3, orange[1]), (27, 3, orange[1]),
        (22, 5, orange[2]), (23, 4, orange[2]), (23, 5, orange[1]),
        (28, 2, ink[0]),     # dark narrow spout tip opening
        (28, 3, orange[1]),
        (21, 5, teal[2]),    # subtle verdigris patina at clay exit
        (24, 5, teal[1]),
    ]
    for sx, sy, scol in spout_fill:
        px(img, sx, sy, scol)

    # 4. Huge tapered copper funnel cone (3/4 top plane visible above forward-facing mouth)
    cone_mask = [[False] * w for _ in range(h)]
    steps = 16
    for i in range(steps + 1):
        t = i / float(steps)
        # Interpolate from broad front mouth (11.5, 9.6) back-up-right to buried neck (18.5, 5.2)
        cx = 11.5 * (1.0 - t) + 18.5 * t
        cy = 9.6 * (1.0 - t) + 5.2 * t
        rx = 6.8 * (1.0 - t) + 2.6 * t
        ry = 3.9 * (1.0 - t) + 1.8 * t
        mask_ellipse(cone_mask, cx, cy, rx, ry)

    def shade_cone(x, y):
        # Metallic conical highlight band along top-left ridge
        band = (x - 9.0) * 0.32 - (y - 3.0) * 0.85
        if y <= 4 and 8 <= x <= 14:
            return orange[5] if y == 3 or x <= 11 else orange[4]
        if -1.4 <= band <= 0.8 and y <= 6:
            return orange[4]
        if y <= 5 and x <= 17:
            return orange[3]
        if x >= 17 or y >= 8:
            return orange[1]
        return orange[2]

    outline_and_fill_mask(img, cone_mask, brick[0], shade_cone)
    # Riveted copper seam & specular sheen along cone top plane
    px(img, 10, 3, orange[5])
    px(img, 11, 3, orange[5])
    px(img, 12, 3, orange[5])
    px(img, 14, 4, orange[4])
    px(img, 15, 4, orange[2])  # lap seam line
    px(img, 16, 4, orange[4])  # copper rivet glint
    px(img, 17, 5, orange[2])

    # 5. Clay ridge overlapping the middle/back waist of the funnel (half-embedded!)
    waist_clay = [
        (19, 6, soil[0]), (20, 6, soil[4]), (21, 6, soil[4]),
        (18, 7, soil[0]), (19, 7, soil[4]), (20, 7, soil[5]), (21, 7, soil[4]),
        (18, 8, soil[0]), (19, 8, soil[3]), (20, 8, soil[4]), (21, 8, soil[3]),
        (18, 9, soil[0]), (19, 9, soil[3]), (20, 9, soil[3]),
        (18, 10, soil[0]), (19, 10, soil[2]), (20, 10, soil[2]),
        (17, 6, teal[2]), (18, 6, teal[3]),  # verdigris patina along buried copper waist
    ]
    for wx, wy, wcol in waist_clay:
        px(img, wx, wy, wcol)

    # 6. Broad dark mouth of huge copper funnel facing forward (x=4..19, y=5..13)
    mouth_rim_mask = [[False] * w for _ in range(h)]
    mask_ellipse(mouth_rim_mask, 11.5, 9.6, 7.3, 4.1)

    def shade_rim(x, y):
        if y <= 6 and 7 <= x <= 12:
            return orange[5]
        if y <= 7 and x <= 14:
            return orange[4]
        if x <= 7 and y <= 10:
            return orange[4]
        if x <= 15 and y <= 11:
            return orange[3]
        return orange[2]

    outline_and_fill_mask(img, mouth_rim_mask, brick[0], shade_rim)
    # Soften upper outer boundary where flared front rim joins cone top plane so cone flows smoothly
    hline(img, 8, 14, 5, orange[2])
    hline(img, 7, 12, 6, orange[5])
    hline(img, 13, 15, 6, orange[4])

    # Broad dark hollow mouth interior (deep conical copper throat receding back-right)
    fill_ellipse(img, 11.6, 9.8, 5.5, 2.7, brick[0])
    fill_ellipse(img, 11.8, 9.6, 4.8, 2.2, ink[0])
    # Subtle warm copper inner bounce light along lower-left curved throat wall
    px(img, 7, 10, orange[0])
    px(img, 8, 11, orange[1])
    px(img, 9, 11, orange[1])
    px(img, 10, 11, orange[1])
    px(img, 11, 11, brick[1])
    px(img, 12, 11, orange[0])
    px(img, 15, 10, orange[0])

    # 7. Front clay mound clods overlapping lower rim so funnel sits half-embedded in clay
    # Left front clay overlap
    rect(img, 3, 11, 6, 13, soil[2])
    hline(img, 3, 5, 10, soil[4])
    px(img, 6, 11, soil[4])
    px(img, 7, 12, soil[3])
    px(img, 6, 12, soil[3])
    hline(img, 3, 7, 13, soil[1])
    hline(img, 3, 8, 14, soil[0])
    # Bottom-center sunken rim lapped by damp clay clods + patina flecks
    px(img, 8, 12, teal[2])
    px(img, 9, 12, orange[2])
    px(img, 14, 12, teal[1])
    hline(img, 8, 16, 13, soil[3])
    px(img, 10, 12, soil[4])
    px(img, 11, 12, soil[4])
    px(img, 12, 13, soil[2])
    px(img, 13, 13, soil[2])
    hline(img, 8, 17, 14, soil[1])
    hline(img, 9, 17, 15, ink[0])
    # Right front clay overlap burying lower-right mouth cheek
    rect(img, 16, 11, 20, 13, soil[2])
    px(img, 17, 10, soil[4])
    px(img, 18, 10, soil[3])
    px(img, 16, 11, soil[3])
    hline(img, 16, 21, 13, soil[1])
    hline(img, 17, 22, 14, soil[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-mole-pick-cart-statue", (48, 32), draw_mole_pick_cart_statue()),
        ("fa-buckled-map-quiver", (32, 32), draw_buckled_map_quiver()),
        ("fa-sunken-copper-funnel", (32, 16), draw_sunken_copper_funnel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()