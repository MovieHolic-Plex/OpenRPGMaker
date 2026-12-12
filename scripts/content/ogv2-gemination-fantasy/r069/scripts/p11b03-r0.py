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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_ramps():
    ramps = {}
    allowed_rgb = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(c) for c in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def validate_sprite(img, allowed_rgb, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in allowed_rgb:
                    raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_lounger(ramps):
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, color):
        if 0 <= x < 48 and 0 <= y < 32:
            px[x, y] = color

    w = ramps["wood"]
    c = ramps["cedar"]
    y_ramp = ramps["yellow"]
    sh = ramps["asphalt"]

    # 1. Soft opaque contact shadows on the floor under the 4 feet & low frame
    # Back-left foot shadow pad (x=16..20, y=26)
    for sx, col in [(16, sh[2]), (17, sh[1]), (18, sh[1]), (19, sh[1]), (20, sh[2])]:
        put(sx, 26, col)
    put(20, 25, sh[2])

    # Back-right foot shadow pad (x=39..43, y=26)
    for sx, col in [(39, sh[2]), (40, sh[1]), (41, sh[1]), (42, sh[1]), (43, sh[2])]:
        put(sx, 26, col)
    put(43, 25, sh[2])

    # Subtle floor cast shadow along y=28..29 (keeping y=22..27 open air between legs)
    for sx in range(8, 39):
        if sx in (8, 9, 38):
            put(sx, 28, sh[2])
        elif 10 <= sx <= 15 or 33 <= sx <= 37:
            put(sx, 28, sh[1])
        else:
            put(sx, 28, sh[2])

    for sx in range(10, 39):
        if sx in (10, 38) or 16 <= sx <= 32:
            put(sx, 29, sh[2])
        elif sx in (12, 13, 35, 36):
            put(sx, 29, sh[0])
        else:
            put(sx, 29, sh[1])

    # 2. Four short vertical wooden furniture legs
    # Back-left leg (x=16..19, y=21..25) - further back in 3/4 depth, shaded 1 step darker
    for ly in range(21, 26):
        put(16, ly, w[0])
        put(19, ly, w[0])
        if ly == 25:
            put(17, ly, w[0])
            put(18, ly, w[0])
        elif ly == 22:
            put(17, ly, w[1])
            put(18, ly, w[1])
        else:
            put(17, ly, w[3])
            put(18, ly, w[2])

    # Back-right leg (x=39..42, y=19..25) - further back in 3/4 depth
    for ly in range(19, 26):
        put(39, ly, w[0])
        put(42, ly, w[0])
        if ly == 25:
            put(40, ly, w[0])
            put(41, ly, w[0])
        elif ly <= 21:
            put(40, ly, w[1])
            put(41, ly, w[1])
        else:
            put(40, ly, w[3])
            put(41, ly, w[2])

    # Front-left leg (x=11..14, y=21..28) - foreground, catches top-left light
    for ly in range(21, 29):
        put(11, ly, w[0])
        put(14, ly, w[0])
        if ly == 28:
            put(12, ly, w[0])
            put(13, ly, w[0])
        elif ly == 22:
            put(12, ly, w[3])
            put(13, ly, w[2])
        elif ly == 27:
            put(12, ly, w[4])
            put(13, ly, w[2])
        else:
            put(12, ly, w[5])
            put(13, ly, w[3])

    # Front-right leg (x=34..37, y=21..28) - foreground right
    for ly in range(21, 29):
        put(34, ly, w[0])
        put(37, ly, w[0])
        if ly == 28:
            put(35, ly, w[0])
            put(36, ly, w[0])
        elif ly == 22:
            put(35, ly, w[2])
            put(36, ly, w[1])
        elif ly in (23, 24):
            put(35, ly, w[5])
            put(36, ly, w[3])
        else:
            put(35, ly, w[4])
            put(36, ly, w[2])

    # 3. Long horizontal lounge seat shaped like a broad maple-seed wing
    # Straight front woody leading rib + horizontal apron, gently arched far wing contour
    seat_cols = {}
    for x in range(12, 45):
        if x == 12:
            y_top, y_rim, y_bot = 16, 18, 21
        elif x == 13:
            y_top, y_rim, y_bot = 15, 18, 21
        elif x == 14:
            y_top, y_rim, y_bot = 14, 18, 21
        elif x == 15:
            y_top, y_rim, y_bot = 13, 18, 21
        elif 16 <= x <= 19:
            y_top, y_rim, y_bot = 12, 18, 21
        elif 20 <= x <= 23:
            y_top, y_rim, y_bot = 11, 18, 21
        elif 24 <= x <= 35:
            y_top, y_rim, y_bot = 10, 18, 21
        elif 36 <= x <= 39:
            y_top, y_rim, y_bot = 11, 18, 21
        elif 40 <= x <= 41:
            y_top, y_rim, y_bot = 12, 17, 20
        elif 42 <= x <= 43:
            y_top, y_rim, y_bot = 13, 16, 19
        else:  # x == 44
            y_top, y_rim, y_bot = 14, 16, 18
        seat_cols[x] = (y_top, y_rim, y_bot)

    for x, (y_top, y_rim, y_bot) in seat_cols.items():
        # Far wing top outline
        put(x, y_top, c[0] if x <= 42 else w[0])

        # Visible 3/4 top plane of the lounge seat
        for y in range(y_top + 1, y_rim):
            if y == y_top + 1:
                # Lit sculpted wing perimeter rim
                if x <= 31:
                    put(x, y, c[5])
                elif x <= 39:
                    put(x, y, c[4])
                else:
                    put(x, y, c[3])
            else:
                # Top-left to bottom-right smooth maple wood shading
                if x <= 25 and y <= 15:
                    put(x, y, c[5])
                elif x <= 36:
                    put(x, y, c[4])
                else:
                    put(x, y, c[3])

        # Front woody leading rib ridge (separates top plane from front apron)
        if x <= 24:
            put(x, y_rim, c[6])
        elif x <= 35:
            put(x, y_rim, c[5])
        elif x <= 41:
            put(x, y_rim, c[4])
        else:
            put(x, y_rim, w[4])

        # Front thickness / horizontal wooden chair apron
        for y in range(y_rim + 1, y_bot):
            if y == y_rim + 1:
                if x <= 26:
                    put(x, y, w[5])
                elif x <= 37:
                    put(x, y, w[4])
                else:
                    put(x, y, w[3])
            else:
                if x <= 28:
                    put(x, y, w[3])
                elif x <= 38:
                    put(x, y, w[2])
                else:
                    put(x, y, w[1])

        # Bottom apron outline
        put(x, y_bot, w[0])

    # Blunt rounded wooden wing-tip closure at x=45
    for y in (15, 16, 17):
        put(45, y, w[0])

    # Subtle wooden joinery pegs & grain on front apron over the legs
    put(16, 19, w[6])
    put(17, 20, w[2])
    for gx in (22, 23, 29, 30):
        put(gx, 19, w[4])
    for gx in (25, 26):
        put(gx, 20, w[2])
    put(35, 19, w[5])
    put(36, 20, w[1])

    # Carved branching samara wing veins across the seat deck
    veins_seat_groove = [
        # Vein 1 (inner wing)
        (18, 17), (19, 16), (20, 15), (22, 14), (23, 13),
        # Vein 2 (main center-left wing vein + upper branch)
        (23, 17), (25, 16), (27, 15), (29, 14), (31, 13), (33, 12),
        (28, 13), (29, 12),
        # Vein 3 (center-right wing vein + branch)
        (29, 17), (31, 16), (33, 15), (35, 14), (37, 13), (39, 13),
        (34, 13), (36, 12),
        # Vein 4 (outer wing blade)
        (35, 17), (37, 16), (39, 15), (41, 15), (42, 14),
    ]
    for vx, vy in veins_seat_groove:
        put(vx, vy, c[3] if vx < 34 else c[2])

    veins_seat_ridge = [
        (19, 15), (21, 14),
        (24, 16), (26, 15), (28, 14), (30, 13),
        (30, 16), (32, 15), (34, 14),
        (36, 16), (38, 15),
    ]
    for vx, vy in veins_seat_ridge:
        put(vx, vy, c[5] if vx < 31 else c[4])

    # 4. Raised reclined backrest shaped like the paired/broad maple-seed paddle
    # Broad 3/4 planar width + crisp 3px wooden plank thickness on left/bottom
    back_top = {
        3: [7, 8],
        4: [6],
        5: [5],
        6: [4],
        7: [3],
        8: [2],
        9: [2],
        10: [2],
        11: [3],
        12: [3],
        13: [4],
        14: [5],
        15: [6, 7],
        16: [8, 9],
        17: [10, 11],
    }
    fold_y = {12: 18, 13: 17, 14: 16, 15: 15, 16: 13, 17: 12}

    # Left outer plank-end outline at x=2
    for y in (9, 10, 11):
        put(2, y, w[0])

    for x in range(3, 18):
        top_outlines = back_top[x]
        for oy in top_outlines:
            put(x, oy, c[0])
        y_inner_start = max(top_outlines) + 1

        if x <= 11:
            y_ridge = x + 6
            # Inner reclining backrest surface
            for y in range(y_inner_start, y_ridge):
                if y == y_inner_start and x <= 11:
                    put(x, y, c[6] if x <= 10 else c[5])
                elif (x + y) <= 18:
                    put(x, y, c[5])
                else:
                    put(x, y, c[4])
            # Near-left wooden plank bevel ridge catching top-left light
            put(x, y_ridge, c[6] if 4 <= x <= 9 else c[5])
            # 3px plank side/underneath thickness
            put(x, y_ridge + 1, w[5] if x <= 5 else w[4])
            put(x, y_ridge + 2, w[3] if x <= 6 else w[2])
            put(x, y_ridge + 3, w[0])
        else:
            yf = fold_y[x]
            for y in range(y_inner_start, yf):
                if y == y_inner_start and x <= 13:
                    put(x, y, c[5])
                elif y >= yf - 1:
                    put(x, y, c[3])
                elif (x + y) <= 21:
                    put(x, y, c[5])
                else:
                    put(x, y, c[4])
            # Recessed hinge fold crease where backrest meets seat
            put(x, yf, c[1])
            if x <= 16:
                put(x + 1, yf + 1, c[5] if x <= 14 else c[4])

    # Delicate radiating samara veins on the backrest surface
    for vx, vy in [
        (11, 15), (9, 13), (7, 11), (5, 9),
        (13, 14), (11, 12), (10, 10), (9, 8), (8, 6),
        (10, 8), (10, 6),
        (14, 12), (13, 10), (12, 8), (11, 6),
    ]:
        put(vx, vy, c[3])
    for vx, vy in [(8, 11), (6, 9), (10, 11), (8, 7), (12, 9)]:
        put(vx, vy, c[6])

    # 5. Sculpted round maple-seed nutlet hinge bolster & brass pivot pin
    # Far-side subtle hinge cap at the waist (x=17..18, y=11..12)
    put(17, 11, c[0])
    put(18, 11, c[0])
    put(17, 12, c[5])
    put(18, 12, c[3])

    # Near-side 6x6 rounded wooden seed-pod hinge joint (x=10..15, y=16..21)
    bolster_pixels = {
        # Top groove arc
        (11, 16): w[2], (12, 16): w[2], (13, 16): w[2], (14, 16): w[2],
        # Row y=17
        (10, 17): w[0], (11, 17): c[5], (12, 17): c[5], (13, 17): w[5], (14, 17): w[4], (15, 17): w[2],
        # Row y=18
        (10, 18): w[0], (11, 18): c[5], (12, 18): y_ramp[5], (13, 18): y_ramp[3], (14, 18): w[4], (15, 18): w[2],
        # Row y=19
        (10, 19): w[0], (11, 19): w[5], (12, 19): y_ramp[3], (13, 19): y_ramp[1], (14, 19): w[2], (15, 19): w[1],
        # Row y=20
        (10, 20): w[0], (11, 20): w[4], (12, 20): w[3], (13, 20): w[2], (14, 20): w[2], (15, 20): w[1],
        # Bottom outer outline arc
        (11, 21): w[0], (12, 21): w[0], (13, 21): w[0], (14, 21): w[0],
    }
    for (bx, by), col in bolster_pixels.items():
        put(bx, by, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ramps, allowed_rgb = build_ramps()
    sprite = draw_lounger(ramps)
    validate_sprite(sprite, allowed_rgb, (48, 32))

    out_path = os.path.join(out_dir, "fa-maple-key-tongs-lounger.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()