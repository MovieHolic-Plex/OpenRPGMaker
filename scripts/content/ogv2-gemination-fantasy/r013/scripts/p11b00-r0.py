import math
import os
import sys
from PIL import Image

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Disallowed RGB {(r, g, b)} at pixel index {idx}")


def build_gear_layer(cx, cy, theta_deg):
    """Build a single 3/4 top-down flat steel gear wheel on a 32x32 data map."""
    steel = PAL["steel"]
    yscale = 0.72
    top_interior = {}

    def in_hole(dx, dy):
        return abs(dx) <= 3 and abs(dy) <= 2 and not (abs(dx) == 3 and abs(dy) == 2)

    for y in range(32):
        for x in range(32):
            dx = x - cx
            dy = y - cy
            if abs(dx) > 11 or abs(dy) > 9:
                continue
            if in_hole(dx, dy):
                continue

            ux = float(dx)
            uy = dy / yscale
            r = math.hypot(ux, uy)
            in_root = r <= 6.65

            in_tooth = False
            is_tooth_tip = False
            best_r_par = 0.0
            for k in range(8):
                ang = math.radians(theta_deg + k * 45.0)
                ca, sa = math.cos(ang), math.sin(ang)
                r_par = ux * ca + uy * sa
                r_perp = abs(-ux * sa + uy * ca)
                if 5.5 <= r_par <= 9.25 and r_perp <= 1.48:
                    in_tooth = True
                    if r_par > 6.65:
                        is_tooth_tip = True
                        if r_par > best_r_par:
                            best_r_par = r_par

            if in_root or in_tooth:
                top_interior[(x, y)] = {
                    "dx": dx,
                    "dy": dy,
                    "r": r,
                    "is_tooth_tip": is_tooth_tip,
                    "r_par": best_r_par,
                }

    front_wall = {}
    for (x, y_src), info in top_interior.items():
        dx = info["dx"]
        next_in_hole = in_hole(dx, (y_src + 1) - cy)
        offsets = (1,) if next_in_hole else (1, 2)
        for off in offsets:
            wy = y_src + off
            if 0 <= wy < 32 and (x, wy) not in top_interior:
                if (x, wy) not in front_wall or y_src > front_wall[(x, wy)][0]:
                    front_wall[(x, wy)] = (y_src, off, next_in_hole)

    metal_union = set(top_interior.keys()) | set(front_wall.keys())
    outline_pixels = set()
    for (x, y) in metal_union:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in metal_union:
                outline_pixels.add((nx, ny))

    layer = {}

    for (x, y) in outline_pixels:
        layer[(x, y)] = (0, steel[0])

    for (x, y), (y_src, off, is_bore_wall) in front_wall.items():
        dx = x - cx
        if is_bore_wall:
            if dx <= -2:
                sh = 0
            elif dx <= 0:
                sh = 1
            else:
                sh = 2
            layer[(x, y)] = (sh, steel[sh])
        else:
            src_info = top_interior[(x, y_src)]
            if src_info["is_tooth_tip"]:
                if dx < -1:
                    sh = 3 if off == 1 else 2
                elif dx <= 3:
                    sh = 3 if (off == 1 and dx <= 1) else (2 if off == 1 or dx <= 0 else 1)
                else:
                    sh = 2 if off == 1 else 1
            else:
                sh = 1 if (off == 1 and dx < 0) else 0
            layer[(x, y)] = (sh, steel[sh])

    for (x, y), info in top_interior.items():
        dx = info["dx"]
        dy = info["dy"]
        r = info["r"]
        light = (-dx * 0.7 - dy * 1.0) / 10.0

        if info["is_tooth_tip"]:
            if light >= 0.25:
                sh = 6 if (info["r_par"] >= 8.0 or dx <= -6 or dy <= -5) else 5
            elif light >= -0.25:
                sh = 6 if info["r_par"] >= 8.3 else 5
            else:
                sh = 6 if (info["r_par"] >= 8.6 and dx <= 6) else 5
        else:
            if r <= 4.65:
                if dy == 3 and -1 <= dx <= 2:
                    sh = 6
                elif (dy >= 2 and dx >= -2) or (dx >= 3 and dy >= -1):
                    sh = 5
                elif dy == -3 and -2 <= dx <= 1:
                    sh = 3
                else:
                    sh = 4
            else:
                if (x, y + 1) in front_wall and dx <= 1 and dy >= 2:
                    sh = 5
                elif light > 0.35:
                    sh = 5
                elif light >= -0.35:
                    sh = 4
                else:
                    sh = 3

        layer[(x, y)] = (sh, steel[sh])

    solid_footprint = set(layer.keys())
    for hx in range(cx - 3, cx + 4):
        for hy in range(cy - 2, cy + 3):
            if in_hole(hx - cx, hy - cy):
                solid_footprint.add((hx, hy))

    return layer, solid_footprint


def draw_dwarven_gear_blanks():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    g1_layer, g1_foot = build_gear_layer(11, 20, 0.0)
    g2_layer, g2_foot = build_gear_layer(20, 16, 22.5)
    g3_layer, g3_foot = build_gear_layer(12, 9, 0.0)

    # Soft opaque ground contact shadow beneath the bottom and right resting gears
    for (x, y) in g1_layer.keys():
        if y >= 24:
            sx, sy = x + 1, y + 1
            if 0 <= sx < 32 and 0 <= sy < 31:
                set_px(img, sx, sy, kuro[0] if 5 <= sx <= 19 else kuro[1])

    for (x, y) in g2_layer.keys():
        if x >= 21 and y >= 21:
            sx, sy = x + 1, y + 1
            if 0 <= sx < 32 and 0 <= sy < 31:
                set_px(img, sx, sy, kuro[0] if sx <= 28 else kuro[1])

    canvas_shades = {}

    def composite_gear(gear_layer, caster_footprint=None):
        if caster_footprint is not None:
            for (x, y), sh in list(canvas_shades.items()):
                if sh > 0:
                    near_overhang = (
                        (x - 1, y - 1) in caster_footprint
                        or (x, y - 1) in caster_footprint
                        or (x - 1, y) in caster_footprint
                        or (x - 2, y - 2) in caster_footprint
                    )
                    if near_overhang:
                        new_sh = max(1, sh - 2)
                        canvas_shades[(x, y)] = new_sh
                        set_px(img, x, y, steel[new_sh])

        for (x, y), (sh, col) in gear_layer.items():
            canvas_shades[(x, y)] = sh
            set_px(img, x, y, col)

    composite_gear(g1_layer, None)
    composite_gear(g2_layer, g2_foot)
    composite_gear(g3_layer, g3_foot)

    return img


def draw_dwarven_ingot_mold():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Soft opaque ground contact shadow (y = 15, plus subtle shadow under side lugs)
    for x in range(5, 29):
        set_px(img, x, 15, kuro[0])
    set_px(img, 4, 15, kuro[1])
    set_px(img, 29, 15, kuro[1])
    set_px(img, 2, 10, kuro[1])
    set_px(img, 30, 10, kuro[1])

    # 2. Heavy cast-iron mold outer silhouette and top face (8 full top-plane rows: y = 1..8)
    # Back outline (y = 1) with chamfered cast corners
    for x in range(4, 28):
        set_px(img, x, 1, kuro[0])

    # Top face flat iron block (y = 2..8, x = 3..28)
    for y in range(2, 9):
        set_px(img, 3, y, kuro[0])
        set_px(img, 28, y, kuro[0])
        for x in range(4, 28):
            if y == 2:
                if x <= 7:
                    col = kuro[6]
                elif x <= 14:
                    col = kuro[5]
                elif x <= 22:
                    col = kuro[4]
                else:
                    col = kuro[3]
            elif y == 8:
                if 5 <= x <= 12:
                    col = kuro[6]
                elif x <= 20:
                    col = kuro[5]
                else:
                    col = kuro[4]
            else:
                if x == 4:
                    col = kuro[6] if y <= 4 else kuro[5]
                elif x == 15:
                    col = kuro[5]
                elif x == 16:
                    col = kuro[4]
                elif x == 27:
                    col = kuro[4] if y <= 5 else kuro[3]
                else:
                    col = kuro[4]
            set_px(img, x, y, col)

    # Forged side lifting lugs integrated into the upper iron rim (y = 4..9)
    for x in (1, 2):
        set_px(img, x, 4, kuro[0])
        set_px(img, x, 9, kuro[0])
    for y in (5, 6, 7, 8):
        set_px(img, 1, y, kuro[0])
    set_px(img, 2, 5, kuro[6])
    set_px(img, 3, 5, kuro[5])
    set_px(img, 2, 6, kuro[5])
    set_px(img, 3, 6, kuro[5])
    set_px(img, 2, 7, kuro[3])
    set_px(img, 3, 7, kuro[3])
    set_px(img, 2, 8, kuro[2])

    for x in (29, 30):
        set_px(img, x, 4, kuro[0])
        set_px(img, x, 9, kuro[0])
    for y in (5, 6, 7, 8):
        set_px(img, 30, y, kuro[0])
    set_px(img, 28, 5, kuro[4])
    set_px(img, 29, 5, kuro[4])
    set_px(img, 28, 6, kuro[3])
    set_px(img, 29, 6, kuro[3])
    set_px(img, 28, 7, kuro[2])
    set_px(img, 29, 7, kuro[1])
    set_px(img, 29, 8, kuro[1])

    # 3. LEFT HOLLOW (x = 5..14, y = 3..7, 10x5 px): Empty, deep tapered soot-darkened trough
    for x in range(5, 14):
        set_px(img, x, 3, kuro[0])
    set_px(img, 14, 3, kuro[1])

    set_px(img, 5, 4, kuro[0])
    for x in range(6, 13):
        set_px(img, x, 4, kuro[1])
    set_px(img, 13, 4, kuro[2])
    set_px(img, 14, 4, kuro[3])

    for y in (5, 6):
        set_px(img, 5, y, kuro[0] if y == 5 else kuro[1])
        set_px(img, 6, y, kuro[1])
        for x in range(7, 13):
            set_px(img, x, y, ink[0] if (x + y) % 2 == 0 else kuro[0])
        set_px(img, 13, y, kuro[2])
        set_px(img, 14, y, kuro[3])

    set_px(img, 5, 7, kuro[1])
    for x in range(6, 14):
        set_px(img, x, 7, kuro[2])
    set_px(img, 14, 7, kuro[3])

    # 4. RIGHT HOLLOW (x = 17..26, y = 3..7, 10x5 px): Sunken trough holding a glowing orange ingot
    set_px(img, 17, 3, kuro[0])
    for x in range(18, 26):
        set_px(img, x, 3, orange[0])
    set_px(img, 26, 3, orange[1])

    for y in range(4, 8):
        set_px(img, 17, y, orange[0])
        set_px(img, 26, y, orange[1] if y <= 6 else orange[0])

    # Glowing tapered orange ingot sitting inside the right cavity (x = 18..25, y = 4..7)
    set_px(img, 18, 4, orange[2])
    for x in range(19, 25):
        set_px(img, x, 4, orange[4])
    set_px(img, 25, 4, orange[2])

    set_px(img, 18, 5, orange[3])
    set_px(img, 19, 5, orange[4])
    set_px(img, 20, 5, orange[5])
    set_px(img, 21, 5, yellow[5])
    set_px(img, 22, 5, yellow[5])
    set_px(img, 23, 5, orange[5])
    set_px(img, 24, 5, orange[4])
    set_px(img, 25, 5, orange[3])

    set_px(img, 18, 6, orange[3])
    set_px(img, 19, 6, orange[4])
    set_px(img, 20, 6, orange[5])
    set_px(img, 21, 6, orange[5])
    set_px(img, 22, 6, orange[5])
    set_px(img, 23, 6, orange[4])
    set_px(img, 24, 6, orange[3])
    set_px(img, 25, 6, orange[2])

    set_px(img, 18, 7, orange[1])
    set_px(img, 19, 7, orange[3])
    set_px(img, 20, 7, orange[3])
    set_px(img, 21, 7, orange[4])
    set_px(img, 22, 7, orange[4])
    set_px(img, 23, 7, orange[2])
    set_px(img, 24, 7, orange[2])
    set_px(img, 25, 7, orange[1])

    # 5. Heavy soot-blackened front face (y = 9..14) with 1px foundry draft taper at base
    for y in (9, 10, 11):
        set_px(img, 3, y, kuro[0])
        set_px(img, 28, y, kuro[0])
        for x in range(4, 28):
            if y == 9:
                col = kuro[3] if x <= 15 else kuro[2]
            elif y == 10:
                if x in (4, 15):
                    col = kuro[3]
                elif x in (5, 16, 26):
                    col = kuro[2]
                elif x == 27:
                    col = kuro[1]
                else:
                    col = kuro[2] if x <= 14 else kuro[1]
            else:
                if x in (4, 15):
                    col = kuro[2]
                elif x in (5, 16):
                    col = kuro[1]
                else:
                    col = kuro[1] if x <= 14 else ink[0]
            set_px(img, x, y, col)

    for y in (12, 13):
        set_px(img, 4, y, kuro[0])
        set_px(img, 27, y, kuro[0])
        for x in range(5, 27):
            if y == 12:
                col = kuro[1] if x <= 16 else ink[0]
            else:
                col = kuro[1] if x <= 9 else (ink[0] if x <= 20 else kuro[0])
            set_px(img, x, y, col)

    for x in range(4, 28):
        set_px(img, x, 14, kuro[0])

    # 6. Bright copper-orange overflow bead hardened across the front lip (x = 20..23, y = 8..11)
    set_px(img, 21, 8, orange[5])
    set_px(img, 22, 8, orange[3])
    set_px(img, 23, 8, orange[0])

    set_px(img, 20, 9, orange[0])
    set_px(img, 21, 9, orange[4])
    set_px(img, 22, 9, orange[2])
    set_px(img, 23, 9, orange[0])

    set_px(img, 20, 10, orange[0])
    set_px(img, 21, 10, orange[3])
    set_px(img, 22, 10, orange[1])
    set_px(img, 23, 10, orange[0])

    set_px(img, 21, 11, orange[0])
    set_px(img, 22, 11, orange[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-gear-blanks", (32, 32), draw_dwarven_gear_blanks()),
        ("fa-dwarven-ingot-mold", (32, 16), draw_dwarven_ingot_mold()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()