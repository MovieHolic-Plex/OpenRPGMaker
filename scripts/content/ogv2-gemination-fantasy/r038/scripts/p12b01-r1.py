import math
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 <= x2:
        draw.line([(x1, y), (x2, y)], fill=color)


def draw_horned_helmet_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = RAMP["steel"]
    br = RAMP["yellow"]
    bl = RAMP["blue"]
    sh = RAMP["asphalt"]

    # 1. Soft opaque contact shadow under the rounded helmet bowl base (no horns touch ground)
    hline(draw, 10, 21, 28, sh[1])
    hline(draw, 12, 19, 28, sh[0])
    hline(draw, 9, 22, 29, sh[1])
    hline(draw, 11, 20, 29, sh[0])
    hline(draw, 11, 20, 30, sh[1])
    hline(draw, 13, 18, 30, sh[0])

    # 2. Upturned iron helmet bowl silhouette & spherical top-left lit steel dome
    bowl_spans = {
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
        22: (8, 23),
        23: (8, 23),
        24: (9, 22),
        25: (9, 22),
        26: (10, 21),
        27: (11, 20),
        28: (13, 18),
    }

    for y, (xl, xr) in bowl_spans.items():
        if y == 28:
            hline(draw, xl, xr, y, st[0])
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 27 and x in (12, 19)):
                set_px(img, x, y, st[0])
            else:
                d = math.hypot(x - 11.0, (y - 21.0) * 1.15)
                if d < 1.5:
                    col = st[6]
                elif d < 3.4:
                    col = st[5]
                elif d < 6.0:
                    col = st[4]
                elif d < 8.6:
                    col = st[3]
                elif d < 11.0:
                    col = st[2]
                else:
                    col = st[1]
                if y == 27:
                    col = st[2] if x <= 15 else st[1]
                set_px(img, x, y, col)

    # Central vertical forged dwarven ridge down the upturned dome
    for y in range(20, 27):
        set_px(img, 15, y, st[4] if y <= 24 else st[3])
        set_px(img, 16, y, st[2] if y <= 23 else st[1])

    # 3. Back/side elliptical rim and hollow dark concave interior corners of the open mouth
    # y = 12 (back-side rim wrapping behind the cloth pile)
    set_px(img, 8, 12, st[0])
    set_px(img, 9, 12, st[3])
    set_px(img, 22, 12, st[2])
    set_px(img, 23, 12, st[0])

    # y = 13..14 (side rims + visible hollow dark helmet interior flanking the cloth)
    set_px(img, 7, 13, st[0])
    set_px(img, 8, 13, st[4])
    set_px(img, 9, 13, st[0])
    set_px(img, 22, 13, st[1])
    set_px(img, 23, 13, st[3])
    set_px(img, 24, 13, st[0])

    set_px(img, 7, 14, st[0])
    set_px(img, 8, 14, st[5])
    set_px(img, 9, 14, st[1])
    set_px(img, 22, 14, st[2])
    set_px(img, 23, 14, st[3])
    set_px(img, 24, 14, st[0])

    # 4. Mound of 3 stacked folded blue linen towels heaped inside and above the open mouth
    # --- Bottom Towel (Towel 1, y = 12..16, U-fold bend on LEFT) ---
    set_px(img, 10, 12, bl[0])
    hline(draw, 11, 20, 12, bl[1])
    set_px(img, 21, 12, bl[0])

    set_px(img, 10, 13, bl[0])
    hline(draw, 11, 16, 13, bl[4])
    hline(draw, 17, 20, 13, bl[3])
    set_px(img, 21, 13, bl[0])

    set_px(img, 10, 14, bl[0])
    set_px(img, 11, 14, bl[3])  # continuous rounded U-fold on left
    hline(draw, 12, 19, 14, bl[1])  # inner horizontal towel crease
    set_px(img, 20, 14, bl[2])
    set_px(img, 21, 14, bl[0])

    set_px(img, 11, 15, bl[0])
    hline(draw, 12, 16, 15, bl[3])
    hline(draw, 17, 19, 15, bl[2])
    set_px(img, 20, 15, bl[0])

    hline(draw, 13, 18, 16, bl[0])  # deep tuck crease right behind front helmet rim

    # --- Middle Towel (Towel 2, y = 8..11, U-fold bend on RIGHT) ---
    hline(draw, 9, 10, 8, bl[0])
    hline(draw, 11, 19, 8, bl[1])  # overlap shadow under Top Towel
    hline(draw, 20, 21, 8, bl[0])

    set_px(img, 9, 9, bl[0])
    hline(draw, 10, 11, 9, bl[5])
    hline(draw, 12, 16, 9, bl[4])
    hline(draw, 17, 21, 9, bl[3])
    set_px(img, 22, 9, bl[0])

    set_px(img, 9, 10, bl[0])
    hline(draw, 10, 18, 10, bl[1])  # inner horizontal crease stopping before right U-bend
    hline(draw, 19, 20, 10, bl[3])  # rounded U-fold loop on right
    set_px(img, 21, 10, bl[2])
    set_px(img, 22, 10, bl[0])

    set_px(img, 9, 11, bl[0])
    hline(draw, 10, 15, 11, bl[3])
    hline(draw, 16, 20, 11, bl[2])
    set_px(img, 21, 11, bl[1])
    set_px(img, 22, 11, bl[0])

    # --- Top Towel (Towel 3, y = 2..7, clear 3/4 sunlit top plane + U-fold bend on LEFT) ---
    hline(draw, 12, 19, 2, bl[0])

    hline(draw, 10, 11, 3, bl[0])
    hline(draw, 12, 15, 3, bl[5])
    hline(draw, 16, 18, 3, bl[4])
    set_px(img, 19, 3, bl[3])
    set_px(img, 20, 3, bl[0])

    set_px(img, 10, 4, bl[0])
    hline(draw, 11, 14, 4, bl[5])
    set_px(img, 15, 4, bl[4])
    set_px(img, 16, 4, bl[3])  # subtle soft textile crease on top plane
    set_px(img, 17, 4, bl[4])
    hline(draw, 18, 20, 4, bl[3])
    set_px(img, 21, 4, bl[0])

    set_px(img, 10, 5, bl[0])
    hline(draw, 11, 15, 5, bl[5])  # crisp front-top folded edge highlight
    set_px(img, 16, 5, bl[4])
    set_px(img, 17, 5, bl[3])
    hline(draw, 18, 19, 5, bl[4])
    set_px(img, 20, 5, bl[3])
    set_px(img, 21, 5, bl[0])

    set_px(img, 10, 6, bl[0])
    hline(draw, 11, 12, 6, bl[4])  # rounded left U-fold bend
    hline(draw, 13, 19, 6, bl[1])  # inner horizontal towel crease
    set_px(img, 20, 6, bl[2])
    set_px(img, 21, 6, bl[0])

    set_px(img, 10, 7, bl[0])
    hline(draw, 11, 15, 7, bl[3])
    hline(draw, 16, 19, 7, bl[2])
    set_px(img, 20, 7, bl[1])
    set_px(img, 21, 7, bl[0])

    # 5. Front elliptical rolled iron rim & dwarven bronze brow-band across the bowl front
    y_lip = {
        8: 14,
        9: 15,
        10: 15,
        11: 16,
        12: 16,
        13: 17,
        14: 17,
        15: 17,
        16: 17,
        17: 17,
        18: 17,
        19: 16,
        20: 16,
        21: 15,
        22: 15,
        23: 14,
    }

    for x, yl in y_lip.items():
        # Top-facing rolled iron rim lip
        if x in (9, 10, 11):
            lip_col = st[6]
        elif x in (8, 12, 13, 14, 15):
            lip_col = st[5]
        elif x in (16, 17, 18, 19):
            lip_col = st[4]
        elif x in (20, 21, 22):
            lip_col = st[3]
        else:
            lip_col = st[2]
        set_px(img, x, yl, lip_col)

        # Lower face of rolled iron rim
        if 9 <= x <= 22:
            if x <= 12:
                mid_col = st[4]
            elif x <= 17:
                mid_col = st[3]
            else:
                mid_col = st[2]
            set_px(img, x, yl + 1, mid_col)

            # Dwarven bronze brow-band connecting left & right horn collars
            if x <= 11:
                br_col = br[4]
            elif x <= 15:
                br_col = br[3]
            elif x <= 19:
                br_col = br[2]
            else:
                br_col = br[1]
            set_px(img, x, yl + 2, br_col)

            # Relief shadow directly beneath the brow-band
            set_px(img, x, yl + 3, st[2] if x <= 15 else st[1])

    # 6. Two thick blunt bronze horns curving sideways and UP (never down)
    # --- Left Horn & Bronze Mounting Collar (x = 1..8, y = 6..21) ---
    # Blunt flat-topped tip (3/4 top cap visible at y = 7)
    hline(draw, 2, 4, 6, br[0])
    left_horn_rows = {
        7: [(1, br[0]), (2, br[4]), (3, br[4]), (4, br[3]), (5, br[0])],
        8: [(1, br[0]), (2, br[5]), (3, br[4]), (4, br[2]), (5, br[0])],
        9: [(1, br[0]), (2, br[4]), (3, br[3]), (4, br[1]), (5, br[0])],
        10: [(1, br[0]), (2, br[4]), (3, br[2]), (4, br[2]), (5, br[0])],
        11: [(1, br[0]), (2, br[4]), (3, br[3]), (4, br[1]), (5, br[0])],
        12: [(1, br[0]), (2, br[4]), (3, br[3]), (4, br[2]), (5, br[0])],
        13: [(1, br[0]), (2, br[4]), (3, br[3]), (4, br[2]), (5, br[0])],
        14: [(1, br[0]), (2, br[4]), (3, br[3]), (4, br[3]), (5, br[0])],
        15: [(1, br[0]), (2, br[3]), (3, br[4]), (4, br[4]), (5, br[3]), (6, br[0])],
        16: [(1, br[0]), (2, br[3]), (3, br[4]), (4, br[4]), (5, br[3]), (6, br[2]), (7, br[4]), (8, br[0])],
        17: [(2, br[0]), (3, br[3]), (4, br[3]), (5, br[2]), (6, br[1]), (7, br[3]), (8, br[4])],
        18: [(2, br[0]), (3, br[2]), (4, br[2]), (5, br[2]), (6, br[1]), (7, br[3]), (8, br[0])],
        19: [(3, br[0]), (4, br[1]), (5, br[1]), (6, br[1]), (7, br[2]), (8, br[0])],
        20: [(4, br[0]), (5, br[0]), (6, br[0]), (7, br[1]), (8, br[0])],
        21: [(7, br[0])],
    }
    for y, pixels in left_horn_rows.items():
        for x, col in pixels:
            set_px(img, x, y, col)

    # --- Right Horn & Bronze Mounting Collar (x = 23..30, y = 6..21, top-left lit) ---
    hline(draw, 27, 29, 6, br[0])
    right_horn_rows = {
        7: [(26, br[0]), (27, br[4]), (28, br[4]), (29, br[3]), (30, br[0])],
        8: [(26, br[0]), (27, br[4]), (28, br[3]), (29, br[2]), (30, br[0])],
        9: [(26, br[0]), (27, br[3]), (28, br[2]), (29, br[1]), (30, br[0])],
        10: [(26, br[0]), (27, br[4]), (28, br[2]), (29, br[1]), (30, br[0])],
        11: [(26, br[0]), (27, br[3]), (28, br[2]), (29, br[1]), (30, br[0])],
        12: [(26, br[0]), (27, br[3]), (28, br[2]), (29, br[1]), (30, br[0])],
        13: [(26, br[0]), (27, br[3]), (28, br[2]), (29, br[1]), (30, br[0])],
        14: [(26, br[0]), (27, br[4]), (28, br[3]), (29, br[1]), (30, br[0])],
        15: [(25, br[0]), (26, br[3]), (27, br[4]), (28, br[3]), (29, br[2]), (30, br[0])],
        16: [(23, br[0]), (24, br[3]), (25, br[1]), (26, br[3]), (27, br[3]), (28, br[2]), (29, br[1]), (30, br[0])],
        17: [(23, br[2]), (24, br[3]), (25, br[1]), (26, br[2]), (27, br[2]), (28, br[1]), (29, br[0])],
        18: [(23, br[0]), (24, br[2]), (25, br[1]), (26, br[2]), (27, br[1]), (28, br[1]), (29, br[0])],
        19: [(23, br[0]), (24, br[1]), (25, br[1]), (26, br[1]), (27, br[1]), (28, br[0])],
        20: [(23, br[0]), (24, br[1]), (25, br[0]), (26, br[0]), (27, br[0])],
        21: [(24, br[0])],
    }
    for y, pixels in right_horn_rows.items():
        for x, col in pixels:
            set_px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel ({x}, {y}) RGB {(r, g, b)} #{r:02x}{g:02x}{b:02x} not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-dwarven-horned-helmet-basket"
    img = draw_horned_helmet_basket()
    validate_sprite(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()