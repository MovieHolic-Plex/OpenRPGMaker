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


def build_ramps():
    ramps = {}
    valid_rgbs = set()
    for name, shades in PALETTE.items():
        ramps[name] = [hex_to_rgba(s) for s in shades]
        for rgba in ramps[name]:
            valid_rgbs.add(rgba[:3])
    return ramps, valid_rgbs


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def is_boundary(mask_fn, x, y):
    if not mask_fn(x, y):
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if not mask_fn(x + dx, y + dy):
            return True
    return False


def draw_washstand_sprite(ramps):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = ramps["wood"]
    steel = ramps["steel"]
    blue = ramps["blue"]
    white = ramps["white"]
    asphalt = ramps["asphalt"]

    # 1. Opaque floor contact shadow beneath the tripod washstand
    for y in range(24, 31):
        for x in range(5, 28):
            if in_ellipse(x, y, 16.0, 27.3, 10.2, 2.3):
                set_px(px, w, h, x, y, asphalt[1])
            if (
                in_ellipse(x, y, 8.0, 29.0, 2.4, 1.2)
                or in_ellipse(x, y, 24.0, 29.0, 2.4, 1.2)
                or in_ellipse(x, y, 16.0, 26.0, 2.2, 1.1)
            ):
                set_px(px, w, h, x, y, asphalt[0])

    # 2. Back-center wooden leg (recessed in shadow behind lower shelf)
    for y in range(17, 26):
        set_px(px, w, h, 15, y, wood[0])
        set_px(px, w, h, 16, y, wood[2] if y < 24 else wood[1])
        set_px(px, w, h, 17, y, wood[0])
    for x in (15, 16, 17):
        set_px(px, w, h, x, 26, wood[0])

    # 3. Lower wooden circular stretcher shelf tying the 3 legs together
    def shelf_top(x, y):
        return in_ellipse(x, y, 16.0, 21.6, 6.8, 1.9)

    def shelf_all(x, y):
        return shelf_top(x, y) or in_ellipse(x, y, 16.0, 22.6, 6.8, 1.9)

    for y in range(19, 26):
        for x in range(8, 25):
            if not shelf_all(x, y):
                continue
            if is_boundary(shelf_all, x, y):
                set_px(px, w, h, x, y, wood[0])
            elif shelf_top(x, y):
                if x <= 12:
                    set_px(px, w, h, x, y, wood[4])
                elif x <= 18:
                    set_px(px, w, h, x, y, wood[2])
                else:
                    set_px(px, w, h, x, y, wood[3])
            else:
                set_px(px, w, h, x, y, wood[2] if x <= 15 else wood[1])

    # 4. Front-left and front-right tapered wooden furniture legs
    for y in range(16, 20):
        # Front-left
        set_px(px, w, h, 8, y, wood[0])
        set_px(px, w, h, 9, y, wood[5])
        set_px(px, w, h, 10, y, wood[4])
        set_px(px, w, h, 11, y, wood[0])
        # Front-right
        set_px(px, w, h, 21, y, wood[0])
        set_px(px, w, h, 22, y, wood[4])
        set_px(px, w, h, 23, y, wood[2])
        set_px(px, w, h, 24, y, wood[0])

    for y in range(20, 26):
        # Front-left
        set_px(px, w, h, 7, y, wood[0])
        set_px(px, w, h, 8, y, wood[5])
        set_px(px, w, h, 9, y, wood[3] if y != 22 else wood[4])
        set_px(px, w, h, 10, y, wood[0])
        # Front-right
        set_px(px, w, h, 22, y, wood[0])
        set_px(px, w, h, 23, y, wood[3])
        set_px(px, w, h, 24, y, wood[1] if y >= 23 else wood[2])
        set_px(px, w, h, 25, y, wood[0])

    for y in range(26, 29):
        # Front-left
        set_px(px, w, h, 7, y, wood[0])
        set_px(px, w, h, 8, y, wood[4] if y < 28 else wood[3])
        set_px(px, w, h, 9, y, wood[0])
        # Front-right
        set_px(px, w, h, 23, y, wood[0])
        set_px(px, w, h, 24, y, wood[2] if y < 28 else wood[1])
        set_px(px, w, h, 25, y, wood[0])

    for x in (7, 8, 9):
        set_px(px, w, h, x, 29, wood[0])
    for x in (23, 24, 25):
        set_px(px, w, h, x, 29, wood[0])

    # 5. Wooden washstand circular tabletop and cylindrical front apron
    def wood_top(x, y):
        return in_ellipse(x, y, 16.0, 11.5, 11.2, 4.5)

    def wood_all(x, y):
        for dy in (0.0, 0.8, 1.6, 2.5):
            if in_ellipse(x, y, 16.0, 11.5 + dy, 11.2, 4.5):
                return True
        return False

    for y in range(6, 20):
        for x in range(4, 29):
            if not wood_all(x, y):
                continue
            if is_boundary(wood_all, x, y):
                set_px(px, w, h, x, y, wood[0])
            elif wood_top(x, y):
                if not wood_top(x, y + 1):
                    # Front top bevel edge catching top-left light
                    if x <= 12:
                        set_px(px, w, h, x, y, wood[6])
                    elif x <= 19:
                        set_px(px, w, h, x, y, wood[5])
                    else:
                        set_px(px, w, h, x, y, wood[4])
                else:
                    light_val = (x - 16.0) + (y - 11.5) * 1.5
                    if light_val < -3.0:
                        set_px(px, w, h, x, y, wood[6])
                    elif light_val < 4.0:
                        set_px(px, w, h, x, y, wood[5])
                    else:
                        set_px(px, w, h, x, y, wood[4])
            else:
                # Vertical wooden front apron
                if x <= 9:
                    set_px(px, w, h, x, y, wood[5])
                elif x <= 14:
                    set_px(px, w, h, x, y, wood[4])
                elif x <= 19:
                    set_px(px, w, h, x, y, wood[3])
                elif x <= 23:
                    set_px(px, w, h, x, y, wood[2])
                else:
                    set_px(px, w, h, x, y, wood[1])

    # Subtle wood grain texture details on apron
    set_px(px, w, h, 11, 17, wood[3])
    set_px(px, w, h, 12, 17, wood[3])
    set_px(px, w, h, 16, 17, wood[2])
    set_px(px, w, h, 17, 17, wood[2])
    set_px(px, w, h, 21, 16, wood[1])

    # 6. Round tin basin set into the top of the wooden washstand
    def basin_outer(x, y):
        return in_ellipse(x, y, 16.0, 11.4, 9.2, 3.6)

    def basin_inner(x, y):
        return in_ellipse(x, y, 16.0, 11.4, 7.5, 2.3)

    for y in range(7, 17):
        for x in range(6, 27):
            if not basin_outer(x, y):
                continue
            if is_boundary(basin_outer, x, y):
                set_px(px, w, h, x, y, steel[0])
            elif not basin_inner(x, y):
                # Rolled tin outer rim resting on wood
                if (9 <= x <= 14 and y <= 9) or (11 <= x <= 16 and y >= 14):
                    set_px(px, w, h, x, y, steel[6])
                elif x <= 20:
                    set_px(px, w, h, x, y, steel[5])
                else:
                    set_px(px, w, h, x, y, steel[4])
            else:
                # Concave sunken tin bowl interior (shadow top-left, lit bottom-right)
                if (y == 10 and x <= 18) or (y == 11 and x <= 11):
                    set_px(px, w, h, x, y, steel[1] if x <= 14 else steel[2])
                else:
                    s = x + y
                    if s <= 24:
                        set_px(px, w, h, x, y, steel[2])
                    elif s <= 28:
                        set_px(px, w, h, x, y, steel[3])
                    elif s <= 31:
                        set_px(px, w, h, x, y, steel[4])
                    else:
                        set_px(px, w, h, x, y, steel[5])

    set_px(px, w, h, 20, 12, steel[6])
    set_px(px, w, h, 21, 12, steel[6])

    # 7. White cloth towel hanging from the left side of the washstand
    # Subtle shadow cast by hanging towel onto left wooden apron and leg
    for sy in range(14, 20):
        if px[8, sy][3] == 255 and px[8, sy] != wood[0]:
            set_px(px, w, h, 8, sy, wood[2] if sy <= 16 else wood[1])

    towel_rows = {
        12: [(4, white[0]), (5, white[0]), (6, white[0])],
        13: [(3, white[0]), (4, white[6]), (5, white[5]), (6, white[4]), (7, white[0])],
        14: [(2, white[0]), (3, white[6]), (4, white[6]), (5, white[3]), (6, white[4]), (7, white[0])],
        15: [(2, white[0]), (3, white[6]), (4, white[5]), (5, white[2]), (6, white[4]), (7, white[0])],
        16: [(2, white[0]), (3, white[6]), (4, white[5]), (5, white[2]), (6, white[4]), (7, white[0])],
        17: [(2, white[0]), (3, white[6]), (4, white[5]), (5, white[2]), (6, white[4]), (7, white[0])],
        18: [(2, white[0]), (3, white[5]), (4, white[5]), (5, white[2]), (6, white[3]), (7, white[0])],
        19: [(2, white[0]), (3, white[5]), (4, white[4]), (5, white[2]), (6, white[3]), (7, white[0])],
        # Woven blue country stripe across towel folds
        20: [(2, white[0]), (3, blue[4]), (4, blue[3]), (5, blue[2]), (6, blue[3]), (7, white[0])],
        21: [(2, white[0]), (3, white[5]), (4, white[4]), (5, white[2]), (6, white[3]), (7, white[0])],
        22: [(3, white[0]), (4, white[4]), (5, white[0]), (6, white[0])],
        23: [(4, white[0])],
    }
    for y, row_pixels in towel_rows.items():
        for x, col in row_pixels:
            set_px(px, w, h, x, y, col)

    # 8. Small blue enamel pitcher standing inside the tin basin
    # Contact shadow of pitcher base on the tin basin interior
    set_px(px, w, h, 14, 12, steel[1])
    set_px(px, w, h, 14, 13, steel[2])
    set_px(px, w, h, 19, 12, steel[1])
    set_px(px, w, h, 19, 13, steel[2])
    set_px(px, w, h, 20, 13, steel[2])

    # Pitcher pixels (note: (21, 6) and (21, 7) remain open inside the handle loop)
    pitcher_rows = {
        2: [(15, blue[0]), (16, blue[0]), (17, blue[0]), (18, blue[0]), (19, blue[0])],
        3: [
            (13, blue[0]),
            (14, blue[5]),
            (15, white[4]),
            (16, white[5]),
            (17, white[4]),
            (18, white[2]),
            (19, blue[3]),
            (20, blue[0]),
        ],
        4: [
            (13, blue[0]),
            (14, blue[0]),
            (15, blue[5]),
            (16, blue[5]),
            (17, blue[4]),
            (18, blue[3]),
            (19, blue[2]),
            (20, blue[0]),
        ],
        5: [
            (14, blue[0]),
            (15, blue[4]),
            (16, blue[4]),
            (17, blue[3]),
            (18, blue[2]),
            (19, blue[0]),
            (20, blue[3]),
            (21, blue[2]),
            (22, blue[0]),
        ],
        6: [
            (14, blue[0]),
            (15, blue[5]),
            (16, blue[4]),
            (17, blue[3]),
            (18, blue[2]),
            (19, blue[1]),
            (20, blue[0]),
            (22, blue[3]),
            (23, blue[0]),
        ],
        7: [
            (13, blue[0]),
            (14, blue[5]),
            (15, blue[5]),
            (16, blue[4]),
            (17, blue[3]),
            (18, blue[2]),
            (19, blue[1]),
            (20, blue[0]),
            (22, blue[2]),
            (23, blue[0]),
        ],
        8: [
            (13, blue[0]),
            (14, blue[4]),
            (15, blue[5]),
            (16, blue[4]),
            (17, blue[3]),
            (18, blue[2]),
            (19, blue[1]),
            (20, blue[0]),
            (21, blue[2]),
            (22, blue[0]),
        ],
        9: [
            (13, blue[0]),
            (14, white[5]),
            (15, blue[4]),
            (16, blue[4]),
            (17, blue[3]),
            (18, blue[2]),
            (19, white[2]),
            (20, blue[0]),
            (21, blue[0]),
        ],
        10: [
            (13, blue[0]),
            (14, blue[4]),
            (15, white[6]),
            (16, white[5]),
            (17, white[4]),
            (18, white[3]),
            (19, blue[1]),
            (20, blue[0]),
        ],
        11: [
            (14, blue[0]),
            (15, blue[4]),
            (16, blue[3]),
            (17, blue[2]),
            (18, blue[1]),
            (19, blue[0]),
        ],
        12: [
            (14, blue[0]),
            (15, blue[3]),
            (16, blue[2]),
            (17, blue[2]),
            (18, blue[1]),
            (19, blue[0]),
        ],
        13: [(15, blue[0]), (16, blue[0]), (17, blue[0]), (18, blue[0])],
    }
    for y, row_pixels in pitcher_rows.items():
        for x, col in row_pixels:
            set_px(px, w, h, x, y, col)

    return img


def validate_sprite(img, expected_size, valid_rgbs):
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
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ramps, valid_rgbs = build_ramps()
    sprite = draw_washstand_sprite(ramps)
    validate_sprite(sprite, (32, 32), valid_rgbs)
    sprite.save(os.path.join(out_dir, "fa-pail-lid-washstand.png"), format="PNG")


if __name__ == "__main__":
    main()