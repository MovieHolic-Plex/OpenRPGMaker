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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, y, x0, x1, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def composite_layer(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def draw_outlined_poly(dst, pts, fill_fn, outline_rgba):
    w, h = dst.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(pts, fill=(255, 255, 255, 255))
    lp = layer.load()
    mask = [[lp[x, y][3] == 255 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )
            if is_edge:
                lp[x, y] = outline_rgba
            else:
                lp[x, y] = fill_fn(x, y)
    composite_layer(dst, layer)


def draw_lupine_spires():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    fol = PAL["foliage"]
    nav = PAL["navy"]
    wht = PAL["white"]
    pnk = PAL["pink"]
    rft = PAL["rooftile"]

    # Ground contact shadow (opaque dark ramp shades)
    draw.polygon([(5, 28), (11, 26), (20, 26), (26, 28), (23, 30), (8, 30)], fill=ink[0])
    for sx, sy in [(4, 28), (27, 28), (6, 29), (25, 29), (9, 30), (22, 30)]:
        put_px(img, sx, sy, pav[0])

    # Back/top plane of palmate green leaf fan (3/4 top-down upper foliage plane)
    back_leaflets = [
        ([(2, 20), (6, 17), (12, 19), (11, 22), (5, 22)], True),
        ([(7, 16), (11, 15), (14, 19), (11, 21), (7, 19)], True),
        ([(13, 15), (18, 15), (19, 20), (12, 20)], True),
        ([(18, 19), (20, 15), (24, 16), (24, 19), (20, 21)], False),
        ([(20, 19), (25, 17), (29, 20), (26, 22), (20, 22)], False),
    ]
    for pts, is_left in back_leaflets:
        def shade_back(x, y, left_side=is_left):
            if left_side:
                return fol[5] if (x + y) % 3 == 0 or y <= 18 else fol[4]
            return fol[3] if y <= 18 else fol[2]
        draw_outlined_poly(img, pts, shade_back, fol[0])

    # Three sturdy green stems connecting leaf rosette to flower spires
    stems = [
        (7, 19, 23, True),
        (14, 17, 23, True),
        (21, 20, 24, False),
    ]
    for sx, y0, y1, lit in stems:
        for y in range(y0, y1 + 1):
            put_px(img, sx, y, fol[0])
            put_px(img, sx + 1, y, fol[4] if lit else fol[3])
            put_px(img, sx + 2, y, fol[2] if lit else fol[1])
            put_px(img, sx + 3, y, fol[0])

    # Front drooping palmate leaflets showing depth and overlapping volume
    front_leaflets = [
        # Far-left and far-right horizontal fan leaflets
        ([(2, 23), (5, 21), (11, 21), (11, 24), (5, 25)], (5, 22, 9, 22), "left"),
        ([(20, 21), (26, 21), (29, 23), (26, 25), (20, 24)], (22, 22, 26, 22), "right"),
        # Mid-left and mid-right diagonal leaflets
        ([(4, 27), (6, 23), (12, 21), (13, 24), (8, 28)], (7, 26, 11, 23), "left"),
        ([(19, 21), (25, 23), (27, 27), (23, 28), (18, 24)], (20, 23, 24, 26), "right"),
        # Front-left and front-right drooping leaflets
        ([(9, 29), (10, 24), (13, 21), (15, 24), (13, 29)], (11, 27, 13, 23), "midleft"),
        ([(16, 24), (18, 21), (21, 24), (22, 29), (18, 29)], (18, 23, 20, 27), "right"),
        # Center-front foreground leaflet
        ([(14, 22), (17, 22), (18, 27), (16, 30), (15, 30), (13, 27)], (15, 23, 15, 28), "center"),
    ]
    for pts, vein, side in front_leaflets:
        def shade_front(x, y, s=side):
            if s == "left":
                return fol[5] if y <= 23 else fol[4]
            if s == "midleft":
                return fol[4] if x <= 12 else fol[3]
            if s == "center":
                return fol[4] if x <= 15 else (fol[3] if y <= 25 else fol[2])
            return fol[3] if y <= 23 and x <= 23 else (fol[2] if y <= 26 else fol[1])
        draw_outlined_poly(img, pts, shade_front, fol[0])
        vx0, vy0, vx1, vy1 = vein
        steps = max(abs(vx1 - vx0), abs(vy1 - vy0), 1)
        for i in range(steps + 1):
            vx = int(round(vx0 + (vx1 - vx0) * i / steps))
            vy = int(round(vy0 + (vy1 - vy0) * i / steps))
            put_px(img, vx, vy, fol[6] if side == "left" else (fol[5] if side != "right" else fol[3]))

    # Dark leaf rosette center hub pocket under spires
    for hx, hy in [(12, 21), (13, 21), (18, 21), (19, 21), (11, 22), (20, 22)]:
        put_px(img, hx, hy, fol[1])

    # Helper to paint a pinecone-tapering violet lupine spire with pale tip cluster
    def paint_spire(y_top, spans):
        total_h = len(spans)
        for dy, (x0, x1) in enumerate(spans):
            y = y_top + dy
            w = x1 - x0 + 1
            is_pale_tip = dy <= 4
            is_transition = dy in (5, 6)

            if dy == 0:
                for x in range(x0, x1 + 1):
                    put_px(img, x, y, wht[0])
                continue

            if dy == total_h - 1:
                for x in range(x0, x1 + 1):
                    if x == x0 or x == x1:
                        put_px(img, x, y, ink[0])
                    else:
                        put_px(img, x, y, fol[2] if x == (x0 + x1) // 2 else ink[1])
                continue

            outline_col = wht[0] if is_pale_tip else ink[0]
            put_px(img, x0, y, outline_col)
            put_px(img, x1, y, outline_col)

            # Interior pinecone-like staggered whorl florets with 3/4 downward row curve
            cx = (x0 + x1) / 2.0
            for x in range(x0 + 1, x1):
                rel = (x - x0) / max(w - 1, 1)
                arch = 1 if abs(x - cx) <= 1.1 else 0
                tier = (dy - arch) // 2
                row_in_tier = (dy - arch) % 2
                bud_slot = (x + (tier % 2)) % 2

                if is_pale_tip:
                    # Clustered palest blossoms at the tip
                    if dy <= 2:
                        col = wht[6] if rel < 0.55 else wht[5]
                    else:
                        if bud_slot == 0 and row_in_tier == 0:
                            col = wht[6] if rel < 0.6 else wht[5]
                        elif rel < 0.45:
                            col = wht[5]
                        elif rel < 0.72:
                            col = pnk[5] if (x + dy) % 2 == 0 else wht[3]
                        else:
                            col = wht[1]
                elif is_transition:
                    # Upper transition buds from pale lilac-white into violet
                    if row_in_tier == 0 and bud_slot == 0:
                        col = wht[5] if rel < 0.45 else (wht[3] if rel < 0.75 else nav[5])
                    else:
                        col = nav[5] if rel < 0.45 else (nav[4] if rel < 0.75 else pnk[2])
                else:
                    # Pinecone-like whorled violet florets with top-left light and scale crevices
                    is_crevice = (row_in_tier == 1 and bud_slot == 1)
                    if is_crevice:
                        if dy >= total_h - 4 and abs(x - cx) < 0.8:
                            col = fol[2]
                        else:
                            col = ink[1] if rel >= 0.5 else rft[1]
                    elif row_in_tier == 0:
                        # Upper rounded cap of individual floret bud (3/4 top plane of each bud)
                        if rel < 0.38:
                            col = nav[5]
                        elif rel < 0.68:
                            col = nav[5] if bud_slot == 0 else nav[4]
                        else:
                            col = nav[3]
                    else:
                        # Lower belly of individual floret bud
                        if rel < 0.38:
                            col = nav[4]
                        elif rel < 0.68:
                            col = nav[3] if bud_slot == 0 else rft[1]
                        else:
                            col = nav[2] if dy < total_h - 3 else ink[1]
                put_px(img, x, y, col)

    # 1) Center-back tallest spire (y = 1..19)
    center_spans = [
        (15, 16),  # y=1
        (14, 17),  # y=2
        (14, 17),  # y=3
        (13, 18),  # y=4
        (13, 18),  # y=5
        (13, 18),  # y=6
        (12, 19),  # y=7
        (12, 19),  # y=8
        (12, 19),  # y=9
        (12, 19),  # y=10
        (12, 19),  # y=11
        (12, 19),  # y=12
        (12, 19),  # y=13
        (12, 19),  # y=14
        (12, 19),  # y=15
        (13, 18),  # y=16
        (13, 18),  # y=17
        (14, 17),  # y=18
        (14, 17),  # y=19
    ]
    paint_spire(1, center_spans)

    # 2) Left-front medium-tall spire (y = 4..20)
    left_spans = [
        (6, 7),    # y=4
        (5, 8),    # y=5
        (5, 8),    # y=6
        (5, 9),    # y=7
        (4, 9),    # y=8
        (4, 10),   # y=9
        (4, 10),   # y=10
        (4, 11),   # y=11
        (4, 11),   # y=12
        (4, 11),   # y=13
        (4, 11),   # y=14
        (4, 11),   # y=15
        (4, 11),   # y=16
        (5, 11),   # y=17
        (5, 10),   # y=18
        (6, 10),   # y=19
        (7, 10),   # y=20
    ]
    paint_spire(4, left_spans)

    # 3) Right-front medium spire (y = 5..21)
    right_spans = [
        (24, 25),  # y=5
        (23, 26),  # y=6
        (23, 26),  # y=7
        (22, 26),  # y=8
        (22, 27),  # y=9
        (21, 27),  # y=10
        (21, 27),  # y=11
        (20, 27),  # y=12
        (20, 27),  # y=13
        (20, 27),  # y=14
        (20, 27),  # y=15
        (20, 27),  # y=16
        (20, 27),  # y=17
        (20, 26),  # y=18
        (21, 26),  # y=19
        (21, 25),  # y=20
        (21, 24),  # y=21
    ]
    paint_spire(5, right_spans)

    return img


def draw_thistle_clump():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    mid = PAL["midori"]
    cwh = PAL["coolwhite"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    pnk = PAL["pink"]
    rft = PAL["rooftile"]

    # Ground contact shadow
    draw.polygon([(4, 28), (10, 26), (22, 26), (28, 28), (24, 30), (7, 30)], fill=ink[0])
    for sx, sy in [(3, 28), (29, 28), (5, 29), (26, 29), (8, 30), (23, 30)]:
        put_px(img, sx, sy, mid[0])

    # Helper for jagged silver-edged thistle rosette leaves
    def add_thistle_leaf(pts, spine_tips, silver_edges, midrib, lit_side):
        def fill_leaf(x, y):
            if lit_side == "left":
                return mid[4] if (x + y) % 4 != 0 else mid[3]
            if lit_side == "back":
                return mid[4] if x < 16 else mid[3]
            if lit_side == "center":
                return mid[4] if x <= 15 else mid[2]
            return mid[3] if y <= 22 else mid[2]

        draw_outlined_poly(img, pts, fill_leaf, mid[0])

        # Central midrib vein
        mx0, my0, mx1, my1 = midrib
        steps = max(abs(mx1 - mx0), abs(my1 - my0), 1)
        for i in range(steps + 1):
            mx = int(round(mx0 + (mx1 - mx0) * i / steps))
            my = int(round(my0 + (my1 - my0) * i / steps))
            put_px(img, mx, my, mid[5] if lit_side in ("left", "back") else mid[4])

        # Crisp silver-edged serrated margins inside leaf perimeter
        for ex, ey, bright in silver_edges:
            put_px(img, ex, ey, cwh[4] if bright == 2 else (cwh[3] if bright == 1 else cwh[2]))

        # Prickly silver spine tips anchored with coolwhite[0] outline
        for tx, ty, ix, iy, bright in spine_tips:
            put_px(img, tx, ty, cwh[0])
            put_px(img, ix, iy, cwh[5] if bright else cwh[3])

    # Back tier of jagged basal rosette (3/4 top plane of rosette)
    add_thistle_leaf(
        [(3, 17), (6, 15), (9, 17), (11, 15), (14, 19), (12, 22), (6, 21)],
        [(3, 17, 4, 17, True), (6, 15, 6, 16, True), (11, 15, 11, 16, True)],
        [(5, 16, 2), (7, 16, 2), (10, 16, 1), (5, 18, 2)],
        (5, 18, 12, 20),
        "left",
    )
    add_thistle_leaf(
        [(13, 19), (15, 14), (18, 16), (19, 20), (14, 21)],
        [(15, 14, 15, 15, True), (18, 16, 17, 17, False)],
        [(15, 16, 2), (16, 16, 1)],
        (15, 16, 16, 20),
        "back",
    )
    add_thistle_leaf(
        [(18, 19), (21, 15), (24, 17), (26, 15), (29, 17), (26, 21), (20, 22)],
        [(21, 15, 21, 16, False), (26, 15, 26, 16, False), (29, 17, 28, 17, False)],
        [(22, 16, 1), (25, 16, 1), (27, 17, 0)],
        (27, 18, 20, 20),
        "right",
    )

    # Wide jagged side leaves jutting left and right
    add_thistle_leaf(
        [(1, 22), (4, 19), (7, 20), (9, 18), (13, 21), (12, 25), (8, 25), (6, 23), (4, 25)],
        [
            (1, 22, 2, 22, True),
            (4, 19, 4, 20, True),
            (9, 18, 9, 19, True),
            (4, 25, 4, 24, True),
        ],
        [(3, 21, 2), (5, 20, 2), (8, 20, 2), (10, 19, 1), (3, 23, 1), (7, 24, 1)],
        (3, 22, 11, 22),
        "left",
    )
    add_thistle_leaf(
        [(19, 21), (23, 18), (25, 20), (28, 19), (30, 22), (28, 25), (26, 23), (24, 25), (20, 25)],
        [
            (30, 22, 29, 22, False),
            (28, 19, 28, 20, False),
            (23, 18, 23, 19, False),
            (28, 25, 28, 24, False),
        ],
        [(28, 21, 1), (27, 20, 1), (24, 20, 1), (22, 19, 1), (28, 23, 0), (25, 24, 0)],
        (28, 22, 21, 22),
        "right",
    )

    # Spiny green stems rising from the rosette center
    for y in range(15, 23):
        put_px(img, 9, y, fol[0])
        put_px(img, 10, y, fol[4])
        put_px(img, 11, y, fol[2])
        put_px(img, 12, y, fol[0])
    put_px(img, 8, 18, cwh[0])
    put_px(img, 9, 18, cwh[4])

    for y in range(18, 24):
        put_px(img, 21, y, fol[0])
        put_px(img, 22, y, fol[3])
        put_px(img, 23, y, fol[1])
        put_px(img, 24, y, fol[0])
    put_px(img, 25, 20, cwh[0])
    put_px(img, 24, 20, cwh[3])

    # Front overlapping jagged silver-edged rosette leaves
    add_thistle_leaf(
        [(4, 29), (4, 26), (7, 25), (9, 22), (14, 22), (13, 26), (11, 29), (8, 28)],
        [(4, 29, 5, 28, True), (4, 26, 5, 26, True), (11, 29, 11, 28, True)],
        [(6, 26, 2), (8, 24, 2), (6, 28, 1), (9, 27, 1), (12, 26, 1)],
        (6, 27, 12, 23),
        "left",
    )
    add_thistle_leaf(
        [(18, 22), (23, 22), (25, 25), (27, 26), (27, 29), (24, 28), (21, 29), (19, 26)],
        [(27, 29, 26, 28, False), (27, 26, 26, 26, False), (21, 29, 21, 28, False)],
        [(25, 26, 1), (24, 24, 1), (25, 28, 0), (22, 27, 0), (20, 26, 0)],
        (25, 27, 20, 23),
        "right",
    )
    add_thistle_leaf(
        [(13, 22), (18, 22), (19, 26), (20, 28), (16, 30), (15, 30), (11, 28), (12, 26)],
        [(11, 28, 12, 27, True), (20, 28, 19, 27, False), (15, 30, 15, 29, True)],
        [(13, 26, 2), (13, 28, 1), (16, 29, 1), (18, 28, 0), (18, 26, 1)],
        (15, 23, 15, 28),
        "center",
    )

    # Helper to draw a thistle head: chunky scaly green cup + flaring purple brush tuft
    def paint_thistle_head(cx, cup_y, brush_y):
        # 1) Chunky green involucre cup (8 rows tall, bulbous urn with diamond bract scales)
        cup_spans = [
            (cx - 4, cx + 4),  # dy=0: collar gripping brush
            (cx - 5, cx + 5),  # dy=1: upper plump shoulder
            (cx - 5, cx + 5),  # dy=2: widest scaly belly
            (cx - 5, cx + 5),  # dy=3: widest scaly belly
            (cx - 5, cx + 5),  # dy=4: lower belly
            (cx - 4, cx + 4),  # dy=5: rounded lower cup
            (cx - 3, cx + 3),  # dy=6: tapering cup base
            (cx - 2, cx + 2),  # dy=7: receptacle base into stem
        ]
        for dy, (x0, x1) in enumerate(cup_spans):
            y = cup_y + dy
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or dy == 7:
                    put_px(img, x, y, fol[0])
                    continue
                if dy == 0 and (x == x0 + 1 or x == x1 - 1):
                    put_px(img, x, y, fol[0])
                    continue

                rel = (x - x0) / max(x1 - x0, 1)
                # Overlapping diamond artichoke-like bract scale pattern
                scale_crevice = ((x + dy) % 3 == 0 and dy >= 1)
                scale_tip = ((x - dy) % 3 == 0 and 1 <= dy <= 4)
                if scale_crevice:
                    col = fol[1] if rel >= 0.35 else fol[2]
                elif scale_tip:
                    col = mos[4] if rel < 0.38 else (fol[5] if rel < 0.65 else fol[3])
                else:
                    if rel < 0.35:
                        col = fol[5] if dy <= 3 else fol[4]
                    elif rel < 0.7:
                        col = fol[4] if dy <= 3 else fol[3]
                    else:
                        col = fol[2] if dy <= 4 else fol[1]
                put_px(img, x, y, col)

        # Tiny outward spiny bract prickles on chunky cup sides
        put_px(img, cx - 6, cup_y + 2, fol[0])
        put_px(img, cx - 5, cup_y + 2, mos[4])
        put_px(img, cx + 6, cup_y + 2, fol[0])
        put_px(img, cx + 5, cup_y + 2, fol[3])

        # 2) Brush-shaped purple thistle tuft flaring out of the cup
        # Drawn over 9 rows (brush_y .. brush_y + 8), narrow at bottom collar, wide flared top
        brush_spans = [
            None,              # dy=0: jagged feathery bristle tips
            (cx - 5, cx + 5),  # dy=1: upper crown
            (cx - 6, cx + 6),  # dy=2: wide brush flare (3/4 top plane)
            (cx - 6, cx + 6),  # dy=3: wide brush flare (3/4 top plane)
            (cx - 6, cx + 6),  # dy=4: front bristle fan begins
            (cx - 5, cx + 5),  # dy=5: tapering inward toward cup
            (cx - 5, cx + 5),  # dy=6: tapering inward
            (cx - 4, cx + 4),  # dy=7: gripped inside cup collar
            (cx - 3, cx + 3),  # dy=8: curved 3/4 seating inside cup rim
        ]

        # Feathery top crown peaks at dy=0
        peaks = [cx - 4, cx - 2, cx, cx + 2, cx + 4]
        for px_x in peaks:
            put_px(img, px_x, brush_y, pnk[0])

        for dy in range(1, 9):
            y = brush_y + dy
            x0, x1 = brush_spans[dy]
            for x in range(x0, x1 + 1):
                is_side = (x == x0 or x == x1)
                is_top_outline = (dy == 1 and (x - cx) not in (-4, -2, 0, 2, 4))
                is_bottom_collar = (dy == 8) or (dy == 7 and (x == x0 or x == x1))
                if is_side or is_top_outline or is_bottom_collar:
                    put_px(img, x, y, pnk[0])
                    continue

                rel = (x - x0) / max(x1 - x0, 1)
                if dy <= 3:
                    # Fluffy oval 3/4 top plane of purple brush filaments
                    speck = (x * 3 + dy * 5) % 4
                    if rel < 0.42:
                        col = pnk[5] if speck in (0, 1) else pnk[4]
                    elif rel < 0.75:
                        col = pnk[4] if speck != 0 else pnk[3]
                    else:
                        col = pnk[3] if speck != 0 else pnk[2]
                else:
                    # Striated fanning brush bristles descending into green cup
                    strand = (x + (1 if dy <= 5 and x < cx else 0)) % 2
                    if rel < 0.35:
                        col = pnk[4] if (strand == 0 and dy <= 5) else pnk[3]
                    elif rel < 0.68:
                        col = pnk[3] if strand == 0 else pnk[2]
                    else:
                        col = pnk[1] if strand == 0 else rft[1]
                put_px(img, x, y, col)

        # Crisp dark cup rim front teeth overlapping bottom of purple brush in 3/4 view
        for rx in [cx - 3, cx - 1, cx + 1, cx + 3]:
            put_px(img, rx, cup_y + 1, mos[4] if rx < cx else fol[4])
            put_px(img, rx, cup_y, fol[0])

    # Left taller primary thistle head & right-front secondary thistle head
    paint_thistle_head(cx=10, cup_y=9, brush_y=1)
    paint_thistle_head(cx=23, cup_y=13, brush_y=5)

    return img


def draw_birch_polypore():
    # Exact 32x16 px: fallen sheet of white birch bark curling inward at both ends,
    # showing cinnamon spirals above a ragged dark underside.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wht = PAL["white"]
    kin = PAL["kinari"]
    stn = PAL["stone"]
    flw = PAL["floorwood"]
    dkw = PAL["darkwood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    W0, W1, W2, W3, W4, W5, W6 = wht
    K4 = kin[4]
    LN = stn[1]
    C0, C1, C2, C3, C4, C5 = flw
    R0, R1, R2, R3, R4, _ = dkw
    S0 = ink[0]
    S1 = asp[0]

    # 1) Ground contact shadow (y = 13..15, opaque dark shades)
    draw.rectangle([4, 13, 27, 14], fill=S0)
    for sx, sy, col in [
        (3, 14, S1), (28, 14, S1),
        (5, 15, S0), (6, 15, S1),
        (9, 15, S0), (10, 15, S0), (11, 15, S1),
        (14, 15, S0), (15, 15, S0), (16, 15, S1),
        (19, 15, S0), (20, 15, S1),
        (24, 15, S0), (25, 15, S0), (26, 15, S1),
    ]:
        put_px(img, sx, sy, col)

    # 2) Ragged dark underside (y = 10..14, torn fibrous dark bark teeth)
    draw.polygon([(3, 10), (28, 10), (28, 12), (3, 12)], fill=R1)
    hspan(img, 11, 4, 27, R2)

    # Irregular ragged teeth & notches hanging from dark underside
    ragged_columns = {
        3:  [R0, R1, R0],
        4:  [R1, R2, R1, R0],
        5:  [R2, R3, R2, R0],
        6:  [R2, R2, R0],
        7:  [R1, R0],
        8:  [R2, R1, R0],
        9:  [R2, R3, R2, R1, R0],
        10: [R3, R4, R2, R1, R0],
        11: [R2, R2, R1, R0],
        12: [R1, R0],
        13: [R2, R1, R0],
        14: [R2, R3, R2, R1, R0],
        15: [R3, R3, R2, R1, R0],
        16: [R2, R1, R0],
        17: [R1, R0],
        18: [R2, R1, R0],
        19: [R2, R3, R2, R0],
        20: [R2, R2, R1, R0],
        21: [R1, R1, R0],
        22: [R1, R0],
        23: [R2, R1, R0],
        24: [R2, R2, R1, R1, R0],
        25: [R2, R3, R2, R1, R0],
        26: [R1, R2, R1, R0],
        27: [R1, R1, R0],
        28: [R0, R1, R0],
    }
    for x, cols in ragged_columns.items():
        for idx, col in enumerate(cols):
            put_px(img, x, 10 + idx, col)

    # 3) White birch bark sheet top plane & central arched front face (x = 9..22, y = 1..10)
    # Top outline + tiny papery bark curl at x = 13..16
    hspan(img, 2, 3, 12, W0)
    hspan(img, 2, 17, 28, W0)
    hspan(img, 1, 13, 16, W0)
    put_px(img, 12, 2, W0)
    put_px(img, 13, 2, W6)
    put_px(img, 14, 2, W6)
    put_px(img, 15, 2, K4)
    put_px(img, 16, 2, K4)
    put_px(img, 17, 2, W0)

    # Top plane of white birch bark sheet (y = 3..5, ~36% of object height)
    hspan(img, 3, 3, 14, W6)
    hspan(img, 3, 15, 20, W5)
    hspan(img, 3, 21, 25, W4)
    hspan(img, 3, 26, 28, W3)
    put_px(img, 2, 3, W0)
    put_px(img, 29, 3, W0)
    # Top-plane foreshortened birch lenticels
    put_px(img, 18, 3, W1)
    put_px(img, 19, 3, W0)

    hspan(img, 4, 10, 14, W6)
    hspan(img, 4, 15, 18, W5)
    hspan(img, 4, 19, 21, W4)
    put_px(img, 11, 4, W1)
    put_px(img, 12, 4, W0)

    hspan(img, 5, 10, 15, W5)
    hspan(img, 5, 16, 21, W4)

    # Front face of central white birch bark sheet (y = 6..10, x = 10..21)
    hspan(img, 6, 10, 14, W4)
    hspan(img, 6, 15, 21, W3)
    put_px(img, 16, 6, LN)
    put_px(img, 17, 6, LN)
    put_px(img, 18, 6, W0)

    hspan(img, 7, 10, 16, W3)
    hspan(img, 7, 17, 21, W2)
    put_px(img, 11, 7, W0)
    put_px(img, 12, 7, LN)
    put_px(img, 13, 7, LN)

    hspan(img, 8, 10, 14, W3)
    hspan(img, 8, 15, 18, W2)
    hspan(img, 8, 19, 21, W1)
    put_px(img, 15, 8, W0)
    put_px(img, 16, 8, LN)
    put_px(img, 17, 8, W0)

    # Torn lower lip of white front bark with subtle glimpse of cinnamon inner cambium
    row9_mid = [W0, W1, W2, W2, W2, W1, W0, W0, C3, W0, W1, W0]
    for dx, col in enumerate(row9_mid):
        put_px(img, 10 + dx, 9, col)
    put_px(img, 11, 10, C3)
    put_px(img, 12, 10, C2)
    put_px(img, 13, 10, W0)
    put_px(img, 14, 10, W0)
    put_px(img, 15, 10, W0)
    put_px(img, 20, 10, W0)

    # 4) Left inward curl: white outer skin wrapping around a 2-turn clockwise cinnamon spiral
    left_curl_rows = {
        4:  [W0, W6, W5, C5, C5, C4, C4, W4, W5],
        5:  [W0, W5, C5, C1, C0, C0, C4, C3, W0],
        6:  [W0, W5, C4, C0, C5, C4, C0, C3, C0],
        7:  [W0, W4, C4, C0, C4, C0, C0, C2, C0],
        8:  [W0, W3, C3, C1, C3, C3, C2, C2, C0],
        9:  [W0, W2, C3, C2, C1, C0, C0, C0, R1],
        10: [None, W0, W1, C2, C2, C1, C0, R1, R2],
    }
    for y, cols in left_curl_rows.items():
        for dx, col in enumerate(cols):
            if col is not None:
                put_px(img, 1 + dx, y, col)
    put_px(img, 3, 11, W0)

    # 5) Right inward curl: white outer skin wrapping around a 2-turn counter-clockwise cinnamon spiral
    right_curl_rows = {
        4:  [W4, W3, C4, C5, C4, C3, W3, W2, W0],
        5:  [W0, C4, C3, C0, C0, C1, C3, W2, W0],
        6:  [C0, C4, C0, C5, C3, C0, C3, W2, W0],
        7:  [C0, C3, C0, C0, C3, C0, C2, W1, W0],
        8:  [C0, C3, C3, C2, C2, C1, C2, W1, W0],
        9:  [R1, C0, C0, C0, C1, C2, C2, W1, W0],
        10: [R2, R1, C0, C1, C2, C1, W1, W0, None],
    }
    for y, cols in right_curl_rows.items():
        for dx, col in enumerate(cols):
            if col is not None:
                put_px(img, 22 + dx, y, col)
    put_px(img, 28, 11, W0)

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_pixels = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(16034)
    _ = math.pi  # ensure math module valid and available

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_path_root = pathlib.Path(out_dir)

    sprites = [
        ("fa-wild-lupine-spires", 32, 32, draw_lupine_spires()),
        ("fa-wild-thistle-clump", 32, 32, draw_thistle_clump()),
        ("fa-golden-birch-polypore", 32, 16, draw_birch_polypore()),
    ]

    for sprite_id, w, h, sprite_img in sprites:
        validate_sprite(sprite_img, w, h, sprite_id)
        save_path = os.path.join(str(out_path_root), f"{sprite_id}.png")
        sprite_img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()