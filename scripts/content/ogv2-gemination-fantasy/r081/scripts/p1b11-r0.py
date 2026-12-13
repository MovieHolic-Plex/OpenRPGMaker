import os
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
    "tarmac": ["#2a2838", "#434151" if False else "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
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


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px[x, y] = color


def vline(px, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px[x, y] = color


def fill_rect(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def draw_contact_shadow(px):
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    # Soft opaque ground contact shadow shifted slightly right/down from top-left light
    hline(px, 8, 44, 27, ink[0])
    hline(px, 4, 44, 28, asp[1])
    hline(px, 6, 43, 28, ink[0])
    hline(px, 7, 42, 29, asp[1])
    hline(px, 11, 39, 29, asp[0])


def draw_chest_front(px):
    mid = PAL["midori"]
    stl = PAL["steel"]

    # Outer front wall bounds x=4..43, y=14..26
    vline(px, 4, 14, 26, mid[0])
    vline(px, 43, 14, 26, mid[0])
    hline(px, 9, 38, 26, mid[0])

    # Under-lid overhang shadow
    hline(px, 5, 42, 14, mid[1])

    # Upper front rail catch-light
    hline(px, 5, 29, 15, mid[4])
    hline(px, 30, 42, 15, mid[3])

    # Main green chest wall fill with subtle left-to-right lighting falloff
    fill_rect(px, 5, 16, 30, 23, mid[3])
    fill_rect(px, 31, 16, 42, 23, mid[2])

    # Sturdy lower base rail (y=24..25)
    hline(px, 5, 27, 24, mid[3])
    hline(px, 28, 42, 24, mid[2])
    hline(px, 5, 42, 25, mid[1])

    # Recessed front panel: left bay (x=7..10, y=16..22)
    hline(px, 7, 10, 16, mid[1])
    vline(px, 7, 16, 22, mid[1])
    fill_rect(px, 8, 17, 10, 21, mid[3])
    px[8, 17] = mid[4]
    px[9, 17] = mid[4]
    px[8, 18] = mid[4]
    hline(px, 8, 10, 22, mid[4])

    # Recessed front panel: center bay (x=17..30, y=16..22)
    hline(px, 17, 30, 16, mid[1])
    vline(px, 17, 16, 22, mid[1])
    fill_rect(px, 18, 17, 26, 21, mid[3])
    fill_rect(px, 27, 17, 29, 21, mid[2])
    px[18, 17] = mid[4]
    px[19, 17] = mid[4]
    px[20, 17] = mid[4]
    px[18, 18] = mid[4]
    vline(px, 30, 17, 22, mid[3])
    hline(px, 18, 25, 22, mid[4])
    hline(px, 26, 30, 22, mid[3])

    # Recessed front panel: right bay (x=37..40, y=16..22)
    hline(px, 37, 40, 16, mid[1])
    vline(px, 37, 16, 22, mid[1])
    fill_rect(px, 38, 17, 40, 21, mid[2])
    hline(px, 38, 40, 22, mid[3])

    # Upper front dark-iron corner guards
    vline(px, 4, 14, 16, stl[0])
    px[5, 14] = stl[2]
    px[5, 15] = stl[3]
    px[5, 16] = stl[0]
    px[6, 14] = stl[0]
    px[6, 15] = stl[0]

    vline(px, 43, 14, 16, stl[0])
    px[42, 14] = stl[1]
    px[42, 15] = stl[2]
    px[42, 16] = stl[0]
    px[41, 14] = stl[0]
    px[41, 15] = stl[0]

    # Bottom-left iron trunk corner & foot (x=4..8, y=23..27)
    vline(px, 4, 23, 27, stl[0])
    hline(px, 4, 8, 27, stl[0])
    vline(px, 8, 24, 27, stl[0])
    hline(px, 4, 6, 23, stl[0])
    hline(px, 6, 8, 24, stl[0])
    px[5, 24] = stl[3]
    px[5, 25] = stl[2]
    px[5, 26] = stl[1]
    px[6, 25] = stl[4]
    px[6, 26] = stl[1]
    px[7, 25] = stl[2]
    px[7, 26] = stl[1]

    # Bottom-right iron trunk corner & foot (x=39..43, y=23..27)
    vline(px, 43, 23, 27, stl[0])
    hline(px, 39, 43, 27, stl[0])
    vline(px, 39, 24, 27, stl[0])
    hline(px, 41, 43, 23, stl[0])
    hline(px, 39, 41, 24, stl[0])
    px[42, 24] = stl[2]
    px[42, 25] = stl[1]
    px[42, 26] = stl[1]
    px[41, 25] = stl[3]
    px[41, 26] = stl[1]
    px[40, 25] = stl[2]
    px[40, 26] = stl[1]


def draw_domed_lid(px):
    mid = PAL["midori"]
    stl = PAL["steel"]

    # Barrel-domed lid outline & curved left/right shoulders (y=4..13)
    hline(px, 8, 39, 4, mid[0])

    # y=5
    px[6, 5] = mid[0]
    px[7, 5] = mid[0]
    hline(px, 8, 28, 5, mid[3])
    hline(px, 29, 39, 5, mid[2])
    px[40, 5] = mid[0]
    px[41, 5] = mid[0]

    # y=6
    px[5, 6] = mid[0]
    hline(px, 6, 28, 6, mid[4])
    hline(px, 10, 21, 6, mid[5])
    hline(px, 29, 41, 6, mid[3])
    px[42, 6] = mid[0]

    # y=7 (dome crown highlight)
    px[4, 7] = mid[0]
    px[5, 7] = mid[4]
    hline(px, 6, 27, 7, mid[5])
    hline(px, 8, 11, 7, mid[6])
    hline(px, 17, 19, 7, mid[6])
    hline(px, 28, 37, 7, mid[4])
    hline(px, 38, 42, 7, mid[3])
    px[43, 7] = mid[0]

    # y=8
    px[4, 8] = mid[0]
    px[5, 8] = mid[4]
    hline(px, 6, 23, 8, mid[5])
    hline(px, 24, 35, 8, mid[4])
    hline(px, 36, 42, 8, mid[3])
    px[43, 8] = mid[0]

    # y=9
    px[4, 9] = mid[0]
    hline(px, 5, 29, 9, mid[4])
    hline(px, 30, 39, 9, mid[3])
    hline(px, 40, 42, 9, mid[2])
    px[43, 9] = mid[0]

    # y=10
    px[4, 10] = mid[0]
    hline(px, 5, 31, 10, mid[3])
    hline(px, 32, 42, 10, mid[2])
    px[43, 10] = mid[0]

    # y=11 (front downward curve above rim)
    px[4, 11] = mid[0]
    hline(px, 5, 33, 11, mid[2])
    hline(px, 34, 42, 11, mid[1])
    px[43, 11] = mid[0]

    # y=12 (raised lid rim molding)
    px[4, 12] = mid[0]
    hline(px, 5, 21, 12, mid[4])
    hline(px, 22, 34, 12, mid[3])
    hline(px, 35, 42, 12, mid[2])
    px[43, 12] = mid[0]

    # y=13 (lid closure seam)
    hline(px, 4, 43, 13, mid[0])

    # Lid corner steel clasps
    px[4, 11] = stl[0]
    px[5, 11] = stl[0]
    px[6, 11] = stl[0]
    px[4, 12] = stl[0]
    px[5, 12] = stl[3]
    px[6, 12] = stl[0]

    px[41, 11] = stl[0]
    px[42, 11] = stl[0]
    px[43, 11] = stl[0]
    px[41, 12] = stl[0]
    px[42, 12] = stl[2]
    px[43, 12] = stl[0]


def draw_central_lock(px):
    yel = PAL["yellow"]
    ink = PAL["ink"]
    mid = PAL["midori"]

    # Upper brass hasp on lid rim (x=22..25, y=12..13)
    px[22, 12] = yel[0]
    px[23, 12] = yel[5]
    px[24, 12] = yel[4]
    px[25, 12] = yel[0]

    px[22, 13] = yel[0]
    px[23, 13] = yel[3]
    px[24, 13] = yel[2]
    px[25, 13] = yel[0]

    # Escutcheon lock plate on front face (x=21..26, y=14..18)
    row14 = [yel[0], yel[5], yel[4], yel[4], yel[3], yel[0]]
    row15 = [yel[0], yel[4], ink[0], ink[0], yel[2], yel[0]]
    row16 = [yel[0], yel[3], ink[0], ink[0], yel[2], yel[0]]
    row17 = [yel[0], yel[3], yel[4], yel[3], yel[1], yel[0]]
    for i, c in enumerate(row14):
        px[21 + i, 14] = c
    for i, c in enumerate(row15):
        px[21 + i, 15] = c
    for i, c in enumerate(row16):
        px[21 + i, 16] = c
    for i, c in enumerate(row17):
        px[21 + i, 17] = c

    px[22, 18] = yel[0]
    px[23, 18] = yel[2]
    px[24, 18] = yel[1]
    px[25, 18] = yel[0]

    # Subtle drop shadow to right/bottom of lock plate
    vline(px, 27, 15, 17, mid[1])
    px[26, 18] = mid[1]
    hline(px, 23, 25, 19, mid[1])


def draw_canoe_paddle(px):
    ced = PAL["cedar"]
    mid = PAL["midori"]

    # 1px cast shadow from paddle onto the green domed lid
    hline(px, 6, 18, 10, mid[1])
    hline(px, 19, 21, 11, mid[1])
    hline(px, 22, 40, 12, mid[1])

    # --- T-Grip on left (x=1..5) ---
    vline(px, 1, 5, 10, ced[0])

    col2 = [ced[0], ced[6], ced[5], ced[5], ced[4], ced[3], ced[2], ced[0]]
    col3 = [ced[0], ced[5], ced[5], ced[4], ced[4], ced[3], ced[2], ced[0]]
    for dy, c in enumerate(col2):
        px[2, 4 + dy] = c
    for dy, c in enumerate(col3):
        px[3, 4 + dy] = c

    col4 = [ced[0], ced[5], ced[4], ced[3], ced[2], ced[0]]
    for dy, c in enumerate(col4):
        px[4, 5 + dy] = c

    col5 = [ced[0], ced[5], ced[3], ced[0]]
    for dy, c in enumerate(col5):
        px[5, 6 + dy] = c

    # --- Cylindrical Shaft (x=6..18, y=6..9) ---
    for x in range(6, 19):
        px[x, 6] = ced[0]
        px[x, 7] = ced[6] if x < 12 else ced[5]
        px[x, 8] = ced[4] if x < 12 else ced[3]
        px[x, 9] = ced[0]

    # --- Throat Taper (x=19..21, y=5..10) ---
    for x in range(19, 22):
        px[x, 5] = ced[0]
        px[x, 6] = ced[5]
        px[x, 7] = ced[6]
        px[x, 8] = ced[4]
        px[x, 9] = ced[2]
        px[x, 10] = ced[0]

    # --- Broad Beaver-Tail Canoe Blade (x=22..46) ---
    for x in range(22, 43):
        px[x, 4] = ced[0]
        px[x, 5] = ced[6] if 23 <= x <= 30 else (ced[5] if x <= 40 else ced[4])
        px[x, 6] = ced[5] if x <= 41 else ced[4]
        # Central raised paddle spine at y=7..8
        px[x, 7] = ced[6] if x <= 39 else ced[5]
        px[x, 8] = ced[3] if x <= 39 else ced[4]
        px[x, 9] = ced[4] if x <= 38 else ced[3]
        px[x, 10] = ced[2]
        px[x, 11] = ced[0]

    # Subtle carved wood-grain streaks on the broad blade
    for x in (27, 28, 29, 38, 39, 40):
        px[x, 6] = ced[4]
    for x in (25, 26, 27, 37, 38):
        px[x, 9] = ced[3]

    # Rounded beaver-tail blade tip overhanging right side (x=43..46)
    for x in (43, 44):
        px[x, 5] = ced[0]
        px[x, 6] = ced[5] if x == 43 else ced[4]
        px[x, 7] = ced[5]
        px[x, 8] = ced[3]
        px[x, 9] = ced[2]
        px[x, 10] = ced[0]

    px[45, 6] = ced[0]
    px[45, 7] = ced[4]
    px[45, 8] = ced[3]
    px[45, 9] = ced[0]

    px[46, 7] = ced[0]
    px[46, 8] = ced[0]


def draw_front_buckle_and_lower_strap(px, sx):
    aka = PAL["aka"]
    yel = PAL["yellow"]
    mid = PAL["midori"]

    # Upper front strap below lid seam (y=14..17)
    for y in range(14, 18):
        px[sx, y] = aka[0]
        px[sx + 3, y] = aka[0]
        if y == 14:
            px[sx + 1, y] = aka[2]
            px[sx + 2, y] = aka[1]
        elif y == 15:
            px[sx + 1, y] = aka[5]
            px[sx + 2, y] = aka[4]
        else:
            px[sx + 1, y] = aka[4]
            px[sx + 2, y] = aka[3]

    # 6x4 Brass Buckle Frame (x=sx-1..sx+4, y=18..21)
    b_rows = [
        [yel[0], yel[5], yel[4], yel[4], yel[3], yel[0]],
        [yel[0], yel[4], aka[2], yel[5], yel[3], yel[0]],
        [yel[0], yel[3], aka[1], yel[4], yel[2], yel[0]],
        [yel[0], yel[3], yel[3], yel[2], yel[1], yel[0]],
    ]
    for dy, row in enumerate(b_rows):
        for dx, c in enumerate(row):
            px[sx - 1 + dx, 18 + dy] = c

    # Lower strap, keeper loop, and punched adjustment hole (y=22..26)
    px[sx, 22] = aka[0]
    px[sx + 1, 22] = aka[1]
    px[sx + 2, 22] = aka[1]
    px[sx + 3, 22] = aka[0]

    px[sx, 23] = aka[0]
    px[sx + 1, 23] = aka[5]
    px[sx + 2, 23] = aka[4]
    px[sx + 3, 23] = aka[0]

    px[sx, 24] = aka[0]
    px[sx + 1, 24] = aka[4]
    px[sx + 2, 24] = aka[1]
    px[sx + 3, 24] = aka[0]

    px[sx, 25] = aka[0]
    px[sx + 1, 25] = aka[3]
    px[sx + 2, 25] = aka[2]
    px[sx + 3, 25] = aka[0]

    hline(px, sx, sx + 3, 26, aka[0])

    # Right-side cast shadow from strap & protruding buckle onto chest front
    for y in (14, 15, 16, 17, 22, 23, 24, 25):
        px[sx + 4, y] = mid[1]
    for y in range(19, 23):
        px[sx + 5, y] = mid[1]


def draw_russet_straps(px):
    aka = PAL["aka"]
    ced = PAL["cedar"]
    mid = PAL["midori"]

    # --- Left Russet Strap (x=12..15) wrapping over dome & paddle shaft ---
    sx = 12
    hline(px, sx, sx + 3, 3, aka[0])
    lid_left = {
        4: (aka[4], aka[3]),
        5: (aka[4], aka[3]),
        6: (aka[5], aka[4]),
        7: (aka[6], aka[5]),
        8: (aka[5], aka[4]),
        9: (aka[3], aka[2]),
        10: (aka[2], aka[1]),
        11: (aka[4], aka[3]),
        12: (aka[5], aka[4]),
        13: (aka[2], aka[1]),
    }
    for y, (c1, c2) in lid_left.items():
        px[sx, y] = aka[0]
        px[sx + 1, y] = c1
        px[sx + 2, y] = c2
        px[sx + 3, y] = aka[0]

    # Cast shadow from left strap onto lid and paddle shaft
    px[sx + 4, 5] = mid[2]
    px[sx + 4, 7] = ced[3]
    px[sx + 4, 8] = ced[2]
    px[sx + 4, 10] = mid[1]
    px[sx + 4, 11] = mid[1]
    px[sx + 4, 12] = mid[1]

    draw_front_buckle_and_lower_strap(px, sx)

    # --- Right Russet Strap (x=32..35) clamping over broad paddle blade ---
    sx = 32
    hline(px, sx, sx + 3, 3, aka[0])
    lid_right = {
        4: (aka[4], aka[3]),
        5: (aka[5], aka[4]),
        6: (aka[6], aka[5]),
        7: (aka[6], aka[5]),
        8: (aka[5], aka[4]),
        9: (aka[4], aka[3]),
        10: (aka[3], aka[2]),
        11: (aka[2], aka[1]),
        12: (aka[4], aka[3]),
        13: (aka[2], aka[1]),
    }
    for y, (c1, c2) in lid_right.items():
        px[sx, y] = aka[0]
        px[sx + 1, y] = c1
        px[sx + 2, y] = c2
        px[sx + 3, y] = aka[0]

    # Cast shadow from right strap across the broad wooden paddle blade & lid rim
    px[sx + 4, 5] = ced[3]
    px[sx + 4, 6] = ced[2]
    px[sx + 4, 7] = ced[3]
    px[sx + 4, 8] = ced[1]
    px[sx + 4, 9] = ced[2]
    px[sx + 4, 10] = ced[1]
    px[sx + 4, 12] = mid[1]

    draw_front_buckle_and_lower_strap(px, sx)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def build_canoe_paddle_chest():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    draw_contact_shadow(px)
    draw_chest_front(px)
    draw_domed_lid(px)
    draw_central_lock(px)
    draw_canoe_paddle(px)
    draw_russet_straps(px)

    validate_image(img, (48, 32))
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_canoe_paddle_chest()
    out_path = os.path.join(out_dir, "fa-lodge-canoe-paddle-chest.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()