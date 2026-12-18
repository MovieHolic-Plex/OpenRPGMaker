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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx], 255)


ALLOWED_RGBS = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_row(img, y, x_start, colors):
    for offset, c in enumerate(colors):
        if c is not None:
            img.putpixel((x_start + offset, y), c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_walnut_wheelbarrow():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque ground contact shadows under front wheel, tub, and both rear legs
    draw.rectangle([2, 14, 8, 15], fill=col("soil", 1))
    draw.rectangle([3, 15, 7, 15], fill=col("soil", 0))

    draw.rectangle([12, 14, 17, 14], fill=col("soil", 1))
    draw.rectangle([13, 14, 16, 14], fill=col("soil", 0))

    draw.rectangle([19, 14, 22, 15], fill=col("soil", 1))
    draw.rectangle([20, 15, 21, 15], fill=col("soil", 0))

    draw.rectangle([23, 12, 26, 13], fill=col("soil", 1))
    draw.rectangle([24, 13, 25, 13], fill=col("soil", 0))

    # 2. Far (back) twig leg and far straight twig handle in 3/4 depth
    draw.rectangle([24, 6, 26, 12], fill=col("darkwood", 0))
    draw.line([(25, 6), (25, 7)], fill=col("wood", 4))
    img.putpixel((25, 11), col("darkwood", 4))

    draw.rectangle([22, 3, 29, 5], fill=col("darkwood", 0))
    draw.line([(22, 4), (24, 4)], fill=col("wood", 4))
    draw.line([(25, 4), (27, 4)], fill=col("wood", 5))
    img.putpixel((28, 4), col("wood", 6))
    draw.line([(22, 5), (28, 5)], fill=col("darkwood", 1))
    img.putpixel((25, 5), col("darkwood", 2))

    # 3. Clear 9x9 spoked front wheel (x=1..9, y=6..14, center at 5,10)
    draw.rectangle([3, 6, 7, 14], fill=col("wood", 0))
    draw.rectangle([2, 7, 8, 13], fill=col("wood", 0))
    draw.rectangle([1, 8, 9, 12], fill=col("wood", 0))
    draw.rectangle([3, 8, 7, 12], fill=(0, 0, 0, 0))

    # Wheel wooden tire shading (top-left lit, bottom-right shaded)
    put_row(img, 7, 3, [col("wood", 6), col("wood", 5), col("wood", 5), col("wood", 4), col("wood", 3)])
    put_row(img, 13, 3, [col("wood", 3), col("wood", 2), col("wood", 3), col("wood", 2), col("wood", 1)])
    for y, shade_l, shade_r in [(8, 6, 3), (9, 5, 2), (10, 5, 3), (11, 4, 2), (12, 3, 2)]:
        img.putpixel((2, y), col("wood", shade_l))
        img.putpixel((8, y), col("wood", shade_r))

    # Inner rim bevels, cross spokes, open transparent spoke windows, and button hub
    for bx, by in [(3, 8), (7, 8), (3, 12), (7, 12), (4, 9), (6, 9), (4, 11), (6, 11)]:
        img.putpixel((bx, by), col("wood", 1))
    draw.line([(5, 8), (5, 9)], fill=col("cedar", 5))
    draw.line([(5, 11), (5, 12)], fill=col("cedar", 4))
    draw.line([(3, 10), (4, 10)], fill=col("cedar", 5))
    draw.line([(6, 10), (7, 10)], fill=col("cedar", 4))
    img.putpixel((5, 10), col("cream", 5))

    # 4. Near twig fork bar, under-tub chassis cradle, near leg, and near straight handle
    draw.line([(6, 10), (9, 10)], fill=col("wood", 5))
    img.putpixel((10, 10), col("darkwood", 4))
    draw.line([(8, 11), (10, 11)], fill=col("darkwood", 0))

    draw.line([(11, 11), (15, 11)], fill=col("wood", 4))
    draw.line([(16, 11), (21, 11)], fill=col("darkwood", 4))
    draw.line([(11, 12), (19, 12)], fill=col("darkwood", 0))

    # Near rear support leg (x=19..22, y=11..14)
    draw.line([(19, 12), (19, 13)], fill=col("darkwood", 0))
    draw.line([(22, 11), (22, 13)], fill=col("darkwood", 0))
    draw.line([(20, 14), (21, 14)], fill=col("darkwood", 0))
    draw.line([(20, 11), (20, 12)], fill=col("wood", 5))
    img.putpixel((20, 13), col("darkwood", 4))
    draw.line([(21, 11), (21, 13)], fill=col("darkwood", 2))

    # Near straight twig handle (x=21..30, y=8..10)
    draw.rectangle([21, 8, 30, 10], fill=col("darkwood", 0))
    draw.line([(21, 9), (23, 9)], fill=col("wood", 4))
    draw.line([(24, 9), (27, 9)], fill=col("wood", 5))
    draw.line([(28, 9), (29, 9)], fill=col("wood", 6))
    draw.line([(21, 10), (28, 10)], fill=col("darkwood", 1))

    # 5. Half-walnut shell tub: open concave interior (top 45%) + furrowed exterior belly
    walnut_spans = [
        (1, 11, 20),
        (2, 9, 22),
        (3, 8, 23),
        (4, 8, 23),
        (5, 8, 23),
        (6, 8, 23),
        (7, 9, 22),
        (8, 9, 21),
        (9, 10, 20),
        (10, 11, 19),
    ]
    for y, x0, x1 in walnut_spans:
        draw.line([(x0, y), (x1, y)], fill=col("cha", 0))

    c_ch = [col("cha", i) for i in range(8)]
    c_cr = [col("cream", i) for i in range(7)]
    c_cd = [col("cedar", i) for i in range(7)]

    # Open 3/4 walnut split rim, recessed hollow chambers, and central walnut septum
    put_row(
        img, 2, 11,
        [c_cr[4], c_cr[5], c_cr[5], c_cr[4], c_cr[3], c_cr[4], c_cr[4], c_cr[3], c_cr[3], c_cr[2]]
    )
    put_row(
        img, 3, 9,
        [
            c_cr[5], c_cr[4],
            c_ch[1], c_ch[1], c_ch[2], c_ch[2],
            c_cr[2],
            c_ch[2], c_cd[2], c_cd[3], c_cd[4], c_cr[3],
            c_cr[4], c_ch[3],
        ]
    )
    put_row(
        img, 4, 9,
        [
            c_cr[5], c_cr[4],
            c_ch[2], c_cd[2], c_cd[3], c_cd[2],
            c_cr[3], c_cr[2],
            c_cd[3], c_cd[4], c_cd[4], c_cr[3],
            c_cr[4], c_cr[3],
        ]
    )
    put_row(
        img, 5, 9,
        [
            c_ch[5],
            c_cr[5], c_cr[5], c_cr[4], c_cr[5], c_cr[4], c_cr[5], c_cr[4], c_cr[4], c_cr[3], c_cr[3], c_cr[2],
            c_ch[4], c_ch[2],
        ]
    )

    # Deeply furrowed, wrinkled brown walnut shell exterior (undulating ridges & pits)
    put_row(
        img, 6, 9,
        [
            c_ch[6], c_ch[5], c_ch[2], c_ch[6], c_ch[5], c_ch[2],
            c_ch[5], c_ch[6], c_ch[3], c_ch[5], c_ch[4], c_ch[2], c_ch[3], c_ch[1],
        ]
    )
    put_row(
        img, 7, 10,
        [
            c_ch[5], c_ch[6], c_ch[2], c_ch[1], c_ch[5], c_ch[4],
            c_ch[1], c_ch[2], c_ch[4], c_ch[3], c_ch[1], c_ch[2],
        ]
    )
    put_row(
        img, 8, 10,
        [
            c_ch[4], c_ch[2], c_ch[5], c_ch[4], c_ch[1], c_ch[3],
            c_ch[4], c_ch[1], c_ch[2], c_ch[3], c_ch[1],
        ]
    )
    put_row(
        img, 9, 11,
        [c_ch[3], c_ch[2], c_ch[1], c_ch[3], c_ch[2], c_ch[1], c_ch[2], c_ch[1], c_ch[1]]
    )

    return img


def draw_dewdrop_pitcher_plant():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fl = [col("foliage", i) for i in range(7)]
    gr = [col("green", i) for i in range(6)]
    ms = [col("moss", i) for i in range(6)]
    pk = [col("pink", i) for i in range(6)]
    gl = [col("glass", i) for i in range(7)]
    cw = [col("coolwhite", i) for i in range(6)]
    wh6 = col("white", 6)
    ink0 = col("ink", 0)

    # 1. Ground contact shadow under basal leaf rosette
    draw.line([(1, 29), (14, 29)], fill=fl[0])
    draw.line([(2, 30), (13, 30)], fill=ink0)
    img.putpixel((2, 30), fl[0])
    img.putpixel((13, 30), fl[0])
    draw.line([(4, 31), (11, 31)], fill=fl[0])

    # 2. Ground leaf rosette (6 pointed radiating leaves in 3/4 perspective)
    draw.rectangle([5, 25, 10, 28], fill=fl[2])
    draw.line([(5, 28), (10, 28)], fill=fl[0])

    # Back-left & back-right rosette leaves
    draw.polygon([(1, 24), (3, 23), (5, 24), (4, 25), (2, 25)], fill=fl[0])
    put_row(img, 24, 2, [fl[5], fl[4], fl[3]])
    put_row(img, 25, 3, [fl[3], fl[2]])

    draw.polygon([(10, 24), (12, 23), (14, 24), (13, 25), (11, 25)], fill=fl[0])
    put_row(img, 24, 11, [fl[3], fl[4], fl[4]])
    put_row(img, 25, 11, [fl[2], fl[2]])

    # Broad left & right side leaves
    put_row(img, 25, 1, [fl[0], fl[0], fl[4], fl[3]])
    put_row(img, 26, 0, [fl[0], fl[6], fl[5], fl[5], fl[4], fl[3]])
    put_row(img, 27, 0, [fl[0], fl[4], fl[5], fl[4], fl[3], fl[2]])
    put_row(img, 28, 1, [fl[0], fl[0], fl[0]])

    put_row(img, 25, 11, [fl[3], fl[3], fl[0], fl[0]])
    put_row(img, 26, 10, [fl[3], fl[4], fl[4], fl[5], fl[4], fl[0]])
    put_row(img, 27, 10, [fl[2], fl[3], fl[4], fl[3], fl[2], fl[0]])
    put_row(img, 28, 12, [fl[0], fl[0], fl[0]])

    # Foreground front-left & front-right leaves
    put_row(img, 27, 4, [fl[0], fl[4], fl[3], fl[2]])
    put_row(img, 28, 3, [fl[0], fl[5], fl[6], fl[4], fl[1]])
    put_row(img, 29, 2, [fl[0], fl[5], fl[4], fl[3], fl[0]])
    put_row(img, 30, 2, [fl[0], fl[0], fl[0]])

    put_row(img, 27, 8, [fl[2], fl[3], fl[3], fl[0]])
    put_row(img, 28, 8, [fl[0], fl[4], fl[5], fl[3], fl[0]])
    put_row(img, 29, 9, [fl[0], fl[3], fl[4], fl[2], fl[0]])
    put_row(img, 30, 11, [fl[0], fl[0], fl[0]])

    # 3. Pitcher 1 (Tall central trumpet-shaped green pitcher, y=1..25)
    # Tapering tubular body rising from rosette
    img.putpixel((7, 25), gr[0])
    put_row(img, 24, 6, [gr[0], gr[1], gr[0]])
    put_row(img, 23, 6, [gr[0], gr[2], gr[0]])
    put_row(img, 22, 6, [gr[0], gr[2], gr[0]])
    put_row(img, 21, 6, [gr[0], gr[2], gr[1], gr[0]])
    put_row(img, 20, 6, [gr[0], gr[3], gr[1], gr[0]])
    put_row(img, 19, 6, [gr[0], gr[3], gr[2], gr[0]])
    put_row(img, 18, 5, [gr[0], gr[3], gr[2], gr[1], gr[0]])
    put_row(img, 17, 5, [gr[0], gr[4], ms[3], gr[1], gr[0]])
    put_row(img, 16, 5, [gr[0], gr[4], gr[3], gr[1], gr[0]])
    put_row(img, 15, 5, [gr[0], gr[4], ms[3], gr[2], gr[0]])
    put_row(img, 14, 5, [gr[0], gr[4], gr[3], gr[2], gr[0]])
    put_row(img, 13, 5, [gr[0], gr[5], ms[4], gr[3], gr[0]])
    put_row(img, 12, 5, [gr[0], gr[5], gr[4], gr[3], gr[1], gr[0]])
    put_row(img, 11, 5, [gr[0], gr[5], ms[4], gr[3], gr[2], gr[0]])
    put_row(img, 10, 5, [gr[0], gr[5], gr[4], gr[3], gl[5], gr[0]])

    # Pitcher 1 flared ribbed rim, dark 3/4 open mouth, and glistening water drop on rim
    put_row(img, 6, 4, [gr[0], ms[5], gr[5], ms[4], gr[4], ms[3], gr[3], gr[0]])
    put_row(img, 7, 4, [gr[0], gr[5], ink0, ink0, ink0, gr[0], gr[3], gr[0]])
    put_row(img, 8, 4, [gr[0], ms[5], ink0, ink0, gr[0], wh6, cw[4], gl[0]])
    put_row(img, 9, 4, [gr[0], gr[5], ms[5], gr[4], ms[4], cw[5], gl[4], gl[0]])

    # Pitcher 1 broad poised pink lid leaf (operculum)
    put_row(img, 1, 6, [pk[0], pk[0], pk[0], pk[0]])
    put_row(img, 2, 5, [pk[0], pk[5], pk[5], pk[4], pk[3], pk[0]])
    put_row(img, 3, 4, [pk[0], pk[5], pk[4], pk[4], pk[3], pk[3], pk[2], pk[0]])
    put_row(img, 4, 4, [pk[0], pk[3], pk[2], pk[2], pk[1], pk[1], pk[0], pk[0]])
    put_row(img, 5, 5, [pk[0], pk[2], pk[0], pk[0], pk[0]])

    # 4. Pitcher 2 (Medium right-leaning trumpet pitcher, x=8..15, y=10..25)
    put_row(img, 25, 8, [gr[0], gr[0]])
    put_row(img, 24, 8, [gr[0], gr[2], gr[0]])
    put_row(img, 23, 8, [gr[0], gr[3], gr[1], gr[0]])
    put_row(img, 22, 9, [gr[0], gr[3], gr[2], gr[0]])
    put_row(img, 21, 9, [gr[0], gr[3], gr[2], gr[1], gr[0]])
    put_row(img, 20, 9, [gr[0], gr[4], gr[3], gr[1], gr[0]])
    put_row(img, 19, 10, [gr[0], gr[4], ms[3], gr[2], gr[0]])
    put_row(img, 18, 10, [gr[0], gr[4], gr[3], gr[2], gr[0]])
    put_row(img, 17, 10, [gr[0], gr[5], ms[4], gr[3], gr[1], gr[0]])
    put_row(img, 16, 10, [gr[0], gl[5], gr[4], gr[3], gr[2], gr[0]])

    # Pitcher 2 open mouth, shiny rim water drop, and pink lid flap
    put_row(img, 13, 10, [gr[0], gr[5], ms[4], gr[4], gr[3], gr[0]])
    put_row(img, 14, 10, [gr[0], gr[5], ink0, ink0, gr[3], gr[0]])
    put_row(img, 15, 10, [gr[0], wh6, cw[4], ms[4], gr[3], gr[0]])

    put_row(img, 10, 12, [pk[0], pk[0], pk[0]])
    put_row(img, 11, 11, [pk[0], pk[5], pk[4], pk[3], pk[0]])
    put_row(img, 12, 11, [pk[0], pk[3], pk[2], pk[1], pk[0]])

    # 5. Pitcher 3 (Smaller left-leaning trumpet pitcher, x=0..6, y=13..25)
    put_row(img, 25, 5, [gr[0], gr[0]])
    put_row(img, 24, 4, [gr[0], gr[3], gr[1], gr[0]])
    put_row(img, 23, 3, [gr[0], gr[3], gr[2], gr[0]])
    put_row(img, 22, 2, [gr[0], gr[4], gr[2], gr[1], gr[0]])
    put_row(img, 21, 2, [gr[0], gr[4], gr[3], gr[1], gr[0]])
    put_row(img, 20, 1, [gr[0], gr[5], ms[4], gr[2], gr[0]])
    put_row(img, 19, 1, [gr[0], gr[5], gl[5], gr[3], gr[0]])

    # Pitcher 3 open mouth, shiny rim water drop, and pink lid flap
    put_row(img, 16, 0, [gr[0], gr[5], ms[5], gr[4], gr[3], gr[0]])
    put_row(img, 17, 0, [gr[0], gr[5], ink0, ink0, gr[3], gr[0]])
    put_row(img, 18, 0, [gr[0], gr[5], ms[4], wh6, cw[4], gr[0]])

    put_row(img, 13, 1, [pk[0], pk[0], pk[0]])
    put_row(img, 14, 0, [pk[0], pk[5], pk[4], pk[3], pk[0]])
    put_row(img, 15, 0, [pk[0], pk[3], pk[2], pk[1], pk[0]])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walnut-wheelbarrow", (32, 16), draw_walnut_wheelbarrow()),
        ("fa-dewdrop-pitcher-plant", (16, 32), draw_dewdrop_pitcher_plant()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()