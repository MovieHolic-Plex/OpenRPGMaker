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


def build_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed.add((r, g, b))
    return ramps, allowed


def draw_moon_sickle_cradle_rack(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px_access = img.load()

    wood = ramps["wood"]
    cedar = ramps["cedar"]
    blue = ramps["blue"]
    cream = ramps["cream"]
    coolwhite = ramps["coolwhite"]
    pavement = ramps["pavement"]

    # 1. Soft opaque contact shadows beneath the two downward crescent points
    shadow_dark = pavement[0]
    shadow_soft = pavement[1]

    for x in (6, 7, 10):
        px_access[x, 44] = shadow_soft
    for x in (7, 8, 9):
        px_access[x, 45] = shadow_dark
    for x in (6, 10):
        px_access[x, 45] = shadow_soft

    for x in (21, 24, 25):
        px_access[x, 44] = shadow_soft
    for x in (22, 23, 24):
        px_access[x, 45] = shadow_dark
    for x in (21, 25):
        px_access[x, 45] = shadow_soft

    # 2. Construct 3/4 top-down wooden crescent moon arch standing on its two points
    cx = 15.5
    cy_out = 26.5
    rx_out = 13.8
    ry_back_up = 23.2
    ry_front_up = 14.7
    ry_out_dn = 22.05

    cy_in = 30.0
    rx_in = 8.9
    ry_in_up = 10.2
    ry_in_dn = 17.3

    def y_back_outer(px: float) -> float:
        t = min(1.0, abs(px - cx) / rx_out)
        return cy_out - ry_back_up * math.sqrt(max(0.0, 1.0 - t * t))

    def y_front_outer(px: float) -> float:
        t = min(1.0, abs(px - cx) / rx_out)
        return cy_out - ry_front_up * math.sqrt(max(0.0, 1.0 - t * t))

    def y_front_inner(px: float) -> float:
        if abs(px - cx) >= rx_in:
            return cy_in
        t = abs(px - cx) / rx_in
        return cy_in - ry_in_up * math.sqrt(max(0.0, 1.0 - t * t))

    wood_mask = [[False for _ in range(h)] for _ in range(w)]
    for y in range(3, 45):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dx = px - cx
            if py <= cy_out:
                in_outer = (dx / rx_out) ** 2 + ((py - cy_out) / ry_back_up) ** 2 <= 1.0
            else:
                in_outer = (dx / rx_out) ** 2 + ((py - cy_out) / ry_out_dn) ** 2 <= 1.0

            if not in_outer:
                continue

            in_hollow = False
            if py >= 19.8:
                if py <= cy_in:
                    in_hollow = (dx / rx_in) ** 2 + ((py - cy_in) / ry_in_up) ** 2 < 1.0
                else:
                    ty = min(1.0, (py - cy_in) / ry_in_dn)
                    dx_in = rx_in * math.sqrt(max(0.0, 1.0 - ty * ty))
                    dx_in = max(dx_in, 5.6)
                    in_hollow = abs(dx) < dx_in

            if not in_hollow:
                wood_mask[x][y] = True

    for y in range(3, 45):
        py = y + 0.5
        for x in range(w):
            if not wood_mask[x][y]:
                continue

            px = x + 0.5
            up_out = (y == 0) or (not wood_mask[x][y - 1])
            dn_out = (y == h - 1) or (not wood_mask[x][y + 1])
            lf_out = (x == 0) or (not wood_mask[x - 1][y])
            rt_out = (x == w - 1) or (not wood_mask[x + 1][y])

            if up_out or dn_out or lf_out or rt_out:
                # Material-specific outline shaded from top-left light
                if up_out and y < 25 and x < 21:
                    px_access[x, y] = cedar[0]
                elif lf_out and x < 14 and y < 34 and not dn_out:
                    px_access[x, y] = wood[1]
                else:
                    px_access[x, y] = wood[0]
                continue

            yf = y_front_outer(px)
            yb = y_back_outer(px)

            # Crisp 3D ridge between visible 3/4 top plane and vertical front face
            if py <= cy_out + 0.5 and abs(py - yf) <= 0.65:
                if x <= 12:
                    col = cedar[6]
                elif x <= 21:
                    col = cedar[5]
                elif x <= 25:
                    col = cedar[4]
                else:
                    col = cedar[3]
                px_access[x, y] = col
            elif py < yf:
                # Visible 3/4 top plane of the thick wooden crescent
                depth_t = (py - yb) / max(1.0, yf - yb)
                if x <= 8:
                    col = cedar[6] if depth_t < 0.35 else cedar[5]
                elif x <= 17:
                    col = cedar[5]
                elif x <= 24:
                    col = cedar[4]
                else:
                    col = cedar[3]

                # Curved wood-grain rings across top plane
                if 0.44 <= depth_t <= 0.58:
                    if x <= 15:
                        col = cedar[4]
                    elif x <= 24:
                        col = cedar[3]
                    else:
                        col = cedar[2]

                # Contact cast shadow from right edge of the draped cloak onto wood top
                if x == 22 and 6 <= y <= 15:
                    col = cedar[2]
                elif x == 23 and 8 <= y <= 14:
                    col = cedar[3]

                px_access[x, y] = col
            else:
                # Front face of the wooden crescent stand
                if x < 16:
                    if y <= 23:
                        col = cedar[4] if x <= 10 else cedar[3]
                    elif y <= 34:
                        col = cedar[4] if (x <= 4 and y <= 29) else cedar[3]
                        if x >= 5 and y >= 28:
                            col = cedar[2] if not wood_mask[x + 2][y] else col
                    else:
                        col = cedar[3] if y <= 39 else cedar[2]
                else:
                    if y <= 25:
                        col = cedar[3] if y <= 19 else cedar[2]
                    elif y <= 35:
                        col = cedar[2] if x >= 26 else wood[3]
                    else:
                        col = cedar[2] if (x >= 24 and y <= 39) else wood[3]

                # Inner arch underside shadow bevel for 3D thickness
                y_in = y_front_inner(px)
                if 19 <= y <= 26 and abs(px - cx) < rx_in and (y_in - py) <= 1.6 and py < y_in:
                    col = wood[2]
                elif y >= 21 and y <= 33:
                    if x < 16 and not wood_mask[min(w - 1, x + 2)][y] and wood_mask[min(w - 1, x + 1)][y]:
                        if y <= 26:
                            col = wood[2]
                    elif x > 16 and not wood_mask[max(0, x - 2)][y] and wood_mask[max(0, x - 1)][y]:
                        col = wood[2] if y <= 28 else wood[3]

                # Cast shadow from hanging cloak onto right shoulder front face
                if x == 22 and 15 <= y <= 21:
                    col = wood[2]

                px_access[x, y] = col

    # Subtle elven lunar diamond inlay carved on exposed upper-left wooden front face
    px_access[9, 16] = cedar[6]
    px_access[8, 16] = cedar[5]
    px_access[9, 15] = cedar[5]
    px_access[10, 16] = cedar[3]
    px_access[9, 17] = cedar[2]

    # 3. Folded blue cloak draped over the curved top of the crescent stand
    # Top plane wraps from back edge (y=2..5) across the 3/4 top deck to front knuckle (y=11..14),
    # then hangs vertically down in 3 pleats to a wavy trimmed hem (y=35..37).
    y_top_map = {
        12: 3,
        13: 2,
        14: 2,
        15: 2,
        16: 2,
        17: 2,
        18: 3,
        19: 3,
        20: 4,
        21: 5,
    }
    y_bend_map = {
        12: 12,
        13: 12,
        14: 11,
        15: 11,
        16: 11,
        17: 12,
        18: 12,
        19: 13,
        20: 13,
        21: 14,
    }
    y_bot_map = {
        11: 35,
        12: 36,
        13: 36,
        14: 35,
        15: 37,
        16: 37,
        17: 37,
        18: 35,
        19: 36,
        20: 36,
        21: 35,
    }

    # Draw cloak top plane + vertical front hanging folds
    for x in range(11, 22):
        y_start = 18 if x == 11 else y_top_map[x]
        y_end = y_bot_map[x]
        ybend = 18 if x == 11 else y_bend_map[x]

        for y in range(y_start, y_end + 1):
            # Outer cloak outlines using darkest shades of blue ramp
            if x == 11:
                px_access[x, y] = blue[1] if y <= 26 else blue[0]
                continue
            if x == 12 and y < 18:
                px_access[x, y] = blue[1]
                continue
            if x == 21:
                px_access[x, y] = blue[0]
                continue
            if y == y_start:
                px_access[x, y] = blue[1] if x <= 17 else blue[0]
                continue
            if y == y_end:
                px_access[x, y] = blue[0]
                continue

            # Wavy bottom elven hem trim one pixel above bottom outline
            if y == y_end - 1:
                if x in (12, 15):
                    px_access[x, y] = cream[5]
                elif x in (13, 16):
                    px_access[x, y] = cream[4]
                elif x in (17, 19):
                    px_access[x, y] = cream[3]
                else:
                    px_access[x, y] = cream[2]
                continue

            # Cloak 3/4 top plane wrapping over the curved top of the crescent
            if y <= ybend:
                if y == ybend:
                    # Front-bend knuckle highlight where fabric turns downward
                    if x in (13, 15, 16):
                        col = blue[5]
                    elif x in (14, 17, 19):
                        col = blue[4]
                    else:
                        col = blue[3]
                else:
                    if x == 13:
                        col = blue[5] if y >= 4 else blue[4]
                    elif x == 14:
                        col = blue[3]
                    elif x in (15, 16):
                        col = blue[5] if (x == 15 and 4 <= y <= 10) else blue[4]
                    elif x == 17:
                        col = blue[4]
                    elif x == 18:
                        col = blue[3] if y <= 7 else blue[2]
                    elif x == 19:
                        col = blue[3]
                    else:
                        col = blue[2]
                px_access[x, y] = col
                continue

            # Vertical hanging cloak front face sculpted into 3 pleats
            if x == 12:
                col = blue[4] if y <= 20 else blue[3]
            elif x == 13:
                col = blue[3] if y <= 28 else blue[2]
            elif x == 14:
                # Recessed fold valley 1
                col = blue[2] if y <= 16 else blue[1]
            elif x == 15:
                # Main center pleat bright left crest
                if y <= 14:
                    col = blue[5]
                elif y <= 24:
                    col = blue[4]
                else:
                    col = blue[3]
            elif x == 16:
                col = blue[4] if y <= 18 else blue[3]
            elif x == 17:
                col = blue[3] if y <= 22 else blue[2]
            elif x == 18:
                # Recessed fold valley 2
                col = blue[2] if y <= 15 else blue[1]
            elif x == 19:
                col = blue[3] if y <= 21 else blue[2]
            else:
                # Shaded right pleat slope (x == 20)
                col = blue[2] if y <= 18 else blue[1]

            px_access[x, y] = col

    # Layered upper cloak collar fold and small silver moon-clasp pin
    px_access[13, 15] = blue[2]
    px_access[14, 16] = blue[1]
    px_access[15, 17] = blue[1]
    px_access[16, 17] = blue[1]
    px_access[17, 16] = blue[1]
    px_access[18, 15] = blue[1]
    px_access[15, 15] = coolwhite[5]
    px_access[16, 15] = coolwhite[2]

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
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ramps, allowed_rgb = build_ramps()
    sprite_id = "fa-elven-moon-sickle-cradle-rack"
    img = draw_moon_sickle_cradle_rack(ramps)
    validate_sprite(img, (32, 48), allowed_rgb)

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()