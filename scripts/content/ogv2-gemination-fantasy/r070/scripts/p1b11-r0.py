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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_ellipse_filled(px, w, h, cx, cy, rx, ry, col):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                px[x, y] = col


def catmull_rom_chain(pts, samples_per_seg=28):
    out = []
    n = len(pts)
    arc = 0.0
    prev = None
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        steps = samples_per_seg
        for s in range(steps + (1 if i == n - 2 else 0)):
            t = s / float(steps)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            if prev is not None:
                arc += math.hypot(x - prev[0], y - prev[1])
            prev = (x, y)
            out.append((x, y, arc, i + t))
    return out


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
            )


# ---------------------------------------------------------------------------
# Sprite 1: fa-wizards-knot-lamp (32x32)
# ---------------------------------------------------------------------------
def make_wizards_knot_lamp():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    brass = PAL["yellow"]
    fire_o = PAL["orange"]
    cream = PAL["cream"]
    shd = PAL["asphalt"]

    # Violet material ramp from locked palette
    v_out = PAL["ink"][0]       # #1a1226
    v_shd = PAL["ink"][1]       # #2b203f
    v_dark = PAL["ink"][2]      # #3d2f52
    v_plum = PAL["rooftile"][1] # #562945
    v_mid = PAL["navy"][4]      # #5a68a8
    v_lav = PAL["white"][0]     # #6e6a84
    v_lit = PAL["navy"][5]      # #8690c4
    v_hi = PAL["white"][2]      # #b4b0be

    # 1. Ground contact shadow (opaque dark ramp pixels)
    draw_ellipse_filled(px, w, h, 15.5, 28.6, 10.6, 2.0, shd[1])
    draw_ellipse_filled(px, w, h, 15.5, 28.6, 8.2, 1.3, shd[0])

    # 2. Two stubby brass feet beneath the bowl
    # Left foot (x=7..12, y=26..29)
    draw.rectangle([7, 26, 12, 28], fill=brass[0])
    draw.rectangle([8, 29, 11, 29], fill=brass[0])
    put(px, w, h, 8, 27, brass[4])
    put(px, w, h, 9, 27, brass[4])
    put(px, w, h, 10, 27, brass[3])
    put(px, w, h, 11, 27, brass[2])
    put(px, w, h, 8, 28, brass[3])
    put(px, w, h, 9, 28, brass[3])
    put(px, w, h, 10, 28, brass[2])
    put(px, w, h, 11, 28, brass[1])

    # Right foot (x=19..24, y=26..29)
    draw.rectangle([19, 26, 24, 28], fill=brass[0])
    draw.rectangle([20, 29, 23, 29], fill=brass[0])
    put(px, w, h, 20, 27, brass[3])
    put(px, w, h, 21, 27, brass[3])
    put(px, w, h, 22, 27, brass[2])
    put(px, w, h, 23, 27, brass[1])
    put(px, w, h, 20, 28, brass[2])
    put(px, w, h, 21, 28, brass[2])
    put(px, w, h, 22, 28, brass[1])
    put(px, w, h, 23, 28, brass[1])

    # 3. Shallow brass oil bowl (3/4 top-down: visible oil top plane + curved front basin)
    cx, cy_rim = 15.5, 20.3
    rx_rim, ry_rim = 12.3, 3.4
    bowl_mask = set()
    for y in range(16, 28):
        for x in range(2, 30):
            dx = (x - cx) / rx_rim
            ny_rim = (y - cy_rim) / ry_rim
            in_rim = (dx * dx + ny_rim * ny_rim) <= 1.0
            in_belly = False
            if abs(dx) <= 0.985:
                y_top = cy_rim
                y_bot = 20.7 + 6.4 * math.sqrt(max(0.0, 1.0 - (dx / 0.985) ** 2))
                if y_top <= y <= y_bot:
                    in_belly = True
            if in_rim or in_belly:
                bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bowl_mask:
                is_edge = True
                break
        if is_edge:
            px[x, y] = brass[0]
            continue

        dx = (x - cx) / rx_rim
        y_rim_front = cy_rim + ry_rim * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
        y_bot = 20.7 + 6.4 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 0.985) ** 2)))

        if y <= y_rim_front + 0.35:
            # Top rim bevel
            if dx < -0.35:
                px[x, y] = brass[5]
            elif dx < 0.15:
                px[x, y] = brass[4]
            elif dx < 0.55:
                px[x, y] = brass[3]
            else:
                px[x, y] = brass[2]
        else:
            # Front shallow belly of brass bowl
            v_pos = (y - y_rim_front) / max(1.0, (y_bot - y_rim_front))
            if v_pos > 0.78:
                px[x, y] = brass[1] if dx > -0.2 else brass[2]
            elif dx < -0.45:
                px[x, y] = brass[5] if v_pos < 0.42 else brass[4]
            elif dx < -0.05:
                px[x, y] = brass[4] if v_pos < 0.5 else brass[3]
            elif dx < 0.38:
                px[x, y] = brass[3] if v_pos < 0.5 else brass[2]
            else:
                px[x, y] = brass[2] if v_pos < 0.4 else brass[1]

    # Decorative riveted detail along the brass belly
    for bx, col in ((8, brass[5]), (12, brass[4]), (16, brass[4]), (20, brass[3]), (23, brass[2])):
        put(px, w, h, bx, 24 if bx in (8, 23) else 25, col)

    # Interior oil pool (3/4 top plane inside rim)
    rx_oil, ry_oil = 9.5, 2.05
    cy_oil = 20.55
    oil_mask = set()
    for y in range(18, 24):
        for x in range(5, 27):
            nx = (x - cx) / rx_oil
            ny = (y - cy_oil) / ry_oil
            if nx * nx + ny * ny <= 1.0:
                oil_mask.add((x, y))

    for (x, y) in oil_mask:
        dx = (x - cx) / rx_oil
        if (x, y - 1) not in oil_mask:
            # Inner rear brass lip shadow
            px[x, y] = brass[0] if y <= 19 else fire_o[0]
        elif (x, y + 1) not in oil_mask:
            px[x, y] = fire_o[1] if dx > 0 else brass[1]
        else:
            # Shimmering amber-gold lamp oil
            if 0.35 <= dx <= 0.78:
                px[x, y] = brass[3] if y == 20 else fire_o[3]
            elif -0.65 <= dx <= -0.25 and y == 20:
                px[x, y] = brass[3]
            else:
                px[x, y] = fire_o[2] if dx < 0.2 else brass[2]

    # Highlight glints on front rim lip & oil surface
    for rx_hi in range(8, 14):
        put(px, w, h, rx_hi, 23, brass[5])
    put(px, w, h, 20, 20, brass[4])
    put(px, w, h, 21, 20, brass[4])

    # 4. Thick violet wick rising in one loose loop with clear center opening
    ctrl_pts = [
        (15.2, 21.0),  # P0: submerged in oil center
        (16.6, 18.0),  # P1: rises slightly right
        (17.2, 13.2),  # P2: right side of loop
        (15.2, 8.2),   # P3: upper-right arc
        (10.5, 6.6),   # P4: top peak of loop
        (6.2, 8.8),    # P5: upper-left arc
        (5.4, 13.2),   # P6: left side of loop
        (8.8, 16.6),   # P7: bottom-left curve
        (14.2, 16.9),  # P8: bottom sweep
        (19.2, 15.8),  # P9: crosses IN FRONT of rising stem
        (22.6, 13.4),  # P10: sweeps out right-up
        (23.8, 10.3),  # P11: upturned free end holding flame
    ]
    samples = catmull_rom_chain(ctrl_pts, samples_per_seg=32)

    def render_wick_segment(seg_min, seg_max, existing_interior):
        sub = [s for s in samples if seg_min <= s[3] <= seg_max]
        r_in = 1.48
        r_out = 2.42
        seg_interior = set()
        seg_outline = set()

        for y in range(3, 23):
            for x in range(2, 28):
                best_d = 999.0
                best_s = None
                for sx, sy, arc, seg_t in sub:
                    d = math.hypot(x - sx, y - sy)
                    if d < best_d:
                        best_d = d
                        best_s = (sx, sy, arc, seg_t)
                if best_d <= r_out:
                    sx, sy, arc, seg_t = best_s
                    # Submerge base smoothly into oil without dark bottom cap
                    if seg_t < 0.35 and y >= 21:
                        if best_d <= r_in + 0.3:
                            px[x, y] = v_dark if x < 16 else v_shd
                        continue

                    if best_d <= r_in:
                        seg_interior.add((x, y))
                        nx = (x - sx) / max(0.01, r_in)
                        ny = (y - sy) / max(0.01, r_in)
                        # Top-left lighting + braided cord twist texture
                        light = -0.62 * nx - 0.72 * ny
                        twist = 0.28 * math.sin(arc * 1.45 + (nx - ny) * 1.3)
                        val = light + twist
                        # Warm glow right below the gold flame at the free tip
                        if seg_t > 10.3:
                            px[x, y] = PAL["pink"][2] if val > 0.0 else v_plum
                        elif val > 0.58:
                            px[x, y] = v_hi
                        elif val > 0.24:
                            px[x, y] = v_lit
                        elif val > -0.06:
                            px[x, y] = v_mid
                        elif val > -0.34:
                            px[x, y] = v_lav if int(arc) % 2 == 0 else v_plum
                        elif val > -0.62:
                            px[x, y] = v_dark
                        else:
                            px[x, y] = v_shd
                    else:
                        seg_outline.add((x, y))
                elif best_d <= r_out + 0.95 and (x, y) in existing_interior and seg_min > 1.0:
                    # Cast 1px crossing shadow from front strand onto back strand
                    if x >= 13 and y >= 13:
                        px[x, y] = v_shd

        for (x, y) in seg_outline:
            if (x, y) not in seg_interior:
                px[x, y] = v_out
        return seg_interior

    # Pass 1: Back rising stem & upper arc
    back_int = render_wick_segment(0.0, 6.8, set())
    # Pass 2: Front descending left loop, crossing over stem to free right tip
    render_wick_segment(4.0, 11.0, back_int)

    # Oil ripple meniscus around emerging wick base
    put(px, w, h, 13, 21, fire_o[1])
    put(px, w, h, 14, 21, brass[3])
    put(px, w, h, 17, 21, fire_o[0])

    # 5. Gold flame at the free end (x=21..27, y=1..10)
    flame_rows = {
        1: [(24, fire_o[3])],
        2: [(24, brass[4]), (25, fire_o[3])],
        3: [(23, fire_o[3]), (24, brass[5]), (25, fire_o[3])],
        4: [(22, fire_o[3]), (23, brass[4]), (24, brass[5]), (25, brass[4]), (26, fire_o[2])],
        5: [(21, fire_o[2]), (22, brass[4]), (23, brass[5]), (24, cream[6]), (25, brass[4]), (26, fire_o[2])],
        6: [(21, fire_o[2]), (22, brass[4]), (23, brass[5]), (24, cream[6]), (25, brass[5]), (26, brass[3]), (27, fire_o[1])],
        7: [(21, fire_o[2]), (22, brass[3]), (23, brass[5]), (24, cream[6]), (25, brass[5]), (26, brass[3]), (27, fire_o[1])],
        8: [(21, fire_o[1]), (22, brass[3]), (23, brass[4]), (24, brass[5]), (25, brass[4]), (26, fire_o[3]), (27, fire_o[1])],
        9: [(22, fire_o[1]), (23, fire_o[3]), (24, brass[4]), (25, brass[3]), (26, fire_o[1])],
        10: [(23, fire_o[1]), (24, fire_o[3]), (25, fire_o[1])],
    }
    for fy, cols in flame_rows.items():
        for fx, fcol in cols:
            put(px, w, h, fx, fy, fcol)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-spellscroll-armchair (32x48)
# ---------------------------------------------------------------------------
def make_spellscroll_armchair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    crm = PAL["cream"]
    ind = PAL["navy"]
    shd = PAL["asphalt"]

    # 1. Soft floor contact shadow
    draw_ellipse_filled(px, w, h, 15.5, 44.7, 12.0, 2.0, shd[1])
    draw_ellipse_filled(px, w, h, 15.5, 44.6, 9.4, 1.2, shd[0])

    # 2. Two sturdy carved indigo feet (x=5..11 and x=20..26, y=40..45)
    for fx0, is_left in ((5, True), (20, False)):
        draw.rectangle([fx0, 40, fx0 + 6, 44], fill=ind[0])
        draw.rectangle([fx0 + 1, 45, fx0 + 5, 45], fill=ind[0])
        for fy in range(41, 45):
            for dx in range(1, 6):
                x = fx0 + dx
                if fy == 41:
                    # Cast shadow directly beneath curled parchment front roll
                    px[x, fy] = ind[1]
                else:
                    if is_left:
                        if dx == 1:
                            px[x, fy] = ind[5] if fy < 44 else ind[4]
                        elif dx == 2:
                            px[x, fy] = ind[4]
                        elif dx in (3, 4):
                            px[x, fy] = ind[3]
                        else:
                            px[x, fy] = ind[2]
                    else:
                        if dx == 1:
                            px[x, fy] = ind[4] if fy < 44 else ind[3]
                        elif dx in (2, 3):
                            px[x, fy] = ind[3]
                        elif dx == 4:
                            px[x, fy] = ind[2]
                        else:
                            px[x, fy] = ind[1]

    # 3. Broad sheet of stiff cream parchment: backrest + flared scooped seat + cupped side rims
    for y in range(12, 36):
        if y <= 19:
            xl, xr = 4, 27
        elif y == 20:
            xl, xr = 3, 28
        elif y <= 32:
            xl, xr = 2, 29
        elif y <= 34:
            xl, xr = 3, 28
        else:
            xl, xr = 4, 27

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px[x, y] = crm[0]
                continue

            # Upturned sculpted side-edges of the stiff parchment cradling the scooped seat
            if 20 <= y <= 34 and x <= xl + 3:
                d_edge = x - xl
                if d_edge == 1:
                    px[x, y] = crm[6] if y <= 30 else crm[5]
                elif d_edge == 2:
                    px[x, y] = crm[5]
                else:
                    px[x, y] = crm[0] if 22 <= y <= 32 else crm[2]
                continue

            if 20 <= y <= 34 and x >= xr - 3:
                d_edge = xr - x
                if d_edge == 1:
                    px[x, y] = crm[1]
                elif d_edge == 2:
                    px[x, y] = crm[3] if y <= 30 else crm[2]
                else:
                    px[x, y] = crm[5] if 22 <= y <= 31 else crm[4]
                continue

            # Main continuous backrest unrolling into deep 3/4 scooped seat plane
            t_horiz = (x - 5.0) / 21.0
            if y == 13:
                px[x, y] = crm[1]  # Overhang shadow under thick upper cylinder
            elif y == 14:
                px[x, y] = crm[2] if t_horiz > 0.45 else crm[3]
            elif y <= 19:
                # Stiff vertical/angled backrest lit from top-left
                if t_horiz < 0.38:
                    px[x, y] = crm[5]
                elif t_horiz < 0.78:
                    px[x, y] = crm[4]
                else:
                    px[x, y] = crm[3]
            elif y <= 23:
                # Deep concave lumbar bend into seat scoop
                if t_horiz < 0.25:
                    px[x, y] = crm[3]
                elif t_horiz < 0.72:
                    px[x, y] = crm[3] if y == 20 else crm[2]
                else:
                    px[x, y] = crm[2] if y == 20 else crm[1]
            elif y <= 26:
                # Rear floor of 3/4 scooped seat plane
                if x <= 7:
                    px[x, y] = crm[2]
                elif t_horiz < 0.62:
                    px[x, y] = crm[4]
                else:
                    px[x, y] = crm[3]
            elif y <= 32:
                # Broad visible top plane of scooped seat catching top-left light
                if x <= 6:
                    px[x, y] = crm[3]
                elif 8 <= x <= 16 and 28 <= y <= 31:
                    px[x, y] = crm[6]
                elif t_horiz < 0.68:
                    px[x, y] = crm[5]
                else:
                    px[x, y] = crm[4]
            else:
                # Front valley dipping behind forward-curled front edge
                px[x, y] = crm[2] if y == 34 else crm[3]

    # Subtle spellscroll details: marginal rulings, rune script lines & arcane indigo glyph
    for ry in range(15, 33):
        if ry not in (21, 22, 23):
            put(px, w, h, 7, ry, crm[3] if ry >= 27 else crm[2])
            put(px, w, h, 24, ry, crm[2] if ry >= 27 else crm[1])

    script_rows = [
        (16, [13, 14, 16, 17, 18, 20, 21]),
        (18, [13, 15, 16, 18, 19, 21]),
        (20, [10, 11, 13, 14, 15, 17, 19, 20]),
        (27, [9, 10, 12, 13, 15, 16, 18, 19, 21]),
        (29, [10, 12, 14, 15, 17, 18, 20]),
        (31, [9, 11, 12, 14, 16, 17, 19]),
    ]
    for sy, xs in script_rows:
        for sx in xs:
            cur = px[sx, sy]
            put(px, w, h, sx, sy, crm[3] if cur in (crm[5], crm[6]) else crm[2])

    # Small arcane indigo star seal on upper-left backrest
    put(px, w, h, 10, 16, ind[4])
    put(px, w, h, 9, 17, ind[4])
    put(px, w, h, 10, 17, ind[5])
    put(px, w, h, 11, 17, ind[3])
    put(px, w, h, 10, 18, ind[3])

    # 4. Thick upper cylinder (y=2..12, x=3..28) with 3/4 top plane & spiral end coils
    for y in range(2, 13):
        xl, xr = (5, 26) if y in (2, 12) else ((4, 27) if y in (3, 11) else (3, 28))
        for x in range(xl, xr + 1):
            if y in (2, 12) or x in (xl, xr):
                px[x, y] = crm[0]
                continue
            if (y == 3 and x in (4, 27)) or (y == 11 and x in (4, 27)):
                px[x, y] = crm[0]
                continue

            t_horiz = (x - 4.0) / 23.0
            if y == 3:
                px[x, y] = crm[5] if t_horiz < 0.65 else crm[4]
            elif y in (4, 5):
                # Bright top plane of upper parchment cylinder
                px[x, y] = crm[6] if t_horiz < 0.62 else crm[5]
            elif y in (6, 7):
                px[x, y] = crm[5] if t_horiz < 0.58 else crm[4]
            elif y in (8, 9):
                px[x, y] = crm[4] if t_horiz < 0.52 else crm[3]
            elif y == 10:
                px[x, y] = crm[3] if t_horiz < 0.48 else crm[2]
            else:
                px[x, y] = crm[2] if t_horiz < 0.4 else crm[1]

    # Left & right spiral rolled parchment end-coil details on upper cylinder
    for sy in range(5, 10):
        put(px, w, h, 4, sy, crm[5] if sy < 8 else crm[3])
        put(px, w, h, 6, sy, crm[0] if sy in (5, 9) else crm[4])
        put(px, w, h, 25, sy, crm[0] if sy in (5, 9) else crm[2])
        put(px, w, h, 27, sy, crm[2] if sy < 8 else crm[1])
    put(px, w, h, 5, 5, crm[1])
    put(px, w, h, 5, 6, crm[5])
    put(px, w, h, 5, 7, crm[1])
    put(px, w, h, 5, 8, crm[4])
    put(px, w, h, 5, 9, crm[1])
    put(px, w, h, 26, 5, crm[1])
    put(px, w, h, 26, 6, crm[3])
    put(px, w, h, 26, 7, crm[0])
    put(px, w, h, 26, 8, crm[2])
    put(px, w, h, 26, 9, crm[1])

    # Subtle outer scroll layer seam across front of upper cylinder
    for sx in range(7, 25):
        if sx % 5 != 0:
            put(px, w, h, sx, 10, crm[1] if sx > 16 else crm[2])

    # 5. Lower edge curled forward into a crisp horizontal front scroll roll (y=34..41, x=4..27)
    for y in range(34, 42):
        xl, xr = (5, 26) if y in (34, 41) else (4, 27)
        for x in range(xl, xr + 1):
            if y == 41 or x in (xl, xr):
                px[x, y] = crm[0]
                continue
            if y == 34:
                # Leading parchment edge curled up and tucked back toward seat
                px[x, y] = crm[0] if (x in (5, 26) or 7 <= x <= 24) else crm[2]
                continue

            t_horiz = (x - 5.0) / 21.0
            if y == 35:
                px[x, y] = crm[6] if t_horiz < 0.62 else crm[5]
            elif y == 36:
                px[x, y] = crm[6] if t_horiz < 0.42 else (crm[5] if t_horiz < 0.78 else crm[4])
            elif y == 37:
                px[x, y] = crm[5] if t_horiz < 0.48 else crm[4]
            elif y == 38:
                px[x, y] = crm[4] if t_horiz < 0.50 else crm[3]
            elif y == 39:
                px[x, y] = crm[3] if t_horiz < 0.45 else crm[2]
            else:
                px[x, y] = crm[2] if t_horiz < 0.35 else crm[1]

    # Curled spiral end-coils on left and right corners of the forward-curled lower edge
    put(px, w, h, 5, 36, crm[4])
    put(px, w, h, 5, 37, crm[1])
    put(px, w, h, 5, 38, crm[4])
    put(px, w, h, 5, 39, crm[1])
    put(px, w, h, 6, 36, crm[1])
    put(px, w, h, 6, 37, crm[5])
    put(px, w, h, 6, 38, crm[1])

    put(px, w, h, 26, 36, crm[2])
    put(px, w, h, 26, 37, crm[0])
    put(px, w, h, 26, 38, crm[2])
    put(px, w, h, 26, 39, crm[1])
    put(px, w, h, 25, 36, crm[1])
    put(px, w, h, 25, 37, crm[3])
    put(px, w, h, 25, 38, crm[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-star-cookie-press-stool (32x16)
# ---------------------------------------------------------------------------
def make_star_cookie_press_stool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    bis = PAL["cedar"]
    dwood = PAL["darkwood"]
    shd = PAL["asphalt"]

    v_out = PAL["ink"][0]       # #1a1226
    v_shd = PAL["ink"][1]       # #2b203f
    v_dark = PAL["ink"][2]      # #3d2f52
    v_plum = PAL["rooftile"][1] # #562945
    v_mid = PAL["navy"][4]      # #5a68a8
    v_lav = PAL["white"][0]     # #6e6a84
    v_lit = PAL["navy"][5]      # #8690c4
    v_hi = PAL["white"][2]      # #b4b0be

    def star_poly(y_offset):
        # 10-vertex symmetric 5-pointed star in 3/4 top-down perspective
        return [
            (15.5, 6.35 + y_offset),   # Front projecting star point
            (19.9, 4.55 + y_offset),   # Front-right valley
            (30.4, 3.85 + y_offset),   # Right star point
            (22.2, 2.25 + y_offset),   # Back-right valley
            (24.4, -0.25 + y_offset),  # Back-right star point
            (15.5, 1.45 + y_offset),   # Back-center valley
            (6.6, -0.25 + y_offset),   # Back-left star point
            (8.8, 2.25 + y_offset),    # Back-left valley
            (0.6, 3.85 + y_offset),    # Left star point
            (11.1, 4.55 + y_offset),   # Front-left valley
        ]

    def build_slab_masks(y_offset, thickness):
        poly = star_poly(y_offset)
        top_set = set()
        for y in range(0, h):
            for x in range(0, w):
                if point_in_poly(x + 0.0, y + 0.0, poly):
                    top_set.add((x, y))
        side_set = set()
        for (x, y) in top_set:
            for dy in range(1, thickness + 1):
                if 0 <= y + dy < h and (x, y + dy) not in top_set:
                    side_set.add((x, y + dy))
        return top_set, side_set

    def draw_biscuit_slab(top_set, side_set, is_top_slab):
        full = top_set | side_set
        for (x, y) in full:
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in full:
                    is_outer = True
                    break
            if is_outer:
                px[x, y] = bis[0]
                continue

            t_x = (x - 15.5) / 15.0
            if (x, y) in top_set:
                # Separate top surface from extruded front biscuit thickness with baked rim tone
                if (x, y + 1) in side_set:
                    px[x, y] = bis[6] if t_x < -0.08 else (bis[5] if t_x < 0.35 else bis[4])
                elif (x, y - 1) not in top_set or (x - 1, y) not in top_set:
                    px[x, y] = bis[6] if is_top_slab else bis[5]
                else:
                    if not is_top_slab:
                        px[x, y] = bis[4] if t_x < 0.0 else bis[3]
                    elif t_x < -0.25:
                        px[x, y] = bis[6]
                    elif t_x < 0.35:
                        px[x, y] = bis[5]
                    else:
                        px[x, y] = bis[4]
            else:
                # Thick biscuit crust front wall
                if t_x < -0.15:
                    px[x, y] = bis[4] if is_top_slab else bis[3]
                elif t_x < 0.22:
                    px[x, y] = bis[3] if is_top_slab else bis[2]
                else:
                    px[x, y] = bis[2] if is_top_slab else bis[1]

    # 1. Soft floor contact shadow flanking the base
    for sx in range(5, 27):
        put(px, w, h, sx, 14, shd[1])
    for sx in range(7, 25):
        put(px, w, h, sx, 14, shd[0])
        if 8 <= sx <= 23:
            put(px, w, h, sx, 15, shd[1])

    # 2. Low dark wooden foot centered under the stool (x=9..22, y=12..15)
    for y in range(12, 16):
        xl, xr = (10, 21) if y in (12, 15) else (9, 22)
        for x in range(xl, xr + 1):
            if y == 15 or x in (xl, xr):
                px[x, y] = dwood[0]
            elif 13 <= x <= 18 and y <= 14:
                # Overhang shadow directly beneath projecting front star point
                px[x, y] = dwood[1] if y == 13 else dwood[2]
            elif x <= 12:
                px[x, y] = dwood[5] if (x <= 11 and y == 13) else dwood[4]
            else:
                px[x, y] = dwood[3] if x <= 19 else dwood[2]

    # 3. Bottom thick five-pointed biscuit slab (projects over the dark wooden foot)
    bot_top, bot_side = build_slab_masks(5.0, 2)
    draw_biscuit_slab(bot_top, bot_side, is_top_slab=False)

    # Ensure crisp bottom front star apex at (15..16, 13) projecting over the y=14..15 wooden foot
    put(px, w, h, 14, 12, bis[3])
    put(px, w, h, 15, 12, bis[4])
    put(px, w, h, 16, 12, bis[2])
    put(px, w, h, 17, 12, bis[1])
    put(px, w, h, 15, 13, bis[0])
    put(px, w, h, 16, 13, bis[0])

    # 4. Plump violet cushion sandwiched between the two biscuit slabs
    cush_mask = set()
    for y in range(5, 11):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 7.6) / 2.45
            in_main = (nx * nx + ny * ny) <= 1.0
            in_front_lobe = abs(x - 15.5) <= (20.5 - y * 1.65) and 7 <= y <= 10
            if in_main or in_front_lobe:
                cush_mask.add((x, y))

    for (x, y) in cush_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cush_mask:
                is_edge = True
                break
        if is_edge:
            px[x, y] = v_out
            continue

        t_x = (x - 15.5) / 11.5
        if y <= 7:
            if t_x < -0.2:
                px[x, y] = v_hi
            elif t_x < 0.3:
                px[x, y] = v_lit
            else:
                px[x, y] = v_mid
        elif y == 8:
            # Subtle cushion tuft dimples at x=10 and x=21
            if x in (10, 21):
                px[x, y] = v_dark if x == 10 else v_shd
            elif t_x < -0.25:
                px[x, y] = v_lit
            elif t_x < 0.25:
                px[x, y] = v_mid
            elif t_x < 0.62:
                px[x, y] = v_lav
            else:
                px[x, y] = v_plum
        else:
            px[x, y] = v_dark if t_x < 0.1 else v_shd

    # 5. Top thick five-pointed biscuit slab
    top_top, top_side = build_slab_masks(0.0, 2)
    draw_biscuit_slab(top_top, top_side, is_top_slab=True)

    # Biscuit docker pinholes on top star surface for unmistakable cookie read at 1x
    docker_pts = [
        (10, 2, bis[3]),
        (15, 3, bis[3]),
        (21, 2, bis[2]),
        (7, 4, bis[3]),
        (13, 4, bis[3]),
        (18, 4, bis[2]),
        (24, 4, bis[2]),
        (15, 5, bis[3]),
    ]
    for dx, dy, dcol in docker_pts:
        if (dx, dy) in top_top:
            px[dx, dy] = dcol

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-knot-lamp", (32, 32), make_wizards_knot_lamp()),
        ("fa-spellscroll-armchair", (32, 48), make_spellscroll_armchair()),
        ("fa-star-cookie-press-stool", (32, 16), make_star_cookie_press_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()