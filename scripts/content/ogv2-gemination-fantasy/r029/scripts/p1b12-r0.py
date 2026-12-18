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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def c_rgba(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x, y = idx % img.width, idx // img.width
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def make_snow_saucer() -> Image.Image:
    """32x16: Shallow scarlet sled dish sitting hollow-side up on snow, two broad leather grips."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Snow bed & displaced snow puffs around the base of the saucer
    def in_snow(x: int, y: int) -> bool:
        if x < 1 or x > 30 or y < 8 or y > 14:
            return False
        main_pad = ((x - 15.5) / 14.3) ** 2 + ((y - 11.4) / 3.3) ** 2 <= 1.0
        left_puff = ((x - 5.0) / 4.3) ** 2 + ((y - 11.0) / 2.9) ** 2 <= 1.0
        right_puff = ((x - 26.0) / 4.3) ** 2 + ((y - 11.2) / 2.9) ** 2 <= 1.0
        return main_pad or left_puff or right_puff

    for y in range(h):
        for x in range(w):
            if not in_snow(x, y):
                continue
            is_edge = any(
                not in_snow(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                pset(img, x, y, c_rgba("coolwhite", 0))
            else:
                # Top-left lit snow cushion + soft contact shadow beneath saucer hull
                d_shadow = ((x - 16.2) / 11.4) ** 2 + ((y - 10.8) / 3.2) ** 2
                if d_shadow <= 0.78:
                    pset(img, x, y, c_rgba("tile", 0))
                elif d_shadow <= 1.02:
                    pset(img, x, y, c_rgba("tile", 1))
                elif d_shadow <= 1.22:
                    pset(img, x, y, c_rgba("coolwhite", 1))
                else:
                    if x < 9 and y <= 11:
                        pset(img, x, y, c_rgba("white", 6))
                    elif x < 16 and y <= 12:
                        pset(img, x, y, c_rgba("coolwhite", 5))
                    elif x < 24 and y <= 12:
                        pset(img, x, y, c_rgba("coolwhite", 4))
                    elif y >= 13 or x >= 27:
                        pset(img, x, y, c_rgba("coolwhite", 2))
                    else:
                        pset(img, x, y, c_rgba("coolwhite", 3))

    # Extra crisp snow crest sparkles on displaced left/right snow mounds
    for sx, sy in ((3, 10), (4, 10), (5, 12), (26, 10), (27, 10)):
        if in_snow(sx, sy):
            pset(img, sx, sy, c_rgba("white", 6))

    # 2. Shallow scarlet sled dish in 3/4 top-down perspective (hollow-side up)
    def in_rim(x: int, y: int) -> bool:
        return ((x - 15.5) / 12.6) ** 2 + ((y - 5.3) / 4.3) ** 2 <= 1.0

    def in_hull(x: int, y: int) -> bool:
        return y >= 5 and (((x - 15.5) / 11.6) ** 2 + ((y - 6.8) / 5.5) ** 2 <= 1.0)

    def in_dish(x: int, y: int) -> bool:
        return in_rim(x, y) or in_hull(x, y)

    for y in range(h):
        for x in range(w):
            if not in_dish(x, y):
                continue
            is_outline = any(
                not in_dish(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                pset(img, x, y, c_rgba("red", 0))
                continue

            nx = (x - 15.5) / 10.4
            ny = (y - 5.4) / 2.8
            d_hollow = nx * nx + ny * ny

            if d_hollow <= 1.0:
                # Concave hollow interior: inner top-left wall is shaded, bottom-right slopes toward light
                lit = 0.58 * nx + 0.82 * ny
                ring = 0.20 <= d_hollow <= 0.36
                if ring:
                    if lit < -0.1:
                        col = c_rgba("red", 1)
                    elif lit < 0.35:
                        col = c_rgba("red", 2)
                    else:
                        col = c_rgba("red", 4)
                else:
                    if lit < -0.42:
                        col = c_rgba("red", 1)
                    elif lit < 0.12:
                        col = c_rgba("red", 2)
                    elif lit < 0.58:
                        col = c_rgba("red", 3)
                    elif lit < 0.86:
                        col = c_rgba("red", 4)
                    else:
                        col = c_rgba("red", 5)
                pset(img, x, y, col)
            elif in_rim(x, y) and (y <= 5 or d_hollow <= 1.58):
                # Upturned scarlet rim (back arc & front crest ridge)
                if y <= 3 and 7 <= x <= 14:
                    col = c_rgba("red", 5)
                elif y <= 5 and x <= 18:
                    col = c_rgba("red", 4)
                elif y <= 5:
                    col = c_rgba("red", 3)
                else:
                    # Front upturned rim lip catching top-left light
                    if 7 <= x <= 13:
                        col = c_rgba("red", 5)
                    elif x <= 18:
                        col = c_rgba("red", 4)
                    else:
                        col = c_rgba("red", 3)
                pset(img, x, y, col)
            else:
                # Curved front exterior face / lower belly of saucer
                if x <= 10:
                    col = c_rgba("red", 3) if y <= 9 else c_rgba("red", 2)
                elif x <= 17:
                    col = c_rgba("red", 2) if y <= 10 else c_rgba("red", 1)
                else:
                    col = c_rgba("red", 2) if y <= 8 else c_rgba("red", 1)
                pset(img, x, y, col)

    # 3. Two broad leather grips interrupting the left and right upturned rim
    # Left broad leather grip (x=2..6, y=3..8)
    left_grip = {
        (3, 3): 0, (4, 3): 0, (5, 3): 0,
        (2, 4): 0, (3, 4): 6, (4, 4): 5, (5, 4): 4, (6, 4): 0,
        (2, 5): 0, (3, 5): 5, (4, 5): 0, (5, 5): 4, (6, 5): 0,
        (2, 6): 0, (3, 6): 4, (4, 6): 0, (5, 6): 3, (6, 6): 0,
        (2, 7): 0, (3, 7): 3, (4, 7): 4, (5, 7): 2, (6, 7): 0,
        (3, 8): 0, (4, 8): 0, (5, 8): 0,
    }
    for (gx, gy), shade in left_grip.items():
        pset(img, gx, gy, c_rgba("wood", shade))

    # Right broad leather grip (x=25..29, y=3..8), shaded for top-left light
    right_grip = {
        (26, 3): 0, (27, 3): 0, (28, 3): 0,
        (25, 4): 0, (26, 4): 5, (27, 4): 4, (28, 4): 3, (29, 4): 0,
        (25, 5): 0, (26, 5): 4, (27, 5): 0, (28, 5): 3, (29, 5): 0,
        (25, 6): 0, (26, 6): 3, (27, 6): 0, (28, 6): 2, (29, 6): 0,
        (25, 7): 0, (26, 7): 2, (27, 7): 2, (28, 7): 1, (29, 7): 0,
        (26, 8): 0, (27, 8): 0, (28, 8): 0,
    }
    for (gx, gy), shade in right_grip.items():
        pset(img, gx, gy, c_rgba("wood", shade))

    return img


def make_ice_crown() -> Image.Image:
    """32x32: Blue ice crown on thick circular band, 5 uneven points, dark hollow behind front rim."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the thick circular ice band
    for y in range(23, 30):
        for x in range(3, 30):
            d_sh = ((x - 16.2) / 12.4) ** 2 + ((y - 25.3) / 4.2) ** 2
            if d_sh <= 0.78:
                pset(img, x, y, c_rgba("tile", 0))
            elif d_sh <= 1.0:
                pset(img, x, y, c_rgba("tile", 1))

    # Band ellipse geometry
    cx = 15.5
    rx_out = 12.5
    ry_out = 4.2
    cy_top = 17.5
    cy_bot = 23.2

    def back_top_y(x: int) -> int:
        u = max(-1.0, min(1.0, (x - cx) / rx_out))
        return int(round(cy_top - ry_out * math.sqrt(max(0.0, 1.0 - u * u))))

    def front_top_y(x: int) -> int:
        u = max(-1.0, min(1.0, (x - cx) / rx_out))
        return int(round(cy_top + ry_out * math.sqrt(max(0.0, 1.0 - u * u))))

    def front_bot_y(x: int) -> int:
        u = max(-1.0, min(1.0, (x - cx) / rx_out))
        return int(round(cy_bot + ry_out * math.sqrt(max(0.0, 1.0 - u * u))))

    # 2. Base fill for back band arc so no pinholes occur at joints
    for x in range(3, 29):
        yb = back_top_y(x)
        yf = front_top_y(x)
        for y in range(yb, yf + 1):
            if y == yb or x in (3, 28):
                pset(img, x, y, c_rgba("glass", 0))
            elif y == yb + 1:
                pset(img, x, y, c_rgba("glass", 5) if x < 16 else c_rgba("glass", 4))
            else:
                pset(img, x, y, c_rgba("glass", 1))

    # Helper to draw a faceted carved ice point
    def draw_spire(
        spans: dict[int, tuple[int, int]],
        ridge_fn,
        merge_y: int,
        lit_boost: bool = True,
    ) -> None:
        ys = sorted(spans.keys())
        y_min = ys[0]
        for y in ys:
            xl, xr = spans[y]
            rx_mid = ridge_fn(y)
            for x in range(xl, xr + 1):
                is_tip = y == y_min
                above_merge = y < merge_y
                # Outline exposed silhouette edges above the band merge line
                is_left_edge = x == xl
                is_right_edge = x == xr
                prev_span = spans.get(y - 1)
                exposed_top = prev_span is None or x < prev_span[0] or x > prev_span[1]

                if above_merge and (is_tip or is_left_edge or is_right_edge or exposed_top):
                    pset(img, x, y, c_rgba("glass", 0))
                else:
                    if x < rx_mid:
                        if x == xl + 1 and lit_boost:
                            pset(img, x, y, c_rgba("glass", 6))
                        elif y < y_min + 6:
                            pset(img, x, y, c_rgba("glass", 5))
                        else:
                            pset(img, x, y, c_rgba("glass", 4))
                    elif x == rx_mid:
                        pset(img, x, y, c_rgba("glass", 6) if y < y_min + 5 else c_rgba("blue", 4))
                    else:
                        if x == xr - 1 and not lit_boost:
                            pset(img, x, y, c_rgba("glass", 1))
                        elif (x + y) % 4 == 0:
                            pset(img, x, y, c_rgba("blue", 3))
                        else:
                            pset(img, x, y, c_rgba("glass", 3) if x <= rx_mid + 1 else c_rgba("glass", 2))

    # 3. Back and outer-side uneven points (Points 1, 3, 5)
    # Point 1: Far-left spire (tip at x=4, y=8)
    p1_spans = {
        8: (4, 4),
        9: (3, 5),
        10: (3, 5),
        11: (3, 6),
        12: (3, 6),
        13: (3, 7),
        14: (3, 7),
        15: (3, 7),
        16: (3, 7),
        17: (3, 7),
        18: (3, 7),
    }
    draw_spire(p1_spans, lambda y: 4 + (1 if y >= 14 else 0), merge_y=17, lit_boost=True)

    # Point 3: Center-back tallest glacial peak (tip at x=15, y=2, slight carved chip on right)
    p3_spans = {
        2: (15, 15),
        3: (14, 16),
        4: (14, 16),
        5: (13, 17),
        6: (13, 17),
        7: (13, 16),  # carved ice notch
        8: (13, 17),
        9: (12, 18),
        10: (12, 18),
        11: (12, 18),
        12: (12, 18),
        13: (12, 18),
        14: (12, 18),
        15: (12, 18),
    }
    draw_spire(p3_spans, lambda y: 15, merge_y=14, lit_boost=True)

    # Point 5: Far-right shorter angled ice tooth (tip at x=27, y=10)
    p5_spans = {
        10: (27, 27),
        11: (26, 28),
        12: (25, 28),
        13: (25, 28),
        14: (24, 28),
        15: (24, 28),
        16: (24, 28),
        17: (24, 28),
        18: (24, 28),
    }
    draw_spire(p5_spans, lambda y: 26, merge_y=17, lit_boost=False)

    # 4. Dark hollow visible behind the front rim
    for y in range(14, 22):
        for x in range(5, 27):
            d_hol = ((x - 15.5) / 9.8) ** 2 + ((y - 17.8) / 3.3) ** 2
            if d_hol <= 1.0:
                if y >= 18 or x <= 11:
                    col = c_rgba("glass", 0)
                elif y == 17:
                    col = c_rgba("blue", 0)
                elif x >= 18 and y == 16 and d_hol < 0.72:
                    # Subtle deep internal blue ice refraction inside the dark hollow
                    col = c_rgba("glass", 2)
                elif x >= 16:
                    col = c_rgba("blue", 1)
                else:
                    col = c_rgba("glass", 1)
                pset(img, x, y, col)

    # 5. Thick circular carved front band (3/4 view front face + top bevel + basal molding)
    for x in range(3, 29):
        yt = front_top_y(x) - 1
        yb = front_bot_y(x)
        for y in range(yt, yb + 1):
            if x in (3, 28) or y == yb:
                pset(img, x, y, c_rgba("glass", 0))
            elif y == yt:
                # Crisp upper-front rim bevel right in front of the dark hollow
                if x <= 13:
                    pset(img, x, y, c_rgba("glass", 6))
                elif x <= 19:
                    pset(img, x, y, c_rgba("glass", 5))
                else:
                    pset(img, x, y, c_rgba("glass", 4))
            elif y == yt + 1:
                if x <= 11:
                    pset(img, x, y, c_rgba("glass", 5))
                elif x <= 18:
                    pset(img, x, y, c_rgba("glass", 4))
                elif x <= 23:
                    pset(img, x, y, c_rgba("glass", 3))
                else:
                    pset(img, x, y, c_rgba("glass", 2))
            elif y == yb - 1:
                # Carved lower base ring flange
                if x <= 10:
                    pset(img, x, y, c_rgba("glass", 5))
                elif x <= 16:
                    pset(img, x, y, c_rgba("glass", 4))
                elif x <= 21:
                    pset(img, x, y, c_rgba("glass", 3))
                else:
                    pset(img, x, y, c_rgba("glass", 1))
            else:
                # Thick vertical carved ice band face
                if x <= 7:
                    col = c_rgba("glass", 5) if (x + y) % 3 != 0 else c_rgba("glass", 6)
                elif x <= 13:
                    col = c_rgba("glass", 4) if y < yb - 2 else c_rgba("blue", 4)
                elif x <= 19:
                    col = c_rgba("blue", 3) if (x + y) % 2 == 0 else c_rgba("glass", 3)
                elif x <= 24:
                    col = c_rgba("glass", 2) if y < yb - 2 else c_rgba("blue", 2)
                else:
                    col = c_rgba("glass", 1)
                pset(img, x, y, col)

    # Carved diamond facet detail centered on the front circular band
    front_gem = {
        (15, 23): ("glass", 6), (16, 23): ("glass", 5),
        (14, 24): ("glass", 6), (15, 24): ("glass", 5), (16, 24): ("blue", 3), (17, 24): ("blue", 1),
        (15, 25): ("blue", 3), (16, 25): ("glass", 1),
    }
    for (gx, gy), (rmp, idx) in front_gem.items():
        pset(img, gx, gy, c_rgba(rmp, idx))

    # 6. Front two uneven points growing seamlessly out of the front circular rim
    # Point 2: Tall sharp front-left spire (tip at x=9, y=5)
    p2_spans = {
        5: (9, 9),
        6: (8, 10),
        7: (8, 10),
        8: (8, 10),
        9: (8, 11),
        10: (8, 11),
        11: (8, 11),
        12: (8, 11),
        13: (7, 11),
        14: (7, 11),
        15: (7, 11),
        16: (7, 11),
        17: (7, 11),
        18: (7, 11),
        19: (7, 11),
        20: (8, 10),
        21: (8, 10),
    }
    draw_spire(p2_spans, lambda y: 9, merge_y=20, lit_boost=True)

    # Point 4: Medium-tall front-right spire (tip at x=22, y=7)
    p4_spans = {
        7: (22, 22),
        8: (21, 23),
        9: (21, 23),
        10: (21, 23),
        11: (20, 23),
        12: (20, 23),
        13: (20, 24),
        14: (20, 24),
        15: (20, 24),
        16: (20, 24),
        17: (20, 24),
        18: (20, 24),
        19: (20, 24),
        20: (21, 23),
        21: (21, 23),
    }
    draw_spire(p4_spans, lambda y: 22, merge_y=20, lit_boost=False)

    return img


def make_snow_angel_imprint() -> Image.Image:
    """32x32: A single blue hollow in white snow forming broad wing sweeps, round head & flared skirt."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Thick 3/4 top-down white snowdrift patch filling most of the 32x32 canvas
    def in_snowbank(x: int, y: int) -> bool:
        if x < 1 or x > 30 or y < 2 or y > 29:
            return False
        dx = abs(x - 15.5) / 14.7
        dy = abs(y - 15.5) / 13.7
        wave = 0.035 * math.sin(x * 0.6 + 0.4) + 0.025 * math.cos(y * 0.7)
        return (dx ** 2.7 + dy ** 2.7 + wave) <= 1.0

    # Soft contact shadow beneath the front-bottom snowbank edge
    for y in range(26, 31):
        for x in range(3, 30):
            if not in_snowbank(x, y) and in_snowbank(x - 1, y - 1):
                pset(img, x, y, c_rgba("tile", 1) if x < 24 else c_rgba("tile", 0))
            elif not in_snowbank(x, y) and in_snowbank(x, y - 1):
                pset(img, x, y, c_rgba("tile", 1))

    # Precompute bottommost row per column for the 3/4 front face of the snowbank
    col_ymax = {}
    for x in range(w):
        ys = [y for y in range(h) if in_snowbank(x, y)]
        if ys:
            col_ymax[x] = max(ys)

    for y in range(h):
        for x in range(w):
            if not in_snowbank(x, y):
                continue
            is_outline = any(
                not in_snowbank(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                pset(img, x, y, c_rgba("coolwhite", 0))
                continue

            ym = col_ymax[x]
            if y == ym - 4 and ym >= 26:
                # Crisp upper lip of the 3/4 front snowdrift cliff
                pset(img, x, y, c_rgba("white", 6) if x <= 20 else c_rgba("coolwhite", 5))
            elif y == ym - 3 and ym >= 25:
                if x <= 11:
                    pset(img, x, y, c_rgba("coolwhite", 4))
                elif x <= 22:
                    pset(img, x, y, c_rgba("coolwhite", 3))
                else:
                    pset(img, x, y, c_rgba("coolwhite", 2))
            elif y == ym - 2:
                if x <= 9:
                    pset(img, x, y, c_rgba("coolwhite", 3))
                elif x <= 21:
                    pset(img, x, y, c_rgba("coolwhite", 2))
                else:
                    pset(img, x, y, c_rgba("coolwhite", 1))
            elif y == ym - 1:
                pset(img, x, y, c_rgba("coolwhite", 2) if x <= 7 else c_rgba("coolwhite", 1))
            else:
                # Top snow plane lit from top-left
                diag = x + y
                if diag < 21:
                    col = c_rgba("white", 6) if (x * 3 + y) % 5 != 0 else c_rgba("coolwhite", 5)
                elif diag < 34:
                    col = c_rgba("coolwhite", 5) if (x + y * 2) % 6 != 0 else c_rgba("coolwhite", 4)
                else:
                    col = c_rgba("coolwhite", 4) if (x * 2 + y) % 5 != 0 else c_rgba("coolwhite", 3)
                pset(img, x, y, col)

    # 2. Single connected blue hollow forming round head, broad paired wing sweeps, and flared skirt
    angel_spans: dict[int, list[tuple[int, int]]] = {
        4: [(14, 17)],                          # round head crown
        5: [(13, 18)],                          # round head
        6: [(6, 9), (13, 18), (22, 25)],        # high wing crests + head
        7: [(5, 10), (13, 18), (21, 26)],       # upper wing sweeps + head
        8: [(4, 11), (14, 17), (20, 27)],       # wings + neck
        9: [(4, 27)],                           # broad wings + shoulders (continuous hollow)
        10: [(4, 27)],                          # broad wings + chest
        11: [(4, 27)],                          # broad wings + mid torso
        12: [(4, 27)],                          # broad wings + lower torso
        13: [(4, 11), (13, 18), (20, 27)],      # lower wing sweeps + waist
        14: [(5, 10), (12, 19), (21, 26)],      # lower wing sweeps + upper skirt
        15: [(5, 9), (12, 19), (22, 26)],       # lower wings + flaring skirt
        16: [(6, 8), (11, 20), (23, 25)],       # lower wing tips + flaring skirt
        17: [(10, 21)],                         # flared skirt
        18: [(10, 21)],                         # flared skirt
        19: [(9, 22)],                          # broad flared skirt
        20: [(9, 22)],                          # broad flared skirt
        21: [(11, 20)],                         # swept curved skirt hem
    }

    angel_set: set[tuple[int, int]] = set()
    for y, segs in angel_spans.items():
        for xl, xr in segs:
            for x in range(xl, xr + 1):
                angel_set.add((x, y))

    def in_angel(x: int, y: int) -> bool:
        return (x, y) in angel_set

    # Raised displaced white-snow lip around the hollow (catches top-left light on bottom-right berm)
    for y in range(3, 24):
        for x in range(3, 29):
            if in_angel(x, y) or not in_snowbank(x, y):
                continue
            if in_angel(x - 1, y - 1) or in_angel(x, y - 1) or in_angel(x - 1, y):
                pset(img, x, y, c_rgba("white", 6))
            elif in_angel(x + 1, y + 1):
                pset(img, x, y, c_rgba("white", 6))
            elif in_angel(x - 2, y - 2) and not in_angel(x - 1, y - 1):
                pset(img, x, y, c_rgba("coolwhite", 3))

    # Shade the sunken 3/4 blue hollow with dark inner snow-cliff walls and sunlit icy-blue floor
    for (x, y) in sorted(angel_set):
        n_out = not in_angel(x, y - 1)
        n2_out = not in_angel(x, y - 2)
        w_out = not in_angel(x - 1, y)
        s_out = not in_angel(x, y + 1)
        e_out = not in_angel(x + 1, y)

        if n_out and w_out:
            # Deepest top-left undercut crease
            col = c_rgba("blue", 0)
        elif n_out:
            # Overhanging northern inner snow wall in 3/4 view
            col = c_rgba("blue", 0) if x < 17 else c_rgba("blue", 1)
        elif w_out and (y != 8 or x < 14):
            # Western inner wall shaded from top-left light
            col = c_rgba("blue", 1)
        elif n2_out:
            # Cast shadow band across the upper floor of the sunken imprint
            col = c_rgba("blue", 2) if x < 18 else c_rgba("glass", 3)
        elif s_out or e_out:
            # Clean blue ramp rim along the sunlit bottom/right boundary
            col = c_rgba("blue", 2) if s_out else c_rgba("glass", 3)
        else:
            # Sunken compressed snow floor, brightening toward lower-right slopes
            if (x >= 16 and 6 <= y <= 7) or (22 <= x <= 25 and 11 <= y <= 14) or (16 <= x <= 20 and 18 <= y <= 20):
                col = c_rgba("blue", 5)
            elif (7 <= x <= 10 and 12 <= y <= 14) or y >= 17 or x >= 18:
                col = c_rgba("blue", 4)
            else:
                col = c_rgba("glass", 4) if (x + y) % 2 == 0 else c_rgba("blue", 3)
        pset(img, x, y, col)

    # Swept arm-fan and skirt-fold grooves + compressed ice sparkles inside the hollow floor
    grooves = [
        # Left wing sweep arcs
        (6, 10, "blue", 3), (7, 10, "blue", 3), (8, 11, "glass", 4), (9, 11, "blue", 3),
        (6, 13, "blue", 3), (7, 13, "glass", 3), (8, 12, "blue", 3),
        (7, 11, "blue", 5), (8, 13, "blue", 5),
        # Right wing sweep arcs
        (25, 10, "blue", 3), (24, 10, "blue", 3), (23, 11, "glass", 4), (22, 11, "blue", 3),
        (25, 13, "glass", 3), (24, 13, "blue", 3), (23, 12, "blue", 3),
        (24, 11, "glass", 6), (23, 13, "blue", 5),
        # Head & torso contour highlights
        (16, 6, "blue", 5), (16, 7, "glass", 6),
        (15, 11, "blue", 4), (16, 11, "blue", 5),
        # Flared skirt radial sweep folds
        (14, 15, "blue", 3), (13, 17, "blue", 3), (13, 18, "glass", 4), (12, 19, "blue", 3),
        (17, 15, "blue", 3), (18, 17, "glass", 4), (18, 18, "blue", 3), (19, 19, "glass", 4),
        (15, 17, "blue", 5), (16, 18, "blue", 5), (17, 19, "glass", 6), (16, 19, "blue", 5),
    ]
    for gx, gy, rmp, idx in grooves:
        if in_angel(gx, gy):
            pset(img, gx, gy, c_rgba(rmp, idx))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-saucer", (32, 16), make_snow_saucer()),
        ("fa-ice-crown", (32, 32), make_ice_crown()),
        ("fa-snow-angel-imprint", (32, 32), make_snow_angel_imprint()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()