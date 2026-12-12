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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def in_spans(spans: dict[int, tuple[int, int]], x: int, y: int) -> bool:
    if y not in spans:
        return False
    x0, x1 = spans[y]
    return x0 <= x <= x1


def is_edge(spans: dict[int, tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if not in_spans(spans, x + dx, y + dy):
            return True
    return False


def draw_chestnut_song_shell() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    fw = PAL["floorwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    straw = PAL["straw"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the round wooden box and overhanging scroll
    outer_shadow = {
        26: (5, 26),
        27: (5, 26),
        28: (6, 23),
        29: (8, 20),
        30: (10, 17),
    }
    for y, (x0, x1) in outer_shadow.items():
        draw.line([(x0, y), (x1, y)], fill=asphalt[1])

    inner_shadow = {
        27: (7, 20),
        28: (8, 19),
        29: (10, 17),
    }
    for y, (x0, x1) in inner_shadow.items():
        draw.line([(x0, y), (x1, y)], fill=ink[0])

    # 2. Lower half of the round chestnut wooden box (3/4 top-down bowl)
    bowl_spans = {
        13: (7, 19),
        14: (5, 21),
        15: (3, 23),
        16: (2, 24),
        17: (2, 24),
        18: (2, 24),
        19: (2, 24),
        20: (2, 24),
        21: (3, 23),
        22: (3, 23),
        23: (4, 22),
        24: (5, 21),
        25: (6, 20),
        26: (8, 18),
        27: (10, 16),
        28: (12, 14),
    }

    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if is_edge(bowl_spans, x, y):
                put(px, x, y, wood[0])
            else:
                d = math.hypot((x - 7.0) * 0.92, (y - 20.5) * 1.15)
                if d < 3.3:
                    col = fw[4]
                elif d < 6.8:
                    col = fw[3]
                elif d < 10.6:
                    col = fw[2]
                elif d < 13.8:
                    col = fw[1]
                else:
                    col = wood[2] if x < 21 else wood[1]
                put(px, x, y, col)

    # Smooth specular sheen and subtle chestnut shell curvature on lower bowl front face
    put(px, 6, 21, fw[5])
    put(px, 7, 22, fw[5])
    for x, y in ((9, 23), (9, 24), (10, 25)):
        put(px, x, y, fw[3])
    for x, y in ((16, 22), (16, 23), (15, 24), (15, 25)):
        put(px, x, y, fw[1])

    # Pale tan chestnut basal patch (hilum) at the bottom curve of the wooden bowl
    put(px, 10, 26, cedar[4])
    put(px, 11, 26, cedar[4])
    put(px, 12, 26, cedar[3])
    put(px, 13, 26, cedar[3])
    put(px, 14, 26, cedar[2])
    put(px, 15, 26, cedar[2])
    put(px, 12, 27, cedar[3])
    put(px, 13, 27, cedar[2])
    put(px, 14, 27, cedar[2])

    # Open elliptical cream interior cavity of the lower half
    cream_spans = {
        14: (7, 19),
        15: (5, 21),
        16: (4, 22),
        17: (4, 22),
        18: (5, 21),
        19: (7, 19),
        20: (10, 16),
    }

    for y, (x0, x1) in cream_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x == x0:
                col = cream[3]
            elif x <= 8 and y <= 16:
                col = cream[4]
            elif 13 <= x <= 19 and 15 <= y <= 18:
                col = cream[6]
            else:
                col = cream[5]
            put(px, x, y, col)

    # Wooden front lip bordering the elliptical top opening of the lower bowl
    max_cream_y = {}
    for y, (x0, x1) in cream_spans.items():
        for x in range(x0, x1 + 1):
            max_cream_y[x] = max(max_cream_y.get(x, 0), y)

    for x, yc in max_cream_y.items():
        y_lip = yc + 1
        if x <= 8:
            lip_col = fw[5] if 5 <= x <= 7 else fw[4]
            bevel_col = fw[2]
        elif x <= 14:
            lip_col = fw[4]
            bevel_col = fw[1]
        elif x <= 19:
            lip_col = fw[3] if x <= 17 else fw[2]
            bevel_col = fw[1]
        else:
            lip_col = fw[1]
            bevel_col = wood[1]
        put(px, x, y_lip, lip_col)
        if in_spans(bowl_spans, x, y_lip + 1) and not is_edge(bowl_spans, x, y_lip + 1):
            put(px, x, y_lip + 1, bevel_col)

    # Lower golden clasp plate centered on the front rim
    put(px, 12, 21, yellow[4])
    put(px, 13, 21, yellow[5])
    put(px, 14, 21, yellow[2])
    put(px, 12, 22, yellow[2])
    put(px, 13, 22, yellow[0])
    put(px, 14, 22, yellow[1])

    # 3. Tilted-open domed lid shaped like a smooth brown chestnut with a pointed peak
    lid_spans = {
        1: (13, 13),
        2: (12, 14),
        3: (11, 15),
        4: (9, 17),
        5: (7, 19),
        6: (5, 21),
        7: (4, 22),
        8: (3, 23),
        9: (3, 23),
        10: (3, 23),
        11: (4, 22),
        12: (5, 21),
        13: (7, 19),
    }

    for y, (x0, x1) in lid_spans.items():
        for x in range(x0, x1 + 1):
            if is_edge(lid_spans, x, y):
                put(px, x, y, wood[0])
            else:
                d = math.hypot((x - 8.5) * 0.88, (y - 6.0) * 1.1)
                if d < 3.4:
                    col = fw[4]
                elif d < 6.8:
                    col = fw[3]
                elif d < 10.2:
                    col = fw[2]
                elif d < 13.0:
                    col = fw[1]
                else:
                    col = wood[2] if x < 21 else wood[1]
                put(px, x, y, col)

    # Pointed chestnut apex tuft and glossy top-left highlight on smooth brown dome
    put(px, 13, 2, cedar[5])
    put(px, 12, 3, cedar[4])
    put(px, 13, 3, cedar[3])
    put(px, 14, 3, fw[2])
    put(px, 9, 5, fw[5])
    put(px, 8, 6, fw[5])
    put(px, 7, 7, fw[5])

    # Arched lifted front rim of the tilted lid + recessed cream-lined lid underside
    def lid_rim_y(x: int) -> int:
        if 11 <= x <= 15:
            return 9
        if 8 <= x <= 10 or 16 <= x <= 18:
            return 10
        if 6 <= x <= 7 or 19 <= x <= 20:
            return 11
        return 12

    for x in range(6, 21):
        yr = lid_rim_y(x)
        if yr - 1 >= 4:
            if x <= 11:
                put(px, x, yr - 1, fw[4])
            elif x <= 16:
                put(px, x, yr - 1, fw[3])
            else:
                put(px, x, yr - 1, fw[2])
        put(px, x, yr, fw[0] if x <= 15 else wood[1])

        for y in range(yr + 1, 13):
            if y == yr + 1:
                put(px, x, y, cream[1])
            elif 9 <= x <= 15:
                put(px, x, y, cream[3])
            else:
                put(px, x, y, cream[2])

    # Upper golden clasp tab on the lifted front rim of the chestnut lid
    put(px, 12, 9, yellow[3])
    put(px, 13, 9, yellow[5])
    put(px, 14, 9, yellow[1])

    # Back hinge crease and two small brass hinges connecting open lid to lower bowl
    hspan(px, 13, 8, 18, cream[0])
    put(px, 7, 13, wood[0])
    put(px, 19, 13, wood[0])
    put(px, 8, 13, yellow[3])
    put(px, 9, 13, yellow[1])
    put(px, 17, 13, yellow[3])
    put(px, 18, 13, yellow[1])

    # 4. Crisp fan of folded ivory scores tucked neatly into the left side of the lower half
    # Fold 1 (left)
    put(px, 6, 16, white[6])
    put(px, 7, 15, white[6])
    put(px, 8, 15, white[6])
    put(px, 6, 17, white[5])
    put(px, 7, 16, white[5])
    put(px, 7, 17, white[4])
    put(px, 8, 16, white[3])
    put(px, 8, 17, white[3])
    hspan(px, 18, 6, 8, cream[2])

    # Fold 2 (middle)
    put(px, 9, 16, white[1])
    put(px, 9, 17, white[1])
    put(px, 9, 15, white[6])
    put(px, 10, 14, white[6])
    put(px, 11, 14, white[6])
    put(px, 10, 15, white[5])
    put(px, 10, 16, white[5])
    put(px, 10, 17, white[4])
    put(px, 11, 15, white[3])
    put(px, 11, 16, white[3])
    put(px, 11, 17, white[2])
    hspan(px, 18, 9, 11, cream[2])

    # Fold 3 (inner right)
    put(px, 12, 15, white[1])
    put(px, 12, 16, white[1])
    put(px, 12, 17, white[1])
    put(px, 12, 14, white[6])
    put(px, 13, 14, white[6])
    put(px, 13, 15, white[4])
    put(px, 13, 16, white[4])
    put(px, 13, 17, white[2])
    hspan(px, 18, 12, 13, cream[2])

    # 5. Rolled parchment scroll sticking out boldly over the front-right wooden rim
    # Cast shadow of the scroll onto the front-right rim and outer wall
    for sx, sy in ((18, 21), (19, 22), (20, 22), (21, 23), (22, 23), (22, 24)):
        if in_spans(bowl_spans, sx, sy) and not is_edge(bowl_spans, sx, sy):
            put(px, sx, sy, wood[1])

    # Inner end of scroll nestled in the cream interior
    put(px, 14, 15, straw[1])
    put(px, 14, 16, cream[6])
    put(px, 14, 17, cream[5])
    put(px, 14, 18, straw[3])
    put(px, 14, 19, cream[2])

    # Cylindrical scroll barrel extending diagonally down-right (clean 2:1 pixel slope)
    barrel_tops = {
        15: 14,
        16: 14,
        17: 15,
        18: 15,
        19: 16,
        20: 16,
        21: 17,
        22: 17,
        23: 18,
        24: 18,
    }
    for x, yt in barrel_tops.items():
        top_edge = straw[1] if x == 15 else straw[0]
        bot_edge = straw[1] if x == 15 else straw[0]
        put(px, x, yt, top_edge)
        put(px, x, yt + 1, cream[6])
        put(px, x, yt + 2, cream[5])
        put(px, x, yt + 3, cream[4])
        put(px, x, yt + 4, straw[3])
        put(px, x, yt + 5, bot_edge)

    # Perpendicular crimson ribbon band tied around the scroll barrel
    put(px, 21, 17, red[0])
    put(px, 21, 18, red[4])
    put(px, 20, 17, red[4])
    put(px, 20, 18, red[3])
    put(px, 20, 19, red[3])
    put(px, 19, 19, red[2])
    put(px, 19, 20, red[1])
    put(px, 19, 21, red[0])
    put(px, 20, 21, red[2])

    # 5x6 oval coiled spiral end of the protruding parchment scroll (x = 25..29, y = 19..24)
    hspan(px, 19, 25, 28, straw[0])
    hspan(px, 24, 25, 28, straw[0])
    for y in range(20, 24):
        put(px, 29, y, straw[0])

    # Column x=25 transition into end face
    put(px, 25, 20, cream[6])
    put(px, 25, 21, cream[5])
    put(px, 25, 22, cream[4])
    put(px, 25, 23, straw[3])

    # Column x=26 left curve of coiled end face
    put(px, 26, 20, straw[2])
    put(px, 26, 21, cream[5])
    put(px, 26, 22, cream[5])
    put(px, 26, 23, straw[2])

    # Column x=27 spiral center of scroll end
    put(px, 27, 20, cream[6])
    put(px, 27, 21, straw[0])
    put(px, 27, 22, straw[1])
    put(px, 27, 23, cream[4])

    # Column x=28 right inner parchment coil of scroll end
    put(px, 28, 20, cream[5])
    put(px, 28, 21, cream[6])
    put(px, 28, 22, cream[4])
    put(px, 28, 23, straw[3])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError("Sprite is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-elven-chestnut-song-shell"
    img = draw_chestnut_song_shell()
    verify_sprite(img, (32, 32))
    img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()