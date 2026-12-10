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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb = {
        hex_to_rgba(hex_code)[:3]
        for shades in PALETTE.values()
        for hex_code in shades
    }

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_mailbag() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    # 1. Soft opaque contact shadow under the horizontal sack, rope tails, and mouth
    shadow_core = [
        (4, 24), (5, 25), (6, 25),
        (7, 26), (8, 26), (9, 26), (10, 26), (11, 26), (12, 26),
        (13, 26), (14, 26), (15, 26), (16, 26), (17, 26),
        (18, 25), (19, 24), (20, 26), (21, 26), (24, 25),
        (26, 22), (27, 23),
    ]
    shadow_fringe = [
        (3, 23), (4, 25), (5, 26), (6, 26),
        (8, 27), (9, 27), (10, 27), (11, 27), (12, 27),
        (13, 27), (14, 27), (15, 27), (16, 27), (17, 27),
        (18, 26), (19, 25), (22, 25), (23, 24), (25, 24),
        (28, 22), (28, 23),
    ]
    for x, y in shadow_fringe:
        put(x, y, c("asphalt", 1))
    for x, y in shadow_core:
        put(x, y, c("asphalt", 0))

    # 2. Main blue sailcloth canvas sack body (x = 2..20), lying on its side in 3/4 view
    # Top plane occupies roughly y = 6..14 (~42% of sack height), front face y = 15..24.
    body_spans = {
        2: (11, 20),
        3: (9, 22),
        4: (8, 23),
        5: (7, 24),
        6: (6, 24),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (5, 25),
        13: (5, 25),
        14: (5, 25),
        15: (5, 25),
        16: (5, 25),
        17: (6, 25),
        18: (7, 24),
        19: (8, 23),
        20: (9, 22),
    }

    for x, (yt, yb) in body_spans.items():
        for y in range(yt, yb + 1):
            # Outer material outline
            if x == 2 or y == yt or y == yb:
                put(x, y, c("blue", 0))
                continue
            # Ensure continuous 1px outline where top/bottom step vertically
            prev_t, prev_b = body_spans.get(x - 1, (32, -1))
            next_t, next_b = body_spans.get(x + 1, (10, 21))
            if y < prev_t or y > prev_b or y < next_t or y > next_b:
                put(x, y, c("blue", 0))
                continue

            # 3/4 Top plane vs front face shading (top-left light source)
            ridge_y = 14 if 5 <= x <= 17 else 13
            if y < ridge_y:
                # Visible top plane
                if x >= 18:
                    put(x, y, c("blue", 3))
                else:
                    put(x, y, c("blue", 4))
            elif y == ridge_y:
                put(x, y, c("blue", 3))
            elif y <= 17:
                # Upper front face
                put(x, y, c("blue", 3) if x <= 13 and y <= 15 else c("blue", 2))
            elif y <= 21:
                # Mid-lower front face
                put(x, y, c("blue", 2))
            else:
                # Deep bottom belly core shadow
                put(x, y, c("blue", 1))

    # Top-left canvas highlights (elongated woven cloth ridges, no round dots)
    highlights = [
        (5, 8), (6, 7), (6, 8), (5, 9),
        (12, 6), (13, 6), (14, 6), (12, 7), (13, 7),
    ]
    for x, y in highlights:
        put(x, y, c("blue", 5))

    # Stitched left sack-bottom end seam & subtle fabric folds in 3/4 perspective
    for x, y in [(4, 10), (4, 11), (4, 12), (4, 13)]:
        put(x, y, c("blue", 3))
    for x, y in [(3, 14), (3, 15), (3, 16), (4, 17), (4, 18)]:
        put(x, y, c("blue", 2))
    for x, y in [(3, 19), (4, 20), (5, 21)]:
        put(x, y, c("blue", 1))

    # Tension pleats on right side of belly pulling into the rope-cinched neck
    for x, y in [(18, 9), (19, 10), (20, 11)]:
        put(x, y, c("blue", 4))
    for x, y in [(18, 10), (19, 11), (20, 12)]:
        put(x, y, c("blue", 2))
    for x, y in [(18, 13), (19, 14), (20, 14)]:
        put(x, y, c("blue", 4))
    for x, y in [(18, 14), (19, 15), (20, 15)]:
        put(x, y, c("blue", 2))
    for x, y in [(17, 19), (18, 19), (19, 18), (20, 18)]:
        put(x, y, c("blue", 1))

    # Subtle contrast backing behind stamped anchor so every pixel reads crisply at 1x
    for y in range(11, 15):
        for x in range(12, 19):
            if y >= 12 or x >= 16:
                put(x, y, c("blue", 3))
    for y in range(15, 18):
        for x in range(12, 19):
            put(x, y, c("blue", 2))

    # 3. Flared, gathered canvas sack mouth to the right of the rope (x = 26..30)
    # Three scalloped cloth pleats fanning open in 3/4 perspective
    mouth_pixels = {
        # Upper pleat
        (27, 8): ("blue", 0), (28, 8): ("blue", 0), (29, 8): ("blue", 0),
        (26, 9): ("blue", 0), (27, 9): ("blue", 5), (28, 9): ("blue", 4), (29, 9): ("blue", 3), (30, 9): ("blue", 0),
        (26, 10): ("blue", 4), (27, 10): ("blue", 4), (28, 10): ("blue", 3), (29, 10): ("blue", 2), (30, 10): ("blue", 0),
        (26, 11): ("blue", 3), (27, 11): ("blue", 2), (28, 11): ("blue", 1), (29, 11): ("blue", 0),
        # Middle pleat
        (26, 12): ("blue", 4), (27, 12): ("blue", 4), (28, 12): ("blue", 3), (29, 12): ("blue", 3), (30, 12): ("blue", 0),
        (26, 13): ("blue", 4), (27, 13): ("blue", 5), (28, 13): ("blue", 4), (29, 13): ("blue", 2), (30, 13): ("blue", 0),
        (26, 14): ("blue", 3), (27, 14): ("blue", 3), (28, 14): ("blue", 2), (29, 14): ("blue", 1), (30, 14): ("blue", 0),
        (26, 15): ("blue", 2), (27, 15): ("blue", 1), (28, 15): ("blue", 1), (29, 15): ("blue", 0),
        # Lower pleat
        (26, 16): ("blue", 3), (27, 16): ("blue", 3), (28, 16): ("blue", 2), (29, 16): ("blue", 2), (30, 16): ("blue", 0),
        (26, 17): ("blue", 2), (27, 17): ("blue", 3), (28, 17): ("blue", 2), (29, 17): ("blue", 1), (30, 17): ("blue", 0),
        (26, 18): ("blue", 2), (27, 18): ("blue", 2), (28, 18): ("blue", 1), (29, 18): ("blue", 1), (30, 18): ("blue", 0),
        (26, 19): ("blue", 1), (27, 19): ("blue", 2), (28, 19): ("blue", 1), (29, 19): ("blue", 0),
        (26, 20): ("blue", 1), (27, 20): ("blue", 1), (28, 20): ("blue", 1), (29, 20): ("blue", 0),
        (26, 21): ("blue", 0), (27, 21): ("blue", 1), (28, 21): ("blue", 0),
        (27, 22): ("blue", 0),
    }
    for (x, y), (ramp, idx) in mouth_pixels.items():
        put(x, y, c(ramp, idx))

    # 4. Cast shadow from the raised leather strap onto the canvas to its right
    strap_cast_shadow = [
        ((11, 7), 3), ((11, 8), 3),
        ((10, 9), 3), ((10, 10), 3), ((10, 11), 3),
        ((10, 12), 2), ((10, 13), 2), ((10, 14), 2),
        ((10, 18), 1), ((10, 19), 1), ((10, 20), 1), ((10, 21), 1),
        ((11, 22), 1), ((11, 23), 1),
    ]
    for (x, y), idx in strap_cast_shadow:
        put(x, y, c("blue", idx))

    # 5. Curved 3D saddle-leather strap across the sack (bowing left over front ridge)
    # Top proud cap
    for x in (8, 9, 10):
        put(x, 5, c("cha", 0))

    strap_rows = {
        6: (7, [("cha", 0), ("cha", 6), ("cha", 5), ("cha", 0)]),
        7: (7, [("cha", 0), ("cha", 6), ("cha", 5), ("cha", 0)]),
        8: (7, [("cha", 0), ("cha", 5), ("cha", 5), ("cha", 0)]),
        9: (6, [("cha", 0), ("cha", 6), ("cha", 5), ("cha", 0)]),
        10: (6, [("cha", 0), ("cha", 5), ("cha", 4), ("cha", 0)]),
        11: (6, [("cha", 0), ("cha", 5), ("cha", 4), ("cha", 0)]),
        12: (6, [("cha", 0), ("cha", 5), ("cha", 4), ("cha", 0)]),
        13: (6, [("cha", 0), ("cha", 4), ("cha", 3), ("cha", 0)]),
        # Rows 14..17 covered by single rectangular brass buckle
        18: (6, [("cha", 0), ("cha", 4), ("cha", 3), ("cha", 0)]),
        19: (6, [("cha", 0), ("cha", 4), ("cha", 3), ("cha", 0)]),
        20: (6, [("cha", 0), ("cha", 3), ("cha", 2), ("cha", 0)]),
        21: (6, [("cha", 0), ("cha", 3), ("cha", 2), ("cha", 0)]),
        22: (7, [("cha", 0), ("cha", 2), ("cha", 2), ("cha", 0)]),
        23: (7, [("cha", 0), ("cha", 2), ("cha", 1), ("cha", 0)]),
        24: (7, [("cha", 0), ("cha", 2), ("cha", 1), ("cha", 0)]),
        25: (7, [("cha", 0), ("cha", 0), ("cha", 0), ("cha", 0)]),
    }
    for y, (x_start, cols) in strap_rows.items():
        for dx, (ramp, idx) in enumerate(cols):
            put(x_start + dx, y, c(ramp, idx))

    # Single sharp rectangular brass buckle frame on the strap (no round or paired shapes)
    buckle_rows = {
        14: (5, [("yellow", 0), ("yellow", 4), ("yellow", 4), ("yellow", 3), ("yellow", 0)]),
        15: (5, [("yellow", 0), ("yellow", 4), ("yellow", 5), ("yellow", 2), ("yellow", 0)]),
        16: (5, [("yellow", 0), ("yellow", 3), ("cha", 3), ("yellow", 2), ("yellow", 0)]),
        17: (5, [("yellow", 0), ("yellow", 3), ("yellow", 2), ("yellow", 1), ("yellow", 0)]),
    }
    for y, (x_start, cols) in buckle_rows.items():
        for dx, (ramp, idx) in enumerate(cols):
            put(x_start + dx, y, c(ramp, idx))

    # 6. Stamped cream anchor emblem on the main canvas belly (x = 12..18, y = 9..17)
    anchor_pixels = [
        # Top stud
        (15, 9, 6),
        # Horizontal stock crossbar
        (13, 10, 6), (14, 10, 6), (15, 10, 5), (16, 10, 5), (17, 10, 4),
        # Central vertical shank
        (15, 11, 5),
        (15, 12, 5),
        (15, 13, 5),
        (15, 14, 4),
        (15, 15, 4),
        # Upward barbed flukes (left & right points)
        (12, 14, 5), (18, 14, 4),
        (12, 15, 4), (13, 15, 4), (17, 15, 3), (18, 15, 3),
        # Curved lower arms & crown tip
        (13, 16, 4), (14, 16, 3), (15, 16, 3), (16, 16, 3), (17, 16, 2),
        (15, 17, 3),
    ]
    for x, y, shade in anchor_pixels:
        put(x, y, c("cream", shade))

    # 7. Twisted hemp rope tied tightly around the pinched sack neck (x = 21..25)
    for x in range(21, 26):
        put(x, 10, c("straw", 0))

    rope_coils = {
        11: [0, 4, 5, 3, 0],
        12: [0, 5, 4, 1, 0],
        13: [0, 4, 1, 4, 0],
        14: [0, 1, 4, 3, 0],
        15: [0, 3, 3, 1, 0],
        16: [0, 3, 1, 3, 0],
        17: [0, 1, 3, 2, 0],
        18: [0, 2, 2, 1, 0],
        19: [0, 2, 1, 2, 0],
        20: [0, 1, 2, 1, 0],
        # Rope knot at bottom of neck
        21: [0, 3, 4, 2, 0],
    }
    for y, shades in rope_coils.items():
        for dx, idx in enumerate(shades):
            put(21 + dx, y, c("straw", idx))

    # Asymmetric hanging rope tails below the knot
    rope_tails = [
        # Left longer tail angling slightly left
        (21, 22, 0), (22, 22, 3), (23, 22, 0),
        (20, 23, 0), (21, 23, 3), (22, 23, 0),
        (20, 24, 0), (21, 24, 2), (22, 24, 0),
        (20, 25, 0), (21, 25, 0),
        # Right shorter tail
        (24, 22, 2), (25, 22, 0),
        (23, 23, 0), (24, 23, 2), (25, 23, 0),
        (24, 24, 0),
    ]
    for x, y, idx in rope_tails:
        put(x, y, c("straw", idx))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-harbor-pelican-mailbag"
    sprite = draw_mailbag()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()