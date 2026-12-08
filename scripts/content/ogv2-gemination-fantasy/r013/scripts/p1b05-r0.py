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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def new_layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def composite(dst, src):
    w, h = dst.size
    dp = dst.load()
    sp = src.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def apply_inner_outline(layer, outline_col):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or px[x - 1, y][3] == 0
                    or px[x + 1, y][3] == 0
                    or px[x, y - 1][3] == 0
                    or px[x, y + 1][3] == 0
                ):
                    to_outline.append((x, y))
    for x, y in to_outline:
        px[x, y] = outline_col


def stamp_grid(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def eval_catmull_rom(p0, p1, p2, p3, t):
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
    r = p1[2] + (p2[2] - p1[2]) * t
    return (x, y, r)


def sample_spline(pts, steps_per_seg=24):
    if len(pts) < 2:
        return list(pts)
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            out.append(eval_catmull_rom(p0, p1, p2, p3, t))
    out.append(pts[-1])
    return out


def draw_shaded_strands(layer, strands, ramp, shade_indices):
    w, h = layer.size
    px = layer.load()
    all_samples = []
    for pts in strands:
        all_samples.extend(sample_spline(pts, 28))

    n_shades = len(shade_indices)
    for y in range(h):
        for x in range(w):
            cx_p = x + 0.5
            cy_p = y + 0.5
            best_norm = 999.0
            best_s = None
            for sx, sy, sr in all_samples:
                dx = cx_p - sx
                dy = cy_p - sy
                d = math.hypot(dx, dy)
                if d <= sr:
                    norm_d = d / max(sr, 0.01)
                    if norm_d < best_norm:
                        best_norm = norm_d
                        best_s = (sx, sy, sr)
            if best_s is not None:
                sx, sy, sr = best_s
                nx = (cx_p - sx) / max(sr, 0.5)
                ny = (cy_p - sy) / max(sr, 0.5)
                # Top-left lighting
                dot = nx * (-0.65) + ny * (-0.76)
                # Subtle global top-left bias
                glob = ((1.0 - x / float(w)) * 0.16 + (1.0 - y / float(h)) * 0.16) - 0.16
                val = (dot + 1.0) * 0.5 + glob
                val = max(0.0, min(0.999, val))
                idx = shade_indices[int(val * n_shades)]
                px[x, y] = ramp[idx]


def validate_sprite(img, exp_w, exp_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (exp_w, exp_h):
        raise ValueError(f"Expected size {(exp_w, exp_h)}, got {img.size}")
    px = img.load()
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def build_root_cubby():
    w, h = 32, 48
    rng = random.Random(101)
    img = new_layer(w, h)
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    draw = ImageDraw.Draw(img)
    draw.rectangle([3, 45, 28, 45], fill=ink[0])
    draw.rectangle([6, 46, 25, 46], fill=ink[0])
    put_px(img, 2, 45, ink[1])
    put_px(img, 29, 45, ink[1])
    put_px(img, 5, 46, ink[1])
    put_px(img, 26, 46, ink[1])

    # 2. Inner cabinet backing so no transparent holes appear between curling roots
    backing = new_layer(w, h)
    bdraw = ImageDraw.Draw(backing)
    bdraw.polygon(
        [
            (5, 8), (13, 7), (22, 5), (27, 9),
            (28, 18), (28, 43), (24, 44),
            (7, 44), (4, 43), (4, 15),
        ],
        fill=cream[2],
    )
    apply_inner_outline(backing, cream[0])
    composite(img, backing)

    # 3. Two curling pale elm roots framing three staggered cubbies
    # Left pale elm root curls around upper-left cubby, sweeps inward into a knot, and roots bottom-left
    root_left = new_layer(w, h)
    left_strands = [
        [
            (15.0, 10.5, 2.3),
            (9.5, 11.5, 2.5),
            (5.0, 14.0, 2.5),
            (4.2, 20.0, 2.5),
            (4.8, 25.5, 2.5),
            (9.5, 25.2, 2.3),
            (14.2, 25.8, 2.2),
            (15.2, 28.0, 1.9),
            (12.8, 28.8, 1.7),
        ],
        [
            (4.6, 24.5, 2.5),
            (4.8, 32.0, 2.6),
            (4.8, 39.5, 2.6),
            (3.0, 43.8, 2.2),
        ],
        [
            (5.5, 40.5, 2.2),
            (8.5, 43.8, 2.0),
            (15.2, 44.0, 1.9),
        ],
    ]
    draw_shaded_strands(root_left, left_strands, cream, [1, 2, 3, 4, 5, 6])
    apply_inner_outline(root_left, cream[0])

    # Right pale elm root curls from higher crown, divides Cubby 1 & 2, frames Cubby 2, arches over Cubby 3, roots right
    root_right = new_layer(w, h)
    right_strands = [
        [
            (21.5, 7.5, 2.6),
            (26.5, 12.5, 2.6),
            (27.5, 19.5, 2.5),
            (27.5, 27.0, 2.5),
            (26.8, 34.0, 2.5),
            (26.8, 40.0, 2.5),
            (28.8, 43.8, 2.2),
        ],
        [
            (19.5, 9.5, 2.3),
            (16.2, 14.0, 2.1),
            (16.0, 19.0, 2.0),
            (16.5, 23.5, 2.0),
        ],
        [
            (17.5, 16.5, 2.1),
            (22.0, 16.8, 2.2),
            (26.8, 18.0, 2.2),
        ],
        [
            (27.0, 29.2, 2.3),
            (21.5, 30.2, 2.2),
            (15.0, 30.2, 2.2),
            (8.0, 31.0, 2.1),
            (5.5, 33.0, 1.9),
        ],
        [
            (26.2, 40.5, 2.2),
            (23.0, 43.8, 2.0),
            (16.0, 44.0, 1.9),
        ],
    ]
    draw_shaded_strands(root_right, right_strands, cream, [1, 2, 3, 4, 5, 6])
    apply_inner_outline(root_right, cream[0])

    composite(img, root_right)
    composite(img, root_left)

    # Touch up outer root toes and bark grain texture
    bark_highlights = [
        (4, 15), (4, 16), (4, 17), (7, 12), (8, 12),
        (7, 24), (8, 24), (9, 24), (4, 30), (4, 31), (4, 32),
        (16, 15), (16, 16), (20, 16), (21, 16),
        (13, 29), (14, 29), (15, 29), (19, 29), (20, 29),
        (26, 20), (26, 21), (26, 33), (26, 34),
    ]
    for bx, by in bark_highlights:
        if img.getpixel((bx, by)) != cream[0]:
            put_px(img, bx, by, cream[5])

    bark_grooves = [
        (5, 21), (5, 22), (10, 26), (11, 26),
        (27, 23), (27, 24), (27, 36), (27, 37),
        (22, 31), (23, 31), (6, 37), (6, 38),
    ]
    for bx, by in bark_grooves:
        if img.getpixel((bx, by)) != cream[0]:
            put_px(img, bx, by, cream[1])

    # 4. Carve three staggered open cubbies with 3/4 depth (back shadow wall, lit right wall, 3/4 horizontal floor)
    def carve_cubby(x0, y0, x1, y1, floor_rows=2):
        # Frame rim in pale elm dark outline
        for y in range(y0 - 1, y1 + 2):
            for x in range(x0 - 1, x1 + 2):
                # Round top corners slightly
                if (x == x0 - 1 or x == x1 + 1) and y == y0 - 1:
                    continue
                if x == x0 - 1 or x == x1 + 1 or y == y0 - 1 or y == y1 + 1:
                    put_px(img, x, y, cream[0])

        # Highlight bottom front wooden rim just outside floor
        for x in range(x0, x1 + 1):
            if y1 + 2 < h and img.getpixel((x, y1 + 2))[3] == 255 and img.getpixel((x, y1 + 2)) != cream[0]:
                put_px(img, x, y1 + 2, cream[4] if x < (x0 + x1) // 2 else cream[3])

        # Interior cavity
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x == x0 or x == x1) and y == y0:
                    put_px(img, x, y, cream[0])
                    continue
                if y >= y1 - floor_rows + 1:
                    # 3/4 visible horizontal shelf floor plane
                    depth_t = y - (y1 - floor_rows + 1)
                    if depth_t == 0:
                        col = cedar[1] if x < x0 + 2 else cedar[2]
                    else:
                        col = cedar[4] if x < (x0 + x1) // 2 else cedar[3]
                    put_px(img, x, y, col)
                else:
                    # Hollow interior ceiling & walls
                    if y == y0 or (y == y0 + 1 and x < x1 - 1):
                        col = wood[0]
                    elif x >= x1 - 1 and y > y0 + 1:
                        # Right interior wall catches angled top-left light
                        col = wood[3] if x == x1 else wood[2]
                    elif y == y0 + 2:
                        col = wood[1]
                    else:
                        col = wood[2] if x > (x0 + x1) // 2 else wood[1]
                    put_px(img, x, y, col)

    # Cubby 1: Upper-left
    carve_cubby(7, 15, 14, 22, floor_rows=2)
    # Cubby 2: Middle-right (staggered lower)
    carve_cubby(18, 20, 25, 27, floor_rows=2)
    # Cubby 3: Lowest wide front recess
    carve_cubby(8, 33, 23, 42, floor_rows=3)

    # Re-accent the curled root knot tip peeking between Cubby 1, 2, and 3
    knot_rows = [
        ".000.",
        "05430",
        "04310",
        ".000.",
    ]
    stamp_grid(
        img,
        12,
        26,
        knot_rows,
        {
            "0": cream[0],
            "1": cream[1],
            "3": cream[3],
            "4": cream[4],
            "5": cream[5],
        },
    )

    # 5. Paired ochre slippers filling the lowest front recess (Cubby 3)
    # Ground shadow of slippers on cubby floor
    for sx in range(10, 22):
        put_px(img, sx, 42, cedar[0])

    slipper_cmap = {
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
        "h": wood[0],
    }
    left_slipper = [
        "...000.",
        "..0hh20",
        "0043320",
        "0543210",
        ".02210.",
        "..000..",
    ]
    right_slipper = [
        ".000...",
        "03hh10.",
        "0332400",
        "0233440",
        ".02210.",
        "..000..",
    ]
    stamp_grid(img, 9, 36, left_slipper, slipper_cmap)
    stamp_grid(img, 16, 36, right_slipper, slipper_cmap)

    # 6. Lush moss across the uneven 3/4 top-plane crown
    moss_layer = new_layer(w, h)
    mdraw = ImageDraw.Draw(moss_layer)
    # Uneven mounds (higher right crown, dip center-left, secondary left mound + hanging tufts)
    mounds = [
        (4, 5, 11, 12),
        (8, 4, 15, 11),
        (13, 4, 19, 12),
        (16, 2, 24, 11),
        (21, 4, 27, 12),
        # Hanging front tufts
        (5, 10, 7, 14),
        (13, 9, 15, 13),
        (24, 9, 26, 14),
    ]
    for bbox in mounds:
        mdraw.ellipse(bbox, fill=moss[3])

    mpx = moss_layer.load()
    for y in range(h):
        for x in range(w):
            if mpx[x, y][3] == 255:
                # 3/4 top-plane vs overhanging front cushion lip shading
                below_empty = (y + 1 >= h) or (mpx[x, y + 1][3] == 0)
                below2_empty = (y + 2 >= h) or (mpx[x, y + 2][3] == 0)
                if below_empty or below2_empty:
                    mpx[x, y] = moss[1] if x > 18 else moss[2]
                else:
                    score = (28 - x) * 0.04 + (12 - y) * 0.11 + (rng.random() - 0.5) * 0.35
                    if score > 1.35:
                        mpx[x, y] = moss[5]
                    elif score > 0.85:
                        mpx[x, y] = moss[4]
                    elif score > 0.40:
                        mpx[x, y] = moss[3]
                    else:
                        mpx[x, y] = moss[2]

    apply_inner_outline(moss_layer, moss[0])

    # Cast soft 1px shadow from overhanging moss onto pale elm roots right below
    for y in range(1, h - 1):
        for x in range(w):
            if mpx[x, y][3] == 255 and mpx[x, y + 1][3] == 0:
                cur = img.getpixel((x, y + 1))
                if cur[3] == 255 and cur not in (cream[0], wood[0]):
                    put_px(img, x, y + 1, cream[1])

    composite(img, moss_layer)
    return img


def build_maple_key():
    w, h = 32, 16
    img = new_layer(w, h)
    pink = PAL["pink"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    # 1. Ground contact shadow beneath wide-V wings and front joined kernels
    shadow_pts = [
        (2, 8), (3, 9), (4, 10), (5, 10), (6, 11), (7, 11), (8, 11), (9, 12), (10, 12), (11, 13),
        (12, 14), (13, 14), (14, 14), (15, 14), (16, 14), (17, 14), (18, 14), (19, 14),
        (20, 13), (21, 12), (22, 12), (23, 11), (24, 11), (25, 11), (26, 10), (27, 10), (28, 9), (29, 8),
    ]
    for sx, sy in shadow_pts:
        put_px(img, sx, sy, ink[0])
    put_px(img, 1, 7, ink[1])
    put_px(img, 30, 7, ink[1])

    # 2. Translucent rose wings lying flat in a wide V, tapering toward center-front kernels
    wings = new_layer(w, h)
    wdraw = ImageDraw.Draw(wings)

    left_wing_poly = [
        (13, 8), (11, 6), (8, 3), (5, 1), (2, 2), (1, 4),
        (1, 6), (3, 8), (6, 10), (10, 11), (13, 11),
    ]
    right_wing_poly = [
        (18, 8), (20, 6), (23, 3), (26, 1), (29, 2), (30, 4),
        (30, 6), (28, 8), (25, 10), (21, 11), (18, 11),
    ]
    wdraw.polygon(left_wing_poly, fill=pink[4])
    wdraw.polygon(right_wing_poly, fill=pink[4])

    wpx = wings.load()
    # Shade translucent top membrane vs thicker 3/4 front structural rib along lower edge
    for x in range(w):
        col_ys = [y for y in range(h) if wpx[x, y][3] == 255]
        if not col_ys:
            continue
        ymin, ymax = min(col_ys), max(col_ys)
        for y in col_ys:
            is_left = x < 16
            if y == ymax - 1:
                # 3/4 front structural rib face
                wpx[x, y] = pink[1] if (not is_left and x > 23) else pink[2]
            elif y == ymax - 2 and (ymax - ymin) >= 4:
                # Lit upper ridge of the thick front rib
                wpx[x, y] = pink[3] if is_left else pink[2]
            else:
                # Translucent rose top blade plane
                if is_left:
                    wpx[x, y] = pink[5] if (y <= ymin + 2 and x <= 8) else pink[4]
                else:
                    if y <= ymin + 2 and x <= 25:
                        wpx[x, y] = pink[5]
                    elif x >= 27:
                        wpx[x, y] = pink[3]
                    else:
                        wpx[x, y] = pink[4]

    # Delicate branching samara veins across the translucent rose wings
    left_veins_mid = [(11, 8), (10, 7), (9, 6), (8, 5), (7, 4), (6, 3), (4, 3), (8, 7), (6, 6), (4, 5)]
    left_veins_hi = [(9, 5), (7, 3), (5, 2), (3, 3), (7, 6), (5, 5)]
    right_veins_mid = [(20, 8), (21, 7), (22, 6), (23, 5), (24, 4), (25, 3), (27, 3), (23, 7), (25, 6), (27, 5)]
    right_veins_hi = [(22, 5), (24, 3), (26, 2), (24, 6)]

    for vx, vy in left_veins_mid + right_veins_mid:
        if wpx[vx, vy][3] == 255:
            wpx[vx, vy] = pink[3]
    for vx, vy in left_veins_hi + right_veins_hi:
        if wpx[vx, vy][3] == 255:
            wpx[vx, vy] = pink[5]

    apply_inner_outline(wings, pink[0])
    composite(img, wings)

    # 3. Two joined chestnut-brown kernels at the front vertex of the V
    kernel_cmap = {
        "0": cha[0],
        "1": cha[1],
        "2": cha[2],
        "3": cha[3],
        "4": cha[4],
        "5": cha[5],
        "6": cha[6],
        "7": cha[7],
    }
    joined_kernels = [
        ".000..000.",
        "0675005640",
        "0665315540",
        "0544214430",
        "0332112210",
        ".02143110.",
        "..000000..",
    ]
    stamp_grid(img, 11, 7, joined_kernels, kernel_cmap)
    return img


def build_moonflower():
    w, h = 32, 32
    img = new_layer(w, h)
    navy = PAL["navy"]
    green = PAL["green"]
    white = PAL["white"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under low indigo leaf nest
    sdraw = ImageDraw.Draw(img)
    sdraw.ellipse([5, 27, 26, 30], fill=ink[0])
    put_px(img, 4, 28, ink[1])
    put_px(img, 27, 28, ink[1])
    put_px(img, 7, 30, ink[1])
    put_px(img, 24, 30, ink[1])

    # 2. Low nest of indigo leaves (3/4 saucer rosette)
    nest_core = new_layer(w, h)
    ImageDraw.Draw(nest_core).ellipse([8, 18, 23, 27], fill=navy[1])
    apply_inner_outline(nest_core, navy[0])
    composite(img, nest_core)

    leaves_spec = [
        # Back-left & back-right leaves
        ([(14, 21), (10, 17), (3, 16), (6, 20), (12, 23)], True, [(11, 20), (9, 19), (7, 18), (5, 17)]),
        ([(17, 21), (21, 17), (28, 16), (25, 20), (19, 23)], False, [(20, 20), (22, 19), (24, 18), (26, 17)]),
        # Wide mid-left & mid-right curled nest leaves
        ([(14, 23), (8, 20), (2, 21), (4, 25), (10, 26), (14, 25)], True, [(11, 23), (9, 23), (7, 22), (5, 22)]),
        ([(17, 23), (23, 20), (29, 21), (27, 25), (21, 26), (17, 25)], False, [(20, 23), (22, 23), (24, 22), (26, 22)]),
        # Low front-left & front-right leaves parting to reveal the bent green stalk in front
        ([(14, 25), (9, 24), (5, 27), (9, 29), (14, 28)], True, [(12, 26), (10, 26), (8, 27)]),
        ([(17, 25), (22, 24), (26, 27), (22, 29), (17, 28)], False, [(19, 26), (21, 26), (23, 27)]),
    ]

    for poly, is_left, vein in leaves_spec:
        lf = new_layer(w, h)
        ImageDraw.Draw(lf).polygon(poly, fill=navy[3] if is_left else navy[2])
        lpx = lf.load()
        for x in range(w):
            ys = [y for y in range(h) if lpx[x, y][3] == 255]
            if not ys:
                continue
            ymin, ymax = min(ys), max(ys)
            for y in ys:
                if y >= ymax - 1:
                    # 3/4 leaf front thickness
                    lpx[x, y] = navy[1]
                elif y <= ymin + 1:
                    lpx[x, y] = navy[4] if is_left else navy[3]
                else:
                    lpx[x, y] = navy[3] if is_left else navy[2]
        apply_inner_outline(lf, navy[0])
        for vx, vy in vein:
            if lpx[vx, vy][3] == 255 and lpx[vx, vy] != navy[0]:
                lpx[vx, vy] = navy[5] if is_left else navy[4]
        composite(img, lf)

    # 3. Bent green stalk clearly visible in front of the indigo leaf nest
    stalk_layer = new_layer(w, h)
    stalk_pts = [
        (16.0, 27.5, 1.9),
        (13.5, 25.5, 1.9),
        (11.6, 22.8, 2.0),
        (13.0, 19.8, 1.9),
        (15.8, 16.8, 2.1),
    ]
    draw_shaded_strands(stalk_layer, [stalk_pts], green, [1, 2, 3, 4, 5])
    # Flared calyx base at top of stalk
    ImageDraw.Draw(stalk_layer).polygon(
        [(13, 15), (19, 15), (18, 18), (14, 18)],
        fill=green[3],
    )
    apply_inner_outline(stalk_layer, green[0])
    # Extra specular highlight along the upper-left knee of the bend
    for hx, hy in [(11, 22), (11, 23), (12, 21), (12, 20), (14, 18)]:
        if stalk_layer.getpixel((hx, hy)) != green[0]:
            put_px(stalk_layer, hx, hy, green[4])
    put_px(stalk_layer, 11, 22, green[5])
    composite(img, stalk_layer)

    # 4. Ivory trumpet flower: fluted front funnel tube + 5-lobed open top plane + golden throat
    tube_layer = new_layer(w, h)
    ImageDraw.Draw(tube_layer).polygon(
        [(10, 10), (22, 10), (20, 13), (18, 16), (14, 16), (12, 13)],
        fill=white[4],
    )
    tpx = tube_layer.load()
    for y in range(10, 17):
        for x in range(10, 23):
            if tpx[x, y][3] == 255:
                if x <= 13:
                    tpx[x, y] = white[5]
                elif x <= 15:
                    tpx[x, y] = white[4]
                elif x == 16:
                    # Subtle central flute rib
                    tpx[x, y] = white[5] if y <= 13 else white[3]
                elif x <= 18:
                    tpx[x, y] = white[3]
                else:
                    tpx[x, y] = white[2] if y <= 13 else white[1]
    apply_inner_outline(tube_layer, white[0])
    composite(img, tube_layer)

    # Three pointed green calyx sepal tips gripping the base of the ivory trumpet tube
    sepals = [
        (14, 15, green[4]), (14, 16, green[3]), (13, 15, green[0]),
        (16, 15, green[3]), (16, 16, green[2]), (16, 14, green[0]),
        (18, 15, green[2]), (18, 16, green[1]), (19, 15, green[0]),
    ]
    for sx, sy, scol in sepals:
        put_px(img, sx, sy, scol)

    # Open 3/4 corolla top plane with five distinct pointed lobes
    corolla = new_layer(w, h)
    corolla_poly = [
        (16, 1),   # Lobe 1 tip (Top)
        (18, 3),
        (20, 5),   # Notch 1-3
        (24, 4),
        (29, 5),   # Lobe 3 tip (Upper-right)
        (26, 8),
        (22, 9),   # Notch 3-5
        (24, 11),
        (25, 13),  # Lobe 5 tip (Front-right)
        (20, 13),
        (16, 11),  # Notch 4-5 (Front-center)
        (12, 13),
        (7, 13),   # Lobe 4 tip (Front-left)
        (8, 11),
        (10, 9),   # Notch 2-4
        (6, 8),
        (3, 5),    # Lobe 2 tip (Upper-left)
        (8, 4),
        (12, 5),   # Notch 1-2
        (14, 3),
    ]
    ImageDraw.Draw(corolla).polygon(corolla_poly, fill=white[5])

    cpx = corolla.load()
    for y in range(h):
        for x in range(w):
            if cpx[x, y][3] == 255:
                # Top-left moonlit ivory shading + gentle concave petal bowl toward (16, 7.5)
                dx = x - 16.0
                dy = (y - 7.5) * 1.6
                dist = math.hypot(dx, dy)
                light = (-dx * 0.045) + (-dy * 0.05) + (dist * 0.03)
                if light > 0.35:
                    cpx[x, y] = white[6]
                elif light > -0.10:
                    cpx[x, y] = white[5]
                elif light > -0.45:
                    cpx[x, y] = white[4]
                else:
                    cpx[x, y] = white[3]

    apply_inner_outline(corolla, white[0])

    # Crisp ivory highlights just inside all five pointed tips
    lobe_inner_tips = [
        (16, 2, white[6]), (16, 3, white[6]),
        (4, 5, white[6]), (5, 5, white[6]), (6, 5, white[6]),
        (28, 5, white[5]), (27, 5, white[5]), (26, 5, white[5]),
        (8, 12, white[6]), (9, 12, white[6]),
        (24, 12, white[5]), (23, 12, white[4]),
    ]
    for lx, ly, lcol in lobe_inner_tips:
        cpx[lx, ly] = lcol

    # Subtle petal pleat lines from notches toward throat
    pleats = [
        (12, 6, white[3]), (20, 6, white[3]),
        (11, 9, white[3]), (21, 9, white[2]),
        (16, 10, white[3]),
    ]
    for px_x, px_y, pcol in pleats:
        if cpx[px_x, px_y][3] == 255 and cpx[px_x, px_y] != white[0]:
            cpx[px_x, px_y] = pcol

    # Warm cream halo + golden throat funnel at center of the 5 lobes
    throat_cmap = {
        "c": cream[6],
        "d": cream[5],
        "e": cream[4],
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
    }
    throat_stamp = [
        "...ccecc...",
        ".cd43234dc.",
        "ce4532354ec",
        "cd4310134dc",
        ".cd44544dc.",
        "..cdeeedc..",
    ]
    stamp_grid(corolla, 11, 5, throat_stamp, throat_cmap)

    composite(img, corolla)
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-root-cubby", 32, 48, build_root_cubby),
        ("fa-elven-maple-key", 32, 16, build_maple_key),
        ("fa-elven-moonflower", 32, 32, build_moonflower),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()