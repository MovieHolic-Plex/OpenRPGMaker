import math
import os
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def shade(ramp_name, idx):
    ramp = PAL[ramp_name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return x, y


def draw_jesters_cap_hamper():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under round box
    for y in range(24, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 12.6
            dy = (y - 27.3) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, shade("ink", 0) if d < 0.68 else shade("pavement", 0))

    # 2. Squat round blue costume box body (x=4..27, y=11..29)
    cx = 15.5
    rx = 11.6
    box_mask = set()
    for x in range(4, 28):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(11.5 - 2.5 * arc))
            y_bot = int(round(25.3 + 3.7 * arc))
            for y in range(y_top, y_bot + 1):
                box_mask.add((x, y))

    for x, y in box_mask:
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_bot = int(round(25.3 + 3.7 * arc))
        is_edge = (
            (x - 1, y) not in box_mask
            or (x + 1, y) not in box_mask
            or (x, y + 1) not in box_mask
        )
        if is_edge:
            put_px(img, x, y, shade("blue", 0))
            continue

        # Cylindrical horizontal lighting (light from top-left)
        u = (x - 4) / 23.0
        if u < 0.10:
            bi = 2
        elif u < 0.22:
            bi = 4
        elif u < 0.34:
            bi = 5 if (y + x) % 5 != 0 else 4
        elif u < 0.56:
            bi = 3
        elif u < 0.78:
            bi = 2
        else:
            bi = 1

        # Bottom rolled piping seam & quilted vertical costume box seams
        dist_bot = y_bot - y
        if dist_bot == 2:
            bi = max(0, bi - 2)
        elif dist_bot == 1:
            bi = min(5, bi + 1) if u < 0.6 else bi
        elif x in (10, 15, 21) and dist_bot > 2:
            bi = max(1, bi - 1)
        elif x in (11, 16) and dist_bot > 2 and u < 0.65:
            bi = min(5, bi + 1)

        # Slight darkening toward lower base curve
        if dist_bot == 3 and bi > 1:
            bi -= 1

        put_px(img, x, y, shade("blue", bi))

    # Small brass studs along lower band of the costume box
    for sx, sy in [(9, 26), (15, 27), (22, 26)]:
        put_px(img, sx, sy, shade("yellow", 4 if sx < 18 else 3))

    # Cast shadow right under the cap headband onto the blue cylinder
    for x in range(5, 27):
        nx = (x - cx) / 12.2
        if abs(nx) <= 1.0:
            y_rim = int(round(11.3 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for sy in (y_rim + 1, y_rim + 2):
                if (x, sy) in box_mask:
                    cur = img.getpixel((x, sy))
                    if cur != shade("blue", 0):
                        put_px(img, x, sy, shade("blue", 0 if sy == y_rim + 1 else 1))

    # 3. Puffed Jester Cap Crown (3/4 top plane: y=2..14, ~42% of object height)
    # 6 alternating Red & Yellow gores radiating from top-center seam (15.5, 6.8)
    crown_mask = {}
    for y in range(2, 16):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 8.4) / (6.0 if y < 8.4 else 5.6)
            # Subtle puffy pinch between gores
            ang = math.atan2(y - 6.8, x - 15.5)
            deg = (math.degrees(ang) + 360.0) % 360.0
            puff = 1.0 + 0.04 * math.cos(math.radians(deg * 6))
            r2 = (dx * dx + dy * dy) / (puff * puff)
            if r2 <= 1.0:
                # 6 sectors aligned with front 3 lobes:
                # [62..118]: Center Yellow, [118..182]: Left Red, [182..242]: Back-Left Yellow,
                # [242..298]: Back-Center Red, [298..358]: Back-Right Yellow, [358..62]: Right Red
                if 62 <= deg < 118:
                    sec, ramp = 0, "yellow"
                elif 118 <= deg < 182:
                    sec, ramp = 1, "red"
                elif 182 <= deg < 242:
                    sec, ramp = 2, "yellow"
                elif 242 <= deg < 298:
                    sec, ramp = 3, "red"
                elif 298 <= deg < 358:
                    sec, ramp = 4, "yellow"
                else:
                    sec, ramp = 5, "red"
                crown_mask[(x, y)] = (sec, ramp, r2, deg)

    for (x, y), (sec, ramp, r2, deg) in crown_mask.items():
        is_outline = any(
            (x + dx, y + dy) not in crown_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_outline:
            put_px(img, x, y, shade(ramp, 0))
            continue

        # Check gore seam border (darker quilted crease where sector changes)
        is_seam = False
        for dx, dy in [(-1, 0), (0, -1)]:
            nb = crown_mask.get((x + dx, y + dy))
            if nb and nb[0] != sec:
                is_seam = True
                break

        # Top-left 3D dome lighting on puffed cap lid
        lx = (x - 11.5) / 13.0
        ly = (y - 5.5) / 7.5
        ldist = math.sqrt(lx * lx + ly * ly)
        if ldist < 0.32:
            ci = 5
        elif ldist < 0.62:
            ci = 4
        elif ldist < 0.92:
            ci = 3
        elif ldist < 1.22:
            ci = 2
        else:
            ci = 1

        if is_seam:
            ci = max(1, ci - 2)
        elif r2 > 0.78 and y > 10:
            ci = max(1, ci - 1)

        put_px(img, x, y, shade(ramp, ci))

    # Snug gold-and-crimson trim welt visible along front cap rim between lobes
    for x in range(4, 28):
        nx = (x - 15.5) / 12.3
        if abs(nx) <= 1.0:
            yr = int(round(11.0 + 3.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if (x, yr) in crown_mask:
                yi = 4 if x < 14 else (3 if x < 21 else 2)
                put_px(img, x, yr, shade("yellow", yi))
                if (x, yr + 1) in crown_mask:
                    put_px(img, x, yr + 1, shade("yellow", 0))

    # Top-center button tuft on cap crown
    put_px(img, 15, 6, shade("yellow", 5))
    put_px(img, 16, 6, shade("yellow", 3))
    put_px(img, 15, 7, shade("yellow", 3))
    put_px(img, 16, 7, shade("yellow", 1))

    # 4. Three thick pointed lobes drooping over the blue front
    lobes = [
        # (ramp, p0, p1, p2, r_base, light_bias, bell_center)
        ("red", (7.4, 9.8), (3.5, 14.8), (5.0, 21.3), 4.0, 0, (5, 23)),
        ("yellow", (15.5, 11.2), (14.7, 17.2), (16.4, 23.0), 4.2, 0, (17, 25)),
        ("red", (23.6, 9.8), (27.5, 14.8), (26.0, 21.3), 4.0, -1, (26, 23)),
    ]

    steps = 80
    for ramp, p0, p1, p2, r_base, lbias, bell_c in lobes:
        samples = []
        for i in range(steps + 1):
            t = i / steps
            bx, by = quad_bezier(p0, p1, p2, t)
            rad = r_base * (1.0 - 0.85 * (t ** 1.15))
            samples.append((t, bx, by, rad))

        lobe_pixels = {}
        for y in range(7, 26):
            for x in range(1, 31):
                best_d = 999.0
                best_s = None
                for t, bx, by, rad in samples:
                    d = math.hypot(x - bx, y - by) / max(0.35, rad)
                    if d < best_d:
                        best_d = d
                        best_s = (t, bx, by, rad)
                if best_d <= 1.0:
                    lobe_pixels[(x, y)] = (best_d, best_s)

        # Cast shadow of drooping lobe onto the blue box front
        for x, y in lobe_pixels:
            for sx, sy in [(x + 1, y + 1), (x, y + 2)]:
                if (sx, sy) in box_mask and (sx, sy) not in lobe_pixels and sy > 12:
                    put_px(img, sx, sy, shade("blue", 0))

        # Render thick pointed lobe with 3D cylindrical volume + seamless crown root
        for (x, y), (nd, (t, bx, by, rad)) in lobe_pixels.items():
            is_edge = any(
                (x + dx, y + dy) not in lobe_pixels
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            # Seamless merge into matching gore at root (t < 0.24 and inside crown)
            in_root = t < 0.24 and (x, y) in crown_mask and crown_mask[(x, y)][1] == ramp
            if is_edge and not in_root:
                put_px(img, x, y, shade(ramp, 0))
                continue

            # Cross-sectional normal from spine + top-left directional light
            nx = (x - bx) / max(0.5, rad)
            ny = (y - by) / max(0.5, rad)
            lit = -0.62 * nx - 0.45 * ny + 0.35 * (1.0 - nd * nd)
            if lit > 0.46:
                ci = 5
            elif lit > 0.18:
                ci = 4
            elif lit > -0.10:
                ci = 3
            elif lit > -0.36:
                ci = 2
            else:
                ci = 1

            # Droop fold crease just where lobe bends over the box rim (t ~ 0.25)
            if 0.20 < t < 0.28 and ny > 0.1:
                ci = max(1, ci - 1)

            ci = max(1, min(5, ci + lbias))
            put_px(img, x, y, shade(ramp, ci))

        # Round metallic jingle bell at pointed tip
        bcx, bcy = bell_c
        # Shadow behind bell on blue box
        if (bcx + 1, bcy + 1) in box_mask:
            put_px(img, bcx + 1, bcy + 1, shade("blue", 0))
        bell_pts = [
            (0, -1, 4), (-1, 0, 5), (0, 0, 4), (1, 0, 2),
            (-1, 1, 2), (0, 1, 0), (1, 1, 0),
            (-1, -1, 3), (1, -1, 0), (0, 2, 0),
        ]
        # Use warm brass/orange-gold on yellow lobe bell for extra separation
        b_ramp = "orange" if ramp == "yellow" else "yellow"
        for dx, dy, bi in bell_pts:
            px, py = bcx + dx, bcy + dy
            if bi == 5 and b_ramp == "orange":
                put_px(img, px, py, shade("yellow", 5))
            else:
                put_px(img, px, py, shade(b_ramp, bi))

    return img


def draw_royal_bolster_cradle():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Opaque floor contact shadow under cradle feet, stretcher, and floor-touching tassel
    for y in range(26, 31):
        for x in range(4, 44):
            # Cradle shadow ellipse + front-left tassel floor shadow
            d_cradle = ((x - 29.0) / 14.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            d_tassel = ((x - 9.5) / 5.5) ** 2 + ((y - 29.0) / 1.8) ** 2
            d = min(d_cradle, d_tassel)
            if d <= 1.0:
                put_px(img, x, y, shade("ink", 0) if d < 0.62 else shade("pavement", 0))

    # Cradle X positions for the two gold crescent supports
    support_xs = [21, 35]

    # 2. Back elements of the Two Gold Crescent Supports (back horns + back feet + stretcher rail)
    back_gold = {}

    # Horizontal gilded stretcher rail connecting the two supports (x=19..38, y=24..26)
    for x in range(18, 39):
        back_gold[(x, 23)] = 0
        back_gold[(x, 24)] = 5 if x < 28 else 4  # Bright 3/4 top plane of stretcher bar
        back_gold[(x, 25)] = 3 if x < 30 else 2  # Shaded front face
        back_gold[(x, 26)] = 0

    for sx in support_xs:
        # Back splayed foot poking slightly behind/left (y=22..26)
        for dy, col_row in enumerate([
            [(sx - 3, 0), (sx - 2, 3), (sx - 1, 2)],
            [(sx - 4, 0), (sx - 3, 4), (sx - 2, 2), (sx - 1, 0)],
            [(sx - 4, 0), (sx - 3, 2), (sx - 2, 1)],
        ]):
            for px, gi in col_row:
                back_gold[(px, 23 + dy)] = gi

        # Back gold crescent horn curving up behind the bolster top edge (y=4..10)
        horn_back = [
            (sx - 2, 4, 0), (sx - 1, 4, 0),
            (sx - 3, 5, 0), (sx - 2, 5, 5), (sx - 1, 5, 3), (sx, 5, 0),
            (sx - 3, 6, 0), (sx - 2, 6, 4), (sx - 1, 6, 2), (sx, 6, 0),
            (sx - 3, 7, 0), (sx - 2, 7, 3), (sx - 1, 7, 2), (sx, 7, 0),
            (sx - 2, 8, 0), (sx - 1, 8, 2), (sx, 8, 1),
            (sx - 2, 9, 0), (sx - 1, 9, 1), (sx, 9, 1),
        ]
        for px, py, gi in horn_back:
            back_gold[(px, py)] = gi

    for (x, y), gi in back_gold.items():
        put_px(img, x, y, shade("yellow", gi))

    # 3. Long Horizontal Sapphire Silk Bolster Body (x=11..44)
    # Rests horizontally across the two gold crescents, gently turning its front-left pleated face forward
    def bolster_cy(x):
        if x >= 22:
            return 13.0 + (42 - x) * 0.04  # Purely horizontal feel across supports
        t = (22 - x) / 11.0
        return 13.8 + 1.4 * (t ** 1.2)

    def bolster_ry(x):
        # Softly pinched by 0.45px where cradled by the two gold crescents
        base = 6.5
        for sx in support_xs:
            dist = abs(x - (sx + 0.5))
            if dist < 2.4:
                base -= 0.45 * (1.0 - dist / 2.4)
        # Rounded right end cap taper (x > 39)
        if x > 39:
            nx = (x - 39.0) / 5.2
            if nx >= 1.0:
                return 0.0
            base *= math.sqrt(max(0.0, 1.0 - nx * nx))
        return base

    bolster_mask = {}
    for x in range(11, 45):
        ry = bolster_ry(x)
        if ry <= 0.3:
            continue
        cy = bolster_cy(x)
        y0 = int(math.ceil(cy - ry))
        y1 = int(math.floor(cy + ry))
        for y in range(y0, y1 + 1):
            bolster_mask[(x, y)] = (cy, ry)

    for (x, y), (cy, ry) in bolster_mask.items():
        is_edge = any(
            (x + dx, y + dy) not in bolster_mask
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_edge and x > 12:
            put_px(img, x, y, shade("blue", 0))
            continue

        v = (y - cy) / max(1.0, ry)
        u = (x - 11) / 33.0  # Left-to-right falloff from top-left light

        # 3/4 Top plane (~35% height) catches lustrous sapphire silk sheen
        if v < -0.64:
            bi = 3
        elif v < -0.24:
            if -0.50 <= v <= -0.32 and u < 0.78 and x not in (21, 22, 35, 36):
                bi = 5  # Bright silk specular highlight ribbon
            else:
                bi = 4 if u < 0.85 else 3
        elif v < 0.22:
            bi = 3
        elif v < 0.62:
            bi = 2
        else:
            bi = 1

        # Soft silk gather folds near the two gold crescent supports
        for sx in support_xs:
            if x == sx - 2 and -0.2 < v < 0.55:
                bi = min(5, bi + 1)
            elif x == sx - 1 and 0.0 < v < 0.65:
                bi = max(1, bi - 1)

        # Gold cord piping trim near far-right rounded end cap (x=41)
        if x == 41 and abs(v) < 0.78:
            yi = 4 if v < -0.15 else (3 if v < 0.35 else 1)
            put_px(img, x, y, shade("yellow", yi))
            continue

        put_px(img, x, y, shade("blue", bi))

    # 4. Round Pleated End Turned Forward (cx=11.5, cy=15.3, rx=5.5, ry=6.5 -> 12x13 px oval)
    ecx, ecy = 11.5, 15.3
    erx, ery = 5.5, 6.5
    end_mask = {}
    for y in range(8, 23):
        for x in range(5, 18):
            dx = (x - ecx) / erx
            dy = (y - ecy) / ery
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                end_mask[(x, y)] = (dx, dy, math.sqrt(r2))

    for (x, y), (dx, dy, r) in end_mask.items():
        is_outer = any(
            (x + ox, y + oy) not in end_mask
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_outer:
            # Left/top/bottom outer silhouette gets blue[0]; right interior welt gets gold/dark piping seam
            if x >= 15 and (x + 1, y) in bolster_mask:
                yi = 4 if dy < -0.1 else (3 if dy < 0.35 else 1)
                put_px(img, x, y, shade("yellow", yi))
                if (x + 1, y) in bolster_mask and img.getpixel((x + 1, y)) != shade("blue", 0):
                    put_px(img, x + 1, y, shade("blue", 1 if dy < 0 else 0))
            else:
                put_px(img, x, y, shade("blue", 0))
            continue

        # Rolled outer silk collar inside piping
        if r > 0.78:
            lit = -0.6 * dx - 0.7 * dy
            bi = 4 if lit > 0.25 else (3 if lit > -0.2 else 2)
            put_px(img, x, y, shade("blue", bi))
            continue

        # 8 explicit radial silk pleats converging on center button
        ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
        sector = (ang / 45.0) % 1.0  # 8 wedges of 45 deg each
        lit = -0.6 * dx - 0.7 * dy

        if sector < 0.24:
            # Deep radial pleat crease
            bi = 1 if lit > -0.1 else 0
        elif sector < 0.62:
            # Sunlit radial silk pleat ridge
            bi = 5 if lit > 0.22 else (4 if lit > -0.15 else 3)
        else:
            # Midtone side of pleat fold
            bi = 3 if lit > 0.0 else 2

        put_px(img, x, y, shade("blue", bi))

    # Center Gold Rosette Button on the pleated face (x=10..12, y=14..16)
    rosette = [
        (11, 14, 5),
        (10, 15, 5), (11, 15, 4), (12, 15, 2),
        (11, 16, 1), (12, 16, 0),
    ]
    for px, py, yi in rosette:
        put_px(img, px, py, shade("yellow", yi))

    # 5. Front Arms & Scrolled Legs of the Two Gold Crescent Supports (wrapping around bolster front)
    for idx_s, sx in enumerate(support_xs):
        hy_off = 0 if idx_s == 0 else -1
        front_horn = {}

        # Sweeping front crescent horn rising from under bolster (y=21) up to front finial tip (sx+2, 12)
        crescent_pts = [
            # Upper curved horn finial tip
            (sx + 2, 12 + hy_off, 0), (sx + 3, 12 + hy_off, 0),
            (sx + 1, 13 + hy_off, 0), (sx + 2, 13 + hy_off, 5), (sx + 3, 13 + hy_off, 3), (sx + 4, 13 + hy_off, 0),
            (sx + 1, 14 + hy_off, 0), (sx + 2, 14 + hy_off, 5), (sx + 3, 14 + hy_off, 3), (sx + 4, 14 + hy_off, 0),
            (sx + 1, 15 + hy_off, 0), (sx + 2, 15 + hy_off, 4), (sx + 3, 15 + hy_off, 2), (sx + 4, 15 + hy_off, 0),
            (sx, 16 + hy_off, 0), (sx + 1, 16 + hy_off, 4), (sx + 2, 16 + hy_off, 3), (sx + 3, 16 + hy_off, 1), (sx + 4, 16 + hy_off, 0),
            (sx, 17 + hy_off, 0), (sx + 1, 17 + hy_off, 4), (sx + 2, 17 + hy_off, 3), (sx + 3, 17 + hy_off, 1), (sx + 4, 17 + hy_off, 0),
            (sx - 1, 18 + hy_off, 0), (sx, 18 + hy_off, 4), (sx + 1, 18 + hy_off, 3), (sx + 2, 18 + hy_off, 2), (sx + 3, 18 + hy_off, 0),
            # Bottom cradle saddle under bolster belly
            (sx - 1, 19, 0), (sx, 19, 4), (sx + 1, 19, 3), (sx + 2, 19, 1), (sx + 3, 19, 0),
            (sx - 1, 20, 0), (sx, 20, 3), (sx + 1, 20, 3), (sx + 2, 20, 2), (sx + 3, 20, 0),
            (sx - 1, 21, 0), (sx, 21, 3), (sx + 1, 21, 2), (sx + 2, 21, 1), (sx + 3, 21, 0),
            # Ornate pedestal stem & front scrolled claw foot resting on floor (y=22..28)
            (sx - 1, 22, 0), (sx, 22, 4), (sx + 1, 22, 3), (sx + 2, 22, 1), (sx + 3, 22, 0),
            (sx - 1, 23, 0), (sx, 23, 4), (sx + 1, 23, 3), (sx + 2, 23, 2), (sx + 3, 23, 0),
            (sx, 24, 5), (sx + 1, 24, 4), (sx + 2, 24, 2), (sx + 3, 24, 0),
            (sx - 1, 25, 0), (sx, 25, 4), (sx + 1, 25, 3), (sx + 2, 25, 2), (sx + 3, 25, 1), (sx + 4, 25, 0),
            (sx - 2, 26, 0), (sx - 1, 26, 5), (sx, 26, 4), (sx + 1, 26, 3), (sx + 2, 26, 2), (sx + 3, 26, 4), (sx + 4, 26, 0),
            (sx - 2, 27, 0), (sx - 1, 27, 4), (sx, 27, 3), (sx + 1, 27, 2), (sx + 2, 27, 1), (sx + 3, 27, 2), (sx + 4, 27, 0),
            (sx - 2, 28, 0), (sx - 1, 28, 0), (sx, 28, 0), (sx + 1, 28, 0), (sx + 2, 28, 0), (sx + 3, 28, 0), (sx + 4, 28, 0),
        ]
        for px, py, gi in crescent_pts:
            front_horn[(px, py)] = gi

        # Subtle cast shadow of front gold horn onto sapphire bolster silk
        for px, py in front_horn:
            if (px + 1, py + 1) in bolster_mask and (px + 1, py + 1) not in front_horn:
                put_px(img, px + 1, py + 1, shade("blue", 0))

        for (px, py), gi in front_horn.items():
            put_px(img, px, py, shade("yellow", gi))

    # 6. Heavy Gold Tassel hanging from center button down onto the floor (y=16..29)
    # Shadow of cord against lower bolster front
    for sy in range(17, 22):
        if (11, sy) in end_mask:
            put_px(img, 11, sy, shade("blue", 0))
        if (12, sy) in end_mask:
            put_px(img, 12, sy, shade("blue", 0))

    tassel_pts = [
        # Thick braided gold suspension cord (y=16..19)
        (9, 16, 0), (10, 16, 5), (11, 16, 3),
        (8, 17, 0), (9, 17, 4), (10, 17, 3), (11, 17, 0),
        (8, 18, 0), (9, 18, 5), (10, 18, 2), (11, 18, 0),
        (8, 19, 0), (9, 19, 4), (10, 19, 2), (11, 19, 0),
        # Sculpted gold tassel bell-crown & neck cinch (y=20..22)
        (7, 20, 0), (8, 20, 5), (9, 20, 4), (10, 20, 3), (11, 20, 0),
        (6, 21, 0), (7, 21, 5), (8, 21, 4), (9, 21, 3), (10, 21, 2), (11, 21, 1), (12, 21, 0),
        (7, 22, 0), (8, 22, 2), (9, 22, 1), (10, 22, 1), (11, 22, 0),
        # Heavy lush gold fringe skirt flaring onto the floor (y=23..29)
        (6, 23, 0), (7, 23, 5), (8, 23, 4), (9, 23, 2), (10, 23, 3), (11, 23, 1), (12, 23, 0),
        (6, 24, 0), (7, 24, 5), (8, 24, 3), (9, 24, 4), (10, 24, 2), (11, 24, 3), (12, 24, 1), (13, 24, 0),
        (5, 25, 0), (6, 25, 5), (7, 25, 4), (8, 25, 2), (9, 25, 4), (10, 25, 1), (11, 25, 3), (12, 25, 1), (13, 25, 0),
        (5, 26, 0), (6, 26, 4), (7, 26, 3), (8, 26, 2), (9, 26, 3), (10, 26, 1), (11, 26, 2), (12, 26, 1), (13, 26, 0),
        (4, 27, 0), (5, 27, 5), (6, 27, 4), (7, 27, 2), (8, 27, 3), (9, 27, 2), (10, 27, 1), (11, 27, 2), (12, 27, 1), (13, 27, 1), (14, 27, 0),
        # Splayed fringe tips resting horizontally against the floor (y=28..29)
        (4, 28, 0), (5, 28, 4), (6, 28, 3), (7, 28, 1), (8, 28, 3), (9, 28, 2), (10, 28, 1), (11, 28, 2), (12, 28, 1), (13, 28, 2), (14, 28, 0),
        (4, 29, 0), (5, 29, 0), (6, 29, 0), (7, 29, 0), (8, 29, 0), (9, 29, 0), (10, 29, 0), (11, 29, 0), (12, 29, 0), (13, 29, 0), (14, 29, 0),
    ]
    for px, py, gi in tassel_pts:
        put_px(img, px, py, shade("yellow", gi))

    return img


def draw_court_fan_topiary():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the square white planter (y=43..46)
    for y in range(43, 47):
        for x in range(3, 29):
            in_core = 5 <= x <= 26 and 44 <= y <= 45
            in_outer = (
                4 <= x <= 27
                and 43 <= y <= 46
                and not ((x in (4, 27)) and (y in (43, 46)))
            )
            if in_core:
                put_px(img, x, y, shade("asphalt", 0))
            elif in_outer:
                put_px(img, x, y, shade("pavement", 0))

    # 2. Square White Planter (x=5..26, y=28..45 -> 22px wide x 18px tall)
    # 2a. 3/4 Top Plane of Square Planter (y=28..34, 7px tall = 39% of planter height)
    for x in range(5, 27):
        put_px(img, x, 28, shade("white", 0))
        if x in (5, 26):
            for y in range(29, 35):
                put_px(img, x, y, shade("white", 0))
        else:
            # Back flat stone rim (y=29)
            put_px(img, x, 29, shade("white", 6 if x < 14 else (5 if x < 21 else 4)))
            # Front flat stone rim (y=33)
            put_px(img, x, 33, shade("white", 6 if x < 16 else (5 if x < 22 else 4)))
            # Front overhanging rim bevel face (y=34)
            put_px(img, x, 34, shade("white", 4 if x < 15 else (3 if x < 21 else 2)))

    # Left & Right side rims + recessed potting soil (y=30..32)
    for y in range(30, 33):
        # Left sunlit rim
        put_px(img, 6, y, shade("white", 6))
        put_px(img, 7, y, shade("white", 5))
        # Right rim
        put_px(img, 24, y, shade("white", 4))
        put_px(img, 25, y, shade("white", 3))
        # Inner stone ledge & rich dark potting soil (x=8..23)
        for x in range(8, 24):
            if y == 30:
                put_px(img, x, y, shade("white", 1) if x in (8, 23) else shade("soil", 0))
            else:
                if x in (8, 23):
                    put_px(img, x, y, shade("soil", 0))
                elif 14 <= x <= 19:
                    # Cast shadow around & right of trunk base
                    put_px(img, x, y, shade("soil", 0 if x >= 16 else 1))
                else:
                    si = 3 if (x < 13 and (x + y) % 2 == 0) else (2 if x < 18 else 1)
                    put_px(img, x, y, shade("soil", si))

    # 2b. Fluted Front Face of Square Planter (y=35..42, x=6..25)
    # 5 symmetric arched vertical flutes at (9..10), (12..13), (15..16), (18..19), (21..22)
    # directly echoing the 5 scallops on top of the boxwood fan!
    flute_lefts = {9, 12, 15, 18, 21}
    flute_rights = {10, 13, 16, 19, 22}
    ridges = {8, 11, 14, 17, 20, 23}

    for y in range(35, 43):
        put_px(img, 6, y, shade("white", 0))
        put_px(img, 25, y, shade("white", 0))
        for x in range(7, 25):
            if y == 35:
                # Overhang shadow right beneath the top lip
                put_px(img, x, y, shade("white", 1 if x < 19 else 0))
                continue

            # Corner framing pilasters
            if x == 7:
                put_px(img, x, y, shade("white", 5))
            elif x == 24:
                put_px(img, x, y, shade("white", 2))
            elif x in ridges:
                ri = 5 if x <= 14 else (4 if x <= 20 else 3)
                put_px(img, x, y, shade("white", ri))
            elif x in flute_lefts:
                # Concave flute left wall (turned away from top-left light -> shadow)
                if y in (36, 42):
                    put_px(img, x, y, shade("white", 2 if x < 16 else 1))
                else:
                    put_px(img, x, y, shade("white", 1 if x < 18 else 0))
            elif x in flute_rights:
                # Concave flute right wall (catches top-left light!)
                if y == 36:
                    put_px(img, x, y, shade("white", 1))  # Arched scalloped flute cap
                elif y == 42:
                    put_px(img, x, y, shade("white", 2))
                else:
                    put_px(img, x, y, shade("white", 4 if x <= 16 else 3))

    # 2c. Stepped Base Plinth of Planter (y=43..45, flaring back out to x=5..26)
    for x in range(5, 27):
        if x in (5, 26):
            put_px(img, x, 43, shade("white", 0))
            put_px(img, x, 44, shade("white", 0))
        else:
            put_px(img, x, 43, shade("white", 5 if x < 15 else (4 if x < 21 else 3)))
            put_px(img, x, 44, shade("white", 3 if x < 14 else (2 if x < 20 else 1)))
        put_px(img, x, 45, shade("white", 0))

    # 3. Short Bare Woody Trunk rising out of soil center (x=13..18, y=23..31)
    for y in range(23, 32):
        if y in (23, 24):
            # Upper branch collar supporting the clipped fan base
            x0, x1 = 13, 18
        elif y == 31:
            # Root flare nestled in dark soil
            x0, x1 = 13, 18
        else:
            x0, x1 = 14, 17

        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put_px(img, x, y, shade("wood", 0))
            else:
                # Cylindrical bark shading + overhang cast shadow from boxwood crown
                wi = 4 if x <= 15 else 2
                if y == 28 and x == 15:
                    wi = 5
                if y <= 25:
                    wi = max(1, wi - 2)
                put_px(img, x, y, shade("wood", wi))

    # 4. Broad Clipped Fan Boxwood Crown (x=1..30, y=2..24)
    # 5 bold rounded scallops across the broad fan arc echoing the 5 pot flutes!
    lobes = [
        (4.6, 10.2, 3.6, 3.2),   # Far-left scallop
        (10.0, 7.2, 3.5, 3.2),   # Mid-left scallop
        (15.5, 5.4, 3.5, 3.4),   # Center highest scallop
        (21.0, 7.2, 3.5, 3.2),   # Mid-right scallop
        (26.4, 10.2, 3.6, 3.2),  # Far-right scallop
    ]
    cusp_xs = [7.3, 12.75, 18.25, 23.7]

    def fan_top_y(x):
        best = 99.0
        for lcx, lcy, lrx, lry in lobes:
            nx = (x - lcx) / lrx
            if abs(nx) <= 1.0:
                yt = lcy - lry * math.sqrt(max(0.0, 1.0 - nx * nx))
                if yt < best:
                    best = yt
        return best

    fan_mask = {}
    for x in range(1, 31):
        yt_f = fan_top_y(x)
        if yt_f > 25.0:
            continue
        y_top = int(round(yt_f))

        # Clipped fan wedge sides tapering inward from (x=1,30 at y=11) to (x=10,21 at y=23)
        dist_center = abs(x - 15.5)
        if dist_center <= 5.5:
            # Clipped flat/arched bottom collar above bare trunk
            y_bot = 24 if dist_center <= 3.5 else 23
        else:
            # Straight angled fan wing edge
            frac = (dist_center - 5.5) / 9.0  # 0 at x=10/21, 1 at x=1/30
            y_bot = int(round(23.0 - 11.8 * frac))

        # 3/4 Top plane lip follows the 5 scallops ~6.2px below back contour
        y_lip = min(y_bot - 1, int(round(yt_f + 6.2)))

        for y in range(y_top, y_bot + 1):
            fan_mask[(x, y)] = (y_top, y_lip, y_bot)

    for (x, y), (y_top, y_lip, y_bot) in fan_mask.items():
        is_outline = any(
            (x + dx, y + dy) not in fan_mask
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_outline:
            put_px(img, x, y, shade("foliage", 0))
            continue

        # Leaf cluster hash for crisp pixel-art boxwood tufts (no checkerboard noise)
        tuft = ((x // 2) * 7 + (y // 2) * 13) % 5

        if y <= y_lip:
            # --- 3/4 Sunlit Clipped Scalloped Top Plane (~30% of crown height) ---
            # Bright top-left sunlight across the 5 plump scalloped hedge cushions
            fi = 6 if x < 17 else (5 if x < 25 else 4)
            if y == y_top + 1 and x < 22:
                fi = min(6, fi)
            elif tuft == 0:
                fi = max(4, fi - 1)

            # Soft crease grooves on the top plane separating the 5 scallops
            for cx_cusp in cusp_xs:
                # Angle slightly inward toward fan focal point
                expected_x = cx_cusp + (y - 6.0) * (15.5 - cx_cusp) * 0.035
                if abs(x - expected_x) < 0.65:
                    fi = max(3, fi - 2)

            # Crisp sunlit front ridge along the scalloped top lip
            if y == y_lip:
                fi = 6 if x < 18 else 5

            put_px(img, x, y, shade("foliage", fi))
        else:
            # --- Broad Clipped Front Face of the Fan ---
            # Directional gradient: brighter upper-left, deeper lower-right & bottom bevel
            u = (x - 1) / 29.0
            v = (y - y_lip) / max(1.0, (24 - y_lip))
            score = 1.0 - 0.52 * u - 0.55 * v

            if score > 0.72:
                fi = 4
            elif score > 0.44:
                fi = 3
            elif score > 0.20:
                fi = 2
            else:
                fi = 1

            # Boxwood leaf cluster highlights & dark tucks
            if tuft == 1 and y < y_bot - 1 and u < 0.78:
                fi = min(5, fi + 1)
            elif tuft == 4 and v > 0.25:
                fi = max(1, fi - 1)

            # Subtle radial fan ribs radiating from the 4 scallop V-notches toward trunk
            for cx_cusp in cusp_xs:
                t_ray = (y - 7.0) / 18.0
                ray_x = cx_cusp * (1.0 - 0.45 * t_ray) + 15.5 * (0.45 * t_ray)
                dx_ray = x - ray_x
                if -0.75 <= dx_ray < 0.15:
                    fi = max(1, fi - 1)
                elif 0.15 <= dx_ray < 1.05 and y < y_bot - 2:
                    fi = min(5, fi + 1)

            # Shaded underside bevel right above the bare trunk
            if y >= y_bot - 1:
                fi = 1

            put_px(img, x, y, shade("foliage", fi))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-jesters-cap-hamper", (32, 32), draw_jesters_cap_hamper),
        ("fa-royal-bolster-cradle", (48, 32), draw_royal_bolster_cradle),
        ("fa-court-fan-topiary", (32, 48), draw_court_fan_topiary),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()