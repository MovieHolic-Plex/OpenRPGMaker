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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def get_alpha(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_bark_c_curl(img, cx, cy, rx, ry, rot_deg, open_min_deg, open_max_deg, x_min, x_max):
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    ink = PAL["ink"]

    rot = math.radians(rot_deg)
    cos_r = math.cos(rot)
    sin_r = math.sin(rot)

    wood_top = set()
    wood_r = {}
    wood_ang = {}

    for y in range(1, 15):
        for x in range(x_min, x_max + 1):
            dx0 = x - cx
            dy0 = y - cy
            rx_p = (dx0 * cos_r + dy0 * sin_r) / rx
            ry_p = (-dx0 * sin_r + dy0 * cos_r) / ry
            r = math.hypot(rx_p, ry_p)
            ang = math.degrees(math.atan2(ry_p, rx_p))

            in_gap = open_min_deg < ang < open_max_deg
            # Slightly round the two curled tips near the C opening
            dist_min = abs(ang - open_min_deg)
            dist_max = abs(ang - open_max_deg)
            tip_taper = 0.0
            if dist_min < 14:
                tip_taper = 0.07 * (1.0 - dist_min / 14.0)
            elif dist_max < 14:
                tip_taper = 0.07 * (1.0 - dist_max / 14.0)

            if not in_gap and (0.47 + tip_taper) <= r <= (1.03 - tip_taper):
                if 2 <= y <= 11:
                    wood_top.add((x, y))
                    wood_r[(x, y)] = r
                    wood_ang[(x, y)] = ang

    # 1. Soft contact shadow under the lower outer curve
    for (wx, wy) in wood_top:
        if wy >= 8:
            for sy_off in (3, 4):
                sy = wy + sy_off
                if sy <= 14:
                    put_px(img, wx, sy, ink[0])
                    if wx - 1 >= x_min and wx <= cx - 1:
                        put_px(img, wx - 1, sy, ink[0])

    # 2. Dark ridged bark outer wrap (back rim, left outer bend, tips, and 3/4 front face)
    bark_pixels = set()
    for (wx, wy) in wood_top:
        # Back/top outer bark rim
        if wy <= 5 and (wx, wy - 1) not in wood_top and wy - 1 >= 1:
            if wood_r[(wx, wy)] >= 0.78:
                bark_pixels.add((wx, wy - 1))
        # Left outer curved bark wall (2px thick)
        if wx <= cx:
            for ox in (1, 2):
                if wx - ox >= x_min and (wx - ox, wy) not in wood_top:
                    if ox == 1 or (wy >= 4 and wy <= 11):
                        bark_pixels.add((wx - ox, wy))
        # Right C-tip outer bark cap
        if wx > cx + 1 and (wx + 1, wy) not in wood_top and wx + 1 <= x_max:
            if wood_r[(wx, wy)] >= 0.70:
                bark_pixels.add((wx + 1, wy))
        # 1px inner bark underside edge under the upper C-arm facing the open mouth
        if wy <= 5 and (wx, wy + 1) not in wood_top:
            bark_pixels.add((wx, wy + 1))
        # 3px 3/4 front bark wall under the lower arm and left bend
        if wy >= 7:
            max_drop = 3 if wy >= 8 else 2
            for drop in range(1, max_drop + 1):
                by = wy + drop
                if by <= 13 and (wx, by) not in wood_top:
                    bark_pixels.add((wx, by))
                    if wx <= cx - 2 and wx - 1 >= x_min and (wx - 1, by) not in wood_top:
                        bark_pixels.add((wx - 1, by))

    for (bx, by) in bark_pixels:
        is_outline = (
            by == 13
            or bx == x_min
            or bx == x_max
            or ((bx, by + 1) not in bark_pixels and (bx, by + 1) not in wood_top)
            or ((bx - 1, by) not in bark_pixels and (bx - 1, by) not in wood_top and bx < cx)
            or ((bx + 1, by) not in bark_pixels and (bx + 1, by) not in wood_top and bx > cx)
            or (by <= 3 and (bx, by - 1) not in bark_pixels and (bx, by - 1) not in wood_top)
        )
        if is_outline:
            col = dw[0]
        else:
            # Diagonal/vertical bark ridges lit from top-left
            ridge = (bx * 2 + by) % 4
            on_left_lit = bx < cx + 1 and by <= 11
            if ridge == 0:
                col = dw[1]
            elif ridge == 1:
                col = dw[4] if on_left_lit else dw[3]
            elif ridge == 2:
                col = dw[5] if (bx < cx - 1 and by <= 10) else wd[2]
            else:
                col = dw[2]
        put_px(img, bx, by, col)

    # 3. Pale inner wood top plane with curled-ribbon shading and subtle grain
    for (wx, wy) in wood_top:
        r = wood_r[(wx, wy)]
        ang = wood_ang[(wx, wy)]
        # Top-left directional light + concave cupped strip shading
        light = -0.55 * ((wx - cx) / rx) - 0.50 * ((wy - cy) / ry)
        cup = abs(r - 0.75) * 0.65
        val = light + cup

        # Dark wood/cambium seam right where inner wood meets outer bark
        is_inner_cut = (wx, wy + 1) not in wood_top and wy <= 5
        if is_inner_cut:
            col = cd[3] if wx < cx + 2 else cd[2]
        elif val > 0.42:
            col = cr[6]
        elif val > 0.18:
            col = cr[5]
        elif val > -0.05:
            # Subtle curved longitudinal grain line along mid-radius
            if 0.70 <= r <= 0.80 and (int(round(ang / 18.0)) % 2 == 0):
                col = cd[5]
            else:
                col = cr[4]
        elif val > -0.26:
            col = cr[3]
        else:
            col = cd[4]
        put_px(img, wx, wy, col)


def make_willow_bark_curls():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Left broad C-curled strip
    draw_bark_c_curl(
        img,
        cx=8.8,
        cy=6.3,
        rx=6.1,
        ry=4.3,
        rot_deg=-8.0,
        open_min_deg=-33.0,
        open_max_deg=37.0,
        x_min=1,
        x_max=14,
    )

    # Right broad C-curled strip (staggered slightly lower and angled for natural variety)
    draw_bark_c_curl(
        img,
        cx=23.7,
        cy=6.8,
        rx=6.2,
        ry=4.3,
        rot_deg=9.0,
        open_min_deg=-36.0,
        open_max_deg=34.0,
        x_min=16,
        x_max=30,
    )

    # Hand-tuned crisp curled lip highlights and bark fissure accents
    cr = PAL["cream"]
    dw = PAL["darkwood"]
    for hx, hy in [(4, 3), (5, 2), (3, 5), (3, 6), (12, 3), (19, 3), (20, 3), (18, 6), (18, 7)]:
        if get_alpha(img, hx, hy) == 255:
            put_px(img, hx, hy, cr[6])
    for fx, fy in [(5, 11), (8, 12), (11, 11), (20, 12), (23, 12), (26, 12)]:
        if get_alpha(img, fx, fy) == 255:
            put_px(img, fx, fy, dw[1])
            if get_alpha(img, fx - 1, fy) == 255:
                put_px(img, fx - 1, fy, dw[4])

    return img


def make_wax_plugged_dye_kettle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bl = PAL["blue"]
    nv = PAL["navy"]
    st = PAL["steel"]
    orng = PAL["orange"]
    strw = PAL["straw"]
    yl = PAL["yellow"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]

    cx = 17.0

    # 1. Grounded contact shadow (opaque dark ramp pixels only)
    for y in range(25, 31):
        for x in range(6, 29):
            dx = (x - 17.0) / 10.8
            dy = (y - 27.7) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, nv[0] if d < 0.55 else ink[0])

    # 2. Tilted-back dark iron bail handle arching behind the flat brass lid
    for y in range(2, 12):
        for x in range(6, 29):
            dx = (x - cx) / 10.2
            dy = (y - 9.8) / 7.3
            r = math.hypot(dx, dy)
            if 0.77 <= r <= 1.02 and y <= 11:
                # Determine outline vs lit iron core
                d_in = abs(r - 0.77)
                d_out = abs(1.02 - r)
                if d_in < 0.08 or d_out < 0.08:
                    put_px(img, x, y, st[0])
                else:
                    if x < cx - 1 and y <= 5:
                        put_px(img, x, y, st[4])
                    elif x < cx + 2 and y <= 6:
                        put_px(img, x, y, st[3])
                    elif x > cx + 4:
                        put_px(img, x, y, st[1])
                    else:
                        put_px(img, x, y, st[2])
    # Specular glint on top-left of iron bail handle
    put_px(img, 12, 3, st[5])
    put_px(img, 13, 3, st[5])
    put_px(img, 14, 2, st[4])

    # Handle side lugs/brackets on shoulders
    for lx, ly in [(6, 10), (7, 10), (6, 11), (27, 10), (28, 10), (28, 11)]:
        put_px(img, lx, ly, st[0])
    put_px(img, 7, 11, st[3])
    put_px(img, 27, 11, st[1])

    # 3. Squat blue enamel kettle body (y=7..28, wide rounded profile)
    body_mask = set()
    row_bounds = {}
    for y in range(7, 29):
        if y <= 12:
            # Upper shoulder rounding up toward lid seat
            t = (12.0 - y) / 5.0
            rx = 11.2 * math.sqrt(max(0.0, 1.0 - 0.48 * t * t))
        elif y <= 20:
            # Squat bulging belly
            t = (y - 16.5) / 5.5
            rx = 11.4 - 0.35 * t * t
        else:
            # Rounded squat lower belly curving into base rim
            t = (y - 20.0) / 8.3
            rx = 11.2 * math.sqrt(max(0.0, 1.0 - 0.62 * t * t))
        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        if x0 <= x1:
            row_bounds[y] = (x0, x1, rx)
            for x in range(x0, x1 + 1):
                body_mask.add((x, y))

    for (x, y) in body_mask:
        x0, x1, rx = row_bounds[y]
        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y - 1) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge:
            put_px(img, x, y, bl[0])
            continue

        nx = (x - cx) / max(1.0, rx)
        ny = (y - 15.5) / 12.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.55)))
        # Light from top-left-front
        light = -0.62 * nx - 0.52 * ny + 0.58 * nz

        # Enamel foot band near bottom
        if y == 27:
            col = bl[2] if x < cx - 1 else bl[1]
        elif light > 0.78:
            col = bl[5]
        elif light > 0.55:
            col = bl[4]
        elif light > 0.22:
            col = bl[3]
        elif light > -0.10:
            col = bl[2]
        else:
            col = bl[1]
        put_px(img, x, y, col)

    # Crisp vitreous enamel specular highlight streak on upper-left shoulder & belly
    for hx, hy in [(10, 13), (9, 14), (9, 15), (9, 16), (9, 17), (10, 15), (10, 16)]:
        if (hx, hy) in body_mask:
            put_px(img, hx, hy, bl[5])
    put_px(img, 9, 15, cw[4])
    put_px(img, 9, 16, cw[4])

    # 4. Flat brass lid seated cleanly in top plane (cx=17.0, cy=10.5, rx=7.4, ry=3.4)
    lid_cx, lid_cy = 17.0, 10.5
    lid_rx, lid_ry = 7.4, 3.4
    lid_mask = set()
    for y in range(7, 15):
        for x in range(9, 26):
            d = ((x - lid_cx) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2
            if d <= 1.0:
                lid_mask.add((x, y))

    for (x, y) in lid_mask:
        is_lid_edge = (
            (x - 1, y) not in lid_mask
            or (x + 1, y) not in lid_mask
            or (x, y - 1) not in lid_mask
            or (x, y + 1) not in lid_mask
        )
        d = math.hypot((x - lid_cx) / lid_rx, (y - lid_cy) / lid_ry)
        if is_lid_edge:
            # Dark brass outline seam
            put_px(img, x, y, strw[0] if (x < lid_cx and y <= lid_cy) else orng[0])
        elif d >= 0.78:
            # Raised flat bezel rim of the brass lid
            if x + y < 27:
                put_px(img, x, y, orng[5])
            elif x < lid_cx + 2:
                put_px(img, x, y, orng[3])
            else:
                put_px(img, x, y, orng[1])
        else:
            # Flat metallic brass plane with straight diagonal reflection bands
            band = (x - 11) + (y - 8) * 2
            if band in (4, 5, 6):
                put_px(img, x, y, orng[5])
            elif band in (2, 3, 7, 8):
                put_px(img, x, y, orng[4])
            elif band <= 1 or band in (9, 10):
                put_px(img, x, y, orng[3])
            elif band in (11, 12):
                put_px(img, x, y, strw[2])
            else:
                put_px(img, x, y, orng[2])

    # Small low flat-topped brass lid knob at center (x=15..18, y=9..11)
    draw.rectangle([15, 9, 18, 11], fill=orng[0])
    put_px(img, 16, 9, orng[5])
    put_px(img, 17, 9, orng[4])
    put_px(img, 16, 10, orng[3])
    put_px(img, 17, 10, orng[2])

    # 5. Blunt blue-enamel spout jutting forward-left from upper-front belly
    spout_pixels = {}
    for t_step in range(16):
        t = t_step / 15.0
        # Short stubby cylinder from kettle join (11.2, 17.2) out to blunt mouth (5.8, 15.6)
        scx = 11.2 * (1.0 - t) + 5.8 * t
        scy = 17.2 * (1.0 - t) + 15.6 * t
        srx = 3.3 * (1.0 - t) + 3.1 * t
        sry = 3.5 * (1.0 - t) + 3.2 * t
        for y in range(11, 22):
            for x in range(2, 15):
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                if dx * dx + dy * dy <= 1.0:
                    spout_pixels[(x, y)] = (t, dx, dy)

    for (x, y), (t, dx, dy) in spout_pixels.items():
        on_outer = (
            (x - 1, y) not in spout_pixels
            or (x + 1, y) not in spout_pixels
            or (x, y - 1) not in spout_pixels
            or (x, y + 1) not in spout_pixels
        )
        # Keep join onto kettle softly creased on the right side
        if on_outer and x <= 11:
            put_px(img, x, y, bl[0])
        elif x >= 12 and on_outer:
            put_px(img, x, y, bl[1])
        else:
            if dy < -0.35:
                put_px(img, x, y, bl[5] if dx < 0.2 else bl[4])
            elif dy < 0.15:
                put_px(img, x, y, bl[4] if dx < 0.0 else bl[3])
            elif dy < 0.55:
                put_px(img, x, y, bl[2])
            else:
                put_px(img, x, y, bl[1])

    # 6. Yellow wax plug sealing the blunt spout + ONE thick hardened drip down its front
    wax_mask = set()
    # Bulging wax plug cap sealing the blunt spout mouth (cx=5.8, cy=15.7)
    for y in range(13, 19):
        for x in range(3, 10):
            dx = (x - 5.8) / 2.9
            dy = (y - 15.7) / 2.7
            if dx * dx + dy * dy <= 1.0:
                wax_mask.add((x, y))

    # One thick continuous wax drip running straight down the front (y=18..26)
    drip_spans = {
        17: (5, 8),
        18: (5, 8),
        19: (5, 8),
        20: (5, 8),
        21: (5, 8),
        22: (4, 8),
        23: (4, 8),
        24: (4, 8),
        25: (4, 8),
        26: (5, 7),
    }
    for y, (x0, x1) in drip_spans.items():
        for x in range(x0, x1 + 1):
            wax_mask.add((x, y))

    # Cast shadow from the protruding wax drip onto the blue enamel front behind/right of it
    for y in range(18, 27):
        _, x1 = drip_spans[y]
        if (x1 + 1, y) in body_mask:
            put_px(img, x1 + 1, y, bl[0])
    for x in range(5, 9):
        if (x, 27) in body_mask:
            put_px(img, x, 27, bl[0])

    # Render wax outline & thick glossy beeswax volume using yellow[0..5]
    for (x, y) in wax_mask:
        is_wax_edge = (
            (x - 1, y) not in wax_mask
            or (x + 1, y) not in wax_mask
            or (x, y - 1) not in wax_mask
            or (x, y + 1) not in wax_mask
        )
        if is_wax_edge:
            put_px(img, x, y, yl[0])
        else:
            if y <= 17:
                # Plug top-left highlight -> bottom-right shade
                if x <= 5 and y <= 15:
                    put_px(img, x, y, yl[5])
                elif x <= 6 and y <= 16:
                    put_px(img, x, y, yl[4])
                elif x <= 7 and y <= 16:
                    put_px(img, x, y, yl[3])
                else:
                    put_px(img, x, y, yl[2])
            else:
                # Thick vertical drip shaft & rounded lower bulb
                if y in (22, 23, 24) and x == 5:
                    put_px(img, x, y, yl[5])
                elif x <= 6 and y <= 24:
                    put_px(img, x, y, yl[4])
                elif x == 6 and y == 25:
                    put_px(img, x, y, yl[3])
                elif x == 7 and y <= 23:
                    put_px(img, x, y, yl[3])
                else:
                    put_px(img, x, y, yl[2])

    # Extra crisp highlight pixels on wax plug crest and drip bulb
    put_px(img, 5, 14, yl[5])
    put_px(img, 4, 15, yl[5])
    put_px(img, 5, 19, yl[4])
    put_px(img, 6, 18, yl[4])

    return img


def make_split_walnut_dye_hopper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    ch = PAL["cha"]
    sl = PAL["soil"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the double-lobed walnut bin
    for y in range(25, 30):
        for x in range(2, 30):
            d_left = ((x - 9.2) / 7.8) ** 2 + ((y - 27.3) / 2.2) ** 2
            d_right = ((x - 22.3) / 7.8) ** 2 + ((y - 27.3) / 2.2) ** 2
            d_bridge = ((x - 15.75) / 4.5) ** 2 + ((y - 26.8) / 1.8) ** 2
            d = min(d_left, d_right, d_bridge)
            if d <= 1.0:
                put_px(img, x, y, dw[0] if d < 0.55 else ink[0])

    # 2. Compute double-lobed split-walnut top plane & low wooden front wall bounds per column
    top_plane_bounds = {}
    for x in range(1, 31):
        # Smooth joined double-oval profile with subtle walnut tips at x=1, x=30 and waist at x=15..16
        dl = abs(x - 9.0) / 8.3
        dr = abs(x - 22.5) / 8.3
        hl = math.sqrt(max(0.0, 1.0 - dl * dl)) * 5.3 if dl <= 1.0 else 0.0
        hr = math.sqrt(max(0.0, 1.0 - dr * dr)) * 5.3 if dr <= 1.0 else 0.0
        # Smooth waist bridge so the central join stays 8-9px tall like a carved split walnut
        db = abs(x - 15.75) / 4.2
        hb = math.sqrt(max(0.0, 1.0 - db * db)) * 4.0 if db <= 1.0 else 0.0
        half_h = max(hl, hr, hb)
        if x in (1, 30):
            half_h = 1.1  # Subtle pointed walnut-shell outer ends
        if half_h > 0.4:
            cy_top = 11.4
            y0 = int(round(cy_top - half_h))
            y1 = int(round(cy_top + half_h))
            top_plane_bounds[x] = (y0, y1)

    # Low wooden front face drops 10px below front rim (tapering slightly at pointed ends)
    body_mask = set()
    top_mask = set()
    front_bottom = {}
    for x, (y0, y1) in top_plane_bounds.items():
        for y in range(y0, y1 + 1):
            top_mask.add((x, y))
            body_mask.add((x, y))
        wall_h = 10
        if x in (1, 30):
            wall_h = 7
        elif x in (2, 29):
            wall_h = 9
        yb = y1 + wall_h
        front_bottom[x] = yb
        for y in range(y1 + 1, yb + 1):
            body_mask.add((x, y))

    # 3. Render the low wooden front wall (y > y1) with carved walnut-lobe curvature & wood grain
    for x, (y0, y1) in top_plane_bounds.items():
        yb = front_bottom[x]
        for y in range(y1 + 1, yb + 1):
            is_outline = (
                x == 1
                or x == 30
                or y == yb
                or (x - 1, y) not in body_mask
                or (x + 1, y) not in body_mask
            )
            if is_outline:
                put_px(img, x, y, wd[0])
                continue

            rel_y = y - y1
            # Central cleft seam between the two walnut-like lobes at x=15..16
            if x == 15:
                col = wd[0] if rel_y >= 8 else wd[1]
            elif x == 16:
                col = wd[1] if rel_y >= 7 else wd[2]
            elif x < 15:
                # Left lobe curved cylinder shading (lit from top-left)
                nx = (x - 8.5) / 7.5
                if nx < -0.45:
                    col = wd[4]
                elif nx < 0.05:
                    col = wd[5] if rel_y <= 4 else wd[4]
                elif nx < 0.45:
                    col = wd[4] if rel_y <= 3 else wd[3]
                else:
                    col = wd[2]
            else:
                # Right lobe curved cylinder shading (slightly deeper shade overall)
                nx = (x - 22.5) / 7.5
                if nx < -0.35:
                    col = wd[4] if rel_y <= 4 else wd[3]
                elif nx < 0.10:
                    col = wd[3]
                elif nx < 0.50:
                    col = wd[2]
                else:
                    col = wd[1]

            # Horizontal wood stave / carved walnut rib detail & sturdy bottom base trim
            if y == yb - 1:
                col = wd[1] if x > 14 else wd[2]
            elif rel_y == 5 and x not in (15, 16):
                col = wd[2] if col in (wd[4], wd[5]) else wd[1]
            elif rel_y == 6 and x in (5, 6, 7, 8, 9, 18, 19, 20):
                col = wd[5] if x < 15 else wd[4]

            put_px(img, x, y, col)

    # 4. Render carved wooden top rim & central walnut septum (top_mask)
    for (x, y) in top_mask:
        y0, y1 = top_plane_bounds[x]
        is_back_or_side_outline = (
            y == y0
            or x == 1
            or x == 30
            or (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y - 1) not in top_mask
        )
        if is_back_or_side_outline:
            put_px(img, x, y, wd[0])
        elif y == y1:
            # Crisp front rim bevel catching top-left light
            if x in (15, 16):
                put_px(img, x, y, wd[3])
            elif x < 13:
                put_px(img, x, y, cd[5] if x <= 9 else wd[6])
            elif x < 24:
                put_px(img, x, y, wd[6] if x <= 20 else wd[5])
            else:
                put_px(img, x, y, wd[3])
        else:
            # Flat carved wooden rim top
            if x < 14:
                put_px(img, x, y, wd[6] if y <= 10 else wd[5])
            elif x in (14, 15, 16, 17):
                # Central walnut divider bridge with a small carved center pit
                if x in (15, 16) and y in (11, 12):
                    put_px(img, x, y, wd[2])
                else:
                    put_px(img, x, y, wd[5])
            else:
                put_px(img, x, y, wd[5] if x <= 25 else wd[4])

    # 5. Right Oval Well (x=18..27, y=8..14) -> Empty, showing the PALE SCOOPED BOTTOM
    r_well = set()
    rcx, rcy, rrx, rry = 22.6, 11.4, 5.1, 3.3
    for y in range(8, 16):
        for x in range(17, 29):
            if ((x - rcx) / rrx) ** 2 + ((y - rcy) / rry) ** 2 <= 1.0:
                if (x, y) in top_mask and y < top_plane_bounds[x][1]:
                    r_well.add((x, y))

    for (x, y) in r_well:
        is_top_left_lip = ((x, y - 1) not in r_well) or ((x - 1, y) not in r_well and x < 21)
        is_bot_right_lip = ((x, y + 1) not in r_well) or ((x + 1, y) not in r_well and x > 24)
        # Concave bowl coordinates: inner shadow under top-left overhang, bright pale scoop lower-right
        ux = (x - rcx) / rrx
        uy = (y - rcy) / rry
        if is_top_left_lip and (uy < 0.1 or ux < -0.4):
            put_px(img, x, y, wd[2])
        elif uy < -0.38 or (ux < -0.52 and uy < 0.25):
            # Steep inner wooden wall shaded under top-left rim
            put_px(img, x, y, cr[1] if ux < 0.2 else cd[3])
        elif is_bot_right_lip and uy > 0.45:
            put_px(img, x, y, cr[3])
        else:
            # Pale scooped wooden basin bottom catching top-left light
            scoop_light = 0.55 * ux + 0.65 * uy + 0.35 * (1.0 - (ux * ux + uy * uy))
            if scoop_light > 0.42:
                col = cr[6]
            elif scoop_light > 0.20:
                col = cr[5]
            elif scoop_light > -0.02:
                col = cr[4]
            else:
                col = cr[3]
            # Delicate curved scoop-gouge contour line
            if (x, y) in [(20, 12), (21, 13), (22, 13), (24, 10), (25, 11)]:
                col = cr[4] if col in (cr[5], cr[6]) else cd[5]
            put_px(img, x, y, col)

    # 6. Left Oval Well (x=4..14, y=8..15) -> HEAPED with chunky brown walnut husks (cresting up to y=5)
    l_well = set()
    lcx, lcy, lrx, lry = 9.0, 11.4, 5.1, 3.3
    for y in range(8, 16):
        for x in range(4, 15):
            if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                if (x, y) in top_mask and y < top_plane_bounds[x][1]:
                    l_well.add((x, y))
                    put_px(img, x, y, dw[0])

    # Conical mound silhouette of heaped brown husks rising 2px above back rim (y=5..14)
    heap_mask = set(l_well)
    for y in range(5, 14):
        for x in range(4, 15):
            dx = (x - 9.0) / 5.0
            dy = (y - 10.2) / 5.1
            if dx * dx + dy * dy <= 0.96:
                # Keep inside front rim edge
                if x in top_plane_bounds and y < top_plane_bounds[x][1]:
                    heap_mask.add((x, y))

    # Fill heap base with deep husk shadow + outline where heap crests above wooden rim
    for (x, y) in heap_mask:
        above_bin = (x, y) not in top_mask or y == top_plane_bounds[x][0]
        is_heap_top_edge = (x, y - 1) not in heap_mask or (x - 1, y) not in heap_mask or (x + 1, y) not in heap_mask
        if above_bin and is_heap_top_edge:
            put_px(img, x, y, dw[0])
        else:
            put_px(img, x, y, dw[1])

    # Overlapping chunky curved brown walnut husk pieces (drawn back-to-front, bottom-to-crest)
    husk_chunks = [
        (6.0, 12.2, 2.2, 1.6),
        (11.6, 12.0, 2.2, 1.6),
        (8.8, 12.8, 2.4, 1.5),
        (5.5, 9.6, 2.1, 1.7),
        (12.0, 9.5, 2.1, 1.7),
        (8.8, 10.3, 2.5, 1.8),
        (7.2, 7.6, 2.2, 1.7),
        (10.6, 7.8, 2.1, 1.7),
        (8.9, 6.8, 2.2, 1.6),
    ]
    for hcx, hcy, hrx, hry in husk_chunks:
        for y in range(5, 15):
            for x in range(4, 15):
                if (x, y) not in heap_mask:
                    continue
                # Preserve dark outline on the very top silhouette above the bin
                if y == 5 or ((x, y - 1) not in heap_mask and y <= 6):
                    put_px(img, x, y, dw[0])
                    continue
                dx = (x - hcx) / hrx
                dy = (y - hcy) / hry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.76 and (dx > 0.1 or dy > 0.2):
                        # Dark crevice separating overlapping husks
                        put_px(img, x, y, dw[1])
                    elif dx < -0.25 and dy < -0.15:
                        # Sunlit curved husk ridge
                        put_px(img, x, y, ch[5] if y <= 9 else wd[4])
                    elif dx < 0.25 and dy < 0.20:
                        put_px(img, x, y, wd[4] if y <= 10 else ch[3])
                    elif dx < 0.45 and dy < 0.45:
                        put_px(img, x, y, sl[2])
                    else:
                        put_px(img, x, y, dw[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-willow-bark-curls", (32, 16), make_willow_bark_curls()),
        ("fa-wax-plugged-dye-kettle", (32, 32), make_wax_plugged_dye_kettle()),
        ("fa-split-walnut-dye-hopper", (32, 32), make_split_walnut_dye_hopper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()