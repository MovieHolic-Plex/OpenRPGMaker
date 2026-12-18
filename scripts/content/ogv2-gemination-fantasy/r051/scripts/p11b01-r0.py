import math
import os
import pathlib
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_umbrella_foot():
    """Draw fa-forge-iron-umbrella-foot (32x16) in 3/4 top-down view:
    Heavy round cast-iron base with short upright brass-collared tube in center,
    and a closed red-and-cream striped parasol standing in the tube.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = RAMPS["steel"]
    yl = RAMPS["yellow"]
    fw = RAMPS["floorwood"]
    rd = RAMPS["red"]
    cr = RAMPS["cream"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the heavy round base (top-left light -> bottom-right shift)
    px(img, 26, 13, pav[1])
    px(img, 27, 13, pav[2])
    hline(img, 6, 7, 14, pav[1])
    px(img, 8, 14, asp[0])
    hline(img, 23, 25, 14, asp[0])
    hline(img, 26, 27, 14, pav[1])
    hline(img, 9, 10, 15, pav[1])
    hline(img, 11, 22, 15, asp[0])
    hline(img, 23, 25, 15, pav[1])

    # 2. Heavy round cast-iron base (x=4..27, y=8..14): 3/4 elliptical top plane (y=8..12) + thick rim (y=12..14)
    # y=8: back outline of elliptical top surface
    hline(img, 9, 22, 8, st[0])

    # y=9: upper-back top surface
    hline(img, 6, 8, 9, st[0])
    hline(img, 23, 25, 9, st[0])
    hline(img, 9, 11, 9, st[5])
    hline(img, 12, 14, 9, st[4])
    hline(img, 15, 18, 9, st[3])
    hline(img, 19, 22, 9, st[2])

    # y=10: widest span of top plane with subtle radial cast-iron ribs
    hline(img, 4, 5, 10, st[0])
    hline(img, 26, 27, 10, st[0])
    hline(img, 6, 12, 10, st[4])
    hline(img, 7, 9, 10, st[5])
    px(img, 10, 10, st[3])  # radial cast groove
    hline(img, 13, 18, 10, st[3])
    hline(img, 19, 25, 10, st[2])
    px(img, 21, 10, st[3])  # radial cast rib highlight
    px(img, 22, 10, st[1])  # radial cast groove

    # y=11: front-half of top plane + outer vertical side wall transition
    px(img, 4, 11, st[0])
    px(img, 5, 11, st[3])
    hline(img, 6, 8, 11, st[5])
    hline(img, 9, 12, 11, st[4])
    px(img, 11, 11, st[5])  # moulded cast rib
    hline(img, 13, 18, 11, st[3])
    hline(img, 19, 22, 11, st[2])
    hline(img, 23, 25, 11, st[3])
    px(img, 26, 11, st[1])
    px(img, 27, 11, st[0])

    # y=12: bright curved front bevel rim of top plane + side cylinder walls
    hline(img, 4, 5, 12, st[0])
    hline(img, 6, 8, 12, st[3])
    px(img, 7, 12, st[4])
    hline(img, 9, 13, 12, st[5])
    hline(img, 10, 11, 12, st[6])  # top-left metallic rim glint
    hline(img, 14, 18, 12, st[4])
    hline(img, 19, 22, 12, st[3])
    hline(img, 23, 25, 12, st[1])
    hline(img, 26, 27, 12, st[0])

    # y=13: thick heavy cast-iron vertical front cylinder face
    hline(img, 6, 8, 13, st[0])
    hline(img, 9, 12, 13, st[3])
    px(img, 10, 13, st[4])
    hline(img, 13, 17, 13, st[2])
    hline(img, 18, 22, 13, st[1])
    px(img, 20, 13, st[2])
    hline(img, 23, 25, 13, st[0])

    # y=14: bottom outline of heavy round cast-iron base
    hline(img, 9, 22, 14, st[0])

    # 3. Short upright cast-iron tube in center of base + brass collar + set-screw
    # Cast shadow of upright tube onto the right top surface of the iron base
    hline(img, 19, 20, 10, st[1])
    hline(img, 19, 21, 11, st[1])

    # Base flange of center tube at y=11 (leaving y=12 front base rim unbroken in front of it)
    px(img, 12, 11, st[4])
    px(img, 13, 11, st[5])
    px(img, 14, 11, st[3])
    px(img, 15, 11, st[2])
    px(img, 16, 11, st[2])
    px(img, 17, 11, st[1])
    px(img, 18, 11, st[0])

    # Upright cylinder body of socket tube at y=10 + brass tightening thumb-screw on right
    px(img, 13, 10, st[0])
    px(img, 14, 10, st[5])
    px(img, 15, 10, st[3])
    px(img, 16, 10, st[2])
    px(img, 17, 10, st[1])
    px(img, 18, 10, st[0])
    px(img, 19, 10, yl[4])
    px(img, 20, 10, yl[0])

    # Brass collar at top of upright tube (y=8..9) curving in 3/4 view around the pole
    px(img, 13, 9, yl[0])
    px(img, 14, 9, yl[5])
    px(img, 15, 9, yl[4])
    px(img, 16, 9, yl[3])
    px(img, 17, 9, yl[2])
    px(img, 18, 9, yl[0])

    px(img, 13, 8, yl[0])
    px(img, 14, 8, yl[3])
    px(img, 15, 8, fw[4])  # wooden parasol pole standing inside the socket
    px(img, 16, 8, fw[2])
    px(img, 17, 8, yl[1])
    px(img, 18, 8, yl[0])

    # 4. Closed striped parasol standing upright in the center tube (y=0..7)
    # y=7: wooden pole emerging into collar + hanging folded rib tips
    px(img, 11, 7, rd[0])
    px(img, 14, 7, fw[0])
    px(img, 15, 7, fw[5])
    px(img, 16, 7, fw[2])
    px(img, 17, 7, fw[0])
    px(img, 20, 7, cr[0])

    # y=6: scalloped pleated bottom skirt of folded red & cream striped canopy
    px(img, 11, 6, rd[0])
    px(img, 12, 6, rd[4])
    px(img, 13, 6, rd[1])
    px(img, 14, 6, cr[5])
    px(img, 15, 6, cr[2])
    px(img, 16, 6, rd[3])
    px(img, 17, 6, rd[0])
    px(img, 18, 6, cr[3])
    px(img, 19, 6, cr[2])
    px(img, 20, 6, cr[0])

    # y=5: flared pleated red & cream stripes below cinch strap
    px(img, 11, 5, rd[0])
    px(img, 12, 5, rd[5])
    px(img, 13, 5, rd[4])
    px(img, 14, 5, cr[6])
    px(img, 15, 5, cr[4])
    px(img, 16, 5, rd[4])
    px(img, 17, 5, rd[2])
    px(img, 18, 5, cr[4])
    px(img, 19, 5, cr[2])
    px(img, 20, 5, cr[0])

    # y=4: cinched tie-strap with brass snap button and small strap tail
    px(img, 13, 4, fw[0])
    px(img, 14, 4, fw[4])
    px(img, 15, 4, yl[5])
    px(img, 16, 4, fw[3])
    px(img, 17, 4, fw[2])
    px(img, 18, 4, fw[0])
    px(img, 19, 4, fw[3])
    px(img, 20, 4, fw[0])

    # y=3: upper folded red & cream vertical stripes
    px(img, 12, 3, rd[0])
    px(img, 13, 3, rd[5])
    px(img, 14, 3, rd[4])
    px(img, 15, 3, cr[6])
    px(img, 16, 3, cr[4])
    px(img, 17, 3, rd[3])
    px(img, 18, 3, cr[3])
    px(img, 19, 3, cr[0])

    # y=2: narrowing upper folded stripes
    px(img, 13, 2, rd[0])
    px(img, 14, 2, rd[5])
    px(img, 15, 2, cr[6])
    px(img, 16, 2, rd[3])
    px(img, 17, 2, cr[3])
    px(img, 18, 2, cr[0])

    # y=1: gathered fabric top cap
    px(img, 14, 1, rd[0])
    px(img, 15, 1, rd[4])
    px(img, 16, 1, cr[5])
    px(img, 17, 1, cr[0])

    # y=0: wooden finial spike tip
    px(img, 15, 0, fw[5])
    px(img, 16, 0, fw[0])

    return img


def draw_firewood_fork_cart():
    """Draw fa-forge-firewood-fork-cart (48x32) in 3/4 top-down view:
    Simple wooden handcart with one front spoked wheel, two long parallel handles,
    rear support legs, bed loaded with split firewood logs held in by a Y-forked branch at front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fw = RAMPS["floorwood"]
    dw = RAMPS["darkwood"]
    cr = RAMPS["cream"]
    cd = RAMPS["cedar"]
    so = RAMPS["soil"]
    st = RAMPS["steel"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadows under rear legs and single front wheel
    # Far rear leg contact shadow
    hline(img, 12, 16, 26, pav[1])
    hline(img, 13, 15, 26, asp[0])
    hline(img, 13, 15, 27, pav[1])

    # Near rear leg contact shadow
    hline(img, 15, 21, 29, pav[1])
    hline(img, 16, 20, 29, asp[0])
    hline(img, 16, 20, 30, pav[1])

    # Single front wheel contact shadow
    hline(img, 37, 46, 29, pav[1])
    hline(img, 39, 44, 29, asp[0])
    hline(img, 38, 45, 30, pav[1])
    hline(img, 40, 43, 30, asp[0])

    # 2. Far (back) structural elements of the wooden handcart
    # Far rear wooden leg
    vline(img, 13, 20, 26, fw[0])
    vline(img, 14, 20, 25, fw[2])
    vline(img, 15, 20, 26, fw[0])
    px(img, 14, 26, fw[0])

    # Far long wooden handle (x=3..14, y=11..14), clearly separated above near handle
    px(img, 3, 12, fw[0])
    hline(img, 4, 8, 11, fw[0])
    hline(img, 4, 6, 12, fw[5])  # carved grip highlight
    hline(img, 7, 8, 12, fw[4])
    hline(img, 4, 7, 13, fw[0])
    px(img, 8, 13, fw[3])
    px(img, 8, 14, fw[0])

    hline(img, 9, 13, 12, fw[0])
    hline(img, 9, 13, 13, fw[3])
    hline(img, 9, 13, 14, fw[0])

    # Wooden cross-brace connecting far handle beam down-right to near handle beam in 3/4 space
    px(img, 11, 14, fw[0])
    px(img, 12, 14, fw[2])
    px(img, 13, 14, fw[0])
    px(img, 11, 15, fw[0])
    px(img, 12, 15, fw[2])
    px(img, 13, 15, fw[0])
    px(img, 12, 16, fw[0])
    px(img, 13, 16, fw[2])
    px(img, 14, 16, fw[0])
    px(img, 12, 17, fw[0])
    px(img, 13, 17, fw[2])
    px(img, 14, 17, fw[0])
    px(img, 13, 18, fw[0])
    px(img, 14, 18, fw[2])

    # Far front axle bracket extending behind the single front wheel
    hline(img, 34, 37, 15, fw[0])
    hline(img, 34, 37, 16, fw[2])
    hline(img, 34, 36, 17, fw[0])
    hline(img, 38, 40, 16, fw[0])
    hline(img, 37, 40, 17, fw[1])
    hline(img, 37, 40, 18, fw[0])

    # Far side-board & angled 3/4 rear headboard of cart bed
    hline(img, 13, 18, 8, fw[0])
    hline(img, 14, 18, 9, fw[4])
    vline(img, 13, 9, 14, fw[0])
    vline(img, 14, 10, 15, fw[3])
    vline(img, 15, 11, 15, fw[2])
    vline(img, 16, 11, 15, fw[1])

    # 3. Split firewood logs stacked neatly lengthwise in the cart bed (x=16..34, y=6..15)
    # Billet 1 (far back-top log: dark bark cylinder + pale split cut end at right)
    hline(img, 17, 30, 6, dw[0])
    px(img, 16, 7, dw[0])
    hline(img, 17, 23, 7, dw[5])
    hline(img, 24, 29, 7, dw[4])
    px(img, 16, 8, dw[0])
    hline(img, 17, 29, 8, dw[3])
    px(img, 21, 8, dw[2])
    px(img, 26, 8, dw[2])
    hline(img, 17, 29, 9, dw[1])
    # Pale cut wedge end of Billet 1
    hline(img, 30, 31, 6, cr[0])
    px(img, 30, 7, cr[6])
    px(img, 31, 7, cr[4])
    px(img, 32, 7, cr[0])
    px(img, 30, 8, cr[5])
    px(img, 31, 8, cd[5])
    px(img, 32, 8, cr[0])

    # Billet 2 (front-far lower log tucked right behind front fork, pale cut face)
    hline(img, 24, 33, 7, dw[0])
    hline(img, 24, 31, 8, dw[4])
    hline(img, 24, 31, 9, dw[2])
    px(img, 32, 8, cr[6])
    px(img, 33, 8, cr[4])
    px(img, 34, 8, cr[0])
    px(img, 32, 9, cr[5])
    px(img, 33, 9, cd[4])
    px(img, 34, 9, cr[0])
    px(img, 32, 10, cr[4])
    px(img, 33, 10, cr[3])

    # Billet 3 (hero upper-center split log with flat pale split heartwood face turned UP)
    hline(img, 17, 24, 8, dw[0])
    hline(img, 25, 31, 9, dw[0])
    px(img, 16, 9, dw[0])
    hline(img, 17, 23, 9, cr[6])   # bright pale split oak top plane
    hline(img, 24, 28, 9, cr[5])
    px(img, 21, 9, cd[5])          # split grain streak
    px(img, 16, 10, dw[0])
    hline(img, 17, 22, 10, cr[5])
    hline(img, 23, 30, 10, cr[6])
    px(img, 26, 10, cd[5])
    px(img, 31, 10, cr[5])
    hline(img, 17, 23, 11, dw[3])  # dark bark underside of split billet
    hline(img, 24, 30, 11, cd[5])
    hline(img, 25, 30, 12, dw[2])
    # Cut triangular front end of Billet 3
    px(img, 32, 10, cr[5])
    px(img, 33, 10, cr[0])
    px(img, 31, 11, cr[6])
    px(img, 32, 11, cr[4])
    px(img, 33, 11, cr[0])
    px(img, 31, 12, cr[4])
    px(img, 32, 12, cr[3])

    # Billet 4 (mid-left split log showing pale left end & dark bark top)
    hline(img, 17, 26, 10, dw[0])
    px(img, 16, 11, cr[0])
    px(img, 17, 11, cr[5])
    hline(img, 18, 22, 11, dw[5])
    hline(img, 23, 27, 11, dw[3])
    px(img, 16, 12, cr[0])
    px(img, 17, 12, cr[4])
    hline(img, 18, 25, 12, cd[5])  # split pale edge peeking out
    hline(img, 26, 28, 12, dw[2])
    hline(img, 17, 28, 13, dw[0])

    # Billet 5 (near-bottom log resting inside near side-board, dark bark + bright pale cut end)
    hline(img, 28, 32, 12, dw[0])
    px(img, 16, 13, dw[0])
    hline(img, 17, 25, 13, dw[4])
    hline(img, 26, 30, 13, dw[3])
    px(img, 22, 13, dw[5])
    px(img, 16, 14, dw[0])
    hline(img, 17, 30, 14, dw[2])
    # Bright semicircular pale oak end-face at front-right
    px(img, 31, 12, dw[0])
    hline(img, 32, 33, 12, cr[5])
    px(img, 34, 12, cr[0])
    px(img, 31, 13, dw[0])
    px(img, 32, 13, cr[6])
    px(img, 33, 13, cd[4])
    px(img, 34, 13, cr[4])
    px(img, 31, 14, dw[0])
    px(img, 32, 14, cr[5])
    px(img, 33, 14, cr[4])
    px(img, 34, 14, cr[3])

    # 4. Natural Y-shaped forked branch mounted at front of bed holding firewood logs in
    # Lower stem anchored at front wall of bed (x=34..37, y=11..18)
    for y in range(11, 19):
        px(img, 34, y, so[0])
        px(img, 35, y, so[5] if y < 13 else so[4])
        px(img, 36, y, so[3] if y < 14 else so[2])
        px(img, 37, y, so[0])
    hline(img, 34, 37, 19, so[0])

    # Y-crotch splitting into two wide prongs (y=9..10)
    px(img, 33, 10, so[0])
    px(img, 34, 10, so[5])
    px(img, 35, 10, so[3])
    px(img, 36, 10, so[4])
    px(img, 37, 10, so[2])
    px(img, 38, 10, so[0])

    px(img, 33, 9, so[0])
    px(img, 34, 9, so[5])
    px(img, 35, 9, so[0])
    px(img, 36, 9, so[0])
    px(img, 37, 9, so[4])
    px(img, 38, 9, so[2])
    px(img, 39, 9, so[0])

    # Far / left-upper fork prong rising cleanly into open sky above logs (y=2..8)
    for y in (8, 7, 6):
        px(img, 32, y, so[0])
        px(img, 33, y, so[5])
        px(img, 34, y, so[3] if y == 8 else so[2])
        px(img, 35, y, so[0])
    px(img, 31, 5, so[0])
    px(img, 32, 5, so[5])
    px(img, 33, 5, so[3])
    px(img, 34, 5, so[0])
    # Small natural bark stub at y=4
    px(img, 30, 4, so[0])
    px(img, 31, 4, so[4])
    px(img, 32, 4, so[5])
    px(img, 33, 4, so[2])
    px(img, 34, 4, so[0])
    px(img, 31, 3, so[0])
    px(img, 32, 3, so[5])
    px(img, 33, 3, so[3])
    px(img, 34, 3, so[0])
    px(img, 32, 2, so[5])
    px(img, 33, 2, so[0])

    # Near / right-upper fork prong rising into open sky clear of wheel (y=3..8)
    px(img, 36, 8, so[0])
    px(img, 37, 8, so[4])
    px(img, 38, 8, so[2])
    px(img, 39, 8, so[0])
    for y in (7, 6):
        px(img, 37, y, so[0])
        px(img, 38, y, so[5] if y == 6 else so[4])
        px(img, 39, y, so[2])
        px(img, 40, y, so[0])
    for y in (5, 4):
        px(img, 38, y, so[0])
        px(img, 39, y, so[5])
        px(img, 40, y, so[3] if y == 4 else so[2])
        px(img, 41, y, so[0])
    px(img, 39, 3, so[5])
    px(img, 40, 3, so[0])

    # 5. Single spoked wheel at the front (x=36..46, y=16..29) with 3D iron tire & open spoke windows
    wx, wy = 36, 16
    wheel_rows = [
        "...ttttt...",
        "..tLLLLTt..",
        ".tLWWWWWTt.",
        ".LW..S..WDt",
        "tLS..S..SDt",
        "tW.S.H.S.Dt",
        "tWSSHHHSSWt",
        "tWSSHHHSSWt",
        "tW.s.H.s.Wt",
        "tTs..s..sTt",
        ".Td..s..dTt",
        ".tTdddddTt.",
        "..tTTTTTt..",
        "...ttttt...",
    ]
    ch_map = {
        "t": st[0],
        "L": st[5],
        "T": st[3],
        "W": fw[4],
        "D": fw[2],
        "d": fw[1],
        "S": fw[3],
        "s": fw[2],
        "H": st[3],
    }
    for dy, row in enumerate(wheel_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, wx + dx, wy + dy, ch_map[ch])
    # Refine iron tire shading & central steel hub details
    px(img, 41, 21, st[0])
    px(img, 41, 24, st[0])
    px(img, 40, 22, st[4])
    px(img, 41, 22, st[6])
    px(img, 42, 22, st[2])
    px(img, 40, 23, st[2])
    px(img, 41, 23, st[3])
    px(img, 42, 23, st[0])
    # 3D tire tread depth along right edge
    for y in range(19, 27):
        px(img, 45, y, st[2] if y < 23 else st[1])
        px(img, 46, y, st[0])

    # 6. Near (front) wooden cart side-board, iron fork clamp, near long handle, near axle arm & rear leg
    # Top 3/4 rim of near side-board
    px(img, 15, 15, fw[0])
    hline(img, 16, 25, 15, fw[5])
    hline(img, 26, 33, 15, fw[4])
    px(img, 34, 15, fw[0])

    # Side planks & lower frame rail of wooden bed (x=15..34, y=16..22)
    hline(img, 17, 23, 16, fw[4])
    hline(img, 24, 32, 16, fw[3])
    hline(img, 17, 26, 17, fw[3])
    hline(img, 27, 32, 17, fw[2])
    hline(img, 17, 22, 18, fw[3])
    hline(img, 23, 32, 18, fw[2])
    hline(img, 17, 32, 19, fw[1])  # plank seam
    hline(img, 17, 25, 20, fw[3])
    hline(img, 26, 32, 20, fw[2])
    hline(img, 17, 27, 21, fw[2])
    hline(img, 28, 32, 21, fw[1])
    hline(img, 15, 34, 22, fw[0])

    # Corner vertical wooden stake posts with small iron rivet heads
    vline(img, 15, 16, 21, fw[0])
    vline(img, 16, 16, 21, fw[4])
    px(img, 16, 17, st[5])
    px(img, 16, 20, st[3])

    vline(img, 33, 16, 21, fw[3])
    vline(img, 34, 16, 21, fw[0])
    px(img, 33, 17, st[4])
    px(img, 33, 20, st[2])

    # Iron U-clamp fastening the lower stem of the forked branch to the front of the cart bed
    px(img, 34, 17, st[0])
    px(img, 35, 17, st[5])
    px(img, 36, 17, st[3])
    px(img, 37, 17, st[0])
    px(img, 34, 18, st[0])
    px(img, 35, 18, st[3])
    px(img, 36, 18, st[1])
    px(img, 37, 18, st[0])

    # Near long wooden handle (x=2..15, y=18..22) showing lit top plane + shaded front face
    px(img, 2, 19, fw[0])
    px(img, 2, 20, fw[0])
    hline(img, 3, 6, 18, fw[0])
    hline(img, 3, 6, 19, fw[5])  # top plane of handle grip
    hline(img, 3, 6, 20, fw[3])  # front face of handle grip
    hline(img, 3, 6, 21, fw[0])

    px(img, 7, 18, fw[0])
    px(img, 7, 19, fw[5])
    px(img, 7, 20, fw[4])
    px(img, 7, 21, fw[2])
    px(img, 7, 22, fw[0])

    hline(img, 8, 14, 19, fw[0])
    hline(img, 8, 15, 20, fw[4])  # top plane of handle beam
    hline(img, 8, 15, 21, fw[2])  # front face of handle beam
    hline(img, 8, 14, 22, fw[0])

    # Near front axle arm extending over lower-left wheel onto center hub pin
    hline(img, 34, 37, 20, fw[0])
    hline(img, 34, 37, 21, fw[4])
    hline(img, 34, 37, 22, fw[2])
    hline(img, 34, 37, 23, fw[0])

    hline(img, 38, 40, 21, fw[0])
    hline(img, 38, 40, 22, fw[4])
    hline(img, 38, 40, 23, fw[2])
    hline(img, 38, 40, 24, fw[0])

    # Near rear wooden support leg + diagonal brace (x=16..22, y=22..29)
    vline(img, 16, 22, 28, fw[0])
    vline(img, 17, 22, 28, fw[4])
    vline(img, 18, 22, 28, fw[2])
    vline(img, 19, 22, 28, fw[0])
    hline(img, 16, 19, 29, fw[0])

    px(img, 19, 26, fw[2])
    px(img, 19, 27, fw[0])
    px(img, 20, 24, fw[0])
    px(img, 20, 25, fw[3])
    px(img, 20, 26, fw[0])
    px(img, 21, 23, fw[0])
    px(img, 21, 24, fw[3])
    px(img, 21, 25, fw[0])
    px(img, 22, 23, fw[3])
    px(img, 22, 24, fw[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-iron-umbrella-foot", 32, 16, draw_umbrella_foot()),
        ("fa-forge-firewood-fork-cart", 48, 32, draw_firewood_fork_cart()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()