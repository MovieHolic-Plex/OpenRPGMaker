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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_stone_storm_anchor() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    K = PAL["kuro"]
    S = PAL["straw"]
    I = PAL["ink"]

    # 1. Soft opaque contact shadows under the stone slab and rope coil (offset bottom-right)
    hspan(img, 5, 19, 24, I[0])
    pset(img, 20, 24, I[1])
    hspan(img, 6, 18, 25, I[1])
    pset(img, 5, 25, I[2])
    pset(img, 19, 25, I[2])
    hspan(img, 8, 17, 26, I[2])

    hspan(img, 19, 28, 26, I[0])
    hspan(img, 20, 28, 27, I[1])
    pset(img, 19, 27, I[2])
    pset(img, 29, 27, I[2])
    hspan(img, 22, 27, 28, I[2])

    # 2. Flat triangular dark basalt slab lying on the ground in 3/4 top-down view
    # Top plane bounds (foreshortened triangular slab, ~45% of stone height)
    top_bounds = {
        5: (10, 13),
        6: (9, 14),
        7: (8, 15),
        8: (7, 16),
        9: (6, 17),
        10: (6, 17),
        11: (5, 18),
        12: (4, 19),
        13: (4, 19),
        14: (3, 20),
        15: (3, 20),
        16: (4, 19),
    }

    # Vertical front/side thickness face (y = 16..24, x = 3..20)
    for x in range(3, 21):
        if x in (3, 20):
            y_bot = 22
        elif x in (4, 19):
            y_bot = 23
        else:
            y_bot = 24

        for y in range(15, y_bot + 1):
            if x in (3, 20) or y == y_bot:
                pset(img, x, y, K[0])
            elif x == 4:
                pset(img, x, y, K[4] if y <= 19 else K[3])
            elif x == 19:
                pset(img, x, y, K[1])
            elif 5 <= x <= 10:
                if y == 17:
                    pset(img, x, y, K[3])
                elif y <= 21:
                    pset(img, x, y, K[3] if x <= 8 else K[2])
                else:
                    pset(img, x, y, K[2])
            elif x == 11:
                # Chiseled basalt vertical fissure
                pset(img, x, y, K[2] if y == 17 else K[1])
            else:
                # Right half of front face (x = 12..18), shaded darker away from top-left light
                if x == 12 and 17 <= y <= 20:
                    pset(img, x, y, K[4])
                elif y <= 20 and x <= 15:
                    pset(img, x, y, K[2])
                else:
                    pset(img, x, y, K[1])

    # Small chiseled rock step detail on the front face (non-hole rock texture)
    pset(img, 7, 20, K[4])
    pset(img, 8, 20, K[4])
    pset(img, 7, 21, K[1])
    pset(img, 15, 19, K[3])
    pset(img, 16, 20, K[1])

    # Fill triangular top plane & beveled edges
    for y, (lx, rx) in top_bounds.items():
        if y == 5:
            hspan(img, lx, rx, y, K[0])
            continue
        if y == 16:
            # Front beveled lip separating top plane from front cliff face
            pset(img, lx, y, K[4])
            for x in range(lx + 1, rx):
                if x <= 10:
                    pset(img, x, y, K[6])
                elif x <= 15:
                    pset(img, x, y, K[5])
                else:
                    pset(img, x, y, K[4])
            pset(img, rx, y, K[2])
            continue

        pset(img, lx, y, K[0])
        pset(img, rx, y, K[0])
        for x in range(lx + 1, rx):
            if x == lx + 1 and y <= 14:
                # Top-left chiseled bevel highlight
                pset(img, x, y, K[6])
            elif x == rx - 1 and y >= 7:
                pset(img, x, y, K[3] if y <= 11 else K[2])
            else:
                d = (x - 8) * 0.55 + (y - 6) * 0.72
                if d < 2.8:
                    pset(img, x, y, K[5])
                elif d < 7.2:
                    pset(img, x, y, K[4])
                else:
                    pset(img, x, y, K[3])

    # Specular glint on top-left apex bevel and subtle surface weathering (zero extra holes)
    pset(img, 10, 6, K[6])
    pset(img, 11, 6, K[6])
    pset(img, 9, 7, K[7])
    pset(img, 8, 8, K[7])
    pset(img, 6, 13, K[3])
    pset(img, 7, 13, K[3])
    pset(img, 7, 14, K[5])
    pset(img, 15, 14, K[2])
    pset(img, 16, 14, K[4])

    # 3. Single round hole near the top of the slab (ONE hole only)
    hspan(img, 10, 13, 8, K[0])
    pset(img, 9, 9, K[0])
    pset(img, 10, 9, K[2])  # visible inner stone bore wall at back of hole
    pset(img, 11, 9, K[2])
    pset(img, 12, 9, K[1])
    pset(img, 13, 9, K[1])
    pset(img, 14, 9, K[0])

    pset(img, 9, 10, K[0])
    hspan(img, 10, 13, 10, K[0])  # dark bore void
    pset(img, 14, 10, K[0])

    hspan(img, 10, 13, 11, K[0])
    hspan(img, 10, 12, 12, K[6])  # sunlit lower stone lip of the single round hole
    pset(img, 13, 12, K[5])

    # Subtle shadow cast on the stone right below the crossing rope
    pset(img, 14, 12, K[2])
    pset(img, 15, 12, K[2])
    pset(img, 16, 13, K[2])
    pset(img, 17, 13, K[2])
    pset(img, 18, 14, K[1])

    # 4. Coiled thick maritime rope beside the stone slab (x = 17..29, y = 15..26)
    coil_mask = [[False] * 32 for _ in range(32)]
    for y in range(15, 27):
        for x in range(17, 30):
            r_top = math.hypot((x - 23.0) / 5.9, (y - 20.2) / 4.4)
            r_bot = math.hypot((x - 23.0) / 5.9, (y - 21.1) / 4.4)
            if r_top <= 1.0 or r_bot <= 1.0:
                coil_mask[y][x] = True

    # Small tucked bitter end of rope sticking out at front-right of coil
    coil_mask[24][29] = True
    coil_mask[25][28] = True
    coil_mask[25][29] = True

    for y in range(15, 27):
        for x in range(17, 30):
            if not coil_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and coil_mask[ny][nx]):
                    is_border = True
                    break
            if is_border:
                pset(img, x, y, S[0])
                continue

            r = math.hypot((x - 23.0) / 5.6, (y - 20.2) / 4.2)
            light = -0.68 * ((x - 23.0) / 5.6) - 0.73 * ((y - 20.2) / 4.2)
            twist = (x + y) % 3 == 0

            if r < 0.22:
                # Center hollow of the rope coil
                pset(img, x, y, S[0] if x >= 23 else S[1])
            elif r < 0.50:
                # Inner loop of coiled rope
                if light > 0.15:
                    pset(img, x, y, S[5] if twist else S[4])
                elif light > -0.20:
                    pset(img, x, y, S[4] if twist else S[3])
                else:
                    pset(img, x, y, S[2])
            elif r < 0.64:
                # Groove separating inner and outer winds
                pset(img, x, y, S[1] if light > 0.0 else S[0])
            else:
                # Thick outer loop + front vertical rope thickness
                if y >= 24:
                    pset(img, x, y, S[2] if (x <= 22 and twist) else S[1])
                elif light > 0.25:
                    pset(img, x, y, S[5] if twist else S[4])
                elif light > -0.18:
                    pset(img, x, y, S[4] if twist else S[3])
                else:
                    pset(img, x, y, S[2] if twist else S[1])

    # Rope tail highlight at lower-right tip
    pset(img, 28, 24, S[3])

    # 5. Thick rope emerging up out of the single round hole and feeding into the coil
    # Leaves x = 10..11 inside the hole exposed so the hole remains unmistakably clear
    rope_bridge = [
        # (x, y, shade)
        (12, 10, S[2]),
        (12, 9, S[4]),
        (12, 8, S[0]),
        (13, 8, S[0]),
        (13, 9, S[5]),
        (13, 10, S[3]),
        (13, 11, S[0]),
        (14, 8, S[0]),
        (14, 9, S[4]),
        (14, 10, S[2]),
        (14, 11, S[0]),
        (15, 8, S[0]),
        (15, 9, S[5]),
        (15, 10, S[3]),
        (15, 11, S[0]),
        (16, 9, S[0]),
        (16, 10, S[4]),
        (16, 11, S[2]),
        (16, 12, S[0]),
        (17, 9, S[0]),
        (17, 10, S[5]),
        (17, 11, S[3]),
        (17, 12, S[0]),
        (18, 10, S[0]),
        (18, 11, S[4]),
        (18, 12, S[2]),
        (18, 13, S[0]),
        (19, 11, S[0]),
        (19, 12, S[5]),
        (19, 13, S[3]),
        (19, 14, S[0]),
        (20, 12, S[0]),
        (20, 13, S[4]),
        (20, 14, S[2]),
        (20, 15, S[1]),
        (21, 13, S[0]),
        (21, 14, S[3]),
        (21, 15, S[2]),
        (22, 14, S[0]),
        (22, 15, S[3]),
    ]
    for rx, ry, col in rope_bridge:
        pset(img, rx, ry, col)

    return img


def draw_scallop_cabin_chair() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    WH = PAL["white"]
    T = PAL["teal"]
    W = PAL["wood"]
    I = PAL["ink"]

    # 1. Small soft opaque contact shadows under each of the 4 angled chair feet
    # Back-left foot shadow (foot at x=5..8, y=38)
    pset(img, 4, 38, I[2])
    pset(img, 9, 38, I[2])
    hspan(img, 5, 8, 39, I[0])
    pset(img, 4, 39, I[1])
    pset(img, 9, 39, I[1])
    hspan(img, 6, 8, 40, I[2])

    # Back-right foot shadow (recessed foot at x=19..22, y=38)
    pset(img, 18, 38, I[2])
    pset(img, 23, 38, I[2])
    hspan(img, 19, 22, 39, I[0])
    pset(img, 18, 39, I[1])
    pset(img, 23, 39, I[1])
    hspan(img, 20, 22, 40, I[2])

    # Stout front-left foot shadow (foot at x=10..14, y=44)
    pset(img, 9, 44, I[2])
    pset(img, 15, 44, I[2])
    hspan(img, 10, 14, 45, I[0])
    pset(img, 9, 45, I[1])
    pset(img, 15, 45, I[1])
    hspan(img, 11, 14, 46, I[2])

    # Stout front-right foot shadow (foot at x=24..28, y=44)
    pset(img, 23, 44, I[2])
    pset(img, 29, 44, I[2])
    hspan(img, 24, 28, 45, I[0])
    pset(img, 23, 45, I[1])
    pset(img, 29, 45, I[1])
    hspan(img, 25, 28, 46, I[2])

    # 2. Recessed teak back legs (giving clear 3D angled chair read with open space below seat)
    # Back-right leg (tucked behind front rail at x=19..22, y=34..38)
    vspan(img, 19, 34, 38, W[0])
    vspan(img, 22, 34, 38, W[0])
    hspan(img, 19, 22, 38, W[0])
    vspan(img, 20, 34, 37, W[2])
    vspan(img, 21, 34, 37, W[1])

    # Back-left leg (visible on left because chair is angled front-right: x=5..8, y=26..38)
    vspan(img, 5, 26, 38, W[0])
    vspan(img, 8, 26, 38, W[0])
    hspan(img, 5, 8, 38, W[0])
    for y in range(26, 38):
        pset(img, 6, y, W[5] if y <= 31 else W[4])
        pset(img, 7, y, W[3] if y <= 30 else W[2])

    # 3. Big white/ivory fluted scallop shell backrest (7 radial flutes, angled slightly front-right)
    ang_min = 0.43
    ang_max = math.pi - 0.43

    def shell_eval(px: float, py: float) -> tuple[bool, float, int, float, float]:
        if py > 23.0:
            return (False, 0.0, 0, 0.0, 0.0)
        ax = 15.6 - 0.06 * (27.5 - py)
        dx = (px - ax) / (11.2 if px < ax else 12.4)
        dy = (27.5 - py) / 23.4
        if dy <= 0.16:
            return (False, 0.0, 0, 0.0, 0.0)
        ang = math.atan2(dy, dx)
        if ang < ang_min or ang > ang_max:
            return (False, 0.0, 0, 0.0, 0.0)
        t = (ang - ang_min) / (ang_max - ang_min)
        s = t * 7.0
        fi = min(6, max(0, int(s)))
        u = s - fi
        r = math.hypot(dx, dy)
        r_max = 0.94 + 0.06 * math.sin(math.pi * t) + 0.068 * math.sin(math.pi * u)
        return (r <= r_max, t, fi, u, r / r_max)

    front_mask = [[False] * 32 for _ in range(48)]
    rim_mask = [[False] * 32 for _ in range(48)]
    all_shell = [[False] * 32 for _ in range(48)]
    shell_info: dict[tuple[int, int], tuple[float, int, float, float]] = {}

    for y in range(2, 24):
        for x in range(2, 30):
            inside_f, t, fi, u, rn = shell_eval(float(x), float(y))
            inside_r, _, _, _, _ = shell_eval(x + 1.05, y + 1.15)
            if inside_f:
                front_mask[y][x] = True
                shell_info[(x, y)] = (t, fi, u, rn)
            if inside_r and not inside_f:
                rim_mask[y][x] = True
            if inside_f or inside_r:
                all_shell[y][x] = True

    for y in range(2, 24):
        for x in range(2, 30):
            if not all_shell[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 48 and all_shell[ny][nx]):
                    is_outline = True
                    break
            if is_outline:
                pset(img, x, y, WH[0])
                continue

            if rim_mask[y][x]:
                # Visible 3/4 top-left ivory shell rim thickness
                pset(img, x, y, WH[6] if x <= 20 else WH[5])
                continue

            t, fi, u, rn = shell_info[(x, y)]

            # Soft inner bevel right below the 3/4 top-left shell rim
            if rim_mask[y - 1][x] or rim_mask[y][x - 1]:
                pset(img, x, y, WH[5] if x <= 18 else WH[4])
                continue

            # Radial flute valleys (6 crisp grooves separating the 7 convex ribs)
            is_groove = ((u < 0.14 and fi > 0) or (u > 0.86 and fi < 6)) and rn > 0.30
            if is_groove:
                if y >= 19 or fi >= 5:
                    pset(img, x, y, WH[1])
                else:
                    pset(img, x, y, WH[2])
                continue

            # Convex rib shading: left slope of each rib faces top-left light; right slope shades
            if u >= 0.54:
                shade_idx = 6 if (1 <= fi <= 4 and rn > 0.45) else 5
            elif u >= 0.36:
                shade_idx = 5 if fi <= 4 else 4
            else:
                shade_idx = 4 if (fi <= 3 and y <= 14) else 3

            # Subtle concentric scallop growth ring accent
            if 0.66 <= rn <= 0.70 and 0.25 <= u <= 0.75:
                shade_idx = max(3, shade_idx - 1)

            # Concave lower hinge bowl shading behind the seat cushion
            if y >= 20:
                shade_idx = max(2, shade_idx - 2)
            elif y == 19:
                shade_idx = max(3, shade_idx - 1)

            pset(img, x, y, WH[shade_idx])

    # 4. Sculpted teak wood side-cradles / low armrests framing the lower hips of the shell
    # Left teak backrest cradle (x = 4..8, y = 17..25)
    left_cradle = [
        (4, 17, 6), (4, 18, 7), (4, 19, 7), (4, 20, 7),
        (5, 21, 8), (5, 22, 8), (5, 23, 8), (5, 24, 8), (5, 25, 8),
    ]
    pset(img, 5, 16, W[0])
    pset(img, 6, 16, W[0])
    for lx, y, rx in left_cradle:
        pset(img, lx, y, W[0])
        pset(img, rx, y, W[0])
        for x in range(lx + 1, rx):
            if x == lx + 1:
                pset(img, x, y, W[6] if y <= 21 else W[5])
            else:
                pset(img, x, y, W[4])

    # Right teak side-brace cradling the lower-right hip of the shell (x = 23..27, y = 18..23)
    pset(img, 25, 17, W[0])
    pset(img, 26, 17, W[0])
    right_cradle = [
        (24, 18, 27), (24, 19, 27), (23, 20, 27),
        (23, 21, 27), (23, 22, 27), (24, 23, 27),
    ]
    for lx, y, rx in right_cradle:
        pset(img, lx, y, W[0])
        pset(img, rx, y, W[0])
        for x in range(lx + 1, rx):
            if x == lx + 1:
                pset(img, x, y, W[5] if y <= 20 else W[4])
            else:
                pset(img, x, y, W[3] if y <= 20 else W[2])

    # 5. Thin teak wood seat frame rail (open underneath — NO front panel!) + two stout front legs
    # Left receding wooden seat rail (connecting back-left leg at x=6,y=25 to front-left leg at x=10,y=33)
    for step in range(5):
        rx0 = 6 + step
        ry0 = 25 + step * 2
        pset(img, rx0 - 1, ry0, W[0])
        pset(img, rx0 - 1, ry0 + 1, W[0])
        pset(img, rx0, ry0, W[5])
        pset(img, rx0, ry0 + 1, W[4])
        pset(img, rx0 + 1, ry0 + 1, W[4])
        pset(img, rx0, ry0 + 2, W[0])

    # Horizontal thin teak front seat rail (y = 33..34, x = 10..28; completely open air below y=34)
    pset(img, 10, 33, W[0])
    pset(img, 28, 33, W[0])
    for x in range(11, 28):
        if x <= 16:
            pset(img, x, 33, W[5])
        elif x <= 22:
            pset(img, x, 33, W[4])
        else:
            pset(img, x, 33, W[3])
    # Bottom outline of the thin wooden rail across the open gap between the two stout front legs
    hspan(img, 15, 23, 34, W[0])

    # Stout front-left teak leg (x = 10..14, y = 34..44)
    vspan(img, 10, 34, 43, W[0])
    vspan(img, 14, 34, 43, W[0])
    hspan(img, 11, 13, 44, W[0])
    for y in range(34, 44):
        if y == 34:
            pset(img, 11, y, W[4])
            pset(img, 12, y, W[3])
            pset(img, 13, y, W[2])
        elif y <= 38:
            pset(img, 11, y, W[6])
            pset(img, 12, y, W[5])
            pset(img, 13, y, W[3])
        elif y <= 41:
            pset(img, 11, y, W[5])
            pset(img, 12, y, W[4])
            pset(img, 13, y, W[2])
        else:
            pset(img, 11, y, W[4])
            pset(img, 12, y, W[3])
            pset(img, 13, y, W[2])

    # Stout front-right teak leg (x = 24..28, y = 34..44)
    vspan(img, 24, 34, 43, W[0])
    vspan(img, 28, 34, 43, W[0])
    hspan(img, 25, 27, 44, W[0])
    for y in range(34, 44):
        if y == 34:
            pset(img, 25, y, W[3])
            pset(img, 26, y, W[2])
            pset(img, 27, y, W[1])
        elif y <= 37:
            pset(img, 25, y, W[5])
            pset(img, 26, y, W[4])
            pset(img, 27, y, W[2])
        elif y <= 41:
            pset(img, 25, y, W[4])
            pset(img, 26, y, W[3])
            pset(img, 27, y, W[2])
        else:
            pset(img, 25, y, W[3])
            pset(img, 26, y, W[2])
            pset(img, 27, y, W[1])

    # 6. Plush sea-green padded seat cushion (broad TOP surface clearly visible, NO front panel)
    # Angled parallelogram-with-rounded-corners top plane: y = 21..30, plus 1px cushion roll at y = 31
    hspan(img, 8, 23, 20, T[0])

    for y in range(21, 31):
        shift = (y - 21) // 2
        lx = 7 + shift
        rx = 24 + shift
        if y == 21:
            lx += 1
            rx -= 1

        pset(img, lx, y, T[0])
        pset(img, rx, y, T[0])

        for x in range(lx + 1, rx):
            if y == 21:
                # Subtle contact shade where the white scallop shell meets the back of the cushion
                pset(img, x, y, T[3] if x <= 16 else T[2])
            elif x == lx + 1:
                # Lit left plush roll of the angled cushion
                pset(img, x, y, T[4] if y <= 28 else T[3])
            elif x == rx - 1:
                # Shaded right edge of the cushion
                pset(img, x, y, T[2])
            elif y == 29:
                # Front upper crest of the rounded seat pad catching top-left light
                pset(img, x, y, T[4] if x <= 21 else T[3])
            elif y == 30:
                # Smooth transition into the front cushion lip
                pset(img, x, y, T[3] if x <= 20 else T[2])
            else:
                # Broad smooth padded top surface (smooth top-left dome lighting, zero face-like marks)
                if 23 <= y <= 26 and lx + 2 <= x <= lx + 7:
                    pset(img, x, y, T[5])
                elif x <= lx + 11 and y <= 28:
                    pset(img, x, y, T[4])
                else:
                    pset(img, x, y, T[3])

    # Thin 1px rounded front cushion roll (y = 31) and dark sea-green bottom outline (y = 32)
    pset(img, 11, 31, T[0])
    for x in range(12, 28):
        pset(img, x, 31, T[2] if x <= 19 else T[1])
    pset(img, 28, 31, T[0])
    hspan(img, 12, 27, 32, T[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-storm-anchor", (32, 32), draw_stone_storm_anchor()),
        ("fa-scallop-cabin-chair", (32, 48), draw_scallop_cabin_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()