#!/usr/bin/env python3
"""Pure 1-pass Carbon Medium generator for Joseon Capital Street, Side Hanok & Night-Market objects."""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PALETTE_PATH = (HERE / "../../../harness/object-gen-v2/palettes/fable-city.json").resolve()
PIECES_DIR = HERE / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)
ALLOWED_RGB = {c[:3] for cols in R.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
                    self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        return im


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# 1. js-ogv2-cap-side-giwa.png (4x6 = 64x96)
# 동·서향 측면 골목 기와집 — N-S ridge, left/right scalloped giwa slopes,
# timber-framed white plaster south gable, side wooden veranda & hanji window
# ---------------------------------------------------------------------------
def gen_side_giwa() -> Image.Image:
    cv = Canvas(64, 96)
    kw = R["kawara"]
    ib = R["ibushi"]
    kr = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    br = R["brick"]
    yl = R["yellow"]
    pv = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right offset, strictly opaque)
    for y in range(88, 94):
        inset = (y - 88) // 2
        cv.hline(9 + inset, 61 - inset, y, asp[0] if y < 92 else pv[0])
    for y in range(62, 89):
        cv.hline(56, 59, y, pv[0])

    # Granite plinth (장대석 기단, y=85..90)
    for y in range(85, 91):
        for x in range(8, 56):
            if y == 85:
                col = st[5] if x < 34 else st[4]
            elif y == 90:
                col = st[0]
            elif (x - 8) % 12 == 0 and y in (86, 87, 88, 89):
                col = st[1]
            elif y == 86:
                col = st[4] if (h2(x, y, 1) % 4 != 0) else st[5]
            elif y == 89:
                col = st[1] if x > 36 else st[2]
            else:
                col = st[3] if x < 36 else st[2]
            cv.set(x, y, col)
    cv.vline(7, 86, 90, st[0])
    cv.vline(56, 86, 90, st[0])

    # Stepped granite shoe-stone (댓돌) in front of side veranda (x=44..54, y=88..92)
    cv.rect(44, 88, 54, 92, st[1])
    cv.rect(45, 88, 53, 89, st[5])
    cv.hline(45, 53, 90, st[3])
    cv.hline(44, 54, 92, st[0])

    # Side wooden veranda (동쪽 쪽마루, x=42..56, y=63..85) running along East alley side
    # Deck top visible in 3/4 under east roof eave overhang
    for y in range(64, 84):
        for x in range(42, 56):
            plank = (x - 42) % 3
            if x == 55:
                col = dw[1]
            elif y == 83:
                col = fw[1]
            elif plank == 0:
                col = wd[2] if y < 70 else wd[3]
            else:
                shade = 4 if (y > 72 and x < 52) else 3
                if y < 68:
                    shade = 2
                col = fw[shade] if h2(x, y, 2) % 5 != 0 else cd[shade + 1]
            cv.set(x, y, col)
    # Veranda front fascia, wooden legs & balustrade rail
    cv.hline(42, 55, 83, wd[4])
    cv.hline(42, 55, 84, dw[2])
    for lx in (43, 49, 54):
        cv.vline(lx, 83, 87, dw[1])
        cv.vline(lx + 1, 83, 87, wd[3])
    # Low side rail along east edge (x=54..55, y=65..82)
    cv.vline(54, 65, 81, cd[4])
    cv.vline(55, 65, 82, dw[1])
    for ry in (67, 72, 77, 81):
        cv.hline(52, 54, ry, wd[3])

    # South gable main wall (정면 박공 아래 회벽 + 화방벽, x=9..42, y=67..85)
    for y in range(67, 85):
        for x in range(9, 43):
            if y >= 80:
                # Hwabangbyeok (화방벽: patterned brick & cut stone dado)
                row_idx = (y - 80) // 2
                stag = (row_idx % 2) * 3
                if (y - 80) % 2 == 0:
                    col = wh[3] if x < 28 else wh[2]
                elif (x + stag) % 6 == 0:
                    col = st[2]
                else:
                    col = br[4] if ((x + row_idx) // 6) % 2 == 0 else st[4]
                    if x > 32:
                        col = br[3] if col == br[4] else st[3]
                cv.set(x, y, col)
            else:
                # Lime plaster wall (회벽)
                if y < 70:
                    col = cr[3] if x > 28 else wh[4]
                else:
                    col = wh[6] if (x < 26 and h2(x, y, 3) % 4 != 0) else (wh[5] if x < 35 else cr[4])
                cv.set(x, y, col)

    # Heavy timber pillars (기둥) & crossbeams (창방·중방·하인방)
    for px in (9, 25, 41):
        cv.vline(px, 66, 85, dw[1])
        cv.vline(px + 1, 66, 85, wd[3] if px < 40 else wd[2])
        cv.vline(px + 2, 66, 85, dw[2])
        # Corner pillar stone (주춧돌)
        cv.rect(px, 84, px + 2, 85, st[4])
    cv.hline(9, 43, 67, dw[1])
    cv.hline(9, 43, 68, wd[3])
    cv.hline(9, 43, 69, dw[2])
    cv.hline(12, 41, 79, wd[2])
    cv.hline(9, 43, 84, dw[1])

    # Left bay warm glowing Hanji lattice window (세살창, x=13..23, y=71..78)
    cv.rect(13, 71, 23, 78, dw[1])
    cv.rect(14, 72, 22, 77, cr[5])
    for wx in range(15, 22):
        for wy in range(72, 78):
            if (wy in (74, 75)) and (16 <= wx <= 20):
                cv.set(wx, wy, yl[5])
            elif wy == 73 or wy == 76:
                cv.set(wx, wy, yl[4] if 15 <= wx <= 21 else cr[5])
    for lx in (16, 18, 20):
        cv.vline(lx, 72, 77, wd[3])
    cv.hline(14, 22, 74, wd[3])
    cv.hline(13, 23, 78, cd[4])  # window sill

    # Right-of-center wooden plank door onto veranda / alley (판장문, x=29..39, y=71..83)
    cv.rect(29, 71, 39, 83, dw[1])
    for dx in range(30, 39):
        for dy in range(72, 83):
            if dx == 34:
                c = dw[1]
            elif (dx - 30) % 2 == 0:
                c = wd[3] if dy > 73 else wd[2]
            else:
                c = cd[3] if dy > 73 else wd[3]
            cv.set(dx, dy, c)
    # Iron ring handles
    cv.set(33, 77, kr[6])
    cv.set(35, 77, kr[6])

    # Triangular gable pediment (합각벽 & 박공널, y=54..67, apex at x=31..32, y=54)
    for y in range(55, 67):
        span = int((y - 54) * 2.15)
        lx = max(6, 31 - span)
        rx = min(56, 32 + span)
        for x in range(lx, rx + 1):
            if x <= lx + 2 or x >= rx - 2:
                col = wd[4] if x < 31 else wd[2]
            elif y <= 57:
                col = dw[2]
            else:
                # White plaster gable with central bangjeoni lattice motif
                if 28 <= x <= 35 and 58 <= y <= 64:
                    if (x in (28, 35) or y in (58, 64)) or ((x + y) % 2 == 0 and 29 <= x <= 34):
                        col = wd[2]
                    else:
                        col = cr[5]
                else:
                    col = wh[5] if x < 32 else cr[4]
            cv.set(x, y, col)

    # N-S Giwa Roof Canopy (x=3..60, y=3..65)
    # Ridge runs N-S at x=30..33 from y=4 down to y=55.
    # Left slope (x=4..29) faces top-left light; Right slope (x=34..59) is shaded.
    for y in range(5, 63):
        # Slight flared curve (귀솟음 / 안허리 곡선) at north (top) and south (bottom) ends
        flare = 0
        if y < 11:
            flare = (11 - y) // 3
        elif y > 50:
            flare = (y - 50) // 3

        # South gable cutout where triangular bargeboard rises (y=54..62)
        inner_cut = 0
        if y >= 54:
            inner_cut = int((y - 53) * 2.35)

        x_left_edge = max(3, 6 - flare)
        x_right_edge = min(60, 57 + flare)

        # Left slope (West, sunlit): x_left_edge .. (30 - inner_cut)
        l_end = 30 - inner_cut
        for x in range(x_left_edge, l_end + 1):
            if x < x_left_edge:
                continue
            # Horizontal giwa rolls running E-W down the slope + horizontal tile step seams every 5px in y
            dist_from_ridge = 30 - x
            course_y = (y - 5) % 5
            roll_x = dist_from_ridge % 3
            if x == x_left_edge:
                # Scalloped maksae eave edge along west alley
                col = kw[0] if (y % 4 == 0) else kw[2]
            elif x == x_left_edge + 1:
                col = kw[6] if (y % 4 in (1, 2)) else kw[3]
            elif course_y == 0:
                # Horizontal overlap shadow between giwa rows, staggered by roll
                col = kw[2] if roll_x == 1 else kw[3]
            elif roll_x == 0:
                # Raised sukiwa roll highlight
                col = kw[6] if y < 32 else kw[5]
            elif roll_x == 1:
                col = kw[4] if h2(x, y, 7) % 6 != 0 else ib[5]
            else:
                # Concave amkiwa trough
                col = kw[3] if y < 40 else kw[2]
            # Top north edge bevel
            if y == 5:
                col = kw[1]
            elif y == 6:
                col = kw[5] if roll_x == 0 else kw[4]
            cv.set(x, y, col)

        # Right slope (East, shaded): (33 + inner_cut) .. x_right_edge
        r_start = 33 + inner_cut
        for x in range(r_start, x_right_edge + 1):
            dist_from_ridge = x - 33
            course_y = (y - 5) % 5
            roll_x = dist_from_ridge % 3
            if x == x_right_edge:
                col = kr[0] if (y % 4 == 0) else kw[0]
            elif x == x_right_edge - 1:
                col = kw[4] if (y % 4 in (1, 2)) else kw[1]
            elif course_y == 0:
                col = kw[0] if roll_x == 2 else kw[1]
            elif roll_x == 0:
                col = kw[4] if y < 30 else kw[3]
            elif roll_x == 1:
                col = kw[2] if h2(x, y, 8) % 5 != 0 else ib[2]
            else:
                col = kw[1]
            if y == 5:
                col = kr[0]
            elif y == 6:
                col = kw[3]
            cv.set(x, y, col)

    # Diagonal South Bargeboard (박공널 & 내림마루 기와, y=53..65)
    for step in range(0, 26):
        by = 53 + int(step * 0.48)
        lx = 31 - step
        rx = 32 + step
        # Dark giwa verge ridge (내림마루)
        cv.set(lx, by - 1, kw[5])
        cv.set(lx, by, kw[1])
        cv.set(rx, by - 1, kw[3])
        cv.set(rx, by, kr[0])
        # Wooden bargeboard & white painted rafter end dots (박공 & 부연 마구리)
        cv.set(lx, by + 1, cd[5] if step % 3 == 0 else wd[3])
        cv.set(lx, by + 2, dw[1])
        cv.set(rx, by + 1, cd[4] if step % 3 == 0 else wd[2])
        cv.set(rx, by + 2, dw[0])

    # Central N-S Main Ridge (용마루, x=30..33, y=3..54)
    for y in range(4, 55):
        cv.set(29, y, kw[1])
        cv.set(30, y, kw[6] if y % 3 != 0 else ib[6])
        cv.set(31, y, ib[5] if y % 2 == 0 else kw[5])
        cv.set(32, y, kw[3] if y % 2 == 0 else kw[2])
        cv.set(33, y, kr[1])
        cv.set(34, y, kr[0])

    # Upturned North & South Ridge Finials (망와 / 취두, y=2..6 and y=51..56)
    for fy in (2, 51):
        cv.rect(30, fy, 33, fy + 3, kw[2])
        cv.hline(30, 32, fy, ib[7])
        cv.set(29, fy + 1, kw[5])
        cv.set(34, fy + 1, kr[0])
        cv.hline(30, 33, fy + 3, kr[1])

    # Hang-ari / small potted pine beside south-left corner for lived-in Joseon alley charm (x=6..12, y=83..91)
    cv.rect(6, 86, 11, 90, dw[2])
    cv.rect(7, 85, 10, 89, R["cha"][3])
    cv.hline(7, 10, 85, R["cha"][5])
    cv.set(8, 86, R["cha"][6])
    cv.hline(6, 11, 91, kr[0])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. js-ogv2-cap-side-thatch.png (4x5 = 64x80)
# 동·서향 측면 골목 초가집 — organic rounded N-S straw ridge, woven ropes,
# ochre mud plaster wall, shuttered window & stacked firewood under eaves
# ---------------------------------------------------------------------------
def gen_side_thatch() -> Image.Image:
    cv = Canvas(64, 80)
    sw = R["straw"]
    sl = R["soil"]
    ea = R["earth"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    ms = R["moss"]
    fg = R["flagstone"]
    st = R["stone"]
    pv = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    for y in range(73, 78):
        inset = (y - 73)
        cv.hline(9 + inset, 59 - inset, y, asp[0] if y < 76 else pv[0])
    for y in range(52, 74):
        cv.hline(55, 58, y, pv[0])

    # Fieldstone cobble foundation (막돌 기단, x=8..55, y=70..75)
    for y in range(70, 75):
        for x in range(8, 56):
            cob = (x + (y % 2) * 3) % 6
            if y == 74:
                col = fg[0]
            elif cob == 0:
                col = fg[1]
            elif y == 70:
                col = fg[4] if x < 34 else fg[3]
            else:
                col = fg[3] if h2(x, y, 11) % 3 != 0 else st[3]
                if x > 40:
                    col = fg[2]
            cv.set(x, y, col)

    # Ochre mud plaster cottage wall (황토 토담벽, x=9..54, y=49..70)
    for y in range(49, 71):
        for x in range(9, 55):
            if x == 9 or x == 54:
                col = dw[1]
            elif y <= 52:
                # Deep warm eave shadow under thick straw overhang
                col = sl[1] if y <= 50 else sl[2]
            else:
                n = h2(x, y, 12) % 7
                if x < 34:
                    col = ea[4] if n < 3 else (ea[3] if n < 6 else ch[6])
                else:
                    col = ea[2] if n < 4 else (sl[3] if n < 6 else ea[3])
            cv.set(x, y, col)

    # Crooked natural timber posts (민가 기둥)
    for px in (10, 30, 52):
        for y in range(50, 71):
            wob = 1 if (y % 9 == 4 and px == 30) else 0
            cv.set(px + wob, y, dw[1])
            cv.set(px + 1 + wob, y, wd[3] if px < 40 else wd[2])

    # Shuttered Hanji lattice window on left bay (봉창/판장창, x=15..26, y=54..63)
    cv.rect(15, 54, 26, 63, dw[1])
    # Left open wooden shutter leaf (x=13..15, y=54..63)
    cv.rect(13, 54, 15, 63, wd[2])
    cv.vline(14, 55, 62, cd[4])
    # Warm hanji interior pane + cross lattice
    cv.rect(16, 55, 25, 62, cr[5])
    cv.rect(18, 56, 23, 60, yl[4])
    cv.vline(20, 55, 62, wd[2])
    cv.hline(16, 25, 58, wd[2])
    cv.hline(15, 26, 63, cd[3])

    # Onggi earthenware jar beside left post (옹기 항아리, x=9..15, y=64..72)
    for dy, (lx, rx) in enumerate([(10, 14), (9, 15), (9, 15), (9, 15), (10, 14), (10, 14), (11, 13)]):
        y = 65 + dy
        for x in range(lx, rx + 1):
            if dy == 0:
                c = dw[3] if x < 13 else dw[1]
            elif x == lx:
                c = ch[4]
            elif x == lx + 1 and dy in (2, 3):
                c = ch[6]  # glossy glaze highlight
            elif x >= rx - 1:
                c = dw[0]
            else:
                c = ch[2] if dy < 4 else dw[2]
            cv.set(x, y, c)

    # Stacked Firewood Logs under Eaves on right bay (처마 밑 장작더미, x=33..51, y=56..70)
    # Small timber firewood rack posts & slant board
    cv.hline(33, 51, 56, wd[3])
    cv.hline(33, 51, 57, dw[1])
    cv.vline(33, 56, 70, dw[1])
    cv.vline(51, 56, 70, dw[0])
    # Draw tight cluster of 3x4 round split pine log end-grains!
    for row_i, ly in enumerate((68, 65, 62, 59)):
        x_start = 35 + (row_i % 2)
        count = 5 if row_i < 3 else 4
        for i in range(count):
            cx = x_start + i * 3
            # 3x3 log end-grain circle + bark shadow
            cv.rect(cx, ly - 1, cx + 2, ly + 1, wd[1])
            cv.set(cx, ly - 1, cd[5] if (i + row_i) % 2 == 0 else cr[4])
            cv.set(cx + 1, ly - 1, cd[6])
            cv.set(cx, ly, cd[5])
            cv.set(cx + 1, ly, cr[5] if i < 3 else cd[4])
            cv.set(cx + 2, ly, wd[2])
            cv.set(cx + 1, ly + 1, cd[3])

    # Plump Organic N-S Thatched Straw Roof (이엉 지붕 & 용마름, x=4..59, y=3..52)
    for y in range(3, 53):
        # Pillow-like rounded contour at North (y=3..12) and South (y=41..52)
        rx_pad = 0
        if y < 12:
            rx_pad = int(((12 - y) ** 1.5) * 0.45)
        elif y > 41:
            rx_pad = int(((y - 41) ** 1.45) * 0.42)

        lx = 5 + rx_pad
        rx = 58 - rx_pad
        if lx >= rx:
            continue

        for x in range(lx, rx + 1):
            dist_c = x - 31.5
            ad = abs(dist_c)
            n = h2(x, y, 21)

            # Outer fluffy straw outline & eave fringe
            if x == lx or x == rx or y == 3:
                col = sw[0] if x > 31 else sw[1]
            elif y >= 50 or (y >= 47 and ad > 16):
                # Thick south thatch eave cut-ends (처마 이엉 단면)
                col = sw[1] if (x + y) % 2 == 0 else sl[2]
                if y == 48 and x < 34 and x % 3 == 0:
                    col = sw[4]
            else:
                # 3 layered thatch bundle skirts (이엉 단) + vertical/diagonal straw streaks
                tier_edge = y in (18, 32, 44) and (n % 3 != 0)
                rope_grid = (y % 9 == 0) or (int(ad) in (8, 16, 23) and y < 46)

                if dist_c < -2:
                    # Sunlit West slope
                    base = 4 if ad > 6 else 5
                    if y > 38:
                        base = max(3, base - 1)
                    if tier_edge:
                        col = sw[2]
                    elif rope_grid:
                        col = sw[5] if (x + y) % 2 == 0 else sw[3]
                    else:
                        streak = h2(x, y // 3, 22) % 5
                        idx = min(5, max(2, base - (1 if streak == 0 else 0) + (1 if streak == 4 else 0)))
                        col = sw[idx]
                elif dist_c > 2:
                    # Shaded East slope
                    base = 2 if ad > 12 else 3
                    if y > 38:
                        base = max(1, base - 1)
                    if tier_edge:
                        col = sw[0]
                    elif rope_grid:
                        col = sw[3] if (x + y) % 2 == 0 else sw[1]
                    else:
                        streak = h2(x, y // 3, 23) % 5
                        idx = min(4, max(1, base - (1 if streak == 0 else 0)))
                        col = sw[idx]
                    # Tiny patch of green roof moss on shaded lower east thatch
                    if 42 <= x <= 48 and 26 <= y <= 31 and (n % 3 != 0):
                        col = ms[3] if y < 29 else ms[2]
                else:
                    # Braided N-S Straw Ridge Cap (용마름, x=29..34)
                    if y < 6 or y > 47:
                        col = sw[3]
                    elif y % 3 == 0:
                        col = sw[2] if dist_c > 0 else sw[3]
                    else:
                        col = sw[5] if dist_c <= 0 else sw[4]
            cv.set(x, y, col)

    # Braided ridge cross-ties & wooden pegs along 용마름 (x=28..35, y=7..45)
    for ry in range(8, 45, 6):
        cv.hline(28, 35, ry, sw[5])
        cv.hline(28, 35, ry + 1, sw[1])
        cv.set(27, ry + 1, sw[4])
        cv.set(36, ry + 1, sw[2])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. js-ogv2-cap-apothecary.png (5x5 = 80x80)
# 도성 약재상 한의원 상가 — E-W dark giwa roof, vertical wooden signboard,
# red/white noren banner, herbal drawer chest, wooden counter & porcelain jars
# ---------------------------------------------------------------------------
def gen_apothecary() -> Image.Image:
    cv = Canvas(80, 80)
    kw = R["kawara"]
    ib = R["ibushi"]
    kr = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    sw = R["straw"]
    st = R["stone"]
    br = R["brick"]
    sl = R["steel"]
    pv = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow
    for y in range(73, 78):
        inset = (y - 73)
        cv.hline(6 + inset, 76 - inset, y, asp[0] if y < 76 else pv[0])
    for y in range(40, 74):
        cv.hline(73, 76, y, pv[0])

    # Cut granite shop foundation (장대석 기단, x=6..73, y=71..75)
    for y in range(71, 76):
        for x in range(6, 74):
            if y == 75 or x in (6, 73):
                c = st[0]
            elif y == 71:
                c = st[5] if x < 48 else st[4]
            elif (x - 6) % 14 == 0:
                c = st[1]
            else:
                c = st[3] if x < 50 else st[2]
            cv.set(x, y, c)

    # Recessed dark shop interior backdrop (x=8..68, y=36..71)
    for y in range(36, 71):
        for x in range(8, 69):
            cv.set(x, y, dw[0] if y < 48 else dw[1])

    # Right narrow lime-plaster wall bay behind hanging signboard (x=62..71, y=36..71)
    for y in range(36, 71):
        for x in range(62, 72):
            if y >= 65:
                c = st[3] if (x + y) % 3 != 0 else br[3]
            else:
                c = cr[4] if y > 40 else cr[2]
            cv.set(x, y, c)

    # Structural shop timber pillars & lintel beams
    for px in (7, 39, 61, 70):
        cv.vline(px, 35, 71, dw[0])
        cv.vline(px + 1, 35, 71, wd[3] if px < 60 else wd[2])
        cv.vline(px + 2, 35, 71, dw[2])
        cv.rect(px, 70, px + 2, 71, st[4])
    cv.hline(7, 72, 36, dw[1])
    cv.hline(7, 72, 37, wd[3])
    cv.hline(7, 72, 38, dw[2])

    # Back-wall Multi-Drawer Herbal Medicine Chest (백안자 약장, x=42..60, y=40..56)
    cv.rect(42, 40, 60, 56, dw[1])
    for ry in range(41, 55, 3):
        for rx in range(43, 59, 4):
            cv.rect(rx, ry, rx + 2, ry + 1, wd[3] if ry > 43 else wd[2])
            cv.set(rx, ry, cd[4])
            # Tiny brass ring pull
            cv.set(rx + 1, ry + 1, yl[4])

    # Left interior shelf with rolled prescriptions & herb jars (x=11..37, y=46..56)
    cv.hline(11, 37, 50, wd[3])
    for jx in (14, 21, 28, 34):
        cv.rect(jx, 47, jx + 2, 49, cw[4])
        cv.hline(jx, jx + 2, 46, rd[3])

    # Red & White Split Cloth Noren Shop Banner (약방 포렴, x=10..38, y=38..49)
    # Bamboo rod across top
    cv.hline(10, 38, 38, cd[5])
    for panel, px0 in enumerate((11, 20, 29)):
        px1 = px0 + 7
        for y in range(39, 49):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == 48:
                    c = rd[1]
                elif y <= 41:
                    # Crimson top band
                    c = rd[4] if x < px0 + 5 else rd[3]
                else:
                    # Crisp white linen lower band with red emblem in center panel
                    c = wh[6] if x < px0 + 5 else wh[4]
                    if panel == 1 and 22 <= x <= 25 and 43 <= y <= 46:
                        if (x, y) in ((23, 43), (24, 43), (22, 44), (25, 44), (23, 46), (24, 46)):
                            c = rd[3]
                        elif (x, y) in ((23, 44), (24, 45)):
                            c = rd[4]
                cv.set(x, y, c)

    # Open Wooden Display Counter (전포 나무 매대, x=10..61, y=55..71)
    # 3/4 Top counter surface (y=55..61)
    for y in range(55, 62):
        for x in range(10, 61):
            if y == 55 or x in (10, 60):
                c = dw[2]
            elif y == 61:
                c = cd[6] if x < 45 else cd[5]
            else:
                c = fw[4] if (x + y) % 7 != 0 else cd[4]
                if x > 48:
                    c = fw[3]
            cv.set(x, y, c)
    # Front paneled wooden counter apron (y=62..71)
    for y in range(62, 71):
        for x in range(10, 61):
            if y in (62, 70) or (x - 10) % 10 == 0:
                c = dw[1] if y == 70 else wd[2]
            else:
                c = wd[3] if (y < 67 and x < 45) else wd[2]
            cv.set(x, y, c)

    # Props on Counter Top:
    # 1) Three plump Joseon white porcelain medicine jars with red cloth seals (백자 약단지, x=43..59, y=50..59)
    for jx in (43, 49, 55):
        # Red paper lid tie
        cv.hline(jx + 1, jx + 3, 50, rd[4])
        cv.hline(jx, jx + 4, 51, rd[2])
        # Plump white porcelain body
        for dy, (w0, w1) in enumerate([(1, 3), (0, 4), (0, 4), (0, 4), (1, 3)]):
            yy = 52 + dy
            for dx in range(w0, w1 + 1):
                if dx == w0:
                    c = wh[6]
                elif dx == w1:
                    c = cw[2]
                elif dy == 4:
                    c = cw[3]
                else:
                    c = wh[5] if dx < 3 else cw[4]
                cv.set(jx + dx, yy, c)
        # Contact shadow on counter
        cv.hline(jx + 1, jx + 4, 57, wd[1])

    # 2) Woven straw trays of dried ginseng & medicinal herbs + brass mortar (약재 소쿠리 & 약연, x=13..37, y=53..59)
    for tx, herb_cols in ((13, [sw[5], sw[4], cr[5]]), (22, [fl[5], fl[3], R["moss"][4]])):
        cv.rect(tx, 55, tx + 6, 58, sw[2])
        cv.hline(tx + 1, tx + 5, 55, sw[4])
        cv.hline(tx + 1, tx + 5, 58, wd[1])
        for hx in range(tx + 1, tx + 6):
            cv.set(hx, 54, herb_cols[(hx - tx) % 3])
            cv.set(hx, 56, herb_cols[(hx + 1) % 3])
            cv.set(hx, 57, herb_cols[(hx + 2) % 3])
    # Brass mortar / scale on counter (x=31..36, y=53..58)
    cv.rect(31, 55, 36, 58, yl[2])
    cv.hline(32, 35, 55, yl[5])
    cv.hline(32, 35, 56, yl[4])
    cv.line(33, 52, 35, 55, yl[5])

    # Clay Herbal Decoction Brazier & Yak-tang-gi Pot on left stone step (약탕기 화로, x=6..15, y=63..74)
    cv.rect(7, 69, 14, 73, br[2])
    cv.hline(7, 14, 69, br[4])
    # Glowing charcoal embers inside brazier slot
    cv.hline(9, 12, 70, og[4])
    cv.set(10, 70, yl[5])
    # Dark glazed ceramic herbal pot with spout on top
    cv.rect(8, 65, 13, 68, dw[2])
    cv.hline(9, 12, 64, dw[4])
    cv.set(9, 65, R["cha"][5])
    cv.set(6, 66, dw[3])  # spout
    cv.set(7, 66, dw[2])
    # Wisp of white herbal steam
    cv.set(6, 63, wh[5])
    cv.set(5, 61, cw[4])

    # Prominent Hanging Vertical Wooden Signboard (세로 약방 현판, x=63..74, y=38..65)
    # Iron mounting brackets
    cv.hline(61, 64, 41, sl[1])
    cv.hline(61, 64, 61, sl[1])
    # Plaque drop shadow
    cv.rect(65, 39, 75, 66, dw[0])
    # Lacquered cedar plaque + darkwood frame
    for y in range(38, 65):
        for x in range(63, 74):
            if x in (63, 73) or y in (38, 64):
                c = dw[1] if (x == 73 or y == 64) else wd[3]
            elif x in (64, 72) or y in (39, 63):
                c = dw[2]
            else:
                c = cd[3] if (x + y) % 5 != 0 else wd[4]
            cv.set(x, y, c)
    # Brass corner studs
    for sx, sy in ((64, 39), (72, 39), (64, 63), (72, 63)):
        cv.set(sx, sy, yl[4])

    # Crisp high-contrast Korean Hangul sign glyphs: 「약방」 (Yak-bang) in cream[6]/yellow[5] + 1px dark shadow!
    glyph_yak = [
        "0111010",
        "1001011",
        "1001010",
        "0111011",
        "0000010",
        "0111110",
        "0000100",
        "0000100",
    ]
    glyph_bang = [
        "1001010",
        "1111011",
        "1001010",
        "1111010",
        "0000000",
        "0111100",
        "1000010",
        "0111100",
    ]
    for gy_off, rows in ((41, glyph_yak), (52, glyph_bang)):
        for r_i, row_s in enumerate(rows):
            for c_i, ch_bit in enumerate(row_s):
                if ch_bit == "1":
                    gx = 65 + c_i
                    gy = gy_off + r_i
                    cv.set(gx + 1, gy + 1, dw[0])
                    cv.set(gx, gy, cr[6] if r_i < 5 else yl[5])

    # Broad 3/4 E-W Dark Giwa Roof (x=2..77, y=3..36)
    # Top horizontal ridge (용마루, y=4..8) + deep sloping front giwa plane (y=9..34) + maksae drip eaves (y=34..36)
    for y in range(8, 35):
        # Gentle flared curve at left & right eaves (처마 귀솟음)
        flare = max(0, (y - 24) // 3)
        lx = max(2, 5 - flare)
        rx = min(77, 74 + flare)
        for x in range(lx, rx + 1):
            col_mod = (x - lx) % 4
            row_mod = (y - 8) % 5
            sunlit = x < 44
            if x in (lx, rx):
                c = kw[0] if x == rx else kw[2]
            elif y == 34:
                # Scalloped round sumaksae drip tiles along bottom eave!
                c = kw[6] if col_mod in (1, 2) else (kw[1] if col_mod == 0 else kr[0])
            elif y == 33:
                c = kw[5] if col_mod == 1 else (kw[3] if col_mod == 2 else kw[1])
            elif row_mod == 0:
                c = kw[2] if col_mod in (1, 2) else kw[0]
            elif col_mod == 1:
                # Raised sukiwa tile roll highlight
                c = (kw[6] if y < 22 else kw[5]) if sunlit else (kw[5] if y < 20 else kw[4])
            elif col_mod == 2:
                c = kw[4] if sunlit else kw[3]
            elif col_mod == 3:
                # Concave amkiwa pan
                c = (kw[3] if h2(x, y, 31) % 5 != 0 else ib[3]) if sunlit else kw[2]
            else:
                c = kw[1] if sunlit else kw[0]
            cv.set(x, y, c)

    # Exposed painted rafter ends under front eave (서까래 마구리, y=35)
    for x in range(5, 75):
        if x % 4 == 1:
            cv.set(x, 35, cr[5])
            cv.set(x + 1, 35, cd[4])
        else:
            cv.set(x, 35, dw[0])

    # Horizontal Main Ridge (용마루, x=5..74, y=4..8) + Chwidu/Mangwa end finials
    for x in range(6, 74):
        cv.set(x, 4, kw[1])
        cv.set(x, 5, kw[6] if x % 3 != 0 else ib[7])
        cv.set(x, 6, ib[5] if x % 2 == 0 else kw[4])
        cv.set(x, 7, kw[2])
        cv.set(x, 8, kr[0])
    for fx in (4, 72):
        cv.rect(fx, 2, fx + 3, 7, kw[2])
        cv.hline(fx, fx + 2, 2, ib[7])
        cv.vline(fx, 3, 6, kw[5])
        cv.vline(fx + 3, 3, 7, kr[0])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. js-ogv2-cap-palanquin.png (3x2 = 48x32)
# 양반 꽃가마 — curved brocade silk canopy, gold finial, crimson curtains
# with gold tassels, and long front & rear carrying poles resting on ground
# ---------------------------------------------------------------------------
def gen_palanquin() -> Image.Image:
    cv = Canvas(48, 32)
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    ak = R["aka"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    pv = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow under cabin & both long carrying poles (y=26..30)
    cv.hline(2, 46, 28, pv[0])
    cv.hline(3, 45, 29, pv[0])
    cv.rect(13, 27, 36, 30, asp[0])
    cv.hline(14, 35, 30, pv[0])

    # Rear carrying pole (뒤 가마채, slightly higher in 3/4 depth: y=18..19, x=3..45)
    for x in range(3, 46):
        if x in (3, 45):
            cv.set(x, 18, yl[4])  # brass pole tip cap
            cv.set(x, 19, yl[2])
        elif x in (6, 7, 41, 42):
            cv.set(x, 18, rd[4])  # crimson grip wrap
            cv.set(x, 19, rd[2])
        else:
            cv.set(x, 18, cd[4] if x < 24 else cd[3])
            cv.set(x, 19, wd[1])

    # Wooden pole support blocks resting on ground under rear/front poles
    for bx in (9, 38):
        cv.rect(bx, 20, bx + 1, 22, wd[2])
        cv.rect(bx - 1, 25, bx, 28, dw[1])
        cv.set(bx - 1, 25, wd[3])

    # Ornate Lacquered Cabin Body (꽃가마 몸체, x=13..34, y=11..26)
    for y in range(11, 27):
        for x in range(13, 35):
            if x in (13, 34) or y == 26:
                c = dw[0] if (x == 34 or y == 26) else ak[2]
            elif x in (14, 33) or y in (11, 24, 25):
                # Red-lacquered wood frame with dancheong accents
                if y == 24:
                    c = yl[4] if (x % 3 == 0) else ak[4]
                elif y == 25:
                    c = ak[1]
                else:
                    c = ak[4] if x == 14 else ak[2]
            else:
                # Floral side panels (x=15..17 and x=30..32) vs central crimson curtain (x=18..29)
                if 18 <= x <= 29:
                    # Gathered crimson silk curtain (주렴 휘장)
                    fold = (x - 18) % 3
                    if y <= 13:
                        c = tl[3] if (x % 2 == 0) else tl[2]  # teal silk valance
                    elif 17 <= y <= 18 and 20 <= x <= 27:
                        c = yl[4] if y == 17 else yl[2]  # gold tie sash
                    else:
                        # Peek of lattice hanji window at top center (x=22..25, y=14..16)
                        if 22 <= x <= 25 and 14 <= y <= 16:
                            c = wd[2] if (x == 23 or y == 15) else cr[5]
                        else:
                            c = rd[4] if fold == 0 else (rd[3] if fold == 1 else rd[1])
                            if x > 25:
                                c = rd[3] if fold == 0 else rd[1]
                else:
                    # Auspicious flower-painted lacquer panels
                    c = dw[2]
                    if y in (15, 20) and x in (16, 31):
                        c = pk[4]
                    elif y in (16, 21) and x in (16, 31):
                        c = tl[4]
                    elif y == 18 and x in (16, 31):
                        c = yl[4]
            cv.set(x, y, c)

    # Short carved corner feet under cabin (x=14..15, 32..33, y=26..28)
    for fx in (14, 32):
        cv.rect(fx, 26, fx + 1, 28, dw[1])
        cv.set(fx, 27, yl[3])

    # Front carrying pole (앞 가마채, closer in 3/4 foreground: y=23..25, x=1..46)
    for x in range(1, 47):
        if x in (1, 2, 45, 46):
            cv.set(x, 23, yl[5] if x < 24 else yl[4])
            cv.set(x, 24, yl[3])
            cv.set(x, 25, wd[1])
        elif x in (5, 6, 41, 42):
            cv.set(x, 23, rd[5])
            cv.set(x, 24, rd[3])
            cv.set(x, 25, rd[1])
        else:
            cv.set(x, 23, cd[5] if x < 28 else cd[4])
            cv.set(x, 24, wd[4] if x < 28 else wd[3])
            cv.set(x, 25, dw[1])

    # Curved 3/4 Royal Silk Canopy Roof (가마 지붕, x=10..37, y=3..12)
    for y in range(3, 13):
        # Domed top curving out into upturned eaves at y=9..12
        if y <= 5:
            pad = (6 - y) * 3
            lx, rx = 12 + pad, 35 - pad
        elif y <= 9:
            pad = max(0, 8 - y)
            lx, rx = 12 + pad, 35 - pad
        else:
            flare = y - 9
            lx, rx = max(10, 12 - flare), min(37, 35 + flare)

        for x in range(lx, rx + 1):
            if y == 12:
                # Lacquered gold-trimmed upturned eave rim
                c = yl[4] if (x in (lx, lx + 1, rx - 1, rx) or x % 4 == 0) else ak[2]
            elif y == 11:
                c = ak[4] if x < 26 else ak[2]
            elif x in (lx, rx) or y == 3:
                c = nv[0] if x > 24 else nv[1]
            else:
                # Domed royal navy/indigo silk brocade top plane with subtle gold pattern
                sun = (x < 25 and y < 9)
                if (x + y) % 5 == 0 and 15 <= x <= 32 and 5 <= y <= 9:
                    c = yl[3] if sun else bl[4]
                else:
                    c = bl[3] if (sun and y < 7) else (nv[3] if sun else nv[2])
                    if x > 29:
                        c = nv[1]
            cv.set(x, y, c)

    # Upturned eave horn tips at four corners
    cv.set(9, 10, yl[4])
    cv.set(10, 11, ak[4])
    cv.set(38, 10, yl[3])
    cv.set(37, 11, ak[2])
    cv.set(12, 6, yl[4])
    cv.set(35, 6, yl[3])

    # Dangling crimson & gold corner silk tassels (네 귀 유소)
    for tx, ty in ((10, 12), (37, 12), (12, 8), (35, 8)):
        cv.set(tx, ty, yl[4])
        cv.set(tx, ty + 1, rd[4])
        cv.set(tx, ty + 2, rd[3])
        cv.set(tx, ty + 3, rd[2])

    # Golden Lotus Finial on Canopy Crown (연봉 보주, x=22..25, y=1..4)
    cv.hline(23, 24, 1, yl[5])
    cv.hline(22, 25, 2, yl[4])
    cv.set(23, 2, yl[5])
    cv.hline(22, 25, 3, yl[2])
    cv.hline(21, 26, 4, ak[3])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. js-ogv2-cap-lantern-arch.png (5x3 = 80x48)
# 저잣거리 청사초롱 축제 가로줄 — left & right tall timber street posts (cols 0 & 4),
# walkable middle 3 columns (x=16..63, y=32..47 clear!), draped cord & 5 glowing
# red-and-blue cheongsachorong silk lanterns
# ---------------------------------------------------------------------------
def gen_lantern_arch() -> Image.Image:
    cv = Canvas(80, 48)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    kw = R["kawara"]
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["stone"]
    sl = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    sw = R["straw"]
    pv = R["pavement"]
    asp = R["asphalt"]

    def draw_street_post(cx: int) -> None:
        # Contact shadow strictly within column 0 (x=0..15) or column 4 (x=64..79)!
        s_min = 1 if cx < 40 else 65
        s_max = 15 if cx < 40 else 79
        cv.hline(max(s_min, cx - 3), min(s_max, cx + 6), 45, asp[0])
        cv.hline(max(s_min, cx - 2), min(s_max, cx + 7), 46, pv[0])

        # Stepped carved granite pedestal base (돌 주춧돌, y=37..45)
        for y in range(37, 46):
            half = 3 if y < 40 else 4
            for x in range(cx - half, cx + half + 1):
                if y == 45 or x == cx + half:
                    c = st[0]
                elif y in (37, 40):
                    c = st[5] if x <= cx else st[3]
                elif x == cx - half:
                    c = st[4]
                else:
                    c = st[3] if x <= cx else st[2]
                cv.set(x, y, c)

        # Tall red-pine octagonal timber post (기둥, x=cx-2..cx+2, y=6..37)
        for y in range(6, 37):
            cv.set(cx - 2, y, dw[1])
            cv.set(cx - 1, y, cd[4] if y > 9 else wd[3])
            cv.set(cx, y, wd[4] if y % 6 != 0 else cd[5])
            cv.set(cx + 1, y, wd[2])
            cv.set(cx + 2, y, dw[0])

        # Festive silk band & trailing ribbon tied below crossbar (y=12..21)
        for y in range(11, 14):
            cv.hline(cx - 2, cx + 2, y, rd[4] if y == 11 else (yl[4] if y == 12 else bl[3]))
        rib_dir = -1 if cx < 40 else 1
        for dy in range(0, 7):
            rx = cx + rib_dir * (2 + dy // 3)
            cv.set(rx, 13 + dy, rd[4] if dy < 4 else bl[4])
            cv.set(rx + rib_dir, 14 + dy, rd[2] if dy < 4 else nv[2])

        # Iron cord bracket arm facing inward
        in_dir = 1 if cx < 40 else -1
        cv.hline(cx + in_dir * 2, cx + in_dir * 5, 8, sl[2])
        cv.set(cx + in_dir * 4, 9, sl[1])
        cv.set(cx + in_dir * 3, 10, sl[1])

        # Mini tiled post cap roof (기둥 갓지붕, x=cx-5..cx+5, y=2..6)
        cv.hline(cx - 1, cx + 1, 2, ib[7])
        cv.hline(cx - 3, cx + 3, 3, kw[5])
        cv.hline(cx - 4, cx + 4, 4, kw[3])
        for x in range(cx - 5, cx + 6):
            cv.set(x, 5, kw[6] if (x - cx) % 2 == 0 else kw[2])
            cv.set(x, 6, kr[0])

    draw_street_post(7)
    draw_street_post(72)

    # Upper taut silk cord + small colorful street pennants (x=10..69, y=6..9)
    for x in range(10, 70):
        sag_top = int(2.5 * math.sin(math.pi * (x - 10) / 59.0))
        ty = 6 + sag_top
        cv.set(x, ty, sw[3] if x % 2 == 0 else wd[3])
        # Small triangular silk pennants between lanterns
        if x in (14, 24, 35, 45, 56, 65):
            pcol = [rd, yl, tl, bl, rd, yl][(x // 10) % 6]
            cv.hline(x - 1, x + 1, ty + 1, pcol[4])
            cv.set(x, ty + 2, pcol[3])

    # Main Draped Hemp/Silk Lantern Cord (처진 가로 줄, x=10..69, y=8..15)
    cord_y: dict[int, int] = {}
    for x in range(10, 70):
        t = (x - 10) / 59.0
        cy = 8 + int(round(6.5 * math.sin(math.pi * t)))
        cord_y[x] = cy
        cv.set(x, cy, sw[4] if x % 2 == 0 else sw[2])
        cv.set(x, cy + 1, wd[1])

    # 5 Glowing Cheongsachorong Silk Lanterns (청사초롱, all above y=31 so row 2 middle is 100% walkable!)
    lantern_xs = [19, 29, 40, 50, 60]
    for idx, lx in enumerate(lantern_xs):
        top_y = cord_y[lx] + 2
        # Hanging cord & wooden top cap
        cv.vline(lx, cord_y[lx] + 1, top_y, dw[1])
        cv.hline(lx - 2, lx + 2, top_y, dw[2])
        cv.hline(lx - 1, lx + 1, top_y, cd[4])

        # Cheongsachorong body (9px tall, 7px wide: blue upper silk hood + glowing warm core + crimson lower silk skirt)
        # Alternate slightly in size (center lantern at x=40 is grandest!)
        is_center = idx == 2
        half_w = 4 if is_center else 3
        body_h = 10 if is_center else 9

        for dy in range(1, body_h + 1):
            yy = top_y + dy
            cur_w = half_w - (1 if dy in (1, body_h) else 0)
            for dx in range(-cur_w, cur_w + 1):
                xx = lx + dx
                edge = abs(dx) == cur_w
                upper_half = dy <= (body_h // 2)
                if upper_half:
                    # Rich Joseon Indigo/Blue silk top (청사)
                    if edge:
                        c = nv[1] if dx > 0 else bl[2]
                    elif abs(dx) <= 1 and dy >= (body_h // 2 - 1):
                        # Candlelight warming the blue silk from inside!
                        c = bl[5] if dx == 0 else bl[4]
                    else:
                        c = bl[4] if dx < 0 else (bl[3] if dx == 0 else nv[3])
                else:
                    # Vivid Crimson/Red silk bottom (홍사) with warm candle core!
                    if edge:
                        c = rd[1] if dx > 0 else rd[2]
                    elif abs(dx) <= 1 and dy <= (body_h // 2 + 2):
                        c = yl[5] if (dx == 0 and dy == body_h // 2 + 1) else og[4]
                    else:
                        c = rd[5] if dx < 0 else (rd[4] if dx == 0 else rd[3])
                cv.set(xx, yy, c)

        # Bottom wooden rim + dangling silk tassel (stops cleanly at y <= 31!)
        rim_y = top_y + body_h + 1
        cv.hline(lx - 2, lx + 2, rim_y, dw[1])
        cv.set(lx, rim_y + 1, yl[4])
        cv.set(lx, rim_y + 2, rd[4])
        if rim_y + 3 <= 31:
            cv.set(lx, rim_y + 3, rd[3])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. js-ogv2-cap-mask-stage.png (5x4 = 80x64)
# 장터 탈춤·광대 나무 무대 — elevated 3/4 timber stage deck, painted silk
# backdrop screen, hanging lanterns, traditional buk barrel drum & side steps
# ---------------------------------------------------------------------------
def gen_mask_stage() -> Image.Image:
    cv = Canvas(80, 64)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    sw = R["straw"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    ak = R["aka"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    st = R["stone"]
    pv = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow under stage & right side steps (y=56..61)
    for y in range(56, 62):
        inset = (y - 56) // 2
        cv.hline(7 + inset, 77 - inset, y, asp[0] if y < 59 else pv[0])

    # Under-stage recessed dark void & support cross-beams (x=7..66, y=45..57)
    cv.rect(7, 45, 66, 57, dw[0])

    # Festive draped cloth skirt & lattice apron across stage front (x=7..66, y=45..55)
    for x in range(7, 67):
        # Scalloped obangsaek bunting along upper stage apron (y=46..50)
        seg = ((x - 7) // 8) % 4
        b_ramp = (rd, nv, tl, yl)[seg]
        dip = 2 if ((x - 7) % 8 in (3, 4)) else (1 if ((x - 7) % 8 in (2, 5)) else 0)
        for y in range(46, 49 + dip):
            cv.set(x, y, b_ramp[4] if y == 46 else (b_ramp[3] if y == 47 else b_ramp[1]))
        # Wooden under-stage cross lattice
        if (x + 52) % 4 == 0:
            cv.set(x, 52, wd[2])
            cv.set(x + 1 if x < 66 else x, 53, wd[1])

    # Sturdy front & corner timber support posts on stone footing blocks (기둥 & 초석)
    for px in (6, 25, 45, 64):
        cv.vline(px, 44, 57, dw[1])
        cv.vline(px + 1, 44, 57, wd[4] if px < 50 else wd[3])
        cv.vline(px + 2, 44, 57, dw[2])
        cv.rect(px - 1, 56, px + 3, 58, st[3])
        cv.hline(px - 1, 56, px + 2, st[5])
        cv.hline(px - 1, 58, px + 3, st[0])

    # Elevated 3/4 Timber Stage Deck (넓은 나무 마루 상판, x=5..67, y=24..45)
    for y in range(24, 46):
        # Slight 3/4 trapezoidal perspective flare from rear (x=8..65) to front (x=5..67)
        t = (y - 24) / 21.0
        lx = int(round(8 - 3 * t))
        rx = int(round(65 + 2 * t))
        for x in range(lx, rx + 1):
            if y == 24:
                c = dw[1]
            elif y == 44:
                # Bright front timber edge beam
                c = cd[6] if x < 48 else cd[5]
            elif y == 45:
                c = wd[2]
            elif x in (lx, rx):
                c = dw[1] if x == rx else wd[3]
            elif x in (lx + 1, rx - 1):
                c = cd[5] if x == lx + 1 else wd[2]
            else:
                # Horizontal stage boards (3px plank courses with staggered vertical joints)
                plank_row = (y - 25) // 3
                is_seam = ((y - 25) % 3 == 0)
                is_joint = ((x + plank_row * 7) % 15 == 0) and not is_seam
                if is_seam:
                    c = fw[2] if x < 50 else fw[1]
                elif is_joint:
                    c = wd[2]
                else:
                    shade = 4 if (x < 48 and y > 28) else 3
                    if (plank_row + x // 15) % 3 == 0:
                        c = cd[shade + 1]
                    else:
                        c = fw[shade]
            cv.set(x, y, c)

    # Woven round straw performance mat in center of stage (원형 멍석, cx=38, cy=35, rx=12, ry=5)
    for y in range(29, 41):
        for x in range(25, 52):
            nd = ((x - 38.0) / 12.5) ** 2 + ((y - 34.8) / 5.2) ** 2
            if nd <= 1.0:
                if nd > 0.80:
                    c = sw[1] if y > 35 else sw[2]
                elif 0.42 <= nd <= 0.54:
                    c = rd[3] if (x + y) % 2 == 0 else sw[4]  # decorative woven ring
                else:
                    c = sw[4] if (x + y) % 3 != 0 else sw[5]
                cv.set(x, y, c)

    # Small Wooden Side Steps on right (측면 3단 나무 계단, x=66..76, y=38..57)
    for step_i in range(3):
        sx0 = 66 + step_i * 3
        sx1 = sx0 + 4
        sy0 = 39 + step_i * 5
        # Step top tread
        cv.rect(sx0, sy0, sx1, sy0 + 2, cd[5] if step_i < 2 else cd[4])
        cv.hline(sx0, sx1, sy0, cd[6])
        # Step front riser & stringer side
        cv.rect(sx0, sy0 + 3, sx1, 56, wd[2] if step_i < 2 else wd[1])
        cv.vline(sx1, sy0, 56, dw[0])
    # Diagonal stair stringer beam
    cv.line(66, 38, 76, 52, wd[4])
    cv.line(66, 39, 76, 53, dw[1])

    # Prop Chest + Two Talchum Masks on Stage Right (탈 소품함과 하회탈·취발이탈, x=52..63, y=26..35)
    cv.rect(52, 29, 62, 34, wd[2])
    cv.rect(52, 28, 62, 30, cd[4])
    cv.hline(52, 62, 34, dw[0])
    cv.set(57, 32, yl[4])  # brass lock
    # Red Chwibari mask (left on chest: x=53..56, y=25..29)
    cv.rect(53, 25, 56, 28, rd[4])
    cv.hline(54, 55, 25, dw[0])  # black hair tuft
    cv.set(54, 26, wh[6])
    cv.set(56, 26, wh[6])
    cv.hline(54, 55, 28, cr[5])  # grin
    # White Yangban mask (right on chest: x=58..61, y=25..29)
    cv.rect(58, 25, 61, 28, cr[6])
    cv.hline(58, 61, 25, dw[1])
    cv.set(59, 26, dw[1])  # smiling Crescent eyes
    cv.set(61, 26, dw[1])
    cv.hline(59, 60, 28, rd[3])

    # Traditional Joseon Buk Barrel Drum on Wooden Stand (북과 북틀, stage front-left x=10..22, y=27..42)
    # Contact shadow on deck
    cv.hline(11, 22, 41, wd[1])
    cv.hline(12, 21, 42, dw[1])
    # Wooden X-frame drum stand legs
    cv.line(11, 41, 15, 34, dw[1])
    cv.line(12, 41, 16, 34, wd[4])
    cv.line(20, 41, 16, 34, dw[1])
    cv.line(19, 41, 15, 34, wd[3])
    # Barrel body (x=11..20, y=28..37) — lacquered crimson/aka barrel + rope lacing + cream leather face
    for y in range(28, 38):
        bulge = 1 if 30 <= y <= 35 else 0
        for x in range(11 - bulge, 17):
            if y in (28, 37):
                c = dw[1]
            elif (x + y) % 3 == 0:
                c = yl[4]  # taut rope lacing across red barrel
            else:
                c = rd[4] if y < 33 else rd[2]
            cv.set(x, y, c)
    # Round cream leather drumhead facing front-right in 3/4 (x=15..21, y=28..37)
    for y in range(28, 38):
        w_pad = 1 if y in (28, 37) else 0
        for x in range(16 + w_pad, 21 - w_pad):
            if x in (16 + w_pad, 20 - w_pad) or y in (28, 37):
                c = cd[3]
            else:
                c = cr[6] if y < 34 else cr[4]
            cv.set(x, y, c)
    # Taegeuk red/blue swirl in center of drumhead
    cv.set(18, 31, rd[4])
    cv.set(19, 32, rd[3])
    cv.set(18, 33, bl[3])
    cv.set(17, 32, bl[4])
    # Wooden drumstick (북채) resting beside stand
    cv.line(21, 38, 24, 40, cd[5])
    cv.set(24, 40, wh[5])

    # Rear Stage Timber Frame, Painted Silk Backdrop Screen & Hanging Lanterns (x=8..68, y=2..26)
    # Tall timber rear posts & top overhanging crossbeam
    for px in (12, 62):
        cv.vline(px, 3, 26, dw[1])
        cv.vline(px + 1, 3, 26, wd[4])
        cv.vline(px + 2, 3, 26, dw[0])
    # Overhanging side lantern arms + top beam (x=7..69, y=3..5)
    cv.hline(7, 69, 3, dw[1])
    cv.hline(7, 69, 4, cd[5])
    cv.hline(8, 68, 5, wd[2])
    # Decorative rooflet caps over post tops
    cv.hline(10, 16, 2, R["kawara"][5])
    cv.hline(60, 66, 2, R["kawara"][5])

    # Patterned Silk Backdrop Screen (산대 그림 병풍막, x=15..61, y=6..25)
    for y in range(6, 26):
        for x in range(15, 62):
            if y <= 8:
                # Obangsaek top cloth valance
                seg = ((x - 15) // 6) % 4
                vr = (rd, yl, tl, bl)[seg]
                c = vr[4] if y == 6 else (vr[3] if y == 7 else dw[1])
            elif x in (15, 61) or y in (9, 25) or (x - 15) % 15 == 0:
                # Navy silk brocade folding-screen borders
                c = nv[2] if y < 22 else nv[1]
            else:
                # Cream painted silk canvas
                c = cr[5] if y < 20 else cr[4]
            cv.set(x, y, c)

    # Auspicious Joseon Irworobongdo / Pine-and-Sun stage painting across the 3 silk screen panels!
    # Red sun (right-center, x=42..45, y=11..14)
    for sy in range(11, 15):
        for sx in range(42, 46):
            if (sx in (42, 45) and sy in (11, 14)):
                continue
            cv.set(sx, sy, rd[4] if sy < 13 else rd[3])
    # Stylized blue-teal mountain peaks along bottom of screen (y=18..24)
    for x in range(16, 61):
        if (x - 15) % 15 == 0:
            continue
        peak1 = 24 - max(0, 5 - abs(x - 25) // 2)
        peak2 = 24 - max(0, 6 - abs(x - 38) // 2)
        peak3 = 24 - max(0, 4 - abs(x - 53) // 2)
        py = min(peak1, peak2, peak3)
        for y in range(py, 25):
            cv.set(x, y, tl[4] if y == py else (tl[3] if y < 23 else nv[3]))
    # Pine tree boughs on left panel (x=18..26, y=12..23)
    cv.vline(20, 15, 24, wd[2])
    for bx, by, bw in ((18, 13, 6), (17, 15, 7), (19, 17, 6)):
        cv.hline(bx, bx + bw, by, fl[3])
        cv.hline(bx + 1, bx + bw - 1, by - 1, fl[5])
    # Golden cloud scroll on center panel (x=32..36, y=12..13)
    cv.hline(32, 36, 12, yl[4])
    cv.hline(33, 37, 13, og[4])

    # Two Glowing Paper/Silk Stage Lanterns hanging from outer left & right bracket arms (x=8, x=67, y=6..18)
    for lx in (9, 67):
        cv.vline(lx, 5, 7, dw[1])
        cv.hline(lx - 2, lx + 2, 7, dw[2])
        for dy in range(8, 15):
            hw = 2 if dy in (8, 14) else 3
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw:
                    c = rd[2] if dy > 10 else bl[2]
                elif abs(dx) <= 1 and 9 <= dy <= 12:
                    c = yl[5] if dx == 0 else og[4]
                else:
                    c = bl[4] if dy <= 10 else rd[4]
                cv.set(lx + dx, dy, c)
        cv.hline(lx - 2, lx + 2, 15, dw[1])
        cv.set(lx, 16, yl[4])
        cv.set(lx, 17, rd[4])

    return cv.to_image()


def verify_and_save(name: str, im: Image.Image, expected_size: tuple[int, int]) -> None:
    assert im.size == expected_size, f"{name}: size {im.size} != {expected_size}"
    pv = 0
    av = 0
    black = 0
    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            av += 1
        if a == 255:
            if (r, g, b) == (0, 0, 0):
                black += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0, f"{name}: {pv} palette violations"
    assert av == 0, f"{name}: {av} alpha violations"
    assert black == 0, f"{name}: {black} pure-black pixels"
    out_path = PIECES_DIR / f"{name}.png"
    im.save(out_path, format="PNG")
    print(f"Saved {out_path.relative_to(HERE)} ({im.width}x{im.height}) pv=0 av=0 black=0")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("js-ogv2-cap-side-giwa", gen_side_giwa(), (64, 96)),
        ("js-ogv2-cap-side-thatch", gen_side_thatch(), (64, 80)),
        ("js-ogv2-cap-apothecary", gen_apothecary(), (80, 80)),
        ("js-ogv2-cap-palanquin", gen_palanquin(), (48, 32)),
        ("js-ogv2-cap-lantern-arch", gen_lantern_arch(), (80, 48)),
        ("js-ogv2-cap-mask-stage", gen_mask_stage(), (80, 64)),
    ]
    for name, im, sz in targets:
        verify_and_save(name, im, sz)


if __name__ == "__main__":
    main()
