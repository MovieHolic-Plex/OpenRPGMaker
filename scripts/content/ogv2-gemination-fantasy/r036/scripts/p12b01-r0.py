import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def blade_half_width(t: float) -> float:
    """Smooth oval canoe paddle blade profile from tip (t=0) to throat (t=1)."""
    if t <= 0.0:
        return 1.15
    if t < 0.42:
        u = (0.42 - t) / 0.42
        return 1.05 + 1.85 * math.sqrt(max(0.0, 1.0 - u * u))
    if t <= 1.0:
        k = (t - 0.42) / 0.58
        return 1.0 + 1.90 * 0.5 * (1.0 + math.cos(math.pi * k))
    return 1.0


def draw_horizontal_canoe_paddle(
    img: Image.Image,
    x_tip: int,
    y_tip: float,
    x_throat: int,
    y_throat: float,
    x_shaft_end: int,
    y_shaft_end: float,
    shade_shift: int = 0,
) -> set[tuple[int, int]]:
    """
    Draws a nearly horizontal canoe paddle with a broad flat oval blade,
    central carved spine ridge, wood inlay band, long 1px-core thin shaft,
    and perpendicular T-grip handle. Returns painted pixel coordinates.
    """
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]

    c_out_top = cedar[0]
    c_out_bot = wood[0]
    c_hi2 = cedar[max(2, 6 - shade_shift)]
    c_hi1 = cedar[max(2, 5 - shade_shift)]
    c_mid = cedar[max(1, 4 - shade_shift)]
    c_sh1 = cedar[max(1, 3 - shade_shift)]
    c_sh2 = cedar[max(1, 2 - shade_shift)]

    step = 1 if x_throat > x_tip else -1
    blade_len = abs(x_throat - x_tip)

    blade_spans: dict[int, tuple[int, int, float, float]] = {}
    for i in range(blade_len + 1):
        x = x_tip + i * step
        t = i / float(blade_len)
        yc = y_tip + (y_throat - y_tip) * t
        hw = blade_half_width(t)
        y0 = int(math.floor(yc - hw + 0.5))
        y1 = int(math.floor(yc + hw + 0.5))
        if y1 - y0 < 2:
            y0 = int(round(yc)) - 1
            y1 = int(round(yc)) + 1
        blade_spans[x] = (y0, y1, yc, t)

    painted: set[tuple[int, int]] = set()

    # 1. Render broad flat oval blade
    for x, (y0, y1, yc, t) in blade_spans.items():
        for y in range(y0, y1 + 1):
            is_tip_col = x == x_tip
            prev_span = blade_spans.get(x - step)
            next_span = blade_spans.get(x + step)
            exposed_prev = prev_span is None or y < prev_span[0] or y > prev_span[1]
            exposed_next = (next_span is not None) and (y < next_span[0] or y > next_span[1])

            if y == y0 or is_tip_col or exposed_prev or exposed_next:
                col = c_out_bot if y >= yc + 0.5 else c_out_top
            elif y == y1:
                col = c_out_bot
            else:
                # Interior wood shading of the flat oval blade
                inlay_stripe = 0.20 <= t <= 0.26
                walnut_edge = 0.26 < t <= 0.31
                if inlay_stripe:
                    col = cream[5 - shade_shift] if y <= yc else cream[3 - min(1, shade_shift)]
                elif walnut_edge:
                    col = wood[3] if y <= yc else wood[2]
                elif y == y0 + 1:
                    # Top bevel catching top-left light
                    left_side = (x < (x_tip + x_throat) * 0.5)
                    col = c_hi2 if left_side else c_hi1
                elif 0.42 <= t <= 0.98 and y == int(round(yc)):
                    # Carved central spine ridge extending from shaft into flat blade
                    col = c_hi1
                elif 0.42 <= t <= 0.98 and y == int(round(yc)) + 1 and y < y1 - 1:
                    col = c_sh2
                elif y == y1 - 1:
                    col = c_sh2
                elif y < yc:
                    col = c_mid
                else:
                    col = c_sh1

            put(img, x, y, col)
            painted.add((x, y))

    # 2. Render long thin shaft (strict 1px wood core + 1px dark outlines)
    shaft_step = 1 if x_shaft_end >= x_throat else -1
    shaft_cols = abs(x_shaft_end - x_throat)
    y_start_shaft = y_throat + (y_throat - y_tip) / max(1.0, float(blade_len))
    x_first = x_throat + shaft_step

    last_y_core = int(round(y_throat))
    if shaft_cols >= 1:
        span_len = max(1, abs(x_shaft_end - x_first))
        for j in range(abs(x_shaft_end - x_first) + 1):
            x = x_first + j * shaft_step
            u = j / float(span_len) if span_len > 0 else 0.0
            yc = y_start_shaft + (y_shaft_end - y_start_shaft) * u
            y_core = int(round(yc))
            last_y_core = y_core

            put(img, x, y_core - 1, c_out_top)
            shaft_col = c_hi1 if u < 0.55 else c_mid
            put(img, x, y_core, shaft_col)
            put(img, x, y_core + 1, c_out_bot)
            painted.update({(x, y_core - 1), (x, y_core), (x, y_core + 1)})

    # 3. Render T-grip handle perpendicular to the end of the shaft
    xg = x_shaft_end + shaft_step
    xc = xg + shaft_step
    yg = last_y_core

    # Back outline corners of the T-flange
    put(img, x_shaft_end, yg - 2, c_out_top)
    put(img, x_shaft_end, yg + 2, c_out_bot)
    painted.update({(x_shaft_end, yg - 2), (x_shaft_end, yg + 2)})

    # Wood cross-bar of T-grip (5px tall including top/bottom outline)
    put(img, xg, yg - 2, c_out_top)
    put(img, xg, yg - 1, c_hi2)
    put(img, xg, yg, c_hi1)
    put(img, xg, yg + 1, c_sh1)
    put(img, xg, yg + 2, c_out_bot)
    for dy in range(-2, 3):
        painted.add((xg, yg + dy))

    # Outer outline cap of T-grip
    put(img, xc, yg - 1, c_out_top)
    put(img, xc, yg, c_out_bot)
    put(img, xc, yg + 1, c_out_bot)
    painted.update({(xc, yg - 1), (xc, yg), (xc, yg + 1)})

    return painted


def draw_canoe_paddle_settee() -> Image.Image:
    random.seed(42)
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    green = PAL["green"]
    midori = PAL["midori"]
    asphalt = PAL["asphalt"]

    # ------------------------------------------------------------------
    # 1. Soft opaque contact shadow on the ground (y = 28..30)
    # ------------------------------------------------------------------
    draw.rectangle([3, 28, 44, 29], fill=asphalt[1])
    draw.rectangle([2, 29, 8, 30], fill=asphalt[1])
    draw.rectangle([39, 29, 45, 30], fill=asphalt[1])
    draw.rectangle([3, 28, 7, 29], fill=asphalt[0])
    draw.rectangle([40, 28, 44, 29], fill=asphalt[0])
    draw.rectangle([7, 28, 40, 28], fill=asphalt[0])

    # ------------------------------------------------------------------
    # 2. Recessed rear birch legs & back posts (behind paddles & seat)
    # ------------------------------------------------------------------
    # Rear legs peeking below the low plank seat
    for lx in (7, 38):
        put(img, lx, 27, cream[0])
        put(img, lx + 1, 27, cream[2])
        put(img, lx + 2, 27, cream[0])
        put(img, lx, 28, cream[0])
        put(img, lx + 1, 28, cream[0])
        put(img, lx + 2, 28, cream[0])

    # Left rear birch upright post (x = 5..7, y = 5..14)
    for y in range(5, 15):
        put(img, 5, y, cream[0])
        put(img, 6, y, cream[4] if y < 10 else cream[3])
        put(img, 7, y, cream[0])
    put(img, 6, 5, cream[0])
    put(img, 6, 8, cream[1])  # birch bark lenticel mark

    # Right rear birch upright post (x = 40..42, y = 5..14)
    for y in range(5, 15):
        put(img, 40, y, cream[0])
        put(img, 41, y, cream[3] if y < 10 else cream[2])
        put(img, 42, y, cream[0])
    put(img, 41, 5, cream[0])
    put(img, 41, 9, cream[1])  # birch bark lenticel mark

    # Small recessed birch mounting blocks anchoring inner paddle grips to seat back
    for bx in (16, 33):
        for y in range(12, 15):
            put(img, bx, y, cream[0])
            put(img, bx + 1, y, cream[2])
            put(img, bx + 2, y, cream[0])

    # ------------------------------------------------------------------
    # 3. Backrest: Three crossed horizontal canoe paddles (y = 0..13)
    #    Three broad oval blades form the scalloped top edge;
    #    their three long thin shafts cross cleanly below with open air gaps.
    # ------------------------------------------------------------------
    # Back paddle (Paddle 2): Center oval blade (x=30->18), shaft down-left to T-grip at x=2..3
    p2_pixels = draw_horizontal_canoe_paddle(
        img,
        x_tip=30,
        y_tip=2.2,
        x_throat=18,
        y_throat=4.6,
        x_shaft_end=4,
        y_shaft_end=9.8,
        shade_shift=1,
    )

    # Middle paddle (Paddle 3): Right oval blade (x=45->33), shaft down-left to T-grip at x=16..17
    p3_pixels = draw_horizontal_canoe_paddle(
        img,
        x_tip=45,
        y_tip=2.6,
        x_throat=33,
        y_throat=5.3,
        x_shaft_end=18,
        y_shaft_end=10.6,
        shade_shift=0,
    )

    # Front paddle (Paddle 1): Left oval blade (x=2->14), shaft down-right to T-grip at x=34..35
    p1_pixels = draw_horizontal_canoe_paddle(
        img,
        x_tip=2,
        y_tip=2.6,
        x_throat=14,
        y_throat=5.3,
        x_shaft_end=33,
        y_shaft_end=11.0,
        shade_shift=0,
    )

    # Add subtle 1px overlap shadow on back shafts immediately adjacent to front shaft crossings
    for (px, py) in p1_pixels:
        for nx, ny in ((px - 1, py), (px + 1, py)):
            if (nx, ny) in p2_pixels or (nx, ny) in p3_pixels:
                if (nx, ny) not in p1_pixels:
                    cur = img.getpixel((nx, ny))
                    if cur in (cedar[5], cedar[4]):
                        put(img, nx, ny, cedar[2])

    # Tiny wooden dowel lashing pegs at the two shaft crossings
    put(img, 16, 6, cream[5])
    put(img, 25, 9, cream[5])

    # ------------------------------------------------------------------
    # 4. Low Birch Plank Seat & Stretched Green Wool Pad (y = 14..26)
    # ------------------------------------------------------------------
    # Bare birch seat planks visible on left (x=6..7) and right (x=40..41) ends of top plane
    for y in range(14, 23):
        if y == 14:
            for x in (6, 7, 40, 41):
                put(img, x, y, cream[0])
        elif y in (17, 20):
            # Horizontal plank joints across visible birch seat ends
            put(img, 6, y, cream[2])
            put(img, 7, y, cream[2])
            put(img, 40, y, cream[1])
            put(img, 41, y, cream[1])
        else:
            put(img, 6, y, cream[5])
            put(img, 7, y, cream[4])
            put(img, 40, y, cream[4])
            put(img, 41, y, cream[3])

    # Front apron / edge of low birch plank seat (x = 6..41, y = 23..26)
    for x in range(6, 42):
        # Top-left to right subtle lighting gradient across the long birch plank rail
        lit_plank = cream[5] if x < 18 else (cream[4] if x < 32 else cream[3])
        mid_plank = cream[3] if x < 20 else cream[2]
        low_plank = cream[2] if x < 24 else cream[1]

        put(img, x, 23, lit_plank)
        put(img, x, 24, mid_plank)
        put(img, x, 25, low_plank)
        put(img, x, 26, cream[0])

    # Plank joinery details & wooden pegs on the low birch plank apron
    for px in (7, 16, 24, 31, 40):
        put(img, px, 24, cream[1])
    for x in range(9, 15):
        put(img, x, 24, cream[4])
    for x in range(26, 33):
        put(img, x, 25, cream[2])

    # Green wool pad stretched tightly over the birch plank seat (x = 8..39, y = 14..23)
    # Top outline tucked under backrest
    for x in range(8, 40):
        put(img, x, 14, green[0])

    # Left & right vertical edges of the stretched wool pad
    for y in range(15, 23):
        put(img, 8, y, green[0])
        put(img, 39, y, green[0])

    # Lush 3/4 top plane of the green wool pad (y = 15..21)
    for y in range(15, 22):
        for x in range(9, 39):
            if y == 15:
                col = green[4] if x < 28 else green[3]
            elif x == 9 and y < 20:
                col = green[4]
            elif x == 38:
                col = green[2]
            elif y == 21:
                # Front roll highlight before cushion turns downward
                col = green[4] if x < 22 else green[3]
            else:
                # Subtle woven wool texture pattern
                weave = ((x * 3 + y * 5) % 7 == 0)
                fleck = ((x + y * 2) % 9 == 0)
                if weave:
                    col = midori[4]
                elif fleck and x < 26:
                    col = midori[5]
                else:
                    col = green[3]
            put(img, x, y, col)

    # Two-seat center stitched division seam (x = 23..24) & four wool button tufts
    for y in range(15, 22):
        put(img, 23, y, green[2])
        if y in (16, 18, 20):
            put(img, 24, y, midori[4])

    for tx, ty in ((14, 18), (19, 18), (28, 18), (33, 18)):
        put(img, tx, ty, green[1])
        put(img, tx + 1, ty, green[4])
        put(img, tx, ty - 1, green[2])

    # Front wrapped face of the stretched green wool pad (y = 22..23)
    for x in range(9, 39):
        sh_col = green[2] if (x < 23 and x != 23) else green[1]
        if x == 23:
            sh_col = green[1]
        put(img, x, 22, sh_col)
        put(img, x, 23, green[0])

    # Two neat green wool tie-down straps wrapping over the plank front (x=13..14, x=33..34)
    for sx in (13, 33):
        put(img, sx, 23, green[2])
        put(img, sx + 1, 23, green[1])
        put(img, sx, 24, green[1])
        put(img, sx + 1, 24, green[0])
        put(img, sx, 25, green[0])

    # ------------------------------------------------------------------
    # 5. Birch Armrests (3/4 top planes) & Stout Front Legs (x=2..5, x=42..45)
    # ------------------------------------------------------------------
    # Left birch armrest top plane (x = 2..5, y = 13..20)
    put(img, 3, 13, cream[0])
    put(img, 4, 13, cream[0])
    for y in range(14, 19):
        put(img, 2, y, cream[0])
        put(img, 3, y, cream[6])
        put(img, 4, y, cream[5])
        put(img, 5, y, cream[0])
    put(img, 4, 16, cream[2])  # birch bark lenticel
    # Left armrest rounded front nose (y = 19..20)
    put(img, 2, 19, cream[0])
    put(img, 3, 19, cream[5])
    put(img, 4, 19, cream[3])
    put(img, 5, 19, cream[0])
    for x in range(2, 6):
        put(img, x, 20, cream[0])

    # Left birch front leg (x = 2..5, y = 21..29)
    for y in range(21, 29):
        put(img, 2, y, cream[0])
        put(img, 3, y, cream[3] if y == 21 else cream[5])
        put(img, 4, y, cream[2] if y == 21 else cream[3])
        put(img, 5, y, cream[0])
    put(img, 3, 24, cream[1])  # birch bark lenticel
    put(img, 4, 27, cream[1])
    put(img, 3, 29, cream[0])
    put(img, 4, 29, cream[0])

    # Right birch armrest top plane (x = 42..45, y = 13..20)
    put(img, 43, 13, cream[0])
    put(img, 44, 13, cream[0])
    for y in range(14, 19):
        put(img, 42, y, cream[0])
        put(img, 43, y, cream[5])
        put(img, 44, y, cream[4])
        put(img, 45, y, cream[0])
    put(img, 44, 17, cream[2])  # birch bark lenticel
    # Right armrest rounded front nose (y = 19..20)
    put(img, 42, 19, cream[0])
    put(img, 43, 19, cream[4])
    put(img, 44, 19, cream[2])
    put(img, 45, 19, cream[0])
    for x in range(42, 46):
        put(img, x, 20, cream[0])

    # Right birch front leg (x = 42..45, y = 21..29)
    for y in range(21, 29):
        put(img, 42, y, cream[0])
        put(img, 43, y, cream[2] if y == 21 else cream[4])
        put(img, 44, y, cream[1] if y == 21 else cream[2])
        put(img, 45, y, cream[0])
    put(img, 44, 23, cream[1])  # birch bark lenticel
    put(img, 43, 26, cream[1])
    put(img, 43, 29, cream[0])
    put(img, 44, 29, cream[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_canoe_paddle_settee()
    validate_sprite(sprite, (48, 32))

    out_path = os.path.join(str(out_dir), "fa-canoe-paddle-settee.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()