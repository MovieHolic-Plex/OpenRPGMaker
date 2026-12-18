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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_pixels = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: out-of-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_prayer_mat() -> Image.Image:
    """Draw fa-braided-reed-prayer-mat (32x32): flat round 3/4 mat of braided golden reeds with spiral pattern and fringe."""
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    stw = PAL["straw"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]

    cx, cy = 15.5, 14.3
    rx, ry = 12.2, 8.9

    # 1. Soft opaque contact shadow on the floor (shifted slightly down-right for top-left light)
    for y in range(32):
        for x in range(32):
            dx = (x - (cx + 0.7)) / (rx + 1.8)
            dy = (y - (cy + 3.0)) / (ry + 1.9)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0 and y >= 13:
                if d2 > 0.84:
                    pset(img, x, y, asp[1])
                else:
                    pset(img, x, y, asp[0])

    # 2. Uniform radial short golden reed fringe all around the flat oval perimeter (no protrusions/legs)
    num_fringe = 48
    for k in range(num_fringe):
        ang = (2.0 * math.pi * k) / num_fringe
        ca, sa = math.cos(ang), math.sin(ang)
        # Base of mat sits ~1.8px lower on the front side due to 3D thickness
        base_cy = cy + (1.8 * sa if sa > 0.0 else 0.2 * sa)
        max_ext = 1.9 if (k % 2 == 0) else 1.15
        lit = (-0.65 * ca - 0.75 * sa)

        steps = 6
        for s in range(steps + 1):
            rr = 0.92 + (max_ext / 11.5) * (s / steps)
            fx = int(round(cx + (rx + 0.2) * rr * ca))
            fy = int(round(base_cy + (ry + 0.2) * rr * sa))
            is_tip = s >= steps - 1
            if lit > 0.2:
                col = yel[4] if is_tip else (stw[4] if k % 2 == 0 else yel[3])
            elif lit > -0.25:
                col = stw[4] if is_tip else (yel[2] if k % 2 == 0 else stw[2])
            else:
                col = yel[2] if is_tip else (stw[1] if k % 2 == 0 else yel[0])
            pset(img, fx, fy, col)

        # Dark notch separator between fringe tufts along the front/right base
        if k % 2 == 1 and sa > 0.15:
            nx = int(round(cx + (rx + 0.4) * 1.01 * ca))
            ny = int(round(base_cy + (ry + 0.4) * 1.01 * sa))
            pset(img, nx, ny, stw[0] if ca > 0 else yel[0])

    # 3. 3D front thickness of the thick braided outer reed coil (2px vertical depth on front half)
    for drop in (2, 1):
        for y in range(32):
            for x in range(32):
                dx = (x - cx) / rx
                dy = (y - (cy + drop)) / ry
                r = math.sqrt(dx * dx + dy * dy)
                if r <= 1.0 and (y - cy) > 1.5:
                    if drop == 2 or r > 0.91:
                        pset(img, x, y, stw[0] if dx > 0.15 else yel[0])
                    else:
                        twist = (x + y) % 3
                        if dx < -0.25:
                            col = yel[3] if twist == 0 else (stw[3] if twist == 1 else yel[2])
                        elif dx < 0.3:
                            col = yel[2] if twist == 0 else (stw[2] if twist == 1 else yel[1])
                        else:
                            col = stw[2] if twist == 0 else (yel[1] if twist == 1 else stw[1])
                        pset(img, x, y, col)

    # 4. Top elliptical braided surface with spiral plait texture
    turns = 2.75
    r_start = 0.14
    dr_per_turn = (1.0 - r_start) / turns

    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.0:
                continue

            # Outer border outline of the top reed plane
            if r >= 0.915:
                if dy <= 0.1:
                    pset(img, x, y, yel[1] if dx < -0.1 else stw[0])
                else:
                    pset(img, x, y, yel[1] if dx < 0.0 else yel[0])
                continue

            theta = math.atan2(dy, dx)  # [-pi, pi]
            ang01 = (theta + math.pi) / (2.0 * math.pi)  # [0, 1)

            # Determine local position across the spiral braided rope coil
            u = (r - r_start) / dr_per_turn - ang01
            coil_idx = int(math.floor(u))
            coil_frac = u - coil_idx  # 0..1 across width of a single braided coil

            # Directional top-left light + local rounded cross-section of each reed braid
            dir_light = -0.62 * dx - 0.72 * dy
            ridge = math.sin(math.pi * min(1.0, max(0.0, coil_frac)))
            num_segs = max(8, int(round(r * 26.0)))
            seg = int(math.floor(ang01 * num_segs + coil_idx * 0.5))
            alt_strand = (seg + ((x ^ y) & 1)) % 2

            val = dir_light * 0.65 + ridge * 0.45
            if val > 0.68:
                col = yel[5] if (alt_strand == 0 and ridge > 0.75) else (yel[4] if alt_strand == 0 else stw[5])
            elif val > 0.36:
                col = yel[4] if alt_strand == 0 else stw[4]
            elif val > 0.06:
                col = yel[3] if alt_strand == 0 else stw[3]
            elif val > -0.24:
                col = yel[2] if alt_strand == 0 else stw[2]
            else:
                col = yel[1] if alt_strand == 0 else stw[1]

            pset(img, x, y, col)

    # 5. Crisp 1px continuous thinned Archimedean spiral groove separating the braided coils
    raw_pts: list[tuple[int, int]] = []
    t = 0.0
    t_max = turns * 2.0 * math.pi
    while t <= t_max:
        rr = r_start + dr_per_turn * (t / (2.0 * math.pi))
        if 0.16 <= rr <= 0.87:
            gx = int(round(cx + rx * rr * math.cos(t)))
            gy = int(round(cy + ry * rr * math.sin(t)))
            if not raw_pts or raw_pts[-1] != (gx, gy):
                raw_pts.append((gx, gy))
        t += 0.015

    # Thin L-corners so the spiral groove is strictly 1px clean 8-connected pixel art
    groove_pts: list[tuple[int, int]] = []
    i = 0
    while i < len(raw_pts):
        if 0 < i < len(raw_pts) - 1:
            p_prev = groove_pts[-1]
            p_curr = raw_pts[i]
            p_next = raw_pts[i + 1]
            if (
                abs(p_prev[0] - p_next[0]) == 1
                and abs(p_prev[1] - p_next[1]) == 1
                and abs(p_curr[0] - p_prev[0]) + abs(p_curr[1] - p_prev[1]) == 1
                and abs(p_curr[0] - p_next[0]) + abs(p_curr[1] - p_next[1]) == 1
            ):
                i += 1
                continue
        groove_pts.append(raw_pts[i])
        i += 1

    for gx, gy in groove_pts:
        gdx = (gx - cx) / rx
        gdy = (gy - cy) / ry
        glit = -0.62 * gdx - 0.72 * gdy
        if glit > 0.32:
            gcol = yel[1]
        elif glit > -0.12:
            gcol = stw[1]
        else:
            gcol = yel[0] if ((gx + gy) & 1) == 0 else stw[0]
        pset(img, gx, gy, gcol)

    # 6. Subtle bound green cord stitches neatly wrapping the outer rim braid (flush inside contour)
    bind_angles = [0.35, 0.95, 1.57, 2.19, 2.79]
    for bang in bind_angles:
        bx = int(round(cx + (rx - 1.2) * math.cos(bang)))
        by = int(round(cy + (ry - 0.8) * math.sin(bang)))
        lit_b = -0.6 * math.cos(bang) - 0.7 * math.sin(bang)
        pset(img, bx, by, fol[3] if lit_b > -0.2 else fol[2])
        pset(img, bx, by + 1, fol[2] if lit_b > -0.2 else fol[1])

    # 7. Tiny 3px triangular center eye where the 3-strand golden braid begins
    pset(img, 15, 14, stw[0])
    pset(img, 16, 14, yel[0])
    pset(img, 15, 15, stw[0])
    pset(img, 14, 14, yel[4])
    pset(img, 15, 13, yel[5])
    pset(img, 16, 13, yel[4])
    pset(img, 17, 14, yel[2])
    pset(img, 16, 15, stw[2])

    return img


def draw_purification_ewer() -> Image.Image:
    """Draw fa-twin-spout-purification-ewer (32x32): 3/4 white porcelain water jug with 2 opposite curved spouts, round body, lid+knob, handle, blue lotus."""
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    whi = PAL["white"]
    cwh = PAL["coolwhite"]
    til = PAL["tile"]
    blu = PAL["blue"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under the porcelain foot
    hspan(img, 11, 21, 28, asp[1])
    hspan(img, 9, 23, 29, asp[1])
    hspan(img, 11, 21, 29, asp[0])
    hspan(img, 11, 21, 30, asp[1])
    hspan(img, 13, 19, 30, asp[0])

    # 2. Arched cobalt-blue glazed porcelain handle spanning behind/above the lid (with open air loop)
    hspan(img, 12, 19, 1, blu[0])
    pset(img, 10, 2, blu[0])
    pset(img, 11, 2, blu[0])
    pset(img, 20, 2, blu[0])
    pset(img, 21, 2, blu[0])

    # Shaded top band of handle arch (y=2)
    pset(img, 12, 2, blu[5])
    pset(img, 13, 2, blu[5])
    pset(img, 14, 2, blu[4])
    pset(img, 15, 2, blu[4])
    pset(img, 16, 2, blu[3])
    pset(img, 17, 2, blu[3])
    pset(img, 18, 2, blu[2])
    pset(img, 19, 2, blu[2])

    # Inner bottom outline of top arch (y=3)
    hspan(img, 12, 16, 3, blu[1])
    hspan(img, 17, 19, 3, blu[0])

    # Left and right curved arms of the handle descending to the rear collar shoulders
    for hy in range(3, 10):
        # Left arm (lit from top-left)
        pset(img, 9, hy, blu[0])
        pset(img, 10, hy, blu[4] if hy < 7 else blu[3])
        pset(img, 11, hy, blu[5] if hy == 3 else (blu[1] if hy < 7 else blu[0]))
        # Right arm (shaded on right)
        pset(img, 20, hy, blu[3] if hy == 3 else blu[0])
        pset(img, 21, hy, blu[2] if hy < 6 else blu[1])
        pset(img, 22, hy, blu[0])

    # 3. Flared white porcelain pedestal foot with cobalt trim band (y=26..29)
    # Waist (y=26)
    pset(img, 11, 26, cwh[0])
    hspan(img, 12, 14, 26, cwh[4])
    hspan(img, 15, 17, 26, cwh[3])
    hspan(img, 18, 19, 26, cwh[1])
    pset(img, 20, 26, til[1])

    # Blue foot ring (y=27)
    pset(img, 10, 27, cwh[0])
    pset(img, 11, 27, blu[4])
    hspan(img, 12, 14, 27, blu[3])
    hspan(img, 15, 17, 27, blu[2])
    hspan(img, 18, 20, 27, blu[1])
    pset(img, 21, 27, til[1])

    # Porcelain foot rim (y=28..29)
    pset(img, 10, 28, cwh[0])
    hspan(img, 11, 13, 28, whi[5])
    hspan(img, 14, 16, 28, whi[4])
    hspan(img, 17, 19, 28, cwh[2])
    pset(img, 20, 28, cwh[1])
    pset(img, 21, 28, til[1])
    hspan(img, 11, 14, 29, cwh[0])
    hspan(img, 15, 20, 29, til[1])

    # 4. Round bulbous white porcelain body (globe belly, x=7..24, y=12..25)
    bcx, bcy = 15.5, 19.0
    brx, bry = 8.6, 7.6
    row_spans = {
        12: (10, 21),
        13: (9, 22),
        14: (8, 23),
        15: (8, 23),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (8, 23),
        24: (9, 22),
        25: (10, 21),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                pset(img, x, y, cwh[0])
                continue
            if x == x1:
                pset(img, x, y, til[1])
                continue
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            nz2 = max(0.0, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz2)
            # Top-left directional light + glossy porcelain specular highlight
            ndotl = -0.52 * nx - 0.52 * ny + 0.68 * nz
            if ndotl > 0.87:
                col = whi[6]
            elif ndotl > 0.70:
                col = whi[5]
            elif ndotl > 0.52:
                col = cwh[5]
            elif ndotl > 0.34:
                col = cwh[4]
            elif ndotl > 0.16:
                col = cwh[3]
            elif ndotl > -0.04:
                col = cwh[2]
            else:
                # Subtle porcelain rim bounce light 1px inside right outline
                col = cwh[2] if x == x1 - 1 and y < 23 else cwh[1]
            pset(img, x, y, col)

    # Upper shoulder cobalt-blue porcelain collar garland (following 3/4 elliptical curvature)
    shoulder_blue = [
        (10, 13, blu[3]), (11, 13, blu[4]), (12, 14, blu[3]), (13, 14, blu[4]),
        (14, 14, blu[3]), (15, 14, blu[3]), (16, 14, blu[2]), (17, 14, blu[2]),
        (18, 14, blu[2]), (19, 14, blu[1]), (20, 13, blu[2]), (21, 13, blu[1]),
    ]
    for sx, sy, scol in shoulder_blue:
        pset(img, sx, sy, scol)

    # 5. Blue painted lotus blossom pattern on the round white porcelain belly
    lotus_pixels = [
        # Center upright lotus petal (with pale blue-white glazed inner sheen)
        (15, 16, blu[3]), (16, 16, blu[2]),
        (15, 17, blu[4]), (16, 17, blu[3]),
        (14, 18, blu[3]), (15, 18, blu[5]), (16, 18, blu[4]), (17, 18, blu[2]),
        (14, 19, blu[3]), (15, 19, blu[5]), (16, 19, blu[3]), (17, 19, blu[2]),
        (15, 20, blu[3]), (16, 20, blu[2]),
        (15, 21, blu[2]), (16, 21, blu[1]),
        # Left upper angled lotus petal (1px white gap at x=13, y=18..19)
        (11, 17, blu[4]),
        (11, 18, blu[3]), (12, 18, blu[4]),
        (11, 19, blu[3]), (12, 19, blu[5]),
        (12, 20, blu[3]), (13, 20, blu[3]),
        (13, 21, blu[3]), (14, 21, blu[2]),
        # Right upper angled lotus petal (1px white gap at x=18, y=18..19)
        (20, 17, blu[2]),
        (19, 18, blu[3]), (20, 18, blu[2]),
        (19, 19, blu[4]), (20, 19, blu[1]),
        (18, 20, blu[2]), (19, 20, blu[2]),
        (17, 21, blu[2]), (18, 21, blu[1]),
        # Left lower open lotus petal
        (9, 20, blu[4]),
        (9, 21, blu[3]), (10, 21, blu[4]), (11, 21, blu[3]),
        (10, 22, blu[3]), (11, 22, blu[3]), (12, 22, blu[2]),
        # Right lower open lotus petal
        (22, 20, blu[2]),
        (20, 21, blu[2]), (21, 21, blu[3]), (22, 21, blu[1]),
        (19, 22, blu[2]), (20, 22, blu[2]), (21, 22, blu[1]),
        # Lotus base calyx & delicate porcelain scroll tendrils
        (13, 22, blu[3]), (14, 22, blu[4]), (15, 22, blu[3]), (16, 22, blu[2]), (17, 22, blu[2]), (18, 22, blu[1]),
        (14, 23, blu[3]), (15, 23, blu[2]), (16, 23, blu[2]), (17, 23, blu[1]),
        (15, 24, blu[2]), (16, 24, blu[1]),
        (9, 17, blu[4]), (22, 17, blu[2]),
        (12, 24, blu[4]), (19, 24, blu[2]),
    ]
    for lx, ly, lcol in lotus_pixels:
        pset(img, lx, ly, lcol)

    # 6. Two S-curved pouring spouts on opposite sides (left x=1..7 and right x=24..30)
    left_spout = [
        # Elliptical 3/4 spout mouth opening at top tip (y=9..11)
        (2, 9, cwh[0]), (3, 9, cwh[0]),
        (1, 10, cwh[0]), (2, 10, til[0]), (3, 10, cwh[0]), (4, 10, cwh[0]),
        (1, 11, cwh[0]), (2, 11, whi[6]), (3, 11, whi[5]), (4, 11, til[1]),
        # Cobalt trim ring around spout neck (y=12)
        (1, 12, cwh[0]), (2, 12, blu[4]), (3, 12, blu[2]), (4, 12, til[1]),
        # Graceful upward curve separated from upper shoulder by transparent air
        (2, 13, cwh[0]), (3, 13, whi[6]), (4, 13, cwh[3]), (5, 13, til[1]),
        (2, 14, cwh[0]), (3, 14, whi[6]), (4, 14, whi[4]), (5, 14, til[1]),
        (2, 15, cwh[0]), (3, 15, whi[5]), (4, 15, cwh[3]), (5, 15, til[1]),
        (3, 16, cwh[0]), (4, 16, whi[5]), (5, 16, cwh[3]), (6, 16, cwh[0]),
        # Smooth flared joint into left mid-belly (y=17..21)
        (3, 17, cwh[0]), (4, 17, whi[5]), (5, 17, whi[4]), (6, 17, cwh[3]), (7, 17, blu[3]),
        (4, 18, cwh[0]), (5, 18, whi[5]), (6, 18, whi[4]), (7, 18, blu[4]),
        (4, 19, til[1]), (5, 19, whi[4]), (6, 19, cwh[3]), (7, 19, blu[3]),
        (5, 20, til[1]), (6, 20, cwh[2]), (7, 20, cwh[3]),
        (6, 21, til[1]), (7, 21, til[1]),
    ]
    for sx, sy, scol in left_spout:
        pset(img, sx, sy, scol)

    right_spout = [
        # Elliptical 3/4 spout mouth opening at right tip (y=9..11)
        (28, 9, cwh[0]), (29, 9, cwh[0]),
        (27, 10, cwh[0]), (28, 10, cwh[0]), (29, 10, til[0]), (30, 10, til[1]),
        (27, 11, cwh[0]), (28, 11, whi[5]), (29, 11, cwh[4]), (30, 11, til[1]),
        # Cobalt trim ring (y=12)
        (27, 12, cwh[0]), (28, 12, blu[3]), (29, 12, blu[1]), (30, 12, til[1]),
        # Graceful upward curve separated from right shoulder by transparent air
        (26, 13, cwh[0]), (27, 13, whi[5]), (28, 13, cwh[3]), (29, 13, til[1]),
        (26, 14, cwh[0]), (27, 14, cwh[5]), (28, 14, cwh[2]), (29, 14, til[1]),
        (26, 15, cwh[0]), (27, 15, cwh[4]), (28, 15, cwh[2]), (29, 15, til[1]),
        (25, 16, cwh[0]), (26, 16, cwh[4]), (27, 16, cwh[2]), (28, 16, til[1]),
        # Smooth flared joint into right mid-belly (y=17..21)
        (24, 17, blu[2]), (25, 17, cwh[4]), (26, 17, cwh[3]), (27, 17, cwh[2]), (28, 17, til[1]),
        (24, 18, blu[2]), (25, 18, cwh[3]), (26, 18, cwh[2]), (27, 18, til[1]),
        (24, 19, blu[1]), (25, 19, cwh[2]), (26, 19, cwh[1]), (27, 19, til[1]),
        (24, 20, cwh[1]), (25, 20, cwh[1]), (26, 20, til[1]),
        (24, 21, til[1]), (25, 21, til[1]),
    ]
    for sx, sy, scol in right_spout:
        pset(img, sx, sy, scol)

    # 7. 3/4 Elliptical domed porcelain lid (y=8..12) and central cobalt finial knob (y=6..8)
    # Lid top dome (y=8..10)
    pset(img, 12, 8, cwh[0])
    hspan(img, 13, 15, 8, whi[5])
    hspan(img, 16, 18, 8, cwh[4])
    pset(img, 19, 8, cwh[0])

    pset(img, 10, 9, cwh[0])
    pset(img, 11, 9, whi[5])
    hspan(img, 12, 14, 9, whi[6])
    hspan(img, 15, 16, 9, whi[5])
    hspan(img, 17, 18, 9, cwh[2])  # includes knob cast shadow at (17..18, 9)
    pset(img, 19, 9, cwh[3])
    pset(img, 20, 9, cwh[2])
    pset(img, 21, 9, til[1])

    pset(img, 10, 10, cwh[0])
    hspan(img, 11, 13, 10, whi[5])
    hspan(img, 14, 16, 10, whi[4])
    hspan(img, 17, 19, 10, cwh[3])
    pset(img, 20, 10, cwh[1])
    pset(img, 21, 10, til[1])

    # Cobalt-trimmed lid lip (y=11) & collar seam (y=12)
    pset(img, 10, 11, cwh[0])
    pset(img, 11, 11, blu[4])
    hspan(img, 12, 14, 11, blu[3])
    hspan(img, 15, 17, 11, blu[2])
    hspan(img, 18, 20, 11, blu[1])
    pset(img, 21, 11, til[1])

    pset(img, 11, 12, cwh[0])
    hspan(img, 12, 14, 12, cwh[2])
    hspan(img, 15, 17, 12, cwh[0])
    hspan(img, 18, 20, 12, til[1])

    # Central round finial knob on top of the lid (y=6..8, with transparent air above at y=4..5)
    pset(img, 15, 6, blu[0])
    pset(img, 16, 6, blu[0])
    pset(img, 14, 7, blu[0])
    pset(img, 15, 7, blu[5])
    pset(img, 16, 7, blu[3])
    pset(img, 17, 7, blu[0])
    pset(img, 14, 8, blu[1])
    pset(img, 15, 8, blu[3])
    pset(img, 16, 8, blu[2])
    pset(img, 17, 8, blu[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-braided-reed-prayer-mat": draw_prayer_mat(),
        "fa-twin-spout-purification-ewer": draw_purification_ewer(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()