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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def stamp_template(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put_px(img, ox + dx, oy + dy, cmap[ch])


def seg_capsule_field(
    px: float,
    py: float,
    x0: float,
    y0: float,
    r0: float,
    x1: float,
    y1: float,
    r1: float,
) -> tuple[float, float, float, float]:
    vx = x1 - x0
    vy = y1 - y0
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        t = 0.0
    else:
        t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / l2))
    cx = x0 + t * vx
    cy = y0 + t * vy
    rad = r0 + t * (r1 - r0)
    dx = px - cx
    dy = py - cy
    dist = math.hypot(dx, dy)
    return dist - rad, dx, dy, rad


def draw_split_watermelon_vine() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    grn = PAL["green"]
    pnk = PAL["pink"]
    crm = PAL["cream"]
    mos = PAL["moss"]
    ink = PAL["ink"]
    sol = PAL["soil"]
    wod = PAL["wood"]
    dkw = PAL["darkwood"]

    # Ground contact shadow under vine leaves and split melon
    draw.line([(3, 13), (7, 13)], fill=sol[0])
    draw.line([(4, 13), (6, 13)], fill=ink[0])
    draw.line([(4, 14), (6, 14)], fill=sol[0])

    draw.line([(8, 13), (28, 13)], fill=sol[0])
    draw.line([(10, 13), (26, 13)], fill=ink[0])
    draw.line([(9, 14), (27, 14)], fill=sol[0])
    draw.line([(11, 14), (25, 14)], fill=ink[0])

    leaf_map = {
        "O": fol[0],
        "1": fol[1],
        "2": fol[2],
        "3": fol[3],
        "4": fol[4],
        "5": fol[5],
        "6": fol[6],
    }

    # Upper ground vine leaf
    upper_leaf = [
        "..OOO..",
        ".O564O.",
        "O55434O",
        "O4433O.",
        ".O32O..",
        "..OO...",
    ]
    stamp_template(img, 1, 2, upper_leaf, leaf_map)

    # Curly vine tendril and short stem leading into left melon pole
    for tx, ty, tc in [
        (1, 7, fol[0]),
        (2, 7, fol[4]),
        (1, 8, fol[3]),
        (1, 9, fol[0]),
        (2, 9, fol[2]),
        (3, 8, fol[1]),
    ]:
        put_px(img, tx, ty, tc)

    draw.rectangle([4, 6, 8, 8], fill=fol[0])
    draw.line([(4, 7), (8, 7)], fill=fol[4])
    put_px(img, 5, 6, fol[5])
    put_px(img, 6, 6, fol[5])
    put_px(img, 7, 7, fol[3])

    # Lower front ground vine leaf
    lower_leaf = [
        "..OOO..",
        ".O554O.",
        "O54432O",
        ".O332O.",
        "..O2O..",
        "...O...",
    ]
    stamp_template(img, 2, 8, lower_leaf, leaf_map)

    # Melon dome horizontal bounds per row (y = 1..13)
    x_min: dict[int, int] = {}
    x_max: dict[int, int] = {}
    for y in range(1, 14):
        dy = (y - 7.0) / 6.5
        span = math.sqrt(max(0.0, 1.0 - dy * dy))
        x_min[y] = int(round(18.0 - 10.2 * span))
        x_max[y] = int(round(19.5 + 10.5 * span))

    # Render striped 3/4 top-down melon rind dome
    for y in range(1, 14):
        for x in range(x_min[y], x_max[y] + 1):
            is_outline = (
                y == 1
                or y == 13
                or x == x_min[y]
                or x == x_max[y]
                or x < x_min[y - 1]
                or x > x_max[y - 1]
                or x < x_min[y + 1]
                or x > x_max[y + 1]
            )
            if is_outline:
                put_px(img, x, y, fol[0])
                continue

            # 3/4 top-down cylindrical/spherical illumination (top-left light)
            nx = (x - 18.8) / 11.0
            ny = (y - 7.0) / 6.2
            light = -0.45 * nx - 0.85 * ny

            # Curved longitudinal watermelon stripes converging toward poles (8,7) and (30,7)
            pole_factor = max(0.25, 1.0 - nx * nx * 0.65)
            rel_y = (y - 7.0) / pole_factor
            jag = ((x * 3 + y) % 3 == 0) * 0.45 - 0.2
            s_val = rel_y + jag
            is_stripe = (
                (-4.4 <= s_val <= -2.7)
                or (-0.8 <= s_val <= 0.7)
                or (2.8 <= s_val <= 4.5)
            )

            if is_stripe:
                if light > 0.35:
                    col = grn[2]
                elif light > -0.05:
                    col = grn[1]
                elif light > -0.45:
                    col = fol[1]
                else:
                    col = fol[0]
            else:
                if light > 0.52:
                    col = fol[6]
                elif light > 0.22:
                    col = fol[5]
                elif light > -0.10:
                    col = fol[4]
                elif light > -0.42:
                    col = fol[3]
                else:
                    col = fol[2]
            put_px(img, x, y, col)

    # Small blossom scar button on right melon pole
    put_px(img, 30, 6, fol[0])
    put_px(img, 30, 7, wod[1])
    put_px(img, 29, 7, wod[3])
    put_px(img, 30, 8, fol[0])

    # Split crack apex at top surface
    put_px(img, 17, 1, fol[0])
    put_px(img, 18, 1, fol[0])
    put_px(img, 16, 2, mos[5])
    put_px(img, 17, 2, crm[5])
    put_px(img, 18, 2, crm[4])
    put_px(img, 19, 2, mos[4])

    split_l = {3: 17, 4: 16, 5: 16, 6: 15, 7: 15, 8: 14, 9: 14, 10: 13, 11: 13, 12: 14}
    split_r = {3: 18, 4: 19, 5: 20, 6: 20, 7: 21, 8: 22, 9: 23, 10: 24, 11: 24, 12: 23}

    # Curled rind edges and triangular wedge of bright pink flesh
    for y in range(3, 13):
        xl = split_l[y]
        xr = split_r[y]

        # Left curled pale inner rind edge
        put_px(img, xl - 1, y, crm[6] if y <= 6 else (crm[5] if y <= 10 else crm[4]))
        put_px(img, xl - 2, y, mos[5] if y <= 8 else (fol[6] if y <= 10 else mos[4]))
        if y >= 9:
            put_px(img, xl - 3, y, fol[4] if y <= 10 else fol[3])

        # Right curled pale inner rind edge
        put_px(img, xr + 1, y, crm[5] if y <= 6 else (crm[4] if y <= 10 else crm[3]))
        put_px(img, xr + 2, y, mos[5] if y <= 7 else (mos[4] if y <= 10 else mos[3]))
        if y >= 9:
            put_px(img, xr + 3, y, fol[3] if y <= 10 else fol[2])

        # Bright pink triangular flesh wedge with 3D ridge and cleft shading
        ridge_x = 17 + (y - 3) // 3
        for x in range(xl, xr + 1):
            if y == 3:
                pcol = pnk[2] if x == xl else pnk[4]
            elif x == xl:
                pcol = pnk[1] if y <= 6 else pnk[2]
            elif x == xr or y == 12:
                pcol = pnk[2] if (x == xr and y >= 9) else pnk[3]
                if y == 12 and x >= ridge_x:
                    pcol = pnk[2]
            elif x == xl + 1 and y <= 9:
                pcol = pnk[5] if y <= 7 else pnk[4]
            elif x <= ridge_x and y <= 10:
                pcol = pnk[5] if (y <= 5 and x == ridge_x) else pnk[4]
            elif x <= ridge_x + 2:
                pcol = pnk[3]
            else:
                pcol = pnk[3] if y <= 8 else pnk[2]
            put_px(img, x, y, pcol)

    # Flared curl tips at bottom corners of split rind + dark pink flesh outline
    for cx, cy, cc in [
        (11, 12, fol[0]),
        (12, 12, mos[4]),
        (13, 12, crm[4]),
        (12, 13, fol[0]),
        (13, 13, fol[0]),
        (24, 12, crm[3]),
        (25, 12, mos[3]),
        (26, 12, fol[0]),
        (24, 13, fol[0]),
        (25, 13, fol[0]),
    ]:
        put_px(img, cx, cy, cc)

    for x in range(14, 24):
        put_px(img, x, 13, pnk[0])

    # Crisp dark watermelon seeds and wet flesh highlights
    for sx, sy in [(17, 6), (19, 8), (16, 9), (21, 10), (18, 11)]:
        put_px(img, sx, sy, dkw[0])
    for hx, hy in [(18, 6), (17, 9), (20, 8)]:
        put_px(img, hx, hy, pnk[5])

    return img


def draw_birch_fork_nest() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wht = PAL["white"]
    stn = PAL["stone"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    dkw = PAL["darkwood"]
    flw = PAL["floorwood"]
    strw = PAL["straw"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    sol = PAL["soil"]

    # Three connected limb segments forming the fallen Y-forked white birch limb
    segs = [
        (5.8, 5.5, 4.0, 15.5, 14.5, 4.3),   # Main upper-left fallen limb
        (13.8, 15.2, 3.6, 6.8, 26.5, 3.0),  # Left splayed branch end
        (17.2, 14.8, 3.6, 26.5, 24.5, 3.0), # Right splayed branch end
    ]

    # Soft opaque ground contact shadow shifted (+1, +2) beneath fallen limb
    for y in range(2, 31):
        for x in range(2, 31):
            best_d = 999.0
            for x0, y0, r0, x1, y1, r1 in segs:
                d, _, _, _ = seg_capsule_field(x - 0.8, y - 2.2, x0, y0, r0, x1, y1, r1)
                if d < best_d:
                    best_d = d
            if best_d <= -0.8:
                put_px(img, x, y, ink[0])
            elif best_d <= 0.15:
                put_px(img, x, y, sol[0])

    # Extra shadow under fork nest center
    draw.ellipse([10, 19, 23, 24], fill=ink[0])

    # Smooth union 3/4 cylindrical rendering of white birch bark
    limb_interior: set[tuple[int, int]] = set()
    for y in range(1, 31):
        for x in range(1, 31):
            best_d = 999.0
            best_info = (0.0, 0.0, 1.0)
            for x0, y0, r0, x1, y1, r1 in segs:
                d, dx, dy, rad = seg_capsule_field(x, y, x0, y0, r0, x1, y1, r1)
                if d < best_d:
                    best_d = d
                    best_info = (dx, dy, rad)
            if best_d <= 0.0:
                if best_d > -1.08:
                    put_px(img, x, y, wht[0])
                else:
                    limb_interior.add((x, y))
                    dx, dy, rad = best_info
                    nx = dx / max(1.0, rad)
                    ny = dy / max(1.0, rad)
                    lit = -0.52 * nx - 0.85 * ny
                    if lit > 0.36:
                        bcol = wht[6]
                    elif lit > 0.08:
                        bcol = wht[5]
                    elif lit > -0.20:
                        bcol = wht[4]
                    elif lit > -0.48:
                        bcol = wht[3]
                    elif lit > -0.72:
                        bcol = wht[2]
                    else:
                        bcol = wht[1]
                    put_px(img, x, y, bcol)

    # Helper to draw 3/4 oval cut/snapped wood cross-sections at limb ends
    def draw_wood_end(cx: float, cy: float, rx: float, ry: float) -> None:
        for wy in range(int(cy - ry - 2), int(cy + ry + 3)):
            for wx in range(int(cx - rx - 2), int(cx + rx + 3)):
                ndx = (wx - cx) / rx
                ndy = (wy - cy) / ry
                r = math.hypot(ndx, ndy)
                if r <= 1.05:
                    limb_interior.discard((wx, wy))
                    if r > 0.76:
                        put_px(img, wx, wy, ced[0])
                    elif r < 0.24:
                        put_px(img, wx, wy, ced[2])
                    else:
                        wlit = -0.5 * ndx - 0.7 * ndy
                        if wlit > 0.25:
                            put_px(img, wx, wy, crm[4] if r < 0.52 else ced[6])
                        elif wlit > -0.15:
                            put_px(img, wx, wy, ced[5])
                        else:
                            put_px(img, wx, wy, ced[3])

    # Upper-left broken trunk end and two bottom splayed branch ends
    draw_wood_end(4.8, 5.2, 2.2, 3.0)
    draw_wood_end(6.4, 26.8, 2.6, 2.1)
    draw_wood_end(26.8, 24.8, 2.3, 2.4)

    # Characteristic horizontal dark birch bark lenticels and small bark curls
    lenticels = [
        (8, 4, 2),
        (7, 7, 3),
        (10, 6, 2),
        (9, 9, 3),
        (12, 11, 2),
        (10, 19, 2),
        (7, 21, 3),
        (9, 23, 2),
        (5, 24, 2),
        (21, 17, 2),
        (22, 19, 3),
        (24, 21, 2),
        (22, 22, 2),
    ]
    for lx, ly, lspan in lenticels:
        for i in range(lspan):
            if (lx + i, ly) in limb_interior:
                put_px(img, lx + i, ly, wod[0] if i == 0 else stn[0])
        if (lx + lspan, ly) in limb_interior:
            put_px(img, lx + lspan, ly, wht[1])

    # Small peeling papery bark curls on upper trunk and right splayed branch
    put_px(img, 12, 4, wht[6])
    put_px(img, 13, 4, wht[5])
    put_px(img, 12, 5, stn[1])
    put_px(img, 24, 17, wht[6])
    put_px(img, 24, 18, stn[1])

    # Occlusion shadow on birch fork crotch immediately beneath the twig nest
    for y in range(18, 23):
        for x in range(10, 24):
            ndx = (x - 16.5) / 6.5
            ndy = (y - 19.5) / 2.8
            if ndx * ndx + ndy * ndy <= 1.0 and (x, y) in limb_interior:
                put_px(img, x, y, stn[1] if ndy < 0.4 else wht[0])

    # Empty ochre twig nest sitting in the Y-fork (x = 9..24, y = 9..21)
    nest_cx = 16.5
    nest_mask: set[tuple[int, int]] = set()
    for y in range(9, 22):
        if y <= 14:
            rx = 7.1
            ndy = (y - 12.2) / 3.2
            span = math.sqrt(max(0.0, 1.0 - ndy * ndy)) * rx
        else:
            t = (y - 14.0) / 7.2
            span = 7.1 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
        if span >= 0.8:
            x0 = int(round(nest_cx - span))
            x1 = int(round(nest_cx + span))
            for x in range(x0, x1 + 1):
                nest_mask.add((x, y))

    # Base ochre shading and dark twig outline of nest cup
    for x, y in nest_mask:
        is_edge = any(
            (x + ox, y + oy) not in nest_mask
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_edge:
            put_px(img, x, y, strw[0] if (x + y) % 2 == 0 else flw[0])
        else:
            nx = (x - nest_cx) / 7.0
            ny = (y - 14.5) / 6.5
            lit = -0.55 * nx - 0.75 * ny
            if lit > 0.38:
                ncol = yel[3]
            elif lit > 0.12:
                ncol = flw[4]
            elif lit > -0.15:
                ncol = yel[2]
            elif lit > -0.42:
                ncol = flw[3]
            else:
                ncol = flw[2]
            put_px(img, x, y, ncol)

    # Explicit criss-crossing woven ochre twigs across the front cup and top rim
    twigs = [
        [(10, 11), (11, 10), (12, 10), (13, 9)],
        [(14, 9), (15, 9), (16, 10)],
        [(18, 9), (19, 10), (20, 10), (21, 11)],
        [(10, 14), (11, 14), (12, 15), (13, 15)],
        [(12, 14), (13, 14), (14, 15), (15, 15), (16, 15)],
        [(16, 15), (17, 15), (18, 14), (19, 14)],
        [(19, 15), (20, 15), (21, 14), (22, 13)],
        [(10, 16), (11, 17), (12, 17), (13, 16), (14, 16)],
        [(13, 18), (14, 17), (15, 17), (16, 18), (17, 18)],
        [(17, 17), (18, 16), (19, 16), (20, 17)],
        [(19, 18), (20, 18), (21, 17), (22, 16)],
        [(12, 19), (13, 19), (14, 20), (15, 19)],
        [(16, 20), (17, 19), (18, 19), (19, 20)],
    ]
    for idx, pts in enumerate(twigs):
        for px, py in pts:
            if (px, py) in nest_mask:
                if py <= 11 or px <= 14:
                    tcol = yel[4] if (idx % 3 == 0 and px <= 15) else strw[4]
                elif px <= 18:
                    tcol = yel[3] if idx % 2 == 0 else flw[4]
                else:
                    tcol = strw[2] if idx % 2 == 0 else flw[3]
                put_px(img, px, py, tcol)
                if (px, py + 1) in nest_mask and py >= 14:
                    put_px(img, px, py + 1, flw[1] if px < 19 else flw[0])

    # Protruding twig tips poking 1-2px outside the woven nest perimeter
    twig_tips = [
        (8, 12, strw[0]),
        (9, 12, yel[3]),
        (8, 15, flw[0]),
        (9, 15, flw[4]),
        (9, 18, strw[0]),
        (10, 18, yel[2]),
        (24, 11, strw[0]),
        (23, 12, yel[3]),
        (24, 15, flw[3]),
        (25, 15, flw[0]),
        (23, 18, flw[2]),
        (24, 19, flw[0]),
    ]
    for tx, ty, tc in twig_tips:
        put_px(img, tx, ty, tc)

    # Dark empty concave nest bowl visible inside the rim above both splayed ends
    bowl_cx = 16.5
    bowl_cy = 12.0
    bowl_rx = 4.4
    bowl_ry = 1.9
    for y in range(10, 15):
        for x in range(12, 22):
            ndx = (x - bowl_cx) / bowl_rx
            ndy = (y - bowl_cy) / bowl_ry
            r = math.hypot(ndx, ndy)
            if r <= 1.0:
                # Top-left overhanging rim casts deep shadow; inner lower-right catches faint light
                if ndx < 0.15 and ndy < 0.25:
                    ccol = dkw[0]
                elif ndx < 0.45 and ndy < 0.55:
                    ccol = wod[0]
                elif ndx > 0.55 and ndy > -0.2:
                    ccol = strw[1] if r > 0.72 else flw[1]
                else:
                    ccol = flw[0] if (x + y) % 2 == 0 else wod[1]
                put_px(img, x, y, ccol)

    return img


def draw_wild_red_currant_spray() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    mos = PAL["moss"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    red = PAL["red"]
    pnk = PAL["pink"]
    ink = PAL["ink"]
    sol = PAL["soil"]

    # Ground contact shadow under low fallen bough, leaves, and spilled berry clusters
    draw.line([(2, 12), (8, 12)], fill=sol[0])
    draw.line([(3, 13), (7, 13)], fill=ink[0])
    draw.line([(25, 10), (29, 10)], fill=sol[0])
    draw.line([(26, 11), (28, 11)], fill=ink[0])

    # Shadows under front-spilling berry clusters 1 and 2
    draw.line([(8, 13), (16, 13)], fill=ink[0])
    draw.line([(8, 14), (16, 14)], fill=sol[0])
    draw.line([(9, 14), (15, 14)], fill=ink[0])

    draw.line([(18, 13), (26, 13)], fill=ink[0])
    draw.line([(18, 14), (26, 14)], fill=sol[0])
    draw.line([(19, 14), (25, 14)], fill=ink[0])

    leaf_map = {
        "O": fol[0],
        "1": fol[1],
        "2": fol[2],
        "3": fol[3],
        "4": fol[4],
        "5": fol[5],
        "6": fol[6],
    }

    # Back 3-lobed currant leaves rising from the forked bough
    leaf_up_left = [
        "..OO..OO.",
        ".O65OO54O",
        "O6555443O",
        ".O45433O.",
        "..O332O..",
        "...OOO...",
    ]
    stamp_template(img, 4, 1, leaf_up_left, leaf_map)

    leaf_up_mid = [
        "...OO..OO",
        ".OO56OO5O",
        "O5655444O",
        "O445433O.",
        ".OO332O..",
        "...OOO...",
    ]
    stamp_template(img, 14, 1, leaf_up_mid, leaf_map)

    # Fallen woody currant bough lying low across ground and forking right
    def draw_wood_branch(pts: list[tuple[int, int]], thick: int = 3) -> None:
        branch_px: set[tuple[int, int]] = set()
        for px, py in pts:
            for dy in range(thick):
                branch_px.add((px, py + dy))
        for bx, by in branch_px:
            is_edge = any(
                (bx + ox, by + oy) not in branch_px
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            if is_edge:
                put_px(img, bx, by, wod[0])
            else:
                if (bx, by - 1) not in branch_px or (bx, by - 2) not in branch_px:
                    put_px(img, bx, by, wod[5] if bx < 14 else wod[4])
                else:
                    put_px(img, bx, by, wod[3])

    main_stem = [
        (2, 6), (3, 6), (4, 6), (5, 6), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5), (11, 5)
    ]
    upper_fork = [
        (11, 4), (12, 4), (13, 4), (14, 4), (15, 4), (16, 4),
        (17, 4), (18, 4), (19, 4), (20, 4), (21, 4), (22, 4), (23, 4)
    ]
    lower_fork = [
        (10, 6), (11, 6), (12, 6), (13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7)
    ]
    draw_wood_branch(upper_fork, thick=3)
    draw_wood_branch(lower_fork, thick=3)
    draw_wood_branch(main_stem, thick=4)

    # Snapped woody base on far left of fallen bough
    for wx, wy, wc in [
        (1, 6, ced[0]),
        (1, 7, ced[5]),
        (2, 7, ced[4]),
        (1, 8, ced[3]),
        (2, 8, wod[4]),
        (1, 9, wod[0]),
    ]:
        put_px(img, wx, wy, wc)

    # Fore and tip 3-lobed green currant leaves
    leaf_right = [
        "....OO...",
        "...O56O..",
        ".OO455O..",
        "O55564OO.",
        "O4455565O",
        ".OO3445O.",
        "...O234O.",
        "...O22O..",
        "....OO...",
    ]
    stamp_template(img, 22, 2, leaf_right, leaf_map)

    leaf_low_left = [
        "..OOOO.",
        ".O5644O",
        "O5443O.",
        ".O323O.",
        "..OOO..",
    ]
    stamp_template(img, 2, 8, leaf_low_left, leaf_map)

    leaf_mid_tuck = [
        ".OOOO.",
        "O4543O",
        "O3432O",
        ".O22O.",
        "..OO..",
    ]
    stamp_template(img, 15, 6, leaf_mid_tuck, leaf_map)

    # Slender green raceme pedicels suspending the two fruit clusters from the fork
    for sx, sy, sc in [
        (11, 5, mos[4]),
        (11, 6, mos[3]),
        (20, 5, mos[4]),
        (21, 5, mos[3]),
    ]:
        put_px(img, sx, sy, sc)

    # Helper to render a heavy cluster of plump glossy red currant berries
    def draw_berry_cluster(
        centers: list[tuple[int, int]],
        gleam_centers: set[tuple[int, int]],
    ) -> None:
        cluster_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for cx, cy in centers:
            # 12-pixel cornerless 4x4 sphere stamped back-to-front
            border = [
                (cx, cy - 1), (cx + 1, cy - 1),
                (cx - 1, cy), (cx + 2, cy),
                (cx - 1, cy + 1), (cx + 2, cy + 1),
                (cx, cy + 2), (cx + 1, cy + 2),
            ]
            for bx, by in border:
                cluster_map[(bx, by)] = red[1]
            hi = pnk[5] if (cx, cy) in gleam_centers else red[5]
            cluster_map[(cx, cy)] = hi
            cluster_map[(cx + 1, cy)] = red[4]
            cluster_map[(cx, cy + 1)] = red[3]
            cluster_map[(cx + 1, cy + 1)] = red[2]

        # Enforce darkest ramp shade red[0] around entire outer silhouette of cluster
        for (px, py), col in list(cluster_map.items()):
            is_outer = any(
                (px + ox, py + oy) not in cluster_map
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            if is_outer:
                put_px(img, px, py, red[0])
            else:
                put_px(img, px, py, col)

    # Cluster 1 (left-center, spilling forward onto ground toward viewer)
    cluster_1 = [
        (11, 7),
        (9, 9),
        (13, 9),
        (8, 11),
        (14, 11),
        (11, 11),
    ]
    draw_berry_cluster(cluster_1, gleam_centers={(11, 7), (11, 11)})

    # Cluster 2 (right-center, spilling forward onto ground toward viewer)
    cluster_2 = [
        (21, 6),
        (19, 8),
        (23, 8),
        (25, 10),
        (19, 11),
        (22, 11),
    ]
    draw_berry_cluster(cluster_2, gleam_centers={(21, 6), (22, 11)})

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-watermelon-vine", (32, 16), draw_split_watermelon_vine()),
        ("fa-birch-fork-nest", (32, 32), draw_birch_fork_nest()),
        ("fa-wild-red-currant-spray", (32, 16), draw_wild_red_currant_spray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()