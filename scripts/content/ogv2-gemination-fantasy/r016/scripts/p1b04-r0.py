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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def seg_signed_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx, cy = ax + t * vx, ay + t * vy
    dist = math.hypot(px - cx, py - cy)
    # Normal pointing toward top-left (-0.707, -0.707)
    length = math.sqrt(l2)
    nx, ny = -vy / length, vx / length
    if nx + ny > 0:
        nx, ny = -nx, -ny
    side = (px - cx) * nx + (py - cy) * ny
    return dist, side


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Pixel {idx} RGB {(r, g, b)} not in locked palette")


def draw_wheel_jig():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    wood = PAL["wood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    cx, cy = 23.5, 13.0
    rx_out, ry_out = 19.5, 9.2
    rx_in, ry_in = 14.3, 6.2
    rx_tire, ry_tire = 20.6, 9.8
    thick = 4

    # 1. Ground contact shadows under the three low iron feet and near tire belly
    fill_rect(img, 5, 29, 13, 30, pave[0])
    fill_rect(img, 6, 30, 11, 30, ink[0])
    fill_rect(img, 6, 29, 12, 29, ink[0])

    fill_rect(img, 34, 29, 42, 30, pave[0])
    fill_rect(img, 36, 30, 41, 30, ink[0])
    fill_rect(img, 35, 29, 41, 29, ink[0])

    # Rear foot ground shadow
    for sx in (19, 20, 27, 28):
        set_px(img, sx, 4, pave[0])
        set_px(img, sx, 5, pave[0])

    # Low overhang shadow under front-center rim
    for x in range(14, 34):
        dx_n = (x - cx) / rx_tire
        if abs(dx_n) < 1.0:
            y_rim_b = int(round(cy + thick + ry_tire * math.sqrt(1.0 - dx_n * dx_n)))
            set_px(img, x, y_rim_b + 1, ink[0])
            if 18 <= x <= 29:
                set_px(img, x, y_rim_b + 2, pave[0])

    # 2. Rear low iron foot (peeking behind upper oak rim) + 3-arm iron spider bars under spokes
    # Rear splayed foot pad & outer stop lug (y = 1..5, x = 19..28)
    fill_rect(img, 22, 1, 25, 1, kuro[0])
    fill_rect(img, 20, 2, 27, 2, kuro[0])
    fill_rect(img, 22, 2, 23, 2, kuro[5])
    fill_rect(img, 24, 2, 25, 2, kuro[4])
    fill_rect(img, 19, 3, 28, 4, kuro[0])
    fill_rect(img, 20, 3, 21, 3, kuro[4])
    fill_rect(img, 22, 3, 23, 3, kuro[3])
    fill_rect(img, 24, 3, 25, 3, kuro[2])
    fill_rect(img, 26, 3, 27, 3, kuro[3])
    fill_rect(img, 20, 4, 23, 4, kuro[2])
    fill_rect(img, 24, 4, 27, 4, kuro[1])

    # Three radial iron jig support arms underneath the wheel plane (visible in spoke gaps)
    jig_arms = [
        (23.5, 15.0, 23.5, 5.0),   # to rear foot
        (22.5, 15.5, 9.0, 25.5),   # to front-left foot
        (24.5, 15.5, 38.0, 25.5),  # to front-right foot
    ]
    for y in range(6, 26):
        for x in range(7, 41):
            best_d = 99.0
            best_side = 0.0
            for ax, ay, bx, by in jig_arms:
                d, s = seg_signed_dist(x, y, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
                    best_side = s
            if best_d <= 1.75:
                if best_d > 1.0:
                    set_px(img, x, y, kuro[0])
                else:
                    set_px(img, x, y, kuro[3] if best_side >= -0.05 else kuro[1])

    # 3. Eight oak spokes (at 22.5 + k*45 deg so all 3 iron jig arms sit cleanly in spoke gaps)
    spoke_segs = []
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        ax = cx + ca * 3.8
        ay = cy + 0.8 + sa * 1.9
        bx = cx + ca * (rx_in + 0.8)
        by = cy + 0.8 + sa * (ry_in + 0.5)
        spoke_segs.append((ax, ay, bx, by))

    spoke_buf = {}
    for y in range(6, 23):
        for x in range(8, 40):
            # Keep inside outer rim bounds
            if ((x - cx) / (rx_in + 1.2)) ** 2 + ((y - (cy + 0.8)) / (ry_in + 1.0)) ** 2 > 1.05:
                continue
            best_d = 99.0
            best_side = 0.0
            for ax, ay, bx, by in spoke_segs:
                d, s = seg_signed_dist(x, y, ax, ay, bx, by)
                if d < best_d:
                    best_d = d
                    best_side = s
            if best_d <= 1.82:
                if best_d > 1.02:
                    spoke_buf[(x, y)] = wood[0]
                else:
                    if best_side >= 0.0:
                        spoke_buf[(x, y)] = wood[5] if x < cx + 2 else wood[4]
                    else:
                        spoke_buf[(x, y)] = wood[3] if x < cx else wood[2]

    for (x, y), col in spoke_buf.items():
        set_px(img, x, y, col)

    # 4. Oak felloe (wheel rim) + bright steel tire fitted halfway around the near rim
    # Extrude vertical slices z = thick down to z = 1 first (vertical walls), then z = 0 (top plane)
    rim_mask = set()
    rim_col = {}
    rim_is_steel = {}

    # Vertical rim body (z = 4 down to 1)
    for z in range(thick, 0, -1):
        cy_z = cy + z
        for y in range(3, 29):
            for x in range(2, 46):
                # Near half check in slice coordinates
                y_rel = y - z
                near_half = y_rel >= cy - 0.2
                rx_o = rx_tire if near_half else rx_out
                ry_o = ry_tire if near_half else ry_out

                d_out = ((x - cx) / rx_o) ** 2 + ((y - cy_z) / ry_o) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_z) / ry_in) ** 2

                if d_out <= 1.0 and d_in >= 1.0:
                    rim_mask.add((x, y))
                    # Determine whether this visible wall pixel is outer front wall or inner back wall
                    if y < cy + 2:
                        # Inner vertical wall of the upper/far oak rim hole
                        rim_is_steel[(x, y)] = False
                        if x < cx - 5:
                            c = wood[2]
                        elif x < cx + 4:
                            c = wood[3] if z <= 2 else wood[2]
                        else:
                            c = wood[4] if z == 1 else wood[3]
                        rim_col[(x, y)] = c
                    else:
                        # Outer front vertical face (clad in bright steel tire on near half)
                        if near_half:
                            rim_is_steel[(x, y)] = True
                            if x < 14:
                                c = steel[6] if z == 2 else (steel[5] if z == 1 else steel[4])
                            elif x < 25:
                                c = steel[5] if z <= 2 else steel[4]
                            elif x < 34:
                                c = steel[4] if z <= 2 else steel[3]
                            else:
                                c = steel[3] if z == 1 else (steel[2] if z <= 3 else steel[1])
                            rim_col[(x, y)] = c
                        else:
                            rim_is_steel[(x, y)] = False
                            rim_col[(x, y)] = wood[3] if x < cx else wood[2]

    # Top plane of the wheel rim (z = 0)
    top_mask = set()
    for y in range(3, 25):
        near_half = y >= cy - 0.2
        rx_o = rx_tire if near_half else rx_out
        ry_o = ry_tire if near_half else ry_out
        for x in range(2, 46):
            d_out = ((x - cx) / rx_o) ** 2 + ((y - cy) / ry_o) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                rim_mask.add((x, y))
                top_mask.add((x, y))
                # On the near half, the bright steel tire overlaps the outer edge of the top face,
                # while the inner ring of the top face still shows the oak felloe.
                d_oak_edge = ((x - cx) / 18.1) ** 2 + ((y - cy) / 8.3) ** 2
                if near_half and d_oak_edge >= 1.0:
                    rim_is_steel[(x, y)] = True
                    if x < 19:
                        rim_col[(x, y)] = steel[6]
                    elif x < 32:
                        rim_col[(x, y)] = steel[5]
                    else:
                        rim_col[(x, y)] = steel[4]
                else:
                    rim_is_steel[(x, y)] = False
                    # Top-left lit oak felloe top surface
                    light_val = -((x - cx) / rx_out) * 0.65 - ((y - cy) / ry_out) * 0.55
                    if light_val > 0.35:
                        c = wood[6]
                    elif light_val > -0.05:
                        c = wood[5]
                    elif light_val > -0.45:
                        c = wood[4]
                    else:
                        c = wood[3]
                    # Subtle wood grain / felloe segment joints on bare oak rim
                    if (x in (14, 33) and y < 10) or (y == 13 and not near_half):
                        c = wood[2]
                    if rng.random() < 0.08 and c == wood[5]:
                        c = wood[4]
                    rim_col[(x, y)] = c

    # Apply material-matched 1px outlines to the rim + tire assembly
    for (x, y) in rim_mask:
        is_st = rim_is_steel[(x, y)]
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in rim_mask:
                is_border = True
                break
        if is_border:
            set_px(img, x, y, steel[0] if is_st else wood[0])
        else:
            # Crisp seam between top plane and front vertical wall, or between steel tire lip and oak felloe
            if (x, y) not in top_mask and (x, y - 1) in top_mask and y > cy + 2:
                # Front upper bevel under top plane
                set_px(img, x, y, steel[5] if (is_st and x < 28) else (steel[3] if is_st else wood[2]))
            elif is_st and any(
                (x + dx, y + dy) in rim_mask and not rim_is_steel[(x + dx, y + dy)]
                for dx, dy in ((-1, 0), (0, -1), (1, 0))
            ) and y in (12, 13):
                # Distinct cut step where the half-fitted steel tire terminates at left & right mid-rim
                set_px(img, x, y, steel[0])
            else:
                set_px(img, x, y, rim_col[(x, y)])

    # Add bright steel rivets & specular sheen along the front face of the near steel tire
    for rx_riv in (10, 17, 24, 31, 37):
        dx_n = (rx_riv - cx) / rx_tire
        y_top_e = int(round(cy + ry_tire * math.sqrt(1.0 - dx_n * dx_n)))
        ry_riv = y_top_e + 2
        if (rx_riv, ry_riv) in rim_mask and (rx_riv, ry_riv + 1) in rim_mask:
            set_px(img, rx_riv, ry_riv, steel[6] if rx_riv < 32 else steel[4])
            set_px(img, rx_riv, ry_riv + 1, steel[2] if rx_riv < 32 else steel[1])

    # Crisp end-caps / tire clamps at left (x=3..6, y=13..16) and right (x=41..44, y=13..16) ends of half-tire
    for lx in range(3, 6):
        set_px(img, lx, 13, steel[0])
        set_px(img, lx, 14, steel[6] if lx < 5 else steel[5])
    for rx_p in range(42, 45):
        set_px(img, rx_p, 13, steel[0])
        set_px(img, rx_p, 14, steel[4] if rx_p < 44 else steel[3])

    # 5. Front-left and front-right low iron feet (cradling the near rim with outer stop lugs)
    # Front-left low iron foot (x = 4..13, y = 21..29)
    fill_rect(img, 5, 21, 6, 21, kuro[0])
    set_px(img, 4, 22, kuro[0])
    fill_rect(img, 5, 22, 6, 22, kuro[5])
    set_px(img, 7, 22, kuro[0])
    set_px(img, 4, 23, kuro[0])
    fill_rect(img, 5, 23, 6, 23, kuro[4])
    set_px(img, 7, 23, kuro[0])

    for fy in range(24, 29):
        set_px(img, 4, fy, kuro[0])
    fill_rect(img, 5, 29, 12, 29, kuro[0])
    for fy in range(26, 29):
        set_px(img, 13, fy, kuro[0])
    # Splayed top ledge & vertical iron face (only overwriting below tire or outer lug)
    fill_rect(img, 5, 24, 6, 25, kuro[4])
    fill_rect(img, 5, 26, 8, 26, kuro[5])
    fill_rect(img, 9, 26, 11, 26, kuro[4])
    set_px(img, 12, 26, kuro[2])
    fill_rect(img, 5, 27, 8, 28, kuro[3])
    fill_rect(img, 9, 27, 10, 28, kuro[2])
    fill_rect(img, 11, 27, 12, 28, kuro[1])
    set_px(img, 6, 27, kuro[4])

    # Front-right low iron foot (x = 34..43, y = 21..29)
    fill_rect(img, 41, 21, 42, 21, kuro[0])
    set_px(img, 40, 22, kuro[0])
    fill_rect(img, 41, 22, 42, 22, kuro[4])
    set_px(img, 43, 22, kuro[0])
    set_px(img, 40, 23, kuro[0])
    fill_rect(img, 41, 23, 42, 23, kuro[3])
    set_px(img, 43, 23, kuro[0])

    for fy in range(24, 29):
        set_px(img, 43, fy, kuro[0])
    fill_rect(img, 35, 29, 42, 29, kuro[0])
    for fy in range(26, 29):
        set_px(img, 34, fy, kuro[0])
    fill_rect(img, 41, 24, 42, 25, kuro[3])
    fill_rect(img, 36, 26, 39, 26, kuro[4])
    fill_rect(img, 40, 26, 42, 26, kuro[3])
    set_px(img, 35, 26, kuro[2])
    fill_rect(img, 35, 27, 37, 28, kuro[2])
    fill_rect(img, 38, 27, 40, 28, kuro[2])
    fill_rect(img, 41, 27, 42, 28, kuro[1])
    set_px(img, 36, 28, kuro[1])

    # 6. Chunky raised oak hub in the middle (rises 5px above spoke plane)
    hub_h = 5
    cy_hub_base = 13.5
    cy_hub_top = cy_hub_base - hub_h
    rx_hb, ry_hb = 5.4, 2.9
    rx_ht, ry_ht = 4.7, 2.4

    hub_mask = set()
    hub_col = {}
    hub_iron = {}

    for step in range(hub_h, -1, -1):
        t = 1.0 - (step / float(hub_h))  # 0 at base, 1 at top
        cy_s = cy_hub_base - (hub_h - step)
        rx_s = rx_hb * (1.0 - t) + rx_ht * t
        ry_s = ry_hb * (1.0 - t) + ry_ht * t
        for y in range(5, 18):
            for x in range(17, 31):
                d = ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2
                if d <= 1.0:
                    hub_mask.add((x, y))
                    if step == 0:
                        # Top horizontal plane of chunky raised hub
                        hub_iron[(x, y)] = False
                        d_bore = ((x - cx) / 1.9) ** 2 + ((y - cy_s) / 1.05) ** 2
                        if d_bore <= 1.0:
                            hub_iron[(x, y)] = True
                            hub_col[(x, y)] = kuro[0] if x < cx + 0.3 else kuro[2]
                        elif d_bore <= 1.75:
                            hub_iron[(x, y)] = True
                            hub_col[(x, y)] = kuro[5] if (x < cx and y <= cy_s) else kuro[3]
                        else:
                            hub_col[(x, y)] = wood[6] if (x <= cx and y <= cy_s + 0.5) else wood[5]
                    else:
                        # Cylindrical barrel front face with forged iron nave band
                        is_band = step in (2, 3) and y >= int(cy_s)
                        hub_iron[(x, y)] = is_band
                        nx = (x - cx) / rx_s
                        if is_band:
                            if nx < -0.35:
                                hub_col[(x, y)] = kuro[5]
                            elif nx < 0.1:
                                hub_col[(x, y)] = kuro[4]
                            elif nx < 0.5:
                                hub_col[(x, y)] = kuro[3]
                            else:
                                hub_col[(x, y)] = kuro[1]
                        else:
                            if nx < -0.45:
                                hub_col[(x, y)] = wood[5]
                            elif nx < -0.05:
                                hub_col[(x, y)] = wood[6]
                            elif nx < 0.35:
                                hub_col[(x, y)] = wood[4]
                            elif nx < 0.7:
                                hub_col[(x, y)] = wood[3]
                            else:
                                hub_col[(x, y)] = wood[1]

    for (x, y) in hub_mask:
        is_border = any(
            (x + dx, y + dy) not in hub_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(img, x, y, kuro[0] if hub_iron[(x, y)] else wood[0])
        else:
            set_px(img, x, y, hub_col[(x, y)])

    return img


def draw_apron_peg():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)

    wood = PAL["wood"]
    aka = PAL["aka"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque floor contact shadow under the two splayed feet & center base
    fill_rect(img, 4, 44, 13, 45, pave[0])
    fill_rect(img, 5, 45, 10, 46, pave[0])
    fill_rect(img, 5, 44, 11, 45, ink[0])

    fill_rect(img, 18, 44, 27, 45, pave[0])
    fill_rect(img, 21, 45, 26, 46, pave[0])
    fill_rect(img, 20, 44, 26, 45, ink[0])

    fill_rect(img, 12, 41, 19, 43, pave[0])
    fill_rect(img, 13, 41, 18, 42, ink[0])

    # 2. Two splayed oak feet & lower post base below the hem (3/4 view with bright top planes)
    # Left splayed foot (x = 4..13, y = 37..45)
    left_foot_cols = {
        4: [(42, wood[0]), (43, wood[0])],
        5: [(41, wood[0]), (42, wood[5]), (43, wood[3]), (44, wood[0])],
        6: [(40, wood[0]), (41, wood[6]), (42, wood[5]), (43, wood[3]), (44, wood[0])],
        7: [(40, wood[0]), (41, wood[6]), (42, wood[5]), (43, wood[3]), (44, wood[2]), (45, wood[0])],
        8: [(39, wood[0]), (40, wood[6]), (41, wood[5]), (42, wood[3]), (43, wood[2]), (44, wood[0])],
        9: [(39, wood[0]), (40, wood[5]), (41, wood[4]), (42, wood[3]), (43, wood[2]), (44, wood[0])],
        10: [(38, wood[0]), (39, wood[5]), (40, wood[4]), (41, wood[3]), (42, wood[2]), (43, wood[0])],
        11: [(38, wood[0]), (39, wood[4]), (40, wood[4]), (41, wood[2]), (42, wood[2]), (43, wood[0])],
        12: [(37, wood[1]), (38, wood[2]), (39, wood[4]), (40, wood[2]), (41, wood[2]), (42, wood[0])],
        13: [(37, wood[1]), (38, wood[1]), (39, wood[3]), (40, wood[2]), (41, wood[0])],
    }
    for fx, col_list in left_foot_cols.items():
        for fy, col in col_list:
            set_px(img, fx, fy, col)

    # Central oak post mortise base (x = 14..17, y = 37..41)
    for fx in range(14, 18):
        set_px(img, fx, 37, wood[1])
        set_px(img, fx, 38, wood[1])
        set_px(img, fx, 39, wood[3] if fx <= 15 else wood[2])
        set_px(img, fx, 40, wood[2] if fx <= 15 else wood[1])
        set_px(img, fx, 41, wood[0])

    # Right splayed foot (x = 18..27, y = 37..45) shaded darker on right per top-left lighting
    right_foot_cols = {
        18: [(37, wood[1]), (38, wood[1]), (39, wood[2]), (40, wood[1]), (41, wood[0])],
        19: [(37, wood[1]), (38, wood[1]), (39, wood[3]), (40, wood[2]), (41, wood[1]), (42, wood[0])],
        20: [(38, wood[0]), (39, wood[4]), (40, wood[3]), (41, wood[2]), (42, wood[1]), (43, wood[0])],
        21: [(38, wood[0]), (39, wood[4]), (40, wood[3]), (41, wood[2]), (42, wood[1]), (43, wood[0])],
        22: [(39, wood[0]), (40, wood[4]), (41, wood[3]), (42, wood[2]), (43, wood[1]), (44, wood[0])],
        23: [(39, wood[0]), (40, wood[5]), (41, wood[4]), (42, wood[2]), (43, wood[1]), (44, wood[0])],
        24: [(40, wood[0]), (41, wood[5]), (42, wood[4]), (43, wood[2]), (44, wood[1]), (45, wood[0])],
        25: [(40, wood[0]), (41, wood[4]), (42, wood[3]), (43, wood[2]), (44, wood[0])],
        26: [(41, wood[0]), (42, wood[4]), (43, wood[1]), (44, wood[0])],
        27: [(42, wood[0]), (43, wood[0])],
    }
    for fx, col_list in right_foot_cols.items():
        for fy, col in col_list:
            set_px(img, fx, fy, col)

    # 3. Upper floor-standing oak peg finial & broad horizontal crosspiece (y = 2..11)
    # Horizontal crosspiece beam (x = 2..29, y = 6..11) with clear 3/4 top plane (y = 7..8) & front face (y = 9..10)
    fill_rect(img, 3, 6, 28, 6, wood[0])
    fill_rect(img, 3, 11, 28, 11, wood[0])
    for cy_b in range(7, 11):
        set_px(img, 2, cy_b, wood[0])
        set_px(img, 29, cy_b, wood[0])
    for bx in range(3, 29):
        # Top horizontal plane of crosspiece
        set_px(img, bx, 7, wood[6] if bx < 12 else (wood[5] if bx < 22 else wood[4]))
        set_px(img, bx, 8, wood[5] if bx < 14 else wood[4])
        # Front vertical face of crosspiece
        set_px(img, bx, 9, wood[4] if bx < 15 else wood[3])
        set_px(img, bx, 10, wood[3] if bx < 12 else (wood[2] if bx < 25 else wood[1]))
    # Wooden tenon/peg pins on crosspiece arms
    set_px(img, 4, 9, wood[6])
    set_px(img, 5, 10, wood[2])
    set_px(img, 27, 9, wood[4])
    set_px(img, 27, 10, wood[1])

    # Russet neck strap looping behind/over the peg head (y = 4..6, x = 10..21)
    fill_rect(img, 10, 4, 12, 4, aka[0])
    fill_rect(img, 19, 4, 21, 4, aka[0])
    set_px(img, 10, 5, aka[0])
    fill_rect(img, 11, 5, 12, 6, aka[5])
    set_px(img, 11, 5, aka[6])
    set_px(img, 21, 5, aka[0])
    fill_rect(img, 19, 5, 20, 6, aka[3])
    set_px(img, 19, 5, aka[4])

    # Center oak peg head / post finial (x = 12..19, y = 2..6) rising through the neck loop
    fill_rect(img, 13, 2, 18, 2, wood[0])
    for py in range(3, 7):
        set_px(img, 12, py, wood[0])
        set_px(img, 19, py, wood[0])
    # Top plane of post head (y = 3..4)
    fill_rect(img, 13, 3, 15, 4, wood[6])
    fill_rect(img, 16, 3, 18, 4, wood[5])
    set_px(img, 18, 4, wood[4])
    # Front face of post head (y = 5..6)
    fill_rect(img, 13, 5, 15, 5, wood[4])
    fill_rect(img, 16, 5, 18, 5, wood[3])
    fill_rect(img, 13, 6, 15, 6, wood[3])
    fill_rect(img, 16, 6, 18, 6, wood[2])

    # 4. Broad russet smith's apron draping over the crosspiece (x = 4..27, y = 6..37)
    # Side waist tie-strap loops peeking around edges at y = 18..20
    fill_rect(img, 2, 18, 3, 20, aka[0])
    set_px(img, 3, 19, aka[4])
    fill_rect(img, 28, 18, 29, 20, aka[0])
    set_px(img, 28, 19, aka[2])

    # Shoulder straps draping directly over the top plane of the oak crosspiece (y = 6..11)
    # Left shoulder (x = 7..11)
    fill_rect(img, 7, 6, 11, 6, aka[0])
    for sy in range(7, 11):
        set_px(img, 7, sy, aka[0])
        set_px(img, 11, sy, aka[0])
        for sx in range(8, 11):
            if sy in (7, 8):
                # Top-facing leather fold over crosspiece
                set_px(img, sx, sy, aka[6] if sx == 8 else aka[5])
            else:
                set_px(img, sx, sy, aka[5] if sx <= 9 else aka[4])

    # Right shoulder (x = 20..24)
    fill_rect(img, 20, 6, 24, 6, aka[0])
    for sy in range(7, 11):
        set_px(img, 20, sy, aka[0])
        set_px(img, 24, sy, aka[0])
        for sx in range(21, 24):
            if sy in (7, 8):
                set_px(img, sx, sy, aka[5] if sx == 21 else aka[4])
            else:
                set_px(img, sx, sy, aka[4] if sx == 21 else aka[3])

    # Main apron silhouette from y = 11 down to curved 3/4 hem (y = 35..37)
    def apron_x_bounds(y):
        if y == 11:
            return 7, 24
        if y == 12:
            return 6, 25
        if y in (13, 14):
            return 5, 26
        return 4, 27

    def apron_y_bot(x):
        if x in (4, 5, 26, 27):
            return 35
        if x in (6, 7, 8, 23, 24, 25):
            return 36
        return 37

    for y in range(11, 38):
        xl, xr = apron_x_bounds(y)
        for x in range(xl, xr + 1):
            yb = apron_y_bot(x)
            if y > yb:
                continue
            # Neckline scoop at y == 11 (x = 12..19 dips down by 1px so crosspiece stays visible)
            if y == 11 and 12 <= x <= 19:
                set_px(img, x, y, aka[0])
                continue

            # Outer boundary outline
            is_left_edge = (x == xl) or (y > 11 and x < apron_x_bounds(y - 1)[0])
            is_right_edge = (x == xr) or (y > 11 and x > apron_x_bounds(y - 1)[1])
            if x == xl or x == xr or y == yb:
                set_px(img, x, y, aka[0])
                continue
            if is_left_edge or is_right_edge:
                # Top-facing flaring side edge highlight on left, outline on right
                set_px(img, x, y, aka[0])
                continue

            # Rolled neckline collar highlight right below scoop
            if y == 12 and 12 <= x <= 19:
                set_px(img, x, y, aka[6] if x <= 16 else aka[5])
                continue

            # Thick bottom leather hem bevel & stitch line
            if y == yb - 1:
                set_px(img, x, y, aka[3] if x < 12 else (aka[2] if x < 21 else aka[1]))
                continue
            if y == yb - 2 and x % 2 == 0:
                set_px(img, x, y, aka[5] if x < 14 else (aka[4] if x < 21 else aka[2]))
                continue

            # 3/4 draped leather volume: sloped bright upper chest bib (y=12..18) + pleated broad skirt (y=19..35)
            if y <= 18:
                # Upper bib slopes forward from crosspiece to waist
                if x <= xl + 2:
                    col = aka[6] if y <= 16 else aka[5]
                elif x <= 14:
                    col = aka[6] if (10 <= x <= 13 and 13 <= y <= 15) else aka[5]
                elif x <= 20:
                    col = aka[4]
                elif x <= 24:
                    col = aka[3]
                else:
                    col = aka[2]
            else:
                # Vertical draped pleats across broad skirt
                if x == 5:
                    col = aka[4]
                elif x in (6, 7):
                    col = aka[5]
                elif x == 8:
                    col = aka[4]
                elif x == 9:
                    col = aka[3]
                elif 10 <= x <= 13:
                    col = aka[5] if x in (11, 12) and y <= 33 else aka[4]
                elif 14 <= x <= 17:
                    col = aka[3]
                elif 18 <= x <= 20:
                    col = aka[2]
                elif x == 21:
                    col = aka[1]
                elif x in (22, 23):
                    col = aka[3] if y <= 32 else aka[2]
                elif x in (24, 25):
                    col = aka[2]
                else:
                    col = aka[1]

                # Subtle deterministic leather wear grain
                if rng.random() < 0.06:
                    if col == aka[4]:
                        col = aka[3]
                    elif col == aka[3]:
                        col = aka[2]

            set_px(img, x, y, col)

    # Waist strap brass/steel side rivets at (6, 18) and (25, 18)
    set_px(img, 6, 18, steel[5])
    set_px(img, 6, 19, aka[2])
    set_px(img, 25, 18, steel[3])
    set_px(img, 25, 19, aka[1])

    # 5. Square steel-gray lap patch (exact 12x12 square at x = 10..21, y = 19..30)
    px0, py0, px1, py1 = 10, 19, 21, 30

    # Cast drop shadow onto russet leather along right and bottom edges of patch
    for sy in range(py0 + 1, py1 + 2):
        set_px(img, px1 + 1, sy, aka[1])
    for sx in range(px0 + 1, px1 + 2):
        set_px(img, sx, py1 + 1, aka[1])

    # Steel[0] outline around the square patch
    for sx in range(px0, px1 + 1):
        set_px(img, sx, py0, steel[0])
        set_px(img, sx, py1, steel[0])
    for sy in range(py0, py1 + 1):
        set_px(img, px0, sy, steel[0])
        set_px(img, px1, sy, steel[0])

    # Interior steel face (x = 11..20, y = 20..29) with 3/4 top edge bevel and top-left lighting
    for sy in range(py0 + 1, py1):
        for sx in range(px0 + 1, px1):
            if sy == py0 + 1:
                col = steel[6] if sx <= 16 else steel[5]
            elif sx == px0 + 1:
                col = steel[5] if sy <= 25 else steel[4]
            elif sx == px1 - 1:
                col = steel[2] if sy <= 27 else steel[1]
            elif sy == py1 - 1:
                col = steel[3] if sx <= 14 else (steel[2] if sx <= 18 else steel[1])
            else:
                g = (sx - 12) + (sy - 21)
                if g <= 3:
                    col = steel[5]
                elif g <= 8:
                    col = steel[4]
                elif g <= 12:
                    col = steel[3]
                else:
                    col = steel[2]
            set_px(img, sx, sy, col)

    # Specular metallic glint & subtle forge scuff on steel lap patch
    set_px(img, 13, 22, steel[6])
    set_px(img, 14, 22, steel[6])
    set_px(img, 13, 23, steel[6])
    set_px(img, 16, 25, steel[2])
    set_px(img, 17, 26, steel[2])

    # Four corner rivets on the steel lap patch
    for rx_r, ry_r in ((12, 21), (19, 21), (12, 28), (19, 28)):
        set_px(img, rx_r, ry_r, steel[6] if rx_r == 12 else steel[5])
        set_px(img, rx_r, ry_r + 1, steel[2] if rx_r == 12 else steel[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-wheel-jig", (48, 32), draw_wheel_jig()),
        ("fa-forge-apron-peg", (32, 48), draw_apron_peg()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()