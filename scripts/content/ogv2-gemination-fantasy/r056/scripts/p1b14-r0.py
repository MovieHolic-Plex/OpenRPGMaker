import math
import os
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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def apply_outlined_mask(
    canvas: Image.Image,
    mask: Image.Image,
    shade_fn,
    outline_col: tuple[int, int, int, int],
) -> None:
    w, h = canvas.size
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x, y)) == 0:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or mask.getpixel((nx, ny)) == 0:
                    is_edge = True
                    break
            if is_edge:
                canvas.putpixel((x, y), outline_col)
            else:
                canvas.putpixel((x, y), shade_fn(x, y))


def cast_occlusion_shadow(
    canvas: Image.Image,
    mask: Image.Image,
    dx: int,
    dy: int,
    darken_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]],
) -> None:
    w, h = canvas.size
    for y in range(h):
        for x in range(w):
            if mask.getpixel((x, y)) == 0:
                continue
            tx, ty = x + dx, y + dy
            if 0 <= tx < w and 0 <= ty < h and mask.getpixel((tx, ty)) == 0:
                cur = canvas.getpixel((tx, ty))
                if cur[3] == 255 and cur in darken_map:
                    canvas.putpixel((tx, ty), darken_map[cur])


def draw_leek_blade(
    canvas: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    w0: float,
    w1: float,
    w2: float,
    darken_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]],
) -> None:
    w, h = canvas.size
    teal = PAL["teal"]
    midori = PAL["midori"]

    samples = []
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tlen, tx / tlen
        if nx * (-0.6) + ny * (-0.8) < 0.0:
            nx, ny = -nx, -ny
        if t < 0.48:
            s = t / 0.48
            hw = w0 + (w1 - w0) * math.sin(s * math.pi * 0.5)
        else:
            s = (t - 0.48) / 0.52
            hw = w1 * (1.0 - (s ** 1.35)) + w2 * (s ** 1.35)
        samples.append((t, bx, by, nx, ny, hw))

    mask = Image.new("L", (w, h), 0)
    best_t: dict[tuple[int, int], float] = {}
    best_u: dict[tuple[int, int], float] = {}

    for py in range(1, h - 1):
        for px in range(1, w - 1):
            min_d2 = 1e9
            chosen = None
            for t, bx, by, nx, ny, hw in samples:
                d2 = (px - bx) ** 2 + (py - by) ** 2
                if d2 < min_d2:
                    min_d2 = d2
                    chosen = (t, bx, by, nx, ny, hw)
            if chosen is not None:
                t, bx, by, nx, ny, hw = chosen
                if min_d2 <= hw * hw:
                    mask.putpixel((px, py), 255)
                    best_t[(px, py)] = t
                    u = ((px - bx) * nx + (py - by) * ny) / max(hw, 0.45)
                    best_u[(px, py)] = max(-1.0, min(1.0, u))

    # Remove 1-neighbor mid-curve rasterization spurs while keeping sharp tips
    to_clear = []
    for (px, py), t in best_t.items():
        if 0.14 < t < 0.80:
            nb = sum(
                1
                for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1))
                if 0 <= nx < w and 0 <= ny < h and mask.getpixel((nx, ny)) > 0
            )
            if nb <= 1:
                to_clear.append((px, py))
    for px, py in to_clear:
        mask.putpixel((px, py), 0)

    cast_occlusion_shadow(canvas, mask, 0, 1, darken_map)
    cast_occlusion_shadow(canvas, mask, 1, 1, darken_map)

    def shade_leaf(x: int, y: int) -> tuple[int, int, int, int]:
        t = best_t.get((x, y), 0.5)
        u = best_u.get((x, y), 0.0)
        if t < 0.11:
            if u > 0.15:
                return midori[7]
            if u > -0.25:
                return midori[6]
            return midori[4]
        if t < 0.20:
            if u > 0.20:
                return teal[4]
            if u > -0.20:
                return midori[5]
            return teal[2]
        # Central flat-leaf V-fold crease
        if 0.22 <= t <= 0.76 and abs(u + 0.04) < 0.15:
            return teal[2]
        # Broad sunlit 3/4 top plane
        if u >= 0.10:
            if u > 0.46 and 0.28 <= t <= 0.70:
                return teal[5]
            return teal[4] if t <= 0.82 else teal[3]
        # Lower/right face
        if u < -0.52 or t > 0.84:
            return teal[1]
        if u < -0.18:
            return teal[2]
        return teal[3]

    apply_outlined_mask(canvas, mask, shade_leaf, teal[0])


def draw_leek_white_base(
    canvas: Image.Image,
    x_left: int,
    x_right: int,
    y_top: int,
    y_bot: int,
    tilt_dx: float = 0.0,
) -> None:
    w, h = canvas.size
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    midori = PAL["midori"]

    mask = Image.new("L", (w, h), 0)
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / span_y
        shift = int(round(tilt_dx * (1.0 - ty)))
        swell = 1 if 0.55 <= ty <= 0.86 else 0
        xl = x_left + shift
        xr = x_right + shift + swell
        if y == y_bot:
            xl += 1
            xr -= 1
        for x in range(xl, xr + 1):
            if 0 <= x < w and 0 <= y < h:
                mask.putpixel((x, y), 255)

    def shade_stalk(x: int, y: int) -> tuple[int, int, int, int]:
        ty = (y - y_top) / span_y
        shift = int(round(tilt_dx * (1.0 - ty)))
        xl = x_left + shift
        xr = x_right + shift + (1 if 0.55 <= ty <= 0.86 else 0)
        ux = (x - xl) / max(1.0, float(xr - xl))
        # V-collar transition at top of exposed white stalk
        v_depth = abs(ux - 0.45) * 0.22
        if ty < 0.14 + v_depth:
            return midori[7] if ux < 0.55 else midori[5]
        # Diagonal overlapping leaf-sheath seam
        if abs((ty - 0.48) - (ux - 0.35) * 0.28) < 0.07:
            return white[3] if ux < 0.6 else cwhite[2]
        if ux < 0.24:
            return white[5]
        if ux < 0.48:
            return white[6]
        if ux < 0.68:
            return white[5] if ty < 0.72 else white[4]
        if ux < 0.84:
            return white[3]
        return cwhite[2]

    apply_outlined_mask(canvas, mask, shade_stalk, cwhite[0])
    # Open top collar into blades above so stalk flows seamlessly into fan
    for x in range(x_left + int(round(tilt_dx)) + 1, x_right + int(round(tilt_dx))):
        put_px(canvas, x, y_top, midori[7] if x < (x_left + x_right) // 2 + 1 else midori[5])


def draw_wild_leek_fan() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    ink = PAL["ink"]
    teal = PAL["teal"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    midori = PAL["midori"]

    darken_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {
        teal[5]: teal[3],
        teal[4]: teal[2],
        teal[3]: teal[1],
        teal[2]: teal[0],
        teal[1]: teal[0],
        midori[7]: midori[4],
        midori[6]: midori[3],
        midori[5]: midori[2],
        white[6]: white[3],
        white[5]: white[2],
        white[4]: cwhite[2],
        white[3]: cwhite[1],
        cwhite[2]: cwhite[0],
    }

    # Opaque 3/4 ground contact shadow & disturbed soil around both bases
    draw.ellipse([5, 25, 26, 30], fill=soil[0])
    draw.ellipse([7, 26, 25, 30], fill=ink[0])
    draw.ellipse([6, 24, 16, 28], fill=soil[1])
    draw.ellipse([15, 26, 26, 30], fill=soil[1])
    hline(img, 7, 11, 25, soil[3])
    hline(img, 8, 10, 24, soil[4])
    hline(img, 12, 15, 26, soil[2])
    hline(img, 16, 20, 27, soil[3])
    hline(img, 21, 24, 28, soil[2])

    # Taller back fan: exposed white base (x=9..15, y=18..27) + 5 broad flat blue-green blades
    draw_leek_white_base(img, 9, 14, 18, 27, tilt_dx=0.0)

    # Fine pale root whiskers at taller base foot
    put_px(img, 9, 27, cream[3])
    put_px(img, 8, 28, cream[2])
    put_px(img, 12, 28, white[3])
    put_px(img, 15, 27, cream[2])

    # Taller fan blades (back-to-front order)
    draw_leek_blade(img, (11.0, 18.0), (5.0, 11.0), (1.5, 15.0), 1.6, 2.2, 0.55, darken_map)
    draw_leek_blade(img, (14.0, 18.0), (22.0, 8.0), (28.5, 12.0), 1.6, 2.2, 0.55, darken_map)
    draw_leek_blade(img, (11.5, 17.5), (6.0, 3.0), (2.0, 7.2), 1.75, 2.45, 0.6, darken_map)
    draw_leek_blade(img, (13.5, 17.5), (20.2, 2.6), (26.2, 6.8), 1.75, 2.45, 0.6, darken_map)
    draw_leek_blade(img, (12.5, 17.8), (12.0, 4.0), (15.8, 1.8), 1.85, 2.55, 0.7, darken_map)

    # Re-establish crisp white collar overlap onto base of taller blades
    hline(img, 10, 12, 19, white[5])
    put_px(img, 11, 19, white[6])
    hline(img, 13, 14, 19, white[3])

    # Shorter front fan: exposed white base (x=17..23, y=21..29) + low crossing blades
    draw_leek_white_base(img, 18, 23, 21, 29, tilt_dx=-1.0)

    # Fine rootlets & soil crumbs tucking the shorter front base in
    put_px(img, 18, 29, cream[3])
    put_px(img, 21, 30, white[2])
    put_px(img, 23, 29, cream[2])
    put_px(img, 16, 28, soil[3])
    put_px(img, 17, 29, soil[2])
    put_px(img, 24, 28, soil[2])
    put_px(img, 25, 29, soil[0])

    # Shorter fan blades: crossing low in front of the taller fan (y=10..21)
    draw_leek_blade(img, (21.2, 21.5), (26.2, 16.5), (30.0, 20.5), 1.5, 2.05, 0.55, darken_map)
    draw_leek_blade(img, (18.5, 21.5), (11.0, 14.2), (4.0, 18.2), 1.65, 2.35, 0.55, darken_map)
    draw_leek_blade(img, (19.3, 21.2), (14.2, 10.6), (9.2, 13.0), 1.65, 2.25, 0.6, darken_map)
    draw_leek_blade(img, (20.4, 21.2), (25.0, 11.4), (29.5, 14.8), 1.65, 2.25, 0.6, darken_map)

    # Clean sheath highlight on shorter fan collar
    put_px(img, 18, 22, white[6])
    put_px(img, 19, 22, white[5])
    put_px(img, 20, 22, midori[7])
    put_px(img, 21, 22, white[3])

    return img


def interp_polyline_y(pts: list[tuple[float, float]], x: float) -> float:
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if x0 <= x <= x1:
            if x1 == x0:
                return y0
            t = (x - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return pts[-1][1]


def draw_bent_slate_fin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    tile = PAL["tile"]
    cwhite = PAL["coolwhite"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # Back upturned soil rim behind the emerging slate slab
    back_soil_mask = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(back_soil_mask).polygon(
        [(2, 25), (5, 21), (24, 21), (27, 25), (25, 27), (3, 27)], fill=255
    )
    apply_outlined_mask(
        img,
        back_soil_mask,
        lambda x, y: soil[4] if x < 9 else (soil[3] if x < 17 else soil[2]),
        soil[0],
    )

    # Bent blue-slate fin silhouette: broad foot, steep bent left brow, long swept-back crest
    rock_poly = [
        (5, 24),
        (4, 18),
        (4, 14),
        (7, 9),
        (13, 5),
        (21, 3),
        (28, 2),
        (30, 4),
        (28, 8),
        (25, 13),
        (23, 18),
        (23, 24),
        (19, 26),
        (13, 27),
        (8, 26),
    ]
    rock_mask = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(rock_mask).polygon(rock_poly, fill=255)

    # 3/4 top-plane front ridge line (top plane occupies ~32% of fin height)
    crest_pts = [(4.0, 16.5), (8.0, 14.2), (14.0, 11.2), (21.0, 9.0), (29.0, 4.2)]

    # Pale chipped face mask near the broad foot
    chip_mask = Image.new("L", (32, 32), 0)
    ImageDraw.Draw(chip_mask).polygon(
        [(7, 23), (8, 19), (12, 18), (15, 20), (14, 24), (9, 24)], fill=255
    )

    def shade_slate(x: int, y: int) -> tuple[int, int, int, int]:
        cy = interp_polyline_y(crest_pts, float(x))

        # Pale chipped face near broad foot
        if chip_mask.getpixel((x, y)) > 0:
            if x + y <= 29:
                return cwhite[5]
            if x + y <= 33:
                return cwhite[4]
            if y >= 23 or x >= 14:
                return cwhite[3]
            return tile[6]

        # Recessed step shadow ledge immediately bordering top/left of the pale chip
        if 7 <= x <= 15 and 17 <= y <= 22:
            if (y + 1 < 32 and chip_mask.getpixel((x, y + 1)) > 0) or (
                x + 1 < 32 and chip_mask.getpixel((x + 1, y)) > 0
            ):
                return tile[0] if x <= 12 else tile[1]

        # Broad 3/4 top plane & swept-back crest bevel
        if y <= cy:
            if cy - y <= 1.25:
                return tile[6] if x <= 23 else tile[5]
            # Laminar cleavage steps along top plane parallel to sweep
            step1 = (y - 12.0) + 0.45 * (x - 7.0)
            step2 = (y - 10.5) + 0.45 * (x - 14.0)
            if (7 <= x <= 20 and abs(step1) < 0.48) or (14 <= x <= 26 and abs(step2) < 0.48):
                return tile[3]
            if x <= 16:
                return tile[5]
            if x <= 24:
                return tile[4] if y < cy - 2.2 else tile[5]
            return tile[4]

        # Sharp contrast lip directly under the swept-back crest ridge
        if y <= cy + 1.25:
            return tile[2] if x <= 15 else tile[1]

        # Steep front cliff face with angled slate foliation strata
        strata = x * 0.78 + y * 0.52
        crack1 = abs((x - 12.0) + 0.42 * (y - 23.0)) < 0.46 and 13 <= y <= 24
        crack2 = abs((x - 17.2) + 0.42 * (y - 24.0)) < 0.46 and 11 <= y <= 25
        crack3 = abs((x - 21.0) + 0.42 * (y - 23.0)) < 0.46 and 9 <= y <= 24
        if crack1 or crack2 or crack3:
            return tile[1] if x < 19 else tile[0]

        if x >= 22 or (x >= 19 and y >= 18):
            return tile[1] if (x + y) % 5 != 0 else tile[0]
        if x <= 10:
            return tile[4] if y <= 18 and int(strata) % 4 == 0 else tile[3]
        if x <= 16:
            return tile[3] if int(strata) % 3 != 0 else tile[2]
        return tile[2] if int(strata) % 4 != 0 else tile[1]

    apply_outlined_mask(img, rock_mask, shade_slate, tile[0])

    # Extra crisp cleavage accents on pale chipped facet & swept crest
    put_px(img, 9, 19, cwhite[5])
    put_px(img, 10, 19, cwhite[5])
    put_px(img, 11, 21, cwhite[3])
    put_px(img, 12, 21, cwhite[2])
    put_px(img, 28, 3, tile[5])
    put_px(img, 29, 4, tile[4])

    # Front displaced broken soil clods & right-side overhang contact shadow
    draw.ellipse([16, 25, 29, 30], fill=soil[0])
    draw.ellipse([18, 26, 28, 30], fill=ink[0])

    front_soil_mask = Image.new("L", (32, 32), 0)
    fdraw = ImageDraw.Draw(front_soil_mask)
    # Left upturned clod where fin bursts out
    fdraw.polygon([(2, 26), (4, 23), (8, 24), (9, 26), (16, 26), (18, 24), (24, 24), (27, 27), (23, 30), (5, 29)], fill=255)

    def shade_front_soil(x: int, y: int) -> tuple[int, int, int, int]:
        if x >= 21:
            return soil[1] if y <= 26 else soil[0]
        if x <= 8:
            if y <= 25:
                return soil[5] if x <= 6 else soil[4]
            return soil[3] if y <= 27 else soil[2]
        if 9 <= x <= 15:
            return soil[3] if y == 27 and x <= 13 else (soil[2] if y <= 28 else soil[1])
        return soil[3] if y <= 26 else (soil[2] if y <= 28 else soil[1])

    apply_outlined_mask(img, front_soil_mask, shade_front_soil, soil[0])

    # Internal clod definitions & tiny fallen pale slate chips on the dirt
    put_px(img, 8, 25, soil[1])
    put_px(img, 9, 26, soil[0])
    put_px(img, 17, 25, soil[0])
    put_px(img, 19, 25, soil[4])
    put_px(img, 20, 25, soil[3])
    # Fallen pale slate splinters below the chipped face
    put_px(img, 7, 27, cwhite[4])
    put_px(img, 7, 28, tile[0])
    put_px(img, 14, 28, tile[6])
    put_px(img, 15, 28, tile[5])
    put_px(img, 15, 29, tile[0])

    return img


def stamp_apricot(
    img: Image.Image,
    x0: int,
    y0: int,
    cleft_col: int = 3,
) -> None:
    orange = PAL["orange"]
    # 6x6 plump apricot with 1px orange[0] outline, 3/4 top-left dome highlight, and suture cleft
    for dy in range(6):
        for dx in range(6):
            if (dx in (0, 5)) and (dy in (0, 5)):
                continue
            x, y = x0 + dx, y0 + dy
            if dy == 0 or dy == 5 or dx == 0 or dx == 5:
                put_px(img, x, y, orange[0])
                continue
            # 4x4 interior sculpting
            if dy == 1:
                if dx == cleft_col:
                    col = orange[2]
                elif dx < cleft_col:
                    col = orange[5]
                else:
                    col = orange[4]
            elif dy == 2:
                if dx == cleft_col:
                    col = orange[2]
                elif dx == 1:
                    col = orange[5]
                elif dx == 2:
                    col = orange[4]
                else:
                    col = orange[3]
            elif dy == 3:
                if dx == 1:
                    col = orange[4]
                elif dx in (2, 3):
                    col = orange[3]
                else:
                    col = orange[2]
            else:
                if dx == 1:
                    col = orange[3]
                elif dx == 2:
                    col = orange[2]
                else:
                    col = orange[1]
            put_px(img, x, y, col)


def draw_wild_apricot_limb() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    soil = PAL["soil"]
    ink = PAL["ink"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]

    # 1. Soil strip & opaque contact shadow along ground (y=12..14, leaving y=11 air gap under fork)
    hline(img, 2, 28, 13, soil[1])
    hline(img, 3, 27, 14, soil[0])
    hline(img, 3, 26, 12, soil[2])
    # Warm sunlit soil clods visible beneath the elevated fork (x=10..18) and around ends
    for sx in (3, 4, 10, 11, 12, 16, 17, 23, 24):
        put_px(img, sx, 12, soil[3])
    for sx in (11, 15, 23):
        put_px(img, sx, 12, soil[4])
    # Contact shadows under left trunk (x=4..9), suspended apricots (x=12..17), and right prop foot (x=19..22)
    hline(img, 4, 9, 13, ink[0])
    hline(img, 12, 17, 13, soil[0])
    hline(img, 13, 16, 14, ink[0])
    hline(img, 19, 22, 13, ink[0])
    put_px(img, 2, 13, soil[0])
    put_px(img, 28, 13, soil[0])

    # 2. Upper/back fork tine of the fallen branch (behind the 3 apricots)
    back_tine_mask = Image.new("L", (32, 16), 0)
    ImageDraw.Draw(back_tine_mask).polygon(
        [(8, 8), (10, 5), (16, 4), (24, 5), (24, 7), (16, 6), (10, 7), (8, 9)], fill=255
    )
    apply_outlined_mask(
        img,
        back_tine_mask,
        lambda x, y: wood[5] if y <= 5 else wood[3],
        wood[0],
    )

    # Back-upper leaf of the right-end leaf tuft (x=22..27, y=2..5)
    hline(img, 24, 26, 2, foliage[0])
    put_px(img, 23, 3, foliage[0])
    put_px(img, 24, 3, foliage[6])
    put_px(img, 25, 3, foliage[5])
    put_px(img, 26, 3, foliage[4])
    put_px(img, 27, 3, foliage[0])
    put_px(img, 22, 4, foliage[0])
    put_px(img, 23, 4, foliage[5])
    put_px(img, 24, 4, foliage[4])
    put_px(img, 25, 4, foliage[3])
    put_px(img, 26, 4, foliage[0])
    hline(img, 22, 25, 5, foliage[0])
    put_px(img, 23, 5, foliage[3])
    put_px(img, 24, 5, foliage[2])

    # 3. Back pair of plump orange apricots propped high on the fork (y=1..6)
    stamp_apricot(img, 9, 1, cleft_col=3)   # Apricot 1 (back-left)
    stamp_apricot(img, 16, 1, cleft_col=2)  # Apricot 2 (back-right)

    # 4. Main fallen trunk, front fork cradle bar, and right prop leg
    #    Note: center cradle spans y=8..10 at x=10..18 so y=11 remains an open gap above y=12 soil!
    front_limb_mask = Image.new("L", (32, 16), 0)
    ImageDraw.Draw(front_limb_mask).polygon(
        [
            (5, 8),
            (9, 7),
            (12, 8),
            (19, 8),
            (24, 6),
            (24, 8),
            (21, 9),
            (22, 12),
            (19, 12),
            (18, 10),
            (10, 10),
            (9, 12),
            (5, 12),
        ],
        fill=255,
    )

    def shade_bark(x: int, y: int) -> tuple[int, int, int, int]:
        if x <= 9:
            if y <= 8:
                return wood[6] if x in (6, 7) else wood[5]
            if y == 9:
                return wood[4]
            if y == 10:
                return wood[3]
            return wood[2]
        if 10 <= x <= 18:
            return wood[5] if y <= 8 else wood[4]
        if y <= 8:
            return wood[5]
        return wood[3] if y <= 10 else wood[2]

    apply_outlined_mask(img, front_limb_mask, shade_bark, wood[0])
    # Ensure thin bridge core at y=9 across x=10..18 and twig at x=21..23 read as rich lit wood
    for bx in range(9, 19):
        put_px(img, bx, 9, wood[5] if bx % 3 != 0 else wood[4])
    put_px(img, 19, 9, wood[4])
    put_px(img, 20, 9, wood[3])
    put_px(img, 20, 10, wood[3])
    put_px(img, 20, 11, wood[2])
    put_px(img, 21, 8, wood[4])
    put_px(img, 22, 7, wood[5])
    put_px(img, 23, 7, wood[4])

    # 5. Pale split wood at the left broken end (x=1..6, y=7..12)
    hline(img, 3, 5, 7, cream[0])
    # Upper jagged pale wood splinter
    put_px(img, 1, 8, cream[0])
    put_px(img, 2, 8, cream[6])
    put_px(img, 3, 8, cream[6])
    put_px(img, 4, 8, cream[5])
    put_px(img, 5, 8, cream[5])
    put_px(img, 6, 8, wood[4])
    # Inner split heartwood grain
    put_px(img, 2, 9, cream[0])
    put_px(img, 3, 9, cream[5])
    put_px(img, 4, 9, cream[4])
    put_px(img, 5, 9, cream[5])
    put_px(img, 6, 9, cream[3])
    put_px(img, 7, 9, wood[2])
    # Lower jagged pale wood splinter
    put_px(img, 1, 10, cream[0])
    put_px(img, 2, 10, cream[5])
    put_px(img, 3, 10, cream[4])
    put_px(img, 4, 10, cream[3])
    put_px(img, 5, 10, cream[2])
    put_px(img, 6, 10, wood[2])
    # Shaded underside of split wood
    put_px(img, 2, 11, cream[0])
    put_px(img, 3, 11, cream[2])
    put_px(img, 4, 11, cream[2])
    put_px(img, 5, 11, cream[1])
    put_px(img, 6, 11, wood[1])
    hline(img, 3, 5, 12, cream[0])

    # 6. Third plump orange apricot nestled in front-center of the fork (x=12..17, y=3..8)
    stamp_apricot(img, 12, 3, cleft_col=3)
    # Front fork bark lip slightly cradling Apricot 3's lower rim while preserving its plumpness
    put_px(img, 11, 8, wood[0])
    put_px(img, 11, 9, wood[5])
    put_px(img, 18, 8, wood[0])
    put_px(img, 18, 9, wood[4])
    # Subtle contact shadow from Apricot 3 onto the supporting front fork bar at y=9
    put_px(img, 14, 9, wood[2])
    put_px(img, 15, 9, wood[2])
    put_px(img, 16, 9, wood[3])
    # Re-ensure crisp apricot stem dimple pixels
    put_px(img, 12, 2, orange[1])
    put_px(img, 18, 2, orange[1])
    put_px(img, 15, 4, orange[1])

    # 7. Front leaves of the right-end leaf tuft (x=22..30, y=5..11)
    # Broad sunlit right-pointing leaf
    hline(img, 24, 28, 5, foliage[0])
    put_px(img, 23, 6, foliage[0])
    put_px(img, 24, 6, foliage[6])
    put_px(img, 25, 6, foliage[6])
    put_px(img, 26, 6, foliage[5])
    put_px(img, 27, 6, foliage[5])
    put_px(img, 28, 6, foliage[4])
    put_px(img, 29, 6, foliage[0])
    put_px(img, 30, 6, foliage[0])
    put_px(img, 23, 7, foliage[0])
    put_px(img, 24, 7, foliage[4])
    put_px(img, 25, 7, foliage[3])
    put_px(img, 26, 7, foliage[3])
    put_px(img, 27, 7, foliage[2])
    put_px(img, 28, 7, foliage[2])
    put_px(img, 29, 7, foliage[0])
    hline(img, 25, 28, 8, foliage[0])

    # Lower-front drooping leaf
    hline(img, 23, 25, 7, foliage[0])
    put_px(img, 22, 8, foliage[0])
    put_px(img, 23, 8, foliage[5])
    put_px(img, 24, 8, foliage[4])
    put_px(img, 25, 8, foliage[3])
    put_px(img, 26, 8, foliage[0])
    put_px(img, 22, 9, foliage[0])
    put_px(img, 23, 9, foliage[4])
    put_px(img, 24, 9, foliage[4])
    put_px(img, 25, 9, foliage[3])
    put_px(img, 26, 9, foliage[2])
    put_px(img, 27, 9, foliage[0])
    put_px(img, 23, 10, foliage[0])
    put_px(img, 24, 10, foliage[2])
    put_px(img, 25, 10, foliage[2])
    put_px(img, 26, 10, foliage[1])
    put_px(img, 27, 10, foliage[0])
    put_px(img, 28, 10, foliage[0])
    hline(img, 24, 27, 11, foliage[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
        raise ValueError("Usage: python generate_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-leek-fan", (32, 32), draw_wild_leek_fan()),
        ("fa-bent-slate-fin", (32, 32), draw_bent_slate_fin()),
        ("fa-wild-apricot-limb", (32, 16), draw_wild_apricot_limb()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()