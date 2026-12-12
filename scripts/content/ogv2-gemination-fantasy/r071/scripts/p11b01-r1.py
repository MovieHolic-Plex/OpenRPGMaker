import os
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGBS = set()
RAMPS = {}
for ramp_name, hex_list in PALETTE.items():
    RAMPS[ramp_name] = [hex_to_rgba(h) for h in hex_list]
    for rgba in RAMPS[ramp_name]:
        ALLOWED_RGBS.add(rgba[:3])


def col(ramp, idx):
    return RAMPS[ramp][idx]


def set_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        set_px(img, x, y, rgba)


def validate_image(img, expected_size, name):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_giants_skate_key():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    Y0 = col("yellow", 0)
    Y1 = col("yellow", 1)
    Y2 = col("yellow", 2)
    Y3 = col("yellow", 3)
    Y4 = col("yellow", 4)
    Y5 = col("yellow", 5)

    O2 = col("orange", 2)
    O3 = col("orange", 3)

    INK0 = col("ink", 0)
    INK1 = col("ink", 1)

    SHAD = col("pavement", 0)
    SHAD_DEEP = col("wood", 0)

    # Soft opaque ground contact shadows beneath butterfly bow wings and barrel shaft
    hline(img, 4, 10, 10, SHAD)
    hline(img, 5, 8, 10, SHAD_DEEP)
    set_px(img, 10, 9, SHAD)
    set_px(img, 11, 9, SHAD)

    hline(img, 22, 29, 10, SHAD)
    hline(img, 24, 27, 10, SHAD_DEEP)
    set_px(img, 20, 9, SHAD)
    set_px(img, 21, 9, SHAD)

    set_px(img, 12, 15, SHAD)
    set_px(img, 19, 15, SHAD)
    set_px(img, 20, 15, SHAD)
    for sy in (12, 13, 14):
        set_px(img, 20, sy, SHAD)

    # Wide flat T-shaped brass butterfly bow handle across top (y = 0..9, x = 1..30)
    hline(img, 4, 9, 0, Y0)
    hline(img, 22, 27, 0, Y0)

    for x, c in [(2, Y0), (3, Y0), (4, Y5), (5, Y5), (6, Y5), (7, Y4), (8, Y4), (9, Y3), (10, Y0), (11, Y0)]:
        set_px(img, x, 1, c)
    hline(img, 14, 17, 1, Y0)
    for x, c in [(20, Y0), (21, Y0), (22, Y4), (23, Y4), (24, Y4), (25, Y3), (26, Y3), (27, Y2), (28, Y0), (29, Y0)]:
        set_px(img, x, 1, c)

    row2 = {
        1: Y0, 2: Y5, 3: Y4, 4: Y4,
        5: Y0, 6: Y0, 7: Y0, 8: Y0,
        9: Y3, 10: Y4, 11: Y3, 12: Y0, 13: Y0,
        14: Y4, 15: Y5, 16: Y4, 17: Y3,
        18: Y0, 19: Y0, 20: Y3, 21: Y3, 22: Y3,
        23: Y0, 24: Y0, 25: Y0, 26: Y0,
        27: Y3, 28: Y3, 29: Y2, 30: Y0,
    }
    for x, c in row2.items():
        set_px(img, x, 2, c)

    # Hollow finger loop cutouts (x=5..8 and x=23..26 stay transparent)
    row3 = {
        1: Y0, 2: Y5, 3: Y4, 4: Y0,
        9: Y1, 10: Y4, 11: Y4, 12: Y3, 13: Y4,
        14: Y4, 15: Y5, 16: Y4, 17: Y3,
        18: Y3, 19: Y3, 20: Y3, 21: Y2, 22: Y0,
        27: Y2, 28: Y3, 29: Y2, 30: Y0,
    }
    for x, c in row3.items():
        set_px(img, x, 3, c)

    row4 = {
        1: Y0, 2: Y5, 3: Y0,
        10: Y1, 11: Y4, 12: Y3, 13: Y3,
        14: Y4, 15: Y5, 16: Y4, 17: Y3,
        18: Y3, 19: Y2, 20: Y2, 21: Y0,
        28: Y2, 29: Y2, 30: Y0,
    }
    for x, c in row4.items():
        set_px(img, x, 4, c)

    row5 = {
        1: Y0, 2: Y4, 3: Y3, 4: Y0,
        9: Y1, 10: Y3, 11: Y4, 12: Y3, 13: Y3,
        14: Y3, 15: Y4, 16: Y3, 17: Y2,
        18: Y2, 19: Y2, 20: Y2, 21: Y2, 22: Y0,
        27: Y2, 28: Y3, 29: Y1, 30: Y0,
    }
    for x, c in row5.items():
        set_px(img, x, 5, c)

    row6 = {
        1: Y0, 2: Y4, 3: Y4, 4: Y3,
        5: Y0, 6: Y0, 7: Y0, 8: Y0,
        9: Y3, 10: Y3,
        11: Y0, 12: Y4, 13: Y5, 14: Y5, 15: Y4, 16: Y4, 17: Y3, 18: Y2, 19: Y1, 20: Y0,
        21: Y2, 22: Y3,
        23: Y0, 24: Y0, 25: Y0, 26: Y0,
        27: Y2, 28: Y2, 29: Y1, 30: Y0,
    }
    for x, c in row6.items():
        set_px(img, x, 6, c)

    row7 = {
        1: Y0, 2: Y3, 3: Y4, 4: Y4, 5: Y4, 6: Y4, 7: Y3, 8: Y3, 9: Y3, 10: Y2,
        11: Y0, 12: Y3, 13: Y4, 14: Y4, 15: Y3, 16: Y3, 17: O3, 18: Y2, 19: Y1, 20: Y0,
        21: Y2, 22: Y3, 23: Y3, 24: Y3, 25: Y3, 26: Y2, 27: Y2, 28: Y2, 29: Y1, 30: Y0,
    }
    for x, c in row7.items():
        set_px(img, x, 7, c)

    row8 = {
        2: Y0, 3: Y2, 4: Y2, 5: O3, 6: O3, 7: Y2, 8: Y1, 9: Y1, 10: Y0,
        11: Y0, 12: Y0, 13: Y2, 14: Y3, 15: Y2, 16: Y2, 17: Y1, 18: Y1, 19: Y0, 20: Y0,
        21: Y0, 22: Y1, 23: O2, 24: O2, 25: Y1, 26: Y1, 27: Y1, 28: Y1, 29: Y0,
    }
    for x, c in row8.items():
        set_px(img, x, 8, c)

    hline(img, 3, 9, 9, Y0)
    hline(img, 22, 28, 9, Y0)
    barrel_top9 = {12: Y0, 13: Y4, 14: Y5, 15: Y5, 16: Y4, 17: Y3, 18: Y2, 19: Y0}
    for x, c in barrel_top9.items():
        set_px(img, x, 9, c)

    # Short square-socket barrel below (y = 10..15) with recessed dark square socket
    face10 = {12: Y0, 13: Y5, 14: Y4, 15: Y4, 16: Y3, 17: Y3, 18: Y2, 19: Y0}
    for x, c in face10.items():
        set_px(img, x, 10, c)

    face11 = {12: Y0, 13: Y4, 14: INK0, 15: INK0, 16: INK0, 17: INK0, 18: Y2, 19: Y0}
    face12 = {12: Y0, 13: Y4, 14: INK0, 15: INK0, 16: INK0, 17: INK1, 18: O3, 19: Y0}
    face13 = {12: Y0, 13: Y3, 14: INK0, 15: INK1, 16: INK1, 17: Y1, 18: Y1, 19: Y0}
    for x, c in face11.items():
        set_px(img, x, 11, c)
    for x, c in face12.items():
        set_px(img, x, 12, c)
    for x, c in face13.items():
        set_px(img, x, 13, c)

    face14 = {12: Y0, 13: Y3, 14: Y4, 15: Y3, 16: Y2, 17: O3, 18: Y1, 19: Y0}
    for x, c in face14.items():
        set_px(img, x, 14, c)

    hline(img, 13, 18, 15, Y0)

    return img


def draw_carriage_fenders():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    K0 = col("kuro", 0)
    K1 = col("kuro", 1)
    K2 = col("kuro", 2)
    K3 = col("kuro", 3)
    K4 = col("kuro", 4)
    K5 = col("kuro", 5)
    K6 = col("kuro", 6)

    O0 = col("orange", 0)
    O1 = col("orange", 1)
    O2 = col("orange", 2)
    O3 = col("orange", 3)
    O4 = col("orange", 4)
    O5 = col("orange", 5)

    Y0 = col("yellow", 0)
    Y1 = col("yellow", 1)
    Y2 = col("yellow", 2)
    Y3 = col("yellow", 3)
    Y4 = col("yellow", 4)
    Y5 = col("yellow", 5)

    SHAD = col("pavement", 0)
    SHAD_DEEP = col("asphalt", 0)

    # Rear curved black fender arch (x = 1..43) with burnished copper-brass edging
    hline(img, 2, 6, 11, SHAD)
    hline(img, 3, 5, 11, SHAD_DEEP)

    y_top_a = {}
    for x in range(1, 44):
        if x <= 3:
            y_top_a[x] = 7
        elif x <= 7:
            y_top_a[x] = 6
        elif x <= 9:
            y_top_a[x] = 5
        elif x <= 11:
            y_top_a[x] = 4
        elif x <= 14:
            y_top_a[x] = 3
        elif x <= 17:
            y_top_a[x] = 2
        elif x <= 25:
            y_top_a[x] = 1
        elif x <= 29:
            y_top_a[x] = 2
        elif x <= 32:
            y_top_a[x] = 3
        elif x <= 35:
            y_top_a[x] = 4
        elif x <= 37:
            y_top_a[x] = 5
        elif x <= 40:
            y_top_a[x] = 6
        else:
            y_top_a[x] = 7

    for x in range(1, 44):
        yt = y_top_a[x]

        if x < 10:
            top1, top2, trim, bot = K4, K3, O4, O0
        elif x < 19:
            top1, top2, trim, bot = K5, K4, O5, O0
        elif x < 26:
            top1, top2, trim, bot = K4, K3, O4, O0
        elif x < 34:
            top1, top2, trim, bot = K3, K2, O3, O0
        else:
            top1, top2, trim, bot = K2, K1, O2, O0

        if x == 1:
            set_px(img, x, 7, O0)
            set_px(img, x, 8, O4)
            set_px(img, x, 9, O0)
        elif x == 2:
            set_px(img, x, 7, O0)
            set_px(img, x, 8, O4)
            set_px(img, x, 9, O3)
            set_px(img, x, 10, O0)
        elif x == 43:
            set_px(img, x, 7, O0)
            set_px(img, x, 8, O2)
            set_px(img, x, 9, O0)
        elif x == 42:
            set_px(img, x, 7, K0)
            set_px(img, x, 8, O3)
            set_px(img, x, 9, O1)
            set_px(img, x, 10, O0)
        else:
            set_px(img, x, yt, K0)
            set_px(img, x, yt + 1, top1)
            set_px(img, x, yt + 2, top2)
            set_px(img, x, yt + 3, trim)
            set_px(img, x, yt + 4, bot)

    set_px(img, 4, 9, O5)
    set_px(img, 40, 9, O4)

    for x in range(8, 17):
        yb_a = y_top_a[x] + 4
        set_px(img, x, yb_a + 1, K0)

    # Front curved black fender arch (x = 6..46) stacked loosely with golden-brass edging
    hline(img, 7, 15, 15, SHAD)
    hline(img, 8, 13, 15, SHAD_DEEP)
    hline(img, 37, 45, 15, SHAD)
    hline(img, 39, 44, 15, SHAD_DEEP)

    for x, ys in [
        (14, (14,)),
        (15, (13, 14)),
        (16, (13, 14)),
        (17, (13,)),
        (35, (13,)),
        (36, (13, 14)),
        (37, (13, 14)),
        (38, (14,)),
    ]:
        for y in ys:
            set_px(img, x, y, K0 if y == 14 else K1)

    y_top_b = {}
    for x in range(6, 47):
        d = abs(x - 26)
        if d <= 3:
            y_top_b[x] = 5
        elif d <= 6:
            y_top_b[x] = 6
        elif d <= 9:
            y_top_b[x] = 7
        elif d <= 11:
            y_top_b[x] = 8
        elif d <= 13:
            y_top_b[x] = 9
        elif d <= 17:
            y_top_b[x] = 10
        else:
            y_top_b[x] = 11

    for x in range(6, 47):
        yt = y_top_b[x]

        if x < 14:
            t1, t2, t3 = K5, K4, K3
            b_trim, b_bot = Y4, Y0
        elif x < 23:
            t1, t2, t3 = K6, K5, K3
            b_trim, b_bot = Y5 if x in (17, 18, 19, 20) else Y4, Y0
        elif x <= 29:
            t1, t2, t3 = K5, K4, K2
            b_trim, b_bot = Y4 if x <= 27 else Y3, Y0
        elif x <= 38:
            t1, t2, t3 = K3, K2, K1
            b_trim, b_bot = Y3 if x <= 33 else Y2, Y0
        else:
            t1, t2, t3 = K3, K2, K1
            b_trim, b_bot = Y2, Y0

        if x == 6:
            set_px(img, x, 11, Y0)
            set_px(img, x, 12, Y4)
            set_px(img, x, 13, Y0)
        elif x == 7:
            set_px(img, x, 11, Y0)
            set_px(img, x, 12, Y5)
            set_px(img, x, 13, Y4)
            set_px(img, x, 14, Y0)
        elif x == 8:
            set_px(img, x, 11, K0)
            set_px(img, x, 12, K4)
            set_px(img, x, 13, Y4)
            set_px(img, x, 14, Y0)
        elif 9 <= x <= 12:
            set_px(img, x, 10, K0)
            set_px(img, x, 11, K5 if x in (10, 11) else K4)
            set_px(img, x, 12, K3)
            set_px(img, x, 13, Y4)
            set_px(img, x, 14, Y0)
        elif 40 <= x <= 43:
            set_px(img, x, 10, K0)
            set_px(img, x, 11, K3 if x in (40, 41) else K2)
            set_px(img, x, 12, K1)
            set_px(img, x, 13, O3 if x >= 42 else Y2)
            set_px(img, x, 14, Y0)
        elif x == 44:
            set_px(img, x, 11, K0)
            set_px(img, x, 12, K2)
            set_px(img, x, 13, Y2)
            set_px(img, x, 14, Y0)
        elif x == 45:
            set_px(img, x, 11, Y0)
            set_px(img, x, 12, Y3)
            set_px(img, x, 13, Y1)
            set_px(img, x, 14, Y0)
        elif x == 46:
            set_px(img, x, 11, Y0)
            set_px(img, x, 12, Y2)
            set_px(img, x, 13, Y0)
        else:
            set_px(img, x, yt, K0)
            set_px(img, x, yt + 1, t1)
            set_px(img, x, yt + 2, t2)
            set_px(img, x, yt + 3, t3)
            set_px(img, x, yt + 4, b_trim)
            set_px(img, x, yt + 5, b_bot)

    set_px(img, 9, 13, Y5)
    set_px(img, 12, 13, Y5)
    set_px(img, 40, 13, Y4)
    set_px(img, 43, 13, Y3)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Missing target output path argument")

    target_folder = sys.argv[1]
    os.makedirs(target_folder, exist_ok=True)

    sprites = [
        ("fa-giants-skate-key", (32, 16), draw_giants_skate_key()),
        ("fa-carriage-fenders", (48, 16), draw_carriage_fenders()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(target_folder, f"{sprite_id}.png")
        img.save(out_path)


if __name__ == "__main__":
    main()