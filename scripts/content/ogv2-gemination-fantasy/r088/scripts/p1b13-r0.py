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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(col) for ramp in PALETTE.values() for col in ramp}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def set_px(px, w: int, h: int, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w: int, h: int, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        set_px(px, w, h, x, y, rgba)


def vline(px, w: int, h: int, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        set_px(px, w, h, x, y, rgba)


def fill_rect(
    px, w: int, h: int, x1: int, y1: int, x2: int, y2: int, rgba: tuple[int, int, int, int]
) -> None:
    for y in range(y1, y2 + 1):
        hline(px, w, h, x1, x2, y, rgba)


def stamp_map(
    px,
    w: int,
    h: int,
    ox: int,
    oy: int,
    rows: list[str],
    mapping: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in mapping:
                set_px(px, w, h, ox + dx, oy + dy, mapping[ch])


def validate_sprite(img: Image.Image, sprite_id: str, expected_w: int, expected_h: int) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )


def draw_sextant_clock() -> Image.Image:
    """32x32: Brass sextant on a wedge of dark teak, round ivory clock dial & two black hands."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the teak wedge
    hline(px, w, h, 5, 27, 29, col("asphalt", 0))
    hline(px, w, h, 7, 25, 29, col("ink", 0))
    hline(px, w, h, 7, 25, 30, col("asphalt", 0))
    set_px(px, w, h, 28, 28, col("asphalt", 0))
    set_px(px, w, h, 28, 27, col("asphalt", 0))

    # 2. Dark teak wedge base in 3/4 perspective (sloped top plane y=18..24, front face y=25..28)
    # Back top edge
    hline(px, w, h, 6, 25, 18, col("darkwood", 0))
    # Back ridge highlight
    set_px(px, w, h, 5, 19, col("darkwood", 0))
    hline(px, w, h, 6, 15, 19, col("darkwood", 5))
    hline(px, w, h, 16, 24, 19, col("darkwood", 4))
    set_px(px, w, h, 25, 19, col("darkwood", 3))
    set_px(px, w, h, 26, 19, col("darkwood", 0))

    # Sloped wedge top plane (widening slightly forward from back y=20 to front bevel y=24)
    for y in range(20, 24):
        xl = 5 if y < 22 else 4
        xr = 26 if y < 22 else 27
        set_px(px, w, h, xl - 1, y, col("darkwood", 0))
        set_px(px, w, h, xr + 1, y, col("darkwood", 0))
        for x in range(xl, xr + 1):
            if x <= xl + 1:
                shade = 5 if y <= 21 else 4
            elif x < 16:
                shade = 4
            elif x < 22:
                shade = 3
            else:
                shade = 2
            set_px(px, w, h, x, y, col("darkwood", shade))

    # Wood grain & cast shadow of sextant on the sloped teak top
    hline(px, w, h, 7, 11, 20, col("darkwood", 5))
    hline(px, w, h, 10, 14, 22, col("darkwood", 3))
    hline(px, w, h, 18, 23, 21, col("darkwood", 2))
    # Shadow cast under sextant arc & feet
    hline(px, w, h, 6, 25, 22, col("darkwood", 1))
    hline(px, w, h, 9, 23, 23, col("darkwood", 2))

    # Front chamfer/ridge between wedge slope and front vertical lip (y=24)
    set_px(px, w, h, 3, 24, col("darkwood", 0))
    hline(px, w, h, 4, 15, 24, col("darkwood", 5))
    hline(px, w, h, 16, 23, 24, col("darkwood", 4))
    hline(px, w, h, 24, 27, 24, col("darkwood", 3))
    set_px(px, w, h, 28, 24, col("darkwood", 0))

    # Front vertical face of the dark teak wedge (y=25..28)
    for y in range(25, 28):
        set_px(px, w, h, 3, y, col("darkwood", 0))
        set_px(px, w, h, 28, y, col("darkwood", 0))
        for x in range(4, 28):
            if x < 12:
                shade = 2
            elif x < 21:
                shade = 2 if y == 25 else 1
            else:
                shade = 1
            set_px(px, w, h, x, y, col("darkwood", shade))

    # Subtle teak grain & recessed brass nameplate on front face
    hline(px, w, h, 5, 10, 26, col("darkwood", 3))
    hline(px, w, h, 19, 24, 25, col("darkwood", 2))
    hline(px, w, h, 13, 18, 26, col("yellow", 2))
    set_px(px, w, h, 13, 26, col("yellow", 4))
    set_px(px, w, h, 14, 26, col("yellow", 3))
    set_px(px, w, h, 18, 26, col("yellow", 1))
    hline(px, w, h, 4, 27, 28, col("darkwood", 0))

    # 3. Brass mounting feet bolted onto the sloped teak wedge
    for fx in (4, 24):
        fill_rect(px, w, h, fx, 21, fx + 3, 22, col("yellow", 0))
        set_px(px, w, h, fx + 1, 21, col("yellow", 4))
        set_px(px, w, h, fx + 2, 21, col("yellow", 3))
        set_px(px, w, h, fx + 1, 22, col("yellow", 2))
        set_px(px, w, h, fx + 2, 22, col("yellow", 1))

    # 4. Two splayed brass sextant arms from apex (y=5) to teak wedge feet (y=21)
    for y in range(5, 22):
        t = (y - 5) / 16.0
        lx = int(round(12.0 - t * 7.0))
        rx = int(round(19.0 + t * 7.0))

        # Left splayed arm (4px wide including outlines)
        set_px(px, w, h, lx - 1, y, col("yellow", 0))
        set_px(px, w, h, lx, y, col("yellow", 5 if y < 13 else 4))
        set_px(px, w, h, lx + 1, y, col("yellow", 3 if y < 16 else 2))
        set_px(px, w, h, lx + 2, y, col("yellow", 0))

        # Right splayed arm (4px wide including outlines, shaded slightly deeper)
        set_px(px, w, h, rx - 2, y, col("yellow", 0))
        set_px(px, w, h, rx - 1, y, col("yellow", 4 if y < 12 else 3))
        set_px(px, w, h, rx, y, col("yellow", 2 if y < 15 else 1))
        set_px(px, w, h, rx + 1, y, col("yellow", 0))

    # Sighting telescope barrel on left arm (y=10..12, x=4..7)
    fill_rect(px, w, h, 4, 10, 7, 12, col("yellow", 0))
    set_px(px, w, h, 5, 10, col("yellow", 4))
    set_px(px, w, h, 6, 10, col("yellow", 5))
    set_px(px, w, h, 4, 11, col("glass", 5))
    set_px(px, w, h, 5, 11, col("glass", 3))
    set_px(px, w, h, 6, 11, col("yellow", 3))

    # Horizon filter / mirror tab on right arm (y=10..12, x=24..27)
    fill_rect(px, w, h, 24, 10, 27, 12, col("yellow", 0))
    set_px(px, w, h, 25, 10, col("yellow", 3))
    set_px(px, w, h, 26, 11, col("glass", 2))
    set_px(px, w, h, 25, 11, col("yellow", 2))

    # 5. Curved graduated brass limb arc across bottom (x=2..29, sweeping down to y=22)
    acx, acy = 15.5, 3.0
    for y in range(14, 24):
        for x in range(2, 30):
            dx = x - acx
            dy = y - acy
            if dy < 11.0 or abs(dx) > 13.8:
                continue
            r = math.hypot(dx, dy)
            if 16.4 <= r <= 19.6:
                if r < 17.2 or r > 18.9 or abs(dx) > 12.9:
                    set_px(px, w, h, x, y, col("yellow", 0))
                elif r < 18.0:
                    # Graduated vernier tick marks along top plane of brass arc
                    tick = (x % 2 == 0)
                    if dx < 2:
                        set_px(px, w, h, x, y, col("yellow", 5 if tick else 3))
                    else:
                        set_px(px, w, h, x, y, col("yellow", 4 if tick else 2))
                else:
                    set_px(px, w, h, x, y, col("yellow", 2 if dx < 0 else 1))

    # Index arm vernier clamp at bottom center of arc (x=14..17, y=20..23)
    fill_rect(px, w, h, 14, 20, 17, 23, col("yellow", 0))
    set_px(px, w, h, 15, 20, col("yellow", 5))
    set_px(px, w, h, 16, 20, col("yellow", 4))
    set_px(px, w, h, 15, 21, col("yellow", 3))
    set_px(px, w, h, 16, 21, col("yellow", 2))
    set_px(px, w, h, 15, 22, col("steel", 4))
    set_px(px, w, h, 16, 22, col("steel", 2))

    # 6. Top apex pivot crown & index mirror housing (y=1..6, x=12..19)
    hline(px, w, h, 14, 17, 1, col("yellow", 0))
    fill_rect(px, w, h, 13, 2, 18, 5, col("yellow", 0))
    set_px(px, w, h, 12, 3, col("yellow", 0))
    set_px(px, w, h, 19, 3, col("yellow", 0))
    set_px(px, w, h, 12, 4, col("yellow", 0))
    set_px(px, w, h, 19, 4, col("yellow", 0))
    # Brass crown highlights + rectangular index mirror
    set_px(px, w, h, 13, 3, col("yellow", 5))
    set_px(px, w, h, 13, 4, col("yellow", 4))
    set_px(px, w, h, 18, 3, col("yellow", 2))
    set_px(px, w, h, 18, 4, col("yellow", 1))
    set_px(px, w, h, 14, 2, col("yellow", 5))
    set_px(px, w, h, 17, 2, col("yellow", 3))
    # Index mirror glass prism
    set_px(px, w, h, 15, 2, col("glass", 6))
    set_px(px, w, h, 16, 2, col("glass", 4))
    set_px(px, w, h, 14, 3, col("glass", 5))
    set_px(px, w, h, 15, 3, col("glass", 3))
    set_px(px, w, h, 16, 3, col("glass", 2))
    set_px(px, w, h, 17, 3, col("yellow", 3))
    hline(px, w, h, 14, 16, 4, col("yellow", 4))
    set_px(px, w, h, 17, 4, col("yellow", 2))

    # 7. Round clock casing & blank ivory dial nestled between the splayed arms
    # 3/4 top cylinder depth rim on top of clock bezel (y=5..6)
    hline(px, w, h, 12, 19, 5, col("yellow", 0))
    set_px(px, w, h, 11, 6, col("yellow", 0))
    hline(px, w, h, 12, 16, 6, col("yellow", 5))
    hline(px, w, h, 17, 19, 6, col("yellow", 3))
    set_px(px, w, h, 20, 6, col("yellow", 0))

    ccx, ccy = 15.5, 12.5
    for y in range(6, 20):
        for x in range(9, 23):
            dx = x - ccx
            dy = y - ccy
            r = math.hypot(dx, dy)
            if r <= 4.75:
                # Blank ivory clock face (3-5 shades of cream for recessed 3/4 volume)
                if r > 3.85 and (dx + dy < -1.5):
                    shade = 2  # Recessed top-left inner bezel shadow
                elif r > 3.95 and (dx + dy < 0.5):
                    shade = 3
                elif dx + dy < -1.0:
                    shade = 5
                elif dx + dy > 2.8:
                    shade = 4
                else:
                    shade = 6
                set_px(px, w, h, x, y, col("cream", shade))
            elif r <= 5.75:
                # Rounded brass bezel ring
                ang = dx + dy
                if ang < -2.5:
                    bshade = 5
                elif ang < 0.0:
                    bshade = 4
                elif ang < 3.0:
                    bshade = 3
                elif ang < 5.2:
                    bshade = 2
                else:
                    bshade = 1
                set_px(px, w, h, x, y, col("yellow", bshade))
            elif r <= 6.65:
                set_px(px, w, h, x, y, col("yellow", 0))

    # Subtle drop-shadow under hands on the blank ivory face
    set_px(px, w, h, 16, 14, col("cream", 3))
    set_px(px, w, h, 17, 15, col("cream", 3))

    # Two crisp dark hands ("black" from palette: kuro[0]) on the blank ivory face
    # Center pivot at (15, 13)
    set_px(px, w, h, 15, 13, col("kuro", 0))
    # Minute hand pointing straight up (4 px long, ivory margin remains at y=8)
    vline(px, w, h, 15, 9, 12, col("kuro", 0))
    # Hour hand pointing to ~4 o'clock (3 px long, ivory margin remains around it)
    set_px(px, w, h, 16, 13, col("kuro", 0))
    set_px(px, w, h, 17, 14, col("kuro", 0))
    set_px(px, w, h, 18, 15, col("kuro", 0))

    return img


def draw_boat_hook_coat_tree() -> Image.Image:
    """32x48: Three thick ash boat hooks splay from a square blue foot, brass tips above ochre coat."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft contact shadow under the square blue foot
    hline(px, w, h, 7, 25, 45, col("asphalt", 0))
    hline(px, w, h, 9, 23, 45, col("ink", 0))
    hline(px, w, h, 9, 23, 46, col("asphalt", 0))
    vline(px, w, h, 25, 41, 44, col("asphalt", 0))

    # 2. Square blue foot in strict 3/4 top-down perspective (y=35..44, x=7..24)
    # Top plane of square foot (y=35..40)
    hline(px, w, h, 9, 22, 35, col("blue", 0))

    set_px(px, w, h, 8, 36, col("blue", 0))
    hline(px, w, h, 9, 17, 36, col("blue", 5))
    hline(px, w, h, 18, 22, 36, col("blue", 4))
    set_px(px, w, h, 23, 36, col("blue", 0))

    for y in (37, 38, 39):
        xl = 8 if y == 37 else 7
        xr = 23 if y == 37 else 24
        set_px(px, w, h, xl, y, col("blue", 0))
        set_px(px, w, h, xr, y, col("blue", 0))
        for x in range(xl + 1, xr):
            if x == xl + 1:
                bsh = 5 if y < 39 else 4
            elif x < 16:
                bsh = 4 if y == 37 else 3
            elif x < 21:
                bsh = 3
            else:
                bsh = 2
            set_px(px, w, h, x, y, col("blue", bsh))

    # Pole cast shadow on right half of blue top plane
    fill_rect(px, w, h, 16, 37, 21, 39, col("blue", 2))
    hline(px, w, h, 17, 20, 38, col("blue", 1))

    # Front top bevel ridge of square foot (y=40)
    set_px(px, w, h, 7, 40, col("blue", 0))
    hline(px, w, h, 8, 15, 40, col("blue", 5))
    hline(px, w, h, 16, 20, 40, col("blue", 4))
    hline(px, w, h, 21, 23, 40, col("blue", 3))
    set_px(px, w, h, 24, 40, col("blue", 0))

    # Front vertical face of square blue foot (y=41..44)
    for y in range(41, 44):
        set_px(px, w, h, 7, y, col("blue", 0))
        set_px(px, w, h, 24, y, col("blue", 0))
        for x in range(8, 24):
            if x < 15:
                bsh = 2
            elif x < 20:
                bsh = 1 if y >= 42 else 2
            else:
                bsh = 1
            set_px(px, w, h, x, y, col("blue", bsh))

    # Molded inset trim & corner pins on front face
    hline(px, w, h, 10, 14, 42, col("blue", 3))
    set_px(px, w, h, 9, 42, col("blue", 4))
    set_px(px, w, h, 22, 42, col("blue", 2))
    hline(px, w, h, 7, 24, 44, col("blue", 0))

    # Raised central socket block & brass binding collar on top of foot (x=11..20, y=35..38)
    fill_rect(px, w, h, 11, 36, 20, 38, col("blue", 0))
    hline(px, w, h, 12, 16, 36, col("yellow", 4))
    hline(px, w, h, 17, 19, 36, col("yellow", 2))
    hline(px, w, h, 12, 15, 37, col("yellow", 3))
    hline(px, w, h, 16, 19, 37, col("yellow", 1))
    hline(px, w, h, 12, 19, 38, col("blue", 1))

    # 3. Three thick ash boat-hook shafts splaying upward (cedar ramp: pale blond ash wood)
    # Left & Right back-splayed poles drawn first
    for y in range(10, 37):
        t = (36 - y) / 26.0
        # Left thick ash shaft: splays from x=12..15 at y=36 to x=5..8 at y=10
        lx = int(round(12.0 - t * 7.0))
        set_px(px, w, h, lx, y, col("cedar", 0))
        set_px(px, w, h, lx + 1, y, col("cedar", 6 if (y % 5 != 0) else 5))
        set_px(px, w, h, lx + 2, y, col("cedar", 4 if y < 31 else 3))
        set_px(px, w, h, lx + 3, y, col("cedar", 0))

        # Right thick ash shaft: splays from x=16..19 at y=36 to x=23..26 at y=10
        rx = int(round(16.0 + t * 7.0))
        set_px(px, w, h, rx, y, col("cedar", 0))
        set_px(px, w, h, rx + 1, y, col("cedar", 5 if (y % 6 != 0) else 4))
        set_px(px, w, h, rx + 2, y, col("cedar", 3 if y < 31 else 2))
        set_px(px, w, h, rx + 3, y, col("cedar", 0))

    # Center-front thick ash shaft (x=14..17, y=10..37)
    for y in range(10, 38):
        set_px(px, w, h, 14, y, col("cedar", 0))
        if y >= 32:
            # Shadowed just under coat hem (y=32..34), lit below (y=35..37)
            sh_l = 3 if y <= 34 else 6
            sh_r = 2 if y <= 34 else 4
        else:
            sh_l = 6
            sh_r = 4
        set_px(px, w, h, 15, y, col("cedar", sh_l))
        set_px(px, w, h, 16, y, col("cedar", sh_r))
        set_px(px, w, h, 17, y, col("cedar", 0))

    # Refresh front lip of brass retaining collar around bottom of poles (y=37..38)
    set_px(px, w, h, 11, 37, col("yellow", 0))
    hline(px, w, h, 12, 15, 37, col("yellow", 4))
    hline(px, w, h, 16, 19, 37, col("yellow", 2))
    set_px(px, w, h, 20, 37, col("yellow", 0))
    hline(px, w, h, 12, 19, 38, col("yellow", 0))

    # 4. Blunt brass boat-hook tips curling outward at top of all three poles (y=2..11)
    brass_map = {
        "O": col("yellow", 0),
        "S": col("yellow", 1),
        "M": col("yellow", 2),
        "L": col("yellow", 3),
        "B": col("yellow", 4),
        "H": col("yellow", 5),
    }

    # Left blunt brass tip curling outward to the LEFT (x=1..9, y=3..11)
    left_hook = [
        ".....OO..",
        "....OHBO.",
        "..OOOHLO.",
        ".OHHBHLO.",
        "OHBOOHMO.",
        "OBMO.OMSO",
        ".OBO.OBLO",
        "..O..OBLS",
        ".....OOOO",
    ]
    stamp_map(px, w, h, 1, 3, left_hook, brass_map)
    set_px(px, w, h, 9, 10, col("yellow", 0))

    # Right blunt brass tip curling outward to the RIGHT (x=22..30, y=3..11)
    right_hook = [
        "..OO.....",
        ".OBLO....",
        ".OBMOOO..",
        ".OBLHBBO.",
        ".OLMOOBMO",
        "OBMO.OLSO",
        "OLSO.OBSO",
        "OBLO..O..",
        "OOOO.....",
    ]
    stamp_map(px, w, h, 22, 3, right_hook, brass_map)
    set_px(px, w, h, 22, 10, col("yellow", 0))

    # Center-front blunt brass tip curling outward at top center (x=13..20, y=2..11)
    center_hook = [
        ".OO.....",
        "OHBO....",
        "OHLOOO..",
        "OHBLBBO.",
        "OHMOOBMO",
        "OBMO.OLO",
        ".OBLOOSO",
        ".OHBMOO.",
        ".OBLSO..",
        ".OOOO...",
    ]
    stamp_map(px, w, h, 13, 2, center_hook, brass_map)

    # 5. Single ochre coat draped over the front hook (y=12..33, x=9..22)
    coat_map = {
        "O": col("orange", 0),
        "D": col("orange", 1),
        "S": col("orange", 2),
        "M": col("orange", 3),
        "L": col("orange", 4),
        "H": col("orange", 5),
        "G": col("yellow", 4),  # tiny brass buttons
    }
    ochre_coat = [
        "...OOOO...",  # y=12 gathered top loop over front hook
        "..OHLHSO..",  # y=13 rolled collar top plane
        "..OHODLSO.",  # y=14 collar neck opening in 3/4 view
        ".OHHLLMLO.",  # y=15 top shoulder slope (3/4 top plane)
        "OOHLLMMMSO",  # y=16 broad draped shoulders
        "OHLLMDSMSO",  # y=17 upper chest & storm placket
        "OHLSLGSLSO",  # y=18 button 1
        "OLMSLDMSSO",  # y=19 sleeve creases form
        "OLMSLMMDSO",  # y=20
        "OLMDLGMLSO",  # y=21 button 2
        "OMSDLMMDSO",  # y=22
        "OMSDLMMSSO",  # y=23
        "OMSOLGMDSO",  # y=24 button 3
        "OSDOLSMSDO",  # y=25 sleeves separate slightly from draped body
        "OSOOLMMSDO",  # y=26
        "OO.OLMMDSO",  # y=27 left cuff ends
        "...OLMMDOO",  # y=28 right cuff ends
        "..OOLMDSO.",  # y=29 flaring lower coat skirt folds
        "..OLMMDSO.",  # y=30
        "..OLMDSSO.",  # y=31
        "..OOMDSOO.",  # y=32 uneven draped hem
        "...OOOO...",  # y=33 bottom fold tip
    ]
    stamp_map(px, w, h, 10, 12, ochre_coat, coat_map)

    # Extra natural left sleeve bulge at x=9, y=18..25 for organic drape silhouette
    vline(px, w, h, 9, 18, 25, col("orange", 0))
    vline(px, w, h, 10, 18, 22, col("orange", 4))
    vline(px, w, h, 10, 23, 25, col("orange", 3))
    set_px(px, w, h, 10, 26, col("orange", 0))

    return img


def draw_pumpkinseed_skiff() -> Image.Image:
    """48x32: Ochre pumpkinseed skiff flat on the sand, tapering to one pinched tip around a dark green seat."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Precompute pumpkinseed geometry across x = 3..45:
    # Left end (x=3..18) is broad & plumply rounded; right end (x=24..45) tapers to ONE pinched tip at x=45.
    raw_vals = {}
    for x in range(3, 46):
        t = (x - 2.4) / 42.6
        val = (t ** 0.46) * ((1.0 - min(1.0, max(0.0, (x - 3.0) / 42.0))) ** 1.18)
        raw_vals[x] = val
    peak = max(raw_vals.values())

    y_top = {}
    y_near = {}
    y_bot = {}

    for x in range(3, 46):
        nf = raw_vals[x] / peak  # 0..1 normalized pumpkinseed half-beam
        t = (x - 3.0) / 42.0
        # Slight upward sheer toward both ends, pinched higher at right bow (x=45)
        cy = 11.4 - 0.9 * (t ** 2) + 0.3 * ((1.0 - t) ** 2)
        hh = 5.6 * nf
        yt = int(round(cy - hh))
        yn = int(round(cy + hh))
        if x == 45:
            yt, yn = 10, 11
        elif x == 44:
            yt, yn = min(yt, 10), max(yn, 12)

        # Flat sand bottom across broad middle (y=25..26), curving up cleanly at stern & bow forefoot
        if t < 0.16:
            st = t / 0.16
            yb = int(round(18.0 + 7.6 * (st ** 0.65)))
        elif t <= 0.65:
            yb = 26 if (11 <= x <= 26) else 25
        else:
            bt = (t - 0.65) / 0.35
            yb = int(round(25.0 - 10.5 * (bt ** 1.45)))

        yb = max(yb, yn + (3 if x < 44 else 3))
        y_top[x] = yt
        y_near[x] = yn
        y_bot[x] = yb

    # 1. Flat sand contact shadow & subtle displaced sand rim directly beneath the hull
    for x in range(3, 46):
        yb = y_bot[x]
        if 4 <= x <= 44:
            set_px(px, w, h, x, yb + 1, col("soil", 0))
        if 6 <= x <= 42:
            sh = 1 if (10 <= x <= 36) else 2
            set_px(px, w, h, x, yb + 2, col("soil", sh))
        # Subtle warm sand grains banked against the flat hull bottom
        if x in (7, 8, 13, 19, 27, 33, 38):
            set_px(px, w, h, x, yb + 2, col("earth", 3))
        if x in (5, 15, 29, 40):
            set_px(px, w, h, x, yb + 1, col("soil", 1))
    set_px(px, w, h, 2, 18, col("soil", 2))
    set_px(px, w, h, 46, 15, col("soil", 1))

    # 2. Open interior of the pumpkinseed hull (far inner wall, ribs, floorboards, bow breasthook)
    for x in range(4, 45):
        yt = y_top[x]
        yn = y_near[x]
        if yn - yt >= 2:
            for y in range(yt + 1, yn):
                rel = y - yt
                if x >= 39:
                    # Small triangular wooden breasthook block inside the pinched bow tip
                    bsh = 5 if (rel == 1 and x < 42) else (4 if rel <= 2 else 3)
                    set_px(px, w, h, x, y, col("floorwood", bsh))
                elif rel == 1:
                    # Overhang shadow just under the far gunwale rail
                    set_px(px, w, h, x, y, col("orange", 1))
                elif rel <= 4:
                    # Curved far inner ochre hull wall (receives top-left light on right half)
                    if x < 10:
                        ish = 2
                    elif x < 26:
                        ish = 3
                    else:
                        ish = 4 if rel >= 3 else 3
                    set_px(px, w, h, x, y, col("orange", ish))
                else:
                    # Flat interior timber/ochre floorboards
                    if y == 13:
                        set_px(px, w, h, x, y, col("floorwood", 2))  # centerline plank seam
                    elif x < 11:
                        set_px(px, w, h, x, y, col("floorwood", 3))
                    else:
                        set_px(px, w, h, x, y, col("floorwood", 4 if (y % 2 == 0) else 3))

            # Interior curved wooden hull ribs spaced along the skiff
            if x in (9, 14, 27, 32, 37) and yn - yt >= 4:
                for y in range(yt + 2, yn):
                    set_px(px, w, h, x, y, col("floorwood", 2 if y < yt + 4 else 1))
                    if x + 1 < 39:
                        set_px(px, w, h, x + 1, y, col("floorwood", 4 if y >= yt + 4 else 3))

    # 3. Single dark green wooden thwart / bench seat spanning across the broad hull (x=18..23)
    seat_top = max(y_top[18], y_top[23]) + 1
    seat_bot = min(y_near[18], y_near[23])
    # Cast shadow from elevated seat onto inner wall and floorboards (x=24..25)
    for sx in (24, 25):
        for y in range(y_top[sx] + 1, y_near[sx]):
            if y - y_top[sx] <= 4:
                set_px(px, w, h, sx, y, col("orange", 1 if sx == 24 else 2))
            else:
                set_px(px, w, h, sx, y, col("floorwood", 0 if sx == 24 else 1))

    for y in range(seat_top, seat_bot + 1):
        set_px(px, w, h, 18, y, col("green", 0))  # Left seat outline
        set_px(px, w, h, 19, y, col("green", 3 if y < seat_bot - 1 else 2))  # Top-left highlight
        set_px(px, w, h, 20, y, col("green", 2))
        set_px(px, w, h, 21, y, col("green", 2 if (y % 4 != 0) else 1))  # Subtle wood grain
        set_px(px, w, h, 22, y, col("green", 1))  # Right shaded edge
        set_px(px, w, h, 23, y, col("green", 0))  # Right thickness step outline

    # Top end shadow/bracket of seat under far gunwale
    hline(px, w, h, 19, 22, seat_top, col("green", 1))

    # 4. Far gunwale rail & outer top outline (y_top)
    for x in range(3, 46):
        yt = y_top[x]
        set_px(px, w, h, x, yt - 1, col("orange", 0))
        g_shade = 5 if x < 28 else (4 if x < 39 else 3)
        set_px(px, w, h, x, yt, col("orange", g_shade))
        # Connect steep curvature smoothly at rounded left stern (x=3..6)
        if x > 3:
            prev_yt = y_top[x - 1]
            if prev_yt - yt > 1:
                vline(px, w, h, x - 1, yt, prev_yt - 1, col("orange", 0))

    # 5. Front exterior ochre hull wall (lapstrake planks from near gunwale down to flat sand chine)
    for x in range(3, 46):
        yn = y_near[x]
        yb = y_bot[x]

        # Near gunwale rail (occludes front end of dark green seat cleanly in 3/4 perspective)
        if x == 3:
            vline(px, w, h, 2, y_top[3], yb - 1, col("orange", 0))
            vline(px, w, h, 3, y_top[3], yb - 1, col("orange", 4))
        elif x == 45:
            # Pinched bow stem post (x=45, y=10..14)
            set_px(px, w, h, 45, 10, col("orange", 0))
            set_px(px, w, h, 45, 11, col("orange", 4))
            vline(px, w, h, 45, 12, yb - 1, col("orange", 2))
            vline(px, w, h, 46, 11, yb - 1, col("orange", 0))
        else:
            # Inner gunwale lip & bright top rail
            if yn - y_top[x] >= 3:
                set_px(px, w, h, x, yn - 1, col("orange", 1 if x > 30 else 2))
            rail_sh = 5 if (5 <= x <= 26) else (4 if x <= 38 else 3)
            set_px(px, w, h, x, yn, col("orange", rail_sh))

        # Exterior lapstrake planking below near gunwale (y = yn+1 .. yb-1)
        span = max(1, yb - yn - 1)
        for y in range(yn + 1, yb):
            d = y - (yn + 1)
            frac = d / span
            # Lateral shading from top-left light: broad left curve lit, tapering right bow shaded
            if x < 16:
                lat = 1
            elif x < 31:
                lat = 0
            elif x < 40:
                lat = -1
            else:
                lat = -1

            if d == 0:
                # Crisp shadow under gunwale rubbing strake
                pshade = max(1, min(4, 2 + (1 if x < 14 else 0) - (1 if x > 36 else 0)))
            elif frac < 0.42:
                # Upper lapstrake plank
                pshade = max(2, min(5, 3 + lat))
            elif abs(frac - 0.45) < 0.13 and span >= 5:
                # Lapstrake plank seam highlight/step
                pshade = max(1, min(4, 2 + lat))
            elif frac < 0.78:
                # Middle lapstrake plank
                pshade = max(1, min(4, 3 + lat - 1))
            else:
                # Lower bilge plank turning into the flat sand base
                pshade = max(1, min(3, 1 + (1 if x < 18 else 0)))

            set_px(px, w, h, x, y, col("orange", pshade))

        # Bottom hull outline resting flat on the sand
        set_px(px, w, h, x, yb, col("orange", 0))
        if x > 3 and abs(y_bot[x] - y_bot[x - 1]) > 1:
            y_lo = min(y_bot[x], y_bot[x - 1])
            y_hi = max(y_bot[x], y_bot[x - 1])
            sx = x - 1 if y_bot[x - 1] > y_bot[x] else x
            vline(px, w, h, sx, y_lo, y_hi, col("orange", 0))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-sextant-clock", 32, 32, draw_sextant_clock),
        ("fa-harbor-boat-hook-coat-tree", 32, 48, draw_boat_hook_coat_tree),
        ("fa-harbor-pumpkinseed-skiff", 48, 32, draw_pumpkinseed_skiff),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, exp_w, exp_h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()