import math
import os
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE = {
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


C = {ramp: [hex_to_rgba(hx) for hx in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in C.values()
    for rgba in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hspan(img, x0, x1, y, color):
    for x in range(int(x0), int(x1) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def draw_fallen_banana_blossom():
    """16x16 px: Deep-purple banana blossom on its side with overlapping red bracts."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque ground contact shadow under belly, stalk, and tip
    px(img, 2, 8, C["soil"][0])
    px(img, 3, 10, C["soil"][0])
    hspan(img, 4, 12, 12, C["ink"][0])
    px(img, 3, 12, C["soil"][0])
    px(img, 13, 12, C["soil"][0])
    hspan(img, 11, 13, 11, C["ink"][0])
    px(img, 14, 10, C["soil"][0])
    hspan(img, 5, 10, 13, C["soil"][0])

    # Base silhouette blocks via polygon before crisp material shading & outlines
    draw.polygon([(3, 3), (6, 2), (10, 4), (14, 8), (11, 10), (5, 11), (3, 9)], fill=C["rooftile"][1])
    draw.rectangle([1, 4, 3, 6], fill=C["moss"][2])

    # Blunt cut stalk end (upper-left, 3/4 oval cut face + short collar)
    hspan(img, 2, 3, 3, C["moss"][0])
    px(img, 1, 4, C["moss"][0])
    px(img, 2, 4, C["cream"][4])   # pale cut pith center
    px(img, 3, 4, C["moss"][4])    # lit top plane of green stalk
    px(img, 1, 5, C["moss"][0])
    px(img, 2, 5, C["moss"][5])    # cut inner ring highlight
    px(img, 3, 5, C["moss"][3])
    px(img, 1, 6, C["moss"][0])
    px(img, 2, 6, C["moss"][2])    # shaded cut lower rim
    px(img, 3, 6, C["moss"][1])    # shaded stalk front face
    hspan(img, 2, 3, 7, C["moss"][0])

    # Collar transition into swollen basal red bract (x=3)
    px(img, 3, 3, C["maple"][0])
    px(img, 3, 8, C["red"][1])
    px(img, 3, 9, C["maple"][0])

    # Bract 1 (outermost broad crimson-red bract, x=4..7, top plane y=3..6, front face y=7..10)
    hspan(img, 4, 5, 2, C["red"][0])
    px(img, 6, 2, C["maple"][0])

    # Column x=4
    px(img, 4, 3, C["red"][4])
    px(img, 4, 4, C["red"][5])     # top-left bright waxy highlight
    px(img, 4, 5, C["red"][4])
    px(img, 4, 6, C["red"][3])
    px(img, 4, 7, C["red"][2])
    px(img, 4, 8, C["maple"][2])
    px(img, 4, 9, C["red"][1])
    px(img, 4, 10, C["maple"][0])

    # Column x=5 (plumpest swell)
    px(img, 5, 3, C["red"][4])
    px(img, 5, 4, C["red"][5])
    px(img, 5, 5, C["red"][4])
    px(img, 5, 6, C["red"][3])
    px(img, 5, 7, C["red"][2])
    px(img, 5, 8, C["maple"][2])
    px(img, 5, 9, C["maple"][1])
    px(img, 5, 10, C["red"][0])
    px(img, 5, 11, C["maple"][0])

    # Column x=6
    px(img, 6, 3, C["red"][3])
    px(img, 6, 4, C["red"][4])
    px(img, 6, 5, C["red"][3])
    px(img, 6, 6, C["maple"][3])
    px(img, 6, 7, C["red"][2])
    px(img, 6, 8, C["red"][1])
    px(img, 6, 9, C["maple"][1])
    px(img, 6, 10, C["rooftile"][0])
    px(img, 6, 11, C["maple"][0])

    # Column x=7: overlapping curved V-edge of Bract 1 with floret peek
    px(img, 7, 3, C["maple"][0])
    px(img, 7, 4, C["red"][3])
    px(img, 7, 5, C["red"][4])     # raised pointed tip of Bract 1
    px(img, 7, 6, C["maple"][0])   # overlap shadow crease
    px(img, 7, 7, C["cream"][4])   # tiny pale floret tip tucked under bract lip
    px(img, 7, 8, C["maple"][0])   # lower overlap crease
    px(img, 7, 9, C["rooftile"][1])
    px(img, 7, 10, C["maple"][1])
    px(img, 7, 11, C["maple"][0])

    # Bract 2 (overlapping red-plum middle bract, x=8..10)
    px(img, 8, 3, C["maple"][0])
    px(img, 8, 4, C["pink"][2])    # waxy magenta-purple bloom on top plane
    px(img, 8, 5, C["pink"][3])    # top-plane sheen
    px(img, 8, 6, C["red"][3])
    px(img, 8, 7, C["maple"][3])
    px(img, 8, 8, C["maple"][2])
    px(img, 8, 9, C["rooftile"][1])
    px(img, 8, 10, C["rooftile"][0])
    px(img, 8, 11, C["maple"][0])

    px(img, 9, 4, C["maple"][0])
    px(img, 9, 5, C["pink"][2])
    px(img, 9, 6, C["red"][3])
    px(img, 9, 7, C["red"][2])
    px(img, 9, 8, C["maple"][2])
    px(img, 9, 9, C["rooftile"][1])
    px(img, 9, 10, C["maple"][1])
    px(img, 9, 11, C["rooftile"][0])

    # Column x=10: second overlapping bract tip seam
    px(img, 10, 4, C["rooftile"][0])
    px(img, 10, 5, C["red"][2])
    px(img, 10, 6, C["red"][3])    # pointed tip of Bract 2
    px(img, 10, 7, C["maple"][0])  # overlap crease
    px(img, 10, 8, C["rooftile"][2])
    px(img, 10, 9, C["maple"][0])  # lower overlap crease
    px(img, 10, 10, C["rooftile"][0])

    # Bract 3 & deep-purple apical cone tapering to pointed tip (x=11..14)
    px(img, 11, 5, C["rooftile"][0])
    px(img, 11, 6, C["pink"][2])   # deep purple-rose waxy top plane
    px(img, 11, 7, C["pink"][1])
    px(img, 11, 8, C["rooftile"][2])
    px(img, 11, 9, C["rooftile"][1])
    px(img, 11, 10, C["maple"][0])

    px(img, 12, 6, C["rooftile"][0])
    px(img, 12, 7, C["pink"][1])
    px(img, 12, 8, C["rooftile"][1])
    px(img, 12, 9, C["maple"][1])
    px(img, 12, 10, C["rooftile"][0])

    px(img, 13, 7, C["rooftile"][0])
    px(img, 13, 8, C["rooftile"][2])
    px(img, 13, 9, C["maple"][1])
    px(img, 13, 10, C["maple"][0])

    # Pointed tip at x=14
    px(img, 14, 8, C["rooftile"][1])
    px(img, 14, 9, C["rooftile"][0])

    return img


def draw_foliage_cluster(img, cx, cy, rx, ry, bright=True):
    """Draws a notched 3/4 top-down wild-pear leaf cluster with top-left light."""
    mask = set()
    x0 = int(math.floor(cx - rx - 2))
    x1 = int(math.ceil(cx + rx + 2))
    y0 = int(math.floor(cy - ry - 2))
    y1 = int(math.ceil(cy + ry + 2))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(dy, dx)
            # Jagged leaf-tip serration around perimeter
            lobe = 1.0 + 0.14 * math.cos(ang * 5.0 + cx * 0.7) + 0.08 * math.sin(ang * 3.0)
            if dx * dx + dy * dy <= lobe * lobe:
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = any(
            (nx, ny) not in mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, C["foliage"][0])
            continue

        dx = (x - cx) / max(1.0, float(rx))
        dy = (y - cy) / max(1.0, float(ry))
        # 3/4 top-down lighting: top plane (-dy) + top-left directional light (-dx)
        light = -0.58 * dy - 0.42 * dx
        if not bright:
            light -= 0.22

        if light > 0.42:
            col = C["foliage"][6] if (x + y) % 2 == 0 else C["foliage"][5]
        elif light > 0.16:
            col = C["foliage"][5]
        elif light > -0.10:
            col = C["foliage"][4]
        elif light > -0.34:
            col = C["foliage"][3]
        else:
            col = C["foliage"][2] if (x + y) % 2 == 0 else C["foliage"][1]
        px(img, x, y, col)


def draw_hanging_leaf(img, tx, ty, bx, by, half_w, bright=True):
    """Draws an individual pointed drooping wild-pear leaf from base (bx,by) to tip (tx,ty)."""
    dx = tx - bx
    dy = ty - by
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px_v, py_v = -uy, ux

    mask = set()
    min_x = int(min(bx, tx) - half_w - 2)
    max_x = int(max(bx, tx) + half_w + 2)
    min_y = int(min(by, ty) - half_w - 2)
    max_y = int(max(by, ty) + half_w + 2)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            along = (x - bx) * ux + (y - by) * uy
            perp = (x - bx) * px_v + (y - by) * py_v
            u = along / length
            if 0.0 <= u <= 1.0:
                w = half_w * math.sin(u * math.pi) ** 0.75
                if abs(perp) <= w:
                    mask.add((x, y))

    for (x, y) in mask:
        is_edge = any(
            (nx, ny) not in mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, C["foliage"][0])
        else:
            along = ((x - bx) * ux + (y - by) * uy) / length
            perp = (x - bx) * px_v + (y - by) * py_v
            if abs(perp) < 0.55 and along < 0.75:
                px(img, x, y, C["foliage"][5] if bright else C["foliage"][4])
            elif perp < 0 and along < 0.65:
                px(img, x, y, C["foliage"][5] if bright else C["foliage"][4])
            elif along < 0.72:
                px(img, x, y, C["foliage"][4] if bright else C["foliage"][3])
            else:
                px(img, x, y, C["foliage"][2] if not bright else C["foliage"][3])


def draw_squat_pear(img, cx, top_y):
    """Draws a crisp 7x7 squat yellow pear in 3/4 view with stem and calyx dimple."""
    # Short woody stem attaching to drooping branch
    px(img, cx, top_y - 2, C["wood"][3])
    px(img, cx + 1, top_y - 2, C["wood"][0])
    px(img, cx, top_y - 1, C["wood"][2])
    px(img, cx + 1, top_y - 1, C["wood"][0])

    Y = C["yellow"]
    O = C["orange"]
    W = C["wood"]

    rows = [
        # dy = 0: narrow neck top outline
        (-1, [Y[0], Y[0], Y[0]]),
        # dy = 1: narrow squat neck (width 5)
        (-2, [Y[0], Y[5], Y[4], Y[3], Y[0]]),
        # dy = 2: flaring upper squat belly (width 7)
        (-3, [Y[0], Y[5], Y[5], Y[4], Y[3], Y[2], Y[0]]),
        # dy = 3: full squat widest belly (width 7)
        (-3, [Y[0], Y[4], Y[5], Y[4], Y[3], Y[2], Y[0]]),
        # dy = 4: heavy lower belly with ripe warm fleck (width 7)
        (-3, [Y[0], Y[3], Y[4], Y[3], O[3], Y[1], Y[0]]),
        # dy = 5: rounded bottom face with dark calyx dimple (width 5)
        (-2, [Y[0], Y[2], W[0], Y[1], Y[0]]),
        # dy = 6: bottom outline (width 3)
        (-1, [Y[0], Y[0], Y[0]]),
    ]

    for dy, (start_dx, colors) in enumerate(rows):
        for i, col in enumerate(colors):
            px(img, cx + start_dx + i, top_y + dy, col)


def draw_wind_bent_pear_sapling():
    """32x48 px: Young wild pear bent almost to the ground under 3 squat yellow pears."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadows (left under upright trunk roots, right under hanging tip)
    # Left root contact shadow (x=2..10, y=42..45)
    draw.polygon([(2, 43), (5, 42), (9, 42), (10, 44), (8, 45), (3, 45)], fill=C["soil"][0])
    hspan(img, 4, 8, 43, C["ink"][0])
    hspan(img, 4, 8, 44, C["ink"][0])
    px(img, 3, 43, C["soil"][2])
    px(img, 9, 44, C["soil"][1])

    # Right contact shadow directly below the drooping leafy tip (x=19..27, y=44..45)
    hspan(img, 19, 27, 44, C["soil"][0])
    hspan(img, 20, 26, 45, C["soil"][0])
    hspan(img, 21, 25, 44, C["ink"][0])
    hspan(img, 22, 24, 45, C["ink"][0])

    # 2. Backing shaded foliage tufts (upper arch & right drooping limb; x=9..15 below y=14 kept clear)
    draw_foliage_cluster(img, 8, 10, 4.2, 3.6, bright=False)
    draw_foliage_cluster(img, 15, 7, 5.2, 3.8, bright=False)
    draw_foliage_cluster(img, 22, 9, 4.8, 3.8, bright=False)
    draw_foliage_cluster(img, 25, 14, 4.4, 3.8, bright=False)
    draw_foliage_cluster(img, 21, 19, 3.8, 3.6, bright=False)
    draw_foliage_cluster(img, 25, 26, 4.2, 4.0, bright=False)
    draw_foliage_cluster(img, 23, 33, 4.0, 3.8, bright=False)

    # 3. Upright wooden trunk on left, root flare, sweeping top arch, and drooping branches
    W = C["wood"]

    # Root flare in 3/4 view (y=39..43, x=3..10)
    # Left root toe
    px(img, 3, 42, W[0])
    px(img, 4, 41, W[0])
    px(img, 4, 42, W[4])
    px(img, 3, 43, W[0])
    px(img, 4, 43, W[1])
    px(img, 5, 40, W[0])
    px(img, 5, 41, W[4])
    px(img, 5, 42, W[2])
    px(img, 5, 43, W[0])

    # Center-front root ridge
    px(img, 6, 40, W[4])
    px(img, 6, 41, W[5])
    px(img, 6, 42, W[3])
    px(img, 6, 43, W[2])
    px(img, 6, 44, W[0])
    px(img, 7, 40, W[3])
    px(img, 7, 41, W[2])
    px(img, 7, 42, W[1])
    px(img, 7, 43, W[0])

    # Right root toe (stops cleanly at x=10 to preserve gap)
    px(img, 8, 40, W[1])
    px(img, 8, 41, W[3])
    px(img, 8, 42, W[1])
    px(img, 8, 43, W[0])
    px(img, 9, 41, W[0])
    px(img, 9, 42, W[3])
    px(img, 9, 43, W[0])
    px(img, 10, 42, W[0])
    px(img, 10, 43, W[0])

    # Tiny moss/grass sprout beside left root
    px(img, 2, 41, C["moss"][3])
    px(img, 2, 42, C["moss"][1])

    # Upright lower trunk (y=29..39, x=5..8, width 4)
    for y in range(29, 40):
        px(img, 5, y, W[0])
        px(img, 6, y, W[5] if y % 4 == 1 else W[4])
        px(img, 7, y, W[2] if y % 3 == 0 else W[3])
        px(img, 8, y, W[0])
    # Subtle bark knot / shading on trunk
    px(img, 7, 35, W[1])
    px(img, 6, 32, C["cedar"][4])

    # Upright mid trunk (y=15..28, x=5..7, width 3)
    for y in range(15, 29):
        px(img, 5, y, W[0])
        px(img, 6, y, W[5] if y % 5 == 0 else W[4])
        px(img, 7, y, W[0])
    # Slightly thicker bark shadow transition at y=27..28
    px(img, 7, 27, W[1])
    px(img, 8, 27, W[0])
    px(img, 7, 28, W[1])
    px(img, 8, 28, W[0])

    # Small wild-pear side spur & leaf tuft on OUTER LEFT of trunk (x=1..4, y=20..25)
    px(img, 4, 25, W[3])
    px(img, 4, 26, W[0])
    px(img, 3, 24, W[4])
    px(img, 3, 25, W[0])
    draw_hanging_leaf(img, 1, 21, 4, 24, 1.7, bright=True)
    draw_hanging_leaf(img, 1, 24, 4, 24, 1.5, bright=False)

    # Flexible upper bend arching right over the gap (y=7..15, x=6..23)
    arch_segments = [
        # (x, y_top_outline, y_lit, y_mid, y_bot_outline)
        (6, 12, 13, 14, 15),
        (7, 11, 12, 13, 14),
        (8, 10, 11, 12, 13),
        (9, 9, 10, 11, 12),
        (10, 8, 9, 10, 11),
        (11, 8, 9, 10, 11),
        (12, 7, 8, 9, 10),
        (13, 7, 8, 9, 10),
        (14, 7, 8, 9, 10),
        (15, 7, 8, 9, 10),
        (16, 7, 8, 9, 10),
        (17, 7, 8, 9, 10),
        (18, 8, 9, 10, 11),
        (19, 8, 9, 10, 11),
        (20, 9, 10, 11, 12),
        (21, 10, 11, 12, 13),
        (22, 11, 12, 13, 14),
    ]
    for x, yt, yl, ym, yb in arch_segments:
        px(img, x, yt, W[0])
        px(img, x, yl, W[5] if x < 16 else W[4])
        px(img, x, ym, W[3] if x < 18 else W[2])
        px(img, x, yb, W[0])

    # Drooping slender branches pulled nearly straight down on the right (x=20..26, y=13..35)
    # Outer drooping twig toward Pear 2 & lower tip
    draw.line([(22, 12), (25, 16), (25, 25), (23, 35)], fill=W[0], width=2)
    draw.line([(22, 12), (24, 16), (24, 25), (23, 34)], fill=W[3], width=1)
    # Inner right twig toward Pear 3 (stays at x >= 20)
    draw.line([(20, 11), (21, 19), (20, 26)], fill=W[0], width=2)
    draw.line([(20, 11), (20, 19), (20, 26)], fill=W[4], width=1)

    # 4. Lit 3/4 upper canopy foliage clusters & drooping leafy tip
    draw_foliage_cluster(img, 8, 6, 4.0, 3.2, bright=True)
    draw_foliage_cluster(img, 14, 5, 4.6, 3.0, bright=True)
    draw_foliage_cluster(img, 20, 6, 4.4, 3.2, bright=True)
    draw_foliage_cluster(img, 26, 11, 3.8, 3.2, bright=True)
    draw_foliage_cluster(img, 23, 16, 3.4, 2.8, bright=True)
    draw_foliage_cluster(img, 20, 23, 3.0, 2.8, bright=True)
    draw_foliage_cluster(img, 27, 29, 3.2, 3.0, bright=False)

    # Low-hanging leafy tip reaching y=42 (just above ground shadow at y=44), x=18..28
    draw_foliage_cluster(img, 23, 35, 3.8, 3.0, bright=True)
    draw_hanging_leaf(img, 20, 40, 22, 34, 2.1, bright=True)
    draw_hanging_leaf(img, 26, 40, 24, 34, 2.1, bright=False)
    draw_hanging_leaf(img, 23, 42, 23, 35, 2.2, bright=True)
    # Crisp 1px lowest leaf tip at y=42
    px(img, 23, 41, C["foliage"][3])
    px(img, 23, 42, C["foliage"][0])

    # 5. Three squat yellow pears weighing down the sapling (staggered, non-overlapping)
    draw_squat_pear(img, 19, 12)   # Pear 1: upper bend (x=16..22, y=12..18)
    draw_squat_pear(img, 26, 19)   # Pear 2: outer mid bend (x=23..29, y=19..25)
    draw_squat_pear(img, 20, 27)   # Pear 3: lower droop above leafy tip (x=17..23, y=27..33)

    # Tiny natural leaf-tip overlaps nudging top shoulder of stems
    px(img, 17, 12, C["foliage"][4])
    px(img, 18, 11, C["foliage"][0])
    px(img, 24, 19, C["foliage"][3])
    px(img, 25, 18, C["foliage"][0])
    px(img, 18, 27, C["foliage"][4])
    px(img, 19, 26, C["foliage"][0])

    return img


def draw_burdock_leaf(img, bx, by, tx, ty, half_width, curl_mode="front_side", light_bias=0.0):
    """
    Draws one broad cordate (heart-shaped) burdock leaf from base (bx,by) to tip (tx,ty),
    with turned-out tip / front margin showing pale felted underside.
    """
    dx = tx - bx
    dy = ty - by
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px_v, py_v = -uy, ux

    inside = {}
    x0 = int(min(bx, tx) - half_width - 4)
    x1 = int(max(bx, tx) + half_width + 4)
    y0 = int(min(by, ty) - half_width - 4)
    y1 = int(max(by, ty) + half_width + 4)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            along = (x - bx) * ux + (y - by) * uy
            perp = (x - bx) * px_v + (y - by) * py_v
            u = along / length

            # Cordate basal heart notch: indented at perp=0, plump rounded lobes on both sides
            r_lobe = min(1.0, abs(perp) / max(1.0, 0.48 * half_width))
            u_min = 0.04 - 0.20 * math.sin(r_lobe * math.pi * 0.5)

            if u < u_min or u > 1.0:
                continue

            s = max(0.0, min(1.0, (u - u_min) / max(0.01, 1.0 - u_min)))
            # Broad heart blade envelope + wavy burdock margin
            env = half_width * 2.24 * (s ** 0.45) * ((1.0 - s) ** 0.78)
            env *= 1.0 + 0.05 * math.sin(s * 13.0)

            if abs(perp) <= env:
                dist_edge = env - abs(perp)
                # Screen-Y offset relative to leaf midrib (>0 means front/+y facing margin)
                dy_from_rib = perp * py_v

                is_underside = False
                if curl_mode == "front_center":
                    # Broad heart-shaped front tip and front lobes curling outward
                    u_fold = 0.57 + 0.05 * (abs(perp) / max(1.0, half_width))
                    if u >= u_fold or (u >= 0.42 and dist_edge <= 1.8):
                        is_underside = True
                elif curl_mode == "front_side":
                    # Outward-turned tip + front-facing lower margin showing pale underside
                    if u >= 0.65 or (dy_from_rib > 0.4 and u >= 0.24 and dist_edge <= 2.3):
                        is_underside = True
                elif curl_mode == "back":
                    # Subtle upturned tip curl on back leaves
                    if u >= 0.80 or (dy_from_rib > 0.8 and u >= 0.58 and dist_edge <= 1.4):
                        is_underside = True

                inside[(x, y)] = (u, s, perp, env, dist_edge, is_underside)

    mask_coords = set(inside.keys())

    for (x, y), (u, s, perp, env, dist_edge, is_underside) in inside.items():
        is_outline = any(
            (nx, ny) not in mask_coords
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            px(img, x, y, C["midori"][0] if is_underside else C["foliage"][0])
            continue

        # Check if pixel sits directly on the fold crease between upper blade and upturned underside
        touches_upper = any(
            (nx, ny) in inside and not inside[(nx, ny)][5]
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )

        if is_underside:
            if touches_upper:
                # Crisp dark crease line where blade curls over
                px(img, x, y, C["midori"][2])
                continue

            # Pale woolly burdock underside shaded from top-left light
            top_left = -0.06 * (x - 15.5) - 0.05 * (y - 14.0) + light_bias
            if abs(perp) <= 0.65 and u < 0.92:
                # Raised pale underside midrib
                col = C["midori"][7] if top_left >= -0.15 else C["midori"][6]
            elif top_left > 0.22 or (dist_edge <= 1.3 and x < 17):
                col = C["midori"][7]
            elif top_left > -0.10:
                col = C["midori"][6]
            elif top_left > -0.45:
                col = C["midori"][5]
            else:
                col = C["midori"][4]
            px(img, x, y, col)
        else:
            # Dark-green burdock upper blade with central petiole/midrib & lateral veins
            if abs(perp) <= 0.62 and u < 0.78:
                if u < 0.16:
                    # Reddish-purple burdock stalk tinge near low crown
                    col = C["pink"][2] if x <= 16 else C["brick"][2]
                elif u < 0.48:
                    col = C["midori"][5]
                else:
                    col = C["midori"][4]
                px(img, x, y, col)
                continue

            # Angled lateral veins branching from midrib
            vein1 = abs((u - 0.24) - 0.055 * abs(perp)) < 0.042 and abs(perp) < env * 0.78
            vein2 = abs((u - 0.44) - 0.055 * abs(perp)) < 0.042 and abs(perp) < env * 0.72

            # Cushion/dome normal across each half-blade + global top-left directional light
            lobe_bulge = math.sin(min(1.0, abs(perp) / max(1.0, env)) * math.pi)
            light = (
                -0.045 * (x - 15.5)
                - 0.045 * (y - 12.5)
                + 0.22 * lobe_bulge
                + light_bias
            )
            # Recess slightly near low crown
            if u < 0.15:
                light -= 0.22

            if vein1 or vein2:
                col = C["foliage"][4] if light > -0.15 else C["midori"][4]
            elif light > 0.34:
                col = C["foliage"][5]
            elif light > 0.08:
                col = C["foliage"][4]
            elif light > -0.20:
                col = C["foliage"][3]
            elif light > -0.45:
                col = C["foliage"][2]
            else:
                col = C["foliage"][1]
            px(img, x, y, col)


def draw_burdock_rosette():
    """32x32 px: Five broad heart-shaped burdock leaves from a low crown with pale front undersides."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque ground contact shadows beneath front leaves and deep notches
    draw.polygon([(2, 21), (10, 19), (21, 19), (29, 21), (26, 26), (19, 30), (12, 30), (5, 26)], fill=C["soil"][0])
    draw.polygon([(4, 22), (11, 20), (20, 20), (27, 22), (24, 26), (18, 29), (13, 29), (7, 26)], fill=C["ink"][0])

    # 2. Back two broad burdock leaves (Leaf 1: Back-Left, Leaf 2: Back-Right)
    draw_burdock_leaf(img, 13.6, 11.2, 2.5, 2.8, 4.9, curl_mode="back", light_bias=0.18)
    draw_burdock_leaf(img, 17.4, 11.2, 28.5, 2.8, 4.9, curl_mode="back", light_bias=-0.08)

    # 3. Mid/Front side leaves turning outward along front (Leaf 3: Front-Left, Leaf 4: Front-Right)
    draw_burdock_leaf(img, 12.6, 13.8, 1.8, 21.0, 5.2, curl_mode="front_side", light_bias=0.08)
    draw_burdock_leaf(img, 18.4, 13.8, 29.2, 21.0, 5.2, curl_mode="front_side", light_bias=-0.16)

    # 4. Sunken low central crown (converging reddish-sage petioles & tightly curled inner buds)
    draw.polygon([(13, 11), (18, 11), (19, 14), (16, 16), (12, 14)], fill=C["foliage"][0])
    hspan(img, 14, 17, 12, C["foliage"][1])
    hspan(img, 13, 18, 13, C["foliage"][1])
    hspan(img, 14, 17, 14, C["brick"][1])

    # Petiole stalks radiating from low crown into all 5 leaves
    px(img, 13, 11, C["pink"][2])
    px(img, 18, 11, C["brick"][2])
    px(img, 12, 13, C["pink"][2])
    px(img, 19, 13, C["brick"][2])

    # Two young woolly inner crown buds nestled in center (x=14..17, y=11..13)
    px(img, 14, 11, C["midori"][7])
    px(img, 15, 11, C["midori"][5])
    px(img, 14, 12, C["midori"][6])
    px(img, 15, 12, C["moss"][4])
    px(img, 16, 12, C["midori"][6])
    px(img, 17, 12, C["midori"][4])
    px(img, 15, 13, C["brick"][2])
    px(img, 16, 13, C["pink"][1])

    # 5. Leaf 5 (Front-Center): broad cordate leaf projecting forward, tip turning outward
    draw_burdock_leaf(img, 15.5, 15.0, 15.5, 28.5, 6.1, curl_mode="front_center", light_bias=-0.02)

    # Reinforce front petiole bridge from crown notch into Front-Center leaf midrib
    px(img, 15, 14, C["pink"][2])
    px(img, 16, 14, C["brick"][2])
    px(img, 15, 15, C["midori"][6])
    px(img, 16, 15, C["midori"][5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fallen-banana-blossom", (16, 16), draw_fallen_banana_blossom()),
        ("fa-wind-bent-pear-sapling", (32, 48), draw_wind_bent_pear_sapling()),
        ("fa-burdock-rosette", (32, 32), draw_burdock_rosette()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()