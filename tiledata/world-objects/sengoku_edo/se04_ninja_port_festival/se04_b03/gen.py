#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se04_b03.

World: sengoku_edo / Category: se04_ninja_port_festival / Batch: se04_b03
Title: 에도 여름 마쓰리·미코시 가마·금붕어 뜨기·제등 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


def draw_bamboo_foliage_puff(
    c: Canvas,
    lobes: list[tuple[float, float, float, float]],
    seed_off: int = 0,
) -> None:
    """Paint organic, irregular, multi-lobed bamboo leaf clusters with top-left sunlit blades."""
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]

    xs = [int(cx - rx - 2) for cx, _, rx, _ in lobes] + [int(cx + rx + 2) for cx, _, rx, _ in lobes]
    ys = [int(cy - ry - 2) for _, cy, _, ry in lobes] + [int(cy + ry + 2) for _, cy, _, ry in lobes]
    x0, x1 = max(0, min(xs)), min(c.w - 1, max(xs))
    y0, y1 = max(0, min(ys)), min(c.h - 1, max(ys))

    min_cx = min(cx for cx, _, _, _ in lobes)
    max_cx = max(cx for cx, _, _, _ in lobes)
    min_cy = min(cy for _, cy, _, _ in lobes)
    max_cy = max(cy for _, cy, _, _ in lobes)

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best = 99.0
            for idx, (cx, cy, rx, ry) in enumerate(lobes):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                # Asymmetric bamboo-blade jitter so edges form organic irregular multi-lobed tufts
                jitter = (((x * 11 + y * 17 + idx * 7 + seed_off) % 7) - 3) * 0.08
                d = dx * dx + dy * dy + jitter
                if d < best:
                    best = d
            if best <= 1.0:
                mask.add((x, y))

    # Add irregular drooping narrow bamboo leaf tips around lower & side perimeter
    tips: list[tuple[int, int]] = []
    for (x, y) in list(mask):
        h = (x * 13 + y * 23 + seed_off) % 11
        if (x, y + 1) not in mask and h in (0, 3):
            if 0 <= y + 1 < c.h:
                tips.append((x, y + 1))
                if h == 0 and 0 <= y + 2 < c.h and 0 <= x - 1 < c.w:
                    tips.append((x - 1, y + 2))
        if (x - 1, y) not in mask and h == 2 and 0 <= x - 1 < c.w:
            tips.append((x - 1, y))
        if (x + 1, y) not in mask and h == 5 and 0 <= x + 1 < c.w:
            tips.append((x + 1, y))
    for pt in tips:
        mask.add(pt)

    span_x = max(1.0, max_cx - min_cx + 4.0)
    span_y = max(1.0, max_cy - min_cy + 4.0)
    for (x, y) in mask:
        nx = (x - min_cx + 2.0) / span_x
        ny = (y - min_cy + 2.0) / span_y
        light = 1.0 - (0.52 * nx + 0.58 * ny)
        blade = ((x * 5 + y * 9 + seed_off) % 5) * 0.06
        score = light + blade
        on_bottom = (x, y + 1) not in mask
        on_top = (x, y - 1) not in mask
        if on_bottom and ny > 0.55:
            col = fol[1]
        elif score > 0.78 or (on_top and nx < 0.55):
            col = grn[4] if (x + y) % 2 == 0 else fol[5]
        elif score > 0.56:
            col = grn[3] if (x * 3 + y) % 3 != 0 else mid[5]
        elif score > 0.34:
            col = fol[3] if (x + y) % 2 == 0 else grn[2]
        else:
            col = fol[2] if (x + y) % 3 != 0 else mid[2]
        c.px(x, y, col)


def draw_chochin(
    c: Canvas,
    cx: int,
    top_y: int,
    w: int = 5,
    h: int = 8,
    kohaku: bool = True,
    lit_core: bool = True,
) -> None:
    """Draw a crisp 3/4 glowing festival paper chochin lantern with black-lacquer collars."""
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]

    x0 = cx - w // 2
    x1 = x0 + w - 1
    # Top hook & black lacquer collar
    c.hline(x0 + 1, x1 - 1, top_y, kur[1])
    if w >= 5:
        c.px(x0 + 1, top_y, kur[3])

    body_y0 = top_y + 1
    body_y1 = top_y + h - 2
    split_y = (body_y0 + body_y1) // 2

    for y in range(body_y0, body_y1 + 1):
        narrow = (y == body_y0 or y == body_y1) and h >= 7
        lx0 = x0 + (1 if narrow and w >= 6 else 0)
        lx1 = x1 - (1 if narrow and w >= 6 else 0)
        is_white_half = kohaku and (y > split_y)
        rib = ((y - body_y0) % 2 == 1)
        for x in range(lx0, lx1 + 1):
            rel_x = x - lx0
            span = max(1, lx1 - lx0)
            if is_white_half:
                if rel_x == 0:
                    col = whi[6]
                elif rel_x == span:
                    col = crm[3]
                elif lit_core and 0 < rel_x < span and y == split_y + 1:
                    col = yel[5]
                else:
                    col = crm[5] if rib else whi[6]
            else:
                if rel_x == 0:
                    col = red[4] if not rib else org[4]
                elif rel_x == span:
                    col = red[1] if rib else red[2]
                elif lit_core and 1 <= rel_x <= span - 1 and body_y0 + 1 <= y <= split_y:
                    col = yel[5] if (rel_x == 1 or w <= 5) else org[5]
                else:
                    col = org[4] if not rib else red[3]
            c.px(x, y, col)

    # Bottom black lacquer collar & hanging gold/red tassel
    c.hline(x0 + 1, x1 - 1, top_y + h - 1, kur[0])
    c.px(cx, top_y + h, org[4] if kohaku else cha_gold())


def cha_gold() -> tuple[int, int, int, int]:
    return R["cha"][6]


# ---------------------------------------------------------------------------
# 1. se-w04-fst-miko (4x3 = 64x48, Class A)
# 황금 봉황 장식 화려한 축제 미코시(신가마)
# Ornate black-and-gold lacquered portable festival shrine topped with a gleaming golden phoenix.
# ---------------------------------------------------------------------------
def make_fst_miko() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow beneath left & right wooden trestle stands (uma) and shrine core
    c.rect(10, 44, 21, 46, asp[0])
    c.rect(42, 44, 53, 46, asp[0])
    c.rect(20, 44, 43, 45, asp[1])
    c.hline(12, 51, 46, asp[1])

    # --- 1) Twin Dark-Timber Sawhorse Resting Stands (Uma) at x=12..19 and x=44..51, y=35..45 ---
    for ux0 in (12, 44):
        # Rear & front splayed trestle legs
        c.line(ux0 + 2, 35, ux0, 45, dwd[2])
        c.line(ux0 + 3, 35, ux0 + 1, 45, wod[3])
        c.line(ux0 + 5, 35, ux0 + 7, 45, dwd[1])
        c.line(ux0 + 4, 35, ux0 + 6, 45, wod[2])
        # Horizontal crossbar & top saddle block
        c.hline(ux0 + 1, ux0 + 6, 41, wod[3])
        c.hline(ux0 + 1, ux0 + 6, 42, dwd[1])
        c.rect(ux0 + 1, 34, ux0 + 6, 36, wod[4])
        c.hline(ux0 + 1, ux0 + 6, 34, ced[4])
        c.px(ux0 + 3, 35, cha[6])

    # --- 2) Rear Carrying Pole (Katsugi-bo) & Cross-Beams (x=2..61, y=31..33) ---
    c.rect(2, 31, 61, 33, ced[3])
    c.hline(2, 61, 31, ced[5])
    c.hline(2, 61, 33, wod[2])
    # Engraved golden kanagu end caps on rear pole
    for ex0 in (2, 59):
        c.rect(ex0, 31, ex0 + 2, 33, org[4])
        c.hline(ex0, ex0 + 2, 31, cha[7])
        c.px(ex0 + 1, 32, yel[5])
    # Red-and-white kohaku cloth wraps on rear pole
    for wx in range(7, 12):
        col = whi[6] if wx % 2 == 0 else red[3]
        c.vline(wx, 31, 33, col)
    for wx in range(52, 57):
        col = whi[6] if wx % 2 == 0 else red[3]
        c.vline(wx, 31, 33, col)

    # Transverse cross-beams connecting rear & front carrying poles (x=15..17, x=46..48, y=32..38)
    for tx0 in (15, 46):
        c.rect(tx0, 32, tx0 + 2, 38, ced[4])
        c.vline(tx0, 32, 38, ced[5])
        c.vline(tx0 + 2, 32, 38, wod[2])
        # Thick red-white lashing knots locking beams together
        c.rect(tx0, 35, tx0 + 2, 37, red[3])
        c.px(tx0 + 1, 35, whi[6])
        c.px(tx0, 36, whi[5])

    # --- 3) Black-and-Gold Lacquered Daiwa Pedestal & Vermilion Koran Balustrade (x=18..45, y=27..37) ---
    # Pedestal base box
    c.rect(18, 30, 45, 37, kur[0])
    c.rect(19, 31, 44, 33, kur[3])
    c.hline(19, 41, 31, kur[4])  # 3/4 top deck sheen
    c.hline(18, 45, 34, cha[6])  # gold trim molding
    # Ornate golden dragon-scroll panels along pedestal front skirt
    for px0, px1 in ((20, 26), (28, 35), (37, 43)):
        c.rect(px0, 35, px1, 36, dwd[1])
        c.hline(px0 + 1, px1 - 1, 35, org[4])
        c.px((px0 + px1) // 2, 35, cha[7])

    # Vermilion & Gold Koran Railing around shrine gallery (x=19..44, y=26..31)
    c.hline(19, 44, 27, red[4])
    c.hline(19, 44, 29, red[2])
    for rx in (19, 23, 27, 36, 40, 44):
        c.vline(rx, 26, 30, red[3])
        c.px(rx, 26, cha[7])  # golden giboshi post cap

    # --- 4) Glossy Black-Urushi Shrine Sanctuary (Do) & Golden Lattice Doors (x=22..41, y=19..30) ---
    c.rect(22, 19, 41, 30, kur[0])
    c.rect(23, 20, 40, 29, kur[1])
    # Carved golden corner dragon pillars
    for px in (23, 24, 39, 40):
        c.vline(px, 20, 29, org[4] if px in (24, 40) else cha[7])
    # Side gold lattice panels with crimson silk backing
    for sx0 in (25, 37):
        c.rect(sx0, 21, sx0 + 1, 28, red[2])
        for sy in range(21, 29, 2):
            c.px(sx0, sy, cha[6])
            c.px(sx0 + 1, sy + 1, org[4])

    # Central double golden sanctuary doors (Mitobira) & sacred mirror (x=28..35, y=20..30)
    c.rect(28, 20, 35, 30, org[4])
    c.frame(28, 20, 35, 30, cha[7])
    c.vline(31, 20, 30, dwd[1])  # center door seam
    c.vline(32, 20, 30, cha[6])
    # Sacred circular golden mirror (Shinkyo) gleaming inside
    c.rect(30, 22, 33, 25, yel[5])
    c.px(30, 22, whi[6])
    c.px(33, 25, org[5])

    # Miniature golden Torii gate standing on front gallery step (x=27..36, y=24..31)
    c.hline(26, 37, 24, cha[7])
    c.hline(27, 36, 25, org[5])
    c.vline(28, 25, 31, cha[7])
    c.vline(35, 25, 31, org[4])

    # --- 5) Front Carrying Pole (Katsugi-bo) & Braided Ceremonial Ropes (x=1..62, y=36..39) ---
    c.rect(1, 36, 62, 39, ced[4])
    c.hline(1, 62, 36, ced[6])  # bright sunlit top edge of front pole
    c.hline(1, 62, 38, ced[3])
    c.hline(1, 62, 39, wod[2])
    # Ornate embossed gold kanagu end-caps on front pole
    for ex0 in (1, 59):
        c.rect(ex0, 36, ex0 + 3, 39, org[4])
        c.hline(ex0, ex0 + 3, 36, yel[5])
        c.hline(ex0, ex0 + 3, 37, cha[7])
        c.px(ex0 + 1, 38, org[5])
    # Red-and-white kohaku shoulder cloth wraps on front pole
    for wx in range(7, 13):
        col = whi[6] if wx % 2 == 0 else red[4]
        c.vline(wx, 36, 38, col)
        c.px(wx, 39, crm[3] if wx % 2 == 0 else red[1])
    for wx in range(51, 57):
        col = whi[6] if wx % 2 == 0 else red[3]
        c.vline(wx, 36, 38, col)
        c.px(wx, 39, crm[3] if wx % 2 == 0 else red[1])

    # Heavy festive crimson-and-white braided ceremonial ropes (Kazari-tsuna) looping from eaves to poles
    left_rope = [
        (17, 19), (16, 21), (15, 23), (14, 25), (13, 28), (12, 31), (11, 34), (11, 36),
    ]
    right_rope = [
        (46, 19), (47, 21), (48, 23), (49, 25), (50, 28), (51, 31), (52, 34), (52, 36),
    ]
    for idx_r, (rx, ry) in enumerate(left_rope):
        c.px(rx, ry, whi[6] if idx_r % 2 == 0 else red[4])
        c.px(rx + 1, ry, red[3] if idx_r % 2 == 0 else crm[5])
    for idx_r, (rx, ry) in enumerate(right_rope):
        c.px(rx, ry, whi[6] if idx_r % 2 == 0 else red[3])
        c.px(rx - 1, ry, red[2] if idx_r % 2 == 0 else crm[4])
    # Lush crimson-and-gold rope tassels hanging below front pole knots (x=10..12, x=51..53, y=39..43)
    for tx in (11, 52):
        c.px(tx, 39, cha[7])
        c.rect(tx - 1, 40, tx + 1, 42, red[3])
        c.px(tx - 1, 43, org[5])
        c.px(tx + 1, 43, cha[7])

    # --- 6) Grand Curved Black-and-Gold Hogyo Pagoda Roof (Yane, x=11..52, y=9..21) ---
    # Under-eave red-and-gold kumimono bracket frieze (x=20..43, y=19..20)
    c.rect(20, 19, 43, 20, mapl[2])
    for bx in range(21, 43, 3):
        c.px(bx, 19, cha[7])
        c.px(bx + 1, 20, org[4])

    # Curved 3/4 black-urushi pagoda roof tiers flaring from top roban (x=27..36, y=9) to wide upturned eaves (x=11..52, y=18)
    roof_spans = [
        (9, 27, 36),
        (10, 26, 37),
        (11, 24, 39),
        (12, 22, 41),
        (13, 20, 43),
        (14, 18, 45),
        (15, 16, 47),
        (16, 13, 50),
        (17, 11, 52),
        (18, 13, 50),
    ]
    for ry, rx0, rx1 in roof_spans:
        for rx in range(rx0, rx1 + 1):
            if rx < 25:
                col = kur[4] if (rx + ry) % 4 == 0 else kur[3]
            elif rx <= 38:
                col = kur[2] if ry < 15 else kur[1]
            else:
                col = kur[1] if rx < rx1 - 1 else kur[0]
            c.px(rx, ry, col)

    # Upturned sweeping golden warabite corner curls at outer eave tips (x=10..13, x=50..53, y=15..17)
    c.px(10, 16, yel[5])
    c.px(11, 16, cha[7])
    c.px(11, 17, org[5])
    c.px(53, 16, cha[7])
    c.px(52, 16, org[5])
    c.px(52, 17, org[4])

    # Four sweeping golden corner ridge ribs (Kudari-mune) radiating down the roof slopes
    c.line(27, 9, 12, 17, cha[7])
    c.line(28, 10, 13, 18, org[5])
    c.line(36, 9, 51, 17, org[5])
    c.line(35, 10, 50, 18, org[4])
    # Inner front hip ribs
    c.line(28, 10, 20, 18, cha[6])
    c.line(35, 10, 43, 18, org[4])
    # Golden front eave fascia & central arched Kara-hafu gable crest (x=25..38, y=13..18)
    c.hline(13, 50, 18, cha[7])
    c.hline(27, 36, 14, cha[7])
    c.hline(25, 38, 15, org[5])
    c.rect(29, 15, 34, 17, nav[1])
    c.rect(30, 15, 33, 17, yel[5])  # gleaming golden family mon inside gable
    c.px(31, 16, org[5])

    # Shimmering hanging golden yoraku chime pendants beneath the four roof corners
    for cx_b, cy_b in ((12, 19), (20, 19), (43, 19), (51, 19)):
        c.px(cx_b, cy_b, yel[5])
        c.px(cx_b, cy_b + 1, org[4])

    # --- 7) Gleaming Sculpted Golden Phoenix (Ho-oh) Atop Roof Peak (x=23..40, y=1..9) ---
    # Octagonal gilded roban crown pedestal (x=28..35, y=8..9)
    c.rect(28, 8, 35, 9, org[4])
    c.hline(28, 34, 8, cha[7])

    # Sculpted golden Ho-oh phoenix with proud crested head, arched chest & grand outspread wings
    phoenix_px = [
        # Plumed head & beak facing left (y=1..3)
        (29, 1, yel[5]), (31, 1, cha[7]),
        (28, 2, org[5]), (29, 2, whi[6]), (30, 2, yel[5]), (31, 2, org[5]),
        (30, 3, yel[5]), (31, 3, cha[7]),
        # Arched golden breast, body & legs on pedestal (y=4..7)
        (30, 4, whi[6]), (31, 4, yel[5]), (32, 4, cha[7]),
        (30, 5, yel[5]), (31, 5, cha[7]), (32, 5, org[5]), (33, 5, org[4]),
        (30, 6, cha[7]), (31, 6, org[5]), (32, 6, org[4]),
        (30, 7, org[5]), (32, 7, org[4]),
        # Sweeping sunlit LEFT wing flaring high (x=23..29, y=2..6)
        (23, 2, whi[6]), (24, 2, yel[5]),
        (24, 3, whi[6]), (25, 3, yel[5]), (26, 3, cha[7]),
        (25, 4, yel[5]), (26, 4, yel[5]), (27, 4, cha[7]), (28, 4, org[5]), (29, 4, cha[7]),
        (24, 5, cha[7]), (26, 5, org[5]), (27, 5, cha[7]), (28, 5, org[4]), (29, 5, org[5]),
        (26, 6, org[4]), (28, 6, org[4]),
        # Sweeping RIGHT wing flaring high (x=33..40, y=2..6)
        (39, 2, yel[5]), (40, 2, cha[7]),
        (37, 3, yel[5]), (38, 3, cha[7]), (39, 3, org[5]),
        (33, 4, cha[7]), (34, 4, yel[5]), (35, 4, cha[7]), (36, 4, org[5]), (37, 4, org[4]),
        (34, 5, org[5]), (35, 5, org[4]), (36, 5, cha[6]), (38, 5, org[4]),
        # Cascading golden tail plumes (x=34..39, y=6..8)
        (34, 6, cha[7]), (35, 6, yel[5]), (36, 6, org[5]),
        (35, 7, cha[7]), (37, 7, org[5]), (38, 7, cha[6]),
        (37, 8, org[4]), (39, 8, cha[6]),
    ]
    for px, py, pcol in phoenix_px:
        c.px(px, py, pcol)

    return c


# ---------------------------------------------------------------------------
# 2. se-w04-fst-fish (4x3 = 64x48, Class A)
# 물 담긴 나무 수조 금붕어 뜨기(킹교스쿠이) 노점
# Festive striped-awning street stall with shallow tank gleaming with tiny bright-orange goldfish.
# ---------------------------------------------------------------------------
def make_fst_fish() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    pnk = R["pink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow beneath street stall & wooden side bucket
    c.rect(4, 44, 59, 46, asp[0])
    c.hline(6, 57, 47, asp[1])

    # --- 1) Lower Stall Timber Legs & Red-White Pleated Kohaku-Maku Skirt (x=5..58, y=33..44) ---
    c.rect(6, 34, 57, 44, dwd[1])
    # Pleated vertical red-and-white festival bunting across front skirt (x=8..49, y=35..44)
    for x in range(8, 50):
        stripe = ((x - 8) // 4) % 2
        fold = (x - 8) % 4
        for y in range(35, 45):
            under_shadow = (y == 35)
            if stripe == 0:
                if under_shadow:
                    col = red[1]
                elif fold == 0:
                    col = red[4]
                elif fold == 3:
                    col = red[1]
                else:
                    col = red[3] if y < 42 else red[2]
            else:
                if under_shadow:
                    col = crm[3]
                elif fold == 0:
                    col = whi[6]
                elif fold == 3:
                    col = crm[3]
                else:
                    col = whi[5] if y < 42 else crm[4]
            c.px(x, y, col)
    # Golden braided waist cord along top of bunting
    c.hline(8, 49, 35, cha[6])

    # Corner cedar timber legs (x=5..7, x=55..57)
    for lx0 in (5, 55):
        c.rect(lx0, 33, lx0 + 2, 44, wod[3])
        c.vline(lx0, 33, 44, ced[4])
        c.vline(lx0 + 2, 33, 44, dwd[2])

    # Wooden water refill bucket (Oke) resting at bottom right (x=49..56, y=37..45)
    c.rect(50, 38, 55, 44, ced[3])
    c.vline(50, 38, 44, ced[5])
    c.vline(55, 38, 44, wod[2])
    c.hline(50, 55, 40, stl[3])  # iron hoop
    c.hline(50, 55, 43, stl[2])  # lower iron hoop
    c.hline(50, 55, 37, ced[5])
    c.hline(51, 54, 38, gls[5])  # fresh water inside bucket

    # --- 2) 3/4 Shallow Cedar Water Tank & Side Poi Scoop Counter (x=4..59, y=19..34) ---
    # Outer wooden tank box & right service counter
    c.rect(4, 19, 59, 34, wod[2])
    # Top 3/4 cedar tank border rails
    c.rect(5, 19, 58, 32, ced[4])
    c.hline(5, 58, 19, ced[6])  # sunlit rear top arris
    c.vline(5, 19, 32, ced[5])  # sunlit left rim
    c.hline(5, 58, 32, ced[6])  # crisp front rim top highlight
    # Front vertical plank lip of tank (y=33..34)
    c.hline(5, 58, 33, ced[3])
    c.hline(5, 58, 34, wod[2])

    # --- 3) Shimmering Shallow Water Basin & Gleaming Orange Goldfish (x=8..44, y=21..31) ---
    # 3/4 Recessed inner tank walls (visible along top y=21 and left x=8)
    c.hline(8, 44, 21, wod[2])
    c.vline(8, 21, 31, wod[3])

    # Translucent shimmering festival water fill (x=9..44, y=22..31)
    for y in range(22, 32):
        for x in range(9, 45):
            if y == 22 or x == 9:
                # Cool submerged wall cast shadow inside water
                col = gls[2] if (x == 9 and y == 22) else gls[3]
            else:
                wave = (x * 3 + y * 5) % 11
                if wave == 0:
                    col = gls[5]
                elif wave in (1, 2):
                    col = tel[4]
                elif wave in (3, 4):
                    col = blu[4]
                else:
                    col = gls[4]
            c.px(x, y, col)

    # Sparkling water surface ripple rings & highlights
    for wx, wy in ((13, 24), (14, 24), (27, 23), (28, 23), (22, 29), (23, 29), (34, 25)):
        c.px(wx, wy, gls[6])
    c.px(14, 23, whi[6])
    c.px(28, 24, whi[6])
    c.px(41, 24, whi[6])

    # Helper for crisp miniature 3/4 swimming goldfish (head + plump body + delicate fanned tail)
    def goldfish(hx: int, hy: int, dx: int, dy: int, kind: str = "orange") -> None:
        if kind == "orange":
            c_head, c_body, c_tail = red[4], org[4], org[5]
        elif kind == "calico":
            c_head, c_body, c_tail = red[4], whi[6], org[5]
        else:  # black demekin moor
            c_head, c_body, c_tail = kur[0], kur[1], kur[2]
        c.px(hx, hy, c_head)
        c.px(hx + dx, hy + dy, c_body)
        if dy == 0:
            c.px(hx + dx * 2, hy - 1, whi[6] if kind != "black" else c_tail)
            c.px(hx + dx * 2, hy + 1, c_tail)
        else:
            c.px(hx + dx * 2, hy + dy, whi[6] if kind != "black" else c_tail)
            c.px(hx + dx, hy + dy * 2, c_tail)

    # 8 lively goldfish darting in varied directions across the glowing tank
    goldfish(12, 26, 1, 0, "orange")     # swimming left
    goldfish(20, 24, -1, 0, "orange")    # swimming right
    goldfish(18, 28, 1, 0, "calico")     # red-white sarasa swimming left
    goldfish(25, 26, -1, 1, "orange")    # diagonal darting
    goldfish(31, 24, 1, 0, "orange")     # bright ryukin swimming left
    goldfish(29, 29, -1, 0, "black")     # black demekin contrast fish!
    goldfish(35, 26, 1, 0, "calico")     # sarasa near right
    goldfish(14, 30, -1, 0, "orange")    # lower left orange wakin

    # Floating pale catch-bowl inside right corner of water with 1 caught orange goldfish (x=38..43, y=27..30)
    c.rect(39, 27, 43, 30, crm[5])
    c.rect(40, 28, 42, 29, gls[5])
    c.px(41, 28, org[4])
    c.px(40, 29, red[4])

    # --- 4) Right Service Counter: Poi Paper Scoops, Bowls & Take-Home Water Bags (x=46..58, y=20..31) ---
    c.vline(45, 20, 31, wod[3])  # tank divider bar
    # Fanned stack of round paper poi scoops (pink, red, blue rims with white paper centers)
    for px_c, py_c, rim_c in ((49, 22, pnk[3]), (53, 22, red[4]), (51, 25, blu[4])):
        c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, rim_c)
        c.px(px_c, py_c, whi[6])
        c.px(px_c + 2, py_c + 1, rim_c)  # tiny scoop handle

    # Stack of pastel catch bowls (x=47..50, y=28..31)
    c.rect(47, 28, 50, 31, yel[4])
    c.hline(47, 50, 28, yel[5])
    c.hline(48, 49, 29, ced[3])

    # Clear tied festival take-home water pouch with tiny orange goldfish inside (x=52..57, y=27..31)
    c.px(54, 26, red[4])  # red string tie loop
    c.rect(53, 27, 56, 31, gls[5])
    c.px(53, 28, whi[6])  # plastic bag specular gleam
    c.px(55, 29, org[4])  # tiny goldfish inside bag
    c.px(54, 30, red[4])

    # --- 5) Four Cedar Canopy Posts & Festive Striped Red-White Awning (x=3..60, y=2..20) ---
    # Rear posts & front posts
    for px in (9, 54):
        c.vline(px, 12, 19, wod[2])
    for px in (6, 56):
        c.vline(px, 13, 20, ced[4])
        c.vline(px + 1, 13, 20, wod[3])

    # Hanging miniature glowing lanterns under left & right eaves + central Kingyo wooden plaque
    draw_chochin(c, 13, 13, w=5, h=7, kohaku=True)
    draw_chochin(c, 50, 13, w=5, h=7, kohaku=True)
    # Small wooden sign plaque ("金魚" / red goldfish emblem) at center under awning (x=26..37, y=13..17)
    c.rect(26, 13, 37, 17, dwd[2])
    c.rect(27, 14, 36, 16, ced[6])
    c.hline(29, 32, 15, red[4])  # painted crimson goldfish silhouette on sign
    c.px(33, 14, org[4])
    c.px(33, 16, org[4])

    # 3/4 Sloped Red-and-White Striped Cloth Awning Roof (x=3..60, y=2..14)
    # Bamboo ridge pole at y=2
    c.hline(6, 57, 2, cha[6])
    for y in range(3, 13):
        # Perspective taper: narrower at top ridge (x=6..57), wider at front eave (x=3..60)
        inset = (12 - y) // 3
        ax0, ax1 = 3 + inset, 60 - inset
        for x in range(ax0, ax1 + 1):
            stripe = ((x - 3) // 5) % 2
            is_top_lit = (y <= 6 and x < 44)
            if stripe == 0:
                col = red[4] if is_top_lit else (red[3] if y < 11 else red[2])
            else:
                col = whi[6] if is_top_lit else (crm[6] if y < 11 else crm[4])
            c.px(x, y, col)

    # Scalloped front awning valance fringe (y=13..14)
    for x in range(3, 61):
        stripe = ((x - 3) // 5) % 2
        c.px(x, 13, red[2] if stripe == 0 else crm[4])
        if (x % 5) in (1, 2, 3):
            c.px(x, 14, red[1] if stripe == 0 else crm[3])

    return c


# ---------------------------------------------------------------------------
# 3. se-w04-fst-tako (4x3 = 64x48, Class A)
# 철판 타코야키·야키소바 축제 야타이 노점
# Warmly lit festival food booth with sizzling cast-iron griddle and red hanging lanterns.
# ---------------------------------------------------------------------------
def make_fst_tako() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath yatai booth
    c.rect(4, 44, 59, 46, asp[0])
    c.hline(6, 57, 47, asp[1])

    # --- 1) Timber Yatai Lower Body & Crimson/Indigo Festival Apron Banner (x=5..58, y=33..44) ---
    c.rect(5, 33, 58, 44, wod[2])
    # Corner timber posts & slatted wood side base
    for lx0 in (5, 55):
        c.rect(lx0, 33, lx0 + 3, 44, wod[3])
        c.vline(lx0, 33, 44, ced[4])
        c.vline(lx0 + 3, 33, 44, dwd[1])

    # Crimson & deep-indigo front yatai banner skirt (x=9..54, y=34..43)
    c.rect(9, 34, 54, 43, nav[1])
    c.rect(11, 35, 52, 41, red[2])
    c.hline(11, 46, 35, red[3])  # warm lantern light grazing upper banner
    # Stylized white Edo wave & octopus/circle emblem across front cloth
    for x in range(11, 53, 6):
        c.hline(x, min(52, x + 3), 41, whi[5])
        c.px(x + 1, 40, crm[5])
    c.ellipse(31.5, 38.0, 3.2, 2.2, whi[6])
    c.rect(30, 37, 33, 39, red[3])
    c.px(31, 38, whi[6])

    # --- 2) Wide 3/4 Cedar Cooking Counter & Sizzling Cast-Iron Griddles (x=4..59, y=20..33) ---
    c.rect(4, 20, 59, 32, ced[4])
    c.hline(4, 59, 20, ced[5])
    c.vline(4, 20, 32, ced[5])
    # Front customer serving rail (y=31..33)
    c.hline(4, 59, 31, ced[6])
    c.hline(4, 59, 32, ced[3])
    c.hline(4, 59, 33, dwd[2])

    # Left Cast-Iron Takoyaki Dimpled Mold Griddle (x=8..29, y=21..29)
    c.rect(8, 21, 29, 29, kur[0])
    c.frame(8, 21, 29, 29, stl[2])
    c.hline(8, 29, 21, stl[3])
    # Burner glow slit glimpsed under iron griddle front edge
    for gx in range(10, 28, 4):
        c.px(gx, 30, org[5])
        c.px(gx + 1, 30, red[3])

    # 6x3 grid of sizzling golden-brown round Takoyaki octopus balls in the iron wells!
    for row_i, ty in enumerate((23, 25, 27)):
        for col_i, tx in enumerate((10, 13, 16, 19, 22, 25)):
            # 2x2 plump golden takoyaki ball
            c.px(tx, ty, cha[7] if row_i < 2 else cha[6])
            c.px(tx + 1, ty, org[4])
            c.px(tx, ty + 1, cha[5])
            c.px(tx + 1, ty + 1, dwd[2])
            # Left 3 columns already brushed with glossy sauce, mayo & green aonori!
            if col_i < 3:
                c.px(tx, ty, dwd[2])
                c.px(tx + 1, ty, crm[6] if (row_i + col_i) % 2 == 0 else grn[3])

    # Ready-to-serve wooden boat tray (fune) on front-left counter edge (x=7..14, y=29..31)
    c.rect(7, 29, 14, 31, ced[6])
    for bx in (8, 10, 12):
        c.px(bx, 30, cha[6])
        c.px(bx, 29, dwd[2])
    c.px(13, 29, grn[4])

    # Right Cast-Iron Yakisoba Teppan Flat Griddle (x=31..50, y=21..29)
    c.rect(31, 21, 50, 29, kur[1])
    c.frame(31, 21, 50, 29, stl[3])
    c.hline(32, 49, 22, kur[2])
    for gx in range(33, 49, 4):
        c.px(gx, 30, org[5])
        c.px(gx + 1, 30, red[3])

    # Mound of sizzling fried Yakisoba noodles, green cabbage & red pickled ginger (x=34..46, y=23..28)
    for ny in range(23, 29):
        for nx in range(34, 47):
            if (nx in (34, 46)) and (ny in (23, 28)):
                continue
            h = (nx * 5 + ny * 7) % 9
            if h == 0:
                ncol = grn[4]      # crisp green cabbage leaf
            elif h == 1:
                ncol = cha[7]      # sunlit noodle strand
            elif h in (2, 3):
                ncol = org[3]      # savory yakisoba sauce glaze
            elif h in (4, 5):
                ncol = cha[5]
            else:
                ncol = cha[4]
            c.px(nx, ny, ncol)
    # Ruby-red beni-shoga pickled ginger garnish mound on corner of noodles
    c.px(44, 24, red[4])
    c.px(45, 24, red[5])
    c.px(45, 25, red[3])
    # Twin steel teppan spatulas (kote) resting on right side of griddle (x=47..49, y=24..28)
    c.vline(48, 24, 26, stl[5])
    c.px(48, 27, wod[4])

    # Far-right Condiment & Skewer Prep Zone (x=51..58, y=21..30)
    # Dark ceramic takoyaki sauce pot & brush
    c.rect(52, 22, 55, 25, dwd[2])
    c.hline(52, 55, 22, cha[4])
    c.px(54, 21, ced[5])
    # White Kewpie-style mayo bottle & green aonori shaker
    c.rect(52, 27, 53, 30, whi[6])
    c.px(52, 26, red[4])
    c.rect(55, 27, 56, 30, grn[3])
    c.px(55, 27, stl[5])

    # --- 3) Timber Canopy Posts, Split Crimson Noren & 3 Glowing Red Lanterns (y=1..21) ---
    for px in (6, 56):
        c.vline(px, 11, 20, ced[4])
        c.vline(px + 1, 11, 20, wod[2])
    for px in (9, 53):
        c.vline(px, 11, 20, dwd[2])

    # 4-flap Crimson Noren Shop Curtain hanging under roof fascia (x=15..48, y=11..16)
    for flap_x0 in (15, 23, 32, 40):
        c.rect(flap_x0, 11, flap_x0 + 6, 16, red[2])
        c.hline(flap_x0, flap_x0 + 6, 11, red[1])
        # Crisp white kanji motif on each noren panel
        c.px(flap_x0 + 2, 13, whi[6])
        c.px(flap_x0 + 4, 13, whi[5])
        c.hline(flap_x0 + 2, flap_x0 + 4, 14, whi[6])
        c.px(flap_x0 + 3, 15, crm[5])

    # Three warmly glowing red festival chochin lanterns along the front eaves
    draw_chochin(c, 10, 11, w=5, h=8, kohaku=False)
    draw_chochin(c, 31, 11, w=6, h=8, kohaku=False)
    draw_chochin(c, 53, 11, w=5, h=8, kohaku=False)

    # --- 4) Pitched Weathered Cedar Shingle Yatai Roof (x=3..60, y=1..11) ---
    c.hline(6, 57, 1, dwd[2])
    c.hline(5, 58, 2, ced[5])  # sunlit ridge cap beam
    for y in range(3, 11):
        inset = (10 - y) // 3
        rx0, rx1 = 3 + inset, 60 - inset
        for x in range(rx0, rx1 + 1):
            rafter = ((x - 3) % 6 == 0)
            if y == 10:
                col = ced[5] if rafter else wod[2]  # exposed rafter tails along front eave
            elif rafter:
                col = wod[4] if x < 42 else wod[3]
            else:
                if y <= 5 and x < 40:
                    col = ced[4] if (x + y) % 3 != 0 else ced[3]
                else:
                    col = wod[3] if (x + y) % 2 == 0 else ced[2]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 4. se-w04-fst-yag (4x4 = 64x64, Class A)
# 본오도리 축제 중앙 야구라 북탑(소형)
# Red-and-white cloth-wrapped timber festival dance tower crowned with a taiko drum and lanterns.
# ---------------------------------------------------------------------------
def make_fst_yag() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    kaw = R["kawara"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow footprint beneath yagura scaffold tower & front ladder
    c.rect(8, 58, 55, 61, asp[0])
    c.rect(25, 60, 38, 62, asp[0])
    c.hline(10, 53, 62, asp[1])

    # --- 1) Splayed 4-Post Timber Scaffold Substructure & Diagonal X-Bracing (y=38..60) ---
    # Under-stage deep recess shadow
    c.rect(13, 39, 50, 42, dwd[0])

    # Rear timber posts (x=15..16, x=47..48, y=39..56) with spiral kohaku bands
    for rx0 in (15, 47):
        for y in range(39, 57):
            band = ((y // 3) % 2 == 0)
            c.px(rx0, y, red[2] if band else crm[3])
            c.px(rx0 + 1, y, dwd[2])
    # Rear horizontal & diagonal timber cross-braces
    c.hline(16, 47, 48, dwd[2])
    c.line(16, 41, 47, 54, dwd[2])
    c.line(47, 41, 16, 54, dwd[2])

    # Left & Right side diagonal cedar X-braces connecting front & rear legs
    c.line(11, 41, 16, 55, wod[3])
    c.line(16, 41, 11, 56, ced[3])
    c.line(52, 41, 47, 55, wod[2])
    c.line(47, 41, 52, 56, wod[3])

    # Front horizontal tie beam (y=51..52)
    c.hline(11, 52, 51, ced[3])
    c.hline(11, 52, 52, dwd[2])

    # Sturdy splayed FRONT timber pillars wrapped in festive diagonal red-white kohaku cloth (y=39..60)
    for side, fx_top, fx_bot in (("L", 11, 9), ("R", 50, 52)):
        for y in range(39, 61):
            t = (y - 39) / 21.0
            x0 = int(round(fx_top * (1 - t) + fx_bot * t))
            for dx in range(3):
                band = ((y + dx) // 3) % 2 == 0
                if dx == 0 and side == "L":
                    col = red[4] if band else whi[6]
                elif dx == 2:
                    col = red[1] if band else crm[3]
                else:
                    col = red[3] if band else crm[5]
                c.px(x0 + dx, y, col)

    # --- 2) Elevated 3/4 Timber Stage Platform & Pleated Kohaku-Maku Curtain Skirt (x=8..55, y=22..40) ---
    # Rear stage balustrade wrapped in red-white bunting (x=13..50, y=20..25)
    for x in range(13, 51):
        stripe = ((x - 13) // 4) % 2
        c.vline(x, 21, 24, red[2] if stripe == 0 else crm[4])
    c.hline(13, 50, 20, ced[4])

    # 3/4 Plank Stage Floor (x=10..53, y=24..33)
    for y in range(24, 34):
        inset = max(0, (31 - y) // 2)
        sx0, sx1 = 10 + inset, 53 - inset
        for x in range(sx0, sx1 + 1):
            if y % 3 == 0:
                col = flw[2]
            else:
                col = flw[4] if (x + y) % 5 != 0 else ced[5]
            c.px(x, y, col)

    # Left & Right angled side balustrades
    c.line(13, 20, 9, 29, ced[5])
    c.line(50, 20, 54, 29, ced[3])
    for sy in range(23, 33):
        c.vline(9 + max(0, (30 - sy) // 2), sy, sy + 4, red[3] if (sy // 2) % 2 == 0 else whi[5])
        c.vline(54 - max(0, (30 - sy) // 2), sy, sy + 4, red[2] if (sy // 2) % 2 == 0 else crm[4])

    # Front waist-high railing & lush pleated red-white Kohaku-maku curtain skirt (x=8..55, y=29..40)
    # Leave center opening (x=27..36) for wooden stage ladder!
    c.hline(8, 27, 29, ced[6])
    c.hline(36, 55, 29, ced[5])
    for x in range(8, 56):
        if 28 <= x <= 35:
            continue
        stripe = ((x - 8) // 4) % 2
        fold = (x - 8) % 4
        for y in range(30, 40):
            if y == 39 and fold in (0, 3):
                continue  # scalloped curtain hem
            if stripe == 0:
                col = red[4] if fold == 0 else (red[1] if fold == 3 else red[3])
            else:
                col = whi[6] if fold == 0 else (crm[3] if fold == 3 else whi[5])
            c.px(x, y, col)
        # Golden braided festival cord & tassels draped in scallops across front curtain
        scy = 32 + (1 if ((x - 8) % 8) in (2, 3, 4, 5) else 0)
        c.px(x, scy, cha[7] if stripe == 0 else org[4])

    # --- 3) Front Cedar Access Ladder Climbing to Stage Opening (x=27..36, y=32..61) ---
    # Stage deck sill at ladder opening
    c.hline(28, 35, 33, flw[5])
    c.hline(28, 35, 34, wod[2])
    # Splayed left & right cedar ladder stringers
    c.line(28, 33, 26, 61, ced[6])
    c.line(29, 33, 27, 61, wod[3])
    c.line(35, 33, 37, 61, ced[4])
    c.line(34, 33, 36, 61, wod[2])
    # 6 crisp sunlit wooden ladder rungs
    for ry in (37, 41, 45, 49, 53, 57):
        t = (ry - 33) / 28.0
        lx = int(round(29 - 2 * t))
        rx = int(round(34 + 2 * t))
        c.hline(lx, rx, ry, ced[5])
        c.hline(lx, rx, ry + 1, dwd[2])

    # --- 4) Grand Barrel-Bodied O-Daiko Festival Taiko Drum on Elevated Stage (x=21..42, y=14..29) ---
    # Crossed dark-wood X-stand cradling the heavy drum
    c.line(24, 22, 31, 29, dwd[2])
    c.line(31, 22, 24, 29, wod[3])
    c.line(33, 23, 39, 29, dwd[1])
    c.line(39, 23, 33, 29, dwd[2])

    # Plump curved crimson-lacquered wooden drum barrel (x=23..37, y=15..26)
    for y in range(15, 27):
        bulge = 1 if 18 <= y <= 23 else 0
        for x in range(24 - bulge, 36 + bulge):
            if y <= 17:
                col = red[4] if x < 31 else red[3]
            elif y <= 22:
                col = red[3] if (x + y) % 4 != 0 else mapl[3]
            else:
                col = mapl[1] if y >= 25 else red[1]
            c.px(x, y, col)
    # Golden top carrying ring plate on barrel crown
    c.rect(29, 15, 31, 16, cha[7])

    # Large 3/4 Circular Rawhide Drumhead facing front-right (cx=35.5, cy=20.5, rx=4.2, ry=5.2)
    c.ellipse(35.5, 20.5, 4.3, 5.3, kur[1])   # iron tack ring border
    c.ellipse(35.5, 20.5, 3.4, 4.4, crm[6])   # taut pale rawhide head
    c.ellipse(35.0, 20.0, 2.5, 3.3, yel[5])   # warm drumhead center sheen
    # Black iron byo tacks studded around drumhead perimeter
    for bx, by in ((35, 15), (38, 16), (39, 19), (39, 22), (38, 24), (35, 25), (32, 23), (32, 18)):
        c.px(bx, by, kur[0])
    # Iconic crimson/ink Mitsudomoe comma-swirl crest painted on the drumhead center
    c.px(35, 19, kur[1])
    c.px(36, 20, red[3])
    c.px(34, 21, kur[1])
    c.px(36, 22, kur[1])

    # Pair of pale hinoki bachi drumsticks resting on left rack (x=19..23, y=25..28)
    c.line(19, 26, 23, 28, yel[5])
    c.line(20, 25, 24, 27, crm[6])

    # --- 5) Upper 4-Post Canopy Frame, Hipped Kawara Roof & Strung Glowing Lanterns (y=1..29) ---
    # Rear canopy posts (x=14, x=49)
    for rx in (14, 49):
        for y in range(10, 21):
            c.px(rx, y, red[2] if (y // 2) % 2 == 0 else crm[4])
    # Front canopy posts wrapped in red-white spiral bands (x=10..11, x=52..53, y=9..29)
    for fx in (10, 52):
        for y in range(9, 29):
            band = ((y // 2) % 2 == 0)
            c.px(fx, y, red[4] if band else whi[6])
            c.px(fx + 1, y, red[2] if band else crm[4])

    # Guy-ropes & 8 Glowing Red-and-White Chochin Lanterns radiating from eaves!
    c.line(10, 9, 2, 14, cha[5])
    c.line(53, 9, 61, 14, cha[5])
    for lx, ly in ((4, 13), (16, 10), (24, 10), (39, 10), (47, 10), (59, 13)):
        draw_chochin(c, lx, ly, w=5, h=7, kohaku=True)

    # Compact 3/4 Hipped Festival Canopy Roof (x=8..55, y=2..10)
    for y in range(3, 10):
        inset = (9 - y) * 2
        rx0, rx1 = 8 + inset, 55 - inset
        for x in range(rx0, rx1 + 1):
            rib = ((x - 8) % 4 == 0)
            if y == 9:
                col = ced[5] if rib else dwd[2]
            elif x < 32:
                col = kaw[5] if rib else kaw[3]
            else:
                col = kaw[3] if rib else kaw[1]
            c.px(x, y, col)
    # Roof ridge beam & gleaming golden giboshi spire (x=22..41, y=1..3)
    c.hline(22, 41, 3, kaw[6])
    c.rect(30, 2, 33, 3, org[4])
    c.hline(31, 32, 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w04-fst-lnt (4x2 = 64x32, Class A)
# 축제 거리 가로지르는 붉은 제등 아치 줄
# Twin bamboo festival poles strung high with glowing crimson-and-white paper lanterns.
# ---------------------------------------------------------------------------
def make_fst_lnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    mid = R["midori"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    org = R["orange"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows strictly under left & right pole bases (open archway in center!)
    c.rect(2, 29, 12, 30, asp[0])
    c.hline(3, 11, 31, asp[1])
    c.rect(51, 29, 61, 30, asp[0])
    c.hline(52, 60, 31, asp[1])

    # --- 1) Twin Weighted Festival Pole Plinths Wrapped in Kohaku Cloth (x=3..11, x=52..60, y=22..29) ---
    for bx0 in (3, 52):
        # Cut-granite ballast base blocks
        c.rect(bx0, 26, bx0 + 8, 29, stn[2])
        c.hline(bx0, bx0 + 7, 26, stn[4])
        c.hline(bx0, bx0 + 8, 29, stn[0])
        # Timber collar & red-white kohaku cloth wrap around pole socket (y=22..26)
        c.rect(bx0 + 1, 22, bx0 + 7, 26, wod[3])
        for x in range(bx0 + 1, bx0 + 8):
            stripe = ((x - bx0) // 2) % 2
            c.vline(x, 23, 25, red[3] if stripe == 0 else whi[6])
        c.hline(bx0 + 1, bx0 + 7, 22, cha[6])  # hemp binding rope

    # --- 2) Twin Tall Segmented Green Bamboo Festival Poles (x=6..8, x=55..57, y=4..23) ---
    for px0 in (6, 55):
        for y in range(4, 24):
            if y % 5 == 1:
                # Pale bamboo culm node ring
                c.px(px0, y, yel[4])
                c.px(px0 + 1, y, mid[6])
                c.px(px0 + 2, y, mid[3])
            else:
                c.px(px0, y, mid[6])      # sunlit left bamboo edge
                c.px(px0 + 1, y, mid[4])  # bamboo core
                c.px(px0 + 2, y, mid[2])  # right shade

    # --- 3) Arching Hemp Suspension Ropes, Bunting & 7 Glowing Chochin Lanterns (x=8..55) ---
    def rope_y(x: int) -> int:
        norm = (x - 31.5) / 23.5
        return int(round(9.4 - 4.4 * (norm * norm)))

    def upper_rope_y(x: int) -> int:
        norm = (x - 31.5) / 23.5
        return int(round(5.6 - 2.6 * (norm * norm)))

    # Upper decorative festival pennant cord & tiny fluttering red/white/gold triangles
    for x in range(8, 56):
        uy = upper_rope_y(x)
        c.px(x, uy, cha[5] if x % 2 == 0 else yel[3])
        if x % 5 == 1 and 11 <= x <= 52:
            pcol = red[4] if (x // 5) % 3 == 0 else (whi[6] if (x // 5) % 3 == 1 else org[5])
            c.px(x, uy + 1, pcol)
            c.px(x + 1, uy + 1, pcol)
            c.px(x, uy + 2, pcol)

    # Main braided hemp lantern suspension cable
    for x in range(8, 56):
        ry = rope_y(x)
        c.px(x, ry, cha[6] if x % 2 == 0 else cha[4])

    # 7 Glowing Crimson-and-White Paper Lanterns hanging along the catenary arch
    lantern_specs = [
        (13, 5, 8, True),
        (19, 5, 8, False),
        (25, 5, 9, True),
        (32, 6, 9, False),   # larger centerpiece crimson festival lantern!
        (38, 5, 9, True),
        (44, 5, 8, False),
        (50, 5, 8, True),
    ]
    for lcx, lw, lh, is_kohaku in lantern_specs:
        ry = rope_y(lcx)
        c.vline(lcx, ry, ry + 1, dwd[1])  # suspension cord drop
        draw_chochin(c, lcx, ry + 1, w=lw, h=lh, kohaku=is_kohaku, lit_core=True)

    # Bold dark brushstroke motif ("祭") on the glowing centerpiece lantern (x=31..32, y=13..16)
    c.px(31, 13, dwd[1])
    c.px(32, 14, dwd[1])
    c.px(31, 15, dwd[1])

    # --- 4) Organic Irregular Clustered Multi-Lobed Bamboo Foliage Puffs Crowning Both Poles ---
    draw_bamboo_foliage_puff(
        c,
        [
            (5.5, 4.2, 3.2, 2.3),
            (8.8, 3.5, 3.4, 2.2),
            (3.6, 6.4, 2.5, 2.0),
            (10.6, 6.0, 2.8, 2.1),
            (7.0, 7.2, 2.6, 2.2),
        ],
        seed_off=3,
    )
    draw_bamboo_foliage_puff(
        c,
        [
            (54.2, 3.6, 3.3, 2.2),
            (57.8, 4.3, 3.1, 2.3),
            (52.4, 6.2, 2.7, 2.1),
            (59.6, 6.5, 2.5, 2.0),
            (56.0, 7.3, 2.6, 2.1),
        ],
        seed_off=11,
    )
    # Fluttering red-and-white festival ribbons tied beneath the bamboo leaf crowns
    for rx, ry in ((5, 9), (5, 10), (9, 9), (54, 9), (58, 9), (58, 10)):
        c.px(rx, ry, red[4] if rx % 2 == 1 else whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. se-w04-fst-ring (3x2 = 48x32, Class A)
# 인형·과자 노리는 축제 고리 던지기 게임 노점
# Lively timber carnival booth arranged with prize toys, masks, and braided throwing rings.
# ---------------------------------------------------------------------------
def make_fst_ring() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    pnk = R["pink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath carnival booth & fox-mask rack
    c.rect(2, 29, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Front Timber Booth Counter & Festive Tricolor Bunting Skirt (x=3..44, y=18..29) ---
    c.rect(3, 18, 44, 29, wod[2])
    # Pleated crimson / cream / indigo carnival skirt (x=5..42, y=22..29)
    for x in range(5, 43):
        band = ((x - 5) // 4) % 3
        fold = (x - 5) % 4
        for y in range(22, 30):
            if band == 0:
                col = red[4] if fold == 0 else (red[1] if fold == 3 else red[3])
            elif band == 1:
                col = whi[6] if fold == 0 else (crm[3] if fold == 3 else crm[5])
            else:
                col = blu[3] if fold == 0 else (nav[1] if fold == 3 else nav[2])
            c.px(x, y, col)

    # Corner cedar legs
    for lx in (3, 43):
        c.rect(lx, 18, lx + 1, 29, ced[4] if lx == 3 else wod[3])

    # Front wooden player rail Shelf holding braided Wanage throwing rings (x=3..44, y=18..21)
    c.rect(3, 18, 44, 20, ced[5])
    c.hline(3, 44, 18, ced[6])
    c.hline(3, 44, 21, dwd[2])

    # Helper for crisp 3/4 elliptical braided rattan/rope throwing rings (4x3 px)
    def draw_ring(rx0: int, ry0: int, hi: bool = True) -> None:
        top_c = yel[5] if hi else cha[7]
        bot_c = cha[6] if hi else org[4]
        c.hline(rx0 + 1, rx0 + 2, ry0, top_c)
        c.px(rx0, ry0 + 1, top_c)
        c.px(rx0 + 3, ry0 + 1, bot_c)
        c.hline(rx0 + 1, rx0 + 2, ry0 + 2, bot_c)

    # Neat stacks & ready braided throwing rings lined up along the front counter shelf!
    draw_ring(6, 17, True)
    draw_ring(12, 18, False)
    draw_ring(18, 17, True)
    draw_ring(25, 18, True)

    # --- 2) Stepped 3-Tier 3/4 Slanted Green-Baize Prize Target Board (x=3..31, y=4..17) ---
    # Side cedar cheek boards framing the slanted target stage
    c.rect(3, 5, 4, 18, ced[4])
    c.rect(30, 5, 31, 18, wod[3])
    c.hline(3, 31, 4, ced[5])

    # 3 stepped green felt prize shelves (Tier 1: y=5..8, Tier 2: y=9..12, Tier 3: y=13..17)
    for ty0, ty1, g_col in ((5, 8, mid[3]), (9, 12, mid[4]), (13, 17, mid[3])):
        c.rect(5, ty0, 29, ty1, g_col)
        c.hline(5, 29, ty1, ced[4])  # wooden step lip

    # Top Tier Prizes (y=3..8):
    # (a) Plump Crimson Daruma Doll (x=7..11, y=3..7)
    c.rect(7, 4, 11, 7, red[3])
    c.hline(8, 10, 3, red[4])
    c.rect(8, 4, 10, 5, crm[6])  # daruma face
    c.px(8, 4, kur[0])           # bold eye
    c.px(10, 4, kur[0])
    c.px(9, 6, cha[7])           # gold belly stripe
    # (b) White Maneki-Neko Lucky Cat Figurine (x=15..19, y=3..7)
    c.px(15, 3, whi[6])          # left cat ear (red tip)
    c.px(19, 3, whi[6])          # right cat ear
    c.rect(15, 4, 19, 7, whi[6])
    c.px(16, 5, kur[0])
    c.px(18, 5, kur[0])
    c.hline(16, 18, 6, red[4])   # red collar & gold bell
    c.px(17, 6, yel[5])
    # (c) Painted Kokeshi Wooden Doll & Candy Box (x=23..27, y=3..7)
    c.rect(24, 3, 26, 4, kur[1])
    c.px(25, 4, crm[6])
    c.rect(24, 5, 26, 7, pnk[3])
    c.px(25, 6, yel[5])

    # Middle Tier Prizes & Pegs (y=9..12):
    # Wrapped dagashi sweet boxes & upright wooden pegs (one peg already ringed!)
    c.rect(7, 9, 10, 11, pnk[4])
    c.hline(7, 10, 9, whi[6])
    # Ringed target peg in center!
    draw_ring(14, 10, True)
    c.vline(15, 9, 11, ced[6])
    c.px(15, 8, red[4])
    # Blue candy box & spinning pinwheel on right
    c.rect(21, 9, 24, 11, blu[4])
    c.px(22, 10, yel[5])
    c.vline(27, 9, 11, ced[6])
    c.px(27, 8, red[4])

    # Lower Front Tier Numbered Target Pegs on white-red pads (y=13..17):
    for px_t in (9, 15, 21, 27):
        c.rect(px_t - 1, 15, px_t + 1, 16, whi[6])
        c.px(px_t, 16, red[3])
        c.vline(px_t, 13, 15, ced[6])
        c.px(px_t, 13, org[5])

    # --- 3) Upright Fox-Mask (Kitsune-Men) Display Stand on Right (x=32..45, y=2..18) ---
    # Dark cedar lattice display backboard
    c.rect(32, 3, 44, 18, dwd[2])
    c.frame(32, 3, 44, 18, ced[4])
    for gy in (8, 13):
        c.hline(33, 43, gy, wod[3])
    c.vline(38, 4, 17, wod[3])

    # Helper for iconic White-and-Vermilion Kitsune Fox Mask (5x6 px with pointed fox ears!)
    def kitsune_mask(mx: int, my: int) -> None:
        # Pointed left & right fox ears tipped with crimson
        c.px(mx, my, red[4])
        c.px(mx + 4, my, red[4])
        c.px(mx, my + 1, whi[6])
        c.px(mx + 4, my + 1, crm[5])
        # Sculpted white fox face tapering to pointed snout
        c.rect(mx, my + 2, mx + 4, my + 4, whi[6])
        c.vline(mx + 4, my + 2, my + 4, crm[5])
        # Sly narrow black eye slits & red whisker markings
        c.px(mx + 1, my + 2, kur[0])
        c.px(mx + 3, my + 2, kur[0])
        c.px(mx, my + 3, red[4])
        c.px(mx + 4, my + 3, red[3])
        # Pointed fox nose tip at bottom center
        c.hline(mx + 1, mx + 3, my + 5, whi[6])
        c.px(mx + 2, my + 5, kur[1])

    # Two crisp white Kitsune fox masks + one fierce crimson Tengu/Oni festival mask!
    kitsune_mask(33, 2)
    # Crimson Tengu/Oni mask at top-right (x=39..43, y=3..8)
    c.px(39, 3, yel[5])           # golden horn left
    c.px(43, 3, yel[5])           # golden horn right
    c.rect(39, 4, 43, 7, red[3])
    c.hline(39, 42, 4, red[4])
    c.px(40, 5, yel[5])           # glowing fierce eyes
    c.px(42, 5, yel[5])
    c.hline(40, 42, 7, whi[6])    # grinning white fangs

    # Second Kitsune fox mask on lower rack + hanging colorful festival tassels
    kitsune_mask(34, 10)
    # Mini glowing red paper lantern hanging off right edge of mask stand (x=41..45, y=10..17)
    draw_chochin(c, 43, 10, w=5, h=7, kohaku=True)

    return c


# ---------------------------------------------------------------------------
# 7. se-w04-fst-ice (3x2 = 48x32, Class A)
# 얼음 빙수(카키고리)·시럽 병 여름 노점
# Cool blue-bannered summer festival stall with ice block shaver and red-green syrup flasks.
# ---------------------------------------------------------------------------
def make_fst_ice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    grn = R["green"]
    yel = R["yellow"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow under wheeled kakigori cart
    c.rect(4, 29, 44, 30, asp[0])
    c.hline(6, 42, 31, asp[1])

    # --- 1) Wheeled Cedar Shaved-Ice Cart Body & Cool Blue Wave Banner (x=2..44, y=15..29) ---
    # Left wooden push-handles protruding at x=1..5, y=16..18
    c.hline(1, 5, 16, ced[5])
    c.hline(1, 5, 17, wod[3])
    c.px(1, 16, cha[6])

    # Main timber cart box (x=5..43, y=15..27) & right support leg (x=40..42, y=26..29)
    c.rect(5, 15, 43, 27, wod[3])
    c.rect(40, 26, 42, 29, wod[2])
    c.vline(40, 26, 29, ced[4])

    # Cool Summer Indigo & Sky-Blue Wave Banner across cart front (x=16..41, y=17..27)
    c.rect(16, 17, 41, 27, nav[2])
    c.rect(17, 18, 40, 25, blu[3])
    c.hline(17, 36, 18, blu[4])
    # Foaming white-and-cyan ocean wave pattern along lower hem (y=24..26)
    for wx in range(17, 41):
        m = (wx - 17) % 5
        if m in (0, 1):
            c.px(wx, 25, whi[6])
            c.px(wx, 24, gls[5])
        elif m == 2:
            c.px(wx, 26, cwh[5])
            c.px(wx, 25, blu[5])
    # Crisp white circular summer medallion with crimson "氷" motif in center (x=26..31, y=19..24)
    c.rect(26, 19, 31, 24, whi[6])
    c.px(26, 19, blu[4])
    c.px(31, 19, blu[4])
    c.px(26, 24, blu[4])
    c.px(31, 24, blu[4])
    # Red "氷" (ice) brushstroke inside medallion
    c.vline(29, 20, 23, red[4])
    c.px(27, 20, red[4])
    c.px(27, 22, red[3])
    c.px(30, 21, red[4])
    c.px(30, 23, red[3])

    # Large Spoked Wooden Handcart Wheel on Front-Left (cx=10.5, cy=24.5, r=5.2)
    c.ellipse(10.5, 24.5, 5.2, 5.2, stl[2])  # iron outer tire band
    c.ellipse(10.5, 24.5, 4.2, 4.2, ced[4])  # wooden wheel rim
    c.ellipse(10.5, 24.5, 2.8, 2.8, asp[0])  # open space between spokes
    # 8 crisp wooden wheel spokes + brass center hub
    c.hline(7, 14, 24, ced[5])
    c.vline(10, 21, 28, ced[5])
    c.line(8, 22, 13, 27, ced[4])
    c.line(13, 22, 8, 27, ced[4])
    c.rect(10, 24, 11, 25, cha[7])

    # --- 2) Pale Hinoki 3/4 Countertop, Vintage Ice Shaver & Syrup Flasks (x=5..44, y=12..17) ---
    c.rect(5, 13, 44, 16, flw[5])
    c.hline(5, 44, 13, ced[6])
    c.hline(5, 44, 16, ced[4])
    c.hline(5, 44, 17, dwd[2])

    # Canopy corner poles (x=7, x=42, y=5..14)
    c.vline(7, 5, 14, ced[5])
    c.vline(42, 5, 14, ced[4])

    # Fluttering White Summer "氷" (Koori) Side Pennant Flag on Left (x=1..7, y=6..14)
    c.hline(1, 7, 6, ced[5])
    c.rect(1, 7, 6, 14, whi[6])
    c.vline(6, 7, 14, cwh[4])
    c.hline(1, 6, 13, blu[4])     # cool blue wave stripe at bottom of flag
    c.hline(1, 6, 14, whi[6])
    # Bold crimson "氷" character on fluttering white flag
    c.vline(4, 8, 12, red[4])
    c.px(2, 8, red[4])
    c.px(2, 10, red[3])
    c.px(3, 11, red[4])
    c.px(5, 9, red[4])
    c.px(5, 11, red[3])

    # Vintage Enameled Blue Cast-Iron Hand-Crank Ice Shaver (x=11..21, y=5..15)
    # Cast-iron base legs & catch tray
    c.rect(13, 14, 19, 15, nav[1])
    c.vline(13, 8, 14, blu[3])
    c.vline(19, 8, 14, nav[2])
    c.hline(13, 19, 7, blu[4])    # arched iron crown yoke
    c.vline(16, 4, 7, stl[5])     # vertical steel pressure screw spindle
    c.hline(15, 17, 4, stl[6])
    # Spoked crimson-and-steel handwheel on left side of shaver (x=10..12, y=7..11)
    c.vline(10, 8, 10, red[4])
    c.vline(12, 8, 10, red[3])
    c.hline(10, 12, 7, red[4])
    c.hline(10, 12, 11, red[2])
    c.px(11, 9, stl[5])
    # Gleaming translucent crystal-blue ice block clamped inside shaver! (x=14..18, y=9..11)
    c.rect(14, 9, 18, 11, gls[5])
    c.hline(14, 17, 9, whi[6])
    c.px(14, 10, whi[6])
    c.px(18, 11, gls[4])
    # Fluffy white shaved ice falling into glass bowl below blade (x=15..17, y=12..14)
    c.hline(15, 17, 13, whi[6])
    c.px(16, 12, whi[6])
    c.hline(15, 17, 14, gls[6])

    # Three Glass Syrup Flasks in Cedar Rack (x=23..33, y=9..15): Strawberry, Melon, Blue-Hawaii!
    c.rect(23, 13, 33, 15, ced[4])
    syrups = [
        (24, red[4], red[5], red[2]),    # Strawberry crimson
        (27, grn[4], grn[5], grn[2]),    # Melon emerald
        (30, blu[4], gls[6], blu[2]),    # Blue Hawaii
    ]
    for sx, c_mid, c_hi, c_sh in syrups:
        c.px(sx + 1, 9, stl[5])          # metal pour spout
        c.px(sx + 1, 10, gls[6])         # clear glass bottle neck
        c.rect(sx, 11, sx + 2, 14, c_mid)
        c.px(sx, 11, c_hi)               # glass specular highlight
        c.px(sx + 2, 13, c_sh)

    # Two Served Glass Bowls Piled High with Fluffy Kakigori Shaved Ice (x=35..42, y=10..15)
    # Bowl 1: Strawberry red kakigori (x=35..38, y=10..15)
    c.hline(36, 37, 15, gls[5])
    c.hline(35, 38, 14, gls[6])
    c.rect(35, 12, 38, 13, whi[6])
    c.hline(36, 37, 11, red[4])
    c.px(36, 12, red[5])
    # Bowl 2: Melon green kakigori with tiny spoon (x=39..42, y=11..15)
    c.hline(40, 41, 15, gls[5])
    c.hline(39, 42, 14, gls[6])
    c.rect(39, 12, 42, 13, whi[6])
    c.hline(40, 41, 11, grn[4])
    c.px(42, 10, yel[5])

    # --- 3) Refreshing Sky-Blue & Crisp-White Striped Summer Awning (x=4..45, y=1..7) ---
    c.hline(6, 43, 1, ced[5])
    for y in range(2, 7):
        inset = (6 - y) // 2
        ax0, ax1 = 4 + inset, 45 - inset
        for x in range(ax0, ax1 + 1):
            stripe = ((x - 4) // 4) % 2
            if stripe == 0:
                col = blu[5] if y <= 3 else (blu[4] if y <= 5 else blu[3])
            else:
                col = whi[6] if y <= 4 else cwh[4]
            c.px(x, y, col)
    # Scalloped cool-blue wave valance fringe at y=7
    for x in range(4, 46):
        if (x % 4) != 3:
            c.px(x, 7, blu[3] if ((x - 4) // 4) % 2 == 0 else cwh[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w04-fst-fire (2x2 = 32x32, Class A)
# 불꽃놀이 통·화약 대나무 발사관 거치대
# Bundled timber festival fireworks launch tubes resting beside paper-wrapped star shells.
# ---------------------------------------------------------------------------
def make_fst_fire() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath mortar rack & shell tray
    c.rect(2, 28, 29, 30, asp[0])
    c.hline(4, 27, 31, asp[1])

    # --- 1) Heavy Timber Mortar Cradle Frame (x=3..20, y=14..28) ---
    # Base timber skids
    c.rect(3, 25, 20, 28, wod[3])
    c.hline(3, 19, 25, ced[5])
    c.hline(3, 20, 28, dwd[1])
    # Angled side timber A-struts bracing the mortar cluster
    c.line(3, 26, 6, 13, ced[4])
    c.line(4, 26, 7, 13, wod[3])
    c.line(20, 26, 18, 13, dwd[2])
    c.line(19, 26, 17, 13, wod[2])

    # --- 2) Cluster of 3 Rope-Bound Bamboo/Timber Fireworks Launch Tubes (x=5..19, y=2..26) ---
    # Tube specs: (x0, x1, top_y, bot_y, is_bamboo_green)
    tubes = [
        (5, 9, 6, 25, True),    # left seasoned bamboo mortar
        (14, 18, 7, 25, True),  # right seasoned bamboo mortar
        (9, 14, 2, 26, False),  # tall heavy center cedar/rope tezutsu main mortar!
    ]
    for tx0, tx1, ty0, ty1, is_grn in tubes:
        for y in range(ty0 + 2, ty1 + 1):
            is_rope = ((y - ty0) % 4 in (1, 2))
            is_iron = (y in (ty0 + 3, ty1 - 2))
            for x in range(tx0, tx1 + 1):
                rx = x - tx0
                span = tx1 - tx0
                if is_iron:
                    col = stl[4] if rx == 0 else (kur[1] if rx == span else stl[2])
                elif is_rope:
                    # Tightly coiled braided hemp reinforcement rope around barrel
                    col = yel[4] if rx == 0 else (cha[4] if rx == span else (cha[7] if (x + y) % 2 == 0 else cha[5]))
                else:
                    if is_grn:
                        col = mid[5] if rx == 0 else (mid[2] if rx == span else mid[3])
                    else:
                        col = ced[5] if rx == 0 else (wod[2] if rx == span else ced[3])
                c.px(x, y, col)

        # Crisp 3/4 Top Elliptical Mortar Muzzle & Smoky Dark Powder Bore
        c.rect(tx0, ty0, tx1, ty0 + 2, yel[4] if not is_grn else mid[6])
        c.hline(tx0 + 1, tx1 - 1, ty0 + 2, ced[5])
        c.rect(tx0 + 1, ty0 + 1, tx1 - 1, ty0 + 1, kur[0])  # dark mortar bore opening
        c.px(tx0, ty0, None)
        c.px(tx1, ty0, None)

    # Front horizontal timber clamp beam with iron bolts locking all 3 tubes (x=4..19, y=16..18)
    c.rect(4, 16, 19, 18, ced[4])
    c.hline(4, 19, 16, ced[6])
    c.hline(4, 19, 18, wod[2])
    for bx in (5, 11, 18):
        c.px(bx, 17, stl[5])

    # White quick-match fuse cord draping out of tall center mortar bore with warm spark tip
    c.px(10, 3, whi[6])
    c.px(9, 4, crm[5])
    c.px(8, 5, org[5])

    # --- 3) Wooden Ammo Crate Tray, Paper-Wrapped Hanabi Star Shells & Skyrockets (x=18..29, y=11..28) ---
    # Skyrocket bamboo sticks & red-gold paper warheads leaning behind shell tray (x=25..29, y=11..22)
    for rx, top_r in ((25, 12), (28, 13)):
        c.vline(rx, top_r + 4, 23, ced[5])
        c.rect(rx - 1, top_r + 1, rx + 1, top_r + 4, red[3])
        c.px(rx - 1, top_r + 2, yel[5])  # gold stripe
        c.px(rx, top_r, red[4])          # pointed rocket nose cone

    # Low wooden shell tray at bottom right (x=18..29, y=24..28)
    c.rect(18, 24, 29, 28, wod[2])
    c.frame(18, 24, 29, 28, ced[4])
    c.hline(18, 28, 24, ced[5])

    # Three spherical kraft-paper-wrapped Warimono star shells (Tamaya balls) with red bands & top fuses!
    shells = [
        (21, 22),
        (26, 22),
        (23, 18),  # top shell stacked in pyramid
    ]
    for scx, scy in shells:
        c.rect(scx - 2, scy - 2, scx + 2, scy + 2, cha[6])
        for cx_c, cy_c in ((scx - 2, scy - 2), (scx + 2, scy - 2), (scx - 2, scy + 2), (scx + 2, scy + 2)):
            c.px(cx_c, cy_c, None)
        # Top-left highlight & bottom-right kraft paper shading
        c.px(scx - 1, scy - 1, cha[7])
        c.px(scx, scy - 2, yel[4])
        c.px(scx + 1, scy + 1, cha[4])
        c.px(scx + 2, scy, cha[4])
        # Crimson festival hazard/caliber band pasted around equator
        c.hline(scx - 2, scx + 2, scy, red[3])
        c.px(scx - 1, scy, red[4])
        # Braided white paper fuse loop emerging from top of shell
        c.px(scx, scy - 3, whi[6])
        c.px(scx + 1, scy - 3, crm[5])

    # Repaint tray front lip in front of bottom shells for crisp 3/4 containment depth!
    c.hline(18, 29, 25, ced[5])
    c.hline(18, 29, 26, ced[3])
    c.hline(18, 29, 27, wod[2])

    return c


# ---------------------------------------------------------------------------
# 9. se-w04-fst-flag (2x3 = 32x48, Class A)
# '제(祭)' 붉은 축제 깃발·북 장식 기둥
# Festive crimson festival banner post accented with red-and-white twisted cloth cords.
# ---------------------------------------------------------------------------
def make_fst_flag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath banner post plinth
    c.rect(5, 44, 27, 46, asp[0])
    c.hline(7, 25, 47, asp[1])

    # --- 1) Weighted Granite & Timber Festival Post Plinth (x=7..26, y=38..44) ---
    # Cut granite ballast slab base
    c.rect(8, 41, 26, 44, stn[2])
    c.hline(8, 25, 41, stn[4])
    c.hline(8, 26, 44, stn[0])
    # Crossed cedar timber collar wrapped with red-white kohaku cloth
    c.rect(10, 38, 25, 41, wod[3])
    c.hline(10, 24, 38, ced[5])
    for x in range(18, 25):
        c.vline(x, 38, 40, red[3] if x % 2 == 0 else whi[6])

    # --- 2) Tall Lacquered Main Pillar (x=21..23, y=3..41) & Top Cross-Arm (x=5..25, y=4..5) ---
    c.rect(21, 3, 23, 41, kur[1])
    c.vline(21, 3, 41, kur[4])  # sunlit left edge of black-lacquered post
    c.vline(23, 3, 41, kur[0])
    # Gleaming golden Giboshi onion-finial crowning the pillar (x=21..23, y=1..3)
    c.px(22, 1, yel[5])
    c.hline(21, 23, 2, cha[7])
    c.hline(21, 23, 3, org[4])

    # Horizontal bamboo/cedar banner cross-arm at y=4..5
    c.hline(5, 25, 4, cha[7])
    c.hline(5, 25, 5, cha[5])
    c.px(5, 4, org[5])

    # Organic irregular multi-lobed bamboo sprig tied behind top cross-joint (x=22..29, y=3..10)
    draw_bamboo_foliage_puff(
        c,
        [
            (25.0, 4.8, 2.6, 1.8),
            (27.5, 6.2, 2.4, 1.9),
            (24.5, 7.8, 2.2, 1.8),
        ],
        seed_off=19,
    )
    # Redraw pole highlight across front of sprig stem & add red-white twisted kohaku bow (x=20..25, y=4..12)
    c.vline(21, 3, 12, kur[4])
    c.vline(22, 3, 12, kur[2])
    for ky in range(5, 12):
        c.px(22, ky, red[4] if ky % 2 == 0 else whi[6])
        if ky >= 8:
            c.px(24, ky + 1, whi[6] if ky % 2 == 0 else red[3])

    # --- 3) Vibrant Vertical Crimson "祭" (Matsuri) Nobori Festival Banner (x=6..19, y=6..35) ---
    # White chichi cloth attachment loops along top cross-arm & right vertical pole
    for lx in (7, 11, 15, 19):
        c.px(lx, 5, whi[6])
    for ly in range(7, 34, 4):
        c.px(20, ly, whi[6])
        c.px(20, ly + 1, crm[4])

    # Billowing crimson cloth field with gentle wind-wave left edge
    for y in range(6, 35):
        wave_shift = 1 if 15 <= y <= 22 else 0
        bx0 = 6 + wave_shift
        bx1 = 19
        for x in range(bx0, bx1 + 1):
            fold = (x + y // 4) % 5
            if x == bx0:
                col = red[4]
            elif fold == 0:
                col = red[3]
            elif fold == 3:
                col = mapl[2]
            else:
                col = red[2]
            c.px(x, y, col)

    # Top & bottom white-and-gold Edo wave crest bands on the banner (y=7..8 and y=31..33)
    for x in range(6, 20):
        c.px(x, 7, whi[6] if x % 2 == 0 else cha[7])
        c.px(x, 8, red[1])
        c.px(x, 31, cha[7] if (x % 3 == 0) else whi[6])
        c.px(x, 32, whi[6] if (x % 2 == 1) else red[3])

    # Bold crisp white calligraphy character "祭" (Matsuri) centered on banner (x=9..17, y=12..26)
    matsuri_glyph = [
        # Upper left & right ritual radical strokes (y=12..16)
        (10, 12), (11, 12), (15, 12), (16, 12),
        (9, 13), (11, 13), (15, 13), (17, 13),
        (10, 14), (12, 14), (14, 14), (16, 14),
        (11, 15), (13, 15), (15, 15),
        (9, 16), (13, 16), (17, 16),
        # Lower "示" altar radical: two horizontal bars + vertical stem + side sweeps (y=18..26)
        (11, 18), (12, 18), (13, 18), (14, 18), (15, 18),
        (9, 20), (10, 20), (11, 20), (12, 20), (13, 20), (14, 20), (15, 20), (16, 20), (17, 20),
        (13, 21), (13, 22), (13, 23), (13, 24), (13, 25), (12, 25),
        (11, 22), (10, 23), (9, 24),
        (15, 22), (16, 23), (17, 24),
    ]
    for gx, gy in matsuri_glyph:
        c.px(gx + 1, gy + 1, mapl[0])  # subtle dark crimson drop-outline for 1x crispness
    for gx, gy in matsuri_glyph:
        c.px(gx, gy, whi[6])

    # --- 4) Decorative Post-Mounted Shime-Daiko Drum & Red-White Twisted Cord (x=14..26, y=29..38) ---
    # Crimson drum body & rope-tensioned side (x=19..25, y=30..37)
    c.rect(19, 30, 25, 37, red[2])
    for tx in (20, 22, 24):
        c.vline(tx, 31, 36, org[5])
    # 3/4 Round taut cream drumhead facing front-left (cx=18.5, cy=33.5, rx=3.5, ry=3.8)
    c.ellipse(18.5, 33.5, 3.6, 3.9, red[3])
    c.ellipse(18.5, 33.5, 2.7, 3.0, crm[6])
    c.px(18, 33, red[4])  # tomoe center emblem on drumhead
    c.px(19, 34, kur[1])

    # Thick festive red-and-white twisted Kohaku cord looping around post & drum with hanging tassels
    cord_pts = [(15, 29), (16, 29), (18, 29), (20, 29), (22, 29), (24, 30), (25, 31), (25, 33)]
    for idx_c, (cx_p, cy_p) in enumerate(cord_pts):
        c.px(cx_p, cy_p, whi[6] if idx_c % 2 == 0 else red[4])
    # Hanging red-white cord tassels at x=25, y=34..38
    c.px(25, 35, cha[7])
    c.px(24, 36, red[4])
    c.px(26, 36, whi[6])
    c.px(24, 37, red[3])
    c.px(26, 37, crm[5])

    return c


# ---------------------------------------------------------------------------
# 10. se-w04-fst-conf (3x2 = 48x32, Class C, decal=True)
# 축제 광장 흩어진 색종이·제등 빛 반사(바닥)
# Walkable festive stone plaza scattered with colorful paper confetti and warm lantern glow.
# ---------------------------------------------------------------------------
def make_fst_conf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pav = R["pavement"]
    flg = R["flagstone"]
    stn = R["stone"]
    ear = R["earth"]
    sol = R["soil"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    grn = R["green"]
    whi = R["white"]

    # Organic staggered irregular stone-slab outer silhouette so decal blends seamlessly onto plaza floor
    def in_decal(x: int, y: int) -> bool:
        if y < 1 or y > 30 or x < 1 or x > 46:
            return False
        if y == 1 and (x < 4 or x > 43 or 21 <= x <= 23):
            return False
        if y == 30 and (x < 3 or x > 44 or 15 <= x <= 17):
            return False
        if x == 1 and not (6 <= y <= 15 or 21 <= y <= 27):
            return False
        if x == 2 and (y < 3 or y > 29):
            return False
        if x == 46 and not (4 <= y <= 12 or 18 <= y <= 26):
            return False
        if x == 45 and (y < 2 or y > 29):
            return False
        return True

    # Two warm overhead chochin lantern reflection pools cast onto the evening flagstones
    def glow_strength(x: int, y: int) -> float:
        d1 = math.hypot((x - 15.0) / 11.5, (y - 13.0) / 7.8)
        d2 = math.hypot((x - 34.0) / 10.5, (y - 18.5) / 7.2)
        g1 = max(0.0, 1.0 - d1)
        g2 = max(0.0, 1.0 - d2)
        return max(g1, g2 * 0.95)

    # Cut-granite Edo festival plaza flagstone courses (4 horizontal courses)
    courses = [
        (1, 8, [1, 12, 23, 35, 46]),
        (9, 16, [1, 8, 19, 30, 40, 46]),
        (17, 23, [1, 14, 26, 37, 46]),
        (24, 30, [1, 10, 22, 34, 46]),
    ]

    for y0, y1, x_splits in courses:
        for idx_s in range(len(x_splits) - 1):
            xa = x_splits[idx_s]
            xb = x_splits[idx_s + 1]
            alt = (idx_s + y0) % 2 == 0
            for y in range(y0, y1 + 1):
                for x in range(xa, xb + 1):
                    if not in_decal(x, y):
                        continue
                    g = glow_strength(x, y)
                    is_top_edge = (y == y0 and y0 > 1)
                    is_bot_seam = (y == y1 and y1 < 30)
                    is_left_edge = (x == xa and xa > 1)
                    is_right_seam = (x == xb and xb < 46)

                    if is_bot_seam or is_right_seam:
                        # Recessed mortar joint warmed slightly where lantern light pools
                        if g > 0.55:
                            col = sol[2]
                        elif g > 0.25:
                            col = sol[1]
                        else:
                            col = pav[1]
                    elif is_top_edge or is_left_edge:
                        # Top-left slab bevel catching lantern sheen
                        if g > 0.62:
                            col = aka[6]
                        elif g > 0.35:
                            col = ear[3]
                        else:
                            col = stn[2]
                    else:
                        # Flat walkable slab interior shifting smoothly from cool evening slate to warm amber-rose glow
                        grain = (x * 7 + y * 13 + idx_s * 5) % 17
                        if g > 0.68:
                            col = cha[6] if grain in (0, 1, 2) else (aka[5] if alt else cha[5])
                        elif g > 0.44:
                            col = ear[3] if grain in (0, 1) else (aka[4] if (grain == 2) else ear[2])
                        elif g > 0.22:
                            col = ear[1] if grain % 3 == 0 else (sol[2] if alt else flg[2])
                        else:
                            if grain == 0:
                                col = stn[2]
                            elif grain in (1, 2):
                                col = pav[1]
                            else:
                                col = flg[2] if alt else pav[2]
                    c.px(x, y, col)

    # Soften outer perimeter edge pixels so decal sits flush on plaza tiles
    for y in range(32):
        for x in range(48):
            if not in_decal(x, y):
                continue
            if not (in_decal(x - 1, y) and in_decal(x + 1, y) and in_decal(x, y - 1) and in_decal(x, y + 1)):
                g = glow_strength(x, y)
                c.px(x, y, sol[2] if g > 0.3 else flg[1])

    # --- Scattered Walkable Paper Confetti, Ribbon Strips & Dropped Poi Ring ---
    # Short fallen festival paper ribbon streamers (2-3px flat diagonal slips)
    ribbons = [
        ((9, 6), (10, 6), (11, 7), red[4], whi[6]),
        ((27, 11), (28, 10), (29, 10), pnk[4], pnk[5]),
        ((19, 22), (20, 23), (21, 23), blu[5], whi[6]),
        ((38, 24), (39, 23), (40, 23), yel[5], org[4]),
    ]
    for p0, p1, p2, c_a, c_b in ribbons:
        c.px(p0[0], p0[1], c_a)
        c.px(p1[0], p1[1], c_b)
        c.px(p2[0], p2[1], c_a)

    # Dropped flat pink kingyo-sukui paper poi ring resting on lower-left stone (x=12..15, y=24..26)
    c.hline(13, 14, 24, pnk[4])
    c.px(12, 25, pnk[4])
    c.px(13, 25, whi[6])  # torn paper bit inside scoop
    c.px(15, 25, pnk[3])
    c.hline(13, 14, 26, pnk[3])
    c.px(16, 26, pnk[4])  # tiny flat handle

    # Crisp scattered colorful festival paper confetti squares & petals across the plaza
    confetti = [
        (6, 11, yel[5]), (8, 15, pnk[4]), (12, 10, whi[6]), (14, 13, red[4]),
        (16, 8, blu[5]), (17, 15, yel[5]), (13, 18, grn[4]), (18, 12, pnk[5]),
        (21, 7, org[5]), (23, 14, whi[6]), (25, 18, red[4]), (28, 6, yel[5]),
        (30, 15, blu[4]), (32, 19, whi[6]), (34, 13, pnk[4]), (35, 17, yel[5]),
        (33, 22, red[4]), (37, 15, grn[4]), (40, 10, pnk[5]), (41, 19, whi[6]),
        (27, 26, yel[5]), (31, 27, pnk[4]), (7, 21, blu[5]), (42, 14, org[5]),
    ]
    for cx_f, cy_f, ccol in confetti:
        if in_decal(cx_f, cy_f):
            c.px(cx_f, cy_f, ccol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w04-fst-miko", 4, 3, "Class A", make_fst_miko),
    ("se-w04-fst-fish", 4, 3, "Class A", make_fst_fish),
    ("se-w04-fst-tako", 4, 3, "Class A", make_fst_tako),
    ("se-w04-fst-yag", 4, 4, "Class A", make_fst_yag),
    ("se-w04-fst-lnt", 4, 2, "Class A", make_fst_lnt),
    ("se-w04-fst-ring", 3, 2, "Class A", make_fst_ring),
    ("se-w04-fst-ice", 3, 2, "Class A", make_fst_ice),
    ("se-w04-fst-fire", 2, 2, "Class A", make_fst_fire),
    ("se-w04-fst-flag", 2, 3, "Class A", make_fst_flag),
    ("se-w04-fst-conf", 3, 2, "Class C (decal)", make_fst_conf),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 304, 344
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se04_ninja_port_festival - Batch se04_b03 Edo Summer Matsuri & Mikoshi (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
