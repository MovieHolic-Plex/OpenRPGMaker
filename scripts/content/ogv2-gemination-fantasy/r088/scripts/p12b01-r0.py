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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put_px(img, x, y, color, only_empty=False):
    if 0 <= x < img.width and 0 <= y < img.height:
        if only_empty and img.getpixel((x, y))[3] != 0:
            return
        img.putpixel((x, y), color)


def draw_bottle_gourd(img, spans, x_start, x_end):
    g = RAMP["midori"]
    mask = {
        (x, y)
        for x, (yt, yb) in spans.items()
        for y in range(yt, yb + 1)
    }

    for x, (yt, yb) in spans.items():
        dx = x - x_start
        iy_top = yt + 1
        iy_bot = yb - 1
        h_int = max(1, iy_bot - iy_top + 1)

        for y in range(yt, yb + 1):
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_edge:
                put_px(img, x, y, g[0])
                continue

            ry = y - iy_top
            v = ry / max(1, h_int - 1)

            if dx <= 11:
                # Plump rounded-elongated bottle belly in 3/4 top-down view
                if ry == 0:
                    col = g[6] if 2 <= dx <= 9 else g[5]
                elif v <= 0.36:
                    # Top plane (~35% height) lit from top-left
                    is_spec = (
                        (ry == 1 and 3 <= dx <= 7)
                        or (ry == 2 and (4 <= dx <= 8 or dx == 10))
                    )
                    if is_spec:
                        col = g[7]
                    elif dx <= 10:
                        col = g[6]
                    else:
                        col = g[5]
                elif v <= 0.56:
                    # Upper-front turn with subtle longitudinal gourd rib modulation
                    if 3 <= dx <= 6 and ry <= 4:
                        col = g[6] if dx in (4, 5) else g[5]
                    elif dx <= 8:
                        col = g[5]
                    else:
                        col = g[4]
                elif v <= 0.78:
                    # Shaded front belly face
                    if dx <= 2:
                        col = g[4]
                    elif dx <= 9:
                        col = g[3]
                    else:
                        col = g[2]
                else:
                    # Deep lower underside core shadow
                    col = g[1] if 7 <= dx <= 10 else g[2]
            else:
                # Graceful bottle-shoulder taper and thin curved neck
                if ry == 0:
                    if dx in (13, 14):
                        col = g[7]
                    elif dx <= 18:
                        col = g[6]
                    else:
                        col = g[5]
                elif ry == h_int - 1:
                    col = g[3] if dx <= 14 else g[2]
                else:
                    if v < 0.45:
                        col = g[6] if dx <= 15 else g[5]
                    elif dx <= 15:
                        col = g[5]
                    elif dx <= 20:
                        col = g[4]
                    else:
                        col = g[3]

            put_px(img, x, y, col)


def draw_stem(img, base_x, base_y):
    w = RAMP["wood"]
    stem_pixels = [
        (base_x, base_y, w[2]),
        (base_x + 1, base_y - 1, w[0]),
        (base_x + 1, base_y, w[6]),
        (base_x + 1, base_y + 1, w[3]),
        (base_x + 1, base_y + 2, w[0]),
        (base_x + 2, base_y, w[0]),
        (base_x + 2, base_y + 1, w[4]),
        (base_x + 2, base_y + 2, w[0]),
        (base_x + 3, base_y + 1, w[0]),
    ]
    for px, py, col in stem_pixels:
        put_px(img, px, py, col)


def draw_small_leaf(img):
    f = RAMP["foliage"]
    s = RAMP["soil"]
    # Single small garden leaf lying flat on the ground beside the gourds (x=10..20, y=24..29)
    rows = {
        24: {13: f[0], 14: f[0], 15: f[0], 16: f[0], 17: f[0]},
        25: {11: f[0], 12: f[0], 13: f[5], 14: f[5], 15: f[5], 16: f[4], 17: f[4], 18: f[0], 19: f[0]},
        26: {10: f[0], 11: f[5], 12: f[6], 13: f[6], 14: f[5], 15: f[6], 16: f[4], 17: f[4], 18: f[5], 19: f[3], 20: f[0]},
        27: {11: f[0], 12: f[0], 13: f[4], 14: f[3], 15: f[3], 16: f[3], 17: f[2], 18: f[0], 19: f[0]},
        28: {12: f[0], 13: f[2], 14: f[2], 15: f[2], 16: f[2], 17: f[0]},
        29: {13: f[0], 14: f[0], 15: f[0], 16: f[0]},
    }
    for y, cols in rows.items():
        for x, col in cols.items():
            put_px(img, x, y, col)

    # Soft opaque contact shadow beneath the small leaf
    shadow_pts = [
        (13, 30, s[1]),
        (14, 30, s[0]),
        (15, 30, s[0]),
        (16, 30, s[0]),
        (17, 29, s[1]),
        (18, 28, s[1]),
        (19, 28, s[1]),
    ]
    for sx, sy, col in shadow_pts:
        put_px(img, sx, sy, col, only_empty=True)


def make_gourd_knot_sprite():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    g = RAMP["midori"]
    s = RAMP["soil"]

    # Back pale green bottle gourd lying flat on the ground (x=4..27, stem x=27..30)
    back_spans = {
        4: (6, 9),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
        8: (3, 13),
        9: (3, 13),
        10: (3, 13),
        11: (3, 13),
        12: (3, 12),
        13: (4, 12),
        14: (4, 11),
        15: (5, 11),
        16: (6, 11),
        17: (6, 11),
        18: (7, 11),
        19: (7, 11),
        20: (8, 12),
        21: (8, 12),
        22: (9, 13),
        23: (9, 13),
        24: (10, 14),
        25: (11, 15),
        26: (12, 15),
        27: (13, 15),
    }

    # Front pale green bottle gourd lying parallel beside it, neck curving the exact same way
    front_spans = {
        2: (15, 18),
        3: (13, 20),
        4: (12, 21),
        5: (12, 21),
        6: (11, 22),
        7: (11, 22),
        8: (11, 22),
        9: (11, 22),
        10: (12, 22),
        11: (12, 21),
        12: (13, 21),
        13: (14, 20),
        14: (15, 20),
        15: (15, 20),
        16: (16, 20),
        17: (16, 20),
        18: (17, 21),
        19: (17, 21),
        20: (18, 22),
        21: (18, 22),
        22: (19, 23),
        23: (20, 24),
        24: (21, 24),
        25: (22, 24),
    }

    # 1. Draw back gourd and its woody stem
    draw_bottle_gourd(img, back_spans, 4, 27)
    draw_stem(img, 27, 14)

    # Add crevice occlusion along the back gourd's lower belly right above the front gourd
    for x in range(6, 13):
        fy_top = front_spans[x][0]
        if (fy_top - 1) > back_spans[x][0]:
            put_px(img, x, fy_top - 1, g[1] if 7 <= x <= 10 else g[2])

    # Ground contact shadow under back gourd's body cleft, neck, and stem
    for x, (_, yb) in back_spans.items():
        col = s[1] if x in (4, 13) else s[0]
        put_px(img, x, yb + 1, col, only_empty=True)
    for sx, sy, col in [(28, 17, s[0]), (29, 17, s[0]), (30, 16, s[1])]:
        put_px(img, sx, sy, col, only_empty=True)

    # 2. Draw front gourd and its woody stem
    draw_bottle_gourd(img, front_spans, 2, 25)
    draw_stem(img, 25, 23)

    # Ground contact shadow anchoring front gourd belly, thin curved neck, and stem flat to ground
    for x, (_, yb) in front_spans.items():
        if x == 2:
            continue
        col = s[1] if x == 3 else s[0]
        put_px(img, x, yb + 1, col, only_empty=True)
        if 6 <= x <= 9:
            put_px(img, x, yb + 2, s[1], only_empty=True)
    for sx, sy, col in [(26, 26, s[0]), (27, 26, s[0]), (28, 25, s[1])]:
        put_px(img, sx, sy, col, only_empty=True)

    # 3. Draw single small green leaf beside the gourds on the ground (nothing on top)
    draw_small_leaf(img)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = make_gourd_knot_sprite()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-garden-gourd-knot.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()