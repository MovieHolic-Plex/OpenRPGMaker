import math
import os
import random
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_fur_lined_reading_tub():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cedar = PAL["cedar"]
    steel = PAL["steel"]
    white = PAL["white"]
    red = PAL["red"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    asphalt = PAL["asphalt"]

    # Cylindrical bottom curve of the round birch tub (x = 3..28)
    y_bot = {
        3: 22, 28: 22,
        4: 24, 27: 24,
        5: 25, 26: 25,
        6: 26, 25: 26,
        7: 27, 24: 27,
        8: 27, 23: 27,
        9: 28, 22: 28,
        10: 28, 21: 28,
        11: 28, 20: 28,
    }
    for x in range(12, 20):
        y_bot[x] = 29

    # ---------------------------------------------------------
    # Layer 0: Opaque Contact Shadow under the tub (bottom-right biased)
    # ---------------------------------------------------------
    for x in range(5, 28):
        sy = y_bot[x] + 1
        col = asphalt[0] if 11 <= x <= 24 else asphalt[1]
        put(img, x, sy, col)
    put(img, 28, 23, asphalt[0])
    put(img, 28, 24, asphalt[1])
    put(img, 29, 22, asphalt[1])
    put(img, 29, 23, asphalt[1])

    # ---------------------------------------------------------
    # Layer 1: Round Birch Wood Tub Exterior (vertical staves + barrel hoops)
    # ---------------------------------------------------------
    y_wood_start = {
        3: 11, 28: 11,
        4: 11, 27: 11,
        5: 12, 26: 12,
        6: 13, 25: 13,
        7: 14, 24: 14,
        8: 15, 23: 15,
        9: 17, 22: 17,
    }
    for x in range(10, 22):
        y_wood_start[x] = 19

    def stave_shade_idx(x, y):
        if x == 4:
            idx = 4
        elif x == 5:
            idx = 5
        elif x == 6:
            idx = 2  # stave seam
        elif x in (7, 8):
            idx = 6  # bright top-left lit birch plank
        elif x == 9:
            idx = 5
        elif x == 10:
            idx = 3  # lit stave seam
        elif x == 11:
            idx = 6
        elif x in (12, 13, 14):
            idx = 5
        elif x == 15:
            idx = 3  # center stave seam
        elif x == 16:
            idx = 5
        elif x in (17, 18, 19):
            idx = 4
        elif x == 20:
            idx = 2  # right-center stave seam
        elif x in (21, 22):
            idx = 3
        elif x in (23, 24):
            idx = 2
        elif x == 25:
            idx = 1  # shadow stave seam
        elif x == 26:
            idx = 2
        else:
            idx = 1

        # Subtle vertical birch grain warmth & base grounding
        if y == y_bot[x] - 1 and idx > 1 and x not in (6, 10, 15, 20, 25):
            idx -= 1
        elif (x in (8, 12) and y in (17, 18, 24)) and idx < 6:
            idx = 6
        return idx

    for x in range(3, 29):
        for y in range(y_wood_start[x], y_bot[x] + 1):
            is_outline = (
                x == 3
                or x == 28
                or y == y_bot[x]
                or (x < 15 and y > y_bot[x - 1])
                or (x > 16 and y > y_bot[x + 1])
            )
            if is_outline:
                put(img, x, y, cedar[0])
            else:
                put(img, x, y, cedar[stave_shade_idx(x, y)])

    # Curved lower steel/iron barrel hoop wrapping continuously around the tub
    yh_low = {
        3: 19, 28: 19,
        4: 20, 27: 20,
        5: 21, 26: 21,
        6: 22, 25: 22,
        7: 23, 24: 23,
        8: 24, 23: 24,
        9: 25, 22: 25,
        10: 25, 21: 25,
        11: 25, 20: 25,
    }
    for x in range(12, 20):
        yh_low[x] = 26

    def hoop_color(x):
        if x in (3, 28):
            return steel[0]
        if x in (4, 5):
            return steel[3]
        if x in (8, 14):
            return steel[5]  # small rivet highlight
        if 6 <= x <= 11:
            return steel[4]
        if 12 <= x <= 17:
            return steel[3]
        if 18 <= x <= 22:
            return steel[2]
        return steel[1]

    for x in range(3, 29):
        hy = yh_low[x]
        put(img, x, hy, hoop_color(x))
        if hy + 1 < y_bot[x] and x not in (3, 28):
            under_idx = max(1, stave_shade_idx(x, hy + 1) - 1)
            put(img, x, hy + 1, cedar[under_idx])

    # Upper steel barrel hoop on left & right tub walls (interrupted by front scoop)
    for x in list(range(3, 9)) + list(range(23, 29)):
        hy = yh_low[x] - 3
        put(img, x, hy, hoop_color(x))
        if hy + 1 < y_bot[x] and x not in (3, 28):
            under_idx = max(1, stave_shade_idx(x, hy + 1) - 1)
            put(img, x, hy + 1, cedar[under_idx])

    # ---------------------------------------------------------
    # Layer 2: Plush Red Seat Cushion inside bowl & exposed front U-scoop
    # ---------------------------------------------------------
    y_cush_bot = {
        8: 19, 23: 19,
        9: 20, 22: 20,
        10: 21, 21: 21,
    }
    for x in range(11, 21):
        y_cush_bot[x] = 22

    # Overhang shadow cast by the red seat cushion onto the front birch wood scoop
    for x in range(8, 24):
        sy = y_cush_bot[x] + 1
        if sy < y_bot[x]:
            put(img, x, sy, cedar[2] if x < 16 else cedar[1])

    for x in range(8, 24):
        for y in range(8, y_cush_bot[x] + 1):
            if y == y_cush_bot[x]:
                col = red[0]
            elif y == 21:
                col = red[2] if x <= 14 else red[1]
            elif y == 20:
                if x <= 14:
                    col = red[3]
                elif x <= 19:
                    col = red[2]
                else:
                    col = red[1]
            elif y == 19:
                # Rounded front bolster crown catching top-left light
                if 10 <= x <= 13:
                    col = red[5]
                elif x in (9, 14, 15, 16):
                    col = red[4]
                elif 17 <= x <= 19:
                    col = red[3]
                else:
                    col = red[2]
            else:
                # Horizontal top seating plane inside the bowl
                if y <= 9 or (x == 8 and y <= 13):
                    col = red[1]
                elif y == 10 or x == 8:
                    col = red[2]
                elif x >= 23:
                    col = red[1]
                elif x >= 20:
                    col = red[2]
                elif 9 <= x <= 13 and 14 <= y <= 18:
                    col = red[4]
                else:
                    col = red[3]
            put(img, x, y, col)

    # Gentle textile seam accent on the left seat cushion
    put(img, 10, 16, red[2])
    put(img, 11, 17, red[3])

    # ---------------------------------------------------------
    # Layer 3: Thick White Fur / Fleece Rim rising into Backrest
    # ---------------------------------------------------------
    fur_pixels = set()

    y_fur_top = {
        2: 9, 29: 9,
        3: 7, 28: 7,
        4: 6, 27: 6,
        5: 5, 26: 5,
        6: 4, 25: 4,
        7: 4, 24: 4,
        8: 3, 23: 3,
        9: 3, 22: 3,
        10: 3, 21: 3,
    }
    for x in range(11, 21):
        y_fur_top[x] = 2

    # Asymmetric woolly inner fleece boundary overlapping the back of the red seat
    y_fur_back_bot = {
        8: 11,
        9: 10,
        10: 9,
        11: 9,
        12: 8,
        13: 8,
        14: 8,
        15: 8,
        16: 9,
        17: 9,
        18: 8,
        19: 8,
        20: 9,
        21: 9,
        22: 10,
        23: 11,
    }
    for x, yb in y_fur_back_bot.items():
        for y in range(y_fur_top[x], yb + 1):
            fur_pixels.add((x, y))

    # Sloping thick fur side rims / armrests (natural asymmetric tuft lengths)
    armrest_spans = {
        2: (9, 13),
        3: (7, 14),
        4: (6, 15),
        5: (5, 17),
        6: (4, 18),
        7: (4, 18),
        24: (4, 18),
        25: (4, 18),
        26: (5, 16),
        27: (6, 15),
        28: (7, 14),
        29: (9, 13),
    }
    for x, (yt, yb) in armrest_spans.items():
        for y in range(yt, yb + 1):
            fur_pixels.add((x, y))

    # Cast shadow on birch wood directly under the overhanging fur skirt
    for x in list(range(3, 8)) + list(range(24, 29)):
        yb = armrest_spans[x][1]
        if yb + 1 < y_bot[x] and x not in (3, 28):
            put(img, x, yb + 1, cedar[1] if x >= 24 else cedar[2])

    # Render fur pixels with convex outer roll + concave inner bowl fleece lighting
    for (x, y) in sorted(fur_pixels):
        # Check if pixel lies on the outer transparent silhouette
        touches_empty = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < 32 and 0 <= ny < 32) or (
                (nx, ny) not in fur_pixels and img.getpixel((nx, ny))[3] == 0
            ):
                touches_empty = True
                break

        if touches_empty:
            put(img, x, y, white[0])
            continue

        # Lower outer skirt edge where fur overhangs the birch wood staves
        if x in armrest_spans and y == armrest_spans[x][1]:
            if x <= 5 or x >= 26:
                put(img, x, y, white[0])
            else:
                put(img, x, y, white[1] if x < 16 else white[0])
            continue

        # Left fur armrest shading (convex roll lit from top-left)
        if x <= 7:
            if x == 3:
                col = white[3] if y <= 11 else white[2]
            elif x in (4, 5) and 6 <= y <= 13:
                col = white[6] if (x == 5 or y <= 10) else white[5]
            elif x == 6 and 5 <= y <= 16:
                col = white[6] if y in (6, 7, 14, 15) else white[5]
            elif x == 7:
                if y <= 7:
                    col = white[5]
                elif y >= 17:
                    col = white[2]
                else:
                    col = white[3] if y % 3 != 0 else white[2]
            else:
                col = white[4] if y < 15 else white[2]
            put(img, x, y, col)
            continue

        # Right fur armrest shading (inner face catches top-left light, outer edge shaded)
        if x >= 24:
            if x == 24:
                if y >= 17:
                    col = white[2]
                elif 8 <= y <= 15:
                    col = white[5] if y in (9, 10, 13, 14) else white[4]
                else:
                    col = white[4]
            elif x == 25:
                col = white[4] if y <= 14 else white[3]
            elif x == 26:
                col = white[4] if y <= 10 else white[3]
            elif x == 27:
                col = white[3] if y <= 11 else white[2]
            else:
                col = white[2] if y <= 10 else white[1]
            put(img, x, y, col)
            continue

        # Raised Backrest (x = 8..23): convex top roll (y <= 5) + concave inner fleece wall (y >= 6)
        yb_back = y_fur_back_bot[x]
        if y == yb_back:
            # Soft woolly bottom edge meeting the red seat cushion
            col = white[2] if x <= 13 else white[3]
        elif y <= 4:
            # Convex top roll of backrest
            if 9 <= x <= 15:
                col = white[6]
            elif x <= 19:
                col = white[5]
            else:
                col = white[4]
        elif y == 5:
            # Soft turn from top roll into inner bowl wall (fluffy locks, no harsh seam)
            if x in (10, 11, 14, 15):
                col = white[5]
            elif x <= 18:
                col = white[4]
            else:
                col = white[3]
        else:
            # Concave inner backrest wall: shaded on inner-left, lit on inner center-right
            if x <= 10:
                col = white[2]
            elif x <= 13:
                col = white[3] if (x + y) % 3 != 0 else white[2]
            elif x <= 18:
                # Soft vertical fleece locks
                col = white[5] if x in (15, 17, 18) and y <= 7 else white[4]
                if x == 16 and y >= 7:
                    col = white[3]
            else:
                col = white[5] if x in (20, 21) and y <= 7 else white[4]
                if x == 22 and y >= 8:
                    col = white[3]
        put(img, x, y, col)

    # ---------------------------------------------------------
    # Layer 4: Open Book resting at a slight cozy angle on the Red Cushion
    # ---------------------------------------------------------
    # Subtle drop shadow cast by the open book onto the red seat
    for x in range(13, 17):
        put(img, x, 17, red[1])
    for x in range(18, 23):
        put(img, x, 18, red[1])
    for y in range(14, 18):
        put(img, 23, y, red[1])

    # Blue hardcover binding visible around the outer and bottom edges
    hardcover_pixels = [
        (12, 11, blue[2]),
        (12, 12, blue[3]),
        (12, 13, blue[2]),
        (12, 14, blue[2]),
        (12, 15, blue[1]),
        (13, 16, blue[1]),
        (14, 16, blue[1]),
        (15, 16, blue[1]),
        (16, 16, blue[0]),
        (17, 16, blue[0]),
        (21, 12, blue[2]),
        (22, 13, blue[1]),
        (22, 14, blue[0]),
        (22, 15, blue[0]),
        (22, 16, blue[0]),
        (22, 17, blue[0]),
        (18, 17, blue[1]),
        (19, 17, blue[0]),
        (20, 17, blue[0]),
        (21, 17, blue[0]),
    ]
    for bx, by, bcol in hardcover_pixels:
        put(img, bx, by, bcol)

    # Left open page (arched gull-wing top, text lines, fore-edge page stack)
    left_page = [
        (13, 11, cream[6]), (14, 11, cream[6]), (15, 11, cream[5]),
        (13, 12, cream[6]), (14, 12, cream[2]), (15, 12, cream[2]), (16, 12, cream[5]),
        (13, 13, cream[6]), (14, 13, cream[5]), (15, 13, cream[5]), (16, 13, cream[4]),
        (13, 14, cream[5]), (14, 14, cream[2]), (15, 14, cream[2]), (16, 14, cream[4]),
        (13, 15, cream[3]), (14, 15, cream[3]), (15, 15, cream[3]), (16, 15, cream[3]),
    ]
    for px, py, pcol in left_page:
        put(img, px, py, pcol)

    # Center spine gutter crease
    put(img, 17, 12, cream[1])
    put(img, 17, 13, cream[1])
    put(img, 17, 14, cream[1])
    put(img, 17, 15, cream[0])

    # Right open page (tilted 1px lower for natural placement, text lines, page stack)
    right_page = [
        (18, 12, cream[5]), (19, 12, cream[5]), (20, 12, cream[4]),
        (18, 13, cream[5]), (19, 13, cream[2]), (20, 13, cream[2]), (21, 13, cream[4]),
        (18, 14, cream[4]), (19, 14, cream[5]), (20, 14, cream[4]), (21, 14, cream[4]),
        (18, 15, cream[4]), (19, 15, cream[2]), (20, 15, cream[2]), (21, 15, cream[3]),
        (18, 16, cream[3]), (19, 16, cream[3]), (20, 16, cream[3]), (21, 16, cream[2]),
    ]
    for px, py, pcol in right_page:
        put(img, px, py, pcol)

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fur-lined-reading-tub"
    img = draw_fur_lined_reading_tub()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()