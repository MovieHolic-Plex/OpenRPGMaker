import math
import os
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pear_half_width(t: float) -> float:
    if t <= 0.63:
        s = max(0.0, t / 0.63)
        smooth = s * s * (3.0 - 2.0 * s)
        return 2.05 + (5.25 - 2.05) * smooth
    r = min(1.0, (t - 0.63) / 0.37)
    return 5.25 * math.sqrt(max(0.0, 1.0 - 0.83 * r * r))


def draw_lute_duet_rack() -> Image.Image:
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            px[x, y] = col

    def hline(x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(x, y, col)

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    red = PAL["red"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Opaque contact shadow on floor (3/4 grounded shadow)
    hline(3, 28, 46, pavement[0])
    hline(2, 29, 45, pavement[0])
    hline(4, 27, 45, asphalt[0])
    hline(3, 28, 44, asphalt[0])
    hline(6, 25, 44, ink[0])
    hline(7, 24, 43, pavement[0])

    # 2. Rear wooden rack posts & upper backrest crossbar (3/4 top plane + front face)
    # Rear posts (x=3..5 and x=26..28, y=15..29)
    for y in range(16, 30):
        put(3, y, wood[0])
        put(4, y, wood[5] if y < 22 else wood[4])
        put(5, y, wood[3])
        put(26, y, wood[2])
        put(27, y, wood[4] if y < 22 else wood[3])
        put(28, y, wood[0])

    # Rear post top caps (3/4 top face at y=15..16)
    hline(3, 5, 15, wood[0])
    put(4, 16, wood[6])
    put(5, 16, wood[5])
    hline(26, 28, 15, wood[0])
    put(26, 16, wood[5])
    put(27, 16, wood[5])

    # Upper backrest crossbar (y=16..21, x=5..26)
    hline(5, 26, 16, wood[0])
    hline(5, 15, 17, wood[6])
    hline(16, 26, 17, wood[5])
    hline(5, 15, 18, wood[5])
    hline(16, 26, 18, wood[4])
    hline(5, 26, 19, wood[3])
    hline(5, 26, 20, wood[2])
    hline(5, 26, 21, wood[0])

    # Velvet neck-rest pads inlaid into upper crossbar
    for x in range(6, 11):
        put(x, 17, maple[4])
        put(x, 18, maple[3])
        put(x, 19, maple[2])
    for x in range(21, 26):
        put(x, 17, maple[4])
        put(x, 18, maple[3])
        put(x, 19, maple[2])

    # 3. Stepped 3/4 wooden side arms connecting rear posts down to front cradle posts
    # Left side arm
    for y in range(20, 28):
        put(2, y, wood[0])
        put(3, y, wood[5] if y <= 22 else wood[4])
        put(4, y, wood[3])
    put(3, 20, wood[6])
    for y in range(27, 38):
        put(1, y, wood[0])
        put(2, y, wood[6] if y <= 29 else wood[5])
        put(3, y, wood[3])
    put(1, 26, wood[0])
    put(2, 26, wood[0])

    # Right side arm
    for y in range(20, 28):
        put(27, y, wood[2])
        put(28, y, wood[4] if y <= 22 else wood[3])
        put(29, y, wood[0])
    put(28, 20, wood[5])
    for y in range(27, 38):
        put(28, y, wood[2])
        put(29, y, wood[5] if y <= 29 else wood[3])
        put(30, y, wood[0])
    put(29, 26, wood[0])
    put(30, 26, wood[0])

    # 4. Deep low cradle top plane & velvet-lined interior bed (y=27..38, x=3..28)
    hline(3, 28, 27, wood[0])
    hline(3, 15, 28, wood[5])
    hline(16, 28, 28, wood[4])
    for y in range(29, 39):
        for x in range(3, 29):
            if x in (3, 4):
                col = maple[4] if y < 34 else maple[3]
                if x == 3 and y in (30, 31):
                    col = red[4]
            elif x in (15, 16):
                # Central velvet bolster divider between the two lute bays
                col = maple[4] if x == 15 else maple[2]
                if x == 15 and y in (30, 31, 35, 36):
                    col = red[4]
            elif x in (27, 28):
                col = maple[3] if x == 27 else maple[1]
            else:
                # Deep velvet cradle troughs
                col = maple[1] if 6 <= x <= 13 or 18 <= x <= 25 else maple[2]
            put(x, y, col)

    # 5. Helper centerline functions for the two diverging lutes
    def cx_left(y: float) -> float:
        return 5.3 + 0.145 * (y - 6.0)

    def cx_right(y: float) -> float:
        return 31.0 - cx_left(y)

    # 6. Draw 3D vaulted walnut back-bowl thickness on the shaded right side of both lutes
    for y in range(20, 38):
        t = (y - 19.0) / 19.0
        hw = pear_half_width(t)
        # Left lute 3D right bowl side
        cxl = cx_left(y)
        xr_l = int(math.floor(cxl + hw + 0.5))
        if 0.12 <= t <= 0.92:
            put(xr_l, y, darkwood[2])
            put(xr_l + 1, y, darkwood[0])
        # Right lute 3D right bowl side
        cxr = cx_right(y)
        xr_r = int(math.floor(cxr + hw + 0.5))
        if 0.15 <= t <= 0.88:
            put(xr_r, y, darkwood[1])
            put(xr_r + 1, y, darkwood[0])

    # 7. Draw Left Lute Body (pale spruce soundboard, pear-shaped)
    for y in range(19, 39):
        t = (y - 19.0) / 19.0
        hw = pear_half_width(t)
        cx = cx_left(y)
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            if x == x_min:
                put(x, y, cedar[0] if y < 33 else wood[0])
            elif x == x_max:
                put(x, y, darkwood[1] if 0.12 <= t <= 0.92 else wood[0])
            elif y == 38:
                put(x, y, maple[0])
            else:
                u = (x - cx) / max(1.0, hw)
                # Top-left directional lighting across pale cream soundboard
                light = -0.65 * u - 0.35 * (t - 0.45)
                if light > 0.36:
                    col = cream[6]
                elif light > -0.05:
                    col = cream[5]
                elif light > -0.36:
                    col = cream[4]
                else:
                    col = cream[3]
                if x == x_max - 1 and y > 24:
                    col = cream[3] if y < 33 else cream[2]
                put(x, y, col)

    # 8. Draw Right Lute Body (striped walnut pear-shaped body)
    for y in range(19, 39):
        t = (y - 19.0) / 19.0
        hw = pear_half_width(t)
        cx = cx_right(y)
        x_min = int(math.ceil(cx - hw))
        x_max = int(math.floor(cx + hw))
        for x in range(x_min, x_max + 1):
            if x == x_min:
                put(x, y, wood[0])
            elif x == x_max:
                put(x, y, darkwood[1] if 0.15 <= t <= 0.88 else darkwood[0])
            elif y == 38:
                put(x, y, maple[0])
            else:
                u = (x - cx) / max(1.0, hw)
                # 5 curved longitudinal walnut stripes fanning along the pear contour
                rib = int(math.floor((u + 1.0) / 0.4))
                rib = max(0, min(4, rib))
                is_light_walnut = (rib % 2 == 0)
                if is_light_walnut:
                    if u < -0.35 and t < 0.72:
                        col = cedar[5] if t > 0.25 else cedar[6]
                    elif u < 0.25:
                        col = cedar[4]
                    else:
                        col = cedar[3] if t < 0.78 else cedar[2]
                else:
                    if u < -0.15:
                        col = wood[4]
                    elif u < 0.35:
                        col = wood[3]
                    else:
                        col = wood[2]
                put(x, y, col)

    # 9. Diverging Necks, Nuts & Bent-Back Pegboxes (y=2..19)
    for y in range(7, 20):
        # Left neck
        mid_l = int(math.floor(cx_left(y) + 0.5))
        put(mid_l - 2, y, darkwood[0])
        put(mid_l - 1, y, darkwood[1])
        put(mid_l, y, darkwood[2] if y % 3 != 0 else darkwood[3])
        put(mid_l + 1, y, darkwood[1])
        put(mid_l + 2, y, wood[2] if y < 18 else wood[1])

        # Right neck
        mid_r = int(math.floor(cx_right(y) + 0.5))
        put(mid_r - 2, y, wood[3] if y < 18 else wood[2])
        put(mid_r - 1, y, darkwood[1])
        put(mid_r, y, darkwood[2] if y % 3 != 0 else darkwood[3])
        put(mid_r + 1, y, darkwood[1])
        put(mid_r + 2, y, darkwood[0])

    # Ivory nuts at y=6
    put(3, 6, wood[0])
    hline(4, 6, 6, cream[6])
    put(7, 6, wood[0])

    put(24, 6, wood[0])
    hline(25, 27, 6, cream[6])
    put(28, 6, wood[0])

    # Left bent-back pegbox (y=2..5) showing 3/4 top plane & unilateral tuning pegs
    hline(2, 4, 2, wood[0])
    put(1, 3, cedar[5])
    put(2, 3, wood[0])
    put(3, 3, wood[6])
    put(4, 3, wood[5])
    put(5, 3, wood[0])

    put(2, 4, wood[0])
    put(3, 4, wood[5])
    put(4, 4, wood[5])
    put(5, 4, wood[4])
    put(6, 4, wood[0])

    put(1, 5, cedar[5])
    put(2, 5, wood[0])
    put(3, 5, wood[5])
    put(4, 5, wood[4])
    put(5, 5, wood[3])
    put(6, 5, wood[2])
    put(7, 5, wood[0])

    # Right bent-back pegbox (y=2..5) showing 3/4 top plane & unilateral tuning pegs
    hline(27, 29, 2, wood[0])
    put(26, 3, wood[0])
    put(27, 3, wood[5])
    put(28, 3, wood[4])
    put(29, 3, wood[0])
    put(30, 3, cedar[4])

    put(25, 4, wood[0])
    put(26, 4, wood[5])
    put(27, 4, wood[4])
    put(28, 4, wood[3])
    put(29, 4, wood[0])

    put(24, 5, wood[0])
    put(25, 5, wood[4])
    put(26, 5, wood[4])
    put(27, 5, wood[3])
    put(28, 5, wood[2])
    put(29, 5, wood[0])
    put(30, 5, cedar[4])

    # 10. One Round Sound Hole per Lute (4x4 rounded circle with carved rosette ring)
    # Left lute sound hole centered around (8.5, 28.5): x=7..10, y=27..30
    left_hole = set()
    for y in range(27, 31):
        for x in range(7, 11):
            if (x in (7, 10)) and (y in (27, 30)):
                put(x, y, cedar[4])
            else:
                put(x, y, darkwood[0])
                left_hole.add((x, y))

    # Right lute sound hole centered around (22.5, 28.5): x=21..24, y=27..30
    right_hole = set()
    put(22, 26, cedar[6])
    put(23, 26, cedar[5])
    put(20, 28, cedar[6])
    put(20, 29, cedar[5])
    put(25, 28, cedar[4])
    put(25, 29, cedar[3])
    put(22, 31, cedar[4])
    put(23, 31, cedar[3])
    for y in range(27, 31):
        for x in range(21, 25):
            if (x in (21, 24)) and (y in (27, 30)):
                put(x, y, cedar[6] if x == 21 and y == 27 else cedar[4])
            else:
                put(x, y, darkwood[0])
                right_hole.add((x, y))

    # 11. Straight Horizontal Tie-Bridges at y=34 (no curve, no face features)
    # Left lute bridge (x=7..11, y=34)
    put(7, 34, darkwood[3])
    put(8, 34, darkwood[2])
    hline(9, 11, 34, darkwood[1])
    hline(8, 11, 35, cream[2])

    # Right lute bridge (x=20..24, y=34)
    put(20, 34, darkwood[2])
    hline(21, 24, 34, darkwood[0])
    hline(20, 24, 35, cedar[5])

    # 12. Continuous Strings from Nut (y=7) across Sound Hole down to Bridge (y=33)
    for y in range(7, 34):
        # Left lute strings
        mid_l = int(math.floor(cx_left(y) + 0.5))
        for sx in (mid_l - 1, mid_l + 1):
            if (sx, y) in left_hole:
                put(sx, y, darkwood[4])
            elif y <= 19:
                put(sx, y, cream[3])
            else:
                put(sx, y, cream[1])

        # Right lute strings
        mid_r = int(math.floor(cx_right(y) + 0.5))
        for sx in (mid_r - 1, mid_r + 1):
            if (sx, y) in right_hole:
                put(sx, y, wood[4])
            elif y <= 19:
                put(sx, y, cream[4])
            else:
                put(sx, y, cream[5])

    # 13. Foreground Velvet Cradle Lip, Center Divider & Carved Wooden Front Apron (y=35..45)
    # Center divider bolster & front stile (x=15..16)
    put(15, 35, red[4])
    put(16, 35, maple[4])
    put(15, 36, maple[4])
    put(16, 36, maple[2])
    put(15, 37, maple[3])
    put(16, 37, maple[1])

    # Scalloped plush velvet front saddle lips hugging bottom bouts of both lutes
    for x in range(4, 15):
        if x in (4, 14):
            put(x, 36, maple[4])
            put(x, 37, maple[3])
            put(x, 38, maple[2])
        elif x in (5, 6, 12, 13):
            put(x, 37, red[4] if x < 9 else maple[4])
            put(x, 38, maple[3])
        else:
            put(x, 38, red[4] if x <= 9 else maple[4])

    for x in range(17, 28):
        if x in (17, 27):
            put(x, 36, maple[4] if x == 17 else maple[3])
            put(x, 37, maple[3] if x == 17 else maple[2])
            put(x, 38, maple[2])
        elif x in (18, 19, 25, 26):
            put(x, 37, maple[4] if x < 22 else maple[3])
            put(x, 38, maple[2])
        else:
            put(x, 38, maple[4] if x <= 22 else maple[3])

    # Front corner wooden posts (3/4 top caps at y=35..36, vertical stiles y=37..44)
    put(1, 35, wood[0])
    put(2, 35, wood[6])
    put(3, 35, wood[5])
    put(28, 35, wood[5])
    put(29, 35, wood[4])
    put(30, 35, wood[0])

    for y in range(36, 45):
        put(1, y, wood[0])
        put(2, y, wood[5] if y < 39 else wood[4])
        put(3, y, wood[3])
        put(28, y, wood[3])
        put(29, y, wood[2] if y < 39 else wood[1])
        put(30, y, wood[0])

    # Visible 3/4 top wooden bevel ledge of front cradle rail (y=39)
    hline(4, 14, 39, wood[6])
    put(15, 38, wood[5])
    put(16, 38, wood[4])
    put(15, 39, wood[5])
    put(16, 39, wood[4])
    hline(17, 27, 39, wood[5])

    # Carved front wooden apron face (y=40..43)
    hline(4, 14, 40, wood[2])
    put(15, 40, wood[4])
    put(16, 40, wood[3])
    hline(17, 27, 40, wood[2])

    put(4, 41, wood[2])
    hline(5, 13, 41, wood[4])
    put(14, 41, wood[2])
    put(15, 41, wood[4])
    put(16, 41, wood[2])
    put(17, 41, wood[2])
    hline(18, 26, 41, wood[3])
    put(27, 41, wood[1])

    hline(4, 14, 42, wood[3])
    put(15, 42, wood[3])
    put(16, 42, wood[2])
    hline(17, 27, 42, wood[2])

    # Arched bottom apron outline & left/right carved bracket feet (y=43..45)
    hline(6, 25, 43, wood[0])

    # Left bracket foot
    put(4, 43, wood[3])
    put(5, 43, wood[2])
    put(6, 43, wood[0])
    put(4, 44, wood[2])
    put(5, 44, wood[0])
    hline(1, 5, 45, wood[0])

    # Right bracket foot
    put(25, 43, wood[0])
    put(26, 43, wood[2])
    put(27, 43, wood[2])
    put(26, 44, wood[0])
    put(27, 44, wood[1])
    hline(26, 30, 45, wood[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-court-lute-duet-rack"
    img = draw_lute_duet_rack()
    validate_sprite(img, (32, 48))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()