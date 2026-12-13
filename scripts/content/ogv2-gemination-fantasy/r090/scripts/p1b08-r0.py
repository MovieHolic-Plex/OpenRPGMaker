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


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x1: int, x2: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def draw_chain_line(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c_light: tuple[int, int, int, int],
    c_dark: tuple[int, int, int, int],
) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0))
    if steps == 0:
        put_px(img, x0, y0, c_light)
        return
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        put_px(img, x, y, c_light if (i % 2 == 0) else c_dark)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: illegal RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_crescent_pan_back_and_bowl(
    img: Image.Image, cx: int, top_y: int
) -> tuple[dict[int, int], dict[int, int]]:
    """Draws the crescent horns and 3/4 concave inner bowl; returns front lip and bottom curves."""
    g = PAL["yellow"]
    y_outer_top = {
        -8: 2, -7: 1, -6: 0, -5: 2, -4: 3, -3: 4, -2: 4, -1: 4,
        0: 4, 1: 4, 2: 4, 3: 4, 4: 3, 5: 2, 6: 0, 7: 1, 8: 2,
    }
    y_front_lip = {
        -5: 5, -4: 6, -3: 7, -2: 7, -1: 7,
        0: 7, 1: 7, 2: 7, 3: 7, 4: 6, 5: 5,
    }
    y_bot = {
        -8: 4, -7: 6, -6: 8, -5: 9, -4: 10, -3: 10, -2: 11, -1: 11,
        0: 11, 1: 11, 2: 11, 3: 10, 4: 10, 5: 9, 6: 8, 7: 6, 8: 4,
    }

    for dx in range(-8, 9):
        x = cx + dx
        yt = top_y + y_outer_top[dx]
        yb = top_y + y_bot[dx]
        if abs(dx) >= 6:
            for y in range(yt, yb + 1):
                if y == yt or y == yb or abs(dx) == 8:
                    put_px(img, x, y, g[0])
                else:
                    if dx < 0:
                        put_px(img, x, y, g[5] if y <= yt + 2 else g[4])
                    else:
                        put_px(img, x, y, g[3] if y <= yt + 2 else g[2])
            if dx == -6:
                put_px(img, x, top_y + 1, g[5])
            elif dx == 6:
                put_px(img, x, top_y + 1, g[4])
        else:
            yf = top_y + y_front_lip[dx]
            put_px(img, x, yt, g[0])
            for y in range(yt + 1, yf):
                # 3/4 concave bowl: left wall in cast shadow, right wall catches top-left light
                if dx <= -3:
                    put_px(img, x, y, g[1])
                elif dx <= -1:
                    put_px(img, x, y, g[1] if y == yt + 1 else g[2])
                elif dx <= 2:
                    put_px(img, x, y, g[2] if y == yt + 1 else g[3])
                else:
                    put_px(img, x, y, g[3] if y == yt + 1 else g[4])

    return y_front_lip, y_bot


def draw_crescent_pan_front_belly(
    img: Image.Image,
    cx: int,
    top_y: int,
    y_front_lip: dict[int, int],
    y_bot: dict[int, int],
) -> None:
    """Draws the front rim and deep moon-slice front belly (can overlap contents nestled inside)."""
    g = PAL["yellow"]
    for dx in range(-5, 6):
        x = cx + dx
        yf = top_y + y_front_lip[dx]
        yb = top_y + y_bot[dx]
        # Crisp bright front lip of the 3/4 crescent pan
        if dx <= -1:
            put_px(img, x, yf, g[5])
        elif dx <= 2:
            put_px(img, x, yf, g[4])
        else:
            put_px(img, x, yf, g[3])

        # Deep rounded crescent belly below the front lip
        for y in range(yf + 1, yb):
            rel = y - yf
            if dx <= -2:
                col = g[4] if rel == 1 else (g[3] if rel == 2 else g[2])
            elif dx <= 1:
                col = g[4] if rel == 1 else (g[3] if rel == 2 else g[2])
            elif dx <= 3:
                col = g[3] if rel == 1 else (g[2] if rel == 2 else g[1])
            else:
                col = g[2] if rel == 1 else g[1]
            put_px(img, x, y, col)

        put_px(img, x, yb, g[0])


def draw_fat_silver_star(img: Image.Image, cx: int, cy: int) -> None:
    """Draws a plump, heavy 3D 5-pointed silver star centered around (cx, cy)."""
    st = PAL["steel"]
    gleam = PAL["coolwhite"][5]

    star_rows = {
        -6: [(-1, 1)],
        -5: [(-2, 2)],
        -4: [(-2, 2)],
        -3: [(-5, 5)],
        -2: [(-6, 6)],
        -1: [(-6, 6)],
        0: [(-5, 5)],
        1: [(-4, 4)],
        2: [(-5, 5)],
        3: [(-5, -1), (1, 5)],
        4: [(-5, -2), (2, 5)],
        5: [(-4, -3), (3, 4)],
    }

    mask: set[tuple[int, int]] = set()
    for dy, spans in star_rows.items():
        for x1, x2 in spans:
            for dx in range(x1, x2 + 1):
                mask.add((dx, dy))

    for dx, dy in mask:
        is_border = any(
            (dx + nx, dy + ny) not in mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        px_x = cx + dx
        px_y = cy + dy
        if is_border:
            put_px(img, px_x, px_y, st[0])
            continue

        # Check if pixel sits along bottom/right inner bevel for 3/4 3D thickness
        below_out = (dx, dy + 2) not in mask and dy >= -1
        right_out = (dx + 2, dy) not in mask and dx >= 1
        if below_out and dx >= 0:
            col = st[2]
        elif below_out or (right_out and dy >= 0):
            col = st[3]
        else:
            # Puffy domed top-left highlight shading
            d_light = math.hypot(dx + 1.8, dy + 2.0)
            if d_light <= 1.7:
                col = gleam
            elif d_light <= 3.3:
                col = st[6]
            elif d_light <= 5.0:
                col = st[5]
            else:
                col = st[4]
        put_px(img, px_x, px_y, col)


def make_moon_slice_scales() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    nv = PAL["navy"]
    gd = PAL["yellow"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadows under navy foot and pans
    hspan(img, 27, 16, 31, sh[1])
    hspan(img, 28, 14, 33, sh[1])
    hspan(img, 28, 16, 31, sh[0])
    hspan(img, 29, 15, 32, sh[1])
    hspan(img, 29, 17, 30, sh[0])
    hspan(img, 30, 18, 29, sh[1])

    # Shadow under low tilted right pan & faint hover shadow under high left pan
    hspan(img, 29, 33, 43, sh[1])
    hspan(img, 30, 34, 42, sh[1])
    hspan(img, 30, 36, 40, sh[0])
    hspan(img, 29, 6, 11, sh[1])

    # 2. Navy foot (2-tier 3/4 top-down oval pedestal base)
    # Lower tier top plane (y=22..25) + vertical front skirt (y=26..29)
    hspan(img, 22, 19, 28, nv[0])

    hspan(img, 23, 17, 30, nv[0])
    hspan(img, 23, 18, 22, nv[5])
    hspan(img, 23, 23, 26, nv[4])
    hspan(img, 23, 27, 29, nv[3])

    hspan(img, 24, 15, 32, nv[0])
    put_px(img, 16, 24, nv[5])
    hspan(img, 24, 17, 21, nv[4])
    hspan(img, 24, 22, 27, nv[3])
    hspan(img, 24, 28, 31, nv[2])

    hspan(img, 25, 15, 32, nv[0])
    hspan(img, 25, 16, 18, nv[4])
    hspan(img, 25, 19, 22, nv[5])
    hspan(img, 25, 23, 27, nv[3])
    hspan(img, 25, 28, 31, nv[2])

    hspan(img, 26, 15, 32, nv[0])
    hspan(img, 26, 16, 19, nv[3])
    hspan(img, 26, 20, 25, nv[2])
    hspan(img, 26, 26, 31, nv[1])

    hspan(img, 27, 16, 31, nv[0])
    hspan(img, 27, 17, 20, nv[3])
    hspan(img, 27, 21, 25, nv[2])
    hspan(img, 27, 26, 30, nv[1])

    hspan(img, 28, 17, 30, nv[0])
    hspan(img, 28, 19, 22, nv[2])
    hspan(img, 28, 23, 28, nv[1])

    hspan(img, 29, 19, 28, nv[0])

    # Upper tier of navy foot (y=20..24)
    hspan(img, 20, 20, 27, nv[0])
    hspan(img, 21, 18, 29, nv[0])
    hspan(img, 21, 19, 22, nv[5])
    hspan(img, 21, 23, 25, nv[4])
    hspan(img, 21, 26, 28, nv[3])

    hspan(img, 22, 18, 29, nv[0])
    hspan(img, 22, 19, 22, nv[4])
    hspan(img, 22, 23, 26, nv[3])
    hspan(img, 22, 27, 28, nv[2])

    hspan(img, 23, 18, 29, nv[0])
    hspan(img, 23, 19, 22, nv[3])
    hspan(img, 23, 23, 25, nv[2])
    hspan(img, 23, 26, 28, nv[1])
    hspan(img, 24, 19, 28, nv[0])

    # 3. Gold column & base socket collar (x=21..26, y=8..21)
    hspan(img, 19, 21, 26, gd[0])
    put_px(img, 22, 19, gd[5])
    put_px(img, 23, 19, gd[4])
    put_px(img, 24, 19, gd[3])
    put_px(img, 25, 19, gd[2])

    hspan(img, 20, 21, 26, gd[0])
    put_px(img, 22, 20, gd[4])
    put_px(img, 23, 20, gd[3])
    put_px(img, 24, 20, gd[2])
    put_px(img, 25, 20, gd[1])
    hspan(img, 21, 22, 25, gd[0])

    for y in range(8, 19):
        put_px(img, 22, y, gd[0])
        put_px(img, 23, y, gd[5] if y in (9, 10, 15) else gd[4])
        put_px(img, 24, y, gd[3] if y < 16 else gd[2])
        put_px(img, 25, y, gd[0])

    # Turned baluster ring node at y=13..14
    for y, c_l, c_m, c_r in ((13, gd[5], gd[4], gd[2]), (14, gd[4], gd[3], gd[1])):
        put_px(img, 21, y, gd[0])
        put_px(img, 22, y, c_l)
        put_px(img, 23, y, c_m)
        put_px(img, 24, y, gd[3] if y == 13 else gd[2])
        put_px(img, 25, y, c_r)
        put_px(img, 26, y, gd[0])

    # 4. Suspension chains (drawn behind pans and star)
    draw_chain_line(img, 8, 6, 3, 11, gd[3], gd[1])
    draw_chain_line(img, 10, 6, 15, 11, gd[3], gd[1])
    draw_chain_line(img, 38, 10, 32, 17, gd[3], gd[1])
    draw_chain_line(img, 40, 10, 44, 17, gd[3], gd[1])

    # 5. Tilted gold balance beam (left side high at y=3..6, right side low at y=8..11)
    beam_segments = [
        (7, 12, 3),
        (13, 18, 4),
        (19, 23, 5),
        (24, 28, 6),
        (29, 34, 7),
        (35, 40, 8),
    ]
    for x1, x2, yt in beam_segments:
        for x in range(x1, x2 + 1):
            top_col = gd[5] if x < 24 else gd[4]
            mid_col = gd[3] if x < 28 else gd[2]
            put_px(img, x, yt, gd[0])
            put_px(img, x, yt + 1, top_col)
            put_px(img, x, yt + 2, mid_col)
            put_px(img, x, yt + 3, gd[0])

    # Curled beam end hooks
    draw.rectangle([7, 4, 8, 6], fill=gd[0])
    put_px(img, 8, 4, gd[5])
    put_px(img, 8, 5, gd[3])

    draw.rectangle([39, 9, 40, 11], fill=gd[0])
    put_px(img, 39, 9, gd[4])
    put_px(img, 39, 10, gd[2])

    # 6. Central pivot medallion & top finial (x=21..26, y=1..8)
    hspan(img, 1, 23, 24, gd[0])
    hspan(img, 2, 22, 25, gd[0])
    put_px(img, 23, 2, gd[5])
    put_px(img, 24, 2, gd[3])
    hspan(img, 3, 22, 25, gd[0])
    put_px(img, 23, 3, gd[4])
    put_px(img, 24, 3, gd[2])

    hspan(img, 4, 21, 26, gd[0])
    put_px(img, 22, 4, gd[5])
    put_px(img, 23, 4, gd[4])
    put_px(img, 24, 4, gd[3])
    put_px(img, 25, 4, gd[2])

    for y in (5, 6, 7):
        put_px(img, 21, y, gd[0])
        put_px(img, 22, y, gd[5] if y == 5 else gd[4])
        put_px(img, 23, y, nv[2])
        put_px(img, 24, y, PAL["coolwhite"][5] if y in (5, 6) else nv[1])
        put_px(img, 25, y, gd[2] if y < 7 else gd[1])
        put_px(img, 26, y, gd[0])
    hspan(img, 8, 22, 25, gd[0])

    # 7. Left deep crescent pan (high, empty: cx=9, top_y=11)
    lip_l, bot_l = draw_crescent_pan_back_and_bowl(img, 9, 11)
    draw_crescent_pan_front_belly(img, 9, 11, lip_l, bot_l)

    # 8. Right deep crescent pan (tilted low: cx=38, top_y=17) + single fat silver star nestled inside
    lip_r, bot_r = draw_crescent_pan_back_and_bowl(img, 38, 17)
    draw_fat_silver_star(img, 38, 18)
    # Cast shadow of the heavy star inside the right bowl before drawing the front lip over its base
    put_px(img, 33, 22, gd[1])
    put_px(img, 43, 22, gd[1])
    draw_crescent_pan_front_belly(img, 38, 17, lip_r, bot_r)

    return img


def make_spellbook_butterfly_stool() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sh = PAL["asphalt"]
    br = PAL["straw"]
    cr = PAL["cream"]

    # Violet spellbook cover ramp (exact palette shades from dark to light)
    vl = [
        PAL["ink"][0],       # 0: #1a1226 outline
        PAL["ink"][1],       # 1: #2b203f deep violet shadow
        PAL["ink"][2],       # 2: #3d2f52 dark royal violet
        PAL["concrete"][1],  # 3: #544c68 mid violet
        PAL["white"][0],     # 4: #6e6a84 bright lavender-violet
        PAL["white"][1],     # 5: #9490a4 top-left highlight
    ]

    # 1. Soft opaque contact shadow under the brass base
    hspan(img, 27, 6, 25, sh[1])
    hspan(img, 28, 5, 26, sh[1])
    hspan(img, 28, 7, 24, sh[0])
    hspan(img, 29, 5, 26, sh[1])
    hspan(img, 29, 7, 24, sh[0])
    hspan(img, 30, 8, 23, sh[1])
    hspan(img, 30, 10, 21, sh[0])

    # 2. Thick brass pedestal (cx=15.5, y=19..29)
    # Broad 3/4 oval brass foot (x=6..25, y=24..29)
    hspan(img, 24, 9, 22, br[0])

    hspan(img, 25, 7, 24, br[0])
    hspan(img, 25, 8, 11, br[5])
    hspan(img, 25, 12, 16, br[4])
    hspan(img, 25, 17, 20, br[3])
    hspan(img, 25, 21, 23, br[2])

    hspan(img, 26, 6, 25, br[0])
    hspan(img, 26, 7, 10, br[4])
    hspan(img, 26, 11, 14, br[5])
    hspan(img, 26, 15, 19, br[3])
    hspan(img, 26, 20, 24, br[2])

    hspan(img, 27, 6, 25, br[0])
    hspan(img, 27, 7, 9, br[3])
    hspan(img, 27, 10, 12, br[4])
    hspan(img, 27, 13, 17, br[2])
    hspan(img, 27, 18, 24, br[1])

    hspan(img, 28, 7, 24, br[0])
    hspan(img, 28, 9, 12, br[3])
    hspan(img, 28, 13, 17, br[2])
    hspan(img, 28, 18, 22, br[1])

    hspan(img, 29, 9, 22, br[0])

    # Thick cylindrical brass column & turned torus ring (x=10..21, y=19..25)
    hspan(img, 26, 12, 19, br[0])
    for y in (23, 24, 25):
        put_px(img, 11, y, br[0])
        put_px(img, 12, y, br[3])
        put_px(img, 13, y, br[5])
        put_px(img, 14, y, br[4])
        put_px(img, 15, y, br[3])
        put_px(img, 16, y, br[3])
        put_px(img, 17, y, br[2])
        put_px(img, 18, y, br[2])
        put_px(img, 19, y, br[1])
        put_px(img, 20, y, br[0])

    # Prominent thick brass collar ring (y=21..22, x=10..21)
    for y, c_hi, c_mid, c_sh in ((21, br[5], br[4], br[2]), (22, br[4], br[3], br[1])):
        put_px(img, 10, y, br[0])
        put_px(img, 11, y, c_mid)
        put_px(img, 12, y, c_hi)
        put_px(img, 13, y, c_hi)
        put_px(img, 14, y, c_mid)
        put_px(img, 15, y, c_mid)
        put_px(img, 16, y, br[3] if y == 21 else br[2])
        put_px(img, 17, y, c_sh)
        put_px(img, 18, y, c_sh)
        put_px(img, 19, y, br[1])
        put_px(img, 20, y, br[1])
        put_px(img, 21, y, br[0])

    # Upper brass cradle supporting the open book (y=19..20, x=9..22)
    hspan(img, 19, 9, 22, br[0])
    hspan(img, 19, 10, 14, br[2])
    hspan(img, 19, 15, 21, br[1])
    hspan(img, 20, 10, 21, br[0])
    hspan(img, 20, 11, 14, br[3])
    hspan(img, 20, 15, 17, br[2])
    hspan(img, 20, 18, 20, br[1])

    # 3. Four-lobed violet spellbook butterfly seat (top plane y=2..14)
    # Distance d = 0..14 from central spine (left x = 15 - d, right x = 16 + d)
    lobe_rows = {
        2: (6, 11),
        3: (3, 13),
        4: (0, 14),
        5: (0, 14),
        6: (0, 14),
        7: (0, 13),
        8: (0, 11),
        9: (0, 9),    # Distinct butterfly waist pinch separating forewings & hindwings
        10: (0, 12),
        11: (0, 13),
        12: (0, 13),
        13: (1, 11),
        14: (3, 9),
    }

    seat_mask: set[tuple[int, int]] = set()
    for y, (d_min, d_max) in lobe_rows.items():
        for d in range(d_min, d_max + 1):
            seat_mask.add((15 - d, y))
            seat_mask.add((16 + d, y))

    # Front edge map per x for placing forward-facing cream page blocks underneath
    front_y_by_x: dict[int, int] = {}
    for x in range(1, 31):
        ys = [y for (mx, y) in seat_mask if mx == x]
        if ys:
            front_y_by_x[x] = max(ys)

    # 4. Forward-facing cream page edges (4px thick curved sheaves under left & right lobes)
    for x, yf in front_y_by_x.items():
        if x in (15, 16):
            continue
        is_left = x < 15
        page_depth = 4 if (4 <= x <= 13 or 18 <= x <= 27) else 3
        y_bot = yf + page_depth

        # Outer vertical borders of the page blocks
        if x in (2, 14, 17, 29) or (x in (3, 28) and page_depth == 3):
            for y in range(yf + 1, y_bot + 1):
                put_px(img, x, y, cr[0])
            continue

        for y in range(yf + 1, y_bot):
            rel = y - yf
            if is_left:
                # Lit left sheaf with crisp horizontal page-edge striations
                if rel == 1:
                    col = cr[3]
                elif rel == 2:
                    col = cr[6]
                elif rel == 3:
                    col = cr[4]
                else:
                    col = cr[5]
            else:
                # Shaded right sheaf with matching horizontal page striations
                if rel == 1:
                    col = cr[2]
                elif rel == 2:
                    col = cr[5]
                elif rel == 3:
                    col = cr[3]
                else:
                    col = cr[4]
            put_px(img, x, y, col)

        put_px(img, x, y_bot, cr[0])

    # Central book spine front binding & brass spellbook clasp between the two page blocks
    for y in range(13, 19):
        put_px(img, 15, y, vl[1] if y < 18 else vl[0])
        put_px(img, 16, y, vl[0])
    put_px(img, 15, 15, br[5])
    put_px(img, 16, 15, br[3])
    put_px(img, 15, 16, br[4])
    put_px(img, 16, 16, br[2])

    # 5. Render the top plane of the two open violet book covers (four butterfly lobes)
    for x, y in seat_mask:
        is_edge = any(
            (x + nx, y + ny) not in seat_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, vl[0])
            continue

        # Central spine groove & raised binding ridge (x=15..16)
        if x == 15:
            put_px(img, x, y, vl[2])
            continue
        if x == 16:
            put_px(img, x, y, vl[1])
            continue

        if x < 15:
            # Left open violet cover: slopes down toward spine at x=14, lit from top-left
            d = 15 - x
            if d >= 9 and y <= 6:
                col = vl[5]
            elif d >= 5 and y <= 8:
                col = vl[4]
            elif d >= 6 and y >= 10:
                col = vl[4] if y <= 11 else vl[3]
            elif d <= 2:
                col = vl[2]
            else:
                col = vl[3]
        else:
            # Right open violet cover: inner slope (x=18..22) catches top-left light, outer edge shades darker
            d = x - 16
            if 2 <= d <= 6 and y <= 7:
                col = vl[4]
            elif 2 <= d <= 8 and y <= 11:
                col = vl[3]
            elif d >= 11 or y >= 13:
                col = vl[1]
            else:
                col = vl[2]
        put_px(img, x, y, col)

    # Top-left rim highlight inside the violet cover border
    for x, y in ((6, 3), (7, 3), (8, 3), (3, 4), (4, 4), (2, 5), (4, 10), (3, 11)):
        put_px(img, x, y, vl[5])

    # Brass spine bands & arcane butterfly-wing corner inlays on the violet covers
    for y in (6, 9, 12):
        put_px(img, 15, y, br[4])
        put_px(img, 16, y, br[2])

    # Forewing arcane eyespot/corner filigree
    put_px(img, 5, 5, br[5])
    put_px(img, 6, 5, br[3])
    put_px(img, 5, 6, br[3])

    put_px(img, 26, 5, br[3])
    put_px(img, 25, 5, br[4])
    put_px(img, 26, 6, br[2])

    # Hindwing arcane corner dots
    put_px(img, 6, 11, br[4])
    put_px(img, 5, 12, br[3])
    put_px(img, 25, 11, br[3])
    put_px(img, 26, 12, br[2])

    return img


def draw_single_clog(img: Image.Image, x0: int) -> None:
    """Draws one broad red lacquer clog (14px wide) on a single tall wooden tooth with a gold strap."""
    sh = PAL["asphalt"]
    wd = PAL["cedar"]
    rd = PAL["red"]
    gd = PAL["yellow"]

    # 1. Ground contact shadow around the base of the tall tooth
    hspan(img, 27, x0 + 3, x0 + 10, sh[1])
    hspan(img, 28, x0 + 2, x0 + 11, sh[1])
    hspan(img, 28, x0 + 3, x0 + 10, sh[0])
    hspan(img, 29, x0 + 2, x0 + 11, sh[1])
    hspan(img, 29, x0 + 4, x0 + 9, sh[0])
    hspan(img, 30, x0 + 4, x0 + 9, sh[1])
    hspan(img, 30, x0 + 5, x0 + 8, sh[0])

    # 2. Single tall wooden tooth centered under the clog (dx=4..9, y=19..29: 6px wide x 11px tall)
    for y in range(19, 29):
        put_px(img, x0 + 4, y, wd[0])
        put_px(img, x0 + 9, y, wd[0])
        if y == 19:
            # Deep overhang cast shadow directly beneath the red lacquer platform
            for dx in range(5, 9):
                put_px(img, x0 + dx, y, wd[1])
        elif y == 20:
            put_px(img, x0 + 5, y, wd[3])
            put_px(img, x0 + 6, y, wd[3])
            put_px(img, x0 + 7, y, wd[2])
            put_px(img, x0 + 8, y, wd[1])
        else:
            # Lit front wooden face (dx=5..7) with vertical wood grain + shaded 3D right face (dx=8)
            put_px(img, x0 + 5, y, wd[6] if y in (21, 22, 23, 24) else wd[5])
            put_px(img, x0 + 6, y, wd[3] if y in (23, 27) else wd[4])
            put_px(img, x0 + 7, y, wd[4] if y in (22, 26) else wd[3])
            put_px(img, x0 + 8, y, wd[2] if y <= 23 else wd[1])
    hspan(img, 29, x0 + 4, x0 + 9, wd[0])

    # 3. Broad red lacquer platform (dx=0..13, top plane y=4..15, front vertical face y=16..18)
    hspan(img, 4, x0 + 3, x0 + 10, rd[0])

    hspan(img, 5, x0 + 1, x0 + 12, rd[0])
    hspan(img, 5, x0 + 2, x0 + 6, rd[5])
    hspan(img, 5, x0 + 7, x0 + 9, rd[4])
    hspan(img, 5, x0 + 10, x0 + 11, rd[3])

    for y in range(6, 15):
        put_px(img, x0 + 0, y, rd[0])
        put_px(img, x0 + 13, y, rd[0])
        for dx in range(1, 13):
            if dx == 1 and y <= 13:
                col = rd[5] if y <= 8 else rd[4]
            elif dx <= 4 and y <= 7:
                col = rd[5] if (dx <= 3 and y == 6) else rd[4]
            elif dx <= 8 and y <= 13:
                col = rd[3]
            elif dx <= 11:
                col = rd[3] if (y == 14 and dx <= 7) else rd[2]
            else:
                col = rd[1]
            put_px(img, x0 + dx, y, col)

    # Glossy front bevel lip separating the 3/4 top plane from the front vertical face (y=15)
    put_px(img, x0 + 0, 15, rd[0])
    hspan(img, 15, x0 + 1, x0 + 5, rd[5])
    hspan(img, 15, x0 + 6, x0 + 9, rd[4])
    hspan(img, 15, x0 + 10, x0 + 12, rd[3])
    put_px(img, x0 + 13, 15, rd[0])

    # Front vertical thickness of the red lacquer clog board (y=16..18)
    put_px(img, x0 + 0, 16, rd[0])
    hspan(img, 16, x0 + 1, x0 + 4, rd[3])
    hspan(img, 16, x0 + 5, x0 + 8, rd[2])
    hspan(img, 16, x0 + 9, x0 + 12, rd[1])
    put_px(img, x0 + 13, 16, rd[0])

    put_px(img, x0 + 1, 17, rd[0])
    hspan(img, 17, x0 + 2, x0 + 4, rd[3])
    hspan(img, 17, x0 + 5, x0 + 8, rd[2])
    hspan(img, 17, x0 + 9, x0 + 11, rd[1])
    put_px(img, x0 + 12, 17, rd[0])

    hspan(img, 18, x0 + 2, x0 + 11, rd[0])

    # 4. Cast shadow on the red footbed under the arched 3D gold strap
    hspan(img, 11, x0 + 3, x0 + 10, rd[1])
    hspan(img, 12, x0 + 3, x0 + 10, rd[1])
    hspan(img, 12, x0 + 5, x0 + 8, rd[0])

    # 5. Thick arched gold strap across the top of the clog (dx=1..12, y=7..13)
    strap_cols = {
        1: (10, [gd[0], gd[4], gd[3], gd[0]]),
        2: (9, [gd[0], gd[5], gd[4], gd[0]]),
        3: (8, [gd[0], gd[5], gd[4], gd[0]]),
        4: (7, [gd[0], gd[5], gd[4], gd[3], gd[0]]),
        5: (7, [gd[0], gd[5], gd[5], gd[3], gd[0]]),
        6: (7, [gd[0], gd[5], gd[4], gd[3], gd[0]]),
        7: (7, [gd[0], gd[4], gd[3], gd[2], gd[0]]),
        8: (7, [gd[0], gd[4], gd[3], gd[2], gd[0]]),
        9: (7, [gd[0], gd[3], gd[2], gd[1], gd[0]]),
        10: (8, [gd[0], gd[3], gd[2], gd[0]]),
        11: (9, [gd[0], gd[2], gd[1], gd[0]]),
        12: (10, [gd[0], gd[2], gd[1], gd[0]]),
    }
    for dx, (y_start, colors) in strap_cols.items():
        for i, col in enumerate(colors):
            put_px(img, x0 + dx, y_start + i, col)


def make_seven_league_clogs() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_single_clog(img, 1)
    draw_single_clog(img, 17)
    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-moon-slice-scales", (48, 32), make_moon_slice_scales()),
        ("fa-spellbook-butterfly-stool", (32, 32), make_spellbook_butterfly_stool()),
        ("fa-seven-league-clogs", (32, 32), make_seven_league_clogs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()