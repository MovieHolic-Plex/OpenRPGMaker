import os
import sys
from PIL import Image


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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def draw_bead(px, bx, by, ramp):
    # 4x4 rounded 12-pixel sphere bead at top-left (bx, by)
    put(px, bx + 1, by + 0, ramp[1])
    put(px, bx + 2, by + 0, ramp[0])

    put(px, bx + 0, by + 1, ramp[1])
    put(px, bx + 1, by + 1, ramp[5])
    put(px, bx + 2, by + 1, ramp[4])
    put(px, bx + 3, by + 1, ramp[0])

    put(px, bx + 0, by + 2, ramp[0])
    put(px, bx + 1, by + 2, ramp[3])
    put(px, bx + 2, by + 2, ramp[2])
    put(px, bx + 3, by + 2, ramp[0])

    put(px, bx + 1, by + 3, ramp[0])
    put(px, bx + 2, by + 3, ramp[0])


def draw_rattle_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    tile = PAL["tile"]
    asphalt = PAL["asphalt"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    red = PAL["red"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]

    # 1. Draped 3/4 rectangular temple cloth spans per row (y -> (x0, x1))
    cloth_rows = {
        2: (4, 22),
        3: (2, 24),
        4: (2, 24),
        5: (2, 24),
        6: (2, 25),
        7: (2, 25),
        8: (2, 25),
        9: (2, 25),
        10: (1, 25),
        11: (1, 25),
        12: (1, 25),
        13: (1, 26),
        14: (1, 26),
        15: (1, 26),
        16: (1, 26),
        17: (1, 26),
        18: (1, 26),
        19: (1, 26),
        20: (1, 26),
        21: (1, 26),
        22: (1, 26),
        23: (1, 26),
        24: (1, 26),
        25: (1, 26),
        26: (2, 26),
        27: (2, 25),
        28: (4, 24),
    }

    cloth_interior = set()

    # Contact shadow under cloth bottom/right edges and under protruding handle tip
    for x in range(5, 25):
        put(px, x, 29, asphalt[0])
    for y in range(14, 28):
        put(px, 27, y, asphalt[0])
    put(px, 26, 28, asphalt[0])
    put(px, 25, 28, asphalt[0])
    for x in range(27, 30):
        put(px, x, 19, asphalt[0])

    # Fill cloth with 3/4 directional light, soft diagonal folds, and 2px front hem
    for y, (x0, x1) in cloth_rows.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 2) or (y == 3 and (x < 4 or x > 22))
            is_bottom = (y == 28) or (y == 27 and (x < 4 or x > 24))
            is_left = (x == x0)
            is_right = (x == x1)

            if is_bottom or is_right:
                put(px, x, y, tile[0])
            elif is_top or is_left:
                put(px, x, y, tile[1] if (x + y < 22) else tile[0])
            else:
                cloth_interior.add((x, y))
                # Front cloth thickness row just above bottom outline
                if y == 27:
                    put(px, x, y, tile[1] if x > 14 else tile[2])
                    continue

                # Base top-left to bottom-right gradient
                diag = x + y
                if diag < 14:
                    col = tile[4]
                elif diag < 28:
                    col = tile[3]
                else:
                    col = tile[2]

                # Gentle cloth drape folds
                fold_val = (x - y)
                if fold_val in (-14, -13) and y > 16:
                    col = tile[4] if diag < 26 else tile[3]
                elif fold_val == -12 and y > 16:
                    col = tile[2]
                elif fold_val in (8, 9) and y < 14:
                    col = tile[5] if diag < 18 else tile[4]
                elif fold_val == 10 and y < 14:
                    col = tile[2]

                # Top-left highlight Sheen
                if x <= 6 and y <= 8 and (x + y) < 12:
                    col = tile[5]

                put(px, x, y, col)

    # Subtle woven temple-cloth dashed gold-thread border stitch 2px inside cloth
    stitch_pts = [
        (3, 8), (3, 10), (3, 13), (3, 15), (3, 18), (3, 20), (3, 23),
        (5, 25), (7, 25), (10, 26), (12, 26), (15, 26), (17, 26), (23, 25),
        (24, 7), (24, 9), (24, 11), (24, 21), (24, 23),
        (13, 4), (15, 4), (18, 4), (20, 4),
    ]
    for sx, sy in stitch_pts:
        if (sx, sy) in cloth_interior:
            put(px, sx, sy, straw[3] if (sx + sy) < 24 else straw[2])

    # 2. Cast shadows onto the cloth interior (under drum, handle, strings, beads)
    def shadow_cloth(sx, sy, dark=True):
        if (sx, sy) in cloth_interior:
            put(px, sx, sy, tile[0] if dark else tile[1])

    # Drum cast shadow shifted down-right onto cloth
    for sy in range(19, 26):
        for sx in range(6, 24):
            dx = (sx - 14.5) / 8.5
            dy = (sy - 21.0) / 4.2
            if dx * dx + dy * dy <= 1.0:
                shadow_cloth(sx, sy, dark=(dx * dx + dy * dy < 0.72))

    # Handle cast shadow on cloth
    for sx in range(22, 26):
        shadow_cloth(sx, 19, dark=True)
        shadow_cloth(sx, 20, dark=False)

    # Bead 1 & String 1 cast shadow on cloth
    for sx, sy in [(7, 7), (8, 6), (8, 7), (9, 7), (10, 8)]:
        shadow_cloth(sx, sy, dark=(sx <= 8))

    # Bead 2 & String 2 cast shadow on cloth
    for sx, sy in [(15, 24), (16, 24), (17, 25), (18, 25), (20, 27), (21, 27), (22, 26)]:
        shadow_cloth(sx, sy, dark=True)

    # 3. Top-left short string & pellet Bead 1 (resting on upper-left cloth)
    put(px, 11, 8, straw[3])
    put(px, 10, 7, cream[4])
    put(px, 10, 6, cream[2])
    put(px, 9, 6, cream[5])
    put(px, 9, 5, cream[3])
    draw_bead(px, 5, 3, floorwood)

    # 4. Drum body: swelling ochre poppy-capsule shell (y = 13..23, centered at cx = 13)
    body_spans = {
        13: (4, 22),
        14: (4, 22),
        15: (4, 22),
        16: (4, 22),
        17: (4, 22),
        18: (4, 22),
        19: (4, 22),
        20: (5, 21),
        21: (6, 20),
        22: (8, 18),
        23: (10, 16),
    }

    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            is_bottom = (y == 23) or (y == 22 and (x <= 9 or x >= 17)) or (y == 21 and (x <= 7 or x >= 19))
            is_left = (x == x0)
            is_right = (x == x1)

            if is_bottom or is_right:
                put(px, x, y, orange[0])
            elif is_left:
                put(px, x, y, orange[1] if y < 19 else orange[0])
            else:
                # 3D capsule shading (light from top-left) + subtle poppy-capsule vertical ribs
                if x <= 7:
                    idx = 5 if (y <= 18 and x in (6, 7)) else 4
                elif x <= 11:
                    idx = 4 if y <= 19 else 3
                elif x <= 15:
                    idx = 3 if y <= 20 else 2
                elif x <= 18:
                    idx = 2
                else:
                    idx = 1

                # Subtle vertical capsule rib grooves at x = 9, 13, 17
                if x in (9, 13, 17) and 17 <= y <= 21:
                    idx = max(1, idx - 1)
                # Bottom curvature shadow
                if y == 22 or (y == 21 and x >= 14):
                    idx = max(1, idx - 1)

                put(px, x, y, orange[idx])

    # 5. Scalloped bronze hoop crown / rim holding the drumhead (y = 8..17)
    hoop_spans = {
        8: (9, 17),
        9: (7, 19),
        10: (6, 20),
        11: (5, 21),
        12: (5, 21),
        13: (5, 21),
        14: (6, 20),
        15: (7, 19),
        16: (8, 18),
    }

    for y, (x0, x1) in hoop_spans.items():
        for x in range(x0, x1 + 1):
            if y == 8:
                put(px, x, y, straw[1] if x <= 12 else straw[0])
            elif x == x0:
                put(px, x, y, straw[1] if y <= 12 else straw[2])
            elif x == x1:
                put(px, x, y, straw[0] if y <= 13 else straw[1])
            else:
                if x <= 10:
                    put(px, x, y, straw[4])
                elif x <= 15:
                    put(px, x, y, straw[3])
                else:
                    put(px, x, y, straw[2])

    # Scalloped bronze wave & tacks along the front rim (y = 16..17)
    for x in range(8, 19):
        if x in (8, 11, 14, 17):
            # Scallop lobe dipping 1px onto the front ochre shell with bright bronze tack
            tack_hi = straw[5] if x <= 11 else (straw[4] if x == 14 else straw[3])
            tack_lo = straw[3] if x <= 11 else (straw[2] if x == 14 else straw[1])
            put(px, x, 16, tack_hi)
            put(px, x, 17, tack_lo)
            put(px, x, 18, orange[1] if x <= 14 else orange[0])
        else:
            rim_col = straw[4] if x < 11 else (straw[3] if x < 15 else straw[2])
            put(px, x, 16, rim_col)

    # 6. Stretched cream hide top drumhead (clean 4-6-7-7-7-6-4 half-width ellipse, cx = 13, y = 9..15)
    hide_spans = {
        9: (9, 17),
        10: (7, 19),
        11: (6, 20),
        12: (6, 20),
        13: (6, 20),
        14: (7, 19),
        15: (9, 17),
    }

    for y, (x0, x1) in hide_spans.items():
        for x in range(x0, x1 + 1):
            d = (x - 7) + (y - 9) * 1.4
            if d < 4.5:
                col = cream[6]
            elif d < 8.5:
                col = cream[5]
            elif d < 13.0:
                col = cream[4]
            elif d < 16.5:
                col = cream[3]
            else:
                col = cream[2]
            put(px, x, y, col)

    # 7. Painted red poppy flower on the cream hide face (centered at (13, 12))
    poppy_pixels = [
        # Top petals
        (11, 10, red[5]), (12, 10, red[4]), (13, 10, red[3]), (14, 10, red[4]), (15, 10, red[3]),
        # Upper-mid petals
        (10, 11, red[5]), (11, 11, red[4]), (12, 11, red[4]), (13, 11, red[2]),
        (14, 11, red[3]), (15, 11, red[3]), (16, 11, red[2]),
        # Center row with dark poppy seed-pod heart
        (10, 12, red[4]), (11, 12, red[3]), (12, 12, red[1]), (13, 12, ink[0]),
        (14, 12, red[1]), (15, 12, red[3]), (16, 12, red[2]),
        # Lower-mid petals + tiny green leaf
        (9, 13, foliage[4]), (10, 13, foliage[3]),
        (11, 13, red[3]), (12, 13, red[3]), (13, 13, red[2]), (14, 13, red[2]), (15, 13, red[1]),
        # Bottom petal edge + tiny green stem stroke
        (10, 14, foliage[2]),
        (12, 14, red[2]), (13, 14, red[2]), (14, 14, red[1]),
    ]
    for fx, fy, fcol in poppy_pixels:
        put(px, fx, fy, fcol)

    # 8. Scalloped bronze ferrule mount + wooden stick handle pointing out to the right
    # Scalloped bronze collar at x = 21..23, y = 13..18
    put(px, 21, 14, straw[4])
    put(px, 21, 15, straw[5])
    put(px, 21, 16, straw[3])
    put(px, 21, 17, straw[1])

    put(px, 22, 13, straw[1])
    put(px, 22, 14, straw[5])
    put(px, 22, 15, straw[4])
    put(px, 22, 16, straw[3])
    put(px, 22, 17, straw[1])
    put(px, 22, 18, straw[0])

    put(px, 23, 14, straw[1])
    put(px, 23, 15, straw[4])
    put(px, 23, 16, straw[2])
    put(px, 23, 17, straw[1])
    put(px, 23, 18, straw[0])

    # Turned cylindrical wooden stick shaft at x = 24..29, y = 14..18
    for x in range(24, 30):
        put(px, x, 14, wood[1] if x <= 27 else wood[0])
        if x == 27:
            # Subtle turned groove ring before the pommel
            put(px, x, 15, wood[5])
            put(px, x, 16, wood[3])
            put(px, x, 17, wood[1])
        elif x in (28, 29):
            # Slightly flared pommel highlight
            put(px, x, 15, wood[6])
            put(px, x, 16, wood[5] if x == 28 else wood[4])
            put(px, x, 17, wood[2])
        else:
            put(px, x, 15, wood[6])
            put(px, x, 16, wood[4])
            put(px, x, 17, wood[2])
        put(px, x, 18, wood[0])

    # Rounded wooden handle end cap at x = 30
    put(px, 30, 15, wood[1])
    put(px, 30, 16, wood[3])
    put(px, 30, 17, wood[0])

    # 9. Bottom-front short string & pellet Bead 2 (draped sideways onto lower-right cloth)
    put(px, 14, 21, straw[4])
    put(px, 14, 22, straw[1])
    put(px, 15, 22, cream[3])
    put(px, 15, 23, cream[2])
    put(px, 16, 23, cream[4])
    put(px, 16, 24, cream[2])
    put(px, 17, 24, cream[4])
    put(px, 18, 24, cream[3])
    draw_bead(px, 19, 23, floorwood)

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-temple-poppy-seed-rattle-drum"
    img = draw_rattle_drum()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()