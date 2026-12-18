import math
import os
from pathlib import Path
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def in_ellipse(px: float, py: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0


def draw_cork_float_gauge() -> Image.Image:
    random.seed(104729)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    steel = PAL["steel"]
    glass = PAL["glass"]
    ibushi = PAL["ibushi"]
    red = PAL["red"]
    aka = PAL["aka"]
    cream = PAL["cream"]
    coolwhite = PAL["coolwhite"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath bottom/bottom-right of shallow floor pan
    for y in range(23, 32):
        for x in range(3, 31):
            px, py = x + 0.5, y + 0.5
            d2 = ((px - 16.2) / 13.7) ** 2 + ((py - 24.9) / 6.8) ** 2
            if d2 <= 1.0:
                d = math.sqrt(d2)
                set_px(img, x, y, asphalt[0] if d < 0.92 else pavement[0])

    # 2. Precompute shallow floor pan geometry masks
    pan_mask = [[False] * w for _ in range(h)]
    top_outer_mask = [[False] * w for _ in range(h)]
    inner_bowl_mask = [[False] * w for _ in range(h)]
    water_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            t_out = in_ellipse(px, py, 15.5, 21.8, 13.5, 6.0)
            b_out = in_ellipse(px, py, 15.5, 24.3, 13.5, 6.42)
            side = (2.5 <= px <= 28.5) and (21.8 <= py <= 24.3)
            is_pan = t_out or (py >= 21.8 and (b_out or side))
            pan_mask[y][x] = is_pan
            top_outer_mask[y][x] = t_out
            if is_pan:
                in_bowl = in_ellipse(px, py, 15.5, 22.0, 11.5, 4.9)
                inner_bowl_mask[y][x] = in_bowl
                if in_bowl:
                    in_wat = in_ellipse(px, py, 15.5, 23.1, 11.5, 4.9) or (py >= 23.1)
                    water_mask[y][x] = in_wat

    # 3. Render shallow steel floor pan & water fill
    for y in range(h):
        for x in range(w):
            if not pan_mask[y][x]:
                continue

            # Outer pan silhouette outline in steel[0]
            is_outline = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h and pan_mask[ny][nx]):
                    is_outline = True
                    break
            if is_outline:
                set_px(img, x, y, steel[0])
                continue

            if not inner_bowl_mask[y][x]:
                if top_outer_mask[y][x]:
                    # Flat top rim of shallow pan lit from top-left
                    t = ((x - 15.5) / 13.5) * 0.65 + ((y - 21.8) / 6.0) * 0.25
                    if t < -0.25:
                        col = steel[6]
                    elif t < 0.15:
                        col = steel[5]
                    elif t < 0.48:
                        col = steel[4]
                    else:
                        col = steel[3]
                    # Bright front-left lip catchlight
                    if 7 <= x <= 14 and y >= 26:
                        col = steel[6] if x <= 11 else steel[5]
                    set_px(img, x, y, col)
                else:
                    # Shallow front exterior steel wall shaded left-to-right
                    if x <= 5:
                        col = steel[3]
                    elif x <= 10:
                        col = steel[5] if top_outer_mask[y - 1][x] else steel[4]
                    elif x <= 15:
                        col = steel[4] if top_outer_mask[y - 1][x] else steel[3]
                    elif x <= 21:
                        col = steel[2]
                    else:
                        col = steel[1]
                    set_px(img, x, y, col)
            else:
                if not water_mask[y][x]:
                    # Concave inner steel wall above waterline (shadowed top-left, lit top-right)
                    if x <= 9:
                        col = steel[1]
                    elif x <= 14:
                        col = steel[2]
                    elif x <= 20:
                        col = steel[4]
                    else:
                        col = steel[5]
                    set_px(img, x, y, col)
                else:
                    # Water pool inside shallow pan
                    near_back_wall = not water_mask[y - 1][x]
                    near_front_rim = not inner_bowl_mask[y + 1][x]
                    if near_back_wall and x <= 13:
                        col = glass[1]
                    elif (y <= 19 and x <= 15) or (x <= 7 and y <= 21):
                        col = glass[2]
                    elif near_front_rim:
                        col = glass[2] if x >= 18 else glass[3]
                    elif y >= 24 or x >= 21:
                        col = glass[4]
                    else:
                        col = glass[3]
                    set_px(img, x, y, col)

    # Subtle ambient water surface ripples inside pan
    for rx, ry, rcol in (
        (5, 21, glass[4]),
        (6, 22, glass[5]),
        (7, 22, glass[5]),
        (24, 21, glass[5]),
        (25, 22, glass[5]),
        (24, 23, glass[4]),
    ):
        set_px(img, rx, ry, rcol)

    # 4. Squat cast-iron foot (ibushi ramp) sitting on the pan floor in shallow water (y=22..26, x=8..23)
    foot_rows = {
        22: {
            11: ibushi[0],
            12: ibushi[5],
            13: ibushi[5],
            14: ibushi[1],
            15: coolwhite[2],
            16: coolwhite[1],
            17: ibushi[1],
            18: ibushi[3],
            19: ibushi[2],
            20: ibushi[0],
        },
        23: {
            8: ibushi[0],
            9: ibushi[5],
            10: ibushi[5],
            11: ibushi[4],
            12: ibushi[4],
            13: ibushi[5],
            14: ibushi[4],
            15: ibushi[3],
            16: ibushi[3],
            17: ibushi[2],
            18: ibushi[2],
            19: ibushi[1],
            20: ibushi[2],
            21: ibushi[3],
            22: ibushi[2],
            23: ibushi[0],
        },
        24: {
            8: ibushi[0],
            9: ibushi[4],
            10: ibushi[6],  # left bolt head glint
            11: ibushi[3],
            12: ibushi[2],
            13: ibushi[5],  # central toe bevel highlight
            14: ibushi[5],
            15: ibushi[4],
            16: ibushi[3],
            17: ibushi[2],
            18: ibushi[1],
            19: ibushi[1],
            20: ibushi[2],
            21: ibushi[4],  # right bolt glint
            22: ibushi[1],
            23: ibushi[0],
        },
        25: {
            9: ibushi[0],
            10: ibushi[0],
            11: ibushi[0],
            12: ibushi[0],
            13: ibushi[4],
            14: ibushi[4],
            15: ibushi[3],
            16: ibushi[2],
            17: ibushi[1],
            18: ibushi[1],
            19: ibushi[0],
            20: ibushi[0],
            21: ibushi[0],
            22: ibushi[0],
        },
        26: {
            13: ibushi[0],
            14: ibushi[0],
            15: ibushi[0],
            16: ibushi[0],
            17: ibushi[0],
            18: ibushi[0],
        },
    }
    for fy, row in foot_rows.items():
        for fx, fcol in row.items():
            set_px(img, fx, fy, fcol)

    # 5. Waterline meniscus ring around the floating red cork collar (y=20..21)
    meniscus = [
        (9, 20, glass[5]),
        (10, 20, glass[6]),
        (21, 20, glass[5]),
        (22, 20, glass[4]),
        (10, 21, glass[5]),
        (11, 21, glass[6]),
        (12, 21, glass[6]),
        (13, 21, glass[6]),
        (14, 21, glass[6]),
        (15, 21, glass[5]),
        (16, 21, glass[5]),
        (17, 21, glass[5]),
        (18, 21, glass[4]),
        (19, 21, glass[5]),
        (20, 21, glass[4]),
    ]
    for mx, my, mcol in meniscus:
        set_px(img, mx, my, mcol)

    # 6. Fat red cork collar at the waterline (y=13..20, x=10..21)
    # 3/4 top plane: y=13..17; chunky textured cork front cylinder wall: y=17..20
    cork_rows = {
        13: {
            12: red[0],
            13: red[0],
            18: red[0],
            19: red[0],
        },
        14: {
            11: red[0],
            12: red[4],
            19: red[3],
            20: red[0],
        },
        15: {
            10: red[0],
            11: red[5],
            12: red[4],
            19: red[3],
            20: red[2],
            21: red[0],
        },
        16: {
            10: red[0],
            11: red[5],
            12: aka[5],  # cork grain speckle
            13: red[4],
            14: cream[0],  # snug rod hole seam
            15: cream[0],
            16: cream[0],
            17: cream[0],
            18: red[3],
            19: red[3],
            20: red[2],
            21: red[0],
        },
        17: {
            10: red[0],
            11: red[4],
            12: red[5],
            13: red[5],
            14: red[4],
            15: red[5],
            16: red[4],
            17: aka[3],  # cork pore texture
            18: red[3],
            19: red[2],
            20: red[2],
            21: red[0],
        },
        18: {
            10: red[0],
            11: red[3],
            12: red[4],
            13: red[5],  # vertical cylinder highlight
            14: red[3],
            15: red[2],  # cork pore texture
            16: red[3],
            17: red[2],
            18: red[2],
            19: red[1],
            20: red[1],
            21: red[0],
        },
        19: {
            10: red[0],
            11: red[2],
            12: red[4],
            13: aka[4],  # warm cork grain
            14: red[3],
            15: red[3],
            16: red[2],
            17: red[1],
            18: red[2],
            19: red[1],
            20: red[0],
            21: red[0],
        },
        20: {
            11: red[0],
            12: red[0],
            13: red[0],
            14: red[0],
            15: red[0],
            16: red[0],
            17: red[0],
            18: red[0],
            19: red[0],
            20: red[0],
        },
    }
    for cy, row in cork_rows.items():
        for cx, ccol in row.items():
            set_px(img, cx, cy, ccol)

    # 7. Thick ivory measuring rod rising from center of cork collar (x=13..18, y=1..15)
    # Top outline & 3/4 top circular plane of thick ivory rod
    for rx in range(14, 18):
        set_px(img, rx, 1, cream[0])

    rod_top_2 = {13: cream[0], 14: cream[6], 15: cream[6], 16: cream[5], 17: cream[4], 18: cream[0]}
    rod_top_3 = {13: cream[0], 14: cream[5], 15: cream[6], 16: cream[5], 17: cream[3], 18: cream[0]}
    for rx, rcol in rod_top_2.items():
        set_px(img, rx, 2, rcol)
    for rx, rcol in rod_top_3.items():
        set_px(img, rx, 3, rcol)

    # Base ivory shaft shading from y=4..15
    ivory_row = {13: cream[0], 14: cream[5], 15: cream[6], 16: cream[4], 17: cream[2], 18: cream[0]}
    for ry in range(4, 16):
        for rx, rcol in ivory_row.items():
            set_px(img, rx, ry, rcol)

    # Three curved black graduation bands above the cork collar (y=4..5, y=7..8, y=10..11)
    for band_y in (4, 7, 10):
        # Sides wrap slightly higher in 3/4 cylinder view
        set_px(img, 13, band_y, kuro[0])
        set_px(img, 14, band_y, kuro[3])
        set_px(img, 17, band_y, kuro[1])
        set_px(img, 18, band_y, kuro[0])
        # Front arc curves 1px downward across center
        set_px(img, 14, band_y + 1, kuro[3])
        set_px(img, 15, band_y + 1, kuro[4])
        set_px(img, 16, band_y + 1, kuro[2])
        set_px(img, 17, band_y + 1, kuro[1])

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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_cork_float_gauge()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-cork-float-gauge.png"), format="PNG")


if __name__ == "__main__":
    main()