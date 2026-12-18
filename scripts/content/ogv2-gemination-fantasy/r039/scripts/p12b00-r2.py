import os
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str[1:]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for shades in PALETTE.values()
    for color in shades
}


def put_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def draw_snowdrop_bellows() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    navy = PALETTE["navy"]
    blue = PALETTE["blue"]
    tile = PALETTE["tile"]
    brass = PALETTE["yellow"]
    orange = PALETTE["orange"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # Dark blue-navy pleated leather shades from darkest crease to lit ridge
    l0 = navy[0]
    l1 = navy[1]
    l2 = blue[1]
    l3 = blue[2]
    l4 = tile[3]

    # Teardrop column bounds: top_leather_y0, wood_y0, wood_y1, bot_leather_y1
    teardrop_cols = {
        7:  (1, 3, 9, 12),
        8:  (1, 2, 10, 13),
        9:  (0, 2, 10, 14),
        10: (0, 2, 11, 14),
        11: (0, 2, 11, 14),
        12: (0, 2, 11, 14),
        13: (0, 2, 11, 14),
        14: (0, 2, 10, 14),
        15: (1, 3, 10, 13),
        16: (1, 3, 10, 13),
        17: (1, 3, 9, 12),
        18: (2, 4, 9, 12),
        19: (2, 4, 9, 11),
        20: (3, 4, 8, 11),
        21: (3, 5, 8, 10),
        22: (4, 5, 8, 10),
    }

    # Soft opaque floor shadow beneath body, lower handle, and brass nozzle
    for x, (_, _, _, bot_l1) in teardrop_cols.items():
        sy = bot_l1 + 1
        shade = ink[0] if 9 <= x <= 20 else asphalt[1]
        put_px(img, x, sy, shade)
    for x in range(2, 7):
        put_px(img, x, 13, ink[0] if x >= 3 else asphalt[1])
    for x in (23, 24):
        put_px(img, x, 11, ink[0])
    for x in range(25, 28):
        put_px(img, x, 10, ink[0] if x == 25 else asphalt[1])
    for x in range(28, 31):
        put_px(img, x, 9, asphalt[1])

    # Dark pleated leather rim curving around the left recess between handles
    put_px(img, 5, 6, l0)
    put_px(img, 5, 7, l2)
    put_px(img, 5, 8, l0)
    put_px(img, 6, 5, l0)
    put_px(img, 6, 6, l3)
    put_px(img, 6, 7, l1)
    put_px(img, 6, 8, l3)
    put_px(img, 6, 9, l0)

    # Pleated leather edge visible above and below the flat wooden top board
    for x, (top_l0, wy0, wy1, bot_l1) in teardrop_cols.items():
        put_px(img, x, top_l0, l0 if x % 3 != 1 else l1)
        for y in range(top_l0 + 1, wy0):
            pleat_mod = x % 3
            if pleat_mod == 0:
                c = l1
            elif pleat_mod == 1:
                c = l4 if x <= 16 else l3
            else:
                c = l3 if x <= 16 else l2
            put_px(img, x, y, c)

        bot_l0 = wy1 + 1
        for y in range(bot_l0, bot_l1):
            dy = y - bot_l0
            phase = (x + dy) % 3
            if phase == 0:
                c = l0 if dy > 0 else l1
            elif phase == 1:
                c = l4 if (dy == 0 and x <= 17) else l3
            else:
                c = l3 if dy == 0 else l2
            put_px(img, x, y, c)
        put_px(img, x, bot_l1, l0)

    # Wide flat teardrop brown wooden top board filling most of the canvas
    for x, (_, wy0, wy1, _) in teardrop_cols.items():
        put_px(img, x, wy0, wood[1] if x <= 15 else wood[0])
        put_px(img, x, wy1, wood[1] if 9 <= x <= 13 else wood[0])

        for y in range(wy0 + 1, wy1):
            if y == wy0 + 1:
                if x <= 13:
                    c = cedar[5]
                elif x <= 18:
                    c = wood[6]
                else:
                    c = wood[5]
            elif y == wy1 - 1 and (wy1 - wy0) >= 5:
                c = wood[4] if x <= 13 else wood[3]
            else:
                dist_val = (x - 7) * 0.4 + (y - 3) * 0.78
                if dist_val < 3.6:
                    c = wood[6]
                elif dist_val < 6.8:
                    c = wood[5]
                elif dist_val < 9.6:
                    c = wood[4]
                else:
                    c = wood[3]
            put_px(img, x, y, c)

    # Left wooden board edge bordering the recessed leather pleats
    put_px(img, 7, 5, wood[2])
    put_px(img, 7, 6, wood[1])
    put_px(img, 7, 7, wood[1])
    put_px(img, 7, 8, wood[2])

    # Horizontal wood grain streaks across the flat top board
    grain_pixels = [
        (9, 5, wood[4]), (10, 5, wood[4]), (11, 5, wood[4]),
        (12, 5, wood[6]), (13, 5, wood[6]), (14, 5, wood[6]),
        (15, 5, wood[4]), (16, 5, wood[3]),
        (9, 6, wood[4]), (10, 6, wood[3]), (11, 6, wood[3]),
        (12, 6, wood[3]), (13, 6, wood[3]), (14, 6, wood[4]),
        (15, 6, wood[3]), (16, 6, wood[3]), (17, 6, wood[4]),
        (18, 6, wood[4]), (19, 6, wood[3]), (20, 6, wood[3]),
        (9, 8, wood[5]), (10, 8, wood[5]), (11, 8, wood[4]),
        (12, 8, wood[4]), (13, 8, wood[5]), (14, 8, wood[4]),
        (15, 8, wood[4]), (16, 8, wood[3]), (17, 8, wood[3]),
        (10, 9, wood[3]), (11, 9, wood[3]), (12, 9, wood[4]),
        (13, 9, wood[3]), (14, 9, wood[3]),
    ]
    for gx, gy, gc in grain_pixels:
        put_px(img, gx, gy, gc)

    # Evenly spaced brass upholstery tacks along top and bottom board rims
    tacks = [
        (9, 3, brass[4]),
        (12, 3, brass[4]),
        (15, 4, brass[3]),
        (18, 5, brass[3]),
        (9, 9, brass[3]),
        (12, 10, brass[3]),
        (15, 9, brass[3]),
        (18, 8, brass[2]),
    ]
    for tx, ty, tc in tacks:
        put_px(img, tx, ty, tc)

    # Upper short horizontal wooden handle at wide left end
    draw.rectangle([2, 2, 6, 4], fill=hex_to_rgba(wood[0]))
    put_px(img, 1, 3, wood[0])
    put_px(img, 2, 2, wood[2])
    put_px(img, 2, 3, cedar[5])
    put_px(img, 2, 4, wood[1])
    put_px(img, 3, 2, wood[1])
    put_px(img, 3, 3, wood[6])
    put_px(img, 3, 4, wood[0])
    put_px(img, 4, 2, wood[0])
    put_px(img, 4, 3, wood[3])
    put_px(img, 4, 4, wood[0])
    put_px(img, 5, 2, wood[1])
    put_px(img, 5, 3, wood[5])
    put_px(img, 5, 4, wood[0])
    put_px(img, 6, 2, wood[1])
    put_px(img, 6, 3, brass[3])
    put_px(img, 6, 4, wood[1])
    put_px(img, 7, 2, wood[1])
    put_px(img, 7, 3, wood[6])
    put_px(img, 7, 4, wood[4])

    # Lower short horizontal wooden handle separated by a wide central gap
    draw.rectangle([2, 10, 6, 12], fill=hex_to_rgba(wood[0]))
    put_px(img, 1, 11, wood[0])
    put_px(img, 2, 10, wood[1])
    put_px(img, 2, 11, wood[6])
    put_px(img, 2, 12, wood[0])
    put_px(img, 3, 10, wood[1])
    put_px(img, 3, 11, wood[5])
    put_px(img, 3, 12, wood[0])
    put_px(img, 4, 10, wood[0])
    put_px(img, 4, 11, wood[2])
    put_px(img, 4, 12, wood[0])
    put_px(img, 5, 10, wood[1])
    put_px(img, 5, 11, wood[4])
    put_px(img, 5, 12, wood[0])
    put_px(img, 6, 10, wood[1])
    put_px(img, 6, 11, brass[3])
    put_px(img, 6, 12, wood[0])
    put_px(img, 7, 10, wood[1])
    put_px(img, 7, 11, wood[4])
    put_px(img, 7, 12, wood[1])

    # Flanged brass nozzle collar at narrow right end
    collar_rows = [
        (4, brass[0], brass[0]),
        (5, brass[4], brass[3]),
        (6, brass[5], brass[4]),
        (7, brass[3], brass[2]),
        (8, brass[2], brass[1]),
        (9, brass[1], orange[1]),
        (10, brass[0], brass[0]),
    ]
    for y, c23, c24 in collar_rows:
        put_px(img, 23, y, c23)
        put_px(img, 24, y, c24)

    # Tapered brass nozzle barrel
    for x in range(25, 28):
        put_px(img, x, 5, brass[0] if x == 25 else brass[1])
        put_px(img, x, 6, brass[5] if x == 25 else brass[4])
        put_px(img, x, 7, brass[3] if x < 27 else brass[2])
        put_px(img, x, 8, brass[1])
        put_px(img, x, 9, brass[0])

    # Blunt brass spout tip at right end
    for x in (28, 29):
        put_px(img, x, 6, brass[1])
        put_px(img, x, 7, brass[4] if x == 28 else brass[3])
        put_px(img, x, 8, brass[0])

    put_px(img, 30, 6, brass[0])
    put_px(img, 30, 7, ink[0])
    put_px(img, 30, 8, brass[0])

    return img


def check_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError("Sprite mode must be RGBA")
    if img.size != expected_size:
        raise ValueError("Sprite dimensions do not match expected size")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError("Sprite contains non-binary alpha")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError("Sprite contains color outside locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_snowdrop_bellows()
    check_sprite(sprite, (32, 16))
    out_path = os.path.join(out_dir, "fa-snowdrop-bellows.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()