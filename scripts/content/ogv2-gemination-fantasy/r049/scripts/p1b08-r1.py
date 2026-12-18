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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_curved_teak_leg(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    half_w: float,
    right_side: bool,
    back_leg: bool = False,
) -> None:
    wood = PAL["wood"]
    ced = PAL["cedar"]
    w, h = img.size
    samples = []
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        by = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        r = half_w * (1.08 - 0.25 * math.sin(math.pi * t))
        if t > 0.86:
            r += 0.55 * ((t - 0.86) / 0.14)
        samples.append((bx, by, r, t))

    mask = {}
    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            best_d = 999.0
            best_s = None
            for bx, by, r, t in samples:
                d = math.hypot(cx - bx, cy - by) - r
                if d < best_d:
                    best_d = d
                    best_s = (bx, by, r, t)
            if best_d <= 0.0 and best_s is not None:
                mask[(x, y)] = best_s

    for (x, y), (bx, _, _, _) in mask.items():
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, wood[0])
        else:
            rel_x = (x + 0.5) - bx
            if back_leg:
                col = wood[3] if rel_x < 0 else wood[1]
            elif not right_side:
                if rel_x < -0.25:
                    col = ced[5]
                elif rel_x < 0.45:
                    col = wood[5]
                else:
                    col = wood[3]
            else:
                if rel_x < -0.25:
                    col = wood[5]
                elif rel_x < 0.45:
                    col = wood[3]
                else:
                    col = wood[2]
            px(img, x, y, col)


def draw_square_rum_bottle(
    img: Image.Image, x0: int, y_top: int, width: int, height: int, front_hero: bool = False
) -> None:
    """Draws a 3/4 square-shouldered amber rum bottle with tan cork stopper and cream label."""
    org = PAL["orange"]
    yel = PAL["yellow"]
    gls = PAL["glass"]
    stw = PAL["straw"]
    crm = PAL["cream"]
    red = PAL["red"]
    wht = PAL["white"]

    x1 = x0 + width - 1
    c_x0 = x0 + 1
    c_x1 = x1 - 1
    px(img, c_x0, y_top, stw[5])
    for x in range(c_x0 + 1, c_x1):
        px(img, x, y_top, stw[4])
    px(img, c_x1, y_top, stw[1])

    y_neck = y_top + 1
    if front_hero:
        px(img, c_x0, y_top + 1, stw[4])
        for x in range(c_x0 + 1, c_x1):
            px(img, x, y_top + 1, stw[3])
        px(img, c_x1, y_top + 1, stw[0])
        y_neck = y_top + 2

    # Glass neck ring
    px(img, c_x0, y_neck, gls[6])
    for x in range(c_x0 + 1, c_x1):
        px(img, x, y_neck, gls[3])
    px(img, c_x1, y_neck, gls[1])

    # Square shoulder top bevel plane (3/4 top face of square bottle)
    y_sh = y_neck + 1
    px(img, x0, y_sh, org[0])
    px(img, x0 + 1, y_sh, yel[5])
    for x in range(x0 + 2, x1 - 1):
        px(img, x, y_sh, org[4])
    px(img, x1 - 1, y_sh, org[2])
    px(img, x1, y_sh, org[0])

    # Vertical square-faceted amber glass body
    y_b0 = y_sh + 1
    y_b1 = y_top + height - 1
    for y in range(y_b0, y_b1 + 1):
        px(img, x0, y, org[0])
        px(img, x1, y, org[0])
        if front_hero:
            px(img, x0 + 1, y, org[4])
            px(img, x0 + 2, y, org[3])
            px(img, x0 + 3, y, org[4] if y < y_b0 + 2 else org[2])
            px(img, x0 + 4, y, org[1])
        else:
            px(img, x0 + 1, y, org[4])
            px(img, x0 + 2, y, org[3])
            px(img, x0 + 3, y, org[1])

    # Bright glass specular highlight on upper-left shoulder edge
    px(img, x0 + 1, y_b0, wht[6])
    if y_b0 + 1 <= y_b1:
        px(img, x0 + 1, y_b0 + 1, org[5])

    # Parchment rum label on front plane
    ly0 = y_b0 + 2
    if front_hero and ly0 + 2 <= y_b1:
        for ly in range(ly0, ly0 + 3):
            px(img, x0 + 1, ly, crm[6] if ly == ly0 else crm[5])
            px(img, x0 + 2, ly, crm[5] if ly == ly0 else crm[4])
            px(img, x0 + 3, ly, crm[3])
        px(img, x0 + 2, ly0 + 1, red[3])
    elif ly0 + 1 <= y_b1:
        px(img, x0 + 1, ly0, crm[5])
        px(img, x0 + 2, ly0, crm[4])
        px(img, x0 + 1, ly0 + 1, crm[4])
        px(img, x0 + 2, ly0 + 1, crm[3])


def build_captains_cork_globe() -> Image.Image:
    """32x48: Blue sea globe open on 3 curved teak legs, upper dome tipped back above 3 square rum bottles."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    ink = PAL["ink"]
    pav = PAL["pavement"]
    blu = PAL["blue"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    stw = PAL["straw"]
    wht = PAL["white"]

    # 1. Ground contact shadows under the three feet (opaque pixels only)
    hline(img, 13, 18, 43, pav[0])
    hline(img, 14, 17, 42, ink[0])
    hline(img, 2, 7, 46, pav[0])
    hline(img, 3, 6, 46, ink[0])
    hline(img, 2, 7, 45, ink[0])
    hline(img, 24, 29, 46, pav[0])
    hline(img, 25, 28, 46, ink[0])
    hline(img, 24, 29, 45, ink[0])

    # 2. Third (back-center) curved teak leg (y = 33..42)
    draw_curved_teak_leg(
        img,
        p0=(15.5, 33.0),
        p1=(12.2, 36.2),
        p2=(17.6, 39.4),
        p3=(15.2, 42.0),
        half_w=1.45,
        right_side=True,
        back_leg=True,
    )

    # 3. Lower circular teak stretcher shelf/ring joining the tripod (y = 36..40, x = 5..26)
    for y in range(36, 41):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 38.2) / 2.1
            r2 = dx * dx + dy * dy
            if 0.36 <= r2 <= 1.05:
                if r2 > 0.80 or r2 < 0.48:
                    px(img, x, y, wood[0])
                else:
                    px(img, x, y, ced[4] if x < 15 else wood[3])
            elif r2 < 0.22:
                px(img, x, y, wood[0] if r2 > 0.13 else (yel[3] if x <= 15 else yel[1]))

    # 4. Lower blue sea globe bowl (y = 24..34, x = 6..25)
    cork_south = {
        (10, 28), (11, 28), (12, 28), (11, 29), (12, 29), (13, 29), (12, 30),
        (18, 27), (19, 27), (19, 28), (20, 28), (19, 29),
    }
    for y in range(24, 35):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 24.5) / 9.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - 15.5) / 9.6
                    ndy = (ny - 24.5) / 9.8
                    if ny >= 24 and (ndx * ndx + ndy * ndy > 1.0):
                        edge = True
                        break
                if edge:
                    px(img, x, y, blu[0])
                elif (x, y) in cork_south:
                    px(img, x, y, stw[4] if x < 14 else stw[3])
                else:
                    ld = math.hypot(x - 10.5, y - 26.0)
                    if ld < 3.6:
                        col = blu[4]
                    elif ld < 7.2:
                        col = blu[3]
                    elif ld < 10.8:
                        col = blu[2]
                    else:
                        col = blu[1]
                    if y == 30 and x % 2 == 0 and col != blu[1]:
                        col = blu[2]
                    px(img, x, y, col)

    # Brass bottom meridian pivot cap under the bowl
    hline(img, 14, 17, 34, yel[0])
    px(img, 14, 33, yel[3])
    px(img, 15, 33, yel[4])
    px(img, 16, 33, yel[2])
    px(img, 17, 33, yel[1])

    # 5. Back half of wooden equatorial horizon ring & dark open bowl cavity (y = 17..24)
    for y in range(17, 25):
        for x in range(2, 30):
            odx = (x - 15.5) / 13.6
            ody = (y - 21.0) / 4.2
            or2 = odx * odx + ody * ody
            idx = (x - 15.5) / 9.6
            idy = (y - 20.6) / 3.3
            ir2 = idx * idx + idy * idy
            if ir2 <= 1.0:
                if ir2 > 0.80:
                    px(img, x, y, yel[3] if x < 15 else yel[1])
                else:
                    px(img, x, y, dw[2] if (x < 13 and y > 20) else dw[1])
            elif or2 <= 1.0:
                if or2 > 0.84:
                    px(img, x, y, wood[0])
                else:
                    col = ced[5] if x < 11 else (ced[4] if x < 20 else ced[3])
                    if (x + y) % 4 == 0:
                        col = ced[2]
                    px(img, x, y, col)

    # 6. Tipped-back upper blue sea hemisphere (y = 0..15, x = 6..25)
    cork_north = {
        (10, 5), (11, 5), (12, 5), (9, 6), (10, 6), (11, 6), (11, 7),
        (17, 4), (18, 4), (18, 5), (19, 5), (20, 5), (19, 6), (20, 6), (21, 7),
    }
    for y in range(2, 16):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 9.4) / 7.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                y_rim = 9.4 + 4.8 * (dx * dx)
                y_back = 15.3 - 1.2 * (dx * dx)
                if y > y_back + 0.5:
                    continue
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - 15.5) / 9.6
                    ndy = (ny - 9.4) / 7.8
                    ny_back = 15.3 - 1.2 * (ndx * ndx)
                    if ndx * ndx + ndy * ndy > 1.0 or ny > ny_back + 0.5:
                        edge = True
                        break
                if abs(y - y_rim) <= 0.75:
                    if edge:
                        px(img, x, y, yel[0])
                    else:
                        px(img, x, y, yel[5] if x < 13 else (yel[4] if x < 19 else yel[2]))
                elif y > y_rim:
                    if edge:
                        px(img, x, y, wood[0])
                    elif y < y_rim + 1.8:
                        px(img, x, y, dw[0])
                    else:
                        px(img, x, y, wood[2] if x > 16 else wood[1])
                else:
                    if edge:
                        px(img, x, y, blu[0])
                    elif (x, y) in cork_north:
                        px(img, x, y, stw[5] if x < 14 else stw[3])
                    else:
                        ld = math.hypot(x - 11.0, y - 4.8)
                        if ld < 2.2:
                            col = blu[5]
                        elif ld < 5.0:
                            col = blu[4]
                        elif ld < 8.4:
                            col = blu[3]
                        elif ld < 11.4:
                            col = blu[2]
                        else:
                            col = blu[1]
                        if y == 7 and x % 3 == 0 and col in (blu[3], blu[4]):
                            col = blu[2]
                        px(img, x, y, col)

    # Ocean specular gleam & top brass pole finial + right brass meridian arc
    px(img, 10, 4, wht[5])
    px(img, 15, 0, yel[4])
    px(img, 16, 0, yel[1])
    px(img, 15, 1, yel[5])
    px(img, 16, 1, yel[2])
    for my in range(5, 15):
        mx = 25 if 7 <= my <= 12 else 24
        px(img, mx, my, yel[3] if my < 10 else yel[2])
        px(img, mx + 1, my, yel[0])

    # Brass hinge brackets holding upper hemisphere tipped back
    for hx in (8, 22):
        vline(img, hx, 14, 17, yel[3] if hx < 15 else yel[2])
        vline(img, hx + 1, 14, 17, yel[0])

    # 7. Three square rum bottles standing inside the lower bowl
    draw_square_rum_bottle(img, x0=7, y_top=14, width=5, height=9, front_hero=False)
    draw_square_rum_bottle(img, x0=20, y_top=14, width=5, height=9, front_hero=False)
    draw_square_rum_bottle(img, x0=13, y_top=13, width=6, height=11, front_hero=True)

    # 8. Front arc of brass inner bezel & wooden teak equatorial horizon ring (occludes bottle bases)
    for x in range(2, 30):
        odx = (x - 15.5) / 13.6
        if abs(odx) <= 1.0:
            y_outer = int(round(21.0 + 4.2 * math.sqrt(max(0.0, 1.0 - odx * odx))))
            idx = (x - 15.5) / 9.6
            if abs(idx) <= 1.0:
                y_inner = int(round(20.6 + 3.3 * math.sqrt(max(0.0, 1.0 - idx * idx))))
                px(img, x, y_inner, yel[4] if x < 16 else yel[2])
                for y in range(y_inner + 1, y_outer + 1):
                    px(img, x, y, ced[4] if x < 15 else ced[3])
            px(img, x, y_outer, ced[3] if x < 14 else wood[4])
            px(img, x, y_outer + 1, wood[3] if x < 14 else wood[2])
            px(img, x, y_outer + 2, wood[0])

    px(img, 2, 21, wood[0])
    px(img, 2, 22, wood[0])
    px(img, 29, 21, wood[0])
    px(img, 29, 22, wood[0])

    # 9. Left & right curved cabriole teak legs (y = 24..45)
    draw_curved_teak_leg(
        img,
        p0=(5.2, 24.0),
        p1=(0.6, 28.2),
        p2=(8.2, 37.8),
        p3=(3.8, 44.5),
        half_w=1.55,
        right_side=False,
    )
    draw_curved_teak_leg(
        img,
        p0=(25.8, 24.0),
        p1=(30.4, 28.2),
        p2=(22.8, 37.8),
        p3=(27.2, 44.5),
        half_w=1.55,
        right_side=True,
    )
    px(img, 2, 44, wood[0])
    px(img, 3, 44, ced[5])
    px(img, 2, 45, wood[0])
    px(img, 29, 44, wood[0])
    px(img, 28, 44, wood[3])
    px(img, 29, 45, wood[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-captains-cork-globe", 32, 48, build_captains_cork_globe()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()