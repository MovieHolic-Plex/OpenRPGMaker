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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def set_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((int(x), int(y)), rgba)


def outline_region(img, coords, top_left_col, bot_right_col):
    w, h = img.size
    coord_set = {(int(x), int(y)) for (x, y) in coords if 0 <= int(x) < w and 0 <= int(y) < h}
    if not coord_set:
        return
    cx = sum(x for x, _ in coord_set) / len(coord_set)
    cy = sum(y for _, y in coord_set) / len(coord_set)
    border = set()
    for x, y in coord_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in coord_set:
                border.add((nx, ny))
    for bx, by in border:
        if (bx - cx) * 0.45 + (by - cy) > 0.15:
            set_px(img, bx, by, bot_right_col)
        else:
            set_px(img, bx, by, top_left_col)


def draw_pinecone_scale(img, cx, cy, zone):
    """Draw a distinct 3D diamond/shield pinecone scale centered at (cx, cy)."""
    if zone == "bright":
        c_hi = PAL["cedar"][6]
        c_mid = PAL["cedar"][5]
        c_lo = PAL["cedar"][3]
        c_sh = PAL["wood"][2]
    elif zone == "lit":
        c_hi = PAL["cedar"][5]
        c_mid = PAL["cedar"][4]
        c_lo = PAL["wood"][4]
        c_sh = PAL["wood"][2]
    elif zone == "mid":
        c_hi = PAL["cedar"][4]
        c_mid = PAL["wood"][5]
        c_lo = PAL["wood"][3]
        c_sh = PAL["wood"][1]
    else:
        c_hi = PAL["wood"][4]
        c_mid = PAL["wood"][3]
        c_lo = PAL["wood"][2]
        c_sh = PAL["wood"][1]

    crevice = PAL["darkwood"][1]
    # Dark diamond separation around top and bottom diagonals
    set_px(img, cx - 1, cy - 1, crevice)
    set_px(img, cx + 2, cy - 1, crevice)
    set_px(img, cx - 1, cy + 1, crevice)
    set_px(img, cx + 2, cy + 1, crevice)

    # Top plane / umbo of scale
    set_px(img, cx, cy - 1, c_hi)
    set_px(img, cx + 1, cy - 1, c_mid)
    # Middle widest ridge of scale
    set_px(img, cx - 1, cy, c_hi)
    set_px(img, cx, cy, c_mid)
    set_px(img, cx + 1, cy, c_lo)
    set_px(img, cx + 2, cy, c_sh)
    # Lower tucked underside
    set_px(img, cx, cy + 1, c_lo)
    set_px(img, cx + 1, cy + 1, c_sh)


def build_stone_pinecone_cradle():
    """
    32x32 px: A single grey forked stone shaped like a chunky V holding one big
    fat upright brown pinecone tightly in its central notch (strict 3/4 top-down).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["ibushi"]
    sl = PAL["kawara"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    sh_col = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under the grounded V-stone base
    draw.rectangle([7, 29, 24, 29], fill=sh_col)
    draw.rectangle([9, 30, 23, 30], fill=sh_col)
    draw.rectangle([23, 28, 26, 28], fill=sh_col)
    set_px(img, 6, 28, sh_col)
    set_px(img, 25, 29, sh_col)

    # 2. Inner back trough of the V-notch (behind pinecone base so no gaps exist)
    draw.polygon([(8, 13), (23, 13), (19, 23), (12, 23)], fill=st[1])

    # 3. Big upright fat brown pinecone (x ~ 8..23, y ~ 1..22)
    # Core pinecone body fill (stepped silhouette, wider in middle, crown at top)
    cone_rows = {
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (10, 21),
        6: (10, 21),
        7: (9, 22),
        8: (8, 23),
        9: (9, 22),
        10: (9, 22),
        11: (8, 23),
        12: (9, 22),
        13: (9, 22),
        14: (8, 23),
        15: (9, 22),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
        19: (11, 20),
        20: (12, 19),
        21: (13, 18),
    }
    cone_interior = []
    for y, (x0, x1) in cone_rows.items():
        for x in range(x0, x1 + 1):
            cone_interior.append((x, y))
            set_px(img, x, y, dw[1])

    # Stepped outer scale tips protruding along left & right edges (unmistakable pinecone teeth)
    left_tips = [(10, 5), (8, 8), (8, 11), (8, 14), (9, 17)]
    right_tips = [(21, 5), (23, 8), (23, 11), (23, 14), (22, 17)]
    for tx, ty in left_tips + right_tips:
        cone_interior.append((tx, ty))

    # Material-matched dark woody outline around the pinecone
    outline_region(img, cone_interior, wd[0], dw[0])

    # Paint protruding outer left stepped scales (catching top-left light)
    for idx, (tx, ty) in enumerate(left_tips):
        hi = cd[6] if idx < 2 else cd[5]
        md = cd[4] if idx < 3 else wd[5]
        set_px(img, tx, ty, hi)
        set_px(img, tx + 1, ty, md)
        set_px(img, tx + 1, ty + 1, wd[3])

    # Paint protruding outer right stepped scales (shaded side)
    for idx, (tx, ty) in enumerate(right_tips):
        hi = wd[4] if idx < 2 else wd[3]
        set_px(img, tx, ty, hi)
        set_px(img, tx - 1, ty, wd[3] if idx < 2 else wd[2])
        set_px(img, tx - 1, ty + 1, wd[1])

    # Staggered spiral tiers of individual 3D diamond scales (NO horizontal stripes)
    scale_tiers = [
        # (cy, list of cx)
        (19, [13, 16]),
        (17, [11, 15, 18]),
        (15, [10, 13, 17, 20]),
        (13, [11, 15, 19]),
        (11, [10, 14, 18]),
        (9, [11, 15, 19]),
        (7, [10, 14, 18]),
    ]
    for cy, cxs in scale_tiers:
        for cx in cxs:
            light_score = (15.5 - cx) * 0.75 + (12.0 - cy) * 0.45
            if light_score > 3.2:
                zone = "bright"
            elif light_score > 0.3:
                zone = "lit"
            elif light_score > -3.0:
                zone = "mid"
            else:
                zone = "dark"
            draw_pinecone_scale(img, cx, cy, zone)

    # 3/4 Top-down spiral rosette crown of the upright pinecone (y = 1..6)
    # Central woody stem apex & rosette petals radiating in 3/4 perspective
    set_px(img, 15, 1, wd[0])
    set_px(img, 16, 1, wd[0])
    set_px(img, 15, 2, cd[6])
    set_px(img, 16, 2, cd[4])
    set_px(img, 14, 2, cd[5])
    set_px(img, 17, 2, wd[4])
    # Dark rosette center spiral eye
    set_px(img, 15, 3, wd[1])
    set_px(img, 16, 3, dw[1])
    # Radiating top crown scales
    crown_scales = [
        (12, 3, cd[6], cd[5]),
        (13, 4, cd[6], cd[4]),
        (18, 3, cd[4], wd[4]),
        (17, 4, cd[4], wd[3]),
        (11, 5, cd[6], cd[5]),
        (14, 5, cd[5], cd[4]),
        (16, 5, cd[4], wd[4]),
        (19, 5, wd[4], wd[3]),
    ]
    for sx, sy, c1, c2 in crown_scales:
        set_px(img, sx, sy, c1)
        set_px(img, sx + 1, sy, c2)
        set_px(img, sx, sy + 1, wd[2])

    # 4. Single Grey Forked V-Shaped Stone Cradle (x = 2..29, y = 12..28)
    # Built as ONE continuous thick V-shaped boulder block wrapping around and
    # solidly UNDERNEATH the pinecone's base (y = 21..28 across the front center).
    stone_pixels = set()

    # Left prong + left V-arm + solid lower V-base + right V-arm + right prong
    # Define exact y-intervals [y_top, y_bot] per x column (x = 3..28) for the stone interior
    stone_cols = {
        3: (14, 19),
        4: (13, 21),
        5: (13, 22),
        6: (13, 24),
        7: (13, 25),
        8: (13, 26),
        9: (14, 27),
        10: (15, 27),
        11: (17, 28),
        12: (18, 28),
        13: (20, 28),
        14: (21, 28),
        15: (21, 28),
        16: (21, 28),
        17: (21, 28),
        18: (20, 28),
        19: (18, 28),
        20: (17, 28),
        21: (16, 27),
        22: (14, 27),
        23: (14, 26),
        24: (14, 25),
        25: (14, 24),
        26: (14, 22),
        27: (14, 21),
        28: (15, 19),
    }

    for x, (yt, yb) in stone_cols.items():
        for y in range(yt, yb + 1):
            stone_pixels.add((x, y))

    # Crisp 1px dark grey stone outline (ibushi[0]) around the unified V-stone
    for x, y in stone_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in stone_pixels:
                # Keep pinecone silhouette above y <= 21 outlined by wood/stone crease
                set_px(img, nx, ny, st[0])

    # Shade the V-stone interior into distinct 3/4 top planes vs rugged front rock faces
    # Front rim y_rim(x) separates the visible 3/4 top plane from the vertical front rock face
    front_rim = {
        3: 16,
        4: 16,
        5: 16,
        6: 16,
        7: 16,
        8: 16,
        9: 17,
        10: 18,
        11: 19,
        12: 20,
        13: 22,
        14: 23,
        15: 23,
        16: 23,
        17: 23,
        18: 22,
        19: 20,
        20: 19,
        21: 18,
        22: 17,
        23: 17,
        24: 17,
        25: 17,
        26: 17,
        27: 17,
        28: 17,
    }

    for x, (yt, yb) in stone_cols.items():
        rim_y = front_rim[x]
        for y in range(yt, yb + 1):
            if y <= rim_y:
                # 3/4 TOP PLANE of the V-forked stone (clearly visible flat & beveled top)
                if x <= 8:
                    # Lit flat top cap of left stone fork
                    col = st[7] if (y == yt and x in (5, 6, 7)) else st[6]
                    if y == rim_y:
                        col = st[5]
                elif x <= 13:
                    # Inner V-notch bevel sloping down-right (mid-lit grey-slate)
                    col = st[5] if y == rim_y else sl[5]
                elif x <= 17:
                    # Center V-saddle lip right in front of the pinecone base
                    col = st[4] if y == yt else st[5]
                elif x <= 21:
                    # Right inner V-notch bevel: cast shadow from pinecone near inner crease, lit front lip
                    if y <= yt + 1:
                        col = st[2]
                    else:
                        col = st[5]
                else:
                    # Flat top cap of right stone fork (slightly cooler/less bright than left)
                    col = st[5] if y < rim_y else sl[5]
                    if x >= 27:
                        col = st[4]
                set_px(img, x, y, col)
            else:
                # RUGGED FRONT & SIDE ROCK FACES of the single V-stone
                if x <= 8:
                    # Left outer rock face (lit from top-left)
                    col = st[4] if y < yb - 1 else st[3]
                    if x in (4, 5) and y <= rim_y + 3:
                        col = st[5]
                elif x <= 13:
                    # Left-center V-front facet
                    col = st[3] if y < yb - 1 else st[2]
                    if x == 9 and y <= rim_y + 5:
                        col = st[4]
                elif x <= 18:
                    # Solid central base uniting the V-stone underneath the pinecone
                    col = st[3] if y <= 25 else st[2]
                    if y == yb:
                        col = st[1]
                elif x <= 22:
                    # Right-center V-front facet (turning away from top-left light)
                    col = st[2] if y < yb - 1 else st[1]
                else:
                    # Shaded right arm rock face
                    col = st[2] if y <= rim_y + 2 else st[1]
                    if x >= 26:
                        col = sl[1]
                set_px(img, x, y, col)

    # Chiseled rock cracks, stone strata highlights & V-cradle contact shadow details
    # Deep recessed crease where the pinecone wedges into the V-notch
    notch_crease = [
        (9, 14), (10, 15), (11, 17), (12, 18), (13, 20),
        (14, 21), (15, 21), (16, 21), (17, 21),
        (18, 20), (19, 18), (20, 17), (21, 16), (22, 14),
    ]
    for cx, cy in notch_crease:
        set_px(img, cx, cy, st[0] if cx >= 16 else st[1])

    # Crisp stone facet cracks and highlights on the unified V-block
    rock_details = [
        # Left fork crack & bright edge bevel
        (6, 17, st[5]), (7, 17, st[5]),
        (7, 19, st[2]), (8, 20, st[2]), (8, 21, st[1]),
        # Center solid V-base horizontal rock cleavage & highlight ledge
        (12, 24, st[4]), (13, 24, st[4]), (14, 25, st[4]),
        (15, 25, st[1]), (16, 26, st[1]), (16, 27, st[1]),
        # Right fork chiseled crack & cool slate shadow accent
        (23, 18, sl[3]), (24, 18, sl[3]),
        (21, 21, st[1]), (22, 22, sl[1]), (22, 23, st[0]),
    ]
    for rx, ry, rcol in rock_details:
        set_px(img, rx, ry, rcol)

    return img


def rasterize_samara(img, nx, ny, tx, ty, tone="honey"):
    """
    Draw one single-winged sycamore samara seed at (nx, ny) -> wing tip (tx, ty):
    - 1 plump rounded 3D dark/chestnut brown seed nutlet at (nx, ny)
    - 1 long thin papery honey-brown veined wing pointing toward (tx, ty)
    """
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    cr = PAL["cream"]
    st = PAL["straw"]
    so = PAL["soil"]

    if tone == "honey":
        w_hi, w_mid, w_rib, w_lo = cd[6], cd[5], fw[3], cd[4]
    elif tone == "gold":
        w_hi, w_mid, w_rib, w_lo = cr[4], fw[5], fw[3], cd[4]
    else:
        w_hi, w_mid, w_rib, w_lo = st[5], cd[5], cd[3], wd[5]

    dx = float(tx - nx)
    dy = float(ty - ny)
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Normal pointing toward bottom-right for consistent top-left lighting
    n1x, n1y = -uy, ux
    n2x, n2y = uy, -ux
    if n1y + 0.35 * n1x >= n2y + 0.35 * n2x:
        vx, vy = n1x, n1y
    else:
        vx, vy = n2x, n2y

    # Collect wing interior pixels (narrow 1-2px thin elongated blade)
    wing_interior = {}
    w_img, h_img = img.size
    for y in range(h_img):
        for x in range(w_img):
            rx = x - (nx + 0.5)
            ry = y - (ny + 0.5)
            u = rx * ux + ry * uy
            v = rx * vx + ry * vy
            if 1.1 <= u <= length + 0.25:
                # Narrow neck near nutlet, thin 2px blade along middle, tapered tip
                if u < 2.6:
                    top_lim, bot_lim = -0.55, 0.65
                elif u < length - 1.1:
                    top_lim, bot_lim = -0.82, 0.95
                else:
                    t = max(0.0, (length + 0.25 - u) / 1.35)
                    top_lim, bot_lim = -0.65 * t, 0.75 * t
                if top_lim <= v <= bot_lim:
                    if v < -0.22:
                        col = w_rib
                    elif v < 0.35:
                        col = w_hi if (u > 3.0 and u < length - 1.0) else w_mid
                    else:
                        col = w_lo
                    wing_interior[(x, y)] = col

    # Plump 2x2 nutlet interior (dilates cleanly to a 4x4 clipped-corner round seed head)
    nut_interior = {
        (nx, ny): fw[5],          # top-left bright spherical highlight
        (nx + 1, ny): wd[4],      # top-right warm chestnut
        (nx, ny + 1): wd[3],      # bottom-left mid wood brown
        (nx + 1, ny + 1): wd[2],  # bottom-right shaded brown
    }

    all_seed_body = set(wing_interior.keys()) | set(nut_interior.keys())

    # 1px ground contact shadow directly underneath the seed (bottom/right offset)
    for sx, sy in all_seed_body:
        for ox, oy in ((0, 1), (1, 1)):
            qx, qy = sx + ox, sy + oy
            if 0 <= qx < w_img and 0 <= qy < h_img and (qx, qy) not in all_seed_body:
                cur = img.getpixel((qx, qy))
                if cur[3] == 0:
                    set_px(img, qx, qy, so[0])

    # Crisp 1px material outline around the thin wing
    for wx, wy in wing_interior:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            bx, by = wx + ox, wy + oy
            if 0 <= bx < w_img and 0 <= by < h_img and (bx, by) not in wing_interior:
                rx = bx - (nx + 0.5)
                ry = by - (ny + 0.5)
                v = rx * vx + ry * vy
                set_px(img, bx, by, wd[0] if v > 0.1 else cd[0])

    # Paint wing interior pixels
    for (wx, wy), col in wing_interior.items():
        set_px(img, wx, wy, col)

    # Crisp 1px dark woody outline around the plump round nutlet
    for kx, ky in nut_interior:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            bx, by = kx + ox, ky + oy
            if 0 <= bx < w_img and 0 <= by < h_img and (bx, by) not in nut_interior:
                # Keep neck junction smooth where wing emerges from nutlet
                if (bx, by) in wing_interior:
                    set_px(img, bx, by, wd[2])
                else:
                    is_shaded = (bx > nx) or (by > ny + 1)
                    set_px(img, bx, by, dw[0] if is_shaded else wd[0])

    # Paint plump 3D nutlet interior
    for (kx, ky), col in nut_interior.items():
        set_px(img, kx, ky, col)


def build_fallen_sycamore_seed_cluster():
    """
    32x16 px: A loose asymmetric pile of five brown single-winged sycamore seeds
    scattered on soil, each having one plump rounded seed nutlet and one long thin
    wing pointing in five different directions (zero bow/moth symmetry).
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    so = PAL["soil"]
    ea = PAL["earth"]

    # Subtle asymmetric forest-soil contact patches underneath the loose central scatter
    soil_patches = [
        (11, 9, 17, 13, so[0]),
        (12, 10, 16, 12, so[1]),
        (18, 9, 24, 13, so[0]),
        (19, 10, 23, 12, so[1]),
        (6, 7, 10, 9, so[0]),
    ]
    for x0, y0, x1, y1, scol in soil_patches:
        draw.rectangle([x0, y0, x1, y1], fill=scol)

    # Tiny lit soil pebbles/crumbs for 3/4 ground texture
    soil_crumbs = [
        (7, 8, so[2]), (8, 8, ea[1]),
        (13, 9, so[2]), (20, 12, so[2]), (21, 12, so[1]),
        (18, 6, so[1]), (19, 6, so[0]),
    ]
    for sx, sy, scol in soil_crumbs:
        set_px(img, sx, sy, scol)

    # Five single-winged sycamore samaras pointing in 5 distinct asymmetric directions:
    # (nutlet_x, nutlet_y, wing_tip_x, wing_tip_y, tone)
    seeds = [
        # 1. Far-left nutlet, long thin wing pointing ENE (up-right)
        (3, 6, 12, 2, "tan"),
        # 2. Lower-left nutlet, long thin wing pointing W (left)
        (10, 11, 2, 11, "honey"),
        # 3. Upper-right nutlet, long thin wing pointing ESE (down-right)
        (20, 3, 29, 7, "gold"),
        # 4. Lower-right nutlet, long thin wing pointing WNW (up-left into the pile)
        (26, 11, 18, 8, "tan"),
        # 5. Center-bottom nutlet on top of loose pile, long thin wing pointing NNW (up)
        (15, 11, 13, 2, "honey"),
    ]

    for nx, ny, tx, ty, tone in seeds:
        rasterize_samara(img, nx, ny, tx, ty, tone=tone)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-pinecone-cradle", (32, 32), build_stone_pinecone_cradle()),
        ("fa-fallen-sycamore-seed-cluster", (32, 16), build_fallen_sycamore_seed_cluster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()