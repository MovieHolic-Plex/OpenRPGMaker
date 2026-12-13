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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put_px(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def composite(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def apply_inner_outline(layer, outline_color):
    w, h = layer.size
    px = layer.load()
    opaque = [[px[x, y][3] == 255 for x in range(w)] for y in range(h)]
    border = []
    for y in range(h):
        for x in range(w):
            if not opaque[y][x]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not opaque[ny][nx]:
                    border.append((x, y))
                    break
    for x, y in border:
        px[x, y] = outline_color


def draw_soft_shadow(img, ellipses):
    """Draw stepped opaque contact shadow from outer/lighter to inner/darker."""
    shades = [PAL["pavement"][1], PAL["pavement"][0], PAL["ink"][0]]
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            best = -1
            for cx, cy, rx, ry in ellipses:
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
                if d <= 0.36:
                    best = max(best, 2)
                elif d <= 0.68:
                    best = max(best, 1)
                elif d <= 1.0:
                    best = max(best, 0)
            if best >= 0:
                px[x, y] = shades[best]


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx, cy = ax + t * vx, ay + t * vy
    return math.hypot(px - cx, py - cy), t


# ---------------------------------------------------------------------------
# Sprite 1: fa-moonbeam-umbrella (32x32)
# ---------------------------------------------------------------------------
def build_moonbeam_umbrella():
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    draw_soft_shadow(canvas, [(15.5, 28.2, 10.2, 2.3)])

    # 2. Low silver ring stand (back shoulder arc)
    back_ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(21, 27):
        for x in range(5, 26):
            dx = (x + 0.5 - 15.5) / 9.2
            dy = (y + 0.5 - 24.8) / 3.0
            r2 = dx * dx + dy * dy
            if 0.45 <= r2 <= 1.0 and y <= 25:
                c = PAL["steel"][4] if x < 15 else PAL["steel"][2]
                put_px(back_ring, x, y, c)
    apply_inner_outline(back_ring, PAL["steel"][0])
    composite(canvas, back_ring)

    # 3. Upturned indigo umbrella canopy + glowing moonbeam bowl
    canopy = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx, cy_rim = 15.5, 13.8
    rx_rim, ry_rim = 13.0, 5.7

    def front_rim_y(xf):
        u = max(-1.0, min(1.0, (xf - cx) / rx_rim))
        theta = math.acos(u)  # 0 (right) .. pi (left)
        base_y = cy_rim + ry_rim * math.sin(theta)
        scallop = 1.85 * (math.sin(4.0 * theta) ** 2)
        return base_y - scallop

    def back_rim_y(xf):
        u = max(-1.0, min(1.0, (xf - cx) / rx_rim))
        theta = math.acos(u)  # 0 .. pi
        base_y = cy_rim - (ry_rim - 0.6) * math.sin(theta)
        scallop = 1.05 * (math.sin(4.0 * theta) ** 2)
        return base_y + scallop

    def bottom_bowl_y(xf):
        u = max(-1.0, min(1.0, (xf - cx) / rx_rim))
        # Rounded upturned canopy dome sitting inside the silver ring
        return 14.0 + 12.6 * (math.sqrt(max(0.0, 1.0 - 0.88 * u * u)))

    # Fill interior bright moonbeam bowl (top plane ~40% of sprite height)
    hub_x, hub_y = 15.5, 15.6
    rib_angles = [k * (math.pi / 4.0) for k in range(8)]
    rib_tips = []
    for ang in rib_angles:
        tx = cx + rx_rim * math.cos(ang)
        ty = cy_rim + (ry_rim if math.sin(ang) >= 0 else (ry_rim - 0.6)) * math.sin(ang)
        rib_tips.append((tx, ty))

    for x in range(2, 30):
        xf = x + 0.5
        if abs(xf - cx) > rx_rim:
            continue
        yb = back_rim_y(xf)
        yf = front_rim_y(xf)
        ybot = bottom_bowl_y(xf)

        for y in range(6, 28):
            yf_px = y + 0.5
            # Interior bowl visible above the tipping front scalloped rim
            if yb <= yf_px <= yf:
                # Radial normalized distance from moonbeam hub to rim
                vx, vy = xf - hub_x, (yf_px - hub_y) * 1.85
                rn = math.hypot(vx, vy) / 12.2
                # Concave bowl shading: bright glowing center + top-left light catching inner right wall
                concavity_bias = -0.07 * ((xf - cx) / rx_rim)
                d = max(0.0, rn + concavity_bias)
                if d < 0.24:
                    col = PAL["white"][6]
                elif d < 0.38:
                    col = PAL["cream"][5]
                elif d < 0.54:
                    col = PAL["coolwhite"][5]
                elif d < 0.70:
                    col = PAL["blue"][5]
                elif d < 0.85:
                    col = PAL["blue"][4]
                elif d < 0.94:
                    col = PAL["blue"][3]
                else:
                    col = PAL["navy"][3]

                # Delicate inner umbrella ribs radiating from hub
                for tx, ty in rib_tips:
                    dist_r, t_seg = dist_to_segment(xf, yf_px, hub_x, hub_y, tx, ty)
                    if dist_r < 0.46 and t_seg > 0.22:
                        if d < 0.48:
                            col = PAL["coolwhite"][3]
                        elif d < 0.78:
                            col = PAL["blue"][3]
                        else:
                            col = PAL["navy"][2]
                        break
                put_px(canopy, x, y, col)

            # Exterior front face of upturned indigo canopy
            elif yf < yf_px <= ybot:
                # 4 visible front gores split at rib x positions ~ 6.3, 15.5, 24.7
                t_vert = (yf_px - yf) / max(1.0, ybot - yf)
                # Ribs converge toward bottom crown center (15.5, 27.5)
                gore_u = (xf - cx) / max(0.35, 1.0 - 0.58 * t_vert)
                if gore_u < -6.4:
                    # Far-left gore (facing top-left light)
                    col = PAL["navy"][5] if t_vert < 0.45 else PAL["navy"][4]
                elif gore_u < 0.0:
                    # Front-left gore
                    col = PAL["navy"][4] if (gore_u < -3.2 and t_vert < 0.55) else PAL["navy"][3]
                elif gore_u < 6.4:
                    # Front-right gore
                    col = PAL["navy"][3] if (gore_u < 2.2 and t_vert < 0.4) else PAL["navy"][2]
                else:
                    # Far-right gore (shadowed)
                    col = PAL["navy"][1]

                # Deepen bottom curvature tucked into silver stand
                if t_vert > 0.82:
                    col = PAL["navy"][1] if xf >= cx else PAL["navy"][2]

                # Curved exterior rib seams
                for seam_g in (-6.4, 0.0, 6.4):
                    if abs(gore_u - seam_g) < 0.65:
                        col = PAL["navy"][5] if seam_g <= 0.0 else PAL["navy"][3]
                put_px(canopy, x, y, col)

    apply_inner_outline(canopy, PAL["navy"][0])

    # Crisp scalloped front rim piping so the tipping rim pops against the bright bowl
    for x in range(3, 29):
        xf = x + 0.5
        ry_f = int(round(front_rim_y(xf)))
        if 7 <= ry_f <= 21:
            rim_hi = PAL["blue"][5] if x < 14 else (PAL["navy"][5] if x < 21 else PAL["navy"][4])
            put_px(canopy, x, ry_f, rim_hi)
            if ry_f + 1 < 26:
                under = PAL["navy"][2] if x < 15 else PAL["navy"][0]
                put_px(canopy, x, ry_f + 1, under)

    # Small silver rib-tip beads along the scalloped rim points
    front_beads = [(3, 14), (6, 18), (15, 20), (16, 20), (25, 18), (28, 14)]
    for bx, by in front_beads:
        put_px(canopy, bx, by, PAL["coolwhite"][5] if bx <= 16 else PAL["steel"][4])

    composite(canvas, canopy)

    # 4. Low silver ring stand (front collar + tiny feet wrapping the canopy base)
    front_ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(23, 30):
        for x in range(6, 25):
            xf, yf_px = x + 0.5, y + 0.5
            u = (xf - 15.5) / 9.2
            if abs(u) > 1.0:
                continue
            arc_top = 24.1 + 1.6 * math.sqrt(max(0.0, 1.0 - u * u))
            arc_bot = arc_top + 3.1
            if arc_top <= yf_px <= arc_bot:
                row_t = (yf_px - arc_top) / 3.1
                if u < -0.35:
                    col = PAL["coolwhite"][5] if row_t < 0.42 else PAL["steel"][5]
                elif u < 0.22:
                    col = PAL["steel"][6] if row_t < 0.38 else PAL["steel"][4]
                elif u < 0.65:
                    col = PAL["steel"][4] if row_t < 0.38 else PAL["steel"][2]
                else:
                    col = PAL["steel"][2] if row_t < 0.4 else PAL["steel"][1]
                put_px(front_ring, x, y, col)

    # Small sculpted ring feet on left and right
    for fx, fy, shade in ((8, 28, 4), (9, 28, 5), (22, 28, 2), (23, 28, 1)):
        put_px(front_ring, fx, fy, PAL["steel"][shade])

    apply_inner_outline(front_ring, PAL["steel"][0])
    # Restore specular rim highlight just inside top-left edge of silver ring
    for x in range(8, 15):
        y_hi = int(round(24.6 + 1.4 * math.sqrt(max(0.0, 1.0 - ((x + 0.5 - 15.5) / 9.2) ** 2))))
        put_px(front_ring, x, y_hi, PAL["coolwhite"][5] if x < 12 else PAL["steel"][6])
    composite(canvas, front_ring)

    # 5. Silver hub collar + wooden J-hooked handle rising from the bright bowl
    ferrule = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(14, 17):
        for x in range(13, 18):
            if y == 16 and (x == 13 or x == 17):
                continue
            c = PAL["steel"][6] if x == 14 else (PAL["steel"][4] if x == 15 else PAL["steel"][2])
            put_px(ferrule, x, y, c)
    apply_inner_outline(ferrule, PAL["steel"][0])
    put_px(ferrule, 14, 15, PAL["coolwhite"][5])
    put_px(ferrule, 15, 15, PAL["steel"][5])
    composite(canvas, ferrule)

    handle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Vertical shaft x=14..16, y=5..15 + curved crook arch centered at (18.5, 5.2), R=3.3
    hook_pts = []
    for sy in range(15, 4, -1):
        hook_pts.append((15.2, float(sy)))
    for step in range(25):
        ang = math.pi + (step / 24.0) * (math.pi * 1.12)  # pi -> 2.12*pi
        hx = 18.5 + 3.3 * math.cos(ang)
        hy = 5.2 + 3.2 * math.sin(ang)
        hook_pts.append((hx, hy))

    for y in range(1, 16):
        for x in range(13, 24):
            xf, yf_px = x + 0.5, y + 0.5
            min_d = 99.0
            nearest = (15.2, yf_px)
            for i in range(len(hook_pts) - 1):
                ax, ay = hook_pts[i]
                bx, by = hook_pts[i + 1]
                d, t = dist_to_segment(xf, yf_px, ax, ay, bx, by)
                if d < min_d:
                    min_d = d
                    nearest = (ax + t * (bx - ax), ay + t * (by - ay))
            if min_d <= 1.62:
                nx = xf - nearest[0]
                ny = yf_px - nearest[1]
                light = -0.72 * nx - 0.68 * ny
                if light > 0.35:
                    col = PAL["cedar"][6]
                elif light > -0.05:
                    col = PAL["cedar"][4]
                elif light > -0.45:
                    col = PAL["wood"][4]
                else:
                    col = PAL["wood"][2]
                put_px(handle, x, y, col)

    apply_inner_outline(handle, PAL["wood"][0])
    # Ensure unbroken warm highlight down shaft & top of crook
    for sy in range(5, 15):
        put_px(handle, 15, sy, PAL["cedar"][5] if sy < 10 else PAL["wood"][5])
    for hx, hy in ((16, 3), (17, 2), (18, 2), (19, 2), (20, 3), (21, 4)):
        put_px(handle, hx, hy, PAL["cedar"][6] if hx <= 19 else PAL["cedar"][4])
    composite(canvas, handle)

    return canvas


# ---------------------------------------------------------------------------
# Sprite 2: fa-seven-league-boot-bath (48x32)
# ---------------------------------------------------------------------------
def build_seven_league_boot_bath():
    w, h = 48, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under flat heel, arch, and curled-toe forefoot
    draw_soft_shadow(
        canvas,
        [
            (12.5, 28.5, 8.8, 2.2),
            (21.5, 28.4, 5.5, 1.6),
            (31.5, 28.5, 10.8, 2.2),
        ],
    )

    # 2. Stacked flat heel & curved forefoot leather sole (3/4 footprint)
    sole_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for x in range(5, 41):
        xf = x + 0.5
        if xf <= 18.5:
            # Heel block standing flat with 3/4 elliptical bottom curve
            u = (xf - 12.0) / 7.0
            y_top = 23.0
            y_bot = 27.6 + 1.3 * math.sqrt(max(0.0, 1.0 - u * u))
        elif xf <= 23.5:
            # Raised boot arch bridge
            y_top = 23.5
            y_bot = 26.5
        else:
            # Flat forefoot sole curving up into toe base on right
            u = (xf - 31.0) / 9.5
            y_top = 23.5 if xf < 36.0 else 23.5 - 0.8 * (xf - 36.0)
            y_bot = 27.6 + 1.3 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
            if xf > 36.5:
                y_bot -= 0.75 * (xf - 36.5)

        for y in range(22, 30):
            yf = y + 0.5
            if y_top <= yf <= y_bot:
                if 18.5 < xf <= 23.5:
                    col = PAL["darkwood"][1]
                elif yf < y_top + 1.3:
                    col = PAL["wood"][4] if xf < 33 else PAL["wood"][3]
                elif int(y) == 26:
                    col = PAL["darkwood"][2]
                else:
                    col = PAL["darkwood"][4] if (xf < 12 or (24 < xf < 31)) else PAL["darkwood"][2]
                put_px(sole_layer, x, y, col)

    apply_inner_outline(sole_layer, PAL["darkwood"][0])
    composite(canvas, sole_layer)

    # 3. Giant green boot shaft, 3/4 top-lit vamp, and curled seven-league toe
    boot = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Spine points (x, y, rx, ry) defining shaft + plump vamp + upturned spiral curl
    spine = [
        (16.5, 11.0, 10.2, 4.5),
        (16.0, 15.5, 9.8, 4.8),
        (15.5, 20.5, 9.8, 4.8),
        (15.0, 23.5, 9.5, 3.6),
        (22.5, 21.2, 7.6, 4.8),
        (28.5, 21.5, 6.8, 4.6),
        (34.0, 21.6, 5.6, 4.3),
        (38.5, 20.0, 4.3, 3.8),
        (41.5, 16.8, 3.3, 3.2),
        (41.6, 13.0, 2.7, 2.5),
        (39.0, 10.8, 2.3, 2.1),
        (36.4, 12.2, 2.0, 1.9),
        (37.2, 14.4, 1.7, 1.6),
    ]

    for y in range(8, 27):
        for x in range(5, 46):
            xf, yf = x + 0.5, y + 0.5
            best_val = 99.0
            best_nx, best_ny = 0.0, -1.0
            best_idx = 0
            # Evaluate shaft vertical segment (0..3) and foot/curl chain (3..12)
            chains = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12)]
            for i0, i1 in chains:
                ax, ay, arx, ary = spine[i0]
                bx, by, brx, bry = spine[i1]
                # Interpolate along segment
                _, t = dist_to_segment(xf, yf, ax, ay, bx, by)
                cx_s = ax + t * (bx - ax)
                cy_s = ay + t * (by - ay)
                rx_s = arx + t * (brx - arx)
                ry_s = ary + t * (bry - ary)
                dx = (xf - cx_s) / rx_s
                dy = (yf - cy_s) / ry_s
                val = math.hypot(dx, dy)
                if val < best_val:
                    best_val = val
                    best_nx, best_ny = dx, dy
                    best_idx = i0 + t

            if best_val <= 1.0:
                # Top-left lighting emphasizing top plane of vamp & top ridge of curled toe
                light = -0.52 * best_nx - 0.82 * best_ny
                if best_idx >= 4.0 and best_ny < -0.25:
                    light += 0.22  # Strong top-plane read on vamp & curl
                if light > 0.62:
                    col = PAL["green"][5]
                elif light > 0.22:
                    col = PAL["green"][4]
                elif light > -0.18:
                    col = PAL["green"][3]
                elif light > -0.55:
                    col = PAL["green"][2]
                else:
                    col = PAL["green"][1]

                # Subtle stitched heel-counter & vamp leather seam
                if abs((xf - 13.0) ** 2 + (yf - 24.5) ** 2 - 38.0) < 4.8 and yf > 18.5 and xf < 20.5:
                    col = PAL["green"][1]
                put_px(boot, x, y, col)

    apply_inner_outline(boot, PAL["green"][0])
    # Spiral inner crease so the curled seven-league toe reads crisply at 1x
    for cx_p, cy_p in ((38, 14), (39, 14), (39, 13), (38, 12)):
        put_px(boot, cx_p, cy_p, PAL["green"][0])
    for hx_p, hy_p in ((38, 10), (39, 10), (40, 10), (28, 18), (29, 18), (30, 18), (31, 18)):
        put_px(boot, hx_p, hy_p, PAL["green"][5])

    composite(canvas, boot)

    # 4. Broad rolled ankle cuff + clear water-filled bath opening (top plane!)
    cuff = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ocx, ocy = 16.5, 8.2
    orx, ory = 12.2, 5.6
    for y in range(2, 16):
        for x in range(4, 30):
            xf, yf = x + 0.5, y + 0.5
            dx = (xf - ocx) / orx
            # Front overhang of rolled collar droops slightly lower on front face
            eff_ory = ory + (1.1 if yf > ocy else 0.0)
            dy = (yf - ocy) / eff_ory
            r = math.hypot(dx, dy)
            if r <= 1.0:
                light = -0.55 * dx - 0.75 * dy
                if yf > ocy + 3.8:
                    # Underside lip of rolled leather cuff
                    col = PAL["green"][2] if dx < 0.2 else PAL["green"][1]
                elif light > 0.48:
                    col = PAL["green"][5]
                elif light > 0.05:
                    col = PAL["green"][4]
                elif light > -0.38:
                    col = PAL["green"][3]
                else:
                    col = PAL["green"][2]
                put_px(cuff, x, y, col)

    apply_inner_outline(cuff, PAL["green"][0])

    # Carve & shade the broad water-filled opening inside the rolled cuff
    wcx, wcy = 16.5, 8.2
    wrx, wry = 9.6, 3.8
    for y in range(4, 13):
        for x in range(6, 27):
            xf, yf = x + 0.5, y + 0.5
            dx = (xf - wcx) / wrx
            dy = (yf - wcy) / wry
            r = math.hypot(dx, dy)
            if r <= 1.04:
                if r > 0.90:
                    # Inner rim shadow separating leather cuff from bath water
                    col = PAL["green"][0] if dy < 0 else PAL["green"][1]
                elif yf < wcy - 2.3:
                    # Inner back-left boot wall just above water surface
                    col = PAL["green"][1] if dx > 0 else PAL["green"][0]
                else:
                    # Sparkling bath water shaded deeper top-left to bright caustic bottom-right
                    w_val = 0.45 * dx + 0.65 * dy + 0.35 * (1.0 - r)
                    if w_val < -0.18:
                        col = PAL["glass"][1]
                    elif w_val < 0.08:
                        col = PAL["glass"][2]
                    elif w_val < 0.32:
                        col = PAL["glass"][3]
                    elif w_val < 0.54:
                        col = PAL["glass"][4]
                    else:
                        col = PAL["glass"][5]
                put_px(cuff, x, y, col)

    # Crisp water surface ripples & bright bath droplets
    for rx_p in range(11, 17):
        put_px(cuff, rx_p, 7, PAL["glass"][6] if rx_p < 15 else PAL["white"][6])
    for rx_p in range(16, 22):
        put_px(cuff, rx_p, 9, PAL["glass"][6] if rx_p > 17 else PAL["white"][6])
    put_px(cuff, 10, 9, PAL["glass"][5])
    put_px(cuff, 23, 8, PAL["white"][6])

    composite(canvas, cuff)

    # 5. Dark leather strap & chunky brass buckle across the front instep
    strap = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for x in range(11, 31):
        xf = x + 0.5
        # Curves gently across the front 3/4 cylinder of the ankle/instep
        u = (xf - 20.5) / 10.5
        yc = 17.6 + 1.3 * math.sqrt(max(0.0, 1.0 - u * u))
        for y in range(15, 22):
            yf = y + 0.5
            if abs(yf - yc) <= 1.55:
                c = PAL["wood"][4] if x < 19 else (PAL["darkwood"][4] if x < 26 else PAL["darkwood"][2])
                put_px(strap, x, y, c)
    apply_inner_outline(strap, PAL["darkwood"][0])
    composite(canvas, strap)

    # Chunky brass buckle right across the front (x=18..27, y=15..21)
    buckle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(15, 22):
        for x in range(18, 28):
            # Rounded corner chamfer
            if (x in (18, 27)) and (y in (15, 21)):
                continue
            # Center window showing dark strap inside the brass frame
            if 21 <= x <= 24 and 17 <= y <= 19:
                continue
            if y <= 16 or x <= 20:
                c = PAL["yellow"][5] if (x <= 21 and y <= 17) else PAL["yellow"][4]
            elif y >= 20 or x >= 26:
                c = PAL["yellow"][1] if (x >= 26 and y >= 20) else PAL["yellow"][2]
            else:
                c = PAL["yellow"][3]
            put_px(buckle, x, y, c)

    apply_inner_outline(buckle, PAL["yellow"][0])
    # Restore rich gleaming brass frame thickness inside the 1px dark brass outline
    for bx in range(20, 26):
        put_px(buckle, bx, 16, PAL["yellow"][5] if bx <= 22 else PAL["yellow"][4])
        put_px(buckle, bx, 20, PAL["yellow"][3] if bx <= 22 else PAL["yellow"][2])
    for by in range(16, 21):
        put_px(buckle, 19, by, PAL["yellow"][5] if by <= 18 else PAL["yellow"][4])
        put_px(buckle, 26, by, PAL["yellow"][3] if by <= 17 else PAL["yellow"][2])
    # Brass buckle prong crossing horizontally
    put_px(buckle, 20, 18, PAL["yellow"][5])
    put_px(buckle, 21, 18, PAL["yellow"][5])
    put_px(buckle, 22, 18, PAL["yellow"][4])
    put_px(buckle, 23, 18, PAL["yellow"][0])

    composite(canvas, buckle)
    return canvas


# ---------------------------------------------------------------------------
# Sprite 3: fa-starlight-post-horn (32x32)
# ---------------------------------------------------------------------------
def build_starlight_post_horn():
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the midnight-blue stand
    draw_soft_shadow(canvas, [(13.5, 28.5, 8.8, 2.1)])

    # 2. Midnight-blue forked stand: 3/4 elliptical pedestal + Y-fork back/base
    stand_base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pcx, pcy_top = 13.5, 25.4
    prx, pry = 7.6, 2.2
    for y in range(22, 30):
        for x in range(5, 22):
            xf, yf = x + 0.5, y + 0.5
            d_top = ((xf - pcx) / prx) ** 2 + ((yf - pcy_top) / pry) ** 2
            d_bot = ((xf - pcx) / (prx + 0.3)) ** 2 + ((yf - (pcy_top + 1.8)) / (pry + 0.2)) ** 2
            if d_top <= 1.0:
                # Clearly visible 3/4 top plane of pedestal
                light = -0.55 * ((xf - pcx) / prx) - 0.55 * ((yf - pcy_top) / pry)
                if light > 0.35:
                    col = PAL["navy"][5]
                elif light > -0.15:
                    col = PAL["navy"][4]
                else:
                    col = PAL["navy"][3]
                put_px(stand_base, x, y, col)
            elif yf > pcy_top and d_bot <= 1.0:
                # Front cylindrical depth of pedestal
                u = (xf - pcx) / prx
                col = PAL["navy"][3] if u < -0.3 else (PAL["navy"][2] if u < 0.35 else PAL["navy"][1])
                put_px(stand_base, x, y, col)

    # Stem + Y-fork arms (left prong x=6..9, right prong x=16..19, U-saddle y=20..24)
    fork_segs = [
        (13.2, 25.2, 13.2, 22.0, 1.8),
        (13.2, 22.2, 9.2, 20.2, 1.6),
        (9.2, 20.2, 7.2, 16.2, 1.5),
        (13.2, 22.2, 16.5, 20.4, 1.6),
        (16.5, 20.4, 17.8, 17.2, 1.5),
    ]
    for y in range(14, 27):
        for x in range(5, 21):
            xf, yf = x + 0.5, y + 0.5
            # Keep open horn loop interior (x=8..15, y=10..17) 100% clear
            if 8 <= x <= 15 and y <= 17:
                continue
            for ax, ay, bx, by, rad in fork_segs:
                d, t = dist_to_segment(xf, yf, ax, ay, bx, by)
                if d <= rad:
                    cx_s = ax + t * (bx - ax)
                    cy_s = ay + t * (by - ay)
                    nx = (xf - cx_s) / rad
                    ny = (yf - cy_s) / rad
                    light = -0.6 * nx - 0.7 * ny
                    if light > 0.35:
                        col = PAL["navy"][5]
                    elif light > -0.1:
                        col = PAL["navy"][4]
                    elif light > -0.5:
                        col = PAL["navy"][3]
                    else:
                        col = PAL["navy"][2]
                    put_px(stand_base, x, y, col)
                    break

    apply_inner_outline(stand_base, PAL["navy"][0])
    # Top bevel gleams on pedestal & left fork tip
    put_px(stand_base, 7, 16, PAL["navy"][5])
    put_px(stand_base, 8, 25, PAL["navy"][5])
    put_px(stand_base, 9, 24, PAL["navy"][5])
    composite(canvas, stand_base)

    # 3. Thick gold post horn: mouthpiece leadpipe + open loop framing empty space
    horn_loop = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lcx, lcy = 12.0, 13.5
    lrx, lry = 6.3, 5.4
    tube_r = 2.05

    # Leadpipe extending upper-left from loop to turned mouthpiece at (1..4, 3..6)
    lead_segs = [
        (2.2, 4.2, 7.5, 7.2, 1.6),
        (1.8, 3.8, 2.8, 4.8, 2.1),  # Flared mouthpiece cup
    ]
    for y in range(2, 11):
        for x in range(1, 10):
            xf, yf = x + 0.5, y + 0.5
            for ax, ay, bx, by, rad in lead_segs:
                d, t = dist_to_segment(xf, yf, ax, ay, bx, by)
                if d <= rad:
                    cx_s = ax + t * (bx - ax)
                    cy_s = ay + t * (by - ay)
                    light = -0.6 * ((xf - cx_s) / rad) - 0.75 * ((yf - cy_s) / rad)
                    col = PAL["yellow"][5] if light > 0.3 else (PAL["yellow"][4] if light > -0.15 else PAL["yellow"][2])
                    put_px(horn_loop, x, y, col)

    # Thick circular/3/4 elliptical gold coil with clean central hole
    ring_pts = []
    for i in range(49):
        ang = (i / 48.0) * (2.0 * math.pi)
        ring_pts.append((lcx + lrx * math.cos(ang), lcy + lry * math.sin(ang)))

    # Flaring bell neck emerging from upper-right of coil toward star bell
    neck_segs = [
        (14.5, 7.2, 18.5, 9.2, 2.2, 3.2),
        (18.5, 9.2, 22.2, 11.2, 3.2, 4.5),
    ]

    for y in range(4, 23):
        for x in range(3, 25):
            xf, yf = x + 0.5, y + 0.5
            min_d = 99.0
            near_x, near_y = xf, yf
            eff_r = tube_r
            for i in range(len(ring_pts) - 1):
                ax, ay = ring_pts[i]
                bx, by = ring_pts[i + 1]
                d, t = dist_to_segment(xf, yf, ax, ay, bx, by)
                if d < min_d:
                    min_d = d
                    near_x = ax + t * (bx - ax)
                    near_y = ay + t * (by - ay)
                    eff_r = tube_r

            for ax, ay, bx, by, r0, r1 in neck_segs:
                d, t = dist_to_segment(xf, yf, ax, ay, bx, by)
                rad = r0 + t * (r1 - r0)
                if d / rad < min_d / eff_r:
                    min_d = d
                    near_x = ax + t * (bx - ax)
                    near_y = ay + t * (by - ay)
                    eff_r = rad

            if min_d <= eff_r:
                nx = (xf - near_x) / eff_r
                ny = (yf - near_y) / eff_r
                light = -0.58 * nx - 0.80 * ny
                if light > 0.45:
                    col = PAL["yellow"][5]
                elif light > 0.08:
                    col = PAL["yellow"][4]
                elif light > -0.28:
                    col = PAL["yellow"][3]
                elif light > -0.62:
                    col = PAL["yellow"][2]
                else:
                    col = PAL["orange"][2]
                put_px(horn_loop, x, y, col)

    # Guarantee large unobstructed open loop window (alpha = 0) framing empty space
    for y in range(10, 17):
        for x in range(8, 16):
            dx = (x + 0.5 - lcx) / 3.9
            dy = (y + 0.5 - lcy) / 3.1
            if dx * dx + dy * dy <= 1.0:
                horn_loop.putpixel((x, y), (0, 0, 0, 0))

    apply_inner_outline(horn_loop, PAL["yellow"][0])

    # Decorative midnight-blue cord bindings on the post horn loop
    for bx, by, sh in ((7, 7, 4), (7, 8, 3), (8, 8, 2), (15, 7, 5), (15, 8, 4), (15, 9, 2)):
        put_px(horn_loop, bx, by, PAL["navy"][sh])

    composite(canvas, horn_loop)

    # Front-right midnight-blue fork tip cradling in front of the lower gold coil
    front_prong = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(17, 23):
        for x in range(15, 19):
            d, _ = dist_to_segment(x + 0.5, y + 0.5, 15.2, 21.8, 17.5, 17.6)
            if d <= 1.45:
                c = PAL["navy"][5] if y <= 18 else (PAL["navy"][4] if x <= 16 else PAL["navy"][2])
                put_px(front_prong, x, y, c)
    apply_inner_outline(front_prong, PAL["navy"][0])
    put_px(front_prong, 17, 18, PAL["navy"][5])
    put_px(front_prong, 16, 19, PAL["navy"][4])
    composite(canvas, front_prong)

    # 4. Flared bell cut into five crisp star points (facing 3/4 toward viewer)
    star_bell = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    star_poly = [
        (24, 4),   # Point 1: Top
        (26, 8),
        (30, 10),  # Point 2: Upper-Right
        (27, 13),
        (29, 18),  # Point 3: Lower-Right
        (24, 16),
        (19, 18),  # Point 4: Lower-Left
        (21, 13),
        (18, 10),  # Point 5: Upper-Left
        (22, 8),
    ]
    draw_star = ImageDraw.Draw(star_bell)
    draw_star.polygon(star_poly, fill=PAL["yellow"][3])

    scx, scy = 24.0, 12.2
    sp = star_bell.load()
    for y in range(4, 20):
        for x in range(17, 31):
            if sp[x, y][3] != 255:
                continue
            xf, yf = x + 0.5, y + 0.5
            dx = xf - scx
            dy = yf - scy
            r = math.hypot(dx, dy)
            if r < 1.5:
                # Deep recessed bore of the bell
                sp[x, y] = PAL["yellow"][0]
            elif r < 2.7:
                sp[x, y] = PAL["yellow"][1] if (dx + dy) < 0 else PAL["orange"][1]
            elif r < 3.9:
                sp[x, y] = PAL["orange"][3] if (dx + dy) > 0 else PAL["yellow"][2]
            else:
                # Flared star petals catching top-left light
                light = -0.6 * (dx / max(1.0, r)) - 0.75 * (dy / max(1.0, r))
                if light > 0.32:
                    sp[x, y] = PAL["yellow"][5]
                elif light > -0.15:
                    sp[x, y] = PAL["yellow"][4]
                else:
                    sp[x, y] = PAL["yellow"][3]

    apply_inner_outline(star_bell, PAL["yellow"][0])

    # Crisp golden ridges & starlight glints inside each of the 5 star points
    star_highlights = [
        (24, 5, PAL["yellow"][5]),
        (24, 6, PAL["white"][6]),
        (24, 7, PAL["yellow"][5]),
        (29, 10, PAL["yellow"][4]),
        (28, 10, PAL["yellow"][5]),
        (28, 11, PAL["yellow"][4]),
        (28, 17, PAL["yellow"][3]),
        (27, 16, PAL["yellow"][4]),
        (20, 17, PAL["yellow"][4]),
        (21, 16, PAL["yellow"][4]),
        (19, 10, PAL["yellow"][5]),
        (20, 10, PAL["yellow"][5]),
        (20, 11, PAL["yellow"][4]),
        (23, 11, PAL["cream"][6]),
    ]
    for hx, hy, hc in star_highlights:
        put_px(star_bell, hx, hy, hc)

    composite(canvas, star_bell)
    return canvas


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-moonbeam-umbrella", (32, 32), build_moonbeam_umbrella()),
        ("fa-seven-league-boot-bath", (48, 32), build_seven_league_boot_bath()),
        ("fa-starlight-post-horn", (32, 32), build_starlight_post_horn()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()