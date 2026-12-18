import math
import os
import random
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_hamper_sprite() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cedar = [hex_to_rgba(c) for c in PALETTE["cedar"]]
    orange = [hex_to_rgba(c) for c in PALETTE["orange"]]
    pavement = [hex_to_rgba(c) for c in PALETTE["pavement"]]

    # Track cedar shade indices on basket pixels so sleeve cast shadows darken weave cleanly
    cedar_idx_grid: dict[tuple[int, int], int] = {}

    def set_cedar(x: int, y: int, idx: int) -> None:
        idx_clamped = max(0, min(len(cedar) - 1, idx))
        px[x, y] = cedar[idx_clamped]
        cedar_idx_grid[(x, y)] = idx_clamped

    # 1. Soft opaque contact shadow under the round basket base (shifted slightly bottom-right)
    shadow_dark = [
        (22, 27), (23, 27),
        (10, 28), (11, 28), (12, 28), (19, 28), (20, 28), (21, 28),
        (13, 29), (14, 29), (15, 29), (16, 29), (17, 29), (18, 29),
    ]
    shadow_soft = [
        (24, 26),
        (8, 27), (9, 27), (24, 27),
        (9, 28), (22, 28), (23, 28),
        (12, 29), (19, 29), (20, 29),
    ]
    for sx, sy in shadow_soft:
        px[sx, sy] = pavement[1]
    for sx, sy in shadow_dark:
        px[sx, sy] = pavement[0]

    # 2. Tapered round wicker basket body (3/4 view cylinder tapering toward curved base)
    body_spans = {
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (8, 23),
        27: (10, 21),
        28: (13, 18),
    }

    body_set = set()
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            body_set.add((x, y))

    # Bottom y per x column for curved foot band
    col_bottom_y: dict[int, int] = {}
    for x, y in body_set:
        if x not in col_bottom_y or y > col_bottom_y[x]:
            col_bottom_y[x] = y

    for y, (x0, x1) in sorted(body_spans.items()):
        half_w = max(1.0, (x1 - x0) / 2.0)
        cx = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            is_left_or_right_edge = (x == x0) or (x == x1)
            is_bottom_edge = (x, y + 1) not in body_set
            if is_left_or_right_edge or is_bottom_edge:
                set_cedar(x, y, 0)
                continue

            nx = (x - cx) / half_w  # -1.0 (left) to +1.0 (right)

            # Cylindrical 3D lighting from top-left
            if nx < -0.72:
                base_idx = 3
            elif nx < -0.10:
                base_idx = 4
            elif nx < 0.42:
                base_idx = 3
            elif nx < 0.78:
                base_idx = 2
            else:
                base_idx = 1

            # Braided bottom foot ring parallel to curved base
            if y == col_bottom_y[x] - 1 and y >= 24:
                twist = (x + y) % 3
                foot_idx = base_idx + (1 if twist == 0 else (0 if twist == 1 else -1))
                set_cedar(x, y, max(1, min(5, foot_idx)))
                continue

            # Curvature offset so woven rattan courses wrap around the round cylinder
            curve = int(round(2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            vy = y - curve
            course = vy // 2
            sub = vy % 2
            bx = (x + (course % 2) * 2) % 4

            # Plump 3x2 staggered horizontal rattan strands crossing vertical ribs
            if bx in (0, 1, 2):
                if sub == 0:
                    delta = 1 if bx == 1 else 0
                    if bx == 1 and -0.58 <= nx <= -0.18 and y <= 21:
                        delta = 2
                else:
                    delta = 0 if bx == 1 else -1
            else:
                # Vertical stake crossing / tuck dimple
                delta = -1 if sub == 0 else -2

            shade = max(1, min(6, base_idx + delta))
            set_cedar(x, y, shade)

    # 3. Thick overhanging braided oval top rim & hollow open basket mouth
    rim_outer_spans = {
        4: (13, 18),
        5: (9, 22),
        6: (6, 25),
        7: (4, 27),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (6, 25),
        14: (9, 22),
        15: (13, 18),
    }

    mouth_spans = {
        6: (12, 19),
        7: (8, 23),
        8: (6, 25),
        9: (6, 25),
        10: (7, 24),
        11: (9, 22),
        12: (13, 18),
    }

    rim_outer_set = set()
    for y, (x0, x1) in rim_outer_spans.items():
        for x in range(x0, x1 + 1):
            rim_outer_set.add((x, y))

    mouth_set = set()
    for y, (x0, x1) in mouth_spans.items():
        for x in range(x0, x1 + 1):
            mouth_set.add((x, y))

    rim_set = rim_outer_set - mouth_set

    # Overhang shadow directly beneath the front rolled rim on the basket wall
    for x in range(5, 27):
        rim_ys = [ry for ry in range(10, 16) if (x, ry) in rim_set]
        if rim_ys:
            bot_rim_y = max(rim_ys)
            under_y = bot_rim_y + 1
            if (x, under_y) in cedar_idx_grid and cedar_idx_grid[(x, under_y)] > 0:
                darkened = max(1, cedar_idx_grid[(x, under_y)] - 2)
                if x >= 22:
                    darkened = 0
                set_cedar(x, under_y, darkened)

    # Render braided rolled rim
    for (x, y) in sorted(rim_set):
        is_top_silhouette = (x, y - 1) not in rim_outer_set and y <= 9
        is_side_silhouette = ((x - 1, y) not in rim_outer_set) or ((x + 1, y) not in rim_outer_set)
        is_front_bottom_lip = (x, y + 1) not in rim_outer_set and y >= 11
        touches_mouth_below = (x, y + 1) in mouth_set and y <= 8
        touches_mouth_above = (x, y - 1) in mouth_set and y >= 10

        if is_top_silhouette or is_side_silhouette:
            set_cedar(x, y, 0)
            continue

        if is_front_bottom_lip:
            # Warm dark crease separating rolled front rim from basket body
            set_cedar(x, y, 1 if x < 21 else 0)
            continue

        if touches_mouth_below:
            set_cedar(x, y, 2 if x >= 16 else 1)
            continue

        # Diagonal braided rope pattern along the rolled oval rim
        twist = (x + y) % 3
        if y <= 9:
            # Upper/back rim arc
            base = 5 if x < 17 else (4 if x < 23 else 3)
        else:
            # Front lit rolled rim arc
            base = 5 if x < 15 else (4 if x < 21 else 3)

        if touches_mouth_above:
            # Inner top highlight crest of the front rim
            delta = 1 if twist != 2 else 0
        else:
            delta = 1 if twist == 0 else (0 if twist == 1 else -1)

        set_cedar(x, y, max(2, min(6, base + delta)))

    # 4. Hollow dark woven basket interior inside mouth opening
    for (x, y) in sorted(mouth_set):
        if (x, y - 1) not in mouth_set:
            # Cast shadow directly under back rim lip
            set_cedar(x, y, 0 if x <= 16 else 1)
        else:
            # Left interior wall is shaded; right interior wall catches angled top-left light
            if x <= 9:
                set_cedar(x, y, 0 if x <= 7 else 1)
            elif x <= 18:
                set_cedar(x, y, 1)
            else:
                weave_hint = 3 if ((x + y) % 3 == 0 and x >= 21 and y >= 8) else 2
                if y % 2 == 1 and x < 23:
                    weave_hint = max(1, weave_hint - 1)
                set_cedar(x, y, weave_hint)

    # 5. Folded saffron-orange temple robe lying inside the open basket
    # Leaves dark basket cavity visible at the back (y=6) and left/right inner corners
    robe_inside = {
        7: {
            10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 0, 18: 0, 19: 0, 20: 0,
        },
        8: {
            8: 0, 9: 0,
            10: 4, 11: 5, 12: 5, 13: 5, 14: 5, 15: 4, 16: 4, 17: 4, 18: 3, 19: 3, 20: 2,
            21: 0, 22: 0,
        },
        9: {
            8: 0,
            9: 4, 10: 4, 11: 3,
            12: 2, 13: 2, 14: 2, 15: 1, 16: 1, 17: 1, 18: 1, 19: 2, 20: 2, 21: 1,
            22: 0,
        },
        10: {
            8: 0,
            9: 4, 10: 5, 11: 5, 12: 4, 13: 4, 14: 4, 15: 3,
            16: 2,  # Diagonal collar/lapel fold crease
            17: 4, 18: 3, 19: 3, 20: 2, 21: 1,
            22: 0,
        },
        11: {
            9: 0,
            10: 4, 11: 4, 12: 4, 13: 3, 14: 3, 15: 3,
            16: 1,
            17: 3, 18: 3, 19: 2, 20: 2, 21: 1, 22: 0,
        },
        12: {
            13: 3, 14: 3, 15: 2, 16: 1, 17: 2, 18: 1,
        },
    }

    for y, row_map in robe_inside.items():
        for x, o_idx in row_map.items():
            if (x, y) in mouth_set:
                px[x, y] = orange[o_idx]
                cedar_idx_grid.pop((x, y), None)

    # Tuck shadow where folded robe meets the inner front rim to the right of the sleeve
    for x in range(17, 23):
        for y in range(11, 13):
            if (x, y) in mouth_set and (x, y + 1) in rim_set:
                px[x, y] = orange[0]

    # 6. Cast shadow of the hanging sleeve onto the woven tan basket wall (right & below)
    sleeve_cast_shadow = (
        [(17, y) for y in range(13, 23)]
        + [(x, 23) for x in range(9, 18)]
    )
    for sx, sy in sleeve_cast_shadow:
        if (sx, sy) in cedar_idx_grid:
            old_idx = cedar_idx_grid[(sx, sy)]
            if old_idx > 0:
                set_cedar(sx, sy, max(1 if sy < 23 and sx == 17 and sy % 2 == 0 else 0, old_idx - 3))

    # 7. One wide square monk-robe sleeve spilling up and over the front rim
    sleeve_rows = {
        11: {9: 0, 10: 4, 11: 4, 12: 4, 13: 4, 14: 3, 15: 3, 16: 0},
        12: {8: 0, 9: 4, 10: 5, 11: 5, 12: 5, 13: 5, 14: 4, 15: 3, 16: 0},
        13: {8: 0, 9: 5, 10: 5, 11: 5, 12: 5, 13: 4, 14: 4, 15: 3, 16: 0},
        14: {8: 0, 9: 4, 10: 4, 11: 3, 12: 4, 13: 4, 14: 3, 15: 2, 16: 0},
        15: {8: 0, 9: 4, 10: 3, 11: 3, 12: 4, 13: 3, 14: 3, 15: 2, 16: 0},
        16: {8: 0, 9: 4, 10: 3, 11: 2, 12: 4, 13: 3, 14: 3, 15: 2, 16: 0},
        17: {8: 0, 9: 4, 10: 3, 11: 2, 12: 4, 13: 3, 14: 2, 15: 2, 16: 0},
        18: {8: 0, 9: 4, 10: 3, 11: 2, 12: 4, 13: 3, 14: 2, 15: 2, 16: 0},
        19: {8: 0, 9: 3, 10: 3, 11: 2, 12: 3, 13: 3, 14: 2, 15: 1, 16: 0},
        # Wide square cuff hem band
        20: {8: 0, 9: 4, 10: 5, 11: 4, 12: 4, 13: 3, 14: 3, 15: 2, 16: 0},
        # Open cuff slit mouth at bottom edge of wide square sleeve
        21: {8: 0, 9: 3, 10: 1, 11: 0, 12: 0, 13: 0, 14: 1, 15: 2, 16: 0},
        22: {8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0},
    }

    for y, row_map in sleeve_rows.items():
        for x, o_idx in row_map.items():
            px[x, y] = orange[o_idx]
            cedar_idx_grid.pop((x, y), None)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgbs = set()
    for shades in PALETTE.values():
        for hex_str in shades:
            r, g, b, _ = hex_to_rgba(hex_str)
            allowed_rgbs.add((r, g, b))

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_hamper_sprite()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-temple-robe-hamper.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()