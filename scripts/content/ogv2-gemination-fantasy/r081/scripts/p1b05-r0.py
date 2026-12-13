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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


def build_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(c) for c in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def validate_sprite(img: Image.Image, allowed_rgb: set[tuple[int, int, int]], expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def draw_copper_mixing_trough(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    random.seed(42)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cu = ramps["orange"]     # 6 shades: dark outline #4a2028 to bright copper glint #f6cc7c
    skid = ramps["darkwood"] # 6 shades: dark timber outline #140c14 to warm highlight #744e3c
    shd = ramps["asphalt"]   # opaque contact shadow shades #1c1a2c, #2a2838

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color

    # 1. Opaque ground contact shadow (shifted slightly bottom-right for top-left lighting)
    # Shadow around left skid (x=7..12, y=25..29)
    for x in range(8, 13):
        put(x, 30, shd[0])
    put(13, 30, shd[1])
    put(7, 29, shd[1])
    put(12, 29, shd[0])
    put(13, 29, shd[0])
    put(14, 29, shd[1])
    put(13, 28, shd[0])
    put(14, 28, shd[1])

    # Recessed shadow beneath the elevated copper trough belly between the two skids (x=13..23)
    for x in range(13, 24):
        put(x, 25, shd[0])
        put(x, 26, shd[0])
        put(x, 27, shd[1])

    # Shadow around right skid (x=24..29, y=25..29) and under overhanging right wall / spout
    for x in range(25, 30):
        put(x, 30, shd[0])
    put(30, 30, shd[1])
    put(24, 29, shd[1])
    put(29, 29, shd[0])
    put(30, 29, shd[0])
    put(31, 29, shd[1])
    put(30, 28, shd[0])
    put(31, 28, shd[0])
    put(32, 28, shd[1])
    put(33, 28, shd[1])
    for x in range(30, 33):
        put(x, 27, shd[0])
    for x in range(33, 36):
        put(x, 27, shd[1])
    for x in range(30, 34):
        put(x, 26, shd[0])
    for x in range(34, 37):
        put(x, 26, shd[1])

    # 2. Receding back-flank timber runners of the two dark skids (tucked behind copper belly curves)
    # Left skid receding flank (x=5..6, y=21..24)
    for y in (21, 22, 23):
        put(5, y, skid[0])
    put(6, 22, skid[4])
    put(6, 23, skid[3])
    put(6, 24, skid[0])

    # Right skid receding flank (x=30..31, y=22..24)
    put(31, 22, skid[0])
    put(31, 23, skid[0])
    put(30, 23, skid[2])
    put(30, 24, skid[0])

    # 3. Hammered copper trough silhouette (broad oval opening + long low drawn-out pouring lip)
    y_min_table: dict[int, int] = {
        2: 7,
        3: 6,
        4: 5, 5: 5,
        6: 4, 7: 4, 8: 4,
        9: 3, 10: 3, 11: 3, 12: 3,
        **{x: 2 for x in range(13, 25)},
        25: 3, 26: 3, 27: 3, 28: 3,
        29: 4, 30: 4, 31: 4,
        32: 5,
        33: 6,
        34: 7,
        35: 8, 36: 8, 37: 8, 38: 8,
        39: 9, 40: 9, 41: 9, 42: 9,
        43: 10, 44: 10, 45: 10,
        46: 11,
    }

    y_max_table: dict[int, int] = {
        2: 9,
        3: 15,
        4: 18,
        5: 20,
        6: 21,
        7: 22,
        8: 23, 9: 23,
        **{x: 24 for x in range(10, 29)},
        29: 23, 30: 23,
        31: 22,
        32: 21,
        33: 20,
        34: 19,
        35: 18, 36: 18,
        37: 17, 38: 17,
        39: 16, 40: 16,
        41: 15, 42: 15,
        43: 14, 44: 14,
        45: 13,
        46: 12,
    }

    y_rim_front: dict[int, int] = {
        3: 8,
        4: 9, 5: 9,
        6: 10, 7: 10, 8: 10,
        9: 11, 10: 11, 11: 11,
        12: 12, 13: 12, 14: 12,
        **{x: 13 for x in range(15, 27)},
        **{x: 12 for x in range(27, 46)},
    }

    copper_mask: set[tuple[int, int]] = set()
    for x in range(2, 47):
        for y in range(y_min_table[x], y_max_table[x] + 1):
            copper_mask.add((x, y))

    for (x, y) in sorted(copper_mask):
        # Exact 1px material-matched copper outline on outer boundary
        is_outline = (
            (x - 1, y) not in copper_mask
            or (x + 1, y) not in copper_mask
            or (x, y - 1) not in copper_mask
            or (x, y + 1) not in copper_mask
        )
        if is_outline:
            put(x, y, cu[0])
            continue

        # Left rolled-rim overhang column (x=3..4)
        if x == 3:
            if y == 7:
                put(x, y, cu[5])
            elif y == 8:
                put(x, y, cu[4])
            else:
                put(x, y, cu[3])
            continue

        if x == 4:
            rf = y_rim_front[4]
            if y < rf:
                put(x, y, cu[5] if y in (7, 8) else cu[4])
            elif y == rf:
                put(x, y, cu[4])
            elif y == rf + 1:
                put(x, y, cu[3])
            elif y == rf + 2:
                put(x, y, cu[1])
            else:
                put(x, y, cu[3] if y <= 13 else cu[2])
            continue

        # Interior bounds for broad oval basin (x=5..34) and long low pouring channel (x=35..45)
        rf = y_rim_front[x]
        if x <= 34:
            iy0 = y_min_table[x] + 2
            iy1 = rf - 1
        elif x <= 38:
            iy0 = 10
            iy1 = 11
        else:
            iy0 = 11
            iy1 = 11

        # A. Back rolled rim & pouring lip upper ridge
        if y < iy0:
            if x <= 6:
                put(x, y, cu[5] if y >= 7 else cu[4])
            elif x <= 12:
                put(x, y, cu[5] if y == y_min_table[x] + 1 and x >= 7 else cu[4])
            elif x <= 23:
                put(x, y, cu[4])
            elif x <= 34:
                put(x, y, cu[3])
            else:
                put(x, y, cu[3])
            continue

        # B. Concave hammered interior basin + continuous open pouring channel
        if iy0 <= y <= iy1:
            if x >= 35:
                if x <= 38:
                    if y == 10:
                        put(x, y, cu[1])
                    else:
                        put(x, y, cu[2] if x <= 36 else cu[3])
                else:
                    if x <= 40:
                        put(x, y, cu[1])
                    elif x <= 43:
                        put(x, y, cu[2])
                    else:
                        put(x, y, cu[3])
            else:
                # Overhang shadow under top-left inner rim, brighter hammered curve on inner back-right
                if x == 5 or (x <= 11 and y == iy0):
                    put(x, y, cu[0])
                elif (x <= 19 and y == iy0) or (x == 6 and y <= iy0 + 2):
                    put(x, y, cu[1])
                elif y == iy1:
                    put(x, y, cu[1] if x <= 24 else cu[2])
                else:
                    if x <= 13:
                        base_s = 1
                    elif x <= 20:
                        base_s = 2
                    else:
                        base_s = 3
                    ib = y - 5
                    ifx = (x + (ib // 2) * 2) % 4
                    ify = ib % 2
                    s = base_s
                    if ify == 1 and ifx in (1, 2):
                        s = min(4, s + 1)
                    elif ify == 0 and ifx == 0 and x >= 15:
                        s = max(1, s - 1)
                    put(x, y, cu[s])
            continue

        # C. Front rolled rim top ridge & pouring lip gleaming front edge
        if y == rf:
            if 8 <= x <= 14:
                put(x, y, cu[5])
            elif x in (35, 45):
                put(x, y, cu[5])
            else:
                put(x, y, cu[4])
            continue

        # D. Lower rounded face of front rolled rim / upper spout cheek
        if y == rf + 1:
            if x <= 20:
                put(x, y, cu[3])
            else:
                put(x, y, cu[2])
            continue

        # E. Under-rim overhang shadow on the main trough belly
        if y == rf + 2 and x <= 34:
            if 30 <= x <= 33:
                put(x, y, cu[0])
            else:
                put(x, y, cu[1])
            continue

        # F. Hammered copper front belly & tapered underside of pouring lip
        if x >= 35:
            if y == 14 and x <= 39:
                put(x, y, cu[1])
            elif (x in (36, 37) and y == 16) or (x == 39 and y == 15):
                put(x, y, cu[3])
            else:
                put(x, y, cu[2])
        else:
            if x <= 16:
                base_s = 3
            elif x <= 25:
                base_s = 2
            else:
                base_s = 1

            # Curve bottom row darker as the copper tub rounds underneath
            if y == y_max_table[x] - 1:
                base_s = max(1, base_s - 1)

            # Staggered 4x2 hand-hammered planishing facets
            rb = y - 15
            fx = (x + (rb // 2) * 2) % 4
            fy = rb % 2
            s = base_s
            if fy == 1 and fx in (1, 2):
                s = min(4, s + 1)
                if x in (9, 10, 12, 13) and y in (17, 19) and fx == 2:
                    s = 5
            elif fy == 0 and fx == 0:
                s = max(1, s - 1)

            put(x, y, cu[s])

    # 4. Two dark wooden skids cradling the trough and projecting forward (x=7..12 and x=24..29)
    def draw_skid(x0: int, is_left: bool) -> None:
        # U-saddle cradle horns cupping the lower copper curve (y=23..24)
        put(x0, 23, skid[0])
        put(x0 + 1, 23, skid[4] if is_left else skid[3])
        put(x0 + 4, 23, skid[3] if is_left else skid[2])
        put(x0 + 5, 23, skid[0])

        put(x0, 24, skid[0])
        put(x0 + 1, 24, skid[4] if is_left else skid[3])
        # (x0+2, 24) and (x0+3, 24) remain cu[0] where the copper bottom sits inside the saddle notch
        put(x0 + 4, 24, skid[3] if is_left else skid[2])
        put(x0 + 5, 24, skid[0])

        # Projecting horizontal runner top deck (y=25..26)
        for y in (25, 26):
            put(x0, y, skid[0])
            put(x0 + 5, y, skid[0])
        if is_left:
            put(x0 + 1, 25, skid[5])
            put(x0 + 2, 25, skid[4])
            put(x0 + 3, 25, skid[4])
            put(x0 + 4, 25, skid[3])
            put(x0 + 1, 26, skid[4])
            put(x0 + 2, 26, skid[4])
            put(x0 + 3, 26, skid[3])
            put(x0 + 4, 26, skid[3])
        else:
            put(x0 + 1, 25, skid[4])
            put(x0 + 2, 25, skid[4])
            put(x0 + 3, 25, skid[3])
            put(x0 + 4, 25, skid[3])
            put(x0 + 1, 26, skid[3])
            put(x0 + 2, 26, skid[3])
            put(x0 + 3, 26, skid[2])
            put(x0 + 4, 26, skid[2])

        # Squared front end-grain face with subtle wood grain shading (y=27..28)
        for y in (27, 28):
            put(x0, y, skid[0])
            put(x0 + 5, y, skid[0])
        if is_left:
            put(x0 + 1, 27, skid[3])
            put(x0 + 2, 27, skid[2])
            put(x0 + 3, 27, skid[2])
            put(x0 + 4, 27, skid[1])
            put(x0 + 1, 28, skid[2])
            put(x0 + 2, 28, skid[1])
            put(x0 + 3, 28, skid[2])
            put(x0 + 4, 28, skid[1])
        else:
            put(x0 + 1, 27, skid[2])
            put(x0 + 2, 27, skid[2])
            put(x0 + 3, 27, skid[1])
            put(x0 + 4, 27, skid[1])
            put(x0 + 1, 28, skid[2])
            put(x0 + 2, 28, skid[1])
            put(x0 + 3, 28, skid[1])
            put(x0 + 4, 28, skid[1])

        # Beveled sled-runner bottom toe (y=29)
        for dx in range(1, 5):
            put(x0 + dx, 29, skid[0])

    draw_skid(7, is_left=True)
    draw_skid(24, is_left=False)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ramps, allowed_rgb = build_ramps()
    sprite_id = "fa-copper-mixing-trough"
    sprite = draw_copper_mixing_trough(ramps)

    validate_sprite(sprite, allowed_rgb, (48, 32))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()