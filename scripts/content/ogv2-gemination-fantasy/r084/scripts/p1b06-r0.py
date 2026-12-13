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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def apply_mask_outline(
    img: Image.Image,
    mask: set[tuple[int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            put(img, x, y, outline_col)


def draw_tulip_umbrella_boat() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    grn = PAL["green"]
    pnk = PAL["pink"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow beneath the central keel crease
    draw.rectangle([14, 28, 33, 28], fill=ink[1])
    draw.rectangle([10, 27, 37, 27], fill=ink[1])
    draw.rectangle([15, 27, 32, 27], fill=ink[0])
    draw.rectangle([18, 28, 29, 28], fill=ink[0])

    # Precompute 3/4 boat curves for the folded tulip leaf
    y_back_map: dict[int, int] = {}
    y_front_map: dict[int, int] = {}
    y_keel_map: dict[int, int] = {}
    leaf_mask: set[tuple[int, int]] = set()

    for x in range(2, 46):
        u = (x - 23.5) / 21.5
        t = max(0.0, 1.0 - u * u)
        yb = int(round(5.0 + 4.0 * (t ** 0.82)))
        yf = int(round(5.0 + 12.0 * (t ** 0.90)))
        yk = int(round(5.0 + 21.3 * (t ** 0.62)))
        if x in (2, 45):
            yb, yf, yk = 4, 5, 6
        elif x in (3, 44):
            yb, yf, yk = 5, 7, 10
        y_back_map[x] = yb
        y_front_map[x] = yf
        y_keel_map[x] = yk
        for y in range(yb, yk + 1):
            leaf_mask.add((x, y))

    # Fill folded tulip leaf interior cavity and front hull wall
    for x in range(2, 46):
        yb = y_back_map[x]
        yf = y_front_map[x]
        yk = y_keel_map[x]
        u = (x - 23.5) / 21.5
        t = max(0.0, 1.0 - u * u)

        # Inner central crease position visible inside the open top cavity
        y_inner_crease = int(round(0.28 * yb + 0.72 * yf))

        for y in range(yb, yk + 1):
            if y < yf:
                # Open top plane: interior cavity of the folded tulip leaf
                if y == yb + 1:
                    col = fol[5] if x < 24 else fol[4]
                elif y < y_inner_crease:
                    frac = (y - yb) / max(1, y_inner_crease - yb)
                    if frac < 0.45:
                        col = fol[4] if x < 27 else fol[3]
                    else:
                        col = fol[3] if x < 26 else fol[2]
                    # Longitudinal inner leaf vein
                    if abs(y - (yb + int(round(2.5 * t)))) == 0 and 6 < x < 41:
                        col = grn[4] if x < 24 else fol[4]
                elif y == y_inner_crease:
                    # Deep central fold crease running stem-to-stern inside hull
                    col = fol[0] if 8 <= x <= 39 else fol[1]
                else:
                    # Near inner slope rising up to front rim
                    col = fol[1] if x > 26 else fol[2]
            elif y == yf:
                # Top-lit front rim of the near leaf half
                if x < 16:
                    col = fol[6]
                elif x < 31:
                    col = grn[5] if x < 23 else fol[5]
                else:
                    col = fol[5] if x < 39 else fol[4]
            else:
                # Exterior front face of the folded tulip leaf down to central keel crease
                span = max(1, yk - yf)
                v = (y - yf) / span
                # Top-left directional lighting
                light = (1.0 - v * 0.78) - max(0.0, u) * 0.28 + max(0.0, -u) * 0.14

                if y == yk - 1 and 6 <= x <= 41:
                    # Raised central fold midrib keel at the bottom crease
                    col = fol[4] if x < 22 else (fol[3] if x < 34 else fol[2])
                elif y == yk - 2 and 7 <= x <= 40:
                    # Subtle pinch groove directly above the central keel rib
                    col = fol[2] if x < 20 else fol[1]
                else:
                    if light > 0.78:
                        col = fol[5]
                    elif light > 0.56:
                        col = grn[4] if (x + y) % 5 != 0 else fol[4]
                    elif light > 0.36:
                        col = fol[3]
                    elif light > 0.18:
                        col = fol[2]
                    else:
                        col = fol[1]

                    # Smooth curved longitudinal tulip leaf veins on the front wall
                    vein1_y = yf + int(round(0.32 * span))
                    vein2_y = yf + int(round(0.60 * span))
                    if y == vein1_y and 6 <= x <= 41 and span >= 5:
                        col = fol[6] if x < 20 else (fol[5] if x < 32 else fol[3])
                    elif y == vein2_y and 8 <= x <= 39 and span >= 7:
                        col = fol[4] if x < 22 else (fol[3] if x < 33 else fol[2])

            put(img, x, y, col)

    # Watertight material outline around the folded tulip leaf hull
    apply_mask_outline(img, leaf_mask, fol[0])
    # Ensure delicate leaf tissue reaches close to the sharp upward tips
    put(img, 3, 6, fol[5])
    put(img, 4, 7, fol[5])
    put(img, 44, 6, fol[4])
    put(img, 43, 7, fol[4])

    # Cast shadow from the spanning petal seat onto interior and front green hull
    for y in range(10, 17):
        if (32, y) in leaf_mask:
            put(img, 32, y, fol[1] if y < 14 else fol[0])
        if (15, y) in leaf_mask and y >= 13:
            put(img, 15, y, fol[1])

    # Ribbed pink tulip-petal seat spanning across the open middle
    seat_mask: set[tuple[int, int]] = set()
    seat_top: dict[int, int] = {}
    seat_bot: dict[int, int] = {}

    for x in range(16, 32):
        # Scalloped bilobed tulip petal contour at back rim and front overhang
        if x in (16, 31):
            yt, yb = 10, 17
        elif x in (17, 30):
            yt, yb = 9, 18
        elif x in (23, 24):
            # Subtle central petal cleft
            yt, yb = 9, 18
        else:
            yt, yb = 8, 19
        seat_top[x] = yt
        seat_bot[x] = yb
        for y in range(yt, yb + 1):
            seat_mask.add((x, y))

    # Contact shadow directly beneath the front draping petal edge on the leaf hull
    for x in range(16, 32):
        sy = seat_bot[x] + 1
        if (x, sy) in leaf_mask:
            put(img, x, sy, fol[1] if x < 23 else fol[0])

    # Shade the 3/4 top sitting plane, rollover lip, and longitudinal petal ribs
    rib_cols = {18, 20, 22, 25, 27, 29}
    for x in range(16, 32):
        yt = seat_top[x]
        yb = seat_bot[x]
        is_cleft = x in (23, 24)
        is_rib = x in rib_cols
        right_bias = (x - 16) / 15.0

        for y in range(yt, yb + 1):
            if y <= yt + 2:
                # Upper-back curve hooking over the far leaf rim
                if is_cleft:
                    col = pnk[3] if y == yt + 1 else pnk[2]
                elif is_rib:
                    col = pnk[5] if right_bias < 0.65 else pnk[4]
                else:
                    col = pnk[4] if right_bias < 0.55 else pnk[3]
            elif y <= 14:
                # Concave 3/4 top sitting surface of the petal seat
                if is_cleft:
                    col = pnk[2] if y >= 12 else pnk[3]
                elif is_rib:
                    col = pnk[5] if (right_bias < 0.45 and y <= 12) else pnk[4]
                else:
                    col = pnk[3] if right_bias < 0.6 else pnk[2]
            elif y in (15, 16):
                # Rounded rollover resting over the front leaf rim
                if is_cleft:
                    col = pnk[2]
                elif is_rib:
                    col = pnk[5] if right_bias < 0.5 else pnk[4]
                else:
                    col = pnk[4] if right_bias < 0.45 else pnk[3]
            else:
                # Shaded front petal lip draping onto front wall
                if is_cleft:
                    col = pnk[1]
                elif is_rib:
                    col = pnk[3] if right_bias < 0.55 else pnk[2]
                else:
                    col = pnk[2] if right_bias < 0.5 else pnk[1]

            put(img, x, y, col)

    apply_mask_outline(img, seat_mask, pnk[0])

    return img


def draw_pea_pod_spectator_seat() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    mos = PAL["moss"]
    grn = PAL["green"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under twig supports and center span
    draw.rectangle([6, 28, 41, 28], fill=ink[1])
    draw.rectangle([8, 29, 17, 29], fill=ink[1])
    draw.rectangle([30, 29, 39, 29], fill=ink[1])
    draw.rectangle([8, 27, 19, 28], fill=ink[0])
    draw.rectangle([20, 27, 27, 27], fill=ink[0])
    draw.rectangle([28, 27, 39, 28], fill=ink[0])

    # 2. Gnarled twig base spanning across the bottom and bridging the center gap
    twig_mask: set[tuple[int, int]] = set()
    for x in range(4, 44):
        # Gentle organic arch across the middle gap (x=21..26)
        if 20 <= x <= 27:
            yc = 24
        elif 11 <= x <= 19 or 28 <= x <= 36:
            yc = 25
        else:
            yc = 24
        y0 = yc - 2
        y1 = yc + 2
        if x in (4, 43):
            y0, y1 = yc - 1, yc + 1
        for y in range(y0, y1 + 1):
            twig_mask.add((x, y))

    # Forked twig rootlets & central bark knot
    extra_twig = [
        (7, 27), (8, 27), (9, 27), (8, 28), (9, 28),
        (38, 27), (39, 27), (40, 27), (38, 28), (39, 28),
        (23, 21), (24, 21), (22, 22), (25, 22),
        (7, 21), (8, 21), (39, 21), (40, 21),
    ]
    for pt in extra_twig:
        twig_mask.add(pt)

    for x, y in twig_mask:
        # Top-left bark lighting with horizontal grain streaks
        if y <= 23:
            col = wod[6] if (x + y) % 4 != 0 else wod[5]
            if x > 32:
                col = wod[5]
        elif y == 24:
            col = wod[5] if x < 28 else wod[4]
            if x % 5 == 0:
                col = wod[3]
        elif y == 25:
            col = wod[3] if x < 30 else wod[2]
        else:
            col = wod[2] if x < 24 else wod[1]
        put(img, x, y, col)

    apply_mask_outline(img, twig_mask, wod[0])
    # Exposed lighter cut-wood heart on far-left twig end & central knot top
    put(img, 5, 24, ced[5])
    put(img, 5, 25, ced[4])
    put(img, 23, 22, ced[5])
    put(img, 24, 22, wod[6])

    # 3. Pea pod halves geometry (Left: x=3..20, Right: x=27..44, narrow gap in middle)
    pod_top_off = [5, 5, 6, 6, 7, 8, 8, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 15]
    pod_front_off = [6, 8, 10, 12, 14, 15, 16, 17, 18, 18, 19, 19, 19, 19, 19, 18, 18, 17]
    pod_bot_off = [7, 11, 15, 18, 20, 21, 22, 23, 23, 24, 24, 24, 24, 23, 23, 22, 21, 19]

    def build_pod_side(is_left: bool) -> tuple[set[tuple[int, int]], set[tuple[int, int]], dict[int, tuple[int, int, int]]]:
        full_m: set[tuple[int, int]] = set()
        front_m: set[tuple[int, int]] = set()
        bounds: dict[int, tuple[int, int, int]] = {}
        for i in range(18):
            x = (3 + i) if is_left else (44 - i)
            yt = pod_top_off[i]
            yf = pod_front_off[i]
            yb = pod_bot_off[i]
            bounds[x] = (yt, yf, yb)
            for y in range(yt, yb + 1):
                full_m.add((x, y))
                if y >= yf:
                    front_m.add((x, y))
        return full_m, front_m, bounds

    left_full, left_front, left_bounds = build_pod_side(True)
    right_full, right_front, right_bounds = build_pod_side(False)

    # Render back walls & pale pith interiors of both curved pea pod halves (behind cushions)
    for is_left, full_m, bounds in ((True, left_full, left_bounds), (False, right_full, right_bounds)):
        for x, (yt, yf, yb) in bounds.items():
            for y in range(yt, yb + 1):
                if y == yt + 1:
                    # Upper inner pod rim lip
                    col = fol[5] if is_left else fol[4]
                else:
                    # Cupped inner pith lining; right pod hollow faces top-left light directly
                    depth = (y - yt) / max(1, yf - yt)
                    if is_left:
                        if depth < 0.35:
                            col = mos[4]
                        elif depth < 0.7:
                            col = mos[3]
                        else:
                            col = mos[2]
                    else:
                        if depth < 0.45:
                            col = mos[5]
                        elif depth < 0.8:
                            col = mos[4]
                        else:
                            col = mos[3]
                put(img, x, y, col)
        apply_mask_outline(img, full_m, fol[0])

    # Curly pea-pod calyx stem tendrils at the upward outer tips
    calyx_left = [
        (2, 4, fol[0]), (3, 4, fol[0]), (2, 5, fol[5]), (1, 5, fol[0]),
        (2, 6, fol[0]), (4, 4, fol[4]), (4, 3, fol[0]),
    ]
    calyx_right = [
        (45, 4, fol[0]), (44, 4, fol[0]), (45, 5, fol[4]), (46, 5, fol[0]),
        (45, 6, fol[0]), (43, 4, fol[3]), (43, 3, fol[0]),
    ]
    for cx, cy, cc in calyx_left + calyx_right:
        put(img, cx, cy, cc)

    # 4. Two plump round green cushions facing each other across the narrow center gap (x=22..25)
    def draw_round_cushion(cx: float, cy: float, face_right: bool) -> None:
        rx, ry = 6.2, 5.2
        c_mask: set[tuple[int, int]] = set()
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    c_mask.add((x, y))

        # Tuft center angled slightly toward the opposite spectator seat
        tx = int(round(cx + (1.2 if face_right else -1.2)))
        ty = int(round(cy - 0.6))

        for x, y in c_mask:
            # Top-left spherical cushion shading
            lx = (x - (cx - 2.0)) / rx
            ly = (y - (cy - 2.0)) / ry
            d_light = math.hypot(lx, ly)
            if d_light < 0.42:
                col = grn[5]
            elif d_light < 0.82:
                col = grn[4]
            elif d_light < 1.22:
                col = grn[3]
            elif d_light < 1.58:
                col = grn[2]
            else:
                col = grn[1]
            put(img, x, y, col)

        # Tufted button dimple & subtle cushion pleats on the visible 3/4 top plane
        put(img, tx, ty, grn[1])
        put(img, tx - 1, ty, grn[2])
        put(img, tx, ty - 1, grn[2])
        put(img, tx + 1, ty + 1, grn[4] if face_right else grn[5])
        put(img, tx - 2, ty - 1, grn[3])
        put(img, tx + 2, ty - 1, grn[3] if face_right else grn[2])
        put(img, tx, ty + 2, grn[2])

        apply_mask_outline(img, c_mask, grn[0])

    # Left cushion spans x=9..21, Right cushion spans x=26..38 -> 4px clear gap at x=22..25
    draw_round_cushion(15.0, 15.0, face_right=True)
    draw_round_cushion(32.0, 15.0, face_right=False)

    # 5. Front shell walls of both pea pod halves wrapping in front of the cushions' bases
    for is_left, front_m, full_m, bounds in (
        (True, left_front, left_full, left_bounds),
        (False, right_front, right_full, right_bounds),
    ):
        for x, (yt, yf, yb) in bounds.items():
            span = max(1, yb - yf)
            horiz = (x - 3) / 17.0 if is_left else (44 - x) / 17.0
            for y in range(yf, yb + 1):
                if y == yf:
                    # Crisp 1px dark rim crease separating cushion from front pod lip
                    col = fol[0] if horiz > 0.2 else fol[5]
                elif y == yf + 1:
                    # Raised pea-pod suture ridge catching top light
                    if is_left:
                        col = fol[6] if x < 13 else fol[5]
                    else:
                        col = fol[5] if x < 38 else fol[4]
                else:
                    v = (y - yf) / span
                    if is_left:
                        # Left pod outer curve faces top-left light directly
                        lum = (1.0 - v * 0.75) + (1.0 - horiz) * 0.25
                    else:
                        # Right pod outer curve turns away from top-left light
                        lum = (1.0 - v * 0.75) - (1.0 - horiz) * 0.22 + 0.05

                    if lum > 0.86:
                        col = fol[6]
                    elif lum > 0.64:
                        col = fol[5]
                    elif lum > 0.44:
                        col = fol[4]
                    elif lum > 0.26:
                        col = fol[3]
                    elif lum > 0.12:
                        col = fol[2]
                    else:
                        col = fol[1]
                put(img, x, y, col)

        # Re-apply outer bottom/side outline cleanly without overwriting inner seam
        for x, y in front_m:
            if (
                (x - 1, y) not in full_m
                or (x + 1, y) not in full_m
                or (x, y + 1) not in full_m
                or (x, y - 1) not in full_m
            ):
                put(img, x, y, fol[0])

    # Keep sharp tip pixels bright right inside outer points
    put(img, 4, 6, fol[6])
    put(img, 4, 7, fol[5])
    put(img, 43, 6, fol[4])
    put(img, 43, 7, fol[3])

    return img


def draw_pearl_pinhead(img: Image.Image, cx: int, cy: int) -> None:
    kin = PAL["kinari"]
    wht = PAL["white"]

    # 5x5 round oversized pearl sphere centered at (cx, cy)
    pearl_mask: set[tuple[int, int]] = set()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            pearl_mask.add((cx + dx, cy + dy))

    # Lustrous nacre shading inside the 5x5 sphere
    shading = {
        (-1, -1): wht[6],
        (0, -1): wht[5],
        (1, -1): kin[4],
        (-1, 0): wht[5],
        (0, 0): kin[5],
        (1, 0): kin[3],
        (-1, 1): kin[4],
        (0, 1): kin[2],
        (1, 1): kin[3],
    }
    for (dx, dy), col in shading.items():
        put(img, cx + dx, cy + dy, col)

    # Outline with darkest shade of pearl/white ramp
    for x, y in pearl_mask:
        if (
            (x - 1, y) not in pearl_mask
            or (x + 1, y) not in pearl_mask
            or (x, y - 1) not in pearl_mask
            or (x, y + 1) not in pearl_mask
        ):
            put(img, x, y, kin[0] if (x + y >= cx + cy) else wht[0])


def draw_button_wheel(
    img: Image.Image,
    x0: int,
    y0: int,
    width: int,
    height: int,
) -> None:
    kur = PAL["kuro"]
    stl = PAL["steel"]

    wheel_mask: set[tuple[int, int]] = set()
    cx = x0 + (width - 1) / 2.0
    cy = y0 + (height - 1) / 2.0
    rx = width / 2.0
    ry = height / 2.0

    for y in range(y0, y0 + height):
        for x in range(x0, x0 + width):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.02:
                wheel_mask.add((x, y))

    # Classify rim vs sunken button well
    inner_mask: set[tuple[int, int]] = set()
    for x, y in wheel_mask:
        if (
            (x - 1, y) in wheel_mask
            and (x + 1, y) in wheel_mask
            and (x, y - 1) in wheel_mask
            and (x, y + 1) in wheel_mask
        ):
            inner_mask.add((x, y))

    well_mask: set[tuple[int, int]] = set()
    for x, y in inner_mask:
        if (
            (x - 1, y) in inner_mask
            and (x + 1, y) in inner_mask
            and (x, y - 1) in inner_mask
            and (x, y + 1) in inner_mask
        ):
            well_mask.add((x, y))

    # Raised glossy black button rim
    for x, y in inner_mask:
        if (x, y) not in well_mask:
            if (x - cx) + (y - cy) < -0.5:
                col = kur[5] if (x <= cx and y <= cy) else kur[4]
            elif (x - cx) + (y - cy) < 1.2:
                col = kur[3]
            else:
                col = kur[2]
            put(img, x, y, col)

    # Recessed inner button dish (shaded at top-left undercut, slightly lit at bottom-right floor)
    for x, y in well_mask:
        if x <= cx - 0.4 and y <= cy - 0.4:
            col = kur[1]
        elif x >= cx + 0.3 and y >= cy + 0.3:
            col = kur[3]
        else:
            col = kur[2]
        put(img, x, y, col)

    # Outer perimeter outline in kuro[0]
    apply_mask_outline(img, wheel_mask, kur[0])

    # Four distinct buttonholes + silver hub axle stitch
    icx = int(round(cx))
    icy = int(round(cy))
    if width >= 9:
        holes = [(icx - 1, icy - 1), (icx + 1, icy - 1), (icx - 1, icy + 1), (icx + 1, icy + 1)]
        for hx, hy in holes:
            put(img, hx, hy, kur[0])
        put(img, icx, icy, stl[5])
        put(img, icx, icy - 1, stl[3])
        put(img, icx, icy + 1, stl[3])
    else:
        holes = [(icx, icy - 1), (icx + 1, icy - 1), (icx, icy + 1), (icx + 1, icy + 1)]
        # Foreshortened 4-hole pattern on 8x9 angled far wheel
        put(img, x0 + 3, icy - 1, kur[0])
        put(img, x0 + 5, icy - 1, kur[0])
        put(img, x0 + 3, icy + 1, kur[0])
        put(img, x0 + 5, icy + 1, kur[0])
        put(img, x0 + 4, icy, stl[4])


def draw_thimble_pincushion_trolley() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    stl = PAL["steel"]
    red = PAL["red"]
    mpl = PAL["maple"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under both button wheels and silver thimble base
    draw.rectangle([4, 26, 10, 27], fill=ink[1])
    draw.rectangle([5, 26, 9, 26], fill=ink[0])
    draw.rectangle([11, 26, 21, 28], fill=ink[1])
    draw.rectangle([13, 26, 20, 27], fill=ink[0])
    draw.rectangle([19, 29, 27, 30], fill=ink[1])
    draw.rectangle([21, 29, 26, 29], fill=ink[0])

    # 2. Far-left black button wheel (3/4 foreshortened 8x9 button at x=3..10, y=18..26)
    draw_button_wheel(img, 3, 18, 8, 9)
    # Short silver axle bracket connecting far button wheel to thimble
    put(img, 10, 22, stl[4])
    put(img, 10, 23, stl[1])

    # 3. Domed red pincushion (x=10..25, y=6..15) sitting inside top of thimble
    cushion_mask: set[tuple[int, int]] = set()
    ccx, ccy = 17.5, 12.2
    crx, cry = 7.8, 6.3
    for y in range(6, 16):
        for x in range(10, 26):
            dx = (x - ccx) / crx
            dy = (y - ccy) / cry
            if dx * dx + dy * dy <= 1.0:
                cushion_mask.add((x, y))

    for x, y in cushion_mask:
        lx = (x - 14.2) / 7.5
        ly = (y - 8.2) / 6.0
        d = math.hypot(lx, ly)
        if d < 0.36:
            col = red[5]
        elif d < 0.72:
            col = red[4]
        elif d < 1.08:
            col = red[3]
        elif d < 1.42:
            col = red[2]
        else:
            col = red[1]
        # Subtle plush stitched meridian seam across the velvet dome
        if x == 17 and 7 <= y <= 13 and d >= 0.36:
            col = mpl[3] if y < 10 else mpl[2]
        put(img, x, y, col)

    apply_mask_outline(img, cushion_mask, red[0])

    # Pin entry dimples in the plush red dome
    for px, py in ((12, 9), (17, 8), (22, 9)):
        put(img, px, py, red[0])
        put(img, px + 1, py, red[1])

    # 4. Silver thimble body (x=9..26, y=12..26) with rolled top collar & dimpled wall
    thimble_mask: set[tuple[int, int]] = set()
    collar_top: dict[int, int] = {}
    base_bot: dict[int, int] = {}

    for x in range(9, 27):
        u = (x - 17.5) / 8.5
        yc = int(round(12.0 + 3.0 * max(0.0, 1.0 - u * u)))
        collar_top[x] = yc

    for y in range(12, 27):
        # Tapered thimble walls below the rolled collar (y=12..14: 9..26, y=15..19: 10..25, y=20..26: 11..24)
        if y <= 14:
            xl, xr = 9, 26
        elif y <= 19:
            xl, xr = 10, 25
        else:
            xl, xr = 11, 24

        for x in range(xl, xr + 1):
            u = (x - 17.5) / 7.0
            yb = 26 if abs(u) < 0.62 else 25
            base_bot[x] = yb
            if collar_top[x] <= y <= yb:
                thimble_mask.add((x, y))

    for x, y in thimble_mask:
        if y <= 14:
            xl, xr = 9, 26
        elif y <= 19:
            xl, xr = 10, 25
        else:
            xl, xr = 11, 24

        nx = (x - xl) / max(1, xr - xl)
        yc = collar_top[x]
        yb = base_bot.get(x, 25)

        # Cylindrical metallic silver shading with left-front specular band & right bounce
        if nx < 0.14:
            idx = 4
        elif nx < 0.34:
            idx = 6
        elif nx < 0.52:
            idx = 5
        elif nx < 0.72:
            idx = 4 if y == yc else 3
        elif nx < 0.88:
            idx = 1
        else:
            idx = 2

        if y == yc:
            # Top rolled lip highlight
            idx = min(6, idx + 1) if nx < 0.75 else idx
        elif y == yc + 2:
            # Crisp undercut groove beneath the rolled top collar
            idx = max(1, idx - 2)
        elif y == yb - 1:
            # Smooth bottom rolled silver rim band
            idx = min(6, idx + 1) if nx < 0.7 else idx
        elif yc + 3 <= y <= yb - 2:
            # Classic staggered thimble dimple pattern on the main barrel
            if y in (17, 19, 21, 23):
                parity = ((y - 17) // 2) % 2
                if (x % 2 == parity) and (xl + 1 < x < xr - 1):
                    idx = max(0, idx - 2)

        put(img, x, y, stl[idx])

    apply_mask_outline(img, thimble_mask, stl[0])
    # Re-establish continuous front inner rim shadow where cushion tucks into silver collar
    for x in range(10, 26):
        yc = collar_top[x]
        put(img, x, yc - 1, red[0] if (x, yc - 1) in cushion_mask else stl[0])
        if 11 <= x <= 24:
            put(img, x, yc, stl[6] if x < 17 else (stl[5] if x < 21 else stl[3]))

    # 5. Cast shadow on thimble wall behind near button wheel, then near black button wheel
    for y in range(21, 26):
        for x in range(19, 24):
            if (x, y) in thimble_mask:
                put(img, x, y, stl[0] if x >= 20 else stl[1])

    draw_button_wheel(img, 20, 21, 9, 9)

    # 6. Three gleaming silver pin shafts & oversized pearl pinheads breaking the upper outline
    # Left pin shaft angling up-left out of (12, 9)
    left_shaft = [
        (12, 9, stl[2]), (11, 8, stl[6]), (12, 8, stl[0]),
        (10, 7, stl[6]), (11, 7, stl[1]),
    ]
    # Center pin shaft rising out of (17, 8) across upper dome outline y=6
    center_shaft = [
        (17, 8, stl[2]), (17, 7, stl[6]), (18, 7, stl[1]),
        (17, 6, stl[6]), (18, 6, stl[0]),
    ]
    # Right pin shaft angling up-right out of (22, 9)
    right_shaft = [
        (22, 9, stl[1]), (22, 8, stl[5]), (23, 8, stl[0]),
        (23, 7, stl[5]), (24, 7, stl[0]),
    ]
    for sx, sy, sc in left_shaft + center_shaft + right_shaft:
        put(img, sx, sy, sc)

    # Three oversized 5x5 pearl pinheads cleanly spaced above & breaking the dome silhouette
    draw_pearl_pinhead(img, 9, 5)
    draw_pearl_pinhead(img, 17, 3)
    draw_pearl_pinhead(img, 25, 5)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-tulip-umbrella-boat", (48, 32), draw_tulip_umbrella_boat()),
        ("fa-fairy-pea-pod-spectator-seat", (48, 32), draw_pea_pod_spectator_seat()),
        ("fa-fairy-thimble-pincushion-trolley", (32, 32), draw_thimble_pincushion_trolley()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()