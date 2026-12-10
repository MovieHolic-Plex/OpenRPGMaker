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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def build_shape_set(row_spans):
    pts = set()
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            pts.add((x, y))
    return pts


def shape_boundary(pts):
    edge = set()
    for x, y in pts:
        if (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        ):
            edge.add((x, y))
    return edge


def draw_saddlebag_cupboard():
    random.seed(42)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    def set_px(x, y, col):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = col

    def hline(x1, x2, y, col):
        draw.line([(x1, y), (x2, y)], fill=col)

    def vline(x, y1, y2, col):
        draw.line([(x, y1), (x, y2)], fill=col)

    def rect(x1, y1, x2, y2, col):
        draw.rectangle([x1, y1, x2, y2], fill=col)

    # 1. Soft opaque contact shadow under the narrow cupboard base (top-left light -> slight right bias)
    hline(6, 26, 43, asphalt[2])
    hline(5, 27, 44, asphalt[2])
    hline(6, 27, 45, asphalt[2])
    hline(8, 25, 46, asphalt[2])

    hline(6, 26, 44, asphalt[1])
    hline(7, 26, 45, asphalt[1])
    hline(10, 23, 46, asphalt[1])

    hline(7, 25, 43, asphalt[0])
    hline(7, 25, 44, asphalt[0])
    hline(9, 24, 45, asphalt[0])

    # 2. Narrow pine cupboard body & 3/4 top plane (x = 6..25, y = 2..44)
    # Top plane outline & pine planks (y = 2..14)
    hline(7, 24, 2, cedar[0])
    vline(6, 3, 14, cedar[0])
    vline(25, 3, 14, cedar[0])

    # Raised back gallery lip on pine top
    hline(7, 17, 3, cedar[6])
    hline(18, 24, 3, cedar[5])
    hline(7, 15, 4, cedar[4])
    hline(16, 24, 4, cedar[3])

    # Main horizontal pine top boards
    rect(7, 5, 15, 11, cedar[5])
    rect(16, 5, 20, 8, cedar[5])
    rect(16, 9, 20, 11, cedar[4])
    rect(21, 5, 24, 11, cedar[4])
    vline(7, 5, 11, cedar[6])
    hline(8, 24, 8, cedar[3])
    hline(8, 17, 9, cedar[6])

    # Front overhang lip of pine top slab
    hline(7, 18, 12, cedar[6])
    hline(19, 24, 12, cedar[5])
    hline(7, 16, 13, cedar[4])
    hline(17, 24, 13, cedar[3])
    hline(7, 24, 14, cedar[0])

    # Lower pine carcass & vertical stiles (y = 15..44)
    vline(6, 15, 44, cedar[0])
    vline(25, 15, 44, cedar[0])
    rect(7, 15, 18, 41, cedar[4])
    rect(19, 15, 23, 41, cedar[3])
    vline(24, 15, 41, cedar[2])
    vline(7, 24, 40, cedar[5])

    # Subtle pine grain on left and right vertical stiles
    vline(8, 28, 31, cedar[3])
    set_px(7, 35, cedar[4])
    vline(8, 36, 39, cedar[3])
    vline(23, 27, 30, cedar[4])
    vline(23, 35, 39, cedar[2])

    # Upper cross-rail directly above the square open shelf
    hline(7, 16, 25, cedar[4])
    hline(17, 24, 25, cedar[3])
    hline(7, 16, 26, cedar[5])
    hline(17, 22, 26, cedar[4])
    hline(23, 24, 26, cedar[3])

    # Lower rail & sturdy pine feet (y = 40..44)
    hline(7, 16, 40, cedar[5])
    hline(17, 22, 40, cedar[4])
    hline(23, 24, 40, cedar[3])
    hline(7, 14, 41, cedar[4])
    hline(15, 21, 41, cedar[3])
    hline(22, 24, 41, cedar[2])

    # Center apron arch cutout between feet
    hline(10, 21, 42, cedar[0])

    # Left pine foot
    vline(7, 42, 43, cedar[5])
    vline(8, 42, 43, cedar[4])
    vline(9, 42, 43, cedar[3])
    vline(10, 42, 43, cedar[0])
    hline(6, 9, 44, cedar[0])

    # Right pine foot (shaded darker on bottom-right)
    vline(22, 42, 43, cedar[3])
    vline(23, 42, 43, cedar[2])
    vline(24, 42, 43, cedar[2])
    set_px(24, 43, cedar[1])
    vline(21, 42, 43, cedar[0])
    hline(22, 25, 44, cedar[0])

    # Square open shelf (outer frame x = 9..22, y = 27..39; exact 12x12 inner opening x = 10..21, y = 28..39)
    hline(9, 22, 27, cedar[0])
    vline(9, 27, 39, cedar[0])
    vline(22, 28, 34, cedar[3])
    vline(22, 35, 39, cedar[5])

    # Recessed tongue-and-groove pine back wall inside open shelf
    rect(10, 28, 21, 35, cedar[2])
    hline(10, 21, 28, cedar[0])
    hline(10, 14, 29, cedar[0])
    hline(15, 21, 29, cedar[1])
    hline(10, 16, 30, cedar[1])
    vline(10, 28, 36, cedar[0])
    vline(11, 30, 35, cedar[1])
    vline(14, 30, 35, cedar[1])
    vline(18, 30, 35, cedar[1])
    rect(19, 33, 21, 35, cedar[3])

    # 3/4 horizontal interior shelf floor catching top-left light
    hline(10, 21, 36, cedar[1])
    hline(10, 12, 37, cedar[2])
    hline(13, 21, 37, cedar[4])
    hline(10, 11, 38, cedar[3])
    hline(12, 20, 38, cedar[5])
    set_px(21, 38, cedar[4])
    hline(10, 11, 39, cedar[5])
    hline(12, 19, 39, cedar[6])
    hline(20, 21, 39, cedar[5])

    # 3. Leather saddle-yoke strap draped across the pine cupboard's top plane (y = 6..9)
    hline(10, 21, 6, wood[0])
    hline(10, 16, 7, wood[5])
    hline(17, 21, 7, wood[4])
    hline(10, 16, 8, wood[4])
    hline(17, 21, 8, wood[3])
    hline(11, 20, 9, wood[0])
    # Cast shadow of yoke onto front pine top surface
    hline(12, 19, 10, cedar[3])

    # Center reinforcement cinch & brass ring on yoke
    rect(15, 6, 16, 9, darkwood[0])
    set_px(15, 7, yellow[5])
    set_px(16, 7, yellow[3])
    set_px(15, 8, yellow[4])
    set_px(16, 8, yellow[2])

    # 4. Bulky leather lower saddlebag pouches across left and right shoulders
    left_pouch_spans = {
        5: (4, 10),
        6: (3, 11),
        7: (2, 12),
        8: (2, 12),
        9: (1, 12),
        10: (1, 12),
        11: (1, 12),
        12: (1, 12),
        13: (1, 12),
        14: (1, 12),
        15: (1, 12),
        16: (1, 12),
        17: (1, 12),
        18: (1, 12),
        19: (1, 12),
        20: (1, 12),
        21: (1, 12),
        22: (1, 12),
        23: (2, 11),
        24: (2, 10),
        25: (3, 9),
        26: (4, 8),
    }
    right_pouch_spans = {y: (31 - x2, 31 - x1) for y, (x1, x2) in left_pouch_spans.items()}

    left_pouch_pts = build_shape_set(left_pouch_spans)
    left_pouch_edge = shape_boundary(left_pouch_pts)
    for x, y in left_pouch_pts - left_pouch_edge:
        if x == 2 and y <= 17:
            set_px(x, y, wood[4])
        elif x == 2:
            set_px(x, y, wood[3])
        elif x == 3 and y <= 19:
            set_px(x, y, wood[3])
        elif x == 4 and y >= 14:
            set_px(x, y, wood[1])  # Gusset crease
        elif y >= 24:
            set_px(x, y, wood[1])
        else:
            set_px(x, y, wood[2])
    for x, y in left_pouch_edge:
        set_px(x, y, wood[0])

    right_pouch_pts = build_shape_set(right_pouch_spans)
    right_pouch_edge = shape_boundary(right_pouch_pts)
    for x, y in right_pouch_pts - right_pouch_edge:
        if x == 27 and y >= 14:
            set_px(x, y, wood[1])  # Gusset crease
        elif x >= 28 and y >= 19:
            set_px(x, y, wood[1])
        elif x == 29:
            set_px(x, y, wood[1])
        elif y >= 24:
            set_px(x, y, wood[1])
        else:
            set_px(x, y, wood[2])
    for x, y in right_pouch_edge:
        set_px(x, y, wood[0])

    # Pouch contact shadows onto pine cupboard sides
    set_px(9, 26, cedar[2])
    set_px(10, 25, cedar[2])
    set_px(22, 26, cedar[1])
    set_px(23, 26, cedar[1])
    set_px(24, 26, cedar[1])
    set_px(24, 27, cedar[2])

    # 5. Right saddlebag 3/4 top dome & wide brown leather flap (overlapped in center)
    right_flap_spans = {
        5: (21, 27),
        6: (20, 28),
        7: (19, 29),
        8: (19, 29),
        9: (19, 29),
        10: (19, 28),
        11: (18, 28),
        12: (16, 28),
        13: (14, 28),
        14: (13, 28),
        15: (13, 28),
        16: (13, 28),
        17: (13, 28),
        18: (13, 28),
        19: (13, 28),
        20: (13, 28),
        21: (13, 27),
        22: (13, 27),
        23: (14, 26),
        24: (16, 24),
    }
    right_flap_pts = build_shape_set(right_flap_spans)
    right_flap_edge = shape_boundary(right_flap_pts)

    for x, y in right_flap_pts - right_flap_edge:
        if y <= 10:
            # Top dome of right bulky bag
            if x <= 23 and y <= 8:
                set_px(x, y, wood[5])
            elif x >= 27:
                set_px(x, y, wood[3])
            else:
                set_px(x, y, wood[4])
        elif y in (11, 12):
            # Shoulder bend highlight
            if x <= 25:
                set_px(x, y, wood[5])
            else:
                set_px(x, y, wood[4])
        else:
            # Front brown leather flap
            if x >= 24 and y >= 19:
                set_px(x, y, wood[2])
            elif x >= 23 or y >= 20:
                set_px(x, y, wood[3])
            else:
                set_px(x, y, wood[4])

    set_px(21, 7, wood[6])
    # Tooling / stitch accents inside right flap border
    for sy in (14, 16, 18):
        set_px(26, sy, wood[5])
    for sx in (18, 20, 22):
        set_px(sx, 22, wood[4])

    for x, y in right_flap_edge:
        set_px(x, y, wood[0])

    # Cast shadow below right flap onto pine cross-rail and right lower pouch
    hline(16, 22, 25, cedar[1])
    set_px(15, 25, cedar[2])
    set_px(25, 24, wood[1])
    set_px(26, 24, wood[1])
    set_px(27, 23, wood[1])

    # 6. Left saddlebag 3/4 top dome & overlapping brown leather flap
    left_flap_spans = {
        5: (4, 10),
        6: (3, 11),
        7: (2, 12),
        8: (2, 12),
        9: (2, 12),
        10: (3, 13),
        11: (3, 14),
        12: (3, 16),
        13: (3, 18),
        14: (3, 19),
        15: (3, 19),
        16: (3, 19),
        17: (3, 19),
        18: (3, 19),
        19: (3, 19),
        20: (3, 18),
        21: (3, 18),
        22: (4, 17),
        23: (6, 15),
    }
    left_flap_pts = build_shape_set(left_flap_spans)
    left_flap_edge = shape_boundary(left_flap_pts)

    # Cast crisp overlap shadow onto underlying right flap, left pouch, and pine cross-rail
    cedar_set = set(cedar[2:])
    wood_inner_set = set(wood[2:])
    for x, y in left_flap_pts:
        for dx, dy, shade_idx in ((1, 0, 1), (1, 1, 1), (0, 1, 1), (2, 1, 2)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in left_flap_pts and 0 <= nx < w and 0 <= ny < h:
                cur = px[nx, ny]
                if cur in wood_inner_set:
                    set_px(nx, ny, wood[shade_idx])
                elif cur in cedar_set and dy > 0:
                    set_px(nx, ny, cedar[shade_idx])

    for x, y in left_flap_pts - left_flap_edge:
        if y <= 10:
            # Top-left illuminated dome of left bulky bag
            if 4 <= x <= 8 and 6 <= y <= 8:
                set_px(x, y, wood[6])
            elif x == 3 and y in (8, 9):
                set_px(x, y, wood[6])
            elif x >= 11:
                set_px(x, y, wood[4])
            else:
                set_px(x, y, wood[5])
        elif y == 11:
            if 5 <= x <= 10:
                set_px(x, y, wood[6])
            else:
                set_px(x, y, wood[5])
        elif y == 12:
            if x <= 12:
                set_px(x, y, wood[5])
            else:
                set_px(x, y, wood[4])
        else:
            # Overlapping front brown flap with lit bevel near overlap edge
            if (x <= 11 and y <= 16) or (x <= 8 and y <= 19):
                set_px(x, y, wood[5])
            elif (x == 18 and 15 <= y <= 18) or (x == 17 and y in (14, 19, 20)):
                set_px(x, y, wood[5])
            elif y == 22:
                set_px(x, y, wood[3])
            else:
                set_px(x, y, wood[4])

    # Leather stitching accents along left overlapping flap
    for sy in (14, 16, 18):
        set_px(4, sy, wood[6])
    set_px(4, 20, wood[5])
    for sx in (7, 11, 13):
        set_px(sx, 21, wood[5])

    for x, y in left_flap_edge:
        set_px(x, y, wood[0])

    # Extra cast shadow directly under left flap onto pine rail
    hline(10, 14, 24, cedar[1])
    hline(10, 14, 25, cedar[2])

    # 7. Leather cinch straps, brass buckles, and overlap toggle stud
    # Left strap & 3x3 brass buckle (x = 7..9, y = 20..22)
    set_px(8, 18, darkwood[3])
    set_px(8, 19, darkwood[2])
    set_px(7, 20, yellow[5])
    set_px(8, 20, yellow[4])
    set_px(9, 20, yellow[3])
    set_px(7, 21, yellow[4])
    set_px(8, 21, yellow[0])
    set_px(9, 21, yellow[2])
    set_px(7, 22, yellow[3])
    set_px(8, 22, yellow[2])
    set_px(9, 22, yellow[0])
    set_px(8, 23, darkwood[3])
    set_px(8, 24, darkwood[2])
    set_px(8, 25, darkwood[0])

    # Right strap & 3x3 brass buckle (x = 22..24, y = 21..23)
    set_px(23, 19, darkwood[2])
    set_px(23, 20, darkwood[2])
    set_px(22, 21, yellow[4])
    set_px(23, 21, yellow[3])
    set_px(24, 21, yellow[2])
    set_px(22, 22, yellow[3])
    set_px(23, 22, yellow[0])
    set_px(24, 22, yellow[2])
    set_px(22, 23, yellow[2])
    set_px(23, 23, yellow[2])
    set_px(24, 23, yellow[0])
    set_px(23, 24, darkwood[2])
    set_px(23, 25, darkwood[0])

    # Small brass clasp fastening the overlapping flap
    set_px(15, 17, darkwood[2])
    set_px(16, 17, yellow[5])
    set_px(16, 18, yellow[2])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")
    if opaque_pixels == 0:
        raise ValueError("Sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-lodge-saddlebag-cupboard"
    img = draw_saddlebag_cupboard()
    validate_sprite(img, (32, 48))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()