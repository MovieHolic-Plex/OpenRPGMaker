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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(px, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hspan(px, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, col)


def draw_icicle(px, x: int, y_top: int, length: int) -> None:
    """Draws a crisp vertical blue-white icicle hanging straight down."""
    glass = PAL["glass"]
    for i in range(length):
        y = y_top + i
        if i == 0:
            put(px, x, y, glass[6])
        elif i < length - 2:
            put(px, x, y, glass[5] if i % 2 == 1 else glass[4])
        elif i == length - 2:
            put(px, x, y, glass[3])
        else:
            put(px, x, y, glass[2])


def build_scarf_centerline() -> list[tuple[float, float, float, int]]:
    """Builds a smooth upright S-curve centerline from upper-right cuff to lower-left cuff."""
    raw_pts: list[tuple[float, float, int]] = []

    # Segment 0: Top arch (right-to-left: x=24.8 -> 10.2, slight arch up to y=4.2)
    n0 = 90
    for i in range(n0):
        t = i / (n0 - 1)
        x = 24.8 - t * (24.8 - 10.2)
        y = 5.4 - 1.25 * math.sin(math.pi * t) - 0.55 * t
        raw_pts.append((x, y, 0))

    # Segment 1: Upper-left semicircular bend around (10.2, 8.35) from top=4.85 to bot=11.85
    n1 = 70
    for i in range(1, n1):
        t = i / (n1 - 1)
        ang = -0.5 * math.pi - t * math.pi  # -90 deg through -180 deg to -270 deg
        x = 10.2 + 2.85 * math.cos(ang)
        y = 8.35 + 3.50 * math.sin(ang)
        raw_pts.append((x, y, 1))

    # Segment 2: Middle diagonal pass (upper-left to lower-right: (10.2, 11.85) -> (20.8, 15.35))
    n2 = 85
    for i in range(1, n2):
        t = i / (n2 - 1)
        x = 10.2 + t * (20.8 - 10.2)
        y = 11.85 + t * (15.35 - 11.85)
        raw_pts.append((x, y, 2))

    # Segment 3: Lower-right semicircular bend around (20.8, 18.85) from top=15.35 to bot=22.35
    n3 = 70
    for i in range(1, n3):
        t = i / (n3 - 1)
        ang = -0.5 * math.pi + t * math.pi  # -90 deg through 0 deg to +90 deg
        x = 20.8 + 2.85 * math.cos(ang)
        y = 18.85 + 3.50 * math.sin(ang)
        raw_pts.append((x, y, 3))

    # Segment 4: Bottom pass resting on snow mound ((20.8, 22.35) -> mound cradle -> (6.4, 20.2))
    n4 = 95
    for i in range(1, n4):
        t = i / (n4 - 1)
        x = 20.8 - t * (20.8 - 6.4)
        y = 22.35 + 0.55 * math.sin(math.pi * t) - 2.15 * (t ** 1.35)
        raw_pts.append((x, y, 4))

    pts: list[tuple[float, float, float, int]] = []
    s = 0.0
    for idx, (x, y, seg) in enumerate(raw_pts):
        if idx > 0:
            px0, py0, _ = raw_pts[idx - 1]
            s += math.hypot(x - px0, y - py0)
        pts.append((x, y, s, seg))
    return pts


def draw_frozen_scarf_loop() -> Image.Image:
    """
    fa-frozen-scarf-loop (32x32):
    A red and white striped knitted scarf frozen stiff into a standing upright S-curve,
    icicles hanging off its fringed ends, on a little 3/4 top-down snow mound.
    """
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    red = PAL["red"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the little snow mound
    hspan(px, 9, 24, 29, pave[0])
    put(px, 7, 29, pave[1])
    put(px, 8, 29, pave[1])
    put(px, 25, 29, pave[1])
    hspan(px, 11, 22, 30, pave[1])
    put(px, 10, 30, pave[2])
    put(px, 23, 30, pave[2])

    # 2. Little 3/4 top-down snow mound (y=23..29, x=6..26)
    mound_spans = {
        23: (11, 22),
        24: (8, 24),
        25: (7, 25),
        26: (6, 26),
        27: (7, 25),
        28: (9, 24),
        29: (13, 20),
    }
    mound_mask = set()
    for y, (x0, x1) in mound_spans.items():
        for x in range(x0, x1 + 1):
            mound_mask.add((x, y))

    for (x, y) in mound_mask:
        is_edge = any(
            (x + dx, y + dy) not in mound_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Top-left snow rim uses slightly lighter icy slate where lit, darkest ramp outline below
            put(px, x, y, cw[1] if (y <= 24 and x <= 16) else cw[0])
        else:
            # 3/4 top plane (y=24..26) vs shaded front slope (y=27..28)
            if y <= 25:
                if x <= 14:
                    put(px, x, y, white[6])
                elif x <= 20:
                    put(px, x, y, cw[5])
                else:
                    put(px, x, y, cw[4])
            elif y == 26:
                if x <= 12:
                    put(px, x, y, cw[5])
                elif x <= 19:
                    put(px, x, y, cw[4])
                else:
                    put(px, x, y, cw[3])
            else:
                if x <= 14:
                    put(px, x, y, cw[3])
                elif x <= 20:
                    put(px, x, y, cw[2])
                else:
                    put(px, x, y, cw[1])

    # Cast shadow of the standing scarf onto the top of the snow mound
    for x in range(10, 23):
        if (x, 25) in mound_mask:
            put(px, x, 25, cw[2] if x < 18 else cw[1])
        if (x, 26) in mound_mask and 12 <= x <= 22:
            put(px, x, 26, cw[2])

    # 3. Frozenfringed tassels & hanging icicles (back layer details at ends)
    # Upper-right stiff fringed end (splayed from cuff at x=25, y=3..8 out to x=26..29)
    # Three distinct stiff knitted fringe strands + dark/icy outline
    hspan(px, 25, 28, 3, cream[1])
    hspan(px, 25, 28, 4, cream[6])
    put(px, 29, 4, cream[2])

    hspan(px, 25, 27, 5, cream[3])
    hspan(px, 25, 29, 6, white[6])
    put(px, 29, 5, cream[1])
    put(px, 30, 6, cream[1])

    hspan(px, 25, 27, 7, cream[2])
    hspan(px, 25, 28, 8, cream[5])
    put(px, 29, 8, cream[1])
    hspan(px, 25, 28, 9, cw[0])

    # Icicles hanging straight down off upper-right fringed end
    draw_icicle(px, 25, 9, 4)   # y=9..12
    draw_icicle(px, 27, 9, 6)   # y=9..14
    draw_icicle(px, 29, 8, 6)   # y=8..13
    put(px, 26, 9, glass[4])
    put(px, 28, 9, glass[3])

    # Lower-left stiff fringed end (splayed from cuff at x=6, y=18..22 out to x=2..5)
    hspan(px, 3, 6, 17, cream[1])
    hspan(px, 2, 6, 18, cream[6])
    put(px, 1, 18, cream[1])

    hspan(px, 4, 6, 19, cream[2])
    hspan(px, 2, 6, 20, white[6])
    put(px, 1, 20, cream[1])

    hspan(px, 4, 6, 21, cream[2])
    hspan(px, 3, 6, 22, cream[4])
    put(px, 2, 22, cream[1])
    hspan(px, 3, 6, 23, cw[0])

    # Icicles hanging straight down off lower-left fringed end
    draw_icicle(px, 2, 21, 6)   # y=21..26
    draw_icicle(px, 4, 23, 6)   # y=23..28
    draw_icicle(px, 6, 23, 4)   # y=23..26
    put(px, 3, 22, glass[4])
    put(px, 5, 23, glass[3])

    # 4. Upright S-curve red-and-white striped knitted scarf body
    pts = build_scarf_centerline()
    total_len = pts[-1][2]

    # 17 alternating bands: 9 red bands (weight 1.38) and 8 crisp white stripes (weight 0.96)
    band_weights = [1.38 if i % 2 == 0 else 0.96 for i in range(17)]
    weight_sum = sum(band_weights)
    band_edges = [0.0]
    acc = 0.0
    for w in band_weights:
        acc += (w / weight_sum) * total_len
        band_edges.append(acc)

    def is_red_stripe(s_val: float) -> bool:
        for idx in range(17):
            if s_val <= band_edges[idx + 1] or idx == 16:
                return (idx % 2) == 0
        return True

    # Ribbon cross-section metric: rx=2.95, ry=2.68 creates a 6px-tall 3/4 ribbon pass
    rx_rad = 2.95
    ry_rad = 2.68
    scarf_info: dict[tuple[int, int], tuple[float, float, float, int]] = {}

    for y in range(1, 27):
        for x in range(4, 27):
            px_c = x + 0.5
            py_c = y + 0.5
            best_d = 999.0
            best_item = None
            for (cx, cy, s_val, seg) in pts:
                nd = math.hypot((px_c - cx) / rx_rad, (py_c - cy) / ry_rad)
                if nd < best_d:
                    best_d = nd
                    best_item = (cx, cy, s_val, seg)
            if best_d <= 1.0 and best_item is not None:
                scarf_info[(x, y)] = best_item

    # Ensure crisp open inner notches of the S-curve so passes never fuse into a loop
    for x in range(10, 14):
        scarf_info.pop((x, 8), None)
    for x in range(11, 15):
        scarf_info.pop((x, 9), None)
    for x in range(18, 22):
        scarf_info.pop((x, 18), None)
    for x in range(17, 21):
        scarf_info.pop((x, 17), None)

    scarf_mask = set(scarf_info.keys())

    for (x, y), (cx, cy, s_val, seg) in scarf_info.items():
        red_band = is_red_stripe(s_val)
        is_outline = any(
            (x + dx, y + dy) not in scarf_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if is_outline:
            # Material-locked dark ramp outline (frozen icy glint on a few top-left stiff edges)
            if red_band:
                put(px, x, y, red[0])
            else:
                put(px, x, y, white[0])
            continue

        # Interior: check if pixel is on the 1px shaded front thickness face vs 3/4 top ribbon face
        below_is_outline_or_out = (
            (x, y + 1) not in scarf_mask or (x, y + 2) not in scarf_mask
        )
        is_front_thickness = below_is_outline_or_out and ((y + 0.5) > (cy + 0.35))

        # Directional lighting: top-left brightest, right turn (seg==3 or x>=21) darker
        right_shaded = (seg == 3 and x >= 21) or (x >= 23 and y >= 15)
        upper_left_lit = ((y + 0.5) <= cy) and not right_shaded
        knit_rib = ((int(s_val * 1.15) + x + y) % 2) == 0

        if is_front_thickness:
            if red_band:
                put(px, x, y, red[1] if right_shaded else red[2])
            else:
                put(px, x, y, white[1] if right_shaded else white[2])
        else:
            # 3/4 upward-facing knitted ribbon top plane
            if red_band:
                if upper_left_lit:
                    if (x, y - 1) not in scarf_mask or (x, y - 2) not in scarf_mask:
                        put(px, x, y, red[5] if knit_rib else red[4])
                    else:
                        put(px, x, y, red[4] if knit_rib else red[3])
                elif right_shaded:
                    put(px, x, y, red[2] if not knit_rib else red[3])
                else:
                    put(px, x, y, red[3] if knit_rib else red[4])
            else:
                if upper_left_lit:
                    put(px, x, y, white[6] if knit_rib else white[5])
                elif right_shaded:
                    put(px, x, y, white[3] if not knit_rib else white[4])
                else:
                    put(px, x, y, white[5] if knit_rib else white[4])

    # 5. Subtle frost rime highlights on stiff top-left bends & snow nestled against bottom base
    frost_accents = [(7, 6), (8, 5), (14, 3), (15, 3), (23, 17), (10, 20)]
    for fx, fy in frost_accents:
        if (fx, fy) in scarf_mask:
            put(px, fx, fy, glass[6])

    # Small snow puffs overlapping 1px in front of the scarf's bottom curve to seat it in the mound
    put(px, 13, 25, white[6])
    put(px, 14, 25, cw[5])
    put(px, 15, 25, cw[4])
    put(px, 18, 25, cw[5])
    put(px, 19, 25, cw[3])

    return img


def draw_frosted_pear_bell() -> Image.Image:
    """
    fa-frosted-pear-bell (32x32):
    A brass hand bell shaped like a pear, standing upright in strict 3/4 top-down view
    with a short turned wooden handle on top, frost and a little snow on its shoulders.
    """
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    brass = PAL["yellow"]
    wood = PAL["wood"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    glass = PAL["glass"]
    pave = PAL["pavement"]

    # 1. Soft opaque grounding contact shadow beneath the wide flared bell skirt
    shadow_spans = {
        26: (6, 25, pave[1]),
        27: (5, 26, pave[1]),
        28: (7, 24, pave[0]),
        29: (9, 22, pave[0]),
        30: (11, 20, pave[1]),
    }
    for y, (x0, x1, col) in shadow_spans.items():
        hspan(px, x0, x1, y, col)
    put(px, 7, 28, pave[1])
    put(px, 24, 28, pave[1])
    put(px, 9, 29, pave[1])
    put(px, 22, 29, pave[1])

    # 2. Small gleaming brass clapper ball peeking under the front-center rim arch (y=27..29)
    hspan(px, 14, 17, 28, brass[0])
    hspan(px, 14, 17, 29, brass[0])
    put(px, 15, 28, brass[5])
    put(px, 16, 28, brass[3])
    put(px, 15, 29, brass[2])
    put(px, 16, 29, brass[1])

    # 3. Pear-shaped brass bell body + outward-flared 3/4 elliptical skirt rim (y=10..27)
    # Exact symmetric left/right x bounds sculpting narrow pear neck -> plump pear belly -> tucked groove -> flared bell lip
    bell_spans = {
        10: (11, 20),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
        14: (9, 22),
        15: (8, 23),
        16: (7, 24),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (6, 25),   # Pear base curves gently inward before flared bell rim
        21: (5, 26),   # Skirt begins flaring outward
        22: (4, 27),   # Wide flared hand-bell rim
        23: (4, 27),   # Outer elliptical rim corners
        24: (5, 26),   # 3/4 elliptical front hem sweeps smoothly downward
        25: (7, 24),
        26: (9, 22),
        27: (12, 19),
    }

    bell_mask = set()
    for y, (x0, x1) in bell_spans.items():
        for x in range(x0, x1 + 1):
            bell_mask.add((x, y))

    for (x, y) in bell_mask:
        x0, x1 = bell_spans[y]
        is_outline = any(
            (x + dx, y + dy) not in bell_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(px, x, y, brass[0])
            continue

        # Normalized horizontal coordinate across curved cross-section (0=left, 1=right)
        w = max(1.0, float(x1 - x0))
        nx = (x - x0) / w

        # 3/4 elliptical decorative molding groove above the flared bell lip
        dx_center = (x - 15.5) / 11.5
        groove_y = 20.3 + 3.1 * math.sqrt(max(0.0, 1.0 - dx_center * dx_center))
        rim_highlight_y = groove_y + 1.15

        if abs(y - groove_y) < 0.52:
            # Recessed elliptical brass ring groove following 3/4 curvature
            if nx < 0.25:
                col = brass[2]
            elif nx < 0.55:
                col = brass[2] if nx < 0.42 else brass[1]
            else:
                col = brass[1] if nx < 0.82 else brass[0]
            put(px, x, y, col)
        elif abs(y - rim_highlight_y) < 0.65:
            # Upward-facing flared brass bell lip catching top-left light
            if nx < 0.45:
                col = brass[5] if nx > 0.14 else brass[4]
            elif nx < 0.72:
                col = brass[4] if nx < 0.58 else brass[3]
            else:
                col = brass[2] if nx < 0.88 else brass[1]
            put(px, x, y, col)
        else:
            # Smooth 3D pear body metallic shading (top-left specular gleam, golden mid, right core shadow + rim bounce)
            upper_shoulder_boost = (y <= 15)
            if nx < 0.16:
                col = brass[4] if upper_shoulder_boost else brass[3]
            elif nx < 0.36:
                col = brass[5] if (y <= 19 or upper_shoulder_boost) else brass[4]
            elif nx < 0.56:
                col = brass[4] if (nx < 0.45 and y <= 18) else brass[3]
            elif nx < 0.76:
                col = brass[2]
            elif nx < 0.89:
                col = brass[1]
            else:
                # Subtle reflected rim light just inside dark right outline
                col = brass[2] if (15 <= y <= 22) else brass[1]
            put(px, x, y, col)

    # Extra crisp specular gleam curve along the plump upper-left pear swell
    for gx, gy in [(8, 16), (8, 17), (7, 18), (7, 19), (9, 15)]:
        if (gx, gy) in bell_mask:
            put(px, gx, gy, brass[5])

    # 4. Little snow mantle & crystalline frost on the upward-facing 3/4 pear shoulders
    # Left/front-left plump snow cap wrapping around the shoulder (y=10..16, x=8..17)
    snow_left = {
        10: (11, 16),
        11: (10, 17),
        12: (9, 17),
        13: (9, 16),
        14: (8, 15),
        15: (9, 14),
        16: (10, 12),
    }
    # Right shoulder smaller snow patch (y=10..14, x=18..22) leaving brass visible between/below
    snow_right = {
        10: (18, 20),
        11: (18, 21),
        12: (19, 21),
        13: (19, 22),
        14: (20, 21),
    }

    snow_mask = set()
    for sdict in (snow_left, snow_right):
        for y, (x0, x1) in sdict.items():
            for x in range(x0, x1 + 1):
                snow_mask.add((x, y))

    # 1px contact shadow cast by snow lip onto gleaming brass shoulder right below
    for (x, y) in snow_mask:
        if (x, y + 1) not in snow_mask and (x, y + 1) in bell_mask:
            put(px, x, y + 1, brass[1] if x < 16 else brass[0])

    for (x, y) in snow_mask:
        on_outer_bell_edge = (x - 1, y) not in bell_mask or (x + 1, y) not in bell_mask or (x, y - 1) not in bell_mask
        is_snow_border = any(
            (x + dx, y + dy) not in snow_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_outer_bell_edge:
            put(px, x, y, cw[0])
        elif is_snow_border and (x, y + 1) not in snow_mask:
            # Lower thickness lip of the snow drift on the shoulder
            put(px, x, y, cw[3] if x <= 14 else cw[2])
        else:
            # Bright upward-facing 3/4 top snow plane
            if x <= 13 and y <= 14:
                put(px, x, y, white[6])
            elif x <= 16:
                put(px, x, y, cw[5])
            elif x <= 19:
                put(px, x, y, cw[4])
            else:
                put(px, x, y, cw[3])

    # Delicate icy blue-white frost crystals feathering off the snowy shoulders & left flared rim
    frost_pixels = [
        # Left/center shoulder frost tendrils
        (9, 16, glass[6]), (13, 16, glass[6]), (14, 15, glass[5]),
        (15, 14, glass[6]), (16, 13, glass[5]), (13, 17, glass[5]),
        (11, 17, glass[5]), (8, 15, glass[5]),
        # Right shoulder frost crystals
        (18, 13, glass[5]), (19, 14, glass[5]), (20, 15, glass[4]),
        (21, 15, glass[3]), (18, 14, glass[4]),
        # Touch of frost rime along the left-front flared bell lip
        (5, 22, glass[5]), (6, 23, glass[6]), (7, 23, cw[5]),
        (7, 24, glass[5]), (8, 24, glass[6]), (9, 25, glass[4]),
    ]
    for fx, fy, fcol in frost_pixels:
        if (fx, fy) in bell_mask:
            put(px, fx, fy, fcol)

    # 5. Elliptical 3/4 brass ferrule / mounting collar ring (y=8..11, x=12..19)
    ferrule_spans = {
        8: (13, 18),
        9: (12, 19),
        10: (12, 19),
        11: (14, 17),
    }
    ferrule_mask = set()
    for y, (x0, x1) in ferrule_spans.items():
        for x in range(x0, x1 + 1):
            ferrule_mask.add((x, y))

    for (x, y) in ferrule_mask:
        is_edge = any(
            (x + dx, y + dy) not in ferrule_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and y == 11:
            put(px, x, y, brass[1])
        elif (x - 1, y) not in ferrule_mask or (x + 1, y) not in ferrule_mask:
            put(px, x, y, brass[0])
        else:
            if x <= 14:
                put(px, x, y, brass[5])
            elif x <= 16:
                put(px, x, y, brass[4])
            else:
                put(px, x, y, brass[2])

    # 6. Short turned wooden handle standing upright on top (y=2..9, with clear 3/4 oval top plane!)
    handle_spans = {
        2: (14, 17),   # Top back rim outline
        3: (13, 18),   # Broad 3/4 top oval face of wooden knob
        4: (13, 18),   # Front curve of top oval face
        5: (13, 18),   # Upper turned wooden bulb
        6: (14, 17),   # Turned handle waist
        7: (14, 17),   # Turned handle waist
        8: (13, 18),   # Base seating into brass ferrule
        9: (14, 17),   # Curved 3/4 base join
    }
    handle_mask = set()
    for y, (x0, x1) in handle_spans.items():
        for x in range(x0, x1 + 1):
            handle_mask.add((x, y))

    for (x, y) in handle_mask:
        x0, x1 = handle_spans[y]
        if x == x0 or x == x1 or y == 2 or (y == 9 and (x, y + 1) not in handle_mask):
            put(px, x, y, wood[0])
        elif y == 3:
            # Clearly visible 3/4 circular/oval top end-grain plane of the wooden handle
            put(px, x, y, wood[6] if x <= 15 else wood[5])
        elif y == 4:
            # Front bevel of the top plane
            if x == 14:
                put(px, x, y, wood[6])
            elif x <= 16:
                put(px, x, y, wood[5])
            else:
                put(px, x, y, wood[4])
        else:
            # Turned cylindrical wooden shaft shaded left-to-right
            if x == x0 + 1:
                put(px, x, y, wood[5])
            elif x <= 15:
                put(px, x, y, wood[4])
            elif x == 16:
                put(px, x, y, wood[3])
            else:
                put(px, x, y, wood[2])

    # Tiny touch of frost/snow perched on the upper-left rim of the wooden knob
    put(px, 14, 3, wood[6])
    put(px, 13, 3, wood[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: image size must be {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-frozen-scarf-loop": draw_frozen_scarf_loop(),
        "fa-frosted-pear-bell": draw_frosted_pear_bell(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()