import math
import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int], w: int = 32, h: int = 32) -> None:
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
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
                raise ValueError(
                    f"{sprite_id}: invalid RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


# ---------------------------------------------------------------------------
# Sprite 1: fa-temple-sunburst-emblem
# ---------------------------------------------------------------------------
def in_sunburst_disk(x: float, y: float, cx: float, cy: float) -> tuple[bool, float, float]:
    dx = x - cx
    dy = (y - cy) * 1.04
    r = math.hypot(dx, dy)
    if r == 0.0:
        return True, 0.0, 0.0
    ang = math.atan2(dy, dx)
    step = math.pi / 4.0
    k = round(ang / step)
    ray_ang = k * step
    rel = ang - ray_ang
    u = r * math.cos(rel)
    v = abs(r * math.sin(rel))
    r_tip = 11.3
    r_val = 7.6
    u_val = r_val * math.cos(math.pi / 8.0)
    v_val = r_val * math.sin(math.pi / 8.0)
    u_limit = r_tip - (r_tip - u_val) * (v / v_val)
    inside = (u <= u_limit) and (r <= r_tip + 0.1)
    return inside, r, ang


def draw_sunburst_emblem() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    ora = PAL["orange"]
    brk = PAL["brick"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the squat red stone foot
    hline(img, 7, 24, 30, ink[0])
    hline(img, 5, 26, 29, ink[0])
    put(img, 5, 29, asp[1])
    put(img, 26, 29, asp[1])
    hline(img, 4, 27, 28, asp[1])

    # 2. Rear half of the squat red stone foot 3/4 top plane
    hline(img, 7, 24, 21, brk[0])
    hline(img, 6, 25, 22, brk[4])
    for x in range(16, 25):
        put(img, x, 22, brk[3])
    put(img, 6, 22, brk[0])
    put(img, 25, 22, brk[0])

    # 3. Solid gilt sun disk in 3/4 top-down view (extruded top thickness + faceted front)
    cx = 15.5
    cy_front = 13.8
    cy_back = 11.6

    front_mask = [[False] * 32 for _ in range(32)]
    slab_mask = [[False] * 32 for _ in range(32)]

    for y in range(32):
        if y > 24:
            continue
        for x in range(32):
            f_in, _, _ = in_sunburst_disk(x, y, cx, cy_front)
            if f_in and y <= 24:
                front_mask[y][x] = True
                slab_mask[y][x] = True
            else:
                for t in (0.0, 0.33, 0.66, 1.0):
                    cy_mid = cy_back + t * (cy_front - cy_back)
                    m_in, _, _ = in_sunburst_disk(x, y, cx, cy_mid)
                    if m_in and y <= 23:
                        slab_mask[y][x] = True
                        break

    for y in range(32):
        for x in range(32):
            if not slab_mask[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not slab_mask[ny][nx]:
                    is_outline = True
                    break

            if is_outline:
                put(img, x, y, yel[0])
                continue

            if not front_mask[y][x]:
                if x <= 14:
                    put(img, x, y, yel[5])
                elif x <= 19:
                    put(img, x, y, yel[4])
                else:
                    put(img, x, y, yel[3])
            else:
                if y > 0 and not front_mask[y - 1][x]:
                    put(img, x, y, yel[5] if x <= 17 else yel[4])
                    continue

                _, r, ang = in_sunburst_disk(x, y, cx, cy_front)
                dx = x - cx
                dy = y - cy_front

                if r >= 6.8:
                    step = math.pi / 4.0
                    k = round(ang / step)
                    ray_ang = k * step
                    rel = ang - ray_ang
                    if abs(rel) > 0.31:
                        put(img, x, y, yel[1] if (dx + dy > 0) else yel[2])
                    else:
                        n_ang = ray_ang + (0.48 if rel >= 0 else -0.48)
                        light = -(math.cos(n_ang) * 0.72 + math.sin(n_ang) * 0.69)
                        if light > 0.55:
                            put(img, x, y, yel[5] if r > 8.5 else yel[4])
                        elif light > 0.10:
                            put(img, x, y, yel[4])
                        elif light > -0.35:
                            put(img, x, y, yel[3])
                        else:
                            put(img, x, y, yel[2] if r < 9.2 else yel[1])
                elif r >= 6.0:
                    if dx + dy < -1.0:
                        put(img, x, y, yel[2])
                    elif dx + dy > 2.5:
                        put(img, x, y, yel[4])
                    else:
                        put(img, x, y, yel[1])
                else:
                    diag = dx + dy
                    if -2.4 <= diag <= -0.3 and dx < 1.5:
                        put(img, x, y, yel[5])
                    elif diag < 1.2:
                        put(img, x, y, yel[4])
                    elif diag < 3.5:
                        put(img, x, y, yel[3])
                    else:
                        put(img, x, y, yel[2])

    # 4. Smooth amber boss protruding forward on the center of the gilt disk
    bcx, bcy = 15.5, 14.1
    for y in range(10, 21):
        for x in range(11, 22):
            if math.hypot(x - (bcx + 0.8), y - (bcy + 0.9)) <= 4.4:
                if math.hypot(x - bcx, y - bcy) > 4.25:
                    put(img, x, y, yel[1])

    for x in range(13, 19):
        if math.hypot(x - bcx, 9.6 - (bcy - 0.6)) <= 4.3:
            put(img, x, 9, ora[0])

    for y in range(9, 20):
        for x in range(10, 22):
            dx = x - bcx
            dy = y - bcy
            r = math.hypot(dx, dy)
            if r <= 4.35:
                if r > 3.55:
                    put(img, x, y, ora[0])
                else:
                    d_spec = math.hypot(dx + 1.3, dy + 1.4)
                    if d_spec <= 1.15:
                        put(img, x, y, ora[5])
                    elif d_spec <= 2.35:
                        put(img, x, y, ora[4])
                    elif r >= 2.75 and dx > 0.3 and dy > 0.3:
                        put(img, x, y, ora[3])
                    elif dx + dy > 1.7:
                        put(img, x, y, ora[1])
                    elif dx + dy > 0.4:
                        put(img, x, y, ora[2])
                    else:
                        put(img, x, y, ora[3])

    # 5. Front half of the squat red stone foot & mounting socket
    hline(img, 10, 21, 22, brk[0])
    for x in range(6, 26):
        if x in (6, 25):
            put(img, x, 23, brk[0])
        elif 10 <= x <= 21:
            put(img, x, 23, brk[5] if x <= 15 else brk[4])
        elif x < 10:
            put(img, x, 23, brk[5])
        else:
            put(img, x, 23, brk[3])

    put(img, 5, 24, brk[0])
    put(img, 26, 24, brk[0])
    for x in range(6, 26):
        if x <= 13:
            put(img, x, 24, brk[6])
        elif x <= 20:
            put(img, x, 24, brk[5])
        else:
            put(img, x, 24, brk[4])

    draw.rectangle([5, 25, 26, 28], fill=brk[3], outline=brk[0])
    for y in range(25, 28):
        for x in range(6, 26):
            if x <= 9:
                put(img, x, y, brk[4] if y == 25 else brk[3])
            elif x == 10:
                put(img, x, y, brk[1])
            elif 11 <= x <= 20:
                if y == 25:
                    put(img, x, y, brk[2])
                else:
                    put(img, x, y, brk[4] if x <= 15 else brk[3])
            elif x == 21:
                put(img, x, y, brk[1])
            else:
                put(img, x, y, brk[2] if x <= 23 else brk[1])

    put(img, 4, 28, brk[0])
    put(img, 27, 28, brk[0])
    for x in range(5, 27):
        if x <= 10:
            put(img, x, 28, brk[4])
        elif x <= 17:
            put(img, x, 28, brk[3])
        elif x <= 22:
            put(img, x, 28, brk[2])
        else:
            put(img, x, 28, brk[1])
    hline(img, 5, 26, 29, brk[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-temple-peacock-statue
# ---------------------------------------------------------------------------
def in_peacock_fan(x: float, y: float, cy_center: float) -> tuple[bool, float, float, int, float]:
    if y > 21.2:
        return False, 0.0, 0.0, 0, 0.0
    dx = x - 15.5
    dy = y - cy_center
    r = math.hypot(dx, dy * 1.02)
    if r == 0.0:
        return True, 0.0, 0.0, 0, 0.0

    theta = math.atan2(dx, -dy * 1.02)
    deg = math.degrees(theta)
    if abs(deg) > 106.0:
        if y >= 17.0 and abs(dx) <= 7.5 - (y - 17.0) * 0.6:
            return True, r, deg, 4 if dx > 0 else -4, 0.0
        return False, r, deg, 0, 0.0

    lobe = int(round(deg / 23.0))
    lobe = max(-4, min(4, lobe))
    d_deg = abs(deg - lobe * 23.0)
    r_max = 13.6 - 2.2 * ((min(11.5, d_deg) / 11.5) ** 1.65)
    return (r <= r_max), r, deg, lobe, d_deg


def draw_peacock_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    stn = PAL["stone"]
    tea = PAL["teal"]
    mid = PAL["midori"]
    cha = PAL["cha"]
    yel = PAL["yellow"]
    blu = PAL["blue"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the square plinth
    hline(img, 7, 24, 30, ink[0])
    hline(img, 5, 26, 29, ink[0])
    put(img, 5, 29, asp[1])
    put(img, 26, 29, asp[1])

    # 2. Square stone plinth in strict 3/4 top-down perspective
    top_rows = [
        (21, 7, 24),
        (22, 7, 24),
        (23, 6, 25),
        (24, 6, 25),
        (25, 5, 26),
    ]
    for y, x0, x1 in top_rows:
        put(img, x0, y, stn[0])
        put(img, x1, y, stn[0])
        if y == 21:
            hline(img, x0, x1, y, stn[0])
        elif y == 25:
            for x in range(x0 + 1, x1):
                if x <= 13:
                    put(img, x, y, stn[6])
                elif x <= 20:
                    put(img, x, y, stn[5])
                else:
                    put(img, x, y, stn[4])
        else:
            for x in range(x0 + 1, x1):
                if x <= 13:
                    put(img, x, y, stn[5])
                elif x <= 19:
                    put(img, x, y, stn[4])
                else:
                    put(img, x, y, stn[3])

    draw.rectangle([5, 26, 26, 29], fill=stn[2], outline=stn[0])
    for y in range(26, 28):
        for x in range(6, 26):
            if x <= 8:
                put(img, x, y, stn[4] if y == 26 else stn[3])
            elif 9 <= x <= 22:
                if y == 26:
                    put(img, x, y, stn[1])
                elif x == 9:
                    put(img, x, y, stn[1])
                elif x == 22:
                    put(img, x, y, stn[4])
                else:
                    put(img, x, y, stn[3] if x <= 15 else stn[2])
            else:
                put(img, x, y, stn[2] if x <= 24 else stn[1])

    for x in range(6, 26):
        if x <= 11:
            put(img, x, 28, stn[4])
        elif x <= 17:
            put(img, x, 28, stn[3])
        elif x <= 22:
            put(img, x, 28, stn[2])
        else:
            put(img, x, 28, stn[1])
    hline(img, 5, 26, 29, stn[0])

    # 3. High scalloped fan of patinated tail feathers
    cy_front = 16.0
    cy_back = 14.5
    fan_front = [[False] * 32 for _ in range(32)]
    fan_slab = [[False] * 32 for _ in range(32)]

    for y in range(22):
        for x in range(32):
            f_in, _, _, _, _ = in_peacock_fan(x, y, cy_front)
            if f_in:
                fan_front[y][x] = True
                fan_slab[y][x] = True
            else:
                for cy_m in (cy_back, (cy_back + cy_front) * 0.5):
                    b_in, _, _, _, _ = in_peacock_fan(x, y, cy_m)
                    if b_in:
                        fan_slab[y][x] = True
                        break

    for y in range(22):
        for x in range(32):
            if not fan_slab[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny == 22 and 9 <= x <= 22:
                    continue
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 22 or not fan_slab[ny][nx]:
                    is_outline = True
                    break

            if is_outline:
                put(img, x, y, tea[0])
                continue

            if not fan_front[y][x]:
                if x <= 13:
                    put(img, x, y, tea[5])
                elif x <= 19:
                    put(img, x, y, tea[4])
                else:
                    put(img, x, y, tea[3])
            else:
                if y > 0 and not fan_front[y - 1][x]:
                    put(img, x, y, tea[5] if x <= 16 else tea[4])
                    continue

                _, r, deg, lobe, d_deg = in_peacock_fan(x, y, cy_front)
                dx = x - 15.5
                dy = y - cy_front

                if math.hypot(dx - 0.5, (dy + 0.5) * 0.85) < 6.0:
                    put(img, x, y, tea[0] if dx > -0.5 else tea[1])
                    continue

                if d_deg > 9.0 and r > 6.2:
                    put(img, x, y, tea[1] if dx < 2 else tea[0])
                    continue

                if d_deg < 1.9 and 5.6 <= r <= 8.6:
                    put(img, x, y, cha[5] if dx < 0 else cha[3])
                    continue

                shade_val = -dx * 0.65 - dy * 0.75
                mottle = ((x * 7 + y * 13) % 5 == 0)
                if shade_val > 5.0:
                    put(img, x, y, mid[6] if mottle else tea[4])
                elif shade_val > 0.5:
                    put(img, x, y, mid[5] if mottle else tea[3])
                elif shade_val > -4.5:
                    put(img, x, y, tea[2])
                else:
                    put(img, x, y, tea[1])

    hline(img, 9, 22, 21, tea[0])
    hline(img, 9, 22, 22, stn[2])
    hline(img, 11, 20, 22, stn[1])
    hline(img, 12, 20, 23, stn[2])
    hline(img, 14, 18, 23, stn[1])

    for lobe in range(-4, 5):
        rad = math.radians(lobe * 23.0)
        ex = int(round(15.5 + 9.9 * math.sin(rad)))
        ey = int(round(cy_front - 9.7 * math.cos(rad)))
        ring_hi = yel[4] if lobe <= 0 else cha[5]
        ring_lo = cha[5] if lobe <= 0 else cha[3]
        put(img, ex, ey, blu[1])
        put(img, ex - 1, ey, ring_hi)
        put(img, ex + 1, ey, ring_lo)
        put(img, ex, ey - 1, ring_hi)
        put(img, ex, ey + 1, ring_lo)
        if lobe <= 1:
            put(img, ex - 1, ey - 1, tea[5])

    # 4. Small forward-projecting cast bronze peacock body on the plinth top plane
    body_rows = {
        15: (13, [cha[0], cha[6], cha[7], cha[6], cha[5], cha[0]]),
        16: (12, [cha[0], cha[6], cha[7], cha[6], cha[5], cha[4], cha[3], cha[0]]),
        17: (11, [cha[0], cha[6], cha[7], cha[6], cha[5], cha[5], cha[4], cha[2], cha[0]]),
        18: (11, [cha[0], cha[5], cha[6], cha[5], cha[5], cha[4], cha[3], cha[2], cha[0]]),
        19: (11, [cha[0], cha[4], cha[5], cha[4], cha[4], cha[3], cha[2], cha[1], cha[0]]),
        20: (12, [cha[0], cha[4], cha[3], cha[2], cha[2], cha[1], cha[0]]),
        21: (13, [cha[0], cha[1], cha[0], cha[1], cha[0]]),
    }
    for y, (x0, cols) in body_rows.items():
        for i, c in enumerate(cols):
            put(img, x0 + i, y, c)

    # Legs & claws gripping plinth top plane
    put(img, 13, 22, cha[5])
    put(img, 14, 22, cha[1])
    put(img, 13, 23, cha[6])
    put(img, 14, 23, cha[2])
    put(img, 12, 24, cha[4])
    put(img, 13, 24, cha[5])
    put(img, 14, 24, cha[0])

    put(img, 16, 22, cha[4])
    put(img, 17, 22, cha[1])
    put(img, 16, 23, cha[5])
    put(img, 17, 23, cha[2])
    put(img, 16, 24, cha[4])
    put(img, 17, 24, cha[3])
    put(img, 18, 24, cha[0])

    # Upright neck, head, beak, and 3-plume crown
    neck_pixels = [
        (14, 15, cha[6]), (15, 15, cha[5]), (16, 15, cha[3]),
        (13, 14, cha[0]), (14, 14, cha[7]), (15, 14, cha[5]), (16, 14, cha[3]), (17, 14, cha[0]),
        (13, 13, cha[0]), (14, 13, cha[6]), (15, 13, cha[5]), (16, 13, cha[2]), (17, 13, cha[0]),
        (13, 12, cha[0]), (14, 12, cha[6]), (15, 12, cha[4]), (16, 12, cha[0]),
        (13, 10, cha[0]), (14, 10, cha[7]), (15, 10, cha[6]), (16, 10, cha[0]),
        (11, 11, cha[0]), (12, 11, cha[6]), (13, 11, cha[7]), (14, 11, cha[1]), (15, 11, cha[5]), (16, 11, cha[0]),
        (11, 12, cha[0]), (12, 12, cha[4]),
        (14, 9, cha[0]), (15, 9, cha[0]),
        (14, 8, cha[5]), (15, 8, cha[6]), (16, 8, cha[4]),
        (13, 7, cha[6]), (15, 7, cha[5]), (17, 7, cha[5]),
        (15, 6, cha[7]),
    ]
    for x, y, c in neck_pixels:
        put(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-temple-harvest-horn
# ---------------------------------------------------------------------------
def measure_polyline_tube(
    x: float,
    y: float,
    pts: list[tuple[float, float, float, float]],
) -> tuple[bool, float, float, float, float]:
    best_norm = 999.0
    best_s = 0.0
    best_ny = 0.0
    best_nx = 0.0

    cum_s = 0.0
    total_segs = len(pts) - 1
    for i in range(total_segs):
        x0, y0, rx0, ry0 = pts[i]
        x1, y1, rx1, ry1 = pts[i + 1]
        vx, vy = x1 - x0, y1 - y0
        seg_len = math.hypot(vx, vy)
        if seg_len == 0.0:
            continue
        t = ((x - x0) * vx + (y - y0) * vy) / (seg_len * seg_len)
        t = max(0.0, min(1.0, t))
        cx = x0 + t * vx
        cy = y0 + t * vy
        rx = rx0 + t * (rx1 - rx0)
        ry = ry0 + t * (ry1 - ry0)
        dx = (x - cx) / max(0.4, rx)
        dy = (y - cy) / max(0.4, ry)
        nd = math.hypot(dx, dy)
        if nd < best_norm:
            best_norm = nd
            best_s = cum_s + t * seg_len
            best_nx = dx
            best_ny = dy
        cum_s += seg_len

    return (best_norm <= 1.0), best_norm, best_s, best_nx, best_ny


def draw_grape(img: Image.Image, cx: float, cy: float, r: float) -> None:
    ink = PAL["ink"]
    pnk = PAL["pink"]
    rft = PAL["rooftile"]
    wht = PAL["white"]

    x0, x1 = int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1))
    y0, y1 = int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                if d > r - 0.85:
                    put(img, x, y, ink[0])
                else:
                    dx, dy = x - cx, y - cy
                    if dx <= -0.25 and dy <= -0.25 and math.hypot(dx + 0.55, dy + 0.55) <= 0.72:
                        put(img, x, y, pnk[3] if ((int(cx + cy)) % 3 != 0) else wht[1])
                    elif dx + dy < -0.2:
                        put(img, x, y, pnk[2])
                    elif dx + dy < 0.8:
                        put(img, x, y, pnk[1])
                    else:
                        put(img, x, y, rft[1] if dx < 0.6 else ink[1])


def draw_apple(img: Image.Image, cx: float, cy: float, rx: float, ry: float, leaf_dir: int = 1) -> None:
    red = PAL["red"]
    wod = PAL["wood"]
    fol = PAL["foliage"]

    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    mask = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            taper = 1.0 - 0.08 * max(0.0, (y - cy) / ry)
            dy = (y - cy) / ry
            if dy < -0.45 and abs(dx) < 0.35:
                dy += 0.16 * (1.0 - abs(dx) / 0.35)
            d = math.hypot(dx / taper, dy)
            if d <= 1.0:
                mask[(x, y)] = (dx, dy, d)

    for (x, y), (dx, dy, _) in mask.items():
        is_edge = any((nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put(img, x, y, red[0])
        else:
            d_spec = math.hypot(dx + 0.38, dy + 0.38)
            if dy < -0.32 and abs(dx) < 0.25:
                put(img, x, y, red[1])
            elif d_spec <= 0.28:
                put(img, x, y, red[5])
            elif d_spec <= 0.62:
                put(img, x, y, red[4])
            elif dx + dy < 0.25:
                put(img, x, y, red[3])
            elif dx + dy < 0.72:
                put(img, x, y, red[2])
            else:
                put(img, x, y, red[1])

    sx = int(round(cx))
    sy = int(round(cy - ry))
    put(img, sx, sy + 1, wod[1])
    put(img, sx, sy, wod[3])
    put(img, sx + leaf_dir, sy, fol[4])
    put(img, sx + 2 * leaf_dir, sy, fol[5] if leaf_dir > 0 else fol[3])
    put(img, sx + leaf_dir, sy - 1, fol[1])


def draw_harvest_horn() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    yel = PAL["yellow"]
    ora = PAL["orange"]
    wod = PAL["wood"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows under horn body, flared mouth, and spilled fruit
    for y in range(21, 30):
        for x in range(2, 30):
            d_h = ((x - 21.5) / 7.2) ** 2 + ((y - 22.0) / 2.2) ** 2
            d_f = ((x - 11.5) / 10.2) ** 2 + ((y - 27.0) / 2.6) ** 2
            if d_h <= 1.0 or d_f <= 1.0:
                if min(d_h, d_f) < 0.72:
                    put(img, x, y, ink[0])
                else:
                    put(img, x, y, asp[1])

    # 2. Rear coil & upward-curling tip behind the flared mouth + front horn body
    rear_coil_pts = [
        (15.2, 1.8, 0.9, 0.9),
        (13.5, 2.7, 1.15, 1.15),
        (12.8, 4.5, 1.45, 1.45),
        (14.3, 6.7, 1.75, 1.75),
        (17.8, 8.2, 2.15, 2.15),
        (22.2, 8.6, 2.55, 2.55),
        (25.8, 10.3, 3.05, 3.05),
    ]

    front_body_pts = [
        (25.8, 10.3, 3.05, 3.05),
        (27.0, 13.2, 3.60, 3.60),
        (24.8, 16.4, 4.30, 4.25),
        (20.4, 17.8, 4.80, 4.70),
        (15.8, 17.4, 4.50, 4.80),
        (12.2, 16.8, 4.80, 7.10),
    ]

    def render_wicker_pass(pts_list, s_offset: float = 0.0, join_pt=None) -> None:
        mask = {}
        for y in range(32):
            for x in range(32):
                ok, nd, s, nx, ny = measure_polyline_tube(x, y, pts_list)
                if ok:
                    mask[(x, y)] = (nd, s + s_offset, nx, ny)

        for (x, y), (_, s, nx, ny) in mask.items():
            is_edge = False
            for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (qx, qy) not in mask:
                    if join_pt is not None and math.hypot(qx - join_pt[0], qy - join_pt[1]) <= join_pt[2]:
                        continue
                    is_edge = True
                    break

            if is_edge:
                put(img, x, y, yel[0])
                continue

            rib = int(round(s / 2.4))
            phi = math.atan2(ny, nx)
            strand = int(round((phi + 3.14) / 0.58))
            weave = 1 if ((rib + strand) % 2 == 0) else 0
            rib_groove = abs((s / 2.4) - rib) > 0.36

            light = -0.78 * ny - 0.35 * nx
            if rib_groove and light < 0.45:
                put(img, x, y, ora[2] if light > -0.2 else yel[1])
            elif light > 0.42:
                put(img, x, y, yel[5] if weave else yel[4])
            elif light > 0.02:
                put(img, x, y, yel[4] if weave else yel[3])
            elif light > -0.40:
                put(img, x, y, yel[3] if weave else yel[2])
            else:
                put(img, x, y, yel[2] if weave else yel[1])

    render_wicker_pass(rear_coil_pts, s_offset=0.0, join_pt=(25.8, 10.3, 3.2))
    render_wicker_pass(front_body_pts, s_offset=18.0, join_pt=(25.8, 10.3, 3.2))

    # 3. Wide flared braided wicker mouth & deep dark interior cavity
    mcx, mcy = 11.6, 16.8
    orx, ory = 5.0, 7.6
    irx, iry = 3.2, 5.5

    rim_mask = {}
    cav_mask = {}
    for y in range(8, 26):
        for x in range(5, 19):
            dx = x - mcx
            dy = y - mcy
            u = dx * 0.97 + dy * 0.18
            v = -dx * 0.18 + dy * 0.97
            do = math.hypot(u / orx, v / ory)
            di = math.hypot((u + 0.4) / irx, (v - 0.1) / iry)
            if di <= 1.0:
                cav_mask[(x, y)] = (u, v, di)
            elif do <= 1.0:
                rim_mask[(x, y)] = (u, v, do)

    for (x, y), (u, v, _) in rim_mask.items():
        is_outer = any(
            (nx, ny) not in rim_mask and (nx, ny) not in cav_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer:
            put(img, x, y, yel[0])
        else:
            ang = math.atan2(v, u)
            braid = int(round((ang + 3.14) / 0.42)) % 2 == 0
            light = -(0.55 * (u / orx) + 0.80 * (v / ory))
            if light > 0.30:
                put(img, x, y, yel[5] if braid else yel[4])
            elif light > -0.25:
                put(img, x, y, yel[4] if braid else yel[3])
            else:
                put(img, x, y, yel[3] if braid else yel[2])

    for (x, y), (u, v, di) in cav_mask.items():
        if di > 0.82:
            put(img, x, y, yel[0] if u > 0 else wod[1])
        elif u > 0.8 or v > 1.8:
            put(img, x, y, wod[1])
        else:
            put(img, x, y, wod[0])

    put(img, 9, 12, fol[1])
    put(img, 10, 12, fol[4])
    put(img, 9, 13, fol[3])
    put(img, 10, 13, fol[5])

    # 4. Spilling purple grapes & two red apples
    back_grapes = [
        (10.6, 14.2, 1.85),
        (12.6, 15.0, 1.85),
        (8.8, 16.0, 1.95),
        (11.0, 16.8, 1.95),
    ]
    for gx, gy, gr in back_grapes:
        draw_grape(img, gx, gy, gr)

    draw_apple(img, 14.0, 18.8, 2.95, 2.85, leaf_dir=1)

    front_grapes = [
        (6.8, 18.2, 2.05),
        (9.5, 19.0, 2.05),
        (4.8, 20.6, 2.05),
        (7.8, 21.2, 2.15),
        (10.6, 21.6, 2.05),
        (3.4, 23.4, 2.05),
        (6.4, 23.8, 2.15),
        (9.6, 24.4, 2.15),
        (11.4, 26.2, 1.95),
        (7.8, 26.5, 2.10),
    ]
    for gx, gy, gr in front_grapes:
        draw_grape(img, gx, gy, gr)

    draw_apple(img, 17.0, 25.2, 3.25, 3.05, leaf_dir=1)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-sunburst-emblem": draw_sunburst_emblem(),
        "fa-temple-peacock-statue": draw_peacock_statue(),
        "fa-temple-harvest-horn": draw_harvest_horn(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()