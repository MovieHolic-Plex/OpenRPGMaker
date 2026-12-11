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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def make_mask(w: int, h: int, pred) -> list[list[bool]]:
    return [[bool(pred(x, y)) for x in range(w)] for y in range(h)]


def is_border4(mask: list[list[bool]], x: int, y: int, w: int, h: int) -> bool:
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def dist_to_seg_capsule(px: float, py: float, ax: float, ay: float, ar: float, bx: float, by: float, br: float) -> float:
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        t = 0.0
    else:
        t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    cx = ax + t * vx
    cy = ay + t * vy
    r = ar + t * (br - ar)
    return math.hypot(px - cx, py - cy) - r


def iter_line(x0: int, y0: int, x1: int, y1: int):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        yield x, y
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def draw_contact_shadow(img: Image.Image, mask: list[list[bool]]) -> None:
    w, h = img.size
    outer = PAL["soil"][0]
    inner = PAL["ink"][0]
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                if is_border4(mask, x, y, w, h):
                    set_px(img, x, y, outer)
                else:
                    set_px(img, x, y, inner)


def build_bread_dome() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    red = PAL["red"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]

    # 1. Contact shadow beneath shallow red basket & overhang
    shadow_mask = make_mask(
        w,
        h,
        lambda x, y: ((x - 13.5) / 11.5) ** 2 + ((y - 27.6) / 2.6) ** 2 <= 1.0
        or ((x - 21.0) / 5.8) ** 2 + ((y - 24.8) / 2.2) ** 2 <= 1.0,
    )
    draw_contact_shadow(img, shadow_mask)

    # 2. Shallow red basket (full back + interior floor)
    bcx, bcy = 13.0, 21.5
    brx, bry = 11.0, 4.6

    def in_basket(x: int, y: int) -> bool:
        top_ell = ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0
        bot_ell = y >= bcy - 0.5 and ((x - bcx) / 10.8) ** 2 + ((y - 22.8) / 5.9) ** 2 <= 1.0
        return top_ell or bot_ell

    basket_mask = make_mask(w, h, in_basket)
    for y in range(h):
        for x in range(w):
            if not basket_mask[y][x]:
                continue
            if is_border4(basket_mask, x, y, w, h):
                set_px(img, x, y, red[0])
            else:
                in_cavity = ((x - bcx) / 9.3) ** 2 + ((y - bcy) / 3.3) ** 2 <= 1.0
                if in_cavity:
                    shade = red[1] if (y + x) % 3 == 0 else red[2]
                    set_px(img, x, y, shade)
                else:
                    nx = (x - bcx) / brx
                    if y <= bcy:
                        col = red[4] if nx < -0.2 else (red[3] if nx < 0.35 else red[2])
                    else:
                        col = red[4] if nx < -0.35 else (red[3] if nx < 0.2 else red[1])
                    set_px(img, x, y, col)

    # 3. Dark concave interior of the tilted palm-fiber dome cover (behind front bread mounds)
    mcx, mcy = 16.8, 15.6
    ux, uy = 9.4, 4.2
    ulen2 = ux * ux + uy * uy
    vx, vy = -1.0, 2.25
    vlen2 = vx * vx + vy * vy

    def rim_coords(px: float, py: float) -> tuple[float, float]:
        dx, dy = px - mcx, py - mcy
        du = (dx * ux + dy * uy) / ulen2
        dv = (dx * vx + dy * vy) / vlen2
        return du, dv

    underside_mask = make_mask(
        w,
        h,
        lambda x, y: (rim_coords(x, y)[0] ** 2 + rim_coords(x, y)[1] ** 2) <= 1.0,
    )
    for y in range(h):
        for x in range(w):
            if underside_mask[y][x]:
                du, dv = rim_coords(x, y)
                r2 = du * du + dv * dv
                if is_border4(underside_mask, x, y, w, h) or r2 < 0.35:
                    set_px(img, x, y, straw[0])
                else:
                    rib = int((math.hypot(du, dv) * 6.0 + du * 2.0)) % 2
                    set_px(img, x, y, straw[1] if rib == 0 else straw[0])

    # 4. Folded flatbreads piled inside the shallow basket
    def draw_folded_bread(cx: float, cy: float, rx: float, ry: float, angle: float, shaded_right: bool, blisters: list[tuple[int, int]]):
        ca, sa = math.cos(angle), math.sin(angle)

        def local(px: float, py: float) -> tuple[float, float]:
            dx, dy = px - cx, py - cy
            return (dx * ca + dy * sa) / rx, (-dx * sa + dy * ca) / ry

        bmask = make_mask(
            w,
            h,
            lambda x, y: (local(x, y)[0] ** 2 + local(x, y)[1] ** 2 <= 1.0) and (local(x, y)[1] >= -0.68),
        )
        for y in range(h):
            for x in range(w):
                if not bmask[y][x]:
                    continue
                lx, ly = local(x, y)
                if is_border4(bmask, x, y, w, h):
                    # Soft toasted outline on lit fold, deeper outline on lower/right edge
                    if ly < -0.25 and lx < 0.3 and not shaded_right:
                        set_px(img, x, y, cream[1])
                    else:
                        set_px(img, x, y, cream[0])
                    continue
                # Folded upper flap vs lower peeking lip
                if ly > 0.38:
                    if ly < 0.56:
                        col = cedar[1] if lx > -0.2 else cream[1]
                    else:
                        col = cream[3] if not shaded_right else cream[2]
                else:
                    lit = -0.55 * lx - 0.65 * ly
                    if shaded_right and (x > 16 or y < 18):
                        lit -= 0.32
                    if lit > 0.32:
                        col = cream[6]
                    elif lit > 0.08:
                        col = cream[5]
                    elif lit > -0.22:
                        col = cream[4]
                    else:
                        col = cream[3]
                set_px(img, x, y, col)

        for bx, by in blisters:
            if 0 <= bx < w and 0 <= by < h and bmask[by][bx] and not is_border4(bmask, bx, by, w, h):
                set_px(img, bx, by, floorwood[2] if (bx + by) % 2 == 0 else cedar[3])

    # Back-right bread (partially shaded under lifted dome)
    draw_folded_bread(17.2, 19.3, 5.2, 3.3, 0.25, True, [(16, 18), (19, 19), (17, 20)])
    # Upper-left folded pocket bread
    draw_folded_bread(9.5, 19.2, 5.3, 3.4, -0.32, False, [(8, 18), (11, 18), (7, 20)])
    # Front-center prominent folded flatbread
    draw_folded_bread(13.2, 21.8, 6.0, 3.6, -0.10, False, [(10, 20), (13, 21), (16, 21), (11, 22)])

    # 5. Front rim & woven wall of the shallow red basket wrapping in front of the breads
    def in_front_basket(x: int, y: int) -> bool:
        if not basket_mask[y][x]:
            return False
        dx = (x - bcx) / 9.3
        if abs(dx) >= 1.0:
            return y >= bcy - 0.5
        front_inner_y = bcy + 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        return y >= front_inner_y - 0.2

    front_bmask = make_mask(w, h, in_front_basket)
    for y in range(h):
        for x in range(w):
            if not front_bmask[y][x]:
                continue
            if is_border4(basket_mask, x, y, w, h):
                set_px(img, x, y, red[0])
                continue
            nx = (x - bcx) / brx
            dx_in = (x - bcx) / 9.3
            rim_y = bcy + (3.2 * math.sqrt(max(0.0, 1.0 - dx_in * dx_in)) if abs(dx_in) < 1.0 else 0.0)
            is_rim_lip = y <= rim_y + 1.35
            if is_rim_lip:
                if nx < -0.25:
                    col = red[5]
                elif nx < 0.30:
                    col = red[4]
                else:
                    col = red[3]
            else:
                # Coiled red basket weave rows & vertical stitch texture
                stitch = ((x + (y % 2) * 2) % 3 == 0)
                if nx < -0.45:
                    col = red[5] if stitch else red[4]
                elif nx < 0.10:
                    col = red[4] if (y % 2 == 0 and stitch) else red[3]
                elif nx < 0.55:
                    col = red[3] if stitch else red[2]
                else:
                    col = red[2] if stitch else red[1]
            set_px(img, x, y, col)

    # 6. Tall pointed palm-fiber cover tilted back, showing bold spiral weave
    px_apex, py_apex = 23.2, 2.2
    ax, ay = mcx - ux, mcy - uy  # (7.4, 11.4) lifted upper-left rim
    bx, by = mcx + ux, mcy + uy  # (26.2, 19.8) resting lower-right rim on basket

    pax, pay = ax - px_apex, ay - py_apex
    pbx, pby = bx - px_apex, by - py_apex
    det = pax * pby - pay * pbx

    def cone_coords(x: float, y: float) -> tuple[bool, float, float, bool]:
        # Finial tip pixels at very top-right
        if (int(x), int(y)) in ((23, 1), (24, 1), (24, 2), (23, 2)):
            return True, 0.03, 0.0, False
        rx, ry = x - px_apex, y - py_apex
        alpha = (rx * pby - ry * pbx) / det
        beta = (pax * ry - pay * rx) / det
        s = alpha + beta
        if s <= 0.0 or s > 1.25:
            return False, 0.0, 0.0, False
        u = (beta - alpha) / max(1e-4, s)
        bulge = 1.0 + 0.14 * math.sin(math.pi * min(1.0, s)) if s > 0.12 else 0.75 + 2.0 * s
        if abs(u) > bulge:
            return False, 0.0, 0.0, False
        u_norm = max(-1.0, min(1.0, u / bulge))
        # Front lifted arch curves upward-right relative to chord AB (dv < 0)
        # In cone s-space, the front lifted arch bows slightly toward the apex
        s_max = 1.0 - 0.13 * math.sqrt(max(0.0, 1.0 - u_norm * u_norm))
        if s > s_max + 0.06:
            return False, 0.0, 0.0, False
        is_rim = s >= s_max - 0.07
        return True, s / max(0.2, s_max), u_norm, is_rim

    cone_mask = make_mask(w, h, lambda x, y: cone_coords(x, y)[0])
    for y in range(h):
        for x in range(w):
            if not cone_mask[y][x]:
                continue
            _, s_norm, u_norm, is_rim = cone_coords(x, y)
            if is_border4(cone_mask, x, y, w, h):
                set_px(img, x, y, straw[0])
                continue
            if is_rim:
                # Braided palm-fiber rim collar along lifted opening
                twist = (x + y) % 2 == 0
                if u_norm < -0.2:
                    col = straw[5] if twist else straw[4]
                elif u_norm < 0.35:
                    col = straw[4] if twist else straw[3]
                else:
                    col = straw[3] if twist else straw[2]
                set_px(img, x, y, col)
            elif s_norm < 0.13:
                # Wrapped pointed finial knob
                set_px(img, x, y, straw[5] if u_norm < 0.0 else straw[3])
            else:
                # Bold continuous 3D spiral weave winding around the tilted cone
                theta = math.asin(u_norm)
                phase = s_norm * 4.35 + (theta / (2.0 * math.pi)) * 1.45
                frac = phase - math.floor(phase)
                stitch = (int((theta + 1.6) * 5.0 + math.floor(phase) * 2) % 3 == 0)

                if frac < 0.25:
                    # Deep spiral coil groove
                    col = straw[1] if u_norm < 0.05 else straw[0]
                elif frac < 0.64:
                    # Bright top-left lit half of bold spiral ridge
                    if u_norm < -0.22:
                        col = straw[5]
                    elif u_norm < 0.28:
                        col = straw[5] if not stitch else straw[4]
                    elif u_norm < 0.65:
                        col = straw[3]
                    else:
                        col = straw[2]
                else:
                    # Lower curve of coiled bundle with radial palm-leaf binding ticks
                    if u_norm < -0.15:
                        col = straw[4] if stitch else straw[3]
                    elif u_norm < 0.35:
                        col = straw[3] if stitch else straw[2]
                    else:
                        col = straw[2] if stitch else straw[1]
                set_px(img, x, y, col)

    return img


def build_flamingo_statue() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pink = PAL["pink"]
    brick = PAL["brick"]
    kinari = PAL["kinari"]

    # 1. Contact shadow under broad oval plinth
    shadow_mask = make_mask(
        w,
        h,
        lambda x, y: ((x - 15.5) / 13.0) ** 2 + ((y - 43.2) / 3.1) ** 2 <= 1.0,
    )
    draw_contact_shadow(img, shadow_mask)

    # 2. Broad two-tier oval rose-sandstone plinth
    pcx = 15.5

    def in_lower_plinth(x: int, y: int) -> bool:
        rx, ry = 12.2, 3.8
        top = ((x - pcx) / rx) ** 2 + ((y - 38.6) / ry) ** 2 <= 1.0
        bot = ((x - pcx) / rx) ** 2 + ((y - 41.4) / ry) ** 2 <= 1.0
        mid = abs(x - pcx) <= rx and 38.6 <= y <= 41.4
        return top or bot or mid

    def in_upper_plinth(x: int, y: int) -> bool:
        rx, ry = 10.7, 3.4
        top = ((x - pcx) / rx) ** 2 + ((y - 36.4) / ry) ** 2 <= 1.0
        bot = ((x - pcx) / rx) ** 2 + ((y - 38.4) / ry) ** 2 <= 1.0
        mid = abs(x - pcx) <= rx and 36.4 <= y <= 38.4
        return top or bot or mid

    plinth_mask = make_mask(w, h, lambda x, y: in_lower_plinth(x, y) or in_upper_plinth(x, y))
    for y in range(h):
        for x in range(w):
            if not plinth_mask[y][x]:
                continue
            if is_border4(plinth_mask, x, y, w, h):
                set_px(img, x, y, brick[0] if y >= 44 else pink[0])
                continue

            top_r2 = ((x - pcx) / 10.5) ** 2 + ((y - 36.4) / 3.25) ** 2
            nx = (x - pcx) / 12.2
            grain = ((x * 7 + y * 13) % 11 == 0)

            if top_r2 <= 1.0:
                # Broad visible 3/4 oval top plane of plinth
                if 0.66 <= top_r2 <= 0.84:
                    # Subtle engraved oval border groove
                    col = pink[3] if nx < -0.1 else pink[2]
                elif nx < -0.30 and y <= 36:
                    col = kinari[4] if grain else pink[5]
                elif nx < 0.25:
                    col = kinari[3] if grain else pink[4]
                else:
                    col = pink[3]
            else:
                # Stepped bevel lip & vertical chiseled sandstone front skirt
                upper_front_y = 38.4 + 3.3 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - pcx) / 10.7) ** 2)))
                is_step_ledge = abs(y - upper_front_y) <= 0.85 and abs(x - pcx) <= 11.4
                if is_step_ledge:
                    col = pink[5] if nx < -0.2 else (pink[3] if nx < 0.35 else pink[2])
                else:
                    if nx < -0.45:
                        col = pink[4]
                    elif nx < 0.05:
                        col = brick[5] if grain else pink[3]
                    elif nx < 0.48:
                        col = brick[4] if grain else pink[2]
                    else:
                        col = pink[1]
            set_px(img, x, y, col)

    # Small weathered stone cracks on plinth skirt & cast shadow on plinth top
    for cx_p, cy_p, ccol in [
        (10, 42, pink[1]),
        (10, 43, pink[0]),
        (21, 41, pink[1]),
        (21, 42, pink[1]),
        (18, 36, pink[2]),
        (19, 36, pink[2]),
        (20, 37, pink[2]),
        (18, 37, pink[2]),
    ]:
        if plinth_mask[cy_p][cx_p] and not is_border4(plinth_mask, cx_p, cy_p, w, h):
            set_px(img, cx_p, cy_p, ccol)

    # 3. Standing carved sandstone leg + sculpted webbed toes joining plinth
    for tx, ty, tcol in [
        (11, 36, pink[4]),
        (12, 36, pink[5]),
        (13, 36, pink[4]),
        (11, 37, pink[1]),
        (12, 38, pink[4]),
        (13, 37, pink[5]),
        (14, 38, pink[4]),
        (13, 38, pink[1]),
        (15, 38, pink[4]),
        (16, 38, pink[3]),
        (17, 37, pink[2]),
        (17, 38, pink[1]),
    ]:
        set_px(img, tx, ty, tcol)

    for y in range(24, 37):
        is_joint = y in (29, 30)
        x_left = 13 if (is_joint or y >= 35) else 14
        x_right = 18 if not (y >= 35) else 19
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                col = pink[1] if (y >= 35 and x == x_left) else pink[0]
            elif x == x_left + 1:
                col = pink[5] if is_joint else pink[4]
            elif x == x_left + 2:
                col = pink[3] if y != 31 else pink[2]
            else:
                col = pink[1] if y >= 26 else pink[2]
            set_px(img, x, y, col)

    # 4. Unified rose-sandstone body, thick downward-curling neck, head & hooked bill
    neck_nodes = [
        (14.0, 18.2, 3.1),
        (13.8, 13.5, 2.35),
        (13.4, 8.6, 2.30),
        (11.3, 5.0, 2.35),
        (8.3, 4.4, 2.35),
        (5.9, 6.8, 2.20),
        (5.6, 10.2, 2.10),
        (6.1, 13.2, 2.40),
    ]
    bill_nodes = [
        (5.9, 14.3, 1.95),
        (5.3, 16.4, 1.90),
        (7.2, 18.8, 1.55),
        (8.8, 19.5, 1.05),
    ]

    def in_neck(px: float, py: float) -> bool:
        for i in range(len(neck_nodes) - 1):
            ax, ay, ar = neck_nodes[i]
            bx, by, br = neck_nodes[i + 1]
            if dist_to_seg_capsule(px, py, ax, ay, ar, bx, by, br) <= 0.0:
                return True
        return False

    def in_bill(px: float, py: float) -> bool:
        for i in range(len(bill_nodes) - 1):
            ax, ay, ar = bill_nodes[i]
            bx, by, br = bill_nodes[i + 1]
            if dist_to_seg_capsule(px, py, ax, ay, ar, bx, by, br) <= 0.0:
                return True
        return False

    def in_body(px: float, py: float) -> bool:
        # Tilted ovoid body + drooping carved tail feathers
        dx, dy = px - 18.2, py - 18.8
        ca, sa = math.cos(-0.26), math.sin(-0.26)
        lx = dx * ca - dy * sa
        ly = dx * sa + dy * ca
        core = (lx / 6.8) ** 2 + (ly / 4.9) ** 2 <= 1.0
        tail1 = dist_to_seg_capsule(px, py, 21.0, 19.0, 3.8, 26.8, 22.8, 1.8) <= 0.0
        tail2 = dist_to_seg_capsule(px, py, 25.0, 21.5, 2.2, 27.8, 24.4, 1.0) <= 0.0
        return core or tail1 or tail2

    bird_mask = make_mask(w, h, lambda x, y: in_body(x, y) or in_neck(x, y) or in_bill(x, y))

    for y in range(h):
        for x in range(w):
            if not bird_mask[y][x]:
                continue
            if is_border4(bird_mask, x, y, w, h):
                set_px(img, x, y, pink[0])
                continue

            grain = ((x * 11 + y * 5) % 13 == 0)
            is_b = in_bill(x, y) and y >= 15 and x <= 10

            if is_b:
                # Hooked Roman-nose flamingo bill carved with darker rose-stone tip
                if y >= 18 or (y == 17 and x >= 7):
                    col = brick[2] if x >= 8 else pink[1]
                elif x <= 5:
                    col = kinari[3] if y == 15 else pink[4]
                else:
                    col = pink[2]
            elif not in_body(x, y):
                # Thick curled neck & head with broad 3/4 top arch plane
                if y <= 5:
                    col = kinari[4] if (y <= 3 and grain) else (pink[5] if y <= 4 else pink[4])
                elif x <= 9:
                    # Descending left neck & head
                    if x <= 5:
                        col = pink[5] if y <= 10 else pink[4]
                    elif x == 6:
                        col = kinari[3] if grain else pink[4]
                    else:
                        col = pink[3] if y <= 11 else pink[2]
                else:
                    # Ascending right column of neck
                    if x <= 12:
                        col = pink[4]
                    elif x == 13:
                        col = brick[5] if grain else pink[3]
                    else:
                        col = pink[2] if x == 14 else pink[1]
            else:
                # Plump avian body showing broad 3/4 dorsal wing plane & shaded flank
                top_dist = y - (13.5 + (x - 14) * 0.28)
                if top_dist < 1.8 and x <= 23:
                    col = kinari[4] if grain else pink[5]
                elif top_dist < 4.2:
                    col = kinari[3] if grain else pink[4]
                elif top_dist < 6.8 and x <= 25:
                    col = brick[5] if grain else pink[3]
                else:
                    col = pink[2] if x <= 23 else pink[1]
            set_px(img, x, y, col)

    # Carved almond eye recess & brow on sculpted flamingo head, plus wing-feather relief lines
    set_px(img, 6, 12, pink[5])
    set_px(img, 6, 13, pink[1])
    set_px(img, 5, 16, pink[4])
    set_px(img, 6, 17, pink[1])

    # Carved wing feather tiers sweeping toward tail
    for wx, wy, wcol in [
        (15, 17, pink[2]), (16, 17, pink[2]), (17, 18, pink[2]), (18, 18, pink[2]), (19, 19, pink[2]), (20, 19, pink[2]), (21, 20, pink[2]), (22, 20, pink[1]),
        (15, 18, pink[5]), (16, 18, pink[4]), (17, 19, pink[4]), (18, 19, pink[4]), (19, 20, pink[4]), (20, 20, pink[3]),
        (18, 20, pink[2]), (19, 21, pink[2]), (20, 21, pink[2]), (21, 22, pink[1]), (22, 22, pink[1]), (23, 23, pink[1]), (24, 23, pink[1]), (25, 24, pink[1]),
    ]:
        if bird_mask[wy][wx] and not is_border4(bird_mask, wx, wy, w, h):
            set_px(img, wx, wy, wcol)

    # 5. Folded second leg carved in high relief against the lower body
    def in_folded_leg(px: float, py: float) -> bool:
        thigh = dist_to_seg_capsule(px, py, 18.0, 20.6, 1.45, 24.4, 24.6, 1.55) <= 0.0
        shin = dist_to_seg_capsule(px, py, 24.4, 24.6, 1.55, 14.2, 23.6, 1.45) <= 0.0
        tucked_foot = dist_to_seg_capsule(px, py, 14.2, 23.6, 1.4, 12.8, 22.8, 1.1) <= 0.0
        return thigh or shin or tucked_foot

    fleg_mask = make_mask(w, h, in_folded_leg)

    # Dark carved undercut crease directly above the folded horizontal leg & joint
    for x in range(13, 25):
        for y in range(19, 25):
            if not fleg_mask[y][x] and y + 1 < h and fleg_mask[y + 1][x] and bird_mask[y][x]:
                if not is_border4(bird_mask, x, y, w, h):
                    set_px(img, x, y, pink[1] if x < 20 else pink[0])

    for y in range(h):
        for x in range(w):
            if not fleg_mask[y][x]:
                continue
            # Outer silhouette outline where folded leg protrudes past body, relief shading inside
            outside_border = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or (not bird_mask[ny_i][nx_i] and not fleg_mask[ny_i][nx_i]):
                    outside_border = True
                    break
            if outside_border:
                set_px(img, x, y, pink[0])
            elif is_border4(fleg_mask, x, y, w, h) and y >= 25:
                set_px(img, x, y, pink[1])
            else:
                # Top edge of folded leg catches bright top-left light
                top_edge = not fleg_mask[y - 1][x]
                if top_edge:
                    col = pink[5] if x <= 19 else pink[4]
                elif y <= 23:
                    col = pink[4] if x <= 20 else pink[3]
                else:
                    col = pink[3] if x <= 18 else pink[2]
                set_px(img, x, y, col)

    return img


def build_kettledrum_pair() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    orange = PAL["orange"]
    rooftile = PAL["rooftile"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    wood = PAL["wood"]

    # 1. Ground contact shadow under low camelwood cradle
    shadow_mask = make_mask(
        w,
        h,
        lambda x, y: (3 <= x <= 44 and 27 <= y <= 29)
        or ((x - 4.0) / 3.2) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0
        or ((x - 26.5) / 3.8) ** 2 + ((y - 28.5) / 2.1) ** 2 <= 1.0
        or ((x - 43.5) / 3.0) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0,
    )
    draw_contact_shadow(img, shadow_mask)

    # 2. Rear horizontal camelwood cradle bar (visible in center gap & outer shoulders)
    back_wood = make_mask(w, h, lambda x, y: 2 <= x <= 45 and 14 <= y <= 18)
    for y in range(h):
        for x in range(w):
            if back_wood[y][x]:
                if is_border4(back_wood, x, y, w, h):
                    set_px(img, x, y, wood[0])
                elif y == 15:
                    set_px(img, x, y, wood[5] if x < 30 else wood[4])
                else:
                    set_px(img, x, y, wood[2] if x < 30 else wood[1])

    # Helper to draw one hammered copper kettledrum with blue belly lacing & cream hide top
    def draw_kettledrum(cx: float, cy: float, rx: float, ry: float, bowl_depth: float, lace_anchors_top: list[int], lace_anchors_bot: list[int]):
        def bowl_hw(py: float) -> float:
            t = max(0.0, (py - cy) / bowl_depth)
            if t > 1.0:
                return -1.0
            return (rx - 0.2) * math.sqrt(max(0.0, 1.0 - 0.84 * (t ** 1.85)))

        def in_bowl(x: int, y: int) -> bool:
            in_top = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
            if y < cy:
                return in_top
            hw = bowl_hw(y)
            return in_top or (hw > 0.0 and abs(x - cx) <= hw)

        bmask = make_mask(w, h, in_bowl)

        # Copper ramp from dark shadow to bright specular hammered facet
        copper_shades = [orange[1], rooftile[2], rooftile[3], orange[2], rooftile[4], orange[3], orange[4], orange[5]]

        for y in range(h):
            for x in range(w):
                if not bmask[y][x]:
                    continue
                if is_border4(bmask, x, y, w, h):
                    set_px(img, x, y, orange[0])
                    continue
                nx = (x - cx) / rx
                ny = max(0.0, (y - cy) / bowl_depth)
                nz = math.sqrt(max(0.06, 1.0 - min(0.94, nx * nx + 0.55 * ny * ny)))
                lit = -0.64 * nx - 0.36 * ny + 0.67 * nz

                # Staggered 2x2 hammered copper dimple facets
                cell_x = (x + (y % 2)) // 2
                cell_y = y // 2
                facet = (((cell_x * 7 + cell_y * 13) % 5) - 2) * 0.055
                lit_f = lit + facet

                idx = int(round((lit_f + 0.35) / 1.32 * (len(copper_shades) - 1)))
                idx = max(0, min(len(copper_shades) - 1, idx))
                set_px(img, x, y, copper_shades[idx])

        # Blue belly lacing: lower horizontal tension strap + zigzag V-cords + rim knots
        def blue_for_x(px: int) -> tuple[int, int, int, int]:
            nx = (px - cx) / rx
            if nx < -0.42:
                return blue[5]
            elif nx < 0.02:
                return blue[4]
            elif nx < 0.38:
                return blue[3]
            elif nx < 0.68:
                return blue[2]
            else:
                return blue[1]

        def y_rim_front(px: float) -> int:
            u = max(-0.98, min(0.98, (px - cx) / rx))
            return int(round(cy + ry * math.sqrt(max(0.0, 1.0 - u * u)))) + 1

        def y_band_front(px: float) -> int:
            u = max(-0.98, min(0.98, (px - cx) / (rx * 0.85)))
            base_y = cy + bowl_depth * 0.80
            return int(round(base_y + 1.1 * math.sqrt(max(0.0, 1.0 - u * u))))

        # Draw lower blue belly band
        for x in range(int(cx - rx), int(cx + rx) + 1):
            yb = y_band_front(x)
            if 0 <= x < w and 0 <= yb < h and bmask[yb][x] and not is_border4(bmask, x, yb, w, h):
                set_px(img, x, yb, blue_for_x(x))

        # Draw zigzag V-lacing cords between rim anchor knots and lower band vertices
        for i, xb in enumerate(lace_anchors_bot):
            yb = y_band_front(xb)
            for xt in (lace_anchors_top[i], lace_anchors_top[i + 1]):
                yt = y_rim_front(xt)
                for lx, ly in iter_line(xt, yt, xb, yb):
                    if 0 <= lx < w and 0 <= ly < h and bmask[ly][lx] and not is_border4(bmask, lx, ly, w, h):
                        set_px(img, lx, ly, blue_for_x(lx))

        # Blue anchor knots just under the rawhide collar
        for xt in lace_anchors_top:
            yt = y_rim_front(xt)
            if 0 <= xt < w and 0 <= yt < h and bmask[yt][xt] and not is_border4(bmask, xt, yt, w, h):
                set_px(img, xt, yt, blue_for_x(xt))

        # Cream stretched hide top + rolled rawhide collar skirt
        def in_hide(x: int, y: int) -> bool:
            top_head = ((x - cx) / (rx + 0.35)) ** 2 + ((y - cy) / (ry + 0.25)) ** 2 <= 1.0
            collar = y >= cy and ((x - cx) / (rx + 0.35)) ** 2 + ((y - (cy + 0.9)) / (ry + 0.35)) ** 2 <= 1.0
            return top_head or collar

        hmask = make_mask(w, h, in_hide)
        for y in range(h):
            for x in range(w):
                if not hmask[y][x]:
                    continue
                if is_border4(hmask, x, y, w, h):
                    # Crisp dark ramp outline around hide head & rolled collar
                    set_px(img, x, y, cream[0] if (y >= cy or x >= cx) else cream[1])
                    continue

                nx = (x - cx) / rx
                ny = (y - cy) / ry
                r2 = nx * nx + ny * ny

                if r2 > 0.78:
                    # Rolled rawhide collar rim with subtle braided stitch alternation
                    braid = (x + y) % 2 == 0
                    if nx + ny < -0.25:
                        col = cream[6]
                    elif nx < 0.25:
                        col = cream[5] if braid else cream[4]
                    else:
                        col = cream[3] if braid else cream[2]
                elif r2 < 0.14:
                    # Subtle central mallet-strike patina oval
                    col = cream[4] if (x + y) % 2 == 0 else cream[3]
                else:
                    lit = -0.55 * nx - 0.55 * ny
                    if lit > 0.28:
                        col = cream[6]
                    elif lit > -0.05:
                        col = cream[5]
                    elif lit > -0.38:
                        col = cream[4]
                    else:
                        col = cream[3]
                set_px(img, x, y, col)

    # 3. Draw Large Left Kettledrum & Smaller Right Kettledrum
    draw_kettledrum(
        cx=14.5,
        cy=9.5,
        rx=10.5,
        ry=5.1,
        bowl_depth=16.0,
        lace_anchors_top=[5, 9, 13, 17, 21, 24],
        lace_anchors_bot=[7, 11, 15, 19, 22],
    )
    draw_kettledrum(
        cx=35.5,
        cy=11.5,
        rx=7.8,
        ry=3.9,
        bowl_depth=13.2,
        lace_anchors_top=[29, 32, 35, 39, 42],
        lace_anchors_bot=[30, 34, 37, 40],
    )

    # 4. Front Low Camelwood Cradle (3 carved posts/feet + twin curved saddle rails)
    def rail1_top(x: int) -> int:
        t = max(0.0, min(1.0, (x - 5.0) / 20.0))
        return int(round(22.0 + 2.3 * math.sin(math.pi * t)))

    def rail2_top(x: int) -> int:
        t = max(0.0, min(1.0, (x - 28.0) / 15.0))
        return int(round(21.4 + 2.1 * math.sin(math.pi * t)))

    def in_front_cradle(x: int, y: int) -> bool:
        # Left post & flared block foot
        if 1 <= x <= 5 and 15 <= y <= 28:
            return True
        if x == 6 and 26 <= y <= 28:
            return True
        # Center divider saddle post & flared foot
        if 25 <= x <= 28 and 16 <= y <= 29:
            return True
        if x in (24, 29) and 27 <= y <= 29:
            return True
        # Right post & flared foot
        if 43 <= x <= 46 and 16 <= y <= 28:
            return True
        if x == 42 and 26 <= y <= 28:
            return True
        # Left curved low saddle rail beneath large drum
        if 5 < x < 25:
            rt = rail1_top(x)
            if rt <= y <= rt + 3:
                return True
        # Right curved low saddle rail beneath smaller drum
        if 28 < x < 43:
            rt = rail2_top(x)
            if rt <= y <= rt + 3:
                return True
        return False

    cradle_mask = make_mask(w, h, in_front_cradle)
    for y in range(h):
        for x in range(w):
            if not cradle_mask[y][x]:
                continue
            if is_border4(cradle_mask, x, y, w, h):
                set_px(img, x, y, wood[0])
                continue

            # Visible 3/4 top bevel plane on post caps & curved saddle rails
            is_top_bevel = not cradle_mask[y - 1][x] or (y - 1 >= 0 and is_border4(cradle_mask, x, y - 1, w, h))
            grain = ((x * 3 + y * 7) % 5 == 0)

            if is_top_bevel:
                if x < 18:
                    col = wood[6]
                elif x < 36:
                    col = wood[5]
                else:
                    col = wood[4]
            elif x <= 5:
                col = wood[5] if x == 2 else (wood[4] if x == 3 else wood[3])
            elif 25 <= x <= 28:
                col = wood[5] if x == 26 else (wood[3] if grain else wood[4])
            elif x >= 43:
                col = wood[3] if x == 44 else wood[2]
            else:
                # Curved horizontal camelwood rails
                if x < 16 or (28 < x < 35):
                    col = wood[3] if grain else wood[4]
                elif x < 22 or (35 <= x < 40):
                    col = wood[2] if grain else wood[3]
                else:
                    col = wood[2]
            set_px(img, x, y, col)

    # Wooden mortise dowel pins on the three upright camelwood posts
    for px_d, py_d in [(3, 23), (26, 24), (44, 23)]:
        set_px(img, px_d, py_d, wood[6] if px_d < 40 else wood[5])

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-bread-dome", (32, 32), build_bread_dome()),
        ("fa-desert-flamingo-statue", (32, 48), build_flamingo_statue()),
        ("fa-caravan-kettledrum-pair", (48, 32), build_kettledrum_pair()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()