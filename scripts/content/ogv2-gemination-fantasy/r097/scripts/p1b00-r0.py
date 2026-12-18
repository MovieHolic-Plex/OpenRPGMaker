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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, col)


def draw_square_biscuit(img: Image.Image, x1: int, y1: int, x2: int, y2: int, right_edge: bool = False) -> None:
    w = PAL["wood"]
    fw = PAL["floorwood"]
    rect(img, x1, y1, x2, y2, w[0])
    # Top 3/4 thickness bevel
    hline(img, x1 + 1, x2 - 1, y1 + 1, fw[4])
    px(img, x1 + 1, y1 + 1, w[6])
    # Front square baked face
    inner_r = x2 - 2 if right_edge else x2 - 1
    rect(img, x1 + 1, y1 + 2, inner_r, y2 - 1, w[4])
    # Top-left toasted highlight and bottom-right shading
    hline(img, x1 + 1, inner_r - 1, y1 + 2, w[5])
    vline(img, x1 + 1, y1 + 2, y2 - 2, w[5])
    vline(img, inner_r, y1 + 3, y2 - 1, w[3])
    hline(img, x1 + 2, inner_r, y2 - 1, w[3])
    if right_edge:
        vline(img, x2 - 1, y1 + 1, y2 - 1, w[2])
    # Classic square hardtack docking pinholes (2x2 pattern)
    dx1, dx2 = x1 + 2, max(x1 + 2, inner_r - 1)
    dy1, dy2 = y1 + 3, min(y2 - 2, y1 + 6)
    for hx, hy in ((dx1, dy1), (dx2, dy1), (dx1, dy2), (dx2, dy2)):
        px(img, hx, hy, w[1])
        if hy + 1 < y2:
            px(img, hx, hy + 1, w[5])


def build_biscuit_satchel() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under flat satchel base & spread flap
    rect(img, 5, 22, 27, 24, pav[0])
    rect(img, 6, 21, 26, 23, ink[0])
    hline(img, 8, 22, 30, pav[0])
    rect(img, 7, 27, 23, 29, pav[0])
    hline(img, 8, 22, 29, ink[0])
    px(img, 6, 27, pav[0])
    px(img, 24, 27, pav[0])
    rect(img, 4, 23, 6, 24, pav[0])

    # 2. Curled leather shoulder strap tucked on the left side
    rect(img, 3, 15, 5, 23, ced[0])
    vline(img, 4, 15, 19, ced[5])
    vline(img, 4, 20, 22, ced[3])
    px(img, 5, 21, ced[2])
    px(img, 5, 22, ced[4])
    # Side D-ring mount
    rect(img, 5, 13, 6, 15, st[1])
    px(img, 5, 14, st[5])
    px(img, 6, 14, st[3])

    # 3. Open satchel back rim and deep dark interior cavity
    draw.polygon([(9, 7), (25, 7), (22, 11), (6, 11)], fill=dw[0], outline=ced[0])
    hline(img, 10, 24, 8, ced[4])
    # Lit left inner gusset rim
    px(img, 8, 8, ced[0])
    px(img, 9, 8, ced[6])
    px(img, 7, 9, ced[0])
    px(img, 8, 9, ced[6])
    px(img, 6, 10, ced[0])
    px(img, 7, 10, ced[5])
    rect(img, 8, 9, 23, 12, dw[0])
    hline(img, 9, 22, 9, dw[1])

    # 4. Three square brown biscuits rising clearly above the open rim
    draw_square_biscuit(img, 7, 4, 13, 12, right_edge=False)
    draw_square_biscuit(img, 17, 4, 24, 12, right_edge=True)
    draw_square_biscuit(img, 12, 2, 18, 12, right_edge=False)

    # 5. Right side leather gusset showing stiff flat-bottomed box structure
    for dx in range(5):
        x = 22 + dx
        top_y = 11 - (dx * 3) // 4
        bot_y = 22 - (dx * 3) // 4
        vline(img, x, top_y, bot_y, ced[0])
        if 0 < dx < 4:
            shade = ced[1] if dx == 2 else ced[2]
            vline(img, x, top_y + 1, bot_y - 1, shade)
            px(img, x, top_y + 1, ced[3])
    # Side D-ring hint on right gusset
    px(img, 24, 13, st[1])
    px(img, 24, 14, st[4])

    # 6. Stiff tan front leather body panel (y=11..22)
    rect(img, 6, 11, 22, 22, ced[0])
    # Stiff rolled top rim catching top-left light
    hline(img, 7, 16, 11, ced[6])
    hline(img, 17, 21, 11, ced[5])
    px(img, 6, 11, ced[0])
    px(img, 22, 11, ced[0])
    # Front leather face shading
    rect(img, 7, 12, 21, 20, ced[4])
    rect(img, 7, 12, 14, 16, ced[5])
    hline(img, 7, 21, 12, ced[3])  # rim under-crease
    rect(img, 17, 17, 21, 20, ced[3])
    hline(img, 7, 21, 20, ced[3])
    hline(img, 7, 21, 21, ced[1])  # bottom hinge crease
    # Saddle stitching on stiff front wall
    for sy in (14, 16, 18):
        px(img, 8, sy, ced[6])
        px(img, 20, sy, ced[5])
    # Front brass keeper post (where the buckle fastens when closed)
    rect(img, 13, 15, 15, 18, ced[2])
    px(img, 14, 16, yl[5])
    px(img, 14, 17, yl[2])

    # 7. Broad buckle flap spread flat on the ground in front (x=6..24, y=22..29)
    rect(img, 6, 22, 24, 27, ced[0])
    hline(img, 7, 23, 28, ced[0])
    hline(img, 8, 22, 29, ced[0])
    px(img, 6, 27, (0, 0, 0, 0))
    px(img, 24, 27, (0, 0, 0, 0))
    px(img, 6, 27, pav[0])
    px(img, 24, 27, pav[0])
    px(img, 7, 27, ced[0])
    px(img, 23, 27, ced[0])

    # Broad flap top plane catching top-left light
    rect(img, 7, 22, 23, 26, ced[4])
    rect(img, 7, 22, 17, 25, ced[5])
    hline(img, 8, 22, 27, ced[4])
    hline(img, 8, 15, 27, ced[5])
    # Stiff leather front thickness edge on ground
    hline(img, 8, 22, 28, ced[2])
    hline(img, 17, 22, 28, ced[1])

    # Saddle-stitched border around spread flap
    for sx in (9, 11, 19, 21):
        px(img, sx, 26, ced[6])
    px(img, 8, 23, ced[6])
    px(img, 8, 25, ced[6])
    px(img, 22, 23, ced[5])
    px(img, 22, 25, ced[5])

    # Central leather billet strap on spread flap
    rect(img, 13, 22, 17, 25, wd[2])
    rect(img, 14, 22, 16, 25, wd[4])
    vline(img, 14, 22, 24, wd[5])

    # Broad gleaming brass buckle resting at front tip of flap
    rect(img, 12, 25, 18, 29, yl[0])
    hline(img, 13, 17, 25, yl[5])
    vline(img, 12, 26, 28, yl[4])
    px(img, 12, 25, yl[4])
    vline(img, 18, 26, 28, yl[2])
    hline(img, 13, 17, 28, yl[3])
    rect(img, 14, 26, 16, 27, wd[2])  # leather inside buckle frame
    vline(img, 15, 26, 28, yl[5])     # buckle tongue/pin

    return img


def build_split_pot_bench() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    ku = PAL["kuro"]
    ink = PAL["ink"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadows under 4 legs & soft drop shadow under suspended pot belly
    rect(img, 8, 25, 13, 26, pav[0])
    hline(img, 9, 12, 25, ink[0])
    rect(img, 34, 25, 39, 26, pav[0])
    hline(img, 35, 38, 25, ink[0])

    rect(img, 4, 28, 10, 29, pav[0])
    hline(img, 5, 9, 29, ink[0])
    rect(img, 37, 28, 43, 29, pav[0])
    hline(img, 38, 42, 29, ink[0])

    # Drop shadow beneath hanging round pot belly (y=27 stays clear air!)
    hline(img, 18, 29, 29, pav[0])
    hline(img, 19, 28, 28, asp[0])

    # 2. Back pale wooden legs & end cross-battens
    for lx in (9, 35):
        rect(img, lx, 12, lx + 3, 25, cr[0])
        vline(img, lx + 1, 13, 24, cr[2])
        vline(img, lx + 2, 13, 24, cr[1])
    # End cross-battens holding the two planks apart at far left & right
    rect(img, 4, 12, 8, 14, cr[0])
    hline(img, 5, 7, 13, cr[1])
    rect(img, 39, 12, 43, 14, cr[0])
    hline(img, 40, 42, 13, cr[1])

    # 3. Back pale plank (x=2..45, y=7..12), leaving y=13 open in the split!
    rect(img, 2, 7, 45, 12, cr[0])
    px(img, 2, 7, (0, 0, 0, 0))
    px(img, 45, 7, (0, 0, 0, 0))
    hline(img, 3, 24, 8, cr[6])
    hline(img, 25, 44, 8, cr[5])
    rect(img, 3, 9, 44, 10, cr[4])
    rect(img, 3, 9, 16, 10, cr[5])
    vline(img, 43, 9, 10, cr[3])
    vline(img, 44, 9, 10, cr[3])
    # Subtle wood grain & end dowel pins on back plank
    hline(img, 8, 13, 9, cr[4])
    hline(img, 34, 40, 10, cr[3])
    px(img, 6, 9, cr[2])
    px(img, 41, 9, cr[2])
    # Front thickness of back plank facing the central split
    hline(img, 3, 44, 11, cr[2])

    # 4. Curved black pot belly hanging below the front plank between the front legs (y=20..26)
    belly_spans = [
        (20, 16, 31),
        (21, 16, 31),
        (22, 16, 31),
        (23, 17, 30),
        (24, 18, 29),
        (25, 19, 28),
        (26, 21, 26),
    ]
    for y, x1, x2 in belly_spans:
        hline(img, x1, x2, y, ku[0])
        if y < 26:
            for x in range(x1 + 1, x2):
                if y == 21:
                    col = ku[1]
                elif x <= 20 and y <= 24:
                    col = ku[4] if (x in (18, 19) and y in (22, 23)) else ku[3]
                elif x <= 25 and y <= 24:
                    col = ku[2]
                else:
                    col = ku[1]
                px(img, x, y, col)

    # 5. Upper black round pot cradled in the split between the two planks (x=15..32, y=3..18)
    upper_spans = [
        (10, 16, 31),
        (11, 16, 31),
        (12, 15, 32),
        (13, 15, 32),
        (14, 15, 32),
        (15, 15, 32),
        (16, 15, 32),
        (17, 16, 31),
        (18, 16, 31),
    ]
    for y, x1, x2 in upper_spans:
        hline(img, x1, x2, y, ku[0])
        for x in range(x1 + 1, x2):
            if y == 10:
                col = ku[1]
            elif x <= 18:
                col = ku[3]
            elif x <= 21 and 12 <= y <= 15:
                col = ku[5] if (x == 19 and y in (12, 13)) else ku[4]
            elif x <= 25:
                col = ku[3] if x <= 23 else ku[2]
            elif x <= 28:
                col = ku[2]
            else:
                col = ku[1]
            px(img, x, y, col)

    # Wide round cast-iron rim & hollow dark interior (y=3..9)
    rim_spans = [
        (3, 20, 27),
        (4, 18, 29),
        (5, 16, 31),
        (6, 16, 31),
        (7, 16, 31),
        (8, 16, 31),
        (9, 18, 29),
    ]
    for y, x1, x2 in rim_spans:
        hline(img, x1, x2, y, ku[0])
    # Rolled outer lip highlights
    hline(img, 19, 25, 4, ku[5])
    hline(img, 26, 28, 4, ku[4])
    for y in range(5, 9):
        px(img, 17, y, ku[5] if y <= 7 else ku[4])
        px(img, 30, y, ku[3])
    # Deep concave cast-iron interior
    for y, ix1, ix2 in ((5, 19, 28), (6, 18, 29), (7, 18, 29), (8, 19, 28)):
        for x in range(ix1, ix2 + 1):
            if x <= ix1 + 3:
                col = ku[0]
            elif x <= ix1 + 6:
                col = ku[1]
            else:
                col = ku[2]
            px(img, x, y, col)
    # Front rolled rim lip catching top-left glint
    hline(img, 18, 22, 8, ku[5])
    hline(img, 19, 23, 9, ku[6])
    hline(img, 24, 27, 9, ku[4])
    px(img, 28, 9, ku[3])

    # 6. Sturdy front pale wooden legs (x=5..9 and x=38..42, y=20..28)
    for lx in (5, 38):
        rect(img, lx, 20, lx + 4, 28, cr[0])
        vline(img, lx + 1, 21, 27, cr[4])
        vline(img, lx + 2, 21, 27, cr[3])
        vline(img, lx + 3, 21, 27, cr[2])
        hline(img, lx + 1, lx + 3, 21, cr[2])  # under-plank shadow

    # 7. Front pale plank cradling the pot's waist (x=2..45, y=14..20)
    # Left and right full plank wings
    for wx1, wx2 in ((2, 15), (32, 45)):
        rect(img, wx1, 14, wx2, 20, cr[0])
    px(img, 2, 14, (0, 0, 0, 0))
    px(img, 45, 14, (0, 0, 0, 0))
    rect(img, 3, 15, 15, 18, cr[5])
    hline(img, 3, 14, 15, cr[6])
    hline(img, 3, 15, 18, cr[4])
    rect(img, 32, 15, 44, 18, cr[4])
    hline(img, 33, 40, 15, cr[5])
    vline(img, 43, 16, 18, cr[3])
    vline(img, 44, 16, 18, cr[3])

    # Scalloped central cradle of front plank wrapping smoothly around the round pot
    for x in range(16, 32):
        dist = abs(x - 23.5)
        if dist >= 6.5:
            top_y = 15
        elif dist >= 4.5:
            top_y = 16
        else:
            top_y = 17
        px(img, x, top_y, cr[0])
        for y in range(top_y + 1, 19):
            px(img, x, y, cr[5] if x < 23 else cr[4])
        px(img, x, 19, cr[3] if x < 24 else cr[2])
        px(img, x, 20, cr[0])

    # Front vertical slab edge of front plank across left & right wings
    hline(img, 3, 15, 19, cr[3])
    hline(img, 32, 44, 19, cr[2])
    hline(img, 3, 15, 20, cr[0])
    hline(img, 32, 44, 20, cr[0])
    # Wood grain streaks & dowel pins on front plank
    hline(img, 5, 11, 17, cr[4])
    hline(img, 36, 42, 17, cr[3])
    px(img, 7, 16, cr[2])
    px(img, 40, 16, cr[2])

    # 8. Thick cast-iron handles resting squarely on the pale bench planks (left & right)
    # Left thick handle (x=10..15, y=10..16) bridging back & front planks
    hline(img, 10, 14, 17, cr[2])  # contact shadow on front plank
    px(img, 11, 17, cr[1])
    rect(img, 10, 10, 15, 16, ku[0])
    hline(img, 11, 15, 11, ku[5])
    px(img, 11, 11, ku[6])
    vline(img, 11, 11, 15, ku[4])
    vline(img, 12, 12, 15, ku[3])
    hline(img, 11, 15, 14, ku[4])
    hline(img, 11, 14, 15, ku[2])
    # Inner loop aperture showing bench split beneath
    px(img, 13, 12, ku[0])
    px(img, 14, 12, ku[0])
    px(img, 13, 13, cr[1])
    px(img, 14, 13, ku[1])

    # Right thick handle (x=32..37, y=10..16) bridging back & front planks
    hline(img, 33, 37, 17, cr[2])  # contact shadow on front plank
    px(img, 36, 17, cr[1])
    rect(img, 32, 10, 37, 16, ku[0])
    hline(img, 32, 36, 11, ku[4])
    px(img, 33, 11, ku[5])
    vline(img, 35, 12, 15, ku[3])
    vline(img, 36, 11, 15, ku[2])
    hline(img, 32, 36, 14, ku[3])
    hline(img, 33, 36, 15, ku[1])
    px(img, 33, 12, ku[0])
    px(img, 34, 12, ku[0])
    px(img, 33, 13, ku[1])
    px(img, 34, 13, cr[1])

    return img


def draw_ash_runner(img: Image.Image, ox: int, shaded: bool = False) -> None:
    so = PAL["soil"]
    cr = PAL["cream"]
    top_lit = so[4] if shaded else so[5]
    mid_col = so[3] if shaded else so[4]
    dark_col = so[2] if shaded else so[3]

    # Rear runner tail rising gently backward in 3/4 view
    rect(img, ox + 7, 24, ox + 8, 26, so[0])
    px(img, ox + 7, 25, dark_col)
    rect(img, ox + 5, 25, ox + 7, 27, so[0])
    hline(img, ox + 5, ox + 6, 26, mid_col)

    # Flat ground ski base under chair legs
    rect(img, ox + 2, 26, ox + 6, 28, so[0])
    hline(img, ox + 2, ox + 5, 26, so[0])
    hline(img, ox + 2, ox + 5, 27, mid_col)

    # Upturned curved front prow rising to y=20..21
    rect(img, ox + 1, 25, ox + 3, 27, so[0])
    px(img, ox + 2, 26, top_lit)
    rect(img, ox, 22, ox + 3, 26, so[0])
    vline(img, ox + 1, 22, 25, top_lit)
    vline(img, ox + 2, 23, 25, dark_col)
    px(img, ox + 1, 22, cr[3])
    px(img, ox + 2, 22, top_lit)
    # Curled top tip of ash runner
    rect(img, ox + 1, 21, ox + 2, 21, so[0])
    if not shaded:
        rect(img, ox + 1, 20, ox + 2, 20, so[0])
        px(img, ox + 1, 21, cr[3])
        px(img, ox + 2, 21, so[0])


def build_blanket_sled_chair() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    so = PAL["soil"]
    rd = PAL["red"]
    br = PAL["brick"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under the two ash runners
    hline(img, 4, 10, 29, pav[0])
    hline(img, 5, 9, 29, ink[0])
    rect(img, 8, 27, 12, 28, pav[0])

    hline(img, 21, 27, 29, pav[0])
    hline(img, 22, 26, 29, ink[0])
    rect(img, 25, 27, 28, 28, pav[0])

    # 2. Back legs & low wooden under-frame
    rect(img, 10, 20, 11, 25, so[0])
    vline(img, 10, 21, 24, so[2])
    rect(img, 26, 16, 27, 25, so[0])
    vline(img, 26, 17, 24, so[2])

    # 3. Left upturned ash runner (x=3..11)
    draw_ash_runner(img, 3, shaded=False)

    # 4. Low chair front legs, under-seat stretcher & right runner (x=20..28)
    # Recessed under-seat crossbar between front legs
    hline(img, 9, 24, 20, so[0])
    hline(img, 9, 24, 21, so[1])
    hline(img, 9, 24, 22, so[0])

    # Front-left short ash chair leg mounted on left runner
    rect(img, 7, 20, 9, 26, so[0])
    vline(img, 8, 21, 25, so[4])

    # Right side runner & right chair legs
    draw_ash_runner(img, 20, shaded=True)
    rect(img, 24, 20, 26, 26, so[0])
    vline(img, 25, 21, 25, so[3])
    # Side stretcher bar connecting right front & right back legs
    hline(img, 25, 27, 22, so[0])
    hline(img, 25, 26, 23, so[2])
    hline(img, 25, 27, 24, so[0])

    # 5. Low chair ash wood backrest posts & low side armrests
    # Left backrest post & armrest
    rect(img, 9, 4, 11, 12, so[0])
    vline(img, 10, 5, 11, so[5])
    px(img, 10, 5, cr[3])
    # Left low armrest stepping forward to x=7..9
    rect(img, 7, 11, 10, 16, so[0])
    hline(img, 8, 9, 12, so[5])
    px(img, 8, 13, so[5])
    px(img, 8, 14, so[4])
    px(img, 8, 15, so[3])

    # Right backrest post & armrest
    rect(img, 25, 4, 27, 12, so[0])
    vline(img, 26, 5, 11, so[3])
    px(img, 26, 5, so[4])
    rect(img, 24, 11, 27, 17, so[0])
    hline(img, 25, 26, 12, so[4])
    vline(img, 25, 13, 16, so[3])
    vline(img, 26, 13, 15, so[2])

    # 6. Rust-red blanket folded over the backrest and covering the seat top plane
    # Folded-back layer peeking behind the top-right rail
    rect(img, 24, 3, 26, 8, br[0])
    vline(img, 25, 4, 7, rd[1])

    # Thick top fold roll over the backrest (x=11..25, y=2..7)
    rect(img, 11, 2, 25, 11, br[0])
    px(img, 11, 2, (0, 0, 0, 0))
    px(img, 25, 2, (0, 0, 0, 0))
    hline(img, 12, 24, 2, br[0])
    # Top plane of folded blanket roll
    hline(img, 12, 20, 3, br[6])
    hline(img, 21, 24, 3, rd[4])
    rect(img, 12, 4, 24, 5, rd[4])
    rect(img, 19, 4, 24, 5, rd[3])
    # Overhanging fold edge & crease across the backrest showing the fold!
    hline(img, 12, 23, 6, br[5])
    px(img, 24, 6, rd[3])
    hline(img, 12, 24, 7, rd[1])
    # Lower backrest drape below the fold (y=8..11)
    rect(img, 12, 8, 24, 10, rd[3])
    vline(img, 13, 8, 10, rd[4])
    vline(img, 17, 8, 10, br[4])
    vline(img, 22, 8, 10, rd[2])
    vline(img, 23, 8, 10, rd[2])
    vline(img, 24, 8, 10, rd[1])
    hline(img, 12, 24, 11, rd[1])  # seat-back tuck crease

    # Broad 3/4 seat top plane covered by the rust-red blanket (x=8..24, y=12..15)
    rect(img, 8, 12, 24, 15, rd[3])
    rect(img, 9, 12, 18, 14, rd[4])
    hline(img, 10, 16, 12, br[5])
    vline(img, 23, 12, 14, rd[2])
    vline(img, 24, 12, 14, rd[2])
    # Traditional dark-rust woven camp stripe right above the cream fringe
    for sx in range(8, 25):
        px(img, sx, 15, rd[1] if sx % 2 == 0 else rd[2])
    vline(img, 8, 12, 15, br[0])

    # 7. Thick cream fringe crossing the entire front of the seat (x=8..24, y=16..20)
    # Knotted cream header band across front edge of seat
    px(img, 7, 16, cr[0])
    px(img, 25, 16, cr[0])
    for sx in range(8, 25):
        if sx < 20:
            px(img, sx, 16, cr[6] if sx % 2 == 0 else cr[5])
        else:
            px(img, sx, 16, cr[4])

    # Plump vertical cream wool tassels crossing the front of the seat
    rect(img, 7, 17, 25, 19, cr[0])
    tassel_cols = [(8, 9), (11, 12), (14, 15), (17, 18), (20, 21), (23, 24)]
    groove_cols = [10, 13, 16, 19, 22]

    for idx, (tx1, tx2) in enumerate(tassel_cols):
        lit = cr[6] if idx < 4 else cr[5]
        mid = cr[5] if idx < 4 else cr[4]
        shd = cr[4] if idx < 4 else cr[3]
        px(img, tx1, 17, lit)
        px(img, tx2, 17, mid)
        px(img, tx1, 18, mid)
        px(img, tx2, 18, shd)
        px(img, tx1, 19, mid if idx < 3 else shd)
        px(img, tx2, 19, cr[3])
        # Tassel bottom tips at y=20 cleanly above runner tips
        px(img, tx1, 20, cr[0])
        px(img, tx2, 20, cr[0])

    for gx in groove_cols:
        px(img, gx, 17, cr[2])
        px(img, gx, 18, cr[2])
        px(img, gx, 19, cr[1])
        px(img, gx, 20, so[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-biscuit-satchel", (32, 32), build_biscuit_satchel()),
        ("fa-camp-split-pot-bench", (48, 32), build_split_pot_bench()),
        ("fa-camp-blanket-sled-chair", (32, 32), build_blanket_sled_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()