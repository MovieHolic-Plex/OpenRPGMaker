import math
import os
import random
import sys
from PIL import Image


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
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def draw_buoy_cradle():
    """
    fa-harbor-buoy-cradle (32x48):
    Fat round barrel buoy lying horizontally on its side (30px wide x 23px tall)
    in a low 3/4 oak cradle with front wedge chocks, broad curved red and white
    bands around its cylindrical belly, and a forged iron mooring ring on top.
    """
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    red = PAL["red"]
    aka = PAL["aka"]
    white = PAL["white"]
    conc = PAL["concrete"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]
    pave = PAL["pavement"]

    # 1. Opaque soft ground contact shadow under the cradle skids & cross-beam
    hline(img, 7, 25, 41, asph[0])
    hline(img, 8, 25, 42, asph[1])
    fill_rect(img, 2, 43, 8, 44, asph[0])
    hline(img, 3, 7, 45, asph[1])
    set_px(img, 8, 44, pave[0])
    fill_rect(img, 24, 43, 30, 44, asph[0])
    hline(img, 24, 29, 45, asph[1])
    vline(img, 30, 41, 43, pave[0])

    # 2. Rear wooden cradle corners peeking behind the barrel's lower flanks (3/4 depth)
    # Left rear skid end
    fill_rect(img, 1, 25, 5, 31, wood[0])
    hline(img, 2, 4, 26, wood[5])
    hline(img, 2, 4, 27, wood[4])
    hline(img, 2, 4, 28, wood[3])
    hline(img, 2, 4, 29, wood[2])
    # Right rear skid end
    fill_rect(img, 26, 25, 30, 31, wood[0])
    hline(img, 27, 29, 26, wood[4])
    hline(img, 27, 29, 27, wood[3])
    hline(img, 27, 29, 28, wood[2])
    hline(img, 27, 29, 29, wood[1])

    # 3. Fat horizontal barrel buoy body (x = 1..30 [30px wide], y = 11..33 [23px tall])
    env = {
        1: (18, 27),
        2: (15, 30),
        3: (14, 31),
        4: (13, 32),
        5: (13, 32),
        6: (12, 32),
        7: (12, 32),
        8: (12, 33),
        23: (12, 33),
        24: (12, 32),
        25: (12, 32),
        26: (13, 32),
        27: (13, 32),
        28: (14, 31),
        29: (15, 30),
        30: (18, 27),
    }
    for x in range(9, 23):
        env[x] = (11, 33)

    for x in range(1, 31):
        yt, yb = env[x]
        yt_l, yb_l = env.get(x - 1, (99, -1))
        yt_r, yb_r = env.get(x + 1, (99, -1))

        for y in range(yt, yb + 1):
            ny = (y - 22.0) / 11.0
            # Cylindrical cross-section curve bowing right in 3/4 view
            curve_dx = int(round(1.8 * max(0.0, 1.0 - ny * ny)))
            bx = x - curve_dx

            is_white = (9 <= bx <= 14) or (20 <= bx <= 24)

            is_outline = (
                x == 1
                or x == 30
                or y == yt
                or y == yb
                or y < yt_l
                or y > yb_l
                or y < yt_r
                or y > yb_r
            )

            if is_outline:
                if is_white:
                    col = conc[0]
                else:
                    col = red[0] if (x < 19 and y <= 20) else aka[0]
                set_px(img, x, y, col)
                continue

            # Cylindrical top-left 3/4 lighting
            right_shade = 1 if x >= 27 else 0
            if y == yt + 1:
                if is_white:
                    col = white[4 - right_shade]
                else:
                    col = red[3 - right_shade]
            elif -0.70 <= ny <= -0.36:
                # Sunlit 3/4 top plane of the horizontal barrel
                if -0.58 <= ny <= -0.43 and 7 <= x <= 24:
                    col = white[6] if is_white else red[5]
                else:
                    col = white[5 - right_shade] if is_white else red[4 - right_shade]
            elif -0.36 < ny <= 0.04:
                # Upper-front curved belly
                col = white[4 - right_shade] if is_white else red[3 - right_shade]
            elif 0.04 < ny <= 0.40:
                # Lower-front belly
                if is_white:
                    col = white[3] if (x <= 17 and ny < 0.22) else white[2]
                else:
                    col = red[2]
            elif 0.40 < ny <= 0.72:
                # Lower curve receding into shadow
                col = white[1] if is_white else red[1]
            else:
                # Deep underside
                col = white[0] if is_white else red[0]

            # Subtle riveted plate seam dots along band joints
            if bx in (9, 15, 20, 25) and y in (16, 22, 28) and yt + 2 <= y <= yb - 2:
                if y == 16:
                    col = steel[4]
                elif y == 22:
                    col = steel[3]
                else:
                    col = steel[1]

            set_px(img, x, y, col)

    # 3b. 3/4 Left elliptical recessed barrel bulkhead (x = 2..6, y = 15..30)
    for x in range(2, 7):
        yt, yb = env[x]
        for y in range(yt + 1, yb):
            dx_in = (x - 3.6) / 1.75
            dy_in = (y - 22.5) / 6.2
            d2_in = dx_in * dx_in + dy_in * dy_in

            dx_rim = (x - 3.9) / 2.45
            dy_rim = (y - 22.5) / 7.6
            d2_rim = dx_rim * dx_rim + dy_rim * dy_rim

            if d2_in <= 1.0:
                # Recessed end-cap shaded by overhanging chime rim
                if y <= 18:
                    set_px(img, x, y, red[0] if y == 17 else red[1])
                elif y <= 25:
                    set_px(img, x, y, red[2] if x >= 4 else red[1])
                else:
                    set_px(img, x, y, red[1])
            elif d2_rim <= 1.0 and x >= 5:
                # Lit front chime rim bevel separating end-head from barrel side
                if y <= 19:
                    set_px(img, x, y, red[5] if y <= 17 else red[4])
                elif y <= 26:
                    set_px(img, x, y, red[3])
                else:
                    set_px(img, x, y, red[2])

    # Central bolted steel inspection bung on left barrel head
    set_px(img, 3, 21, steel[5])
    set_px(img, 4, 21, steel[3])
    set_px(img, 3, 22, steel[4])
    set_px(img, 4, 22, steel[2])
    set_px(img, 3, 23, steel[1])
    set_px(img, 4, 23, steel[1])

    # Right barrel end chime accent so right cap also shows crisp rolled rim
    for y in range(16, 29):
        if y <= 20:
            set_px(img, 29, y, red[3])
        elif y <= 26:
            set_px(img, 29, y, red[2])
        else:
            set_px(img, 29, y, red[1])

    # 4. Low Oak Cradle (front scooped saddle cross-beam, projecting skid toes, wedge chocks)
    cb_top = {}
    for x in range(1, 31):
        if x <= 4 or x >= 27:
            cb_top[x] = 29
        elif x <= 6 or x >= 25:
            cb_top[x] = 30
        elif x <= 8 or x >= 23:
            cb_top[x] = 31
        elif x <= 11 or x >= 20:
            cb_top[x] = 32
        else:
            cb_top[x] = 33

    for x in range(1, 31):
        ct = cb_top[x]
        for y in range(ct, 41):
            if x == 1 or x == 30 or y == ct or y == 40:
                set_px(img, x, y, wood[0])
            elif x <= 9 and y <= ct + 2:
                # Lit left 3/4 top plane of saddle beam
                set_px(img, x, y, wood[6] if y == ct + 2 else wood[5])
            elif x >= 22 and y <= ct + 2:
                # Right 3/4 top plane of saddle beam
                set_px(img, x, y, wood[5] if y == ct + 2 else wood[4])
            elif 10 <= x <= 21 and y == ct + 1:
                # Narrow inner cradle lip shaded directly under barrel belly
                set_px(img, x, y, wood[2] if 13 <= x <= 18 else wood[3])
            else:
                # Front vertical oak face with long wood grain texture
                if y == 39:
                    col = wood[1]
                elif (y == 36 and (x % 5 != 0)) or (y == 34 and x < 10):
                    col = wood[4] if x < 22 else wood[3]
                elif y == 37:
                    col = wood[2] if x >= 20 else wood[3]
                else:
                    col = wood[3] if x < 23 else wood[2]
                set_px(img, x, y, col)

    # Two projecting front longitudinal skid feet (left x=2..7, right x=24..29, y=38..43)
    # Left skid foot
    fill_rect(img, 2, 38, 7, 43, wood[0])
    hline(img, 3, 6, 39, wood[5])
    hline(img, 3, 6, 40, wood[6])
    hline(img, 3, 6, 41, wood[4])
    hline(img, 3, 6, 42, wood[3])
    set_px(img, 4, 41, cedar[4])
    set_px(img, 5, 42, wood[2])

    # Right skid foot
    fill_rect(img, 24, 38, 29, 43, wood[0])
    hline(img, 25, 28, 39, wood[4])
    hline(img, 25, 28, 40, wood[5])
    hline(img, 25, 28, 41, wood[3])
    hline(img, 25, 28, 42, wood[2])
    set_px(img, 26, 41, wood[4])
    set_px(img, 27, 42, wood[1])

    # Forged steel tie-bolts fastening cross-beam to skids
    for bx_s in (3, 27):
        fill_rect(img, bx_s, 33, bx_s + 1, 36, steel[1])
        set_px(img, bx_s, 34, steel[5])
        set_px(img, bx_s + 1, 34, steel[3])
        set_px(img, bx_s, 35, steel[3])
        set_px(img, bx_s + 1, 35, steel[2])

    # Two angled pale-oak wedge blocks bracing the front belly of the buoy
    # Left wedge (x = 5..10, sloping down-inward toward center)
    lw_top = {5: 29, 6: 29, 7: 30, 8: 30, 9: 31, 10: 32}
    for x, wt in lw_top.items():
        for y in range(wt, 37):
            if x in (5, 10) or y == wt or y == 36:
                set_px(img, x, y, cedar[0])
            elif y <= wt + 2:
                set_px(img, x, y, cedar[6] if y == wt + 1 else cedar[5])
            else:
                set_px(img, x, y, cedar[4] if y == 34 else cedar[3])
    set_px(img, 7, 34, steel[4])

    # Right wedge (x = 21..26, mirror slope)
    rw_top = {21: 32, 22: 31, 23: 30, 24: 30, 25: 29, 26: 29}
    for x, wt in rw_top.items():
        for y in range(wt, 37):
            if x in (21, 26) or y == wt or y == 36:
                set_px(img, x, y, cedar[0])
            elif y <= wt + 2:
                set_px(img, x, y, cedar[5] if y == wt + 1 else cedar[4])
            else:
                set_px(img, x, y, cedar[3] if y == 34 else cedar[2])
    set_px(img, 24, 34, steel[3])

    # 5. Heavy Forged Iron Mooring Ring & Bolted Pad-Eye on Top (flat-topped wide ring, no point)
    # Bolted steel pad-eye plate sitting on top center of buoy (x=13..20, y=11..13)
    hline(img, 14, 19, 11, steel[0])
    hline(img, 13, 20, 12, steel[0])
    hline(img, 14, 19, 13, steel[0])
    hline(img, 14, 17, 12, steel[4])
    hline(img, 18, 19, 12, steel[2])
    set_px(img, 14, 12, steel[6])  # Left bolt head
    set_px(img, 19, 12, steel[4])  # Right bolt head
    hline(img, 15, 19, 14, red[1])  # Subtle cast shadow on top red band

    # Forged round/oval torus ring (x=13..20 [8px wide], y=4..10 [7px tall], 2x2 hollow hole)
    ring_rows = {
        4: "  0000  ",
        5: " 066540 ",
        6: "06400330",
        7: "050..030",
        8: "040..020",
        9: " 032210 ",
        10: "  0430  ",
    }
    shade_map = {
        "0": steel[0],
        "1": steel[1],
        "2": steel[2],
        "3": steel[3],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
    }
    for ry, pattern in ring_rows.items():
        for idx, ch in enumerate(pattern):
            rx = 13 + idx
            if ch == ".":
                set_px(img, rx, ry, TRANSPARENT)
            elif ch in shade_map:
                set_px(img, rx, ry, shade_map[ch])

    return img


def draw_keel_block():
    """
    fa-harbor-keel-block (32x32):
    Stack of heavy timber blocks crossing each other at 90 degrees (log-cabin
    shipyard cribbing style) seen from 3/4 above, with a short section of a
    rabbeted golden-oak ship keel beam with forged keel bolts resting on top.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]
    pave = PAL["pavement"]

    # 0. Opaque soft contact shadow & deep interior crib ground shadow
    fill_rect(img, 5, 16, 26, 24, asph[0])  # Interior crib bottom pit
    hline(img, 2, 29, 29, asph[0])
    hline(img, 3, 28, 30, asph[1])
    vline(img, 30, 24, 29, asph[1])
    set_px(img, 29, 30, pave[0])

    # 1. Course 1 (Bottom Crib Tier - 2 Parallel Tarred Timbers running Left-Right, x=1..30)
    # 1a. Rear C1 Timber (x=1..30, y=12..17)
    fill_rect(img, 1, 12, 30, 17, dwood[0])
    for x in range(2, 30):
        # 3/4 top face (y=13..14)
        if x <= 4:
            set_px(img, x, 13, dwood[4])
            set_px(img, x, 14, dwood[5])
        elif x >= 27:
            set_px(img, x, 13, dwood[3])
            set_px(img, x, 14, dwood[3])
        else:
            # Visible down inside the central crib shaft
            set_px(img, x, 13, dwood[2])
            set_px(img, x, 14, dwood[1])
        # Front vertical face (y=15..16)
        set_px(img, x, 15, dwood[3] if x <= 4 else dwood[2])
        set_px(img, x, 16, dwood[2] if x <= 4 else dwood[1])

    # 1b. Front C1 Timber (x=1..30, y=22..28)
    fill_rect(img, 1, 22, 30, 28, dwood[0])
    for x in range(2, 30):
        # 3/4 top face (y=23..24)
        if x <= 4:
            set_px(img, x, 23, dwood[4])
            set_px(img, x, 24, dwood[5])
        elif x >= 27:
            set_px(img, x, 23, dwood[3])
            set_px(img, x, 24, dwood[3])
        else:
            # Hollow gap under Front C3 bridge
            set_px(img, x, 23, dwood[2])
            set_px(img, x, 24, dwood[3])

        # Front vertical face (y=25..27) with tarred horizontal sleeper grain
        g1 = dwood[4] if (x in (2, 3, 13, 14, 15, 18)) else dwood[3]
        g2 = dwood[2] if (x >= 22 or x % 6 == 0) else dwood[3]
        g3 = dwood[1] if x >= 15 else dwood[2]
        set_px(img, x, 25, g1)
        set_px(img, x, 26, g2)
        set_px(img, x, 27, g3)

    # 2. Course 2 (Middle Crib Tier - 2 Parallel Oak Timbers running Front-Back, x=4..10 & x=21..27)
    for bx0, bx1, is_left in ((4, 10, True), (21, 27, False)):
        # Long timber body receding from y=3 back to y=24 front
        fill_rect(img, bx0, 3, bx1, 24, wood[0])

        # Top surface along y=4..19 (will be crossed over by Course 3 at y=5..10 and y=14..19)
        for y in range(4, 20):
            for x in range(bx0 + 1, bx1):
                if y == 11:
                    # Cast shadow just in front of Rear C3 beam
                    col = wood[2] if is_left else wood[1]
                elif x == bx0 + 1:
                    col = wood[6] if is_left else wood[5]
                elif x == bx1 - 1:
                    col = wood[3] if is_left else wood[2]
                else:
                    # Longitudinal Front-to-Back wood grain lines
                    col = (
                        (wood[5] if (x + y) % 3 != 0 else wood[4])
                        if is_left
                        else (wood[4] if (x + y) % 3 != 0 else wood[3])
                    )
                set_px(img, x, y, col)

        # Square Front End-Grain Face (y=20..24) resting on Front C1
        fill_rect(img, bx0, 20, bx1, 24, wood[0])
        cx = (bx0 + bx1) // 2
        for y in range(21, 24):
            for x in range(bx0 + 1, bx1):
                dist = abs(x - cx) + abs(y - 22)
                if dist == 0:
                    col = wood[2]  # Heartwood pith
                elif dist == 1:
                    col = cedar[5] if is_left else cedar[4]
                elif dist == 2:
                    col = wood[4] if is_left else wood[3]
                else:
                    col = cedar[4] if is_left else wood[4]
                set_px(img, x, y, col)

        # Cast contact shadow from C2 log ends onto Front C1 face
        hline(img, bx0, bx1, 25, dwood[1])

    # Deep dark hollow recess under Front C3 bridge between the two C2 end-grain blocks
    fill_rect(img, 11, 20, 20, 21, dwood[0])
    hline(img, 12, 19, 21, dwood[1])

    # 3. Course 3 (Upper Crib Tier - 2 Parallel Seasoned Oak Timbers running Left-Right, x=1..30)
    for ty0, ty1 in ((5, 10), (14, 19)):
        fill_rect(img, 1, ty0, 30, ty1, wood[0])
        for x in range(2, 30):
            # 3/4 Top plane (2px deep: ty0+1, ty0+2)
            top_hi = cedar[5] if x < 12 else (wood[6] if x < 23 else wood[5])
            top_mid = wood[5] if x < 21 else wood[4]
            set_px(img, x, ty0 + 1, top_mid)
            set_px(img, x, ty0 + 2, top_hi)

            # Front vertical long-grain face (2px tall: ty0+3, ty0+4)
            f1 = wood[4] if (x < 24 and x % 7 != 0) else wood[3]
            f2 = wood[3] if (x < 19 and x % 5 != 0) else wood[2]
            if x >= 26:
                f2 = wood[1]
            set_px(img, x, ty0 + 3, f1)
            set_px(img, x, ty0 + 4, f2)

    # Ensure crisp log-cabin notches on outer left (x=1..3) and right (x=28..30) flanks
    for x in (1, 2, 3, 28, 29, 30):
        set_px(img, x, 11, TRANSPARENT)
        set_px(img, x, 20, TRANSPARENT)
        set_px(img, x, 21, TRANSPARENT)

    # 4. Short Section of a Ship Keel Beam Resting Front-to-Back on Top (x=11..20, y=1..17)
    # Cast shadow of the tall keel timber onto Course 3's right side & front face
    fill_rect(img, 21, 6, 22, 9, wood[2])
    fill_rect(img, 21, 15, 22, 18, wood[2])
    hline(img, 11, 21, 18, wood[1])

    # 4a. Lower wide keel flange sides (x=11..20, y=3..17)
    fill_rect(img, 11, 3, 20, 17, cedar[0])
    for y in range(4, 14):
        # Stepped longitudinal hull-plank rabbet channels along left (x=12) & right (x=19) flanks
        set_px(img, 12, y, cedar[3] if y < 12 else cedar[2])
        set_px(img, 19, y, cedar[1])

    # 4b. Elevated upper keel spine top plane (x=12..19, y=1..11)
    fill_rect(img, 12, 1, 19, 2, cedar[0])
    for y in range(2, 11):
        set_px(img, 12, y, cedar[0])
        set_px(img, 19, y, cedar[0])
        for x in range(13, 19):
            if x == 13:
                col = cedar[6]  # Sunlit top-left chamfer highlight
            elif x == 18:
                col = cedar[4]
            else:
                # Heartwood longitudinal grain
                col = cedar[5] if (x + y) % 3 != 0 else cedar[4]
            set_px(img, x, y, col)

    # Three forged steel keel drift-bolts & washers along centerline of keel top plane
    for by in (3, 6, 9):
        set_px(img, 15, by, steel[6])
        set_px(img, 16, by, steel[3])
        set_px(img, 15, by + 1, steel[2])
        set_px(img, 16, by + 1, steel[1])

    # 4c. Front carved ship-keel cross-section end-grain face (y=11..17, rabbeted profile)
    keel_front = {
        11: ".0665540.",
        12: ".04543430.",
        13: "0124554210",
        14: "0453443420",
        15: "0435224320",
        16: "0334333210",
        17: "0000000000",
    }
    keel_map = {
        "0": cedar[0],
        "1": cedar[1],
        "2": cedar[2],
        "3": cedar[3],
        "4": cedar[4],
        "5": cedar[5],
        "6": cedar[6],
    }
    for ky, row in keel_front.items():
        if len(row) == 9:
            # Rows 11..12: 8px upper spine centered on x=12..19
            # Fix exact 10-char mapping below
            pass
    # Explicit 10-column rabbeted ship-keel end-grain map (x = 11..20)
    keel_front_10 = {
        11: " 05665540 ",
        12: " 04543430 ",
        13: "0124554210",  # Deep hull-plank rabbet notches cut in at x=12 and x=19
        14: "0454334320",
        15: "0435224320",  # Concentric heartwood rings around (15..16, 15)
        16: "0334333210",
        17: "0000000000",
    }
    for ky, pattern in keel_front_10.items():
        for idx, ch in enumerate(pattern):
            if ch in keel_map:
                set_px(img, 11 + idx, ky, keel_map[ch])
    # Warm heartwood pith accent on keel end-grain
    set_px(img, 15, 15, fwood[3])
    set_px(img, 16, 15, fwood[2])

    # 4d. Two forged iron shipyard dogs / L-cleats clamping keel base to Front C3 timber
    # Left iron clamp (x=9..10, y=15..17)
    set_px(img, 9, 15, steel[0])
    set_px(img, 10, 15, steel[5])
    set_px(img, 9, 16, steel[4])
    set_px(img, 10, 16, steel[3])
    set_px(img, 9, 17, steel[1])
    set_px(img, 10, 17, steel[0])

    # Right iron clamp (x=21..22, y=15..17)
    set_px(img, 21, 15, steel[4])
    set_px(img, 22, 15, steel[0])
    set_px(img, 21, 16, steel[2])
    set_px(img, 22, 16, steel[1])
    set_px(img, 21, 17, steel[0])
    set_px(img, 22, 17, steel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-buoy-cradle", (32, 48), draw_buoy_cradle()),
        ("fa-harbor-keel-block", (32, 32), draw_keel_block()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()