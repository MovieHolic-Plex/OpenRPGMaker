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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp
}


def put(px, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = hex_to_rgba(hex_color)


def hline(px, x0: int, x1: int, y: int, hex_color: str) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(px, x, y, hex_color)


def vline(px, x: int, y0: int, y1: int, hex_color: str) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(px, x, y, hex_color)


def lerp_curve(pts: list[tuple[int, int]], x: int) -> int:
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
            return int(round(y0 + t * (y1 - y0)))
    return pts[-1][1]


def is_mask_boundary(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_icebound_handbell() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    glass = PALETTE["glass"]
    brass = PALETTE["yellow"]
    red = PALETTE["red"]
    wood = PALETTE["wood"]
    shd = PALETTE["pavement"]

    # 1. Low wedge of blue ice sloping uphill toward top-right (3/4 top-down)
    top_pts = [(2, 18), (8, 14), (15, 11), (23, 9), (26, 9), (29, 12)]
    ridge_pts = [(2, 21), (8, 23), (13, 24), (19, 23), (24, 19), (29, 15)]
    bot_pts = [(2, 25), (8, 27), (13, 28), (20, 27), (25, 24), (29, 21)]

    top_y = {x: lerp_curve(top_pts, x) for x in range(2, 30)}
    ridge_y = {x: lerp_curve(ridge_pts, x) for x in range(2, 30)}
    bot_y = {x: lerp_curve(bot_pts, x) for x in range(2, 30)}

    # Contact shadow under ice wedge
    for x in range(3, 29):
        put(px, x, bot_y[x] + 1, shd[0])
        if 7 <= x <= 23:
            put(px, x, bot_y[x] + 2, shd[1])
    put(px, 29, bot_y[29] + 1, shd[1])

    ice_mask: set[tuple[int, int]] = set()
    for x in range(2, 30):
        for y in range(top_y[x], bot_y[x] + 1):
            ice_mask.add((x, y))

    for x, y in ice_mask:
        if is_mask_boundary(ice_mask, x, y):
            put(px, x, y, glass[0])
            continue

        if y <= ridge_y[x]:
            # Sloping top plane of the ice wedge
            if y == ridge_y[x]:
                put(px, x, y, glass[6] if x <= 25 else glass[5])
            elif y == top_y[x] + 1 and x <= 17:
                put(px, x, y, glass[6])
            elif x + y < 29:
                put(px, x, y, glass[5])
            elif x < 23:
                put(px, x, y, glass[4])
            else:
                put(px, x, y, glass[3])
        else:
            # Front faceted crystalline cliff faces
            if x <= 8:
                put(px, x, y, glass[4] if x == 8 else glass[3])
            elif x <= 19:
                put(px, x, y, glass[3] if y == ridge_y[x] + 1 else glass[2])
            elif x <= 24:
                if x == 20:
                    put(px, x, y, glass[4])
                elif x <= 21:
                    put(px, x, y, glass[2])
                else:
                    put(px, x, y, glass[1])
            else:
                put(px, x, y, glass[1])

    # Crisp internal ice fracture lines on top plane
    for dx in range(4):
        if (5 + dx, 17 + dx) in ice_mask and not is_mask_boundary(ice_mask, 5 + dx, 17 + dx):
            put(px, 5 + dx, 17 + dx, glass[6])
        if (22 + dx, 11 + dx) in ice_mask and not is_mask_boundary(ice_mask, 22 + dx, 11 + dx):
            put(px, 22 + dx, 11 + dx, glass[5])
            put(px, 22 + dx, 12 + dx, glass[3])

    # Axis from forward-facing mouth (11.5, 18.8) uphill to handle knob (25.2, 4.2)
    ux, uy = 0.684, -0.729
    vx, vy = -0.729, -0.684  # Points toward top-left light

    # 2. Red handle pointing uphill (toward top-right)
    handle_mask: set[tuple[int, int]] = set()
    for step in range(45):
        s = step / 44.0
        cx = 19.6 + 5.6 * s
        cy = 10.1 - 5.9 * s
        if s < 0.25:
            rh = 1.65
        elif s < 0.65:
            rh = 1.65 + 0.48 * math.sin(((s - 0.25) / 0.40) * math.pi)
        elif s < 0.80:
            rh = 1.55
        else:
            rh = 2.35
            cx, cy = 25.2, 4.2
        for y in range(1, 15):
            for x in range(16, 30):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rh ** 2:
                    handle_mask.add((x, y))

    for x, y in handle_mask:
        if is_mask_boundary(handle_mask, x, y):
            put(px, x, y, red[0])
        else:
            pv = (x - 19.6) * vx + (y - 10.1) * vy
            if pv > 0.85:
                put(px, x, y, red[5])
            elif pv > 0.22:
                put(px, x, y, red[4])
            elif pv > -0.45:
                put(px, x, y, red[3])
            elif pv > -1.05:
                put(px, x, y, red[2])
            else:
                put(px, x, y, red[1])
    # Specular glint on finial knob top-left
    put(px, 24, 3, red[5])
    put(px, 25, 3, red[5])

    # 3. Brass ferrule collar at crown
    ferrule_mask: set[tuple[int, int]] = set()
    fcx, fcy = 18.9, 10.8
    for y in range(7, 15):
        for x in range(15, 23):
            du = (x - fcx) * ux + (y - fcy) * uy
            dv = (x - fcx) * vx + (y - fcy) * vy
            if (dv / 2.45) ** 2 + (du / 1.45) ** 2 <= 1.0:
                ferrule_mask.add((x, y))

    for x, y in ferrule_mask:
        if is_mask_boundary(ferrule_mask, x, y):
            put(px, x, y, brass[0])
        else:
            dv = (x - fcx) * vx + (y - fcy) * vy
            if dv > 0.7:
                put(px, x, y, brass[5])
            elif dv > 0.0:
                put(px, x, y, brass[4])
            elif dv > -0.8:
                put(px, x, y, brass[2])
            else:
                put(px, x, y, brass[1])

    # 4. Overturned brass handbell body
    bell_mask: set[tuple[int, int]] = set()
    for step in range(65):
        t = step / 64.0
        cx = 18.0 - 6.5 * t
        cy = 11.8 + 7.0 * t
        if t < 0.20:
            r = 2.2 + 2.1 * math.sqrt(t / 0.20)
        elif t < 0.65:
            r = 4.3 + 1.0 * ((t - 0.20) / 0.45)
        else:
            r = 5.3 + 2.35 * (((t - 0.65) / 0.35) ** 1.55)
        ru = 0.66 * r
        for y in range(6, 28):
            for x in range(3, 25):
                du = (x - cx) * ux + (y - cy) * uy
                dv = (x - cx) * vx + (y - cy) * vy
                if (dv / r) ** 2 + (du / ru) ** 2 <= 1.0:
                    bell_mask.add((x, y))

    # Recessed shadow pocket in ice where bell wedges in
    for x, y in bell_mask:
        if (x + 1, y + 1) in ice_mask and (x + 1, y + 1) not in bell_mask:
            if not is_mask_boundary(ice_mask, x + 1, y + 1):
                put(px, x + 1, y + 1, glass[1])

    for x, y in bell_mask:
        if is_mask_boundary(bell_mask, x, y):
            put(px, x, y, brass[0])
        else:
            nv = ((x - 14.75) * vx + (y - 15.3) * vy) / 5.8
            if nv > 0.56:
                put(px, x, y, brass[5])
            elif nv > 0.20:
                put(px, x, y, brass[4])
            elif nv > -0.18:
                put(px, x, y, brass[3])
            elif nv > -0.55:
                put(px, x, y, brass[2])
            else:
                put(px, x, y, brass[1])

    # 5. Flared rim & forward-facing dark mouth
    mcx, mcy = 11.5, 18.8
    icx, icy = 11.3, 19.0
    outer_mouth: set[tuple[int, int]] = set()
    inner_mouth: set[tuple[int, int]] = set()
    for y in range(11, 27):
        for x in range(3, 21):
            du_o = (x - mcx) * ux + (y - mcy) * uy
            dv_o = (x - mcx) * vx + (y - mcy) * vy
            if (dv_o / 7.65) ** 2 + (du_o / (0.66 * 7.65)) ** 2 <= 1.0:
                outer_mouth.add((x, y))
            du_i = (x - icx) * ux + (y - icy) * uy
            dv_i = (x - icx) * vx + (y - icy) * vy
            if (dv_i / 5.45) ** 2 + (du_i / (0.66 * 5.45)) ** 2 <= 1.0:
                inner_mouth.add((x, y))

    all_bell = bell_mask | outer_mouth
    for x, y in outer_mouth - inner_mouth:
        if is_mask_boundary(all_bell, x, y):
            put(px, x, y, brass[0])
        else:
            dv = (x - mcx) * vx + (y - mcy) * vy
            du = (x - mcx) * ux + (y - mcy) * uy
            touches_inner = any((x + dx, y + dy) in inner_mouth for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if touches_inner and dv < 0.2:
                put(px, x, y, brass[0])
            elif dv > 2.2 or (dv > 0.5 and du > 1.2):
                put(px, x, y, brass[5])
            elif dv > 0.0:
                put(px, x, y, brass[4])
            elif dv > -2.5:
                put(px, x, y, brass[3])
            elif dv > -4.8:
                put(px, x, y, brass[2])
            else:
                put(px, x, y, brass[1])

    # Deep dark hollow mouth facing forward
    for x, y in inner_mouth:
        dv = (x - icx) * vx + (y - icy) * vy
        if dv > -0.4:
            put(px, x, y, wood[0])
        elif dv > -2.4:
            put(px, x, y, brass[0])
        else:
            put(px, x, y, brass[1])

    # Brass clapper ball inside the dark mouth
    put(px, 13, 18, brass[1])
    put(px, 12, 19, brass[4])
    put(px, 13, 19, brass[3])
    put(px, 12, 20, brass[3])
    put(px, 13, 20, brass[2])
    put(px, 14, 20, brass[2])
    put(px, 12, 21, brass[1])
    put(px, 13, 21, brass[1])
    put(px, 14, 21, brass[0])

    # 6. Foreground frost/ice lip overlapping lower-right flank so bell sits wedged in ice
    wedge_lip = [
        (17, 22, glass[6]), (18, 21, glass[6]), (19, 19, glass[6]),
        (20, 18, glass[6]), (21, 17, glass[6]), (22, 16, glass[5]),
        (18, 22, glass[4]), (19, 20, glass[5]), (19, 21, glass[4]), (19, 22, glass[4]),
        (20, 19, glass[5]), (20, 20, glass[4]), (20, 21, glass[4]),
        (21, 18, glass[4]), (21, 19, glass[4]), (21, 20, glass[3]),
        (22, 17, glass[4]), (22, 18, glass[3]),
    ]
    for wx, wy, wc in wedge_lip:
        put(px, wx, wy, wc)

    return img


def draw_snowball_bucket_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    red = PALETTE["red"]
    snow = PALETTE["coolwhite"]
    leather = PALETTE["wood"]
    brass = PALETTE["yellow"]
    shd = PALETTE["pavement"]

    # 1. Contact shadow under wooden tub
    for y in range(26, 31):
        for x in range(6, 26):
            d = ((x - 15.5) / 9.6) ** 2 + ((y - 27.6) / 2.5) ** 2
            if d <= 0.72:
                put(px, x, y, shd[0])
            elif d <= 1.0:
                put(px, x, y, shd[1])

    # 2. Red wooden back tub body (slightly tapered stave frustum in 3/4 top-down)
    tub_mask: set[tuple[int, int]] = set()
    for y in range(7, 29):
        for x in range(5, 27):
            in_top = ((x - 15.5) / 10.5) ** 2 + ((y - 11.0) / 4.0) ** 2 <= 1.0
            in_bot = ((x - 15.5) / 8.5) ** 2 + ((y - 25.4) / 2.6) ** 2 <= 1.0
            in_mid = False
            if 11 <= y <= 25:
                t = (y - 11.0) / 14.4
                rx_y = 10.5 - 2.0 * t
                if abs(x - 15.5) <= rx_y:
                    in_mid = True
            if in_top or in_bot or in_mid:
                tub_mask.add((x, y))

    for x, y in tub_mask:
        if is_mask_boundary(tub_mask, x, y):
            put(px, x, y, red[0])
            continue

        t = max(0.0, min(1.0, (y - 11.0) / 14.4))
        rx_y = 10.5 - 2.0 * t
        ry_y = 4.0 - 1.4 * t
        u = (x - 15.5) / rx_y

        # Base cylindrical shading (top-left light)
        if u < -0.74:
            shade_idx = 3
        elif u < -0.15:
            shade_idx = 4
        elif u < 0.30:
            shade_idx = 3
        elif u < 0.68:
            shade_idx = 2
        else:
            shade_idx = 1

        # Vertical stave grooves
        for u_stave in (-0.60, -0.20, 0.22, 0.62):
            if abs(u - u_stave) < (0.52 / rx_y):
                shade_idx = max(1, shade_idx - 1)
                break

        # Two subtle horizontal wooden tub binding bands curving with cylinder
        y_arc1 = 15.0 + 2.8 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
        y_arc2 = 22.0 + 2.4 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
        if abs(y - y_arc1) < 0.55 or abs(y - y_arc2) < 0.55:
            shade_idx = max(1, shade_idx - 1)
        elif abs(y - (y_arc1 - 1.0)) < 0.5 and u < 0.15:
            shade_idx = min(5, shade_idx + 1)

        put(px, x, y, red[shade_idx])

    # Tub open interior cavity before snowballs
    for y in range(8, 15):
        for x in range(6, 26):
            if ((x - 15.5) / 8.8) ** 2 + ((y - 11.0) / 2.8) ** 2 <= 1.0:
                if y >= 11:
                    put(px, x, y, snow[2])
                else:
                    put(px, x, y, red[0] if x < 17 else red[1])

    # Back half of top wooden rim
    for y in range(7, 12):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 10.5) ** 2 + ((y - 11.0) / 4.0) ** 2
            d_in = ((x - 15.5) / 8.8) ** 2 + ((y - 11.0) / 2.8) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                if is_mask_boundary(tub_mask, x, y):
                    put(px, x, y, red[0])
                elif x < 14:
                    put(px, x, y, red[4])
                elif x < 20:
                    put(px, x, y, red[3])
                else:
                    put(px, x, y, red[2])

    # 3. Three white snowballs rising clearly above the open rim
    def paint_snowball(cx: float, cy: float, r: float) -> None:
        ball_mask: set[tuple[int, int]] = set()
        for sy in range(0, 20):
            for sx in range(4, 28):
                if (sx - cx) ** 2 + (sy - cy) ** 2 <= r ** 2:
                    ball_mask.add((sx, sy))
        lx, ly = cx - 0.35 * r, cy - 0.35 * r
        for sx, sy in ball_mask:
            if is_mask_boundary(ball_mask, sx, sy):
                put(px, sx, sy, snow[0])
            else:
                dist = math.hypot(sx - lx, sy - ly) / r
                if dist < 0.40:
                    put(px, sx, sy, snow[5])
                elif dist < 0.74:
                    put(px, sx, sy, snow[4])
                elif dist < 1.05:
                    put(px, sx, sy, snow[3])
                elif dist < 1.28:
                    put(px, sx, sy, snow[2])
                else:
                    put(px, sx, sy, snow[1])

    # Back-top snowball first, then front-left and front-right snowballs
    paint_snowball(15.5, 6.2, 4.4)
    paint_snowball(10.8, 9.8, 4.25)
    paint_snowball(20.2, 9.8, 4.25)

    # 4. Redraw front arc of open wooden rim overlapping bottom of front snowballs
    for x in range(6, 26):
        u_out = (x - 15.5) / 10.5
        y_front_out = int(round(11.0 + 4.0 * math.sqrt(max(0.0, 1.0 - u_out * u_out))))
        if abs(x - 15.5) <= 8.8:
            u_in = (x - 15.5) / 8.8
            y_front_in = int(round(11.0 + 2.8 * math.sqrt(max(0.0, 1.0 - u_in * u_in))))
        else:
            y_front_in = 11

        # Crisp dark inner rim edge against snowballs
        if 7 <= x <= 24:
            put(px, x, y_front_in, red[0])

        # Lit top/front wooden rim lip
        for y in range(y_front_in + 1, y_front_out + 1):
            if is_mask_boundary(tub_mask, x, y):
                put(px, x, y, red[0])
            elif x < 14:
                put(px, x, y, red[5])
            elif x < 19:
                put(px, x, y, red[4])
            else:
                put(px, x, y, red[3])

        # Soft underside shadow beneath the rim overhang
        if (x, y_front_out + 1) in tub_mask and not is_mask_boundary(tub_mask, x, y_front_out + 1):
            put(px, x, y_front_out + 1, red[2] if x < 18 else red[1])

    # 5. Two broad leather carrying straps looped down the near side
    # Left strap (bows slightly left/outward in middle y=16..24, returns at y=25..26)
    for y in range(15, 27):
        if y in (15, 25, 26):
            x0 = 9
        else:
            x0 = 8
        put(px, x0, y, leather[0])
        put(px, x0 + 3, y, leather[0])
        if y == 26:
            put(px, x0 + 1, y, leather[0])
            put(px, x0 + 2, y, leather[0])
        elif y == 15:
            put(px, x0 + 1, y, brass[4])
            put(px, x0 + 2, y, leather[4])
        elif y <= 18:
            put(px, x0 + 1, y, leather[6])
            put(px, x0 + 2, y, leather[5])
            put(px, x0 + 4, y, red[0])  # Loop drop shadow on staves
        elif y <= 21:
            put(px, x0 + 1, y, leather[5])
            put(px, x0 + 2, y, leather[4])
            put(px, x0 + 4, y, red[0])
        elif y <= 24:
            put(px, x0 + 1, y, leather[4] if y == 22 else leather[3])
            put(px, x0 + 2, y, leather[3] if y == 22 else leather[2])
            put(px, x0 + 4, y, red[0])
        elif y == 25:
            put(px, x0 + 1, y, brass[3])
            put(px, x0 + 2, y, leather[2])

    # Right strap (bows slightly right/outward in middle y=16..24, returns at y=25..26)
    for y in range(15, 27):
        if y in (15, 25, 26):
            x0 = 19
        else:
            x0 = 20
        put(px, x0, y, leather[0])
        put(px, x0 + 3, y, leather[0])
        if y == 26:
            put(px, x0 + 1, y, leather[0])
            put(px, x0 + 2, y, leather[0])
        elif y == 15:
            put(px, x0 + 1, y, leather[4])
            put(px, x0 + 2, y, brass[4])
        elif y <= 18:
            put(px, x0 - 1, y, red[0])  # Inner loop gap shadow
            put(px, x0 + 1, y, leather[5])
            put(px, x0 + 2, y, leather[4])
        elif y <= 21:
            put(px, x0 - 1, y, red[0])
            put(px, x0 + 1, y, leather[4])
            put(px, x0 + 2, y, leather[3])
        elif y <= 24:
            put(px, x0 - 1, y, red[0])
            put(px, x0 + 1, y, leather[3] if y == 22 else leather[2])
            put(px, x0 + 2, y, leather[2] if y == 22 else leather[1])
        elif y == 25:
            put(px, x0 + 1, y, leather[2])
            put(px, x0 + 2, y, brass[3])

    return img


def draw_mitten_shaped_rug() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    blue = PALETTE["blue"]
    cream = PALETTE["cream"]
    shd = PALETTE["pavement"]

    # 1. Contact shadow beneath thumb front edge and square ribbed cuff
    thumb_shd = [(3, 19), (4, 20), (5, 21), (6, 21), (7, 22), (8, 22)]
    for sx, sy in thumb_shd:
        put(px, sx, sy, shd[0])
    hline(px, 10, 29, 28, shd[0])
    hline(px, 12, 28, 29, shd[1])
    put(px, 9, 28, shd[1])

    # 2. Rounded blue finger dome & upper palm (y=4..11)
    hline(px, 15, 22, 4, blue[0])
    dome_spans = {
        5: (13, 24),
        6: (12, 25),
        7: (11, 26),
        8: (10, 28),
        9: (10, 28),
        10: (10, 28),
        11: (10, 28),
    }
    for y, (xl, xr) in dome_spans.items():
        put(px, xl, y, blue[0])
        if y == 5:
            put(px, 14, y, blue[0])
            put(px, 23, y, blue[0])
            for x in range(15, 23):
                put(px, x, y, blue[5] if x < 19 else blue[4])
        elif y <= 7:
            put(px, xr, y, blue[0])
            if y == 7:
                put(px, 27, y, blue[0])
            for x in range(xl + 1, xr):
                if y == 6 and 14 <= x <= 18:
                    put(px, x, y, blue[5])
                elif x < 19:
                    put(px, x, y, blue[4])
                elif x < 24:
                    put(px, x, y, blue[3])
                else:
                    put(px, x, y, blue[2])
        else:
            # y in 8..11: includes 2px shaded right pile thickness edge at x=28..29
            put(px, 28, y, blue[1])
            put(px, 29, y, blue[0])
            for x in range(11, 28):
                if x == 11 and y <= 9:
                    put(px, x, y, blue[5])
                elif x <= 16:
                    c = blue[4] if (x + y) % 3 != 0 else blue[5]
                    put(px, x, y, c)
                elif x <= 24:
                    c = blue[3] if (x + y) % 4 != 0 else blue[4]
                    put(px, x, y, c)
                else:
                    put(px, x, y, blue[2])

    # 3. Broad cream stripe across the blue palm (y=12..16, wrapping down right pile wall y=13..17)
    for y in range(12, 17):
        if y <= 14:
            put(px, 10, y, cream[0])
        for x in range(11, 28):
            if y == 12:
                # Woven wool stitch top border
                if x >= 26:
                    put(px, x, y, cream[3])
                else:
                    put(px, x, y, cream[5] if x % 2 == 0 else cream[3])
            elif y == 16:
                # Woven wool stitch bottom border
                if x >= 26:
                    put(px, x, y, cream[2])
                else:
                    put(px, x, y, cream[4] if x % 2 == 1 else cream[3])
            else:
                # Broad cream wool core (y=13..15)
                if x <= 16:
                    put(px, x, y, cream[6] if (x + y) % 3 != 0 else cream[5])
                elif x <= 23:
                    put(px, x, y, cream[5] if (x + y) % 3 != 0 else cream[4])
                elif x <= 26:
                    put(px, x, y, cream[4])
                else:
                    put(px, x, y, cream[3])

    # Cream stripe wrapping down the thick right wool edge (3/4 rug depth)
    put(px, 28, 12, blue[1])
    put(px, 29, 12, blue[0])
    for y in range(13, 18):
        put(px, 28, y, cream[2] if y <= 14 else cream[1])
        put(px, 29, y, cream[0])

    # 4. Lower blue palm band between cream stripe and cuff (y=17..18)
    for y in (17, 18):
        for x in range(11, 28):
            if x <= 15:
                put(px, x, y, blue[4] if (x + y) % 2 == 0 else blue[3])
            elif x <= 25:
                put(px, x, y, blue[3])
            else:
                put(px, x, y, blue[2])
        if y == 18:
            put(px, 28, y, blue[1])
            put(px, 29, y, blue[0])

    # 5. One large thumb lobe on the left with clear V-cleft and 3px front wool pile edge
    hline(px, 4, 7, 10, blue[0])

    put(px, 3, 11, blue[0])
    hline(px, 4, 6, 11, blue[5])
    put(px, 7, 11, blue[4])
    put(px, 8, 11, blue[0])

    put(px, 2, 12, blue[0])
    hline(px, 3, 5, 12, blue[5])
    hline(px, 6, 7, 12, blue[4])
    put(px, 8, 12, blue[0])

    put(px, 2, 13, blue[0])
    hline(px, 3, 4, 13, blue[4])
    hline(px, 5, 8, 13, blue[3])
    put(px, 9, 13, blue[0])

    put(px, 2, 14, blue[0])
    for x in range(3, 9):
        put(px, x, 14, blue[4] if x in (4, 6) else blue[3])
    put(px, 9, 14, blue[2])
    put(px, 10, 14, blue[0])

    put(px, 2, 15, blue[0])
    put(px, 3, 15, blue[4])
    hline(px, 4, 9, 15, blue[3])
    put(px, 10, 15, blue[2])

    put(px, 2, 16, blue[0])
    put(px, 3, 16, blue[2])
    put(px, 4, 16, blue[4])
    hline(px, 5, 10, 16, blue[3])

    put(px, 2, 17, blue[0])
    put(px, 3, 17, blue[1])
    put(px, 4, 17, blue[2])
    hline(px, 5, 6, 17, blue[4])
    hline(px, 7, 10, 17, blue[3])

    put(px, 3, 18, blue[0])
    put(px, 4, 18, blue[1])
    hline(px, 5, 6, 18, blue[2])
    hline(px, 7, 9, 18, blue[4])
    put(px, 10, 18, blue[2])

    put(px, 4, 19, blue[0])
    hline(px, 5, 6, 19, blue[1])
    hline(px, 7, 8, 19, blue[2])

    hline(px, 5, 6, 20, blue[0])
    hline(px, 7, 8, 20, blue[1])

    hline(px, 7, 8, 21, blue[0])

    # 6. Square ribbed cuff (x=9..29, top plane y=19..23, thick front vertical ribbed face y=24..27)
    vline(px, 9, 19, 27, blue[0])
    vline(px, 28, 19, 26, blue[1])
    vline(px, 29, 19, 27, blue[0])
    hline(px, 9, 29, 27, blue[0])

    furrows = {12, 15, 18, 21, 24}
    left_ribs = {10, 13, 16, 19, 22, 25}

    # Recessed cuff seam at y=19
    for x in range(10, 28):
        put(px, x, 19, blue[1] if (x in furrows or x == 27) else blue[2])

    # Ribbed cuff top surface (y=20..23) and thick vertical front edge (y=24..26)
    for x in range(10, 28):
        if x in furrows:
            for y in range(20, 24):
                put(px, x, y, blue[2] if x <= 18 else blue[1])
            put(px, x, 24, blue[1])
            put(px, x, 25, blue[1])
            put(px, x, 26, blue[0])
        elif x == 27:
            for y in range(20, 24):
                put(px, x, y, blue[2])
            for y in range(24, 27):
                put(px, x, y, blue[1])
        elif x in left_ribs:
            for y in range(20, 23):
                put(px, x, y, blue[4] if x <= 19 else blue[3])
            # Front 90-degree bend ridge highlight at y=23
            put(px, x, 23, blue[5] if x <= 16 else blue[4])
            # Front vertical wool rib face
            put(px, x, 24, blue[3] if x <= 16 else blue[2])
            put(px, x, 25, blue[2])
            put(px, x, 26, blue[2] if x <= 13 else blue[1])
        else:
            for y in range(20, 23):
                put(px, x, y, blue[3] if x <= 20 else blue[2])
            put(px, x, 23, blue[4] if x <= 17 else blue[3])
            put(px, x, 24, blue[2] if x <= 20 else blue[1])
            put(px, x, 25, blue[2] if x <= 14 else blue[1])
            put(px, x, 26, blue[1])

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    px = img.load()
    opaque = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep explicit PIL drawing support ready if needed
    _ = ImageDraw

    sprites = {
        "fa-icebound-handbell": draw_icebound_handbell(),
        "fa-snowball-bucket-seat": draw_snowball_bucket_seat(),
        "fa-mitten-shaped-rug": draw_mitten_shaped_rug(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()