import math
import os
import random
import sys
from pathlib import Path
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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_border_4(mask: list[list[bool]], x: int, y: int, w: int, h: int) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    outer = PAL["pavement"][0]
    inner = PAL["ink"][0]
    for y in range(img.height):
        for x in range(img.width):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.65:
                put(img, x, y, inner)
            elif d <= 1.0:
                put(img, x, y, outer)


def draw_lily_pad_wheelbarrow() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    draw_shadow_ellipse(img, 8.0, 28.0, 5.2, 1.7)
    draw_shadow_ellipse(img, 26.0, 28.2, 11.2, 2.0)

    # 2. Far frame beam & back handle (upper handle on right, behind tray & wheel)
    for x in range(8, 15):
        put(img, x, 16, wood[0])
        put(img, x, 17, wood[3])
        put(img, x, 18, wood[2])
        put(img, x, 19, wood[0])

    far_handle_steps = [
        (33, 37, 10),
        (38, 41, 9),
        (42, 44, 8),
    ]
    for x0, x1, y_top in far_handle_steps:
        for x in range(x0, x1 + 1):
            put(img, x, y_top, wood[0])
            put(img, x, y_top + 1, cedar[5] if x >= 41 else cedar[4])
            put(img, x, y_top + 2, wood[4] if x >= 41 else wood[3])
            put(img, x, y_top + 3, wood[0])
    put(img, 45, 9, wood[0])
    put(img, 45, 10, wood[0])

    # 3. Far rear support leg (behind near support leg)
    for y in range(21, 28):
        put(img, 28, y, wood[0])
        put(img, 29, y, wood[2])
        put(img, 30, y, wood[0])
    put(img, 29, 27, wood[0])

    # 4. Plain solid wooden front wheel (left side, warm brown wood, no holes)
    # 3D side tread thickness shifted 1px right
    side_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot((x - 8.2) / 5.0, (y - 21.5) / 6.3) <= 1.0:
                side_mask[y][x] = True
    for y in range(h):
        for x in range(w):
            if side_mask[y][x]:
                if is_border_4(side_mask, x, y, w, h):
                    put(img, x, y, wood[0])
                else:
                    put(img, x, y, wood[2] if y < 22 else wood[1])

    # Front face of wooden wheel
    wheel_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot((x - 7.0) / 5.0, (y - 21.5) / 6.3) <= 1.0:
                wheel_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not wheel_mask[y][x]:
                continue
            if is_border_4(wheel_mask, x, y, w, h):
                put(img, x, y, wood[0])
                continue
            d = math.hypot((x - 7.0) / 5.0, (y - 21.5) / 6.3)
            lit = (x - 7.0) + (y - 21.5)
            if d >= 0.62:
                # Solid wooden tire rim
                if lit < -2.0:
                    put(img, x, y, cedar[5])
                elif lit < 1.5:
                    put(img, x, y, cedar[4])
                else:
                    put(img, x, y, wood[3])
            elif d >= 0.50:
                # Subtle carpenter seam ring between wooden rim and solid plank disk
                put(img, x, y, wood[2] if lit < 1.0 else wood[1])
            elif d >= 0.24:
                # Solid fitted wood planks (no cutouts)
                if y == 21 or x == 7:
                    put(img, x, y, wood[3] if lit < 0 else wood[2])
                elif lit < -1.0:
                    put(img, x, y, cedar[3])
                elif lit < 2.0:
                    put(img, x, y, wood[4])
                else:
                    put(img, x, y, wood[3])
            else:
                # Small metal/wood axle hub pin
                put(img, x, y, steel[4] if lit <= 0 else steel[2])

    put(img, 6, 21, steel[5])
    put(img, 7, 21, steel[3])
    put(img, 7, 22, steel[1])

    # 5. Wooden wheelbarrow tray (flared planked tub)
    tub_mask = [[False] * w for _ in range(h)]
    for y in range(11, 24):
        t = (y - 11) / 12.0
        x_left = 11.2 + 3.2 * t
        x_right = 36.8 - 2.6 * t
        for x in range(w):
            y_bot = 22.4 + 0.7 * math.sin(math.pi * max(0.0, min(1.0, (x - 14.0) / 20.0)))
            if x_left <= x <= x_right and y <= y_bot:
                tub_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not tub_mask[y][x]:
                continue
            if is_border_4(tub_mask, x, y, w, h):
                put(img, x, y, wood[0])
                continue
            # Plank shading with top-left light
            if x < 17:
                col = cedar[4] if y < 18 else cedar[3]
            elif x < 28:
                col = wood[5] if y < 17 else (wood[4] if y < 20 else wood[3])
            else:
                col = wood[3] if y < 18 else wood[2]
            # Horizontal & vertical plank seams
            if y == 18:
                col = wood[2] if x < 28 else wood[1]
            elif x in (18, 24, 30) and y > 14:
                col = wood[2] if x < 25 else wood[1]
            put(img, x, y, col)

    # 6. Near wooden support V-leg under rear of tray
    # Vertical post
    for y in range(22, 29):
        put(img, 32, y, wood[0])
        put(img, 33, y, cedar[3] if y < 26 else wood[4])
        put(img, 34, y, wood[3] if y < 26 else wood[2])
        put(img, 35, y, wood[0])
    for x in range(32, 36):
        put(img, x, 28, wood[0])
    # Angled diagonal front brace
    brace_pts = [(26, 23), (27, 24), (28, 25), (29, 25), (30, 26), (31, 27), (32, 27)]
    for bx, by in brace_pts:
        put(img, bx, by - 1, wood[0])
        put(img, bx, by, wood[4])
        put(img, bx, by + 1, wood[0])

    # 7. Near continuous frame shaft (from front wheel hub along bottom chine to near handle)
    near_beam = [
        (8, 13, 20),
        (14, 29, 21),
        (30, 32, 20),
        (33, 34, 19),
        (35, 38, 18),
        (39, 42, 17),
        (43, 45, 16),
    ]
    for x0, x1, y_top in near_beam:
        for x in range(x0, x1 + 1):
            put(img, x, y_top, wood[0])
            put(img, x, y_top + 1, cedar[5] if x >= 42 or x < 14 else cedar[4])
            put(img, x, y_top + 2, wood[4] if x >= 42 else wood[3])
            put(img, x, y_top + 3, wood[0])
    put(img, 46, 17, wood[0])
    put(img, 46, 18, wood[0])
    # Axle bolt head on near beam at wheel center
    put(img, 7, 21, steel[4])
    put(img, 8, 21, cedar[5])

    # 8. Wooden tray upper rim (visible beneath the lily pad's V-notch)
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot((x - 24.5) / 13.5, (y - 11.2) / 6.3) <= 1.0:
                rim_mask[y][x] = True
    for y in range(h):
        for x in range(w):
            if rim_mask[y][x]:
                if is_border_4(rim_mask, x, y, w, h):
                    put(img, x, y, wood[0])
                else:
                    put(img, x, y, cedar[4] if x < 24 else cedar[3])

    # 9. Big green notched lily pad lining the tray
    pad_mask = [[False] * w for _ in range(h)]
    pcx, pcy, prx, pry = 24.5, 10.5, 14.2, 6.8
    for y in range(h):
        for x in range(w):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Classic triangular V-notch on front-left rim exposing wooden tray lip
            in_notch = abs(ang - 2.32) < 0.23 and r > 0.54
            wobble = 1.0 + 0.025 * math.sin(6.0 * ang)
            if r <= wobble and not in_notch:
                pad_mask[y][x] = True

    vein_angles = [-2.7, -1.9, -1.1, -0.35, 0.45, 1.25, 2.95]
    for y in range(h):
        for x in range(w):
            if not pad_mask[y][x]:
                continue
            if is_border_4(pad_mask, x, y, w, h):
                put(img, x, y, foliage[0])
                continue
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            is_vein = any(abs(((ang - va + math.pi) % (2 * math.pi)) - math.pi) < 0.08 for va in vein_angles)

            if r >= 0.74:
                # Upcurled outer leaf margin draping over tray edge (convex lighting)
                if dx + dy < -0.35:
                    col = foliage[6]
                elif dx + dy < 0.45:
                    col = foliage[5]
                else:
                    col = foliage[4]
                if is_vein and r < 0.90:
                    col = foliage[6] if dx + dy < 0.2 else foliage[5]
            else:
                # Concave inner basin holding water
                if dx + dy < -0.15:
                    col = foliage[2] if not is_vein else foliage[4]
                elif dx + dy < 0.35:
                    col = foliage[3] if not is_vein else foliage[5]
                else:
                    col = green[3] if not is_vein else foliage[5]
            put(img, x, y, col)

    # 10. Clear pond water pooled inside the lily pad basin
    wcx, wcy, wrx, wry = 25.2, 10.7, 7.8, 3.6
    for y in range(h):
        for x in range(w):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            rw = math.hypot(dx, dy)
            if rw <= 1.0 and pad_mask[y][x]:
                if rw >= 0.82:
                    put(img, x, y, teal[1] if dx + dy < 0 else teal[2])
                elif dx + dy < -0.25:
                    put(img, x, y, glass[3])
                elif dy > 0.25:
                    put(img, x, y, glass[5])
                else:
                    put(img, x, y, glass[4])

    # Crisp water surface sparkles & ripples around the lotus
    for rx_p, ry_p, rcol in [
        (19, 10, glass[5]),
        (20, 10, glass[6]),
        (19, 12, glass[5]),
        (30, 10, glass[6]),
        (31, 10, glass[5]),
        (29, 12, glass[6]),
        (23, 13, glass[6]),
        (24, 13, glass[5]),
        (26, 13, glass[5]),
        (27, 13, glass[6]),
    ]:
        put(img, rx_p, ry_p, rcol)

    # 11. Pink lotus flower floating in the water (9x7 crisp multi-petal sprite)
    lotus_rows = {
        5: {23: pink[1], 25: pink[1], 27: pink[1]},
        6: {
            22: pink[1],
            23: pink[5],
            24: pink[2],
            25: pink[5],
            26: pink[2],
            27: pink[4],
            28: pink[1],
        },
        7: {
            21: pink[1],
            22: pink[5],
            23: pink[4],
            24: pink[3],
            25: pink[5],
            26: pink[3],
            27: pink[3],
            28: pink[4],
            29: pink[1],
        },
        8: {
            21: pink[1],
            22: pink[4],
            23: pink[5],
            24: yellow[5],
            25: yellow[4],
            26: yellow[3],
            27: pink[4],
            28: pink[3],
            29: pink[0],
        },
        9: {
            21: pink[0],
            22: pink[3],
            23: pink[4],
            24: pink[5],
            25: yellow[4],
            26: pink[4],
            27: pink[3],
            28: pink[2],
            29: pink[0],
        },
        10: {
            22: pink[0],
            23: pink[3],
            24: pink[4],
            25: pink[4],
            26: pink[3],
            27: pink[2],
            28: pink[0],
        },
        11: {
            23: pink[0],
            24: pink[1],
            25: pink[2],
            26: pink[1],
            27: pink[0],
        },
    }
    for ly, row in lotus_rows.items():
        for lx, lcol in row.items():
            put(img, lx, ly, lcol)

    return img


def draw_birch_cake_carrier() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    white = PAL["white"]
    stone = PAL["stone"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    foliage = PAL["foliage"]

    cx = 15.5
    rx = 11.5

    # 1. Soft opaque contact shadow under the round carrier
    draw_shadow_ellipse(img, 15.5, 28.2, 11.5, 2.2)

    # 2. Round birch-bark cylinder body (x=4..27, plus slid-open curved door at x=24..28)
    body_mask = [[False] * w for _ in range(h)]
    for x in range(4, 29):
        if x <= 27:
            nx = (x - cx) / rx
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(9.8 - 0.5 * arc))
            y_bot = int(round(25.5 + 3.3 * arc))
            for y in range(y_top, y_bot + 1):
                body_mask[y][x] = True
        elif x == 28:
            # Slid-aside curved birch door overlapping the right exterior wall
            for y in range(13, 25):
                body_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not body_mask[y][x]:
                continue
            if is_border_4(body_mask, x, y, w, h):
                # Material-matched dark outline (cedar[0] at base hoop, white[0]/stone[1] on birch)
                put(img, x, y, wood[0] if y >= 26 else stone[1])
                continue

            nx = min(1.0, max(-1.0, (x - cx) / rx))
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_bot = int(round(25.5 + 3.3 * arc))

            # Bottom stitched bentwood base hoop
            if y >= y_bot - 2:
                if (x - 6) % 5 == 0 and y == y_bot - 1:
                    put(img, x, y, wood[1])
                elif x < 12:
                    put(img, x, y, cedar[5] if y == y_bot - 2 else cedar[4])
                elif x < 20:
                    put(img, x, y, cedar[4] if y == y_bot - 2 else cedar[3])
                else:
                    put(img, x, y, cedar[2] if y == y_bot - 2 else cedar[1])
            else:
                # White birch bark exterior walls (left wall & right wall + slid door)
                if x < 9:
                    col = white[6] if x <= 6 else white[5]
                elif x < 23:
                    col = white[4]
                elif x == 24:
                    # Vertical seam of the slid-back curved door
                    col = stone[2]
                elif x <= 26:
                    col = white[3]
                else:
                    col = white[2]
                put(img, x, y, col)

    # Birch-bark horizontal lenticel dashes on left wall and slid-aside right door
    for lx, ly, lcol in [
        (5, 16, stone[2]),
        (6, 16, stone[3]),
        (6, 21, stone[1]),
        (7, 21, stone[2]),
        (25, 17, white[0]),
        (26, 17, stone[2]),
        (25, 22, stone[1]),
        (26, 22, white[0]),
    ]:
        put(img, lx, ly, lcol)

    # 3. Wide open front cutaway revealing dark interior cavity (x=9..22)
    for x in range(9, 23):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_floor = int(round(25.5 + 3.3 * arc)) - 3
        for y in range(13, y_floor + 1):
            if y == y_floor:
                # Interior wooden cake base plate
                put(img, x, y, cedar[4] if x < 15 else (cedar[3] if x < 19 else cedar[2]))
            elif x in (9, 22) or y <= 15:
                put(img, x, y, darkwood[0])
            else:
                put(img, x, y, darkwood[1])

    # Crisp vertical birch doorway edges framing the opening
    for y in range(13, 25):
        put(img, 8, y, stone[1])
        put(img, 23, y, stone[0])

    # 4. Layered berry cake inside the open box (x=11..20, y=16..24)
    # Dark silhouette separation around cake sides inside cavity
    for y in range(19, 25):
        put(img, 10, y, darkwood[0])
        put(img, 21, y, darkwood[0])

    # Cake top plane (creamy white frosting in 3/4 view, y=18..19)
    for x in range(12, 20):
        put(img, x, 18, white[6] if x < 16 else cream[5])
    for x in range(11, 21):
        if x < 15:
            put(img, x, 19, white[6])
        elif x < 19:
            put(img, x, 19, cream[6])
        else:
            put(img, x, 19, cream[4])

    # Upper golden sponge layer (y=20..21) with tiny cream frosting drips
    for y in (20, 21):
        for x in range(11, 21):
            if x < 14:
                col = yellow[5]
            elif x < 18:
                col = yellow[4]
            else:
                col = yellow[3]
            put(img, x, y, col)
    put(img, 12, 20, white[6])
    put(img, 16, 20, cream[6])

    # Middle rich red berry jam layer (y=22)
    for x in range(11, 21):
        if x < 14:
            put(img, x, 22, red[4])
        elif x < 18:
            put(img, x, 22, red[3])
        else:
            put(img, x, 22, red[2])

    # Lower golden sponge layer (y=23..24)
    for y in (23, 24):
        for x in range(11, 21):
            if x < 14:
                col = yellow[5] if y == 23 else yellow[4]
            elif x < 18:
                col = yellow[4] if y == 23 else yellow[3]
            else:
                col = yellow[3] if y == 23 else yellow[2]
            put(img, x, y, col)

    # Plump bright red berry with green leaf sitting on top of the cake (y=16..18)
    berry_pixels = [
        (13, 16, foliage[5]),
        (17, 16, foliage[4]),
        (14, 16, red[4]),
        (15, 16, red[5]),
        (16, 16, red[3]),
        (14, 17, red[4]),
        (15, 17, red[5]),
        (16, 17, red[3]),
        (17, 17, red[2]),
        (14, 18, red[2]),
        (15, 18, red[3]),
        (16, 18, red[2]),
        (17, 18, red[1]),
    ]
    for bx, by, bcol in berry_pixels:
        put(img, bx, by, bcol)

    # 5. Round white birch-bark top lid with stitched bentwood rim hoop (y=7..14)
    lid_top_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if math.hypot((x - cx) / 11.5, (y - 9.8) / 3.0) <= 1.0:
                lid_top_mask[y][x] = True

    # Bentwood lid rim skirt (2px tall band directly under the front arc of the lid)
    for x in range(4, 28):
        ys = [y for y in range(h) if lid_top_mask[y][x]]
        if not ys:
            continue
        yb = max(ys)
        # Hoop row
        if x in (4, 27):
            put(img, x, yb + 1, wood[0])
        else:
            if (x - 7) % 5 == 0:
                hcol = wood[1]
            elif x < 12:
                hcol = cedar[5]
            elif x < 20:
                hcol = cedar[4]
            else:
                hcol = cedar[2]
            put(img, x, yb + 1, hcol)
        # Crisp dark bottom outline of lid hoop separating lid from dark open interior
        put(img, x, yb + 2, wood[0])

    # Top plane of birch-bark lid
    for y in range(h):
        for x in range(w):
            if not lid_top_mask[y][x]:
                continue
            if is_border_4(lid_top_mask, x, y, w, h):
                put(img, x, y, stone[1] if y <= 10 else cedar[2])
                continue
            lit = (x - cx) * 0.6 + (y - 9.8) * 1.2
            if lit < -3.0:
                put(img, x, y, white[6])
            elif lit < 1.5:
                put(img, x, y, white[5])
            elif lit < 4.5:
                put(img, x, y, white[4])
            else:
                put(img, x, y, white[3])

    # Subtle birch bark markings on top plane of lid
    for lx, ly, lcol in [
        (10, 9, white[2]),
        (11, 9, white[3]),
        (19, 9, white[2]),
        (20, 9, white[1]),
        (14, 11, white[3]),
        (15, 11, white[2]),
    ]:
        put(img, lx, ly, lcol)

    # 6. Tall arched bentwood carrying handle on top + side wooden peg brackets
    # Side brackets clasping left (x=4..6) and right (x=25..27) walls
    for y in range(11, 15):
        put(img, 4, y, wood[0])
        put(img, 5, y, cedar[5] if y == 12 else cedar[4])
        put(img, 6, y, wood[0])

        put(img, 25, y, wood[0])
        put(img, 26, y, cedar[3] if y == 12 else cedar[2])
        put(img, 27, y, wood[0])
    put(img, 5, 14, wood[0])
    put(img, 26, 14, wood[0])

    # Dense sample points along tall parabolic arch from (5.3, 11.7) over (15.5, 2.5) to (25.7, 11.7)
    arch_samples: list[tuple[float, float]] = []
    steps = 240
    for i in range(steps + 1):
        t = -1.0 + 2.0 * i / steps
        px = cx + 10.2 * t
        py = 2.5 + 9.2 * (t * t)
        arch_samples.append((px, py))

    handle_core = [[False] * w for _ in range(h)]
    handle_full = [[False] * w for _ in range(h)]
    for y in range(0, 14):
        for x in range(3, 29):
            min_d = min(math.hypot(x - px, y - py) for px, py in arch_samples)
            if min_d <= 0.95:
                handle_core[y][x] = True
                handle_full[y][x] = True
            elif min_d <= 1.85:
                handle_full[y][x] = True

    # Ensure every 4-neighbor of handle_core is in handle_full for a watertight 1px outline
    for y in range(1, 14):
        for x in range(3, 29):
            if handle_core[y][x]:
                for nx_i, ny_i in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx_i < w and 0 <= ny_i < 14:
                        handle_full[ny_i][nx_i] = True

    for y in range(0, 14):
        for x in range(3, 29):
            if not handle_full[y][x]:
                continue
            if not handle_core[y][x]:
                put(img, x, y, wood[0])
            else:
                t = (x - cx) / 10.2
                py_curve = 2.5 + 9.2 * (t * t)
                if y <= py_curve and x < 20:
                    put(img, x, y, cedar[6] if 11 <= x <= 18 else cedar[5])
                elif x < 22:
                    put(img, x, y, cedar[4])
                else:
                    put(img, x, y, cedar[3] if y <= py_curve else wood[3])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-lily-pad-wheelbarrow", (48, 32), draw_lily_pad_wheelbarrow()),
        ("fa-elven-birch-cake-carrier", (32, 32), draw_birch_cake_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()