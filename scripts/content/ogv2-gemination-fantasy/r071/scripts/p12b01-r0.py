import os
import random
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in RAMPS.values()
    for rgba in ramp
}


def is_outline_pixel(x: int, y: int, mask: set[tuple[int, int]]) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_streambed_slate_fin() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    glass = RAMPS["glass"]
    kuro = RAMPS["kuro"]
    concrete = RAMPS["concrete"]
    stone = RAMPS["stone"]

    # 1. Shallow blue water pool (wide, low organic streambed patch)
    water_spans = {
        5: [(7, 20)],
        6: [(3, 25)],
        7: [(1, 27)],
        8: [(1, 28)],
        9: [(1, 29)],
        10: [(1, 30)],
        11: [(1, 30)],
        12: [(1, 30)],
        13: [(1, 30)],
        14: [(1, 30)],
        15: [(1, 30)],
        16: [(1, 30)],
        17: [(1, 30)],
        18: [(1, 30)],
        19: [(2, 30)],
        20: [(2, 30)],
        21: [(2, 30)],
        22: [(3, 29)],
        23: [(3, 29)],
        24: [(3, 28)],
        25: [(3, 27)],
        26: [(4, 25)],
        27: [(7, 22)],
        28: [(11, 18)],
    }

    water_mask: set[tuple[int, int]] = set()
    for y, spans in water_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                water_mask.add((x, y))

    water_outline: set[tuple[int, int]] = set()
    for x, y in water_mask:
        if is_outline_pixel(x, y, water_mask):
            water_outline.add((x, y))
            px[x, y] = glass[0]
        else:
            diag = x + y
            if diag < 21:
                px[x, y] = glass[4]
            elif diag < 35:
                px[x, y] = glass[3]
            else:
                px[x, y] = glass[2]

    # Subtle depth shading near bottom-right water rim
    for x, y in water_mask - water_outline:
        if y >= 26 or (x >= 28 and y >= 18):
            px[x, y] = glass[2]
        if (x + 1, y) in water_outline and (x, y + 1) in water_outline and y >= 22:
            px[x, y] = glass[1]

    # 2. Define masks for the low, wide, jagged dark slate rock and surrounding round pebbles
    rock_spans = {
        7: [(10, 15)],
        8: [(9, 18)],
        9: [(8, 22)],
        10: [(6, 25)],
        11: [(5, 26)],
        12: [(4, 27)],
        13: [(4, 27)],
        14: [(5, 26)],
        15: [(3, 25)],
        16: [(3, 26)],
        17: [(4, 26)],
        18: [(5, 24)],
        19: [(7, 15), (17, 23)],
        20: [(9, 14), (18, 21)],
        21: [(11, 13)],
    }

    rock_mask: set[tuple[int, int]] = set()
    for y, spans in rock_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                rock_mask.add((x, y))

    # Four round river pebbles scattered around the slate slab in shallow water
    pebble_a = {
        (4, 7), (5, 7),
        (3, 8), (4, 8), (5, 8), (6, 8),
        (3, 9), (4, 9), (5, 9), (6, 9),
        (4, 10), (5, 10),
    }
    pebble_b = {
        (6, 22), (7, 22), (8, 22),
        (5, 23), (6, 23), (7, 23), (8, 23), (9, 23),
        (5, 24), (6, 24), (7, 24), (8, 24), (9, 24),
        (6, 25), (7, 25), (8, 25),
    }
    pebble_c = {
        (15, 20), (16, 20), (17, 20),
        (14, 21), (15, 21), (16, 21), (17, 21), (18, 21),
        (14, 22), (15, 22), (16, 22), (17, 22), (18, 22),
        (15, 23), (16, 23), (17, 23),
    }
    pebble_d = {
        (24, 20), (25, 20), (26, 20),
        (23, 21), (24, 21), (25, 21), (26, 21), (27, 21),
        (23, 22), (24, 22), (25, 22), (26, 22), (27, 22),
        (24, 23), (25, 23), (26, 23),
    }
    all_pebbles = pebble_a | pebble_b | pebble_c | pebble_d

    # 3. Submerged contact shadows in the shallow water beneath rock and pebbles
    solid_objects = rock_mask | all_pebbles
    water_interior = water_mask - water_outline
    for x, y in water_interior:
        if (x, y) not in solid_objects:
            if (
                (x, y - 1) in rock_mask
                or (x - 1, y - 1) in rock_mask
                or (x, y - 2) in rock_mask
                or (x, y - 1) in all_pebbles
                or (x - 1, y - 1) in all_pebbles
            ):
                if y >= 10:
                    px[x, y] = glass[1]

    # Crisp shallow-water ripples and meniscus glints around the rock and pebbles
    ripples_mid = [
        (8, 7), (9, 7), (17, 7), (18, 7),
        (7, 8), (20, 8), (21, 8), (22, 8),
        (24, 9), (25, 9),
        (3, 12), (2, 14), (2, 15),
        (28, 13), (28, 14),
        (3, 18), (4, 19),
        (11, 25), (12, 25), (13, 25),
        (19, 24), (20, 24),
        (23, 25), (24, 25),
        (8, 26), (9, 26),
    ]
    ripples_bright = [
        (8, 6), (9, 7), (21, 8), (2, 14), (12, 25), (20, 24),
    ]
    for rx, ry in ripples_mid:
        if (rx, ry) in water_interior and (rx, ry) not in solid_objects:
            px[rx, ry] = glass[5]
    for rx, ry in ripples_bright:
        if (rx, ry) in water_interior and (rx, ry) not in solid_objects:
            px[rx, ry] = glass[6]

    # 4. Draw the low, wide, jagged dark slate rock (3/4 top-down with layered edges)
    rock_outline: set[tuple[int, int]] = set()
    rock_interior: set[tuple[int, int]] = set()
    for x, y in rock_mask:
        if is_outline_pixel(x, y, rock_mask):
            rock_outline.add((x, y))
            px[x, y] = kuro[0]
        else:
            rock_interior.add((x, y))

    def set_rock(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if (x, y) in rock_interior:
            px[x, y] = color

    # Base fill for main flat top plane (y = 9..15) and front stratified cliff (y = 16..20)
    for x, y in rock_interior:
        if y <= 15:
            # Broad flat slate top plane, shaded gently toward right/bottom-right
            if x <= 18:
                px[x, y] = kuro[4]
            elif x <= 22 and y <= 12:
                px[x, y] = kuro[4]
            else:
                px[x, y] = kuro[3]
        elif y == 16:
            if x <= 7:
                px[x, y] = kuro[4]  # Left low spur top plane
            elif x <= 13:
                px[x, y] = kuro[3]  # Mid-left stepped slate stratum shelf
            elif x <= 16:
                px[x, y] = kuro[2]  # Cleft fault transition
            elif x <= 21:
                px[x, y] = kuro[4]  # Right lobe flat top plane extension
            else:
                px[x, y] = kuro[3]  # Far-right spur top plane
        elif y == 17:
            # Horizontal dark cleavage shadow under main top plane lip
            if x <= 7:
                px[x, y] = kuro[2]
            elif x <= 16:
                px[x, y] = kuro[1]
            elif x <= 20:
                px[x, y] = kuro[2]
            else:
                px[x, y] = kuro[1]
        elif y == 18:
            # Second layered slate stratum rim on front face
            if x <= 12:
                px[x, y] = kuro[3]
            elif x <= 15:
                px[x, y] = kuro[1]
            elif x <= 19:
                px[x, y] = kuro[1]
            elif x <= 22:
                px[x, y] = kuro[2]
            else:
                px[x, y] = kuro[1]
        elif y == 19:
            # Lower layered front face near waterline
            if x <= 13:
                px[x, y] = kuro[2]
            else:
                px[x, y] = kuro[1]
        else:
            # Lowest front slate tip at y == 20
            px[x, y] = kuro[1]

    # Deep horizontal slate split crevices on front face for unmistakable layered edges
    for cx, cy in [(10, 17), (11, 17), (12, 17), (21, 17), (22, 17), (13, 19), (19, 19), (20, 19)]:
        set_rock(cx, cy, kuro[0])

    # Crisp top-left and front-edge highlights on the main middle slate slab (Plate B)
    for hx, hy in [(8, 10), (6, 11), (7, 11), (5, 12), (5, 13)]:
        set_rock(hx, hy, kuro[6])
    for hx, hy in [
        (6, 12), (4, 16),
        (19, 10), (20, 10), (21, 10), (22, 11), (23, 11),
        (8, 15), (9, 15), (10, 15), (11, 15), (12, 15), (13, 15),
        (17, 16), (18, 16), (19, 16),
    ]:
        set_rock(hx, hy, kuro[5])

    # Diagonal slate fracture grain on right terrace top plane
    for gx, gy in [(19, 13), (20, 13), (21, 14), (22, 14)]:
        set_rock(gx, gy, kuro[2])
    for gx, gy in [(20, 12), (21, 13), (22, 13)]:
        set_rock(gx, gy, kuro[5])

    # Upper overlapping flat jagged slate flake (Plate A: x = 8..17, y = 8..12)
    upper_plate = [
        (10, 8), (11, 8), (12, 8), (13, 8), (14, 8), (15, 8),
        (9, 9), (10, 9), (11, 9), (12, 9), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9),
        (9, 10), (10, 10), (11, 10), (12, 10), (13, 10), (14, 10), (15, 10), (16, 10),
        (8, 11), (9, 11), (10, 11), (11, 11), (12, 11), (13, 11), (14, 11), (15, 11),
        (9, 12), (10, 12), (11, 12), (12, 12),
    ]
    for ux, uy in upper_plate:
        if ux >= 15 and uy >= 9:
            set_rock(ux, uy, kuro[4])
        else:
            set_rock(ux, uy, kuro[5])

    # Top-left lit bevel and wet glint on upper slate flake
    for bx, by in [(10, 8), (13, 8), (14, 8), (9, 9), (9, 10), (8, 11)]:
        set_rock(bx, by, kuro[6])
    set_rock(11, 8, kuro[7])
    set_rock(12, 8, kuro[7])

    # Layered step shadow cast by upper slate flake onto the main middle slab
    for sx, sy in [(9, 13), (10, 13), (11, 13), (12, 13), (13, 12), (14, 12), (15, 12)]:
        set_rock(sx, sy, kuro[1])
    for sx, sy in [(16, 11), (17, 10), (18, 9)]:
        set_rock(sx, sy, kuro[2])
    for sx, sy in [(10, 14), (11, 14), (12, 14), (13, 13), (14, 13), (15, 13), (16, 12)]:
        set_rock(sx, sy, kuro[3])

    # 5. Draw the smooth round river pebbles around the slate rock
    # Pebble A (4x4, upper-left shallow water, stone ramp)
    for x, y in pebble_a:
        if is_outline_pixel(x, y, pebble_a):
            px[x, y] = stone[0]
    px[4, 8] = stone[6]
    px[5, 8] = stone[5]
    px[4, 9] = stone[4]
    px[5, 9] = stone[2]

    # Pebble B (5x4, lower-left shallow water, concrete ramp)
    for x, y in pebble_b:
        if is_outline_pixel(x, y, pebble_b):
            px[x, y] = concrete[0]
    px[6, 23] = concrete[6]
    px[7, 23] = concrete[5]
    px[8, 23] = concrete[4]
    px[6, 24] = concrete[4]
    px[7, 24] = concrete[3]
    px[8, 24] = concrete[2]

    # Pebble C (5x4, pale round river pebble nestled in the low front cleft, concrete ramp)
    for x, y in pebble_c:
        if is_outline_pixel(x, y, pebble_c):
            px[x, y] = concrete[0]
    px[15, 21] = concrete[6]
    px[16, 21] = concrete[6]
    px[17, 21] = concrete[5]
    px[15, 22] = concrete[5]
    px[16, 22] = concrete[4]
    px[17, 22] = concrete[2]

    # Pebble D (5x4, lower-right shallow water, stone ramp)
    for x, y in pebble_d:
        if is_outline_pixel(x, y, pebble_d):
            px[x, y] = stone[0]
    px[24, 21] = stone[6]
    px[25, 21] = stone[5]
    px[26, 21] = stone[4]
    px[24, 22] = stone[4]
    px[25, 22] = stone[3]
    px[26, 22] = stone[2]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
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
                raise ValueError(f"Disallowed RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_streambed_slate_fin()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-streambed-slate-fin.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()