import os
import sys
import math
import random
from pathlib import Path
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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Color {(r,g,b)} at ({x},{y}) not in palette")

def make_prayer_bead_coil():
    # 16x16 sprite: Large coral beads forming a loose double coil on a cream silk square,
    # with one dark jade bead and a gold tassel at the front.
    T = (0, 0, 0, 0)
    SH = PAL["ink"][1]  # soft contact shadow
    
    # Cream silk square ramp
    C0, C1, C2, C3, C4, C5, C6 = PAL["cream"]
    # Coral beads ramp (aka/red)
    R0, R1, R2, R3, R4, R5 = PAL["red"]
    # Dark jade parent bead ramp
    J0, J1, J2, J3, J4, J5 = PAL["teal"]
    # Gold tassel ramp
    Y0, Y1, Y2, Y3, Y4, Y5 = PAL["yellow"]

    grid = [
        # y=0: transparent top margin
        [T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T,  T],
        # y=1: top edge of cream silk cushion + back coil crown
        [T,  T,  C0, C0, C0, R0, R0, R0, R0, R0, R0, C0, C0, C0, T,  T],
        # y=2: silk top plane + outer coral beads (top-left lit)
        [T,  C0, C5, C6, R0, R5, R4, R2, R5, R4, R2, R0, C5, C4, C0, T],
        # y=3: outer coral beads + inner silk showing
        [T,  C0, C6, R0, R5, R4, R2, R1, R3, R2, R4, R3, R0, C4, C0, T],
        # y=4: double coil loop (outer + inner loop overlapping on silk)
        [T,  C0, R0, R5, R3, R0, R0, R4, R3, R0, R0, R4, R2, R0, C0, T],
        # y=5: left & right outer beads + inner coil beads
        [T,  C0, R4, R3, R1, R5, R4, R2, R1, R4, R3, R1, R3, R1, C0, T],
        # y=6: inner silk hole + double coil sides
        [T,  C0, R0, R2, R0, R3, R2, C3, C2, R3, R2, R0, R2, R0, C0, T],
        # y=7: lower inner coil + outer front beads
        [T,  C0, C5, R0, R5, R4, R0, R4, R3, R0, R4, R3, R0, C3, C0, T],
        # y=8: front coil converging toward dark jade guru bead
        [T,  C0, C4, R0, R3, R2, R4, R3, R2, R4, R2, R1, R0, C3, C0, T],
        # y=9: front coral beads flanking the dark jade bead (center-front x=7..8)
        [T,  C0, C4, C3, R0, R4, R2, J0, J0, R3, R1, R0, C3, C2, C0, T],
        # y=10: silk front edge + dark jade guru bead (3/4 sphere with top-left highlight)
        [T,  C0, C3, C2, C2, R0, J0, J4, J2, J0, R0, C2, C2, C1, C0, SH],
        # y=11: silk front face thickness (depth) + bottom of jade bead + gold knot cap
        [T,  C0, C1, C1, C1, C1, J0, J2, J1, J0, C1, C1, C1, C1, C0, SH],
        # y=12: silk bottom outline + gold tassel binding knot extending over front edge
        [T,  T,  C0, C0, C0, C0, C0, Y0, Y4, Y2, Y0, C0, C0, C0, SH, T],
        # y=13: contact shadow under silk + gold tassel cords splaying out
        [T,  T,  SH, SH, SH, SH, Y0, Y5, Y3, Y4, Y1, Y0, SH, SH, T,  T],
        # y=14: gold tassel fringe ends
        [T,  T,  T,  T,  T,  T,  Y0, Y3, Y1, Y0, Y2, Y0, SH, T,  T,  T],
        # y=15: tassel shadow tip
        [T,  T,  T,  T,  T,  T,  T,  Y0, Y0, T,  Y0, T,  T,  T,  T,  T],
    ]

    img = Image.new("RGBA", (16, 16), T)
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = grid[y][x]
    return img


def make_petition_knot_tree():
    # 32x32 sprite: A low leafless quince shrub carries pink and saffron cloth knots
    # on its forked twigs, with long ribbon tails dangling across the exposed front roots.
    T = (0, 0, 0, 0)
    img = Image.new("RGBA", (32, 32), T)
    px = img.load()

    def set_px(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32 and c is not None:
            px[x, y] = c

    # Ramps
    W = PAL["wood"]       # W[0]..W[6] bark & twigs
    E = PAL["soil"]       # E[0]..E[5] earth mound under roots
    M = PAL["moss"]       # M[0]..M[5] small moss accents on soil mound
    P = PAL["pink"]       # P[0]..P[5] pink cloth knots & ribbons
    O = PAL["orange"]     # O[0]..O[5] saffron cloth knots & ribbons
    Y = PAL["yellow"]     # Y[0]..Y[5] bright saffron highlight
    SH = PAL["ink"][0]    # ground contact shadow
    SH2 = PAL["ink"][1]

    # 1. Ground contact shadow and low earth mound (3/4 top-down base, y=23..30)
    for y in range(23, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 26.5) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.08:
                if y >= 29 or d > 0.90:
                    set_px(x, y, SH if y >= 29 else E[0])
                elif y == 23 or (y == 24 and x < 16):
                    set_px(x, y, E[3])
                elif x < 14 and y < 27:
                    set_px(x, y, E[2])
                else:
                    set_px(x, y, E[1])

    # Subtle moss tufts on top-left of soil mound
    for (mx, my, mc) in [
        (7, 24, M[2]), (8, 24, M[3]), (9, 25, M[1]),
        (21, 25, M[2]), (22, 25, M[1]), (13, 23, M[3]), (14, 23, M[2])
    ]:
        set_px(mx, my, mc)

    # Helper to draw a textured 3/4 branch/root segment with wood[0] outline
    def draw_wood_blobs(points):
        # First pass: dark outline W[0]
        for (cx, cy, r, _) in points:
            for dy in range(-r - 1, r + 2):
                for dx in range(-r - 1, r + 2):
                    if dx * dx + dy * dy <= (r + 0.65) ** 2:
                        set_px(cx + dx, cy + dy, W[0])
        # Second pass: interior volume shaded top-left light (W[4]/W[5]) to bottom-right dark (W[1]/W[2])
        for (cx, cy, r, bias) in points:
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= (r + 0.15) ** 2:
                        if dx + dy < -0.5:
                            shade = min(6, 4 + bias)
                        elif dx + dy <= 0.5:
                            shade = min(6, 3 + bias)
                        else:
                            shade = max(1, 2 + bias - 1)
                        set_px(cx + dx, cy + dy, W[shade])

    # 2. Exposed gnarled roots sprawling over the front and sides of the mound (y=19..29)
    root_points = [
        # Left curling root
        (13, 21, 1, 0), (11, 22, 1, 0), (9, 23, 1, 0), (7, 25, 1, 0), (5, 26, 0, 0),
        # Front-left prominent exposed root arch
        (14, 22, 1, 1), (13, 24, 1, 1), (11, 26, 1, 0), (10, 28, 1, 0), (9, 29, 0, 0),
        # Center-front plunging root
        (16, 22, 1, 1), (16, 24, 1, 0), (16, 26, 1, 0), (15, 28, 1, 0),
        # Front-right prominent exposed root arch
        (18, 22, 1, 0), (19, 24, 1, 0), (21, 26, 1, 0), (22, 28, 1, 0), (23, 29, 0, 0),
        # Far-right root
        (19, 21, 1, 0), (21, 22, 1, 0), (23, 23, 1, 0), (25, 25, 1, 0), (27, 26, 0, 0),
    ]

    # 3. Low gnarled quince trunk and wide forked crown (y=3..21)
    trunk_and_branches = [
        # Short thick gnarled trunk base (center x=15..17, y=16..21)
        (15, 20, 2, 0), (17, 20, 2, 0),
        (15, 18, 2, 1), (16, 17, 2, 1), (16, 15, 2, 1),
        # Main left bough sweeping out & up
        (14, 15, 2, 1), (12, 14, 2, 1), (10, 12, 1, 1), (8, 11, 1, 1), (6, 9, 1, 1), (4, 8, 0, 1),
        # Left-upper forked twig
        (11, 11, 1, 1), (10, 9, 1, 1), (9, 7, 1, 1), (8, 5, 0, 1), (11, 6, 0, 1),
        # Left-lower forked twig
        (7, 12, 1, 0), (5, 13, 1, 0), (3, 14, 0, 0), (5, 11, 0, 1),
        # Center-back ascending forked bough (top plane of shrub canopy)
        (15, 13, 1, 1), (15, 11, 1, 1), (14, 9, 1, 1), (13, 7, 1, 1), (13, 5, 0, 1),
        (16, 10, 1, 1), (17, 8, 1, 1), (18, 6, 1, 1), (19, 4, 0, 1), (16, 5, 0, 1),
        # Main right bough sweeping out & up
        (18, 15, 2, 0), (20, 14, 2, 0), (22, 12, 1, 0), (24, 11, 1, 0), (26, 9, 1, 0), (28, 8, 0, 0),
        # Right-upper forked twig
        (22, 10, 1, 0), (23, 8, 1, 0), (24, 6, 1, 0), (25, 4, 0, 0), (22, 5, 0, 1),
        # Right-lower forked twig
        (25, 12, 1, 0), (27, 13, 1, 0), (29, 14, 0, 0), (27, 11, 0, 0),
    ]

    draw_wood_blobs(root_points + trunk_and_branches)

    # Extra crisp twig forks & bark crevice details
    twig_pixels = [
        # Left twig tips
        (2, 7, W[0]), (3, 7, W[4]), (3, 8, W[0]),
        (7, 4, W[0]), (8, 4, W[5]), (9, 4, W[0]),
        (12, 4, W[0]), (13, 4, W[5]), (14, 4, W[0]),
        # Center-right twig tips
        (15, 4, W[0]), (16, 4, W[4]), (19, 3, W[0]), (20, 4, W[4]), (20, 5, W[0]),
        (25, 3, W[0]), (26, 4, W[4]), (26, 5, W[0]),
        (29, 7, W[0]), (28, 7, W[3]), (29, 8, W[0]),
        # Bark knot and grain on main trunk
        (15, 16, W[5]), (14, 17, W[5]), (16, 18, W[1]), (17, 19, W[1]),
        (15, 19, W[3]), (16, 20, W[0]), (14, 20, W[4]),
        # Root top-edge highlights where light hits from top-left
        (11, 21, W[5]), (10, 22, W[4]), (13, 23, W[5]), (12, 25, W[4]),
        (16, 23, W[4]), (19, 23, W[3]), (20, 25, W[3]), (22, 22, W[4]),
    ]
    for (x, y, c) in twig_pixels:
        set_px(x, y, c)

    # 4. Helper to draw a volumetric 3/4 cloth knot + long dangling ribbon tails
    def draw_cloth_knot(kx, ky, ramp, tail_points, alt_highlight=None):
        c0, c1, c2, c3, c4, c5 = ramp
        hi = alt_highlight if alt_highlight else c5
        # Bow/knot body with top-left highlight and dark self-outline
        knot_pattern = [
            (-2, -1, c0), (-1, -1, c0), (0, -1, c0), (1, -1, c0), (2, -1, c0),
            (-2,  0, c0), (-1,  0, hi), (0,  0, c4), (1,  0, c3), (2,  0, c0),
            (-2,  1, c0), (-1,  1, c4), (0,  1, c2), (1,  1, c1), (2,  1, c0),
            (-1,  2, c0), ( 0,  2, c0), (1,  2, c0),
        ]
        for dx, dy, col in knot_pattern:
            set_px(kx + dx, ky + dy, col)

        # Ribbon tails: first draw outline (c0) around tail spine, then shaded ribbon core
        for (tx, ty, shade_idx) in tail_points:
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if px[max(0, min(31, tx + ox)), max(0, min(31, ty + oy))] != ramp[0]:
                    set_px(tx + ox, ty + oy, c0)
        for (tx, ty, shade_idx) in tail_points:
            col = hi if shade_idx == 5 else ramp[shade_idx]
            set_px(tx, ty, col)
            # Make upper/middle ribbon 2px wide for clear readability at 1x
            if shade_idx >= 3:
                set_px(tx + 1, ty, ramp[max(1, shade_idx - 2)])
                set_px(tx + 2, ty, c0)

    # 5. Place Pink and Saffron petition knots across the forked twigs,
    # with long ribbon tails draping down across the exposed front roots.

    # Knot 1 (Top-left twig, Pink): drapes down over far-left branch & left root
    draw_cloth_knot(
        6, 9, P,
        [
            (5, 11, 5), (5, 12, 4), (5, 13, 4), (6, 14, 3),
            (6, 15, 4), (6, 16, 3), (7, 17, 3), (7, 18, 2),
            (7, 19, 3), (6, 20, 2), (6, 21, 2), (5, 22, 1)
        ]
    )

    # Knot 2 (Upper-left inner fork, Saffron): long tail draping across left-front exposed root
    draw_cloth_knot(
        11, 7, O,
        [
            (10, 9, 5), (10, 10, 4), (10, 11, 4), (11, 12, 3),
            (11, 13, 4), (11, 14, 3), (11, 15, 4), (12, 16, 3),
            (12, 17, 3), (12, 18, 4), (12, 19, 3), (12, 20, 3),
            (11, 21, 4), (11, 22, 3), (12, 23, 4), (12, 24, 3),
            (11, 25, 2), (10, 26, 2)
        ],
        alt_highlight=Y[4]
    )

    # Knot 3 (Center-top fork, Pink): long central petition ribbon draping down trunk & center root
    draw_cloth_knot(
        16, 6, P,
        [
            (15, 8, 5), (15, 9, 4), (15, 10, 4), (16, 11, 3),
            (16, 12, 4), (16, 13, 3), (15, 14, 4), (15, 15, 3),
            (15, 16, 4), (16, 17, 3), (16, 18, 4), (16, 19, 3),
            (16, 20, 3), (16, 21, 4), (15, 22, 4), (15, 23, 3),
            (16, 24, 4), (16, 25, 3), (15, 26, 2), (15, 27, 1)
        ]
    )

    # Knot 4 (Upper-right fork, Saffron): long tail draping across right-front exposed root
    draw_cloth_knot(
        21, 8, O,
        [
            (21, 10, 5), (21, 11, 4), (20, 12, 4), (20, 13, 3),
            (20, 14, 4), (20, 15, 3), (20, 16, 3), (19, 17, 4),
            (19, 18, 3), (19, 19, 3), (19, 20, 4), (19, 21, 3),
            (20, 22, 4), (20, 23, 3), (20, 24, 4), (21, 25, 3),
            (21, 26, 2), (22, 27, 1)
        ],
        alt_highlight=Y[4]
    )

    # Knot 5 (Far-right branch, Pink): drapes down right side over outer root
    draw_cloth_knot(
        26, 10, P,
        [
            (26, 12, 5), (26, 13, 4), (25, 14, 4), (25, 15, 3),
            (25, 16, 4), (25, 17, 3), (24, 18, 3), (24, 19, 2),
            (24, 20, 3), (25, 21, 2), (25, 22, 2), (26, 23, 1)
        ]
    )

    # Knot 6 (Lower-left front fork, Saffron): shorter knot with double tails crossing front-left root
    draw_cloth_knot(
        9, 13, O,
        [
            (8, 15, 5), (8, 16, 4), (9, 17, 4), (9, 18, 3),
            (9, 19, 4), (9, 20, 3), (9, 21, 4), (8, 22, 3),
            (8, 23, 3), (8, 24, 2), (7, 25, 1)
        ],
        alt_highlight=Y[4]
    )

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = Path(".")
    else:
        out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = {
        "fa-prayer-bead-coil": (make_prayer_bead_coil(), (16, 16)),
        "fa-petition-knot-tree": (make_petition_knot_tree(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, "PNG")

if __name__ == "__main__":
    main()