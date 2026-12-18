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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x1 > x2:
                x1, x2 = x2, x1
            for x in range(max(0, x1), min(self.w - 1, x2) + 1):
                self.pix[x, y] = c

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y1 > y2:
                y1, y2 = y2, y1
            for y in range(max(0, y1), min(self.h - 1, y2) + 1):
                self.pix[x, y] = c

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(max(0, y1), min(self.h - 1, y2) + 1):
            for x in range(max(0, x1), min(self.w - 1, x2) + 1):
                self.pix[x, y] = c

    def poly(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=fill)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_copper_bulb(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    clip_fn,
) -> None:
    o = PAL["orange"]
    cr = PAL["cream"]
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            x = cx + dx
            y = cy + dy
            if not clip_fn(x, y):
                continue
            nx = dx / max(1.0, rx + 0.35)
            ny = dy / max(1.0, ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 > 1.05:
                continue
            if d2 > 0.72:
                col = o[0] if (dx + dy >= 1) else o[1]
            else:
                lit = -dx * 0.6 - dy * 0.8
                if lit >= 0.65:
                    col = o[5]
                elif lit >= 0.2:
                    col = o[4]
                elif lit >= -0.35:
                    col = o[3]
                else:
                    col = o[2]
            cv.px(x, y, col)
    # Small papery bulb crown / tip on upper-left
    if clip_fn(cx, cy - ry):
        cv.px(cx, cy - ry, cr[3])
    if clip_fn(cx - 1, cy - ry + 1):
        cv.px(cx - 1, cy - ry + 1, o[5])


def draw_split_watering_trough() -> Image.Image:
    cv = Canvas(32, 32)
    bl = PAL["blue"]
    st = PAL["steel"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    gl = PAL["glass"]
    tl = PAL["teal"]
    cw = PAL["coolwhite"]
    orng = PAL["orange"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow at bottom (y=29..30)
    cv.hline(5, 26, 29, asp[0])
    cv.hline(6, 25, 30, asp[1])
    cv.hline(8, 23, 30, asp[0])
    cv.px(4, 29, asp[1])
    cv.px(27, 29, asp[1])
    cv.px(3, 28, asp[1])
    cv.px(28, 28, asp[1])

    # 2. Front face of square blue soaking tub (x=3..28, y=15..29)
    # Outer dark blue outline
    cv.vline(3, 15, 28, bl[0])
    cv.vline(28, 15, 28, bl[0])
    cv.hline(4, 27, 29, bl[0])
    cv.px(3, 28, bl[0])
    cv.px(28, 28, bl[0])

    # Left corner post (x=4..5) & right corner post (x=26..27)
    for y in range(15, 29):
        cv.px(4, y, bl[4] if y < 21 else bl[3])
        cv.px(5, y, bl[3] if y < 23 else bl[2])
        cv.px(6, y, bl[1])  # inner post recess
        cv.px(25, y, bl[0])  # inner post shadow
        cv.px(26, y, bl[2] if y < 22 else bl[1])
        cv.px(27, y, bl[1] if y < 24 else bl[0])

    # Vertical blue wooden staves across recessed front panel (x=7..24, y=15..28)
    seams = {10, 14, 18, 22}
    for y in range(15, 29):
        for x in range(7, 25):
            if y == 15:
                # Overhang shadow directly below top rim
                cv.px(x, y, bl[1] if x < 17 else bl[0])
                continue
            if x in seams:
                cv.px(x, y, bl[0] if (y in (16, 28) or x >= 18) else bl[1])
                continue
            # Top-left lighting falloff across staves
            if x < 10:
                c = bl[4] if y < 19 else (bl[3] if y < 26 else bl[2])
            elif x < 14:
                c = bl[4] if (x == 11 and y < 18) else (bl[3] if y < 24 else bl[2])
            elif x < 18:
                c = bl[3] if y < 21 else (bl[2] if y < 27 else bl[1])
            elif x < 22:
                c = bl[2] if y < 24 else bl[1]
            else:
                c = bl[2] if y < 19 else bl[1]
            cv.px(x, y, c)

    # Riveted steel hoop strap across front (y=22..23)
    cv.px(3, 22, st[0])
    cv.px(3, 23, st[0])
    cv.px(28, 22, st[0])
    cv.px(28, 23, st[0])
    for x in range(4, 28):
        if x < 11:
            top_c, bot_c = st[4], st[2]
        elif x < 20:
            top_c, bot_c = st[3], st[1]
        else:
            top_c, bot_c = st[2], st[0]
        cv.px(x, 22, top_c)
        cv.px(x, 23, bot_c)
    # Strap rivets
    cv.px(5, 22, st[6])
    cv.px(12, 22, st[5])
    cv.px(20, 22, st[4])
    cv.px(26, 22, st[4])

    # 3. Top plane rim of square blue tub (x=3..28, y=3..14)
    cv.hline(4, 27, 3, bl[0])
    cv.vline(3, 4, 14, bl[0])
    cv.vline(28, 4, 14, bl[0])
    # Top face of back rim (y=4), left rim (x=4), right rim (x=27), front rim (y=14)
    for x in range(4, 28):
        cv.px(x, 4, bl[5] if x < 11 else (bl[4] if x < 21 else bl[3]))
        cv.px(x, 14, bl[5] if x < 12 else (bl[4] if x < 22 else bl[3]))
    for y in range(4, 15):
        cv.px(4, y, bl[5] if y < 10 else bl[4])
        cv.px(27, y, bl[3] if y < 10 else bl[2])

    # Corner post caps (2x2 accented corners on top rim)
    for cx, cy, hi, mid in [
        (4, 4, bl[5], bl[4]),
        (26, 4, bl[4], bl[3]),
        (4, 13, bl[5], bl[4]),
        (26, 13, bl[4], bl[2]),
    ]:
        cv.rect(cx, cy, cx + 1, cy + 1, mid)
        cv.px(cx, cy, hi)

    # Crisp dark separation crease along outer front edge of rim (y=15 corners)
    cv.px(4, 15, bl[1])
    cv.px(5, 15, bl[1])
    cv.px(26, 15, bl[0])
    cv.px(27, 15, bl[0])

    # 4. Interior split into two triangles (x=5..26, y=5..13)
    # Diagonal line from bottom-left (5, 13) to top-right (26, 5)
    def diag_y(x: int) -> float:
        return 13.0 - (x - 5) * (8.0 / 21.0)

    # Base fill for upper-left triangle (copper bulb bed) and lower-right triangle (clear water)
    for y in range(5, 14):
        for x in range(5, 27):
            dy = diag_y(x)
            if y <= dy:
                # Dark hollow bed & inner back blue wall glimpse
                if y == 5:
                    cv.px(x, y, bl[2] if x < 14 else bl[1])
                elif x == 5:
                    cv.px(x, y, bl[2])
                else:
                    cv.px(x, y, orng[0])
            else:
                # Clear water with depth gradient & submerged blue tub wall along right/bottom
                depth = (x - 10) * 0.25 + (13 - y) * 0.45
                if x == 26:
                    cv.px(x, y, gl[2])
                elif y == 13 and x > 18:
                    cv.px(x, y, gl[3])
                elif depth > 4.2:
                    cv.px(x, y, gl[2])
                elif depth > 2.6:
                    cv.px(x, y, gl[3])
                elif depth > 1.2:
                    cv.px(x, y, gl[4])
                else:
                    cv.px(x, y, gl[5])

    # Pack copper-colored bulbs into upper-left triangle
    def bulb_clip(x: int, y: int) -> bool:
        if x < 5 or x > 25 or y < 4 or y > 13:
            return False
        if y == 4 and not (7 <= x <= 19):
            return False
        return y <= int(round(diag_y(x))) - 1

    bulbs = [
        (7, 6, 2, 2),
        (11, 6, 2, 2),
        (15, 6, 2, 2),
        (19, 6, 2, 1),
        (7, 10, 2, 2),
        (11, 9, 2, 2),
        (15, 8, 2, 1),
    ]
    for bx, by, brx, bry in bulbs:
        draw_copper_bulb(cv, bx, by, brx, bry, bulb_clip)

    # 5. Diagonal wooden dividing plank (slotted from bottom-left (4,13) to top-right (27,5))
    for x in range(4, 28):
        py = int(round(diag_y(x)))
        # Upper-left dark wood outline against copper bulbs
        if 5 <= x <= 26 and 5 <= py - 1 <= 13:
            cv.px(x, py - 1, wd[0] if x > 16 else wd[1])
        # Plank top plane (cedar woodgrain)
        if 4 <= py <= 13:
            grain = cd[4] if (x % 5 == 0) else (cd[6] if x < 13 else cd[5])
            cv.px(x, py, grain)
        # Front-right vertical plank face descending into the clear water
        if 5 <= x <= 26 and 5 <= py + 1 <= 13:
            cv.px(x, py + 1, wd[3] if x < 16 else wd[2])
        # Submerged plank refraction & bright water meniscus just below plank
        if 6 <= x <= 25 and 6 <= py + 2 <= 13:
            cv.px(x, py + 2, gl[5] if (x % 4 != 0) else gl[6])
        if 8 <= x <= 25 and 7 <= py + 3 <= 13 and (x % 3 == 1):
            cv.px(x, py + 3, tl[2])

    # Crisp plank end caps slotted into rim corners
    cv.px(4, 12, wd[0])
    cv.px(4, 13, cd[4])
    cv.px(27, 4, wd[0])
    cv.px(27, 5, cd[4])

    # Sparkling clear water surface ripples in lower-right triangle
    cv.hline(19, 22, 10, gl[6])
    cv.px(20, 10, cw[5])
    cv.hline(14, 17, 12, gl[6])
    cv.px(15, 12, cw[5])
    cv.hline(22, 24, 12, gl[5])
    cv.px(23, 8, gl[5])
    cv.px(24, 8, gl[6])

    return cv.img


def draw_sprouting_potato(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    sprout_dx: int,
    sprout_top_y: int,
) -> None:
    so = PAL["soil"]
    ea = PAL["earth"]
    cr = PAL["cream"]
    pk = PAL["pink"]
    fo = PAL["foliage"]

    # Chunky potato tuber body inside hopper
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            x = cx + dx
            y = cy + dy
            if y > 11 or x < 15 or x > 35:
                continue
            nx = dx / (rx + 0.35)
            ny = dy / (ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 > 1.05:
                continue
            if d2 > 0.72:
                col = so[0] if (dx >= 1 or dy >= 1) else so[1]
            else:
                lit = -dx * 0.65 - dy * 0.75
                if lit >= 0.75:
                    col = cr[4]
                elif lit >= 0.3:
                    col = cr[3]
                elif lit >= -0.2:
                    col = ea[5]
                elif lit >= -0.65:
                    col = ea[3]
                else:
                    col = ea[1]
            cv.px(x, y, col)

    # Tuber eye dimples
    cv.px(cx + 1, cy + 1, so[1])
    if rx >= 3:
        cv.px(cx - 1, cy + 1, ea[2])

    # Sprout emerging from top of seed potato
    sx = cx + sprout_dx
    by = cy - ry + 1
    cv.px(sx, by, pk[4])  # pinkish-cream potato sprout bud

    # Shoot stem & crisp green sprout leaflets
    for y in range(sprout_top_y + 1, by):
        cv.px(sx, y, fo[5])
        if cv.get(sx + 1, y) == TRANSPARENT:
            cv.px(sx + 1, y, fo[1])
        if cv.get(sx - 1, y) == TRANSPARENT and y == by - 1:
            cv.px(sx - 1, y, fo[1])

    # Left leaflet
    cv.px(sx - 1, sprout_top_y + 1, fo[6])
    cv.px(sx - 2, sprout_top_y + 1, fo[4])
    cv.px(sx - 2, sprout_top_y + 2, fo[1])
    cv.px(sx - 1, sprout_top_y, fo[1])

    # Right upper leaflet
    cv.px(sx, sprout_top_y, fo[6])
    cv.px(sx + 1, sprout_top_y, fo[5])
    cv.px(sx + 2, sprout_top_y + 1, fo[4])
    cv.px(sx + 1, sprout_top_y - 1, fo[0])
    cv.px(sx, sprout_top_y - 1, fo[0])
    cv.px(sx + 2, sprout_top_y, fo[1])


def draw_rhubarb_seed_cart() -> Image.Image:
    cv = Canvas(48, 32)
    yl = PAL["yellow"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    so = PAL["soil"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadows on ground (y=29..30)
    # Rear leg shadow
    cv.hline(11, 15, 29, asp[0])
    cv.px(10, 29, asp[1])
    cv.px(16, 29, asp[1])
    # Wooden wheel shadow
    cv.hline(18, 28, 29, asp[1])
    cv.hline(19, 27, 30, asp[0])
    cv.px(18, 30, asp[1])
    cv.px(28, 30, asp[1])
    # Low iron planting shoe shadow beneath front
    cv.hline(34, 44, 29, asp[1])
    cv.hline(34, 43, 30, asp[0])
    cv.px(33, 30, asp[1])
    cv.px(44, 30, asp[1])

    # 2. Far push handle & far frame beam (3/4 upper-back plane)
    for x in range(3, 14):
        hy = 7 + (x - 3) // 5
        if x <= 6:
            # Far darkwood grip
            cv.px(x, hy - 1, dw[0])
            cv.px(x, hy, dw[3] if x < 5 else dw[2])
            cv.px(x, hy + 1, dw[0])
        else:
            cv.px(x, hy - 1, wd[0])
            cv.px(x, hy, wd[4])
            cv.px(x, hy + 1, wd[2])
            cv.px(x, hy + 2, wd[0])
    cv.px(2, 7, dw[0])

    # Cross-brace between far handle and near handle (shows 3/4 horizontal plane)
    for step in range(6):
        bx = 9 - step // 3
        by = 9 + step
        cv.px(bx - 1, by, wd[0])
        cv.px(bx, by, wd[4])
        cv.px(bx + 1, by, wd[2])
        cv.px(bx + 2, by, wd[0])

    # Rear wooden support stand / leg (x=11..15, y=17..28)
    for y in range(17, 29):
        lx = 14 - (y - 17) // 5
        cv.px(lx - 1, y, wd[0])
        cv.px(lx, y, wd[4] if y < 23 else wd[3])
        cv.px(lx + 1, y, wd[2])
        cv.px(lx + 2, y, wd[0])
    cv.hline(11, 14, 28, st[0])
    cv.px(12, 28, st[2])

    # 3. Narrow wooden wheel directly beneath hopper (center=(23,24), diameter 11px)
    wcx, wcy = 23, 24
    # Narrow 1px 3D left tire tread edge
    for dy in range(-3, 4):
        tx = wcx - 5 if abs(dy) >= 2 else wcx - 6
        cv.px(tx, wcy + dy, wd[0])
        if abs(dy) <= 1:
            cv.px(wcx - 5, wcy + dy, wd[2])

    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            x, y = wcx + dx, wcy + dy
            if d2 > 28:
                continue
            if d2 >= 20:
                cv.px(x, y, wd[0])
            elif d2 >= 11:
                s = dx + dy
                if s <= -2:
                    cv.px(x, y, cd[5])
                elif s <= 1:
                    cv.px(x, y, wd[5])
                elif s <= 3:
                    cv.px(x, y, wd[3])
                else:
                    cv.px(x, y, wd[2])
            else:
                # Spokes and steel hub; open wheel spaces stay transparent (or dark under hopper)
                if d2 <= 1:
                    if dx == 0 and dy == 0:
                        cv.px(x, y, st[5])
                    elif dx + dy < 0:
                        cv.px(x, y, st[3])
                    else:
                        cv.px(x, y, st[0])
                elif dx == 0 or dy == 0:
                    cv.px(x, y, wd[4] if (dx + dy <= 0) else wd[2])
                elif abs(dx) == 2 and abs(dy) == 2:
                    cv.px(x, y, wd[3] if (dx + dy <= 0) else wd[1])
                elif dy <= -2:
                    # Shadow directly under hopper floor
                    cv.px(x, y, dw[0])

    # Axle fork strut from hopper frame down to wheel hub
    for y in range(19, 24):
        cv.px(22, y, st[0])
        cv.px(23, y, st[3] if y < 22 else st[4])
        cv.px(24, y, st[1])
        cv.px(25, y, st[0])

    # 4. Front frame nose beams & low iron planting shoe beneath the front (x=31..45)
    # Far front wooden nose rail
    cv.hline(37, 41, 9, wd[0])
    cv.hline(37, 41, 10, wd[3])
    cv.hline(37, 41, 11, wd[0])
    # Near front wooden nose rail & steel nose bracket
    cv.hline(36, 41, 15, wd[0])
    cv.hline(36, 41, 16, wd[5])
    cv.hline(36, 41, 17, wd[3])
    cv.hline(36, 41, 18, wd[0])
    # Steel front crossbar connecting far & near rails (3/4 plane)
    for step in range(6):
        nx = 41
        ny = 10 + step
        cv.px(nx - 1, ny, st[2])
        cv.px(nx, ny, st[4])
        cv.px(nx + 1, ny, st[0])

    # Hopper bottom seed-drop chute & forged iron vertical shank (x=31..38, y=19..25)
    for y in range(20, 26):
        # Angled seed chute tube
        cx_tube = 31 + (y - 20) // 2
        cv.px(cx_tube, y, st[0])
        cv.px(cx_tube + 1, y, st[2])
        cv.px(cx_tube + 2, y, st[1])
        cv.px(cx_tube + 3, y, st[0])
    # Sturdy front iron shank holding the planting shoe
    for y in range(18, 26):
        cv.px(36, y, st[0])
        cv.px(37, y, st[4] if y < 23 else st[3])
        cv.px(38, y, st[2])
        cv.px(39, y, st[0])

    # Low iron planting shoe (furrow-opener runner at x=33..45, y=24..29)
    # Top 3/4 furrow wings & dark inner seed channel
    cv.hline(34, 41, 24, st[0])
    cv.hline(35, 41, 25, st[3])  # far wing rim
    cv.hline(35, 40, 26, st[1])  # hollow inner furrow trough
    # Upturned pointed iron prow at front-right (x=42..45, y=24..28)
    cv.px(42, 25, st[0])
    cv.px(43, 25, st[0])
    cv.px(44, 24, st[0])
    cv.px(45, 24, st[0])
    cv.px(45, 25, st[5])
    cv.px(44, 25, st[6])
    cv.px(43, 26, st[5])
    cv.px(42, 26, st[5])
    cv.px(45, 26, st[0])
    cv.px(44, 26, st[3])
    cv.px(44, 27, st[0])
    cv.px(43, 27, st[2])
    cv.px(43, 28, st[0])
    cv.px(42, 27, st[3])
    cv.px(42, 28, st[1])
    cv.px(42, 29, st[0])
    # Near upper bevel & forged steel flank of planting shoe (x=33..41, y=26..29)
    cv.px(33, 26, st[0])
    cv.px(33, 27, st[0])
    cv.px(33, 28, st[0])
    cv.px(34, 26, st[4])
    for x in range(35, 42):
        cv.px(x, 27, st[6] if 37 <= x <= 40 else st[5])  # bright metallic upper bevel
        cv.px(x, 28, st[3] if x < 39 else st[2])  # lower forged iron side
        cv.px(x, 29, st[0])  # bottom runner outline
    cv.px(34, 27, st[3])
    cv.px(34, 28, st[1])
    cv.px(34, 29, st[0])

    # 5. Near wooden push handle & front frame beam (x=2..36, y=12..19)
    for x in range(2, 14):
        hy = 13 + (x - 2) // 4
        if x <= 5:
            cv.px(x, hy - 1, dw[0])
            cv.px(x, hy, dw[5] if x < 4 else dw[4])
            cv.px(x, hy + 1, dw[2])
            cv.px(x, hy + 2, dw[0])
        else:
            cv.px(x, hy - 1, wd[0])
            cv.px(x, hy, wd[6] if x < 10 else wd[5])
            cv.px(x, hy + 1, wd[3])
            cv.px(x, hy + 2, wd[0])
    cv.px(1, 13, dw[0])
    cv.px(1, 14, dw[0])

    # Under-hopper wooden frame beam (y=19..20)
    cv.hline(14, 35, 19, wd[4])
    cv.hline(14, 35, 20, wd[0])

    # 6. Open ochre hopper (top plane y=3..12, front tapered wall y=13..19, x=13..37)
    # Tapered front wall of ochre hopper (y=13..19)
    for y in range(13, 20):
        inset = (y - 13) // 2
        lx = 13 + inset
        rx = 37 - (y - 13) // 3
        cv.px(lx, y, yl[0])
        cv.px(rx, y, yl[0])
        for x in range(lx + 1, rx):
            if y == 13:
                cv.px(x, y, yl[0])
            elif y == 14:
                cv.px(x, y, yl[1])  # sharp rim overhang shadow
            elif y == 19:
                cv.px(x, y, yl[0])
            elif x in (21, 29):
                cv.px(x, y, yl[1])  # hopper vertical panel seam
            elif x < 21:
                cv.px(x, y, yl[4] if (y == 15 and x < 19) else yl[3])
            elif x < 29:
                cv.px(x, y, yl[3] if y < 18 else yl[2])
            else:
                cv.px(x, y, yl[2] if y < 17 else yl[1])

    # Steel corner bolts on hopper front wall
    cv.px(16, 17, st[5])
    cv.px(34, 17, st[4])

    # Top plane rim of open ochre hopper (x=13..37, y=3..12)
    cv.hline(14, 36, 3, yl[0])
    cv.vline(13, 4, 12, yl[0])
    cv.vline(37, 4, 12, yl[0])
    for x in range(14, 37):
        cv.px(x, 4, yl[5] if x < 20 else (yl[4] if x < 30 else yl[3]))
        cv.px(x, 12, yl[5] if x < 21 else (yl[4] if x < 30 else yl[3]))
    for y in range(4, 13):
        cv.px(14, y, yl[5] if y < 9 else yl[4])
        cv.px(36, y, yl[3] if y < 9 else yl[2])

    # Dark open hopper interior (x=15..35, y=5..11)
    cv.hline(15, 35, 5, yl[1])  # inner back ochre wall lip
    cv.vline(15, 5, 11, yl[2])  # inner left ochre wall lip
    cv.rect(16, 6, 35, 11, so[0])
    cv.hline(16, 35, 6, dw[0])

    # 7. Three sprouting seed potatoes inside the open ochre hopper
    draw_sprouting_potato(cv, cx=18, cy=9, rx=2, ry=2, sprout_dx=0, sprout_top_y=2)
    draw_sprouting_potato(cv, cx=25, cy=8, rx=3, ry=3, sprout_dx=0, sprout_top_y=1)
    draw_sprouting_potato(cv, cx=32, cy=9, rx=2, ry=2, sprout_dx=0, sprout_top_y=2)

    # Re-affirm crisp near front rim of hopper in front of potato bottoms (y=12..13)
    for x in range(14, 37):
        cv.px(x, 12, yl[5] if x < 21 else (yl[4] if x < 30 else yl[3]))
    cv.hline(13, 37, 13, yl[0])

    return cv.img


def draw_cantaloupe_topiary() -> Image.Image:
    cv = Canvas(32, 32)
    fo = PAL["foliage"]
    lw = PAL["lawn"]
    wd = PAL["wood"]
    so = PAL["soil"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow & subtle woody shrub root collar (y=28..30)
    cv.hline(6, 25, 29, asp[0])
    cv.px(5, 29, asp[1])
    cv.px(26, 29, asp[1])
    cv.hline(8, 23, 30, asp[0])
    cv.px(7, 30, asp[1])
    cv.px(24, 30, asp[1])
    # Woody stem collar peek at bottom center
    cv.hline(14, 17, 29, wd[1])
    cv.px(15, 29, wd[2])
    cv.px(13, 29, so[1])
    cv.px(18, 29, so[0])

    # 2. Low clipped boxwood basket body:
    #    - Flat clipped top plane: y=13..20
    #    - Overhanging basket rim collar & tapered woven-clipped front bowl: y=21..28
    row_spans = {
        13: (8, 23),
        14: (5, 26),
        15: (4, 27),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }

    # Fill basket front bowl (y=21..28)
    for y in range(21, 29):
        x1, x2 = row_spans[y]
        for x in range(x1, x2 + 1):
            # Foliage dark outline on outer edges & bottom
            if x == x1 or x == x2 or y == 28:
                cv.px(x, y, fo[0])
                continue
            if y == 27 and (x <= x1 + 1 or x >= x2 - 1):
                cv.px(x, y, fo[0])
                continue
            # Rim overhang crease right under the clipped basket lip (y=21..22)
            if y == 21:
                cv.px(x, y, fo[1] if x < 20 else fo[0])
                continue
            if y == 22 and 7 <= x <= 24:
                cv.px(x, y, fo[2] if x < 14 else fo[1])
                continue

            # Clipped basket-weave leaf cluster texture with top-left lighting
            weave = ((x + y) % 4 == 0) or ((x - y) % 5 == 0)
            if x < 11:
                c = fo[5] if (weave and y <= 24 and x <= 9) else (fo[4] if y < 26 else fo[3])
            elif x < 17:
                c = lw[4] if (weave and y <= 25) else (fo[3] if y < 26 else fo[2])
            elif x < 22:
                c = fo[3] if (weave and y <= 24) else (fo[2] if y < 26 else fo[1])
            else:
                c = fo[2] if (weave and y == 23) else fo[1]
            cv.px(x, y, c)

    # Organic 1px clipped leaf serrations on outer basket flanks
    cv.px(4, 23, fo[0])
    cv.px(27, 23, fo[0])
    cv.px(5, 26, fo[0])
    cv.px(26, 25, fo[0])

    # Fill flat sheared top plane of basket (y=13..20)
    for y in range(13, 21):
        x1, x2 = row_spans[y]
        for x in range(x1, x2 + 1):
            # Back & outer side outline of flat top
            if y == 13 or x == x1 or x == x2:
                cv.px(x, y, fo[0])
                continue
            if y == 14 and (x <= x1 + 2 or x >= x2 - 2):
                cv.px(x, y, fo[0] if x >= x2 - 1 else fo[1])
                continue

            # Crisp sunlit front clipped rim of the flat top (y=19..20)
            if y == 20:
                if x <= x1 + 1 or x >= x2 - 1:
                    cv.px(x, y, fo[2] if x < 16 else fo[1])
                else:
                    cv.px(x, y, fo[6] if x < 15 else (fo[5] if x < 22 else fo[4]))
                continue
            if y == 19 and 6 <= x <= 25:
                cv.px(x, y, fo[5] if x < 18 else fo[4])
                continue

            # Level sheared boxwood surface across y=14..18
            if x < 14:
                c = fo[5]
            elif x < 21:
                c = lw[4]
            else:
                c = fo[4]
            # Small leaf tufts & dimples on flat top
            if (x * 3 + y * 5) % 11 == 0 and x < 19:
                c = fo[6]
            elif (x * 7 + y * 3) % 13 == 0:
                c = fo[3]
            cv.px(x, y, c)

    # Extra sunlit leaf highlights along front-left flat top rim
    cv.px(8, 18, fo[6])
    cv.px(9, 18, fo[6])
    cv.px(13, 17, fo[6])
    cv.px(11, 15, fo[6])

    # 3. Broad leafy handle loop rising above the flat top (y=2..17)
    #    Arch outer bounds & clear central opening (x=10..21, y=7..12)
    arch_top = {
        2: [(11, 20)],
        3: [(8, 23)],
        4: [(7, 24)],
        5: [(6, 25)],
        6: [(5, 26)],
        7: [(5, 11), (20, 26)],
        8: [(5, 10), (21, 26)],
        9: [(5, 9), (22, 26)],
        10: [(5, 9), (22, 26)],
        11: [(5, 9), (22, 26)],
        12: [(5, 9), (22, 26)],
        13: [(5, 9), (22, 26)],
        14: [(5, 9), (22, 26)],
        15: [(5, 9), (22, 26)],
        16: [(5, 9), (22, 26)],
    }

    for y, segs in arch_top.items():
        for sx1, sx2 in segs:
            for x in range(sx1, sx2 + 1):
                # Outer & inner silhouette outlines of the handle loop
                is_left_edge = (x == sx1)
                is_right_edge = (x == sx2)
                is_top_outline = (
                    (y == 2)
                    or (y == 3 and (x <= 10 or x >= 21))
                    or (y == 4 and (x == 7 or x == 24))
                    or (y == 5 and (x == 6 or x == 25))
                    or (y == 6 and (x == 5 or x == 26))
                )
                is_under_arch_outline = (
                    (y == 6 and 12 <= x <= 19)
                    or (y == 7 and (x == 11 or x == 20))
                    or (y == 8 and (x == 10 or x == 21))
                )

                if y <= 14 and (is_left_edge or is_right_edge or is_top_outline or is_under_arch_outline):
                    cv.px(x, y, fo[0])
                    continue

                # Where pillars root into the flat top (y=15..16)
                if y >= 15:
                    if x == 5 or x == 26:
                        cv.px(x, y, fo[1] if y == 15 else fo[2])
                    elif sx1 == 5:
                        # Left handle base blending into flat top
                        cv.px(x, y, fo[5] if x <= 7 else (fo[3] if x == 8 else fo[2]))
                    else:
                        # Right handle base blending into flat top
                        cv.px(x, y, fo[3] if x <= 23 else (fo[2] if x == 24 else fo[1]))
                    continue

                # 3D top-left lighting on the broad leafy loop
                if y <= 4:
                    # Sunlit upper plane of loop crest
                    if x < 16:
                        c = fo[6] if (y == 3 or (x % 3 == 0)) else fo[5]
                    elif x < 21:
                        c = fo[5]
                    else:
                        c = fo[4]
                elif y == 5:
                    # Front/underside curve across top arch
                    if x < 10:
                        c = fo[5]
                    elif x < 18:
                        c = fo[3] if (x % 2 == 0) else fo[4]
                    else:
                        c = fo[2]
                elif y == 6:
                    c = fo[5] if x <= 8 else (fo[3] if x <= 11 else (fo[3] if x <= 23 else fo[2]))
                else:
                    # Vertical broad leafy columns (y=7..14)
                    if sx1 == 5:
                        # Left pillar: bright top-left highlight on x=6..7, inner shade on x=8
                        if x == 6:
                            c = fo[6] if (y <= 11 and y % 2 == 1) else fo[5]
                        elif x == 7:
                            c = fo[5] if y <= 12 else fo[4]
                        else:
                            c = fo[3] if y <= 10 else fo[2]
                    else:
                        # Right pillar: inner left edge catches top-left light (x=23), outer right shaded (x=25)
                        if x == 23:
                            c = fo[4] if y <= 12 else fo[3]
                        elif x == 24:
                            c = fo[3] if y <= 10 else fo[2]
                        else:
                            c = fo[2] if y <= 9 else fo[1]
                cv.px(x, y, c)

    # Organic leafy crown tufts on handle loop & cast shadow on flat top beside handle bases
    cv.px(13, 1, fo[0])
    cv.px(14, 1, fo[0])
    cv.px(13, 2, fo[5])
    cv.px(14, 2, fo[6])
    cv.px(4, 10, fo[0])
    cv.px(27, 10, fo[0])

    # Cast shadow from handle pillars onto flat top plane
    cv.px(10, 16, fo[2])
    cv.px(10, 17, fo[3])
    cv.px(11, 17, fo[3])
    cv.hline(23, 26, 17, fo[2])
    cv.px(25, 17, fo[1])

    # Guarantee crystal-clear transparent opening under the handle (y=7..12)
    for x in range(12, 20):
        cv.px(x, 7, TRANSPARENT)
    for x in range(11, 21):
        cv.px(x, 8, TRANSPARENT)
    for y in range(9, 13):
        for x in range(10, 22):
            cv.px(x, y, TRANSPARENT)

    return cv.img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-split-watering-trough", (32, 32), draw_split_watering_trough()),
        ("fa-garden-rhubarb-seed-cart", (48, 32), draw_rhubarb_seed_cart()),
        ("fa-garden-cantaloupe-topiary", (32, 32), draw_cantaloupe_topiary()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()