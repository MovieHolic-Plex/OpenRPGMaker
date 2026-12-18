import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_kettle_sprite():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Snow patch & ground contact shadow
    snow_mask = set()
    for y in range(20, 30):
        for x in range(2, 30):
            in_left = ((x - 9.2) / 6.6) ** 2 + ((y - 24.4) / 3.7) ** 2 <= 1.0
            in_mid = ((x - 17.5) / 8.8) ** 2 + ((y - 25.3) / 3.8) ** 2 <= 1.0
            in_right = ((x - 23.6) / 6.1) ** 2 + ((y - 24.6) / 3.6) ** 2 <= 1.0
            if in_left or in_mid or in_right:
                snow_mask.add((x, y))

    # Soft ground contact shadow under bottom-right of the snowdrift
    for x, y in sorted(snow_mask):
        if (x, y + 1) not in snow_mask and y >= 27 and 9 <= x <= 28:
            shade = c("tile", 1) if 13 <= x <= 25 else c("tile", 2)
            set_px(px, x, y + 1, shade)

    # Shade and outline snow patch
    for x, y in snow_mask:
        is_edge = any(
            (nx, ny) not in snow_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            set_px(px, x, y, c("coolwhite", 0))
        else:
            if y >= 28:
                col = c("coolwhite", 1) if x >= 19 else c("coolwhite", 2)
            elif y == 27:
                col = c("coolwhite", 2) if x >= 18 else c("coolwhite", 3)
            elif y == 26:
                col = c("coolwhite", 3) if x >= 20 else c("coolwhite", 4)
            else:
                col = c("coolwhite", 4) if x >= 22 else c("coolwhite", 5)
            set_px(px, x, y, col)

    # Bright sunlit highlights on snow crests
    for sx, sy in ((5, 23), (6, 22), (7, 22), (8, 22), (7, 23), (11, 25), (12, 25), (13, 25)):
        if (sx, sy) in snow_mask:
            set_px(px, sx, sy, c("white", 6))
    for sx, sy in ((25, 22), (26, 23), (14, 26), (15, 26)):
        if (sx, sy) in snow_mask:
            set_px(px, sx, sy, c("coolwhite", 5))

    # Cast shadow from kettle & spout onto the snow
    for sx, sy in (
        (15, 25), (16, 25), (17, 25), (18, 25), (19, 25), (20, 25),
        (21, 24), (22, 24), (23, 24), (24, 24), (25, 23), (25, 24), (26, 23), (26, 24),
    ):
        if (sx, sy) in snow_mask:
            set_px(px, sx, sy, c("coolwhite", 1))
    for sx, sy in (
        (6, 22), (7, 22),
    ):
        pass
    for sx, sy in (
        (8, 22), (9, 22), (16, 26), (17, 26), (18, 26), (19, 26), (20, 26),
        (22, 25), (23, 25), (24, 25), (25, 25), (26, 25), (27, 24),
    ):
        if (sx, sy) in snow_mask:
            set_px(px, sx, sy, c("coolwhite", 2))

    # 2. Squat round red enamel kettle body (wavy bottom tucked into uneven snow)
    body_rows = {
        11: (12, 23),
        12: (10, 25),
        13: (9, 26),
        14: (9, 26),
        15: (8, 27),
        16: (8, 27),
        17: (8, 27),
        18: (8, 27),
        19: (8, 27),
        20: (8, 27),
        21: (9, 26),
        22: (9, 26),
        23: (10, 25),
    }
    kettle_mask = set()
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            kettle_mask.add((x, y))
    # Center dip of bottom curve visible between front left/right snow mounds
    for x in range(15, 21):
        kettle_mask.add((x, 24))

    for x, y in kettle_mask:
        is_edge = any(
            (nx, ny) not in kettle_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            set_px(px, x, y, c("red", 0))
        else:
            dx = (x - 12.6) / 8.2
            dy = (y - 16.0) / 6.2
            d = math.sqrt(dx * dx + dy * dy)
            if d < 0.30:
                col = c("red", 5)
            elif d < 0.62:
                col = c("red", 4)
            elif d < 1.06:
                col = c("red", 3)
            elif d < 1.48:
                col = c("red", 2)
            else:
                col = c("red", 1)
            set_px(px, x, y, col)

    # Glossy enamel highlight glint & snow bounce reflection on right lower curve
    for gx, gy in ((11, 16), (12, 15), (12, 16)):
        set_px(px, gx, gy, c("white", 6))
    for rx, ry in ((22, 22), (23, 22), (24, 21), (25, 20)):
        set_px(px, rx, ry, c("red", 2))

    # Crisp snow puffs lapping up against front-left and front-right of kettle base
    for sx in range(11, 15):
        set_px(px, sx, 24, c("coolwhite", 5))
    set_px(px, 12, 24, c("white", 6))
    set_px(px, 13, 24, c("white", 6))
    for sx in range(21, 24):
        set_px(px, sx, 24, c("coolwhite", 3))

    # Subtle AO shadow on red kettle under the spout base
    for ax, ay in ((10, 20), (11, 18), (11, 19), (11, 20)):
        if (ax, ay) in kettle_mask:
            set_px(px, ax, ay, c("red", 2))

    # 3. Broad white enamel lid (3/4 top-down visible top plane)
    lid_rows = {
        10: (14, 21),
        11: (12, 23),
        12: (11, 24),
        13: (11, 24),
        14: (11, 24),
        15: (12, 23),
        16: (14, 21),
    }
    lid_mask = set()
    for y, (x0, x1) in lid_rows.items():
        for x in range(x0, x1 + 1):
            lid_mask.add((x, y))

    for x, y in lid_mask:
        is_edge = any(
            (nx, ny) not in lid_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            set_px(px, x, y, c("white", 0))
        else:
            val = (x - 12) * 0.65 + (y - 11) * 1.15
            if val < 2.2:
                col = c("white", 6)
            elif val < 4.5:
                col = c("white", 5)
            elif val < 7.2:
                col = c("white", 4)
            elif val < 9.2:
                col = c("white", 3)
            else:
                col = c("white", 2)
            set_px(px, x, y, col)

    # Central lid knob (black enamel) + small cast shadow onto lid
    for sx, sy in ((19, 13), (20, 12), (20, 13)):
        set_px(px, sx, sy, c("white", 1))

    knob_pixels = {
        (17, 10): c("kuro", 0), (18, 10): c("kuro", 0),
        (16, 11): c("kuro", 0), (17, 11): c("kuro", 5), (18, 11): c("kuro", 3), (19, 11): c("kuro", 0),
        (16, 12): c("kuro", 0), (17, 12): c("kuro", 2), (18, 12): c("kuro", 1), (19, 12): c("kuro", 0),
        (17, 13): c("kuro", 0), (18, 13): c("kuro", 0),
    }
    for (kx, ky), col in knob_pixels.items():
        set_px(px, kx, ky, col)

    # 4. Short black spout jutting left
    spout_rows = {
        12: [(3, 0), (4, 0), (5, 0)],
        13: [(2, 0), (3, 5), (4, 0), (5, 4), (6, 0)],
        14: [(2, 0), (3, 6), (4, 5), (5, 3), (6, 2), (7, 0), (8, 0)],
        15: [(3, 0), (4, 5), (5, 4), (6, 3), (7, 2), (8, 1), (9, 0)],
        16: [(4, 0), (5, 5), (6, 3), (7, 2), (8, 2), (9, 1), (10, 0)],
        17: [(5, 0), (6, 4), (7, 3), (8, 2), (9, 1), (10, 0)],
        18: [(6, 0), (7, 3), (8, 2), (9, 1), (10, 0)],
        19: [(7, 0), (8, 1), (9, 1), (10, 0)],
        20: [(8, 0), (9, 0)],
    }
    for sy, entries in spout_rows.items():
        for sx, shade_idx in entries:
            set_px(px, sx, sy, c("kuro", shade_idx))

    # 5. Single arched steel wire handle across top (with rolled black grip, zero ear shapes)
    wire_core = [
        # Left arm rising from left shoulder lug
        (10, 13, 4), (10, 12, 4), (10, 11, 4), (10, 10, 5),
        (10, 9, 6), (10, 8, 6), (11, 7, 6), (11, 6, 5),
        (12, 5, 5), (13, 5, 4),
        # Right arm descending to right shoulder lug
        (22, 5, 4), (23, 5, 4), (24, 6, 4), (24, 7, 3),
        (25, 8, 3), (25, 9, 3), (25, 10, 2), (25, 11, 2),
        (25, 12, 2), (25, 13, 3),
    ]

    # Small shadow under side handle lugs on kettle shoulder
    set_px(px, 10, 15, c("red", 2))
    set_px(px, 25, 15, c("red", 1))

    # Outline wire core strictly with steel[0] on all 4-neighbors
    for wx, wy, _ in wire_core:
        for nx, ny in ((wx - 1, wy), (wx + 1, wy), (wx, wy - 1), (wx, wy + 1)):
            set_px(px, nx, ny, c("steel", 0))

    # Fill metallic wire core
    for wx, wy, s_idx in wire_core:
        set_px(px, wx, wy, c("steel", s_idx))

    # Central horizontal black grip at apex of the single arched handle
    for gx in range(14, 22):
        set_px(px, gx, 3, c("kuro", 0))
        set_px(px, gx, 6, c("kuro", 0))
    set_px(px, 13, 4, c("kuro", 0))
    set_px(px, 13, 5, c("kuro", 0))
    set_px(px, 22, 4, c("kuro", 0))
    set_px(px, 22, 5, c("kuro", 0))

    grip_top = [5, 6, 6, 5, 5, 4, 4, 3]
    grip_bot = [2, 3, 3, 2, 2, 1, 1, 1]
    for i, gx in enumerate(range(14, 22)):
        set_px(px, gx, 4, c("kuro", grip_top[i]))
        set_px(px, gx, 5, c("kuro", grip_bot[i]))

    return img


def validate_sprite(img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"Expected 32x32 RGBA image, got {img.size} {img.mode}")

    allowed_rgbs = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed_rgbs.add(rgba[:3])

    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    img = draw_kettle_sprite()
    validate_sprite(img)
    out_path = os.path.join(out_dir, "fa-snowbound-rabbit-ear-kettle.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
    main()