import math
import os
import sys
from PIL import Image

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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB_PALETTE = {
    ramp: [hex_to_rgb(c) for c in colors]
    for ramp, colors in PALETTE.items()
}

ALLOWED_RGBS = {
    rgb
    for colors in RGB_PALETTE.values()
    for rgb in colors
}


def col(ramp, idx):
    r, g, b = RGB_PALETTE[ramp][idx]
    return (r, g, b, 255)


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def draw_feast_pie():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    def in_dish_rim(x, y):
        return in_ellipse(x, y, 15.5, 8.6, 14.6, 4.6)

    def in_dish_base(x, y):
        return in_ellipse(x, y, 15.5, 10.3, 13.4, 4.3)

    def in_dish(x, y):
        return 0 <= x < w and 0 <= y <= 14 and (in_dish_rim(x, y) or in_dish_base(x, y))

    # 1. Soft opaque contact shadow under the silver dish
    for x in range(6, 26):
        px[x, 15] = col("asphalt", 1) if x in (6, 7, 24, 25) else col("ink", 0)
    for x in range(4, 28):
        if not in_dish(x, 14) and in_dish(x, 13):
            px[x, 14] = col("asphalt", 1) if x in (4, 5, 26, 27) else col("ink", 0)

    # 2. Low silver dish / salver (flared side rim + 3/4 metallic front wall)
    for y in range(2, 15):
        for x in range(w):
            if not in_dish(x, y):
                continue
            is_outer = (
                not in_dish(x - 1, y)
                or not in_dish(x + 1, y)
                or not in_dish(x, y - 1)
                or not in_dish(x, y + 1)
            )
            if is_outer:
                if y <= 8 and x < 16:
                    px[x, y] = col("steel", 1)
                else:
                    px[x, y] = col("steel", 0)
            elif in_dish_rim(x, y):
                is_rim_lip = (
                    not in_dish_rim(x, y + 1)
                    or not in_dish_rim(x - 1, y)
                    or not in_dish_rim(x + 1, y)
                )
                if is_rim_lip:
                    if x <= 6:
                        px[x, y] = col("coolwhite", 5)
                    elif x <= 11:
                        px[x, y] = col("steel", 6)
                    elif x <= 20:
                        px[x, y] = col("steel", 5)
                    elif x <= 25:
                        px[x, y] = col("steel", 4)
                    else:
                        px[x, y] = col("steel", 3)
                else:
                    if x < 10:
                        px[x, y] = col("steel", 5)
                    elif x <= 21:
                        px[x, y] = col("steel", 4)
                    else:
                        px[x, y] = col("steel", 3)
            else:
                # Sloped 3/4 metallic front wall of dish
                if x <= 8:
                    px[x, y] = col("steel", 4)
                elif x <= 13:
                    px[x, y] = col("steel", 5)
                elif x <= 19:
                    px[x, y] = col("steel", 3)
                elif x <= 24:
                    px[x, y] = col("steel", 2)
                else:
                    px[x, y] = col("steel", 1)

    # 3. Big round golden pie (crimped crust ring + lattice top over berry filling)
    def in_pie_top(x, y):
        return in_ellipse(x, y, 15.5, 7.4, 12.5, 4.6)

    def in_pie_body(x, y):
        return 0 <= x < w and 0 <= y <= 12 and (
            in_pie_top(x, y) or in_ellipse(x, y, 15.5, 8.1, 12.3, 4.5)
        )

    def in_lattice(x, y):
        return in_ellipse(x, y, 15.5, 7.3, 9.7, 3.15)

    for y in range(2, 13):
        for x in range(w):
            if not in_pie_body(x, y):
                continue
            is_pie_outline = (
                not in_pie_body(x - 1, y)
                or not in_pie_body(x + 1, y)
                or not in_pie_body(x, y - 1)
                or not in_pie_body(x, y + 1)
            )
            if is_pie_outline:
                if y <= 7 and x <= 18:
                    px[x, y] = col("orange", 1)
                else:
                    px[x, y] = col("orange", 0)
            elif not in_pie_top(x, y):
                # 3D baked crust front wall thickness
                px[x, y] = col("orange", 2) if x < 16 else col("orange", 1)
            elif in_lattice(x, y):
                # Lattice top: woven golden pastry strips over rich berry glaze
                a = (x + y) % 4
                b = (x - y) % 4
                lit_zone = (x + y * 1.5) < 27.5
                mid_zone = (x + y * 1.5) < 33.5
                near_upper_rim = not in_lattice(x, y - 1)

                if a == 0 and b == 0:
                    if lit_zone:
                        px[x, y] = col("orange", 5)
                    elif mid_zone:
                        px[x, y] = col("orange", 4)
                    else:
                        px[x, y] = col("orange", 3)
                elif b == 0:
                    if lit_zone:
                        px[x, y] = col("orange", 4)
                    elif mid_zone:
                        px[x, y] = col("orange", 3)
                    else:
                        px[x, y] = col("orange", 2)
                elif a == 0:
                    px[x, y] = col("orange", 3) if lit_zone else col("orange", 2)
                else:
                    if near_upper_rim or (a == 1 and b == 3):
                        px[x, y] = col("orange", 1)
                    elif a == 2 and b == 2:
                        px[x, y] = col("red", 3) if lit_zone else col("red", 2)
                    elif a == 3 and b == 3:
                        px[x, y] = col("maple", 1)
                    else:
                        px[x, y] = col("red", 1)
            else:
                # Scalloped / crimped golden crust ring
                ang = math.atan2((y - 7.4) / 4.6, (x - 15.5) / 12.5)
                wave = math.sin(ang * 18.0)
                light = -0.55 * ((x - 15.5) / 12.5) - 0.65 * ((y - 7.4) / 4.6)
                touches_lattice = (
                    in_lattice(x - 1, y)
                    or in_lattice(x + 1, y)
                    or in_lattice(x, y - 1)
                    or in_lattice(x, y + 1)
                )
                val = light + 0.42 * wave + (-0.16 if touches_lattice else 0.15)
                if val > 0.42:
                    px[x, y] = col("orange", 5)
                elif val > 0.05:
                    px[x, y] = col("orange", 4)
                elif val > -0.32:
                    px[x, y] = col("orange", 3)
                else:
                    px[x, y] = col("orange", 2)

    # 4. Small white swan neck and head decoration rising from the center
    swan_pixels = {
        # Crown outline above pie
        (14, 0): col("white", 0),
        (15, 0): col("white", 0),
        (16, 0): col("white", 0),
        # Head & upper arch
        (13, 1): col("white", 0),
        (14, 1): col("white", 6),
        (15, 1): col("white", 6),
        (16, 1): col("white", 4),
        (17, 1): col("white", 0),
        # Beak, eye/lore, cheek, and curving neck
        (11, 2): col("orange", 2),
        (12, 2): col("orange", 4),
        (13, 2): col("ink", 1),
        (14, 2): col("white", 5),
        (15, 2): col("white", 0),
        (16, 2): col("white", 6),
        (17, 2): col("white", 3),
        (18, 2): col("white", 0),
        # Chin outline & graceful S-neck
        (13, 3): col("white", 0),
        (14, 3): col("white", 0),
        (15, 3): col("white", 0),
        (16, 3): col("white", 6),
        (17, 3): col("white", 3),
        (18, 3): col("white", 0),
        # Mid neck
        (15, 4): col("white", 0),
        (16, 4): col("white", 6),
        (17, 4): col("white", 3),
        (18, 4): col("white", 0),
        # Lower neck sweeping into pie center
        (14, 5): col("white", 0),
        (15, 5): col("white", 6),
        (16, 5): col("white", 4),
        (17, 5): col("white", 0),
        # Collar rooted in middle of lattice
        (14, 6): col("white", 0),
        (15, 6): col("white", 5),
        (16, 6): col("white", 3),
        (17, 6): col("white", 0),
        # Base outline & tiny crust contact shadow
        (15, 7): col("white", 0),
        (16, 7): col("white", 0),
        (17, 7): col("orange", 1),
        (18, 6): col("orange", 1),
    }
    for (sx, sy), rgba in swan_pixels.items():
        px[sx, sy] = rgba

    return img


def draw_brocade_hassock():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Low round purple cushion seen from 3/4 above:
    # interlocking hollow gold brocade diamonds (no central spot) + 4 hanging corner tassels
    cmap = {
        ".": (0, 0, 0, 0),
        "S": col("asphalt", 1),
        "K": col("ink", 0),
        "D": col("brick", 0),
        "p": col("pink", 0),
        "m": col("rooftile", 1),
        "P": col("pink", 1),
        "L": col("pink", 2),
        "H": col("pink", 3),
        "o": col("yellow", 0),
        "g": col("yellow", 1),
        "a": col("yellow", 2),
        "G": col("yellow", 3),
        "Y": col("yellow", 4),
        "W": col("yellow", 5),
    }

    rows = [
        "................",
        "................",
        "................",
        "....DDDDDDDD....",
        "..DYHLLYGPPPGD..",
        "oDYLYLYLPGPGmaKo",
        "YWLLLYLPPmGmmmYa",
        "GaDPGPGPmGmamKag",
        "goDGPPPGammmaKgo",
        ".DPWaYYGGaagYpK.",
        ".DgYgLHPLPmgGoK.",
        ".DYGaPLmPmpGagK.",
        "..GgGmmpppDaoa..",
        "..ogoDDKKKKogo..",
        "..SKKKKKKKKKKS..",
        "................",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px[x, y] = cmap[ch]

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-feast-pie", (32, 16), draw_feast_pie()),
        ("fa-brocade-hassock", (16, 16), draw_brocade_hassock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()