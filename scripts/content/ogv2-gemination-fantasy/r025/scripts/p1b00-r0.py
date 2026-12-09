import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tilted_froth_flask():
    """32x32: Broad triangular flask resting on its side, 3 lobes of mint-green foam spilling from open neck."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    glass = PAL["glass"]
    teal = PAL["teal"]
    green = PAL["green"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under tilted flask and the three foam lobes
    fill_ellipse(img, 22.5, 23.8, 6.8, 1.8, pave[1])
    fill_ellipse(img, 22.5, 23.4, 5.4, 1.2, pave[0])

    fill_ellipse(img, 5.5, 22.8, 4.2, 1.5, pave[1])
    fill_ellipse(img, 15.6, 27.6, 4.3, 1.6, pave[1])
    fill_ellipse(img, 15.6, 27.2, 3.3, 1.1, pave[0])
    fill_ellipse(img, 8.6, 28.8, 4.8, 1.6, pave[1])
    fill_ellipse(img, 8.6, 28.3, 3.7, 1.1, pave[0])

    # 2. Build 3D conical flask mask in 3/4 view (resting on its side, tapering forward-left to open neck)
    # Cone axis from neck junction (12.8, 17.0) to wide circular base center (25.0, 13.0)
    ax_x0, ax_y0 = 12.8, 17.0
    ax_dx, ax_dy = 12.2, -4.0
    ax_len = math.hypot(ax_dx, ax_dy)
    ux, uy = ax_dx / ax_len, ax_dy / ax_len
    px_v, py_v = -uy, ux  # points down-right perpendicular to axis

    cone_mask = [[False] * w for _ in range(h)]
    neck_mask = [[False] * w for _ in range(h)]
    lip_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            # Union of 3/4 cross-sectional ellipses along cone frustum s in [0, 1]
            in_cone = False
            for i in range(51):
                s = i / 50.0
                cx = ax_x0 + s * ax_dx
                cy = ax_y0 + s * ax_dy
                r_perp = 3.2 + s * (10.0 - 3.2)
                r_ax = 1.5 + s * (4.1 - 1.5)
                du = (x - cx) * ux + (y - cy) * uy
                dv = (x - cx) * px_v + (y - cy) * py_v
                if (du / r_ax) ** 2 + (dv / r_perp) ** 2 <= 1.0:
                    in_cone = True
                    break
            cone_mask[y][x] = in_cone

            # Short cylindrical neck s in [-0.18, 0.02]
            in_neck = False
            for i in range(11):
                s = -0.18 + (i / 10.0) * 0.20
                cx = ax_x0 + s * ax_dx
                cy = ax_y0 + s * ax_dy
                du = (x - cx) * ux + (y - cy) * uy
                dv = (x - cx) * px_v + (y - cy) * py_v
                if (du / 1.5) ** 2 + (dv / 3.1) ** 2 <= 1.0:
                    in_neck = True
                    break
            neck_mask[y][x] = in_neck

            # Rolled open glass lip ring at s = -0.22
            cx_l = ax_x0 - 0.22 * ax_dx
            cy_l = ax_y0 - 0.22 * ax_dy
            du_l = (x - cx_l) * ux + (y - cy_l) * uy
            dv_l = (x - cx_l) * px_v + (y - cy_l) * py_v
            if (du_l / 1.9) ** 2 + (dv_l / 4.1) ** 2 <= 1.0:
                lip_mask[y][x] = True

    flask_mask = [[cone_mask[y][x] or neck_mask[y][x] or lip_mask[y][x] for x in range(w)] for y in range(h)]

    # Render interior and glass shading of the broad triangular flask
    base_cx, base_cy = ax_x0 + ax_dx, ax_y0 + ax_dy
    for y in range(h):
        for x in range(w):
            if not flask_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not flask_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, glass[0])
                continue

            # Coordinate along cone
            du_rel = (x - ax_x0) * ux + (y - ax_y0) * uy
            dv_rel = (x - ax_x0) * px_v + (y - ax_y0) * py_v
            s_approx = max(0.0, min(1.0, du_rel / ax_len))
            r_local = 3.2 + s_approx * (10.0 - 3.2)
            v_norm = dv_rel / max(1.0, r_local)  # -1 at top-left slope, +1 at bottom ground edge

            # Check distance to 3/4 circular base ellipse on the right
            du_b = (x - base_cx) * ux + (y - base_cy) * uy
            dv_b = (x - base_cx) * px_v + (y - base_cy) * py_v
            base_edist = math.sqrt((du_b / 4.1) ** 2 + (dv_b / 10.0) ** 2)

            # Settled mint-green frothy potion pool along lower belly of tilted flask (3/4 top surface visible!)
            surf_y = 16.7 + 0.12 * (x - 18.0)
            surf_ellipse = ((x - 20.5) / 7.2) ** 2 + ((y - surf_y) / 1.45) ** 2

            if surf_ellipse <= 1.0 and x >= 13:
                # 3/4 top plane of internal mint froth inside the glass
                if surf_ellipse > 0.58:
                    col = teal[5]
                else:
                    col = teal[4]
            elif y > surf_y + 0.6 and x >= 12:
                # Mint liquid seen through front/bottom glass wall
                if v_norm > 0.68 or du_b > 1.8:
                    col = teal[1]
                elif v_norm > 0.35:
                    col = teal[2]
                else:
                    col = teal[3]
            else:
                # Translucent upper glass cone
                if v_norm < -0.52:
                    col = glass[5]
                elif v_norm < -0.05:
                    col = glass[4]
                elif v_norm < 0.45:
                    col = glass[3]
                else:
                    col = glass[2]

                # 3/4 elliptical base rim ridge refraction
                if 0.72 <= base_edist <= 0.94 and du_b < -0.3:
                    col = glass[5] if v_norm < 0.1 else glass[4]
                elif du_b > 1.8:
                    col = glass[2] if v_norm < 0.0 else glass[1]

            # Rolled neck lip ring shading
            if lip_mask[y][x]:
                col = glass[5] if y < 16 else (glass[4] if y < 19 else glass[2])

            put(img, x, y, col)

    # Specular top-left glass reflection along upper conical slope + base shoulder
    spec_pts = [
        (15, 13, glass[6]), (16, 12, glass[6]), (17, 11, cwhite[5]), (18, 10, cwhite[5]),
        (19, 9, cwhite[5]), (20, 8, cwhite[5]), (21, 7, glass[6]), (22, 6, glass[6]),
        (17, 12, glass[6]), (18, 11, glass[6]), (19, 10, glass[6]), (20, 9, glass[5]),
        (24, 5, cwhite[5]), (25, 5, glass[6]), (26, 6, glass[5]),
        # Subtle glassy highlight over lower liquid wall
        (17, 19, teal[4]), (18, 19, teal[4]), (19, 20, teal[4]),
        # Tiny bubbles on internal liquid 3/4 surface
        (16, 16, cwhite[5]), (21, 17, teal[5]), (24, 17, cwhite[5]),
    ]
    for sx, sy, scol in spec_pts:
        if 0 <= sx < w and 0 <= sy < h and flask_mask[sy][sx]:
            put(img, sx, sy, scol)

    # Dark interior opening of tilted neck mouth before foam spills out
    cx_m = ax_x0 - 0.24 * ax_dx
    cy_m = ax_y0 - 0.24 * ax_dy
    for y in range(14, 22):
        for x in range(8, 13):
            du_m = (x - cx_m) * ux + (y - cy_m) * uy
            dv_m = (x - cx_m) * px_v + (y - cy_m) * py_v
            if (du_m / 1.2) ** 2 + (dv_m / 2.6) ** 2 <= 1.0:
                put(img, x, y, teal[1] if y >= 16 else glass[1])

    # 3. Helper to render a plump 3/4 top-down mint-green foam lobe with dark ramp outline
    def draw_foam_lobe(cx, cy, rx, ry, crease_top_right=False, crease_top_left=False):
        lobe_pts = set()
        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Slight flat-bottom squash where foam sits on ground
                eff_ny = ny * (1.12 if ny > 0 else 0.94)
                if nx * nx + eff_ny * eff_ny <= 1.0:
                    lobe_pts.add((x, y))

        for (x, y) in lobe_pts:
            is_border = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + dx, y + dy) not in lobe_pts:
                    is_border = True
                    break
            nx = (x - cx) / rx
            ny = (y - cy) / ry

            if is_border:
                # Outer silhouette gets teal[0]; interior overlap creases get softer teal[1]/teal[2]
                if crease_top_right and nx > 0.15 and ny < 0.1:
                    put(img, x, y, teal[2] if nx < 0.55 else teal[1])
                elif crease_top_left and nx < -0.15 and ny < 0.15:
                    put(img, x, y, teal[2] if nx > -0.55 else teal[1])
                else:
                    put(img, x, y, teal[0])
            else:
                # 3/4 top-down lighting from top-left
                light = -0.55 * nx - 0.75 * ny
                if light > 0.42:
                    col = teal[5]
                elif light > 0.15:
                    col = green[5] if (x + y) % 3 == 0 else teal[5]
                elif light > -0.18:
                    col = teal[4]
                elif light > -0.48:
                    col = teal[3]
                else:
                    col = teal[2]
                put(img, x, y, col)

    # Lobe 1 (left/upper-left lobe on ground)
    draw_foam_lobe(5.3, 19.6, 4.3, 3.4, crease_top_right=True)

    # Emerging froth tongue pouring out of the open flask mouth into the 3 grounded lobes
    draw_foam_lobe(10.4, 19.4, 3.1, 2.5, crease_top_right=True, crease_top_left=True)
    for (fx, fy, fcol) in [
        (9, 17, teal[5]), (10, 17, teal[5]), (11, 17, teal[4]),
        (9, 18, teal[5]), (10, 18, teal[5]), (11, 18, teal[4]),
        (8, 18, teal[4]), (8, 19, teal[4]), (12, 19, teal[3]),
    ]:
        put(img, fx, fy, fcol)

    # Lobe 3 (front-right lobe spilling forward under the neck)
    draw_foam_lobe(15.5, 24.4, 4.3, 3.3, crease_top_left=True)

    # Lobe 2 (front-left lowest lobe overlapping cleanly in front)
    draw_foam_lobe(8.6, 25.0, 4.7, 3.5, crease_top_left=False, crease_top_right=False)
    # Soften just the narrow feed bridge at the very top of Lobe 2 so it flows continuously from the neck stream
    for bx, by, bcol in [
        (8, 21, teal[4]), (9, 21, teal[5]), (10, 21, teal[4]),
        (7, 22, teal[5]), (8, 22, teal[5]), (9, 22, teal[5]), (10, 22, teal[4]),
    ]:
        put(img, bx, by, bcol)

    # Re-draw the upper-left arch of the open glass lip ring OVER the emerging froth so foam exits INSIDE neck
    for (lx, ly, lcol) in [
        (8, 15, glass[0]), (8, 16, glass[0]),
        (9, 13, glass[0]), (9, 14, glass[6]), (9, 15, cwhite[5]), (9, 16, glass[5]),
        (10, 13, glass[0]), (10, 14, glass[6]), (10, 15, glass[4]),
        (11, 13, glass[0]), (11, 14, glass[5]),
    ]:
        put(img, lx, ly, lcol)

    # Specular bubble glints and tiny foam dimples across the three lobes
    bubbles = [
        # Lobe 1 bubbles
        (3, 18, cwhite[5]), (4, 18, white[6]), (4, 19, cwhite[5]), (6, 19, teal[3]),
        # Stream bubble
        (10, 18, white[6]),
        # Lobe 2 bubbles
        (6, 23, cwhite[5]), (7, 23, white[6]), (7, 24, cwhite[5]), (9, 24, teal[3]), (10, 25, cwhite[5]),
        # Lobe 3 bubbles
        (14, 23, white[6]), (15, 23, cwhite[5]), (17, 24, teal[3]), (16, 25, teal[5]),
    ]
    for bx, by, bcol in bubbles:
        put(img, bx, by, bcol)

    return img


def draw_cinnamon_bark_bundle():
    """32x16: Flax band cinches 3 thick rolls of cinnamon bark, rusty spiral ends forward, 1 curled lip above."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    brick = PAL["brick"]
    fwood = PAL["floorwood"]
    cha = PAL["cha"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    pave = PAL["pavement"]

    # 1. Grounded contact shadow (y=15 under front spiral ends, stepping up along receding right side)
    for x in range(3, 25):
        put(img, x, 15, pave[0] if 5 <= x <= 22 else pave[1])
    for sx, sy, sc in [
        (25, 14, pave[0]), (26, 14, pave[1]), (26, 13, pave[0]), (27, 13, pave[1]),
        (27, 12, pave[0]), (28, 12, pave[1]), (29, 11, pave[1]),
    ]:
        put(img, sx, sy, sc)

    # 2. Helper to draw a 3/4 receding bark cylinder from front cap (x0, y0, 9x8) back-right by (+6, -3)
    def draw_bark_cylinder(x0, y0, shade_bias=0):
        # Collect cylinder union for steps k = 6 down to 1
        pts = {}
        for k in range(6, 0, -1):
            dx = k
            dy = -(k // 2)
            cx = x0 + 4.0 + dx
            cy = y0 + 3.5 + dy
            for y in range(max(0, int(cy - 5)), min(h, int(cy + 5))):
                for x in range(max(0, int(cx - 5)), min(w, int(cx + 5))):
                    nx = (x - cx) / 4.3
                    ny = (y - cy) / 3.8
                    if nx * nx + ny * ny <= 1.0:
                        pts[(x, y)] = (nx, ny, k)

        for (x, y), (nx, ny, k) in pts.items():
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + ox, y + oy) not in pts:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, brick[0])
            else:
                # Cylindrical top-left lighting + woody bark grain along receding direction
                grain = ((x - 2 * y) % 4 == 0)
                val = -0.45 * nx - 0.85 * ny - 0.15 * shade_bias
                if val > 0.48:
                    col = brick[6] if not grain else fwood[4]
                elif val > 0.18:
                    col = brick[5] if not grain else fwood[3]
                elif val > -0.15:
                    col = brick[4] if not grain else fwood[2]
                elif val > -0.45:
                    col = brick[3]
                else:
                    col = brick[2] if val > -0.65 else brick[1]
                put(img, x, y, col)

    # Draw cylinders back-to-front: Roll 3 (right), Roll 1 (left), Roll 2 (raised middle)
    draw_bark_cylinder(17, 7, shade_bias=1)
    draw_bark_cylinder(1, 7, shade_bias=0)
    draw_bark_cylinder(9, 6, shade_bias=0)

    # Dark crease lines in the valleys between the 3 bark cylinders so each roll reads distinctly
    for k in range(1, 6):
        dx = k
        dy = -(k // 2)
        put(img, 9 + dx, 7 + dy, brick[1])
        put(img, 17 + dx, 7 + dy, brick[0])

    # 3. Flax band cinching tightly across all 3 bark cylinders and down Roll 3's right flank
    # Runs at recession depth k = 3..5
    flax_pixels = [
        # Left outer wrap around Roll 1 shoulder
        (4, 6, straw[0]), (4, 7, straw[0]),
        (5, 5, straw[0]), (5, 6, straw[4]), (5, 7, straw[3]),
        (6, 4, straw[0]), (6, 5, straw[5]), (6, 6, straw[4]),
        (7, 4, straw[0]), (7, 5, straw[5]), (7, 6, straw[4]),
        (8, 4, straw[0]), (8, 5, straw[5]), (8, 6, straw[3]),
        (9, 4, straw[0]), (9, 5, straw[4]), (9, 6, straw[2]),
        (10, 4, straw[0]), (10, 5, straw[4]), (10, 6, straw[0]),
        # Valley cinch between Roll 1 and Roll 2
        (11, 4, straw[0]), (11, 5, straw[2]), (11, 6, straw[0]),
        # Arching across Roll 2 top plane
        (12, 3, straw[0]), (12, 4, straw[5]), (12, 5, straw[4]), (12, 6, straw[0]),
        (13, 3, straw[0]), (13, 4, cream[6]), (13, 5, straw[5]), (13, 6, straw[0]),
        (14, 3, straw[0]), (14, 4, straw[5]), (14, 5, straw[4]), (14, 6, straw[0]),
        (15, 3, straw[0]), (15, 4, straw[5]), (15, 5, straw[3]), (15, 6, straw[0]),
        (16, 3, straw[0]), (16, 4, straw[4]), (16, 5, straw[3]), (16, 6, straw[0]),
        (17, 3, straw[0]), (17, 4, straw[4]), (17, 5, straw[2]), (17, 6, straw[0]),
        # Cinched flax knot at cleft between Roll 2 and Roll 3
        (18, 3, straw[0]), (18, 4, cream[6]), (18, 5, straw[5]), (18, 6, straw[2]), (18, 7, straw[0]),
        (19, 3, straw[0]), (19, 4, straw[5]), (19, 5, straw[3]), (19, 6, straw[4]), (19, 7, straw[0]),
        (20, 4, straw[0]), (20, 5, straw[2]), (20, 6, straw[0]),
        # Arching across Roll 3 top plane
        (21, 4, straw[0]), (21, 5, straw[4]), (21, 6, straw[3]), (21, 7, straw[0]),
        (22, 4, straw[0]), (22, 5, straw[4]), (22, 6, straw[3]), (22, 7, straw[0]),
        (23, 4, straw[0]), (23, 5, straw[4]), (23, 6, straw[2]), (23, 7, straw[0]),
        (24, 4, straw[0]), (24, 5, straw[3]), (24, 6, straw[2]), (24, 7, straw[0]),
        (25, 5, straw[0]), (25, 6, straw[3]), (25, 7, straw[2]),
        # Wrapping down Roll 3's shaded right side cylinder
        (26, 5, straw[0]), (26, 6, straw[3]), (26, 7, straw[2]), (26, 8, straw[2]), (26, 9, straw[1]), (26, 10, straw[0]),
        (27, 6, straw[0]), (27, 7, straw[2]), (27, 8, straw[1]), (27, 9, straw[1]), (27, 10, straw[1]), (27, 11, straw[0]),
        (28, 7, straw[0]), (28, 8, straw[0]), (28, 9, straw[0]), (28, 10, straw[0]),
    ]
    for fx, fy, fcol in flax_pixels:
        put(img, fx, fy, fcol)

    # 4. One curled bark lip rising above the bundle (peeling up off Roll 2 into y = 0..3)
    curled_lip = [
        # Top dark bark outline at y=0
        (11, 0, brick[0]), (12, 0, brick[0]), (13, 0, brick[0]), (14, 0, brick[0]), (15, 0, brick[0]),
        # Sunlit top crest of the curling bark sheet at y=1
        (10, 1, brick[0]), (11, 1, brick[6]), (12, 1, cha[6]), (13, 1, cha[6]),
        (14, 1, brick[6]), (15, 1, brick[5]), (16, 1, brick[0]),
        # Overhanging curl tip + dark hollow cavity inside the curl at y=2
        (10, 2, brick[0]), (11, 2, brick[5]), (12, 2, brick[4]),
        (13, 2, brick[0]), (14, 2, brick[1]), (15, 2, brick[5]), (16, 2, brick[0]),
        # Base stem merging smoothly into Roll 2's bark surface at y=3..4
        (10, 3, brick[0]), (11, 3, brick[5]), (12, 3, brick[4]),
        (13, 3, brick[2]), (14, 3, brick[0]), (15, 3, brick[0]),
        (11, 4, brick[5]), (12, 4, brick[3]),
    ]
    for lx, ly, lcol in curled_lip:
        put(img, lx, ly, lcol)

    # 5. Three thick rusty spiral ends facing forward (9x8 stamps with hand-tuned spiral coils)
    # Legend for 9x8 spiral map:
    # '.' = transparent, '0' = brick[0], '1' = brick[1], '2' = brick[2], '3' = brick[3],
    # '4' = brick[4], '5' = brick[5], '6' = brick[6], 'a' = fwood[4], 'b' = fwood[2]
    cmap_left = {
        "0": brick[0], "1": brick[1], "2": brick[2], "3": brick[3],
        "4": brick[4], "5": brick[5], "6": brick[6], "a": fwood[4], "b": fwood[2],
    }
    cmap_right = {
        "0": brick[0], "1": brick[1], "2": brick[1], "3": brick[2],
        "4": brick[3], "5": brick[4], "6": brick[5], "a": fwood[3], "b": fwood[2],
    }

    # Clockwise rusty bark spiral
    spiral_cw = [
        "..011110.",
        ".1566a540",
        "150000040",
        "160565040",
        "150500030",
        "0404a4330",
        ".033b320.",
        "..00000..",
    ]

    # Counter-clockwise / double-curl center rusty bark spiral
    spiral_ccw = [
        "..111110.",
        ".166a6540",
        "164000000",
        "15056a040",
        "140004030",
        "0434a4030",
        ".03b3320.",
        "..00000..",
    ]

    def stamp_spiral(x0, y0, grid, cmap):
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(img, x0 + dx, y0 + dy, cmap[ch])

    stamp_spiral(1, 7, spiral_cw, cmap_left)
    stamp_spiral(17, 7, spiral_cw, cmap_right)
    stamp_spiral(9, 6, spiral_ccw, cmap_left)

    return img


def draw_rose_petal_hamper():
    """32x32: Low willow hamper with high bent handle and crimson rose petals spilling over pale braided front rim."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cedar = PAL["cedar"]
    cream = PAL["cream"]
    red = PAL["red"]
    maple = PAL["maple"]
    pave = PAL["pavement"]

    cx_mid = 15.5

    # 1. Soft opaque contact shadow under the low willow hamper
    fill_ellipse(img, cx_mid, 29.3, 10.6, 1.9, pave[1])
    fill_ellipse(img, cx_mid, 28.9, 8.8, 1.3, pave[0])

    # 2. Back half of pale braided rim (mostly behind petals, visible at left/right curves)
    for y in range(11, 17):
        for x in range(2, 30):
            dx = (x - cx_mid) / 13.0
            dy = (y - 16.0) / 4.4
            d = math.sqrt(dx * dx + dy * dy)
            if 0.80 <= d <= 1.02 and y <= 16:
                is_out = d > 0.94 or d < 0.84
                if is_out:
                    put(img, x, y, cream[0])
                else:
                    braid = (x + y) % 3
                    put(img, x, y, cream[4] if braid == 0 else (cream[3] if braid == 1 else cream[2]))

    # 3. Low willow hamper woven body (y = 16..28, tapered rounded basket walls)
    body_mask = [[False] * w for _ in range(h)]
    for y in range(16, 30):
        t = max(0.0, min(1.0, (y - 16.0) / 11.0))
        half_w = 12.6 - 3.1 * (t ** 1.25)
        y_bot_curve = 25.8 + 2.7 * math.sqrt(max(0.0, 1.0 - ((0.0) / 9.8) ** 2))
        for x in range(w):
            if abs(x - cx_mid) <= half_w:
                # Bottom elliptical floor limit
                xb_norm = (x - cx_mid) / 9.9
                if abs(xb_norm) <= 1.0:
                    y_max = 25.8 + 2.8 * math.sqrt(max(0.0, 1.0 - xb_norm * xb_norm))
                else:
                    # Smooth transition on upper tapered flanks
                    y_max = 25.8 - 4.0 * (abs(xb_norm) - 1.0)
                # Top limit follows front rim centerline
                xt_norm = min(1.0, abs(x - cx_mid) / 12.8)
                y_min = 16.0 + 3.2 * math.sqrt(max(0.0, 1.0 - xt_norm * xt_norm))
                if y_min - 0.5 <= y <= y_max:
                    body_mask[y][x] = True

    for y in range(16, 30):
        for x in range(w):
            if not body_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < w and 0 <= ny < h) or not body_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, cedar[0])
                continue

            # Elliptical curvature offset so wicker rows wrap roundly around hamper
            xt_norm = min(1.0, abs(x - cx_mid) / 12.6)
            curve_off = 2.8 * math.sqrt(max(0.0, 1.0 - xt_norm * xt_norm))
            v_row = int(round(y - curve_off))
            row_idx = v_row // 2
            is_seam = (v_row % 2 == 0)
            seg_pos = (x + (row_idx % 2) * 2) % 4

            # Cylindrical lighting from top-left across hamper front wall
            x_norm = (x - cx_mid) / 12.5  # -1 left, +1 right
            if seg_pos == 0:
                # Vertical wicker dip
                col = cedar[2] if x_norm < -0.15 else (cedar[1] if x_norm < 0.45 else cedar[0])
            elif is_seam:
                col = cedar[3] if x_norm < -0.2 else (cedar[2] if x_norm < 0.4 else cedar[1])
            else:
                if x_norm < -0.35:
                    col = cedar[5] if seg_pos == 1 else cedar[4]
                elif x_norm < 0.25:
                    col = cedar[4] if seg_pos == 1 else cedar[3]
                elif x_norm < 0.65:
                    col = cedar[3] if seg_pos == 1 else cedar[2]
                else:
                    col = cedar[2] if seg_pos == 1 else cedar[1]

            # Sturdy braided foot trim along bottom 1px above outline
            if not body_mask[min(h - 1, y + 2)][x]:
                col = cedar[4] if x_norm < -0.1 and (x % 2 == 0) else (cedar[3] if x_norm < 0.35 else cedar[2])

            put(img, x, y, col)

    # 4. Pale braided front rim (thick 3px collar arcing across x = 2..29, y = 15..21)
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(15, 23):
        for x in range(2, 30):
            dx = (x - cx_mid) / 13.2
            if abs(dx) <= 1.0:
                y_arc = 15.8 + 4.3 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if y_arc - 1.3 <= y <= y_arc + 1.6:
                    rim_mask[y][x] = True

    for y in range(15, 23):
        for x in range(2, 30):
            if not rim_mask[y][x]:
                continue
            dx = (x - cx_mid) / 13.2
            y_arc = 15.8 + 4.3 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            # Bottom/outer dark outline separating pale braid from lower willow weave
            if not rim_mask[y + 1][x] or x == 2 or x == 29:
                put(img, x, y, cream[0])
            elif not rim_mask[y - 1][x]:
                # Upper rim edge
                put(img, x, y, cream[1] if x > 18 else cream[2])
            else:
                # Crisp diagonal 2-strand pale braided plait texture
                plait = (x + int(round(y - y_arc))) % 3
                if x < 13:
                    col = cream[6] if plait == 0 else (cream[5] if plait == 1 else cream[2])
                elif x < 21:
                    col = cream[5] if plait == 0 else (cream[4] if plait == 1 else cream[1])
                else:
                    col = cream[4] if plait == 0 else (cream[3] if plait == 1 else cream[1])
                put(img, x, y, col)

    # 5. Mound of crimson rose petals filling the bowl AND spilling over the pale braided front rim
    # Build base mound + front-center spill mask (spilling over x = 10..21 down to y = 24..25)
    petal_mask = [[False] * w for _ in range(h)]
    for y in range(8, 26):
        for x in range(5, 27):
            # Main domed mound inside the hamper opening
            in_mound = False
            mx = (x - cx_mid) / 10.6
            my = (y - 14.8) / (6.0 if y < 14.8 else 4.2)
            if mx * mx + my * my <= 1.0:
                in_mound = True

            # Cascade of petals spilling forward over the center of the pale braided front rim
            # Leaves x = 2..9 (left) and x = 22..29 (right) of the pale braided rim brightly exposed!
            spill_l = ((x - 11.6) / 2.3) ** 2 + ((y - 20.2) / 3.0) ** 2 <= 1.0
            spill_c = ((x - 15.5) / 3.4) ** 2 + ((y - 21.0) / 4.2) ** 2 <= 1.0
            spill_r = ((x - 19.3) / 2.2) ** 2 + ((y - 20.1) / 2.8) ** 2 <= 1.0

            if in_mound or spill_l or spill_c or spill_r:
                petal_mask[y][x] = True

    # Cast shadow on the willow weave directly beneath the overhanging spilling petals
    for y in range(20, 27):
        for x in range(9, 23):
            if body_mask[y][x] and not petal_mask[y][x]:
                if petal_mask[y - 1][x] or (y >= 2 and petal_mask[y - 2][x] and 12 <= x <= 19):
                    # Preserve basket outline if on edge
                    if body_mask[y + 1][x] and body_mask[y][x - 1] and body_mask[y][x + 1]:
                        put(img, x, y, cedar[0] if petal_mask[y - 1][x] else cedar[1])

    # Base dark maroon fill + outer outline of the crimson petal mound
    for y in range(8, 26):
        for x in range(4, 28):
            if not petal_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not petal_mask[y + oy][x + ox]:
                    is_edge = True
                    break
            put(img, x, y, maple[0] if is_edge else maple[1])

    # Hand-placed overlapping cupped crimson rose petals (back-to-front from top of dome down to spilled tips)
    # Each tuple: (cx, cy, width_tier, brightness_tier)
    petals = [
        # Crown of mound (y = 9..11)
        (13, 10, 2, 2), (16, 10, 2, 1), (18, 10, 2, 1),
        (10, 11, 2, 2), (14, 11, 2, 2), (17, 11, 2, 1), (20, 11, 2, 0),
        # Upper-mid slope (y = 12..14)
        (8, 13, 2, 2), (11, 13, 2, 2), (15, 13, 2, 2), (19, 13, 2, 1), (22, 13, 2, 0),
        (7, 15, 2, 2), (10, 15, 2, 2), (13, 15, 2, 2), (17, 15, 2, 1), (20, 15, 2, 1), (23, 15, 2, 0),
        # Bowl front layer approaching the rim (y = 16..18)
        (8, 17, 2, 1), (11, 17, 2, 2), (15, 17, 2, 2), (18, 17, 2, 1), (22, 17, 2, 0),
        # Petals cresting UP and OVER the pale braided front rim (y = 18..24)
        (11, 19, 2, 2), (14, 19, 2, 2), (17, 19, 2, 1), (20, 19, 2, 1),
        (11, 21, 1, 1), (14, 21, 2, 2), (17, 21, 2, 1), (19, 21, 1, 0),
        (14, 23, 2, 1), (16, 23, 2, 1),
    ]

    for pcx, pcy, w_tier, b_tier in petals:
        # Select crimson ramp shades by top-left lighting tier
        if b_tier == 2:
            c_lip, c_hi, c_mid, c_deep = red[4], red[5], red[3], red[2]
        elif b_tier == 1:
            c_lip, c_hi, c_mid, c_deep = red[3], red[4], red[2], maple[2]
        else:
            c_lip, c_hi, c_mid, c_deep = red[2], red[3], maple[2], red[1]

        # Draw cupped crescent petal inside petal_mask (preserving outer silhouette outline)
        span = 2 if w_tier == 2 else 1
        for dx in range(-span, span + 1):
            # Curved upper lip
            uy = pcy - 1 + (1 if abs(dx) == span else 0)
            my = uy + 1
            ly = uy + 2
            for px_x, px_y, pcol in [
                (pcx + dx, uy, c_hi if dx == -1 and b_tier == 2 else c_lip),
                (pcx + dx, my, c_mid if dx <= 0 else c_deep),
                (pcx + dx, ly, maple[0] if abs(dx) < span else maple[1]),
            ]:
                if 1 <= px_x < w - 1 and 1 <= px_y < h - 1 and petal_mask[px_y][px_x]:
                    # Keep outer boundary strictly maple[0]
                    on_outer = not (
                        petal_mask[px_y - 1][px_x]
                        and petal_mask[px_y + 1][px_x]
                        and petal_mask[px_y][px_x - 1]
                        and petal_mask[px_y][px_x + 1]
                    )
                    if not on_outer:
                        put(img, px_x, px_y, pcol)

    # 6. High bent willow handle arching gracefully from left rim (3.5, 15.5) over (15.5, 2.2) to right rim (27.5, 15.5)
    # Leaves a clean transparent archway (y = 4..8) above the crimson rose petal mound!
    handle_pts = {}
    steps = 160
    for i in range(steps + 1):
        t = -1.0 + 2.0 * (i / steps)  # -1 at left rim, +1 at right rim
        hx = cx_mid + 12.0 * t
        hy = 2.2 + 13.3 * (abs(t) ** 2.15)
        for y in range(max(0, int(hy - 3)), min(h, int(hy + 3))):
            for x in range(max(0, int(hx - 3)), min(w, int(hx + 3))):
                dist = math.hypot(x - hx, y - hy)
                if dist <= 1.48:
                    prev = handle_pts.get((x, y))
                    if prev is None or dist < prev[0]:
                        handle_pts[(x, y)] = (dist, hx, hy, t)

    for (x, y), (dist, hx, hy, t) in handle_pts.items():
        is_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in handle_pts:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, cedar[0])
        else:
            # Top-left lighting + subtle bent willow twist along the high arch
            twist = ((x + y) % 3 == 0)
            on_upper_left = (y <= hy + 0.15) and (t < 0.55)
            if on_upper_left and t < 0.05:
                col = cedar[6] if not twist else cedar[5]
            elif on_upper_left:
                col = cedar[5] if not twist else cedar[4]
            elif t < 0.2:
                col = cedar[4] if not twist else cedar[3]
            else:
                col = cedar[3] if not twist else cedar[2]
            put(img, x, y, col)

    # Pale willow lashing wraps securing the handle bases onto the left and right sides of the rim
    lashings = [
        # Left handle binding
        (2, 15, cedar[0]), (3, 14, cedar[0]), (4, 14, cedar[0]), (5, 14, cedar[0]),
        (3, 15, cream[6]), (4, 15, cream[5]), (5, 15, cream[3]),
        (3, 16, cream[5]), (4, 16, cream[4]), (5, 16, cedar[0]),
        (3, 17, cedar[0]), (4, 17, cedar[0]),
        # Right handle binding
        (26, 14, cedar[0]), (27, 14, cedar[0]), (28, 14, cedar[0]), (29, 15, cedar[0]),
        (26, 15, cream[4]), (27, 15, cream[4]), (28, 15, cream[2]),
        (26, 16, cedar[0]), (27, 16, cream[3]), (28, 16, cream[2]),
        (27, 17, cedar[0]), (28, 17, cedar[0]),
    ]
    for bx, by, bcol in lashings:
        put(img, bx, by, bcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tilted-froth-flask", (32, 32), draw_tilted_froth_flask),
        ("fa-cinnamon-bark-bundle", (32, 16), draw_cinnamon_bark_bundle),
        ("fa-rose-petal-hamper", (32, 32), draw_rose_petal_hamper),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()