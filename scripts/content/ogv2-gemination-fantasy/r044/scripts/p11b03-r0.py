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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def rim_top_y(x):
    if x in (3, 28):
        return 12
    if x in (4, 27):
        return 14
    if x in (5, 26):
        return 15
    if x in (6, 7, 24, 25):
        return 16
    if x in (8, 9, 10, 11, 20, 21, 22, 23):
        return 17
    return 18


def base_bot_y(x):
    if x in (3, 28):
        return 18
    if x in (4, 27):
        return 22
    if x in (5, 26):
        return 24
    if x in (6, 25):
        return 25
    if x in (7, 8, 23, 24):
        return 26
    if x in (9, 10, 11, 20, 21, 22):
        return 27
    return 28


def back_rim_top_y(x):
    if x in (3, 28):
        return 9
    if x in (4, 27):
        return 7
    if x in (5, 6, 25, 26):
        return 6
    if x in (7, 8, 9, 22, 23, 24):
        return 5
    return 4


def put_points(px, pts):
    for x, y, col in pts:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col


def draw_slipper_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    asphalt = RAMPS["asphalt"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    soil = RAMPS["soil"]
    cream = RAMPS["cream"]
    red = RAMPS["red"]
    yellow = RAMPS["yellow"]
    green = RAMPS["green"]
    blue = RAMPS["blue"]

    # 1. Soft opaque contact shadow under the woven basket base
    for x in range(6, 26):
        yb = base_bot_y(x)
        if 8 <= x <= 23:
            px[x, yb + 1] = asphalt[0]
        else:
            px[x, yb + 1] = asphalt[1]
    for x in range(11, 21):
        px[x, 30] = asphalt[1]
    px[7, 28] = asphalt[1]
    px[24, 28] = asphalt[1]

    # 2. Back rim & dark hollow basket interior
    for x in range(3, 29):
        yt = back_rim_top_y(x)
        yf = rim_top_y(x)
        for y in range(yt, yf + 1):
            if y == yt or x in (3, 28):
                px[x, y] = cedar[0]
            elif y == yt + 1:
                twist = (x + y) % 3
                if x < 14:
                    px[x, y] = cedar[5] if twist != 0 else cedar[3]
                elif x < 21:
                    px[x, y] = cedar[4] if twist != 0 else cedar[2]
                else:
                    px[x, y] = cedar[3] if twist != 0 else cedar[1]
            elif y == yt + 2:
                px[x, y] = cedar[2] if x < 16 else cedar[1]
            else:
                # Deep interior bowl shadow
                if x < 10 and y < yt + 5:
                    px[x, y] = wood[1]
                else:
                    px[x, y] = wood[0]

    # 3. Woven wicker front face (3/4 curved basket wall below front rim)
    for x in range(3, 29):
        r_bot = rim_top_y(x) + 2
        b_bot = base_bot_y(x)
        for y in range(r_bot + 1, b_bot + 1):
            is_left_edge = (x == 3) or (y > base_bot_y(x - 1))
            is_right_edge = (x == 28) or (y > base_bot_y(x + 1))
            if y == b_bot or is_left_edge or is_right_edge:
                px[x, y] = cedar[0] if x < 19 else wood[0]
                continue

            row_rel = y - (r_bot + 1)
            # Under-rim cast shadow groove
            if row_rel == 0:
                px[x, y] = cedar[1] if x < 18 else cedar[0]
                continue

            # Cylindrical lighting bias from top-left to bottom-right
            if x < 9:
                light_bias = 1
            elif x < 18:
                light_bias = 0
            elif x < 23:
                light_bias = -1
            else:
                light_bias = -2

            if y >= b_bot - 1:
                light_bias -= 1

            # Brick-offset horizontal wicker reeds & vertical stakes
            cell = (x + row_rel * 2) % 4
            if cell == 0:
                idx = 1 + min(0, light_bias + 1)
            elif cell == 1:
                idx = 4 + light_bias
            elif cell == 2:
                idx = 3 + light_bias
            else:
                idx = 2 + light_bias

            idx = max(0, min(5, idx))
            px[x, y] = cedar[idx]

    # 4. Several pairs of felt slippers lying on their sides in 4 colors
    # Pair A (Back-Center): Mustard-yellow felt slippers, toes pointing left
    y1_pts = [
        (10, 3, yellow[0]), (11, 3, yellow[0]), (12, 3, yellow[0]), (13, 3, yellow[0]),
        (9, 4, yellow[0]), (10, 4, yellow[5]), (11, 4, yellow[5]), (12, 4, yellow[4]),
        (13, 4, yellow[3]), (14, 4, cream[0]), (15, 4, cream[5]), (16, 4, yellow[0]),
        (9, 5, yellow[0]), (10, 5, yellow[5]), (11, 5, yellow[4]),
        (9, 6, yellow[0]), (10, 6, yellow[3]),
    ]
    put_points(px, y1_pts)

    y2_pts = [
        # Rounded golden toe cap on left + angled cream collar on right + flat tan sole
        (12, 4, yellow[0]), (13, 4, yellow[0]), (14, 4, yellow[0]), (15, 4, yellow[0]),
        (11, 5, yellow[0]), (12, 5, yellow[5]), (13, 5, yellow[5]), (14, 5, yellow[4]),
        (15, 5, yellow[3]), (16, 5, cream[0]), (17, 5, cream[6]), (18, 5, cream[0]),
        (11, 6, yellow[0]), (12, 6, yellow[5]), (13, 6, yellow[4]), (14, 6, yellow[3]),
        (15, 6, yellow[2]), (16, 6, cream[5]), (17, 6, yellow[0]), (18, 6, cream[4]), (19, 6, yellow[0]),
        (11, 7, yellow[0]), (12, 7, yellow[3]), (13, 7, yellow[3]), (14, 7, yellow[2]),
        (15, 7, yellow[2]), (16, 7, yellow[2]), (17, 7, cream[3]), (18, 7, yellow[3]),
        (19, 7, yellow[2]), (20, 7, yellow[0]),
        (11, 8, soil[0]), (12, 8, soil[5]), (13, 8, soil[4]), (14, 8, soil[4]),
        (15, 8, soil[3]), (16, 8, soil[3]), (17, 8, soil[4]), (18, 8, soil[3]),
        (19, 8, soil[2]), (20, 8, soil[0]),
        (12, 9, soil[0]), (13, 9, soil[0]), (14, 9, soil[0]), (15, 9, soil[0]),
        (16, 9, soil[0]), (17, 9, soil[0]), (18, 9, soil[0]), (19, 9, soil[0]),
    ]
    put_points(px, y2_pts)

    # Pair B (Left): Warm red felt slippers, lying on their sides pointing left
    r1_pts = [
        (5, 5, red[0]), (6, 5, red[0]), (7, 5, red[0]), (8, 5, red[0]),
        (4, 6, red[0]), (5, 6, red[5]), (6, 6, red[5]), (7, 6, red[4]),
        (8, 6, cream[0]), (9, 6, cream[5]), (10, 6, red[0]),
        (4, 7, red[0]), (5, 7, red[5]), (6, 7, red[4]), (7, 7, red[3]),
        (8, 7, cream[4]), (9, 7, red[1]), (10, 7, red[0]),
        (4, 8, red[0]), (5, 8, red[3]), (6, 8, red[2]), (7, 8, red[2]),
        (8, 8, red[2]), (9, 8, red[2]), (10, 8, red[0]),
    ]
    put_points(px, r1_pts)

    r2_pts = [
        # Plump rounded red toe dome + stepped instep with cream cuff + curved 3/4 suede sole
        (5, 9, red[0]), (6, 9, red[0]), (7, 9, red[0]), (8, 9, red[0]),
        (4, 10, red[0]), (5, 10, red[5]), (6, 10, red[5]), (7, 10, red[4]),
        (8, 10, red[3]), (9, 10, cream[0]), (10, 10, cream[5]), (11, 10, red[0]),
        (4, 11, red[0]), (5, 11, red[5]), (6, 11, red[4]), (7, 11, red[4]),
        (8, 11, cream[6]), (9, 11, cream[4]), (10, 11, red[0]), (11, 11, cream[3]),
        (4, 12, red[0]), (5, 12, red[4]), (6, 12, red[3]), (7, 12, red[3]),
        (8, 12, red[2]), (9, 12, cream[3]), (10, 12, red[3]), (11, 12, red[2]),
        (4, 13, soil[0]), (5, 13, soil[5]), (6, 13, soil[4]), (7, 13, red[2]),
        (8, 13, red[2]), (9, 13, red[2]), (10, 13, red[1]), (11, 13, red[0]),
        (5, 14, soil[4]), (6, 14, soil[5]), (7, 14, soil[4]), (8, 14, soil[4]),
        (9, 14, soil[3]), (10, 14, soil[3]), (11, 14, soil[0]),
        (6, 15, soil[3]), (7, 15, soil[4]), (8, 15, soil[3]), (9, 15, soil[2]),
        (10, 15, soil[4]), (11, 15, soil[0]),
        (8, 16, soil[0]), (9, 16, soil[0]), (10, 16, soil[0]),
    ]
    put_points(px, r2_pts)

    # Pair C (Right): Winter blue felt slippers; front mate tilted sole-outward showing full sole shape
    b1_pts = [
        (23, 5, blue[0]), (24, 5, blue[0]), (25, 5, blue[0]), (26, 5, blue[0]),
        (21, 6, blue[0]), (22, 6, cream[5]), (23, 6, blue[4]), (24, 6, blue[5]),
        (25, 6, blue[5]), (26, 6, blue[4]), (27, 6, blue[0]),
        (21, 7, blue[0]), (22, 7, cream[3]), (23, 7, blue[3]), (24, 7, blue[4]),
        (25, 7, blue[4]), (26, 7, blue[3]), (27, 7, blue[0]),
        (21, 8, blue[0]), (22, 8, blue[2]), (23, 8, blue[2]), (24, 8, blue[3]),
        (25, 8, blue[3]), (26, 8, blue[2]), (27, 8, blue[0]),
    ]
    put_points(px, b1_pts)

    b2_pts = [
        # Puffed blue felt upper on top-left + full peanut-shaped suede sole (toe pad, arch waist, heel)
        (23, 9, blue[0]), (24, 9, blue[0]), (25, 9, blue[0]), (26, 9, blue[0]),
        (22, 10, blue[0]), (23, 10, blue[5]), (24, 10, blue[5]), (25, 10, blue[4]),
        (26, 10, soil[0]), (27, 10, soil[0]),
        (21, 11, blue[0]), (22, 11, blue[5]), (23, 11, blue[4]), (24, 11, soil[0]),
        (25, 11, soil[5]), (26, 11, soil[4]), (27, 11, soil[0]),
        (20, 12, blue[0]), (21, 12, cream[5]), (22, 12, blue[3]), (23, 12, soil[0]),
        (24, 12, soil[5]), (25, 12, soil[5]), (26, 12, soil[3]), (27, 12, soil[0]),
        (20, 13, blue[0]), (21, 13, cream[3]), (22, 13, soil[0]), (23, 13, soil[4]),
        (24, 13, soil[4]), (25, 13, soil[3]), (26, 13, soil[0]),
        (20, 14, blue[0]), (21, 14, blue[3]), (22, 14, soil[4]), (23, 14, soil[3]),
        (24, 14, soil[2]), (25, 14, soil[0]),
        (20, 15, soil[0]), (21, 15, soil[4]), (22, 15, soil[5]), (23, 15, soil[3]), (24, 15, soil[0]),
        (20, 16, soil[0]), (21, 16, soil[3]), (22, 16, soil[3]), (23, 16, soil[0]),
    ]
    put_points(px, b2_pts)

    # Pair D (Front-Center): Forest green felt slippers, lying on their sides pointing right
    g1_pts = [
        (13, 10, cream[5]), (14, 10, green[0]), (15, 10, green[5]), (16, 10, green[5]),
        (17, 10, green[4]), (18, 10, green[0]),
        (12, 11, green[0]), (13, 11, cream[4]), (14, 11, green[3]), (15, 11, green[4]),
        (16, 11, green[4]), (17, 11, green[3]), (18, 11, green[2]), (19, 11, green[0]),
        (12, 12, green[0]), (13, 12, green[2]), (14, 12, green[2]),
    ]
    put_points(px, g1_pts)

    g2_pts = [
        (15, 12, green[0]), (16, 12, green[0]), (17, 12, green[0]), (18, 12, green[0]),
        (12, 13, cream[0]), (13, 13, cream[6]), (14, 13, green[0]), (15, 13, green[5]),
        (16, 13, green[5]), (17, 13, green[4]), (18, 13, green[3]), (19, 13, green[0]),
        (12, 14, green[0]), (13, 14, cream[5]), (14, 14, cream[3]), (15, 14, green[4]),
        (16, 14, green[4]), (17, 14, green[3]), (18, 14, green[2]), (19, 14, green[0]),
        (12, 15, green[0]), (13, 15, green[3]), (14, 15, green[2]), (15, 15, green[3]),
        (16, 15, green[2]), (17, 15, green[2]), (18, 15, green[1]), (19, 15, green[0]),
        (12, 16, soil[0]), (13, 16, soil[4]), (14, 16, soil[3]), (15, 16, soil[4]),
        (16, 16, soil[5]), (17, 16, soil[4]), (18, 16, soil[3]), (19, 16, soil[0]),
        (12, 17, soil[0]), (13, 17, soil[0]), (14, 17, soil[0]), (15, 17, soil[0]),
        (16, 17, soil[0]), (17, 17, soil[0]), (18, 17, soil[0]),
    ]
    put_points(px, g2_pts)

    # 5. Braided front wicker rim overlapping base of opening + woven side loop handles
    for x in range(3, 29):
        rt = rim_top_y(x)
        twist = x % 3
        if x in (3, 28):
            for y in range(10, 15):
                if x == 3:
                    px[x, y] = cedar[5] if y < 13 else cedar[3]
                else:
                    px[x, y] = cedar[3] if y < 13 else cedar[1]
            continue

        # Top edge of braided front rim
        if x < 11:
            px[x, rt] = cedar[6] if twist == 1 else (cedar[5] if twist == 2 else cedar[3])
        elif x < 20:
            px[x, rt] = cedar[5] if twist != 0 else cedar[3]
        else:
            px[x, rt] = cedar[4] if twist != 0 else cedar[2]

        # Mid rounded body of braided front rim
        if x < 12:
            px[x, rt + 1] = cedar[5] if twist != 2 else cedar[4]
        elif x < 21:
            px[x, rt + 1] = cedar[4] if twist != 2 else cedar[3]
        else:
            px[x, rt + 1] = cedar[3] if twist != 2 else cedar[2]

        # Lower lip of braided front rim
        px[x, rt + 2] = cedar[2] if x < 14 else (cedar[1] if x < 23 else cedar[0])

    # Left braided ear handle (lit by top-left light)
    left_handle = [
        (2, 10, cedar[0]), (3, 10, cedar[0]),
        (1, 11, cedar[0]), (2, 11, cedar[6]), (3, 11, cedar[4]),
        (1, 12, cedar[0]), (2, 12, cedar[5]), (3, 12, wood[0]),
        (1, 13, cedar[0]), (2, 13, cedar[4]), (3, 13, wood[0]),
        (1, 14, cedar[0]), (2, 14, cedar[3]), (3, 14, cedar[2]),
        (2, 15, cedar[0]),
    ]
    put_points(px, left_handle)

    # Right braided ear handle (shaded right side)
    right_handle = [
        (28, 10, cedar[0]), (29, 10, cedar[0]),
        (28, 11, cedar[3]), (29, 11, cedar[4]), (30, 11, cedar[0]),
        (28, 12, wood[0]), (29, 12, cedar[3]), (30, 12, wood[0]),
        (28, 13, wood[0]), (29, 13, cedar[2]), (30, 13, wood[0]),
        (28, 14, cedar[1]), (29, 14, cedar[1]), (30, 14, wood[0]),
        (29, 15, wood[0]),
    ]
    put_points(px, right_handle)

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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-winter-felt-slipper-basket"
    img = draw_slipper_basket()
    validate_sprite(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()