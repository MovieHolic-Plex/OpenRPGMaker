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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


ALLOWED_RGBS = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, rgba)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def outline_4conn(img: Image.Image, region: set[tuple[int, int]], outline_rgba: tuple[int, int, int, int]) -> None:
    for x, y in region:
        if (x - 1, y) not in region or (x + 1, y) not in region or (x, y - 1) not in region or (x, y + 1) not in region:
            put(img, x, y, outline_rgba)


def draw_rye_loaf(img: Image.Image, cx: float, front_cy: float, length: int, rx: float, ry: float) -> None:
    # 3/4 cylindrical dark rye loaf receding backward-upward, with pale cut end facing forward
    body_pts: set[tuple[int, int]] = set()
    for step in range(length, -1, -1):
        scy = front_cy - step
        for y in range(int(scy - ry - 2), int(scy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                dx = (x - cx) / rx
                dy = (y - scy) / ry
                if dx * dx + dy * dy <= 1.0:
                    body_pts.add((x, y))

    for x, y in body_pts:
        dx = (x - cx) / rx
        rel_y = y - (front_cy - length)
        if dx < -0.45:
            shade = col("darkwood", 4)
        elif dx < 0.05:
            shade = col("cha", 4) if rel_y < length * 0.7 else col("darkwood", 5)
        elif dx < 0.48:
            shade = col("darkwood", 3)
        else:
            shade = col("darkwood", 2)
        put(img, x, y, shade)

    outline_4conn(img, body_pts, col("darkwood", 0))

    # Flour-dusted diagonal baker's score slashes across top of rye log
    ix = int(round(cx))
    iy_top = int(round(front_cy - length + 2))
    for k in range(3):
        if (ix - 2 + k, iy_top + k // 2) in body_pts:
            put(img, ix - 2 + k, iy_top + k // 2, col("cream", 3))
        if (ix - 1 + k, iy_top + 2 + k // 2) in body_pts:
            put(img, ix - 1 + k, iy_top + 2 + k // 2, col("cream", 3))

    # Pale cut face facing over the low front panel
    face_pts: set[tuple[int, int]] = set()
    for y in range(int(front_cy - ry - 2), int(front_cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / rx
            dy = (y - front_cy) / ry
            # Slightly flattened bottom loaf base
            if dy > 0.78:
                continue
            if dx * dx + dy * dy <= 1.0:
                face_pts.add((x, y))

    crumb_pts: set[tuple[int, int]] = set()
    for x, y in face_pts:
        if (x - 1, y) in face_pts and (x + 1, y) in face_pts and (x, y - 1) in face_pts and (x, y + 1) in face_pts:
            crumb_pts.add((x, y))

    # Baked rye crust ring around cut end
    for x, y in face_pts:
        dx = (x - cx) / rx
        dy = (y - front_cy) / ry
        if (x, y) not in crumb_pts:
            if (x - 1, y) not in face_pts or (x + 1, y) not in face_pts or (x, y - 1) not in face_pts or (x, y + 1) not in face_pts:
                put(img, x, y, col("darkwood", 0))
            else:
                put(img, x, y, col("darkwood", 3) if dx + dy < 0 else col("darkwood", 1))

    # Pale rye crumb interior
    for x, y in crumb_pts:
        dx = (x - cx) / rx
        dy = (y - front_cy) / ry
        val = dx * 0.6 + dy * 0.5
        if val < -0.25:
            c_rgba = col("cream", 5)
        elif val < 0.15:
            c_rgba = col("cream", 4)
        elif val < 0.45:
            c_rgba = col("cream", 3)
        else:
            c_rgba = col("cream", 2)
        put(img, x, y, c_rgba)

    # Tiny crumb pores for unmistakable cut-bread texture
    px0, py0 = int(round(cx)), int(round(front_cy))
    if (px0 - 1, py0) in crumb_pts:
        put(img, px0 - 1, py0, col("cream", 2))
    if (px0 + 1, py0 + 1) in crumb_pts:
        put(img, px0 + 1, py0 + 1, col("cream", 1))
    if (px0 - 2, py0 - 1) in crumb_pts:
        put(img, px0 - 2, py0 - 1, col("cream", 6))


def make_bread_bin() -> Image.Image:
    # fa-dwarf-flint-stripe-bread-bin: 32x32
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under chest base and corner feet
    hline(img, 3, 28, 29, col("pavement", 0))
    hline(img, 4, 27, 28, col("asphalt", 0))
    hline(img, 5, 26, 29, col("asphalt", 0))
    hline(img, 3, 7, 30, col("pavement", 0))
    hline(img, 24, 28, 30, col("pavement", 0))
    hline(img, 4, 6, 30, col("asphalt", 0))
    hline(img, 25, 27, 30, col("asphalt", 0))

    # 2. Open hinged chest lid standing upright/tilted at the back (y=2..12, x=3..28)
    fill_rect(img, 3, 2, 28, 12, col("wood", 0))
    # Top thickness plane of open lid (3/4 view)
    hline(img, 4, 16, 3, col("wood", 6))
    hline(img, 17, 27, 3, col("wood", 5))
    hline(img, 4, 27, 4, col("wood", 3))
    # Inner face of open lid
    fill_rect(img, 4, 5, 27, 11, col("wood", 2))
    vline(img, 4, 5, 11, col("wood", 4))
    vline(img, 5, 5, 11, col("wood", 3))
    vline(img, 26, 5, 11, col("wood", 1))
    vline(img, 27, 5, 11, col("wood", 1))
    hline(img, 5, 26, 10, col("wood", 1))
    hline(img, 5, 26, 11, col("darkwood", 1))

    # Inlaid flint stripe across inner lid face (y=7..8)
    for x in range(5, 27):
        top_c = col("concrete", 3) if (x % 4 in (0, 1)) else col("concrete", 2)
        bot_c = col("concrete", 1) if (x % 4 == 3) else col("concrete", 2)
        if x % 5 == 0:
            top_c = col("concrete", 0)
            bot_c = col("concrete", 0)
        put(img, x, 7, top_c)
        put(img, x, 8, bot_c)

    # Iron hinge straps on open lid (x=6..9 and x=22..25)
    for sx in (6, 22):
        vline(img, sx, 2, 12, col("kuro", 0))
        vline(img, sx + 3, 2, 12, col("kuro", 0))
        vline(img, sx + 1, 3, 11, col("kuro", 4))
        vline(img, sx + 2, 3, 11, col("kuro", 2))
        put(img, sx + 1, 2, col("kuro", 0))
        put(img, sx + 2, 2, col("kuro", 0))
        put(img, sx + 1, 3, col("kuro", 6))
        put(img, sx + 2, 3, col("kuro", 5))
        put(img, sx + 1, 6, col("kuro", 6))
        put(img, sx + 1, 10, col("kuro", 5))

    # 3. Open chest box side walls & dark interior cavity (y=12..20, x=2..29)
    fill_rect(img, 2, 12, 29, 20, col("darkwood", 0))
    fill_rect(img, 5, 12, 26, 19, col("darkwood", 1))
    # Left 3/4 side wall top plane
    vline(img, 2, 12, 28, col("wood", 0))
    vline(img, 3, 12, 18, col("wood", 6))
    vline(img, 4, 12, 18, col("wood", 5))
    vline(img, 5, 12, 18, col("wood", 0))
    put(img, 3, 12, col("wood", 0))
    put(img, 4, 12, col("wood", 0))
    # Right 3/4 side wall top plane
    vline(img, 26, 12, 18, col("wood", 0))
    vline(img, 27, 12, 18, col("wood", 4))
    vline(img, 28, 12, 18, col("wood", 3))
    vline(img, 29, 12, 28, col("wood", 0))
    put(img, 27, 12, col("wood", 0))
    put(img, 28, 12, col("wood", 0))

    # 4. Low front panel of the chest (y=20..28, x=2..29, side corners at y=18..28)
    fill_rect(img, 2, 20, 29, 28, col("wood", 0))
    # Wood planks on front face (lit from top-left)
    for y in range(21, 28):
        for x in range(3, 29):
            if x < 12:
                w_idx = 4 if y < 26 else 3
            elif x < 21:
                w_idx = 3 if y < 26 else 2
            else:
                w_idx = 2 if y < 26 else 1
            put(img, x, y, col("wood", w_idx))

    # Top rim bevel of low front panel
    hline(img, 3, 16, 20, col("wood", 5))
    hline(img, 17, 28, 20, col("wood", 4))
    put(img, 2, 20, col("wood", 0))
    put(img, 29, 20, col("wood", 0))

    # Prominent horizontal knapped flint stripe across front panel (y=23..25)
    hline(img, 3, 28, 23, col("concrete", 0))
    hline(img, 3, 28, 25, col("concrete", 0))
    flint_pattern = [3, 4, 2, 0, 3, 4, 3, 1, 0, 4, 3, 2, 1, 0, 3, 4, 2, 1, 0, 3, 2, 1, 0, 2, 3, 1]
    for i, x in enumerate(range(3, 29)):
        idx = flint_pattern[i % len(flint_pattern)]
        put(img, x, 24, col("concrete", idx))
        if idx == 4:
            put(img, x, 23, col("concrete", 3))
        elif idx == 1:
            put(img, x, 25, col("asphalt", 1))

    # Iron corner brackets + sturdy low chest feet (x=2..5 and x=26..29)
    for cx0, is_left in ((2, True), (26, False)):
        fill_rect(img, cx0, 18, cx0 + 3, 29, col("kuro", 0))
        hi = col("kuro", 4) if is_left else col("kuro", 3)
        sh = col("kuro", 2) if is_left else col("kuro", 1)
        vline(img, cx0 + 1, 19, 28, hi)
        vline(img, cx0 + 2, 19, 28, sh)
        put(img, cx0 + 1, 19, col("kuro", 5))
        put(img, cx0 + 1, 24, col("kuro", 6) if is_left else col("kuro", 5))

    # Two vertical iron straps clamping the low front panel (x=6..9 and x=22..25)
    for sx, is_left in ((6, True), (22, False)):
        fill_rect(img, sx, 20, sx + 3, 28, col("kuro", 0))
        vline(img, sx + 1, 20, 27, col("kuro", 4) if is_left else col("kuro", 3))
        vline(img, sx + 2, 20, 27, col("kuro", 2))
        put(img, sx + 1, 20, col("kuro", 5))
        put(img, sx + 2, 20, col("kuro", 4))
        put(img, sx + 1, 22, col("kuro", 6))
        put(img, sx + 1, 26, col("kuro", 6) if is_left else col("kuro", 5))

    # Center iron hasp / latch plate between straps (x=14..17, y=22..26)
    fill_rect(img, 14, 22, 17, 26, col("kuro", 0))
    fill_rect(img, 15, 23, 16, 25, col("kuro", 3))
    put(img, 15, 23, col("kuro", 6))

    # 5. Three dark rye loaves stacked like logs (2 bottom, 1 top), pale cut ends facing over low front panel
    # Drop shadows cast onto front panel by overhanging cut ends
    hline(img, 7, 14, 22, col("wood", 1))
    hline(img, 17, 24, 22, col("wood", 1))
    put(img, 7, 22, col("kuro", 1))
    put(img, 8, 22, col("kuro", 1))
    put(img, 23, 22, col("kuro", 1))
    put(img, 24, 22, col("kuro", 1))

    # Bottom-left and bottom-right loaves
    draw_rye_loaf(img, cx=10.5, front_cy=18.5, length=5, rx=4.3, ry=2.9)
    draw_rye_loaf(img, cx=20.5, front_cy=18.5, length=5, rx=4.3, ry=2.9)
    # Top-center loaf stacked like a log in the saddle above them
    draw_rye_loaf(img, cx=15.5, front_cy=14.0, length=5, rx=4.4, ry=2.9)

    return img


def make_boot_bell() -> Image.Image:
    # fa-dwarf-guild-boot-bell: 32x48
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Opaque contact shadows under left/right iron skids and beneath hanging bell
    for sx0, sx1 in ((1, 10), (21, 30)):
        fill_rect(img, sx0, 43, sx1, 46, col("pavement", 0))
        fill_rect(img, sx0 + 1, 43, sx1 - 1, 45, col("asphalt", 0))
        put(img, sx0, 43, (0, 0, 0, 0))
        put(img, sx1, 43, (0, 0, 0, 0))
        put(img, sx0, 46, (0, 0, 0, 0))
        put(img, sx1, 46, (0, 0, 0, 0))

    # Subtle ground shadow spot directly beneath the bell mouth & clapper
    hline(img, 12, 18, 44, col("pavement", 0))
    hline(img, 13, 17, 45, col("pavement", 0))
    hline(img, 13, 17, 44, col("asphalt", 0))

    # 2. Freestanding iron frame in 3/4 top-down perspective
    # Left 3/4 floor skid (back y=38..40 stepping forward-down to front y=41..45)
    skid_left: set[tuple[int, int]] = set()
    for y in range(38, 42):
        for x in range(2, 7):
            skid_left.add((x, y))
    for y in range(40, 45):
        for x in range(1, 9):
            skid_left.add((x, y))
    skid_left.discard((1, 40))
    skid_left.discard((8, 40))
    for x, y in skid_left:
        if y <= 41:
            put(img, x, y, col("kuro", 5) if x <= 4 else col("kuro", 4))
        elif y == 42:
            put(img, x, y, col("kuro", 6) if x <= 5 else col("kuro", 4))
        else:
            put(img, x, y, col("kuro", 3) if x <= 5 else col("kuro", 2))
    outline_4conn(img, skid_left, col("kuro", 0))
    put(img, 7, 42, col("kuro", 6))

    # Right 3/4 floor skid
    skid_right: set[tuple[int, int]] = set()
    for y in range(38, 42):
        for x in range(25, 30):
            skid_right.add((x, y))
    for y in range(40, 45):
        for x in range(23, 31):
            skid_right.add((x, y))
    skid_right.discard((23, 40))
    skid_right.discard((30, 40))
    for x, y in skid_right:
        if y <= 41:
            put(img, x, y, col("kuro", 4) if x <= 27 else col("kuro", 3))
        elif y == 42:
            put(img, x, y, col("kuro", 5) if x <= 27 else col("kuro", 3))
        else:
            put(img, x, y, col("kuro", 3) if x <= 26 else col("kuro", 1))
    outline_4conn(img, skid_right, col("kuro", 0))
    put(img, 24, 42, col("kuro", 5))

    # Left & right vertical iron posts (x=2..5 and x=26..29, y=8..41)
    for px0, is_left in ((2, True), (26, False)):
        vline(img, px0, 8, 40, col("kuro", 0))
        vline(img, px0 + 3, 8, 40, col("kuro", 0))
        vline(img, px0 + 1, 8, 40, col("kuro", 4) if is_left else col("kuro", 3))
        vline(img, px0 + 2, 8, 40, col("kuro", 2) if is_left else col("kuro", 1))
        for ry in (14, 24, 34):
            put(img, px0 + 1, ry, col("kuro", 6) if is_left else col("kuro", 5))

    # Upper corner iron brackets (y=8..11)
    for bx, step in ((6, 1), (25, -1)):
        put(img, bx, 8, col("kuro", 0))
        put(img, bx, 9, col("kuro", 4 if step == 1 else 3))
        put(img, bx, 10, col("kuro", 2))
        put(img, bx, 11, col("kuro", 0))
        put(img, bx + step, 8, col("kuro", 0))
        put(img, bx + step, 9, col("kuro", 3 if step == 1 else 2))
        put(img, bx + step, 10, col("kuro", 0))
        put(img, bx + 2 * step, 8, col("kuro", 0))
        put(img, bx + 2 * step, 9, col("kuro", 0))

    # Top crossbar of iron frame with clear 3/4 top plane (y=2..8, x=1..30)
    fill_rect(img, 1, 2, 30, 8, col("kuro", 0))
    put(img, 1, 2, (0, 0, 0, 0))
    put(img, 30, 2, (0, 0, 0, 0))
    put(img, 1, 8, (0, 0, 0, 0))
    put(img, 30, 8, (0, 0, 0, 0))
    # Top plane (y=3..5)
    hline(img, 2, 20, 3, col("kuro", 6))
    hline(img, 21, 29, 3, col("kuro", 5))
    hline(img, 2, 22, 4, col("kuro", 5))
    hline(img, 23, 29, 4, col("kuro", 4))
    hline(img, 2, 24, 5, col("kuro", 6))
    hline(img, 25, 29, 5, col("kuro", 5))
    # Front face (y=6..7)
    hline(img, 2, 18, 6, col("kuro", 3))
    hline(img, 19, 29, 6, col("kuro", 2))
    hline(img, 2, 16, 7, col("kuro", 2))
    hline(img, 17, 29, 7, col("kuro", 1))
    # Structural rivets on crossbar
    for rx in (3, 13, 27):
        put(img, rx, 6, col("kuro", 6))
        put(img, rx + 1, 4, col("kuro", 7))

    # Heavy iron suspension shackle hanging from crossbar (x=11..15, y=8..11)
    fill_rect(img, 11, 8, 15, 11, col("kuro", 0))
    vline(img, 12, 8, 10, col("kuro", 5))
    vline(img, 13, 9, 10, col("kuro", 3))
    vline(img, 14, 8, 10, col("kuro", 2))

    # 3. Visible metallic clapper hanging below the open mouth (drawn behind/under front rim)
    clapper_pts: set[tuple[int, int]] = set()
    # Stem
    for y in range(34, 37):
        for x in range(13, 17):
            clapper_pts.add((x, y))
    # Round clapper ball (centered at x=14.5, y=38.0)
    for y in range(35, 42):
        for x in range(11, 19):
            dx = (x - 14.5) / 3.1
            dy = (y - 38.2) / 2.9
            if dx * dx + dy * dy <= 1.0:
                clapper_pts.add((x, y))

    for x, y in clapper_pts:
        if y <= 36:
            put(img, x, y, col("steel", 1))
        else:
            dx = x - 14.5
            dy = y - 38.2
            if dx < -0.5 and dy < 0.2:
                put(img, x, y, col("steel", 6))
            elif dx < 0.8 and dy < 1.0:
                put(img, x, y, col("steel", 4))
            elif dx < 1.5:
                put(img, x, y, col("steel", 3))
            else:
                put(img, x, y, col("steel", 2))
    outline_4conn(img, clapper_pts, col("steel", 0))
    put(img, 13, 37, col("steel", 6))
    put(img, 14, 37, col("steel", 5))

    # 4. Broad brass bell shaped like an upturned boot (mouth-down, square toe projecting right)
    bell_pts: set[tuple[int, int]] = set()

    # A) Upturned boot heel block at crown (x=8..15, y=11..16)
    for y in range(11, 17):
        for x in range(8, 16):
            bell_pts.add((x, y))
    bell_pts.discard((8, 11))
    bell_pts.discard((15, 11))

    # B) Upturned boot forefoot sole & chunky square toe projecting sideways right (x=15..24, y=13..23)
    for y in range(13, 24):
        for x in range(15, 25):
            if y == 13 and x >= 24:
                continue
            if y == 23 and x >= 24:
                continue
            bell_pts.add((x, y))

    # C) Boot ankle waist flaring down into broad brass bell skirt & mouth (y=16..35)
    for y in range(16, 36):
        if y <= 23:
            lx, rx_lim = 8.3, 18.0
        elif y <= 26:
            t = (y - 23) / 3.0
            lx = 8.3 - 0.5 * t
            rx_lim = 18.0 + 0.8 * t
        else:
            t = (y - 26) / 7.0
            lx = 7.8 - 1.2 * min(1.0, t)
            rx_lim = 18.8 + 2.4 * min(1.0, t)

        for x in range(7, 22):
            if lx <= x <= rx_lim:
                # 3/4 downward-curving convex front bell mouth rim
                cx_mouth = 14.0
                norm_x = (x - cx_mouth) / 7.2
                rim_y = 33.2 + 1.8 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
                if y <= rim_y:
                    bell_pts.add((x, y))

    # Shade brass boot-bell with 6-shade yellow brass ramp
    for x, y in bell_pts:
        # 3/4 Top plane of upturned heel (y=11..13, x=8..15)
        if y <= 13 and x <= 15:
            c_idx = 5 if x <= 12 else 4
        # 3/4 Top plane of upturned sole & square toe (y=14..17, x=15..24)
        elif 14 <= y <= 17 and x >= 15:
            c_idx = 5 if (y <= 15 and x <= 20) else 4
        # Sole welt groove separating sole from boot upper
        elif y == 18 and x >= 16:
            c_idx = 1
        elif y == 14 and x <= 14:
            c_idx = 2
        # Square toe box vertical front & right faces (y=19..22, x=17..24)
        elif 19 <= y <= 22 and x >= 18:
            if x >= 22:
                c_idx = 1 if x == 23 else 2
            elif y == 19 and x <= 21:
                c_idx = 4
            else:
                c_idx = 3
        # Main cylindrical ankle & flared bell body
        else:
            cx_body = 13.5 if y <= 24 else 14.0
            half_w = 5.0 if y <= 24 else 7.2
            nx = (x - cx_body) / half_w
            if nx < -0.65:
                c_idx = 3
            elif nx < -0.22:
                c_idx = 5 if nx > -0.5 else 4
            elif nx < 0.25:
                c_idx = 3
            elif nx < 0.65:
                c_idx = 2
            else:
                c_idx = 1

            # Embossed dwarf guild ankle band (y=24..25)
            if y == 24 and c_idx < 5:
                c_idx += 1
            elif y == 26 and c_idx > 1:
                c_idx -= 1

            # Embossed bell mouth ring & heavy rolled lip highlight
            cx_mouth = 14.0
            norm_x = (x - cx_mouth) / 7.2
            rim_y = 33.2 + 1.8 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            if rim_y - 2.2 <= y <= rim_y - 1.1:
                c_idx = min(5, c_idx + 1)
            elif rim_y - 3.3 <= y < rim_y - 2.2:
                c_idx = max(1, c_idx - 1)

        put(img, x, y, col("yellow", c_idx))

    # Material-matched brass outline
    outline_4conn(img, bell_pts, col("yellow", 0))

    # Crisp internal step crease where heel meets forefoot arch & where square toe meets shaft
    vline(img, 15, 13, 15, col("yellow", 1))
    put(img, 15, 13, col("yellow", 0))
    hline(img, 18, 22, 23, col("yellow", 0))
    # Hobnail tread dots on upturned boot sole & square toe top plane
    for hx, hy in ((10, 12), (13, 12), (17, 15), (20, 15), (22, 15), (19, 16), (22, 16)):
        put(img, hx, hy, col("yellow", 2))
    # Specular glint on boxy square toe corner
    put(img, 19, 19, col("yellow", 5))
    put(img, 20, 19, col("yellow", 4))

    return img


def make_kettle_bunk() -> Image.Image:
    # fa-dwarf-copper-kettle-bunk: 32x32
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under kettle base & tripod feet
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 28.0) / 2.4
            d = dx * dx + dy * dy
            if d <= 0.65:
                put(img, x, y, col("asphalt", 0))
            elif d <= 1.0:
                put(img, x, y, col("pavement", 0))

    # 2. Wide copper kettle body & back/side rim (3/4 top-down view)
    kettle_pts: set[tuple[int, int]] = set()
    for y in range(8, 28):
        for x in range(3, 29):
            # Upper top rim ellipse centered at (15.5, 13.5), rx=12.5, ry=5.2
            dx_top = (x - 15.5) / 12.5
            dy_top = (y - 13.5) / 5.2
            in_top = (dx_top * dx_top + dy_top * dy_top) <= 1.0

            # Lower pot belly tapering down from y=13.5 to y=27.3
            in_belly = False
            if y >= 14:
                dy_b = max(0.0, (y - 13.5) / 13.8)
                if dy_b <= 1.0:
                    half_w = 12.5 * math.sqrt(max(0.0, 1.0 - (dy_b ** 1.85)))
                    if abs(x - 15.5) <= half_w:
                        in_belly = True

            if in_top or in_belly:
                kettle_pts.add((x, y))

    # Shade exterior copper kettle body (before carving interior mattress basin)
    for x, y in kettle_pts:
        nx = (x - 15.5) / 12.5
        ny = (y - 17.0) / 10.0
        if nx < -0.55:
            c_idx = 4
        elif nx < -0.1:
            c_idx = 4 if ny < 0.35 else 3
        elif nx < 0.35:
            c_idx = 3 if ny < 0.4 else 2
        else:
            c_idx = 2 if ny < 0.25 else 1

        if ny > 0.72:
            c_idx = max(1, c_idx - 1)
        put(img, x, y, col("orange", c_idx))

    outline_4conn(img, kettle_pts, col("orange", 0))

    # Rolled back & side copper rim highlight before interior fill
    for y in range(8, 17):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.6
            dy = (y - 13.5) / 4.4
            d = math.hypot(dx, dy)
            if 0.88 <= d <= 1.06 and y <= 16:
                if (x, y) in kettle_pts and img.getpixel((x, y)) != col("orange", 0):
                    put(img, x, y, col("orange", 5) if x < 15 else (col("orange", 4) if x < 22 else col("orange", 3)))

    # 3. Red mattress inside the kettle, revealed through the low-cut front rim
    mattress_pts: set[tuple[int, int]] = set()
    for y in range(10, 22):
        for x in range(5, 27):
            # Elliptical top basin inside copper walls
            dx = (x - 15.5) / 10.2
            dy = (y - 14.2) / 4.1
            in_basin = (dx * dx + dy * dy) <= 1.0

            # Front U-shaped low cutout across x=9..22 revealing front edge of mattress down to y=20
            in_cutout = (9 <= x <= 22) and (14 <= y <= 20)
            if (x in (9, 22)) and y == 20:
                in_cutout = False

            if in_basin or in_cutout:
                mattress_pts.add((x, y))

    for x, y in mattress_pts:
        # Front vertical thickness of mattress visible in low cutout (y=18..20)
        if y >= 18:
            c_idx = 2 if x < 18 else 1
            if y == 18 and 10 <= x <= 19:
                c_idx = 3
        else:
            # 3/4 quilted top plane of red mattress
            nx = (x - 15.5) / 10.2
            if nx < -0.2:
                c_idx = 4
            elif nx < 0.45:
                c_idx = 3
            else:
                c_idx = 2
        put(img, x, y, col("red", c_idx))

    # Quilted diamond tufts on red mattress top plane
    for tx, ty in ((16, 12), (20, 13), (18, 15), (22, 15), (15, 16)):
        if (tx, ty) in mattress_pts:
            put(img, tx, ty, col("red", 1))
            if (tx + 1, ty + 1) in mattress_pts:
                put(img, tx + 1, ty + 1, col("red", 4))
            if (tx - 1, ty) in mattress_pts:
                put(img, tx - 1, ty, col("red", 5) if tx < 19 else col("red", 4))

    outline_4conn(img, mattress_pts, col("red", 0))

    # 4. Rolled copper trim along the low-cut front U-berth (x=8..23, y=16..21)
    hline(img, 10, 17, 21, col("orange", 5))
    hline(img, 18, 21, 21, col("orange", 4))
    put(img, 9, 20, col("orange", 5))
    put(img, 22, 20, col("orange", 3))
    vline(img, 8, 17, 19, col("orange", 5))
    vline(img, 23, 17, 19, col("orange", 3))
    hline(img, 10, 21, 22, col("orange", 2))

    # Hammered copper belly seam & rivets along lower front wall (y=24)
    for rx in range(7, 25):
        sy = 24 if 10 <= rx <= 21 else 23
        if (rx, sy) in kettle_pts and img.getpixel((rx, sy)) != col("orange", 0):
            put(img, rx, sy, col("orange", 1))
    for rvx, rvy in ((8, 22), (12, 23), (19, 23), (23, 22), (6, 19)):
        put(img, rvx, rvy, col("orange", 5) if rvx < 16 else col("orange", 4))

    # 5. Plump cream pillow resting on the left/head side of the red mattress (x=6..14, y=10..16)
    # Soft crimson contact shadow cast by pillow onto red mattress
    for sy in range(11, 17):
        if (15, sy) in mattress_pts:
            put(img, 15, sy, col("red", 1))
    for sx in range(8, 15):
        if (sx, 17) in mattress_pts:
            put(img, sx, 17, col("red", 1))

    pillow_pts: set[tuple[int, int]] = set()
    for y in range(10, 17):
        for x in range(6, 15):
            if (x in (6, 14)) and (y in (10, 16)):
                continue
            pillow_pts.add((x, y))

    for x, y in pillow_pts:
        if y == 15:
            p_idx = 3 if x <= 10 else 2
        elif x >= 13:
            p_idx = 3
        elif x <= 10 and y <= 12:
            p_idx = 6
        elif x <= 11 and y <= 13:
            p_idx = 5
        else:
            p_idx = 4
        put(img, x, y, col("cream", p_idx))

    outline_4conn(img, pillow_pts, col("cream", 0))

    # 6. Three clearly visible blunt feet supporting the kettle (left, front-center, right)
    feet_specs = [
        (4, 24, 7, 28, True),    # Left blunt foot
        (14, 26, 17, 30, True),  # Front-center blunt foot
        (24, 24, 27, 28, False), # Right blunt foot
    ]
    for fx0, fy0, fx1, fy1, lit_left in feet_specs:
        foot_pts = {(x, y) for y in range(fy0, fy1 + 1) for x in range(fx0, fx1 + 1)}
        foot_pts.discard((fx0, fy1))
        foot_pts.discard((fx1, fy1))
        for x, y in foot_pts:
            if x == fx0 + 1:
                put(img, x, y, col("kuro", 4) if lit_left else col("kuro", 3))
            else:
                put(img, x, y, col("kuro", 2) if lit_left else col("kuro", 1))
        outline_4conn(img, foot_pts, col("kuro", 0))
        put(img, fx0 + 1, fy0 + 1, col("orange", 5) if lit_left else col("orange", 4))

    # 7. Thick forged handle curved over the pillow (arching from left ear to right ear)
    # Left & right iron handle mounting ears
    for ex0, is_left in ((1, True), (27, False)):
        ear_pts = {(x, y) for y in range(11, 16) for x in range(ex0, ex0 + 4)}
        ear_pts.discard((ex0 if is_left else ex0 + 3, 15))
        for x, y in ear_pts:
            put(img, x, y, col("kuro", 4) if (is_left and x <= ex0 + 1) else col("kuro", 2))
        outline_4conn(img, ear_pts, col("kuro", 0))
        put(img, ex0 + 2 if is_left else ex0 + 1, 13, col("orange", 5) if is_left else col("orange", 4))

    # Curved handle arch spanning y=1..12 over the pillow & mattress
    handle_pts: set[tuple[int, int]] = set()
    for y in range(1, 13):
        for x in range(2, 30):
            nx = (x - 15.5) / 12.6
            ny = (y - 12.5) / 10.6
            d = math.hypot(nx, ny)
            if 0.74 <= d <= 1.07:
                handle_pts.add((x, y))

    for x, y in handle_pts:
        nx = (x - 15.5) / 12.6
        ny = (y - 12.5) / 10.6
        d = math.hypot(nx, ny)
        if d >= 0.91:
            h_idx = 6 if x < 14 else (5 if x < 22 else 4)
        else:
            h_idx = 3 if x < 18 else 2
        put(img, x, y, col("kuro", h_idx))

    outline_4conn(img, handle_pts, col("kuro", 0))

    # Copper grip collars wrapping the thick handle right above the pillow/center
    for gx in (11, 20):
        for gy in range(1, 6):
            if (gx, gy) in handle_pts:
                curr = img.getpixel((gx, gy))
                if curr == col("kuro", 0):
                    put(img, gx, gy, col("orange", 0))
                elif gy <= 2:
                    put(img, gx, gy, col("orange", 5))
                else:
                    put(img, gx, gy, col("orange", 3))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-flint-stripe-bread-bin", (32, 32), make_bread_bin()),
        ("fa-dwarf-guild-boot-bell", (32, 48), make_boot_bell()),
        ("fa-dwarf-copper-kettle-bunk", (32, 32), make_kettle_bunk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()