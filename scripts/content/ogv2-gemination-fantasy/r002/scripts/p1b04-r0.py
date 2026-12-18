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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    draw.line([(x0, y), (x1, y)], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_trail_sewing_roll():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    wood = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    red = PAL["red"]
    ink = PAL["ink"]

    # Ground contact shadow (bottom and lower-right)
    px(img, 3, 15, ink[1])
    hline(draw, 4, 12, 15, ink[0])
    px(img, 13, 15, ink[1])
    px(img, 14, 14, ink[0])
    for sy in range(11, 14):
        px(img, 15, sy, ink[1])

    # Unrolled green felt base & rolled upper header (3/4 top plane y=1..8)
    hline(draw, 2, 13, 1, fol[0])
    draw.rectangle([1, 2, 14, 9], fill=fol[2], outline=fol[0])

    # Coiled top roll crest (lit from top-left)
    hline(draw, 2, 4, 2, fol[5])
    hline(draw, 5, 9, 2, fol[4])
    hline(draw, 10, 12, 2, fol[3])
    px(img, 13, 2, fol[1])  # coiled end shadow

    # Crease under top roll & shaded felt tray gradient
    px(img, 2, 3, fol[4])
    hline(draw, 3, 7, 3, fol[2])
    hline(draw, 8, 12, 3, fol[1])
    px(img, 13, 3, fol[2])

    for fy in range(4, 9):
        px(img, 2, fy, fol[4] if fy <= 6 else fol[3])
        for fx in range(3, 8):
            px(img, fx, fy, fol[3] if fy <= 6 else fol[2])
        for fx in range(8, 13):
            px(img, fx, fy, fol[2] if fy <= 7 else fol[1])
        px(img, 13, fy, fol[1])

    # Bone needle on left half of felt (x=3..6, y=4..8) with distinct eye & sharp tip
    px(img, 3, 4, crm[6])
    px(img, 4, 4, crm[5])
    px(img, 5, 4, crm[0])

    px(img, 3, 5, crm[5])
    px(img, 4, 5, crm[0])  # needle eye
    px(img, 5, 5, crm[4])
    px(img, 6, 5, crm[0])

    px(img, 3, 6, crm[0])
    px(img, 4, 6, crm[5])
    px(img, 5, 6, crm[6])
    px(img, 6, 6, crm[3])

    px(img, 4, 7, crm[0])
    px(img, 5, 7, crm[4])
    px(img, 6, 7, crm[5])

    px(img, 5, 8, crm[0])
    px(img, 6, 8, crm[6])  # sharp bone point

    # Red thread bobbin on right half of felt (x=8..12, y=4..8)
    # Top wooden bobbin flange
    px(img, 8, 4, ced[6])
    px(img, 9, 4, ced[5])
    px(img, 10, 4, ced[4])
    px(img, 11, 4, ced[3])
    px(img, 12, 4, ced[0])

    # Wound red thread core + loose thread tail at (8, 6)
    px(img, 9, 5, red[4])
    px(img, 10, 5, red[3])
    px(img, 11, 5, red[1])
    px(img, 12, 5, red[0])

    px(img, 8, 6, red[4])  # trailing red thread strand
    px(img, 9, 6, red[4])
    px(img, 10, 6, red[3])
    px(img, 11, 6, red[2])
    px(img, 12, 6, red[0])

    px(img, 9, 7, red[3])
    px(img, 10, 7, red[2])
    px(img, 11, 7, red[1])
    px(img, 12, 7, red[0])

    # Bottom wooden bobbin flange
    px(img, 8, 8, ced[5])
    px(img, 9, 8, ced[4])
    px(img, 10, 8, ced[3])
    px(img, 11, 8, ced[2])
    px(img, 12, 8, ced[0])
    px(img, 9, 9, ced[0])
    px(img, 10, 9, ced[0])

    # Scalloped leather pocket along near edge + 3/4 front face depth (y=9..14)
    # 3 scallop crests at x=(3,4), (7,8), (11,12)
    for sx in (3, 4, 7, 8, 11, 12):
        px(img, sx, 9, wood[0])

    # Row y=10: lit scallop rims & dark valley outlines
    for x in (1, 2, 5, 6, 9, 10, 13, 14):
        px(img, x, 10, wood[0])
    px(img, 3, 10, wood[6])
    px(img, 4, 10, wood[5])
    px(img, 7, 10, wood[6])
    px(img, 8, 10, wood[5])
    px(img, 11, 10, wood[5])
    px(img, 12, 10, wood[4])

    # Row y=11: upper leather pocket volume
    px(img, 1, 11, wood[0])
    row11 = [wood[5], wood[5], wood[4], wood[5], wood[4], wood[4], wood[4], wood[4], wood[3], wood[4], wood[3], wood[2]]
    for i, c in enumerate(row11):
        px(img, 2 + i, 11, c)
    px(img, 14, 11, wood[0])

    # Row y=12: pocket front face with cream saddle stitches & pleat shading
    px(img, 1, 12, wood[0])
    row12 = [wood[4], crm[4], wood[4], wood[2], wood[3], crm[4], wood[3], wood[2], wood[3], crm[3], wood[2], wood[1]]
    for i, c in enumerate(row12):
        px(img, 2 + i, 12, c)
    px(img, 14, 12, wood[0])

    # Row y=13: shaded lower bulge + green felt base corners peeking underneath
    px(img, 1, 13, fol[0])
    row13 = [fol[2], wood[3], wood[2], wood[2], wood[2], wood[3], wood[2], wood[2], wood[1], wood[1], wood[1], fol[1]]
    for i, c in enumerate(row13):
        px(img, 2 + i, 13, c)
    px(img, 14, 13, fol[0])

    # Row y=14: bottom outline & rolled leather tie tab
    px(img, 2, 14, fol[0])
    hline(draw, 3, 6, 14, wood[0])
    px(img, 7, 14, wood[4])
    hline(draw, 8, 12, 14, wood[0])
    px(img, 13, 14, fol[0])

    return img


def draw_snowshoe_pair():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ced = PAL["cedar"]
    crm = PAL["cream"]
    red = PAL["red"]
    stl = PAL["steel"]
    ink = PAL["ink"]

    # Bounds (y_top, y_bot) per column for smooth oval rims in 3/4 view
    # Snowshoe 1 (farther/underneath, tilted from top-left down-right)
    far_bounds = {
        1: (4, 7),
        2: (2, 9),
        3: (2, 10),
        4: (1, 10),
        5: (1, 10),
        6: (1, 10),
        7: (1, 11),
        8: (1, 11),
        9: (2, 11),
        10: (2, 11),
        11: (2, 11),
        12: (2, 11),
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (4, 12),
        18: (4, 12),
        19: (4, 12),
        20: (5, 11),
        21: (5, 11),
        22: (6, 10),
    }

    # Snowshoe 2 (nearer/overlapping, tilted from top-right down-left to foreground nearer toe)
    near_bounds = {
        8: (7, 11),
        9: (6, 12),
        10: (5, 13),
        11: (5, 14),
        12: (5, 14),
        13: (5, 14),
        14: (4, 14),
        15: (4, 14),
        16: (4, 13),
        17: (4, 13),
        18: (3, 13),
        19: (3, 13),
        20: (3, 12),
        21: (3, 12),
        22: (2, 12),
        23: (2, 11),
        24: (2, 11),
        25: (2, 11),
        26: (2, 10),
        27: (3, 10),
        28: (3, 9),
        29: (4, 9),
        30: (5, 8),
    }

    # Ground contact shadows under both snowshoes
    for x in range(3, 9):
        _, yb = far_bounds[x]
        px(img, x, yb + 1, ink[1] if x in (3, 8) else ink[0])
    for x in range(19, 22):
        _, yb = far_bounds[x]
        px(img, x, yb + 1, ink[1])
    for x in range(10, 31):
        _, yb = near_bounds[x]
        if yb + 1 < 16:
            shade = ink[1] if x in (10, 27, 28, 29, 30) else ink[0]
            px(img, x, yb + 1, shade)

    # Render Farther Willow Snowshoe (x=1..22)
    for x, (yt, yb) in far_bounds.items():
        for y in range(yt, yb + 1):
            if x == 1 or x == 22 or y == yt or y == yb:
                px(img, x, y, ced[0])
            elif x == 2:
                px(img, x, y, ced[4] if y < yb - 1 else ced[2])
            elif x == 21:
                px(img, x, y, ced[2] if y < yb - 1 else ced[1])
            elif y == yt + 1:
                px(img, x, y, ced[5] if x <= 7 else ced[4])
            elif y == yb - 1:
                # 3/4 vertical front face of farther willow rim
                px(img, x, y, ced[2] if x <= 7 else ced[1])
            elif y == yb - 2:
                # Near rim top bevel + pale rawhide lashing wrap
                if x in (5, 9):
                    px(img, x, y, crm[4])
                else:
                    px(img, x, y, ced[4] if x <= 7 else ced[3])
            else:
                # Interior: wooden toe crossbar at x=6 + pale rawhide diamond lattice
                if x == 6:
                    px(img, x, y, ced[4] if y <= yt + 3 else ced[3])
                elif y == yt + 2:
                    px(img, x, y, crm[3] if (x + y) % 2 == 0 else crm[0])
                else:
                    if (x + y) % 2 == 0:
                        px(img, x, y, crm[5] if x <= 8 else crm[4])
                    else:
                        px(img, x, y, crm[1])

    # Cast drop shadow from nearer snowshoe onto farther snowshoe at overlap border
    for x in (7, 8):
        for y in range(5, 11):
            if y < far_bounds[x][1]:
                px(img, x, y, crm[0] if (x + y) % 2 == 0 else ced[0])
    for x in range(18, 22):
        yb_near = near_bounds[x][1]
        if yb_near + 1 < far_bounds[x][1]:
            px(img, x, yb_near + 1, ced[1])

    # Render Nearer Willow Snowshoe (x=8..30) overlapping on top
    for x, (yt, yb) in near_bounds.items():
        thick_toe = 1 if 11 <= x <= 15 else 0
        for y in range(yt, yb + 1):
            if x == 8 or x == 30 or y == yt or y == yb:
                px(img, x, y, ced[0])
            elif x == 9:
                if y == yt + 1:
                    px(img, x, y, ced[6])
                elif y >= yb - 2:
                    px(img, x, y, ced[3] if y == yb - 2 else ced[1])
                else:
                    px(img, x, y, ced[5])
            elif x == 29:
                px(img, x, y, ced[3] if y <= yt + 2 else ced[1])
            elif y == yt + 1:
                if x <= 18:
                    px(img, x, y, ced[6] if x <= 14 else ced[5])
                elif x <= 25:
                    px(img, x, y, ced[5])
                else:
                    px(img, x, y, ced[4])
            elif y == yb - 1:
                # Lower shaded 3/4 front face of willow rim
                px(img, x, y, ced[1])
            elif thick_toe and y == yb - 2:
                # Upper 3/4 front face on thick upturned nearer toe
                px(img, x, y, ced[3] if x <= 13 else ced[2])
            elif y == yb - 2 - thick_toe:
                # Top bevel of near willow rim + pale rawhide lashing wraps
                if x in (18, 22, 26):
                    px(img, x, y, crm[5] if x <= 22 else crm[4])
                else:
                    px(img, x, y, ced[5] if x <= 16 else (ced[4] if x <= 24 else ced[3]))
            else:
                # Interior: wooden crossbars (toe bar x=16, tail bar x=25) & pale rawhide lattice
                if x == 16:
                    px(img, x, y, ced[4] if y <= yt + 3 else ced[3])
                elif x == 25:
                    px(img, x, y, ced[4] if y <= yt + 3 else ced[2])
                elif y == yt + 2:
                    # 1px inner rim overhang depth onto sunken lattice
                    px(img, x, y, crm[4] if (x + y) % 2 == 0 else crm[0])
                else:
                    if (x + y) % 2 == 0:
                        if x <= 20 and y <= yt + 4:
                            px(img, x, y, crm[6])
                        elif x <= 24:
                            px(img, x, y, crm[5])
                        else:
                            px(img, x, y, crm[4])
                    else:
                        px(img, x, y, crm[1] if x <= 24 else crm[0])

    # Red heel strap folded forward from toe crossbar (x=15..16) over the nearer toe (x=9..15)
    # Small steel binding buckle at crossbar
    px(img, 15, 7, stl[5])
    px(img, 16, 7, stl[3])
    px(img, 16, 8, stl[0])

    # Upper strap arm folding forward-left
    px(img, 15, 6, red[3])
    px(img, 14, 6, red[4])
    px(img, 13, 6, red[4])
    px(img, 14, 7, red[3])
    px(img, 13, 7, red[3])
    px(img, 12, 7, red[5])
    px(img, 11, 7, red[5])
    px(img, 12, 8, red[4])
    px(img, 11, 8, red[3])
    px(img, 10, 8, red[4])

    # Shadowed hollow inside the folded strap loop
    px(img, 13, 8, red[0])
    px(img, 14, 8, crm[3])
    px(img, 14, 9, red[0])

    # Lower strap arm coming forward from binding
    px(img, 16, 9, red[2])
    px(img, 15, 9, red[3])
    px(img, 16, 10, red[0])
    px(img, 15, 10, red[2])
    px(img, 14, 10, red[3])
    px(img, 13, 10, red[3])

    # Folded strap crest & vertical front drape wrapping over the nearer willow toe
    px(img, 9, 9, red[4])
    px(img, 10, 9, red[5])
    px(img, 11, 9, red[4])
    px(img, 12, 9, red[3])

    px(img, 9, 10, red[3])
    px(img, 10, 10, red[4])
    px(img, 11, 10, red[3])
    px(img, 12, 10, red[2])

    px(img, 9, 11, red[0])
    px(img, 10, 11, red[3])
    px(img, 11, 11, red[3])
    px(img, 12, 11, red[2])
    px(img, 13, 11, red[0])

    px(img, 10, 12, red[2])
    px(img, 11, 12, red[2])
    px(img, 12, 12, red[1])
    px(img, 13, 12, red[0])

    px(img, 10, 13, red[0])
    px(img, 11, 13, red[1])
    px(img, 12, 13, red[0])

    px(img, 11, 14, red[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trail-sewing-roll", (16, 16), draw_trail_sewing_roll()),
        ("fa-snowshoe-pair", (32, 16), draw_snowshoe_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()