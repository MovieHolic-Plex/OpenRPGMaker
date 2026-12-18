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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(hx) for hx in shades] for name, shades in PALETTE.items()
}
VALID_RGBS: set[tuple[int, int, int]] = {
    (r, g, b) for shades in RAMPS.values() for (r, g, b, _) in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    shades = RAMPS[ramp]
    return shades[max(0, min(len(shades) - 1, idx))]


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_lemon_slice_soap() -> Image.Image:
    """32x16: Shallow half-round pine box holding 3 upright lemon-yellow soap wedges."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Opaque soft contact shadow beneath the pine box
    hline(img, 4, 27, 14, c("ink", 0))
    px(img, 3, 14, c("ink", 1))
    px(img, 28, 14, c("ink", 1))
    px(img, 2, 13, c("ink", 1))
    px(img, 29, 13, c("ink", 1))

    # Half-round pine box back curved wall & D-shaped interior (3/4 top-down)
    y_tops = {}
    for x in range(1, 31):
        dx = (x - 15.5) / 14.5
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_tops[x] = int(round(9.0 - 6.8 * arc))

    for x in range(1, 31):
        yt = y_tops[x]
        # Inside hollow & inner curved pine wall (top-left light shades inner-left, lights inner-right)
        for y in range(yt + 2, 9):
            if x < 10:
                px(img, x, y, c("cedar", 1 if y > yt + 3 else 2))
            elif x < 21:
                px(img, x, y, c("cedar", 2))
            else:
                px(img, x, y, c("cedar", 3 if y < 8 else 2))

        # 1px top flat plane of the curved pine back rim
        if yt + 1 <= 8:
            rim_col = c("cedar", 6 if x < 13 else (5 if x < 22 else 4))
            px(img, x, yt + 1, rim_col)

    # Watertight dark pine outline along the half-round back curve
    for x in range(1, 31):
        yt = y_tops[x]
        y_left = y_tops.get(x - 1, 9)
        y_right = y_tops.get(x + 1, 9)
        y_span = max(yt, min(9, max(y_left, y_right) - 1))
        for y in range(yt, y_span + 1):
            px(img, x, y, c("cedar", 0))

    # Helper to draw an upright lemon-yellow soap wedge with curved white rind edge
    def draw_soap_wedge(rows: list[tuple[int, int, str]]) -> None:
        ch_map = {
            "O": c("cream", 0),
            "Z": c("yellow", 0),
            "P": c("yellow", 4),
            "W": c("white", 6),
            "w": c("white", 5),
            "v": c("white", 4),
            "u": c("white", 3),
            "s": c("white", 2),
            "5": c("yellow", 5),
            "4": c("yellow", 4),
            "3": c("yellow", 3),
            "2": c("yellow", 2),
            "1": c("yellow", 1),
            "c": c("cedar", 1),
        }
        for x0, y, pattern in rows:
            for i, ch in enumerate(pattern):
                if ch != ".":
                    px(img, x0 + i, y, ch_map[ch])

    # Left upright soap wedge (x=5..11, y=2..8, slight 3D yellow peel bevel on top-left)
    draw_soap_wedge([
        (5, 2, ".ZOOO.."),
        (5, 3, "ZPWWwO."),
        (5, 4, "OW543vO"),
        (5, 5, "OW453vO"),
        (5, 6, "Ow534uO"),
        (5, 7, "Ow352uO"),
        (5, 8, "cv232sc"),
    ])

    # Center upright soap wedge (x=12..19, y=1..8, tallest centerpiece rising from the box)
    draw_soap_wedge([
        (12, 1, "..OOOO.."),
        (12, 2, ".ZWWwwO."),
        (12, 3, "OWw543vO"),
        (12, 4, "OW4353vO"),
        (12, 5, "Ow5432uO"),
        (12, 6, "Ow3544uO"),
        (12, 7, "Ov3252sO"),
        (12, 8, "cv2321sc"),
    ])

    # Right upright soap wedge (x=20..26, y=2..8, shaded slightly on right side)
    draw_soap_wedge([
        (20, 2, "..OOO.."),
        (20, 3, ".OWwvO."),
        (20, 4, "Ow543uO"),
        (20, 5, "Ow352uO"),
        (20, 6, "Ov434sO"),
        (20, 7, "Ov242sO"),
        (20, 8, "cu221sc"),
    ])

    # Straight front lip of the shallow half-round pine box (y=9..13)
    # Top thickness plane of the straight front board (y=9)
    px(img, 1, 9, c("cedar", 0))
    px(img, 30, 9, c("cedar", 0))
    for x in range(2, 30):
        if x < 14:
            col = c("cedar", 6)
        elif x < 23:
            col = c("cedar", 5)
        else:
            col = c("cedar", 4)
        if x in (11, 12, 19, 20):
            col = c("cedar", 4 if x < 15 else 3)
        px(img, x, 9, col)

    # Subtle 1px curved white rind front tips overlapping/kissing the front lip top edge
    for rx_tip in (6, 13, 21):
        px(img, rx_tip, 9, c("white", 4))
    for rx_tip in (10, 18, 25):
        px(img, rx_tip, 9, c("white", 2))

    # Front vertical pine face (y=10..12) with wood grain & corner joinery pins
    for y in (10, 11):
        px(img, 1, y, c("cedar", 0))
        px(img, 30, y, c("cedar", 0))
    px(img, 2, 12, c("cedar", 0))
    px(img, 29, 12, c("cedar", 0))
    hline(img, 3, 28, 13, c("cedar", 0))

    for x in range(2, 30):
        # Row 10: upper front board
        c10 = c("cedar", 5 if 4 <= x <= 9 else (4 if x < 21 else 3))
        px(img, x, 10, c10)
        # Row 11: mid front board with horizontal grain streaks
        if x in (6, 7, 8, 15, 16):
            c11 = c("cedar", 5 if x < 12 else 4)
        elif x in (10, 11, 12, 22, 23, 24):
            c11 = c("cedar", 2)
        else:
            c11 = c("cedar", 4 if x < 14 else (3 if x < 24 else 2))
        px(img, x, 11, c11)

    for x in range(3, 29):
        # Row 12: lower shaded front bevel
        c12 = c("cedar", 3 if x < 11 else (2 if x < 22 else 1))
        px(img, x, 12, c12)

    # Pine box corner joinery pins
    px(img, 3, 11, c("cedar", 1))
    px(img, 28, 11, c("cedar", 1))

    return img


def draw_knit_sock_bin() -> Image.Image:
    """32x32: Squat wicker bin filled with 3 pairs of thick rolled socks & bent blue toe."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow under squat wicker bin
    hline(img, 6, 25, 29, c("ink", 0))
    hline(img, 4, 5, 29, c("ink", 1))
    hline(img, 26, 27, 29, c("ink", 1))
    hline(img, 8, 23, 30, c("ink", 1))
    px(img, 4, 28, c("ink", 1))
    px(img, 27, 28, c("ink", 1))

    # Back braided rim & dark hollow interior of wicker bin (y=5..15)
    for y in range(6, 16):
        x_pad = 5 if y == 6 else (4 if y == 7 else 3)
        for x in range(x_pad, 32 - x_pad):
            px(img, x, y, c("cha", 1 if y > 8 else 0))

    # Back braided wicker rim arch (visible behind/between sock pairs at y=5..7)
    hline(img, 6, 25, 5, c("cha", 0))
    for x in range(5, 27):
        twist = (x // 2) % 2
        shade = 6 if x < 14 else (5 if x < 21 else 4)
        px(img, x, 6, c("cha", shade - twist))

    # Helper to draw a plump upright rolled sock pair with spiral top and broad striped cuff
    def draw_rolled_pair(
        x0: int,
        y0: int,
        width: int,
        main_ramp: str,
        stripe_ramp: str,
        right_bias: int = 0,
    ) -> None:
        x1 = x0 + width - 1
        cx = (x0 + x1) / 2.0

        # Plump cylinder cuff body (y0+3 .. y0+12)
        for y in range(y0 + 3, y0 + 13):
            dy_rel = y - y0
            # Broad horizontal cuff stripes: top main band, broad light stripe, lower main band
            is_stripe = 6 <= dy_rel <= 8 or dy_rel >= 11
            ramp = stripe_ramp if is_stripe else main_ramp
            max_idx = len(RAMPS[ramp]) - 1

            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    px(img, x, y, c(ramp, 0))
                    continue
                # Cylindrical shading + 1px vertical knit ribbing texture
                nx = (x - cx) / (width * 0.5)
                rib = 1 if ((x - x0) % 2 == 1 and dy_rel >= 5) else 0
                if nx < -0.25:
                    idx = max_idx - rib
                elif nx < 0.25:
                    idx = max_idx - 1 - (rib if is_stripe else 0)
                else:
                    idx = max(1, max_idx - 2 - right_bias - rib)
                px(img, x, y, c(ramp, idx))

        # Rolled spiral top plane in 3/4 view (y0 .. y0+4)
        ry_top = 2.3
        rx_top = (width - 1) * 0.5
        cy_top = y0 + 2.2
        max_m = len(RAMPS[main_ramp]) - 1
        max_s = len(RAMPS[stripe_ramp]) - 1

        for y in range(y0, y0 + 6):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx_top
                dy = (y - cy_top) / ry_top
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= 1.08:
                    if dist >= 0.84 or y == y0:
                        px(img, x, y, c(main_ramp, 0))
                    elif dist >= 0.54:
                        # Outer rolled knit ring
                        lit = -dx * 0.6 - dy * 0.5
                        idx = max_m if lit > 0.15 else (max_m - 1 if lit > -0.25 else max_m - 2)
                        px(img, x, y, c(main_ramp, max(1, idx - right_bias)))
                    elif dist >= 0.25:
                        # Inner contrasting sock layer visible in the spiral roll
                        idx = max_s if dx < 0 else max_s - 1 - right_bias
                        px(img, x, y, c(stripe_ramp, max(2, idx)))
                    else:
                        # Central spiral tuck crease
                        px(img, x, y, c(main_ramp, 1))

        # Front-edge separation shadow where rolled top meets ribbed cuff
        for x in range(x0 + 1, x1):
            px(img, x, y0 + 5, c(main_ramp, max(1, max_m - 2 - (1 if x > cx else 0))))

    # Pair 1 (Left): thick red & cream striped rolled wool socks
    draw_rolled_pair(4, 3, 9, "red", "cream", right_bias=0)

    # Pair 2 (Right): thick forest-green & cream striped rolled wool socks
    draw_rolled_pair(19, 3, 9, "green", "cream", right_bias=1)

    # Pair 3 (Center-Front): thick blue & coolwhite striped rolled wool socks
    draw_rolled_pair(11, 2, 10, "blue", "coolwhite", right_bias=0)

    # Squat wicker bin side braided rims (curving forward from y=7..15)
    for y in range(7, 16):
        # Left braided rim wall
        lx = 2 if 9 <= y <= 14 else 3
        px(img, lx, y, c("cha", 0))
        px(img, lx + 1, y, c("cha", 7 if (y % 2 == 0) else 5))
        if y >= 10:
            px(img, lx + 2, y, c("cha", 6 if (y % 2 == 1) else 4))
            px(img, lx + 3, y, c("cha", 1))
        # Right braided rim wall
        rx = 29 if 9 <= y <= 14 else 28
        px(img, rx, y, c("cha", 0))
        px(img, rx - 1, y, c("cha", 4 if (y % 2 == 0) else 3))
        if y >= 10:
            px(img, rx - 2, y, c("cha", 5 if (y % 2 == 1) else 3))
            px(img, rx - 3, y, c("cha", 1))

    # Small braided wicker side loop handles (y=15..18)
    for y in range(15, 19):
        px(img, 1, y, c("cha", 0))
        px(img, 2, y, c("cha", 6 if y < 17 else 4))
        px(img, 30, y, c("cha", 0))
        px(img, 29, y, c("cha", 4 if y < 17 else 2))
    px(img, 2, 14, c("cha", 0))
    px(img, 2, 19, c("cha", 0))
    px(img, 29, 14, c("cha", 0))
    px(img, 29, 19, c("cha", 0))

    # Squat woven wicker front body (y=15..28), gently tapered toward base
    for y in range(15, 29):
        if y <= 20:
            xl, xr = 3, 28
        elif y <= 25:
            xl, xr = 4, 27
        elif y <= 27:
            xl, xr = 5, 26
        else:
            xl, xr = 6, 25

        if y == 28:
            hline(img, xl, xr, y, c("cha", 0))
            continue

        px(img, xl, y, c("cha", 0))
        px(img, xr, y, c("cha", 0))
        if y in (20, 25, 27):
            px(img, xl + 1, y, c("cha", 1))
            px(img, xr - 1, y, c("cha", 0))

        # Bottom braided base trim at y=27
        if y == 27:
            for x in range(xl + 1, xr):
                base_sh = 4 if x < 14 else (3 if x < 21 else 2)
                px(img, x, y, c("cha", base_sh - (x % 2)))
            continue

        # Alternating horizontal & vertical woven reed lattice (y=16..26)
        band = (y - 16) // 2
        in_band_row = (y - 16) % 2
        for x in range(xl + 1, xr):
            # Base global top-left lighting across curved cylindrical basket front
            if x < 12:
                base = 6
            elif x < 19:
                base = 5
            elif x < 24:
                base = 4
            else:
                base = 3

            cell = ((x - 4) + (band % 2) * 2) % 4
            if cell == 3:
                # Vertical stake weave pinch
                shade = max(1, base - 3)
            else:
                # Plump horizontal woven reed strand
                arch_boost = 1 if (cell == 1 and in_band_row == 0 and x < 18) else 0
                under_dip = 1 if in_band_row == 1 else 0
                shade = min(7, max(2, base + arch_boost - under_dip))
            px(img, x, y, c("cha", shade))

    # Front curved braided wicker rim sweeping across (y=14..16)
    for x in range(3, 29):
        dip = 1 if 8 <= x <= 23 else 0
        ry = 14 + dip
        px(img, x, ry - 1, c("cha", 1))  # Inner rim crease against socks
        twist = ((x + 1) // 2) % 2
        top_sh = (7 if x < 13 else (6 if x < 21 else 4)) - twist
        bot_sh = max(2, top_sh - 2)
        px(img, x, ry, c("cha", top_sh))
        px(img, x, ry + 1, c("cha", bot_sh))
        px(img, x, ry + 2, c("cha", 1 if x < 20 else 0))

    # Drop shadow cast by the flopping bent blue sock toe onto the wicker front
    shadow_coords = [
        (17, 16), (17, 17), (12, 21), (13, 22),
        (14, 23), (15, 23), (16, 23), (17, 23), (18, 23), (19, 23), (20, 23), (21, 23),
        (21, 22), (22, 20), (22, 21), (22, 22),
    ]
    for sx, sy in shadow_coords:
        px(img, sx, sy, c("cha", 0 if sy <= 22 else 1))

    # One bent blue toe flopping forward over the front wicker rim (x=11..21, y=13..22)
    toe_map = {
        "O": c("blue", 0),
        "1": c("blue", 1),
        "2": c("blue", 2),
        "3": c("blue", 3),
        "4": c("blue", 4),
        "5": c("blue", 5),
        "W": c("coolwhite", 5),
        "w": c("coolwhite", 4),
        "v": c("coolwhite", 3),
    }
    toe_rows = [
        (11, 13, ".O543O....."),
        (11, 14, ".OWwvO....."),
        (11, 15, "OO544O....."),
        (11, 16, "O5543O....."),
        (11, 17, "O5443OO...."),
        (11, 18, "O44334OOO.."),
        (11, 19, "O43345443O."),
        (11, 20, ".O33342543O"),
        (11, 21, "..O2221332O"),
        (11, 22, "...OOOOOOO."),
    ]
    for x0, y, pattern in toe_rows:
        for i, ch in enumerate(pattern):
            if ch != ".":
                px(img, x0 + i, y, toe_map[ch])

    return img


def draw_copper_melon_mold() -> Image.Image:
    """32x32: Two-footed oak rack holding a nearly-upright open copper melon pudding mold."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque soft contact shadow beneath the two oak feet and low stretcher rail
    hline(img, 4, 9, 29, c("ink", 0))
    px(img, 3, 29, c("ink", 1))
    px(img, 10, 29, c("ink", 1))
    hline(img, 5, 8, 30, c("ink", 1))

    hline(img, 22, 27, 29, c("ink", 0))
    px(img, 21, 29, c("ink", 1))
    px(img, 28, 29, c("ink", 1))
    hline(img, 23, 26, 30, c("ink", 1))

    hline(img, 10, 21, 28, c("ink", 0))
    hline(img, 11, 20, 29, c("ink", 1))

    # Back layer of the two-footed oak rack: upright side posts & horizontal stretcher
    # Upper back cross-rail peeking between posts and mold shoulders (y=10..12)
    hline(img, 6, 25, 10, c("wood", 0))
    hline(img, 6, 25, 11, c("soil", 3))
    hline(img, 6, 25, 12, c("wood", 0))

    # Left upright oak post (x=3..6, y=8..24) with 3/4 flat square top cap
    hline(img, 4, 6, 8, c("wood", 0))
    px(img, 3, 9, c("wood", 0))
    px(img, 4, 9, c("soil", 5))
    px(img, 5, 9, c("soil", 5))
    px(img, 6, 9, c("wood", 0))
    for y in range(10, 24):
        px(img, 3, y, c("wood", 0))
        px(img, 4, y, c("soil", 4 if y % 4 != 0 else 5))
        px(img, 5, y, c("soil", 3))
        px(img, 6, y, c("wood", 0))

    # Right upright oak post (x=25..28, y=8..24) with 3/4 flat square top cap
    hline(img, 25, 27, 8, c("wood", 0))
    px(img, 25, 9, c("wood", 0))
    px(img, 26, 9, c("soil", 4))
    px(img, 27, 9, c("soil", 4))
    px(img, 28, 9, c("wood", 0))
    for y in range(10, 24):
        px(img, 25, y, c("wood", 0))
        px(img, 26, y, c("soil", 3))
        px(img, 27, y, c("soil", 2 if y % 4 != 0 else 1))
        px(img, 28, y, c("wood", 0))

    # Low horizontal oak stretcher bar connecting the two feet (x=8..23, y=24..27)
    hline(img, 8, 23, 24, c("wood", 0))
    for x in range(8, 24):
        in_mold_shadow = 12 <= x <= 19
        px(img, x, 25, c("soil", 1 if in_mold_shadow else (4 if x < 14 else 3)))
        px(img, x, 26, c("soil", 1 if in_mold_shadow else (3 if x < 14 else 2)))
    hline(img, 8, 23, 27, c("wood", 0))

    # Nearly-upright Copper Melon Mold:
    # 1) Ribbed convex copper exterior top dome visible in 3/4 top-down view (y=2..12)
    cx = 15.5
    cy_front = 16.5
    rx_front = 9.1
    ry_front = 8.3
    lobes = 10

    dome_mask: dict[tuple[int, int], tuple[float, float]] = {}
    for step in range(22, 0, -1):
        s = step / 22.0
        cy_s = cy_front - 6.6 * s
        rx_s = rx_front - 2.3 * s
        ry_s = ry_front - 2.1 * s
        for y in range(2, 16):
            for x in range(6, 26):
                theta = math.atan2(y - cy_s, x - cx)
                mod = 1.0 + 0.085 * math.cos(lobes * theta)
                rn = math.sqrt(((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2) / mod
                if rn <= 1.0:
                    dome_mask[(x, y)] = (theta, s)

    for (x, y), (theta, s) in dome_mask.items():
        # Check if on outer silhouette boundary of the top dome
        is_edge = any(
            (x + dx, y + dy) not in dome_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, c("brick", 0))
            continue

        wave = math.cos(lobes * theta)
        slope = math.sin(lobes * theta)
        # Top-left metallic copper speculars along each exterior melon rib
        light = -((x - cx) / 9.0) * 0.65 + (s - 0.3) * 0.35 + wave * 0.38 - slope * 0.18
        if wave < -0.55:
            col = c("orange", 1) if x < 17 else c("brick", 1)
        elif light > 0.58:
            col = c("orange", 5)
        elif light > 0.25:
            col = c("orange", 4)
        elif light > -0.10:
            col = c("orange", 3)
        elif light > -0.40:
            col = c("orange", 2)
        else:
            col = c("brick", 2)
        px(img, x, y, col)

    # 2) Front open face: scalloped melon-shaped rim & deep fluted hollow
    front_mask: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(7, 26):
        for x in range(6, 26):
            theta = math.atan2(y - cy_front, x - cx)
            mod = 1.0 + 0.095 * math.cos(lobes * theta)
            rn = math.sqrt(((x - cx) / rx_front) ** 2 + ((y - cy_front) / ry_front) ** 2) / mod
            if rn <= 1.02:
                front_mask[(x, y)] = (rn, theta)

    for (x, y), (rn, theta) in front_mask.items():
        is_front_edge = any(
            (x + dx, y + dy) not in front_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        wave = math.cos(lobes * theta)
        slope = math.sin(lobes * theta)

        if is_front_edge:
            # Outer dark copper outline around sides/bottom; burnished neck crease against top dome
            if (x, y - 1) in dome_mask and y < 14:
                px(img, x, y, c("orange", 1) if x < 17 else c("brick", 1))
            else:
                px(img, x, y, c("brick", 0))
            continue

        if rn >= 0.74:
            # Scalloped melon-shaped copper rim flange
            rim_light = -((x - cx) / 9.0) * 0.55 - ((y - cy_front) / 8.3) * 0.55 + wave * 0.22
            if rim_light > 0.42:
                col = c("orange", 5)
            elif rim_light > 0.05:
                col = c("orange", 4)
            elif rim_light > -0.32:
                col = c("orange", 3)
            else:
                col = c("brick", 5) if wave > 0 else c("orange", 2)
            px(img, x, y, col)

        elif rn >= 0.65:
            # Crisp inner rim overhang bevel plunging into the hollow
            overhang = ((x - cx) / 9.0) + ((y - cy_front) / 8.3)
            if overhang < -0.15:
                col = c("brick", 0)
            elif overhang < 0.35:
                col = c("orange", 0) if wave < 0 else c("orange", 1)
            else:
                col = c("orange", 4) if wave > 0.2 else c("orange", 2)
            px(img, x, y, col)

        elif rn >= 0.23:
            # Deep concave fluted hollow: shaded under top-left overhang, bright on lower-right wall
            bowl_light = (((x - cx) / 9.0) * 0.55 + ((y - cy_front) / 8.3) * 0.60)
            # Radial sharp interior ridges at wave < -0.60, concave flute channels at wave > -0.60
            if wave < -0.62:
                # Sharp radial flute rib crease
                if bowl_light < 0.0:
                    col = c("brick", 0)
                elif bowl_light < 0.45:
                    col = c("orange", 1)
                else:
                    col = c("orange", 5)  # Metallic glint catching lower-right interior ridge
            else:
                flute_tilt = slope * (0.22 if y >= cy_front else -0.22)
                val = bowl_light + flute_tilt - wave * 0.08
                if val < -0.42:
                    col = c("brick", 0)
                elif val < -0.18:
                    col = c("brick", 1) if wave > 0.2 else c("orange", 0)
                elif val < 0.06:
                    col = c("orange", 1)
                elif val < 0.30:
                    col = c("orange", 2)
                elif val < 0.54:
                    col = c("orange", 3)
                elif val < 0.74:
                    col = c("orange", 4)
                else:
                    col = c("orange", 5)
            px(img, x, y, col)

        else:
            # Stamped central melon core boss at the deepest point of the hollow
            if rn >= 0.15:
                px(img, x, y, c("orange", 0) if (x + y) < 32 else c("brick", 1))
            else:
                # Convex central boss catches light on its top-left
                if x <= 15 and y <= 16:
                    px(img, x, y, c("orange", 4))
                elif x <= 16 and y <= 16:
                    px(img, x, y, c("orange", 3))
                else:
                    px(img, x, y, c("orange", 2))

    # Front layer of the two-footed oak rack: clamping side pegs & two carved sled feet
    # Left & right oak pegs gripping the mold rim at y=15..17
    hline(img, 4, 7, 14, c("wood", 0))
    px(img, 4, 15, c("soil", 5))
    px(img, 5, 15, c("soil", 5))
    px(img, 6, 15, c("soil", 4))
    px(img, 7, 15, c("wood", 0))
    px(img, 4, 16, c("soil", 4))
    px(img, 5, 16, c("soil", 3))
    px(img, 6, 16, c("soil", 2))
    px(img, 7, 16, c("wood", 0))
    hline(img, 4, 7, 17, c("wood", 0))

    hline(img, 24, 27, 14, c("wood", 0))
    px(img, 24, 15, c("wood", 0))
    px(img, 25, 15, c("soil", 4))
    px(img, 26, 15, c("soil", 4))
    px(img, 27, 15, c("soil", 3))
    px(img, 24, 16, c("wood", 0))
    px(img, 25, 16, c("soil", 3))
    px(img, 26, 16, c("soil", 2))
    px(img, 27, 16, c("soil", 1))
    hline(img, 24, 27, 17, c("wood", 0))

    # Left carved forward-projecting oak foot (x=3..9, y=23..28)
    foot_map = {
        "O": c("wood", 0),
        "5": c("soil", 5),
        "4": c("soil", 4),
        "3": c("soil", 3),
        "2": c("soil", 2),
        "1": c("soil", 1),
        "0": c("soil", 0),
    }
    left_foot = [
        (3, 23, "OOOOOO."),
        (3, 24, "O5554OO"),
        (3, 25, "O55444O"),
        (3, 26, "O43332O"),
        (3, 27, "O32211O"),
        (3, 28, ".OOOOO."),
    ]
    for x0, y, pat in left_foot:
        for i, ch in enumerate(pat):
            if ch != ".":
                px(img, x0 + i, y, foot_map[ch])

    # Right carved forward-projecting oak foot (x=22..28, y=23..28)
    right_foot = [
        (22, 23, ".OOOOOO"),
        (22, 24, "OO4443O"),
        (22, 25, "O44333O"),
        (22, 26, "O32221O"),
        (22, 27, "O22110O"),
        (22, 28, ".OOOOO."),
    ]
    for x0, y, pat in right_foot:
        for i, ch in enumerate(pat):
            if ch != ".":
                px(img, x0 + i, y, foot_map[ch])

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
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-lemon-slice-soap", (32, 16), draw_lemon_slice_soap()),
        ("fa-market-knit-sock-bin", (32, 32), draw_knit_sock_bin()),
        ("fa-market-copper-melon-mold", (32, 32), draw_copper_melon_mold()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()