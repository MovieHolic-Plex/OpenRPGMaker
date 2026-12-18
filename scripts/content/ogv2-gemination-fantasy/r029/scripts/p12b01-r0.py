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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def draw_sycamore_spinning_top() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            img.putpixel((x, y), color)

    def hline(x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        draw.line([(x0, y), (x1, y)], fill=color)

    ink = RAMPS["ink"]
    soil = RAMPS["soil"]
    cedar = RAMPS["cedar"]
    fw = RAMPS["floorwood"]

    # 1. Soft opaque ground contact shadow shifted slightly bottom-right under the board
    hline(9, 10, 30, ink[1])
    hline(11, 20, 30, ink[0])
    hline(21, 22, 30, ink[1])
    hline(9, 10, 29, ink[1])
    hline(21, 23, 29, ink[0])
    put(24, 29, ink[1])
    hline(24, 25, 28, ink[0])
    put(26, 28, ink[1])
    put(26, 27, ink[0])
    put(27, 27, ink[1])
    put(27, 26, ink[1])

    # 2. Small round wooden board in 3/4 top-down view (x=5..26, y=20..29)
    # Exact monotonic pixel-art ellipse curves (top plane y=20..27 + 2px front edge)
    for x in range(5, 27):
        if 11 <= x <= 20:
            y_top, y_lip = 20, 27
        elif 8 <= x <= 10 or 21 <= x <= 23:
            y_top, y_lip = 21, 26
        elif 6 <= x <= 7 or 24 <= x <= 25:
            y_top, y_lip = 22, 25
        else:
            y_top, y_lip = 23, 24

        if x in (5, 26):
            for y in range(23, 27):
                put(x, y, soil[0])
            continue

        # Back outline of the board
        put(x, y_top, soil[0])

        # Flat top surface with top-left directional lighting
        for y in range(y_top + 1, y_lip + 1):
            if x <= 14:
                col = soil[5]
            elif x <= 21:
                col = soil[4]
            else:
                col = soil[3]
            put(x, y, col)

        # Crisp front-lip bevel on the top plane
        if 7 <= x <= 15:
            put(x, y_lip, soil[5])
        elif 16 <= x <= 21:
            put(x, y_lip, soil[4])
        else:
            put(x, y_lip, soil[3])

        # Vertical front thickness of the wooden board
        if x <= 11:
            rim_col = soil[3]
        elif x <= 18:
            rim_col = soil[2]
        else:
            rim_col = soil[1]
        put(x, y_lip + 1, rim_col)

        # Bottom outline of the board
        put(x, y_lip + 2, soil[0])

    # Straight horizontal wood-plank grain across the flat board surface
    hline(9, 14, 22, soil[4])
    hline(17, 22, 22, soil[3])
    hline(7, 12, 24, soil[4])
    hline(19, 24, 24, soil[3])
    hline(10, 14, 26, soil[4])

    # Cast shadow on the board top extending bottom-right from the spinning top's point
    for sx, sy in [(15, 25), (16, 25), (18, 25), (19, 25), (20, 25), (21, 25), (19, 24), (20, 24)]:
        put(sx, sy, soil[2])
    for sx, sy in [(16, 24), (17, 24), (18, 24), (17, 25)]:
        put(sx, sy, soil[1])

    # 3. Two big tan sycamore wing blades sticking out sideways at the top (cedar ramp)
    # Each column specifies (y_start, [shade_indices...]) showing broad 3/4 top planes,
    # sunlit upper leading ribs, diagonal seed-wing veins, and 1px lower edge thickness.
    left_wing_cols = {
        1: (5, [0, 0, 0, 0]),
        2: (4, [0, 6, 5, 4, 2, 0]),
        3: (3, [0, 6, 6, 5, 5, 4, 2, 0]),
        4: (3, [0, 6, 5, 3, 5, 4, 4, 2, 0]),
        5: (3, [0, 6, 6, 5, 3, 5, 4, 2, 0]),
        6: (3, [0, 6, 5, 5, 4, 3, 4, 2, 0]),
        7: (4, [0, 6, 5, 3, 5, 4, 2, 0]),
        8: (4, [0, 6, 5, 4, 3, 2, 0]),
        9: (5, [0, 6, 5, 4, 2, 0]),
        10: (6, [0, 5, 4, 0]),
        11: (7, [4, 3, 2]),
    }
    for x, (y0, shades) in left_wing_cols.items():
        for dy, s in enumerate(shades):
            put(x, y0 + dy, cedar[s])

    right_wing_cols = {
        20: (7, [2, 1, 1]),
        21: (6, [0, 5, 3, 0]),
        22: (5, [0, 6, 5, 4, 2, 0]),
        23: (4, [0, 6, 5, 4, 3, 2, 0]),
        24: (4, [0, 6, 4, 3, 4, 3, 1, 0]),
        25: (3, [0, 5, 5, 4, 4, 3, 3, 1, 0]),
        26: (3, [0, 5, 5, 4, 3, 4, 3, 1, 0]),
        27: (3, [0, 5, 4, 3, 4, 3, 3, 1, 0]),
        28: (3, [0, 5, 5, 4, 4, 3, 1, 0]),
        29: (4, [0, 5, 4, 3, 1, 0]),
        30: (5, [0, 0, 0, 0]),
    }
    for x, (y0, shades) in right_wing_cols.items():
        for dy, s in enumerate(shades):
            put(x, y0 + dy, cedar[s])

    # 4. Tall wooden spinning top shaped like a sycamore seed pod (floorwood ramp)
    # Standing upright on its point at the center of the round board (y=1..24)
    body_rows = {
        # Central finger-twirl peg with 3/4 top ellipse
        1: (15, [0, 0]),
        2: (14, [0, 5, 4, 0]),
        3: (14, [0, 4, 3, 0]),
        4: (14, [0, 4, 2, 0]),
        # Visible 3/4 elliptical top plane of the seed-pod crown (y=5..9)
        5: (12, [0, 0, 0, 4, 2, 0, 0, 0]),
        6: (11, [0, 5, 5, 2, 3, 1, 1, 3, 2, 0]),
        7: (12, [5, 5, 4, 4, 4, 3, 3, 2]),
        8: (12, [4, 5, 5, 4, 3, 3, 2, 1]),
        9: (12, [2, 3, 4, 4, 3, 2, 1, 1]),
        # Downward-curving 3/4 neck groove & plump ribbed sycamore seed-pod belly (y=10..15)
        10: (10, [0, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 0]),
        11: (10, [0, 4, 5, 4, 3, 4, 3, 2, 3, 2, 1, 0]),
        12: (10, [0, 4, 5, 4, 2, 4, 3, 1, 2, 1, 1, 0]),
        13: (10, [0, 3, 4, 4, 2, 3, 2, 1, 2, 1, 1, 0]),
        14: (11, [0, 4, 4, 3, 3, 2, 2, 1, 1, 0]),
        15: (11, [0, 3, 4, 3, 2, 2, 1, 1, 1, 0]),
        # Turned lower collar & long tapering conical spinning spindle down to the point (y=16..24)
        16: (12, [0, 2, 2, 1, 1, 1, 1, 0]),
        17: (12, [0, 4, 5, 3, 2, 1, 1, 0]),
        18: (13, [0, 4, 3, 2, 1, 0]),
        19: (13, [0, 4, 3, 2, 1, 0]),
        20: (14, [0, 4, 2, 0]),
        21: (14, [0, 4, 2, 0]),
        22: (14, [0, 3, 1, 0]),
        23: (15, [0, 0]),
        24: (15, [0, 0]),
    }
    for y, (x0, shades) in body_rows.items():
        for dx, s in enumerate(shades):
            put(x0 + dx, y, fw[s])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-spinning-sycamore-toy"
    img = draw_sycamore_spinning_top()
    verify_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()