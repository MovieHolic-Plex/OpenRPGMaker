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
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def is_mask_outline(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_keg_postbox():
    """fa-dwarf-keg-postbox: 32x48 px.
    Red keg upright on squat stone feet, sloped brass cap, broad hooded mail slot across bulging front.
    """
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    red = PAL["red"]
    yel = PAL["yellow"]
    stn = PAL["stone"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Contact shadow (opaque dark ramp shades)
    hline(img, 6, 25, 43, pav[0])
    hline(img, 4, 27, 44, pav[0])
    hline(img, 6, 25, 44, asp[0])
    hline(img, 4, 27, 45, pav[0])
    hline(img, 6, 25, 45, asp[0])
    hline(img, 8, 23, 46, pav[0])

    # 2. Squat stone feet (left x=4..11, right x=20..27, y=39..45)
    # Left stone foot
    hline(img, 5, 11, 39, stn[0])
    for y in range(40, 45):
        put(img, 4, y, stn[0])
        put(img, 11, y, stn[0])
    hline(img, 5, 10, 45, stn[0])
    # Left foot interior facets (3/4 top bevel + stepped front + dark inner side)
    hline(img, 5, 7, 40, stn[5])
    hline(img, 8, 9, 40, stn[4])
    put(img, 10, 40, stn[2])
    for y in (41, 43):
        hline(img, 5, 6, y, stn[4])
        hline(img, 7, 8, y, stn[3])
        put(img, 9, y, stn[2])
        put(img, 10, y, stn[1])
    hline(img, 5, 8, 42, stn[2])
    hline(img, 9, 10, 42, stn[1])
    hline(img, 5, 8, 44, stn[2])
    hline(img, 9, 10, 44, stn[1])

    # Right stone foot
    hline(img, 20, 26, 39, stn[0])
    for y in range(40, 45):
        put(img, 20, y, stn[0])
        put(img, 27, y, stn[0])
    hline(img, 21, 26, 45, stn[0])
    put(img, 21, 40, stn[2])
    hline(img, 22, 24, 40, stn[4])
    hline(img, 25, 26, 40, stn[2])
    for y in (41, 43):
        put(img, 21, y, stn[1])
        hline(img, 22, 23, y, stn[3])
        hline(img, 24, 25, y, stn[2])
        put(img, 26, y, stn[1])
    put(img, 21, 42, stn[1])
    hline(img, 22, 25, 42, stn[1])
    put(img, 26, 42, stn[1])
    put(img, 22, 42, stn[2])
    hline(img, 21, 26, 44, stn[1])

    # Deep recessed shadow between the two squat feet
    rect(img, 12, 42, 19, 43, asp[0])

    # 3. Bulging red keg body (y=13..42)
    hw_table = {
        13: 10, 14: 10, 15: 10,
        16: 11, 17: 11,
        18: 12, 19: 12, 20: 12,
        21: 13, 22: 13, 23: 13, 24: 13, 25: 13, 26: 13,
        27: 13, 28: 13, 29: 13, 30: 13, 31: 13,
        32: 12, 33: 12, 34: 12,
        35: 11, 36: 11, 37: 11,
        38: 10, 39: 10,
        40: 9,
        41: 7,
        42: 4,
    }
    keg_mask = [[False] * w for _ in range(h)]
    for y, hw in hw_table.items():
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            keg_mask[y][x] = True

    stave_u = (-0.60, -0.20, 0.22, 0.62)
    for y, hw in hw_table.items():
        xl = 16 - hw
        xr = 15 + hw
        seams = {int(round(15.5 + su * hw)) for su in stave_u}
        seam_highlights = {s + 1 for s in seams}
        for x in range(xl, xr + 1):
            if is_mask_outline(keg_mask, x, y, w, h):
                put(img, x, y, red[0])
                continue
            u = (x - 15.5) / max(1.0, float(hw))
            if u < -0.78:
                idx = 2
            elif u < -0.18:
                idx = 4
                if 18 <= y <= 29 and -0.50 <= u <= -0.24:
                    idx = 5
            elif u < 0.22:
                idx = 3
            elif u < 0.58:
                idx = 2
            else:
                idx = 1

            if y >= 39:
                idx = max(1, idx - 1)

            if x in seams:
                idx = max(1, idx - 1)
            elif x in seam_highlights and u < 0.25 and idx < 5:
                idx = min(4, idx + 1)

            put(img, x, y, red[idx])

    # 4. Curved 3/4 iron barrel hoops (upper around y=17..19, lower around y=34..37)
    for base_y in (17, 34):
        for x in range(3, 29):
            hw_here = hw_table.get(base_y + 1, 11)
            xl = 16 - hw_here
            xr = 15 + hw_here
            if x < xl or x > xr:
                continue
            u = (x - 15.5) / float(hw_here)
            curve = int(round(1.6 * (1.0 - u * u)))
            yt = base_y + curve
            yb = yt + 1
            if x == xl or x == xr:
                put(img, x, yt, stl[0])
                put(img, x, yb, stl[0])
            else:
                if u < -0.65:
                    s_top, s_bot = stl[3], stl[2]
                elif u < -0.20:
                    s_top, s_bot = stl[5], stl[4]
                elif u < 0.20:
                    s_top, s_bot = stl[4], stl[3]
                elif u < 0.58:
                    s_top, s_bot = stl[2], stl[1]
                else:
                    s_top, s_bot = stl[1], stl[0]
                put(img, x, yt, s_top)
                put(img, x, yb, s_bot)
                # Subtle dark edge under hoop
                if keg_mask[yb + 1][x] and not is_mask_outline(keg_mask, x, yb + 1, w, h):
                    put(img, x, yb + 1, red[1] if u < 0.2 else red[0])
                # Hoop rivets
                if x in (xl + 3, 15, xr - 3):
                    put(img, x, yt, stl[6] if u < 0.2 else stl[3])

    # 5. Sloped brass cap (3/4 top-down dome/conical sloped roof cap, y=2..16)
    cap_mask = [[False] * w for _ in range(h)]
    cap_top_widths = {
        2: (12, 19),
        3: (9, 22),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
    }
    for y, (xl, xr) in cap_top_widths.items():
        for x in range(xl, xr + 1):
            cap_mask[y][x] = True

    rim_drop = {}
    for x in range(3, 29):
        u = (x - 15.5) / 12.5
        d = int(round(2.4 * max(0.0, 1.0 - u * u)))
        rim_drop[x] = d
        for y in range(11, 13 + d + 1):
            cap_mask[y][x] = True

    for y in range(2, 18):
        for x in range(3, 29):
            if not cap_mask[y][x]:
                continue
            if is_mask_outline(cap_mask, x, y, w, h):
                put(img, x, y, yel[0])
                continue

            d = rim_drop.get(x, 0)
            y_rim_ridge = 11 + d
            y_rim_face = 12 + d
            u = (x - 15.5) / 12.5
            v = (y - 7.5) / 5.5

            if y == y_rim_ridge:
                # Bright front overhang ridge separating sloped top plane from vertical front lip
                if u < -0.15:
                    put(img, x, y, yel[5])
                elif u < 0.35:
                    put(img, x, y, yel[4])
                else:
                    put(img, x, y, yel[2])
            elif y >= y_rim_face:
                # Vertical front brass band
                if u < -0.55:
                    idx = 3
                elif u < -0.10:
                    idx = 4
                elif u < 0.30:
                    idx = 3
                elif u < 0.65:
                    idx = 2
                else:
                    idx = 1
                put(img, x, y, yel[idx])
            else:
                # Broad sloped top plane of the brass cap (lit from top-left)
                light = -0.65 * u - 0.35 * v
                if light > 0.34:
                    idx = 5
                elif light > 0.08:
                    idx = 4
                elif light > -0.22:
                    idx = 3
                elif light > -0.50:
                    idx = 2
                else:
                    idx = 1
                # Sloped radial panel seams on brass roof
                if (x == 10 and 5 <= y <= 10) or (x == 21 and 5 <= y <= 10):
                    idx = max(1, idx - 1)
                put(img, x, y, yel[idx])

    # Small flat brass crown boss atop the sloped cap (y=2..4, x=13..18)
    hline(img, 13, 18, 2, yel[0])
    put(img, 12, 3, yel[0])
    hline(img, 13, 15, 3, yel[5])
    hline(img, 16, 17, 3, yel[4])
    put(img, 18, 3, yel[3])
    put(img, 19, 3, yel[0])
    hline(img, 13, 18, 4, yel[2])
    hline(img, 13, 15, 4, yel[3])

    # Brass rivets along front cap band + cast shadow onto red keg below cap
    for rx in (7, 12, 19, 24):
        ry = 12 + rim_drop[rx]
        put(img, rx, ry, yel[5] if rx < 18 else yel[3])
    for x in range(5, 27):
        sy = 14 + rim_drop[x]
        if keg_mask[sy][x] and not is_mask_outline(keg_mask, x, sy, w, h):
            put(img, x, sy, red[1] if x < 16 else red[0])

    # 6. Broad hooded brass mail slot cutting across the bulging front (x=5..26, y=21..29)
    # Top mounting edge
    hline(img, 7, 24, 21, yel[0])
    # Sloped protruding brass hood (y=22..24, flaring to x=5..26)
    put(img, 6, 22, yel[0])
    hline(img, 7, 13, 22, yel[5])
    hline(img, 14, 19, 22, yel[4])
    hline(img, 20, 24, 22, yel[3])
    put(img, 25, 22, yel[0])

    put(img, 5, 23, yel[0])
    hline(img, 6, 12, 23, yel[5])
    hline(img, 13, 18, 23, yel[4])
    hline(img, 19, 22, 23, yel[3])
    hline(img, 23, 25, 23, yel[2])
    put(img, 26, 23, yel[0])

    # Hood vertical front brow lip (y=24)
    put(img, 5, 24, yel[0])
    hline(img, 6, 11, 24, yel[4])
    hline(img, 12, 18, 24, yel[3])
    hline(img, 19, 23, 24, yel[2])
    hline(img, 24, 25, 24, yel[1])
    put(img, 26, 24, yel[0])

    # Broad dark recessed mail slot opening (y=25..26, x=8..23)
    for y in (25, 26):
        put(img, 6, y, yel[0])
        put(img, 7, y, yel[3])
        hline(img, 8, 23, y, ink[0])
        put(img, 8, y, ink[1])
        put(img, 24, y, yel[1])
        put(img, 25, y, yel[0])

    # Upward-facing beveled brass lower mail sill (catches top-left light, y=27)
    put(img, 6, 27, yel[0])
    hline(img, 7, 14, 27, yel[5])
    hline(img, 15, 20, 27, yel[4])
    hline(img, 21, 24, 27, yel[2])
    put(img, 25, 27, yel[0])

    # Lower brass plate apron + rivets (y=28)
    put(img, 6, 28, yel[0])
    hline(img, 7, 13, 28, yel[3])
    hline(img, 14, 20, 28, yel[2])
    hline(img, 21, 24, 28, yel[1])
    put(img, 8, 28, yel[5])
    put(img, 23, 28, yel[3])
    put(img, 25, 28, yel[0])

    # Bottom outline of mail slot frame + 1px cast shadow on bulging staves
    hline(img, 7, 24, 29, yel[0])
    hline(img, 8, 16, 30, red[1])
    hline(img, 17, 24, 30, red[0])

    return img


def draw_twin_kettle_clock():
    """fa-dwarf-twin-kettle-clock: 32x32 px.
    Round iron alarm clock on two wedge feet, two oversized copper bells on top,
    pair of pale hands on plain charcoal dial.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kur = PAL["kuro"]
    cop = PAL["orange"]
    yel = PAL["yellow"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    crm = PAL["cream"]

    # 1. Contact shadow
    hline(img, 5, 26, 28, pav[0])
    hline(img, 3, 28, 29, pav[0])
    hline(img, 5, 26, 29, asp[0])
    hline(img, 4, 11, 30, asp[0])
    hline(img, 12, 19, 30, pav[0])
    hline(img, 20, 27, 30, asp[0])

    # 2. Two heavy iron wedge feet (left x=4..10, right x=21..27, y=25..29)
    # Left wedge foot
    hline(img, 5, 10, 26, kur[0])
    put(img, 4, 27, kur[0])
    hline(img, 5, 6, 27, kur[5])
    hline(img, 7, 8, 27, kur[3])
    put(img, 9, 27, kur[1])
    put(img, 10, 27, kur[0])

    put(img, 4, 28, kur[0])
    put(img, 5, 28, kur[4])
    hline(img, 6, 7, 28, kur[2])
    put(img, 8, 28, kur[1])
    put(img, 9, 28, kur[0])
    hline(img, 4, 8, 29, kur[0])

    # Right wedge foot
    hline(img, 21, 26, 26, kur[0])
    put(img, 21, 27, kur[0])
    put(img, 22, 27, kur[1])
    hline(img, 23, 24, 27, kur[3])
    hline(img, 25, 26, 27, kur[2])
    put(img, 27, 27, kur[0])

    put(img, 22, 28, kur[0])
    put(img, 23, 28, kur[1])
    hline(img, 24, 25, 28, kur[2])
    put(img, 26, 28, kur[1])
    put(img, 27, 28, kur[0])
    hline(img, 23, 27, 29, kur[0])

    # 3. Round iron clock body in strict 3/4 top-down view:
    # Thick cylinder swept from upper-back top plane (cy=14.0) to front bezel face (cy=19.2)
    body_mask = [[False] * w for _ in range(h)]
    front_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx = x - 15.5
            # Front bezel ellipse
            if (dx / 10.6) ** 2 + ((y - 19.2) / 9.0) ** 2 <= 1.0:
                front_mask[y][x] = True
                body_mask[y][x] = True
            # Swept 3/4 top cylinder casing
            for cy in (14.2, 15.4, 16.6, 17.8):
                if (dx / 10.5) ** 2 + ((y - cy) / 8.3) ** 2 <= 1.0:
                    body_mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not body_mask[y][x]:
                continue
            if is_mask_outline(body_mask, x, y, w, h):
                put(img, x, y, kur[0])
                continue

            u = (x - 15.5) / 10.5
            if not front_mask[y][x]:
                # Visible 3/4 top plane of the thick iron clock drum
                if u < -0.60:
                    idx = 4
                elif u < -0.10:
                    idx = 6
                elif u < 0.25:
                    idx = 4
                elif u < 0.60:
                    idx = 3
                else:
                    idx = 2
                # Shadow cast by bells onto drum shoulders
                if (x <= 12 or x >= 19) and y <= 12:
                    idx = max(1, idx - 2)
                put(img, x, y, kur[idx])
            else:
                # Front iron bezel face
                on_front_upper_ridge = not front_mask[y - 1][x]
                v = (y - 19.2) / 9.0
                if on_front_upper_ridge:
                    # Crisp 3D rim edge between top cylinder plane and front bezel
                    if u < 0.0:
                        put(img, x, y, kur[6])
                    elif u < 0.45:
                        put(img, x, y, kur[4])
                    else:
                        put(img, x, y, kur[3])
                    # Subtle dark seam 1px behind front ridge
                    if body_mask[y - 1][x] and not is_mask_outline(body_mask, x, y - 1, w, h):
                        put(img, x, y - 1, kur[2] if u < 0.2 else kur[1])
                else:
                    light = -0.6 * u - 0.5 * v
                    if light > 0.35:
                        idx = 5
                    elif light > 0.0:
                        idx = 4
                    elif light > -0.35:
                        idx = 3
                    else:
                        idx = 2
                    if u > 0.55 and v > 0.35:
                        idx = 1
                    put(img, x, y, kur[idx])

    # Bezel rivets
    for rx, ry, col in ((8, 14, kur[6]), (23, 14, kur[4]), (8, 24, kur[4]), (23, 24, kur[2])):
        put(img, rx, ry, col)

    # 4. Recessed plain charcoal dial + inner bezel rim (center 15.5, 19.5)
    for y in range(12, 27):
        for x in range(7, 25):
            dx = x - 15.5
            dy = y - 19.5
            d_rim = (dx / 8.2) ** 2 + (dy / 6.9) ** 2
            d_dial = (dx / 7.3) ** 2 + (dy / 6.0) ** 2
            if d_dial <= 1.0:
                # Plain charcoal dial with subtle 3/4 recessed bezel shadow at top-left
                d_shadow_shift = ((dx - 1.1) / 7.2) ** 2 + ((dy - 1.1) / 5.9) ** 2
                if d_shadow_shift > 1.0:
                    put(img, x, y, asp[0])
                else:
                    if dx + dy < -1.5:
                        put(img, x, y, asp[1])
                    elif dx + dy > 3.5:
                        put(img, x, y, asp[3])
                    else:
                        put(img, x, y, asp[2])
            elif d_rim <= 1.0:
                # Recessed inner bezel wall: overhanging shadow top-left, lit lip bottom-right
                if dx + dy < 0.5:
                    put(img, x, y, kur[0])
                elif dx < 2.0:
                    put(img, x, y, kur[5])
                else:
                    put(img, x, y, kur[3])

    # 5. Pair of pale hands on the plain charcoal dial
    # Hour hand (~10 o'clock) and minute hand (~2 o'clock) + 1px drop shadow
    hour_pts = [(14, 19), (13, 18), (12, 17), (11, 17)]
    min_pts = [(16, 19), (17, 18), (18, 18), (19, 17), (20, 17), (21, 16)]

    for hx, hy in hour_pts + min_pts + [(15, 19)]:
        put(img, hx, hy + 1, asp[0])

    for i, (hx, hy) in enumerate(hour_pts):
        put(img, hx, hy, crm[6] if i > 0 else crm[5])
    put(img, 14, 18, crm[4])

    for i, (mx, my) in enumerate(min_pts):
        put(img, mx, my, crm[6] if i < 4 else crm[5])

    # Brass center hub pin
    put(img, 15, 19, yel[4])

    # 6. Central iron post & brass striker hammer between the bells (x=14..17, y=4..9)
    vline(img, 15, 6, 9, kur[4])
    vline(img, 16, 6, 9, kur[0])
    put(img, 14, 7, kur[0])
    hline(img, 14, 17, 4, yel[0])
    put(img, 13, 5, yel[0])
    put(img, 14, 5, yel[5])
    put(img, 15, 5, yel[4])
    put(img, 16, 5, yel[3])
    put(img, 17, 5, yel[2])
    put(img, 18, 5, yel[0])
    hline(img, 14, 17, 6, yel[0])

    # Short bell posts on shoulders
    for px_post in (9, 22):
        put(img, px_post - 1, 10, kur[0])
        put(img, px_post, 10, kur[3])
        put(img, px_post + 1, 10, kur[0])

    # 7. Two oversized copper kettle bells on top (left x=1..13, right x=18..30, y=2..12)
    ca = math.cos(math.radians(34.0))
    sa = math.sin(math.radians(34.0))

    for side in ("left", "right"):
        cx = 7.4 if side == "left" else 23.6
        cy = 7.5
        bell_mask = [[False] * w for _ in range(h)]
        uv_store = {}

        for y in range(1, 14):
            for x in range(0, 32):
                dx = x - cx
                dy = y - cy
                if side == "left":
                    u = dx * ca - dy * sa
                    v = dx * sa + dy * ca
                else:
                    u = dx * ca + dy * sa
                    v = -dx * sa + dy * ca

                rw = 5.6
                rh = 4.6
                inside = False
                if v <= 0.0:
                    if (u / rw) ** 2 + (v / rh) ** 2 <= 1.0:
                        inside = True
                else:
                    flare_w = rw + 0.35 * v
                    v_front = 1.45 + 1.05 * max(0.0, 1.0 - (u / (rw + 0.4)) ** 2)
                    if abs(u) <= flare_w and v <= v_front:
                        inside = True

                if inside:
                    bell_mask[y][x] = True
                    uv_store[(x, y)] = (u, v)

        # Add top kettle finial knob to mask
        knob_pts = [(4, 2), (5, 2), (4, 3), (5, 3)] if side == "left" else [(26, 2), (27, 2), (26, 3), (27, 3)]
        for kx, ky in knob_pts:
            bell_mask[ky][kx] = True
            uv_store[(kx, ky)] = (0.0, -5.0)

        for y in range(1, 14):
            for x in range(0, 32):
                if not bell_mask[y][x]:
                    continue
                if is_mask_outline(bell_mask, x, y, w, h):
                    put(img, x, y, cop[0])
                    continue

                u, v = uv_store[(x, y)]
                # Global top-left lighting across each 3D copper dome
                lx = (x - cx) / 5.8
                ly = (y - cy) / 4.8
                light = -0.65 * lx - 0.60 * ly

                rw = 5.6
                v_front = 1.45 + 1.05 * max(0.0, 1.0 - (u / (rw + 0.4)) ** 2)
                if v >= v_front - 1.15:
                    # Rolled copper kettle rim flare
                    if lx < -0.15:
                        idx = 4
                    elif lx < 0.35:
                        idx = 3
                    else:
                        idx = 2
                else:
                    if light > 0.38:
                        idx = 5
                    elif light > 0.08:
                        idx = 4
                    elif light > -0.25:
                        idx = 3
                    elif light > -0.55:
                        idx = 2
                    else:
                        idx = 1
                put(img, x, y, cop[idx])

        # Highlight pixel on finial knob
        if side == "left":
            put(img, 4, 3, cop[5])
        else:
            put(img, 26, 3, cop[4])

    return img


def draw_copper_coal_scuttle_seat():
    """fa-dwarf-copper-coal-scuttle-seat: 32x32 px.
    Broad copper coal scuttle forming a low armchair, scooped lip rising behind
    a square leather cushion, flat front edge resting on block feet.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cop = PAL["orange"]
    lth = PAL["darkwood"]
    kur = PAL["kuro"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Contact shadow
    hline(img, 4, 27, 28, pav[0])
    hline(img, 3, 28, 29, pav[0])
    hline(img, 5, 26, 29, asp[0])
    hline(img, 4, 11, 30, asp[0])
    hline(img, 12, 19, 30, pav[0])
    hline(img, 20, 27, 30, asp[0])

    # 2. Stout block feet under the flat front corners (left x=4..10, right x=21..27, y=25..29)
    # Left block foot
    for y in range(25, 29):
        put(img, 4, y, kur[0])
        put(img, 10, y, kur[0])
        put(img, 9, y, kur[1])  # inner receding side of block
    hline(img, 5, 8, 25, kur[2])
    for y in (26, 27):
        hline(img, 5, 6, y, kur[4])
        hline(img, 7, 8, y, kur[3])
    hline(img, 5, 8, 28, kur[2])
    hline(img, 4, 10, 29, kur[0])

    # Right block foot
    for y in range(25, 29):
        put(img, 21, y, kur[0])
        put(img, 27, y, kur[0])
        put(img, 22, y, kur[2])  # inner side catching top-left angle
    hline(img, 23, 26, 25, kur[1])
    for y in (26, 27):
        hline(img, 23, 24, y, kur[3])
        hline(img, 25, 26, y, kur[2])
    hline(img, 23, 26, 28, kur[1])
    hline(img, 21, 27, 29, kur[0])

    # Shadow gap under center of flat front apron
    rect(img, 11, 26, 20, 27, asp[0])

    # 3. Broad copper coal scuttle shell (scooped back hood, rolled side armrests, flat front edge)
    shell_spans = {
        2: (10, 21),
        3: (7, 24),
        4: (5, 26),
        5: (4, 27),
        6: (3, 28),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
    }
    shell_mask = [[False] * w for _ in range(h)]
    for y, (xl, xr) in shell_spans.items():
        for x in range(xl, xr + 1):
            shell_mask[y][x] = True

    def scoop_rim_y(x):
        if 11 <= x <= 20:
            return 6
        if 8 <= x <= 23:
            return 7
        if 6 <= x <= 25:
            return 8
        return 9

    for y in range(2, 26):
        for x in range(2, 30):
            if not shell_mask[y][x]:
                continue
            if is_mask_outline(shell_mask, x, y, w, h):
                put(img, x, y, cop[0])
                continue

            u = (x - 15.5) / 13.0
            yr = scoop_rim_y(x)

            if y >= 22:
                # Flat front edge of the copper coal scuttle (horizontal ledge + riveted front apron)
                if y == 22:
                    if x <= 13:
                        put(img, x, y, cop[5])
                    elif x <= 21:
                        put(img, x, y, cop[4])
                    else:
                        put(img, x, y, cop[3])
                elif y == 23:
                    if x <= 11:
                        put(img, x, y, cop[4])
                    elif x <= 19:
                        put(img, x, y, cop[3])
                    elif x <= 25:
                        put(img, x, y, cop[2])
                    else:
                        put(img, x, y, cop[1])
                else:  # y == 24
                    if x <= 11:
                        put(img, x, y, cop[3])
                    elif x <= 19:
                        put(img, x, y, cop[2])
                    else:
                        put(img, x, y, cop[1])
            elif x <= 6 and y >= 10:
                # Left rolled copper side wall / low armrest (3/4 top plane visible)
                if y == 20:
                    put(img, x, y, cop[5] if x in (4, 5) else cop[3])
                elif y == 21:
                    put(img, x, y, cop[2] if x < 6 else cop[1])
                else:
                    if x == 3:
                        put(img, x, y, cop[3] if y < 18 else cop[2])
                    elif x in (4, 5):
                        put(img, x, y, cop[5] if y < 17 else cop[4])
                    else:
                        put(img, x, y, cop[2])
            elif x >= 25 and y >= 10:
                # Right rolled copper side wall / low armrest
                if y == 20:
                    put(img, x, y, cop[3] if x in (25, 26) else cop[2])
                elif y == 21:
                    put(img, x, y, cop[1])
                else:
                    if x == 25:
                        put(img, x, y, cop[4] if y < 17 else cop[3])
                    elif x in (26, 27):
                        put(img, x, y, cop[3] if y < 16 else cop[2])
                    else:
                        put(img, x, y, cop[1])
            elif y < yr:
                # Convex outer top plane of the rising scooped copper lip
                if u < -0.15:
                    idx = 5 if (y <= 5 and x >= 7) else 4
                elif u < 0.25:
                    idx = 4 if y <= 4 else 3
                elif u < 0.60:
                    idx = 3
                else:
                    idx = 2
                put(img, x, y, cop[idx])
            elif y == yr:
                # Arched rolled copper lip bead
                if u < 0.0:
                    put(img, x, y, cop[5])
                elif u < 0.45:
                    put(img, x, y, cop[4])
                else:
                    put(img, x, y, cop[3])
            elif y == yr + 1:
                # Undercut crease beneath the rolled scoop lip
                put(img, x, y, cop[0] if u < -0.1 else cop[1])
            else:
                # Concave copper scoop interior rising behind cushion (shadowed left, lit right curve!)
                if x <= 10:
                    idx = 1
                elif x <= 15:
                    idx = 2
                elif x <= 20:
                    idx = 3
                elif x <= 24:
                    idx = 4
                else:
                    idx = 2
                # Vertical hammered seam accents inside copper scoop
                if x in (11, 16, 21):
                    idx = max(1, idx - 1)
                put(img, x, y, cop[idx])

    # Small riveted handle-bracket detail on top-back crest of coal scuttle (x=14..17, y=3)
    put(img, 14, 3, cop[2])
    hline(img, 15, 16, 3, cop[5])
    put(img, 17, 3, cop[1])

    # Hammered copper rivets along flat front edge (y=24) & side cheeks
    for rx, col in ((7, cop[5]), (13, cop[4]), (18, cop[4]), (24, cop[3])):
        put(img, rx, 24, col)
    put(img, 3, 19, cop[4])
    put(img, 28, 19, cop[2])

    # 4. Square leather cushion nestled inside the scuttle (x=7..24, y=11..21)
    # Cushion outline in darkest leather shade (darkwood[0])
    hline(img, 8, 23, 11, lth[0])
    for y in range(12, 21):
        put(img, 7, y, lth[0])
        put(img, 24, y, lth[0])
    hline(img, 7, 24, 21, lth[0])

    # Broad 3/4 top plane of square leather cushion (x=8..23, y=12..17)
    for y in range(12, 18):
        for x in range(8, 24):
            u = (x - 15.5) / 8.0
            v = (y - 14.5) / 3.5
            light = -0.55 * u - 0.45 * v
            if light > 0.36:
                idx = 5
            elif light > -0.15:
                idx = 4
            else:
                idx = 3
            put(img, x, y, lth[idx])

    # Stitched leather perimeter welt + two classic button-tuft dimples
    hline(img, 9, 15, 12, lth[5])
    hline(img, 16, 22, 12, lth[4])
    for tx in (12, 19):
        put(img, tx, 15, lth[0])          # deep button tuft
        put(img, tx - 1, 14, lth[2])      # upper-left crease
        put(img, tx + 1, 14, lth[2])      # upper-right crease
        put(img, tx - 1, 16, lth[2])      # lower-left crease
        put(img, tx + 1, 15, lth[5])      # plump leather puff catching top-left light
        put(img, tx, 16, lth[5] if tx == 12 else lth[4])

    # Front stitched piping ridge (y=18) & plump front cushion bolster (y=19..20)
    hline(img, 8, 14, 18, lth[5])
    hline(img, 15, 20, 18, lth[4])
    hline(img, 21, 23, 18, lth[3])

    hline(img, 8, 13, 19, lth[3])
    hline(img, 14, 19, 19, lth[2])
    hline(img, 20, 23, 19, lth[1])

    hline(img, 8, 13, 20, lth[2])
    hline(img, 14, 23, 20, lth[1])

    return img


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-keg-postbox", (32, 48), draw_keg_postbox()),
        ("fa-dwarf-twin-kettle-clock", (32, 32), draw_twin_kettle_clock()),
        ("fa-dwarf-copper-coal-scuttle-seat", (32, 32), draw_copper_coal_scuttle_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()