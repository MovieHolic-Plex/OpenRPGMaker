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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_boundary_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_contact_shadow(img, cx, cy, rx, ry):
    asphalt = PAL["asphalt"]
    for y in range(img.height):
        py = y + 0.5
        for x in range(img.width):
            px = x + 0.5
            d = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if d <= 0.62:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])


def draw_lot_cylinder():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    cream = PAL["cream"]

    # Soft opaque contact shadow under cylinder base
    draw_contact_shadow(img, 16.0, 27.6, 11.2, 3.1)

    # 1. Thick vermilion bamboo cylinder body
    cx = 16.0
    rx_cyl = 10.0
    body_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dx = (px - cx) / rx_cyl
            if abs(dx) < 1.0:
                arc = math.sqrt(1.0 - dx * dx)
                y_top = 12.0 - 1.0 * arc
                y_bot = 25.3 + 3.8 * arc
                if y_top <= py <= y_bot:
                    body_mask[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not body_mask[y][x]:
                continue
            if is_boundary_4(body_mask, x, y, w, h):
                put_px(img, x, y, red[0])
                continue
            px = x + 0.5
            dx = (px - cx) / rx_cyl
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))

            # Base cylindrical shading (top-left light)
            if dx < -0.74:
                shade = 3
            elif dx < -0.52:
                shade = 4
            elif dx < -0.26:
                shade = 5
            elif dx < 0.12:
                shade = 4
            elif dx < 0.44:
                shade = 3
            elif dx < 0.72:
                shade = 2
            else:
                shade = 1

            # Cast shadow directly beneath black rim overhang
            y_rim_front = 12.0 + 4.6 * arc
            if py < y_rim_front + 1.1:
                shade = max(1, shade - 2)

            # Bamboo node ring detail across mid-cylinder
            y_node = 17.6 + 2.9 * arc
            if abs(py - (y_node - 0.55)) < 0.52:
                shade = max(1, shade - 1)
            elif abs(py - (y_node + 0.45)) < 0.52:
                shade = min(5, shade + 1) if dx < 0.55 else shade

            put_px(img, x, y, red[shade])

    # 2. Gold band around the foot
    band_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dx = (px - cx) / rx_cyl
            if abs(dx) < 1.0:
                arc = math.sqrt(1.0 - dx * dx)
                y_btop = 21.6 + 3.6 * arc
                y_bbot = 25.3 + 3.8 * arc
                if y_btop <= py <= y_bbot:
                    band_mask[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not band_mask[y][x]:
                continue
            if is_boundary_4(band_mask, x, y, w, h):
                put_px(img, x, y, yellow[0])
                continue
            px = x + 0.5
            dx = (px - cx) / rx_cyl
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_bmid = 23.45 + 3.7 * arc

            if dx < -0.72:
                shade = 3
            elif dx < -0.50:
                shade = 4
            elif dx < -0.20:
                shade = 5 if py <= y_bmid + 0.3 else 4
            elif dx < 0.16:
                shade = 4 if py < y_bmid else 3
            elif dx < 0.48:
                shade = 3
            elif dx < 0.74:
                shade = 2
            else:
                shade = 1
            put_px(img, x, y, yellow[shade])

    # 3. Black rim (full top plane & dark interior hollow)
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            d_out = ((px - cx) / 10.0) ** 2 + ((py - 12.0) / 4.6) ** 2
            if d_out <= 1.0:
                rim_mask[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not rim_mask[y][x]:
                continue
            if is_boundary_4(rim_mask, x, y, w, h):
                put_px(img, x, y, kuro[0])
                continue
            px = x + 0.5
            d_in = ((px - cx) / 6.8) ** 2 + ((py - 11.6) / 2.1) ** 2
            if d_in < 0.85:
                # Deep interior hollow
                shade = 1 if (px > cx + 1.0 and py < 11.8) else 0
                put_px(img, x, y, kuro[shade])
            elif d_in <= 1.08:
                put_px(img, x, y, kuro[0])
            else:
                # Top lacquered surface of black rim
                ang_light = (px - cx) / 10.0 + (py - 12.0) / 4.6
                if ang_light < -0.65:
                    shade = 5
                elif ang_light < -0.15:
                    shade = 4
                elif ang_light < 0.45:
                    shade = 3
                else:
                    shade = 2
                put_px(img, x, y, kuro[shade])

    # 4. Fan of 5 broad pale divination slats projecting above the black rim
    # Ordered outer-to-center so overlapping slats layer naturally
    slats = [
        (11.6, 13.4, 6.2, 4.4, 2.05),
        (20.4, 13.4, 25.8, 4.8, 2.05),
        (13.6, 13.6, 10.7, 2.2, 2.10),
        (18.4, 13.6, 21.2, 2.5, 2.10),
        (16.0, 13.8, 15.9, 1.4, 2.15),
    ]

    for x0, y0, x1, y1, hw in slats:
        vx, vy = x1 - x0, y1 - y0
        length = math.hypot(vx, vy)
        tx, ty = vx / length, vy / length
        nx, ny = -ty, tx

        smask = [[False] * w for _ in range(h)]
        for y in range(h):
            py = y + 0.5
            for x in range(w):
                px = x + 0.5
                # Clip bottom of slats to cylinder hollow
                if py > 14.3:
                    continue
                pt = (px - x0) * tx + (py - y0) * ty
                pn = (px - x0) * nx + (py - y0) * ny
                taper = max(0.0, pt - (length - 0.9)) * 0.55
                if 0.0 <= pt <= length and (abs(pn) + taper) <= hw:
                    smask[y][x] = True

        for y in range(h):
            py = y + 0.5
            for x in range(w):
                if not smask[y][x]:
                    continue
                if is_boundary_4(smask, x, y, w, h):
                    put_px(img, x, y, cream[0])
                    continue
                px = x + 0.5
                pt = (px - x0) * tx + (py - y0) * ty
                pn = (px - x0) * nx + (py - y0) * ny

                if pt < 2.3:
                    shade = 2 if pn > 0.2 else 3
                elif pt > length - 2.3:
                    shade = 6 if pn <= 0.3 else 5
                else:
                    if pn < -0.35:
                        shade = 6
                    elif pn < 0.35:
                        shade = 5
                    else:
                        shade = 3 if pt < 5.0 else 4
                put_px(img, x, y, cream[shade])

    # Subtle red lot-tip mark on center slat top interior pixel
    draw.point((15, 3), fill=red[3])
    draw.point((16, 3), fill=red[2])

    # 5. Redraw front lip of black rim so slats clearly sit inside the cylinder
    front_rim = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            if py < 11.8:
                continue
            d_out = ((px - cx) / 10.0) ** 2 + ((py - 12.0) / 4.6) ** 2
            d_in = ((px - cx) / 6.8) ** 2 + ((py - 11.6) / 2.1) ** 2
            if d_out <= 1.0 and (d_in >= 1.0 or py >= 13.6):
                front_rim[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not front_rim[y][x]:
                continue
            px = x + 0.5
            d_out = ((px - cx) / 10.0) ** 2 + ((py - 12.0) / 4.6) ** 2
            d_in = ((px - cx) / 6.8) ** 2 + ((py - 11.6) / 2.1) ** 2
            if is_boundary_4(rim_mask, x, y, w, h) or (d_in < 1.38 and py < 14.8):
                put_px(img, x, y, kuro[0])
            else:
                dx = (px - cx) / 10.0
                if dx < -0.45:
                    shade = 5
                elif dx < 0.05:
                    shade = 4
                elif dx < 0.50:
                    shade = 3
                else:
                    shade = 2
                put_px(img, x, y, kuro[shade])
            _ = d_out

    return img


def draw_folded_fan():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    cream = PAL["cream"]

    # Soft opaque contact shadow beneath squat floor shoe & wide wings
    draw_contact_shadow(img, 24.0, 28.0, 14.2, 2.7)

    # 1. Squat black floor shoe (3/4 top-down lacquered stand)
    shoe_mask = [[False] * w for _ in range(h)]
    for y in range(21, 30):
        for x in range(15, 33):
            if y == 21 and (x < 16 or x > 31):
                continue
            if y == 22 and (x < 15 or x > 32):
                continue
            # Squat arched foot cutout at bottom center
            if y == 29 and 21 <= x <= 26:
                continue
            shoe_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not shoe_mask[y][x]:
                continue
            if is_boundary_4(shoe_mask, x, y, w, h):
                put_px(img, x, y, kuro[0])
                continue
            if y in (22, 23):
                # 3/4 visible top plane with recessed central slot
                if 20 <= x <= 27 and y == 22:
                    put_px(img, x, y, kuro[0])
                elif x < 21:
                    put_px(img, x, y, kuro[4])
                elif x < 27:
                    put_px(img, x, y, kuro[3])
                else:
                    put_px(img, x, y, kuro[3])
            elif y == 24:
                # Top-front bevel highlight separating top plane from front face
                if x < 22:
                    put_px(img, x, y, kuro[5])
                elif x < 27:
                    put_px(img, x, y, kuro[4])
                else:
                    put_px(img, x, y, kuro[3])
            else:
                # Squat front face
                if x < 21:
                    put_px(img, x, y, kuro[2])
                elif x < 26 and y < 27:
                    put_px(img, x, y, kuro[2])
                else:
                    put_px(img, x, y, kuro[1])

    # 2. Open ceremonial fan parameters (9 broad pleats/ribs & scallops)
    px0, py0 = 24.0, 21.5
    max_deg = 76.5
    max_rad = math.radians(max_deg)
    num_ribs = 9
    rx_fan = 21.4
    ry_fan = 19.3

    def fan_polar(px, py):
        dx = px - px0
        dy = py0 - py
        dist = math.hypot(dx, dy)
        if dist < 0.001:
            return 0.0, 0.0, 0, 0.5, ry_fan
        theta = math.atan2(dx, dy)
        norm_ang = (theta + max_rad) / (2.0 * max_rad)
        sf = norm_ang * num_ribs
        sec = max(0, min(num_ribs - 1, int(math.floor(sf))))
        u = sf - sec
        u = max(0.0, min(1.0, u))
        r_base = 1.0 / math.sqrt(
            (math.sin(theta) / rx_fan) ** 2 + (math.cos(theta) / ry_fan) ** 2
        )
        # Distinct 9-lobed scalloped outer curve
        scallop = 2.0 * (math.sin(math.pi * u) ** 0.82)
        r_outer = r_base - 1.2 + scallop
        return dist, theta, sec, u, r_outer

    # 2a. Broad gold ribs radiating from the single pivot
    gold_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dist, theta, sec, u, r_outer = fan_polar(px, py)
            if abs(theta) <= max_rad and 1.6 <= dist <= 0.63 * r_outer:
                gold_mask[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not gold_mask[y][x]:
                continue
            if is_boundary_4(gold_mask, x, y, w, h):
                put_px(img, x, y, yellow[0])
                continue
            px = x + 0.5
            dist, theta, sec, u, r_outer = fan_polar(px, py)
            frac = dist / r_outer

            # Crisp separation grooves between broad gold ribs
            if dist > 4.2 and (u < 0.11 or u > 0.89):
                shade = 0 if (dist > 7.8 and (u < 0.06 or u > 0.94)) else 1
            else:
                # Accordion 3D facet shading + top-left global lighting
                base = 4 if sec <= 3 else (3 if sec <= 6 else 2)
                if 0.18 <= u <= 0.50:
                    shade = min(5, base + 1)
                    if sec <= 4 and frac > 0.32 and 0.25 <= u <= 0.42:
                        shade = 5
                elif u <= 0.72:
                    shade = base
                else:
                    shade = max(1, base - 1)
            put_px(img, x, y, yellow[shade])

    # 2b. Scalloped vermilion outer edge spreading above the broad gold ribs
    red_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dist, theta, sec, u, r_outer = fan_polar(px, py)
            if abs(theta) <= max_rad and 0.59 * r_outer <= dist <= r_outer:
                red_mask[y][x] = True

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not red_mask[y][x]:
                continue
            if is_boundary_4(red_mask, x, y, w, h):
                put_px(img, x, y, red[0])
                continue
            px = x + 0.5
            dist, theta, sec, u, r_outer = fan_polar(px, py)
            frac = dist / r_outer

            # Pleat valley crease
            if u < 0.09 or u > 0.91:
                shade = 1 if sec >= 4 else 2
            elif frac >= 0.88:
                # 3/4 top-plane pleated bevel along scalloped crest
                if sec <= 4 and u < 0.58:
                    shade = 5
                elif sec <= 6 and u < 0.62:
                    shade = 4
                else:
                    shade = 3
            else:
                # Front pleated vermilion band
                if u < 0.52:
                    if sec <= 2:
                        shade = 5 if (u < 0.34 and frac > 0.74) else 4
                    elif sec <= 5:
                        shade = 4
                    else:
                        shade = 3
                else:
                    if sec <= 2:
                        shade = 3
                    elif sec <= 6:
                        shade = 2
                    else:
                        shade = 1
            put_px(img, x, y, red[shade])

    # 3. Single ivory pivot where the broad gold ribs meet
    pivot_mask = [[False] * w for _ in range(h)]
    for y in range(19, 23):
        py = y + 0.5
        for x in range(21, 27):
            px = x + 0.5
            if ((px - 24.0) / 2.65) ** 2 + ((py - 21.0) / 2.05) ** 2 <= 1.0:
                pivot_mask[y][x] = True

    for y in range(19, 23):
        for x in range(21, 27):
            if not pivot_mask[y][x]:
                continue
            if is_boundary_4(pivot_mask, x, y, w, h):
                put_px(img, x, y, cream[0])
            else:
                if y == 20 and x <= 23:
                    put_px(img, x, y, cream[6])
                elif y == 20 or x == 22:
                    put_px(img, x, y, cream[5])
                elif x <= 24:
                    put_px(img, x, y, cream[4])
                else:
                    put_px(img, x, y, cream[2])

    # 4. Reinforce front cradle lip of black floor shoe right under the ivory pivot
    draw.line([(20, 23), (27, 23)], fill=kuro[0])
    draw.line([(18, 24), (22, 24)], fill=kuro[5])
    draw.line([(23, 24), (26, 24)], fill=kuro[4])
    draw.line([(27, 24), (29, 24)], fill=kuro[3])

    return img


def draw_cushion_prop(
    img,
    cx,
    cy,
    rx,
    ry,
    ramp,
    top_cy_offset,
    top_rx_scale,
    top_ry_scale,
    has_dimple=False,
):
    w, h = img.width, img.height
    mask = [[False] * w for _ in range(h)]

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            dx = abs(px - cx) / rx
            dy = abs(py - cy) / ry
            if dx < 1.05 and dy < 1.05:
                if (dx ** 2.18 + dy ** 2.12) <= 1.0:
                    mask[y][x] = True

    max_s = len(ramp) - 1
    tc_y = cy - top_cy_offset
    trx = rx * top_rx_scale
    try_ = ry * top_ry_scale

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_boundary_4(mask, x, y, w, h):
                put_px(img, x, y, ramp[0])
                continue

            px = x + 0.5
            nx = (px - cx) / rx
            ny = (py - cy) / ry
            d_top = ((px - cx) / trx) ** 2 + ((py - tc_y) / try_) ** 2

            if d_top <= 1.0:
                # 3/4 top plane of plump cushion
                light = -0.55 * nx - 0.65 * ((py - tc_y) / try_)
                if light > 0.34:
                    idx = max_s
                elif light > -0.10:
                    idx = max_s - 1
                elif light > -0.52:
                    idx = max_s - 2
                else:
                    idx = max(1, max_s - 3)
            else:
                # Plump rounded bulging bolster side
                light = -0.52 * nx - 0.58 * ny
                if light > 0.22:
                    idx = max_s - 1
                elif light > -0.12:
                    idx = max_s - 2
                elif light > -0.44:
                    idx = max(1, max_s - 3)
                else:
                    idx = 1

                # Subtle sewn vertical gather pleats on cushion belly
                for gx in (-0.52, -0.14, 0.26, 0.62):
                    if abs(nx - gx) < 0.045 and ny > -0.05:
                        idx = max(1, idx - 1)
                    elif 0.045 <= (nx - gx) < 0.095 and ny > -0.05 and nx < 0.45:
                        idx = min(max_s, idx + 1)

            put_px(img, x, y, ramp[idx])

    if has_dimple:
        # Sunken tufted dimple & radiating fabric creases on saffron top plane
        dcx = int(round(cx))
        dcy = int(round(tc_y))
        # Shaded upper-left inner wall of concave dimple
        put_px(img, dcx - 1, dcy, ramp[1])
        put_px(img, dcx, dcy, ramp[1])
        put_px(img, dcx - 2, dcy, ramp[2])
        put_px(img, dcx + 1, dcy, ramp[2])
        put_px(img, dcx, dcy - 1, ramp[2])
        # Lit bottom-right rim of concave dimple catching top-left light
        put_px(img, dcx, dcy + 1, ramp[max_s])
        put_px(img, dcx + 1, dcy + 1, ramp[max_s])
        put_px(img, dcx - 1, dcy + 1, ramp[max_s - 1])
        # Radiating stitch creases
        for ox, oy in ((-3, -1), (2, -1), (-3, 1), (2, 1)):
            put_px(img, dcx + ox, dcy + oy, ramp[max(2, max_s - 3)])

    return mask


def apply_overlap_shadow(img, lower_mask, upper_mask, shadow_color):
    w, h = img.width, img.height
    for y in range(1, h):
        for x in range(w):
            if not lower_mask[y][x] or upper_mask[y][x]:
                continue
            if is_boundary_4(lower_mask, x, y, w, h):
                continue
            # Cast 1px contact shadow right beneath upper cushion's bottom rim
            if upper_mask[y - 1][x] or (x > 0 and upper_mask[y - 1][x - 1]):
                put_px(img, x, y, shadow_color)


def draw_cushion_stack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    brick = PAL["brick"]    # Russet bottom cushion
    pink = PAL["pink"]      # Plum middle cushion
    orange = PAL["orange"]  # Saffron top cushion

    # Soft opaque contact shadow under the stack
    draw_contact_shadow(img, 16.4, 28.0, 12.2, 2.9)

    # 1. Bottom russet cushion (shifted slightly right)
    russet_mask = draw_cushion_prop(
        img,
        cx=16.8,
        cy=22.5,
        rx=11.8,
        ry=6.4,
        ramp=brick,
        top_cy_offset=1.4,
        top_rx_scale=0.84,
        top_ry_scale=0.68,
        has_dimple=False,
    )

    # 2. Middle plum cushion (sitting askew to the left)
    plum_mask = draw_cushion_prop(
        img,
        cx=14.1,
        cy=17.0,
        rx=11.5,
        ry=6.2,
        ramp=pink,
        top_cy_offset=1.4,
        top_rx_scale=0.84,
        top_ry_scale=0.68,
        has_dimple=False,
    )
    apply_overlap_shadow(img, russet_mask, plum_mask, brick[1])

    # 3. Top saffron cushion (slightly right of plum, with central dimple)
    saffron_mask = draw_cushion_prop(
        img,
        cx=16.2,
        cy=10.5,
        rx=11.3,
        ry=6.6,
        ramp=orange,
        top_cy_offset=1.4,
        top_rx_scale=0.84,
        top_ry_scale=0.70,
        has_dimple=True,
    )
    apply_overlap_shadow(img, plum_mask, saffron_mask, pink[1])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-lot-cylinder", (32, 32), draw_lot_cylinder()),
        ("fa-temple-folded-fan", (48, 32), draw_folded_fan()),
        ("fa-temple-cushion-stack", (32, 32), draw_cushion_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()