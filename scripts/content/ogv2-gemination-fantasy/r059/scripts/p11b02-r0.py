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


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: illegal RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )


def sash_stripe_color(stripe_idx: int, shade_level: int) -> tuple[int, int, int, int]:
    """
    Returns color for a striped pirate sash (repeating 5px pattern:
    2px cream, 1px gold pinstripe, 2px deep navy).
    shade_level: 0 = dark outline, 1 = shadow, 2 = mid, 3 = bright highlight
    """
    m = stripe_idx % 5
    if m in (0, 1):
        table = [C("cream", 0), C("cream", 3), C("cream", 5), C("cream", 6)]
    elif m == 2:
        table = [C("yellow", 0), C("yellow", 2), C("yellow", 3), C("yellow", 4)]
    else:
        table = [C("navy", 0), C("navy", 2), C("navy", 3), C("navy", 4)]
    return table[max(0, min(3, shade_level))]


def draw_pirate_sash_cushion() -> Image.Image:
    """
    32x16 px strict 3/4 top-down sprite:
    A tailored square crimson floor cushion on the left/center (x=1..19, y=1..13)
    with a clearly visible foreshortened square top plane (y=1..6) above a plump
    front face (y=7..13). A high-contrast cream/gold/navy striped sash wraps
    snugly around the cushion's middle into a simple compact knot on the right
    (x=16..20, y=3..7), with two flat striped sash ends lying flat to the right
    side (x=20..30, y=6..13).
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque contact shadow beneath cushion and flat sash ends
    draw.line([(3, 14), (29, 14)], fill=C("asphalt", 1))
    put(img, 2, 14, C("asphalt", 2))
    put(img, 30, 14, C("asphalt", 2))
    draw.line([(21, 10), (29, 10)], fill=C("asphalt", 1))
    put(img, 30, 10, C("asphalt", 2))

    # 2. Square red cushion in 3/4 perspective (slight foreshortening from back y=1 to front y=6)
    # Back outline
    draw.line([(3, 1), (17, 1)], fill=C("maple", 0))

    # Back visible strip of square red top plane (y=2)
    put(img, 2, 2, C("maple", 0))
    for x in range(3, 18):
        if x <= 6:
            col = C("red", 5) if x == 3 else C("red", 4)
        elif x <= 13:
            col = C("red", 3)
        else:
            col = C("red", 2)
        put(img, x, 2, col)
    put(img, 18, 2, C("maple", 0))

    # Front visible strip & bright piped ridge of square top plane (y=6)
    put(img, 1, 6, C("maple", 0))
    for x in range(2, 19):
        if x <= 10:
            col = C("red", 5)
        elif x <= 15:
            col = C("red", 4)
        else:
            col = C("red", 3)
        put(img, x, 6, col)
    put(img, 19, 6, C("maple", 0))

    # Corner seam accents on top plane so square pillow corners read sharply
    put(img, 3, 2, C("red", 5))
    put(img, 17, 2, C("red", 3))
    put(img, 2, 6, C("red", 4))
    put(img, 18, 6, C("red", 2))

    # Plump front face of the square red cushion (y=7..12) + bottom outline (y=13)
    for y in range(7, 13):
        put(img, 1, y, C("maple", 0))
        put(img, 19, y, C("maple", 0))
        for x in range(2, 19):
            # Top-left to bottom-right shading across plump front face
            if y == 7:
                col = C("red", 4) if x <= 7 else (C("red", 3) if x <= 14 else C("red", 2))
            elif y in (8, 9):
                col = C("red", 3) if x <= 8 else (C("red", 2) if x <= 14 else C("red", 1))
            elif y in (10, 11):
                col = C("red", 2) if x <= 9 else (C("red", 1) if x <= 15 else C("maple", 1))
            else:  # y == 12 under-tuck
                col = C("red", 1) if x <= 8 else C("maple", 1)

            # Vertical plush upholstery pleats at x=7 and x=13
            if x in (7, 13) and 8 <= y <= 11:
                col = C("red", 1) if x == 13 or y >= 10 else C("red", 2)
            elif x in (8, 14) and 8 <= y <= 10:
                col = C("red", 4) if x == 8 and y == 8 else C("red", 3)

            # Tailored vertical corner welts at x=2 and x=18
            if x == 2 and y <= 10:
                col = C("red", 3) if y <= 8 else C("red", 2)
            if x == 18:
                col = C("maple", 1)

            put(img, x, y, col)

    # Bottom outline of square cushion
    draw.line([(2, 13), (18, 13)], fill=C("maple", 0))

    # 3. Striped sash cinched horizontally around the cushion (y=3..5 on top, wrapping down left edge)
    for x in range(2, 17):
        put(img, x, 3, sash_stripe_color(x, 3 if x <= 11 else 2))
        put(img, x, 4, sash_stripe_color(x, 2))
        put(img, x, 5, sash_stripe_color(x, 1))

    # Left side wrap of sash hugging the cushion edge (x=1..2, y=3..9) indicating full wraparound
    for y in range(3, 9):
        put(img, 1, y, sash_stripe_color(2, 0))
        if y >= 6:
            put(img, 2, y, sash_stripe_color(2, 2 if y <= 7 else 1))
    put(img, 2, 9, sash_stripe_color(2, 0))

    # Subtle 1px cast shadow from sash onto red cushion top along y=6
    for x in range(4, 16):
        if x % 5 in (3, 4):
            put(img, x, 6, C("red", 4) if x <= 10 else C("red", 3))

    # 4. Flat striped sash ends lying to the right side (x=20..30, y=6..13)
    # Upper flat sash tail (x=20..29, y=6..9)
    for x in range(20, 28):
        s_idx = x + 1
        shade_top = 2 if x == 20 else 3
        shade_bot = 1 if x <= 21 else 2
        put(img, x, 6, sash_stripe_color(s_idx, 0))
        put(img, x, 7, sash_stripe_color(s_idx, shade_top))
        put(img, x, 8, sash_stripe_color(s_idx, shade_bot))
        put(img, x, 9, sash_stripe_color(s_idx, 0))
    # Straight gold hem & flat cream fringe on upper tail end (x=28..29)
    put(img, 28, 6, C("yellow", 0))
    put(img, 28, 7, C("yellow", 4))
    put(img, 28, 8, C("yellow", 3))
    put(img, 28, 9, C("yellow", 0))
    put(img, 29, 7, C("cream", 6))
    put(img, 29, 8, C("cream", 4))

    # Lower flat sash tail overlapping slightly below (x=19..30, y=9..13)
    for x in range(19, 29):
        s_idx = x + 3
        shade_hi = 1 if x <= 20 else 3
        shade_mid = 1 if x <= 20 else 2
        shade_lo = 1
        put(img, x, 9, sash_stripe_color(s_idx, 0))
        put(img, x, 10, sash_stripe_color(s_idx, shade_hi))
        put(img, x, 11, sash_stripe_color(s_idx, shade_mid))
        put(img, x, 12, sash_stripe_color(s_idx, shade_lo))
        put(img, x, 13, sash_stripe_color(s_idx, 0))
    # Straight gold hem & flat cream fringe on lower tail end (x=29..30)
    put(img, 29, 9, C("yellow", 0))
    put(img, 29, 10, C("yellow", 4))
    put(img, 29, 11, C("yellow", 3))
    put(img, 29, 12, C("yellow", 2))
    put(img, 29, 13, C("yellow", 0))
    put(img, 30, 10, C("cream", 6))
    put(img, 30, 11, C("cream", 4))
    put(img, 30, 12, C("cream", 5))

    # 5. Simple compact knot at right side of cushion (x=16..20, y=3..8) tying the sash
    knot_outline = [
        (17, 3), (18, 3), (19, 3),
        (16, 4), (20, 4),
        (16, 5), (20, 5),
        (16, 6), (20, 6),
        (16, 7), (20, 7),
        (17, 8), (18, 8), (19, 8),
    ]
    for kx, ky in knot_outline:
        put(img, kx, ky, C("navy", 0) if (kx >= 19 or ky >= 7) else C("cream", 0))

    # Folded striped fabric inside the simple knot
    knot_fill = {
        (17, 4): C("cream", 6), (18, 4): C("cream", 5), (19, 4): C("yellow", 4),
        (17, 5): C("cream", 5), (18, 5): C("yellow", 3), (19, 5): C("navy", 3),
        (17, 6): C("navy", 3),  (18, 6): C("cream", 4), (19, 6): C("navy", 2),
        (17, 7): C("navy", 2),  (18, 7): C("cream", 3), (19, 7): C("navy", 1),
    }
    for (kx, ky), col in knot_fill.items():
        put(img, kx, ky, col)

    return img


def draw_tamarind_cargo_hamper() -> Image.Image:
    """
    32x32 px strict 3/4 top-down sprite:
    A squat woven red-wicker basket/hamper seen from above at a 3/4 angle,
    with an unmistakable over-under wicker weave on the front wall, braided rim,
    and rolled side lug handles, filled with many brown segmented tamarind pods
    lying completely flat inside the basket opening (zero pods sticking up).
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cx = 15.5
    rim_cy = 8.5
    rx_out, ry_out = 13.5, 5.5
    rx_in, ry_in = 11.0, 3.6

    # 1. Soft opaque contact shadow under the basket base
    for y in range(25, 31):
        for x in range(3, 30):
            dx = (x - (cx + 0.5)) / 11.8
            dy = (y - 27.3) / 3.1
            d2 = dx * dx + dy * dy
            if d2 <= 0.72:
                put(img, x, y, C("asphalt", 1))
            elif d2 <= 1.0:
                put(img, x, y, C("asphalt", 2))

    # Helper for basket lower body geometry (tapered cylinder + elliptical bottom)
    def in_body(x: int, y: int) -> bool:
        if y < 9 or y > 28:
            return False
        dx = x - cx
        if y <= 24:
            t = (y - 9.0) / 15.0
            rx_here = 12.8 - 2.0 * t
            return abs(dx) <= rx_here
        else:
            nx = dx / 10.8
            ny = (y - 24.0) / 4.2
            return (nx * nx + ny * ny) <= 1.0

    # 2. Woven red-wicker front body (y=9..28)
    wicker_ramp = [
        C("red", 0),    # 0: darkest outline
        C("red", 1),    # 1: deep weave crevice / right shadow
        C("red", 2),    # 2: dark mid wicker
        C("red", 3),    # 3: lit mid wicker
        C("red", 4),    # 4: bright wicker highlight
        C("red", 5),    # 5: top-left specular wicker highlight
    ]

    for y in range(9, 29):
        for x in range(1, 31):
            if not in_body(x, y):
                continue

            # Self-colored dark outline on outer edges of body
            if (
                not in_body(x - 1, y)
                or not in_body(x + 1, y)
                or not in_body(x, y + 1)
            ):
                put(img, x, y, wicker_ramp[0])
                continue

            dx = x - cx
            t = min(1.0, max(0.0, (y - 9.0) / 15.0))
            rx_here = 12.8 - 2.0 * t
            u = dx / max(1.0, rx_here)  # -1 (left) .. +1 (right)

            # Bottom boundary at this column for braided foot trim
            y_bot = 24.0 + 4.2 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 10.8) ** 2)))
            dist_from_bot = y_bot - y

            # Front rim overhang line for cast shadow under rim
            y_rim_front = rim_cy + ry_out * math.sqrt(
                max(0.0, 1.0 - min(1.0, (dx / rx_out) ** 2))
            )

            # Base cylindrical illumination from top-left
            if u < -0.35:
                base_idx = 4
            elif u < 0.25:
                base_idx = 3
            elif u < 0.68:
                base_idx = 2
            else:
                base_idx = 1

            if dist_from_bot <= 2.1:
                # Sturdy braided base ring
                if dist_from_bot > 1.4:
                    idx = max(1, base_idx - 2)
                else:
                    twist = (x + y) % 3
                    idx = base_idx + (1 if twist == 0 else (0 if twist == 1 else -1))
            else:
                # Over-under checkerboard basketweave pattern
                col_cell = (x - 2) // 3
                cx_mod = (x - 2) % 3
                row_cell = (y - 11) // 2
                ry_mod = (y - 11) % 2

                if (row_cell + col_cell) % 2 == 0:
                    # Horizontal wicker strip passes OVER vertical rib
                    if ry_mod == 0:
                        delta = 1 if cx_mod in (0, 1) else -1
                    else:
                        delta = 0 if cx_mod == 1 else -1
                else:
                    # Vertical wicker rib passes OVER horizontal strip
                    if cx_mod == 1:
                        delta = 1 if ry_mod == 0 else 0
                    else:
                        delta = -1 if ry_mod == 1 else 0

                idx = base_idx + delta

                # Cast shadow directly beneath overhanging braided top rim
                if y_rim_front < y <= y_rim_front + 1.6:
                    idx -= 1

            idx = max(1, min(5, idx))
            put(img, x, y, wicker_ramp[idx])

    # Helper tests for outer rim (including small rolled side lug handles) and inner mouth
    def in_outer_rim(x: int, y: int) -> bool:
        nx = (x - cx) / rx_out
        ny = (y - rim_cy) / ry_out
        if (nx * nx + ny * ny) <= 1.0:
            return True
        # Low horizontal rolled wicker side handles at y=8..11 (well below top y=3)
        if 8 <= y <= 11 and (x in (1, 2) or x in (29, 30)):
            return True
        return False

    def in_inner_mouth(x: int, y: int) -> bool:
        nx = (x - cx) / rx_in
        ny = (y - (rim_cy + 0.3)) / ry_in
        return (nx * nx + ny * ny) <= 1.0

    def draw_rim_pixel(x: int, y: int) -> None:
        # Outer border of rim
        if (
            not in_outer_rim(x - 1, y)
            or not in_outer_rim(x + 1, y)
            or not in_outer_rim(x, y - 1)
            or not in_outer_rim(x, y + 1)
        ):
            put(img, x, y, wicker_ramp[0])
            return
        # Inner lip bordering the tamarind cavity
        if (
            in_inner_mouth(x - 1, y)
            or in_inner_mouth(x + 1, y)
            or in_inner_mouth(x, y - 1)
            or in_inner_mouth(x, y + 1)
        ):
            # Lit front-inner lip vs shadowed back-inner lip
            if y >= rim_cy + 1:
                put(img, x, y, wicker_ramp[2])
            else:
                put(img, x, y, wicker_ramp[0])
            return

        # Braided rope texture along rim thickness
        dx = (x - cx) / rx_out
        dy = (y - rim_cy) / ry_out
        light = -dx * 0.7 - dy * 0.7
        if light > 0.35:
            b_idx = 4
        elif light > -0.15:
            b_idx = 3
        else:
            b_idx = 2
        twist = (x - y) % 3
        if twist == 0:
            b_idx = min(5, b_idx + 1)
        elif twist == 2:
            b_idx = max(1, b_idx - 1)
        put(img, x, y, wicker_ramp[b_idx])

    # 3. Draw full rim and dark interior cavity floor
    for y in range(2, 16):
        for x in range(1, 31):
            if in_inner_mouth(x, y):
                # Deep shadowed interior floor beneath tamarind pods
                put(img, x, y, C("darkwood", 1) if y <= 7 else C("wood", 1))
            elif in_outer_rim(x, y):
                draw_rim_pixel(x, y)

    # 4. Draw many brown segmented tamarind pods lying flat inside the cavity
    # Strictly clipped to in_inner_mouth(x, y) so ZERO pixels stick up above the rim.
    pod_ramp = [
        C("wood", 0),  # 0: dark outline / crevice between pods
        C("wood", 1),  # 1: deep shadow
        C("wood", 2),  # 2: dark brown shell
        C("wood", 3),  # 3: rich brown pod body
        C("wood", 4),  # 4: warm brown upper shell
        C("wood", 5),  # 5: plump seed-bulge highlight
        C("wood", 6),  # 6: top-left specular pod sheen
    ]

    def put_clipped_pod(px_x: int, px_y: int, col: tuple[int, int, int, int]) -> None:
        if in_inner_mouth(px_x, px_y):
            put(img, px_x, px_y, col)

    def stamp_flat_pod(x0: int, y0: int, length: int, arch_dir: int, brightness: int) -> None:
        """
        Draws one horizontal, gently curved, segmented brown tamarind pod lying flat.
        length: 5..7 px
        arch_dir: -1 (gentle upward arch), 0 (flat), +1 (gentle downward curve)
        brightness: -1 (back/recessed) or 0 (normal/lit)
        """
        for i in range(length):
            mid_dist = abs(i - (length - 1) / 2.0)
            is_tip = (i == 0 or i == length - 1)
            y_off = 0
            if arch_dir == -1 and not is_tip:
                y_off = 0
            elif arch_dir == -1 and is_tip:
                y_off = 1
            elif arch_dir == 1 and not is_tip:
                y_off = 1

            px_x = x0 + i
            py = y0 + y_off

            # Seed-segment bulges every 2 pixels along the pod
            is_bulge = (i % 2 == 1) and not is_tip
            hi = max(2, min(6, (6 if (is_bulge and i <= 2) else (5 if is_bulge else 4)) + brightness))
            mid = max(2, min(5, (4 if is_bulge else 3) + brightness))
            lo = max(1, min(4, 2 + brightness))

            # Dark separation outline around pod tips & underside so pods don't merge
            put_clipped_pod(px_x, py - 1, pod_ramp[0])
            if is_tip:
                put_clipped_pod(px_x, py, pod_ramp[mid])
                put_clipped_pod(px_x, py + 1, pod_ramp[0])
            else:
                put_clipped_pod(px_x, py, pod_ramp[hi])
                put_clipped_pod(px_x, py + 1, pod_ramp[lo if i < length - 2 else 1])
                put_clipped_pod(px_x, py + 2, pod_ramp[0])

        # Dark outline caps at left and right ends of the pod
        tip_y_left = y0 + (1 if arch_dir == -1 else 0)
        tip_y_right = y0 + (1 if arch_dir == -1 else 0)
        put_clipped_pod(x0 - 1, tip_y_left, pod_ramp[0])
        put_clipped_pod(x0 + length, tip_y_right, pod_ramp[0])

    # Layer 12 overlapping flat pods from back (y=5) to front (y=11)
    pods = [
        # Back row tucked under back inner rim
        (6, 6, 5, -1, -1),
        (12, 5, 6, 0, -1),
        (19, 6, 5, -1, -1),
        # Upper-middle layer
        (5, 7, 6, 1, 0),
        (10, 7, 6, -1, 0),
        (16, 7, 6, 0, 0),
        (21, 8, 5, -1, -1),
        # Center-front prominent flat layer
        (6, 9, 6, -1, 0),
        (12, 9, 7, -1, 0),
        (19, 9, 6, 1, 0),
        # Front-most pods tucked behind the front wicker rim
        (8, 11, 6, 0, 0),
        (15, 11, 6, -1, 0),
    ]
    for x0, y0, length, arch_dir, br in pods:
        stamp_flat_pod(x0, y0, length, arch_dir, br)

    # Subtle shadow cast by the overhanging back inner rim onto the top edge of the pile
    for x in range(5, 27):
        for y in range(4, 8):
            if in_inner_mouth(x, y) and not in_inner_mouth(x, y - 1):
                put(img, x, y, C("wood", 1))

    # 5. Re-stamp the front arc of the braided rim (y >= 9) cleanly containing all pods
    for y in range(9, 16):
        for x in range(1, 31):
            if in_outer_rim(x, y) and not in_inner_mouth(x, y):
                draw_rim_pixel(x, y)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-sash-cushion", (32, 16), draw_pirate_sash_cushion()),
        ("fa-tamarind-cargo-hamper", (32, 32), draw_tamarind_cargo_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()