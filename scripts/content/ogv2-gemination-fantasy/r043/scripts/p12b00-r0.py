import os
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


def hex_to_rgba(hex_code: str) -> tuple[int, int, int, int]:
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _shades in PALETTE.values():
    for _hex in _shades:
        _r, _g, _b, _ = hex_to_rgba(_hex)
        ALLOWED_RGB.add((_r, _g, _b))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_purple_carrot_fan() -> Image.Image:
    """Draw 32x16 sprite: three thick purple carrots lying side-by-side horizontally
    on a 3/4 top-down wooden board, pointed tips right, leafy green tops left."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow beneath wooden board
    draw.line([(3, 15), (30, 15)], fill=col("cedar", 0))
    draw.line([(5, 15), (28, 15)], fill=col("wood", 0))
    img.putpixel((31, 14), col("cedar", 0))

    # 2. 3/4 top-down wooden cutting/prep board (x=2..30, y=0..14)
    # Visible top plane (y=1..10) + front bevel lip (y=11) + front depth face (y=12..14)
    draw.rectangle([3, 1, 29, 10], fill=col("cedar", 5))
    draw.rectangle([26, 2, 29, 10], fill=col("cedar", 4))
    draw.line([(4, 10), (29, 10)], fill=col("cedar", 4))

    # Top-left lighting highlight on board top rim
    draw.line([(3, 1), (25, 1)], fill=col("cedar", 6))
    draw.line([(3, 1), (3, 7)], fill=col("cedar", 6))

    # Subtle horizontal wood plank grain lines on top surface
    draw.line([(23, 2), (28, 2)], fill=col("cedar", 4))
    draw.line([(18, 4), (27, 4)], fill=col("cedar", 4))
    draw.line([(16, 8), (28, 8)], fill=col("cedar", 4))

    # Front top-to-front bevel highlight ridge (y=11)
    draw.line([(3, 11), (24, 11)], fill=col("cedar", 6))
    draw.line([(25, 11), (29, 11)], fill=col("cedar", 5))

    # Front vertical thickness face (y=12..13) shaded top-left to bottom-right
    draw.rectangle([3, 12, 18, 12], fill=col("cedar", 3))
    draw.rectangle([19, 12, 29, 12], fill=col("cedar", 2))
    draw.rectangle([3, 13, 15, 13], fill=col("cedar", 2))
    draw.rectangle([16, 13, 29, 13], fill=col("cedar", 1))

    # Butcher-block end-grain vertical joints on front face
    img.putpixel((8, 12), col("cedar", 2))
    img.putpixel((8, 13), col("cedar", 1))
    img.putpixel((14, 12), col("cedar", 4))
    img.putpixel((15, 12), col("cedar", 2))
    img.putpixel((22, 12), col("cedar", 1))
    img.putpixel((23, 12), col("cedar", 3))

    # Board outline using darkest shades of cedar ramp
    draw.line([(3, 0), (29, 0)], fill=col("cedar", 1))
    draw.line([(2, 1), (2, 11)], fill=col("cedar", 1))
    draw.line([(2, 12), (2, 13)], fill=col("cedar", 0))
    draw.line([(30, 1), (30, 13)], fill=col("cedar", 0))
    draw.line([(3, 14), (29, 14)], fill=col("cedar", 0))

    # 3. Cast shadows from carrots and greens onto the wooden board
    draw.line([(16, 4), (21, 4)], fill=col("cedar", 2))
    draw.line([(22, 4), (24, 4)], fill=col("cedar", 3))
    draw.line([(24, 3), (26, 3)], fill=col("cedar", 3))

    draw.line([(19, 8), (23, 8)], fill=col("cedar", 2))
    draw.line([(24, 8), (25, 8)], fill=col("cedar", 3))
    draw.line([(24, 7), (27, 7)], fill=col("cedar", 3))

    draw.line([(10, 13), (18, 13)], fill=col("cedar", 1))
    draw.line([(19, 12), (23, 12)], fill=col("cedar", 2))
    draw.line([(24, 11), (26, 11)], fill=col("cedar", 3))

    draw.line([(8, 4), (9, 4)], fill=col("cedar", 2))
    draw.line([(8, 8), (9, 8)], fill=col("cedar", 2))
    draw.line([(4, 12), (9, 12)], fill=col("cedar", 2))

    # Purple carrot palette shorthand (darkest purple outline -> bright cylindrical glint)
    p_out_bot = col("ink", 1)       # #2b203f deepest purple-violet
    p_out_top = col("pink", 0)      # #3c1c38 dark plum outline
    p_dark_v = col("ink", 2)        # #3d2f52 royal violet shadow
    p_stone_v = col("stone", 1)     # #4a3a52 cool violet bounce shade
    p_plum = col("rooftile", 1)     # #562945 rich aubergine lower shade & root ridges
    p_mid = col("pink", 1)          # #6a3050 saturated purple midtone
    p_lit = col("pink", 2)          # #984c6a lit upper purple plane
    p_hi = col("pink", 3)           # #c47088 top-left cylindrical highlight
    p_spec = col("pink", 4)         # #e09aa8 crisp crown specular glint

    # 4A. Back purple carrot (Carrot 1: x=9..27, y=0..4 tapering right to y=2)
    img.putpixel((9, 1), p_out_top)
    img.putpixel((9, 2), p_plum)
    img.putpixel((9, 3), p_out_bot)

    # Plump 5px shoulder & upper body (x=10..15, y=0..4)
    draw.line([(10, 0), (15, 0)], fill=p_out_top)
    draw.line([(10, 1), (15, 1)], fill=p_lit)
    img.putpixel((11, 1), p_spec)
    img.putpixel((12, 1), p_hi)
    img.putpixel((13, 1), p_hi)
    draw.line([(10, 2), (11, 2)], fill=p_lit)
    draw.line([(12, 2), (15, 2)], fill=p_mid)
    img.putpixel((13, 2), p_plum)  # root-ridge crease
    draw.line([(10, 3), (12, 3)], fill=p_plum)
    img.putpixel((13, 3), p_stone_v)
    draw.line([(14, 3), (15, 3)], fill=p_dark_v)
    draw.line([(10, 4), (15, 4)], fill=p_out_bot)

    # 4px taper (x=16..19, y=0..3)
    draw.line([(16, 0), (19, 0)], fill=p_out_top)
    draw.line([(16, 1), (18, 1)], fill=p_lit)
    img.putpixel((19, 1), p_mid)
    draw.line([(16, 2), (17, 2)], fill=p_mid)
    img.putpixel((18, 2), p_plum)  # root-ridge crease
    img.putpixel((19, 2), p_dark_v)
    draw.line([(16, 3), (19, 3)], fill=p_out_bot)

    # 3px taper (x=20..23, y=1..3)
    draw.line([(20, 1), (23, 1)], fill=p_out_top)
    img.putpixel((20, 2), p_lit)
    draw.line([(21, 2), (22, 2)], fill=p_mid)
    img.putpixel((23, 2), p_plum)
    draw.line([(20, 3), (23, 3)], fill=p_out_bot)

    # 2px -> 1px pointed tip (x=24..27)
    draw.line([(24, 1), (25, 1)], fill=p_out_top)
    img.putpixel((24, 2), p_plum)
    img.putpixel((25, 2), p_out_bot)
    img.putpixel((26, 2), p_plum)
    img.putpixel((27, 2), p_out_bot)

    # 4B. Middle purple carrot (Carrot 2: x=10..28, y=4..8 tapering right to y=6)
    img.putpixel((10, 5), p_out_top)
    img.putpixel((10, 6), p_plum)
    img.putpixel((10, 7), p_out_bot)

    # Plump 5px shoulder & upper body (x=11..15, y=4..8)
    draw.line([(11, 4), (15, 4)], fill=p_out_bot)
    draw.line([(11, 5), (15, 5)], fill=p_lit)
    img.putpixel((12, 5), p_spec)
    img.putpixel((13, 5), p_hi)
    img.putpixel((14, 5), p_hi)
    draw.line([(11, 6), (12, 6)], fill=p_lit)
    draw.line([(13, 6), (15, 6)], fill=p_mid)
    img.putpixel((14, 6), p_plum)  # root-ridge crease
    draw.line([(11, 7), (13, 7)], fill=p_plum)
    img.putpixel((14, 7), p_stone_v)
    img.putpixel((15, 7), p_dark_v)
    draw.line([(11, 8), (15, 8)], fill=p_out_bot)

    # 4px taper (x=16..18, y=5..8)
    draw.line([(16, 5), (18, 5)], fill=p_out_top)
    draw.line([(16, 6), (17, 6)], fill=p_lit)
    img.putpixel((18, 6), p_mid)
    img.putpixel((16, 7), p_mid)
    img.putpixel((17, 7), p_plum)  # root-ridge crease
    img.putpixel((18, 7), p_dark_v)
    draw.line([(16, 8), (18, 8)], fill=p_out_bot)

    # 3px taper (x=19..23, y=5..7)
    draw.line([(19, 5), (23, 5)], fill=p_out_top)
    draw.line([(19, 6), (20, 6)], fill=p_lit)
    draw.line([(21, 6), (22, 6)], fill=p_mid)
    img.putpixel((23, 6), p_plum)
    draw.line([(19, 7), (23, 7)], fill=p_out_bot)

    # 2px -> 1px pointed tip (x=24..28)
    draw.line([(24, 5), (26, 5)], fill=p_out_top)
    img.putpixel((24, 6), p_mid)
    img.putpixel((25, 6), p_plum)
    img.putpixel((26, 6), p_out_bot)
    img.putpixel((27, 6), p_plum)
    img.putpixel((28, 6), p_out_bot)

    # 4C. Front purple carrot (Carrot 3: x=9..27, y=8..12 tapering right to y=10)
    img.putpixel((9, 9), p_out_top)
    img.putpixel((9, 10), p_plum)
    img.putpixel((9, 11), p_out_bot)

    # Plump 5px shoulder & upper body (x=10..14, y=8..12)
    img.putpixel((10, 8), p_out_top)
    draw.line([(11, 8), (14, 8)], fill=p_out_bot)
    draw.line([(10, 9), (14, 9)], fill=p_lit)
    img.putpixel((11, 9), p_spec)
    img.putpixel((12, 9), p_hi)
    img.putpixel((13, 9), p_hi)
    draw.line([(10, 10), (11, 10)], fill=p_lit)
    draw.line([(12, 10), (14, 10)], fill=p_mid)
    img.putpixel((13, 10), p_plum)  # root-ridge crease
    draw.line([(10, 11), (12, 11)], fill=p_plum)
    img.putpixel((13, 11), p_stone_v)
    img.putpixel((14, 11), p_dark_v)
    draw.line([(10, 12), (14, 12)], fill=p_out_bot)

    # 4px taper (x=15..18, y=9..12)
    draw.line([(15, 9), (18, 9)], fill=p_out_top)
    draw.line([(15, 10), (17, 10)], fill=p_lit)
    img.putpixel((18, 10), p_mid)
    draw.line([(15, 11), (16, 11)], fill=p_mid)
    img.putpixel((17, 11), p_plum)  # root-ridge crease
    img.putpixel((18, 11), p_dark_v)
    draw.line([(15, 12), (18, 12)], fill=p_out_bot)

    # 3px taper (x=19..23, y=9..11)
    draw.line([(19, 9), (23, 9)], fill=p_out_top)
    img.putpixel((19, 10), p_lit)
    draw.line([(20, 10), (22, 10)], fill=p_mid)
    img.putpixel((23, 10), p_plum)
    draw.line([(19, 11), (23, 11)], fill=p_out_bot)

    # 2px -> 1px pointed tip (x=24..27)
    draw.line([(24, 9), (25, 9)], fill=p_out_top)
    img.putpixel((24, 10), p_plum)
    img.putpixel((25, 10), p_out_bot)
    img.putpixel((26, 10), p_plum)
    img.putpixel((27, 10), p_out_bot)

    # 5. Three bushy, ruffled leafy green carrot tops on the left (x=0..10, y=0..12)
    f0 = col("foliage", 0)
    f1 = col("foliage", 1)
    f2 = col("foliage", 2)
    f3 = col("foliage", 3)
    f4 = col("foliage", 4)
    f5 = col("foliage", 5)
    f6 = col("foliage", 6)

    leaf_pixels = [
        # Bunch 1 (attached to Carrot 1 crown at x=9, y=2)
        (3, 0, f1), (4, 0, f1), (5, 0, f1),
        (2, 1, f1), (3, 1, f6), (4, 1, f5), (5, 1, f4), (6, 1, f1), (7, 1, f1), (8, 1, f1),
        (1, 2, f1), (2, 2, f5), (3, 2, f6), (4, 2, f4), (5, 2, f3), (6, 2, f5), (7, 2, f4), (8, 2, f3), (9, 2, f2),
        (2, 3, f1), (3, 3, f4), (4, 3, f3), (5, 3, f2), (6, 3, f3), (7, 3, f2), (8, 3, f0),
        (3, 4, f0), (4, 4, f0), (5, 4, f0), (6, 4, f1), (7, 4, f0),

        # Bunch 2 (attached to Carrot 2 crown at x=10, y=6)
        (1, 5, f1), (2, 5, f1), (3, 5, f6), (4, 5, f5), (5, 5, f4), (6, 5, f5), (7, 5, f3), (8, 5, f1), (9, 5, f1),
        (0, 6, f1), (1, 6, f5), (2, 6, f6), (3, 6, f4), (4, 6, f3), (5, 6, f5), (6, 6, f4), (7, 6, f3), (8, 6, f4), (9, 6, f3), (10, 6, f2),
        (1, 7, f1), (2, 7, f4), (3, 7, f3), (4, 7, f2), (5, 7, f3), (6, 7, f2), (7, 7, f3), (8, 7, f2), (9, 7, f0),
        (2, 8, f0), (3, 8, f0), (4, 8, f0), (5, 8, f1), (6, 8, f0), (7, 8, f0), (8, 8, f0),

        # Bunch 3 (attached to Carrot 3 crown at x=9, y=10)
        (2, 9, f1), (3, 9, f6), (4, 9, f5), (5, 9, f4), (6, 9, f5), (7, 9, f3), (8, 9, f1),
        (1, 10, f1), (2, 10, f5), (3, 10, f6), (4, 10, f4), (5, 10, f3), (6, 10, f4), (7, 10, f3), (8, 10, f3), (9, 10, f2),
        (2, 11, f1), (3, 11, f4), (4, 11, f3), (5, 11, f2), (6, 11, f3), (7, 11, f2), (8, 11, f0),
        (3, 12, f0), (4, 12, f0), (5, 12, f0), (6, 12, f0), (7, 12, f0),
    ]
    for lx, ly, lcol in leaf_pixels:
        img.putpixel((lx, ly), lcol)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-purple-carrot-fan"
    sprite = draw_purple_carrot_fan()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()