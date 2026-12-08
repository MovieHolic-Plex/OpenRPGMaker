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


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def rgba(ramp: str, idx: int):
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def qbez(p0, p1, p2, t: float):
    mt = 1.0 - t
    x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    return (x, y)


def lerp2(a, b, t: float):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def seg_proj_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float):
    vx = bx - ax
    vy = by - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return 0.0, 0.0, math.hypot(px - ax, py - ay)
    s_raw = ((px - ax) * vx + (py - ay) * vy) / l2
    s_clamped = max(0.0, min(1.0, s_raw))
    cx = ax + s_clamped * vx
    cy = ay + s_clamped * vy
    dist = math.hypot(px - cx, py - cy)
    inv_l = 1.0 / math.sqrt(l2)
    # Normal pointing toward top-left (negative x, negative y)
    nx = vy * inv_l
    ny = -vx * inv_l
    if nx + ny > 0.0:
        nx, ny = -nx, -ny
    signed_d = (px - ax) * nx + (py - ay) * ny
    return s_raw, signed_d, dist


def has_4neighbor(mask, x: int, y: int, w: int, h: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
            return True
    return False


def poly_to_mask(points, w: int, h: int):
    m_img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(m_img)
    ipts = [(int(round(px)), int(round(py))) for px, py in points]
    draw.polygon(ipts, fill=255)
    px_access = m_img.load()
    return [[px_access[x, y] > 0 for x in range(w)] for y in range(h)]


def draw_snowshovel_plough() -> Image.Image:
    random.seed(2026)
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pix = img.load()

    # -------------------------------------------------------------------------
    # 1. SINGLE LONG ASH-WOOD POLE HANDLE, T-GRIP & STEEL SOCKET (drawn behind blade)
    # -------------------------------------------------------------------------
    ax, ay = 21.0, 15.5
    bx, by = 41.0, 5.5
    t1x, t1y = 37.6, 3.0
    t2x, t2y = 44.4, 8.5

    wood_mask = [[False] * W for _ in range(H)]
    steel_handle_mask = [[False] * W for _ in range(H)]
    wood_shade = {}
    steel_handle_shade = {}

    for y in range(H):
        py = y + 0.5
        for x in range(W):
            px = x + 0.5
            s_p, d_p, _ = seg_proj_dist(px, py, ax, ay, bx, by)
            s_t, d_t, dist_t = seg_proj_dist(px, py, t1x, t1y, t2x, t2y)

            in_shaft_wood = (0.25 <= s_p <= 0.96) and (abs(d_p) <= 1.15)
            in_tgrip_wood = dist_t <= 1.32
            in_socket = (0.0 <= s_p <= 0.28) and (abs(d_p) <= (1.55 - 1.1 * s_p))
            in_collar = (
                ((0.91 <= s_p <= 1.03) and (abs(d_p) <= 1.28))
                or ((0.38 <= s_t <= 0.62) and (dist_t <= 1.40) and (s_p >= 0.90))
            )

            if in_socket or in_collar:
                steel_handle_mask[y][x] = True
                d_val = d_p if in_socket else (0.5 * d_p + 0.5 * d_t)
                if d_val > 0.55:
                    idx = 6 if (in_socket and 0.16 <= s_p <= 0.22) else 5
                elif d_val > 0.0:
                    idx = 4
                elif d_val > -0.55:
                    idx = 3
                else:
                    idx = 1 if d_val < -0.9 else 2
                steel_handle_shade[(x, y)] = rgba("steel", idx)
            elif in_tgrip_wood:
                wood_mask[y][x] = True
                if d_t > 0.48:
                    idx = 6 if s_t < 0.55 else 5
                elif d_t > -0.15:
                    idx = 4
                elif d_t > -0.72:
                    idx = 3
                else:
                    idx = 1 if s_t > 0.72 else 2
                wood_shade[(x, y)] = rgba("cedar", idx)
            elif in_shaft_wood:
                wood_mask[y][x] = True
                if d_p > 0.38:
                    idx = 6 if (0.45 <= s_p <= 0.68) else 5
                elif d_p > -0.32:
                    # Subtle ash wood grain variation
                    idx = 3 if ((x + y) % 7 == 0) else 4
                else:
                    idx = 1 if (s_p < 0.33 or s_p > 0.86) else 2
                wood_shade[(x, y)] = rgba("cedar", idx)

    # Render wood outlines and fill
    for y in range(H):
        for x in range(W):
            if wood_mask[y][x]:
                pix[x, y] = wood_shade[(x, y)]
            elif not steel_handle_mask[y][x] and has_4neighbor(wood_mask, x, y, W, H):
                pix[x, y] = rgba("cedar", 0)

    # Render steel socket & T-collar outlines and fill
    for y in range(H):
        for x in range(W):
            if steel_handle_mask[y][x]:
                pix[x, y] = steel_handle_shade[(x, y)]
            elif has_4neighbor(steel_handle_mask, x, y, W, H):
                # Outline steel against empty space and crisp seam against wood
                pix[x, y] = rgba("steel", 0)

    # -------------------------------------------------------------------------
    # 2. WIDE CURVED RED METAL SCOOP BLADE & DARK IRON SHOE
    # -------------------------------------------------------------------------
    B0, B1, B2 = (8.0, 8.5), (21.5, 11.2), (30.5, 20.2)
    L0, L1, L2 = (5.5, 11.2), (19.0, 14.2), (28.0, 22.8)
    C0, C1, C2 = (5.8, 14.2), (20.2, 18.6), (29.5, 25.4)
    E0, E1, E2 = (3.8, 17.8), (16.2, 22.8), (25.2, 28.5)

    def blade_pt(u: float, v: float):
        lu = qbez(L0, L1, L2, u)
        cu = qbez(C0, C1, C2, u)
        eu = qbez(E0, E1, E2, u)
        return qbez(lu, cu, eu, v)

    steps_u = 48
    us = [i / steps_u for i in range(steps_u + 1)]

    # Top curved hood polygon: B(u) to L(u)
    hood_poly = [qbez(B0, B1, B2, u) for u in us] + [qbez(L0, L1, L2, u) for u in reversed(us)]
    hood_mask = poly_to_mask(hood_poly, W, H)

    # Concave red inner scoop polygon: v in [0.0, 0.72]
    v_shoe = 0.72
    scoop_poly = (
        [blade_pt(u, 0.0) for u in us]
        + [blade_pt(1.0, (i / 16.0) * v_shoe) for i in range(1, 16)]
        + [blade_pt(u, v_shoe) for u in reversed(us)]
        + [blade_pt(0.0, (i / 16.0) * v_shoe) for i in range(15, 0, -1)]
    )
    scoop_mask = poly_to_mask(scoop_poly, W, H)

    # Dark iron shoe cutting bar polygon: v in [0.72, 1.0]
    shoe_poly = (
        [blade_pt(u, v_shoe) for u in us]
        + [blade_pt(1.0, v_shoe + (i / 10.0) * (1.0 - v_shoe)) for i in range(1, 10)]
        + [blade_pt(u, 1.0) for u in reversed(us)]
        + [blade_pt(0.0, v_shoe + (i / 10.0) * (1.0 - v_shoe)) for i in range(9, 0, -1)]
    )
    shoe_mask = poly_to_mask(shoe_poly, W, H)

    # Outer right convex C-cheek crescent at u = 1.0
    right_outer_ctrl = (31.4, 24.8)
    cheek_poly = (
        [qbez(B2, right_outer_ctrl, E2, i / 20.0) for i in range(21)]
        + [blade_pt(1.0, i / 20.0) for i in range(20, -1, -1)]
    )
    raw_cheek_mask = poly_to_mask(cheek_poly, W, H)

    # Disjoint priority assignment for blade zones
    cheek_mask = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if shoe_mask[y][x]:
                hood_mask[y][x] = False
                scoop_mask[y][x] = False
            elif hood_mask[y][x]:
                scoop_mask[y][x] = False
            if raw_cheek_mask[y][x] and not (hood_mask[y][x] or scoop_mask[y][x] or shoe_mask[y][x]):
                cheek_mask[y][x] = True

    red_mask = [
        [hood_mask[y][x] or scoop_mask[y][x] or cheek_mask[y][x] for x in range(W)]
        for y in range(H)
    ]
    blade_any = [[red_mask[y][x] or shoe_mask[y][x] for x in range(W)] for y in range(H)]

    # Pre-sample dense (u, t) for hood and (u, v) for scoop/shoe for crisp shading
    hood_samples = []
    for iu in range(96 + 1):
        u = iu / 96.0
        bu = qbez(B0, B1, B2, u)
        lu = qbez(L0, L1, L2, u)
        for it in range(16 + 1):
            t = it / 16.0
            pt = lerp2(bu, lu, t)
            hood_samples.append((pt[0], pt[1], u, t))

    face_samples = []
    for iu in range(96 + 1):
        u = iu / 96.0
        for iv in range(36 + 1):
            v = iv / 36.0
            pt = blade_pt(u, v)
            face_samples.append((pt[0], pt[1], u, v))

    def nearest_uv(px: float, py: float, samples):
        best_d2 = 1e9
        bu, bv = 0.5, 0.5
        for sx, sy, u, v in samples:
            d2 = (px - sx) * (px - sx) + (py - sy) * (py - sy)
            if d2 < best_d2:
                best_d2 = d2
                bu, bv = u, v
        return bu, bv

    # Draw exterior blade outlines (red[0] for red metal, steel[0] for iron shoe)
    for y in range(H):
        for x in range(W):
            if not blade_any[y][x]:
                if has_4neighbor(shoe_mask, x, y, W, H):
                    pix[x, y] = rgba("steel", 0)
                elif has_4neighbor(red_mask, x, y, W, H):
                    pix[x, y] = rgba("red", 0)

    # Shade red scoop zones & dark iron shoe
    rivet_us = (0.09, 0.27, 0.45, 0.65, 0.80, 0.93)
    placed_rivets = set()

    for y in range(H):
        py = y + 0.5
        for x in range(W):
            px = x + 0.5
            if hood_mask[y][x]:
                u, t = nearest_uv(px, py, hood_samples)
                if t >= 0.72:
                    # Crisp specular bevel along front bend of top plane
                    idx = 5 if u < 0.66 else 4
                elif t >= 0.22:
                    if u < 0.58:
                        idx = 4
                    elif u < 0.86:
                        idx = 3
                    else:
                        idx = 2
                else:
                    idx = 3 if u < 0.55 else 2
                pix[x, y] = rgba("red", idx)

            elif cheek_mask[y][x]:
                # Right outer C-curve wall with gleam along front C-rim
                if has_4neighbor(scoop_mask, x, y, W, H):
                    pix[x, y] = rgba("red", 4 if y < 25 else 3)
                else:
                    pix[x, y] = rgba("red", 2 if y < 24 else 1)

            elif scoop_mask[y][x]:
                u, v = nearest_uv(px, py, face_samples)
                if v < 0.24 or has_4neighbor(hood_mask, x, y, W, H):
                    idx = 1
                elif v < 0.50:
                    idx = 2
                else:
                    idx = 3 if u < 0.72 else 2

                # Stamped curved stiffening ribs inside concave scoop
                if 0.20 <= v <= 0.66:
                    for ur in (0.26, 0.50, 0.74):
                        du = u - ur
                        if -0.028 <= du < 0.0:
                            idx = 1
                        elif 0.0 <= du <= 0.028:
                            idx = 4 if ur < 0.70 else 3

                pix[x, y] = rgba("red", idx)

            elif shoe_mask[y][x]:
                u, v = nearest_uv(px, py, face_samples)
                touching_red = has_4neighbor(red_mask, x, y, W, H)
                if touching_red:
                    idx = 3 if u < 0.65 else 0
                else:
                    idx = 2 if u < 0.68 else 1

                # Place crisp single-pixel steel rivets along the iron shoe
                if not touching_red and 0.78 <= v <= 0.94:
                    for ir, ur in enumerate(rivet_us):
                        if ir not in placed_rivets and abs(u - ur) < 0.032:
                            idx = 5
                            placed_rivets.add(ir)
                            break

                pix[x, y] = rgba("steel", idx)

    # Small bolted steel mounting tab clasping over the back rim at pole center
    for bx_p, by_p, s_idx in (
        (20, 12, 0),
        (21, 12, 4),
        (22, 12, 5),
        (23, 12, 0),
        (21, 13, 2),
        (22, 13, 6),
        (21, 14, 0),
        (22, 14, 0),
    ):
        pix[bx_p, by_p] = rgba("steel", s_idx)

    # -------------------------------------------------------------------------
    # 3. HEAP OF SNOW IN FRONT & SNOW ALONG THE UPPER RIM
    # -------------------------------------------------------------------------
    # Multi-lobed snow heap pushed in front of the curved blade
    # Leaves far-left iron shoe corner (x=3..5, y=16..18) and right third of iron shoe (x=19..26) exposed
    blobs = [
        (10.2, 18.6, 3.6, 2.3, 0.95),
        (14.2, 20.5, 3.7, 2.5, 1.00),
        (6.8, 22.0, 3.6, 2.6, 0.92),
        (5.5, 24.7, 2.8, 2.1, 0.78),
        (11.0, 24.2, 4.7, 3.2, 1.05),
        (9.6, 26.7, 4.3, 2.1, 0.82),
        (15.2, 25.6, 3.2, 2.3, 0.85),
        (16.8, 23.2, 2.1, 1.8, 0.72),
    ]

    def snow_height(px: float, py: float) -> float:
        # Keep far-left iron shoe tip uncovered
        if px < 6.2 and py < 19.0:
            return 0.0
        h_val = 0.0
        for cx, cy, rx, ry, amp in blobs:
            qn = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
            if qn < 1.0:
                dome = math.sqrt(1.0 - qn) * amp
                if dome > h_val:
                    # Slight blend for soft overlap creases between drifts
                    h_val = dome if h_val == 0.0 else max(h_val, dome) + 0.06 * min(h_val, dome)
        return h_val

    snow_mask = [[False] * W for _ in range(H)]
    h_grid = [[0.0] * W for _ in range(H)]
    for y in range(H):
        py = y + 0.5
        for x in range(W):
            px = x + 0.5
            hv = snow_height(px, py)
            h_grid[y][x] = hv
            if hv > 0.20:
                snow_mask[y][x] = True

    # Upper-rim snow ridges clinging to the curved top crest B(u)
    rim_mask = [[False] * W for _ in range(H)]
    rim_shade = {}
    for iu in range(96 + 1):
        u = iu / 96.0
        if (0.10 <= u <= 0.42) or (0.71 <= u <= 0.89):
            bx_c, by_c = qbez(B0, B1, B2, u)
            ix, iy = int(bx_c), int(by_c)
            if 0 <= ix < W and 0 <= iy < H:
                rim_mask[iy][ix] = True
                rim_shade[(ix, iy)] = rgba("white", 6) if u < 0.32 else rgba("coolwhite", 5)
            if 0.14 <= u <= 0.38 and 0 <= ix < W and 0 <= iy + 1 < H:
                rim_mask[iy + 1][ix] = True
                if (ix, iy + 1) not in rim_shade:
                    rim_shade[(ix, iy + 1)] = rgba("coolwhite", 4)

    # Outline and shade main snow heap using 3D surface normals (top-left light)
    lx, ly, lz = -0.58, -0.58, 0.57
    for y in range(H):
        for x in range(W):
            if snow_mask[y][x]:
                hl = snow_height(x - 0.3, y + 0.5)
                hr = snow_height(x + 1.3, y + 0.5)
                hu = snow_height(x + 0.5, y - 0.3)
                hd = snow_height(x + 0.5, y + 1.3)
                gx = (hr - hl) * 1.35
                gy = (hd - hu) * 1.35
                nx, ny, nz = -gx, -gy, 1.0
                inv_n = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
                ndotl = (nx * lx + ny * ly + nz * lz) * inv_n
                hv = h_grid[y][x]

                if ndotl > 0.72 and hv > 0.58:
                    col = rgba("white", 6)
                elif ndotl > 0.56:
                    col = rgba("coolwhite", 5)
                elif ndotl > 0.32:
                    col = rgba("coolwhite", 4)
                elif ndotl > 0.06:
                    col = rgba("coolwhite", 3)
                elif ndotl > -0.20:
                    col = rgba("coolwhite", 2)
                else:
                    col = rgba("coolwhite", 1)
                pix[x, y] = col
            elif has_4neighbor(snow_mask, x, y, W, H):
                pix[x, y] = rgba("coolwhite", 0)

    # Outline and shade upper-rim snow clumps
    for y in range(H):
        for x in range(W):
            if rim_mask[y][x]:
                pix[x, y] = rim_shade[(x, y)]
            elif has_4neighbor(rim_mask, x, y, W, H):
                # Keep crisp snow outline on exterior and soft cool edge on red hood
                if pix[x, y][3] == 0:
                    pix[x, y] = rgba("coolwhite", 0)
                elif hood_mask[y][x]:
                    pix[x, y] = rgba("coolwhite", 1)

    # -------------------------------------------------------------------------
    # 4. SOFT OPAQUE GROUND CONTACT SHADOW (strictly under ground-resting base)
    # -------------------------------------------------------------------------
    ground_occ = [
        [
            blade_any[y][x]
            or snow_mask[y][x]
            or (pix[x, y][3] == 255 and y >= 17 and x <= 31)
            for x in range(W)
        ]
        for y in range(H)
    ]

    for x in range(2, 31):
        y_bot = -1
        for y in range(16, H):
            if ground_occ[y][x]:
                y_bot = y
        if y_bot >= 18:
            sy1 = y_bot + 1
            if sy1 < H - 1 and pix[x, sy1][3] == 0:
                pix[x, sy1] = rgba("pavement", 0 if 5 <= x <= 26 else 1)
            sy2 = y_bot + 2
            if 6 <= x <= 18 and sy2 <= 30 and pix[x, sy2][3] == 0:
                pix[x, sy2] = rgba("pavement", 1)

    return img


def verify_sprite(img: Image.Image, expected_size=(48, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Palette violation #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError("Sprite has zero opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_snowshovel_plough()
    verify_sprite(sprite, (48, 32))

    out_path = pathlib.Path(os.path.join(out_dir, "fa-snowshovel-plough.png"))
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()