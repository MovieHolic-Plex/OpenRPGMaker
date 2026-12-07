import sys
import os
import math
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_image(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} not in palette at ({x}, {y})")


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def fill_rect(px, w, h, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, col)


def draw_stool():
    """
    fa-knotwood-staff-stool: 16x32 px.
    A broad purple seat mushroom grows from a knotted wand stump,
    with three pale roots curling outward into feet and a blunt wand tip rising behind the cap.
    """
    w, h = 16, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ramps:
    # Shadow: ink[0..1], asphalt[0..1]
    # Blunt wand tip & knotted stump: wood[0..6]
    # Pale curling roots: cream[0..5]
    # Purple mushroom seat cap: navy[0..5] + pink[0..3] / concrete[0..3] for warm-cool purple seat volume
    # Mushroom gills/underside: kinari[0..4]

    # 1. Soft opaque contact shadow at the bottom (y=26..30)
    shadow_dark = c("ink", 0)
    shadow_mid = c("asphalt", 1)
    hline(px, w, h, 3, 12, 27, shadow_mid)
    hline(px, w, h, 1, 14, 28, shadow_mid)
    hline(px, w, h, 4, 11, 28, shadow_dark)
    hline(px, w, h, 2, 13, 29, shadow_mid)
    hline(px, w, h, 5, 10, 29, shadow_dark)
    hline(px, w, h, 5, 10, 30, shadow_mid)

    # 2. Blunt wand tip rising behind the cap (y=1..8, x=7..12, slightly offset/angled)
    w_out = c("wood", 0)
    w_d1 = c("wood", 1)
    w_d2 = c("wood", 2)
    w_m1 = c("wood", 3)
    w_m2 = c("wood", 4)
    w_l1 = c("wood", 5)
    w_l2 = c("wood", 6)

    # Blunt top plane of wand tip (3/4 top-down oval at y=1..3)
    hline(px, w, h, 8, 11, 1, w_out)
    put(px, w, h, 7, 2, w_out)
    put(px, w, h, 8, 2, w_l2)
    put(px, w, h, 9, 2, w_l1)
    put(px, w, h, 10, 2, w_m2)
    put(px, w, h, 11, 2, w_d2)
    put(px, w, h, 12, 2, w_out)

    put(px, w, h, 7, 3, w_out)
    put(px, w, h, 8, 3, w_l1)
    put(px, w, h, 9, 3, w_m2)
    put(px, w, h, 10, 3, w_m1)
    put(px, w, h, 11, 3, w_d1)
    put(px, w, h, 12, 3, w_out)

    # Wand tip shaft descending behind cap (y=4..8)
    for y in range(4, 9):
        dx = -1 if y >= 6 else 0
        put(px, w, h, 7 + dx, y, w_out)
        put(px, w, h, 8 + dx, y, w_l1 if y < 6 else w_m2)
        put(px, w, h, 9 + dx, y, w_m2 if y < 7 else w_m1)
        put(px, w, h, 10 + dx, y, w_m1 if y < 6 else w_d2)
        put(px, w, h, 11 + dx, y, w_d1)
        put(px, w, h, 12 + dx, y, w_out)
    # Little bark notch / carved ring on wand tip
    put(px, w, h, 8, 5, w_d2)
    put(px, w, h, 9, 5, w_d1)
    put(px, w, h, 10, 4, w_l2)  # small rim highlight

    # 3. Knotted wand stump below cap (y=16..26, x=5..10)
    for y in range(16, 26):
        xL = 5 if y < 23 else 4
        xR = 10 if y < 23 else 11
        put(px, w, h, xL, y, w_out)
        put(px, w, h, xR, y, w_out)
        for x in range(xL + 1, xR):
            if x == xL + 1:
                col = w_m2 if y > 18 else w_d2
            elif x == xL + 2:
                col = w_l1 if y > 19 else w_m1
            elif x == xL + 3:
                col = w_m1 if y > 18 else w_d2
            else:
                col = w_d1
            put(px, w, h, x, y, col)

    # Prominent wood knot on front-left of stump (y=19..22, x=6..8)
    put(px, w, h, 6, 19, w_l1)
    put(px, w, h, 7, 19, w_l2)
    put(px, w, h, 8, 19, w_m1)
    put(px, w, h, 6, 20, w_m2)
    put(px, w, h, 7, 20, w_out)  # knot center hollow
    put(px, w, h, 8, 20, w_d2)
    put(px, w, h, 6, 21, w_d2)
    put(px, w, h, 7, 21, w_d1)
    put(px, w, h, 8, 21, w_m1)

    # Cast shadow right under mushroom gills onto stump (y=16..18)
    hline(px, w, h, 6, 9, 17, w_d1)
    put(px, w, h, 8, 18, w_d1)
    put(px, w, h, 9, 18, w_d1)

    # 4. Three pale roots curling outward into feet (left, front-center, right)
    r_out = c("cream", 0)
    r_d1 = c("cream", 1)
    r_m1 = c("cream", 2)
    r_m2 = c("cream", 3)
    r_l1 = c("cream", 4)
    r_l2 = c("cream", 5)

    # Left curling root foot (x=1..6, y=23..28)
    left_root = [
        (5, 23, r_m1), (4, 23, r_out),
        (5, 24, r_l1), (4, 24, r_m2), (3, 24, r_out), (2, 24, r_out),
        (5, 25, r_m1), (4, 25, r_l1), (3, 25, r_l2), (2, 25, r_l1), (1, 25, r_out),
        (1, 26, r_out), (2, 26, r_l2), (3, 26, r_m2), (4, 26, r_d1), (5, 26, r_out),
        (1, 27, r_out), (2, 27, r_m1), (3, 27, r_d1), (4, 27, r_out),
        (2, 28, r_out), (3, 28, r_out),
    ]
    for rx, ry, rc in left_root:
        put(px, w, h, rx, ry, rc)

    # Right curling root foot (x=9..14, y=23..28)
    right_root = [
        (10, 23, r_d1), (11, 23, r_out),
        (10, 24, r_m1), (11, 24, r_m1), (12, 24, r_out), (13, 24, r_out),
        (10, 25, r_d1), (11, 25, r_m2), (12, 25, r_l1), (13, 25, r_m2), (14, 25, r_out),
        (10, 26, r_out), (11, 26, r_d1), (12, 26, r_m1), (13, 26, r_m2), (14, 26, r_out),
        (11, 27, r_out), (12, 27, r_out), (13, 27, r_d1), (14, 27, r_out),
        (12, 28, r_out), (13, 28, r_out),
    ]
    for rx, ry, rc in right_root:
        put(px, w, h, rx, ry, rc)

    # Front-center curling root foot (x=6..10, y=24..30)
    front_root = [
        (7, 24, r_out), (8, 24, r_out),
        (6, 25, r_out), (7, 25, r_l1), (8, 25, r_m2), (9, 25, r_out),
        (6, 26, r_out), (7, 26, r_l2), (8, 26, r_m2), (9, 26, r_d1), (10, 26, r_out),
        (6, 27, r_out), (7, 27, r_l2), (8, 27, r_l1), (9, 27, r_m1), (10, 27, r_out),
        (6, 28, r_out), (7, 28, r_l1), (8, 28, r_m2), (9, 28, r_d1), (10, 28, r_out),
        (7, 29, r_out), (8, 29, r_d1), (9, 29, r_out),
        (8, 30, r_out),
    ]
    for rx, ry, rc in front_root:
        put(px, w, h, rx, ry, rc)

    # 5. Broad purple seat mushroom cap (y=6..17, x=1..14)
    # Using rich purple ramp: ink[0] outline, ink[1], ink[2], navy[2], navy[3], navy[4], navy[5]
    # Plus subtle pinkish-violet seat Cushion highlights (pink[1..3]) and pale gill underside
    p_out = c("ink", 0)
    p_d1 = c("ink", 1)
    p_d2 = c("ink", 2)
    p_m1 = c("navy", 3)
    p_m2 = c("navy", 4)
    p_l1 = c("navy", 5)
    p_pk1 = c("pink", 1)
    p_pk2 = c("pink", 2)
    p_pk3 = c("pink", 3)

    # Underside gill rim visible along front edge (y=15..17)
    g_out = c("kinari", 0)
    g_d1 = c("kinari", 1)
    g_m1 = c("kinari", 2)
    g_l1 = c("kinari", 3)

    hline(px, w, h, 3, 12, 16, g_out)
    hline(px, w, h, 4, 11, 15, g_m1)
    # Striated gill texture on underside
    for gx in range(4, 12):
        put(px, w, h, gx, 16, g_l1 if gx % 2 == 0 else g_d1)
    put(px, w, h, 3, 16, g_out)
    put(px, w, h, 12, 16, g_out)
    hline(px, w, h, 5, 10, 17, g_out)

    # Cap silhouette & 3/4 top-down seat plane (y=6..15)
    # Top plane spans y=6..11 (concave/cushioned broad seat top), front thick mushroom lip spans y=12..15
    cap_spans = {
        6: (4, 11),
        7: (2, 13),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (1, 14),
        14: (2, 13),
        15: (4, 11),
    }

    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            # Outline boundary check
            is_edge = (
                x == x0
                or x == x1
                or y == 6
                or (y - 1 in cap_spans and (x < cap_spans[y - 1][0] or x > cap_spans[y - 1][1]))
                or (y + 1 in cap_spans and (x < cap_spans[y + 1][0] or x > cap_spans[y + 1][1]))
                or (y == 15)
            )
            if is_edge:
                # Top-left rim outline uses slightly softer dark purple so it stays cohesive, bottom/right uses p_out
                if y <= 8 and x <= 9:
                    put(px, w, h, x, y, p_d1)
                else:
                    put(px, w, h, x, y, p_out)
            else:
                # Top plane of seat mushroom (y=7..11): broad cushioned seat with slight central dip
                if y <= 11:
                    # Slight saddle/stool dip around (7..9, 8..10)
                    dist_center = math.hypot((x - 7.8), (y - 9.0) * 1.4)
                    if dist_center < 2.2:
                        # Seat center depression: shaded top-left inside bowl -> lit bottom-right inner wall
                        if x <= 7 and y <= 9:
                            put(px, w, h, x, y, p_m1)
                        else:
                            put(px, w, h, x, y, p_m2)
                    else:
                        # Raised outer seat cushion ring lit from top-left
                        if x + y <= 13:
                            put(px, w, h, x, y, p_l1)
                        elif x + y <= 17:
                            put(px, w, h, x, y, p_m2)
                        else:
                            put(px, w, h, x, y, p_m1)
                else:
                    # Front vertical bulge of mushroom cap (y=12..14)
                    if y == 12:
                        # Rim highlight separating top plane from front face
                        if x <= 6:
                            put(px, w, h, x, y, p_l1)
                        elif x <= 10:
                            put(px, w, h, x, y, p_m2)
                        else:
                            put(px, w, h, x, y, p_d2)
                    elif y == 13:
                        if x <= 5:
                            put(px, w, h, x, y, p_m2)
                        elif x <= 9:
                            put(px, w, h, x, y, p_m1)
                        elif x <= 11:
                            put(px, w, h, x, y, p_d2)
                        else:
                            put(px, w, h, x, y, p_d1)
                    else:  # y == 14
                        if x <= 6:
                            put(px, w, h, x, y, p_d2)
                        else:
                            put(px, w, h, x, y, p_d1)

    # Warm violet/magenta toadstool speckles & seat sheen to make purple pop unmistakably at 1x
    put(px, w, h, 4, 8, p_pk3)
    put(px, w, h, 5, 8, p_pk3)
    put(px, w, h, 3, 9, p_pk3)

    put(px, w, h, 11, 8, p_pk2)
    put(px, w, h, 12, 9, p_pk1)

    put(px, w, h, 4, 12, p_pk3)
    put(px, w, h, 9, 12, p_pk2)
    put(px, w, h, 10, 12, p_pk2)
    put(px, w, h, 6, 13, p_pk1)
    put(px, w, h, 11, 13, p_pk1)

    return img


def draw_conch():
    """
    fa-spellbound-conch: 32x16 px.
    A large violet conch rests on its ridged side, with a flared pink mouth
    shaped like an ear and a gold band around its tapering tip.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Orientation: 32x16 horizontal conch resting on its side in 3/4 top-down view.
    # Left/front-left (x=2..14): large flared pink ear-shaped aperture/mouth facing viewer-left & slightly up.
    # Middle (x=11..23): plump ridged violet spiral body whorls with top plane (y=2..6) and front ridged face (y=7..13).
    # Right (x=23..30): tapering spire tip wrapped with a gleaming gold band (x=24..26).

    # 1. Soft contact shadow on ground (y=13..15, x=3..29)
    sh_d = c("ink", 0)
    sh_m = c("asphalt", 1)
    hline(px, w, h, 4, 27, 13, sh_m)
    hline(px, w, h, 3, 28, 14, sh_m)
    hline(px, w, h, 6, 23, 14, sh_d)
    hline(px, w, h, 5, 22, 15, sh_m)

    # Ramps:
    # Violet shell: ink[0..2], concrete[0..2], navy[2..5]
    v_out = c("ink", 0)
    v_d1 = c("ink", 1)
    v_d2 = c("ink", 2)
    v_m1 = c("navy", 2)
    v_m2 = c("navy", 3)
    v_l1 = c("navy", 4)
    v_l2 = c("navy", 5)

    # Flared pink ear-shaped mouth: pink[0..5]
    pk_out = c("pink", 0)
    pk_d1 = c("pink", 1)
    pk_m1 = c("pink", 2)
    pk_m2 = c("pink", 3)
    pk_l1 = c("pink", 4)
    pk_l2 = c("pink", 5)

    # Gold band: yellow[0..5]
    au_out = c("yellow", 0)
    au_d1 = c("yellow", 1)
    au_m1 = c("yellow", 2)
    au_m2 = c("yellow", 3)
    au_l1 = c("yellow", 4)
    au_l2 = c("yellow", 5)

    # 2. Main violet shell body & tapering spire (x=10..30)
    # Define vertical top & bottom bounds per x column to sculpt ridged whorls tapering right
    shell_cols = {
        10: (3, 12),
        11: (2, 13),
        12: (2, 13),
        13: (1, 13),  # ridge crest 1
        14: (2, 13),
        15: (2, 13),
        16: (1, 13),  # ridge crest 2
        17: (2, 13),
        18: (3, 12),
        19: (2, 12),  # ridge crest 3
        20: (3, 12),
        21: (4, 11),
        22: (3, 11),  # ridge crest 4
        23: (4, 11),
        24: (5, 10),  # gold band start
        25: (5, 10),  # gold band mid
        26: (5, 10),  # gold band end
        27: (6, 10),  # tapering violet tip
        28: (6, 9),
        29: (7, 9),
        30: (7, 8),
    }

    for x, (y0, y1) in shell_cols.items():
        # Determine if this x is a spiral whorl groove or ridge
        is_groove = x in (15, 18, 21, 23)
        is_ridge_peak = x in (13, 16, 19, 22)
        for y in range(y0, y1 + 1):
            is_top_edge = (y == y0)
            is_bot_edge = (y == y1)
            is_right_tip = (x == 30)

            # Gold band columns x=24..26
            if 24 <= x <= 26:
                if is_top_edge or is_bot_edge:
                    put(px, w, h, x, y, au_out)
                elif x == 24 and y in (6, 9):
                    # Band left bevel
                    put(px, w, h, x, y, au_m1)
                else:
                    # Lit top plane (y=6..7) and shaded lower side (y=8..9)
                    if y == 6:
                        put(px, w, h, x, y, au_l2 if x == 25 else au_l1)
                    elif y == 7:
                        put(px, w, h, x, y, au_l1 if x == 24 else au_m2)
                    elif y == 8:
                        put(px, w, h, x, y, au_m2 if x == 24 else au_m1)
                    else:
                        put(px, w, h, x, y, au_d1)
                continue

            # Violet shell outline
            if is_top_edge:
                put(px, w, h, x, y, v_d1 if x < 22 else v_out)
            elif is_bot_edge or is_right_tip:
                put(px, w, h, x, y, v_out)
            else:
                # 3/4 top-down lighting: top plane is upper ~40% of height, front ridged curve is lower ~60%
                rel = (y - y0) / max(1, (y1 - y0))
                if is_groove:
                    # Deep spiral suture between whorls
                    if rel < 0.35:
                        put(px, w, h, x, y, v_m1)
                    elif rel < 0.7:
                        put(px, w, h, x, y, v_d2)
                    else:
                        put(px, w, h, x, y, v_d1)
                elif is_ridge_peak:
                    # Raised spiral nodules / ridges catching top-left light
                    if rel < 0.28:
                        put(px, w, h, x, y, v_l2)
                    elif rel < 0.52:
                        put(px, w, h, x, y, v_l1)
                    elif rel < 0.76:
                        put(px, w, h, x, y, v_m2)
                    else:
                        put(px, w, h, x, y, v_d2)
                else:
                    # Smooth violet shell body
                    if rel < 0.32:
                        put(px, w, h, x, y, v_l1)
                    elif rel < 0.58:
                        put(px, w, h, x, y, v_m2)
                    elif rel < 0.80:
                        put(px, w, h, x, y, v_m1)
                    else:
                        put(px, w, h, x, y, v_d1)

    # Add horizontal longitudinal ridge highlights & dark flutes along the main body whorl (x=11..20)
    for rx in (12, 13, 14, 16, 17, 19):
        put(px, w, h, rx, 4, v_l2)
        put(px, w, h, rx, 7, v_l1)
        put(px, w, h, rx, 8, v_d2)
        if rx < 18:
            put(px, w, h, rx, 10, v_m2)
            put(px, w, h, rx, 11, v_d1)

    # Gold band extra gleaming specular dot & crisp metallic ring borders
    put(px, w, h, 24, 5, au_d1)
    put(px, w, h, 25, 5, au_m2)
    put(px, w, h, 25, 6, au_l2)
    put(px, w, h, 26, 8, au_d1)

    # 3. Flared pink mouth shaped like an ear (x=1..12, y=1..14)
    # An ear-shaped flare: broad rounded upper pinna lobe (x=2..11, y=1..8),
    # curved inner acoustic canal/antihelix fold (x=5..10, y=4..10),
    # and a rounded lower earlobe / siphonal notch at bottom-left (x=3..9, y=10..14).
    ear_cols = {
        1: (4, 8),
        2: (2, 10),
        3: (1, 12),
        4: (1, 13),
        5: (1, 14),
        6: (1, 14),
        7: (2, 14),
        8: (2, 13),
        9: (3, 13),
        10: (3, 12),
        11: (4, 12),
        12: (5, 11),
    }
    # Slight ear-notch indentation on outer left rim at y=9, x=2 to accentuate helix + earlobe silhouette
    ear_cols_custom = {}
    for x, (y0, y1) in ear_cols.items():
        ys = set(range(y0, y1 + 1))
        if x == 2:
            ys.discard(9)  # pinch between upper helix and lower lobe
        if x == 1:
            ys = {4, 5, 6, 7}
        ear_cols_custom[x] = ys

    for x, ys in ear_cols_custom.items():
        for y in ys:
            # Check 4-neighbor boundary within ear shape
            is_border = (
                (y - 1 not in ys)
                or (y + 1 not in ys)
                or (x - 1 not in ear_cols_custom or y not in ear_cols_custom[x - 1])
                or (x + 1 not in ear_cols_custom or y not in ear_cols_custom[x + 1])
            )
            if is_border:
                # Top-left outer helix rim gets dark-mid pink outline; right lip overlapping violet body gets crisp dark pink outline
                if x <= 6 and y <= 4:
                    put(px, w, h, x, y, pk_d1)
                else:
                    put(px, w, h, x, y, pk_out)
            else:
                # Base fleshy nacre pink gradient
                if x <= 4 or y <= 3:
                    put(px, w, h, x, y, pk_l2)
                elif y <= 7:
                    put(px, w, h, x, y, pk_l1)
                elif y <= 11:
                    put(px, w, h, x, y, pk_m2)
                else:
                    put(px, w, h, x, y, pk_m1)

    # Sculpt inner ear anatomy inside the flared pink aperture:
    # Rolled outer helix highlight along top & left curve
    helix_hi = [(3, 2), (4, 2), (5, 2), (6, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 7)]
    for hx, hy in helix_hi:
        put(px, w, h, hx, hy, pk_l2)

    # Inner antihelix ridge (curved C-shape inside ear)
    antihelix = [(5, 4), (6, 4), (7, 4), (4, 5), (4, 6), (4, 7), (5, 8), (5, 10), (6, 11)]
    for ax, ay in antihelix:
        put(px, w, h, ax, ay, pk_l1)

    # Groove between outer helix and inner antihelix
    scapha = [(3, 3), (4, 3), (5, 3), (3, 4), (3, 5), (3, 6), (4, 8), (4, 9)]
    for sx, sy in scapha:
        put(px, w, h, sx, sy, pk_m2)

    # Deep acoustic canal / conch cavity tucked on the inner right side of the ear mouth (x=6..10, y=5..10)
    cavity_mid = [(6, 5), (7, 5), (8, 5), (6, 6), (6, 9), (7, 10), (8, 10)]
    for cx, cy in cavity_mid:
        put(px, w, h, cx, cy, pk_m1)

    cavity_dark = [(7, 6), (8, 6), (9, 6), (6, 7), (7, 7), (7, 8), (7, 9), (8, 9), (9, 9)]
    for cx, cy in cavity_dark:
        put(px, w, h, cx, cy, pk_d1)

    cavity_deep = [(8, 7), (9, 7), (10, 7), (8, 8), (9, 8), (10, 8)]
    for cx, cy in cavity_deep:
        put(px, w, h, cx, cy, pk_out)

    # Plump lower earlobe highlight at bottom-left (x=4..6, y=11..12)
    put(px, w, h, 4, 11, pk_l1)
    put(px, w, h, 5, 11, pk_l2)
    put(px, w, h, 5, 12, pk_l1)
    put(px, w, h, 6, 12, pk_m2)

    # Violet shell outer lip wrapping over top-right of the flared pink mouth (x=8..12, y=2..5)
    put(px, w, h, 8, 2, v_d1)
    put(px, w, h, 9, 2, v_d1)
    put(px, w, h, 10, 2, v_d1)
    put(px, w, h, 9, 3, v_l1)
    put(px, w, h, 10, 3, v_l2)
    put(px, w, h, 11, 3, v_l1)
    put(px, w, h, 10, 4, v_m2)
    put(px, w, h, 11, 4, v_l1)
    put(px, w, h, 11, 5, v_m1)

    return img


def draw_quilt():
    """
    fa-pocket-night-quilt: 32x16 px.
    A thick indigo quilt lies half unrolled on the ground, with one large ivory moon
    on its flat face and concentric blue folds visible at the rolled end.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Layout in strict 3/4 top-down view (32x16):
    # Left & center (x=1..22): thick unrolled flat portion lying on ground.
    #   - Top plane (y=3..10, 8px tall ~45% of object): deep indigo quilted fabric with subtle stitch grid
    #     and ONE large unmistakable ivory crescent moon (x=6..15, y=4..9).
    #   - Thick front quilted edge/face (y=11..13, 3px tall): puffed vertical quilt thickness showing stuffed batting ribs.
    # Right side (x=20..30, y=1..13): bulky cylindrical rolled end resting at the right side,
    #   with top/back cylindrical surface (x=20..27) and a prominent front-facing circular/oval cross-section
    #   (x=22..30, y=3..13) clearly displaying concentric blue spiral folds!

    # Ramps:
    # Shadow: ink[0], asphalt[1]
    # Indigo quilt body: navy[0..5]
    # Concentric blue folds at rolled end: blue[0..5] + glass[5] accent if needed (sticking cleanly to blue[0..5] & navy[0..5])
    # Ivory moon: cream[1..6]

    sh_d = c("ink", 0)
    sh_m = c("asphalt", 1)

    n_out = c("navy", 0)
    n_d1 = c("navy", 1)
    n_m1 = c("navy", 2)
    n_m2 = c("navy", 3)
    n_l1 = c("navy", 4)
    n_l2 = c("navy", 5)

    b_out = c("blue", 0)
    b_d1 = c("blue", 1)
    b_m1 = c("blue", 2)
    b_m2 = c("blue", 3)
    b_l1 = c("blue", 4)
    b_l2 = c("blue", 5)

    iv_out = c("cream", 1)
    iv_d1 = c("cream", 2)
    iv_m1 = c("cream", 3)
    iv_l1 = c("cream", 4)
    iv_l2 = c("cream", 5)
    iv_hi = c("cream", 6)

    # 1. Soft ground contact shadow under flat quilt & rolled cylinder (y=13..15)
    hline(px, w, h, 2, 29, 14, sh_d)
    hline(px, w, h, 1, 30, 14, sh_m)
    hline(px, w, h, 3, 28, 14, sh_d)
    hline(px, w, h, 3, 29, 15, sh_m)
    hline(px, w, h, 21, 28, 15, sh_d)

    # 2. Flat unrolled thick indigo quilt (x=1..22, y=3..13)
    # Slight 3/4 perspective taper or gentle organic fabric edge: back edge y=3 (x=3..21), front edge y=11 (x=1..21), bottom edge y=13 (x=1..21)
    for y in range(3, 14):
        if y == 3:
            x0, x1 = 3, 21
        elif y == 4:
            x0, x1 = 2, 21
        elif y <= 6:
            x0, x1 = 2, 21
        else:
            x0, x1 = 1, 21

        for x in range(x0, x1 + 1):
            # Outlines
            if y == 3:
                put(px, w, h, x, y, n_d1 if x < 16 else n_out)
            elif y == 13 or x == x0:
                put(px, w, h, x, y, n_out)
            elif y <= 10:
                # Top flat face of indigo quilt (y=4..10)
                # Subtle top-left to bottom-right indigo lighting + quilted puff squares
                if x <= 4 and y <= 6:
                    base = n_m2
                elif x >= 18:
                    # Shadow cast onto flat sheet right next to the tall rolled cylinder
                    base = n_d1 if x >= 19 else n_m1
                else:
                    base = n_m1 if (x + y) > 20 else n_m2

                # Subtle quilted diamond/grid dimples so it reads as a plush stitched quilt
                if (x in (5, 11, 17)) and (y in (5, 8)):
                    base = n_d1
                elif (x in (4, 16)) and (y == 4):
                    base = n_l1
                put(px, w, h, x, y, base)
            elif y == 11:
                # Front top rim / piping separating flat top plane from thick front vertical edge
                if x % 4 == 0:
                    # Quilted stitch pinch
                    put(px, w, h, x, y, n_m1)
                elif x < 15:
                    put(px, w, h, x, y, n_l1)
                else:
                    put(px, w, h, x, y, n_m2)
            elif y == 12:
                # Thick padded front face of the quilt (shows plush volume!)
                if x % 4 == 0:
                    # Vertical quilt seam tuck
                    put(px, w, h, x, y, n_d1)
                elif x % 4 == 1:
                    put(px, w, h, x, y, n_m2)
                elif x < 16:
                    put(px, w, h, x, y, n_m1)
                else:
                    put(px, w, h, x, y, n_d1)

    # Extra bright indigo highlight along top-left corner piping of flat quilt
    hline(px, w, h, 3, 9, 4, n_l1)
    put(px, w, h, 2, 5, n_l1)
    put(px, w, h, 2, 6, n_l1)

    # 3. One large ivory crescent moon on the flat face (centered around x=10..11, y=7, spanning x=6..15, y=4..10)
    # Foreshortened slightly vertically for 3/4 top-down plane (width ~9px, height ~6px)
    # Crescent opens toward top-right, thick golden-ivory body on left & bottom
    moon_pixels = [
        # Row y=4 (upper horn & top curve)
        (9, 4, iv_l2), (10, 4, iv_hi), (11, 4, iv_l1),
        # Row y=5
        (7, 5, iv_l2), (8, 5, iv_hi), (9, 5, iv_hi), (10, 5, iv_l1),
        # Row y=6
        (6, 6, iv_l1), (7, 6, iv_hi), (8, 6, iv_hi), (9, 6, iv_l2),
        # Row y=7
        (6, 7, iv_l1), (7, 7, iv_hi), (8, 7, iv_l2), (9, 7, iv_l1),
        # Row y=8
        (7, 8, iv_m1), (8, 8, iv_l2), (9, 8, iv_l2), (10, 8, iv_l1), (11, 8, iv_m1), (14, 8, iv_l1),
        # Row y=9 (lower thick belly curving to right horn)
        (8, 9, iv_d1), (9, 9, iv_m1), (10, 9, iv_l1), (11, 9, iv_l2), (12, 9, iv_l1), (13, 9, iv_m1), (14, 9, iv_d1),
    ]
    # Add crisp warm-dark embroidery border/piping around moon where needed so it pops cleanly against indigo
    for mx, my, _ in moon_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = mx + dx, my + dy
            if 2 <= nx <= 19 and 4 <= ny <= 10:
                # Subtle dark indigo stitch seat around appliqué moon
                if ny >= my and dx >= 0:
                    put(px, w, h, nx, ny, n_d1)
    for mx, my, mcol in moon_pixels:
        put(px, w, h, mx, my, mcol)

    # 4. Rolled end on the right (x=19..30, y=1..14)
    # In 3/4 top-down view, a roll lying front-to-back along the right edge has:
    # - A curved cylindrical top/left barrel body spanning back-to-front (x=19..27, y=1..9)
    # - A large front-facing round cross-section face (center ~(25, 8.5), x=21..30, y=4..14) showing concentric blue spiral folds!
    # Wait: let's position the roll cleanly so BOTH the cylindrical top barrel AND the concentric spiral end-face read unmistakably!
    # If the quilt unrolls left-to-right, the roll axis runs front-to-back (slightly angled in 3/4 view):
    #   Back end of roll cylinder sits at top-right (x=19..27, y=1..5)
    #   Barrel sides connect down-right to the front circular end-cap (x=21..30, y=4..13), facing front-viewer!

    # First draw the upper-back barrel of the roll (x=19..28, y=1..8)
    barrel_rows = {
        1: (20, 25),
        2: (19, 27),
        3: (19, 28),
        4: (19, 29),
        5: (19, 29),
        6: (20, 29),
        7: (20, 29),
        8: (20, 29),
    }
    for y, (bx0, bx1) in barrel_rows.items():
        for x in range(bx0, bx1 + 1):
            if y == 1 or x == bx0 or x == bx1 or (y == 2 and x in (19, 27)) or (y == 3 and x == 28):
                put(px, w, h, x, y, n_out)
            else:
                # Cylindrical top shading across barrel (lit on top-left y=2..4, x=20..25)
                if y == 2:
                    put(px, w, h, x, y, n_l2 if x <= 24 else n_l1)
                elif y == 3:
                    put(px, w, h, x, y, n_l2 if x <= 23 else n_l1)
                elif y == 4:
                    put(px, w, h, x, y, n_l1 if x <= 23 else n_m2)
                else:
                    put(px, w, h, x, y, n_m2 if x <= 22 else n_m1)

    # Seam crease where flat sheet tucks under the left base of the roll (x=19..21, y=5..13)
    for y in range(4, 14):
        put(px, w, h, 19, y, n_d1 if y < 13 else n_out)
        put(px, w, h, 20, y, n_out if y >= 6 else n_d1)

    # Now draw the prominent front circular/oval cross-section of the rolled end (x=20..30, y=4..13)
    # Showing unmistakable concentric blue spiral folds!
    # End-face bounding ellipse: width 11px (x=20..30), height 10px (y=4..13), center=(25.0, 8.5)
    end_spans = {
        4: (23, 27),
        5: (21, 29),
        6: (21, 30),
        7: (20, 30),
        8: (20, 30),
        9: (20, 30),
        10: (20, 30),
        11: (21, 30),
        12: (21, 29),
        13: (23, 27),
    }

    # First fill the circular end-face outline and base blue lining
    for y, (ex0, ex1) in end_spans.items():
        for x in range(ex0, ex1 + 1):
            is_edge = (
                x == ex0
                or x == ex1
                or y in (4, 13)
                or (y - 1 in end_spans and (x < end_spans[y - 1][0] or x > end_spans[y - 1][1]))
                or (y + 1 in end_spans and (x < end_spans[y + 1][0] or x > end_spans[y + 1][1]))
            )
            if is_edge:
                # Top-left bevel between barrel and front cross-section gets lit/mid rim; outer bottom/right gets dark outline
                if y <= 6 and x <= 27:
                    put(px, w, h, x, y, b_m1)
                else:
                    put(px, w, h, x, y, b_out)
            else:
                put(px, w, h, x, y, b_m2)

    # Hand-pixel crisp concentric spiral / nested blue rings inside x=21..29, y=5..12
    # Outer light blue ring (lining fold 1): radius ~3.5
    outer_ring_hi = [
        (23, 5), (24, 5), (25, 5), (26, 5), (27, 5),
        (22, 6), (28, 6),
        (21, 7), (21, 8), (21, 9), (21, 10),
        (22, 11),
    ]
    outer_ring_mid = [
        (29, 7), (29, 8), (29, 9), (29, 10),
        (28, 11),
        (23, 12), (24, 12), (25, 12), (26, 12), (27, 12),
    ]
    for rx, ry in outer_ring_hi:
        put(px, w, h, rx, ry, b_l2)
    for rx, ry in outer_ring_mid:
        put(px, w, h, rx, ry, b_l1)

    # Dark spiral crease groove 1 (just inside outer ring)
    groove_1 = [
        (23, 6), (24, 6), (25, 6), (26, 6), (27, 6),
        (22, 7), (22, 8), (22, 9), (22, 10),
        (28, 7), (28, 8), (28, 9), (28, 10),
        (23, 11), (24, 11), (25, 11), (26, 11), (27, 11),
    ]
    for gx, gy in groove_1:
        put(px, w, h, gx, gy, b_d1)

    # Second concentric blue fold ring (inner ring: x=23..27, y=7..10)
    inner_ring_hi = [
        (24, 7), (25, 7), (26, 7),
        (23, 8), (23, 9),
    ]
    inner_ring_mid = [
        (27, 8), (27, 9),
        (24, 10), (25, 10), (26, 10),
    ]
    for rx, ry in inner_ring_hi:
        put(px, w, h, rx, ry, b_l2)
    for rx, ry in inner_ring_mid:
        put(px, w, h, rx, ry, b_m2)

    # Innermost dark spiral core + bright center tuck so the spiral coil is 100% unmistakable at 1x!
    # Connect groove_1 into inner core at (23, 10) ->spiral continuity!
    put(px, w, h, 23, 7, b_l1)
    put(px, w, h, 27, 7, b_m2)
    put(px, w, h, 23, 10, b_d1)  # spiral tuck connection
    put(px, w, h, 27, 10, b_d1)

    # Core center (x=24..26, y=8..9)
    put(px, w, h, 24, 8, b_d1)
    put(px, w, h, 25, 8, b_out)
    put(px, w, h, 26, 8, b_d1)
    put(px, w, h, 24, 9, b_l1)
    put(px, w, h, 25, 9, b_l2)  # innermost rolled tip highlight
    put(px, w, h, 26, 9, b_out)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-knotwood-staff-stool": (draw_stool(), (16, 32)),
        "fa-spellbound-conch": (draw_conch(), (32, 16)),
        "fa-pocket-night-quilt": (draw_quilt(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()