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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_alpha(img: Image.Image, x: int, y: int) -> int:
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_sycamore_seed_divan() -> Image.Image:
    """48x32: A maple daybed follows the tapered outline of one winged seed,
    with a round bolster at the broad end and a pale silk mattress narrowing toward the foot."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    white = PAL["white"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Precompute samara seed wing profile curves across x = 5..43
    rail_top = {}
    matt_top = {}
    matt_bot = {}
    apron_bot = {}

    for x in range(5, 44):
        if x == 5:
            rt, mt, mb, ab = 6, 9, 18, 24
        elif x == 6:
            rt, mt, mb, ab = 5, 8, 19, 25
        elif x in (7, 8):
            rt, mt, mb, ab = 4, 7, 19, 25
        elif x == 9:
            rt, mt, mb, ab = 4, 7, 20, 25
        elif 10 <= x <= 19:
            rt, mt, mb, ab = 3, 6, 20, 25
        elif x in (20, 21):
            rt, mt, mb, ab = 3, 6, 19, 24
        else:
            t = (x - 21) / 24.0
            rt = int(round(3 + 11.0 * (t ** 1.3)))
            r_thick = 3 if x <= 35 else 2
            mt = rt + r_thick
            mb = int(round(19 - 3.2 * (t ** 1.05)))
            if mb < mt + 1:
                mb = mt + 1
            a_thick = 5 if x <= 26 else (4 if x <= 38 else 3)
            ab = mb + a_thick
        rail_top[x] = rt
        matt_top[x] = mt
        matt_bot[x] = mb
        apron_bot[x] = ab

    # 1. Soft opaque contact shadow on the floor plane under legs and belly
    draw = ImageDraw.Draw(img)
    draw.polygon([(5, 28), (12, 26), (26, 26), (41, 22), (43, 24), (38, 26), (25, 29), (7, 29)], fill=asphalt[1])
    draw.polygon([(6, 28), (11, 27), (25, 27), (39, 23), (40, 24), (24, 28), (7, 28)], fill=ink[0])
    hline(img, 6, 10, 29, asphalt[1])
    hline(img, 7, 9, 28, ink[0])
    hline(img, 21, 25, 28, asphalt[1])
    hline(img, 22, 24, 27, ink[0])
    hline(img, 36, 40, 25, asphalt[1])

    # 2. Carved maple feet (broad head scroll foot, mid-span foot, tapered tail foot)
    legs = [
        (6, 10, 24, 28),
        (21, 25, 23, 27),
        (36, 39, 20, 24),
    ]
    for lx1, lx2, ly1, ly2 in legs:
        for y in range(ly1, ly2 + 1):
            shrink = 1 if y == ly2 else 0
            ax1, ax2 = lx1 + shrink, lx2 - shrink
            for x in range(ax1, ax2 + 1):
                if x == ax1 or x == ax2 or y == ly2:
                    put(img, x, y, cha[0])
                elif x == ax1 + 1:
                    put(img, x, y, cha[6] if y < ly2 - 1 else cha[5])
                elif x == ax2 - 1:
                    put(img, x, y, cha[2])
                else:
                    put(img, x, y, cha[4])

    # 3. Rounded left head end-cap of the maple seed chamber (x = 2..4)
    vline(img, 2, 12, 19, cha[0])
    for y in range(9, 22):
        if y in (9, 21):
            put(img, 3, y, cha[0])
        elif y == 10:
            put(img, 3, y, cha[6])
        elif y < 16:
            put(img, 3, y, cha[5])
        elif y < 20:
            put(img, 3, y, cha[3])
        else:
            put(img, 3, y, cha[1])

    for y in range(7, 24):
        if y in (7, 23):
            put(img, 4, y, cha[0])
        elif y in (8, 9):
            put(img, 4, y, cha[7])
        elif y < 17:
            put(img, 4, y, cha[5])
        elif y == 17:
            put(img, 4, y, cha[6])
        elif y < 22:
            put(img, 4, y, cha[3])
        else:
            put(img, 4, y, cha[1])

    # 4. Main seed wing maple back rail, pale silk mattress, and carved front apron (x = 5..43)
    for x in range(5, 44):
        rt = rail_top[x]
        mt = matt_top[x]
        mb = matt_bot[x]
        ab = apron_bot[x]

        # Back wing-rib dorsal rail
        for y in range(rt, mt):
            if y == rt:
                put(img, x, y, cha[0])
            elif y == rt + 1:
                put(img, x, y, cha[7] if x < 28 else (cha[6] if x < 38 else cha[5]))
            else:
                # Subtle diagonal wing-vein notches along the back crest
                if (x + y) % 5 == 0 and x > 12:
                    put(img, x, y, cha[3])
                else:
                    put(img, x, y, cha[5] if x < 30 else cha[4])

        # Pale silk mattress top plane (3/4 view clearly visible)
        m_height = max(1, mb - mt)
        for y in range(mt, mb):
            rel_y = (y - mt) / float(m_height)
            if y == mt:
                # Recessed shadow crease where silk tucks under back maple rib
                put(img, x, y, cream[2] if x < 34 else cream[1])
            elif y == mb - 1 and m_height >= 3:
                # Front silk cushion piping/thickness above front wood rail
                put(img, x, y, cream[3] if x < 30 else cream[2])
            else:
                # Smooth top-left lit silk gradient + branching samara silk pleats
                vein1 = (y == mt + 2 + (x - 14) // 6) and (15 <= x <= 39)
                vein2 = (y == mt + 5 + (x - 14) // 7) and (15 <= x <= 35)
                vein3 = (y == mt + 8 + (x - 14) // 8) and (15 <= x <= 29)
                if vein1 or vein2 or vein3:
                    put(img, x, y, cream[4])
                elif (
                    ((y == mt + 3 + (x - 14) // 6) and (15 <= x <= 38))
                    or ((y == mt + 6 + (x - 14) // 7) and (15 <= x <= 34))
                ):
                    put(img, x, y, white[6])
                else:
                    light = (1.0 - (x - 5) / 42.0) * 0.55 + (1.0 - rel_y) * 0.45
                    if light > 0.72:
                        put(img, x, y, white[6])
                    elif light > 0.54:
                        put(img, x, y, cream[6])
                    elif light > 0.36:
                        put(img, x, y, cream[5])
                    else:
                        put(img, x, y, cream[4])

        # Front wooden rim & sculpted samara-vein apron (front face depth)
        for y in range(mb, ab + 1):
            if y == ab:
                put(img, x, y, cha[0])
            elif y == mb:
                # Lit top bevel of the front wooden rail
                put(img, x, y, cedar[6] if x < 22 else (cha[6] if x < 35 else cha[5]))
            else:
                dy = y - mb
                # Organic samara seed-cup & sweeping wing-vein relief carving on front face
                is_seed_cup = (6 <= x <= 13) and (dy == 2)
                is_wing_groove = (14 <= x <= 40) and (dy == 2 + ((x - 14) // 14))
                is_wing_ridge = (14 <= x <= 40) and (dy == 1 + ((x - 14) // 14))
                if is_seed_cup:
                    put(img, x, y, maple[2] if x % 2 == 0 else cha[2])
                elif is_wing_groove:
                    put(img, x, y, maple[2] if x < 28 else cha[1])
                elif is_wing_ridge:
                    put(img, x, y, cha[5] if x < 28 else cha[4])
                else:
                    if x < 16:
                        put(img, x, y, cha[4] if dy < 3 else cha[3])
                    elif x < 32:
                        put(img, x, y, cha[3] if dy < 3 else cha[2])
                    else:
                        put(img, x, y, cha[2] if dy < 2 else cha[1])

    # 5. Tapered wooden wingtip at the foot end (x = 44..45)
    for y in range(13, 20):
        if y in (13, 19):
            put(img, 44, y, cha[0])
        elif y == 14:
            put(img, 44, y, cha[6])
        elif y in (15, 16):
            put(img, 44, y, cha[4])
        else:
            put(img, 44, y, cha[2])

    for y in range(14, 19):
        if y in (14, 18):
            put(img, 45, y, cha[0])
        else:
            put(img, 45, y, cha[0] if y == 17 else (cha[5] if y == 15 else cha[2]))
    put(img, 46, 15, cha[0])
    put(img, 46, 16, cha[0])

    # 6. Plump round bolster pillow nestled at the broad head end (x = 5..15, y = 6..18)
    # Axis from back-head (11.5, 8.2) to front-head (8.2, 15.8)
    ax, ay = 11.5, 8.2
    bx, by = 8.2, 15.8
    vx, vy = bx - ax, by - ay
    v_len2 = vx * vx + vy * vy
    v_len = math.sqrt(v_len2)
    # Unit normal pointing down-right
    nx, ny = -vy / v_len, vx / v_len

    def in_bolster(px: float, py: float, rad: float = 3.05) -> bool:
        t = ((px - ax) * vx + (py - ay) * vy) / v_len2
        t_clamped = max(0.0, min(1.0, t))
        cx = ax + t_clamped * vx
        cy = ay + t_clamped * vy
        dx = (px - cx) / 1.08
        dy = py - cy
        return (dx * dx + dy * dy) <= (rad * rad)

    # Soft cast shadow from bolster onto the silk mattress to its right
    for x in range(7, 18):
        for y in range(7, 20):
            if matt_top.get(x, 99) < y < matt_bot.get(x, -1):
                if in_bolster(x - 2.0, y - 0.5, 3.0) and not in_bolster(x, y, 3.05):
                    put(img, x, y, cream[2] if x < 15 else cream[3])

    # Draw bolster body & circular gathered front end-cap
    bolster_pixels = set()
    for x in range(4, 17):
        for y in range(5, 20):
            if in_bolster(x, y, 3.05):
                bolster_pixels.add((x, y))

    for x, y in bolster_pixels:
        is_edge = any((x + dx, y + dy) not in bolster_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, kinari[0])
            continue

        # Check distance to circular near-front end-cap centered at (8.3, 15.6)
        end_dist = math.hypot((x - 8.3) / 1.05, y - 15.6)
        t_along = ((x - ax) * vx + (y - ay) * vy) / v_len2
        d_perp = ((x - ax) * nx + (y - ay) * ny) / 3.0  # -1 (top-left) to +1 (bottom-right)

        if end_dist <= 2.25:
            # Gathered round end-cap with golden button & moss silk piping
            if round(x) == 8 and round(y) == 16:
                put(img, x, y, yellow[4])
            elif end_dist <= 1.2:
                put(img, x, y, moss[3] if x >= 8 else moss[4])
            else:
                put(img, x, y, kinari[4] if (x + y) < 24 else kinari[2])
        elif 0.14 <= t_along <= 0.24 or 0.72 <= t_along <= 0.82:
            # Woven elven moss-silk decorative trim bands around bolster cylinder
            if d_perp < -0.25:
                put(img, x, y, moss[5])
            elif d_perp < 0.35:
                put(img, x, y, moss[3])
            else:
                put(img, x, y, moss[1])
        else:
            # Cylindrical silk shading (light from top-left)
            if d_perp < -0.35:
                put(img, x, y, white[6])
            elif d_perp < 0.05:
                put(img, x, y, kinari[5])
            elif d_perp < 0.42:
                put(img, x, y, kinari[4])
            elif d_perp < 0.72:
                put(img, x, y, kinari[2])
            else:
                put(img, x, y, kinari[1])

    return img


def draw_silver_reed_bass_pipe() -> Image.Image:
    """32x48: A tall silverwood bass pipe leans in a forked root stand,
    with a flared bell above its curved neck and three broad dark finger holes down the front."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ibushi = PAL["ibushi"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Opaque floor contact shadow beneath the spreading root stand
    for y in range(41, 47):
        for x in range(3, 29):
            dx = (x - 16.0) / 12.2
            dy = (y - 43.6) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.68 else asphalt[1])

    # Helper to draw organic shaded 3D wooden root segments
    def draw_root_pts(points: list[tuple[float, float, float]]) -> None:
        root_px = {}
        for cx, cy, rad in points:
            r_int = int(math.ceil(rad)) + 1
            for y in range(int(cy) - r_int, int(cy) + r_int + 1):
                for x in range(int(cx) - r_int, int(cx) + r_int + 1):
                    dx = x - cx
                    dy = (y - cy) * 1.15
                    if dx * dx + dy * dy <= rad * rad:
                        # Shade relative to segment center (top-left light)
                        norm_l = (-dx * 0.65 - dy * 0.75) / max(1.0, rad)
                        prev = root_px.get((x, y), -9.0)
                        if norm_l > prev:
                            root_px[(x, y)] = norm_l

        for (x, y), nl in root_px.items():
            is_edge = any((x + dx, y + dy) not in root_px for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                put(img, x, y, darkwood[0])
            else:
                grain = ((x * 3 + y * 5) % 7 == 0)
                if nl > 0.45:
                    put(img, x, y, wood[6] if not grain else wood[5])
                elif nl > 0.12:
                    put(img, x, y, wood[5] if not grain else wood[4])
                elif nl > -0.22:
                    put(img, x, y, wood[3])
                else:
                    put(img, x, y, wood[1] if not grain else darkwood[2])

    # 2. Back roots & left fork branch (drawn behind the leaning pipe)
    back_roots = [
        # Back-left and back-right base roots
        (8.0, 39.5, 1.8), (10.5, 39.0, 2.1), (13.0, 39.2, 2.3),
        (23.5, 39.5, 1.8), (21.0, 39.0, 2.1), (18.5, 39.2, 2.3),
        # Central root base pedestal
        (14.5, 41.0, 2.8), (17.5, 41.2, 2.9), (16.0, 42.0, 2.8),
        # Left spreading front root
        (4.5, 43.8, 1.3), (6.5, 43.2, 1.7), (9.0, 42.5, 2.1), (11.8, 41.8, 2.4),
        # Right spreading front root
        (27.0, 43.8, 1.3), (25.0, 43.2, 1.7), (22.8, 42.5, 2.1), (20.2, 41.8, 2.4),
        # Main lower trunk rising on the left-center into the Y-fork
        (12.2, 39.5, 2.4), (11.2, 37.5, 2.3), (10.4, 35.5, 2.2),
        # Left forked root branch sweeping up and cradling the left side of the pipe
        (9.2, 33.5, 2.0), (8.3, 31.2, 1.9), (7.8, 28.8, 1.8),
        (8.0, 26.5, 1.8), (9.0, 24.6, 1.7), (10.5, 23.6, 1.5),
    ]
    draw_root_pts(back_roots)

    # Small moss tufts on the lit top plane of the root base
    put(img, 9, 41, moss[4])
    put(img, 10, 41, moss[3])
    put(img, 8, 42, moss[2])
    put(img, 22, 41, moss[3])
    put(img, 23, 42, moss[2])

    # 3. Slender curved golden-reed mouthpiece bocal sprouting to the right of upper joint
    bocal_pts = [
        (17, 17, straw[0]), (18, 17, straw[0]), (19, 17, straw[0]),
        (18, 16, straw[4]), (19, 16, straw[3]), (20, 16, straw[0]), (21, 16, straw[0]),
        (19, 15, straw[0]), (20, 15, straw[5]), (21, 15, straw[4]), (22, 15, straw[0]), (23, 15, straw[0]),
        (21, 14, straw[0]), (22, 14, cream[6]), (23, 14, straw[5]), (24, 14, straw[4]), (25, 14, straw[0]),
        (22, 13, straw[0]), (23, 13, straw[0]), (24, 13, cream[6]), (25, 13, straw[0]),
    ]
    for bx, by, bcol in bocal_pts:
        put(img, bx, by, bcol)

    # 4. Tall leaning silverwood bass pipe: row-by-row spans from flared bell (y=2) to foot cap (y=42)
    pipe_spans = {
        # Flared bell (y = 2..9)
        2: (11, 20),
        3: (9, 22),
        4: (8, 23),
        5: (8, 23),
        6: (8, 23),
        7: (9, 21),
        8: (10, 20),
        9: (11, 18),
        # Throat ring (y = 10) & S-curved swan neck (y = 11..16)
        10: (11, 17),
        11: (10, 15),
        12: (9, 13),
        13: (8, 12),
        14: (8, 12),
        15: (9, 13),
        16: (10, 15),
        # Upper reed ferrule (y = 17..18) & leaning silverwood bass body (y = 19..42)
        17: (11, 18),
        18: (11, 18),
        19: (11, 18),
        20: (11, 18),
        21: (11, 18),
        22: (12, 19),
        23: (12, 19),
        24: (12, 19),
        25: (12, 19),
        26: (12, 19),
        27: (12, 19),
        28: (13, 20),
        29: (13, 20),
        30: (13, 20),
        31: (13, 20),
        32: (13, 20),
        33: (13, 20),
        34: (14, 21),
        35: (14, 21),
        36: (14, 21),
        37: (14, 21),
        38: (14, 21),
        39: (14, 21),
        40: (15, 22),
        41: (15, 22),
        42: (16, 21),
    }

    reed_ring_rows = {10, 17, 18, 34, 40, 41}

    for y, (x1, x2) in pipe_spans.items():
        w = max(1, x2 - x1)
        for x in range(x1, x2 + 1):
            t = (x - x1) / float(w)
            is_border = (x == x1 or x == x2 or y == 2 or y == 42)
            # Check top/bottom silhouette step transitions for crisp continuous outline
            prev_span = pipe_spans.get(y - 1)
            next_span = pipe_spans.get(y + 1)
            if prev_span is not None and (x < prev_span[0] or x > prev_span[1]):
                is_border = True
            if next_span is not None and (x < next_span[0] or x > next_span[1]):
                is_border = True

            if y in reed_ring_rows:
                if x == x1 or x == x2 or y == 42:
                    put(img, x, y, straw[0])
                elif t < 0.25:
                    put(img, x, y, straw[4])
                elif t < 0.48:
                    put(img, x, y, cream[6])
                elif t < 0.72:
                    put(img, x, y, straw[4])
                else:
                    put(img, x, y, straw[2])
            else:
                if is_border:
                    put(img, x, y, ibushi[0])
                else:
                    # Cylindrical gleaming silverwood shading with vertical wood grain
                    grain = ((y + x * 2) % 6 == 0) and (19 <= y <= 39)
                    if t < 0.22:
                        put(img, x, y, coolwhite[3])
                    elif t < 0.42:
                        put(img, x, y, white[6] if not grain else coolwhite[4])
                    elif t < 0.62:
                        put(img, x, y, coolwhite[4] if not grain else coolwhite[3])
                    elif t < 0.80:
                        put(img, x, y, coolwhite[2])
                    else:
                        put(img, x, y, coolwhite[0])

    # 5. 3/4 Top-down oval opening inside the flared bell (y = 3..6)
    # Clearly shows the top plane of the flared bell mouth
    for x in range(10, 22):
        # Bright silverwood back rim highlight at y = 3
        if 11 <= x <= 20:
            put(img, x, 3, white[6] if x < 16 else coolwhite[4])
    for y in (4, 5):
        for x in range(10, 22):
            if x < 16:
                put(img, x, y, ink[0])
            elif x < 19:
                put(img, x, y, ibushi[1])
            elif x < 21:
                put(img, x, y, ibushi[2])
            else:
                put(img, x, y, coolwhite[1])
    # Gleaming front lip of the bell mouth at y = 6
    for x in range(9, 23):
        if x in (9, 22):
            put(img, x, 6, ibushi[0])
        elif x < 15:
            put(img, x, 6, white[6])
        elif x < 19:
            put(img, x, 6, coolwhite[4])
        else:
            put(img, x, 6, coolwhite[2])

    # 6. Three broad dark finger holes down the front of the silverwood shaft
    finger_holes = [
        (14, 20),  # Hole 1: x = 14..16, y = 20..22
        (15, 25),  # Hole 2: x = 15..17, y = 25..27
        (16, 30),  # Hole 3: x = 16..18, y = 30..32
    ]
    for hx, hy in finger_holes:
        # Subtle recessed silverwood rim catchlight around hole
        put(img, hx + 1, hy - 1, coolwhite[2])
        put(img, hx + 1, hy + 3, white[6])
        put(img, hx + 2, hy + 3, coolwhite[5])
        for dy in range(3):
            for dx in range(3):
                if (dx == 0 and dy == 0) or (dx == 2 and dy == 0):
                    put(img, hx + dx, hy + dy, ibushi[1])
                elif dx == 2 and dy == 2:
                    put(img, hx + dx, hy + dy, coolwhite[1])
                else:
                    put(img, hx + dx, hy + dy, kuro[0])

    # 7. Front Y-fork root crotch saddle (y = 35..37, cleanly below the 3rd finger hole) & right fork arm
    front_fork = [
        # Fork crotch wrapping smoothly around lower shaft at y = 35..37
        (11.5, 35.8, 1.8), (13.8, 36.4, 1.8), (16.5, 36.6, 1.8), (19.2, 36.2, 1.8), (21.5, 35.2, 1.9),
        # Right forked root branch curving upward and cradling the right wall of the pipe
        (22.8, 33.4, 1.9), (23.4, 31.2, 1.8), (23.4, 28.8, 1.8),
        (22.8, 26.6, 1.7), (21.6, 25.2, 1.6), (20.2, 24.6, 1.4),
        # Front-left left-fork tip gripping left edge of pipe at y = 24
        (10.8, 24.0, 1.3),
    ]
    draw_root_pts(front_fork)

    return img


def draw_birch_collar_mantle_box() -> Image.Image:
    """32x32: A pale oval birchbark box stands open, with a folded moss-green cloak inside
    and its wide pointed collar draped over the near rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    white = PAL["white"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    stone = PAL["stone"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    coolwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque oval contact shadow beneath the box
    for y in range(25, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 27.6) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.70 else asphalt[1])

    # 2. Tilted propped-open oval birchbark lid behind the back rim (y = 1..11, x = 6..27)
    lid_cx, lid_cy = 16.8, 6.6
    lid_rx, lid_ry = 9.8, 4.4
    ang = math.radians(-12.0)
    ca, sa = math.cos(ang), math.sin(ang)

    lid_pts = {}
    for y in range(1, 13):
        for x in range(5, 29):
            ux = (x - lid_cx) * ca - (y - lid_cy) * sa
            uy = (x - lid_cx) * sa + (y - lid_cy) * ca
            d2 = (ux / lid_rx) ** 2 + (uy / lid_ry) ** 2
            if d2 <= 1.0:
                lid_pts[(x, y)] = (ux, uy, d2)

    for (x, y), (ux, uy, d2) in lid_pts.items():
        is_edge = any((x + dx, y + dy) not in lid_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, stone[0])
        elif d2 > 0.72:
            # Bentwood lid hoop & pale outer birch rim
            if uy < -1.0:
                put(img, x, y, white[6] if ux < 2 else cream[5])
            else:
                put(img, x, y, cedar[5] if ux < 0 else cedar[3])
        else:
            # Concave underside interior of the open lid
            if ux < -2.0:
                put(img, x, y, stone[5])
            elif ux < 3.0:
                put(img, x, y, cream[3])
            else:
                put(img, x, y, stone[4])

    # Horizontal birchbark dash on top edge of open lid
    put(img, 14, 3, stone[2])
    put(img, 15, 3, stone[2])

    # 3. Main pale oval birchbark box body (x = 3..28, y = 7..28)
    cx = 15.5
    top_cy, top_rx, top_ry = 13.0, 12.5, 5.4
    bot_cy, bot_rx, bot_ry = 22.8, 12.2, 5.2

    # Compute exact top & bottom boundaries per column x = 3..28
    front_rim_y = {}
    back_rim_y = {}
    base_bot_y = {}

    box_pixels = set()
    top_plane_pixels = set()

    for y in range(7, 30):
        for x in range(3, 29):
            d_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
            d_bot = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2
            # Cylinder side wall between top ellipse center and bottom ellipse center
            in_mid = (top_cy <= y <= bot_cy) and (abs(x - cx) <= top_rx - (y - top_cy) * 0.03)
            if d_top <= 1.0:
                top_plane_pixels.add((x, y))
                box_pixels.add((x, y))
            elif in_mid or (y >= bot_cy and d_bot <= 1.0):
                box_pixels.add((x, y))

    for x in range(3, 29):
        ys_top = [y for (px, y) in top_plane_pixels if px == x]
        if ys_top:
            back_rim_y[x] = min(ys_top)
            front_rim_y[x] = max(ys_top)
        ys_all = [y for (px, y) in box_pixels if px == x]
        if ys_all:
            base_bot_y[x] = max(ys_all)

    # Render front & side pale birchbark cylinder wall + bentwood bands
    for (x, y) in box_pixels:
        if (x, y) in top_plane_pixels:
            continue
        nx = (x - cx) / top_rx  # -1.0 (left) to +1.0 (right)
        yb = base_bot_y[x]
        yf = front_rim_y.get(x, int(top_cy))
        is_side_edge = (x - 1, y) not in box_pixels or (x + 1, y) not in box_pixels
        is_bot_edge = (x, y + 1) not in box_pixels

        if is_bot_edge:
            put(img, x, y, cedar[0])
        elif is_side_edge:
            put(img, x, y, stone[0])
        elif y >= yb - 2:
            # Bottom bentwood birch hoop with vertical bark-lacing stitches
            if (x - 5) % 5 == 0 and y == yb - 1:
                put(img, x, y, wood[2])
            elif nx < -0.25:
                put(img, x, y, cedar[6] if y == yb - 2 else cedar[5])
            elif nx < 0.35:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, cedar[2])
        elif y <= yf + 1:
            # Upper bentwood rim band wrapping around the oval box top
            if nx < -0.25:
                put(img, x, y, cedar[6])
            elif nx < 0.35:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, cedar[2])
        else:
            # Pale creamy-white birchbark shaded smoothly across the curved front
            if nx < -0.68:
                put(img, x, y, cream[5])
            elif nx < -0.18:
                put(img, x, y, white[6])
            elif nx < 0.22:
                put(img, x, y, cream[6])
            elif nx < 0.55:
                put(img, x, y, stone[6])
            elif nx < 0.80:
                put(img, x, y, stone[5])
            else:
                put(img, x, y, stone[4])

    # Authentic dark horizontal birchbark lenticels on left and right exposed front walls
    lenticels = [
        (5, 19, 3), (7, 22, 2), (5, 21, 2), (9, 24, 3),
        (23, 19, 3), (21, 22, 3), (25, 20, 2), (19, 24, 3),
    ]
    for lx, ly, lw in lenticels:
        for dx in range(lw):
            if (lx + dx, ly) in box_pixels and (lx + dx, ly) not in top_plane_pixels:
                put(img, lx + dx, ly, stone[2] if lx < 16 else stone[1])
                if (lx + dx, ly + 1) in box_pixels and ly + 1 < base_bot_y.get(lx + dx, 0) - 2:
                    put(img, lx + dx, ly + 1, white[6] if lx < 16 else cream[5])

    # 4. Oval top rim & folded moss-green cloak nestled inside the open box
    for (x, y) in top_plane_pixels:
        is_top_edge = any((x + dx, y + dy) not in top_plane_pixels for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        d_in = ((x - cx) / (top_rx - 1.5)) ** 2 + ((y - top_cy) / (top_ry - 1.2)) ** 2
        nx = (x - cx) / top_rx

        if is_top_edge:
            if y <= top_cy:
                put(img, x, y, stone[0])
            else:
                put(img, x, y, cedar[0])
        elif d_in > 1.0:
            # Pale birch / warm bentwood rim lip encircling the oval opening
            if y < top_cy:
                put(img, x, y, cream[6] if nx < 0.2 else stone[5])
            else:
                put(img, x, y, cedar[6] if nx < 0.0 else cedar[4])
        else:
            # Folded moss-green cloak layers inside the oval cavity
            # 3 plump horizontal/diagonal cloth folds
            fold_wave = y + (x - 15) // 6
            if d_in > 0.82 and y < top_cy:
                # Deep interior recess behind the back cloth roll
                put(img, x, y, moss[0])
            elif y == 11 or fold_wave == 14:
                # Deep crease lines separating folded cloak layers
                put(img, x, y, moss[1] if nx < 0.2 else moss[0])
            elif y in (9, 10) or fold_wave in (12, 15):
                # Lit top ridges of the folded wool layers
                if nx < -0.15:
                    put(img, x, y, moss[5])
                elif nx < 0.35:
                    put(img, x, y, moss[4])
                else:
                    put(img, x, y, moss[3])
            else:
                # Midtone wool cloth planes
                if nx < 0.0:
                    put(img, x, y, moss[3])
                elif nx < 0.45:
                    put(img, x, y, moss[2])
                else:
                    put(img, x, y, moss[1])

    # 5. Wide pointed collar draped over the near rim onto the front birchbark wall
    # Spans wide across x = 6..25 at the near rim and tapers down to a bold point at (15..16, 26)
    collar_pixels = set()
    collar_top_y = {}
    collar_bot_y = {}

    for x in range(6, 26):
        dist_c = abs(x - 15.5)  # 0.5 at center .. 9.5 at shoulders (x=6, 25)
        # Near rim y sits around 15..18; collar starts 1px inside rim with a V-throat dip at center
        rim_y = front_rim_y.get(x, 17)
        y_start = rim_y - 2 if dist_c >= 2.0 else rim_y - 1
        # Wide pointed triangle reaching y = 26 at center (x = 15, 16) and y = 17 at x = 6, 25
        y_end = int(round(26.4 - dist_c * 0.98))
        collar_top_y[x] = y_start
        collar_bot_y[x] = y_end
        for y in range(y_start, y_end + 1):
            collar_pixels.add((x, y))

    # Crisp 1px cast shadow from the hanging pointed collar onto the pale birchbark front wall
    for x in range(7, 25):
        sy = collar_bot_y[x] + 1
        if (x, sy) in box_pixels and sy < base_bot_y.get(x, 0):
            put(img, x, sy, stone[2] if x < 16 else stone[1])

    # Render the draped wide pointed moss-green collar
    for (x, y) in collar_pixels:
        yt = collar_top_y[x]
        yb = collar_bot_y[x]
        rim_y = front_rim_y.get(x, 17)
        is_left_diag = (x - 1, y) not in collar_pixels
        is_right_diag = (x + 1, y) not in collar_pixels
        is_bottom_pt = (x, y + 1) not in collar_pixels

        if is_bottom_pt or ((is_left_diag or is_right_diag) and y >= rim_y - 1):
            # Darkest moss ramp outline along the hanging pointed collar silhouette
            put(img, x, y, moss[0])
        elif y == yb - 1 and yb - yt >= 3:
            # Subtle lighter moss lapel border stitch 1px inside the pointed V-edges
            put(img, x, y, moss[5] if x < 16 else moss[4])
        elif y in (rim_y - 1, rim_y):
            # Bright top-lit roll where the wide collar curves over the near rim
            if abs(x - 15.5) <= 1.5 and y == rim_y - 1:
                # V-neck throat notch shadow right above clasp
                put(img, x, y, moss[0])
            elif x < 18:
                put(img, x, y, moss[5])
            elif x < 22:
                put(img, x, y, moss[4])
            else:
                put(img, x, y, moss[3])
        else:
            # Hanging front plane of the wide pointed collar with central drape fold
            if x == 15 and y >= rim_y + 2:
                put(img, x, y, moss[4])
            elif x == 16 and y >= rim_y + 2:
                put(img, x, y, moss[1])
            elif x < 12:
                put(img, x, y, moss[4])
            elif x < 16:
                put(img, x, y, moss[3])
            elif x < 21:
                put(img, x, y, moss[2])
            else:
                put(img, x, y, moss[1])

    # Elven silver-and-gold leaf clasp fastening the collar throat on the near rim
    put(img, 15, 17, coolwhite[5])
    put(img, 16, 17, straw[5])
    put(img, 15, 18, straw[4])
    put(img, 16, 18, straw[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elf-sycamore-seed-divan", (48, 32), draw_sycamore_seed_divan),
        ("fa-elf-silver-reed-bass-pipe", (32, 48), draw_silver_reed_bass_pipe),
        ("fa-elf-birch-collar-mantle-box", (32, 32), draw_birch_collar_mantle_box),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()