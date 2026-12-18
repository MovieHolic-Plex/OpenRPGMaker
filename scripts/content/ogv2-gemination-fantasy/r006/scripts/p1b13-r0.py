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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE_HEX.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def put_points(img: Image.Image, pts: list[tuple[int, int]], rgba: tuple[int, int, int, int]) -> None:
    for x, y in pts:
        put_px(img, x, y, rgba)


def ellipse_mask(cx: float, cy: float, rx: float, ry: float, w: int = 32, h: int = 32) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    for y in range(h):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) > 1.0:
            continue
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def lobe_mask(
    cx_top: float,
    y_top: float,
    rx_top: float,
    ry_cap: float,
    cx_bot: float,
    y_bot: float,
    rx_bot: float,
    bulge: float = 0.0,
    w: int = 32,
    h: int = 32,
) -> set[tuple[int, int]]:
    pts = set(ellipse_mask(cx_top, y_top, rx_top, ry_cap, w, h))
    pts |= ellipse_mask(cx_bot, y_bot, rx_bot, max(1.6, rx_bot * 0.34), w, h)
    span = max(1.0, y_bot - y_top)
    for y in range(h):
        yc = y + 0.5
        if yc < y_top or yc > y_bot:
            continue
        t = (yc - y_top) / span
        cx = cx_top + (cx_bot - cx_top) * t
        rx = rx_top + (rx_bot - rx_top) * (t ** 0.85) + bulge * math.sin(math.pi * t)
        for x in range(w):
            if abs((x + 0.5) - cx) <= rx:
                pts.add((x, y))
    return pts


def inner_border(mask: set[tuple[int, int]], w: int = 32, h: int = 32) -> set[tuple[int, int]]:
    border: set[tuple[int, int]] = set()
    for x, y in mask:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def draw_termite_mound() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brick = PAL["brick"]
    aka = PAL["aka"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]

    # Opaque soft contact shadow & dry earth base
    sh_outer = ellipse_mask(15.5, 27.6, 13.4, 2.7)
    sh_inner = ellipse_mask(15.5, 27.4, 11.4, 2.0)
    for x, y in sh_outer:
        put_px(img, x, y, soil[1])
    for x, y in sh_inner:
        put_px(img, x, y, soil[0])

    # Small dry clay clods on ground skirt
    put_points(img, [(4, 27), (5, 27), (26, 27)], brick[3])
    put_points(img, [(4, 28), (5, 28), (26, 28), (27, 28)], soil[0])

    # Helper to render one red-clay spire with 3/4 blunt sunlit top cap
    def render_spire(
        cx_t: float,
        y_t: float,
        rx_t: float,
        ry_c: float,
        cx_b: float,
        y_b: float,
        rx_b: float,
        bulge: float,
    ) -> set[tuple[int, int]]:
        m = lobe_mask(cx_t, y_t, rx_t, ry_c, cx_b, y_b, rx_b, bulge=bulge)
        cap = ellipse_mask(cx_t, y_t, rx_t, ry_c + 0.4) & m
        bdr = inner_border(m)
        span = max(1.0, y_b - y_t)

        for x, y in m:
            if (x, y) in bdr:
                put_px(img, x, y, brick[0])
                continue
            t = max(0.0, min(1.0, (y + 0.5 - y_t) / span))
            cx_row = cx_t + (cx_b - cx_t) * t
            rx_row = max(1.0, rx_t + (rx_b - rx_t) * (t ** 0.85) + bulge * math.sin(math.pi * t))
            nx = ((x + 0.5) - cx_row) / rx_row

            if (x, y) in cap:
                ny = ((y + 0.5) - y_t) / max(1.0, ry_c + 0.4)
                light = -0.55 * nx - 0.65 * ny + 0.55
                if light > 0.72:
                    col = aka[7]
                elif light > 0.42:
                    col = brick[6]
                elif light > 0.12:
                    col = brick[5]
                else:
                    col = brick[4]
            else:
                # Subtle fluted clay ribs across front face
                flute = 0.12 * math.sin((nx + 0.3) * math.pi * 2.5)
                light = -0.68 * nx - 0.22 * t + 0.35 + flute
                if light > 0.66:
                    col = brick[5]
                elif light > 0.36:
                    col = brick[4]
                elif light > 0.05:
                    col = brick[3]
                elif light > -0.28:
                    col = brick[2]
                else:
                    col = brick[1]
            put_px(img, x, y, col)
        return m

    # Fused lower mound apron
    apron = ellipse_mask(15.5, 24.8, 12.2, 4.0)
    apron_bdr = inner_border(apron)
    for x, y in apron:
        if (x, y) in apron_bdr:
            put_px(img, x, y, brick[0])
        else:
            nx = (x + 0.5 - 15.5) / 12.2
            if nx < -0.35:
                put_px(img, x, y, brick[4])
            elif nx < 0.2:
                put_px(img, x, y, brick[3])
            elif nx < 0.6:
                put_px(img, x, y, brick[2])
            else:
                put_px(img, x, y, brick[1])

    # Back-right medium blunt spire
    m_right = render_spire(22.3, 10.0, 3.8, 2.1, 22.8, 26.2, 5.4, bulge=0.5)

    # Center tallest blunt spire
    m_tall = render_spire(14.8, 4.6, 3.9, 2.2, 15.2, 27.2, 6.8, bulge=0.7)

    # Front-left shorter stout blunt spire
    m_left = render_spire(7.6, 14.0, 3.7, 2.1, 8.0, 26.5, 5.2, bulge=0.6)

    # Clean unified outer boundary & natural inter-lobe ambient occlusion seams
    union_m = apron | m_right | m_tall | m_left
    union_bdr = inner_border(union_m)
    for x, y in union_m:
        if (x, y) in union_bdr:
            put_px(img, x, y, brick[0])

    # Soften internal lobe-overlap seams so spires fuse organically at the base
    for y in range(11, 25):
        # Seam between tallest center spire and right medium spire
        for x in range(18, 22):
            if (x, y) in m_tall and (x + 1, y) in m_right and (x, y) not in union_bdr:
                if y < 21:
                    put_px(img, x, y, brick[1])
                    if (x + 1, y) not in union_bdr:
                        put_px(img, x + 1, y, brick[2])
                else:
                    put_px(img, x, y, brick[2])
        # Seam between front-left spire and tallest center spire
        if y >= 14:
            for x in range(10, 14):
                if (x, y) in m_left and (x + 1, y) in m_tall and (x, y) not in union_bdr:
                    if y < 23:
                        put_px(img, x, y, brick[1])
                    else:
                        put_px(img, x, y, brick[3])

    # Crisp sunlit tip highlights & top-plane rim definition on all 3 blunt spires
    # Tallest spire tip (center)
    put_points(img, [(13, 3), (14, 3), (12, 4), (13, 4)], aka[7])
    put_points(img, [(15, 3), (16, 3), (14, 4), (15, 4), (12, 5), (13, 5)], brick[6])
    put_points(img, [(14, 5), (15, 5), (16, 5), (13, 6), (14, 6), (15, 6)], brick[5])
    # Right spire tip
    put_points(img, [(20, 9), (21, 9), (20, 10)], aka[7])
    put_points(img, [(22, 9), (23, 9), (21, 10), (22, 10)], brick[6])
    put_points(img, [(23, 10), (24, 10), (21, 11), (22, 11), (23, 11)], brick[5])
    # Left spire tip
    put_points(img, [(5, 13), (6, 13), (5, 14)], aka[7])
    put_points(img, [(7, 13), (8, 13), (6, 14), (7, 14)], brick[6])
    put_points(img, [(8, 14), (9, 14), (6, 15), (7, 15), (8, 15)], brick[5])

    # Sunlit vertical buttress ridges & dry clay pores/erosion crevices
    put_points(img, [(11, 8), (11, 9), (11, 10), (11, 11), (12, 12), (12, 13)], brick[5])
    put_points(img, [(5, 17), (5, 18), (5, 19), (6, 20)], brick[5])
    # Weathering pits / pores
    pores = [(15, 9), (13, 13), (17, 14), (23, 15), (24, 19), (7, 19), (8, 23), (21, 23)]
    for px_x, px_y in pores:
        put_px(img, px_x, px_y, brick[1])
        if px_y + 1 < 27:
            put_px(img, px_x, px_y + 1, brick[4])

    # Deep oval entrance at the foot of the tallest central lobe
    arch_outer = ellipse_mask(15.2, 23.2, 4.3, 4.9)
    for x, y in arch_outer:
        if y <= 27:
            nx = x - 15.2
            ny = y - 23.2
            if nx + ny < -1.5:
                put_px(img, x, y, brick[5])
            elif nx < 0:
                put_px(img, x, y, brick[4])
            elif nx < 2.2:
                put_px(img, x, y, brick[2])
            else:
                put_px(img, x, y, brick[1])
    # Sunlit brow over the arch lip
    put_points(img, [(13, 18), (14, 18), (12, 19)], brick[6])
    put_points(img, [(15, 18), (16, 18), (13, 19), (14, 19)], brick[5])

    # Deep dark oval cavity inside the arch
    hole_rim = ellipse_mask(15.2, 23.6, 3.0, 3.9)
    hole_core = ellipse_mask(15.2, 23.4, 2.2, 3.1)
    for x, y in hole_rim:
        if y <= 27:
            put_px(img, x, y, brick[0])
    for x, y in hole_core:
        if y <= 25:
            put_px(img, x, y, darkwood[0])
        elif y == 26:
            put_px(img, x, y, soil[0])
        elif y == 27:
            put_px(img, x, y, soil[1])

    # Ensure crisp bottom threshold grounding
    draw.rectangle([13, 27, 17, 27], fill=soil[0])
    put_points(img, [(11, 27), (12, 27), (18, 27), (19, 27)], brick[0])

    return img


def draw_leaf_blade(
    img: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    outline_c: tuple[int, int, int, int],
    dark_c: tuple[int, int, int, int],
    mid_c: tuple[int, int, int, int],
    light_c: tuple[int, int, int, int],
    vein_c: tuple[int, int, int, int] | None = None,
) -> None:
    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px_n, py_n = -uy, ux

    pts: set[tuple[int, int]] = set()
    meta: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(32):
        for x in range(32):
            vx = (x + 0.5) - x0
            vy = (y + 0.5) - y0
            proj = vx * ux + vy * uy
            if proj < -0.6 or proj > length + 0.6:
                continue
            t = max(0.0, min(1.0, proj / length))
            perp = vx * px_n + vy * py_n
            w_here = half_w * math.sin(math.pi * (t ** 0.78))
            if abs(perp) <= w_here + 0.15:
                pts.add((x, y))
                meta[(x, y)] = (t, perp / max(0.5, w_here))

    bdr = inner_border(pts)
    for x, y in pts:
        if (x, y) in bdr:
            put_px(img, x, y, outline_c)
            continue
        t, s = meta[(x, y)]
        if vein_c is not None and abs(s) < 0.24 and 0.18 < t < 0.82:
            put_px(img, x, y, vein_c)
        else:
            # Top-left directional lighting across leaf blade
            lx = (x - 15.5) / 14.0
            ly = (y - 23.0) / 8.0
            if lx + ly < -0.15 or s < -0.15:
                put_px(img, x, y, light_c)
            elif lx + ly < 0.45:
                put_px(img, x, y, mid_c)
            else:
                put_px(img, x, y, dark_c)


def draw_pitcher_clump() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    moss = PAL["moss"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]

    # Opaque soft contact shadow beneath basal rosette
    sh_outer = ellipse_mask(15.5, 27.6, 13.0, 2.7)
    sh_inner = ellipse_mask(15.5, 27.3, 10.6, 2.0)
    for x, y in sh_outer:
        put_px(img, x, y, soil[1])
    for x, y in sh_inner:
        put_px(img, x, y, foliage[0])

    # Common basal rosette (radiating dark-to-medium green leaves in 3/4 view)
    rosette_specs = [
        (14.5, 23.5, 3.0, 20.0, 2.2, None),
        (16.5, 23.5, 28.5, 20.0, 2.2, None),
        (14.0, 24.5, 2.2, 24.2, 2.5, foliage[4]),
        (17.0, 24.5, 29.2, 24.2, 2.5, foliage[3]),
        (14.5, 25.0, 5.2, 28.5, 2.5, foliage[4]),
        (16.5, 25.0, 26.2, 28.5, 2.5, foliage[3]),
        (15.2, 25.2, 12.0, 29.5, 2.3, foliage[4]),
        (16.0, 25.2, 19.5, 29.5, 2.3, foliage[3]),
    ]
    for x0, y0, x1, y1, hw, vc in rosette_specs:
        draw_leaf_blade(
            img,
            x0,
            y0,
            x1,
            y1,
            hw,
            foliage[0],
            foliage[1],
            foliage[2],
            foliage[3],
            vc,
        )

    def render_pitcher(
        cx_mouth: float,
        y_mouth: float,
        rx_mouth: float,
        ry_mouth: float,
        cx_belly: float,
        y_belly: float,
        rx_belly: float,
        ry_belly: float,
        cx_lid: float,
        y_lid: float,
        rx_lid: float,
        ry_lid: float,
        hinge_x: int,
        stripes_x: list[float],
        is_front: bool = False,
    ) -> None:
        # Build stout pitcher tube + swollen belly mask
        neck_m = lobe_mask(
            cx_mouth,
            y_mouth + 0.5,
            rx_mouth * 0.86,
            1.4,
            cx_belly,
            y_belly,
            rx_belly * 0.94,
            bulge=0.4,
        )
        belly_m = ellipse_mask(cx_belly, y_belly, rx_belly, ry_belly)
        body_m = neck_m | belly_m
        body_bdr = inner_border(body_m)

        y_top_b = y_mouth
        y_bot_b = y_belly + ry_belly
        span_b = max(1.0, y_bot_b - y_top_b)

        for x, y in body_m:
            if (x, y) in body_bdr:
                put_px(img, x, y, foliage[0])
                continue
            t = max(0.0, min(1.0, (y + 0.5 - y_top_b) / span_b))
            cx_here = cx_mouth + (cx_belly - cx_mouth) * min(1.0, t * 1.3)
            rx_here = rx_belly if y >= y_belly - 2 else (rx_mouth * 0.86 + (rx_belly - rx_mouth * 0.86) * t)
            nx = ((x + 0.5) - cx_here) / max(1.0, rx_here)
            ny = ((y + 0.5) - y_belly) / max(1.0, ry_belly)

            # Check curved meridian burgundy stripes across swollen belly
            on_stripe = False
            for sx_norm in stripes_x:
                # Curve stripe naturally with 3D swollen belly contour
                belly_curve = math.sin(math.pi * max(0.0, min(1.0, (y - y_mouth) / span_b)))
                sx_pos = cx_here + sx_norm * (rx_here * (0.75 + 0.25 * belly_curve))
                thresh = 0.72 if is_front else 0.56
                if abs((x + 0.5) - sx_pos) <= thresh and y >= int(y_mouth + 2):
                    on_stripe = True
                    break

            light = -0.62 * nx - 0.35 * ny + 0.28
            if on_stripe:
                if light > 0.45:
                    put_px(img, x, y, maple[3])
                elif light > 0.0:
                    put_px(img, x, y, maple[2])
                else:
                    put_px(img, x, y, maple[1])
            else:
                if is_front and light > 0.74:
                    put_px(img, x, y, moss[5])
                elif light > 0.46:
                    put_px(img, x, y, foliage[6])
                elif light > 0.06:
                    put_px(img, x, y, foliage[5])
                elif light > -0.30:
                    put_px(img, x, y, foliage[4])
                else:
                    put_px(img, x, y, foliage[3])

        # Open 3/4 top-down mouth & rolled burgundy peristome rim
        rim_outer = ellipse_mask(cx_mouth, y_mouth, rx_mouth, ry_mouth)
        rim_inner = ellipse_mask(cx_mouth, y_mouth + 0.1, max(1.4, rx_mouth - 1.5), max(0.9, ry_mouth - 1.0))
        rim_bdr = inner_border(rim_outer)

        for x, y in rim_outer:
            if (x, y) in rim_inner:
                put_px(img, x, y, darkwood[0])
            elif (x, y) in rim_bdr:
                put_px(img, x, y, maple[0])
            else:
                # Glossy ribbed peristome stripes
                rib = (x + y) % 2 == 0
                if x < cx_mouth - 0.5:
                    put_px(img, x, y, pink[3] if (rib and is_front) else maple[4])
                elif x < cx_mouth + 1.5:
                    put_px(img, x, y, maple[3] if rib else maple[2])
                else:
                    put_px(img, x, y, maple[2] if rib else maple[1])

        # Hinge stem connecting rear of mouth to overhanging burgundy lid
        for hy in range(int(y_lid + ry_lid - 1), int(y_mouth) + 1):
            put_px(img, hinge_x, hy, maple[0])
            put_px(img, hinge_x + 1, hy, maple[2])

        # Overhanging burgundy lid poised above the open mouth (3/4 top plane visible)
        lid_m = ellipse_mask(cx_lid, y_lid, rx_lid, ry_lid)
        lid_bdr = inner_border(lid_m)
        for x, y in lid_m:
            if (x, y) in lid_bdr:
                put_px(img, x, y, maple[0])
            else:
                nx = ((x + 0.5) - cx_lid) / max(1.0, rx_lid)
                ny = ((y + 0.5) - y_lid) / max(1.0, ry_lid)
                light = -0.58 * nx - 0.58 * ny + 0.35
                if light > 0.68:
                    put_px(img, x, y, pink[3] if is_front else maple[4])
                elif light > 0.32:
                    put_px(img, x, y, maple[4])
                elif light > -0.05:
                    put_px(img, x, y, maple[3])
                else:
                    put_px(img, x, y, maple[2])

    # 1. Left-rear stout pitcher
    render_pitcher(
        cx_mouth=8.0,
        y_mouth=11.3,
        rx_mouth=3.9,
        ry_mouth=2.0,
        cx_belly=8.4,
        y_belly=18.2,
        rx_belly=4.5,
        ry_belly=5.0,
        cx_lid=7.2,
        y_lid=6.8,
        rx_lid=3.8,
        ry_lid=2.2,
        hinge_x=6,
        stripes_x=[-0.42, 0.25],
        is_front=False,
    )

    # 2. Right-rear taller stout pitcher
    render_pitcher(
        cx_mouth=23.2,
        y_mouth=9.8,
        rx_mouth=3.9,
        ry_mouth=2.0,
        cx_belly=23.0,
        y_belly=17.4,
        rx_belly=4.6,
        ry_belly=5.6,
        cx_lid=24.0,
        y_lid=5.2,
        rx_lid=3.8,
        ry_lid=2.2,
        hinge_x=24,
        stripes_x=[-0.28, 0.40],
        is_front=False,
    )

    # 3. Foremost stout pitcher with swollen striped belly facing forward
    render_pitcher(
        cx_mouth=15.5,
        y_mouth=12.6,
        rx_mouth=5.3,
        ry_mouth=2.3,
        cx_belly=15.5,
        y_belly=20.8,
        rx_belly=6.3,
        ry_belly=5.8,
        cx_lid=15.5,
        y_lid=7.5,
        rx_lid=4.5,
        ry_lid=2.3,
        hinge_x=15,
        stripes_x=[-0.54, 0.0, 0.54],
        is_front=True,
    )

    # Extra crisp detail on foremost swollen belly: fine pitcher ladder-vein ticks & specular highlight
    put_points(img, [(12, 17), (12, 18), (13, 18)], moss[5])
    put_points(img, [(14, 18), (16, 20), (14, 22), (16, 23)], maple[3])
    # Ensure all three open pitcher cavities read deep & unmistakable
    put_points(img, [(7, 11), (8, 11), (9, 11)], darkwood[0])
    put_points(img, [(22, 10), (23, 10), (24, 10)], darkwood[0])
    put_points(img, [(13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (14, 13), (15, 13), (16, 13)], darkwood[0])

    return img


def draw_split_pomegranate() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    green = PAL["green"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    white = PAL["white"]
    wood = PAL["wood"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]

    # Opaque soft contact shadow & short woody shrub stem base
    sh_outer = ellipse_mask(15.5, 28.0, 12.8, 2.4)
    sh_inner = ellipse_mask(15.5, 27.7, 10.2, 1.8)
    for x, y in sh_outer:
        put_px(img, x, y, soil[0])
    for x, y in sh_inner:
        put_px(img, x, y, darkwood[0])

    # Glimpse of woody stems under shrub skirt
    put_points(img, [(14, 27), (17, 27)], wood[0])
    put_points(img, [(15, 27), (15, 28)], wood[3])
    put_points(img, [(16, 27), (16, 28)], wood[2])

    # Low rounded dark-leaved shrub canopy (overlapping dark leaf tufts + pointed outer leaves)
    outer_leaves = [
        (8.0, 15.0, 2.2, 14.2, 2.2),
        (7.5, 19.0, 2.0, 20.5, 2.3),
        (9.0, 22.5, 4.2, 25.5, 2.3),
        (23.0, 15.0, 29.2, 14.5, 2.2),
        (23.5, 19.5, 29.5, 20.8, 2.3),
        (22.0, 22.5, 27.0, 25.5, 2.3),
        (15.5, 11.0, 15.5, 5.2, 2.4),
        (12.5, 11.0, 11.0, 5.8, 2.1),
        (18.5, 11.0, 20.2, 5.8, 2.1),
    ]
    for x0, y0, x1, y1, hw in outer_leaves:
        draw_leaf_blade(img, x0, y0, x1, y1, hw, foliage[0], foliage[1], green[1], green[2], None)

    tufts = [
        (15.5, 16.8, 12.2, 9.6),
        (9.0, 16.5, 6.2, 6.5),
        (22.2, 16.8, 6.2, 6.5),
        (15.5, 11.5, 7.5, 5.2),
        (10.0, 22.2, 6.2, 4.6),
        (21.2, 22.2, 6.2, 4.6),
        (15.5, 22.8, 7.8, 4.8),
    ]
    shrub_m: set[tuple[int, int]] = set()
    for cx, cy, rx, ry in tufts:
        shrub_m |= ellipse_mask(cx, cy, rx, ry)
    shrub_bdr = inner_border(shrub_m)

    for x, y in shrub_m:
        if (x, y) in shrub_bdr:
            put_px(img, x, y, foliage[0])
            continue
        nx = (x + 0.5 - 15.5) / 13.0
        ny = (y + 0.5 - 16.5) / 10.5
        # Clustered dark-leaf scalloping texture
        leaf_wave = 0.16 * math.sin(x * 1.35 + (y % 3) * 0.9) + 0.14 * math.cos(y * 1.25)
        light = -0.50 * nx - 0.58 * ny + 0.12 + leaf_wave
        if light > 0.54 and y < 16:
            put_px(img, x, y, green[3])
        elif light > 0.25:
            put_px(img, x, y, green[2])
        elif light > -0.05:
            put_px(img, x, y, foliage[2])
        elif light > -0.34:
            put_px(img, x, y, green[1])
        else:
            put_px(img, x, y, foliage[1])

    # Crisp dark leaf crevices inside the shrub so individual dark leaf clusters read clearly
    crevices = [
        (6, 17), (7, 18), (8, 18), (5, 22), (6, 22),
        (14, 9), (15, 9), (16, 10), (13, 8), (18, 9),
        (24, 18), (25, 18), (26, 17), (24, 22), (25, 23),
        (7, 24), (8, 25), (23, 25), (24, 24),
    ]
    put_points(img, crevices, foliage[0])
    # Top-left dark-leaf highlights on upper plane of shrub
    leaf_glints = [(13, 6), (14, 6), (15, 7), (4, 14), (5, 14), (4, 19), (5, 19)]
    put_points(img, leaf_glints, foliage[3])

    def render_pomegranate_body(cx: float, cy: float, rx: float, ry: float) -> None:
        # Contact nest shadow on dark leaves directly beneath each fruit
        nest = ellipse_mask(cx + 0.4, cy + 0.8, rx + 0.5, ry + 0.4)
        for x, y in nest:
            if (x, y) in shrub_m:
                put_px(img, x, y, foliage[0])

        pm = ellipse_mask(cx, cy, rx, ry)
        pbdr = inner_border(pm)
        for x, y in pm:
            if (x, y) in pbdr:
                put_px(img, x, y, red[0])
                continue
            nx = ((x + 0.5) - cx) / rx
            ny = ((y + 0.5) - cy) / ry
            light = -0.60 * nx - 0.60 * ny + 0.28
            if light > 0.78:
                put_px(img, x, y, red[5])
            elif light > 0.46:
                put_px(img, x, y, red[4])
            elif light > 0.08:
                put_px(img, x, y, red[3])
            elif light > -0.28:
                put_px(img, x, y, red[2])
            else:
                put_px(img, x, y, red[1])

    def render_calyx_crown(cx: int, top_y: int) -> None:
        # Three-pronged flared pomegranate crown tip with 3/4 dark inner calyx cup
        outline_pts = [
            (cx - 3, top_y + 1), (cx - 3, top_y + 2), (cx - 2, top_y),
            (cx - 1, top_y + 1), (cx, top_y), (cx + 1, top_y + 1),
            (cx + 2, top_y), (cx + 3, top_y + 1), (cx + 3, top_y + 2),
            (cx - 2, top_y + 3), (cx + 2, top_y + 3),
        ]
        put_points(img, outline_pts, red[0])
        # Sunlit prong tips & flared collar
        put_points(img, [(cx - 2, top_y + 1), (cx, top_y + 1)], red[4])
        put_points(img, [(cx - 2, top_y + 2), (cx + 2, top_y + 1)], red[3])
        put_points(img, [(cx + 2, top_y + 2), (cx + 1, top_y + 3)], red[2])
        put_px(img, cx - 1, top_y + 3, red[3])
        put_px(img, cx, top_y + 3, red[3])
        # Open 3/4 inner crown hollow
        put_points(img, [(cx - 1, top_y + 2), (cx, top_y + 2), (cx + 1, top_y + 2)], maple[1])

    # 1. Upper-left large crown-tipped red pomegranate
    render_pomegranate_body(8.3, 11.2, 4.8, 4.6)
    render_calyx_crown(8, 3)

    # 2. Upper-right large crown-tipped red pomegranate
    render_pomegranate_body(23.4, 11.8, 4.7, 4.5)
    render_calyx_crown(23, 4)

    # 3. Foremost large crown-tipped red pomegranate — split open around bright seeds
    render_pomegranate_body(15.5, 20.3, 6.5, 6.1)
    render_calyx_crown(15, 10)

    # Sculpt the jagged split opening across the foremost fruit's front face (x=11..20, y=16..25)
    cleft_outer = ellipse_mask(15.5, 21.0, 4.6, 4.5)
    # Remove top-center notch wedge so the upper red 3/4 shoulder dips naturally into two seed lobes
    cleft_outer -= {(15, 16), (16, 16)}
    cleft_pith = inner_border(cleft_outer)

    for x, y in cleft_outer:
        if (x, y) in cleft_pith:
            # Creamy inner pith rind border shaded from top-left
            if x + y < 35:
                put_px(img, x, y, cream[5])
            elif x + y < 38:
                put_px(img, x, y, cream[4])
            else:
                put_px(img, x, y, cream[3])
        else:
            # Deep ruby matrix inside seed chamber before placing individual bright arils
            put_px(img, x, y, maple[0] if (x + y) % 2 == 0 else red[1])

    # Thin creamy central septum membrane partially dividing the two bursting seed chambers
    put_points(img, [(15, 17), (15, 18), (15, 19), (16, 20)], cream[4])
    put_px(img, 15, 17, cream[5])

    # Plump, jewel-like bright seeds (arils) packed inside the split cavity
    arils_crimson = [
        (13, 18), (14, 19), (12, 20), (13, 21), (14, 22), (13, 23), (15, 24),
        (17, 18), (18, 19), (17, 20), (19, 21), (17, 22), (18, 23), (16, 23),
    ]
    arils_bright = [
        (13, 19), (12, 21), (14, 21), (14, 23),
        (17, 19), (18, 20), (16, 22), (18, 22),
    ]
    arils_sparkle = [
        (13, 18), (12, 20), (14, 21), (17, 19), (16, 22),
    ]
    arils_glint = [
        (13, 19), (17, 18), (14, 22),
    ]

    put_points(img, arils_crimson, red[3])
    put_points(img, arils_bright, red[4])
    put_points(img, arils_sparkle, pink[4])
    put_points(img, arils_glint, white[6])
    put_points(img, [(18, 21), (15, 23)], pink[3])

    # Crisp red rind lip hugging the outer edge of the creamy split opening
    for x, y in cleft_pith:
        for nx_d, ny_d in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            rx_p, ry_p = x + nx_d, y + ny_d
            if (rx_p, ry_p) not in cleft_outer and 10 <= rx_p <= 21 and 15 <= ry_p <= 26:
                if rx_p == 10 or rx_p == 21 or ry_p == 26:
                    put_px(img, rx_p, ry_p, red[0])
                elif rx_p < 15:
                    put_px(img, rx_p, ry_p, red[3])
                else:
                    put_px(img, rx_p, ry_p, red[2])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-termite-mound": draw_termite_mound(),
        "fa-pitcher-clump": draw_pitcher_clump(),
        "fa-split-pomegranate": draw_split_pomegranate(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()