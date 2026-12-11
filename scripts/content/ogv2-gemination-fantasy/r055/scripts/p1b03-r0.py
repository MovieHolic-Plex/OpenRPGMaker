import math
import os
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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_peppermint_pigment_cake():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    t = RAMP["teal"]
    g = RAMP["green"]
    cw = RAMP["coolwhite"]
    wh = RAMP["white"]
    ink = RAMP["ink"]
    pav = RAMP["pavement"]

    # Soft opaque contact shadow under the flat base
    hline(img, 3, 12, 14, ink[0])
    put_px(img, 2, 14, pav[0])
    put_px(img, 13, 14, pav[0])
    put_px(img, 14, 13, ink[0])
    put_px(img, 14, 12, pav[0])

    # Top plane (y=1..6) of squat pigment block
    hline(img, 3, 8, 1, t[1])
    hline(img, 9, 12, 1, t[0])

    put_px(img, 2, 2, t[1])
    hline(img, 3, 8, 2, t[5])
    hline(img, 9, 12, 2, t[4])
    put_px(img, 13, 2, t[0])

    # Top surface outer walls around scooped hollow (y=3..5)
    for y in range(3, 6):
        put_px(img, 1, y, t[1])
        put_px(img, 2, y, t[5])
        put_px(img, 3, y, t[4])
        put_px(img, 12, y, t[4])
        put_px(img, 13, y, t[3] if y == 5 else t[4])
        put_px(img, 14, y, t[0])

    # Concave scooped hollow on top (x=4..11, y=3..5)
    # Top-left inner slope faces away from top-left light (darker); bottom-right catches light
    put_px(img, 4, 3, t[2])
    hline(img, 5, 7, 3, t[1])
    hline(img, 8, 9, 3, t[2])
    put_px(img, 10, 3, t[3])
    put_px(img, 11, 3, t[4])

    put_px(img, 4, 4, t[2])
    put_px(img, 5, 4, t[1])
    hline(img, 6, 7, 4, t[2])
    hline(img, 8, 9, 4, t[3])
    hline(img, 10, 11, 4, t[5])

    put_px(img, 4, 5, t[3])
    put_px(img, 5, 5, t[2])
    put_px(img, 6, 5, t[3])
    put_px(img, 7, 5, t[4])
    hline(img, 8, 10, 5, g[5])
    put_px(img, 11, 5, t[5])

    # Front rim of top plane (y=6), broken at front-right by the chip
    put_px(img, 1, 6, t[1])
    put_px(img, 2, 6, t[4])
    hline(img, 3, 5, 6, t[5])
    hline(img, 6, 8, 6, t[4])
    put_px(img, 9, 6, t[2])

    # Front face (y=7..12) sitting on flat base (y=13)
    vline(img, 1, 7, 12, t[0])
    hline(img, 2, 13, 13, t[0])

    hline(img, 2, 4, 7, t[4])
    put_px(img, 4, 7, g[4])
    hline(img, 5, 7, 7, t[3])
    put_px(img, 8, 7, t[2])

    hline(img, 2, 5, 8, t[3])
    put_px(img, 3, 8, g[4])
    hline(img, 6, 7, 8, t[2])
    put_px(img, 8, 8, t[1])

    hline(img, 2, 5, 9, t[3])
    hline(img, 6, 8, 9, t[2])
    put_px(img, 9, 9, t[1])

    put_px(img, 2, 10, t[2])
    hline(img, 3, 4, 10, t[3])
    hline(img, 5, 8, 10, t[2])
    hline(img, 9, 10, 10, t[1])

    hline(img, 2, 6, 11, t[2])
    hline(img, 7, 13, 11, t[1])
    put_px(img, 14, 11, t[0])

    put_px(img, 2, 12, t[1])
    hline(img, 3, 5, 12, t[2])
    hline(img, 6, 12, 12, t[1])
    put_px(img, 13, 12, t[0])

    # Chipped front-right corner exposing paler chalky mint-white interior (x=9..13, y=6..10)
    # Note: x=14 is transparent on y=6..8 so the corner bite indents the 3D silhouette
    put_px(img, 10, 6, wh[6])
    put_px(img, 11, 6, cw[5])
    put_px(img, 12, 6, t[5])
    put_px(img, 13, 6, cw[0])

    put_px(img, 9, 7, wh[6])
    put_px(img, 10, 7, cw[5])
    put_px(img, 11, 7, cw[5])
    put_px(img, 12, 7, cw[4])
    put_px(img, 13, 7, cw[0])

    put_px(img, 9, 8, cw[5])
    put_px(img, 10, 8, cw[4])
    put_px(img, 11, 8, cw[4])
    put_px(img, 12, 8, cw[3])
    put_px(img, 13, 8, cw[0])

    put_px(img, 10, 9, t[5])
    put_px(img, 11, 9, cw[4])
    put_px(img, 12, 9, cw[3])
    put_px(img, 13, 9, t[1])
    put_px(img, 14, 9, t[0])

    put_px(img, 11, 10, t[5])
    put_px(img, 12, 10, t[2])
    put_px(img, 13, 10, t[1])
    put_px(img, 14, 10, t[0])

    return img


def build_alchemist_drum_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cha = RAMP["cha"]
    ced = RAMP["cedar"]
    wd = RAMP["wood"]
    dw = RAMP["darkwood"]
    gl = RAMP["glass"]
    yl = RAMP["yellow"]
    ink = RAMP["ink"]
    pav = RAMP["pavement"]

    # 1. Soft opaque contact shadow under skids and drum belly
    hline(img, 6, 25, 31, pav[0])
    hline(img, 5, 26, 30, ink[0])
    put_px(img, 4, 30, pav[0])
    put_px(img, 27, 30, pav[0])
    hline(img, 11, 20, 29, ink[0])

    # 2. Rear/side extensions of the two flat wooden skids
    fill_rect(img, 4, 25, 6, 27, wd[0])
    put_px(img, 5, 25, wd[5])
    put_px(img, 5, 26, wd[3])

    fill_rect(img, 25, 25, 27, 27, wd[0])
    put_px(img, 26, 25, wd[3])
    put_px(img, 26, 26, wd[1])

    # 3. Folded-back leather top flap behind/arching over the two bottle necks (y=1..8, x=7..24)
    for y in range(1, 9):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.8
            ny = (y - 5.5) / 4.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.78 or y == 1:
                    put_px(img, x, y, cha[0])
                elif d >= 0.56:
                    # Rolled leather outer trim of folded flap
                    put_px(img, x, y, cha[5] if x < 16 else cha[3])
                else:
                    # Lighter suede underside exposed because flap is folded back
                    if y >= 6:
                        put_px(img, x, y, ced[3])
                    elif x < 15:
                        put_px(img, x, y, ced[6] if y <= 3 else ced[5])
                    else:
                        put_px(img, x, y, ced[5] if y <= 3 else ced[4])

    # Small strap tongue & brass tip at apex of folded-back flap (connects to front buckle when closed)
    fill_rect(img, 14, 1, 17, 3, dw[0])
    hline(img, 15, 16, 1, yl[4])
    hline(img, 15, 16, 2, dw[4])
    put_px(img, 15, 3, dw[2])
    put_px(img, 16, 3, yl[2])

    # 4. 3/4 cylindrical drum upper barrel (rear-top ellipse cy=13.8 connected to front circle cy=18.8)
    for y in range(6, 20):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 13.8) / 8.2
            in_rear = (nx * nx + ny * ny) <= 1.0
            in_bridge = (13 <= y <= 19) and (abs(x - 15.5) <= 10.6)
            if in_rear or in_bridge:
                if abs(x - 15.5) >= 9.7 or (nx * nx + ny * ny >= 0.84 and y <= 13):
                    put_px(img, x, y, cha[0])
                else:
                    # Lit from top-left across curved cylindrical top plane
                    if x <= 10:
                        c = cha[6] if y <= 11 else cha[5]
                    elif x <= 16:
                        c = cha[5]
                    elif x <= 21:
                        c = cha[4]
                    else:
                        c = cha[3] if y <= 12 else cha[2]
                    put_px(img, x, y, c)

    # Dark recessed interior slot at top of drum where the two bottles sit
    for y in range(7, 12):
        for x in range(8, 24):
            nx = (x - 15.5) / 8.0
            ny = (y - 9.2) / 2.4
            if nx * nx + ny * ny <= 1.0:
                put_px(img, x, y, dw[0] if y <= 9 else cha[1])

    # 5. Two thick glass bottle necks emerging from the open top slot
    def draw_bottle_neck(x_left):
        # Thick glass shaft (5px wide: x_left+1 .. x_left+5, y=6..10)
        for y in range(6, 11):
            put_px(img, x_left + 1, y, gl[0])
            put_px(img, x_left + 2, y, gl[6] if y <= 8 else gl[5])
            put_px(img, x_left + 3, y, gl[4])
            put_px(img, x_left + 4, y, gl[3] if y <= 8 else gl[2])
            put_px(img, x_left + 5, y, gl[0])

        # Broad flared glass lip/rim (7px wide: x_left .. x_left+6, y=3..6)
        hline(img, x_left + 1, x_left + 5, 3, gl[0])
        put_px(img, x_left + 2, 3, gl[5])
        put_px(img, x_left + 3, 3, gl[4])

        put_px(img, x_left, 4, gl[0])
        put_px(img, x_left + 1, 4, gl[6])
        # Dark open bottle mouth bore in 3/4 view
        put_px(img, x_left + 2, 4, gl[1])
        put_px(img, x_left + 3, 4, gl[0])
        put_px(img, x_left + 4, 4, gl[1])
        put_px(img, x_left + 5, 4, gl[5])
        put_px(img, x_left + 6, 4, gl[0])

        put_px(img, x_left, 5, gl[0])
        put_px(img, x_left + 1, 5, gl[6])
        put_px(img, x_left + 2, 5, gl[6])
        put_px(img, x_left + 3, 5, gl[5])
        put_px(img, x_left + 4, 5, gl[4])
        put_px(img, x_left + 5, 5, gl[3])
        put_px(img, x_left + 6, 5, gl[0])

        hline(img, x_left + 1, x_left + 5, 6, gl[2])
        put_px(img, x_left + 1, 6, gl[0])
        put_px(img, x_left + 2, 6, gl[5])
        put_px(img, x_left + 5, 6, gl[0])

    draw_bottle_neck(8)   # Left thick bottle neck (x=8..14)
    draw_bottle_neck(17)  # Right thick bottle neck (x=17..23)

    # 6. Circular leather front face (cx=15.5, cy=19.0, rx=10.6, ry=9.3 -> x=5..26, y=10..28)
    for y in range(10, 29):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 19.0) / 9.3
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.83:
                    # Front circular piping seam: dark outer outline on bottom/sides, lit piping ridge on top
                    if y <= 12 and 9 <= x <= 21:
                        put_px(img, x, y, cha[6] if x <= 16 else cha[5])
                    elif y <= 14 and x <= 9:
                        put_px(img, x, y, cha[5])
                    else:
                        put_px(img, x, y, cha[0])
                elif 0.63 <= d < 0.72 and ((x + y) % 2 == 0):
                    # Subtle saddle-stitching ring around circular front face
                    put_px(img, x, y, cha[6] if (x + y < 33) else cha[2])
                else:
                    # Directional top-left lighting across circular leather front
                    light = -0.65 * nx - 0.75 * ny
                    if light > 0.55:
                        c = cha[6]
                    elif light > 0.20:
                        c = cha[5]
                    elif light > -0.15:
                        c = cha[4]
                    elif light > -0.48:
                        c = cha[3]
                    else:
                        c = cha[2] if d < 0.68 else cha[1]
                    put_px(img, x, y, c)

    # Extra crisp top-left highlight bevel separating top cylinder plane from round front face
    hline(img, 10, 14, 10, cha[7])
    hline(img, 15, 18, 10, cha[6])

    # 7. Two flat wooden skids supporting the bottom left and right of the circular case (y=27..30)
    # Left flat skid (x=5..11)
    fill_rect(img, 5, 27, 11, 30, wd[0])
    hline(img, 6, 9, 27, wd[6])
    put_px(img, 10, 27, wd[5])
    hline(img, 6, 8, 28, wd[5])
    hline(img, 9, 10, 28, wd[4])
    hline(img, 6, 8, 29, wd[3])
    hline(img, 9, 10, 29, wd[2])

    # Right flat skid (x=20..26)
    fill_rect(img, 20, 27, 26, 30, wd[0])
    hline(img, 21, 23, 27, wd[5])
    hline(img, 24, 25, 27, wd[4])
    hline(img, 21, 23, 28, wd[4])
    hline(img, 24, 25, 28, wd[3])
    hline(img, 21, 22, 29, wd[2])
    hline(img, 23, 25, 29, wd[1])

    # 8. Dark leather strap & broad brass buckle crossing the round front
    # Vertical lower anchor strap (x=14..17, y=22..27)
    fill_rect(img, 14, 22, 17, 27, dw[0])
    vline(img, 15, 22, 26, dw[3])
    vline(img, 16, 22, 26, dw[2])

    # Broad horizontal leather strap across circular front (x=5..26, y=17..21, curving 1px at edges)
    for x in range(5, 27):
        y_off = -1 if (x <= 6 or x >= 25) else 0
        put_px(img, x, 17 + y_off, dw[0])
        put_px(img, x, 18 + y_off, dw[5] if x < 16 else dw[4])
        put_px(img, x, 19 + y_off, dw[3] if x < 18 else dw[2])
        put_px(img, x, 20 + y_off, dw[2] if x < 14 else dw[1])
        put_px(img, x, 21 + y_off, dw[0])

    # Brass rivets flanking the buckle on the front strap
    put_px(img, 8, 19, yl[4])
    put_px(img, 8, 20, yl[1])
    put_px(img, 23, 19, yl[3])
    put_px(img, 23, 20, yl[0])

    # Broad brass buckle centered on the round front (x=11..20, y=15..23 -> 10x9 px)
    draw.polygon([(12, 15), (19, 15), (20, 16), (20, 22), (19, 23), (12, 23), (11, 22), (11, 16)], fill=yl[0])
    hline(img, 12, 18, 15, yl[1])
    vline(img, 11, 16, 21, yl[1])

    # Thick 2px gleaming brass buckle frame (x=12..19, y=16..22)
    fill_rect(img, 12, 16, 19, 22, yl[3])
    hline(img, 12, 16, 16, yl[5])
    hline(img, 17, 18, 16, yl[4])
    hline(img, 12, 17, 17, yl[4])
    vline(img, 12, 16, 19, yl[5])
    vline(img, 12, 20, 21, yl[4])
    vline(img, 13, 17, 21, yl[4])
    hline(img, 13, 19, 22, yl[2])
    vline(img, 19, 18, 22, yl[2])

    # Inner buckle window + dark strap + thick brass buckle prong
    fill_rect(img, 14, 18, 17, 20, dw[1])
    hline(img, 14, 17, 18, dw[2])
    hline(img, 14, 18, 19, yl[5])
    put_px(img, 18, 19, yl[4])
    put_px(img, 15, 20, yl[2])

    return img


def draw_marigold_cluster(img, cx, cy, radius, lit_bias=0.0):
    org = RAMP["orange"]
    yl = RAMP["yellow"]
    r_int = int(math.ceil(radius)) + 1
    for dy in range(-r_int, r_int + 1):
        for dx in range(-r_int, r_int + 1):
            dist = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)
            # Scalloped multi-lobed marigold outline
            lobe = 0.35 * math.cos(angle * 6.0)
            eff_r = radius + lobe
            if dist <= eff_r:
                if dist >= eff_r - 0.75:
                    c = org[1] if (dx + dy < 0) else org[0]
                else:
                    # Concentric ruffled petal ridges
                    ring = math.sin(dist * 2.6 + angle * 2.0)
                    light = (-0.65 * dx - 0.75 * dy) / max(1.0, radius) + lit_bias + 0.28 * ring
                    if dist < 1.1:
                        c = org[1] if ring < 0 else org[3]
                    elif light > 0.62:
                        c = yl[4]
                    elif light > 0.32:
                        c = org[5]
                    elif light > 0.0:
                        c = org[4]
                    elif light > -0.35:
                        c = org[3]
                    else:
                        c = org[2]
                put_px(img, int(round(cx + dx)), int(round(cy + dy)), c)


def build_marigold_dye_bale():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wh = RAMP["white"]
    con = RAMP["concrete"]
    org = RAMP["orange"]
    yl = RAMP["yellow"]
    fol = RAMP["foliage"]
    ink = RAMP["ink"]
    pav = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the squat bundle
    hline(img, 6, 25, 30, pav[0])
    hline(img, 4, 27, 29, ink[0])
    put_px(img, 3, 29, pav[0])
    put_px(img, 28, 29, pav[0])

    # 2. Rear two white cloth corners peeling back (Top-Left #1 & Top-Right #2)
    # Corner 1: Top-Left peeled triangular cloth flap (x=2..10, y=4..11)
    draw.polygon([(3, 4), (10, 6), (8, 11), (2, 6)], fill=wh[5])
    draw.line([(3, 4), (10, 6)], fill=wh[0])
    draw.line([(2, 5), (2, 6), (7, 11)], fill=con[0])
    put_px(img, 3, 5, wh[6])
    hline(img, 4, 7, 5, wh[6])
    hline(img, 4, 8, 6, wh[6])
    draw.line([(3, 6), (7, 9)], fill=wh[3])
    draw.line([(4, 8), (7, 10)], fill=wh[2])

    # Corner 2: Top-Right peeled triangular cloth flap (x=21..29, y=4..11)
    draw.polygon([(28, 4), (21, 6), (23, 11), (29, 6)], fill=wh[4])
    draw.line([(21, 6), (28, 4)], fill=wh[0])
    draw.line([(29, 5), (29, 6), (24, 11)], fill=con[0])
    hline(img, 24, 27, 5, wh[5])
    hline(img, 23, 27, 6, wh[5])
    draw.line([(28, 6), (24, 9)], fill=wh[2])
    draw.line([(27, 8), (24, 10)], fill=wh[1])

    # 3. Squat wrapped white cloth bundle base (x=4..27, y=15..28)
    for y in range(15, 29):
        for x in range(4, 28):
            # Rounded squat sack silhouette
            if y == 28 and (x <= 5 or x >= 26):
                continue
            if y == 27 and (x == 4 or x == 27):
                continue
            if x == 4 or (y == 28 and x < 14):
                put_px(img, x, y, wh[0] if y < 25 else con[0])
            elif x == 27 or y == 28 or (y == 27 and x in (5, 26)):
                put_px(img, x, y, con[0])
            else:
                # Shaded squat cloth volume (top-left bright white -> bottom-right cool shadow)
                if y >= 27:
                    c = wh[2] if x < 14 else wh[1]
                elif x <= 10:
                    c = wh[6] if y <= 19 else (wh[5] if y <= 24 else wh[4])
                elif x <= 18:
                    c = wh[5] if y <= 19 else (wh[4] if y <= 24 else wh[3])
                elif x <= 23:
                    c = wh[4] if y <= 19 else (wh[3] if y <= 24 else wh[2])
                else:
                    c = wh[3] if y <= 19 else (wh[2] if y <= 24 else wh[1])
                put_px(img, x, y, c)

    # 4. Squat bundle mound of packed orange marigold heads (top plane y=3..18, x=5..26)
    # Dark maroon-orange crevice base so zero gaps appear between round blooms
    for y in range(4, 19):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 11.2) / 7.2
            if nx * nx + ny * ny <= 1.0:
                put_px(img, x, y, org[0] if (x > 16 or y > 13) else org[1])

    # Individual ruffled orange marigold heads layered back-to-front
    heads = [
        (11.0, 6.5, 3.1, 0.15),
        (16.0, 6.0, 3.3, 0.10),
        (20.5, 6.8, 3.1, -0.05),
        (7.8, 10.2, 3.2, 0.18),
        (13.0, 9.8, 3.4, 0.12),
        (18.5, 10.0, 3.4, 0.0),
        (23.5, 10.5, 3.2, -0.12),
        (9.2, 14.2, 3.5, 0.12),
        (22.0, 14.2, 3.5, -0.10),
    ]
    for hx, hy, hr, hbias in heads:
        draw_marigold_cluster(img, hx, hy, hr, hbias)

    # Small tucked green calyx leaves at edges of the flower mound
    for lx, ly in [(6, 13), (10, 17), (21, 17), (25, 13)]:
        put_px(img, lx, ly, fol[1])
        put_px(img, lx, ly - 1, fol[4] if lx < 16 else fol[3])
        put_px(img, lx + (1 if lx < 16 else -1), ly, fol[2])

    # 5. Front two white cloth corners peeling back over the bundle hips (Front-Left #3 & Front-Right #4)
    # Cast shadows under front peeled flaps
    draw.line([(4, 21), (9, 19)], fill=wh[1])
    draw.line([(4, 22), (8, 20)], fill=wh[2])
    draw.line([(22, 19), (27, 21)], fill=con[1])
    draw.line([(23, 20), (27, 22)], fill=wh[0])

    # Corner 3: Front-Left peeled triangular cloth flap (x=1..10, y=14..22)
    draw.polygon([(5, 14), (10, 16), (7, 19), (2, 22), (1, 20)], fill=wh[5])
    draw.line([(5, 14), (1, 20), (2, 22)], fill=wh[0])
    draw.line([(2, 22), (7, 19), (10, 16)], fill=con[0])
    draw.polygon([(5, 15), (9, 16), (6, 18), (2, 20)], fill=wh[6])
    draw.line([(3, 20), (7, 18)], fill=wh[3])

    # Corner 4: Front-Right peeled triangular cloth flap (x=21..30, y=14..22)
    draw.polygon([(26, 14), (21, 16), (24, 19), (29, 22), (30, 20)], fill=wh[4])
    draw.line([(26, 14), (30, 20)], fill=wh[0])
    draw.line([(30, 20), (29, 22), (24, 19), (21, 16)], fill=con[0])
    draw.polygon([(26, 15), (22, 16), (25, 18), (28, 20)], fill=wh[5])
    draw.line([(28, 20), (24, 18)], fill=wh[2])

    # 6. Knotted front edge of the white cloth bundle (x=9..22, y=21..28)
    # Gathered tension folds pulling diagonally into the central front knot
    draw.line([(7, 24), (12, 24)], fill=wh[2])
    draw.line([(8, 26), (12, 25)], fill=wh[1])
    draw.line([(19, 24), (24, 24)], fill=wh[1])
    draw.line([(19, 25), (23, 26)], fill=wh[0])

    # Left & right tied knot tails ("ears" flaring out from the front knot)
    draw.polygon([(13, 24), (10, 25), (9, 27), (12, 27)], fill=wh[5])
    draw.line([(10, 25), (9, 27), (12, 27)], fill=con[0])
    put_px(img, 11, 25, wh[6])
    put_px(img, 11, 26, wh[4])

    draw.polygon([(18, 24), (21, 25), (22, 27), (19, 27)], fill=wh[3])
    draw.line([(21, 25), (22, 27), (19, 27)], fill=con[0])
    put_px(img, 20, 25, wh[4])
    put_px(img, 20, 26, wh[2])

    # Bulky central front knot (x=13..18, y=22..27)
    fill_rect(img, 13, 23, 18, 26, wh[4])
    hline(img, 13, 18, 27, con[0])
    vline(img, 12, 24, 26, wh[0])
    vline(img, 19, 24, 26, con[0])
    hline(img, 14, 16, 23, wh[6])
    hline(img, 13, 15, 24, wh[6])
    put_px(img, 16, 24, wh[5])
    draw.line([(14, 26), (17, 24)], fill=wh[1])
    hline(img, 15, 18, 26, wh[2])

    # Drop shadow cast by the large leaning bloom onto the knotted front edge
    hline(img, 12, 19, 22, con[1])
    hline(img, 13, 18, 23, wh[0])

    # 7. One large ruffled marigold bloom leaning forward over the knotted front edge (x=10..20, y=12..22)
    # Tucked green sepal tips peeking from under the hero bloom
    put_px(img, 10, 19, fol[0])
    put_px(img, 10, 18, fol[3])
    put_px(img, 21, 19, fol[0])
    put_px(img, 21, 18, fol[2])

    hero_cx, hero_cy, hero_r = 15.5, 17.0, 5.1
    for y in range(11, 23):
        for x in range(10, 22):
            dx = x - hero_cx
            dy = (y - hero_cy) * 1.04
            dist = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)
            # Deeply ruffled 8-lobe outer petal contour
            ruffle = 0.48 * math.cos(angle * 8.0) + 0.20 * math.sin(angle * 5.0)
            eff_r = hero_r + ruffle
            if dist <= eff_r:
                if dist >= eff_r - 0.82:
                    put_px(img, x, y, org[1] if (dx + dy < -1.0) else org[0])
                else:
                    # Shifted dense ruffled eye downward-forward (cy + 0.9) to show forward lean
                    cdx = x - hero_cx
                    cdy = y - (hero_cy + 0.9)
                    cdist = math.hypot(cdx, cdy)
                    cangle = math.atan2(cdy, cdx)
                    wave = math.sin(cdist * 2.5 + 0.5 * math.cos(cangle * 6.0))
                    light = (-0.6 * dx - 0.75 * dy) / hero_r + 0.36 * wave
                    if cdist < 1.25:
                        c = org[1] if (x + y) % 2 == 0 else org[3]
                    elif wave < -0.55:
                        # Deep ruffled petal crevices
                        c = org[2] if light > 0.1 else org[1]
                    elif light > 0.72:
                        c = yl[5]
                    elif light > 0.45:
                        c = yl[4]
                    elif light > 0.18:
                        c = org[5]
                    elif light > -0.12:
                        c = org[4]
                    elif light > -0.42:
                        c = org[3]
                    else:
                        c = org[2]
                    put_px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-peppermint-pigment-cake", (16, 16), build_peppermint_pigment_cake()),
        ("fa-alchemist-drum-carrier", (32, 32), build_alchemist_drum_carrier()),
        ("fa-marigold-dye-bale", (32, 32), build_marigold_dye_bale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()