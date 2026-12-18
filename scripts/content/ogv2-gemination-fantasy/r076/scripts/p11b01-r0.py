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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {}
VALID_RGB: set[tuple[int, int, int]] = set()
for _ramp, _hexes in PALETTE_HEX.items():
    _cols = []
    for _h in _hexes:
        _rgb = hex_to_rgb(_h)
        VALID_RGB.add(_rgb)
        _cols.append((_rgb[0], _rgb[1], _rgb[2], 255))
    PALETTE[_ramp] = _cols


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def pset(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_forge_barrel_chair() -> Image.Image:
    """
    32x32 3/4 top-down chair made from a half-cut iron-banded wooden barrel,
    angled toward front-left, with a round brown tufted leather seat cushion,
    copper hoop around the low front, and three broad riveted steel back slats
    fanning upward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque soft contact shadow at base (shifted slightly bottom-right from top-left light)
    for y in range(26, 31):
        for x in range(6, 27):
            dx = (x - 16.4) / 9.8
            dy = (y - 27.7) / 2.6
            d = dx * dx + dy * dy
            if d <= 0.68:
                pset(img, x, y, col("ink", 0))
            elif d <= 1.0:
                pset(img, x, y, col("asphalt", 1))

    # 2. Fan-shaped riveted steel backrest (three broad slats fanning upward + rear iron strap)
    left_slat = {
        3: (7, 11),
        4: (6, 12),
        5: (6, 12),
        6: (6, 12),
        7: (7, 12),
        8: (7, 13),
        9: (7, 13),
        10: (8, 13),
        11: (8, 13),
        12: (8, 13),
        13: (9, 13),
    }
    center_slat = {
        1: (15, 20),
        2: (14, 21),
        3: (14, 21),
        4: (14, 21),
        5: (14, 21),
        6: (14, 21),
        7: (14, 20),
        8: (15, 20),
        9: (15, 20),
        10: (15, 20),
        11: (15, 20),
        12: (15, 20),
    }
    right_slat = {
        3: (25, 28),
        4: (24, 29),
        5: (23, 29),
        6: (23, 29),
        7: (22, 29),
        8: (22, 28),
        9: (22, 28),
        10: (21, 27),
        11: (21, 27),
        12: (21, 26),
        13: (21, 26),
        14: (21, 26),
    }

    def paint_slat(scanlines: dict[int, tuple[int, int]], shade_bias: int) -> None:
        ys = sorted(scanlines.keys())
        y_min, y_max = ys[0], ys[-1]
        for y in ys:
            xl, xr = scanlines[y]
            for x in range(xl, xr + 1):
                is_top = (y == y_min) or (y - 1 in scanlines and (x < scanlines[y - 1][0] or x > scanlines[y - 1][1]))
                is_bot = (y == y_max)
                is_left = (x == xl)
                is_right = (x == xr)
                if is_top or is_bot or is_left or is_right:
                    pset(img, x, y, col("steel", 0))
                else:
                    # Top-left metallic highlight + diagonal brushed steel sheen
                    if y == y_min + 1 or x == xl + 1:
                        s_idx = min(6, 5 + shade_bias)
                    else:
                        u = (x - xl) / max(1, xr - xl)
                        v = (y - y_min) / max(1, y_max - y_min)
                        val = 4.6 - 1.5 * u - 1.4 * v + shade_bias * 0.5
                        if abs((x - xl) - (y - y_min)) <= 1 and v < 0.65:
                            val += 0.7
                        s_idx = max(1, min(6, int(round(val))))
                    pset(img, x, y, col("steel", s_idx))

    paint_slat(left_slat, 0)
    paint_slat(center_slat, 0)
    paint_slat(right_slat, -1)

    # Rivets near upper edge of each broad steel slat
    upper_rivets = [(8, 5), (10, 5), (16, 3), (19, 3), (25, 5), (27, 6)]
    for rx, ry in upper_rivets:
        pset(img, rx, ry, col("steel", 6))
        pset(img, rx, ry + 1, col("steel", 1))

    # Curved forged-iron backrest mounting strap tying the 3 slats along the upper barrel rim
    for x in range(8, 27):
        yb = int(round(9.5 + 0.036 * (x - 16.2) ** 2))
        pset(img, x, yb - 1, col("kuro", 0))
        shade = 4 if x < 13 else (3 if x < 20 else 2)
        pset(img, x, yb, col("kuro", shade))
        pset(img, x, yb + 1, col("kuro", max(1, shade - 1)))
        pset(img, x, yb + 2, col("kuro", 0))
    pset(img, 7, 12, col("kuro", 0))
    pset(img, 27, 14, col("kuro", 0))

    for rx in (10, 14, 18, 22, 25):
        yb = int(round(9.5 + 0.036 * (rx - 16.2) ** 2))
        pset(img, rx, yb, col("steel", 6))
        pset(img, rx, yb + 1, col("kuro", 1))

    # 3. Back cutaway wooden barrel rim & interior shadow behind cushion
    for y in range(11, 18):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 15.5) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.0 and y <= 16:
                if d > 0.80:
                    if y <= 13 and x < 18:
                        pset(img, x, y, col("cedar", 4))
                    elif y <= 14:
                        pset(img, x, y, col("cedar", 3))
                    else:
                        pset(img, x, y, col("wood", 2))
                else:
                    pset(img, x, y, col("darkwood", 1))
    # Crisp wood[0] top-back rim outline only where backrest isn't covering
    for x in range(6, 26):
        for y in range(11, 16):
            if img.getpixel((x, y)) in (col("cedar", 4), col("cedar", 3)):
                if img.getpixel((x, y - 1))[3] == 0:
                    pset(img, x, y - 1, col("wood", 0))

    # 4. Plump round brown tufted leather seat cushion (3/4 top plane clearly visible)
    ang = math.radians(-5.0)
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(12, 22):
        for x in range(6, 25):
            ux = (x - 14.8) * ca - (y - 16.6) * sa
            uy = (x - 14.8) * sa + (y - 16.6) * ca
            nx = ux / 8.7
            ny = uy / 4.4
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.83:
                    # Soft leather perimeter crease
                    if nx + ny < -0.3:
                        pset(img, x, y, col("floorwood", 1))
                    else:
                        pset(img, x, y, col("floorwood", 0))
                else:
                    # Domed leather shading with top-left light
                    nz = math.sqrt(max(0.0, 1.0 - d))
                    light = -0.58 * nx - 0.62 * ny + 0.53 * nz
                    if light > 0.77:
                        c = col("floorwood", 5)
                    elif light > 0.56:
                        c = col("floorwood", 4)
                    elif light > 0.28:
                        c = col("floorwood", 3)
                    elif light > 0.02:
                        c = col("floorwood", 2)
                    else:
                        c = col("floorwood", 1)
                    pset(img, x, y, c)

    # Leather cushion button-tuft dimples
    for tx, ty in ((11, 16), (15, 15), (18, 17)):
        pset(img, tx, ty, col("floorwood", 0))
        pset(img, tx - 1, ty, col("floorwood", 2))
        pset(img, tx, ty + 1, col("floorwood", 4))

    # 5. Half-cut front & side wooden barrel staves, low-front copper hoop, and bottom iron hoop
    stave_seams = {7, 10, 13, 16, 19, 22, 24}

    def barrel_rx(yf: float) -> float:
        return 10.35 - 0.026 * (yf - 20.0) ** 2

    def barrel_y_bot(xf: float) -> int:
        t = max(0.0, 1.0 - ((xf - 15.5) / 9.4) ** 2)
        return int(round(25.3 + 3.7 * math.sqrt(t)))

    def cutaway_y(xf: int) -> int:
        # Low front centered at front-left (x=13), rising smoothly up left & right side wings
        if xf < 13:
            return int(round(20.1 - 5.1 * ((13.0 - xf) / 8.0) ** 1.75))
        return int(round(20.1 - 7.1 * ((xf - 13.0) / 13.0) ** 1.55))

    def ring_y(xf: float, y_mid: float) -> int:
        t = max(0.0, 1.0 - ((xf - 15.5) / 10.7) ** 2)
        return int(round(y_mid - 3.3 * (1.0 - math.sqrt(t))))

    # Paint wooden barrel front/sides
    for y in range(13, 30):
        rx = barrel_rx(y)
        xl = int(math.ceil(15.5 - rx))
        xr = int(math.floor(15.5 + rx))
        for x in range(xl, xr + 1):
            yb = barrel_y_bot(x)
            yc = cutaway_y(x)
            if yc <= y <= yb:
                is_outer_side = (x == xl) or (x == xr)
                is_bottom = (y == yb)
                if is_outer_side or is_bottom:
                    pset(img, x, y, col("wood", 0))
                elif y == yc:
                    # Cutaway rim outline
                    pset(img, x, y, col("wood", 0))
                elif y == yc + 1 and (x <= 9 or x >= 19):
                    # Visible sawed wooden stave end-grain thickness on the sloped side wings
                    rim_shade = 5 if x <= 9 else (4 if x <= 22 else 3)
                    pset(img, x, y, col("cedar", rim_shade))
                elif y == yc + 2 and (x <= 8 or x >= 20):
                    pset(img, x, y, col("wood", 1))
                else:
                    # Vertical wooden barrel staves with cylindrical top-left lighting
                    if x in stave_seams:
                        s_col = col("wood", 1 if x < 18 else 0)
                    else:
                        nx = (x - 15.5) / max(1.0, rx)
                        # Slight per-stave tonal variation for distinct planks
                        plank_id = sum(1 for s in stave_seams if x > s)
                        grain_mod = 0.22 if (plank_id % 2 == 0) else -0.15
                        shade_f = 4.2 - 2.3 * nx - 0.08 * (y - 19) + grain_mod
                        w_idx = max(1, min(6, int(round(shade_f))))
                        s_col = col("wood", w_idx)
                    pset(img, x, y, s_col)

    # Copper hoop around the low front (hugging right under the low cutaway front)
    for x in range(5, 27):
        rx = barrel_rx(20.5)
        if abs(x - 15.5) <= rx + 0.4:
            yh = ring_y(x, 21.6)
            yc = cutaway_y(x)
            yb = barrel_y_bot(x)
            for dy in (0, 1):
                yy = yh + dy
                if max(yc, 16) <= yy < yb:
                    is_end = abs(x - 15.5) >= rx - 0.6
                    if is_end:
                        pset(img, x, yy, col("orange", 0))
                    else:
                        nx = (x - 15.5) / 10.5
                        if dy == 0:
                            if -0.65 <= nx <= -0.25:
                                c = col("orange", 5)
                            elif nx < 0.05:
                                c = col("brick", 6)
                            elif nx < 0.45:
                                c = col("brick", 5)
                            else:
                                c = col("brick", 3)
                        else:
                            if nx < -0.15:
                                c = col("brick", 4)
                            elif nx < 0.35:
                                c = col("orange", 2)
                            else:
                                c = col("brick", 2)
                        pset(img, x, yy, c)
            # Subtle dark seam directly under the copper hoop
            if yc < yh + 2 < yb and abs(x - 15.5) < rx - 0.8:
                if x in stave_seams:
                    pset(img, x, yh + 2, col("wood", 0))

    # Copper rivets along front hoop
    for rx_riv in (9, 14, 20):
        yh = ring_y(rx_riv, 21.6)
        pset(img, rx_riv, yh, col("kinari", 4) if rx_riv < 16 else col("brick", 6))
        pset(img, rx_riv, yh + 1, col("orange", 1))

    # Forged dark-iron hoop around the lower wooden barrel
    for x in range(6, 26):
        rx = barrel_rx(26.0)
        if abs(x - 15.5) <= rx + 0.5:
            yh = ring_y(x, 26.5)
            yb = barrel_y_bot(x)
            for dy in (0, 1):
                yy = yh + dy
                if 19 <= yy <= yb:
                    is_end = abs(x - 15.5) >= rx - 0.5
                    if is_end or yy == yb:
                        pset(img, x, yy, col("kuro", 0))
                    else:
                        nx = (x - 15.5) / 9.5
                        if dy == 0:
                            if -0.6 <= nx <= -0.2:
                                c = col("steel", 4)
                            elif nx < 0.2:
                                c = col("kuro", 4)
                            elif nx < 0.55:
                                c = col("kuro", 3)
                            else:
                                c = col("kuro", 2)
                        else:
                            c = col("kuro", 2 if nx < 0.1 else 1)
                        pset(img, x, yy, c)

    # Iron rivets along bottom hoop
    for rx_riv in (10, 16, 21):
        yh = ring_y(rx_riv, 26.5)
        pset(img, rx_riv, yh, col("steel", 5))
        pset(img, rx_riv, yh + 1, col("kuro", 0))

    return img


def draw_flatiron_heel_stack() -> Image.Image:
    """
    32x32 3/4 top-down stack of three black triangular cast-iron flatirons
    with curved loop handles and polished silver soles, stacked neatly on top
    of each other on a small wooden board, seen from the side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque soft contact shadow beneath wooden board
    for x in range(3, 29):
        pset(img, x, 30, col("ink", 0) if 4 <= x <= 26 else col("asphalt", 1))
    for y in range(23, 30):
        x_sh = 29 - (y - 23) // 3
        pset(img, x_sh + 1, y + 1, col("asphalt", 1))

    # 2. Small wooden board in 3/4 top-down perspective (y=20..29, x=2..29)
    # Top plane parallelogram: back y=20 (x=5..29) to front y=27 (x=2..26)
    for y in range(20, 28):
        t = (y - 20) / 7.0
        xl = int(round(5.0 - 3.0 * t))
        xr = int(round(29.0 - 3.0 * t))
        for x in range(xl, xr + 1):
            if y == 20 or x == xl or x == xr:
                pset(img, x, y, col("wood", 0))
            elif y == 21:
                pset(img, x, y, col("cedar", 5 if x < 20 else 4))
            elif y == 27:
                # Lit front-top bevel edge of the wooden board
                pset(img, x, y, col("cedar", 5 if x < 16 else 4))
            else:
                # Warm cedar wood grain + subtle contact darkening under the bottom iron
                grain = ((x // 4 + y) % 3)
                base_idx = 4 if x < 14 else (3 if x < 23 else 2)
                if grain == 0 and base_idx < 5:
                    base_idx += 1
                # Shadow cast by bottom iron onto wooden board top
                if 6 <= x <= 25 and 22 <= y <= 26:
                    base_idx = max(1, base_idx - 2)
                    pset(img, x, y, col("wood", base_idx + 1))
                else:
                    pset(img, x, y, col("cedar", base_idx))

    # Front vertical thickness face of wooden board (y=28..29, x=2..26)
    for x in range(2, 27):
        if x == 2 or x == 26:
            pset(img, x, 28, col("wood", 0))
        else:
            shade = 4 if x < 10 else (3 if x < 19 else 2)
            pset(img, x, 28, col("wood", shade))
        pset(img, x, 29, col("wood", 0))

    # Right side shaded thickness face of wooden board
    for y in range(20, 28):
        t = (y - 20) / 7.0
        xr = int(round(29.0 - 3.0 * t))
        pset(img, xr, y + 1, col("wood", 1))
        pset(img, xr, y + 2, col("wood", 0))

    # 3. Helper to draw one 3/4 top-down side-facing triangular flatiron + curved loop handle
    def draw_flatiron(x_nose: int, yc: int, x_front: int, x_back: int, is_top: bool) -> None:
        # Compute top triangular deck scanline bounds [y_back(x), y_front(x)] for each x
        y_back_map: dict[int, int] = {}
        y_front_map: dict[int, int] = {}

        for x in range(x_nose, x_back + 1):
            # Back edge: gently tapers from (x_nose, yc) up-right to (x_back, yc - 2)
            tb = (x - x_nose) / max(1.0, (x_back - x_nose))
            if x == x_nose:
                yb = yc
            elif tb < 0.72:
                yb = yc - 1 if tb >= 0.16 else yc
            else:
                yb = yc - 2

            # Front edge: widens from (x_nose, yc) down-right to (x_front, yc + 2),
            # then angles up-right along the broad heel from (x_front, yc + 2) to (x_back, yc - 2)
            if x <= x_front:
                tf = (x - x_nose) / max(1.0, (x_front - x_nose))
                if x == x_nose:
                    yf = yc
                elif tf < 0.22:
                    yf = yc + 1
                elif tf < 0.76:
                    yf = yc + 1
                else:
                    yf = yc + 2
            else:
                th = (x - x_front) / max(1.0, (x_back - x_front))
                yf = int(round((yc + 2) * (1.0 - th) + (yc - 2) * th))

            y_back_map[x] = yb
            y_front_map[x] = max(yb, yf)

        # A) Polished silver sole plate + dark cast-iron side wall & shaded right heel face
        for x in range(x_nose, x_back + 1):
            yf = y_front_map[x]
            # Sleek taper at the very pointed nose tip (1px wall at tip, 2px solid cast-iron wall along body)
            wall_h = 1 if x <= x_nose + 1 else 2

            if x <= x_front:
                # Front-facing long cast-iron bevel wall
                for dy in range(1, wall_h + 1):
                    yy = yf + dy
                    if x == x_nose:
                        pset(img, x, yy, col("kuro", 0))
                    else:
                        t = (x - x_nose) / max(1.0, (x_front - x_nose))
                        if dy == 1:
                            s_idx = 3 if t < 0.4 else (2 if t < 0.8 else 1)
                        else:
                            s_idx = 2 if t < 0.35 else 1
                        pset(img, x, yy, col("kuro", s_idx))

                # Gleaming polished silver sole along front bottom edge
                y_sole = yf + wall_h + 1
                t = (x - x_nose) / max(1.0, (x_front - x_nose))
                if x == x_nose:
                    pset(img, x, y_sole, col("steel", 5))
                elif t < 0.35:
                    pset(img, x, y_sole, col("coolwhite", 5) if (x == x_nose + 3) else col("steel", 6))
                elif t < 0.75:
                    pset(img, x, y_sole, col("steel", 5))
                else:
                    pset(img, x, y_sole, col("steel", 4))
            else:
                # Right-facing shaded heel face
                for dy in range(1, wall_h + 1):
                    yy = yf + dy
                    pset(img, x, yy, col("kuro", 0 if x == x_back else 1))
                y_sole = yf + wall_h + 1
                pset(img, x, y_sole, col("steel", 2 if x == x_back else 3))

        # B) Triangular black cast-iron 3/4 top plane
        for x in range(x_nose, x_back + 1):
            yb = y_back_map[x]
            yf = y_front_map[x]
            t = (x - x_nose) / max(1.0, (x_back - x_nose))
            for y in range(yb, yf + 1):
                if x == x_nose:
                    pset(img, x, y, col("kuro", 0))
                elif y == yb or x == x_back:
                    # Dark cast-iron back/heel top outline
                    pset(img, x, y, col("kuro", 0))
                elif y == yf and x <= x_front:
                    # Crisp lit top-front bevel edge separating top triangle from side wall
                    b_idx = 5 if t < 0.45 else (4 if t < 0.82 else 3)
                    pset(img, x, y, col("kuro", b_idx))
                else:
                    # Interior of triangular top deck (lit top-left near nose, darker under handle/heel)
                    if t < 0.32:
                        pset(img, x, y, col("kuro", 4))
                    elif t < 0.68:
                        # Subtle shadow directly beneath the handle arch
                        pset(img, x, y, col("kuro", 2 if is_top else 1))
                    else:
                        pset(img, x, y, col("kuro", 3 if y < yf else 2))

        # C) Curved black loop handle rising above the triangular top deck
        hx1 = x_nose + 5
        hx2 = x_front - 3
        if is_top:
            # Unobstructed topmost curved handle with generous arch & wooden/iron grip highlight
            # Left & right curved iron strap posts
            pset(img, hx1, yc, col("kuro", 1))
            pset(img, hx1, yc - 1, col("kuro", 3))
            pset(img, hx1, yc - 2, col("kuro", 0))
            pset(img, hx1 + 1, yc - 2, col("kuro", 4))
            pset(img, hx1 + 1, yc - 3, col("kuro", 0))

            pset(img, hx2, yc, col("kuro", 0))
            pset(img, hx2, yc - 1, col("kuro", 2))
            pset(img, hx2, yc - 2, col("kuro", 0))
            pset(img, hx2 - 1, yc - 2, col("kuro", 2))
            pset(img, hx2 - 1, yc - 3, col("kuro", 0))

            # Thick curved top handle bar at y = yc - 4 and yc - 3 (leaving y = yc - 2..yc - 1 open!)
            for x in range(hx1 + 2, hx2 - 1):
                pset(img, x, yc - 4, col("kuro", 0))
                if x <= hx1 + 4:
                    pset(img, x, yc - 3, col("kuro", 5))
                elif x <= hx2 - 3:
                    pset(img, x, yc - 3, col("kuro", 4))
                else:
                    pset(img, x, yc - 3, col("kuro", 2))
            # Rounded arch highlight cap on top-left of grip
            pset(img, hx1 + 3, yc - 4, col("kuro", 5))
            pset(img, hx1 + 4, yc - 4, col("kuro", 4))
        else:
            # Lower stacked iron's curved loop handle: supports the upper iron's silver sole
            # at yc - 3 while keeping a clean transparent arch opening at yc - 2!
            pset(img, hx1, yc, col("kuro", 1))
            pset(img, hx1, yc - 1, col("kuro", 3))
            pset(img, hx1 + 1, yc - 2, col("kuro", 4))
            pset(img, hx1, yc - 2, col("kuro", 0))

            pset(img, hx2, yc, col("kuro", 0))
            pset(img, hx2, yc - 1, col("kuro", 2))
            pset(img, hx2 - 1, yc - 2, col("kuro", 2))
            pset(img, hx2, yc - 2, col("kuro", 0))

            # Top curved handle grip bar at yc - 3 (directly beneath upper iron's silver sole at yc - 4)
            pset(img, hx1 + 1, yc - 3, col("kuro", 0))
            for x in range(hx1 + 2, hx2 - 1):
                shade = 5 if x <= hx1 + 3 else (4 if x <= hx2 - 3 else 2)
                pset(img, x, yc - 3, col("kuro", shade))
            pset(img, hx2 - 1, yc - 3, col("kuro", 0))

    # Draw bottom-to-top so upper irons sit naturally on the curved handles below
    draw_flatiron(x_nose=5, yc=21, x_front=23, x_back=26, is_top=False)
    draw_flatiron(x_nose=6, yc=13, x_front=23, x_back=26, is_top=False)
    draw_flatiron(x_nose=7, yc=5, x_front=23, x_back=26, is_top=True)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forge-barrel-chair": (draw_forge_barrel_chair(), (32, 32)),
        "fa-flatiron-heel-stack": (draw_flatiron_heel_stack(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()