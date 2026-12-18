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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, col)


def draw_oval_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    outer_col: tuple[int, int, int, int],
    inner_col: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                px(img, x, y, inner_col)
            elif d <= 1.0:
                cur = img.getpixel((x, y))
                if cur != inner_col:
                    px(img, x, y, outer_col)


def draw_samara_wing(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    notch_y_top: int,
    is_front_facing: bool,
) -> None:
    """Draws a sculpted pale-elm samara (winged seed) backrest with notched apex, central nutlet and veins."""
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    mask: set[tuple[int, int]] = set()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slightly broader fan near upper-middle like an elm samara
            fan_scale = 1.0 - 0.10 * dy
            d = (dx / max(0.6, fan_scale)) ** 2 + dy ** 2
            if d <= 1.0:
                # Characteristic elm samara apical V-notch at top center
                if abs(x - cx) <= 1.1 and y <= notch_y_top + 1:
                    continue
                if abs(x - cx) <= 0.55 and y <= notch_y_top + 2:
                    continue
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_top_rim = (x, y - 1) not in mask or (x, y - 2) not in mask
        if is_edge:
            px(img, x, y, cedar[0])
        elif is_top_rim:
            # 3/4 top-plane carved elm rim thickness
            if x <= cx + 1:
                px(img, x, y, cedar[6])
            else:
                px(img, x, y, cedar[5])
        elif any((x + ox, y + oy) not in mask for ox, oy in ((-2, 0), (2, 0), (0, 2))):
            # Inner wooden bezel around the seed-wing membrane
            if x < cx and y < cy:
                px(img, x, y, cedar[5])
            elif x > cx + 2:
                px(img, x, y, cedar[3])
            else:
                px(img, x, y, cedar[4])
        else:
            # Translucent-look carved pale elm samara blade shaded from top-left
            light = (cx - x) / rx * 0.65 + (cy - y) / ry * 0.55
            if not is_front_facing:
                light -= 0.12
            if light > 0.28:
                col = cream[5]
            elif light > 0.0:
                col = cream[4]
            elif light > -0.30:
                col = straw[4]
            else:
                col = cream[3]
            px(img, x, y, col)

    # Radiating samara wing veins from central nutlet
    vein_angles = [-2.55, -2.15, -1.85, -1.25, -0.95, -0.55, 0.35, 2.75]
    for ang in vein_angles:
        for step in range(3, int(max(rx, ry)) + 1):
            vx = int(round(cx + math.cos(ang) * step * 1.05))
            vy = int(round(cy + math.sin(ang) * step * 0.78))
            if (vx, vy) in mask:
                # Keep inside membrane away from outer outline
                if all((vx + ox, vy + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    px(img, vx, vy, straw[2] if vx > cx else cedar[4])
                    if (vx - 1, vy) in mask and vx <= cx and step % 2 == 0:
                        if all((vx - 1 + ox, vy + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                            px(img, vx - 1, vy, cream[6])

    # Central raised oval elm seed nutlet
    ncx, ncy = int(round(cx)), int(round(cy + 0.5))
    for ny in range(ncy - 2, ncy + 3):
        for nx in range(ncx - 2, ncx + 3):
            nd = ((nx - cx) / 2.4) ** 2 + ((ny - (cy + 0.4)) / 1.9) ** 2
            if nd <= 1.0 and (nx, ny) in mask:
                if nd > 0.62:
                    px(img, nx, ny, cedar[2] if (nx > cx or ny > cy) else cedar[3])
                elif nx <= cx and ny <= cy:
                    px(img, nx, ny, cedar[6])
                elif nx <= cx + 1 and ny <= cy + 1:
                    px(img, nx, ny, cedar[5])
                else:
                    px(img, nx, ny, cedar[4])


def build_elm_seed_wing_settee() -> Image.Image:
    """48x32 px: Two pale elm seats facing opposite ways along one S-curved frame, seed-wing backs, moss cushions."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadows under left (front-facing) and right (rear-facing) halves
    draw_oval_shadow(img, 14.5, 28.2, 10.8, 2.2, pave[0], asph[0])
    draw_oval_shadow(img, 33.5, 26.8, 10.6, 2.3, pave[0], asph[0])

    # 2. Right seat rear legs & rear-facing seat base (drawn first; faces UP / away from viewer)
    # Far-right rear leg
    rect(img, 41, 15, 43, 20, cedar[0])
    vline(img, 42, 15, 19, cedar[3])
    px(img, 42, 16, cedar[4])

    # Rear-facing seat wooden front-apron visible along top-right edge (y=6..8)
    hline(img, 26, 41, 6, cedar[0])
    hline(img, 26, 36, 7, cedar[5])
    hline(img, 37, 41, 7, cedar[4])

    # Right moss-green cushion (facing UP/away: wide lush top plane visible at y=7..15, x=25..42)
    for y in range(7, 16):
        x0 = 26 if y in (7, 15) else 25
        x1 = 41 if y in (7, 15) else 42
        for x in range(x0, x1 + 1):
            if y == 7 or x == x0 or x == x1:
                px(img, x, y, moss[0])
            elif y == 8:
                # Plump upper front lip of backward-facing cushion
                px(img, x, y, moss[5] if x <= 35 else moss[4])
            elif y <= 11:
                px(img, x, y, moss[4] if x <= 34 else moss[3])
            elif y <= 13:
                px(img, x, y, moss[3] if x <= 33 else moss[2])
            else:
                px(img, x, y, moss[2] if x <= 32 else moss[1])

    # Button tufts on right cushion top plane
    for tx, ty in ((30, 11), (36, 11)):
        px(img, tx, ty, moss[1])
        px(img, tx + 1, ty, moss[2])
        px(img, tx - 1, ty - 1, moss[5])
        px(img, tx, ty - 1, moss[5])

    # Far-right curled elm armrest terminal (upper-right end of the S-curve, x=41..45, y=8..19)
    for y in range(8, 20):
        px(img, 41, y, cedar[0])
        px(img, 45, y, cedar[0])
        px(img, 42, y, cedar[6] if y <= 13 else cedar[5])
        px(img, 43, y, cedar[5] if y <= 12 else cedar[4])
        px(img, 44, y, cedar[3] if y <= 13 else cedar[2])
    hline(img, 42, 44, 8, cedar[0])
    # Scroll curl spiral at top-right armrest tip
    px(img, 42, 9, cedar[6])
    px(img, 43, 9, cedar[6])
    px(img, 43, 11, cedar[1])
    px(img, 44, 11, cedar[0])

    # 3. Left Backrest: Broad Elm Seed-Wing 1 rising behind the front-facing left seat (x=3..24, y=2..16)
    draw_samara_wing(img, cx=13.8, cy=9.2, rx=10.2, ry=7.3, notch_y_top=2, is_front_facing=True)

    # 4. Left Seat: Moss-green cushion facing DOWN/front toward viewer (x=5..23, y=13..22)
    for y in range(13, 23):
        x0 = 6 if y in (13, 22) else 5
        x1 = 22 if y in (13, 22) else 23
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 22:
                px(img, x, y, moss[0])
            elif y == 13:
                # Rear crease where cushion tucks into seed-wing back
                px(img, x, y, moss[1] if x > 14 else moss[2])
            elif y <= 17:
                # Broad 3/4 top plane of left cushion
                if x <= 13 and y <= 16:
                    px(img, x, y, moss[5] if (x + y) % 5 != 0 else moss[4])
                elif x <= 18:
                    px(img, x, y, moss[4])
                else:
                    px(img, x, y, moss[3])
            elif y == 18:
                # Rounded front piping roll catching top-left light before dropping to front face
                px(img, x, y, moss[5] if x <= 15 else moss[4])
            elif y == 19:
                # Upper front vertical face
                px(img, x, y, moss[3] if x <= 13 else moss[2])
            else:
                # Lower front vertical face (y=20..21)
                px(img, x, y, moss[2] if (y == 20 and x <= 12) else moss[1])

    # Button tufts on left cushion top plane
    for tx, ty in ((10, 16), (17, 16)):
        px(img, tx, ty, moss[1])
        px(img, tx + 1, ty, moss[2])
        px(img, tx - 1, ty - 1, moss[5])
        px(img, tx, ty - 1, moss[5])

    # Far-left curled elm armrest terminal (front-left end of the S-curve, x=2..6, y=13..23)
    for y in range(14, 23):
        px(img, 2, y, cedar[0])
        px(img, 6, y, cedar[0])
        px(img, 3, y, cedar[6] if y <= 17 else cedar[5])
        px(img, 4, y, cedar[5] if y <= 16 else cedar[4])
        px(img, 5, y, cedar[4] if y <= 16 else cedar[3])
    hline(img, 3, 5, 13, cedar[0])
    hline(img, 3, 5, 14, cedar[6])
    px(img, 4, 19, cedar[1])
    px(img, 4, 20, cedar[2])
    hline(img, 3, 5, 23, cedar[0])

    # Left pale-elm front seat apron & carved legs (x=4..24, y=22..29)
    hline(img, 5, 23, 22, cedar[0])
    hline(img, 4, 16, 23, cedar[5])
    hline(img, 17, 23, 23, cedar[4])
    px(img, 4, 23, cedar[0])
    hline(img, 5, 15, 24, cedar[4])
    hline(img, 16, 23, 24, cedar[3])
    px(img, 4, 24, cedar[0])
    hline(img, 4, 23, 25, cedar[0])

    # Front-left short turned leg (x=5..7, y=25..29)
    for y in range(25, 29):
        px(img, 5, y, cedar[0])
        px(img, 6, y, cedar[5] if y <= 27 else cedar[4])
        px(img, 7, y, cedar[3] if y <= 26 else cedar[2])
        px(img, 8, y, cedar[0])
    hline(img, 5, 8, 29, cedar[0])

    # Center shared S-junction leg (x=22..25, y=25..29)
    for y in range(25, 29):
        px(img, 22, y, cedar[0])
        px(img, 23, y, cedar[5] if y <= 27 else cedar[4])
        px(img, 24, y, cedar[3] if y <= 26 else cedar[2])
        px(img, 25, y, cedar[0])
    hline(img, 22, 25, 29, cedar[0])

    # 5. Right Backrest: Broad Elm Seed-Wing 2 rising behind rear-facing right cushion (front-right, x=24..44, y=13..25)
    draw_samara_wing(img, cx=33.8, cy=19.2, rx=9.8, ry=6.5, notch_y_top=13, is_front_facing=False)

    # Continuous S-curved pale-elm spine sweeping from top-left wing rim through center divider (x=21..26) into front-right rail
    s_bridge = [
        (21, 7), (22, 8), (22, 9), (23, 10), (23, 11), (23, 12),
        (23, 13), (24, 14), (24, 15), (24, 16), (24, 17), (24, 18),
        (25, 19), (25, 20), (25, 21), (26, 22), (27, 23),
    ]
    for sx, sy in s_bridge:
        px(img, sx - 1, sy, cedar[0])
        px(img, sx, sy, cedar[6])
        px(img, sx + 1, sy, cedar[5])
        px(img, sx + 2, sy, cedar[3])
        px(img, sx + 3, sy, cedar[0])

    # Lower curved elm frame rail cradling Seed-Wing 2 (x=24..43, y=23..26) & connecting to far-right scroll
    for x in range(25, 44):
        ry = 24 if 28 <= x <= 39 else 23
        px(img, x, ry, cedar[5] if x <= 34 else cedar[4])
        px(img, x, ry + 1, cedar[4] if x <= 33 else cedar[3])
        px(img, x, ry + 2, cedar[0])
    px(img, 44, 21, cedar[0])
    px(img, 44, 22, cedar[0])
    px(img, 43, 21, cedar[4])
    px(img, 43, 22, cedar[3])

    # Front-right short turned elm leg (x=39..42, y=25..28)
    for y in range(25, 28):
        px(img, 39, y, cedar[0])
        px(img, 40, y, cedar[4] if y == 25 else cedar[5])
        px(img, 41, y, cedar[2] if y >= 26 else cedar[3])
        px(img, 42, y, cedar[0])
    hline(img, 39, 42, 28, cedar[0])

    return img


def draw_filled_petal(
    img: Image.Image,
    poly: list[tuple[int, int]],
    rim_thickness: int,
    light_bias: float,
    is_inner_bowl: bool,
) -> None:
    """Draws one thick ivory lily petal with dark cream[0] outline, thick top-plane rim, and sculpted shading."""
    cream = PAL["cream"]
    mask_img = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask_img).polygon(poly, fill=255)

    pts: set[tuple[int, int]] = set()
    w, h = img.size
    min_x, max_x = w, 0
    min_y, max_y = h, 0
    for y in range(h):
        for x in range(w):
            if mask_img.getpixel((x, y)) > 0:
                pts.add((x, y))
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)

    if not pts:
        return

    mid_x = 0.5 * (min_x + max_x)
    span_x = max(1.0, max_x - min_x)
    span_y = max(1.0, max_y - min_y)

    for (x, y) in pts:
        is_outline = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            px(img, x, y, cream[0])
            continue

        # Check if part of the thick upper top-plane lip of the petal
        is_top_lip = any((x, y - dy) not in pts for dy in range(1, rim_thickness + 1))
        nx = (x - mid_x) / (0.5 * span_x)
        ny = (y - min_y) / span_y

        if is_top_lip:
            idx = 6 if (nx - 0.25 * ny + light_bias * 0.5) <= 0.15 else 5
            px(img, x, y, cream[max(3, min(6, idx))])
            continue

        if is_inner_bowl:
            # Concave inner flower cup: darker deeper down into the chalice
            val = 4.3 - ny * 2.6 - nx * 0.5 + light_bias
        else:
            # Convex plump outer petal wall with subtle central lily midrib
            rib = 0.45 if abs(x - mid_x) <= 0.8 else 0.0
            val = 4.6 - ny * 1.6 - nx * 1.1 + rib + light_bias

        idx = int(round(max(1.0, min(6.0, val))))
        px(img, x, y, cream[idx])


def draw_toe_up_slipper(
    img: Image.Image,
    x0: int,
    y0: int,
    ramp: list[tuple[int, int, int, int]],
) -> None:
    """Draws a 6px-wide broad green slipper standing toe-up with rounded vamp and hollow insole opening."""
    straw = PAL["straw"]
    # Rounded broad toe top outline (y0, width 4 inner)
    hline(img, x0 + 1, x0 + 4, y0, ramp[0])

    # Closed rounded broad toe & upper vamp dome (y0+1 .. y0+5)
    for dy in range(1, 6):
        y = y0 + dy
        px(img, x0, y, ramp[0])
        px(img, x0 + 5, y, ramp[0])
        if dy == 1:
            px(img, x0 + 1, y, ramp[-1])
            px(img, x0 + 2, y, ramp[-1])
            px(img, x0 + 3, y, ramp[-2])
            px(img, x0 + 4, y, ramp[-3])
        elif dy in (2, 3):
            px(img, x0 + 1, y, ramp[-1] if dy == 2 else ramp[-2])
            px(img, x0 + 2, y, ramp[-2])
            px(img, x0 + 3, y, ramp[-3])
            px(img, x0 + 4, y, ramp[-4])
        elif dy == 4:
            px(img, x0 + 1, y, ramp[-2])
            px(img, x0 + 2, y, ramp[-3])
            px(img, x0 + 3, y, ramp[-3])
            px(img, x0 + 4, y, ramp[-4])
        else:
            # dy == 5: stitched arched vamp collar rim above foot opening
            px(img, x0 + 1, y, ramp[-2])
            px(img, x0 + 2, y, ramp[-1])
            px(img, x0 + 3, y, ramp[-2])
            px(img, x0 + 4, y, ramp[-4])

    # Open foot cavity / cushioned insole visible below the vamp (y0+6 .. y0+11)
    for dy in range(6, 12):
        y = y0 + dy
        px(img, x0, y, ramp[0])
        px(img, x0 + 5, y, ramp[0])
        # Green side walls of slipper
        px(img, x0 + 1, y, ramp[-3] if dy <= 9 else ramp[-4])
        px(img, x0 + 4, y, ramp[2] if dy <= 9 else ramp[1])

        # Recessed oval foot-opening insole
        if dy == 6:
            # Deep shadow directly under vamp arch
            px(img, x0 + 2, y, ramp[1])
            px(img, x0 + 3, y, ramp[0])
        elif dy == 7:
            px(img, x0 + 2, y, straw[1])
            px(img, x0 + 3, y, straw[1])
        elif dy in (8, 9):
            px(img, x0 + 2, y, straw[3])
            px(img, x0 + 3, y, straw[2])
        elif dy == 10:
            px(img, x0 + 2, y, straw[2])
            px(img, x0 + 3, y, straw[1])
        else:
            px(img, x0 + 2, y, ramp[2])
            px(img, x0 + 3, y, ramp[1])

    hline(img, x0 + 1, x0 + 4, y0 + 12, ramp[0])


def build_lily_petal_slipper_rack() -> Image.Image:
    """32x32 px: Low ivory flower-cup rack with two pairs of broad green slippers standing toe-up between thick petals."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow
    draw_oval_shadow(img, 15.5, 28.0, 11.2, 2.2, pave[0], asph[0])

    # 2. Rear whorl of 3 thick outer lily petals forming back of the open flower cup
    # Back-Center petal
    draw_filled_petal(
        img,
        [(15, 2), (16, 2), (20, 5), (22, 11), (21, 17), (10, 17), (9, 11), (11, 5)],
        rim_thickness=2,
        light_bias=0.15,
        is_inner_bowl=True,
    )
    # Back-Left flaring petal
    draw_filled_petal(
        img,
        [(2, 5), (5, 4), (10, 6), (13, 12), (12, 18), (4, 17), (2, 10)],
        rim_thickness=2,
        light_bias=0.35,
        is_inner_bowl=True,
    )
    # Back-Right flaring petal
    draw_filled_petal(
        img,
        [(29, 5), (26, 4), (21, 6), (18, 12), (19, 18), (27, 17), (29, 10)],
        rim_thickness=2,
        light_bias=-0.25,
        is_inner_bowl=True,
    )

    # Deep interior cup cavity & central ivory stamen/rib divider separating the 2 pairs
    rect(img, 5, 13, 26, 20, cream[1])
    hline(img, 6, 25, 19, cream[0])
    vline(img, 15, 9, 18, cream[4])
    vline(img, 16, 9, 18, cream[3])
    px(img, 15, 8, cream[5])
    px(img, 16, 8, cream[4])

    # 3. Two pairs (4 total) of broad green slippers standing toe-up inside the flower cup
    # Left Pair (leaf-green foliage ramp, snug side-by-side at x=4..14)
    draw_toe_up_slipper(img, x0=4, y0=7, ramp=foliage)
    draw_toe_up_slipper(img, x0=9, y0=6, ramp=foliage)

    # Right Pair (emerald-jade green ramp, snug side-by-side at x=17..27)
    draw_toe_up_slipper(img, x0=17, y0=6, ramp=green)
    draw_toe_up_slipper(img, x0=22, y0=7, ramp=green)

    # 4. Front whorl of 3 thick sculpted ivory outer petals cradling the lower slippers
    # Outer-Left thick side-front petal (rim stays below toe/vamp, wraps outer base)
    draw_filled_petal(
        img,
        [(1, 13), (3, 12), (6, 16), (12, 19), (12, 26), (6, 25), (2, 20), (1, 16)],
        rim_thickness=2,
        light_bias=0.45,
        is_inner_bowl=False,
    )
    # Outer-Right thick side-front petal
    draw_filled_petal(
        img,
        [(30, 13), (28, 12), (25, 16), (19, 19), (19, 26), (25, 25), (29, 20), (30, 16)],
        rim_thickness=2,
        light_bias=-0.35,
        is_inner_bowl=False,
    )

    # Low sculpted ivory pedestal base ring under the cup (y=25..28)
    for y in range(25, 29):
        x0 = 7 if y < 28 else 9
        x1 = 24 if y < 28 else 22
        for x in range(x0, x1 + 1):
            if y == 28 or x == x0 or x == x1:
                px(img, x, y, cream[0])
            else:
                px(img, x, y, cream[3] if x <= 14 else cream[2])

    # Broad Front-Center thick cupped outer petal (upper lip at y=17..18 leaves all 4 foot-openings clear!)
    draw_filled_petal(
        img,
        [(8, 18), (11, 17), (20, 17), (23, 18), (24, 23), (20, 27), (11, 27), (7, 23)],
        rim_thickness=2,
        light_bias=0.1,
        is_inner_bowl=False,
    )
    # Extra central vertical petal rib accent & bright upper-left rim gleam on front petal
    hline(img, 10, 16, 18, cream[6])
    vline(img, 15, 19, 25, cream[5])
    vline(img, 16, 20, 25, cream[3])

    return img


def build_acorn_bellows_stove() -> Image.Image:
    """32x48 px: Chestnut-brown stove on 3 short feet, squat flue emerging from overhanging acorn cap, warm square fire opening."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under the tripod feet
    draw_oval_shadow(img, 15.5, 43.8, 10.8, 2.5, pave[0], asph[0])
    draw_oval_shadow(img, 7.0, 43.8, 3.0, 1.4, pave[0], asph[0])
    draw_oval_shadow(img, 24.0, 43.8, 3.0, 1.4, pave[0], asph[0])
    draw_oval_shadow(img, 15.5, 45.0, 3.2, 1.4, pave[0], asph[0])

    # 2. Chestnut-brown acorn-nut stove body (y=21..41, x=5..26; narrower than x=2..29 cap for clear overhang!)
    body_spans: dict[int, tuple[int, int]] = {}
    for y in range(21, 34):
        body_spans[y] = (5, 26)
    body_spans[34] = (6, 25)
    body_spans[35] = (6, 25)
    body_spans[36] = (7, 24)
    body_spans[37] = (7, 24)
    body_spans[38] = (8, 23)
    body_spans[39] = (9, 22)
    body_spans[40] = (11, 20)
    body_spans[41] = (13, 18)

    for y, (x0, x1) in body_spans.items():
        w_span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 41:
                px(img, x, y, cha[0])
                continue

            t = (x - x0) / w_span  # 0.0 left .. 1.0 right
            if y <= 23:
                # Deep cast shadow directly beneath the overhanging acorn cap
                col = cha[2] if (0.08 <= t <= 0.25) else cha[1]
            else:
                # Cylindrical glossy chestnut shading lit from top-left
                if t < 0.09:
                    idx = 4
                elif t < 0.22:
                    idx = 7 if (25 <= y <= 30 and t < 0.16) else 6
                elif t < 0.42:
                    idx = 5
                elif t < 0.64:
                    idx = 4
                elif t < 0.82:
                    idx = 3
                elif t < 0.92:
                    idx = 2
                else:
                    idx = 1

                # Subtle bellows-ribbed lower apron bands at y=37..39
                if y == 37:
                    idx = max(1, idx - 2)
                elif y == 38:
                    idx = min(6, idx + 1)
                elif y == 39:
                    idx = max(1, idx - 1)
                col = cha[idx]
            px(img, x, y, col)

    # Small brass bellows air-intake stud on lower left skirt
    px(img, 9, 38, yellow[4])
    px(img, 10, 38, yellow[2])

    # 3. Three short sturdy feet clearly separated along a 3/4 tripod ellipse
    # Foot 1: Left short foot (x=5..9, y=38..44)
    for y in range(38, 45):
        fx0 = 6 if y == 38 else 5
        fx1 = 9
        for x in range(fx0, fx1 + 1):
            if y == 44 or x == fx0 or x == fx1 or (y == 38 and x == 6):
                px(img, x, y, cha[0])
            elif x == 6:
                px(img, x, y, cha[6] if y <= 41 else cha[5])
            elif x == 7:
                px(img, x, y, cha[4] if y <= 42 else cha[3])
            else:
                px(img, x, y, cha[2])

    # Foot 2: Right short foot (x=22..26, y=38..44)
    for y in range(38, 45):
        fx0 = 22
        fx1 = 25 if y == 38 else 26
        for x in range(fx0, fx1 + 1):
            if y == 44 or x == fx0 or x == fx1 or (y == 38 and x == 25):
                px(img, x, y, cha[0])
            elif x == 23:
                px(img, x, y, cha[4] if y <= 41 else cha[3])
            elif x == 24:
                px(img, x, y, cha[2])
            else:
                px(img, x, y, cha[1])

    # Foot 3: Front-center short foot (x=14..17, y=40..45, projecting slightly lower in 3/4 front view)
    hline(img, 14, 17, 40, cha[1])
    for y in range(40, 46):
        px(img, 13, y, cha[0])
        px(img, 18, y, cha[0])
        if y == 45:
            hline(img, 13, 18, y, cha[0])
        else:
            px(img, 14, y, cha[5] if y <= 42 else cha[4])
            px(img, 15, y, cha[6] if y == 41 else cha[5])
            px(img, 16, y, cha[3])
            px(img, 17, y, cha[2])

    # 4. Warm square fire opening in front (x=10..21, y=26..36)
    # Raised cast-chestnut square bezel
    rect(img, 10, 26, 21, 36, cha[0])
    hline(img, 11, 16, 26, cha[5])
    hline(img, 17, 20, 26, cha[4])
    vline(img, 10, 27, 35, cha[5])
    vline(img, 21, 27, 35, cha[1])
    # Inner recessed frame & firelit right jamb
    hline(img, 11, 20, 27, darkwood[0])
    vline(img, 11, 27, 34, darkwood[0])
    vline(img, 20, 28, 34, orange[3])
    # 3/4 top-plane bottom hearth sill catching warm firelight (y=35..36)
    hline(img, 11, 12, 35, cha[6])
    hline(img, 13, 18, 35, orange[4])
    hline(img, 14, 17, 35, yellow[4])
    hline(img, 19, 20, 35, cha[5])
    hline(img, 11, 15, 36, cha[3])
    hline(img, 16, 20, 36, cha[2])

    # Glowing fire inside square opening (8x7 px interior: x=12..19, y=28..34)
    fire_grid = [
        [red[1],    red[1],    red[2],    orange[2], red[2],    orange[2], red[1],    red[1]],
        [red[1],    red[2],    orange[3], orange[4], orange[3], orange[3], red[2],    red[1]],
        [red[2],    orange[2], orange[4], yellow[4], orange[4], yellow[4], orange[3], red[2]],
        [orange[2], orange[3], yellow[4], yellow[5], yellow[4], yellow[4], orange[4], orange[2]],
        [orange[2], orange[4], yellow[4], yellow[5], yellow[5], yellow[4], orange[4], orange[3]],
        [red[3],    orange[3], yellow[4], yellow[5], yellow[5], orange[4], orange[3], red[3]],
        [red[2],    darkwood[1], orange[4], yellow[4], darkwood[1], orange[4], darkwood[1], red[2]],
    ]
    for fy_idx, row in enumerate(fire_grid):
        for fx_idx, col in enumerate(row):
            px(img, 12 + fx_idx, 28 + fy_idx, col)

    # 5. Overhanging textured Acorn Cap (cupule, x=2..29, y=9..23, wide top plane + scalloped 3/4 overhang)
    cap_rows: dict[int, tuple[int, int]] = {
        9: (9, 22),
        10: (7, 24),
        11: (6, 25),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
    }

    cap_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in cap_rows.items():
        for x in range(x0, x1 + 1):
            cap_mask.add((x, y))
    # 3/4 curved & knobby front overhanging rim dipping to y=22..23 across front curve
    for x in range(5, 27):
        cap_mask.add((x, 22))
    for x in range(10, 22):
        if x % 2 == 0 or 12 <= x <= 19:
            cap_mask.add((x, 23))

    for (x, y) in cap_mask:
        is_edge = any((x + ox, y + oy) not in cap_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, wood[0])
            continue

        # Base dome 3/4 top-left illumination
        dx = (x - 10.0) / 16.0
        dy = (y - 12.0) / 11.0
        dist = math.sqrt(dx * dx + dy * dy)
        base_idx = int(round(6.1 - dist * 4.2))

        # Rolled overhanging brim accent at y=18..20
        if 18 <= y <= 20:
            base_idx += 1 if x <= 16 else 0

        # Overlapping diamond acorn-cupule scale relief texture
        sx = (x + 2 * (y % 2)) % 4
        if sx == 1 and y < 21:
            base_idx += 1
        elif sx == 3:
            base_idx -= 1

        base_idx = max(1, min(6, base_idx))
        px(img, x, y, wood[base_idx])

    # 6. Squat Flue emerging from crown of acorn cap like the thick woody stem (x=10..21, y=2..11)
    # Flared base collar seated into top of acorn cap (y=9..11)
    for x in range(10, 22):
        cy_bot = 11 if 12 <= x <= 19 else 10
        px(img, x, cy_bot, darkwood[0])
        col_idx = 5 if x <= 13 else (4 if x <= 16 else (3 if x <= 18 else 2))
        px(img, x, cy_bot - 1, wood[5] if x in (12, 13) else darkwood[col_idx])
        if x in (10, 21):
            px(img, x, cy_bot - 1, darkwood[0])

    # Squat cylindrical flue shaft (x=11..20, y=5..9)
    shaft_cols = [
        darkwood[0],
        darkwood[3],
        wood[5],
        darkwood[5],
        darkwood[4],
        darkwood[4],
        darkwood[3],
        darkwood[2],
        darkwood[1],
        darkwood[0],
    ]
    for y in range(5, 10):
        for i, col in enumerate(shaft_cols):
            if y == 9 and i in (0, 9):
                continue
            px(img, 11 + i, y, col)

    # 3/4 oval top mouth of the squat flue (x=11..20, y=2..5)
    hline(img, 13, 18, 2, darkwood[0])
    # y=3
    px(img, 12, 3, darkwood[0])
    px(img, 13, 3, darkwood[5])
    hline(img, 14, 17, 3, darkwood[0])
    px(img, 18, 3, darkwood[3])
    px(img, 19, 3, darkwood[0])
    # y=4 (hollow throat with subtle warm ember-soot glow deep inside)
    px(img, 11, 4, darkwood[0])
    px(img, 12, 4, wood[5])
    px(img, 13, 4, darkwood[1])
    hline(img, 14, 16, 4, orange[0])
    px(img, 17, 4, darkwood[1])
    px(img, 18, 4, darkwood[4])
    px(img, 19, 4, darkwood[2])
    px(img, 20, 4, darkwood[0])
    # y=5 (front upper rim of oval flue mouth)
    px(img, 11, 5, darkwood[0])
    px(img, 12, 5, darkwood[4])
    hline(img, 13, 15, 5, wood[5])
    hline(img, 16, 17, 5, darkwood[5])
    px(img, 18, 5, darkwood[4])
    px(img, 19, 5, darkwood[2])
    px(img, 20, 5, darkwood[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-elm-seed-wing-settee", (48, 32), build_elm_seed_wing_settee()),
        ("fa-lily-petal-slipper-rack", (32, 32), build_lily_petal_slipper_rack()),
        ("fa-acorn-bellows-stove", (32, 48), build_acorn_bellows_stove()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()