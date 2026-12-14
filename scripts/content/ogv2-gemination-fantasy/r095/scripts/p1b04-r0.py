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


HEX_CACHE: dict[str, tuple[int, int, int, int]] = {}
ALLOWED_RGBS: set[tuple[int, int, int]] = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _rgb = hex_to_rgb(_hex)
        ALLOWED_RGBS.add(_rgb)
        HEX_CACHE[_hex] = (_rgb[0], _rgb[1], _rgb[2], 255)


def set_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), HEX_CACHE[hex_color])


def is_boundary(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def dist_to_segment(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float]:
    dx = x2 - x1
    dy = y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / len_sq))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_contact_ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, inner_hex: str, outer_hex: str) -> None:
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.62:
                set_px(img, x, y, inner_hex)
            elif d <= 1.0:
                set_px(img, x, y, outer_hex)


def build_giants_brass_canteen_cup() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    br0 = PALETTE["straw"][0]   # #3c3020 darkest brass outline
    br1 = PALETTE["yellow"][0]  # #4a3020 warm deep shadow
    br2 = PALETTE["straw"][1]   # #5f5230 dark dull brass
    br3 = PALETTE["straw"][2]   # #857644 mid-dark tarnished brass
    br4 = PALETTE["yellow"][2]  # #aa8024 warm brass patina
    br5 = PALETTE["straw"][3]   # #aa9c5c lit dull brass
    br6 = PALETTE["straw"][4]   # #cabe7c brass highlight
    br7 = PALETTE["straw"][5]   # #e4dca4 bright specular

    # Soft stepped opaque contact shadow shifted slightly down-right
    draw_contact_ellipse(img, 15.6, 27.3, 11.2, 3.0, PALETTE["kuro"][0], PALETTE["asphalt"][1])

    # Cup outer mask (slightly kidney/tapered heavy canteen cup cylinder)
    cx = 14.0
    y_top_c = 8.0
    y_bot_c = 23.6
    cup_mask: set[tuple[int, int]] = set()
    top_plane_mask: set[tuple[int, int]] = set()

    for y in range(2, 30):
        for x in range(2, 30):
            rx_top = 10.4
            ry_top = 4.8
            d_top = ((x - cx) / rx_top) ** 2 + ((y - y_top_c) / ry_top) ** 2
            if d_top <= 1.0:
                cup_mask.add((x, y))
                top_plane_mask.add((x, y))
                continue

            if y_top_c < y <= y_bot_c:
                t = (y - y_top_c) / (y_bot_c - y_top_c)
                rx_mid = 10.4 - 0.35 * t
                if abs(x - cx) <= rx_mid:
                    cup_mask.add((x, y))
                    continue

            if y > y_bot_c:
                rx_bot = 10.05
                ry_bot = 4.4
                d_bot = ((x - cx) / rx_bot) ** 2 + ((y - y_bot_c) / ry_bot) ** 2
                if d_bot <= 1.0:
                    cup_mask.add((x, y))

    # Render front cylinder body
    for (x, y) in sorted(cup_mask):
        if (x, y) in top_plane_mask:
            continue
        if is_boundary(cup_mask, x, y):
            set_px(img, x, y, br0)
            continue

        # Normalized horizontal position across cylinder (-1 left .. +1 right)
        u = (x - cx) / 10.2
        if u < -0.82:
            col = br3
        elif u < -0.68:
            col = br5
        elif u < -0.32:
            col = br6 if (y < 21 or (x + y) % 3 != 0) else br5
        elif u < 0.05:
            col = br5 if rng.random() > 0.22 else br4
        elif u < 0.42:
            col = br3 if rng.random() > 0.25 else br4
        elif u < 0.74:
            col = br2
        elif u < 0.90:
            col = br1
        else:
            col = br2  # subtle right-edge reflected bounce

        # Specular gleam on upper-left shoulder
        if -0.56 <= u <= -0.40 and 13 <= y <= 16:
            col = br7

        # Rolled under-lip shadow & highlight groove
        rx_here = 10.3
        val = max(0.0, 1.0 - ((x - cx) / rx_here) ** 2)
        y_lip = y_top_c + 4.8 * math.sqrt(val)
        if 0.4 < (y - y_lip) <= 1.45:
            col = br2 if u < -0.15 else (br1 if u < 0.45 else br0)

        # Stamped reinforcement bead near base
        y_bead = (y_bot_c - 2.2) + 4.2 * math.sqrt(val)
        # Slight downward deflection under the dent
        if 9 <= x <= 15:
            y_bead += 0.45
        if -0.55 <= (y - y_bead) < 0.45:
            col = br2 if u < 0.1 else br1
        elif 0.45 <= (y - y_bead) <= 1.45:
            if u < -0.25:
                col = br6
            elif u < 0.25:
                col = br5
            elif u < 0.65:
                col = br3
            else:
                col = br2

        set_px(img, x, y, col)

    # Pressed-in concave dent on the front-left/center face
    dent_cx, dent_cy = 12.2, 18.2
    for (x, y) in cup_mask:
        if (x, y) in top_plane_mask or is_boundary(cup_mask, x, y):
            continue
        dx = x - dent_cx
        dy = y - dent_cy
        # Slight tilt so the dent looks organic and battle-worn
        ru = (dx * 0.94 + dy * 0.34) / 4.3
        rv = (-dx * 0.34 + dy * 0.94) / 3.1
        d2 = ru * ru + rv * rv
        if d2 <= 1.0:
            # Concave surface: top-left inner wall faces away from top-left light (dark),
            # bottom-right inner wall faces into top-left light (bright).
            slope_light = ru * 0.68 + rv * 0.73
            if slope_light < -0.42:
                set_px(img, x, y, br1 if d2 > 0.35 else br2)
            elif slope_light < -0.10:
                set_px(img, x, y, br2)
            elif slope_light < 0.22:
                set_px(img, x, y, br3)
            elif slope_light < 0.52:
                set_px(img, x, y, br5)
            else:
                set_px(img, x, y, br7 if d2 > 0.45 else br6)
        elif d2 <= 1.38:
            # Outer buckle rim around the dent
            if ru < -0.15 and rv < -0.15:
                set_px(img, x, y, br7 if ru > -0.8 else br6)
            elif ru > 0.25 and rv > 0.25:
                set_px(img, x, y, br2 if ru < 0.8 else br1)

    # Sharp impact crease inside upper-left pocket of dent
    set_px(img, 10, 17, br0)
    set_px(img, 11, 17, br0)
    set_px(img, 11, 18, br1)

    # Render top oval rim & deep mouth interior
    in_rx, in_ry = 8.2, 3.25
    mouth_mask: set[tuple[int, int]] = set()
    for (x, y) in top_plane_mask:
        d_in = ((x - cx) / in_rx) ** 2 + ((y - y_top_c) / in_ry) ** 2
        if d_in <= 1.0:
            mouth_mask.add((x, y))

    for (x, y) in top_plane_mask:
        u = (x - cx) / 10.4
        v = (y - y_top_c) / 4.8
        if (x, y) not in mouth_mask:
            # Thick rolled brass lip
            if is_boundary(top_plane_mask, x, y) and (y <= y_top_c or is_boundary(cup_mask, x, y)):
                set_px(img, x, y, br0)
            else:
                # Lit strongly on top-left arc and front-left upper rim bevel
                if u < -0.15 and v < 0.1:
                    set_px(img, x, y, br7 if v < -0.45 else br6)
                elif v >= 0.1 and u < 0.25:
                    set_px(img, x, y, br7 if u < -0.2 else br6)
                elif u < 0.55:
                    set_px(img, x, y, br5)
                elif u < 0.80:
                    set_px(img, x, y, br3)
                else:
                    set_px(img, x, y, br2)
        else:
            # Deep hollow mouth interior
            if is_boundary(mouth_mask, x, y):
                # Inner rim edge: dark overhang on top-left, bright catch-edge on bottom-right
                if u + v < 0.15:
                    set_px(img, x, y, br0)
                elif u + v > 0.55:
                    set_px(img, x, y, br6)
                else:
                    set_px(img, x, y, br2)
                continue

            # Cast shadow from the front-left / top-left rim deep into the cup
            shadow_d = ((x - (cx + 2.3)) / 8.0) ** 2 + ((y - (y_top_c + 1.9)) / 3.3) ** 2
            if shadow_d > 0.88:
                # Deepest shadowed wall on left & upper-left inside
                if x < cx - 2:
                    set_px(img, x, y, PALETTE["cha"][0] if y >= 8 else br0)
                else:
                    set_px(img, x, y, br1)
            else:
                # Illuminated far-right inner wall curving down
                iu = (x - cx) / in_rx
                if iu > 0.62:
                    col = br3
                elif iu > 0.22:
                    col = br5 if y <= 8 else br4
                elif iu > -0.15:
                    col = br3 if y <= 8 else br2
                else:
                    col = br1
                # Subtle inner depth contour band
                ring_d = ((x - cx) / in_rx) ** 2 + ((y - (y_top_c + 1.4)) / in_ry) ** 2
                if 0.42 <= ring_d <= 0.56 and iu > 0.0:
                    col = br2
                set_px(img, x, y, col)

    # Broad folding handle lying flat against the right flank of the cup
    # Consists of upper/lower riveted hinge brackets on x=24..28 and a broad flat
    # D-strap folded forward across x=19..27 with an inner slot cutout.
    handle_mask: set[tuple[int, int]] = set()
    slot_mask: set[tuple[int, int]] = set()

    for y in range(13, 25):
        for x in range(19, 29):
            # Outer vertical hinge bar protruding past right edge of cup
            in_hinge_spine = (25 <= x <= 27) and (13 <= y <= 23)
            in_hinge_lugs = (24 <= x <= 28) and (y in (13, 14, 22, 23))
            # Broad top & bottom arms wrapping onto the right-front curve of cup
            in_top_arm = (20 <= x <= 26) and (13 <= y <= 15)
            in_bot_arm = (20 <= x <= 26) and (21 <= y <= 23)
            # Broad vertical grip plate folded flat against cup side
            in_front_grip = (19 <= x <= 22) and (14 <= y <= 22)

            if in_hinge_spine or in_hinge_lugs or in_top_arm or in_bot_arm or in_front_grip:
                handle_mask.add((x, y))

            if (23 <= x <= 24) and (16 <= y <= 20):
                slot_mask.add((x, y))

    handle_mask -= slot_mask

    # Contact cast shadow from folded handle onto the cup wall
    for (hx, hy) in handle_mask:
        for sx, sy in ((hx - 1, hy), (hx, hy + 1), (hx - 1, hy + 1)):
            if (sx, sy) not in handle_mask and (sx, sy) in cup_mask and (sx, sy) not in top_plane_mask:
                if not is_boundary(cup_mask, sx, sy):
                    set_px(img, sx, sy, br0)

    # Draw folded broad brass handle
    for (x, y) in sorted(handle_mask):
        if is_boundary(handle_mask, x, y):
            set_px(img, x, y, br0)
        else:
            # Top edges and forward-facing flat strap catch dull highlight
            if y == 14 and 20 <= x <= 26:
                set_px(img, x, y, br6 if x <= 23 else br5)
            elif x == 20 and 14 <= y <= 22:
                set_px(img, x, y, br6 if y <= 18 else br5)
            elif x == 21 and 14 <= y <= 22:
                set_px(img, x, y, br5 if y <= 19 else br3)
            elif y == 22 and 20 <= x <= 25:
                set_px(img, x, y, br4 if x <= 22 else br3)
            elif x >= 26:
                set_px(img, x, y, br2)
            else:
                set_px(img, x, y, br3)

    # Steel hinge bracket pins on top and bottom hinge knuckles
    st = PALETTE["steel"]
    for py_hinge in (13, 22):
        set_px(img, 26, py_hinge, st[1])
        set_px(img, 27, py_hinge, st[0])
        set_px(img, 26, py_hinge + 1, st[5])
        set_px(img, 27, py_hinge + 1, st[2])

    return img


def shield_params(x: float) -> tuple[float, float]:
    """Returns (y_center, half_width) of the kite shield top opening at x in [12..45]."""
    yc = 11.4 - 1.9 * ((x - 12.0) / 33.0)
    if x < 17.0:
        dx = (17.0 - x) / 5.35
        hw = 5.9 * math.sqrt(max(0.0, 1.0 - dx * dx))
    else:
        u = max(0.0, (45.0 - x) / 28.0)
        hw = 5.9 * (u ** 0.76)
    return yc, hw


def build_shield_slat_pushcart() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wd = PALETTE["wood"]
    cd = PALETTE["cedar"]
    bl = PALETTE["blue"]
    st = PALETTE["steel"]

    # 1. Ground contact shadows under wheel and both resting rear handles
    draw_contact_ellipse(img, 37.8, 28.2, 6.2, 1.8, PALETTE["kuro"][0], PALETTE["asphalt"][1])
    draw_contact_ellipse(img, 6.0, 21.0, 3.2, 1.2, PALETTE["kuro"][0], PALETTE["asphalt"][1])
    draw_contact_ellipse(img, 4.0, 26.6, 3.8, 1.3, PALETTE["kuro"][0], PALETTE["asphalt"][1])

    # 2. Far wooden shaft / handle resting behind the shield (drawn behind shield & wheel)
    far_handle_mask: set[tuple[int, int]] = set()
    for y in range(13, 23):
        for x in range(4, 39):
            d, _ = dist_to_segment(x, y, 5.0, 20.0, 38.0, 17.0)
            if d <= 1.45:
                far_handle_mask.add((x, y))
            # Rounded grip & resting heel block at far handle tip
            if 4 <= x <= 7 and 19 <= y <= 21:
                if math.hypot(x - 5.6, y - 20.0) <= 1.55:
                    far_handle_mask.add((x, y))

    for (x, y) in far_handle_mask:
        if is_boundary(far_handle_mask, x, y):
            set_px(img, x, y, wd[0])
        else:
            line_y = 20.0 - 3.0 * ((x - 5.0) / 33.0)
            set_px(img, x, y, wd[5] if y <= line_y else wd[2])

    # 3. Solid oak wheel underneath the pointed shield nose (no spokes - solid planked disc)
    wcx, wcy = 37.6, 22.0
    wrx, wry = 5.4, 5.8
    wheel_edge_mask: set[tuple[int, int]] = set()
    wheel_face_mask: set[tuple[int, int]] = set()

    for y in range(15, 29):
        for x in range(30, 45):
            df = ((x - wcx) / wrx) ** 2 + ((y - wcy) / wry) ** 2
            de = ((x - (wcx - 1.6)) / wrx) ** 2 + ((y - wcy) / wry) ** 2
            if df <= 1.0:
                wheel_face_mask.add((x, y))
            elif de <= 1.0 and x < wcx:
                wheel_edge_mask.add((x, y))

    wheel_total = wheel_face_mask | wheel_edge_mask

    # Render 3D oak tread thickness
    for (x, y) in wheel_edge_mask:
        if is_boundary(wheel_total, x, y):
            set_px(img, x, y, wd[0])
        else:
            set_px(img, x, y, wd[4] if y < wcy - 1 else (wd[2] if y < wcy + 2 else wd[1]))

    # Render solid planked oak wheel face
    for (x, y) in wheel_face_mask:
        if is_boundary(wheel_total, x, y):
            set_px(img, x, y, wd[0])
            continue
        if (x - 1, y) in wheel_edge_mask:
            set_px(img, x, y, wd[1])
            continue

        dx = (x - wcx) / wrx
        dy = (y - wcy) / wry
        r2 = dx * dx + dy * dy

        # Chamfered outer wooden tire ring
        if r2 >= 0.68:
            col = wd[5] if (dx + dy < -0.2) else (wd[3] if (dx + dy < 0.45) else wd[2])
        else:
            # Solid oak boards joined diagonally across disc
            plank_coord = (x - wcx) * 0.65 + (y - wcy) * 0.76
            if abs(plank_coord - 1.8) < 0.45 or abs(plank_coord + 1.8) < 0.45:
                col = wd[2]
            else:
                light_val = -dx * 0.65 - dy * 0.75
                if light_val > 0.32:
                    col = cd[5]
                elif light_val > 0.0:
                    col = wd[6]
                elif light_val > -0.35:
                    col = wd[5]
                else:
                    col = wd[4]
        set_px(img, x, y, col)

    # 4. Rear transverse crossbar slat connecting far shaft and near shaft behind shield
    crossbar_mask: set[tuple[int, int]] = set()
    for y in range(17, 26):
        for x in range(8, 15):
            d, _ = dist_to_segment(x, y, 9.5, 19.2, 11.5, 24.2)
            if d <= 1.35:
                crossbar_mask.add((x, y))
    for (x, y) in crossbar_mask:
        if is_boundary(crossbar_mask, x, y):
            set_px(img, x, y, wd[0])
        else:
            set_px(img, x, y, wd[5] if x <= 10 else wd[3])

    # 5. Kite shield masks: concave top plane + curved blue exterior belly underneath
    top_shield_mask: set[tuple[int, int]] = set()
    belly_shield_mask: set[tuple[int, int]] = set()

    for x in range(12, 46):
        yc, hw = shield_params(x)
        y_min = int(math.floor(yc - hw))
        y_max = int(math.ceil(yc + hw))
        for y in range(y_min, y_max + 1):
            if abs(y - yc) <= hw + 0.25:
                top_shield_mask.add((x, y))
        # Curved blue underside visible below the near steel rim
        belly_d = max(1.0, 0.58 * hw) if x < 43 else 0.7
        b_max = int(math.ceil(yc + hw + belly_d))
        for y in range(y_max, b_max + 1):
            if (y - (yc + hw)) <= belly_d + 0.15 and (x, y) not in top_shield_mask:
                belly_shield_mask.add((x, y))

    # Render curved blue exterior belly of shield
    for (x, y) in belly_shield_mask:
        if is_boundary(belly_shield_mask | top_shield_mask, x, y):
            set_px(img, x, y, bl[0])
        else:
            yc, hw = shield_params(x)
            depth_t = (y - (yc + hw)) / max(1.0, 0.58 * hw)
            if x < 23 and depth_t < 0.55:
                set_px(img, x, y, bl[3])
            elif depth_t < 0.65:
                set_px(img, x, y, bl[2])
            else:
                set_px(img, x, y, bl[1])

    # 6. Wooden slat cradle brackets + near longitudinal oak shaft & resting near handle
    # Three vertical/angled oak slats hugging the curved shield belly down to the main shaft
    slat_xs = (16.5, 23.5, 30.5)
    slats_mask: set[tuple[int, int]] = set()
    for sx in slat_xs:
        yc, hw = shield_params(sx)
        y_top_slat = yc + hw + 0.6
        y_shaft = 25.8 - 3.8 * ((sx - 2.5) / 35.5)
        for y in range(int(y_top_slat), int(y_shaft + 2)):
            for x in range(int(sx - 2), int(sx + 3)):
                d, _ = dist_to_segment(x, y, sx - 0.3, y_top_slat, sx + 0.3, y_shaft + 0.4)
                if d <= 1.35:
                    slats_mask.add((x, y))

    for (x, y) in slats_mask:
        if is_boundary(slats_mask, x, y):
            set_px(img, x, y, wd[0])
        else:
            # Left edge of each cradle slat catches top-left light
            nearest_sx = min(slat_xs, key=lambda s: abs(x - s))
            set_px(img, x, y, cd[5] if x <= nearest_sx else wd[4])

    # Main near oak shaft running straight from wheel center hub (38, 22) to resting handle tip (2, 26)
    near_shaft_mask: set[tuple[int, int]] = set()
    for y in range(19, 29):
        for x in range(2, 40):
            d, _ = dist_to_segment(x, y, 2.5, 25.8, 38.0, 22.0)
            radius = 1.55 if x >= 7 else 1.45
            if d <= radius:
                near_shaft_mask.add((x, y))
            # Resting heel block under handle grip at x=3..6
            if 3 <= x <= 6 and 25 <= y <= 27:
                if math.hypot(x - 4.3, y - 26.0) <= 1.5:
                    near_shaft_mask.add((x, y))

    for (x, y) in near_shaft_mask:
        if is_boundary(near_shaft_mask, x, y):
            set_px(img, x, y, wd[0])
        else:
            line_y = 25.8 - 3.8 * ((x - 2.5) / 35.5)
            if y < line_y - 0.15:
                set_px(img, x, y, cd[5] if x < 24 else wd[6])
            elif y <= line_y + 0.55:
                set_px(img, x, y, wd[4])
            else:
                set_px(img, x, y, wd[2])

    # Central iron axle hub & collar bolting the shaft to the solid oak wheel
    for y in range(20, 25):
        for x in range(36, 41):
            hd = math.hypot(x - 38.0, y - 22.0)
            if hd <= 1.1:
                set_px(img, x, y, st[5] if (x <= 38 and y <= 22) else st[3])
            elif hd <= 2.0:
                set_px(img, x, y, st[0] if hd > 1.55 else st[2])

    # 7. Render broad blue kite shield concave top plane + steel rim
    basin_mask: set[tuple[int, int]] = set()
    for (x, y) in top_shield_mask:
        yc, hw = shield_params(x)
        # Leave a crisp 1.5-2px steel rim around perimeter and solid steel pointed nose cap
        if x <= 42 and hw > 1.5 and abs(y - yc) <= (hw - 1.45) and x >= 14:
            basin_mask.add((x, y))

    rim_mask = top_shield_mask - basin_mask

    # Steel rim of kite shield
    for (x, y) in rim_mask:
        yc, _ = shield_params(x)
        if is_boundary(top_shield_mask, x, y):
            # Dark steel outer perimeter outline
            if y >= yc and (x, y + 1) in belly_shield_mask:
                # Near rim lip overhanging blue exterior belly
                set_px(img, x, y, st[1])
            else:
                set_px(img, x, y, st[0])
        else:
            # Metallic rim top bevel
            if y < yc:
                set_px(img, x, y, st[5] if x < 30 else st[4])
            elif x >= 42:
                set_px(img, x, y, st[5] if y <= yc else st[3])
            else:
                set_px(img, x, y, st[4] if x < 26 else st[3])

    # Crisp steel rivets spaced along the rim
    for rx in (14, 19, 25, 31, 37, 42):
        yc, hw = shield_params(rx)
        top_ry = int(round(yc - hw + 1))
        bot_ry = int(round(yc + hw - 1))
        if (rx, top_ry) in rim_mask and not is_boundary(top_shield_mask, rx, top_ry):
            set_px(img, rx, top_ry, st[6])
        if (rx, bot_ry) in rim_mask and not is_boundary(top_shield_mask, rx, bot_ry):
            set_px(img, rx, bot_ry, st[6])

    # Concave blue interior basin (top-left light casts shadow under upper/far rim,
    # illuminates lower/near upward-curving inner wall)
    for (x, y) in basin_mask:
        yc, hw = shield_params(x)
        in_hw = max(1.0, hw - 1.45)
        # v ranges from -1.0 at upper/far inner wall to +1.0 at lower/near inner wall
        v = (y - yc) / in_hw
        # Rear inner wall curvature near x=14..17 also casts top-left overhang shadow
        rear_shadow = max(0.0, (17.5 - x) / 3.5) * 0.45
        concavity_lit = v - rear_shadow

        if is_boundary(basin_mask, x, y) and v < -0.25:
            col = bl[0]  # Sharp dark shadow right under upper overhanging steel lip
        elif concavity_lit < -0.52:
            col = bl[1]
        elif concavity_lit < -0.08:
            col = bl[2]
        elif concavity_lit < 0.42:
            col = bl[3]
        elif concavity_lit < 0.78:
            col = bl[4]
        else:
            col = bl[5] if x < 33 else bl[4]

        # Subtle downward-curving inner trough ribs / plank seams showing concave dish
        for rib_x in (20.5, 28.5):
            # A straight cross-line bowing downward in the middle of a concave trough
            bow_x = rib_x + 1.15 * (1.0 - v * v)
            if abs(x - bow_x) < 0.48:
                col = bl[1] if concavity_lit < 0.0 else bl[2]

        set_px(img, x, y, col)

    # Small iron bolt heads in bottom of concave trough fastening shield to wooden slats
    for bx in (22, 30):
        yc, _ = shield_params(bx)
        by = int(round(yc + 0.6))
        if (bx, by) in basin_mask:
            set_px(img, bx, by, st[4])
            set_px(img, bx + 1, by, st[1])

    return img


def build_cave_candle_shelf_rock() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kr = PALETTE["kuro"]
    cr = PALETTE["cream"]
    yl = PALETTE["yellow"]
    og = PALETTE["orange"]
    sn = PALETTE["stone"]

    # 1. Soft stepped opaque contact shadow under the boulder base
    draw_contact_ellipse(img, 16.2, 28.2, 13.0, 2.5, kr[0], PALETTE["asphalt"][1])

    # 2. Build charcoal boulder in two offset shelves:
    #    - Lower shelf offset left/forward (x=3..15, top plane y=16..20, cliff y=20..28)
    #    - Upper shelf offset right/higher (x=12..29, top plane y=7..14 with upper notch at x=15..22,
    #      tall front cliff y=14..28)
    lower_top_poly = [(5, 16), (13, 15), (15, 19), (13, 21), (4, 20), (3, 18)]
    lower_front_poly = [(3, 18), (4, 20), (13, 21), (15, 19), (15, 28), (10, 29), (5, 28), (2, 25)]

    # Upper shelf left shoulder, notch floor, and tall right crag framing the upper notch
    upper_top_left_poly = [(12, 12), (15, 10), (17, 11), (16, 14), (12, 15)]
    upper_notch_poly = [(15, 11), (23, 10), (23, 14), (15, 15)]
    upper_top_right_poly = [(21, 9), (25, 7), (28, 9), (29, 13), (25, 15), (21, 13)]
    upper_front_poly = [
        (12, 13), (15, 14), (22, 13), (26, 14), (29, 12),
        (29, 25), (26, 28), (20, 29), (14, 29), (12, 20),
    ]

    mask_img = Image.new("L", (w, h), 0)

    def poly_to_set(pts: list[tuple[int, int]]) -> set[tuple[int, int]]:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        out: set[tuple[int, int]] = set()
        for yy in range(h):
            for xx in range(w):
                if m.getpixel((xx, yy)) > 0:
                    out.add((xx, yy))
        return out

    s_low_top = poly_to_set(lower_top_poly)
    s_low_front = poly_to_set(lower_front_poly) - s_low_top
    s_up_top = (
        poly_to_set(upper_top_left_poly)
        | poly_to_set(upper_notch_poly)
        | poly_to_set(upper_top_right_poly)
    )
    s_up_front = poly_to_set(upper_front_poly) - s_up_top
    # Upper shelf overlaps the back-right corner of lower shelf cleanly
    s_low_top -= (s_up_top | s_up_front)
    s_low_front -= (s_up_top | s_up_front)

    rock_mask = s_low_top | s_low_front | s_up_top | s_up_front

    # Render charcoal boulder
    for (x, y) in rock_mask:
        if is_boundary(rock_mask, x, y):
            set_px(img, x, y, kr[0])
            continue

        if (x, y) in s_low_top:
            # Lower shelf top plane (3/4 view): lit charcoal with shadow cast by upper shelf wall
            if x >= 11:
                col = kr[2] if x == 11 else kr[1]
            elif (x, y + 1) in s_low_front or y <= 17:
                col = kr[5]
            else:
                col = kr[4]
        elif (x, y) in s_low_front:
            # Lower shelf front cliff face
            if (x, y - 1) in s_low_top:
                col = kr[2]
            elif x <= 6:
                col = kr[3] if y <= 25 else kr[2]
            elif x == 9 and 22 <= y <= 27:
                col = kr[1]  # vertical rock fissure
            elif x <= 11:
                col = kr[2]
            else:
                col = kr[1]
        elif (x, y) in s_up_top:
            # Upper shelf & crag top plane + recessed candle notch
            if 16 <= x <= 21 and y >= 11:
                # Inside recessed upper notch: warm candlelight bounce on charcoal
                col = sn[2] if y <= 13 else kr[2]
            elif x >= 22 and y <= 9:
                col = kr[5]
            elif (x, y + 1) in s_up_front:
                col = kr[5] if x <= 25 else kr[4]
            else:
                col = kr[4] if x <= 26 else kr[3]
            # Warm glow on inner crag edges facing the candle
            if (x == 15 and 10 <= y <= 13) or (x == 22 and 9 <= y <= 12):
                col = sn[3]
        else:
            # Upper shelf steep front cliff & offset vertical step wall
            if x <= 13 and y <= 20:
                # Left-facing vertical step rising above lower shelf
                col = kr[3] if x == 12 else kr[2]
            elif x >= 26:
                col = kr[1]
            elif x >= 23:
                col = kr[2] if y <= 22 else kr[1]
            else:
                # Center-right rugged cliff facets behind the wax tongue
                if (x + y // 2) % 6 == 0 and y >= 18:
                    col = kr[1]
                elif x <= 17 and y <= 22:
                    col = kr[3]
                else:
                    col = kr[2]

        set_px(img, x, y, col)

    # Crisp dark step crease separating the lower shelf from the rising upper shelf wall
    for y in range(15, 22):
        if (12, y) in rock_mask and not is_boundary(rock_mask, 12, y):
            set_px(img, 12, y, kr[0] if y >= 18 else kr[1])

    # Horizontal strata cracks on rock faces for gritty cave boulder texture
    for rx, ry, rcol in (
        (5, 23, kr[1]), (6, 23, kr[1]), (7, 24, kr[1]),
        (23, 19, kr[1]), (24, 19, kr[0]), (25, 20, kr[0]),
        (22, 24, kr[1]), (23, 25, kr[0]), (24, 25, kr[1]),
        (24, 11, kr[5]), (25, 11, kr[5]), (6, 18, kr[5]), (8, 19, kr[5]),
    ):
        if (rx, ry) in rock_mask and not is_boundary(rock_mask, rx, ry):
            set_px(img, rx, ry, rcol)

    # 3. Fat candle wedged snugly into the upper notch (x=15..22, y=5..13)
    candle_mask: set[tuple[int, int]] = set()
    candle_top_mask: set[tuple[int, int]] = set()
    ccx = 18.5
    for y in range(5, 14):
        for x in range(15, 23):
            d_top = ((x - ccx) / 3.8) ** 2 + ((y - 6.6) / 1.8) ** 2
            if d_top <= 1.0:
                candle_mask.add((x, y))
                candle_top_mask.add((x, y))
            elif 6.6 < y <= 13.0 and abs(x - ccx) <= 3.7:
                candle_mask.add((x, y))

    for (x, y) in candle_mask:
        if (x, y) in candle_top_mask:
            if is_boundary(candle_top_mask, x, y) and y <= 6:
                set_px(img, x, y, cr[0])
            elif is_boundary(candle_top_mask, x, y):
                set_px(img, x, y, cr[6] if x <= 18 else cr[5])
            else:
                # Warm glowing wax cup around wick
                set_px(img, x, y, yl[4] if abs(x - 18.5) <= 1.1 else cr[5])
        else:
            if x == 15 or x == 22:
                set_px(img, x, y, cr[0])
            elif x <= 17:
                set_px(img, x, y, cr[6] if x == 16 else cr[5])
            elif x <= 19:
                set_px(img, x, y, cr[4])
            elif x == 20:
                set_px(img, x, y, cr[3])
            else:
                set_px(img, x, y, cr[2])

    # Wedge rock horns overlapping the lower-left and lower-right base of the fat candle
    for rx, ry, rcol in (
        (15, 11, kr[0]), (15, 12, sn[3]), (15, 13, kr[3]), (16, 13, kr[0]),
        (22, 10, kr[0]), (22, 11, sn[3]), (22, 12, kr[3]), (22, 13, kr[2]), (21, 13, kr[0]),
    ):
        set_px(img, rx, ry, rcol)

    # Charred wick + compact glowing flame above fat candle
    set_px(img, 18, 5, PALETTE["wood"][0])
    set_px(img, 18, 6, PALETTE["wood"][0])

    flame_pixels = [
        (18, 1, og[1]),
        (17, 2, og[1]), (18, 2, yl[4]), (19, 2, og[2]),
        (17, 3, og[3]), (18, 3, yl[5]), (19, 3, og[4]),
        (17, 4, og[2]), (18, 4, cr[6]), (19, 4, yl[4]),
    ]
    for fx, fy, fcol in flame_pixels:
        set_px(img, fx, fy, fcol)

    # 4. Thick cream tongue of wax pooling at candle base and running down the front rock face
    wax_mask: set[tuple[int, int]] = set()
    for y in range(12, 27):
        for x in range(13, 24):
            # Wax pool spilling over the upper notch front lip
            in_pool = (((x - 18.3) / 3.4) ** 2 + ((y - 13.4) / 1.7) ** 2) <= 1.0
            # Main thick fleshy tongue widening toward its rounded lower drip bulb
            in_tongue = False
            if 13 <= y <= 25:
                t = (y - 13.0) / 12.0
                tongue_cx = 17.3 - 0.3 * math.sin(t * math.pi)
                if t < 0.72:
                    hw = 2.4 + 0.55 * t
                else:
                    # Rounded bulbous tip at bottom of tongue
                    tip_u = (t - 0.72) / 0.28
                    hw = 2.8 * math.sqrt(max(0.0, 1.0 - tip_u * tip_u))
                if abs(x - tongue_cx) <= hw:
                    in_tongue = True
            # Secondary smaller drip lobe beside main tongue
            in_side_drip = False
            if 13 <= y <= 19:
                d_side = ((x - 20.7) / 1.45) ** 2 + ((y - 16.0) / 3.2) ** 2
                if d_side <= 1.0:
                    in_side_drip = True

            if in_pool or in_tongue or in_side_drip:
                wax_mask.add((x, y))

    # Dark drop shadow cast by thick wax tongue onto charcoal cliff below & right
    for (wx, wy) in wax_mask:
        for sx, sy in ((wx, wy + 1), (wx + 1, wy + 1)):
            if (sx, sy) not in wax_mask and (sx, sy) in rock_mask and not is_boundary(rock_mask, sx, sy):
                set_px(img, sx, sy, kr[0])

    # Render thick cream wax tongue with glossy 3D volume
    for (x, y) in sorted(wax_mask):
        if is_boundary(wax_mask, x, y):
            # Keep top merge into candle seamless while outlining outer wax contour
            if y <= 12 and (x, y) in candle_mask and 16 <= x <= 20:
                set_px(img, x, y, cr[5] if x <= 18 else cr[4])
            else:
                set_px(img, x, y, cr[0])
            continue

        # Plump 3D wax shading: glossy top-left ridge & bulbous tip highlight, warm right/bottom bevel
        if x <= 16:
            col = cr[6] if (y in (14, 15, 20, 21, 22)) else cr[5]
        elif x == 17:
            col = cr[6] if (21 <= y <= 23 or y == 14) else cr[5]
        elif x == 18:
            col = cr[4] if y < 23 else cr[3]
        elif x == 19:
            col = cr[3] if y < 22 else cr[2]
        else:
            # Side drip lobe
            col = cr[4] if x == 20 and y <= 16 else cr[2]

        # Step rollover highlight right where wax spills over the upper notch lip
        if y == 14 and 16 <= x <= 19:
            col = cr[6] if x <= 17 else cr[5]

        set_px(img, x, y, col)

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-giants-brass-canteen-cup", (32, 32), build_giants_brass_canteen_cup()),
        ("fa-shield-slat-pushcart", (48, 32), build_shield_slat_pushcart()),
        ("fa-cave-candle-shelf-rock", (32, 32), build_cave_candle_shelf_rock()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()