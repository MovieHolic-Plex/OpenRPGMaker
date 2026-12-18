import math
import os
import pathlib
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
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_wavy_ribbon(
    img: Image.Image,
    spans: list[tuple[int, int, int]],
    shades: tuple[
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
    ],
    crest_xs: set[int],
) -> None:
    s_out, s_front, s_mid, s_lit, s_hi = shades
    n = len(spans)
    for i, (x, y0, y1) in enumerate(spans):
        h = y1 - y0 + 1
        is_end = i == 0 or i == n - 1
        is_crest = x in crest_xs
        if h <= 1 or is_end and h == 1:
            put(img, x, y0, s_out)
        elif h == 2:
            put(img, x, y0, s_out)
            put(img, x, y1, s_out)
        elif h == 3:
            put(img, x, y0, s_out)
            put(img, x, y0 + 1, s_front if is_end else (s_lit if is_crest else s_mid))
            put(img, x, y0 + 2, s_out)
        elif h == 4:
            put(img, x, y0, s_out)
            put(img, x, y0 + 1, s_mid if is_end else (s_hi if is_crest else s_lit))
            ruffle = s_mid if (x + y1) % 3 == 0 else s_front
            put(img, x, y0 + 2, s_front if is_end else ruffle)
            put(img, x, y0 + 3, s_out)
        else:
            put(img, x, y0, s_out)
            put(img, x, y0 + 1, s_hi if is_crest else s_lit)
            for yy in range(y0 + 2, y1 - 1):
                put(img, x, yy, s_lit if is_crest else s_mid)
            put(img, x, y1 - 1, s_front)
            put(img, x, y1, s_out)


def draw_bladder_4x4(
    img: Image.Image,
    x: int,
    y: int,
    shades: tuple[
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
    ],
) -> None:
    s_out, s_front, s_mid, s_lit, s_hi = shades
    put(img, x + 1, y, s_mid)
    put(img, x + 2, y, s_front)
    put(img, x, y + 1, s_mid)
    put(img, x + 1, y + 1, s_hi)
    put(img, x + 2, y + 1, s_lit)
    put(img, x + 3, y + 1, s_out)
    put(img, x, y + 2, s_front)
    put(img, x + 1, y + 2, s_mid)
    put(img, x + 2, y + 2, s_front)
    put(img, x + 3, y + 2, s_out)
    put(img, x + 1, y + 3, s_out)
    put(img, x + 2, y + 3, s_out)


def draw_bladder_3x3(
    img: Image.Image,
    x: int,
    y: int,
    shades: tuple[
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
        tuple[int, int, int, int],
    ],
) -> None:
    s_out, s_front, s_mid, s_lit, s_hi = shades
    put(img, x, y, s_mid)
    put(img, x + 1, y, s_lit)
    put(img, x + 2, y, s_front)
    put(img, x, y + 1, s_hi)
    put(img, x + 1, y + 1, s_mid)
    put(img, x + 2, y + 1, s_out)
    put(img, x, y + 2, s_front)
    put(img, x + 1, y + 2, s_out)
    put(img, x + 2, y + 2, s_out)


def build_stranded_seaweed() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Material shade tuples (5 shades each, strictly no yellow)
    sand = (col("soil", 0), col("soil", 1), col("soil", 2), col("soil", 3), col("soil", 4))
    kelp_sea = (col("midori", 0), col("midori", 1), col("midori", 3), col("midori", 4), col("midori", 5))
    kelp_olive = (col("moss", 0), col("moss", 1), col("moss", 2), col("moss", 3), col("moss", 4))
    kelp_brown = (col("wood", 0), col("wood", 1), col("wood", 3), col("wood", 4), col("wood", 5))
    crab = (col("aka", 0), col("aka", 2), col("aka", 3), col("aka", 4), col("aka", 5))

    # 1. Wet sand bed & shoreline damp patch underneath the heap
    draw.polygon(
        [
            (3, 8), (7, 6), (15, 6), (23, 6), (28, 8),
            (29, 10), (27, 13), (22, 14), (15, 14), (9, 14), (4, 14), (2, 11),
        ],
        fill=sand[2],
    )
    # Top-left lit damp sand rim
    draw.line([(3, 8), (7, 6), (16, 6)], fill=sand[3])
    for sx, sy in [(5, 7), (8, 6), (12, 6), (3, 10), (26, 8)]:
        put(img, sx, sy, sand[4])
    # Deeper wet sand interior & irregular scalloped bottom outline
    draw.polygon(
        [(5, 9), (10, 7), (23, 8), (27, 10), (25, 13), (6, 13)],
        fill=sand[1],
    )
    for sx, sy in [(4, 14), (5, 14), (9, 14), (10, 14), (15, 14), (16, 14), (21, 14), (22, 14), (26, 13), (28, 11)]:
        put(img, sx, sy, sand[1])
    # Carve organic notches along bottom edge so sand reads as natural wet patches
    for tx, ty in [(7, 14), (13, 14), (18, 14), (25, 14)]:
        put(img, tx, ty, (0, 0, 0, 0))
    for gx, gy in [(6, 14), (11, 14), (17, 14), (24, 13), (27, 12)]:
        put(img, gx, gy, sand[2])

    # 2. Ribbon 1: Back sea-green kelp ribbon (long flat S-curve with twists & wavy edge)
    ribbon_1 = [
        (2, 5, 5), (3, 4, 6), (4, 3, 6), (5, 3, 6), (6, 2, 6),
        (7, 1, 5), (8, 1, 5), (9, 1, 4), (10, 2, 5), (11, 2, 5),
        (12, 3, 5), (13, 3, 5), (14, 2, 5), (15, 2, 6), (16, 1, 5),
        (17, 1, 5), (18, 2, 6), (19, 2, 5), (20, 2, 6), (21, 3, 6),
        (22, 3, 5), (23, 3, 6), (24, 4, 7), (25, 4, 7), (26, 4, 6),
        (27, 5, 7), (28, 5, 7), (29, 6, 6),
    ]
    draw_wavy_ribbon(img, ribbon_1, kelp_sea, crest_xs={6, 7, 8, 15, 16, 17, 25})

    # 3. Ribbon 2: Brown kelp ribbon (left curled tail + long twisting right blade)
    ribbon_2_left = [
        (1, 9, 9), (2, 8, 10), (3, 8, 11), (4, 7, 11), (5, 7, 10), (6, 7, 10),
    ]
    draw_wavy_ribbon(img, ribbon_2_left, kelp_brown, crest_xs={3, 4})

    ribbon_2_main = [
        (7, 5, 8), (8, 4, 8), (9, 4, 8), (10, 4, 7), (11, 5, 8),
        (12, 5, 9), (13, 5, 8), (14, 6, 8), (15, 6, 8), (16, 6, 9),
        (17, 7, 10), (18, 7, 10), (19, 7, 10), (20, 6, 10), (21, 6, 10),
        (22, 6, 9), (23, 6, 10), (24, 6, 10), (25, 7, 10), (26, 7, 11),
        (27, 7, 10), (28, 8, 11), (29, 8, 10), (30, 9, 9),
    ]
    draw_wavy_ribbon(img, ribbon_2_main, kelp_brown, crest_xs={8, 9, 23, 24, 27})

    # 4. Ribbon 4: Lower-left sea-green kelp blade draping toward foreground
    ribbon_4 = [
        (2, 12, 12), (3, 11, 13), (4, 10, 13), (5, 9, 13),
        (6, 9, 12), (7, 9, 12), (8, 9, 11),
    ]
    draw_wavy_ribbon(img, ribbon_4, kelp_sea, crest_xs={4, 5})

    # 5. Ribbon 3: Mid-upper olive kelp ribbon weaving over Ribbon 2
    ribbon_3 = [
        (8, 7, 9), (9, 7, 10), (10, 6, 10), (11, 6, 10), (12, 6, 9),
        (13, 6, 10), (14, 5, 9), (15, 5, 9), (16, 5, 8), (17, 4, 8),
        (18, 4, 8), (19, 5, 8), (20, 5, 7), (21, 5, 7), (22, 5, 8),
        (23, 6, 9), (24, 7, 10), (25, 8, 11), (26, 9, 11), (27, 10, 10),
    ]
    draw_wavy_ribbon(img, ribbon_3, kelp_olive, crest_xs={14, 15, 17, 18})

    # Re-overlap brown Ribbon 2 across x=8..11 so brown & olive blades genuinely interlock
    draw_wavy_ribbon(
        img,
        [(7, 5, 8), (8, 4, 8), (9, 4, 8), (10, 4, 7), (11, 5, 8)],
        kelp_brown,
        crest_xs={8, 9},
    )

    # 6. Ribbon 5: Foreground ruffled olive kelp ribbon lying across wet sand
    ribbon_5 = [
        (6, 10, 12), (7, 9, 12), (8, 9, 13), (9, 9, 13), (10, 9, 12),
        (11, 9, 13), (12, 9, 13), (13, 10, 13), (14, 9, 12), (15, 9, 13),
        (16, 10, 13), (17, 10, 12), (18, 10, 13), (19, 11, 12), (20, 11, 11),
    ]
    draw_wavy_ribbon(img, ribbon_5, kelp_olive, crest_xs={8, 9, 11, 15})

    # 7. Knotted brown holdfast anchoring the left tangle
    w0, w1, w3, w4, w5 = kelp_brown
    holdfast_pixels = [
        (5, 5, w0), (6, 5, w1), (7, 5, w0),
        (4, 6, w0), (5, 6, w4), (6, 6, w5), (7, 6, w3), (8, 6, w0),
        (4, 7, w1), (5, 7, w3), (6, 7, w1), (7, 7, w4), (8, 7, w1),
        (4, 8, w0), (5, 8, w1), (6, 8, w3), (7, 8, w1), (8, 8, w0),
        (5, 9, w0), (7, 9, w0),
    ]
    for hx, hy, hc in holdfast_pixels:
        put(img, hx, hy, hc)

    # 8. Round glossy air bladders (pneumatocysts) attached along the stipes
    draw_bladder_4x4(img, 9, 2, kelp_olive)
    draw_bladder_4x4(img, 13, 7, kelp_brown)
    draw_bladder_4x4(img, 21, 2, kelp_sea)
    draw_bladder_3x3(img, 6, 10, kelp_olive)

    # 9. Small reddish-coral crab shell nestled on the lower-right wet sand
    c0, c2, c3, c4, c5 = crab
    crab_pixels = [
        # Top edge of carapace
        (20, 9, c0), (21, 9, c3), (22, 9, c2), (23, 9, c0),
        # Domed 3/4 top plane of carapace (top-left lit)
        (19, 10, c2), (20, 10, c5), (21, 10, c5), (22, 10, c4), (23, 10, c3), (24, 10, c0),
        # Lateral spines, front slope, and tiny broken leg fragment
        (18, 11, c0), (19, 11, c4), (20, 11, c4), (21, 11, c3), (22, 11, c2), (23, 11, c2), (24, 11, c0), (25, 11, c0),
        # Scalloped front rim with eye-socket notch
        (19, 12, c0), (20, 12, c2), (21, 12, c0), (22, 12, c2), (23, 12, c0), (24, 12, c0),
    ]
    for cx, cy, cc in crab_pixels:
        put(img, cx, cy, cc)

    # 10. Crisp contact shadow directly beneath foreground kelp edges & crab shell
    contact_shadow_coords = [
        (2, 13), (3, 14), (4, 14), (5, 14),
        (8, 14), (9, 14), (10, 13), (11, 14), (12, 14),
        (14, 13), (15, 14), (16, 14), (17, 13),
        (19, 13), (20, 13), (21, 13), (22, 13), (23, 13), (24, 13),
        (25, 12), (26, 12), (27, 11), (28, 12), (29, 11),
    ]
    for sx, sy in contact_shadow_coords:
        put(img, sx, sy, sand[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hex_str in shades:
            r, g, b, _ = hex_to_rgba(hex_str)
            allowed_rgb.add((r, g, b))

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color ({r}, {g}, {b}) at ({x}, {y}) is not in PALETTE")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-pirate-stranded-seaweed"
    sprite = build_stranded_seaweed()
    validate_sprite(sprite, (32, 16))

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()