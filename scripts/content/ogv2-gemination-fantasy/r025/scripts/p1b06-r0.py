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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
TRANSPARENT = (0, 0, 0, 0)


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
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_flooded_cask_remnant():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    moss = PAL["moss"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    asph = PAL["asphalt"]

    # 1. Opaque ground contact shadow and waterlogged seep puddles
    fill_ellipse(img, 15.5, 27.6, 12.2, 2.7, asph[1])
    fill_ellipse(img, 15.5, 27.4, 10.2, 2.0, asph[0])
    fill_ellipse(img, 25.5, 26.5, 4.0, 1.8, asph[1])
    fill_ellipse(img, 25.0, 26.5, 2.8, 1.2, asph[0])
    # Tiny dark water seep on ground
    hline(img, 5, 9, 29, glass[0])
    hline(img, 6, 8, 28, glass[1])
    px(img, 7, 28, glass[3])
    hline(img, 22, 26, 29, glass[0])
    px(img, 24, 28, glass[2])

    # 2. Back arc of the loose tilted iron hoop (peeking out around left and right gaps)
    for x in range(2, 30):
        t = (x - 15.5) / 13.5
        yc = 20.5 + 0.22 * (x - 15.5) - 3.2 * math.sqrt(max(0.0, 1.0 - t * t))
        y0 = int(round(yc))
        px(img, x, y0 - 1, steel[0])
        px(img, x, y0, steel[2] if x < 16 else steel[1])
        px(img, x, y0 + 1, steel[0])

    # 3. Tallest three back staves splaying outward like a broken fan
    # Left splayed stave (leans top-left)
    for y in range(3, 16):
        xl = int(round(2.8 + (y - 3) * 0.28))
        xr = xl + 4
        if y == 3:
            px(img, xl + 1, y, wood[0])
            px(img, xl + 2, y, wood[0])
        elif y == 4:
            px(img, xl, y, wood[0])
            px(img, xl + 1, y, wood[6])
            px(img, xl + 2, y, wood[5])
            px(img, xl + 3, y, wood[0])
        else:
            px(img, xl, y, wood[0] if y < 12 else dwood[0])
            px(img, xr, y, dwood[0])
            # Lit outer-left bevel + concave inner face
            outer_col = wood[5] if y < 8 else (wood[4] if y < 12 else wood[3])
            inner_a = wood[3] if y < 8 else (wood[2] if y < 11 else dwood[3])
            inner_b = wood[2] if y < 9 else (dwood[2] if y < 13 else dwood[1])
            if y == 5:
                inner_b = wood[5]  # splinter notch top bevel
            px(img, xl + 1, y, outer_col)
            px(img, xl + 2, y, inner_a)
            px(img, xl + 3, y, inner_b)
            if y in (12, 13):
                px(img, xl + 2, y, moss[1])

    # Center tallest fan stave (reaches y=1, flares slightly wider toward top)
    for y in range(1, 15):
        xl = 12 if y <= 8 else 13
        xr = 18
        if y == 1:
            hline(img, 14, 16, y, wood[0])
        elif y == 2:
            px(img, 12, y, wood[0])
            px(img, 13, y, wood[0])
            px(img, 14, y, wood[6])
            px(img, 15, y, wood[5])
            px(img, 16, y, wood[5])
            px(img, 17, y, wood[0])
        elif y == 3:
            px(img, 12, y, wood[0])
            px(img, 13, y, wood[5])
            px(img, 14, y, wood[4])
            px(img, 15, y, wood[1])  # splinter split
            px(img, 16, y, wood[3])
            px(img, 17, y, wood[4])
            px(img, 18, y, wood[0])
        else:
            px(img, xl, y, wood[0] if y < 11 else dwood[0])
            px(img, xr, y, dwood[0])
            for x in range(xl + 1, xr):
                if y < 7:
                    c = wood[4] if x <= 14 else wood[3]
                elif y < 10:
                    c = wood[3] if x <= 14 else wood[2]
                elif y < 12:
                    c = dwood[3] if x <= 15 else dwood[2]
                else:
                    c = moss[1] if x in (14, 16) else dwood[1]
                if x == 15 and 4 <= y <= 7:
                    c = wood[1]  # vertical woodgrain crack
                px(img, x, y, c)

    # Right splayed stave (leans top-right)
    for y in range(3, 16):
        xl = int(round(23.4 - (y - 3) * 0.28))
        xr = xl + 4
        if y == 3:
            px(img, xr - 2, y, wood[0])
            px(img, xr - 1, y, wood[0])
        elif y == 4:
            px(img, xl + 1, y, wood[0])
            px(img, xr - 2, y, wood[5])
            px(img, xr - 1, y, wood[4])
            px(img, xr, y, dwood[0])
        else:
            px(img, xl, y, wood[0] if y < 11 else dwood[0])
            px(img, xr, y, dwood[0])
            c1 = wood[4] if y == 5 else (wood[3] if y < 9 else (dwood[3] if y < 12 else dwood[2]))
            c2 = wood[2] if y < 8 else (dwood[3] if y < 11 else dwood[1])
            c3 = wood[2] if y < 7 else (dwood[2] if y < 11 else dwood[1])
            px(img, xl + 1, y, c1)
            px(img, xl + 2, y, c2)
            px(img, xl + 3, y, c3)
            if y in (12, 13):
                px(img, xl + 2, y, moss[0])

    # 4. Shorter broken back-gap & shoulder stave stubs connecting the lower half-cask
    # Left-back gap stub (x=9..12, y=11..15)
    hline(img, 9, 12, 11, wood[0])
    hline(img, 9, 12, 12, wood[4])
    rect(img, 9, 13, 12, 15, dwood[2])
    px(img, 10, 14, moss[1])
    # Right-back gap stub (x=19..21, y=11..15)
    hline(img, 19, 21, 11, dwood[0])
    hline(img, 19, 21, 12, wood[3])
    rect(img, 19, 13, 21, 15, dwood[1])
    # Left & right broken shoulder staves stepping down toward front
    rect(img, 5, 11, 7, 17, wood[3])
    px(img, 5, 10, wood[0])
    px(img, 6, 10, wood[0])
    px(img, 5, 11, wood[0])
    px(img, 6, 11, wood[5])
    px(img, 7, 11, wood[0])
    vline(img, 5, 12, 17, wood[0])

    rect(img, 24, 12, 26, 18, dwood[2])
    px(img, 25, 11, dwood[0])
    px(img, 26, 11, dwood[0])
    px(img, 24, 12, dwood[0])
    px(img, 25, 12, wood[4])
    px(img, 26, 12, dwood[0])
    vline(img, 26, 12, 18, dwood[0])

    # 5. Flooded 3/4 oval water interior inside the half-cask
    fill_ellipse(img, 15.5, 17.2, 9.2, 3.8, dwood[0])
    fill_ellipse(img, 15.5, 17.6, 8.8, 3.4, glass[0])
    fill_ellipse(img, 15.8, 17.8, 8.0, 2.9, glass[1])
    fill_ellipse(img, 15.6, 17.8, 6.8, 2.4, glass[2])
    # Ripple ring & top-left water reflections
    for y in range(15, 21):
        for x in range(8, 24):
            dx = (x - 15.3) / 5.4
            dy = (y - 17.7) / 1.8
            d = math.sqrt(dx * dx + dy * dy)
            if 0.72 <= d <= 1.05:
                px(img, x, y, glass[4] if (x + y) % 2 == 0 else glass[3])
            elif d < 0.45:
                px(img, x, y, glass[3])
    hline(img, 11, 14, 16, glass[5])
    px(img, 12, 16, glass[6])
    px(img, 13, 16, glass[6])
    px(img, 16, 18, glass[5])
    px(img, 17, 18, glass[4])

    # 6. Exterior front & side staves of the bottom half of the cask
    # Jagged front broken rim heights per x across [5..26]
    rim_top = {
        5: 15, 6: 16, 7: 17,
        8: 19, 9: 18, 10: 19, 11: 19,
        12: 20, 13: 20, 14: 19, 15: 20,
        16: 19, 17: 18, 18: 19, 19: 19,
        20: 20, 21: 19, 22: 19, 23: 18,
        24: 17, 25: 16, 26: 16,
    }
    for y in range(15, 29):
        if y <= 21:
            xl, xr = 5, 26
        elif y <= 24:
            xl, xr = 6, 25
        elif y <= 26:
            xl, xr = 7, 24
        elif y == 27:
            xl, xr = 9, 22
        else:
            xl, xr = 12, 19

        for x in range(xl, xr + 1):
            yt = rim_top.get(x, 19)
            if y < yt:
                continue
            # Bottom & outer side outlines
            if x == xl or x == xr or y == 28 or (y == 27 and x in (9, 10, 11, 20, 21, 22)) or (
                y == 26 and x in (7, 8, 23, 24)
            ) or (y == 24 and x in (6, 25)) or (y == 21 and x in (5, 26)):
                px(img, x, y, wood[0] if x < 14 else dwood[0])
                continue
            # Snapped stave top end-grain thickness catching top-left light
            if y == yt:
                end_col = wood[6] if x < 11 else (wood[5] if x < 19 else wood[4])
                px(img, x, y, end_col)
                continue

            # Stave seams curving slightly inward toward bottom
            seam_xs = {8, 12, 16, 20, 23} if y <= 23 else {9, 12, 16, 19, 22}
            if x in seam_xs:
                px(img, x, y, dwood[0] if x >= 16 else wood[0])
                continue

            # Cylindrical top-left wood shading + waterlogged moss/darkwood base
            wet = y >= 25
            if x < 10:
                c = (moss[2] if x == 7 else dwood[3]) if wet else (wood[5] if y <= yt + 2 else wood[4])
            elif x < 15:
                c = (moss[1] if (x + y) % 2 == 0 else dwood[2]) if wet else (wood[4] if y <= yt + 2 else wood[3])
            elif x < 20:
                c = (moss[0] if x == 18 else dwood[2]) if wet else (wood[3] if y <= yt + 2 else wood[2])
            else:
                c = dwood[1] if wet else (dwood[3] if y <= yt + 1 else dwood[2])
            px(img, x, y, c)

    # 7. Front arc of the loose iron hoop (tilted, wider than lower cask with clear side gaps)
    for x in range(2, 30):
        t = (x - 15.5) / 13.5
        yc = 20.5 + 0.22 * (x - 15.5) + 3.5 * math.sqrt(max(0.0, 1.0 - t * t))
        y0 = int(round(yc)) - 1
        top_band = steel[5] if x < 11 else (steel[4] if x < 21 else steel[3])
        bot_band = steel[3] if x < 11 else (steel[2] if x < 21 else steel[1])
        px(img, x, y0, steel[0])
        px(img, x, y0 + 1, top_band)
        px(img, x, y0 + 2, bot_band)
        px(img, x, y0 + 3, steel[0])

    # Clean end turns of loose hoop at x=2 and x=29 + iron rivets
    vline(img, 2, 17, 20, steel[0])
    px(img, 3, 18, steel[5])
    px(img, 3, 19, steel[3])
    vline(img, 29, 22, 25, steel[0])
    px(img, 28, 23, steel[3])
    px(img, 28, 24, steel[1])
    # Rivets on front hoop
    px(img, 10, 23, steel[6])
    px(img, 11, 23, steel[1])
    px(img, 21, 25, steel[5])
    px(img, 22, 25, steel[0])

    return img


def draw_cave_washing_bell():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    dwood = PAL["darkwood"]
    midori = PAL["midori"]
    white = PAL["white"]
    cream = PAL["cream"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under resting flared lip, lifted waist, and crown loop
    fill_ellipse(img, 23.5, 27.6, 5.8, 2.0, asph[1])
    fill_ellipse(img, 23.5, 27.5, 4.5, 1.3, asph[0])
    fill_ellipse(img, 14.0, 24.5, 6.2, 1.8, asph[1])
    fill_ellipse(img, 14.5, 24.4, 4.5, 1.1, asph[0])
    fill_ellipse(img, 6.5, 21.0, 3.8, 1.5, asph[1])
    fill_ellipse(img, 6.5, 20.8, 2.5, 0.9, asph[0])
    # Small white limestone splash beads on floor below drips
    px(img, 11, 24, white[3])
    px(img, 14, 25, white[2])

    # 2. Crown loop on left (x=2..9, y=10..20) with open loop hole
    for y in range(10, 21):
        for x in range(2, 10):
            dx = (x - 6.0) / 3.8
            dy = (y - 15.0) / 5.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if 4 <= x <= 6 and 13 <= y <= 17:
                    continue
                if d >= 0.68 or x == 2 or y in (10, 20):
                    px(img, x, y, straw[0] if y < 16 else cha[0])
                elif y <= 15:
                    px(img, x, y, yellow[3] if x <= 5 else straw[3])
                elif y <= 17:
                    px(img, x, y, yellow[2] if x <= 5 else straw[2])
                else:
                    px(img, x, y, straw[1])
    # Inner outline around crown loop hole
    hline(img, 4, 6, 18, straw[0])
    vline(img, 3, 14, 17, straw[2])
    vline(img, 7, 14, 17, straw[0])

    # 3. Fallen bronze bell body flaring to its wide resting lip (x=8..23)
    y_top_map = {
        8: 11, 9: 10, 10: 9, 11: 9, 12: 9, 13: 9, 14: 9,
        15: 9, 16: 9, 17: 8, 18: 8, 19: 7, 20: 6, 21: 5, 22: 5, 23: 5,
    }
    y_bot_map = {
        8: 19, 9: 20, 10: 21, 11: 21, 12: 22, 13: 22, 14: 22,
        15: 23, 16: 23, 17: 24, 18: 24, 19: 25, 20: 26, 21: 27, 22: 27, 23: 27,
    }

    for x in range(8, 24):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            u = (y - yt) / span
            if y == yt or (x == 8 and y in (11, 19)):
                px(img, x, y, straw[0])
            elif y == yb:
                px(img, x, y, cha[0])
            else:
                if u < 0.20:
                    c = straw[4] if x < 18 else yellow[4]
                elif u < 0.34:
                    c = yellow[4] if x >= 19 else yellow[3]
                elif u < 0.54:
                    c = yellow[2] if (x + y) % 3 != 0 else straw[3]
                elif u < 0.74:
                    c = midori[2] if (16 <= x <= 19 and 0.60 <= u <= 0.70) else straw[2]
                elif u < 0.88:
                    c = straw[1]
                else:
                    c = cha[2]
                px(img, x, y, c)

        # Curved decorative bronze molding bands on waist & sound bow
        curve_shift = 1 if x == 17 else 0
        if x in (16, 17):
            for y in range(yt + 1, yb):
                mid_dist = abs(y - (yt + yb) / 2.0)
                if (x == 16 and mid_dist > 4.2) or (x == 17 and mid_dist <= 4.2):
                    u = (y - yt) / span
                    px(img, x, y, yellow[4] if u < 0.45 else (yellow[2] if u < 0.75 else straw[1]))
                    if x + 1 <= 22:
                        px(img, x + 1, y + curve_shift * 0, straw[1] if u < 0.6 else straw[0])

    # Second sound-bow decorative ridge parallel to the flared lip
    for y in range(7, 26):
        dy = (y - 16.0) / 10.5
        xb = int(round(20.6 - 1.6 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        u = (y - 6.0) / 20.0
        px(img, xb, y, yellow[5] if u < 0.30 else (yellow[3] if u < 0.65 else straw[2]))
        px(img, xb + 1, y, straw[1] if u < 0.65 else cha[1])

    # 4. Flared lip 3/4 mouth ellipse, dark hollow cavity, and bronze clapper
    cx_m, cy_m = 24.5, 16.2
    rx_m, ry_m = 4.6, 11.2
    for y in range(4, 29):
        for x in range(20, 30):
            dx = (x - cx_m) / rx_m
            dy = (y - cy_m) / ry_m
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.02:
                if d >= 0.86:
                    # Outer outline of flared lip
                    px(img, x, y, straw[0] if (y < 18 and x < 27) else cha[0])
                elif d >= 0.66:
                    # Thick sculpted flared bronze lip bezel
                    if y < 13 and x <= 26:
                        px(img, x, y, yellow[5] if d < 0.78 else yellow[4])
                    elif y < 20 and x <= 24:
                        px(img, x, y, yellow[4] if y < 16 else yellow[3])
                    elif y < 17:
                        px(img, x, y, straw[3])
                    elif y < 24:
                        px(img, x, y, yellow[2] if x <= 24 else straw[2])
                    else:
                        px(img, x, y, straw[1])
                else:
                    # Hollow dark bell cavity with warm bronze floor bounce
                    idx = (x - 25.2) / 2.8
                    idy = (y - 16.4) / 8.0
                    if idx * idx + idy * idy <= 1.05:
                        if y < 16:
                            px(img, x, y, dwood[0] if x <= 26 else cha[0])
                        elif y < 21:
                            px(img, x, y, cha[0] if x <= 25 else cha[1])
                        else:
                            px(img, x, y, straw[0] if y >= 23 else cha[1])

    # Clapper rod and round bronze clapper ball resting on lower inner lip
    px(img, 23, 16, PAL["steel"][1])
    px(img, 24, 17, PAL["steel"][2])
    px(img, 24, 18, PAL["steel"][3])
    px(img, 25, 19, PAL["steel"][1])
    for y in range(19, 24):
        for x in range(24, 28):
            dx = (x - 25.5) / 1.8
            dy = (y - 21.0) / 2.1
            if dx * dx + dy * dy <= 1.0:
                if x == 25 and y == 20:
                    px(img, x, y, yellow[5])
                elif y <= 20:
                    px(img, x, y, yellow[3])
                elif y == 21:
                    px(img, x, y, yellow[2] if x <= 25 else straw[2])
                else:
                    px(img, x, y, straw[1] if x <= 25 else cha[0])
    px(img, 27, 22, yellow[2])

    # 5. Thick white limestone drips covering half the crown loop and one shoulder
    # Drip column envelopes: x -> (y_top_limestone, y_bottom_drip)
    drip_cols = {
        3: (10, 14),
        4: (9, 13),
        5: (8, 14),  # small calcite bead hanging into top of crown loop hole
        6: (8, 13),
        7: (8, 14),
        8: (8, 17),  # drip lobe 1 at crown-shoulder joint
        9: (8, 16),
        10: (7, 19),  # thick long drip lobe 2
        11: (7, 20),
        12: (7, 19),
        13: (7, 16),  # cleft between lobes 2 and 3
        14: (7, 18),  # drip lobe 3
        15: (7, 17),
        16: (8, 15),  # drip lobe 4 on shoulder edge
        17: (9, 14),
    }

    cleft_xs = {9, 13, 16}
    for x, (lyt, lyb) in drip_cols.items():
        # 1px dark cast shadow on bronze right below the hanging drip tip
        if x >= 8 and lyb + 1 <= y_bot_map.get(x, 20) - 1:
            px(img, x, lyb + 1, straw[0] if x >= 12 else cha[1])

        for y in range(lyt, lyb + 1):
            # Keep lower half of crown loop hole (x=4..6, y=15..17) open!
            if y == lyt:
                px(img, x, y, white[0])
            elif (x == 3 and y in (10, 14)) or (x == 17 and y in (9, 14)):
                px(img, x, y, white[1])
            elif y == lyb:
                # Bottom edge of rounded drip tip
                px(img, x, y, cream[1] if x in cleft_xs else white[1])
            elif y == lyb - 1:
                # Wet white bead highlight near tip of each hanging stalactite lobe
                px(img, x, y, white[3] if x in cleft_xs else white[6])
            elif y <= lyt + 2:
                # Rounded top-left lit limestone flowstone cap
                px(img, x, y, white[6] if (x not in cleft_xs and y == lyt + 1) else white[5])
            else:
                if x in cleft_xs and y >= lyt + 3:
                    px(img, x, y, cream[3] if y >= lyb - 2 else white[2])
                else:
                    px(img, x, y, white[4] if (x + y) % 3 != 0 else cream[5])

    return img


def draw_oil_can(img, x0):
    kaw = PAL["kawara"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    red = PAL["red"]

    # Can dimensions: width 13 (x0..x0+12), top square plane y=8..13, front face y=14..23
    # 1. Top square plane (y=8..13)
    rect(img, x0, 8, x0 + 12, 13, kaw[0])
    # Raised crimped metallic rim
    hline(img, x0 + 1, x0 + 11, 9, kaw[7])
    px(img, x0 + 11, 9, kaw[5])
    vline(img, x0 + 1, 9, 13, steel[6])
    vline(img, x0 + 11, 9, 13, kaw[3])
    hline(img, x0 + 1, x0 + 11, 13, kaw[6])
    px(img, x0 + 1, 13, steel[6])
    px(img, x0 + 11, 13, kaw[4])

    # Recessed flat tin top with subtle stamped X crease
    for y in range(10, 13):
        for x in range(x0 + 2, x0 + 11):
            base = kaw[5] if (x - x0 + y) < 15 else kaw[4]
            if (x - (x0 + 2)) // 3 == (y - 10):
                base = kaw[6]
            elif (x0 + 10 - x) // 3 == (y - 10):
                base = kaw[3]
            px(img, x, y, base)

    # Raised brass screw-cap spout on front-left of top plane
    rect(img, x0 + 2, 10, x0 + 4, 12, yellow[1])
    px(img, x0 + 2, 10, yellow[5])
    px(img, x0 + 3, 10, yellow[4])
    px(img, x0 + 2, 11, yellow[4])
    px(img, x0 + 3, 11, yellow[3])
    px(img, x0 + 4, 12, yellow[0])

    # 2. Front vertical square face (y=14..23)
    rect(img, x0, 14, x0 + 12, 23, kaw[0])
    vline(img, x0 + 1, 14, 22, kaw[6])
    px(img, x0 + 1, 21, kaw[5])
    px(img, x0 + 1, 22, kaw[5])
    vline(img, x0 + 11, 14, 22, kaw[2])
    px(img, x0 + 11, 21, kaw[1])
    px(img, x0 + 11, 22, kaw[1])

    for y in range(14, 23):
        for x in range(x0 + 2, x0 + 11):
            if y in (14, 22):
                c = kaw[4] if x < x0 + 7 else kaw[3]
            elif y in (15, 21):
                # Stamped horizontal stiffening ribs
                c = kaw[5] if x < x0 + 8 else kaw[4]
            elif y == 16 or y == 20:
                # Warm amber-orange lamp-oil painted band edges
                c = orange[3] if x < x0 + 7 else orange[2]
            else:
                # Center of lamp-oil label band (y=17..19)
                c = orange[4] if x < x0 + 6 else (orange[3] if x < x0 + 9 else orange[1])
            px(img, x, y, c)

    # Small bright lamp-flame emblem in center of label band
    px(img, x0 + 6, 17, cream[6])
    px(img, x0 + 6, 18, yellow[4])
    px(img, x0 + 5, 18, yellow[3])
    px(img, x0 + 7, 18, red[3])
    px(img, x0 + 6, 19, red[3])

    # Subtle oil drip below left can's spout / scuff on right can
    if x0 < 15:
        px(img, x0 + 3, 14, kaw[1])
        px(img, x0 + 3, 15, kaw[2])
    else:
        px(img, x0 + 8, 21, steel[6])

    # 3. High loop handle rising well above top plane (y=2..11, x=x0+3..x0+9)
    # Left handle post (2px wide: dark outline + bright metallic bar)
    vline(img, x0 + 3, 3, 10, steel[0])
    vline(img, x0 + 4, 3, 10, steel[5])
    px(img, x0 + 4, 3, steel[6])
    px(img, x0 + 4, 4, steel[6])
    px(img, x0 + 3, 11, kaw[1])
    px(img, x0 + 4, 11, steel[3])

    # Right handle post (2px wide: shaded metal bar + dark outline)
    vline(img, x0 + 8, 3, 10, steel[3])
    px(img, x0 + 8, 9, steel[2])
    px(img, x0 + 8, 10, steel[2])
    vline(img, x0 + 9, 3, 10, steel[0])
    px(img, x0 + 8, 11, steel[2])
    px(img, x0 + 9, 11, kaw[1])

    # Top arch of high loop handle
    hline(img, x0 + 4, x0 + 8, 2, steel[0])
    hline(img, x0 + 4, x0 + 8, 3, steel[6])
    px(img, x0 + 7, 3, steel[5])
    px(img, x0 + 8, 3, steel[4])
    hline(img, x0 + 5, x0 + 7, 4, steel[1])
    # Ensure interior opening above can (x0+5..x0+7, y=5..7) stays pure transparent
    for y in range(5, 8):
        for x in range(x0 + 5, x0 + 8):
            px(img, x, y, TRANSPARENT)


def draw_lamp_oil_sledge():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]

    # 1. Opaque ground contact shadow under runners & upturned nose
    rect(img, 3, 28, 38, 29, asph[0])
    hline(img, 2, 39, 27, asph[1])
    hline(img, 5, 36, 30, asph[1])
    hline(img, 38, 41, 28, asph[1])
    hline(img, 39, 43, 27, asph[1])
    hline(img, 3, 35, 18, asph[0])
    hline(img, 35, 39, 17, asph[1])

    # 2. Back broad wooden runner (x=2..34, y=13..17) + broad upturned ski tip (x=34..44, y=7..16)
    hline(img, 2, 34, 13, wood[0])
    hline(img, 3, 34, 14, cedar[4])
    hline(img, 3, 34, 15, cedar[3])
    hline(img, 2, 34, 16, wood[2])
    hline(img, 2, 34, 17, wood[0])
    vline(img, 2, 13, 17, wood[0])

    back_upturn = {
        34: 13, 35: 12, 36: 12, 37: 11, 38: 10,
        39: 9, 40: 8, 41: 7, 42: 7, 43: 7,
    }
    for x, yt in back_upturn.items():
        # 4px broad ski top surface + 2px runner edge thickness
        px(img, x, yt, wood[0])
        px(img, x, yt + 1, cedar[5] if x >= 37 else cedar[4])
        px(img, x, yt + 2, cedar[4])
        px(img, x, yt + 3, fwood[3] if x >= 38 else cedar[3])
        px(img, x, yt + 4, wood[2])
        px(img, x, yt + 5, steel[1] if x >= 37 else wood[0])
    # Iron-shod tip cap on back upturned runner (x=44)
    vline(img, 44, 7, 11, steel[0])
    vline(img, 43, 7, 10, steel[3])
    px(img, 43, 7, steel[0])

    # 3. Wooden nose spreader crossbar connecting back upturned runner to front upturned runner
    rect(img, 41, 10, 44, 17, wood[0])
    vline(img, 42, 10, 16, cedar[5])
    vline(img, 43, 10, 16, wood[3])

    # 4. Low wooden sledge cargo deck (transverse planks x=4..37, y=14..24)
    for y in range(14, 25):
        for x in range(4, 38):
            if x in (4, 37) or y == 14:
                px(img, x, y, wood[0])
            elif y <= 22:
                if (x - 4) % 4 == 0:
                    px(img, x, y, wood[1])  # plank seam
                else:
                    c = cedar[4] if (x + y) % 5 != 0 else fwood[4]
                    if 7 <= x <= 33 and 15 <= y <= 22:
                        c = wood[3]  # subtle occlusion around can bases
                    px(img, x, y, c)
            elif y == 23:
                px(img, x, y, wood[0] if (x - 4) % 4 == 0 else wood[3])
            else:
                px(img, x, y, wood[0] if (x - 4) % 4 == 0 else wood[1])

    # Low wooden retaining end-cleats on tail (x=4..6) and fore-deck (x=35..36)
    rect(img, 4, 13, 6, 23, wood[0])
    vline(img, 5, 14, 22, cedar[5])
    px(img, 5, 22, wood[3])
    rect(img, 35, 13, 37, 23, wood[0])
    vline(img, 36, 14, 22, cedar[4])
    px(img, 36, 22, wood[2])

    # 5. Two square oil cans with high loop handles standing side by side on the sledge
    draw_oil_can(img, 7)
    draw_oil_can(img, 21)

    # 6. Low runner riser blocks & front broad upturned runner (x=2..46, y=15..28)
    # Recessed low gap under deck between sturdy runner blocks
    hline(img, 6, 35, 24, dwood[0])
    for bx in (7, 27):
        rect(img, bx, 24, bx + 4, 25, wood[0])
        hline(img, bx + 1, bx + 3, 24, wood[3])

    # Horizontal front broad runner plank (3px visible broad shelf + 2px thickness)
    vline(img, 2, 24, 28, wood[0])
    px(img, 3, 24, wood[0])
    hline(img, 3, 35, 25, cedar[5])
    hline(img, 3, 35, 26, cedar[4])
    for gx in (8, 15, 23, 31):
        px(img, gx, 26, fwood[3])
    hline(img, 3, 35, 27, wood[2])
    hline(img, 3, 35, 28, steel[1])
    px(img, 2, 28, wood[0])

    # Broad upturned front ski runner sweeping upward (x=35..45, 4-5px wide curved plank top)
    front_upturn = {
        35: (24, 26, 28),
        36: (23, 26, 28),
        37: (22, 25, 27),
        38: (21, 24, 26),
        39: (20, 23, 25),
        40: (19, 22, 24),
        41: (18, 21, 23),
        42: (17, 20, 22),
        43: (16, 19, 21),
        44: (15, 18, 20),
    }
    for x, (yt, ym, yb) in front_upturn.items():
        px(img, x, yt, wood[0])
        for y in range(yt + 1, ym + 1):
            if y == yt + 1:
                px(img, x, y, cedar[6] if x >= 39 else cedar[5])
            elif y == ym:
                px(img, x, y, fwood[3])
            else:
                px(img, x, y, cedar[5] if x >= 40 else cedar[4])
        px(img, x, ym + 1, wood[2])
        px(img, x, yb, steel[1] if x < 43 else steel[0])
        if yb + 1 <= 28 and x <= 37:
            px(img, x, yb + 1, wood[0])

    # Iron-shod squared nose of front broad runner + small iron pull ring
    vline(img, 44, 15, 18, steel[4])
    px(img, 44, 15, steel[0])
    vline(img, 45, 15, 19, steel[0])
    px(img, 46, 16, steel[4])
    px(img, 46, 17, steel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-flooded-cask-remnant", (32, 32), draw_flooded_cask_remnant()),
        ("fa-cave-washing-bell", (32, 32), draw_cave_washing_bell()),
        ("fa-lamp-oil-sledge", (48, 32), draw_lamp_oil_sledge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()