import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_dungeon_puzzle_jigsaw() -> Image.Image:
    """32x16: Two thick stone jigsaw pieces slightly apart: ochre round tab facing slate round socket, beveled front edges."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    oc = PAL["yellow"]   # 0..5 dark-to-light ochre stone
    sl = PAL["kawara"]   # 0..7 dark-to-light slate stone
    sh = PAL["ink"][0]   # opaque dark contact shadow

    # --- Soft contact shadows under both thick stone pieces ---
    hline(img, 2, 10, 14, sh)
    px(img, 2, 13, sh)
    px(img, 10, 13, sh)
    px(img, 11, 12, sh)
    hline(img, 12, 14, 13, sh)
    px(img, 15, 11, sh)
    px(img, 16, 10, sh)

    hline(img, 19, 29, 14, sh)
    px(img, 19, 13, sh)
    px(img, 29, 13, sh)
    px(img, 30, 12, sh)
    px(img, 18, 6, sh)

    # =========================================================
    # LEFT PIECE: OCHRE STONE WITH ROUND TAB FACING RIGHT
    # Top plane y=2..7 (6px), beveled front edge y=8, thick wall y=9..12, outline y=13
    # =========================================================
    # Main block outlines
    hline(img, 3, 10, 1, oc[0])
    px(img, 2, 2, oc[0])
    vline(img, 1, 3, 11, oc[0])
    px(img, 2, 12, oc[0])
    hline(img, 3, 9, 13, oc[0])
    px(img, 10, 12, oc[0])

    # Main block top plane (y=2..7)
    hline(img, 3, 8, 2, oc[4])
    hline(img, 9, 10, 2, oc[3])
    fill_rect(img, 2, 3, 10, 7, oc[3])
    # Top-left rim lighting & subtle chiseled stone texture
    vline(img, 2, 3, 6, oc[4])
    px(img, 3, 3, oc[4])
    px(img, 4, 3, oc[4])
    px(img, 3, 4, oc[4])
    px(img, 2, 7, oc[5])  # front-left bevel glint
    # Stone pits / weathered cracks on top face
    px(img, 7, 4, oc[2])
    px(img, 8, 5, oc[2])
    px(img, 5, 6, oc[2])
    px(img, 10, 6, oc[2])
    # Ridge highlight just behind front bevel
    hline(img, 3, 7, 7, oc[4])
    hline(img, 8, 9, 7, oc[3])
    px(img, 10, 7, oc[3])

    # Prominent 45-degree beveled front edge (y=8 on main face, wrapping corners at x=2,10)
    hline(img, 3, 6, 8, oc[5])
    hline(img, 7, 9, 8, oc[4])
    px(img, 10, 8, oc[2])
    vline(img, 2, 8, 11, oc[3])  # left chamfered vertical corner

    # Thick stone front vertical face (y=9..12)
    hline(img, 3, 8, 9, oc[2])
    px(img, 9, 9, oc[1])
    hline(img, 3, 7, 10, oc[2])
    hline(img, 8, 9, 10, oc[1])
    hline(img, 3, 9, 11, oc[1])
    hline(img, 3, 9, 12, oc[1])
    # Front face stone blocks / vertical crack & lower bounce
    px(img, 6, 9, oc[1])
    px(img, 6, 10, oc[1])
    px(img, 5, 10, oc[3])
    px(img, 4, 11, oc[2])
    vline(img, 10, 9, 11, oc[1])

    # Pinched neck (x=11) + upper/lower shoulder right outlines
    px(img, 11, 2, oc[0])
    px(img, 11, 3, oc[0])
    px(img, 11, 4, oc[4])
    px(img, 11, 5, oc[3])
    px(img, 11, 6, oc[4])  # neck front bevel
    vline(img, 11, 7, 10, oc[1])
    px(img, 11, 11, oc[0])

    # Round tab bulb protruding right (x=12..15, outline x=16)
    hline(img, 12, 14, 2, oc[0])
    px(img, 15, 3, oc[0])
    vline(img, 16, 4, 9, oc[0])
    px(img, 15, 10, oc[0])
    px(img, 14, 11, oc[0])
    px(img, 13, 12, oc[0])
    px(img, 12, 11, oc[0])

    # Tab bulb top surface (y=3..6)
    hline(img, 12, 13, 3, oc[4])
    px(img, 14, 3, oc[3])
    fill_rect(img, 12, 4, 15, 5, oc[3])
    px(img, 12, 4, oc[4])
    px(img, 13, 4, oc[4])
    px(img, 15, 5, oc[2])
    hline(img, 12, 14, 6, oc[3])

    # Tab bulb front bevel (y=6..7) & curved cylindrical vertical front wall (y=8..11)
    hline(img, 12, 13, 7, oc[4])
    px(img, 14, 7, oc[3])
    px(img, 15, 6, oc[2])
    for y in range(8, 11):
        px(img, 12, y, oc[2])
        px(img, 13, y, oc[2] if y < 10 else oc[1])
        px(img, 14, y, oc[1])
    vline(img, 15, 7, 9, oc[1])
    px(img, 13, 11, oc[1])

    # =========================================================
    # RIGHT PIECE: SLATE STONE WITH MATCHING ROUND SOCKET ON LEFT
    # =========================================================
    # Outer outlines (with notched mouth indentation on left at y=5..6)
    hline(img, 20, 28, 1, sl[0])
    px(img, 19, 2, sl[0])
    px(img, 29, 2, sl[0])
    vline(img, 18, 3, 5, sl[0])
    vline(img, 18, 7, 11, sl[0])
    px(img, 19, 12, sl[0])
    hline(img, 20, 28, 13, sl[0])
    px(img, 29, 12, sl[0])
    vline(img, 30, 3, 11, sl[0])

    # Solid slate top surface first (then carve round socket on left)
    hline(img, 20, 26, 2, sl[6])
    hline(img, 27, 28, 2, sl[5])
    fill_rect(img, 19, 3, 29, 7, sl[5])
    # Top surface texture & right edge shading
    vline(img, 29, 3, 6, sl[4])
    px(img, 25, 3, sl[6])
    px(img, 26, 3, sl[6])
    px(img, 27, 5, sl[4])
    px(img, 28, 6, sl[4])
    px(img, 26, 6, sl[4])

    # Carve matching round socket on left (pinched jaws at x=19..20, round cavity x=21..24)
    # Upper jaw (y=3..5 at x=19..20)
    px(img, 19, 3, sl[6])
    px(img, 20, 3, sl[6])
    px(img, 19, 4, sl[3])  # beveled upper jaw lip
    px(img, 20, 4, sl[1])
    px(img, 19, 5, sl[1])  # recessed dark wall under upper jaw
    px(img, 20, 5, sl[1])
    # Lower jaw outline cutting cleanly in front at y=6
    px(img, 19, 6, sl[0])
    px(img, 20, 6, sl[0])
    px(img, 19, 7, sl[6])
    px(img, 20, 7, sl[6])

    # Round inner socket cavity (x=21..24, y=3..6): dark rim + curved vertical inner slate wall
    hline(img, 21, 23, 3, sl[0])
    px(img, 24, 3, sl[5])
    # y=4..5 inner curved vertical wall (darker on left, catching top-left light on right curve x=23..24)
    px(img, 21, 4, sl[1])
    px(img, 22, 4, sl[1])
    px(img, 23, 4, sl[2])
    px(img, 24, 4, sl[3])
    px(img, 25, 4, sl[4])

    px(img, 21, 5, sl[1])
    px(img, 22, 5, sl[2])
    px(img, 23, 5, sl[2])
    px(img, 24, 5, sl[3])
    px(img, 25, 5, sl[4])

    # Bottom rim of round socket cavity at y=6
    hline(img, 21, 23, 6, sl[0])
    px(img, 24, 6, sl[5])

    # Front ridge & prominent 45-degree beveled front edge (y=7..8)
    hline(img, 21, 25, 7, sl[6])
    hline(img, 26, 28, 7, sl[5])
    px(img, 29, 7, sl[4])

    px(img, 19, 8, sl[7])  # bright front-left bevel glint
    hline(img, 20, 24, 8, sl[7])
    hline(img, 25, 28, 8, sl[6])
    px(img, 29, 8, sl[3])

    # Left & right chamfered vertical corners of slate slab
    vline(img, 19, 9, 11, sl[4])
    vline(img, 29, 9, 11, sl[2])

    # Thick slate vertical front face (y=9..12)
    hline(img, 20, 26, 9, sl[3])
    hline(img, 27, 28, 9, sl[2])
    hline(img, 20, 25, 10, sl[3])
    hline(img, 26, 28, 10, sl[2])
    hline(img, 20, 28, 11, sl[2])
    hline(img, 20, 28, 12, sl[2])
    # Chiseled slate cracks & subtle surface detail on front wall
    px(img, 24, 9, sl[2])
    px(img, 24, 10, sl[1])
    px(img, 25, 11, sl[1])
    px(img, 22, 10, sl[4])
    px(img, 21, 11, sl[3])
    hline(img, 26, 28, 12, sl[1])

    return img


def _draw_single_iron_weight(
    img: Image.Image,
    base_xl: int,
    base_xr: int,
    top_xl: int,
    top_xr: int,
    grip_xl: int,
    grip_xr: int,
    y_grip: int,
    top_rows: int,
    slope_rows: int,
) -> None:
    """Draws one squat iron scale counterweight in 3/4 view with broad flat base, narrower top, and cut-through rectangular grip."""
    fe = PAL["kuro"]  # 0..7 dark-to-light forged cast iron

    # Vertical landmarks:
    # y_grip: top outline of rectangular grip
    # y_grip + 1: top flat surface of grip bar
    # y_grip + 2: front upper bar + top inner outline of cut-through hole
    # y_grip + 3: open cut-through hole row (above back rim of narrower top!)
    # y_top_back = y_grip + 4: back outline of narrower top plane (closes hole bottom!)
    y_top_back = y_grip + 4
    y_top_front = y_top_back + top_rows  # front rim highlight of narrower top plane

    hole_xl = grip_xl + 3
    hole_xr = grip_xr - 3

    # 1. Narrower flat top plane (y_top_back .. y_top_front)
    hline(img, top_xl + 1, top_xr - 1, y_top_back, fe[0])
    for y in range(y_top_back + 1, y_top_front):
        px(img, top_xl, y, fe[0])
        px(img, top_xr, y, fe[0])
        mid = (top_xl + top_xr) // 2
        for x in range(top_xl + 1, top_xr):
            if x <= mid - 1:
                px(img, x, y, fe[6] if y == y_top_back + 1 else fe[5])
            elif x <= mid + 2:
                px(img, x, y, fe[5])
            else:
                px(img, x, y, fe[4])

    # Front rim highlight of narrower top plane
    px(img, top_xl, y_top_front, fe[0])
    px(img, top_xr, y_top_front, fe[0])
    for x in range(top_xl + 1, top_xr):
        if x <= top_xl + 3:
            px(img, x, y_top_front, fe[7])
        elif x <= (top_xl + top_xr) // 2 + 1:
            px(img, x, y_top_front, fe[6])
        else:
            px(img, x, y_top_front, fe[5])

    # 2. Raised rectangular grip cut through the narrower top
    # Top outline of rectangular grip
    hline(img, grip_xl, grip_xr, y_grip, fe[0])
    # Top plane of grip bar
    px(img, grip_xl, y_grip + 1, fe[0])
    px(img, grip_xr, y_grip + 1, fe[0])
    for x in range(grip_xl + 1, grip_xr):
        if x <= grip_xl + 2:
            px(img, x, y_grip + 1, fe[7])
        elif x <= hole_xr:
            px(img, x, y_grip + 1, fe[6])
        else:
            px(img, x, y_grip + 1, fe[5])

    # Upper bar front + hole top outline (y_grip + 2)
    px(img, grip_xl, y_grip + 2, fe[0])
    px(img, grip_xl + 1, y_grip + 2, fe[5])
    px(img, grip_xl + 2, y_grip + 2, fe[4])
    hline(img, hole_xl, hole_xr, y_grip + 2, fe[0])
    px(img, grip_xr - 2, y_grip + 2, fe[3])
    px(img, grip_xr - 1, y_grip + 2, fe[3])
    px(img, grip_xr, y_grip + 2, fe[0])

    # Open cut-through hole row (y_grip + 3) & post bases (y_grip + 4 .. y_grip + 5)
    for dy in (3, 4):
        yy = y_grip + dy
        # Left vertical grip post
        px(img, grip_xl, yy, fe[0])
        px(img, grip_xl + 1, yy, fe[5])
        px(img, grip_xl + 2, yy, fe[0])
        # Note: at dy == 3, hole_xl..hole_xr is intentionally untouched (cut clean through!)
        # At dy == 4 (y_top_back), hole_xl..hole_xr already has fe[0] back outline!
        # Right vertical grip post
        px(img, grip_xr - 2, yy, fe[0])
        px(img, grip_xr - 1, yy, fe[3])
        px(img, grip_xr, yy, fe[0])

    # Grip base & recessed cut-through channel on narrower top deck (y_top_back + 1)
    y_deck = y_top_back + 1
    px(img, grip_xl, y_deck, fe[0])
    px(img, grip_xl + 1, y_deck, fe[4])
    px(img, grip_xl + 2, y_deck, fe[2])
    for x in range(hole_xl, hole_xr + 1):
        px(img, x, y_deck, fe[1] if x < hole_xr else fe[2])
    px(img, grip_xr - 2, y_deck, fe[1])
    px(img, grip_xr - 1, y_deck, fe[3])
    px(img, grip_xr, y_deck, fe[0])
    # Small cast shadow from grip to the right on the narrower top deck
    if grip_xr + 1 < top_xr:
        px(img, grip_xr + 1, y_deck, fe[3])
        if y_deck + 1 < y_top_front:
            px(img, grip_xr + 1, y_deck + 1, fe[3])
    if y_deck + 1 < y_top_front:
        for x in range(grip_xr - 1, min(grip_xr + 1, top_xr)):
            px(img, x, y_deck + 1, fe[3])

    # 3. Squat flared trapezoidal body (y_top_front + 1 .. y_base_top - 1)
    y_slope_start = y_top_front + 1
    for i in range(slope_rows):
        y = y_slope_start + i
        t = (i + 1) / float(slope_rows)
        xl = int(round(top_xl + (base_xl - top_xl) * t))
        xr = int(round(top_xr + (base_xr - top_xr) * t))
        px(img, xl, y, fe[0])
        px(img, xr, y, fe[0])

        left_bevel_end = xl + 3
        right_bevel_start = xr - 3
        mid_x = (xl + xr) // 2

        for x in range(xl + 1, xr):
            if x < left_bevel_end:
                px(img, x, y, fe[5])
            elif x == left_bevel_end:
                px(img, x, y, fe[6])  # lit front-left facet ridge
            elif x == right_bevel_start:
                px(img, x, y, fe[2])  # front-right facet corner
            elif x > right_bevel_start:
                px(img, x, y, fe[2] if x == right_bevel_start + 1 else fe[1])
            else:
                px(img, x, y, fe[4] if x <= mid_x else fe[3])

        # Stamped forged denomination mark on center front face
        if i == slope_rows // 2 - 1:
            hline(img, mid_x - 1, mid_x + 1, y, fe[2])
        elif i == slope_rows // 2:
            hline(img, mid_x - 1, mid_x + 1, y, fe[5])
            px(img, mid_x + 1, y, fe[4])

    # 4. Broad flat base collar (2px heavy vertical plinth + flat horizontal bottom outline)
    y_base1 = y_slope_start + slope_rows
    y_base2 = y_base1 + 1
    y_bot = y_base1 + 2

    # Top ledge of broad flat base
    px(img, base_xl, y_base1, fe[0])
    px(img, base_xr, y_base1, fe[0])
    for x in range(base_xl + 1, base_xr):
        if x <= base_xl + 3:
            px(img, x, y_base1, fe[6])
        elif x == base_xl + 4:
            px(img, x, y_base1, fe[7])
        elif x < base_xr - 3:
            px(img, x, y_base1, fe[5])
        elif x == base_xr - 3:
            px(img, x, y_base1, fe[3])
        else:
            px(img, x, y_base1, fe[2])

    # Vertical heavy base flange
    px(img, base_xl, y_base2, fe[0])
    px(img, base_xr, y_base2, fe[0])
    mid_base = (base_xl + base_xr) // 2
    for x in range(base_xl + 1, base_xr):
        if x <= base_xl + 3:
            px(img, x, y_base2, fe[5])
        elif x <= mid_base:
            px(img, x, y_base2, fe[4])
        elif x < base_xr - 3:
            px(img, x, y_base2, fe[3])
        else:
            px(img, x, y_base2, fe[1])

    # Broad dead-flat horizontal bottom outline
    hline(img, base_xl + 1, base_xr - 1, y_bot, fe[0])


def draw_counterweight_pyramid() -> Image.Image:
    """32x32: Three squat iron scale weights in a close group, broad flat bases and raised rectangular cut-through grips."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sh = PAL["ink"][0]

    # Ground contact shadows under all three broad flat bases
    hline(img, 3, 17, 20, sh)
    px(img, 2, 19, sh)
    hline(img, 16, 29, 23, sh)
    px(img, 30, 22, sh)
    hline(img, 8, 21, 30, sh)
    px(img, 7, 29, sh)
    px(img, 22, 29, sh)
    fill_rect(img, 13, 19, 18, 22, sh)

    # Weight 1: Back-Left (largest squat weight, 17px broad base, 3px wide cut-through hole)
    _draw_single_iron_weight(
        img,
        base_xl=2, base_xr=18,
        top_xl=4, top_xr=16,
        grip_xl=6, grip_xr=14,
        y_grip=2,
        top_rows=4,
        slope_rows=6,
    )

    # Weight 2: Mid-Right (medium squat weight, 16px broad base, 2px wide cut-through hole)
    _draw_single_iron_weight(
        img,
        base_xl=15, base_xr=30,
        top_xl=17, top_xr=28,
        grip_xl=19, grip_xr=26,
        y_grip=6,
        top_rows=4,
        slope_rows=5,
    )

    # Cast shadow from Weight 3 onto flanking bases
    vline(img, 23, 21, 22, PAL["kuro"][1])

    # Weight 3: Front-Center (squat foreground weight, 16px broad base, 2px wide cut-through hole)
    _draw_single_iron_weight(
        img,
        base_xl=7, base_xr=22,
        top_xl=9, top_xr=20,
        grip_xl=11, grip_xr=18,
        y_grip=14,
        top_rows=4,
        slope_rows=4,
    )

    return img


def draw_knights_helmet_cache() -> Image.Image:
    """32x32: Domed bronze helmet filling a battered wicker basket, broad red crest sweeping backward, plain flared neck guard overlapping front rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wk = PAL["wood"]    # 0..6 weathered wicker basket
    bz = PAL["cha"]     # 0..7 metallic bronze helmet
    rd = PAL["red"]     # 0..5 crimson crest
    sh = PAL["ink"][0]  # opaque contact shadow

    # 1. Soft ground contact shadow under basket
    hline(img, 9, 22, 30, sh)
    hline(img, 6, 25, 29, sh)
    hline(img, 5, 26, 28, sh)

    # 2. Battered Wicker Basket (back rim + interior cavity + woven front body)
    # Basket outer bounds per row y=12..29
    basket_spans: dict[int, tuple[int, int]] = {
        12: (9, 22),
        13: (6, 25),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (8, 23),
        29: (10, 21),
    }

    for y, (xl, xr) in basket_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl or x == xr or y == 12 or y == 29
                or (y - 1 in basket_spans and (x < basket_spans[y - 1][0] or x > basket_spans[y - 1][1]))
                or (y + 1 in basket_spans and (x < basket_spans[y + 1][0] or x > basket_spans[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, wk[0])
            else:
                # Woven wicker texture lit from top-left
                weave = ((x // 2) + y) % 2 == 0
                rib = (x % 3 == 0)
                if x <= 9:
                    c = wk[5] if weave else (wk[6] if rib else wk[3])
                elif x <= 17:
                    c = wk[4] if weave else (wk[5] if rib else wk[2])
                elif x <= 23:
                    c = wk[3] if weave else wk[2]
                else:
                    c = wk[2] if weave else wk[1]
                if y >= 27:
                    c = wk[2] if x <= 15 else wk[1]
                px(img, x, y, c)

    # Dark hollow interior of wicker basket opening (y=13..18)
    for y in range(13, 19):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 15.6) / 2.8
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, wk[0] if y <= 15 else wk[1])

    # Thick braided front wicker rim curving across y=17..20
    front_rim_y: dict[int, int] = {}
    for x in range(4, 28):
        t = (x - 15.5) / 12.2
        y_rim = int(round(15.6 + 3.8 * math.sqrt(max(0.0, 1.0 - t * t))))
        front_rim_y[x] = y_rim
        twist = (x + y_rim) % 2 == 0
        if x <= 10:
            c_top = wk[6] if twist else wk[5]
            c_mid = wk[5] if twist else wk[4]
        elif x <= 19:
            c_top = wk[5] if twist else wk[4]
            c_mid = wk[4] if twist else wk[3]
        else:
            c_top = wk[4] if twist else wk[3]
            c_mid = wk[3] if twist else wk[2]
        px(img, x, y_rim - 1, c_top)
        px(img, x, y_rim, c_mid)
        px(img, x, y_rim + 1, wk[0])  # crisp under-rim shadow crease

    # Battered wicker details: chipped front-left rim, frayed protruding twigs, broken weave gap
    # Chipped front-left rim notch + sticking-out splinter
    px(img, 6, 17, wk[0])
    px(img, 7, 17, wk[1])
    px(img, 6, 18, wk[2])
    px(img, 5, 16, wk[0])
    px(img, 5, 17, wk[5])
    # Protruding frayed wicker twigs on left & right sides
    px(img, 2, 18, wk[0])
    px(img, 3, 18, wk[4])
    px(img, 3, 23, wk[0])
    px(img, 4, 23, wk[4])
    px(img, 29, 20, wk[0])
    px(img, 28, 20, wk[2])
    px(img, 27, 25, wk[0])
    # Battered hole / snapped slat on front-right basket wall
    fill_rect(img, 20, 25, 22, 26, wk[0])
    px(img, 20, 25, wk[1])
    px(img, 19, 25, wk[5])  # loose broken wicker end

    # 3. Domed Bronze Helmet + Plain Flared Neck Guard overlapping front rim
    helm_mask: set[tuple[int, int]] = set()
    guard_bot_y: dict[int, int] = {
        9: 20,
        10: 21,
        11: 21,
        12: 22,
        13: 22,
        14: 22,
        15: 22,
        16: 22,
        17: 22,
        18: 22,
        19: 22,
        20: 22,
        21: 21,
        22: 21,
        23: 20,
        24: 20,
        25: 19,
    }

    # Main hemispherical bronze dome filling basket opening (x=6..24, y=6..18)
    for y in range(6, 19):
        for x in range(6, 25):
            dx = (x - 15.2) / 9.2
            dy = (y - 15.4) / 9.2
            if dx * dx + dy * dy <= 1.0:
                # Tuck front-left cheek (x=6..8) neatly behind front-left basket rim
                if x <= 8 and y >= front_rim_y.get(x, 18) - 1:
                    continue
                helm_mask.add((x, y))

    # Plain flared neck guard sweeping out and overlapping the front rim (x=9..25)
    for x, yb in guard_bot_y.items():
        y_start = 16 if 10 <= x <= 23 else 17
        for y in range(y_start, yb + 1):
            helm_mask.add((x, y))

    # Cast shadow from overhanging flared neck guard onto front wicker weave
    for x, yb in guard_bot_y.items():
        if (x, yb + 1) not in helm_mask and yb + 1 <= 27:
            px(img, x, yb + 1, wk[0])
        if x >= 15 and (x + 1, yb + 1) not in helm_mask and x + 1 <= 26 and yb + 1 <= 26:
            px(img, x + 1, yb + 1, wk[0])

    # Render helmet & plain flared neck guard with 3D metallic bronze shading
    for (x, y) in sorted(helm_mask):
        is_outline = any(
            (x + ox, y + oy) not in helm_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, bz[0])
            continue

        # Subtle neck-guard flare crease around y=16..17
        crease_y = 17 if 12 <= x <= 20 else 16
        if x >= 9 and y == crease_y:
            px(img, x, y, bz[3] if x <= 17 else bz[2])
            continue

        # Plain flared neck guard (below crease_y): catches overhead top-left light along its flare
        if x >= 9 and y > crease_y:
            if x <= 14:
                c = bz[7] if (11 <= x <= 13 and y == crease_y + 2) else bz[6]
            elif x <= 18:
                c = bz[6] if y <= crease_y + 2 else bz[5]
            elif x <= 21:
                c = bz[5] if y == crease_y + 1 else bz[4]
            else:
                c = bz[3] if x <= 23 else bz[2]
            px(img, x, y, c)
            continue

        # Subtle front-left brow & dark visor slit tucked near left rim
        if x in (7, 8) and y in (14, 15):
            px(img, x, y, bz[1] if x == 8 else bz[0])
            continue
        if x in (7, 8, 9) and y == 13:
            px(img, x, y, bz[6])
            continue

        # Spherical metallic shading on bronze dome (light from top-left 11.2, 9.2)
        dist = math.hypot((x - 11.2) / 1.05, (y - 9.2) / 0.95)
        if dist < 2.2:
            c = bz[7]
        elif dist < 4.6:
            c = bz[6]
        elif dist < 7.2:
            c = bz[5]
        elif dist < 9.6:
            c = bz[4]
        elif dist < 11.6:
            c = bz[3]
        else:
            c = bz[2]
        px(img, x, y, c)

    # Narrow bronze crest comb/holder mounted along top of dome
    comb_cols = {
        11: 7, 12: 6, 13: 6, 14: 6, 15: 6, 16: 6, 17: 6, 18: 6, 19: 7, 20: 7, 21: 8
    }
    for x, yc in comb_cols.items():
        px(img, x, yc, bz[6] if x <= 15 else bz[4])
        px(img, x, yc + 1, bz[3] if x <= 16 else bz[2])
    px(img, 10, 7, bz[0])
    px(img, 22, 8, bz[0])

    # 4. Broad Red Crest sweeping backward across top toward upper/back-right
    crest_spans: dict[int, list[tuple[int, int]]] = {
        9: [(4, 6)],
        10: [(3, 6)],
        11: [(2, 6)],
        12: [(1, 5)],
        13: [(1, 5)],
        14: [(1, 5)],
        15: [(1, 5)],
        16: [(1, 5)],
        17: [(1, 5)],
        18: [(1, 5)],
        19: [(1, 6)],
        20: [(1, 6)],
        21: [(2, 7)],
        22: [(2, 8)],
        23: [(2, 9)],
        24: [(3, 10)],
        25: [(3, 11)],
        26: [(4, 12)],
        27: [(5, 8), (10, 13)],  # split horsehair tail locks
        28: [(6, 8), (11, 14)],
        29: [(12, 13)],
    }

    crest_mask: set[tuple[int, int]] = set()
    for x, segs in crest_spans.items():
        for y1, y2 in segs:
            for y in range(y1, y2 + 1):
                crest_mask.add((x, y))

    for (x, y) in sorted(crest_mask):
        # Touching dome comb at bottom gets dark crimson outline separation too
        is_outline = any(
            (x + ox, y + oy) not in crest_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, rd[0])
            continue

        # Distance from top outline of crest at column x
        y_top_col = min(yy for (xx, yy) in crest_mask if xx == x)
        dy = y - y_top_col
        strand = (x + 2 * y) % 4

        if dy == 1:
            c = rd[5] if 11 <= x <= 16 else rd[4]
        elif dy == 2:
            c = rd[4] if (x <= 19 and strand != 0) else rd[3]
        elif dy <= 4:
            if x >= 23:
                c = rd[3] if strand in (1, 2) else rd[2]
            else:
                c = rd[3] if strand != 3 else rd[2]
        else:
            c = rd[2] if strand == 1 else rd[1]
        px(img, x, y, c)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dungeon-puzzle-jigsaw", (32, 16), draw_dungeon_puzzle_jigsaw()),
        ("fa-counterweight-pyramid", (32, 32), draw_counterweight_pyramid()),
        ("fa-knights-helmet-cache", (32, 32), draw_knights_helmet_cache()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()