import math
import os
import pathlib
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


def draw_line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put_px(img, x, y, col)
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def ellipse_mask(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    pts = set()
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                pts.add((x, y))
    return pts


def is_boundary(pt: tuple[int, int], mask: set[tuple[int, int]], w: int, h: int) -> bool:
    x, y = pt
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_timber_box(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_rows: int,
    ramp: list[tuple[int, int, int, int]],
    highlight_col: tuple[int, int, int, int] | None = None,
) -> None:
    fill_rect(img, x0, y0, x1, y1, ramp[0])
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    top_end = min(y1 - 1, y0 + top_rows)
    top_c = highlight_col if highlight_col is not None else ramp[5]
    for y in range(y0 + 1, top_end + 1):
        for x in range(x0 + 1, x1):
            c = top_c if y == y0 + 1 else ramp[4]
            if x >= x1 - 2:
                c = ramp[3]
            put_px(img, x, y, c)
    for y in range(top_end + 1, y1):
        for x in range(x0 + 1, x1):
            c = ramp[3] if y == top_end + 1 else ramp[2]
            if x >= x1 - 2 or y == y1 - 1:
                c = ramp[1]
            put_px(img, x, y, c)


def make_frozen_millwheel() -> Image.Image:
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    glass = PAL["glass"]
    blue = PAL["blue"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (opaque dark ramp tones)
    shadow_pts = set()
    for y in range(36, 47):
        for x in range(3, 45):
            if 37 <= y <= 40 and 7 <= x <= 43:
                shadow_pts.add((x, y))
            elif 41 <= y <= 46 and 4 <= x <= 44:
                if (x in (4, 44) and y in (41, 46)):
                    continue
                shadow_pts.add((x, y))
    for (x, y) in shadow_pts:
        b = is_boundary((x, y), shadow_pts, w, h)
        put_px(img, x, y, ink[1] if b else ink[0])

    # 2. Rear horizontal timber cradle beam + side cross-ties
    draw_timber_box(img, 7, 34, 42, 38, 1, wood)
    draw_timber_box(img, 5, 34, 11, 44, 5, wood, cedar[4])
    draw_timber_box(img, 36, 34, 42, 44, 5, wood)

    # 3. Rear-right forked Y-post
    rear_fork = set()
    for y in range(21, 35):
        for x in range(38, 42):
            rear_fork.add((x, y))
    for y in range(15, 22):
        for x in range(36, 39):
            rear_fork.add((x, y))
    for y in range(16, 22):
        for x in range(41, 44):
            rear_fork.add((x, y))
    for (x, y) in rear_fork:
        if is_boundary((x, y), rear_fork, w, h):
            put_px(img, x, y, wood[0])
        else:
            if x <= 38:
                put_px(img, x, y, wood[4] if y < 20 else wood[3])
            elif x == 39:
                put_px(img, x, y, wood[3])
            else:
                put_px(img, x, y, wood[2] if y < 22 else wood[1])

    # Rear axle resting inside rear Y-notch
    for y in range(17, 21):
        for x in range(32, 41):
            if y in (17, 20) or x == 40:
                put_px(img, x, y, wood[0])
            elif y == 18:
                put_px(img, x, y, wood[5])
            else:
                put_px(img, x, y, wood[3])

    # Tiny snow caps on rear fork tips
    hline(img, 36, 38, 14, cwhite[0])
    hline(img, 36, 38, 15, white[5])
    put_px(img, 36, 15, cwhite[0])
    put_px(img, 38, 15, cwhite[0])
    hline(img, 41, 43, 15, cwhite[0])
    hline(img, 41, 43, 16, cwhite[4])
    put_px(img, 41, 16, cwhite[0])
    put_px(img, 43, 16, cwhite[0])

    # 4. Paddle wheel body: back rim + cylindrical drum + side paddles
    bcx, bcy = 26.0, 19.0
    fcx, fcy = 22.0, 22.0
    rx_out, ry_out = 10.2, 12.2
    rx_in, ry_in = 7.3, 9.0

    # Back spokes
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        x1 = int(round(bcx + 9.0 * math.cos(rad)))
        y1 = int(round(bcy + 11.0 * math.sin(rad)))
        draw_line(img, int(bcx), int(bcy), x1, y1, dwood[0])
        draw_line(img, int(bcx), int(bcy) - 1, x1, y1 - 1, dwood[2])

    # Back rim
    back_outer = ellipse_mask(w, h, bcx, bcy, rx_out, ry_out)
    back_inner = ellipse_mask(w, h, bcx, bcy, rx_in, ry_in)
    back_rim = back_outer - back_inner
    for (x, y) in back_rim:
        if is_boundary((x, y), back_rim, w, h):
            put_px(img, x, y, wood[0])
        else:
            put_px(img, x, y, wood[3] if (x - bcx + y - bcy) < 0 else dwood[2])

    # Cylindrical inner drum bridging back wheel to front wheel
    drum_mask = set()
    for t_i in range(9):
        t = t_i / 8.0
        cx = bcx * (1.0 - t) + fcx * t
        cy = bcy * (1.0 - t) + fcy * t
        drum_mask |= ellipse_mask(w, h, cx, cy, rx_in + 0.5, ry_in + 0.5)
    for (x, y) in drum_mask:
        if is_boundary((x, y), drum_mask, w, h):
            put_px(img, x, y, dwood[0])
        else:
            dy = y - 20.5
            if dy < -5:
                put_px(img, x, y, wood[4])
            elif dy < 0:
                put_px(img, x, y, wood[3])
            elif dy < 5:
                put_px(img, x, y, dwood[2])
            else:
                put_px(img, x, y, dwood[1])

    # Side paddles sticking out on left and right of the wheel barrel
    side_paddles = [
        # Left upper & left mid paddles
        (10, 18, 15, 21),
        (10, 23, 15, 26),
        # Right mid & lower-mid paddles
        (32, 16, 38, 19),
        (32, 21, 38, 24),
    ]
    for (px0, py0, px1, py1) in side_paddles:
        draw_timber_box(img, px0, py0, px1, py1, 1, wood, cedar[4])

    # Recessed interior of front wheel + 8 front spokes
    front_inner = ellipse_mask(w, h, fcx, fcy, rx_in, ry_in)
    for (x, y) in front_inner:
        if (x - fcx) ** 2 / (6.2 ** 2) + (y - fcy) ** 2 / (7.8 ** 2) <= 1.0:
            put_px(img, x, y, dwood[1] if y > fcy else dwood[2])

    for deg in (20, 65, 110, 155, 200, 245, 290, 335):
        rad = math.radians(deg)
        x1 = int(round(fcx + 8.5 * math.cos(rad)))
        y1 = int(round(fcy + 10.2 * math.sin(rad)))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            draw_line(img, int(fcx) + ox, int(fcy) + oy, x1 + ox, y1 + oy, wood[0])
    for deg in (20, 65, 110, 155, 200, 245, 290, 335):
        rad = math.radians(deg)
        x1 = int(round(fcx + 8.5 * math.cos(rad)))
        y1 = int(round(fcy + 10.2 * math.sin(rad)))
        col = wood[5] if deg in (155, 200, 245, 290) else wood[4]
        draw_line(img, int(fcx), int(fcy), x1, y1, col)

    # Front circular wooden rim (felloe)
    front_outer = ellipse_mask(w, h, fcx, fcy, rx_out, ry_out)
    front_rim = front_outer - ellipse_mask(w, h, fcx, fcy, rx_in - 0.1, ry_in - 0.1)
    for (x, y) in front_rim:
        if is_boundary((x, y), front_rim, w, h):
            put_px(img, x, y, wood[0])
        else:
            dx = x - fcx
            dy = y - fcy
            if dx < -1 and dy < 0:
                put_px(img, x, y, cedar[5])
            elif dx + dy < 2:
                put_px(img, x, y, wood[5])
            elif dx + dy < 8:
                put_px(img, x, y, wood[4])
            else:
                put_px(img, x, y, wood[2])
    # Subtle wood-join seams on front rim
    put_px(img, 14, 18, wood[2])
    put_px(img, 22, 11, wood[3])
    put_px(img, 30, 22, wood[1])
    put_px(img, 21, 33, wood[1])

    # 5. Four distinct lower wooden paddles framing three equal gaps
    lower_paddles = [
        # (x0, y0, x1, y1) front board + 2px depth step toward back-right
        (12, 27, 14, 31),
        (19, 31, 21, 35),
        (26, 31, 28, 35),
        (33, 26, 35, 30),
    ]
    for idx, (lx0, ly0, lx1, ly1) in enumerate(lower_paddles):
        p_mask = set()
        for y in range(ly0, ly1 + 1):
            for x in range(lx0, lx1 + 1):
                p_mask.add((x, y))
        for y in range(ly0 - 2, ly1 - 1):
            for x in range(lx0 + 1, lx1 + 2):
                p_mask.add((x, y))
        for (x, y) in p_mask:
            if is_boundary((x, y), p_mask, w, h):
                put_px(img, x, y, wood[0])
            else:
                if y <= ly0:
                    put_px(img, x, y, cedar[5] if idx < 2 else wood[5])
                elif x == lx0 + 1:
                    put_px(img, x, y, wood[5] if idx < 2 else wood[4])
                else:
                    put_px(img, x, y, wood[3] if idx < 3 else wood[2])

    # 6. Three blue icicles hanging straight down between the four lower paddles
    icicle_specs = [
        (15, 29, 38),  # Gap 1 between paddle 1 (12..14) & paddle 2 (19..21)
        (22, 31, 40),  # Gap 2 between paddle 2 (19..21) & paddle 3 (26..28)
        (29, 29, 38),  # Gap 3 between paddle 3 (26..28) & paddle 4 (33..35)
    ]
    for (ix, iy0, iy1) in icicle_specs:
        # Upper 4px-wide shaft (2px gleaming blue core)
        for y in range(iy0, iy0 + 4):
            put_px(img, ix, y, glass[0])
            put_px(img, ix + 1, y, white[6] if y == iy0 + 1 else glass[6])
            put_px(img, ix + 2, y, glass[5] if y == iy0 else blue[4])
            put_px(img, ix + 3, y, glass[0])
        hline(img, ix, ix + 3, iy0 - 1, glass[0])
        put_px(img, ix + 1, iy0 - 1, glass[5])
        put_px(img, ix + 2, iy0 - 1, glass[3])
        # Mid 3px-wide taper
        for y in range(iy0 + 4, iy0 + 7):
            put_px(img, ix, y, glass[0])
            put_px(img, ix + 1, y, glass[6] if y == iy0 + 4 else glass[5])
            put_px(img, ix + 2, y, glass[0])
        # Lower 2px-to-1px sharp tip
        put_px(img, ix + 1, iy1 - 2, glass[6])
        put_px(img, ix + 2, iy1 - 2, glass[0])
        put_px(img, ix + 1, iy1 - 1, glass[4])
        put_px(img, ix + 2, iy1 - 1, glass[0])
        put_px(img, ix + 1, iy1, glass[0])

    # 7. Central iron hub collar + wooden axle projecting into front-left fork
    hub_mask = ellipse_mask(w, h, fcx, fcy, 3.2, 3.4)
    for (x, y) in hub_mask:
        if is_boundary((x, y), hub_mask, w, h):
            put_px(img, x, y, steel[0])
        else:
            if x <= fcx and y <= fcy:
                put_px(img, x, y, steel[5])
            elif x + y < fcx + fcy + 1:
                put_px(img, x, y, steel[3])
            else:
                put_px(img, x, y, steel[1])

    # Solid white snow cap covering top plane & upper arc of the paddle wheel
    snow_cap = set()
    cap_blobs = [
        (14.5, 13.0, 2.8, 3.0),
        (17.0, 10.2, 3.6, 3.4),
        (20.5, 8.2, 4.2, 3.6),
        (24.5, 7.5, 4.8, 3.6),
        (28.5, 8.2, 4.2, 3.5),
        (32.0, 10.0, 3.5, 3.2),
        (34.5, 12.2, 2.6, 2.6),
        (19.5, 11.5, 2.4, 2.5),
        (25.5, 10.8, 3.2, 2.6),
        (30.5, 11.8, 2.3, 2.4),
    ]
    for (scx, scy, srx, sry) in cap_blobs:
        snow_cap |= ellipse_mask(w, h, scx, scy, srx, sry)
    for (x, y) in snow_cap:
        if is_boundary((x, y), snow_cap, w, h):
            put_px(img, x, y, cwhite[0])
        else:
            # Top-left bright white, right/bottom cool snow shadow
            if y <= 7 or (y <= 9 and x <= 28) or (y <= 11 and x <= 19):
                put_px(img, x, y, white[6])
            elif y <= 10 and x <= 31:
                put_px(img, x, y, white[5])
            elif (x, y + 1) not in snow_cap or (x, y + 2) not in snow_cap:
                put_px(img, x, y, cwhite[2] if x > 28 else cwhite[3])
            else:
                put_px(img, x, y, cwhite[4])

    # 8. Foreground horizontal cradle sleeper beam
    draw_timber_box(img, 5, 41, 42, 45, 1, wood, cedar[4])
    # Subtle shadow cast on front beam directly beneath the wheel
    for x in range(16, 32):
        put_px(img, x, 42, wood[3])
    # Snow patch on right corner of front sleeper
    hline(img, 36, 41, 40, cwhite[0])
    hline(img, 36, 41, 41, white[6])
    put_px(img, 35, 41, cwhite[0])
    put_px(img, 42, 41, cwhite[0])
    hline(img, 37, 40, 42, cwhite[3])

    # 9. Front-left Y-fork upright & projecting front axle nestled in notch
    # Draw right/back fork prong first so axle passes naturally in front of it
    right_prong = set()
    for y in range(21, 29):
        for x in range(9, 13):
            right_prong.add((x, y))
    for (x, y) in right_prong:
        if is_boundary((x, y), right_prong, w, h):
            put_px(img, x, y, wood[0])
        else:
            put_px(img, x, y, wood[4] if x == 10 else wood[2])

    # Wooden axle beam projecting from wheel center hub (22, 22) to front-left fork (6, 27)
    axle_pts = set()
    for step in range(33):
        t = step / 32.0
        ax = 21.5 * (1.0 - t) + 6.5 * t
        ay = 22.0 * (1.0 - t) + 26.5 * t
        for dy in (-1.6, -0.8, 0.0, 0.8, 1.5):
            for dx in (-0.8, 0.0, 0.8):
                axle_pts.add((int(round(ax + dx)), int(round(ay + dy))))
    for (x, y) in axle_pts:
        if is_boundary((x, y), axle_pts, w, h):
            put_px(img, x, y, wood[0])
        else:
            # Determine vertical offset relative to axle centerline
            center_y = 22.0 + (26.5 - 22.0) * ((21.5 - x) / 15.0)
            if y < center_y - 0.3:
                put_px(img, x, y, cedar[5])
            elif y < center_y + 0.6:
                put_px(img, x, y, wood[4])
            else:
                put_px(img, x, y, wood[2])

    # Front-left fork stem + foreground left prong cradling the axle
    front_fork = set()
    for y in range(28, 43):
        for x in range(6, 11):
            front_fork.add((x, y))
    for y in range(20, 29):
        for x in range(4, 8):
            front_fork.add((x, y))
    for (x, y) in front_fork:
        if is_boundary((x, y), front_fork, w, h):
            put_px(img, x, y, wood[0])
        else:
            if x <= 6:
                put_px(img, x, y, cedar[5] if y < 27 else wood[5])
            elif x <= 8:
                put_px(img, x, y, wood[4])
            else:
                put_px(img, x, y, wood[2])

    # Projecting axle end-grain cap peeking out at (6..8, 25..27)
    fill_rect(img, 6, 25, 8, 28, wood[0])
    put_px(img, 7, 26, cedar[5])
    put_px(img, 7, 27, wood[4])

    # Snow dab on top of front-left fork prong
    hline(img, 4, 7, 19, cwhite[0])
    hline(img, 4, 7, 20, white[6])
    put_px(img, 4, 20, cwhite[0])
    put_px(img, 7, 20, cwhite[0])
    hline(img, 5, 6, 21, cwhite[3])

    return img


def make_snowbound_grindstone() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    tile = PAL["tile"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under snowbank
    shadow_mask = set()
    for y in range(26, 31):
        for x in range(2, 30):
            if y == 30 and (x < 5 or x > 26):
                continue
            if y == 29 and (x < 3 or x > 28):
                continue
            shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        b = is_boundary((x, y), shadow_mask, w, h)
        put_px(img, x, y, tile[0] if b else ink[0])

    # 2. Back shoulders of snowbank flanking the grindstone
    back_snow = ellipse_mask(w, h, 7.0, 21.0, 5.5, 4.5) | ellipse_mask(w, h, 24.0, 21.5, 5.5, 4.2)
    for (x, y) in back_snow:
        if is_boundary((x, y), back_snow, w, h):
            put_px(img, x, y, cwhite[0])
        else:
            put_px(img, x, y, white[6] if x < 12 else cwhite[4])

    # 3. Dark round grindstone (3/4 cylinder barrel + circular front face)
    stone_mask = (
        ellipse_mask(w, h, 15.5, 13.0, 10.2, 8.2)
        | ellipse_mask(w, h, 15.5, 15.0, 10.2, 8.6)
        | ellipse_mask(w, h, 15.5, 16.5, 10.2, 9.0)
    )
    for (x, y) in stone_mask:
        if is_boundary((x, y), stone_mask, w, h):
            put_px(img, x, y, kuro[0])
        else:
            dx = x - 15.5
            dy = y - 16.5
            dist = math.hypot(dx / 10.0, dy / 9.0)
            # Top/side barrel vs circular front face
            if y <= 10:
                put_px(img, x, y, kuro[4] if dx < 2 else kuro[2])
            elif 0.78 <= dist <= 0.94 and dx < 3 and dy < 2:
                # Top-left circular stone bevel highlight
                put_px(img, x, y, kuro[5] if dx < -2 else kuro[4])
            elif dx + dy < -3:
                put_px(img, x, y, kuro[4])
            elif dx + dy < 4:
                put_px(img, x, y, kuro[3])
            elif dx + dy < 9:
                put_px(img, x, y, kuro[2])
            else:
                put_px(img, x, y, kuro[1])

    # Subtle curved gritstone chisel grooves on front wheel face
    for (gx, gy, gc) in [
        (9, 13, kuro[5]), (8, 14, kuro[5]), (8, 15, kuro[4]), (9, 17, kuro[4]),
        (10, 11, kuro[4]), (11, 10, kuro[5]),
        (21, 13, kuro[1]), (22, 14, kuro[1]), (22, 16, kuro[1]), (21, 18, kuro[1]),
        (11, 19, kuro[2]), (12, 20, kuro[2]), (19, 19, kuro[1]),
    ]:
        put_px(img, gx, gy, gc)

    # 4. Thick white snow rim piled across the curved 3/4 top of the grindstone
    rim_outer = ellipse_mask(w, h, 15.5, 11.5, 10.2, 8.6)
    rim_cut = ellipse_mask(w, h, 15.5, 17.2, 9.6, 8.2)
    snow_rim = {pt for pt in (rim_outer - rim_cut) if pt[1] <= 12}
    # Add soft rounded end-caps at left & right rim overhangs
    snow_rim |= ellipse_mask(w, h, 7.2, 10.2, 1.8, 1.8)
    snow_rim |= ellipse_mask(w, h, 23.8, 10.4, 1.8, 1.8)

    for (x, y) in snow_rim:
        if is_boundary((x, y), snow_rim, w, h):
            put_px(img, x, y, cwhite[0])
        else:
            # Broad 3/4 top snow surface + shaded front overhang lip
            if (x, y + 1) not in snow_rim or (x + 1, y + 1) not in snow_rim and y >= 8:
                put_px(img, x, y, cwhite[2] if x > 18 else cwhite[3])
            elif y <= 6 and x <= 20:
                put_px(img, x, y, white[6])
            elif y <= 7 and x <= 22:
                put_px(img, x, y, white[5])
            else:
                put_px(img, x, y, cwhite[4] if x <= 20 else cwhite[3])

    # Crisp 1px shadow cast by overhanging snow rim onto dark grindstone face
    for x in range(7, 24):
        for y in range(7, 14):
            if (x, y) not in snow_rim and (x, y - 1) in snow_rim and (x, y) in stone_mask:
                if not is_boundary((x, y), stone_mask, w, h):
                    put_px(img, x, y, kuro[1])

    # 5. Foreground snowbank burying the lower half of the grindstone
    # Top contour dips in the middle (y=22) so dark stone shows all around the projecting axle
    snowbank_mask = set()
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        # Dip smoothly in center (x=10..21 -> top around y=21..22), higher mounds on flanks (y=17..18)
        top_y = int(round(22.0 - 4.8 * (dx * dx)))
        if x in (2, 29):
            top_y += 2
        elif x in (3, 28):
            top_y += 1
        bot_y = 28 if 4 <= x <= 27 else (27 if 3 <= x <= 28 else 25)
        for y in range(top_y, bot_y + 1):
            snowbank_mask.add((x, y))

    for (x, y) in snowbank_mask:
        if is_boundary((x, y), snowbank_mask, w, h):
            put_px(img, x, y, cwhite[0])
        else:
            # Crease shadow right where grindstone sinks into snowbank
            if 7 <= x <= 24 and (x, y - 1) not in snowbank_mask or (7 <= x <= 24 and (x, y - 2) not in snowbank_mask and y <= 23):
                if 8 <= x <= 23 and y <= 23:
                    put_px(img, x, y, cwhite[3] if x < 16 else cwhite[2])
                    continue
            if y <= 23 and x <= 14:
                put_px(img, x, y, white[6])
            elif y <= 24 and x <= 21:
                put_px(img, x, y, white[5])
            elif y <= 25:
                put_px(img, x, y, cwhite[4] if x <= 22 else cwhite[3])
            elif y == 26:
                put_px(img, x, y, cwhite[3] if x <= 18 else cwhite[2])
            else:
                put_px(img, x, y, cwhite[2] if x <= 14 else cwhite[1])

    # Extra snow drift highlights on left & right mounds
    for (hx, hy) in [(5, 19), (6, 19), (7, 20), (24, 20), (25, 20)]:
        put_px(img, hx, hy, white[6])

    # 6. Iron mounting collar + square wooden axle projecting toward viewer
    # Recessed iron socket plate on stone face
    fill_rect(img, 12, 12, 19, 19, steel[0])
    fill_rect(img, 13, 13, 18, 18, steel[2])
    put_px(img, 13, 13, steel[5])
    put_px(img, 14, 13, steel[4])
    put_px(img, 13, 14, steel[4])

    # Cast shadow of projecting axle onto dark stone (bottom-right)
    vline(img, 19, 15, 20, kuro[0])
    hline(img, 14, 19, 21, kuro[0])

    # Projecting 3D square timber axle: visible 3/4 top plane (y=14..15) + 4x4 square front face (y=16..19)
    fill_rect(img, 13, 13, 18, 20, wood[0])
    # Lit 3/4 top plane sloping forward from socket
    hline(img, 14, 17, 14, cedar[5])
    put_px(img, 17, 14, wood[6])
    hline(img, 14, 17, 15, cedar[6])
    put_px(img, 17, 15, cedar[4])
    # Square 4x4 front end-face (x=14..17, y=16..19)
    fill_rect(img, 14, 16, 17, 19, wood[4])
    # Top-left front edge highlight & end-grain ring detail
    put_px(img, 14, 16, wood[6])
    put_px(img, 15, 16, wood[5])
    put_px(img, 14, 17, wood[5])
    put_px(img, 15, 17, wood[3])
    put_px(img, 16, 18, wood[2])
    hline(img, 15, 17, 19, wood[2])
    vline(img, 17, 17, 19, wood[2])

    return img


def make_ice_hare_statue() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glass = PAL["glass"]
    blue = PAL["blue"]
    tile = PAL["tile"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under square plinth
    for y in range(28, 31):
        for x in range(4, 28):
            if y == 30 and (x in (4, 27)):
                continue
            b = x in (4, 27) or y == 30 or (y == 29 and x in (4, 27))
            put_px(img, x, y, tile[0] if b else ink[0])

    # 2. Square frosted plinth in strict 3/4 top-down (axis-aligned top plane + front face)
    # Plinth top plane: x=6..25, y=19..23 (5px visible depth)
    fill_rect(img, 6, 19, 25, 24, tile[0])
    put_px(img, 6, 19, (0, 0, 0, 0))
    put_px(img, 25, 19, (0, 0, 0, 0))
    put_px(img, 7, 19, cwhite[0])
    put_px(img, 24, 19, tile[0])
    hline(img, 7, 24, 19, cwhite[0])

    for y in range(20, 24):
        for x in range(7, 25):
            if y == 20 and x <= 18:
                put_px(img, x, y, white[6])
            elif x <= 11 and y <= 22:
                put_px(img, x, y, cwhite[5])
            elif x <= 19:
                put_px(img, x, y, cwhite[4])
            else:
                put_px(img, x, y, tile[6] if y <= 21 else tile[5])

    # Plinth front face: x=6..25, y=24..27 + wider base foot x=5..26, y=28..29
    hline(img, 6, 25, 24, tile[0])
    # Frosted cornice bevel between top plane and front face
    hline(img, 7, 16, 24, white[6])
    hline(img, 17, 24, 24, cwhite[4])

    fill_rect(img, 6, 25, 25, 27, tile[0])
    for y in range(25, 28):
        for x in range(7, 25):
            if x <= 9:
                c = tile[5]
            elif x <= 18:
                c = tile[4]
            elif x <= 22:
                c = tile[3]
            else:
                c = tile[2]
            put_px(img, x, y, c)

    # Chiseled inset relief panel on front of plinth + frost crust drips
    hline(img, 9, 22, 26, tile[2])
    hline(img, 9, 22, 27, tile[5])
    put_px(img, 9, 27, tile[3])
    put_px(img, 8, 25, white[5])
    put_px(img, 9, 25, cwhite[5])
    put_px(img, 19, 25, cwhite[4])

    # Base molding foot (y=28..29, x=5..26)
    fill_rect(img, 5, 28, 26, 29, tile[0])
    hline(img, 6, 14, 28, cwhite[4])
    hline(img, 15, 21, 28, tile[4])
    hline(img, 22, 25, 28, tile[2])

    # Cast/ambient shadow of hare haunches on right half of plinth top
    for x in range(13, 24):
        put_px(img, x, 23, tile[4] if x < 19 else tile[3])

    # 3. Seated blue-ice hare statue (facing 3/4 front-left)
    hare_mask = set()

    # A. Upright left/near ear (x=11..14, y=1..8)
    for (y, x0, x1) in [
        (1, 12, 13),
        (2, 11, 14),
        (3, 11, 14),
        (4, 11, 14),
        (5, 11, 14),
        (6, 11, 14),
        (7, 11, 14),
        (8, 12, 14),
    ]:
        for x in range(x0, x1 + 1):
            hare_mask.add((x, y))

    # B. Swept-back ear extending back-right (x=15..24, y=5..9)
    for (y, x0, x1) in [
        (5, 18, 23),
        (6, 16, 24),
        (7, 15, 23),
        (8, 15, 21),
        (9, 15, 18),
    ]:
        for x in range(x0, x1 + 1):
            hare_mask.add((x, y))

    # C. Head & tapered lagomorph snout (x=8..16, y=8..13)
    for (y, x0, x1) in [
        (8, 10, 16),
        (9, 9, 16),
        (10, 8, 16),
        (11, 8, 16),
        (12, 9, 16),
        (13, 10, 17),
    ]:
        for x in range(x0, x1 + 1):
            hare_mask.add((x, y))

    # D. Puffed chest, seated forelegs, arched back, broad rounded haunches & cotton-tail
    for (y, x0, x1) in [
        (14, 10, 19),
        (15, 9, 21),
        (16, 9, 22),
        (17, 10, 22),
        (18, 10, 24),
        (19, 10, 24),
        (20, 9, 24),
        (21, 9, 23),
        (22, 10, 22),
    ]:
        for x in range(x0, x1 + 1):
            hare_mask.add((x, y))

    # Shade hare interior with crystalline blue-ice ramp + darkest blue-ice outline (glass[0])
    for (x, y) in hare_mask:
        b = is_boundary((x, y), hare_mask, w, h)
        # Keep bottom join (y=22) fused softly into frosted plinth except outer corners
        if y == 22 and 11 <= x <= 21:
            put_px(img, x, y, cwhite[5] if x <= 14 else (glass[5] if x <= 18 else tile[4]))
            continue
        if b:
            put_px(img, x, y, glass[0])
            continue

        # Upright ear interior (x=12..13, y=2..7)
        if y <= 7 and x <= 14:
            put_px(img, x, y, white[6] if (x == 12 and y <= 5) else (glass[6] if x == 12 else blue[4]))
        # Swept-back ear interior (x=16..23, y=6..8)
        elif y <= 8 and x >= 15:
            if y == 6:
                put_px(img, x, y, white[6] if x <= 20 else glass[6])
            elif y == 7:
                put_px(img, x, y, blue[4] if x <= 19 else glass[4])
            else:
                put_px(img, x, y, glass[2])
        # Head & snout (y=9..13)
        elif y <= 13:
            if y == 9 and x <= 14:
                put_px(img, x, y, white[6] if x <= 12 else glass[6])
            elif x <= 10 and y <= 11:
                put_px(img, x, y, white[6] if y == 10 else glass[6])
            elif x <= 13 and y <= 11:
                put_px(img, x, y, glass[5])
            elif x >= 15:
                put_px(img, x, y, glass[3] if y <= 11 else glass[2])
            else:
                put_px(img, x, y, glass[4] if x <= 13 else glass[3])
        # Body, forelegs, haunches & tail (y=14..21)
        else:
            # Top-left chest & spine/back highlight plane
            if (x <= 11 and y <= 17) or (14 <= x <= 19 and y == 14) or (16 <= x <= 20 and y == 15):
                put_px(img, x, y, white[6] if (x == 10 and y == 15) or (x == 16 and y == 14) else glass[6])
            # Cotton-tail highlight on right (x=22..23, y=19..20)
            elif x >= 22 and y in (19, 20):
                put_px(img, x, y, glass[6] if y == 19 else glass[4])
            # Forelegs & front paws (x=10..13, y=18..21)
            elif x <= 13:
                if x == 12 and 18 <= y <= 21:
                    put_px(img, x, y, glass[2])  # Leg separation groove
                elif x <= 11:
                    put_px(img, x, y, glass[6] if y == 21 else glass[5])
                else:
                    put_px(img, x, y, glass[4])
            # Sculpted crystalline haunch (x=14..21, y=16..21)
            else:
                if x == 15 and 17 <= y <= 20:
                    put_px(img, x, y, glass[2])  # Fold crease in front of hind haunch
                elif (x in (16, 17) and y in (16, 17)) or (x == 16 and y == 18):
                    put_px(img, x, y, glass[6])  # Upper haunch facet highlight
                elif 17 <= x <= 19 and 17 <= y <= 19:
                    put_px(img, x, y, blue[4])   # Translucent azure core
                elif x >= 20 and y >= 19:
                    put_px(img, x, y, glass[2])  # Lower-right deep ice shadow
                elif y == 21:
                    put_px(img, x, y, glass[5] if x <= 18 else glass[3])  # Frosted weld join
                else:
                    put_px(img, x, y, glass[4] if x <= 19 else glass[3])

    # Crisp anatomical ice facets: carved eye, nose tip, ear crease & frost weld sparkles
    put_px(img, 11, 10, blue[0])     # Carved ice eye
    put_px(img, 12, 10, blue[1])
    put_px(img, 11, 9, white[6])     # Specular eye brow glint
    put_px(img, 9, 10, white[6])     # Muzzle bridge highlight
    put_px(img, 14, 12, glass[2])    # Cheekbone facet under head
    put_px(img, 13, 13, glass[2])
    # Frosted base fillet welding paws & haunches seamlessly onto plinth top
    put_px(img, 10, 22, white[6])
    put_px(img, 11, 22, white[6])
    put_px(img, 13, 22, cwhite[5])
    put_px(img, 16, 22, glass[6])
    put_px(img, 17, 22, cwhite[5])
    put_px(img, 22, 22, tile[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frozen-millwheel", (48, 48), make_frozen_millwheel()),
        ("fa-snowbound-grindstone", (32, 32), make_snowbound_grindstone()),
        ("fa-ice-hare-statue", (32, 32), make_ice_hare_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()