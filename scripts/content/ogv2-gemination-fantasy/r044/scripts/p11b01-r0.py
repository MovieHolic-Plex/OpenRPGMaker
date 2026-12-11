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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def draw_poppy_seed_shaker_cart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pix = img.load()

    def px(x, y, color):
        if not (0 <= x < 32 and 0 <= y < 32):
            raise ValueError(f"Pixel out of bounds: ({x}, {y})")
        pix[x, y] = color

    def hspan(y, x0, x1, color):
        for x in range(x0, x1 + 1):
            px(x, y, color)

    W = PAL["wood"]
    M = PAL["midori"]
    S = PAL["steel"]
    I = PAL["ink"]
    A = PAL["asphalt"]
    K = PAL["kawara"]

    # 1. Soft opaque contact shadows under wheels and axle
    hspan(25, 8, 12, A[1])
    hspan(25, 9, 11, A[0])
    hspan(26, 12, 14, A[1])
    hspan(28, 14, 21, A[1])
    hspan(28, 15, 20, A[0])

    # 2. Spilled dark poppy seeds on the ground in front of the forward-tipped pod
    # Small spilled cluster / mini-mound directly beneath the tilted crown
    px(4, 27, K[3])
    px(5, 27, I[2])
    px(3, 28, I[1])
    px(4, 28, I[2])
    px(5, 28, I[1])
    px(6, 28, I[0])
    px(3, 29, I[0])
    px(4, 29, I[1])
    px(5, 29, I[0])
    # Scattered individual seed grains on the ground around the mound
    px(2, 26, I[1])
    px(5, 25, I[0])
    px(1, 28, I[2])
    px(2, 28, I[0])
    px(8, 28, I[2])
    px(8, 29, I[0])
    px(1, 30, I[0])
    px(6, 30, I[0])

    # 3. Far wooden disc wheel (9x9 disc centered at (10, 20), deeper shading for 3/4 depth)
    far_spans = [
        (16, 9, 11),
        (17, 8, 12),
        (18, 7, 13),
        (19, 6, 14),
        (20, 6, 14),
        (21, 6, 14),
        (22, 7, 13),
        (23, 8, 12),
        (24, 9, 11),
    ]
    for y, x0, x1 in far_spans:
        hspan(y, x0, x1, W[0])
    for y, x0, x1 in [
        (17, 9, 11),
        (18, 8, 12),
        (19, 7, 13),
        (20, 7, 13),
        (21, 7, 13),
        (22, 8, 12),
        (23, 9, 11),
    ]:
        for x in range(x0, x1 + 1):
            if x + y <= 28:
                c = W[4]
            elif x + y <= 31:
                c = W[3]
            else:
                c = W[2]
            px(x, y, c)
    # Plank grain line and iron hub on far disc wheel
    px(7, 21, W[2])
    px(8, 21, W[2])
    px(9, 20, S[2])
    px(10, 20, S[4])
    px(11, 20, S[1])
    px(10, 21, S[0])

    # Under-cart wooden axle beam connecting far wheel and near wheel
    hspan(20, 12, 14, W[1])
    hspan(21, 12, 14, W[0])

    # 4. Back wooden cart interior & far arm of the forked push handle
    # Back-right wooden corner post & hollow interior rim behind pod
    hspan(11, 19, 21, W[0])
    hspan(12, 7, 21, W[1])
    hspan(13, 7, 21, W[1])
    hspan(14, 7, 21, W[1])
    px(21, 12, W[4])
    px(21, 13, W[3])
    px(21, 14, W[2])
    for y in range(11, 15):
        px(22, y, W[0])

    # Far handle shaft rising from back-right cart corner (21, 11) to (26, 9)
    px(20, 10, W[0])
    px(21, 10, W[0])
    px(20, 11, W[4])
    px(21, 11, W[5])
    px(22, 9, W[0])
    px(23, 9, W[0])
    px(22, 10, W[5])
    px(23, 10, W[5])
    px(22, 11, W[0])
    px(23, 11, W[0])
    px(24, 8, W[0])
    px(25, 8, W[0])
    px(24, 9, W[5])
    px(25, 9, W[5])
    px(24, 10, W[0])
    px(25, 10, W[0])

    # 5. Big round crowned poppy seed pod tipping forward-left in the cart
    pod_rows = {
        2: [
            (10, M[0]), (11, M[0]), (12, M[0]), (13, M[0]),
        ],
        3: [
            (8, M[0]), (9, M[0]), (10, M[7]), (11, M[7]),
            (12, M[5]), (13, M[6]), (14, M[6]), (15, M[0]),
        ],
        4: [
            (6, M[0]), (7, M[0]), (8, M[7]), (9, M[4]), (10, M[7]),
            (11, M[6]), (12, M[3]), (13, M[6]), (14, M[4]), (15, M[0]),
        ],
        5: [
            (5, M[0]), (6, M[7]), (7, M[7]), (8, M[6]), (9, M[2]),
            (10, M[6]), (11, M[4]), (12, M[6]), (13, I[0]), (14, M[3]),
            (15, M[0]), (16, M[0]), (17, M[0]),
        ],
        6: [
            (4, M[0]), (5, M[7]), (6, M[4]), (7, M[6]), (8, M[6]),
            (9, M[3]), (10, M[6]), (11, M[6]), (12, M[5]), (13, M[4]),
            (14, M[5]), (15, M[4]), (16, M[4]), (17, M[3]), (18, M[0]), (19, M[0]),
        ],
        7: [
            (4, M[0]), (5, M[6]), (6, M[6]), (7, M[4]), (8, M[6]),
            (9, M[6]), (10, M[5]), (11, M[3]), (12, I[0]), (13, M[4]),
            (14, M[5]), (15, M[5]), (16, M[3]), (17, M[4]), (18, M[3]),
            (19, M[2]), (20, M[0]),
        ],
        8: [
            (5, M[0]), (6, M[4]), (7, M[6]), (8, M[6]), (9, M[3]),
            (10, I[0]), (11, M[4]), (12, M[6]), (13, M[5]), (14, M[5]),
            (15, M[6]), (16, M[4]), (17, M[3]), (18, M[3]), (19, M[2]),
            (20, M[2]), (21, M[0]),
        ],
        9: [
            (6, M[0]), (7, M[3]), (8, I[0]), (9, M[3]), (10, M[6]),
            (11, M[6]), (12, M[6]), (13, M[4]), (14, M[5]), (15, M[5]),
            (16, M[4]), (17, M[3]), (18, M[3]), (19, M[2]), (20, M[1]), (21, M[0]),
        ],
        10: [
            (5, M[0]), (6, M[5]), (7, M[5]), (8, M[6]), (9, M[7]),
            (10, M[7]), (11, M[6]), (12, M[6]), (13, M[4]), (14, M[5]),
            (15, M[5]), (16, M[4]), (17, M[2]), (18, M[3]), (19, M[2]),
            (20, M[1]), (21, M[0]),
        ],
        11: [
            (5, M[0]), (6, M[5]), (7, M[6]), (8, M[6]), (9, M[7]),
            (10, M[7]), (11, M[6]), (12, M[6]), (13, M[4]), (14, M[5]),
            (15, M[5]), (16, M[4]), (17, M[2]), (18, M[3]), (19, M[1]),
            (20, M[1]), (21, M[0]),
        ],
        12: [
            (5, M[0]), (6, M[4]), (7, M[5]), (8, M[5]), (9, M[6]),
            (10, M[6]), (11, M[6]), (12, M[5]), (13, M[3]), (14, M[4]),
            (15, M[4]), (16, M[3]), (17, M[2]), (18, M[2]), (19, M[1]),
            (20, M[1]), (21, M[0]),
        ],
        13: [
            (6, M[0]), (7, M[4]), (8, M[4]), (9, M[5]), (10, M[5]),
            (11, M[5]), (12, M[4]), (13, M[3]), (14, M[4]), (15, M[4]),
            (16, M[3]), (17, M[1]), (18, M[2]), (19, M[1]), (20, M[1]), (21, M[0]),
        ],
        14: [
            (7, M[0]), (8, M[3]), (9, M[3]), (10, M[4]), (11, M[4]),
            (12, M[3]), (13, M[2]), (14, M[3]), (15, M[3]), (16, M[2]),
            (17, M[1]), (18, M[1]), (19, M[1]), (20, M[0]),
        ],
        15: [
            (8, M[0]), (9, M[2]), (10, M[3]), (11, M[3]), (12, M[2]),
            (13, M[2]), (14, M[2]), (15, M[2]), (16, M[1]), (17, M[1]),
            (18, M[1]), (19, M[0]),
        ],
    }
    for y, row_pixels in pod_rows.items():
        for x, col in row_pixels:
            px(x, y, col)

    # 6. Front wooden cart cradle, iron corner brackets, and near handle shaft + rear handle bar
    # Receding front-left wooden lip cradling the front of the tilted pod
    for y in range(13, 18):
        px(6, y, W[0])
    px(7, 13, W[0])
    px(7, 14, W[6])
    px(7, 15, W[5])
    px(7, 16, W[5])
    px(7, 17, W[4])
    px(7, 18, W[0])
    px(8, 14, W[0])
    px(8, 15, W[6])
    px(8, 16, W[5])
    px(8, 17, W[4])
    px(8, 18, W[3])
    px(8, 19, W[0])

    # Horizontal front wooden side plank face of the cart
    hspan(15, 9, 22, W[0])
    hspan(16, 10, 17, W[6])
    hspan(16, 18, 21, W[5])
    hspan(17, 10, 15, W[5])
    hspan(17, 16, 21, W[4])
    px(14, 17, W[3])
    px(19, 17, W[3])
    hspan(18, 10, 16, W[3])
    hspan(18, 17, 21, W[2])
    hspan(19, 8, 23, W[0])
    px(23, 18, W[0])

    # Iron corner brackets on the wooden cart box
    px(9, 16, S[4])
    px(9, 17, S[2])
    px(9, 18, S[1])
    px(22, 16, S[4])
    px(22, 17, S[2])
    px(22, 18, S[1])

    # Near push-handle shaft rising from front-right cart rail (23, 16) to (29, 13)
    px(23, 15, W[0])
    px(24, 15, W[0])
    px(23, 16, W[6])
    px(24, 16, W[6])
    px(23, 17, W[0])
    px(24, 17, W[0])

    px(25, 14, W[0])
    px(26, 14, W[0])
    px(25, 15, W[6])
    px(26, 15, W[6])
    px(25, 16, W[0])
    px(26, 16, W[0])

    px(27, 13, W[0])
    px(28, 13, W[0])
    px(27, 14, W[5])
    px(28, 14, W[5])
    px(27, 15, W[0])
    px(28, 15, W[0])

    # Handle bar crossbar at the back connecting far shaft (26, 9) and near shaft (29, 13)
    px(26, 8, W[0])
    px(26, 9, W[6])
    px(26, 10, W[0])

    px(27, 8, W[0])
    px(27, 9, W[6])
    px(27, 10, W[5])
    px(27, 11, W[0])

    px(28, 9, W[0])
    px(28, 10, W[6])
    px(28, 11, W[4])
    px(28, 12, W[0])

    px(29, 10, W[0])
    px(29, 11, W[5])
    px(29, 12, W[5])
    px(29, 13, W[4])
    px(29, 14, W[0])

    px(30, 11, W[0])
    px(30, 12, W[0])
    px(30, 13, W[0])

    # 7. Near wooden disc wheel (9x9 disc centered at (17, 23) + 1px 3D right rim edge)
    near_spans = [
        (19, 16, 18),
        (20, 15, 19),
        (21, 14, 21),
        (22, 13, 22),
        (23, 13, 22),
        (24, 13, 22),
        (25, 14, 21),
        (26, 15, 19),
        (27, 16, 18),
    ]
    for y, x0, x1 in near_spans:
        hspan(y, x0, x1, W[0])

    # 3D rim side shading on right side of the disc wheel
    px(20, 21, W[2])
    px(21, 22, W[2])
    px(21, 23, W[2])
    px(21, 24, W[1])
    px(20, 25, W[1])

    # Solid wooden disc face with top-left light and wood plank seams
    for y, x0, x1 in [
        (20, 16, 18),
        (21, 15, 19),
        (22, 14, 20),
        (23, 14, 20),
        (24, 14, 20),
        (25, 15, 19),
        (26, 16, 18),
    ]:
        for x in range(x0, x1 + 1):
            if x + y <= 36:
                c = W[6]
            elif x + y <= 39:
                c = W[5]
            elif x + y <= 41:
                c = W[4]
            else:
                c = W[3]
            px(x, y, c)

    # Subtle plank join seams across the wooden disc face
    px(15, 22, W[4])
    px(19, 22, W[3])
    px(15, 24, W[3])
    px(19, 24, W[2])

    # Central iron axle hub on near disc wheel
    px(17, 22, S[4])
    px(16, 23, S[4])
    px(17, 23, S[5])
    px(18, 23, S[1])
    px(17, 24, S[0])

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-poppy-seed-shaker-cart"
    img = draw_poppy_seed_shaker_cart()
    verify_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()