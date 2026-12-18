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


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed = set()
    for ramp in PALETTE.values():
        for hex_code in ramp:
            r, g, b, _ = hex_to_rgba(hex_code)
            allowed.add((r, g, b))
    return allowed


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_leaf(
    img: Image.Image,
    poly: list[tuple[int, int]],
    base_pt: tuple[float, float],
    tip_pt: tuple[float, float],
    fol: list[tuple[int, int, int, int]],
    is_back: bool = False,
) -> None:
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.polygon(poly, fill=255)

    bx, by = base_pt
    tx, ty = tip_pt
    vx, vy = tx - bx, ty - by
    vlen = math.hypot(vx, vy) or 1.0
    ux, uy = vx / vlen, vy / vlen
    # Normal pointing toward top-left light (-0.707, -0.707)
    n1x, n1y = -uy, ux
    n2x, n2y = uy, -ux
    if (n1x * -0.7 + n1y * -0.7) >= (n2x * -0.7 + n2y * -0.7):
        nx, ny = n1x, n1y
    else:
        nx, ny = n2x, n2y

    interior = set()
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x, y)) > 0:
                interior.add((x, y))

    # 4-connected material outline in foliage[0]
    for (x, y) in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ox, oy = x + dx, y + dy
            if (ox, oy) not in interior and 0 <= ox < w and 0 <= oy < h:
                put_px(img, ox, oy, fol[0])

    # Shade 3/4 leaf top plane, midrib, and lower thickness bevel
    for (x, y) in interior:
        px, py = x - bx, y - by
        t = (px * ux + py * uy) / vlen
        side = px * nx + py * ny

        if is_back:
            if abs(side) < 0.45 and 0.15 < t < 0.85:
                shade = fol[4]
            elif side >= 0.45:
                shade = fol[4] if t < 0.65 else fol[3]
            elif side >= -0.45:
                shade = fol[3]
            else:
                shade = fol[2] if side > -1.3 else fol[1]
        else:
            if abs(side) < 0.42 and 0.12 < t < 0.88:
                shade = fol[5]
            elif side >= 0.9:
                shade = fol[6] if 0.22 <= t <= 0.68 else fol[5]
            elif side >= 0.15:
                shade = fol[5] if 0.18 <= t <= 0.78 else fol[4]
            elif side >= -0.65:
                shade = fol[3]
            elif side >= -1.35:
                shade = fol[2]
            else:
                shade = fol[1]
        put_px(img, x, y, shade)


def draw_outlined_spine(
    img: Image.Image,
    points: list[tuple[int, int, tuple[int, int, int, int]]],
    outline_rgba: tuple[int, int, int, int],
) -> None:
    coords = {(x, y) for (x, y, _) in points}
    for (x, y, _) in points:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in coords:
                put_px(img, nx, ny, outline_rgba)
    for (x, y, col) in points:
        put_px(img, x, y, col)


def draw_splayed_teasel() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = [hex_to_rgba(c) for c in PALETTE["foliage"]]
    mos = [hex_to_rgba(c) for c in PALETTE["moss"]]
    ced = [hex_to_rgba(c) for c in PALETTE["cedar"]]
    soi = [hex_to_rgba(c) for c in PALETTE["soil"]]

    # 1. Soft opaque ground contact shadow under rosette and low-bent teasel head
    draw.ellipse([4, 25, 18, 29], fill=soi[1])
    draw.rectangle([17, 26, 22, 28], fill=soi[1])
    draw.ellipse([20, 25, 29, 29], fill=soi[1])
    draw.ellipse([6, 26, 16, 28], fill=soi[0])
    draw.ellipse([21, 26, 28, 28], fill=soi[0])

    # 2. Rear pointed green leaves (3/4 top-down rosette back layer)
    draw_leaf(
        img,
        [(10, 20), (7, 16), (3, 14), (6, 19), (9, 21)],
        (10.0, 20.5),
        (3.0, 14.0),
        fol,
        is_back=True,
    )
    draw_leaf(
        img,
        [(12, 20), (15, 15), (19, 12), (17, 17), (13, 21)],
        (12.5, 20.5),
        (19.0, 12.0),
        fol,
        is_back=True,
    )
    draw_leaf(
        img,
        [(13, 22), (17, 22), (20, 24), (16, 25), (13, 24)],
        (13.0, 23.0),
        (20.0, 24.5),
        fol,
        is_back=True,
    )

    # 3. Woody-olive stems (upright stem + arching splayed stem bent toward ground)
    # Clasping opposite stem leaves on upright stem
    draw_leaf(
        img,
        [(9, 16), (7, 15), (5, 15), (7, 17), (9, 17)],
        (9.0, 16.5),
        (5.0, 15.0),
        fol,
        is_back=False,
    )
    draw_leaf(
        img,
        [(12, 16), (14, 15), (15, 15), (14, 17), (12, 17)],
        (12.0, 16.5),
        (15.0, 15.0),
        fol,
        is_back=True,
    )

    # Upright stem (x=9..12, y=14..22)
    for y in range(14, 23):
        put_px(img, 9, y, mos[0])
        put_px(img, 10, y, mos[4] if y > 15 else mos[3])
        put_px(img, 11, y, mos[2] if y > 15 else mos[1])
        put_px(img, 12, y, mos[0])
    put_px(img, 10, 17, mos[5])
    put_px(img, 10, 19, mos[5])
    # Tiny stem prickles
    put_px(img, 8, 18, mos[0])
    put_px(img, 13, 19, mos[0])

    # Arching splayed stem leading to the low-bent teasel head
    bent_stem_cols = {
        12: [(20, mos[0]), (21, mos[4]), (22, mos[2]), (23, mos[0])],
        13: [(19, mos[0]), (20, mos[4]), (21, mos[2]), (22, mos[0])],
        14: [(18, mos[0]), (19, mos[5]), (20, mos[3]), (21, mos[1]), (22, mos[0])],
        15: [(18, mos[0]), (19, mos[5]), (20, mos[2]), (21, mos[0])],
        16: [(18, mos[0]), (19, mos[4]), (20, mos[2]), (21, mos[0])],
        17: [(18, mos[0]), (19, mos[4]), (20, mos[1]), (21, mos[0])],
        18: [(18, mos[0]), (19, mos[4]), (20, mos[2]), (21, mos[1]), (22, mos[0])],
        19: [(19, mos[0]), (20, mos[3]), (21, mos[1]), (22, mos[0])],
    }
    for sx, col_pixels in bent_stem_cols.items():
        for sy, scol in col_pixels:
            put_px(img, sx, sy, scol)

    # 4. Front pointed green rosette leaves (3/4 top-down planes)
    draw_leaf(
        img,
        [(10, 21), (6, 20), (2, 21), (6, 23), (10, 23)],
        (10.0, 22.0),
        (2.0, 21.0),
        fol,
        is_back=False,
    )
    draw_leaf(
        img,
        [(11, 22), (7, 24), (4, 28), (8, 27), (11, 25)],
        (11.0, 23.5),
        (4.0, 28.0),
        fol,
        is_back=False,
    )
    draw_leaf(
        img,
        [(12, 22), (15, 24), (17, 28), (14, 27), (11, 25)],
        (12.0, 23.5),
        (17.0, 28.0),
        fol,
        is_back=False,
    )

    # Central leaf whorl overlap tying stems into rosette
    rosette_knot = [
        (10, 22, fol[5]), (11, 22, fol[4]), (12, 22, fol[3]),
        (10, 23, fol[4]), (11, 23, fol[5]), (12, 23, fol[3]), (13, 23, fol[2]),
        (11, 24, fol[3]), (12, 24, fol[2]),
    ]
    for rx, ry, rcol in rosette_knot:
        put_px(img, rx, ry, rcol)

    # 5. Tall upright tawny teasel head + curving spiky bracts
    # Side upward-curving bracts (drawn behind upright head)
    draw_outlined_spine(
        img,
        [
            (8, 13, mos[3]), (7, 13, mos[4]), (6, 12, mos[4]),
            (5, 11, mos[5]), (4, 10, mos[5]), (4, 9, mos[5]),
        ],
        mos[0],
    )
    draw_outlined_spine(
        img,
        [
            (12, 13, mos[2]), (13, 13, mos[3]), (14, 12, mos[3]),
            (15, 11, mos[4]), (16, 10, mos[4]),
        ],
        mos[0],
    )

    # Upright chunky oval brush head (x=5..15, y=1..14)
    # Top plane (y=2..5, ~33% height) lit from top-left; bristly textured cylinder below (y=6..13)
    upright_rows = {
        1: [(9, 0), (10, 0), (11, 0)],
        2: [(7, 0), (8, 0), (9, 5), (10, 6), (11, 5), (12, 0), (13, 0)],
        3: [(6, 0), (7, 5), (8, 6), (9, 5), (10, 6), (11, 4), (12, 5), (13, 3), (14, 0)],
        4: [(5, 0), (6, 5), (7, 6), (8, 4), (9, 6), (10, 5), (11, 5), (12, 3), (13, 4), (14, 2), (15, 0)],
        5: [(6, 0), (7, 5), (8, 5), (9, 4), (10, 5), (11, 3), (12, 4), (13, 2), (14, 0)],
        6: [(5, 0), (6, 4), (7, 6), (8, 3), (9, 5), (10, 2), (11, 4), (12, 2), (13, 3), (14, 1), (15, 0)],
        7: [(6, 0), (7, 4), (8, 5), (9, 3), (10, 4), (11, 3), (12, 1), (13, 2), (14, 0)],
        8: [(5, 0), (6, 4), (7, 5), (8, 2), (9, 4), (10, 2), (11, 3), (12, 1), (13, 2), (14, 1), (15, 0)],
        9: [(6, 0), (7, 3), (8, 4), (9, 2), (10, 3), (11, 2), (12, 1), (13, 1), (14, 0)],
        10: [(5, 0), (6, 3), (7, 4), (8, 2), (9, 3), (10, 1), (11, 3), (12, 1), (13, 2), (14, 0)],
        11: [(6, 0), (7, 2), (8, 3), (9, 2), (10, 2), (11, 1), (12, 2), (13, 1), (14, 0)],
        12: [(6, 0), (7, 0), (8, 2), (9, 2), (10, 1), (11, 2), (12, 1), (13, 0)],
        13: [(7, 0), (8, 0), (9, 1), (10, 1), (11, 1), (12, 0)],
        14: [(9, 0), (10, 0), (11, 0)],
    }
    for uy, row_data in upright_rows.items():
        for ux, shade_idx in row_data:
            put_px(img, ux, uy, ced[shade_idx])

    # Front short bract cupping upright head base
    draw_outlined_spine(
        img,
        [(10, 14, mos[3]), (10, 13, mos[4])],
        mos[0],
    )

    # 6. Second tawny teasel head bent low over the ground (x=19..30, y=16..25)
    # Upper and lower spiky bracts flaring from base of bent head
    draw_outlined_spine(
        img,
        [(19, 19, mos[4]), (20, 17, mos[4]), (21, 16, mos[5]), (22, 15, mos[5])],
        mos[0],
    )
    draw_outlined_spine(
        img,
        [(19, 22, mos[2]), (20, 23, mos[3]), (21, 24, mos[3])],
        mos[0],
    )

    # Chunky oval brush head bent low over ground shadow
    # Top plane (y=17..20, ~40% height) lit brightly; lower front face (y=21..24) shaded darker
    bent_rows = {
        16: [(22, 0), (24, 0), (26, 0)],
        17: [(20, 0), (21, 0), (22, 5), (23, 0), (24, 5), (25, 0), (26, 4), (27, 0), (28, 0)],
        18: [(19, 0), (20, 5), (21, 6), (22, 6), (23, 5), (24, 6), (25, 4), (26, 5), (27, 4), (28, 3), (29, 0)],
        19: [(19, 0), (20, 5), (21, 5), (22, 4), (23, 6), (24, 4), (25, 5), (26, 3), (27, 5), (28, 3), (29, 2), (30, 0)],
        20: [(19, 0), (20, 4), (21, 5), (22, 3), (23, 5), (24, 3), (25, 4), (26, 3), (27, 4), (28, 2), (29, 3), (30, 0)],
        21: [(19, 0), (20, 3), (21, 4), (22, 2), (23, 4), (24, 2), (25, 3), (26, 2), (27, 3), (28, 1), (29, 2), (30, 0)],
        22: [(19, 0), (20, 2), (21, 3), (22, 2), (23, 3), (24, 1), (25, 3), (26, 1), (27, 2), (28, 1), (29, 1), (30, 0)],
        23: [(20, 0), (21, 2), (22, 1), (23, 2), (24, 1), (25, 2), (26, 1), (27, 2), (28, 1), (29, 0)],
        24: [(21, 0), (22, 0), (23, 1), (24, 0), (25, 1), (26, 0), (27, 1), (28, 0)],
        25: [(23, 0), (25, 0), (27, 0)],
    }
    for by, row_data in bent_rows.items():
        for bx, shade_idx in row_data:
            put_px(img, bx, by, ced[shade_idx])

    # Clasping side bract at stem-to-bent-head junction
    draw_outlined_spine(
        img,
        [(19, 20, mos[3]), (20, 20, mos[4]), (21, 20, mos[5])],
        mos[0],
    )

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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite_id = "fa-wilds-splayed-teasel"
    sprite = draw_splayed_teasel()
    validate_sprite(sprite, (32, 32), allowed_rgb)

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()