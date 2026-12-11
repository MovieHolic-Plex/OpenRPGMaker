import math
import os
import pathlib
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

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

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, col)

    def row_seq(self, x_start: int, y: int, cols: list[tuple[int, int, int, int]]) -> None:
        for i, col in enumerate(cols):
            self.px(x_start + i, y, col)

    def stroke_curve(
        self,
        pts: list[tuple[int, int, tuple[int, int, int, int]]],
        outline_col: tuple[int, int, int, int],
    ) -> None:
        for x, y, _ in pts:
            self.px(x, y, outline_col)
            self.px(x - 1, y, outline_col)
            self.px(x + 1, y, outline_col)
            self.px(x, y - 1, outline_col)
            self.px(x, y + 1, outline_col)
        for x, y, col in pts:
            self.px(x, y, col)


def draw_copper_wheel_8x8(c: Canvas, x0: int, y0: int, back: bool = False) -> None:
    o = PAL["orange"]
    b0 = PAL["brick"][0]
    out = o[0]
    if back:
        r_hi, r_mid, r_lo, hub_hi, hub_lo = o[3], o[2], o[1], o[4], o[2]
    else:
        r_hi, r_mid, r_lo, hub_hi, hub_lo = o[5], o[4], o[2], o[5], o[3]

    grid = [
        [None, None, out, out, out, out, None, None],
        [None, out, r_hi, r_hi, r_mid, r_mid, out, None],
        [out, r_hi, b0, r_mid, r_mid, b0, r_mid, out],
        [out, r_hi, r_mid, hub_hi, hub_lo, r_lo, r_mid, out],
        [out, r_mid, r_mid, hub_lo, o[1], r_lo, r_lo, out],
        [out, r_mid, b0, r_lo, r_lo, b0, r_lo, out],
        [None, out, r_mid, r_lo, r_lo, o[1], out, None],
        [None, None, out, out, out, out, None, None],
    ]
    for dy, row in enumerate(grid):
        for dx, col in enumerate(row):
            if col is not None:
                c.px(x0 + dx, y0 + dy, col)


def build_cask_bassinet() -> Image.Image:
    c = Canvas(48, 32)
    wood = PAL["wood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    roof = PAL["rooftile"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    c.hline(10, 42, 27, pave[0])
    c.hline(9, 43, 28, pave[0])
    c.hline(12, 42, 29, pave[0])
    c.hline(16, 21, 30, pave[0])
    c.hline(36, 41, 30, pave[0])
    c.hline(11, 41, 28, ink[0])
    c.hline(16, 21, 29, ink[0])
    c.hline(36, 41, 29, ink[0])

    # 2. Far pair of copper wheels (staggered behind/higher for 3/4 view)
    draw_copper_wheel_8x8(c, 9, 20, back=True)
    draw_copper_wheel_8x8(c, 30, 20, back=True)

    # Iron undercarriage / axle struts behind front wheels
    c.rect(13, 21, 20, 24, steel[0])
    c.rect(14, 22, 19, 23, steel[1])
    c.rect(33, 21, 40, 24, steel[0])
    c.rect(34, 22, 39, 23, steel[1])

    # 3. Far curved arm of push handle (behind squared-off rear bulkhead)
    far_arm = [
        (11, 9, orange[2]),
        (10, 8, orange[3]),
        (9, 7, orange[3]),
        (8, 6, orange[4]),
        (8, 5, orange[4]),
        (7, 4, orange[4]),
        (6, 3, orange[5]),
        (5, 3, orange[5]),
    ]
    c.stroke_curve(far_arm, orange[0])

    # 4. Lengthwise half-cask geometry (squared-off rear on left, curved head on right)
    yb_map = {}
    yf_map = {}
    ybot_map = {}
    for x in range(12, 44):
        t = (x - 27.0) / 16.0
        b = max(0.0, 1.0 - t * t)
        yb_map[x] = int(round(8.5 + 0.5 * t - 2.5 * b))
        yf_map[x] = int(round(13.0 - 0.5 * t + 2.2 * b))
        ybot_map[x] = int(round(20.8 - 1.2 * t + 3.4 * b))

    # Squared-off rear end bulkhead (x=10..11)
    c.vline(10, 9, 20, wood[0])
    c.vline(11, 8, 21, wood[0])
    c.vline(11, 9, 13, wood[4])
    c.vline(11, 14, 18, wood[3])
    c.vline(11, 19, 20, wood[2])

    # Rounded front barrel nose (x=44..45)
    c.vline(44, 10, 18, wood[0])
    c.vline(44, 11, 12, wood[4])
    c.vline(44, 13, 15, wood[3])
    c.vline(44, 16, 17, wood[2])
    c.vline(45, 11, 16, wood[0])
    c.vline(45, 12, 13, wood[3])
    c.vline(45, 14, 15, wood[1])

    # Back rim, interior recess, and front wooden stave face
    for x in range(12, 44):
        yb = yb_map[x]
        yf = yf_map[x]
        ybot = ybot_map[x]

        # Back wooden rim of half-cask
        c.px(x, yb, wood[0])
        c.px(x, yb + 1, wood[5] if x < 34 else wood[4])

        # Dark interior wall fallback
        for y in range(yb + 2, yf):
            c.px(x, y, wood[1])

        # Front wooden stave face below front rim
        span = max(1, ybot - (yf + 1))
        for y in range(yf + 1, ybot):
            rel = (y - (yf + 1)) / float(span)
            if rel < 0.28:
                sh = wood[4] if x < 37 else wood[3]
            elif rel < 0.58:
                sh = wood[3] if x < 38 else wood[2]
            elif rel < 0.82:
                sh = wood[2] if x < 39 else wood[1]
            else:
                sh = wood[1]
            c.px(x, y, sh)

        # Horizontal curved stave seams along front face
        s1 = yf + 2 + (1 if 20 <= x <= 34 else 0)
        s2 = yf + 5 + (1 if 18 <= x <= 36 else 0)
        if s1 < ybot - 1:
            c.px(x, s1, wood[1])
            if s1 + 1 < ybot - 1 and x < 36:
                c.px(x, s1 + 1, wood[5])
        if s2 < ybot - 1:
            c.px(x, s2, wood[1])

        # Bottom outline
        c.px(x, ybot, wood[0])

    # 5. Cream baby quilt & plump head pillow cradled inside the half-cask
    for x in range(13, 43):
        qy1 = yb_map[x] + 2
        qy2 = yf_map[x] - 1
        if qy1 > qy2:
            continue
        for y in range(qy1, qy2 + 1):
            if y == qy1:
                c.px(x, y, cream[0])
            elif x <= 18:
                # Plump cream baby pillow at rear head
                if x == 13 or x == 18 or y == qy2:
                    c.px(x, y, cream[1] if x == 18 else cream[2])
                elif y <= qy1 + 2 and x <= 16:
                    c.px(x, y, cream[6])
                else:
                    c.px(x, y, cream[5])
            elif x in (19, 20):
                # Turned-back quilt cuff fold
                c.px(x, y, cream[6] if x == 19 else cream[3])
            else:
                # Puffy diamond-stitched baby quilt
                if x == 42 or y == qy2:
                    c.px(x, y, cream[2] if y == qy2 else cream[0])
                elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    if (x + y) % 4 == 0 and (x - y) % 4 == 0:
                        c.px(x, y, roof[4])
                    else:
                        c.px(x, y, cream[3])
                else:
                    c.px(x, y, cream[6] if (y <= qy1 + 2 and x < 36) else cream[5])

    # Front wooden stave rim drawn crisp along yf_map
    for x in range(12, 44):
        yf = yf_map[x]
        c.px(x, yf, wood[6] if x < 31 else (wood[5] if x < 39 else wood[4]))

    # 6. Three wrought-iron cask hoops wrapping rim and front barrel belly
    hoop_specs = [12, 26, 38]
    for hx in hoop_specs:
        # Wrap over back rim
        by = yb_map[hx + 1]
        c.px(hx, by, steel[0])
        c.px(hx + 1, by, steel[4])
        c.px(hx + 2, by, steel[0])
        c.px(hx, by + 1, steel[0])
        c.px(hx + 1, by + 1, steel[5])
        c.px(hx + 2, by + 1, steel[0])

        # Wrap over front rim and curved barrel belly
        fy = yf_map[hx + 1]
        fbot = ybot_map[hx + 1]
        for y in range(fy, fbot + 1):
            curve_dx = 0
            if hx == 38 and fy + 2 <= y <= fbot - 2:
                curve_dx = 1
            elif hx == 12 and fy + 2 <= y <= fbot - 2:
                curve_dx = 0
            cx_h = hx + curve_dx
            if y == fy:
                c.px(cx_h, y, steel[0])
                c.px(cx_h + 1, y, steel[5])
                c.px(cx_h + 2, y, steel[0])
            elif y == fbot:
                c.hline(cx_h, cx_h + 2, y, steel[0])
            else:
                rel = (y - fy) / float(max(1, fbot - fy))
                mid_col = steel[4] if rel < 0.35 else (steel[3] if rel < 0.7 else steel[2])
                if y in (fy + 2, fbot - 2):
                    mid_col = steel[6] if y == fy + 2 else steel[4]
                c.px(cx_h, y, steel[0])
                c.px(cx_h + 1, y, mid_col)
                c.px(cx_h + 2, y, steel[0])

    # 7. Near curved arm and top 3/4 crossbar grip of high push handle
    near_arm_and_grip = [
        # Top 3/4 crossbar grip linking far arm (5,3) to near arm (3,5)
        (5, 3, wood[6]),
        (4, 3, wood[6]),
        (4, 4, wood[5]),
        (3, 4, wood[6]),
        (3, 5, orange[5]),
        # Decorative curled handle end
        (2, 6, orange[4]),
        # High curved near copper push-bar sweeping down to rear bulkhead
        (4, 6, orange[5]),
        (5, 7, orange[5]),
        (5, 8, orange[4]),
        (6, 9, orange[4]),
        (6, 10, orange[4]),
        (7, 11, orange[3]),
        (7, 12, orange[3]),
        (8, 13, orange[3]),
        (9, 14, orange[2]),
        (10, 14, orange[3]),
    ]
    c.stroke_curve(near_arm_and_grip, orange[0])
    # Riveted copper mounting bracket on squared-off rear corner
    c.rect(10, 13, 11, 15, orange[0])
    c.px(10, 14, orange[5])
    c.px(11, 14, orange[3])

    # 8. Front pair of copper wheels in foreground
    draw_copper_wheel_8x8(c, 15, 22, back=False)
    draw_copper_wheel_8x8(c, 35, 22, back=False)

    return c.img


def draw_granite_skittle_pin(c: Canvas, x0: int) -> None:
    con = PAL["concrete"]
    ora = PAL["orange"]
    stn = PAL["stone"]

    # Rounded granite head (3/4 top crown lit from top-left)
    c.hline(x0 + 2, x0 + 5, 2, con[0])
    c.row_seq(x0 + 1, 3, [con[0], con[6], con[6], con[5], con[3], con[0]])
    c.row_seq(x0 + 1, 4, [con[0], con[5], con[4], con[3], con[2], con[0]])
    c.row_seq(x0 + 1, 5, [con[0], con[4], con[3], con[2], con[1], con[0]])

    # Pinched granite neck
    c.row_seq(x0 + 2, 6, [con[0], con[4], con[2], con[0]])

    # Narrow copper collar wrapping around upper neck/shoulder (y=7..8)
    c.row_seq(x0 + 1, 7, [ora[0], ora[5], ora[4], ora[3], ora[2], ora[0]])
    c.row_seq(x0 + 1, 8, [ora[0], ora[4], ora[3], ora[2], ora[1], ora[0]])

    # Broad 8px granite belly (y=9..15) descending into low iron carrier
    c.row_seq(x0, 9, [con[0], con[5], con[6], con[5], con[4], con[3], con[1], con[0]])
    c.row_seq(x0, 10, [con[0], con[5], con[5], con[4], con[3], con[2], con[1], con[0]])
    c.row_seq(x0, 11, [con[0], con[4], con[5], con[4], con[3], con[2], con[1], con[0]])
    c.row_seq(x0, 12, [con[0], con[4], con[4], con[3], con[3], con[2], con[1], con[0]])
    c.row_seq(x0, 13, [con[0], con[3], con[4], con[3], con[2], con[2], con[1], con[0]])
    c.row_seq(x0, 14, [con[0], con[3], con[3], con[2], con[2], con[1], con[1], con[0]])
    c.row_seq(x0, 15, [con[0], con[2], con[2], con[2], con[1], con[1], con[1], con[0]])

    # Granite mineral speckles for unmistakable coarse granite read
    c.px(x0 + 2, 11, con[6])
    c.px(x0 + 4, 10, stn[2])
    c.px(x0 + 3, 13, con[5])
    c.px(x0 + 5, 12, stn[1])
    c.px(x0 + 2, 14, stn[2])


def build_slate_skittle_rack() -> Image.Image:
    c = Canvas(32, 32)
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow
    c.hline(3, 28, 26, pave[0])
    c.hline(4, 27, 27, ink[0])
    c.hline(8, 23, 28, pave[0])
    c.hline(8, 23, 29, pave[0])
    c.hline(10, 21, 30, pave[0])
    c.hline(9, 22, 29, ink[0])

    # 2. Back rail and recessed tray interior of low iron carrier
    c.hline(3, 28, 12, steel[0])
    c.hline(3, 28, 13, steel[3])
    c.rect(3, 14, 28, 16, kuro[0])

    # 3. Three broad granite bowling pins standing side-by-side
    draw_granite_skittle_pin(c, 4)
    draw_granite_skittle_pin(c, 12)
    draw_granite_skittle_pin(c, 20)

    # 4. Low iron carrier body & side carrying handles
    # Side walls top plane (3/4 depth)
    c.rect(2, 13, 3, 25, steel[0])
    c.vline(3, 13, 15, steel[4])
    c.rect(28, 13, 29, 25, steel[0])
    c.vline(28, 13, 15, steel[3])

    # Wrought-iron side ring handles
    c.vline(1, 16, 19, steel[0])
    c.vline(1, 17, 18, steel[3])
    c.vline(30, 16, 19, steel[0])
    c.vline(30, 17, 18, steel[2])

    # Main front retaining bar of carrier (y=15..25)
    c.hline(2, 29, 15, steel[0])
    # Compartment divider tabs between pins
    c.rect(11, 14, 12, 15, steel[0])
    c.px(11, 15, steel[3])
    c.rect(19, 14, 20, 15, steel[0])
    c.px(19, 15, steel[3])

    # 3/4 top bevel of front carrier bar
    c.hline(3, 16, 16, steel[5])
    c.hline(17, 28, 16, steel[4])

    # Front face of low iron carrier flanks
    for y in range(17, 25):
        sh_l = steel[3] if y < 22 else steel[2]
        sh_r = steel[2] if y < 21 else steel[1]
        c.hline(3, 9, y, sh_l)
        c.hline(22, 28, y, sh_r)
    c.hline(2, 29, 25, steel[0])

    # Sturdy iron corner feet & rivets
    c.rect(3, 25, 5, 26, steel[0])
    c.px(4, 25, steel[2])
    c.rect(26, 25, 28, 26, steel[0])
    c.px(27, 25, steel[1])
    c.px(4, 18, steel[5])
    c.px(4, 23, steel[4])
    c.px(27, 18, steel[4])
    c.px(27, 23, steel[3])

    # 5. Protruding front pocket holding one dark ball
    # Side walls & dark pocket recess
    c.rect(8, 17, 23, 23, steel[0])
    c.vline(9, 17, 22, steel[4])
    c.vline(22, 17, 22, steel[3])
    c.rect(10, 17, 21, 23, kuro[0])

    # One dark slate/basalt bowling ball (10x10 sphere at x=11..20, y=16..25)
    o0 = kuro[0]
    ball_grid = [
        [None, None, None, o0, o0, o0, o0, None, None, None],
        [None, o0, o0, kuro[4], kuro[4], kuro[3], kuro[2], o0, o0, None],
        [None, o0, kuro[5], kuro[6], kuro[5], kuro[3], kuro[2], kuro[2], o0, None],
        [o0, kuro[4], kuro[5], kuro[4], kuro[3], kuro[3], o0, kuro[2], kuro[1], o0],
        [o0, kuro[3], kuro[4], kuro[3], kuro[3], kuro[2], kuro[3], kuro[1], kuro[1], o0],
        [o0, kuro[3], kuro[3], kuro[2], kuro[2], kuro[2], kuro[2], o0, kuro[1], o0],
        [o0, kuro[2], kuro[2], kuro[2], kuro[2], kuro[1], kuro[1], kuro[2], kuro[1], o0],
        [None, o0, kuro[2], kuro[1], kuro[1], kuro[1], kuro[1], kuro[1], o0, None],
        [None, o0, o0, kuro[1], kuro[1], kuro[1], kuro[1], o0, o0, None],
        [None, None, None, o0, o0, o0, o0, None, None, None],
    ]
    for dy, row in enumerate(ball_grid):
        for dx, col in enumerate(row):
            if col is not None:
                c.px(11 + dx, 16 + dy, col)

    # Front iron pocket cradle lip overlapping bottom of dark ball (y=22..28)
    c.vline(8, 21, 27, steel[0])
    c.vline(23, 21, 27, steel[0])
    c.px(9, 22, steel[5])
    c.px(10, 22, steel[5])
    c.px(21, 22, steel[4])
    c.px(22, 22, steel[3])

    # Curved upper rim of pocket front face
    c.hline(11, 20, 23, steel[0])
    c.hline(9, 15, 24, steel[5])
    c.hline(16, 22, 24, steel[4])

    # Riveted front apron of pocket
    c.hline(9, 15, 25, steel[3])
    c.hline(16, 22, 25, steel[2])
    c.hline(9, 15, 26, steel[2])
    c.hline(16, 22, 26, steel[1])
    c.hline(9, 14, 27, steel[2])
    c.hline(15, 22, 27, steel[1])
    c.hline(9, 22, 28, steel[0])

    # Pocket front rivets
    c.px(10, 26, steel[5])
    c.px(21, 26, steel[4])

    return c.img


def build_helmet_bread_dome() -> Image.Image:
    c = Canvas(32, 16)
    dw = PAL["darkwood"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    ora = PAL["orange"]
    brk = PAL["brick"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow at y=14..15
    c.px(3, 14, pave[0])
    c.px(28, 14, pave[0])
    c.hline(3, 28, 15, pave[0])
    c.hline(6, 25, 15, ink[0])

    # 2. Low wooden serving board in 3/4 top-down view (x=1..30, y=9..14)
    c.hline(4, 27, 9, dw[0])
    # Top plane (y=10..12) with carved side grip handles (x=1..2, x=29..30)
    c.px(3, 10, dw[0])
    c.hline(4, 17, 10, dw[5])
    c.hline(18, 27, 10, dw[4])
    c.px(28, 10, dw[0])

    c.px(1, 11, dw[0])
    c.hline(2, 3, 11, dw[5])
    c.hline(4, 16, 11, dw[4])
    c.hline(17, 27, 11, dw[3])
    c.hline(28, 29, 11, dw[4])
    c.px(30, 11, dw[0])

    c.hline(1, 3, 12, dw[0])
    c.hline(4, 16, 12, dw[5])
    c.hline(17, 27, 12, dw[4])
    c.hline(28, 30, 12, dw[0])

    # Front thickness of low serving board (y=13..14)
    c.px(3, 13, dw[0])
    c.hline(4, 14, 13, dw[3])
    c.hline(15, 23, 13, dw[2])
    c.hline(24, 27, 13, dw[1])
    c.px(28, 13, dw[0])
    c.hline(4, 27, 14, dw[0])

    # Cast shadow on board top plane under loaf and tipped-back helmet
    c.hline(16, 26, 10, dw[2])
    c.hline(6, 26, 11, dw[2])
    c.hline(15, 24, 11, dw[1])

    # 3. Round rye loaf sitting on board, left half exposed under raised brim
    c.hline(8, 14, 5, cha[0])
    c.row_seq(6, 6, [cha[0], cha[0], cha[6], cha[6], crm[5], cha[5], cha[4], cha[3], cha[2], cha[0], cha[0]])
    c.row_seq(5, 7, [cha[0], cha[5], cha[6], cha[7], crm[5], cha[4], cha[5], crm[5], cha[3], cha[2], cha[1], cha[0], cha[0]])
    c.row_seq(5, 8, [cha[0], cha[5], cha[5], cha[4], cha[5], cha[7], crm[5], cha[3], cha[3], cha[2], cha[1], cha[1], cha[0]])
    c.row_seq(5, 9, [cha[0], cha[4], cha[4], cha[5], cha[4], cha[3], cha[3], cha[2], cha[2], cha[1], cha[1], cha[1], cha[0]])
    c.row_seq(5, 10, [cha[0], cha[3], cha[3], cha[3], cha[2], cha[2], cha[2], cha[1], cha[1], cha[1], cha[1], cha[1], cha[0]])
    c.hline(6, 16, 11, cha[0])

    # 4. Crested copper helmet tipped back (~38 deg) on right side of board
    # Dark concave interior cavity visible under arched brim over right half of loaf
    c.hline(14, 16, 5, brk[0])
    c.hline(14, 17, 6, brk[0])
    c.hline(15, 18, 7, brk[0])
    c.hline(16, 19, 8, brk[0])
    c.hline(17, 20, 9, brk[0])
    c.hline(19, 22, 10, brk[0])
    c.hline(20, 23, 11, ora[0])

    # Tilted copper helmet bowl + raised dwarven crest along top spine
    c.hline(17, 23, 1, ora[0])
    c.row_seq(16, 2, [ora[0], ora[5], ora[5], ora[5], ora[4], ora[4], ora[3], ora[3], ora[0], ora[0]])
    c.row_seq(16, 3, [ora[0], ora[4], ora[3], ora[4], ora[3], ora[4], ora[2], ora[3], ora[3], ora[0], ora[0]])
    c.row_seq(16, 4, [ora[5], ora[5], ora[4], ora[4], ora[3], ora[3], ora[2], ora[1], ora[3], ora[2], ora[0], ora[0]])
    c.row_seq(17, 5, [ora[5], ora[5], ora[4], ora[4], ora[3], ora[3], ora[2], ora[2], ora[1], ora[3], ora[0], ora[0]])
    c.row_seq(18, 6, [ora[4], ora[4], ora[4], ora[3], ora[3], ora[3], ora[2], ora[2], ora[1], ora[2], ora[0]])
    c.row_seq(19, 7, [ora[4], ora[3], ora[3], ora[3], ora[2], ora[2], ora[2], ora[1], ora[2], ora[0]])
    c.row_seq(20, 8, [ora[3], ora[3], ora[3], ora[2], ora[2], ora[1], ora[1], ora[0]])
    c.row_seq(21, 9, [ora[3], ora[2], ora[2], ora[2], ora[1], ora[1], ora[0]])
    c.row_seq(22, 10, [ora[2], ora[2], ora[1], ora[1], ora[0]])
    c.hline(23, 25, 11, ora[0])

    # Thick flared copper brim arching diagonally from (12,3) down to (26,11)
    c.hline(13, 15, 2, ora[0])
    c.row_seq(12, 3, [ora[0], ora[5], ora[5], ora[4], ora[0]])
    c.row_seq(12, 4, [ora[0], ora[5], ora[4], ora[5], ora[4], ora[0]])
    c.row_seq(13, 5, [ora[0], ora[0], ora[4], ora[5], ora[4], ora[0]])
    c.row_seq(15, 6, [ora[0], ora[4], ora[4], ora[3], ora[0]])
    c.row_seq(16, 7, [ora[0], ora[4], ora[5], ora[3], ora[0]])
    c.row_seq(17, 8, [ora[0], ora[3], ora[4], ora[3], ora[0]])
    c.row_seq(18, 9, [ora[0], ora[3], ora[3], ora[2], ora[0]])
    c.row_seq(19, 10, [ora[0], ora[3], ora[4], ora[2], ora[2], ora[0]])
    c.row_seq(21, 11, [ora[0], ora[2], ora[3], ora[2], ora[1], ora[0]])
    c.hline(22, 25, 12, ora[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-cask-bassinet", (48, 32), build_cask_bassinet()),
        ("fa-dwarven-slate-skittle-rack", (32, 32), build_slate_skittle_rack()),
        ("fa-dwarven-helmet-bread-dome", (32, 16), build_helmet_bread_dome()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()