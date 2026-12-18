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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def render_part(
    img: Image.Image,
    interior: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_color: tuple[int, int, int, int],
) -> None:
    """Draw a filled pixel map surrounded by a crisp 4-connected material outline."""
    for x, y in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in interior:
                px(img, nx, ny, outline_color)
    for (x, y), col in interior.items():
        px(img, x, y, col)


def add_row_colors(
    part: dict[tuple[int, int], tuple[int, int, int, int]],
    y: int,
    x_start: int,
    colors: list[tuple[int, int, int, int]],
) -> None:
    for i, col in enumerate(colors):
        part[(x_start + i, y)] = col


def draw_foxglove_seed_spike() -> Image.Image:
    """32x32: Stout foxglove stalk rising from broad green rosette, 3 plump brown seed capsules below 1 drooping pink bell."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f = PAL["foliage"]
    m = PAL["moss"]
    w = PAL["wood"]
    p = PAL["pink"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # 1. Soft opaque contact shadow under the basal rosette
    draw.polygon([(5, 29), (27, 29), (25, 31), (8, 31)], fill=sh_soft)
    hspan(img, 27, 27, 29, sh_soft)
    hspan(img, 28, 3, 28, sh_soft)
    hspan(img, 29, 6, 26, sh_dark)
    hspan(img, 30, 8, 24, sh_dark)
    hspan(img, 31, 12, 20, sh_dark)

    # 2. Broad green rosette in 3/4 top-down perspective (back leaves -> side leaves -> front leaves)
    back_left = {}
    add_row_colors(back_left, 21, 6, [f[4], f[5], f[4], f[4], f[3]])
    add_row_colors(back_left, 22, 5, [f[4], f[5], f[6], f[5], f[4], f[4], f[3], f[3]])
    add_row_colors(back_left, 23, 6, [f[3], f[4], f[4], f[5], f[4], f[3], f[3], f[2], f[2]])
    add_row_colors(back_left, 24, 8, [f[3], f[3], f[3], f[2], f[2], f[2], f[1]])
    render_part(img, back_left, f[0])

    back_right = {}
    add_row_colors(back_right, 21, 21, [f[3], f[4], f[3], f[3], f[2]])
    add_row_colors(back_right, 22, 19, [f[3], f[4], f[4], f[3], f[3], f[2], f[2], f[2]])
    add_row_colors(back_right, 23, 17, [f[2], f[3], f[3], f[4], f[3], f[2], f[2], f[2], f[1]])
    add_row_colors(back_right, 24, 17, [f[2], f[2], f[2], f[2], f[1], f[1], f[1]])
    render_part(img, back_right, f[0])

    wide_left = {}
    add_row_colors(wide_left, 23, 4, [f[5], f[5], f[5], f[4], f[4], f[4], f[3], f[3]])
    add_row_colors(wide_left, 24, 2, [f[4], f[5], f[6], f[6], f[5], f[4], f[4], f[4], f[3], f[3], f[3], f[2]])
    add_row_colors(wide_left, 25, 2, [f[4], f[4], f[5], f[5], f[6], f[6], f[5], f[5], f[4], f[3], f[3], f[2], f[2]])
    add_row_colors(wide_left, 26, 3, [f[3], f[3], f[3], f[4], f[3], f[3], f[2], f[2], f[2], f[2], f[1]])
    add_row_colors(wide_left, 27, 5, [f[2], f[2], f[2], f[1], f[1], f[1]])
    render_part(img, wide_left, f[0])

    wide_right = {}
    add_row_colors(wide_right, 23, 20, [f[4], f[4], f[4], f[3], f[3], f[3], f[2], f[2]])
    add_row_colors(wide_right, 24, 18, [f[3], f[4], f[4], f[5], f[4], f[3], f[3], f[3], f[2], f[2], f[2], f[1]])
    add_row_colors(wide_right, 25, 17, [f[3], f[3], f[3], f[4], f[4], f[4], f[3], f[2], f[2], f[2], f[1], f[1], f[1]])
    add_row_colors(wide_right, 26, 18, [f[2], f[2], f[2], f[2], f[2], f[1], f[1], f[1], f[1], f[1], f[1]])
    add_row_colors(wide_right, 27, 21, [f[1], f[1], f[1], f[1], f[1], f[1]])
    render_part(img, wide_right, f[0])

    front_left = {}
    add_row_colors(front_left, 26, 8, [f[5], f[5], f[5], f[4], f[4], f[3], f[3]])
    add_row_colors(front_left, 27, 6, [f[4], f[5], f[6], f[5], f[4], f[4], f[3], f[3]])
    add_row_colors(front_left, 28, 6, [f[3], f[4], f[4], f[3], f[3], f[2], f[2]])
    add_row_colors(front_left, 29, 7, [f[2], f[2], f[2], f[1], f[1]])
    render_part(img, front_left, f[0])

    front_right = {}
    add_row_colors(front_right, 26, 17, [f[3], f[3], f[4], f[3], f[3], f[2], f[2]])
    add_row_colors(front_right, 27, 18, [f[3], f[3], f[4], f[4], f[3], f[2], f[2], f[1]])
    add_row_colors(front_right, 28, 19, [f[2], f[2], f[3], f[2], f[2], f[1], f[1]])
    add_row_colors(front_right, 29, 20, [f[1], f[1], f[1], f[1], f[1]])
    render_part(img, front_right, f[0])

    front_center = {}
    add_row_colors(front_center, 26, 13, [f[4], f[4], f[5], f[4], f[3], f[3]])
    add_row_colors(front_center, 27, 12, [f[4], f[4], f[5], f[6], f[4], f[3], f[3], f[2]])
    add_row_colors(front_center, 28, 12, [f[3], f[3], f[4], f[5], f[3], f[2], f[2], f[1]])
    add_row_colors(front_center, 29, 13, [f[2], f[2], f[2], f[1], f[1], f[1]])
    render_part(img, front_center, f[0])

    # 3. Stout foxglove stalk rising from center of rosette and arching at apex
    stalk = {}
    for y in range(16, 25):
        c_left = m[4] if y < 22 else m[3]
        c_mid = m[3] if y < 23 else m[2]
        c_right = m[2] if y < 23 else m[1]
        add_row_colors(stalk, y, 14, [c_left, c_mid, c_right])
    for y in range(7, 16):
        c_left = m[5] if y < 12 else m[4]
        add_row_colors(stalk, y, 14, [c_left, m[3]])
    add_row_colors(stalk, 6, 14, [m[5], m[4], m[2]])
    add_row_colors(stalk, 5, 14, [m[5], m[4], m[3]])
    add_row_colors(stalk, 4, 15, [m[5], m[4], m[3]])
    add_row_colors(stalk, 3, 16, [m[5], m[5], m[4], m[3]])
    add_row_colors(stalk, 2, 17, [m[5], m[4], m[3], m[2]])
    add_row_colors(stalk, 3, 19, [m[4], m[3]])

    # Short side pedicels to the three capsules
    add_row_colors(stalk, 12, 12, [m[4], m[3]])
    add_row_colors(stalk, 15, 17, [m[3], m[2]])
    add_row_colors(stalk, 19, 12, [m[4], m[3]])
    render_part(img, stalk, m[0])

    # Small inner rosette bracts clasping the very base of the stout stalk
    px(img, 13, 24, f[5])
    px(img, 13, 25, f[4])
    px(img, 14, 25, f[5])
    px(img, 15, 25, f[3])
    px(img, 16, 25, f[2])
    px(img, 17, 24, f[3])
    px(img, 17, 25, f[2])
    hspan(img, 26, 14, 16, f[0])

    # 4. Three plump brown seed capsules strictly below the drooping pink bell (bell sits at y=2..8)
    # Capsule 1: upper-left (y=9..14, x=5..12)
    cap1 = {}
    add_row_colors(cap1, 10, 7, [w[6], w[6], w[5], w[5]])
    add_row_colors(cap1, 11, 6, [w[6], w[5], w[5], w[3], w[4], w[4]])
    add_row_colors(cap1, 12, 7, [w[4], w[3], w[3], w[4], w[2]])
    add_row_colors(cap1, 13, 8, [w[2], w[2], w[1], w[1]])
    render_part(img, cap1, w[0])
    # Persistent green calyx cup clasping Capsule 1 base
    px(img, 11, 11, m[4])
    px(img, 12, 11, m[4])
    px(img, 11, 12, m[3])
    px(img, 12, 12, m[2])
    px(img, 12, 13, m[1])
    px(img, 12, 10, m[0])
    px(img, 12, 14, m[0])

    # Capsule 2: mid-right (y=12..17, x=18..25)
    cap2 = {}
    add_row_colors(cap2, 13, 20, [w[6], w[6], w[5], w[5]])
    add_row_colors(cap2, 14, 19, [w[5], w[5], w[5], w[3], w[4], w[4]])
    add_row_colors(cap2, 15, 19, [w[4], w[4], w[3], w[3], w[2], w[2]])
    add_row_colors(cap2, 16, 19, [w[2], w[2], w[2], w[1], w[1]])
    render_part(img, cap2, w[0])
    # Calyx cup clasping Capsule 2 base
    px(img, 18, 14, m[4])
    px(img, 19, 14, m[4])
    px(img, 18, 15, m[3])
    px(img, 19, 15, m[2])
    px(img, 18, 16, m[1])
    px(img, 18, 13, m[0])
    px(img, 18, 17, m[0])

    # Capsule 3: lower-left, ripest & plumpest (y=16..21, x=5..12)
    cap3 = {}
    add_row_colors(cap3, 17, 7, [w[6], w[6], w[5], w[5]])
    add_row_colors(cap3, 18, 6, [w[6], w[6], w[5], w[5], w[3], w[4]])
    add_row_colors(cap3, 19, 6, [w[4], w[4], w[3], w[3], w[4], w[2]])
    add_row_colors(cap3, 20, 7, [w[2], w[2], w[2], w[1], w[1]])
    render_part(img, cap3, w[0])
    # Calyx cup clasping Capsule 3 base
    px(img, 11, 18, m[4])
    px(img, 12, 18, m[4])
    px(img, 11, 19, m[3])
    px(img, 12, 19, m[2])
    px(img, 12, 20, m[1])
    px(img, 12, 17, m[0])
    px(img, 12, 21, m[0])

    # 5. Single drooping pink bell at top-right apex (y=2..8, x=19..28)
    bell = {}
    add_row_colors(bell, 3, 21, [p[5], p[5], p[4], p[4]])
    add_row_colors(bell, 4, 20, [p[4], p[5], p[5], p[5], p[4], p[4], p[3]])
    add_row_colors(bell, 5, 20, [p[3], p[3], p[4], p[3], p[3], p[4], p[4], p[4]])
    add_row_colors(bell, 6, 21, [p[2], p[2], p[3], p[3], p[1], p[1], p[5]])
    add_row_colors(bell, 7, 22, [p[1], p[2], p[4], p[5], p[4], p[5]])
    render_part(img, bell, p[0])

    # Green calyx sepals clasping the base of the drooping pink bell
    calyx_top = {
        (19, 3): m[4],
        (20, 3): m[5],
        (21, 3): m[4],
        (19, 4): m[3],
        (20, 4): m[4],
        (20, 5): m[2],
    }
    for (cx, cy), col in calyx_top.items():
        px(img, cx, cy, col)
    px(img, 19, 2, m[0])
    px(img, 20, 2, m[0])
    px(img, 21, 2, m[0])
    px(img, 18, 4, m[0])
    px(img, 19, 5, m[0])

    return img


def draw_hollow_heartwood_ring() -> Image.Image:
    """32x16: Short hollow log section opening-up like a rough oval collar, russet inner wood, thick gray rim with one missing bite."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    g = PAL["ibushi"]
    r = PAL["aka"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # 1. Ground contact shadow (indented around x=20..22 under the missing bite)
    hspan(img, 12, 29, 30, sh_soft)
    hspan(img, 13, 2, 3, sh_soft)
    hspan(img, 13, 28, 29, sh_dark)
    px(img, 30, 13, sh_soft)
    hspan(img, 13, 20, 21, sh_soft)
    px(img, 22, 13, sh_dark)
    hspan(img, 14, 4, 5, sh_soft)
    hspan(img, 14, 6, 18, sh_dark)
    px(img, 19, 14, sh_soft)
    px(img, 23, 14, sh_soft)
    hspan(img, 14, 24, 27, sh_dark)
    px(img, 28, 14, sh_soft)
    hspan(img, 15, 8, 9, sh_soft)
    hspan(img, 15, 10, 16, sh_dark)
    hspan(img, 15, 17, 18, sh_soft)

    # 2. Row-by-row 3/4 top-down rough oval collar (top plane y=1..8, craggy front face y=9..14, missing bite at x=19..23)
    # y = 1: rough top-back gray outline
    hspan(img, 1, 8, 23, g[0])
    px(img, 13, 1, (0, 0, 0, 0))  # tiny organic bark dip
    px(img, 13, 2, g[0])

    # y = 2: thick gray back rim
    hspan(img, 2, 5, 7, g[0])
    add_row_colors(
        img_map := {},
        2,
        8,
        [g[5], g[6], g[6], g[5], g[5], g[0], g[5], g[6], g[5], g[5], g[5], g[4], g[5], g[4], g[4], g[4]],
    )
    hspan(img, 2, 24, 26, g[0])

    # y = 3: wide gray rim sides + russet inner wood back ring
    hspan(img, 3, 3, 4, g[0])
    add_row_colors(
        img_map,
        3,
        5,
        [
            g[5], g[6], g[6], g[5], g[2],
            r[4], r[5], r[5], r[4], r[5], r[4], r[5], r[5], r[6], r[5], r[5], r[4],
            g[1], g[5], g[4], g[4], g[3],
        ],
    )
    hspan(img, 3, 27, 28, g[0])

    # y = 4: thick gray sides + russet inner ring + curved russet interior back wall (shaded left, lit right)
    px(img, 2, 4, g[0])
    add_row_colors(
        img_map,
        4,
        3,
        [
            g[6], g[6], g[5], g[2],
            r[5], r[4], r[0],
            r[1], r[1], r[2], r[2], r[3], r[1], r[3], r[4], r[4], r[2], r[5], r[5], r[4],
            r[0], r[4], r[3],
            g[1], g[4], g[4], g[3],
        ],
    )
    px(img, 29, 4, g[0])

    # y = 5: widest top-plane cross-section + deep hollow interior wall
    px(img, 1, 5, g[0])
    add_row_colors(
        img_map,
        5,
        2,
        [
            g[6], g[6], g[5], g[4],
            r[0], r[5], r[4], r[0],
            r[1], r[1], r[1], r[2], r[2], r[1], r[3], r[3], r[4], r[2], r[4], r[5], r[3],
            r[0], r[4], r[3],
            g[1], g[4], g[4], g[3], g[2],
        ],
    )
    px(img, 30, 5, g[0])

    # y = 6: hollow floor dark shadow + start of front-right missing bite notch at x=20..22
    px(img, 1, 6, g[0])
    add_row_colors(
        img_map,
        6,
        2,
        [
            g[5], g[6], g[5], g[4], g[2],
            r[5], r[4], r[3],
            r[0], sh_dark, sh_dark, sh_dark, sh_dark, sh_dark, sh_dark, sh_dark, sh_dark, r[0],
            sh_dark, sh_dark, r[0],  # x=20..22 missing bite opening into hollow cavity
            r[5], r[4], r[3],        # x=23..25 lit russet right face of bite
            g[1], g[4], g[3], g[2],
        ],
    )
    px(img, 30, 6, g[0])

    # y = 7: front russet inner wood ring (x=8..18) interrupted by missing bite (x=19..22)
    px(img, 1, 7, g[0])
    add_row_colors(
        img_map,
        7,
        2,
        [
            g[4], g[5], g[5], g[6], g[5], g[2],
            r[4], r[5], r[5], r[5], r[4], r[5], r[4], r[4], r[3], r[3], r[0],
            r[1],                    # x=19 shaded left broken russet edge of bite
            sh_dark, sh_dark,        # x=20..21 deep missing bite gap
            r[6], r[5],              # x=22..23 bright top-left-lit broken russet wood
            g[5], g[4],              # x=24..25 broken gray rim cross-section
            g[3], g[3], g[2], g[1],
        ],
    )
    px(img, 30, 7, g[0])

    # y = 8: thick front gray top rim (x=5..17) broken cleanly by the missing bite (x=19..22)
    px(img, 1, 8, g[0])
    add_row_colors(
        img_map,
        8,
        2,
        [
            g[4], g[5], g[4], g[6], g[6], g[5], g[5], g[6], g[5], g[5], g[4], g[5], g[4], g[4], g[4], g[3],
            g[1],                    # x=18 broken gray corner
            r[2],                    # x=19 shaded broken russet wood
            r[0], sh_dark,           # x=20..21 open bite gap
            r[5], r[4],              # x=22..23 lit broken russet wood
            g[5], g[4],              # x=24..25 lit broken gray rim
            g[3], g[2], g[2], g[1],
        ],
    )
    px(img, 30, 8, g[0])

    # y = 9: upper front vertical bark face + deep bite walls exposing russet inner wood
    px(img, 2, 9, g[0])
    add_row_colors(
        img_map,
        9,
        3,
        [
            g[4], g[5], g[3], g[4], g[2], g[3], g[2], g[3], g[1], g[3], g[2], g[3], g[2], g[2], g[2],
            g[1],                    # x=18 gray bark edge
            r[1],                    # x=19 shaded russet bite wall
            r[0], r[2],              # x=20..21 deep bite notch
            r[5],                    # x=22 lit russet bite wall
            g[5], g[3],              # x=23..24 lit gray bark bite edge
            g[2], g[1], g[2], g[1],
        ],
    )
    px(img, 29, 9, g[0])

    # y = 10: craggy vertical front gray bark face + jagged russet sill inside the bite
    px(img, 2, 10, g[0])
    add_row_colors(
        img_map,
        10,
        3,
        [
            g[4], g[4], g[2], g[4], g[5], g[3], g[4], g[2], g[3], g[4], g[3], g[1], g[3], g[3], g[2],
            g[1],                    # x=18
            r[0],                    # x=19 russet dark crease
            r[3], r[4],              # x=20..21 jagged chewed russet wood sill
            r[3],                    # x=22 russet right wall base
            g[4], g[2], g[2], g[1], g[2], g[1],
        ],
    )
    px(img, 29, 10, g[0])

    # y = 11: lower front bark face + bite base
    px(img, 3, 11, g[0])
    add_row_colors(
        img_map,
        11,
        4,
        [
            g[3], g[4], g[2], g[3], g[4], g[3], g[3], g[1], g[3], g[3], g[2], g[1], g[2], g[2],
            g[1], g[0],
            r[1], r[2], r[0],        # x=20..22 russet lower bite sill & outline
            g[3], g[2], g[1], g[1], g[1],
        ],
    )
    px(img, 28, 11, g[0])

    # y = 12: bottom bevel of bark face + upward indent outline of the missing bite (r[0] at x=20..21)
    hspan(img, 12, 4, 5, g[0])
    add_row_colors(
        img_map,
        12,
        6,
        [
            g[3], g[2], g[3], g[3], g[2], g[1], g[2], g[2], g[2], g[1], g[2], g[1], g[1],
            g[0],
            r[0], r[0],              # x=20..21 russet outline at bottom of missing bite
            g[0],
            g[2], g[1], g[1],
        ],
    )
    hspan(img, 12, 26, 27, g[0])

    # y = 13: lower front curvature interrupted by indented bite notch at x=20..22
    hspan(img, 13, 6, 8, g[0])
    add_row_colors(
        img_map,
        13,
        9,
        [g[2], g[2], g[1], g[2], g[1], g[2], g[1], g[1], g[1], g[0], g[0]],
    )
    hspan(img, 13, 23, 25, g[0])

    # y = 14: front-most bottom gray bark outline
    hspan(img, 14, 9, 18, g[0])

    for (x, y), col in img_map.items():
        px(img, x, y, col)

    return img


def draw_sprawling_wild_melon() -> Image.Image:
    """32x16: Two ribbed yellow melons of different sizes at opposite ends of a short S-shaped vine with one broad leaf between them."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    yl = PAL["yellow"]
    f = PAL["foliage"]
    m = PAL["moss"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["asphalt"][1]

    # 1. Soft opaque contact shadows under both melons and the low trough of the S-vine
    # Left large melon shadow
    hspan(img, 13, 10, 11, sh_dark)
    px(img, 3, 14, sh_soft)
    hspan(img, 14, 4, 9, sh_dark)
    px(img, 10, 14, sh_soft)
    # Vine trough shadow
    px(img, 13, 14, sh_soft)
    hspan(img, 14, 14, 15, sh_dark)
    px(img, 16, 14, sh_soft)
    # Right smaller melon shadow
    hspan(img, 13, 29, 30, sh_dark)
    px(img, 24, 14, sh_soft)
    hspan(img, 14, 25, 28, sh_dark)
    px(img, 29, 14, sh_soft)

    # 2. Short S-shaped vine connecting left large melon (x=11, y=9) -> trough (14..15, 13) -> crest (21..22, 5) -> small melon (23, 7)
    vine = {
        (11, 9): m[4], (11, 10): m[2],
        (12, 10): m[4], (12, 11): m[2],
        (13, 11): m[4], (13, 12): m[2],
        (14, 12): m[5], (14, 13): m[2],
        (15, 12): m[5], (15, 13): m[2],
        (16, 11): m[4], (16, 12): m[2],
        (17, 10): m[4], (17, 11): m[2],
        (18, 8): m[4], (18, 9): m[3], (18, 10): m[1],
        (19, 7): m[4], (19, 8): m[2],
        (20, 6): m[5], (20, 7): m[3],
        (21, 5): m[5], (21, 6): m[3],
        (22, 5): m[5], (22, 6): m[2],
        (23, 6): m[4], (23, 7): m[2],
        # Short petiole joining the single broad leaf into the middle inflection of the S-vine
        (16, 8): m[4], (17, 9): m[3],
    }
    render_part(img, vine, m[0])

    # 3. Single broad leaf between the two melons (x=12..20, y=1..8 in 3/4 top-down view)
    leaf = {}
    add_row_colors(leaf, 2, 14, [f[6], f[6], f[5], f[5], f[4]])
    add_row_colors(leaf, 3, 13, [f[6], f[6], f[5], f[5], f[5], f[4], f[3]])
    add_row_colors(leaf, 4, 13, [f[5], f[5], f[6], f[6], f[4], f[4], f[3]])
    add_row_colors(leaf, 5, 13, [f[4], f[4], f[5], f[6], f[3], f[3]])
    add_row_colors(leaf, 6, 13, [f[3], f[3], f[4], f[4], f[2]])
    add_row_colors(leaf, 7, 14, [f[2], f[2], f[1]])
    render_part(img, leaf, f[0])
    # Re-affirm clean petiole bridge pixel from leaf base to vine
    px(img, 16, 8, m[4])
    px(img, 17, 9, m[3])

    # 4. Large ribbed yellow melon on the left end (11x12 px: x=1..11, y=2..13, 4 plump lobes with 3 meridian rib grooves)
    big_melon = {}
    add_row_colors(big_melon, 3, 4, [yl[4], yl[5], yl[3], yl[5], yl[4]])
    add_row_colors(big_melon, 4, 3, [yl[5], yl[5], yl[4], yl[2], yl[4], yl[4], yl[3]])
    add_row_colors(big_melon, 5, 2, [yl[4], yl[5], yl[3], yl[5], yl[4], yl[2], yl[4], yl[3], yl[2]])
    add_row_colors(big_melon, 6, 2, [yl[4], yl[4], yl[2], yl[4], yl[4], yl[2], yl[4], yl[3], yl[2]])
    add_row_colors(big_melon, 7, 2, [yl[3], yl[4], yl[2], yl[4], yl[3], yl[2], yl[3], yl[3], yl[1]])
    add_row_colors(big_melon, 8, 2, [yl[3], yl[3], yl[2], yl[4], yl[3], yl[1], yl[3], yl[2], yl[2]])
    add_row_colors(big_melon, 9, 2, [yl[3], yl[3], yl[1], yl[3], yl[3], yl[1], yl[2], yl[2], yl[1]])
    add_row_colors(big_melon, 10, 2, [yl[2], yl[3], yl[1], yl[3], yl[2], yl[1], yl[2], yl[1], yl[1]])
    add_row_colors(big_melon, 11, 3, [yl[2], yl[1], yl[2], yl[2], yl[1], yl[1], yl[1]])
    add_row_colors(big_melon, 12, 4, [yl[1], yl[2], yl[1], yl[1], yl[1]])
    render_part(img, big_melon, yl[0])

    # Green stem peduncle button connecting large melon to left end of S-vine
    px(img, 10, 8, m[4])
    px(img, 10, 9, m[2])
    px(img, 11, 8, m[0])
    px(img, 11, 9, m[4])
    px(img, 11, 10, m[2])

    # 5. Smaller ribbed yellow melon on the right end (8x8 px: x=23..30, y=6..13, 3 plump lobes with 2 meridian rib grooves)
    small_melon = {}
    add_row_colors(small_melon, 7, 25, [yl[5], yl[3], yl[5], yl[4]])
    add_row_colors(small_melon, 8, 24, [yl[4], yl[5], yl[2], yl[4], yl[2], yl[3]])
    add_row_colors(small_melon, 9, 24, [yl[4], yl[4], yl[2], yl[4], yl[1], yl[3]])
    add_row_colors(small_melon, 10, 24, [yl[3], yl[3], yl[1], yl[3], yl[1], yl[2]])
    add_row_colors(small_melon, 11, 24, [yl[2], yl[3], yl[1], yl[2], yl[1], yl[1]])
    add_row_colors(small_melon, 12, 25, [yl[2], yl[1], yl[2], yl[1]])
    render_part(img, small_melon, yl[0])

    # Green stem button connecting smaller melon to right end of S-vine
    px(img, 24, 7, m[4])
    px(img, 24, 8, m[2])
    px(img, 23, 6, m[4])
    px(img, 23, 7, m[3])
    px(img, 23, 8, m[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w_px, h_px = img.size
    for y in range(h_px):
        for x in range(w_px):
            r_c, g_c, b_c, a_c = img.getpixel((x, y))
            if a_c not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a_c} at ({x}, {y})")
            if a_c == 255 and (r_c, g_c, b_c) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r_c:02x}{g_c:02x}{b_c:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-foxglove-seed-spike", (32, 32), draw_foxglove_seed_spike),
        ("fa-hollow-heartwood-ring", (32, 16), draw_hollow_heartwood_ring),
        ("fa-sprawling-wild-melon", (32, 16), draw_sprawling_wild_melon),
    ]

    for sprite_id, expected_size, builder in sprites:
        sprite_img = builder()
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()