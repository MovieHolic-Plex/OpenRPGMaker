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


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def validate_sprite(img, allowed_rgb):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_hollow_reed_raft():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    soil = [hex_to_rgba(c) for c in PALETTE["soil"]]
    yellow = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    cha = [hex_to_rgba(c) for c in PALETTE["cha"]]
    cavity_dark = hex_to_rgba(PALETTE["darkwood"][0])

    def put(x, y, color):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color

    # 1. River mud base interior spans (auto-outlined in soil[0] afterward)
    mud_spans = {
        2: [(5, 8), (13, 18), (23, 26)],
        3: [(4, 27)],
        4: [(3, 28)],
        5: [(3, 28)],
        6: [(2, 28)],
        7: [(2, 29)],
        8: [(2, 29)],
        9: [(2, 29)],
        10: [(2, 29)],
        11: [(2, 29)],
        12: [(2, 29)],
        13: [(3, 29)],
        14: [(5, 17), (19, 27)],
    }

    mud_interior = set()
    for y, spans in mud_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                mud_interior.add((x, y))
                # Top-left lit river mud shading
                if y <= 3:
                    col = soil[3] if x < 18 else soil[2]
                elif x <= 3:
                    col = soil[3] if y <= 10 else soil[2]
                elif x >= 28:
                    col = soil[2] if y <= 8 else soil[1]
                elif y >= 13:
                    col = soil[1] if x > 22 else soil[2]
                else:
                    col = soil[2]
                put(x, y, col)

    # Subtle wet mud ridges and highlights (top-left light)
    mud_highlights = [
        (6, 2, soil[4]),
        (7, 2, soil[3]),
        (15, 2, soil[3]),
        (16, 2, soil[4]),
        (2, 7, soil[4]),
        (2, 8, soil[3]),
        (3, 6, soil[3]),
        (29, 7, soil[3]),
        (6, 14, soil[3]),
        (13, 14, soil[3]),
        (20, 14, soil[3]),
        (21, 14, soil[2]),
        (28, 13, soil[1]),
        (29, 12, soil[1]),
        (29, 13, soil[1]),
    ]
    for mx, my, mc in mud_highlights:
        if (mx, my) in mud_interior:
            put(mx, my, mc)

    # Watertight soil[0] outline around the river mud silhouette
    for y in range(h):
        for x in range(w):
            if (x, y) not in mud_interior:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (x + dx, y + dy) in mud_interior:
                        put(x, y, soil[0])
                        break

    # 2. Helper functions for drawing 3/4 top-down broken hollow golden reeds
    def draw_reed_6px(x0, y_back, yf, node_y=None):
        # Broken splintered rear tip wedged in mud
        put(x0 + 1, y_back, yellow[0])
        put(x0 + 2, y_back, yellow[3])
        put(x0 + 3, y_back, yellow[2])
        put(x0 + 4, y_back, yellow[0])

        # Top cylinder plane
        for y in range(y_back + 1, yf):
            put(x0 + 0, y, yellow[0])
            put(x0 + 1, y, yellow[4])
            put(x0 + 2, y, yellow[3])
            put(x0 + 3, y, yellow[2])
            put(x0 + 4, y, yellow[1])
            put(x0 + 5, y, yellow[0])

        # Optional reed segment node (groove + raised lit ring)
        if node_y is not None and y_back + 1 < node_y < yf - 1:
            put(x0 + 1, node_y - 1, yellow[2])
            put(x0 + 2, node_y - 1, yellow[2])
            put(x0 + 3, node_y - 1, yellow[1])
            put(x0 + 4, node_y - 1, yellow[1])
            put(x0 + 1, node_y, yellow[5])
            put(x0 + 2, node_y, yellow[4])
            put(x0 + 3, node_y, yellow[3])
            put(x0 + 4, node_y, yellow[2])

        # Thick front hollow cut face (2x2 hollow opening inside circular golden wall)
        put(x0 + 0, yf, yellow[0])
        put(x0 + 1, yf, yellow[2])
        put(x0 + 2, yf, yellow[5])
        put(x0 + 3, yf, yellow[4])
        put(x0 + 4, yf, yellow[1])
        put(x0 + 5, yf, yellow[0])

        put(x0 + 0, yf + 1, yellow[0])
        put(x0 + 1, yf + 1, yellow[4])
        put(x0 + 2, yf + 1, cavity_dark)
        put(x0 + 3, yf + 1, cavity_dark)
        put(x0 + 4, yf + 1, yellow[2])
        put(x0 + 5, yf + 1, yellow[0])

        put(x0 + 0, yf + 2, yellow[0])
        put(x0 + 1, yf + 2, yellow[3])
        put(x0 + 2, yf + 2, cavity_dark)
        put(x0 + 3, yf + 2, yellow[1])
        put(x0 + 4, yf + 2, yellow[1])
        put(x0 + 5, yf + 2, yellow[0])

        put(x0 + 1, yf + 3, yellow[0])
        put(x0 + 2, yf + 3, yellow[2])
        put(x0 + 3, yf + 3, yellow[1])
        put(x0 + 4, yf + 3, yellow[0])

        put(x0 + 2, yf + 4, yellow[0])
        put(x0 + 3, yf + 4, yellow[0])

    def draw_reed_5px(x0, y_back, yf, node_y=None):
        # Broken splintered rear tip
        put(x0 + 1, y_back, yellow[0])
        put(x0 + 2, y_back, yellow[3])
        put(x0 + 3, y_back, yellow[0])

        # Top cylinder plane
        for y in range(y_back + 1, yf):
            put(x0 + 0, y, yellow[0])
            put(x0 + 1, y, yellow[4])
            put(x0 + 2, y, yellow[3])
            put(x0 + 3, y, yellow[1])
            put(x0 + 4, y, yellow[0])

        if node_y is not None and y_back + 1 < node_y < yf - 1:
            put(x0 + 1, node_y - 1, yellow[2])
            put(x0 + 2, node_y - 1, yellow[1])
            put(x0 + 3, node_y - 1, yellow[1])
            put(x0 + 1, node_y, yellow[5])
            put(x0 + 2, node_y, yellow[4])
            put(x0 + 3, node_y, yellow[2])

        # Front hollow cut face (1x2 hollow core)
        put(x0 + 0, yf, yellow[0])
        put(x0 + 1, yf, yellow[3])
        put(x0 + 2, yf, yellow[5])
        put(x0 + 3, yf, yellow[2])
        put(x0 + 4, yf, yellow[0])

        put(x0 + 0, yf + 1, yellow[0])
        put(x0 + 1, yf + 1, yellow[4])
        put(x0 + 2, yf + 1, cavity_dark)
        put(x0 + 3, yf + 1, yellow[2])
        put(x0 + 4, yf + 1, yellow[0])

        put(x0 + 0, yf + 2, yellow[0])
        put(x0 + 1, yf + 2, yellow[3])
        put(x0 + 2, yf + 2, cavity_dark)
        put(x0 + 3, yf + 2, yellow[1])
        put(x0 + 4, yf + 2, yellow[0])

        put(x0 + 1, yf + 3, yellow[0])
        put(x0 + 2, yf + 3, yellow[2])
        put(x0 + 3, yf + 3, yellow[0])

        put(x0 + 2, yf + 4, yellow[0])

    def draw_reed_7px(x0, y_back, yf):
        # Jagged double-pronged broken rear tip
        put(x0 + 2, y_back, yellow[0])
        put(x0 + 3, y_back, yellow[3])
        put(x0 + 4, y_back, yellow[0])

        put(x0 + 1, y_back + 1, yellow[0])
        put(x0 + 2, y_back + 1, yellow[4])
        put(x0 + 3, y_back + 1, yellow[2])
        put(x0 + 4, y_back + 1, soil[1])  # mud inside rear splinter notch
        put(x0 + 5, y_back + 1, yellow[2])
        put(x0 + 6, y_back + 1, yellow[0])

        for y in range(y_back + 2, yf):
            put(x0 + 0, y, yellow[0])
            put(x0 + 1, y, yellow[4])
            put(x0 + 2, y, yellow[4])
            put(x0 + 3, y, yellow[3])
            put(x0 + 4, y, yellow[2])
            put(x0 + 5, y, yellow[1])
            put(x0 + 6, y, yellow[0])

        # Longitudinal fracture crack below rear split
        put(x0 + 4, y_back + 2, yellow[0])

        # Thickest front hollow cut face (3x2 hollow core with inner wall bounce light)
        put(x0 + 0, yf, yellow[0])
        put(x0 + 1, yf, yellow[2])
        put(x0 + 2, yf, yellow[5])
        put(x0 + 3, yf, yellow[5])
        put(x0 + 4, yf, yellow[4])
        put(x0 + 5, yf, yellow[1])
        put(x0 + 6, yf, yellow[0])

        put(x0 + 0, yf + 1, yellow[0])
        put(x0 + 1, yf + 1, yellow[4])
        put(x0 + 2, yf + 1, cavity_dark)
        put(x0 + 3, yf + 1, cavity_dark)
        put(x0 + 4, yf + 1, yellow[0])
        put(x0 + 5, yf + 1, yellow[2])
        put(x0 + 6, yf + 1, yellow[0])

        put(x0 + 0, yf + 2, yellow[0])
        put(x0 + 1, yf + 2, yellow[3])
        put(x0 + 2, yf + 2, cavity_dark)
        put(x0 + 3, yf + 2, yellow[0])
        put(x0 + 4, yf + 2, yellow[1])
        put(x0 + 5, yf + 2, yellow[1])
        put(x0 + 6, yf + 2, yellow[0])

        put(x0 + 1, yf + 3, yellow[0])
        put(x0 + 2, yf + 3, yellow[3])
        put(x0 + 3, yf + 3, yellow[2])
        put(x0 + 4, yf + 3, yellow[1])
        put(x0 + 5, yf + 3, yellow[0])

        put(x0 + 2, yf + 4, yellow[0])
        put(x0 + 3, yf + 4, yellow[0])
        put(x0 + 4, yf + 4, yellow[0])

    # Draw the 5 staggered broken reeds in back-to-front depth order
    # Reed 4 (x=18..23, recessed shorter broken stalk)
    draw_reed_6px(18, y_back=1, yf=8, node_y=4)
    put(21, 6, yellow[1])  # small longitudinal crack near broken front
    put(21, 7, yellow[0])

    # Reed 1 (x=3..7, left thinner stalk) & Reed 3 (x=13..18, center stalk)
    draw_reed_5px(3, y_back=3, yf=9, node_y=6)
    draw_reed_6px(13, y_back=2, yf=9, node_y=None)

    # Reed 2 (x=7..13, thickest forward hero stalk) & Reed 5 (x=23..28, right stalk)
    draw_reed_7px(7, y_back=1, yf=10)
    draw_reed_6px(23, y_back=3, yf=10, node_y=7)

    # 3. Contact shadows & overlapping mud fingers so reeds sit wedged IN the mud
    contact_shadows = [
        # Under Reed 1
        (4, 13), (5, 14), (6, 13), (6, 14),
        # Under Reed 2
        (7, 13), (8, 14), (12, 14), (13, 13),
        # Under Reed 3
        (14, 13), (15, 14), (16, 14), (17, 13),
        # Under shorter Reed 4 (deep pocket before mud ridge)
        (19, 12), (20, 13), (21, 13), (22, 12), (22, 13),
        # Under Reed 5
        (23, 13), (24, 14), (27, 14),
    ]
    for sx, sy in contact_shadows:
        put(sx, sy, cavity_dark)

    # Wet mud fingers overlapping outer/rear edges of the broken reeds
    mud_overlaps = [
        (7, 2, soil[2]),
        (7, 3, soil[1]),
        (13, 2, soil[1]),
        (18, 2, soil[1]),
        (23, 3, soil[2]),
        (23, 4, soil[1]),
        (27, 3, soil[1]),
        (28, 4, soil[1]),
        (3, 12, soil[2]),
        (3, 13, soil[1]),
        (28, 13, soil[1]),
    ]
    for ox, oy, oc in mud_overlaps:
        put(ox, oy, oc)

    # 4. Cast shadow from the broad brown leaf onto the golden reed tops underneath
    leaf_cast_shadow = [
        (8, 9, yellow[2]),
        (9, 9, yellow[2]),
        (10, 9, yellow[1]),
        (11, 9, yellow[1]),
        (12, 9, yellow[1]),
        (14, 8, yellow[2]),
        (15, 8, yellow[2]),
        (16, 8, yellow[1]),
        (17, 8, yellow[1]),
        (19, 7, yellow[2]),
        (20, 6, yellow[2]),
    ]
    for lx, ly, lc in leaf_cast_shadow:
        put(lx, ly, lc)

    # 5. Broad brown leaf caught diagonally across the reeds (cha ramp)
    # Legend: O=cha[0] outline, 2=cha[2], 3=cha[3], 4=cha[4], 5=cha[5], 6=cha[6] vein glint
    leaf_map = {
        "O": cha[0],
        "2": cha[2],
        "3": cha[3],
        "4": cha[4],
        "5": cha[5],
        "6": cha[6],
    }
    leaf_rows = [
        (3, 5, ".....OOOOOO....."),
        (4, 5, "...OO455444OOO.."),
        (5, 5, "..O45446554334OO"),
        (6, 5, ".O45655332322OO."),
        (7, 5, "O3O332322OOOO..."),
        (8, 5, ".O.OOOOOO......."),
    ]
    for y, x_start, pattern in leaf_rows:
        for i, ch in enumerate(pattern):
            if ch != ".":
                put(x_start + i, y, leaf_map[ch])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_hollow_reed_raft()
    if sprite.size != (32, 16):
        raise ValueError(f"Expected 32x16 sprite, got {sprite.size}")
    validate_sprite(sprite, allowed_rgb)

    out_path = os.path.join(out_dir, "fa-hollow-reed-raft.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()