import math
import os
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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def bresenham_line(x0, y0, x1, y1):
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


def trace_polyline(points):
    out = []
    for i in range(len(points) - 1):
        seg = bresenham_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1])
        if i > 0 and seg:
            seg = seg[1:]
        out.extend(seg)
    return out


def r_norm_sq(x, y):
    nx = (x - 11.5) / 9.6
    ny = (y - 16.5) / 11.5
    return nx * nx + ny * ny


def in_ball(x, y):
    if x < 2 or x > 21 or y < 5 or y > 26:
        return False
    return r_norm_sq(x, y) <= 1.0


def draw_tumbleweed():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    earth = PAL["earth"]
    kinari = PAL["kinari"]
    stone = PAL["stone"]

    # 1. Soft opaque ground contact shadow under the flattened base & low dust
    draw.line([(5, 26), (6, 26)], fill=stone[2])
    draw.line([(17, 26), (18, 26)], fill=stone[2])
    draw.line([(5, 27), (19, 27)], fill=stone[2])
    draw.line([(6, 27), (18, 27)], fill=stone[1])
    draw.line([(7, 28), (17, 28)], fill=stone[2])
    draw.line([(9, 28), (15, 28)], fill=stone[1])
    draw.line([(23, 25), (27, 25)], fill=stone[2])

    # 2. Fluffy multi-lobed dust puff behind the right flank of the tumbleweed
    dust_mask = set()
    lobes = [
        (22.2, 19.0, 3.2, 3.8),
        (25.0, 16.0, 3.5, 3.2),
        (25.2, 21.3, 3.4, 2.9),
        (28.2, 18.8, 2.2, 2.2),
    ]
    for y in range(11, 26):
        for x in range(19, 31):
            for lx, ly, rx, ry in lobes:
                if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                    dust_mask.add((x, y))
                    break

    for (x, y) in sorted(dust_mask):
        is_edge = any(
            (x + dx, y + dy) not in dust_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            img.putpixel((x, y), kinari[0])
        else:
            if y <= 14 and 23 <= x <= 26:
                col = kinari[5]
            elif (y <= 17 and x <= 26) or (y == 18 and x in (27, 28)):
                col = kinari[4]
            elif (x, y) in ((24, 19), (25, 19), (26, 18)):
                col = kinari[2]
            elif y >= 23 and x >= 25:
                col = kinari[1]
            elif y >= 22 or (x >= 28 and y >= 19):
                col = kinari[2]
            else:
                col = kinari[3]
            img.putpixel((x, y), col)

    # Small trailing detached dust wisps
    wisp_pixels = [
        (29, 13, kinari[4]),
        (30, 13, kinari[0]),
        (29, 14, kinari[2]),
        (30, 14, kinari[0]),
        (29, 23, kinari[3]),
        (30, 23, kinari[0]),
        (30, 24, kinari[0]),
    ]
    for wx, wy, wcol in wisp_pixels:
        img.putpixel((wx, wy), wcol)

    # 3. Tangled 1px twig network for the tumbleweed ball (with transparent gaps everywhere)
    back_paths = [
        [(5, 10), (9, 8), (14, 9), (19, 12)],
        [(3, 16), (8, 15), (13, 17), (18, 21)],
        [(5, 23), (9, 19), (13, 14), (17, 8)],
        [(9, 6), (8, 11), (10, 17), (9, 25)],
        [(16, 7), (15, 12), (17, 17), (15, 25)],
    ]

    front_paths = [
        # Interlocking crooked outer-rim loops with flattened underside at y=26
        [(11, 5), (9, 5), (6, 7), (4, 9), (3, 12), (4, 13), (2, 15), (2, 17)],
        [(3, 18), (3, 21), (5, 24), (7, 26), (11, 26)],
        [(12, 25), (13, 26), (16, 26), (18, 24), (20, 21), (21, 18)],
        [(20, 17), (21, 15), (20, 11), (19, 9), (17, 7), (14, 5), (12, 6)],
        # 3/4 top-plane crown loops (upper ~38% of height)
        [(4, 11), (7, 13), (12, 13), (16, 12), (20, 10)],
        [(6, 8), (10, 10), (15, 9), (18, 8)],
        [(11, 5), (13, 8), (11, 11), (8, 13)],
        # Front-face tangled curved ribs sweeping down to flattened base
        [(6, 13), (5, 17), (6, 21), (8, 26)],
        [(12, 13), (11, 16), (13, 20), (11, 24), (11, 26)],
        [(18, 11), (16, 15), (18, 19), (16, 26)],
        [(3, 19), (7, 20), (12, 19), (16, 17), (20, 16)],
        [(5, 24), (9, 23), (14, 23), (19, 22)],
    ]

    back_twigs = set()
    for path in back_paths:
        for px, py in trace_polyline(path):
            if in_ball(px, py):
                back_twigs.add((px, py))

    front_twigs = set()
    for path in front_paths:
        for px, py in trace_polyline(path):
            if in_ball(px, py):
                front_twigs.add((px, py))

    all_twigs = back_twigs | front_twigs

    # Split any interior hole >= 4 px with a thin diagonal twig so no large spots/faces form
    for _ in range(3):
        inner_empty = {
            (x, y)
            for y in range(6, 25)
            for x in range(3, 21)
            if in_ball(x, y) and r_norm_sq(x, y) <= 0.78 and (x, y) not in all_twigs
        }
        visited = set()
        for start in sorted(inner_empty):
            if start in visited:
                continue
            comp = []
            queue = [start]
            visited.add(start)
            while queue:
                cx, cy = queue.pop()
                comp.append((cx, cy))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nb = (cx + dx, cy + dy)
                    if nb in inner_empty and nb not in visited:
                        visited.add(nb)
                        queue.append(nb)
            if len(comp) >= 4:
                comp.sort(key=lambda p: (p[1], p[0]))
                mid = comp[len(comp) // 2]
                back_twigs.add(mid)
                all_twigs.add(mid)
                for dx, dy in ((1, -1), (-1, 1), (1, 0), (0, 1)):
                    adj = (mid[0] + dx, mid[1] + dy)
                    if adj in comp:
                        front_twigs.add(adj)
                        all_twigs.add(adj)
                        break

    # Prevent any solid 3x3 clump inside the ball so every strand reads as a thin twig
    for y in range(7, 25):
        for x in range(4, 19):
            if r_norm_sq(x, y) <= 0.72:
                if all(
                    (x + dx, y + dy) in all_twigs
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                ):
                    all_twigs.discard((x, y))
                    front_twigs.discard((x, y))
                    back_twigs.discard((x, y))

    # Crooked dry stems breaking the upper and side outlines
    # Each entry: (x, y, rgba_color)
    spurs = [
        # Upper-left crooked stem
        (7, 5, cream[4]), (6, 4, cream[4]), (5, 3, cream[4]),
        (4, 3, cream[0]), (5, 4, cream[0]), (6, 5, cream[0]),
        # Top-center bent crooked stem
        (11, 4, cream[5]), (11, 3, cream[4]), (12, 2, cream[4]),
        (13, 2, cream[0]), (12, 3, cream[0]), (12, 4, cream[0]), (10, 3, cream[0]),
        # Upper-right crooked stem
        (15, 5, cream[3]), (16, 4, cream[3]), (17, 3, cream[3]), (18, 3, cream[0]),
        (18, 4, cream[0]), (17, 4, cream[0]), (16, 5, cream[0]),
        # Far upper-right twig spur
        (19, 8, cream[3]), (20, 7, cream[3]), (21, 6, cream[0]), (22, 6, cream[0]), (21, 7, cream[0]),
        # Left-upper twig spur
        (3, 10, cream[4]), (2, 9, cream[4]), (1, 9, cream[0]), (1, 10, cream[0]), (2, 10, cream[0]),
        # Left-lower twig spur
        (2, 20, cream[2]), (1, 20, cream[0]), (1, 21, cream[0]), (2, 21, cream[0]),
        # Right-side crooked stems poking over the dust puff
        (21, 13, cream[2]), (22, 12, cream[2]), (23, 12, earth[0]), (22, 13, earth[0]),
        (21, 19, cream[1]), (22, 20, earth[0]), (23, 20, earth[0]),
    ]
    spur_coords = {(sx, sy) for sx, sy, _ in spurs}

    # Paint main tumbleweed twig lattice with 3/4 top-down lighting & outer-contour outline only
    for (x, y) in sorted(all_twigs):
        rsq = r_norm_sq(x, y)
        is_outer_rim = (rsq >= 0.78 or y in (5, 26)) and any(
            ((x + dx, y + dy) not in all_twigs)
            and ((x + dx, y + dy) not in spur_coords)
            and (not in_ball(x + dx, y + dy) or r_norm_sq(x + dx, y + dy) >= 0.88)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        u = (x - 11.5) / 9.6
        v = (y - 15.5) / 10.5
        light = -0.45 * u - 0.65 * v + (0.18 if y <= 13 else 0.0)

        if is_outer_rim:
            if (x, y) in front_twigs and light >= -0.25:
                col = cream[0]
            else:
                col = earth[0] if light < -0.15 else cream[0]
        elif (x, y) in front_twigs:
            if light >= 0.56:
                col = cream[5]
            elif light >= 0.18:
                col = cream[4]
            elif light >= -0.24:
                col = cream[3]
            elif light >= -0.58:
                col = cream[2]
            else:
                col = cream[1]
        else:
            if light >= 0.22:
                col = earth[5]
            elif light >= -0.18:
                col = earth[4]
            elif light >= -0.52:
                col = earth[3]
            else:
                col = earth[2]

        img.putpixel((x, y), col)

    # Paint crooked protruding stems
    for sx, sy, scol in spurs:
        img.putpixel((sx, sy), scol)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_tumbleweed()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-tumbleweed.png"), format="PNG")


if __name__ == "__main__":
    main()