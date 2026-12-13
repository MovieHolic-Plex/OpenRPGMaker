import math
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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PALETTE = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for shades in PALETTE.values()
    for c in shades
}


def validate_sprite(img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_strawberry_pedal_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    red = PALETTE["red"]
    yellow = PALETTE["yellow"]
    foliage = PALETTE["foliage"]
    steel = PALETTE["steel"]
    asphalt = PALETTE["asphalt"]

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    # 1. Soft opaque contact shadow on ground (shifted bottom-right from top-left light)
    shadow_core = [
        (10, 27), (11, 27), (20, 27), (21, 27), (22, 27), (23, 27),
        (20, 28), (21, 28),
        (19, 29),
        (14, 30), (15, 30), (16, 30), (17, 30), (18, 30),
    ]
    shadow_soft = [
        (24, 26), (24, 27),
        (11, 28), (22, 28),
        (20, 29),
        (13, 30), (19, 30),
    ]
    for sx, sy in shadow_soft:
        put(sx, sy, asphalt[1])
    for sx, sy in shadow_core:
        put(sx, sy, asphalt[0])

    # 2. Flat circular steel base plinth at bottom (y = 23..27, x = 8..23)
    base_spans = {
        23: (8, 23),
        24: (8, 23),
        25: (8, 23),
        26: (9, 22),
        27: (12, 19),
    }
    base_mask = {
        (x, y)
        for y, (xl, xr) in base_spans.items()
        for x in range(xl, xr + 1)
    }
    for x, y in base_mask:
        is_edge = (
            (x - 1, y) not in base_mask
            or (x + 1, y) not in base_mask
            or (x, y + 1) not in base_mask
        )
        if is_edge:
            put(x, y, steel[0])
        else:
            if x <= 11:
                put(x, y, steel[4])
            elif x <= 14:
                put(x, y, steel[3])
            elif x <= 18:
                put(x, y, steel[2])
            else:
                put(x, y, steel[1])
    # Top-left bright highlight & pedal bracket recess on base front
    put(10, 25, steel[5])
    put(11, 25, steel[5])
    put(14, 25, steel[1])
    put(15, 25, steel[5])
    put(16, 25, steel[3])
    put(17, 25, steel[1])

    # 3. Smooth seeded red strawberry body (no openings; tapers smoothly into base)
    body_spans = {
        9: (6, 25),
        10: (5, 26),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (9, 22),
        24: (12, 19),
    }
    body_mask = {
        (x, y)
        for y, (xl, xr) in body_spans.items()
        for x in range(xl, xr + 1)
    }

    lx, ly, lz = -0.56, -0.46, 0.69
    for y, (xl, xr) in body_spans.items():
        half_w = max(1.0, (xr - xl) / 2.0)
        cx = (xl + xr) / 2.0
        for x in range(xl, xr + 1):
            is_outline = (
                (x - 1, y) not in body_mask
                or (x + 1, y) not in body_mask
                or (x, y + 1) not in body_mask
                or (x, y - 1) not in body_mask
            )
            if is_outline:
                put(x, y, red[0])
                continue

            nx = (x - cx) / half_w
            ny = (y - 14.0) / 13.0
            nz_sq = max(0.0, 1.0 - nx * nx - 0.35 * ny * ny)
            nz = math.sqrt(nz_sq)
            norm_len = math.sqrt(nx * nx + (0.45 * ny) ** 2 + nz * nz)
            dot = (nx * lx + (0.45 * ny) * ly + nz * lz) / max(1e-6, norm_len)

            if dot > 0.78:
                shade = red[4]
            elif dot > 0.50:
                shade = red[3]
            elif dot > 0.22:
                shade = red[2]
            else:
                shade = red[1]
            put(x, y, shade)

    # Glossy upper-left ceramic/enamel strawberry highlight
    for hx, hy in [(9, 14), (10, 13), (10, 14), (11, 13), (11, 14)]:
        if (hx, hy) in body_mask:
            put(hx, hy, red[5])

    # Lid overhang contour (used for cast shadow onto upper strawberry body)
    lid_top = {
        3: 7, 4: 6, 5: 5, 6: 4, 7: 4,
        8: 3, 9: 3, 10: 3,
        11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 2,
        21: 3, 22: 3, 23: 3,
        24: 4, 25: 4, 26: 5, 27: 6, 28: 7,
    }
    lid_bottom = {
        3: 9, 4: 10, 5: 10, 6: 9,
        7: 10, 8: 11, 9: 12, 10: 12, 11: 11, 12: 10,
        13: 11, 14: 12, 15: 13, 16: 13, 17: 12, 18: 11, 19: 10,
        20: 11, 21: 12, 22: 12, 23: 11, 24: 10,
        25: 9, 26: 10, 27: 10, 28: 9,
    }

    # Subtle cast shadow directly under the overhanging leafy lid
    for x in range(4, 28):
        sy = lid_bottom[x] + 1
        xl, xr = body_spans.get(sy, (99, -1))
        if xl < x < xr:
            put(x, sy, red[2] if x <= 11 else red[1])

    # Staggered yellow strawberry seeds with gentle 1-shade berry dimples above each seed
    seeds = [
        (6, 12, yellow[5], red[2]),
        (25, 12, yellow[3], red[1]),
        (8, 15, yellow[5], red[3]),
        (13, 16, yellow[5], red[2]),
        (18, 16, yellow[4], red[1]),
        (23, 15, yellow[3], red[1]),
        (10, 18, yellow[5], red[2]),
        (16, 19, yellow[4], red[1]),
        (21, 18, yellow[3], red[0]),
        (12, 21, yellow[4], red[2]),
        (19, 21, yellow[3], red[1]),
    ]
    for sx, sy, seed_col, dimple_col in seeds:
        put(sx, sy, seed_col)
        if sy - 1 > lid_bottom.get(sx, 0) + 1:
            put(sx, sy - 1, dimple_col)

    # 4. Sculpted green leafy lid covering the 3/4 top plane (y = 2..13, x = 3..28)
    lid_mask = {
        (x, y)
        for x in range(3, 29)
        for y in range(lid_top[x], lid_bottom[x] + 1)
    }
    for x, y in lid_mask:
        is_outline = (
            (x - 1, y) not in lid_mask
            or (x + 1, y) not in lid_mask
            or (x, y - 1) not in lid_mask
            or (x, y + 1) not in lid_mask
        )
        if is_outline:
            put(x, y, foliage[0])
            continue

        dx = (x - 15.5) / 12.5
        dy = (y - 6.8) / 5.5
        dome_val = -0.60 * dx - 0.42 * dy + 0.28 * (1.0 - dx * dx - 0.55 * dy * dy)

        if dome_val > 0.45:
            put(x, y, foliage[5])
        elif dome_val > 0.14:
            put(x, y, foliage[4])
        elif dome_val > -0.18:
            put(x, y, foliage[3])
        elif dome_val > -0.44:
            put(x, y, foliage[2])
        else:
            put(x, y, foliage[1])

    # Radial leaf-division creases between the 7 sculpted strawberry calyx sepals
    creases = [
        (7, 8, foliage[3]), (9, 7, foliage[3]), (11, 6, foliage[3]),
        (12, 9, foliage[2]), (13, 8, foliage[3]), (14, 7, foliage[3]),
        (19, 9, foliage[1]), (18, 8, foliage[2]), (17, 7, foliage[2]),
        (24, 8, foliage[1]), (22, 7, foliage[2]), (20, 6, foliage[2]),
        (10, 4, foliage[3]), (12, 5, foliage[3]),
        (21, 4, foliage[2]), (19, 5, foliage[2]),
    ]
    for cx_p, cy_p, col in creases:
        put(cx_p, cy_p, col)

    # Sunlit leaf-ridge highlights on each sepal lobe
    highlights = [
        (12, 3, foliage[6]), (11, 4, foliage[6]), (9, 5, foliage[6]),
        (5, 7, foliage[6]), (6, 7, foliage[6]), (7, 6, foliage[6]),
        (9, 9, foliage[6]), (9, 10, foliage[6]), (10, 8, foliage[6]), (10, 9, foliage[6]),
        (10, 10, foliage[5]), (9, 11, foliage[5]),
        (15, 8, foliage[6]), (15, 9, foliage[5]), (15, 10, foliage[5]), (15, 11, foliage[5]),
        (16, 10, foliage[4]), (16, 11, foliage[4]), (15, 12, foliage[4]), (16, 12, foliage[3]),
        (21, 9, foliage[4]), (21, 10, foliage[4]), (22, 10, foliage[3]), (21, 11, foliage[3]),
    ]
    for hx, hy, col in highlights:
        put(hx, hy, col)

    # Central curled strawberry stem knob / handle on top of the lid (y = 1..6)
    stem_pixels = [
        (16, 1, foliage[0]), (17, 1, foliage[0]),
        (15, 2, foliage[0]), (16, 2, foliage[6]), (17, 2, foliage[5]), (18, 2, foliage[0]),
        (14, 3, foliage[1]), (15, 3, foliage[6]), (16, 3, foliage[5]), (17, 3, foliage[3]), (18, 3, foliage[0]),
        (14, 4, foliage[2]), (15, 4, foliage[6]), (16, 4, foliage[4]), (17, 4, foliage[0]),
        (14, 5, foliage[2]), (15, 5, foliage[5]), (16, 5, foliage[3]), (17, 5, foliage[1]),
        (14, 6, foliage[3]), (15, 6, foliage[4]), (16, 6, foliage[2]), (17, 6, foliage[1]),
    ]
    for sx, sy, col in stem_pixels:
        put(sx, sy, col)

    # 5. Small green foot pedal projecting forward from the front center of the base (y = 26..29)
    # Back outline with steel lever connection at y = 26
    for x in range(13, 19):
        put(x, 26, foliage[0])
    # Top lit pedal pad face with subtle grip ridges (y = 27)
    put(12, 27, foliage[0])
    put(13, 27, foliage[6])
    put(14, 27, foliage[5])
    put(15, 27, foliage[6])
    put(16, 27, foliage[4])
    put(17, 27, foliage[5])
    put(18, 27, foliage[3])
    put(19, 27, foliage[0])
    # Front bevel thickness of pedal pad (y = 28)
    put(12, 28, foliage[0])
    put(13, 28, foliage[4])
    put(14, 28, foliage[3])
    put(15, 28, foliage[3])
    put(16, 28, foliage[2])
    put(17, 28, foliage[2])
    put(18, 28, foliage[1])
    put(19, 28, foliage[0])
    # Bottom rounded outline of pedal pad (y = 29)
    for x in range(13, 19):
        put(x, 29, foliage[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_strawberry_pedal_bin()
    if sprite.size != (32, 32):
        raise ValueError(f"Expected (32, 32), got {sprite.size}")
    validate_sprite(sprite)
    sprite.save(os.path.join(out_dir, "fa-fairy-strawberry-pedal-bin.png"))


if __name__ == "__main__":
    main()