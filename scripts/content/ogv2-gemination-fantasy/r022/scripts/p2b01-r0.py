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
    allowed: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def ellipse_y_bounds(x: int, cx: float, cy: float, rx: float, ry: float) -> tuple[int, int] | None:
    t = (x - cx) / rx
    if abs(t) >= 1.0:
        return None
    dy = ry * math.sqrt(1.0 - t * t)
    y_min = int(math.ceil(cy - dy - 1e-9))
    y_max = int(math.floor(cy + dy + 1e-9))
    if y_min > y_max:
        return None
    return (y_min, y_max)


def cylinder_shade_idx(x: int, x_left: int, x_right: int) -> int:
    u = (x - x_left) / float(x_right - x_left)
    if u < 0.13:
        return 4
    if u < 0.22:
        return 5
    if u < 0.35:
        return 6
    if u < 0.48:
        return 5
    if u < 0.63:
        return 4
    if u < 0.78:
        return 3
    if u < 0.90:
        return 2
    return 1


def draw_left_loop_handle(draw: ImageDraw.ImageDraw, hx: int, hy: int, steel: list[tuple[int, int, int, int]]) -> None:
    # 4px wide (hx..hx+3) x 5px tall (hy..hy+4) flat loop ear handle projecting left from pot wall at hx+4
    draw.line([(hx + 1, hy), (hx + 3, hy)], fill=steel[0])

    draw.point((hx, hy + 1), fill=steel[0])
    draw.point((hx + 1, hy + 1), fill=steel[6])
    draw.point((hx + 2, hy + 1), fill=steel[5])
    draw.point((hx + 3, hy + 1), fill=steel[4])
    draw.point((hx + 4, hy + 1), fill=steel[2])

    draw.point((hx, hy + 2), fill=steel[0])
    draw.point((hx + 1, hy + 2), fill=steel[5])
    draw.point((hx + 2, hy + 2), fill=steel[0])
    draw.point((hx + 3, hy + 2), fill=steel[0])

    draw.point((hx, hy + 3), fill=steel[0])
    draw.point((hx + 1, hy + 3), fill=steel[4])
    draw.point((hx + 2, hy + 3), fill=steel[3])
    draw.point((hx + 3, hy + 3), fill=steel[2])
    draw.point((hx + 4, hy + 3), fill=steel[1])

    draw.line([(hx + 1, hy + 4), (hx + 3, hy + 4)], fill=steel[0])


def draw_right_loop_handle(draw: ImageDraw.ImageDraw, hx: int, hy: int, steel: list[tuple[int, int, int, int]]) -> None:
    # 4px wide (hx..hx+3) x 5px tall (hy..hy+4) flat loop ear handle projecting right from pot wall at hx-1
    draw.line([(hx, hy), (hx + 2, hy)], fill=steel[0])

    draw.point((hx - 1, hy + 1), fill=steel[1])
    draw.point((hx, hy + 1), fill=steel[3])
    draw.point((hx + 1, hy + 1), fill=steel[4])
    draw.point((hx + 2, hy + 1), fill=steel[5])
    draw.point((hx + 3, hy + 1), fill=steel[0])

    draw.point((hx, hy + 2), fill=steel[0])
    draw.point((hx + 1, hy + 2), fill=steel[0])
    draw.point((hx + 2, hy + 2), fill=steel[3])
    draw.point((hx + 3, hy + 2), fill=steel[0])

    draw.point((hx - 1, hy + 3), fill=steel[1])
    draw.point((hx, hy + 3), fill=steel[1])
    draw.point((hx + 1, hy + 3), fill=steel[2])
    draw.point((hx + 2, hy + 3), fill=steel[2])
    draw.point((hx + 3, hy + 3), fill=steel[0])

    draw.line([(hx, hy + 4), (hx + 2, hy + 4)], fill=steel[0])


def draw_mess_kit_stack() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = [hex_to_rgba(c) for c in PALETTE["steel"]]
    asphalt = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    # 1. Soft opaque contact shadow under the bottom pot (biased slightly bottom-right for top-left light)
    for y in range(26, 31):
        for x in range(5, 28):
            d = ((x - 16.2) / 11.2) ** 2 + ((y - 25.6) / 4.9) ** 2
            if d <= 0.72:
                draw.point((x, y), fill=asphalt[0])
            elif d <= 1.0:
                draw.point((x, y), fill=asphalt[1])

    # 2. Top Pot (x = 7..24): cylindrical front wall + 3/4 top oval rim + deep dark oval interior opening
    for x in range(7, 25):
        top_bounds = ellipse_y_bounds(x, 15.5, 6.5, 9.05, 4.75)
        if top_bounds is None:
            continue
        y_min_t, y_max_t = top_bounds
        in_bounds = ellipse_y_bounds(x, 15.5, 6.5, 6.9, 2.85)

        # Cylindrical wall extending down into the middle pot
        for y in range(y_max_t + 1, 18):
            if x == 7 or x == 24:
                draw.point((x, y), fill=steel[0])
            else:
                idx = cylinder_shade_idx(x, 7, 24)
                if y == y_max_t + 1:
                    idx = max(1, min(4, idx - 2))
                draw.point((x, y), fill=steel[idx])

        # 3/4 top plane (rolled rim and dark oval opening)
        for y in range(y_min_t, y_max_t + 1):
            if y == y_min_t or x == 7 or x == 24:
                draw.point((x, y), fill=steel[0])
                continue

            if in_bounds is not None and in_bounds[0] <= y <= in_bounds[1]:
                y_min_in, y_max_in = in_bounds
                if y == y_min_in or y == y_max_in or x == 9 or x == 22:
                    draw.point((x, y), fill=steel[0])
                else:
                    # Deep hollow tin interior shaded with top-left light hitting far right inner curve
                    if x <= 15 or y == 8:
                        draw.point((x, y), fill=steel[0])
                    elif x in (16, 17) or (x == 18 and y == 5) or x == 21:
                        draw.point((x, y), fill=steel[1])
                    elif x == 20 and y in (6, 7):
                        draw.point((x, y), fill=steel[3])
                    else:
                        draw.point((x, y), fill=steel[2])
            else:
                if y == y_max_t:
                    if x <= 12:
                        draw.point((x, y), fill=steel[3])
                    elif x <= 18:
                        draw.point((x, y), fill=steel[2])
                    else:
                        draw.point((x, y), fill=steel[1])
                elif y > 6.5:
                    if 10 <= x <= 13:
                        draw.point((x, y), fill=steel[6])
                    elif x in (8, 9, 14, 15, 16):
                        draw.point((x, y), fill=steel[5])
                    elif 17 <= x <= 19:
                        draw.point((x, y), fill=steel[4])
                    elif x in (20, 21):
                        draw.point((x, y), fill=steel[3])
                    else:
                        draw.point((x, y), fill=steel[2])
                else:
                    if 9 <= x <= 12:
                        draw.point((x, y), fill=steel[6])
                    elif x in (8, 13, 14, 15):
                        draw.point((x, y), fill=steel[5])
                    elif 16 <= x <= 19:
                        draw.point((x, y), fill=steel[4])
                    elif 20 <= x <= 22:
                        draw.point((x, y), fill=steel[3])
                    else:
                        draw.point((x, y), fill=steel[2])

    # Top pot handle bracket rivets & flat loop ear handles (y = 6..10)
    draw.point((8, 10), fill=steel[5])
    draw.point((8, 11), fill=steel[2])
    draw.point((23, 10), fill=steel[3])
    draw.point((23, 11), fill=steel[1])
    draw_left_loop_handle(draw, 3, 6, steel)
    draw_right_loop_handle(draw, 25, 6, steel)

    # 3. Middle Pot (x = 6..25): nested step rim + cylindrical front wall
    for x in range(6, 26):
        mid_bounds = ellipse_y_bounds(x, 15.5, 12.5, 9.98, 4.75)
        if mid_bounds is None:
            continue
        _, y_max_m = mid_bounds

        if x == 6:
            draw.point((6, 12), fill=steel[0])
            draw.point((6, 13), fill=steel[5])
            draw.point((6, 14), fill=steel[4])
            draw.line([(6, 15), (6, 22)], fill=steel[0])
        elif x == 25:
            draw.point((25, 12), fill=steel[0])
            draw.point((25, 13), fill=steel[2])
            draw.point((25, 14), fill=steel[1])
            draw.line([(25, 15), (25, 22)], fill=steel[0])
        else:
            # 1px dark nesting trench behind middle pot's front rolled rim
            trench_col = steel[1] if 9 <= x <= 13 else steel[0]
            draw.point((x, y_max_m - 1), fill=trench_col)

            # Rolled front rim highlight arc
            if 9 <= x <= 13:
                rim_col = steel[6]
            elif x in (7, 8, 14, 15, 16):
                rim_col = steel[5]
            elif 17 <= x <= 19:
                rim_col = steel[4]
            elif 20 <= x <= 22:
                rim_col = steel[3]
            else:
                rim_col = steel[2]
            draw.point((x, y_max_m), fill=rim_col)

            # Cylindrical wall below rim
            for y in range(y_max_m + 1, 24):
                idx = cylinder_shade_idx(x, 6, 25)
                if y == y_max_m + 1:
                    idx = max(1, min(4, idx - 2))
                draw.point((x, y), fill=steel[idx])

    # Middle pot handle bracket rivets & flat loop ear handles (y = 12..16)
    draw.point((7, 16), fill=steel[5])
    draw.point((7, 17), fill=steel[2])
    draw.point((24, 16), fill=steel[3])
    draw.point((24, 17), fill=steel[1])
    draw_left_loop_handle(draw, 2, 12, steel)
    draw_right_loop_handle(draw, 26, 12, steel)

    # 4. Bottom Pot (x = 5..26): widest nested step rim + broad cylindrical body + curved base
    for x in range(5, 27):
        bot_rim_bounds = ellipse_y_bounds(x, 15.5, 18.5, 10.98, 4.75)
        bot_base_bounds = ellipse_y_bounds(x, 15.5, 24.5, 10.98, 4.75)
        if bot_rim_bounds is None or bot_base_bounds is None:
            continue
        _, y_max_b = bot_rim_bounds
        _, y_base = bot_base_bounds

        if x == 5:
            draw.point((5, 18), fill=steel[0])
            draw.point((5, 19), fill=steel[5])
            draw.point((5, 20), fill=steel[3])
            draw.line([(5, 21), (5, y_base)], fill=steel[0])
        elif x == 26:
            draw.point((26, 18), fill=steel[0])
            draw.point((26, 19), fill=steel[2])
            draw.point((26, 20), fill=steel[1])
            draw.line([(26, 21), (26, y_base)], fill=steel[0])
        else:
            # 1px dark nesting trench behind bottom pot's front rolled rim
            trench_col = steel[1] if 8 <= x <= 13 else steel[0]
            draw.point((x, y_max_b - 1), fill=trench_col)

            # Rolled front rim highlight arc
            if 8 <= x <= 13:
                rim_col = steel[6]
            elif x in (6, 7, 14, 15, 16):
                rim_col = steel[5]
            elif 17 <= x <= 20:
                rim_col = steel[4]
            elif 21 <= x <= 23:
                rim_col = steel[3]
            else:
                rim_col = steel[2]
            draw.point((x, y_max_b), fill=rim_col)

            # Broad lower tin body and rounded base
            for y in range(y_max_b + 1, y_base):
                idx = cylinder_shade_idx(x, 5, 26)
                if y == y_max_b + 1:
                    idx = max(1, min(4, idx - 2))
                elif y == y_base - 1:
                    idx = max(1, idx - 1)
                elif y == y_max_b + 2 and x == 8:
                    idx = 6
                draw.point((x, y), fill=steel[idx])

            # Bottom outline
            draw.point((x, y_base), fill=steel[0])

    # Bottom pot handle bracket rivets & flat loop ear handles (y = 18..22)
    draw.point((6, 22), fill=steel[5])
    draw.point((6, 23), fill=steel[2])
    draw.point((25, 22), fill=steel[3])
    draw.point((25, 23), fill=steel[1])
    draw_left_loop_handle(draw, 1, 18, steel)
    draw_right_loop_handle(draw, 27, 18, steel)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> None:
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
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_mess_kit_stack()
    validate_sprite(sprite, (32, 32), allowed_rgb)

    out_path = os.path.join(str(out_dir), "fa-mess-kit-stack.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()