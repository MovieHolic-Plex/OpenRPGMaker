import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def color(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def draw_rocking_limestone() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def put(x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            img.putpixel((x, y), rgba)

    # 1. Opaque ground contact shadow and deep under-slab overhang cavity shadow
    draw.line([(5, 26), (9, 26)], fill=color("stone", 0))
    put(4, 25, color("stone", 1))
    put(10, 25, color("stone", 1))

    # Recessed shadow wedge under the tilted middle bridge (x = 11..19)
    for y in (22, 23):
        put(11, y, color("ink", 0))
        put(12, y, color("ink", 0))
    put(11, 24, color("stone", 0))
    put(11, 25, color("stone", 1))
    put(12, 24, color("stone", 0))

    for x in (13, 14, 15):
        put(x, 23, color("ink", 0))
        put(x, 24, color("stone", 0))

    put(16, 24, color("ink", 0))
    for x in (17, 18):
        put(x, 24, color("ink", 0))
        put(x, 25, color("stone", 1))
    put(19, 24, color("stone", 0))
    put(19, 25, color("stone", 1))

    # Contact shadow under grounded right end of the slab (x = 20..29)
    draw.line([(20, 25), (23, 25)], fill=color("stone", 0))
    draw.line([(22, 26), (23, 26)], fill=color("stone", 1))
    draw.line([(24, 26), (28, 26)], fill=color("stone", 0))
    put(29, 26, color("stone", 1))

    # 2. Small cool-grey pebble propping up the left end of the slab (x = 4..10, y = 21..25)
    draw.rectangle([5, 21, 9, 24], fill=color("ibushi", 4))
    # Top-left lit facets
    for px, py in [(5, 21), (5, 22)]:
        put(px, py, color("ibushi", 6))
    for px, py in [(6, 21), (6, 22), (5, 23)]:
        put(px, py, color("ibushi", 5))
    # Shaded right/bottom and under-slab rim
    for px, py in [(8, 22), (8, 23), (5, 24), (6, 24)]:
        put(px, py, color("ibushi", 3))
    for px, py in [(8, 21), (9, 22), (9, 23), (7, 24), (8, 24)]:
        put(px, py, color("ibushi", 2))
    put(9, 24, color("ibushi", 1))
    # Pebble dark ibushi[0] outline
    draw.line([(4, 21), (4, 24)], fill=color("ibushi", 0))
    draw.line([(10, 22), (10, 24)], fill=color("ibushi", 0))
    draw.line([(5, 25), (9, 25)], fill=color("ibushi", 0))

    # 3. Wide flat tilted pale cream limestone slab (x = 1..30, y = 7..25)
    # Column geometry for main slab body (x = 2..26): x -> (y_back, y_ridge, y_seam, y_bot)
    slab_cols: dict[int, tuple[int, int, int, int]] = {
        2: (11, 14, 16, 18),
        3: (10, 14, 17, 19),
        4: (9, 14, 17, 20),
        5: (8, 14, 17, 20),
        6: (7, 14, 17, 20),
        7: (7, 14, 17, 20),
        8: (7, 14, 17, 20),
        9: (7, 15, 18, 21),
        10: (8, 15, 18, 21),
        11: (8, 15, 18, 21),
        12: (8, 15, 18, 21),
        13: (9, 15, 18, 22),
        14: (9, 15, 18, 22),
        15: (9, 16, 19, 22),
        16: (9, 16, 19, 23),
        17: (10, 17, 20, 23),
        18: (10, 17, 20, 23),
        19: (10, 17, 20, 23),
        20: (10, 17, 20, 24),
        21: (11, 18, 21, 24),
        22: (12, 18, 21, 24),
        23: (11, 18, 21, 24),
        24: (11, 18, 21, 25),
        25: (12, 18, 21, 25),
        26: (12, 18, 21, 25),
    }

    # Leftmost chiseled overhang tip outline at x = 1
    draw.line([(1, 12), (1, 17)], fill=color("cream", 0))

    for x, (y_back, y_ridge, y_seam, y_bot) in slab_cols.items():
        # Top plane fill: gentle directional light drop toward lower-right tilted end
        for y in range(y_back + 1, y_ridge):
            if x + (y - 11) >= 21:
                put(x, y, color("cream", 4))
            else:
                put(x, y, color("cream", 5))

        # Sunlit top-left receding bevel and raised crest highlight
        if x in (2, 3, 4, 5, 6, 7):
            put(x, y_back + 1, color("cream", 6))
        if x == 2:
            put(2, 13, color("cream", 6))

        # Front ridge bevel highlight
        ridge_shade = 6 if x <= 19 else 5
        if x == 26:
            ridge_shade = 4
        put(x, y_ridge, color("cream", ridge_shade))

        # Upper sedimentary limestone stratum (between y_ridge and y_seam)
        for y in range(y_ridge + 1, y_seam):
            if x <= 7:
                sh = 4 if y == y_ridge + 1 else 3
            elif x <= 18:
                sh = 3
            elif x <= 23:
                sh = 3 if y == y_ridge + 1 else 2
            else:
                sh = 2
            put(x, y, color("cream", sh))

        # Horizontal/tilted sedimentary bedding seam
        seam_dark = x in (5, 6, 10, 12, 15, 17, 22, 23, 25, 26)
        put(x, y_seam, color("cream", 0 if seam_dark else 1))

        # Lower sedimentary limestone stratum (between y_seam and y_bot)
        for y in range(y_seam + 1, y_bot):
            if y == y_seam + 1:
                # Subtle lit rock ledge lip directly below the dark overhang seam
                if x <= 13:
                    sh = 4 if x in (2, 5, 7, 8, 12, 13) else 3
                elif x <= 21:
                    sh = 3
                else:
                    sh = 2
            else:
                if x <= 12:
                    sh = 3 if x <= 8 else 2
                elif x <= 23:
                    sh = 2
                else:
                    sh = 1
            put(x, y, color("cream", sh))

        # Outer back and bottom outlines of the limestone slab
        put(x, y_back, color("cream", 0))
        put(x, y_bot, color("cream", 0))

    # 4. Protruding rough lower sedimentary shelf on the grounded right end (x = 27..30)
    # Upper stratum receding right step at x = 27
    draw.line([(27, 13), (27, 16)], fill=color("cream", 0))
    draw.line([(27, 17), (27, 19)], fill=color("cream", 1))
    put(27, 20, color("cream", 0))
    put(27, 21, color("cream", 2))
    put(27, 22, color("cream", 2))
    put(27, 23, color("cream", 1))
    put(27, 24, color("cream", 1))
    put(27, 25, color("cream", 0))

    # Exposed lower shelf at x = 28..29 and rightmost outline at x = 30
    put(28, 16, color("cream", 0))
    put(28, 17, color("cream", 2))
    put(28, 18, color("cream", 4))
    put(28, 19, color("cream", 4))
    put(28, 20, color("cream", 5))
    put(28, 21, color("cream", 2))
    put(28, 22, color("cream", 2))
    put(28, 23, color("cream", 1))
    put(28, 24, color("cream", 2))
    put(28, 25, color("cream", 0))

    put(29, 17, color("cream", 0))
    put(29, 18, color("cream", 4))
    put(29, 19, color("cream", 3))
    put(29, 20, color("cream", 4))
    draw.line([(29, 21), (29, 24)], fill=color("cream", 1))
    put(29, 25, color("cream", 0))

    draw.line([(30, 18), (30, 24)], fill=color("cream", 0))

    # 5. Staggered vertical block joints & rough sedimentary edge steps on front face
    # Upper bed vertical joints + sunlit right-neighbor corners
    put(8, 15, color("cream", 2))
    put(8, 16, color("cream", 2))
    put(9, 16, color("cream", 4))

    put(22, 19, color("cream", 1))
    put(22, 20, color("cream", 1))
    put(23, 19, color("cream", 3))

    # Lower bed staggered vertical joints + partial third basal lamination
    put(6, 18, color("cream", 2))
    put(6, 19, color("cream", 2))

    put(11, 19, color("cream", 1))
    put(11, 20, color("cream", 2))

    put(20, 21, color("cream", 1))
    put(20, 22, color("cream", 1))
    put(21, 22, color("cream", 3))

    put(25, 22, color("cream", 1))

    # Partial basal sub-layer seam on thicker rough sections
    put(13, 20, color("cream", 1))
    put(14, 20, color("cream", 1))
    put(24, 23, color("cream", 1))
    put(26, 16, color("cream", 3))
    put(26, 17, color("cream", 3))

    # 6. Sharp angular geological cracks and subtle flat bedding flake on top plane
    # Subtle micro-stepped flat limestone terrace on raised left surface
    put(6, 11, color("cream", 4))
    put(7, 11, color("cream", 4))
    put(8, 12, color("cream", 4))
    put(6, 12, color("cream", 6))
    put(7, 12, color("cream", 6))
    put(8, 13, color("cream", 6))

    # Minor short back-left edge fracture (x = 8..9)
    put(8, 8, color("cream", 2))
    put(9, 9, color("cream", 3))
    put(9, 8, color("cream", 6))

    # Master angular Y-joint fracture cutting the front ridge at x = 15 and dropping down strata
    put(15, 16, color("cream", 0))  # V-notch on front ridge
    put(15, 15, color("cream", 1))
    put(14, 14, color("cream", 1))
    put(14, 13, color("cream", 2))
    put(13, 12, color("cream", 3))
    # Short angular right fork
    put(15, 13, color("cream", 2))
    put(16, 12, color("cream", 3))
    # Crisp sunlit 1px highlight lip on sun-facing side of the incised crack
    put(16, 15, color("cream", 6))
    put(15, 14, color("cream", 6))
    put(16, 13, color("cream", 6))
    # Fracture continuing vertically down the front rock beds
    put(15, 17, color("cream", 1))
    put(15, 18, color("cream", 1))
    put(16, 17, color("cream", 4))
    put(16, 18, color("cream", 3))
    put(16, 20, color("cream", 1))
    put(16, 21, color("cream", 1))
    put(17, 21, color("cream", 3))

    # Secondary back-right edge chip crack at x = 22..23
    put(22, 13, color("cream", 1))
    put(23, 14, color("cream", 2))
    put(23, 15, color("cream", 3))
    put(23, 13, color("cream", 6))
    put(24, 14, color("cream", 5))

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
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
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-wild-rocking-limestone"
    sprite = draw_rocking_limestone()
    validate_sprite(sprite, (32, 32), ALLOWED_RGB)

    out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()