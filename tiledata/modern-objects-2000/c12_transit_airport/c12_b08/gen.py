#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c12_b08 -- 열차·지하철 객실 내부 인테리어 10종
100% locked to fable-city.json, binary alpha, zero #000000, Form-Class A/B 3/4 orthographic rules.
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in RAW_PAL.items()
}


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]):
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]):
        self.rect(x, y0, x, y1, c)

    def outline_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                is_edge = (x in (x0, x1)) or (y in (y0, y1))
                self.set(x, y, border if is_edge else fill)

    def save(self, name: str) -> Image.Image:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return self.img


# ---------------------------------------------------------------------------
# 1. mo2k-c12-metro-seat-row (4x2 = 64x32, Class A)
# Iconic Korean/Japanese commuter subway blue cushioned long bench seat
# with brushed pole and hanging strap rings
# ---------------------------------------------------------------------------
def gen_metro_seat_row() -> Image.Image:
    c = Canvas(64, 32)
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    og = P["orange"]
    gn = P["green"]
    kr = P["kuro"]

    # Ground shadow (bottom-right)
    c.rect(3, 29, 61, 30, P["asphalt"][0])
    c.rect(5, 31, 62, 31, P["asphalt"][0])

    # Cabin upper window/backboard frame behind seat & overhead grab rail (strictly vertical walls)
    c.rect(3, 2, 60, 12, cw[3])
    c.hline(4, 59, 1, st[1])
    c.vline(2, 2, 29, st[0])
    c.vline(61, 2, 29, st[0])
    # Softened top-outer 1px corner bevels
    c.set(2, 2, st[1])
    c.set(61, 2, st[1])

    # Subtle Seoul Line-2 green route-map strip above window (y=2)
    c.hline(6, 57, 2, wh[5])
    c.hline(8, 28, 2, gn[4])
    c.hline(35, 55, 2, bl[4])

    # Panoramic commuter train tinted upper window strip (y=4..10)
    c.rect(6, 4, 57, 10, gl[2])
    c.hline(6, 57, 4, gl[1])
    c.hline(6, 57, 5, gl[3])
    c.hline(6, 57, 9, gl[4])
    c.hline(6, 57, 10, gl[5])
    # Center window mullion & crisp diagonal sky sheen
    c.rect(30, 4, 33, 10, st[3])
    for dx in range(4):
        c.set(12 + dx, 9 - (dx // 2), gl[6])
        c.set(13 + dx, 9 - (dx // 2), cw[5])
        c.set(41 + dx, 9 - (dx // 2), gl[6])
        c.set(42 + dx, 9 - (dx // 2), cw[5])

    # Overhead brushed stainless grab bar across y=3..4 with vertical bracket mounts
    c.hline(3, 60, 3, st[6])
    c.hline(3, 60, 4, st[4])
    for bx in (15, 48):
        c.vline(bx, 2, 3, st[5])

    # 6 Hanging commuter strap rings across the window
    strap_xs = [10, 18, 26, 37, 45, 53]
    for idx, sx in enumerate(strap_xs):
        c.set(sx, 4, kr[2])
        c.set(sx, 5, og[4] if idx % 2 == 0 else bl[4])  # transit ad sleeve
        # Crisp white commuter handgrip ring
        c.hline(sx - 1, sx + 1, 6, wh[6])
        c.set(sx - 1, 7, wh[6])
        c.set(sx + 1, 7, wh[4])
        c.hline(sx - 1, sx + 1, 8, wh[5])

    # Class A 5px 3/4 Backrest Top Bolster & Window Sill Ledge (y=11..15)
    c.hline(3, 60, 11, st[2])
    c.hline(3, 60, 12, st[5])
    c.hline(3, 60, 13, cw[5])
    c.hline(6, 57, 14, bl[4])
    c.hline(6, 57, 15, bl[5])  # Crisp 1px front bolster edge

    # Plush 6-person blue commuter backrest cushions (y=16..20)
    c.rect(6, 16, 57, 20, bl[3])
    c.hline(6, 57, 16, bl[2])  # eave shadow under bolster
    for seg in range(6):
        bx0 = 7 + seg * 8 + (2 if seg >= 3 else 0)
        bx1 = bx0 + 6
        c.rect(bx0, 17, bx1, 19, bl[3])
        c.hline(bx0, bx1 - 1, 17, bl[4])
        c.set(bx0, 17, bl[5])
        if seg not in (2, 5):
            c.vline(bx1 + 1, 16, 20, nv[1])

    # Class A 6px Deep 3/4 Horizontal Seat Cushion Deck (y=21..26)
    c.rect(6, 21, 57, 26, bl[4])
    c.hline(6, 57, 21, nv[2])  # crease between backrest and seat
    for seg in range(6):
        bx0 = 7 + seg * 8 + (2 if seg >= 3 else 0)
        bx1 = bx0 + 6
        c.rect(bx0, 22, bx1, 25, bl[4])
        c.hline(bx0, bx1 - 1, 22, bl[5])
        c.hline(bx0 + 1, bx1 - 1, 25, bl[5])  # ergonomic knee bolster crown
        if seg not in (2, 5):
            c.vline(bx1 + 1, 21, 26, bl[2])

    # Front edge of cushion (y=27) + eave shadow (y=28)
    c.hline(6, 57, 27, bl[2])
    c.hline(6, 57, 28, nv[0])

    # Under-seat stainless heater grille kickplate (y=29..30)
    c.rect(6, 29, 57, 30, st[3])
    c.hline(6, 57, 30, st[2])
    for gx in range(8, 56, 4):
        if gx in (30, 31, 32, 33):
            continue
        c.set(gx, 29, st[0])
        c.set(gx + 1, 29, st[1])

    # Center vertical brushed grab pole descending from overhead bar to floor (x=31..32)
    c.vline(31, 3, 30, st[6])
    c.vline(32, 3, 30, st[3])
    c.vline(33, 14, 28, nv[1])  # subtle pole cast shadow on right seat

    # Left & Right Glass Windscreen Baffles & Brushed End Poles (x=3..5 and x=58..60)
    for ex0, ex1 in [(3, 5), (58, 60)]:
        c.rect(ex0, 3, ex1, 29, st[4])
        c.vline(ex0, 3, 29, st[6] if ex0 == 3 else st[4])
        c.vline(ex1, 3, 29, st[2])
        c.vline(ex0 + 1, 13, 25, gl[5])
        c.set(ex0 + 1, 13, wh[6])
        c.hline(ex0, ex1, 29, st[1])

    return c.save("mo2k-c12-metro-seat-row")


# ---------------------------------------------------------------------------
# 2. mo2k-c12-metro-priority-st (2x2 = 32x32, Class A)
# Distinctive bright-pink Korean subway pregnant-passenger priority seat
# with heart emblem and floor decal
# ---------------------------------------------------------------------------
def gen_metro_priority_st() -> Image.Image:
    c = Canvas(32, 32)
    pk = P["pink"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]

    # Ground shadow
    c.rect(4, 27, 29, 30, P["asphalt"][0])

    # Outer vertical contour (x=3..28, strictly vertical walls with softened top corners)
    c.vline(3, 4, 27, st[1])
    c.vline(28, 4, 27, pk[0])
    c.hline(4, 27, 2, pk[0])
    c.set(3, 3, pk[0])
    c.set(28, 3, pk[0])

    # Class A 5px 3/4 Top Ledge / Cabin Sill above Priority Backboard (y=3..7)
    c.rect(4, 3, 27, 7, pk[4])
    c.hline(4, 27, 3, pk[5])
    c.hline(5, 26, 4, wh[5])
    c.hline(4, 27, 6, pk[5])
    c.hline(4, 27, 7, wh[6])  # Crisp 1px front top edge
    c.hline(4, 27, 8, pk[2])  # 1px eave shadow

    # Bright Pink Korean Subway Priority Wall Emblem Backpanel (y=9..15)
    c.rect(5, 9, 26, 15, pk[3])
    c.hline(5, 26, 9, pk[4])
    # Circular white emblem badge in center (x=11..20, y=9..15)
    for yy in range(9, 16):
        for xx in range(11, 21):
            dx = abs(xx - 15.5)
            dy = abs(yy - 12.0)
            if dx * dx * 0.7 + dy * dy <= 11.5:
                c.set(xx, yy, wh[6] if yy < 14 else wh[4])
    # Crisp Pixel Heart / Mother-Care Emblem inside white badge
    heart_pts = [
        (14, 11), (17, 11),
        (13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (18, 12),
        (14, 13), (15, 13), (16, 13), (17, 13),
        (15, 14), (16, 14),
    ]
    for hx, hy in heart_pts:
        c.set(hx, hy, rd[3] if hy >= 12 else pk[3])
    c.set(14, 12, pk[4])

    # Plush 2-Seat Pink Upholstered Backrest (y=16..19)
    c.rect(5, 16, 26, 19, pk[3])
    c.rect(6, 16, 14, 18, pk[4])
    c.rect(17, 16, 25, 18, pk[4])
    c.hline(6, 13, 16, pk[5])
    c.hline(17, 24, 16, pk[5])
    c.vline(15, 16, 19, pk[1])
    c.vline(16, 16, 19, pk[2])

    # Class A 5px Deep 3/4 Horizontal Pink Seat Cushion Deck (y=20..24)
    c.rect(5, 20, 26, 24, pk[4])
    c.hline(5, 26, 20, pk[2])  # back crease
    c.rect(6, 21, 14, 23, pk[5])
    c.rect(17, 21, 25, 23, pk[5])
    c.set(7, 21, wh[6])
    c.set(18, 21, wh[6])
    c.vline(15, 20, 24, pk[2])
    c.vline(16, 20, 24, pk[3])
    # Front seat lip + eave shadow + stainless heater base
    c.hline(5, 26, 25, pk[2])
    c.hline(5, 26, 26, pk[0])
    c.rect(5, 27, 26, 27, st[3])
    for gx in (8, 12, 19, 23):
        c.set(gx, 27, st[1])

    # Brushed stainless side grab partitions & armrests (x=4 and x=27)
    c.vline(4, 4, 27, cw[5])
    c.vline(27, 4, 27, st[4])
    for sy in (17, 18, 19):
        c.set(3, sy, st[5])
        c.set(4, sy, wh[6])
        c.set(27, sy, cw[5])
        c.set(28, sy, st[2])

    # Iconic Pink Pregnant-Priority Floor Decal Mat in front (x=6..25, y=28..30)
    c.rect(6, 28, 25, 30, pk[3])
    c.rect(7, 28, 24, 29, pk[4])
    c.hline(9, 22, 29, pk[5])
    c.hline(14, 17, 29, wh[6])
    c.set(15, 28, rd[3])
    c.set(16, 28, rd[3])
    c.hline(6, 25, 31, P["asphalt"][0])

    return c.save("mo2k-c12-metro-priority-st")


# ---------------------------------------------------------------------------
# 3. mo2k-c12-ktx-recline-pair (2x2 = 32x32, Class A)
# Pair of plush royal-blue high-speed train/airplane reclining seats
# with white headrest covers and fold-down tray
# ---------------------------------------------------------------------------
def gen_ktx_recline_pair() -> Image.Image:
    c = Canvas(32, 32)
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    og = P["orange"]

    # Ground shadow
    c.rect(4, 28, 29, 30, P["asphalt"][0])

    # Lower shared seat frame & center console (y=12..26) — upper headrests stay separated!
    c.rect(4, 12, 27, 25, nv[0])

    # Two distinct plush high-back seats: Left (x=4..14) and Right (x=17..27)
    for x0, x1 in [(4, 14), (17, 27)]:
        # Sculpted headrest top border (rounded outer corners)
        c.hline(x0 + 1, x1 - 1, 3, nv[0])
        c.vline(x0, 4, 24, nv[0])
        c.vline(x1, 4, 24, nv[0])

        # Class A 5px 3/4 Top Headrest Surface wrapped in white antimacassar cloth (y=4..8)
        c.rect(x0 + 1, 4, x1 - 1, 8, bl[3])
        c.hline(x0 + 1, x1 - 1, 4, bl[4])
        c.rect(x0 + 2, 4, x1 - 2, 8, wh[5])
        c.hline(x0 + 2, x1 - 2, 4, wh[6])
        c.hline(x0 + 2, x1 - 2, 8, wh[6])  # 1px crisp front headrest fold

        # Front face of headrest cover & contoured royal-blue backrest (y=9..17)
        c.rect(x0 + 1, 9, x1 - 1, 17, bl[2])
        c.vline(x0 + 1, 9, 17, bl[4])  # left wing bolster highlight
        c.vline(x1 - 1, 9, 17, bl[1])  # right wing bolster shade
        # White headrest front flap (y=9..12)
        c.rect(x0 + 2, 9, x1 - 2, 12, wh[5])
        c.hline(x0 + 2, x1 - 2, 11, bl[3])  # KTX royal-blue ribbon stripe
        c.hline(x0 + 2, x1 - 2, 12, cw[3])
        # Ergonomic lumbar pillow stitch (y=14..16)
        c.rect(x0 + 2, 14, x1 - 2, 16, bl[3])
        c.hline(x0 + 2, x1 - 2, 14, bl[4])

        # Class A 6px Deep 3/4 Plush Seat Cushion Deck (y=18..23)
        c.rect(x0 + 1, 18, x1 - 1, 23, bl[3])
        c.hline(x0 + 1, x1 - 1, 18, nv[1])
        c.rect(x0 + 1, 19, x1 - 1, 22, bl[4])
        c.hline(x0 + 2, x1 - 2, 19, bl[5])
        c.hline(x0 + 1, x1 - 1, 23, bl[5])  # front cushion crown
        # Seat front apron & dark shadow (y=24..25)
        c.hline(x0 + 1, x1 - 1, 24, bl[2])
        c.hline(x0, x1, 25, nv[0])

    # Outer & Center Sculpted Armrests with 5px 3/4 Top Caps (x=2..4, x=15..16, x=27..29)
    for ax0, ax1 in [(2, 4), (15, 16), (27, 29)]:
        c.outline_rect(ax0, 15, ax1, 24, kr[2], kr[0])
        c.rect(ax0, 16, ax1, 19, kr[3])
        c.hline(ax0, ax1, 16, kr[5])
        c.set(ax0 + (1 if ax1 > ax0 else 0), 19, st[6])  # chrome recline button

    # Sleek fold-out meal tray deployed over Right Seat (x=17..27, y=14..18 -> 5px 3/4 flat tray, showing blue cushion below!)
    c.outline_rect(17, 14, 27, 19, cw[5], st[1])
    c.rect(18, 15, 26, 17, wh[6])
    c.hline(18, 26, 18, cw[4])
    c.hline(18, 26, 20, nv[1])  # tray shadow cast onto blue seat cushion!
    # Warm coffee cup & rail pass on the tray
    c.rect(19, 15, 20, 16, og[4])
    c.set(19, 15, wh[6])
    c.rect(22, 15, 25, 16, bl[4])

    # Heavy brushed-steel twin pedestal legs & footrest bar (y=26..29)
    c.rect(6, 26, 25, 27, kr[1])
    c.rect(7, 26, 11, 29, st[4])
    c.vline(7, 26, 29, st[5])
    c.rect(20, 26, 24, 29, st[4])
    c.vline(20, 26, 29, st[5])
    c.hline(5, 13, 28, st[5])
    c.hline(18, 26, 28, st[5])

    return c.save("mo2k-c12-ktx-recline-pair")


# ---------------------------------------------------------------------------
# 4. mo2k-c12-train-table-4p (3x2 = 48x32, Class A)
# Facing railway carriage 4-seat booth around a central wood-grain table
# with coffee cups, snacks, and train tickets
# ---------------------------------------------------------------------------
def gen_train_table_4p() -> Image.Image:
    c = Canvas(48, 32)
    bl = P["blue"]
    nv = P["navy"]
    cd = P["cedar"]
    wd = P["wood"]
    fw = P["floorwood"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]

    # Ground shadow
    c.rect(3, 28, 45, 30, P["asphalt"][0])

    # Solid Carriage Wall & Panoramic Window Sill Unit behind the 4-seat booth (x=2..45, y=2..28)
    c.outline_rect(2, 2, 45, 28, cw[3], nv[0])

    # Class A 4px 3/4 Upper Cabin Wall & Window Sill Trim (y=3..6)
    c.rect(3, 3, 44, 5, st[4])
    c.hline(3, 44, 3, st[6])
    c.hline(3, 44, 6, st[2])

    # Wide Scenic Train Window across rear wall (x=10..37, y=4..11)
    c.outline_rect(10, 4, 37, 12, gl[4], st[1])
    c.rect(11, 5, 36, 8, gl[5])
    c.hline(11, 36, 5, gl[6])
    # Passing green countryside hills & horizon in window
    c.hline(11, 36, 9, gn[4])
    c.hline(11, 36, 10, gn[3])
    c.hline(11, 36, 11, st[5])
    for dx in range(4):
        c.set(14 + dx, 8 - (dx // 2), wh[6])
        c.set(27 + dx, 8 - (dx // 2), wh[6])

    # Cabin navy carpet floor in the center legwell (x=15..32, y=21..27)
    c.rect(15, 21, 32, 27, nv[1])
    c.hline(15, 32, 22, nv[0])  # table shadow on floor

    # Left Facing 2-Seat Booth Bench (x=2..15) & Right Facing 2-Seat Booth Bench (x=32..45)
    # Left Bench
    c.outline_rect(2, 5, 9, 28, bl[2], nv[0])
    c.rect(3, 6, 8, 10, wh[5])  # 5px 3/4 Backrest Top Plane (white headrest cover)
    c.hline(3, 8, 6, wh[6])
    c.hline(3, 8, 10, bl[4])
    c.hline(3, 8, 13, nv[1])
    # 8px Deep 3/4 Cushioned Seat Deck (x=3..15, y=14..21)
    c.outline_rect(3, 13, 15, 28, bl[2], nv[0])
    c.rect(4, 14, 14, 21, bl[4])
    c.hline(4, 14, 14, bl[5])
    c.vline(14, 14, 21, bl[5])  # curved knee bolster highlight facing table
    c.hline(4, 14, 17, bl[2])   # twin passenger cushion seam
    c.hline(4, 14, 18, bl[5])
    c.hline(4, 14, 21, bl[5])
    c.hline(4, 14, 22, bl[2])
    c.hline(4, 14, 23, nv[0])
    c.rect(4, 24, 14, 27, st[3])
    c.hline(5, 13, 25, st[2])

    # Right Bench
    c.outline_rect(38, 5, 45, 28, bl[2], nv[0])
    c.rect(39, 6, 44, 10, wh[5])
    c.hline(39, 44, 6, wh[6])
    c.hline(39, 44, 10, bl[4])
    c.hline(39, 44, 13, nv[1])
    # 8px Deep 3/4 Cushioned Seat Deck (x=32..44, y=14..21)
    c.outline_rect(32, 13, 44, 28, bl[2], nv[0])
    c.rect(33, 14, 43, 21, bl[4])
    c.hline(33, 43, 14, bl[5])
    c.vline(33, 14, 21, bl[5])  # curved knee bolster highlight facing table
    c.hline(33, 43, 17, bl[2])
    c.hline(33, 43, 18, bl[5])
    c.hline(33, 43, 21, bl[5])
    c.hline(33, 43, 22, bl[2])
    c.hline(33, 43, 23, nv[0])
    c.rect(33, 24, 43, 27, st[3])
    c.hline(34, 42, 25, st[2])

    # Central Table Brushed-Steel Pedestal Leg & Floor Base Plate
    c.rect(22, 22, 25, 27, st[4])
    c.vline(22, 22, 27, st[5])
    c.vline(25, 22, 27, st[2])
    c.hline(19, 28, 27, st[5])

    # Class A 9px Deep 3/4 Rectangular Wood-Grain Tabletop (x=13..34, y=11..19)
    c.outline_rect(13, 10, 34, 21, cd[4], wd[0])
    c.rect(14, 11, 33, 19, cd[4])
    c.hline(14, 33, 11, cd[5])
    for gx, gy in [(16, 13), (17, 13), (25, 12), (26, 12), (19, 16), (20, 16), (28, 14)]:
        c.set(gx, gy, fw[4])
    c.hline(14, 33, 19, cd[6])  # 1px crisp front tabletop edge highlight
    c.hline(14, 33, 20, wd[3])  # front wooden apron
    c.hline(14, 33, 21, wd[0])  # under-table eave shadow

    # Props on the 3/4 Tabletop:
    # Two white ceramic coffee cups
    c.rect(16, 12, 18, 14, wh[6])
    c.set(17, 12, wd[1])
    c.rect(29, 15, 31, 17, wh[6])
    c.set(30, 15, wd[1])
    # Colorful Ekiben / snack box in center
    c.rect(21, 12, 26, 15, rd[3])
    c.rect(22, 13, 23, 14, wh[6])
    c.rect(24, 13, 25, 14, yl[4])
    # Pair of KTX train tickets
    c.rect(16, 16, 19, 17, wh[6])
    c.set(16, 16, bl[4])
    c.set(19, 17, bl[4])

    return c.save("mo2k-c12-train-table-4p")


# ---------------------------------------------------------------------------
# 5. mo2k-c12-sleeper-berth-2 (3x3 = 48x48, Class A)
# Cozy night-train sleeper compartment twin bunk berths with crisp navy blankets,
# reading lamps, and folding ladder
# ---------------------------------------------------------------------------
def gen_sleeper_berth_2() -> Image.Image:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    cm = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["steel"]

    # Ground shadow
    c.rect(4, 44, 45, 46, P["asphalt"][0])

    # Outer Mahogany Sleeper Compartment Frame (x=3..44, y=2..44 — strictly vertical walls!)
    c.outline_rect(3, 2, 44, 44, dw[2], dw[0])

    # Class A 6px Deep 3/4 Compartment Crown / Top Roof Deck (y=3..8)
    c.rect(4, 3, 43, 8, wd[4])
    c.hline(4, 43, 3, cd[5])
    c.hline(5, 42, 4, cd[4])
    c.vline(16, 3, 7, wd[3])
    c.vline(31, 3, 7, wd[3])
    # Brass corner inlay accents on crown
    c.hline(5, 7, 7, yl[4])
    c.hline(40, 42, 7, yl[4])
    c.hline(4, 43, 8, cd[6])  # 1px crisp front crown edge
    c.hline(4, 43, 9, dw[0])  # 1px eave shadow

    # Vertical wooden side bulkhead pillars (x=4..6 and x=41..43)
    c.rect(4, 10, 6, 43, wd[3])
    c.vline(4, 10, 43, cd[4])
    c.vline(6, 10, 43, dw[1])
    c.rect(41, 10, 43, 43, wd[3])
    c.vline(41, 10, 43, cd[4])
    c.vline(43, 10, 43, dw[1])

    # --- UPPER BUNK BERTH (y=10..24) ---
    c.rect(7, 10, 40, 15, dw[2])
    c.hline(7, 40, 10, dw[1])
    # Warm amber reading sconce lamp on left wall (x=9..11, y=11..13)
    c.rect(9, 11, 11, 13, og[3])
    c.rect(9, 11, 10, 12, yl[5])
    c.set(12, 12, dw[3])  # warm wall glow
    # Night-train small curtained window in upper alcove (x=21..32, y=10..14)
    c.outline_rect(21, 10, 32, 14, nv[1], dw[0])
    c.set(25, 11, yl[5])
    c.set(28, 12, wh[6])
    c.rect(22, 11, 23, 13, cm[4])
    c.rect(30, 11, 31, 13, cm[4])

    # Upper Bunk 6px Deep 3/4 Mattress Top Plane (y=15..20)
    c.rect(7, 15, 40, 20, nv[3])
    # Plump white pillow on left
    c.rect(8, 15, 14, 19, wh[5])
    c.hline(8, 13, 15, wh[6])
    c.vline(8, 15, 18, wh[6])
    c.hline(8, 14, 19, cw[3])
    # Turned-down crisp white sheet collar
    c.rect(15, 15, 17, 20, wh[6])
    c.vline(17, 15, 20, cw[4])
    # Navy sleeper blanket with quilted folds & gold hotel stripe
    c.rect(18, 15, 40, 20, nv[3])
    c.hline(18, 39, 16, nv[4])
    for qx in (22, 27, 34):
        c.vline(qx, 16, 19, nv[2])
    c.hline(18, 39, 18, yl[4])
    c.hline(7, 40, 20, nv[4])
    # Upper safety guard rail
    c.hline(17, 28, 18, st[6])
    c.vline(17, 18, 20, st[4])
    c.vline(28, 18, 20, st[4])
    # Upper bunk timber fascia board & deep under-bunk eave shadow (y=21..24)
    c.rect(7, 21, 40, 23, cd[3])
    c.hline(7, 40, 21, cd[5])
    c.hline(7, 40, 23, wd[2])
    c.hline(7, 40, 24, dw[0])

    # --- LOWER BUNK BERTH (y=25..43) ---
    c.rect(7, 25, 40, 30, dw[1])
    # Lower warm amber reading lamp
    c.rect(9, 26, 11, 28, og[3])
    c.rect(9, 26, 10, 27, yl[5])
    c.set(12, 27, dw[2])
    # Small magazine/water shelf on back wall
    c.rect(22, 27, 28, 29, wd[3])
    c.hline(23, 27, 26, bl[4])

    # Lower Bunk 7px Deep 3/4 Mattress Top Plane (y=30..36)
    c.rect(7, 30, 40, 36, nv[3])
    c.rect(8, 30, 14, 35, wh[5])
    c.hline(8, 13, 30, wh[6])
    c.vline(8, 30, 34, wh[6])
    c.hline(8, 14, 35, cw[3])
    c.rect(15, 30, 17, 36, wh[6])
    c.vline(17, 30, 36, cw[4])
    c.rect(18, 30, 40, 36, nv[3])
    c.hline(18, 39, 31, nv[4])
    for qx in (22, 27, 34):
        c.vline(qx, 31, 35, nv[2])
    c.hline(18, 39, 34, yl[4])
    c.hline(7, 40, 36, nv[4])

    # Lower bunk wooden front apron & under-berth luggage drawers (y=37..43)
    c.rect(7, 37, 40, 43, cd[3])
    c.hline(7, 40, 37, cd[5])
    c.hline(7, 40, 38, wd[2])
    for dx0, dx1 in [(9, 19), (21, 29)]:
        c.outline_rect(dx0, 39, dx1, 42, dw[2], dw[0])
        c.hline(dx0 + 3, dx1 - 3, 40, yl[4])

    # --- FOLDING ALUMINUM BUNK LADDER (x=31..37, y=19..44) ---
    c.vline(33, 21, 43, dw[0])
    c.vline(38, 21, 43, dw[0])
    c.vline(31, 19, 44, st[6])
    c.vline(32, 19, 44, st[3])
    c.vline(36, 19, 44, st[6])
    c.vline(37, 19, 44, st[3])
    c.set(31, 19, yl[4])
    c.set(36, 19, yl[4])
    for ry in (23, 28, 33, 38, 42):
        c.hline(32, 36, ry, st[6])
        c.hline(32, 36, ry + 1, st[2])

    return c.save("mo2k-c12-sleeper-berth-2")


# ---------------------------------------------------------------------------
# 6. mo2k-c12-train-cab-desk (3x2 = 48x32, Class B)
# Train driver cockpit dashboard fitted with master throttle lever,
# glowing speedometers, signal screen, and horn switch
# ---------------------------------------------------------------------------
def gen_train_cab_desk() -> Image.Image:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    gn = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    og = P["orange"]
    bl = P["blue"]
    tl = P["teal"]
    wh = P["white"]

    # Ground shadow
    c.rect(4, 28, 45, 30, P["asphalt"][0])

    # Main Console Base & Knee Well Solid Backing (x=3..44, y=9..28)
    c.outline_rect(3, 9, 44, 28, kr[3], kr[0])

    # --- CLASS B SLIM UPPER COCKPIT DISPLAYS & GAUGE HOOD (y=3..10) ---
    # 1) Left ATC / Signal LCD Screen (x=5..16, y=3..10) — physically slim 1px top bezel!
    c.outline_rect(5, 3, 16, 10, gl[0], kr[0])
    c.hline(6, 15, 3, kr[5])  # 1px slim top bezel
    c.rect(7, 5, 8, 8, gn[4])
    c.set(7, 5, gn[5])
    c.hline(10, 14, 5, tl[5])
    c.hline(10, 13, 7, yl[4])
    c.hline(10, 14, 8, bl[4])

    # 2) Center Dual Speedometer & Brake Pressure Binnacle (x=18..30, y=4..10) — low 2px glare hood
    c.outline_rect(18, 4, 30, 10, kr[1], kr[0])
    c.hline(19, 29, 4, kr[5])
    c.hline(19, 29, 5, kr[3])
    # Left Speedometer Dial
    c.rect(19, 6, 23, 9, P["ink"][0])
    c.hline(20, 22, 6, tl[5])
    c.set(19, 7, tl[4])
    c.set(23, 7, yl[4])
    c.set(21, 8, rd[4])
    c.set(22, 7, rd[5])
    # Right Brake Pressure Dial
    c.rect(25, 6, 29, 9, P["ink"][0])
    c.hline(26, 28, 6, wh[6])
    c.set(25, 7, gn[4])
    c.set(29, 7, rd[4])
    c.set(27, 8, og[4])
    c.set(27, 7, yl[5])

    # 3) Right Platform CCTV Slim Monitor (x=32..42, y=4..10) — 1px slim top bezel!
    c.outline_rect(32, 4, 42, 10, gl[1], kr[0])
    c.hline(33, 41, 4, kr[5])
    c.rect(33, 5, 36, 7, gl[4])
    c.rect(38, 5, 41, 7, gl[3])
    c.rect(33, 8, 36, 9, st[4])
    c.rect(38, 8, 41, 9, tl[3])
    c.set(34, 5, wh[6])

    # --- CLASS B DEEP 8px 3/4 CONTROL DESK TOP DECK (y=11..18) ---
    c.rect(4, 11, 43, 18, kr[4])
    c.hline(4, 43, 11, kr[5])
    c.vline(16, 11, 18, kr[2])
    c.vline(31, 11, 18, kr[2])

    # Left bay: Master Throttle / Brake T-Handle Lever (x=6..14, y=11..17)
    c.rect(7, 12, 13, 17, kr[1])  # notched quadrant slot
    for ny in (13, 15, 17):
        c.set(7, ny, st[5])
    # Chrome lever shaft + crisp T-bar grip casting 1px drop shadow
    c.rect(10, 13, 11, 17, st[6])
    c.vline(12, 14, 17, kr[0])
    c.hline(7, 13, 12, rd[4])
    c.hline(7, 13, 13, kr[1])
    c.hline(8, 12, 12, rd[5])

    # Center bay: Illuminated switches, Brass Horn Lever & Emergency Mushroom Stop
    for lx, lc in [(18, gn[5]), (20, gn[4]), (22, yl[5]), (24, bl[4]), (26, wh[6])]:
        c.set(lx, 12, lc)
        c.set(lx, 13, kr[2])
    # Brass/Amber Horn Switch Paddle (x=18..22, y=15..17)
    c.rect(18, 15, 22, 17, kr[2])
    c.rect(19, 15, 21, 16, yl[5])
    c.set(20, 16, og[4])
    # Red Emergency Stop Mushroom Button on Yellow Collar (x=26..29, y=14..17)
    c.rect(26, 14, 29, 17, yl[4])
    c.rect(27, 14, 28, 16, rd[4])
    c.set(27, 14, rd[5])

    # Right bay: Driver Timetable Clipboard & Radio Handset (x=33..42)
    c.rect(33, 12, 38, 17, wh[5])
    c.hline(34, 37, 12, st[4])
    c.hline(34, 37, 14, bl[3])
    c.hline(34, 36, 16, kr[3])
    c.rect(40, 12, 42, 17, kr[1])
    c.vline(40, 12, 16, kr[3])
    c.set(41, 13, gn[4])

    # Crisp 1px desk front edge highlight (y=18) + 1px overhang shadow (y=19)
    c.hline(4, 43, 18, st[5])
    c.hline(4, 43, 19, kr[0])

    # --- LOWER FRONT CABINET PEDESTALS & DRIVER KNEE WELL (y=20..28) ---
    c.rect(4, 20, 16, 27, st[2])
    c.vline(4, 20, 27, st[4])
    for vy in (22, 24, 26):
        c.hline(6, 14, vy, kr[1])
    c.hline(4, 16, 27, yl[4])

    c.rect(17, 20, 30, 28, kr[1])
    c.hline(17, 30, 20, kr[0])
    c.rect(21, 26, 26, 27, st[4])
    c.hline(21, 26, 26, st[5])

    c.rect(31, 20, 43, 27, st[2])
    c.outline_rect(33, 21, 41, 26, st[3], kr[1])
    c.vline(34, 23, 24, st[5])
    c.set(39, 22, yl[4])
    c.hline(31, 43, 27, yl[4])

    return c.save("mo2k-c12-train-cab-desk")


# ---------------------------------------------------------------------------
# 7. mo2k-c12-airline-galley (3x3 = 48x48, Class A)
# Compact brushed-aluminum aircraft cabin galley housing coffee makers,
# meal ovens, and rolling beverage service cart
# ---------------------------------------------------------------------------
def gen_airline_galley() -> Image.Image:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]

    # Ground shadow
    c.rect(4, 44, 45, 46, P["asphalt"][0])

    # Main Brushed-Aluminum Aircraft Galley Bulkhead Body (x=3..44, y=2..44 — strictly vertical walls!)
    c.outline_rect(3, 2, 44, 44, st[4], st[0])

    # Class A 6px Deep 3/4 Brushed-Aluminum Galley Top Crown (y=3..8)
    c.rect(4, 3, 43, 8, st[5])
    c.hline(4, 43, 3, cw[5])
    c.hline(5, 42, 4, cw[4])
    for sx in (15, 28):
        c.vline(sx, 3, 7, st[4])
    c.hline(4, 43, 8, wh[6])  # 1px crisp front aluminum edge
    c.hline(4, 43, 9, st[1])  # 1px eave shadow

    # Vertical extruded aluminum outer pillars (x=4..5 and x=42..43)
    c.rect(4, 10, 5, 43, cw[4])
    c.vline(4, 10, 43, cw[5])
    c.rect(42, 10, 43, 43, st[3])

    # --- UPPER ROW: 4 Atlas Aviation Standard Latch Containers (y=10..17, x=6..41) ---
    locker_ranges = [(6, 14), (15, 23), (24, 32), (33, 41)]
    for idx, (lx0, lx1) in enumerate(locker_ranges):
        c.outline_rect(lx0, 10, lx1, 17, cw[4], st[1])
        c.hline(lx0 + 1, lx1 - 1, 11, cw[5])
        c.vline(lx0 + 1, 11, 16, cw[5])
        mid = (lx0 + lx1) // 2
        c.set(mid, 14, rd[4] if idx % 2 == 0 else bl[4])
        c.set(mid + 1, 14, st[2])
        c.hline(lx0 + 2, lx0 + 4, 12, nv[3])

    # --- MIDDLE BAY: Dual Coffee Makers (left) + Convection Meal Ovens (right) (y=18..26) ---
    c.rect(6, 18, 41, 26, kr[1])
    c.hline(6, 41, 18, kr[0])

    # Left recess (x=6..19): Twin Aviation Coffee Brewers & Thermal Carafes
    c.outline_rect(7, 19, 18, 25, st[2], kr[0])
    c.rect(8, 19, 17, 21, st[4])
    c.set(9, 20, gn[4])
    c.set(11, 20, og[4])
    c.set(14, 20, gn[4])
    c.set(16, 20, rd[4])
    for px in (8, 13):
        c.rect(px, 22, px + 3, 25, st[5])
        c.vline(px + 1, 23, 25, wh[6])  # chrome pot specular highlight
        c.hline(px, px + 3, 22, og[4] if px == 8 else kr[2])
        c.vline(px + 3, 23, 24, kr[1])

    # Right bay (x=20..41): Pair of Brushed-Steel Aircraft Convection Meal Ovens
    for ox0, ox1 in [(20, 30), (31, 41)]:
        c.outline_rect(ox0, 19, ox1, 25, st[4], st[0])
        c.hline(ox0 + 1, ox1 - 1, 19, cw[4])
        c.rect(ox0 + 2, 21, ox1 - 3, 24, kr[1])
        c.rect(ox0 + 3, 22, ox1 - 4, 23, og[4])
        c.set(ox0 + 3, 22, yl[5])
        c.set(ox1 - 2, 20, gn[5])
        c.vline(ox1 - 2, 22, 24, wh[6])

    # --- PROTRUDING STAINLESS GALLEY WORK COUNTER LEDGE (y=27..29) ---
    c.hline(5, 42, 27, cw[5])
    c.hline(5, 42, 28, wh[6])
    c.hline(5, 42, 29, st[2])
    c.hline(6, 41, 30, kr[0])

    # --- LOWER TROLLEY STOWAGE BAYS: 3 Aircraft Meal/Beverage Carts (y=31..45) ---
    c.vline(17, 30, 43, st[4])
    c.vline(29, 30, 43, kr[0])  # cast shadow beside pulled-out 3rd cart
    for cx0, cx1 in [(6, 16), (18, 28)]:
        c.outline_rect(cx0, 31, cx1, 43, cw[3], st[1])
        c.hline(cx0 + 1, cx1 - 1, 32, bl[3])
        c.hline(cx0 + 1, cx1 - 1, 33, bl[4])
        mid = (cx0 + cx1) // 2
        c.rect(mid, 35, mid + 1, 39, st[2])
        c.set(mid, 35, rd[4])
        c.set(cx0 + 2, 30, rd[4])
        c.set(cx1 - 2, 30, rd[4])
        c.set(cx0 + 2, 43, kr[1])
        c.set(cx1 - 2, 43, kr[1])

    # Bay 3 (x=30..41): Pulled-forward Rolling Beverage Service Cart showing 5px 3/4 Top Tray!
    c.outline_rect(30, 30, 41, 45, cw[4], st[0])
    c.rect(31, 30, 40, 34, st[5])
    c.hline(31, 40, 30, cw[5])
    c.set(32, 32, rd[4])
    c.set(34, 32, bl[4])
    c.set(36, 32, og[4])
    c.set(38, 32, wh[6])
    c.hline(31, 40, 34, wh[6])  # crisp front edge of pulled-out cart top
    c.hline(31, 40, 35, bl[4])
    c.rect(35, 37, 36, 41, st[2])
    c.set(35, 37, rd[4])
    c.rect(31, 44, 33, 45, kr[1])
    c.set(31, 44, rd[4])
    c.rect(38, 44, 40, 45, kr[1])
    c.set(40, 44, gn[4])

    return c.save("mo2k-c12-airline-galley")


# ---------------------------------------------------------------------------
# 8. mo2k-c12-flight-meal-cart (2x2 = 32x32, Class A)
# Slim rolling aircraft aisle service cart topped with orange juice pitcher,
# coffee pot, mini cups, and snack baskets
# ---------------------------------------------------------------------------
def gen_flight_meal_cart() -> Image.Image:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    cd = P["cedar"]

    # Ground shadow
    c.rect(5, 28, 28, 30, P["asphalt"][0])

    # Main Aircraft Service Trolley Body (x=5..26, y=7..27 — strictly vertical aluminum body!)
    c.outline_rect(5, 7, 26, 27, cw[4], st[0])

    # Class A 6px Deep 3/4 Top Service Tray & Push Handles (y=7..12)
    c.rect(6, 7, 25, 12, st[4])
    c.hline(6, 25, 7, cw[5])
    c.rect(5, 6, 6, 12, cw[5])
    c.vline(5, 6, 12, st[1])
    c.rect(25, 6, 26, 12, cw[4])
    c.vline(26, 6, 12, st[0])

    # Rich Beverage & Snack Items sitting on the 3/4 Top Tray:
    # 1) Clear Orange Juice Pitcher on left (x=7..10, y=3..10)
    c.outline_rect(7, 3, 10, 10, og[4], st[1])
    c.hline(7, 10, 3, wh[6])
    c.hline(8, 9, 4, cw[5])
    c.rect(8, 5, 9, 9, og[4])
    c.set(8, 6, yl[4])
    c.vline(6, 5, 8, cw[4])

    # 2) Airline Dark Thermal Coffee Pot (x=12..15, y=3..10)
    c.outline_rect(12, 3, 15, 10, kr[2], kr[0])
    c.hline(12, 15, 3, rd[4])
    c.vline(13, 4, 9, kr[4])
    c.hline(12, 15, 7, st[5])
    c.vline(16, 5, 8, kr[1])

    # 3) Stack of White Mini Paper Cups (x=17..19, y=5..10)
    c.rect(17, 5, 19, 10, wh[5])
    c.hline(17, 19, 5, wh[6])
    c.vline(17, 5, 10, wh[6])
    c.hline(17, 19, 7, bl[4])
    c.hline(17, 19, 9, bl[4])

    # 4) Snack Basket with colorful foil packets (x=20..24, y=5..11)
    c.outline_rect(20, 6, 24, 11, cd[4], P["wood"][1])
    c.hline(21, 23, 7, cd[5])
    c.rect(21, 4, 22, 6, rd[4])
    c.set(21, 4, yl[5])
    c.rect(23, 5, 24, 6, bl[4])

    # Crisp 1px front aluminum tray rim (y=12) + blue bumper moulding (y=13) + eave shadow (y=14)
    c.hline(6, 25, 12, wh[6])
    c.hline(5, 26, 13, bl[3])
    c.hline(6, 25, 13, bl[4])
    c.hline(6, 25, 14, st[1])

    # Vertical Brushed-Aluminum Cart Door & Atlas Meal-Tray Drawers (y=15..26)
    c.vline(6, 15, 26, cw[5])
    c.vline(25, 15, 26, st[3])
    # Dual airline livery stripe + crisp white wing emblem
    c.hline(7, 24, 15, bl[4])
    c.hline(7, 24, 16, tl[4])
    c.hline(9, 11, 15, wh[6])
    c.set(10, 16, wh[6])
    # Brushed ribbed aluminum drawer fronts
    c.rect(7, 17, 24, 26, cw[4])
    for dy in (18, 21, 24):
        c.hline(8, 23, dy, cw[5])
        c.hline(8, 23, dy + 1, cw[3])
    # Center aviation vertical slam-latch with red lock tab
    c.rect(14, 18, 17, 23, st[2])
    c.rect(15, 19, 16, 22, kr[1])
    c.set(15, 18, rd[4])
    c.set(16, 21, wh[6])
    c.hline(5, 26, 27, kr[2])

    # Twin Heavy-Duty Swivel Caster Wheels with Red Stop / Green Go Brake Pedals (y=28..30)
    c.rect(6, 28, 9, 30, kr[1])
    c.set(7, 29, st[4])
    c.set(6, 28, rd[4])
    c.rect(22, 28, 25, 30, kr[1])
    c.set(23, 29, st[4])
    c.set(25, 28, gn[4])

    return c.save("mo2k-c12-flight-meal-cart")


# ---------------------------------------------------------------------------
# 9. mo2k-c12-train-snack-bar (3x2 = 48x32, Class A)
# Cozy dining-car mini snack bar counter stocked with bento boxes,
# coffee brewer, and hanging wine glasses
# ---------------------------------------------------------------------------
def gen_train_snack_bar() -> Image.Image:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cm = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gn = P["green"]

    # Ground shadow
    c.rect(3, 28, 46, 30, P["asphalt"][0])

    # Continuous Dining-Car Back Bar Frame & Counter Body (x=2..45, y=2..28 -> strictly vertical walls!)
    c.outline_rect(2, 2, 45, 28, dw[2], dw[0])

    # Class A 4px 3/4 Overhead Mahogany & Brass Glassware Canopy (y=2..5)
    c.rect(3, 2, 44, 5, wd[4])
    c.hline(3, 44, 2, cd[5])
    c.hline(3, 44, 5, yl[4])  # polished brass front rail
    c.hline(3, 44, 6, dw[0])  # canopy eave shadow

    # Warm wood-paneled back bar wall behind counter (y=7..13)
    c.rect(3, 7, 44, 13, dw[3])
    for wx in range(8, 42, 7):
        c.vline(wx, 7, 13, dw[2])

    # Hanging Crystal Wine Glasses upside-down under canopy (x=31..42, y=6..9 — clean clearance above beer tap!)
    for gx in (32, 36, 40):
        c.set(gx, 6, yl[3])
        c.set(gx, 7, cw[5])
        c.hline(gx - 1, gx + 1, 8, gl[5])
        c.set(gx - 1, 9, wh[6])
        c.set(gx + 1, 9, gl[4])

    # --- CLASS A 6px DEEP 3/4 CREAM-MARBLE BAR COUNTERTOP (y=13..18) ---
    c.rect(3, 13, 44, 18, cm[5])
    c.hline(3, 44, 13, cm[4])
    c.hline(3, 44, 14, cm[6])
    c.hline(3, 44, 18, wh[6])  # crisp 1px front marble edge
    c.hline(3, 44, 19, yl[4])  # warm brass bullnose trim
    c.hline(3, 44, 20, dw[0])  # deep eave shadow under counter

    # Countertop Props & Appliances:
    # 1) Left: Commercial Espresso / Coffee Brewer (x=5..14, y=7..16)
    c.outline_rect(5, 7, 14, 16, st[4], kr[0])
    c.rect(6, 7, 13, 9, st[5])
    c.set(7, 6, wh[6])
    c.set(11, 6, wh[6])
    c.hline(6, 13, 9, wh[6])
    c.rect(6, 10, 13, 13, kr[2])
    c.set(7, 11, rd[4])
    c.set(9, 11, wh[6])
    c.set(11, 11, gn[4])
    c.rect(8, 13, 11, 15, wh[6])
    c.hline(6, 13, 15, st[2])

    # 2) Center: Clear Glass Bento & Ekiben Display Case (x=16..30, y=9..17)
    c.outline_rect(16, 9, 30, 17, gl[2], st[1])
    c.rect(17, 9, 29, 11, gl[5])
    c.hline(17, 29, 9, wh[6])
    c.hline(17, 29, 11, gl[6])
    # Upper shelf bentos
    c.rect(18, 12, 21, 13, rd[4])
    c.set(19, 12, wh[6])
    c.rect(23, 12, 26, 13, yl[4])
    c.set(24, 12, gn[4])
    c.rect(27, 12, 28, 13, og[4])
    c.hline(17, 29, 14, st[5])
    # Lower shelf bentos
    c.rect(18, 15, 22, 16, cd[5])
    c.set(19, 15, rd[3])
    c.set(21, 15, gn[4])
    c.rect(24, 15, 28, 16, rd[3])
    c.set(25, 15, wh[6])
    c.set(27, 15, yl[5])

    # 3) Right: Polished Brass Draft Beer Tap & Frothy Mug on Forward Counter (x=33..42, y=11..17)
    c.rect(33, 15, 42, 17, st[3])
    c.vline(35, 11, 15, yl[4])
    c.hline(34, 37, 11, yl[5])
    c.set(34, 10, kr[1])
    c.rect(39, 13, 41, 16, yl[4])
    c.vline(39, 13, 16, yl[5])
    c.hline(39, 41, 12, wh[6])

    # --- FRONT PULLMAN RIBBED WALNUT COUNTER PANELING (y=21..28) ---
    c.rect(3, 21, 44, 27, wd[3])
    for sx in range(4, 44, 3):
        c.vline(sx, 21, 26, cd[3])
        c.vline(sx + 1, 21, 26, wd[2])
    c.outline_rect(20, 22, 27, 25, dw[2], yl[3])
    c.hline(22, 25, 23, yl[5])
    c.hline(3, 44, 27, yl[4])
    c.hline(3, 44, 28, wd[0])

    return c.save("mo2k-c12-train-snack-bar")


# ---------------------------------------------------------------------------
# 10. mo2k-c12-firstclass-suite (3x2 = 48x32, Class B)
# Luxurious cream-and-champagne airline first-class lie-flat pod seat
# with slim personal cinema screen and champagne flute
# ---------------------------------------------------------------------------
def gen_firstclass_suite() -> Image.Image:
    c = Canvas(48, 32)
    cm = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    cd = P["cedar"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    kr = P["kuro"]

    # Ground shadow
    c.rect(3, 28, 46, 30, P["asphalt"][0])

    # Outer Enclosed First-Class Privacy Pod Shell (x=2..45, y=3..28 — strictly vertical outer shell walls!)
    c.outline_rect(2, 3, 45, 28, cm[4], cm[0])

    # Class B Base Shell: 5px Deep 3/4 Champagne-Cream Rear Suite Partition Cap (y=3..7)
    c.rect(3, 3, 44, 7, cm[5])
    c.hline(3, 44, 3, cm[6])
    c.hline(4, 43, 4, wh[5])
    c.hline(3, 44, 7, yl[4])  # brushed champagne-gold rim

    # Warm Champagne & Acoustic Fluted Walnut Rear Suite Wall (x=5..42, y=8..17)
    c.rect(5, 8, 42, 17, kn[4])
    c.hline(5, 42, 8, cm[3])
    for wx in range(20, 29, 2):
        c.vline(wx, 8, 13, cd[5])  # warm walnut wood feature panel behind credenza

    # Plush Royal-Navy First-Class Cabin Carpet on Suite Floor (x=5..42, y=18..27)
    c.rect(5, 18, 42, 27, nv[1])

    # Left & Right Outer Privacy Wing Walls (x=3..5 and x=42..44)
    c.rect(3, 4, 5, 27, cm[5])
    c.vline(3, 4, 27, cm[6])
    c.vline(5, 8, 27, yl[3])
    c.rect(42, 4, 44, 27, cm[4])
    c.vline(42, 8, 27, yl[3])

    # --- LEFT ZONE: Plush Quilted Cream Leather Lie-Flat Armchair (x=6..19, y=6..24) ---
    c.outline_rect(6, 6, 19, 24, kn[4], cm[1])
    # 4px 3/4 Headrest Top Cap (y=6..9)
    c.rect(7, 6, 18, 9, cm[6])
    c.hline(8, 17, 7, wh[6])
    # Diamond-tufted cream leather backrest (y=10..15)
    c.rect(7, 10, 18, 15, cm[5])
    c.rect(9, 10, 16, 12, wh[6])  # plump feather pillow
    for tx in (9, 12, 15):
        c.set(tx, 14, cm[2])
    # Deep 6px 3/4 Lie-Flat Seat & Legrest Cushion Plane (y=16..21)
    c.rect(7, 16, 19, 21, cm[5])
    c.hline(7, 18, 16, cm[3])
    c.rect(8, 17, 18, 20, cm[6])
    for tx in (10, 14):
        c.set(tx, 18, kn[2])
    c.hline(7, 18, 21, wh[6])  # front cushion crown
    # Front leg-rest base & warm gold ambient floor-glow LED strip (y=22..24)
    c.rect(7, 22, 18, 23, cm[3])
    c.hline(7, 18, 24, yl[5])

    # --- CENTER ZONE: Walnut & Cream Cocktail Credenza Console + Champagne Flute (x=20..27, y=13..24) ---
    c.outline_rect(20, 13, 27, 24, cd[4], cd[1])
    # 5px 3/4 Polished Marble-Inlaid Credenza Top (y=13..17)
    c.rect(21, 13, 26, 17, cm[6])
    c.hline(21, 26, 17, yl[4])
    # Front walnut drawer panel (y=18..23)
    c.rect(21, 18, 26, 23, cd[3])
    c.hline(22, 25, 20, yl[4])
    # Sparkling Tall Champagne Flute on console (x=22..23, y=9..15)
    c.outline_rect(21, 8, 24, 15, cd[4], cd[2])  # subtle alcove backing frame
    c.rect(22, 8, 23, 9, wh[6])    # crystal flute rim
    c.rect(22, 10, 23, 12, yl[5])  # golden champagne
    c.set(23, 11, yl[4])
    c.set(22, 13, cw[5])           # delicate crystal stem
    c.hline(22, 23, 14, wh[6])     # crystal base on marble
    # Warm glowing pleated suite table lamp (x=25..26, y=9..14)
    c.rect(25, 9, 26, 11, wh[6])
    c.hline(25, 26, 11, yl[5])
    c.rect(25, 12, 26, 14, yl[4])

    # --- RIGHT ZONE: Class B Slim Personal 4K Cinema OLED Screen + Padded Ottoman (x=29..41) ---
    # 1) Physically Slim 1px-Bezel Personal Cinema Widescreen (x=29..41, y=6..14)
    c.outline_rect(29, 6, 41, 14, gl[1], kr[0])
    c.hline(30, 40, 6, yl[4])  # 1px slim champagne-anodized top bezel
    c.rect(30, 7, 40, 9, bl[4])
    c.hline(30, 40, 7, bl[3])
    c.hline(30, 40, 10, og[4])
    c.hline(30, 40, 11, yl[4])
    c.rect(32, 8, 35, 9, wh[6])
    c.rect(30, 12, 40, 13, nv[2])

    # 2) Matching Cream Leather Foot Ottoman below screen (x=29..41, y=17..24)
    c.outline_rect(29, 17, 41, 24, cm[3], cm[1])
    c.rect(30, 17, 40, 21, cm[5])
    c.hline(30, 40, 17, cm[6])
    c.hline(30, 40, 21, wh[6])
    c.rect(31, 22, 39, 23, dw[2])
    c.hline(31, 39, 24, yl[4])

    # Front Low Suite Sliding Privacy Door Walls & Center Entrance Threshold (y=25..28)
    c.rect(3, 25, 18, 28, cm[4])
    c.hline(3, 18, 25, yl[4])
    c.hline(3, 18, 26, cm[5])
    c.hline(3, 18, 28, cm[0])

    c.rect(28, 25, 44, 28, cm[4])
    c.hline(28, 44, 25, yl[4])
    c.hline(28, 44, 26, cm[5])
    c.hline(28, 44, 28, cm[0])

    c.rect(19, 25, 27, 27, nv[2])
    c.hline(19, 27, 28, yl[3])

    return c.save("mo2k-c12-firstclass-suite")


ITEMS = [
    ("mo2k-c12-metro-seat-row", "4x2 Class A", gen_metro_seat_row),
    ("mo2k-c12-metro-priority-st", "2x2 Class A", gen_metro_priority_st),
    ("mo2k-c12-ktx-recline-pair", "2x2 Class A", gen_ktx_recline_pair),
    ("mo2k-c12-train-table-4p", "3x2 Class A", gen_train_table_4p),
    ("mo2k-c12-sleeper-berth-2", "3x3 Class A", gen_sleeper_berth_2),
    ("mo2k-c12-train-cab-desk", "3x2 Class B", gen_train_cab_desk),
    ("mo2k-c12-airline-galley", "3x3 Class A", gen_airline_galley),
    ("mo2k-c12-flight-meal-cart", "2x2 Class A", gen_flight_meal_cart),
    ("mo2k-c12-train-snack-bar", "3x2 Class A", gen_train_snack_bar),
    ("mo2k-c12-firstclass-suite", "3x2 Class B", gen_firstclass_suite),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]):
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 292
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 -- c12_b08 (Transit & Cabin Interiors 10) -- 4x QA Preview (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for i, (item_id, meta, img) in enumerate(rendered):
        col = i % cols
        row = i // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(44, 41, 58, 255),
            outline=(84, 76, 104, 255),
        )

        # 1x actual size inset cleanly in top header strip of card (never overlaps 4x stage!)
        ix = cx + cell_w - img.width - 14
        iy = cy + 10
        draw.rectangle([ix - 3, iy - 2, ix + img.width + 2, iy + img.height + 2], fill=(34, 31, 46, 255))
        sheet.alpha_composite(img, (ix, iy))
        draw.text((cx + 12, cy + 12), f"#{i+1:02d} (1x ->)", fill=(164, 172, 190, 255), font=font)

        # Checkerboard stage at 4x
        sw, sh = img.width * 4, img.height * 4
        sx = cx + (cell_w - sw) // 2
        sy = cy + 56 + (192 - sh) // 2

        for ty in range(0, sh, 16):
            for tx in range(0, sw, 16):
                chk = (58, 55, 74, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 47, 65, 255)
                draw.rectangle(
                    [sx + tx, sy + ty, sx + min(sw, tx + 16) - 1, sy + min(sh, ty + 16) - 1],
                    fill=chk,
                )

        for gx in range(0, sw + 1, 64):
            draw.line([sx + gx, sy, sx + gx, sy + sh], fill=(92, 86, 114, 255))
        for gy in range(0, sh + 1, 64):
            draw.line([sx, sy + gy, sx + sw, sy + gy], fill=(92, 86, 114, 255))

        scaled = img.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(scaled, (sx, sy))

        short_id = item_id.replace("mo2k-c12-", "")
        draw.text((cx + 12, cy + cell_h - 36), short_id, fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx + 12, cy + cell_h - 20),
            f"{meta} ({img.width}x{img.height}px)",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    rendered = []
    for item_id, meta, fn in ITEMS:
        img = fn()
        rendered.append((item_id, meta, img))
    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
