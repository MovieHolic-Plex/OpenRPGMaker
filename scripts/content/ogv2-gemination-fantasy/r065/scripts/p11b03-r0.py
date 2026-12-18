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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_thundercloud_bass():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    brick = PAL["brick"]

    # 1. Ground contact shadow (3/4 floor ellipse, opaque dark ramp pixels)
    shadow_rows = [
        (40, 8, 23, 11, 20),
        (41, 5, 26, 9, 22),
        (42, 4, 27, 7, 24),
        (43, 3, 28, 6, 25),
        (44, 4, 27, 7, 24),
        (45, 5, 26, 9, 22),
        (46, 8, 23, 12, 19),
    ]
    for y, x0, x1, ix0, ix1 in shadow_rows:
        hline(img, x0, x1, y, asphalt[0])
        hline(img, ix0, ix1, y, ink[0])

    # 2. Rear stand crossbar behind the bass body (3/4 ground footprint)
    hline(img, 6, 24, 39, steel[0])
    hline(img, 7, 23, 39, steel[2])
    hline(img, 5, 25, 40, steel[1])

    # 3. Acoustic wooden double-bass body: 3/4 top shoulder plane & right side ribs
    # Top shoulder bevel (y=17..19) showing clear 3/4 top-down depth above front soundboard
    hline(img, 10, 19, 17, wood[0])
    hline(img, 11, 15, 17, cedar[4])
    hline(img, 16, 18, 17, cedar[3])

    hline(img, 8, 21, 18, wood[0])
    hline(img, 9, 13, 18, cedar[5])
    hline(img, 14, 18, 18, cedar[4])
    hline(img, 19, 20, 18, wood[4])

    hline(img, 7, 22, 19, wood[0])
    hline(img, 8, 12, 19, cedar[4])
    hline(img, 13, 18, 19, wood[5])
    hline(img, 19, 21, 19, wood[3])

    # Scanline table for front painted face (xl..xr) and right 3/4 wooden side rib (xr+1..xrib)
    body_rows = [
        # Upper bout
        (20, 7, 21, 23, False),
        (21, 6, 22, 24, False),
        (22, 6, 22, 24, False),
        (23, 6, 22, 24, False),
        (24, 6, 22, 24, False),
        # C-bout waist
        (25, 8, 20, 22, False),
        (26, 8, 20, 22, False),
        (27, 8, 20, 22, False),
        (28, 8, 20, 22, False),
        # Lower bout flare (with 3/4 top hip shelf on y=29..30)
        (29, 6, 22, 24, True),
        (30, 5, 23, 25, True),
        # Wide lower bout
        (31, 4, 24, 26, False),
        (32, 4, 24, 27, False),
        (33, 4, 24, 27, False),
        (34, 4, 24, 27, False),
        (35, 4, 24, 27, False),
        (36, 4, 24, 27, False),
        (37, 5, 23, 26, False),
        (38, 5, 23, 25, False),
        (39, 6, 22, 24, False),
        (40, 7, 21, 23, False),
        (41, 9, 19, 21, False),
    ]

    for y, xl, xr, xrib, is_hip_top in body_rows:
        # Right 3/4 wooden side rib
        for rx in range(xr + 1, xrib + 1):
            if rx == xrib:
                put(img, rx, y, wood[0])
            elif is_hip_top:
                put(img, rx, y, wood[4])
            elif rx == xr + 1:
                put(img, rx, y, wood[3] if y < 34 else wood[2])
            else:
                put(img, rx, y, wood[2] if y < 35 else wood[1])

        # Front storm-blue painted soundboard
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                if is_hip_top and (x <= xl + 1 or x >= xr - 1):
                    put(img, x, y, cedar[4] if x < 14 else wood[3])
                else:
                    put(img, x, y, navy[0])
            elif y == 20 or y == 41:
                put(img, x, y, navy[0] if y == 41 else blue[0])
            else:
                # Top-left lit arched soundboard shading
                dist_tl = (x - 7) + (y - 21) * 0.65
                if dist_tl < 5.5:
                    c = blue[4]
                elif dist_tl < 10.5:
                    c = blue[3]
                elif dist_tl < 16.5:
                    c = blue[2]
                elif dist_tl < 21.5:
                    c = blue[1]
                else:
                    c = navy[1]
                put(img, x, y, c)

    # Bottom wooden tail-rib rim (subtle central 3rd lobe curve at base)
    hline(img, 10, 18, 42, wood[0])
    hline(img, 11, 17, 42, wood[1])

    # Top-left bright purfling rim accents on the curved blue body
    for px, py in [(8, 20), (9, 20), (7, 21), (7, 22), (6, 30), (5, 31), (5, 32), (5, 33)]:
        put(img, px, py, blue[5])

    # 4. Left acoustic F-hole (unmistakable string-instrument cue)
    for fx, fy in [(10, 25), (9, 26), (9, 27), (10, 27), (9, 28), (9, 29), (8, 30)]:
        put(img, fx, fy, navy[0])
    put(img, 10, 26, blue[4])
    put(img, 10, 28, blue[3])

    # 5. Fluffy white thundercloud painted across the wide lower bout (y=33..40)
    cloud_puffs = [
        (8.0, 37.5, 2.5),
        (11.2, 36.2, 3.0),
        (14.5, 36.8, 2.6),
        (17.5, 36.4, 2.8),
        (20.5, 37.8, 2.3),
    ]
    for y in range(33, 41):
        # Respect inner soundboard bounds
        row_bounds = {33: (5, 23), 34: (5, 23), 35: (5, 23), 36: (5, 23),
                      37: (6, 22), 38: (6, 22), 39: (7, 21), 40: (8, 20)}
        bxl, bxr = row_bounds[y]
        for x in range(bxl, bxr + 1):
            inside = False
            min_norm = 99.0
            for cx, cy, r in cloud_puffs:
                d = ((x - cx) ** 2 + ((y - cy) * 1.15) ** 2) ** 0.5
                if d <= r:
                    inside = True
                    if d / r < min_norm:
                        min_norm = d / r
            if inside:
                if y == 40:
                    put(img, x, y, cool[1])
                elif y == 39:
                    put(img, x, y, cool[2])
                elif y <= 35 and (x in (10, 11, 16, 17)):
                    put(img, x, y, white[6])
                elif y <= 36:
                    put(img, x, y, white[5])
                elif y == 37:
                    put(img, x, y, cool[4] if min_norm < 0.75 else cool[3])
                else:
                    put(img, x, y, cool[3])

    # 6. Bold gold lightning bolt painted on the storm-blue right bout (y=21..35)
    bolt_segments = [
        (20, 21, yellow[5]), (21, 21, yellow[3]),
        (19, 22, yellow[5]), (20, 22, yellow[4]),
        (19, 23, yellow[5]), (20, 23, yellow[3]),
        (18, 24, yellow[5]), (19, 24, yellow[4]),
        (18, 25, yellow[5]), (19, 25, yellow[4]), (20, 25, yellow[4]), (21, 25, yellow[3]),
        (20, 26, yellow[5]), (21, 26, yellow[3]),
        (19, 27, yellow[5]), (20, 27, yellow[4]),
        (18, 28, yellow[5]), (19, 28, yellow[3]),
        (17, 29, yellow[5]), (18, 29, yellow[4]), (19, 29, yellow[4]), (20, 29, yellow[3]),
        (19, 30, yellow[5]), (20, 30, yellow[3]),
        (18, 31, yellow[5]), (19, 31, yellow[4]),
        (18, 32, yellow[4]), (19, 32, yellow[3]),
        (17, 33, yellow[5]), (18, 33, yellow[3]),
        (17, 34, yellow[4]),
        (16, 35, yellow[5]),
    ]
    for bx, by, bc in bolt_segments:
        put(img, bx, by, bc)

    # 7. Thick gold neck with lightning-stepped profile + top scroll & 4 tuning pegs
    # Gold scroll at top (3/4 top arch visible at y=1..2)
    hline(img, 13, 16, 1, yellow[0])
    put(img, 13, 1, yellow[4])
    put(img, 14, 1, yellow[5])
    put(img, 15, 1, yellow[4])

    put(img, 12, 2, yellow[0])
    put(img, 13, 2, yellow[5])
    put(img, 14, 2, yellow[4])
    put(img, 15, 2, yellow[3])
    put(img, 16, 2, yellow[1])  # scroll spiral eye
    put(img, 17, 2, yellow[0])

    # Pegbox (y=3..6) with dark inner string channel
    for py in range(3, 7):
        put(img, 11, py, yellow[0])
        put(img, 12, py, yellow[4])
        hline(img, 13, 15, py, kuro[0])
        put(img, 16, py, yellow[2])
        put(img, 17, py, yellow[0])

    # 4 distinct tuning pegs sticking out left and right (y=2..3 and y=5..6, gap at y=4)
    for peg_y in (2, 5):
        # Left peg
        put(img, 9, peg_y, yellow[5])
        put(img, 10, peg_y, yellow[4])
        put(img, 9, peg_y + 1, yellow[0])
        put(img, 10, peg_y + 1, yellow[2])
        # Right peg
        put(img, 18, peg_y, yellow[3])
        put(img, 19, peg_y, yellow[4])
        put(img, 18, peg_y + 1, yellow[1])
        put(img, 19, peg_y + 1, yellow[0])

    # Thick gold neck shaft behind fingerboard with subtle lightning-bolt step (y=7..17)
    neck_gold_rows = [
        (7, 11, 17),
        (8, 11, 17),
        (9, 10, 16),
        (10, 10, 16),
        (11, 9, 17),   # lightning step left
        (12, 9, 18),   # lightning cross-jag
        (13, 11, 19),  # lightning step right
        (14, 11, 19),
        (15, 10, 18),
        (16, 10, 18),
        (17, 10, 18),
    ]
    for ny, nxl, nxr in neck_gold_rows:
        put(img, nxl, ny, yellow[0])
        put(img, nxl + 1, ny, yellow[5] if ny in (11, 12) else yellow[4])
        for gx in range(nxl + 2, nxr - 1):
            put(img, gx, ny, yellow[3])
        put(img, nxr - 1, ny, yellow[4] if ny in (12, 13) else yellow[2])
        put(img, nxr, ny, yellow[0])

    # Straight dark ebony fingerboard down the center (y=7..26)
    for fy in range(7, 15):
        put(img, 12, fy, kuro[1])
        put(img, 13, fy, kuro[2])
        put(img, 14, fy, kuro[1])
        put(img, 15, fy, kuro[1])
        put(img, 16, fy, kuro[0])
    for fy in range(15, 27):
        put(img, 11, fy, kuro[1])
        hline(img, 12, 16, fy, kuro[0] if fy == 26 else kuro[1])
        put(img, 17, fy, kuro[0])
    # Nut bar at top of fingerboard
    hline(img, 12, 16, 7, cream[4])

    # 8. Maple bridge in 3/4 view (y=30..32) + cast shadow
    hline(img, 11, 17, 30, cream[5])  # visible top plane of bridge
    put(img, 10, 31, cream[0])
    hline(img, 11, 17, 31, cream[3])  # front face of bridge
    put(img, 18, 31, cream[0])
    # Bridge feet & central carved arch
    put(img, 10, 32, cream[0])
    put(img, 11, 32, cream[2])
    hline(img, 12, 16, 32, navy[0])   # bridge cast shadow on blue body
    put(img, 17, 32, cream[1])
    put(img, 18, 32, cream[0])

    # 9. Ebony tailpiece & steel endpin (y=36..45)
    hline(img, 12, 16, 36, kuro[3])
    for ty in (37, 38):
        put(img, 12, ty, kuro[0])
        put(img, 13, ty, kuro[2])
        put(img, 14, ty, kuro[1])
        put(img, 15, ty, kuro[1])
        put(img, 16, ty, kuro[0])
    for ty in (39, 40):
        put(img, 13, ty, kuro[0])
        put(img, 14, ty, kuro[2])
        put(img, 15, ty, kuro[0])
    hline(img, 13, 15, 41, kuro[0])
    put(img, 14, 36, yellow[4])

    # Steel endpin resting in floor stand socket
    for ey in range(42, 46):
        put(img, 14, ey, steel[5])
    put(img, 13, 42, steel[0])
    put(img, 15, 42, steel[0])

    # 10. Four crisp taut vertical strings (fanning from pegbox nut to bridge & tailpiece)
    for sy in range(4, 15):
        # Upper neck: 4 distinct strings in alternating silver/warm-gut tones
        put(img, 12, sy, cool[5])
        put(img, 13, sy, cream[4])
        put(img, 15, sy, cool[5])
        put(img, 16, sy, cream[4])
    for sy in range(15, 36):
        # Lower fingerboard & over body/bridge: 1px dark gap between all 4 strings!
        s_bright = cool[5] if sy != 30 else white[6]
        s_warm = cream[5] if sy != 30 else white[6]
        put(img, 11, sy, s_bright)
        put(img, 13, sy, s_warm)
        put(img, 15, sy, s_bright)
        put(img, 17, sy, s_warm)

    # 11. Front of short forked stand cradling lower bout (y=36..45)
    # Front elliptical steel base ring on the ground
    hline(img, 6, 25, 44, steel[4])
    hline(img, 8, 16, 44, steel[5])
    hline(img, 6, 25, 45, steel[0])
    hline(img, 13, 15, 44, steel[6])  # center endpin socket highlight

    # Left angled stand fork & red padded U-cradle
    for sx, sy, sc in [
        (5, 44, steel[4]), (5, 43, steel[4]), (4, 43, steel[0]),
        (4, 42, steel[4]), (3, 42, steel[0]), (5, 42, steel[1]),
        (4, 41, steel[5]), (3, 41, steel[0]), (5, 41, steel[0]),
        (3, 40, steel[5]), (2, 40, steel[0]), (4, 40, steel[1]),
        (3, 39, steel[5]), (2, 39, steel[0]), (4, 39, steel[0]),
    ]:
        put(img, sx, sy, sc)
    # Left padded fork tips (low on lower bout at y=36..38)
    for bx, by, bc in [
        (2, 38, brick[0]), (3, 38, brick[3]), (4, 38, brick[4]), (5, 38, brick[0]),
        (2, 37, brick[0]), (3, 37, brick[4]), (5, 37, brick[3]), (6, 37, brick[0]),
        (3, 36, brick[0]), (5, 36, brick[0]),
    ]:
        put(img, bx, by, bc)

    # Right angled stand fork & red padded U-cradle
    for sx, sy, sc in [
        (26, 44, steel[2]), (26, 43, steel[3]), (27, 43, steel[0]),
        (27, 42, steel[3]), (28, 42, steel[0]), (26, 42, steel[0]),
        (27, 41, steel[3]), (28, 41, steel[0]), (26, 41, steel[0]),
        (28, 40, steel[4]), (29, 40, steel[0]), (27, 40, steel[1]),
        (28, 39, steel[4]), (29, 39, steel[0]), (27, 39, steel[0]),
    ]:
        put(img, sx, sy, sc)
    for bx, by, bc in [
        (26, 38, brick[0]), (27, 38, brick[3]), (28, 38, brick[2]), (29, 38, brick[0]),
        (25, 37, brick[0]), (26, 37, brick[3]), (28, 37, brick[3]), (29, 37, brick[0]),
        (26, 36, brick[0]), (28, 36, brick[0]),
    ]:
        put(img, bx, by, bc)

    return img


def draw_quill_tail_kite():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    concrete = PAL["concrete"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]

    # Diamond kite scanlines (foreshortened 3/4 ground perspective: cx=9, width=17, height=19)
    kite_spans = {
        1: (9, 9),
        2: (8, 10),
        3: (7, 11),
        4: (5, 13),
        5: (4, 14),
        6: (3, 15),
        7: (2, 16),
        8: (1, 17),
        9: (2, 16),
        10: (3, 15),
        11: (3, 15),
        12: (4, 14),
        13: (5, 13),
        14: (5, 13),
        15: (6, 12),
        16: (7, 11),
        17: (8, 10),
        18: (8, 10),
        19: (9, 9),
    }

    # Long curving tail string path from bottom of kite (9, 20) to quill feather top (21, 14)
    tail_string = [
        (9, 21), (8, 22), (7, 23), (7, 24), (7, 25), (7, 26),
        (8, 27), (9, 28), (10, 29), (11, 29), (12, 29), (13, 28),
        (14, 27), (15, 26), (15, 25), (16, 24), (16, 23), (16, 22),
        (17, 21), (17, 20), (17, 19), (18, 18), (18, 17), (19, 16),
        (20, 15), (21, 14),
    ]

    # 1. Ground contact shadows under kite, tail string, and quill feather
    for y, (xl, xr) in kite_spans.items():
        if y >= 7:
            hline(img, xl + 1, xr + 1, y + 2, asphalt[0])
            hline(img, xl, xr, y + 1, ink[0])

    for sx, sy in tail_string:
        put(img, sx, sy + 1, asphalt[0])

    # Feather & nib contact shadow (bottom-right)
    feather_shadow = [
        (21, 17), (21, 18), (21, 19), (21, 20), (22, 21), (22, 22),
        (23, 23), (24, 24), (25, 25), (26, 26), (26, 27), (27, 28),
        (28, 29), (29, 30),
    ]
    for fx, fy in feather_shadow:
        put(img, fx, fy, asphalt[0])

    # 2. 3/4 Front-bottom depth rim of the purple kite sail (1px raised cloth thickness)
    for y in range(8, 20):
        xl, xr = kite_spans[y]
        put(img, xl, y + 1, ink[1])
        put(img, xr, y + 1, ink[0])
        if xl + 1 <= xr - 1 and y >= 15:
            hline(img, xl + 1, xr - 1, y + 1, ink[0])

    # 3. Violet / purple diamond kite sail with 4 shaded harlequin quadrants
    for y, (xl, xr) in kite_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (x == xl or x == xr or y == 1 or y == 19)
            is_inner_trim = (x == xl + 2 or x == xr - 2) and (3 <= y <= 16)
            if is_edge:
                # Top-left edge slightly softer dark violet, lower-right deepest ink[0]
                put(img, x, y, ink[1] if (x <= 9 and y <= 8) else ink[0])
            else:
                # Bowed spar division at y_spar (slightly arched upward in 3/4 view)
                y_spar = 7 if 5 <= x <= 13 else 8
                if x < 9 and y < y_spar:
                    # Top-left lit facet
                    c = pink[3] if (x == xl + 1 and y <= 6) else (pink[2] if is_inner_trim else white[0])
                    if x >= 6 and y >= 5 and not is_inner_trim:
                        c = pink[2]
                elif x > 9 and y < y_spar:
                    # Top-right facet
                    c = white[0] if is_inner_trim else concrete[1]
                    if x >= xr - 2 and not is_inner_trim:
                        c = ink[2]
                elif x < 9 and y >= y_spar:
                    # Bottom-left warm plum-purple facet
                    c = pink[2] if is_inner_trim else (pink[1] if (x + y) % 3 != 0 else rooftile[1])
                    if x == xl + 1 and y <= 13:
                        c = pink[2]
                else:
                    # Bottom-right shaded deep violet facet
                    c = concrete[1] if is_inner_trim else (rooftile[1] if x <= 12 and y <= 12 else ink[2])
                    if x == xr - 1 or y >= 16:
                        c = ink[1]
                put(img, x, y, c)

    # 4. Cross of thin wooden sticks framing & crossing the kite (protruding 1px at all 4 vertices)
    # Subtle 1px drop-shadow beside the cross-sticks on the purple cloth
    for y in range(2, 19):
        if 10 <= kite_spans[y][1] - 1:
            put(img, 10, y, ink[1])
    for x in range(2, 17):
        ys = 7 if 5 <= x <= 13 else 8
        if kite_spans.get(ys + 1, (99, -1))[0] < x < kite_spans.get(ys + 1, (99, -1))[1]:
            put(img, x, ys + 1, ink[1])

    # Vertical wooden spine stick (x=9, y=0..20)
    put(img, 9, 0, cedar[1])
    for y in range(1, 20):
        put(img, 9, y, cedar[5] if y <= 7 else (cedar[4] if y <= 14 else cedar[3]))
    put(img, 9, 20, cedar[2])

    # Horizontal gently bowed cross-stick (x=0..18, y=8 at ends, y=7 across center)
    put(img, 0, 8, cedar[1])
    for x in range(1, 18):
        ys = 7 if 5 <= x <= 13 else 8
        put(img, x, ys, cedar[5] if x <= 8 else (cedar[4] if x <= 13 else cedar[3]))
    put(img, 18, 8, cedar[1])

    # Center twine cross-lashing knot & tiny corner ties
    put(img, 9, 7, cream[6])
    put(img, 9, 8, cream[4])
    for tx, ty in [(9, 1), (1, 8), (17, 8), (9, 19)]:
        put(img, tx, ty, cream[4])

    # 5. Long curving tail string + two small violet tail bows
    for i, (sx, sy) in enumerate(tail_string):
        put(img, sx, sy, cream[5] if i % 3 != 2 else cream[3])

    # Small purple ribbon bow 1 at (7, 25)
    put(img, 5, 24, ink[0])
    put(img, 6, 24, pink[2])
    put(img, 6, 25, rooftile[1])
    put(img, 7, 25, pink[3])
    put(img, 8, 25, pink[2])
    put(img, 8, 26, rooftile[1])
    put(img, 9, 26, ink[0])

    # Small purple ribbon bow 2 at (12, 29)
    put(img, 11, 28, pink[2])
    put(img, 12, 28, rooftile[1])
    put(img, 12, 29, pink[3])
    put(img, 12, 30, pink[2])
    put(img, 13, 30, ink[0])

    # 6. Broad white quill feather (x=20..30, y=12..25) tapering into glossy black nib (y=26..30)
    # Scanlines for the white feather plume with V-notches at y=18 (right) and y=20 (left)
    feather_rows = [
        (12, 22, 25, 22),
        (13, 21, 26, 22),
        (14, 21, 27, 22),
        (15, 21, 28, 23),
        (16, 21, 29, 23),
        (17, 21, 29, 24),
        (18, 21, 27, 24),  # crisp V-notch split in upper-right feather barbs!
        (19, 21, 29, 25),
        (20, 23, 29, 25),  # crisp barb notch on lower-left vane!
        (21, 22, 29, 26),
        (22, 23, 29, 26),
        (23, 24, 29, 26),
        (24, 25, 28, 27),
        (25, 26, 28, 27),
    ]

    for fy, fxl, fxr, shaft_x in feather_rows:
        for fx in range(fxl, fxr + 1):
            if fx == fxl:
                # Shaded lower-left feather edge
                put(img, fx, fy, cool[0] if fy >= 19 else white[0])
            elif fx == fxr or fy == 12:
                # Lit upper-right feather outline
                put(img, fx, fy, white[0])
            elif fx == shaft_x:
                # Bright white central rachis spine
                put(img, fx, fy, white[6])
            elif fx > shaft_x:
                # Upper-right lit feather vane with diagonal barb texture
                if (fx + fy) % 3 == 0 and fx < fxr - 1:
                    put(img, fx, fy, white[4])
                else:
                    put(img, fx, fy, white[6] if fy <= 17 else white[5])
            else:
                # Lower-left 3/4 shaded feather vane
                if fx == fxl + 1:
                    put(img, fx, fy, white[2])
                else:
                    put(img, fx, fy, white[4] if (fx + fy) % 2 == 0 else white[3])

    # Small golden quill ferrule collar at (27..28, 25) before the black nib
    put(img, 26, 25, yellow[0])
    put(img, 27, 25, yellow[5])
    put(img, 28, 25, yellow[3])

    # 7. Glossy black fountain-pen nib at the tip (x=26..30, y=26..30)
    nib_pixels = [
        # y=26: nib base & bright specular sheen
        (26, 26, kuro[0]), (27, 26, steel[5]), (28, 26, kuro[2]), (29, 26, kuro[0]),
        # y=27: flared diamond nib shoulders + crisp white-silver gloss highlight
        (26, 27, kuro[0]), (27, 27, kuro[1]), (28, 27, steel[6]), (29, 27, kuro[2]), (30, 27, kuro[0]),
        # y=28: tapering nib tines & central ink breather slit
        (27, 28, kuro[0]), (28, 28, kuro[2]), (29, 28, kuro[0]), (30, 28, kuro[1]),
        # y=29: sharp tapered nib point
        (28, 29, kuro[0]), (29, 29, steel[4]), (30, 29, kuro[0]),
        # y=30: razor writing tip
        (29, 30, kuro[0]), (30, 30, kuro[0]),
    ]
    for nx, ny, nc in nib_pixels:
        put(img, nx, ny, nc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-thundercloud-bass", (32, 48), draw_thundercloud_bass()),
        ("fa-quill-tail-kite", (32, 32), draw_quill_tail_kite()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()