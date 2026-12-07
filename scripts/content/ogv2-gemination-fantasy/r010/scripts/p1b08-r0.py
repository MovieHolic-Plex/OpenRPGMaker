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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}
TRANSPARENT = (0, 0, 0, 0)


def put_row(draw, y, x_start, colors):
    for i, col in enumerate(colors):
        if col is not None:
            draw.point((x_start + i, y), fill=col)


def draw_ivory_pearl_4x4(draw, x0, y0, cr):
    put_row(draw, y0, x0 + 1, [cr[5], cr[4]])
    put_row(draw, y0 + 1, x0, [cr[5], cr[6], cr[5], cr[3]])
    put_row(draw, y0 + 2, x0, [cr[4], cr[5], cr[3], cr[1]])
    put_row(draw, y0 + 3, x0 + 1, [cr[3], cr[1]])


def make_cave_pearl_nest():
    img = Image.new("RGBA", (16, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    st = RAMPS["stone"]
    cr = RAMPS["cream"]
    sh0 = RAMPS["ink"][0]
    sh1 = RAMPS["pavement"][0]

    # Soft opaque contact shadow beneath the limestone cup
    draw.rectangle([4, 14, 11, 14], fill=sh0)
    draw.point((3, 14), fill=sh1)
    draw.point((12, 14), fill=sh1)
    draw.point((2, 13), fill=sh1)
    draw.point((13, 13), fill=sh1)

    # Low terraced limestone cup body & dark inner basin
    draw.polygon([(3, 2), (12, 2), (14, 6), (14, 11), (12, 13), (3, 13), (1, 11), (1, 6)], fill=st[3])
    draw.ellipse([3, 2, 12, 9], fill=st[0])

    # Back rim top plane & outer contour (top-left lit)
    put_row(draw, 1, 5, [st[1], st[1], st[1], st[0], st[0], st[0]])
    put_row(draw, 2, 3, [st[1], st[5], st[6], st[6], st[6], st[5], st[5], st[4], st[4], st[0]])
    put_row(draw, 3, 2, [st[1], st[6], st[5], st[1], st[0], None, None, st[0], st[0], st[4], st[3], st[0]])
    put_row(draw, 4, 2, [st[1], st[6], st[1], st[0], None, None, None, None, st[0], st[1], st[3], st[0]])
    put_row(draw, 5, 1, [st[1], st[5], st[4], st[0], cr[0], None, None, None, None, cr[0], st[0], st[3], st[2], st[0]])

    # Side terraced shoulders flanking the chipped front notch
    put_row(draw, 6, 1, [st[1], st[5], st[3], st[0]])
    put_row(draw, 6, 11, [st[0], st[2], st[2], st[0]])
    put_row(draw, 7, 1, [st[1], st[4], st[5]])
    put_row(draw, 7, 12, [st[3], st[1], st[0]])
    put_row(draw, 8, 1, [st[0], st[4], st[5]])
    put_row(draw, 8, 12, [st[2], st[1], st[0]])

    # Chipped front notch walls (x=4 shaded left fracture, x=11 lit right fracture) & pocket crease
    put_row(draw, 9, 1, [st[0], st[3], st[4], st[2]])
    put_row(draw, 9, 7, [cr[0], cr[0]])
    put_row(draw, 9, 11, [st[5], st[3], st[1], st[0]])

    # Three smooth ivory cave pearls nestled inside, round fronts exposed through the notch
    draw_ivory_pearl_4x4(draw, 6, 3, cr)
    put_row(draw, 6, 7, [cr[2], cr[1]])
    draw_ivory_pearl_4x4(draw, 4, 6, cr)
    draw.point((6, 9), fill=cr[2])
    draw_ivory_pearl_4x4(draw, 8, 6, cr)
    draw.point((7, 7), fill=cr[2])

    # Chipped notch sill and stepped horizontal travertine terraces across front face
    put_row(draw, 10, 1, [st[0], st[5], st[4], st[2], cr[0], st[1], st[4], st[5], st[1], cr[0], st[4], st[2], st[2], st[0]])
    put_row(draw, 11, 1, [st[0], st[4], st[5], st[4], st[3], st[4], st[3], st[3], st[4], st[3], st[2], st[2], st[1], st[0]])
    put_row(draw, 12, 2, [st[0], st[5], st[4], st[3], st[2], st[3], st[3], st[2], st[2], st[1], st[1], st[0]])
    put_row(draw, 13, 3, [st[1], st[2], st[2], st[1], st[1], st[0], st[0], st[0], st[0], st[0]])

    return img


def make_rusted_diving_helm():
    img = Image.new("RGBA", (16, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    cp = RAMPS["orange"]
    br = RAMPS["brick"]
    sl = RAMPS["steel"]
    yl = RAMPS["yellow"]
    ku = RAMPS["kuro"]
    in0 = RAMPS["ink"][0]

    # Soft opaque ground contact shadow
    draw.rectangle([5, 15, 10, 15], fill=ku[0])
    draw.point((4, 15), fill=in0)
    draw.point((11, 15), fill=in0)
    draw.rectangle([2, 14, 3, 14], fill=in0)
    draw.rectangle([12, 14, 13, 14], fill=in0)

    # Broad shoulder flange (corselet) base shape
    draw.polygon([(2, 10), (13, 10), (14, 11), (14, 12), (13, 13), (11, 14), (4, 14), (2, 13), (1, 12), (1, 11)], fill=cp[2])

    # Bulbous copper dome base shape
    draw.ellipse([2, 3, 13, 10], fill=cp[3])
    # Carve 1px inward dent on upper-right dome silhouette
    draw.rectangle([12, 3, 13, 5], fill=TRANSPARENT)
    draw.point((13, 6), fill=TRANSPARENT)
    draw.point((11, 3), fill=cp[1])

    # Thick broken air fitting on top with open dark bore
    put_row(draw, 1, 6, [sl[1], sl[5], ku[0], sl[2]])
    put_row(draw, 2, 5, [cp[2], sl[1], sl[4], ku[0], sl[3], sl[0]])
    put_row(draw, 3, 4, [cp[1], cp[4], sl[2], sl[5], sl[4], sl[2], sl[0], cp[1]])

    # Dome top plane, rust corrosion & concave upper-right dent (inverted crater shading)
    put_row(draw, 4, 3, [cp[1], cp[5], cp[5], cp[4], cp[4], cp[3], br[2], br[0], cp[0]])
    put_row(draw, 5, 2, [cp[1], cp[4], cp[5], cp[3]])
    put_row(draw, 5, 10, [br[1], cp[0]])
    put_row(draw, 6, 2, [cp[1], cp[4], cp[3]])
    put_row(draw, 6, 11, [cp[4], br[0]])
    put_row(draw, 7, 2, [br[1], br[3], cp[3]])
    put_row(draw, 7, 11, [cp[2], br[2], br[0]])
    put_row(draw, 8, 2, [br[0], br[2], cp[2]])
    put_row(draw, 8, 11, [br[2], br[1], br[0]])
    put_row(draw, 9, 3, [cp[0], cp[2]])
    put_row(draw, 9, 11, [br[1], br[0]])

    # Black circular front viewport framed by round tarnished bezel
    put_row(draw, 5, 6, [yl[3], yl[4], yl[3], yl[2]])
    put_row(draw, 6, 5, [yl[4], cp[0], ku[0], ku[0], cp[0], yl[1]])
    put_row(draw, 7, 5, [yl[3], ku[0], ku[1], ku[0], ku[0], yl[1]])
    put_row(draw, 8, 5, [yl[2], ku[0], ku[0], in0, ku[0], yl[0]])
    put_row(draw, 9, 5, [yl[1], cp[0], ku[0], ku[0], cp[0], cp[0]])
    put_row(draw, 10, 6, [yl[1], yl[2], yl[1], cp[0]])

    # Neck ring seam & broad riveted shoulder flange with rust patches
    put_row(draw, 10, 2, [cp[1], cp[4], cp[1], cp[2]])
    put_row(draw, 10, 10, [br[1], cp[0], cp[2], br[0]])
    put_row(draw, 11, 1, [cp[1], cp[5], cp[4], cp[3], br[2], cp[3], cp[2], cp[2], br[2], br[1], cp[2], cp[2], br[1], br[0]])
    put_row(draw, 12, 1, [cp[0], cp[3], cp[5], cp[3], br[3], cp[4], cp[3], cp[2], cp[3], br[2], br[1], cp[3], br[1], br[0]])
    put_row(draw, 13, 2, [cp[0], cp[1], cp[2], br[1], cp[2], cp[2], cp[1], br[1], br[1], cp[1], br[0], br[0]])
    put_row(draw, 14, 4, [cp[0], cp[0], cp[0], cp[0], br[0], br[0], br[0], br[0]])

    return img


def make_buckled_wheel():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    sl = RAMPS["steel"]
    ku = RAMPS["kuro"]
    ch = RAMPS["cha"]
    as0 = RAMPS["asphalt"][0]

    # Ground contact shadows under upright left wheel, buckled axle elbow, and tipped right wheel
    put_row(draw, 14, 2, [as0, ku[0], ku[0]])
    put_row(draw, 14, 9, [ku[0], as0])
    put_row(draw, 15, 3, [as0, ku[0], ku[0], ku[0], ku[0], ku[0], as0])

    put_row(draw, 14, 12, [as0, ku[0], ku[0], ku[0], as0])

    put_row(draw, 14, 18, [as0, ku[0], ku[0]])
    put_row(draw, 14, 28, [ku[0], as0])
    put_row(draw, 15, 20, [as0, ku[0], ku[0], ku[0], ku[0], ku[0], ku[0], ku[0], as0])

    # Left wheel: thick rolling iron tread barrel (x=1..5) + tall upright inner rail flange (x=3..10, y=1..14)
    draw.ellipse([1, 2, 6, 13], fill=sl[3])
    draw.ellipse([3, 1, 10, 14], fill=sl[2])

    put_row(draw, 2, 2, [None, sl[1], sl[5], sl[6]])
    put_row(draw, 3, 2, [sl[1], sl[5]])
    put_row(draw, 4, 1, [sl[1], sl[4]])
    put_row(draw, 5, 1, [sl[1], sl[4]])
    put_row(draw, 6, 1, [sl[1], sl[4]])
    put_row(draw, 7, 1, [sl[0], sl[3]])
    put_row(draw, 8, 1, [sl[0], sl[3]])
    put_row(draw, 9, 1, [sl[0], sl[2]])
    put_row(draw, 10, 1, [sl[0], ch[2]])
    put_row(draw, 11, 2, [sl[0], sl[1]])
    put_row(draw, 12, 2, [sl[0], sl[1]])
    put_row(draw, 13, 3, [sl[0]])

    # Upright wheel flange face, dark spoked recesses, and central axle hub
    put_row(draw, 1, 5, [sl[1], sl[5], sl[5], sl[2]])
    put_row(draw, 2, 4, [sl[4], sl[6], sl[5], sl[4], sl[3], sl[1]])
    put_row(draw, 3, 4, [sl[5], sl[3], ku[1], ku[1], sl[3], sl[1]])
    put_row(draw, 4, 3, [sl[4], sl[3], ku[0], sl[3], ku[1], sl[2], sl[2], sl[0]])
    put_row(draw, 5, 3, [sl[4], sl[2], sl[1], sl[4], sl[2], ku[0], sl[2], sl[0]])
    put_row(draw, 6, 3, [sl[3], sl[2], sl[3], sl[5], sl[5], sl[2], sl[2], sl[0]])
    put_row(draw, 7, 3, [sl[3], ku[0], sl[2], sl[5], sl[4], sl[4], sl[3], sl[0]])
    put_row(draw, 8, 3, [sl[2], ku[1], sl[2], sl[3], sl[2], sl[2], sl[2], sl[0]])
    put_row(draw, 9, 3, [sl[2], sl[1], sl[3], sl[1], sl[0], sl[1], sl[2], sl[0]])
    put_row(draw, 10, 3, [sl[2], sl[1], ku[0], sl[2], sl[1], ku[0], sl[1], sl[0]])
    put_row(draw, 11, 3, [sl[1], sl[2], sl[1], sl[1], ku[1], sl[1], ch[2], sl[0]])
    put_row(draw, 12, 4, [sl[1], sl[2], sl[2], sl[1], sl[1], sl[0]])
    put_row(draw, 13, 4, [sl[0], sl[2], sl[3], sl[2], sl[1], sl[0]])
    put_row(draw, 14, 5, [sl[0], sl[1], sl[0], sl[0]])

    # Bent iron axle between the wheels (sharp buckled V-elbow at x=14, y=10..13)
    axle_cols = {
        8: (7, [sl[5], sl[3], sl[0]]),
        9: (7, [sl[5], sl[3], sl[1], sl[0]]),
        10: (7, [sl[1], sl[5], sl[3], sl[0]]),
        11: (8, [sl[4], sl[5], sl[2], sl[0]]),
        12: (9, [sl[5], sl[3], ch[2], sl[0]]),
        13: (9, [sl[2], sl[5], sl[3], sl[1], sl[0]]),
        14: (10, [sl[6], sl[4], sl[2], sl[0]]),
        15: (9, [sl[2], sl[5], sl[3], sl[1], sl[0]]),
        16: (9, [sl[5], sl[3], sl[1], sl[0]]),
        17: (8, [sl[4], sl[5], sl[2], sl[0]]),
        18: (8, [sl[4], sl[3], sl[0]]),
    }
    for ax_x, (y_top, col_stack) in axle_cols.items():
        for dy, col in enumerate(col_stack):
            draw.point((ax_x, y_top + dy), fill=col)

    # Right wheel: tipped forward to expose its broad face and central cracked hub (x=18..30, y=3..14)
    draw.ellipse([18, 3, 30, 12], fill=sl[2])
    draw.ellipse([18, 5, 30, 14], fill=sl[1])

    put_row(draw, 3, 21, [sl[2], sl[5], sl[6], sl[6], sl[5], sl[4], sl[1]])
    put_row(draw, 4, 19, [sl[2], sl[5], sl[6], sl[5], sl[4], sl[4], sl[4], sl[4], sl[4], sl[3], sl[1]])
    put_row(draw, 5, 18, [sl[2], sl[5], sl[1], ku[1], sl[5], sl[6], sl[5], ku[0], sl[5], ku[1], sl[1], sl[3], sl[0]])
    put_row(draw, 6, 18, [sl[5], sl[4], ku[0], sl[3], sl[6], ku[0], ku[0], ku[0], sl[6], sl[2], ku[0], sl[3], sl[0]])
    put_row(draw, 7, 18, [sl[5], sl[3], sl[2], sl[2], sl[5], sl[3], ku[0], sl[5], sl[3], sl[2], sl[1], sl[3], sl[0]])
    put_row(draw, 8, 18, [sl[4], sl[3], ku[0], sl[1], sl[4], sl[3], ku[0], sl[5], sl[2], sl[1], ku[0], sl[2], sl[0]])
    put_row(draw, 9, 18, [sl[3], sl[4], sl[1], ku[1], sl[2], sl[1], ku[0], ku[0], sl[3], ku[1], sl[1], sl[2], sl[0]])
    put_row(draw, 10, 18, [sl[2], sl[3], sl[4], sl[4], sl[4], sl[4], sl[3], ku[1], sl[4], sl[3], sl[3], sl[2], sl[0]])
    put_row(draw, 11, 18, [sl[0], sl[2], sl[3], sl[3], sl[5], sl[4], sl[4], sl[3], sl[3], sl[2], sl[2], sl[1], sl[0]])

    # Clean outer contour & thick front tread/flange cylinder on tipped wheel
    for cx in (18, 30):
        for cy in (3, 4, 12, 13, 14):
            draw.point((cx, cy), fill=TRANSPARENT)
    for cx in (19, 29):
        draw.point((cx, 3), fill=TRANSPARENT)
        draw.point((cx, 13), fill=TRANSPARENT)
    draw.point((20, 3), fill=TRANSPARENT)
    draw.point((28, 3), fill=TRANSPARENT)

    put_row(draw, 14, 18, [as0, ku[0], ku[0], sl[0], sl[0], sl[0], sl[0], sl[0], sl[0], sl[0], ku[0], as0])
    put_row(draw, 12, 19, [sl[0], sl[2], sl[3], sl[3], sl[2], ch[2], sl[2], sl[2], sl[1], sl[1], sl[0]])
    put_row(draw, 13, 20, [sl[0], sl[1], sl[2], sl[2], sl[1], sl[1], ch[1], sl[1], sl[0]])

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{name}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-pearl-nest", (16, 16), make_cave_pearl_nest()),
        ("fa-rusted-diving-helm", (16, 16), make_rusted_diving_helm()),
        ("fa-buckled-wheel", (32, 16), make_buckled_wheel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")
        _ = math.hypot(*expected_size)


if __name__ == "__main__":
    main()