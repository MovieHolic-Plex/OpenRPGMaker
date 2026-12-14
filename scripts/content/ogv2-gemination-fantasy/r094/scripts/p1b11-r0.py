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
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for cols in PAL.values() for rgba in cols}


def col(ramp, idx):
    arr = PAL[ramp]
    idx = max(0, min(len(arr) - 1, idx))
    return arr[idx]


def put_px(img, x, y, ramp, idx, mat_grid=None):
    if 0 <= x < img.width and 0 <= y < img.height:
        arr = PAL[ramp]
        c_idx = max(0, min(len(arr) - 1, idx))
        img.putpixel((x, y), arr[c_idx])
        if mat_grid is not None:
            mat_grid[y][x] = (ramp, c_idx)


def draw_line_px(img, x0, y0, x1, y1, ramp, idx, mat_grid=None):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put_px(img, x, y, ramp, idx, mat_grid)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_ellipse_shadow(img, cx, cy, rx, ry, outer_ramp, outer_idx, inner_ramp, inner_idx, mat_grid=None):
    for y in range(img.height):
        for x in range(img.width):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 1.0:
                if d <= 0.72:
                    put_px(img, x, y, inner_ramp, inner_idx, mat_grid)
                else:
                    put_px(img, x, y, outer_ramp, outer_idx, mat_grid)


def darken_existing(img, mat_grid, mask_fn, steps=2):
    for y in range(img.height):
        for x in range(img.width):
            if mat_grid[y][x] is not None and mask_fn(x, y):
                r_name, r_idx = mat_grid[y][x]
                if r_name not in ("pavement", "asphalt", "ink", "soil"):
                    new_idx = max(0, r_idx - steps)
                    put_px(img, x, y, r_name, new_idx, mat_grid)


# ---------------------------------------------------------------------------
# SPRITE 1: fa-reef-cup-coral (32x32)
# ---------------------------------------------------------------------------
def build_reef_cup_coral():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mat_grid = [[None for _ in range(W)] for _ in range(H)]

    # 1. Soft seabed contact shadow under the reef foot
    fill_ellipse_shadow(img, 15.5, 28.6, 10.2, 2.0, "pavement", 0, "asphalt", 0, mat_grid)

    # 2. Craggy dark reef foot at bottom center (one single shared foot)
    foot_mask = [[False for _ in range(W)] for _ in range(H)]
    for y in range(21, 30):
        t = (y - 21) / 8.0
        half_w = 4.6 + 3.2 * (t ** 1.15) + 0.7 * math.sin(y * 1.9)
        cx_f = 15.5 + 0.5 * math.cos(y * 1.2)
        for x in range(W):
            bottom_cut = 28.8 + 0.6 * math.sin(x * 1.3)
            if y <= bottom_cut and abs(x - cx_f) <= half_w:
                foot_mask[y][x] = True

    for y in range(21, 30):
        for x in range(W):
            if not foot_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < W and 0 <= ny < H) or not foot_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, "stone", 0, mat_grid)
            else:
                rel_x = (x - 15.5) / 7.5
                ridge = math.sin(x * 1.7 + y * 0.8)
                if rel_x < -0.25 and ridge > 0.15:
                    s_idx = 3 if y < 26 else 2
                elif rel_x < 0.15:
                    s_idx = 2 if ridge > -0.3 else 1
                else:
                    s_idx = 1 if ridge > 0.2 else 0
                # Porous reef pits
                if (x, y) in ((12, 26), (15, 25), (18, 27), (14, 28)):
                    s_idx = 0
                elif (x, y) in ((10, 25), (11, 26), (13, 24)):
                    s_idx = 4
                put_px(img, x, y, "stone", s_idx, mat_grid)

    # Helper to compute plate organic mask and draw underside + cupped top + thick cream lip
    def plate_in_mask(x, y, cx, cy, rx, ry, phase):
        ang = math.atan2((y - cy) / max(0.1, ry), (x - cx) / max(0.1, rx))
        wobble = 1.0 + 0.055 * math.cos(5.0 * ang + phase) + 0.035 * math.sin(3.0 * ang - phase)
        d = math.hypot((x - cx) / rx, (y - cy) / ry) / wobble
        return d <= 1.0

    def draw_cup_plate(cx, cy, rx, ry, phase, stem_x, stem_y, under_drop):
        # Precompute top mask
        mask = [[plate_in_mask(x, y, cx, cy, rx, ry, phase) for x in range(W)] for y in range(H)]

        # Draw turquoise ribbed calyx underside connecting down toward central stem/reef foot
        under_mask = [[False for _ in range(W)] for _ in range(H)]
        for x in range(W):
            col_ys = [y for y in range(H) if mask[y][x]]
            if not col_ys:
                continue
            y_bot = max(col_ys)
            rel = abs(x - cx) / rx
            if rel < 0.86:
                local_drop = int(round(under_drop * math.sqrt(max(0.0, 1.0 - (rel / 0.86) ** 2))))
                for dy in range(1, local_drop + 1):
                    yy = y_bot + dy
                    t = dy / max(1.0, float(under_drop))
                    sx = int(round(x * (1.0 - 0.38 * t) + stem_x * (0.38 * t)))
                    if 0 <= sx < W and 0 <= yy < H:
                        under_mask[yy][sx] = True
                        if sx + 1 < W and x < cx:
                            under_mask[yy][sx + 1] = True

        # Also draw a short tapered stalk toward (stem_x, stem_y)
        start_y = int(round(cy + ry * 0.7))
        for yy in range(start_y, stem_y + 1):
            t = (yy - start_y) / max(1.0, float(stem_y - start_y))
            mid_x = cx * (1.0 - t) + stem_x * t
            hw = max(1.6, rx * 0.48 * (1.0 - 0.62 * t))
            for xx in range(int(math.floor(mid_x - hw)), int(math.ceil(mid_x + hw)) + 1):
                if 0 <= xx < W and 0 <= yy < H:
                    under_mask[yy][xx] = True

        for y in range(H):
            for x in range(W):
                if not under_mask[y][x] or mask[y][x]:
                    continue
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    if not (0 <= nx < W and 0 <= ny < H) or (not under_mask[ny][nx] and not mask[ny][nx]):
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, "teal", 0, mat_grid)
                else:
                    # Tucked directly below overhanging cream lip = shadow crease
                    if y - 1 >= 0 and mask[y - 1][x]:
                        put_px(img, x, y, "teal", 0, mat_grid)
                    else:
                        rib = (x + y // 2) % 2 == 0
                        if x < cx - 1:
                            t_idx = 3 if rib else 2
                        elif x <= cx + 3:
                            t_idx = 2 if rib else 1
                        else:
                            t_idx = 1 if rib else 0
                        put_px(img, x, y, "teal", t_idx, mat_grid)

        # Compute Euclidean pixel distance inside mask to outside for thick cream lip
        outside_pts = [(x, y) for y in range(H) for x in range(W) if not mask[y][x]]
        dist_out = [[0.0 for _ in range(W)] for _ in range(H)]
        for y in range(H):
            for x in range(W):
                if mask[y][x]:
                    min_d2 = 999.0
                    for ox, oy in outside_pts:
                        if abs(ox - x) <= 5 and abs(oy - y) <= 5:
                            d2 = (ox - x) * (ox - x) + (oy - y) * (oy - y)
                            if d2 < min_d2:
                                min_d2 = d2
                    dist_out[y][x] = math.sqrt(min_d2)

        fx = cx - 0.6
        fy = cy + 0.5
        for y in range(H):
            for x in range(W):
                if not mask[y][x]:
                    continue
                d_edge = dist_out[y][x]
                is_outline = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < W and 0 <= ny < H) or not mask[ny][nx]:
                        is_outline = True
                        break

                # Front overhanging lip is thicker (up to 3.1px) than far back rim (2.2px)
                lip_thick = 2.25 if y < cy - 0.5 else 3.15

                if is_outline:
                    put_px(img, x, y, "cream", 0, mat_grid)
                elif d_edge <= lip_thick:
                    # Sculpted thick cream lip shaded from top-left
                    light_score = -(x - cx) / rx * 0.65 - (y - cy) / ry * 0.45
                    # Lower-front outer bevel right above outline gets slightly shaded roll
                    on_front_lower_bevel = (y > cy + 1.0) and (y + 1 < H and not mask[y + 1][x] or (y + 2 < H and not mask[y + 2][x] and d_edge < 1.6))
                    if on_front_lower_bevel:
                        c_idx = 3 if x < cx else 2
                    else:
                        if light_score > 0.32:
                            c_idx = 6
                        elif light_score > 0.0:
                            c_idx = 5
                        elif light_score > -0.35:
                            c_idx = 4
                        else:
                            c_idx = 3
                    put_px(img, x, y, "cream", c_idx, mat_grid)
                elif d_edge <= lip_thick + 0.85:
                    # Inner rim collar blending cream lip into turquoise cup
                    if x < cx and y <= cy:
                        put_px(img, x, y, "cream", 2, mat_grid)
                    else:
                        put_px(img, x, y, "teal", 4 if x >= cx else 3, mat_grid)
                else:
                    # Concave turquoise coral cup interior (top-left light hits far-right inner slope!)
                    dx_f = x - fx
                    dy_f = (y - fy) * 1.6
                    r_f = math.hypot(dx_f, dy_f)
                    ang_f = math.atan2(dy_f, dx_f)
                    rib = int(round((ang_f + math.pi) / (2.0 * math.pi) * 14.0)) % 2 == 0

                    if r_f < 1.7:
                        t_idx = 0 if r_f < 0.9 else 1
                    else:
                        # Concave bowl normal faces inward toward center, so +dx/+dy faces top-left light
                        bowl_lit = (dx_f / rx) * 0.75 + ((y - fy) / ry) * 0.45
                        if bowl_lit < -0.22:
                            t_idx = 2 if rib else 1
                        elif bowl_lit < 0.15:
                            t_idx = 3 if rib else 2
                        elif bowl_lit < 0.45:
                            t_idx = 4 if rib else 3
                        else:
                            t_idx = 5 if rib else 4

                        # Tiny corallite polyp highlights
                        if (x * 7 + y * 13) % 11 == 0 and t_idx >= 2:
                            t_idx = min(5, t_idx + 1)
                    put_px(img, x, y, "teal", t_idx, mat_grid)

    # 3. Plate 1 (lowest right-front plate growing from the dark reef foot)
    # Cast slight shadow from Plate 1 onto upper reef foot
    darken_existing(
        img,
        mat_grid,
        lambda x, y: plate_in_mask(x - 1, y - 2, 18.2, 18.0, 10.6, 4.3, 0.4),
        steps=1,
    )
    draw_cup_plate(cx=18.2, cy=18.0, rx=10.6, ry=4.3, phase=0.4, stem_x=16, stem_y=24, under_drop=3)

    # 4. Plate 2 (middle left-center plate overhanging Plate 1)
    darken_existing(
        img,
        mat_grid,
        lambda x, y: plate_in_mask(x - 1, y - 2, 11.8, 12.2, 9.8, 4.2, 1.7),
        steps=2,
    )
    draw_cup_plate(cx=11.8, cy=12.2, rx=9.8, ry=4.2, phase=1.7, stem_x=14, stem_y=22, under_drop=3)

    # 5. Plate 3 (top crown plate overhanging Plate 2 & upper Plate 1)
    darken_existing(
        img,
        mat_grid,
        lambda x, y: plate_in_mask(x - 1, y - 2, 17.2, 6.2, 10.0, 4.0, 2.9),
        steps=2,
    )
    draw_cup_plate(cx=17.2, cy=6.2, rx=10.0, ry=4.0, phase=2.9, stem_x=15, stem_y=15, under_drop=2)

    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-salvaged-brass-bathtub-boat (48x32)
# ---------------------------------------------------------------------------
def build_salvaged_brass_bathtub_boat():
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mat_grid = [[None for _ in range(W)] for _ in range(H)]

    # Geometry curves across x = 3..45
    def hull_bounds(x):
        if x < 3 or x > 45:
            return None
        if x <= 11:
            u = (11.0 - x) / 8.0
            y_mid = 10.5 - 1.1 * (u ** 1.4)
            hw = 5.5 * math.sqrt(max(0.0, 1.0 - u * u * 0.96))
            y_far = y_mid - hw
            y_near = y_mid + hw
            # Rounded Victorian tub stern belly
            y_bot = 25.0 - 13.0 * (u ** 2.2)
        elif x <= 29:
            y_far = 5.0 + 0.5 * (((x - 18.0) / 11.0) ** 2)
            y_near = 16.0 + 0.35 * math.sin((x - 11.0) / 18.0 * math.pi)
            y_bot = 25.0 - (0.6 if x >= 27 else 0.0)
        else:
            t = (x - 29.0) / 16.0
            y_mid = 10.75 - 1.55 * (t ** 1.25)
            hw = 5.35 * (1.0 - (t ** 1.32))
            y_far = y_mid - hw
            y_near = y_mid + hw
            # Curved wooden dinghy forefoot & stempost rising to prow tip
            y_bot = 24.4 - 14.8 * (t ** 2.05)
        return (int(round(y_far)), int(round(y_near)), int(round(max(y_near, y_bot))))

    # 1. Beached contact shadow beneath hull & claw feet
    for x in range(4, 43):
        b = hull_bounds(x)
        if b is None:
            continue
        _, _, yb = b
        sh_top = yb
        sh_bot = min(30, yb + (4 if x < 31 else 2))
        for y in range(sh_top, sh_bot + 1):
            if y == sh_bot or x in (4, 42):
                put_px(img, x, y, "soil", 0, mat_grid)
            else:
                put_px(img, x, y, "ink", 0, mat_grid)
    # Extra contact shadow pools around the two foreground claw feet
    fill_ellipse_shadow(img, 11.0, 29.0, 4.5, 1.6, "soil", 0, "ink", 0, mat_grid)
    fill_ellipse_shadow(img, 23.0, 29.0, 4.5, 1.6, "soil", 0, "ink", 0, mat_grid)

    # 2. Interior Open Top Plane (Brass Tub Cavity x=4..29 & Wooden Bow Cavity/Foredeck x=30..45)
    for x in range(4, 45):
        b = hull_bounds(x)
        if b is None:
            continue
        yf, yn, _ = b
        if x <= 29:
            for y in range(yf + 1, yn):
                if y == yf + 1:
                    # Overhang tuck beneath far rolled brass rim
                    put_px(img, x, y, "yellow", 1, mat_grid)
                elif y <= yf + 4:
                    # Far inner brass tub wall
                    sh = 2 if x > 10 else 1
                    put_px(img, x, y, "yellow", sh, mat_grid)
                elif y == yn - 1:
                    # Shadow behind near tub wall
                    put_px(img, x, y, "yellow", 0, mat_grid)
                else:
                    # Curved inner tub floor catching soft top-left light
                    fl = 3 if (12 <= x <= 25 and y == yn - 3) else 2
                    if x < 9:
                        fl = 1
                    put_px(img, x, y, "yellow", fl, mat_grid)
        else:
            # Wooden bow interior (x=30..37) & small triangular wooden foredeck (x=38..44)
            for y in range(yf + 1, yn):
                if x < 38:
                    if y == yf + 1 or (y - yf) % 2 == 0:
                        put_px(img, x, y, "wood", 2, mat_grid)
                    else:
                        put_px(img, x, y, "wood", 3 if y > yf + 3 else 1, mat_grid)
                elif x == 38:
                    # Foredeck coaming lip
                    put_px(img, x, y, "wood", 0, mat_grid)
                else:
                    # Lit triangular wooden foredeck planks
                    w_idx = 6 if (y <= yf + 2 and x < 42) else (4 if y % 2 == 0 else 5)
                    put_px(img, x, y, "wood", w_idx, mat_grid)

    # Brass tub drain hole & little chain near stern floor
    put_px(img, 9, 12, "steel", 0, mat_grid)
    put_px(img, 10, 12, "steel", 2, mat_grid)
    put_px(img, 8, 11, "steel", 3, mat_grid)
    put_px(img, 7, 10, "steel", 4, mat_grid)

    # Small iron mooring ring on bow foredeck
    put_px(img, 41, 10, "steel", 1, mat_grid)
    put_px(img, 42, 10, "steel", 5, mat_grid)

    # 3. Crosswise Wooden Rowing Seat (Thwart) spanning far rim to near rim (x=18..22)
    # Cast shadow onto brass floor to the right of the seat
    for y in range(7, 16):
        for sx in (23, 24):
            put_px(img, sx, y, "yellow", 0 if sx == 23 else 1, mat_grid)

    for y in range(6, 16):
        put_px(img, 18, y, "wood", 0, mat_grid)
        put_px(img, 19, y, "wood", 6 if y < 12 else 5, mat_grid)
        put_px(img, 20, y, "wood", 5, mat_grid)
        put_px(img, 21, y, "wood", 4 if y % 3 == 0 else 5, mat_grid)
        # 1px shaded right-edge thickness + dark outline
        put_px(img, 22, y, "wood", 2, mat_grid)
        put_px(img, 23, y, "wood", 0, mat_grid)

    # Seat mounting iron brackets at far and near rims
    for by in (6, 15):
        put_px(img, 19, by, "steel", 2, mat_grid)
        put_px(img, 20, by, "steel", 5, mat_grid)
        put_px(img, 21, by, "steel", 1, mat_grid)

    # 4. Front Hull Face (Brass Tub Belly x=3..29 & Lapstrake Pointed Wooden Bow x=30..45)
    for x in range(3, 46):
        b = hull_bounds(x)
        if b is None:
            continue
        yf, yn, yb = b
        if x <= 29:
            for y in range(yn + 1, yb + 1):
                # Check if pixel is bottom/left hull silhouette outline
                b_left = hull_bounds(x - 1)
                is_left_out = b_left is None or y > b_left[2] or y < b_left[0]
                if y == yb or is_left_out:
                    put_px(img, x, y, "yellow", 0, mat_grid)
                elif y == yn + 1:
                    # Deep crease right underneath the rolled near bathtub rim
                    put_px(img, x, y, "yellow", 1 if x < 16 else 0, mat_grid)
                else:
                    v_ratio = (y - (yn + 1)) / max(1.0, float(yb - (yn + 1)))
                    # Top-left lighting across curved brass belly
                    if x < 13 and v_ratio < 0.55:
                        b_idx = 4 if (x < 9 and v_ratio < 0.35) else 3
                    elif v_ratio < 0.45 and x < 24:
                        b_idx = 3
                    elif v_ratio < 0.78:
                        b_idx = 2
                    else:
                        b_idx = 1
                    put_px(img, x, y, "yellow", b_idx, mat_grid)
        else:
            # Pointed wooden bow front face with curved clinker strakes & stempost
            b_right = hull_bounds(x + 1)
            for y in range(yn + 1, yb + 1):
                is_stem_out = (b_right is None) or (y > b_right[2]) or (x == 45)
                if y == yb or is_stem_out:
                    put_px(img, x, y, "wood", 0, mat_grid)
                elif b_right is not None and y >= b_right[2] - 1:
                    # Sturdy wooden stempost timber along prow edge
                    put_px(img, x, y, "wood", 3 if y < 16 else 2, mat_grid)
                else:
                    # Curved wooden hull planks following sheer line
                    dy_plank = y - yn
                    if dy_plank in (3, 6):
                        # Clinker plank lap shadow line
                        put_px(img, x, y, "wood", 1, mat_grid)
                    elif dy_plank < 3:
                        put_px(img, x, y, "wood", 5 if x < 39 else 4, mat_grid)
                    elif dy_plank < 6:
                        put_px(img, x, y, "wood", 4 if x < 37 else 3, mat_grid)
                    else:
                        put_px(img, x, y, "wood", 2, mat_grid)

    # Salvaged patch plate with tiny rivets on brass belly (x=15..18, y=19..22)
    for py in range(19, 23):
        for px in range(15, 19):
            if py in (19, 22) or px in (15, 18):
                put_px(img, px, py, "yellow", 1 if (px == 18 or py == 22) else 4, mat_grid)
            else:
                put_px(img, px, py, "yellow", 3, mat_grid)

    # 5. Rolled Brass Bathtub Rim (x=3..29) & Wooden Bow Gunwales (x=30..45)
    for x in range(3, 46):
        b = hull_bounds(x)
        if b is None:
            continue
        yf, yn, _ = b
        if x <= 29:
            # Far rolled brass rim
            put_px(img, x, yf - 1, "yellow", 0, mat_grid)
            put_px(img, x, yf, "yellow", 5 if x < 18 else 4, mat_grid)
            if x <= 6:
                # High curved stern roll wrap-around
                for yy in range(yf, yn + 1):
                    if x == 3:
                        put_px(img, x, yy, "yellow", 0, mat_grid)
                    elif x == 4:
                        put_px(img, x, yy, "yellow", 5 if yy < 12 else 4, mat_grid)
                    elif x == 5 and (yy <= yf + 1 or yy >= yn - 1):
                        put_px(img, x, yy, "yellow", 5 if yy < 12 else 4, mat_grid)
            # Near thick rolled brass rim (2px bright roll + inner definition)
            if x >= 5:
                put_px(img, x, yn - 1, "yellow", 2 if x != 15 else 0, mat_grid)
                put_px(img, x, yn, "yellow", 5 if x < 20 else 4, mat_grid)
                put_px(img, x, yn + 1, "yellow", 3 if x < 15 else 2, mat_grid)
        else:
            # Wooden bow gunwale rails meeting at sharp pointed prow (x=45)
            put_px(img, x, yf - 1, "wood", 0, mat_grid)
            put_px(img, x, yf, "wood", 6 if x < 39 else 5, mat_grid)
            if yn > yf:
                put_px(img, x, yn, "wood", 6 if x < 38 else 5, mat_grid)
                if x == 45:
                    put_px(img, x, yn, "wood", 0, mat_grid)
            else:
                # Sharp prow point tip at x=45
                put_px(img, x, yf, "wood", 5, mat_grid)
                put_px(img, x + 1 if x < 46 else x, yf, "wood", 0, mat_grid)
                put_px(img, x, yf + 1, "wood", 0, mat_grid)

    # Clean prow tip outline at x=45
    b45 = hull_bounds(45)
    if b45 is not None:
        put_px(img, 45, b45[0] - 1, "wood", 0, mat_grid)
        put_px(img, 45, b45[0], "wood", 5, mat_grid)
        put_px(img, 46, b45[0], "wood", 0, mat_grid)
        put_px(img, 46, b45[0] + 1, "wood", 0, mat_grid)

    # Iron oarlock pins on far & near brass rims (x=15)
    put_px(img, 15, 3, "steel", 0, mat_grid)
    put_px(img, 14, 4, "steel", 4, mat_grid)
    put_px(img, 16, 4, "steel", 2, mat_grid)
    put_px(img, 15, 14, "steel", 0, mat_grid)
    put_px(img, 14, 15, "steel", 5, mat_grid)
    put_px(img, 16, 15, "steel", 2, mat_grid)

    # 6. Salvaged Iron Clamping Strap & Rivets joining Brass Tub to Wooden Bow (x=29..30)
    b29 = hull_bounds(29)
    if b29 is not None:
        yf29, yn29, yb29 = b29
        # Far rim bracket
        for yy in range(yf29, yf29 + 4):
            put_px(img, 29, yy, "steel", 0, mat_grid)
            put_px(img, 30, yy, "steel", 4 if yy % 2 == 0 else 2, mat_grid)
        # Outer front hull strap with bright rivet heads
        for yy in range(yn29 - 1, yb29 + 1):
            if yy == yb29 or yy == yn29 - 1:
                put_px(img, 29, yy, "steel", 0, mat_grid)
                put_px(img, 30, yy, "steel", 0, mat_grid)
            else:
                put_px(img, 28, yy, "steel", 0, mat_grid)
                is_rivet = (yy - yn29) % 3 == 1
                put_px(img, 29, yy, "steel", 6 if is_rivet else 4, mat_grid)
                put_px(img, 30, yy, "steel", 2 if is_rivet else 1, mat_grid)
                put_px(img, 31, yy, "steel", 0, mat_grid)

    # 7. Two Old Claw Feet beneath the near rim (projecting down to y=29)
    def draw_claw_foot(cx_foot):
        # Acanthus scroll mount on lower tub belly (y=22..24) + ankle (y=25) + 3 talons clutching ball (y=26..29)
        rows = {
            22: [(-1, 0), (0, 4), (1, 0)],
            23: [(-2, 0), (-1, 5), (0, 4), (1, 2), (2, 0)],
            24: [(-2, 0), (-1, 3), (0, 5), (1, 2), (2, 0)],
            25: [(-2, 0), (-1, 4), (0, 3), (1, 1), (2, 0)],
            26: [(-3, 0), (-2, 5), (-1, 2), (0, 6), (1, 2), (2, 3), (3, 0)],
            27: [(-3, 0), (-2, 5), (-1, 1), (0, 6), (1, 1), (2, 4), (3, 0)],
            28: [(-3, 0), (-2, 3), (-1, 2), (0, 4), (1, 1), (2, 2), (3, 0)],
            29: [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)],
        }
        for yy, pixels in rows.items():
            for dx, s_idx in pixels:
                put_px(img, cx_foot + dx, yy, "steel", s_idx, mat_grid)

    draw_claw_foot(11)
    draw_claw_foot(23)

    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-captains-boot-bass-drum (32x32)
# ---------------------------------------------------------------------------
def build_captains_boot_bass_drum():
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mat_grid = [[None for _ in range(W)] for _ in range(H)]

    # 1. Ground contact shadows under both square boot soles & elevated drum center
    fill_ellipse_shadow(img, 6.0, 29.0, 5.4, 1.8, "pavement", 0, "asphalt", 0, mat_grid)
    fill_ellipse_shadow(img, 25.0, 29.0, 5.4, 1.8, "pavement", 0, "asphalt", 0, mat_grid)
    fill_ellipse_shadow(img, 15.5, 27.2, 6.5, 1.6, "pavement", 0, "asphalt", 0, mat_grid)

    # 2. Polished Black Sea Boots — Tall Flared Bucket Cuffs & Shafts (left x=1..7, right x=24..30)
    # Left Boot Cuff Opening (y=6..8) & Folded Captain's Cuff (y=9..13)
    for x in range(2, 7):
        put_px(img, x, 6, "kuro", 0, mat_grid)
    left_cuff_rows = {
        7: [(1, 0), (2, 2), (3, 1), (4, 0), (5, 0), (6, 2), (7, 0)],
        8: [(1, 0), (2, 5), (3, 6), (4, 4), (5, 3), (6, 2), (7, 0)],
        9: [(1, 0), (2, 5), (3, 6), (4, 3), (5, 2), (6, 1), (7, 0)],
        10: [(1, 0), (2, 4), (3, 5), (4, 2), (5, 1), (6, 1), (7, 0)],
        11: [(1, 0), (2, 5), (3, 6), (4, 3), (5, 2), (6, 1), (7, 0)],
        12: [(1, 0), (2, 4), (3, 5), (4, 3), (5, 2), (6, 1), (7, 0)],
        13: [(1, 0), (2, 0), (3, 1), (4, 1), (5, 0), (6, 0)],
    }
    for yy, row in left_cuff_rows.items():
        for xx, k_idx in row:
            put_px(img, xx, yy, "kuro", k_idx, mat_grid)
    # Brass cuff buckle on left boot
    put_px(img, 2, 10, "yellow", 5, mat_grid)
    put_px(img, 3, 10, "yellow", 3, mat_grid)
    put_px(img, 2, 11, "yellow", 3, mat_grid)
    put_px(img, 3, 11, "yellow", 1, mat_grid)

    # Left Boot Shaft (y=14..22)
    for yy in range(14, 23):
        put_px(img, 2, yy, "kuro", 0, mat_grid)
        put_px(img, 3, yy, "kuro", 4 if yy == 21 else 6, mat_grid)
        put_px(img, 4, yy, "kuro", 2 if yy == 21 else 4, mat_grid)
        put_px(img, 5, yy, "kuro", 2, mat_grid)
        put_px(img, 6, yy, "kuro", 1, mat_grid)
        put_px(img, 7, yy, "kuro", 0, mat_grid)

    # Right Boot Cuff Opening (y=6..8) & Folded Captain's Cuff (y=9..13)
    for x in range(25, 30):
        put_px(img, x, 6, "kuro", 0, mat_grid)
    right_cuff_rows = {
        7: [(24, 0), (25, 2), (26, 0), (27, 0), (28, 1), (29, 2), (30, 0)],
        8: [(24, 0), (25, 5), (26, 5), (27, 3), (28, 2), (29, 1), (30, 0)],
        9: [(24, 0), (25, 4), (26, 5), (27, 3), (28, 2), (29, 1), (30, 0)],
        10: [(24, 0), (25, 3), (26, 4), (27, 2), (28, 1), (29, 1), (30, 0)],
        11: [(24, 0), (25, 4), (26, 5), (27, 3), (28, 2), (29, 1), (30, 0)],
        12: [(24, 0), (25, 3), (26, 4), (27, 2), (28, 1), (29, 1), (30, 0)],
        13: [(25, 0), (26, 1), (27, 1), (28, 0), (29, 0), (30, 0)],
    }
    for yy, row in right_cuff_rows.items():
        for xx, k_idx in row:
            put_px(img, xx, yy, "kuro", k_idx, mat_grid)
    # Brass cuff buckle on right boot
    put_px(img, 28, 10, "yellow", 4, mat_grid)
    put_px(img, 29, 10, "yellow", 2, mat_grid)
    put_px(img, 28, 11, "yellow", 2, mat_grid)
    put_px(img, 29, 11, "yellow", 1, mat_grid)

    # Right Boot Shaft (y=14..22)
    for yy in range(14, 23):
        put_px(img, 24, yy, "kuro", 0, mat_grid)
        put_px(img, 25, yy, "kuro", 3 if yy == 21 else 5, mat_grid)
        put_px(img, 26, yy, "kuro", 2 if yy == 21 else 3, mat_grid)
        put_px(img, 27, yy, "kuro", 2, mat_grid)
        put_px(img, 28, yy, "kuro", 1, mat_grid)
        put_px(img, 29, yy, "kuro", 0, mat_grid)

    # 3. Broad Red Bass Drum standing between the boots (x=6..25, y=2..25)
    cx_d = 15.5
    rx_d = 9.6
    cy_top = 8.0
    ry_top = 5.6
    cy_bot = 19.6
    ry_bot = 5.4

    # Cylindrical Red Drum Shell & Bottom Hoop
    top_front_y = {}
    bot_front_y = {}
    for x in range(6, 26):
        nx = (x - cx_d) / rx_d
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            top_front_y[x] = int(round(cy_top + ry_top * arc))
            bot_front_y[x] = int(round(cy_bot + ry_bot * arc))

    for x in range(6, 26):
        if x not in top_front_y:
            continue
        yt = max(int(round(cy_top)), top_front_y[x] - 2)
        yb = bot_front_y[x]
        # Horizontal cylindrical shading (light from top-left)
        if x in (6, 25):
            base_r = 0
        elif x == 7:
            base_r = 2
        elif x in (8, 9):
            base_r = 4
        elif x in (10, 11, 12):
            base_r = 5
        elif x in (13, 14, 15, 16):
            base_r = 3
        elif x in (17, 18, 19, 20):
            base_r = 2
        else:
            base_r = 1

        for y in range(yt, yb + 1):
            if x in (6, 25) or y == yb:
                put_px(img, x, y, "red", 0, mat_grid)
            elif y == top_front_y[x] + 1:
                # Shadow tuck right under upper red counter-hoop
                put_px(img, x, y, "red", max(0, base_r - 2), mat_grid)
            elif y == yb - 2:
                # Golden brass lower counter-hoop inlay trim
                y_idx = 4 if x < 14 else (3 if x < 19 else 2)
                put_px(img, x, y, "yellow", y_idx, mat_grid)
            elif y == yb - 1:
                # Raised lower red counter-hoop
                put_px(img, x, y, "red", min(5, max(1, base_r)), mat_grid)
            else:
                sh = base_r if (y < yb - 4 or base_r < 5) else 4
                put_px(img, x, y, "red", sh, mat_grid)

    # Diagonal Zig-Zag Cream Tension Ropes across the front red drum shell
    rope_pts = [
        (8, top_front_y[8] + 1),
        (10, bot_front_y[10] - 3),
        (13, top_front_y[13] + 1),
        (16, bot_front_y[16] - 3),
        (18, top_front_y[18] + 1),
        (21, bot_front_y[21] - 3),
        (23, top_front_y[23] + 1),
    ]
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        c_idx = 5 if (x0 + x1) // 2 < 14 else (4 if (x0 + x1) // 2 < 19 else 2)
        draw_line_px(img, x0, y0, x1, y1, "cream", c_idx, mat_grid)
    for rx_p, ry_p in rope_pts:
        put_px(img, rx_p, ry_p, "yellow", 4 if rx_p < 17 else 2, mat_grid)

    # Brass Side Clamps mounting the drum to both sea boot shafts
    for cy_clamp in (16, 17, 18):
        put_px(img, 6, cy_clamp, "yellow", 0 if cy_clamp in (16, 18) else 4, mat_grid)
        put_px(img, 7, cy_clamp, "yellow", 5 if cy_clamp == 17 else 3, mat_grid)
        put_px(img, 24, cy_clamp, "yellow", 3 if cy_clamp == 17 else 2, mat_grid)
        put_px(img, 25, cy_clamp, "yellow", 0 if cy_clamp in (16, 18) else 2, mat_grid)

    # Forward-Tilted Upper Red Counter-Hoop & Stretched Cream Hide Top
    hoop_mask = [[False for _ in range(W)] for _ in range(H)]
    hide_mask = [[False for _ in range(W)] for _ in range(H)]
    for y in range(H):
        for x in range(W):
            d_hoop = math.hypot((x - cx_d) / rx_d, (y - cy_top) / ry_top)
            if d_hoop <= 1.0:
                hoop_mask[y][x] = True
            d_hide = math.hypot((x - cx_d) / (rx_d - 1.55), (y - (cy_top + 0.15)) / (ry_top - 1.35))
            if d_hide <= 1.0:
                hide_mask[y][x] = True

    for y in range(H):
        for x in range(W):
            if not hoop_mask[y][x]:
                continue
            is_outer = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < W and 0 <= ny < H) or not hoop_mask[ny][nx]:
                    is_outer = True
                    break

            if is_outer:
                put_px(img, x, y, "red", 0, mat_grid)
            elif not hide_mask[y][x]:
                # Upper red wooden counter-hoop ring
                score = -(x - cx_d) / rx_d * 0.7 - (y - cy_top) / ry_top * 0.4
                if score > 0.35:
                    r_idx = 5
                elif score > 0.0:
                    r_idx = 4
                elif score > -0.35:
                    r_idx = 3
                else:
                    r_idx = 2 if y >= cy_top else 1
                put_px(img, x, y, "red", r_idx, mat_grid)
            else:
                # Cream hide drumhead tilted forward
                is_hide_border = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not hide_mask[ny][nx]:
                        is_hide_border = True
                        break
                if is_hide_border:
                    # Recessed collar shadow inside wooden hoop
                    if x < cx_d + 2 and y < cy_top + 1:
                        put_px(img, x, y, "cream", 0, mat_grid)
                    else:
                        put_px(img, x, y, "cream", 2, mat_grid)
                else:
                    lx = (x - cx_d) / (rx_d - 1.6)
                    ly = (y - cy_top) / (ry_top - 1.4)
                    lit = -lx * 0.65 - ly * 0.45
                    if lit > 0.30:
                        c_idx = 6
                    elif lit > -0.05:
                        c_idx = 5
                    elif lit > -0.42:
                        c_idx = 4
                    else:
                        c_idx = 3
                    # Subtle central beater wear mark on taut hide
                    if (x, y) in ((15, 8), (16, 8), (15, 9)):
                        c_idx = 3 if (x == 16) else 4
                    put_px(img, x, y, "cream", c_idx, mat_grid)

    # 4. Foreground Projecting Boxy Square Boot Toes (y=22..29, extending 4px below drum!)
    # Left Boot Square Toe (x=2..10, y=22..29)
    left_toe = {
        22: [(2, "kuro", 0), (3, "kuro", 4), (4, "kuro", 3), (5, "kuro", 2), (6, "kuro", 2), (7, "kuro", 1), (8, "kuro", 0)],
        23: [(2, "kuro", 0), (3, "kuro", 5), (4, "kuro", 5), (5, "kuro", 4), (6, "kuro", 3), (7, "kuro", 2), (8, "kuro", 1), (9, "kuro", 0)],
        24: [(2, "kuro", 0), (3, "kuro", 5), (4, "kuro", 5), (5, "kuro", 5), (6, "kuro", 4), (7, "kuro", 3), (8, "kuro", 2), (9, "kuro", 1), (10, "kuro", 0)],
        # Broad flat square toe-box top plane
        25: [(2, "kuro", 0), (3, "kuro", 5), (4, "kuro", 6), (5, "kuro", 6), (6, "kuro", 6), (7, "kuro", 5), (8, "kuro", 4), (9, "kuro", 2), (10, "kuro", 0)],
        # Crisp straight horizontal chisel-front specular ridge
        26: [(2, "kuro", 0), (3, "kuro", 5), (4, "kuro", 7), (5, "kuro", 7), (6, "kuro", 7), (7, "kuro", 6), (8, "kuro", 5), (9, "kuro", 3), (10, "kuro", 0)],
        # Vertical square toe front cliff
        27: [(2, "kuro", 0), (3, "kuro", 3), (4, "kuro", 3), (5, "kuro", 3), (6, "kuro", 3), (7, "kuro", 2), (8, "kuro", 2), (9, "kuro", 1), (10, "kuro", 0)],
        28: [(2, "kuro", 0), (3, "kuro", 2), (4, "kuro", 2), (5, "kuro", 2), (6, "kuro", 2), (7, "kuro", 1), (8, "kuro", 1), (9, "kuro", 1), (10, "kuro", 0)],
        # Straight horizontal projecting square leather welt/sole
        29: [(2, "wood", 0), (3, "wood", 3), (4, "wood", 3), (5, "wood", 3), (6, "wood", 2), (7, "wood", 2), (8, "wood", 2), (9, "wood", 1), (10, "wood", 0)],
    }
    for yy, row in left_toe.items():
        for xx, r_name, r_idx in row:
            put_px(img, xx, yy, r_name, r_idx, mat_grid)

    # Right Boot Square Toe (x=21..29, y=22..29)
    right_toe = {
        22: [(23, "kuro", 0), (24, "kuro", 3), (25, "kuro", 4), (26, "kuro", 3), (27, "kuro", 2), (28, "kuro", 1), (29, "kuro", 0)],
        23: [(22, "kuro", 0), (23, "kuro", 4), (24, "kuro", 5), (25, "kuro", 5), (26, "kuro", 4), (27, "kuro", 2), (28, "kuro", 1), (29, "kuro", 0)],
        24: [(21, "kuro", 0), (22, "kuro", 4), (23, "kuro", 5), (24, "kuro", 5), (25, "kuro", 5), (26, "kuro", 4), (27, "kuro", 2), (28, "kuro", 1), (29, "kuro", 0)],
        # Broad flat square toe-box top plane
        25: [(21, "kuro", 0), (22, "kuro", 5), (23, "kuro", 6), (24, "kuro", 6), (25, "kuro", 6), (26, "kuro", 5), (27, "kuro", 3), (28, "kuro", 2), (29, "kuro", 0)],
        # Crisp straight horizontal chisel-front specular ridge
        26: [(21, "kuro", 0), (22, "kuro", 5), (23, "kuro", 7), (24, "kuro", 7), (25, "kuro", 7), (26, "kuro", 6), (27, "kuro", 4), (28, "kuro", 3), (29, "kuro", 0)],
        # Vertical square toe front cliff
        27: [(21, "kuro", 0), (22, "kuro", 3), (23, "kuro", 3), (24, "kuro", 3), (25, "kuro", 3), (26, "kuro", 2), (27, "kuro", 2), (28, "kuro", 1), (29, "kuro", 0)],
        28: [(21, "kuro", 0), (22, "kuro", 2), (23, "kuro", 2), (24, "kuro", 2), (25, "kuro", 2), (26, "kuro", 1), (27, "kuro", 1), (28, "kuro", 1), (29, "kuro", 0)],
        # Straight horizontal projecting square leather welt/sole
        29: [(21, "wood", 0), (22, "wood", 3), (23, "wood", 3), (24, "wood", 3), (25, "wood", 2), (26, "wood", 2), (27, "wood", 2), (28, "wood", 1), (29, "wood", 0)],
    }
    for yy, row in right_toe.items():
        for xx, r_name, r_idx in row:
            put_px(img, xx, yy, r_name, r_idx, mat_grid)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw is accessible per contract
    _ = ImageDraw

    sprites = [
        ("fa-reef-cup-coral", (32, 32), build_reef_cup_coral()),
        ("fa-salvaged-brass-bathtub-boat", (48, 32), build_salvaged_brass_bathtub_boat()),
        ("fa-captains-boot-bass-drum", (32, 32), build_captains_boot_bass_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()