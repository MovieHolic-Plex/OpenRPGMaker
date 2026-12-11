import math
import os
from pathlib import Path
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def draw_dwarven_anvil_iron_board() -> Image.Image:
    random.seed(42)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    cream = PAL["cream"]
    kuro = PAL["kuro"]
    copper = PAL["orange"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque ground contact shadows beneath the folding legs' T-feet
    # Left foot contact shadow
    hline(img, 8, 15, 28, shadow[2])
    hline(img, 9, 13, 28, shadow[1])
    hline(img, 9, 17, 29, shadow[2])
    hline(img, 10, 15, 29, shadow[1])
    hline(img, 11, 16, 30, shadow[2])

    # Right foot contact shadow
    hline(img, 31, 38, 28, shadow[2])
    hline(img, 32, 36, 28, shadow[1])
    hline(img, 32, 40, 29, shadow[2])
    hline(img, 33, 38, 29, shadow[1])
    hline(img, 34, 39, 30, shadow[2])

    # Subtle floor shadow directly beneath central X-pivot
    hline(img, 20, 27, 29, shadow[2])
    hline(img, 22, 25, 30, shadow[2])

    # 2. Crossed black-iron folding legs underneath (y = 18..30)
    # Under-board wrought-iron hinge brackets
    for hx0 in (11, 32):
        put(img, hx0, 18, kuro[0])
        put(img, hx0 + 1, 18, kuro[3])
        put(img, hx0 + 2, 18, kuro[2])
        put(img, hx0 + 3, 18, kuro[1])
        put(img, hx0 + 4, 18, kuro[0])

    # Rear diagonal leg of X (top-right hinge down-left to left T-foot)
    leg_back_spans = [
        (18, 33, 34),
        (19, 31, 32),
        (20, 29, 30),
        (21, 27, 28),
        (22, 25, 26),
        (23, 22, 24),
        (24, 20, 21),
        (25, 18, 19),
        (26, 16, 17),
        (27, 14, 15),
        (28, 12, 13),
    ]
    for y, x0, x1 in leg_back_spans:
        put(img, x0 - 1, y, kuro[0])
        put(img, x1 + 1, y, kuro[0])
        for x in range(x0, x1 + 1):
            if y > 18:
                put(img, x, y - 1, kuro[0])
            core = kuro[2] if 21 <= x <= 26 else kuro[3]
            put(img, x, y, core)
            put(img, x, y + 1, kuro[1])
            if y < 28:
                put(img, x, y + 2, kuro[0])

    # Front diagonal leg of X (top-left hinge down-right to right T-foot)
    leg_front_spans = [
        (18, 13, 14),
        (19, 15, 16),
        (20, 17, 18),
        (21, 19, 20),
        (22, 21, 22),
        (23, 23, 25),
        (24, 26, 27),
        (25, 28, 29),
        (26, 30, 31),
        (27, 32, 33),
        (28, 34, 35),
    ]
    for y, x0, x1 in leg_front_spans:
        put(img, x0 - 1, y, kuro[0])
        put(img, x1 + 1, y, kuro[0])
        for x in range(x0, x1 + 1):
            if y > 18:
                put(img, x, y - 1, kuro[0])
            core = kuro[5] if x <= 21 else kuro[4]
            put(img, x, y, core)
            put(img, x, y + 1, kuro[2])
            if y < 28:
                put(img, x, y + 2, kuro[0])

    # Copper pivot rivet at X intersection
    put(img, 23, 23, copper[5])
    put(img, 24, 23, copper[3])
    put(img, 23, 24, copper[3])
    put(img, 24, 24, copper[1])

    # 3/4 perspective horizontal stabilizer T-feet bars on the ground
    for fx in (10, 32):
        # Outline of 3/4 T-foot
        hline(img, fx, fx + 1, 26, kuro[0])
        put(img, fx - 1, 27, kuro[0])
        put(img, fx, 28, kuro[0])
        put(img, fx + 1, 29, kuro[0])
        put(img, fx + 2, 29, kuro[0])
        hline(img, fx + 3, fx + 4, 30, kuro[0])
        vline(img, fx + 5, 28, 29, kuro[0])
        put(img, fx + 4, 27, kuro[0])

        # Shaded 3/4 iron foot bar
        put(img, fx, 27, kuro[4])
        put(img, fx + 1, 27, kuro[4])
        put(img, fx + 1, 28, kuro[2])
        put(img, fx + 2, 28, kuro[4])
        put(img, fx + 3, 28, kuro[4])
        put(img, fx + 4, 28, kuro[5])
        put(img, fx + 3, 29, kuro[2])
        put(img, fx + 4, 29, kuro[1])

    # 3. Blunt dark-iron anvil-horn nose bracket peeking at the rounded front tip
    vline(img, 2, 11, 14, kuro[0])
    put(img, 3, 10, kuro[0])
    put(img, 3, 11, kuro[5])
    put(img, 3, 12, kuro[4])
    put(img, 3, 13, kuro[2])
    put(img, 3, 14, kuro[1])
    put(img, 3, 15, kuro[0])

    put(img, 4, 10, kuro[0])
    put(img, 4, 11, kuro[4])
    put(img, 4, 12, kuro[3])
    put(img, 4, 13, kuro[2])
    put(img, 4, 14, kuro[1])
    put(img, 4, 15, kuro[0])

    put(img, 5, 14, kuro[2])
    put(img, 5, 15, kuro[1])
    put(img, 5, 16, kuro[0])
    put(img, 6, 15, kuro[2])
    put(img, 6, 16, kuro[1])
    put(img, 6, 17, kuro[0])
    hline(img, 7, 9, 16, kuro[1])
    hline(img, 7, 9, 17, kuro[0])

    # 4. Wide flat rectangular cream padded ironing board top with rounded front end
    # Top-back outline
    hline(img, 10, 37, 6, cream[0])

    # y = 7
    hline(img, 7, 9, 7, cream[0])
    hline(img, 10, 28, 7, cream[6])
    hline(img, 29, 36, 7, cream[5])
    put(img, 37, 7, cream[3])

    # y = 8
    hline(img, 5, 6, 8, cream[0])
    hline(img, 7, 13, 8, cream[6])
    hline(img, 14, 36, 8, cream[5])
    put(img, 37, 8, cream[3])

    # y = 9..12 (wide horizontal padded surface)
    for y in range(9, 13):
        put(img, 4, y, cream[0])
        for x in range(5, 37):
            if x <= 7 and y <= 10:
                put(img, x, y, cream[6])
            elif y == 12 and x >= 24:
                put(img, x, y, cream[4])
            else:
                put(img, x, y, cream[5])
        put(img, 37, y, cream[3])

    # Subtle woven pad texture & freshly ironed highlight path to the left of the flatiron
    for y in range(9, 13):
        for x in range(7, 23):
            if (x + y * 2) % 5 == 0:
                put(img, x, y, cream[4])
    hline(img, 13, 22, 10, cream[6])
    hline(img, 15, 22, 11, cream[6])

    # y = 13 (lower top plane shading toward front cushion roll)
    put(img, 5, 13, cream[0])
    put(img, 6, 13, cream[3])
    hline(img, 7, 36, 13, cream[4])
    put(img, 37, 13, cream[2])

    # y = 14 (front-top rounded cushion edge)
    put(img, 6, 14, cream[0])
    put(img, 7, 14, cream[2])
    hline(img, 8, 9, 14, cream[3])
    hline(img, 10, 36, 14, cream[5])
    put(img, 37, 14, cream[3])

    # y = 15 (front padded side thickness)
    put(img, 7, 15, cream[0])
    hline(img, 8, 9, 15, cream[2])
    for x in range(10, 37):
        put(img, x, 15, cream[4] if x % 4 == 0 else cream[3])
    put(img, 37, 15, cream[2])

    # y = 16 (ruched cloth cover drawstring skirt)
    hline(img, 8, 9, 16, cream[0])
    for x in range(10, 37):
        put(img, x, 16, cream[1] if x % 3 == 0 else cream[2])
    put(img, 37, 16, cream[1])

    # y = 17 (bottom cloth cover outline)
    hline(img, 10, 37, 17, cream[0])

    # 5. Broad copper heel / slotted iron-rest tray at the right end (x = 38..45, y = 6..17)
    hline(img, 38, 44, 6, copper[0])
    hline(img, 38, 44, 17, copper[0])
    vline(img, 45, 7, 16, copper[0])

    # Left seam against cream cushion
    put(img, 38, 7, copper[2])
    vline(img, 38, 8, 14, copper[1])
    vline(img, 38, 15, 16, copper[0])

    # Raised copper tray collar
    hline(img, 39, 41, 7, copper[5])
    hline(img, 42, 44, 7, copper[4])
    vline(img, 39, 8, 10, copper[5])
    vline(img, 39, 11, 13, copper[4])
    vline(img, 44, 8, 13, copper[3])
    hline(img, 39, 42, 14, copper[4])
    hline(img, 43, 44, 14, copper[3])

    # Recessed cooling slots inside copper heel tray
    hline(img, 40, 43, 8, copper[2])
    hline(img, 40, 43, 9, copper[0])
    hline(img, 40, 42, 10, copper[4])
    put(img, 43, 10, copper[3])
    hline(img, 40, 43, 11, copper[0])
    hline(img, 40, 42, 12, copper[4])
    put(img, 43, 12, copper[3])
    hline(img, 40, 43, 13, copper[1])

    # Hammered front vertical copper plate with rivets
    hline(img, 39, 44, 15, copper[3])
    hline(img, 39, 44, 16, copper[2])
    for rx in (40, 43):
        put(img, rx, 15, copper[5])
        put(img, rx, 16, copper[1])

    # 6. Black cast-iron flatiron sitting on the cream padded top (x = 23..34, y = 3..13)
    # Cast shadow on the cream cloth
    put(img, 24, 13, cream[2])
    hline(img, 25, 32, 13, cream[1])
    put(img, 33, 13, cream[2])
    vline(img, 34, 10, 12, cream[2])

    # Heavy shield-shaped iron base & soleplate pointing left
    hline(img, 26, 32, 8, kuro[0])

    hline(img, 24, 25, 9, kuro[0])
    hline(img, 26, 27, 9, kuro[5])
    hline(img, 28, 31, 9, kuro[4])
    put(img, 32, 9, kuro[3])
    put(img, 33, 9, kuro[0])

    put(img, 23, 10, kuro[0])
    put(img, 24, 10, kuro[6])
    hline(img, 25, 26, 10, kuro[5])
    hline(img, 27, 31, 10, kuro[4])
    put(img, 32, 10, kuro[3])
    put(img, 33, 10, kuro[0])

    put(img, 24, 11, kuro[0])
    put(img, 25, 11, kuro[4])
    put(img, 26, 11, kuro[3])
    hline(img, 27, 31, 11, kuro[2])
    put(img, 32, 11, kuro[1])
    put(img, 33, 11, kuro[0])

    hline(img, 25, 32, 12, kuro[0])

    # Arched handle rising above the flatiron with open window showing board behind
    hline(img, 27, 30, 3, kuro[0])

    put(img, 26, 4, kuro[0])
    hline(img, 27, 29, 4, kuro[6])
    put(img, 30, 4, kuro[5])
    put(img, 31, 4, kuro[0])

    put(img, 26, 5, kuro[0])
    put(img, 27, 5, kuro[3])
    hline(img, 28, 29, 5, kuro[0])
    put(img, 30, 5, kuro[2])
    put(img, 31, 5, kuro[0])

    # Handle upright posts (leaving x = 28..29, y = 6..7 open)
    for hy in (6, 7, 8):
        put(img, 26, hy, kuro[0])
        put(img, 27, hy, kuro[4])
        put(img, 30, hy, kuro[3])
        put(img, 31, hy, kuro[0])

    # Handle mounts on iron deck
    put(img, 27, 9, kuro[3])
    put(img, 30, 9, kuro[2])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-dwarven-anvil-iron-board"
    img = draw_dwarven_anvil_iron_board()
    verify_sprite(img, (48, 32))
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()