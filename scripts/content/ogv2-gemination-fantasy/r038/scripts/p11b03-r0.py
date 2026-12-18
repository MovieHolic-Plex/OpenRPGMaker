import math
import os
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_violin_case() -> Image.Image:
    """32x32 closed violin-shaped pale willow case in 3/4 top-down view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]     # 0..5 dark -> pale woven willow
    cream = PAL["cream"]     # 5..6 pale willow specular highlight
    yellow = PAL["yellow"]   # 0..5 brass clasps & rivets
    wood = PAL["wood"]       # 0..6 leather/wood arched handle
    asphalt = PAL["asphalt"] # 0..1 soft opaque contact shadow

    # Top-plane (y_top, y_bot) per x column: wide lower bout -> C-waist -> upper bout -> long neck -> scroll head
    top_bounds: dict[int, tuple[int, int]] = {
        1: (8, 14),
        2: (6, 16),
        3: (5, 17),
        4: (4, 18),
        5: (4, 18),
        6: (4, 18),
        7: (4, 18),
        8: (5, 17),
        9: (6, 16),
        10: (7, 15),
        11: (8, 14),
        12: (8, 14),
        13: (7, 15),
        14: (6, 16),
        15: (5, 17),
        16: (5, 17),
        17: (5, 17),
        18: (6, 16),
        19: (7, 15),
        20: (9, 13),
        21: (9, 13),
        22: (9, 13),
        23: (9, 13),
        24: (9, 13),
        25: (9, 13),
        26: (9, 13),
        27: (8, 14),
        28: (8, 14),
        29: (8, 14),
        30: (9, 13),
    }
    wall_h = 6

    # 1. Soft opaque contact shadow under case & handle (shifted +1px down-right from top-left light)
    for x, (_, yb) in top_bounds.items():
        wb = yb + wall_h
        put_px(img, x + 1, wb + 1, asphalt[1])
        if 3 <= x <= 9 or 14 <= x <= 19 or 27 <= x <= 29:
            put_px(img, x, wb + 1, asphalt[0])
            put_px(img, x + 1, wb + 2, asphalt[1])
        else:
            put_px(img, x, wb + 1, asphalt[0])
    # Extra shadow under projecting handle arch
    draw.rectangle([10, 25, 14, 26], fill=(*asphalt[1], 255))
    draw.rectangle([11, 25, 13, 25], fill=(*asphalt[0], 255))

    # Build full willow body occupancy set for water-tight material outline check
    case_mask: set[tuple[int, int]] = set()
    for x, (yt, yb) in top_bounds.items():
        for y in range(yt, yb + wall_h + 1):
            case_mask.add((x, y))

    # 2. Top plane: woven pale willow strips + bent-willow rim + top-left dome lighting
    for x in range(1, 31):
        yt, yb = top_bounds[x]
        mid_y = 0.5 * (yt + yb)
        half_h = max(1.0, 0.5 * (yb - yt))

        for y in range(yt, yb + 1):
            # Outer top/side boundary check for top plane
            if (
                (x - 1, y) not in case_mask
                or (x + 1, y) not in case_mask
                or (x, y - 1) not in case_mask
            ):
                put_px(img, x, y, straw[0])
                continue

            # Bent-willow upper inner rim (sunlit top-left edge)
            if y == yt + 1:
                if x <= 8 or (14 <= x <= 17):
                    put_px(img, x, y, cream[5])
                elif x <= 26:
                    put_px(img, x, y, straw[5])
                else:
                    put_px(img, x, y, straw[4])
                continue

            # Front-top lid bevel rim dividing the top plane from the 3/4 front face
            if y == yb:
                prev_yb = top_bounds.get(x - 1, (yt, yb))[1]
                next_yb = top_bounds.get(x + 1, (yt, yb))[1]
                if yb > next_yb:
                    put_px(img, x, y, straw[3])
                elif yb > prev_yb or x <= 7 or (14 <= x <= 17):
                    put_px(img, x, y, straw[5])
                else:
                    put_px(img, x, y, straw[4])
                continue

            # Interior woven pale willow basketweave (2x2 alternating over-under strips)
            bx = (x // 2) % 2
            by = (y // 2) % 2
            lx = x % 2
            ly = y % 2
            if (bx + by) % 2 == 0:
                # Horizontal pale willow strip going OVER
                if ly == 0:
                    weave_step = 1
                elif lx == 0:
                    weave_step = 0
                else:
                    weave_step = -1
            else:
                # Vertical pale willow strip going OVER
                if lx == 0:
                    weave_step = 1
                elif ly == 0:
                    weave_step = 0
                else:
                    weave_step = -1

            # 3D domed lighting bias (brighter toward top-left of bouts, slightly deeper right/bottom)
            ny = (y - mid_y) / half_h
            nx = (x - 15.0) / 15.0
            light = -0.55 * ny - 0.30 * nx
            if light > 0.22:
                base_idx = 5
            elif light > -0.18:
                base_idx = 4
            else:
                base_idx = 3

            shade_idx = base_idx + weave_step
            if shade_idx >= 6:
                put_px(img, x, y, cream[5])
            else:
                shade_idx = max(2, min(5, shade_idx))
                put_px(img, x, y, straw[shade_idx])

    # 3. Front vertical face: lid overhang, dark closed-lid seam, and woven lower box
    for x in range(1, 31):
        yt, yb = top_bounds[x]
        wb = yb + wall_h
        prev_yb = top_bounds.get(x - 1, (yt, yb))[1]
        next_yb = top_bounds.get(x + 1, (yt, yb))[1]

        # Curve normal for cylindrical 3D shading along violin bouts
        if yb > prev_yb:
            curve_bias = 1   # left-facing curve catches top-left light
        elif yb > next_yb:
            curve_bias = -1  # right-facing curve turns away from light
        else:
            curve_bias = 0

        for dy in range(1, wall_h + 1):
            y = yb + dy
            if (
                dy == wall_h
                or (x - 1, y) not in case_mask
                or (x + 1, y) not in case_mask
                or (x, y + 1) not in case_mask
            ):
                put_px(img, x, y, straw[0])
                continue

            # Closed lid seam halfway down the side wall
            if dy == 3:
                put_px(img, x, y, straw[0])
                continue

            # Woven willow texture on vertical side walls (shaded darker than top plane)
            weave = 1 if ((x + dy) % 3 != 0) else 0
            if dy in (1, 2):
                idx = 2 + weave + (1 if curve_bias > 0 and dy == 1 else 0) + (-1 if curve_bias < 0 else 0)
                idx = max(1, min(4, idx))
            else:
                idx = 1 + weave + (1 if curve_bias > 0 and dy == 4 else 0) + (-1 if curve_bias < 0 else 0)
                idx = max(1, min(3, idx))
            put_px(img, x, y, straw[idx])

    # 4. Two gleaming brass clasps bridging the closed lid seam (lower bout & upper bout)
    def draw_brass_clasp(cx: int) -> None:
        seam_y = top_bounds[cx][1] + 3
        # Dark brass frame
        for bx in range(cx - 1, cx + 3):
            for by in range(seam_y - 2, seam_y + 3):
                if bx in (cx, cx + 1) and by in (seam_y - 2, seam_y + 2):
                    put_px(img, bx, by, yellow[0])
                elif bx == cx - 1 and (seam_y - 1 <= by <= seam_y + 1):
                    put_px(img, bx, by, yellow[1])
                elif bx == cx + 2 and (seam_y - 1 <= by <= seam_y + 1):
                    put_px(img, bx, by, yellow[0])
        # Bright polished brass latch plate
        put_px(img, cx, seam_y - 1, yellow[5])
        put_px(img, cx + 1, seam_y - 1, yellow[4])
        put_px(img, cx, seam_y, yellow[4])
        put_px(img, cx + 1, seam_y, yellow[2])
        put_px(img, cx, seam_y + 1, yellow[4])
        put_px(img, cx + 1, seam_y + 1, yellow[3])

    draw_brass_clasp(5)   # Clasp 1 on lower bout
    draw_brass_clasp(16)  # Clasp 2 on upper bout

    # 5. Arched dark-wood & leather carry handle mounted at the C-bout waist (x=9..14)
    # Handle brackets & brass rivets on lower box below seam
    put_px(img, 9, 20, wood[0])
    put_px(img, 9, 21, yellow[4])
    put_px(img, 10, 20, wood[2])
    put_px(img, 10, 21, wood[4])

    put_px(img, 14, 20, wood[0])
    put_px(img, 14, 21, yellow[3])
    put_px(img, 13, 20, wood[2])
    put_px(img, 13, 21, wood[3])

    # Dark recess gap visible inside the handle arch
    put_px(img, 11, 21, asphalt[0])
    put_px(img, 12, 21, asphalt[0])

    # Curved handle grip bar with top-left wood highlight & wood[0] outline
    put_px(img, 9, 22, wood[0])
    put_px(img, 10, 22, wood[5])
    put_px(img, 11, 22, wood[0])
    put_px(img, 12, 22, wood[0])
    put_px(img, 13, 22, wood[3])
    put_px(img, 14, 22, wood[0])

    put_px(img, 9, 23, wood[0])
    put_px(img, 10, 23, wood[4])
    put_px(img, 11, 23, wood[5])
    put_px(img, 12, 23, wood[4])
    put_px(img, 13, 23, wood[2])
    put_px(img, 14, 23, wood[0])

    put_px(img, 10, 24, wood[0])
    put_px(img, 11, 24, wood[2])
    put_px(img, 12, 24, wood[1])
    put_px(img, 13, 24, wood[0])

    put_px(img, 11, 25, wood[0])
    put_px(img, 12, 25, wood[0])

    return img


def draw_swan_statue() -> Image.Image:
    """48x32 silver swan statue sitting on a round stone base in 3/4 top-down view."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    stone = PAL["stone"]         # 0..6 warm dark-to-light round stone plinth
    steel = PAL["steel"]         # 0..6 silver statue ramp (steel[0] outline)
    coolwhite = PAL["coolwhite"] # 4..5 polished elven silver highlights
    asphalt = PAL["asphalt"]     # 0..1 soft opaque ground shadow

    # 1. Soft opaque ground contact shadow under round stone base
    for y in range(24, 31):
        for x in range(5, 46):
            d = ((x - 25.8) / 19.2) ** 2 + ((y - 27.6) / 3.1) ** 2
            if d <= 0.72:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Stepped lower foot ring of the round stone base
    foot_cx, foot_cy, foot_rx, foot_ry = 25.0, 25.4, 17.5, 3.5
    foot_mask: set[tuple[int, int]] = set()
    for y in range(21, 30):
        for x in range(7, 44):
            for dy in (0.0, 1.0):
                if ((x - foot_cx) / foot_rx) ** 2 + ((y - dy - foot_cy) / foot_ry) ** 2 <= 1.0:
                    foot_mask.add((x, y))
                    break

    for (x, y) in foot_mask:
        is_edge = any(
            (nx, ny) not in foot_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, stone[0])
        else:
            if x < 17:
                put_px(img, x, y, stone[4])
            elif x < 28:
                put_px(img, x, y, stone[3])
            elif x < 36:
                put_px(img, x, y, stone[2])
            else:
                put_px(img, x, y, stone[1])

    # 3. Main round stone pedestal (3/4 top-down circular top plane + carved cylindrical wall)
    top_cx, top_cy, top_rx, top_ry = 25.0, 22.0, 15.6, 3.8
    drum_depth = 2
    top_face: set[tuple[int, int]] = set()
    drum_mask: set[tuple[int, int]] = set()

    for y in range(17, 29):
        for x in range(8, 42):
            if ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0:
                top_face.add((x, y))
            for dy in range(0, drum_depth + 1):
                if ((x - top_cx) / top_rx) ** 2 + ((y - dy - top_cy) / top_ry) ** 2 <= 1.0:
                    drum_mask.add((x, y))
                    break

    for (x, y) in drum_mask:
        is_outer = any(
            (nx, ny) not in drum_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if (x, y) in top_face:
            if is_outer and y <= 22:
                put_px(img, x, y, stone[0])
            elif (x, y + 1) not in top_face:
                # Chiselled front bevel rim of the round stone top
                if x < 23:
                    put_px(img, x, y, stone[5])
                elif x < 32:
                    put_px(img, x, y, stone[4])
                else:
                    put_px(img, x, y, stone[2])
            else:
                # Flat circular stone top surface with subtle inner ring & top-left lighting
                r_sq = ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
                if 0.42 <= r_sq <= 0.56:
                    put_px(img, x, y, stone[2] if x >= 24 else stone[3])
                elif x + (y - 18) * 1.5 < 24:
                    put_px(img, x, y, stone[4])
                elif x + (y - 18) * 1.5 < 35:
                    put_px(img, x, y, stone[3])
                else:
                    put_px(img, x, y, stone[2])
        else:
            # Cylindrical front stone face with vertical block joints
            if is_outer:
                put_px(img, x, y, stone[0])
            elif x in (15, 22, 29, 36):
                put_px(img, x, y, stone[1])
            elif x < 19:
                put_px(img, x, y, stone[3])
            elif x < 31:
                put_px(img, x, y, stone[2])
            else:
                put_px(img, x, y, stone[1])

    # Swan contact shadow cast onto the flat top of the stone base
    for y in range(20, 25):
        for x in range(13, 38):
            if (x, y) in top_face and (x, y + 1) in top_face:
                sd = ((x - 25.5) / 11.2) ** 2 + ((y - 22.1) / 2.1) ** 2
                if sd <= 0.65:
                    put_px(img, x, y, stone[0])
                elif sd <= 1.0:
                    put_px(img, x, y, stone[1])

    # 4A. Far silver wing (slightly raised behind the swan's back in 3/4 view)
    far_wing_cols: dict[int, tuple[int, int]] = {
        18: (12, 15),
        19: (10, 15),
        20: (8, 15),
        21: (7, 15),
        22: (6, 15),
        23: (5, 15),
        24: (4, 15),
        25: (4, 14),
        26: (4, 14),
        27: (3, 14),
        28: (3, 14),
        29: (3, 14),
        30: (3, 14),
        31: (3, 13),
        32: (4, 13),
        33: (4, 12),
        34: (4, 11),
        35: (4, 10),
        36: (4, 9),
        37: (5, 8),
        38: (5, 6),
    }
    far_mask = {
        (x, y)
        for x, (yt, yb) in far_wing_cols.items()
        for y in range(yt, yb + 1)
    }
    # Carve scallop notch on trailing far wingtips
    far_mask.discard((37, 7))

    for (x, y) in far_mask:
        yt, _ = far_wing_cols[x]
        is_edge = any(
            (nx, ny) not in far_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, steel[0])
        elif y == yt + 1:
            put_px(img, x, y, coolwhite[4] if x <= 30 else steel[6])
        elif y in (6, 9) and x >= 24:
            put_px(img, x, y, steel[2])
        elif y <= yt + 3:
            put_px(img, x, y, steel[4])
        else:
            put_px(img, x, y, steel[3])

    # 4B. Plump sitting swan body & upturned sculpted tail resting on the round stone base
    body_cols: dict[int, tuple[int, int]] = {
        13: (15, 19),
        14: (15, 20),
        15: (15, 21),
        16: (15, 21),
        17: (15, 22),
        18: (15, 22),
        19: (15, 22),
        20: (14, 22),
        21: (14, 22),
        22: (14, 22),
        23: (14, 22),
        24: (14, 22),
        25: (14, 22),
        26: (14, 22),
        27: (15, 22),
        28: (15, 22),
        29: (15, 22),
        30: (15, 22),
        31: (15, 22),
        32: (15, 21),
        33: (15, 21),
        34: (15, 21),
        35: (15, 20),
        36: (15, 20),
        37: (15, 19),
        38: (15, 19),
        39: (15, 18),
        40: (15, 17),
        41: (15, 16),
    }
    body_mask = {
        (x, y)
        for x, (yt, yb) in body_cols.items()
        for y in range(yt, yb + 1)
    }

    for (x, y) in body_mask:
        yt, yb = body_cols[x]
        is_edge = any(
            (nx, ny) not in body_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            # Blend softly into far wing above x=18..30 so inner back cradle reads cleanly
            if y == yt and (x, y - 1) in far_mask:
                put_px(img, x, y, steel[2])
            else:
                put_px(img, x, y, steel[0])
        else:
            if y == yb - 1:
                put_px(img, x, y, steel[2])
            elif y == yb - 2:
                put_px(img, x, y, steel[3])
            elif x <= 18:
                put_px(img, x, y, steel[6] if y <= 17 else steel[5])
            elif x <= 32:
                put_px(img, x, y, steel[5] if y <= 18 else steel[4])
            else:
                put_px(img, x, y, steel[5] if y == yt + 1 else steel[3])

    # 4C. Hand-crafted S-curved neck, graceful head, sculpted lore & tapered bill (x=4..17)
    # Key: O=steel[0], d=steel[1], 2=steel[2], 3=steel[3], 4=steel[4], 5=steel[5], 6=steel[6], h=coolwhite[4], H=coolwhite[5]
    s_map = {
        "O": steel[0],
        "d": steel[1],
        "2": steel[2],
        "3": steel[3],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
        "h": coolwhite[4],
        "H": coolwhite[5],
    }
    neck_rows = [
        (2,  4, "....OOOOO....."),
        (3,  4, "...OHHh65OO..."),
        (4,  4, "..Oh6d545h5O.."),
        (5,  4, ".O5d54OOO5h4O."),
        (6,  4, "O64OOO...O653O"),
        (7,  4, "OOO......Oh53O"),
        (8,  4, ".........Oh53O"),
        (9,  4, "........Oh64O."),
        (10, 4, "........OH53O."),
        (11, 4, ".......OH64O.."),
        (12, 4, "......OH653O.."),
        (13, 4, "......OH653O.."),
        (14, 4, "......OHh643O."),
        (15, 4, "......OHh6543O"),
        (16, 4, ".......Oh66554"),
        (17, 4, ".......O665554"),
        (18, 4, "........O55444"),
        (19, 4, ".........O3333"),
        (20, 4, "..........O222"),
    ]
    for ry, x0, pattern in neck_rows:
        for dx, ch in enumerate(pattern):
            if ch != ".":
                put_px(img, x0 + dx, ry, s_map[ch])

    # Smooth bridge at top of front shoulder (x=17..18, y=15)
    put_px(img, 17, 15, steel[0])
    put_px(img, 18, 15, steel[0])

    # 4D. Near silver wing (slightly raised in foreground with 3 sculpted feather tiers)
    near_wing_cols: dict[int, tuple[int, int]] = {
        19: (14, 17),
        20: (12, 18),
        21: (11, 18),
        22: (10, 19),
        23: (9, 19),
        24: (8, 19),
        25: (8, 19),
        26: (7, 19),
        27: (7, 19),
        28: (6, 19),
        29: (6, 19),
        30: (6, 19),
        31: (6, 19),
        32: (6, 18),
        33: (6, 18),
        34: (6, 18),
        35: (6, 17),
        36: (6, 17),
        37: (6, 16),
        38: (6, 16),
        39: (6, 15),
        40: (6, 14),
        41: (7, 13),
        42: (7, 11),
        43: (8, 9),
    }
    near_mask = {
        (x, y)
        for x, (yt, yb) in near_wing_cols.items()
        for y in range(yt, yb + 1)
    }
    # Carve clean scalloped notches between trailing primary wingtips
    near_mask.discard((42, 10))
    near_mask.discard((41, 13))

    for (x, y) in near_mask:
        yt, yb = near_wing_cols[x]
        is_edge = any(
            (nx, ny) not in near_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            # Soft shoulder blend where front of wing merges into breast/shoulder
            if x == 19 and 15 <= y <= 17:
                put_px(img, x, y, steel[4])
            elif x == 20 and y == 18:
                put_px(img, x, y, steel[2])
            else:
                put_px(img, x, y, steel[0])
            continue

        # Top sunlit leading ridge of near wing
        if y == yt + 1:
            put_px(img, x, y, coolwhite[5] if x <= 33 else coolwhite[4])
            continue

        # Lower shaded edge just inside bottom wing contour
        if y == yb - 1:
            put_px(img, x, y, steel[3] if x <= 28 else steel[2])
            continue

        # Sculpted 3-tier elven feather relief (shoulder coverts -> secondaries -> long primaries)
        cov_d = ((x - 21.0) / 7.2) ** 2 + ((y - 13.5) / 4.2) ** 2
        sec_d = ((x - 22.0) / 13.0) ** 2 + ((y - 13.0) / 5.6) ** 2

        if cov_d <= 0.82:
            put_px(img, x, y, coolwhite[5] if (x + y <= 35) else coolwhite[4])
        elif cov_d <= 1.08:
            put_px(img, x, y, steel[3])
        elif sec_d <= 0.88:
            if (y - yt) % 3 == 0:
                put_px(img, x, y, steel[3])
            elif y <= 12:
                put_px(img, x, y, coolwhite[4])
            else:
                put_px(img, x, y, steel[6])
        elif sec_d <= 1.06:
            put_px(img, x, y, steel[2])
        else:
            # Sleek primary flight feathers extending to scalloped wingtips
            if y in (9, 12, 15):
                put_px(img, x, y, steel[2])
            elif y in (8, 11, 14):
                put_px(img, x, y, coolwhite[4] if x <= 38 else steel[6])
            else:
                put_px(img, x, y, steel[5] if y <= 12 else steel[4])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-willow-violin-case", (32, 32), draw_violin_case()),
        ("fa-elven-swan-statue", (48, 32), draw_swan_statue()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()