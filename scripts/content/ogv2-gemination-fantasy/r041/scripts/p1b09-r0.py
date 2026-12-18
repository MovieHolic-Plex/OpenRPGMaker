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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_braided_hearth_mat() -> Image.Image:
    """32x16: Thick braided rush mat tapering to a point at both ends,
    with a dark green centre stripe and blunt straw fringe along its near edge."""
    img = Image.new("RGBA", (32, 16), CLEAR)
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    soil = PAL["soil"]

    # Tapered top plane profile indexed by d = min(x - 1, 30 - x), d in 0..14
    top_profile = [7, 6, 5, 4, 4, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2]
    bot_profile = [7, 8, 8, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10]

    for x in range(1, 31):
        d = min(x - 1, 30 - x)
        y_top = top_profile[d]
        y_bot = bot_profile[d]
        is_left = x < 17

        # 1. Soft opaque contact shadow under tapered tips and near fringe
        if d == 0:
            if not is_left:
                set_px(img, x, y_bot + 2, soil[1])
        elif d in (1, 2):
            set_px(img, x, y_bot + 2, soil[1] if is_left else soil[0])
        elif d in (3, 4, 5):
            set_px(img, x, y_bot + 5, soil[1] if d == 3 else soil[0])
        else:
            sh_col = soil[1] if (x <= 8 or x >= 25) else soil[0]
            set_px(img, x, 15, sh_col)

        # 2. Top plane of braided rush mat + dark green centre stripe
        if d == 0:
            # Sharp 1px pointed ends with 1px thick dark underside
            set_px(img, x, 7, straw[0])
            set_px(img, x, 8, straw[0])
            continue

        # Determine green centre stripe vertical span (tapers smoothly to points)
        if d >= 7:
            g_top, g_bot = 5, 7
        elif d >= 3:
            g_top, g_bot = 6, 7
        elif d == 2:
            g_top, g_bot = 7, 7
        else:
            g_top, g_bot = 99, -1

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                set_px(img, x, y, straw[0])
            elif g_top <= y <= g_bot:
                # Braided dark green centre stripe (herringbone plait)
                phase = (x + (y - g_top)) % 3
                if y == g_top and phase == 0:
                    col = foliage[4] if is_left else foliage[3]
                elif y == g_bot and phase == 2:
                    col = foliage[1] if is_left else foliage[0]
                else:
                    if phase == 0:
                        col = foliage[3] if is_left else foliage[2]
                    elif phase == 1:
                        col = foliage[2] if is_left else foliage[1]
                    else:
                        col = foliage[1]
                if d == 2:
                    col = foliage[2] if is_left else foliage[1]
                set_px(img, x, y, col)
            elif y == y_bot:
                # Front braided rim of top plane before vertical drop
                knot = (x % 3)
                if knot == 0:
                    col = straw[4] if is_left else straw[3]
                elif knot == 1:
                    col = straw[3] if is_left else straw[2]
                else:
                    col = straw[2] if is_left else straw[1]
                set_px(img, x, y, col)
            else:
                # Concentric braided rush coils above & below green stripe
                upper_half = y < g_top
                phase = (x + (y if upper_half else -y)) % 3
                if upper_half:
                    if y == y_top + 1:
                        shades = (straw[5], straw[4], straw[3]) if is_left else (straw[4], straw[3], straw[2])
                    else:
                        shades = (straw[4], straw[3], straw[1]) if is_left else (straw[3], straw[2], straw[1])
                else:
                    if y == g_bot + 1:
                        shades = (straw[4], straw[3], straw[2]) if is_left else (straw[3], straw[2], straw[1])
                    else:
                        shades = (straw[3], straw[2], straw[1]) if is_left else (straw[2], straw[1], straw[1])
                set_px(img, x, y, shades[phase])

        # 3. Thick front braided edge + blunt straw fringe along near edge
        y_wall = y_bot + 1
        if d in (1, 2):
            set_px(img, x, y_wall, straw[2] if (d == 2 and is_left) else straw[1])
            set_px(img, x, y_wall + 1, straw[0])
        else:
            # Thick front braided rush wall
            twist = (x % 3)
            if twist == 0:
                w_col = straw[0]
            elif twist == 1:
                w_col = straw[2] if is_left else straw[1]
            else:
                w_col = straw[1]
            set_px(img, x, y_wall, w_col)

            # Blunt square-cut 2px straw fringe bundles separated by 1px dark slits
            tuft_pos = (x - 4) % 3
            y_f1 = y_wall + 1
            y_f2 = y_wall + 2
            y_f3 = y_wall + 3
            if x == 4 or x == 27:
                set_px(img, x, y_f1, straw[0])
                set_px(img, x, y_f2, straw[0])
                set_px(img, x, y_f3, soil[1])
            elif tuft_pos in (0, 1):
                if tuft_pos == 0:
                    c1 = straw[4] if is_left else straw[3]
                    c2 = straw[3] if is_left else straw[2]
                else:
                    c1 = straw[3] if is_left else straw[2]
                    c2 = straw[2] if is_left else straw[1]
                set_px(img, x, y_f1, c1)
                set_px(img, x, y_f2, c2)
                set_px(img, x, y_f3, straw[0])  # Flat blunt-cut fringe end
            else:
                # Narrow cleft between blunt fringe bundles
                set_px(img, x, y_f1, straw[1] if is_left else straw[0])
                set_px(img, x, y_f2, straw[0])
                set_px(img, x, y_f3, soil[0])

    return img


def draw_rope_seat_rocker() -> Image.Image:
    """32x32: Two high birch side hoops curve into rockers beneath a broad
    rope sling, with the seat dipping deeply between the pale rails."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    cream = PAL["cream"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadows beneath curved birch rockers & seat dip
    for lx in range(3, 10):
        c = asphalt[1] if lx in (3, 9) else asphalt[0]
        set_px(img, lx, 29, c)
        set_px(img, 31 - lx + 1, 29, c)
    for x in range(13, 20):
        set_px(img, x, 29, asphalt[1])

    # 2. Recessed lower back birch stretcher bar between back legs
    for x in range(9, 23):
        set_px(img, x, 21, cream[0])
        set_px(img, x, 22, cream[3] if x < 16 else cream[2])
        set_px(img, x, 23, cream[0])

    # Helper to draw back upright + curved bottom rocker of each birch side hoop
    def draw_hoop_back_and_rocker(is_right: bool) -> None:
        def mx(lx: int) -> int:
            return (31 - lx) if is_right else lx

        hi = cream[4] if is_right else cream[5]
        mid = cream[3] if is_right else cream[4]
        lo = cream[2] if is_right else cream[3]

        # Back upright of high birch hoop (y = 4..24)
        for y in range(4, 25):
            set_px(img, mx(7), y, cream[0])
            bark = cream[1] if y in (8, 19) else (hi if y < 14 else mid)
            set_px(img, mx(8), y, bark)
            set_px(img, mx(9), y, cream[0])

        # Continuous curved bottom rocker runner (y = 24..28)
        # Curled front toe (lx=1..4) and upturned back heel (lx=7..10)
        set_px(img, mx(1), 24, cream[0])
        set_px(img, mx(2), 24, cream[0])
        set_px(img, mx(3), 24, hi)
        set_px(img, mx(4), 24, cream[0])
        set_px(img, mx(7), 24, cream[0])
        set_px(img, mx(8), 24, mid)
        set_px(img, mx(9), 24, cream[0])
        set_px(img, mx(10), 24, cream[0])

        set_px(img, mx(1), 25, cream[0])
        set_px(img, mx(2), 25, cream[5] if is_right else cream[6])
        set_px(img, mx(3), 25, hi)
        for lx in (4, 5, 6):
            set_px(img, mx(lx), 25, cream[0])
        set_px(img, mx(7), 25, mid)
        set_px(img, mx(8), 25, mid)
        set_px(img, mx(9), 25, lo)
        set_px(img, mx(10), 25, cream[0])

        set_px(img, mx(1), 26, cream[0])
        set_px(img, mx(2), 26, cream[0])
        for lx in range(3, 9):
            c = hi if lx <= 4 else (mid if lx <= 6 else lo)
            if lx == 6 and not is_right:
                c = cream[2]  # subtle birch bark lenticel
            set_px(img, mx(lx), 26, c)
        set_px(img, mx(9), 26, cream[0])
        set_px(img, mx(10), 26, cream[0])

        set_px(img, mx(2), 27, cream[0])
        set_px(img, mx(3), 27, cream[0])
        for lx in range(4, 8):
            set_px(img, mx(lx), 27, mid if lx <= 5 else lo)
        set_px(img, mx(8), 27, cream[0])
        set_px(img, mx(9), 27, cream[0])

        for lx in range(4, 8):
            set_px(img, mx(lx), 28, cream[0])

    draw_hoop_back_and_rocker(is_right=False)
    draw_hoop_back_and_rocker(is_right=True)

    # 3. Broad rope sling: catenary backrest + deeply dipping seat between pale rails
    def y_back_top(x: int) -> int:
        t = (x - 15.5) / 6.5
        return 5 + int(round(2.0 * max(0.0, 1.0 - t * t)))

    def y_crease(x: int) -> int:
        t = (x - 15.5) / 6.5
        return 13 + int(round(4.0 * max(0.0, 1.0 - t * t)))

    # Draw backrest portion of broad rope sling (x = 9..22)
    for x in range(9, 23):
        yt = y_back_top(x)
        yc = y_crease(x)
        for y in range(yt, yc + 1):
            if y == yt:
                set_px(img, x, y, wood[0])
            elif y == yt + 1:
                # Thick twisted top rope border
                c = wood[6] if (x < 15 and x % 2 == 0) else (wood[5] if x < 18 else wood[4])
                set_px(img, x, y, c)
            else:
                # Woven cord backrest texture
                ry = y - yt
                knot = (x + ry) % 2 == 0
                near_fold = yc - y <= 1
                if near_fold:
                    c = wood[3] if knot else wood[1]
                elif x < 15:
                    c = wood[5] if knot else wood[3]
                elif x < 19:
                    c = wood[4] if knot else wood[3]
                else:
                    c = wood[4] if knot else wood[2]
                if x in (9, 22) and y % 2 == 1:
                    c = wood[2]
                set_px(img, x, y, c)

    # Draw 3/4 top plane & thick front apron of deeply dipping rope seat (x = 4..27)
    rail_start_left = {4: 15, 5: 15, 6: 14, 7: 14, 8: 13}
    for x in range(4, 28):
        if x <= 8:
            ys = rail_start_left[x]
        elif x >= 23:
            ys = rail_start_left[31 - x]
        else:
            ys = y_crease(x)

        t = abs(x - 15.5) / 11.5
        yf = 15 + int(round(7.0 * max(0.0, 1.0 - (t ** 1.85))))

        # Concave 3/4 seat top plane (dips 7px deep between the pale birch side rails!)
        span = max(1, yf - ys)
        for y in range(ys, yf):
            u = (y - ys) / span
            # Curved weft strands following catenary dip + warp cords
            strand_row = yf - y
            knot = (x + strand_row) % 2 == 0
            if u < 0.28 and 9 <= x <= 22:
                # Deep shaded inner belly of sling
                c = wood[3] if knot else wood[1]
            elif x <= 9:
                # Left inner slope curves away from top-left light
                c = wood[4] if knot else wood[2]
            elif 14 <= x <= 23 and u >= 0.35:
                # Right-inner concave slope faces top-left light directly
                c = wood[6] if (knot and u > 0.55 and x <= 20) else (wood[5] if knot else wood[3])
            else:
                c = wood[5] if knot else wood[3]
            set_px(img, x, y, c)

        # Thick braided front rope lip & bottom outline
        if 5 <= x <= 26:
            twist = (x % 3 == 0)
            if twist:
                front_hi = wood[4] if x < 18 else wood[3]
            else:
                front_hi = wood[6] if x <= 16 else (wood[5] if x <= 21 else wood[4])
            set_px(img, x, yf, front_hi)
            set_px(img, x, yf + 1, wood[3] if x <= 17 else wood[2])
            set_px(img, x, yf + 2, wood[0])

    # 4. Front halves of high birch side hoops, top arches, pale side rails & rope lashings
    def draw_hoop_front_and_rail(is_right: bool) -> None:
        def mx(lx: int) -> int:
            return (31 - lx) if is_right else lx

        bright = cream[5] if is_right else cream[6]
        pale = cream[4] if is_right else cream[5]
        shade = cream[3] if is_right else cream[4]

        # High rounded top arch of birch hoop (y = 1..4)
        for lx in (5, 6, 7):
            set_px(img, mx(lx), 1, cream[0])
        set_px(img, mx(4), 2, cream[0])
        for lx in (5, 6, 7):
            set_px(img, mx(lx), 2, bright if lx <= 6 else pale)
        set_px(img, mx(8), 2, cream[0])

        set_px(img, mx(3), 3, cream[0])
        set_px(img, mx(4), 3, bright)
        set_px(img, mx(5), 3, bright)
        set_px(img, mx(6), 3, pale)
        set_px(img, mx(7), 3, pale)
        set_px(img, mx(8), 3, shade)
        set_px(img, mx(9), 3, cream[0])

        set_px(img, mx(2), 4, cream[0])
        set_px(img, mx(3), 4, bright)
        set_px(img, mx(4), 4, pale)
        # Ceiling outline of open hoop window (lx = 5..6)
        set_px(img, mx(5), 4, cream[0])
        set_px(img, mx(6), 4, cream[0])

        # Upper outer-front rail of hoop (y = 5..13), leaving lx=5..6 open window
        for y in range(5, 14):
            set_px(img, mx(2), y, cream[0])
            c = cream[2] if y == 10 else (bright if y < 10 else pale)
            set_px(img, mx(3), y, c)
            set_px(img, mx(4), y, cream[0])

        # Pale birch side rail (sloping forward from lx=8,y=13 to lx=3,y=15)
        set_px(img, mx(5), 13, cream[0])
        set_px(img, mx(6), 13, cream[0])
        set_px(img, mx(7), 13, bright)
        set_px(img, mx(8), 13, pale)

        set_px(img, mx(2), 14, cream[0])
        set_px(img, mx(3), 14, bright)
        set_px(img, mx(4), 14, bright)
        set_px(img, mx(5), 14, bright)
        set_px(img, mx(6), 14, pale)
        set_px(img, mx(7), 14, shade)
        set_px(img, mx(8), 14, cream[0])

        set_px(img, mx(2), 15, cream[0])
        set_px(img, mx(3), 15, bright)
        set_px(img, mx(4), 15, pale)
        set_px(img, mx(5), 15, shade)
        set_px(img, mx(6), 15, cream[0])
        set_px(img, mx(7), 15, cream[0])

        set_px(img, mx(4), 16, cream[0])
        set_px(img, mx(5), 16, cream[0])

        # Lower front leg curving down into rocker (y = 16..23), leaving lx=5..6 lower window open
        for y in range(16, 24):
            set_px(img, mx(2), y, cream[0])
            c = cream[1] if y == 20 else (pale if y < 20 else shade)
            set_px(img, mx(3), y, c)
            if y >= 17:
                set_px(img, mx(4), y, cream[0])

        # Visible rope wrap bindings tying sling onto upper back posts & pale side rails
        for ry in (6, 9, 12):
            set_px(img, mx(8), ry, wood[4] if not is_right else wood[3])
            set_px(img, mx(9), ry, wood[2])
        # Rope wraps over sloped pale side rail (leaving bright birch exposed between wraps)
        set_px(img, mx(7), 13, wood[5] if not is_right else wood[4])
        set_px(img, mx(7), 14, wood[3])
        set_px(img, mx(5), 14, wood[5] if not is_right else wood[4])
        set_px(img, mx(5), 15, wood[3])

    draw_hoop_front_and_rail(is_right=False)
    draw_hoop_front_and_rail(is_right=True)

    return img


def draw_hunters_boot_leg_chest() -> Image.Image:
    """32x32: A squat pine chest stands on four carved boot-shaped feet,
    with a flat green lid and a wide leather strap down its front."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    draw = ImageDraw.Draw(img)
    foliage = PAL["foliage"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under each of the 4 carved boot-shaped feet
    for x in range(2, 9):
        set_px(img, x, 29, asphalt[1] if x in (2, 8) else asphalt[0])
    for x in range(23, 30):
        set_px(img, x, 29, asphalt[1] if x in (23, 29) else asphalt[0])
    for x in range(9, 14):
        set_px(img, x, 27, asphalt[1] if x in (9, 13) else asphalt[0])
    for x in range(18, 23):
        set_px(img, x, 27, asphalt[1] if x in (18, 22) else asphalt[0])

    # 2. Four carved wooden boot-shaped feet (two recessed back boots, two foreground front boots)
    def draw_back_boot(x0: int, point_right: bool) -> None:
        # 5px wide x 4px tall (y = 23..26) tucked in under-chest shadow
        def bx(dx: int) -> int:
            return (x0 + (4 - dx)) if point_right else (x0 + dx)

        # y = 23: narrow ankle cuff (dx = 1..4)
        set_px(img, bx(1), 23, cedar[0])
        set_px(img, bx(2), 23, cedar[2])
        set_px(img, bx(3), 23, cedar[1])
        set_px(img, bx(4), 23, cedar[0])
        # y = 24: sloped vamp
        set_px(img, bx(0), 24, cedar[0])
        set_px(img, bx(1), 24, cedar[3])
        set_px(img, bx(2), 24, cedar[2])
        set_px(img, bx(3), 24, cedar[1])
        set_px(img, bx(4), 24, cedar[0])
        # y = 25: rounded boot toe + heel
        set_px(img, bx(0), 25, cedar[0])
        set_px(img, bx(1), 25, cedar[3] if not point_right else cedar[2])
        set_px(img, bx(2), 25, cedar[2])
        set_px(img, bx(3), 25, cedar[2] if not point_right else cedar[1])
        set_px(img, bx(4), 25, cedar[0])
        # y = 26: distinct front sole (dx=0..1), 1px open arch gap (dx=2), blocky boot heel (dx=3..4)
        set_px(img, bx(0), 26, cedar[0])
        set_px(img, bx(1), 26, cedar[0])
        set_px(img, bx(3), 26, cedar[0])
        set_px(img, bx(4), 26, cedar[0])

    def draw_front_boot(x0: int, point_right: bool) -> None:
        # 6px wide x 6px tall (y = 23..28) carved wooden boot with cuff, ankle, vamp, bulbous toe & heel
        def bx(dx: int) -> int:
            return (x0 + (5 - dx)) if point_right else (x0 + dx)

        toe_hi = cedar[5] if point_right else cedar[6]
        vamp_hi = cedar[4] if point_right else cedar[5]
        body_mid = cedar[3] if point_right else cedar[4]
        heel_sh = cedar[2] if point_right else cedar[3]

        # y = 23: carved boot cuff under chest corner (dx = 2..5)
        set_px(img, bx(2), 23, cedar[0])
        set_px(img, bx(3), 23, cedar[3])
        set_px(img, bx(4), 23, cedar[2])
        set_px(img, bx(5), 23, cedar[0])
        # y = 24: narrow carved ankle (dx = 2..5)
        set_px(img, bx(2), 24, cedar[0])
        set_px(img, bx(3), 24, vamp_hi)
        set_px(img, bx(4), 24, heel_sh)
        set_px(img, bx(5), 24, cedar[0])
        # y = 25: sloped boot instep/vamp (dx = 1..5)
        set_px(img, bx(1), 25, cedar[0])
        set_px(img, bx(2), 25, vamp_hi)
        set_px(img, bx(3), 25, body_mid)
        set_px(img, bx(4), 25, heel_sh)
        set_px(img, bx(5), 25, cedar[0])
        # y = 26: bulbous boot toe box + heel (dx = 0..5)
        set_px(img, bx(0), 26, cedar[0])
        set_px(img, bx(1), 26, toe_hi)
        set_px(img, bx(2), 26, vamp_hi)
        set_px(img, bx(3), 26, body_mid)
        set_px(img, bx(4), 26, cedar[2])
        set_px(img, bx(5), 26, cedar[0])
        # y = 27: lower toe welt + arch curve + heel block (dx = 0..5)
        set_px(img, bx(0), 27, cedar[0])
        set_px(img, bx(1), 27, body_mid)
        set_px(img, bx(2), 27, cedar[3])
        set_px(img, bx(3), 27, cedar[1])
        set_px(img, bx(4), 27, heel_sh)
        set_px(img, bx(5), 27, cedar[0])
        # y = 28: toe sole (dx=0..2), 1px open arch notch (dx=3), distinct boot heel (dx=4..5)
        set_px(img, bx(0), 28, cedar[0])
        set_px(img, bx(1), 28, cedar[1])
        set_px(img, bx(2), 28, cedar[0])
        set_px(img, bx(4), 28, cedar[0])
        set_px(img, bx(5), 28, cedar[0])

    draw_back_boot(9, point_right=False)
    draw_back_boot(18, point_right=True)
    draw_front_boot(2, point_right=False)
    draw_front_boot(24, point_right=True)

    # 3. Squat pine chest body (x = 3..28, y = 15..22: 26px wide x 8px tall)
    draw.rectangle([3, 15, 28, 22], fill=cedar[4], outline=cedar[0])

    # Cast shadow directly under overhanging green lid (y = 15)
    for x in range(4, 28):
        set_px(img, x, 15, cedar[2] if x < 18 else cedar[1])

    # Corner stiles & horizontal pine planks (y = 16..21)
    for y in range(16, 22):
        # Lit left pine corner stile
        set_px(img, 4, y, cedar[6] if y < 20 else cedar[5])
        set_px(img, 5, y, cedar[5] if y < 20 else cedar[4])
        set_px(img, 6, y, cedar[3])
        # Shaded right pine corner stile
        set_px(img, 25, y, cedar[3])
        set_px(img, 26, y, cedar[3] if y < 19 else cedar[2])
        set_px(img, 27, y, cedar[2] if y < 19 else cedar[1])

    # Horizontal pine planks between stiles (x = 7..24)
    for x in range(7, 25):
        # Upper plank (y = 16..18)
        set_px(img, x, 16, cedar[6] if x < 13 else (cedar[5] if x < 20 else cedar[4]))
        set_px(img, x, 17, cedar[5] if x < 15 else cedar[4])
        set_px(img, x, 18, cedar[4] if x < 18 else cedar[3])
        # Plank seam groove (y = 19)
        set_px(img, x, 19, cedar[3] if x < 13 else cedar[2])
        # Lower plank (y = 20..21)
        set_px(img, x, 20, cedar[5] if x < 14 else cedar[4])
        set_px(img, x, 21, cedar[4] if x < 13 else cedar[3])

    # Pine wood grain & small knot details
    set_px(img, 9, 17, cedar[3])
    set_px(img, 10, 17, cedar[6])
    set_px(img, 8, 20, cedar[6])
    set_px(img, 9, 20, cedar[6])
    set_px(img, 21, 17, cedar[3])
    set_px(img, 22, 17, cedar[3])
    set_px(img, 22, 20, cedar[3])

    # 4. Flat green lid (y = 4..14, x = 2..29; top plane y = 4..12, front overhang lip y = 13..14)
    # Chamfered back corners at y = 4
    for x in range(3, 29):
        set_px(img, x, 4, foliage[0])
    for y in range(5, 14):
        set_px(img, 2, y, foliage[0])
        set_px(img, 29, y, foliage[0])
    for x in range(2, 30):
        set_px(img, x, 14, foliage[0])

    # Flat green top plane (y = 5..11)
    for y in range(5, 12):
        for x in range(3, 29):
            if y == 5:
                # Top-left lit back bevel
                c = foliage[5] if x <= 9 else (foliage[4] if x <= 25 else foliage[3])
            elif x == 3:
                # Left lit bevel
                c = foliage[5] if y <= 8 else foliage[4]
            elif x == 28:
                # Right shaded bevel
                c = foliage[2] if y <= 8 else foliage[1]
            elif y == 8:
                # Subtle flat board join seam across lid
                c = foliage[2] if x >= 11 else foliage[3]
                if 5 <= x <= 10:
                    c = foliage[2]
            else:
                # Flat hunter-green painted lid surface with top-left light falloff
                if x + y <= 14:
                    c = foliage[4]
                elif x >= 24 and y >= 9:
                    c = foliage[2]
                else:
                    c = foliage[3]
            set_px(img, x, y, c)

    # Subtle flat wood grain highlights on green lid
    for x in range(6, 12):
        set_px(img, x, 9, foliage[4])
    for x in range(19, 24):
        set_px(img, x, 6, foliage[4])

    # Crisp front ridge of flat lid (y = 12) + front overhanging vertical edge (y = 13)
    for x in range(3, 29):
        set_px(img, x, 12, foliage[4] if x <= 18 else (foliage[3] if x <= 26 else foliage[2]))
        set_px(img, x, 13, foliage[2] if x <= 18 else foliage[1])

    # 5. Wide leather strap down its front (6px wide: x = 13..18, latching over lid edge y = 11..22)
    for x in range(13, 19):
        set_px(img, x, 11, wood[0])
    for y in range(12, 23):
        set_px(img, 13, y, wood[0])
        set_px(img, 18, y, wood[0])
        for x in range(14, 18):
            if y == 12:
                # Top fold over front lid edge catches top-left light
                c = wood[5] if x <= 15 else wood[4]
            elif y in (13, 14):
                c = wood[4] if x == 14 else (wood[3] if x <= 16 else wood[2])
            elif y == 15:
                # Crease shadow right under lid overhang
                c = wood[2] if x <= 15 else wood[1]
            else:
                # Wide saddle-leather strap face with stitched left edge highlight
                if x == 14:
                    c = wood[5] if y % 2 == 0 else wood[3]
                elif x == 15:
                    c = wood[4]
                elif x == 16:
                    c = wood[3]
                else:
                    c = wood[2] if y % 2 == 1 else wood[1]
            set_px(img, x, y, c)
    for x in range(14, 18):
        set_px(img, x, 22, wood[0])

    # Brass rivets anchoring strap at lid lip (y = 12) & wide brass buckle on chest front (y = 17..19)
    set_px(img, 14, 12, yellow[4])
    set_px(img, 17, 12, yellow[3])

    # Brass buckle frame (x = 13..18, y = 17..19)
    for x in range(13, 19):
        set_px(img, x, 17, yellow[4] if x <= 15 else yellow[3])
        set_px(img, x, 19, yellow[1] if x >= 16 else yellow[2])
    set_px(img, 13, 17, yellow[5])
    set_px(img, 13, 18, yellow[4])
    set_px(img, 13, 19, yellow[2])
    set_px(img, 18, 17, yellow[2])
    set_px(img, 18, 18, yellow[1])
    set_px(img, 18, 19, yellow[0])
    # Leather center inside buckle + brass buckle prong
    set_px(img, 14, 18, wood[2])
    set_px(img, 15, 18, yellow[4])
    set_px(img, 16, 18, yellow[3])
    set_px(img, 17, 18, wood[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-braided-hearth-mat", (32, 16), draw_braided_hearth_mat()),
        ("fa-lodge-rope-seat-rocker", (32, 32), draw_rope_seat_rocker()),
        ("fa-hunters-boot-leg-chest", (32, 32), draw_hunters_boot_leg_chest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()