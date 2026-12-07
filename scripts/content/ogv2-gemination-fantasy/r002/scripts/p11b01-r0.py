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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            valid.add(rgba[:3])
    return valid


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def draw_nesting_mess_kit() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft contact shadow beneath the curved base (opaque dark ramp pixels)
    img.putpixel((3, 14), c("asphalt", 2))
    img.putpixel((12, 14), c("asphalt", 1))
    img.putpixel((5, 15), c("asphalt", 2))
    draw.line([(6, 15), (10, 15)], fill=c("asphalt", 1))
    img.putpixel((11, 15), c("asphalt", 2))

    # 2. Oval mess tin outer silhouette & silver body base (y = 3..14, x = 1..14)
    draw.line([(4, 3), (11, 3)], fill=c("steel", 0))
    draw.rectangle([2, 4, 13, 13], fill=c("steel", 0))
    draw.rectangle([1, 5, 14, 12], fill=c("steel", 0))
    draw.line([(4, 14), (11, 14)], fill=c("steel", 0))

    # Side bail ears/lugs where the wire handle hinges to the mess tin (y = 4..6)
    draw.line([(0, 4), (0, 6)], fill=c("steel", 0))
    draw.line([(15, 4), (15, 6)], fill=c("steel", 0))
    img.putpixel((1, 5), c("steel", 4))
    img.putpixel((14, 5), c("steel", 2))

    # 3. Wire bail handle arcing cleanly over the top (y = 0..4) with air gap at y = 2..3
    draw.line([(5, 0), (10, 0)], fill=c("steel", 0))
    draw.line([(3, 1), (4, 1)], fill=c("steel", 0))
    draw.line([(11, 1), (12, 1)], fill=c("steel", 0))
    img.putpixel((2, 2), c("steel", 0))
    img.putpixel((13, 2), c("steel", 0))
    img.putpixel((1, 3), c("steel", 0))
    img.putpixel((14, 3), c("steel", 0))

    # Sleek 1px metallic wire core shaded from top-left to right
    wire_top = [
        c("steel", 6),
        c("steel", 6),
        c("steel", 5),
        c("steel", 5),
        c("steel", 4),
        c("steel", 3),
    ]
    for i, col in enumerate(wire_top):
        img.putpixel((5 + i, 1), col)
    img.putpixel((3, 2), c("steel", 5))
    img.putpixel((4, 2), c("steel", 6))
    img.putpixel((11, 2), c("steel", 4))
    img.putpixel((12, 2), c("steel", 3))
    img.putpixel((2, 3), c("steel", 5))
    img.putpixel((13, 3), c("steel", 3))
    img.putpixel((1, 4), c("steel", 5))
    img.putpixel((14, 4), c("steel", 3))

    # 4. Mess tin curved silver front wall (y = 10..13) with top-left cylinder lighting
    cyl_cols = {
        2: c("steel", 3),
        3: c("steel", 5),
        4: c("steel", 6),
        5: c("steel", 6),
        6: c("steel", 5),
        7: c("steel", 4),
        8: c("steel", 4),
        9: c("steel", 3),
        10: c("steel", 3),
        11: c("steel", 3),
        12: c("steel", 2),
        13: c("steel", 1),
    }
    for x in range(2, 14):
        for y in range(10, 13):
            img.putpixel((x, y), cyl_cols[x])
    for x in range(4, 12):
        img.putpixel((x, 13), cyl_cols[x])

    # Subtle lip shadow under the rolled front rim & folded wire clasp hooked on front
    img.putpixel((5, 11), c("steel", 5))
    img.putpixel((10, 11), c("steel", 1))
    img.putpixel((6, 12), c("steel", 1))
    img.putpixel((7, 12), c("coolwhite", 5))
    img.putpixel((8, 12), c("steel", 6))
    img.putpixel((9, 12), c("steel", 5))
    img.putpixel((10, 12), c("steel", 1))
    for x in (7, 8, 9):
        img.putpixel((x, 13), c("steel", 2))
    img.putpixel((11, 13), c("steel", 2))

    # 5. Open oval mess tin rim & dark hollow interior (5 rows of opening: y = 5..9)
    # Back silver rim (y = 4)
    back_rim = [
        c("steel", 4),
        c("steel", 5),
        c("steel", 5),
        c("steel", 4),
        c("steel", 4),
        c("steel", 4),
        c("steel", 3),
        c("steel", 3),
    ]
    for i, col in enumerate(back_rim):
        img.putpixel((4 + i, 4), col)

    # Left & right curved silver oval rims (y = 5..9)
    img.putpixel((2, 5), c("steel", 5))
    img.putpixel((3, 5), c("steel", 5))
    img.putpixel((12, 5), c("steel", 4))
    img.putpixel((13, 5), c("steel", 3))

    for y in (6, 7):
        img.putpixel((2, y), c("steel", 6))
        img.putpixel((13, y), c("steel", 4))
    img.putpixel((2, 8), c("steel", 5))
    img.putpixel((13, 8), c("steel", 3))

    img.putpixel((2, 9), c("steel", 5))
    img.putpixel((3, 9), c("steel", 6))
    img.putpixel((12, 9), c("steel", 4))
    img.putpixel((13, 9), c("steel", 3))

    # Rolled front silver oval rim across center (y = 10, x = 4..11)
    front_rim = [
        c("steel", 6),
        c("coolwhite", 5),
        c("coolwhite", 5),
        c("steel", 6),
        c("steel", 6),
        c("steel", 5),
        c("steel", 5),
        c("steel", 4),
    ]
    for i, col in enumerate(front_rim):
        img.putpixel((4 + i, 10), col)

    # Dark hollow interior of the open oval mess tin (y = 5..9)
    draw.rectangle([4, 5, 11, 9], fill=c("steel", 0))
    draw.rectangle([3, 6, 12, 8], fill=c("steel", 0))
    img.putpixel((4, 6), c("steel", 1))
    img.putpixel((11, 5), c("steel", 1))
    for y in (6, 7, 8):
        img.putpixel((12, y), c("steel", 1))

    # 6. Nested blue enamel cup inside the open oval mess tin (x = 5..10, y = 5..9)
    # Dark outer separation of cup inside the tin cavity
    for x in (5, 10):
        img.putpixel((x, 5), c("blue", 0))
    for y in (7, 8):
        img.putpixel((4, y), c("blue", 0))
    for y in (6, 7, 8):
        img.putpixel((11, y), c("blue", 0))
    img.putpixel((4, 9), c("blue", 0))
    img.putpixel((11, 9), c("blue", 0))

    # Blue enamel cup cylindrical body nestled behind the tin's front rim (y = 8..9)
    img.putpixel((5, 8), c("blue", 3))
    img.putpixel((10, 8), c("blue", 2))
    cup_body_row9 = [
        c("blue", 2),
        c("blue", 3),
        c("blue", 4),
        c("blue", 3),
        c("blue", 2),
        c("blue", 1),
    ]
    for i, col in enumerate(cup_body_row9):
        img.putpixel((5 + i, 9), col)

    # Blue cup round enamel rim (ellipse at x = 5..10, y = 5..8)
    img.putpixel((6, 5), c("blue", 4))
    img.putpixel((7, 5), c("blue", 5))
    img.putpixel((8, 5), c("blue", 4))
    img.putpixel((9, 5), c("blue", 3))

    img.putpixel((5, 6), c("blue", 5))
    img.putpixel((5, 7), c("blue", 5))
    img.putpixel((10, 6), c("blue", 4))
    img.putpixel((10, 7), c("blue", 3))

    img.putpixel((6, 8), c("blue", 5))
    img.putpixel((7, 8), c("coolwhite", 4))
    img.putpixel((8, 8), c("blue", 5))
    img.putpixel((9, 8), c("blue", 4))

    # Dark hollow inside of the blue enamel cup (x = 6..9, y = 6..7)
    img.putpixel((6, 6), c("navy", 0))
    img.putpixel((7, 6), c("navy", 0))
    img.putpixel((8, 6), c("blue", 0))
    img.putpixel((9, 6), c("blue", 0))

    img.putpixel((6, 7), c("navy", 0))
    img.putpixel((7, 7), c("blue", 0))
    img.putpixel((8, 7), c("blue", 0))
    img.putpixel((9, 7), c("blue", 1))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    valid_rgbs = build_valid_rgb_set()

    sprite = draw_nesting_mess_kit()
    validate_sprite(sprite, (16, 16), valid_rgbs)
    sprite.save(os.path.join(out_dir, "fa-nesting-mess-kit.png"), format="PNG")


if __name__ == "__main__":
    main()