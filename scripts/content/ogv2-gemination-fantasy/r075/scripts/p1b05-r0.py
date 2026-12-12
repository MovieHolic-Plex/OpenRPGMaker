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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def ellipse_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_helmet_coal_scuttle() -> Image.Image:
    """32x32: Split iron helmet brim-up on flattened crest, coal in bowl, broad nose guard scoop."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft two-tone opaque contact shadow under flattened crest and scoop overhang
    for y in range(26, 31):
        for x in range(4, 26):
            d_main = ellipse_dist(x, y, 13.2, 28.2, 9.2, 2.2)
            d_scoop = ellipse_dist(x, y, 21.5, 27.2, 4.2, 1.5)
            d = min(d_main, d_scoop)
            if d <= 0.60:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[0])

    # 2. Back-left crest fin climbing the side of the upside-down helmet
    for y in range(13, 24):
        x_fin = 1 if 15 <= y <= 20 else 2
        put_px(img, x_fin, y, steel[0])
        put_px(img, x_fin + 1, y, steel[5] if y < 18 else steel[4])
        put_px(img, x_fin + 2, y, steel[3])
        if y in (15, 18, 21):
            put_px(img, x_fin + 1, y, steel[2])
    put_px(img, 2, 12, steel[0])
    put_px(img, 3, 12, steel[0])

    # 3. Flattened crest base resting solidly on the floor (y = 25..28)
    for x in range(7, 19):
        put_px(img, x, 28, steel[0])
    for y in (26, 27):
        put_px(img, 6, y, steel[0])
        put_px(img, 19, y, steel[0])
        for x in range(7, 19):
            if x <= 9:
                col = steel[4] if y == 26 else steel[3]
            elif x <= 14:
                col = steel[3] if y == 26 else steel[2]
            else:
                col = steel[2] if y == 26 else steel[1]
            put_px(img, x, y, col)
    # Crest base rivets
    put_px(img, 9, 27, steel[5])
    put_px(img, 16, 27, steel[3])

    # 4. Back rim and dark interior bowl cavity (cx=12.5, cy=10.5, rx=10.5, ry=4.8)
    cx, cy, rx, ry = 12.5, 10.5, 10.5, 4.8
    for y in range(5, 16):
        for x in range(2, 24):
            d = ellipse_dist(x, y, cx, cy, rx, ry)
            if d <= 1.0:
                d_up = ellipse_dist(x, y - 1, cx, cy, rx, ry)
                if d_up > 1.0:
                    put_px(img, x, y, steel[0])
                elif ellipse_dist(x, y - 2, cx, cy, rx, ry) > 1.0:
                    put_px(img, x, y, steel[4] if x < 14 else steel[3])
                else:
                    put_px(img, x, y, kuro[0])

    # 5. Broad nose-guard scoop channel (inner floor + far raised lip, projecting right/up-right)
    def scoop_bounds(x: int) -> tuple[int, int]:
        t = (x - 19) / 11.0
        ym = 11.7 - 1.9 * t
        if x <= 27:
            hw = 3.1 + 0.5 * t
        elif x == 28:
            hw = 3.3
        elif x == 29:
            hw = 2.8
        else:
            hw = 2.0
        return (int(round(ym - hw)), int(round(ym + hw)))

    for x in range(19, 31):
        yt, yb = scoop_bounds(x)
        for y in range(yt, yb + 1):
            if y == yt:
                put_px(img, x, y, steel[0])
            elif y == yt + 1:
                put_px(img, x, y, steel[4] if x < 24 else steel[5])
            else:
                if x < 23:
                    col = steel[1] if y < yt + 3 else steel[2]
                elif x < 27:
                    col = steel[3] if y < yt + 3 else steel[4]
                else:
                    col = steel[4] if y < yt + 3 else steel[5]
                put_px(img, x, y, col)

    # 6. Black coal mound filling the bowl and spilling toward the scoop throat
    for y in range(4, 15):
        for x in range(4, 22):
            d1 = ellipse_dist(x, y, 12.5, 9.8, 8.6, 4.1)
            d2 = ellipse_dist(x, y, 12.2, 7.6, 6.5, 3.6)
            if min(d1, d2) <= 1.0:
                put_px(img, x, y, kuro[1])

    # Explicit faceted coal lumps (x0, y0, w, h, peak_glint)
    coal_lumps = [
        (9, 4, 4, 3, True),
        (13, 4, 4, 3, True),
        (6, 6, 4, 3, True),
        (10, 6, 4, 4, True),
        (15, 6, 4, 3, True),
        (18, 7, 3, 3, False),
        (4, 8, 4, 4, True),
        (8, 8, 4, 4, True),
        (13, 8, 4, 4, True),
        (17, 9, 4, 3, True),
        (6, 11, 4, 3, False),
        (10, 11, 5, 3, True),
        (15, 11, 4, 3, False),
        # Nuggets resting in the scoop throat
        (20, 9, 3, 3, True),
        (23, 10, 3, 2, True),
    ]
    for lx, ly, lw, lh, has_glint in coal_lumps:
        for dy in range(lh):
            for dx in range(lw):
                px_x, px_y = lx + dx, ly + dy
                if dx == lw - 1 or dy == lh - 1:
                    c = kuro[0]
                elif dx == 0 and dy == 0:
                    c = kuro[4] if has_glint else kuro[3]
                elif dx + dy <= 1:
                    c = kuro[3]
                elif dx + dy <= 2:
                    c = kuro[2]
                else:
                    c = kuro[1]
                put_px(img, px_x, px_y, c)
    # Soften outer top silhouette of top coal lumps so no stray background edge floats
    for x in range(4, 26):
        for y in range(3, 13):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) in {(c[0], c[1], c[2]) for c in kuro}:
                # Ensure topmost exposed coal pixels have dark kuro[0] or kuro[1] rim outline
                if y == 0 or img.getpixel((x, y - 1))[3] == 0:
                    put_px(img, x, y, kuro[0])
                elif x == 0 or img.getpixel((x - 1, y))[3] == 0:
                    put_px(img, x, y, kuro[0])

    # 7. Front iron wall of the upside-down helmet bowl (occluding lower coal edge)
    for x in range(2, 24):
        dx_norm = (x - cx) / rx
        if abs(dx_norm) > 1.0:
            continue
        y_rim = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))

        # Keep throat slightly dipped/open at x=20..23 where rim flows into nose guard
        if x >= 20:
            _, yb_s = scoop_bounds(x)
            y_rim = max(y_rim, yb_s)

        for y in range(y_rim, 27):
            t_vert = (y - cy) / 16.0
            hw_dome = rx * math.sqrt(max(0.0, 1.0 - 0.66 * t_vert * t_vert))
            if abs(x - cx) > hw_dome + 0.35:
                continue

            is_left_edge = abs((x - 1) - cx) > hw_dome + 0.35
            is_right_edge = abs((x + 1) - cx) > hw_dome + 0.35 and x < 21
            is_bot_edge = (y == 26) and (x < 7 or x > 18)

            if is_left_edge or is_right_edge or is_bot_edge:
                put_px(img, x, y, steel[0])
                continue

            if y == y_rim:
                # Rolled top-facing front brim catching top-left light
                if x < 11:
                    put_px(img, x, y, steel[6])
                elif x < 18:
                    put_px(img, x, y, steel[5])
                else:
                    put_px(img, x, y, steel[4])
            elif y == y_rim + 1:
                put_px(img, x, y, steel[4] if x < 13 else steel[3])
            elif y == y_rim + 3:
                # Brow reinforcement band seam
                put_px(img, x, y, steel[1] if x < 15 else steel[0])
            else:
                # Spherical 3/4 top-left lighting on iron bowl
                nx = (x - cx) / rx
                ny = (y - 11.5) / 15.0
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = -0.62 * nx - 0.48 * ny + 0.62 * nz
                if dot > 0.76:
                    col = steel[6]
                elif dot > 0.58:
                    col = steel[5]
                elif dot > 0.36:
                    col = steel[4]
                elif dot > 0.14:
                    col = steel[3]
                elif dot > -0.10:
                    col = steel[2]
                else:
                    col = steel[1]
                put_px(img, x, y, col)

        # Spaced rivets along brow band
        if x in (5, 9, 16) and y_rim + 2 < 25:
            put_px(img, x, y_rim + 2, steel[6] if x < 12 else steel[4])

    # 8. Near raised lip, thick underside wall, tip outline & mounting rivets of nose-guard scoop
    for x in range(19, 31):
        yt, yb = scoop_bounds(x)
        if x == 30:
            for y in range(yt, yb + 2):
                put_px(img, x, y, steel[0])
        else:
            # Bright bevel of near raised lip
            put_px(img, x, yb, steel[5] if x < 27 else steel[6])
            # Shaded outer metal thickness underneath scoop
            put_px(img, x, yb + 1, steel[2] if x < 26 else steel[1])
            put_px(img, x, yb + 2, steel[0])
            if x in (20, 21):
                put_px(img, x, yb + 3, steel[0])

    # Heavy mounting rivets bolting the broad nasal plate to the helmet brow
    put_px(img, 20, 16, steel[5])
    put_px(img, 22, 15, steel[4])

    # 9. Dramatic jagged split in the front wall of the iron helmet
    split_pts = [
        (12, 15, True),
        (12, 16, True),
        (13, 17, True),
        (13, 18, True),
        (13, 19, False),
        (14, 20, False),
        (14, 21, False),
        (14, 22, False),
        (14, 23, False),
    ]
    for sx, sy, show_coal in split_pts:
        put_px(img, sx, sy, kuro[0] if show_coal else steel[0])
        if sy <= 17:
            put_px(img, sx + 1, sy, steel[0])
            put_px(img, sx + 2, sy, steel[6])
        else:
            put_px(img, sx + 1, sy, steel[6] if sy <= 20 else steel[5])
        put_px(img, sx - 1, sy, steel[2] if sy <= 19 else steel[1])

    return img


def draw_wicker_crawl_shield() -> Image.Image:
    """32x16: Upside-down domed wicker back shield, two thick leather shoulder loops, black-edged rim."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = PAL["straw"]
    kuro = PAL["kuro"]
    leather = PAL["floorwood"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Opaque soft contact shadow on the floor (y = 13..15)
    for x in range(7, 26):
        if 10 <= x <= 22:
            put_px(img, x, 15, ink[0] if 12 <= x <= 20 else soil[0])
        if 8 <= x <= 24:
            put_px(img, x, 14, soil[0])

    # 2. Convex domed wicker exterior front/underside (y = 5..14)
    cx = 15.5
    for x in range(2, 30):
        dx = (x - cx) / 13.8
        if abs(dx) > 1.0:
            continue
        y_bot = int(round(5.1 + 9.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_bot = min(14, y_bot)
        for y in range(5, y_bot + 1):
            # Check outer perimeter outline of the wicker dome
            dx_l = ((x - 1) - cx) / 13.8
            yb_l = 4 if abs(dx_l) > 1.0 else int(round(5.1 + 9.0 * math.sqrt(max(0.0, 1.0 - dx_l * dx_l))))
            dx_r = ((x + 1) - cx) / 13.8
            yb_r = 4 if abs(dx_r) > 1.0 else int(round(5.1 + 9.0 * math.sqrt(max(0.0, 1.0 - dx_r * dx_r))))

            if y == y_bot or y > yb_l or y > yb_r:
                put_px(img, x, y, straw[0])
            else:
                # Top-left 3/4 dome illumination + staggered basketweave texture
                nx = (x - cx) / 14.0
                ny = (y - 6.0) / 9.0
                light = -0.60 * nx - 0.35 * ny + 0.55
                if light > 0.68:
                    base_idx = 4
                elif light > 0.44:
                    base_idx = 3
                elif light > 0.20:
                    base_idx = 2
                else:
                    base_idx = 1

                # Woven reed ribs: staggered horizontal bundles crossed by vertical bindings
                weave_phase = (x + 2 * (y % 2)) % 4
                if weave_phase == 0:
                    idx = max(0, base_idx - 1)
                elif weave_phase == 1 and base_idx >= 3:
                    idx = min(5, base_idx + 1)
                else:
                    idx = base_idx
                put_px(img, x, y, straw[idx])

    # 3. Oval black-edged rim + concave woven wicker interior (y = 0..8, x = 1..30)
    rcx, rcy = 15.5, 4.2
    orx, ory = 14.5, 4.2
    irx, iry = 12.3, 2.7

    for y in range(0, 9):
        for x in range(1, 31):
            d_out = ellipse_dist(x, y, rcx, rcy, orx, ory)
            if d_out > 1.04:
                continue
            d_in = ellipse_dist(x, y, rcx, rcy, irx, iry)
            if d_in <= 1.0:
                # Concave wicker bowl interior: shaded under top-left rim, brighter toward bottom-right inner wall
                in_light = 0.45 * ((x - rcx) / irx) + 0.50 * ((y - rcy) / iry) + 0.45
                if in_light < 0.25:
                    base_idx = 1
                elif in_light < 0.52:
                    base_idx = 2
                elif in_light < 0.78:
                    base_idx = 3
                else:
                    base_idx = 4

                weave_phase = (x + 2 * (y % 2)) % 4
                if weave_phase == 0:
                    idx = max(0, base_idx - 1)
                elif weave_phase == 2 and y == 4:
                    # Subtle central spine rib inside shield
                    idx = min(5, base_idx + 1)
                else:
                    idx = base_idx
                put_px(img, x, y, straw[idx])
            else:
                # Oval black-edged bound rim
                out_up = ellipse_dist(x, y - 1, rcx, rcy, orx, ory) > 1.04
                out_dn = ellipse_dist(x, y + 1, rcx, rcy, orx, ory) > 1.04
                out_lf = ellipse_dist(x - 1, y, rcx, rcy, orx, ory) > 1.04
                out_rt = ellipse_dist(x + 1, y, rcx, rcy, orx, ory) > 1.04

                if out_up or out_lf or out_rt or (out_dn and y >= 7):
                    put_px(img, x, y, kuro[0])
                else:
                    # Wrapped rawhide/pitch binding highlights along the black rim
                    wrap = (x + y) % 4 == 0
                    if y <= 2:
                        put_px(img, x, y, kuro[3] if wrap else kuro[2])
                    elif y >= 6:
                        if ellipse_dist(x, y - 1, rcx, rcy, irx, iry) <= 1.0:
                            put_px(img, x, y, kuro[4] if wrap else kuro[3])
                        else:
                            put_px(img, x, y, kuro[2] if wrap else kuro[1])
                    else:
                        put_px(img, x, y, kuro[3] if x < 16 else kuro[1])

    # 4. Two thick arched leather shoulder loops inside the oval rim
    # Pattern codes: 'O'=leather[0], 'D'=leather[2], 'M'=leather[3], 'L'=leather[4], 'H'=leather[5], 'S'=shadowed hollow
    loop_template = [
        ".OOOOO..",  # y = 2: top arch outline
        "OLHHLMO.",  # y = 3: thick sunlit leather strap arch
        "OMDSSMDO",  # y = 4: vertical strap legs + shadowed hollow opening underneath
        "ODOS.ODO",  # y = 5: anchored strap ends + open wicker gap under arch
        ".OO..OO.",  # y = 6: lashed leather anchor bases
    ]
    cmap = {
        "O": leather[0],
        "D": leather[2],
        "M": leather[3],
        "L": leather[4],
        "H": leather[5],
    }

    for lx in (6, 18):
        for dy, row in enumerate(loop_template):
            py = 2 + dy
            for dx, ch in enumerate(row):
                px = lx + dx
                if ch in cmap:
                    col = cmap[ch]
                    # Slightly softer highlight on the right loop for natural top-left falloff
                    if lx == 18 and ch == "H" and dx == 3:
                        col = leather[4]
                    put_px(img, px, py, col)
                elif ch == "S":
                    # Deep cast shadow under the arched leather loop onto the wicker floor
                    put_px(img, px, py, straw[0])

    return img


def draw_stone_spool_seat() -> Image.Image:
    """32x32: Solid spool-shaped limestone stool, broad circular seat, deeply pinched waist, chipped lower disk."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    conc = PAL["concrete"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    cx = 15.5

    # 1. Opaque soft contact shadow planted on the floor
    for y in range(23, 31):
        for x in range(3, 30):
            d = ellipse_dist(x, y, 16.3, 26.5, 12.8, 3.8)
            if d <= 0.68:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[0])

    # 2. Lower limestone disk (top plane cy=22.2, bottom plane cy=25.2, rx=12.5, ry=4.5)
    l_rx, l_ry = 12.5, 4.5
    l_cy_top, l_cy_bot = 22.2, 25.2

    def in_lower_disk(x: int, y: int) -> bool:
        # Carved silhouette chips missing from the lower disk
        if (x, y) in {(3, 24), (3, 25), (21, 29), (22, 29), (22, 28), (7, 28)}:
            return False
        if ellipse_dist(x, y, cx, l_cy_top, l_rx, l_ry) <= 1.0:
            return True
        if ellipse_dist(x, y, cx, l_cy_bot, l_rx, l_ry) <= 1.0:
            return True
        if l_cy_top <= y <= l_cy_bot and abs(x - cx) <= l_rx:
            return True
        return False

    for y in range(17, 30):
        for x in range(3, 29):
            if not in_lower_disk(x, y):
                continue
            is_edge = (
                not in_lower_disk(x - 1, y)
                or not in_lower_disk(x + 1, y)
                or not in_lower_disk(x, y - 1)
                or not in_lower_disk(x, y + 1)
            )
            if is_edge:
                put_px(img, x, y, conc[0])
                continue

            on_top_shelf = ellipse_dist(x, y, cx, l_cy_top, l_rx - 0.6, l_ry - 0.5) <= 1.0
            if on_top_shelf:
                # Top surface of lower disk: lit on left crescent, cast shadow from waist/seat on center-right
                d_waist_shadow = ellipse_dist(x, y, 17.2, 22.0, 8.8, 3.2)
                if d_waist_shadow <= 0.65:
                    col = conc[1]
                elif d_waist_shadow <= 1.05:
                    col = conc[2]
                elif x < 11:
                    col = conc[5] if y >= 23 else conc[4]
                elif x < 17:
                    col = conc[3]
                else:
                    col = conc[2]
                put_px(img, x, y, col)
            else:
                # Front vertical drum edge of lower disk
                dx_n = (x - cx) / l_rx
                if dx_n < -0.45:
                    col = conc[4]
                elif dx_n < 0.05:
                    col = conc[3]
                elif dx_n < 0.50:
                    col = conc[2]
                else:
                    col = conc[1]
                put_px(img, x, y, col)

    # Explicit faceted shading on the lower disk chips:
    # Left edge nick catch-light
    put_px(img, 5, 24, conc[5])
    put_px(img, 5, 25, conc[4])
    # Front-left rim wedge chip (angled upward-facing facet catching top-left light)
    put_px(img, 8, 25, conc[6])
    put_px(img, 9, 25, conc[5])
    put_px(img, 8, 26, conc[5])
    put_px(img, 9, 26, conc[4])
    put_px(img, 10, 25, conc[1])
    put_px(img, 10, 26, conc[1])
    put_px(img, 9, 24, conc[2])
    # Front-right broken notch inner fracture walls
    put_px(img, 20, 26, conc[1])
    put_px(img, 20, 27, conc[0])
    put_px(img, 21, 26, conc[1])
    put_px(img, 21, 27, conc[2])
    put_px(img, 22, 26, conc[4])
    put_px(img, 23, 26, conc[3])
    put_px(img, 23, 27, conc[3])

    # 3. Deeply pinched hourglass waist (y = 12..24, narrowest 10px pinch at y = 17..18)
    waist_hw = {
        12: 8.8,
        13: 8.0,
        14: 6.8,
        15: 5.7,
        16: 4.9,
        17: 4.5,
        18: 4.5,
        19: 5.0,
        20: 6.0,
        21: 7.2,
    }

    for y in range(12, 25):
        for x in range(7, 25):
            if y <= 21:
                hw = waist_hw[y]
                if abs(x - cx) > hw:
                    continue
                is_left_sil = abs((x - 1) - cx) > hw
                is_right_sil = abs((x + 1) - cx) > hw
            else:
                # Smooth elliptical flared foot merging monolithically into lower disk
                if ellipse_dist(x, y, cx, 21.6, 7.6, 2.5) > 1.0:
                    continue
                is_left_sil = False
                is_right_sil = False

            if (is_left_sil or is_right_sil) and img.getpixel((x - 1 if is_left_sil else x + 1, y))[3] == 0:
                put_px(img, x, y, conc[0])
                continue

            # Horizontal lighting + deep core cast shadow directly under overhanging seat
            nx = (x - cx) / 7.5
            if y <= 14:
                col = conc[0] if x >= 15 else conc[1]
            elif y == 15:
                col = conc[2] if x < 13 else conc[1]
            else:
                # Outward lower flare (y >= 19) tilts upward toward top-left light
                flare_boost = 0.14 if y >= 19 else 0.0
                # Subtle turned groove ring at narrowest pinch y == 18
                groove = -0.14 if y == 18 else 0.0
                lit = -0.62 * nx + 0.40 + flare_boost + groove
                if lit > 0.72:
                    col = conc[5]
                elif lit > 0.50:
                    col = conc[4]
                elif lit > 0.28:
                    col = conc[3]
                elif lit > 0.08:
                    col = conc[2]
                else:
                    col = conc[1]
            put_px(img, x, y, col)

    # 4. Broad circular seat (upper disk: top plane cy=7.2, bottom lip cy=10.2, rx=12.5, ry=4.8)
    u_rx, u_ry = 12.5, 4.8
    u_cy_top, u_cy_bot = 7.2, 10.2

    def in_upper_disk(x: int, y: int) -> bool:
        if ellipse_dist(x, y, cx, u_cy_top, u_rx, u_ry) <= 1.0:
            return True
        if ellipse_dist(x, y, cx, u_cy_bot, u_rx, u_ry) <= 1.0:
            return True
        if u_cy_top <= y <= u_cy_bot and abs(x - cx) <= u_rx:
            return True
        return False

    for y in range(2, 16):
        for x in range(3, 29):
            if not in_upper_disk(x, y):
                continue
            is_edge = (
                not in_upper_disk(x - 1, y)
                or not in_upper_disk(x + 1, y)
                or not in_upper_disk(x, y - 1)
                or not in_upper_disk(x, y + 1)
            )
            if is_edge:
                put_px(img, x, y, conc[0])
                continue

            d_top = ellipse_dist(x, y, cx, u_cy_top, u_rx - 0.5, u_ry - 0.45)
            if d_top <= 1.0:
                # Broad circular top seat plane
                d_top_next = ellipse_dist(x, y + 1, cx, u_cy_top, u_rx - 0.5, u_ry - 0.45)
                if d_top_next > 1.0 and y >= u_cy_top:
                    # Crisp front bevel highlight separating top seat plane from vertical rim
                    if x < 16:
                        col = conc[6]
                    elif x < 22:
                        col = conc[5]
                    else:
                        col = conc[4]
                else:
                    grad = -0.55 * ((x - cx) / u_rx) - 0.45 * ((y - u_cy_top) / u_ry)
                    if grad > 0.34:
                        col = conc[6]
                    elif grad > -0.18:
                        col = conc[5]
                    else:
                        col = conc[4]
                put_px(img, x, y, col)
            else:
                # Front cylindrical rim of upper seat disk
                dx_n = (x - cx) / u_rx
                if dx_n < -0.50:
                    col = conc[5]
                elif dx_n < -0.05:
                    col = conc[4]
                elif dx_n < 0.40:
                    col = conc[3]
                elif dx_n < 0.72:
                    col = conc[2]
                else:
                    col = conc[1]
                put_px(img, x, y, col)

    # Shallow turned concentric seating ring & natural limestone pitting on the seat
    for x in range(10, 16):
        put_px(img, x, 5, conc[4])
    for x in range(16, 22):
        put_px(img, x, 9, conc[6])
    put_px(img, 9, 7, conc[4])
    put_px(img, 22, 7, conc[5])
    # Subtle stone texture pits
    put_px(img, 13, 7, conc[4])
    put_px(img, 19, 6, conc[3])
    put_px(img, 17, 13, conc[2])
    put_px(img, 17, 14, conc[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-guards-helmet-coal-scuttle", (32, 32), draw_helmet_coal_scuttle()),
        ("fa-cave-wicker-crawl-shield", (32, 16), draw_wicker_crawl_shield()),
        ("fa-stone-spool-seat", (32, 32), draw_stone_spool_seat()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()