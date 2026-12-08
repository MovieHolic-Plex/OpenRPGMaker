import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMP = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PALETTE.items()
}

VALID_RGB = {
    hex_to_rgba(c)[:3]
    for cols in PALETTE.values()
    for c in cols
}


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def sample_quad_bezier(p0, p1, p2, steps=60):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        r = mt * mt * p0[2] + 2.0 * mt * t * p1[2] + t * t * p2[2]
        pts.append((x, y, r))
    return pts


def draw_wishbone_tree():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(42)

    fol = RAMP["foliage"]
    moss = RAMP["moss"]
    bark = RAMP["concrete"]
    ibu = RAMP["ibushi"]
    asp = RAMP["asphalt"]
    soil = RAMP["soil"]
    red = RAMP["red"]

    # 1. Soft opaque 3/4 ground contact shadow under roots & canopy drip line
    cx_sh, cy_sh = 15.5, 42.6
    rx_sh, ry_sh = 11.4, 3.4
    for y in range(39, 47):
        for x in range(3, 29):
            dx = (x - cx_sh) / rx_sh
            dy = (y - cy_sh) / ry_sh
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 < 0.36:
                    set_px(px, w, h, x, y, asp[0])
                elif d2 < 0.68:
                    set_px(px, w, h, x, y, soil[0] if (x + y) % 2 == 0 else asp[0])
                else:
                    set_px(px, w, h, x, y, asp[1] if y < 44 else moss[0])

    # 2. Back-layer weeping green leaf strands (behind wishbone branches)
    def draw_strand(col_x, y_top, y_bot, shade_top=4, shade_bot=2):
        length = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            # Outer outline left/right
            if px[col_x - 1, y][3] == 0:
                set_px(px, w, h, col_x - 1, y, fol[0])
            if px[col_x + 1, y][3] == 0:
                set_px(px, w, h, col_x + 1, y, fol[0])
            if y == y_bot:
                set_px(px, w, h, col_x, y, fol[0])
            else:
                t = (y - y_top) / length
                base_idx = round(shade_top * (1.0 - t) + shade_bot * t)
                # Beaded willow leaf texture along the thin drooping strand
                bead = 1 if (y + col_x) % 3 == 0 else 0
                idx = max(1, min(6, base_idx + bead))
                set_px(px, w, h, col_x, y, fol[idx])
        if y_bot + 1 < h and px[col_x, y_bot + 1][3] == 0:
            set_px(px, w, h, col_x, y_bot, fol[1])
            set_px(px, w, h, col_x, y_bot + 1, fol[0])

    # Deep background canopy shadow behind upper wishbone fork
    for y in range(9, 15):
        for x in range(7, 25):
            if 12 <= x <= 19 and y >= 13:
                continue
            set_px(px, w, h, x, y, fol[0] if (x == 7 or x == 24) else fol[1])

    back_strands = [
        (3, 12, 32, 3, 1),
        (8, 13, 33, 3, 1),
        (14, 10, 15, 3, 1),
        (17, 10, 16, 3, 1),
        (23, 13, 32, 3, 1),
        (28, 12, 33, 3, 1),
    ]
    for sx, yt, yb, st, sb in back_strands:
        draw_strand(sx, yt, yb, st, sb)

    # 3. Pale silver-willow trunk, exposed roots, and wishbone arching branches
    wood_samples = []
    # Main lower trunk
    wood_samples.extend(sample_quad_bezier((15.5, 40.0, 3.1), (15.5, 34.0, 2.65), (15.5, 28.0, 3.15), 40))
    # Wishbone split: left and right arching branches
    wood_samples.extend(sample_quad_bezier((14.4, 28.2, 2.55), (4.6, 21.5, 2.35), (10.2, 11.2, 1.95), 60))
    wood_samples.extend(sample_quad_bezier((16.6, 28.2, 2.55), (26.4, 21.5, 2.35), (20.8, 11.2, 1.95), 60))
    # Lateral upper willow boughs supporting wide weeping crown
    wood_samples.extend(sample_quad_bezier((8.3, 18.2, 1.85), (5.3, 15.6, 1.75), (3.4, 13.2, 1.7), 30))
    wood_samples.extend(sample_quad_bezier((22.7, 18.2, 1.85), (25.7, 15.6, 1.75), (27.6, 13.2, 1.7), 30))
    # Four spreading 3/4 exposed gnarled roots
    wood_samples.extend(sample_quad_bezier((14.0, 38.2, 1.95), (10.3, 39.8, 1.8), (7.4, 41.6, 1.68), 30))
    wood_samples.extend(sample_quad_bezier((14.7, 39.4, 2.0), (12.7, 42.0, 1.8), (11.4, 44.0, 1.68), 30))
    wood_samples.extend(sample_quad_bezier((16.3, 39.4, 2.0), (18.3, 42.0, 1.8), (19.6, 44.0, 1.68), 30))
    wood_samples.extend(sample_quad_bezier((17.0, 38.2, 1.95), (20.7, 39.8, 1.8), (23.6, 41.6, 1.68), 30))

    wood_mask = [[False] * w for _ in range(h)]
    wood_norm = [[(0.0, 0.0)] * w for _ in range(h)]

    for y in range(10, 46):
        for x in range(1, 31):
            best_ratio = 999.0
            best_nx, best_ny = 0.0, 0.0
            for sx, sy, sr in wood_samples:
                dx = x - sx
                dy = y - sy
                dist = math.hypot(dx, dy)
                if dist <= sr:
                    ratio = dist / sr
                    if ratio < best_ratio:
                        best_ratio = ratio
                        best_nx = dx / sr
                        best_ny = dy / sr
            if best_ratio <= 1.0:
                wood_mask[y][x] = True
                wood_norm[y][x] = (best_nx, best_ny)

    for y in range(10, 46):
        for x in range(1, 31):
            if not wood_mask[y][x]:
                continue
            nx, ny = wood_norm[y][x]
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < w and 0 <= nyp < h and wood_mask[nyp][nxp]):
                    is_edge = True
                    break
            if is_edge:
                # Darkest shade of pale bark ramp; extra deep occlusion on root bottoms
                if y >= 42 and ny > 0.15:
                    set_px(px, w, h, x, y, ibu[0])
                elif nx + ny > 0.35:
                    set_px(px, w, h, x, y, ibu[0])
                else:
                    set_px(px, w, h, x, y, bark[0])
            else:
                # Top-left directional light + 3/4 top-plane emphasis on wishbone saddle & roots
                light = -0.68 * nx - 0.72 * ny
                if 26 <= y <= 28 and 14 <= x <= 17 and ny < 0.1:
                    light += 0.38
                if y >= 38 and ny < -0.05:
                    light += 0.22

                if light > 0.42:
                    col = bark[6]
                elif light > 0.16:
                    col = bark[5]
                elif light > -0.10:
                    col = bark[4]
                elif light > -0.36:
                    col = bark[3]
                else:
                    col = bark[2]

                # Organic diagonal silver-willow bark striations
                if 28 <= y <= 39 and (x + y * 2) % 7 == 0 and col in (bark[4], bark[3]):
                    col = bark[2]
                elif 28 <= y <= 39 and (x * 2 - y) % 9 == 0 and col == bark[2]:
                    col = bark[1]

                set_px(px, w, h, x, y, col)

    # Small dark willow bark hollow / knot on lower trunk + saddle highlight polish
    set_px(px, w, h, 16, 34, bark[1])
    set_px(px, w, h, 15, 34, bark[3])
    set_px(px, w, h, 15, 27, bark[6])
    set_px(px, w, h, 16, 27, bark[5])

    # Small mossy tufts tucked into the 3/4 root clefts
    moss_tufts = [
        (14, 42, moss[0]), (15, 42, moss[3]), (16, 42, moss[2]), (17, 42, moss[0]),
        (14, 43, moss[0]), (15, 43, moss[2]), (16, 43, moss[1]), (17, 43, moss[0]),
        (9, 43, moss[2]), (10, 43, moss[1]), (9, 44, moss[0]), (10, 44, moss[0]),
        (21, 43, moss[2]), (22, 43, moss[1]), (21, 44, moss[0]), (22, 44, moss[0]),
    ]
    for mx, my, mc in moss_tufts:
        set_px(px, w, h, mx, my, mc)

    # 4. Foreground thin drooping green willow leaf strands
    front_strands = [
        (2, 13, 30, 5, 2),
        (4, 11, 35, 5, 2),
        (6, 12, 26, 5, 3),
        (8, 10, 15, 5, 3),
        (13, 9, 16, 5, 3),
        (16, 9, 14, 5, 3),
        (18, 9, 18, 4, 2),
        (22, 10, 15, 4, 2),
        (25, 12, 27, 4, 2),
        (27, 11, 35, 4, 1),
        (29, 13, 30, 3, 1),
    ]
    for sx, yt, yb, st, sb in front_strands:
        draw_strand(sx, yt, yb, st, sb)

    # Soften upper skirt divider grooves (y = 10..15) so strands flow seamlessly from the crown
    for y in range(10, 16):
        for x in (3, 5, 26, 28):
            if px[x, y] == fol[0]:
                set_px(px, w, h, x, y, fol[2] if x < 16 else fol[1])

    # 5. 3/4 Top-down weeping willow crown (visible top plane ~30% of tree height)
    domes = [
        (15.5, 6.2, 6.0, 4.2, 0.05),   # Back-center bridging crown
        (10.0, 6.8, 5.8, 4.6, 0.15),   # Upper-left sunlit dome
        (21.0, 6.8, 5.8, 4.6, -0.08),  # Upper-right dome
        (6.2, 10.5, 4.9, 3.8, 0.10),   # Front-left cascading shoulder
        (24.8, 10.5, 4.9, 3.8, -0.15), # Front-right cascading shoulder
    ]

    canopy_mask = [[False] * w for _ in range(h)]
    canopy_shade = [[0] * w for _ in range(h)]

    for cx, cy, rx, ry, bias in domes:
        for y in range(2, 16):
            for x in range(1, 31):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Slight organic scallop along the lower canopy overhang
                scallop = 0.07 * math.sin(x * 1.7 + cx) if dy > 0.2 else 0.0
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 + scallop:
                    canopy_mask[y][x] = True
                    # 3/4 top-left illumination: bright upper-left top plane, shaded lower-right lip
                    global_tl = (15.5 - x) * 0.018 + (8.0 - y) * 0.035
                    local_tl = -0.48 * dx - 0.78 * dy + bias + global_tl
                    # Crisp clustered willow-leaf tuft texture
                    tuft = 0.11 if ((x // 2 + y) % 3 == 0 and dy < 0.45) else (-0.07 if (x + y) % 4 == 0 else 0.0)
                    val = local_tl + tuft
                    if val > 0.56:
                        s = 6
                    elif val > 0.28:
                        s = 5
                    elif val > 0.02:
                        s = 4
                    elif val > -0.26:
                        s = 3
                    elif val > -0.52:
                        s = 2
                    else:
                        s = 1
                    canopy_shade[y][x] = s

    for y in range(2, 16):
        for x in range(1, 31):
            if not canopy_mask[y][x]:
                continue
            # Outline outer sky silhouette of canopy with foliage[0]
            sky_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < w and 0 <= nyp < h):
                    sky_edge = True
                elif not canopy_mask[nyp][nxp] and px[nxp, nyp][3] == 0:
                    sky_edge = True
            if sky_edge:
                set_px(px, w, h, x, y, fol[0])
            else:
                set_px(px, w, h, x, y, fol[canopy_shade[y][x]])

    # Hand-placed top-left leaf cluster highlights on the 3/4 canopy top plane
    top_highlights = [
        (8, 4, 6), (9, 4, 6), (7, 5, 6), (8, 5, 5), (10, 5, 6), (11, 4, 6),
        (14, 4, 6), (15, 4, 5), (13, 5, 5), (5, 8, 6), (6, 8, 5), (4, 9, 5),
        (19, 4, 5), (20, 4, 5), (18, 5, 5), (21, 5, 4), (24, 8, 4), (23, 8, 5),
    ]
    for hx, hy, hi in top_highlights:
        if canopy_mask[hy][hx]:
            set_px(px, w, h, hx, hy, fol[hi])

    # 6. Red wish ribbons tied onto the pale wishbone branches and lateral boughs
    ribbon_map = {
        "O": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
    }

    def stamp_ribbon(x0, y0, pattern):
        for dy, row in enumerate(pattern):
            for dx, ch in enumerate(row):
                if ch in ribbon_map:
                    set_px(px, w, h, x0 + dx, y0 + dy, ribbon_map[ch])

    # Ribbon 1: Tied around left main wishbone arch with two hanging crimson tails
    stamp_ribbon(4, 18, [
        "..OOOO..",
        ".O5432O.",
        "O54321O.",
        ".O4O3O..",
        ".O4O3O..",
        ".O3O2O..",
        "OO4OO...",
        "O4O.....",
        "O3O.....",
        "O2O.....",
        ".O......",
    ])

    # Ribbon 2: Tied around right main wishbone arch with fluttering streamers
    stamp_ribbon(19, 17, [
        ".OOOO...",
        "O5432O..",
        "O4321OO.",
        ".O4O3O..",
        ".O4O3O..",
        ".O3O2O..",
        ".O3OO...",
        "OO4O....",
        "O3O.....",
        "O2O.....",
        ".O......",
    ])

    # Ribbon 3: Tied high on upper-left arch, dangling into the open wishbone center
    stamp_ribbon(9, 13, [
        ".OOO.",
        "O54O.",
        ".O4O.",
        ".O4O.",
        ".O3O.",
        ".O3O.",
        ".O2O.",
        "..O..",
    ])

    # Ribbon 4: Tied on outer-right lateral willow bough
    stamp_ribbon(25, 13, [
        ".OO.",
        "O54O",
        ".O4O",
        ".O3O",
        ".O2O",
        "..O.",
    ])

    # Ribbon 5: Tied on outer-left lateral willow bough
    stamp_ribbon(2, 13, [
        ".OO.",
        "O54O",
        "O4O.",
        "O3O.",
        "O2O.",
        ".O..",
    ])

    # Final safety pass: ensure no opaque pixel has any invalid alpha or off-palette color
    _ = rng.randint(0, 1)
    return img


def verify_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_wishbone_tree()
    verify_sprite(sprite, 32, 48)
    out_path = os.path.join(out_dir, "fa-wishbone-tree.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()