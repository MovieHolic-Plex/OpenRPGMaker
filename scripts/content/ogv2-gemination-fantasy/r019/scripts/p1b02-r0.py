import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAMPS = {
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


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAMPS.items()}
VALID_RGBS = {c[:3] for ramp in RAMPS.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def draw_line(img, x0, y0, x1, y1, color, thickness=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t))
        if thickness == 1:
            put_px(img, px, py, color)
        else:
            r = thickness // 2
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r + 0.5:
                        put_px(img, px + dx, py + dy, color)


def draw_spice_cone(img, tip_x, tip_y, base_y, rx, ry, ramp, rng, has_scoop=False):
    h_cone = max(1, base_y - tip_y)
    # Build pixel mask & shading for cone
    cone_pixels = set()
    for y in range(tip_y, base_y + int(ry) + 2):
        # At vertical level y, determine horizontal span
        if y <= base_y:
            t = (y - tip_y) / h_cone
            cur_rx = max(0.6, rx * (t ** 0.92))
            cur_cy = y
            # Lower boundary curves gently near base
            x_min = int(math.floor(tip_x - cur_rx - 1))
            x_max = int(math.ceil(tip_x + cur_rx + 1))
            for x in range(x_min, x_max + 1):
                if abs(x - tip_x) <= cur_rx:
                    cone_pixels.add((x, y))
        # Also fill elliptical base cap centered at (tip_x, base_y)
    for y in range(int(base_y - ry - 1), int(base_y + ry + 2)):
        for x in range(int(tip_x - rx - 1), int(tip_x + rx + 2)):
            dx = (x - tip_x) / max(0.5, rx)
            dy = (y - base_y) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0 and y >= base_y - 1:
                cone_pixels.add((x, y))

    # Carve slight notch out of outline if scooped? Keep volume solid with deep concave hollow on front-right face
    scoop_cx = tip_x + 2.0
    scoop_cy = tip_y + h_cone * 0.58
    scoop_rx = 4.3
    scoop_ry = 4.8

    if has_scoop:
        # Slightly indent silhouette on right slope where scoop bites in
        to_remove = set()
        for (x, y) in cone_pixels:
            if x > tip_x + 3 and abs(y - (scoop_cy - 1)) <= 2.5:
                # Shave 1px off extreme right edge at scoop height
                if (x + 1, y) not in cone_pixels:
                    to_remove.add((x, y))
        cone_pixels -= to_remove

    # Render interior shading and material outline
    n_shades = len(ramp)
    for (x, y) in cone_pixels:
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cone_pixels:
                is_border = True
                break
        if is_border:
            # Darkest shade of material ramp for crisp outline
            put_px(img, x, y, ramp[0])
            continue

        # Compute local cone width at y
        eff_y = min(y, base_y)
        t = max(0.05, (eff_y - tip_y) / h_cone)
        local_rx = max(1.0, rx * t)
        nx_norm = (x - tip_x) / local_rx  # -1 (left/lit) to +1 (right/shadow)
        ny_norm = (y - tip_y) / (h_cone + ry)

        # Light from top-left: left slope bright, right slope dark, bottom slightly darker
        light = 0.62 - 0.42 * nx_norm - 0.14 * ny_norm
        # Granular spice powder texture
        grain = ((x * 13 + y * 29) % 7 - 3) * 0.038 + (rng.random() - 0.5) * 0.05
        val = light + grain

        if has_scoop:
            sdx = (x - scoop_cx) / scoop_rx
            sdy = (y - scoop_cy) / scoop_ry
            sdist2 = sdx * sdx + sdy * sdy
            if sdist2 <= 1.0:
                # Inside concave scoop hollow: light catches bottom-right inner wall, top-left inner lip casts deep shadow!
                inner_light = 0.28 + 0.34 * sdx + 0.28 * sdy
                if sdist2 > 0.72:
                    # Sharp rim ridge around the scoop hollow
                    if sdx < 0.1 and sdy < 0.2:
                        idx = min(n_shades - 1, n_shades - 1)  # Bright outer lip catching top-left light
                    else:
                        idx = 1
                else:
                    idx = max(1, min(n_shades - 2, int(inner_light * (n_shades - 1))))
                put_px(img, x, y, ramp[idx])
                continue
            elif sdist2 <= 1.38 and sdx < 0.25 and sdy < 0.35:
                # Highlighted upper-left ridge of the scoop cut
                val += 0.24

        idx = int(round(val * (n_shades - 1)))
        idx = max(1, min(n_shades - 1, idx))
        # Keep extreme bright highlight compact near top-left ridge
        if idx == n_shades - 1 and (nx_norm > -0.15 or ny_norm > 0.68):
            idx = n_shades - 2
        put_px(img, x, y, ramp[idx])


def make_spice_cones():
    # 48x32 px: A shallow hammered copper tray holds three steep cones of saffron-yellow, brick-red, and ocher spice,
    # with a scoop-shaped hollow in the front cone.
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(4201)

    shadow_dark = RAMPS["ink"][0]
    shadow_mid = RAMPS["ink"][1]
    copper = RAMPS["floorwood"]  # 6 shades: rich hammered copper/bronze (#3c1e24 -> #dcb070)
    copper_hi = RAMPS["orange"][5]  # #f6cc7c specular glint on copper rim
    saffron = RAMPS["yellow"]     # 6 shades: saffron-yellow
    brick_red = RAMPS["red"]      # 6 shades: rich brick/crimson spice
    ocher = RAMPS["orange"]       # 6 shades: warm ocher spice

    # 1. Soft opaque contact shadow under the shallow copper tray
    draw_ellipse_filled(img, 24.0, 24.8, 21.5, 6.2, shadow_mid)
    draw_ellipse_filled(img, 24.0, 24.3, 20.2, 5.5, shadow_dark)

    # 2. Hammered copper tray (3/4 top-down ellipse: clear top plane + shallow hammered front lip)
    tray_cx, tray_cy = 23.5, 20.8
    outer_rx, outer_ry = 20.5, 6.6
    front_depth = 3

    # Build tray body mask (front wall + top rim)
    tray_front_pixels = set()
    for d in range(1, front_depth + 1):
        for y in range(int(tray_cy - outer_ry - 1), int(tray_cy + outer_ry + d + 2)):
            for x in range(int(tray_cx - outer_rx - 1), int(tray_cx + outer_rx + 2)):
                dx = (x - tray_cx) / outer_rx
                dy = (y - (tray_cy + d)) / outer_ry
                if dx * dx + dy * dy <= 1.0:
                    tray_front_pixels.add((x, y))

    tray_top_pixels = set()
    for y in range(int(tray_cy - outer_ry - 1), int(tray_cy + outer_ry + 2)):
        for x in range(int(tray_cx - outer_rx - 1), int(tray_cx + outer_rx + 2)):
            dx = (x - tray_cx) / outer_rx
            dy = (y - tray_cy) / outer_ry
            if dx * dx + dy * dy <= 1.0:
                tray_top_pixels.add((x, y))

    all_tray = tray_front_pixels | tray_top_pixels

    # Render front wall of hammered copper tray
    for (x, y) in all_tray:
        is_outer = any((nx, ny) not in all_tray for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer:
            put_px(img, x, y, copper[0])
            continue

        dx = (x - tray_cx) / outer_rx
        dy = (y - tray_cy) / outer_ry

        if (x, y) not in tray_top_pixels:
            # Front vertical/curved hammered lip
            hammer = ((x // 2 + y) % 3) - 1
            base_val = 2.4 - 1.3 * dx + 0.35 * hammer
            idx = max(1, min(4, int(round(base_val))))
            put_px(img, x, y, copper[idx])
        else:
            # Top plane of tray: raised outer rim + recessed hammered floor
            r2 = dx * dx + dy * dy
            if r2 >= 0.74:
                # Rolled copper rim
                rim_light = 3.8 - 1.4 * dx - 0.8 * dy
                hammer = ((x + y) % 3) * 0.3
                idx = max(1, min(5, int(round(rim_light + hammer))))
                if idx == 5 and dx < -0.35 and dy < 0.1 and (x % 3 == 0):
                    put_px(img, x, y, copper_hi)
                else:
                    put_px(img, x, y, copper[idx])
            else:
                # Recessed interior tray bed with hammered dimples + shadow from cones
                dimple = 1 if ((x * 3 + y * 5) % 7 in (0, 3)) else 0
                bed_light = 2.3 - 0.8 * dx + 0.5 * dy + 0.45 * dimple
                idx = max(1, min(4, int(round(bed_light))))
                put_px(img, x, y, copper[idx])

    # Inner rim crease (dark line separating rim from sunken bed on back/left)
    for y in range(int(tray_cy - outer_ry), int(tray_cy + outer_ry + 1)):
        for x in range(int(tray_cx - outer_rx), int(tray_cx + outer_rx + 1)):
            dx = (x - tray_cx) / (outer_rx * 0.85)
            dy = (y - (tray_cy + 0.3)) / (outer_ry * 0.80)
            d2 = dx * dx + dy * dy
            if 0.90 <= d2 <= 1.06 and y < tray_cy + 2:
                put_px(img, x, y, copper[1])

    # Small side handles on left & right of hammered copper tray
    for side in (-1, 1):
        hx = int(round(tray_cx + side * (outer_rx + 1.2)))
        hy = int(round(tray_cy + 0.5))
        for dy in (-1, 0, 1, 2):
            for dx in (-1, 0, 1):
                px, py = hx + dx, hy + dy
                if dy in (-1, 2) or abs(dx) == 1:
                    put_px(img, px, py, copper[0])
                else:
                    put_px(img, px, py, copper[4 if side == -1 else 2])

    # Cast dark ambient shadows on tray floor before drawing the 3 steep cones
    draw_ellipse_filled(img, 14.5, 19.5, 8.2, 2.5, copper[1])
    draw_ellipse_filled(img, 33.0, 19.5, 8.2, 2.5, copper[1])
    draw_ellipse_filled(img, 24.5, 22.8, 9.2, 2.8, copper[0])

    # 3. Back-left cone: Steep Brick-Red spice cone
    draw_spice_cone(
        img,
        tip_x=14,
        tip_y=4,
        base_y=19,
        rx=8.2,
        ry=2.7,
        ramp=brick_red,
        rng=rng,
        has_scoop=False,
    )

    # 4. Back-right cone: Steep Ocher spice cone
    draw_spice_cone(
        img,
        tip_x=33,
        tip_y=5,
        base_y=19,
        rx=8.0,
        ry=2.7,
        ramp=ocher,
        rng=rng,
        has_scoop=False,
    )

    # 5. Front-center cone: Steep Saffron-Yellow spice cone with a distinct scoop-shaped hollow
    draw_spice_cone(
        img,
        tip_x=23,
        tip_y=6,
        base_y=22,
        rx=9.2,
        ry=3.1,
        ramp=saffron,
        rng=rng,
        has_scoop=True,
    )

    # Subtle spilled spice grains on tray bed & front rim overlap so cones sit naturally inside the lip
    spill_pts = [
        (10, 21, brick_red[3]), (11, 22, brick_red[2]), (8, 20, brick_red[4]),
        (36, 21, ocher[3]), (38, 20, ocher[4]), (35, 22, ocher[2]),
        (29, 23, saffron[4]), (31, 23, saffron[3]), (18, 23, saffron[3]),
    ]
    for sx, sy, scol in spill_pts:
        put_px(img, sx, sy, scol)

    # Re-establish front lip of copper tray overlapping very bottom pixel of front cone so cone rests IN tray
    for x in range(11, 37):
        dx = (x - tray_cx) / outer_rx
        y_rim_top = int(round(tray_cy + outer_ry * math.sqrt(max(0.0, 1.0 - dx * dx)) - 0.8))
        for ry_off in range(0, 3):
            yy = y_rim_top + ry_off
            if ry_off == 0:
                col = copper[5] if dx < -0.15 else (copper[4] if dx < 0.25 else copper[3])
            elif ry_off == 1:
                hammer = (x // 2) % 2
                col = copper[3 + hammer] if dx < 0.1 else copper[2 + hammer]
            else:
                col = copper[0]
            if 0 <= yy < h:
                # Keep outer silhouette bottom clean
                cur = img.getpixel((x, yy))
                if cur[3] > 0:
                    put_px(img, x, yy, col)

    return img


def draw_broad_wheel(img, cx, cy, rx, ry, tread_w, wheel_ramp, hub_ramp, angle_skew=0.25):
    # Broad 3/4 wooden wheel: visible cylindrical tread thickness + circular/elliptical wooden face + iron/steel hub
    pixels = {}
    # Tread offset vector (broad drum thickness going back-right or back-left)
    tx_step = tread_w
    for s in range(tx_step, -1, -1):
        ox = cx + s * 0.75
        oy = cy - s * 0.25
        is_front_face = (s == 0)
        for y in range(int(oy - ry - 2), int(oy + ry + 3)):
            for x in range(int(ox - rx - 2), int(ox + rx + 3)):
                dx = (x - ox) / max(0.5, rx)
                dy = (y - oy) / max(0.5, ry) + dx * angle_skew * 0.2
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if not is_front_face:
                        # Cylindrical broad wooden tread surface: top lit, bottom dark, cross-plank lines
                        plank = 1 if ((y + x // 2) % 3 == 0) else 0
                        if dy < -0.45:
                            sh = 5 - plank
                        elif dy < 0.15:
                            sh = 4 - plank
                        else:
                            sh = 2
                        pixels[(x, y)] = ("wheel", max(1, min(len(wheel_ramp) - 1, sh)))
                    else:
                        # Front wooden disk face of the wheel
                        dist = math.sqrt(r2)
                        if dist > 0.72:
                            # Wooden rim band
                            sh = 5 if (dx < 0 and dy < 0) else (4 if dy < 0.2 else 3)
                            pixels[(x, y)] = ("wheel", sh)
                        elif dist > 0.34:
                            # Recessed wooden dish / spokes
                            spoke = (abs(dx) < 0.22 or abs(dy) < 0.22)
                            if spoke:
                                sh = 4 if dy < 0 else 3
                            else:
                                sh = 2 if dy < 0 else 1
                            pixels[(x, y)] = ("wheel", sh)
                        else:
                            # Central metal axle hub
                            sh = 4 if (dx < 0 and dy < 0) else 2
                            pixels[(x, y)] = ("hub", sh)

    # Outline each material cleanly with ramp[0]
    all_pts = set(pixels.keys())
    for (x, y), (mat, sh) in pixels.items():
        is_edge = any((nx, ny) not in all_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        ramp = wheel_ramp if mat == "wheel" else hub_ramp
        if is_edge:
            put_px(img, x, y, ramp[0])
        else:
            put_px(img, x, y, ramp[min(len(ramp) - 1, sh)])


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    px, py = x + 0.0, y + 0.0
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def make_sand_sailer():
    # 48x48 px: A low sand yacht stands on three broad wooden wheels,
    # with an ocher crescent sail stretched between two spars and a red seat sunk into the pointed chassis.
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    shadow_dark = RAMPS["ink"][0]
    shadow_mid = RAMPS["ink"][1]
    hull_wood = RAMPS["wood"]       # 7 shades: sturdy desert hardwood chassis
    wheel_wood = RAMPS["cedar"]     # 7 shades: broad lighter-grained wooden wheels for crisp contrast
    spar_wood = RAMPS["darkwood"]   # 6 shades: dark timber mast & curved spars
    iron = RAMPS["steel"]           # 7 shades: axle brackets & fittings
    red_seat = RAMPS["red"]         # 6 shades: vibrant red cushioned cockpit seat
    ocher_sail = RAMPS["orange"]    # 6 shades: rich ocher crescent sail
    sail_hi = RAMPS["yellow"][4]    # #ecd060 warm sun highlight on upper-left belly of ocher sail
    rope_ramp = RAMPS["cream"]      # rigging tie lines

    # Orientation: 3/4 top-down view pointing toward bottom-left / front-left (classic RPG 3/4 vehicle pose!)
    # - Pointed bow at front-left (x=6, y=37), broad rear axle crossbeam at back-right (around x=25..42, y=26..38)
    # - Clearly visible top deck plane of pointed chassis + 3px front/side hull depth
    # - Three broad wooden wheels:
    #     1) Far/back-left rear wheel (partially visible behind hull at x=21, y=25)
    #     2) Front nose wheel under/ahead of pointed bow (x=10, y=39)
    #     3) Near/front-right rear wheel on extended wooden outrigger axle (x=38, y=36)
    # - Sunken red seat clearly visible inside cockpit cutout on top plane (around x=21..31, y=28..34)
    # - Two wooden spars rising from mast step & stern framing a bold sweeping Ocher Crescent Sail filling y=2..28!

    # 1. Ground contact shadows (opaque dark ink shades)
    draw_ellipse_filled(img, 23.5, 38.5, 19.0, 6.2, shadow_mid)
    draw_ellipse_filled(img, 11.0, 42.2, 6.8, 2.6, shadow_dark)
    draw_ellipse_filled(img, 38.0, 40.5, 6.8, 2.8, shadow_dark)
    draw_ellipse_filled(img, 23.0, 37.5, 13.5, 4.4, shadow_dark)

    # 2. Far rear wheel (back-left wheel peeking above/behind rear axle beam)
    draw_broad_wheel(img, cx=22.0, cy=25.5, rx=4.2, ry=4.6, tread_w=4, wheel_ramp=wheel_wood, hub_ramp=iron)

    # 3. Rear wooden axle crossbeam connecting rear wheels across stern
    axle_top = [(22, 26), (26, 25), (40, 33), (36, 35)]
    axle_side = [(22, 28), (36, 35), (36, 37), (22, 30)]
    beam_pts = {}
    for y in range(23, 39):
        for x in range(20, 42):
            if point_in_poly(x, y, axle_top):
                beam_pts[(x, y)] = 5 if x < 31 else 4
            elif point_in_poly(x, y, axle_side):
                beam_pts[(x, y)] = 2
    for (x, y), sh in beam_pts.items():
        edge = any((nx, ny) not in beam_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        put_px(img, x, y, hull_wood[0] if edge else hull_wood[sh])

    # 4. Pointed low wooden chassis (3/4 top-down: wide top deck plane + visible side/front vertical hull thickness)
    # Bow tip at (5, 35), widening smoothly back to stern at (32, 26) .. (36, 32)
    deck_poly = [
        (5, 35),    # sharp pointed bow nose
        (14, 29),   # port forward gunwale
        (27, 25),   # port stern corner
        (35, 30),   # starboard stern corner
        (22, 36),   # starboard mid gunwale
        (11, 37),   # starboard bow curve
    ]
    hull_depth = 4
    chassis_top = set()
    chassis_wall = set()
    for y in range(23, 43):
        for x in range(3, 39):
            if point_in_poly(x, y, deck_poly):
                chassis_top.add((x, y))
            else:
                for d in range(1, hull_depth + 1):
                    if point_in_poly(x, y - d, deck_poly):
                        chassis_wall.add((x, y))
                        break

    all_chassis = chassis_top | chassis_wall
    for (x, y) in all_chassis:
        is_outer = any((nx, ny) not in all_chassis for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer:
            put_px(img, x, y, hull_wood[0])
            continue

        if (x, y) in chassis_top:
            # Check if on inner border next to front wall (gunwale highlight ridge)
            near_front_drop = (x, y + 1) in chassis_wall
            # Longitudinal wood plank seams running bow-to-stern (slope ~ -0.35)
            plank_band = int(round((y + 0.36 * x))) % 3
            if near_front_drop:
                sh = 6 if x < 20 else 5
            else:
                base_sh = 5 if (x + y < 53) else 4
                if plank_band == 0:
                    base_sh -= 1
                sh = max(2, min(6, base_sh))
            put_px(img, x, y, hull_wood[sh])
        else:
            # Side/front thickness face of pointed hull (darker on bottom/right)
            sh = 3 if x < 16 else 2
            if (x, y + 1) not in all_chassis:
                sh = 1
            put_px(img, x, y, hull_wood[sh])

    # Iron bow cap & front fork bracket holding the front wheel
    for bx, by, bsh in [
        (5, 35, 5), (6, 35, 6), (6, 36, 4), (7, 35, 5), (7, 36, 3), (5, 36, 2),
        (8, 37, 3), (9, 37, 4),
    ]:
        put_px(img, bx, by, iron[bsh])

    # 5. Sunken Red Seat inside the cockpit well of the pointed chassis
    # Cockpit opening on top deck: centered around x=20..30, y=27..33
    cockpit_poly = [
        (17, 32),
        (23, 28),
        (31, 29),
        (29, 33),
        (21, 34),
    ]
    cockpit_pts = set()
    for y in range(26, 36):
        for x in range(15, 34):
            if point_in_poly(x, y, cockpit_poly):
                cockpit_pts.add((x, y))

    # Raised red backrest bolster at rear-right of sunken seat
    backrest_pts = set()
    for y in range(25, 32):
        for x in range(25, 33):
            dx = (x - 28.5) / 3.4
            dy = (y - 28.2) / 2.6
            if dx * dx + dy * dy <= 1.0 and (x + y >= 53):
                backrest_pts.add((x, y))

    seat_all = cockpit_pts | backrest_pts
    for (x, y) in seat_all:
        is_edge = any((nx, ny) not in seat_all for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, red_seat[0])
            continue
        if (x, y) in backrest_pts and y <= 29:
            # Curved padded red backrest catching top-left sun
            sh = 5 if x < 29 else 4
            put_px(img, x, y, red_seat[sh])
        else:
            # Sunken seat well: dark shadow under front-left coaming lip, quilted red cushion deeper inside
            if y <= 29 and x <= 24:
                sh = 1  # Sunken recessed shadow from cockpit rim
            elif (x + y) % 3 == 0:
                sh = 2  # Cushion pleat crease
            else:
                sh = 4 if x < 25 else 3
            put_px(img, x, y, red_seat[sh])

    # 6. Front broad wooden wheel (positioned at bow nose fork, overlapping lower bow edge)
    draw_broad_wheel(img, cx=10.5, cy=39.0, rx=4.2, ry=4.5, tread_w=4, wheel_ramp=wheel_wood, hub_ramp=iron)
    # Wooden/iron fork strut linking bow chassis down to front wheel hub
    draw_line(img, 9, 35, 10, 39, iron[0], thickness=1)
    draw_line(img, 8, 35, 9, 39, iron[4], thickness=1)

    # 7. Near rear-right broad wooden wheel on the starboard axle end
    draw_broad_wheel(img, cx=38.0, cy=36.0, rx=4.6, ry=5.2, tread_w=4, wheel_ramp=wheel_wood, hub_ramp=iron)

    # 8. Mast, Two Spars, and Sweeping Ocher Crescent Sail
    # Mast step on forward deck at (15, 31).
    # Spar 1 (tall curving/raked upper yard/mast spar): rises from (15, 31) up-left to (12, 16) and curves gracefully to peak (30, 3)
    # Spar 2 (lower boom / jaw spar): angles from mast joint (15, 28) sweeping out to aft horn (43, 21)
    # Between these two spars stretches a bold crescent-shaped ocher sail billowing toward top-left!

    # First draw rigging stay line in background from bow (6, 35) to mid-mast (13, 18)
    draw_line(img, 6, 34, 13, 18, rope_ramp[2], thickness=1)
    # Sheet rope from lower boom end (40, 22) down to stern cleat (33, 30)
    draw_line(img, 40, 22, 33, 29, rope_ramp[1], thickness=1)

    # Construct Crescent Sail geometry mathematically:
    # Outer convex luff/head arc (stretched along upper curved spar + billowing outward to top-left)
    # Inner concave leech curve (carving a dramatic crescent moon cutout on the lower-right / aft side)
    sail_pixels = set()
    upper_spar_pts = []
    lower_spar_pts = []

    # Parameterize upper spar curve from mast base-joint (14, 26) through (12, 13) to top horn (31, 3)
    for i in range(120):
        t = i / 119.0
        # Quadratic Bezier: P0=(14, 26), P1=(9, 6), P2=(31, 3)
        ux = (1 - t) ** 2 * 14.0 + 2 * (1 - t) * t * 9.0 + t ** 2 * 31.0
        uy = (1 - t) ** 2 * 26.0 + 2 * (1 - t) * t * 6.0 + t ** 2 * 3.0
        upper_spar_pts.append((ux, uy))

    # Parameterize lower boom spar from mast joint (14, 26) to lower-right horn (43, 20)
    for i in range(100):
        t = i / 99.0
        # Slight upward curve boom: P0=(14, 26), P1=(28, 25), P2=(43, 20)
        lx = (1 - t) ** 2 * 14.0 + 2 * (1 - t) * t * 28.0 + t ** 2 * 43.0
        ly = (1 - t) ** 2 * 26.0 + 2 * (1 - t) * t * 25.0 + t ** 2 * 20.0
        lower_spar_pts.append((lx, ly))

    # Concave inner crescent leech connecting top horn (31, 3) to boom horn (43, 20)
    # Curves inward toward the belly center P1=(23, 15) so the sail forms an unmistakable crescent!
    # Actually let's fill the region bounded by:
    #   Outer curve: P0=(14, 26) -> P1=(9, 6) -> P2=(31, 3)
    #   Lower curve along boom to horn, OR crescent horns at (31, 3) and (43, 20) with concave bite!
    # Wait: "an ocher crescent sail stretched between two spars":
    # If Spar 1 goes from mast (14, 27) up to top horn (31, 3) and Spar 2 goes from mast (14, 27) out to aft horn (43, 20),
    # then the sail fills between the curved outer belly/spar from (31, 3) around (12, 15) down to (15, 26) -> (43, 20),
    # AND the outer trailing edge between the two spar tips (31, 3) and (43, 20) curves deeply INWARD (concave crescent leech)!
    for y in range(2, 29):
        for x in range(8, 45):
            # Test if inside outer convex boundary & outside inner concave cutout
            # Use normalized coordinates relative to crescent center (36, 11)
            # Outer boundary check:
            # 1) Above lower spar curve y <= ly(x)
            # Find approximate y on lower spar for x
            in_below_boom = False
            if x <= 14:
                max_y = 26.0 - (14.0 - x) * 1.2
            else:
                tx = min(1.0, max(0.0, (x - 14.0) / 29.0))
                max_y = (1 - tx) ** 2 * 26.0 + 2 * (1 - tx) * tx * 25.0 + tx ** 2 * 20.0
            if y > max_y + 0.4:
                continue

            # 2) Inside outer upper-left billowing curve from (14,26) via (9,6) to (31,3) and over to (43,20)
            # Ellipse centered at (27.5, 16.5) with tilted axes gives clean smooth crescent outer arc
            ang = -0.35
            dx = x - 27.0
            dy = y - 16.0
            rx_rot = dx * math.cos(ang) - dy * math.sin(ang)
            ry_rot = dx * math.sin(ang) + dy * math.cos(ang)
            outer_d = (rx_rot / 16.5) ** 2 + (ry_rot / 13.2) ** 2

            # Inner concave cutout ellipse centered off to upper-right (37.8, 10.8) carving the crescent hollow!
            cdx = x - 38.2
            cdy = y - 10.2
            crx = cdx * math.cos(ang) - cdy * math.sin(ang)
            cry = cdx * math.sin(ang) + cdy * math.cos(ang)
            inner_cut = (crx / 12.2) ** 2 + (cry / 8.8) ** 2

            if outer_d <= 1.0 and inner_cut >= 1.0:
                sail_pixels.add((x, y))

    # Ensure sail attaches cleanly right up to the two spar tips (30, 3) and (42, 20) and mast tack (14, 26)
    for (ux, uy) in upper_spar_pts:
        ix, iy = int(round(ux)), int(round(uy))
        if 3 <= iy <= 26 and ix <= 31:
            sail_pixels.add((ix, iy))
            sail_pixels.add((ix + 1, iy + 1))
    for (lx, ly) in lower_spar_pts:
        ix, iy = int(round(lx)), int(round(ly))
        if ix <= 42:
            sail_pixels.add((ix, iy))
            sail_pixels.add((ix, iy - 1))

    # Render Ocher Crescent Sail with billowing 3D volume, stitched panel seams, and ramp[0] outline
    for (x, y) in sail_pixels:
        is_edge = any((nx, ny) not in sail_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, ocher_sail[0])
            continue

        # Billowing wind belly centered around upper-left (17, 13), shading darker toward lower-right & edges
        bdx = (x - 17.5) / 14.0
        bdy = (y - 12.5) / 11.0
        belly = math.sqrt(bdx * bdx + bdy * bdy)

        # Diagonal sailcloth panel seam lines
        seam = ((x + y * 2) % 11 == 0)

        light = 0.92 - 0.52 * belly - 0.15 * ((x - 20) / 22.0) - 0.12 * ((y - 14) / 14.0)
        if seam:
            light -= 0.16

        idx = max(1, min(5, int(round(light * 5))))
        if idx == 5 and belly < 0.36 and not seam:
            # Small bright sun highlight on full upper-left wind belly
            put_px(img, x, y, sail_hi if (x + y) % 2 == 0 else ocher_sail[5])
        else:
            put_px(img, x, y, ocher_sail[idx])

    # Now draw the Vertical Mast Post from deck step (15, 31) up to spar junction (14, 25)
    for my in range(25, 32):
        put_px(img, 13, my, spar_wood[0])
        put_px(img, 14, my, spar_wood[5])
        put_px(img, 15, my, spar_wood[3])
        put_px(img, 16, my, spar_wood[0])
    # Mast step collar on deck
    for mx in range(13, 17):
        put_px(img, mx, 31, iron[3 if mx < 15 else 1])

    # Draw Spar 1 (curved upper/forward spar) cleanly along the leading edge of the crescent sail
    spar1_set = set()
    for (ux, uy) in upper_spar_pts:
        ix, iy = int(round(ux)), int(round(uy))
        spar1_set.add((ix, iy))
        spar1_set.add((ix, iy - 1))

    # Draw Spar 2 (lower boom spar) stretching from mast (14, 26) out to aft horn (43, 20)
    spar2_set = set()
    for (lx, ly) in lower_spar_pts:
        ix, iy = int(round(lx)), int(round(ly))
        spar2_set.add((ix, iy))
        spar2_set.add((ix, iy + 1))

    all_spars = spar1_set | spar2_set
    for (x, y) in all_spars:
        # Outline darkwood spar pixels where bordering transparency, highlight top-left side
        has_trans = any(
            not (0 <= nx < w and 0 <= ny < h) or img.getpixel((nx, ny))[3] == 0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if has_trans and (x, y - 1) not in all_spars:
            put_px(img, x, y, spar_wood[0])
        elif (x, y - 1) not in all_spars:
            put_px(img, x, y, spar_wood[5])
        elif (x, y + 1) not in all_spars:
            put_px(img, x, y, spar_wood[1])
        else:
            put_px(img, x, y, spar_wood[4])

    # Rope lashing ties at mast throat (14, 26) and both spar tips (31, 3) and (43, 20)
    for lx, ly in [(14, 26), (15, 26), (14, 25), (31, 3), (30, 3), (43, 20), (42, 20)]:
        put_px(img, lx, ly, rope_ramp[4])

    return img


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-spice-cones", (48, 32), make_spice_cones()),
        ("fa-desert-sand-sailer", (48, 48), make_sand_sailer()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()