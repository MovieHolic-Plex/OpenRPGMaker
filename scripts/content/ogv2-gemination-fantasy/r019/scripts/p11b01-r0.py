import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_jagged_leaf(px, w, h, cx, cy, angle_deg, length, width, shade_offset=0):
    fol = PAL["foliage"]
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    vx, vy = -uy, ux

    steps = int(length * 2.5)
    body_pts = set()
    vein_pts = set()

    for i in range(steps + 1):
        t = i / max(1, steps)
        # Dandelion runcinate jagged profile (3 distinct toothed lobes along the leaf)
        tooth_wave = math.sin(t * math.pi * 5.5)
        envelope = math.sin(t * math.pi * 0.88)
        half_w = width * envelope * (0.68 + 0.35 * max(0.0, tooth_wave))
        if t > 0.88:
            half_w = max(0.7, half_w * 0.6)

        bx = cx + ux * (t * length)
        by = cy + uy * (t * length) * 0.68  # 3/4 top-down foreshortening

        vein_pts.add((int(round(bx)), int(round(by))))

        span = int(math.ceil(half_w * 2)) + 1
        for s in range(-span, span + 1):
            off = s * 0.5
            if abs(off) <= half_w:
                px_x = int(round(bx + vx * off))
                px_y = int(round(by + vy * off * 0.72))
                if 0 <= px_x < w and 0 <= px_y < h:
                    body_pts.add((px_x, px_y, off))

    # Fill leaf interior with top-left light shading
    filled_coords = {(x, y) for (x, y, _) in body_pts}
    for (x, y) in filled_coords:
        # Determine local lighting from top-left (-1, -1)
        rel_light = -(x - cx) * 0.08 - (y - cy) * 0.14
        idx = 3 + shade_offset
        if rel_light > 0.35:
            idx += 1
        elif rel_light < -0.35:
            idx -= 1
        idx = max(1, min(6, idx))
        put(px, w, h, x, y, fol[idx])

    # Midrib highlight
    for (vx_i, vy_i) in vein_pts:
        if (vx_i, vy_i) in filled_coords:
            idx = min(6, 5 + max(0, shade_offset))
            put(px, w, h, vx_i, vy_i, fol[idx])

    # Outline with darkest ramp shade
    for (x, y) in list(filled_coords):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in filled_coords:
                is_edge = True
                break
        if is_edge:
            # Top-left edges get foliage[1], bottom-right edges get foliage[0]
            if (x - 1, y) not in filled_coords or (x, y - 1) not in filled_coords:
                put(px, w, h, x, y, fol[1])
            else:
                put(px, w, h, x, y, fol[0])


def draw_drifting_seed(px, w, h, ax, ay, px_top, py_top):
    straw = PAL["straw"]
    white = PAL["white"]
    cream = PAL["cream"]

    # Tiny achene (seed body at bottom)
    put(px, w, h, ax, ay, straw[1])
    put(px, w, h, ax, ay - 1, straw[3])

    # Thin stalk connecting seed to parachute hub
    steps = max(abs(px_top - ax), abs(py_top - (ay - 1)), 1)
    for i in range(1, steps + 1):
        sx = int(round(ax + (px_top - ax) * (i / steps)))
        sy = int(round((ay - 1) + (py_top - (ay - 1)) * (i / steps)))
        put(px, w, h, sx, sy, cream[3])

    # Fluffy tiny parachute bristles fanning up/out from (px_top, py_top)
    put(px, w, h, px_top, py_top, white[5])
    put(px, w, h, px_top - 1, py_top - 1, white[6])
    put(px, w, h, px_top, py_top - 1, white[6])
    put(px, w, h, px_top + 1, py_top - 1, white[4])
    put(px, w, h, px_top - 2, py_top - 1, white[3])
    put(px, w, h, px_top + 2, py_top - 1, white[2])


def generate_dandelion_puff():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(42137)

    fol = PAL["foliage"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    white = PAL["white"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground (3/4 ellipse under rosette at y=40..46)
    scx, scy = 15.0, 42.5
    srx, sry = 12.5, 4.2
    for y in range(37, 48):
        for x in range(1, 30):
            dx = (x - scx) / srx
            dy = (y - scy) / sry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 < 0.55:
                    put(px, w, h, x, y, asphalt[0])
                elif d2 < 0.82:
                    put(px, w, h, x, y, soil[0])
                else:
                    if (x + y) % 2 == 0:
                        put(px, w, h, x, y, asphalt[1])

    # 2. Back leaves of low jagged rosette (3/4 top-down spread)
    back_leaves = [
        (14, 41, -152, 11.5, 2.8, -1),
        (15, 41, -115, 9.5, 2.6, -1),
        (15, 41, -65, 9.5, 2.5, -1),
        (16, 41, -25, 11.5, 2.8, -1),
    ]
    for cx, cy, ang, ln, wd, sh in back_leaves:
        draw_jagged_leaf(px, w, h, cx, cy, ang, ln, wd, sh)

    # Side leaves
    mid_leaves = [
        (14, 42, 174, 12.5, 3.1, 0),
        (16, 42, 8, 12.0, 3.0, 0),
    ]
    for cx, cy, ang, ln, wd, sh in mid_leaves:
        draw_jagged_leaf(px, w, h, cx, cy, ang, ln, wd, sh)

    # 3. Stout bowed dandelion stem rising from rosette center (15, 41) up to receptacle (13, 15)
    # Curves gently to the left in mid-section, then leans up into the puff center
    stem_pixels = set()
    for sy in range(15, 43):
        t = (sy - 15) / 27.0  # 0 at top, 1 at base
        # Bow left around mid-height
        bow = -2.3 * math.sin(t * math.pi * 0.92)
        cx_s = 13.5 + 1.5 * t + bow
        half_thick = 1.35 + 0.55 * t  # Stout stem: ~3-4px wide

        x_min = int(math.floor(cx_s - half_thick))
        x_max = int(math.ceil(cx_s + half_thick))
        row_xs = [x for x in range(x_min, x_max + 1) if abs(x - cx_s) <= half_thick + 0.15]
        if len(row_xs) < 3:
            c_int = int(round(cx_s))
            row_xs = [c_int - 1, c_int, c_int + 1]

        for i, sx in enumerate(row_xs):
            stem_pixels.add((sx, sy))
            if i == 0:
                # Left outline (lit side gets moss[1] / foliage[1])
                put(px, w, h, sx, sy, moss[1])
            elif i == len(row_xs) - 1:
                # Right outline (shadow side)
                put(px, w, h, sx, sy, moss[0])
            else:
                # Inner cylindrical shading (hollow milky dandelion stalk look: warm moss/straw-green)
                rel = (i - 0.5) / max(1.0, len(row_xs) - 2)
                if rel < 0.45:
                    col = moss[5] if sy < 32 else moss[4]
                elif rel < 0.8:
                    col = moss[4] if sy < 34 else moss[3]
                else:
                    col = moss[2]
                put(px, w, h, sx, sy, col)

    # 4. Front leaves overlapping stem base for strong 3/4 depth
    front_leaves = [
        (14, 42, 140, 11.5, 3.1, 1),
        (15, 42, 95, 7.5, 2.8, 1),
        (16, 42, 42, 11.5, 3.0, 0),
    ]
    for cx, cy, ang, ln, wd, sh in front_leaves:
        draw_jagged_leaf(px, w, h, cx, cy, ang, ln, wd, sh)

    # Small central crown bud / collar at stem base
    put(px, w, h, 14, 41, fol[4])
    put(px, w, h, 15, 41, fol[3])
    put(px, w, h, 16, 41, fol[2])
    put(px, w, h, 15, 42, fol[2])

    # Reflexed green bracts (calyx / involucre) right under the seed ball around (13, 19..21)
    bract_coords = [
        (11, 20, fol[3]), (10, 21, fol[2]), (12, 20, fol[4]),
        (13, 20, fol[3]), (14, 20, fol[2]), (15, 21, fol[1]),
        (12, 21, fol[1]), (14, 21, fol[0]),
    ]
    for bx, by, bc in bract_coords:
        put(px, w, h, bx, by, bc)

    # 5. Full round fluffy white/ivory seed ball on top of the tall stem
    # Complete circle! NO missing wedge (avoids Pac-Man completely).
    pcx, pcy = 13.0, 11.0
    radius = 9.3

    puff_mask = set()
    for y in range(0, 24):
        for x in range(1, 26):
            dx = x - pcx
            dy = y - pcy
            dist = math.hypot(dx, dy)
            # Subtle fluffy bumpy silhouette around a complete circle
            angle = math.atan2(dy, dx)
            fluff_bump = 0.42 * math.sin(angle * 11.0) + 0.25 * math.cos(angle * 7.0)
            eff_r = radius + fluff_bump
            if dist <= eff_r:
                puff_mask.add((x, y))

    # Render spherical 3/4 volume + fluffy seed-tuft texture inside the complete circular puff
    # Light comes from top-left: bright top-left dome plane, shaded bottom-right underside,
    # plus faint radial seed-core glimpsed slightly inside the translucent fluff.
    light_x, light_y = pcx - 3.2, pcy - 3.4

    for (x, y) in puff_mask:
        # Check if pixel is on the outer silhouette boundary
        on_edge = False
        edge_top_left = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in puff_mask:
                on_edge = True
                if ox < 0 or oy < 0:
                    edge_top_left = True

        ldist = math.hypot(x - light_x, y - light_y)
        cdist = math.hypot(x - pcx, y - pcy)

        if on_edge:
            # Soft fluffy outline using white/cream ramp dark shades (rule 2: own ramp darks, delicate airy edge)
            # Keep outline unbroken and darkest ramp shades as required by rule 2: white[0] or cream[0]
            if edge_top_left and (x + y) % 2 == 0:
                put(px, w, h, x, y, white[1])
            elif x > pcx + 2 or y > pcy + 2:
                put(px, w, h, x, y, white[0])
            else:
                put(px, w, h, x, y, cream[0])
        else:
            # Spherical shading across white & warm ivory (cream) ramps
            # Subtle stipple texture so individual pappus tufts read cleanly at 1x
            checker = ((x * 3 + y * 5) % 4 == 0)
            tuft_dot = ((x + y * 2) % 5 == 0)

            if ldist < 3.6:
                col = white[6] if not checker else cream[6]
            elif ldist < 6.5:
                col = cream[6] if tuft_dot else white[5]
            elif ldist < 9.2:
                col = cream[5] if checker else white[4]
            elif ldist < 11.8:
                col = white[3] if not tuft_dot else cream[4]
            else:
                col = white[2] if not checker else white[1]

            # Subtle inner seed receptacle core hint near (13, 12) seen through airy fluff
            if 1.2 <= cdist <= 3.1 and (x + y) % 2 == 0:
                if y >= pcy:
                    col = cream[3]
                else:
                    col = cream[4]
            elif cdist < 1.2:
                col = straw[3]

            put(px, w, h, x, y, col)

    # Add tiny bright specular/fluff clusters on the top-left crown (3/4 top plane emphasis)
    highlight_tufts = [
        (10, 6, white[6]), (11, 5, white[6]), (9, 8, white[6]),
        (13, 6, white[6]), (8, 10, white[6]), (12, 8, cream[6]),
        (15, 7, white[6]), (10, 11, white[6]), (14, 10, cream[6]),
        (16, 9, white[5]), (17, 11, white[4]), (11, 14, white[4]),
    ]
    for hx, hy, hc in highlight_tufts:
        if (hx, hy) in puff_mask:
            put(px, w, h, hx, hy, hc)

    # Enforce strict Rule 2: outer perimeter of puff outlined with darkest shade of its ramp (white[0] / cream[0])
    for (x, y) in puff_mask:
        on_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in puff_mask:
                on_edge = True
                break
        if on_edge:
            if x + y < int(pcx + pcy - 2):
                put(px, w, h, x, y, cream[0])
            else:
                put(px, w, h, x, y, white[0])

    # 6. A few single seeds with tiny parachutes drifting off the right side
    # Positioned clearly to the right of the complete round puff (x = 24..30)
    drifting_seeds = [
        # (achene_x, achene_y, parachute_x, parachute_y)
        (25, 9, 26, 6),
        (28, 15, 29, 12),
        (25, 21, 26, 18),
    ]
    for ax, ay, px_t, py_t in drifting_seeds:
        draw_drifting_seed(px, w, h, ax, ay, px_t, py_t)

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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-dandelion-puff"
    img = generate_dandelion_puff()
    verify_sprite(img, 32, 48)

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()