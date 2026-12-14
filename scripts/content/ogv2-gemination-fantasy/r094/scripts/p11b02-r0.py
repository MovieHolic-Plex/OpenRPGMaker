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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def pset(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def render_gold_tube(
    img: Image.Image,
    samples: list[tuple[float, float, float]],
    brightness_bias: float = 0.0,
) -> None:
    """Render a metallic gold/brass tube with 3/4 top-left shading and orange[0] outline."""
    w, h = img.size
    inside = [[False] * w for _ in range(h)]
    lit_map = [[0.0] * w for _ in range(h)]
    y_norm_map = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            best_score = 999.0
            best_vx = 0.0
            best_vy = 0.0
            best_r = 1.0
            for sx, sy, sr in samples:
                dx = x - sx
                dy = y - sy
                dist = math.hypot(dx, dy)
                score = dist / sr
                if score < best_score:
                    best_score = score
                    best_vx = dx
                    best_vy = dy
                    best_r = sr
            if best_score <= 1.0:
                inside[y][x] = True
                nx = best_vx / max(best_r, 0.001)
                ny = best_vy / max(best_r, 0.001)
                # Top-left light vector (-0.65, -0.76)
                lit = nx * (-0.65) + ny * (-0.76) + brightness_bias
                lit_map[y][x] = lit
                y_norm_map[y][x] = y

    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]

    for y in range(h):
        for x in range(w):
            if not inside[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not inside[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                pset(img, x, y, orange[0])
            else:
                lit = lit_map[y][x]
                if lit > 0.56 and y < 17:
                    pset(img, x, y, cream[6])
                elif lit > 0.42:
                    pset(img, x, y, yellow[5])
                elif lit > 0.22:
                    pset(img, x, y, orange[5])
                elif lit > -0.08:
                    pset(img, x, y, orange[4])
                elif lit > -0.40:
                    pset(img, x, y, orange[3])
                elif lit > -0.68:
                    pset(img, x, y, orange[2])
                else:
                    pset(img, x, y, orange[1])


def sample_polyline(
    pts: list[tuple[float, float, float]], steps_per_seg: int = 24
) -> list[tuple[float, float, float]]:
    out: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        for s in range(steps_per_seg + 1):
            t = s / steps_per_seg
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    return out


def draw_buttercup_french_horn() -> Image.Image:
    """
    32x32 3/4 top-down brass French horn standing on its bell:
    - Coiled double-loop tubing in shiny metallic gold/brass with 3 silver rotary valves & mouthpiece.
    - Flared brass bell cone opening forward-right into a 5-petaled bright yellow buttercup flower bell.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # 1. Ground contact shadow under resting bottom coil bow and resting bottom buttercup petals
    draw.rectangle([7, 27, 15, 28], fill=(*pavement[1], 255))
    draw.rectangle([8, 27, 14, 28], fill=(*asphalt[0], 255))
    for x in range(9, 14):
        pset(img, x, 29, pavement[1])

    draw.rectangle([14, 28, 27, 29], fill=(*pavement[0], 255))
    draw.rectangle([15, 28, 26, 29], fill=(*asphalt[0], 255))
    pset(img, 13, 28, pavement[1])
    pset(img, 28, 28, pavement[1])
    pset(img, 14, 29, pavement[1])
    pset(img, 27, 29, pavement[1])
    for x in range(15, 19):
        pset(img, x, 30, pavement[1])
    for x in range(22, 26):
        pset(img, x, 30, pavement[1])
    pset(img, 19, 30, pavement[0])
    pset(img, 21, 30, pavement[0])

    # 2. Back/upper 3/4 shifted gold coil & central valve slides (top-plane depth of coiled bundle)
    back_coil_samples: list[tuple[float, float, float]] = []
    for i in range(160):
        ang = (2.0 * math.pi * i) / 160.0
        sx = 13.3 + 6.7 * math.cos(ang)
        sy = 13.6 + 6.6 * math.sin(ang)
        back_coil_samples.append((sx, sy, 1.50))

    slide_samples = sample_polyline(
        [(8.2, 16.0, 1.25), (12.5, 13.8, 1.25), (16.8, 11.4, 1.25)], 20
    ) + sample_polyline(
        [(11.2, 14.5, 1.15), (13.2, 17.6, 1.15), (15.2, 16.5, 1.15), (14.0, 13.2, 1.15)], 16
    ) + sample_polyline(
        [(12.2, 12.0, 1.10), (13.6, 9.8, 1.10), (15.5, 10.6, 1.10)], 14
    )
    render_gold_tube(img, back_coil_samples + slide_samples, brightness_bias=-0.06)

    # 3. Three rotary valve rotors & shiny silver finger keys inside the central coil window
    valve_positions = [(10, 14), (12, 13), (14, 12)]
    for vx, vy in valve_positions:
        pset(img, vx - 1, vy, steel[0])
        pset(img, vx, vy - 1, steel[0])
        pset(img, vx + 1, vy, steel[0])
        pset(img, vx, vy + 2, orange[0])
        pset(img, vx, vy, steel[6])
        pset(img, vx, vy + 1, steel[4])
        pset(img, vx + 1, vy + 1, steel[2])

    # 4. Main front shiny gold coil + tapered leadpipe + wide flaring 3D brass bell throat cone
    front_samples: list[tuple[float, float, float]] = []
    # Tapered leadpipe from mouthpiece shank into upper-left coil
    front_samples.extend(
        sample_polyline(
            [(4.0, 7.0, 1.12), (5.4, 8.6, 1.32), (6.0, 11.2, 1.55)], 20
        )
    )
    # Main front circular loop: sweeps down left, across bottom bow (y=26), up back-right, over top
    for i in range(150):
        # From angle 195 deg counter-clockwise (increasing angle in screen coords goes clockwise;
        # we trace left -> bottom -> right -> top -> top-right bell cone)
        t = i / 149.0
        ang = math.radians(195.0 - t * 315.0)
        sx = 12.5 + 7.5 * math.cos(ang)
        sy = 16.0 + 8.0 * math.sin(ang)
        front_samples.append((sx, sy, 1.68))

    # Flaring 3D upper-right gold brass bell branch curving down into the buttercup bell opening
    bell_neck_pts = [
        (14.0, 8.0, 1.78),
        (18.0, 7.8, 2.05),
        (21.4, 9.0, 2.65),
        (23.6, 11.6, 3.60),
        (23.0, 14.8, 4.50),
        (21.2, 17.5, 4.90),
    ]
    front_samples.extend(sample_polyline(bell_neck_pts, 28))
    render_gold_tube(img, front_samples, brightness_bias=0.06)

    # Extra crisp metallic gold specular highlights on top-plane of double coils & bell cone
    for hx, hy in [(11, 5), (12, 5), (13, 5), (12, 7), (13, 7), (14, 7), (19, 8), (20, 8), (21, 9)]:
        pset(img, hx, hy, cream[6])
    for hx, hy in [(5, 13), (5, 14), (5, 15), (22, 10), (22, 11)]:
        pset(img, hx, hy, yellow[5])

    # 5. Crisp silver-nickel French horn mouthpiece at top-left tip of leadpipe (x=1..4, y=4..7)
    mouthpiece_pixels = {
        (2, 4): steel[0],
        (3, 4): steel[0],
        (1, 5): steel[0],
        (2, 5): cream[6],
        (3, 5): steel[5],
        (4, 5): steel[0],
        (1, 6): steel[0],
        (2, 6): steel[6],
        (3, 6): steel[4],
        (4, 6): steel[2],
        (5, 6): steel[0],
        (2, 7): steel[0],
        (3, 7): steel[0],
        (4, 7): steel[4],
    }
    for (mx, my), col in mouthpiece_pixels.items():
        pset(img, mx, my, col)

    # 6. Five-petaled yellow buttercup flower bell opening (centered at (20.5, 20.5), resting at y=27..28)
    cx, cy = 20.5, 20.5
    y_scale = 1.05
    # 5 petals: top (-90), upper-right (-18), lower-right (+54), lower-left (+126), mid-left (+198)
    petal_angles = [math.radians(-90.0 + k * 72.0) for k in range(5)]
    notch_angles = [math.radians(-54.0 + k * 72.0) for k in range(5)]

    flower_mask = [[False] * 32 for _ in range(32)]
    best_petal_idx = [[-1] * 32 for _ in range(32)]
    local_uv = [[(0.0, 0.0)] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            dx = x - cx
            dy = (y - cy) * y_scale
            r_center = math.hypot(dx, dy)

            best_val = 999.0
            b_idx = 0
            b_u, b_v = 0.0, 0.0
            for k, ang in enumerate(petal_angles):
                ca, sa = math.cos(ang), math.sin(ang)
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if u > 0.5:
                    val = ((u - 4.55) / 3.95) ** 2 + (v / 3.08) ** 2
                    if val < best_val:
                        best_val = val
                        b_idx = k
                        b_u, b_v = u, v

            if best_val <= 1.0 or r_center <= 3.6:
                flower_mask[y][x] = True
                best_petal_idx[y][x] = b_idx
                local_uv[y][x] = (b_u, b_v)

    for y in range(32):
        for x in range(32):
            if not flower_mask[y][x]:
                continue

            # Outer flower outline uses darkest yellow ramp shade yellow[0]
            is_outline = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < 32 and 0 <= ny < 32) or not flower_mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                pset(img, x, y, yellow[0])
                continue

            dx = x - cx
            dy = (y - cy) * y_scale
            r_center = math.hypot(dx, dy)

            # Deep golden-brass horn throat inside the center of the buttercup cup
            tdx = x - (cx - 0.3)
            tdy = (y - (cy - 0.3)) * y_scale
            r_throat = math.hypot(tdx, tdy)
            if r_throat < 1.25:
                pset(img, x, y, orange[0])
                continue
            elif r_throat < 2.15:
                pset(img, x, y, orange[1] if (tdx + tdy > 0.2) else orange[2])
                continue
            elif r_throat < 3.15:
                pset(img, x, y, orange[3] if (tdx + tdy < 0.5) else yellow[2])
                continue

            # Check radial petal-division creases between the 5 buttercup petals
            is_crease = False
            if 3.0 <= r_center <= 5.9:
                for nang in notch_angles:
                    nca, nsa = math.cos(nang), math.sin(nang)
                    along = dx * nca + dy * nsa
                    perp = abs(-dx * nsa + dy * nca)
                    if along > 2.6 and perp < 0.52:
                        is_crease = True
                        break
            if is_crease:
                pset(img, x, y, yellow[1] if r_center > 4.3 else yellow[2])
                continue

            # Directional top-left light + cupped glossy buttercup petal volume
            k = best_petal_idx[y][x]
            u, v = local_uv[y][x]
            global_lit = (-dx * 0.62 - dy * 0.78) / 8.0
            cup_dome = 0.25 - abs(u - 5.4) * 0.08 - abs(v) * 0.05
            shade_val = global_lit + cup_dome

            if shade_val > 0.44 and k in (0, 4):
                pset(img, x, y, yellow[5])
            elif shade_val > 0.26:
                pset(img, x, y, yellow[5] if (u > 5.0 and k in (0, 1, 4)) else yellow[4])
            elif shade_val > -0.06:
                pset(img, x, y, yellow[4])
            elif shade_val > -0.32:
                pset(img, x, y, yellow[3])
            else:
                pset(img, x, y, yellow[2])

    # Glossy buttercup petal sheen & 5 bright inner stamen/throat glints
    pset(img, 19, 14, cream[6])
    pset(img, 20, 14, cream[6])
    pset(img, 14, 18, cream[6])
    for ang in petal_angles:
        sx = int(round(cx + 2.8 * math.cos(ang)))
        sy = int(round(cy + (2.8 * math.sin(ang)) / y_scale))
        pset(img, sx, sy, yellow[5])

    return img


def draw_tulip_pedal_bin() -> Image.Image:
    """
    32x32 3/4 top-down pedal bin shaped like a closed pink tulip bud:
    - Plump closed pink tulip bud with overlapping petals wrapped tightly shut over a 3/4 top dome;
      zero dark opening so it never reads as a mouth.
    - Short sturdy cylindrical green stem pedestal base with green calyx sepals cupping the bud.
    - Small brushed-steel step-on foot pedal jutting out toward 3/4 front-left over its floor shadow.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    kinari = PAL["kinari"]
    steel = PAL["steel"]

    cx = 17.5

    # 1. Soft floor contact shadow under stem pedestal base and hovering foot pedal
    for y in range(27, 31):
        for x in range(5, 27):
            nd = math.hypot((x - 17.5) / 7.3, (y - 28.1) / 1.85)
            if nd <= 0.72:
                pset(img, x, y, asphalt[0])
            elif nd <= 0.88:
                pset(img, x, y, pavement[0])
            elif nd <= 1.0:
                pset(img, x, y, pavement[1])

    # Contact shadow specifically beneath the protruding front-left foot pedal (x=6..12, y=29..30)
    for x in range(7, 12):
        pset(img, x, 29, asphalt[0])
    pset(img, 6, 29, pavement[1])
    pset(img, 12, 29, pavement[0])
    for x in range(7, 11):
        pset(img, x, 30, pavement[1])

    # 2. Short cylindrical green stem pedestal base (y=21..27)
    stem_bounds = {
        21: (13, 22),
        22: (12, 23),
        23: (12, 23),
        24: (12, 23),
        25: (11, 24),
        26: (11, 24),
        27: (13, 22),
    }
    stem_mask = [[False] * 32 for _ in range(32)]
    for y, (x0, x1) in stem_bounds.items():
        for x in range(x0, x1 + 1):
            stem_mask[y][x] = True

    for y in range(21, 28):
        for x in range(32):
            if not stem_mask[y][x]:
                continue
            is_edge = (
                not stem_mask[y][x - 1]
                or not stem_mask[y][x + 1]
                or (y == 27 or not stem_mask[y + 1][x])
            )
            if is_edge:
                pset(img, x, y, foliage[0])
            else:
                dx = x - cx
                if dx <= -3.5:
                    pset(img, x, y, foliage[4])
                elif dx <= -1.5:
                    pset(img, x, y, foliage[6] if (y in (23, 24) and x == 14) else foliage[5])
                elif dx <= 1.0:
                    pset(img, x, y, foliage[3])
                elif dx <= 3.5:
                    pset(img, x, y, foliage[2])
                else:
                    pset(img, x, y, foliage[1])

    # 3. Closed pink tulip bud body & 3/4 top-down folded petal dome (y=2..21, no dark opening)
    bud_bounds = {
        2: (15, 19),
        3: (12, 22),
        4: (11, 24),
        5: (10, 25),
        6: (9, 25),
        7: (9, 26),
        8: (8, 26),
        9: (8, 26),
        10: (8, 26),
        11: (8, 26),
        12: (8, 26),
        13: (8, 26),
        14: (8, 26),
        15: (8, 26),
        16: (9, 26),
        17: (9, 25),
        18: (10, 25),
        19: (11, 24),
        20: (12, 23),
        21: (14, 21),
    }
    bud_mask = [[False] * 32 for _ in range(32)]
    for y, (x0, x1) in bud_bounds.items():
        for x in range(x0, x1 + 1):
            bud_mask[y][x] = True

    # Graceful S-curved vertical overlap seam where front-left petal wraps shut over front-right petal
    x_seam = {
        7: 17,
        8: 17,
        9: 18,
        10: 18,
        11: 19,
        12: 19,
        13: 19,
        14: 19,
        15: 18,
        16: 18,
        17: 17,
        18: 17,
        19: 16,
    }

    for y in range(2, 22):
        for x in range(32):
            if not bud_mask[y][x]:
                continue

            is_outer = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not bud_mask[ny][nx]:
                    is_outer = True
                    break

            # pink[0] is strictly restricted to the outer silhouette outline (never inside the bud)
            if is_outer:
                pset(img, x, y, pink[0])
                continue

            # Top plane (y=3..9: ~32% of sprite height) + plump wrapped front face (y=10..20)
            in_top_dome = (((x - 17.3) / 7.8) ** 2 + ((y - 6.6) / 3.7) ** 2) <= 1.0
            if in_top_dome:
                if x <= 16 and y <= 8:
                    pset(img, x, y, pink[5])
                elif x <= 20:
                    pset(img, x, y, pink[4])
                else:
                    pset(img, x, y, pink[3])
            else:
                sx = x_seam.get(y, 17)
                if x == 9:
                    pset(img, x, y, pink[3])
                elif x in (10, 11) and 7 <= y <= 14:
                    pset(img, x, y, pink[5])
                elif x < sx:
                    if x <= 14 and y <= 16:
                        pset(img, x, y, pink[4])
                    elif x == sx - 1 and y <= 16:
                        pset(img, x, y, pink[4])
                    else:
                        pset(img, x, y, pink[3])
                else:
                    if x <= 21 and y <= 14:
                        pset(img, x, y, pink[3])
                    elif x <= 23:
                        pset(img, x, y, pink[2])
                    else:
                        pset(img, x, y, pink[1])

    # Specular top-left highlight crescent on the closed upper-left petal dome
    for hx, hy in [(12, 4), (13, 4), (14, 4), (11, 5), (12, 5), (10, 8), (10, 9)]:
        pset(img, hx, hy, kinari[5])

    # Soft closed Y-tuck petal-overlap seams on the 3/4 top crown (using mid-rose pink[2]/pink[3] only)
    for px, py in [(11, 5), (12, 6), (13, 6)]:
        pset(img, px, py, pink[3])
    for px, py in [(14, 6), (15, 7), (16, 7), (17, 7)]:
        pset(img, px, py, pink[2])
    for px, py in [(12, 7), (13, 7), (14, 7), (15, 8), (16, 8)]:
        pset(img, px, py, pink[5])

    for px, py in [(23, 5), (22, 6), (21, 6), (20, 7), (19, 7), (18, 7)]:
        pset(img, px, py, pink[2])
    for px, py in [(18, 6), (19, 6), (20, 5), (21, 5)]:
        pset(img, px, py, pink[4])

    # Main vertical-S wrapped petal seam down the front belly + raised bright left-petal lip
    for y, sx in x_seam.items():
        if 8 <= y <= 18:
            pset(img, sx, y, pink[2] if y <= 13 else pink[1])
            pset(img, sx - 1, y, pink[5] if y <= 12 else pink[4])

    # Subtle secondary outer-left petal wrap ridge for multi-petal lushness
    for px, py in [(11, 9), (11, 10), (12, 11), (12, 12), (12, 13), (12, 14), (12, 15), (13, 16)]:
        pset(img, px, py, pink[3])
        pset(img, px - 1, py, pink[5] if py <= 13 else pink[4])

    # 4. Three pointed green calyx sepals cupping the base of the closed pink tulip bud (y=18..22)
    sepal_cols = {
        # Left sepal peak
        (11, 18): foliage[2],
        (11, 19): foliage[5],
        (12, 19): foliage[2],
        (11, 20): foliage[0],
        (12, 20): foliage[5],
        (13, 20): foliage[4],
        # Center sepal peak
        (17, 18): foliage[2],
        (16, 19): foliage[4],
        (17, 19): foliage[5],
        (18, 19): foliage[1],
        (15, 20): foliage[4],
        (16, 20): foliage[5],
        (17, 20): foliage[4],
        (18, 20): foliage[3],
        (19, 20): foliage[2],
        # Right sepal peak
        (23, 19): foliage[0],
        (22, 20): foliage[2],
        (23, 20): foliage[1],
        (24, 20): foliage[0],
        # Collar band y=21 uniting sepals into stem pedestal
        (12, 21): foliage[0],
        (13, 21): foliage[4],
        (14, 21): foliage[5],
        (15, 21): foliage[4],
        (16, 21): foliage[4],
        (17, 21): foliage[3],
        (18, 21): foliage[3],
        (19, 21): foliage[2],
        (20, 21): foliage[2],
        (21, 21): foliage[1],
        (22, 21): foliage[1],
        (23, 21): foliage[0],
    }
    for (sx, sy), col in sepal_cols.items():
        pset(img, sx, sy, col)

    # 5. Small brushed-steel step-on foot pedal jutting out at 3/4 front-left (x=6..13, y=25..28)
    pedal_pixels = {
        # Recessed pedal slot on front-left of green stem base
        (12, 25): steel[0],
        (13, 25): steel[0],
        (13, 26): steel[0],
        (13, 27): steel[0],
        # Steel lever bar emerging from slot
        (11, 25): steel[0],
        (11, 26): steel[5],
        (12, 26): steel[4],
        (12, 27): steel[0],
        # 3/4 top-down foot pedal step-pad with dark steel[0] outline & grip tread accent
        (7, 25): steel[0],
        (8, 25): steel[0],
        (9, 25): steel[0],
        (10, 25): steel[0],
        (6, 26): steel[0],
        (7, 26): steel[6],
        (8, 26): steel[6],
        (9, 26): steel[3],
        (10, 26): steel[5],
        (6, 27): steel[0],
        (7, 27): steel[4],
        (8, 27): steel[5],
        (9, 27): steel[5],
        (10, 27): steel[2],
        (11, 27): steel[0],
        (7, 28): steel[0],
        (8, 28): steel[0],
        (9, 28): steel[0],
        (10, 28): steel[0],
    }
    for (px, py), col in pedal_pixels.items():
        pset(img, px, py, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-buttercup-french-horn": (draw_buttercup_french_horn(), (32, 32)),
        "fa-tulip-pedal-bin": (draw_tulip_pedal_bin(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()