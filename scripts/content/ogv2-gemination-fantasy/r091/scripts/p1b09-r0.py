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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def fill_ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, col)


def is_mask_boundary(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_cedar_berry_masher() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    maple = PAL["maple"]
    cha = PAL["cha"]
    asphalt = PAL["asphalt"]

    # Soft opaque ground contact shadow under the low mortar and overhanging pestle side
    fill_ellipse(img, 15.0, 26.8, 10.6, 2.7, asphalt[1])
    fill_ellipse(img, 15.0, 26.5, 8.6, 1.9, asphalt[0])
    fill_ellipse(img, 24.5, 25.5, 3.0, 1.4, asphalt[1])

    # Build low cedar mortar mask (3/4 top-down wide bowl: top plane y=9..18, front face y=18..27)
    cx, cy = 14.5, 13.5
    rx_top, ry_top = 11.8, 4.3
    mortar_mask: set[tuple[int, int]] = set()

    for y in range(8, 28):
        for x in range(2, 28):
            in_top = ((x - cx) / rx_top) ** 2 + ((y - cy) / ry_top) ** 2 <= 1.0
            in_body = False
            if y >= cy:
                t = min(1.0, max(0.0, (y - cy) / 11.5))
                rx_y = rx_top - 2.2 * (t ** 1.35)
                if abs(x - cx) <= rx_y:
                    dx_norm = (x - cx) / rx_y
                    y_bot = 24.3 + 3.0 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                    if y <= y_bot:
                        in_body = True
            if in_top or in_body:
                mortar_mask.add((x, y))

    # Carve deep U-shaped notch into the front-right rim (x=18..23)
    # Remove only rim pixels above the mortar's outer contour? No, in 3/4 view the front-right rim
    # dips down, revealing the bowl interior/berries behind it.
    for (x, y) in sorted(mortar_mask):
        if is_mask_boundary(mortar_mask, x, y):
            put(img, x, y, cedar[0])
            continue

        dx = (x - cx) / rx_top
        y_rim_front = cy + ry_top * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))

        if y <= y_rim_front:
            # Top plane of mortar rim
            if dx < -0.25 and y < cy + 1.5:
                col = cedar[6] if (dx < -0.5 and y <= cy - 1) else cedar[5]
            elif dx < 0.25:
                col = cedar[5] if y > cy else cedar[4]
            elif dx < 0.65:
                col = cedar[4]
            else:
                col = cedar[3]
            put(img, x, y, col)
        else:
            # Curved front cedar exterior wall
            if dx < -0.78:
                idx = 2
            elif dx < -0.45:
                idx = 5
            elif dx < -0.10:
                idx = 4
            elif dx < 0.30:
                idx = 3
            elif dx < 0.68:
                idx = 2
            else:
                idx = 1

            # Specular highlight band on front-left bulge
            if -0.62 <= dx <= -0.42 and 17 <= y <= 22:
                idx = 6

            # Turned base groove ring parallel to bottom curve
            rx_y = rx_top - 2.0
            dx_b = min(1.0, abs(x - cx) / max(1.0, rx_y))
            y_bot = 24.3 + 3.0 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))
            if abs(y - (y_bot - 2.0)) < 0.55:
                idx = max(1, idx - 1)
            elif abs(y - (y_bot - 1.0)) < 0.55 and dx < 0.3:
                idx = min(5, idx + 1)

            # Subtle horizontal cedar wood grain streaks & small knot
            if (y == 19 and -0.35 <= dx <= 0.15) or (y == 22 and -0.70 <= dx <= -0.20):
                idx = max(1, idx - 1)
            if (x, y) in ((11, 21), (12, 21)):
                idx = 2

            put(img, x, y, cedar[idx])

    # Inner bowl cavity & inner rim outline
    rx_in, ry_in = 8.6, 2.8
    cavity_mask: set[tuple[int, int]] = set()
    for y in range(9, 18):
        for x in range(5, 25):
            if ((x - cx) / rx_in) ** 2 + ((y - (cy + 0.1)) / ry_in) ** 2 <= 1.0:
                cavity_mask.add((x, y))

    for (x, y) in cavity_mask:
        if is_mask_boundary(cavity_mask, x, y):
            put(img, x, y, cedar[0] if y <= cy else cedar[1])
        else:
            # Deep shaded cedar interior wall before berries
            put(img, x, y, cedar[2] if (y <= cy - 1 and x > cx) else cedar[1])

    # Crushed berry juice stains at bottom of bowl
    for jx, jy, jcol in [
        (9, 13, maple[1]), (10, 14, maple[0]), (11, 14, maple[2]), (14, 14, maple[1]),
        (16, 14, maple[0]), (18, 13, maple[1]), (19, 14, maple[2]), (12, 12, maple[1]),
    ]:
        put(img, jx, jy, jcol)

    # Plump dark berries clustered inside the mortar basin
    berries = [
        (9, 12), (12, 11), (15, 11), (18, 11), (21, 12),
        (8, 13), (11, 13), (14, 12), (17, 13), (20, 13),
        (10, 14), (13, 14), (16, 14), (19, 14), (15, 15), (12, 15),
    ]
    for bx, by in berries:
        for dy in range(-1, 2):
            for dx_b in range(-1, 2):
                px, py = bx + dx_b, by + dy
                if (px, py) not in cavity_mask and py > 15:
                    continue
                if dx_b == 1 or dy == 1:
                    col = navy[0]
                elif dx_b == -1 and dy == -1:
                    col = navy[4]
                elif dx_b <= 0 and dy <= 0:
                    col = navy[3] if (dx_b == 0 and dy == 0) else navy[2]
                else:
                    col = navy[1]
                put(img, px, py, col)
        # Bright specular berry glint on top-left
        if (bx, by) in cavity_mask:
            put(img, bx - 1, by - 1, navy[5] if (bx + by) % 2 == 0 else navy[4])
            put(img, bx, by, navy[2])

    # Reinforce front rim lip outside the notch so berries sit cleanly inside the bowl
    for x in range(5, 25):
        if 17 <= x <= 23:
            continue
        dx = (x - cx) / rx_top
        y_rf = int(round(cy + ry_top * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))))
        put(img, x, y_rf - 1, cedar[5] if x < 15 else cedar[4])
        put(img, x, y_rf, cedar[3] if x < 15 else cedar[2])

    # Carve deep U-notch in the front-right rim (x=17..23, dipping down to y=20)
    # Left cheek of notch (faces right, in shadow)
    put(img, 17, 16, cedar[0])
    put(img, 17, 17, cedar[0])
    put(img, 17, 18, cedar[0])
    put(img, 18, 17, cedar[2])
    put(img, 18, 18, cedar[1])
    put(img, 18, 19, cedar[0])
    put(img, 18, 20, cedar[0])
    # Right cheek of notch (faces top-left, catches bright light!)
    put(img, 23, 15, cedar[0])
    put(img, 23, 16, cedar[5])
    put(img, 23, 17, cedar[5])
    put(img, 23, 18, cedar[4])
    put(img, 23, 19, cedar[0])
    put(img, 24, 15, cedar[4])
    put(img, 24, 16, cedar[3])
    # Bottom U-cradle of the deep notch + tiny berry juice trickle
    for nx in range(19, 23):
        put(img, nx, 19, cedar[2])
        put(img, nx, 20, cedar[0])
    put(img, 20, 21, maple[1])
    put(img, 21, 21, cedar[1])

    # Cast shadow from pestle onto berries inside bowl and onto front-right mortar wall
    for sx, sy in [(11, 14), (13, 14), (15, 15), (17, 15)]:
        if (sx, sy) in cavity_mask:
            put(img, sx, sy, navy[0])
    for sx, sy in [(21, 21), (22, 21), (22, 22), (23, 22)]:
        if (sx, sy) in mortar_mask and not is_mask_boundary(mortar_mask, sx, sy):
            put(img, sx, sy, cedar[1])

    # Broad wooden pestle (cha hardwood ramp) resting diagonally across the deep notch
    # Axis from broad pounding head over berries (9.2, 8.8) -> through notch (20.5, 17.2) -> grip end (27.8, 22.6)
    ax, ay = 9.2, 8.8
    bx_p, by_p = 27.8, 22.6
    vx, vy = bx_p - ax, by_p - ay
    seg_len = math.hypot(vx, vy)
    ux, uy = vx / seg_len, vy / seg_len
    nx_v, ny_v = -uy, ux  # points down-left; -nx_v, -ny_v points up-right (toward top-left/top light)

    pestle_info: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(4, 27):
        for x in range(5, 31):
            px, py = x - ax, y - ay
            proj = (px * ux + py * uy) / seg_len
            if -0.06 <= proj <= 1.05:
                perp = px * nx_v + py * ny_v
                # Broad pestle profile: wide club head (0..0.34), turned neck collar (0.40), sturdy shaft in notch, knob end
                if proj < 0.0:
                    r = 3.1 * math.sqrt(max(0.0, 1.0 - (proj / 0.06) ** 2))
                elif proj < 0.30:
                    r = 3.25 - 0.25 * (proj / 0.30)
                elif proj < 0.44:
                    t_c = (proj - 0.30) / 0.14
                    r = 3.0 - 1.05 * t_c
                elif proj < 0.78:
                    r = 1.95 + 0.15 * math.sin(((proj - 0.44) / 0.34) * math.pi)
                elif proj <= 1.0:
                    t_e = (proj - 0.78) / 0.22
                    r = 2.0 + 0.45 * math.sin(t_e * math.pi * 0.75)
                else:
                    r = 2.1 * math.sqrt(max(0.0, 1.0 - ((proj - 1.0) / 0.05) ** 2))

                if abs(perp) <= r:
                    pestle_info[(x, y)] = (proj, perp, r)

    pestle_mask = set(pestle_info.keys())
    for (x, y), (proj, perp, r) in pestle_info.items():
        if is_mask_boundary(pestle_mask, x, y):
            put(img, x, y, cha[0])
            continue

        # Normalized cross-cylinder position (-1 = upper-right edge, +1 = lower-left edge)
        # Light comes from top-left: upper surface (perp < 0) is brightly lit, lower surface (perp > 0) shaded
        d_norm = perp / max(0.8, r)
        if d_norm < -0.35:
            col = cha[7]
        elif d_norm < 0.08:
            col = cha[6]
        elif d_norm < 0.48:
            col = cha[5]
        else:
            col = cha[3]

        # Turned decorative ring groove on the broad pestle head & handle pommel
        if 0.28 <= proj <= 0.32 or 0.84 <= proj <= 0.87:
            col = cha[4] if d_norm < 0 else cha[2]

        # Berry juice staining on the broad mashing face (proj < 0.10)
        if proj < 0.11 and d_norm > -0.1:
            col = maple[2] if d_norm < 0.35 else maple[1]

        put(img, x, y, col)

    # Re-assert front-most pixels of the notch's right cheek overlapping the lower edge of the shaft
    put(img, 23, 18, cedar[4])
    put(img, 23, 19, cedar[0])
    put(img, 22, 20, cedar[0])
    put(img, 21, 20, cedar[0])

    return img


def draw_standing_collar(
    img: Image.Image,
    cx: float,
    cy: float,
    red: list[tuple[int, int, int, int]],
    yellow: list[tuple[int, int, int, int]],
) -> None:
    # Upright broad leather collar loop standing on edge in 3/4 view
    # Outer loop tilted slightly, with broad 3.5-4px strap width and clear hole through the ring
    back_mask: set[tuple[int, int]] = set()
    front_mask: set[tuple[int, int]] = set()

    for y in range(2, 18):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            # Tilted ellipse coordinates for the standing ring opening
            u = dx * 0.88 + dy * 0.32
            v = -dx * 0.28 + dy * 0.94

            r_outer = (u / 5.1) ** 2 + (v / 5.4) ** 2
            # Offset inner opening slightly right/down so the front/top broad strap is ~3.5px thick
            r_inner = ((u - 0.8) / 2.3) ** 2 + ((v - 0.5) / 2.7) ** 2

            if r_outer <= 1.0 and r_inner >= 1.0:
                # Split into far/inner half of loop (right/lower-back) vs near/top broad strap
                if u > 1.3 and v > -1.8:
                    back_mask.add((x, y))
                else:
                    front_mask.add((x, y))

    # Draw far side of standing collar loop (inner leather lining facing viewer)
    for (x, y) in back_mask:
        if is_mask_boundary(back_mask | front_mask, x, y):
            put(img, x, y, red[0])
        else:
            put(img, x, y, red[2] if y < cy else red[1])

    # Draw near/top broad outer red leather band
    for (x, y) in front_mask:
        if is_mask_boundary(front_mask, x, y):
            put(img, x, y, red[0])
        else:
            dx = x - cx
            dy = y - cy
            if dy < -2.2 and dx < 1.5:
                col = red[5]
            elif dx < 0.8 and dy < 1.8:
                col = red[4]
            elif dy < 2.8:
                col = red[3]
            else:
                col = red[2]
            put(img, x, y, col)

    # Add chunky brass buckle & strap keeper on the upper-left front curve of the standing collar
    bx, by = int(round(cx - 3)), int(round(cy - 2))
    fill_rect(img, bx, by, bx + 3, by + 3, yellow[0])
    put(img, bx + 1, by, yellow[5])
    put(img, bx + 2, by, yellow[4])
    put(img, bx, by + 1, yellow[4])
    put(img, bx + 1, by + 1, red[3])  # leather showing inside buckle frame
    put(img, bx + 2, by + 1, yellow[3])
    put(img, bx + 1, by + 2, yellow[4])
    put(img, bx + 2, by + 2, yellow[2])


def draw_hound_leash_basket() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow under wicker basket and trailing braided lead
    fill_ellipse(img, 15.5, 26.5, 11.8, 2.6, asphalt[1])
    fill_ellipse(img, 15.5, 26.2, 9.8, 1.8, asphalt[0])
    for sx in range(15, 28):
        put(img, sx, 29, asphalt[1])
    for sx in range(18, 27):
        put(img, sx, 28, asphalt[0])

    cx, cy = 15.5, 12.8
    rx_rim, ry_rim = 12.8, 4.3

    # 1. Draw back half of wicker rim and dark interior basket bed first
    back_rim_mask: set[tuple[int, int]] = set()
    for y in range(7, 18):
        for x in range(2, 30):
            if ((x - cx) / rx_rim) ** 2 + ((y - cy) / ry_rim) ** 2 <= 1.0:
                back_rim_mask.add((x, y))

    for (x, y) in back_rim_mask:
        if is_mask_boundary(back_rim_mask, x, y):
            put(img, x, y, straw[0])
        else:
            dx = (x - cx) / rx_rim
            put(img, x, y, straw[4] if dx < -0.2 else (straw[3] if dx < 0.4 else straw[2]))

    # Dark woven interior cavity of basket
    rx_in, ry_in = 10.4, 2.9
    for y in range(9, 17):
        for x in range(4, 28):
            if ((x - cx) / rx_in) ** 2 + ((y - (cy + 0.2)) / ry_in) ** 2 <= 1.0:
                col = straw[0] if (x + y) % 3 == 0 else straw[1]
                if y == 10 and 7 <= x <= 23 and x % 2 == 0:
                    col = straw[2]
                put(img, x, y, col)

    # 2. Draw TWO broad red leather collars standing on edge inside the basket
    draw_standing_collar(img, 10.2, 10.0, red, yellow)
    draw_standing_collar(img, 20.5, 10.5, red, yellow)

    # 3. Draw front wicker basket wall + front rolled braided rim overlapping lower bases of collars
    front_mask: set[tuple[int, int]] = set()
    for y in range(12, 27):
        for x in range(2, 30):
            dx = (x - cx) / rx_rim
            if abs(dx) > 1.0:
                continue
            y_rim_f = cy + ry_rim * math.sqrt(max(0.0, 1.0 - dx * dx)) - 1.3
            t = max(0.0, (y - 13.0) / 13.0)
            rx_y = rx_rim - 1.8 * t
            if abs(x - cx) <= rx_y:
                dx_b = (x - cx) / rx_y
                y_bot = 23.5 + 2.8 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))
                if y_rim_f <= y <= y_bot:
                    front_mask.add((x, y))

    # Small side wicker ear handles at left (x=2..3) and right (x=28..29)
    for hy in range(12, 16):
        front_mask.add((2, hy))
        front_mask.add((3, hy))
        front_mask.add((28, hy))
        front_mask.add((29, hy))

    for (x, y) in front_mask:
        if is_mask_boundary(front_mask, x, y):
            put(img, x, y, straw[0])
            continue

        dx = (x - cx) / rx_rim
        y_rim_f = cy + ry_rim * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx))) - 1.3

        # Base cylindrical light index (top-left light)
        if dx < -0.45:
            base = 4
        elif dx < 0.20:
            base = 3
        elif dx < 0.65:
            base = 2
        else:
            base = 1

        if y <= y_rim_f + 1.7:
            # Rolled braided front wicker rim with diagonal twist highlights
            twist = (x + y) % 3
            if twist == 0:
                idx = min(5, base + 1)
            elif twist == 1:
                idx = base
            else:
                idx = max(1, base - 1)
            put(img, x, y, straw[idx])
        else:
            # Crisp woven wicker basket wall texture (alternating horizontal reeds & vertical ribs)
            row = y - int(round(y_rim_f))
            if row % 2 == 0:
                brick_phase = ((x + (row // 2) * 2) % 4)
                if brick_phase == 0:
                    idx = max(0, base - 2)
                elif brick_phase in (1, 2):
                    idx = min(5, base + 1) if row == 2 else base
                else:
                    idx = max(1, base - 1)
            else:
                idx = max(1, base - 1) if (x % 4 != 2) else min(4, base)
            put(img, x, y, straw[idx])

    # Re-open top outline along inner edge of front rim so rim reads distinctly from collars
    for x in range(4, 28):
        dx = (x - cx) / rx_rim
        y_top_edge = int(round(cy + ry_rim * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx))) - 1.3))
        put(img, x, y_top_edge, straw[0])

    # 4. Thick braided leather lead trailing from inside the basket over the front rim onto the ground
    waypoints = [
        (17.0, 12.5),
        (15.2, 14.5),
        (13.8, 16.8),
        (13.3, 19.5),
        (14.2, 22.5),
        (16.8, 25.2),
        (20.5, 27.2),
        (24.5, 27.8),
    ]

    # Sample dense points along polyline for smooth distance & arc-length
    samples: list[tuple[float, float, float, float, float]] = []
    arc = 0.0
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        tx, ty = (x1 - x0) / seg, (y1 - y0) / seg
        steps = max(1, int(math.ceil(seg * 6)))
        for s_i in range(steps):
            f = s_i / steps
            samples.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, arc + seg * f, tx, ty))
        arc += seg
    samples.append((waypoints[-1][0], waypoints[-1][1], arc, tx, ty))

    lead_pixels: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(10, 31):
        for x in range(9, 29):
            best_d = 999.0
            best_s = 0.0
            best_side = 0.0
            for sx, sy, s_val, stx, sty in samples:
                d = math.hypot(x - sx, y - sy)
                if d < best_d:
                    best_d = d
                    best_s = s_val
                    # Signed normal distance (-sty, stx)
                    best_side = (x - sx) * (-sty) + (y - sy) * stx
            if best_d <= 2.05:
                lead_pixels[(x, y)] = (best_s, best_side)

    # Contact drop-shadow cast by the hanging lead onto the front of the wicker basket
    lead_mask = set(lead_pixels.keys())
    for (x, y) in lead_mask:
        sx, sy = x + 1, y + 1
        if (sx, sy) not in lead_mask and (sx, sy) in front_mask:
            put(img, sx, sy, straw[0])

    # Render 4px-thick braided leather lead with alternating diagonal plait highlights
    for (x, y), (s_val, side) in lead_pixels.items():
        if is_mask_boundary(lead_mask, x, y):
            put(img, x, y, wood[0])
            continue

        knot = int(math.floor(s_val * 1.15))
        if knot % 2 == 0:
            if side <= 0.1:
                col = wood[6] if side < -0.3 else wood[5]
            else:
                col = wood[3]
        else:
            if side >= -0.1:
                col = wood[5] if side > 0.3 else wood[4]
            else:
                col = wood[2]
        put(img, x, y, col)

    # Heavy steel swivel snap clasp at the trailing front end (x=24..28, y=26..29)
    clasp_pts = {
        (24, 27): steel[0], (24, 28): steel[0],
        (25, 26): steel[0], (25, 27): steel[5], (25, 28): steel[3], (25, 29): steel[0],
        (26, 26): steel[0], (26, 27): steel[6], (26, 28): steel[0], (26, 29): steel[0],
        (27, 26): steel[0], (27, 27): steel[5], (27, 28): steel[4], (27, 29): steel[0],
        (28, 27): steel[0], (28, 28): steel[0],
    }
    for (cx_p, cy_p), ccol in clasp_pts.items():
        put(img, cx_p, cy_p, ccol)

    return img


def draw_paddle_leaf_table() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under table legs and low hanging left paddle leaf
    fill_ellipse(img, 19.5, 28.5, 11.5, 2.0, asphalt[1])
    fill_ellipse(img, 8.5, 28.5, 4.2, 1.5, asphalt[1])
    fill_rect(img, 12, 28, 16, 29, asphalt[0])
    fill_rect(img, 26, 28, 30, 29, asphalt[0])
    fill_rect(img, 15, 25, 19, 25, asphalt[0])
    fill_rect(img, 23, 25, 27, 25, asphalt[0])

    # 2. Back pine legs (partially visible beneath apron)
    for lx in (15, 24):
        vline(img, lx, 16, 25, cha[0])
        vline(img, lx + 1, 16, 24, cha[3])
        vline(img, lx + 2, 16, 24, cha[2])
        vline(img, lx + 3, 16, 25, cha[0])
        hline(img, lx, lx + 3, 25, cha[0])

    # Lower horizontal stretcher rail connecting leg pairs
    hline(img, 14, 27, 23, cha[0])
    hline(img, 15, 26, 24, cha[4])
    put(img, 15, 24, cha[3])
    put(img, 26, 24, cha[3])
    hline(img, 14, 27, 25, cha[0])

    # 3. Swing-out wooden gate/bracket supporting the raised right paddle leaf
    # Diagonal wooden brace arm from right leg/apron (29, 22) up to underside of raised leaf (38, 15)
    bracket_mask: set[tuple[int, int]] = set()
    for bx in range(29, 40):
        y_arm = int(round(22.0 - (bx - 29) * (6.5 / 9.0)))
        for by in range(15, y_arm + 2):
            if by <= y_arm + 1 and (by >= y_arm - 2 or by <= 17):
                bracket_mask.add((bx, by))
    for (bx, by) in bracket_mask:
        if is_mask_boundary(bracket_mask, bx, by):
            put(img, bx, by, cha[0])
        else:
            put(img, bx, by, cha[2] if by <= 16 else cha[3])

    # 4. Recessed front apron under the narrow central tabletop
    hline(img, 13, 28, 16, cha[2])
    hline(img, 13, 28, 17, cha[3])
    hline(img, 15, 21, 17, cha[4])
    hline(img, 13, 28, 18, cha[0])

    # 5. Sturdy front pine legs (Front-left leg x=12..15, Front-right leg x=26..29, down to y=29)
    for lx in (12, 26):
        vline(img, lx, 15, 29, cha[0])
        vline(img, lx + 1, 16, 28, cha[5])
        vline(img, lx + 2, 16, 28, cha[3] if lx == 26 else cha[4])
        vline(img, lx + 3, 15, 29, cha[0])
        # Under-top overhang shadow & subtle turned foot cuff
        put(img, lx + 1, 16, cha[3])
        put(img, lx + 2, 16, cha[2])
        put(img, lx + 1, 27, cha[4])
        put(img, lx + 2, 27, cha[2])
        hline(img, lx, lx + 3, 29, cha[0])

    # Cast contact shadow onto the front-left leg where the folded-down leaf rests against it
    vline(img, 13, 17, 26, cha[2])
    vline(img, 14, 17, 25, cha[3])

    # 6. Central narrow pine tabletop (x=12..29, top plane y=7..13, front thickness y=14..15)
    hline(img, 12, 29, 7, cha[0])
    for ty in range(8, 14):
        put(img, 12, ty, cha[0])
        for tx in range(13, 29):
            col = cha[7] if (ty == 8 and tx < 26) or (tx == 13 and ty < 12) else cha[6]
            # Warm pine wood grain lines and small knot
            if (ty == 10 and 15 <= tx <= 23) or (ty == 12 and 19 <= tx <= 27):
                col = cha[5]
            if (tx, ty) == (21, 10):
                col = cha[4]
            put(img, tx, ty, col)
        put(img, 29, ty, cha[0])
    # Front board thickness of central tabletop
    put(img, 12, 14, cha[0])
    hline(img, 13, 28, 14, cha[4])
    hline(img, 13, 20, 14, cha[5])
    put(img, 29, 14, cha[0])
    hline(img, 12, 29, 15, cha[0])

    # 7. Right paddle-shaped folding leaf, RAISED level with the top (x=30..45, centered on y=10.5)
    # Pinched neck at hinge (x=30..32: y=8..12) -> flaring shoulders -> broad rounded paddle blade (y=5..15)
    right_profile: dict[int, tuple[int, int]] = {
        30: (8, 12),
        31: (8, 12),
        32: (8, 12),
        33: (7, 13),
        34: (6, 14),
        35: (5, 15),
        36: (5, 15),
        37: (5, 15),
        38: (5, 15),
        39: (5, 15),
        40: (5, 15),
        41: (5, 15),
        42: (5, 15),
        43: (6, 14),
        44: (7, 13),
        45: (9, 11),
    }

    for rx_p, (yt, yb) in right_profile.items():
        # Top outline
        put(img, rx_p, yt, cha[0])
        if rx_p == 45:
            for py in range(yt, yb + 1):
                put(img, rx_p, py, cha[0])
            put(img, rx_p, yb + 1, cha[0])
            put(img, rx_p, yb + 2, cha[0])
            continue

        # Top surface plane of raised paddle leaf (flush and level with central pine top!)
        for py in range(yt + 1, yb + 1):
            col = cha[6]
            if py == yt + 1 and rx_p <= 42:
                col = cha[7]
            elif rx_p >= 43 and py >= yb - 1:
                col = cha[5]
            # Matching pine grain streaks across raised paddle blade
            if (py == 9 and 34 <= rx_p <= 42) or (py == 12 and 36 <= rx_p <= 43) or (py == 10 and 30 <= rx_p <= 33):
                col = cha[5]
            if (rx_p, py) in ((39, 9), (40, 9)):
                col = cha[4]
            put(img, rx_p, py, col)

        # Connect stepped shoulder outlines cleanly so there are zero diagonal outline gaps
        if rx_p - 1 in right_profile:
            prev_yt, prev_yb = right_profile[rx_p - 1]
            if yt < prev_yt:
                vline(img, rx_p, yt, prev_yt, cha[0])
            if prev_yt < yt:
                vline(img, rx_p - 1, prev_yt, yt, cha[0])

        # Front 2px board thickness below top plane (yb+1 = wood edge, yb+2 = bottom outline)
        put(img, rx_p, yb + 1, cha[4] if rx_p < 41 else cha[3])
        put(img, rx_p, yb + 2, cha[0])
        if rx_p - 1 in right_profile:
            _, prev_yb = right_profile[rx_p - 1]
            if yb > prev_yb:
                vline(img, rx_p - 1, prev_yb + 2, yb + 2, cha[0])
            elif yb < prev_yb:
                vline(img, rx_p, yb + 2, prev_yb + 2, cha[0])

    # Small steel flush hinges at the right leaf joint (x=29..30)
    for hy in (9, 11):
        put(img, 29, hy, steel[2])
        put(img, 30, hy, steel[6])

    # 8. Left paddle-shaped folding leaf, FOLDED DOWN against the front-left leg (x=2..12, y=9..27)
    # Narrow hinged neck at top (y=9..12, x=9..12) flaring into broad rounded paddle blade (y=16..24, x=2..12)
    # Resting directly against the front-left leg (x=12..15)
    left_profile: dict[int, tuple[int, int]] = {
        9: (9, 12),
        10: (9, 12),
        11: (8, 12),
        12: (8, 12),
        13: (7, 12),
        14: (5, 12),
        15: (4, 12),
        16: (3, 12),
        17: (2, 12),
        18: (2, 12),
        19: (2, 12),
        20: (2, 12),
        21: (2, 12),
        22: (2, 12),
        23: (2, 12),
        24: (3, 12),
        25: (3, 11),
        26: (4, 10),
        27: (6, 9),
    }

    left_mask: set[tuple[int, int]] = set()
    for ly, (xl, xr) in left_profile.items():
        for lx_p in range(xl, xr + 1):
            left_mask.add((lx_p, ly))

    for (lx_p, ly) in left_mask:
        if is_mask_boundary(left_mask, lx_p, ly):
            put(img, lx_p, ly, cha[0])
            continue

        xl, xr = left_profile[ly]
        # Angled hanging pine paddle face: 1 shade darker than top plane (cha[5] base, cha[6] top-left bevel)
        if lx_p == xr - 1:
            # Visible right board-thickness edge pressing against the front leg
            col = cha[3]
        elif lx_p <= xl + 1 and ly <= 23:
            col = cha[6]
        elif ly <= 13:
            col = cha[6] if lx_p <= xl + 1 else cha[5]
        else:
            col = cha[5] if lx_p < xr - 2 else cha[4]

        # Vertical pine wood grain streaks & small knot on the hanging paddle blade
        if (lx_p == 5 and 16 <= ly <= 23) or (lx_p == 8 and 14 <= ly <= 22):
            col = cha[4]
        if (lx_p, ly) == (7, 20):
            col = cha[3]

        put(img, lx_p, ly, col)

    # Small steel hinge knuckles at top of the folded-down left leaf (x=11..12, y=9, 11)
    for hy in (9, 11):
        put(img, 11, hy, steel[5])
        put(img, 12, hy, steel[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cedar-berry-masher", (32, 32), draw_cedar_berry_masher()),
        ("fa-hound-leash-basket", (32, 32), draw_hound_leash_basket()),
        ("fa-paddle-leaf-table", (48, 32), draw_paddle_leaf_table()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        sprite_img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()