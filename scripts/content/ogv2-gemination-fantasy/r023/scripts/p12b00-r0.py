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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_staurolite() -> Image.Image:
    """
    Two sharp-faceted hexagonal dark grey-brown staurolite crystal prisms crossing
    at a 90-degree right angle in a low rough gray rock matrix, all four angular
    tips cleanly exposed, lit top facet on each.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    rock = RAMP["ibushi"]
    cryst = RAMP["soil"]
    stone_hi = RAMP["stone"]  # dark grey-brown stone highlight accents if needed

    # 1. Opaque ground contact shadow under the rough gray rock matrix
    draw.polygon([(6, 29), (25, 29), (23, 30), (8, 30)], fill=RAMP["kuro"][0])

    # 2. Low rough angular gray rock matrix (cradling center/lower crystal cross)
    # Back-top small matrix peak behind the central X-crossing
    draw.polygon([(12, 8), (16, 6), (19, 8), (19, 12), (12, 12)], fill=rock[0])
    draw.polygon([(13, 8), (16, 7), (18, 8), (18, 11), (13, 11)], fill=rock[3])
    put_px(img, 15, 7, rock[5])
    put_px(img, 14, 8, rock[4])

    # Left jagged rock shoulder (in left V, staying above y=16 on far left so BL tip is exposed)
    draw.polygon([(2, 13), (5, 10), (11, 10), (11, 17), (5, 17), (2, 15)], fill=rock[0])
    draw.polygon([(3, 13), (5, 11), (10, 11), (10, 14), (3, 14)], fill=rock[5])
    draw.polygon([(3, 14), (10, 14), (10, 16), (5, 16), (3, 15)], fill=rock[2])
    put_px(img, 5, 11, rock[6])
    put_px(img, 6, 11, rock[6])
    put_px(img, 4, 12, rock[4])

    # Right jagged rock shoulder (in right V, staying above y=16 on far right so BR tip is exposed)
    draw.polygon([(20, 10), (26, 10), (29, 13), (29, 15), (26, 17), (20, 17)], fill=rock[0])
    draw.polygon([(21, 11), (26, 11), (28, 13), (21, 14)], fill=rock[4])
    draw.polygon([(21, 14), (28, 14), (26, 16), (21, 16)], fill=rock[1])
    put_px(img, 25, 11, rock[5])

    # Front-center chunky fractured rock matrix base (y = 16..29, x = 6..25)
    draw.polygon(
        [
            (9, 16),
            (22, 16),
            (25, 25),
            (24, 28),
            (18, 29),
            (12, 29),
            (7, 28),
            (6, 25),
        ],
        fill=rock[0],
    )
    # Lit upper shelf of rock matrix (top-left light)
    draw.polygon([(10, 17), (21, 17), (22, 22), (16, 23), (9, 22)], fill=rock[4])
    draw.polygon([(10, 18), (16, 18), (15, 22), (10, 21)], fill=rock[5])
    # Angular fractured front cliff facets of rock matrix (3/4 vertical depth)
    draw.polygon([(7, 25), (12, 22), (15, 23), (13, 28), (8, 27)], fill=rock[3])
    draw.polygon([(15, 23), (19, 22), (20, 28), (13, 28)], fill=rock[2])
    draw.polygon([(19, 22), (24, 25), (23, 27), (19, 28)], fill=rock[1])
    # Sharp fracture highlights and dark crevices on the gray matrix
    for px, py in [(12, 22), (13, 22), (14, 23), (11, 19)]:
        put_px(img, px, py, rock[6])
    for px, py in [(15, 24), (15, 25), (15, 26), (19, 23), (19, 24), (16, 18), (17, 19)]:
        put_px(img, px, py, rock[1])

    # Contact shadows cast by the lower crystal arms onto the gray rock matrix
    for px, py in [(9, 24), (9, 25), (10, 24), (21, 24), (22, 25), (14, 18), (17, 18)]:
        put_px(img, px, py, rock[0])

    # 3. Two 90-degree intersecting hexagonal dark grey-brown mineral prisms
    # Helper predicates for Prism 2 (BL to TR, axis (+1, -1))
    def in_prism2_body(x: int, y: int) -> bool:
        u = x + y
        v = x - y
        if not (22 <= u <= 33):
            return False
        if v < -13:
            return False
        if u <= 27:
            return v <= 20
        return (2 * x - y <= 43) and (2 * x + y <= 57)

    # Helper predicates for Prism 1 (TL to BR, axis (+1, +1), mirror x' = 31 - x)
    def in_prism1_body(x: int, y: int) -> bool:
        return in_prism2_body(31 - x, y)

    # Render Prism 2 body (BL to TR)
    for y in range(32):
        for x in range(32):
            if not in_prism2_body(x, y):
                continue
            u = x + y
            v = x - y
            on_top_end = (u <= 27 and v == 20) or (
                u > 27 and ((2 * x - y >= 42 and y <= 7) or (2 * x + y >= 56 and y >= 7))
            )
            if u == 22 or u == 33 or on_top_end:
                col = cryst[0]
            elif u == 23 or (u <= 27 and v == 19):
                col = cryst[5]
            elif 24 <= u <= 26:
                col = cryst[4]  # flat lit top facet
            elif u == 27:
                col = cryst[5]  # sharp central hexagonal ridge
            elif 28 <= u <= 30:
                col = cryst[2]  # flat shaded front-right side facet
            else:
                col = cryst[1]  # steep dark lower-right facet
            put_px(img, x, y, col)

    # Render Prism 1 body (TL to BR) with true interpenetration twin seam
    for y in range(32):
        for x in range(32):
            if not in_prism1_body(x, y):
                continue
            p2 = in_prism2_body(x, y)
            xp = 31 - x
            up = xp + y
            vp = xp - y
            u2 = x + y

            on_tl_end = (up <= 27 and vp == 20) or (
                up > 27 and ((2 * xp - y >= 42 and y <= 7) or (2 * xp + y >= 56 and y >= 7))
            )

            if p2:
                # Co-planar twin crystal interpenetration zone: crisp facet miters, no sausage overlap
                if 23 <= up <= 27 and 23 <= u2 <= 27:
                    if up == 27 or u2 == 27:
                        col = cryst[5]  # crossed sharp crystal ridges
                    elif up == u2:
                        col = stone_hi[4]  # subtle stony twin miter line
                    else:
                        col = cryst[4]  # continuous flat lit top facets
                    put_px(img, x, y, col)
                    continue
                elif (up in (22, 33) or u2 in (22, 33)) and not (23 <= up <= 27 or 23 <= u2 <= 27):
                    put_px(img, x, y, cryst[0])
                    continue
                elif up == 22 and 28 <= u2 <= 32:
                    # Sharp 90-degree inner crystal crease shadow where Prism 1 cuts Prism 2's side
                    put_px(img, x, y, cryst[1])
                    continue
                elif up == 33 and 23 <= u2 <= 27:
                    # Crisp step shadow cast by Prism 1 onto Prism 2's lower-left top facet
                    put_px(img, x, y, cryst[2])
                    continue
                elif 28 <= up <= 32 and 23 <= u2 <= 27:
                    # Let Prism 2's lit top facet stay visible on its upper-right emergence, or step cleanly
                    if up >= 30 and u2 <= 26:
                        continue

            if up == 22 or up == 33 or on_tl_end:
                col = cryst[0]
            elif up <= 27 and vp == 19:
                col = cryst[5]  # top-left chisel cut catches direct light
            elif up == 23:
                col = cryst[4]
            elif 24 <= up <= 26:
                col = cryst[4]  # flat lit top facet
            elif up == 27:
                col = cryst[5]  # sharp central hexagonal ridge
            elif 28 <= up <= 30:
                col = cryst[3]  # medium-lit front-left side facet (faces left light)
            else:
                col = cryst[1]  # steep dark lower-left facet
            put_px(img, x, y, col)

    # 4. Crisp 6-sided angular hexagonal crystal end-caps on both front-facing lower tips
    # Bottom-Left hexagonal end-cap (faces down-left): vertices (5,17)-(8,20)-(9,22)-(8,25)-(5,22)-(4,19)
    bl_rows = {
        17: (5, 5),
        18: (4, 6),
        19: (4, 7),
        20: (4, 8),
        21: (5, 9),
        22: (5, 9),
        23: (6, 9),
        24: (7, 8),
        25: (8, 8),
    }
    for y, (x0, x1) in bl_rows.items():
        for x in range(x0, x1 + 1):
            if y in (17, 25) or x == x0 or (y >= 22 and x - y == -17):
                col = cryst[0]  # sharp outer hexagonal end outline
            elif x - y == -12 and 18 <= y <= 20:
                col = cryst[5]  # razor-sharp top-rim ridge separating top facet from flat end face
            elif x == x1 and 21 <= y <= 23:
                col = cryst[3]  # sharp inner side ridge separating end face from dark right facet
            elif y <= 20:
                col = cryst[3]  # upper flat end-cap plane
            else:
                col = cryst[2]  # lower flat end-cap plane
            put_px(img, x, y, col)

    # Bottom-Right hexagonal end-cap (faces down-right, shaded darker): mirror x' = 31 - x
    for y, (x0, x1) in bl_rows.items():
        rx0, rx1 = 31 - x1, 31 - x0
        for x in range(rx0, rx1 + 1):
            xp = 31 - x
            if y in (17, 25) or xp == x0 or (y >= 22 and xp - y == -17):
                col = cryst[0]  # sharp outer hexagonal end outline
            elif xp - y == -12 and 18 <= y <= 20:
                col = cryst[5] if xp <= 6 else cryst[4]  # sharp top-left end-cap rim ridge
            elif xp == x1 and 21 <= y <= 23:
                col = cryst[4]  # crisp ridge between lit-left side facet and shaded end face
            elif y <= 20:
                col = cryst[2]  # shaded flat end-cap upper plane
            else:
                col = cryst[1]  # shaded flat end-cap lower plane
            put_px(img, x, y, col)

    # Extra stony grey-brown mineral texture specks on flat facets so surfaces look like stone, not smooth plastic
    for px, py, col in [
        (10, 5, stone_hi[3]),
        (11, 6, cryst[3]),
        (20, 5, stone_hi[3]),
        (19, 6, cryst[3]),
        (9, 16, stone_hi[3]),
        (10, 15, cryst[3]),
        (21, 15, stone_hi[3]),
        (22, 16, cryst[3]),
        (11, 9, cryst[2]),
        (20, 10, cryst[1]),
    ]:
        put_px(img, px, py, col)

    return img


def draw_mold_tray(img: Image.Image, x0: int, y0: int, is_left: bool) -> None:
    """
    Draws one half of a dwarven foundry bell core-box laid flat on the ground in
    3/4 top-down view, open side up: a 14px-wide shallow wooden tray (with iron
    corner straps, alignment pins/sockets, and a 3px front board directly on the
    floor — no doors, no legs) filled with dark packed sand and a concave stepped
    bell-shaped hollow pressed into it.
    Total footprint: width = 14 (x0..x0+13), height = 20 (y0..y0+19) + 1px shadow.
    """
    wood = RAMP["wood"]
    steel = RAMP["steel"]
    sand = RAMP["kuro"]

    x1 = x0 + 13
    # Ground contact shadow directly beneath the flat tray (no legs!)
    for x in range(x0 + 1, x1 + 1):
        put_px(img, x, y0 + 20, sand[0])

    # 1. Top outer outline (y0)
    for x in range(x0, x1 + 1):
        is_corner = (x <= x0 + 1) or (x >= x1 - 1)
        put_px(img, x, y0, steel[0] if is_corner else wood[0])

    # 2. Top wooden frame rim (y0 + 1) with central pouring sprue gate notch
    for x in range(x0, x1 + 1):
        dx = x - x0
        if dx in (0, 13):
            col = steel[0]
        elif dx == 1:
            col = steel[4] if is_left else steel[3]
        elif dx == 12:
            col = steel[3] if is_left else steel[2]
        elif dx in (6, 7):
            col = wood[2]  # recessed pouring sprue notch in top wooden rim
        elif dx < 6:
            col = wood[6] if is_left else wood[5]
        else:
            col = wood[5] if is_left else wood[4]
        put_px(img, x, y0 + 1, col)

    # 3. Inner back wooden wall step (y0 + 2) showing shallow tray rim depth above sand
    put_px(img, x0, y0 + 2, steel[0])
    put_px(img, x0 + 1, y0 + 2, steel[3])
    for dx in range(2, 12):
        if dx in (6, 7):
            put_px(img, x0 + dx, y0 + 2, sand[0])  # sprue channel drop
        else:
            put_px(img, x0 + dx, y0 + 2, wood[1] if dx < 6 else wood[2])
    put_px(img, x1 - 1, y0 + 2, steel[2])
    put_px(img, x1, y0 + 2, steel[0])

    # 4. Side wooden rims + 10x12 dark packed foundry sand bed (y0 + 3 .. y0 + 14)
    for ry in range(12):
        y = y0 + 3 + ry
        # Left & right outer outlines and wooden tray side rims
        is_strap = ry >= 10
        put_px(img, x0, y, steel[0] if is_strap else wood[0])
        put_px(
            img,
            x0 + 1,
            y,
            steel[4] if is_strap else (wood[6] if (is_left and ry < 7) else wood[5]),
        )
        put_px(
            img,
            x1 - 1,
            y,
            steel[3] if is_strap else (wood[5] if ry < 5 else wood[4]),
        )
        put_px(img, x1, y, steel[0] if is_strap else wood[0])

        # Base dark packed sand fill (dx = 2..11) with subtle rim shadow on top & left
        for dx in range(2, 12):
            if ry == 0 or dx == 2:
                col = sand[2]  # subtle contact shadow from proud wooden rim
            else:
                # Subtle deterministic sand grain texture
                col = sand[2] if ((dx * 3 + ry * 5) % 11 == 0) else sand[3]
            put_px(img, x0 + dx, y, col)

    # 5. Concave stepped bell-shaped hollow pressed into the dark packed sand
    # Inverted concave top-left lighting: top/left cavity walls cast deep shadow (sand[0..1]),
    # curved right/bottom inner walls face up-left toward the light (sand[4..5]).
    # Bell rows inside ry = 0..9 (leaving ry = 10..11 as flat packed sand below the bell mouth):
    bell_profile = [
        # (ry, dx_start, dx_end, row_colors)
        (0, 6, 7, [sand[0], sand[2]]),  # 2px pouring sprue neck
        (1, 5, 8, [sand[0], sand[0], sand[1], sand[4]]),  # 4px bell crown top
        (2, 5, 8, [sand[0], sand[1], sand[2], sand[4]]),  # 4px rounded bell dome
        (3, 4, 9, [sand[0], sand[0], sand[2], sand[3], sand[4], sand[5]]),  # 6px stepped shoulder ring
        (4, 4, 9, [sand[0], sand[1], sand[1], sand[2], sand[3], sand[4]]),  # 6px upper bell body
        (5, 4, 9, [sand[0], sand[1], sand[1], sand[2], sand[3], sand[4]]),  # 6px bell waist
        (6, 4, 9, [sand[0], sand[1], sand[2], sand[2], sand[4], sand[5]]),  # 6px lower stepped rib
        (7, 3, 10, [sand[0], sand[0], sand[1], sand[2], sand[2], sand[3], sand[4], sand[5]]),  # 8px flared skirt
        (8, 3, 10, [sand[0], sand[1], sand[1], sand[2], sand[3], sand[4], sand[5], sand[5]]),  # 8px sound-bow flare
        (9, 3, 10, [sand[0], sand[1], sand[3], sand[4], sand[4], sand[5], sand[5], sand[6]]),  # 8px lit bottom mouth bevel
    ]
    for ry, dxs, dxe, cols in bell_profile:
        y = y0 + 3 + ry
        for i, dx in enumerate(range(dxs, dxe + 1)):
            put_px(img, x0 + dx, y, cols[i])

    # 6. Front wooden rim top surface (y0 + 15)
    for dx in range(14):
        x = x0 + dx
        if dx in (0, 13):
            col = steel[0]
        elif dx == 1:
            col = steel[4]
        elif dx == 12:
            col = steel[3]
        elif dx < 8:
            col = wood[6] if is_left else wood[5]
        else:
            col = wood[5] if is_left else wood[4]
        put_px(img, x, y0 + 15, col)

    # 7. Shallow 3px front vertical wooden tray board + bottom outline (y0 + 16 .. y0 + 19)
    # Continuous solid plank with iron corner straps — NO center door seam, NO legs!
    for fy, plank_hi, plank_lo, strap_col in [
        (16, wood[4], wood[3], steel[2]),
        (17, wood[3], wood[2], steel[1]),
        (18, wood[2], wood[1], steel[1]),
    ]:
        y = y0 + fy
        for dx in range(14):
            x = x0 + dx
            if dx in (0, 13):
                col = steel[0]
            elif dx in (1, 12):
                col = strap_col
            elif dx < 8:
                col = plank_hi
            else:
                col = plank_lo
            put_px(img, x, y, col)
    # Subtle horizontal wood grain streak on front board
    put_px(img, x0 + 4, y0 + 17, wood[4])
    put_px(img, x0 + 5, y0 + 17, wood[4])
    put_px(img, x0 + 9, y0 + 16, wood[2])

    # Flat bottom outline resting directly on the floor (y0 + 19)
    for dx in range(14):
        is_corner = dx <= 1 or dx >= 12
        put_px(img, x0 + dx, y0 + 19, steel[0] if is_corner else wood[0])

    # 8. Foundry flask alignment dowel pins / mating sockets on the inner rims
    if is_left:
        # Two small steel alignment pins jutting 1px right from the left tray's right rim
        for py in (y0 + 5, y0 + 12):
            put_px(img, x1, py, steel[4])
            put_px(img, x1 + 1, py, steel[3])
            put_px(img, x1 + 1, py + 1, steel[0])
    else:
        # Two matching steel alignment sockets recessed on the right tray's left rim
        for py in (y0 + 5, y0 + 12):
            put_px(img, x0, py, steel[2])
            put_px(img, x0 + 1, py, steel[0])


def draw_core_box() -> Image.Image:
    """
    Both halves of a dwarven bell-casting core box laid flat on the ground in
    3/4 top-down view, open sides up, slightly staggered on the workshop floor.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Upper-left mold half (x = 1..14, y = 3..23)
    draw_mold_tray(img, x0=1, y0=3, is_left=True)

    # Lower-right matching mold half (x = 17..30, y = 8..28)
    draw_mold_tray(img, x0=17, y0=8, is_left=False)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-amethyst-alternative-staurolite": draw_staurolite(),
        "fa-dwarven-core-box": draw_core_box(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()