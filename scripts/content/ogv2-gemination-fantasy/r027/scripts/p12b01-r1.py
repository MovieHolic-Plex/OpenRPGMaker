import math
import os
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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(h) for shades in PALETTE.values() for h in shades
}


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, c)


def rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]
) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, c)


def tilted_ellipse_dist(
    x: float, y: float, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0
) -> float:
    rad = math.radians(deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    dx = x - cx
    dy = y - cy
    ux = dx * ca + dy * sa
    uy = -dx * sa + dy * ca
    return (ux / rx) ** 2 + (uy / ry) ** 2


def make_camp_chair() -> Image.Image:
    """
    32x32 3/4 top-down two-board camp chair:
    - Flat seat board with a central mortise slot, projecting forward to a thick blunt end,
      with its rear tail resting on the ground behind.
    - Broad oak backrest plank leaning diagonally through the slot and continuing below
      into two widely spaced wooden feet standing solidly on the ground.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w_out = col("wood", 0)
    w_d1 = col("wood", 1)
    w_d2 = col("wood", 2)
    w_m3 = col("wood", 3)
    w_m4 = col("wood", 4)
    w_l5 = col("wood", 5)
    w_l6 = col("wood", 6)

    c_d2 = col("cedar", 2)
    c_m3 = col("cedar", 3)
    c_m4 = col("cedar", 4)
    c_l5 = col("cedar", 5)
    c_l6 = col("cedar", 6)

    dw_0 = col("darkwood", 0)
    dw_1 = col("darkwood", 1)

    cha_6 = col("cha", 6)

    sh_core = col("asphalt", 0)
    sh_soft = col("pavement", 0)

    # 1. Ground contact shadows (opaque dark ramp shades)
    # Left front foot shadow
    hline(img, 4, 11, 29, sh_soft)
    hline(img, 5, 10, 29, sh_core)
    hline(img, 5, 10, 30, sh_soft)

    # Right front foot shadow
    hline(img, 16, 24, 29, sh_soft)
    hline(img, 17, 23, 29, sh_core)
    hline(img, 17, 22, 30, sh_soft)

    # Rear brace tail shadow on ground behind
    hline(img, 24, 29, 25, sh_soft)
    hline(img, 24, 28, 26, sh_core)
    px(img, 28, 26, sh_soft)
    hline(img, 23, 27, 27, sh_soft)

    # Subtle ground shadow line behind arch cutout
    hline(img, 11, 16, 25, sh_soft)

    # 2. Rear brace tail of the slotted seat plank sloping down-back to ground at y=25
    draw.polygon([(24, 15), (26, 14), (28, 23), (28, 25), (24, 25)], fill=w_out)
    for y in range(15, 25):
        xr = 26 if y < 18 else 27
        for x in range(25, xr + 1):
            px(img, x, y, w_d1 if x == xr else w_d2)
    hline(img, 11, 16, 24, dw_0)

    # 3. Lower section of the diagonal oak plank & two widely spaced wooden feet (y=23..29)
    # Shifted slightly forward-left (x=5..22) relative to upper backrest to show continuous diagonal tilt
    rect(img, 5, 23, 22, 24, w_out)
    # Left foot block (x=5..10, y=24..29)
    rect(img, 5, 24, 10, 29, w_out)
    # Right foot block (x=16..22, y=24..29)
    rect(img, 16, 24, 22, 29, w_out)

    # Under-seat cast shadow across upper apron (y=23)
    hline(img, 6, 21, 23, dw_1)
    px(img, 21, 23, dw_0)

    # Arch bridge joining the two feet (y=24)
    hline(img, 6, 9, 24, w_m4)
    hline(img, 10, 16, 24, w_m3)
    hline(img, 17, 19, 24, w_m3)
    hline(img, 20, 21, 24, w_d1)
    hline(img, 11, 15, 24, w_out)

    # Left wooden foot shading & grain (x=6..9, y=25..28)
    for y in range(25, 29):
        px(img, 6, y, w_l5 if y < 28 else w_m4)
        px(img, 7, y, w_m4)
        px(img, 8, y, w_m3 if y % 2 == 0 else w_m4)
        px(img, 9, y, w_d2)

    # Right wooden foot shading & grain (x=17..21, y=25..28)
    for y in range(25, 29):
        px(img, 17, y, w_m4)
        px(img, 18, y, w_m4 if y < 27 else w_m3)
        px(img, 19, y, w_m3)
        px(img, 20, y, w_d2)
        px(img, 21, y, w_d1)

    # 4. Flat Slotted Seat Board (y=12..22, x=3..26)
    rect(img, 5, 12, 25, 14, w_out)
    rect(img, 3, 13, 26, 21, w_out)
    hline(img, 3, 25, 22, w_out)

    # Sunlit flat seat top plane (y=13..19, x=4..24) in warm golden oak
    for y in range(13, 20):
        for x in range(4, 25):
            if y <= 14:
                c = c_l5 if x < 12 else c_m4
            elif x <= 10 and y <= 17:
                c = c_l6 if (x + y) % 5 != 0 else c_l5
            elif x <= 17:
                c = c_l5
            else:
                c = c_m4
            px(img, x, y, c)

    # Right 3/4 side thickness of flat seat board (x=25, y=13..21)
    vline(img, 25, 13, 17, w_d2)
    vline(img, 25, 18, 21, w_d1)

    # Plank grain lines across flat seat top
    hline(img, 5, 13, 17, c_m4)
    hline(img, 12, 20, 18, c_m4)
    px(img, 8, 16, c_l6)
    px(img, 9, 16, c_l6)

    # Cast shadow from backrest onto right side of flat seat top
    rect(img, 19, 14, 24, 16, c_d2)
    hline(img, 17, 23, 16, c_m3)
    hline(img, 20, 24, 17, c_m3)

    # Crisp sunlit front bevel of seat top (y=19)
    hline(img, 4, 15, 19, c_l6)
    hline(img, 16, 21, 19, c_l5)
    hline(img, 22, 24, 19, c_m4)

    # Thick blunt front end of seat plank (y=20..21 interior, y=22 bottom outline)
    for x in range(4, 25):
        if x < 12:
            c_top = c_m3 if x % 3 != 0 else w_l5
            c_bot = w_m4 if x % 3 != 1 else w_m3
        elif x < 19:
            c_top = w_m4 if x % 3 != 0 else w_m3
            c_bot = w_m3 if x % 3 != 1 else w_d2
        else:
            c_top = w_m3
            c_bot = w_d2
        px(img, x, 20, c_top)
        px(img, x, 21, c_bot)

    # 5. Mortise slot cut across the flat seat board (y=13..15, x=6..23)
    hline(img, 6, 23, 14, dw_0)
    hline(img, 6, 22, 15, w_out)
    px(img, 6, 13, dw_0)
    px(img, 23, 13, dw_0)
    hline(img, 6, 16, 16, c_l6)
    hline(img, 17, 21, 16, c_l5)

    # 6. Broad Oak Backrest Plank leaning diagonally back-up from the slot (y=2..14)
    # Progressive rightward-back shift toward top (x=7..23 at slot -> x=8..24 mid -> x=9..25 top)
    for y in range(2, 15):
        if y == 2:
            xl, xr = 10, 24
            hline(img, xl, xr, y, w_out)
            continue
        elif y <= 5:
            xl, xr = 9, 25
        elif y <= 10:
            xl, xr = 8, 24
        else:
            xl, xr = 7, 23

        px(img, xl, y, w_out)
        px(img, xr, y, w_out)

        if y == 3:
            # Lit top thickness plane of oak backrest
            for x in range(xl + 1, xr):
                if x < xl + 6:
                    px(img, x, y, cha_6)
                elif x < xr - 3:
                    px(img, x, y, w_l6)
                else:
                    px(img, x, y, w_l5)
            continue

        # Shaded 2px 3/4 right thickness edge of backrest plank
        px(img, xr - 1, y, w_d1)
        px(img, xr - 2, y, w_d2)

        # Broad front oak face of backrest
        for x in range(xl + 1, xr - 2):
            if y == 4:
                base = cha_6 if x < xl + 6 else (w_l6 if x < xr - 5 else w_l5)
            elif y <= 8:
                if x <= xl + 3:
                    base = w_l6
                elif x <= xl + 8:
                    base = w_l5
                else:
                    base = w_m4
            elif y <= 12:
                if x <= xl + 3:
                    base = w_l5
                elif x <= xl + 9:
                    base = w_m4
                else:
                    base = w_m3
            else:
                base = w_m3 if x <= xl + 6 else w_d2
            px(img, x, y, base)

    # Diagonal-following oak grain & small knot on backrest face
    vline(img, 11, 5, 9, cha_6)
    vline(img, 10, 9, 12, w_l6)
    vline(img, 13, 5, 11, w_m4)
    vline(img, 16, 4, 9, w_l5)
    vline(img, 16, 10, 13, w_m3)
    vline(img, 19, 5, 11, w_m3)
    px(img, 15, 7, w_m3)
    px(img, 15, 6, w_l6)
    px(img, 16, 7, w_d2)

    # Crisp slot junction seam at y=14 where backrest enters the seat board
    hline(img, 7, 21, 14, w_out)
    px(img, 6, 14, dw_0)
    px(img, 22, 14, dw_0)

    return img


def draw_iron_rod(
    img: Image.Image,
    pts: list[tuple[int, int]],
    c_out: tuple[int, int, int, int],
    c_hi: tuple[int, int, int, int],
    c_mid: tuple[int, int, int, int],
    c_sh: tuple[int, int, int, int],
) -> None:
    for x, y in pts:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                px(img, x + dx, y + dy, c_out)
        px(img, x + 1, y + 1, c_out)
        px(img, x, y + 2, c_out)
        px(img, x + 2, y, c_out)
    for i, (x, y) in enumerate(pts):
        px(img, x, y, c_hi if i % 4 != 3 else c_mid)
        px(img, x + 1, y, c_mid)
        px(img, x, y + 1, c_sh)


def make_biscuit_iron() -> Image.Image:
    """
    32x32 3/4 top-down long-handled cast-iron clamp mould lying on the ground:
    - Lower round black iron plate resting flat on short lugs on the ground.
    - Upper round black iron plate hinged at the back-right neck and tilted slightly ajar,
      revealing a plump golden baked biscuit inside.
    - Two long forged iron handles extending diagonally away toward the upper-right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    k0 = col("kuro", 0)
    k1 = col("kuro", 1)
    k2 = col("kuro", 2)
    k3 = col("kuro", 3)
    k4 = col("kuro", 4)
    k5 = col("kuro", 5)

    st2 = col("steel", 2)
    st3 = col("steel", 3)
    st4 = col("steel", 4)
    st5 = col("steel", 5)

    or0 = col("orange", 0)
    or1 = col("orange", 1)
    or2 = col("orange", 2)
    or3 = col("orange", 3)
    or4 = col("orange", 4)

    ye3 = col("yellow", 3)
    ye4 = col("yellow", 4)
    ye5 = col("yellow", 5)
    cr5 = col("cream", 5)

    sh_core = col("asphalt", 0)
    sh_soft = col("pavement", 0)

    # 1. Ground contact shadow under bottom round plate & lower handle
    for y in range(23, 31):
        for x in range(2, 23):
            d = tilted_ellipse_dist(x, y, 11.8, 26.8, 9.6, 3.3, 0.0)
            if d <= 1.0:
                px(img, x, y, sh_core if d < 0.68 else sh_soft)

    for i in range(9):
        sx = 20 + i
        sy = 23 - i
        px(img, sx, sy, sh_soft)
        px(img, sx + 1, sy, sh_soft)
        if i < 5:
            px(img, sx, sy - 1, sh_core)

    # 2. Lower long iron handle extending diagonally away from (19, 19) to (29, 9)
    lower_pts = [(19 + i, 19 - i) for i in range(11)]
    draw_iron_rod(img, lower_pts, k0, st3, k3, k1)
    rect(img, 28, 7, 30, 10, k0)
    px(img, 28, 8, st4)
    px(img, 29, 8, k4)
    px(img, 30, 8, k0)
    px(img, 29, 9, k2)

    # 3. Lower round black cast-iron plate resting on short ground lugs
    rect(img, 5, 27, 7, 29, k0)
    px(img, 6, 28, k3)
    rect(img, 15, 27, 17, 29, k0)
    px(img, 16, 28, k2)

    for y in range(17, 29):
        for x in range(2, 22):
            d_top = tilted_ellipse_dist(x, y, 11.5, 21.6, 9.4, 4.3, 0.0)
            d_bot = tilted_ellipse_dist(x, y, 11.5, 24.0, 9.2, 4.3, 0.0)
            in_wall = (21.6 <= y <= 24.0) and (abs(x - 11.5) <= 9.3)
            if d_top <= 1.0 or d_bot <= 1.0 or in_wall:
                is_interior = True
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    dt_n = tilted_ellipse_dist(nx, ny, 11.5, 21.6, 9.4, 4.3, 0.0)
                    db_n = tilted_ellipse_dist(nx, ny, 11.5, 24.0, 9.2, 4.3, 0.0)
                    iw_n = (21.6 <= ny <= 24.0) and (abs(nx - 11.5) <= 9.3)
                    if not (dt_n <= 1.0 or db_n <= 1.0 or iw_n):
                        is_interior = False
                        break
                if not is_interior:
                    px(img, x, y, k0)
                elif d_top <= 1.0:
                    d_inner = tilted_ellipse_dist(x, y, 11.5, 21.5, 7.6, 3.1, 0.0)
                    if d_inner <= 1.0:
                        px(img, x, y, k0 if x > 11 else k1)
                    else:
                        if y >= 23 and x <= 11:
                            px(img, x, y, st4 if x <= 8 else k5)
                        elif y >= 23:
                            px(img, x, y, k3 if x <= 16 else k2)
                        else:
                            px(img, x, y, k3 if x <= 9 else k2)
                else:
                    if x <= 7:
                        px(img, x, y, st2 if y == 25 else k3)
                    elif x <= 13:
                        px(img, x, y, k2)
                    else:
                        px(img, x, y, k1)

    for x in range(4, 19):
        y_lip = 25 if 7 <= x <= 16 else 24
        if img.getpixel((x, y_lip + 1))[3] == 255:
            px(img, x, y_lip, k4 if x <= 11 else k3)

    # Dark inner jaw pocket behind biscuit near hinge so no gap exists between plates
    rect(img, 12, 13, 19, 19, k0)
    rect(img, 13, 14, 17, 18, k1)

    # 4. Plump golden baked biscuit nestled inside the slightly parted iron mould
    for y in range(14, 24):
        for x in range(4, 19):
            d_b = tilted_ellipse_dist(x, y, 11.2, 18.8, 7.1, 4.1, 3.0)
            if d_b <= 1.0:
                if y >= 22 or d_b > 0.84:
                    c = or0 if y >= 22 and x >= 13 else or1
                elif y <= 15:
                    c = or1 if x >= 11 else or2
                else:
                    dl = math.hypot((x - 8.0) / 3.2, (y - 18.2) / 2.4)
                    dr = math.hypot((x - 14.0) / 3.0, (y - 18.5) / 2.3)
                    if dl < 0.55:
                        c = ye5
                    elif dl < 0.90 or dr < 0.55:
                        c = ye4
                    elif dr < 0.92:
                        c = ye3 if y <= 19 else or4
                    elif x == 11 and 17 <= y <= 21:
                        c = or2
                    else:
                        c = or4 if x < 12 else or3
                px(img, x, y, c)

    # Crisp golden-butter highlights on biscuit domes
    px(img, 7, 18, cr5)
    px(img, 8, 17, cr5)
    px(img, 13, 18, ye5)
    px(img, 14, 18, ye5)

    # Front rim of lower cast-iron plate overlapping lower base of biscuit
    for x in range(5, 18):
        y_rim = 24 if 7 <= x <= 15 else 23
        px(img, x, y_rim - 1, or0 if x > 12 else or1)
        px(img, x, y_rim, st4 if x <= 10 else (k4 if x <= 14 else k3))

    # 5. Upper long iron handle & back-right hinge knuckle
    upper_pts = [(18 + i, 12 - i) for i in range(10)]
    draw_iron_rod(img, upper_pts, k0, st4, k3, k2)
    rect(img, 26, 2, 29, 4, k0)
    px(img, 27, 1, k0)
    px(img, 28, 1, k0)
    px(img, 27, 2, st5)
    px(img, 28, 2, st4)
    px(img, 27, 3, k3)
    px(img, 28, 3, k2)

    # Forged hinge knuckle joining both round plates at back-right
    rect(img, 18, 13, 21, 19, k0)
    rect(img, 19, 14, 20, 18, k2)
    px(img, 19, 14, k4)
    px(img, 20, 15, st5)
    px(img, 19, 16, k3)

    # 6. Upper round black cast-iron plate tilted slightly ajar above the golden biscuit
    for y in range(6, 17):
        for x in range(2, 21):
            d_under = tilted_ellipse_dist(x, y, 11.0, 11.4, 8.9, 4.3, -11.0)
            if d_under <= 1.0:
                px(img, x, y, k0)

    for y in range(5, 16):
        for x in range(2, 21):
            d_lid = tilted_ellipse_dist(x, y, 11.0, 10.2, 8.9, 4.3, -11.0)
            if d_lid <= 1.0:
                is_inside = True
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if tilted_ellipse_dist(nx, ny, 11.0, 10.2, 8.9, 4.3, -11.0) > 1.0:
                        is_inside = False
                        break
                if not is_inside:
                    px(img, x, y, k0)
                else:
                    d_rec = tilted_ellipse_dist(x, y, 11.0, 10.2, 6.9, 2.9, -11.0)
                    if d_rec > 1.0:
                        if y <= 8 and x <= 12:
                            c = st5 if (6 <= x <= 10 and y <= 7) else st4
                        elif x <= 6 and y <= 11:
                            c = st4
                        elif y >= 12:
                            c = k4 if x <= 11 else k3
                        else:
                            c = k4 if x <= 14 else k3
                        px(img, x, y, c)
                    else:
                        px(img, x, y, k2 if (x + y) < 22 else k1)

    # Subtle embossed cast-iron mould bosses on upper lid top face
    for bx, by in ((8, 9), (12, 8), (9, 11), (13, 11)):
        px(img, bx, by, k4)
        px(img, bx + 1, by, k3)
    px(img, 8, 9, st3)
    px(img, 12, 8, st3)

    return img


def check_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-socket-chair": make_camp_chair(),
        "fa-camp-biscuit-iron": make_biscuit_iron(),
    }

    for sprite_id, img in sprites.items():
        check_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()