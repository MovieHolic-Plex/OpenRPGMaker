import math
import os
import random
import sys
from pathlib import Path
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


def draw_bow(img: Image.Image, cx: int, cy: int) -> None:
    # Soft ground contact shadow beneath the 3D bow loops
    for dx in (-2, -1, 1, 2):
        shadow_c = col("foliage", 0) if (cx + dx) % 2 == 0 else col("ink", 0)
        put(img, cx + dx, cy + 3, shadow_c)

    # Outline in darkest shade of yellow ramp
    o = col("yellow", 0)
    for dx in (-2, -1, 1, 2):
        put(img, cx + dx, cy - 2, o)
        put(img, cx + dx, cy + 2, o)
    for dx in (-3, 0, 3):
        put(img, cx + dx, cy - 1, o)
        put(img, cx + dx, cy + 1, o)
    put(img, cx - 3, cy, o)
    put(img, cx + 3, cy, o)

    # Left ribbon loop (top-left lit plane + front shaded face)
    put(img, cx - 2, cy - 1, col("yellow", 5))
    put(img, cx - 1, cy - 1, col("yellow", 4))
    put(img, cx - 2, cy, col("yellow", 4))
    put(img, cx - 1, cy, col("yellow", 2))
    put(img, cx - 2, cy + 1, col("yellow", 3))
    put(img, cx - 1, cy + 1, col("yellow", 1))

    # Central ribbon knot
    put(img, cx, cy, col("yellow", 5))

    # Right ribbon loop (shaded slightly away from top-left light + front face)
    put(img, cx + 1, cy - 1, col("yellow", 4))
    put(img, cx + 2, cy - 1, col("yellow", 3))
    put(img, cx + 1, cy, col("yellow", 2))
    put(img, cx + 2, cy, col("yellow", 3))
    put(img, cx + 1, cy + 1, col("yellow", 1))
    put(img, cx + 2, cy + 1, col("yellow", 1))


def draw_maple_leaf_kite() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # 1. Curled tail string trailing away from the kite stem across the grass
    string_pts = [
        # Segment 1: from kite stem base down-left into Bow #1 at (11, 24)
        (14, 19), (13, 20), (12, 21), (11, 22), (11, 23),
        # Segment 2: arching smoothly from Bow #1 into Bow #2 at (22, 26)
        (14, 25), (15, 26), (16, 27), (17, 27), (18, 27), (19, 26),
        # Segment 3: curling out and looping at the tail tip on the right
        (25, 26), (26, 26), (27, 25), (28, 24), (29, 23), (29, 22), (28, 21), (27, 21),
    ]
    string_set = set(string_pts)

    # Subtle ground contact shadow beneath the lowest sweep of the string
    for sx, sy in ((16, 29), (17, 29), (18, 29), (26, 28), (27, 27)):
        put(img, sx, sy, col("foliage", 0))

    # String outline in darkest shade of white ramp
    for sx, sy in string_pts:
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in string_set:
                put(img, nx, ny, col("white", 0))

    # String core shaded with top-left light
    shaded_turn = {(17, 27), (18, 27), (26, 26), (29, 23)}
    bright_turn = {(14, 19), (13, 20), (12, 21), (27, 21), (28, 21)}
    for sx, sy in string_pts:
        if (sx, sy) in bright_turn:
            put(img, sx, sy, col("white", 6))
        elif (sx, sy) in shaded_turn:
            put(img, sx, sy, col("white", 3))
        else:
            put(img, sx, sy, col("white", 5))

    # 2. Two crisp 3D ribbon bows along the curled tail
    draw_bow(img, 11, 24)
    draw_bow(img, 22, 26)

    # 3. Foreshortened 5-lobed broad red maple-leaf kite top plane (centered at x=14)
    row_spans: dict[int, list[int]] = {
        1: [14],
        2: list(range(13, 16)),
        3: list(range(12, 17)),
        4: list(range(11, 18)),
        5: list(range(10, 19)),
        6: list(range(1, 5)) + list(range(11, 18)) + list(range(24, 28)),
        7: list(range(2, 8)) + list(range(12, 17)) + list(range(21, 27)),
        8: list(range(3, 10)) + list(range(12, 17)) + list(range(19, 26)),
        9: list(range(4, 11)) + list(range(12, 17)) + list(range(18, 25)),
        10: list(range(6, 23)),
        11: list(range(8, 21)),
        12: list(range(10, 19)),
        13: list(range(7, 22)),
        14: list(range(4, 25)),
        15: list(range(2, 12)) + list(range(13, 16)) + list(range(17, 27)),
        16: list(range(3, 10)) + list(range(13, 16)) + list(range(19, 26)),
    }

    top_mask: set[tuple[int, int]] = set()
    for y, xs in row_spans.items():
        for x in xs:
            top_mask.add((x, y))

    # 3/4 perspective front thickness rim & soft ground contact shadow under bottom lobes
    for x in range(3, 26):
        for y in range(6, 18):
            if (x, y) not in top_mask and (x, y - 1) in top_mask:
                if y >= 16:
                    if (4 <= x <= 9) or (19 <= x <= 24) or x == 14:
                        put(img, x, y, col("red", 1))
                        put(img, x, y + 1, col("maple", 0))
                        if x != 14:
                            sh = col("foliage", 0) if x % 2 == 0 else col("ink", 0)
                            put(img, x, y + 2, sh)
                    else:
                        put(img, x, y, col("maple", 0))
                else:
                    # Subtle front under-lip on upper lobes while keeping side notches wide open
                    put(img, x, y, col("maple", 0))

    # Render top plane of the maple-leaf kite with top-left lighting & domed tension volume
    for x, y in sorted(top_mask):
        neighbors_in = sum(
            1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if (nx, ny) in top_mask
        )
        if neighbors_in < 4:
            # Perimeter outline using darkest shades of red/maple ramp
            if (x + y) <= 21 and x <= 15:
                put(img, x, y, col("red", 0))
            else:
                put(img, x, y, col("maple", 0))
        else:
            nx = (x - 14.0) / 13.0
            ny = (y - 10.0) / 8.0
            lit = -0.55 * nx - 0.50 * ny - 0.22 * (nx * nx + ny * ny)
            if lit > 0.26:
                put(img, x, y, col("red", 4))
            elif lit > -0.14:
                put(img, x, y, col("red", 3))
            elif lit > -0.46:
                put(img, x, y, col("red", 2))
            else:
                put(img, x, y, col("red", 1))

    # Crisp top-left paper sheen highlights along upper-left lobe ridges
    highlights = [
        (14, 2), (13, 3), (12, 4), (11, 5),
        (3, 7), (4, 7), (4, 8), (5, 8),
        (5, 14), (6, 14),
    ]
    for hx, hy in highlights:
        if (hx, hy) in top_mask:
            put(img, hx, hy, col("red", 5))

    # Subtle taut kite-paper tension creases radiating toward the lower two lobes
    for cx, cy in ((11, 12), (9, 13), (7, 14)):
        put(img, cx, cy, col("red", 2))
    for cx, cy in ((10, 12), (8, 13)):
        put(img, cx, cy, col("red", 4))
    for cx, cy in ((17, 12), (19, 13), (21, 14)):
        put(img, cx, cy, col("red", 1))

    # 4. Crossed pale twig spars on top of the face-down kite (+ lashing knot & stem anchor)
    horiz_spar = [
        (3, 7), (4, 8), (5, 8), (6, 9), (7, 9),
        (8, 10), (9, 10), (10, 10),
        (11, 11), (12, 11), (13, 11), (14, 11), (15, 11), (16, 11), (17, 11),
        (18, 10), (19, 10), (20, 10),
        (21, 9), (22, 9), (23, 8), (24, 8), (25, 7),
    ]
    vert_spar = [(14, y) for y in range(3, 19)]

    # 3D underside / cast shadow of the raised twig spars on the red kite surface
    for sx, sy in horiz_spar:
        if 4 <= sx <= 24 and sx != 14 and (sx, sy + 1) in top_mask:
            put(img, sx, sy + 1, col("cedar", 1))
    for sx, sy in vert_spar:
        if 4 <= sy <= 16 and sy != 11 and (sx + 1, sy) in top_mask:
            put(img, sx + 1, sy, col("red", 1))

    # Horizontal bowed pale twig spar
    for sx, sy in horiz_spar:
        if sx in (3, 25):
            put(img, sx, sy, col("straw", 0))
        elif sx in (7, 20):
            put(img, sx, sy, col("straw", 4))
        elif sx < 13:
            put(img, sx, sy, col("cream", 5))
        elif sx <= 19:
            put(img, sx, sy, col("cream", 4))
        else:
            put(img, sx, sy, col("cream", 3))

    # Vertical pale twig spine & protruding bottom stem anchor
    for sx, sy in vert_spar:
        if sy == 3:
            put(img, sx, sy, col("straw", 0))
        elif sy in (8, 15):
            put(img, sx, sy, col("straw", 4))
        elif sy < 11:
            put(img, sx, sy, col("cream", 5))
        elif sy <= 17:
            put(img, sx, sy, col("cream", 4))
        else:
            # Protruding stem base at y=18 where the tail string ties on
            put(img, sx - 1, sy, col("straw", 0))
            put(img, sx, sy, col("straw", 2))
            put(img, sx + 1, sy, col("straw", 0))

    # Center twine cross-lashing knot at (14, 11) with 3D relief
    put(img, 13, 11, col("cream", 6))
    put(img, 14, 11, col("cream", 6))
    put(img, 15, 11, col("cream", 4))
    put(img, 13, 12, col("straw", 1))
    put(img, 15, 12, col("straw", 1))

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed_rgb.add((r, g, b))

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_maple_leaf_kite()
    verify_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-maple-leaf-kite.png"))


if __name__ == "__main__":
    main()