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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_split_anvil():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]

    # 1. Ground contact shadows (opaque dark ramp shade)
    hspan(img, 28, 3, 21, ink[0])
    hspan(img, 29, 4, 21, ink[0])
    hspan(img, 28, 25, 29, ink[0])
    hspan(img, 29, 18, 28, ink[0])
    hspan(img, 30, 19, 25, ink[0])

    # 2. Cylindrical wooden anvil stump front bark face (y=15..28)
    for y in range(15, 28):
        xl, xr = (2, 22) if y >= 26 else (3, 21)
        put(img, xl, y, wood[0])
        put(img, xr, y, wood[0])
        for x in range(xl + 1, xr):
            if x <= 4:
                c = wood[3]
            elif x <= 6:
                c = wood[5]
            elif x <= 9:
                c = wood[4]
            elif x <= 13:
                c = wood[3]
            elif x <= 17:
                c = wood[2]
            else:
                c = wood[1]
            put(img, x, y, c)

    # Bark grain highlights, vertical furrows, and organic root bottom outline
    for y in (18, 19, 24, 25):
        put(img, 6, y, wood[6])
    for y in range(18, 27):
        put(img, 8, y, wood[3])
        put(img, 11, y, wood[1])
        put(img, 10, y, wood[4])
    for y in range(17, 26):
        put(img, 15, y, wood[1])
        put(img, 18, y, wood[0])

    # Root flare bottom contour
    for x in (2, 8, 16, 22):
        put(img, x, 27, wood[0])
    hspan(img, 28, 3, 7, wood[0])
    hspan(img, 28, 9, 15, wood[0])
    hspan(img, 28, 17, 21, wood[0])

    # Forged iron hoop band wrapping around the cylindrical stump
    for x in range(4, 21):
        yb = 20 if (x <= 6 or x >= 18) else 21
        if x <= 8:
            top_c, bot_c = steel[4], kuro[3]
        elif x <= 14:
            top_c, bot_c = kuro[4], kuro[2]
        else:
            top_c, bot_c = kuro[2], kuro[1]
        put(img, x, yb, top_c)
        put(img, x, yb + 1, bot_c)
        put(img, x, yb + 2, wood[0])
    put(img, 3, 20, kuro[0])
    put(img, 3, 21, kuro[0])
    put(img, 21, 20, kuro[0])
    put(img, 21, 21, kuro[0])
    put(img, 6, 20, steel[5])   # left rivet
    put(img, 14, 21, steel[5])  # center-right rivet

    # 3. Cut end-grain top plane of the wooden stump (3/4 oval y=11..17)
    top_spans = {
        11: (7, 17),
        12: (5, 19),
        13: (4, 20),
        14: (3, 21),
        15: (3, 21),
        16: (4, 20),
        17: (6, 18),
    }
    for y, (x0, x1) in top_spans.items():
        if y == 11:
            hspan(img, y, x0, x1, cedar[0])
        elif y == 17:
            hspan(img, y, x0, x1, cedar[1])
        else:
            put(img, x0, y, cedar[0] if y <= 15 else cedar[1])
            put(img, x1, y, cedar[0] if y <= 15 else cedar[1])
            for x in range(x0 + 1, x1):
                if x == x0 + 1 or x == x1 - 1 or y == 16:
                    c = cedar[4]
                elif x <= 10 and y <= 15:
                    c = cedar[6]
                elif x <= 16:
                    c = cedar[5]
                else:
                    c = cedar[4]
                put(img, x, y, c)

    # Tree ring accent & anvil cast shadow on right side of stump top
    hspan(img, 16, 7, 15, cedar[3])
    hspan(img, 14, 17, 20, cedar[2])
    hspan(img, 15, 16, 20, cedar[2])
    hspan(img, 16, 15, 19, cedar[1])

    # 4. Squat black-iron anvil with four flared corner feet on the stump
    # Back-left and back-right flared mounting feet peeking behind waist
    hspan(img, 12, 6, 8, kuro[0])
    put(img, 6, 13, kuro[0])
    hspan(img, 13, 7, 8, kuro[3])
    hspan(img, 12, 16, 18, kuro[0])
    hspan(img, 13, 16, 17, kuro[2])
    put(img, 18, 13, kuro[0])

    # Heel overhang, concave squat waist, and flared base
    # y=8 (directly under top working face)
    put(img, 2, 8, kuro[0])
    hspan(img, 8, 3, 6, kuro[3])
    hspan(img, 8, 7, 14, kuro[2])
    hspan(img, 8, 15, 18, kuro[1])

    # y=9 (heel tapers toward waist)
    hspan(img, 9, 3, 5, kuro[0])
    hspan(img, 9, 6, 9, kuro[4])
    hspan(img, 9, 10, 14, kuro[3])
    hspan(img, 9, 15, 18, kuro[1])

    # y=10 (upper waist)
    hspan(img, 10, 6, 7, kuro[0])
    hspan(img, 10, 8, 10, kuro[4])
    hspan(img, 10, 11, 14, kuro[3])
    hspan(img, 10, 15, 17, kuro[2])
    put(img, 18, 10, kuro[1])
    put(img, 19, 10, kuro[0])

    # y=11..12 (squat solid waist)
    for y in (11, 12):
        put(img, 7, y, kuro[0])
        hspan(img, y, 8, 10, kuro[4])
        hspan(img, y, 11, 14, kuro[3])
        hspan(img, y, 15, 17, kuro[2] if y == 11 else kuro[1])
        put(img, 18, y, kuro[0])

    # y=13 (base flare above front feet)
    put(img, 6, 13, kuro[0])
    hspan(img, 13, 7, 10, kuro[5])
    hspan(img, 13, 11, 14, kuro[3])
    hspan(img, 13, 15, 18, kuro[2])
    put(img, 19, 13, kuro[0])

    # y=14 (flared front-left and front-right feet upper bevel)
    put(img, 5, 14, kuro[0])
    hspan(img, 14, 6, 9, kuro[5])
    hspan(img, 14, 10, 11, kuro[3])
    hspan(img, 14, 12, 15, kuro[2])
    hspan(img, 14, 16, 19, kuro[3])
    put(img, 20, 14, kuro[0])

    # y=15..16 (two wide front flared feet bolted to stump + shallow 1px center arch)
    put(img, 5, 15, kuro[0])
    hspan(img, 15, 6, 8, kuro[4])
    put(img, 7, 15, steel[5])   # mounting spike head
    put(img, 9, 15, kuro[3])
    put(img, 10, 15, kuro[0])
    hspan(img, 15, 11, 14, kuro[0])  # shallow arch top
    hspan(img, 16, 11, 14, cedar[2])  # shadowed wood visible under shallow arch
    put(img, 15, 15, kuro[0])
    hspan(img, 15, 16, 17, kuro[2])
    put(img, 18, 15, steel[4])  # mounting spike head
    put(img, 19, 15, kuro[1])
    put(img, 20, 15, kuro[0])
    hspan(img, 16, 5, 10, kuro[0])
    hspan(img, 16, 15, 20, kuro[0])

    # 5. Bright flat steel top working face (3/4 view, y=2..7) + jagged right break
    hspan(img, 2, 3, 19, kuro[0])

    # y=3
    put(img, 2, 3, kuro[0])
    hspan(img, 3, 3, 14, steel[6])
    hspan(img, 3, 15, 18, steel[5])
    put(img, 19, 3, steel[6])
    put(img, 20, 3, kuro[0])

    # y=4
    put(img, 2, 4, kuro[0])
    hspan(img, 4, 3, 12, steel[5])
    put(img, 4, 4, kuro[1])  # pritchel hole near heel
    hspan(img, 4, 13, 19, steel[4])
    put(img, 20, 4, steel[6])  # jagged upper tooth
    put(img, 21, 4, kuro[0])

    # y=5
    put(img, 2, 5, kuro[0])
    hspan(img, 5, 3, 5, steel[5])
    put(img, 6, 5, kuro[0])  # hardy hole (2x2)
    put(img, 7, 5, kuro[0])
    hspan(img, 5, 8, 15, steel[5])
    put(img, 12, 5, steel[4])
    hspan(img, 5, 16, 17, steel[4])
    put(img, 18, 5, steel[6])  # jagged inward notch ridge
    put(img, 19, 5, steel[3])
    put(img, 20, 5, steel[2])
    put(img, 21, 5, kuro[0])

    # y=6
    put(img, 2, 6, kuro[0])
    hspan(img, 6, 3, 5, steel[5])
    put(img, 6, 6, kuro[1])  # hardy hole lower row
    put(img, 7, 6, steel[2])
    put(img, 8, 6, steel[6])  # hole rim catchlight
    hspan(img, 6, 9, 17, steel[4])
    hspan(img, 6, 18, 20, steel[6])  # sharp lower jagged tooth
    put(img, 21, 6, steel[3])
    put(img, 22, 6, kuro[0])

    # y=7 (bright front bevel edge of top working face)
    put(img, 2, 7, kuro[0])
    hspan(img, 7, 3, 15, steel[6])
    hspan(img, 7, 16, 18, steel[5])
    put(img, 19, 7, steel[6])
    put(img, 20, 7, steel[4])
    put(img, 21, 7, steel[2])
    put(img, 22, 7, kuro[0])

    # Exposed rough gray fractured iron cross-section on broken right shoulder (y=8..9)
    put(img, 19, 8, steel[4])
    put(img, 20, 8, steel[2])
    put(img, 21, 8, kuro[0])
    put(img, 19, 9, steel[3])
    put(img, 20, 9, kuro[0])

    # 6. Detached snapped-off pointed conical horn on ground beside front-right foot
    # Jagged fractured base on left of detached horn (x=17..20, y=22..28)
    for px, py in [(18, 22), (17, 23), (18, 24), (17, 25), (17, 26), (18, 27), (19, 28)]:
        put(img, px, py, kuro[0])
    fracture_pixels = [
        (19, 23, steel[5]), (20, 23, steel[4]),
        (18, 23, steel[6]), (19, 24, steel[3]), (20, 24, steel[5]),
        (18, 25, steel[5]), (19, 25, steel[4]), (20, 25, steel[2]),
        (18, 26, steel[3]), (19, 26, steel[2]), (20, 26, steel[3]),
        (19, 27, steel[2]), (20, 27, steel[2]),
    ]
    for px, py, col in fracture_pixels:
        put(img, px, py, col)

    # Conical dark iron horn body tapering rightward to a sharp point at x=30
    hspan(img, 22, 19, 22, kuro[0])
    hspan(img, 23, 23, 25, kuro[0])
    hspan(img, 24, 26, 28, kuro[0])
    hspan(img, 25, 29, 30, kuro[0])

    hspan(img, 29, 20, 24, kuro[0])
    hspan(img, 28, 25, 27, kuro[0])
    hspan(img, 27, 28, 29, kuro[0])
    put(img, 30, 26, kuro[0])

    # Conical interior shading with top-left specular ridge tapering to tip
    for x in (21, 22):
        put(img, x, 23, kuro[5])
        put(img, x, 24, steel[5])
        put(img, x, 25, kuro[4])
        put(img, x, 26, kuro[3])
        put(img, x, 27, kuro[2])
        put(img, x, 28, kuro[1])

    for x in (23, 24):
        put(img, x, 24, steel[5])
        put(img, x, 25, kuro[4])
        put(img, x, 26, kuro[3])
        put(img, x, 27, kuro[2])
        put(img, x, 28, kuro[1])

    put(img, 25, 24, kuro[6])
    put(img, 25, 25, kuro[4])
    put(img, 25, 26, kuro[3])
    put(img, 25, 27, kuro[1])

    for x in (26, 27):
        put(img, x, 25, steel[5] if x == 26 else kuro[5])
        put(img, x, 26, kuro[3])
        put(img, x, 27, kuro[1])

    put(img, 28, 25, kuro[5])
    put(img, 28, 26, kuro[2])
    put(img, 29, 26, steel[5])  # sharp tip highlight

    # Tiny broken iron chip on ground below fracture
    put(img, 15, 28, steel[4])
    put(img, 16, 28, kuro[0])
    put(img, 15, 29, kuro[0])
    put(img, 16, 29, ink[0])

    return img


def draw_forge_mitten_press():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    concrete = PAL["concrete"]

    # 1. Ground contact shadows under cuffs and rounded mitten tips
    hspan(img, 10, 2, 5, ink[0])
    hspan(img, 10, 26, 29, ink[0])
    hspan(img, 14, 8, 9, ink[0])
    put(img, 14, 14, ink[0])
    hspan(img, 15, 10, 14, ink[0])
    put(img, 17, 14, ink[0])
    hspan(img, 14, 22, 23, ink[0])
    hspan(img, 15, 18, 22, ink[0])

    # 2. Left broad russet leather forge mitt (cuff sticking out left, opposing thumb, rounded tip)
    # Opposing left thumb (x=5..9, y=1..4)
    hspan(img, 1, 6, 8, cha[0])
    put(img, 5, 2, cha[0])
    put(img, 6, 2, cha[6])
    put(img, 7, 2, cha[5])
    put(img, 8, 2, cha[4])
    put(img, 9, 2, cha[0])
    put(img, 5, 3, cha[0])
    hspan(img, 3, 6, 7, cha[4])
    put(img, 8, 3, cha[3])
    put(img, 9, 3, cha[0])
    put(img, 6, 4, cha[0])
    hspan(img, 4, 7, 8, cha[3])
    put(img, 9, 4, cha[2])
    put(img, 10, 4, cha[0])

    # Flared left gauntlet cuff with pale trim & hollow cuff opening (x=1..6, y=3..9)
    hspan(img, 3, 2, 4, cha[0])
    put(img, 1, 4, cha[0])
    put(img, 2, 4, cream[5])
    put(img, 3, 4, cream[4])
    hspan(img, 4, 4, 5, cha[5])
    put(img, 6, 4, cha[0])

    put(img, 1, 5, cream[0])
    put(img, 2, 5, cha[0])     # hollow cuff interior
    put(img, 3, 5, cream[4])
    hspan(img, 5, 4, 5, cha[5])
    put(img, 6, 5, cha[6])     # wrist stitch dot

    put(img, 1, 6, cream[0])
    put(img, 2, 6, cha[0])     # hollow cuff interior
    put(img, 3, 6, cream[3])
    hspan(img, 6, 4, 5, cha[4])
    put(img, 6, 6, cha[2])     # wrist gather crease

    put(img, 1, 7, cream[0])
    put(img, 2, 7, cha[1])     # hollow cuff interior
    put(img, 3, 7, cream[3])
    hspan(img, 7, 4, 5, cha[3])
    put(img, 6, 7, cha[6])     # wrist stitch dot

    put(img, 1, 8, cha[0])
    hspan(img, 8, 2, 3, cream[2])
    hspan(img, 8, 4, 5, cha[2])
    put(img, 6, 8, cha[1])
    hspan(img, 9, 2, 5, cha[0])

    # Left palm passing under stone & broad rounded russet mitten tip (x=6..15, y=5..14)
    for y in range(5, 9):
        hspan(img, y, 7, 9, cha[5] if y <= 6 else cha[4])
        put(img, 10, y, cha[2])  # compression crease next to stone

    put(img, 6, 9, cha[0])
    hspan(img, 9, 7, 9, cha[4])
    put(img, 10, 9, cha[2])
    hspan(img, 9, 11, 14, cha[1])
    put(img, 15, 9, cha[0])

    put(img, 6, 10, cha[0])
    hspan(img, 10, 7, 9, cha[4])
    hspan(img, 10, 10, 14, cha[2])  # pressed shadow under stone front
    put(img, 15, 10, cha[0])

    put(img, 7, 11, cha[0])
    hspan(img, 11, 8, 9, cha[5])
    hspan(img, 11, 10, 11, cha[6])  # rounded leather crown highlight
    hspan(img, 11, 12, 13, cha[4])
    put(img, 14, 11, cha[3])
    put(img, 15, 11, cha[0])

    put(img, 8, 12, cha[0])
    hspan(img, 12, 9, 11, cha[4])
    hspan(img, 12, 12, 13, cha[3])
    put(img, 14, 12, cha[2])
    put(img, 15, 12, cha[0])

    put(img, 9, 13, cha[0])
    hspan(img, 13, 10, 11, cha[3])
    hspan(img, 13, 12, 13, cha[2])
    put(img, 14, 13, cha[0])

    hspan(img, 14, 10, 13, cha[0])

    # 3. Right broad russet leather forge mitt (cuff sticking out right, opposing thumb, rounded tip)
    # Opposing right thumb (x=22..26, y=1..4)
    hspan(img, 1, 23, 25, cha[0])
    put(img, 22, 2, cha[0])
    put(img, 23, 2, cha[5])
    put(img, 24, 2, cha[4])
    put(img, 25, 2, cha[3])
    put(img, 26, 2, cha[0])
    put(img, 22, 3, cha[0])
    put(img, 23, 3, cha[4])
    put(img, 24, 3, cha[3])
    put(img, 25, 3, cha[2])
    put(img, 26, 3, cha[0])
    put(img, 21, 4, cha[0])
    put(img, 22, 4, cha[2])
    hspan(img, 4, 23, 24, cha[3])
    put(img, 25, 4, cha[0])

    # Flared right gauntlet cuff sticking out on right side (x=25..30, y=3..9)
    hspan(img, 3, 27, 29, cha[0])
    put(img, 25, 4, cha[0])
    hspan(img, 4, 26, 27, cha[4])
    put(img, 28, 4, cream[4])
    put(img, 29, 4, cream[3])
    put(img, 30, 4, cha[0])

    put(img, 25, 5, cha[5])     # wrist stitch dot
    hspan(img, 5, 26, 27, cha[4])
    put(img, 28, 5, cream[4])
    put(img, 29, 5, cha[0])     # hollow cuff interior
    put(img, 30, 5, cream[0])

    put(img, 25, 6, cha[2])     # wrist gather crease
    hspan(img, 6, 26, 27, cha[3])
    put(img, 28, 6, cream[3])
    put(img, 29, 6, cha[0])     # hollow cuff interior
    put(img, 30, 6, cream[0])

    put(img, 25, 7, cha[5])     # wrist stitch dot
    hspan(img, 7, 26, 27, cha[2])
    put(img, 28, 7, cream[2])
    put(img, 29, 7, cha[1])     # hollow cuff interior
    put(img, 30, 7, cream[0])

    put(img, 25, 8, cha[1])
    hspan(img, 8, 26, 27, cha[1])
    hspan(img, 8, 28, 29, cream[1])
    put(img, 30, 8, cha[0])
    hspan(img, 9, 26, 29, cha[0])

    # Right palm & broad rounded russet mitten tip (x=16..25, y=5..14)
    for y in range(5, 9):
        put(img, 21, y, cha[1])  # deeper right-side cast shadow from stone
        hspan(img, y, 22, 24, cha[4] if y <= 6 else cha[3])

    put(img, 16, 9, cha[0])
    hspan(img, 9, 17, 21, cha[1])
    hspan(img, 9, 22, 24, cha[3])
    put(img, 25, 9, cha[0])

    put(img, 16, 10, cha[0])
    hspan(img, 10, 17, 21, cha[1])
    hspan(img, 10, 22, 24, cha[3])
    put(img, 25, 10, cha[0])

    put(img, 16, 11, cha[0])
    put(img, 17, 11, cha[5])
    put(img, 18, 11, cha[6])    # subtle crown gleam
    hspan(img, 11, 19, 21, cha[4])
    hspan(img, 11, 22, 23, cha[3])
    put(img, 24, 11, cha[0])

    put(img, 16, 12, cha[0])
    hspan(img, 12, 17, 19, cha[4])
    hspan(img, 12, 20, 21, cha[3])
    put(img, 22, 12, cha[2])
    put(img, 23, 12, cha[0])

    put(img, 17, 13, cha[0])
    hspan(img, 13, 18, 19, cha[3])
    hspan(img, 13, 20, 21, cha[2])
    put(img, 22, 13, cha[0])

    hspan(img, 14, 18, 21, cha[0])

    # 4. Heavy square gray stone block pressing down in strict 3/4 view (x=11..20, y=1..9)
    hspan(img, 1, 11, 20, concrete[0])
    hspan(img, 9, 11, 20, concrete[0])
    for y in range(1, 10):
        put(img, 11, y, concrete[0])
        put(img, 20, y, concrete[0])

    # Flat top plane of stone block (y=2..4)
    hspan(img, 2, 12, 14, concrete[6])
    hspan(img, 2, 15, 17, concrete[5])
    hspan(img, 2, 18, 19, concrete[4])

    put(img, 12, 3, concrete[6])
    hspan(img, 3, 13, 15, concrete[5])
    put(img, 16, 3, concrete[3])  # subtle stone surface pit
    hspan(img, 3, 17, 18, concrete[4])
    put(img, 19, 3, concrete[3])

    hspan(img, 4, 12, 16, concrete[5])  # crisp front-top bevel edge
    hspan(img, 4, 17, 18, concrete[4])
    put(img, 19, 4, concrete[3])

    # Shaded vertical front face of stone block (y=5..8)
    hspan(img, 5, 12, 14, concrete[3])
    hspan(img, 5, 15, 17, concrete[2])
    hspan(img, 5, 18, 19, concrete[1])

    hspan(img, 6, 12, 13, concrete[3])
    hspan(img, 6, 14, 16, concrete[2])
    hspan(img, 6, 17, 19, concrete[1])

    put(img, 12, 7, concrete[3])
    hspan(img, 7, 13, 15, concrete[2])
    hspan(img, 7, 16, 19, concrete[1])

    hspan(img, 8, 12, 13, concrete[2])
    hspan(img, 8, 14, 19, concrete[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-anvil", (32, 32), draw_split_anvil()),
        ("fa-forge-mitten-press", (32, 16), draw_forge_mitten_press()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()