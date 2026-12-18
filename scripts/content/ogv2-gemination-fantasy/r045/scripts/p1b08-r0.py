import math
import os
import pathlib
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(col) for col in cols] for ramp, cols in PALETTE.items()}
VALID_RGB = {(rgba[0], rgba[1], rgba[2]) for cols in C.values() for rgba in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def is_boundary(mask, x, y):
    if (x, y) not in mask:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at ({x}, {y})")


def draw_crescent_cradle_inkwell():
    """32x32: Silver crescent tips-up on a flat foot cupping a square violet inkwell with open black mouth."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    st = C["steel"]
    cw = C["coolwhite"]
    ink = C["ink"]
    wh = C["white"]
    cc = C["concrete"]
    rt = C["rooftile"]
    pk = C["pink"]
    ku = C["kuro"]
    sh = C["asphalt"]

    # 1. Soft opaque contact shadow under the flat silver foot
    for y in range(28, 31):
        for x in range(6, 26):
            d = ((x - 15.5) / 9.8) ** 2 + ((y - 29.1) / 1.8) ** 2
            if d <= 1.0:
                put(img, x, y, sh[0] if d < 0.55 else sh[1])

    # 2. Flat silver foot in 3/4 view (visible oval top deck + front metallic rim)
    foot_top = set()
    for y in range(24, 28):
        for x in range(7, 25):
            if ((x - 15.5) / 8.8) ** 2 + ((y - 25.6) / 1.9) ** 2 <= 1.0:
                foot_top.add((x, y))
    foot_all = {(x, y + dy) for (x, y) in foot_top for dy in (0, 1, 2) if y + dy <= 29}

    for (x, y) in sorted(foot_all):
        if is_boundary(foot_all, x, y):
            put(img, x, y, st[0])
        elif (x, y) in foot_top:
            # 3/4 top deck of flat foot
            is_front_ridge = (x, y + 1) not in foot_top
            if is_front_ridge:
                col = cw[5] if x < 12 else (st[6] if x < 16 else (st[5] if x < 20 else st[4]))
            else:
                if 12 <= x <= 19 and y <= 26:
                    col = st[2] if x >= 16 else st[3]  # subtle cast shadow under cradle belly
                else:
                    col = st[6] if x < 12 else (st[5] if x < 18 else st[4])
            put(img, x, y, col)
        else:
            # Vertical front wall of flat foot
            col = st[5] if x < 11 else (st[4] if x < 15 else (st[3] if x < 19 else (st[2] if x < 22 else st[1])))
            put(img, x, y, col)

    # Short silver saddle collar joining crescent belly to flat foot
    for y in (24, 25):
        hline(img, 12, 19, y, st[0])
        put(img, 13, y, st[5])
        put(img, 14, y, st[6])
        put(img, 15, y, st[4])
        put(img, 16, y, st[3])
        put(img, 17, y, st[2])
        put(img, 18, y, st[1])

    # 3. 3D Silver Crescent resting tips-up (top bevel plane + extruded front wall)
    cres_top = set()
    for y in range(2, 25):
        for x in range(2, 30):
            outer = ((x - 15.5) / 13.3) ** 2 + ((y - 13.5) / 11.5) ** 2
            inner = ((x - 15.5) / 9.1) ** 2 + ((y - 9.8) / 9.0) ** 2
            if outer <= 1.0 and inner > 1.0:
                cres_top.add((x, y))

    # Refine graceful inward-pointing horn tips up to y=3
    for pt in [(8, 3), (7, 4), (8, 4), (6, 5), (7, 5), (23, 3), (23, 4), (24, 4), (24, 5), (25, 5)]:
        cres_top.add(pt)

    cres_all = {(x, y + dy) for (x, y) in cres_top for dy in (0, 1, 2) if y + dy <= 25}

    for (x, y) in sorted(cres_all):
        if is_boundary(cres_all, x, y):
            put(img, x, y, st[0])
        elif (x, y) in cres_top:
            # Upward-facing 3/4 bevel of the crescent moon
            front_lip = (x, y + 1) not in cres_top
            if x < 10:
                col = cw[5] if (front_lip or y < 9) else st[6]
            elif x < 16:
                col = st[6] if front_lip else st[5]
            elif x < 22:
                col = st[5] if front_lip else st[4]
            else:
                col = st[5] if (x <= 25 and y < 11) else (st[4] if front_lip else st[3])
            put(img, x, y, col)
        else:
            # Front vertical metallic face of crescent
            if x < 8:
                col = st[5] if x <= 4 else st[4]
            elif x < 15:
                col = st[4] if x < 12 else st[3]
            elif x < 22:
                col = st[3] if x < 18 else st[2]
            else:
                col = st[2] if x < 26 else st[1]
            put(img, x, y, col)

    # Crisp metallic glints right up into the horn tips so tips read bright silver
    for gx, gy, gc in [
        (7, 4, st[6]), (7, 5, cw[5]), (6, 6, cw[5]), (5, 8, st[6]),
        (24, 4, st[5]), (24, 5, st[6]), (25, 6, st[5]),
    ]:
        put(img, gx, gy, gc)

    # 4. Square Violet Inkwell cupped inside the crescent (x=9..22, y=10..22)
    # 3/4 Top Plane of square beveled violet glass body (y=10..15, ~45% of cube height)
    hline(img, 10, 21, 10, ink[0])
    for y in range(11, 15):
        put(img, 9, y, ink[0])
        put(img, 22, y, ink[0])
        for x in range(10, 22):
            if x + y <= 23:
                col = wh[3] if (x <= 11 and y <= 12) else wh[1]
            elif x <= 17:
                col = wh[0]
            else:
                col = cc[1] if x <= 19 else ink[2]
            put(img, x, y, col)

    # Bright horizontal glass refraction ridge separating top plane from front face (y=15)
    put(img, 9, 15, ink[0])
    put(img, 22, 15, ink[0])
    for x in range(10, 22):
        col = wh[4] if x <= 12 else (wh[3] if x <= 15 else (wh[1] if x <= 18 else wh[0]))
        put(img, x, 15, col)

    # Front vertical faceted violet glass face (y=16..21) + bottom outline (y=22)
    for y in range(16, 22):
        put(img, 9, y, ink[0])
        put(img, 22, y, ink[0])
        # Thick left/right crystal side walls
        put(img, 10, y, wh[1] if y <= 18 else wh[0])
        put(img, 21, y, ink[2] if y <= 17 else ink[1])
        # Translucent amethyst ink chamber inside
        for x in range(11, 21):
            if y == 16:
                col = pk[2] if x <= 14 else (pk[1] if x <= 18 else rt[1])
            elif y == 17:
                col = pk[1] if x <= 15 else rt[1]
            elif y <= 19:
                col = rt[1] if x <= 14 else (ink[2] if x <= 17 else ink[1])
            else:
                col = ink[1] if x <= 16 else ink[0]
            put(img, x, y, col)
    hline(img, 10, 21, 22, ink[0])

    # Crisp diagonal glass reflection streak on front-left facet
    put(img, 11, 17, wh[6])
    put(img, 12, 17, wh[3])
    put(img, 11, 18, wh[3])
    put(img, 12, 18, wh[1])
    put(img, 11, 19, wh[0])

    # 5. Raised square/octagonal collar & open black mouth visible between the horns (x=12..19, y=7..12)
    hline(img, 13, 18, 7, ink[0])
    for y in range(8, 11):
        put(img, 12, y, ink[0])
        put(img, 19, y, ink[0])
    # Collar inner bevels + pitch-dark open black mouth (x=13..18, y=8..10)
    put(img, 13, 8, wh[1])
    hline(img, 14, 17, 8, ku[0])
    put(img, 18, 8, ink[1])

    put(img, 13, 9, ink[0])
    hline(img, 14, 17, 9, ku[0])
    put(img, 18, 9, ku[0])

    put(img, 13, 10, wh[3])
    hline(img, 14, 17, 10, ku[0])
    put(img, 18, 10, ink[0])

    # Bright front collar lip (y=11) & short neck base sitting on top plane (y=12)
    put(img, 12, 11, ink[0])
    hline(img, 13, 15, 11, wh[3])
    hline(img, 16, 18, 11, wh[1])
    put(img, 19, 11, ink[0])

    put(img, 12, 12, ink[1])
    hline(img, 13, 15, 12, cc[1])
    hline(img, 16, 18, 12, ink[2])
    put(img, 19, 12, ink[1])

    # 6. Front silver cradle lip & twin retaining claws cupping the lower corners of the inkwell
    for lx, cols in [(9, (st[0], st[6], st[5])), (20, (st[0], st[4], st[2]))]:
        put(img, lx, 20, cols[0])
        put(img, lx + 1, 20, cols[1])
        put(img, lx + 2, 20, cols[0])
        put(img, lx, 21, cols[0])
        put(img, lx + 1, 21, cols[1])
        put(img, lx + 2, 21, cols[2])
        put(img, lx, 22, cols[0])
        put(img, lx + 1, 22, cols[2])
        put(img, lx + 2, 22, cols[0])

    # Front silver cradle rim hugging the base of the violet inkwell
    hline(img, 11, 20, 22, st[0])
    for x in range(11, 21):
        put(img, x, 23, st[6] if x < 15 else (st[5] if x < 18 else st[3]))

    return img


def draw_seven_league_shoe_last():
    """32x16: Solid maple shoe last heel-down, exaggerated upturned toe, blunt ankle peg, gold instep band."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    mp = C["cedar"]
    ch = C["cha"]
    cr = C["cream"]
    gd = C["yellow"]
    sh = C["asphalt"]

    # 1. Ground contact shadow (heel-down on left, arched instep gap, ball contact, fading under upturned toe)
    hline(img, 2, 24, 14, sh[1])
    hline(img, 3, 10, 14, sh[0])
    hline(img, 16, 21, 14, sh[0])
    hline(img, 2, 22, 13, sh[1])
    hline(img, 10, 15, 13, sh[0])
    hline(img, 25, 27, 14, sh[1])

    # 2. Column profile (y_top, y_ridge, y_bot) for 3/4 top-down maple shoe last body (x=1..30)
    # Top plane occupies [y_top+1 .. y_ridge], front face occupies [y_ridge+1 .. y_bot-1]
    profile = {
        1: (7, 9, 11),
        2: (6, 8, 12),
        3: (5, 8, 13),
        4: (5, 8, 13),
        5: (5, 8, 13),
        6: (5, 8, 13),
        7: (5, 8, 13),
        8: (5, 8, 13),
        9: (5, 8, 13),
        10: (5, 8, 12),
        11: (6, 9, 12),
        12: (6, 9, 12),
        13: (6, 9, 12),
        14: (6, 9, 12),
        15: (7, 10, 13),
        16: (7, 10, 13),
        17: (7, 10, 13),
        18: (7, 10, 13),
        19: (7, 10, 13),
        20: (7, 10, 13),
        21: (7, 10, 13),
        22: (7, 10, 12),
        23: (6, 9, 12),
        24: (5, 8, 11),
        25: (4, 7, 11),
        26: (3, 6, 10),
        27: (2, 5, 9),
        28: (1, 4, 8),
        29: (1, 3, 6),
        30: (2, 3, 4),
    }

    for x, (yt, yr, yb) in profile.items():
        if x == 1 or x == 30:
            for y in range(yt, yb + 1):
                put(img, x, y, mp[0])
            continue

        put(img, x, yt, mp[0])
        put(img, x, yb, ch[0] if yb >= 12 else mp[0])

        # Visible 3/4 top deck of the solid maple last
        for y in range(yt + 1, yr + 1):
            if y == yr:
                col = cr[5] if (18 <= x <= 27) else mp[6]
            elif y == yt + 1 and x >= 22:
                col = mp[5]
            else:
                col = mp[6] if x < 24 else mp[5]
            put(img, x, y, col)

        # Front vertical/curved maple side face showing depth & subtle woodgrain
        span = max(1, (yb - 1) - yr)
        for y in range(yr + 1, yb):
            t = (y - (yr + 1)) / max(1, span - 1) if span > 1 else 0.7
            if t < 0.30:
                col = mp[4]
            elif t < 0.65:
                col = mp[3]
            else:
                col = mp[2] if x < 22 else mp[1]
            # Warm horizontal maple grain lines
            if y == 10 and x in (4, 5, 6, 19, 20, 21):
                col = mp[3] if col == mp[4] else mp[2]
            if y == 11 and x in (6, 7, 8, 18, 19):
                col = mp[1]
            put(img, x, y, col)

    # Clean curled-up toe tip highlight inside the tip outline
    put(img, 29, 2, mp[6])
    put(img, 29, 3, mp[5])
    put(img, 29, 4, mp[3])
    put(img, 29, 5, mp[1])
    put(img, 28, 2, cr[5])
    put(img, 27, 3, cr[5])

    # 3. Blunt Maple Ankle Peg rising out of the heel block (x=3..9, y=1..6) in 3/4 top-down view
    # Flat sawn oval top face of peg (y=1..3)
    hline(img, 4, 8, 1, mp[0])
    put(img, 3, 2, mp[0])
    put(img, 4, 2, cr[5])
    put(img, 5, 2, mp[6])
    put(img, 6, 2, mp[5])  # subtle turned pith dot in center of flat peg top
    put(img, 7, 2, mp[6])
    put(img, 8, 2, mp[5])
    put(img, 9, 2, mp[0])

    put(img, 3, 3, mp[0])
    hline(img, 4, 7, 3, cr[5])
    put(img, 8, 3, mp[5])
    put(img, 9, 3, mp[0])

    # Cylindrical peg sides joining the heel shoulder (y=4..6)
    for y in (4, 5):
        put(img, 3, y, mp[0] if y == 4 else mp[2])
        put(img, 4, y, mp[5])
        put(img, 5, y, mp[4])
        put(img, 6, y, mp[4])
        put(img, 7, y, mp[3])
        put(img, 8, y, mp[2])
        put(img, 9, y, mp[0] if y == 4 else mp[1])
    # Curved base crease on heel top deck
    hline(img, 4, 5, 6, mp[3])
    hline(img, 6, 8, 6, mp[2])

    # 4. Gold Band wrapping in 3D across the instep (top plane x=12..15 -> front face x=13..16)
    # Top plane of gold band
    for x in range(12, 16):
        yt, yr, _ = profile[x]
        put(img, x, yt, gd[0])
        for y in range(yt + 1, yr + 1):
            if x == 12:
                col = gd[1]
            elif x == 15:
                col = gd[2]
            else:
                col = gd[5] if y == yr else gd[4]
            put(img, x, y, col)

    # Front face of gold band curving down into the arch
    for x in range(13, 17):
        _, yr, yb = profile[x]
        if x == 16:
            put(img, x, yr, gd[1])
        for y in range(yr + 1, yb):
            if x == 13:
                col = gd[1]
            elif x == 16:
                col = gd[1] if y >= yb - 1 else gd[2]
            else:
                col = gd[4] if y == yr + 1 else (gd[3] if y == yr + 2 else gd[2])
            put(img, x, y, col)
        put(img, x, yb, gd[0])

    # Embossed golden wing/stud gleam on the band
    put(img, 14, 9, gd[5])
    put(img, 15, 10, gd[5])

    return img


def draw_sunflower_record_player():
    """32x48: Giant yellow sunflower bending its dark center toward a copper record on a squat walnut cabinet with side crank."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dw = C["darkwood"]
    wd = C["wood"]
    cp = C["orange"]
    br = C["brick"]
    st = C["steel"]
    fl = C["foliage"]
    yl = C["yellow"]
    sh = C["asphalt"]

    # 1. Opaque contact shadow beneath the squat walnut cabinet
    hline(img, 4, 24, 46, sh[1])
    hline(img, 7, 21, 46, sh[0])
    hline(img, 2, 26, 45, sh[1])
    hline(img, 5, 23, 45, sh[0])
    put(img, 2, 44, sh[1])
    put(img, 26, 44, sh[1])

    # 2. Squat Walnut Cabinet (x=3..25, y=26..45: 23px wide x 20px tall; 9px 3/4 top deck y=26..34)
    # Top plane (y=26..34)
    hline(img, 5, 23, 26, dw[0])
    put(img, 4, 27, dw[0])
    hline(img, 5, 14, 27, wd[5])
    hline(img, 15, 23, 27, wd[4])
    put(img, 24, 27, dw[0])

    for y in range(28, 34):
        put(img, 3, y, dw[0])
        put(img, 4, y, wd[5])
        for x in range(5, 24):
            col = wd[4] if x < 19 else wd[3]
            if (x + y * 3) % 11 == 0:
                col = wd[3] if col == wd[4] else dw[3]
            put(img, x, y, col)
        put(img, 24, y, dw[3])
        put(img, 25, y, dw[0])

    # Bright front cornice ridge separating top deck from front cabinet wall (y=34)
    put(img, 3, 34, dw[0])
    hline(img, 4, 10, 34, wd[6])
    hline(img, 11, 19, 34, wd[5])
    hline(img, 20, 24, 34, wd[4])
    put(img, 25, 34, dw[0])

    # Front cabinet body (y=35..43)
    put(img, 3, 35, dw[0])
    hline(img, 4, 24, 35, dw[2])  # cornice shadow line
    put(img, 25, 35, dw[0])

    for y in range(36, 43):
        put(img, 3, y, dw[0])
        put(img, 4, y, wd[4])
        put(img, 5, y, wd[3])
        for x in range(6, 23):
            put(img, x, y, dw[3])
        put(img, 23, y, dw[2])
        put(img, 24, y, dw[1])
        put(img, 25, y, dw[0])

    # Recessed twin-bay acoustic louver speaker grille (x=6..18, y=36..42)
    hline(img, 6, 18, 36, dw[1])
    hline(img, 6, 18, 42, wd[4])
    vline(img, 6, 36, 42, dw[1])
    vline(img, 18, 36, 42, wd[3])
    for y in range(37, 42):
        slat_col = dw[1] if y % 2 == 1 else wd[3]
        hline(img, 7, 17, y, slat_col)
    vline(img, 12, 37, 41, dw[3])  # central walnut divider stile

    # Antique brass speed escutcheon plate on right front face (x=20..21, y=38..39)
    put(img, 20, 38, yl[4])
    put(img, 21, 38, yl[3])
    put(img, 20, 39, yl[2])
    put(img, 21, 39, yl[1])

    # Bottom plinth moulding (y=43) & squat bracket feet (y=44..45)
    put(img, 3, 43, dw[0])
    hline(img, 4, 12, 43, wd[4])
    hline(img, 13, 21, 43, wd[3])
    hline(img, 22, 24, 43, dw[2])
    put(img, 25, 43, dw[0])

    hline(img, 8, 20, 44, dw[0])
    # Left foot
    put(img, 3, 44, dw[0])
    put(img, 4, 44, wd[4])
    put(img, 5, 44, wd[3])
    put(img, 6, 44, dw[2])
    put(img, 7, 44, dw[0])
    hline(img, 3, 6, 45, dw[0])
    # Right foot
    put(img, 21, 44, dw[0])
    put(img, 22, 44, dw[3])
    put(img, 23, 44, dw[2])
    put(img, 24, 44, dw[1])
    put(img, 25, 44, dw[0])
    hline(img, 22, 25, 45, dw[0])

    # 3. Winding Crank at the right side of the cabinet (x=25..30, y=31..40)
    # Side bushing & lower horizontal steel throw
    vline(img, 25, 37, 40, st[1])
    hline(img, 26, 27, 37, st[0])
    hline(img, 26, 27, 38, st[5])
    hline(img, 26, 27, 39, st[2])
    hline(img, 26, 27, 40, st[0])
    put(img, 28, 38, st[0])
    put(img, 28, 39, st[0])

    # Vertical steel crank shaft rising from y=38 up to y=32
    for y in range(32, 38):
        put(img, 26, y, st[0])
        put(img, 27, y, st[6] if y <= 34 else st[5])
        put(img, 28, y, st[0])

    # Turned walnut winding knob at top of crank (x=28..30, y=31..34)
    hline(img, 27, 29, 31, dw[0])
    put(img, 28, 32, wd[5])
    put(img, 29, 32, wd[6])
    put(img, 30, 32, dw[0])
    put(img, 28, 33, dw[3])
    put(img, 29, 33, wd[3])
    put(img, 30, 33, dw[0])
    hline(img, 28, 29, 34, dw[0])

    # 4. Gleaming Copper Record on the 3/4 cabinet deck (x=8..24, y=27..33)
    # Subtle dark turntable platter rim beneath front edge of record
    hline(img, 11, 21, 33, st[0])

    rec_mask = set()
    rcx, rcy, rrx, rry = 16.0, 30.0, 8.0, 3.1
    for y in range(27, 34):
        for x in range(8, 25):
            if ((x - rcx) / rrx) ** 2 + ((y - rcy) / rry) ** 2 <= 1.0:
                rec_mask.add((x, y))

    for (x, y) in sorted(rec_mask):
        if is_boundary(rec_mask, x, y):
            put(img, x, y, cp[0])
        else:
            nx = (x - rcx) / rrx
            ny = (y - rcy) / rry
            dist = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            # Diagonal X-sheen metallic reflections + concentric groove shading
            sheen = abs(math.sin(ang - 0.65))
            if sheen < 0.22:
                col = cp[5] if nx < 0 else cp[4]
            elif sheen < 0.45:
                col = cp[3]
            else:
                col = cp[1] if 0.52 <= dist <= 0.72 else (br[4] if ny > 0 else cp[2])
            put(img, x, y, col)

    # Central record label & bright silver spindle pin
    for lx in range(15, 18):
        put(img, lx, 30, yl[2])
    put(img, 16, 29, cp[0])
    put(img, 16, 30, st[6])

    # 5. Brass gramophone horn socket on back-left corner clamping the green sunflower stem
    rect(img, 4, 25, 7, 27, yl[0])
    put(img, 5, 25, yl[4])
    put(img, 6, 25, yl[2])
    put(img, 5, 26, yl[3])
    put(img, 6, 26, yl[1])

    # 6. Arched Green Sunflower Stalk, Side Leaf & 3D Calyx Cup bending over the record
    # Side serrated sunflower leaf sprouting left off the lower stalk (x=1..5, y=18..23)
    leaf_pts = [(5, 20), (3, 18), (1, 19), (1, 21), (3, 23), (5, 22)]
    leaf_img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ImageDraw.Draw(leaf_img).polygon(leaf_pts, fill=fl[3])
    leaf_mask = {(x, y) for y in range(17, 25) for x in range(0, 7) if leaf_img.getpixel((x, y))[3] > 0}
    for (x, y) in leaf_mask:
        if is_boundary(leaf_mask, x, y):
            put(img, x, y, fl[0])
        else:
            put(img, x, y, fl[5] if y <= 19 else (fl[4] if y == 20 else fl[2]))

    # Thick gooseneck stalk curving from (5.5, 25) -> (3.3, 17) -> (4.8, 8.5) -> (10.2, 3.8) -> (14.2, 7.2)
    ctrl = [(5.6, 25.0), (3.1, 18.0), (3.8, 8.5), (9.8, 3.0), (14.5, 7.5)]
    stalk_mask = set()
    stalk_dist = {}
    samples = []
    for i in range(81):
        t = i / 80.0
        # Quartic Bezier evaluation
        mt = 1.0 - t
        bx = (
            (mt ** 4) * ctrl[0][0]
            + 4 * (mt ** 3) * t * ctrl[1][0]
            + 6 * (mt ** 2) * (t ** 2) * ctrl[2][0]
            + 4 * mt * (t ** 3) * ctrl[3][0]
            + (t ** 4) * ctrl[4][0]
        )
        by = (
            (mt ** 4) * ctrl[0][1]
            + 4 * (mt ** 3) * t * ctrl[1][1]
            + 6 * (mt ** 2) * (t ** 2) * ctrl[2][1]
            + 4 * mt * (t ** 3) * ctrl[3][1]
            + (t ** 4) * ctrl[4][1]
        )
        rad = 2.0 + 1.1 * (t ** 2)  # thickens smoothly into the calyx neck
        samples.append((bx, by, rad))

    for y in range(1, 27):
        for x in range(1, 20):
            best = 99.0
            best_light = 0.0
            for (bx, by, rad) in samples:
                d = math.hypot(x - bx, y - by) / rad
                if d < best:
                    best = d
                    best_light = ((bx - x) + (by - y)) / (rad * 1.414)
            if best <= 1.0:
                stalk_mask.add((x, y))
                stalk_dist[(x, y)] = best_light

    # Add flared 3D green calyx dome at (14.5, 7.5) behind the tilted sunflower head
    for y in range(3, 12):
        for x in range(9, 20):
            if ((x - 14.5) / 5.0) ** 2 + ((y - 7.3) / 3.4) ** 2 <= 1.0:
                stalk_mask.add((x, y))
                stalk_dist[(x, y)] = ((14.5 - x) * 0.5 + (7.3 - y) * 0.9) / 3.5

    for (x, y) in sorted(stalk_mask):
        if is_boundary(stalk_mask, x, y):
            put(img, x, y, fl[0])
        else:
            lv = stalk_dist[(x, y)]
            if lv > 0.42:
                col = fl[6] if y <= 7 else fl[5]
            elif lv > 0.05:
                col = fl[4]
            elif lv > -0.35:
                col = fl[3]
            else:
                col = fl[2] if y < 14 else fl[1]
            put(img, x, y, col)

    # 7. Giant Tilted Yellow Sunflower Head (centered around (16.5, 13.8), bending down toward copper record)
    fcx, fcy = 16.6, 13.8
    ux, uy = 0.98, -0.20   # major axis (nearly horizontal, tilted slightly)
    vx, vy = 0.20, 0.98    # foreshortened axis aiming down toward the copper record at (16, 30)

    def flower_pt(ang, ru, rv):
        ca, sa = math.cos(ang), math.sin(ang)
        eff_rv = rv * (0.88 if sa > 0 else 1.0)  # foreshorten lower petals hovering above record
        px = fcx + (ca * ru) * ux + (sa * eff_rv) * vx
        py = fcy + (ca * ru) * uy + (sa * eff_rv) * vy
        return (px, py)

    def paint_petal(ang, r_inner, r_outer_u, r_outer_v, width_rad, is_back):
        p_img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
        p_draw = ImageDraw.Draw(p_img)
        b1 = flower_pt(ang - width_rad, r_inner, r_inner * 0.78)
        b2 = flower_pt(ang + width_rad, r_inner, r_inner * 0.78)
        m1 = flower_pt(ang - width_rad * 0.82, r_outer_u * 0.70, r_outer_v * 0.70)
        m2 = flower_pt(ang + width_rad * 0.82, r_outer_u * 0.70, r_outer_v * 0.70)
        tip = flower_pt(ang, r_outer_u, r_outer_v)
        poly = [
            (round(b1[0]), round(b1[1])),
            (round(m1[0]), round(m1[1])),
            (round(tip[0]), round(tip[1])),
            (round(m2[0]), round(m2[1])),
            (round(b2[0]), round(b2[1])),
        ]
        p_draw.polygon(poly, fill=yl[3])
        pmask = {(x, y) for y in range(0, 26) for x in range(3, 31) if p_img.getpixel((x, y))[3] > 0}
        for (x, y) in pmask:
            if is_boundary(pmask, x, y):
                # Outer silhouette gets dark yellow[0]; inner overlap creases get warm shaded yellow[1]/orange[1]
                dx_c = (x - fcx) / 12.0
                dy_c = (y - fcy) / 10.0
                radial = math.hypot(dx_c, dy_c)
                put(img, x, y, yl[0] if (is_back or radial > 0.74) else cp[1])
            else:
                # Shade each petal with top-left light & warm amber base toward dark seed center
                dx = x - fcx
                dy = y - fcy
                rad_norm = math.hypot(dx / 11.5, dy / 9.5)
                top_leftness = (-dx * 0.55 - dy * 0.83) / 10.0
                if is_back:
                    col = yl[3] if top_leftness > 0.1 else (cp[3] if top_leftness > -0.3 else cp[1])
                else:
                    if rad_norm < 0.54:
                        col = cp[3] if top_leftness > -0.1 else yl[2]
                    elif top_leftness > 0.35:
                        col = yl[5]
                    elif top_leftness > -0.15:
                        col = yl[4]
                    else:
                        col = yl[3]
                put(img, x, y, col)

    # Back ring of 12 secondary peeking petals
    n_petals = 12
    for i in range(n_petals):
        a = (i + 0.5) * (2.0 * math.pi / n_petals)
        paint_petal(a, 4.2, 11.8, 9.6, 0.24, is_back=True)

    # Front ring of 12 primary lush yellow petals
    for i in range(n_petals):
        a = i * (2.0 * math.pi / n_petals)
        paint_petal(a, 4.0, 12.0, 9.8, 0.28, is_back=False)

    # Re-expose 2 small green calyx bract tips overlapping the very top-left back edge so the bend reads clearly
    for bx, by, bc in [
        (11, 5, fl[0]), (12, 5, fl[5]), (13, 5, fl[4]), (12, 6, fl[0]),
        (15, 4, fl[0]), (15, 5, fl[5]), (16, 5, fl[3]), (16, 6, fl[0]),
    ]:
        put(img, bx, by, bc)

    # 8. Recessed Dark Seed Center angled downward toward the copper record (centered at (16.7, 14.2))
    scx, scy = 16.7, 14.2
    sru, srv = 5.6, 4.0
    seed_mask = set()
    for y in range(9, 20):
        for x in range(10, 24):
            dx, dy = x - scx, y - scy
            cu = (dx * ux + dy * uy) / sru
            cv = (dx * vx + dy * vy) / srv
            if cu * cu + cv * cv <= 1.0:
                seed_mask.add((x, y))

    for (x, y) in sorted(seed_mask):
        dx, dy = x - scx, y - scy
        cu = (dx * ux + dy * uy) / sru
        cv = (dx * vx + dy * vy) / srv
        r2 = cu * cu + cv * cv
        if is_boundary(seed_mask, x, y):
            # Golden-brown floret rim around the dark center
            put(img, x, y, yl[1] if (x + y) % 2 == 0 else cp[1])
        elif r2 > 0.72:
            put(img, x, y, yl[2] if (x + y) % 3 == 0 else dw[2])
        else:
            # Concave horn-like seed bowl: recessed dark throat in upper-left, stippled seed cushion lower-right
            throat = (-cu * 0.55 - cv * 0.85)
            checker = (x + y) % 2 == 0
            if throat > 0.22:
                col = dw[0] if checker else dw[1]
            elif throat > -0.20:
                col = dw[1] if checker else dw[2]
            else:
                col = dw[3] if checker else (wd[3] if (x * 3 + y) % 5 == 0 else dw[2])
            put(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crescent-cradle-inkwell", (32, 32), draw_crescent_cradle_inkwell),
        ("fa-seven-league-shoe-last", (32, 16), draw_seven_league_shoe_last),
        ("fa-sunflower-record-player", (32, 48), draw_sunflower_record_player),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()