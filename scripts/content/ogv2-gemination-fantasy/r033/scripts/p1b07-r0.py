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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in shades] for name, shades in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE.values() for c in shades
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, color)


def bline(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def sample_bezier(pts: list[tuple[float, float]], steps: int = 80) -> list[tuple[float, float]]:
    n = len(pts) - 1
    out = []
    for i in range(steps + 1):
        t = i / steps
        x = 0.0
        y = 0.0
        for k, (px_k, py_k) in enumerate(pts):
            bern = math.comb(n, k) * ((1.0 - t) ** (n - k)) * (t ** k)
            x += bern * px_k
            y += bern * py_k
        out.append((x, y))
    return out


def dist_and_t_to_curve(x: float, y: float, curve: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    best_d2 = 1e18
    best_t = 0.0
    best_cx = curve[0][0]
    best_cy = curve[0][1]
    total = max(1, len(curve) - 1)
    for i in range(total):
        ax, ay = curve[i]
        bx, by = curve[i + 1]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy
        if l2 < 1e-12:
            u = 0.0
        else:
            u = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / l2))
        cx = ax + u * vx
        cy = ay + u * vy
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        if d2 < best_d2:
            best_d2 = d2
            best_t = (i + u) / total
            best_cx = cx
            best_cy = cy
    return math.sqrt(best_d2), best_t, best_cx, best_cy


def apply_layer_with_outline(
    img: Image.Image,
    layer: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_color: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    valid = {(x, y): col for (x, y), col in layer.items() if 0 <= x < w and 0 <= y < h}
    for (x, y), col in valid.items():
        is_edge = (
            (x - 1, y) not in valid
            or (x + 1, y) not in valid
            or (x, y - 1) not in valid
            or (x, y + 1) not in valid
        )
        px(img, x, y, outline_color if is_edge else col)


def fill_ellipse_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    outer_col: tuple[int, int, int, int],
    inner_col: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                px(img, x, y, inner_col if d <= 0.45 else outer_col)


# ---------------------------------------------------------------------------
# Sprite 1: fa-elven-lily-needlework-hoop (32x48)
# ---------------------------------------------------------------------------
def draw_lily_needlework_hoop() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Ground contact shadows under the two splayed willow feet
    fill_ellipse_shadow(img, 7.5, 44.5, 5.2, 1.9, C("pavement", 1), C("pavement", 0))
    fill_ellipse_shadow(img, 23.5, 44.5, 5.2, 1.9, C("pavement", 1), C("pavement", 0))
    hline(img, 11, 20, 44, C("pavement", 1))

    # 2. Rear willow cross-stretcher bar (3/4 top plane + front vertical face)
    for x in range(8, 24):
        arch = 1 if 12 <= x <= 19 else 0
        y_top = 36 + arch
        px(img, x, y_top, C("cedar", 0))
        px(img, x, y_top + 1, C("cedar", 5) if x < 18 else C("cedar", 4))
        px(img, x, y_top + 2, C("cedar", 2) if x < 18 else C("cedar", 1))
        px(img, x, y_top + 3, C("cedar", 0))

    # 3. Two splayed willow feet & upright elven cradle arms (3/4 depth)
    left_curve = sample_bezier([(9.5, 29.0), (10.2, 36.0), (7.8, 42.0), (3.8, 43.2), (3.4, 41.6)], 70)
    right_curve = sample_bezier([(21.5, 29.0), (20.8, 36.0), (23.2, 42.0), (27.2, 43.2), (27.6, 41.6)], 70)
    cradle_curve = sample_bezier([(9.5, 32.0), (15.5, 36.8), (21.5, 32.0)], 50)

    stand_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(28, 46):
        for x in range(2, 30):
            dl, tl, cxl, cyl = dist_and_t_to_curve(x, y, left_curve)
            dr, tr, cxr, cyr = dist_and_t_to_curve(x, y, right_curve)
            dc, tc, cxc, cyc = dist_and_t_to_curve(x, y, cradle_curve)

            rl = 1.85 + 0.55 * math.sin(tl * math.pi)
            rr = 1.85 + 0.55 * math.sin(tr * math.pi)
            rc = 1.75

            # Add 3/4 vertical foot thickness downward on the splayed feet
            dl_front, _, _, cyl_f = dist_and_t_to_curve(x, y - 1.3, left_curve)
            dr_front, _, _, cyr_f = dist_and_t_to_curve(x, y - 1.3, right_curve)

            in_left_top = dl <= rl
            in_left_front = (tl > 0.35) and (dl_front <= rl) and (y > cyl_f)
            in_right_top = dr <= rr
            in_right_front = (tr > 0.35) and (dr_front <= rr) and (y > cyr_f)
            in_cradle = dc <= rc

            if in_left_top or in_left_front or in_right_top or in_right_front or in_cradle:
                if in_left_top:
                    light = (cxl - x) * 0.6 + (cyl - y) * 0.8
                    if light > 0.55:
                        col = C("cedar", 6)
                    elif light > -0.15:
                        col = C("cedar", 5)
                    else:
                        col = C("cedar", 3)
                elif in_right_top:
                    light = (cxr - x) * 0.6 + (cyr - y) * 0.8
                    if light > 0.45:
                        col = C("cedar", 5)
                    elif light > -0.25:
                        col = C("cedar", 4)
                    else:
                        col = C("cedar", 2)
                elif in_cradle:
                    col = C("cedar", 4) if y <= cyc else C("cedar", 2)
                else:
                    col = C("cedar", 2) if x < 16 else C("cedar", 1)
                stand_layer[(x, y)] = col

    apply_layer_with_outline(img, stand_layer, C("cedar", 0))

    # Carved elven keystone at bottom center of cradle
    rect_fill(img, 14, 34, 17, 38, C("cedar", 0))
    px(img, 15, 35, C("cedar", 6))
    px(img, 16, 35, C("cedar", 5))
    px(img, 15, 36, C("cedar", 4))
    px(img, 16, 36, C("cedar", 3))
    px(img, 15, 37, C("cedar", 2))
    px(img, 16, 37, C("cedar", 1))

    # 4. Large round wooden hoop in 3/4 top-down perspective
    # Back cylinder rim shifted up by 4px to expose a 4px-deep curved top wooden barrel plane
    cx_h, cy_front, cy_back = 15.5, 22.0, 18.0
    r_out = 12.6
    r_in = 10.0

    hoop_barrel: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(5, 36):
        for x in range(2, 30):
            # Union of discs along the 3/4 extrusion axis from cy_back to cy_front
            cy_clamped = max(cy_back, min(cy_front, float(y)))
            d_cyl = math.hypot(x - cx_h, y - cy_clamped)
            d_front = math.hypot(x - cx_h, y - cy_front)
            if d_cyl <= r_out and d_front >= r_in - 0.5:
                # Top barrel plane vs front circular ring face
                if d_front > r_out - 0.15:
                    # 3/4 curved upper wooden barrel plane
                    nx = (x - cx_h) / r_out
                    if nx < -0.35:
                        col = C("cedar", 6)
                    elif nx < 0.15:
                        col = C("cedar", 5)
                    elif nx < 0.58:
                        col = C("cedar", 4)
                    else:
                        col = C("cedar", 3)
                else:
                    # Front face of the wooden hoop ring
                    light = -(x - cx_h) * 0.7 - (y - cy_front) * 0.7
                    if abs(d_front - (r_out - 0.7)) < 0.55 and y < cy_front:
                        # Crisp bevel highlight where top barrel meets front face
                        col = C("cedar", 6) if x < cx_h + 3 else C("cedar", 5)
                    elif light > 3.5:
                        col = C("cedar", 5)
                    elif light > -2.5:
                        col = C("cedar", 4)
                    elif light > -7.5:
                        col = C("cedar", 3)
                    else:
                        col = C("cedar", 2)
                hoop_barrel[(x, y)] = col

    apply_layer_with_outline(img, hoop_barrel, C("cedar", 0))

    # Crisp bevel crease separating the 4px top barrel surface from the front hoop face
    for x in range(4, 28):
        dx = x - cx_h
        if abs(dx) < r_out - 0.8:
            y_rim = int(round(cy_front - math.sqrt(max(0.0, (r_out - 0.3) ** 2 - dx * dx))))
            if 6 <= y_rim <= 20:
                px(img, x, y_rim, C("cedar", 2) if x > 18 else C("cedar", 3))
                if y_rim + 1 < 22:
                    px(img, x, y_rim + 1, C("cedar", 6) if x < 17 else C("cedar", 5))

    # Top wooden tightening lugs & golden brass tension screw (3/4 top caps + front faces)
    rect_fill(img, 12, 3, 19, 4, C("yellow", 1))
    hline(img, 11, 20, 3, C("yellow", 4))
    px(img, 11, 3, C("yellow", 5))
    px(img, 11, 4, C("yellow", 2))
    px(img, 20, 4, C("yellow", 0))
    for lx in (13, 17):
        rect_fill(img, lx, 2, lx + 1, 6, C("cedar", 0))
        px(img, lx, 2, C("cedar", 0))
        px(img, lx + 1, 2, C("cedar", 0))
        px(img, lx, 3, C("cedar", 6))
        px(img, lx + 1, 3, C("cedar", 5))
        px(img, lx, 4, C("cedar", 4))
        px(img, lx + 1, 4, C("cedar", 3))
        px(img, lx, 5, C("cedar", 3))
        px(img, lx + 1, 5, C("cedar", 2))

    # 5. Taut green cloth stretched inside the hoop
    for y in range(11, 34):
        for x in range(4, 28):
            d = math.hypot(x - cx_h, y - cy_front)
            if d < r_in - 0.15:
                if d >= r_in - 1.15:
                    # Inner wooden rim border
                    px(img, x, y, C("cedar", 0))
                else:
                    # Recessed shadow cast by upper-left inner hoop lip onto the taut green cloth
                    d_off = math.hypot(x - (cx_h + 1.1), y - (cy_front + 1.2))
                    if d_off >= r_in - 1.05 and (x < cx_h + 5 and y < cy_front + 5):
                        col = C("green", 0)
                    else:
                        light = -(x - cx_h) * 0.65 - (y - cy_front) * 0.65
                        weave = ((x + y) % 4 == 0) and ((x - y) % 2 == 0)
                        if light > 3.2:
                            col = C("green", 4) if weave else C("green", 3)
                        elif light > -3.2:
                            col = C("green", 3) if weave else C("green", 2)
                        else:
                            col = C("green", 2) if weave else C("green", 1)
                    px(img, x, y, col)

    # Subtle taut cloth tension threads near N/S/E/W cardinal pulls
    for tx, ty in [(15, 14), (16, 14), (8, 21), (8, 22), (23, 22), (15, 30)]:
        px(img, tx, ty, C("midori", 4) if tx + ty < 38 else C("green", 0))

    # 6. Stitched lily stem & arched leaves on the green cloth
    stem_pts = sample_bezier([(11.0, 29.2), (13.2, 26.5), (15.2, 22.0)], 30)
    leaf_l = sample_bezier([(13.0, 27.2), (10.2, 26.8), (8.2, 24.8)], 25)
    leaf_r = sample_bezier([(13.4, 27.5), (16.8, 28.5), (20.2, 27.5)], 25)

    for y in range(21, 31):
        for x in range(7, 23):
            if math.hypot(x - cx_h, y - cy_front) >= r_in - 1.5:
                continue
            ds, _, _, _ = dist_and_t_to_curve(x, y, stem_pts)
            dll, tll, _, cy_ll = dist_and_t_to_curve(x, y, leaf_l)
            dlr, tlr, _, cy_lr = dist_and_t_to_curve(x, y, leaf_r)
            w_ll = 1.15 * math.sin(tll * math.pi) + 0.35
            w_lr = 1.15 * math.sin(tlr * math.pi) + 0.35
            if ds <= 0.72:
                px(img, x, y, C("foliage", 6) if x <= 13 else C("foliage", 5))
            elif dll <= w_ll:
                px(img, x, y, C("foliage", 6) if y <= cy_ll else C("foliage", 4))
            elif dlr <= w_lr:
                px(img, x, y, C("foliage", 5) if y <= cy_lr else C("foliage", 3))

    # 7. One bold white lily stitched prominently across the center of the cloth
    petals = [
        sample_bezier([(15.5, 20.5), (15.2, 16.8), (16.0, 13.4)], 35),  # Top tall petal
        sample_bezier([(14.8, 20.4), (11.4, 17.6), (8.3, 17.2)], 35),   # Upper-left recurved petal
        sample_bezier([(16.2, 20.4), (19.6, 17.6), (22.7, 17.2)], 35),  # Upper-right recurved petal
        sample_bezier([(14.8, 21.2), (11.6, 22.2), (9.3, 24.4)], 35),   # Lower-left petal
        sample_bezier([(16.2, 21.2), (19.4, 22.2), (21.7, 24.4)], 35),  # Lower-right petal
    ]

    lily_mask: dict[tuple[int, int], tuple[int, float, float, float, float]] = {}
    for y in range(13, 27):
        for x in range(7, 25):
            if math.hypot(x - cx_h, y - cy_front) >= r_in - 1.3:
                continue
            best_score = -1.0
            best_info = None
            for p_idx, p_curve in enumerate(petals):
                dp, tp, cxp, cyp = dist_and_t_to_curve(x, y, p_curve)
                # Plump lily blade profile tapering to a crisp 1px pointed tip
                rad = 0.45 + 1.65 * math.sin(min(1.0, tp * 1.05) * math.pi * 0.92)
                if dp <= rad:
                    score = rad - dp
                    if score > best_score:
                        best_score = score
                        best_info = (p_idx, dp, rad, cxp, cyp)
            if best_info is not None:
                lily_mask[(x, y)] = best_info

    # Subtle stitched shadow tuck on bottom-right edge of the lily so white petals pop cleanly
    for (x, y) in lily_mask:
        for sx, sy in [(x + 1, y + 1), (x, y + 1)]:
            if (sx, sy) not in lily_mask and math.hypot(sx - cx_h, sy - cy_front) < r_in - 1.5:
                px(img, sx, sy, C("green", 0))

    for (x, y), (p_idx, dp, rad, cxp, cyp) in lily_mask.items():
        # Central chalice cup & directional stitch shading on each white petal
        d_center = math.hypot(x - 15.5, y - 20.5)
        light = -(x - cxp) * 0.65 - (y - cyp) * 0.75
        is_border = (
            (x - 1, y) not in lily_mask
            or (x + 1, y) not in lily_mask
            or (x, y - 1) not in lily_mask
            or (x, y + 1) not in lily_mask
        )
        if d_center < 1.8:
            col = C("white", 3) if y > 20 else C("white", 4)
        elif dp < 0.55:
            # Bright satin-stitch central petal rib
            col = C("white", 6)
        elif is_border and (x > 16 or y > 21):
            col = C("white", 1)
        elif is_border:
            col = C("white", 3)
        elif light > 0.15:
            col = C("white", 5)
        elif light > -0.45:
            col = C("white", 4)
        else:
            col = C("white", 2)
        px(img, x, y, col)

    # Crisp petal separation creases around the throat & golden stitched stamens
    px(img, 14, 19, C("white", 2))
    px(img, 17, 19, C("white", 2))
    px(img, 15, 22, C("white", 1))
    px(img, 16, 22, C("white", 1))

    # Golden lily stamens & pollen anthers emerging from throat
    px(img, 15, 20, C("foliage", 5))
    px(img, 15, 19, C("yellow", 3))
    px(img, 14, 18, C("yellow", 4))
    px(img, 16, 18, C("yellow", 4))
    px(img, 17, 19, C("yellow", 3))
    px(img, 14, 17, C("orange", 4))
    px(img, 16, 17, C("yellow", 5))
    px(img, 18, 18, C("orange", 4))

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-elven-petal-guest-bed (48x32)
# ---------------------------------------------------------------------------
def draw_crossed_ash_legs(
    img: Image.Image,
    x_left: int,
    x_right: int,
    y_top: int,
    y_bot: int,
    is_rear: bool,
) -> None:
    leg_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    seg_a = [(float(x_left), float(y_top)), (float(x_right), float(y_bot))]
    seg_b = [(float(x_right), float(y_top)), (float(x_left), float(y_bot))]

    for y in range(y_top - 1, y_bot + 2):
        for x in range(x_left - 2, x_right + 3):
            da, _, cxa, cya = dist_and_t_to_curve(x, y, seg_a)
            db, _, cxb, cyb = dist_and_t_to_curve(x, y, seg_b)
            rad = 1.35 if is_rear else 1.55
            if da <= rad or db <= rad:
                if is_rear:
                    col = C("cream", 1) if (y - cya < 0 or y - cyb < 0) else C("cedar", 1)
                else:
                    # Beam B crosses in front of Beam A
                    if db <= rad:
                        upper = (y - cyb) + (x - cxb) * 0.35 < -0.15
                        col = C("cream", 5) if upper else C("cream", 3)
                    else:
                        upper = (y - cya) - (x - cxa) * 0.35 < -0.15
                        col = C("cream", 4) if upper else C("cream", 2)
                leg_layer[(x, y)] = col

    apply_layer_with_outline(img, leg_layer, C("cedar", 0))
    if not is_rear:
        mx = (x_left + x_right) // 2
        my = (y_top + y_bot) // 2
        px(img, mx, my, C("yellow", 4))


def draw_iris_petal(
    img: Image.Image,
    spine_pts: list[tuple[float, float]],
    base_rad: float,
    cup_dir: tuple[float, float],
    vein_pts: list[tuple[int, int]],
) -> None:
    curve = sample_bezier(spine_pts, 45)
    petal_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d, t, cx, cy = dist_and_t_to_curve(x, y, curve)
            # Broad sculpted iris petal swelling mid-blade then tapering to a pointed tip
            rad = 0.5 + base_rad * math.sin(min(1.0, 0.12 + t * 0.88) * math.pi * 0.93)
            if d <= rad:
                # Top-left light combined with concave/convex petal curvature
                nx = (x - cx) / max(0.5, rad)
                ny = (y - cy) / max(0.5, rad)
                rim_light = -nx * 0.65 - ny * 0.75
                cup_val = nx * cup_dir[0] + ny * cup_dir[1]
                if rim_light > 0.52 and t > 0.35:
                    col = C("white", 3)
                elif rim_light > 0.15 or cup_val > 0.45:
                    col = C("navy", 5)
                elif rim_light > -0.25:
                    col = C("navy", 4)
                elif rim_light > -0.6:
                    col = C("navy", 3)
                else:
                    col = C("navy", 2)
                petal_layer[(x, y)] = col

    apply_layer_with_outline(img, petal_layer, C("navy", 0))
    for vx, vy in vein_pts:
        if (vx, vy) in petal_layer:
            px(img, vx, vy, C("yellow", 4))


def draw_petal_guest_bed() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under crossed ash legs
    fill_ellipse_shadow(img, 14.0, 29.0, 6.8, 1.7, C("pavement", 1), C("pavement", 0))
    fill_ellipse_shadow(img, 35.0, 29.0, 6.8, 1.7, C("pavement", 1), C("pavement", 0))
    rect_fill(img, 15, 28, 34, 29, C("pavement", 1))

    # 2. Rear 3/4 offset crossed ash legs (shifted +2px right, -3px up for 3/4 depth)
    draw_crossed_ash_legs(img, 11, 20, 19, 26, is_rear=True)
    draw_crossed_ash_legs(img, 32, 41, 19, 26, is_rear=True)

    # 3. Petal #1 (Rear/Upper tall iris petal rising behind the pillow and curving over its back)
    draw_iris_petal(
        img,
        [(11.0, 10.5), (8.2, 5.2), (10.5, 2.5), (15.0, 2.8)],
        base_rad=2.55,
        cup_dir=(-0.5, -0.7),
        vein_pts=[(10, 6), (11, 5), (12, 4)],
    )

    # 4. Front crossed ash legs & pale ash side bed rail
    draw_crossed_ash_legs(img, 9, 18, 22, 29, is_rear=False)
    draw_crossed_ash_legs(img, 30, 39, 22, 29, is_rear=False)

    # Pale ash wooden bed frame rail supporting the mattress
    rect_fill(img, 7, 20, 42, 22, C("cedar", 0))
    hline(img, 8, 41, 21, C("cream", 4))
    for rx in range(8, 42):
        if rx % 5 == 0:
            px(img, rx, 21, C("cream", 2))

    # 5. Narrow lilac guest mattress & coverlet in strict 3/4 top-down perspective
    # Top plane: y = 8..17 (10px tall ~ 38% of sprite height!)
    # Front draped face: y = 17..20 (4px vertical thickness)
    rect_fill(img, 8, 8, 41, 20, C("ink", 1))

    for y in range(9, 17):
        for x in range(9, 41):
            # Soft lilac coverlet top surface with subtle elven diamond weave & sleep creases
            if 16 <= x <= 19:
                # Folded-back pale lavender top sheet collar next to the pillow
                col = C("white", 5) if (x == 17 and y < 14) else C("white", 4)
                if x == 19:
                    col = C("white", 2)
            else:
                diag_fold = (x + y * 2) % 9 == 0
                weave = ((x + y) % 4 == 0) and ((x - y) % 2 == 0)
                if y == 9:
                    col = C("white", 3) if x < 33 else C("white", 2)
                elif y <= 12:
                    if diag_fold:
                        col = C("white", 3)
                    elif weave:
                        col = C("navy", 5)
                    else:
                        col = C("white", 2)
                else:
                    if diag_fold:
                        col = C("white", 1)
                    elif weave:
                        col = C("white", 2)
                    else:
                        col = C("navy", 5)
            px(img, x, y, col)

    # Rounded front mattress roll highlight (y=17) separating top plane from front overhang skirt
    for x in range(9, 41):
        if 16 <= x <= 18:
            px(img, x, 17, C("white", 5))
        elif x == 19:
            px(img, x, 17, C("white", 2))
        else:
            px(img, x, 17, C("white", 3) if x < 34 else C("white", 2))

    # Shaded front vertical lilac quilt overhang (y=18..19) + embroidered orchid hem detail
    for x in range(9, 41):
        if 16 <= x <= 18:
            px(img, x, 18, C("white", 3))
            px(img, x, 19, C("white", 1))
        elif x == 19:
            px(img, x, 18, C("white", 0))
            px(img, x, 19, C("pavement", 2))
        else:
            px(img, x, 18, C("navy", 4) if x % 6 != 0 else C("white", 1))
            # Delicate orchid-lilac elven trim motif along the bottom skirt edge
            px(img, x, 19, C("pink", 4) if x % 4 == 2 else C("pavement", 2))

    # 6. Plump cream-white silk pillow nestled at the left head of the mattress (3/4 top + front puff)
    pillow_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(8, 18):
        for x in range(7, 17):
            nx = (x - 12.0) / 4.8
            ny = (y - 12.6) / 4.4
            # Superellipse cushion shape
            if abs(nx) ** 2.6 + abs(ny) ** 2.6 <= 1.0:
                if y <= 10:
                    col = C("white", 6)
                elif y <= 13:
                    col = C("white", 6) if x <= 13 else C("white", 5)
                elif y == 14:
                    col = C("white", 4)
                else:
                    col = C("white", 2)
                pillow_layer[(x, y)] = col

    apply_layer_with_outline(img, pillow_layer, C("white", 0))
    # Soft pillow dimple crease
    px(img, 11, 12, C("white", 4))
    px(img, 12, 12, C("white", 4))
    px(img, 13, 13, C("white", 3))

    # 7. Petal #2 (Center-left tall iris petal sweeping up & inward to cup the head of the pillow)
    draw_iris_petal(
        img,
        [(8.2, 17.5), (3.5, 13.0), (2.8, 7.5), (6.5, 4.2)],
        base_rad=2.65,
        cup_dir=(-0.7, -0.5),
        vein_pts=[(5, 11), (5, 10), (5, 9), (6, 8)],
    )

    # 8. Petal #3 (Front-left tall iris petal curving upward in foreground to cup the pillow front)
    draw_iris_petal(
        img,
        [(7.8, 21.0), (6.5, 17.0), (8.6, 13.8), (12.8, 12.2)],
        base_rad=2.45,
        cup_dir=(-0.6, -0.6),
        vein_pts=[(8, 17), (9, 15), (10, 14)],
    )

    # 9. Low pointed footboard in pale ash wood at the right end (3/4 top bevel + carved outer face)
    # Rises to a crisp low pointed peak at y=6 (distinctly lower than the y=2..4 tall iris petals)
    fb_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(40, 46):
        for y in range(6, 23):
            # Low pointed gothic/leaf arch crest profile across x and y
            # Left bevel strip x=40..41, outer carved face x=42..45
            # Peak centered along y: footboard spans back-to-front y_arch_top..22
            # Give the top crest a crisp pointed arch peaking at x=42..43, y=6
            dx_peak = abs(x - 42.3)
            y_crest = int(round(6.0 + dx_peak * 1.35))
            if y >= y_crest and y <= 22:
                if x <= 41:
                    # Top-left 3/4 lit wooden bevel thickness facing the mattress
                    col = C("cream", 5) if y <= y_crest + 3 else C("cream", 4)
                else:
                    # Shaded right outer panel of the pointed footboard
                    if y <= y_crest + 1:
                        col = C("cream", 4)
                    elif x == 43 and 11 <= y <= 17:
                        # Subtle carved vertical iris-leaf relief inset
                        col = C("cream", 1) if y >= 15 else C("cream", 2)
                    elif y < 15:
                        col = C("cream", 3)
                    else:
                        col = C("cream", 2)
                fb_layer[(x, y)] = col

    apply_layer_with_outline(img, fb_layer, C("cedar", 0))
    # Highlight the pointed apex bevel of the footboard
    px(img, 42, 7, C("cream", 5))
    px(img, 41, 8, C("cream", 5))

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-elven-swan-neck-pitcher (32x32)
# ---------------------------------------------------------------------------
def draw_swan_neck_pitcher() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Floor contact shadow under the flared silver foot
    fill_ellipse_shadow(img, 14.8, 28.8, 7.6, 1.9, C("asphalt", 1), C("asphalt", 0))

    # 2. Thick vine handle looping clear of the right side (drawn with clear open loop window x=22..25)
    vine_curve = sample_bezier(
        [(18.5, 6.8), (24.5, 4.2), (29.2, 7.5), (29.5, 14.2), (27.8, 20.0), (20.2, 21.0)],
        80,
    )
    vine_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(3, 24):
        for x in range(18, 31):
            d, t, cx, cy = dist_and_t_to_curve(x, y, vine_curve)
            rad = 1.72
            if d <= rad:
                # Helical twisted vine ridges + top-left metallic silver lighting
                light = -(x - cx) * 0.65 - (y - cy) * 0.75
                twist = math.sin(t * 26.0 + (y - cy) * 1.4)
                if twist < -0.58:
                    col = C("steel", 2)
                elif light > 0.38:
                    col = C("coolwhite", 5)
                elif light > -0.15:
                    col = C("coolwhite", 3)
                elif light > -0.65:
                    col = C("steel", 4)
                else:
                    col = C("steel", 2)
                vine_layer[(x, y)] = col

    apply_layer_with_outline(img, vine_layer, C("steel", 0))

    # Two sculpted elven vine leaves sprouting off the outer loop of the vine handle
    upper_leaf = [(28, 5), (29, 5), (30, 5), (28, 6), (29, 6), (30, 6), (29, 4)]
    for lx, ly in upper_leaf:
        px(img, lx, ly, C("midori", 0))
    px(img, 29, 5, C("midori", 6))
    px(img, 28, 6, C("midori", 4))

    lower_leaf = [(28, 15), (29, 15), (30, 15), (28, 16), (29, 16), (30, 16), (29, 17)]
    for lx, ly in lower_leaf:
        px(img, lx, ly, C("midori", 0))
    px(img, 29, 15, C("midori", 5))
    px(img, 29, 16, C("midori", 3))

    # 3. Flared 3/4 elliptical silver foot (y = 24..29, x = 8..21)
    foot_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(24, 30):
        for x in range(8, 22):
            nx = (x - 14.5) / 6.6
            ny = (y - 26.9) / 2.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                if y <= 26:
                    # Sloped 3/4 top disc plane of the flared foot
                    if nx < -0.35:
                        col = C("coolwhite", 5)
                    elif nx < 0.15:
                        col = C("coolwhite", 3)
                    elif nx < 0.55:
                        col = C("steel", 5)
                    else:
                        col = C("steel", 3)
                else:
                    # Front curved vertical rim of foot
                    if nx < -0.25:
                        col = C("coolwhite", 3)
                    elif nx < 0.3:
                        col = C("steel", 4)
                    else:
                        col = C("steel", 2)
                foot_layer[(x, y)] = col

    apply_layer_with_outline(img, foot_layer, C("steel", 0))

    # 4. Main floor-sized silver pitcher body & sweeping left swan-neck pouring lip
    # Profile table per scanline y: (center_x, half_width) for neck, bulbous shoulder dome, tapered belly
    profile: dict[int, tuple[float, float]] = {
        7: (14.5, 4.5),
        8: (14.4, 4.1),
        9: (14.5, 3.7),
        10: (14.5, 3.6),
        11: (14.5, 4.1),
        12: (14.5, 5.4),
        13: (14.5, 6.5),
        14: (14.5, 7.1),
        15: (14.5, 7.4),
        16: (14.5, 7.4),
        17: (14.5, 7.1),
        18: (14.5, 6.6),
        19: (14.5, 6.0),
        20: (14.5, 5.3),
        21: (14.5, 4.5),
        22: (14.5, 3.8),
        23: (14.5, 3.3),
        24: (14.5, 3.5),
        25: (14.5, 4.0),
    }

    # Long swan-neck pouring lip sweeping left from throat (13.5, 9.5) up-left to (2.5, 4.2)
    spout_under = sample_bezier([(13.5, 10.5), (9.2, 8.8), (5.5, 6.6), (2.4, 4.2)], 50)

    body_layer: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(2, 26):
        for x in range(2, 23):
            in_rot = False
            nx = 0.0
            if y in profile:
                cx_p, rw = profile[y]
                if abs(x - cx_p) <= rw:
                    in_rot = True
                    nx = (x - cx_p) / rw

            # Check open 3/4 top mouth & sweeping left swan-neck pouring trough
            # Teardrop 3/4 mouth ellipse from x=2.4..19.2 centered around y_mid(x)
            in_mouth_outer = False
            if 2 <= x <= 19:
                # Centerline of open mouth sweeps up-left toward (2, 4)
                t_x = max(0.0, min(1.0, (x - 2.4) / 16.6))
                y_mouth_c = 4.2 + 2.1 * (t_x ** 0.75)
                ry_mouth = 0.75 + 2.55 * math.sin(t_x * math.pi * 0.86)
                if abs(y - y_mouth_c) <= ry_mouth + 0.85:
                    in_mouth_outer = True

            ds, ts, cxs, cys = dist_and_t_to_curve(x, y, spout_under)
            rad_s = 1.05 + 1.45 * (1.0 - ts)
            in_spout_neck = ds <= rad_s

            if in_rot or in_mouth_outer or in_spout_neck:
                # Shade gleaming elven silver with strong 3/4 upward shoulder dome & cylindrical fluting
                if not in_rot:
                    # Underside / outer wall of sweeping swan-neck spout
                    col = C("coolwhite", 5) if y <= cys else C("steel", 4)
                else:
                    # Downward-curving 3/4 perspective collar & shoulder bands
                    curve_drop = int(round(1.6 * (1.0 - nx * nx)))
                    y_collar = 10 + curve_drop
                    y_shoulder_band = 16 + curve_drop

                    if y == y_collar:
                        col = C("coolwhite", 5) if nx < 0.25 else C("steel", 3)
                    elif y == y_shoulder_band:
                        col = C("steel", 2) if nx > -0.2 else C("steel", 4)
                    elif y == y_shoulder_band + 1 and nx < 0.35:
                        col = C("coolwhite", 5)
                    elif 12 <= y <= y_shoulder_band - 1:
                        # Broad 3/4 upward-facing bulbous silver shoulder dome
                        d_spec = math.hypot((x - 11.2) / 2.6, (y - 14.0) / 1.8)
                        if d_spec <= 1.0:
                            col = C("coolwhite", 5)
                        elif nx < -0.15:
                            col = C("coolwhite", 4)
                        elif nx < 0.30:
                            col = C("coolwhite", 3)
                        elif nx < 0.65:
                            col = C("steel", 5)
                        else:
                            col = C("steel", 2)
                    else:
                        # Lower tapered belly & neck with vertical silver fluting + right rim bounce light
                        flute = (int(round((nx + 1.0) * 4.5)) % 2 == 0) and (17 <= y <= 22)
                        if nx < -0.55:
                            col = C("coolwhite", 3)
                        elif nx < -0.15:
                            col = C("coolwhite", 5) if not flute else C("coolwhite", 4)
                        elif nx < 0.25:
                            col = C("coolwhite", 2) if not flute else C("steel", 5)
                        elif nx < 0.58:
                            col = C("steel", 3) if not flute else C("steel", 4)
                        elif nx < 0.82:
                            col = C("steel", 1)  # Deep metallic core shadow
                        else:
                            col = C("steel", 4)  # Reflected bounce highlight on right contour
                body_layer[(x, y)] = col

    apply_layer_with_outline(img, body_layer, C("steel", 0))

    # 5. Carve & rim the open 3/4 top elliptical mouth and left-sweeping pouring channel
    # So the viewer looks distinctly down into the concave silver interior
    for x in range(3, 19):
        t_x = max(0.0, min(1.0, (x - 2.4) / 16.6))
        y_mouth_c = 4.2 + 2.1 * (t_x ** 0.75)
        ry_in = 0.25 + 1.75 * math.sin(t_x * math.pi * 0.86)
        y_top_rim = int(round(y_mouth_c - ry_in - 0.7))
        y_bot_rim = int(round(y_mouth_c + ry_in + 0.7))

        # Concave recessed dark silver interior visible from 3/4 above
        for y in range(y_top_rim + 1, y_bot_rim):
            if 3 <= y <= 8:
                # Left/back interior wall is in shadow; far right inner wall catches top-left light
                if x < 11:
                    in_col = C("steel", 1)
                elif x < 15:
                    in_col = C("steel", 2)
                else:
                    in_col = C("steel", 4)
                px(img, x, y, in_col)

        # Gleaming silver top rim lip framing the 3/4 opening
        if y_top_rim >= 2:
            px(img, x, y_top_rim, C("steel", 0))
            if y_top_rim + 1 <= y_bot_rim:
                px(img, x, y_top_rim + 1, C("coolwhite", 4) if x < 15 else C("coolwhite", 3))
        px(img, x, y_bot_rim, C("coolwhite", 5) if x < 15 else C("coolwhite", 3))

    # Sharp swan-beak pouring tip highlight at far left (x=2..4, y=4..5)
    px(img, 2, 4, C("steel", 0))
    px(img, 3, 4, C("coolwhite", 5))
    px(img, 4, 5, C("coolwhite", 5))
    px(img, 3, 5, C("steel", 0))

    # Sculpted vine leaf clasp where the lower vine handle meets the pitcher body
    px(img, 20, 20, C("midori", 6))
    px(img, 21, 20, C("midori", 4))
    px(img, 20, 21, C("midori", 3))
    px(img, 19, 21, C("midori", 0))

    return img


# ---------------------------------------------------------------------------
# Strict Palette & Binary Alpha Validation + CLI Runner
# ---------------------------------------------------------------------------
def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-elven-lily-needlework-hoop", (32, 48), draw_lily_needlework_hoop()),
        ("fa-elven-petal-guest-bed", (48, 32), draw_petal_guest_bed()),
        ("fa-elven-swan-neck-pitcher", (32, 32), draw_swan_neck_pitcher()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()