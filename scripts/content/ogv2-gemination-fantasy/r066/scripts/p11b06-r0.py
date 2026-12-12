import math
import os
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
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_fallen_sunflower_head():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Ground contact shadow under front drooping petals and broken stem
    draw.rectangle([5, 14, 22, 14], fill=ink[0])
    for x in (4, 23):
        put_px(img, x, 14, soil[0])
    for x in (8, 9, 10, 12, 13, 14, 15, 17, 18, 19):
        put_px(img, x, 15, ink[0])
    for x in (7, 11, 16, 20):
        put_px(img, x, 15, soil[0])
    for x in (3, 4, 22, 23, 24):
        put_px(img, x, 13, soil[0])

    # Contact shadow under short broken stem on the right
    for x in range(25, 30):
        put_px(img, x, 12, ink[0])
    put_px(img, 30, 12, soil[0])
    for x in (26, 27):
        put_px(img, x, 13, ink[0])
    for x in (28, 29):
        put_px(img, x, 13, soil[0])

    # 2. Short broken green stem jutting out from underneath the right side
    draw.polygon([(24, 8), (29, 8), (30, 9), (30, 11), (29, 12), (24, 11)], fill=foliage[0])
    stem_pixels = [
        # Lit upper cylindrical ridge
        (25, 8, foliage[4]), (26, 9, foliage[5]), (27, 9, foliage[5]), (28, 9, foliage[4]),
        # Mid cylinder
        (25, 9, foliage[3]), (26, 10, foliage[3]), (27, 10, foliage[4]), (28, 10, foliage[3]),
        # Shaded underside cylinder
        (25, 10, foliage[2]), (26, 11, foliage[2]), (27, 11, foliage[2]), (28, 11, foliage[1]),
        # Snapped/broken fibrous tip showing pale inner pith
        (29, 9, straw[4]), (29, 10, straw[3]), (29, 11, foliage[2]),
        (30, 9, straw[0]), (30, 10, straw[0]), (30, 11, foliage[0]),
    ]
    for sx, sy, col in stem_pixels:
        put_px(img, sx, sy, col)

    # 3. Face-up radiating yellow sunflower petals in foreshortened 3/4 view
    petal_interior = set()
    for y in range(h):
        for x in range(w):
            if ((x - 13.5) / 9.1) ** 2 + ((y - 7.2) / 4.6) ** 2 <= 1.0:
                petal_interior.add((x, y))

    # 13 distinct radiating petal crowns around the flower head
    petal_spans = [
        # Top pair (11:30 & 12:30)
        (1, 11, 12), (2, 10, 17), (1, 15, 16),
        # Upper-left & upper-right (10:15 & 1:45)
        (2, 7, 8), (3, 6, 9),
        (2, 19, 20), (3, 18, 21),
        # Mid-upper-left & mid-upper-right (9:20 & 2:40)
        (4, 3, 6), (5, 4, 6),
        (4, 21, 24), (5, 21, 23),
        # Mid-left & mid-right (8:50 & 3:10)
        (6, 3, 5), (7, 2, 5), (8, 3, 5),
        (6, 22, 24), (7, 22, 25), (8, 22, 24),
        # Lower-left & lower-right (7:50 & 4:10)
        (9, 4, 6), (10, 3, 6), (11, 5, 8),
        (9, 21, 23), (10, 21, 24), (11, 19, 22),
        # Three front drooping petals showing 3/4 vertical front thickness
        (11, 7, 10), (12, 7, 11), (13, 8, 10),
        (11, 12, 15), (12, 12, 15), (13, 13, 14),
        (11, 17, 20), (12, 16, 20), (13, 17, 19),
    ]
    for py, x0, x1 in petal_spans:
        for px in range(x0, x1 + 1):
            petal_interior.add((px, py))

    # Seed dome footprint (used to place golden-orange inner corona ring)
    seed_spans = {
        4: (11, 16),
        5: (9, 18),
        6: (8, 19),
        7: (8, 19),
        8: (8, 19),
        9: (9, 18),
        10: (11, 16),
    }
    seed_mask = {
        (x, y)
        for y, (x0, x1) in seed_spans.items()
        for x in range(x0, x1 + 1)
    }

    # 1px 4-connected yellow[0] outline around the outer petal silhouette
    for (px, py) in petal_interior:
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) not in petal_interior and (nx, ny) not in seed_mask:
                put_px(img, nx, ny, yellow[0])

    # Directional top-left lighting across petal interiors
    for (px, py) in petal_interior:
        if (px, py) in seed_mask:
            continue
        light_metric = (px - 13.5) + 1.45 * (py - 7.0)
        if light_metric < 2.5:
            col = yellow[4]
        elif light_metric < 9.5:
            col = yellow[3]
        else:
            col = yellow[2]

        # Warm golden-orange coronal ring surrounding the raised seed cushion
        near_seed = any(
            (px + dx, py + dy) in seed_mask
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
        )
        if near_seed:
            if light_metric <= 0.5:
                col = orange[4]
            elif light_metric <= 6.5:
                col = orange[3]
            else:
                col = orange[2]

        put_px(img, px, py, col)

    # Radiating overlap creases and 3/4 downturned front petal thickness
    petal_details = [
        # Radiating overlap creases between adjacent petals
        (13, 2, yellow[3]), (14, 2, yellow[2]), (14, 3, orange[3]),
        (9, 3, yellow[3]), (18, 3, yellow[2]),
        (6, 4, yellow[3]), (21, 4, yellow[2]),
        (4, 6, yellow[3]), (5, 6, yellow[3]),
        (23, 6, yellow[2]), (22, 6, yellow[2]),
        (4, 8, yellow[2]), (5, 9, yellow[2]),
        (23, 8, yellow[1]), (22, 9, yellow[2]),
        (7, 11, yellow[2]), (20, 11, yellow[1]),
        (11, 12, yellow[2]), (16, 12, yellow[1]),
        # Front drooping petal thickness (y=11..13) showing depth
        (5, 11, yellow[2]), (6, 11, yellow[2]),
        (21, 11, yellow[2]), (22, 11, yellow[1]),
        (8, 13, yellow[3]), (9, 13, yellow[2]), (10, 13, yellow[2]),
        (13, 13, yellow[2]), (14, 13, yellow[1]),
        (17, 13, yellow[2]), (18, 13, yellow[1]), (19, 13, yellow[1]),
        # Bright top-left sunlight highlights on upper-left & front petal arches
        (11, 1, yellow[5]), (11, 2, yellow[5]), (15, 1, yellow[5]),
        (7, 2, yellow[5]), (7, 3, yellow[5]),
        (3, 4, yellow[5]), (4, 4, yellow[5]), (5, 4, yellow[5]),
        (2, 7, yellow[5]), (3, 6, yellow[5]), (4, 7, yellow[5]),
        (3, 10, yellow[5]), (4, 9, yellow[5]),
        (8, 12, yellow[5]), (9, 12, yellow[5]), (13, 12, yellow[4]),
    ]
    for px, py, col in petal_details:
        put_px(img, px, py, col)

    # 4. Domed round brown seed center (3/4 volume + seed floret stipple lattice)
    for (sx, sy) in seed_mask:
        is_border = any(
            (sx + dx, sy + dy) not in seed_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put_px(img, sx, sy, wood[0])
        else:
            # Spherical dome illumination from top-left + checkerboard floret texture
            dome_light = -0.32 * (sx - 13.0) - 0.85 * (sy - 6.6)
            stipple = 0.55 if ((sx + sy) % 2 == 0) else -0.35
            val = 3.4 + dome_light + stipple
            idx = max(1, min(6, int(round(val))))
            put_px(img, sx, sy, wood[idx])

    # Central disc floret swirl / dimple inside the seed cushion
    put_px(img, 13, 7, wood[2])
    put_px(img, 14, 7, wood[1])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fallen-sunflower-head"
    sprite = draw_fallen_sunflower_head()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()