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
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_slag_cake() -> Image.Image:
    """16x16 flattened clinker with bubbled charcoal crown, glassy teal front fracture, and rusty foot crust."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    k = PAL["kuro"]
    t = PAL["teal"]
    r = PAL["orange"]
    s = PAL["ink"]

    tokens = {
        "..": (0, 0, 0, 0),
        "k0": k[0], "k1": k[1], "k2": k[2], "k3": k[3], "k4": k[4], "k5": k[5],
        "t0": t[0], "t1": t[1], "t2": t[2], "t3": t[3], "t4": t[4], "t5": t[5],
        "r0": r[0], "r1": r[1], "r2": r[2], "r3": r[3], "r4": r[4],
        "s0": s[0], "s1": s[1],
    }

    grid = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. k0 k0 k0 k0 k0 k0 k0 .. .. .. .. ..",
        ".. .. .. k0 k4 k5 k4 k3 k4 k3 k2 k0 .. .. .. ..",
        ".. .. k0 k4 k5 k1 k0 k4 k5 k1 k0 k2 k0 .. .. ..",
        ".. k0 k4 k5 k1 k2 k3 k4 k3 k2 k1 k2 k2 k0 .. ..",
        ".. k0 k3 k4 k3 k3 k5 k1 k0 k3 k2 k3 k1 k2 k0 ..",
        ".. k0 k3 k4 k3 k3 k4 k2 k1 k3 k2 k2 k2 k1 k0 ..",
        ".. k0 k2 k3 t0 t4 t5 t4 t0 k2 t0 t4 t2 k1 k0 ..",
        ".. k0 k2 t0 t5 t4 t3 t2 t4 t5 t3 t2 t1 k1 k0 ..",
        ".. k0 k1 t0 t3 t2 t4 t3 t2 t1 t2 t1 k1 k1 k0 ..",
        ".. k0 r3 k1 t0 t2 t1 t0 t1 t0 k1 k1 r1 k0 s0 ..",
        ".. r0 r4 r3 r2 k1 k1 t0 k1 k1 r2 r1 r1 r0 s0 ..",
        ".. r0 r3 r4 r3 r3 r2 r2 r2 r2 r1 r1 r1 r0 s0 ..",
        ".. .. r0 r0 r2 r3 r2 r2 r1 r1 r1 r0 r0 s0 s1 ..",
        ".. .. .. s1 s0 s0 s0 s0 s0 s0 s0 s0 s0 s1 .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ]

    for y, row in enumerate(grid):
        cols = row.split()
        for x, tok in enumerate(cols):
            if tok != "..":
                set_px(img, x, y, tokens[tok])

    return img


def draw_sheet_fan() -> Image.Image:
    """48x16 five broad sheets of hammered iron fanned across floor, clipped corner on each top, stepped bright front edges."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    kw = PAL["kawara"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]

    # Five fanned sheets ordered back-left (0) to front-right (4)
    sheets = [
        {"y_top": 1, "xb": 5,  "xf": 2,  "w": 15},
        {"y_top": 2, "xb": 11, "xf": 9,  "w": 15},
        {"y_top": 3, "xb": 17, "xf": 17, "w": 15},
        {"y_top": 4, "xb": 23, "xf": 25, "w": 15},
        {"y_top": 5, "xb": 29, "xf": 32, "w": 14},
    ]

    def sheet_bounds(s: dict, dy: int) -> tuple[int, int, int]:
        # dy from 0 (back edge) to 7 (front bright lip)
        raw_xl = round(s["xb"] + (s["xf"] - s["xb"]) * (dy / 7.0))
        xr = raw_xl + s["w"] - 1
        # Foreshortened 2:1 clipped corner at top-left of every sheet
        clip_xl = s["xb"] + 4 - 2 * dy
        xl = max(raw_xl, clip_xl)
        return xl, xr, clip_xl

    # Pre-place soft floor contact shadow underneath the stepped front and right edges
    for i, s in enumerate(sheets):
        y_lip = s["y_top"] + 7
        xl_f, xr_f, _ = sheet_bounds(s, 7)
        y_sh = y_lip + 3
        for x in range(xl_f + 1, xr_f + 2):
            c = ink[1] if (x == xl_f + 1 or x == xr_f + 1) else ink[0]
            set_px(img, x, y_sh, c)
        if i == 4:
            for dy in range(2, 8):
                _, xr_d, _ = sheet_bounds(s, dy)
                set_px(img, xr_d + 1, s["y_top"] + dy + 2, ink[0])
            set_px(img, xr_f + 1, y_lip + 1, ink[0])
            set_px(img, xr_f + 1, y_lip + 2, ink[0])

    # Hammer mark offsets (dx from raw_xl, dy from y_top) per sheet so visible blue-gray tops read hammered
    hammer_dents = [
        [(3, 4), (5, 2), (4, 6)],
        [(3, 4), (5, 2), (4, 6)],
        [(3, 4), (5, 2), (2, 6)],
        [(3, 4), (5, 2), (2, 6)],
        [(3, 4), (6, 2), (9, 3), (5, 5), (10, 5), (7, 4)],
    ]

    surface_colors = {kw[3], kw[4], kw[5], kw[6], kw[7], cw[4]}

    for i, s in enumerate(sheets):
        yt = s["y_top"]
        y_lip = yt + 7
        y_face = yt + 8
        y_bot = yt + 9

        # Cast 2px overlap shadow onto the underlying sheet just to the left of sheet i
        if i > 0:
            for dy in range(0, 10):
                y = yt + dy
                xl, _, _ = sheet_bounds(s, min(dy, 7))
                for off, sh_col in ((1, kw[1]), (2, kw[2])):
                    px = xl - off
                    if 0 <= px < 48 and 0 <= y < 16:
                        if img.getpixel((px, y)) in surface_colors:
                            set_px(img, px, y, sh_col)

        # Draw blue-gray top plane (dy = 0..6)
        for dy in range(0, 7):
            y = yt + dy
            xl, xr, clip_xl = sheet_bounds(s, dy)
            on_clip = clip_xl >= round(s["xb"] + (s["xf"] - s["xb"]) * (dy / 7.0))
            for x in range(xl, xr + 1):
                if dy == 0 or x == xl or x == xr:
                    # Outline in darkest shade of kawara ramp
                    set_px(img, x, y, kw[0])
                elif on_clip and x == xl + 1:
                    # Crisp top-left light catching the clipped corner bevel
                    set_px(img, x, y, kw[6])
                elif dy == 1 and x < xr - 1:
                    set_px(img, x, y, kw[5])
                elif x == xl + 1:
                    set_px(img, x, y, kw[5])
                else:
                    # Subtle top-left to bottom-right blue-gray gradient
                    u = (x - xl) / max(1, (xr - xl))
                    if u < 0.42 and dy < 4:
                        set_px(img, x, y, kw[5])
                    elif u > 0.78 or dy == 6:
                        set_px(img, x, y, kw[3])
                    else:
                        set_px(img, x, y, kw[4])

        # Add hammered iron planishing dimples across the top plane
        for hdx, hdy in hammer_dents[i]:
            hy = yt + hdy
            xl_h, xr_h, _ = sheet_bounds(s, min(hdy, 6))
            raw_xl_h = round(s["xb"] + (s["xf"] - s["xb"]) * (hdy / 7.0))
            hx = raw_xl_h + hdx
            if xl_h + 1 <= hx <= xr_h - 2 and yt + 1 <= hy <= y_lip - 1:
                set_px(img, hx, hy, kw[3])
                if hx + 1 <= xr_h - 1:
                    set_px(img, hx + 1, hy, kw[5] if hdy >= 4 else kw[6])

        # Stepped bright front edge (y_lip), sheared iron front face (y_face), and dark bottom outline (y_bot)
        xl_f, xr_f, _ = sheet_bounds(s, 7)

        # Row 1 of front edge: bright stepped top-front bevel
        set_px(img, xl_f, y_lip, kw[0])
        set_px(img, xr_f, y_lip, kw[0])
        for x in range(xl_f + 1, xr_f):
            u = (x - xl_f) / max(1, (xr_f - xl_f))
            if u < 0.28:
                set_px(img, x, y_lip, cw[4])
            elif u < 0.72:
                set_px(img, x, y_lip, kw[7])
            else:
                set_px(img, x, y_lip, kw[6])

        # Row 2 of front edge: thick forged sheet thickness showing vertical shear detail
        set_px(img, xl_f, y_face, kw[0])
        set_px(img, xr_f, y_face, kw[0])
        for x in range(xl_f + 1, xr_f):
            u = (x - xl_f) / max(1, (xr_f - xl_f))
            if (x + i) % 4 == 0 and u < 0.75:
                set_px(img, x, y_face, kw[4])
            elif u < 0.45:
                set_px(img, x, y_face, kw[3])
            elif u < 0.8:
                set_px(img, x, y_face, kw[2])
            else:
                set_px(img, x, y_face, kw[1])

        # Row 3 of front edge: dark bottom outline of each plate
        for x in range(xl_f, xr_f + 1):
            set_px(img, x, y_bot, kw[0])

    return img


def draw_bending_cone() -> Image.Image:
    """32x48 tall solid iron cone on square bolted foot, polished silver tip, broad band of hammer marks around dark lower face."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ku = PAL["kuro"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under and to the right of the square foot
    for x in range(3, 30):
        set_px(img, x, 46, ink[1] if x in (3, 29) else ink[0])
    for y in range(30, 46):
        t_foot = min(1.0, max(0.0, (y - 28) / 12.0))
        xr_foot = 31 - round(5 - 3 * t_foot)
        if xr_foot + 1 < 32:
            set_px(img, xr_foot + 1, y, ink[0])
        if y >= 35 and xr_foot + 2 < 32:
            set_px(img, xr_foot + 2, y, ink[1])

    # 2. Square bolted foot in 3/4 top-down perspective
    # Top plane: y = 28..40 (13px deep top surface)
    for y in range(28, 41):
        tf = (y - 28) / 12.0
        xl = round(5 - 3 * tf)
        xr = 31 - xl
        for x in range(xl, xr + 1):
            if y == 28 or x == xl or x == xr:
                set_px(img, x, y, ku[0])
            elif y == 29:
                set_px(img, x, y, ku[4] if x < 18 else ku[3])
            elif x == xl + 1:
                set_px(img, x, y, ku[4])
            else:
                # Top-left to bottom-right lighting across iron baseplate
                d = (x - 4) + (y - 28) * 0.85
                if d < 10.5:
                    col = ku[4] if ((x + y) % 7 == 0 and d < 7) else ku[3]
                elif d < 20.5:
                    col = ku[2]
                else:
                    col = ku[1]

                # Cast shadow of the tall cone falling across the right/back-right foot plane
                sdx = (x - 18.8) / 8.2
                sdy = (y - 35.0) / 3.6
                if sdx * sdx + sdy * sdy <= 1.0 and x >= 15:
                    col = ku[1] if sdx * sdx + sdy * sdy > 0.45 else ku[0]
                set_px(img, x, y, col)

    # Thick front vertical face of square foot: y = 41..45, x = 2..29
    draw.line([(2, 41), (2, 45)], fill=ku[0])
    draw.line([(29, 41), (29, 45)], fill=ku[0])
    draw.line([(2, 45), (29, 45)], fill=ku[0])

    # Bright top-front bevel at y = 41
    for x in range(3, 29):
        if x < 13:
            set_px(img, x, 41, ku[5])
        elif x < 21:
            set_px(img, x, 41, ku[4])
        else:
            set_px(img, x, 41, ku[3])

    # Forged slab front face at y = 42..44
    for y in range(42, 45):
        for x in range(3, 29):
            if x == 3 and y < 44:
                col = ku[4]
            elif x < 11:
                col = ku[3]
            elif x < 20:
                col = ku[2]
            else:
                col = ku[1]
            # Subtle recessed anchor-bolt washer shadows on front face
            if y == 42 and x in (4, 5, 6, 25, 26, 27):
                col = ku[4] if x < 10 else ku[2]
            set_px(img, x, y, col)

    # Four raised corner bolts on the square foot's top plane
    # Back-left bolt (x=6..7, y=30..31)
    for bx, by, c in [
        (6, 30, st[6]), (7, 30, st[4]), (8, 30, ku[0]),
        (6, 31, st[4]), (7, 31, st[2]), (8, 31, ku[0]),
        (6, 32, ku[0]), (7, 32, ku[0]),
    ]:
        set_px(img, bx, by, c)

    # Back-right bolt (x=24..25, y=30..31)
    for bx, by, c in [
        (24, 30, st[5]), (25, 30, st[3]), (26, 30, ku[0]),
        (24, 31, st[3]), (25, 31, st[1]), (26, 31, ku[0]),
        (24, 32, ku[0]), (25, 32, ku[0]),
    ]:
        set_px(img, bx, by, c)

    # Front-left bolt (x=4..6, y=37..39)
    fl_bolt = [
        [st[6], st[5], st[4]],
        [st[5], st[4], st[2]],
        [st[3], st[2], st[1]],
    ]
    for dy in range(3):
        for dx in range(3):
            set_px(img, 4 + dx, 37 + dy, fl_bolt[dy][dx])
        set_px(img, 7, 37 + dy, ku[0])
    for dx in range(4):
        set_px(img, 4 + dx, 40, ku[0])

    # Front-right bolt (x=25..27, y=37..39)
    fr_bolt = [
        [st[5], st[4], st[3]],
        [st[4], st[3], st[1]],
        [st[2], st[1], st[0]],
    ]
    for dy in range(3):
        for dx in range(3):
            set_px(img, 25 + dx, 37 + dy, fr_bolt[dy][dx])
        set_px(img, 28, 37 + dy, ku[0])
    for dx in range(4):
        set_px(img, 25 + dx, 40, ku[0])

    # 3. Tall solid iron cone rising in 3/4 view (elliptical cross-sections)
    # Cone parameterization t in [0.0, 1.0]: y_axis = 3.0 + 31.0 * t, rx = 1.2 + 6.8 * t, ry = 0.45 * rx
    def cone_y_front(t_val: float, dx_abs: float) -> float:
        rx = 1.2 + 6.8 * t_val
        if dx_abs >= rx:
            return 3.0 + 31.0 * t_val
        ry = 0.45 * rx
        return 3.0 + 31.0 * t_val + ry * math.sqrt(max(0.0, 1.0 - (dx_abs / rx) ** 2))

    cone_interior: dict[tuple[int, int], tuple[float, float]] = {}

    for x in range(8, 24):
        dx = x - 15.5
        dx_abs = abs(dx)
        if dx_abs <= 1.2:
            t_min = 0.0
            y_top_cone = 2
        else:
            t_min = (dx_abs - 1.2) / 6.8
            y_top_cone = round(3.0 + 31.0 * t_min)

        y_bot_cone = int(math.floor(cone_y_front(1.0, dx_abs))) + 1  # +1 for base collar outline

        for y in range(y_top_cone, y_bot_cone + 1):
            # Solve for axial parameter t via binary search
            lo, hi = t_min, 1.04
            for _ in range(18):
                mid = 0.5 * (lo + hi)
                if cone_y_front(mid, dx_abs) < y:
                    lo = mid
                else:
                    hi = mid
            t_px = 0.5 * (lo + hi)
            rx_px = 1.2 + 6.8 * min(1.0, t_px)
            u_px = max(-1.0, min(1.0, dx / rx_px))

            is_top_cap = (y == y_top_cone)
            is_bot_outline = (y == y_bot_cone)
            is_side_outline = (y <= y_top_cone + 2 and dx_abs > 1.2)

            # Tip zone: t < 0.35 -> polished silver tip; lower zones -> kuro iron
            in_silver_tip = (t_px < 0.35 and y < 16)

            if is_top_cap or is_bot_outline or is_side_outline:
                set_px(img, x, y, st[0] if in_silver_tip else ku[0])
                continue

            cone_interior[(x, y)] = (t_px, u_px)

            if in_silver_tip:
                # High-gloss polished silver tip shading (light from top-left)
                if t_px < 0.08 and u_px < 0.1:
                    col = cw[5]
                elif -0.68 <= u_px <= -0.22:
                    col = cw[5] if t_px < 0.24 else cw[4]
                elif -0.88 <= u_px < -0.68 or -0.22 < u_px <= 0.08:
                    col = st[6]
                elif u_px < -0.88 or 0.08 < u_px <= 0.38:
                    col = st[5]
                elif 0.38 < u_px <= 0.68:
                    col = st[4]
                else:
                    col = st[2]
                set_px(img, x, y, col)

            elif t_px < 0.48:
                # Smooth forged upper-mid iron transition below silver tip
                if t_px < 0.375:
                    # Subtle polished transition sheen
                    col = st[5] if u_px < -0.15 else (st[3] if u_px < 0.4 else ku[2])
                else:
                    if -0.65 <= u_px <= -0.22:
                        col = ku[5]
                    elif u_px < -0.65 or (-0.22 < u_px <= 0.12):
                        col = ku[4]
                    elif 0.12 < u_px <= 0.48:
                        col = ku[3]
                    elif 0.48 < u_px <= 0.80:
                        col = ku[2]
                    else:
                        col = ku[1]
                set_px(img, x, y, col)

            elif t_px < 0.94:
                # Broad dark lower face (base iron before hammer marks)
                is_band_top = (t_px < 0.505)
                if is_band_top:
                    col = ku[2] if u_px < 0.25 else ku[1]
                else:
                    if -0.65 <= u_px <= -0.25:
                        col = ku[4]
                    elif u_px < -0.65 or (-0.25 < u_px <= 0.10):
                        col = ku[3]
                    elif 0.10 < u_px <= 0.52:
                        col = ku[2]
                    else:
                        col = ku[1]
                set_px(img, x, y, col)

            else:
                # Heavy forged base collar ring where cone meets square foot
                if u_px < -0.20:
                    col = ku[5]
                elif u_px < 0.25:
                    col = ku[4]
                elif u_px < 0.62:
                    col = ku[2]
                else:
                    col = ku[1]
                set_px(img, x, y, col)

    # 4. Broad band of hammer marks around the dark lower face (t in 0.53..0.90)
    # Staggered forging dents placed in cylindrical (t, u) coordinates so they wrap in 3/4 perspective
    hammer_centers = [
        (0.55, -0.56), (0.56, -0.08), (0.55, 0.42),
        (0.64, -0.72), (0.65, -0.30), (0.65, 0.18), (0.64, 0.62),
        (0.75, -0.58), (0.76, -0.14), (0.75, 0.32), (0.74, 0.72),
        (0.86, -0.70), (0.86, -0.32), (0.87, 0.10), (0.86, 0.50),
    ]

    for tc, uc in hammer_centers:
        best_xy = None
        best_dist = 999.0
        for (px, py), (tp, up) in cone_interior.items():
            if 0.51 <= tp <= 0.92:
                d = ((tp - tc) / 0.04) ** 2 + ((up - uc) / 0.14) ** 2
                if d < best_dist:
                    best_dist = d
                    best_xy = (px, py)
        if best_xy is not None:
            bx, by = best_xy
            # Upper-left recessed dent pit + lower-right planished rim catching top-left light
            pit_col = ku[1] if uc < 0.15 else ku[0]
            rim_col = ku[6] if uc < -0.15 else (ku[5] if uc < 0.30 else ku[3])
            mid_rim = ku[5] if uc < 0.0 else (ku[4] if uc < 0.40 else ku[2])

            if (bx, by) in cone_interior:
                set_px(img, bx, by, pit_col)
            if (bx + 1, by) in cone_interior and uc < 0.45:
                set_px(img, bx + 1, by, pit_col if uc < -0.1 else mid_rim)
            if (bx + 1, by + 1) in cone_interior:
                set_px(img, bx + 1, by + 1, rim_col)
            if (bx, by + 1) in cone_interior:
                set_px(img, bx, by + 1, mid_rim)

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-slag-cake", (16, 16), draw_slag_cake()),
        ("fa-forge-sheet-fan", (48, 16), draw_sheet_fan()),
        ("fa-forge-bending-cone", (32, 48), draw_bending_cone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()