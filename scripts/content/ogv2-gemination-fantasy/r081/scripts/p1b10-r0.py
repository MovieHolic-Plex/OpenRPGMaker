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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(img: Image.Image, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def validate_sprite(img: Image.Image, sprite_id: str, size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != size:
        raise ValueError(f"{sprite_id}: expected size {size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette"
                    )


def draw_horn_backed_settle() -> Image.Image:
    """32x32: Deep green lodge chair with a large looped brass hunting horn set into one arm,
    flared bell projecting beside the seat."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    g = PAL["green"]
    w = PAL["wood"]
    b = PAL["yellow"]
    o = PAL["orange"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["asphalt"][1]

    # 1. Soft opaque contact shadow on lodge floor
    hline(img, 5, 26, 28, sh1)
    hline(img, 3, 28, 29, sh1)
    hline(img, 5, 26, 30, sh1)
    rect(img, 4, 28, 8, 29, sh0)
    rect(img, 18, 28, 23, 29, sh0)
    rect(img, 24, 28, 27, 29, sh0)

    # 2. Stout carved oak legs & base rail
    # Back-left leg hint for 3/4 depth
    rect(img, 6, 24, 8, 26, w[0])
    px(img, 7, 25, w[1])

    # Front-left leg
    rect(img, 4, 24, 7, 29, w[0])
    vline(img, 5, 25, 28, w[4])
    vline(img, 6, 25, 28, w[2])
    px(img, 5, 25, w[5])
    px(img, 6, 28, w[1])

    # Front-right leg
    rect(img, 19, 24, 22, 29, w[0])
    vline(img, 20, 25, 28, w[3])
    vline(img, 21, 25, 28, w[1])
    px(img, 20, 25, w[4])

    # Front wooden stretcher/apron trim under green seat
    hline(img, 7, 19, 24, w[3])
    hline(img, 7, 13, 24, w[4])
    hline(img, 7, 19, 25, w[0])

    # 3. High deep-green lodge backrest (x=5..21, y=2..14)
    rect(img, 8, 2, 18, 14, g[0])
    rect(img, 5, 3, 21, 14, g[0])
    px(img, 7, 2, g[0])
    px(img, 19, 2, g[0])

    # 3/4 top plane of backrest (y=3..5)
    hline(img, 8, 18, 3, g[4])
    hline(img, 8, 13, 3, g[5])
    hline(img, 6, 20, 4, g[3])
    hline(img, 6, 11, 4, g[4])
    hline(img, 18, 20, 4, g[2])
    hline(img, 6, 20, 5, g[1])
    px(img, 6, 5, g[3])
    px(img, 20, 5, g[2])

    # Front face of backrest with recessed tufted cushion (y=6..13)
    vline(img, 6, 6, 13, g[3])
    vline(img, 20, 6, 13, g[1])
    rect(img, 7, 6, 19, 13, g[2])
    hline(img, 7, 19, 6, g[1])
    vline(img, 7, 6, 13, g[1])
    hline(img, 7, 19, 13, g[1])

    # Cushion puffs lit from top-left
    rect(img, 8, 7, 12, 10, g[3])
    rect(img, 13, 7, 17, 9, g[3])
    px(img, 8, 7, g[4])
    px(img, 9, 7, g[4])
    px(img, 13, 7, g[4])
    px(img, 14, 7, g[4])
    px(img, 8, 11, g[3])
    px(img, 11, 11, g[3])

    # Tufted brass buttons & diamond folds
    for tx, ty in ((10, 9), (13, 11), (16, 9)):
        px(img, tx - 1, ty, g[1])
        px(img, tx + 1, ty, g[1])
        px(img, tx, ty - 1, g[1])
        px(img, tx, ty + 1, g[0])
        px(img, tx - 1, ty - 1, g[4])
        px(img, tx, ty, b[3])

    # 4. Deep-green 3/4 seat top plane (y=14..20) & front cushion apron (y=21..23)
    rect(img, 6, 14, 20, 23, g[0])
    rect(img, 7, 14, 19, 20, g[3])
    hline(img, 7, 19, 14, g[1])
    hline(img, 7, 19, 15, g[2])
    rect(img, 17, 15, 19, 20, g[2])
    vline(img, 19, 14, 20, g[1])

    # Plump lit front-left roll of seat top plane
    hline(img, 8, 16, 18, g[4])
    hline(img, 8, 16, 19, g[4])
    hline(img, 8, 14, 20, g[4])
    hline(img, 9, 12, 19, g[5])

    # Seat front face with brass upholstery tacks
    hline(img, 7, 19, 21, g[2])
    hline(img, 8, 13, 21, g[3])
    hline(img, 7, 19, 22, g[1])
    hline(img, 7, 19, 23, g[0])
    for tack_x in (8, 11, 14, 17):
        px(img, tack_x, 22, b[3])

    # 5. Rolled deep-green left armrest (x=2..7, y=10..23)
    rect(img, 3, 11, 7, 23, g[0])
    rect(img, 2, 13, 6, 20, g[0])
    px(img, 5, 10, g[0])
    px(img, 6, 10, g[0])

    # Left arm 3/4 top plane
    px(img, 5, 11, g[4])
    px(img, 6, 11, g[3])
    rect(img, 3, 12, 6, 16, g[4])
    vline(img, 3, 13, 15, g[5])
    vline(img, 6, 12, 16, g[3])

    # Left arm front scroll bolster & lower side panel
    rect(img, 3, 17, 6, 20, g[2])
    px(img, 3, 17, g[4])
    px(img, 4, 17, g[4])
    px(img, 5, 17, g[3])
    px(img, 3, 18, g[3])
    px(img, 5, 19, g[0])
    px(img, 4, 19, g[1])
    vline(img, 5, 21, 22, g[2])
    vline(img, 6, 21, 22, g[1])

    # 6. Right green arm base (cradling the brass horn)
    rect(img, 19, 14, 23, 23, g[0])
    rect(img, 20, 15, 22, 22, g[1])
    hline(img, 20, 22, 15, g[2])
    px(img, 20, 16, g[2])

    # 7. Large looped brass hunting horn set into right arm
    # Part A: Neck emerging from arm base & flaring into conical bell beside the seat (x=21..30, y=18..27)
    poly(img, [(21, 18), (24, 17), (30, 20), (30, 26), (26, 27), (21, 21)], b[0])
    poly(img, [(22, 19), (24, 18), (29, 20), (28, 25), (25, 26), (22, 21)], b[2])
    # Bright top ridge along conical flare
    poly(img, [(22, 19), (24, 18), (28, 20), (27, 22), (23, 20)], b[3])
    px(img, 23, 19, b[4])
    px(img, 24, 19, b[4])
    px(img, 25, 19, b[4])
    px(img, 26, 20, b[5])
    px(img, 27, 20, b[4])
    # Shaded underside of cone
    px(img, 22, 21, b[1])
    px(img, 23, 22, b[1])
    px(img, 24, 24, b[1])
    px(img, 25, 25, b[1])

    # Part B: Large circular brass loop/coil set into the upper right arm (cx=23.5, cy=13.5)
    cx, cy = 23.5, 13.5
    for y in range(7, 21):
        for x in range(18, 30):
            dist = math.hypot(x - cx, y - cy)
            if dist < 1.85:
                # Clear open center hole of loop where right of backrest
                if x > 21 and y < 15:
                    px(img, x, y, TRANSPARENT)
            elif dist < 2.8:
                px(img, x, y, b[0])
            elif dist <= 4.65:
                # Brass tubing shaded by top-left directional light
                angle_light = (cx - x) + (cy - y)
                if angle_light > 2.8:
                    col = b[4]
                elif angle_light > 0.5:
                    col = b[3]
                elif angle_light > -2.2:
                    col = b[2]
                else:
                    col = b[1]
                px(img, x, y, col)
            elif dist <= 5.55:
                px(img, x, y, b[0])

    # Specular glints on top-left arc of coiled horn
    for gx, gy in ((21, 9), (22, 9), (23, 9), (20, 10), (20, 11)):
        px(img, gx, gy, b[5])

    # Mouthpiece & leadpipe projecting from upper-left of coil
    rect(img, 16, 6, 19, 9, b[0])
    px(img, 19, 6, TRANSPARENT)
    px(img, 16, 9, TRANSPARENT)
    px(img, 17, 7, b[5])
    px(img, 18, 7, b[4])
    px(img, 17, 8, b[3])
    px(img, 18, 8, b[4])
    px(img, 19, 9, b[3])

    # Wooden/green arm saddle clasp anchoring bottom of loop into the chair arm
    rect(img, 20, 17, 23, 19, g[0])
    px(img, 21, 17, g[3])
    px(img, 22, 17, g[2])
    px(img, 21, 18, g[2])
    px(img, 22, 18, g[1])

    # Part C: Wide flared oval bell mouth opening beside the seat (x=25..30, y=20..27)
    for y in range(20, 28):
        for x in range(25, 31):
            # Tilted oval opening
            dx = (x - 27.6) / 2.6
            dy = (y - 23.6) / 3.4
            d = dx * dx + dy * dy
            if d <= 1.15:
                if d > 0.72:
                    px(img, x, y, b[0])
                elif d > 0.36:
                    # Gleaming rolled brass bell rim
                    if x <= 28 and y <= 23:
                        px(img, x, y, b[5] if (x == 27 and y == 21) else b[4])
                    elif y <= 25:
                        px(img, x, y, b[3])
                    else:
                        px(img, x, y, b[2])
                else:
                    # Deep dark interior horn throat
                    if x == 27 and y in (23, 24):
                        px(img, x, y, b[0])
                    elif y == 23:
                        px(img, x, y, b[1])
                    else:
                        px(img, x, y, o[1])

    return img


def draw_biscuit_barrel_cradle() -> Image.Image:
    """32x32: Short oak biscuit barrel lying in a crescent-shaped cradle with its round lid
    slid aside to reveal three thick square oatcakes."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw = PAL["darkwood"]
    ok = PAL["cedar"]
    wd = PAL["wood"]
    st = PAL["steel"]
    ot = PAL["straw"]
    cr = PAL["cream"]
    br = PAL["yellow"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["asphalt"][1]

    # 1. Soft opaque floor contact shadow
    hline(img, 5, 26, 28, sh1)
    hline(img, 4, 27, 29, sh1)
    hline(img, 6, 25, 30, sh1)
    rect(img, 6, 28, 10, 29, sh0)
    rect(img, 20, 28, 24, 29, sh0)

    # 2. Back crescent rail horns of darkwood cradle (3/4 depth)
    # Back-left horn tip & stretcher bar
    rect(img, 3, 9, 5, 15, dw[0])
    vline(img, 4, 10, 14, dw[3])
    px(img, 4, 10, dw[4])
    # Back-right horn tip
    rect(img, 23, 6, 25, 10, dw[0])
    vline(img, 24, 7, 9, dw[2])

    # 3. Short oak biscuit barrel body tilted in cradle (x=5..21, y=3..24)
    # Upper/back cylindrical oak staves (3/4 top plane) + lower belly
    for y in range(3, 25):
        for x in range(5, 22):
            # Combine upper-back head ellipse and front mouth ellipse for plump barrel silhouette
            d_back = ((x - 12.2) / 7.2) ** 2 + ((y - 9.8) / 6.8) ** 2
            d_mid = ((x - 13.0) / 8.0) ** 2 + ((y - 12.5) / 8.5) ** 2
            d_front = ((x - 13.5) / 7.6) ** 2 + ((y - 14.5) / 7.2) ** 2
            d = min(d_back, d_mid, d_front)
            if d <= 1.0:
                if d > 0.80:
                    px(img, x, y, wd[0])
                else:
                    # Directional stave shading from top-left
                    band = (x + y)
                    if band < 20:
                        col = ok[5]
                    elif band < 25:
                        col = ok[4]
                    elif band < 30:
                        col = ok[3]
                    else:
                        col = ok[2]
                    # Angled oak stave plank seams
                    if (x - y // 2) % 3 == 0 and y < 14:
                        col = ok[2] if band < 23 else ok[1]
                    px(img, x, y, col)

    # Curved riveted steel barrel hoop across upper-back 3/4 cylinder
    for y in range(4, 17):
        for x in range(5, 21):
            if img.getpixel((x, y))[3] == 0:
                continue
            d_hoop = ((x - 12.6) / 7.4) ** 2 + ((y - 11.2) / 7.0) ** 2
            if 0.62 <= d_hoop <= 0.88 and y <= 14:
                if d_hoop < 0.68 or d_hoop > 0.83:
                    px(img, x, y, st[1])
                else:
                    px(img, x, y, st[5] if (x + y) < 22 else (st[4] if (x + y) < 27 else st[2]))
    px(img, 9, 5, st[6])
    px(img, 14, 5, st[5])
    px(img, 6, 9, st[5])

    # 4. Wide circular/oval barrel opening facing 3/4 up-front (cx=13.5, cy=14.5)
    for y in range(7, 22):
        for x in range(6, 22):
            d_open = ((x - 13.5) / 7.3) ** 2 + ((y - 14.4) / 6.7) ** 2
            if d_open <= 1.04:
                if d_open > 0.85:
                    # Front steel rim band + dark oak outer outline
                    px(img, x, y, wd[0] if d_open > 0.94 else (st[4] if (x + y) < 26 else st[2]))
                elif d_open > 0.66:
                    # Carved oak barrel mouth chime
                    px(img, x, y, ok[5] if (x + y) < 25 else (ok[4] if (x + y) < 30 else ok[3]))
                elif d_open > 0.56:
                    px(img, x, y, ok[0])
                else:
                    # Deep shaded oak barrel hollow
                    px(img, x, y, wd[0] if y < 14 else wd[1])

    # 5. Three thick square oatcakes revealed inside open barrel mouth
    def draw_oatcake(x0: int, y0: int, w_top: int, h_top: int, bright: bool = False) -> None:
        # Outer dark straw outline around thick square biscuit
        rect(img, x0 - 1, y0 - 1, x0 + w_top, y0 + h_top + 1, ot[0])
        # Thick 2px golden-baked side/front crust
        hline(img, x0, x0 + w_top - 1, y0 + h_top - 1, ot[2])
        hline(img, x0, x0 + w_top - 1, y0 + h_top, ot[1])
        px(img, x0, y0 + h_top - 1, ot[3])
        # Square top biscuit face
        rect(img, x0, y0, x0 + w_top - 1, y0 + h_top - 2, ot[4])
        hline(img, x0, x0 + w_top - 2, y0, ot[5])
        vline(img, x0, y0, y0 + h_top - 3, ot[5])
        if bright:
            px(img, x0, y0, cr[5])
        # Baked oat flecks/docking marks
        px(img, x0 + 2, y0 + 1, ot[3])
        px(img, x0 + w_top - 2, y0 + h_top - 3, ot[3])

    # Oatcake 1 (upper-left), Oatcake 2 (upper-right), Oatcake 3 (front-center)
    draw_oatcake(8, 10, 5, 4, bright=False)
    draw_oatcake(14, 9, 5, 4, bright=False)
    draw_oatcake(10, 14, 6, 5, bright=True)

    # 6. Round oak lid slid aside to the right of the open mouth (cx=25.0, cy=12.0)
    for y in range(6, 19):
        for x in range(20, 31):
            d_lid = ((x - 25.0) / 5.2) ** 2 + ((y - 12.0) / 5.7) ** 2
            if d_lid <= 1.0:
                if d_lid > 0.78:
                    px(img, x, y, wd[0])
                elif d_lid > 0.56:
                    # Iron hoop rim of round lid
                    px(img, x, y, st[5] if (x + y) < 35 else (st[3] if (x + y) < 39 else st[1]))
                else:
                    # Planked oak lid face
                    col = ok[5] if (x + y) < 35 else (ok[4] if (x + y) < 38 else ok[3])
                    if (x - y) in (11, 14):
                        col = ok[2]
                    px(img, x, y, col)

    # Turned brass knob in center of slid-aside round lid
    rect(img, 24, 10, 26, 12, br[0])
    px(img, 24, 10, br[5])
    px(img, 25, 10, br[4])
    px(img, 24, 11, br[4])
    px(img, 25, 11, br[3])

    # 7. Front crescent-shaped darkwood cradle & carved feet (x=2..29, y=12..29)
    # Carved cradle feet under crescent arch
    for fx in (6, 20):
        rect(img, fx, 25, fx + 3, 29, dw[0])
        vline(img, fx + 1, 26, 28, dw[4] if fx == 6 else dw[3])
        vline(img, fx + 2, 26, 28, dw[2] if fx == 6 else dw[1])

    # Continuous U-crescent cradle beam hugging the barrel
    for x in range(2, 30):
        dx = (x - 15.5) / 13.0
        if abs(dx) > 1.02:
            continue
        # Inner and outer parabolic/circular crescent curves
        y_top = int(round(23.5 - 11.2 * (dx * dx)))
        thickness = 4 if abs(dx) < 0.72 else (3 if abs(dx) < 0.90 else 2)
        y_bot = y_top + thickness

        px(img, x, y_top, dw[0])
        px(img, x, y_bot, dw[0])
        for y in range(y_top + 1, y_bot):
            if y == y_top + 1:
                # Top bevel of crescent catching top-left light
                col = dw[5] if x < 16 else dw[4]
            elif y == y_bot - 1 and thickness >= 4:
                col = dw[1]
            else:
                col = dw[3] if x < 18 else dw[2]
            px(img, x, y, col)

    # Close crescent horn tips crisply at left (x=2) and right (x=29)
    vline(img, 2, 12, 15, dw[0])
    px(img, 3, 12, dw[0])
    px(img, 3, 13, dw[5])
    vline(img, 29, 12, 15, dw[0])
    px(img, 28, 12, dw[0])
    px(img, 28, 13, dw[4])

    return img


def draw_acorn_washstand() -> Image.Image:
    """32x32: Acorn-cap basin carved from dark oak resting on three branch legs,
    with a pale oval of water above the deeply scalloped front rim."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["asphalt"][1]

    # 1. Soft tripod contact shadow on floor
    rect(img, 13, 25, 18, 27, sh1)
    hline(img, 14, 17, 26, sh0)
    rect(img, 4, 28, 27, 29, sh1)
    hline(img, 6, 25, 30, sh1)
    hline(img, 10, 21, 27, sh1)
    rect(img, 5, 28, 8, 29, sh0)
    rect(img, 23, 28, 26, 29, sh0)

    # 2. Three gnarled branch legs (tripod perspective)
    # Leg 3: Back-center branch leg (further back, reaches y=26)
    rect(img, 14, 20, 17, 26, dw[0])
    vline(img, 15, 21, 25, dw[3])
    vline(img, 16, 21, 25, dw[2])
    # Small bark knot on back leg
    px(img, 18, 23, dw[0])
    px(img, 17, 23, dw[3])

    # Leg 1: Front-left branch leg (curves out from x=8..11, y=19 down to x=5..8, y=29)
    left_centers = {
        19: 9, 20: 9, 21: 8, 22: 8, 23: 7, 24: 7, 25: 7, 26: 6, 27: 6, 28: 6, 29: 6
    }
    for y, cx_leg in left_centers.items():
        px(img, cx_leg - 1, y, dw[0])
        px(img, cx_leg + 2, y, dw[0])
        if y == 29:
            px(img, cx_leg, y, dw[0])
            px(img, cx_leg + 1, y, dw[0])
        else:
            px(img, cx_leg, y, wd[4] if y < 25 else dw[5])
            px(img, cx_leg + 1, y, dw[3])
    # Pruned twig offshoot on outer-left branch
    px(img, 4, 22, dw[0])
    px(img, 5, 22, dw[0])
    px(img, 4, 23, dw[0])
    px(img, 5, 23, wd[4])
    px(img, 4, 24, dw[0])

    # Leg 2: Front-right branch leg (curves out from x=20..23, y=19 down to x=23..26, y=29)
    right_centers = {
        19: 21, 20: 21, 21: 22, 22: 22, 23: 23, 24: 23, 25: 23, 26: 24, 27: 24, 28: 24, 29: 24
    }
    for y, cx_leg in right_centers.items():
        px(img, cx_leg - 1, y, dw[0])
        px(img, cx_leg + 2, y, dw[0])
        if y == 29:
            px(img, cx_leg, y, dw[0])
            px(img, cx_leg + 1, y, dw[0])
        else:
            px(img, cx_leg, y, dw[4])
            px(img, cx_leg + 1, y, dw[2] if y < 26 else dw[1])
    # Pruned twig offshoot on outer-right branch
    px(img, 26, 23, dw[0])
    px(img, 27, 23, dw[0])
    px(img, 27, 24, dw[0])
    px(img, 26, 24, dw[4])
    px(img, 27, 25, dw[0])

    # Forked branch collar & acorn-cap apex stem nub beneath bowl
    rect(img, 13, 20, 18, 22, dw[0])
    hline(img, 14, 17, 21, dw[3])
    px(img, 14, 21, dw[4])

    # 3. Upper back rim & dark oak interior wall (x=3..28, y=3..15)
    for y in range(3, 16):
        for x in range(3, 29):
            d_rim = ((x - 15.5) / 12.6) ** 2 + ((y - 9.4) / 5.8) ** 2
            if d_rim <= 1.05:
                if d_rim > 0.86:
                    px(img, x, y, dw[0])
                elif d_rim > 0.68:
                    # Carved oak back rim top bevel
                    px(img, x, y, wd[4] if x < 14 else (dw[5] if x < 21 else dw[3]))
                else:
                    # Wet dark oak inner basin wall
                    px(img, x, y, dw[1] if x < 20 else dw[3])

    # 4. Pale oval of water filling the basin (x=5..26, y=6..14)
    for y in range(6, 15):
        for x in range(5, 27):
            d_water = ((x - 15.5) / 10.6) ** 2 + ((y - 9.8) / 4.2) ** 2
            if d_water <= 1.0:
                if d_water > 0.78:
                    # Subtle cool meniscus against dark oak wall
                    px(img, x, y, gl[4] if (y <= 7 and x < 19) else gl[5])
                elif d_water > 0.52:
                    px(img, x, y, gl[6])
                elif 0.20 <= d_water <= 0.36:
                    # Pale concentric oval water ripple
                    px(img, x, y, cw[5])
                else:
                    px(img, x, y, cw[4])

    # Crisp specular water surface glints
    for wx, wy in ((10, 8), (11, 8), (12, 8), (9, 9), (10, 9), (19, 9), (20, 9)):
        px(img, wx, wy, wh[6])

    # 5. Deeply scalloped front rim & diamond-scaled acorn-cap dark oak basin (x=3..28, y=9..21)
    # Explicit 3-pixel-deep scallop wave across front rim (crests at y=11, deep U-scallops at y=14)
    rim_y = {
        3: 9,
        4: 10, 5: 11, 6: 13, 7: 12,
        8: 11, 9: 11,
        10: 12, 11: 14, 12: 12,
        13: 11, 14: 11,
        15: 12, 16: 14, 17: 12,
        18: 11, 19: 11,
        20: 12, 21: 14, 22: 12,
        23: 11, 24: 11,
        25: 12, 26: 13, 27: 11,
        28: 9,
    }
    bowl_bot = {
        3: 12, 4: 15, 5: 17, 6: 18, 7: 19, 8: 19, 9: 20, 10: 20,
        11: 21, 12: 21, 13: 21, 14: 21, 15: 21, 16: 21, 17: 21, 18: 21, 19: 21, 20: 21,
        21: 20, 22: 20, 23: 19, 24: 19, 25: 18, 26: 17, 27: 15, 28: 12,
    }

    for x in range(3, 29):
        yt = rim_y[x]
        yb = bowl_bot[x]
        for y in range(yt, yb + 1):
            if x in (3, 28) or y == yb:
                px(img, x, y, dw[0])
            elif y == yt:
                # Crisp dark inner edge of deeply scalloped front rim against pale water
                px(img, x, y, dw[0] if x in (4, 27) else dw[1])
            elif y == yt + 1:
                # Carved oak highlight following every deep scallop lobe & dip
                if x < 13:
                    col = wd[5]
                elif x < 20:
                    col = wd[4]
                elif x < 25:
                    col = dw[5]
                else:
                    col = dw[3]
                px(img, x, y, col)
            elif y == yt + 2 and y < yb:
                # Under-lip shadow groove emphasizing deep scalloped overhang
                px(img, x, y, dw[2] if x < 16 else dw[1])
            else:
                # Carved rough acorn-cap cupule scales shaded from top-left
                row_idx = y - 14
                offset = (row_idx % 2) * 2
                cell = (x + offset) % 3
                if x < 12:
                    col = wd[4] if cell == 0 else (dw[4] if cell == 1 else dw[2])
                elif x < 20:
                    col = dw[5] if cell == 0 else (dw[3] if cell == 1 else dw[1])
                else:
                    col = dw[3] if cell == 0 else (dw[2] if cell == 1 else dw[1])
                if y == yb - 1:
                    col = dw[2] if x < 13 else dw[1]
                px(img, x, y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-horn-backed-settle": draw_horn_backed_settle(),
        "fa-lodge-biscuit-barrel-cradle": draw_biscuit_barrel_cradle(),
        "fa-lodge-acorn-washstand": draw_acorn_washstand(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()