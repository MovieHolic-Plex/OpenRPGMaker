import sys
import os
import math
import random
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.001, rx)
            dy = (y - cy) / max(0.001, ry)
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def outline_mask(img, mask_pts, outline_color):
    w, h = img.size
    s = set(mask_pts)
    for (x, y) in list(s):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in s and 0 <= nx < w and 0 <= ny < h:
                img.putpixel((nx, ny), outline_color)


def draw_poly_layer(w, h, poly):
    tmp = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(tmp)
    d.polygon(poly, fill=255)
    pts = []
    px = tmp.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] > 0:
                pts.append((x, y))
    return set(pts)


def draw_line_pts(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def validate_image(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x},{y}) not in palette")


def make_bleached_cauliflower():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = P["soil"]
    mid = P["midori"]
    teal = P["teal"]
    crm = P["cream"]

    # 1. Ground contact shadow & soil base
    fill_ellipse(img, 15.5, 26.5, 13.0, 4.2, soil[0])
    fill_ellipse(img, 15.5, 26.0, 11.5, 3.3, soil[1])
    for sx, sy in [(5, 27), (8, 28), (22, 28), (25, 26), (14, 29), (18, 29)]:
        put_px(img, sx, sy, soil[2])

    # Helper to render a blue-green broad leaf with midori ramp + midrib
    def render_leaf(poly, rib_pts, light_bias=0):
        pts = draw_poly_layer(w, h, poly)
        if not pts:
            return
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        minx, maxx = min(xs), max(xs)
        miny, maxy = min(ys), max(ys)

        interior = set()
        for (x, y) in pts:
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in pts:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, mid[0])
            else:
                interior.add((x, y))

        for (x, y) in interior:
            # Top-left light shading
            nx = (x - minx) / max(1, (maxx - minx))
            ny = (y - miny) / max(1, (maxy - miny))
            val = 1.0 - (0.55 * nx + 0.45 * ny) + light_bias
            if val > 0.72:
                c = mid[5]
            elif val > 0.50:
                c = mid[4]
            elif val > 0.28:
                c = mid[3]
            else:
                c = mid[2]
            # subtle blue-green sheen
            if (x + y) % 5 == 0 and val > 0.48:
                c = teal[3] if val < 0.68 else mid[5]
            put_px(img, x, y, c)

        for rx, ry, rc in rib_pts:
            if (rx, ry) in interior:
                put_px(img, rx, ry, rc)

    # 2. Five broad blue-green leaves:
    # Back-center leaf (1)
    leaf_back_center = [(15, 2), (21, 4), (22, 11), (16, 14), (9, 11), (10, 4)]
    rib_bc = [(15, 4, mid[6]), (15, 5, mid[6]), (15, 6, mid[5]), (15, 7, mid[5])]
    render_leaf(leaf_back_center, rib_bc, light_bias=0.12)

    # Back-left leaf (2)
    leaf_back_left = [(3, 9), (9, 6), (14, 10), (13, 18), (6, 19), (2, 14)]
    rib_bl = [(5, 11, mid[6]), (6, 12, mid[6]), (7, 12, mid[5]), (8, 13, mid[5]), (9, 14, mid[4])]
    render_leaf(leaf_back_left, rib_bl, light_bias=0.16)

    # Back-right leaf (3)
    leaf_back_right = [(22, 6), (28, 9), (29, 15), (25, 19), (18, 18), (17, 10)]
    rib_br = [(26, 11, mid[5]), (25, 12, mid[4]), (24, 13, mid[4]), (22, 14, mid[3])]
    render_leaf(leaf_back_right, rib_br, light_bias=-0.10)

    # 3. Cream cauliflower crown (rises prominently in 3/4 view; top plane + knobbly front/lower edge)
    # Build curd silhouette from overlapping floret domes so lower edge is distinctly knobbly
    curd_pts = set()
    floret_lobes = [
        # Main upper dome (top plane 3/4)
        (15.5, 13.0, 7.8, 5.5),
        (12.0, 11.5, 4.2, 3.4),
        (19.0, 11.8, 4.2, 3.4),
        (15.5, 10.2, 4.8, 2.8),
        # Mid-front body
        (10.5, 15.5, 3.6, 3.4),
        (15.5, 15.8, 4.5, 3.8),
        (20.5, 15.6, 3.6, 3.4),
        # Distinct knobbly lower edge exposed between front leaves
        (10.5, 18.5, 2.5, 2.3),
        (13.6, 19.6, 2.4, 2.4),
        (16.8, 19.8, 2.5, 2.4),
        (19.8, 18.7, 2.4, 2.3),
    ]
    for cx, cy, rx, ry in floret_lobes:
        for y in range(2, 26):
            for x in range(4, 28):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    curd_pts.add((x, y))

    # Separate outline vs interior of cauliflower head
    curd_interior = set()
    for (x, y) in curd_pts:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in curd_pts:
                is_edge = True
                break
        if is_edge:
            # Top-left outline slightly softer dark cream, bottom/right deepest cream[0]
            if y <= 11 and x <= 17:
                put_px(img, x, y, crm[1])
            else:
                put_px(img, x, y, crm[0])
        else:
            curd_interior.add((x, y))

    # Shade the cauliflower volume (3/4 top plane bright cream[5..6], front & lower face cream[2..4])
    for (x, y) in curd_interior:
        # Normalized light from top-left (cx ~ 13, cy ~ 11)
        dist_tl = math.hypot((x - 13.0) / 8.5, (y - 10.8) / 6.5)
        if dist_tl < 0.48:
            c = crm[6]
        elif dist_tl < 0.82:
            c = crm[5]
        elif dist_tl < 1.15:
            c = crm[4]
        elif dist_tl < 1.48:
            c = crm[3]
        else:
            c = crm[2]
        put_px(img, x, y, c)

    # Sculpt individual floret bumps & crevices across top plane and knobbly lower edge
    floret_clusters = [
        # Top plane florets (visible 35-40% top surface)
        (13, 10, 2), (16, 10, 2), (18, 11, 2),
        (11, 12, 2), (14, 12, 2), (17, 13, 2), (20, 13, 2),
        # Mid-front florets
        (10, 15, 2), (13, 15, 2), (16, 15, 2), (19, 15, 2), (21, 16, 1),
        # Lower knobbly edge florets (exposed between folded front leaves)
        (11, 18, 2), (14, 19, 2), (17, 19, 2), (20, 18, 2),
    ]
    for fx, fy, r in floret_clusters:
        # Highlight on top-left of bump
        if (fx - 1, fy - 1) in curd_interior:
            put_px(img, fx - 1, fy - 1, crm[6] if fy < 16 else crm[5])
        if (fx, fy - 1) in curd_interior:
            put_px(img, fx, fy - 1, crm[6] if fy < 15 else crm[5])
        if (fx - 1, fy) in curd_interior:
            put_px(img, fx - 1, fy, crm[5] if fy < 17 else crm[4])
        put_px(img, fx, fy, crm[5] if fy < 14 else crm[4])
        # Crevice shadow under/right of floret
        for sx, sy in ((fx + 1, fy + 1), (fx, fy + 1)):
            if (sx, sy) in curd_interior:
                put_px(img, sx, sy, crm[3] if fy < 13 else (crm[2] if fy < 18 else crm[1]))

    # Deepen notches along the exposed knobbly lower edge so each knob reads crisply at 1x
    for nx, ny in [(12, 20), (15, 20), (18, 20), (12, 19), (15, 19), (18, 19)]:
        if ny == 20:
            put_px(img, nx, ny, crm[0])
        else:
            put_px(img, nx, ny, crm[1])

    # Short pale stalk peek right under the exposed knobbly edge
    for sx in range(14, 18):
        put_px(img, sx, 22, mid[2] if sx < 16 else mid[1])
        put_px(img, sx, 23, mid[1] if sx < 16 else mid[0])
    put_px(img, 13, 22, mid[0])
    put_px(img, 18, 22, mid[0])

    # 4. Two front leaves (4 & 5) folding outward left and right, framing & exposing the knobbly lower edge!
    # Front-left folded-out leaf: attaches around (11, 20..23), sweeps outward/down-left to (1, 23..27)
    leaf_front_left = [
        (12, 20), (9, 17), (4, 18), (1, 22), (3, 27), (9, 28), (13, 24)
    ]
    rib_fl = [
        (11, 22, mid[5]), (9, 22, mid[6]), (7, 22, mid[6]), (5, 23, mid[6]), (3, 23, mid[5]),
        # Folded upper turnover lip highlight showing outward curl
        (8, 19, mid[6]), (6, 19, mid[6]), (5, 20, mid[5]), (10, 19, mid[5]),
        # Under-curl shadow
        (7, 25, mid[2]), (9, 26, mid[2]), (11, 24, mid[1])
    ]
    render_leaf(leaf_front_left, rib_fl, light_bias=0.10)

    # Front-right folded-out leaf: attaches around (19, 20..23), sweeps outward/down-right to (30, 22..27)
    leaf_front_right = [
        (19, 20), (22, 17), (27, 18), (30, 22), (28, 27), (22, 28), (18, 24)
    ]
    rib_fr = [
        (20, 22, mid[4]), (22, 22, mid[5]), (24, 22, mid[5]), (26, 23, mid[5]), (28, 23, mid[4]),
        # Folded upper turnover lip showing outward curl
        (21, 19, mid[5]), (23, 19, mid[5]), (25, 19, mid[5]), (26, 20, mid[4]),
        # Under-curl shadow
        (21, 25, mid[1]), (23, 26, mid[1]), (25, 25, mid[2])
    ]
    render_leaf(leaf_front_right, rib_fr, light_bias=-0.06)

    # Re-enforce the exposed knobbly lower cauliflower edge slightly overlapping the inner leaf bases
    for kx, ky, kc in [
        (11, 19, crm[3]), (11, 20, crm[0]),
        (13, 19, crm[4]), (14, 19, crm[3]), (13, 20, crm[2]), (14, 20, crm[2]),
        (13, 21, crm[0]), (14, 21, crm[0]),
        (16, 19, crm[4]), (17, 19, crm[3]), (16, 20, crm[2]), (17, 20, crm[2]),
        (16, 21, crm[0]), (17, 21, crm[0]),
        (19, 19, crm[2]), (19, 20, crm[0]),
    ]:
        put_px(img, kx, ky, kc)

    return img


def make_pea_patch():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = P["soil"]
    fol = P["foliage"]
    grn = P["green"]
    moss = P["moss"]
    mid = P["midori"]

    # 1. Compact soil patch & contact shadow at base
    fill_ellipse(img, 15.5, 27.2, 12.0, 3.5, soil[0])
    fill_ellipse(img, 15.5, 26.8, 10.2, 2.7, soil[1])
    fill_ellipse(img, 14.5, 26.4, 7.5, 1.8, soil[2])
    for sx, sy, sc in [(9, 27, soil[3]), (12, 26, soil[3]), (18, 27, soil[2]), (21, 26, soil[3])]:
        put_px(img, sx, sy, sc)

    # Helper for lush foliage leaflets
    def draw_leaflet(poly, vein_pts, ramp, bias=0.0):
        pts = draw_poly_layer(w, h, poly)
        interior = set()
        xs = [p[0] for p in pts] or [0]
        ys = [p[1] for p in pts] or [0]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)

        for (x, y) in pts:
            edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if edge:
                put_px(img, x, y, ramp[0])
            else:
                interior.add((x, y))

        for (x, y) in interior:
            nx = (x - minx) / max(1, maxx - minx)
            ny = (y - miny) / max(1, maxy - miny)
            v = 1.0 - (0.5 * nx + 0.5 * ny) + bias
            if v > 0.72:
                c = ramp[5]
            elif v > 0.48:
                c = ramp[4]
            elif v > 0.25:
                c = ramp[3]
            else:
                c = ramp[2]
            put_px(img, x, y, c)

        for vx, vy, vc in vein_pts:
            if (vx, vy) in interior:
                put_px(img, vx, vy, vc)

    # 2. Back foliage mass & stems giving compact 3/4 bush depth
    fill_ellipse(img, 15.5, 16.5, 9.5, 7.5, fol[0])
    fill_ellipse(img, 15.5, 16.0, 8.3, 6.3, fol[1])
    fill_ellipse(img, 14.5, 14.5, 6.5, 4.8, fol[2])

    # Back/side leaflets
    draw_leaflet([(3, 12), (8, 9), (12, 13), (9, 17), (3, 16)], [(6, 13, fol[4]), (8, 13, fol[3])], fol, 0.05)
    draw_leaflet([(20, 10), (26, 10), (29, 14), (25, 18), (20, 15)], [(24, 13, fol[4]), (26, 14, fol[3])], fol, -0.10)
    draw_leaflet([(5, 18), (10, 17), (12, 22), (7, 24), (3, 21)], [(7, 20, fol[4]), (9, 20, fol[3])], fol, 0.0)
    draw_leaflet([(20, 18), (26, 17), (29, 21), (25, 24), (20, 22)], [(24, 20, fol[3]), (26, 21, fol[2])], fol, -0.12)

    # Main central stems rising from soil
    for sy in range(11, 26):
        put_px(img, 15, sy, fol[3] if sy < 19 else fol[2])
        put_px(img, 16, sy, fol[1])

    # Delicate curly pea tendrils at upper corners
    for tx, ty, tc in [
        (7, 7, fol[4]), (6, 6, fol[5]), (5, 6, fol[5]), (5, 7, fol[4]), (6, 8, fol[3]),
        (24, 6, fol[4]), (25, 5, fol[5]), (26, 5, fol[4]), (26, 6, fol[3]), (25, 7, fol[2]),
    ]:
        put_px(img, tx, ty, tc)

    # 3. Upper paired canopy leaves (3/4 top plane of plant directly above the pods!)
    # Top-back center leaf
    draw_leaflet(
        [(15, 2), (20, 3), (20, 8), (15, 10), (11, 8), (11, 3)],
        [(15, 4, fol[6]), (15, 5, fol[5]), (15, 6, fol[5]), (15, 7, fol[4])],
        fol,
        0.22,
    )
    # Paired left canopy leaf (broad top-facing plane above front pod)
    draw_leaflet(
        [(5, 7), (10, 4), (15, 6), (15, 11), (9, 13), (4, 10)],
        [(8, 8, fol[6]), (10, 8, fol[6]), (12, 8, fol[5]), (13, 9, fol[5]), (9, 7, fol[6])],
        fol,
        0.25,
    )
    # Paired right canopy leaf (broad top-facing plane above front pod)
    draw_leaflet(
        [(16, 6), (21, 4), (26, 7), (27, 10), (22, 13), (16, 11)],
        [(18, 9, fol[5]), (20, 8, fol[5]), (22, 8, fol[5]), (24, 8, fol[4]), (21, 7, fol[5])],
        fol,
        0.10,
    )

    # Helper to draw plump curved closed pods (Pod 1 on left, Pod 2 on right)
    def draw_closed_pod(spine_centers, radii, highlight_shift=(-1, -1)):
        pod_pts = set()
        for (cx, cy), r in zip(spine_centers, radii):
            for y in range(int(cy - r - 2), int(cy + r + 3)):
                for x in range(int(cx - r - 2), int(cx + r + 3)):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                        pod_pts.add((x, y))

        interior = set()
        for (x, y) in pod_pts:
            edge = any((nx, ny) not in pod_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if edge:
                put_px(img, x, y, grn[0])
            else:
                interior.add((x, y))

        # Base cylindrical shading on pod
        xs = [p[0] for p in interior] or [0]
        ys = [p[1] for p in interior] or [0]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        for (x, y) in interior:
            nx = (x - minx) / max(1, maxx - minx)
            ny = (y - miny) / max(1, maxy - miny)
            v = 1.0 - (0.55 * nx + 0.45 * ny)
            if v > 0.68:
                c = grn[4]
            elif v > 0.36:
                c = grn[3]
            else:
                c = grn[2]
            put_px(img, x, y, c)

        # Plump pea-bulge highlights along the curved pod belly
        for idx in (1, 3, 5):
            if idx < len(spine_centers):
                bx, by = spine_centers[idx]
                hx, hy = int(round(bx + highlight_shift[0])), int(round(by + highlight_shift[1]))
                if (hx, hy) in interior:
                    put_px(img, hx, hy, grn[5])
                if (hx + 1, hy) in interior:
                    put_px(img, hx + 1, hy, grn[4])

    # 4. Pod 1 (Left plump curved green pod hanging from stem)
    # Stem & calyx cap
    put_px(img, 10, 12, fol[4])
    put_px(img, 9, 13, fol[4])
    put_px(img, 8, 13, fol[5])
    pod1_spine = [(8.5, 14.5), (7.5, 16.5), (7.0, 18.8), (7.3, 21.0), (8.2, 23.0), (9.5, 24.5), (10.5, 25.3)]
    pod1_radii = [1.8, 2.5, 2.8, 2.8, 2.5, 1.9, 1.2]
    draw_closed_pod(pod1_spine, pod1_radii, highlight_shift=(-0.8, -0.5))
    # Calyx star at top of Pod 1
    for cx, cy, cc in [(8, 13, fol[5]), (9, 13, fol[4]), (7, 14, fol[4]), (10, 14, fol[2])]:
        put_px(img, cx, cy, cc)

    # 5. Pod 2 (Right plump curved green pod curving outward/down-right)
    put_px(img, 21, 12, fol[3])
    put_px(img, 22, 13, fol[4])
    pod2_spine = [(22.5, 14.2), (23.8, 16.2), (24.6, 18.5), (24.5, 20.8), (23.7, 22.8), (22.5, 24.3), (21.5, 25.0)]
    pod2_radii = [1.8, 2.5, 2.7, 2.7, 2.4, 1.8, 1.2]
    draw_closed_pod(pod2_spine, pod2_radii, highlight_shift=(-0.8, -0.6))
    for cx, cy, cc in [(22, 13, fol[4]), (23, 13, fol[3]), (21, 14, fol[3]), (24, 14, fol[2])]:
        put_px(img, cx, cy, cc)

    # 6. Pod 3 (Front-center prominent curved pod beneath the paired leaves, SPLIT OPEN along front showing a row of pale peas!)
    # Stem connecting under the paired leaves (y=11..13)
    put_px(img, 15, 11, fol[3])
    put_px(img, 14, 12, fol[4])
    put_px(img, 13, 13, fol[5])

    # Curved pod hull (sweeping gracefully from top-left-center (12,14) down-right to tip (22,25))
    pod3_spine = [
        (12.2, 14.5),
        (12.8, 16.5),
        (13.8, 18.5),
        (15.3, 20.3),
        (17.2, 21.8),
        (19.2, 23.0),
        (21.0, 23.8),
        (22.3, 24.2),
    ]
    pod3_radii = [2.0, 3.0, 3.5, 3.6, 3.5, 3.1, 2.3, 1.4]

    pod3_pts = set()
    for (cx, cy), r in zip(pod3_spine, pod3_radii):
        for y in range(int(cy - r - 2), int(cy + r + 3)):
            for x in range(int(cx - r - 2), int(cx + r + 3)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    pod3_pts.add((x, y))

    pod3_interior = set()
    for (x, y) in pod3_pts:
        edge = any((nx, ny) not in pod3_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if edge:
            put_px(img, x, y, grn[0])
        else:
            pod3_interior.add((x, y))

    # Fill pod hull: upper/left valve rim bright green, dark interior cavity, lower/right valve rim medium-dark green
    for (x, y) in pod3_interior:
        # Signed distance perpendicular to curve line from (12,14.5) to (22,24)
        # Upper-left of spine vs lower-right of spine
        proj = (x - 12.2) * 0.68 - (y - 14.5) * 0.73
        if proj > 1.3:
            put_px(img, x, y, grn[4])
        elif proj > 0.4:
            put_px(img, x, y, grn[5])  # bright upper split lip!
        elif proj > -1.4:
            put_px(img, x, y, grn[1])  # dark open pod interior cradle
        else:
            put_px(img, x, y, grn[2] if x > 17 else grn[3])  # lower valve wall

    # Calyx cap at top of Pod 3
    for cx, cy, cc in [(12, 13, fol[5]), (13, 13, fol[5]), (11, 14, fol[4]), (14, 14, fol[3])]:
        put_px(img, cx, cy, cc)
    # Sharp curled tip of Pod 3
    put_px(img, 23, 24, grn[3])
    put_px(img, 24, 24, grn[0])
    put_px(img, 23, 23, grn[0])
    put_px(img, 23, 25, grn[0])

    # Row of 4 plump pale peas nestled neatly inside the split front seam!
    # Using pale green / moss / midori lightest tones so they pop clearly as pale tender peas against dark pod interior
    peas = [
        (13, 16),
        (15, 18),
        (17, 20),
        (19, 22),
    ]
    for px_c, py_c in peas:
        # Dark cradle pocket shadow around each pea inside split
        for dx, dy in [(-1, 1), (0, 2), (1, 1), (2, 0), (1, 2)]:
            if (px_c + dx, py_c + dy) in pod3_interior:
                put_px(img, px_c + dx, py_c + dy, grn[0])
        # 2x2 / 3x2 plump round pale pea with top-left specular gleam
        put_px(img, px_c, py_c, mid[7])        # brightest pale cream-green highlight (#d0dcb8)
        put_px(img, px_c + 1, py_c, moss[5])   # pale yellow-green (#bcc884)
        put_px(img, px_c, py_c + 1, grn[5])    # light tender green (#a0dca0)
        put_px(img, px_c + 1, py_c + 1, moss[4])  # shaded side of pale pea (#98a85e)

    return img


def make_radish_bunch():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = P["soil"]
    fol = P["foliage"]
    straw = P["straw"]
    red = P["red"]
    maple = P["maple"]
    pink = P["pink"]
    wht = P["white"]

    # 1. Rich soil bed & contact shadow beneath the fanned radish bunch (3/4 ground plane)
    fill_ellipse(img, 16.0, 12.2, 14.2, 3.0, soil[0])
    fill_ellipse(img, 16.0, 11.8, 12.8, 2.3, soil[1])
    # Subtle scattered soil crumbs on ground
    for sx, sy, sc in [
        (3, 12, soil[2]), (4, 13, soil[1]), (7, 14, soil[2]), (14, 14, soil[1]),
        (23, 14, soil[2]), (27, 13, soil[2]), (29, 12, soil[1]), (26, 12, soil[3])
    ]:
        put_px(img, sx, sy, sc)

    # 2. Broad leafy tops behind the radishes (top-back right/center, y=0..9, x=11..30), tied together!
    def draw_radish_leaf(poly, vein_pts, bias=0.0):
        pts = draw_poly_layer(w, h, poly)
        interior = set()
        xs = [p[0] for p in pts] or [0]
        ys = [p[1] for p in pts] or [0]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        for (x, y) in pts:
            edge = any((nx, ny) not in pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if edge:
                put_px(img, x, y, fol[0])
            else:
                interior.add((x, y))
        for (x, y) in interior:
            nx = (x - minx) / max(1, maxx - minx)
            ny = (y - miny) / max(1, maxy - miny)
            v = 1.0 - (0.45 * nx + 0.55 * ny) + bias
            if v > 0.72:
                c = fol[6]
            elif v > 0.50:
                c = fol[5]
            elif v > 0.28:
                c = fol[4]
            else:
                c = fol[3]
            put_px(img, x, y, c)
        for vx, vy, vc in vein_pts:
            if (vx, vy) in interior:
                put_px(img, vx, vy, vc)

    # Fanning broad leafy plume behind the tied bundle neck (neck centered around x=18..20, y=5..7)
    # Leaf A: sweeping top-left-back
    draw_radish_leaf(
        [(17, 5), (13, 1), (18, 0), (22, 2), (20, 6)],
        [(17, 2, fol[6]), (18, 3, fol[5]), (16, 2, fol[6])],
        0.15,
    )
    # Leaf B: broad upper-right plume
    draw_radish_leaf(
        [(19, 5), (22, 1), (28, 1), (30, 4), (26, 7), (20, 6)],
        [(22, 4, fol[5]), (24, 3, fol[6]), (26, 3, fol[5]), (27, 4, fol[4])],
        0.10,
    )
    # Leaf C: lower-right broad leaf resting toward soil behind right radish
    draw_radish_leaf(
        [(20, 6), (26, 5), (31, 7), (30, 10), (25, 11), (20, 8)],
        [(23, 7, fol[5]), (25, 8, fol[4]), (27, 8, fol[4]), (28, 9, fol[3])],
        -0.08,
    )
    # Converging green petiole stalks from the 3 radishes into the tied bundle neck (18..20, 5..7)
    stalk_pixels = [
        # From left radish (center ~9,8) to neck (18,6)
        (12, 6, fol[4]), (13, 6, fol[5]), (14, 5, fol[5]), (15, 5, fol[4]), (16, 5, fol[4]), (17, 5, fol[3]),
        (13, 7, fol[2]), (14, 6, fol[3]), (15, 6, fol[3]), (16, 6, fol[2]),
        (13, 4, fol[0]), (14, 4, fol[0]), (15, 4, fol[0]), (16, 4, fol[0]),
        # From center & right radishes into neck
        (16, 7, fol[3]), (17, 6, fol[4]), (17, 7, fol[2]),
        (19, 7, fol[3]), (20, 7, fol[2]), (18, 7, fol[2]),
    ]
    for sx, sy, sc in stalk_pixels:
        put_px(img, sx, sy, sc)

    # Twine / straw tie wrapping snugly around the gathered leafy stalks behind the radishes!
    tie_pixels = [
        (18, 3, straw[0]), (19, 3, straw[0]),
        (17, 4, straw[0]), (18, 4, straw[4]), (19, 4, straw[5]), (20, 4, straw[0]),
        (17, 5, straw[0]), (18, 5, straw[3]), (19, 5, straw[4]), (20, 5, straw[2]), (21, 5, straw[0]),
        (18, 6, straw[0]), (19, 6, straw[2]), (20, 6, straw[3]), (21, 6, straw[0]),
        (19, 7, straw[0]), (20, 7, straw[1]), (21, 7, straw[4]), (22, 7, straw[0]),  # little twine knot tail
    ]
    for tx, ty, tc in tie_pixels:
        put_px(img, tx, ty, tc)

    # Helper to draw one plump round scarlet radish in 3/4 view with forward-pointing white tip & rootlet
    def draw_radish_bulb(cx, cy, rx, ry, tip_dir_x, tip_dir_y):
        bulb_pts = set()
        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    bulb_pts.add((x, y))

        # Tapered cone extension toward forward white tip
        tip_x = cx + tip_dir_x * (rx + 1.4)
        tip_y = cy + tip_dir_y * (ry + 1.2)
        for t_step in range(1, 7):
            t = t_step / 6.0
            px_c = cx + (tip_x - cx) * t
            py_c = cy + (tip_y - cy) * t
            tr = max(0.75, (1.0 - t) * min(rx, ry) * 0.72)
            for y in range(max(0, int(py_c - tr - 1)), min(h, int(py_c + tr + 2))):
                for x in range(max(0, int(px_c - tr - 1)), min(w, int(px_c + tr + 2))):
                    if (x - px_c) ** 2 + (y - py_c) ** 2 <= tr * tr:
                        bulb_pts.add((x, y))

        interior = set()
        for (x, y) in bulb_pts:
            edge = any((nx, ny) not in bulb_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if not edge:
                interior.add((x, y))

        # Determine which pixels belong to the forward white tip vs scarlet body
        for (x, y) in bulb_pts:
            # Projection along tip direction from bulb center
            along = ((x - cx) * tip_dir_x + (y - cy) * tip_dir_y) / max(1.0, math.hypot(rx * tip_dir_x, ry * tip_dir_y))
            is_white_tip = along > 0.62
            is_pink_blend = 0.40 < along <= 0.62

            if (x, y) not in interior:
                # Material-matched outline: dark white[0] on white tip, deep scarlet red[0]/maple[0] on red bulb
                if is_white_tip:
                    put_px(img, x, y, wht[0])
                elif is_pink_blend:
                    put_px(img, x, y, pink[1])
                else:
                    put_px(img, x, y, red[0] if (y > cy or x > cx) else maple[1])
            else:
                # 3/4 top-left lighting on spherical radish bulb
                lx = (x - (cx - rx * 0.35)) / rx
                ly = (y - (cy - ry * 0.38)) / ry
                ldist = math.hypot(lx, ly)

                if is_white_tip:
                    put_px(img, x, y, wht[6] if ldist < 1.15 else wht[4])
                elif is_pink_blend:
                    put_px(img, x, y, pink[4] if ldist < 1.0 else pink[3])
                else:
                    if ldist < 0.45:
                        c = pink[5]  # crisp glossy top-left highlight on scarlet skin
                    elif ldist < 0.78:
                        c = red[4]
                    elif ldist < 1.12:
                        c = red[3]
                    elif ldist < 1.45:
                        c = red[2]
                    else:
                        c = red[1]
                    put_px(img, x, y, c)

        # Crisp white rootlet tail extending 1-2 px forward from the white tip
        rx0, ry0 = int(round(tip_x)), int(round(tip_y))
        put_px(img, rx0, ry0, wht[6])
        rx1 = int(round(tip_x + (1 if tip_dir_x > 0.3 else (-1 if tip_dir_x < -0.3 else 0))))
        ry1 = min(h - 1, int(round(tip_y + (1 if tip_dir_y >= 0.4 else 0))))
        put_px(img, rx1, ry1, wht[5])
        # Outline under/around rootlet tip so it pops cleanly against soil/alpha
        for ox, oy in ((rx1 - 1, ry1), (rx1 + 1, ry1), (rx1, ry1 + 1)):
            if 0 <= ox < w and 0 <= oy < h:
                cur = img.getpixel((ox, oy))
                if cur[3] == 0 or cur in soil:
                    put_px(img, ox, oy, wht[0])

    # 3. Draw the three fanned round scarlet radishes on the soil:
    # Draw side ones first, then central front radish slightly overlapping for rich 3/4 depth!

    # Left radish: lies fanned on left, white tip pointing forward-left (down-left)
    draw_radish_bulb(cx=8.2, cy=8.2, rx=3.6, ry=3.3, tip_dir_x=-0.78, tip_dir_y=0.62)
    # Green petiole crown dimple at back-right of left radish
    put_px(img, 11, 6, fol[4])
    put_px(img, 11, 7, fol[2])

    # Right radish: lies fanned on right, white tip pointing forward-right (down-right)
    draw_radish_bulb(cx=20.2, cy=9.2, rx=3.5, ry=3.2, tip_dir_x=0.72, tip_dir_y=0.68)
    # Green petiole crown dimple at back-top of right radish
    put_px(img, 19, 7, fol[3])
    put_px(img, 20, 7, fol[2])

    # Center radish: lies front-and-center, white tip pointing straight/slightly-left forward (downward toward viewer)
    draw_radish_bulb(cx=14.0, cy=9.3, rx=3.8, ry=3.5, tip_dir_x=-0.18, tip_dir_y=0.98)
    # Green petiole crown dimple at back-top of center radish leading into tied tops
    put_px(img, 15, 6, fol[4])
    put_px(img, 16, 6, fol[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-garden-bleached-cauliflower": (make_bleached_cauliflower(), (32, 32)),
        "fa-garden-pea-patch": (make_pea_patch(), (32, 32)),
        "fa-garden-radish-bunch": (make_radish_bunch(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()