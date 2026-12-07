import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def draw_horn_gramophone() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    S = PAL["steel"]
    K = PAL["kuro"]
    R = PAL["red"]
    A = PAL["asphalt"]

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), color)

    def hline(x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        draw.line([(x0, y), (x1, y)], fill=color)

    def rect(x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        draw.rectangle([x0, y0, x1, y1], fill=color)

    # 1. Opaque soft contact shadow on the floor (shifted 1-2px right for top-left light)
    px(25, 28, A[2])
    px(3, 29, A[1])
    hline(8, 19, 29, A[0])
    px(24, 29, A[0])
    px(25, 29, A[1])
    px(26, 29, A[2])
    px(3, 30, A[2])
    px(4, 30, A[1])
    hline(5, 23, 30, A[0])
    px(24, 30, A[1])
    px(25, 30, A[2])

    # 2. Squat walnut floor cabinet
    # Top plane (3/4 top-down turntable deck, y=14..20, x=3..24)
    hline(4, 23, 14, W[0])
    rect(3, 15, 24, 20, W[0])
    rect(4, 15, 23, 19, W[4])
    # Top-left lighting gradient and subtle walnut grain on deck
    rect(4, 15, 10, 17, W[5])
    px(4, 15, W[6])
    px(5, 15, W[6])
    px(4, 16, W[6])
    hline(6, 13, 15, W[3])  # subtle cast shadow directly under overhanging brass bell
    rect(18, 15, 23, 19, W[3])
    rect(21, 16, 23, 19, W[2])
    hline(14, 21, 19, W[3])
    hline(5, 8, 18, W[5])
    # Front beveled cornice lip of cabinet top (y=20)
    px(4, 20, W[6])
    hline(5, 8, 20, W[5])
    hline(9, 16, 20, W[4])
    hline(17, 21, 20, W[3])
    hline(22, 23, 20, W[2])

    # Front face of squat floor cabinet (y=21..26, x=4..23)
    rect(4, 21, 23, 26, W[0])
    hline(5, 22, 21, W[1])  # under-cornice shadow
    # Corner stiles
    rect(5, 22, 5, 23, W[5])
    rect(5, 24, 5, 25, W[4])
    rect(22, 22, 22, 25, W[2])
    # Left door frame & recessed acoustic louvers (x=6..13)
    rect(6, 22, 6, 25, W[4])
    rect(12, 22, 12, 25, W[3])
    rect(13, 22, 13, 25, W[1])  # center door meeting seam
    hline(7, 11, 22, W[2])
    hline(7, 11, 23, W[1])
    hline(7, 11, 24, W[3])
    hline(7, 11, 25, W[1])
    # Right door frame & recessed acoustic louvers (x=14..21)
    rect(14, 22, 14, 25, W[3])
    rect(15, 22, 15, 25, W[2])
    px(15, 22, W[3])
    rect(21, 22, 21, 25, W[2])
    hline(16, 20, 22, W[2])
    hline(16, 20, 23, W[1])
    hline(16, 20, 24, W[2])
    hline(16, 20, 25, W[1])
    # Brass door knobs
    px(12, 24, Y[4])
    px(15, 24, Y[3])
    # Lower cabinet rail (y=26)
    hline(5, 10, 26, W[4])
    hline(11, 17, 26, W[3])
    hline(18, 22, 26, W[2])

    # Base plinth molding (y=27, x=3..24) & squat corner bracket feet (y=28..29)
    hline(3, 24, 27, W[0])
    hline(4, 8, 27, W[5])
    hline(9, 16, 27, W[4])
    hline(17, 21, 27, W[3])
    hline(22, 23, 27, W[2])
    # Left foot (x=4..7)
    hline(4, 7, 28, W[0])
    px(5, 28, W[4])
    px(6, 28, W[3])
    hline(4, 7, 29, W[0])
    # Under-apron outline
    hline(8, 19, 28, W[0])
    # Right foot (x=20..23)
    hline(20, 23, 28, W[0])
    px(21, 28, W[3])
    px(22, 28, W[1])
    hline(20, 23, 29, W[0])

    # 3. Black vinyl record on top plane (foreshortened 13x5 oval, x=6..18, y=15..19)
    record_rows = {
        15: (9, [K[0], K[3], K[1], K[0], K[0], K[0], K[0]]),
        16: (7, [K[0], K[1], K[4], K[3], K[2], K[1], K[1], K[2], K[1], K[1], K[0]]),
        17: (6, [K[0], K[1], K[2], K[1], K[2], R[3], S[6], R[2], K[2], K[1], K[2], K[1], K[0]]),
        18: (7, [K[0], K[1], K[1], K[2], K[1], K[2], K[3], K[4], K[3], K[1], K[0]]),
        19: (9, [K[0], K[0], K[0], K[0], K[1], K[3], K[0]]),
    }
    for y, (x_start, cols) in record_rows.items():
        for dx, c in enumerate(cols):
            px(x_start + dx, y, c)

    # Turntable speed/brake pin on front-right deck
    px(21, 18, Y[4])
    px(22, 18, W[1])

    # 4. Rear-right steel support bracket, tonearm & soundbox
    # Base plate & vertical bracket post (x=19..22, y=11..16)
    for y in range(12, 16):
        px(19, y, S[0])
        px(20, y, S[4])
        px(21, y, S[2])
        px(22, y, S[0])
    px(20, 16, S[0])
    px(21, 16, S[3])
    px(22, 16, S[0])
    # Bracket collar at y=11 holding the brass horn elbow
    px(19, 11, S[0])
    px(20, 11, S[5])
    px(21, 11, S[3])
    px(22, 11, S[0])
    # Tonearm & mica soundbox resting on the right grooves of the black record
    px(19, 16, S[5])
    px(18, 17, S[4])
    px(19, 17, S[0])
    px(17, 17, S[5])
    px(16, 18, S[6])
    px(17, 18, S[3])

    # 5. Bent winding crank projecting from the right side of the cabinet (x=23..30, y=18..24)
    # Mounting escutcheon boss on right cabinet wall
    px(23, 21, S[0])
    px(23, 22, S[4])
    px(23, 23, S[2])
    px(23, 24, S[0])
    # Lower horizontal arm & upward 90-degree bend
    px(24, 22, S[0])
    px(25, 22, S[0])
    px(24, 23, S[4])
    px(25, 23, S[4])
    px(26, 23, S[3])
    px(27, 23, S[0])
    hline(24, 26, 24, S[0])
    for y in range(19, 22):
        px(25, y, S[0])
    px(26, 22, S[4])
    px(27, 22, S[0])
    px(26, 21, S[4])
    px(27, 21, S[0])
    px(26, 20, S[5])
    px(27, 20, S[0])
    # Upper 90-degree bend & turned walnut handle grip
    px(26, 18, S[0])
    px(27, 18, S[0])
    px(26, 19, S[5])
    px(27, 19, S[5])
    px(28, 18, W[0])
    px(29, 18, W[0])
    px(28, 19, W[5])
    px(29, 19, W[4])
    px(30, 19, W[0])
    px(28, 20, W[0])
    px(29, 20, W[0])

    # 6. Large marigold-shaped brass horn (8 scalloped petals + 3/4 outer hood & curved right elbow)
    horn_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        1: [
            (7, Y[0]), (8, Y[0]), (9, Y[0]),
            (11, Y[0]), (12, Y[0]), (13, Y[0]),
        ],
        2: [
            (5, Y[0]), (6, Y[0]),
            (7, Y[5]), (8, Y[5]), (9, Y[4]),
            (10, Y[0]),
            (11, Y[5]), (12, Y[4]), (13, Y[4]),
            (14, Y[0]), (15, Y[0]),
        ],
        3: [
            (4, Y[0]),
            (5, Y[5]), (6, Y[5]), (7, Y[4]), (8, Y[5]), (9, Y[4]),
            (10, Y[2]),
            (11, Y[4]), (12, Y[4]), (13, Y[3]), (14, Y[4]), (15, Y[3]),
            (16, Y[0]),
            (17, Y[4]), (18, Y[0]),
        ],
        4: [
            (4, Y[0]),
            (5, Y[5]), (6, Y[2]), (7, Y[1]), (8, Y[1]), (9, Y[1]),
            (10, Y[2]),
            (11, Y[1]), (12, Y[1]), (13, Y[2]), (14, Y[2]), (15, Y[4]),
            (16, Y[0]),
            (17, Y[4]), (18, Y[4]), (19, Y[3]), (20, Y[0]),
        ],
        5: [
            (3, Y[0]),
            (4, Y[5]), (5, Y[2]), (6, Y[1]), (7, Y[1]), (8, Y[2]), (9, Y[1]),
            (10, Y[1]), (11, Y[1]), (12, O[1]), (13, Y[1]), (14, Y[2]), (15, Y[3]), (16, Y[4]),
            (17, Y[0]),
            (18, Y[4]), (19, Y[3]), (20, Y[2]), (21, Y[0]),
        ],
        6: [
            (3, Y[0]),
            (4, Y[4]), (5, Y[2]), (6, Y[1]), (7, Y[1]), (8, Y[1]), (9, Y[2]),
            (10, Y[1]), (11, O[1]), (12, Y[1]), (13, Y[1]), (14, Y[2]), (15, Y[3]), (16, Y[4]),
            (17, Y[0]),
            (18, Y[4]), (19, Y[3]), (20, Y[2]), (21, Y[1]), (22, Y[0]),
        ],
        7: [
            (3, Y[0]),
            (4, Y[4]), (5, Y[2]), (6, Y[2]), (7, Y[1]), (8, Y[2]), (9, Y[1]),
            (10, Y[2]), (11, Y[1]), (12, Y[0]), (13, Y[0]), (14, Y[2]), (15, Y[3]), (16, Y[4]),
            (17, Y[0]),
            (18, Y[3]), (19, Y[3]), (20, Y[2]), (21, Y[1]), (22, Y[0]),
        ],
        8: [
            (4, Y[0]),
            (5, Y[3]), (6, Y[2]), (7, Y[2]), (8, Y[2]), (9, Y[1]),
            (10, Y[2]), (11, Y[1]), (12, Y[0]), (13, Y[0]), (14, Y[2]), (15, Y[3]),
            (16, Y[0]),
            (17, Y[3]), (18, Y[3]), (19, Y[2]), (20, Y[2]), (21, Y[1]), (22, Y[0]),
        ],
        9: [
            (3, Y[0]),
            (4, Y[4]), (5, Y[3]), (6, Y[3]), (7, Y[2]), (8, Y[3]), (9, Y[2]),
            (10, Y[3]), (11, Y[2]), (12, O[2]), (13, Y[2]), (14, Y[3]), (15, Y[4]), (16, Y[4]),
            (17, Y[0]),
            (18, Y[0]), (19, Y[2]), (20, Y[3]), (21, Y[1]), (22, Y[0]),
        ],
        10: [
            (3, Y[0]),
            (4, Y[3]), (5, Y[4]), (6, Y[3]), (7, Y[2]), (8, Y[3]), (9, Y[4]),
            (10, Y[2]), (11, Y[3]), (12, Y[4]), (13, Y[3]), (14, Y[2]), (15, Y[4]), (16, Y[3]),
            (17, Y[0]),
            (19, Y[0]), (20, Y[3]), (21, Y[1]), (22, Y[0]),
        ],
        11: [
            (3, Y[0]),
            (4, Y[3]), (5, Y[3]), (6, Y[2]), (7, Y[3]), (8, Y[4]), (9, Y[3]),
            (10, Y[2]), (11, Y[3]), (12, Y[4]), (13, Y[5]), (14, Y[3]), (15, Y[2]), (16, Y[3]),
            (17, Y[0]),
        ],
        12: [
            (4, Y[0]),
            (5, Y[2]), (6, Y[3]), (7, Y[4]), (8, Y[4]), (9, Y[3]),
            (10, Y[2]),
            (11, Y[4]), (12, Y[5]), (13, Y[4]), (14, Y[3]), (15, Y[2]),
            (16, Y[0]),
        ],
        13: [
            (5, Y[0]), (6, Y[0]),
            (7, Y[3]), (8, Y[4]), (9, Y[3]),
            (10, Y[0]),
            (11, Y[3]), (12, Y[4]), (13, Y[3]),
            (14, Y[0]), (15, Y[0]),
        ],
        14: [
            (7, Y[0]), (8, Y[0]), (9, Y[0]),
            (11, Y[0]), (12, Y[0]), (13, Y[0]),
        ],
    }

    for y, row_pixels in horn_rows.items():
        for x, color in row_pixels:
            px(x, y, color)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-tavern-horn-gramophone"
    sprite = draw_horn_gramophone()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()