import os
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PALETTE_RGB: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in ramp] for name, ramp in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgb for ramp in PALETTE_RGB.values() for rgb in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = PALETTE_RGB[ramp][idx]
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def validate_sprite(img: Image.Image, size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != size:
        raise ValueError(f"{sprite_id}: expected size {size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_forge_leaf_springs() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # Soft opaque ground contact shadow under the bowed belly
    draw.line([(8, 14), (23, 14)], fill=col("kuro", 1))
    draw.line([(10, 14), (21, 14)], fill=col("kuro", 0))
    draw.line([(9, 13), (10, 13)], fill=col("kuro", 1))
    draw.line([(21, 13), (22, 13)], fill=col("kuro", 1))

    # Shallow smile-arc vertical offset dy(x) across x = 4..27
    def arc_dy(x: int) -> int:
        if 10 <= x <= 21:
            return 0
        if 7 <= x <= 9 or 22 <= x <= 24:
            return -1
        if 5 <= x <= 6 or 25 <= x <= 26:
            return -2
        return -3

    # 3/4 top plane of the broad blue-steel main leaf (3 interior rows + top outline)
    for x in range(4, 28):
        yt = 4 + arc_dy(x)
        put(img, x, yt, col("tile", 0))
        put(img, x, yt + 1, col("tile", 5) if x < 20 else col("tile", 4))
        if x < 13:
            c_mid = col("tile", 5)
        elif x < 23:
            c_mid = col("tile", 4)
        else:
            c_mid = col("tile", 3)
        put(img, x, yt + 2, c_mid)
        put(img, x, yt + 3, col("tile", 6) if x < 19 else col("tile", 5))

    # 5 stacked thin blue-steel strips on the front face, stepping shorter downward
    strips = [
        # (x_start, x_end, row_offset_from_yt, left_shade, right_shade, tip_glint)
        (4, 27, 4, 3, 2, 4),
        (5, 26, 5, 5, 4, 6),
        (7, 24, 6, 3, 2, 4),
        (9, 22, 7, 5, 4, 6),
        (11, 20, 8, 3, 2, 5),
    ]

    lowest_y: dict[int, int] = {}
    for xs, xe, roff, s_left, s_right, s_tip in strips:
        for x in range(xs, xe + 1):
            y = 4 + arc_dy(x) + roff
            if x == xs:
                shade = s_tip
            elif x < 18:
                shade = s_left
            else:
                shade = s_right
            put(img, x, y, col("tile", shade))
            lowest_y[x] = y

        # Stepped dark end-caps in tile[0] at both cut ends of each strip
        y_left_cap = 4 + arc_dy(max(4, xs)) + roff
        y_right_cap = 4 + arc_dy(min(27, xe)) + roff
        if xs > 4:
            put(img, xs - 1, y_left_cap, col("tile", 0))
        if xe < 27:
            put(img, xe + 1, y_right_cap, col("tile", 0))

    # Bottom outline hugging the stepped underside of all 5 leaves
    for x in range(4, 28):
        yb = lowest_y[x] + 1
        put(img, x, yb, col("tile", 0))

    # Ensure airtight stepped transitions where curve + leaf step drop by 2px
    for x in range(4, 27):
        yb_cur = lowest_y[x] + 1
        yb_nxt = lowest_y[x + 1] + 1
        if yb_nxt > yb_cur + 1:
            for y_fill in range(yb_cur + 1, yb_nxt):
                put(img, x, y_fill, col("tile", 0))
        elif yb_cur > yb_nxt + 1:
            for y_fill in range(yb_nxt + 1, yb_cur):
                put(img, x + 1, y_fill, col("tile", 0))

    # Curled eye loop at left raised end (x = 0..4, with 3/4 cylinder top + open loop hole)
    for x in range(1, 5):
        put(img, x, 1, col("tile", 0))
    left_eye_pixels = [
        (0, 2, 0), (1, 2, 5), (2, 2, 6), (3, 2, 5), (4, 2, 5),
        (0, 3, 0), (1, 3, 6), (2, 3, 5), (3, 3, 4), (4, 3, 5),
        (0, 4, 0), (1, 4, 5), (2, 4, 6), (3, 4, 5), (4, 4, 6),
        (0, 5, 0), (1, 5, 5), (2, 5, 0), (3, 5, 1), (4, 5, 3),
        (0, 6, 0), (1, 6, 4),            (3, 6, 0), (4, 6, 3),
        (0, 7, 0), (1, 7, 3), (2, 7, 3), (3, 7, 2), (4, 7, 0),
                   (1, 8, 0), (2, 8, 0), (3, 8, 0),
    ]
    for x, y, s in left_eye_pixels:
        put(img, x, y, col("tile", s))
    put(img, 2, 6, TRANSPARENT)

    # Curled eye loop at right raised end (x = 27..31, shaded darker on right)
    for x in range(27, 31):
        put(img, x, 1, col("tile", 0))
    right_eye_pixels = [
        (27, 2, 4), (28, 2, 5), (29, 2, 5), (30, 2, 4), (31, 2, 0),
        (27, 3, 4), (28, 3, 4), (29, 3, 5), (30, 3, 3), (31, 3, 0),
        (27, 4, 5), (28, 4, 4), (29, 4, 5), (30, 4, 4), (31, 4, 0),
        (27, 5, 2), (28, 5, 1), (29, 5, 0), (30, 5, 3), (31, 5, 0),
        (27, 6, 2), (28, 6, 0),             (30, 6, 2), (31, 6, 0),
        (27, 7, 0), (28, 7, 2), (29, 7, 2), (30, 7, 1), (31, 7, 0),
                    (28, 8, 0), (29, 8, 0), (30, 8, 0),
    ]
    for x, y, s in right_eye_pixels:
        put(img, x, y, col("tile", s))
    put(img, 29, 6, TRANSPARENT)

    # Forged dark-iron center clamp & top bolt head at x = 14..17
    put(img, 15, 3, col("kuro", 0))
    put(img, 16, 3, col("kuro", 0))
    put(img, 14, 4, col("kuro", 0))
    put(img, 15, 4, col("kuro", 7))
    put(img, 16, 4, col("kuro", 5))
    put(img, 17, 4, col("kuro", 0))

    clamp_top_rows = [
        (5, 4, 3),
        (6, 5, 4),
        (7, 6, 5),
    ]
    for y, s_l, s_r in clamp_top_rows:
        put(img, 14, y, col("kuro", 0))
        put(img, 15, y, col("kuro", s_l))
        put(img, 16, y, col("kuro", s_r))
        put(img, 17, y, col("kuro", 0))

    for y in range(8, 13):
        put(img, 14, y, col("kuro", 0))
        put(img, 15, y, col("kuro", 5 if y % 2 == 1 else 4))
        put(img, 16, y, col("kuro", 3 if y % 2 == 1 else 2))
        put(img, 17, y, col("kuro", 0))

    for x in range(14, 18):
        put(img, x, 13, col("kuro", 0))

    return img


def draw_iron_bath_feet() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    rng = random.Random(104729)

    # Soft opaque contact shadow under the wooden sand mold tray
    draw.line([(1, 15), (30, 15)], fill=col("darkwood", 1))
    draw.line([(2, 15), (29, 15)], fill=col("darkwood", 0))

    # Wooden foundry sand mold tray (3/4 top-down view: x = 0..31, y = 2..14)
    # Back wall outline and top edge
    draw.line([(1, 2), (30, 2)], fill=col("wood", 0))
    draw.line([(2, 3), (15, 3)], fill=col("wood", 5))
    draw.line([(16, 3), (29, 3)], fill=col("wood", 4))

    # Side wooden walls (y = 4..11)
    for y in range(4, 12):
        put(img, 0, y, col("wood", 0))
        put(img, 1, y, col("wood", 5 if y < 9 else 4))
        put(img, 30, y, col("wood", 3))
        put(img, 31, y, col("wood", 0))

    # Molding sand bed inside tray (x = 2..29, y = 4..11)
    for y in range(4, 12):
        for x in range(2, 30):
            if y == 4:
                s = 2 if x < 16 else 1
            elif x == 2:
                s = 2
            else:
                base = 4 if (x + y < 20) else 3
                jitter = rng.choice([-1, 0, 0, 0, 1])
                s = max(2, min(4, base + jitter))
                if x < 12 and y < 7 and rng.random() < 0.12:
                    s = 5
            put(img, x, y, col("straw", s))

    # Front wooden rim top plane (y = 12), front plank face (y = 13), bottom outline (y = 14)
    draw.line([(3, 12), (16, 12)], fill=col("wood", 5))
    draw.line([(4, 12), (9, 12)], fill=col("wood", 6))
    draw.line([(17, 12), (28, 12)], fill=col("wood", 4))

    for x in range(3, 29):
        shade = 3 if x < 18 else 2
        put(img, x, 13, col("wood", shade))
    for gx in (5, 6, 7, 14, 15):
        put(img, gx, 13, col("wood", 4))
    for kx in (11, 21, 22):
        put(img, kx, 13, col("wood", 1))

    draw.line([(3, 14), (28, 14)], fill=col("wood", 0))

    # Iron foundry flask corner brackets on all 4 corners of the tray
    # Back-left corner
    for x in range(0, 3):
        put(img, x, 2, col("kuro", 0))
    put(img, 0, 3, col("kuro", 0))
    put(img, 1, 3, col("kuro", 5))
    put(img, 2, 3, col("kuro", 4))
    put(img, 0, 4, col("kuro", 0))
    put(img, 1, 4, col("kuro", 4))

    # Back-right corner
    for x in range(29, 32):
        put(img, x, 2, col("kuro", 0))
    put(img, 29, 3, col("kuro", 3))
    put(img, 30, 3, col("kuro", 4))
    put(img, 31, 3, col("kuro", 0))
    put(img, 30, 4, col("kuro", 3))
    put(img, 31, 4, col("kuro", 0))

    # Front-left corner
    put(img, 0, 11, col("kuro", 0))
    put(img, 1, 11, col("kuro", 4))
    put(img, 0, 12, col("kuro", 0))
    put(img, 1, 12, col("kuro", 5))
    put(img, 2, 12, col("kuro", 4))
    put(img, 0, 13, col("kuro", 0))
    put(img, 1, 13, col("kuro", 3))
    put(img, 2, 13, col("kuro", 2))
    for x in range(0, 3):
        put(img, x, 14, col("kuro", 0))

    # Front-right corner
    put(img, 30, 11, col("kuro", 3))
    put(img, 31, 11, col("kuro", 0))
    put(img, 29, 12, col("kuro", 3))
    put(img, 30, 12, col("kuro", 4))
    put(img, 31, 12, col("kuro", 0))
    put(img, 29, 13, col("kuro", 2))
    put(img, 30, 13, col("kuro", 1))
    put(img, 31, 13, col("kuro", 0))
    for x in range(29, 32):
        put(img, x, 14, col("kuro", 0))

    # Four cast-iron clawed lion-paw feet lying in a row on the sand mold tray
    paw_origins = [3, 10, 17, 24]
    for x0 in paw_origins:
        # Recessed sand mold cavity & contact shadow around each splayed paw
        put(img, x0 - 1, 8, col("straw", 1))
        put(img, x0 - 1, 9, col("straw", 1))
        put(img, x0 + 5, 7, col("straw", 1))
        put(img, x0 + 5, 8, col("straw", 0))
        put(img, x0 + 5, 9, col("straw", 0))
        put(img, x0 + 5, 10, col("straw", 1))
        put(img, x0 + 1, 10, col("straw", 1))
        put(img, x0 + 3, 10, col("straw", 1))
        put(img, x0 + 1, 11, col("straw", 2))
        put(img, x0 + 3, 11, col("straw", 1))

        # Flat rectangular top mounting plate (3/4 top plane: y = 1..4)
        for dx in range(5):
            put(img, x0 + dx, 1, col("steel", 0))

        # Plate top surface row 1
        put(img, x0 + 0, 2, col("steel", 0))
        put(img, x0 + 1, 2, col("steel", 6))
        put(img, x0 + 2, 2, col("steel", 5))
        put(img, x0 + 3, 2, col("steel", 4))
        put(img, x0 + 4, 2, col("steel", 0))

        # Plate top surface row 2 with center mounting hole dimple
        put(img, x0 + 0, 3, col("steel", 0))
        put(img, x0 + 1, 3, col("steel", 5))
        put(img, x0 + 2, 3, col("steel", 2))
        put(img, x0 + 3, 3, col("steel", 4))
        put(img, x0 + 4, 3, col("steel", 0))

        # Plate crisp front bevel lip
        put(img, x0 + 0, 4, col("steel", 0))
        put(img, x0 + 1, 4, col("steel", 6))
        put(img, x0 + 2, 4, col("steel", 5))
        put(img, x0 + 3, 4, col("steel", 3))
        put(img, x0 + 4, 4, col("steel", 0))

        # Undercut shadow beneath flat plate (y = 5)
        put(img, x0 + 0, 5, col("steel", 0))
        put(img, x0 + 1, 5, col("steel", 2))
        put(img, x0 + 2, 5, col("steel", 1))
        put(img, x0 + 3, 5, col("steel", 1))
        put(img, x0 + 4, 5, col("steel", 0))

        # Curved lion ankle & upper knuckle pad (y = 6..7)
        put(img, x0 + 0, 6, col("steel", 0))
        put(img, x0 + 1, 6, col("steel", 5))
        put(img, x0 + 2, 6, col("steel", 4))
        put(img, x0 + 3, 6, col("steel", 2))
        put(img, x0 + 4, 6, col("steel", 0))

        put(img, x0 + 0, 7, col("steel", 1))
        put(img, x0 + 1, 7, col("steel", 5))
        put(img, x0 + 2, 7, col("steel", 5))
        put(img, x0 + 3, 7, col("steel", 3))
        put(img, x0 + 4, 7, col("steel", 0))

        # Three distinct splayed lion toes & sharp claws separated by dark clefts (y = 8..11)
        put(img, x0 + 0, 8, col("steel", 4))
        put(img, x0 + 1, 8, col("steel", 0))
        put(img, x0 + 2, 8, col("steel", 5))
        put(img, x0 + 3, 8, col("steel", 0))
        put(img, x0 + 4, 8, col("steel", 3))

        put(img, x0 + 0, 9, col("steel", 6))
        put(img, x0 + 1, 9, col("steel", 0))
        put(img, x0 + 2, 9, col("steel", 4))
        put(img, x0 + 3, 9, col("steel", 0))
        put(img, x0 + 4, 9, col("steel", 5))

        # Side claw tips end at y = 10; longer center claw juts forward to y = 10..11
        put(img, x0 + 0, 10, col("steel", 0))
        put(img, x0 + 2, 10, col("steel", 6))
        put(img, x0 + 4, 10, col("steel", 0))

        put(img, x0 + 2, 11, col("steel", 0))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-leaf-springs", (32, 16), draw_forge_leaf_springs()),
        ("fa-iron-bath-feet", (32, 16), draw_iron_bath_feet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()