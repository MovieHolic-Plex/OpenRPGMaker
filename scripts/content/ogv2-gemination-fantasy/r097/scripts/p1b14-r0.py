import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(16034)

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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(draw, x0, y0, x1, y1, fill=None, outline=None):
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def build_robed_lyrist():
    """32x48: Seated limestone priest holding square-topped lyre across one knee."""
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    con = PAL["concrete"]
    stn = PAL["stone"]
    strw = PAL["straw"]
    crm = PAL["cream"]

    # 1. Contact shadow beneath low plinth
    hline(img, 4, 27, 45, ink[0])
    hline(img, 3, 28, 44, pav[0])
    px(img, 2, 43, pav[0])
    px(img, 29, 43, pav[0])

    # 2. Low stone plinth (3/4 top plane y=34..39, front face y=40..44)
    # Top plane with chamfered corners
    rect(draw, 4, 34, 27, 39, fill=pav[4])
    vline(img, 3, 35, 39, pav[0])
    vline(img, 28, 35, 39, pav[0])
    hline(img, 4, 27, 34, pav[0])
    # Top-plane left-to-right lighting
    rect(draw, 4, 35, 11, 38, fill=pav[5])
    rect(draw, 12, 35, 20, 38, fill=pav[4])
    rect(draw, 21, 35, 27, 38, fill=pav[3])
    hline(img, 4, 13, 39, pav[6])
    hline(img, 14, 22, 39, pav[5])
    hline(img, 23, 27, 39, pav[4])

    # Plinth front vertical face
    rect(draw, 4, 40, 11, 43, fill=pav[3])
    rect(draw, 12, 40, 20, 43, fill=pav[2])
    rect(draw, 21, 40, 27, 43, fill=pav[1])
    vline(img, 3, 40, 43, pav[0])
    vline(img, 28, 40, 43, pav[0])
    hline(img, 4, 27, 44, pav[0])
    # Stone masonry block joints on plinth front
    vline(img, 9, 40, 43, pav[1])
    px(img, 10, 41, pav[4])
    vline(img, 20, 40, 43, pav[0])
    px(img, 21, 41, pav[2])
    # Subtle plinth surface shadow around robe pool
    hline(img, 5, 26, 36, pav[2])
    hline(img, 5, 26, 37, pav[2])
    px(img, 5, 38, pav[3])
    px(img, 26, 38, pav[1])

    # 3. Seated priest torso, shoulders, and draped lap (limestone concrete ramp)
    # Torso & shoulders (3/4 top shoulder plane y=12..15)
    draw.polygon([(9, 14), (13, 12), (22, 12), (26, 14), (27, 23), (8, 23)], fill=con[4])
    # Top of shoulders lit from top-left
    hline(img, 11, 15, 12, con[0])
    hline(img, 20, 23, 12, con[0])
    px(img, 10, 13, con[0])
    px(img, 9, 14, con[0])
    px(img, 24, 13, con[0])
    px(img, 25, 13, con[0])
    px(img, 26, 14, con[0])
    rect(draw, 10, 13, 15, 15, fill=con[6])
    rect(draw, 16, 13, 21, 15, fill=con[5])
    rect(draw, 22, 14, 25, 16, fill=con[4])

    # Priest's viewer-right sleeve & arm (on x=22..28, y=15..23)
    draw.polygon([(23, 14), (26, 14), (28, 18), (27, 23), (21, 23)], fill=con[3])
    vline(img, 27, 15, 17, con[0])
    vline(img, 28, 18, 21, con[0])
    px(img, 27, 22, con[0])
    vline(img, 23, 15, 20, con[4])
    vline(img, 25, 16, 21, con[2])
    vline(img, 26, 17, 22, con[1])

    # Recessed chest shadow behind lyre so the lyre's broad opening has clear depth
    rect(draw, 9, 15, 16, 23, fill=con[2])
    rect(draw, 9, 15, 12, 20, fill=con[1])
    vline(img, 14, 16, 22, con[3])
    # Diagonal robe folds on right chest
    draw.line([(17, 15), (21, 22)], fill=con[5])
    draw.line([(18, 15), (22, 22)], fill=con[3])
    draw.line([(20, 14), (23, 20)], fill=con[2])

    # 4. Seated knees, shins, and pooled robe hem over plinth
    # Base lap mass
    draw.polygon([(7, 25), (24, 25), (25, 36), (6, 36)], fill=con[4])

    # Viewer-left knee (priest's right knee, supporting lyre at x=7..15, y=26..36)
    rect(draw, 8, 26, 14, 28, fill=con[6])  # 3/4 knee top plane
    hline(img, 8, 14, 27, con[2])           # Contact shadow under lyre base
    hline(img, 9, 15, 28, con[3])
    rect(draw, 8, 29, 11, 35, fill=con[5])  # Lit left shin pleat
    rect(draw, 12, 29, 14, 35, fill=con[4])
    vline(img, 10, 30, 35, con[6])
    vline(img, 7, 27, 35, con[0])

    # Central lap valley between knees
    vline(img, 15, 27, 36, con[1])
    vline(img, 16, 28, 35, con[2])

    # Viewer-right knee (priest's left knee, 3/4 top plane clearly visible at y=25..28)
    rect(draw, 17, 25, 23, 28, fill=con[5])
    hline(img, 17, 21, 25, con[6])
    hline(img, 18, 22, 26, con[6])
    px(img, 23, 26, con[4])
    rect(draw, 17, 29, 20, 35, fill=con[4])
    rect(draw, 21, 29, 23, 35, fill=con[3])
    vline(img, 23, 29, 35, con[2])
    vline(img, 19, 29, 35, con[5])
    vline(img, 24, 26, 34, con[0])

    # Pooled robe hem spreading across plinth top (y=35..39) & cascading over front edge (y=39..42)
    # 4 scalloped limestone drapery lobes
    # Left pool lobe
    rect(draw, 6, 35, 10, 39, fill=con[5])
    hline(img, 7, 9, 36, con[6])
    px(img, 5, 36, con[0])
    vline(img, 5, 37, 38, con[0])
    hline(img, 6, 9, 39, con[4])
    hline(img, 6, 9, 40, con[0])
    px(img, 7, 41, pav[1])  # Cast shadow on plinth front

    # Mid-left cascading pool lobe
    rect(draw, 10, 35, 15, 40, fill=con[5])
    vline(img, 10, 36, 39, con[2])
    vline(img, 11, 36, 39, con[6])
    vline(img, 12, 36, 40, con[6])
    hline(img, 11, 14, 41, con[3])
    hline(img, 10, 14, 42, con[0])
    hline(img, 11, 14, 43, pav[1])

    # Mid-right cascading pool lobe
    rect(draw, 15, 35, 20, 40, fill=con[4])
    vline(img, 15, 36, 40, con[1])
    vline(img, 16, 36, 40, con[5])
    vline(img, 17, 36, 39, con[5])
    vline(img, 19, 36, 40, con[3])
    hline(img, 16, 19, 41, con[2])
    hline(img, 15, 19, 42, con[0])
    hline(img, 16, 19, 43, pav[0])

    # Right pool lobe
    rect(draw, 20, 35, 25, 39, fill=con[3])
    vline(img, 20, 36, 39, con[1])
    vline(img, 21, 36, 38, con[4])
    vline(img, 24, 36, 39, con[2])
    vline(img, 26, 36, 38, con[0])
    px(img, 25, 35, con[0])
    hline(img, 20, 25, 40, con[0])
    hline(img, 21, 24, 41, pav[0])

    # 5. Limestone priest head (x=13..22, y=2..13, 3/4 top crown visible)
    # Top dome of head
    hline(img, 15, 20, 2, stn[0])
    px(img, 14, 3, stn[0])
    px(img, 21, 3, stn[0])
    hline(img, 15, 18, 3, stn[6])
    hline(img, 19, 20, stn[5][0] and 3 or 3, stn[5])
    hline(img, 14, 18, 4, stn[6])
    hline(img, 19, 21, 4, stn[5])
    px(img, 13, 4, stn[0])
    px(img, 22, 4, stn[0])

    # Carved temple circlet / headband at y=5..6
    px(img, 13, 5, con[0])
    hline(img, 14, 17, 5, con[6])
    hline(img, 18, 20, 5, con[5])
    px(img, 21, 5, con[3])
    px(img, 22, 5, con[0])
    px(img, 13, 6, stn[0])
    hline(img, 14, 17, 6, con[4])
    hline(img, 18, 21, 6, con[2])
    px(img, 22, 6, stn[0])

    # Face (turned slightly toward lyre on left)
    vline(img, 13, 7, 10, stn[0])
    vline(img, 22, 7, 10, stn[0])
    hline(img, 14, 18, 7, stn[5])
    hline(img, 19, 21, 7, stn[4])
    # Eyes & nose bridge
    px(img, 14, 8, stn[4])
    px(img, 15, 8, stn[1])  # Left eye
    px(img, 16, 8, stn[6])  # Nose bridge
    px(img, 17, 8, stn[5])
    px(img, 18, 8, stn[1])  # Right eye
    px(img, 19, 8, stn[4])
    px(img, 20, 8, stn[3])
    px(img, 21, 8, stn[4])  # Ear
    # Nose tip & cheeks
    px(img, 14, 9, stn[4])
    px(img, 15, 9, stn[5])
    px(img, 16, 9, stn[6])  # Nose tip
    px(img, 17, 9, stn[4])
    px(img, 18, 9, stn[4])
    px(img, 19, 9, stn[3])
    px(img, 20, 9, stn[2])
    px(img, 21, 9, stn[3])

    # Serene carved limestone beard & neck (y=10..13)
    hline(img, 14, 17, 10, con[5])
    hline(img, 18, 20, 10, con[4])
    px(img, 21, 10, con[2])
    px(img, 13, 11, con[0])
    hline(img, 14, 17, 11, con[6])
    hline(img, 18, 20, 11, con[4])
    px(img, 21, 11, con[0])
    px(img, 14, 12, con[0])
    hline(img, 15, 17, 12, con[5])
    hline(img, 18, 19, 12, con[3])
    px(img, 20, 12, con[0])
    hline(img, 15, 19, 13, con[1])  # Beard shadow on collar

    # 6. Square-topped lyre across viewer-left knee (x=4..18, y=11..27)
    # Clear broad opening inside x=8..14, y=14..22!
    # Carve top-left corner of opening to transparent air where torso doesn't reach (x=8..9, y=14..17)
    for yy in range(14, 18):
        px(img, 8, yy, TRANSPARENT)
        if yy < 16:
            px(img, 9, yy, TRANSPARENT)

    # Square-topped crossbar (yoke) with sharp 90-degree corners
    rect(draw, 4, 11, 18, 13, fill=strw[4], outline=strw[0])
    hline(img, 5, 12, 12, strw[5])
    hline(img, 13, 17, 12, strw[4])
    px(img, 5, 13, strw[4])
    px(img, 6, 13, strw[5])
    px(img, 7, 13, strw[0])
    px(img, 15, 13, strw[0])
    px(img, 16, 13, strw[4])
    px(img, 17, 13, strw[3])

    # Left vertical arm (x=5..7, y=13..23)
    vline(img, 5, 13, 23, strw[0])
    vline(img, 6, 13, 23, strw[5])
    vline(img, 7, 14, 22, strw[0])
    px(img, 6, 21, strw[4])
    px(img, 6, 22, strw[4])

    # Right vertical arm (x=15..17, y=13..23)
    vline(img, 15, 14, 22, strw[0])
    vline(img, 16, 13, 23, strw[4])
    vline(img, 17, 13, 23, strw[0])
    vline(img, 16, 19, 23, strw[3])

    # Soundbox base resting across the knee (x=5..17, y=23..27)
    rect(draw, 5, 23, 17, 27, fill=strw[4], outline=strw[0])
    hline(img, 6, 12, 24, strw[5])  # Top 3/4 plane of soundbox
    hline(img, 13, 16, 24, strw[4])
    hline(img, 6, 10, 25, strw[4])
    hline(img, 11, 13, 25, strw[1])  # Bridge / string anchor
    hline(img, 14, 16, 25, strw[3])
    hline(img, 6, 10, 26, strw[3])
    hline(img, 11, 13, 26, strw[2])
    hline(img, 14, 16, 26, strw[2])

    # Strings inside the broad opening (x=8..14, y=14..22 -> 7x9 wide open interior)
    vline(img, 10, 14, 22, crm[5])
    vline(img, 12, 14, 22, crm[4])

    # 7. Priest's hands holding and plucking the lyre
    # Viewer-left hand steadying outer-left lyre arm (x=3..5, y=17..20)
    vline(img, 3, 18, 20, stn[0])
    px(img, 4, 17, stn[0])
    px(img, 4, 18, stn[6])
    px(img, 5, 18, stn[5])
    px(img, 4, 19, stn[5])
    px(img, 5, 19, stn[4])
    px(img, 4, 20, stn[3])
    px(img, 4, 21, stn[0])

    # Viewer-right forearm & hand reaching across to pluck strings (x=13..23, y=19..22)
    rect(draw, 18, 19, 23, 22, fill=con[5])
    hline(img, 18, 22, 19, con[0])
    hline(img, 18, 23, 22, con[3])
    hline(img, 18, 23, 23, con[0])
    # Plucking limestone hand overlapping right arm of lyre into edge of opening
    px(img, 14, 19, stn[0])
    hline(img, 15, 17, 19, stn[6])
    px(img, 13, 20, stn[6])  # Finger plucking near string x=12
    hline(img, 14, 16, 20, stn[5])
    px(img, 17, 20, stn[4])
    hline(img, 14, 17, 21, stn[3])
    px(img, 13, 21, stn[0])
    hline(img, 14, 17, 22, stn[0])

    return img


def draw_scallop_leaf(img, cx, y_top, y_bot, half_w, cha, light_shift=0):
    """Draws one broad overlapping bronze lotus leaf projecting like a scallop."""
    h = max(1, y_bot - y_top)
    spans = {}
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        # Swells wide across upper-mid, rounds to a broad scallop tip at bottom
        profile = math.sin(t * math.pi * 0.86 + 0.14)
        w = max(1.2, half_w * profile)
        x0 = int(round(cx - w))
        x1 = int(round(cx + w))
        spans[y] = (x0, x1)

    # Interior shading with bronze luster
    for y in range(y_top, y_bot + 1):
        x0, x1 = spans[y]
        t = (y - y_top) / h
        for x in range(x0, x1 + 1):
            rel_x = (x - cx) / max(1.0, half_w)
            # Top-left lighting + center rib specular
            shade = 5 + light_shift
            if rel_x < -0.25 and t < 0.7:
                shade = 6 + light_shift
            elif rel_x > 0.35 or t > 0.82:
                shade = 3 + light_shift
            elif rel_x > 0.1:
                shade = 4 + light_shift
            # Central subtle bronze lotus vein
            if abs(x - cx) == 0 and 0.2 <= t <= 0.78:
                shade = min(7, shade + 1)
            shade = max(1, min(7, shade))
            px(img, x, y, cha[shade])

    # Crisp dark bronze outline (cha[0]) around the entire petal
    for y in range(y_top, y_bot + 1):
        x0, x1 = spans[y]
        if y == y_top or y == y_bot:
            hline(img, x0, x1, y, cha[0])
        else:
            px(img, x0, y, cha[0])
            px(img, x1, y, cha[0])
            prev_x0, prev_x1 = spans[y - 1]
            next_x0, next_x1 = spans[y + 1]
            for xx in range(x0, prev_x0):
                px(img, xx, y, cha[0])
            for xx in range(prev_x1 + 1, x1 + 1):
                px(img, xx, y, cha[0])
            for xx in range(x0, next_x0):
                px(img, xx, y, cha[0])
            for xx in range(next_x1 + 1, x1 + 1):
                px(img, xx, y, cha[0])


def build_lotus_seat_drum():
    """32x32: Low green drum on flat base, cream hide top edged by overlapping bronze leaves."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    grn = PAL["green"]
    cha = PAL["cha"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow under flat base
    hline(img, 8, 23, 30, ink[0])
    hline(img, 6, 25, 29, ink[0])
    px(img, 5, 29, pav[0])
    px(img, 26, 29, pav[0])
    px(img, 5, 28, pav[0])
    px(img, 26, 28, pav[0])

    # 2. Low green drum body (y=14..26) & flat base (y=26..29)
    # Rounded squat drum barrel tapering gently to flat base
    body_rows = {
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
    }
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, grn[0])
            else:
                # Cylindrical top-left lighting across drum belly
                if x <= 6:
                    c = grn[3]
                elif x <= 11:
                    c = grn[4]
                elif x <= 17:
                    c = grn[3]
                elif x <= 22:
                    c = grn[2]
                else:
                    c = grn[1]
                # Specular vertical sheen on front-left belly
                if x in (8, 9) and 18 <= y <= 23:
                    c = grn[5]
                # Subtle carved lathe groove at y=24
                if y == 24 and x0 < x < x1:
                    c = grn[2] if x < 16 else grn[1]
                px(img, x, y, c)

    # Flat base molding (y=26..29, unmistakable flat bottom resting on ground)
    # Upper base crease y=26
    px(img, 6, 26, grn[0])
    hline(img, 7, 13, 26, grn[2])
    hline(img, 14, 24, 26, grn[1])
    px(img, 25, 26, grn[0])

    # Flat base foot ring y=27..28
    for y in (27, 28):
        px(img, 6, y, grn[0])
        hline(img, 7, 11, y, grn[4] if y == 27 else grn[3])
        hline(img, 12, 17, y, grn[3] if y == 27 else grn[2])
        hline(img, 18, 22, y, grn[2] if y == 27 else grn[1])
        hline(img, 23, 24, y, grn[1])
        px(img, 25, y, grn[0])

    # Crisp flat horizontal bottom outline at y=29 (18px flat span)
    hline(img, 7, 24, 29, grn[0])

    # 3. Back bronze lotus collar & side-back projecting leaf scallops
    fill_ellipse(img, 15.5, 7.5, 11.8, 5.5, cha[0])
    fill_ellipse(img, 15.5, 7.5, 10.8, 4.6, cha[4])
    # Small scalloped bronze leaf tips projecting on back-left & back-right
    draw_scallop_leaf(img, 4.0, 6, 11, 2.2, cha, light_shift=1)
    draw_scallop_leaf(img, 27.0, 6, 11, 2.2, cha, light_shift=-1)

    # 4. Cast shadows on green drum directly beneath projecting front bronze leaves
    draw_shadow_arcs = [
        (5, 17, 8),
        (10, 19, 13),
        (14, 20, 17),
        (18, 19, 21),
        (23, 17, 26),
    ]
    for sx0, sy, sx1 in draw_shadow_arcs:
        for sx in range(sx0, sx1 + 1):
            if 4 < sx < 27:
                px(img, sx, sy, grn[1] if sx < 17 else grn[0])
                if sy - 1 >= 15:
                    px(img, sx, sy - 1, grn[0])

    # 5. Broad overlapping bronze leaves projecting like scallops around the front
    # Layer A: Outer-left and outer-right front-side leaves (projecting to x=2 and x=29)
    draw_scallop_leaf(img, 5.5, 9, 16, 3.6, cha, light_shift=1)
    draw_scallop_leaf(img, 25.5, 9, 16, 3.6, cha, light_shift=-2)

    # Layer B: Mid-left and mid-right leaves overlapping Layer A
    draw_scallop_leaf(img, 10.0, 10, 18, 4.3, cha, light_shift=1)
    draw_scallop_leaf(img, 21.0, 10, 18, 4.3, cha, light_shift=-1)

    # Layer C: Center-front broad hero leaf overlapping both Mid-left and Mid-right
    draw_scallop_leaf(img, 15.5, 11, 19, 4.7, cha, light_shift=0)

    # 6. Cream hide top plane (x=5..26, y=3..12 -> ~36% of drum height in 3/4 view)
    # Outer dark hide tuck rim
    fill_ellipse(img, 15.5, 7.6, 10.6, 4.7, crm[0])
    # Main taut cream hide surface
    fill_ellipse(img, 15.5, 7.5, 9.7, 3.9, crm[5])
    # Bright top-left lit hide zone
    fill_ellipse(img, 13.5, 6.8, 6.8, 2.7, crm[6])
    # Subtle lower-right shading & rim tension gradient on hide
    for y in range(4, 13):
        for x in range(5, 27):
            c = img.getpixel((x, y))
            if c in (crm[5], crm[6]):
                dx = (x - 15.5) / 9.7
                dy = (y - 7.5) / 3.9
                d2 = dx * dx + dy * dy
                if d2 > 0.74 and (dx + dy > 0.15):
                    px(img, x, y, crm[3])
                elif dx + dy > 0.45:
                    px(img, x, y, crm[4])
            elif c == crm[0] and y <= 6 and x <= 19:
                # Top-back rim tuck slightly softer brown-cream
                px(img, x, y, crm[1])

    # Small bronze/hide tack accents around hide perimeter
    for tx, ty in [(8, 6), (12, 5), (17, 5), (22, 6), (23, 8), (20, 10), (15, 11), (10, 10), (7, 8)]:
        px(img, tx, ty, crm[2])

    return img


def build_braided_loaf_offering():
    """32x16: Chestnut-brown 3-lobed knot loaf on low white slab, pale cut end & braid gap."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    wht = PAL["white"]
    flw = PAL["floorwood"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow at y=14
    hline(img, 3, 28, 14, pav[0])
    hline(img, 8, 23, 14, ink[0])
    px(img, 2, 13, pav[0])
    px(img, 29, 13, pav[0])

    # 2. Low white stone slab (3/4 top plane y=6..10, front face y=11..13)
    # Top plane
    hline(img, 3, 28, 6, wht[0])
    rect(draw, 2, 7, 29, 10, fill=wht[5])
    vline(img, 2, 7, 7, wht[0])
    vline(img, 29, 7, 7, wht[0])
    vline(img, 1, 8, 11, wht[0])
    vline(img, 30, 8, 11, wht[0])

    # Top-plane left-to-right white marble lighting
    rect(draw, 2, 7, 13, 9, fill=wht[6])
    rect(draw, 14, 7, 22, 9, fill=wht[5])
    rect(draw, 23, 7, 29, 9, fill=wht[4])
    # Bright front bevel lip of slab top at y=10
    hline(img, 2, 19, 10, wht[6])
    hline(img, 20, 29, 10, wht[5])

    # Front vertical face of low white slab (y=11..12) + bottom outline (y=13)
    hline(img, 2, 11, 11, wht[3])
    hline(img, 12, 21, 11, wht[2])
    hline(img, 22, 29, 11, wht[1])
    px(img, 2, 12, wht[0])
    hline(img, 3, 11, 12, wht[2])
    hline(img, 12, 21, 12, wht[1])
    hline(img, 22, 28, 12, wht[1])
    px(img, 29, 12, wht[0])
    hline(img, 3, 28, 13, wht[0])
    # Subtle stone vein/notch on front edge
    px(img, 11, 11, wht[1])
    px(img, 12, 11, wht[4])
    px(img, 23, 11, wht[0])

    # Slab surface cast shadows around loaf lobes (leaving clear lit tunnel gap at x=15..17)
    hline(img, 5, 8, 9, wht[3])
    hline(img, 7, 13, 10, wht[2])
    hline(img, 19, 26, 9, wht[2])
    hline(img, 18, 25, 10, wht[2])

    # 3. Chestnut-brown three-lobed knot loaf (floorwood ramp)
    # Lobe 1: Top-center / back lobe (x=11..19, y=1..5)
    hline(img, 13, 17, 1, flw[0])
    px(img, 12, 2, flw[0])
    hline(img, 13, 15, 2, flw[5])  # Glossy baked top highlight
    hline(img, 16, 17, 2, flw[4])
    px(img, 18, 2, flw[0])
    px(img, 11, 3, flw[0])
    hline(img, 12, 14, 3, flw[4])
    hline(img, 15, 17, 3, flw[3])
    px(img, 18, 3, flw[2])
    px(img, 19, 3, flw[0])
    hline(img, 12, 18, 4, flw[2])

    # Lobe 2: Thick left lobe curving forward into the pale cut end (x=4..13, y=3..10)
    hline(img, 6, 10, 3, flw[0])
    px(img, 5, 4, flw[0])
    hline(img, 6, 8, 4, flw[5])
    hline(img, 9, 10, 4, flw[4])
    px(img, 11, 4, flw[1])  # Braid tuck seam
    px(img, 4, 5, flw[0])
    hline(img, 5, 7, 5, flw[5])
    hline(img, 8, 10, 5, flw[4])
    px(img, 4, 6, flw[0])
    hline(img, 5, 7, 6, flw[4])
    px(img, 8, 6, flw[3])
    px(img, 4, 7, flw[0])
    hline(img, 5, 6, 7, flw[3])
    px(img, 7, 7, flw[2])
    px(img, 5, 8, flw[0])
    hline(img, 6, 7, 8, flw[1])
    hline(img, 6, 7, 9, flw[0])

    # Lobe 3: Thick right lobe (x=19..27, y=3..9)
    hline(img, 21, 25, 3, flw[0])
    px(img, 20, 4, flw[1])  # Braid tuck seam
    hline(img, 21, 23, 4, flw[4])
    hline(img, 24, 25, 4, flw[3])
    px(img, 26, 4, flw[0])
    hline(img, 21, 23, 5, flw[4])
    hline(img, 24, 25, 5, flw[3])
    px(img, 26, 5, flw[2])
    px(img, 27, 5, flw[0])
    hline(img, 22, 24, 6, flw[3])
    hline(img, 25, 26, 6, flw[2])
    px(img, 27, 6, flw[0])
    hline(img, 22, 24, 7, flw[2])
    hline(img, 25, 26, 7, flw[1])
    px(img, 27, 7, flw[0])
    hline(img, 21, 25, 8, flw[1])
    px(img, 26, 8, flw[0])
    hline(img, 19, 25, 9, flw[0])

    # Crossing central braid arching from (12,4) over to right-front (18..22, 6..9),
    # leaving an unmistakable open gap underneath at x=15..17, y=8..9!
    hline(img, 12, 14, 4, flw[4])
    px(img, 15, 4, flw[1])
    hline(img, 16, 18, 4, flw[4])
    px(img, 19, 4, flw[2])

    px(img, 11, 5, flw[1])
    hline(img, 12, 15, 5, flw[5])  # Glossy crest of crossing braid arch
    hline(img, 16, 18, 5, flw[4])
    px(img, 19, 5, flw[3])
    px(img, 20, 5, flw[1])

    px(img, 13, 6, flw[2])
    hline(img, 14, 17, 6, flw[4])
    hline(img, 18, 20, 6, flw[3])
    px(img, 21, 6, flw[1])

    # Underside outline of overarching crossing braid at y=7 (above gap) + right landing
    px(img, 14, 7, flw[0])
    hline(img, 15, 17, 7, flw[0])  # Bottom edge of raised braid bridge
    hline(img, 18, 20, 7, flw[3])
    px(img, 21, 7, flw[2])

    # Explicit small gap under the crossing braid at x=15..17, y=8..9 showing shadowed white slab
    px(img, 14, 8, wht[2])
    px(img, 15, 8, wht[2])
    px(img, 16, 8, wht[3])
    px(img, 17, 8, wht[2])
    px(img, 14, 9, wht[4])
    px(img, 15, 9, wht[5])
    px(img, 16, 9, wht[4])
    px(img, 17, 9, wht[3])

    # Right landing of crossing braid beside the gap (x=18..21, y=8..9)
    px(img, 18, 8, flw[0])
    hline(img, 19, 20, 8, flw[2])
    px(img, 21, 8, flw[1])
    hline(img, 18, 21, 9, flw[0])

    # 4. Pale cut end facing forward on front-left strand (x=8..13, y=6..10)
    # Crust rim framing the cut face
    hline(img, 9, 12, 6, flw[2])
    px(img, 8, 7, flw[1])
    px(img, 8, 8, flw[1])
    px(img, 8, 9, flw[0])
    px(img, 13, 7, flw[1])
    px(img, 13, 8, flw[0])
    px(img, 13, 9, flw[0])
    hline(img, 9, 12, 10, flw[0])

    # Soft pale crumb interior (x=9..12, y=7..9)
    px(img, 9, 7, crm[6])
    px(img, 10, 7, crm[6])
    px(img, 11, 7, crm[5])
    px(img, 12, 7, crm[4])

    px(img, 9, 8, crm[5])
    px(img, 10, 8, crm[4])  # Tiny crumb pore texture
    px(img, 11, 8, crm[6])
    px(img, 12, 8, crm[4])

    px(img, 9, 9, crm[4])
    px(img, 10, 9, crm[4])
    px(img, 11, 9, crm[3])
    px(img, 12, 9, crm[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-robed-lyrist", (32, 48), build_robed_lyrist()),
        ("fa-temple-lotus-seat-drum", (32, 32), build_lotus_seat_drum()),
        ("fa-temple-braided-loaf-offering", (32, 16), build_braided_loaf_offering()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()