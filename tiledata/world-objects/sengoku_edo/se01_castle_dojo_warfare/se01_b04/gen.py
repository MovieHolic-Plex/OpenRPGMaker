#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se01_b04.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b04
Title: 도검 대장간·타타라 용광로·갑옷 공방 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic Japanese Sengoku-Edo RPG top-down (distinct top plane + front face, top-left light)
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
for _cand in (
    REPO_ROOT / "harness" / "object-gen-v2",
    REPO_ROOT / "harness" / "object-gen-v2" / "src",
):
    if _cand.exists() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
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
# 1. se-w01-fge-furn — 64x48px (4x3, Class A)
# 옥강 제련 점토 화덕·나무 상자 풀무(후이고)
# Traditional Japanese clay katana forge (hidoko / tatara clay furnace)
# glowing bright orange beside a hinoki wooden box bellows (fuigo).
# ---------------------------------------------------------------------------
def make_fge_furn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    ert = R["earth"]
    soi = R["soil"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    kin = R["kinari"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground contact shadow under clay forge bank & wooden fuigo box bellows
    c.rect(3, 44, 40, 45, kur[0])
    c.hline(5, 39, 46, kur[1])
    c.rect(42, 42, 58, 43, kur[0])
    c.hline(44, 57, 44, kur[1])

    # --- Base Timber & Cut-Granite Curb of Hidoko Clay Forge (x=2..40, y=40..44) ---
    c.rect(2, 40, 40, 44, kur[0])
    c.px(2, 40, None)
    c.px(40, 40, None)
    c.hline(3, 39, 41, stn[4])
    c.hline(3, 15, 41, stn[5])
    c.rect(3, 42, 39, 43, stn[2])
    for jx in (10, 18, 25, 33):
        c.vline(jx, 41, 43, kur[0])
        c.px(jx + 1, 42, stn[3])

    # --- Plastered Refractory Clay Tatara/Hidoko Hearth Body (x=3..39, y=17..40) ---
    c.rect(3, 17, 39, 40, dwd[0])
    c.px(3, 17, None)
    c.px(39, 17, None)

    # 3/4 Top Baked-Clay Hearth Deck (x=4..38, y=18..29)
    for y in range(18, 30):
        for x in range(4, 39):
            dist = abs(x - 21)
            if y == 18:
                col = cha[7] if x < 22 else cha[6]
            elif x == 4:
                col = cha[6]
            elif x == 38:
                col = ert[2]
            elif y == 29:
                col = cha[6] if dist > 9 else aka[6]
            else:
                # Warm fire-baked clay plaster gradient toward glowing center trench
                if dist <= 9:
                    col = aka[5] if (x + y) % 5 != 0 else cha[5]
                elif x < 21:
                    col = ert[4] if (x * 3 + y) % 7 != 0 else cha[5]
                else:
                    col = ert[3] if (x + y * 2) % 6 != 0 else ert[2]
            c.px(x, y, col)

    # Subtle hand-troweled clay crack & charred timber edge trim around top deck
    c.hline(4, 38, 18, cha[6])
    c.hline(4, 18, 18, cha[7])
    c.px(9, 25, soi[2])
    c.px(10, 26, soi[2])
    c.px(33, 23, soi[2])
    c.px(34, 24, soi[2])

    # Front Vertical Baked-Clay Wall with Charred Timber Corner Posts (x=4..38, y=30..39)
    c.rect(4, 30, 38, 39, ert[1])
    c.hline(4, 38, 30, soi[1])  # crisp 1px overhang shadow beneath top clay lip
    for y in range(31, 40):
        for x in range(7, 36):
            dist = abs(x - 21)
            if dist <= 7:
                col = aka[3] if y < 35 else brk[2]
            elif x < 21:
                col = ert[2] if (x + y) % 4 != 0 else soi[3]
            else:
                col = soi[2] if (x + y) % 5 != 0 else soi[1]
            c.px(x, y, col)

    # Charred cedar corner retaining posts & horizontal tie-beam on clay hearth front
    for px0, lit in ((4, True), (36, False)):
        c.rect(px0, 30, px0 + 2, 39, dwd[0])
        c.vline(px0 + 1, 30, 39, wod[3] if lit else dwd[2])
        if lit:
            c.px(px0 + 1, 31, wod[4])
    c.hline(7, 35, 33, dwd[1])
    c.hline(7, 16, 33, wod[2])

    # Arched Clay Draft & Glowing Ember Cleanout Mouth at Lower Center (x=16..26, y=34..43)
    c.rect(16, 35, 26, 43, dwd[0])
    c.hline(17, 25, 34, dwd[0])
    c.hline(17, 25, 35, aka[5])  # fire-warmed clay arch rim
    c.vline(16, 36, 42, aka[4])
    c.vline(26, 36, 42, brk[1])
    c.rect(17, 36, 25, 42, kur[0])
    c.rect(18, 39, 24, 42, red[1])
    c.hline(19, 23, 41, org[3])
    c.px(21, 41, org[5])
    c.px(20, 40, org[4])
    c.hline(17, 25, 43, stn[2])

    # --- Rear Plastered Clay Spark-Shield Wall (Hibeki) & Sloped Side Wings (x=6..36, y=3..19) ---
    # Timber frame posts flanking rear clay spark-wall
    c.rect(6, 7, 9, 19, dwd[0])
    c.vline(7, 8, 18, wod[4])
    c.vline(8, 8, 18, wod[2])
    c.rect(33, 7, 36, 19, dwd[0])
    c.vline(34, 8, 18, wod[2])
    c.vline(35, 8, 18, dwd[2])

    # Thick fire-clay back wall (x=9..33, y=5..18) + kawara-tile / timber ridge cap (y=3..5)
    c.rect(8, 3, 34, 5, kur[0])
    c.hline(9, 33, 3, ibu[5])  # ibushi grey clay tile ridge cap
    c.hline(9, 20, 3, ibu[6])
    c.hline(9, 33, 4, ibu[3])
    c.rect(9, 5, 33, 18, dwd[0])
    for y in range(6, 18):
        for x in range(10, 33):
            # Soot-blackened lower-center arch behind roaring katana fire, pale clay plaster outer wall
            dx = (x - 21.0) / 8.5
            dy = (y - 18.0) / 8.5
            r2 = dx * dx + dy * dy
            if r2 <= 0.55:
                col = kur[0]
            elif r2 <= 0.85:
                col = dwd[1] if y < 14 else red[0]
            elif r2 <= 1.15:
                col = soi[1] if x > 21 else aka[2]
            else:
                col = kin[3] if x < 22 else kin[2]
                if y == 6:
                    col = crm[5] if x < 22 else kin[4]
            c.px(x, y, col)

    # Small sacred straw shide / protective fire talisman pinned high on left post (x=10..12, y=7..10)
    c.rect(10, 7, 11, 10, crm[6])
    c.px(11, 8, red[3])
    c.px(10, 9, kin[4])

    # --- Long Rectangular Katana Charcoal Trench (Hidoko) & Blazing Tamahagane Fire (x=11..31, y=11..28) ---
    # Deep iron-and-clay lined rectangular fire trough (x=11..31, y=19..27)
    c.rect(11, 19, 31, 27, kur[0])
    c.hline(12, 30, 19, soi[0])
    # Mound of black pine charcoal chunks (matsuzumi) banking both sides of the blast slot
    for y in range(20, 27):
        for x in range(12, 31):
            c.px(x, y, kur[1] if (x + y) % 2 == 0 else asp[1])
    for cx_p, cy_p, ccol in (
        (12, 21, kur[3]), (13, 24, kur[2]), (14, 26, kur[3]), (15, 20, asp[2]),
        (29, 21, kur[2]), (30, 23, kur[3]), (28, 26, kur[2]), (27, 20, asp[2]),
    ):
        c.px(cx_p, cy_p, ccol)

    # Intense central linear blast zone for long katana heating (x=14..28, y=20..26)
    c.rect(14, 21, 28, 25, red[1])
    c.rect(15, 21, 27, 25, brk[4])
    c.rect(16, 22, 26, 24, org[3])
    c.hline(17, 25, 23, org[5])
    c.hline(19, 24, 23, crm[6])  # blinding white-hot core at tuyere blast point!
    c.hline(18, 25, 22, org[4])
    c.hline(18, 24, 24, org[4])

    # Dancing Japanese Tatara Flame Tongues & Rising Golden Sparks (y=10..22)
    # Central tall flame column
    c.vline(21, 11, 22, org[3])
    c.vline(20, 13, 22, org[4])
    c.vline(22, 14, 22, org[4])
    c.vline(21, 14, 22, org[5])
    c.vline(21, 18, 22, crm[6])
    c.px(20, 12, red[3])
    # Left & right flanking flame licks
    c.vline(17, 15, 22, org[3])
    c.vline(18, 16, 22, org[5])
    c.px(16, 17, red[2])
    c.vline(25, 14, 22, org[3])
    c.vline(24, 16, 22, org[5])
    c.px(26, 17, red[2])
    # Bright pine-charcoal sparks popping upward against dark soot arch
    c.px(18, 11, org[5])
    c.px(24, 10, org[5])
    c.px(26, 13, org[4])
    c.px(15, 13, org[4])

    # Curved Glowing Katana Billet & Long Iron Tongs jutting front-left across clay deck (x=5..22, y=22..29)
    c.line(5, 29, 12, 26, kur[0])
    c.line(5, 28, 12, 25, stl[3])
    c.px(5, 28, stl[5])
    c.px(7, 27, stl[4])
    # Curved white-orange katana blade emerging from the coals
    c.px(13, 25, red[3])
    c.px(14, 25, org[3])
    c.px(15, 24, org[4])
    c.px(16, 24, org[5])
    c.px(17, 23, org[5])
    c.px(18, 23, crm[6])
    c.px(19, 23, crm[6])
    c.px(20, 23, crm[6])
    c.px(21, 22, org[5])

    #Hanging small iron fire-rake & water ladle on left clay cheek (x=5..8, y=20..36)
    c.vline(6, 20, 35, kur[0])
    c.vline(5, 21, 33, stl[3])
    c.hline(5, 7, 35, stl[4])

    # --- Clay-and-Bamboo Tuyere Air Duct (Haguchi) joining Fuigo to Forge (x=37..43, y=25..29) ---
    c.rect(37, 25, 43, 29, dwd[0])
    c.hline(38, 42, 26, cha[6])
    c.hline(38, 42, 27, ert[3])
    c.hline(38, 42, 28, soi[2])
    # Clay seal collar where tuyere enters forge side wall
    c.vline(39, 24, 29, ert[4])
    c.px(39, 25, cha[7])

    # --- Right: Traditional Japanese Hinoki Box Bellows (吹子 Fuigo, x=42..62, y=17..43) ---
    # Twin dark-timber floor skids under fuigo (x=43..46 and x=53..56, y=39..43)
    for sx in (43, 53):
        c.rect(sx, 39, sx + 3, 42, dwd[0])
        c.rect(sx + 1, 40, sx + 2, 41, flw[2])
        c.px(sx + 1, 40, flw[3])

    # Rectangular unpainted hinoki-cypress air chest (x=42..57, y=17..40)
    c.rect(42, 17, 57, 40, dwd[0])
    c.px(42, 17, None)
    c.px(57, 17, None)

    # 3/4 Top Plank Lid of Fuigo with transverse battens (x=43..56, y=18..25)
    c.rect(43, 18, 56, 25, cha[6])
    c.hline(43, 55, 18, cha[7])
    c.vline(43, 18, 25, cha[7])
    c.hline(43, 56, 21, cha[4])  # longitudinal plank seam
    c.hline(43, 56, 22, cha[7])
    c.hline(43, 56, 25, cha[5])
    # Two raised wooden lid clamping battens with black iron pegs
    for bx in (45, 53):
        c.vline(bx, 18, 25, cha[7])
        c.vline(bx + 1, 18, 25, cha[4])
        c.px(bx, 19, kur[1])
        c.px(bx, 24, kur[1])

    # Front Vertical Hinoki Side of Fuigo with Twin Square Check-Valve Housings (x=43..56, y=26..39)
    c.rect(43, 26, 56, 39, cha[4])
    c.hline(43, 56, 26, soi[2])  # crisp lid overhang shadow
    c.vline(43, 27, 39, cha[5])
    # Protruding square wooden intake valve boxes (left & right) + black sumi guild mark in center
    for vx in (44, 52):
        c.rect(vx, 29, vx + 3, 36, dwd[1])
        c.rect(vx + 1, 30, vx + 2, 35, cha[5])
        c.px(vx + 1, 30, cha[6])
        c.rect(vx + 1, 32, vx + 2, 33, kur[0])  # dark intake air slot
    # Sumi-ink brush calligraphy seal in center panel (x=49..50, y=29..36)
    c.vline(49, 29, 35, kur[1])
    c.px(50, 30, kur[1])
    c.px(50, 33, kur[1])
    c.px(49, 37, red[3])  # tiny vermilion craftsman hanko stamp!

    # Piston Push-Pull Rod & Vertical Hinoki T-Handle protruding right (x=57..62, y=24..34)
    c.rect(57, 27, 58, 31, dwd[0])
    c.vline(57, 28, 30, cha[5])
    c.rect(58, 28, 60, 30, dwd[0])
    c.hline(58, 60, 29, cha[7])
    # Vertical ergonomic wooden T-grip (x=60..62, y=24..34)
    c.rect(60, 24, 62, 34, dwd[0])
    c.vline(61, 25, 33, cha[6])
    c.px(61, 25, cha[7])
    c.px(61, 26, cha[7])
    c.px(61, 33, cha[4])

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-fge-anvl — 32x32px (2x2, Class A)
# 통나무 박힌 도공 사각 강철 모루·망치
# Square Japanese swordsmith kanatoko anvil embedded in a bound oak block
# with forged hibashi tongs, glowing tamahagane billet, and offset hammer.
# ---------------------------------------------------------------------------
def make_fge_anvl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]

    # Ground contact shadow beneath oak anvil block & offset hammer
    c.ellipse(15.5, 28.0, 12.6, 2.8, kur[0])
    c.hline(5, 26, 30, kur[1])

    # --- Heavy Bound Keyaki/Oak Timber Block (木台 Mokudai, x=4..26, y=13..29) ---
    for y in range(16, 29):
        c.px(5, y, dwd[0])
        c.px(25, y, dwd[0])
        for x in range(6, 25):
            if x <= 8:
                col = flw[3]
            elif x <= 12:
                col = cha[5]  # top-left lit hewn oak facets
            elif x <= 16:
                col = flw[3]
            elif x <= 20:
                col = wod[3]
            else:
                col = wod[2] if x < 23 else dwd[2]
            # Vertical wood grain & mortise checks
            if x in (9, 15, 21) and (y + x) % 4 != 0:
                col = wod[2] if x == 9 else dwd[1]
            c.px(x, y, col)

    # Rounded front bottom edge of heavy timber block (y=28..29)
    c.hline(6, 24, 28, dwd[1])
    c.hline(8, 22, 29, dwd[0])

    # Twin Heavy Forged-Iron Binding Hoops around timber block (y=19..20 and y=25..26)
    for hy in (20, 25):
        c.rect(5, hy, 25, hy + 1, kur[0])
        c.hline(6, 24, hy, kur[3])
        c.hline(7, 13, hy, stl[4])
        c.px(9, hy, stl[5])
        for rx in (8, 15, 22):
            c.px(rx, hy, stl[6] if rx <= 15 else stl[4])

    # 3/4 Cut Oak End-Grain Top Plane surrounding mortised Kanatoko (cx=15.0, cy=15.8)
    c.ellipse(15.0, 15.8, 10.2, 3.4, dwd[0])
    c.ellipse(15.0, 15.8, 9.2, 2.6, ced[4])
    c.hline(7, 18, 14, cha[7])  # crisp top-left cut-oak highlight
    c.hline(6, 22, 15, cha[6])
    c.hline(7, 22, 17, cha[5])
    # Tightly driven hardwood mortise wedges around steel column base
    c.hline(8, 22, 16, dwd[1])
    c.px(8, 15, cha[7])
    c.px(22, 15, cha[4])

    # --- Square Japanese Swordsmith Anvil (金床 Kanatoko, x=9..21, y=4..16) ---
    # Massive rectangular hardened-steel block deeply embedded in the oak stump
    c.rect(9, 4, 21, 16, kur[0])

    # 3/4 Mirror-Polished Flat Rectangular Steel Striking Face (x=10..20, y=5..8)
    c.rect(10, 5, 20, 8, stl[5])
    c.hline(10, 19, 5, whi[6])   # razor-sharp top-left bevel gleam
    c.vline(10, 5, 8, cwh[5])
    c.hline(11, 17, 6, stl[6])
    c.hline(10, 20, 8, cwh[4])   # bright front bevel separating top face from front cheek

    # Front & Right Vertical Forged-Steel Column Cheeks (x=10..20, y=9..15)
    c.rect(10, 9, 20, 15, kur[2])
    c.hline(10, 20, 9, kur[1])   # crisp plane-change shadow under polished face
    # Left-lit chamfer & central hammered fuller face on kanatoko front
    c.rect(10, 10, 13, 15, ibu[4])
    c.vline(10, 10, 15, stl[4])
    c.rect(14, 10, 17, 15, ibu[3])
    c.rect(18, 10, 20, 15, kur[1])
    # Base fillet seated into oak mortise (y=16)
    c.hline(9, 21, 16, kur[0])

    # --- Glowing Folded Tamahagane Steel Billet & Long Hibashi Tongs ---
    # White-orange folded tamahagane block centered on kanatoko face (x=13..19, y=6..8)
    c.rect(13, 6, 19, 7, org[4])
    c.hline(14, 18, 6, org[5])
    c.hline(15, 17, 6, crm[6])  # blinding white-hot hammered core!
    c.px(13, 7, red[3])
    c.px(19, 7, org[3])
    # Warm orange reflection on polished steel face at y=8
    c.hline(14, 18, 8, org[4])

    # Forged Iron Hibashi Tongs clamping billet from left (x=1..13, y=6..12)
    c.rect(11, 6, 13, 8, kur[0])
    c.px(12, 7, stl[4])
    c.line(11, 8, 2, 11, kur[0])
    c.line(11, 7, 2, 10, stl[4])
    c.line(11, 9, 3, 12, kur[0])
    c.line(11, 8, 4, 11, ibu[3])
    c.px(10, 8, cwh[5])  # bright tong pivot rivet

    # --- Japanese Swordsmith Offset Forging Hammer (横座鎚 Tsuchi) at Front-Right (x=19..29, y=13..29) ---
    # Polished oak handle leaning up-right (from (22,27) to (28,14))
    c.line(22, 27, 28, 14, dwd[0])
    c.line(24, 27, 29, 15, dwd[0])
    c.line(23, 27, 28, 15, cha[6])
    c.px(28, 14, cha[7])
    c.px(27, 16, cha[7])
    # Characteristic Japanese asymmetric forward-weighted cylindrical iron head (x=18..25, y=23..28)
    c.rect(18, 24, 25, 28, kur[0])
    c.rect(19, 23, 22, 24, kur[0])
    c.rect(19, 25, 24, 27, ibu[3])
    c.hline(19, 23, 24, stl[5])  # lit top spine of Japanese tsuchi head
    c.px(19, 24, whi[6])         # bright striking face edge
    c.vline(19, 25, 27, stl[4])
    c.px(23, 25, cha[6])         # wooden handle eye tenon wedged through rear of head

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-fge-trou — 48x32px (3x2, Class A)
# 야키이레(담금질) 긴 나무 수조·증기
# Long dark cedar blade-quenching water trough (yaki-ire mizubune)
# with a glowing quenched katana blade and crisp wisps of white steam.
# ---------------------------------------------------------------------------
def make_fge_trou() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]
    kaw = R["kawara"]

    # Ground contact shadow & wet water splashes around long cedar trough
    c.rect(3, 27, 44, 28, kur[0])
    c.hline(5, 42, 29, kur[1])
    c.px(8, 30, gls[1])
    c.px(9, 30, kaw[2])
    c.px(35, 30, gls[1])

    # Twin heavy cross-timber floor skids supporting trough (x=7..11 and x=36..40, y=25..29)
    for sx in (7, 36):
        c.rect(sx, 25, sx + 4, 29, dwd[0])
        c.rect(sx + 1, 26, sx + 3, 28, wod[3])
        c.px(sx + 1, 26, flw[3])

    # --- Long Rectangular Heavy Dark-Cedar Trough Body (水舟 Mizubune, x=2..45, y=10..27) ---
    c.rect(2, 10, 45, 27, dwd[0])
    c.px(2, 10, None)
    c.px(45, 10, None)

    # 3/4 Top Thick Cedar Plank Rim framing long water channel (x=3..44, y=11..18)
    c.rect(3, 11, 44, 18, wod[4])
    c.hline(4, 43, 11, ced[5])   # top-left lit rear rim bevel
    c.hline(4, 24, 11, ced[6])
    c.vline(3, 12, 18, ced[5])
    c.vline(4, 12, 17, flw[4])
    c.vline(44, 12, 18, wod[2])
    # Exposed mortise-and-tenon box-joint pegs at all 4 timber corners
    for cx_p, cy_p in ((4, 12), (43, 12), (4, 17), (43, 17)):
        c.px(cx_p, cy_p, cha[6])

    # Recessed dark wet inner cedar wall visible above waterline (x=6..41, y=12..13)
    c.rect(6, 12, 41, 17, dwd[0])
    c.hline(7, 40, 12, dwd[2])
    c.hline(7, 40, 13, wod[1])

    # Long Quenching Water Channel (x=7..40, y=14..17)
    c.rect(7, 14, 40, 17, gls[1])
    c.hline(8, 39, 14, gls[2])
    c.hline(8, 39, 15, tea[1])
    c.hline(8, 39, 16, gls[2])
    c.hline(10, 26, 15, tea[2])

    # Submerged Curved Katana Blade Mid-Yaki-ire Quench! (x=11..36, y=14..16)
    # Bubbling turquoise-white water ripples & glowing cherry-orange thermal spine beneath surface
    c.hline(12, 34, 14, gls[4])
    c.hline(13, 33, 16, gls[4])
    for bx in range(13, 34):
        yy = 15 if 17 <= bx <= 29 else 14
        if bx in (15, 21, 27, 31):
            c.px(bx, yy, cwh[5])      # boiling steam bubble hiss!
        elif 18 <= bx <= 28:
            c.px(bx, 15, org[4] if bx % 2 == 0 else org[5])  # glowing hamon heat line under water
        else:
            c.px(bx, 15, red[3])
    c.px(11, 15, gls[5])
    c.px(35, 15, gls[6])

    # Front top cedar rim lip cleanly overlapping front of water channel (y=18)
    c.hline(3, 44, 18, flw[4])
    c.hline(3, 25, 18, ced[5])
    # Wet water splash darkening center of front cedar lip
    c.hline(18, 28, 18, wod[3])

    # Front Vertical Dark Weathered Cedar Side Wall (x=3..44, y=19..26)
    c.rect(3, 19, 44, 26, wod[2])
    c.hline(3, 44, 19, dwd[1])  # crisp 1px shadow below top rim overhang
    # Horizontal cedar plank seam at y=23 + subtle wet stain streaks
    for y in range(20, 27):
        for x in range(4, 44):
            if y == 23:
                col = dwd[1]
            elif x < 18:
                col = wod[3] if y != 24 else flw[3]
            elif x < 33:
                col = wod[2] if y != 24 else wod[3]
            else:
                col = dwd[3] if x < 40 else dwd[2]
            # Wet overflow drip streak near center
            if 20 <= x <= 25 and y <= 24:
                col = dwd[2]
            c.px(x, y, col)

    # Three Forged Black-Iron Vertical Straps clamping the cedar trough (x=10, 24, 37)
    for ix in (10, 24, 37):
        c.vline(ix, 11, 12, kur[2])
        c.px(ix, 11, stl[4])
        c.vline(ix, 18, 26, kur[0])
        c.vline(ix + 1, 19, 26, kur[2] if ix < 30 else kur[1])
        c.px(ix, 20, stl[5] if ix <= 24 else stl[3])
        c.px(ix, 25, stl[4])

    # Long Swordsmith Tongs gripping the quenched katana tang from upper-right (x=34..46, y=7..15)
    c.line(34, 15, 45, 8, kur[0])
    c.line(34, 14, 45, 7, stl[4])
    c.line(35, 15, 46, 9, kur[0])
    c.px(35, 14, org[3])  # warm tang collar just above waterline
    c.px(39, 11, cwh[5])  # tong hinge rivet
    c.px(45, 7, stl[5])

    # --- Crisp Opaque White Steam Wisps venting along trough length (y=1..13, binary alpha) ---
    steam_pixels = [
        # Left gentle wisp (x=13..16, y=4..12)
        (14, 12, cwh[3]), (15, 12, whi[5]),
        (13, 11, cwh[4]), (14, 11, whi[6]),
        (13, 10, whi[5]), (14, 10, cwh[3]),
        (14, 9, whi[6]), (15, 9, cwh[4]),
        (15, 8, whi[5]),
        (14, 7, whi[6]), (15, 7, cwh[3]),
        (14, 6, cwh[4]),
        (15, 5, cwh[3]),
        # Center main curling yaki-ire steam plume (x=21..26, y=1..13)
        (22, 13, cwh[4]), (23, 13, whi[6]), (24, 13, whi[5]),
        (21, 12, cwh[3]), (22, 12, whi[6]), (23, 12, whi[5]),
        (21, 11, whi[5]), (22, 11, whi[6]), (23, 11, cwh[3]),
        (22, 10, whi[6]), (23, 10, whi[5]), (24, 10, cwh[3]),
        (23, 9, whi[6]), (24, 9, whi[5]), (25, 9, cwh[3]),
        (23, 8, cwh[4]), (24, 8, whi[6]),
        (22, 7, whi[6]), (23, 7, whi[5]),
        (21, 6, whi[5]), (22, 6, whi[6]),
        (22, 5, whi[6]), (23, 5, cwh[4]),
        (23, 4, whi[5]), (24, 4, cwh[3]),
        (23, 3, whi[6]),
        (22, 2, cwh[4]),
        (23, 1, cwh[3]),
        # Right secondary steam puff near tang entry (x=30..33, y=5..12)
        (31, 12, whi[5]), (32, 12, cwh[3]),
        (30, 11, cwh[4]), (31, 11, whi[6]),
        (30, 10, whi[6]), (31, 10, cwh[4]),
        (31, 9, whi[5]), (32, 9, cwh[3]),
        (32, 8, whi[6]),
        (31, 7, whi[5]),
        (31, 6, cwh[3]),
    ]
    for sx_p, sy_p, scol in steam_pixels:
        c.px(sx_p, sy_p, scol)

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-fge-pol — 48x32px (3x2, Class A)
# 명검 연마용 숫돌·물통 토기시 작업대
# Low wooden sword-polisher bench (togidai) lined with graded Kyoto whetstones,
# gleaming katana blade mid-polish, and hinoki wooden water bucket + ladle.
# ---------------------------------------------------------------------------
def make_fge_pol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    brk = R["brick"]
    yel = R["yellow"]
    kin = R["kinari"]
    crm = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]

    # Ground contact shadow beneath low togidai bench & hinoki water bucket
    c.rect(3, 27, 33, 28, kur[0])
    c.hline(5, 32, 29, kur[1])
    c.ellipse(40.0, 27.5, 5.8, 2.2, kur[0])

    # --- Low Hinoki Sword-Polisher Bench (研ぎ台 Togidai, x=2..33, y=10..28) ---
    # Four sturdy low trestle legs & lower drip-board stretcher (y=21..28)
    for lx in (4, 30):
        c.rect(lx, 21, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 22, 27, cha[4] if lx < 20 else wod[2])
    # Lower slatted whetstone storage shelf between legs (x=6..30, y=24..26)
    c.rect(6, 24, 30, 26, dwd[0])
    c.hline(7, 29, 25, cha[4])

    # Main 3/4 Low Hinoki Workbench Top & Front Apron (x=2..33, y=11..22)
    c.rect(2, 11, 33, 22, dwd[0])
    c.px(2, 11, None)
    c.px(33, 11, None)
    # 3/4 Top Hinoki Plank Surface (x=3..32, y=12..19)
    c.rect(3, 12, 32, 19, cha[6])
    c.hline(4, 31, 12, cha[7])
    c.vline(3, 12, 19, cha[7])
    c.hline(3, 32, 15, cha[5])  # clean hinoki plank joint
    c.hline(3, 32, 16, cha[7])
    c.hline(3, 32, 19, ced[5])
    # Damp dark-wood water ring around central sharpening bridge (x=14..26, y=14..18)
    c.rect(14, 14, 25, 18, cha[4])
    c.px(15, 17, gls[4])  # tiny water droplet glint on wet wood

    # Front Vertical Hinoki Apron with Mortise Tenons (x=3..32, y=20..21)
    c.hline(3, 32, 20, flw[2])
    c.hline(3, 32, 21, cha[4])
    c.hline(4, 16, 21, cha[5])
    c.px(5, 21, dwd[1])
    c.px(30, 21, dwd[1])

    # --- Left: Three Graded Natural Japanese Whetstones (砥石 Toishi, x=4..12, y=9..18) ---
    # 1. Coarse blue-grey Binsui-do stone (x=4..6, y=10..17)
    c.rect(4, 10, 6, 17, kur[0])
    c.px(5, 10, til[5])  # 3/4 top face
    c.px(5, 11, til[6])
    c.vline(5, 12, 16, til[4])
    # 2. Medium terracotta-red Kaisei/Akamon stone (x=7..9, y=10..17)
    c.rect(7, 10, 9, 17, dwd[0])
    c.px(8, 10, brk[6])
    c.px(8, 11, brk[5])
    c.vline(8, 12, 16, brk[4])
    # 3. Fine pale-cream Uchigumori finishing stone (x=10..12, y=11..18)
    c.rect(10, 11, 12, 18, dwd[0])
    c.px(11, 11, yel[5])
    c.px(11, 12, yel[4])
    c.vline(11, 13, 17, yel[3])

    # --- Center: Elevated Sloped Sharpening Saddle & Active Kyoto Awasedo Whetstone (x=15..25, y=9..18) ---
    # Wooden togidai bridge block (x=15..24, y=13..18)
    c.rect(15, 13, 24, 18, dwd[0])
    c.rect(16, 15, 23, 17, wod[3])
    # Active wet golden-cream Awasedo whetstone block mounted atop saddle (x=16..23, y=10..15)
    c.rect(16, 10, 23, 15, dwd[1])
    c.rect(17, 10, 22, 12, yel[5])  # 3/4 wet top stone plane
    c.hline(17, 20, 10, crm[6])     # wet specular film on stone
    c.hline(17, 22, 13, yel[3])     # front vertical stone thickness
    c.hline(17, 22, 14, yel[2])
    # Grey steel-slurry streak (togi-じる) across center of whetstone
    c.hline(18, 21, 11, ibu[4])

    # --- Gleaming Curved Masterwork Katana Blade resting diagonally across Active Whetstone (x=7..33, y=7..16) ---
    # Wooden polishing tang-holder handle (togibō) on lower-left (x=7..12, y=14..16)
    c.line(7, 16, 12, 14, dwd[0])
    c.line(7, 15, 12, 13, cha[6])
    # Mirror-polished curved steel katana blade sweeping from (12,14) across stone to kissaki tip at (32,7)
    blade_pts = [
        (12, 13), (13, 13), (14, 12), (15, 12), (16, 12), (17, 11), (18, 11),
        (19, 11), (20, 10), (21, 10), (22, 10), (23, 9), (24, 9), (25, 9),
        (26, 8), (27, 8), (28, 8), (29, 7), (30, 7), (31, 7),
    ]
    for idx, (bx, by) in enumerate(blade_pts):
        c.px(bx, by - 1, kur[1])  # crisp back-edge mune outline
        # Alternating milky hamon wave & mirror ji steel!
        c.px(bx, by, whi[6] if idx % 3 != 1 else cwh[4])
        c.px(bx, by + 1, stl[5] if idx % 2 == 0 else ibu[6])
        if idx < len(blade_pts) - 2:
            c.px(bx, by + 2, kur[0])
    # Razor-sharp geometric kissaki point at (32, 7)
    c.px(32, 7, whi[6])
    c.px(32, 8, kur[0])

    # Folded white nuguigami wiping paper stack & tiny clove-oil bottle at front-right of bench (x=27..31, y=13..18)
    c.rect(27, 15, 30, 18, kin[1])
    c.rect(27, 15, 29, 17, whi[6])
    c.px(28, 16, whi[5])
    # Tiny ceramic choji-oil bottle with cork stopper (x=29..31, y=11..15)
    c.rect(29, 12, 31, 15, dwd[0])
    c.px(30, 11, cha[6])
    c.px(30, 13, tea[4])
    c.px(30, 14, tea[2])

    # --- Right: Copper-Hooped Hinoki Water Bucket (手桶 Teoke) & Bamboo Ladle (x=34..46, y=12..28) ---
    # Cylindrical hinoki stave bucket body (x=35..45, y=15..27)
    for y in range(16, 27):
        c.px(35, y, dwd[0])
        c.px(45, y, dwd[0])
        for x in range(36, 45):
            if x in (38, 41, 43):
                col = cha[3]
            elif x <= 38:
                col = cha[7]
            elif x <= 41:
                col = cha[6]
            else:
                col = cha[4] if x < 44 else wod[3]
            c.px(x, y, col)
    c.hline(36, 44, 27, dwd[0])
    # Two gleaming copper/brass hoops binding bucket (y=19 and y=24)
    for hy in (19, 24):
        c.hline(35, 45, hy, dwd[1])
        c.hline(36, 44, hy, org[4])
        c.hline(36, 39, hy, org[5])

    # 3/4 Oval Hinoki Bucket Rim & Clear Water Fill (cx=40.0, cy=15.5)
    c.ellipse(40.0, 15.5, 5.2, 2.3, dwd[0])
    c.ellipse(40.0, 15.5, 4.4, 1.7, cha[7])
    c.ellipse(40.0, 15.7, 3.6, 1.2, gls[2])
    c.hline(38, 41, 15, gls[5])
    c.px(39, 15, whi[6])  # bright water sparkle

    # Bamboo Water Ladle (柄杓 Hishaku) resting diagonally across bucket rim (x=33..46, y=12..16)
    c.line(33, 13, 46, 16, dwd[0])
    c.line(33, 12, 45, 15, yel[4])
    c.rect(40, 13, 43, 16, dwd[0])
    c.rect(41, 14, 42, 15, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-fge-tama — 32x32px (2x2, Class A)
# 반짝이는 옥강(다마하가네)·숯 바구니
# Twin woven bamboo baskets heaped with split black pine charcoal (matsuzumi)
# and glittering raw high-carbon tamahagane jewel-steel blooms.
# ---------------------------------------------------------------------------
def make_fge_tama() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]

    # Ground contact shadow beneath staggered twin woven bamboo baskets
    c.ellipse(10.5, 24.5, 9.0, 2.6, kur[0])
    c.ellipse(20.5, 27.8, 9.5, 2.6, kur[0])
    c.hline(13, 27, 30, kur[1])

    # --- Basket 1 (Rear-Left): Deep Woven Bamboo Pine-Charcoal Basket (松炭籠, x=2..19, y=4..25) ---
    for y in range(10, 24):
        inset = 1 if y >= 21 else 0
        lx = 2 + inset
        rx = 19 - inset
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            # Authentic cross-woven split-bamboo checkerboard texture!
            weave = ((x // 2) + y) % 2 == 0
            if x <= 6:
                col = yel[4] if weave else cha[6]
            elif x <= 11:
                col = yel[3] if weave else cha[5]
            elif x <= 15:
                col = cha[5] if weave else ert[2]
            else:
                col = ert[1] if weave else wod[2]
            if y in (15, 20):  # horizontal bamboo hoop bands
                col = cha[6] if x < 11 else cha[4]
            c.px(x, y, col)
    c.hline(4, 17, 24, dwd[0])

    # Thick Braided Bamboo Rim of Rear Basket (cx=10.5, cy=10.0, rx=8.6, ry=3.0)
    c.ellipse(10.5, 10.0, 8.6, 3.0, dwd[0])
    c.ellipse(10.5, 10.0, 7.7, 2.3, yel[4])

    # Heaped Split Black Pine Charcoal Sticks (松炭 Matsuzumi) mounded above rim (x=4..17, y=4..11)
    c.ellipse(10.5, 9.2, 6.8, 2.4, kur[0])
    charcoal_sticks = [
        # (x0, y0, x1, y1, body_col, highlight_col)
        (5, 8, 9, 6, kur[1], kur[3]),
        (7, 9, 12, 5, kur[0], asp[3]),
        (10, 10, 15, 6, kur[1], kur[3]),
        (12, 10, 16, 8, kur[0], kur[2]),
        (6, 10, 11, 8, asp[1], kur[3]),
        (8, 7, 13, 4, kur[0], ibu[3]),
    ]
    for x0, y0, x1, y1, bcol, hcol in charcoal_sticks:
        c.line(x0, y0, x1, y1 + 1, kur[0])
        c.line(x0, y0, x1, y1, bcol)
        c.px(x0 + 1, y0, hcol)  # crisp silky charcoal grain highlight
        c.px(x1, y1, asp[2])    # cut charcoal end-face
    # Front braided bamboo rim arc overlapping front of charcoal heap
    for x in range(4, 18):
        ry = int(round(10.0 + 2.3 * math.sqrt(max(0.0, 1.0 - ((x - 10.5) / 7.8) ** 2))))
        c.px(x, ry, yel[4] if x < 12 else cha[5])
        c.px(x, ry + 1, dwd[0])

    # --- Basket 2 (Front-Right): Sturdy Bamboo Sorting Basket of Glittering Tamahagane (玉鋼籠, x=11..30, y=11..29) ---
    for y in range(16, 28):
        inset = 1 if y >= 25 else 0
        lx = 11 + inset
        rx = 30 - inset
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            weave = ((x // 2) + y) % 2 == 1
            if x <= 16:
                col = cha[7] if weave else yel[4]
            elif x <= 21:
                col = yel[4] if weave else cha[5]
            elif x <= 25:
                col = cha[5] if weave else ert[2]
            else:
                col = ert[1] if weave else wod[2]
            if y == 21:
                col = yel[4] if x < 21 else cha[4]
            c.px(x, y, col)
    c.hline(13, 28, 28, dwd[0])
    c.hline(15, 26, 29, dwd[0])

    # 3/4 Braided Bamboo Rim of Front Tamahagane Basket (cx=20.5, cy=16.0, rx=9.6, ry=3.4)
    c.ellipse(20.5, 16.0, 9.6, 3.4, dwd[0])
    c.ellipse(20.5, 16.0, 8.6, 2.6, cha[7])
    c.ellipse(20.5, 16.2, 7.5, 2.0, kur[1])

    # Glittering Craggy Silver-White Tamahagane Jewel-Steel Blooms heaped high! (x=13..28, y=10..18)
    blooms = [
        # (cx, cy, r_w, r_h, light_top, mid_facet, shadow_facet, temper_glint)
        (16, 15, 3, 2, cwh[5], stl[5], ibu[2], til[4]),
        (24, 15, 3, 2, stl[6], ibu[5], kur[2], org[3]),
        (20, 13, 3, 3, whi[6], cwh[4], ibu[3], til[5]),
        (18, 16, 2, 2, whi[6], stl[5], kur[2], ibu[6]),
        (22, 16, 3, 2, cwh[5], ibu[5], kur[2], org[4]),
    ]
    for bx, by, rw, rh, c_hi, c_mid, c_sh, c_tmp in blooms:
        c.rect(bx - rw, by - rh, bx + rw, by + 1, kur[0])
        c.rect(bx - rw + 1, by - rh + 1, bx + rw - 1, by, c_mid)
        # Craggy crystalline top-left facets of high-carbon jewel steel
        c.px(bx - 1, by - rh + 1, c_hi)
        c.px(bx, by - rh + 1, whi[6])
        c.px(bx - rw + 1, by - 1, c_hi)
        # Subtle iridescent peacock-blue / golden-amber oxide glint characteristic of grade-1 tamahagane!
        c.px(bx + 1, by - 1, c_tmp)
        c.px(bx + rw - 1, by, c_sh)

    # Front braided bamboo rim cleanly overlapping lower edge of steel blooms
    for x in range(13, 29):
        ry = int(round(16.0 + 2.6 * math.sqrt(max(0.0, 1.0 - ((x - 20.5) / 8.7) ** 2))))
        c.px(x, ry, cha[7] if x < 21 else yel[3])
        c.px(x, ry + 1, dwd[0])

    # Small steel bloom-testing hammer resting at front-left floor (x=3..11, y=25..29)
    c.line(3, 28, 9, 26, dwd[0])
    c.line(3, 27, 9, 25, cha[6])
    c.rect(8, 25, 11, 28, kur[0])
    c.px(9, 26, cwh[5])
    c.px(10, 26, stl[4])
    c.px(9, 27, ibu[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-fge-lace — 48x32px (3x2, Class A)
# 갑옷 비단 끈(오도시) 엮는 공방 작업대
# Samurai armorer's (katchushi) wooden workbench scattered with black-lacquered
# kozane iron scales, crimson & indigo odoshi silk cords, and lacing awls.
# ---------------------------------------------------------------------------
def make_fge_lace() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    kin = R["kinari"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath four workbench legs
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(6, 41, 30, kur[1])

    # --- Seasoned Zelkova/Hinoki Armorer's Workbench (甲冑師作業台, x=2..45, y=8..29) ---
    # Rear & front square timber legs + lower storage shelf (y=21..29)
    for lx in (4, 41):
        c.rect(lx, 21, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 22, 28, flw[3] if lx < 20 else wod[3])
        c.vline(lx + 2, 22, 28, wod[2])

    # Lower wooden stretcher shelf (x=7..41, y=25..27) holding rolled lacing silk bolts
    c.rect(7, 25, 41, 27, dwd[0])
    c.hline(8, 40, 26, flw[2])
    # Rolled crimson & indigo odoshi cord bundles stored on lower shelf
    c.rect(10, 23, 15, 25, red[1])
    c.hline(11, 14, 24, red[4])
    c.rect(16, 23, 21, 25, nav[1])
    c.hline(17, 20, 24, nav[4])
    # Small black-lacquered kozane storage box under right side
    c.rect(28, 22, 37, 25, kur[0])
    c.rect(29, 23, 36, 24, kur[2])
    c.px(32, 23, org[5])  # gold crest clasp

    # Main Workbench 3/4 Top Plank Plane & Two-Drawer Front Apron (x=2..45, y=8..22)
    c.rect(2, 8, 45, 22, dwd[0])
    c.px(2, 8, None)
    c.px(45, 8, None)

    # 3/4 Top Polished Hardwood Surface (x=3..44, y=9..17)
    for y in range(9, 18):
        for x in range(3, 45):
            if y == 9:
                col = cha[7] if x < 28 else cha[6]
            elif x == 3:
                col = cha[7]
            elif x == 44:
                col = cha[4]
            elif y == 13:
                col = flw[3]  # plank seam
            elif y == 17:
                col = cha[6] if x < 26 else cha[5]
            else:
                col = cha[5] if x < 30 else flw[3]
                if (x + y * 3) % 11 == 0:
                    col = cha[6]
            c.px(x, y, col)

    # Front Apron with Twin Craftsman Drawers & Iron Warabite Pulls (x=3..44, y=18..21)
    c.rect(3, 18, 44, 21, wod[2])
    c.hline(3, 44, 18, dwd[1])  # crisp tabletop overhang shadow
    for dx0 in (6, 25):
        c.rect(dx0, 19, dx0 + 16, 21, dwd[1])
        c.rect(dx0 + 1, 19, dx0 + 15, 20, flw[2])
        # Brass/iron drawer pull plate
        c.hline(dx0 + 7, dx0 + 9, 20, kur[0])
        c.px(dx0 + 8, 19, org[4])

    # --- Center of Bench: Black-Lacquered Samurai Sode/Do Armor Plate Mid-Lacing (x=15..32, y=7..21) ---
    # Pale hemp work-cloth pad laid under the fine lacquer armor (x=14..33, y=9..16)
    c.rect(14, 10, 33, 16, kin[1])
    c.rect(15, 10, 32, 15, kin[4])
    c.hline(15, 28, 10, kin[5])

    # Three Curved Horizontal Rows of Glossy Black-Urushi Kozane Scales laced with Crimson Odoshi!
    for row_i, ry in enumerate((9, 11, 13)):
        c.rect(17, ry, 30, ry + 1, kur[0])
        for kx in range(18, 30):
            if kx % 2 == 0:
                # Glossy black-lacquered iron scale highlight + gold top edge on row 0
                c.px(kx, ry, org[5] if row_i == 0 else stl[5])
                # Vibrant crimson silk odoshi vertical lacing stitch!
                c.px(kx, ry + 1, red[4] if kx < 26 else red[3])
            else:
                c.px(kx, ry, kur[2])
                c.px(kx, ry + 1, mpl[4])

    # Trailing Loose Crimson Silk Odoshi Cords draping over the front edge of the workbench! (y=15..22)
    for tx, len_y in ((19, 21), (22, 22), (25, 20), (28, 21)):
        c.vline(tx, 15, len_y, red[1])
        c.vline(tx, 15, len_y - 1, red[4])
        c.px(tx, 15, red[5])
        c.px(tx, len_y, org[5])  # brass lacing needle / aglet tip!

    # --- Left of Bench: Silk Cord Spools & Unlaced Kozane Scale Stack (x=4..13, y=8..16) ---
    # Upright wooden spool wound with crimson silk cord (x=5..7, y=9..14)
    c.rect(5, 9, 7, 14, dwd[0])
    c.hline(5, 7, 9, cha[7])
    c.rect(5, 10, 7, 12, red[3])
    c.px(6, 11, red[5])
    c.hline(5, 7, 13, cha[5])
    # Second spool wound with deep indigo (kon-ito) silk braid (x=8..10, y=10..15)
    c.rect(8, 10, 10, 15, dwd[0])
    c.hline(8, 10, 10, cha[7])
    c.rect(8, 11, 10, 13, nav[4])
    c.px(9, 12, nav[5])
    # Neat fan-stack of unlaced black-and-gold iron kozane scales (x=5..12, y=14..16)
    c.rect(5, 14, 12, 16, kur[0])
    c.hline(6, 11, 15, stl[4])
    c.px(7, 15, org[5])
    c.px(9, 15, org[4])

    # --- Right of Bench: Armorer's Lacing Awls, Mallet & Gold菊 Kanamono Rivets (x=34..43, y=9..16) ---
    # Two wooden-handled steel lacing awls (kiri) lying angled (x=35..41, y=10..13)
    c.line(35, 12, 38, 10, cwh[5])
    c.rect(38, 10, 41, 11, cha[6])
    c.line(36, 14, 39, 12, stl[5])
    c.rect(39, 12, 42, 13, red[3])
    # Small dish of golden chrysanthemum armor rivets (x=35..38, y=14..16)
    c.rect(35, 14, 38, 16, kur[1])
    c.px(36, 15, org[5])
    c.px(37, 15, yel[5])
    # Small rawhide/wooden armorer's mallet at far right (x=40..43, y=13..16)
    c.vline(41, 13, 16, cha[6])
    c.rect(40, 13, 43, 14, cha[7])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-fge-tsub — 48x48px (3x3, Class A)
# 칼코등이(츠바)·칼집 전시 목재 선반
# Multi-tier Japanese craftsman timber display shelf showcasing ornate bronze
# & iron tsuba sword guards, diamond-wrapped tsuka hilts, and lacquered saya.
# ---------------------------------------------------------------------------
def make_fge_tsub() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    org = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    tea = R["teal"]
    nav = R["navy"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath display cabinet bracket feet
    c.rect(4, 44, 43, 45, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Tall Keyaki & Hinoki 3-Tier Koshirae Display Shelf Frame (x=4..43, y=3..45) ---
    # Bracket feet at bottom corners (x=5..9 and x=38..42, y=42..45)
    for fx in (5, 38):
        c.rect(fx, 42, fx + 4, 44, dwd[0])
        c.hline(fx + 1, fx + 3, 43, flw[2])

    # Outer cabinet frame & warm pale-kinari washi/hinoki back panel (x=5..42, y=4..42)
    c.rect(5, 4, 42, 42, dwd[0])
    # Recessed backboard behind open upper two display tiers (x=8..39, y=8..33)
    for y in range(8, 34):
        for x in range(8, 40):
            col = ced[2] if x < 25 else wod[3]
            if x % 8 == 0:
                col = wod[2]  # subtle vertical cedar back-plank joint
            c.px(x, y, col)

    # 3/4 Top Canopy Shelf Plank of Cabinet (x=4..43, y=3..7)
    c.rect(4, 3, 43, 7, dwd[0])
    c.px(4, 3, None)
    c.px(43, 3, None)
    c.rect(5, 4, 42, 6, cha[5])
    c.hline(5, 41, 4, cha[7])  # bright top-left top-plane edge
    c.hline(5, 42, 6, flw[3])
    c.hline(6, 41, 8, dwd[1])  # under-canopy cast shadow

    # Left & Right Vertical Keyaki Timber Posts (x=5..7 and x=40..42, y=7..42)
    for px0, lit in ((5, True), (40, False)):
        c.rect(px0, 7, px0 + 2, 42, dwd[0])
        c.vline(px0 + 1, 7, 41, cha[5] if lit else flw[2])
        if lit:
            c.vline(px0, 7, 41, dwd[0])
            c.px(px0 + 1, 8, cha[6])

    # --- Tier 1 Shelf (y=19..21) & 4 Ornate Tsuba Handguards on Slanted Easels (y=9..19) ---
    # 3/4 Middle Shelf Plank #1 (x=6..41, y=18..21)
    c.rect(6, 18, 41, 21, dwd[0])
    c.hline(7, 40, 19, cha[6])  # visible 3/4 shelf top surface
    c.hline(7, 40, 20, flw[3])  # shelf front edge
    c.hline(8, 39, 22, dwd[1])  # shadow cast onto Tier 2

    # Four Tsuba Display Easels along Tier 1:
    # (cx, main_col, hi_col, rim_col, shape)
    tsuba_specs = [
        (12, org[4], org[5], org[2], "round"),     # 1. Golden-brass sukashi openwork tsuba
        (20, ibu[3], cwh[5], kur[1], "mokko"),     # 2. Blackened iron mokko-gata tsuba w/ silver inlay
        (28, aka[5], aka[7], aka[2], "round"),     # 3. Patinated copper-red akagane tsuba
        (36, tea[3], tea[5], tea[1], "square"),    # 4. Verdigris-bronze squared katana tsuba
    ]
    for cx_t, c_main, c_hi, c_rim, shp in tsuba_specs:
        # Small darkwood easel stand feet at y=18..19
        c.px(cx_t - 2, 18, dwd[0])
        c.px(cx_t + 2, 18, dwd[0])
        c.hline(cx_t - 2, cx_t + 2, 19, cha[5])
        # Tsuba disc / plate (7x7 around (cx_t, 14))
        if shp == "square":
            c.rect(cx_t - 3, 11, cx_t + 3, 17, dwd[0])
            c.rect(cx_t - 2, 12, cx_t + 2, 16, c_main)
        else:
            c.ellipse(float(cx_t), 14.0, 3.4, 3.4, dwd[0])
            c.ellipse(float(cx_t), 14.0, 2.5, 2.5, c_main)
        # Top-left metallic gleam + central vertical nakago-ana tang slot!
        c.px(cx_t - 1, 12, c_hi)
        c.px(cx_t - 2, 13, c_hi)
        c.px(cx_t + 2, 15, c_rim)
        if shp == "mokko":
            c.px(cx_t + 1, 13, org[5])  # gold inlay dot on iron guard
        c.vline(cx_t, 13, 15, kur[0])   # iconic central blade tang slot!

    # --- Tier 2 Shelf (y=32..34): Wrapped Tsuka Hilts & Lacquered Saya Scabbards (y=23..32) ---
    # 3/4 Shelf Plank #2 (x=6..41, y=31..34)
    c.rect(6, 31, 41, 34, dwd[0])
    c.hline(7, 40, 32, cha[6])
    c.hline(7, 40, 33, flw[3])

    # Left half of Tier 2 (x=9..23): Two diamond-wrapped Tsuka (柄) katana hilts on pegs
    # Upper hilt: Indigo tsuka-ito diamond wrap over white rayskin (samegawa) + gold fuchi/kashira
    c.vline(11, 26, 31, dwd[1])
    c.vline(21, 26, 31, dwd[1])
    c.rect(9, 24, 23, 26, kur[0])
    for hx in range(10, 23):
        if hx in (10, 22):
            c.px(hx, 25, org[5])  # gold kashira pommel & fuchi collar
        else:
            c.px(hx, 25, whi[6] if hx % 2 == 0 else nav[3])  # crisp diamond rayskin wrap!
    # Lower hilt: Crimson silk tsuka-ito wrap over white rayskin
    c.rect(10, 28, 22, 30, kur[0])
    for hx in range(11, 22):
        if hx in (11, 21):
            c.px(hx, 29, org[4])
        else:
            c.px(hx, 29, whi[6] if hx % 2 == 1 else red[3])

    # Right half of Tier 2 (x=25..39): Paired Glossy Vermilion & Black-Urushi Saya Scabbards + Sageo cord
    c.vline(28, 26, 31, dwd[1])
    c.vline(36, 26, 31, dwd[1])
    # Upper scabbard: Vermilion-red urushi lacquer saya curving gently
    c.rect(25, 24, 39, 26, dwd[0])
    c.hline(26, 38, 25, red[4])
    c.hline(26, 31, 25, red[5])  # glossy lacquer highlight
    c.px(29, 25, org[5])         # golden kurigata cord knob
    c.vline(29, 26, 28, yel[4])  # dangling braided sageo cord
    # Lower scabbard: Glossy black roiro-urushi saya with gold koiguchi mouth
    c.rect(25, 28, 39, 30, kur[0])
    c.hline(26, 38, 29, kur[3])
    c.hline(27, 32, 29, stl[5])  # mirror black-lacquer sheen
    c.px(26, 29, org[5])

    # --- Tier 3 Base Cabinet (x=7..40, y=35..42): Three Fittings Drawers (Habaki / Menuki / Seppa) ---
    c.rect(7, 35, 40, 42, dwd[0])
    for dx0 in (8, 19, 30):
        c.rect(dx0, 36, dx0 + 9, 41, wod[2])
        c.hline(dx0, dx0 + 9, 36, cha[5])
        c.vline(dx0, 36, 41, cha[4])
        # Small white paper inventory label + black iron drop ring pull
        c.rect(dx0 + 1, 37, dx0 + 2, 38, kin[5])
        c.hline(dx0 + 4, dx0 + 6, 39, kur[0])
        c.px(dx0 + 5, 38, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-fge-shrn — 32x32px (2x2, Class A)
# 대장간 불신 모신 작은 시메나와 화덕 신단
# Small soot-warmed cypress forge kamidana shrine hung with braided shimenawa,
# white zigzag shide paper charms, sacred sake flasks, sakaki, and Fuigo mikan.
# ---------------------------------------------------------------------------
def make_fge_shrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    fol = R["foliage"]

    # Wall/drop shadow under heavy wooden kamidana corbel brackets
    c.hline(6, 25, 29, kur[1])
    c.px(7, 30, kur[0])
    c.px(24, 30, kur[0])

    # --- Soot-Warmed Hinoki Kamidana Shelf & Carved Corbel Brackets (x=2..29, y=19..29) ---
    # Two carved wooden wall/pillar brackets beneath shelf (x=6..9 and x=22..25, y=24..29)
    for bx, lit in ((6, True), (22, False)):
        c.rect(bx, 24, bx + 3, 29, dwd[0])
        c.rect(bx + 1, 25, bx + 2, 28, cha[5] if lit else wod[3])
        c.px(bx, 29, None)
        c.px(bx + 3, 29, None)

    # Rear wooden mounting backboard & side lattice clouds (x=4..27, y=5..20)
    c.rect(4, 6, 27, 20, dwd[0])
    c.rect(5, 7, 26, 19, wod[2])
    # Top soot-patinated lintel beam holding shimenawa rope (x=2..29, y=5..7)
    c.rect(2, 5, 29, 7, dwd[0])
    c.hline(3, 28, 6, cha[5])
    c.hline(3, 15, 6, cha[6])

    # --- Center Miniature Shinmei-Zukuri Hinoki Shrine House (宮形, x=9..22, y=2..19) ---
    # Crossed golden-cypress Chigi roof finials jutting above ridge (x=9..11 and x=20..22, y=2..5)
    c.line(9, 2, 11, 5, cha[7])
    c.px(8, 2, dwd[0])
    c.line(22, 2, 20, 5, cha[6])
    c.px(23, 2, dwd[0])
    # Sloped hinoki bark/plank gable roof (x=8..23, y=4..9) with horizontal katsuogi billets
    c.rect(8, 4, 23, 9, dwd[0])
    c.hline(10, 21, 4, yel[5])  # ridge beam + katsuogi billets
    c.px(12, 3, cha[7])
    c.px(15, 3, cha[7])
    c.px(19, 3, cha[6])
    c.hline(9, 22, 5, cha[7])
    c.hline(9, 22, 6, cha[6])
    c.hline(9, 22, 7, cha[5])
    c.hline(8, 23, 8, cha[6])   # projecting eave lip
    # Shrine sanctuary body & double lattice doors revealing sacred golden mirror (x=10..21, y=9..19)
    c.rect(10, 9, 21, 19, dwd[0])
    c.rect(11, 10, 20, 18, cha[5])
    c.vline(11, 10, 18, cha[6])
    # Open central sanctuary doorway with sacred circular brass mirror (神鏡 shinkyo)
    c.rect(14, 12, 17, 18, dwd[1])
    c.rect(15, 13, 16, 14, org[5])
    c.px(15, 13, yel[5])
    c.hline(13, 18, 18, cha[7])  # tiny sanctuary steps

    # --- Braided Golden-Straw Shimenawa Rope & 4 White Zigzag Shide Charms (x=3..28, y=7..14) ---
    # Thick twisted shimenawa rope sagging gently across top beam (y=7..9)
    for x in range(3, 29):
        sag = 1 if 8 <= x <= 23 else 0
        yy = 7 + sag
        c.px(x, yy, yel[4] if x % 2 == 0 else cha[6])
        if x % 3 == 1:
            c.px(x, yy - 1, yel[5])  # twisted braid crest
        c.px(x, yy + 1, dwd[1])

    # Four Crisp White Zigzag Folded Paper Shide (紙垂) hanging at x=6, 12, 19, 25
    for sx in (6, 12, 19, 25):
        sy = 9 if 8 <= sx <= 23 else 8
        c.px(sx, sy, whi[6])
        c.px(sx - 1, sy + 1, whi[6])
        c.px(sx, sy + 1, cwh[4])
        c.px(sx, sy + 2, whi[6])
        c.px(sx + 1, sy + 2, whi[5])
        c.px(sx + 1, sy + 3, whi[6])

    # --- 3/4 Hinoki Offering Shelf Plank & Front Raised Rail (x=2..29, y=19..24) ---
    c.rect(2, 19, 29, 24, dwd[0])
    c.px(2, 19, None)
    c.px(29, 19, None)
    c.rect(3, 20, 28, 22, cha[6])   # 3/4 planar hinoki shelf surface
    c.hline(3, 20, 20, cha[7])
    c.hline(3, 28, 23, cha[4])      # front vertical apron edge

    # --- Sacred Forge Offerings on the 3/4 Shelf (y=15..22) ---
    # Left & Right Green Sakaki Evergreen Vases (榊, x=4..6 and x=25..27)
    for vx in (5, 26):
        # Evergreen sakaki leaves
        c.px(vx, 15, fol[5])
        c.px(vx - 1, 16, fol[6])
        c.px(vx, 16, fol[4])
        c.px(vx + 1, 16, fol[3])
        c.px(vx, 17, fol[2])
        # Tall white porcelain sakaki vase
        c.vline(vx, 18, 21, whi[6])
        c.vline(vx + 1, 19, 21, cwh[3])

    # Pair of White Porcelain Sake Flasks (瓶子 Heishi, x=8..9 and x=22..23, y=17..21)
    for hx in (8, 22):
        c.px(hx, 17, kin[5])        # folded paper stopper
        c.rect(hx, 18, hx + 1, 21, whi[6])
        c.vline(hx + 1, 19, 21, cwh[3])

    # Fuigo-Matsuri Blacksmith Special Offering: Pair of Bright Orange Mikan Tangerines on white stand (x=11..13, y=19..21)
    c.hline(11, 13, 21, whi[5])
    c.px(11, 20, org[5])
    c.px(12, 19, org[5])
    c.px(13, 20, org[4])

    # Tiny Lit Brass Oil-Lamp / Candle Dish flickering warm firelight on right-center (x=18..20, y=18..21)
    c.hline(18, 20, 21, org[3])
    c.px(19, 20, org[4])
    c.px(19, 19, yel[5])  # bright sacred flame
    c.px(19, 18, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-fge-rack — 32x48px (2x3, Class A)
# 미완성 검신 꽂힌 철제 냉각 거치대
# Sturdy iron-and-oak vertical swordsmith cooling rack holding 4 newly forged
# unmounted bare steel katana and wakizashi blades (sunobe / toshin).
# ---------------------------------------------------------------------------
def make_fge_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]

    # Ground contact shadow beneath heavy oak-and-iron stand skids
    c.rect(3, 44, 28, 45, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Heavy Oak & Riveted Wrought-Iron Vertical Cooling Rack Frame (x=3..28, y=12..45) ---
    # Twin front-to-back splayed oak sled feet (x=3..8 and x=23..28, y=38..44)
    for fx, lit in ((3, True), (23, False)):
        c.rect(fx, 38, fx + 5, 44, dwd[0])
        c.hline(fx + 1, fx + 4, 39, cha[6] if lit else cha[5])  # 3/4 top face of foot skid
        c.rect(fx + 1, 40, fx + 4, 43, flw[3] if lit else wod[2])

    # Lower 3/4 Slotted Tang-Socket Oak Beam & Iron Base Plate (x=5..26, y=37..42)
    c.rect(5, 37, 26, 42, dwd[0])
    c.rect(6, 38, 25, 39, cha[5])   # 3/4 top deck where blade tangs slot in
    c.hline(6, 17, 38, cha[6])
    c.rect(6, 40, 25, 41, kur[2])   # bolted black-iron front reinforcement bar
    for rx in (8, 16, 23):
        c.px(rx, 40, stl[5])

    # Rear & Side Iron-Strapped Upright Posts rising to upper notched guide bar (x=5..7 and x=24..26, y=13..39)
    for ux, lit in ((5, True), (24, False)):
        c.rect(ux, 13, ux + 2, 39, kur[0])
        c.vline(ux + 1, 14, 38, ibu[4] if lit else kur[2])
        c.px(ux + 1, 13, stl[5] if lit else stl[3])
        # Mid-height iron brace collar at y=26
        c.hline(ux, ux + 2, 26, stl[4] if lit else kur[3])

    # Upper Forged-Iron Notched Blade-Guide Crossbar (x=5..26, y=14..17)
    c.rect(5, 14, 26, 17, kur[0])
    c.hline(6, 25, 15, ibu[4])  # 3/4 top edge of iron guide rail
    c.hline(6, 15, 15, stl[5])
    c.hline(6, 25, 16, kur[2])

    # Middle Iron Stabilizer Cross-Rod behind the blades (x=7..24, y=27..28)
    c.hline(7, 24, 27, kur[0])
    c.hline(7, 24, 28, kur[2])

    # --- Four Newly Forged Unmounted Bare Steel Katana & Wakizashi Blades (刀身 Toshin) ---
    # Each blade stands vertically with subtle 1px Japanese sori curvature, unfiled dark nakago
    # tang (with tiny mekugi-ana peg hole) slotted into the bottom block at y=34..39, and sharp kissaki tip!
    blades = [
        # (base_x, tip_y, mode)
        (10, 6, "forgescale"),   # 1. Dark hammered forge-scale sunobe blank
        (14, 3, "bright_kat"),   # 2. Full-length rough-ground gleaming katana blade
        (18, 4, "warm_quench"),  # 3. Freshly quenched katana with residual warm temper sheen
        (22, 11, "wakizashi"),   # 4. Companion shorter bare steel wakizashi blade
    ]

    for bx, tip_y, mode in blades:
        # Unpolished dark-iron Nakago (茎) tang seated into bottom slot (y=33..39)
        c.px(bx, 39, kur[0])  # tang socket notch on oak deck
        for ty in range(33, 39):
            c.px(bx - 1, ty, kur[0])
            c.px(bx, ty, kur[2] if mode != "warm_quench" else ibu[2])
        c.px(bx, 36, kur[0])  # tiny drilled mekugi-ana peg hole in tang!
        # Crisp machi (blade-shoulder notch) at y=32
        c.hline(bx - 1, bx + 1, 32, stl[4])

        # Long curved steel blade body rising from y=32 up to tip_y
        for by in range(tip_y, 33):
            # Subtle graceful 1px rightward curve toward upper third (classic uchigatana sori)
            sx = bx + (1 if by <= tip_y + 7 else 0)
            c.px(sx - 1, by, kur[0])  # dark spine (mune) silhouette
            if by == tip_y:
                # Pointed kissaki tip
                c.px(sx, by, whi[6] if mode != "forgescale" else ibu[5])
            elif mode == "forgescale":
                c.px(sx, by, ibu[4] if by % 3 != 0 else kur[3])
                c.px(sx + 1, by, kur[1])
            elif mode == "bright_kat":
                c.px(sx, by, whi[6] if by < 20 else cwh[5])
                c.px(sx + 1, by, stl[4])
            elif mode == "warm_quench":
                # Residual straw-amber temper reflection along quenched steel
                edge_col = org[4] if 16 <= by <= 26 and by % 2 == 0 else cwh[5]
                c.px(sx, by, whi[6] if by < 14 else edge_col)
                c.px(sx + 1, by, org[3] if 18 <= by <= 25 else ibu[4])
            else:  # wakizashi
                c.px(sx, by, whi[6] if by < 22 else cwh[5])
                c.px(sx + 1, by, ibu[4])

        # Iron guide-notch shadow clasp at y=15..16 where blade passes through upper rack bar
        sx_bar = bx + (1 if 15 <= tip_y + 7 else 0)
        c.px(sx_bar - 1, 15, kur[0])
        c.px(sx_bar + 1, 15, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-fge-ash — 48x32px (3x2, Class C, walkable decal)
# 대장간 바닥 다진 흙·숯가루 얼룩(바닥)
# Walkable packed dark earthen forge floor (tataki doma) dusted with fine
# pine-charcoal soot, iron hammer-scale flecks, and faint cooling cinders.
# ---------------------------------------------------------------------------
def make_fge_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ert = R["earth"]
    asp = R["asphalt"]
    pav = R["pavement"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    brk = R["brick"]
    org = R["orange"]

    # Organic irregular multi-lobed tataki earthen & charcoal-soot floor patch
    # (strict binary alpha, calm walkable contrast, feathered non-rectangular boundary)
    lobes = (
        (23.5, 16.0, 19.5, 11.2),
        (14.0, 15.0, 11.0, 8.8),
        (33.5, 17.0, 11.2, 8.5),
        (25.0, 12.0, 12.0, 7.2),
    )

    for y in range(2, 30):
        for x in range(2, 46):
            # Smooth union field across lobes + deterministic organic edge wobble
            best = 9.0
            for lx, ly, rx, ry in lobes:
                d = math.sqrt(((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2)
                if d < best:
                    best = d
            hval = ((x * 37 + y * 73 + (x ^ y) * 19) % 29) / 29.0
            wobble = (hval - 0.5) * 0.18
            r_eff = best + wobble

            if r_eff > 1.0:
                continue

            # Radial walkable value zoning: warm-dark packed tataki earth rim -> fine charcoal soot heart
            if r_eff > 0.80:
                # Outer packed doma earth margin
                col = soi[1] if hval < 0.55 else asp[1]
            elif r_eff > 0.56:
                # Charcoal-dusted beaten earth mid-ring
                if hval < 0.35:
                    col = asp[1]
                elif hval < 0.72:
                    col = pav[0]
                else:
                    col = soi[0]
            elif r_eff > 0.30:
                # Dense fine pine-charcoal soot zone around anvil/hearth footwork
                col = kur[1] if hval < 0.62 else asp[0]
            else:
                # Deepest swept charcoal-ash core (zero pure black; kuro[0] = #0c1420)
                col = kur[0] if hval < 0.58 else kur[1]

            c.px(x, y, col)

    # Subtle beaten-earth tataki hairline cracks & straw-sandal (waraji) tread scuffs
    for kx, ky in ((11, 13), (12, 13), (13, 14), (32, 19), (33, 20), (34, 20)):
        c.px(kx, ky, soi[2])
    # Two faint waraji sandal sole impressions in the soot dust
    c.rect(15, 18, 17, 19, asp[2])
    c.rect(29, 14, 31, 15, asp[2])

    # Scattered small pine-charcoal crumbs & dull grey iron hammer-scale flakes (kanahada)
    crumbs = [
        (13, 16, kur[0], kur[2]),
        (17, 11, kur[0], ibu[2]),   # grey hammer-scale flake
        (22, 20, kur[0], kur[2]),
        (27, 12, kur[0], stl[2]),   # hammer-scale flake
        (34, 16, kur[0], ibu[2]),
        (19, 22, asp[0], asp[2]),
        (8, 15, soi[0], soi[2]),
        (39, 18, soi[0], asp[2]),
    ]
    for cx_p, cy_p, c_lo, c_hi in crumbs:
        c.px(cx_p, cy_p, c_hi)
        c.px(cx_p + 1, cy_p, c_lo)

    # Organic feathered outer dust pebbles beyond main contour
    for ox, oy, ocol in (
        (4, 14, soi[1]), (5, 15, asp[1]),
        (43, 17, soi[1]), (42, 18, asp[1]),
        (19, 4, soi[1]), (28, 27, asp[1]), (29, 27, soi[1]),
    ):
        c.px(ox, oy, ocol)

    # Three calm, dying ember cinders nestled inside the dark soot core
    for ex, ey, warm in ((19, 15, True), (25, 16, False), (28, 18, True)):
        c.px(ex - 1, ey, brk[1])
        c.px(ex + 1, ey, soi[1])
        c.px(ex, ey, org[2] if warm else brk[3])
        if warm:
            c.px(ex, ey - 1, brk[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-fge-furn", 4, 3, "Class A", make_fge_furn),
    ("se-w01-fge-anvl", 2, 2, "Class A", make_fge_anvl),
    ("se-w01-fge-trou", 3, 2, "Class A", make_fge_trou),
    ("se-w01-fge-pol", 3, 2, "Class A", make_fge_pol),
    ("se-w01-fge-tama", 2, 2, "Class A", make_fge_tama),
    ("se-w01-fge-lace", 3, 2, "Class A", make_fge_lace),
    ("se-w01-fge-tsub", 3, 3, "Class A", make_fge_tsub),
    ("se-w01-fge-shrn", 2, 2, "Class A", make_fge_shrn),
    ("se-w01-fge-rack", 2, 3, "Class A", make_fge_rack),
    ("se-w01-fge-ash", 3, 2, "Class C (decal)", make_fge_ash),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b04 Katana Smithy, Tatara Forge & Armory (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
