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


PAL = {name: [(*hex_to_rgb(c), 255) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def draw_shadow_oval(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    inner_col: tuple[int, int, int, int],
    outer_col: tuple[int, int, int, int],
) -> None:
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                px(img, x, y, inner_col)
            elif d <= 1.0:
                if 0 <= x < img.width and 0 <= y < img.height:
                    cur = img.getpixel((x, y))
                    if cur != inner_col:
                        px(img, x, y, outer_col)


def blit_layer_with_outline(
    img: Image.Image,
    core_pixels: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    outline_coords = set()
    for (x, y) in core_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in core_pixels:
                outline_coords.add(nb)
    for (x, y) in outline_coords:
        px(img, x, y, outline_col)
    for (x, y), col in core_pixels.items():
        px(img, x, y, col)


def dist_to_segment(px_x: float, px_y: float, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float]:
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px_x - x1, px_y - y1
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y), t


def draw_envelope_writing_desk() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    C = PAL["cream"]
    W = PAL["white"]
    P = PAL["pink"]
    R = PAL["red"]
    SH_IN = PAL["asphalt"][0]
    SH_MID = PAL["pavement"][0]
    SH_OUT = PAL["pavement"][1]

    # Soft opaque contact shadow under the desk apron and all four feet
    draw_shadow_oval(img, 23.5, 27.5, 17.5, 2.0, SH_MID, SH_OUT)
    draw_shadow_oval(img, 12.0, 27.0, 3.8, 1.5, SH_IN, SH_MID)
    draw_shadow_oval(img, 35.0, 27.0, 3.8, 1.5, SH_IN, SH_MID)
    draw_shadow_oval(img, 6.5, 29.2, 4.2, 1.7, SH_IN, SH_OUT)
    draw_shadow_oval(img, 40.5, 29.2, 4.2, 1.7, SH_IN, SH_OUT)

    # Back two plum-colored feet (recessed beneath desk in 3/4 space)
    for bx, lit in ((10, True), (33, False)):
        mid_c = P[2] if lit else P[1]
        px(img, bx, 25, P[0])
        px(img, bx + 1, 25, P[1])
        px(img, bx + 2, 25, mid_c)
        px(img, bx + 3, 25, P[1])
        px(img, bx + 4, 25, P[0])

        px(img, bx, 26, P[0])
        px(img, bx + 1, 26, P[1])
        px(img, bx + 2, 26, mid_c)
        px(img, bx + 3, 26, P[1])
        px(img, bx + 4, 26, P[0])

        hspan(img, bx + 1, bx + 3, 27, P[0])

    # Front two plum-colored turned bun feet
    # Front-left foot (x=4..9, y=25..29)
    fl_rows = {
        25: (4, [P[0], P[2], P[3], P[2], P[1], P[0]]),
        26: (4, [P[0], P[3], P[4], P[3], P[2], P[0]]),
        27: (4, [P[0], P[2], P[3], P[2], P[1], P[0]]),
        28: (5, [P[0], P[2], P[1], P[0]]),
        29: (6, [P[0], P[0]]),
    }
    for y, (sx, cols) in fl_rows.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    # Front-right foot (x=38..43, y=25..29)
    fr_rows = {
        25: (38, [P[0], P[2], P[2], P[1], P[1], P[0]]),
        26: (38, [P[0], P[2], P[3], P[2], P[1], P[0]]),
        27: (38, [P[0], P[2], P[2], P[1], P[1], P[0]]),
        28: (39, [P[0], P[1], P[1], P[0]]),
        29: (40, [P[0], P[0]]),
    }
    for y, (sx, cols) in fr_rows.items():
        for i, col in enumerate(cols):
            px(img, sx + i, y, col)

    # Raised triangular envelope flap standing along the back edge (y=1..10)
    hspan(img, 23, 24, 1, C[0])
    for y in range(2, 11):
        hw = (y - 1) * 2 + 1
        xl = 24 - hw
        xr = 23 + hw
        for x in range(xl, xr + 1):
            if x <= xl + 1 or x >= xr - 1:
                px(img, x, y, C[0])
            elif x <= xl + 3:
                px(img, x, y, W[6] if x == xl + 2 else C[6])
            elif x >= xr - 3:
                px(img, x, y, C[3] if x == xr - 3 else C[2])
            elif y >= 4 and (xl + 5 <= x <= xl + 6):
                px(img, x, y, C[2] if x == xl + 5 else C[6])
            elif y >= 4 and (xr - 6 <= x <= xr - 5):
                px(img, x, y, C[2] if x == xr - 5 else C[4])
            else:
                if x < 21:
                    px(img, x, y, C[5])
                elif x <= 29:
                    px(img, x, y, C[4])
                else:
                    px(img, x, y, C[3])

    # Ivory writing desk 3/4 top plane (x=3..44, y=10..18, 9px tall top plane)
    hspan(img, 3, 6, 10, C[0])
    hspan(img, 41, 44, 10, C[0])
    for x in range(7, 41):
        px(img, x, 10, C[2] if x < 26 else C[1])

    for y in range(11, 18):
        px(img, 3, y, C[0])
        px(img, 44, y, C[0])
        for x in range(4, 44):
            if x == 4:
                col = W[6]
            elif x < 18:
                col = C[6]
            elif x < 35:
                col = C[5]
            else:
                col = C[4]
            if y == 11 and 7 <= x <= 40:
                col = C[4] if x < 25 else C[3]
            px(img, x, y, col)

    # Recessed writing blotter / envelope panel inlay on desktop (x=8..39, y=12..15)
    hspan(img, 8, 39, 12, C[3])
    hspan(img, 8, 25, 15, W[6])
    hspan(img, 26, 39, 15, C[6])
    for y in range(12, 16):
        px(img, 8, y, C[3])
        px(img, 39, y, C[5])
    # Subtle envelope-flap corner diagonals on top writing panel
    px(img, 9, 13, C[4])
    px(img, 10, 14, C[4])
    px(img, 38, 13, C[3])
    px(img, 37, 14, C[3])

    #Lit front lip of desktop (y=17) and overhanging bevel edge (y=18)
    for x in range(4, 44):
        if x < 22:
            px(img, x, 17, W[6])
        elif x < 36:
            px(img, x, 17, C[6])
        else:
            px(img, x, 17, C[5])

    px(img, 3, 18, C[0])
    px(img, 44, 18, C[0])
    for x in range(4, 44):
        px(img, x, 18, C[3] if x < 26 else C[2])

    # Desk front body & drawer apron (x=4..43, y=19..25)
    draw.rectangle([4, 19, 43, 25], outline=C[0], fill=C[4])
    for y in range(19, 25):
        for x in range(5, 43):
            if y == 19:
                px(img, x, y, C[2] if x < 25 else C[1])
            elif x <= 8:
                px(img, x, y, C[5] if x == 5 else (C[4] if x <= 7 else C[3]))
            elif x >= 39:
                px(img, x, y, C[3] if x <= 40 else C[2])
            else:
                px(img, x, y, C[4] if x < 25 else C[3])
    hspan(img, 4, 43, 25, C[0])

    # Front drawer frame (x=9..38, y=19..24) with envelope-fold creases
    hspan(img, 9, 38, 19, C[1])
    hspan(img, 9, 38, 24, C[2])
    for y in range(19, 25):
        px(img, 9, y, C[1])
        px(img, 38, y, C[1])
    hspan(img, 10, 23, 20, C[5])
    hspan(img, 24, 37, 20, C[4])

    # Diagonal envelope fold seams converging toward the central wax seal
    for i, x in enumerate(range(10, 20)):
        fy = 20 + (i // 3)
        px(img, x, fy, C[2])
        if fy + 1 <= 23:
            px(img, x, fy + 1, C[5])
    for i, x in enumerate(range(37, 27, -1)):
        fy = 20 + (i // 3)
        px(img, x, fy, C[1] if i < 4 else C[2])
    for i, x in enumerate(range(11, 20)):
        fy = 23 - (i // 4)
        px(img, x, fy, C[2])
    for i, x in enumerate(range(36, 27, -1)):
        fy = 23 - (i // 4)
        px(img, x, fy, C[2])

    # Drop shadow of large wax seal on drawer front
    for sx, sy in ((28, 20), (29, 21), (29, 22), (29, 23), (28, 24), (27, 25)):
        px(img, sx, sy, C[1])

    # Large red wax seal centered on the front drawer (x=19..28, y=17..25)
    wax_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    cx, cy = 23.5, 21.5
    for y in range(17, 26):
        for x in range(19, 29):
            dx = (x - cx) / 4.2
            dy = (y - cy) / 3.7
            ang = math.atan2(dy, dx)
            lobe = 0.08 * math.cos(5.0 * ang + 0.6)
            r = math.hypot(dx, dy)
            if r <= 0.96 + lobe:
                if r >= 0.64:
                    # Raised melted wax rim
                    light = -dx - dy
                    if light > 0.7:
                        col = R[5]
                    elif light > 0.15:
                        col = R[4]
                    elif light > -0.45:
                        col = R[3]
                    else:
                        col = R[2]
                elif r >= 0.42:
                    # Sunken inner stamp groove (inverted interior shadow)
                    light = -dx - dy
                    col = R[1] if light > 0.0 else R[2]
                else:
                    # Central embossed wax crest
                    col = R[4] if (x + y) <= 44 else R[3]
                wax_core[(x, y)] = col

    blit_layer_with_outline(img, wax_core, R[0])

    return img


def draw_wizard_hat_hamper() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    INK = PAL["ink"]          # #1a1226, #2b203f, #3d2f52
    PLUM = PAL["rooftile"][1] # #562945
    VIO_MID = PAL["concrete"][1] # #544c68
    VIO_LT = PAL["white"][0]  # #6e6a84
    VIO_HI = PAL["white"][1]  # #9490a4
    YEL = PAL["yellow"]

    SH_IN = PAL["asphalt"][0]
    SH_MID = PAL["pavement"][0]
    SH_OUT = PAL["pavement"][1]

    # Ground contact shadow beneath both hamper base and leaning cone lid
    draw_shadow_oval(img, 15.0, 41.8, 10.5, 2.8, SH_MID, SH_OUT)
    draw_shadow_oval(img, 15.0, 41.5, 7.5, 1.8, SH_IN, SH_MID)
    draw_shadow_oval(img, 20.5, 43.8, 8.8, 2.8, SH_MID, SH_OUT)
    draw_shadow_oval(img, 20.5, 43.5, 6.0, 1.8, SH_IN, SH_MID)

    # 1. Purple wicker hamper cylindrical body (x=6..25, y=16..42)
    hamper_ramp = [INK[0], INK[1], PLUM, INK[2], VIO_MID, VIO_LT, VIO_HI]
    body_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for x in range(7, 25):
        taper = 1 if (x in (7, 24)) else 0
        y_bot = 41 + (1 if 11 <= x <= 19 else 0) - taper
        for y in range(16, y_bot + 1):
            if y >= 28 and (x == 7 or x == 24):
                continue
            # Cylindrical horizontal shading (top-left light)
            if x <= 10:
                base_idx = 5
            elif x <= 15:
                base_idx = 4
            elif x <= 19:
                base_idx = 3
            else:
                base_idx = 2

            yc = y - (1 if 11 <= x <= 19 else 0)
            if y >= y_bot - 1:
                # Thick braided base rim
                braid = ((x + y) % 3) - 1
                idx = max(1, min(6, base_idx + braid))
            else:
                # Interwoven purple wicker basketweave pattern
                course = yc // 2
                phase = (x + (course % 2) * 2) % 4
                if phase == 3:
                    # Vertical wicker stake
                    idx = max(1, min(6, base_idx + (1 if (yc % 2 == 0) else -1)))
                else:
                    # Horizontal woven reed plait
                    if yc % 2 == 0:
                        idx = min(6, base_idx + 1)
                    else:
                        idx = max(1, base_idx - 1)

            # Cast shadow directly beneath overhanging broad hat brim
            if y <= 18:
                idx = max(1, idx - 2)
            elif y == 19:
                idx = max(1, idx - 1)

            body_core[(x, y)] = hamper_ramp[idx]

    blit_layer_with_outline(img, body_core, INK[0])

    # 2. Broad wizard-hat brim around the hamper's open rim (x=1..30, y=3..18)
    brim_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    bcx, bcy = 15.5, 10.5
    rx_out, ry_out = 13.8, 6.5
    for y in range(3, 19):
        for x in range(1, 31):
            wave = 0.55 * math.sin((x - 3.0) / 4.2)
            nx = (x - bcx) / rx_out
            ny = (y - bcy - wave) / ry_out
            r = math.hypot(nx, ny)
            if r <= 1.0:
                if r < 0.34:
                    # Hollow open rim interior showing shaded back inner wicker wall
                    if ny < -0.05 or nx < -0.08:
                        col = INK[0]
                    elif nx < 0.16:
                        col = INK[1]
                    else:
                        weave_dot = ((x + y) % 2 == 0)
                        col = PLUM if weave_dot else INK[2]
                elif r < 0.49:
                    # Raised braided inner rim around open mouth
                    if abs(r - 0.35) < 0.05:
                        col = INK[0]
                    else:
                        light = -nx * 0.8 - ny * 0.9
                        if light > 0.25:
                            col = VIO_HI
                        elif light > -0.15:
                            col = VIO_LT
                        elif light > -0.45:
                            col = VIO_MID
                        else:
                            col = INK[2]
                else:
                    # Broad wizard-hat brim surface with subtle concentric woven ribs
                    light = -nx * 0.75 - ny * 0.95
                    rib = 0.10 if (int(r * 12) % 2 == 0) else -0.08
                    val = light + rib
                    # Front brim thickness lip
                    if r > 0.88 and ny > 0.25:
                        col = INK[1] if nx > 0.1 else INK[2]
                    elif val > 0.52:
                        col = VIO_HI
                    elif val > 0.14:
                        col = VIO_LT
                    elif val > -0.22:
                        col = VIO_MID
                    elif val > -0.55:
                        col = PLUM if ((x + y) % 2 == 0) else INK[2]
                    else:
                        col = INK[1]
                brim_core[(x, y)] = col

    blit_layer_with_outline(img, brim_core, INK[0])

    # 3. Crooked cone lid leaning against the front with its gold band showing
    cone_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Crooked upper tip spine points: bends from (16.5, 26) up-left and curls down to (8.2, 24.8)
    tip_spine = [
        (16.6, 26.5, 2.7),
        (15.6, 24.0, 2.2),
        (13.8, 22.2, 1.7),
        (11.6, 22.0, 1.3),
        (9.8, 23.2, 0.9),
        (8.4, 24.8, 0.55),
    ]

    for y in range(20, 46):
        for x in range(7, 29):
            in_cone = False
            nx_local = 0.0
            is_tip = False

            # Lower conical body + tilted rounded base rim (y=26..44)
            if 26 <= y <= 44:
                t = max(0.0, min(1.15, (41.0 - y) / 15.0))
                cx_row = 20.3 - 3.7 * t
                hw_row = 7.3 - 4.5 * t
                if hw_row > 0.4:
                    y_rim_curve = 41.4 + 2.3 * math.sqrt(max(0.0, 1.0 - ((x - 20.3) / 7.4) ** 2))
                    if y <= y_rim_curve and abs(x - cx_row) <= hw_row:
                        in_cone = True
                        nx_local = (x - cx_row) / hw_row

            # Crooked upper tip segments (y=20..27)
            best_d = 999.0
            best_rad = 1.0
            best_seg_ny = 0.0
            for i in range(len(tip_spine) - 1):
                x1, y1, r1 = tip_spine[i]
                x2, y2, r2 = tip_spine[i + 1]
                d, seg_t = dist_to_segment(float(x), float(y), x1, y1, x2, y2)
                rad = r1 + (r2 - r1) * seg_t
                if d <= rad and (d - rad) < (best_d - best_rad):
                    best_d = d
                    best_rad = rad
                    proj_y = y1 + (y2 - y1) * seg_t
                    best_seg_ny = (y - proj_y) / max(0.5, rad)

            if best_d <= best_rad:
                in_cone = True
                is_tip = True

            if not in_cone:
                continue

            # Determine material on cone lid (gold band vs purple cone vs bend crease)
            y_rim_here = 41.4 + 2.3 * math.sqrt(max(0.0, 1.0 - ((x - 20.3) / 7.5) ** 2))
            band_bot = y_rim_here - 1.8
            band_top = band_bot - 4.0

            if not is_tip and (band_top <= y <= band_bot):
                # Gold band wrapping across the front of the cone lid
                if y <= band_top + 0.85 or y >= band_bot - 0.75:
                    col = YEL[0]
                else:
                    if nx_local < -0.38:
                        col = YEL[4]
                    elif nx_local < 0.05:
                        col = YEL[5]
                    elif nx_local < 0.42:
                        col = YEL[3]
                    elif nx_local < 0.72:
                        col = YEL[2]
                    else:
                        col = YEL[1]
            elif is_tip and y <= 26:
                # Crooked wizard-hat tip shading (top ridge bright, underside shaded)
                if best_seg_ny < -0.25:
                    col = VIO_HI
                elif best_seg_ny < 0.2:
                    col = VIO_LT
                elif best_seg_ny < 0.55:
                    col = VIO_MID
                else:
                    col = INK[1]
            else:
                # Main purple cone body + base lip + fold crease at y=26..27
                crease = (26 <= y <= 27) and (nx_local > -0.3)
                rib = 0.08 if ((x + y) % 3 == 0) else 0.0
                shade = -nx_local + rib
                if crease:
                    col = INK[1] if nx_local > 0.2 else INK[2]
                elif y > band_bot and y >= y_rim_here - 0.8:
                    # Rolled base lip of lid
                    col = VIO_LT if nx_local < -0.1 else (VIO_MID if nx_local < 0.35 else INK[2])
                elif shade > 0.52:
                    col = VIO_HI
                elif shade > 0.15:
                    col = VIO_LT
                elif shade > -0.22:
                    col = VIO_MID
                elif shade > -0.58:
                    col = PLUM if ((x + y) % 2 == 0) else INK[2]
                else:
                    col = INK[1]

            cone_core[(x, y)] = col

    # Gold buckle accent centered on the front-left of the gold band (x=16..20, y=35..40)
    for bx in range(16, 21):
        for by in range(36, 41):
            if bx in (16, 20) or by in (36, 40):
                cone_core[(bx, by)] = YEL[5] if (bx <= 18 and by <= 38) else YEL[3]
            elif bx == 18 and by == 38:
                cone_core[(bx, by)] = YEL[4]
            else:
                cone_core[(bx, by)] = INK[2]

    # Cast shadow from leaning cone lid onto the hamper wicker behind it
    for (cx_p, cy_p) in cone_core:
        for sx, sy in ((cx_p - 2, cy_p), (cx_p - 1, cy_p - 1)):
            if (sx, sy) in body_core and (sx, sy) not in cone_core:
                px(img, sx, sy, INK[0] if sx == cx_p - 1 else INK[1])

    blit_layer_with_outline(img, cone_core, INK[0])

    return img


def draw_crescent_scissors_seat() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ST = PAL["steel"]           # 0..6 (#1c1c2c .. #cdd2d0)
    GLINT = PAL["coolwhite"][5] # #eef2f2
    BL = PAL["blue"]            # 0..5 (#101a40 .. #a0c0e0)

    SH_IN = PAL["asphalt"][0]
    SH_MID = PAL["pavement"][0]
    SH_OUT = PAL["pavement"][1]

    # Ground contact shadow beneath blade tips and chair center
    draw_shadow_oval(img, 15.5, 28.8, 9.5, 1.7, SH_MID, SH_OUT)
    draw_shadow_oval(img, 6.8, 29.2, 3.2, 1.4, SH_IN, SH_OUT)
    draw_shadow_oval(img, 24.2, 29.2, 3.2, 1.4, SH_IN, SH_OUT)

    # 1. Oversized oval scissor handles rising above the seat as double backrest (y=1..13)
    handles_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    def add_oval_handle(hcx: float, hcy: float, deg: float, is_left: bool) -> None:
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for y in range(1, 14):
            for x in range(1, 31):
                dx = x - hcx
                dy = y - hcy
                rx = dx * ca + dy * sa
                ry = -dx * sa + dy * ca
                d_out = (rx / 4.25) ** 2 + (ry / 5.05) ** 2
                d_in = (rx / 2.35) ** 2 + (ry / 3.15) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    # 3/4 top-left metallic bevel shading
                    light = -(dx / 4.5) * 0.75 - (dy / 5.2) * 0.85
                    # Inner-right / outer-right 3D side extrusion shading
                    if dx > 2.2 or (d_in < 1.38 and dx < -0.3 and dy < -0.3):
                        col = ST[2]
                    elif light > 0.65:
                        col = GLINT
                    elif light > 0.25:
                        col = ST[6]
                    elif light > -0.15:
                        col = ST[5]
                    elif light > -0.5:
                        col = ST[4]
                    else:
                        col = ST[3]
                    handles_core[(x, y)] = col

        # Classic scissor finger-rest tang spur on outer upper side
        if is_left:
            handles_core[(3, 5)] = GLINT
            handles_core[(4, 6)] = ST[6]
            handles_core[(13, 11)] = ST[5]
            handles_core[(14, 12)] = ST[4]
        else:
            handles_core[(28, 5)] = ST[6]
            handles_core[(27, 6)] = ST[5]
            handles_core[(18, 11)] = ST[4]
            handles_core[(17, 12)] = ST[3]

    add_oval_handle(9.6, 6.9, -17.0, True)
    add_oval_handle(21.4, 6.9, 17.0, False)
    blit_layer_with_outline(img, handles_core, ST[0])

    # 2. Two crossed crescent-curved silver blades forming the legs (y=20..29)
    def build_blade_core(left_to_right: bool, is_front: bool) -> dict[tuple[int, int], tuple[int, int, int, int]]:
        pts = []
        steps = 16
        for i in range(steps + 1):
            t = i / steps
            if left_to_right:
                bx = 7.2 + 16.8 * t
            else:
                bx = 23.8 - 16.8 * t
            # Graceful crescent arc sweeping downward to pointed tips
            by = 20.2 + 8.1 * t + 0.85 * math.sin(math.pi * t)
            brad = 1.45 * (1.0 - 0.58 * (t ** 1.35))
            pts.append((bx, by, brad, t))

        bcore: dict[tuple[int, int], tuple[int, int, int, int]] = {}
        for y in range(20, 30):
            for x in range(4, 28):
                best_margin = -999.0
                best_t = 0.0
                best_ny = 0.0
                for i in range(len(pts) - 1):
                    x1, y1, r1, t1 = pts[i]
                    x2, y2, r2, t2 = pts[i + 1]
                    d, st = dist_to_segment(float(x), float(y), x1, y1, x2, y2)
                    rad = r1 + (r2 - r1) * st
                    margin = rad - d
                    if margin >= 0.0 and margin > best_margin:
                        best_margin = margin
                        best_t = t1 + (t2 - t1) * st
                        proj_y = y1 + (y2 - y1) * st
                        best_ny = (y - proj_y) / max(0.45, rad)

                if best_margin >= 0.0:
                    # Sharp gleaming top bevel edge + hollow-ground blade face + 3/4 underside depth
                    if best_ny < -0.22:
                        col = GLINT if is_front else ST[6]
                    elif best_ny < 0.28:
                        col = ST[6] if is_front else ST[5]
                    elif best_ny < 0.65:
                        col = ST[4] if is_front else ST[3]
                    else:
                        col = ST[2]
                    # Cast shadow under seat overhang and behind crossing blade
                    if y <= 21:
                        col = ST[2] if col in (ST[3], ST[2]) else ST[3]
                    elif not is_front and 0.34 <= best_t <= 0.66:
                        col = ST[2] if best_ny > 0.0 else ST[3]
                    bcore[(x, y)] = col
        return bcore

    # Back crossed blade (upper-left to lower-right)
    blade_back = build_blade_core(left_to_right=True, is_front=False)
    blit_layer_with_outline(img, blade_back, ST[0])

    # Front crossed blade (upper-right to lower-left)
    blade_front = build_blade_core(left_to_right=False, is_front=True)
    blit_layer_with_outline(img, blade_front, ST[0])

    # Central silver scissor pivot screw where the two blades cross
    px(img, 15, 24, GLINT)
    px(img, 16, 24, ST[5])
    px(img, 15, 25, ST[4])
    px(img, 16, 25, ST[1])

    # 3. Plush blue velvet chair seat in 3/4 top-down view (x=5..26, y=11..21)
    seat_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(12, 21):
        if y == 12:
            xl, xr = 7, 24
        elif y in (13, 20):
            xl, xr = 6, 25
        else:
            xl, xr = 6, 25

        for x in range(xl, xr + 1):
            if y == 12 and x in (7, 24):
                continue
            if y == 20 and x in (6, 25):
                continue

            if y <= 17:
                # 3/4 plush velvet top plane (6px tall top surface + piped lip)
                nx = (x - 15.5) / 10.0
                ny = (y - 14.5) / 3.0
                light = -nx * 0.65 - ny * 0.55
                if light > 0.45:
                    col = BL[5]
                elif light > -0.10:
                    col = BL[4]
                elif light > -0.55:
                    col = BL[3]
                else:
                    col = BL[2]

                # Subtle shadow at back where scissor handle shanks attach
                if y == 12 and (11 <= x <= 14 or 17 <= x <= 20):
                    col = BL[2]
            elif y == 18:
                # Raised velvet welt piping separating top plane from front bolster
                if x < 14:
                    col = BL[5]
                elif x < 21:
                    col = BL[4]
                else:
                    col = BL[3]
            else:
                # Front cushion thickness bolster (y=19..20)
                if y == 19:
                    col = BL[3] if x < 14 else (BL[2] if x < 21 else BL[1])
                else:
                    col = BL[2] if x < 14 else BL[1]

            seat_core[(x, y)] = col

    # Plush tufted velvet button indentations on the top cushion plane + vertical front pleats
    for tx in (11, 20):
        seat_core[(tx, 14)] = BL[1]
        seat_core[(tx - 1, 14)] = BL[2]
        seat_core[(tx, 13)] = BL[2]
        seat_core[(tx + 1, 15)] = BL[5] if tx == 11 else BL[4]
        seat_core[(tx, 19)] = BL[1]

    blit_layer_with_outline(img, seat_core, BL[0])

    return img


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
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-envelope-writing-desk", (48, 32), draw_envelope_writing_desk()),
        ("fa-wizard-hat-hamper", (32, 48), draw_wizard_hat_hamper()),
        ("fa-crescent-scissors-seat", (32, 32), draw_crescent_scissors_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()