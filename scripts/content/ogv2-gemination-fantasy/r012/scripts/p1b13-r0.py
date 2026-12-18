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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def put_safe(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_floor_gong() -> Image.Image:
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    red = PAL["red"]
    cha = PAL["cha"]
    yel = PAL["yellow"]
    stl = PAL["steel"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the two splayed feet and lower stretcher
    for y in range(41, 47):
        for x in range(3, 45):
            dl = ((x - 10.0) / 6.8) ** 2 + ((y - 44.3) / 2.2) ** 2
            dr = ((x - 37.0) / 6.8) ** 2 + ((y - 44.3) / 2.2) ** 2
            dc = ((x - 23.5) / 8.5) ** 2 + ((y - 42.2) / 1.5) ** 2
            d = min(dl, dr, dc)
            if d <= 0.52:
                px[x, y] = ink[0]
            elif d <= 1.0:
                px[x, y] = pav[0]

    # Helper masks for the 3D red crescent floor stand and two splayed feet
    def in_crescent_slice(x: float, y: float) -> bool:
        dout = ((x - 23.5) / 19.6) ** 2 + ((y - 21.2) / 17.5) ** 2
        din = ((x - 23.5) / 15.2) ** 2 + ((y - 19.0) / 14.0) ** 2
        if dout <= 1.0 and din > 1.0:
            theta = math.atan2(y - 20.0, x - 23.5)
            # Open top gap between ~10:30 (-2.22 rad) and ~1:30 (-0.92 rad)
            if -2.22 < theta < -0.92:
                pass
            else:
                return True
        # Rounded horn tips at top-left and top-right of the crescent
        if (x - 13.7) ** 2 + (y - 7.1) ** 2 <= 2.0 ** 2:
            return True
        if (x - 33.3) ** 2 + (y - 7.1) ** 2 <= 2.0 ** 2:
            return True
        return False

    def dist_to_seg(px_x: float, px_y: float, ax: float, ay: float, bx: float, by: float) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px_x - ax, px_y - ay
        l2 = vx * vx + vy * vy
        t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
        dx = px_x - (ax + t * vx)
        dy = px_y - (ay + t * vy)
        return math.hypot(dx, (dy) * 1.25)

    feet_top = [[False] * w for _ in range(h)]
    feet_front = [[False] * w for _ in range(h)]

    for y in range(33, 46):
        for x in range(3, 45):
            # Top plane of left & right splayed feet + central saddle block
            d_left_top = dist_to_seg(x, y, 17.5, 36.2, 6.8, 39.8)
            d_right_top = dist_to_seg(x, y, 29.5, 36.2, 40.2, 39.8)
            in_saddle_top = (16 <= x <= 31) and (35 <= y <= 37)
            if d_left_top <= 2.25 or d_right_top <= 2.25 or in_saddle_top:
                feet_top[y][x] = True

    for y in range(35, 46):
        for x in range(3, 45):
            # Vertical front face of feet extruded 3px downward below top plane
            if not feet_top[y][x]:
                if any(y - dy >= 0 and feet_top[y - dy][x] for dy in (1, 2, 3)):
                    # Central arch cutout between the two splayed feet
                    if 19 <= x <= 28 and y >= 40:
                        continue
                    feet_front[y][x] = True

    cresc_front = [[False] * w for _ in range(h)]
    cresc_top = [[False] * w for _ in range(h)]
    for y in range(2, 43):
        for x in range(2, 46):
            if in_crescent_slice(x, y):
                cresc_front[y][x] = True
            elif any(in_crescent_slice(x, y + dy) for dy in (1, 2, 3)):
                cresc_top[y][x] = True

    stand_any = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            stand_any[y][x] = cresc_front[y][x] or cresc_top[y][x] or feet_top[y][x] or feet_front[y][x]

    # Render red stand & splayed feet with material outline red[0]
    for y in range(h):
        for x in range(w):
            if not stand_any[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not stand_any[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = red[0]
                continue

            # Determine plane shading (3/4 top planes brighter than vertical front faces)
            is_top_plane = cresc_top[y][x] or (feet_top[y][x] and not cresc_front[y][x])
            if is_top_plane:
                if x < 21:
                    px[x, y] = red[5] if (x + y) % 5 != 0 else red[4]
                elif x < 29:
                    px[x, y] = red[4]
                else:
                    px[x, y] = red[3] if x > 35 else red[4]
            else:
                # Check if directly bordering a top plane above for crisp 3/4 bevel highlight
                top_above = y > 0 and (cresc_top[y - 1][x] or (feet_top[y - 1][x] and not cresc_front[y - 1][x]))
                if top_above:
                    px[x, y] = red[5] if x < 24 else red[4]
                elif feet_front[y][x] and not cresc_front[y][x]:
                    # Vertical front/side faces of the two splayed feet
                    if y >= 42:
                        px[x, y] = red[1]
                    elif x < 20:
                        px[x, y] = red[3] if x < 12 else red[2]
                    else:
                        px[x, y] = red[2] if x < 36 else red[1]
                else:
                    # Front vertical face of the crescent
                    # Molded seam where crescent meets base saddle
                    if y == 37 and 17 <= x <= 30:
                        px[x, y] = red[1]
                    else:
                        light = (23.5 - x) * 0.55 + (22.0 - y) * 0.65
                        if light > 11:
                            px[x, y] = red[4]
                        elif light > 2:
                            px[x, y] = red[3]
                        elif light > -8:
                            px[x, y] = red[2]
                        else:
                            px[x, y] = red[1]

    # Decorative gold/lacquer highlight caps on the crescent horn tips
    for hx, hy, hi_col in ((13, 6, red[5]), (14, 6, red[5]), (33, 6, red[4])):
        if stand_any[hy][hx]:
            px[hx, hy] = hi_col

    # 2. Broad bronze gong (with 3/4 top turned-back rim above circular front face)
    def in_gong_disc(x: float, y: float) -> bool:
        return ((x - 23.5) / 11.3) ** 2 + ((y - 19.8) / 9.7) ** 2 <= 1.0

    gong_front = [[False] * w for _ in range(h)]
    gong_rim = [[False] * w for _ in range(h)]
    for y in range(6, 33):
        for x in range(10, 38):
            if in_gong_disc(x, y):
                gong_front[y][x] = True
            elif in_gong_disc(x, y + 1) or in_gong_disc(x, y + 2):
                gong_rim[y][x] = True

    gong_any = [[gong_front[y][x] or gong_rim[y][x] for x in range(w)] for y in range(h)]

    random.seed(108)
    hammer_noise = {(x, y): random.choice((-1, 0, 0, 0, 1)) for y in range(h) for x in range(w)}

    for y in range(6, 33):
        for x in range(10, 38):
            if not gong_any[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not gong_any[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = cha[0]
                continue

            if gong_rim[y][x]:
                # 3/4 visible top turned-back bronze flange
                if x < 21:
                    px[x, y] = cha[7] if y == 9 else cha[6]
                elif x < 27:
                    px[x, y] = cha[6]
                else:
                    px[x, y] = cha[5] if x < 31 else cha[4]
            else:
                dx = (x - 23.5) / 11.3
                dy = (y - 19.8) / 9.7
                r = math.hypot(dx, dy)

                # Turned front lip bevel & inner hammered groove
                if gong_rim[y - 1][x]:
                    px[x, y] = cha[6] if x < 25 else cha[5]
                    continue
                if 0.78 <= r <= 0.87:
                    px[x, y] = cha[5] if (dx + dy) < -0.2 else (cha[2] if (dx + dy) < 0.5 else cha[3])
                    continue

                # Directional top-left bronze shading + anisotropic metallic sheen band
                directional = -(dx * 0.65 + dy * 0.65)
                sheen = max(0.0, 1.0 - abs((dx - dy * 0.85) + 0.15) * 3.2) * 1.4
                val = 4.1 + directional * 1.9 + sheen + hammer_noise[(x, y)] * 0.35

                # Cast drop shadow directly below-right of the central convex boss
                boss_shadow_d = ((x - 24.6) / 4.5) ** 2 + ((y - 21.2) / 4.2) ** 2
                if boss_shadow_d <= 1.08:
                    val -= 2.2

                idx = max(1, min(7, int(round(val))))
                px[x, y] = cha[idx]

    # 3. Two short suspension loops hanging gong from upper-inner crescent arms
    left_loop_pts = [
        (14, 7, stl[0]), (15, 7, stl[0]),
        (14, 8, stl[0]), (15, 8, stl[5]), (16, 8, stl[0]),
        (14, 9, stl[0]), (15, 9, stl[4]), (16, 9, stl[2]), (17, 9, stl[0]),
        (15, 10, stl[0]), (16, 10, stl[4]), (17, 10, stl[0]),
        (16, 11, cha[6]), (17, 11, cha[0]),
    ]
    right_loop_pts = [
        (32, 7, stl[0]), (33, 7, stl[0]),
        (31, 8, stl[0]), (32, 8, stl[4]), (33, 8, stl[0]),
        (30, 9, stl[0]), (31, 9, stl[4]), (32, 9, stl[2]), (33, 9, stl[0]),
        (30, 10, stl[0]), (31, 10, stl[3]), (32, 10, stl[0]),
        (30, 11, cha[0]), (31, 11, cha[4]),
    ]
    for lx, ly, lcol in left_loop_pts + right_loop_pts:
        put_safe(px, w, h, lx, ly, lcol)

    # 4. Convex gold boss facing forward in center of gong
    boss_mask = [[False] * w for _ in range(h)]
    for y in range(14, 27):
        for x in range(17, 31):
            if ((x - 23.5) / 4.3) ** 2 + ((y - 20.0) / 4.0) ** 2 <= 1.0:
                boss_mask[y][x] = True

    for y in range(14, 27):
        for x in range(17, 31):
            if not boss_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not boss_mask[ny][nx]:
                    is_border = True
                    break
            nx_s = (x - 23.5) / 4.3
            ny_s = (y - 20.0) / 4.0
            if is_border:
                # Darkest shade of gold ramp on shaded rim, slightly softer gold crease on sunlit rim
                px[x, y] = yel[0] if (nx_s + ny_s) >= -0.15 else yel[1]
            else:
                nz_s = math.sqrt(max(0.0, 1.0 - min(1.0, nx_s * nx_s + ny_s * ny_s)))
                ndotl = (-0.58 * nx_s) + (-0.58 * ny_s) + (0.57 * nz_s)
                if ndotl > 0.86:
                    px[x, y] = yel[5]
                elif ndotl > 0.66:
                    px[x, y] = yel[4]
                elif ndotl > 0.38:
                    px[x, y] = yel[3]
                elif ndotl > 0.10:
                    px[x, y] = yel[2]
                else:
                    px[x, y] = yel[1]

    return img


def draw_sand_garden() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    red = PAL["red"]
    wht = PAL["white"]
    ibu = PAL["ibushi"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow beneath the tray and corner feet
    draw.rectangle([4, 28, 43, 29], fill=pav[0])
    draw.rectangle([3, 29, 11, 30], fill=pav[0])
    draw.rectangle([36, 29, 44, 30], fill=pav[0])
    draw.rectangle([4, 28, 10, 29], fill=ink[0])
    draw.rectangle([37, 28, 43, 29], fill=ink[0])
    draw.rectangle([11, 28, 36, 28], fill=ink[0])

    # 2. Shallow black lacquer tray frame (top borders + lower front body + low bracket feet)
    # Outer lacquer box silhouette
    draw.rectangle([2, 7, 45, 26], fill=kuro[0])
    draw.rectangle([3, 6, 44, 26], fill=kuro[0])
    # Low bracket feet at bottom-left and bottom-right
    draw.rectangle([3, 26, 10, 28], fill=kuro[0])
    draw.rectangle([37, 26, 44, 28], fill=kuro[0])
    draw.rectangle([4, 26, 9, 27], fill=kuro[2])
    draw.rectangle([38, 26, 43, 27], fill=kuro[1])

    # Back top lacquer rim (y=6..7) with specular lacquer sheen
    for x in range(3, 45):
        if x < 16:
            px[x, 6] = kuro[4] if 5 <= x <= 12 else kuro[3]
        elif x < 34:
            px[x, 6] = kuro[2]
        else:
            px[x, 6] = kuro[1]
        px[x, 7] = kuro[1] if x > 24 else kuro[2]

    # Left top lacquer rim (x=2..4, y=7..20)
    for y in range(7, 21):
        px[2, y] = kuro[0]
        px[3, y] = kuro[4] if y < 13 else kuro[3]
        px[4, y] = kuro[1]

    # Right top lacquer rim (x=43..45, y=7..20)
    for y in range(7, 21):
        px[43, y] = kuro[3] if y < 14 else kuro[2]
        px[44, y] = kuro[1] if y > 13 else kuro[2]
        px[45, y] = kuro[0]

    # Glossy black lacquer lower front panel below the red rim (y=24..26)
    for x in range(3, 45):
        px[x, 24] = kuro[3] if x < 19 else (kuro[2] if x < 34 else kuro[1])
        px[x, 25] = kuro[2] if x < 16 else kuro[1]

    # 3. White sand bed (x=5..42, y=8..20) raked into broad concentric grooves around rock
    random.seed(204)
    cx, cy = 18.0, 13.5
    wavelength = 4.9
    for y in range(8, 21):
        for x in range(5, 43):
            dx = x - cx
            dy = (y - cy) * 1.65
            r = math.hypot(dx, dy)

            phase = (r - 5.8) * (2.0 * math.pi / wavelength)
            crest = math.cos(phase)
            # Slope lighting from top-left (-0.65, -0.75)
            radial_slope = math.sin(phase)
            norm_len = max(0.2, math.hypot(dx, y - cy))
            light_align = (dx * -0.65 + (y - cy) * -0.75) / norm_len
            val = 4.15 + crest * 1.35 + radial_slope * light_align * 0.55

            # Subtle sand grain texture
            if random.random() < 0.16:
                val += random.choice((-0.35, 0.35))

            # Tray inner wall ambient shadow along top (y=8) and left (x=5)
            if y == 8:
                val -= 1.25
            if x == 5:
                val -= 0.9

            # Upright rock cast shadow falling to the bottom-right on the sand
            rock_sh = ((x - 22.8) / 4.5) ** 2 + ((y - 14.5) / 2.2) ** 2
            if rock_sh <= 1.0 and x >= 21:
                val -= 2.2 if rock_sh <= 0.55 else 1.3

            idx = max(0, min(6, int(round(val))))
            px[x, y] = wht[idx]

    # 4. Low red rim visible across the front (y=21..23, x=2..45)
    for x in range(2, 46):
        if x in (2, 45):
            px[x, 21] = red[0]
            px[x, 22] = red[0]
            px[x, 23] = red[0]
        else:
            # Sunlit top lip of the low red rim
            if 6 <= x <= 16:
                px[x, 21] = red[5]
            elif x < 31:
                px[x, 21] = red[4]
            else:
                px[x, 21] = red[3]
            # Vertical front face of the low red rim
            if x < 24:
                px[x, 22] = red[3]
            elif x < 38:
                px[x, 22] = red[2]
            else:
                px[x, 22] = red[1]
            # Clean dark red underside border separating red rim from black tray base
            px[x, 23] = red[0]

    # 5. One upright dark rock (3/4 top plateau + craggy vertical facets, protruding above back rim)
    rock_map = [
        "....000....",
        "...05430...",
        "..0454310..",
        ".044432110.",
        ".054332210.",
        ".0332431100",
        "04322321110",
        "04321321110",
        "03321221010",
        "03221211110",
        "03211211010",
        "02212211110",
        ".021211110.",
        "..0000000..",
    ]
    rx0, ry0 = 13, 2
    for ry, row in enumerate(rock_map):
        for rx, ch in enumerate(row):
            if ch != ".":
                px[rx0 + rx, ry0 + ry] = ibu[int(ch)]

    # Raised white sand collar grains banked cleanly against the sunlit base of the rock
    for sx, sy, scol in (
        (13, 14, wht[5]),
        (14, 15, wht[6]),
        (15, 16, wht[6]),
        (16, 16, wht[5]),
        (17, 16, wht[5]),
        (18, 16, wht[4]),
        (21, 16, wht[2]),
    ):
        px[sx, sy] = scol

    return img


def draw_lotus_bud() -> Image.Image:
    w, h = 16, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    pnk = PAL["pink"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # Hand-sculpted 16x32 rose sandstone closed lotus bud:
    # - Pointed crown & upper converging 3/4 petal dome (y=1..10)
    # - Overlapping mid & front petal ridges with central spine highlights (y=7..22)
    # - Broad flat-cut sandstone base with visible 3/4 top shelf (y=20..24) & vertical block face (y=25..29)
    # - Soft opaque contact shadow (y=30)
    lotus_map = [
        "................",
        ".......00.......",
        "......0540......",
        ".....055430.....",
        "....04554320....",
        "...0542543120...",
        "...0442543210...",
        "..054324532120..",
        "..045423431320..",
        ".04543111123210.",
        ".04432154123210.",
        ".04331454312210.",
        ".03314454321210.",
        ".02114454321110.",
        ".04514454321320.",
        ".04421454321310.",
        ".04321454321210.",
        "..043145332120..",
        "..033214532110..",
        "...0321443120...",
        "..002113421100..",
        ".04421133211220.",
        ".04430123103220.",
        ".04443200033320.",
        ".05554443333220.",
        ".04333332222110.",
        ".04334322232110.",
        ".03323322122110.",
        ".03222221112100.",
        ".00000000000000.",
        ".ssSSSSSSSSSSss.",
        "................",
    ]

    if len(lotus_map) != h:
        raise ValueError("Lotus map row count mismatch")

    for y, row in enumerate(lotus_map):
        if len(row) != w:
            raise ValueError(f"Lotus map width mismatch on row {y}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            elif ch == "s":
                px[x, y] = pav[0]
            elif ch == "S":
                px[x, y] = ink[0]
            else:
                px[x, y] = pnk[int(ch)]

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-floor-gong", (48, 48), draw_floor_gong()),
        ("fa-temple-sand-garden", (48, 32), draw_sand_garden()),
        ("fa-temple-lotus-bud", (16, 32), draw_lotus_bud()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()