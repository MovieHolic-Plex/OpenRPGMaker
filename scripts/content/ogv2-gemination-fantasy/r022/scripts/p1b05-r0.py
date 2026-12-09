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


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def fill_rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]
) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color)


def draw_step_stool() -> Image.Image:
    """fa-library-step-stool: 32x32 squat round oak kick stool."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["cha"]
    dwood = PAL["darkwood"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath broad flared foot ring
    for y in range(22, 30):
        for x in range(3, 30):
            dx = (x - 16.0) / 13.3
            dy = (y - 25.0) / 4.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, sh_dark if d2 < 0.74 else sh_soft)

    is_stool = [[False] * 32 for _ in range(32)]

    def shade_cylinder(nx: float, base_shift: int = 0, grain: int = 0) -> tuple[int, int, int, int]:
        if nx < -0.75:
            idx = 3
        elif nx < -0.52:
            idx = 5
        elif nx < -0.24:
            idx = 6
        elif nx < 0.14:
            idx = 5
        elif nx < 0.48:
            idx = 4
        elif nx < 0.76:
            idx = 3
        else:
            idx = 2
        idx = max(1, min(7, idx + base_shift + grain))
        return oak[idx]

    # 2. Broad flared foot ring & bolster skirt (cy 23.4 up to 18.2)
    steps_flare = 28
    for i in range(steps_flare + 1):
        t = i / steps_flare  # 0 = bottom of foot ring, 1 = top of flare collar
        cy = 23.4 - t * 5.2
        if t < 0.22:
            # Sturdy moulded bottom foot-ring torus
            rx = 12.5 + math.sin((t / 0.22) * math.pi) * 0.3
            shift = -1 if t < 0.08 else (1 if 0.12 <= t <= 0.20 else 0)
        else:
            # Smooth bell flare narrowing toward upper drum
            u = (t - 0.22) / 0.78
            rx = 12.4 - (u ** 0.82) * 4.0
            # Upward-facing flare shoulder catches top-left light
            shift = 1 if 0.35 <= u <= 0.82 else 0
        ry = rx * 0.34
        for y in range(max(0, int(cy - ry - 1)), min(32, int(cy + ry + 2))):
            for x in range(max(0, int(15.5 - rx - 1)), min(32, int(15.5 + rx + 2))):
                nx = (x - 15.5) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    grain = -1 if ((x + y // 2) % 6 == 0 and abs(nx) < 0.7) else 0
                    extra = 1 if (shift > 0 and ny > 0.15 and -0.65 < nx < 0.15) else shift
                    col = shade_cylinder(nx, extra, grain)
                    # Turned crease at top of flare collar
                    if t > 0.93 and ny > 0.25:
                        col = oak[2] if nx > 0 else oak[3]
                    put_px(img, x, y, col)
                    is_stool[y][x] = True

    # 3. Upper cylindrical/tapered oak drum (cy 18.0 up to 8.6)
    steps_drum = 34
    for i in range(steps_drum + 1):
        t = i / steps_drum
        cy = 18.0 - t * 9.4
        rx = 8.3 - t * 1.0
        ry = rx * 0.37
        for y in range(max(0, int(cy - ry - 1)), min(32, int(cy + ry + 2))):
            for x in range(max(0, int(15.5 - rx - 1)), min(32, int(15.5 + rx + 2))):
                nx = (x - 15.5) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    grain = -1 if (x in (11, 16, 20) and (y % 3 == 0)) else 0
                    # Shadow directly beneath overhanging crown lip
                    under_shadow = -2 if t > 0.87 and ny > 0.2 else 0
                    col = shade_cylinder(nx, under_shadow, grain)
                    put_px(img, x, y, col)
                    is_stool[y][x] = True

    # 4. Narrow flat crown (overhanging bullnose lip + flat circular top plane)
    for cy_off, rx, ry, is_top in ((8.3, 7.8, 3.6, False), (7.6, 7.5, 3.4, True)):
        for y in range(max(0, int(cy_off - ry - 1)), min(32, int(cy_off + ry + 2))):
            for x in range(max(0, int(15.5 - rx - 1)), min(32, int(15.5 + rx + 2))):
                nx = (x - 15.5) / rx
                ny = (y - cy_off) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    if not is_top:
                        col = shade_cylinder(nx, 1 if ny > 0.3 else 0, 0)
                    else:
                        # Flat top plane lit from top-left with oak plank & ring grain
                        light = -nx * 0.55 - ny * 0.45
                        if light > 0.25:
                            idx = 7
                        elif light > -0.15:
                            idx = 6
                        elif light > -0.48:
                            idx = 5
                        else:
                            idx = 4
                        # Subtle inlaid step-tread groove & horizontal wood plank lines
                        if 0.42 <= r2 <= 0.58:
                            idx = max(3, idx - 1)
                        elif y in (6, 8) and r2 < 0.40:
                            idx = max(4, idx - 1)
                        # Bright front-left crown rim highlight
                        if 0.78 < r2 <= 1.0 and ny > 0.2 and nx < 0.25:
                            idx = 7
                        col = oak[idx]
                    put_px(img, x, y, col)
                    is_stool[y][x] = True

    # 5. Crisp 1px material-matched outline around the entire oak silhouette
    outline_pts = []
    for y in range(32):
        for x in range(32):
            if is_stool[y][x]:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx_i, ny_i = x + dx, y + dy
                    if not (0 <= nx_i < 32 and 0 <= ny_i < 32) or not is_stool[ny_i][nx_i]:
                        outline_pts.append((x, y))
                        break
    for x, y in outline_pts:
        put_px(img, x, y, oak[0])

    # Reinforce moulded foot-ring highlight ridge along front skirt
    for x in range(6, 26):
        nx = (x - 15.5) / 12.2
        y_ridge = int(round(21.4 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 3.8))
        if 0 <= y_ridge < 31 and is_stool[y_ridge][x] and (x, y_ridge) not in outline_pts:
            put_px(img, x, y_ridge, oak[6] if nx < 0.0 else (oak[5] if nx < 0.45 else oak[3]))
        y_groove = int(round(17.9 + math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 8.5) ** 2))) * 2.9))
        if 10 <= x <= 21 and 0 <= y_groove < 31 and is_stool[y_groove][x]:
            put_px(img, x, y_groove, oak[2] if nx > 0.1 else oak[3])

    # 6. Two dark handholes cut into the front of the upper drum
    # Left handhole (x=10..13, y=14..17)
    hline(img, 11, 13, 14, oak[0])
    put_px(img, 10, 14, oak[2])
    hline(img, 10, 13, 15, dwood[0])
    hline(img, 10, 13, 16, dwood[0])
    put_px(img, 10, 15, oak[0])
    put_px(img, 10, 17, oak[2])
    hline(img, 11, 13, 17, oak[6])  # Lit lower inner thickness rim

    # Right handhole (x=18..21, y=14..17)
    hline(img, 18, 20, 14, oak[0])
    put_px(img, 21, 14, oak[1])
    hline(img, 18, 21, 15, dwood[0])
    hline(img, 18, 21, 16, dwood[0])
    put_px(img, 21, 15, oak[0])
    hline(img, 18, 20, 17, oak[5])  # Lit lower inner thickness rim
    put_px(img, 21, 17, oak[1])

    return img


def draw_reading_carrel() -> Image.Image:
    """fa-reading-carrel: 32x32 oak carrel with triangular wings, pale desk, open blue book, knee opening."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["cha"]
    pale = PAL["cream"]
    blue = PAL["blue"]
    page = PAL["coolwhite"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Floor contact shadows (under left leg, right leg, and recessed modesty panel)
    hline(img, 3, 7, 29, sh_dark)
    put_px(img, 2, 29, sh_soft)
    put_px(img, 8, 28, sh_soft)
    hline(img, 24, 28, 29, sh_dark)
    put_px(img, 29, 29, sh_soft)
    put_px(img, 23, 28, sh_soft)
    hline(img, 7, 24, 26, sh_dark)
    hline(img, 8, 23, 27, sh_soft)

    # 2. Deep knee opening: recessed oak modesty back panel (y=20..25, x=7..24)
    hline(img, 7, 24, 20, oak[0])
    hline(img, 7, 24, 21, oak[0])
    hline(img, 7, 24, 22, oak[1])
    for y in (23, 24):
        for x in range(7, 25):
            # Subtle vertical paneling & rightwards shading inside deep knee well
            col = oak[1] if (x in (7, 13, 18, 24) or x < 10) else oak[2]
            put_px(img, x, y, col)
    hline(img, 7, 24, 25, oak[0])

    # 3. Backboard / rear hutch rail above reading surface (y=6..10, x=7..24)
    hline(img, 7, 24, 6, oak[0])
    for x in range(7, 25):
        put_px(img, x, 7, oak[6] if x < 17 else oak[5])
        put_px(img, x, 8, oak[4] if (x % 5 != 0 and x < 19) else oak[3])
        put_px(img, x, 9, oak[3] if x < 18 else oak[2])

    # 4. Pale reading surface (y=10..18) + oak front support rail (y=19)
    for y in range(10, 19):
        t = (y - 10) / 8.0
        xl = int(round(7 - t * 2))
        xr = 31 - xl
        for x in range(xl, xr + 1):
            if y == 10:
                col = pale[2]  # Crease below backboard
            elif y == 18:
                col = pale[3] if x < 18 else pale[2]  # Front slab bevel of pale desk
            else:
                # Cast shadow on left from high left wing, bright top-left sheen elsewhere
                if x <= xl + 1:
                    col = pale[3]
                elif x + y < 27:
                    col = pale[6]
                elif x < 21 and y < 16:
                    col = pale[5]
                else:
                    col = pale[4]
            put_px(img, x, y, col)

    # Oak front desk apron/rail framing top of knee opening
    for x in range(5, 27):
        put_px(img, x, 19, oak[5] if x < 14 else (oak[4] if x < 22 else oak[3]))

    # 5. Two high triangular oak side panels (y=2..17 wings + y=18..28 full side legs)
    for y in range(2, 18):
        x_out_l = int(math.floor(6.0 - (y - 2) * (4.0 / 15.0) + 0.5))
        if y <= 10:
            x_in_l = 7
        else:
            x_in_l = int(round(7 - ((y - 10) / 8.0) * 3))

        # Left high triangular wing
        for x in range(x_out_l, x_in_l + 1):
            if y == 2 or x == x_out_l:
                col = oak[0]
            elif x == x_out_l + 1:
                # Sloping diagonal top bevel catching bright top-left light
                col = oak[7] if y < 13 else oak[6]
            elif x == x_in_l and y >= 6:
                col = oak[1]  # Inner corner crease
            else:
                # Inner triangular cheek facing right (in soft shadow)
                col = oak[3] if (y + x) % 4 != 0 else oak[2]
            put_px(img, x, y, col)

        # Right high triangular wing (mirror geometry, top-left directional lighting)
        x_out_r = 31 - x_out_l
        x_in_r = 31 - x_in_l
        for x in range(x_in_r, x_out_r + 1):
            if y == 2 or x == x_out_r:
                col = oak[0]
            elif x == x_out_r - 1:
                # Sloping diagonal top bevel on right wing
                col = oak[5] if y < 12 else oak[4]
            elif x == x_in_r and y >= 6:
                col = oak[2]
            else:
                # Inner triangular cheek facing left (catching top-left light)
                col = oak[5] if y < 11 else oak[4]
            put_px(img, x, y, col)

    # Lower side panel legs flanking the deep knee opening (y=18..28)
    for y in range(18, 29):
        # Left leg (x=2..6)
        for x in range(2, 7):
            if x == 2 or y == 28 or (y == 27 and x >= 5):
                col = oak[0]
            elif x == 3:
                col = oak[6] if y < 22 else oak[5]
            elif x == 4:
                col = oak[4] if y % 4 != 0 else oak[3]
            elif x == 5:
                col = oak[1]  # Step into inner side wall of knee space
            else:
                col = oak[1] if y < 23 else oak[2]
            if not (y == 28 and x >= 5):
                put_px(img, x, y, col)

        # Right leg (x=25..29)
        for x in range(25, 30):
            if x == 29 or y == 28 or (y == 27 and x <= 26):
                col = oak[0]
            elif x == 28:
                col = oak[3] if y % 4 != 0 else oak[2]
            elif x == 27:
                col = oak[4] if y < 22 else oak[3]
            elif x == 26:
                col = oak[2]
            else:
                col = oak[2] if y < 22 else oak[3]
            if not (y == 28 and x <= 26):
                put_px(img, x, y, col)

    # 6. Single open blue book centered on pale reading surface (x=10..21, y=11..17)
    B0, B1, B2, B3, B4, B5 = blue
    W3, W4, W5 = page[3], page[4], page[5]
    book_rows = [
        # x = 10..21
        [None, B0, B0, B0, B0, None, None, B0, B0, B0, B0, None],
        [B0, B5, W5, W5, W4, B0, B0, W4, W5, W5, B4, B0],
        [B0, B4, W5, B3, W4, B2, B1, W4, B3, W5, B3, B0],
        [B0, B4, W5, W5, W3, B2, B1, W3, W5, W5, B3, B0],
        [B0, B3, W4, B3, W3, B3, B2, W3, B3, W4, B2, B0],
        [B0, B4, B4, B3, B3, B1, B1, B2, B3, B3, B2, B0],
        [None, B0, B0, B0, B0, B2, B1, B0, B0, B0, B0, None],
    ]
    for dy, row in enumerate(book_rows):
        for dx, col in enumerate(row):
            if col is not None:
                put_px(img, 10 + dx, 11 + dy, col)

    return img


def draw_folio_bin() -> Image.Image:
    """fa-folio-bin: 32x32 low V-shaped walnut bin, 3 fanned cream print boards, crossed end pieces."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    walnut = PAL["wood"]
    cream = PAL["cream"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Floor contact shadow beneath crossed feet and low V-keel
    hline(img, 4, 12, 29, sh_dark)
    put_px(img, 3, 29, sh_soft)
    hline(img, 19, 27, 29, sh_dark)
    put_px(img, 28, 29, sh_soft)
    hline(img, 11, 20, 28, sh_soft)

    # 2. Rear walnut wall & open V-shaped cradle ends (behind the fanned boards)
    hline(img, 5, 26, 11, walnut[0])
    for x in range(5, 27):
        put_px(img, x, 12, walnut[5] if x < 16 else walnut[4])
    fill_rect(img, 5, 13, 26, 16, walnut[1])
    hline(img, 6, 25, 15, walnut[0])  # Deep dark V-trough interior

    # Left & right V-notched walnut end cheeks showing the open V-trough mouth
    # Left V-end (back top (5,11) dipping into V-cavity (4,14) and meeting front lip (2,15))
    put_px(img, 4, 12, walnut[0])
    put_px(img, 4, 13, walnut[4])
    put_px(img, 4, 14, walnut[2])
    put_px(img, 3, 14, walnut[0])
    put_px(img, 3, 15, walnut[5])
    # Right V-end
    put_px(img, 27, 12, walnut[0])
    put_px(img, 27, 13, walnut[3])
    put_px(img, 27, 14, walnut[2])
    put_px(img, 28, 14, walnut[0])
    put_px(img, 28, 15, walnut[4])

    # 3. Three oversized cream print boards standing upright in a fan (y=2..17)
    # Board 1: Left board fanned left
    b1_poly = [(3, 5), (13, 3), (15, 17), (6, 17)]
    draw.polygon(b1_poly, fill=cream[4], outline=cream[0])
    # Highlight & mounted print rectangle on left board
    draw.line([(4, 6), (12, 4)], fill=cream[6])
    draw.line([(4, 7), (7, 15)], fill=cream[5])
    draw.polygon([(6, 7), (11, 6), (12, 14), (8, 14)], fill=cream[3], outline=cream[2])

    # Cast shadow of Center board onto Left board
    vline(img, 9, 4, 15, cream[2])

    # Board 2: Tall upright center board
    fill_rect(img, 10, 2, 21, 17, cream[5])
    hline(img, 10, 21, 2, cream[0])
    vline(img, 10, 2, 17, cream[0])
    vline(img, 21, 2, 17, cream[0])
    hline(img, 11, 20, 3, cream[6])
    vline(img, 11, 3, 15, cream[6])
    # Archival print matting window on center board
    fill_rect(img, 13, 5, 18, 13, cream[3])
    hline(img, 13, 18, 5, cream[2])
    vline(img, 13, 5, 13, cream[2])
    hline(img, 13, 17, 13, cream[4])

    # Cast shadow of Right board onto Center board
    draw.line([(17, 4), (15, 15)], fill=cream[2])

    # Board 3: Right board fanned right (frontmost in the fan)
    b3_poly = [(18, 3), (28, 5), (25, 17), (16, 17)]
    draw.polygon(b3_poly, fill=cream[5], outline=cream[0])
    # Top-left highlight & bottom-right shading across Board 3
    draw.line([(19, 4), (27, 6)], fill=cream[6])
    draw.polygon([(23, 6), (27, 6), (24, 16), (21, 16)], fill=cream[4])
    # Framed print detail on Board 3
    draw.polygon([(19, 6), (25, 7), (23, 14), (18, 13)], fill=cream[3], outline=cream[2])
    draw.line([(20, 8), (24, 9)], fill=cream[2])

    # 4. Sloping front panel of the low V-shaped walnut bin (y=15..22)
    # Tapers inward from x=2..29 at top lip down to x=5..26 at bottom keel
    hline(img, 3, 28, 15, walnut[0])
    slope_bounds = [
        (16, 2, 29),
        (17, 3, 28),
        (18, 3, 28),
        (19, 4, 27),
        (20, 4, 27),
        (21, 5, 26),
        (22, 5, 26),
    ]
    for y, xl, xr in slope_bounds:
        if y == 22:
            hline(img, xl, xr, y, walnut[0])
            continue
        put_px(img, xl, y, walnut[0])
        put_px(img, xr, y, walnut[0])
        for x in range(xl + 1, xr):
            if y == 16:
                # Upward-tilted front lip bevel catches strong top-left highlight
                col = walnut[6] if x < 18 else walnut[5]
            elif y == 17:
                col = walnut[5] if x < 19 else walnut[4]
                if 6 <= x <= 13:
                    col = walnut[6]
            elif y == 18:
                col = walnut[4] if x < 20 else walnut[3]
                if x in (9, 17, 23):
                    col = walnut[5] if x < 18 else walnut[2]
            elif y == 19:
                col = walnut[4] if x < 14 else (walnut[3] if x < 22 else walnut[2])
            elif y == 20:
                col = walnut[3] if x < 16 else walnut[2]
            else:  # y == 21
                col = walnut[2] if x < 16 else walnut[1]
            put_px(img, x, y, col)

    # 5. Crossed end pieces visible below the sloping front (left x=4..12, right x=19..27, y=23..28)
    W0, W1, W2, W3, W4, W5 = walnut[0], walnut[1], walnut[2], walnut[3], walnut[4], walnut[5]

    left_x_piece = [
        # y=23..28, dx=0..8 (x=4..12)
        [W0, W5, W4, W0, None, W0, W3, W2, W0],
        [None, W0, W5, W4, W0, W3, W2, W0, None],
        [None, None, W0, W5, W4, W3, W0, None, None],
        [None, W0, W3, W2, W0, W5, W4, W0, None],
        [W0, W3, W2, W0, None, W0, W4, W3, W0],
        [None, W0, W0, None, None, None, W0, W0, None],
    ]

    right_x_piece = [
        # y=23..28, dx=0..8 (x=19..27)
        [W0, W3, W2, W0, None, W0, W4, W3, W0],
        [None, W0, W3, W2, W0, W4, W3, W0, None],
        [None, None, W0, W3, W4, W3, W0, None, None],
        [None, W0, W4, W3, W0, W3, W2, W0, None],
        [W0, W4, W3, W0, None, W0, W2, W1, W0],
        [None, W0, W0, None, None, None, W0, W0, None],
    ]

    for dy in range(6):
        for dx in range(9):
            c_left = left_x_piece[dy][dx]
            if c_left is not None:
                put_px(img, 4 + dx, 23 + dy, c_left)
            c_right = right_x_piece[dy][dx]
            if c_right is not None:
                put_px(img, 19 + dx, 23 + dy, c_right)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-step-stool": (draw_step_stool(), (32, 32)),
        "fa-reading-carrel": (draw_reading_carrel(), (32, 32)),
        "fa-folio-bin": (draw_folio_bin(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, sprite_id, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()