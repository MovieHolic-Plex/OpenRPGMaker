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
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 999
            dy = (y - cy) / ry if ry > 0 else 999
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_stool():
    """fa-garden-raspberry-cane-stool:
    Low green picking stool with one solid plank seat and a removable wicker berry drawer
    pulled halfway out between its splayed legs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    G = PAL["midori"]     # painted sage-green wood [0..7]
    F = PAL["foliage"]    # richer green accents [0..6]
    W = PAL["straw"]      # wicker drawer [0..5]
    C = PAL["cedar"]      # wicker warm weave [0..6]
    R = PAL["red"]        # raspberries [0..5]
    P = PAL["pink"]       # berry highlights [0..5]
    S = PAL["soil"]       # ground contact shadow [0..5]

    # 1. Soft opaque contact shadow on the ground beneath splayed legs and pulled drawer
    ellipse_fill(img, 15.5, 27.5, 13.0, 2.8, S[1])
    ellipse_fill(img, 15.5, 27.2, 11.0, 2.0, S[0])
    # Extra shadow under protruding front wicker drawer
    ellipse_fill(img, 15.5, 29.0, 7.5, 1.8, S[1])
    ellipse_fill(img, 15.5, 28.8, 5.8, 1.2, S[0])

    # 2. Back splayed legs (visible behind drawer/apron)
    # Back-left leg (slightly recessed)
    for i, y in enumerate(range(14, 25)):
        lx = 6 - (i // 4)
        px(img, lx - 1, y, G[0])
        px(img, lx, y, G[2])
        px(img, lx + 1, y, G[1])
        px(img, lx + 2, y, G[0])
    hline(img, 4, 6, 25, G[0])

    # Back-right leg
    for i, y in enumerate(range(14, 25)):
        rx = 25 + (i // 4)
        px(img, rx - 2, y, G[0])
        px(img, rx - 1, y, G[2])
        px(img, rx, y, G[1])
        px(img, rx + 1, y, G[0])
    hline(img, 25, 27, 25, G[0])

    # Side stretchers / drawer rails connecting back legs to front legs
    for y in range(18, 21):
        hline(img, 6, 9, y, G[1] if y == 19 else G[0])
        hline(img, 22, 25, y, G[1] if y == 19 else G[0])

    # Under-seat apron housing (recessed shadow cavity behind drawer)
    rect(img, 7, 13, 24, 18, G[0])
    rect(img, 8, 14, 23, 17, PAL["ink"][0])

    # 3. Solid painted green plank seat (3/4 top-down: wide top plane y=4..11, front edge y=12..14)
    # Seat top plane: slightly trapezoidal for 3/4 perspective (back narrower, front wider)
    for y in range(4, 12):
        inset = (11 - y) // 3  # 2 at top, 0 at front
        x0 = 4 + inset
        x1 = 27 - inset
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0 or x == x1:
                px(img, x, y, G[0])
            elif y == 5:
                px(img, x, y, G[6] if x < 22 else G[5])
            else:
                # Subtle wood grain running horizontally across solid green plank
                base = G[5] if (x + y * 2) % 11 != 0 else G[4]
                if x < x0 + 3:
                    base = G[6]
                elif x > x1 - 3:
                    base = G[4]
                px(img, x, y, base)

    # Plank grain lines & oval hand-hold slot in center of plank seat
    hline(img, 7, 14, 7, G[4])
    hline(img, 19, 24, 9, G[4])
    hline(img, 8, 12, 10, G[6])
    # Hand-hold cutout slot in middle of picking stool seat
    hline(img, 13, 18, 7, G[1])
    hline(img, 13, 18, 8, G[0])
    px(img, 12, 7, G[2])
    px(img, 19, 7, G[3])
    hline(img, 13, 18, 9, G[6])  # bottom lip catchlight of slot

    # Seat front thickness (beveled front face of solid plank, y=12..14)
    hline(img, 4, 27, 11, G[6])   # bright front-top bevel highlight
    px(img, 4, 11, G[0])
    px(img, 27, 11, G[0])
    for x in range(4, 28):
        if x in (4, 27):
            px(img, x, 12, G[0])
            px(img, x, 13, G[0])
        else:
            c12 = G[3] if x < 20 else G[2]
            c13 = G[2] if x < 18 else G[1]
            px(img, x, 12, c12)
            px(img, x, 13, c13)
    hline(img, 4, 27, 14, G[0])
    # Wooden dowel pegs on front apron corners
    px(img, 7, 12, G[5])
    px(img, 24, 12, G[4])

    # 4. Removable wicker berry drawer pulled halfway out forward (x=9..22, y=14..26)
    # Drawer interior & raspberries visible inside open top half (y=14..19)
    # Side walls of pulled-out wicker drawer receding back under seat
    for y in range(14, 20):
        # Left wicker rim
        px(img, 9, y, W[0])
        px(img, 10, y, W[4] if y % 2 == 0 else C[4])
        # Right wicker rim
        px(img, 21, y, W[3] if y % 2 == 0 else C[3])
        px(img, 22, y, W[0])

    # Drawer interior floor/cavity
    rect(img, 11, 14, 20, 19, C[1])
    hline(img, 11, 20, 14, W[0])  # cast shadow from seat overhang

    # Freshly picked raspberries clustered inside the pulled-out drawer!
    berries = [
        (12, 16), (15, 15), (18, 16), (14, 17), (17, 18), (19, 17), (12, 18)
    ]
    for bx, by in berries:
        rect(img, bx, by, bx + 1, by + 1, R[2])
        px(img, bx, by, R[4])
        px(img, bx + 1, by + 1, R[0])
    # Berry drupelet highlights & tiny green calyx leaves
    px(img, 12, 16, P[3])
    px(img, 15, 15, P[3])
    px(img, 17, 17, R[4])
    px(img, 14, 16, F[4])
    px(img, 18, 15, F[3])

    # Front face of wicker drawer (y=19..25, x=9..22) - distinct woven basket texture
    hline(img, 9, 22, 19, W[0])
    hline(img, 10, 21, 19, W[5])  # top rim of drawer front
    for y in range(20, 26):
        px(img, 9, y, W[0])
        px(img, 22, y, W[0])
        for x in range(10, 22):
            # Alternating checkerboard weave of straw & cedar shades, darker on right/bottom
            is_over = ((x + y) % 2 == 0)
            if y == 25:
                col = W[1] if is_over else C[1]
            elif x >= 19:
                col = W[2] if is_over else C[2]
            elif x <= 12 and y <= 22:
                col = W[4] if is_over else C[5]
            else:
                col = W[3] if is_over else C[3]
            px(img, x, y, col)
    hline(img, 9, 22, 26, W[0])

    # Small wooden pull handle / loop on front of wicker drawer
    hline(img, 14, 17, 22, C[0])
    hline(img, 14, 17, 23, C[5])
    px(img, 13, 23, C[0])
    px(img, 18, 23, C[0])
    hline(img, 14, 17, 24, C[1])

    # 5. Front splayed green legs (overlapping sides cleanly, angling outward from y=14 to y=27)
    # Front-left splayed leg (angles from x=6..8 at y=14 out to x=3..5 at y=27)
    for i, y in enumerate(range(14, 28)):
        shift = (i * 3) // 13  # 0 -> 3 px outward splay
        lx = 6 - shift
        px(img, lx - 1, y, G[0])
        px(img, lx, y, G[5] if y < 22 else G[4])      # top-left lit face
        px(img, lx + 1, y, G[3] if y < 23 else G[2])  # mid green face
        px(img, lx + 2, y, G[1])                      # inner shaded bevel
        px(img, lx + 3, y, G[0])                      # outline
    hline(img, 2, 6, 27, G[0])
    px(img, 3, 26, G[3])

    # Front-right splayed leg (angles from x=23..25 at y=14 out to x=26..28 at y=27)
    for i, y in enumerate(range(14, 28)):
        shift = (i * 3) // 13
        rx = 23 + shift
        px(img, rx - 1, y, G[0])
        px(img, rx, y, G[3] if y < 20 else G[2])      # inner face catching slight light
        px(img, rx + 1, y, G[2] if y < 22 else G[1])  # main shaded right face
        px(img, rx + 2, y, G[1])                      # dark right edge
        px(img, rx + 3, y, G[0])                      # outline
    hline(img, 25, 29, 27, G[0])

    return img


def draw_sandbox():
    """fa-garden-pea-gravel-sandbox:
    A broad terracotta sandbox shaped like an open scallop shell holds pale sand
    inside its fan of thick radiating ribs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["brick"]      # terracotta clay [0..6]
    O = PAL["orange"]     # warm sunlit terracotta accents [0..5]
    K = PAL["cream"]      # pale sand / pea-gravel [0..6]
    S = PAL["soil"]       # contact shadow [0..5]

    # Geometry helper for 3/4 top-down scallop shell:
    # Hinge/auricles at top-back (y=4..8), broad fluted scalloped fan flaring forward (y=9..24),
    # and thick corrugated terracotta front wall (y=21..28).
    cx, hy = 15.5, 5.5  # radial origin near top hinge

    # 7 thick radiating ribs fanning across the open shell (-66 deg to +66 deg from down-vertical)
    rib_angles = [-1.08, -0.72, -0.36, 0.0, 0.36, 0.72, 1.08]

    def shell_radius_at_angle(theta):
        # Scallop outer wave: bulges outward at each rib crest, dips slightly between ribs
        # Base fan radius
        wave = 0.9 * math.cos((theta / 0.36) * math.pi)
        return 19.2 + wave

    # 1. Ground contact shadow under broad scalloped front & side auricles
    for y in range(10, 30):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.5
            dy = (y - 20.5) / 8.8
            if dx * dx + dy * dy <= 1.0 and y >= 15:
                px(img, x, y, S[1])
            if dx * dx + dy * dy <= 0.82 and y >= 17:
                px(img, x, y, S[0])

    # Precompute shell top-plane mask (3/4 foreshortened vertically by 0.72)
    v_scale = 0.74
    top_mask = set()
    inner_mask = set()
    rib_crest_val = {}

    for y in range(3, 25):
        for x in range(1, 31):
            dx = x - cx
            dy = (y - hy) / v_scale
            # Top hinge wings (scallop auricles/ears at y=4..8)
            in_ears = (4 <= y <= 8) and (abs(dx) <= 7.5 - (y - 5) * 0.3) and (y >= 4)
            r = math.hypot(dx, dy)
            theta = math.atan2(dx, max(0.1, dy))  # 0 = straight down/front

            in_fan = False
            if dy >= 0.5 and abs(theta) <= 1.24:
                rmax = shell_radius_at_angle(theta)
                # Smooth corner taper near side edges
                if abs(theta) > 1.08:
                    rmax -= (abs(theta) - 1.08) * 14.0
                if r <= rmax:
                    in_fan = True

            if in_ears or in_fan:
                top_mask.add((x, y))
                # Rib wave value (-1 valley, +1 rib crest)
                w = math.cos((theta / 0.36) * math.pi)
                rib_crest_val[(x, y)] = (w, theta, r)

                # Inner basin boundary (thick 2.5px terracotta rim around fan & hinge)
                rmax_in = shell_radius_at_angle(theta) - 2.8
                if dy >= 3.2 and abs(theta) <= 1.06 and r <= rmax_in:
                    inner_mask.add((x, y))

    # 2. Extrude thick corrugated front/side terracotta wall below top plane (y + 1 .. y + 4)
    wall_depth = 4
    wall_pixels = set()
    for (x, y) in top_mask:
        for d in range(1, wall_depth + 1):
            if (x, y + d) not in top_mask:
                wall_pixels.add((x, y + d, d))

    # Draw front wall with strong 3D fluted scallop columns corresponding to the 7 ribs
    for (x, wy, d) in sorted(wall_pixels, key=lambda t: t[1]):
        # Find parent top pixel above
        py = wy - d
        w, theta, _ = rib_crest_val.get((x, py), (0.0, (x - cx) / 12.0, 15.0))
        # Check if outer silhouette boundary of wall
        is_bottom = ((x, wy + 1) not in top_mask) and not any(
            (x, wy + 1, dd) in wall_pixels for dd in range(1, wall_depth + 1)
        )
        is_left = ((x - 1, wy) not in top_mask) and not any(
            (x - 1, wy, dd) in wall_pixels for dd in range(1, wall_depth + 1)
        )
        is_right = ((x + 1, wy) not in top_mask) and not any(
            (x + 1, wy, dd) in wall_pixels for dd in range(1, wall_depth + 1)
        )

        if is_bottom or is_left or is_right:
            px(img, x, wy, B[0])
        else:
            # Shade by top-left light + rib flute convexity
            light = -theta * 0.8 + w * 0.9 - (d - 1) * 0.35
            if light > 0.65:
                col = B[5]
            elif light > 0.15:
                col = B[4]
            elif light > -0.35:
                col = B[3]
            elif light > -0.85:
                col = B[2]
            else:
                col = B[1]
            px(img, x, wy, col)

    # 3. Draw terracotta top rim, hinge ears, and interior back wall ribs
    for (x, y) in top_mask:
        is_edge = any(
            (x + ox, y + oy) not in top_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        w, theta, r = rib_crest_val[(x, y)]

        if is_edge:
            # Dark terracotta outline around upper/side edges; front lip gets lit crest above wall
            if (x, y + 1) not in top_mask and y >= 14:
                # Front scalloped rim lip: dark outer line is on wall or lip edge, give rim a crisp highlight/midtone
                px(img, x, y, B[5] if x < 18 else B[4])
            else:
                px(img, x, y, B[0])
        elif (x, y) not in inner_mask:
            # Thick sculpted terracotta rim & radiating outer rib tips
            light = -theta * 0.6 + w * 0.85 + (14 - y) * 0.05
            if light > 0.75:
                col = B[6]
            elif light > 0.25:
                col = O[3] if w > 0.4 else B[5]
            elif light > -0.3:
                col = B[4]
            else:
                col = B[3]
            px(img, x, y, col)

    # Reinforce crisp dark outline along very top & side silhouette of top_mask
    for (x, y) in top_mask:
        if (x, y - 1) not in top_mask or (x - 1, y) not in top_mask or (x + 1, y) not in top_mask:
            if y <= 16 or (x <= 4) or (x >= 27):
                px(img, x, y, B[0])

    # Sculpt the hinge plate & radiating rib ridges at the upper back wall before sand fills the lower basin
    # Hinge detail (y=5..8, x=9..22)
    hline(img, 10, 21, 5, B[6])
    hline(img, 11, 20, 6, B[5])
    hline(img, 9, 22, 7, B[3])

    # 4. Fill inner shell basin: upper sloped shell ribs emerging out of pale sand + textured pale sand bed
    rng = random.Random(4201)
    for (x, y) in sorted(inner_mask, key=lambda t: t[1]):
        w, theta, r = rib_crest_val[(x, y)]
        # Inner rim drop-wall at top/back of basin (3/4 depth showing terracotta ribs diving under the sand)
        back_wall_lip = (y - hy) / v_scale < 6.2
        # Thick radiating terracotta ribs also poke slightly above the sand near the back & along rib crests
        rib_ridge_in_sand = (w > 0.58 and r < 12.8) or (w > 0.74 and r < 15.2)

        if back_wall_lip or rib_ridge_in_sand:
            # Terracotta radiating rib inside shell
            if y <= 8 and (x, y - 1) not in inner_mask:
                col = B[1]  # inner rim shadow line under top lip
            else:
                light = -theta * 0.55 + w * 1.1
                if light > 0.8:
                    col = B[6]
                elif light > 0.3:
                    col = B[5]
                elif light > -0.2:
                    col = B[4]
                else:
                    col = B[2]
            px(img, x, y, col)
        else:
            # Pale sand / fine pea-gravel filling the scalloped basin
            # Subtle mounding & shadow tucked against back/left terracotta ribs
            near_back = ((x, y - 1) not in inner_mask) or ((x - 1, y) not in inner_mask)
            # Gentle sand ripples + radial rib undulation underneath
            sand_light = (18 - x) * 0.04 + (16 - y) * 0.03 + w * 0.22
            grain = rng.randint(0, 9)
            if near_back:
                col = K[2]  # ambient occlusion where sand meets inner clay wall
            elif sand_light > 0.32:
                col = K[6] if grain < 4 else K[5]
            elif sand_light > -0.05:
                col = K[5] if grain < 6 else (K[6] if grain == 6 else K[4])
            else:
                col = K[4] if grain < 6 else K[3]
            px(img, x, y, col)

    # Add sculpted sand mounds, tiny pebble speckles, and clear rib dividers around scalloped front inner rim
    # Soft sand dune highlight near center-left
    hline(img, 10, 15, 14, K[6])
    hline(img, 11, 16, 15, K[6])
    hline(img, 16, 21, 17, K[5])
    hline(img, 14, 19, 18, K[3])  # subtle scoop depression shadow
    # Fine pea-gravel speckles in cream ramp
    pebbles = [(9, 15, K[3]), (13, 13, K[6]), (18, 14, K[3]), (22, 16, K[2]),
               (11, 18, K[3]), (15, 19, K[6]), (20, 19, K[3]), (8, 16, K[4]), (23, 15, K[3])]
    for px_x, px_y, pcol in pebbles:
        if (px_x, px_y) in inner_mask:
            px(img, px_x, px_y, pcol)

    # Accentuate the 7 thick radiating terracotta rib tips along the front scalloped lip so the fan reads unmistakably
    for ang in rib_angles:
        for rr in (16.8, 17.8, 18.6):
            rx = int(round(cx + rr * math.sin(ang)))
            ry = int(round(hy + rr * math.cos(ang) * v_scale))
            if (rx, ry) in top_mask and (rx, ry) not in inner_mask:
                px(img, rx, ry, B[6] if ang <= 0.1 else B[5])
                if (rx, ry + 1) not in top_mask:
                    px(img, rx, ry + 1, B[4] if ang <= 0.1 else B[3])

    # Crisp dark terracotta separation line between front rim inner edge and sand where front wall rises
    for (x, y) in inner_mask:
        if (x, y + 1) in top_mask and (x, y + 1) not in inner_mask:
            px(img, x, y + 1, B[5] if x < 17 else B[4])

    return img


def draw_carrot_planter():
    """fa-garden-carrot-planter:
    A tapered orange clay planter leans point-first into the soil with a dark oval mouth
    and a thick spray of carrot greens spilling from one side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    S = PAL["soil"]       # garden soil mound & dark potting soil [0..5]
    E = PAL["earth"]      # crumbly warm soil clods [0..5]
    O = PAL["orange"]     # vibrant carrot-orange terracotta clay [0..5]
    B = PAL["brick"]      # deep clay shading / outline [0..6]
    F = PAL["foliage"]    # lush carrot greens [0..6]
    L = PAL["lawn"]       # bright mid-greens [0..5]

    # Composition (32x32, 3/4 top-down):
    # - Raised bed / loose soil mound at bottom-right/center (x=7..29, y=19..29)
    # - Tapered conical orange clay planter (shaped like a giant carrot pot!) leaning diagonally:
    #   wide circular/oval mouth facing upper-left/top (centered around x=13, y=11),
    #   tapering down-right to its pointed tip buried point-first into the soil at (x=23, y=25).
    # - Thick feathery spray of carrot greens erupting from the dark soil-filled oval mouth and
    #   spilling lushly over the left/lower-left side (x=2..16, y=3..22).

    # 1. Ground soil mound & contact shadow where the tapered planter plunges point-first into earth
    ellipse_fill(img, 18.5, 25.5, 11.0, 4.2, S[0])
    ellipse_fill(img, 18.5, 25.0, 10.0, 3.5, S[2])
    ellipse_fill(img, 18.0, 24.4, 8.2, 2.7, S[3])
    # Crumbly soil clods piled up around the buried tip (around x=19..27, y=22..27)
    clods = [
        (14, 25, 2, 1, S[4]), (17, 26, 2, 1, E[3]), (21, 26, 3, 1, S[3]),
        (24, 24, 2, 1, S[4]), (25, 25, 2, 1, S[1]), (12, 24, 2, 1, S[3]),
        (19, 27, 3, 1, S[1]), (15, 27, 2, 1, S[1]), (23, 22, 2, 1, E[4]),
    ]
    for cx0, cy0, cw, ch, ccol in clods:
        rect(img, cx0, cy0, cx0 + cw, cy0 + ch, ccol)
    # Dark soil crease/socket right around the buried tip
    ellipse_fill(img, 22.0, 24.5, 4.2, 1.8, S[1])
    hline(img, 19, 25, 25, S[0])

    # 2. Tapered orange clay planter body leaning point-first into soil
    # Centerline from mouth center (13.0, 11.0) to buried tip (23.5, 25.5)
    # At each step t in [0..1], cross-section is an ellipse tilted in 3/4 view, shrinking from R=7.0 to R=1.2
    cone_pixels = {}
    steps = 60
    mx, my = 13.5, 11.0
    tx, ty = 23.2, 25.0

    for i in range(steps + 1):
        t = i / steps
        # Slight carrot-like convex taper (stays plump, then tapers toward point)
        rad = 6.8 * ((1.0 - t * 0.84) ** 0.85)
        cx_t = mx + (tx - mx) * t
        cy_t = my + (ty - my) * t
        rx_t = rad * 1.05
        ry_t = rad * 0.78

        x0 = int(math.floor(cx_t - rx_t - 1))
        x1 = int(math.ceil(cx_t + rx_t + 1))
        y0 = int(math.floor(cy_t - ry_t - 1))
        y1 = int(math.ceil(cy_t + ry_t + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx_t) / max(0.5, rx_t)
                dy = (y - cy_t) / max(0.5, ry_t)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Cross-axis coordinate across the leaning cone (positive = upper-right/top lit, negative = lower-left shaded?
                    # Wait: light is from TOP-LEFT! Cone axis goes down-right (+0.58, +0.81).
                    # Normal pointing toward top-left is (-0.5, -0.8) -> perpendicular & axial!
                    # Perpendicular normal pointing UP-RIGHT is (+0.81, -0.58), DOWN-LEFT is (-0.81, +0.58).
                    # Let's compute 3D cylinder-cone normal lighting from top-left light vector L = (-0.6, -0.7, 0.4)
                    nx = dx
                    ny = dy
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    light = (-0.55 * nx - 0.65 * ny + 0.52 * nz)
                    # Carrot-pot decorative horizontal clay ridges (subtle rings along t)
                    ring = math.sin(t * math.pi * 7.0)
                    if (x, y) not in cone_pixels or t < cone_pixels[(x, y)][0]:
                        cone_pixels[(x, y)] = (t, light, ring)

    # Render cone body with crisp dark clay outline (O[0] / B[0]) and 5-shade orange terracotta volume
    cone_set = set(cone_pixels.keys())
    for (x, y), (t, light, ring) in cone_pixels.items():
        is_outline = any(
            (x + ox, y + oy) not in cone_set
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, O[0])
        else:
            adj = light + (0.12 if ring > 0.65 else (-0.10 if ring < -0.75 else 0.0))
            if adj > 0.62:
                col = O[5]
            elif adj > 0.32:
                col = O[4]
            elif adj > 0.0:
                col = O[3]
            elif adj > -0.32:
                col = O[2]
            else:
                col = O[1]
            px(img, x, y, col)

    # Soil overlapping the buried pointed tip at bottom-right so it clearly plunges INTO the earth
    buried_soil = [
        (21, 25, S[1]), (22, 25, S[2]), (23, 25, S[3]), (24, 25, S[2]), (25, 25, S[0]),
        (20, 26, S[0]), (21, 26, S[2]), (22, 26, S[3]), (23, 26, S[4]), (24, 26, S[2]),
        (24, 24, S[3]), (25, 24, E[4]), (20, 25, S[0]),
    ]
    for sx, sy, scol in buried_soil:
        px(img, sx, sy, scol)

    # 3. Thick rolled terracotta collar/rim and dark oval mouth at the upper-left end of the leaning planter
    # Tilted oval mouth plane centered at (13.2, 10.8), major axis tilted ~35 deg (up-right to down-left)
    cos_a = math.cos(-0.62)
    sin_a = math.sin(-0.62)
    rim_outer_rx, rim_outer_ry = 7.6, 5.2
    mouth_rx, mouth_ry = 5.6, 3.5

    rim_pixels = set()
    mouth_pixels = set()
    for y in range(3, 19):
        for x in range(4, 23):
            dx = x - 13.2
            dy = y - 10.8
            ux = dx * cos_a - dy * sin_a
            uy = dx * sin_a + dy * cos_a
            ro = (ux / rim_outer_rx) ** 2 + (uy / rim_outer_ry) ** 2
            rm = (ux / mouth_rx) ** 2 + (uy / mouth_ry) ** 2
            if ro <= 1.0:
                rim_pixels.add((x, y))
            if rm <= 1.0:
                mouth_pixels.add((x, y))

    # Draw thick rolled clay rim
    for (x, y) in rim_pixels:
        if (x, y) in mouth_pixels:
            continue
        is_outer = any(
            (x + ox, y + oy) not in rim_pixels and (x + ox, y + oy) not in cone_set
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_bottom_lip = ((x, y + 1) not in rim_pixels) and ((x, y + 1) in cone_set)
        if is_outer:
            px(img, x, y, O[0])
        elif is_bottom_lip:
            # Collar overhang shadow on cone body right below rim
            px(img, x, y, O[3] if x < 15 else O[2])
            if (x, y + 1) in cone_set and x > 10:
                px(img, x, y + 1, O[1])
        else:
            # Top-left of oval rim gets bright terracotta highlight
            if (x + y) < 23:
                px(img, x, y, O[5])
            elif (x + y) < 26:
                px(img, x, y, O[4])
            else:
                px(img, x, y, O[3])

    # Draw dark oval mouth cavity (clearly visible dark potting soil & shadow inside oval opening)
    for (x, y) in mouth_pixels:
        is_inner_edge = any(
            (x + ox, y + oy) not in mouth_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_inner_edge and y <= 10:
            # Inner upper clay wall of mouth catching dark shade
            px(img, x, y, B[1])
        else:
            # Deep dark oval mouth interior with rich dark soil texture
            if x >= 13 and y <= 11:
                px(img, x, y, PAL["ink"][0])  # deepest dark mouth cavity on upper-right side
            elif (x + y) % 3 == 0:
                px(img, x, y, S[1])
            else:
                px(img, x, y, S[0])

    # Small glimpse of orange carrot crown / root shoulder nestled inside the dark mouth before greens erupt
    px(img, 11, 11, O[4])
    px(img, 12, 11, O[3])
    px(img, 11, 12, O[2])

    # 4. Thick feathery spray of carrot greens spilling lushly from the left/lower-left side of the mouth
    # Keep the upper-right half of the dark oval mouth (around x=13..17, y=8..12) clearly open & visible!
    # Stems arch out from (10..12, 10..13) toward top-left, far-left, and cascading down-left (x=2..13, y=3..22).

    frond_clusters = [
        # (cx, cy, rx, ry) feathery leaf clusters
        (8.5, 7.0, 4.2, 2.5),    # upper-left arching plume
        (5.5, 10.5, 4.0, 2.8),   # far-left spilling plume
        (6.5, 14.8, 4.5, 3.0),   # mid-left thick cascade
        (8.5, 18.5, 3.8, 2.6),   # lower-left spilling tip
        (11.0, 14.5, 2.8, 2.2),  # dense base foliage spilling over left rim
    ]

    foliage_mask = set()
    rng = random.Random(773)
    for fcx, fcy, frx, fry in frond_clusters:
        for y in range(2, 24):
            for x in range(1, 16):
                # Keep upper-right portion of dark oval mouth uncovered
                if x >= 13 and y <= 13:
                    continue
                dx = (x - fcx) / frx
                dy = (y - fcy) / fry
                d2 = dx * dx + dy * dy
                # Feathery serrated carrot-top silhouette: modulate boundary with high-frequency angle notches
                ang = math.atan2(dy, dx)
                feather = 0.82 + 0.24 * math.sin(ang * 7.0 + fcx)
                if d2 <= feather:
                    foliage_mask.add((x, y))

    # Add individual feathery leaflet tips extending from the spray for unmistakable carrot-top silhouette
    leaflet_tips = [
        (5, 5), (6, 4), (7, 4), (9, 4), (10, 5),
        (2, 9), (3, 8), (2, 11), (1, 12), (2, 14),
        (3, 16), (4, 18), (6, 20), (7, 21), (9, 21), (11, 20),
        (11, 7), (12, 8), (12, 16), (13, 17),
    ]
    for lx, ly in leaflet_tips:
        foliage_mask.add((lx, ly))
        if lx + 1 < 14:
            foliage_mask.add((lx + 1, ly))

    # Cast shadow of spilling greens onto left flank of clay planter & ground
    for (x, y) in foliage_mask:
        if (x + 1, y + 1) in cone_set and (x + 1, y + 1) not in foliage_mask:
            px(img, x + 1, y + 1, O[0])
        if y >= 19 and (x + 1, y + 2) not in foliage_mask and img.getpixel((x + 1, y + 2))[3] == 0:
            if y + 2 <= 25 and x >= 5:
                px(img, x + 1, y + 2, S[0])

    # Render carrot greens with dark foliage[0] outline and vibrant feathery highlights (foliage[1..6])
    for (x, y) in foliage_mask:
        is_edge = any(
            (x + ox, y + oy) not in foliage_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Keep crisp dark foliage outline, with a few open serrated tips using F[1]
            px(img, x, y, F[0] if (x + y) % 4 != 0 or y > 16 else F[1])
        else:
            # Feathery texture: alternating bright leaflets and deep crevices, lit from top-left
            light = (12 - x) * 0.14 + (14 - y) * 0.14
            tex = ((x * 3 + y * 5) % 5)
            if light > 1.2 and tex in (0, 1, 2):
                col = F[6]
            elif light > 0.5:
                col = F[5] if tex != 4 else L[3]
            elif light > -0.2:
                col = F[4] if tex in (0, 2) else F[3]
            else:
                col = F[2] if tex != 0 else F[3]
            px(img, x, y, col)

    # Draw crisp bright-green stems radiating out from the carrot crown in the mouth into the feathery plumes
    stems = [
        [(11, 11), (10, 9), (9, 7), (7, 5)],
        [(11, 11), (9, 11), (7, 10), (4, 10)],
        [(11, 12), (9, 13), (7, 14), (5, 16)],
        [(11, 12), (10, 14), (9, 16), (8, 19)],
    ]
    for stem in stems:
        for idx, (sx, sy) in enumerate(stem):
            px(img, sx, sy, F[5] if idx < 2 else F[6])
            if (sx, sy + 1) in foliage_mask and idx < 3:
                px(img, sx, sy + 1, F[2])

    # Final crisp feathery highlights on top-left leaflet clusters
    for hx, hy_p in [(6, 6), (8, 6), (4, 9), (6, 12), (5, 14), (7, 17)]:
        if (hx, hy_p) in foliage_mask:
            px(img, hx, hy_p, F[6])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-raspberry-cane-stool": draw_stool(),
        "fa-garden-pea-gravel-sandbox": draw_sandbox(),
        "fa-garden-carrot-planter": draw_carrot_planter(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()