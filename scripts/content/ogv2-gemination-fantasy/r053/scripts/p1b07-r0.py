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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_outline_4(mask: list[list[bool]], x: int, y: int, w: int, h: int) -> bool:
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_catkin_drumsticks() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft stepped opaque ground contact shadow
    for y in range(25, 31):
        for x in range(5, 28):
            d = ((x - 16.2) / 9.8) ** 2 + ((y - 28.4) / 2.2) ** 2
            if d <= 0.58:
                put(img, x, y, asphalt[0])
            elif d <= 1.0:
                put(img, x, y, pavement[0])

    # 2. Small willow leaf-buds sprouting behind outer fork tips
    left_leaf = [
        (3, 12, foliage[0]), (2, 13, foliage[0]), (3, 13, moss[5]), (4, 13, moss[4]),
        (2, 14, foliage[0]), (3, 14, moss[3]), (4, 14, moss[2]), (3, 15, foliage[0]),
    ]
    right_leaf = [
        (28, 12, foliage[0]), (27, 13, moss[4]), (28, 13, moss[3]), (29, 13, foliage[0]),
        (27, 14, moss[2]), (28, 14, moss[2]), (29, 14, foliage[0]), (28, 15, foliage[0]),
    ]
    for lx, ly, col in left_leaf + right_leaf:
        put(img, lx, ly, col)

    # 3. 3/4 oval willow wood base foot & lower fork stem
    foot_mask = [[False] * w for _ in range(h)]
    for y in range(22, 30):
        for x in range(7, 25):
            d_top = ((x - 15.5) / 7.6) ** 2 + ((y - 26.2) / 2.0) ** 2
            d_bot = ((x - 15.5) / 7.6) ** 2 + ((y - 27.6) / 2.0) ** 2
            in_mid = (7.9 <= x <= 23.1) and (26.2 <= y <= 27.6)
            in_stem = (12.5 <= x <= 18.5) and (22 <= y <= 26)
            if d_top <= 1.0 or d_bot <= 1.0 or in_mid or in_stem:
                foot_mask[y][x] = True

    for y in range(22, 30):
        for x in range(7, 25):
            if not foot_mask[y][x]:
                continue
            if is_outline_4(foot_mask, x, y, w, h):
                put(img, x, y, wood[0])
            else:
                d_top = ((x - 15.5) / 7.2) ** 2 + ((y - 26.1) / 1.7) ** 2
                nx = (x - 15.5) / 7.5
                if y <= 25 and 13 <= x <= 18:
                    idx = 5 if x <= 14 else (4 if x <= 16 else 2)
                    put(img, x, y, wood[idx])
                elif d_top <= 1.0:
                    if nx < -0.25:
                        put(img, x, y, cedar[5])
                    elif nx < 0.25:
                        put(img, x, y, wood[5])
                    else:
                        put(img, x, y, wood[4])
                else:
                    if nx < -0.25:
                        put(img, x, y, wood[4])
                    elif nx < 0.25:
                        put(img, x, y, wood[3])
                    else:
                        put(img, x, y, wood[2])

    # 4. Tall oval catkin drum body (pale felt imbricated catkin scales)
    drum_mask = [[False] * w for _ in range(h)]
    rx_by_y: dict[int, float] = {}
    for y in range(8, 26):
        u = max(0.0, (y - 10.0) / 15.6)
        rx = 8.6 * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 - 0.12 * u)
        rx_by_y[y] = max(1.8, rx)
        for x in range(w):
            if abs(x - 15.5) <= rx_by_y[y]:
                drum_mask[y][x] = True

    felt_ramp = [cream[1], cream[2], cream[3], cream[4], cream[5], cream[6]]
    for y in range(8, 26):
        rx = rx_by_y[y]
        for x in range(w):
            if not drum_mask[y][x]:
                continue
            if is_outline_4(drum_mask, x, y, w, h) and y >= 10:
                put(img, x, y, cream[0])
                continue
            nx = (x - 15.5) / max(1.0, rx)
            vy = (y - 9.0) / 16.0
            lum = 0.64 - 0.38 * nx - 0.16 * vy - 0.14 * (nx * nx)

            # Catkin bract imbricated tuft texture
            row = (y - 10) // 3
            ry_loc = (y - 10) % 3
            sx = (x + (row % 2) * 2) % 4
            if ry_loc == 2 and sx in (1, 2):
                lum -= 0.16
            elif ry_loc == 1 and sx in (0, 3):
                lum -= 0.12
            elif ry_loc == 0 and sx in (1, 2):
                lum += 0.10

            if y == 11:
                lum -= 0.16

            idx = int(round(lum * (len(felt_ramp) - 1)))
            idx = max(0, min(len(felt_ramp) - 1, idx))
            put(img, x, y, felt_ramp[idx])

    # 5. Willow wood fork arms cradling left, right, and bottom of the drum
    branch_mask = [[False] * w for _ in range(h)]
    branch_side = [[0] * w for _ in range(h)]
    left_pts = [(14.5, 24.5), (10.2, 22.8), (7.2, 19.2), (5.8, 15.0), (5.5, 11.2)]
    right_pts = [(16.5, 24.5), (20.8, 22.8), (23.8, 19.2), (25.2, 15.0), (25.5, 11.2)]

    for side_sign, pts in ((-1, left_pts), (1, right_pts)):
        for seg in range(len(pts) - 1):
            x0, y0 = pts[seg]
            x1, y1 = pts[seg + 1]
            for step in range(24):
                t = step / 23.0
                px = x0 + (x1 - x0) * t
                py = y0 + (y1 - y0) * t
                rad = 1.55 - 0.25 * ((seg + t) / 4.0)
                for yy in range(int(py - 3), int(py + 4)):
                    for xx in range(int(px - 3), int(px + 4)):
                        if 0 <= xx < w and 0 <= yy < h:
                            if (xx - px) ** 2 + (yy - py) ** 2 <= rad * rad:
                                # Keep upper fork hugging outer flank without covering central catkin
                                if yy < 21 and 8 < xx < 23:
                                    continue
                                branch_mask[yy][xx] = True
                                branch_side[yy][xx] = side_sign

    # Small front cradle notch at base of fork
    for yy in range(23, 26):
        for xx in range(14, 18):
            branch_mask[yy][xx] = True

    for y in range(10, 27):
        for x in range(3, 29):
            if not branch_mask[y][x]:
                continue
            if is_outline_4(branch_mask, x, y, w, h):
                put(img, x, y, wood[0])
            else:
                # Top-left bark highlight along each branch tube
                up_empty = not branch_mask[y - 1][x] or is_outline_4(branch_mask, x, y - 1, w, h)
                left_empty = not branch_mask[y][x - 1] or is_outline_4(branch_mask, x - 1, y, w, h)
                if up_empty or (left_empty and x < 18):
                    put(img, x, y, cedar[5] if x < 20 else wood[5])
                elif x < 16:
                    put(img, x, y, wood[4])
                else:
                    put(img, x, y, wood[3] if y < 22 else wood[2])

    # 6. Flat silver hide drumhead (3/4 top plane, ~38% of drum height)
    head_mask = [[False] * w for _ in range(h)]
    for y in range(3, 13):
        for x in range(6, 26):
            d_rim = ((x - 15.5) / 8.8) ** 2 + ((y - 7.2) / 4.0) ** 2
            # Small hide lacing tabs along front lower rim
            is_tab = (y == 11 and x in (11, 14, 17, 20)) or (y == 10 and x in (8, 23))
            if d_rim <= 1.0 or is_tab:
                head_mask[y][x] = True

    for y in range(3, 13):
        for x in range(6, 26):
            if not head_mask[y][x]:
                continue
            if is_outline_4(head_mask, x, y, w, h):
                put(img, x, y, steel[0] if (x + y) > 18 else steel[1])
                continue

            d_inner = ((x - 15.5) / 7.5) ** 2 + ((y - 6.7) / 2.9) ** 2
            if d_inner <= 1.0:
                g = ((x - 15.5) / 7.5) * 0.55 + ((y - 6.7) / 2.9) * 0.45
                if 0.72 < d_inner <= 1.0:
                    col = coolwhite[2] if g < 0.1 else steel[4]
                elif g < -0.35:
                    col = coolwhite[5]
                elif g < -0.02:
                    col = coolwhite[4]
                elif g < 0.32:
                    col = coolwhite[3]
                elif g < 0.62:
                    col = steel[5]
                else:
                    col = steel[4]
                put(img, x, y, col)
            else:
                # Stretched silver hide collar & lacing pins
                nx = (x - 15.5) / 8.5
                if x in (11, 14, 17, 20) and y >= 10:
                    put(img, x, y, coolwhite[4] if x < 18 else steel[5])
                elif nx < -0.3:
                    put(img, x, y, steel[5])
                elif nx < 0.25:
                    put(img, x, y, steel[4])
                else:
                    put(img, x, y, steel[2])

    # 7. Pair of catkin-tipped willow drumsticks resting across right side of drumhead
    sticks = [
        ((13, 7), (27, 3)),
        ((15, 9), (29, 6)),
    ]
    for (sx0, sy0), (sx1, sy1) in sticks:
        steps = max(abs(sx1 - sx0), abs(sy1 - sy0))
        pts = [
            (int(round(sx0 + (sx1 - sx0) * i / steps)), int(round(sy0 + (sy1 - sy0) * i / steps)))
            for i in range(steps + 1)
        ]
        # Cast 1px contact shadow onto silver drumhead, or outline outside drumhead
        for px, py in pts:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + dx, py + dy
                if 0 <= nx < w and 0 <= ny < h:
                    if img.getpixel((nx, ny))[3] == 0:
                        put(img, nx, ny, wood[0])
                    elif dx == 0 and dy == 1 and head_mask[ny][nx] and not is_outline_4(head_mask, nx, ny, w, h):
                        put(img, nx, ny, steel[3])

        for i, (px, py) in enumerate(pts):
            if i <= 2:
                # Pale felt catkin-bud drumstick tip
                put(img, px, py, white[6] if i == 1 else cream[5])
                if head_mask[py - 1][px]:
                    put(img, px, py - 1, cream[6])
            else:
                put(img, px, py, cedar[5] if i < steps - 2 else cedar[4])

    # Crisp dark outline accent on beater heads so they pop on the silver hide
    draw.point([(12, 7), (14, 9)], fill=cream[1])
    return img


def draw_fiddlehead_towel_ring() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    white = PAL["white"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under oval foot
    for y in range(39, 47):
        for x in range(4, 29):
            d = ((x - 16.0) / 11.4) ** 2 + ((y - 43.0) / 3.3) ** 2
            if d <= 0.62:
                put(img, x, y, asphalt[0])
            elif d <= 1.0:
                put(img, x, y, pavement[0])

    # 2. Carved green 3/4 oval foot + short connecting fern stalk neck
    base_mask = [[False] * w for _ in range(h)]
    for y in range(28, 46):
        for x in range(4, 28):
            d_top = ((x - 15.5) / 10.5) ** 2 + ((y - 39.2) / 3.5) ** 2
            d_bot = ((x - 15.5) / 10.5) ** 2 + ((y - 41.6) / 3.5) ** 2
            in_wall = (5.0 <= x <= 26.0) and (39.2 <= y <= 41.6)
            in_neck = (12.5 <= x <= 18.5) and (28 <= y <= 38)
            if d_top <= 1.0 or d_bot <= 1.0 or in_wall or in_neck:
                base_mask[y][x] = True

    for y in range(28, 46):
        for x in range(4, 28):
            if not base_mask[y][x]:
                continue
            if is_outline_4(base_mask, x, y, w, h):
                put(img, x, y, foliage[0])
                continue

            if y < 36:
                # Neck stalk
                put(img, x, y, foliage[4] if x < 15 else (foliage[3] if x < 17 else foliage[2]))
                continue

            d_top = ((x - 15.5) / 10.0) ** 2 + ((y - 39.1) / 3.1) ** 2
            nx = (x - 15.5) / 10.2
            ny = (y - 39.1) / 3.2
            if d_top <= 1.0:
                # 3/4 oval foot top plane with carved radial leaf veins
                angle_rib = int(round(math.atan2(ny, nx) * 5.0)) % 2 == 0
                lum = 0.65 - 0.35 * nx - 0.18 * ny + (0.06 if angle_rib else -0.04)
                if d_top > 0.72 and (nx + ny) < -0.15:
                    col = foliage[6]
                elif lum > 0.72:
                    col = foliage[5]
                elif lum > 0.48:
                    col = foliage[4]
                else:
                    col = foliage[3]
                put(img, x, y, col)
            else:
                # Front carved edge of the oval foot
                flute = (x % 3 == 0)
                if nx < -0.35:
                    col = foliage[3] if flute else foliage[4]
                elif nx < 0.25:
                    col = foliage[2] if flute else foliage[3]
                else:
                    col = foliage[1] if flute else foliage[2]
                put(img, x, y, col)

    # 3. Broad upright carved green fern loop + spiral fiddlehead coil
    fern_mask = [[False] * w for _ in range(h)]
    spiral_groove = [[False] * w for _ in range(h)]

    for y in range(2, 31):
        for x in range(2, 30):
            d_out = ((x - 15.5) / 11.6) ** 2 + ((y - 16.2) / 13.4) ** 2
            d_in = ((x - 15.5) / 6.8) ** 2 + ((y - 17.0) / 8.5) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                fern_mask[y][x] = True

    # Carved fern leaflet pinnae hugging the outer curve
    pinnae = [
        (3, 11), (3, 12), (4, 10), (3, 16), (3, 17), (3, 21), (3, 22), (5, 6), (6, 5),
        (28, 11), (28, 12), (27, 10), (28, 16), (28, 17), (28, 21), (28, 22), (26, 6), (25, 5),
    ]
    for px, py in pinnae:
        fern_mask[py][px] = True

    # Spiral fiddlehead curling inward inside upper-right of the loop
    cx_s, cy_s = 17.4, 13.0
    for step in range(180):
        u = step / 179.0
        theta = -0.60 * math.pi + u * (2.45 * math.pi)
        rad = 5.3 * (1.0 - 0.84 * u)
        sx = cx_s + rad * math.cos(theta)
        sy = cy_s + rad * math.sin(theta)
        brush = 1.45 if u < 0.86 else 1.75
        for yy in range(int(sy - 3), int(sy + 4)):
            for xx in range(int(sx - 3), int(sx + 4)):
                if 0 <= xx < w and 0 <= yy < h:
                    if (xx - sx) ** 2 + (yy - sy) ** 2 <= brush * brush:
                        fern_mask[yy][xx] = True

    # Mark crisp 1px dark groove separating spiral turns so the coil reads at 1x
    for step in range(25, 145):
        u = step / 179.0
        theta = -0.60 * math.pi + u * (2.45 * math.pi)
        rad_g = 5.3 * (1.0 - 0.84 * u) - 1.55
        if rad_g > 0.7:
            gx = int(round(cx_s + rad_g * math.cos(theta)))
            gy = int(round(cy_s + rad_g * math.sin(theta)))
            if 13 <= gx <= 21 and 9 <= gy <= 16:
                spiral_groove[gy][gx] = True

    for y in range(2, 31):
        for x in range(2, 30):
            if not fern_mask[y][x]:
                continue
            # Seamless blend into neck at bottom center
            on_edge = is_outline_4(fern_mask, x, y, w, h)
            if on_edge and not (y >= 28 and 13 <= x <= 18):
                put(img, x, y, foliage[0])
                continue
            if spiral_groove[y][x]:
                put(img, x, y, foliage[1])
                continue

            # Determine 3/4 top plane vs front carved face
            top_dist = 0
            while top_dist < 4 and y - top_dist - 1 >= 0 and fern_mask[y - top_dist - 1][x]:
                top_dist += 1
            bot_dist = 0
            while bot_dist < 4 and y + bot_dist + 1 < h and fern_mask[y + bot_dist + 1][x]:
                bot_dist += 1

            nx = (x - 15.5) / 12.0
            rib = ((x + y) % 4 == 0)
            if top_dist <= 1 and y <= 27:
                # Upward-facing 3/4 top plane of the carved fern arch/spiral
                if nx < -0.15:
                    col = foliage[6] if not rib else foliage[5]
                elif nx < 0.35:
                    col = foliage[5] if not rib else midori[5]
                else:
                    col = foliage[4]
            elif bot_dist <= 1 and y < 22:
                # Shadowed inner/lower underside bevel
                col = foliage[2] if nx < 0.1 else foliage[1]
            else:
                # Front carved face with leaf ribbing
                if nx < -0.2:
                    col = foliage[5] if rib else foliage[4]
                elif nx < 0.25:
                    col = foliage[4] if rib else foliage[3]
                else:
                    col = foliage[3] if rib else foliage[2]
            put(img, x, y, col)

    # 4. Ivory towel folded through the lower curve of the fern loop
    # Subtle contact shadow from hanging towel onto green oval foot
    for x in range(11, 22):
        if base_mask[39][x]:
            put(img, x, 39, foliage[1])
        if base_mask[40][x] and x >= 13:
            put(img, x, 40, foliage[2])

    # Back folded towel layer peeking slightly below and right
    for y in range(36, 40):
        for x in range(11, 22):
            if y == 39 and (x == 11 or x == 21):
                continue
            if x == 11 or x == 21 or y == 39:
                put(img, x, y, cream[0])
            else:
                put(img, x, y, cream[2] if x < 17 else cream[1])

    # Main folded ivory towel (3/4 top loop bolster at y=21..25 + front drape y=25..38)
    towel_mask = [[False] * w for _ in range(h)]
    for y in range(21, 39):
        for x in range(9, 22):
            if y == 21 and not (12 <= x <= 19):
                continue
            if y == 22 and not (11 <= x <= 20):
                continue
            if 23 <= y <= 29 and not (10 <= x <= 21):
                continue
            if y == 38 and x in (9, 14, 18, 21):
                # Soft pleated cloth hem wave
                continue
            towel_mask[y][x] = True

    for y in range(21, 39):
        for x in range(9, 22):
            if not towel_mask[y][x]:
                continue
            if is_outline_4(towel_mask, x, y, w, h):
                put(img, x, y, cream[0])
                continue

            if y <= 25:
                # 3/4 top folded bolster passing through the ring
                if y <= 23:
                    col = white[6] if x <= 15 else (cream[6] if x <= 18 else cream[5])
                else:
                    if x in (11, 20) and y == 25:
                        # Crease tuck where cloth bends over the green ring
                        col = cream[2]
                    elif x <= 15:
                        col = cream[6]
                    elif x <= 18:
                        col = cream[5]
                    else:
                        col = cream[4]
                put(img, x, y, col)
            else:
                # Front draped cloth pleats + elven woven border near hem
                if x <= 12:
                    pleat = 2
                elif x == 13:
                    pleat = 0
                elif x <= 16:
                    pleat = 1
                elif x == 17:
                    pleat = -1
                elif x == 18:
                    pleat = 0
                else:
                    pleat = -1

                if y == 35:
                    # Delicate woven golden-ivory border stripe
                    put(img, x, y, straw[4] if pleat >= 1 else straw[3])
                elif y == 26:
                    put(img, x, y, cream[5] if x <= 16 else cream[4])
                else:
                    if pleat == 2:
                        col = white[6] if y < 32 else cream[6]
                    elif pleat == 1:
                        col = cream[5]
                    elif pleat == 0:
                        col = cream[4]
                    else:
                        col = cream[3] if x < 19 else cream[2]
                    put(img, x, y, col)

    return img


def draw_chestnut_clothes_press() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cream = PAL["cream"]
    white = PAL["white"]
    cha = PAL["cha"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow
    for x in range(4, 29):
        put(img, x, 15, asphalt[0] if 7 <= x <= 25 else pavement[0])
    put(img, 28, 14, pavement[0])
    put(img, 29, 14, pavement[0])

    # Helper to draw one folded cream linen tier with 3/4 top plane & front edge
    def draw_linen_tier(x0: int, x1: int, y_top: int, y_bot: int, sag_center: bool) -> None:
        mask = [[False] * w for _ in range(h)]
        for x in range(x0, x1 + 1):
            sag = 1 if (sag_center and 11 <= x <= 20) else 0
            yt = y_top + (1 if (x in (x0, x1)) else 0)
            yb = min(h - 2, y_bot + sag - (1 if (x in (x0, x1)) else 0))
            for y in range(yt, yb + 1):
                mask[y][x] = True

        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                sag = 1 if (sag_center and 11 <= x <= 20) else 0
                if is_outline_4(mask, x, y, w, h):
                    # Slightly softer crease tone on inner top horizon
                    if y == y_top and (x0 + 2) <= x <= (x1 - 2):
                        put(img, x, y, cream[1] if x < 18 else cream[0])
                    else:
                        put(img, x, y, cream[0])
                    continue

                nx = (x - 15.5) / 14.0
                if y <= y_top + 2 + sag and y < y_bot + sag - 1:
                    # 3/4 visible top surface of the stepped cloth fold
                    if nx < -0.25:
                        col = white[6] if y == y_top + 1 else cream[6]
                    elif nx < 0.25:
                        col = cream[5]
                    else:
                        col = cream[4]
                else:
                    # Rounded folded front/stepped thickness
                    fold_notch = x in (x0 + 4, x1 - 4)
                    if fold_notch:
                        col = cream[2] if nx < 0.2 else cream[1]
                    elif nx < -0.25:
                        col = cream[5]
                    elif nx < 0.25:
                        col = cream[4] if y < y_bot + sag - 1 else cream[3]
                    else:
                        col = cream[3] if y < y_bot + sag - 1 else cream[2]
                put(img, x, y, col)

    # 2. Three stepped folded cream linen layers compressed in the center
    draw_linen_tier(2, 29, 9, 14, sag_center=False)
    draw_linen_tier(4, 27, 7, 12, sag_center=True)
    draw_linen_tier(6, 25, 5, 10, sag_center=True)

    # Compression crease & cast shadow on top cloth right around the heavy stone
    for y in range(7, 11):
        for x in range(8, 25):
            d_shadow = ((x - 16.3) / 7.8) ** 2 + ((y - 8.7) / 2.1) ** 2
            if d_shadow <= 1.0 and img.getpixel((x, y))[3] == 255:
                cur = img.getpixel((x, y))
                if cur != cream[0]:
                    put(img, x, y, cream[1] if x >= 18 else cream[2])

    # 3. Polished chestnut-shaped stone rising to a pointed brown crown (y=1..10)
    stone_spans = {
        1: (15, 16),   # Pointed brown crown apex rising well above y=5 cloth
        2: (14, 17),
        3: (12, 19),
        4: (10, 21),
        5: (9, 22),
        6: (9, 22),
        7: (9, 22),
        8: (9, 22),
        9: (10, 21),
        10: (12, 19),  # Heavy rounded base pressing into top cloth dimple
    }
    stone_mask = [[False] * w for _ in range(h)]
    for y, (sx0, sx1) in stone_spans.items():
        for x in range(sx0, sx1 + 1):
            stone_mask[y][x] = True

    for y, (sx0, sx1) in stone_spans.items():
        for x in range(sx0, sx1 + 1):
            if is_outline_4(stone_mask, x, y, w, h):
                # Top-left lit outline uses cha[1], shadowed right/bottom uses cha[0]
                if y <= 6 and x <= 15 and y != 10:
                    put(img, x, y, cha[1])
                else:
                    put(img, x, y, cha[0])
                continue

            nx = (x - 15.5) / 6.5
            ny = (y - 5.8) / 4.5
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.7 + ny * ny * 0.7)))
            # Top-left directional light
            dot = -0.58 * nx - 0.58 * ny + 0.57 * nz

            # Subtle curved longitudinal chestnut striations
            rib = int(round((x - 15.5) * (1.0 + 0.08 * (10 - y)))) % 3 == 0
            if rib:
                dot += 0.05

            if y == 9:
                # Lighter chestnut basal hilum band + warm bounce light from cream linen
                col = cha[6] if nx < -0.2 else (cha[5] if nx < 0.25 else cha[4])
            elif dot > 0.72:
                col = cha[7]
            elif dot > 0.52:
                col = cha[6]
            elif dot > 0.32:
                col = cha[5]
            elif dot > 0.12:
                col = cha[4]
            elif dot > -0.08:
                col = cha[3]
            else:
                col = cha[2] if y < 8 else cha[1]

            put(img, x, y, col)

    # Crisp mirror-polished specular highlight on upper-left dome + warm crown glint
    put(img, 12, 4, cream[6])
    put(img, 13, 4, cream[6])
    put(img, 11, 5, cream[6])
    put(img, 15, 2, cha[6])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-catkin-drumsticks", (32, 32), draw_catkin_drumsticks()),
        ("fa-elven-fiddlehead-towel-ring", (32, 48), draw_fiddlehead_towel_ring()),
        ("fa-elven-chestnut-clothes-press", (32, 16), draw_chestnut_clothes_press()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()