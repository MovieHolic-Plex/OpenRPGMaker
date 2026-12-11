#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b01.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b01
Title: 강호 객잔 1층 홀·주방 카운터·술항아리 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w02-inn-cnt — 64x32px (4x2, Class A)
# 객잔 장궤(주인) 목재 계산 카운터·주판 — Warm timber innkeeper counter with
# brass abacus, ledger, and hanging key board.
# ---------------------------------------------------------------------------
def make_inn_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow along 4-tile tavern counter footprint
    c.rect(3, 29, 60, 30, kur[0])
    c.hline(5, 58, 31, kur[1])

    # --- Counter Front Vertical Body & Wainscot Panelling (x=3..60, y=16..29) ---
    c.rect(3, 16, 60, 29, dwd[0])

    # Corner & divider stiles (4 vertical structural posts: x=3..5, 21..23, 39..41, 58..60)
    for sx in (3, 21, 39, 58):
        c.rect(sx, 17, sx + 2, 29, dwd[0])
        c.vline(sx + 1, 18, 28, cha[3] if sx < 45 else cha[2])
        # Brass corner/post rivet studs
        c.px(sx + 1, 19, org[4])
        c.px(sx + 1, 27, org[3])

    # Bottom heavy plinth rail (y=27..28) + recessed toe-kick shadow (y=29)
    c.hline(4, 59, 27, aka[3])
    c.hline(4, 59, 28, brk[1])
    for fx in (3, 21, 39, 58):
        c.rect(fx, 28, fx + 2, 29, dwd[0])
        c.px(fx + 1, 28, cha[3])

    # Three recessed carved rosewood wainscot panels (y=18..26)
    panels = [(6, 20), (24, 38), (42, 57)]
    for idx, (px0, px1) in enumerate(panels):
        # Outer recessed molding shadow
        c.frame(px0, 18, px1, 26, dwd[1])
        # Beveled warm rosewood frame
        c.hline(px0 + 1, px1 - 1, 19, aka[4])
        c.vline(px0 + 1, 19, 25, aka[4])
        c.hline(px0 + 1, px1 - 1, 25, brk[1])
        c.vline(px1 - 1, 19, 25, brk[1])
        # Inner field with subtle woodgrain
        for py in range(20, 25):
            for px in range(px0 + 2, px1 - 1):
                tone = aka[3] if (px + py) % 5 != 0 else brk[3]
                if py == 20 and px < (px0 + px1) // 2:
                    tone = cha[4]
                c.px(px, py, tone)
        # Carved auspicious brass/wood lozenge boss in each panel center
        mcx = (px0 + px1) // 2
        if idx == 1:
            # Central innkeeper emblem medallion (larger brass-inlaid coin motif)
            c.rect(mcx - 2, 20, mcx + 2, 24, dwd[1])
            c.rect(mcx - 1, 21, mcx + 1, 23, org[4])
            c.px(mcx - 1, 21, org[5])
            c.px(mcx, 22, dwd[0])  # square coin hole!
        else:
            c.rect(mcx - 1, 21, mcx + 1, 23, cha[5])
            c.px(mcx, 22, org[4])

    # --- 3/4 Broad Varnished Timber Countertop (x=1..62, y=7..17) ---
    c.rect(1, 7, 62, 17, dwd[0])
    c.px(1, 7, None)
    c.px(62, 7, None)

    # Top plank surface (y=8..14): warm honey-amber varnished planks
    for y in range(8, 15):
        for x in range(2, 62):
            # Subtle top-left to bottom-right warm timber sheen gradient
            grad = (62 - x) * 0.4 + (15 - y) * 2.2
            if grad > 28:
                col = cha[6]
            elif grad > 14:
                col = cha[5]
            else:
                col = cha[4]
            # Horizontal plank seam at y=11 and vertical joinery lines
            if y == 11:
                col = cha[3] if x % 2 == 0 else dwd[2]
            elif x in (16, 32, 48) and ((y < 11 and x != 32) or (y > 11 and x == 32)):
                col = cha[3]
            elif (x * 3 + y * 5) % 13 == 0:
                col = cha[6] if grad > 16 else cha[3]
            c.px(x, y, col)

    # Crisp top-left bevel highlight along back & left rim
    c.hline(2, 60, 8, cha[6])
    c.hline(3, 35, 8, cha[7])
    c.vline(2, 8, 14, cha[7])

    # Overhanging bullnose front counter lip (y=15..16) + under-lip shadow (y=17)
    c.hline(2, 61, 15, cha[6])
    c.hline(3, 42, 15, cha[7])
    c.hline(2, 61, 16, cha[3])
    c.hline(3, 60, 17, dwd[0])

    # --- Prop 1 (Left): Standing Countertop Hanging Room-Key Board (객실 열쇠판, x=3..15, y=1..14) ---
    # 3/4 sled feet resting on left end of countertop (y=12..14)
    c.hline(4, 15, 14, dwd[1])  # contact shadow on countertop
    c.rect(3, 12, 6, 13, dwd[0])
    c.px(4, 12, cha[5])
    c.rect(12, 12, 15, 13, dwd[0])
    c.px(13, 12, cha[5])

    # Upright dark rosewood key rack frame (x=4..14, y=2..13)
    c.rect(4, 2, 14, 13, dwd[0])
    # Pitched top header bar (y=2..4)
    c.hline(4, 14, 2, dwd[0])
    c.hline(5, 13, 3, aka[5])
    c.hline(5, 13, 4, aka[3])
    # Dark wood backboard (x=5..13, y=5..12)
    c.rect(5, 5, 13, 12, dwd[2])
    c.hline(5, 13, 5, dwd[1])
    # Three dangling gleaming brass room keys + tiny crimson wooden room tags (x=6, 9, 12)
    for kx, tag_col in ((6, red[3]), (9, ced[5]), (12, red[4])):
        c.px(kx, 5, org[5])       # brass hook peg
        c.px(kx, 6, tag_col)      # room tag top
        c.px(kx, 7, tag_col)      # room tag body
        c.px(kx, 8, org[5])       # brass key ring
        c.px(kx, 9, org[4])       # brass key shaft
        c.px(kx, 10, org[5])      # brass key teeth
        c.px(kx + 1, 10, org[4])  # key bit tooth

    # --- Prop 2 (Center-Left): Brass-Framed Abacus (주판, x=18..30, y=8..14) ---
    c.hline(19, 30, 14, cha[2])  # crisp contact shadow on wood counter
    c.rect(18, 8, 29, 13, dwd[0])
    # Burnished brass corner plates & mahogany frame
    c.frame(18, 8, 29, 13, aka[2])
    for cx_b, cy_b in ((18, 8), (29, 8), (18, 13), (29, 13)):
        c.px(cx_b, cy_b, org[5])
    # Dark interior reckoning tray + upper heaven-bead divider bar at y=10
    c.rect(19, 9, 28, 12, dwd[0])
    c.hline(19, 28, 10, cha[4])
    # Golden brass abacus beads on 5 visible vertical rods (x=20, 22, 24, 26, 28)
    bead_patterns = [
        (True, 11),
        (False, 12),
        (True, 11),
        (True, 12),
        (False, 11),
    ]
    for rod_idx, bx in enumerate((20, 22, 24, 26, 28)):
        upper_down, lower_y = bead_patterns[rod_idx]
        c.px(bx, 9, org[5] if upper_down else org[3])
        c.px(bx, lower_y, org[5])
        c.px(bx, 11 if lower_y == 12 else 12, cha[6] if rod_idx % 2 == 0 else dwd[1])

    # --- Prop 3 (Center-Right): Open Stitched Indigo Account Ledger (장부, x=33..46, y=7..14) ---
    c.hline(34, 46, 14, cha[2])
    # Indigo cloth cover peeking 1px around open double-page spread
    c.rect(33, 7, 46, 13, nav[1])
    c.hline(34, 45, 7, blu[3])
    c.vline(33, 8, 12, blu[4])
    c.hline(34, 45, 13, blu[2])
    # Open left page (x=34..39, y=8..12) and right page (x=40..45, y=8..12)
    c.rect(34, 8, 39, 12, whi[5])
    c.rect(40, 8, 45, 12, crm[5])
    # Center spine crease shadow at x=39..40
    c.vline(39, 8, 12, crm[3])
    c.px(34, 8, whi[6])
    c.px(41, 8, whi[6])
    # Traditional vertical red ledger ruling & dark ink brush entry marks
    c.vline(36, 8, 12, red[4])
    c.vline(43, 8, 12, red[4])
    for ix, iy in ((35, 9), (35, 11), (37, 9), (38, 10), (37, 11), (41, 9), (41, 10), (44, 9), (44, 11)):
        c.px(ix, iy, ink[1])

    # --- Prop 4 (Right): Slate Inkstone, Bamboo Brush Holder & Brass Coin Stack (x=49..60, y=3..14) ---
    # Dark slate inkstone (벼루, x=49..53, y=10..13)
    c.rect(49, 10, 53, 13, kur[0])
    c.frame(49, 10, 53, 13, kur[3])
    c.hline(49, 52, 10, kur[4])
    c.rect(50, 11, 52, 12, ink[0])  # glossy wet black-ink pool
    c.px(50, 11, kur[5])             # wet glint

    # Upright cylindrical bamboo brush pot (붓통, x=55..58, y=6..13) + 2 calligraphy brushes (y=3..6)
    c.rect(55, 6, 58, 13, dwd[0])
    c.vline(56, 7, 12, cha[6])
    c.vline(57, 7, 12, cha[4])
    c.hline(56, 57, 6, dwd[1])
    # Brush 1 (angled up-left) & Brush 2 (upright with white goat-hair tip)
    c.line(55, 6, 54, 3, cha[5])
    c.px(54, 3, whi[6])
    c.vline(57, 3, 6, dwd[1])
    c.px(57, 3, ink[0])  # ink-dipped brush tip
    c.px(57, 4, whi[5])

    # Small stack of strung brass copper cash coins (엽전, x=50..52, y=7..9)
    c.rect(50, 7, 52, 9, dwd[0])
    c.hline(50, 51, 7, org[5])
    c.hline(50, 51, 8, org[4])
    c.px(52, 8, org[3])

    return c


# ---------------------------------------------------------------------------
# Helper: Draw a plump clay liquor jar with pleated crimson cloth seal & diamond label
# ---------------------------------------------------------------------------
def draw_sealed_liquor_jar(
    c: Canvas,
    cx: int,
    y_bot: int,
    h: int,
    rx_belly: float,
    style: str = "brown",
    label_kind: str = "white_diamond",
) -> None:
    dwd = R["darkwood"]
    cha = R["cha"]
    soi = R["soil"]
    aka = R["aka"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    ced = R["cedar"]
    whi = R["white"]
    crm = R["cream"]
    org = R["orange"]
    ink = R["ink"]

    y_top = y_bot - h + 1
    y_seal_bot = y_top + max(3, int(round(h * 0.28)))
    y_belly_mid = y_seal_bot + (y_bot - y_seal_bot) * 0.44

    # 1. Glazed earthenware jar belly (y_seal_bot..y_bot)
    for y in range(y_seal_bot, y_bot + 1):
        t = (y - y_belly_mid) / max(1.0, (y_bot - y_seal_bot) * 0.58)
        profile = math.sqrt(max(0.24, 1.0 - 0.56 * t * t))
        hw = max(2, int(round(rx_belly * profile)))
        x0 = cx - hw
        x1 = cx + hw
        c.px(x0, y, dwd[0])
        c.px(x1, y, dwd[0])
        if y == y_bot:
            c.hline(x0 + 1, x1 - 1, y, dwd[0])
            continue
        for x in range(x0 + 1, x1):
            nx = (x - cx) / max(hw, 1)
            ny = (y - y_belly_mid) / max(1.0, (y_bot - y_seal_bot) * 0.6)
            light = -nx * 0.72 - ny * 0.42
            if style == "celadon":
                # Jade-celadon glazed Zhuyeqing (죽엽청) jar
                if light > 0.48:
                    col = mid[6]
                elif light > 0.20:
                    col = mid[5]
                elif light > -0.15:
                    col = mid[4]
                elif light > -0.45:
                    col = mid[3]
                else:
                    col = mid[2]
            elif style == "amber":
                # Warm caramel-amber glazed Shaoxing jar
                if light > 0.52:
                    col = cha[7]
                elif light > 0.22:
                    col = cha[5]
                elif light > -0.12:
                    col = cha[4]
                elif light > -0.42:
                    col = aka[3]
                else:
                    col = cha[2]
            else:
                # Classic dark chestnut kiln-glazed earthenware jar
                if light > 0.52:
                    col = cha[6]
                elif light > 0.22:
                    col = cha[4]
                elif light > -0.12:
                    col = soi[3]
                elif light > -0.42:
                    col = cha[2]
                else:
                    col = soi[1]
            c.px(x, y, col)

    # Pinpoint kiln-glaze specular highlight on upper-left shoulder
    c.px(cx - max(1, int(rx_belly * 0.45)), y_seal_bot + 2, whi[5] if style == "celadon" else cha[7])

    # 2. Rotated diamond paper label (酒/福) pasted on front belly
    ly = int(round(y_belly_mid)) + 1
    if label_kind == "white_diamond":
        for dy in range(-2, 3):
            span = 2 - abs(dy)
            for dx in range(-span, span + 1):
                if abs(dx) + abs(dy) == 2:
                    c.px(cx + dx, ly + dy, red[3])
                else:
                    c.px(cx + dx, ly + dy, whi[5] if dx <= 0 else crm[4])
        c.px(cx, ly, ink[0])
    elif label_kind == "red_diamond":
        for dy in range(-2, 3):
            span = 2 - abs(dy)
            for dx in range(-span, span + 1):
                c.px(cx + dx, ly + dy, red[4] if (dx + dy) < 0 else red[2])
        c.px(cx, ly, org[5])

    # 3. Draped Crimson Cloth Seal (붉은 천 봉인) + Hemp Tie String around neck
    neck_hw = max(2, int(round(rx_belly * 0.65)))
    # Pleated crimson cloth skirt draping over neck (y = y_top..y_seal_bot + 1)
    for y in range(y_top, y_seal_bot + 2):
        if y == y_top:
            hw = neck_hw - 1
        elif y == y_seal_bot + 1:
            hw = neck_hw + 1
        else:
            hw = neck_hw
        x0 = cx - hw
        x1 = cx + hw
        for x in range(x0, x1 + 1):
            if y == y_seal_bot + 1:
                # Sawtooth pleated cloth corners draping down onto jar shoulder!
                if (x - cx) % 2 == 0:
                    c.px(x, y, red[3] if x <= cx else mapl[2])
                continue
            if x in (x0, x1) or y == y_top:
                c.px(x, y, mapl[0] if y > y_top else red[1])
            else:
                nx = x - cx
                if y == y_top + 1:
                    c.px(x, y, red[5] if nx <= 0 else red[3])  # 3/4 cloth top plane!
                else:
                    c.px(x, y, red[4] if nx < 0 else (red[3] if nx == 0 else mapl[2]))

    # Braided hemp cord cinched tight around jar neck
    cord_y = y_seal_bot - 1
    c.hline(cx - neck_hw + 1, cx + neck_hw - 1, cord_y, ced[5])
    c.px(cx + neck_hw - 1, cord_y, ced[3])


# ---------------------------------------------------------------------------
# 2. mu-w02-inn-wine — 48x48px (3x3, Class A)
# 붉은 천 봉인 죽엽청·소흥주 술항아리 선반 — Sturdy wooden wine rack lined with
# clay liquor jars sealed in red cloth.
# ---------------------------------------------------------------------------
def make_inn_wine() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow beneath heavy 3-tile wine rack
    c.rect(3, 45, 44, 46, kur[0])
    c.hline(5, 42, 47, kur[1])

    # --- Recessed Dark Timber Rack Cavity & Back Slat Wall (x=4..43, y=13..43) ---
    c.rect(3, 11, 44, 45, dwd[0])
    # Interior shadowed back planks inside middle & bottom shelf bays
    for y in range(15, 42):
        for x in range(6, 42):
            col = dwd[1] if (y % 6 == 0) else (wod[1] if x < 24 else dwd[1])
            if x in (17, 30):
                col = dwd[0]  # vertical back board seams
            c.px(x, y, col)

    # 3/4 Inner left side-wall depth strip (x=6..7) showing interior shelf depth
    c.vline(6, 15, 41, wod[2])
    c.vline(7, 15, 41, dwd[2])

    # --- Tier 3 (Bottom Bay, y=30..41): 3 Plump Aged Shaoxing Liquor Jars ---
    draw_sealed_liquor_jar(c, 12, 41, 11, 4.4, style="brown", label_kind="white_diamond")
    draw_sealed_liquor_jar(c, 24, 41, 11, 4.5, style="amber", label_kind="red_diamond")
    draw_sealed_liquor_jar(c, 35, 41, 11, 4.4, style="brown", label_kind="white_diamond")

    # Bottom Cradle Shelf Front Beam & Sturdy Corner Feet (y=41..45)
    c.hline(6, 41, 41, cha[5])  # visible 3/4 shelf lip in front of jar bases
    c.hline(4, 43, 42, cha[4])
    c.hline(4, 43, 43, cha[2])
    # Hollow under-rack floor clearance (y=44..45 between corner feet)
    c.rect(9, 44, 38, 44, kur[0])
    c.rect(9, 45, 38, 45, kur[0])
    for fx in (3, 39):
        c.rect(fx, 42, fx + 5, 45, dwd[0])
        c.rect(fx + 1, 43, fx + 4, 44, cha[3])
        c.px(fx + 1, 43, cha[5])

    # --- Middle Timber Shelf Plank & Beam (y=26..29) ---
    c.hline(6, 41, 26, flw[4])  # 3/4 shelf surface under middle jars
    c.hline(4, 43, 27, cha[5])  # front top bevel
    c.hline(4, 43, 28, cha[3])  # front face
    c.hline(4, 43, 29, dwd[0])  # bottom shadow outline

    # --- Tier 2 (Middle Bay, y=16..26): Shaoxing & Jade Zhuyeqing (죽엽청) Jars ---
    draw_sealed_liquor_jar(c, 12, 26, 10, 4.2, style="celadon", label_kind="red_diamond")
    draw_sealed_liquor_jar(c, 24, 26, 10, 4.2, style="brown", label_kind="white_diamond")
    draw_sealed_liquor_jar(c, 35, 26, 10, 4.2, style="celadon", label_kind="white_diamond")

    # --- Left & Right Heavy Square Upright Corner Posts (x=3..5 and x=42..44, y=10..45) ---
    for px0, is_l in ((3, True), (42, False)):
        c.rect(px0, 10, px0 + 2, 45, dwd[0])
        c.vline(px0 + 1, 12, 44, cha[5] if is_l else cha[4])
        # Forged iron corner T-straps with brass rivets at shelf joints
        for jy in (14, 27, 42):
            c.rect(px0, jy, px0 + 2, jy + 1, kur[1])
            c.px(px0 + 1, jy, stl[4])
            c.px(px0 + 1, jy + 1, org[4])

    # --- 3/4 Open Top Timber Deck Shelf (x=2..45, y=9..15) ---
    c.rect(2, 9, 45, 15, dwd[0])
    c.px(2, 9, None)
    c.px(45, 9, None)
    # Distinct 4px deep 3/4 top plank surface (y=10..13)
    for y in range(10, 14):
        for x in range(3, 45):
            col = cha[6] if (x + y < 28) else cha[5]
            if y == 12:
                col = cha[4]  # plank seam
            c.px(x, y, col)
    c.hline(3, 35, 10, cha[7])
    c.vline(3, 10, 13, cha[7])
    # Front fascia of top shelf (y=14)
    c.hline(3, 44, 14, cha[3])
    c.hline(3, 28, 14, cha[4])

    # --- Tier 1 (Sitting Openly on 3/4 Top Deck, y=1..12): 3 Crimson-Sealed Jars ---
    # Contact shadow pools on top wood plank
    for jcx in (12, 24, 35):
        c.hline(jcx - 4, jcx + 4, 12, cha[2])
    draw_sealed_liquor_jar(c, 12, 12, 10, 4.0, style="amber", label_kind="white_diamond")
    draw_sealed_liquor_jar(c, 24, 12, 11, 4.3, style="brown", label_kind="red_diamond")
    draw_sealed_liquor_jar(c, 35, 12, 10, 4.0, style="celadon", label_kind="white_diamond")

    return c


# ---------------------------------------------------------------------------
# Helper: Draw a 3/4 wooden tavern stool for Baxianzhuo (팔선탁)
# ---------------------------------------------------------------------------
def draw_tavern_stool(c: Canvas, x0: int, y0: int, w: int, seat_h: int, leg_h: int) -> None:
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    kur = R["kuro"]

    x1 = x0 + w - 1
    y_seat_bot = y0 + seat_h - 1
    y_bot = y_seat_bot + leg_h

    # Ground contact shadow
    c.hline(x0 + 1, x1 - 1, y_bot, kur[0])
    c.hline(x0 + 2, x1 - 2, y_bot + 1, kur[1])

    # Four sturdy legs + stretcher bar
    c.rect(x0 + 1, y_seat_bot, x0 + 2, y_bot, dwd[0])
    c.vline(x0 + 1, y_seat_bot + 1, y_bot - 1, cha[4])
    c.rect(x1 - 2, y_seat_bot, x1 - 1, y_bot, dwd[0])
    c.vline(x1 - 2, y_seat_bot + 1, y_bot - 1, cha[3])
    # Stretcher crossbar between legs
    if leg_h >= 4:
        sy = y_bot - 2
        c.hline(x0 + 2, x1 - 2, sy, dwd[0])
        c.hline(x0 + 2, x1 - 2, sy - 1, cha[2])

    # 3/4 Stool Top Seat + Front Apron
    c.rect(x0, y0, x1, y_seat_bot + 1, dwd[0])
    for y in range(y0 + 1, y_seat_bot):
        for x in range(x0 + 1, x1):
            c.px(x, y, cha[6] if (x - x0 + y - y0) < (w // 2) else cha[5])
    c.hline(x0 + 1, x1 - 2, y0 + 1, cha[7])
    # Traditional central carry-slot mortise hole in seat center
    mcx = (x0 + x1) // 2
    mcy = (y0 + 1 + y_seat_bot - 1) // 2
    c.hline(mcx - 1, mcx + 1, mcy, dwd[1])
    # Front seat edge & apron
    c.hline(x0 + 1, x1 - 1, y_seat_bot, aka[3])


# ---------------------------------------------------------------------------
# 3. mu-w02-inn-tbl8 — 48x48px (3x3, Class A)
# 객잔 팔선탁(사각 원목 식탁)·의자 4개 — Classic square Eight-Immortals tavern
# table laid with wine pot, bowls, and 4 stools.
# ---------------------------------------------------------------------------
def make_inn_tbl8() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    red = R["red"]
    mid = R["midori"]
    org = R["orange"]
    kur = R["kuro"]

    # 1. North Stool (tucked partially behind square table, x=18..29, y=2..10)
    draw_tavern_stool(c, 18, 2, 12, 5, 4)

    # 2. West Stool (left side, x=2..9, y=17..31) & East Stool (right side, x=38..45, y=17..31)
    draw_tavern_stool(c, 2, 17, 8, 8, 6)
    draw_tavern_stool(c, 38, 17, 8, 8, 6)

    # 3. Ground contact shadow under Eight-Immortals square table
    c.rect(12, 34, 35, 37, kur[0])
    c.hline(14, 33, 38, kur[1])

    # --- Eight-Immortals Table (팔선탁) Legs & Carved Openwork Apron (x=11..36, y=26..37) ---
    # Rear legs peeking in deep shade
    c.rect(15, 27, 16, 33, dwd[0])
    c.vline(15, 28, 32, cha[2])
    c.rect(31, 27, 32, 33, dwd[0])
    c.vline(31, 28, 32, dwd[2])
    # Perimeter stretcher rails connecting legs near base
    c.hline(14, 33, 34, dwd[0])
    c.hline(14, 33, 33, cha[3])

    # Front carved Baxianzhuo waist apron with fretwork corner brackets (y=27..30)
    c.rect(12, 27, 35, 29, dwd[0])
    c.hline(13, 34, 28, aka[4])
    # Openwork carved fret slots along waist apron
    for gx in (18, 19, 23, 24, 28, 29):
        c.px(gx, 28, dwd[1])
    # Corner cloud-scroll spandrel brackets under apron (y=30..31)
    c.rect(14, 29, 17, 31, dwd[0])
    c.px(15, 30, aka[3])
    c.rect(30, 29, 33, 31, dwd[0])
    c.px(32, 30, aka[3])

    # Front-left & front-right stout square legs with horse-hoof feet (x=12..14, x=33..35, y=27..37)
    for lx, is_l in ((12, True), (33, False)):
        c.rect(lx, 27, lx + 2, 37, dwd[0])
        c.vline(lx + 1, 28, 36, cha[5] if is_l else cha[3])
        c.px(lx + 1, 36, cha[6] if is_l else cha[4])  # horse-hoof foot flare

    # --- 3/4 Square Mitered Hardwood Tabletop (x=11..36, y=9..27) ---
    c.rect(11, 9, 36, 27, dwd[0])
    # Outer mitered frame border (y=10..25, x=12..35)
    for y in range(10, 26):
        for x in range(12, 36):
            in_border = (x <= 14 or x >= 33 or y <= 11 or y >= 24)
            if in_border:
                col = cha[6] if (x + y < 40) else cha[5]
            else:
                # Floating center panel seam at x=15,32 / y=12,23
                if x in (15, 32) or y in (12, 23):
                    col = cha[3]
                else:
                    # Rich varnished heartwood center panel
                    col = cha[5] if (x + y < 42) else cha[4]
                    if (x * 5 + y * 3) % 11 == 0:
                        col = cha[6] if x < 25 else cha[3]
            c.px(x, y, col)

    # Crisp top-left highlight & front tabletop thickness lip (y=26)
    c.hline(12, 32, 10, cha[7])
    c.vline(12, 10, 23, cha[7])
    c.hline(12, 35, 25, cha[6])
    c.hline(12, 35, 26, aka[3])

    # --- Tabletop Props: Porcelain Wine Flagon, 3 Bowls, Wine Cups & Chopsticks ---
    # 1) Blue-and-white porcelain wine flagon (술병, x=22..26, y=11..18)
    c.hline(22, 26, 18, cha[2])  # contact shadow
    c.rect(22, 14, 26, 17, blu[1])
    c.rect(23, 14, 25, 17, whi[5])
    c.px(23, 15, whi[6])
    c.hline(23, 25, 16, blu[3])  # blue cobalt floral band
    c.rect(23, 12, 25, 13, blu[1])
    c.px(24, 12, whi[6])
    c.px(24, 11, red[3])         # crimson cloth bottle stopper!

    # 2) Three porcelain rice/wine bowls (West, East, South positions) + chopsticks
    bowl_positions = [(15, 17), (31, 17), (23, 21)]
    for bx, by in bowl_positions:
        c.rect(bx - 1, by, bx + 2, by + 2, blu[1])
        c.hline(bx, bx + 1, by, whi[6])
        c.hline(bx, bx + 1, by + 1, crm[4])
        c.px(bx, by, mid[5])  # warm soup/tea sheen inside bowl

    # Bamboo chopstick pairs beside seats
    c.hline(15, 18, 20, org[5])
    c.hline(29, 32, 15, org[5])
    c.vline(27, 20, 23, org[5])

    # Two tiny jade-celadon wine cups
    for cx_cup, cy_cup in ((19, 14), (28, 19)):
        c.rect(cx_cup, cy_cup, cx_cup + 1, cy_cup + 1, mid[2])
        c.px(cx_cup, cy_cup, mid[6])

    # 4. South Foreground Stool (drawn in front of lower table legs, x=18..29, y=35..45)
    draw_tavern_stool(c, 18, 35, 12, 6, 4)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-inn-tblr — 48x48px (3x3, Class A)
# 객잔 원형 연회 탁자·요리 접시 — Round varnished tavern table crowded with
# roast duck, dumplings, and porcelain cups.
# ---------------------------------------------------------------------------
def make_inn_tblr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    mid = R["midori"]
    grn = R["green"]
    kur = R["kuro"]

    # Ground elliptical contact shadow beneath round drum-pedestal base
    c.ellipse(23.5, 42.2, 15.5, 3.8, kur[0])
    c.ellipse(23.5, 42.5, 12.0, 2.5, kur[1])

    # --- Carved Rosewood Curved Drum-Base Pedestal & Lower Ring Stretcher (y=29..43) ---
    # Lower circular wooden stretcher ring (cx=23.5, cy=39.5, rx=11.5, ry=3.0)
    c.ellipse(23.5, 39.5, 11.8, 3.2, dwd[0])
    c.ellipse(23.5, 39.5, 10.6, 2.3, aka[3])
    c.ellipse(23.5, 39.2, 8.2, 1.4, kur[0])

    # Four sturdy curved rosewood legs descending from table apron to feet
    for lx, ly_end, is_front in ((11, 41, False), (34, 41, False), (16, 44, True), (29, 44, True)):
        c.rect(lx, 30, lx + 2, ly_end, dwd[0])
        c.vline(lx + 1, 31, ly_end - 1, aka[4] if lx < 24 else brk[2])
        if is_front:
            c.px(lx + 1, ly_end - 1, cha[5])  # brass/scroll toe accent

    # Central turned hardwood pedestal column supporting heavy banquet top (x=21..26, y=30..39)
    c.rect(21, 30, 26, 39, dwd[0])
    c.vline(22, 31, 38, aka[4])
    c.vline(23, 31, 38, cha[5])
    c.vline(24, 31, 38, aka[3])
    c.vline(25, 31, 38, brk[1])
    c.hline(22, 25, 35, org[4])  # brass collar ring

    # --- 3/4 Round Varnished Banquet Tabletop + Carved Rosewood Skirt (cx=23.5, cy=19.0) ---
    # Deep carved front apron skirt shifted down (cy=21.8, rx=18.2, ry=11.6)
    c.ellipse(23.5, 21.8, 18.4, 11.8, dwd[0])
    for y in range(20, 34):
        for x in range(5, 43):
            dx = (x - 23.5) / 17.5
            dy = (y - 21.8) / 10.9
            if dx * dx + dy * dy <= 1.0:
                col = aka[3] if x < 23 else (brk[2] if x < 33 else brk[1])
                if (x - 8) % 6 == 0 and y >= 28:
                    col = org[4]  # gilded brass apron stud
                c.px(x, y, col)

    # Thick 3/4 Tabletop Rim & Lustrous Varnished Rosewood Surface (cx=23.5, cy=18.8, rx=19.6, ry=12.2)
    c.ellipse(23.5, 19.6, 19.6, 12.2, dwd[0])  # 1px barrel rim depth
    c.ellipse(23.5, 18.6, 19.6, 12.2, dwd[0])
    for y in range(7, 31):
        for x in range(4, 44):
            dx = (x - 23.5) / 18.7
            dy = (y - 18.6) / 11.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                dist = math.sqrt(r2)
                light = -dx * 0.65 - dy * 0.55
                if dist > 0.88:
                    # Raised molded outer rim bevel
                    col = cha[7] if light > 0.35 else (cha[5] if light > -0.15 else aka[3])
                elif 0.50 <= dist <= 0.56:
                    # Inlaid brass/golden lazy-Susan ring in center of banquet table
                    col = org[5] if light > 0 else cha[5]
                else:
                    # Glossy lacquered mahogany-amber wood grain
                    if light > 0.42:
                        col = aka[5]
                    elif light > 0.08:
                        col = aka[4]
                    elif light > -0.28:
                        col = brk[3]
                    else:
                        col = brk[2]
                    if (x + y * 2) % 9 == 0 and dist < 0.84:
                        col = cha[5] if light > 0.1 else aka[3]
                c.px(x, y, col)

    # Front rim highlight edge along y where top surface meets front thickness
    for x in range(8, 40):
        ry_edge = int(round(18.6 + 11.3 * math.sqrt(max(0.0, 1.0 - ((x - 23.5) / 18.7) ** 2))))
        c.px(x, ry_edge + 1, aka[2])

    # --- Festive Jianghu Banquet Dishes Crowding the Round Table ---
    # 1) Centerpiece Oval Platter with Whole Glazed Roast Duck (통오리 구이, cx=23.5, cy=18.5)
    c.ellipse(23.5, 19.2, 7.2, 4.4, dwd[1])  # platter shadow
    c.ellipse(23.5, 18.5, 7.0, 4.2, blu[2])  # cobalt porcelain rim
    c.ellipse(23.5, 18.5, 6.0, 3.4, whi[5])  # white porcelain plate
    # Scallion & cucumber garnish bed
    for gx, gy in ((19, 19), (20, 20), (27, 19), (28, 18), (22, 20)):
        c.px(gx, gy, grn[3])
    # Plump golden-mahogany roast duck body + drumstick + glossy skin highlight!
    c.ellipse(23.2, 18.0, 4.4, 2.5, brk[2])
    c.ellipse(23.2, 17.8, 3.8, 2.0, org[3])
    c.hline(21, 24, 17, org[4])
    c.px(22, 17, org[5])
    c.px(21, 17, whi[6])  # crispy glazed skin glint!
    # Drumstick & neck curve extending right
    c.rect(26, 17, 28, 18, org[4])
    c.px(28, 17, cha[7])  # bone tip

    # 2) Top-Left: Round Bamboo Steamer Basket of White Pleated Dumplings (만두 찜기, cx=13.5, cy=14.5)
    c.ellipse(13.5, 15.3, 4.6, 3.2, dwd[0])
    c.ellipse(13.5, 14.3, 4.6, 3.1, dwd[0])
    c.ellipse(13.5, 14.3, 3.8, 2.3, cha[5])  # bamboo rim
    c.ellipse(13.5, 14.3, 3.0, 1.7, dwd[2])  # dark steamer interior
    # 4 plump white baozi / dumplings nestled inside
    for dx_b, dy_b in ((12, 13), (15, 13), (12, 15), (14, 15)):
        c.rect(dx_b, dy_b, dx_b + 1, dy_b, whi[6])
        c.px(dx_b + 1, dy_b, crm[4])

    # 3) Top-Right: Celadon Dish of Red-Braised Meat & Greens (동파육·청채, cx=33.5, cy=14.5)
    c.ellipse(33.5, 15.0, 4.4, 2.9, dwd[1])
    c.ellipse(33.5, 14.5, 4.2, 2.7, mid[3])
    c.ellipse(33.5, 14.5, 3.3, 1.9, mid[6])
    for mx, my, mcol in ((32, 14, red[2]), (33, 14, brk[4]), (34, 14, org[4]), (33, 15, red[3]), (35, 15, grn[4]), (31, 15, grn[3])):
        c.px(mx, my, mcol)

    # 4) Rear-Center: Tall Jade-Celadon Wine Pot (술주전자, x=22..25, y=9..13)
    c.rect(22, 10, 25, 13, mid[1])
    c.rect(23, 10, 24, 12, mid[5])
    c.px(23, 9, red[3])   # red lid knob
    c.px(21, 11, mid[5])  # tiny spout

    # 5) Five Porcelain Wine Cups & Chopsticks around the Perimeter for Diners
    cup_coords = [(10, 20), (16, 25), (24, 26), (31, 25), (37, 20)]
    for ux, uy in cup_coords:
        c.rect(ux, uy, ux + 2, uy + 2, blu[1])
        c.px(ux, uy, whi[6])
        c.px(ux + 1, uy, whi[5])
        c.px(ux + 1, uy + 1, crm[4])
    # Chopsticks beside place settings
    c.hline(12, 14, 23, cha[7])
    c.hline(27, 29, 26, cha[7])
    c.hline(34, 36, 23, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-inn-keg — 48x32px (3x2, Class A)
# 대형 백주·황주 토기 술독 3개 묶음 — Trio of belly-shaped glazed brown
# earthenware wine vats with bamboo dipper.
# ---------------------------------------------------------------------------
def make_inn_keg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    soi = R["soil"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath clustered trio of heavy wine vats
    c.ellipse(13.0, 28.5, 11.2, 2.8, kur[0])
    c.ellipse(34.5, 28.5, 10.8, 2.8, kur[0])
    c.ellipse(24.0, 26.5, 11.0, 3.0, kur[0])
    c.hline(5, 42, 30, kur[1])

    # Braided straw cushion rings (짚방석) cradling the front two vats off damp stone
    for scx in (13.0, 34.5):
        c.ellipse(scx, 27.8, 8.8, 2.4, dwd[0])
        for x in range(int(scx - 8), int(scx + 9)):
            c.px(x, 28, cha[6] if x % 2 == 0 else ced[4])
            c.px(x, 29, cha[4] if x % 2 == 1 else wod[3])

    # --- Vat 1 (Rear-Center Tall Huangjiu Vat, cx=24, y=2..25) ---
    draw_sealed_liquor_jar(c, 24, 25, 22, 8.6, style="brown", label_kind="red_diamond")

    # --- Vat 3 (Front-Right Sealed Glazed Earthenware Vat, cx=35, y=6..28) ---
    draw_sealed_liquor_jar(c, 35, 28, 21, 8.8, style="amber", label_kind="red_diamond")
    # Enlarge front-right vat's red/gold label slightly for 48x32 scale clarity
    for dy in range(-3, 4):
        sp = 3 - abs(dy)
        for dx in range(-sp, sp + 1):
            px_x, px_y = 35 + dx, 19 + dy
            if abs(dx) + abs(dy) == 3:
                c.px(px_x, px_y, dwd[0])
            elif abs(dx) + abs(dy) == 2:
                c.px(px_x, px_y, red[4] if (dx + dy) <= 0 else red[2])
            else:
                c.px(px_x, px_y, red[3])
    # Gold brushstroke motif on label
    c.vline(35, 18, 20, org[5])
    c.hline(34, 36, 19, cha[7])

    # --- Vat 2 (Front-Left Wide-Bellied OPEN Baijiu Vat with Bamboo Dipper, cx=13, y=7..28) ---
    y_open_rim = 9
    y_bot = 28
    y_mid = 18.5
    for y in range(y_open_rim + 1, y_bot + 1):
        t = (y - y_mid) / 9.8
        hw = max(4, int(round(9.4 * math.sqrt(max(0.22, 1.0 - 0.58 * t * t)))))
        x0, x1 = 13 - hw, 13 + hw
        c.px(x0, y, dwd[0])
        c.px(x1, y, dwd[0])
        if y == y_bot:
            c.hline(x0 + 1, x1 - 1, y, dwd[0])
            continue
        for x in range(x0 + 1, x1):
            nx = (x - 13.0) / max(hw, 1)
            ny = (y - y_mid) / 9.8
            light = -nx * 0.72 - ny * 0.40
            # Woven hemp waist-rope harness band at y=15..16
            if y in (15, 16):
                col = ced[5] if ((x + y) % 2 == 0 and nx < 0.35) else (cha[5] if nx < 0 else wod[2])
            else:
                if light > 0.50:
                    col = cha[6]
                elif light > 0.20:
                    col = cha[5]
                elif light > -0.14:
                    col = cha[3]
                elif light > -0.44:
                    col = soi[2]
                else:
                    col = cha[1]
            c.px(x, y, col)

    # Kiln glaze highlight arc on upper-left belly shoulder
    c.px(7, 13, cha[7])
    c.px(8, 12, whi[5])
    c.px(8, 13, cha[7])

    # Crisp rotated white-and-red diamond '酒/백주' label on front-left vat belly (cx=13, cy=21)
    for dy in range(-3, 4):
        sp = 3 - abs(dy)
        for dx in range(-sp, sp + 1):
            dist = abs(dx) + abs(dy)
            if dist == 3:
                c.px(13 + dx, 21 + dy, red[2])
            else:
                c.px(13 + dx, 21 + dy, whi[5] if (dx + dy) <= 0 else crm[4])
    # Tiny dark ink calligraphy stroke inside diamond
    c.vline(13, 20, 22, ink[0])
    c.px(12, 21, ink[1])
    c.px(14, 21, ink[1])

    # Wide Rolled 3/4 Glazed Clay Mouth Rim (cx=13.0, cy=9.0, rx=6.6, ry=2.8)
    c.ellipse(13.0, 9.0, 6.8, 3.0, dwd[0])
    c.ellipse(13.0, 9.0, 5.8, 2.2, cha[5])
    c.hline(9, 15, 7, cha[7])
    # Shimmering Golden-Amber Huangjiu/Baijiu Liquor inside Open Mouth!
    c.ellipse(13.0, 9.3, 4.6, 1.5, dwd[1])
    c.hline(9, 17, 9, org[4])
    c.hline(10, 16, 10, org[3])
    c.hline(10, 13, 9, org[5])
    c.px(11, 9, whi[6])  # liquid surface glint

    # --- Long-Handled Bamboo Wine Dipper (대나무 술국자) Resting Out of Open Mouth ---
    # Cylindrical green-gold bamboo dipper cup nestled at right inner rim (x=13..17, y=6..9)
    c.rect(13, 6, 17, 9, dwd[0])
    c.rect(14, 7, 16, 8, mid[5])
    c.px(14, 7, cha[7])
    c.px(15, 7, org[5])  # drop of amber wine inside bamboo scoop
    # Long slender bamboo handle angling up-left to (x=3, y=2) with hooked tip!
    c.line(13, 7, 3, 2, dwd[0])
    c.line(13, 8, 3, 3, dwd[0])
    c.line(13, 7, 4, 2, cha[7])
    c.px(3, 3, mid[5])
    c.px(2, 3, dwd[0])   # carved bamboo hook end
    c.px(2, 4, cha[6])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-inn-flag — 32x48px (2x3, Class A)
# 바람에 날리는 '주(酒)' 자 객잔 깃발 — Bamboo tavern pole flying a weathered
# blue-and-white cloth wine pennant.
# ---------------------------------------------------------------------------
def make_inn_flag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    sto = R["stone"]
    kaw = R["kawara"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow around carved stone pole pedestal on left
    c.ellipse(7.5, 44.5, 6.8, 2.4, kur[0])
    c.hline(3, 13, 46, kur[1])

    # --- Carved Granite Drum-Stone Flagpole Socket Pedestal (x=2..13, y=35..45) ---
    # Base plinth slab (x=2..13, y=42..45)
    c.rect(2, 42, 13, 45, kaw[0])
    c.hline(3, 12, 42, sto[5])
    c.hline(3, 12, 43, sto[3])
    c.hline(3, 12, 44, kaw[2])
    # Rounded carved stone socket drum (x=3..12, y=36..42)
    c.rect(3, 36, 12, 42, kaw[0])
    for y in range(37, 42):
        c.px(4, y, sto[5])
        c.px(5, y, sto[6] if y < 39 else sto[5])
        c.px(6, y, sto[4])
        c.px(7, y, sto[4])
        c.px(8, y, sto[3])
        c.px(9, y, kaw[3])
        c.px(10, y, kaw[2])
        c.px(11, y, kaw[1])
    # Forged iron hoop clamping stone socket at y=39
    c.hline(3, 12, 39, kur[1])
    c.hline(4, 8, 39, kur[4])
    # 3/4 Top stone collar + hardwood wedges gripping bamboo pole (y=35..36)
    c.hline(4, 11, 35, kaw[0])
    c.hline(4, 11, 36, sto[5])
    c.px(5, 36, cha[5])
    c.px(10, 36, cha[4])

    # --- Horizontal Bamboo Crossbar Arm (x=6..30, y=5..7) ---
    c.rect(5, 5, 30, 7, dwd[0])
    c.hline(6, 29, 6, cha[6])
    for nx in (13, 20, 27):
        c.px(nx, 6, mid[4])  # bamboo joint nodes along horizontal arm
    # Decorative crimson ribbon streamer fluttering from outer arm tip (x=29..30, y=7..11)
    c.px(29, 6, org[5])
    c.vline(29, 8, 10, red[4])
    c.px(30, 10, red[3])
    c.px(30, 11, red[2])

    # --- Tall Segmented Seasoned Bamboo Tavern Pole (x=6..9, y=1..37) ---
    c.rect(6, 2, 9, 37, dwd[0])
    for y in range(3, 37):
        if y % 7 == 2:
            # Raised bamboo culm node ring
            c.px(7, y, cha[7])
            c.px(8, y, mid[3])
            c.px(6, y, mid[0])
        else:
            c.px(7, y, cha[6] if (y % 7 < 4) else mid[5])
            c.px(8, y, mid[4] if (y % 7 < 4) else cha[4])
    # Top brass finial cap + crimson good-luck tassel (y=1..4)
    c.hline(7, 8, 1, org[5])
    c.hline(7, 8, 2, org[4])
    c.px(5, 4, red[4])
    c.px(5, 5, red[3])
    # Criss-cross hemp lashing binding pole & crossbar at (6..9, 5..7)
    c.rect(6, 5, 9, 7, ced[5])
    c.px(6, 5, ced[6])
    c.px(9, 7, ced[3])
    c.px(7, 6, ced[4])

    # Diagonal stay cord tying crossbar back to pole at y=11
    c.line(9, 10, 13, 7, ced[4])

    # --- Billowing Weathered Blue-and-White Cloth Wine Pennant (x=11..29, y=7..38) ---
    # Cloth hanging loops along crossbar (x=12, 17, 22, 27 at y=7..8)
    for lx in (12, 17, 22, 27):
        c.rect(lx, 7, lx + 1, 8, nav[1])
        c.px(lx, 7, crm[5])

    # Dynamic wind wave across x=11..29
    for x in range(11, 30):
        wave_y = int(round(1.3 * math.sin((x - 11) * 0.42)))
        top_y = 9 + max(0, wave_y)
        # Swallowtail double-pennant bottom notch centered at x=20!
        notch = max(0, 5 - abs(x - 20))
        bot_y = 37 + wave_y - notch

        for y in range(top_y, bot_y + 1):
            # Outer weathered dark indigo cloth outline
            if x in (11, 29) or y in (top_y, bot_y):
                c.px(x, y, nav[0])
                continue

            # Crisp weathered cream/white cloth border frame (1px inset from edge)
            if x in (12, 28) or y == top_y + 1 or y == bot_y - 1:
                fold_shade = math.sin((x - 11) * 0.45 + (y - 9) * 0.12)
                c.px(x, y, whi[5] if fold_shade > 0.1 else crm[4])
                continue

            # Indigo cloth body with diagonal billowing wind folds
            fold = math.sin((x - 11) * 0.48 - (y - 10) * 0.18)
            if fold > 0.45:
                col = blu[4]
            elif fold > -0.10:
                col = blu[3]
            elif fold > -0.55:
                col = blu[2]
            else:
                col = nav[2]
            c.px(x, y, col)

    # --- Central Circular White Cloth Medallion (cx=20.0, cy=19.2, r=6.4) ---
    for y in range(12, 27):
        for x in range(13, 28):
            dist = math.hypot(x - 20.0, (y - 19.2) * 0.96)
            if dist <= 6.3:
                if dist >= 5.4:
                    c.px(x, y, blu[1])  # crisp stitched medallion border ring
                else:
                    fold = math.sin((x - 11) * 0.45 - (y - 10) * 0.15)
                    c.px(x, y, whi[6] if fold > 0.2 else (whi[5] if fold > -0.3 else crm[4]))

    # --- Razor-Sharp Pixel Calligraphy '酒' (주) Inside White Medallion (x=15..24, y=15..23) ---
    ink_col = nav[0]
    # Left radical '氵' (three water strokes at x=15..16)
    for wx, wy in ((15, 15), (16, 16), (15, 18), (16, 19), (16, 21), (15, 22), (15, 23)):
        c.px(wx, wy, ink_col)

    # Right radical '酉' (wine vessel at x=18..24, y=15..23 — 7x9 with crisp 1px white breathing gaps!)
    c.hline(18, 24, 15, ink_col)  # top bar '一'
    c.px(20, 16, ink_col)         # left neck pillar
    c.px(22, 16, ink_col)         # right neck pillar
    c.hline(18, 24, 17, ink_col)  # bottle shoulder frame
    c.vline(18, 17, 23, ink_col)  # left bottle wall
    c.vline(24, 17, 23, ink_col)  # right bottle wall
    c.vline(20, 17, 19, ink_col)  # inner left leg
    c.vline(22, 17, 19, ink_col)  # inner right leg
    c.hline(19, 23, 21, ink_col)  # inner wine-level bar
    c.hline(18, 24, 23, ink_col)  # bottom closing bar

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-inn-menu — 32x48px (2x3, Class A)
# 벽걸이 목패 요리·술값 메뉴판 거치대 — Standing dark wood frame hung with
# rows of dangling bamboo dish-name plaques.
# ---------------------------------------------------------------------------
def make_inn_menu() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    kaw = R["kawara"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath 3/4 transverse sled feet
    c.rect(2, 44, 29, 45, kur[0])
    c.hline(4, 27, 46, kur[1])

    # --- 3/4 Transverse Darkwood Sled Feet (left x=2..7, right x=24..29, y=38..45) ---
    for sx in (2, 24):
        c.rect(sx, 38, sx + 5, 45, dwd[0])
        c.px(sx, 38, None)
        c.px(sx + 5, 38, None)
        # Visible 3/4 top surface of sled foot (y=39..41)
        c.rect(sx + 1, 39, sx + 4, 41, wod[4])
        c.hline(sx + 1, sx + 4, 39, wod[5])
        # Front cut face of foot (y=42..44) with brass stud
        c.rect(sx + 1, 42, sx + 4, 44, dwd[3])
        c.px(sx + 2, 43, org[4])

    # Lower horizontal stretcher rail connecting uprights (x=7..24, y=39..42)
    c.rect(7, 39, 24, 42, dwd[0])
    c.hline(8, 23, 40, wod[4])
    c.hline(8, 23, 41, dwd[2])

    # --- Recessed Dark Timber Backing Board & Side Uprights (x=4..27, y=9..41) ---
    c.rect(4, 9, 27, 41, dwd[0])
    # Dark stained recessed backboard (x=7..24, y=10..39)
    for y in range(10, 40):
        for x in range(7, 25):
            c.px(x, y, dwd[1] if (x - 7) % 6 != 0 else dwd[0])

    # Left & Right Dark Rosewood Uprights (x=4..6 and x=25..27)
    for px0, is_l in ((4, True), (25, False)):
        c.rect(px0, 9, px0 + 2, 41, dwd[0])
        c.vline(px0 + 1, 10, 40, wod[4] if is_l else wod[3])
        c.px(px0 + 1, 12, org[4])
        c.px(px0 + 1, 25, org[4])

    # --- Overhanging 3/4 Slate-Tile & Red-Lacquer Header Canopy (x=1..30, y=2..10) ---
    c.rect(1, 3, 30, 9, dwd[0])
    c.rect(3, 2, 28, 3, kaw[0])
    # 3/4 Sloped blue-gray kawara mini-rooflet (y=3..6) with vertical tile ribs
    c.hline(4, 27, 2, kaw[5])  # top ridge beam
    for y in range(3, 7):
        for x in range(2, 30):
            rib = (x % 3 == 0)
            if y == 3:
                col = kaw[5] if rib else kaw[4]
            elif y == 4:
                col = kaw[4] if rib else kaw[3]
            elif y == 5:
                col = kaw[3] if rib else kaw[2]
            else:
                col = kaw[5] if rib else kaw[1]  # eave drip-tile tips!
            c.px(x, y, col)

    # Vermilion-lacquered signboard fascia beneath rooflet (y=7..9)
    c.hline(3, 28, 7, aka[4])
    c.hline(3, 28, 8, brk[2])
    # Central gilded tavern menu crest ('주채') on header fascia (x=13..18, y=7..8)
    c.rect(13, 7, 18, 8, org[4])
    c.hline(14, 17, 7, org[5])
    c.px(15, 8, dwd[0])
    c.px(17, 8, dwd[0])

    # --- Two Horizontal Hanging Rails + 2 Rows of 4 Dangling Bamboo Dish Plaques (목패) ---
    for rail_y in (11, 25):
        c.hline(7, 24, rail_y, cha[5])
        c.hline(7, 24, rail_y + 1, dwd[0])

    # Row 1 plaques (y=13..23) & Row 2 plaques (y=27..37) at x=8..10, 12..14, 16..18, 20..22
    plaque_specs_row1 = [
        (8, 23, "special"),   # Vermilion chef's signature dish plaque!
        (12, 23, "bamboo"),
        (16, 22, "cedar"),
        (20, 23, "bamboo"),
    ]
    plaque_specs_row2 = [
        (8, 37, "cedar"),
        (12, 36, "bamboo"),
        (16, 37, "bamboo"),
        (20, 35, "cedar"),
    ]

    for rail_y, row_specs in ((11, plaque_specs_row1), (25, plaque_specs_row2)):
        for px0, py1, pkind in row_specs:
            py0 = rail_y + 2
            # Brass hanging hook & crimson cord loop at top center (px0 + 1)
            c.px(px0 + 1, rail_y + 1, org[5])
            c.px(px0 + 1, py0, red[3])
            # Wooden/bamboo plaque body (3px wide: px0..px0+2, y=py0..py1)
            for y in range(py0 + 1, py1 + 1):
                for x in range(px0, px0 + 3):
                    if pkind == "special":
                        base = red[4] if x == px0 else (red[3] if x == px0 + 1 else brk[2])
                    elif pkind == "bamboo":
                        base = cha[7] if x == px0 else (cha[6] if x == px0 + 1 else cha[5])
                    else:
                        base = ced[6] if x == px0 else (ced[5] if x == px0 + 1 else ced[4])
                    c.px(x, y, base)
            # Crisp vertical brush-ink dish name characters + cinnabar price marks at bottom!
            glyph_col = org[5] if pkind == "special" else ink[0]
            price_col = cha[7] if pkind == "special" else red[3]
            for gy in range(py0 + 2, py1 - 3):
                if (gy - py0 + px0) % 2 == 0:
                    c.px(px0 + 1, gy, glyph_col)
            # Price tally marks at bottom of plaque
            c.px(px0 + 1, py1 - 2, price_col)
            c.px(px0 + 1, py1 - 1, price_col)
            # Drop shadow 1px below & right of dangling plaque on backboard
            c.hline(px0, px0 + 2, py1 + 1, dwd[0])
            c.vline(px0 + 3, py0 + 1, py1 + 1, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-inn-tea — 32x32px (2x2, Class A)
# 끓는 구리 대형 찻주전자 화덕 — Brick tea-boiler stove topped with a gleaming
# oversized long-spout copper kettle.
# ---------------------------------------------------------------------------
def make_inn_tea() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    brk = R["brick"]
    soi = R["soil"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    sto = R["stone"]
    stl = R["steel"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow + warm firelight spill on stone hearth in front of firebox
    c.ellipse(16.0, 28.5, 12.0, 2.8, kur[0])
    c.hline(7, 25, 30, kur[1])
    c.ellipse(16.0, 29.0, 4.5, 1.4, brk[2])
    c.hline(14, 18, 29, aka[4])

    # --- Cylindrical Kiln-Brick Tea-Boiler Stove (벽돌 화덕, x=5..27, y=16..29) ---
    for y in range(17, 29):
        hw = 10 if y < 27 else 11  # slightly flared stone plinth ring at base
        x0, x1 = 16 - hw, 16 + hw
        c.px(x0, y, dwd[0])
        c.px(x1, y, dwd[0])
        if y == 28:
            c.hline(x0 + 1, x1 - 1, y, dwd[0])
            continue
        course = (y - 17) // 3
        is_mortar_h = ((y - 17) % 3 == 0)
        for x in range(x0 + 1, x1):
            nx = (x - 16.0) / hw
            if y == 27:
                # Stone base curb ring
                col = sto[4] if nx < -0.2 else (sto[3] if nx < 0.35 else sto[1])
            elif is_mortar_h or ((x + course * 3) % 6 == 0):
                col = dwd[1]  # dark lime/clay mortar joint
            else:
                # Warm kiln-fired terracotta & soot-weathered stove bricks
                if nx < -0.35:
                    col = brk[5]
                elif nx < 0.15:
                    col = brk[4] if (x + course) % 2 == 0 else soi[3]
                elif nx < 0.55:
                    col = brk[2]
                else:
                    col = brk[1]
            c.px(x, y, col)

    # Arched Glowing Firebox Opening in Front Center (x=12..20, y=22..28)
    c.rect(12, 23, 20, 27, dwd[0])
    c.hline(13, 19, 22, dwd[0])
    c.hline(13, 19, 21, sto[4])  # stone lintel arch over firebox
    # Glowing charcoal embers & dancing bright flame inside stove!
    c.rect(13, 24, 19, 27, red[1])
    c.rect(14, 25, 18, 27, red[3])
    c.hline(14, 18, 26, org[4])
    c.hline(15, 17, 25, org[5])
    c.px(16, 24, org[4])
    c.px(16, 26, whi[6])  # white-hot coal heart

    # 3/4 Stove Top Brick Rim & Dark Cast-Iron Burner Ring (cx=16.0, cy=17.2, rx=10.4, ry=3.4)
    c.ellipse(16.0, 17.2, 10.5, 3.5, dwd[0])
    c.ellipse(16.0, 17.2, 9.6, 2.7, sto[4])
    c.hline(8, 17, 15, sto[5])
    c.ellipse(16.0, 17.4, 7.6, 2.0, kur[1])
    c.ellipse(16.0, 17.4, 6.8, 1.5, stl[2])

    # --- High Arched Iron Overhead Bail Handle & Right Pouring Grip ---
    # Overhead bail handle arching from (x=10, y=11) over top (y=3) to (x=22, y=11)
    for x in range(10, 23):
        hy = int(round(3.0 + 0.16 * (x - 16.0) ** 2))
        c.px(x, hy, kur[0])
        c.px(x, hy + 1, stl[4] if x < 17 else kur[2])
    # Braided rattan grip wrap at apex of bail handle (x=14..18, y=3..4)
    for rx_h in range(14, 19):
        c.px(rx_h, 3, cha[7] if rx_h % 2 == 0 else cha[5])
        c.px(rx_h, 4, dwd[1])

    # Rear-right angled wooden counter-handle for one-hand martial-arts tea pouring (x=23..29, y=9..13)
    c.line(22, 12, 28, 9, dwd[0])
    c.line(22, 13, 29, 10, dwd[0])
    c.line(23, 12, 28, 10, cha[6])
    c.px(29, 9, org[4])  # brass end cap

    # --- Gleaming Oversized Burnished Copper Kettle Belly (cx=16.0, cy=13.2, rx=7.4, ry=5.2) ---
    c.ellipse(16.0, 13.4, 7.6, 5.3, dwd[0])
    for y in range(8, 19):
        for x in range(9, 24):
            dx = (x - 16.0) / 7.0
            dy = (y - 13.4) / 4.8
            if dx * dx + dy * dy <= 1.0:
                light = -dx * 0.68 - dy * 0.52
                if y == 14:
                    # Hammered horizontal lap-joint copper girdle seam
                    col = org[5] if dx < -0.1 else (aka[4] if dx < 0.35 else brk[1])
                elif y >= 17:
                    # Fire-warmed dark copper base sitting in burner ring
                    col = aka[3] if dx < 0 else brk[1]
                else:
                    if light > 0.56:
                        col = aka[7]
                    elif light > 0.28:
                        col = org[4]
                    elif light > -0.05:
                        col = aka[5]
                    elif light > -0.38:
                        col = aka[4]
                    else:
                        col = brk[2]
                c.px(x, y, col)

    # Specular white-gold gleam on upper-left copper dome
    c.px(12, 11, whi[6])
    c.px(13, 11, org[5])
    c.px(12, 12, org[5])

    # Domed Copper Kettle Lid & Brass Knob Finial (cx=16.0, cy=8.4, rx=4.6, ry=1.8)
    c.ellipse(16.0, 8.5, 4.8, 1.9, dwd[0])
    c.ellipse(16.0, 8.5, 4.0, 1.3, aka[5])
    c.hline(13, 16, 8, org[5])
    # Brass finial knob at (16, 6..7)
    c.rect(15, 6, 17, 7, dwd[0])
    c.px(16, 6, whi[6])
    c.px(16, 7, org[5])

    # --- Iconic Long Sweeping Gooseneck Copper Spout on Left + Boiling Steam Wisps ---
    # Sweeping spout from lower-left belly (x=9, y=15) up-left to narrow nozzle tip (x=2, y=6)
    spout_pts = [
        (9, 15, 2),
        (8, 14, 2),
        (7, 13, 2),
        (6, 12, 1),
        (5, 10, 1),
        (4, 9, 1),
        (3, 7, 1),
        (2, 6, 1),
    ]
    for sx, sy, thick in spout_pts:
        c.rect(sx - 1, sy - 1, sx + thick, sy + 1, dwd[0])
    for idx_s, (sx, sy, thick) in enumerate(spout_pts):
        # Brass reinforcing band mid-spout
        if idx_s == 3:
            c.px(sx, sy, org[5])
            c.px(sx + 1, sy, org[4])
        else:
            c.px(sx, sy, org[5] if idx_s % 2 == 0 else aka[6])
            if thick > 1:
                c.px(sx + 1, sy, aka[4])
    # Tiny dark nozzle opening at (1, 6)
    c.px(1, 6, dwd[0])
    c.px(2, 6, org[5])

    # Crisp curling white steam puffs rising from boiling spout tip (x=1..5, y=1..5)
    for stx, sty, scol in (
        (1, 4, whi[6]),
        (2, 4, cwh[4]),
        (2, 3, whi[6]),
        (3, 3, whi[5]),
        (2, 2, cwh[4]),
        (3, 1, whi[6]),
        (4, 1, cwh[3]),
    ):
        c.px(stx, sty, scol)

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-inn-part — 48x32px (3x2, Class A)
# 객잔 좌석 칸막이 격자 나무 발 — Carved lattice rosewood tavern divider
# screen separating dining tables.
# ---------------------------------------------------------------------------
def make_inn_part() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadows beneath 3 transverse shoe feet & screen span
    for fx in (3, 21, 39):
        c.rect(fx, 29, fx + 5, 30, kur[0])
        c.hline(fx + 1, fx + 4, 31, kur[1])
    c.hline(8, 40, 29, kur[0])

    # --- Three 3/4 Transverse Stabilizer Shoe Feet (x=3..8, 21..26, 39..44, y=24..30) ---
    for fx in (3, 21, 39):
        c.rect(fx, 24, fx + 5, 30, dwd[0])
        c.px(fx, 24, None)
        c.px(fx + 5, 24, None)
        # Visible 3/4 top plane of transverse shoe foot (y=25..27)
        c.rect(fx + 1, 25, fx + 4, 27, aka[4])
        c.hline(fx + 1, fx + 4, 25, cha[6])
        # Front cut face of foot (y=28..29) + brass upright socket clip
        c.rect(fx + 1, 28, fx + 4, 29, brk[1])
        c.hline(fx + 2, fx + 3, 27, org[4])

    # --- Three-Panel Rosewood Divider Screen Frame (x=4..43, y=2..27) ---
    # Outer darkwood bounding frame for solid zones & rails
    # Top 3/4 horizontal rail (y=3..5) showing distinct top plane (y=3..4) + front edge (y=5)
    c.rect(4, 3, 43, 5, dwd[0])
    c.hline(5, 42, 3, cha[6])   # 3/4 top edge highlight
    c.hline(5, 42, 4, aka[4])   # 3/4 top rail surface
    c.hline(5, 42, 5, brk[2])   # front bevel

    # Middle waist rail (y=19..20) & lower bottom frame rail (y=26..27)
    c.rect(4, 19, 43, 20, dwd[0])
    c.hline(5, 42, 19, aka[4])
    c.rect(4, 26, 43, 27, dwd[0])
    c.hline(5, 42, 26, brk[2])

    # Lower Solid Carved Rosewood Dado Kick-Panels (y=21..25 across 3 bays)
    bays = [(7, 16), (19, 28), (31, 40)]
    for bx0, bx1 in bays:
        c.rect(bx0, 21, bx1, 25, dwd[1])
        c.frame(bx0, 21, bx1, 25, aka[3])
        c.hline(bx0 + 1, bx1 - 1, 22, aka[4])
        c.rect(bx0 + 1, 23, bx1 - 1, 24, brk[2])
        # Subtle gilded cloud-scroll bar in dado center
        mcx = (bx0 + bx1) // 2
        c.hline(mcx - 1, mcx + 1, 23, cha[6])

    # Four Vertical Structural Rosewood Stiles + Carved Brass Post Finials (x=4..6, 17..18, 29..30, 41..43)
    stiles = [(4, 6), (17, 18), (29, 30), (41, 43)]
    for sx0, sx1 in stiles:
        c.rect(sx0, 3, sx1, 27, dwd[0])
        c.vline(sx0 + 1 if sx1 - sx0 >= 2 else sx0, 4, 26, aka[4] if sx0 < 25 else aka[3])
        if sx1 - sx0 >= 2:
            c.vline(sx1 - 1, 4, 26, brk[2])
        # Brass post finial cap peeking at y=1..2
        fcx = (sx0 + sx1) // 2
        c.rect(fcx, 1, fcx + 1, 2, dwd[0])
        c.px(fcx, 1, org[5])
        c.px(fcx, 2, org[4])

    # --- Upper Openwork Carved Chinese Rosewood Fretwork Lattice (격자 나무 발, y=6..18) ---
    # Leave background inside bays transparent (alpha=0) so floor & diners peek through!
    for bay_idx, (bx0, bx1) in enumerate(bays):
        # Inner darkwood border lining the openwork window
        c.frame(bx0, 6, bx1, 18, dwd[0])
        # Crisp interlocking Chinese cross-lattice mullions (horizontal bars at y=9, 12, 15; vertical bars at bx0+3, bx0+6)
        for ly in (9, 12, 15):
            c.hline(bx0 + 1, bx1 - 1, ly, aka[4])
            c.hline(bx0 + 1, bx1 - 1, ly + 1, dwd[0])  # 3/4 underside thickness of horizontal lattice bar!
        for lx in (bx0 + 3, bx0 + 6):
            c.vline(lx, 7, 17, aka[4])
            c.vline(lx + 1, 7, 17, dwd[0])             # 3/4 side thickness of vertical lattice mullion!
            # Clean intersection highlights
            for ly in (9, 12, 15):
                c.px(lx, ly, cha[6])

        # Corner fret hooks inside each panel
        c.px(bx0 + 1, 7, aka[4])
        c.px(bx1 - 1, 7, aka[3])
        c.px(bx0 + 1, 17, aka[3])
        c.px(bx1 - 1, 17, aka[3])

        # Center panel features a carved gilded auspicious lozenge medallion (cx=23.5, cy=12.0)
        if bay_idx == 1:
            c.rect(21, 10, 26, 14, dwd[0])
            c.frame(22, 11, 25, 13, org[4])
            c.px(22, 11, org[5])
            c.px(23, 11, cha[7])
            c.rect(23, 12, 24, 12, aka[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-inn-rug — 32x32px (2x2, Class C, decal)
# 객잔 입구 붉은 복(福)자 바닥 깔개(바닥) — Walkable faded crimson woven
# tavern entrance runner with gold border.
# ---------------------------------------------------------------------------
def make_inn_rug() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    brk = R["brick"]
    cha = R["cha"]
    org = R["orange"]
    ced = R["cedar"]

    # Strictly Class C walkable floor decal: ZERO drop shadow, ZERO raised front wall!
    # Knotted golden-cream woven hemp fringes on left (x=0..1) & right (x=30..31) ends (y=5..26)
    for y in range(5, 27):
        if y % 2 == 1:
            # Left knotted fringe tassel
            c.px(0, y, cha[6] if (y % 4 == 1) else ced[5])
            c.px(1, y, cha[7])
            # Right knotted fringe tassel
            c.px(30, y, cha[6])
            c.px(31, y, ced[4] if (y % 4 == 1) else cha[5])
        else:
            # Subtle short knot root at selvedge
            c.px(1, y, mapl[1])
            c.px(30, y, mapl[1])

    # Outer dark crimson-maroon woven selvedge border (x=2..29, y=4..27)
    c.rect(2, 4, 29, 27, mapl[0])
    # Slightly rounded corner selvedge notches for authentic hand-loomed look
    for cx_c, cy_c in ((2, 4), (29, 4), (2, 27), (29, 27)):
        c.px(cx_c, cy_c, None)
    c.hline(3, 28, 5, mapl[2])
    c.vline(3, 5, 26, mapl[2])

    # --- Woven Faded Crimson Carpet Field (x=3..28, y=5..26) ---
    for y in range(5, 27):
        for x in range(3, 29):
            # Gentle foot-traffic wear patina in central walkway zone
            dist = math.hypot((x - 15.5) / 11.0, (y - 15.5) / 9.0)
            weave = (x + y) % 2 == 0
            if dist < 0.52:
                col = red[3] if weave else mapl[4]
            elif dist < 0.88:
                col = mapl[3] if weave else red[2]
            else:
                col = red[2] if weave else mapl[2]
            # Subtle horizontal warp/weft slub lines
            if y % 4 == 0 and (x * 3 + y) % 7 == 0:
                col = red[4] if dist < 0.7 else mapl[3]
            c.px(x, y, col)

    # --- Woven Gold Thread Meander / Fretwork Border Band (x=4..27, y=6..25) ---
    # Outer gold line (x=4..27, y=6..25) & inner thin gold pinstripe (x=6..25, y=8..23)
    for x in range(4, 28):
        g_top = cha[7] if x % 2 == 0 else org[4]
        g_bot = org[4] if x % 2 == 0 else cha[6]
        c.px(x, 6, g_top)
        c.px(x, 25, g_bot)
    for y in range(6, 26):
        g_l = cha[7] if y % 2 == 0 else org[4]
        g_r = org[4] if y % 2 == 0 else cha[6]
        c.px(4, y, g_l)
        c.px(27, y, g_r)

    # Dark crimson channel inside border (x=5..26, y=7..24) + golden corner Greek-key fret knots!
    c.frame(5, 7, 26, 24, mapl[1])
    c.frame(6, 8, 25, 23, cha[5])
    for kx0, ky0, sx, sy in ((5, 7, 1, 1), (26, 7, -1, 1), (5, 24, 1, -1), (26, 24, -1, -1)):
        c.px(kx0, ky0, cha[7])
        c.px(kx0 + sx, ky0, org[5])
        c.px(kx0, ky0 + sy, org[5])
        c.px(kx0 + 2 * sx, ky0 + 2 * sy, cha[7])

    # --- Central Golden Auspicious Octagonal Frame + Crisp Embroidered '福' (복) Character ---
    # Subtle dark crimson cushion halo behind golden '福' embroidery so every stroke pops cleanly
    c.rect(10, 9, 21, 22, mapl[1])
    c.frame(10, 9, 21, 22, org[3])
    for ocx, ocy in ((10, 9), (21, 9), (10, 22), (21, 22)):
        c.px(ocx, ocy, mapl[2])
        c.px(ocx + (1 if ocx == 10 else -1), ocy + (1 if ocy == 9 else -1), cha[6])

    # Crisp 9x11 pixel-embroidered '福' (복) centered at x=12..20, y=10..20!
    gold_hi = cha[7]
    gold_md = org[5]

    def emb(gx: int, gy: int, hi: bool = True) -> None:
        c.px(gx, gy, gold_hi if hi else gold_md)
        # Subtle dark maroon stitch depth directly below if background is not gold
        if c.buf[gy + 1, gx, 0] == mapl[1][0] and c.buf[gy + 1, gx, 1] == mapl[1][1]:
            c.px(gx, gy + 1, mapl[0])

    # Left radical '礻' (x=12..14, y=10..20)
    emb(13, 10, True)         # top dot
    emb(12, 12, True)         # horizontal bar 'フ'
    emb(13, 12, True)
    emb(14, 12, False)
    emb(13, 13, True)         # diagonal turn
    for sy in range(14, 21):  # vertical stem
        emb(13, sy, sy < 18)
    emb(12, 15, False)        # left side flick
    emb(14, 15, False)        # right side dot

    # Right phonetic '畐' (x=16..20, y=10..20)
    # 1) Top stroke '一' (x=16..20, y=10)
    for gx in range(16, 21):
        emb(gx, 10, gx < 19)

    # 2) Middle hollow box '口' (x=17..19, y=12..14; (18,13) stays crimson hole!)
    for gx in range(17, 20):
        emb(gx, 12, True)
        emb(gx, 14, False)
    emb(17, 13, True)
    emb(19, 13, False)
    c.px(18, 13, mapl[1])     # ensure crisp hollow center of '口'

    # 3) Bottom 5x5 field '田' (x=16..20, y=16..20 with 4 crisp crimson windows!)
    for gx in range(16, 21):
        emb(gx, 16, True)
        emb(gx, 18, gx <= 18)
        emb(gx, 20, False)
    for gy in range(16, 21):
        emb(16, gy, True)
        emb(18, gy, gy <= 18)
        emb(20, gy, False)
    # Ensure the 4 quadrants of '田' remain clean dark crimson holes!
    for hx, hy in ((17, 17), (19, 17), (17, 19), (19, 19)):
        c.px(hx, hy, mapl[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-inn-cnt", 4, 2, "Class A", make_inn_cnt),
    ("mu-w02-inn-wine", 3, 3, "Class A", make_inn_wine),
    ("mu-w02-inn-tbl8", 3, 3, "Class A", make_inn_tbl8),
    ("mu-w02-inn-tblr", 3, 3, "Class A", make_inn_tblr),
    ("mu-w02-inn-keg", 3, 2, "Class A", make_inn_keg),
    ("mu-w02-inn-flag", 2, 3, "Class A", make_inn_flag),
    ("mu-w02-inn-menu", 2, 3, "Class A", make_inn_menu),
    ("mu-w02-inn-tea", 2, 2, "Class A", make_inn_tea),
    ("mu-w02-inn-part", 3, 2, "Class A", make_inn_part),
    ("mu-w02-inn-rug", 2, 2, "Class C (decal)", make_inn_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b01 Jianghu Inn Hall, Counter & Wine Jars (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
