import math
import os
from pathlib import Path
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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_single_fez(
    img: Image.Image,
    cx: float,
    cy_top: float,
    rx_top: float,
    ry_top: float,
    cy_bot: float,
    rx_bot: float,
    ry_bot: float,
) -> set[tuple[int, int]]:
    """Draws a short flat-topped red felt fez cylinder in 3/4 view and returns filled coords."""
    red = PAL["red"]
    maple = PAL["maple"]

    body_mask: set[tuple[int, int]] = set()
    crown_mask: set[tuple[int, int]] = set()

    for y in range(img.height):
        py = y + 0.5
        for x in range(img.width):
            px = x + 0.5
            # Top flat crown ellipse
            d_top = ((px - cx) / rx_top) ** 2 + ((py - cy_top) / ry_top) ** 2
            if d_top <= 1.0:
                crown_mask.add((x, y))
                body_mask.add((x, y))
                continue

            # Bottom ellipse
            d_bot = ((px - cx) / rx_bot) ** 2 + ((py - cy_bot) / ry_bot) ** 2
            if d_bot <= 1.0 and py >= cy_bot:
                body_mask.add((x, y))
                continue

            # Tapered cylinder side frustum between cy_top and cy_bot
            if cy_top <= py <= cy_bot:
                t = (py - cy_top) / max(0.001, (cy_bot - cy_top))
                rx_y = rx_top + t * (rx_bot - rx_top)
                if abs(px - cx) <= rx_y:
                    body_mask.add((x, y))

    # Draw cylindrical front wall first
    for (x, y) in body_mask:
        if (x, y) in crown_mask:
            continue
        px, py = x + 0.5, y + 0.5
        t_v = min(1.0, max(0.0, (py - cy_top) / max(0.001, (cy_bot + ry_bot - cy_top))))
        rx_y = rx_top + min(1.0, max(0.0, (py - cy_top) / max(0.001, cy_bot - cy_top))) * (rx_bot - rx_top)
        nx = (px - cx) / max(0.5, rx_y)

        is_left_edge = (x - 1, y) not in body_mask
        is_right_edge = (x + 1, y) not in body_mask
        is_bot_edge = (x, y + 1) not in body_mask

        if is_bot_edge or is_right_edge:
            col = red[0]
        elif is_left_edge:
            col = red[1] if t_v < 0.65 else red[0]
        else:
            # Cylindrical top-left lit wool felt shading with subtle felt grain
            grain = ((x * 3 + y * 5) % 7 == 0)
            if nx < -0.72:
                col = red[3] if t_v < 0.7 else red[2]
            elif nx < -0.30:
                if t_v < 0.45:
                    col = red[4]
                else:
                    col = red[3] if not grain else red[4]
            elif nx < 0.18:
                col = red[3] if (t_v < 0.55 and not grain) else red[2]
            elif nx < 0.58:
                col = red[2] if not grain else red[1]
            else:
                col = red[1] if nx < 0.80 else maple[1]
        put_px(img, x, y, col)

    # Draw flat top crown plane on top
    for (x, y) in crown_mask:
        px, py = x + 0.5, y + 0.5
        nx = (px - cx) / rx_top
        ny = (py - cy_top) / ry_top

        out_top = (x, y - 1) not in crown_mask
        out_left = (x - 1, y) not in crown_mask
        out_right = (x + 1, y) not in crown_mask
        front_ridge = (x, y + 1) not in crown_mask

        if (out_top or out_left or out_right) and not front_ridge:
            # Outer back contour of crown
            col = red[1] if nx < 0.2 else red[0]
        elif front_ridge:
            # Crisp front rim ridge where flat top meets vertical felt wall
            if out_left:
                col = red[1]
            elif out_right:
                col = red[0]
            elif nx < -0.15:
                col = red[5]
            elif nx < 0.35:
                col = red[4]
            elif nx < 0.72:
                col = red[3]
            else:
                col = red[1]
        else:
            # Lit flat top felt plane
            shade_v = nx * 0.55 + ny * 0.45
            grain = ((x + y) % 5 == 0)
            if shade_v < -0.15:
                col = red[4]
            elif shade_v < 0.32:
                col = red[4] if not grain else red[3]
            else:
                col = red[3]
        put_px(img, x, y, col)

    return body_mask


def apply_under_rim_shadow(
    img: Image.Image,
    lower_mask: set[tuple[int, int]],
    upper_mask: set[tuple[int, int]],
) -> None:
    """Casts a crisp 1-2px contact occlusion shadow from an upper fez onto the fez below."""
    red = PAL["red"]
    maple = PAL["maple"]
    for (x, y) in upper_mask:
        if (x, y + 1) not in upper_mask and (x, y + 1) in lower_mask:
            # Preserve outermost outline if at boundary
            if (x - 1, y + 1) not in lower_mask or (x + 1, y + 1) not in lower_mask:
                put_px(img, x, y + 1, red[0])
            else:
                put_px(img, x, y + 1, maple[0])
        if (x, y + 1) not in upper_mask and (x, y + 2) in lower_mask and (x, y + 2) not in upper_mask:
            if (x - 1, y + 2) in lower_mask and (x + 1, y + 2) in lower_mask:
                put_px(img, x, y + 2, red[1])


def draw_tassel(
    img: Image.Image,
    cord_pts: list[tuple[int, int]],
    cap_x: int,
    cap_y: int,
    length: int,
    host_mask: set[tuple[int, int]],
) -> None:
    """Draws a dark black-navy silk fez tassel with strand highlight and cast shadow."""
    t_out = PAL["navy"][0]
    t_dark = PAL["kuro"][1]
    t_mid = PAL["navy"][1]
    t_hi = PAL["navy"][2]
    t_spec = PAL["kuro"][3]
    c_shad = PAL["maple"][1]

    for i, (cx, cy) in enumerate(cord_pts):
        put_px(img, cx, cy, t_hi if i == 1 else t_out)
        if (cx + 1, cy + 1) in host_mask:
            put_px(img, cx + 1, cy + 1, c_shad)

    # Tassel knot neck (2px wide)
    put_px(img, cap_x, cap_y, t_spec)
    put_px(img, cap_x + 1, cap_y, t_out)
    if (cap_x + 2, cap_y) in host_mask:
        put_px(img, cap_x + 2, cap_y, c_shad)

    # Flared 3px hanging silk fringe
    for dy in range(1, length):
        yy = cap_y + dy
        is_tip = (dy == length - 1)
        if is_tip:
            put_px(img, cap_x - 1, yy, t_dark)
            put_px(img, cap_x, yy, t_out)
            put_px(img, cap_x + 1, yy, t_out)
        else:
            put_px(img, cap_x - 1, yy, t_hi if dy < length - 2 else t_mid)
            put_px(img, cap_x, yy, t_dark if dy % 2 == 0 else t_spec)
            put_px(img, cap_x + 1, yy, t_out)
        if (cap_x + 2, yy) in host_mask:
            put_px(img, cap_x + 2, yy, c_shad)


def build_fez_stack() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the ground
    ink = PAL["ink"]
    for y in range(25, 31):
        for x in range(5, 27):
            d = ((x + 0.5 - 16.2) / 10.4) ** 2 + ((y + 0.5 - 27.8) / 2.4) ** 2
            if d <= 0.62:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, ink[1])

    # 2. Bottom fez (Hat 1)
    mask1 = draw_single_fez(
        img,
        cx=16.2,
        cy_top=19.8,
        rx_top=7.9,
        ry_top=2.5,
        cy_bot=26.2,
        rx_bot=9.3,
        ry_bot=2.7,
    )

    # 3. Middle fez (Hat 2) neatly stacked above Hat 1 with slight 1px step
    mask2 = draw_single_fez(
        img,
        cx=15.0,
        cy_top=12.8,
        rx_top=7.7,
        ry_top=2.5,
        cy_bot=19.1,
        rx_bot=9.0,
        ry_bot=2.6,
    )
    apply_under_rim_shadow(img, mask1, mask2)

    # Bottom fez black tassel hanging from its exposed right-front top shoulder
    draw_tassel(
        img,
        cord_pts=[(22, 20), (21, 21)],
        cap_x=20,
        cap_y=22,
        length=7,
        host_mask=mask1,
    )

    # 4. Top fez (Hat 3) neatly stacked on top with full flat oval crown exposed
    mask3 = draw_single_fez(
        img,
        cx=16.0,
        cy_top=5.2,
        rx_top=7.5,
        ry_top=2.9,
        cy_bot=12.1,
        rx_bot=8.9,
        ry_bot=2.6,
    )
    apply_under_rim_shadow(img, mask2, mask3)

    # Middle fez black tassel hanging from its exposed left-front top shoulder
    draw_tassel(
        img,
        cord_pts=[(8, 13), (9, 14)],
        cap_x=9,
        cap_y=15,
        length=7,
        host_mask=mask2 | mask1,
    )

    # Top fez crown center button knot and heavy black-navy tassel down the front
    put_px(img, 15, 5, PAL["kuro"][3])
    put_px(img, 16, 5, PAL["navy"][0])
    put_px(img, 16, 6, PAL["red"][1])
    draw_tassel(
        img,
        cord_pts=[(17, 5), (18, 6), (19, 7)],
        cap_x=18,
        cap_y=8,
        length=7,
        host_mask=mask3 | mask2,
    )

    return img


def build_buried_drum() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # Tilted tall drum coordinate system (leaning left ~20 deg, round top clearly visible)
    cx0, cy0 = 13.0, 8.0
    theta = math.radians(20.0)
    ux, uy = math.sin(theta), math.cos(theta)    # down drum axis
    vx, vy = math.cos(theta), -math.sin(theta)   # across drum width

    r_top = 7.8
    ry_hide = 4.6

    def drum_radius(s: float) -> float:
        if s < 3.0:
            return 7.7
        return max(7.1, 7.7 - 0.035 * (s - 3.0))

    def to_screen(t: float, s: float) -> tuple[float, float]:
        return (cx0 + t * vx + s * ux, cy0 + t * vy + s * uy)

    def cyl_screen(phi: float, s0: float) -> tuple[float, float]:
        r = drum_radius(s0)
        t = r * math.sin(phi)
        s = s0 + 4.2 * math.cos(phi)
        return to_screen(t, s)

    # 1. Draw the tall wooden drum cylinder body & rawhide collar down to s=21 (later half-buried)
    drum_mask: set[tuple[int, int]] = set()
    drum_interior: set[tuple[int, int]] = set()
    hide_mask: set[tuple[int, int]] = set()

    for y in range(32):
        py = y + 0.5
        for x in range(32):
            px = x + 0.5
            dx, dy = px - cx0, py - cy0
            t = dx * vx + dy * vy
            s = dx * ux + dy * uy

            er2 = (t / r_top) ** 2 + (s / ry_hide) ** 2
            if er2 <= 1.0:
                hide_mask.add((x, y))
                drum_mask.add((x, y))
                continue

            if 0.0 <= s <= 21.0:
                r_s = drum_radius(s)
                if abs(t) <= r_s:
                    drum_mask.add((x, y))

    stave_angles = [-0.88, -0.28, 0.32, 0.90]

    for (x, y) in drum_mask:
        if (x, y) in hide_mask:
            continue
        px, py = x + 0.5, y + 0.5
        dx, dy = px - cx0, py - cy0
        t = dx * vx + dy * vy
        s = dx * ux + dy * uy
        r_s = drum_radius(max(0.0, s))
        nt = max(-1.0, min(1.0, t / r_s))
        phi = math.asin(nt)

        is_left_out = (x - 1, y) not in drum_mask
        is_right_out = (x + 1, y) not in drum_mask

        if is_right_out:
            put_px(img, x, y, wood[0])
            continue
        if is_left_out:
            s_collar = 2.0 + 4.2 * math.cos(phi)
            put_px(img, x, y, cream[1] if s < s_collar else wood[1])
            continue

        drum_interior.add((x, y))
        s_collar = 2.1 + 4.2 * math.cos(phi)

        if s <= s_collar:
            # Rolled pale rawhide collar wrapping top of wooden shell
            if s >= s_collar - 0.85:
                col = wood[0]
            elif phi < -0.30:
                col = cream[5]
            elif phi < 0.35:
                col = cream[3]
            elif phi < 0.85:
                col = cream[2]
            else:
                col = cream[1]
        else:
            # Tall wooden stave cylinder shading
            is_stave_seam = any(abs(phi - sa) < 0.075 for sa in stave_angles)
            if phi < -0.95:
                idx = 3
            elif phi < -0.35:
                idx = 5
            elif phi < 0.20:
                idx = 4
            elif phi < 0.72:
                idx = 3 if phi < 0.48 else 2
            else:
                idx = 1

            if is_stave_seam:
                idx = max(1, idx - 1)

            if idx == 5 and phi > -0.75 and s < 12.0:
                col = fwood[4]
            else:
                col = wood[idx]
        put_px(img, x, y, col)

    # 2. Draw saffron/hemp rope lacing (V-zigzag cords + mid tension belt) across wooden shell
    def draw_rope_3d(phi_a: float, s_a: float, phi_b: float, s_b: float, steps: int = 36) -> None:
        visited: list[tuple[int, int, float]] = []
        for i in range(steps + 1):
            u_t = i / steps
            phi_i = phi_a + u_t * (phi_b - phi_a)
            s_i = s_a + u_t * (s_b - s_a)
            sx, sy = cyl_screen(phi_i, s_i)
            xi, yi = int(math.floor(sx)), int(math.floor(sy))
            if (xi, yi) in drum_interior and (xi, yi) not in hide_mask:
                visited.append((xi, yi, phi_i))

        # Subtle wood drop-shadow 1px below rope
        for (xi, yi, phi_i) in visited:
            if (xi, yi + 1) in drum_interior and (xi, yi + 1) not in hide_mask:
                put_px(img, xi, yi + 1, wood[1] if phi_i < 0.4 else wood[0])

        # Bright rope strand on top
        for (xi, yi, phi_i) in visited:
            if phi_i < -0.25:
                rcol = yellow[5] if abs(phi_i + 0.55) < 0.18 else yellow[4]
            elif phi_i < 0.40:
                rcol = yellow[4] if phi_i < 0.12 else yellow[3]
            elif phi_i < 0.90:
                rcol = yellow[2]
            else:
                rcol = yellow[1]
            put_px(img, xi, yi, rcol)

    # Mid-shell braided tension ring
    draw_rope_3d(-1.32, 9.2, 1.32, 9.2, steps=48)

    # Upper V-zigzag lacing from hide collar down to mid tension ring
    top_knots = [-1.26, -0.56, 0.16, 0.86, 1.36]
    mid_knots = [-0.91, -0.20, 0.51, 1.14]
    for i in range(4):
        draw_rope_3d(top_knots[i], 2.0, mid_knots[i], 9.2)
        draw_rope_3d(mid_knots[i], 9.2, top_knots[i + 1], 2.0)

    # Lower V-zigzag lacing continuing from mid tension ring down into the buried half
    bot_knots = [-1.22, -0.55, 0.16, 0.85, 1.32]
    for i in range(4):
        draw_rope_3d(mid_knots[i], 9.2, bot_knots[i], 16.5)
        draw_rope_3d(mid_knots[i], 9.2, bot_knots[i + 1], 16.5)

    # 3. Draw the clearly visible round pale hide top plane
    for (x, y) in hide_mask:
        px, py = x + 0.5, y + 0.5
        dx, dy = px - cx0, py - cy0
        t = dx * vx + dy * vy
        s = dx * ux + dy * uy
        nt = t / r_top
        ns = s / ry_hide
        er = math.sqrt(nt * nt + ns * ns)

        out_up = (x, y - 1) not in hide_mask
        out_dn = (x, y + 1) not in hide_mask
        out_lf = (x - 1, y) not in hide_mask
        out_rt = (x + 1, y) not in hide_mask
        is_border = out_up or out_dn or out_lf or out_rt

        if is_border:
            if s < 0.3 and not out_dn:
                # Upper/back rim outline against transparent background
                col = cream[1] if t < 1.5 else cream[0]
            else:
                # Front-facing stretched hide lip above collar
                if out_rt and t > 5.5:
                    col = cream[1]
                elif out_lf and t < -5.5:
                    col = cream[1]
                elif nt < 0.28:
                    col = white[6]
                elif nt < 0.70:
                    col = cream[5]
                else:
                    col = cream[3]
        else:
            # Taut pale animal hide membrane with top-left light and subtle center beat mark
            light_val = -0.62 * nt - 0.45 * ns
            wear_ring = (0.24 < er < 0.40) and ((x + y) % 2 == 0)
            if er > 0.78 and s < -0.4:
                col = cream[4] if nt < 0.2 else cream[3]
            elif wear_ring:
                col = cream[4]
            elif light_val > 0.20:
                col = white[6]
            elif light_val > -0.14:
                col = cream[6]
            elif light_val > -0.44:
                col = cream[5]
            else:
                col = cream[4]
        put_px(img, x, y, col)

    # 4. Ground contact shadow under the desert sand dune mound
    def dune_top_y(x: float) -> float:
        if x <= 9.0:
            # Left slope rising smoothly up to left side of drum
            u = max(0.0, (x - 1.0) / 8.0)
            return 25.8 - 4.6 * math.sin(u * math.pi * 0.5)
        elif x <= 24.0:
            # Sweeping burial drift across front of drum, rising to right dune peak
            u = (x - 9.0) / 15.0
            dip = 1.9 * math.sin(u * math.pi)
            return 21.2 - 4.2 * (u ** 1.25) + dip
        else:
            # Right dune crest peak around x=25.5 sloping gently to x=30
            u = (x - 24.0) / 6.0
            return 17.0 - 0.6 * math.sin(u * math.pi * 0.4) + 5.8 * (u ** 1.5)

    def dune_ridge_y(x: float) -> float:
        # Sharp wind-blown dune crest separating sunlit upper slope from shaded slipface
        if x <= 12.0:
            u = max(0.0, (x - 1.0) / 11.0)
            return 26.2 - 2.6 * math.sin(u * math.pi * 0.65)
        elif x <= 23.0:
            return dune_top_y(x) + 1.8
        else:
            u = (x - 23.0) / 7.0
            return 18.8 + 4.8 * (u ** 1.35)

    def dune_bot_y(x: float) -> float:
        d = abs(x - 15.8) / 15.0
        return 29.3 - 3.6 * (d ** 2.4)

    for x in range(2, 30):
        yb = int(round(dune_bot_y(x)))
        if yb + 1 < 32:
            put_px(img, x, yb + 1, ink[0] if 6 <= x <= 25 else soil[0])

    # 5. Sculpted 3D sand dune burying the lower half of the tilted drum
    px_access = img.load()
    for x in range(1, 31):
        yt_f = dune_top_y(x)
        yr_f = dune_ridge_y(x)
        yb_f = dune_bot_y(x)
        yt = int(round(yt_f))
        yb = int(round(yb_f))
        if yt > yb:
            continue

        overlaps_drum = (yt - 1 >= 0) and (px_access[x, yt - 1][3] == 255)

        # Ambient-occlusion contact crease where wooden drum plunges into sand
        if overlaps_drum and (x, yt - 1) in drum_mask:
            prev_col = px_access[x, yt - 1]
            if prev_col in (yellow[4], yellow[5], yellow[3]):
                put_px(img, x, yt - 1, yellow[2])
            else:
                put_px(img, x, yt - 1, wood[0] if x > 15 else wood[1])

        for y in range(yt, yb + 1):
            is_left_end = (x == 1) or (y < int(round(dune_top_y(x - 1))) and px_access[x - 1, y][3] == 0)
            is_right_end = (x == 30) or (x < 30 and y < int(round(dune_top_y(x + 1))) and (x + 1, y) not in drum_mask)

            if y == yb:
                col = cedar[0] if x >= 12 else cedar[1]
            elif y == yt:
                if overlaps_drum:
                    # Sunlit drifted sand collar hugging the buried drum shell
                    col = cedar[6] if x < 21 else cedar[5]
                else:
                    # Open dune top silhouette outline using dark sand ramp shades
                    col = cedar[1] if x < 25 else cedar[0]
            elif is_left_end and not overlaps_drum:
                col = cedar[1]
            elif is_right_end and x >= 25:
                col = cedar[0]
            else:
                if y <= yr_f:
                    # Sunlit upper windward slope of sand dune
                    col = straw[5] if (abs(y - yr_f) < 0.9 and x < 25) else (cedar[6] if x < 22 else cedar[5])
                else:
                    # Warm shaded slipface below dune crest with wind ripple texture
                    depth = (y - yr_f) / max(1.0, (yb_f - yr_f))
                    ripple = ((x + y * 2) % 6 == 0)
                    if depth < 0.35:
                        col = cedar[4] if not ripple else cedar[5]
                    elif depth < 0.72:
                        col = cedar[3] if not ripple else cedar[4]
                    else:
                        col = cedar[2]
            put_px(img, x, y, col)

    # Small wind-drifted sand grains resting right against the drum's submerged lip
    for gx, gy, gcol in [(12, 21, cedar[6]), (16, 22, cedar[5]), (21, 19, cedar[5])]:
        if (gx, gy) in drum_interior:
            put_px(img, gx, gy, gcol)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-fez-stack": (build_fez_stack(), (32, 32)),
        "fa-dune-sand-buried-drum": (build_buried_drum(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()