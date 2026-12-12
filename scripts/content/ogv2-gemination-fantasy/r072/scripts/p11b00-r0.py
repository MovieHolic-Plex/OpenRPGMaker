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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at pixel index {idx}")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_cobble(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    w, h = img.size
    stone = PAL["stone"]
    mask: set[tuple[int, int]] = set()
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                mask.add((x, y))

    for x, y in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            set_px(img, x, y, stone[0])
        else:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            light = -0.55 * nx - 0.80 * ny
            if light > 0.42:
                col = stone[5]
            elif light > 0.14:
                col = stone[4]
            elif light > -0.18:
                col = stone[3]
            elif light > -0.50:
                col = stone[2]
            else:
                col = stone[1]
            set_px(img, x, y, col)


def build_cookfire_bell() -> Image.Image:
    random.seed(101)
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cw = PAL["coolwhite"]

    # 1. Opaque ground contact shadow and charred hearth bed under the stone ring
    for y in range(8, 16):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.6
            ny = (y - 12.0) / 3.7
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.72:
                    set_px(img, x, y, soil[0])
                elif d2 > 0.38:
                    set_px(img, x, y, soil[1])
                else:
                    set_px(img, x, y, asphalt[0])

    # 2. Back half of the ring of camp stones (tucked behind the bell skirt)
    draw_cobble(img, 6.2, 9.4, 2.5, 1.8)
    draw_cobble(img, 3.8, 11.1, 2.5, 1.9)
    draw_cobble(img, 24.8, 9.4, 2.5, 1.8)
    draw_cobble(img, 27.2, 11.1, 2.5, 1.9)

    # 3. Glowing campfire embers inside the hearth (visible through the front scallop)
    draw.rectangle([12, 10, 19, 13], fill=orange[0])
    ember_pixels = {
        (14, 13): red[2],
        (15, 13): orange[2],
        (16, 13): orange[3],
        (17, 13): red[2],
        (13, 12): red[2],
        (14, 12): orange[3],
        (15, 12): orange[4],
        (16, 12): yellow[4],
        (17, 12): orange[3],
        (18, 12): red[1],
        (14, 11): red[3],
        (15, 11): yellow[4],
        (16, 11): orange[4],
        (17, 11): red[3],
        (15, 10): orange[3],
        (16, 10): red[3],
    }
    for (ex, ey), ecol in ember_pixels.items():
        set_px(img, ex, ey, ecol)

    # 4. Bell-shaped cast-iron fire cover with flared skirt and front scalloped vent
    row_spans = {
        3: (12, 19),
        4: (10, 21),
        5: (9, 22),
        6: (8, 23),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (8, 23),
        12: (10, 21),
    }
    notch_pixels = {
        (15, 10), (16, 10),
        (14, 11), (15, 11), (16, 11), (17, 11),
        (14, 12), (15, 12), (16, 12), (17, 12),
    }

    bell_mask: set[tuple[int, int]] = set()
    for y, (xa, xb) in row_spans.items():
        for x in range(xa, xb + 1):
            if (x, y) not in notch_pixels:
                bell_mask.add((x, y))

    for x, y in bell_mask:
        is_border = any((x + dx, y + dy) not in bell_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            set_px(img, x, y, kuro[0])
            continue

        # 3/4 top-down dome lighting (top plane clearly visible across y=4..7)
        dx = (x - 13.0) / 6.5
        dy = (y - 5.2) / 3.0
        dome_d2 = dx * dx + dy * dy

        # Curved 3/4 elliptical waist molding just above the flared bell brim
        norm_x = max(-1.0, min(1.0, (x - 15.5) / 8.8))
        y_waist = 7.7 + 1.5 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
        y_lip_hl = 9.0 + 1.8 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))

        if abs(y - y_waist) < 0.48:
            # Raised cast-iron waist band curving across the front
            col = kuro[5] if x < 14 else (kuro[4] if x < 19 else kuro[2])
        elif abs(y - y_lip_hl) < 0.55 and (x <= 13 or 18 <= x <= 21):
            # Flared bell brim catchlight
            col = kuro[5] if x <= 11 else (kuro[4] if x <= 14 else kuro[3])
        elif dome_d2 < 0.22 and y <= 6:
            col = kuro[6]
        elif dome_d2 < 0.58 and y <= 7:
            col = kuro[5]
        elif dome_d2 < 1.15 and y <= 8:
            col = kuro[4]
        elif x < 13:
            col = kuro[3]
        elif x < 19:
            col = kuro[2]
        else:
            col = kuro[1]
        set_px(img, x, y, col)

    # Chipped scallop bevel catchlight on the right edge of the front rim notch
    set_px(img, 18, 11, kuro[4])
    set_px(img, 17, 10, kuro[3])

    # 5. Small upright circular ring handle perched on the crown boss (y=0..4, x=13..18)
    # Crown mounting boss
    boss_pixels = {
        (13, 3): kuro[0], (14, 3): kuro[5], (15, 3): kuro[4],
        (16, 3): kuro[3], (17, 3): kuro[2], (18, 3): kuro[0],
        (14, 4): kuro[2], (15, 4): kuro[1], (16, 4): kuro[1], (17, 4): kuro[2],
    }
    for (bx, by), bcol in boss_pixels.items():
        set_px(img, bx, by, bcol)

    # Circular iron ring handle with dark open center at (15,2)..(16,2)
    ring_pixels = {
        (14, 0): kuro[0], (15, 0): kuro[0], (16, 0): kuro[0], (17, 0): kuro[0],
        (13, 1): kuro[0], (14, 1): kuro[6], (15, 1): kuro[5], (16, 1): kuro[4], (17, 1): kuro[2], (18, 1): kuro[0],
        (13, 2): kuro[0], (14, 2): kuro[5], (15, 2): kuro[0], (16, 2): kuro[0], (17, 2): kuro[3], (18, 2): kuro[0],
    }
    for (rx_p, ry_p), rcol in ring_pixels.items():
        set_px(img, rx_p, ry_p, rcol)

    # 6. Front stones completing the stone ring around the bell (framing the front scallop)
    draw_cobble(img, 6.4, 12.6, 2.8, 2.0)
    draw_cobble(img, 10.6, 13.5, 2.4, 1.8)
    draw_cobble(img, 20.4, 13.5, 2.4, 1.8)
    draw_cobble(img, 24.6, 12.6, 2.8, 2.0)

    # 7. Little wisp of smoke curling out from under the right-front rim
    smoke_puffs = [
        (23.8, 9.3, 1.9, 1.4),
        (26.2, 7.6, 2.3, 1.8),
        (27.4, 5.3, 2.3, 1.9),
        (25.9, 3.1, 2.1, 1.7),
        (27.2, 1.5, 1.7, 1.3),
    ]
    smoke_mask: set[tuple[int, int]] = set()
    for y in range(0, 12):
        for x in range(21, 31):
            # Keep the bell's flared rim solid in front where smoke slips out from under it
            if (x, y) in bell_mask and x <= 23:
                continue
            for pcx, pcy, prx, pry in smoke_puffs:
                nx = (x - pcx) / prx
                ny = (y - pcy) / pry
                if nx * nx + ny * ny <= 1.0:
                    smoke_mask.add((x, y))
                    break

    for x, y in smoke_mask:
        if any((x + dx, y + dy) not in smoke_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            set_px(img, x, y, cw[0])
        else:
            # Top-left puff shading
            if (x - 1, y) not in smoke_mask or (x, y - 1) not in smoke_mask:
                col = cw[3]
            else:
                col = cw[4]
            if y <= 5 and x <= 27:
                col = cw[5] if (x + y) % 2 == 0 else cw[4]
            elif y >= 8:
                col = cw[2]
            set_px(img, x, y, col)

    return img


def draw_wood_chock(img: Image.Image, x_left: int, y_top: int) -> None:
    wood = PAL["wood"]
    # 6x6 3D wooden cradle wedge block in 3/4 top-down view
    # Top sloped bevel plane (wood[5], wood[6]), front face (wood[3], wood[4]),
    # shaded right side face (wood[1], wood[2]), outlined in wood[0].
    pattern = [
        "00000.",
        "066500",
        "056520",
        "044320",
        "034310",
        ".00000",
    ]
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != ".":
                set_px(img, x_left + dx, y_top + dy, wood[int(ch)])


def build_biscuit_drum() -> Image.Image:
    random.seed(202)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    steel = PAL["steel"]
    soil = PAL["soil"]
    cha = PAL["cha"]
    cream = PAL["cream"]

    # 1. Opaque ground contact shadows under drum+chocks, loose biscuit, and detached lid
    shadow_ellipses = [
        (12.5, 21.8, 10.8, 4.2),
        (15.2, 27.2, 4.0, 2.3),
        (24.5, 26.8, 6.2, 3.6),
    ]
    for y in range(16, 31):
        for x in range(1, 31):
            min_d2 = min(
                ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
                for scx, scy, srx, sry in shadow_ellipses
            )
            if min_d2 <= 1.0:
                set_px(img, x, y, soil[0] if min_d2 > 0.55 else soil[1])

    # 2. Horizontal/3-4-angled cylindrical blue tin biscuit drum
    cx0, cy0 = 8.0, 11.0
    cx1, cy1 = 19.2, 14.2
    rx, ry = 5.2, 8.0

    ax, ay = cx1 - cx0, cy1 - cy0
    alen = math.hypot(ax, ay)
    # Unit normal pointing from top ridge (-1) toward bottom belly (+1)
    nx_perp, ny_perp = -ay / alen, ax / alen

    drum_mask: dict[tuple[int, int], float] = {}
    steps = 48
    for y in range(2, 25):
        for x in range(2, 26):
            best_t = -1.0
            for i in range(steps + 1):
                t = i / steps
                cxt = cx0 + t * ax
                cyt = cy0 + t * ay
                d2 = ((x - cxt) / rx) ** 2 + ((y - cyt) / ry) ** 2
                if d2 <= 1.0 and t > best_t:
                    best_t = t
            if best_t >= 0.0:
                drum_mask[(x, y)] = best_t

    # Approximate half-height along perpendicular normal for cylindrical top/front shading
    half_span = math.hypot(nx_perp * rx, ny_perp * ry)

    # Precompute back-left crimped steel seam (t ~ 0) and mid-drum rolled rib (t ~ 0.48)
    rib_cx, rib_cy = cx0 + 0.48 * ax, cy0 + 0.48 * ay

    for (x, y), best_t in drum_mask.items():
        is_border = any((x + dx, y + dy) not in drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

        # Distance to back-left cap ellipse for crimped steel end rim
        d_back = math.hypot((x - cx0) / rx, (y - cy0) / ry)
        on_back_seam = (x - cx0) * ax + (y - cy0) * ay <= 3.5 and 0.76 <= d_back <= 1.05

        # Signed cylindrical height s in [-1.0 (top ridge), +1.0 (bottom belly)]
        proj_t = max(0.0, min(1.0, ((x - cx0) * ax + (y - cy0) * ay) / (alen * alen)))
        axis_x = cx0 + proj_t * ax
        axis_y = cy0 + proj_t * ay
        s = ((x - axis_x) * nx_perp + (y - axis_y) * ny_perp) / half_span

        if is_border:
            set_px(img, x, y, steel[0] if on_back_seam else blue[0])
            continue

        if on_back_seam:
            if s < -0.45:
                col = steel[5]
            elif s < 0.05:
                col = steel[4]
            elif s < 0.50:
                col = steel[3]
            else:
                col = steel[2]
            set_px(img, x, y, col)
            continue

        # Rolled stiffening bead halfway along the blue tin drum
        d_rib = math.hypot((x - rib_cx) / rx, (y - rib_cy) / ry)
        front_half_rib = (x - rib_cx) * ax + (y - rib_cy) * ay <= 1.5
        if front_half_rib and 0.86 <= d_rib <= 1.04:
            if d_rib > 0.95:
                col = blue[5] if s < -0.15 else (blue[4] if s < 0.35 else blue[2])
            else:
                col = blue[2] if s < -0.15 else blue[1]
            set_px(img, x, y, col)
            continue

        # Main cylindrical blue tin shading (broad 3/4 top plane + darker front/lower belly)
        if s < -0.78:
            col = blue[3]
        elif s < -0.62:
            col = blue[4]
        elif s < -0.46:
            col = blue[5]
        elif s < -0.18:
            col = blue[4]
        elif s < 0.14:
            col = blue[3]
        elif s < 0.54:
            col = blue[2]
        else:
            col = blue[1]
        set_px(img, x, y, col)

    # 3. Two wooden chocks cradling the underside of the horizontal drum
    draw_wood_chock(img, 2, 16)
    draw_wood_chock(img, 9, 18)

    # 4. Open front-right elliptical tin mouth + stacked round biscuits inside
    mcx, mcy = cx1, cy1
    mrx, mry = 5.3, 8.1
    irx, iry = 4.1, 6.4

    mouth_mask: set[tuple[int, int]] = set()
    cavity_mask: set[tuple[int, int]] = set()
    for y in range(5, 24):
        for x in range(13, 26):
            if ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2 <= 1.0:
                mouth_mask.add((x, y))
            if ((x - mcx) / irx) ** 2 + ((y - mcy) / iry) ** 2 <= 1.0:
                cavity_mask.add((x, y))

    # Rolled steel rim around the open mouth
    for x, y in mouth_mask:
        if (x, y) in cavity_mask:
            continue
        outer_edge = any((x + dx, y + dy) not in mouth_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        inner_edge = any((x + dx, y + dy) in cavity_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if outer_edge or inner_edge:
            # Keep a crisp 1px metallic catchlight where rim is 2px thick
            if outer_edge:
                set_px(img, x, y, steel[0])
                continue
        light = -0.6 * ((x - mcx) / mrx) - 0.8 * ((y - mcy) / mry)
        if light > 0.45:
            col = steel[6]
        elif light > 0.10:
            col = steel[5]
        elif light > -0.25:
            col = steel[4]
        elif light > -0.55:
            col = steel[3]
        else:
            col = steel[2]
        set_px(img, x, y, col)

    # Deep hollow interior of the open tin drum (visible in the gap above the biscuit stack)
    for x, y in cavity_mask:
        ny = (y - mcy) / iry
        if ny < -0.35:
            set_px(img, x, y, steel[0])
        elif ny < 0.15:
            set_px(img, x, y, blue[0])
        else:
            set_px(img, x, y, steel[1])

    # Receding horizontal stack of 3 round golden biscuits inside the open end
    biscuit_stack = [
        (16.4, 14.2, 3.1, 4.7, False),
        (18.5, 14.7, 3.1, 4.7, False),
        (20.5, 15.2, 3.1, 4.7, True),
    ]
    for bcx, bcy, brx, bry, is_front in biscuit_stack:
        bmask: set[tuple[int, int]] = set()
        for x, y in cavity_mask:
            if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0:
                bmask.add((x, y))
        for x, y in bmask:
            b_edge = any((x + dx, y + dy) not in bmask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if b_edge:
                set_px(img, x, y, cha[0])
            else:
                nx = (x - bcx) / brx
                ny = (y - bcy) / bry
                light = -0.55 * nx - 0.75 * ny
                radial = nx * nx + ny * ny
                if not is_front:
                    # Toasted curved crust edge of deeper biscuits in the stack
                    col = cha[6] if light > 0.15 else (cha[5] if light > -0.25 else cha[4])
                else:
                    # Full round biscuit face at the open end
                    if radial > 0.56:
                        col = cha[5] if light > -0.1 else cha[4]
                    elif light > 0.25:
                        col = cream[5]
                    elif light > -0.15:
                        col = cha[7]
                    else:
                        col = cha[6]
                set_px(img, x, y, col)

    # Baker's docking pinholes on the front round biscuit face inside the open end
    for px_x, px_y in ((20, 13), (21, 15), (20, 17)):
        if (px_x, px_y) in cavity_mask:
            set_px(img, px_x, px_y, cha[2])

    # 5. One loose round biscuit lying flat on the ground just outside the open mouth
    lbcx, lbcy, lbrx, lbry = 15.0, 26.0, 3.4, 2.1
    lb_top: set[tuple[int, int]] = set()
    lb_all: set[tuple[int, int]] = set()
    for y in range(23, 30):
        for x in range(11, 20):
            if ((x - lbcx) / lbrx) ** 2 + ((y - lbcy) / lbry) ** 2 <= 1.0:
                lb_top.add((x, y))
                lb_all.add((x, y))
                lb_all.add((x, y + 1))

    for x, y in lb_all:
        if any((x + dx, y + dy) not in lb_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            set_px(img, x, y, cha[0])
        elif (x, y) in lb_top:
            light = -0.6 * ((x - lbcx) / lbrx) - 0.8 * ((y - lbcy) / lbry)
            col = cream[5] if light > 0.2 else (cha[7] if light > -0.2 else cha[6])
            set_px(img, x, y, col)
        else:
            set_px(img, x, y, cha[4])

    set_px(img, 14, 26, cha[3])
    set_px(img, 16, 26, cha[3])

    # 6. Round blue-and-tin drum lid lying flat on the ground beside the open end
    lcx, lcy, lrx, lry = 24.5, 24.4, 5.5, 3.5
    lid_top: set[tuple[int, int]] = set()
    lid_all: set[tuple[int, int]] = set()
    for y in range(20, 30):
        for x in range(18, 31):
            if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                lid_top.add((x, y))
                lid_all.add((x, y))
                lid_all.add((x, y + 1))
                lid_all.add((x, y + 2))

    for x, y in lid_all:
        is_border = any((x + dx, y + dy) not in lid_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if (x, y) in lid_top:
            d = math.hypot((x - lcx) / lrx, (y - lcy) / lry)
            on_flange = d > 0.70
            if is_border:
                set_px(img, x, y, steel[0])
                continue
            light = -0.6 * ((x - lcx) / lrx) - 0.8 * ((y - lcy) / lry)
            if on_flange:
                col = steel[6] if light > 0.35 else (steel[5] if light > 0.0 else (steel[4] if light > -0.35 else steel[2]))
            else:
                col = blue[5] if light > 0.30 else (blue[4] if light > -0.05 else (blue[3] if light > -0.40 else blue[2]))
            set_px(img, x, y, col)
        else:
            # 2px front rim flange wall showing thickness of the tin lid
            if is_border:
                set_px(img, x, y, blue[0])
            else:
                set_px(img, x, y, blue[3] if x < 23 else (blue[2] if x < 27 else blue[1]))

    # Tiny stamped tin pull-boss at the center of the detached lid
    set_px(img, 24, 24, steel[5])
    set_px(img, 25, 24, steel[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-cookfire-bell", (32, 16), build_cookfire_bell()),
        ("fa-camp-biscuit-drum", (32, 32), build_biscuit_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()