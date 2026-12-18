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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < w and 0 <= y < h:
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    img.putpixel((x, y), color)


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def apply_material_outline(layer, outline_color):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 255:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_color


def composite_over(dst, src):
    w, h = dst.size
    dpx = dst.load()
    spx = src.load()
    for y in range(h):
        for x in range(w):
            if spx[x, y][3] == 255:
                dpx[x, y] = spx[x, y]


def draw_thick_tube(layer, pts, radius, ramp_shades):
    """
    Draws a 3/4 top-down shaded tube along a polyline on `layer`.
    ramp_shades: [dark_shadow, mid_dark, mid_base, top_lit, highlight]
    """
    w, h = layer.size
    mask = {}
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for bx, by in bresenham(x0, y0, x1, y1):
            for oy in range(-radius, radius + 1):
                for ox in range(-radius, radius + 1):
                    dist_sq = ox * ox + oy * oy
                    if dist_sq <= radius * radius + (1 if radius <= 2 else 0):
                        px, py = bx + ox, by + oy
                        if 0 <= px < w and 0 <= py < h:
                            # Keep best lighting bias towards top-left relative to spine
                            bias = (-ox * 0.55 - oy * 0.85) / max(1.0, radius)
                            if (px, py) not in mask or bias > mask[(px, py)]:
                                mask[(px, py)] = bias

    lpx = layer.load()
    for (px, py), bias in mask.items():
        if bias > 0.52:
            col = ramp_shades[4]
        elif bias > 0.15:
            col = ramp_shades[3]
        elif bias > -0.22:
            col = ramp_shades[2]
        elif bias > -0.58:
            col = ramp_shades[1]
        else:
            col = ramp_shades[0]
        lpx[px, py] = col


def make_umbrella_thorn_sapling():
    """
    32x32 px: Bare ochre sapling forks into a low umbrella of thick zigzag branches,
    with paired ivory thorns jutting from its outermost bends.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under sapling base & canopy footprint
    sh = PAL["soil"]
    fill_ellipse(img, 16, 28, 10, 2.5, sh[0])
    fill_ellipse(img, 16, 28, 7, 1.5, sh[1])
    # Canopy drop-shadow accents on ground
    put_px(img, 6, 27, sh[0])
    put_px(img, 7, 27, sh[0])
    put_px(img, 24, 27, sh[0])
    put_px(img, 25, 27, sh[0])

    # Ochre wood ramp (floorwood + yellow highlights for unmistakable ochre read)
    ochre_out = PAL["floorwood"][0]
    ochre_shades = [
        PAL["floorwood"][1],  # deep bottom/right shadow
        PAL["floorwood"][2],  # lower face
        PAL["floorwood"][3],  # rich ochre mid
        PAL["floorwood"][4],  # upper 3/4 top plane
        PAL["floorwood"][5],  # bright ochre top-left highlight
    ]

    wood_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Root flare & sturdy lower trunk (front depth + root toes)
    draw_thick_tube(wood_layer, [(12, 28), (15, 25)], 1, ochre_shades)
    draw_thick_tube(wood_layer, [(20, 28), (17, 25)], 1, ochre_shades)
    draw_thick_tube(wood_layer, [(16, 28), (16, 21), (15, 17)], 2, ochre_shades)

    # Back-umbrella zigzag limbs (higher on canvas = 3/4 rear depth of umbrella)
    # Back-left zigzag branch
    draw_thick_tube(
        wood_layer,
        [(15, 16), (12, 12), (8, 13), (5, 10), (7, 8)],
        1,
        [ochre_shades[0], ochre_shades[1], ochre_shades[2], ochre_shades[3], ochre_shades[3]],
    )
    # Back-right zigzag branch
    draw_thick_tube(
        wood_layer,
        [(16, 16), (19, 12), (23, 13), (26, 10), (24, 8)],
        1,
        [ochre_shades[0], ochre_shades[1], ochre_shades[2], ochre_shades[3], ochre_shades[3]],
    )
    # Center-back crown zig
    draw_thick_tube(
        wood_layer,
        [(15, 15), (14, 10), (17, 8), (19, 9)],
        1,
        ochre_shades,
    )

    # Primary front/side thick umbrella zigzag limbs (wide flat-topped acacia canopy)
    # Left main zigzag limb: forks out -> zig up-left -> zag down-left (outer elbow at 4,16) -> tip
    draw_thick_tube(
        wood_layer,
        [(15, 17), (11, 15), (8, 17), (4, 15), (6, 19)],
        2,
        ochre_shades,
    )
    # Right main zigzag limb: forks out -> zig up-right -> zag down-right (outer elbow at 27,15) -> tip
    draw_thick_tube(
        wood_layer,
        [(16, 17), (20, 15), (23, 17), (27, 15), (25, 19)],
        2,
        ochre_shades,
    )
    # Front-center overhanging zigzag bough (shows 3/4 top plane vs front trunk)
    draw_thick_tube(
        wood_layer,
        [(15, 17), (13, 19), (17, 20), (20, 18)],
        1,
        ochre_shades,
    )

    # Reinforce unmistakable 3/4 top-plane ochre highlights & bark knots before outlining
    wpx = wood_layer.load()
    # Flat umbrella top-plane highlights along upper edges of zigzags
    top_highlights = [
        (5, 9), (6, 8), (11, 11), (12, 11), (14, 9), (16, 8), (17, 8),
        (19, 11), (20, 11), (25, 9), (4, 14), (5, 14), (10, 14), (11, 14),
        (19, 14), (20, 14), (26, 14), (27, 14), (14, 18), (15, 19),
    ]
    for hx, hy in top_highlights:
        if 0 <= hx < 32 and 0 <= hy < 32 and wpx[hx, hy][3] == 255:
            wpx[hx, hy] = ochre_shades[4]

    # Bark grain & underside shadow depth on trunk and thick elbows
    trunk_shadows = [
        (17, 21), (17, 22), (17, 23), (17, 24), (18, 26), (18, 27),
        (8, 18), (9, 18), (22, 18), (23, 18), (16, 21),
    ]
    for sx, sy in trunk_shadows:
        if 0 <= sx < 32 and 0 <= sy < 32 and wpx[sx, sy][3] == 255:
            wpx[sx, sy] = ochre_shades[0]

    # Trunk front bark texture (warm ochre vertical striation)
    for ty in range(20, 27):
        put_px(wood_layer, 15, ty, ochre_shades[3])
        put_px(wood_layer, 16, ty, ochre_shades[2])
    put_px(wood_layer, 14, 23, ochre_shades[4])
    put_px(wood_layer, 14, 24, ochre_shades[4])

    apply_material_outline(wood_layer, ochre_out)
    composite_over(img, wood_layer)

    # 2. Paired ivory thorns jutting from the outermost bends
    # Cream/ivory ramp: outline cream[0], shaded cream[2..6]
    ivory = PAL["cream"]
    thorn_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    def draw_thorn(base_x, base_y, tip_x, tip_y):
        pts = bresenham(base_x, base_y, tip_x, tip_y)
        for idx, (tx, ty) in enumerate(pts):
            if idx == len(pts) - 1:
                put_px(thorn_layer, tx, ty, ivory[6])  # sharp ivory tip
            elif idx == 0:
                put_px(thorn_layer, tx, ty, ivory[3])  # socket base
            else:
                put_px(thorn_layer, tx, ty, ivory[5])

    # Outermost bend 1: Far-left elbow around (3, 15) -> V-pair jutting left-up and left-down
    draw_thorn(3, 14, 1, 12)
    draw_thorn(3, 16, 1, 18)

    # Outermost bend 2: Upper-left zigzag bend around (5, 10) -> V-pair jutting up-left & out-left
    draw_thorn(5, 9, 3, 6)
    draw_thorn(4, 10, 1, 9)

    # Outermost bend 3: Far-right elbow around (28, 15) -> V-pair jutting right-up and right-down
    draw_thorn(28, 14, 30, 12)
    draw_thorn(28, 16, 30, 18)

    # Outermost bend 4: Upper-right zigzag bend around (26, 10) -> V-pair jutting up-right & out-right
    draw_thorn(26, 9, 28, 6)
    draw_thorn(27, 10, 30, 9)

    # Outermost bend 5: Lower-left & lower-right outer tips (6, 19) and (25, 19)
    draw_thorn(5, 19, 3, 21)
    draw_thorn(7, 20, 6, 22)

    draw_thorn(26, 19, 28, 21)
    draw_thorn(24, 20, 25, 22)

    # Selective crisp dark-ivory outline around thorns where exposed to air
    tpx = thorn_layer.load()
    ipx = img.load()
    thorn_outlines = []
    for y in range(32):
        for x in range(32):
            if tpx[x, y][3] == 0 and ipx[x, y][3] == 0:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < 32 and 0 <= ny < 32 and tpx[nx, ny][3] == 255:
                        thorn_outlines.append((x, y))
                        break
    for x, y in thorn_outlines:
        tpx[x, y] = ivory[0]

    composite_over(img, thorn_layer)
    return img


def make_trailing_ivy_stone():
    """
    32x16 px: A low wedge of rust-red stone carries a single thick ivy runner
    that spills over its blunt front and trails three pointed leaves along the ground.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow under stone wedge and trailing leaves
    sh = PAL["soil"]
    for y in range(11, 15):
        for x in range(2, 30):
            if (y == 14 and 5 <= x <= 28) or (y in (12, 13) and 3 <= x <= 29):
                put_px(img, x, y, sh[0])

    # 2. Low wedge of rust-red stone (left side tapers low, right/center-left rises to blunt front face)
    # Using `brick` ramp (rich rust-red terracotta/ironstone shades)
    rust = PAL["brick"]
    stone_layer = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(stone_layer)

    # Wedge geometry in 3/4 top-down:
    # Top sloping plane (about 40% height: y=2..7): tapers down towards left (x=3,y=8) and rises to right ridge (x=19,y=2..6)
    top_plane = [(3, 8), (8, 4), (17, 2), (22, 4), (20, 7), (11, 8), (4, 9)]
    # Blunt front face (y=7..12): thick fractured vertical face showing depth & strata
    front_face = [(4, 9), (11, 8), (20, 7), (20, 11), (12, 12), (4, 11)]
    # Right side recession plane (dark shaded side of the blunt block)
    right_face = [(20, 7), (22, 4), (23, 8), (20, 11)]

    draw.polygon(top_plane, fill=rust[5])
    draw.polygon(front_face, fill=rust[3])
    draw.polygon(right_face, fill=rust[1])

    spx = stone_layer.load()
    # Add 3/4 lighting gradients, strata cracks, and mineral bevels on the rust-red stone
    for y in range(1, 14):
        for x in range(2, 25):
            if spx[x, y][3] == 255:
                # Top-left ridge highlight bevel
                if y <= 4 and x <= 18:
                    spx[x, y] = rust[6]
                elif (x, y) in [(5, 7), (6, 6), (7, 5), (9, 4), (10, 4), (11, 3), (15, 3)]:
                    spx[x, y] = rust[6]
                # Blunt front-top rim bevel (catches top light before dropping down blunt face)
                if (x, y) in [(5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8), (11, 7), (12, 7), (16, 7), (17, 7), (18, 7)]:
                    spx[x, y] = rust[6]
                # Deep cracks and lower front-face shadow
                if y >= 11 and x <= 20:
                    spx[x, y] = rust[1]
                elif y == 10 and x >= 11:
                    spx[x, y] = rust[2]

    # Chiseled rust-stone fracture lines & surface pits
    for cx, cy, ccol in [
        (9, 5, rust[4]), (10, 5, rust[4]), (14, 4, rust[4]), (15, 5, rust[4]),
        (7, 9, rust[2]), (8, 10, rust[1]), (15, 9, rust[2]), (16, 9, rust[1]),
        (17, 10, rust[1]), (18, 8, rust[4]), (6, 10, rust[4]),
    ]:
        if spx[cx, cy][3] == 255:
            spx[cx, cy] = ccol

    apply_material_outline(stone_layer, rust[0])
    composite_over(img, stone_layer)

    # 3. Single thick woody/green ivy runner spilling over blunt front & trailing three pointed leaves
    fol = PAL["foliage"]
    wood = PAL["wood"]
    ivy_layer = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Thick ivy runner stem: starts atop stone left-center, spills down blunt front at x=12..14,
    # then snakes right along the ground to x=28
    runner_pts = [
        (8, 5), (10, 5), (12, 6), (13, 8), (13, 10), (14, 12),
        (17, 12), (20, 11), (24, 12), (27, 12)
    ]
    for i in range(len(runner_pts) - 1):
        for rx, ry in bresenham(*runner_pts[i], *runner_pts[i + 1]):
            # Thick 2px runner: lit upper pixel, shaded lower pixel
            put_px(ivy_layer, rx, ry, fol[4] if rx > 13 else wood[5])
            put_px(ivy_layer, rx, ry + 1, fol[2] if rx > 13 else wood[3])
            if rx in (11, 12, 13) and ry in (6, 7):
                # Highlight bend where thick runner spills over the stone lip
                put_px(ivy_layer, rx, ry, fol[5])

    # Drop shadow right below the spilling runner on the stone front
    put_px(img, 14, 9, rust[0])
    put_px(img, 14, 10, rust[0])
    put_px(img, 12, 11, rust[1])

    # Three distinct pointed ivy leaves trailing along the ground (clearly separated & readable at 1x)
    def draw_pointed_leaf(cx, cy, dir_x, dir_y):
        """
        Draws a classic 3-lobed pointed ivy leaf (~5x4 px) pointing towards (dir_x, dir_y).
        """
        # Base leaf diamond/spade coordinates around (cx, cy)
        coords = []
        if dir_x > 0 and dir_y <= 0:  # Pointing right-up
            lobes = [
                (cx - 1, cy, fol[3]), (cx, cy - 1, fol[5]), (cx, cy, fol[4]), (cx, cy + 1, fol[2]),
                (cx + 1, cy - 2, fol[5]), (cx + 1, cy - 1, fol[6]), (cx + 1, cy, fol[4]), (cx + 1, cy + 1, fol[3]),
                (cx + 2, cy - 1, fol[5]), (cx + 2, cy, fol[4]),
                (cx + 3, cy - 1, fol[6]),  # sharp pointed tip
            ]
        elif dir_x > 0 and dir_y > 0:  # Pointing right-down
            lobes = [
                (cx - 1, cy, fol[4]), (cx, cy - 1, fol[5]), (cx, cy, fol[4]), (cx, cy + 1, fol[2]),
                (cx + 1, cy - 1, fol[6]), (cx + 1, cy, fol[5]), (cx + 1, cy + 1, fol[3]), (cx + 1, cy + 2, fol[2]),
                (cx + 2, cy, fol[4]), (cx + 2, cy + 1, fol[3]),
                (cx + 3, cy + 1, fol[5]),  # sharp pointed tip
            ]
        else:  # Pointing straight right
            lobes = [
                (cx - 1, cy, fol[4]),
                (cx, cy - 1, fol[6]), (cx, cy, fol[4]), (cx, cy + 1, fol[2]),
                (cx + 1, cy - 2, fol[5]), (cx + 1, cy - 1, fol[5]), (cx + 1, cy, fol[3]), (cx + 1, cy + 1, fol[2]), (cx + 1, cy + 2, fol[2]),
                (cx + 2, cy - 1, fol[5]), (cx + 2, cy, fol[4]), (cx + 2, cy + 1, fol[3]),
                (cx + 3, cy, fol[6]),  # sharp pointed tip
            ]
        for lx, ly, col in lobes:
            put_px(ivy_layer, lx, ly, col)

    # Leaf 1: Right at base of spill on ground (x=15..18, pointing down-right)
    draw_pointed_leaf(15, 11, 1, 1)
    # Leaf 2: Mid-trail arching slightly up-right (x=20..23, pointing up-right)
    draw_pointed_leaf(20, 10, 1, -1)
    # Leaf 3: Terminal leaf at right tip along ground (x=26..29, pointing right)
    draw_pointed_leaf(26, 11, 1, 0)

    # Outline ivy runner and leaves with darkest foliage shade fol[0]
    apply_material_outline(ivy_layer, fol[0])
    composite_over(img, ivy_layer)

    return img


def make_broken_birch_crown():
    """
    48x32 px: A fallen birch crown fans out from a jagged white break,
    with two dense bunches of yellow leaves still attached at opposite tips.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the ground beneath trunk break, limbs, and opposite leaf bunches
    sh = PAL["soil"]
    # Shadow under left jagged trunk break
    fill_ellipse(img, 10, 22, 7, 3, sh[0])
    fill_ellipse(img, 10, 21, 5, 2, sh[1])
    # Shadow under fanning middle branches
    fill_ellipse(img, 22, 20, 9, 3, sh[0])
    # Shadow under top-right yellow leaf bunch
    fill_ellipse(img, 36, 12, 8, 3.5, sh[0])
    # Shadow under bottom-right/lower-front opposite yellow leaf bunch
    fill_ellipse(img, 33, 27, 9, 3, sh[0])

    # 2. Birch bark & splintered heartwood ramps
    birch = PAL["white"]      # [0:#6e6a84 .. 6:#fcfaf4]
    dark_lenticel = PAL["ink"][1]  # dark purple-charcoal birch bark markings
    splinter = PAL["cream"]   # warm pale wood inside the jagged break [0..6]

    birch_layer = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    birch_shades = [
        birch[1],  # underside shadow
        birch[2],  # lower curved front
        birch[4],  # clean white birch mid
        birch[5],  # upper 3/4 plane
        birch[6],  # crisp top-left highlight
    ]

    # Main fallen birch trunk near left (x=5..17, y=15..20), angled slightly in 3/4 view
    draw_thick_tube(birch_layer, [(6, 18), (11, 17), (16, 16)], 3, birch_shades)

    # Crown branches fanning out towards upper-right, middle-right, and lower-right
    # Upper main branch leading to top-right yellow leaf bunch (around 36, 8)
    draw_thick_tube(birch_layer, [(15, 16), (21, 13), (28, 10), (35, 8)], 2, birch_shades)
    # Secondary upper-mid twig fanning out
    draw_thick_tube(birch_layer, [(22, 13), (27, 14), (32, 14)], 1, birch_shades)
    # Center bare forked twig (exposes skeleton of fallen crown between the two opposite bunches)
    draw_thick_tube(birch_layer, [(17, 17), (24, 17), (30, 18), (35, 17)], 1, birch_shades)
    draw_thick_tube(birch_layer, [(26, 17), (31, 20)], 1, birch_shades)
    # Lower main branch fanning to opposite bottom-right yellow leaf bunch (around 33, 25)
    draw_thick_tube(birch_layer, [(14, 18), (20, 21), (26, 24), (32, 25)], 2, birch_shades)
    # Small lower-left snapped stub
    draw_thick_tube(birch_layer, [(12, 19), (15, 23), (18, 25)], 1, birch_shades)

    # Carve & draw unmistakable jagged white break + pale splintered heartwood on the left end (x=2..8, y=14..21)
    bpx = birch_layer.load()
    # Clear blunt left cap to replace with sharp jagged fracture teeth
    for y in range(13, 23):
        for x in range(0, 8):
            bpx[x, y] = (0, 0, 0, 0)

    # Jagged bark & splinter spikes sticking out to the left
    jagged_spikes = [
        # Top sharp bark/wood tooth
        [(8, 15), (3, 14)],
        [(8, 16), (5, 16)],
        # Long dramatic middle heartwood splinter
        [(8, 17), (2, 17)],
        [(8, 18), (4, 18)],
        # Lower jagged tooth
        [(8, 19), (3, 20)],
        [(9, 20), (6, 21)],
    ]
    for idx, ((sx0, sy0), (sx1, sy1)) in enumerate(jagged_spikes):
        for px, py in bresenham(sx0, sy0, sx1, sy1):
            if idx in (0, 4):
                # Outer torn white birch bark teeth
                put_px(birch_layer, px, py, birch[6] if idx == 0 else birch[3])
            else:
                # Inner raw splintered heartwood (cream shades)
                col = splinter[5] if py <= 17 else splinter[3]
                if px <= 3:
                    col = splinter[6]
                put_px(birch_layer, px, py, col)

    # Add dark birch lenticel dashes (signature horizontal dark marks on white bark)
    lenticels = [
        (10, 16), (11, 16), (13, 18), (14, 18), (16, 15),
        (19, 13), (20, 13), (24, 11), (25, 11), (29, 9),
        (18, 20), (19, 20), (23, 23), (24, 23), (28, 25),
        (23, 17), (28, 18),
    ]
    for lx, ly in lenticels:
        if 0 <= lx < 48 and 0 <= ly < 32 and bpx[lx, ly][3] == 255:
            bpx[lx, ly] = dark_lenticel

    # Outline birch bark with darkest cool white/slate ramp shade (birch[0]) and dark lenticel accents at break
    apply_material_outline(birch_layer, birch[0])
    # Deepen underside outline of thick fallen trunk for strong 3/4 grounding
    for x in range(7, 17):
        for y in range(19, 23):
            if bpx[x, y] == birch[0]:
                bpx[x, y] = PAL["stone"][1]
    composite_over(img, birch_layer)

    # 3. Two dense bunches of yellow autumn birch leaves attached at opposite tips
    # Opposite Tip A: Upper-right crown tip centered around (37, 8) (spans x=29..45, y=2..13)
    # Opposite Tip B: Lower-right/front crown tip centered around (33, 25) (spans x=24..43, y=19..29)
    yel = PAL["yellow"]  # [0:#4a3020, 1:#7a5420, 2:#aa8024, 3:#d4ac38, 4:#ecd060, 5:#f8eca0]
    ora = PAL["orange"]  # warm autumn accent inside deep leaf clusters

    leaf_layer = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    def build_dense_leaf_bunch(center_x, center_y, sub_clumps):
        """
        Builds a lush, volumetric 3/4 top-down foliage mass out of overlapping leaf clumps
        with crisp individual leaf-cluster highlights on top-left and warm deep shadows below.
        """
        # Base dark volume
        for cx, cy, rx, ry in sub_clumps:
            fill_ellipse(leaf_layer, cx, cy + 1, rx, ry, yel[1])
        # Mid-tone golden body
        for cx, cy, rx, ry in sub_clumps:
            fill_ellipse(leaf_layer, cx, cy, rx, ry - 0.3, yel[3])
        # Upper 3/4 top-plane bright yellow canopy
        for cx, cy, rx, ry in sub_clumps:
            fill_ellipse(leaf_layer, cx - 0.5, cy - 0.7, rx * 0.78, ry * 0.72, yel[4])
        # Crisp individual pointed birch leaf highlights on top-left crests
        for cx, cy, rx, ry in sub_clumps:
            hx = int(round(cx - rx * 0.35))
            hy = int(round(cy - ry * 0.45))
            put_px(leaf_layer, hx, hy, yel[5])
            put_px(leaf_layer, hx + 1, hy, yel[5])
            put_px(leaf_layer, hx, hy + 1, yel[4])

        # Add leaf-edge serration & internal dark leaf-gap pockets so it reads as leaves, not a smooth ball
        rng = random.Random(center_x * 100 + center_y)
        lpx = leaf_layer.load()
        for _ in range(28):
            ox = rng.randint(-7, 7)
            oy = rng.randint(-4, 4)
            px, py = center_x + ox, center_y + oy
            if 1 <= px < 47 and 1 <= py < 31 and lpx[px, py][3] == 255:
                if oy >= 2:
                    lpx[px, py] = yel[1] if rng.random() < 0.6 else ora[2]
                elif oy >= 0 and ox >= 1:
                    lpx[px, py] = yel[2]
                elif oy <= -2 and ox <= 1:
                    lpx[px, py] = yel[5]

    # Bunch 1: Upper-right tip (dense fan of yellow birch leaves)
    upper_clumps = [
        (33, 8, 4.2, 3.0),
        (38, 6, 4.8, 3.4),
        (42, 8, 3.8, 2.8),
        (36, 10, 4.5, 2.6),
        (40, 10, 3.6, 2.5),
    ]
    build_dense_leaf_bunch(37, 8, upper_clumps)

    # Stray fluttering/jutting individual pointed leaves around upper bunch perimeter
    for lx, ly, col in [
        (29, 7, yel[4]), (30, 7, yel[5]), (35, 3, yel[5]), (36, 2, yel[5]),
        (45, 7, yel[4]), (46, 8, yel[3]), (43, 11, yel[2]), (32, 11, yel[2]),
    ]:
        put_px(leaf_layer, lx, ly, col)

    # Bunch 2: Opposite lower-right / front-bottom tip (dense fan of yellow birch leaves)
    lower_clumps = [
        (28, 25, 4.2, 2.8),
        (33, 23, 4.8, 3.2),
        (38, 25, 4.5, 3.0),
        (32, 27, 4.6, 2.5),
        (37, 27, 4.0, 2.5),
    ]
    build_dense_leaf_bunch(33, 25, lower_clumps)

    # Stray pointed leaf tips around lower bunch perimeter
    for lx, ly, col in [
        (24, 25, yel[4]), (25, 24, yel[5]), (33, 20, yel[5]), (42, 24, yel[4]),
        (43, 25, yel[3]), (41, 28, yel[2]), (27, 28, yel[2]),
    ]:
        put_px(leaf_layer, lx, ly, col)

    # Poke a couple of white birch twig glimpses into the base of each leaf bunch so attachment is unmistakable
    for wx, wy, wcol in [
        (32, 9, birch[5]), (33, 9, birch[4]), (34, 8, birch[5]),
        (29, 25, birch[5]), (30, 25, birch[4]), (31, 24, birch[5]),
    ]:
        put_px(leaf_layer, wx, wy, wcol)

    # Outline yellow leaf bunches with darkest yellow-brown ramp shade yel[0]
    apply_material_outline(leaf_layer, yel[0])
    composite_over(img, leaf_layer)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-umbrella-thorn-sapling", (32, 32), make_umbrella_thorn_sapling()),
        ("fa-trailing-ivy-stone", (32, 16), make_trailing_ivy_stone()),
        ("fa-broken-birch-crown", (48, 32), make_broken_birch_crown()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()