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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def put_list(img, coords, col):
    for x, y in coords:
        put_px(img, x, y, col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, col)


def draw_scree_fan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    aka = P["aka"]
    soil = P["soil"]
    brick = P["brick"]

    # Contact shadow & soil wedge bed
    draw.polygon([(8, 6), (23, 6), (29, 13), (27, 15), (4, 15), (2, 13)], fill=soil[0])
    draw.polygon([(9, 7), (22, 7), (27, 12), (25, 14), (6, 14), (4, 12)], fill=soil[1])
    hline(img, 7, 11, 8, soil[2])
    hline(img, 20, 23, 9, soil[2])
    put_list(img, [(12, 13), (19, 13), (9, 11), (22, 11)], brick[1])

    # Back large angular rust-red slab (x=9..22, y=1..9)
    # Outline
    draw.polygon([
        (12, 1), (19, 1), (22, 3), (22, 7), (19, 9), (11, 9), (9, 7), (9, 3)
    ], fill=aka[0])
    # Sunlit pale top plane (y=2..4, ~38% of slab height)
    draw.polygon([
        (12, 2), (18, 2), (21, 3), (19, 4), (11, 4), (10, 3)
    ], fill=aka[6])
    hline(img, 12, 17, 2, aka[7])
    put_list(img, [(11, 3), (12, 3), (13, 3)], aka[7])
    hline(img, 12, 18, 4, aka[5])
    put_px(img, 20, 3, aka[5])

    # Left/Front lit rock face
    draw.polygon([(10, 4), (15, 5), (15, 8), (11, 8), (10, 7)], fill=aka[4])
    hline(img, 11, 14, 5, aka[5])
    put_list(img, [(10, 5), (11, 6)], aka[5])
    hline(img, 11, 15, 8, aka[2])
    # Right shaded angular facet
    draw.polygon([(16, 5), (21, 4), (21, 7), (19, 8), (16, 8)], fill=aka[2])
    hline(img, 16, 18, 5, aka[3])
    vline(img, 15, 5, 8, aka[1])  # sharp central ridge shadow
    put_list(img, [(20, 6), (20, 7), (19, 8), (18, 8)], aka[1])

    # Middle-rank transitional rubble pebbles (bridging back slab to front chips)
    # Left-mid fragment
    draw.polygon([(7, 7), (12, 7), (13, 9), (11, 10), (7, 9)], fill=aka[0])
    hline(img, 8, 11, 8, aka[6])
    put_px(img, 8, 8, aka[7])
    hline(img, 8, 11, 9, aka[3])
    # Right-mid fragment
    draw.polygon([(18, 7), (23, 7), (24, 9), (22, 10), (18, 9)], fill=aka[0])
    hline(img, 19, 22, 8, aka[5])
    put_px(img, 19, 8, aka[6])
    hline(img, 19, 22, 9, aka[2])
    # Center small scree clast
    draw.rectangle([13, 8, 17, 10], fill=aka[0])
    hline(img, 14, 16, 9, aka[5])
    put_px(img, 14, 9, aka[6])
    hline(img, 14, 16, 10, aka[2])

    # Three distinct flat scree chips spread across the front
    # Front-Left flat chip (x=2..10, y=9..14)
    draw.polygon([
        (4, 9), (9, 9), (10, 11), (10, 13), (8, 14), (3, 14), (2, 12), (2, 10)
    ], fill=aka[0])
    # Pale sunlit top
    draw.polygon([(4, 10), (8, 10), (9, 11), (3, 11)], fill=aka[6])
    hline(img, 4, 7, 10, aka[7])
    put_px(img, 3, 11, aka[7])
    # Front thickness
    hline(img, 3, 6, 12, aka[4])
    hline(img, 7, 9, 12, aka[2])
    hline(img, 3, 6, 13, aka[3])
    hline(img, 7, 9, 13, aka[1])

    # Front-Center flat chip (x=11..20, y=10..15)
    draw.polygon([
        (13, 10), (18, 10), (20, 11), (20, 13), (18, 14), (12, 14), (11, 13), (11, 11)
    ], fill=aka[0])
    # Pale sunlit top
    draw.polygon([(13, 11), (18, 11), (19, 12), (12, 12)], fill=aka[6])
    hline(img, 13, 16, 11, aka[7])
    put_px(img, 12, 12, aka[7])
    # Front thickness
    hline(img, 12, 15, 13, aka[4])
    hline(img, 16, 19, 13, aka[2])
    put_px(img, 19, 12, aka[5])

    # Front-Right flat chip (x=21..29, y=9..14)
    draw.polygon([
        (23, 9), (28, 9), (29, 11), (29, 13), (27, 14), (22, 14), (21, 12), (21, 10)
    ], fill=aka[0])
    # Pale sunlit top
    draw.polygon([(23, 10), (27, 10), (28, 11), (22, 11)], fill=aka[6])
    hline(img, 23, 25, 10, aka[7])
    put_px(img, 27, 10, aka[5])
    # Front thickness
    hline(img, 22, 24, 12, aka[4])
    hline(img, 25, 28, 12, aka[2])
    hline(img, 22, 24, 13, aka[2])
    hline(img, 25, 28, 13, aka[1])

    # Tiny scattered scree grit on outer fan edges
    put_list(img, [(1, 13), (30, 12)], aka[0])
    put_px(img, 1, 12, aka[5])
    put_px(img, 30, 11, aka[4])

    return img


def draw_pod_cup(img, draw, cx, ty, rx, ry, cup_h, tilt_right=False):
    yel = P["yellow"]
    straw = P["straw"]
    cha = P["cha"]

    # Outer silhouette polygon for conical lotus pod + elliptical top rim
    pts = []
    for x in range(cx - rx - 1, cx + rx + 2):
        dx = (x - cx) / float(rx + 0.8)
        if abs(dx) <= 1.0:
            dy = int(round(ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            pts.append((x, ty - dy - 1))
    bot_rx = max(2, rx - 3)
    pts.append((cx + rx + 1, ty + 1))
    pts.append((cx + bot_rx + 1, ty + cup_h - 1))
    pts.append((cx + bot_rx - 1, ty + cup_h + 1))
    pts.append((cx - bot_rx + 1, ty + cup_h + 1))
    pts.append((cx - bot_rx - 1, ty + cup_h - 1))
    pts.append((cx - rx - 1, ty + 1))
    draw.polygon(pts, fill=yel[0])

    # Fill conical front wall (vertical ribbed ochre volume)
    for y in range(ty, ty + cup_h + 1):
        t = (y - ty) / float(max(1, cup_h))
        cur_rx = int(round(rx * (1.0 - 0.42 * t)))
        for x in range(cx - cur_rx, cx + cur_rx + 1):
            rel = (x - cx) / float(max(1, cur_rx))
            if rel < -0.55:
                col = yel[2]
            elif rel < -0.1:
                col = yel[4]
            elif rel < 0.35:
                col = yel[3]
            elif rel < 0.72:
                col = yel[2]
            else:
                col = yel[1]
            # Subtle vertical pod ribs
            if (x - cx) in (-3, 0, 3) and y < ty + cup_h - 1:
                if col == yel[4]:
                    col = yel[3]
                elif col == yel[3]:
                    col = yel[2]
            if y == ty + cup_h:
                col = yel[0]
            elif y == ty + cup_h - 1 and col in (yel[3], yel[4]):
                col = yel[2]
            put_px(img, x, y, col)
        # Enforce crisp dark material outline on left & right walls
        put_px(img, cx - cur_rx - 1, y, yel[0])
        put_px(img, cx + cur_rx + 1, y, yel[0])

    # Flat tilted top receptacles disk (clearly visible 3/4 top plane)
    for y in range(ty - ry - 1, ty + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / float(rx + 0.35)
            ny = (y - ty) / float(ry + 0.35)
            # Slight tilt skew
            skew = 0.08 * nx if tilt_right else -0.06 * nx
            d2 = nx * nx + (ny - skew) * (ny - skew)
            if d2 <= 1.0:
                if d2 > 0.78:
                    # Raised spongy outer rim of flat top
                    if ny < 0 and nx < 0.4:
                        put_px(img, x, y, yel[5])
                    elif ny >= 0 and nx < 0.2:
                        put_px(img, x, y, yel[4])
                    else:
                        put_px(img, x, y, yel[3])
                else:
                    # Inner spongy flat disk
                    if nx + ny < -0.2:
                        put_px(img, x, y, yel[5])
                    elif nx + ny < 0.45:
                        put_px(img, x, y, yel[4])
                    else:
                        put_px(img, x, y, straw[3])
            elif d2 <= 1.28 and y <= ty + 1:
                put_px(img, x, y, yel[0])

    # Front lip rim divider so flat top plane separates cleanly from front cone
    for x in range(cx - rx, cx + rx + 1):
        nx = (x - cx) / float(rx + 0.35)
        if abs(nx) <= 0.95:
            rim_y = ty + int(round((ry + 0.2) * math.sqrt(max(0.0, 1.0 - nx * nx))))
            put_px(img, x, rim_y, yel[5] if nx < 0.25 else yel[3])
            if rim_y + 1 <= ty + cup_h:
                put_px(img, x, rim_y + 1, yel[2] if nx < 0.1 else yel[1])


def draw_lotus_pods():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = P["soil"]
    cha = P["cha"]
    fol = P["foliage"]
    mid = P["midori"]
    yel = P["yellow"]
    wood = P["wood"]

    # Marsh mud & dark shallow puddle base (y=22..30, x=2..29)
    draw.polygon([
        (6, 22), (25, 22), (29, 25), (30, 28), (26, 30), (5, 30), (2, 28), (3, 25)
    ], fill=soil[0])
    draw.polygon([
        (7, 23), (24, 23), (28, 25), (28, 28), (25, 29), (6, 29), (3, 27), (4, 25)
    ], fill=soil[1])
    # Raised glossy mud mounds around stems
    draw.polygon([(6, 24), (17, 24), (19, 26), (16, 28), (7, 28), (5, 26)], fill=soil[2])
    hline(img, 7, 13, 24, soil[3])
    hline(img, 8, 11, 25, soil[4])
    put_list(img, [(19, 25), (20, 25), (21, 25), (22, 26), (23, 26)], soil[2])
    put_list(img, [(19, 24), (20, 24)], soil[3])
    # Mud contact shadows & wet highlights
    hline(img, 8, 24, 28, soil[0])
    put_list(img, [(6, 27), (15, 27), (24, 27), (26, 26)], cha[1])
    put_list(img, [(9, 24), (21, 24)], soil[5])

    # Folded green lotus leaf on the right/front-right (x=15..30, y=14..26)
    # 3/4 folded peltate leaf: curled sunlit front-upward flap + deeper cupped back blade
    draw.polygon([
        (18, 14), (26, 13), (30, 16), (30, 21), (27, 25), (19, 25), (15, 22), (15, 17)
    ], fill=fol[0])
    # Upper/back open leaf surface
    draw.polygon([
        (18, 15), (26, 14), (29, 16), (28, 20), (21, 21), (16, 19), (16, 17)
    ], fill=fol[3])
    hline(img, 19, 25, 15, fol[4])
    hline(img, 18, 23, 16, fol[5])
    put_list(img, [(19, 15), (20, 15), (17, 17)], fol[5])
    # Radiating pale leaf veins on upper surface
    put_list(img, [(21, 18), (20, 17), (23, 17), (25, 16), (26, 18)], fol[4])
    put_px(img, 21, 19, mid[6])  # central navel dot

    # Crease shadow along the fold
    hline(img, 17, 24, 20, fol[1])
    put_list(img, [(25, 19), (26, 19), (27, 18)], fol[1])

    # Folded-up outer front flap (showing waxy underside & crisp sunlit folded ridge)
    draw.polygon([
        (17, 21), (24, 20), (29, 19), (29, 22), (26, 24), (19, 24), (16, 22)
    ], fill=mid[3])
    # Bright sunlit fold crest
    put_list(img, [(17, 20), (18, 20), (19, 21), (20, 21), (21, 21), (22, 20), (23, 20), (24, 20), (25, 19), (26, 19)], fol[5])
    put_list(img, [(18, 20), (19, 20), (20, 21)], fol[6])
    # Shaded underside belly of folded leaf
    hline(img, 19, 26, 23, mid[2])
    hline(img, 20, 25, 24, fol[1])
    put_list(img, [(27, 22), (28, 21), (27, 23)], fol[1])

    # Woody ochre-olive stems rising out of marsh mud
    # Tall left pod stem
    for y in range(13, 26):
        sx = 10 + (1 if y > 20 else 0)
        put_px(img, sx - 1, y, wood[0])
        put_px(img, sx, y, yel[2] if y < 22 else cha[3])
        put_px(img, sx + 1, y, yel[1] if y < 22 else wood[1])
        put_px(img, sx + 2, y, wood[0])

    # Shorter right/center-left pod stem
    for y in range(19, 27):
        sx = 16
        put_px(img, sx - 1, y, wood[0])
        put_px(img, sx, y, yel[2] if y < 24 else cha[3])
        put_px(img, sx + 1, y, wood[1])
        put_px(img, sx + 2, y, wood[0])

    # Pod 1 (Back-Left tall oversized ochre pod: cx=10, ty=6, rx=7, ry=4, cup_h=8)
    draw_pod_cup(img, draw, cx=10, ty=6, rx=7, ry=4, cup_h=8, tilt_right=False)

    # Seed holes cluster on Pod 1 flat top (dark sockets with tiny ochre/cream seed rims)
    holes_1 = [
        (7, 5), (10, 4), (13, 5),
        (6, 7), (9, 6), (12, 7), (15, 6),
        (8, 8), (11, 8), (14, 8)
    ]
    for hx, hy in holes_1:
        put_px(img, hx, hy, wood[0])
        if hy - 1 >= 2:
            put_px(img, hx, hy - 1, yel[2])
        put_px(img, hx + 1, hy, cha[2])

    # Pod 2 (Front-Center oversized ochre pod, slightly lower & tilted forward-right: cx=16, ty=14, rx=6, ry=3, cup_h=7)
    draw_pod_cup(img, draw, cx=16, ty=14, rx=6, ry=3, cup_h=7, tilt_right=True)

    # Seed holes cluster on Pod 2 flat top
    holes_2 = [
        (13, 13), (16, 13), (19, 13),
        (12, 15), (15, 15), (18, 15), (20, 14),
        (14, 16), (17, 16)
    ]
    for hx, hy in holes_2:
        put_px(img, hx, hy, wood[0])
        put_px(img, hx + 1, hy, cha[1])

    # Extra crisp dark separation where Pod 2 overlaps Pod 1 & leaf
    put_list(img, [(10, 14), (10, 15), (11, 16)], yel[0])

    return img


def draw_plume(img, pts, thickness, cream, straw):
    # Draw soft curved thick cream plume bending to the right
    # First pass: dark outline
    body = set()
    for i, (px, py) in enumerate(pts):
        r = thickness[i]
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    body.add((px + dx, py + dy))

    outline = set()
    for bx, by in body:
        for nx, ny in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
            if (nx, ny) not in body:
                outline.add((nx, ny))

    for ox, oy in outline:
        put_px(img, ox, oy, cream[0])

    # Second pass: volume shading (top-left lit cream[6]/cream[5], bottom-right cream[3]/cream[2])
    min_y = min(y for _, y in body)
    max_y = max(y for _, y in body)
    for bx, by in sorted(body):
        # Local neighborhood check for top-left exposure
        up_open = (bx, by - 1) not in body
        left_open = (bx - 1, by) not in body
        down_open = (bx, by + 1) not in body
        right_open = (bx + 1, by) not in body

        if (up_open or left_open) and not down_open:
            col = cream[6]
        elif up_open and right_open:
            col = cream[5]
        elif down_open or right_open:
            col = cream[2] if (down_open and right_open) else cream[3]
        else:
            # Feathery seed-head texture inside core
            col = cream[5] if (bx + by) % 2 == 0 else cream[4]

        # Base of plume blends into warm straw stalk
        if by >= max_y - 1:
            col = straw[3] if left_open else cream[2]
        put_px(img, bx, by, col)

    # Fluffy spikelet notches along edges so plumes read feathery rather than smooth tubes
    for i in range(1, len(pts) - 1, 2):
        px, py = pts[i]
        r = thickness[i]
        put_px(img, px - r, py - 1, cream[6])
        put_px(img, px - r - 1, py - 1, cream[0])
        put_px(img, px + r, py + 1, cream[3])
        put_px(img, px + r + 1, py + 1, cream[0])


def draw_tussock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = P["cream"]
    straw = P["straw"]
    yel = P["yellow"]
    org = P["orange"]
    cha = P["cha"]
    soil = P["soil"]

    # Ground contact shadow (y=27..30, x=3..28)
    draw.polygon([
        (6, 27), (25, 27), (28, 29), (25, 30), (6, 30), (3, 29)
    ], fill=soil[0])
    hline(img, 7, 13, 29, soil[1])
    hline(img, 18, 24, 29, soil[1])

    # Culm stalks rising from tussock crown (y=10..17) before plumes overlap
    stalks = [
        [(10, 16), (10, 14), (11, 12), (12, 10)],
        [(14, 15), (15, 13), (16, 11), (17, 9)],
        [(18, 16), (19, 14), (20, 12)]
    ]
    for st in stalks:
        for sx, sy in st:
            put_px(img, sx - 1, sy, straw[0])
            put_px(img, sx, sy, straw[4])
            put_px(img, sx + 1, sy, straw[2])
            put_px(img, sx + 2, sy, straw[0])

    # Three thick cream plumes bending gracefully to the right (y=1..14)
    # Plume 1: Left-most high plume arching right (x=7..19, y=2..12)
    pts1 = [(9, 11), (9, 9), (10, 7), (11, 5), (13, 4), (15, 4), (17, 5), (18, 6)]
    thk1 = [1, 2, 2, 2, 2, 2, 1, 1]
    draw_plume(img, pts1, thk1, cream, straw)

    # Plume 2: Tallest center-back plume bending over to right (x=13..26, y=1..11)
    pts2 = [(14, 11), (15, 8), (16, 6), (18, 4), (20, 3), (22, 3), (24, 4), (25, 5)]
    thk2 = [1, 2, 2, 2, 2, 2, 1, 1]
    draw_plume(img, pts2, thk2, cream, straw)

    # Plume 3: Lower right plume bending strongly right (x=18..30, y=7..15)
    pts3 = [(18, 14), (19, 12), (21, 10), (23, 9), (25, 9), (27, 10), (28, 11), (29, 12)]
    thk3 = [1, 2, 2, 2, 2, 2, 1, 1]
    draw_plume(img, pts3, thk3, cream, straw)

    # Dense tussock of amber grass (y=14..29, x=2..29)
    # Base silhouette with notched grassy crown & splayed skirt tips
    draw.polygon([
        (6, 16), (10, 14), (15, 14), (20, 14), (25, 16),
        (28, 20), (29, 25), (27, 29), (18, 29),
        (16, 26), (15, 26), (13, 29), (4, 29), (2, 25), (3, 20)
    ], fill=yel[0])

    # 3/4 Top plane of the grass crown (y=14..20, ~38% of tussock mound height):
    # dense bowl/rosette of emerging amber & sunlit golden blade arches viewed from above
    for y in range(15, 21):
        half_w = 9 + (y - 15)
        for x in range(15 - half_w, 16 + half_w):
            dx = x - 15
            # Sunlit top-left crown mounding
            if dx < -3:
                col = yel[5] if (x + y) % 2 == 0 else yel[4]
            elif dx < 4:
                col = yel[4] if y < 18 else org[4]
            else:
                col = org[3] if (x + y) % 2 == 0 else yel[3]
            # Dark interior pocket dots where stems emerge from tussock top
            if y in (16, 17) and dx in (-5, -2, 1, 4):
                col = cha[2]
            put_px(img, x, y, col)

    # Front skirt of dense amber grass blades (y=20..28), divided into left & right lobes
    for y in range(20, 29):
        t = (y - 20) / 8.0
        span = int(round(11 + 2 * t))
        for x in range(15 - span, 16 + span):
            dx = x - 15.5
            # Left skirt lobe vs right skirt lobe shading
            if dx < -5:
                col = yel[4] if y < 25 else org[3]
            elif dx < 0:
                col = org[4] if y < 24 else org[3]
            elif dx < 6:
                col = org[3] if y < 25 else org[2]
            else:
                col = org[2] if y < 24 else org[1]

            if y >= 27:
                col = org[1] if dx > 0 else org[2]
            put_px(img, x, y, col)

    # Individual arching amber grass blades across crown and skirt for rich 1x texture
    left_blades = [
        [(11, 15), (9, 16), (7, 18), (5, 21), (4, 24), (4, 27)],
        [(12, 16), (10, 18), (8, 21), (7, 24), (6, 28)],
        [(13, 17), (11, 19), (10, 22), (9, 25), (9, 28)],
        [(14, 18), (13, 21), (12, 24), (11, 28)],
        [(8, 16), (6, 17), (4, 19), (3, 22), (3, 25)],
    ]
    for bl in left_blades:
        for i, (bx, by) in enumerate(bl):
            col = yel[5] if i < 2 else (yel[4] if i < 4 else org[3])
            put_px(img, bx, by, col)
            if bx + 1 < 14:
                put_px(img, bx + 1, by, org[2] if i >= 3 else org[3])

    right_blades = [
        [(17, 17), (18, 20), (19, 23), (19, 26), (19, 28)],
        [(18, 16), (20, 18), (21, 21), (22, 25), (22, 28)],
        [(19, 16), (22, 18), (24, 21), (25, 24), (25, 28)],
        [(21, 16), (24, 17), (26, 20), (27, 23), (27, 27)],
        [(23, 17), (26, 18), (28, 21), (28, 24)],
    ]
    for bl in right_blades:
        for i, (bx, by) in enumerate(bl):
            col = yel[4] if i < 2 else (org[4] if i == 2 else org[3])
            if bx > 24 and i >= 2:
                col = org[2]
            put_px(img, bx, by, col)
            put_px(img, bx - 1, by + 1 if by < 28 else by, org[1] if bx > 22 else org[2])

    # Prominent dark split dividing the front skirt of blades (x=14..17, y=19..29)
    # Deep V/crevice shadow cutting cleanly down the front face & splitting the bottom skirt
    put_list(img, [(15, 19), (16, 19)], cha[1])
    put_list(img, [(15, 20), (16, 20)], cha[0])
    put_list(img, [(14, 21), (15, 21), (16, 21)], cha[0])
    put_list(img, [(14, 22), (15, 22), (16, 22), (17, 22)], cha[0])
    put_list(img, [(14, 23), (15, 23), (16, 23), (17, 23)], soil[0])
    put_list(img, [(13, 24), (14, 24), (15, 24), (16, 24), (17, 24)], soil[0])
    put_list(img, [(13, 25), (14, 25), (16, 25), (17, 25)], yel[0])
    put_px(img, 15, 25, soil[0])
    # Open dark gap at the bottom of the split skirt showing shadow underneath
    for y in range(26, 30):
        put_px(img, 15, y, soil[0])
        put_px(img, 16, y, soil[0])
        put_px(img, 14, y, yel[0])
        put_px(img, 17, y, yel[0])
    # Highlighted blade edges bordering the left & right sides of the dark split
    put_list(img, [(14, 19), (14, 20), (13, 21), (13, 22), (13, 23), (12, 25), (12, 26)], yel[4])
    put_list(img, [(17, 20), (17, 21), (18, 22), (18, 23), (18, 24), (18, 25)], org[3])

    # Crisp dark outline cleanup around outer spiky grass blades and bottom tips
    outer_outline = [
        (5, 16), (4, 17), (3, 18), (2, 20), (2, 21), (2, 22), (2, 23), (2, 24), (2, 25),
        (3, 26), (3, 27), (3, 28), (4, 29), (5, 29), (6, 29), (8, 29), (9, 29), (11, 29), (12, 29), (13, 29),
        (18, 29), (19, 29), (21, 29), (22, 29), (24, 29), (25, 29), (26, 29), (27, 29),
        (28, 28), (28, 27), (29, 26), (29, 25), (29, 24), (29, 23), (29, 22), (29, 21), (28, 19), (27, 18), (26, 17), (25, 16)
    ]
    put_list(img, outer_outline, yel[0])

    # Spiky protruding blade tips at top-left & sides
    put_px(img, 5, 15, yel[0])
    put_px(img, 6, 15, yel[5])
    put_px(img, 26, 15, yel[0])
    put_px(img, 25, 15, org[3])

    return img


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = [
        ("fa-wilds-scree-fan", (32, 16), draw_scree_fan()),
        ("fa-wilds-lotus-pods", (32, 32), draw_lotus_pods()),
        ("fa-wilds-tussock", (32, 32), draw_tussock()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()