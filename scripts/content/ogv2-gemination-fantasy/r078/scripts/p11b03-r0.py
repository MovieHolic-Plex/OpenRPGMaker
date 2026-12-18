import os
import sys
from PIL import Image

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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for ramp in RAMP.values() for rgba in ramp}


def draw_shellfish_sluice_basket():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, color):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color

    def hline(x1, x2, y, color):
        for x in range(x1, x2 + 1):
            put(x, y, color)

    def vline(x, y1, y2, color):
        for y in range(y1, y2 + 1):
            put(x, y, color)

    cha = RAMP["cha"]
    wood = RAMP["wood"]
    steel = RAMP["steel"]
    glass = RAMP["glass"]
    teal = RAMP["teal"]
    navy = RAMP["navy"]
    pink = RAMP["pink"]
    asphalt = RAMP["asphalt"]

    # ------------------------------------------------------------------
    # 1. Contact shadows under the two curved rockers + wet drain puddle
    # ------------------------------------------------------------------
    # Left rocker contact shadow (centered under x=8..21)
    hline(12, 17, 29, asphalt[0])
    hline(10, 11, 29, asphalt[1])
    hline(18, 19, 29, asphalt[1])
    put(9, 28, asphalt[2])
    put(20, 28, asphalt[2])

    # Right rocker contact shadow (centered under x=26..39)
    hline(30, 35, 29, asphalt[0])
    hline(28, 29, 29, asphalt[1])
    hline(36, 37, 29, asphalt[1])
    put(27, 28, asphalt[2])
    put(38, 28, asphalt[2])

    # Small wet puddle on the ground beneath the right sluice outflow
    hline(42, 44, 27, glass[0])
    put(41, 28, glass[0])
    put(42, 28, glass[4])
    put(43, 28, glass[5])
    put(44, 28, glass[3])
    put(45, 28, glass[2])
    put(46, 28, glass[0])
    hline(42, 45, 29, glass[0])

    # ------------------------------------------------------------------
    # 2. Two curved wooden rocker feet + mounting struts (y = 22..28)
    # ------------------------------------------------------------------
    def draw_rocker(x0, is_right=False):
        # Smooth rocker bow curve across i = 0..13
        bounds = [
            (22, 24),  # i=0 upturned left horn
            (22, 25),  # i=1
            (23, 26),  # i=2
            (24, 27),  # i=3
            (24, 27),  # i=4
            (25, 28),  # i=5
            (25, 28),  # i=6
            (25, 28),  # i=7
            (25, 28),  # i=8
            (24, 27),  # i=9
            (24, 27),  # i=10
            (23, 26),  # i=11
            (22, 25),  # i=12
            (22, 24),  # i=13 upturned right horn
        ]
        for i, (yt, yb) in enumerate(bounds):
            x = x0 + i
            if i in (0, 13):
                vline(x, yt, yb, wood[0])
            elif i == 1:
                put(x, 22, wood[0])
                put(x, 23, wood[4] if is_right else wood[5])
                put(x, 24, wood[3])
                put(x, 25, wood[0])
            elif i == 12:
                put(x, 22, wood[0])
                put(x, 23, wood[3] if is_right else wood[4])
                put(x, 24, wood[2])
                put(x, 25, wood[0])
            else:
                top_c = wood[5] if (i <= 6 and not is_right) else (wood[4] if i <= 7 else wood[3])
                mid_c = wood[3] if (i <= 6 and not is_right) else (wood[2] if i <= 9 else wood[1])
                put(x, yt, wood[0])
                put(x, yt + 1, top_c)
                put(x, yt + 2, mid_c)
                put(x, yb, wood[0])

        # Left vertical strut connecting trough underside (y=22) to rocker (y=24)
        put(x0 + 2, 23, wood[0])
        put(x0 + 3, 23, wood[4] if not is_right else wood[3])
        put(x0 + 4, 23, wood[0])
        put(x0 + 3, 24, steel[4])  # iron bolt fastening strut to rocker
        put(x0 + 4, 24, wood[3] if not is_right else wood[2])

        # Right vertical strut connecting trough underside (y=22) to rocker (y=24)
        put(x0 + 9, 23, wood[0])
        put(x0 + 10, 23, wood[3] if not is_right else wood[2])
        put(x0 + 11, 23, wood[0])
        put(x0 + 9, 24, wood[3] if not is_right else wood[2])
        put(x0 + 10, 24, steel[3])  # iron bolt fastening strut to rocker

    draw_rocker(8, is_right=False)
    draw_rocker(26, is_right=True)

    # ------------------------------------------------------------------
    # 3. Main shallow wooden sluice trough box (x = 7..40, y = 7..22)
    # ------------------------------------------------------------------
    # Back rim top outline & 3/4 top wood surface
    hline(7, 40, 7, cha[0])
    for x in range(8, 40):
        if x < 18:
            c = cha[7] if x in (9, 10, 11, 12) else cha[6]
        elif x < 30:
            c = cha[6]
        else:
            c = cha[5]
        if x in (15, 23, 31):
            c = cha[4]  # plank joint seam
        put(x, 8, c)

    # Inner back wall above waterline (y = 9): wet darkened wood step-down
    for x in range(8, 40):
        c = cha[3] if x < 15 else cha[2]
        if x in (15, 23, 31):
            c = cha[1]
        put(x, 9, c)

    # Left wooden headboard top plane (x = 8) & outer outline (x = 7)
    vline(7, 7, 22, cha[0])
    vline(8, 8, 12, cha[6])
    vline(8, 13, 16, cha[5])

    # Right slatted weir end-board (x = 39..40)
    vline(39, 8, 11, cha[5])
    put(39, 10, cha[2])  # weir slat notch
    vline(40, 7, 11, cha[0])

    # Front wooden rim top surface (y = 16)
    for x in range(8, 40):
        if x < 19:
            c = cha[7] if x in (9, 10, 11) else cha[6]
        elif x < 31:
            c = cha[5]
        else:
            c = cha[4]
        if x in (15, 23, 31):
            c = cha[3]
        put(x, 16, c)
    # Wet splash sheen on front lip
    put(18, 16, glass[5])
    put(29, 16, glass[4])

    # Front vertical slatted face (y = 17..21) + bottom outline (y = 22)
    for x in range(8, 40):
        # Upper horizontal slat (y = 17..18)
        put(x, 17, cha[5] if x < 24 else cha[4])
        put(x, 18, cha[4] if x < 24 else cha[3])
        # Slatted drainage slot (y = 19)
        put(x, 19, cha[1])
        # Lower horizontal slat (y = 20..21)
        put(x, 20, cha[4] if x < 24 else cha[3])
        put(x, 21, cha[2] if x < 28 else cha[1])

    # Vertical wooden battens bridging the slats on the front face
    for bx in (15, 23, 31):
        lit = cha[5] if bx < 25 else cha[4]
        shd = cha[3] if bx < 25 else cha[2]
        for y in range(17, 21):
            put(bx, y, lit if y < 19 else cha[4])
            put(bx + 1, y, shd)
        put(bx, 21, cha[2])
        put(bx + 1, 21, cha[1])

    # Tiny gleaming water beads seeping through the slatted front slot
    for wx in (12, 20, 35):
        put(wx, 19, glass[5])
        put(wx, 20, glass[3])

    hline(7, 40, 22, cha[0])

    # Iron corner straps & rivets at front-left (x=7..9) and front-right (x=38..40)
    vline(7, 17, 21, steel[0])
    put(8, 17, steel[4])
    put(8, 18, steel[3])
    put(8, 19, steel[5])  # bright rivet
    put(8, 20, steel[2])
    put(8, 21, steel[1])
    vline(9, 18, 20, steel[0])

    vline(38, 18, 20, steel[0])
    put(39, 17, steel[3])
    put(39, 18, steel[2])
    put(39, 19, steel[4])  # rivet
    put(39, 20, steel[2])
    put(39, 21, steel[1])
    vline(40, 17, 21, steel[0])

    # ------------------------------------------------------------------
    # 4. Left & right high wooden grips at either end (y = 3..15)
    # ------------------------------------------------------------------
    # Left high grip (x = 1..8, y = 3..15) with open hand-hold cutout at x=5, y=6..11
    hline(3, 7, 3, cha[0])
    put(2, 4, cha[0])
    put(3, 4, cha[7])
    put(4, 4, cha[7])
    put(5, 4, cha[6])
    put(6, 4, cha[6])
    put(7, 4, cha[5])
    put(8, 4, cha[0])

    put(1, 5, cha[0])
    put(2, 5, cha[7])
    put(3, 5, cha[6])
    put(4, 5, cha[4])
    put(5, 5, cha[0])
    put(6, 5, cha[6])
    put(7, 5, cha[5])
    put(8, 5, cha[0])

    for y in range(6, 12):
        put(1, y, cha[0])
        put(2, y, cha[7] if y <= 8 else cha[6])
        put(3, y, cha[5] if y <= 8 else cha[4])
        put(4, y, cha[0])
        px[5, y] = (0, 0, 0, 0)  # open hand-hold hole
        put(6, y, cha[0])
        put(7, y, cha[6] if y <= 8 else cha[5])
        if y == 6:
            put(8, y, cha[0])

    # Lower arm of left handle joining into front-left corner
    put(1, 12, cha[0])
    put(2, 12, cha[6])
    put(3, 12, cha[5])
    put(4, 12, cha[4])
    put(5, 12, cha[0])
    put(6, 12, cha[0])
    put(7, 12, cha[5])

    put(1, 13, cha[0])
    hline(2, 3, 13, cha[5])
    hline(4, 6, 13, cha[4])
    put(7, 13, cha[5])

    put(2, 14, cha[0])
    hline(3, 4, 14, cha[3])
    hline(5, 6, 14, cha[2])
    put(7, 14, cha[4])

    hline(3, 6, 15, cha[0])

    # Right high grip (x = 39..46, y = 3..13) with open hand-hold cutout at x=42, y=6..10
    hline(40, 44, 3, cha[0])
    put(39, 4, cha[0])
    put(40, 4, cha[6])
    put(41, 4, cha[5])
    put(42, 4, cha[6])
    put(43, 4, cha[5])
    put(44, 4, cha[5])
    put(45, 4, cha[0])

    put(39, 5, cha[0])
    put(40, 5, cha[5])
    put(41, 5, cha[4])
    put(42, 5, cha[0])
    put(43, 5, cha[5])
    put(44, 5, cha[4])
    put(45, 5, cha[3])
    put(46, 5, cha[0])

    for y in range(6, 11):
        if y == 6:
            put(39, y, cha[0])
        put(40, y, cha[5] if y <= 8 else cha[4])
        put(41, y, cha[0])
        px[42, y] = (0, 0, 0, 0)  # open hand-hold hole
        put(43, y, cha[0])
        put(44, y, cha[5] if y <= 8 else cha[4])
        put(45, y, cha[3])
        put(46, y, cha[0])

    # Lower arm of right handle closing at y=11..13 above the outflow spout
    put(40, 11, cha[4])
    put(41, 11, cha[0])
    put(42, 11, cha[0])
    put(43, 11, cha[4])
    put(44, 11, cha[4])
    put(45, 11, cha[3])
    put(46, 11, cha[0])

    put(40, 12, cha[3])
    put(41, 12, cha[4])
    put(42, 12, cha[3])
    put(43, 12, cha[3])
    put(44, 12, cha[2])
    put(45, 12, cha[0])

    hline(42, 44, 13, cha[0])

    # ------------------------------------------------------------------
    # 5. Flowing water interior (x = 9..38, y = 10..15) + right weir spill
    # ------------------------------------------------------------------
    for y in range(10, 16):
        for x in range(9, 39):
            if y == 10:
                c = glass[2] if (x % 6 != 2) else teal[1]
            elif y == 15:
                c = glass[2] if x > 26 else glass[3]
            elif y in (11, 12):
                c = glass[3] if ((x + y) % 5 != 0) else teal[2]
            else:
                c = teal[2] if ((x + y) % 4 == 0) else glass[3]
            # Subtle submerged wooden riffle slat shadows along the bed
            if x in (14, 20, 26, 32) and y in (11, 12, 13, 14):
                c = glass[2] if y in (12, 13) else glass[1]
            put(x, y, c)

    # Horizontal flowing water currents, foam streaks & glints
    water_streaks = [
        (9, 10, glass[4]), (10, 14, glass[4]), (11, 14, glass[5]), (12, 14, glass[4]),
        (14, 10, glass[4]), (15, 10, glass[5]), (16, 10, glass[6]), (17, 10, glass[4]),
        (18, 11, glass[4]), (19, 11, glass[5]), (20, 11, glass[5]), (21, 11, glass[4]),
        (19, 13, glass[4]), (20, 13, glass[5]), (21, 13, glass[6]), (22, 14, glass[4]),
        (23, 14, glass[5]), (24, 14, glass[4]),
        (26, 11, glass[4]), (27, 11, glass[5]), (28, 11, glass[4]),
        (30, 15, glass[4]), (31, 15, glass[5]), (32, 14, glass[4]),
        (35, 10, glass[4]), (36, 10, glass[5]), (37, 11, glass[5]), (38, 11, glass[4]),
        (9, 12, glass[5]), (9, 15, glass[4]),
    ]
    for wx, wy, wc in water_streaks:
        put(wx, wy, wc)

    # Water accelerating over the notched right sluice weir & spilling into droplets
    put(39, 12, glass[4])
    put(39, 13, glass[5])
    put(40, 13, glass[4])
    put(41, 13, glass[3])

    put(39, 14, glass[4])
    put(40, 14, glass[5])
    put(41, 14, glass[6])
    put(42, 14, glass[4])
    put(43, 14, glass[0])

    put(39, 15, glass[3])
    put(40, 15, glass[4])
    put(41, 15, glass[5])
    put(42, 15, glass[5])
    put(43, 15, glass[3])
    put(44, 15, glass[0])

    # Wet wooden sluice spout lip at (39..41, 16) with water cresting over it
    put(39, 16, wood[3])
    put(40, 16, wood[2])
    put(41, 16, wood[0])
    put(42, 16, glass[4])
    put(43, 16, glass[5])
    put(44, 16, glass[0])

    # Pouring water ribbon + broken falling droplets (x = 42..44, leaving x=41 open air)
    put(42, 17, glass[0])
    put(43, 17, glass[5])
    put(44, 17, glass[0])

    put(42, 18, glass[0])
    put(43, 18, glass[4])
    put(44, 18, glass[0])

    put(43, 19, glass[3])
    put(44, 19, glass[0])

    # Droplet 1 (y = 21..22)
    put(42, 21, glass[0])
    put(43, 21, glass[6])
    put(44, 21, glass[0])
    put(43, 22, glass[3])
    put(44, 22, glass[0])

    # Droplet 2 (y = 24..26) hitting puddle
    put(43, 24, glass[5])
    put(44, 24, glass[0])
    put(42, 25, glass[0])
    put(43, 25, glass[4])
    put(44, 25, glass[0])
    put(43, 26, glass[5])

    # ------------------------------------------------------------------
    # 6. Scattered dark mussels and pink clams in the running water
    # ------------------------------------------------------------------
    # Mussel 1 (upper-left, x=9..13, y=10..13, angled dark indigo-black shell)
    mussel_1 = [
        (10, 10, navy[0]), (11, 10, navy[0]),
        (9, 11, navy[0]), (10, 11, navy[4]), (11, 11, navy[2]), (12, 11, navy[0]),
        (9, 12, navy[0]), (10, 12, navy[2]), (11, 12, navy[1]), (12, 12, navy[1]), (13, 12, navy[0]),
        (10, 13, navy[0]), (11, 13, navy[0]), (12, 13, navy[0]),
    ]
    for sx, sy, sc in mussel_1:
        put(sx, sy, sc)
    put(13, 11, glass[5])  # water wake around mussel

    # Pink Clam 1 (lower-left, x=14..18, y=12..15, plump rose fan clam)
    clam_1 = [
        (15, 12, pink[0]), (16, 12, pink[0]), (17, 12, pink[0]),
        (14, 13, pink[0]), (15, 13, pink[4]), (16, 13, pink[2]), (17, 13, pink[3]), (18, 13, pink[0]),
        (14, 14, pink[0]), (15, 14, pink[3]), (16, 14, pink[2]), (17, 14, pink[1]), (18, 14, pink[0]),
        (15, 15, pink[0]), (16, 15, pink[0]), (17, 15, glass[4]),
    ]
    for sx, sy, sc in clam_1:
        put(sx, sy, sc)
    put(18, 12, glass[5])

    # Pink Clam 2 (upper-center, x=22..25, y=10..13, compact rose clam)
    clam_2 = [
        (23, 10, pink[0]), (24, 10, pink[0]),
        (22, 11, pink[0]), (23, 11, pink[4]), (24, 11, pink[3]), (25, 11, pink[0]),
        (22, 12, pink[0]), (23, 12, pink[2]), (24, 12, pink[1]), (25, 12, pink[0]),
        (23, 13, pink[0]), (24, 13, pink[0]),
    ]
    for sx, sy, sc in clam_2:
        put(sx, sy, sc)
    put(25, 13, glass[5])

    # Mussel 2 (lower-center-right, x=26..30, y=12..15, diagonal up-right mussel)
    mussel_2 = [
        (28, 12, navy[0]), (29, 12, navy[0]),
        (27, 13, navy[0]), (28, 13, navy[4]), (29, 13, navy[2]), (30, 13, navy[0]),
        (26, 14, navy[0]), (27, 14, navy[3]), (28, 14, navy[1]), (29, 14, navy[0]),
        (26, 15, navy[0]), (27, 15, navy[0]), (28, 15, glass[4]),
    ]
    for sx, sy, sc in mussel_2:
        put(sx, sy, sc)
    put(30, 14, glass[5])

    # Mussel 3 (upper-right, x=31..34, y=10..13, oval dark mussel)
    mussel_3 = [
        (32, 10, navy[0]), (33, 10, navy[0]),
        (31, 11, navy[0]), (32, 11, navy[4]), (33, 11, navy[2]), (34, 11, navy[0]),
        (31, 12, navy[0]), (32, 12, navy[2]), (33, 12, navy[1]), (34, 12, navy[0]),
        (32, 13, navy[0]), (33, 13, navy[0]),
    ]
    for sx, sy, sc in mussel_3:
        put(sx, sy, sc)
    put(34, 13, glass[5])

    # Pink Clam 3 (lower-right near weir, x=35..38, y=12..15, rose clam)
    clam_3 = [
        (36, 12, pink[0]), (37, 12, pink[0]),
        (35, 13, pink[0]), (36, 13, pink[4]), (37, 13, pink[3]), (38, 13, pink[0]),
        (35, 14, pink[0]), (36, 14, pink[2]), (37, 14, pink[1]), (38, 14, pink[0]),
        (36, 15, pink[0]), (37, 15, pink[0]),
    ]
    for sx, sy, sc in clam_3:
        put(sx, sy, sc)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-shellfish-sluice-basket"
    img = draw_shellfish_sluice_basket()
    validate_sprite(img, (48, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()