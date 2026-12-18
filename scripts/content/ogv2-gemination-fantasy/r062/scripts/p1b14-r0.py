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
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_mask(self, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
        pts: set[tuple[int, int]] = set()
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    pts.add((x, y))
        return pts

    def poly_mask(self, vertices: list[tuple[float, float]]) -> set[tuple[int, int]]:
        mask_img = Image.new("L", (self.w, self.h), 0)
        d = ImageDraw.Draw(mask_img)
        ipts = [(int(round(x)), int(round(y))) for x, y in vertices]
        d.polygon(ipts, fill=255, outline=255)
        mp = mask_img.load()
        pts: set[tuple[int, int]] = set()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y] > 0:
                    pts.add((x, y))
        return pts

    def render_mask(
        self,
        mask: set[tuple[int, int]],
        shade_fn,
        outline_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        for x, y in mask:
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_edge and outline_col is not None:
                self.px(x, y, outline_col)
            else:
                self.px(x, y, shade_fn(x, y, is_edge))


def draw_rosette_lamp() -> Image.Image:
    """fa-temple-rosette-lamp: 32x32 shallow red ceramic rose on 3 leaf feet with golden flame."""
    c = Canvas(32, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    fol = PAL["foliage"]
    red = PAL["red"]
    maple = PAL["maple"]
    aka = PAL["aka"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    dwood = PAL["darkwood"]

    # 1. Soft opaque contact shadows under bowl and three leaf feet
    sh_outer = (
        c.ellipse_mask(15.5, 25.2, 10.8, 3.8)
        | c.ellipse_mask(4.2, 20.8, 3.2, 1.5)
        | c.ellipse_mask(27.2, 20.8, 3.2, 1.5)
        | c.ellipse_mask(15.5, 29.0, 4.0, 1.6)
    )
    sh_inner = (
        c.ellipse_mask(15.5, 25.0, 8.8, 3.0)
        | c.ellipse_mask(4.5, 20.6, 2.2, 1.0)
        | c.ellipse_mask(26.8, 20.6, 2.2, 1.0)
        | c.ellipse_mask(15.5, 28.8, 2.8, 1.1)
    )
    for x, y in sh_outer:
        c.px(x, y, pave[0])
    for x, y in sh_inner:
        c.px(x, y, ink[0])

    # 2. Back-left and back-right sculpted green leaf feet (120-deg tripod with front foot)
    left_leaf = c.poly_mask([(9, 16), (5, 16), (2, 18), (1, 20), (4, 21), (9, 20)])
    c.render_mask(
        left_leaf,
        lambda x, y, _: fol[5] if y <= 18 else (fol[4] if x <= 5 else fol[3]),
        fol[0],
    )
    c.line(3, 19, 7, 18, fol[6])
    c.px(2, 19, fol[5])

    right_leaf = c.poly_mask([(22, 16), (26, 16), (29, 18), (30, 20), (27, 21), (22, 20)])
    c.render_mask(
        right_leaf,
        lambda x, y, _: fol[4] if y <= 18 else (fol[2] if x >= 26 else fol[3]),
        fol[0],
    )
    c.line(24, 18, 28, 19, fol[5])

    # 3. Back ring of overlapping ceramic rose petals
    back_center = c.ellipse_mask(15.5, 11.5, 5.2, 3.2)
    c.render_mask(
        back_center,
        lambda x, y, _: aka[5] if y <= 10 else (red[3] if x <= 15 else red[2]),
        maple[0],
    )

    back_left = c.ellipse_mask(10.2, 12.6, 5.4, 3.5)
    c.render_mask(
        back_left,
        lambda x, y, _: aka[6] if (y <= 10 and x <= 11) else (red[4] if y <= 11 else red[2]),
        maple[0],
    )
    c.hline(8, 11, 10, red[5])
    c.px(9, 10, aka[6])

    back_right = c.ellipse_mask(20.8, 12.6, 5.4, 3.5)
    c.render_mask(
        back_right,
        lambda x, y, _: red[4] if y <= 10 else (red[2] if x <= 21 else maple[2]),
        maple[0],
    )
    c.hline(19, 22, 10, red[4])

    # 4. Side outer petals forming the wide 3/4 shallow rose bowl
    side_left = c.poly_mask([(8, 12), (4, 13), (3, 16), (4, 20), (8, 22), (13, 20), (12, 15)])
    c.render_mask(
        side_left,
        lambda x, y, _: (
            aka[6]
            if (x <= 6 and y <= 15)
            else (red[5] if y <= 15 else (red[4] if x <= 8 and y <= 19 else red[3]))
        ),
        maple[0],
    )
    c.px(5, 14, aka[7])
    c.px(5, 15, aka[6])

    side_right = c.poly_mask([(23, 12), (27, 13), (28, 16), (27, 20), (23, 22), (18, 20), (19, 15)])
    c.render_mask(
        side_right,
        lambda x, y, _: (
            red[4]
            if y <= 14
            else (red[3] if x <= 23 and y <= 18 else (maple[3] if y <= 19 else maple[2]))
        ),
        maple[0],
    )
    c.px(25, 14, red[5])

    # 5. Inner cupping petals surrounding the oil reservoir
    inner_cup = c.ellipse_mask(15.5, 16.0, 8.6, 4.6)
    c.render_mask(
        inner_cup,
        lambda x, y, _: (
            red[4] if y <= 14 else (red[3] if x < 16 else maple[3])
        ),
        red[0],
    )
    # Subtle inner petal overlap creases
    c.line(9, 14, 12, 13, red[1])
    c.line(22, 14, 19, 13, maple[1])
    c.hline(12, 19, 12, red[4])

    # 6. Golden oil pooled inside the overlapping inner petals
    oil_pool = c.ellipse_mask(15.5, 16.3, 6.4, 3.0)
    for x, y in oil_pool:
        dx = abs(x - 15.5)
        dy = abs(y - 16.2)
        dist = math.hypot(dx / 6.4, dy / 3.0)
        if y == 14 and dist > 0.72:
            c.px(x, y, org[1])
        elif dist > 0.80:
            c.px(x, y, org[2])
        elif dist > 0.50:
            c.px(x, y, org[3] if x > 15 else yel[2])
        elif dist > 0.25:
            c.px(x, y, org[4] if y >= 17 else yel[3])
        else:
            c.px(x, y, yel[4])
    # Oil meniscus highlight
    c.px(11, 16, yel[5])
    c.px(12, 15, yel[4])
    c.px(19, 17, org[4])

    # 7. Front overlapping petals (layered left, right, and center-front for 3/4 depth)
    front_left = c.poly_mask([(5, 18), (9, 17), (15, 19), (15, 24), (10, 24), (6, 22)])
    c.render_mask(
        front_left,
        lambda x, y, _: (
            red[5]
            if y == 18
            else (red[4] if (y <= 20 and x <= 11) else (red[3] if y <= 22 else red[2]))
        ),
        maple[0],
    )
    c.hline(7, 11, 18, aka[6])
    c.px(12, 19, red[5])

    front_right = c.poly_mask([(26, 18), (22, 17), (16, 19), (16, 24), (21, 24), (25, 22)])
    c.render_mask(
        front_right,
        lambda x, y, _: (
            red[4]
            if y == 18
            else (red[3] if (y <= 20 and x <= 20) else (maple[3] if y <= 22 else maple[1]))
        ),
        maple[0],
    )
    c.hline(20, 24, 18, red[4])
    c.px(19, 19, red[4])

    # Front-center leaf foot (drawn just behind the lowest central petal lip, protruding forward)
    front_leaf = c.poly_mask([(13, 24), (18, 24), (19, 27), (16, 30), (15, 30), (12, 27)])
    c.render_mask(
        front_leaf,
        lambda x, y, _: fol[5] if x <= 15 and y <= 28 else (fol[4] if x <= 16 else fol[2]),
        fol[0],
    )
    c.vline(15, 26, 28, fol[6])
    c.hline(13, 18, 25, fol[1])

    # Center lower rose petal overlapping both front-left and front-right petals
    front_center = c.poly_mask([(10, 20), (13, 19), (18, 19), (21, 20), (20, 24), (17, 25), (14, 25), (11, 24)])
    c.render_mask(
        front_center,
        lambda x, y, _: (
            red[5]
            if y == 20 and x <= 16
            else (
                red[4]
                if y <= 21 and x <= 17
                else (red[3] if x <= 16 and y <= 23 else (maple[3] if y <= 23 else maple[2]))
            )
        ),
        maple[0],
    )
    c.hline(13, 16, 19, aka[6])
    c.hline(17, 18, 19, red[5])
    c.px(12, 20, aka[6])

    # 8. Wick and single rising golden flame
    c.px(15, 16, dwood[0])
    c.px(16, 16, dwood[1])
    c.px(15, 15, dwood[0])

    # Flame layered pixel structure (outlined with dark orange/red ramp shades where against background)
    flame_rows = {
        2: (15, 15),
        3: (15, 16),
        4: (14, 16),
        5: (14, 17),
        6: (13, 17),
        7: (13, 18),
        8: (13, 18),
        9: (12, 18),
        10: (12, 19),
        11: (12, 19),
        12: (13, 18),
        13: (13, 18),
        14: (14, 17),
    }
    for y, (x1, x2) in flame_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (x == x1 or x == x2 or y == 2 or (y == 3 and x == 16))
            if is_border:
                c.px(x, y, org[1] if y >= 9 else org[0])
            else:
                c.px(x, y, org[4])

    # Bright golden and white-gold inner flame core
    for y in range(4, 14):
        if y <= 5:
            c.px(15, y, yel[4])
        elif y <= 8:
            c.hline(14, 16, y, yel[4])
            c.px(15, y, yel[5])
        elif y <= 12:
            c.hline(14, 17, y, yel[4])
            c.hline(15, 16, y, yel[5])
            if 10 <= y <= 12:
                c.px(15, y, crm[6])
                if y == 11:
                    c.px(16, y, crm[6])
        else:
            c.hline(15, 16, y, yel[5])

    # Warm flame glow reflected onto back petal rim
    c.px(11, 12, aka[5])
    c.px(20, 12, red[4])

    return c.img


def draw_waterfall_shell() -> Image.Image:
    """fa-temple-waterfall-shell: 32x48 upright white scallop shell behind low blue basin with spilling notch."""
    c = Canvas(32, 48)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wht = PAL["white"]
    cwht = PAL["coolwhite"]
    crm = PAL["cream"]
    stn = PAL["stone"]
    blu = PAL["blue"]
    til = PAL["tile"]
    gls = PAL["glass"]

    # 1. Ground contact shadow under the low blue basin
    for x, y in c.ellipse_mask(15.5, 43.2, 11.8, 3.2):
        c.px(x, y, pave[0])
    for x, y in c.ellipse_mask(15.5, 43.0, 9.8, 2.4):
        c.px(x, y, ink[0])

    # 2. Upright white scallop shell standing behind the basin (y=2..25, x=4..27)
    # Scallop hinge ears/pedestal at base of shell
    ears = c.poly_mask([(8, 19), (23, 19), (24, 24), (7, 24)])
    c.render_mask(
        ears,
        lambda x, y, _: wht[4] if x < 15 else wht[2],
        wht[0],
    )

    # Radial fluted scallop fan with 6 lobes (3 left, 3 right) and a central U-notch at top
    lobe_angles = [-1.22, -0.82, -0.42, 0.42, 0.82, 1.22]  # radians from straight up (0)
    hx, hy = 15.5, 22.0

    def shell_outer_r(ang: float) -> float:
        # Base fan envelope + scallop lobe modulation + deep central notch near ang == 0
        best_lobe = max(math.cos((ang - la) * 4.2) for la in lobe_angles)
        r = 17.6 + 1.4 * max(0.0, best_lobe)
        # Carve unmistakable central notch at top center (|ang| < 0.20)
        if abs(ang) < 0.19:
            notch_depth = 4.2 * math.cos((ang / 0.19) * (math.pi / 2.0))
            r -= notch_depth
        return r

    # 3/4 top-plane thickness of the upright scallop shell (shifted up by 2px behind front rim)
    shell_top_mask: set[tuple[int, int]] = set()
    shell_face_mask: set[tuple[int, int]] = set()
    for y in range(2, 25):
        for x in range(4, 28):
            # Front concave face check
            dx = (x - hx) * 1.38
            dy = hy - y
            if dy >= 0:
                ang = math.atan2(dx, max(0.5, dy))
                dist = math.hypot(dx, dy)
                if abs(ang) <= 1.38 and dist <= shell_outer_r(ang):
                    shell_face_mask.add((x, y))

            # Top thickness ridge (shifted y+2 -> dy_top = hy - (y + 2.2))
            dy_t = (hy - 2.2) - y
            if dy_t >= 0:
                ang_t = math.atan2(dx, max(0.5, dy_t))
                dist_t = math.hypot(dx, dy_t)
                if abs(ang_t) <= 1.38 and dist_t <= shell_outer_r(ang_t):
                    shell_top_mask.add((x, y))

    full_shell = shell_top_mask | shell_face_mask

    # Render top thickness plane first (bright top-left marble/shell gleam)
    c.render_mask(
        full_shell,
        lambda x, y, _: wht[6] if x <= 16 else (wht[5] if x <= 22 else wht[4]),
        wht[0],
    )

    # Render concave fluted front face of the upright shell
    for x, y in shell_face_mask:
        is_outer = (
            (x - 1, y) not in full_shell
            or (x + 1, y) not in full_shell
            or (x, y + 1) not in full_shell
        )
        is_front_lip = (x, y - 1) not in shell_face_mask
        if is_outer:
            c.px(x, y, wht[0])
            continue
        if is_front_lip:
            # Crisp lip separating the shell's 3/4 top thickness plane from its concave front face
            c.px(x, y, wht[2] if x < 16 else wht[3])
            continue

        dx = (x - hx) * 1.38
        dy = max(1.0, hy - y)
        ang = math.atan2(dx, dy)
        # Concave lighting: right interior wall faces top-left light; radial ribs add fluted volume
        valley_prox = min(abs(ang - va) for va in (-1.02, -0.62, -0.22, 0.22, 0.62, 1.02))
        lobe_prox = min(abs(ang - la) for la in lobe_angles)

        if abs(ang) < 0.16:
            # Recessed central water chute carved down the middle of the shell
            c.px(x, y, wht[1] if x <= 15 else wht[3])
        elif valley_prox < 0.075:
            # Fluted radial rib groove shadow
            c.px(x, y, wht[1] if x < 15 else wht[2])
        elif lobe_prox < 0.085:
            # Radial rib ridge highlight
            c.px(x, y, wht[5] if x < 14 else (wht[6] if x < 24 else wht[4]))
        else:
            # Smooth concave pearlescent shading
            if x < 10:
                c.px(x, y, wht[2])
            elif x < 15:
                c.px(x, y, wht[3])
            elif x < 21:
                c.px(x, y, crm[6] if (x + y) % 5 == 0 else wht[5])
            elif x < 25:
                c.px(x, y, wht[4])
            else:
                c.px(x, y, wht[3])

    # Small water feed reservoir brimming inside the shell's top central notch
    c.hline(14, 17, 5, wht[0])
    c.hline(14, 17, 6, gls[2])
    c.hline(14, 17, 7, gls[4])

    # 3. Low blue ceramic basin in front (y=22..44, x=2..29)
    # Foot ring at base of basin
    foot_mask = c.ellipse_mask(15.5, 41.2, 8.8, 2.6)
    c.render_mask(
        foot_mask,
        lambda x, y, _: blu[3] if x < 12 else (blu[2] if x < 20 else blu[1]),
        blu[0],
    )

    # Curved front belly of the low blue basin
    belly_mask: set[tuple[int, int]] = set()
    for y in range(29, 42):
        t = (y - 29.0) / 12.0
        # Smooth bowl profile tapering from rx=13.4 at rim (y=29) to rx=8.8 at foot (y=41)
        rx_y = 13.4 - 4.6 * (t ** 1.35)
        ry_front = 6.2 - 3.4 * t
        cy_slice = 29.5 + (y - 29.5) * 0.88
        for x in range(2, 30):
            nx = (x - 15.5) / rx_y
            if abs(nx) <= 1.0:
                y_bottom_arc = y + ry_front * math.sqrt(max(0.0, 1.0 - nx * nx)) * 0.25
                if y <= 41:
                    belly_mask.add((x, int(round(y_bottom_arc))))
                    belly_mask.add((x, y))

    # Clean up belly silhouette with union of horizontal elliptical cross-sections
    clean_belly: set[tuple[int, int]] = set()
    for s in range(0, 21):
        t = s / 20.0
        cy_s = 29.5 + t * 10.2
        rx_s = 13.4 - 4.4 * (t ** 1.45)
        ry_s = 6.6 - 3.8 * t
        clean_belly |= c.ellipse_mask(15.5, cy_s, rx_s, ry_s)

    c.render_mask(
        clean_belly,
        lambda x, y, _: (
            blu[4]
            if 5 <= x <= 9
            else (
                blu[3]
                if x <= 16
                else (blu[2] if x <= 22 else blu[1])
            )
        ),
        blu[0],
    )

    # Decorative carved temple glaze band across front face of blue basin
    for x in range(4, 28):
        nx = (x - 15.5) / 12.5
        if abs(nx) <= 0.96:
            yb = int(round(35.8 + 2.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if (x, yb) in clean_belly and (x, yb + 1) in clean_belly:
                band_col = til[5] if x < 11 else (til[4] if x < 17 else (til[3] if x < 23 else til[1]))
                c.px(x, yb, band_col)
                if x % 3 == 0:
                    c.px(x, yb - 1, band_col)
            # Foot seam shadow
            yf = int(round(38.8 + 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if (x, yf) in clean_belly and (x, yf + 1) in foot_mask:
                c.px(x, yf, blu[0] if x > 20 else blu[1])

    # 4. Basin 3/4 top rim plane and open water bowl ( ~42% of basin height )
    rim_outer = c.ellipse_mask(15.5, 29.5, 13.5, 6.8)
    bowl_inner = c.ellipse_mask(15.5, 29.8, 10.8, 4.9)

    for x, y in rim_outer:
        is_outer = (
            (x - 1, y) not in rim_outer
            or (x + 1, y) not in rim_outer
            or (x, y - 1) not in rim_outer
            or (x, y + 1) not in rim_outer
        )
        if is_outer:
            # Rim overhang shadow on front face, dark outline against background
            if y > 31 and (x, y + 1) in clean_belly:
                c.px(x, y, blu[1] if x < 18 else blu[0])
            else:
                c.px(x, y, blu[0])
        elif (x, y) not in bowl_inner:
            # Glazed blue top rim plane lit from top-left
            if y <= 26 and x <= 16:
                c.px(x, y, blu[5])
            elif x <= 12 and y <= 31:
                c.px(x, y, blu[5])
            elif x <= 20:
                c.px(x, y, blu[4])
            else:
                c.px(x, y, blu[3])

    # Crisp specular ceramic gleam along top-left rim arc
    for gx, gy in [(6, 26), (7, 25), (8, 25), (9, 24), (10, 24)]:
        c.px(gx, gy, cwht[5])

    # Inner bowl wall depth & open water pool
    for x, y in bowl_inner:
        is_inner_edge = (
            (x - 1, y) not in bowl_inner
            or (x + 1, y) not in bowl_inner
            or (x, y - 1) not in bowl_inner
            or (x, y + 1) not in bowl_inner
        )
        if is_inner_edge:
            c.px(x, y, blu[1] if y <= 29 else til[2])
        elif (x, y - 1) not in bowl_inner or (x, y - 2) not in bowl_inner:
            # Visible upper-back ceramic inner wall above water surface
            c.px(x, y, blu[1] if x >= 16 else blu[2])
        else:
            # Deep temple basin water gradient
            dx = (x - 15.5) / 10.5
            dy = (y - 30.5) / 4.2
            r2 = dx * dx + dy * dy
            if y <= 27:
                c.px(x, y, gls[1])
            elif r2 > 0.62:
                c.px(x, y, gls[2] if x > 15 else gls[3])
            else:
                c.px(x, y, gls[3] if x > 17 else gls[4])

    # 5. Waterfall spilling from the shell's central notch into the open bowl below
    # Overflow crest at the central top notch (y=6..8, x=14..17)
    c.hline(14, 17, 7, gls[5])
    c.hline(15, 16, 6, gls[6])
    c.px(15, 7, wht[6])

    # Vertical water stream pouring down the central chute & falling freely over back rim into bowl
    for y in range(8, 31):
        if y <= 21:
            # Channeling down shell central groove
            c.px(14, y, gls[3])
            c.px(15, y, gls[6] if y % 3 != 0 else wht[6])
            c.px(16, y, gls[5] if y % 2 == 0 else gls[6])
            c.px(17, y, gls[2])
        else:
            # Free-falling waterfall curtain crossing in front of back rim into open water bowl
            c.px(14, y, gls[3] if y < 27 else gls[4])
            c.px(15, y, wht[6] if y % 2 == 0 else gls[6])
            c.px(16, y, gls[6] if y % 3 != 0 else cwht[5])
            c.px(17, y, gls[3])

    # Lower shell spout lip flanking the waterfall detachment at y=21..22
    c.px(13, 21, wht[5])
    c.px(18, 21, wht[3])
    c.px(13, 22, wht[0])
    c.px(18, 22, wht[0])

    # Frothy splash foam & concentric elliptical ripples in the open bowl
    for fx, fy, fcol in [
        (14, 30, cwht[5]), (15, 30, wht[6]), (16, 30, wht[6]), (17, 30, gls[6]),
        (13, 31, gls[6]), (14, 31, wht[6]), (15, 31, cwht[5]), (16, 31, wht[6]), (17, 31, cwht[5]), (18, 31, gls[6]),
        (15, 32, gls[6]), (16, 32, gls[6]),
    ]:
        c.px(fx, fy, fcol)

    # Concentric water ripple rings around impact
    for ang_deg in range(0, 360, 14):
        rad = math.radians(ang_deg)
        rx1 = int(round(15.5 + 5.6 * math.cos(rad)))
        ry1 = int(round(30.8 + 2.1 * math.sin(rad)))
        if (rx1, ry1) in bowl_inner and ry1 >= 28 and (ang_deg % 42 != 0):
            c.px(rx1, ry1, gls[5] if rx1 > 16 else gls[6])

        rx2 = int(round(15.5 + 8.4 * math.cos(rad)))
        ry2 = int(round(30.8 + 3.1 * math.sin(rad)))
        if (rx2, ry2) in bowl_inner and ry2 >= 28 and (ang_deg % 56 in (0, 14)):
            c.px(rx2, ry2, gls[4] if rx2 > 16 else gls[5])

    return c.img


def draw_robe_drawers() -> Image.Image:
    """fa-temple-robe-drawers: 48x32 low fan-shaped cedar cabinet with 3 swung wedge drawers & saffron folds."""
    c = Canvas(48, 32)
    ink = PAL["ink"]
    asph = PAL["asphalt"]
    ced = PAL["cedar"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]

    px_piv, py_piv = 23.5, 5.2
    ky = 0.56

    def fan_pt(r: float, deg: float, y_off: float = 0.0) -> tuple[float, float]:
        rad = math.radians(deg)
        return (px_piv + r * math.cos(rad), py_piv + y_off + ky * r * math.sin(rad))

    def sector_pts(r_in: float, r_out: float, d1: float, d2: float, y_off: float = 0.0, steps: int = 12) -> list[tuple[float, float]]:
        pts: list[tuple[float, float]] = []
        for i in range(steps + 1):
            d = d1 + (d2 - d1) * (i / steps)
            pts.append(fan_pt(r_out, d, y_off))
        for i in range(steps, -1, -1):
            d = d1 + (d2 - d1) * (i / steps)
            pts.append(fan_pt(r_in, d, y_off))
        return pts

    # 1. Ground contact shadows under fan cabinet base and all 3 swung-out wedge drawers
    cab_shadow = c.poly_mask(sector_pts(0.0, 15.2, 14.0, 166.0, y_off=9.5, steps=18))
    d1_shadow = c.poly_mask(sector_pts(8.0, 22.4, 127.0, 167.0, y_off=9.2, steps=10))
    d2_shadow = c.poly_mask(sector_pts(8.0, 22.6, 68.0, 110.0, y_off=9.8, steps=10))
    d3_shadow = c.poly_mask(sector_pts(8.0, 22.4, 13.0, 53.0, y_off=9.2, steps=10))

    all_shadow = cab_shadow | d1_shadow | d2_shadow | d3_shadow
    for x, y in all_shadow:
        is_outer = (
            (x - 1, y) not in all_shadow
            or (x + 1, y) not in all_shadow
            or (x, y - 1) not in all_shadow
            or (x, y + 1) not in all_shadow
        )
        c.px(x, y, asph[0] if is_outer else ink[0])

    # 2. Low fan-shaped cabinet lower casing, feet, and recessed dark drawer bays (visible between drawers)
    for y_layer in range(8, 1, -1):
        base_slice = c.poly_mask(sector_pts(0.0, 14.6, 15.0, 165.0, y_off=float(y_layer), steps=18))
        for x, y in base_slice:
            if y_layer >= 7:
                c.px(x, y, wood[1] if x > 24 else wood[2])
            else:
                c.px(x, y, dwood[0] if y_layer <= 4 else dwood[1])

    # Outline lower cabinet plinth and add corner cedar stiles visible in the gaps
    base_plinth = c.poly_mask(sector_pts(0.0, 14.8, 14.0, 166.0, y_off=8.2, steps=18))
    for x, y in base_plinth:
        if (x - 1, y) not in base_plinth or (x + 1, y) not in base_plinth or (x, y + 1) not in base_plinth:
            c.px(x, y, wood[0])

    # Cedar vertical corner posts at far left and far right of cabinet body
    for vx, vy1, vy2, vcol in [
        (9, 8, 16, ced[3]), (10, 8, 16, ced[2]),
        (37, 8, 16, ced[2]), (38, 8, 16, wood[2]),
    ]:
        c.vline(vx, vy1, vy2, vcol)
    c.vline(8, 8, 16, wood[0])
    c.vline(39, 8, 16, wood[0])

    # Helper to draw one 3D wedge drawer swung outward from the central pivot with saffron cloth fold
    def build_wedge_drawer(d1: float, d2: float, r_in: float, r_out: float, y_rim: float, y_bot: float, side_mode: str) -> None:
        # Extrude vertical outer arc wall
        arc_wall_pts = (
            [fan_pt(r_out, d1 + (d2 - d1) * (i / 10.0), y_rim) for i in range(11)]
            + [fan_pt(r_out, d1 + (d2 - d1) * (i / 10.0), y_bot) for i in range(10, -1, -1)]
        )
        arc_mask = c.poly_mask(arc_wall_pts)

        # Radial sidewall facing viewer (for left drawer: d1=127 face; for right drawer: d2=53 face)
        side_mask: set[tuple[int, int]] = set()
        if side_mode == "left":
            s_pts = [
                fan_pt(r_in, d1, y_rim),
                fan_pt(r_out, d1, y_rim),
                fan_pt(r_out, d1, y_bot),
                fan_pt(r_in, d1, y_bot),
            ]
            side_mask = c.poly_mask(s_pts)
        elif side_mode == "right":
            s_pts = [
                fan_pt(r_in, d2, y_rim),
                fan_pt(r_out, d2, y_rim),
                fan_pt(r_out, d2, y_bot),
                fan_pt(r_in, d2, y_bot),
            ]
            side_mask = c.poly_mask(s_pts)

        top_mask = c.poly_mask(sector_pts(r_in, r_out, d1, d2, y_off=y_rim, steps=12))
        body_union = arc_mask | side_mask | top_mask

        # Render outer front curved drawer panel with cedar grain & top-left directional lighting
        for x, y in arc_mask:
            if side_mode == "left":
                col = ced[4] if (x <= 6 and y % 3 != 0) else (ced[3] if x <= 9 else ced[2])
            elif side_mode == "center":
                col = ced[4] if x <= 20 else (ced[3] if x <= 26 else ced[2])
                if y % 3 == 0 and 18 <= x <= 29:
                    col = ced[2] if x > 24 else ced[3]
            else:
                col = ced[2] if x <= 40 else (wood[3] if y % 2 == 0 else ced[1])
            c.px(x, y, col)

        # Render radial wedge sidewall converging toward central pivot
        for x, y in side_mask:
            if side_mode == "left":
                # Faces down-right (away from top-left light -> darker cedar shade)
                c.px(x, y, ced[1] if (x + y) % 3 == 0 else wood[3])
            elif side_mode == "right":
                # Faces down-left (catches top-left light -> warm mid cedar)
                c.px(x, y, ced[3] if y % 2 == 0 else ced[2])

        # Render cedar drawer top rim frame
        c.render_mask(
            top_mask,
            lambda x, y, _: ced[5] if x < 24 else ced[4],
            wood[0],
        )

        # Crisp wood[0] silhouette outline & corner bevel seams on the 3D drawer box
        for x, y in body_union:
            is_outer = (
                (x - 1, y) not in body_union
                or (x + 1, y) not in body_union
                or (x, y - 1) not in body_union
                or (x, y + 1) not in body_union
            )
            if is_outer:
                c.px(x, y, wood[0])

        # Corner vertical edge seam between front arc and radial sidewall
        if side_mode == "left":
            cx_k, cy_k1 = fan_pt(r_out, d1, y_rim)
            _, cy_k2 = fan_pt(r_out, d1, y_bot)
            c.vline(int(round(cx_k)), int(round(cy_k1)), int(round(cy_k2)) - 1, ced[4])
        elif side_mode == "right":
            cx_k, cy_k1 = fan_pt(r_out, d2, y_rim)
            _, cy_k2 = fan_pt(r_out, d2, y_bot)
            c.vline(int(round(cx_k)), int(round(cy_k1)), int(round(cy_k2)) - 1, ced[4])

        # Small brass drawer pull knob centered on the curved front face
        d_mid = 0.5 * (d1 + d2)
        kx, ky_pull = fan_pt(r_out, d_mid, 0.5 * (y_rim + y_bot) + 0.4)
        ikx, iky = int(round(kx)), int(round(ky_pull))
        c.px(ikx, iky, yel[4])
        c.px(ikx + (1 if side_mode != "right" else -1), iky, yel[2])
        c.px(ikx, iky + 1, wood[0])

        # Thick fold of saffron cloth nestled inside the open wedge drawer cavity
        cloth_mask = c.poly_mask(sector_pts(r_in + 1.4, r_out - 1.7, d1 + 4.5, d2 - 4.5, y_off=y_rim - 0.4, steps=10))
        d_fold_crease = d1 + (d2 - d1) * 0.52
        r_fold_ridge = r_in + (r_out - r_in) * 0.58

        for x, y in cloth_mask:
            is_cloth_edge = (
                (x - 1, y) not in cloth_mask
                or (x + 1, y) not in cloth_mask
                or (x, y - 1) not in cloth_mask
                or (x, y + 1) not in cloth_mask
            )
            if is_cloth_edge:
                c.px(x, y, org[1])
                continue

            # Polar coords relative to pivot to sculpt thick folded cloth rolls
            dx = x - px_piv
            dy = (y - (py_piv + y_rim - 0.4)) / ky
            r_px = math.hypot(dx, dy)
            ang_px = math.degrees(math.atan2(dy, dx))

            # S-fold crease & plump highlight roll showing thick saffron robe fabric
            fold_wave = abs(r_px - r_fold_ridge + 1.1 * math.sin((ang_px - d1) * 0.12))
            if fold_wave < 0.75:
                # Deep overlap tuck between two thick folded layers of cloth
                c.px(x, y, org[1] if x > 26 else org[2])
            elif r_px < r_fold_ridge:
                # Upper folded cloth layer
                if ang_px > d_fold_crease or x < 22:
                    c.px(x, y, yel[4] if fold_wave < 1.65 else org[4])
                else:
                    c.px(x, y, org[4] if fold_wave < 1.65 else org[3])
            else:
                # Lower thick rolled cloth fold billowing slightly over front lip
                if r_px < r_fold_ridge + 2.1:
                    c.px(x, y, org[5] if x < 30 else org[4])
                else:
                    c.px(x, y, org[3] if x < 28 else org[2])

    # 3. Draw the three swung-out wedge drawers (left & right first, center-front drawer next)
    build_wedge_drawer(127.0, 167.0, 7.5, 22.0, y_rim=2.6, y_bot=8.0, side_mode="left")
    build_wedge_drawer(13.0, 53.0, 7.5, 22.0, y_rim=2.6, y_bot=8.0, side_mode="right")
    build_wedge_drawer(68.0, 110.0, 7.5, 22.4, y_rim=2.8, y_bot=8.6, side_mode="center")

    # 4. Overhanging fan-shaped cedar cabinet top plane (y=2..15, ~40% of total height)
    # Cast 1px under-lip shadow from the cabinet top onto the emerging wedge drawers & saffron folds
    under_shadow = c.poly_mask(sector_pts(0.0, 15.6, 13.0, 167.0, y_off=2.4, steps=20))
    for x, y in under_shadow:
        cur = c.get(x, y)
        if cur[3] == 255:
            if cur in (org[3], org[4], org[5], yel[4]):
                c.px(x, y, org[1])
            elif cur in (ced[3], ced[4], ced[5]):
                c.px(x, y, ced[1])

    # Front thickness lip of the fan-shaped cedar top board (y_off = 1.6)
    def fan_top_shape(r_rad: float, y_off: float) -> list[tuple[float, float]]:
        arc = [fan_pt(r_rad, 14.0 + (166.0 - 14.0) * (i / 22.0), y_off) for i in range(23)]
        # Rounded apex hub behind central pivot at (23.5, 5.2)
        apex = [
            (19.0, 3.2 + y_off),
            (21.5, 2.0 + y_off),
            (25.5, 2.0 + y_off),
            (28.0, 3.2 + y_off),
        ]
        return arc + apex

    top_lip_mask = c.poly_mask(fan_top_shape(15.0, 1.8))
    c.render_mask(
        top_lip_mask,
        lambda x, y, _: ced[3] if x < 22 else (ced[2] if x < 31 else ced[1]),
        wood[0],
    )

    # Main 3/4 fan-shaped cedar top surface (y_off = 0.0)
    top_deck_mask = c.poly_mask(fan_top_shape(15.0, 0.0))
    for x, y in top_deck_mask:
        is_edge = (
            (x - 1, y) not in top_deck_mask
            or (x + 1, y) not in top_deck_mask
            or (x, y - 1) not in top_deck_mask
            or (x, y + 1) not in top_deck_mask
        )
        if is_edge:
            # Dark wood[0] outer contour on back/sides; crisp bright bevel highlight along front curve
            if y >= 8 and (x, y + 1) in top_lip_mask:
                c.px(x, y, ced[5] if x < 22 else (ced[4] if x < 32 else ced[3]))
            else:
                c.px(x, y, wood[0])
        else:
            # Top-left lit cedar top plane with radial woodgrain texture & 3-sector inlay seams
            dx = x - px_piv
            dy = (y - py_piv) / ky
            ang = math.degrees(math.atan2(dy, dx))
            r_top = math.hypot(dx, dy)

            # Subtle radial cabinet joinery seams aligned with the 3 internal wedge bays
            if r_top > 3.2 and (abs(ang - 60.0) < 3.4 or abs(ang - 120.0) < 3.4):
                c.px(x, y, ced[2])
            elif (x <= 18 and y <= 8) or (y <= 4 and x <= 24):
                c.px(x, y, ced[6] if (x + y) % 3 == 0 else ced[5])
            elif x < 24:
                c.px(x, y, ced[5] if (y + x // 3) % 2 == 0 else ced[4])
            elif x < 33:
                c.px(x, y, ced[4] if (y + x // 3) % 2 == 0 else ced[3])
            else:
                c.px(x, y, ced[3])

    # Top-left bevel highlight along back-left straight wing edge of fan cabinet
    c.line(10, 7, 19, 4, ced[6])

    # 5. Prominent bronze central pivot medallion & pin at the fan apex (x=22..25, y=4..6)
    piv_ring = c.ellipse_mask(23.5, 5.2, 2.5, 1.8)
    for x, y in piv_ring:
        c.px(x, y, wood[0])
    c.px(23, 4, yel[5])
    c.px(24, 4, yel[4])
    c.px(22, 5, yel[4])
    c.px(23, 5, yel[5])
    c.px(24, 5, yel[3])
    c.px(25, 5, yel[2])
    c.px(23, 6, yel[2])
    c.px(24, 6, yel[1])

    return c.img


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, _ = expected_size
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rosette-lamp", (32, 32), draw_rosette_lamp()),
        ("fa-temple-waterfall-shell", (32, 48), draw_waterfall_shell()),
        ("fa-temple-robe-drawers", (48, 32), draw_robe_drawers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()