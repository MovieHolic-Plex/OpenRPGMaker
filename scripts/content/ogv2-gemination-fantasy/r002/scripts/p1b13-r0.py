import sys
import os
import math
import random
import pathlib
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

PALETTE = {}
VALID_RGBS = set()
for ramp, hexes in PALETTE_HEX.items():
    PALETTE[ramp] = []
    for h in hexes:
        rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
        PALETTE[ramp].append(rgb + (255,))
        VALID_RGBS.add(rgb)


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def draw_roll_body(img, x0, x1, y_top, y_bot):
    st = PALETTE["straw"]
    gr = PALETTE["green"]
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if (x == x0 and y == y_top) or (x == x1 and y == y_top):
                continue
            dx = x - x0
            w = x1 - x0
            is_binding = (y in (y_top + 4, y_top + 5, y_top + 10, y_top + 11))

            if x == x0 or x == x1 or y == y_top:
                put_px(img, x, y, gr[0] if is_binding else st[0])
                continue

            if is_binding:
                if dx <= 1:
                    c = gr[3] if y % 2 == 0 else gr[4]
                elif dx == 2:
                    c = gr[4]
                elif dx <= w - 2:
                    c = gr[2] if (x + y) % 2 == 0 else gr[3]
                else:
                    c = gr[1]
                put_px(img, x, y, c)
            else:
                if dx == 1:
                    c = st[3] if y % 2 == 0 else st[4]
                elif dx == 2:
                    c = st[5] if y % 3 != 0 else st[4]
                elif dx <= w - 3:
                    c = st[4] if (x + y) % 2 == 0 else st[3]
                elif dx == w - 2:
                    c = st[2] if y % 2 == 0 else st[3]
                else:
                    c = st[1]
                put_px(img, x, y, c)


def draw_spiral_end(img, cx, cy):
    st = PALETTE["straw"]
    pattern = [
        "  00000  ",
        " 0455430 ",
        "043112420",
        "051453120",
        "051504120",
        "042111310",
        "034322310",
        " 0221110 ",
        "  00000  ",
    ]
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != " ":
                idx = int(ch)
                put_px(img, cx - 4 + dx, cy - 4 + dy, st[idx])


def make_rug_roll_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PALETTE["wood"]
    asph = PALETTE["asphalt"]

    # Soft opaque contact shadow on ground
    for y in range(25, 31):
        for x in range(3, 29):
            dx = abs(x - 15.5)
            dy = abs(y - 27.5)
            dist = (dx / 13.0) ** 2 + (dy / 3.2) ** 2
            if dist <= 1.0:
                c = asph[0] if dist < 0.55 else asph[1]
                put_px(img, x, y, c)

    # Rear oak crossbar & top tips of back X-legs
    fill_rect(img, 3, 7, 28, 9, wd[0])
    fill_rect(img, 4, 8, 27, 8, wd[3])
    # Left & Right rear leg upper horns
    fill_rect(img, 2, 5, 4, 8, wd[0])
    put_px(img, 3, 6, wd[4])
    put_px(img, 3, 7, wd[3])
    fill_rect(img, 27, 5, 29, 8, wd[0])
    put_px(img, 28, 6, wd[3])
    put_px(img, 28, 7, wd[2])

    # Bottom dual rails (left and right side stretchers connecting front & back X-frames)
    for x in range(4, 28):
        put_px(img, x, 24, wd[0])
        put_px(img, x, 25, wd[2] if x < 20 else wd[1])
        put_px(img, x, 26, wd[0])

    # Bottom two reed mat rolls (left & right)
    draw_roll_body(img, 6, 14, 7, 20)
    draw_roll_body(img, 17, 25, 7, 20)
    draw_spiral_end(img, 10, 20)
    draw_spiral_end(img, 21, 20)

    # Top center reed mat roll resting nested above the two lower rolls
    draw_roll_body(img, 11, 20, 2, 15)
    draw_spiral_end(img, 15, 15)

    # Front crossed oak X-frame (left & right cradles holding the rolls)
    # Left X-frame (centered around x=5, y=21) and Right X-frame (centered around x=26, y=21)
    # Plus front oak support beam connecting the two X-frames across the lower front
    fill_rect(img, 3, 21, 28, 23, wd[0])
    for x in range(4, 28):
        put_px(img, x, 21, wd[5] if x < 18 else wd[4])
        put_px(img, x, 22, wd[3] if x < 18 else wd[2])

    # Left X-cradle arms
    # Arm A: top-left (2,12) down-right to bottom-right foot (8,29)
    # Arm B: top-right (8,13) down-left to bottom-left foot (2,29)
    left_arm_b = [(8, 14), (7, 16), (6, 18), (5, 20), (4, 22), (3, 25), (3, 27)]
    for cx, cy in left_arm_b:
        fill_rect(img, cx - 1, cy - 1, cx + 1, cy + 1, wd[0])
    for cx, cy in left_arm_b:
        put_px(img, cx, cy - 1, wd[4])
        put_px(img, cx, cy, wd[3])

    left_arm_a = [(2, 13), (3, 15), (4, 17), (5, 19), (6, 21), (7, 24), (8, 27)]
    for cx, cy in left_arm_a:
        fill_rect(img, cx - 1, cy - 1, cx + 1, cy + 1, wd[0])
    for cx, cy in left_arm_a:
        put_px(img, cx, cy - 1, wd[6])
        put_px(img, cx, cy, wd[4])
        put_px(img, cx - 1, cy, wd[5])
    # Brass/wood peg at X intersection
    put_px(img, 5, 20, wd[6])
    put_px(img, 5, 21, wd[2])

    # Right X-cradle arms
    right_arm_a = [(23, 14), (24, 16), (25, 18), (26, 20), (27, 22), (28, 25), (28, 27)]
    for cx, cy in right_arm_a:
        fill_rect(img, cx - 1, cy - 1, cx + 1, cy + 1, wd[0])
    for cx, cy in right_arm_a:
        put_px(img, cx, cy - 1, wd[3])
        put_px(img, cx, cy, wd[2])

    right_arm_b = [(29, 13), (28, 15), (27, 17), (26, 19), (25, 21), (24, 24), (23, 27)]
    for cx, cy in right_arm_b:
        fill_rect(img, cx - 1, cy - 1, cx + 1, cy + 1, wd[0])
    for cx, cy in right_arm_b:
        put_px(img, cx, cy - 1, wd[5])
        put_px(img, cx, cy, wd[3])
        put_px(img, cx + 1, cy, wd[2])
    # Peg at right X intersection
    put_px(img, 26, 20, wd[5])
    put_px(img, 26, 21, wd[1])

    return img


def make_button_tray():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    wd = PALETTE["wood"]
    ink = PALETTE["ink"]
    asph = PALETTE["asphalt"]
    cr = PALETTE["cream"]
    yl = PALETTE["yellow"]
    rd = PALETTE["red"]
    bl = PALETTE["blue"]

    # Contact shadow at bottom right/underneath
    for x in range(2, 15):
        put_px(img, x, 14, asph[0])
    for x in range(3, 14):
        put_px(img, x, 15, asph[1])
    put_px(img, 15, 12, asph[1])
    put_px(img, 15, 13, asph[0])

    # Shallow square wooden tray (x=1..14, y=1..13)
    # Top plane (y=1..10), front face depth (y=11..13)
    fill_rect(img, 1, 1, 14, 13, wd[0])
    put_px(img, 1, 1, (0, 0, 0, 0))
    put_px(img, 14, 1, (0, 0, 0, 0))

    # Top wooden rim highlights (top-left lit)
    for x in range(2, 14):
        put_px(img, x, 1, wd[0])
        put_px(img, x, 2, wd[5] if x < 8 else wd[4])
    for y in range(2, 11):
        put_px(img, 1, y, wd[0])
        put_px(img, 2, y, wd[5] if y < 7 else wd[4])
        put_px(img, 13, y, wd[3] if y < 7 else wd[2])
        put_px(img, 14, y, wd[0])

    # Front lip top edge (y=10) & front wooden face (y=11..12)
    for x in range(2, 14):
        put_px(img, x, 10, wd[5] if x < 8 else wd[4])
        put_px(img, x, 11, wd[3] if x < 8 else wd[2])
        put_px(img, x, 12, wd[2] if x < 8 else wd[1])
        put_px(img, x, 13, wd[0])

    # 4 Dark felt pockets inside (x=3..12, y=3..9) separated by cross divider at x=7..8, y=6
    fill_rect(img, 3, 3, 12, 9, ink[1])
    # Wooden inner dividers
    for y in range(3, 10):
        put_px(img, 7, y, wd[4] if y < 6 else wd[3])
        put_px(img, 8, y, wd[2])
    for x in range(3, 13):
        put_px(img, x, 6, wd[4] if x < 8 else wd[3])

    # Felt pocket inner shadows (top/left of each pocket darker)
    for px0, py0 in [(3, 3), (9, 3), (3, 7), (9, 7)]:
        put_px(img, px0, py0, ink[0])
        put_px(img, px0 + 1, py0, ink[0])
        put_px(img, px0, py0 + 1, ink[0])

    # Pocket 1 (Top-Left: x=3..6, y=3..5): Cluster of Ivory buttons
    put_px(img, 4, 3, cr[4])
    put_px(img, 5, 3, cr[6])
    put_px(img, 6, 3, cr[3])
    put_px(img, 3, 4, cr[5])
    put_px(img, 4, 4, cr[2])
    put_px(img, 5, 4, cr[5])
    put_px(img, 6, 4, cr[1])
    put_px(img, 4, 5, cr[6])
    put_px(img, 5, 5, cr[3])
    put_px(img, 6, 5, cr[4])

    # Pocket 2 (Top-Right: x=9..12, y=3..5): Cluster of Brass buttons
    put_px(img, 10, 3, yl[4])
    put_px(img, 11, 3, yl[5])
    put_px(img, 12, 3, yl[2])
    put_px(img, 9, 4, yl[4])
    put_px(img, 10, 4, yl[2])
    put_px(img, 11, 4, yl[4])
    put_px(img, 12, 4, yl[1])
    put_px(img, 9, 5, yl[2])
    put_px(img, 10, 5, yl[5])
    put_px(img, 11, 5, yl[3])

    # Pocket 3 (Bottom-Left: x=3..6, y=7..9): Cluster of Red buttons
    put_px(img, 4, 7, rd[4])
    put_px(img, 5, 7, rd[5])
    put_px(img, 6, 7, rd[2])
    put_px(img, 3, 8, rd[4])
    put_px(img, 4, 8, rd[2])
    put_px(img, 5, 8, rd[3])
    put_px(img, 3, 9, rd[2])
    put_px(img, 4, 9, rd[5])

    # Pocket 4 (Bottom-Right: x=9..12, y=7..9): Cluster of Blue buttons
    put_px(img, 10, 7, bl[4])
    put_px(img, 11, 7, bl[5])
    put_px(img, 12, 7, bl[2])
    put_px(img, 10, 8, bl[3])
    put_px(img, 11, 8, bl[4])
    put_px(img, 12, 8, bl[1])
    put_px(img, 11, 9, bl[5])
    put_px(img, 12, 9, bl[3])

    # Large 4-hole disk button propped against the front lip (x=5..10, y=8..14)
    disk_pattern = [
        " 0000 ",
        "056540",
        "061410",
        "054430",
        "041310",
        "032210",
        " 0000 ",
    ]
    for dy, row in enumerate(disk_pattern):
        for dx, ch in enumerate(row):
            if ch != " ":
                idx = int(ch)
                put_px(img, 5 + dx, 8 + dy, cr[idx])

    return img


def verify_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    random.seed(42)
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-rug-roll-cradle": (make_rug_roll_cradle(), (32, 32)),
        "fa-button-tray": (make_button_tray(), (16, 16)),
    }

    for sp_id, (img, size) in sprites.items():
        verify_sprite(img, sp_id, size)
        out_path = os.path.join(out_dir, f"{sp_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()