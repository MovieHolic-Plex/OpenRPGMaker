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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_birch_bark_quiver_case() -> Image.Image:
    """32x48: Open fitted waisted birch-bark instrument case leaning against a wall,
    halves spreading like a book to expose a deep plum lining."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kinari = PAL["kinari"]
    white = PAL["white"]
    stone = PAL["stone"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]

    # 1. Opaque ground contact shadow following the V-spread book footprint (shifted bottom-right)
    draw.polygon([(3, 43), (15, 40), (17, 40), (29, 43), (27, 46), (16, 43), (6, 46)], fill=pavement[0])
    draw.polygon([(4, 43), (15, 40), (17, 40), (28, 43), (25, 45), (16, 42), (7, 45)], fill=ink[0])

    # Waisted profile along local half-height v in [0..38], u in [0..13] away from central spine
    def span_u(v: int) -> tuple[int, int]:
        if v == 0:
            return (4, 8)
        if v == 1:
            return (2, 10)
        if v == 2:
            return (1, 11)
        if 3 <= v <= 12:
            return (0, 12)  # Upper bout
        if v == 13:
            return (0, 11)
        if v == 14:
            return (0, 10)
        if 15 <= v <= 19:
            return (0, 9)   # Distinct waist pinch
        if v == 20:
            return (0, 10)  # Lower bout top shoulder flare
        if v == 21:
            return (0, 11)
        if v == 22:
            return (0, 12)
        if 23 <= v <= 33:
            return (0, 13)  # Broad lower bout
        if 34 <= v <= 35:
            return (0, 12)
        if v == 36:
            return (1, 11)
        if v == 37:
            return (2, 10)
        if v == 38:
            return (4, 8)
        return (1, 0)

    # Map (side, u, v) -> screen (x, y); u grows outward from spine and drops forward in 3/4 view
    # Wait: fill dense grid by mapping every screen (x, y) on each half back to local v
    left_cells: dict[tuple[int, int], tuple[int, int, int]] = {}
    right_cells: dict[tuple[int, int], tuple[int, int, int]] = {}

    for u in range(0, 14):
        drop = (u + 1) // 4  # 0..3 px forward perspective drop away from wall spine
        for v in range(0, 39):
            u0, u1 = span_u(v)
            if u0 <= u <= u1:
                sy = 2 + v + drop
                left_cells[(15 - u, sy)] = (u, v, u1)
                right_cells[(16 + u, sy)] = (u, v, u1)

    all_case = set(left_cells.keys()) | set(right_cells.keys())

    # Helper to classify material region inside each half
    # Top plane hood (v <= 9) occupies ~26% of case height, curving over the leaning open top;
    # plus thick outer birch-bark walls (u >= u1 - 3) and bottom shell (v >= 35)
    def render_half(cells: dict[tuple[int, int], tuple[int, int, int]], is_left: bool) -> None:
        half_set = set(cells.keys())
        for (x, y), (u, v, u1) in cells.items():
            if u == 0:
                continue  # Central spine rendered separately

            is_edge = any((x + dx, y + dy) not in all_case for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                # Outline birch bark with darkest shade of its own stone/kinari ramp
                if is_left and (v < 14 or (x - 1, y) not in half_set and v < 28):
                    px(img, x, y, kinari[0])
                else:
                    px(img, x, y, stone[1] if (is_left and v < 36) else stone[0])
                continue

            # Determine birch-bark exterior top dome / side shell vs cedar lip vs deep plum interior
            bark_wall = 3 if v < 23 else 4
            in_top_dome = v <= 9
            in_shoulder_top = (20 <= v <= 22) and (u >= u1 - 3)
            in_outer_bark = (u >= u1 - bark_wall + 1) or (v >= 36)
            in_cedar_lip = (
                (v == 10 and 1 <= u <= u1 - bark_wall + 1)
                or (v == 35 and 1 <= u <= u1 - bark_wall + 1)
                or (10 <= v <= 35 and u == u1 - bark_wall)
            )

            if in_top_dome or in_shoulder_top or in_outer_bark:
                # 3/4 top-down top-left lit papery white-cream birch bark
                if is_left:
                    if v <= 4 and u >= 4:
                        col = white[6]
                    elif v <= 7 or u >= u1 - 1:
                        col = white[5] if v < 26 else kinari[5]
                    elif v <= 9 or in_shoulder_top:
                        col = kinari[5]
                    else:
                        col = kinari[4] if v < 33 else kinari[3]
                else:
                    if v <= 4 and u <= 6:
                        col = white[5]
                    elif v <= 7 and u <= 8:
                        col = kinari[5]
                    elif v <= 9 or in_shoulder_top:
                        col = kinari[4] if u <= 8 else kinari[3]
                    else:
                        col = kinari[3] if (u == u1 - bark_wall + 1 and v < 30) else (kinari[2] if v < 33 else stone[3])
                px(img, x, y, col)

            elif in_cedar_lip:
                # Warm golden-tan inner birch bark rim framing the open case halves
                if is_left:
                    col = cedar[5] if (v == 10 or v < 24) else cedar[4]
                else:
                    col = cedar[4] if v == 10 else (cedar[3] if u < 6 else cedar[2])
                px(img, x, y, col)

            else:
                # Deep plum velvet lining (v in 11..34, u in 1..u1-bark_wall-1)
                u_max_plum = u1 - bark_wall - 1
                if is_left:
                    # Fitted instrument cavity molded into the left half's plum lining
                    in_head_cavity = (12 <= v <= 15) and (3 <= u <= 5)
                    in_neck_cavity = (16 <= v <= 23) and (u == 4)
                    in_body_cavity = (24 <= v <= 32) and (2 <= u <= 6) and not (v in (24, 32) and u in (2, 6))
                    in_neck_strap = (v == 19) and (3 <= u <= 5)

                    if in_neck_strap:
                        px(img, x, y, yellow[4] if u == 3 else pink[2])
                    elif in_head_cavity or in_neck_cavity or in_body_cavity:
                        # 3/4 top-down recessed cavity cliff shadow at top/left edges of cutout
                        if v in (12, 24) or (in_body_cavity and u == 6) or (in_head_cavity and u == 5):
                            px(img, x, y, ink[0] if v in (12, 24) else ink[1])
                        elif v in (13, 25):
                            px(img, x, y, pink[0])
                        else:
                            px(img, x, y, rooftile[1] if u >= 4 else pink[1])
                    else:
                        # Raised plush plum bolster surrounding the fitted recess
                        if v == 11:
                            px(img, x, y, pink[0])  # Overhang shadow under top birch hood
                        elif u == u_max_plum or v == 23:
                            px(img, x, y, pink[3] if v < 28 else pink[2])
                        elif u == 1:
                            px(img, x, y, rooftile[1])
                        else:
                            px(img, x, y, pink[2] if v < 26 else pink[1])
                else:
                    # Right half contoured plush plum lid padding + bow/quiver ribbon + pocket flap
                    if v == 11 or u == u_max_plum:
                        px(img, x, y, pink[0])  # Shadow cast by right birch overhang
                    elif v - u == 11 and 2 <= u <= 6:
                        # Diagonal cream-gold silk retention ribbon across upper bout
                        px(img, x, y, cream[5] if u <= 4 else cream[3])
                    elif v - u == 12 and 2 <= u <= 6:
                        px(img, x, y, yellow[3] if u <= 4 else cream[2])
                    elif 26 <= v <= 32 and 2 <= u <= 6:
                        # Fitted plum velvet accessory pocket lid
                        if v == 26:
                            px(img, x, y, pink[3] if u <= 4 else pink[2])
                        elif v == 28 and u == 4:
                            px(img, x, y, yellow[4])  # Brass pull stud
                        elif v == 32 or u == 6:
                            px(img, x, y, pink[0])
                        else:
                            px(img, x, y, pink[1] if u <= 3 else rooftile[1])
                    else:
                        if u == 1:
                            px(img, x, y, pink[2] if v < 26 else pink[1])
                        elif u <= 3:
                            px(img, x, y, pink[2] if (13 <= v <= 22) else pink[1])
                        else:
                            px(img, x, y, rooftile[1])

    render_half(left_cells, True)
    render_half(right_cells, False)

    # Birch-bark characteristic horizontal dark lenticel marks & subtle peeling bark curls
    lenticels = [
        # Left top birch dome
        (7, 5, 2, stone[1]), (10, 7, 3, wood[2]), (5, 9, 2, kinari[1]), (11, 10, 2, stone[1]),
        # Right top birch dome
        (19, 5, 3, stone[1]), (23, 7, 2, wood[2]), (18, 9, 2, kinari[1]), (24, 10, 3, stone[1]),
        # Left waisted outer birch shell
        (4, 15, 2, wood[2]), (7, 20, 2, stone[1]), (5, 25, 2, cedar[3]),
        (3, 29, 2, wood[2]), (4, 34, 2, stone[1]), (3, 38, 2, kinari[1]), (7, 42, 2, stone[1]),
        # Right waisted outer birch shell
        (26, 15, 2, stone[1]), (23, 20, 2, wood[2]), (25, 25, 2, cedar[2]),
        (27, 29, 2, stone[1]), (26, 33, 2, wood[2]), (27, 38, 2, stone[1]), (22, 42, 2, stone[1]),
    ]
    for lx, ly, lw, lcol in lenticels:
        for dx in range(lw):
            if (lx + dx, ly) in all_case:
                r0, g0, b0, a0 = img.getpixel((lx + dx, ly))
                if a0 == 255 and (r0, g0, b0, 255) not in (kinari[0], stone[0]):
                    px(img, lx + dx, ly, lcol)

    # Central book-hinge spine between halves (x = 15..16, y = 5..40)
    for y in range(5, 41):
        if y in (5, 40):
            px(img, 15, y, wood[0])
            px(img, 16, y, wood[0])
        elif y in (14, 15, 30, 31):
            # Brass hinge straps across the spine
            px(img, 15, y, yellow[4] if y in (14, 30) else yellow[2])
            px(img, 16, y, yellow[3] if y in (14, 30) else yellow[1])
        else:
            px(img, 15, y, cedar[2] if y < 13 else wood[2])
            px(img, 16, y, wood[1] if y < 13 else wood[0])

    # Open brass clasps on outer waist (y = 20..21) and lower bout (y = 32..33)
    # Left brass latch hooks
    px(img, 5, 20, yellow[0])
    px(img, 5, 21, yellow[5])
    px(img, 5, 22, yellow[0])
    px(img, 1, 32, yellow[0])
    px(img, 1, 33, yellow[5])
    px(img, 2, 33, yellow[3])
    px(img, 1, 34, yellow[0])
    # Right brass catch loops
    px(img, 26, 20, yellow[0])
    px(img, 26, 21, yellow[3])
    px(img, 26, 22, yellow[0])
    px(img, 30, 32, yellow[0])
    px(img, 30, 33, yellow[3])
    px(img, 29, 33, yellow[2])
    px(img, 30, 34, yellow[0])

    return img


def draw_petal_palanquin_fan() -> Image.Image:
    """32x32: Ceremonial headdress resting on a squat maple block, with five broad
    overlapping silk petals rising from a curved silver browband."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    pink = PAL["pink"]
    kinari = PAL["kinari"]
    white = PAL["white"]
    pavement = PAL["pavement"]

    # 1. Opaque soft contact shadow beneath the squat maple block
    hspan(img, 6, 27, 28, wood[0])
    hspan(img, 5, 28, 29, pavement[0])
    hspan(img, 7, 26, 29, wood[0])
    hspan(img, 8, 25, 30, pavement[0])
    for sy in range(24, 29):
        px(img, 28, sy, pavement[0])

    # 2. Squat maple wood block in strict 3/4 top-down perspective (y = 17..28, x = 4..27)
    # Top plane (y = 17..22, 6 px visible top depth) with chamfered corners
    top_spans = {17: (7, 24), 18: (6, 25), 19: (5, 26), 20: (4, 27), 21: (4, 27), 22: (4, 27)}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 17 or x in (x0, x1):
                px(img, x, y, cedar[0])
            elif y == 22:
                # Front bevel highlight separating top plane from front face
                col = cedar[6] if x <= 17 else (cedar[5] if x <= 23 else cedar[3])
                px(img, x, y, col)
            elif y == 18:
                px(img, x, y, cedar[6] if x <= 16 else cedar[5])
            else:
                # Warm golden maple top with subtle grain
                if (x + y * 3) % 7 == 0 and x < 22:
                    px(img, x, y, cedar[5] if x > 14 else cream[5])
                elif (x * 2 + y) % 9 == 0:
                    px(img, x, y, cedar[3])
                else:
                    px(img, x, y, cedar[5] if x <= 15 else cedar[4])

    # Squat front face & chamfered side faces (y = 23..28, 6 px tall)
    for y in range(23, 29):
        x0, x1 = (5, 26) if y == 28 else (4, 27)
        for x in range(x0, x1 + 1):
            # Subtle carved bracket recess under center base at y == 28
            if y == 28:
                if 11 <= x <= 20:
                    continue
                px(img, x, y, cedar[0])
                continue
            if y == 27 and 11 <= x <= 20:
                px(img, x, y, cedar[0])
                continue
            if x in (x0, x1):
                px(img, x, y, cedar[0])
            elif x <= 6:
                # Top-left lit left chamfer face
                px(img, x, y, cedar[4] if y < 27 else cedar[3])
            elif x == 7:
                px(img, x, y, cedar[5] if y < 26 else cedar[4])
            elif x >= 25:
                # Shaded right chamfer face
                px(img, x, y, cedar[1])
            elif x == 24:
                px(img, x, y, cedar[2] if y < 26 else cedar[1])
            else:
                # Main front face with carved horizontal elven molding groove
                if y == 24 and 9 <= x <= 22:
                    px(img, x, y, cedar[1])
                elif y == 25 and 9 <= x <= 19:
                    px(img, x, y, cedar[4])
                else:
                    px(img, x, y, cedar[3] if x <= 17 else cedar[2])

    # 3. Back/temple tips of the curved silver browband resting on the maple top plane
    # Contact shadow of browband arc on maple top
    for sx, sy in [(8, 19), (9, 20), (22, 20), (23, 19), (24, 19)]:
        px(img, sx, sy, cedar[2])

    # Back temple curls of silver circlet (x = 6..9 and x = 22..25, y = 15..19)
    left_arm = [
        (8, 15, steel[0]), (9, 15, steel[0]),
        (7, 16, steel[0]), (8, 16, coolwhite[5]), (9, 16, steel[4]),
        (6, 17, steel[0]), (7, 17, coolwhite[5]), (8, 17, steel[5]), (9, 17, steel[1]),
        (6, 18, steel[0]), (7, 18, steel[5]), (8, 18, steel[3]),
        (7, 19, steel[0]),
    ]
    right_arm = [
        (22, 15, steel[0]), (23, 15, steel[0]),
        (22, 16, steel[3]), (23, 16, steel[4]), (24, 16, steel[0]),
        (22, 17, steel[1]), (23, 17, steel[3]), (24, 17, steel[4]), (25, 17, steel[0]),
        (23, 18, steel[2]), (24, 18, steel[2]), (25, 18, steel[0]),
        (24, 19, steel[0]),
    ]
    for ax, ay, acol in left_arm + right_arm:
        px(img, ax, ay, acol)

    # 4. Five broad overlapping silk petals rising in a 3D canopy fan from the silver browband
    def draw_silk_petal(
        bx: float,
        by: float,
        tx: float,
        ty: float,
        base_w: float,
        max_w: float,
        light_bias: int,
        existing_petals: set[tuple[int, int]],
    ) -> None:
        dx = tx - bx
        dy = ty - by
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux  # Points toward right side of petal when going upward

        mask: dict[tuple[int, int], tuple[float, float]] = {}
        for y in range(1, 21):
            for x in range(1, 31):
                rx = (x + 0.5) - bx
                ry = (y + 0.5) - by
                proj = rx * ux + ry * uy
                lat = rx * nx + ry * ny
                t = proj / length
                if -0.02 <= t <= 1.0:
                    tc = max(0.0, min(1.0, t))
                    # Broad obovate lotus-fan petal profile
                    half_w = base_w + (max_w - base_w) * math.sin(math.pi * (tc ** 0.68))
                    if tc > 0.82:
                        # Rounded broad ceremonial tip
                        tip_cap = math.sqrt(max(0.0, 1.0 - ((tc - 0.82) / 0.18) ** 2))
                        half_w = max(half_w * 0.82, max_w * 0.62 * tip_cap)
                    if abs(lat) <= half_w:
                        s = lat / max(0.5, half_w)
                        mask[(x, y)] = (tc, s)

        # Cast 1-px overlap shadow onto previously drawn underlying petals
        for mx, my in mask:
            for ox, oy in ((mx - 1, my), (mx + 1, my), (mx - 1, my + 1), (mx + 1, my + 1)):
                if (ox, oy) not in mask and (ox, oy) in existing_petals:
                    cur = img.getpixel((ox, oy))
                    if cur != pink[0]:
                        px(img, ox, oy, pink[1])

        # Render petal outline (pink[0]) and 3/4 forward-arched silk shading
        for (x, y), (tc, s) in mask.items():
            is_border = any((x + dx4, y + dy4) not in mask for dx4, dy4 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_border:
                px(img, x, y, pink[0])
            else:
                # Central golden-ivory embroidered silk midrib
                if abs(s) < 0.17 and 0.14 < tc < 0.72:
                    px(img, x, y, cream[5] if tc > 0.44 else cream[3])
                elif tc > 0.76 and s < 0.28 and light_bias >= 0:
                    # Forward-curving top canopy lip catching top-left highlight
                    px(img, x, y, white[6])
                elif tc > 0.60 and s < 0.38:
                    px(img, x, y, pink[5] if light_bias >= 0 else kinari[5])
                else:
                    # Smooth volume across broad curved silk petal
                    shade = 4 if s < -0.15 else (3 if s < 0.35 else 2)
                    if tc < 0.26:
                        shade -= 1
                    if light_bias < 0 and s > 0.1:
                        shade -= 1
                    shade = max(1, min(5, shade))
                    px(img, x, y, pink[shade])

            existing_petals.add((x, y))

    drawn_petals: set[tuple[int, int]] = set()
    # Layer order: Outer Left (#1), Outer Right (#5), Mid Left (#2), Mid Right (#4), Center Crown (#3)
    draw_silk_petal(9.2, 17.0, 3.3, 8.6, 1.7, 3.6, 1, drawn_petals)     # Petal 1 (Outer Left)
    draw_silk_petal(22.8, 17.0, 28.7, 8.6, 1.7, 3.6, -1, drawn_petals)  # Petal 5 (Outer Right)
    draw_silk_petal(12.2, 18.0, 8.2, 4.2, 1.9, 4.1, 1, drawn_petals)    # Petal 2 (Mid Left)
    draw_silk_petal(19.8, 18.0, 23.8, 4.2, 1.9, 4.1, -1, drawn_petals)  # Petal 4 (Mid Right)
    draw_silk_petal(16.0, 18.6, 16.0, 2.4, 2.2, 4.7, 1, drawn_petals)   # Petal 3 (Center Tallest)

    # 5. Front curved U-arc of the silver browband clasping the 5 petals & resting on the maple block
    # Browband curve y_base(x) sweeps forward from y=17 at sides (x=8, 23) down to y=19 at center (x=14..17)
    for x in range(8, 24):
        dist = abs(x - 15.5)
        yb = 19 if dist < 3.0 else (18 if dist < 6.0 else 17)

        # Contact shadow on maple wood directly beneath the front silver rim
        if yb + 3 <= 21:
            px(img, x, yb + 3, cedar[2])

        # Upper outline / silver socket clasp edge
        px(img, x, yb - 1, steel[1] if x <= 17 else steel[0])
        # Gleaming upper-front silver bevel (top-left lit)
        if x <= 14:
            top_silver = coolwhite[5]
            mid_silver = steel[5]
        elif x <= 18:
            top_silver = steel[6]
            mid_silver = steel[4]
        else:
            top_silver = steel[4]
            mid_silver = steel[2]

        px(img, x, yb, top_silver)
        px(img, x, yb + 1, mid_silver)
        px(img, x, yb + 2, steel[0])

    # Delicate silver filigree prongs clasping the base of the petals + center diadem point
    for px_prong, py_prong, pcol in [
        (10, 16, steel[6]), (13, 17, coolwhite[5]),
        (15, 17, coolwhite[5]), (16, 17, steel[6]),
        (15, 18, coolwhite[5]), (16, 18, coolwhite[5]),
        (15, 21, steel[4]), (16, 21, steel[3]),
        (15, 22, steel[0]), (16, 22, steel[0]),
        (18, 17, steel[5]), (21, 16, steel[4]),
    ]:
        px(img, px_prong, py_prong, pcol)

    return img


def draw_leaflet_music_box() -> Image.Image:
    """32x32: Open lily-shaped music box standing on three curled wooden feet,
    with a toothed brass cylinder across the bowl and a large butterfly key projecting from one side."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    kinari = PAL["kinari"]
    cream = PAL["cream"]
    white = PAL["white"]
    midori = PAL["midori"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    pavement = PAL["pavement"]

    # 1. Opaque soft contact shadows under the three curled tripod feet & bowl center
    for sx0, sx1, sy, scol in [
        (3, 7, 27, wood[0]), (2, 8, 28, pavement[0]),
        (18, 22, 27, wood[0]), (18, 23, 28, pavement[0]),
        (8, 16, 27, pavement[0]),
        (10, 14, 29, wood[0]), (9, 15, 30, pavement[0]), (11, 13, 30, wood[0]),
    ]:
        hspan(img, sx0, sx1, sy, scol)

    # 2. Three distinct curled wooden feet + carved wooden base ring (cx = 12)
    # Left curled scroll foot (x = 2..7, y = 23..27)
    left_foot = [
        (5, 23, wood[0]), (6, 23, wood[5]), (7, 23, wood[3]),
        (2, 24, wood[0]), (3, 24, wood[0]), (5, 24, wood[0]), (6, 24, wood[5]), (7, 24, wood[0]),
        (1, 25, wood[0]), (2, 25, wood[6]), (3, 25, wood[5]), (4, 25, wood[1]), (5, 25, wood[5]), (6, 25, wood[3]), (7, 25, wood[0]),
        (2, 26, wood[0]), (3, 26, wood[4]), (4, 26, wood[5]), (5, 26, wood[3]), (6, 26, wood[0]),
        (3, 27, wood[0]), (4, 27, wood[0]), (5, 27, wood[0]),
    ]
    # Center-front curled scroll foot (x = 9..14, y = 24..29)
    center_foot = [
        (11, 24, wood[0]), (12, 24, wood[5]), (13, 24, wood[3]), (14, 24, wood[0]),
        (11, 25, wood[0]), (12, 25, wood[4]), (13, 25, wood[2]), (14, 25, wood[0]),
        (9, 26, wood[0]), (10, 26, wood[0]), (11, 26, wood[0]), (12, 26, wood[4]), (13, 26, wood[2]), (14, 26, wood[0]),
        (8, 27, wood[0]), (9, 27, wood[5]), (10, 27, wood[4]), (11, 27, wood[1]), (12, 27, wood[4]), (13, 27, wood[2]), (14, 27, wood[0]),
        (9, 28, wood[0]), (10, 28, wood[4]), (11, 28, wood[3]), (12, 28, wood[3]), (13, 28, wood[0]),
        (10, 29, wood[0]), (11, 29, wood[0]), (12, 29, wood[0]),
    ]
    # Right curled scroll foot (x = 17..23, y = 23..27)
    right_foot = [
        (17, 23, wood[3]), (18, 23, wood[2]), (19, 23, wood[0]),
        (17, 24, wood[0]), (18, 24, wood[3]), (19, 24, wood[0]), (21, 24, wood[0]), (22, 24, wood[0]),
        (17, 25, wood[0]), (18, 25, wood[3]), (19, 25, wood[2]), (20, 25, wood[1]), (21, 25, wood[4]), (22, 25, wood[3]), (23, 25, wood[0]),
        (18, 26, wood[0]), (19, 26, wood[2]), (20, 26, wood[3]), (21, 26, wood[2]), (22, 26, wood[0]),
        (19, 27, wood[0]), (20, 27, wood[0]), (21, 27, wood[0]),
    ]
    for fx, fy, fcol in left_foot + center_foot + right_foot:
        px(img, fx, fy, fcol)

    # Wooden base collar connecting the 3 feet under the bowl (y = 22..23, x = 6..18)
    for x in range(6, 19):
        px(img, x, 22, wood[0] if x in (6, 18) else (wood[4] if x <= 12 else wood[2]))
        px(img, x, 23, wood[0] if x in (6, 18) else (wood[3] if x <= 11 else wood[1]))

    # 3. Open hinged lily-petal lid standing open at back (y = 2..10, x = 4..20)
    lid_mask: set[tuple[int, int]] = set()
    for y in range(2, 11):
        for x in range(4, 21):
            # Three-pointed open lily blossom lid silhouette (tips at x=5,y=4; x=12,y=2; x=19,y=4)
            in_center_lobe = abs(x - 12) <= (y - 1) * 0.72 and y >= 2
            in_left_lobe = math.hypot((x - 7.2) * 0.9, (y - 6.8)) <= 3.6 or (x in (5, 6) and y == 4)
            in_right_lobe = math.hypot((x - 16.8) * 0.9, (y - 6.8)) <= 3.6 or (x in (18, 19) and y == 4)
            if y <= 10 and (in_center_lobe or in_left_lobe or in_right_lobe) and 4 <= x <= 20:
                if y >= 8 and (x <= 4 or x >= 20):
                    continue
                lid_mask.add((x, y))

    for x, y in lid_mask:
        is_edge = any((x + dx, y + dy) not in lid_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y < 10:
            px(img, x, y, kinari[0])
        else:
            # Concave creamy lily lid interior with green leaflet inlay motif
            if x == 12 and 4 <= y <= 8:
                px(img, x, y, midori[5] if y <= 6 else midori[4])
            elif (x, y) in ((8, 6), (9, 7), (15, 7), (16, 6)):
                px(img, x, y, midori[4] if x < 12 else midori[3])
            elif x <= 10 and y <= 6:
                px(img, x, y, white[6] if x <= 7 else kinari[5])
            elif x <= 14:
                px(img, x, y, cream[5] if y <= 6 else kinari[4])
            else:
                px(img, x, y, kinari[3] if y <= 6 else kinari[2])

    # 4. Lower bowl front face: carved green elven sepal leaflets cradling the lily bowl (y = 17..22)
    for y in range(17, 23):
        half_w = {17: 9, 18: 9, 19: 8, 20: 8, 21: 7, 22: 6}[y]
        x0, x1 = 12 - half_w, 12 + half_w
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or (y == 22 and x in (x0 + 1, x1 - 1)):
                px(img, x, y, midori[0])
            else:
                # Sculpted overlapping green elven leaflets around the lower bowl
                if x in (8, 16) and y >= 19:
                    px(img, x, y, midori[1])  # Leaflet seam
                elif x < 8:
                    px(img, x, y, midori[6] if y <= 19 else midori[5])
                elif x <= 15:
                    px(img, x, y, midori[5] if (x <= 12 and y <= 20) else midori[4])
                else:
                    px(img, x, y, midori[3] if y <= 19 else midori[2])

    # 5. Open 3/4 top-down lily-shaped bowl rim (6 flared pointed lily petals, y = 9..20, x = 1..23)
    rim_mask: set[tuple[int, int]] = set()
    for y in range(9, 21):
        for x in range(1, 24):
            dx = x - 12.0
            dy = y - 13.5
            ang = math.atan2(dy * 1.9, dx)
            # 6-lobed lily flower modulation around elliptical bowl top plane
            petal_flare = 1.0 + 0.16 * math.cos(6.0 * ang)
            norm_r = math.hypot(dx / 10.2, dy / 4.9)
            if norm_r <= petal_flare:
                rim_mask.add((x, y))

    # Accented pointed lily petal tips around the 3/4 rim (left, right, front-left, front-center, front-right)
    extra_petal_tips = [
        (1, 13), (2, 12), (2, 13), (2, 14),
        (23, 13), (22, 12), (22, 13), (22, 14),
        (5, 17), (6, 18), (7, 18),
        (11, 19), (12, 19), (13, 19), (12, 20),
        (17, 18), (18, 18), (19, 17),
    ]
    for tx, ty in extra_petal_tips:
        rim_mask.add((tx, ty))

    for x, y in rim_mask:
        is_edge = any((x + dx, y + dy) not in rim_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, kinari[0])
        else:
            # Subtle radial petal divisions & luminous top-left lit ivory-white lily shading
            if (x, y) in ((8, 17), (9, 18), (15, 18), (16, 17), (4, 15), (20, 15)):
                px(img, x, y, kinari[2])
            elif x <= 8 and y <= 15:
                px(img, x, y, white[6] if (x <= 5 or y <= 11) else kinari[5])
            elif y <= 11 and x <= 16:
                px(img, x, y, kinari[5])
            elif x <= 13:
                px(img, x, y, kinari[4] if y <= 17 else kinari[3])
            elif x <= 18:
                px(img, x, y, kinari[3] if y <= 16 else kinari[2])
            else:
                px(img, x, y, kinari[2] if y <= 14 else kinari[1])

    # Two small brass hinge knuckles joining open lid and back rim (y = 9..10)
    for hx in (9, 15):
        px(img, hx, 9, yellow[4])
        px(img, hx, 10, yellow[2])

    # 6. Recessed dark wooden acoustic bowl interior & toothed brass cylinder (x = 5..19, y = 11..16)
    well_spans = {11: (7, 17), 12: (5, 19), 13: (5, 19), 14: (5, 19), 15: (6, 18), 16: (8, 16)}
    for y, (wx0, wx1) in well_spans.items():
        for x in range(wx0, wx1 + 1):
            if y == 11 or x in (wx0, wx1):
                px(img, x, y, wood[1] if y == 11 else wood[0])
            elif y == 12:
                px(img, x, y, darkwood[0])
            else:
                px(img, x, y, darkwood[1] if x <= 12 else darkwood[0])

    # Silver steel acoustic comb seated along bottom of well (x = 8..16, y = 15..16)
    for x in range(8, 17):
        px(img, x, 16, steel[0] if x in (8, 16) else (steel[5] if x <= 12 else steel[3]))
        if 9 <= x <= 15:
            # Comb tines alternating right next to the toothed cylinder
            px(img, x, 15, steel[6] if x % 2 == 1 else steel[1])

    # Horizontal brass axles & toothed brass cylinder spanning across the bowl (x = 6..21, y = 12..14)
    # Left bearing & right drive shaft passing toward the butterfly key
    px(img, 6, 13, yellow[2])
    px(img, 7, 13, yellow[4])
    px(img, 7, 14, yellow[1])
    for x in range(17, 22):
        px(img, x, 13, yellow[4] if x <= 18 else yellow[3])
        px(img, x, 14, yellow[2] if x <= 18 else yellow[1])

    # Toothed brass cylinder drum (x = 8..16, y = 11..14)
    for x in range(8, 17):
        # Protruding top pin teeth gleaming against dark well
        if x in (9, 11, 14, 16):
            px(img, x, 11, yellow[5])
        # Upper lit cylinder barrel + offset bright teeth
        px(img, x, 12, yellow[5] if x in (8, 10, 13, 15) else yellow[4])
        # Mid cylinder barrel + contrasting bright/shadowed pin teeth
        if x in (9, 12, 15):
            px(img, x, 13, yellow[5])
        elif x in (10, 13, 16):
            px(img, x, 13, yellow[2])
        else:
            px(img, x, 13, yellow[3])
        # Lower shaded cylinder edge above comb
        px(img, x, 14, yellow[3] if x in (8, 11, 14) else yellow[1])

    # 7. Large brass butterfly key projecting from right side of the bowl (x = 22..30, y = 8..21)
    # Brass side bushing & horizontal winding stem (x = 22..27, y = 13..16)
    stem_pixels = [
        (22, 12, yellow[0]),
        (22, 13, yellow[4]), (23, 13, yellow[0]), (24, 13, yellow[0]),
        (22, 14, yellow[5]), (23, 14, yellow[5]), (24, 14, yellow[4]), (25, 14, yellow[5]), (26, 14, yellow[4]), (27, 14, yellow[2]), (28, 14, yellow[0]),
        (22, 15, yellow[2]), (23, 15, yellow[3]), (24, 15, yellow[2]), (25, 15, yellow[3]), (26, 15, yellow[3]), (27, 15, yellow[1]), (28, 15, yellow[0]),
        (22, 16, yellow[0]), (23, 16, yellow[0]), (24, 16, yellow[0]),
    ]
    # Upper flared butterfly wing loop with open 2x2 eyelet at x=27..28, y=10..11
    upper_wing = [
        (26, 8, yellow[0]), (27, 8, yellow[0]), (28, 8, yellow[0]), (29, 8, yellow[0]),
        (25, 9, yellow[0]), (26, 9, yellow[5]), (27, 9, yellow[5]), (28, 9, yellow[4]), (29, 9, yellow[3]), (30, 9, yellow[0]),
        (24, 10, yellow[0]), (25, 10, yellow[5]), (26, 10, yellow[1]), (29, 10, yellow[4]), (30, 10, yellow[0]),
        (24, 11, yellow[0]), (25, 11, yellow[4]), (26, 11, yellow[1]), (29, 11, yellow[3]), (30, 11, yellow[0]),
        (25, 12, yellow[0]), (26, 12, yellow[4]), (27, 12, yellow[1]), (28, 12, yellow[1]), (29, 12, yellow[3]), (30, 12, yellow[0]),
        (25, 13, yellow[4]), (26, 13, yellow[3]), (27, 13, yellow[2]), (28, 13, yellow[2]), (29, 13, yellow[0]),
    ]
    # Lower flared butterfly wing loop with open 2x2 eyelet at x=27..28, y=18..19
    lower_wing = [
        (25, 16, yellow[3]), (26, 16, yellow[3]), (27, 16, yellow[4]), (28, 16, yellow[2]), (29, 16, yellow[0]),
        (25, 17, yellow[0]), (26, 17, yellow[4]), (27, 17, yellow[1]), (28, 17, yellow[1]), (29, 17, yellow[2]), (30, 17, yellow[0]),
        (24, 18, yellow[0]), (25, 18, yellow[4]), (26, 18, yellow[1]), (29, 18, yellow[3]), (30, 18, yellow[0]),
        (24, 19, yellow[0]), (25, 19, yellow[3]), (26, 19, yellow[1]), (29, 19, yellow[2]), (30, 19, yellow[0]),
        (25, 20, yellow[0]), (26, 20, yellow[2]), (27, 20, yellow[2]), (28, 20, yellow[2]), (29, 20, yellow[1]), (30, 20, yellow[0]),
        (26, 21, yellow[0]), (27, 21, yellow[0]), (28, 21, yellow[0]), (29, 21, yellow[0]),
    ]

    for kx, ky, kcol in stem_pixels + upper_wing + lower_wing:
        px(img, kx, ky, kcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-birch-bark-quiver-case", (32, 48), draw_birch_bark_quiver_case()),
        ("fa-elven-petal-palanquin-fan", (32, 32), draw_petal_palanquin_fan()),
        ("fa-elven-leaflet-music-box", (32, 32), draw_leaflet_music_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()