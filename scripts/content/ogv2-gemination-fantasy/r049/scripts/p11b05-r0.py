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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def paint_row(img: Image.Image, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, col in enumerate(colors):
        put(img, x_start + i, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_snowbound_umbrella() -> Image.Image:
    """32x32 3/4 top-down closed red umbrella stuck tip-down at an angle in a snow drift."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pv = PAL["pavement"]
    rd = PAL["red"]
    mp = PAL["maple"]
    wd = PAL["wood"]
    st = PAL["steel"]

    # 1. Ground contact shadow beneath the snow drift
    snow_bounds: dict[int, tuple[int, int]] = {
        2: (23, 25),
        3: (21, 26),
        4: (20, 27),
        5: (19, 27),
        6: (18, 28),
        7: (18, 28),
        8: (17, 28),
        9: (17, 29),
        10: (17, 29),
        11: (17, 29),
        12: (18, 29),
        13: (18, 29),
        14: (18, 29),
        15: (18, 29),
        16: (19, 29),
        17: (19, 29),
        18: (19, 29),
        19: (18, 29),
        20: (18, 28),
        21: (18, 28),
        22: (18, 28),
        23: (18, 28),
        24: (19, 28),
        25: (19, 27),
        26: (20, 27),
        27: (21, 26),
        28: (22, 25),
    }

    for x in range(4, 29):
        _, yb = snow_bounds.get(x, (23, 25))
        if 8 <= x <= 23:
            put(img, x, yb + 1, pv[1])
        else:
            put(img, x, yb + 1, pv[2])
    put(img, 29, 24, pv[2])
    put(img, 29, 25, pv[1])

    # 2. 3/4 top-down sculpted snow drift (broad top plane + shaded front face)
    for x, (yt, yb) in snow_bounds.items():
        for y in range(yt, yb + 1):
            is_edge = (x in (2, 28)) or (y == yt) or (y == yb)
            if is_edge:
                put(img, x, y, cw[0])
                continue
            # Check neighbors for side silhouette outline
            prev_yt, prev_yb = snow_bounds[x - 1]
            next_yt, next_yb = snow_bounds[x + 1]
            if y < prev_yt or y > prev_yb or y < next_yt or y > next_yb:
                put(img, x, y, cw[0])
                continue

            # Top plane (upper ~60% of drift height) vs front face (lower ~40%)
            depth = yb - yt
            rel = y - yt
            if rel <= max(2, int(depth * 0.58)):
                if x <= 14 and rel <= 2:
                    put(img, x, y, wh[6])
                elif (19 <= x <= 23) and rel <= 2:
                    put(img, x, y, cw[5])
                elif x <= 17:
                    put(img, x, y, cw[5] if rel <= 3 else cw[4])
                else:
                    put(img, x, y, cw[4] if rel <= 3 else cw[3])
            else:
                # Front vertical snowbank thickness shaded toward bottom-right
                if y == yb - 1 and x >= 12:
                    put(img, x, y, cw[1])
                elif x >= 18:
                    put(img, x, y, cw[2])
                elif y == yb - 1:
                    put(img, x, y, cw[2])
                else:
                    put(img, x, y, cw[3])

    # Secondary internal snow pillow ridge & cast shadow from angled umbrella
    paint_row(img, 23, 5, [wh[6], cw[5], cw[5], cw[4]])
    paint_row(img, 24, 6, [cw[3], cw[3], cw[2]])
    paint_row(img, 22, 19, [cw[3], cw[3], cw[2], cw[2]])
    # Diagonal cast shadow falling right-downward across the drift top plane
    hspan(img, 21, 15, 19, cw[2])
    hspan(img, 22, 14, 18, cw[2])
    hspan(img, 23, 14, 17, cw[1])

    # Entry pocket hollow where the umbrella tip plunges into the drift
    paint_row(img, 21, 10, [cw[2], cw[1], cw[0], cw[0], cw[1]])
    paint_row(img, 22, 10, [cw[3], cw[1], cw[0], cw[0], cw[0], cw[1]])
    paint_row(img, 23, 11, [cw[2], cw[1], cw[1], cw[1], cw[2]])

    # 3. Closed red umbrella stuck tip-down at a 1:2 angle (tip in snow -> crown up-right)
    # Canopy widens from buried tip (y=22) upward to gathered pleated crown (y=10..12)
    paint_row(img, 22, 11, [rd[0], rd[3], rd[1], mp[0]])
    paint_row(img, 21, 11, [rd[0], rd[4], rd[2], rd[1], mp[0]])
    paint_row(img, 20, 11, [rd[0], rd[4], rd[3], rd[1], mp[0]])
    paint_row(img, 19, 11, [rd[0], rd[5], rd[3], rd[2], rd[1], mp[0]])
    paint_row(img, 18, 12, [rd[0], rd[4], rd[1], rd[3], rd[1], mp[0]])
    # Tie-strap wrapping the middle of the folded pleats + steel snap button
    paint_row(img, 17, 12, [rd[0], rd[3], mp[1], rd[2], mp[2], mp[1], mp[0]])
    paint_row(img, 16, 12, [rd[0], rd[4], rd[3], rd[2], st[5], st[2], mp[1], mp[0]])
    # Upper folded pleats flaring slightly toward the rib tips
    paint_row(img, 15, 13, [rd[0], rd[5], rd[4], rd[1], rd[3], rd[1], mp[0]])
    paint_row(img, 14, 13, [rd[0], rd[5], rd[4], rd[1], rd[3], rd[2], rd[1], mp[0]])
    paint_row(img, 13, 13, [rd[0], rd[5], rd[4], rd[2], rd[1], rd[3], rd[2], rd[1], mp[0]])
    paint_row(img, 12, 14, [rd[0], rd[5], rd[4], rd[2], rd[1], rd[3], rd[2], rd[1], mp[0]])
    # 3/4 top-down gathered crown of folded fabric panels around the central shaft
    paint_row(img, 11, 14, [rd[0], rd[4], rd[3], rd[1], mp[1], rd[2], rd[3], rd[1], mp[0]])
    paint_row(img, 10, 15, [rd[0], rd[3], rd[1], st[0], st[5], st[2], rd[2], mp[0]])

    # 4. Foreground displaced snow rim overlapping the buried umbrella tip
    paint_row(img, 22, 10, [wh[6], cw[5]])
    paint_row(img, 22, 14, [cw[3], cw[2]])
    paint_row(img, 23, 10, [cw[5], cw[4], cw[4], cw[3], cw[2]])

    # 5. Pile of white snow resting along the upper-left slope & crown of the folded canopy
    paint_row(img, 8, 15, [cw[0], cw[0], cw[0]])
    paint_row(img, 9, 14, [cw[0], wh[6], wh[6], cw[4], cw[0]])
    paint_row(img, 10, 13, [cw[0], wh[6], wh[6], cw[5], cw[3], cw[0]])
    paint_row(img, 11, 12, [cw[0], wh[6], wh[6], cw[5], cw[3], cw[0]])
    paint_row(img, 12, 12, [cw[0], wh[6], cw[5], cw[3], cw[0]])
    paint_row(img, 13, 11, [cw[0], wh[6], cw[4], cw[2], cw[0]])
    paint_row(img, 14, 11, [cw[0], cw[5], cw[3], cw[0]])
    paint_row(img, 15, 11, [cw[0], cw[4], cw[2], cw[0]])
    paint_row(img, 16, 12, [cw[0], cw[0]])

    # 6. Wooden shaft & curved J-hook wooden handle at the top (clear open hook window)
    # Metal collar at shaft exit
    paint_row(img, 10, 17, [st[0], st[5], st[3], st[0]])
    # Angled wooden shaft rising into the curved J-handle
    paint_row(img, 9, 18, [wd[0], wd[5], wd[3], wd[0]])
    paint_row(img, 8, 18, [wd[0], wd[5], wd[3], wd[0]])
    paint_row(img, 7, 19, [wd[0], wd[5], wd[3], wd[0]])
    paint_row(img, 6, 19, [wd[0], wd[6], wd[4], wd[0]])
    paint_row(img, 5, 20, [wd[0], wd[6], wd[3], wd[0]])
    paint_row(img, 4, 20, [wd[0], wd[6], wd[3], wd[0]])
    # Top arch of curved wooden handle
    paint_row(img, 1, 22, [wd[0], wd[0], wd[0], wd[0], wd[0], wd[0]])
    paint_row(img, 2, 21, [wd[0], wd[6], wd[6], wd[5], wd[5], wd[4], wd[3], wd[0]])
    paint_row(img, 3, 20, [wd[0], wd[6], wd[5], wd[3], wd[0], wd[0], wd[5], wd[4], wd[3], wd[0]])
    # Descending right tip of J-hook (leaving x=24..25 completely open/transparent!)
    paint_row(img, 4, 26, [wd[0], wd[5], wd[3], wd[0]])
    paint_row(img, 5, 26, [wd[0], wd[5], wd[3], wd[0]])
    paint_row(img, 6, 26, [wd[0], wd[4], wd[2], wd[0]])
    paint_row(img, 7, 26, [wd[0], wd[3], wd[2], wd[0]])
    paint_row(img, 8, 27, [wd[0], wd[0]])

    return img


def build_winter_parka_stand() -> Image.Image:
    """32x48 3/4 top-down wooden coat stand with visible post, fur hat on left hook, and limp blue parka hanging by hood on right hook."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    bl = PAL["blue"]
    nv = PAL["navy"]
    cr = PAL["cream"]
    pv = PAL["pavement"]

    # 1. Ground contact shadow under splayed wooden stand legs & below hanging parka
    hspan(img, 40, 5, 20, pv[2])
    hspan(img, 41, 7, 18, pv[1])
    hspan(img, 42, 9, 16, pv[1])
    # Shadow under front-left leg
    hspan(img, 44, 3, 9, pv[2])
    hspan(img, 45, 3, 7, pv[1])
    put(img, 4, 46, pv[2])
    put(img, 5, 46, pv[2])
    # Shadow under front-right leg
    hspan(img, 44, 16, 22, pv[2])
    hspan(img, 45, 18, 22, pv[1])
    put(img, 20, 46, pv[2])
    put(img, 21, 46, pv[2])
    # Separate soft floor shadow cast beneath the suspended hanging parka
    hspan(img, 43, 21, 26, pv[2])
    hspan(img, 44, 19, 27, pv[1])
    hspan(img, 45, 21, 25, pv[2])

    # 2. Back splayed wooden legs of the coat stand (3/4 top-down depth)
    # Back-left leg
    paint_row(img, 37, 5, [wd[0], wd[0], wd[0], wd[0]])
    paint_row(img, 38, 4, [wd[0], wd[5], wd[4], wd[4], wd[3], wd[0]])
    paint_row(img, 39, 4, [wd[0], wd[3], wd[2], wd[2], wd[3], wd[4], wd[0]])
    paint_row(img, 40, 5, [wd[0], wd[0], wd[0], wd[2], wd[2], wd[0]])
    # Back-right leg
    paint_row(img, 37, 17, [wd[0], wd[0], wd[0], wd[0]])
    paint_row(img, 38, 15, [wd[0], wd[4], wd[3], wd[3], wd[2], wd[0]])
    paint_row(img, 39, 15, [wd[0], wd[3], wd[2], wd[1], wd[1], wd[2], wd[0]])
    paint_row(img, 40, 15, [wd[0], wd[1], wd[1], wd[0], wd[0], wd[0]])

    # 3. Upper-back empty steel coat hooks (clearly visible on both sides of post)
    # Upper-left empty hook
    paint_row(img, 5, 7, [st[0], st[0]])
    paint_row(img, 6, 6, [st[0], st[6], st[4], st[0]])
    paint_row(img, 7, 7, [st[0], st[4], st[3], st[0]])
    paint_row(img, 8, 8, [st[0], st[3], st[2], st[0]])
    # Upper-right empty hook
    paint_row(img, 5, 17, [st[0], st[0]])
    paint_row(img, 6, 16, [st[0], st[5], st[3], st[0]])
    paint_row(img, 7, 15, [st[0], st[4], st[2], st[0]])
    paint_row(img, 8, 15, [st[0], st[3], st[1], st[0]])

    # 4. Main turned wooden post (x=11..14, completely visible from top finial to base)
    # Rounded 3/4 top-down wooden finial
    paint_row(img, 2, 11, [wd[0], wd[0], wd[0], wd[0]])
    paint_row(img, 3, 10, [wd[0], wd[6], wd[6], wd[5], wd[3], wd[0]])
    paint_row(img, 4, 10, [wd[0], wd[5], wd[4], wd[3], wd[2], wd[0]])
    paint_row(img, 5, 11, [wd[0], wd[4], wd[2], wd[0]])
    # Upper neck
    for y in range(6, 9):
        paint_row(img, y, 11, [wd[0], wd[5], wd[3], wd[0]])
    # Steel hook hub collar
    paint_row(img, 9, 10, [st[0], st[5], st[5], st[3], st[2], st[0]])
    paint_row(img, 10, 10, [st[0], st[4], st[3], st[2], st[1], st[0]])
    paint_row(img, 11, 11, [st[0], st[2], st[1], st[0]])
    # Exposed wooden post column (y=12..35)
    for y in range(12, 36):
        left_shade = wd[4] if y in (16, 25, 31) else wd[5]
        right_shade = wd[2] if y in (15, 24, 30) else wd[3]
        paint_row(img, y, 11, [wd[0], left_shade, right_shade, wd[0]])
    # Decorative turned wooden lathe ring midway down the post
    paint_row(img, 20, 10, [wd[0], wd[6], wd[5], wd[4], wd[2], wd[0]])
    paint_row(img, 21, 10, [wd[0], wd[4], wd[3], wd[2], wd[1], wd[0]])
    # Lower base hub collar
    paint_row(img, 36, 10, [wd[0], wd[6], wd[5], wd[4], wd[2], wd[0]])
    for y in range(37, 41):
        paint_row(img, y, 10, [wd[0], wd[5], wd[4], wd[3], wd[2], wd[0]])
    paint_row(img, 41, 10, [wd[0], wd[3], wd[2], wd[1], wd[1], wd[0]])
    paint_row(img, 42, 11, [wd[0], wd[0], wd[0], wd[0]])

    # 5. Front splayed wooden legs of the coat stand (clear 3/4 top plane + front edge)
    # Front-left leg sweeping down-left
    paint_row(img, 39, 8, [wd[0], wd[5], wd[4]])
    paint_row(img, 40, 6, [wd[0], wd[6], wd[5], wd[4], wd[3]])
    paint_row(img, 41, 4, [wd[0], wd[6], wd[6], wd[5], wd[3], wd[2], wd[0]])
    paint_row(img, 42, 3, [wd[0], wd[6], wd[5], wd[4], wd[2], wd[1], wd[0]])
    paint_row(img, 43, 3, [wd[0], wd[4], wd[3], wd[2], wd[1], wd[0]])
    paint_row(img, 44, 3, [wd[0], wd[2], wd[1], wd[0], wd[0]])
    paint_row(img, 45, 4, [wd[0], wd[0]])
    # Front-right leg sweeping down-right
    paint_row(img, 39, 15, [wd[4], wd[3], wd[0]])
    paint_row(img, 40, 15, [wd[4], wd[4], wd[3], wd[2], wd[0]])
    paint_row(img, 41, 15, [wd[0], wd[3], wd[4], wd[4], wd[3], wd[2], wd[0]])
    paint_row(img, 42, 16, [wd[0], wd[2], wd[3], wd[4], wd[3], wd[2], wd[0]])
    paint_row(img, 43, 17, [wd[0], wd[1], wd[2], wd[3], wd[2], wd[0]])
    paint_row(img, 44, 18, [wd[0], wd[0], wd[1], wd[1], wd[0]])
    paint_row(img, 45, 20, [wd[0], wd[0]])

    # 6. Left hook & winter fur hat (ushanka) perched on the left hook
    # Left hook bracket + lower coat peg visible below hat
    paint_row(img, 10, 8, [st[0], st[4]])
    paint_row(img, 11, 8, [st[0], st[2], st[1]])
    paint_row(img, 14, 8, [st[0], st[4], st[3]])
    paint_row(img, 15, 8, [st[0], st[2], st[0]])

    # Fur hat (x=2..10, y=7..16) - suede crown on top + fluffy cream fur visor & earflaps
    paint_row(img, 7, 4, [cd[0], cd[0], cd[0], cd[0], cd[0]])
    paint_row(img, 8, 3, [cd[0], cd[6], cd[6], cd[5], cd[4], cd[3], cd[0]])
    paint_row(img, 9, 3, [cd[0], cd[5], cr[0], cr[0], cr[0], cr[0], cd[3], cd[0]])
    paint_row(img, 10, 2, [cr[0], cr[6], cr[6], cr[5], cr[6], cr[5], cr[4], cr[3], cr[0]])
    paint_row(img, 11, 2, [cr[0], cr[6], cr[5], cr[4], cr[5], cr[4], cr[3], cr[2], cr[0]])
    paint_row(img, 12, 2, [cr[0], cr[5], cr[4], cr[3], cr[0], cr[0], cr[3], cr[2], cr[0]])
    paint_row(img, 13, 2, [cr[0], cr[5], cr[4], cr[2], cr[0]])
    paint_row(img, 13, 7, [cr[0], cr[3], cr[1], cr[0]])
    paint_row(img, 14, 2, [cr[0], cr[4], cr[3], cr[1], cr[0]])
    paint_row(img, 14, 8, [cr[0], cr[1], cr[0]])
    paint_row(img, 15, 2, [cr[0], cr[3], cr[2], cr[0]])
    paint_row(img, 16, 3, [cr[0], cr[0]])

    # 7. Right steel hook & limp, flat blue padded parka hanging from it by its hood
    # Right hook arm extending from post collar (x=15..20)
    paint_row(img, 10, 15, [st[4], st[4], st[0]])
    paint_row(img, 11, 15, [st[2], st[3], st[3], st[0]])

    # Hanging parka hood (pulled up into a peak at x=19..20 where it hangs on the hook)
    paint_row(img, 9, 18, [bl[0], st[6], st[4], bl[0]])
    paint_row(img, 10, 17, [bl[0], bl[5], st[3], st[0], bl[4], bl[0]])
    paint_row(img, 11, 17, [bl[0], bl[5], bl[5], bl[4], bl[4], bl[3], bl[0]])
    paint_row(img, 12, 16, [bl[0], bl[5], bl[4], bl[4], bl[3], bl[3], bl[2], bl[0]])
    paint_row(img, 13, 16, [bl[0], cr[0], cr[0], cr[0], bl[4], bl[3], bl[3], bl[2], bl[0]])
    paint_row(img, 14, 15, [cr[0], cr[6], cr[6], cr[5], cr[0], bl[4], bl[3], bl[2], bl[1], bl[0]])
    paint_row(img, 15, 15, [cr[0], cr[6], cr[5], nv[1], cr[4], cr[0], bl[3], bl[3], bl[2], bl[1], bl[0]])
    paint_row(img, 16, 15, [cr[0], cr[5], cr[4], nv[0], nv[1], cr[3], cr[0], bl[3], bl[2], bl[1], bl[0]])
    paint_row(img, 17, 15, [cr[0], cr[5], cr[4], cr[3], nv[1], cr[3], cr[0], bl[3], bl[2], bl[1], bl[0]])
    paint_row(img, 18, 16, [cr[0], cr[4], cr[3], cr[2], cr[2], cr[0], bl[3], bl[2], bl[1], bl[0]])
    paint_row(img, 19, 16, [bl[0], cr[0], cr[0], cr[0], cr[0], bl[3], bl[3], bl[2], bl[1], bl[0]])

    # Limp, narrow, flat padded parka body & drooping sleeve (x=15..28, y=20..40)
    # Collapsed shoulders sloping straight down under gravity, sleeve hanging flat against torso
    body_bounds: dict[int, tuple[int, int]] = {
        20: (16, 26),
        21: (16, 26),
        22: (15, 27),
        23: (15, 27),
        24: (15, 27),
        25: (15, 28),
        26: (15, 28),
        27: (15, 28),
        28: (15, 28),
        29: (15, 28),
        30: (15, 28),
        31: (15, 28),
        32: (15, 28),
        33: (15, 28),
        34: (15, 28),
        35: (15, 28),
        36: (15, 28),
        37: (15, 28),
        38: (15, 28),
        39: (16, 27),
        40: (18, 25),
    }

    body_seams = {23, 27, 31, 35}
    sleeve_seams = {24, 28, 32}

    for y, (xl, xr) in body_bounds.items():
        for x in range(xl, xr + 1):
            # Outer dark-blue outline of the parka
            if x == xl or x == xr or y == 40:
                put(img, x, y, bl[0])
                continue
            if y == 39 and (x <= 17 or x >= 26):
                put(img, x, y, bl[0])
                continue

            in_sleeve = (20 <= x <= 25) and (21 <= y <= 36)

            if in_sleeve:
                # Limp sleeve hanging straight & flat down the middle-right of the coat
                if x == 20:
                    put(img, x, y, bl[0] if y in sleeve_seams or y >= 34 else bl[1])
                elif x == 25:
                    put(img, x, y, bl[1] if y < 34 else bl[0])
                elif y == 36:
                    # Empty dark sleeve cuff opening (no hand!)
                    put(img, x, y, bl[0])
                elif y == 35:
                    put(img, x, y, bl[2] if x <= 22 else bl[1])
                elif y in sleeve_seams:
                    put(img, x, y, bl[1])
                elif (y - 1) in sleeve_seams or y == 21:
                    put(img, x, y, bl[5] if x <= 22 else bl[4])
                else:
                    put(img, x, y, bl[4] if x <= 22 else bl[3])
            else:
                # Flat hanging parka torso around the drooping sleeve
                if x == 17 and 20 <= y <= 38:
                    # Vertical front zipper placket seam
                    if y == 21:
                        put(img, x, y, st[5])
                    else:
                        put(img, x, y, bl[1])
                elif y in body_seams:
                    put(img, x, y, bl[1] if x < 26 else nv[1])
                elif (y - 1) in body_seams or y == 20:
                    if x <= 18:
                        put(img, x, y, bl[5])
                    elif x <= 24:
                        put(img, x, y, bl[4])
                    else:
                        put(img, x, y, bl[2])
                else:
                    if x == 16:
                        put(img, x, y, bl[4])
                    elif x <= 19:
                        put(img, x, y, bl[3])
                    elif x <= 25:
                        put(img, x, y, bl[3] if y < 38 else bl[2])
                    elif x == 26:
                        put(img, x, y, bl[2])
                    else:
                        put(img, x, y, bl[1])

    # Small angled pocket welt detail on lower front flap
    put(img, 18, 33, bl[1])
    put(img, 19, 33, bl[1])
    put(img, 18, 34, bl[4])
    put(img, 19, 34, bl[4])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-umbrella", (32, 32), build_snowbound_umbrella()),
        ("fa-winter-parka-stand", (32, 48), build_winter_parka_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()