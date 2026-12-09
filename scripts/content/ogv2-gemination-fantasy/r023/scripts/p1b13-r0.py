import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def interior_outline_mask(mask_set):
    out = set()
    for x, y in mask_set:
        if (
            (x - 1, y) not in mask_set
            or (x + 1, y) not in mask_set
            or (x, y - 1) not in mask_set
            or (x, y + 1) not in mask_set
        ):
            out.add((x, y))
    return out


def point_seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def point_in_tri(px, py, ax, ay, bx, by, cx, cy):
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def dist_to_rounded_tri(px, py, cx, cy):
    # Inner triangle core for rounded Reuleaux-like stay deadeye
    ax, ay = cx, cy - 6.0
    bx, by = cx - 6.3, cy + 4.8
    dx, dy = cx + 6.3, cy + 4.8
    if point_in_tri(px, py, ax, ay, bx, by, dx, dy):
        return 0.0
    d_ab = point_seg_dist(px, py, ax, ay, bx, by)
    d_bd = point_seg_dist(px, py, bx, by, dx, dy)
    d_da = point_seg_dist(px, py, dx, dy, ax, ay)
    # Slight convex bow on sides like a real ship deadeye
    mid_ab = math.hypot(px - (ax + bx) * 0.5, py - (ay + by) * 0.5)
    mid_da = math.hypot(px - (dx + ax) * 0.5, py - (dy + ay) * 0.5)
    mid_bd = math.hypot(px - (bx + dx) * 0.5, py - (by + dy) * 0.5)
    bow = 0.0
    if mid_ab < 5.5:
        bow = max(bow, 0.35 * (1.0 - mid_ab / 5.5))
    if mid_da < 5.5:
        bow = max(bow, 0.35 * (1.0 - mid_da / 5.5))
    if mid_bd < 5.5:
        bow = max(bow, 0.40 * (1.0 - mid_bd / 5.5))
    return max(0.0, min(d_ab, d_bd, d_da) - bow)


def draw_galley_stove():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    kuro = C["kuro"]
    copper = C["brick"]
    orange = C["orange"]
    yellow = C["yellow"]
    red = C["red"]
    steel = C["steel"]
    pave = C["pavement"]
    ink = C["ink"]

    # 1. Soft opaque contact shadow under level foot frame & swinging stove
    for y in range(27, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 28.6) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, x, y, pave[0] if d2 < 0.55 else pave[1])
    for x in range(9, 22):
        set_px(px, x, 28, ink[0])

    # 2. Level copper foot frame - rear tie-bar and 3/4 side foot skids
    for x in range(6, 26):
        set_px(px, x, 24, copper[0])
        set_px(px, x, 25, copper[3] if x < 15 else copper[2])
        set_px(px, x, 26, copper[0])

    # Left and right copper foot pads (3/4 top-down depth)
    for y in range(25, 30):
        for x in range(2, 8):
            if y == 25 or y == 29 or x == 2 or x == 7:
                set_px(px, x, y, copper[0])
            elif y in (26, 27):
                set_px(px, x, y, copper[6] if x <= 4 else copper[5])
            else:
                set_px(px, x, y, copper[2])
        for x in range(24, 30):
            if y == 25 or y == 29 or x == 24 or x == 29:
                set_px(px, x, y, copper[0])
            elif y in (26, 27):
                set_px(px, x, y, copper[5] if x <= 26 else copper[4])
            else:
                set_px(px, x, y, copper[2])
    # Deck mounting bolts on foot pads
    set_px(px, 3, 27, steel[6])
    set_px(px, 28, 27, steel[5])

    # 3. Tilted round black galley stove (pivoted at (15.5, 15.0), tilted -15.5 deg)
    piv_x, piv_y = 15.5, 15.0
    ang = math.radians(-15.5)
    # d_vec points down stove axis (swings left at bottom, tilts right at top)
    dx_v, dy_v = -math.sin(ang), math.cos(ang)
    # Wait: if ang = -15.5 deg, -sin(ang) = +0.267, so top (-v) goes LEFT, bottom (+v) goes RIGHT.
    # Let's tilt top RIGHT and bottom LEFT so top plane faces top-left light even more clearly:
    dx_v, dy_v = -0.267, 0.964
    ux_v, uy_v = 0.964, 0.267

    def stove_radius(v):
        if v < -6.2 or v > 9.4:
            return -1.0
        if v <= 1.6:
            t = (v + 6.2) / 7.8
            return 6.9 + 0.95 * math.sin(t * math.pi * 0.5)
        t = (v - 1.6) / 7.8
        return 7.85 * math.sqrt(max(0.0, 1.0 - t * t))

    stove_layer = {}
    # Sweep stacked 3/4 elliptical cross-sections from bottom to top shoulder
    steps = 90
    for i in range(steps + 1):
        v = 9.3 - (9.3 - (-6.1)) * (i / steps)
        rad = stove_radius(v)
        if rad <= 0.4:
            continue
        cx = piv_x + v * dx_v
        cy = piv_y + v * dy_v
        rx = rad
        ry = max(0.8, rad * 0.44)
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                qx = x - cx
                qy = y - cy
                u = qx * ux_v + qy * uy_v
                w = qx * dx_v + qy * dy_v
                ed = (u / rx) ** 2 + (w / ry) ** 2
                if ed <= 1.0:
                    # Only take front/visible half or full solid volume
                    un = u / max(1.0, rx)
                    if un < -0.76:
                        col = kuro[3]
                    elif un < -0.24:
                        col = kuro[6] if (-3.8 < v < 0.8 and un > -0.56 and w > 0) else kuro[5]
                    elif un < 0.18:
                        col = kuro[4] if v < 3.0 else kuro[3]
                    elif un < 0.62:
                        col = kuro[2]
                    elif un < 0.84:
                        col = kuro[1]
                    else:
                        col = kuro[2]

                    # Cast-iron horizontal belly belt moldings (curved with front face)
                    if w > 0.0:
                        v_eff = v + (w / max(0.8, ry)) * 1.1
                        if -2.5 <= v_eff <= -1.9:
                            col = kuro[5] if un < 0.0 else kuro[2]
                        elif 4.3 <= v_eff <= 4.9:
                            col = kuro[4] if un < 0.0 else kuro[1]
                    stove_layer[(x, y)] = (col, u, v, w, rx, ry)

    # Outline stove drum with kuro[0]
    drum_mask = set(stove_layer.keys())
    drum_outline = interior_outline_mask(drum_mask)
    for (x, y), data in stove_layer.items():
        set_px(px, x, y, kuro[0] if (x, y) in drum_outline else data[0])

    # Top plane (3/4 tilted hotplate deck at v = -6.1)
    top_cx = piv_x + (-6.1) * dx_v
    top_cy = piv_y + (-6.1) * dy_v
    top_rx, top_ry = 6.95, 3.25
    top_pixels = {}
    for y in range(2, 16):
        for x in range(6, 27):
            qx, qy = x - top_cx, y - top_cy
            u = qx * ux_v + qy * uy_v
            w = qx * dx_v + qy * dy_v
            ed = math.sqrt((u / top_rx) ** 2 + (w / top_ry) ** 2)
            if ed <= 1.0:
                if ed > 0.82:
                    col = kuro[6] if (u < 0.5 and w < 0.4) else kuro[4]
                else:
                    # Inner hotplate deck + circular burner plate seam
                    if 0.42 <= ed <= 0.54:
                        col = kuro[1] if w < 0 else kuro[2]
                    elif ed < 0.42:
                        col = kuro[5] if u < 0 else kuro[4]
                    else:
                        col = kuro[4] if (u + w * 0.8) < 0.5 else kuro[3]
                top_pixels[(x, y)] = col

    top_outline = interior_outline_mask(set(top_pixels.keys()))
    for (x, y), col in top_pixels.items():
        if (x, y) in top_outline:
            # Dark outer boundary at back, dark crease lip at front
            qx, qy = x - top_cx, y - top_cy
            w = qx * dx_v + qy * dy_v
            set_px(px, x, y, kuro[0] if w <= 0.6 else kuro[1])
        else:
            set_px(px, x, y, col)

    # Orange fire slot across the curved front belly
    slot_v = 1.6
    slot_cx = piv_x + slot_v * dx_v
    slot_cy = piv_y + slot_v * dy_v
    for iu in range(-10, 11):
        u = iu * 0.45
        if abs(u) > 4.6:
            continue
        # Follow cylindrical front curve
        curve_w = 2.1 * math.sqrt(max(0.0, 1.0 - (u / 7.6) ** 2))
        bx = slot_cx + u * ux_v + curve_w * dx_v
        by = slot_cy + u * uy_v + curve_w * dy_v

        # Lintel shadow above slot, 2px glowing fire interior, warm ash-lip below
        lx, ly = int(round(bx - 1.1 * dx_v)), int(round(by - 1.1 * dy_v))
        f1x, f1y = int(round(bx)), int(round(by))
        f2x, f2y = int(round(bx + 1.0 * dx_v)), int(round(by + 1.0 * dy_v))
        ax_p, ay_p = int(round(bx + 2.0 * dx_v)), int(round(by + 2.0 * dy_v))

        set_px(px, lx, ly, kuro[0])
        # Grate teeth bars across the orange fire slot
        is_bar = abs(u + 1.7) < 0.36 or abs(u - 1.7) < 0.36
        if is_bar:
            set_px(px, f1x, f1y, kuro[0])
            set_px(px, f2x, f2y, orange[1])
        else:
            au = abs(u)
            if au < 1.3:
                c1, c2 = yellow[5], orange[5]
            elif au < 2.9:
                c1, c2 = orange[5], orange[4]
            elif au < 3.9:
                c1, c2 = orange[4], orange[3]
            else:
                c1, c2 = orange[2], red[2]
            set_px(px, f1x, f1y, c1)
            set_px(px, f2x, f2y, c2)
        set_px(px, ax_p, ay_p, orange[2] if abs(u) < 3.0 else copper[3])

    # Raised pot ring on top (elevated 2.3px above hotplate along -d_vec)
    ring_cx = piv_x + (-8.4) * dx_v
    ring_cy = piv_y + (-8.4) * dy_v
    ring_rx, ring_ry = 7.25, 3.3

    # 4 short stanchion posts supporting the pot ring from the hotplate rim
    for ang_deg in (20, 72, 130, 165, 345):
        ra = math.radians(ang_deg)
        u_p = math.cos(ra) * 6.7
        w_p = math.sin(ra) * 3.0
        for s in (0.35, 0.7):
            cx_s = top_cx * (1 - s) + ring_cx * s + u_p * ux_v + w_p * dx_v
            cy_s = top_cy * (1 - s) + ring_cy * s + u_p * uy_v + w_p * dy_v
            set_px(px, int(round(cx_s)), int(round(cy_s)), kuro[5] if u_p < 0 else kuro[2])

    # Crisp elliptical pot ring rail
    ring_pts = {}
    for i in range(120):
        ra = (2.0 * math.pi * i) / 120.0
        u = math.cos(ra) * ring_rx
        w = math.sin(ra) * ring_ry
        rx_p = int(round(ring_cx + u * ux_v + w * dx_v))
        ry_p = int(round(ring_cy + u * uy_v + w * dy_v))
        ring_pts[(rx_p, ry_p)] = (u, w)

    # Dark underside/outer edge of pot ring for crisp separation, then metallic top rail
    for (rx_p, ry_p), (u, w) in ring_pts.items():
        if w < -0.3:
            set_px(px, rx_p, ry_p - 1, kuro[0])
        else:
            set_px(px, rx_p, ry_p + 1, kuro[0])
        if rx_p <= 11:
            set_px(px, rx_p - 1, ry_p, kuro[0])
        if rx_p >= 24:
            set_px(px, rx_p + 1, ry_p, kuro[0])

    for (rx_p, ry_p), (u, w) in ring_pts.items():
        if u < -1.5:
            rcol = kuro[7] if w > -1.0 else kuro[6]
        elif u < 2.5:
            rcol = kuro[6] if w > 0 else kuro[5]
        else:
            rcol = kuro[4]
        set_px(px, rx_p, ry_p, rcol)

    # 4. Level copper front base bar & upright gimbal cheeks
    for x in range(5, 27):
        set_px(px, x, 27, copper[5] if x < 16 else copper[4])
        set_px(px, x, 28, copper[2])
        set_px(px, x, 29, copper[0])

    # Left upright copper cheek (x=3..6, y=12..27)
    for y in range(13, 28):
        set_px(px, 3, y, copper[0])
        set_px(px, 4, y, copper[6] if y < 17 else copper[5])
        set_px(px, 5, y, copper[5] if y < 16 else (copper[4] if y < 23 else copper[3]))
        if y < 27:
            set_px(px, 6, y, copper[0])
    set_px(px, 4, 12, copper[0])
    set_px(px, 5, 12, copper[0])

    # Right upright copper cheek (x=25..28, y=12..27)
    for y in range(13, 28):
        if y < 27:
            set_px(px, 25, y, copper[0])
        set_px(px, 26, y, copper[5] if y < 18 else copper[4])
        set_px(px, 27, y, copper[3] if y < 19 else copper[2])
        set_px(px, 28, y, copper[0])
    set_px(px, 26, 12, copper[0])
    set_px(px, 27, 12, copper[0])
    set_px(px, 26, 13, copper[6])

    # Gimbal trunnion bearings & horizontal pivot pins at y=14..15
    set_px(px, 4, 14, orange[5])
    set_px(px, 5, 14, copper[6])
    for x in (6, 7, 8):
        set_px(px, x, 13, copper[0])
        set_px(px, x, 14, copper[6] if x < 8 else kuro[5])
        set_px(px, x, 15, copper[2] if x < 8 else kuro[1])
        set_px(px, x, 16, copper[0] if x < 8 else kuro[0])

    set_px(px, 26, 14, orange[4])
    for x in (23, 24, 25):
        set_px(px, x, 13, copper[0] if x > 23 else kuro[0])
        set_px(px, x, 14, copper[5] if x > 23 else kuro[4])
        set_px(px, x, 15, copper[2] if x > 23 else kuro[1])
        set_px(px, x, 16, copper[0] if x > 23 else kuro[0])

    return img


def draw_ship_vent_cowl():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cream = C["cream"]
    red = C["red"]
    aka = C["aka"]
    steel = C["steel"]
    cha = C["cha"]
    pave = C["pavement"]
    ink = C["ink"]

    # 1. Soft opaque contact shadow under bolt flange and overhanging cowl scoop
    for y in range(25, 31):
        for x in range(5, 29):
            d_flange = ((x - 18.2) / 9.2) ** 2 + ((y - 27.5) / 2.8) ** 2
            d_scoop = ((x - 12.0) / 6.5) ** 2 + ((y - 27.2) / 2.0) ** 2
            d = min(d_flange, d_scoop)
            if d <= 1.0:
                set_px(px, x, y, pave[0] if d < 0.55 else pave[1])
    for x in range(12, 24):
        set_px(px, x, 28, ink[0])

    # 2. Bolt flange at base (3/4 ellipse centered at (18.0, 26.2))
    fl_cx, fl_cy = 18.0, 26.0
    fl_rx, fl_ry = 8.4, 3.3
    flange_pixels = {}
    for y in range(22, 30):
        for x in range(8, 28):
            d_top = ((x - fl_cx) / fl_rx) ** 2 + ((y - fl_cy) / fl_ry) ** 2
            d_bot = ((x - fl_cx) / fl_rx) ** 2 + ((y - (fl_cy + 1.3)) / fl_ry) ** 2
            if d_top <= 1.0:
                # Top surface of salvaged cream flange
                lit = (fl_cx - x) * 0.7 + (fl_cy - y) * 1.4
                if lit > 3.0:
                    col = cream[5]
                elif lit > -1.0:
                    col = cream[4]
                elif lit > -4.5:
                    col = cream[3]
                else:
                    col = cream[2]
                flange_pixels[(x, y)] = col
            elif d_bot <= 1.0 and y > fl_cy:
                # Thick vertical rim of flange
                flange_pixels[(x, y)] = cream[2] if x < fl_cx else cream[1]

    fl_outline = interior_outline_mask(set(flange_pixels.keys()))
    for (x, y), col in flange_pixels.items():
        set_px(px, x, y, cream[0] if (x, y) in fl_outline else col)

    # Prominent steel bolts around the bolt flange + minor salvaged rust spot
    set_px(px, 21, 27, cha[3])
    set_px(px, 22, 27, cream[2])
    bolt_angles = [22, 68, 118, 165, 210, 330]
    for deg in bolt_angles:
        ra = math.radians(deg)
        bx = int(round(fl_cx + math.cos(ra) * (fl_rx * 0.74)))
        by = int(round(fl_cy + math.sin(ra) * (fl_ry * 0.72)))
        set_px(px, bx, by, steel[6] if bx < 18 else steel[5])
        if by + 1 < 29:
            set_px(px, bx, by + 1, steel[1])

    # 3. Salvaged cream-painted trunk & fat elbow turning forward-left
    # Spine keypoints: (t, sx, sy, rx, ry)
    spine = [
        (0.00, 18.0, 25.0, 5.1, 2.5),
        (0.18, 18.8, 22.0, 5.3, 3.8),
        (0.38, 19.9, 17.6, 6.4, 5.8),
        (0.58, 19.3, 13.0, 7.3, 7.0),
        (0.78, 16.2, 10.1, 7.5, 7.1),
        (1.00, 12.2, 14.3, 7.9, 7.3),
    ]

    def eval_spine(t):
        for i in range(len(spine) - 1):
            t0, x0, y0, rx0, ry0 = spine[i]
            t1, x1, y1, rx1, ry1 = spine[i + 1]
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0)
                # Smoothstep blend for plump organic elbow bend
                us = u * u * (3.0 - 2.0 * u)
                return (
                    x0 + (x1 - x0) * us,
                    y0 + (y1 - y0) * us,
                    rx0 + (rx1 - rx0) * us,
                    ry0 + (ry1 - ry0) * us,
                )
        return spine[-1][1:]

    body_best = {}
    samples = 70
    lx, ly, lz = -0.52, -0.68, 0.51  # Top-left 3/4 light vector
    for i in range(samples + 1):
        t = i / samples
        sx, sy, rx, ry = eval_spine(t)
        for y in range(int(sy - ry - 1), int(sy + ry + 2)):
            for x in range(int(sx - rx - 1), int(sx + rx + 2)):
                nx = (x - sx) / rx
                ny = (y - sy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    nz = math.sqrt(max(0.0, 1.0 - r2))
                    # Keep highest front Z envelope
                    depth_score = nz + t * 0.28
                    prev = body_best.get((x, y))
                    if prev is None or depth_score > prev[0]:
                        body_best[(x, y)] = (depth_score, nx, ny, nz, t)

    body_pixels = {}
    for (x, y), (_, nx, ny, nz, t) in body_best.items():
        dot = nx * lx + ny * ly + nz * lz
        if dot > 0.62:
            col = cream[6]
        elif dot > 0.34:
            col = cream[5]
        elif dot > 0.04:
            col = cream[4]
        elif dot > -0.24:
            col = cream[3]
        elif dot > -0.50:
            col = cream[2]
        else:
            col = cream[1]

        # Riveted lobster-back sheet-metal gore seams across the fat elbow
        if abs(t - 0.34) < 0.032 or abs(t - 0.57) < 0.032 or abs(t - 0.79) < 0.030:
            col = cream[3] if dot > 0.35 else (cream[2] if dot > -0.15 else cream[1])

        # Base weld collar shadow where stem meets bolt flange
        if y >= 24 and t < 0.14:
            col = cream[2] if x < 18 else cream[1]

        body_pixels[(x, y)] = col

    # Subtle salvaged paint wear / rust flecks on cream body
    for rx_p, ry_p, rcol in [
        (22, 16, cha[3]),
        (23, 17, cream[2]),
        (17, 23, cha[3]),
        (15, 6, cream[6]),
    ]:
        if (rx_p, ry_p) in body_pixels:
            body_pixels[(rx_p, ry_p)] = rcol

    body_outline = interior_outline_mask(set(body_pixels.keys()))
    for (x, y), col in body_pixels.items():
        if (x, y) in body_outline:
            # Keep weld collar crease softer than outer silhouette outline
            if y >= 24 and 13 <= x <= 22:
                set_px(px, x, y, cream[1])
            else:
                set_px(px, x, y, cream[0])
        else:
            set_px(px, x, y, col)

    # 4. Wide scarlet scoop facing forward-left + curled lower lip
    sc_cx, sc_cy = 11.7, 14.6
    sc_rx, sc_ry = 6.7, 6.0

    # Cream hood rim framing the scarlet mouth
    for y in range(6, 23):
        for x in range(4, 21):
            dx = (x - sc_cx) / (sc_rx + 1.1)
            dy = (y - sc_cy) / (sc_ry + 1.0)
            d = math.sqrt(dx * dx + dy * dy)
            if 0.86 <= d <= 1.04 and y <= 19:
                if d >= 0.96:
                    set_px(px, x, y, cream[0])
                else:
                    set_px(px, x, y, cream[6] if (x + y) < 23 else cream[4])

    # Wide concave scarlet scoop interior
    scoop_mask = set()
    for y in range(8, 22):
        for x in range(5, 20):
            dx = (x - sc_cx) / sc_rx
            dy = (y - sc_cy) / sc_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                scoop_mask.add((x, y))
                # Deep throat turning back-right into the fat elbow
                tdx = (x - 13.7) / 3.4
                tdy = (y - 13.5) / 3.1
                td = math.sqrt(tdx * tdx + tdy * tdy)

                if td < 0.65:
                    col = aka[0]
                elif td < 1.02:
                    col = red[0]
                elif td < 1.38:
                    col = red[1]
                else:
                    # Concave bowl catches top-left light on lower-right inner wall
                    scoop_lit = dx * 0.55 + dy * 0.78
                    if scoop_lit > 0.56:
                        col = red[5]
                    elif scoop_lit > 0.22:
                        col = red[4]
                    elif scoop_lit > -0.18:
                        col = red[3]
                    else:
                        col = red[2]
                set_px(px, x, y, col)

    # Outline scarlet edge cleanly where it borders rim/air
    sc_outline = interior_outline_mask(scoop_mask)
    for x, y in sc_outline:
        if y <= 12 or x >= 17:
            set_px(px, x, y, red[0])
        elif x <= 6 and y < 18:
            set_px(px, x, y, red[1])

    # Curled lower lip across the entire lower rim of the wide scoop
    for x in range(4, 20):
        u = (x - sc_cx) / 7.2
        if abs(u) <= 1.0:
            y_rim = int(round(sc_cy + 5.7 * math.sqrt(max(0.0, 1.0 - u * u))))
            # Scarlet inner rollover edge
            if 5 <= x <= 18:
                set_px(px, x, y_rim - 1, red[5] if 9 <= x <= 15 else red[4])
            # Outward-curled cream bead (bright catch-light on top of roll, mid belly, dark under-crease)
            top_lip = cream[6] if x <= 14 else cream[5]
            mid_lip = cream[4] if x <= 14 else cream[3]
            set_px(px, x, y_rim, top_lip)
            set_px(px, x, y_rim + 1, mid_lip)
            set_px(px, x, y_rim + 2, cream[0])

    # Left profile curl hook so the rolled lip silhouette reads unmistakably at 1x
    set_px(px, 3, 18, cream[0])
    set_px(px, 3, 19, cream[0])
    set_px(px, 4, 17, cream[0])
    set_px(px, 4, 18, cream[6])
    set_px(px, 4, 19, cream[4])
    set_px(px, 4, 20, cream[0])
    set_px(px, 19, 18, cream[0])
    set_px(px, 19, 19, cream[3])
    set_px(px, 19, 20, cream[0])

    return img


def draw_rigging_deadeye():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    elm = C["darkwood"]
    chock = C["cedar"]
    steel = C["steel"]
    pave = C["pavement"]
    ink = C["ink"]

    # 1. Ground contact shadow under low timber chock and leaning deadeye
    for y in range(23, 27):
        for x in range(1, 31):
            if 2 <= x <= 29 and 24 <= y <= 26:
                set_px(px, x, y, pave[0] if (4 <= x <= 27 and y == 25) else pave[1])
    for y in range(27, 31):
        for x in range(3, 26):
            dx = (x - 13.8) / 10.8
            dy = (y - 28.5) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, x, y, pave[0] if d2 < 0.6 else pave[1])

    # 2. Low timber chock behind the leaning deadeye (3/4 top plane, front face, right end-grain)
    chock_pixels = {}
    # Top plane of low timber chock (y=17..20, parallelogram shift showing 3/4 depth)
    for y in range(17, 21):
        shift = 20 - y
        x_start = 2 + (shift // 2)
        x_end = 27 + ((shift + 1) // 2)
        for x in range(x_start, x_end + 1):
            if x < 9:
                col = chock[6] if y == 18 else chock[5]
            elif x < 22:
                # Shadowed behind leaning deadeye
                col = chock[2]
            else:
                col = chock[5] if y <= 18 else chock[4]
            # Woodgrain line across chock top
            if y == 19 and x not in (2, 27) and (x % 5 != 0):
                col = chock[4] if x < 9 else (chock[1] if x < 22 else chock[3])
            chock_pixels[(x, y)] = col

    # Front vertical plank face of timber chock (y=21..24, x=2..27)
    for y in range(21, 25):
        for x in range(2, 28):
            if 8 <= x <= 22:
                col = chock[1]  # Cast shadow from leaning deadeye
            elif y == 21:
                col = chock[4] if x < 8 else chock[3]
            elif y == 22:
                col = chock[3] if (x + y) % 4 != 0 else chock[2]
            else:
                col = chock[2]
            chock_pixels[(x, y)] = col

    # Right 3/4 end-grain face of timber chock (x=27..29)
    for y in range(18, 25):
        for x in range(27, 30):
            if x == 29 and y > 22:
                continue
            if x == 28 and y > 23:
                continue
            if (x, y) not in chock_pixels:
                chock_pixels[(x, y)] = chock[2] if (x + y) % 2 == 0 else chock[1]

    chock_outline = interior_outline_mask(set(chock_pixels.keys()))
    for (x, y), col in chock_pixels.items():
        if (x, y) in chock_outline:
            set_px(px, x, y, chock[0])
        else:
            set_px(px, x, y, col)
    # Crisp front-top timber edge highlight on visible left & right chock ends
    for x in range(3, 8):
        set_px(px, x, 20, chock[6])
    for x in range(23, 27):
        set_px(px, x, 20, chock[5])

    # 3. Thick triangular block of tarred elm leaning back against the chock
    # Front broad face centered at (13.6, 19.5); extruded back-upward by (+2.2, -5.6)
    f_cx, f_cy = 13.6, 19.5
    ext_dx, ext_dy = 2.3, -5.7
    r_pad = 3.65

    # Extruded 3/4 top & side rim thickness (s from 1.0 back to 0.05 front)
    rim_wood_mask = set()
    strap_pixels = {}
    rim_wood_pixels = {}

    n_slices = 24
    for i in range(n_slices, 0, -1):
        s = i / n_slices
        sx = f_cx + ext_dx * s
        sy = f_cy + ext_dy * s
        is_strap = 0.18 <= s <= 0.82
        for y in range(3, 30):
            for x in range(2, 28):
                d = dist_to_rounded_tri(x, y, sx, sy)
                if d <= r_pad:
                    # Lighting across the 3/4 top-left vs top-right sloped thickness plane
                    rel_x = x - sx
                    rel_y = y - sy
                    if is_strap:
                        if rel_x < -1.5:
                            scol = steel[6] if rel_y < 0 else steel[5]
                        elif rel_x < 2.5:
                            scol = steel[5] if rel_y < -5.0 else steel[4]
                        elif rel_x < 6.0:
                            scol = steel[3]
                        else:
                            scol = steel[2] if rel_y < 1.0 else steel[1]
                        strap_pixels[(x, y)] = scol
                        rim_wood_pixels.pop((x, y), None)
                    else:
                        if (x, y) not in strap_pixels:
                            wcol = elm[4] if rel_x < 1.5 else (elm[3] if rel_x < 5.5 else elm[2])
                            rim_wood_pixels[(x, y)] = wcol
                    rim_wood_mask.add((x, y))

    # Render extruded rim + iron strap around the 3/4 thickness plane
    full_extrude_mask = set(strap_pixels.keys()) | set(rim_wood_pixels.keys())
    extrude_outline = interior_outline_mask(full_extrude_mask)

    for (x, y), col in rim_wood_pixels.items():
        set_px(px, x, y, elm[0] if (x, y) in extrude_outline else col)

    strap_outline = interior_outline_mask(set(strap_pixels.keys()))
    for (x, y), col in strap_pixels.items():
        if (x, y) in extrude_outline:
            set_px(px, x, y, steel[0])
        elif (x, y) in strap_outline:
            # Crisp dark steel seam where iron strap seats into the tarred-elm score
            set_px(px, x, y, steel[1] if x < 16 else steel[0])
        else:
            set_px(px, x, y, col)

    # Rivets on the 3/4 iron rim strap
    set_px(px, 10, 9, steel[6])
    set_px(px, 15, 6, steel[6])
    set_px(px, 21, 13, steel[5])
    set_px(px, 24, 19, steel[4])

    # Broad front triangular face of tarred elm + iron rim bezel continuing around bottom/left rim
    front_mask = set()
    front_pixels = {}
    for y in range(8, 30):
        for x in range(2, 26):
            d = dist_to_rounded_tri(x, y, f_cx, f_cy)
            if d <= r_pad:
                front_mask.add((x, y))
                if d >= r_pad - 0.95:
                    # Forged iron strap band hugging the outer rim all the way around
                    if (x - f_cx) + (y - f_cy) * 0.5 < -1.0:
                        fcol = steel[4]
                    elif x < f_cx + 3.0:
                        fcol = steel[3]
                    else:
                        fcol = steel[2]
                elif d >= r_pad - 1.65:
                    # Carved bevel lip of tarred elm right inside the iron rim strap
                    fcol = elm[5] if (x < f_cx and y < f_cy + 3.0) else (elm[4] if x < f_cx + 2.0 else elm[1])
                else:
                    # Tarred elm broad face with diagonal woodgrain & pitch shading
                    lit_val = (f_cx - x) * 0.65 + (f_cy - y) * 0.75
                    grain = math.sin((x * 0.75 + y * 0.45))
                    if lit_val > 3.2:
                        fcol = elm[4] if grain > 0.25 else elm[3]
                    elif lit_val > -1.8:
                        fcol = elm[3] if grain > -0.15 else elm[2]
                    elif lit_val > -5.5:
                        fcol = elm[2] if grain > 0.2 else elm[1]
                    else:
                        fcol = elm[1]
                front_pixels[(x, y)] = fcol

    front_outline = interior_outline_mask(front_mask)
    for (x, y), col in front_pixels.items():
        if (x, y) in front_outline:
            # Top-right front edge meets the extruded rim thickness; outer bottom/left edge meets air
            if (x + 1, y - 1) in full_extrude_mask and (x, y) not in extrude_outline:
                set_px(px, x, y, elm[0])
            else:
                set_px(px, x, y, steel[0])
        else:
            set_px(px, x, y, col)

    # Forged iron clamping lug / bolted ear at bottom-left corner of the iron strap
    lug_coords = [
        (3, 25, steel[0]), (4, 25, steel[5]),
        (2, 26, steel[0]), (3, 26, steel[5]), (4, 26, steel[3]),
        (2, 27, steel[0]), (3, 27, steel[6]), (4, 27, steel[2]),
        (3, 28, steel[0]), (4, 28, steel[0]),
    ]
    for lx_p, ly_p, lcol in lug_coords:
        set_px(px, lx_p, ly_p, lcol)

    # Shallow vertical lanyard grooves scored below each hole on the tarred-elm face
    for gx, gy in [(13, 18), (14, 18), (9, 25), (10, 25), (18, 25), (19, 25)]:
        set_px(px, gx, gy, elm[1])

    # 4. Three large through-holes across the broad triangular face
    holes = [
        (13.6, 15.2, True),   # Upper through-hole (above low chock -> open transparent pass-through)
        (9.3, 22.4, False),   # Lower-left through-hole (backed by deep A-frame cavity shadow)
        (18.0, 22.4, False),  # Lower-right through-hole (backed by deep A-frame cavity shadow)
    ]

    for hcx, hcy, open_air in holes:
        for y in range(int(hcy - 3), int(hcy + 4)):
            for x in range(int(hcx - 3), int(hcx + 4)):
                dx = x - hcx
                dy = y - hcy
                d = math.sqrt((dx / 2.35) ** 2 + (dy / 2.15) ** 2)
                if 1.0 < d <= 1.38:
                    # Worn bevel lip around each lanyard hole catching top-left light on bottom-right
                    if dx + dy > 0.4:
                        set_px(px, x, y, elm[5] if dx + dy > 1.6 else elm[4])
                    elif dx + dy < -0.8:
                        set_px(px, x, y, elm[1])
                elif d <= 1.0:
                    # Offset back-bore circle showing thick wooden inner bore wall on top-left
                    bd = math.sqrt(((dx - 0.55) / 1.55) ** 2 + ((dy - 0.45) / 1.45) ** 2)
                    if bd <= 0.92:
                        # Through-opening all the way through the thick elm block
                        if open_air:
                            set_px(px, x, y, (0, 0, 0, 0))
                        else:
                            set_px(px, x, y, ink[0] if (dx + dy) < 0.7 else pave[0])
                    else:
                        # Shaded cylindrical inner bore wall of the tarred elm block
                        set_px(px, x, y, elm[0] if (dx + dy) < 0.0 else elm[1])

    return img


def validate_sprite(sprite_id, img):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-gimballed-galley-stove": draw_galley_stove(),
        "fa-harbor-ship-vent-cowl": draw_ship_vent_cowl(),
        "fa-harbor-rigging-deadeye": draw_rigging_deadeye(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()