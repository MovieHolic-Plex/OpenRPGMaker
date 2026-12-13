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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(col) for col in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in C.values() for (r, g, b, _) in cols}


def hline(draw, x0, x1, y, col):
    draw.line([(x0, y), (x1, y)], fill=col)


def px(draw, x, y, col):
    draw.point((x, y), fill=col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_collapsed_goblet():
    """32x16 upright crushed gold/bronze goblet in 3/4 view:
    round stepped base, short stem with knop, big dented bowl bent sideways left."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = C["ink"]
    Y = C["yellow"]
    O = C["orange"]

    # 1. Soft opaque contact shadow under the circular foot
    hline(d, 13, 25, 15, ink[1])
    hline(d, 15, 23, 15, ink[0])
    hline(d, 25, 26, 14, ink[1])

    # 2. Broad circular 3/4 base / foot (x=11..26, y=12..14, centered at x=18.5)
    # y=12: upper dome step of foot
    hline(d, 13, 24, 12, Y[0])
    hline(d, 14, 15, 12, Y[4])
    hline(d, 16, 17, 12, Y[3])
    hline(d, 18, 19, 12, Y[1])
    hline(d, 20, 21, 12, Y[2])
    hline(d, 22, 23, 12, Y[1])

    # y=13: widest 3/4 top rim of round base
    hline(d, 11, 26, 13, Y[0])
    hline(d, 12, 13, 13, Y[5])
    hline(d, 14, 16, 13, Y[4])
    hline(d, 17, 19, 13, Y[3])
    hline(d, 20, 22, 13, Y[2])
    hline(d, 23, 24, 13, O[2])
    px(d, 25, 13, Y[1])

    # y=14: front vertical rim thickness of circular foot
    hline(d, 12, 25, 14, Y[0])
    hline(d, 13, 14, 14, Y[2])
    hline(d, 15, 17, 14, Y[3])
    hline(d, 18, 20, 14, Y[1])
    hline(d, 21, 22, 14, O[1])

    # 3. Short stem with central decorative knop ring (y=9..11)
    # y=11: lower stem waist
    hline(d, 16, 21, 11, Y[0])
    px(d, 17, 11, Y[4])
    px(d, 18, 11, Y[3])
    px(d, 19, 11, Y[2])
    px(d, 20, 11, Y[1])

    # y=10: wider golden knop collar
    hline(d, 15, 22, 10, Y[0])
    px(d, 16, 10, Y[5])
    px(d, 17, 10, Y[4])
    hline(d, 18, 19, 10, Y[3])
    px(d, 20, 10, Y[2])
    px(d, 21, 10, Y[1])

    # y=9: upper stem waist shaded under overhanging bowl
    hline(d, 16, 21, 9, Y[0])
    px(d, 17, 9, Y[3])
    px(d, 18, 9, Y[2])
    px(d, 19, 9, Y[1])
    px(d, 20, 9, O[1])

    # 4. Big crushed gold cup bent sideways to the left (x=2..27, y=0..8)
    # Silhouette fill with dark gold outline Y[0] first via polygon + row shaping
    d.polygon([(14, 0), (24, 0), (27, 2), (27, 3), (24, 5), (25, 6), (22, 8), (11, 8), (4, 6), (2, 4), (2, 2), (5, 1)], fill=Y[0])

    # y=8: lower calyx of bent bowl meeting stem
    hline(d, 11, 22, 8, Y[0])
    px(d, 12, 8, Y[2])
    hline(d, 13, 15, 8, Y[3])
    hline(d, 16, 18, 8, Y[2])
    hline(d, 19, 20, 8, Y[1])
    px(d, 21, 8, O[1])

    # y=7: lower bowl sagging left and bulging under right-side dent
    hline(d, 6, 24, 7, Y[0])
    px(d, 7, 7, Y[3])
    hline(d, 8, 11, 7, Y[4])
    hline(d, 12, 15, 7, Y[3])
    hline(d, 16, 18, 7, O[3])
    hline(d, 19, 21, 7, Y[2])
    hline(d, 22, 23, 7, Y[1])

    # y=6: buckled golden fold ridge catching top-left light below dent crease
    hline(d, 4, 25, 6, Y[0])
    hline(d, 5, 6, 6, Y[4])
    hline(d, 7, 8, 6, Y[3])
    hline(d, 9, 13, 6, Y[5])
    hline(d, 14, 17, 6, Y[4])
    hline(d, 18, 20, 6, Y[3])
    hline(d, 21, 22, 6, Y[2])
    hline(d, 23, 24, 6, Y[1])

    # y=5: deep inward crush/dent row (right wall caves inward to x=24)
    hline(d, 3, 24, 5, Y[0])
    hline(d, 4, 5, 5, Y[5])
    hline(d, 6, 8, 5, Y[4])
    hline(d, 9, 14, 5, O[1])
    hline(d, 15, 17, 5, Y[1])
    hline(d, 18, 20, 5, Y[4])
    hline(d, 21, 22, 5, Y[2])
    px(d, 23, 5, O[1])

    # y=4: bent-left front rim lip (x=3..12) + upper dented right bowl (x=13..25)
    hline(d, 2, 26, 4, Y[0])
    hline(d, 3, 8, 4, Y[5])
    hline(d, 9, 12, 4, Y[4])
    hline(d, 13, 14, 4, Y[3])
    hline(d, 15, 17, 4, Y[2])
    hline(d, 18, 21, 4, O[1])
    hline(d, 22, 23, 4, Y[1])
    hline(d, 24, 25, 4, O[1])

    # y=3: left hollow interior cavity + center rim pinch + bright right front lip
    hline(d, 2, 27, 3, Y[0])
    px(d, 3, 3, Y[5])
    hline(d, 4, 7, 3, Y[0])
    hline(d, 8, 10, 3, O[1])
    hline(d, 11, 12, 3, Y[1])
    px(d, 13, 3, Y[4])
    hline(d, 14, 18, 3, Y[5])
    hline(d, 19, 22, 3, Y[4])
    hline(d, 23, 25, 3, Y[3])
    px(d, 26, 3, Y[2])

    # y=2: wide pinched 3/4 top mouth showing dark concave interior & lit far-right inner wall
    hline(d, 2, 27, 2, Y[0])
    px(d, 3, 2, Y[4])
    hline(d, 4, 8, 2, Y[0])
    hline(d, 9, 11, 2, O[1])
    hline(d, 12, 13, 2, Y[2])
    hline(d, 14, 16, 2, Y[0])
    hline(d, 17, 19, 2, Y[1])
    hline(d, 20, 22, 2, O[2])
    hline(d, 23, 24, 2, Y[2])
    px(d, 25, 2, Y[4])
    px(d, 26, 2, Y[3])

    # y=1: tilted left back rim + pinched center dip + right hollow cup opening
    hline(d, 5, 26, 1, Y[0])
    hline(d, 6, 10, 1, Y[4])
    hline(d, 11, 12, 1, Y[3])
    hline(d, 13, 14, 1, Y[2])
    hline(d, 15, 17, 1, Y[0])
    hline(d, 18, 20, 1, O[1])
    hline(d, 21, 23, 1, Y[1])
    px(d, 24, 1, Y[2])
    px(d, 25, 1, Y[3])

    # y=0: raised right half of bent back rim
    hline(d, 14, 24, 0, Y[0])
    hline(d, 15, 19, 0, Y[4])
    hline(d, 20, 22, 0, Y[3])
    px(d, 23, 0, Y[2])

    return img


def draw_shoulder_pad():
    """32x16 thick padded russet leather yoke shaped like a wide U lying flat in 3/4 view,
    with quilted diamond/channel stitching and two silver-buckled dark leather straps hanging down."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = C["ink"]
    A = C["aka"]
    CH = C["cha"]
    DW = C["darkwood"]
    W = C["wood"]
    ST = C["steel"]
    CW = C["coolwhite"]

    # 1. Soft opaque contact shadows under pad curve and hanging strap tips
    hline(d, 5, 6, 10, ink[1])
    hline(d, 25, 26, 10, ink[1])
    px(d, 6, 11, ink[1])
    hline(d, 25, 26, 11, ink[0])
    px(d, 27, 11, ink[1])
    hline(d, 12, 19, 12, ink[1])
    hline(d, 13, 18, 12, ink[0])
    px(d, 11, 15, ink[0])
    px(d, 12, 15, ink[1])
    px(d, 24, 15, ink[0])
    px(d, 25, 15, ink[1])

    # 2. Wide U-shaped padded russet leather yoke (x=2..29, y=0..11; wide central U-cutout x=10..21, y=0..4)
    # y=0: rounded back ends of U arms
    hline(d, 4, 8, 0, A[1])
    px(d, 9, 0, A[0])
    px(d, 22, 0, A[1])
    hline(d, 23, 27, 0, A[0])

    # y=1: upper quilted bolster tops + 3/4 inner walls of U-cutout
    px(d, 3, 1, A[1])
    hline(d, 4, 6, 1, A[6])
    hline(d, 7, 8, 1, A[5])
    px(d, 9, 1, A[2])
    px(d, 10, 1, A[0])

    px(d, 21, 1, A[0])
    px(d, 22, 1, A[6])
    hline(d, 23, 25, 1, A[5])
    hline(d, 26, 27, 1, A[4])
    px(d, 28, 1, A[0])

    # y=2: plump upper bolsters
    px(d, 2, 2, A[1])
    hline(d, 3, 5, 2, A[6])
    hline(d, 6, 8, 2, A[5])
    px(d, 9, 2, A[2])
    px(d, 10, 2, A[0])

    px(d, 21, 2, A[0])
    hline(d, 22, 25, 2, A[5])
    hline(d, 26, 27, 2, A[4])
    px(d, 28, 2, A[3])
    px(d, 29, 2, A[0])

    # y=3: Quilted stitch channel #1 across left and right U-arms
    px(d, 2, 3, A[1])
    px(d, 3, 3, A[3])
    px(d, 4, 3, A[2])
    px(d, 5, 3, CH[7])
    hline(d, 6, 7, 3, A[2])
    px(d, 8, 3, CH[6])
    px(d, 9, 3, A[1])
    px(d, 10, 3, A[0])

    px(d, 21, 3, A[0])
    px(d, 22, 3, A[4])
    px(d, 23, 3, CH[6])
    hline(d, 24, 25, 3, A[2])
    px(d, 26, 3, CH[6])
    px(d, 27, 3, A[2])
    px(d, 28, 3, A[1])
    px(d, 29, 3, A[0])

    # y=4: middle quilted bolsters catching top-left light below stitch seam #1
    px(d, 2, 4, A[1])
    hline(d, 3, 6, 4, A[6])
    hline(d, 7, 8, 4, A[5])
    px(d, 9, 4, A[4])
    px(d, 10, 4, A[2])
    px(d, 11, 4, A[0])

    px(d, 20, 4, A[0])
    hline(d, 21, 25, 4, A[5])
    hline(d, 26, 27, 4, A[4])
    px(d, 28, 4, A[3])
    px(d, 29, 4, A[0])

    # y=5: diagonal quilted stitch seam #2 starts + curved inner U-hollow closes at x=13..18
    px(d, 2, 5, A[1])
    px(d, 3, 5, A[4])
    px(d, 4, 5, A[2])
    px(d, 5, 5, CH[7])
    hline(d, 6, 9, 5, A[5])
    px(d, 10, 5, A[4])
    px(d, 11, 5, A[2])
    hline(d, 12, 19, 5, A[0])
    px(d, 20, 5, A[5])
    hline(d, 21, 24, 5, A[4])
    px(d, 25, 5, A[3])
    px(d, 26, 5, CH[6])
    hline(d, 27, 28, 5, A[2])
    px(d, 29, 5, A[0])

    # y=6: full bridge across U-pad with radial & center diamond quilted stitching
    px(d, 2, 6, A[0])
    px(d, 3, 6, A[5])
    px(d, 4, 6, A[6])
    px(d, 5, 6, A[2])
    px(d, 6, 6, CH[6])
    px(d, 7, 6, A[2])
    hline(d, 8, 10, 6, A[5])
    px(d, 11, 6, A[2])
    px(d, 12, 6, CH[6])
    hline(d, 13, 14, 6, A[5])
    hline(d, 15, 16, 6, A[2])
    hline(d, 17, 18, 6, A[5])
    px(d, 19, 6, CH[6])
    px(d, 20, 6, A[2])
    hline(d, 21, 23, 6, A[4])
    px(d, 24, 6, A[2])
    px(d, 25, 6, CH[6])
    px(d, 26, 6, A[2])
    px(d, 27, 6, A[5])
    px(d, 28, 6, A[3])
    px(d, 29, 6, A[0])

    # y=7: plump front bolsters + plump quilted center diamond puff (x=14..17)
    px(d, 3, 7, A[0])
    hline(d, 4, 6, 7, A[6])
    hline(d, 7, 10, 7, A[5])
    px(d, 11, 7, A[4])
    px(d, 12, 7, A[2])
    px(d, 13, 7, A[5])
    px(d, 14, 7, CH[7])
    hline(d, 15, 16, 7, A[6])
    px(d, 17, 7, CH[6])
    px(d, 18, 7, A[4])
    px(d, 19, 7, A[2])
    hline(d, 20, 23, 7, A[4])
    px(d, 24, 7, A[3])
    hline(d, 25, 26, 7, A[4])
    px(d, 27, 7, A[5])
    px(d, 28, 7, A[0])

    # y=8: front rolled piping on outer wings + bottom of center diamond quilt
    px(d, 4, 8, A[0])
    px(d, 5, 8, A[3])
    px(d, 6, 8, A[6])
    hline(d, 7, 11, 8, A[5])
    px(d, 12, 8, A[6])
    px(d, 13, 8, CH[6])
    px(d, 14, 8, A[5])
    hline(d, 15, 16, 8, A[2])
    px(d, 17, 8, A[4])
    px(d, 18, 8, CH[6])
    px(d, 19, 8, A[5])
    hline(d, 20, 24, 8, A[4])
    px(d, 25, 8, A[5])
    px(d, 26, 8, A[2])
    px(d, 27, 8, A[0])

    # y=9: thick front vertical leather wall on outer curve + center rolled leather piping
    px(d, 5, 9, A[0])
    px(d, 6, 9, A[2])
    px(d, 12, 9, A[3])
    hline(d, 13, 16, 9, A[6])
    hline(d, 17, 18, 9, A[5])
    px(d, 19, 9, A[2])
    px(d, 25, 9, A[1])
    px(d, 26, 9, A[0])

    # y=10: thick 3D front vertical leather wall across center bridge
    px(d, 6, 10, A[0])
    hline(d, 12, 14, 10, A[3])
    hline(d, 15, 17, 10, A[2])
    hline(d, 18, 19, 10, A[1])
    px(d, 25, 10, A[0])

    # y=11: dark russet bottom outline of center U-bridge
    hline(d, 12, 19, 11, A[0])

    # 3. Two broad dark-brown leather straps folded over front edge with bright silver buckles (y=7..15)
    # Left strap (x=7..11)
    d.rectangle([7, 7, 11, 14], fill=DW[0])
    # Anchor & bright fold over front rim (y=7..8)
    px(d, 7, 7, DW[1])
    px(d, 8, 7, W[4])
    px(d, 9, 7, CH[7])
    px(d, 10, 7, W[3])
    px(d, 7, 8, DW[1])
    px(d, 8, 8, W[6])
    px(d, 9, 8, W[5])
    px(d, 10, 8, W[4])
    # Vertical front strap drop (y=9..10)
    px(d, 8, 9, W[4])
    px(d, 9, 9, W[3])
    px(d, 10, 9, W[2])
    px(d, 8, 10, W[3])
    px(d, 9, 10, W[2])
    px(d, 10, 10, DW[2])
    # Left silver metal buckle (y=11..13, 5x3 frame with center prong)
    px(d, 7, 11, ST[1])
    px(d, 8, 11, CW[5])
    px(d, 9, 11, ST[6])
    px(d, 10, 11, ST[5])
    px(d, 11, 11, ST[1])
    px(d, 7, 12, ST[6])
    px(d, 8, 12, DW[1])
    px(d, 9, 12, ST[6])
    px(d, 10, 12, DW[0])
    px(d, 11, 12, ST[4])
    px(d, 7, 13, ST[1])
    px(d, 8, 13, ST[5])
    px(d, 9, 13, ST[6])
    px(d, 10, 13, ST[4])
    px(d, 11, 13, ST[0])
    # Left strap tongue hanging down below buckle (y=14..15)
    px(d, 8, 14, W[4])
    px(d, 9, 14, W[3])
    px(d, 10, 14, W[2])
    hline(d, 8, 10, 15, DW[0])

    # Right strap (x=20..24)
    d.rectangle([20, 7, 24, 14], fill=DW[0])
    # Anchor & fold over front rim (y=7..8)
    px(d, 20, 7, DW[1])
    px(d, 21, 7, W[4])
    px(d, 22, 7, CH[6])
    px(d, 23, 7, W[3])
    px(d, 20, 8, DW[1])
    px(d, 21, 8, W[5])
    px(d, 22, 8, W[4])
    px(d, 23, 8, W[3])
    # Vertical front strap drop (y=9..10)
    px(d, 21, 9, W[3])
    px(d, 22, 9, W[2])
    px(d, 23, 9, DW[3])
    px(d, 21, 10, W[2])
    px(d, 22, 10, DW[3])
    px(d, 23, 10, DW[2])
    # Right silver metal buckle (y=11..13, 5x3 frame with center prong)
    px(d, 20, 11, ST[1])
    px(d, 21, 11, ST[6])
    px(d, 22, 11, ST[5])
    px(d, 23, 11, ST[4])
    px(d, 24, 11, ST[0])
    px(d, 20, 12, ST[5])
    px(d, 21, 12, DW[1])
    px(d, 22, 12, ST[6])
    px(d, 23, 12, DW[0])
    px(d, 24, 12, ST[3])
    px(d, 20, 13, ST[1])
    px(d, 21, 13, ST[5])
    px(d, 22, 13, ST[6])
    px(d, 23, 13, ST[3])
    px(d, 24, 13, ST[0])
    # Right strap tongue hanging down below buckle (y=14..15)
    px(d, 21, 14, W[3])
    px(d, 22, 14, W[2])
    px(d, 23, 14, DW[2])
    hline(d, 21, 23, 15, DW[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-collapsed-goblet", (32, 16), draw_collapsed_goblet()),
        ("fa-cave-porters-shoulder-pad", (32, 16), draw_shoulder_pad()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()