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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_beeswax_cake(img: Image.Image, cx: int, y_top: int) -> None:
    """Draw one round flat beeswax cake with pale honey top, pressed honeycomb stamp, and darker rim."""
    yel = RAMPS["yellow"]
    crm = RAMPS["cream"]
    org = RAMPS["orange"]

    # Smooth 21x8 round disc top ellipse in 3/4 view
    hw_rows = [4, 7, 9, 10, 10, 9, 7, 4]

    # Precompute column vertical span on the top ellipse
    col_span: dict[int, tuple[int, int]] = {}
    for dx in range(-10, 11):
        rs = [r for r, hw in enumerate(hw_rows) if abs(dx) <= hw]
        col_span[dx] = (min(rs), max(rs))

    # 1. Extrude 2px darker cylindrical rim below the round top face
    for dx in range(-10, 11):
        r_min, r_max = col_span[dx]
        x = cx + dx
        if abs(dx) == 10:
            for r in range(r_min, r_max + 3):
                put(img, x, y_top + r, yel[0])
            continue

        # Rim upper pixel (y_top + r_max + 1): darker amber-honey vertical edge
        y_rim1 = y_top + r_max + 1
        if dx <= -5:
            rim_col = yel[3]
        elif dx <= -1:
            rim_col = yel[2]
        elif dx <= 3:
            rim_col = org[2]
        else:
            rim_col = yel[1]
        put(img, x, y_rim1, rim_col)

        # Rim lower pixel / bottom outline crease (y_top + r_max + 2)
        y_rim2 = y_top + r_max + 2
        if dx <= -6:
            put(img, x, y_rim2, yel[1])
        else:
            put(img, x, y_rim2, yel[0])

    # 2. Fill the round pale honey top plane + crisp outer top outline
    for r, hw in enumerate(hw_rows):
        y = y_top + r
        for dx in range(-hw, hw + 1):
            x = cx + dx
            r_min, r_max = col_span[dx]

            # Back/side silhouette outline
            if abs(dx) == 10 or r == r_min:
                put(img, x, y, yel[0])
                continue

            # Front top lip of the wax disc (r == r_max)
            if r == r_max:
                if dx <= -4:
                    put(img, x, y, yel[5])
                elif dx <= 2:
                    put(img, x, y, yel[4])
                elif dx <= 6:
                    put(img, x, y, crm[4])
                else:
                    put(img, x, y, yel[3])
                continue

            # Interior pale honey wax surface (lit from top-left)
            if dx + (r - 3) <= -4:
                base = yel[5]
            elif dx <= 2 and r <= 4:
                base = yel[4]
            elif dx <= 5:
                base = crm[4]
            else:
                base = yel[3] if r >= 5 else crm[4]
            put(img, x, y, base)

            # Soft creamy top-left rim glint
            if r == 1 and -5 <= dx <= -1:
                put(img, x, y, crm[5])
            elif r == 2 and dx in (-7, -6):
                put(img, x, y, crm[5])

    # 3. Pressed honeycomb stamp recessed into the flat center (rows r = 2..6)
    # Row r=2 and r=6: 4 staggered hex cells across dx = -5..+5
    row26_pits = [(-5, -4), (-2, -1), (1, 2), (4, 5)]
    # Row r=4: 5 staggered hex cells across dx = -7..+6
    row4_pits = [(-7, -6), (-4, -3), (-1, 0), (2, 3), (5, 6)]

    # Subtle stamp boundary ring & ridge walls on rows 3 and 5
    for r_wall in (3, 5):
        y = y_top + r_wall
        for dx in range(-7, 8):
            if abs(dx) < hw_rows[r_wall]:
                if dx in (-7, 7):
                    put(img, cx + dx, y, yel[3])
                elif (dx + r_wall) % 3 == 0:
                    put(img, cx + dx, y, yel[3])
                elif dx <= 0:
                    put(img, cx + dx, y, yel[5])
                else:
                    put(img, cx + dx, y, yel[4])

    for r_pit in (2, 6):
        y = y_top + r_pit
        # Outer recessed frame ends
        for dx_edge in (-6, 6):
            if abs(dx_edge) < hw_rows[r_pit]:
                put(img, cx + dx_edge, y, yel[3])
        # Cell walls between pits
        for dx_wall in (-3, 0, 3):
            put(img, cx + dx_wall, y, yel[5] if dx_wall <= 0 else yel[4])
        # Pressed hexagonal cell hollows (left side shaded deeper under top-left light)
        for d0, d1 in row26_pits:
            put(img, cx + d0, y, yel[1])
            put(img, cx + d1, y, yel[2])

    y4 = y_top + 4
    for dx_wall in (-5, -2, 1, 4):
        put(img, cx + dx_wall, y4, yel[5] if dx_wall <= 1 else yel[4])
    for d0, d1 in row4_pits:
        put(img, cx + d0, y4, yel[1])
        put(img, cx + d1, y4, yel[2])


def make_wax_cake_stack() -> Image.Image:
    """Sprite 'fa-wax-cake-stack': 32x16 px stack of 4 round flat honeycomb-stamped beeswax cakes."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = RAMPS["soil"]
    ink = RAMPS["ink"]

    # Ground contact shadow beneath the bottom cake and right offset overhang
    for x in range(4, 26):
        put(img, x, 15, ink[0] if 8 <= x <= 20 else soil[0])
    for x in range(3, 6):
        put(img, x, 14, soil[0])
    for x in range(21, 28):
        put(img, x, 14, soil[0] if x <= 25 else soil[1])
    for x in range(24, 27):
        put(img, x, 13, soil[1])

    # 4 round flat beeswax cakes stacked bottom-to-top with slight natural offsets
    cakes = [
        (12, 6),  # Cake 1 (bottom, left)
        (18, 4),  # Cake 2 (offset right)
        (13, 2),  # Cake 3 (offset left)
        (17, 0),  # Cake 4 (top, offset slightly right; full honeycomb top visible)
    ]
    for cx, y_top in cakes:
        draw_beeswax_cake(img, cx, y_top)

    return img


def ellipse_points(x0: int, y0: int, x1: int, y1: int) -> set[tuple[int, int]]:
    """Rasterize a smooth axis-aligned ellipse inside inclusive bounding box [x0..x1] x [y0..y1]."""
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0 + 1) / 2.0
    ry = (y1 - y0 + 1) / 2.0
    pts: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def boundary_4(pts: set[tuple[int, int]]) -> set[tuple[int, int]]:
    """Return 1px-thin 4-connected boundary of a discrete region."""
    out: set[tuple[int, int]] = set()
    for x, y in pts:
        if (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        ):
            out.add((x, y))
    return out


def draw_wooden_sieve(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    wall_h: int,
    seam_x: int,
) -> set[tuple[int, int]]:
    """Draw a hollow round beechwood sieve with a thin 1px rim and recessed fine wire mesh.

    Returns the set of exposed mesh pixels for cast-shadow layering from upper sieves.
    """
    cedar = RAMPS["cedar"]
    steel = RAMPS["steel"]

    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0 + 1) / 2.0

    e0 = ellipse_points(x0, y0, x1, y1)
    r_out = boundary_4(e0)
    e1 = e0 - r_out
    r_rim = boundary_4(e1)
    e2 = e1 - r_rim  # Open hollow interior

    # Column bounds of outer top ellipse
    col_ymax: dict[int, int] = {}
    col_ymin: dict[int, int] = {}
    for x, y in e0:
        if x not in col_ymax or y > col_ymax[x]:
            col_ymax[x] = y
        if x not in col_ymin or y < col_ymin[x]:
            col_ymin[x] = y

    min_x = min(col_ymax)
    max_x = max(col_ymax)

    # 1. Straight thin vertical wooden hoop wall (no bulbous bun curvature)
    wall_pixels: set[tuple[int, int]] = set()
    for x, ymax in col_ymax.items():
        u = (x - cx) / rx
        for s in range(1, wall_h + 1):
            yw = ymax + s
            wall_pixels.add((x, yw))
            if x in (min_x, max_x) or s == wall_h:
                put(img, x, yw, cedar[0])
                continue

            # Cylindrical top-left lit beechwood shading
            if u < -0.68:
                col = cedar[3]
            elif u < -0.20:
                col = cedar[6] if (s == 1 and -0.50 <= u <= -0.30) else cedar[5]
            elif u < 0.28:
                col = cedar[4]
            elif u < 0.68:
                col = cedar[3]
            else:
                col = cedar[2] if s == 1 else cedar[1]

            # Traditional bentwood lap-joint vertical seam
            if x == seam_x:
                col = cedar[2] if u < 0.3 else cedar[1]
            elif x == seam_x + 1 and u < 0.4:
                col = cedar[5]

            put(img, x, yw, col)

    # 2. Outer 1px hoop edge: dark silhouette outline on back/sides, soft wood bevel on front
    for x, y in r_out:
        u = (x - cx) / rx
        if x not in (min_x, max_x) and (x, y + 1) in wall_pixels:
            if u < -0.2:
                put(img, x, y, cedar[4])
            elif u < 0.35:
                put(img, x, y, cedar[3])
            else:
                put(img, x, y, cedar[2])
        else:
            put(img, x, y, cedar[0])

    # 3. Thin 1px pale beechwood top rim lip all 360 degrees around
    for x, y in r_rim:
        u = (x - cx) / rx
        v = (y - cy) / ((y1 - y0 + 1) / 2.0)
        if u + v < -0.45:
            put(img, x, y, cedar[6])
        elif u < 0.25:
            put(img, x, y, cedar[5])
        elif u < 0.70:
            put(img, x, y, cedar[4])
        else:
            put(img, x, y, cedar[3])

    # 4. Hollow interior: 1px inner back wooden hoop wall + taut fine woven steel mesh
    mesh_pixels: set[tuple[int, int]] = set()
    inner_wall: set[tuple[int, int]] = set()
    for x, y in e2:
        if (x, y - 1) not in e2:
            inner_wall.add((x, y))
            u = (x - cx) / rx
            # Inside of hoop: top-left inner wall faces away from top-left light
            if u < -0.05:
                put(img, x, y, cedar[1])
            elif u < 0.55:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[3])

    for x, y in e2:
        if (x, y) in inner_wall:
            continue
        mesh_pixels.add((x, y))
        chk = (x + y) % 2
        # Cast shadow from the thin rim onto the top-left edge of the recessed mesh
        in_rim_shadow = (
            (x, y - 1) in inner_wall
            or (x - 1, y) not in e2
            or ((x - 1, y - 1) in inner_wall and x < cx)
        )
        if in_rim_shadow:
            col = steel[1] if chk == 0 else steel[2]
        elif (x - cx) + (y - cy) > 2.5:
            # Slightly brighter woven wire mesh catchlight toward open bottom-right
            col = steel[3] if chk == 0 else steel[4]
        else:
            col = steel[2] if chk == 0 else steel[3]
        put(img, x, y, col)

    return mesh_pixels


def cast_sieve_shadow_on_mesh(
    img: Image.Image,
    lower_mesh: set[tuple[int, int]],
    upper_x0: int,
    upper_y0: int,
    upper_x1: int,
    upper_y1: int,
    upper_wall_h: int,
) -> None:
    """Darken lower sieve's wire mesh directly beneath/right of an upper sieve while keeping mesh weave."""
    steel = RAMPS["steel"]
    upper_e0 = ellipse_points(upper_x0, upper_y0, upper_x1, upper_y1)
    footprint: set[tuple[int, int]] = set(upper_e0)
    for x, y in upper_e0:
        for s in range(1, upper_wall_h + 1):
            footprint.add((x, y + s))

    for x, y in lower_mesh:
        if (x - 1, y - 1) in footprint or (x, y - 1) in footprint or (x - 2, y - 1) in footprint:
            chk = (x + y) % 2
            put(img, x, y, steel[0] if chk == 0 else steel[1])


def draw_powder_heap(
    img: Image.Image,
    cx: int,
    cy: int,
    top_mesh: set[tuple[int, int]],
) -> None:
    """Draw a small conical heap of fine white powder resting on the top sieve's mesh."""
    wht = RAMPS["white"]
    steel = RAMPS["steel"]

    # Cast 1px dark shadow onto the mesh to the bottom-right of the powder mound
    shadow_pts = [
        (cx - 1, cy + 2),
        (cx, cy + 2),
        (cx + 1, cy + 2),
        (cx + 2, cy + 2),
        (cx + 3, cy + 1),
        (cx + 3, cy),
    ]
    for sx, sy in shadow_pts:
        if (sx, sy) in top_mesh:
            chk = (sx + sy) % 2
            put(img, sx, sy, steel[0] if chk == 0 else steel[1])

    # Small rounded-cone powder mound (7x5 px) outlined with white[0] (#6e6a84)
    # Coordinates relative to (cx, cy) = (16, 6)
    rel_pixels: list[tuple[int, int, tuple[int, int, int, int]]] = [
        # Peak row (dy = -2)
        (-1, -2, wht[0]),
        (0, -2, wht[1]),
        (1, -2, wht[0]),
        # Upper cone slope (dy = -1)
        (-2, -1, wht[0]),
        (-1, -1, wht[6]),
        (0, -1, wht[6]),
        (1, -1, wht[4]),
        (2, -1, wht[0]),
        # Mid mound body (dy = 0)
        (-3, 0, wht[0]),
        (-2, 0, wht[6]),
        (-1, 0, wht[5]),
        (0, 0, wht[5]),
        (1, 0, wht[3]),
        (2, 0, wht[2]),
        (3, 0, wht[0]),
        # Wide powder base (dy = +1)
        (-3, 1, wht[0]),
        (-2, 1, wht[4]),
        (-1, 1, wht[4]),
        (0, 1, wht[3]),
        (1, 1, wht[2]),
        (2, 1, wht[1]),
        (3, 1, wht[0]),
        # Bottom soft powder edge resting on mesh (dy = +2)
        (-2, 2, wht[0]),
        (-1, 2, wht[0]),
        (0, 2, wht[0]),
        (1, 2, wht[0]),
        (2, 2, wht[0]),
    ]
    for dx, dy, col in rel_pixels:
        put(img, cx + dx, cy + dy, col)

    # A few tiny sifted powder grains dusted immediately around the heap on the top mesh
    dust_specks = [
        (cx - 4, cy + 1, wht[2]),
        (cx + 4, cy + 1, wht[1]),
        (cx - 2, cy - 2, wht[2]),
    ]
    for gx, gy, col in dust_specks:
        if (gx, gy) in top_mesh:
            put(img, gx, gy, col)


def make_powder_sieve_stack() -> Image.Image:
    """Sprite 'fa-powder-sieve-stack': 32x32 px graduated stack of 3 wooden sieves with fine mesh."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]

    # Ground contact shadow beneath the bottom largest sieve (shifted slightly bottom-right)
    bottom_e0 = ellipse_points(3, 10, 30, 27)
    col_ymax: dict[int, int] = {}
    for x, y in bottom_e0:
        if x not in col_ymax or y > col_ymax[x]:
            col_ymax[x] = y
    for x, ymax in col_ymax.items():
        y_bot = ymax + 3
        if 6 <= x <= 28:
            put(img, x + 1, min(31, y_bot + 1), ink[0] if 11 <= x <= 23 else pav[0])
        if 10 <= x <= 24 and y_bot + 1 <= 31:
            put(img, x, y_bot + 1, ink[0] if 13 <= x <= 21 else pav[0])

    # 1. Bottom sieve: largest (28x18 top opening, 3px thin vertical beechwood rim)
    mesh1 = draw_wooden_sieve(img, 3, 10, 30, 27, wall_h=3, seam_x=21)

    # 2. Middle sieve: medium (22x14 top opening, offset left-back so bottom rim & fine mesh show)
    cast_sieve_shadow_on_mesh(img, mesh1, 2, 6, 23, 19, upper_wall_h=3)
    mesh2 = draw_wooden_sieve(img, 2, 6, 23, 19, wall_h=3, seam_x=9)

    # 3. Top sieve: smallest (17x11 top opening, offset right-back so middle rim & fine mesh show)
    cast_sieve_shadow_on_mesh(img, mesh2, 8, 1, 24, 11, upper_wall_h=2)
    mesh3 = draw_wooden_sieve(img, 8, 1, 24, 11, wall_h=2, seam_x=18)

    # 4. Small heap of white powder centered on the top sieve's mesh
    draw_powder_heap(img, 16, 6, mesh3)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wax-cake-stack", (32, 16), make_wax_cake_stack()),
        ("fa-powder-sieve-stack", (32, 32), make_powder_sieve_stack()),
    ]

    for sprite_id, size, image in sprites:
        validate_image(image, size, sprite_id)
        image.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()