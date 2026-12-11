import math
import os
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def clean_mask(mask, w, h):
    out = [row[:] for row in mask]
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                n = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                        n += 1
                if n <= 1:
                    out[y][x] = False
    return out


def is_border(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
            return True
    return False


def segment_coords(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    seg_len = math.hypot(vx, vy)
    if seg_len == 0:
        return math.hypot(px - x1, py - y1), 0.0, 0.0, 0.0, (0.0, -1.0)
    ux, uy = vx / seg_len, vy / seg_len
    dx, dy = px - x1, py - y1
    along = dx * ux + dy * uy
    t = max(0.0, min(1.0, along / seg_len))
    cx, cy = x1 + ux * (t * seg_len), y1 + uy * (t * seg_len)
    ox, oy = px - cx, py - cy
    dist = math.hypot(ox, oy)
    perp = dx * (-uy) + dy * ux
    light_dot = (ox * -0.55 + oy * -0.835) / max(0.001, dist) if dist > 0.05 else 0.35
    return dist, t, along, perp, light_dot


def draw_shadow_ellipse(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                put(img, x, y, inner_col)
            elif d <= 1.0:
                put(img, x, y, outer_col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at pixel {idx}")


# ---------------------------------------------------------------------------
# Sprite 1: fa-market-purple-corn-fan (32x16)
# ---------------------------------------------------------------------------
def build_purple_corn_fan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque ground contact shadows
    draw_shadow_ellipse(img, 8.0, 11.2, 5.2, 1.5, PAL["asphalt"][0], PAL["pavement"][0])
    draw_shadow_ellipse(img, 23.2, 11.2, 5.2, 1.5, PAL["asphalt"][0], PAL["pavement"][0])
    draw_shadow_ellipse(img, 15.5, 13.8, 6.8, 1.6, PAL["asphalt"][0], PAL["pavement"][0])

    # Back pale husk blades emerging between and beneath the cobs
    back_husks = [
        [(13, 10), (9, 2), (12, 3), (15, 9)],
        [(18, 10), (19, 3), (22, 2), (16, 9)],
        [(11, 11), (3, 9), (5, 11), (12, 12)],
        [(20, 11), (26, 11), (28, 9), (19, 12)],
    ]
    husk_mask = [[False] * w for _ in range(h)]
    tmp = Image.new("L", (w, h), 0)
    tdraw = ImageDraw.Draw(tmp)
    for poly in back_husks:
        tdraw.polygon(poly, fill=255)
    for y in range(h):
        for x in range(w):
            husk_mask[y][x] = tmp.getpixel((x, y)) > 0
    husk_mask = clean_mask(husk_mask, w, h)
    for y in range(h):
        for x in range(w):
            if husk_mask[y][x]:
                if is_border(husk_mask, x, y, w, h):
                    put(img, x, y, PAL["straw"][0])
                else:
                    c = PAL["cream"][4] if (x + y) % 2 == 0 else PAL["straw"][3]
                    if y >= 10:
                        c = PAL["straw"][2]
                    put(img, x, y, c)

    def draw_cob(x1, y1, x2, y2, max_r, seed_off):
        mask = [[False] * w for _ in range(h)]
        info = {}
        for y in range(h):
            for x in range(w):
                dist, t, along, perp, ldot = segment_coords(x, y, x1, y1, x2, y2)
                if t < 0.78:
                    prof = max_r * (0.76 + 0.24 * math.sin(math.pi * (0.14 + 0.78 * (t / 0.78))))
                else:
                    u = (t - 0.78) / 0.22
                    prof = max_r * 0.88 * math.sqrt(max(0.0, 1.0 - u * u * 0.92))
                if dist <= prof:
                    mask[y][x] = True
                    info[(x, y)] = (dist, prof, along, perp, ldot)
        mask = clean_mask(mask, w, h)

        corn_ramp = [
            PAL["ink"][1],       # 0 deep crevice purple
            PAL["rooftile"][1],  # 1 dark plum
            PAL["pink"][1],      # 2 rich mulberry
            PAL["pink"][2],      # 3 lit purple-berry
            PAL["pink"][3],      # 4 bright plump kernel
            PAL["pink"][4],      # 5 glossy top-left highlight
        ]

        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                if is_border(mask, x, y, w, h):
                    put(img, x, y, PAL["ink"][0])
                    continue
                dist, prof, along, perp, ldot = info[(x, y)]
                # Dome curvature + top-left directional light
                dome = math.sqrt(max(0.0, 1.0 - (dist / max(0.1, prof)) ** 2))
                lit = 0.52 * dome + 0.48 * ldot

                # Plump staggered kernel grid
                k_col = int(math.floor((along + 0.5) / 1.85))
                stag = 0.45 if (k_col % 2 == 1) else 0.0
                k_row = int(math.floor((perp + stag + 6.0) / 1.75))
                u_a = ((along + 0.5) % 1.85) / 1.85
                u_p = ((perp + stag + 6.0) % 1.75) / 1.75
                groove = (u_a < 0.20 or u_a > 0.88 or u_p < 0.18 or u_p > 0.88)

                idx = int(round((lit + 0.25) * 3.8))
                if groove:
                    idx -= 1
                elif u_a < 0.55 and u_p < 0.58 and lit > 0.48:
                    idx += 1

                # Natural heirloom purple kernel variation
                var = ((k_col * 11 + k_row * 7 + seed_off) % 7)
                if var == 0 and not groove:
                    put(img, x, y, PAL["ink"][2] if lit < 0.45 else PAL["navy"][3])
                    continue
                if var == 3 and idx >= 2:
                    idx -= 1

                idx = max(0, min(len(corn_ramp) - 1, idx))
                put(img, x, y, corn_ramp[idx])

    # Left and right cobs fanning outward, then plump center cob in front
    draw_cob(13.0, 10.2, 2.3, 5.0, 3.05, 1)
    draw_cob(18.0, 10.2, 28.7, 5.0, 3.05, 4)
    draw_cob(15.5, 10.2, 15.5, 1.7, 3.65, 9)

    # Side pale husk collars cradling outer cobs into the common knot
    collar_mask = [[False] * w for _ in range(h)]
    for y in range(8, 15):
        for x in range(8, 24):
            # Left & right husk sheaths meeting at bottom knot (12..19, 11..14)
            in_left = (9 <= x <= 14 and 8 <= y <= 12 and (y - 8) >= (12 - x) * 0.6)
            in_right = (17 <= x <= 22 and 8 <= y <= 12 and (y - 8) >= (x - 19) * 0.6)
            in_knot = (12 <= x <= 19 and 11 <= y <= 14 and not (y == 14 and (x < 13 or x > 18)))
            if in_left or in_right or in_knot:
                collar_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not collar_mask[y][x]:
                continue
            if is_border(collar_mask, x, y, w, h):
                put(img, x, y, PAL["straw"][0])
            else:
                if y >= 12:
                    # Gathered husk knot & binding twine
                    if y == 12 and 13 <= x <= 18:
                        put(img, x, y, PAL["wood"][4] if x < 16 else PAL["wood"][3])
                    else:
                        put(img, x, y, PAL["straw"][3] if x < 16 else PAL["straw"][2])
                else:
                    put(img, x, y, PAL["cream"][4] if x < 15 else PAL["straw"][4])

    # One broad pale husk folded back across the front
    fold_mask = [[False] * w for _ in range(h)]
    y_top_map = {}
    for x in range(9, 23):
        yt = 7.8 + 0.065 * ((x - 14.8) ** 2)
        yb = 12.6 + 0.14 * (x - 15.0) - 0.045 * ((x - 15.2) ** 2)
        y_top_map[x] = yt
        for y in range(h):
            if yt <= y <= yb:
                fold_mask[y][x] = True
    fold_mask = clean_mask(fold_mask, w, h)

    for y in range(h):
        for x in range(w):
            if not fold_mask[y][x]:
                continue
            if is_border(fold_mask, x, y, w, h):
                # Keep crisp dark straw outline around the folded front leaf
                put(img, x, y, PAL["straw"][0])
            else:
                dy = y - y_top_map.get(x, 8.0)
                if dy < 1.35:
                    # Bright top fold crest lit from top-left
                    put(img, x, y, PAL["cream"][6] if x <= 16 else PAL["cream"][5])
                elif dy < 2.5:
                    vein = ((x + y) % 3 == 0)
                    put(img, x, y, PAL["cream"][3] if vein else PAL["cream"][4])
                else:
                    put(img, x, y, PAL["straw"][3] if x <= 15 else PAL["straw"][2])

    # Extra crisp highlight pixels on the fold ridge
    put(img, 13, 9, PAL["cream"][6])
    put(img, 14, 9, PAL["cream"][6])
    put(img, 15, 9, PAL["cream"][6])
    put(img, 16, 9, PAL["cream"][5])
    draw.point((15, 13), fill=PAL["straw"][1])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-market-rolling-pin-bin (32x32)
# ---------------------------------------------------------------------------
def build_rolling_pin_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Opaque contact shadow beneath the green tub
    draw_shadow_ellipse(img, 16.2, 28.5, 11.8, 2.5, PAL["asphalt"][0], PAL["asphalt"][1])

    cx_tub, cy_rim = 15.5, 17.5
    rx_out, ry_out = 11.8, 4.2
    rx_in, ry_in = 9.8, 3.0

    # 1. Back half of the green tub rim + dark hollow interior
    back_rim_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            do = math.hypot((x - cx_tub) / rx_out, (y - cy_rim) / ry_out)
            if do <= 1.0 and y <= 19:
                back_rim_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not back_rim_mask[y][x]:
                continue
            di = math.hypot((x - cx_tub) / rx_in, (y - (cy_rim + 0.2)) / ry_in)
            if is_border(back_rim_mask, x, y, w, h) and y <= 18:
                put(img, x, y, PAL["green"][0])
            elif di <= 1.0:
                # Tub hollow interior: inner green stave top + deep shadow below
                if di > 0.84 and y < 17:
                    put(img, x, y, PAL["green"][0])
                elif y < 16.5:
                    put(img, x, y, PAL["foliage"][1] if x < 15 else PAL["foliage"][0])
                else:
                    put(img, x, y, PAL["darkwood"][1] if x < 14 else PAL["darkwood"][0])
            else:
                # Top plane of back rim
                put(img, x, y, PAL["green"][4] if x < 15 else PAL["green"][3])

    # 2. Three thick maple rolling pins with shouldered barrels and short handles
    def draw_rolling_pin(bx, by, sx, sy, hx, hy, br, hr):
        vx, vy = sx - bx, sy - by
        blen = math.hypot(vx, vy)
        ux, uy = vx / blen, vy / blen
        nx, ny = -uy, ux  # perpendicular right-facing normal

        # Short handle first, or barrel then shoulder then handle:
        # Draw barrel body + top shoulder ellipse, then short handle mounted on shoulder
        b_mask = [[False] * w for _ in range(h)]
        b_info = {}
        sh_ry = br * 0.44

        for y in range(h):
            for x in range(w):
                dx, dy = x - bx, y - by
                along = dx * ux + dy * uy
                perp = dx * nx + dy * ny

                # Check top elliptical shoulder cap at (sx, sy)
                sdx, sdy = x - sx, y - sy
                s_u = sdx * ux + sdy * uy
                s_n = sdx * nx + sdy * ny
                d_sh = math.hypot(s_n / br, s_u / sh_ry)

                # Check bottom cap inside tub
                b_u = dx * ux + dy * uy
                b_n = dx * nx + dy * ny
                d_bot = math.hypot(b_n / br, b_u / sh_ry)

                in_cyl = (0.0 <= along <= blen and abs(perp) <= br)
                if in_cyl or d_sh <= 1.0 or d_bot <= 1.0:
                    b_mask[y][x] = True
                    b_info[(x, y)] = (perp / br, d_sh, s_u)

        b_mask = clean_mask(b_mask, w, h)
        maple_cyl = [
            PAL["cedar"][1],   # 0 deep right shadow
            PAL["cedar"][2],   # 1 right shadow
            PAL["cedar"][3],   # 2 mid-dark maple
            PAL["cedar"][4],   # 3 warm maple
            PAL["cha"][6],     # 4 lit warm maple
            PAL["cedar"][5],   # 5 bright maple
            PAL["cedar"][6],   # 6 highlight ridge
        ]

        for y in range(h):
            for x in range(w):
                if not b_mask[y][x]:
                    continue
                if is_border(b_mask, x, y, w, h):
                    put(img, x, y, PAL["cedar"][0])
                    continue
                p_norm, d_sh, s_u = b_info[(x, y)]
                if d_sh <= 1.0:
                    # Distinct 3/4 top plane of the barrel shoulder
                    if d_sh >= 0.72 and s_u < 0.15:
                        # Front-facing bevel edge of the shoulder catches bright light
                        put(img, x, y, PAL["cream"][5] if p_norm < 0.25 else PAL["cedar"][5])
                    else:
                        put(img, x, y, PAL["cedar"][6] if p_norm < 0.3 else PAL["cedar"][5])
                else:
                    # Cylindrical barrel shading (top-left light -> highlight at p_norm ~ -0.45)
                    c_val = 1.0 - abs(p_norm + 0.42) * 1.15
                    if p_norm < -0.55:
                        idx = 4
                    else:
                        idx = int(round(c_val * 6.0))
                    # Subtle maple wood grain streak
                    if ((x * 3 + y) % 11 == 0) and 2 <= idx <= 5:
                        idx -= 1
                    idx = max(0, min(len(maple_cyl) - 1, idx))
                    put(img, x, y, maple_cyl[idx])

        # Short turned handle rising from center of shoulder (sx, sy) to (hx, hy)
        h_mask = [[False] * w for _ in range(h)]
        h_info = {}
        hvx, hvy = hx - sx, hy - sy
        hlen = math.hypot(hvx, hvy)
        for y in range(h):
            for x in range(w):
                dx, dy = x - sx, y - sy
                along = dx * ux + dy * uy
                perp = dx * nx + dy * ny
                t = max(0.0, min(1.0, along / max(0.1, hlen)))
                # Subtle knob swell near tip
                cur_r = hr * (0.92 + 0.18 * math.sin(math.pi * t))
                tdx, tdy = x - hx, y - hy
                d_tip = math.hypot((tdx * nx + tdy * ny) / cur_r, (tdx * ux + tdy * uy) / (cur_r * 0.55))
                if (0.0 <= along <= hlen and abs(perp) <= cur_r) or d_tip <= 1.0:
                    h_mask[y][x] = True
                    h_info[(x, y)] = (perp / max(0.1, cur_r), along, d_tip)

        for y in range(h):
            for x in range(w):
                if not h_mask[y][x]:
                    continue
                p_norm, along, d_tip = h_info[(x, y)]
                if is_border(h_mask, x, y, w, h):
                    # Soft wood join right where handle meets the lit shoulder plane
                    if along < 0.9:
                        put(img, x, y, PAL["cedar"][3] if p_norm < 0.1 else PAL["cedar"][1])
                    else:
                        put(img, x, y, PAL["cedar"][0])
                else:
                    if d_tip <= 0.85:
                        put(img, x, y, PAL["cream"][5])
                    elif p_norm < -0.15:
                        put(img, x, y, PAL["cedar"][6])
                    elif p_norm < 0.35:
                        put(img, x, y, PAL["cedar"][4])
                    else:
                        put(img, x, y, PAL["cedar"][2])

    # Center pin slightly behind, left and right pins leaning outward
    draw_rolling_pin(15.5, 19.2, 15.5, 6.6, 15.5, 1.9, 3.3, 1.45)
    draw_rolling_pin(11.6, 20.0, 6.7, 8.6, 4.4, 3.8, 3.15, 1.4)
    draw_rolling_pin(19.4, 20.0, 24.3, 8.6, 26.6, 3.8, 3.15, 1.4)

    # 3. Side iron lug handles on the low green tub
    for side_x, is_left in ((2, True), (28, False)):
        for yy in range(18, 22):
            for xx in range(side_x, side_x + 2):
                if yy in (18, 21) or (is_left and xx == side_x) or (not is_left and xx == side_x + 1):
                    put(img, xx, yy, PAL["steel"][0])
                else:
                    put(img, xx, yy, PAL["steel"][4] if is_left else PAL["steel"][2])

    # 4. Front wall, coopered green staves, steel hoops, and front rim of the tub
    rx_bot, ry_bot, cy_bot = 10.5, 3.5, 25.4
    tub_front_mask = [[False] * w for _ in range(h)]
    front_rim_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - cx_tub
            # Front half of the elliptical rim
            do = math.hypot(dx / rx_out, (y - cy_rim) / ry_out)
            di = math.hypot(dx / rx_in, (y - (cy_rim + 0.2)) / ry_in)
            if do <= 1.0 and di >= 0.96 and y >= cy_rim:
                front_rim_mask[y][x] = True

            # Tapered front stave wall below rim down to curved tub bottom
            if cy_rim <= y <= cy_bot + ry_bot + 0.5:
                t_v = max(0.0, min(1.0, (y - cy_rim) / (cy_bot - cy_rim)))
                cur_rx = rx_out * (1.0 - t_v) + rx_bot * t_v
                if abs(dx) <= cur_rx:
                    y_top_edge = cy_rim + ry_out * math.sqrt(max(0.0, 1.0 - (dx / rx_out) ** 2))
                    y_bot_edge = cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - (dx / rx_bot) ** 2))
                    if y_top_edge - 0.6 <= y <= y_bot_edge:
                        tub_front_mask[y][x] = True

    # Draw front stave body and steel hoops
    stave_x_seams = {7, 11, 15, 19, 23}
    for y in range(h):
        for x in range(w):
            if not tub_front_mask[y][x]:
                continue
            dx = x - cx_tub
            nx = dx / rx_out
            y_curve = (ry_out * 0.85) * math.sqrt(max(0.0, 1.0 - min(1.0, abs(nx)) ** 2))

            if is_border(tub_front_mask, x, y, w, h) and not front_rim_mask[y][x]:
                # Use steel outline where hoops meet side silhouette, green[0] on wood staves
                rel_y = y - (cy_rim + y_curve)
                is_hoop = (1.6 <= rel_y <= 3.0) or (5.4 <= rel_y <= 6.8)
                put(img, x, y, PAL["steel"][0] if is_hoop else PAL["green"][0])
                continue

            rel_y = y - (cy_rim + y_curve)
            is_hoop = (1.6 <= rel_y <= 3.0) or (5.4 <= rel_y <= 6.8)
            if is_hoop:
                if rel_y in (3.0,) or rel_y > 2.65 and rel_y < 3.1 or rel_y > 6.45:
                    col = PAL["steel"][1]
                elif -0.75 <= nx <= -0.20:
                    col = PAL["steel"][5] if x in (10, 18) else PAL["steel"][4]
                elif nx < 0.25:
                    col = PAL["steel"][3]
                elif nx < 0.65:
                    col = PAL["steel"][2]
                else:
                    col = PAL["steel"][1]
                put(img, x, y, col)
            else:
                # Cylindrical green painted wood staves
                if -0.75 <= nx <= -0.22:
                    s_idx = 4
                elif nx < 0.18:
                    s_idx = 3
                elif nx < 0.58:
                    s_idx = 2
                else:
                    s_idx = 1
                if x in stave_x_seams:
                    s_idx = max(0, s_idx - 1)
                elif (x - 1) in stave_x_seams and s_idx < 4:
                    s_idx += 1
                put(img, x, y, PAL["green"][s_idx])

    # Draw front green rim lip overlapping the base of the rolling pins
    for y in range(h):
        for x in range(w):
            if not front_rim_mask[y][x]:
                continue
            if is_border(front_rim_mask, x, y, w, h):
                put(img, x, y, PAL["green"][0])
            else:
                nx = (x - cx_tub) / rx_out
                if nx < -0.25:
                    put(img, x, y, PAL["green"][5])
                elif nx < 0.30:
                    put(img, x, y, PAL["green"][4])
                else:
                    put(img, x, y, PAL["green"][3])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-market-lemon-tart-cart (48x32)
# ---------------------------------------------------------------------------
def build_lemon_tart_cart():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground contact shadows under wheel, central cart bed, and stand legs
    draw_shadow_ellipse(img, 7.0, 28.6, 5.2, 1.6, PAL["asphalt"][0], PAL["asphalt"][1])
    draw_shadow_ellipse(img, 22.5, 27.6, 9.8, 2.0, PAL["asphalt"][0], PAL["asphalt"][1])
    draw_shadow_ellipse(img, 32.2, 28.6, 4.6, 1.6, PAL["asphalt"][0], PAL["asphalt"][1])

    def draw_beam(x1, y1, x2, y2, rad, ramp, dark_bias=0):
        mask = [[False] * w for _ in range(h)]
        info = {}
        for y in range(h):
            for x in range(w):
                dist, t, along, perp, ldot = segment_coords(x, y, x1, y1, x2, y2)
                if dist <= rad:
                    mask[y][x] = True
                    info[(x, y)] = (t, ldot)
        mask = clean_mask(mask, w, h)
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                if is_border(mask, x, y, w, h):
                    put(img, x, y, ramp[0])
                else:
                    t, ldot = info[(x, y)]
                    idx = 3 + (1 if ldot > 0.2 else 0) + (1 if ldot > 0.55 else 0) - dark_bias
                    if t > 0.82:
                        idx = min(len(ramp) - 1, idx + 1)
                    idx = max(1, min(len(ramp) - 1, idx))
                    put(img, x, y, ramp[idx])

    # 2. Rear structural parts: back right wooden handle, back support leg, back wheel fork
    draw_beam(33.0, 11.2, 45.0, 8.8, 1.45, PAL["wood"], dark_bias=1)
    draw_beam(33.2, 20.0, 35.2, 26.8, 1.25, PAL["blue"], dark_bias=2)
    draw_beam(11.0, 16.5, 6.6, 20.5, 1.3, PAL["blue"], dark_bias=2)

    # 3. Single wheel on the left side of the blue cart (foreshortened 3/4 view)
    wcx, wcy = 7.0, 22.0
    wrx, wry = 4.2, 6.2
    wheel_mask = [[False] * w for _ in range(h)]
    wheel_role = {}

    for y in range(h):
        for x in range(w):
            # Left iron tire tread thickness + main spoked wheel plane
            d_tread = math.hypot((x - (wcx - 1.2)) / wrx, (y - wcy) / wry)
            d_face = math.hypot((x - wcx) / wrx, (y - wcy) / wry)
            dx, dy = x - wcx, y - wcy

            if d_face <= 1.0:
                if d_face >= 0.78:
                    wheel_mask[y][x] = True
                    wheel_role[(x, y)] = "tire"
                elif d_face >= 0.60:
                    wheel_mask[y][x] = True
                    wheel_role[(x, y)] = "felloe"
                elif d_face <= 0.32:
                    wheel_mask[y][x] = True
                    wheel_role[(x, y)] = "hub"
                else:
                    # 4 crisp wooden spokes leaving transparent air gaps between spokes
                    if abs(dx) <= 0.75 or abs(dy) <= 0.85:
                        wheel_mask[y][x] = True
                        wheel_role[(x, y)] = "spoke"
            elif d_tread <= 1.0 and x < wcx:
                wheel_mask[y][x] = True
                wheel_role[(x, y)] = "tread"

    for y in range(h):
        for x in range(w):
            if not wheel_mask[y][x]:
                continue
            role = wheel_role[(x, y)]
            top_left = (x - wcx) + (y - wcy) < 0
            if is_border(wheel_mask, x, y, w, h):
                if role in ("tire", "tread", "hub"):
                    put(img, x, y, PAL["steel"][0])
                else:
                    put(img, x, y, PAL["wood"][0])
            else:
                if role == "tread":
                    put(img, x, y, PAL["steel"][2] if y < wcy else PAL["steel"][1])
                elif role == "tire":
                    put(img, x, y, PAL["steel"][4] if top_left else PAL["steel"][2])
                elif role == "felloe":
                    put(img, x, y, PAL["wood"][5] if top_left else PAL["wood"][3])
                elif role == "spoke":
                    put(img, x, y, PAL["wood"][4] if top_left else PAL["wood"][2])
                elif role == "hub":
                    put(img, x, y, PAL["steel"][5] if top_left else PAL["steel"][3])

    # Front blue axle fork arm connecting circular bed to wheel hub
    draw_beam(11.8, 19.2, 7.2, 22.0, 1.45, PAL["blue"], dark_bias=0)
    put(img, 7, 22, PAL["steel"][6])

    # 4. Front V-shaped stand leg under the right side of the cart bed
    draw_beam(27.0, 22.8, 30.6, 29.0, 1.3, PAL["blue"], dark_bias=1)
    draw_beam(33.8, 21.0, 31.0, 29.0, 1.3, PAL["blue"], dark_bias=0)

    # 5. Circular blue cart bed (curved blue apron + rim + dark wood plank floor)
    bcx, bcy = 22.5, 13.2
    brx_out, bry_out = 14.6, 9.5
    brx_in, bry_in = 13.0, 8.3
    apron_h = 3.8

    bed_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx = x - bcx
            if abs(dx) <= brx_out:
                d_top = math.hypot(dx / brx_out, (y - bcy) / bry_out)
                y_front_rim = bcy + bry_out * math.sqrt(max(0.0, 1.0 - (dx / brx_out) ** 2))
                if d_top <= 1.0 or (y >= bcy and y <= y_front_rim + apron_h):
                    bed_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bed_mask[y][x]:
                continue
            dx = x - bcx
            nx = dx / brx_out
            d_top = math.hypot(dx / brx_out, (y - bcy) / bry_out)
            d_floor = math.hypot(dx / brx_in, (y - (bcy + 0.3)) / bry_in)

            if is_border(bed_mask, x, y, w, h):
                put(img, x, y, PAL["blue"][0])
                continue

            if d_floor <= 1.0:
                # Circular dark wood bed floor with horizontal plank grain
                if d_floor > 0.91 and (dx + (y - bcy) * 1.5) < 0:
                    # Subtle inner shadow cast by the blue rim
                    put(img, x, y, PAL["darkwood"][1])
                elif y % 3 == 0:
                    put(img, x, y, PAL["darkwood"][1])
                else:
                    plank_alt = ((y // 3) % 2 == 0)
                    grain = ((x * 5 + y * 3) % 7 == 0)
                    if grain:
                        put(img, x, y, PAL["darkwood"][5] if plank_alt else PAL["darkwood"][2])
                    else:
                        put(img, x, y, PAL["darkwood"][4] if plank_alt else PAL["darkwood"][3])
            elif d_top <= 1.0:
                # Top plane of the blue circular bed rim
                if d_floor <= 1.08:
                    put(img, x, y, PAL["blue"][0])
                elif nx < -0.15 or (y < bcy and nx < 0.35):
                    put(img, x, y, PAL["blue"][5])
                elif nx < 0.45:
                    put(img, x, y, PAL["blue"][4])
                else:
                    put(img, x, y, PAL["blue"][3])
            else:
                # Front curved vertical blue cart apron
                y_front_rim = bcy + bry_out * math.sqrt(max(0.0, 1.0 - min(1.0, abs(nx)) ** 2))
                dy_apron = y - y_front_rim
                if dy_apron < 0.85:
                    put(img, x, y, PAL["blue"][1])
                elif 1.7 <= dy_apron <= 2.4:
                    # Decorative light blue trim stripe along cart apron
                    put(img, x, y, PAL["blue"][5] if nx < 0.05 else PAL["blue"][3])
                else:
                    if nx < -0.25:
                        put(img, x, y, PAL["blue"][4])
                    elif nx < 0.22:
                        put(img, x, y, PAL["blue"][3])
                    elif nx < 0.62:
                        put(img, x, y, PAL["blue"][2])
                    else:
                        put(img, x, y, PAL["blue"][1])

    # 6. Single fluted yellow lemon tart filling the circular bed, missing 1 slice
    tcx, tcy_top = 22.5, 10.6
    trx, try_ = 12.4, 8.0
    slice_a1 = math.radians(34.0)
    slice_a2 = math.radians(102.0)

    def in_tart_disc(px, py_plane):
        u = (px - tcx) / trx
        v = (py_plane - tcy_top) / try_
        rn = math.hypot(u, v)
        th = math.atan2(v, u)
        if slice_a1 < th < slice_a2:
            return False, rn, th, 1.0
        r_flute = 0.97 + 0.042 * math.cos(18.0 * th)
        return (rn <= r_flute), rn, th, r_flute

    # Drop shadow cast by the cut tart onto the exposed dark wood planks
    for y in range(12, 22):
        for x in range(21, 35):
            d_floor = math.hypot((x - bcx) / brx_in, (y - (bcy + 0.3)) / bry_in)
            if d_floor <= 0.96:
                ok_shift, _, th_s, _ = in_tart_disc(x - 1.3, (y - 2.6) - 0.5)
                ok_here, _, _, _ = in_tart_disc(x, y - 2.6)
                if ok_shift and not ok_here:
                    put(img, x, y, PAL["darkwood"][0])

    # Render tart volume from bottom layer (dz=2 on wood floor) up to top face (dz=0)
    # First build full silhouette mask of the tart so its outer perimeter gets a clean crust outline
    tart_total_mask = [[False] * w for _ in range(h)]
    for dz in (2, 1, 0):
        for y in range(h):
            for x in range(w):
                ok, _, _, _ = in_tart_disc(x, y - dz)
                if ok:
                    tart_total_mask[y][x] = True

    for dz in (2, 1, 0):
        for y in range(h):
            for x in range(w):
                ok, rn, th, r_flute = in_tart_disc(x, y - dz)
                if not ok:
                    continue

                is_curd = (rn < 0.81)
                flute_wave = math.cos(18.0 * th)
                # Outer silhouette outline (crust ramp darkest shade, except inside radial slice cut)
                near_cut1 = abs(th - slice_a1) < 0.16 and rn < r_flute - 0.06
                near_cut2 = abs(th - slice_a2) < 0.16 and rn < r_flute - 0.06

                if is_border(tart_total_mask, x, y, w, h) and not (near_cut1 or near_cut2):
                    put(img, x, y, PAL["yellow"][0])
                    continue

                if dz > 0:
                    # Vertical 3D walls: outer fluted pastry shell OR inner missing-slice cut walls
                    if not is_curd:
                        # Baked pastry wall (outer fluted wall or cut crust rim)
                        if dz == 2 and (near_cut1 or near_cut2):
                            put(img, x, y, PAL["yellow"][0])
                        else:
                            lit_wall = (math.cos(th) * -0.55 + math.sin(th) * -0.45) + 0.25 * flute_wave
                            if lit_wall > 0.05:
                                put(img, x, y, PAL["floorwood"][4])
                            elif lit_wall > -0.25:
                                put(img, x, y, PAL["floorwood"][3])
                            else:
                                put(img, x, y, PAL["floorwood"][2])
                    else:
                        # Inner cut cross-section of the missing slice
                        # Bottom 1px (dz == 2) is the thin baked bottom tart crust on the dark wood
                        d_a1 = abs(th - slice_a1)
                        d_a2 = abs(th - slice_a2)
                        if rn < 0.14:
                            # Center vertical apex corner crease
                            put(img, x, y, PAL["yellow"][0] if dz == 2 else PAL["yellow"][1])
                        elif dz == 2:
                            put(img, x, y, PAL["floorwood"][3] if d_a1 < d_a2 else PAL["floorwood"][2])
                        else:
                            # Smooth yellow lemon curd filling thickness
                            if d_a1 < d_a2:
                                # Upper-right cut wall faces front-left toward light
                                put(img, x, y, PAL["yellow"][4] if dz == 1 else PAL["yellow"][3])
                            else:
                                # Left cut wall faces right into shade
                                put(img, x, y, PAL["yellow"][2] if dz == 1 else PAL["yellow"][1])
                else:
                    # Top surface of the tart (dz == 0)
                    if not is_curd:
                        # Scalloped/fluted golden pastry crust rim
                        if rn >= r_flute - 0.075 and not (near_cut1 or near_cut2):
                            put(img, x, y, PAL["yellow"][0])
                            continue
                        top_lit = ((x - tcx) * -0.6 + (y - tcy_top) * -0.8) / 10.0 + 0.35 * flute_wave
                        if top_lit > 0.42:
                            put(img, x, y, PAL["cedar"][6])
                        elif top_lit > 0.12:
                            put(img, x, y, PAL["straw"][4])
                        elif top_lit > -0.20:
                            put(img, x, y, PAL["floorwood"][4])
                        else:
                            put(img, x, y, PAL["floorwood"][3])
                    else:
                        # Luscious glossy yellow lemon curd top
                        u = (x - tcx) / trx
                        v = (y - tcy_top) / try_
                        # Subtle golden-amber recessed shadow just inside top-left pastry lip
                        if rn > 0.72 and (u + v) < -0.25:
                            put(img, x, y, PAL["yellow"][3])
                        elif near_cut1 or near_cut2:
                            # Crisp knife-cut highlight edge along the missing slice
                            put(img, x, y, PAL["yellow"][5])
                        else:
                            # Specular glossy curd highlight in top-left quadrant
                            d_spec = math.hypot((u + 0.32) / 0.24, (v + 0.30) / 0.18)
                            if d_spec <= 0.65:
                                put(img, x, y, PAL["cream"][6])
                            elif (u * 0.6 + v * 0.8) < -0.18:
                                put(img, x, y, PAL["yellow"][5])
                            elif (u * 0.6 + v * 0.8) < 0.36:
                                put(img, x, y, PAL["yellow"][4])
                            else:
                                put(img, x, y, PAL["yellow"][3])

    # 7. Front right wooden push-handle with steel mounting bracket
    for yy in range(17, 20):
        for xx in range(34, 37):
            if yy in (17, 19) or xx == 34:
                put(img, xx, yy, PAL["steel"][0])
            else:
                put(img, xx, yy, PAL["steel"][4])
    draw_beam(35.5, 18.0, 46.0, 15.6, 1.5, PAL["wood"], dark_bias=0)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-purple-corn-fan", (32, 16), build_purple_corn_fan()),
        ("fa-market-rolling-pin-bin", (32, 32), build_rolling_pin_bin()),
        ("fa-market-lemon-tart-cart", (48, 32), build_lemon_tart_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()