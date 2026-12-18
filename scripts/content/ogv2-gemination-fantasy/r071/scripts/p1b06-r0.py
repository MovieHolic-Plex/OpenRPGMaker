import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect_fill(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def draw_hunters_boot_shaped_pannier() -> Image.Image:
    """32x32 freestanding wicker feed basket with high curved back, low scooped nose, and yellow hay tuft."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = RAMPS["cha"]
    yel = RAMPS["yellow"]
    dw = RAMPS["darkwood"]
    asp = RAMPS["asphalt"]

    back_rim = {
        5: 8, 6: 6, 7: 5, 8: 5, 9: 5, 10: 5, 11: 5, 12: 6,
        13: 6, 14: 7, 15: 8, 16: 9, 17: 10, 18: 11, 19: 12, 20: 13,
        21: 13, 22: 14, 23: 14, 24: 15, 25: 15, 26: 16, 27: 17, 28: 18,
    }
    front_rim = {
        5: 10, 6: 11, 7: 12, 8: 13, 9: 13, 10: 14, 11: 14, 12: 15,
        13: 15, 14: 15, 15: 16, 16: 16, 17: 17, 18: 17, 19: 18, 20: 18,
        21: 18, 22: 19, 23: 19, 24: 19, 25: 19, 26: 19, 27: 19, 28: 18,
    }
    bot_edge = {
        5: 26, 6: 27, 7: 28, 8: 28, 9: 28, 10: 28, 11: 28, 12: 28,
        13: 27, 14: 27, 15: 27, 16: 27, 17: 28, 18: 28, 19: 28, 20: 28,
        21: 28, 22: 28, 23: 28, 24: 28, 25: 28, 26: 27, 27: 26, 28: 24,
    }

    # 1. Soft opaque contact shadow under the boot sole
    hline(img, 6, 26, 29, asp[0])
    hline(img, 5, 27, 28, asp[1])
    hline(img, 8, 12, 30, asp[1])
    hline(img, 18, 25, 30, asp[1])
    px(img, 5, 29, asp[1])
    px(img, 27, 29, asp[1])
    px(img, 28, 27, asp[1])

    # 2. Interior cavity (visible shaded wicker inside + deep packed hay)
    for x in range(6, 28):
        y0 = back_rim[x] + 1
        y1 = front_rim[x]
        for y in range(y0, y1 + 1):
            if x <= 9 or x >= 24 or y <= back_rim[x] + 2:
                # Shaded inner wicker wall
                shade = 2 if x >= 18 else 1
                if (x + y) % 2 == 0 and x > 14:
                    shade = min(3, shade + 1)
                px(img, x, y, cha[shade])
            else:
                px(img, x, y, yel[2])

    # 3. Back braided wicker rim (high curved back sweeping down to low scooped nose)
    for x in range(5, 29):
        yb = back_rim[x]
        px(img, x, yb, cha[0])
        if x < 28:
            braid_hi = cha[6] if (x % 2 == 0 and x <= 16) else (cha[5] if x <= 22 else cha[4])
            px(img, x, yb + 1, braid_hi)
            if x <= 12:
                px(img, x, yb + 2, cha[3] if x % 2 == 0 else cha[2])

    # 4. Tuft of yellow hay protruding from the open top
    # Hay mound filling throat & scoop while keeping high curved back (x=5..9) clearly visible
    hay_fill = [
        (9, 10, 12), (10, 8, 13), (11, 7, 13), (12, 6, 14), (13, 6, 14),
        (14, 6, 14), (15, 7, 15), (16, 8, 15), (17, 9, 16), (18, 10, 16),
        (19, 11, 17), (20, 12, 17), (21, 13, 17), (22, 14, 18), (23, 15, 18),
        (24, 16, 18),
    ]
    hay_pixels: set[tuple[int, int]] = set()
    for x, ya, yb in hay_fill:
        for y in range(ya, yb + 1):
            hay_pixels.add((x, y))

    # Protruding spiky hay stalks & tufts rising above the open basket mouth
    stalks = [
        # Leftward-curving upper wisps
        [(10, 9), (10, 7), (9, 5), (8, 4)],
        [(12, 8), (11, 6), (11, 4), (10, 2)],
        # Tall central golden tuft
        [(13, 8), (13, 5), (13, 3), (13, 2)],
        [(14, 8), (14, 5), (14, 3), (15, 2)],
        [(15, 8), (15, 6), (16, 4), (16, 3)],
        # Rightward-fanning stalks above scoop
        [(16, 9), (17, 7), (18, 5), (19, 4)],
        [(17, 11), (18, 9), (19, 7), (20, 6)],
        [(19, 13), (20, 11), (21, 9), (22, 8)],
        [(21, 15), (22, 13), (23, 12)],
    ]
    stalk_highlights: set[tuple[int, int]] = set()
    for s in stalks:
        for idx, (sx, sy) in enumerate(s):
            hay_pixels.add((sx, sy))
            if idx >= 1:
                stalk_highlights.add((sx, sy))
            if idx < len(s) - 1 and sy >= 5:
                hay_pixels.add((sx + 1, sy))

    # Outline hay where protruding into empty air or against back rim, then shade tufts
    for hx, hy in sorted(hay_pixels):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = hx + dx, hy + dy
            if (nx, ny) not in hay_pixels:
                # Outline against transparent background or above back rim
                if ny < back_rim.get(nx, 32) or nx < 5 or nx > 28:
                    is_edge = True
                    break
        if is_edge and (hx, hy) not in stalk_highlights and hy > 2:
            px(img, hx, hy, yel[0])
        else:
            # Shade hay with top-left light and textured straw strands
            if (hx, hy) in stalk_highlights and hy <= 6:
                col = yel[5] if hx <= 16 else yel[4]
            elif hy <= 7:
                col = yel[4] if (hx + hy) % 2 == 0 else yel[5]
            elif hy <= 12:
                col = yel[4] if (hx * 3 + hy) % 3 != 0 else yel[3]
            else:
                col = yel[3] if (hx + hy) % 2 == 0 else yel[2]
            px(img, hx, hy, col)

    # Crisp dark hay outline pixels around upper protruding silhouette so every spike pops
    for hx, hy in list(hay_pixels):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = hx + dx, hy + dy
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in hay_pixels:
                cur = img.getpixel((nx, ny))
                if cur[3] == 0 and ny <= back_rim.get(nx, 16):
                    px(img, nx, ny, yel[0])

    # 5. Exterior woven wicker basket body (high curved shaft + scooped boot nose)
    for x in range(5, 29):
        yf = front_rim[x]
        yb = bot_edge[x]
        for y in range(yf + 2, yb):
            # Base 3/4 cylinder lighting from top-left
            if x <= 7:
                base = 5
            elif x <= 12:
                base = 5 if y < 21 else 4
            elif x <= 18:
                base = 4 if y < 23 else 3
            elif x <= 23:
                base = 3 if y < 24 else 2
            else:
                base = 2

            # Basketweave pattern: alternating horizontal reed courses + vertical warp ticks
            phase = (x + (y % 2) * 2) % 4
            if y % 2 == 0:
                if phase in (0, 1):
                    shade = min(6, base + 1)
                elif phase == 2:
                    shade = base
                else:
                    shade = max(1, base - 1)
            else:
                if phase == 1:
                    shade = min(6, base + 1)
                elif phase == 3:
                    shade = max(1, base - 1)
                else:
                    shade = base

            # Braided bottom sole welt just above bottom outline
            if y == yb - 1:
                shade = min(5, base + 1) if x % 2 == 0 else max(1, base - 1)

            px(img, x, y, cha[shade])

        # Bottom sole outline
        px(img, x, yb, cha[0])

    # Left curved boot-back outer contour (x=4 bulge along high curved back)
    for y in range(10, 21):
        px(img, 4, y, cha[0])
        px(img, 5, y, cha[6] if y % 2 == 0 else cha[5])
    for y in range(8, 10):
        px(img, 4, y, cha[0])
    for y in range(21, 27):
        px(img, 4, y, cha[0])
        if y < 26:
            px(img, 5, y, cha[4] if y % 2 == 0 else cha[3])

    # Right rounded nose tip contour (x=28..29)
    for y in range(18, 25):
        px(img, 28, y, cha[2] if y < 22 else cha[1])
        px(img, 29, y, cha[0])
    px(img, 28, 17, cha[0])
    px(img, 28, 25, cha[0])
    px(img, 27, 26, cha[1])
    px(img, 28, 26, cha[0])

    # 6. Rolled front braided wicker rim (sweeping from high left down to scooped nose)
    for x in range(5, 29):
        yf = front_rim[x]
        # Dark inner lip crease separating bright hay from front braided collar
        if 6 <= x <= 27:
            px(img, x, yf - 1, cha[1] if x <= 16 else cha[0])
        # Top lit twist of front braided rim
        if x <= 14:
            c_top = cha[7] if x % 2 == 0 else cha[6]
            c_bot = cha[5] if x % 2 == 0 else cha[4]
        elif x <= 22:
            c_top = cha[6] if x % 2 == 0 else cha[5]
            c_bot = cha[4] if x % 2 == 0 else cha[3]
        else:
            c_top = cha[5] if x % 2 == 0 else cha[4]
            c_bot = cha[3] if x % 2 == 0 else cha[2]
        px(img, x, yf, c_top)
        if yf + 1 < bot_edge[x]:
            px(img, x, yf + 1, c_bot)
        if yf + 2 < bot_edge[x] - 1:
            px(img, x, yf + 2, cha[2] if x <= 18 else cha[1])

    # Left & right rim outline caps
    px(img, 5, front_rim[5], cha[0])
    px(img, 28, 18, cha[4])
    px(img, 29, 18, cha[0])

    # Two small dark-leather pannier strap loops on the high back spine
    for sy in (13, 20):
        px(img, 4, sy, dw[0])
        px(img, 4, sy + 1, dw[0])
        px(img, 5, sy, dw[4])
        px(img, 5, sy + 1, dw[2])
        px(img, 6, sy, dw[3])
        px(img, 6, sy + 1, dw[1])
        px(img, 7, sy, dw[0])
        px(img, 7, sy + 1, dw[0])

    # Two tiny golden hay wisps draping over the front scooped rim
    px(img, 12, 14, yel[5])
    px(img, 12, 15, yel[4])
    px(img, 11, 16, yel[3])
    px(img, 17, 16, yel[5])
    px(img, 17, 17, yel[4])
    px(img, 18, 18, yel[3])

    return img


def draw_hound_wash_sled() -> Image.Image:
    """48x32 oval stave tub resting across two short wooden runners, broad low front notch & blue waterline."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ced = RAMPS["cedar"]
    wd = RAMPS["wood"]
    stl = RAMPS["steel"]
    blu = RAMPS["blue"]
    cw = RAMPS["coolwhite"]
    asp = RAMPS["asphalt"]

    # 1. Ground contact shadow beneath runners and tub
    for y in range(25, 31):
        for x in range(7, 42):
            dx = (x - 24.0) / 17.5
            dy = (y - 27.2) / 3.0
            in_left_run = (8 <= x <= 16 and 26 <= y <= 30)
            in_right_run = (30 <= x <= 38 and 26 <= y <= 30)
            if dx * dx + dy * dy <= 1.0 or in_left_run or in_right_run:
                core = (dx * dx + dy * dy <= 0.68) or (9 <= x <= 15 and 27 <= y <= 29) or (31 <= x <= 37 and 27 <= y <= 29)
                px(img, x, y, asp[0] if core else asp[1])

    # Helper to draw a short 3/4 wooden sled runner (running back-right to front-left under tub)
    def draw_runner_rear(x_base: int) -> None:
        # Rear heel peeking out behind/under outer right flank
        rect_fill(img, x_base + 5, 18, x_base + 8, 21, wd[2])
        hline(img, x_base + 5, x_base + 8, 18, wd[0])
        hline(img, x_base + 5, x_base + 7, 19, wd[5])
        vline(img, x_base + 8, 18, 21, wd[0])
        hline(img, x_base + 5, x_base + 8, 21, wd[0])

    def draw_runner_front(x_base: int, is_right: bool) -> None:
        top_hi = wd[5] if is_right else wd[6]
        top_mid = wd[4] if is_right else wd[5]
        side_mid = wd[2] if is_right else wd[3]
        side_dk = wd[1] if is_right else wd[2]

        # Wooden bolster chock cradling the tub's curved underside
        rect_fill(img, x_base + 1, 21, x_base + 6, 25, side_mid)
        vline(img, x_base + 1, 21, 25, wd[0])
        vline(img, x_base + 6, 21, 25, wd[0])
        px(img, x_base + 2, 22, top_mid)
        px(img, x_base + 2, 23, top_mid)

        # Runner beam coming forward-left (y=24..29)
        for ry in range(24, 29):
            shift = (28 - ry) // 2
            rx0 = x_base + shift
            rx1 = rx0 + 5
            px(img, rx0, ry, wd[0])
            px(img, rx0 + 1, ry, top_hi if ry <= 26 else top_mid)
            px(img, rx0 + 2, ry, top_mid)
            px(img, rx0 + 3, ry, side_mid)
            px(img, rx0 + 4, ry, side_dk)
            px(img, rx1, ry, wd[0])

        # Iron runner shoe & bottom outline at y=29
        hline(img, x_base, x_base + 4, 29, stl[2] if not is_right else stl[1])
        px(img, x_base - 1, 29, stl[0])
        px(img, x_base + 5, 29, wd[0])
        hline(img, x_base, x_base + 4, 30, stl[0])

        # Upturned curved sled runner nose/prow at front-left (x_base-2 .. x_base+2, y=23..28)
        # Curl tip
        px(img, x_base - 2, 24, wd[0])
        px(img, x_base - 1, 23, wd[0])
        px(img, x_base, 23, wd[0])
        px(img, x_base - 2, 25, wd[0])
        px(img, x_base - 1, 24, top_hi)
        px(img, x_base, 24, top_mid)
        px(img, x_base + 1, 24, wd[0])

        px(img, x_base - 2, 26, wd[0])
        px(img, x_base - 1, 25, top_hi)
        px(img, x_base, 25, side_mid)
        px(img, x_base + 1, 25, wd[0])

        px(img, x_base - 1, 26, top_mid)
        px(img, x_base, 26, side_mid)
        px(img, x_base - 1, 27, top_mid)
        px(img, x_base, 27, side_dk)
        px(img, x_base - 2, 27, wd[0])
        px(img, x_base - 1, 28, stl[3])
        px(img, x_base - 2, 28, stl[0])

    # Rear peek of right runner before tub body overlaps it
    draw_runner_rear(33)
    # Draw lower runner beams first; tub belly will cleanly overlap their upper bolsters
    draw_runner_front(10, is_right=False)
    draw_runner_front(32, is_right=True)

    # 2. Oval stave tub geometry
    cx = 23.5
    cy_top = 10.5
    rx_top = 18.5
    ry_top = 6.5

    cy_in = 10.8
    rx_in = 16.5
    ry_in = 5.0

    cy_bot = 19.0
    rx_bot = 16.2
    ry_bot = 6.0

    # Compute exact back/front rim and bottom bounds per column x
    x_min, x_max = 5, 42
    y_outer_back: dict[int, int] = {}
    y_outer_front: dict[int, int] = {}
    y_inner_back: dict[int, int] = {}
    y_inner_front: dict[int, int] = {}
    y_bot: dict[int, int] = {}

    for x in range(x_min, x_max + 1):
        u_top = (x - cx) / rx_top
        if abs(u_top) <= 1.0:
            dy_t = ry_top * math.sqrt(max(0.0, 1.0 - u_top * u_top))
            y_outer_back[x] = int(round(cy_top - dy_t))
            y_outer_front[x] = int(round(cy_top + dy_t))

        u_in = (x - cx) / rx_in
        if abs(u_in) <= 1.0:
            dy_i = ry_in * math.sqrt(max(0.0, 1.0 - u_in * u_in))
            y_inner_back[x] = int(round(cy_in - dy_i))
            y_inner_front[x] = int(round(cy_in + dy_i))

        u_bot = (x - cx) / rx_bot
        if abs(u_bot) <= 1.0:
            dy_b = ry_bot * math.sqrt(max(0.0, 1.0 - u_bot * u_bot))
            y_bot[x] = int(round(cy_bot + dy_b))
        else:
            # Taper outer top flank smoothly into bottom ellipse
            y_bot[x] = int(round(cy_bot - 1 + (abs(x - cx) - rx_bot) * 1.2))

    # 3. Back rim top plane & concave interior wooden staves
    for x in range(x_min, x_max + 1):
        yob = y_outer_back[x]
        yof = y_outer_front[x]
        # Fill full top plane rim first
        for y in range(yob, yof + 1):
            if y == yob or x == x_min or x == x_max:
                px(img, x, y, ced[0])
            else:
                # Top wooden rim surface lit from top-left
                if x <= 18:
                    rc = ced[6] if (x % 3 != 0) else ced[5]
                elif x <= 32:
                    rc = ced[5] if (x % 3 != 0) else ced[4]
                else:
                    rc = ced[4] if (x % 3 != 0) else ced[3]
                px(img, x, y, rc)

    # Carve out interior tub cavity & draw concave inner vertical staves
    for x, yib in y_inner_back.items():
        # Inner cavity goes down to where front wall covers it (up to y=21 behind notch)
        px(img, x, yib, ced[0])
        for y in range(yib + 1, 22):
            # Concave inner cylinder lighting: top-left light shadows left inner wall, lights right-back wall
            if x <= 12:
                base = 1
            elif x <= 19:
                base = 2
            elif x <= 28:
                base = 3
            elif x <= 35:
                base = 4
            else:
                base = 3
            # Vertical stave plank divisions every 3px
            if x % 3 == 0:
                shade = max(0, base - 1)
            elif x % 3 == 1 and x >= 18:
                shade = min(5, base + 1)
            else:
                shade = base
            px(img, x, y, ced[shade])

    # 4. Blue water pool & crisp blue waterline visible inside the tub
    cy_wat = 14.6
    rx_wat = 15.8
    ry_wat = 5.2
    for x in range(8, 40):
        uw = (x - cx) / rx_wat
        if abs(uw) <= 1.0 and x in y_inner_back:
            dyw = ry_wat * math.sqrt(max(0.0, 1.0 - uw * uw))
            yw_back = max(y_inner_back[x] + 2, int(round(cy_wat - dyw)))
            yw_front = min(21, int(round(cy_wat + dyw)))
            if yw_back <= yw_front:
                # 1px damp darkened wood band right above the waterline
                if yw_back - 1 > y_inner_back[x]:
                    px(img, x, yw_back - 1, ced[1] if x % 3 != 0 else ced[0])

                # Crisp bright blue waterline meniscus along the entire back/side contact arc
                wl_col = cw[4] if (20 <= x <= 33 and x % 4 != 0) else blu[5]
                px(img, x, yw_back, wl_col)

                # Fill interior blue water body
                for y in range(yw_back + 1, yw_front + 1):
                    # Side edge meniscus highlight where water touches left/right curved staves
                    if abs(uw) >= 0.86:
                        px(img, x, y, blu[5])
                    elif x <= 14:
                        # Cast shadow on water from left tub wall
                        px(img, x, y, blu[2])
                    elif x <= 24:
                        px(img, x, y, blu[3] if (x + y) % 5 != 0 else blu[4])
                    else:
                        px(img, x, y, blu[4] if (x + y) % 6 != 0 else blu[3])

    # Crisp horizontal water surface ripples
    hline(img, 17, 25, 13, blu[5])
    px(img, 27, 13, cw[4])
    hline(img, 20, 30, 16, blu[5])
    hline(img, 19, 26, 18, blu[4])
    px(img, 22, 18, blu[5])
    px(img, 23, 18, blu[5])

    # 5. Front exterior wall of the oval stave tub with BROAD LOW NOTCH in front rim (x=16..31)
    notch_left, notch_right = 16, 31

    def front_wall_top(x: int) -> int:
        base_top = y_outer_front[x]
        if x < notch_left or x > notch_right:
            return base_top
        if x == notch_left or x == notch_right:
            return base_top + 2
        if x == notch_left + 1 or x == notch_right - 1:
            return base_top + 3
        # Broad low notched sill across x=18..29 (drops 4px lower than rim!)
        return base_top + 4

    for x in range(x_min, x_max + 1):
        yt = front_wall_top(x)
        yb = y_bot[x]

        # If un-notched, keep 2px thick front rim top plane before exterior wall drops
        is_notched = (notch_left <= x <= notch_right)
        rim_inner_y = y_inner_front.get(x, yt - 1)

        if not is_notched:
            # Draw intact front wooden rim top thickness
            if x in y_inner_front and rim_inner_y < yt:
                px(img, x, rim_inner_y, ced[0])
                for ry in range(rim_inner_y + 1, yt):
                    rc = ced[6] if x <= 15 else (ced[5] if x <= 33 else ced[4])
                    if x % 3 == 0:
                        rc = ced[4] if x <= 15 else ced[3]
                    px(img, x, ry, rc)
            px(img, x, yt, ced[1] if x > 32 else ced[2])
            wall_start = yt + 1
        else:
            # Broad low front notch: crisp dark inner edge against water + lit wooden sill thickness
            px(img, x, yt - 1, ced[0])
            sill_col = ced[6] if x <= 25 else ced[5]
            if x % 3 == 0:
                sill_col = ced[4]
            px(img, x, yt, sill_col)
            wall_start = yt + 1

        # Exterior vertical wooden staves from wall_start down to yb
        for y in range(wall_start, yb):
            # 3/4 oval cylinder shading (light from top-left)
            if x <= 10:
                base = 5
            elif x <= 18:
                base = 4
            elif x <= 28:
                base = 3
            elif x <= 36:
                base = 2
            else:
                base = 1

            if y == yb - 1:
                base = max(1, base - 1)

            # Radial stave plank seams
            if x % 3 == 0:
                shade = max(0, base - 1)
            elif x % 3 == 1 and x <= 27:
                shade = min(6, base + 1)
            else:
                shade = base

            px(img, x, y, ced[shade])

        # Outer side & bottom outline of the tub
        if x == x_min or x == x_max:
            vline(img, x, y_outer_back[x], yb, ced[0])
        px(img, x, yb, ced[0])

    # Clean vertical/sloped notch cheek walls at x=16..17 (left cheek shaded) and x=30..31 (right cheek lit)
    for y in range(y_inner_front[16], front_wall_top(18)):
        px(img, 15, y, ced[0])
        px(img, 16, y, ced[2])
        if y >= y_inner_front[16] + 2:
            px(img, 17, y, ced[0])

    for y in range(y_inner_front[31], front_wall_top(29)):
        px(img, 32, y, ced[0])
        px(img, 31, y, ced[6] if y < front_wall_top(29) - 1 else ced[5])
        if y >= y_inner_front[31] + 2:
            px(img, 30, y, ced[0])

    # 6. Steel barrel hoops wrapping the stave tub
    # Lower continuous steel hoop around the belly
    for x in range(x_min + 1, x_max):
        hy = y_bot[x] - 2
        if hy > front_wall_top(x):
            if x <= 14:
                hc = stl[6] if x in (9, 10, 11) else stl[5]
            elif x <= 26:
                hc = stl[4]
            elif x <= 35:
                hc = stl[3]
            else:
                hc = stl[2]
            px(img, x, hy - 1, hc)
            px(img, x, hy, stl[1] if x > 28 else stl[2])

    # Upper steel hoop interrupted cleanly on either side of the broad low front notch
    for x in list(range(x_min + 1, notch_left)) + list(range(notch_right + 1, x_max)):
        hy = y_outer_front[x] + 2
        if hy < y_bot[x] - 3:
            if x <= 13:
                hc = stl[6] if x in (8, 9, 10) else stl[5]
            elif x <= 15:
                hc = stl[4]
            elif x <= 36:
                hc = stl[3]
            else:
                hc = stl[2]
            px(img, x, hy, hc)
            px(img, x, hy + 1, stl[1])
            # Rivet detail right beside the notch ends
            if x in (notch_left - 1, notch_right + 1):
                px(img, x, hy, stl[0])
                if x == notch_left - 1:
                    px(img, x - 1, hy, stl[6])
                else:
                    px(img, x + 1, hy, stl[5])

    return img


def draw_lodge_cribbage_bench() -> Image.Image:
    """48x32 long honey-pine bench with raised cribbage board between two square seats & two chunky red pegs."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fw = RAMPS["floorwood"]
    cha = RAMPS["cha"]
    dw = RAMPS["darkwood"]
    red = RAMPS["red"]
    asp = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the bench legs and stretcher footprint
    hline(img, 3, 44, 28, asp[1])
    hline(img, 4, 43, 29, asp[1])
    # Deeper shadow puddles directly under the front & back legs
    rect_fill(img, 4, 28, 8, 29, asp[0])
    rect_fill(img, 39, 28, 43, 29, asp[0])
    hline(img, 8, 12, 27, asp[0])
    hline(img, 35, 39, 27, asp[0])
    hline(img, 16, 31, 28, asp[0])
    px(img, 5, 30, asp[1])
    px(img, 6, 30, asp[1])
    px(img, 41, 30, asp[1])
    px(img, 42, 30, asp[1])

    # 2. Recessed back legs (visible in 3/4 depth behind the front legs & stretcher)
    for bx in (8, 37):
        rect_fill(img, bx, 21, bx + 2, 26, fw[1])
        vline(img, bx, 21, 26, fw[0])
        vline(img, bx + 2, 21, 26, fw[0])
        hline(img, bx, bx + 2, 26, fw[0])
        vline(img, bx + 1, 22, 25, fw[2])

    # 3. Horizontal pine lodge stretcher bar connecting legs underneath (y=24..26)
    hline(img, 7, 40, 24, fw[0])
    hline(img, 7, 40, 25, fw[3])
    hline(img, 7, 22, 25, fw[4])
    hline(img, 7, 40, 26, fw[0])

    # Center trestle corbel supports under the heavy raised cribbage section
    for cx0 in (16, 29):
        rect_fill(img, cx0, 21, cx0 + 2, 25, fw[2])
        vline(img, cx0, 21, 25, fw[0])
        vline(img, cx0 + 2, 21, 25, fw[0])
        vline(img, cx0 + 1, 22, 24, fw[3] if cx0 == 16 else fw[2])

    # 4. Front apron rail under the seats (y=20..22)
    hline(img, 4, 43, 21, fw[1])
    hline(img, 4, 43, 22, fw[2])
    hline(img, 4, 43, 23, fw[0])
    # Clear open space below outer bays except where legs stand
    for x in range(11, 16):
        px(img, x, 23, fw[0])
    for x in range(32, 37):
        px(img, x, 23, fw[0])

    # 5. Four sturdy outer front lodge legs (left: x=4..7, right: x=40..43, y=20..28)
    # Left front post leg (lit from top-left)
    rect_fill(img, 4, 20, 7, 28, fw[3])
    vline(img, 4, 20, 28, fw[0])
    vline(img, 5, 21, 27, fw[4])
    vline(img, 6, 21, 27, fw[3])
    vline(img, 7, 20, 28, fw[0])
    hline(img, 4, 7, 28, fw[0])
    px(img, 5, 21, fw[1])
    px(img, 6, 21, fw[1])

    # Right front post leg (slightly more shaded on right)
    rect_fill(img, 40, 20, 43, 28, fw[2])
    vline(img, 40, 20, 28, fw[0])
    vline(img, 41, 21, 27, fw[3])
    vline(img, 42, 21, 27, fw[2])
    vline(img, 43, 20, 28, fw[0])
    hline(img, 40, 43, 28, fw[0])
    px(img, 41, 21, fw[1])
    px(img, 42, 21, fw[1])

    # 6. Two square honey-colored pine seats (Left: x=3..15, Right: x=32..44, top y=10..17, front y=18..20)
    # Left Square Seat
    rect_fill(img, 3, 10, 15, 17, fw[5])
    hline(img, 4, 15, 10, fw[0])
    px(img, 3, 11, fw[0])
    vline(img, 3, 11, 19, fw[0])
    # Top-left sunlit honey gleam
    hline(img, 4, 14, 11, cha[7])
    vline(img, 4, 11, 16, cha[7])
    # Pine plank join & warm honey woodgrain streaks
    hline(img, 4, 15, 14, fw[4])
    px(img, 7, 12, fw[4])
    px(img, 8, 12, fw[4])
    px(img, 11, 16, fw[4])
    px(img, 12, 16, fw[4])
    # Front bevel & thick pine seat slab face (y=17..20)
    hline(img, 4, 15, 17, cha[7])
    hline(img, 4, 15, 18, fw[4])
    hline(img, 4, 15, 19, fw[3])
    hline(img, 3, 15, 20, fw[0])

    # Right Square Seat
    rect_fill(img, 32, 10, 44, 17, fw[5])
    hline(img, 32, 43, 10, fw[0])
    px(img, 44, 11, fw[0])
    vline(img, 44, 11, 19, fw[0])
    # Top-left sunlit honey edge
    hline(img, 34, 43, 11, cha[7])
    # Pine plank join & woodgrain streaks
    hline(img, 32, 43, 14, fw[4])
    px(img, 37, 12, fw[4])
    px(img, 38, 12, fw[4])
    px(img, 39, 16, fw[4])
    px(img, 40, 16, fw[4])
    vline(img, 43, 12, 17, fw[4])
    # Cast shadow from the raised center cribbage board onto the right seat (light from top-left)
    vline(img, 32, 11, 17, fw[2])
    vline(img, 33, 11, 17, fw[3])
    px(img, 34, 11, fw[4])
    # Front bevel & thick pine seat slab face (y=17..20)
    hline(img, 34, 43, 17, fw[5])
    px(img, 32, 17, fw[3])
    px(img, 33, 17, fw[4])
    hline(img, 32, 43, 18, fw[3])
    hline(img, 32, 43, 19, fw[2])
    hline(img, 32, 44, 20, fw[0])

    # 7. Raised center cribbage board between the two square seats (x=16..31, top y=7..15, front y=16..20)
    # Top honey-colored plane raised 3px above seats
    rect_fill(img, 16, 7, 31, 15, fw[5])
    hline(img, 16, 31, 7, fw[0])
    vline(img, 16, 7, 20, fw[0])
    vline(img, 31, 7, 20, fw[0])

    # Sunlit top-left edge & routed honey board margin
    hline(img, 17, 30, 8, cha[7])
    vline(img, 17, 8, 14, cha[7])
    vline(img, 30, 9, 14, fw[4])
    hline(img, 17, 30, 15, cha[7])

    # Cribbage board front vertical block face (y=16..20, proud between seats)
    hline(img, 17, 30, 16, fw[4])
    hline(img, 17, 30, 17, fw[3])
    hline(img, 17, 30, 18, fw[3])
    hline(img, 17, 30, 19, fw[2])
    hline(img, 16, 31, 20, fw[0])
    # Subtle inlaid side groove detail on front face of cribbage block
    hline(img, 19, 28, 18, fw[2])
    px(img, 18, 17, fw[4])

    # Three parallel cribbage peg-hole tracks with curved right-end loop on the honey-colored top
    for hx in (18, 20, 22, 24, 26, 28):
        px(img, hx, 9, dw[0])
        px(img, hx, 11, dw[0])
        px(img, hx, 13, dw[0])
    # Loop-turn peg holes at right end & skunk-line accent ticks
    px(img, 29, 10, dw[0])
    px(img, 29, 12, dw[0])
    vline(img, 23, 9, 13, fw[4])

    # 8. Two chunky red scoring pegs standing clearly above the honey-colored top (y=7)
    def draw_chunky_red_peg(cx_peg: int, y_hole: int, y_top: int) -> None:
        # Small cast shadow to bottom-right on the honey board top
        px(img, cx_peg + 2, y_hole, fw[3])
        px(img, cx_peg + 3, y_hole, fw[3])
        if y_hole + 1 <= 14:
            px(img, cx_peg + 2, y_hole + 1, fw[3])

        # Peg stem plugged into hole (cx_peg..cx_peg+1) rising up to turned head
        for sy in range(y_top + 3, y_hole + 1):
            px(img, cx_peg - 1, sy, red[0])
            px(img, cx_peg, sy, red[4])
            px(img, cx_peg + 1, sy, red[2])
            px(img, cx_peg + 2, sy, red[0])
        px(img, cx_peg, y_hole + 1 if y_hole < 14 else y_hole, red[0])
        px(img, cx_peg + 1, y_hole + 1 if y_hole < 14 else y_hole, red[0])

        # Chunky 4px-wide turned knob head standing proud above the board top
        hline(img, cx_peg, cx_peg + 1, y_top, red[0])
        # Upper knob row (bright specular highlight top-left)
        px(img, cx_peg - 1, y_top + 1, red[0])
        px(img, cx_peg, y_top + 1, red[5])
        px(img, cx_peg + 1, y_top + 1, red[3])
        px(img, cx_peg + 2, y_top + 1, red[0])
        # Lower knob belly row
        px(img, cx_peg - 1, y_top + 2, red[0])
        px(img, cx_peg, y_top + 2, red[4])
        px(img, cx_peg + 1, y_top + 2, red[2])
        px(img, cx_peg + 2, y_top + 2, red[0])

    # Peg 1: back track (x=20, y=9), standing up to y=2 (5px proud above y=7 top edge)
    draw_chunky_red_peg(cx_peg=20, y_hole=9, y_top=2)
    # Peg 2: middle track (x=26, y=11), standing up to y=3 (4px proud above y=7 top edge)
    draw_chunky_red_peg(cx_peg=26, y_hole=11, y_top=3)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_pixels = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-boot-shaped-pannier", (32, 32), draw_hunters_boot_shaped_pannier()),
        ("fa-hound-wash-sled", (48, 32), draw_hound_wash_sled()),
        ("fa-lodge-cribbage-bench", (48, 32), draw_lodge_cribbage_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()