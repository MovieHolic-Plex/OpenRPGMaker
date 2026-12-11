import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for shades in C.values() for (r, g, b, _) in shades}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def draw_horn_back_settle() -> Image.Image:
    """48x32: Broad oak settle with coiled brass hunting horn fitted into its back, flared bell projecting over right arm."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = C["wood"]
    yl = C["yellow"]
    og = C["orange"]
    st = C["steel"]
    sh_dark = C["ink"][0]
    sh_soft = C["asphalt"][1]

    # 1. Soft grounded contact shadow (opaque only)
    hline(img, 3, 40, 30, sh_dark)
    px(img, 2, 30, sh_soft)
    px(img, 41, 30, sh_soft)
    hline(img, 11, 32, 29, sh_dark)

    # 2. High backrest top rail (3/4 visible top plane y=2..4) and stile finials
    # Left post finial (x=3..6, y=1..4)
    hline(img, 4, 5, 0, w[0])
    px(img, 3, 1, w[0])
    px(img, 4, 1, w[6])
    px(img, 5, 1, w[5])
    px(img, 6, 1, w[0])
    for y in (2, 3, 4):
        px(img, 3, y, w[0])
        px(img, 4, y, w[6] if y == 2 else w[5])
        px(img, 5, y, w[5] if y == 2 else w[4])
        px(img, 6, y, w[2])

    # Right post finial (x=37..40, y=1..4)
    hline(img, 38, 39, 0, w[0])
    px(img, 37, 1, w[0])
    px(img, 38, 1, w[5])
    px(img, 39, 1, w[4])
    px(img, 40, 1, w[0])
    for y in (2, 3, 4):
        px(img, 37, y, w[2])
        px(img, 38, y, w[4])
        px(img, 39, y, w[3])
        px(img, 40, y, w[0])

    # Top plane of oak backrest rail (x=7..36, y=1..4)
    hline(img, 7, 36, 1, w[0])
    hline(img, 7, 26, 2, w[5])
    hline(img, 27, 36, 2, w[4])
    hline(img, 7, 24, 3, w[6])
    hline(img, 25, 36, 3, w[5])
    hline(img, 7, 28, 4, w[4])
    hline(img, 29, 36, 4, w[3])

    # 3. Backrest front face (x=3..40, y=5..14)
    for y in range(5, 15):
        # Left post
        px(img, 3, y, w[0])
        px(img, 4, y, w[5])
        px(img, 5, y, w[4])
        px(img, 6, y, w[2])
        # Right post
        px(img, 37, y, w[2])
        px(img, 38, y, w[4])
        px(img, 39, y, w[3])
        px(img, 40, y, w[0])

    # Upper backrest rail seam
    hline(img, 7, 36, 5, w[3])

    # Left fielded panel (x=7..13, y=6..14)
    fill_rect(img, 7, 6, 13, 14, w[2])
    hline(img, 7, 13, 6, w[1])
    vline(img, 7, 6, 14, w[1])
    fill_rect(img, 8, 7, 12, 13, w[3])
    hline(img, 8, 11, 7, w[4])
    vline(img, 8, 7, 12, w[4])

    # Center-left vertical stile (x=14..15, y=5..14)
    vline(img, 14, 5, 14, w[4])
    vline(img, 15, 5, 14, w[3])

    # Recessed dark oak horn-mount panel (x=16..36, y=6..14)
    fill_rect(img, 16, 6, 36, 14, w[2])
    hline(img, 16, 36, 6, w[1])
    vline(img, 16, 6, 14, w[1])
    # Subtle vertical oak grain in recessed panel
    for gx in (20, 26, 31, 35):
        vline(img, gx, 7, 14, w[1])
    vline(img, 18, 7, 13, w[3])

    # 4. Bench seat top plane (3/4 view, 7px deep: x=7..36, y=15..21)
    hline(img, 7, 36, 15, w[1])  # shadow crease under backrest
    fill_rect(img, 7, 16, 36, 20, w[5])
    # Bright top-left / front-left lit oak planks
    hline(img, 10, 27, 17, w[6])
    hline(img, 10, 29, 19, w[6])
    hline(img, 9, 28, 20, w[6])
    # Horizontal plank seam across seat
    hline(img, 7, 30, 18, w[3])
    hline(img, 31, 36, 18, w[2])
    # Cast shadow from left armrest (top-left light casts slightly right-down)
    vline(img, 7, 16, 20, w[2])
    vline(img, 8, 16, 20, w[3])
    # Right side shading & shadow under horn bell
    fill_rect(img, 33, 16, 36, 17, w[2])
    vline(img, 34, 18, 20, w[4])
    vline(img, 35, 18, 20, w[3])
    vline(img, 36, 18, 20, w[2])
    # Overhanging front bullnose lip of seat (y=21)
    hline(img, 7, 8, 21, w[4])
    hline(img, 9, 25, 21, w[6])
    hline(img, 26, 33, 21, w[5])
    hline(img, 34, 36, 21, w[3])

    # 5. Enclosed oak chest base / front apron (x=7..36, y=22..29)
    hline(img, 7, 36, 22, w[1])  # deep shadow under seat bullnose
    fill_rect(img, 7, 23, 36, 28, w[3])
    # Vertical stiles with top-left catchlight
    for sx in (7, 16, 26, 35):
        vline(img, sx, 23, 28, w[4] if sx < 30 else w[3])
        vline(img, sx + 1, 23, 28, w[3] if sx < 30 else w[2])

    # Three recessed chest panels
    panels = [(9, 15, w[3], w[4]), (18, 25, w[3], w[4]), (28, 34, w[2], w[3])]
    for px1, px2, p_fill, p_hi in panels:
        fill_rect(img, px1, 23, px2, 27, w[2])
        hline(img, px1, px2, 23, w[1])
        vline(img, px1, 23, 27, w[1])
        fill_rect(img, px1 + 1, 24, px2 - 1, 26, p_fill)
        px(img, px1 + 1, 24, p_hi)
        px(img, px1 + 2, 24, p_hi)

    # Bottom rail & bracket foot cutouts
    hline(img, 7, 22, 28, w[3])
    hline(img, 23, 36, 28, w[2])
    hline(img, 11, 32, 28, w[0])  # bottom outline above toe-kick shadow
    hline(img, 7, 10, 29, w[0])
    hline(img, 33, 36, 29, w[0])

    # 6. Left armrest & side wing (x=2..7, y=10..29)
    hline(img, 3, 6, 10, w[0])
    for y in range(11, 18):
        px(img, 2, y, w[0])
        px(img, 3, y, w[6])
        px(img, 4, y, w[6] if y > 13 else w[5])
        px(img, 5, y, w[5])
        px(img, 6, y, w[4])
        px(img, 7, y, w[1])
    # Front scroll knuckle of left arm (y=18..19)
    px(img, 2, 18, w[0])
    hline(img, 3, 5, 18, w[6])
    px(img, 6, 18, w[5])
    px(img, 7, 18, w[1])
    px(img, 2, 19, w[0])
    hline(img, 3, 5, 19, w[3])
    px(img, 6, 19, w[2])
    px(img, 7, 19, w[1])
    # Front post of left arm (y=20..29)
    for y in range(20, 29):
        px(img, 3, y, w[0])
        px(img, 4, y, w[4])
        px(img, 5, y, w[3])
        px(img, 6, y, w[2])
        px(img, 7, y, w[1])
    hline(img, 3, 7, 29, w[0])

    # 7. Right armrest & side wing (x=36..41, y=14..29)
    for y in range(14, 18):
        px(img, 36, y, w[1])
        # Back portion shaded by overhanging brass horn bell; front knuckle catches light
        if y <= 16:
            px(img, 37, y, w[2])
            px(img, 38, y, w[2])
            px(img, 39, y, w[1])
            px(img, 40, y, w[1])
        else:
            px(img, 37, y, w[5])
            px(img, 38, y, w[5])
            px(img, 39, y, w[4])
            px(img, 40, y, w[3])
        px(img, 41, y, w[0])
    # Front scroll knuckle of right arm (y=18..19)
    px(img, 36, 18, w[1])
    hline(img, 37, 38, 18, w[5])
    hline(img, 39, 40, 18, w[4])
    px(img, 41, 18, w[0])
    px(img, 36, 19, w[1])
    hline(img, 37, 39, 19, w[2])
    px(img, 40, 19, w[1])
    px(img, 41, 19, w[0])
    # Front post of right arm (y=20..29)
    for y in range(20, 29):
        px(img, 36, y, w[2])
        px(img, 37, y, w[3])
        px(img, 38, y, w[2])
        px(img, 39, y, w[1])
        px(img, 40, y, w[0])
    hline(img, 36, 40, 29, w[0])

    # 8. Coiled brass hunting horn fitted into backrest, flared bell projecting over right arm
    # 8a. Circular coiled loop centered at (24.0, 9.0), leaving dark oak center window open
    cx, cy = 24.0, 9.0
    for y in range(3, 16):
        for x in range(17, 32):
            dx = (x - cx) / 1.12
            dy = y - cy
            d = math.hypot(dx, dy)
            if d < 1.95:
                continue  # recessed oak center visible through coil
            elif d < 2.88:
                px(img, x, y, yl[0])  # inner dark bronze outline
            elif d <= 4.78:
                dr = (d - 3.83) / 0.95
                nx = (dx / d) * dr
                ny = (dy / d) * dr
                lit = -0.65 * nx - 0.65 * ny - 0.25 * (dx / 5.0) - 0.25 * (dy / 5.0)
                if lit > 0.62:
                    col = yl[5]
                elif lit > 0.22:
                    col = yl[4]
                elif lit > -0.18:
                    col = yl[3]
                elif lit > -0.55:
                    col = yl[2]
                else:
                    col = yl[1]
                px(img, x, y, col)
            elif d <= 5.66:
                px(img, x, y, yl[0])  # outer dark bronze outline

    # Subtle double-coil overlap seam line
    px(img, 20, 7, yl[1])
    px(img, 28, 11, yl[1])

    # 8b. Mouthpiece & leadpipe emerging on left (x=11..19, y=9..13)
    # Mouthpiece cup (x=11..13, y=9..12)
    hline(img, 11, 12, 9, yl[0])
    px(img, 10, 10, yl[0])
    px(img, 11, 10, yl[5])
    px(img, 12, 10, yl[4])
    px(img, 10, 11, yl[0])
    px(img, 11, 11, yl[3])
    px(img, 12, 11, yl[2])
    hline(img, 11, 12, 12, yl[0])
    # Leadpipe connecting smoothly into lower-left of coil (x=13..19)
    hline(img, 13, 17, 10, yl[0])
    hline(img, 13, 16, 11, yl[5])
    hline(img, 17, 19, 11, yl[4])
    hline(img, 13, 17, 12, yl[3])
    hline(img, 18, 19, 12, yl[2])
    hline(img, 13, 18, 13, yl[0])

    # 8c. Two wrought-steel mounting clasps fitting the horn coil into the oak back
    # Top clasp (x=24, y=3..7)
    px(img, 24, 3, st[0])
    px(img, 24, 4, st[5])
    px(img, 24, 5, st[4])
    px(img, 24, 6, st[2])
    px(img, 24, 7, st[0])
    # Bottom clasp (x=24, y=11..15)
    px(img, 24, 11, st[0])
    px(img, 24, 12, st[4])
    px(img, 24, 13, st[3])
    px(img, 24, 14, st[1])
    px(img, 24, 15, st[0])

    # 8d. Bell branch & wide flared trumpet bell projecting right over the right arm (x=29..46)
    # Seamless exit neck (x=29..36, y=9..13)
    hline(img, 30, 36, 9, yl[0])
    hline(img, 29, 32, 10, yl[4])
    hline(img, 33, 36, 10, yl[5])
    hline(img, 29, 36, 11, yl[3])
    hline(img, 29, 36, 12, yl[2])
    hline(img, 30, 36, 13, yl[0])
    # Brass ferrule collar ring at x=33
    px(img, 33, 10, yl[5])
    px(img, 33, 11, yl[4])
    px(img, 33, 12, yl[1])

    # Widening bell throat crossing right post/arm (x=37..38, y=8..14)
    for x in (37, 38):
        px(img, x, 8, yl[0])
        px(img, x, 9, yl[5])
        px(img, x, 10, yl[4])
        px(img, x, 11, yl[3])
        px(img, x, 12, yl[2])
        px(img, x, 13, yl[1])
        px(img, x, 14, yl[0])

    # Flaring bell cone over right arm (x=39..40, y=7..15)
    for x in (39, 40):
        px(img, x, 7, yl[0])
        px(img, x, 8, yl[5])
        px(img, x, 9, yl[4])
        px(img, x, 10, yl[4])
        px(img, x, 11, yl[3])
        px(img, x, 12, yl[2])
        px(img, x, 13, yl[2])
        px(img, x, 14, yl[1])
        px(img, x, 15, yl[0])

    # Wide flare extending past right arm outer edge (x=41..42, y=6..16)
    for x in (41, 42):
        px(img, x, 6, yl[0])
        px(img, x, 7, yl[5])
        px(img, x, 8, yl[4])
        px(img, x, 9, yl[4])
        px(img, x, 10, yl[3])
        px(img, x, 11, yl[3])
        px(img, x, 12, yl[2])
        px(img, x, 13, yl[2])
        px(img, x, 14, yl[1])
        px(img, x, 15, yl[1])
        px(img, x, 16, yl[0])

    # 3/4 Oval bell rim & resonant dark inner throat (x=43..46, y=6..16)
    # Near rolled brass bead (x=43)
    px(img, 43, 6, yl[0])
    px(img, 43, 7, yl[5])
    px(img, 43, 8, yl[5])
    px(img, 43, 9, yl[5])
    px(img, 43, 10, yl[4])
    px(img, 43, 11, yl[4])
    px(img, 43, 12, yl[3])
    px(img, 43, 13, yl[3])
    px(img, 43, 14, yl[2])
    px(img, 43, 15, yl[2])
    px(img, 43, 16, yl[0])

    # Open bell interior (x=44..45)
    for x in (44, 45):
        px(img, x, 6, yl[0])
        px(img, x, 7, yl[4] if x == 44 else yl[3])
        px(img, x, 8, og[1])
        px(img, x, 9, og[1])
        px(img, x, 10, og[2])
        px(img, x, 11, og[2])
        px(img, x, 12, yl[2])
        px(img, x, 13, yl[3] if x == 44 else yl[2])
        px(img, x, 14, yl[3] if x == 44 else yl[2])
        px(img, x, 15, yl[2] if x == 44 else yl[0])
        if x == 44:
            px(img, x, 16, yl[0])

    # Far outer edge of oval bell mouth (x=46)
    vline(img, 46, 7, 14, yl[0])

    return img


def draw_saddle_soap_block() -> Image.Image:
    """32x16: Large amber block of saddle soap filling an open oval bentwood box, scooped hollow on top, lid tucked under left end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    sw = C["straw"]
    cr = C["cream"]
    og = C["orange"]
    st = C["steel"]
    sh_dark = C["ink"][0]
    sh_soft = C["asphalt"][1]

    # 1. Tucked oval bentwood lid under the left end (x=1..14, y=6..13)
    lid_mask = set()
    lid_top_mask = set()
    lcx, lcy, lrx, lry = 8.0, 8.6, 6.8, 2.5
    for y in range(5, 14):
        for x in range(1, 15):
            # Top oval of lid
            if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                lid_mask.add((x, y))
                lid_top_mask.add((x, y))
            # Extruded vertical bentwood rim wall (2.7px downward)
            else:
                for dy in (1.0, 1.8, 2.6):
                    if ((x - lcx) / lrx) ** 2 + ((y - dy - lcy) / lry) ** 2 <= 1.0:
                        lid_mask.add((x, y))
                        break

    for (x, y) in lid_mask:
        is_border = any((x + dx, y + dy) not in lid_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            px(img, x, y, sw[0])
        elif (x, y) in lid_top_mask:
            # Visible flat top of tucked lid, shaded on right where soap box overhangs
            if x <= 4:
                px(img, x, y, cr[5] if y <= 8 else sw[5])
            elif x <= 6:
                px(img, x, y, sw[4])
            elif x == 7:
                px(img, x, y, sw[2])
            else:
                px(img, x, y, sw[1])
        else:
            # Front bentwood band of tucked lid
            if x <= 4:
                px(img, x, y, sw[4])
            elif x <= 6:
                px(img, x, y, sw[3])
            elif x <= 8:
                px(img, x, y, sw[2])
            else:
                px(img, x, y, sw[1])

    # Small tack on visible left bentwood band of lid
    px(img, 5, 11, st[1])

    # 2. Main open oval bentwood box + large amber soap block (x=7..30, y=1..13)
    # Left end rests slightly propped on the tucked lid; right end sits directly on ground
    bcx = 18.6
    brx = 11.5
    bry = 4.0

    def box_cy(x: int) -> float:
        return 4.55 + 0.065 * (x - 8)

    def wall_drop(x: int) -> float:
        # Slightly shallower drop on far left where box sits atop lid, full drop on right
        if x < 11:
            return 3.2
        elif x < 14:
            return 3.6
        return 3.9

    box_mask = set()
    top_oval_mask = set()
    soap_mask = set()

    for y in range(1, 14):
        for x in range(7, 31):
            cy = box_cy(x)
            # Amber soap slightly crowns 0.35px above back bentwood rim
            if ((x - bcx) / 10.3) ** 2 + ((y - (cy - 0.35)) / 3.45) ** 2 <= 1.0:
                soap_mask.add((x, y))
                box_mask.add((x, y))
                top_oval_mask.add((x, y))
            if ((x - bcx) / brx) ** 2 + ((y - cy) / bry) ** 2 <= 1.0:
                box_mask.add((x, y))
                top_oval_mask.add((x, y))
            else:
                wd = wall_drop(x)
                steps = (0.8, 1.6, 2.4, 3.2, wd)
                for dy in steps:
                    if dy <= wd and ((x - bcx) / brx) ** 2 + ((y - dy - cy) / bry) ** 2 <= 1.0:
                        box_mask.add((x, y))
                        break

    for (x, y) in box_mask:
        cy = box_cy(x)
        is_border = any((x + dx, y + dy) not in box_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            # Top amber crown uses dark amber outline orange[0]; bentwood uses straw[0]
            if (x, y) in soap_mask and y <= cy - 2.3 and 11 <= x <= 26:
                px(img, x, y, og[0])
            else:
                px(img, x, y, sw[0])
        elif (x, y) in soap_mask:
            # Check concave scooped hollow centered on top of amber block
            ux = (x - 18.8) / 6.2
            uy = (y - (cy - 0.25)) / 2.05
            r2 = ux * ux + uy * uy
            if r2 <= 1.0:
                # Concave scooped depression: top-left inner wall shaded, bottom-right inner slope catches light
                scoop_lit = 0.45 * ux + 0.78 * uy
                if scoop_lit < -0.32:
                    col = og[1]
                elif scoop_lit < 0.08:
                    col = og[2]
                elif scoop_lit < 0.42:
                    col = og[3]
                elif scoop_lit < 0.70:
                    col = og[4]
                else:
                    col = og[5]
                px(img, x, y, col)
            else:
                # Convex outer crown of amber soap block
                cx_norm = (x - bcx) / 10.3
                cy_norm = (y - (cy - 0.35)) / 3.45
                crown_lit = -0.45 * cx_norm - 0.75 * cy_norm
                if crown_lit > 0.52:
                    col = og[5]
                elif crown_lit > 0.12:
                    col = og[4]
                elif crown_lit > -0.38:
                    col = og[3]
                else:
                    col = og[2]
                px(img, x, y, col)
        elif (x, y) in top_oval_mask:
            # Pale steamed bentwood top rim framing the amber soap block
            if x <= 14:
                px(img, x, y, cr[5])
            elif x <= 23:
                px(img, x, y, sw[5])
            else:
                px(img, x, y, sw[4])
        else:
            # Curved front vertical bentwood wall of open box
            if x <= 11:
                col = sw[5] if y <= 9 else sw[4]
            elif x <= 17:
                col = sw[4] if y <= 10 else sw[3]
            elif x <= 23:
                col = sw[3] if y <= 11 else sw[2]
            elif x <= 27:
                col = sw[2]
            else:
                col = sw[1]
            px(img, x, y, col)

    # Classic bentwood tapered finger-lap seam & copper/iron tacks on front band
    px(img, 19, 10, sw[1])
    px(img, 20, 11, sw[1])
    px(img, 21, 12, sw[1])
    px(img, 18, 10, sw[4])
    px(img, 19, 11, sw[4])
    px(img, 17, 10, st[1])
    px(img, 18, 12, st[1])

    # 3. Ground contact shadow under tucked lid & box base (opaque pixels only)
    for x in range(2, 30):
        # Find lowest opaque pixel in column x
        lowest_y = -1
        for y in range(15, -1, -1):
            if img.getpixel((x, y))[3] == 255:
                lowest_y = y
                break
        if 0 < lowest_y < 15:
            sh = sh_soft if x in (2, 29) else sh_dark
            px(img, x, lowest_y + 1, sh)

    return img


def draw_hare_statue() -> Image.Image:
    """32x32: Honey-colored wooden hare statue on integral square plinth, long ears folded along back, broad chisel facets."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fw = C["floorwood"]
    hi = C["orange"][5]  # crisp golden-honey specular chisel edge
    sh_dark = C["ink"][0]
    sh_soft = C["asphalt"][1]

    # 1. Soft grounded contact shadow under plinth (y=30)
    hline(img, 5, 26, 30, sh_dark)
    px(img, 4, 30, sh_soft)
    px(img, 27, 30, sh_soft)
    px(img, 28, 29, sh_soft)

    # 2. Integral square wooden plinth in 3/4 top-down view (x=4..27, y=18..29)
    # Back edge & top plane (y=18..23)
    hline(img, 5, 26, 18, fw[0])
    for y in range(19, 24):
        px(img, 4, y, fw[0])
        px(img, 27, y, fw[0])
        for x in range(5, 27):
            if x <= 14:
                col = fw[5]
            elif x <= 22:
                col = fw[4]
            else:
                col = fw[3]
            px(img, x, y, col)

    # Cast shadow of hare across right/bottom-right of plinth top plane
    hline(img, 10, 24, 21, fw[1])
    px(img, 25, 21, fw[2])
    hline(img, 12, 16, 22, fw[2])
    hline(img, 17, 23, 22, fw[1])
    hline(img, 24, 25, 22, fw[2])
    hline(img, 19, 24, 23, fw[2])

    # Crisp chiselled front bevel of square plinth (y=24)
    px(img, 4, 24, fw[0])
    hline(img, 5, 15, 24, hi)
    hline(img, 16, 22, 24, fw[5])
    hline(img, 23, 26, 24, fw[4])
    px(img, 27, 24, fw[0])

    # Faceted front vertical face of integral plinth (y=25..28)
    for y in range(25, 28):
        px(img, 4, y, fw[0])
        # 4 flat whittled chisel planes across front face
        hline(img, 5, 10, y, fw[4])
        if y <= 26:
            px(img, 5, y, fw[5])
        hline(img, 11, 16, y, fw[3])
        if y == 25:
            hline(img, 11, 13, y, fw[4])
        hline(img, 17, 22, y, fw[2])
        if y == 25:
            hline(img, 17, 18, y, fw[3])
        hline(img, 23, 26, y, fw[1])
        px(img, 27, y, fw[0])

    # Chamfered lower plinth skirt (y=28) & bottom outline (y=29)
    px(img, 4, 28, fw[0])
    hline(img, 5, 11, 28, fw[3])
    hline(img, 12, 19, 28, fw[2])
    hline(img, 20, 26, 28, fw[1])
    px(img, 27, 28, fw[0])
    hline(img, 4, 27, 29, fw[0])

    # 3. Honey-colored carved wooden hare statue (y=2..21)
    # Explicit row-by-row planar woodcarving map:
    # 0=fw[0], 1=fw[1], 2=fw[2], 3=fw[3], 4=fw[4], 5=fw[5], 6=hi
    palette_map = {
        "0": fw[0],
        "1": fw[1],
        "2": fw[2],
        "3": fw[3],
        "4": fw[4],
        "5": fw[5],
        "6": hi,
    }

    rows = [
        # y, start_x, pixel string
        (2, 14, "0000000"),
        (3, 10, "0000555555500"),
        (4, 8, "066524444444430"),
        (5, 7, "0665511111111100"),
        (6, 6, "055014466666555440"),
        (7, 5, "05546544333333344430"),
        (8, 5, "04444432111113311110"),
        (9, 5, "03333326655554444430"),
        (10, 6, "02222655554444444430"),
        (11, 7, "0006555554444454430"),
        (12, 7, "0555555544444544420"),
        (13, 7, "0555444333332544420"),
        (14, 7, "0444443333325444220"),
        (15, 7, "04444333333244442240"),
        (16, 7, "04442333322222222140"),
        (17, 7, "04144222222222211130"),
        (18, 7, "55144222222222111110"),
        (19, 7, "541441111133311111"),
        (20, 7, "22553111143331111"),
        (21, 9, "221"),
    ]

    for y, start_x, s in rows:
        for i, ch in enumerate(s):
            px(img, start_x + i, y, palette_map[ch])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-horn-back-settle", (48, 32), draw_horn_back_settle()),
        ("fa-lodge-saddle-soap-block", (32, 16), draw_saddle_soap_block()),
        ("fa-lodge-hare-statue", (32, 32), draw_hare_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()