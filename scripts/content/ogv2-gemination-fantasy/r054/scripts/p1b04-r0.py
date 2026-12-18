import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def build_mask(w, h, draw_fn):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    draw_fn(d, m)
    pts = set()
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)) > 0:
                pts.add((x, y))
    return pts


def render_region(img, pts, outline_fn, fill_fn):
    for (x, y) in pts:
        is_edge = (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        )
        if is_edge:
            c = outline_fn(x, y) if callable(outline_fn) else outline_fn
            put_px(img, x, y, c)
        else:
            put_px(img, x, y, fill_fn(x, y))


def draw_sycamore_key_piano():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    green = PAL["green"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under feet and bellows
    d.ellipse([3, 26, 28, 30], fill=ink[1])
    d.ellipse([5, 27, 26, 29], fill=ink[0])
    hline(img, 5, 12, 29, ink[0])
    hline(img, 19, 26, 29, ink[0])

    # 2. Wooden end-frames / collars holding the bellows (x=8..9 and x=22..23)
    for x0, x1, is_left in [(8, 9, True), (22, 23, False)]:
        d.rectangle([x0, 7, x1, 25], fill=wood[0])
        for y in range(8, 25):
            if y <= 13:
                c = wood[5] if is_left else wood[4]
            elif y == 14:
                c = wood[6] if is_left else wood[5]
            else:
                c = wood[3] if is_left else wood[2]
            for x in range(x0, x1 + 1):
                put_px(img, x, y, c)
        vline(img, x0 if is_left else x1, 7, 25, wood[0])

    # 3. Three deep green bellows folds exposed between end-caps (x=10..21)
    # Each fold spans 4 columns: (10..13), (14..17), (18..21)
    folds = [(10, 11, 12, 13), (14, 15, 16, 17), (18, 19, 20, 21)]
    for idx, (x_l, x_c1, x_c2, x_v) in enumerate(folds):
        # Zig-zag top and bottom contour for accordion pleats
        put_px(img, x_l, 8, green[0])
        put_px(img, x_c1, 7, green[0])
        put_px(img, x_c2, 7, green[0])
        put_px(img, x_v, 8, green[0])

        # Top plane (y=8..14): ~39% of bellows height, angled in 3/4 view
        for y in range(8, 15):
            if y >= 9:
                put_px(img, x_l, y, green[4] if y >= 13 else green[3])
                put_px(img, x_v, y, green[0] if y == 14 else green[1])
            put_px(img, x_c1, y, green[5] if y == 14 else green[4])
            put_px(img, x_c2, y, green[4] if y == 14 else green[3])

        # Front pleated face (y=15..24)
        for y in range(15, 25):
            # Left lit slope of pleat
            c_left = green[3] if y <= 19 else green[2]
            if idx == 2 and y >= 21:
                c_left = green[2]
            put_px(img, x_l, y, c_left)

            # Pleat ridge peak
            c_peak = green[4] if y == 15 else (green[3] if y <= 18 else green[2])
            put_px(img, x_c1, y, c_peak)

            # Right shaded slope of pleat
            c_right = green[2] if y == 15 else green[1]
            put_px(img, x_c2, y, c_right)

            # Deep valley crease between folds
            if y <= 23:
                put_px(img, x_v, y, green[0])

        # Bottom zig-zag outline
        put_px(img, x_l, 24, green[0])
        put_px(img, x_c1, 25, green[0])
        put_px(img, x_c2, 25, green[0])
        put_px(img, x_v, 24, green[0])

    # Outer vertical boundaries of the 3 bellows folds against wooden collars
    vline(img, 10, 9, 23, green[2])
    vline(img, 21, 9, 23, green[0])

    # 4. Broad maple-seed wings (sycamore samaras) capping left and right ends
    left_wing = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.polygon([(8, 7), (6, 4), (3, 3), (1, 5), (1, 14), (2, 20), (5, 24), (8, 24), (8, 8)], fill=255),
            dr.ellipse([1, 3, 7, 11], fill=255),
            dr.ellipse([3, 17, 9, 24], fill=255),
        ),
    )

    def left_wing_outline(x, y):
        return cha[0] if y >= 18 and x >= 3 else straw[0]

    def left_wing_fill(x, y):
        # Plump seed nut at base of samara
        nut_d = ((x - 6.2) / 2.8) ** 2 + ((y - 20.5) / 3.3) ** 2
        if nut_d <= 1.0:
            if nut_d > 0.72:
                return cha[2]
            if x <= 5 and y <= 20:
                return cha[6]
            if x <= 6 and y <= 21:
                return cha[5]
            return cha[4] if y <= 21 else cha[3]
        # Thick outer leading-edge woody rib
        if x <= 2 or (x == 3 and y <= 6):
            return cedar[6] if y <= 9 else (cedar[5] if y <= 14 else cedar[4])
        # 3/4 Top plane of broad arched wing cap (y=4..10)
        if y <= 10:
            if y == 10 and 3 <= x <= 7:
                return cream[6]
            return straw[5] if x <= 6 else straw[4]
        # Front papery veined blade (y=11..18)
        return straw[4] if (x + y) <= 19 else straw[3]

    render_region(img, left_wing, left_wing_outline, left_wing_fill)
    # Delicate branching samara veins on left wing
    for vx, vy, vc in [
        (3, 7, straw[3]), (4, 8, straw[3]), (6, 8, straw[3]),
        (3, 11, straw[2]), (4, 12, straw[2]), (5, 12, straw[2]), (6, 13, straw[2]),
        (3, 14, straw[2]), (4, 15, straw[2]), (5, 16, straw[1]), (7, 16, straw[2]),
        (4, 17, straw[1]), (5, 18, cha[1]), (6, 18, cha[1]),
    ]:
        if (vx, vy) in left_wing:
            put_px(img, vx, vy, vc)

    right_wing = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.polygon([(23, 7), (25, 4), (28, 3), (30, 5), (30, 14), (29, 20), (26, 24), (23, 24), (23, 8)], fill=255),
            dr.ellipse([24, 3, 30, 11], fill=255),
            dr.ellipse([22, 17, 28, 24], fill=255),
        ),
    )

    def right_wing_outline(x, y):
        return cha[0] if y >= 18 and x <= 28 else straw[0]

    def right_wing_fill(x, y):
        # Plump seed nut at base (shaded with top-left light)
        nut_d = ((x - 24.8) / 2.8) ** 2 + ((y - 20.5) / 3.3) ** 2
        if nut_d <= 1.0:
            if nut_d > 0.72:
                return cha[1]
            if x <= 24 and y <= 20:
                return cha[5]
            if x <= 25 and y <= 21:
                return cha[4]
            return cha[2]
        # Thick outer spine on right edge (shaded side)
        if x >= 29 or (x == 28 and y <= 6):
            return cedar[4] if y <= 9 else (cedar[3] if y <= 14 else cedar[2])
        # 3/4 Top plane of right wing cap (y=4..10)
        if y <= 10:
            if y == 10 and 24 <= x <= 27:
                return straw[5]
            return straw[5] if x <= 25 else (straw[4] if x <= 27 else straw[3])
        # Front papery blade (y=11..18)
        return straw[3] if x <= 26 and y <= 15 else straw[2]

    render_region(img, right_wing, right_wing_outline, right_wing_fill)
    # Branching samara veins on right wing
    for vx, vy, vc in [
        (28, 7, straw[2]), (27, 8, straw[2]), (25, 8, straw[3]),
        (28, 11, straw[1]), (27, 12, straw[1]), (26, 12, straw[1]), (25, 13, straw[2]),
        (28, 14, straw[1]), (27, 15, straw[1]), (26, 16, straw[1]), (24, 16, straw[1]),
        (26, 18, cha[1]), (25, 18, cha[1]),
    ]:
        if (vx, vy) in right_wing:
            put_px(img, vx, vy, vc)

    # Subtle miniature sycamore-piano ivory keys on the right wooden collar ledge
    for ky in (12, 14, 16, 18):
        put_px(img, 22, ky, cream[6])
        put_px(img, 23, ky, cream[4])
        put_px(img, 22, ky + 1, wood[1])
        put_px(img, 23, ky + 1, wood[0])

    # 5. Two carved wooden feet stepping forward in 3/4 view (y=24..29)
    left_foot = build_mask(
        w,
        h,
        lambda dr, _: dr.polygon([(6, 25), (7, 24), (11, 24), (11, 28), (10, 29), (6, 29)], fill=255),
    )
    render_region(
        img,
        left_foot,
        wood[0],
        lambda x, y: (
            wood[6] if (y == 25 and x <= 8) else
            wood[5] if y <= 26 else
            (wood[1] if x == 8 else (wood[3] if x <= 9 else wood[2]))
        ),
    )

    right_foot = build_mask(
        w,
        h,
        lambda dr, _: dr.polygon([(20, 24), (24, 24), (25, 25), (25, 29), (21, 29), (20, 28)], fill=255),
    )
    render_region(
        img,
        right_foot,
        wood[0],
        lambda x, y: (
            wood[5] if (y == 25 and x <= 22) else
            wood[4] if y <= 26 else
            (wood[1] if x == 23 else (wood[2] if x <= 22 else wood[1]))
        ),
    )

    return img


def draw_teacup_tub():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]
    wht = PAL["white"]
    cwht = PAL["coolwhite"]
    navy = PAL["navy"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    fol = PAL["foliage"]
    moss = PAL["moss"]

    # Lilac porcelain shade aliases (dark violet outline -> soft pastel lilac -> glint)
    L_OUT = pave[0]   # #2a2640
    L_DK = conc[0]    # #3a3452
    L_SH = conc[1]    # #544c68
    L_MD = wht[0]     # #6e6a84
    L_LAV = navy[5]   # #8690c4
    L_LT = wht[1]     # #9490a4
    L_PL = wht[2]     # #b4b0be
    L_HI = wht[3]     # #d0ccd4
    L_SP = wht[5]     # #f2eeea

    # 1. Opaque contact shadow under broad saucer
    d.ellipse([4, 27, 26, 30], fill=ink[1])
    d.ellipse([7, 28, 23, 30], fill=ink[0])

    # 2. Broad lilac saucer (x=1..29, y=17..29)
    saucer = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([1, 17, 29, 28], fill=255),
            dr.ellipse([3, 19, 27, 29], fill=255),
        ),
    )

    def saucer_fill(x, y):
        # Recessed inner well under teacup
        well_d = ((x - 15.0) / 8.8) ** 2 + ((y - 23.2) / 3.0) ** 2
        if well_d <= 1.0:
            return L_DK if x >= 15 or y >= 24 else L_SH
        # Painted lavender-rose decorative ring on saucer flange
        ring_d = ((x - 15.0) / 12.2) ** 2 + ((y - 22.6) / 4.3) ** 2
        if 0.82 <= ring_d <= 1.05 and y <= 26:
            return L_LAV if x <= 18 else L_MD
        # Lower front/bottom saucer lip thickness
        if y >= 27:
            return L_SH if x <= 14 else L_DK
        # Top-left lit porcelain flange vs right/bottom shaded flange
        if x + y <= 34:
            return L_HI if (x <= 8 and y <= 22) else L_PL
        if x <= 16 and y <= 25:
            return L_LT
        return L_MD if x <= 22 else L_SH

    render_region(img, saucer, L_OUT, saucer_fill)
    put_px(img, 4, 20, L_SP)
    put_px(img, 5, 19, L_SP)

    # 3. Ornate looped teacup handle on left (x=1..7, y=11..20)
    handle = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([1, 11, 8, 20], fill=255),
            dr.ellipse([3, 13, 6, 18], fill=0),
        ),
    )
    render_region(
        img,
        handle,
        L_OUT,
        lambda x, y: L_HI if y <= 13 else (L_PL if x <= 3 and y <= 16 else (L_MD if y <= 18 else L_SH)),
    )
    put_px(img, 3, 12, L_SP)

    # 4. Chipped lilac teacup bowl (x=6..25, y=7..25)
    cup = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([6, 7, 25, 15], fill=255),
            dr.polygon([(6, 11), (25, 11), (24, 18), (21, 24), (10, 24), (7, 18)], fill=255),
            dr.ellipse([7, 14, 24, 24], fill=255),
            dr.rectangle([10, 23, 21, 25], fill=255),
            # Carve a distinct V-chip out of the upper-left teacup rim
            dr.polygon([(8, 6), (12, 6), (10, 9)], fill=0),
        ),
    )

    def cup_fill(x, y):
        # Flared teacup foot-ring sitting in saucer
        if y == 24:
            return L_MD if x <= 14 else L_DK
        # Decorative floral lilac-orchid band around mid-belly
        band_y = int(round(17.5 + 1.5 * math.sin((x - 15.5) / 9.0 * 1.2)))
        if y == band_y:
            return pink[3] if x <= 13 else (L_LAV if x <= 19 else L_SH)
        # Curved bowl volume shading with top-left light
        nx = (x - 15.5) / 9.5
        if nx < -0.55:
            return L_HI if y <= 18 else L_PL
        if nx < -0.15:
            return L_SP if (14 <= y <= 16 and x == 9) else L_PL
        if nx < 0.25:
            return L_LT if y <= 20 else L_MD
        if nx < 0.62:
            return L_MD if y <= 19 else L_SH
        # Subtle saucer bounce light on right curve before dark edge
        if 0.68 <= nx <= 0.82 and 16 <= y <= 19:
            return L_MD
        return L_DK if y >= 19 else L_SH

    render_region(img, cup, L_OUT, cup_fill)

    # 5. Teacup interior opening, bathwater, and chipped biscuit-porcelain edge
    inner_rim = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([7, 8, 24, 14], fill=255),
            dr.polygon([(8, 6), (12, 6), (10, 9)], fill=0),
        ),
    )
    for (x, y) in inner_rim:
        # Visible inner back wall above water level
        if y <= 9:
            put_px(img, x, y, L_SH if x <= 14 else L_PL)
        else:
            # Soapy bathwater inside the tub
            if y == 10:
                put_px(img, x, y, glass[3] if x >= 15 else glass[4])
            elif y == 11:
                put_px(img, x, y, glass[4] if x >= 16 else glass[5])
            else:
                put_px(img, x, y, glass[5] if x <= 15 else glass[4])

    # Crisp rim highlight along upper/front lip (interrupted by the chip at x=9..11)
    for x in range(7, 25):
        for y in range(7, 16):
            if (x, y) in cup and (x, y) not in inner_rim:
                # Front rim ellipse band around y=13..14
                dy_front = 11.0 + 3.3 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.2) ** 2))
                if abs(y - dy_front) <= 0.85 and y >= 12:
                    put_px(img, x, y, L_HI if x <= 17 else L_LT)

    # Unglazed cream ceramic fracture on the V-chip (x=8..12, y=7..10)
    put_px(img, 8, 8, cream[4])
    put_px(img, 9, 8, cream[5])
    put_px(img, 9, 9, cream[3])
    put_px(img, 10, 9, cream[0])
    put_px(img, 10, 10, L_OUT)
    put_px(img, 11, 9, cream[3])
    put_px(img, 11, 8, cream[5])
    put_px(img, 12, 8, cream[2])

    # 6. Leaf-rib washboard leaning out of the water at back-right (x=15..29, y=1..13)
    washboard = set()
    bx, by = 18.2, 12.6
    ux, uy = 0.50, -0.866
    vx, vy = 0.866, 0.50
    wb_uv = {}
    for y in range(1, 14):
        for x in range(14, 30):
            dx, dy = x - bx, y - by
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy
            if 0.0 <= u <= 11.8 and y <= 12:
                # Broad leaf blade tapering to an apex tip at top-right
                if u <= 8.0:
                    max_v = 3.9 + 0.4 * math.sin(u / 8.0 * math.pi)
                else:
                    max_v = 3.9 * max(0.0, 1.0 - ((u - 8.0) / 3.9) ** 1.3)
                if -max_v <= v <= max_v + 0.9:
                    washboard.add((x, y))
                    wb_uv[(x, y)] = (u, v, max_v)

    def wb_outline(x, y):
        # Submerged bottom edge blends into water ripples rather than dark outline
        if y == 12 and 15 <= x <= 23:
            return fol[2]
        return fol[0]

    def wb_fill(x, y):
        u, v, max_v = wb_uv[(x, y)]
        # 3D right leaf-board thickness
        if v > max_v - 0.35:
            return fol[1] if y >= 7 else fol[2]
        # Central leaf midrib
        if abs(v) <= 0.55 and u <= 10.2:
            return moss[5] if u >= 4.0 else moss[4]
        # Raised chevron leaf-ribs acting as washboard corrugations
        if 1.2 <= u <= 9.6:
            rib_phase = (u - 0.32 * abs(v)) % 2.1
            if rib_phase < 0.72:
                return fol[6] if v < 0 else moss[4]
            if rib_phase > 1.42:
                return fol[1] if v > 0 else fol[2]
        return fol[5] if v < 0 and u > 4.0 else (fol[4] if v <= 1.5 else fol[3])

    render_region(img, washboard, wb_outline, wb_fill)
    # Stem tip accent at apex of leaf washboard
    put_px(img, 24, 1, fol[0])
    put_px(img, 24, 2, moss[5])

    # Soap bubbles and water ripples lapping across submerged base of washboard
    for sx, sy, sc in [
        (10, 11, glass[6]), (11, 11, wht[6]), (13, 12, glass[6]),
        (15, 12, glass[6]), (16, 12, wht[6]), (17, 12, glass[6]),
        (19, 12, wht[6]), (20, 13, glass[6]), (21, 12, glass[6]),
        (22, 11, wht[6]),
    ]:
        put_px(img, sx, sy, sc)

    # 7. Crisp white linen folded over the front rim (x=12..19, y=12..22)
    # Subtle cast shadow from hanging linen onto lilac teacup
    vline(img, 20, 15, 21, L_DK)
    hline(img, 13, 19, 22, L_DK)
    hline(img, 15, 19, 23, L_DK)

    linen = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.polygon([(12, 13), (13, 12), (18, 12), (19, 13), (19, 22), (15, 22), (14, 21), (12, 21)], fill=255),
        ),
    )

    def linen_fill(x, y):
        # Top saddle plane folded over teacup rim (y=13..14)
        if y <= 14:
            return wht[6] if x <= 17 else cwht[5]
        # Layered bottom-left front fold hem line at y=20
        if y == 20 and x <= 15:
            return cwht[2]
        # Vertical soft pleat crease dividing two folded cloth panels
        if x == 15 and y >= 15:
            return cwht[2] if y >= 18 else cwht[3]
        if x <= 14:
            return wht[6] if y <= 18 else cwht[5]
        if x <= 17:
            return cwht[5] if y <= 18 else cwht[4]
        return cwht[3]

    render_region(img, linen, cwht[0], linen_fill)
    # Highlight top-left crest of folded linen
    hline(img, 13, 16, 13, wht[6])

    return img


def draw_rosehip_cello():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    maple = PAL["maple"]
    fol = PAL["foliage"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # 1. Grounded opaque contact shadow under the root cradle footprint
    d.ellipse([4, 41, 27, 46], fill=ink[1])
    d.ellipse([6, 42, 25, 45], fill=ink[0])

    # 2. Back root cradle arms & elliptical back base ring (3/4 floor depth)
    back_roots = build_mask(
        w,
        h,
        lambda dr, _: (
            # Back floor root arc
            dr.ellipse([5, 33, 26, 42], fill=255),
            dr.ellipse([8, 35, 23, 40], fill=0),
            # Left arching support root behind cello waist
            dr.polygon([(5, 37), (4, 32), (6, 27), (10, 26), (11, 28), (8, 30), (7, 36)], fill=255),
            # Right arching support root behind cello waist
            dr.polygon([(26, 37), (27, 32), (25, 27), (21, 26), (20, 28), (23, 30), (24, 36)], fill=255),
            # Back cradle crossbar
            dr.rectangle([9, 27, 22, 29], fill=255),
        ),
    )
    render_region(
        img,
        back_roots,
        wood[0],
        lambda x, y: (
            wood[5] if (x <= 10 and y <= 31) else
            wood[4] if (x <= 14 or y <= 28) else
            (wood[3] if x <= 21 else wood[2])
        ),
    )

    # 3. 3D Right side-rib depth of the leaning cello body
    rib_depth = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([11, 16, 23, 27], fill=255),
            dr.ellipse([9, 26, 25, 41], fill=255),
        ),
    )
    render_region(
        img,
        rib_depth,
        maple[0],
        lambda x, y: maple[2] if y <= 30 else maple[1],
    )

    # 4. Two polished red rose hips forming the pinched cello body
    # Lower rose hip (larger lower bout, y=26..41, x=7..23)
    lower_hip = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([7, 26, 23, 41], fill=255),
        ),
    )

    def lower_hip_fill(x, y):
        nx = (x - 15.0) / 8.0
        ny = (y - 33.5) / 7.5
        # Sunlit 3/4 upper-left shoulder dome of lower rose hip
        dist_hi = ((x - 10.8) / 3.2) ** 2 + ((y - 29.8) / 2.6) ** 2
        if dist_hi <= 0.28:
            return cream[6]
        if dist_hi <= 1.0:
            return red[5]
        if nx + ny < -0.35:
            return red[4]
        if nx + ny < 0.25:
            return red[3]
        if nx + ny < 0.72:
            return red[2]
        # Subtle reflected wood-bounce light near bottom-right rim
        if 0.65 <= nx <= 0.85 and 35 <= y <= 38:
            return red[2]
        return maple[1] if ny > 0.5 else red[1]

    render_region(img, lower_hip, maple[0], lower_hip_fill)

    # Upper rose hip (smaller upper bout, y=15..26, x=9..21) pinching cleanly into waist
    upper_hip = build_mask(
        w,
        h,
        lambda dr, _: (
            dr.ellipse([9, 15, 21, 26], fill=255),
        ),
    )

    def upper_hip_fill(x, y):
        # Pinched waist shadow crease where upper rose hip joins lower rose hip
        if y == 25:
            return red[1] if x <= 15 else maple[1]
        nx = (x - 15.0) / 6.0
        ny = (y - 20.5) / 5.5
        # Sunlit 3/4 top dome of upper rose hip
        dist_hi = ((x - 12.0) / 2.6) ** 2 + ((y - 18.2) / 2.2) ** 2
        if dist_hi <= 0.32:
            return cream[6]
        if dist_hi <= 1.0:
            return red[5]
        if ny < -0.15 and nx < 0.35:
            return red[4]
        if nx + ny < 0.25:
            return red[3]
        if nx + ny < 0.72:
            return red[2]
        return maple[1]

    # Seamless pinched waist transition without cutting a harsh black line across center
    for (x, y) in upper_hip:
        is_edge = (
            (x - 1, y) not in upper_hip
            or (x + 1, y) not in upper_hip
            or (x, y - 1) not in upper_hip
            or (x, y + 1) not in upper_hip
        )
        if is_edge:
            if y >= 25 and 11 <= x <= 19:
                put_px(img, x, y, maple[2] if x <= 14 else maple[1])
            else:
                put_px(img, x, y, maple[0])
        else:
            put_px(img, x, y, upper_hip_fill(x, y))

    # Crisp specular highlight accents on both polished rose hips
    put_px(img, 11, 18, cream[6])
    put_px(img, 12, 17, cream[6])
    put_px(img, 10, 29, cream[6])
    put_px(img, 10, 30, cream[6])
    put_px(img, 11, 29, cream[5])

    # 5. Classic cello f-holes, bridge, tailpiece, and endpin on the rosehip body
    # Left and right f-holes flanking the bridge
    for fx in (11, 19):
        put_px(img, fx + (1 if fx == 11 else -1), 28, maple[0])
        vline(img, fx, 28, 32, maple[0])
        put_px(img, fx - (1 if fx == 11 else -1), 32, maple[0])

    # Tailpiece & metallic endpin at rosehip blossom base
    d.polygon([(14, 35), (16, 35), (16, 40), (15, 41), (14, 40)], fill=dwood[0])
    vline(img, 15, 36, 39, dwood[3])
    put_px(img, 14, 36, dwood[4])
    put_px(img, 15, 41, steel[1])
    put_px(img, 15, 42, steel[5])
    put_px(img, 15, 43, steel[2])

    # Projecting cedar bridge in 3/4 view + cast shadow down-right
    hline(img, 15, 18, 33, maple[1])
    d.rectangle([13, 31, 17, 32], fill=cedar[2])
    hline(img, 13, 17, 31, cedar[6])
    put_px(img, 17, 31, cedar[5])

    # 6. Green calyx crowning the top of the upper rose hip (3/4 leafy star collar)
    calyx = build_mask(
        w,
        h,
        lambda dr, _: (
            # Central crown ring
            dr.ellipse([11, 12, 19, 16], fill=255),
            # Left-back & right-back flaring sepals
            dr.polygon([(12, 13), (8, 11), (9, 14), (12, 15)], fill=255),
            dr.polygon([(18, 13), (22, 11), (21, 14), (18, 15)], fill=255),
            # Front sepals draping down over the glossy red upper rosehip dome
            dr.polygon([(11, 14), (9, 17), (12, 16)], fill=255),
            dr.polygon([(13, 15), (12, 18), (15, 16)], fill=255),
            dr.polygon([(17, 15), (18, 18), (15, 16)], fill=255),
            dr.polygon([(19, 14), (21, 17), (18, 16)], fill=255),
        ),
    )
    render_region(
        img,
        calyx,
        fol[0],
        lambda x, y: (
            fol[6] if (x <= 13 and y <= 14) else
            fol[5] if (x <= 16 and y <= 15) else
            (fol[4] if x <= 18 and y <= 16 else fol[2])
        ),
    )
    put_px(img, 10, 13, fol[6])
    put_px(img, 12, 16, fol[5])

    # 7. Long dark neck rising above its green calyx + pegbox, scroll, pegs, fingerboard
    # Four wooden tuning pegs sticking out of the pegbox (y=3..5 and y=6..8)
    for py, c_hi in [(3, wood[5]), (6, wood[4])]:
        # Left pegs (x=10..12)
        d.rectangle([10, py, 12, py + 2], fill=wood[0])
        put_px(img, 11, py + 1, c_hi)
        put_px(img, 12, py + 1, wood[3])
        # Right pegs (x=18..20)
        d.rectangle([18, py, 20, py + 2], fill=wood[0])
        put_px(img, 18, py + 1, wood[3])
        put_px(img, 19, py + 1, wood[2])

    # Long darkwood neck & scroll (y=1..14) + overhanging fingerboard (y=15..24)
    d.rectangle([13, 2, 17, 24], fill=dwood[0])
    # Scroll volute top dome in 3/4 view (y=1..3)
    hline(img, 14, 16, 1, dwood[0])
    put_px(img, 14, 2, dwood[5])
    put_px(img, 15, 2, dwood[4])
    put_px(img, 16, 2, dwood[2])
    put_px(img, 14, 3, dwood[4])
    put_px(img, 15, 3, dwood[0])  # curled scroll spiral eye
    put_px(img, 16, 3, dwood[2])

    # Pegbox recessed channel (y=4..7)
    for y in range(4, 8):
        put_px(img, 14, y, dwood[3])
        put_px(img, 15, y, dwood[0])
        put_px(img, 16, y, dwood[1])

    # Nut ridge at top of dark neck (y=8)
    put_px(img, 14, 8, cream[3])
    put_px(img, 15, 8, cream[2])
    put_px(img, 16, 8, dwood[3])

    # Long dark neck shaft & fingerboard (y=9..23)
    for y in range(9, 24):
        put_px(img, 14, y, dwood[4] if y <= 15 else dwood[3])
        put_px(img, 15, y, dwood[2])
        put_px(img, 16, y, dwood[1])

    # Taut strings: subtle dark-glint ticks on the dark fingerboard, bright over the red rose hips
    for y in range(10, 24, 3):
        put_px(img, 14, y, dwood[5])
        put_px(img, 16, y, dwood[3])
    for y in range(25, 35):
        if y != 31:  # leave cedar bridge top crisp
            put_px(img, 14, y, cream[5] if y <= 30 else cream[4])
            put_px(img, 16, y, cream[3] if y <= 30 else cream[2])

    # 8. Front gnarled root cradle wrapping around and holding the lower rose hip
    front_roots = build_mask(
        w,
        h,
        lambda dr, _: (
            # Left sweeping front root arm + ground rootlet toe
            dr.polygon([(5, 35), (7, 35), (10, 40), (15, 42), (15, 45), (9, 44), (4, 43), (3, 41), (6, 40)], fill=255),
            # Right sweeping front root arm + ground rootlet toe
            dr.polygon([(25, 35), (23, 35), (20, 40), (15, 42), (15, 45), (21, 44), (26, 43), (27, 41), (24, 40)], fill=255),
            # Upward-curling root fingers hugging the lower rosehip belly
            dr.polygon([(9, 41), (9, 38), (11, 38), (12, 41)], fill=255),
            dr.polygon([(21, 41), (21, 38), (19, 38), (18, 41)], fill=255),
        ),
    )

    def front_roots_fill(x, y):
        # Sunlit top surfaces of the front cradle roots
        if x <= 14:
            if y <= 41 or (y == 42 and x >= 10):
                return wood[6] if x <= 9 else wood[5]
            return wood[3] if y == 43 else wood[2]
        else:
            if y <= 40 or (y == 42 and x <= 18):
                return wood[4]
            return wood[2] if y <= 43 else wood[1]

    render_region(img, front_roots, wood[0], front_roots_fill)
    # Extra organic bark highlights on front root knuckles
    put_px(img, 10, 39, wood[6])
    put_px(img, 12, 42, wood[5])
    put_px(img, 20, 39, wood[4])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory argument in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-sycamore-key-piano", (32, 32), draw_sycamore_key_piano()),
        ("fa-fairy-teacup-tub", (32, 32), draw_teacup_tub()),
        ("fa-fairy-rosehip-cello", (32, 48), draw_rosehip_cello()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()