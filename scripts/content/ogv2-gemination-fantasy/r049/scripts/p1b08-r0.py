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


def build_spyglass_case() -> Image.Image:
    """32x16: Mahogany case open on sand, stepped brass spyglass in red felt, two broad catches."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(101)

    cha = PAL["cha"]
    red = PAL["red"]
    yel = PAL["yellow"]
    gls = PAL["glass"]
    crm = PAL["cream"]
    sol = PAL["soil"]

    # 1. Sand drift bed & soft contact shadow around/under the mahogany case
    sand_spans = {
        9: [(1, 3)],
        10: [(0, 3), (28, 30)],
        11: [(0, 3), (28, 31)],
        12: [(0, 31)],
        13: [(0, 31)],
        14: [(1, 30)],
        15: [(2, 14), (16, 29)],
    }
    for y, spans in sand_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                if x < 5 and y <= 13:
                    col = crm[5] if (x + y) % 3 == 0 else crm[4]
                elif x > 27:
                    col = crm[2] if (x + y) % 2 == 0 else crm[3]
                else:
                    col = crm[4] if rng.random() < 0.55 else crm[3]
                px(img, x, y, col)

    # Sand outer edge shading & sunlit highlights
    for x in range(0, 3):
        px(img, x, 13, crm[3])
    px(img, 0, 10, crm[3])
    px(img, 1, 9, crm[3])
    px(img, 1, 11, crm[6])
    px(img, 2, 10, crm[5])
    px(img, 30, 10, crm[1])
    px(img, 31, 11, crm[1])
    px(img, 31, 13, crm[1])
    for x in range(2, 30):
        if img.getpixel((x, 15))[3] == 255:
            px(img, x, 15, crm[2] if x > 20 else crm[3])
    for x in (4, 8, 12, 18, 23):
        px(img, x, 15, crm[5])

    # Opaque contact shadow immediately beneath & right of case
    hline(img, 3, 28, 14, sol[1])
    hline(img, 5, 26, 14, sol[0])
    px(img, 2, 14, crm[1])
    px(img, 29, 14, sol[1])
    px(img, 29, 13, sol[1])
    px(img, 29, 12, sol[2])
    for x in (6, 7, 11, 19, 24, 25):
        if img.getpixel((x, 15))[3] == 255:
            px(img, x, 15, crm[1])

    # 2. Open hinged mahogany lid at back (y = 0..3, x = 3..28)
    hline(img, 4, 27, 0, cha[0])
    for y in (1, 2, 3):
        px(img, 3, y, cha[0])
        px(img, 28, y, cha[0])
    # Lid mahogany frame & recessed red felt lid lining
    hline(img, 4, 17, 1, cha[5])
    hline(img, 18, 27, 1, cha[4])
    px(img, 4, 2, cha[4])
    px(img, 27, 2, cha[2])
    hline(img, 5, 26, 2, red[1])
    hline(img, 8, 20, 2, red[2])
    px(img, 4, 3, cha[3])
    hline(img, 5, 17, 3, cha[3])
    hline(img, 18, 26, 3, cha[2])
    px(img, 27, 3, cha[1])

    # Upper lid brass strike plates matching the front catches
    for cx in (7, 21):
        hline(img, cx, cx + 3, 0, yel[0])
        px(img, cx, 1, yel[4])
        px(img, cx + 1, 1, yel[3])
        px(img, cx + 2, 1, yel[3])
        px(img, cx + 3, 1, yel[1])

    # 3. Hinge seam & lower mahogany case top plane (y = 4..10, x = 2..29)
    px(img, 3, 4, cha[0])
    hline(img, 4, 16, 4, cha[4])
    hline(img, 17, 27, 4, cha[3])
    px(img, 28, 4, cha[0])
    # Brass hinges
    for hx in (9, 21):
        px(img, hx, 3, yel[4])
        px(img, hx + 1, 3, yel[2])
        px(img, hx, 4, yel[3])
        px(img, hx + 1, 4, yel[1])

    # Mahogany outer side walls & red felt interior tray (y = 5..9)
    for y in range(5, 10):
        px(img, 2, y, cha[0])
        px(img, 3, y, cha[5] if y < 8 else cha[4])
        px(img, 28, y, cha[2] if y < 8 else cha[1])
        px(img, 29, y, cha[0])

    # Plush red felt interior bed (x = 4..27, y = 5..9)
    rect(img, 4, 5, 27, 9, red[2])
    hline(img, 4, 27, 5, red[1])
    vline(img, 4, 5, 9, red[1])
    hline(img, 6, 26, 6, red[3])
    hline(img, 6, 26, 8, red[3])
    hline(img, 5, 25, 9, red[3])
    for fx in (6, 7, 13, 14, 27):
        px(img, fx, 9, red[4])
    px(img, 27, 6, red[3])
    px(img, 27, 7, red[3])
    # Felt cradle notches & contact shadow in felt
    vline(img, 9, 5, 9, red[1])
    vline(img, 16, 5, 9, red[1])
    hline(img, 5, 10, 8, red[1])
    hline(img, 11, 26, 9, red[0])

    # 4. Stepped brass spyglass nestled in the red felt (x = 5..26)
    # Step 1: Narrow eyepiece drawtube (x = 5..10, y = 6..7, 2px tall)
    px(img, 5, 6, yel[5])
    px(img, 5, 7, yel[1])
    for x in range(6, 11):
        px(img, x, 6, yel[4] if x > 7 else yel[5])
        px(img, x, 7, yel[2] if x < 9 else yel[1])

    # Step 2: Middle brass drawtube (x = 11..17, y = 6..8, 3px tall)
    px(img, 11, 6, yel[5])
    px(img, 11, 7, yel[3])
    px(img, 11, 8, yel[0])
    for x in range(12, 18):
        px(img, x, 6, yel[5] if x < 15 else yel[4])
        px(img, x, 7, yel[3])
        px(img, x, 8, yel[1])

    # Step 3: Main wide objective barrel & sun-hood (x = 18..26, y = 5..8, 4px tall)
    px(img, 18, 5, yel[5])
    px(img, 18, 6, yel[4])
    px(img, 18, 7, yel[2])
    px(img, 18, 8, yel[0])
    for x in range(19, 24):
        px(img, x, 5, yel[5] if x < 22 else yel[4])
        px(img, x, 6, yel[3])
        px(img, x, 7, yel[2])
        px(img, x, 8, yel[0])
    # Objective stepped brass collar at x = 24
    px(img, 24, 5, yel[5])
    px(img, 24, 6, yel[4])
    px(img, 24, 7, yel[2])
    px(img, 24, 8, yel[0])
    # Objective bezel & glinting glass lens at x = 25..26
    px(img, 25, 5, yel[4])
    px(img, 26, 5, yel[1])
    px(img, 25, 6, gls[6])
    px(img, 26, 6, gls[4])
    px(img, 25, 7, gls[3])
    px(img, 26, 7, gls[1])
    px(img, 25, 8, yel[1])
    px(img, 26, 8, yel[0])

    # 5. Front mahogany near rim & front vertical face (y = 10..13, x = 2..29)
    px(img, 2, 10, cha[0])
    hline(img, 3, 17, 10, cha[5])
    hline(img, 18, 28, 10, cha[4])
    px(img, 29, 10, cha[0])

    px(img, 2, 11, cha[0])
    hline(img, 3, 16, 11, cha[3])
    hline(img, 17, 28, 11, cha[2])
    px(img, 29, 11, cha[0])
    # Subtle mahogany woodgrain highlights
    hline(img, 4, 6, 11, cha[4])
    hline(img, 12, 15, 11, cha[4])

    px(img, 2, 12, cha[0])
    hline(img, 3, 15, 12, cha[2])
    hline(img, 16, 28, 12, cha[1])
    px(img, 29, 12, cha[0])

    hline(img, 3, 28, 13, cha[0])

    # 6. Two broad brass catches on the near edge (x = 7..10 and x = 21..24, y = 10..12)
    for cx in (7, 21):
        # Top flange gripping the near mahogany edge
        px(img, cx, 10, yel[5])
        px(img, cx + 1, 10, yel[5])
        px(img, cx + 2, 10, yel[4])
        px(img, cx + 3, 10, yel[3])
        # Broad front catch plate & central clasp keyhole
        px(img, cx, 11, yel[4])
        px(img, cx + 1, 11, yel[1])
        px(img, cx + 2, 11, yel[2])
        px(img, cx + 3, 11, yel[3])
        # Catch lower bevel & brass outline
        px(img, cx, 12, yel[2])
        px(img, cx + 1, 12, yel[0])
        px(img, cx + 2, 12, yel[0])
        px(img, cx + 3, 12, yel[1])

    return img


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
        # Taper slightly toward ankle, flare at knee and scrolled foot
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
    # Cork stopper (2px tall on hero, 1-2px on side bottles)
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
            # 6px wide: x0 | x0+1..x0+2 front-left face | x0+3 corner ridge | x0+4 shaded right face | x1
            px(img, x0 + 1, y, org[4])
            px(img, x0 + 2, y, org[3])
            px(img, x0 + 3, y, org[4] if y < y_b0 + 2 else org[2])
            px(img, x0 + 4, y, org[1])
        else:
            # 5px wide: x0 | x0+1 lit face | x0+2 mid face | x0+3 shaded side face | x1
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
    # Back-center foot shadow
    hline(img, 13, 18, 43, pav[0])
    hline(img, 14, 17, 42, ink[0])
    # Left front foot shadow
    hline(img, 2, 7, 46, pav[0])
    hline(img, 3, 6, 46, ink[0])
    hline(img, 2, 7, 45, ink[0])
    # Right front foot shadow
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
                # Central teak stretcher finial medallion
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
                # Check 4-neighbor boundary for clean blue[0] outline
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
                # Dark recessed interior bowl well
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
                # Upward-arching rim separating outer blue dome from open concave interior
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
                    # Tilted brass equatorial rim of the open upper dome
                    if edge:
                        px(img, x, y, yel[0])
                    else:
                        px(img, x, y, yel[5] if x < 13 else (yel[4] if x < 19 else yel[2]))
                elif y > y_rim:
                    # Open concave cork/wood hollow inside the tipped-back upper hemisphere
                    if edge:
                        px(img, x, y, wood[0])
                    elif y < y_rim + 1.8:
                        px(img, x, y, dw[0])
                    else:
                        px(img, x, y, wood[2] if x > 16 else wood[1])
                else:
                    # Outer blue sea spherical dome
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
                # Brass inner front rim
                px(img, x, y_inner, yel[4] if x < 16 else yel[2])
                for y in range(y_inner + 1, y_outer + 1):
                    px(img, x, y, ced[4] if x < 15 else ced[3])
            # Front vertical thickness of the teak horizon ring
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
    # Outward carved cabriole toe scrolls on left & right feet
    px(img, 2, 44, wood[0])
    px(img, 3, 44, ced[5])
    px(img, 2, 45, wood[0])
    px(img, 29, 44, wood[0])
    px(img, 28, 44, wood[3])
    px(img, 29, 45, wood[0])

    return img


def draw_oar_blade(
    img: Image.Image, x_base: float, y_base: float, x_tip: float, y_tip: float
) -> None:
    """Draws a graduated wooden oar with shaft, brass socket collar, flaring throat, and spine-bevelled paddle."""
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    yel = PAL["yellow"]

    dx_ab = x_tip - x_base
    dy_ab = y_tip - y_base
    length = math.hypot(dx_ab, dy_ab)
    ux, uy = dx_ab / length, dy_ab / length
    # Right-pointing perpendicular unit vector (since uy < 0, -uy > 0)
    vx, vy = -uy, ux

    w, h = img.size
    mask = {}
    for y in range(0, int(y_base) + 2):
        for x in range(w):
            px_c, py_c = x + 0.5 - x_base, y + 0.5 - y_base
            s = px_c * ux + py_c * uy
            t = s / length
            if t < -0.02 or t > 1.0:
                continue
            d = px_c * vx + py_c * vy
            if t < 0.22:
                hw = 1.15
            elif t < 0.44:
                ut = (t - 0.22) / 0.22
                hw = 1.15 + (2.92 - 1.15) * ut
            elif t <= 0.88:
                hw = 2.92
            else:
                ut = (t - 0.88) / 0.12
                hw = 2.92 * math.sqrt(max(0.0, 1.0 - 0.72 * ut * ut))
            if abs(d) <= hw:
                mask[(x, y)] = (t, d, hw)

    for (x, y), (t, d, _) in mask.items():
        edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny <= int(y_base) and (nx, ny) not in mask:
                edge = True
                break
        if edge:
            px(img, x, y, yel[0] if t < 0.13 else ced[0])
        else:
            if t < 0.13:
                px(img, x, y, yel[4] if d <= 0 else yel[2])
            elif 0.77 <= t <= 0.85:
                # Painted mahogany nautical oar-tip stripe
                px(img, x, y, flw[4] if d < 0 else flw[2])
            elif t >= 0.36:
                if abs(d) < 0.55:
                    px(img, x, y, ced[6])
                elif d < 0:
                    px(img, x, y, ced[6] if t > 0.86 else ced[5])
                else:
                    px(img, x, y, ced[3] if d < 1.35 else ced[2])
            else:
                px(img, x, y, ced[5] if d <= 0 else ced[3])


def build_oar_blade_keyboard() -> Image.Image:
    """48x32: Five graduated wooden oar blades fanning up behind a squat navy organ, ivory keys, red bellows."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    pav = PAL["pavement"]
    nav = PAL["navy"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    wht = PAL["white"]
    kur = PAL["kuro"]
    red = PAL["red"]
    wood = PAL["wood"]

    # 1. Soft opaque contact shadow under the squat organ & bellows (y = 30)
    hline(img, 4, 43, 30, pav[0])
    hline(img, 5, 11, 30, ink[0])
    hline(img, 14, 33, 30, ink[0])
    hline(img, 36, 42, 30, ink[0])
    px(img, 4, 29, pav[0])
    px(img, 43, 29, pav[0])

    # 2. Five graduated wooden oar blades fanning symmetrically up behind the organ
    oars = [
        (11.0, 14.0, 4.5, 6.0),   # Far-left short oar
        (17.5, 13.5, 14.0, 3.0),  # Mid-left medium oar
        (23.5, 13.0, 23.5, 1.0),  # Center tall master oar
        (29.5, 13.5, 33.0, 3.0),  # Mid-right medium oar
        (36.0, 14.0, 42.5, 6.0),  # Far-right short oar
    ]
    for xb, yb, xt, yt in oars:
        draw_oar_blade(img, xb, yb, xt, yt)

    # 3. Squat navy organ upper cabinet — 3/4 top plane (y = 13..17, x = 6..41)
    hline(img, 7, 40, 13, nav[0])
    # Brass mounting sockets along the back edge where the 5 oar shafts seat into the organ
    for sx in (10, 16, 22, 28, 35):
        px(img, sx, 13, yel[0])
        px(img, sx + 1, 13, yel[4])
        px(img, sx + 2, 13, yel[2])
        px(img, sx + 3, 13, yel[0])

    for y in (14, 15, 16):
        px(img, 6, y, nav[0])
        px(img, 41, y, nav[0])
    hline(img, 7, 25, 14, nav[5])
    hline(img, 26, 40, 14, nav[4])
    hline(img, 7, 22, 15, nav[4])
    hline(img, 23, 35, 15, nav[3])
    hline(img, 36, 40, 15, nav[2])
    hline(img, 7, 20, 16, nav[3])
    hline(img, 21, 40, 16, nav[2])
    # Brass corner brackets on top deck
    for bx, col_hi, col_lo in ((7, yel[5], yel[3]), (39, yel[4], yel[2])):
        px(img, bx, 14, col_hi)
        px(img, bx + 1, 14, col_lo)
        px(img, bx, 15, col_lo)

    # Front overhang molding of top lid (y = 17)
    px(img, 5, 17, nav[0])
    hline(img, 6, 24, 17, nav[5])
    hline(img, 25, 41, 17, nav[3])
    px(img, 42, 17, nav[0])

    # Recessed draw-stop rail above keyboard (y = 18)
    px(img, 5, 18, nav[0])
    hline(img, 6, 41, 18, nav[1])
    px(img, 42, 18, nav[0])
    for kx in (11, 15, 20, 27, 32, 36):
        px(img, kx, 18, crm[5])
        px(img, kx + 1, 18, yel[3])

    # 4. Left & right squat navy cheek blocks framing the keyboard (y = 19..23)
    # Left cheek arm (x = 5..8)
    for y in range(19, 24):
        px(img, 5, y, nav[0])
        px(img, 6, y, nav[4] if y < 21 else nav[3])
        px(img, 7, y, nav[4] if y == 19 else nav[2])
        px(img, 8, y, nav[0] if y > 20 else nav[1])
    px(img, 6, 21, yel[4])
    px(img, 7, 21, yel[2])

    # Right cheek arm (x = 39..42 -> shifted to x = 40..42? Let's make keyboard 8 broad 3px keys on x = 9..39, right cheek x = 40..43!)
    # Widen top rail 1px on right to x = 43 so left (5..8, 4px) & right (40..43, 4px) frame x = 9..39 (31px) symmetrically
    px(img, 41, 13, nav[0])
    for y in (14, 15, 16):
        px(img, 41, y, nav[2])
        px(img, 42, y, nav[0])
    px(img, 42, 17, nav[3])
    px(img, 43, 17, nav[0])
    px(img, 42, 18, nav[1])
    px(img, 43, 18, nav[0])

    for y in range(19, 24):
        px(img, 40, y, nav[1])
        px(img, 41, y, nav[3] if y == 19 else nav[2])
        px(img, 42, y, nav[2] if y == 19 else nav[1])
        px(img, 43, y, nav[0])
    px(img, 41, 21, yel[3])
    px(img, 42, 21, yel[1])

    # 5. Broad ivory keys across the front (x = 9..39: eight 3px-wide keys + seven 1px dividers = 31px)
    for k in range(8):
        kx = 9 + k * 4
        # Top plane of broad ivory key (y = 19..21)
        for dx in range(3):
            x = kx + dx
            px(img, x, 19, crm[4] if k > 4 else crm[5])
            px(img, x, 20, wht[6] if (k < 4 and dx == 0) else crm[6])
            px(img, x, 21, crm[6] if k < 5 else crm[5])
            # Front vertical key lip (y = 22)
            px(img, x, 22, crm[3] if k < 5 else crm[2])
        # Divider groove to the right of key (except after 8th key)
        if k < 7:
            gx = kx + 3
            vline(img, gx, 19, 22, crm[0])

    # Raised dark ebony sharp/accidental keys on back half of keyboard (y = 19..20)
    # Leaves rows y = 21..22 showing the full 3px broad ivory key fronts cleanly
    for sx in (11, 15, 23, 27, 31, 39 - 4):
        if sx == 35:
            continue
        px(img, sx, 19, kur[3])
        px(img, sx + 1, 19, kur[1])
        px(img, sx, 20, kur[2])
        px(img, sx + 1, 20, kur[0])
    # Add 5th accidental at x = 31 and 6th at x = 35? Musical 2 + 3 pattern uses (11, 15) and (23, 27, 31): 5 sharps!

    # Navy keybed rail beneath the keys (y = 23, x = 5..43)
    px(img, 5, 23, nav[0])
    hline(img, 6, 24, 23, nav[3])
    hline(img, 25, 42, 23, nav[2])
    px(img, 43, 23, nav[0])
    # Brass center keybed escutcheon plate
    hline(img, 22, 26, 23, yel[3])
    px(img, 22, 23, yel[4])
    px(img, 26, 23, yel[1])

    # 6. Lower squat navy side legs/pedestals (y = 24..29)
    # Left pedestal (x = 5..11, flaring to x = 4..11 at y = 28..29)
    for y in range(24, 30):
        x_left = 4 if y >= 28 else 5
        px(img, x_left, y, nav[0])
        px(img, 11, y, nav[0])
        for x in range(x_left + 1, 11):
            if y == 29:
                col = nav[0]
            elif x <= x_left + 2:
                col = nav[4] if y == 28 else nav[3]
            else:
                col = nav[2] if y < 27 else nav[1]
            px(img, x, y, col)
    hline(img, 5, 10, 28, yel[3])

    # Right pedestal (x = 37..43, flaring to x = 37..44 at y = 28..29)
    for y in range(24, 30):
        x_right = 44 if y >= 28 else 43
        px(img, 37, y, nav[0])
        px(img, x_right, y, nav[0])
        for x in range(38, x_right):
            if y == 29:
                col = nav[0]
            elif x <= 39:
                col = nav[2]
            else:
                col = nav[1]
            px(img, x, y, col)
    hline(img, 38, 43, 28, yel[2])

    # 7. Pleated red bellows below (x = 12..36, y = 24..29)
    # Dark recess behind bellows zigzag teeth
    rect(img, 12, 24, 36, 29, nav[0])

    # Upper bellows frame crease (y = 24)
    hline(img, 13, 35, 24, red[0])
    for rx in (15, 24, 33):
        px(img, rx, 24, yel[3])

    # Pleat 1 protruding lit ridge (y = 25, x = 12..36)
    px(img, 12, 25, red[0])
    hline(img, 13, 21, 25, red[5])
    hline(img, 22, 30, 25, red[4])
    hline(img, 31, 35, 25, red[3])
    px(img, 36, 25, red[0])

    # Pleat 1 inward shaded valley (y = 26, indented x = 13..35 for zigzag bellows silhouette)
    px(img, 13, 26, red[0])
    hline(img, 14, 24, 26, red[2])
    hline(img, 25, 34, 26, red[1])
    px(img, 35, 26, red[0])

    # Pleat 2 protruding lit ridge (y = 27, x = 12..36)
    px(img, 12, 27, red[0])
    hline(img, 13, 20, 27, red[5])
    hline(img, 21, 29, 27, red[4])
    hline(img, 30, 35, 27, red[3])
    px(img, 36, 27, red[0])

    # Pleat 2 inward shaded valley (y = 28, indented x = 13..35)
    px(img, 13, 28, red[0])
    hline(img, 14, 23, 28, red[2])
    hline(img, 24, 34, 28, red[1])
    px(img, 35, 28, red[0])

    # Bottom wooden & brass bellows board (y = 29, x = 13..35)
    px(img, 13, 29, wood[0])
    hline(img, 14, 22, 29, wood[4])
    hline(img, 23, 25, 29, yel[3])
    hline(img, 26, 34, 29, wood[2])
    px(img, 35, 29, wood[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-brass-spyglass-case", 32, 16, build_spyglass_case()),
        ("fa-captains-cork-globe", 32, 48, build_captains_cork_globe()),
        ("fa-oar-blade-keyboard", 48, 32, build_oar_blade_keyboard()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()