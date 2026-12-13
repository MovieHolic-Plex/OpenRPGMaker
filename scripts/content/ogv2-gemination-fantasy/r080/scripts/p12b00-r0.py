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
VALID_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_porters_shoulder_pad():
    """32x16 3/4 top-down brown quilted leather shoulder pad draped over a short wooden post."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = PAL["soil"]          # Short natural timber post
    leather = PAL["floorwood"]  # Warm brown quilted leather pad
    strap = PAL["darkwood"]     # Dark leather buckle strap
    brass = PAL["yellow"]       # Brass buckle
    shadow = PAL["asphalt"]     # Opaque contact shadow

    # 1. Soft opaque contact shadow under the wooden post base
    hspan(img, 11, 20, 15, shadow[1])
    hspan(img, 13, 18, 15, shadow[0])
    put(img, 11, 14, shadow[1])
    put(img, 12, 14, shadow[0])
    put(img, 19, 14, shadow[0])
    put(img, 20, 14, shadow[1])

    # 2. Short wooden post top cap peeking out above the draped shoulder pad (y=0..2)
    hspan(img, 13, 18, 0, soil[0])
    put(img, 12, 1, soil[0])
    put(img, 13, 1, soil[5])
    put(img, 14, 1, soil[5])
    put(img, 15, 1, soil[4])
    put(img, 16, 1, soil[4])
    put(img, 17, 1, soil[3])
    put(img, 18, 1, soil[3])
    put(img, 19, 1, soil[0])

    put(img, 12, 2, soil[0])
    put(img, 13, 2, soil[4])
    put(img, 14, 2, soil[3])
    put(img, 15, 2, soil[3])
    put(img, 16, 2, soil[2])
    put(img, 17, 2, soil[2])
    put(img, 18, 2, soil[1])
    put(img, 19, 2, soil[0])

    # 3. Short wooden post trunk supporting the pad from underneath (y=12..14)
    # y=12 sits directly under the pad overhang shadow
    put(img, 12, 12, soil[0])
    put(img, 13, 12, soil[2])
    put(img, 14, 12, soil[3])
    put(img, 15, 12, soil[2])
    put(img, 16, 12, soil[1])
    put(img, 17, 12, soil[2])
    put(img, 18, 12, soil[1])
    put(img, 19, 12, soil[0])

    # y=13 shows cylindrical timber shading and vertical grain
    put(img, 12, 13, soil[0])
    put(img, 13, 13, soil[3])
    put(img, 14, 13, soil[5])
    put(img, 15, 13, soil[4])
    put(img, 16, 13, soil[2])
    put(img, 17, 13, soil[3])
    put(img, 18, 13, soil[1])
    put(img, 19, 13, soil[0])

    # y=14 bottom outline of post trunk
    hspan(img, 13, 18, 14, soil[0])

    # 4. Thick brown leather shoulder pad silhouette (x=3..28, y=2..11), smooth bottom hem
    row_spans = {
        2: [(7, 11), (20, 24)],
        3: [(5, 26)],
        4: [(4, 27)],
        5: [(3, 28)],
        6: [(3, 28)],
        7: [(3, 28)],
        8: [(3, 28)],
        9: [(3, 28)],
        10: [(4, 27)],
        11: [(6, 25)],
    }

    pad_mask = set()
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                pad_mask.add((x, y))

    # Fill pad base + dark leather outline
    for (x, y) in sorted(pad_mask):
        is_edge = (
            (x - 1, y) not in pad_mask
            or (x + 1, y) not in pad_mask
            or (x, y - 1) not in pad_mask
            or (x, y + 1) not in pad_mask
        )
        if is_edge:
            put(img, x, y, leather[0])
        else:
            # 3/4 top plane (y=3..6) vs thick cushioned front face (y=7..10)
            if y <= 6:
                base = leather[4] if x < 17 else leather[3]
            elif y == 7:
                base = leather[3] if x < 18 else leather[2]
            else:
                base = leather[2] if x < 17 else leather[1]
            put(img, x, y, base)

    # 5. Quilted padding pattern across top plane (y=3..6) and front face (y=7..10)
    seam_xs = {8, 12, 16, 20, 24}
    for (x, y) in sorted(pad_mask):
        if img.getpixel((x, y)) == leather[0]:
            continue
        # Quilted stitch seams (grid of 3px-wide leather puffs)
        if x in seam_xs or y == 5:
            seam_col = leather[2] if (y <= 6 and x < 15) else leather[1]
            put(img, x, y, seam_col)
            continue

        # Local coordinates inside each 3px puff column (x_mod in 1, 2, 3)
        cell_offset = (x - 4) % 4  # 0 is seam (8,12,16,20,24), 1..3 are puff interior
        if y in (3, 4):
            # Upper row of top-plane quilted puffs
            if cell_offset == 1 and y == 3:
                put(img, x, y, leather[5] if x < 19 else leather[4])
            elif cell_offset == 3 and y == 4:
                put(img, x, y, leather[3] if x < 19 else leather[2])
        elif y == 6:
            # Front row of top-plane quilted puffs (3/4 plane break highlight)
            if cell_offset in (1, 2):
                put(img, x, y, leather[5] if x < 18 else leather[4])
            else:
                put(img, x, y, leather[3] if x < 18 else leather[2])
        elif y == 7:
            # Upper front face puff highlights
            if cell_offset == 1:
                put(img, x, y, leather[4] if x < 18 else leather[3])
            elif cell_offset == 3:
                put(img, x, y, leather[2] if x < 18 else leather[1])
        elif y == 10:
            # Plump bottom rolled bolster visible below the buckle strap
            if cell_offset == 1 and x < 20:
                put(img, x, y, leather[3])
            elif cell_offset == 3 or x >= 21:
                put(img, x, y, leather[1])

    # Top-left rim sheen on left draped wing
    put(img, 8, 3, leather[5])
    put(img, 9, 3, leather[5])
    put(img, 5, 4, leather[5])

    # 6. One dark-leather buckle strap cinched snugly across front face (y=8..9, x=4..24)
    for x in range(4, 25):
        top_c = strap[5] if x < 10 else (strap[4] if x < 21 else strap[3])
        bot_c = strap[2] if x < 19 else strap[1]
        put(img, x, 8, top_c)
        put(img, x, 9, bot_c)

    # Punched belt holes and rounded tucked strap tip (nothing hanging below!)
    put(img, 11, 8, strap[0])
    put(img, 22, 8, strap[0])
    put(img, 24, 8, strap[2])
    put(img, 24, 9, strap[0])

    # Vertical leather keeper loop holding strap tip at x=20
    put(img, 20, 7, strap[4])
    put(img, 20, 8, strap[5])
    put(img, 20, 9, strap[3])
    put(img, 20, 10, strap[1])

    # 7. Brass rectangular buckle with prong at x=14..18, y=7..10
    # Top frame bar
    put(img, 14, 7, brass[5])
    put(img, 15, 7, brass[4])
    put(img, 16, 7, brass[4])
    put(img, 17, 7, brass[3])
    put(img, 18, 7, brass[1])
    # Middle rows with recessed strap & horizontal brass prong
    put(img, 14, 8, brass[4])
    put(img, 15, 8, strap[1])
    put(img, 16, 8, brass[5])
    put(img, 17, 8, brass[4])
    put(img, 18, 8, brass[3])

    put(img, 14, 9, brass[3])
    put(img, 15, 9, strap[0])
    put(img, 16, 9, strap[1])
    put(img, 17, 9, strap[0])
    put(img, 18, 9, brass[2])
    # Bottom frame bar
    put(img, 14, 10, brass[2])
    put(img, 15, 10, brass[3])
    put(img, 16, 10, brass[3])
    put(img, 17, 10, brass[2])
    put(img, 18, 10, brass[0])

    return img


def draw_cork_kneeling_board():
    """32x16 3/4 top-down plain flat tan cork board with speckles, worn edges & rope loop handle."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cork = PAL["cedar"]      # Warm tan cork ramp
    rope = PAL["straw"]      # Braided natural hemp rope handle
    shadow = PAL["asphalt"]  # Opaque contact shadow

    # 1. Soft opaque contact shadow beneath board and rope handle
    hspan(img, 2, 24, 14, shadow[0])
    put(img, 2, 14, shadow[1])
    put(img, 24, 14, shadow[1])
    put(img, 23, 13, shadow[0])
    put(img, 24, 13, shadow[1])
    hspan(img, 26, 29, 12, shadow[1])

    # 2. Cork board silhouette (x=1..25, y=2..13) with subtle worn corner notches
    board_rows = {
        2: (3, 23),
        3: (2, 24),
        4: (1, 25),
        5: (1, 25),
        6: (1, 25),
        7: (1, 25),
        8: (1, 25),
        9: (1, 25),
        10: (1, 25),
        11: (1, 24),
        12: (2, 24),
        13: (3, 22),
    }

    board_mask = set()
    for y, (x0, x1) in board_rows.items():
        for x in range(x0, x1 + 1):
            board_mask.add((x, y))
    # Subtle worn edge indents on silhouette corners
    board_mask.discard((8, 2))
    board_mask.discard((19, 13))

    # Draw cork outline and base 3/4 planes:
    # Top plane: y=3..7 (5px tall ~42% height), Front thickness face: y=8..12
    for (x, y) in sorted(board_mask):
        is_edge = (
            (x - 1, y) not in board_mask
            or (x + 1, y) not in board_mask
            or (x, y - 1) not in board_mask
            or (x, y + 1) not in board_mask
        )
        if is_edge:
            # Slightly softer top-left outline vs deeper bottom-right outline within cork ramp
            if y <= 4 and x <= 14:
                put(img, x, y, cork[1])
            else:
                put(img, x, y, cork[0])
            continue

        if y == 3:
            put(img, x, y, cork[6] if x < 17 else cork[5])
        elif y in (4, 5, 6):
            if x == 2:
                put(img, x, y, cork[6])
            elif x < 19:
                put(img, x, y, cork[5])
            elif x < 23:
                put(img, x, y, cork[4])
            else:
                put(img, x, y, cork[3])
        elif y == 7:
            # 3/4 front-top bevel edge between flat top plane and thick front face
            if x < 15:
                put(img, x, y, cork[6])
            elif x < 21:
                put(img, x, y, cork[5])
            else:
                put(img, x, y, cork[4])
        elif y == 8:
            put(img, x, y, cork[4] if x < 15 else (cork[3] if x < 22 else cork[2]))
        elif y in (9, 10):
            put(img, x, y, cork[3] if x < 14 else (cork[2] if x < 22 else cork[1]))
        elif y == 11:
            put(img, x, y, cork[2] if x < 15 else cork[1])
        elif y == 12:
            put(img, x, y, cork[1])

    # 3. Slightly worn edges along top-back, front bevel, and corners (no holes or dark marks)
    worn_pixels = [
        (7, 3, cork[4]),
        (9, 3, cork[4]),
        (20, 3, cork[4]),
        (6, 7, cork[4]),
        (7, 7, cork[5]),
        (14, 7, cork[4]),
        (19, 7, cork[3]),
        (2, 8, cork[5]),
        (6, 8, cork[3]),
        (19, 8, cork[2]),
        (3, 11, cork[3]),
        (18, 12, cork[2]),
    ]
    for wx, wy, wc in worn_pixels:
        put(img, wx, wy, wc)

    # 4. Fine speckled cork texture (subtle 1px grain shifts, strictly no large/paired dark spots)
    top_speckles = [
        (4, 4, cork[6]), (6, 4, cork[4]), (11, 4, cork[4]), (14, 4, cork[6]),
        (17, 4, cork[4]), (21, 4, cork[5]), (3, 5, cork[4]), (8, 5, cork[6]),
        (10, 5, cork[3]), (13, 5, cork[4]), (16, 5, cork[6]), (19, 5, cork[5]),
        (22, 5, cork[3]), (5, 6, cork[4]), (7, 6, cork[6]), (12, 6, cork[4]),
        (15, 6, cork[3]), (18, 6, cork[4]), (20, 6, cork[5]), (23, 6, cork[4]),
        (4, 7, cork[5]), (11, 7, cork[5]), (17, 7, cork[6]),
    ]
    front_speckles = [
        (4, 8, cork[5]), (9, 8, cork[3]), (12, 8, cork[5]), (17, 8, cork[4]),
        (21, 8, cork[2]), (3, 9, cork[4]), (7, 9, cork[2]), (11, 9, cork[4]),
        (15, 9, cork[3]), (18, 9, cork[1]), (22, 9, cork[2]), (5, 10, cork[2]),
        (9, 10, cork[4]), (13, 10, cork[2]), (16, 10, cork[3]), (20, 10, cork[1]),
        (6, 11, cork[1]), (10, 11, cork[3]), (14, 11, cork[1]), (17, 11, cork[2]),
    ]
    for sx, sy, sc in top_speckles + front_speckles:
        put(img, sx, sy, sc)

    # 5. Braided rope loop handle emerging cleanly from the right end face (x=25..30, y=4..11)
    # Upper rope strand
    hspan(img, 25, 28, 4, rope[0])
    put(img, 24, 5, rope[1])
    put(img, 25, 5, rope[4])
    put(img, 26, 5, rope[5])
    put(img, 27, 5, rope[3])
    put(img, 28, 5, rope[4])
    put(img, 29, 5, rope[0])

    put(img, 25, 6, rope[2])
    put(img, 26, 6, rope[0])
    put(img, 27, 6, rope[0])
    put(img, 28, 6, rope[5])
    put(img, 29, 6, rope[3])
    put(img, 30, 6, rope[0])

    # Outer turn of rope with clear 2x2 transparent loop opening at x=26..27, y=7..8
    put(img, 26, 7, (0, 0, 0, 0))
    put(img, 27, 7, (0, 0, 0, 0))
    put(img, 28, 7, rope[0])
    put(img, 29, 7, rope[4])
    put(img, 30, 7, rope[0])

    put(img, 26, 8, (0, 0, 0, 0))
    put(img, 27, 8, (0, 0, 0, 0))
    put(img, 28, 8, rope[0])
    put(img, 29, 8, rope[3])
    put(img, 30, 8, rope[0])

    # Lower rope strand
    put(img, 25, 9, rope[1])
    put(img, 26, 9, rope[0])
    put(img, 27, 9, rope[0])
    put(img, 28, 9, rope[4])
    put(img, 29, 9, rope[2])
    put(img, 30, 9, rope[0])

    put(img, 24, 10, rope[0])
    put(img, 25, 10, rope[3])
    put(img, 26, 10, rope[2])
    put(img, 27, 10, rope[4])
    put(img, 28, 10, rope[2])
    put(img, 29, 10, rope[1])
    put(img, 30, 10, rope[0])

    hspan(img, 25, 29, 11, rope[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cave-porters-shoulder-pad": (draw_porters_shoulder_pad(), (32, 16)),
        "fa-cave-cork-kneeling-board": (draw_cork_kneeling_board(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()