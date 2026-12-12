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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_melon_rind_cistern() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    foliage = PAL["foliage"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    brass = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the upright watermelon jar and tap
    for y in range(26, 31):
        for x in range(5, 29):
            dx = (x - 16.2) / 11.2
            dy = (y - 28.1) / 2.45
            d2 = dx * dx + dy * dy
            if d2 <= 0.56:
                put(px, x, y, asphalt[0])
            elif d2 <= 1.0:
                put(px, x, y, asphalt[1])
    # Small shadow extension beneath the protruding brass spout on the right
    for sx in range(24, 28):
        put(px, sx, 29, asphalt[1])

    # 2. Wooden lid column geometry (top ellipse + 2px front rim thickness)
    # Centered at cx = 15.5 across x = 3..28 (width 26 px)
    lid_top_face = {}
    for x in range(3, 29):
        dist = min(x - 3, 28 - x)
        if dist == 0:
            yt, yb = 6, 7
        elif dist in (1, 2):
            yt, yb = 5, 8
        elif dist in (3, 4):
            yt, yb = 4, 9
        elif dist in (5, 6, 7):
            yt, yb = 3, 10
        else:
            yt, yb = 2, 11
        lid_top_face[x] = (yt, yb, yb + 2)

    # 3. Upright hollowed half-watermelon body (cx = 15.5, plump 3D curve)
    melon_spans = {
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (12, 19),
    }

    melon_mask = set()
    for y, (x0, x1) in melon_spans.items():
        for x in range(x0, x1 + 1):
            melon_mask.add((x, y))

    stripe_centers = (-1.14, -0.38, 0.38, 1.14)

    for y, (x0, x1) in melon_spans.items():
        hw = (x1 - x0) / 2.0 + 0.5
        for x in range(x0, x1 + 1):
            # 1px continuous dark green silhouette outline
            is_outline = (
                (x - 1, y) not in melon_mask
                or (x + 1, y) not in melon_mask
                or (x, y - 1) not in melon_mask
                or (x, y + 1) not in melon_mask
            )
            if is_outline:
                put(px, x, y, foliage[0])
                continue

            # 3D spherical meridian coordinate for converging watermelon stripes
            u = max(-0.98, min(0.98, (x - 15.5) / hw))
            phi = math.asin(u)

            is_dark_stripe = False
            for idx, c in enumerate(stripe_centers):
                wobble = 0.065 * math.sin(y * 1.3 + idx * 1.9)
                half_w = 0.175 + 0.03 * math.cos(y * 1.15 - idx * 1.4)
                if abs(phi - (c + wobble)) < half_w:
                    is_dark_stripe = True
                    break

            # Top-left 3D directional lighting across the rounded melon rind
            nx = (x - 15.5) / 14.2
            ny = (y - 16.0) / 13.5
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            illum = -0.54 * nx - 0.44 * ny + 0.72 * nz

            if is_dark_stripe:
                if illum > 0.88 and y >= 13:
                    shade_idx = 3
                elif illum > 0.40:
                    shade_idx = 2
                elif illum > -0.16:
                    shade_idx = 1
                else:
                    shade_idx = 0
            else:
                if illum > 0.88 and 13 <= y <= 18:
                    shade_idx = 6
                elif illum > 0.66:
                    shade_idx = 5
                elif illum > 0.30:
                    shade_idx = 4
                elif illum > -0.06:
                    shade_idx = 3
                else:
                    shade_idx = 2

            # Cast shadow from overhanging wooden lid right onto upper melon rind
            if x in lid_top_face:
                lid_bot = lid_top_face[x][2]
                if y == lid_bot + 1:
                    shade_idx = max(1 if not is_dark_stripe else 0, shade_idx - 2)
                elif y == lid_bot + 2 and x >= 17:
                    shade_idx = max(1, shade_idx - 1)

            put(px, x, y, foliage[shade_idx])

    # Cast shadow on melon rind directly behind/under the brass tap
    tap_shadow_coords = [
        (19, 25), (20, 26), (21, 26),
        (22, 25), (23, 25), (22, 26), (23, 26),
    ]
    for sx, sy in tap_shadow_coords:
        if (sx, sy) in melon_mask:
            is_border = any(
                (sx + dx, sy + dy) not in melon_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            put(px, sx, sy, foliage[0] if is_border else foliage[1])

    # 4. Wooden plank lid sitting atop the hollowed watermelon jar
    for x in range(3, 29):
        yt, yb_top, yb_rim = lid_top_face[x]
        if x in (3, 28):
            draw.line([(x, yt), (x, yb_rim)], fill=wood[0])
            continue

        # Top & bottom wood outlines of the lid
        put(px, x, yt, wood[0])
        put(px, x, yb_rim, wood[0])

        # Vertical side thickness of the wooden lid (yb_rim - 1)
        if x <= 9:
            side_col = wood[4]
        elif x <= 17:
            side_col = wood[3]
        elif x <= 23:
            side_col = wood[2]
        else:
            side_col = wood[1]
        put(px, x, yb_rim - 1, side_col)

        # Bevel edge between flat top plane and vertical wooden rim (yb_top)
        if x <= 11:
            bev_col = cedar[5]
        elif x <= 17:
            bev_col = wood[6]
        elif x <= 22:
            bev_col = wood[4]
        else:
            bev_col = wood[3]
        put(px, x, yb_top, bev_col)

        # Flat top plank surface (yt + 1 .. yb_top - 1)
        for y in range(yt + 1, yb_top):
            if y == yt + 1 and x <= 15:
                col = cedar[5]
            elif x + y <= 18:
                col = wood[6]
            elif x + y <= 26:
                col = wood[5]
            else:
                col = wood[4]

            # Horizontal plank grooves across the wooden lid
            if y in (5, 8):
                col = wood[3] if x <= 13 else wood[2]
            elif y in (6, 9) and x <= 18:
                col = cedar[5] if x <= 10 else wood[6]

            put(px, x, y, col)

    # Subtle wooden dowel pins on outer lid planks
    put(px, 8, 7, wood[3])
    put(px, 23, 7, wood[2])

    # Carved wooden bridge handle centered on top of the lid (x = 12..19, y = 4..8)
    draw.line([(13, 4), (18, 4)], fill=wood[0])
    put(px, 12, 5, wood[0])
    put(px, 13, 5, cedar[5])
    put(px, 14, 5, cedar[5])
    put(px, 15, 5, cedar[5])
    put(px, 16, 5, wood[6])
    put(px, 17, 5, wood[6])
    put(px, 18, 5, wood[5])
    put(px, 19, 5, wood[0])

    put(px, 12, 6, wood[0])
    put(px, 13, 6, wood[4])
    put(px, 14, 6, wood[4])
    put(px, 15, 6, wood[3])
    put(px, 16, 6, wood[3])
    put(px, 17, 6, wood[3])
    put(px, 18, 6, wood[2])
    put(px, 19, 6, wood[0])

    put(px, 12, 7, wood[0])
    put(px, 13, 7, wood[0])
    for hx in range(14, 18):
        put(px, hx, 7, wood[1])
    put(px, 18, 7, wood[0])
    put(px, 19, 7, wood[0])

    for hx in range(14, 20):
        put(px, hx, 8, wood[2])

    # 5. Brass tap (spigot) mounted low on the front-right side (x = 19..28, y = 17..27)
    b0, b1, b2, b3, b4, b5 = brass
    tap_rows = {
        17: [(21, b0), (22, b0), (23, b0), (24, b0), (25, b0), (26, b0)],
        18: [(20, b0), (21, b5), (22, b4), (23, b5), (24, b4), (25, b3), (26, b2), (27, b0)],
        19: [(21, b0), (22, b0), (23, b4), (24, b2), (25, b0), (26, b0)],
        20: [(20, b0), (21, b0), (22, b0), (23, b3), (24, b1), (25, b0)],
        21: [(19, b0), (20, b5), (21, b3), (22, b2), (23, b4), (24, b3), (25, b0), (26, b0)],
        22: [(19, b0), (20, b4), (21, b3), (22, b4), (23, b5), (24, b4), (25, b4), (26, b3), (27, b0)],
        23: [(19, b0), (20, b3), (21, b2), (22, b2), (23, b2), (24, b1), (25, b3), (26, b4), (27, b2), (28, b0)],
        24: [(19, b0), (20, b2), (21, b1), (22, b0), (23, b0), (24, b0), (25, b3), (26, b4), (27, b1), (28, b0)],
        25: [(20, b0), (21, b0), (24, b0), (25, b3), (26, b2), (27, b1), (28, b0)],
        26: [(24, b0), (25, b4), (26, b2), (27, b1), (28, b0)],
        27: [(25, b0), (26, b0), (27, b0)],
    }
    for ty, entries in tap_rows.items():
        for tx, col in entries:
            put(px, tx, ty, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-melon-rind-cistern"
    img = draw_melon_rind_cistern()
    validate_sprite(img, (32, 32))
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()