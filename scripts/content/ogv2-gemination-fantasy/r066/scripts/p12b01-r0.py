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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


def build_allowed_rgbs():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            allowed.add(hex_to_rgb(h))
    return allowed


def validate_sprite(img, expected_size, allowed_rgbs):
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
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_copper_helmet_stool():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pix = img.load()

    copper = [hex_to_rgba(c) for c in PALETTE["orange"]]
    cushion = [hex_to_rgba(c) for c in PALETTE["pink"]]
    iron = [hex_to_rgba(c) for c in PALETTE["steel"]]
    shadow = [hex_to_rgba(c) for c in PALETTE["ink"]]

    def put(x, y, color):
        if 0 <= x < w and 0 <= y < h:
            pix[x, y] = color

    def hspan(x1, x2, y, color):
        for x in range(x1, x2 + 1):
            put(x, y, color)

    # 1. Opaque soft contact shadows on floor (top-left light -> slight down-right shift)
    # Back-center foot shadow
    put(19, 39, shadow[2])
    put(13, 40, shadow[2])
    hspan(14, 18, 40, shadow[1])
    put(19, 40, shadow[2])

    # Soft central ambient cast shadow directly beneath the inverted helmet seat
    hspan(12, 20, 42, shadow[2])
    hspan(14, 18, 42, shadow[1])
    hspan(11, 21, 43, shadow[2])
    hspan(13, 19, 43, shadow[1])
    hspan(13, 19, 44, shadow[2])

    # Front-left foot contact shadow
    put(8, 44, shadow[2])
    put(3, 45, shadow[1])
    hspan(4, 6, 45, shadow[0])
    put(7, 45, shadow[1])
    put(8, 45, shadow[2])

    # Front-right foot contact shadow
    put(30, 44, shadow[2])
    put(25, 45, shadow[1])
    hspan(26, 28, 45, shadow[0])
    put(29, 45, shadow[1])
    put(30, 45, shadow[2])

    # 2. Back-center third iron leg and 3-way wrought-iron stretcher braces
    for y in range(27, 37):
        put(14, y, iron[0])
        put(15, y, iron[2] if y <= 29 else iron[3])
        put(16, y, iron[1])
        put(17, y, iron[0])

    # Splayed back-center iron foot
    put(13, 37, iron[0])
    put(14, 37, iron[3])
    put(15, 37, iron[3])
    put(16, 37, iron[2])
    put(17, 37, iron[1])
    put(18, 37, iron[0])

    put(13, 38, iron[0])
    put(14, 38, iron[2])
    put(15, 38, iron[2])
    put(16, 38, iron[1])
    put(17, 38, iron[1])
    put(18, 38, iron[0])

    hspan(13, 18, 39, iron[0])

    # Diagonal stretcher bar: front-left leg (x=6, y=36) -> back leg collar (x=14, y=33)
    left_brace_steps = [
        (7, 35, iron[3]),
        (8, 35, iron[3]),
        (9, 34, iron[3]),
        (10, 34, iron[3]),
        (11, 33, iron[2]),
        (12, 33, iron[2]),
        (13, 32, iron[2]),
    ]
    for bx, by_top, core_col in left_brace_steps:
        put(bx, by_top, iron[0])
        put(bx, by_top + 1, core_col)
        put(bx, by_top + 2, iron[0])

    # Diagonal stretcher bar: back leg collar (x=17, y=33) -> front-right leg (x=25, y=36)
    right_brace_steps = [
        (18, 32, iron[2]),
        (19, 33, iron[2]),
        (20, 33, iron[2]),
        (21, 34, iron[2]),
        (22, 34, iron[2]),
        (23, 35, iron[1]),
        (24, 35, iron[1]),
    ]
    for bx, by_top, core_col in right_brace_steps:
        put(bx, by_top, iron[0])
        put(bx, by_top + 1, core_col)
        put(bx, by_top + 2, iron[0])

    # Riveted stretcher collar on the back leg
    put(14, 32, iron[0])
    put(15, 32, iron[3])
    put(16, 32, iron[2])
    put(17, 32, iron[0])

    put(14, 33, iron[2])
    put(15, 33, iron[4])
    put(16, 33, iron[2])
    put(17, 33, iron[1])

    put(14, 34, iron[0])
    put(15, 34, iron[1])
    put(16, 34, iron[1])
    put(17, 34, iron[0])

    # 3. Plain round upside-down copper helmet dome & rolled rim
    helmet_spans = {
        7: (6, 25),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (9, 22),
        26: (11, 20),
        27: (13, 18),
    }

    # Spherical copper shading across the inverted dome
    cx, cy, rad = 15.5, 16.5, 11.2
    lx, ly, lz = -0.52, -0.48, 0.706
    for y, (x1, x2) in helmet_spans.items():
        for x in range(x1, x2 + 1):
            nx = (x - cx) / rad
            ny = (y - cy) / rad
            nz_sq = 1.0 - nx * nx - ny * ny
            nz = math.sqrt(nz_sq) if nz_sq > 0.04 else 0.2
            ndotl = nx * lx + ny * ly + nz * lz
            if ndotl > 0.89:
                col = copper[5]
            elif ndotl > 0.68:
                col = copper[4]
            elif ndotl > 0.41:
                col = copper[3]
            elif ndotl > 0.18:
                col = copper[2]
            else:
                col = copper[1]
            put(x, y, col)

    # Subtle hand-hammered copper facets along shading transitions
    put(10, 19, copper[5])
    put(11, 19, copper[5])
    put(10, 20, copper[5])
    put(13, 20, copper[4])
    put(12, 22, copper[4])
    put(16, 21, copper[3])
    put(19, 22, copper[2])
    put(15, 24, copper[2])

    # Crisp 1px dark copper outline around the helmet silhouette
    for y, (x1, x2) in helmet_spans.items():
        put(x1, y, copper[0])
        put(x2, y, copper[0])
    # Clean corner connections along 2px bottom curvature steps
    put(6, 7, copper[0])
    put(7, 7, copper[0])
    put(24, 7, copper[0])
    put(25, 7, copper[0])
    put(10, 25, copper[0])
    put(21, 25, copper[0])
    put(12, 26, copper[0])
    put(19, 26, copper[0])
    hspan(13, 18, 27, copper[0])

    # Rolled copper rim detailing (left, right, and front lip)
    # Left rolled rim arc (y=8..14)
    put(6, 8, copper[4])
    for y in (9, 10):
        put(5, y, copper[5])
        put(6, y, copper[4])
    put(5, 11, copper[4])
    put(6, 11, copper[3])
    put(5, 12, copper[4])
    put(6, 12, copper[3])
    put(7, 12, copper[4])
    put(5, 13, copper[3])
    put(6, 13, copper[4])
    put(7, 13, copper[4])
    put(8, 13, copper[5])

    # Right rolled rim arc (y=8..14)
    put(25, 8, copper[2])
    for y in (9, 10):
        put(25, y, copper[3])
        put(26, y, copper[2] if y == 9 else copper[1])
    put(25, 11, copper[2])
    put(26, 11, copper[1])
    put(24, 12, copper[3])
    put(25, 12, copper[2])
    put(26, 12, copper[1])
    put(23, 13, copper[3])
    put(24, 13, copper[2])
    put(25, 13, copper[1])
    put(26, 13, copper[1])

    # Inner rim outline cradling the cushion opening
    for y in range(8, 12):
        put(7, y, copper[0])
        put(24, y, copper[0])
    put(8, 12, copper[0])
    put(23, 12, copper[0])
    put(9, 13, copper[0])
    put(10, 13, copper[0])
    put(21, 13, copper[0])
    put(22, 13, copper[0])
    hspan(11, 20, 14, copper[0])

    # Front rolled copper lip (2px rounded lip + 1px under-lip crease)
    # Left-front lip transition (x=6..10)
    put(6, 14, copper[3])
    put(7, 14, copper[4])
    put(8, 14, copper[4])
    put(9, 14, copper[5])
    put(10, 14, copper[5])

    put(7, 15, copper[1])
    put(8, 15, copper[1])
    put(9, 15, copper[4])
    put(10, 15, copper[4])

    put(9, 16, copper[1])
    put(10, 16, copper[1])

    # Center-front rolled lip (x=11..20)
    put(11, 15, copper[5])
    put(12, 15, copper[5])
    hspan(13, 18, 15, copper[4])
    put(19, 15, copper[3])
    put(20, 15, copper[3])

    hspan(11, 13, 16, copper[4])
    hspan(14, 17, 16, copper[3])
    hspan(18, 20, 16, copper[2])

    hspan(11, 16, 17, copper[1])
    hspan(17, 20, 17, copper[0])

    # Right-front lip transition (x=21..25)
    put(21, 14, copper[3])
    put(22, 14, copper[2])
    put(23, 14, copper[2])
    put(24, 14, copper[1])
    put(25, 14, copper[1])

    put(21, 15, copper[2])
    put(22, 15, copper[2])
    put(23, 15, copper[0])
    put(24, 15, copper[0])

    put(21, 16, copper[0])
    put(22, 16, copper[0])

    # 4. Plush button-tufted cushion nestled inside the inverted copper helmet
    cushion_rows = {
        4: (12, 19),
        5: (10, 21),
        6: (9, 22),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
        13: (11, 20),
    }

    # Base pillow volume shading (lit from top-left)
    for y, (x1, x2) in cushion_rows.items():
        for x in range(x1, x2 + 1):
            dx = (x - 13.0) / 8.5
            dy = (y - 6.5) / 5.5
            dist = dx * dx + dy * dy
            if dist < 0.22:
                col = cushion[4]
            elif dist < 0.72:
                col = cushion[3]
            elif dist < 1.35:
                col = cushion[2]
            else:
                col = cushion[1]
            put(x, y, col)

    # Exposed upper crown outline of the cushion puffing above the back helmet rim
    hspan(12, 19, 3, cushion[0])
    put(10, 4, cushion[0])
    put(11, 4, cushion[0])
    put(20, 4, cushion[0])
    put(21, 4, cushion[0])
    put(9, 5, cushion[0])
    put(22, 5, cushion[0])
    put(8, 6, cushion[0])
    put(23, 6, cushion[0])

    # Compressed cushion tuck shading where fabric tucks into the copper rim
    for y in range(8, 12):
        put(8, y, cushion[2] if y <= 10 else cushion[1])
        put(23, y, cushion[1] if y <= 9 else cushion[0])
    put(9, 12, cushion[1])
    put(10, 12, cushion[2])
    put(21, 12, cushion[1])
    put(22, 12, cushion[0])
    hspan(11, 15, 13, cushion[1])
    hspan(16, 20, 13, cushion[0])

    # Four quilted upholstery creases radiating from the central tuft dimple
    put(13, 7, cushion[2])
    put(11, 6, cushion[2])
    put(18, 7, cushion[1])
    put(20, 6, cushion[1])
    put(13, 11, cushion[1])
    put(11, 12, cushion[1])
    put(18, 11, cushion[1])
    put(20, 12, cushion[1])

    # Plump lobe highlights around the tuft
    hspan(13, 15, 4, cushion[4])
    hspan(12, 16, 5, cushion[4])
    put(10, 8, cushion[4])
    put(11, 8, cushion[4])
    put(10, 9, cushion[4])
    hspan(14, 16, 11, cushion[3])

    # Central recessed dimple and gleaming copper upholstery button
    put(15, 8, cushion[1])
    put(16, 8, cushion[1])
    put(14, 9, cushion[1])
    put(15, 9, copper[5])
    put(16, 9, copper[2])
    put(17, 9, cushion[0])
    put(15, 10, cushion[0])
    put(16, 10, cushion[0])

    # 5. Front-left and front-right wrought-iron side brackets, splayed legs, and feet
    # Front-left mounting bracket clasping left flank of copper bowl (y=17..20)
    put(4, 17, iron[0])
    put(5, 17, iron[4])
    put(6, 17, iron[0])

    for y in (18, 19, 20):
        put(3, y, iron[0])
        put(4, y, iron[4] if y < 20 else iron[3])
        put(5, y, iron[3])
        put(6, y, iron[2])
        put(7, y, iron[0])
    # Rivet on front-left bracket
    put(5, 19, iron[5])
    put(5, 20, iron[1])

    # Upper front-left leg shaft (y=21..30)
    for y in range(21, 31):
        put(4, y, iron[0])
        put(5, y, iron[4] if y <= 26 else iron[3])
        put(6, y, iron[2])
        put(7, y, iron[0])

    # Splay transition & lower front-left leg shaft (y=31..41)
    put(3, 31, iron[0])
    put(4, 31, iron[4])
    put(5, 31, iron[2])
    put(6, 31, iron[1])
    put(7, 31, iron[0])
    for y in range(32, 42):
        put(3, y, iron[0])
        put(4, y, iron[3])
        put(5, y, iron[2])
        put(6, y, iron[0])
    # Seamless forged weld into left stretcher bar at y=36
    put(6, 36, iron[2])

    # Splayed front-left iron foot (y=42..44)
    put(2, 42, iron[0])
    put(3, 42, iron[4])
    put(4, 42, iron[3])
    put(5, 42, iron[2])
    put(6, 42, iron[0])

    put(2, 43, iron[0])
    put(3, 43, iron[4])
    put(4, 43, iron[3])
    put(5, 43, iron[2])
    put(6, 43, iron[1])
    put(7, 43, iron[0])

    hspan(2, 7, 44, iron[0])

    # Front-right mounting bracket clasping right flank of copper bowl (y=17..20)
    put(25, 17, iron[0])
    put(26, 17, iron[3])
    put(27, 17, iron[0])

    for y in (18, 19, 20):
        put(24, y, iron[0])
        put(25, y, iron[3] if y == 18 else iron[2])
        put(26, y, iron[2])
        put(27, y, iron[1])
        put(28, y, iron[0])
    # Rivet on front-right bracket
    put(26, 19, iron[4])
    put(26, 20, iron[1])

    # Upper front-right leg shaft (y=21..30)
    for y in range(21, 31):
        put(24, y, iron[0])
        put(25, y, iron[3])
        put(26, y, iron[1])
        put(27, y, iron[0])

    # Splay transition & lower front-right leg shaft (y=31..41)
    put(24, 31, iron[0])
    put(25, 31, iron[3])
    put(26, 31, iron[2])
    put(27, 31, iron[1])
    put(28, 31, iron[0])
    for y in range(32, 42):
        put(25, y, iron[0])
        put(26, y, iron[2])
        put(27, y, iron[1])
        put(28, y, iron[0])
    # Seamless forged weld into right stretcher bar at y=36
    put(25, 36, iron[1])

    # Splayed front-right iron foot (y=42..44)
    put(25, 42, iron[0])
    put(26, 42, iron[3])
    put(27, 42, iron[2])
    put(28, 42, iron[1])
    put(29, 42, iron[0])

    put(24, 43, iron[0])
    put(25, 43, iron[3])
    put(26, 43, iron[2])
    put(27, 43, iron[1])
    put(28, 43, iron[1])
    put(29, 43, iron[0])

    hspan(24, 29, 44, iron[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgbs = build_allowed_rgbs()
    sprite_id = "fa-copper-helmet-plumestand"
    img = draw_copper_helmet_stool()
    validate_sprite(img, (32, 48), allowed_rgbs)

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()