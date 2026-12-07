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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, w, h, x, y, color)


def vline(px, w, h, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(px, w, h, x, y, color)


def fill_rect(px, w, h, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(px, w, h, x, y, color)


def draw_tilt_hammer():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    brass = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under the anvil bed and central fulcrum sill only
    hline(px, w, h, 3, 15, 29, asphalt[0])
    hline(px, w, h, 2, 16, 30, pave[0])
    hline(px, w, h, 4, 14, 30, asphalt[0])

    hline(px, w, h, 19, 33, 29, asphalt[0])
    hline(px, w, h, 18, 34, 30, pave[0])
    hline(px, w, h, 20, 32, 30, asphalt[0])

    # 2. Squat timber anvil bed / foundation stump (x=3..15, y=25..29)
    fill_rect(px, w, h, 3, 25, 15, 29, dwood[0])
    hline(px, w, h, 4, 11, 26, dwood[5])
    hline(px, w, h, 12, 14, 26, dwood[3])
    for x in range(4, 12):
        col = dwood[4] if x in (4, 5, 8, 10) else dwood[3]
        put(px, w, h, x, 27, col)
        put(px, w, h, x, 28, dwood[2] if x % 2 == 0 else dwood[3])
    for x in range(12, 15):
        put(px, w, h, x, 27, dwood[2] if x == 12 else dwood[1])
        put(px, w, h, x, 28, dwood[1])

    # 3. Squat striking block / forge anvil under hammer head (x=2..15, y=19..25)
    # Wide stepped iron base foot (y=24..25)
    hline(px, w, h, 4, 14, 24, steel[0])
    hline(px, w, h, 5, 7, 24, steel[4])
    hline(px, w, h, 8, 11, 24, steel[3])
    hline(px, w, h, 12, 13, 24, steel[1])

    hline(px, w, h, 4, 14, 25, steel[0])
    hline(px, w, h, 5, 7, 25, steel[2])
    hline(px, w, h, 8, 10, 25, kuro[0])  # Recessed arch between anvil feet
    hline(px, w, h, 11, 13, 25, steel[1])

    # Squat anvil waist (y=22..23)
    for y in (22, 23):
        put(px, w, h, 5, y, steel[0])
        put(px, w, h, 6, y, steel[3] if y == 23 else steel[2])
        hline(px, w, h, 7, 10, y, steel[2])
        hline(px, w, h, 11, 12, y, steel[1])
        put(px, w, h, 13, y, steel[0])

    # Anvil striking table & short left horn in 3/4 view (y=19..21)
    hline(px, w, h, 4, 14, 19, steel[0])
    put(px, w, h, 4, 19, steel[0])
    put(px, w, h, 5, 19, steel[5])
    hline(px, w, h, 6, 12, 19, steel[0])  # Contact crease under resting hammer head
    put(px, w, h, 13, 19, steel[4])
    put(px, w, h, 14, 19, steel[0])

    put(px, w, h, 3, 20, steel[0])
    hline(px, w, h, 4, 5, 20, steel[5])
    hline(px, w, h, 6, 8, 20, steel[4])
    hline(px, w, h, 9, 12, 20, steel[3])
    hline(px, w, h, 13, 14, 20, steel[2])
    put(px, w, h, 15, 20, steel[0])

    put(px, w, h, 2, 21, steel[0])
    put(px, w, h, 3, 21, steel[4])
    put(px, w, h, 4, 21, steel[2])
    hline(px, w, h, 5, 7, 21, steel[3])
    hline(px, w, h, 8, 12, 21, steel[2])
    hline(px, w, h, 13, 14, 21, steel[1])
    put(px, w, h, 15, 21, steel[0])
    hline(px, w, h, 3, 4, 22, steel[0])

    # 4. Far cheek of central pivot post (behind the oak beam, x=22..26, y=5..11)
    fill_rect(px, w, h, 22, 5, 26, 11, wood[0])
    hline(px, w, h, 23, 25, 6, cedar[4])  # 3/4 top plane of far post cheek
    hline(px, w, h, 23, 24, 7, wood[4])
    put(px, w, h, 25, 7, wood[2])
    for y in range(8, 11):
        put(px, w, h, 23, y, wood[3])
        put(px, w, h, 24, y, wood[2])
        put(px, w, h, 25, y, wood[1])

    # 5. Long tilted oak beam (helve) rising from hammer head (left) to raised tail (right)
    # Clean 4:1 pixel-art slope: y0 = 10 - (x - 14) // 4 for x=14..45
    random.seed(42)
    for x in range(14, 44):
        y0 = 10 - (x - 14) // 4
        # Outline top and bottom in wood[0]
        put(px, w, h, x, y0, wood[0])
        # Visible 3/4 top plane (3px tall)
        put(px, w, h, x, y0 + 1, cedar[5] if x < 36 else cedar[6])
        put(px, w, h, x, y0 + 2, wood[6] if (x % 5 != 0) else wood[5])
        put(px, w, h, x, y0 + 3, cedar[4])  # Front-top chamfer edge
        # Front face (4px tall) with oak grain
        put(px, w, h, x, y0 + 4, wood[4])
        grain = wood[2] if (x in (17, 18, 22, 31, 32, 36, 41)) else wood[3]
        put(px, w, h, x, y0 + 5, grain)
        put(px, w, h, x, y0 + 6, wood[3] if (x % 4 == 0) else wood[2])
        put(px, w, h, x, y0 + 7, wood[1])
        put(px, w, h, x, y0 + 8, wood[0])

    # 3/4 right end-grain face on raised beam tail (x=43..45, y=3..11)
    y_tail = 3
    fill_rect(px, w, h, 43, y_tail, 45, y_tail + 8, wood[0])
    put(px, w, h, 43, y_tail + 1, cedar[5])
    put(px, w, h, 44, y_tail + 1, cedar[4])
    put(px, w, h, 43, y_tail + 2, cedar[4])
    put(px, w, h, 44, y_tail + 2, wood[5])
    for dy in range(3, 8):
        put(px, w, h, 43, y_tail + dy, wood[4] if dy < 5 else wood[3])
        put(px, w, h, 44, y_tail + dy, wood[2] if dy != 5 else wood[1])

    # Forged iron tail-band around raised beam end (x=38..40)
    for x in range(38, 41):
        yb = 10 - (x - 14) // 4
        put(px, w, h, x, yb, steel[0])
        if x in (38, 40):
            for dy in range(1, 8):
                put(px, w, h, x, yb + dy, steel[1] if dy > 3 else steel[3])
        else:
            put(px, w, h, x, yb + 1, steel[5])
            put(px, w, h, x, yb + 2, steel[4])
            put(px, w, h, x, yb + 3, steel[5])
            put(px, w, h, x, yb + 4, steel[3])
            put(px, w, h, x, yb + 5, steel[2])
            put(px, w, h, x, yb + 6, steel[1])
            put(px, w, h, x, yb + 7, kuro[1])
        put(px, w, h, x, yb + 8, steel[0])

    # 6. Heavy square iron hammer head dipping from left end of beam onto anvil (x=5..14, y=8..19)
    # Stepped iron socket collar gripping beam on right side of head (x=14..15, y=9..18)
    vline(px, w, h, 15, 10, 18, steel[0])
    put(px, w, h, 14, 9, steel[0])
    put(px, w, h, 14, 10, steel[4])
    put(px, w, h, 14, 11, steel[3])
    vline(px, w, h, 14, 12, 17, steel[1])
    put(px, w, h, 14, 18, steel[0])

    # Main square hammer head block (x=5..13, y=8..19)
    fill_rect(px, w, h, 5, 8, 13, 19, steel[0])
    # 3/4 Top plane of iron hammer head (y=9..11, ~30% of head height)
    hline(px, w, h, 6, 9, 9, steel[6])
    hline(px, w, h, 10, 12, 9, steel[4])
    hline(px, w, h, 6, 10, 10, steel[5])
    hline(px, w, h, 11, 12, 10, steel[3])
    hline(px, w, h, 6, 10, 11, steel[4])
    hline(px, w, h, 11, 12, 11, steel[3])

    # Front face (x=6..10, y=12..18) & shaded right cheek (x=11..12, y=12..18)
    for y in range(12, 19):
        put(px, w, h, 6, y, steel[4] if y < 15 else steel[3])
        for x in range(7, 11):
            shade = steel[3] if (y == 12) else steel[2]
            if (x, y) in ((8, 14), (9, 16), (7, 17)):
                shade = kuro[2]
            if y == 18:
                shade = steel[1]
            put(px, w, h, x, y, shade)
        # Shaded right side plane of the square iron block
        put(px, w, h, 11, y, steel[1])
        put(px, w, h, 12, y, kuro[1] if y > 13 else steel[1])

    # Wedged oak beam nose protruding 2px out the front-left of the hammer eye (x=3..5, y=12..16)
    vline(px, w, h, 3, 13, 15, wood[0])
    put(px, w, h, 4, 12, wood[0])
    put(px, w, h, 4, 13, cedar[5])
    put(px, w, h, 5, 13, cedar[4])
    put(px, w, h, 4, 14, steel[4])  # Iron locking wedge driven into end grain
    put(px, w, h, 5, 14, wood[4])
    put(px, w, h, 4, 15, wood[2])
    put(px, w, h, 5, 15, wood[3])
    put(px, w, h, 4, 16, wood[0])
    put(px, w, h, 6, 12, wood[0])
    put(px, w, h, 6, 16, wood[0])

    # 7. Central pivot post timber sill, knee braces & near upright cheek (no boxes!)
    # Grounded horizontal timber sill sleeper (x=19..33, y=26..28)
    fill_rect(px, w, h, 19, 26, 33, 28, wood[0])
    hline(px, w, h, 20, 30, 26, wood[0])
    hline(px, w, h, 20, 30, 27, wood[5])
    put(px, w, h, 20, 27, cedar[5])
    hline(px, w, h, 31, 32, 27, wood[3])
    for x in range(20, 31):
        put(px, w, h, x, 28, wood[3] if x % 3 != 0 else wood[2])
    hline(px, w, h, 31, 32, 28, wood[1])
    hline(px, w, h, 19, 33, 29, asphalt[0])

    # Left and right diagonal timber knee braces (y=22..26)
    for i in range(4):
        # Left brace (x=21..23)
        bx = 21 + (i // 2)
        by = 26 - i
        put(px, w, h, bx - 1, by, wood[0])
        put(px, w, h, bx, by, wood[5] if i >= 2 else wood[4])
        put(px, w, h, bx + 1, by, wood[3])
        # Right brace (x=29..31)
        rx = 31 - (i // 2)
        ry = 26 - i
        put(px, w, h, rx - 1, ry, wood[3])
        put(px, w, h, rx, ry, wood[2])
        put(px, w, h, rx + 1, ry, wood[0])

    # Near upright post cheek straddling the front of the beam (x=24..28, y=7..28)
    fill_rect(px, w, h, 24, 7, 28, 27, wood[0])
    # 3/4 top cap of near cheek (y=8)
    put(px, w, h, 25, 8, cedar[5])
    put(px, w, h, 26, 8, wood[6])
    put(px, w, h, 27, 8, wood[4])
    # Front face (x=25..26) & shaded right cheek side (x=27)
    for y in range(9, 28):
        put(px, w, h, 25, y, wood[5] if y == 9 else wood[4])
        put(px, w, h, 26, y, wood[2] if y in (17, 18, 23, 24) else wood[3])
        put(px, w, h, 27, y, wood[1] if y > 15 else wood[2])

    # 8. Brass pivot trunnion bracket & gleaming pivot pin on the near cheek (x=23..29, y=11..15)
    fill_rect(px, w, h, 23, 11, 29, 15, brass[0])
    hline(px, w, h, 24, 27, 12, brass[4])
    put(px, w, h, 28, 12, brass[2])
    hline(px, w, h, 24, 27, 13, brass[3])
    put(px, w, h, 28, 13, brass[2])
    hline(px, w, h, 24, 28, 14, brass[1])
    # Raised central brass pivot pin boss & mounting bolts
    put(px, w, h, 24, 12, brass[4])
    put(px, w, h, 25, 12, brass[5])  # Specular brass highlight
    put(px, w, h, 26, 12, brass[5])
    put(px, w, h, 25, 13, brass[4])
    put(px, w, h, 26, 13, brass[3])
    put(px, w, h, 26, 14, brass[2])

    return img


def draw_charcoal_scuttle():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    S = PAL["steel"]
    R = PAL["red"]
    K = PAL["kuro"]
    I = PAL["ink"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    cmap = {
        ".": None,
        "a": A[0],
        "p": P[0],
        "S0": S[0],
        "S1": S[1],
        "S2": S[2],
        "S3": S[3],
        "S4": S[4],
        "S5": S[5],
        "S6": S[6],
        "R0": R[0],
        "R1": R[1],
        "R2": R[2],
        "R3": R[3],
        "R4": R[4],
        "R5": R[5],
        "K0": K[0],
        "K1": K[1],
        "K2": K[2],
        "K3": K[3],
        "K4": K[4],
        "I0": I[0],
    }

    # Wide slanted 3/4 red iron coal scuttle lying horizontally:
    # - Arching loop bail handle over back half (x=6..12, y=1..6) + rear tip grip (x=14..15, y=7..8)
    # - High sloping red hood & slanted iron cylinder body with flared foot (x=4..14, y=3..13)
    # - Wide open front-left scoop mouth full of angular faceted black charcoal lumps (x=3..9, y=5..11)
    # - Jutting bright worn steel front scoop lip (x=1..9, y=8..12) + spilled coal lump (x=1..2, y=13..14)
    rows = [
        [".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  "."],
        [".",  ".",  ".",  ".",  ".",  ".",  ".", "S0", "S4", "S5", "S3", "S0",  ".",  ".",  ".",  "."],
        [".",  ".",  ".",  ".",  ".",  ".", "S0", "S4", "S2",  ".", "S1", "S3", "S0",  ".",  ".",  "."],
        [".",  ".",  ".",  ".",  ".", "R0", "S0", "S3", "R4", "R4", "S0", "S3", "S0",  ".",  ".",  "."],
        [".",  ".",  ".", "R0", "R3", "R4", "R5", "R4", "R4", "R3", "S0", "S2", "S0", "R0",  ".",  "."],
        [".",  ".", "R0", "R4", "K0", "K2", "K3", "I0", "R4", "R3", "S0", "S5", "S0", "R2", "R0",  "."],
        [".", "R0", "R4", "K0", "K3", "K4", "K1", "K2", "K0", "R3", "R2", "S0", "R2", "R1", "R0",  "."],
        [".", "R0", "S4", "K1", "K2", "I0", "K3", "K4", "K1", "R0", "R3", "R2", "R2", "R1", "S2", "S0"],
        [".", "S0", "S5", "K0", "K3", "K1", "K0", "K2", "K3", "K0", "R3", "R2", "R1", "R1", "R0", "S0"],
        [".", "S0", "S5", "K2", "K4", "K1", "K3", "K1", "I0", "S4", "R0", "R2", "R1", "R0",  ".",  "."],
        [".", "S0", "S6", "S4", "K0", "K2", "K4", "K2", "S5", "S3", "R0", "R2", "R1", "R0",  ".",  "."],
        [".", "S0", "S4", "S6", "S5", "K0", "K2", "S6", "S5", "S2", "R0", "R2", "R1", "R0",  ".",  "."],
        [".",  ".", "S0", "S3", "S5", "S6", "S5", "S4", "S2", "S0", "R3", "R2", "R1", "R0",  ".",  "."],
        [".", "K0", "K3", "S0", "S0", "S1", "S1", "S0", "S0", "R0", "R1", "R1", "R0",  "p",  ".",  "."],
        [".", "K0", "K1",  "p",  "a",  "a",  "a",  "a",  "a",  "a",  "a",  "a",  "p",  ".",  ".",  "."],
        [".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  ".",  "."],
    ]

    for y, row in enumerate(rows):
        for x, token in enumerate(row):
            col = cmap[token]
            if col is not None:
                px[x, y] = col

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tilt-hammer", (48, 32), draw_tilt_hammer()),
        ("fa-charcoal-scuttle", (16, 16), draw_charcoal_scuttle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()