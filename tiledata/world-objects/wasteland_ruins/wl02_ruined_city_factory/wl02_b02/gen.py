#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl02_b02.

World: wasteland_ruins / Wave: wl02_ruined_city_factory / Batch: wl02_b02
Title: 버려진 제철소·중공업 공장 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional sunlight)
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
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w02-fac-frn — 64x64px (4x4, Class A)
# 폐기된 용광로 셸 — Rusted industrial blast furnace casing with heavy riveted pipes.
# ---------------------------------------------------------------------------
def make_fac_frn() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    pav = R["pavement"]
    cha = R["cha"]
    brk = R["brick"]

    # Massive ground contact shadow
    c.ellipse(32.0, 58.5, 29.0, 4.2, ink[0])
    c.rect(5, 56, 58, 59, ink[0])

    # --- Heavy Concrete & Firebrick Hearth Pedestal Base (x=9..54, y=49..58) ---
    c.rect(9, 49, 54, 58, pav[0])
    c.rect(10, 49, 53, 52, con[3])  # 3/4 pedestal top ledge
    c.hline(10, 52, 49, con[4])
    c.hline(10, 53, 52, con[5])  # crisp front ledge lip
    c.rect(10, 53, 53, 57, pav[2])
    # Cracked refractory bricks & anchor bolts along pedestal
    for bx in range(13, 51, 6):
        c.rect(bx, 50, bx + 1, 51, stl[2])
        c.vline(bx + 2, 53, 57, pav[1])

    # --- Flanking Heavy Riveted Hot-Blast Bustle Pipes / Downcomers (Left x=5..15, Right x=48..58) ---
    # Left big vertical/elbow downcomer pipe (x=5..14, y=15..52)
    c.rect(5, 17, 13, 51, kur[0])
    c.rect(6, 18, 12, 50, ibu[3])
    c.vline(7, 18, 50, ibu[5])  # cylindrical highlight
    c.vline(11, 18, 50, cha[2])
    c.vline(12, 18, 50, ibu[1])
    # Top elbow feeding out of upper furnace stack (x=6..18, y=14..20)
    c.rect(6, 14, 18, 19, kur[0])
    c.rect(7, 15, 17, 18, cha[3])
    c.hline(7, 17, 15, cha[5])
    # Bolted pipe flange rings along left pipe
    for fy in (23, 33, 43):
        c.rect(4, fy, 14, fy + 2, kur[0])
        c.hline(5, 13, fy + 1, stl[4])
        c.px(6, fy + 1, stl[6])
        c.px(12, fy + 1, ibu[2])

    # Right heavy riveted pipe column with broken upper vent stub (x=49..58, y=11..52)
    c.rect(50, 12, 58, 51, kur[0])
    c.rect(51, 13, 57, 50, cha[3])
    c.vline(52, 13, 50, cha[4])
    c.vline(55, 13, 50, cha[2])
    c.vline(56, 13, 50, ibu[1])
    # 3/4 open broken pipe mouth at top-right (cx=54.0, cy=12.0)
    c.ellipse(54.0, 12.0, 4.2, 2.0, kur[0])
    c.ellipse(54.0, 12.0, 3.0, 1.2, kur[1])
    c.hline(51, 56, 13, cha[5])
    # Horizontal branch connecting right pipe into furnace bosh (x=45..51, y=26..31)
    c.rect(45, 26, 51, 31, kur[0])
    c.rect(46, 27, 50, 30, ibu[3])
    c.hline(46, 50, 27, ibu[5])
    for fy in (21, 35, 44):
        c.rect(49, fy, 59, fy + 2, kur[0])
        c.hline(50, 58, fy + 1, stl[3])

    # --- Central Tapered Blast Furnace Iron Casing (x=14..49, y=6..51) ---
    # Slightly wider bosh belly at y=28..42, tapering slightly toward top throat y=8
    for y in range(9, 51):
        if y < 28:
            hw = 14 + ((y - 9) * 3) // 19  # 14 -> 17
        else:
            hw = 17
        xl = 31 - hw
        xr = 32 + hw
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            # Cylindrical top-left lighting mixed with heavy rusted iron plates
            is_rust_plate = ((y // 8 + x // 9) % 3 == 1) or (y > 36 and rel > 0.55)
            if rel < 0.16:
                col = cha[4] if is_rust_plate else ibu[4]
            elif rel < 0.36:
                col = cha[5] if is_rust_plate else ibu[5]
            elif rel < 0.62:
                col = cha[3] if is_rust_plate else ibu[3]
            elif rel < 0.82:
                col = cha[2] if is_rust_plate else ibu[2]
            else:
                col = cha[1] if is_rust_plate else ibu[1]
            c.px(x, y, col)

    # Horizontal Riveted Steel Hoop Bands Encircling the Furnace Stack!
    for hy in (17, 25, 33, 41):
        hw = 14 + ((hy - 9) * 3) // 19 if hy < 28 else 17
        xl, xr = 31 - hw, 32 + hw
        c.hline(xl, xr, hy, kur[0])
        c.hline(xl + 1, xr - 1, hy + 1, stl[4])
        c.hline(xl + 1, xr - 1, hy + 2, ibu[1])
        for rx in range(xl + 2, xr - 1, 3):
            c.px(rx, hy + 1, stl[6] if rx < 32 else stl[3])

    # Vertical riveted plate seams & rust drip streaks
    for vx in (23, 32, 40):
        c.vline(vx, 13, 48, kur[1])
        c.vline(vx + 1, 13, 48, cha[2])

    # Wrap-around Horizontal Bustle-Pipe Ring Embracing Mid-Furnace (y=34..38, x=12..51)
    c.rect(12, 34, 51, 38, kur[0])
    c.hline(13, 50, 35, cha[5])
    c.hline(13, 50, 36, cha[3])
    c.hline(13, 50, 37, cha[1])
    # Tuyere feed nozzles dipping from bustle ring into hearth
    for tx in (18, 25, 38, 45):
        c.rect(tx, 38, tx + 2, 42, stl[2])
        c.px(tx, 39, stl[5])

    # --- Class A 3/4 Elliptical Charging Throat Collar at Top of Furnace (9px tall: y=4..12) ---
    c.ellipse(31.5, 8.5, 14.8, 4.4, kur[0])
    c.ellipse(31.5, 8.5, 13.6, 3.6, ibu[4])
    c.ellipse(31.0, 8.2, 12.2, 2.9, ibu[5])
    # Dark open furnace throat pit + inner refractory brick liner rim!
    c.ellipse(31.5, 8.6, 9.8, 2.3, brk[2])
    c.ellipse(31.5, 8.9, 8.4, 1.7, kur[0])
    c.hline(21, 41, 12, ibu[6])  # crisp front rim catchlight

    # --- Lower Arched Cast-Iron Tap-Hole / Firebox Door & Cold Slag Spout (x=25..38, y=41..56) ---
    c.rect(25, 42, 38, 51, kur[0])
    c.frame(26, 43, 37, 50, stl[3])
    # Exposed red-brown refractory firebrick lining & cold dark ash inside dead hearth!
    c.rect(27, 44, 36, 50, brk[1])
    c.rect(28, 45, 35, 50, kur[0])
    c.hline(28, 34, 49, ibu[2])  # cold grey ash pile inside hearth
    # Iron tap-spout trough jutting forward onto pedestal (x=28..35, y=50..57)
    c.rect(28, 50, 35, 56, kur[0])
    c.vline(29, 50, 55, stl[4])
    c.vline(34, 50, 55, stl[2])
    c.rect(30, 51, 33, 56, cha[1])  # solidified dark slag frozen in tap runner

    return c


# ---------------------------------------------------------------------------
# 2. wl-w02-fac-ldl — 48x48px (3x3, Class A)
# 슬래그 주물 국자 통 — Massive cast-iron foundry pouring ladle coated in cooled slag.
# ---------------------------------------------------------------------------
def make_fac_ldl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    con = R["concrete"]

    # Ground contact shadow
    c.ellipse(24.0, 43.0, 19.5, 3.6, ink[0])
    c.rect(7, 41, 40, 44, ink[0])

    # Heavy steel cradle stand blocks under ladle bottom (x=12..35, y=39..43)
    c.rect(12, 40, 18, 43, kur[0])
    c.hline(13, 17, 40, stl[4])
    c.rect(29, 40, 35, 43, kur[0])
    c.hline(30, 34, 40, stl[3])

    # --- Overhead Forged Steel Trunnion Bail Yoke & Crane Lifting Eye (x=6..41, y=3..29) ---
    # Top lifting ring shackle at apex (x=21..26, y=2..6)
    c.rect(21, 2, 26, 6, kur[0])
    c.frame(22, 3, 25, 6, stl[4])
    c.hline(22, 24, 3, stl[6])
    # Arching yoke crossbar (x=7..40, y=6..9) + vertical side arms dropping to trunnion pins at y=27
    c.rect(7, 6, 40, 9, kur[0])
    c.hline(8, 39, 7, stl[5])
    c.hline(8, 39, 8, stl[3])
    # Left yoke arm (x=6..9, y=8..28)
    c.rect(6, 8, 9, 28, kur[0])
    c.vline(7, 8, 27, stl[5])
    c.vline(8, 8, 27, stl[3])
    # Right yoke arm + Gearbox Handwheel Tilting Mechanism! (x=38..44, y=8..30)
    c.rect(38, 8, 41, 28, kur[0])
    c.vline(39, 8, 27, stl[4])
    c.vline(40, 8, 27, stl[2])
    # Side worm-gear tilting wheel on right trunnion (cx=42.5, cy=25.5)
    c.ellipse(42.5, 25.5, 2.5, 4.5, kur[0])
    c.ellipse(42.5, 25.5, 1.6, 3.5, cha[4])
    c.vline(42, 22, 28, cha[6])

    # --- Massive Tapered Cast-Iron Foundry Pouring Ladle Bucket (x=10..37, y=11..42) ---
    for y in range(14, 42):
        # Tapered bucket: rx=13 at top (y=14) down to rx=10 at flat base (y=41)
        hw = 13 - ((y - 14) * 3) // 28
        xl = 23 - hw
        xr = 24 + hw
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            is_slag_crust = (y < 22 and (x * 3 + y) % 4 != 0) or (x < 17 and y < 32)
            if rel < 0.20:
                col = con[3] if is_slag_crust else ibu[4]
            elif rel < 0.42:
                col = ibu[5] if not is_slag_crust else cha[4]
            elif rel < 0.68:
                col = ibu[3] if not is_slag_crust else cha[2]
            elif rel < 0.86:
                col = ibu[2]
            else:
                col = kur[1]
            c.px(x, y, col)
    c.hline(14, 33, 41, kur[0])

    # Heavy Riveted Trunnion Belly Band Around Mid-Ladle (y=24..28) + Side Trunnion Hubs
    c.rect(10, 24, 37, 28, kur[0])
    c.hline(11, 36, 25, stl[4])
    c.hline(11, 36, 26, cha[3])
    c.hline(11, 36, 27, ibu[1])
    for rx in range(13, 36, 4):
        c.px(rx, 25, stl[6])
    # Left & right trunnion axle bosses locking into yoke arms
    c.rect(8, 24, 11, 28, stl[3])
    c.px(9, 25, stl[6])
    c.rect(36, 24, 39, 28, stl[2])

    # --- Class A 10px-Tall 3/4 Elliptical Open Ladle Rim + Pouring Spout & Cooled Slag! ---
    # Outer thick cast-iron rim ellipse (cx=23.5, cy=14.0, rx=13.5, ry=4.8)
    c.ellipse(23.5, 14.0, 13.6, 4.8, kur[0])
    c.ellipse(23.5, 14.0, 12.5, 3.9, ibu[5])
    # Left V-shaped pouring lip spout jutting out at x=8..13, y=12..16!
    c.poly([(8, 14), (13, 11), (13, 17)], kur[0])
    c.poly([(9, 14), (13, 12), (13, 16)], ibu[5])
    c.line(9, 14, 13, 12, stl[6])

    # Interior Crucible Bowl Filled with Crusty Cooled Dark Glassy Slag!
    c.ellipse(23.8, 14.3, 10.8, 2.9, kur[1])
    c.ellipse(24.0, 14.6, 9.2, 2.1, kur[2])
    # Fractured grey-rust cooled slag crust ridges inside bowl
    c.hline(17, 28, 14, cha[3])
    c.hline(20, 30, 15, ibu[4])
    c.px(22, 13, con[4])
    c.px(26, 14, cha[5])
    # Crisp front ladle rim highlight
    c.hline(14, 33, 18, stl[6])

    # Frozen Cooled Slag Drips Solidified Down the Left Pouring Lip! (x=9..14, y=15..31)
    c.vline(10, 15, 25, ibu[3])
    c.vline(11, 16, 29, cha[3])
    c.vline(12, 16, 23, kur[2])
    c.px(11, 30, cha[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w02-fac-cnv — 64x32px (4x2, Class B)
# 멈춘 컨베이어 벨트 — Rusted steel roller conveyor belt draped with torn rubber.
# ---------------------------------------------------------------------------
def make_fac_cnv() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]

    # Ground contact shadow under conveyor stanchions & hanging torn rubber belt
    c.ellipse(32.0, 26.5, 29.5, 3.4, ink[0])
    c.rect(5, 25, 58, 27, ink[0])

    # Three Pairs of Bolted H-Frame Steel Stanchion Legs (back legs darker/higher, front legs brighter/lower!)
    for lx in (9, 31, 52):
        # Back leg peeking under deck (3/4 depth offset)
        c.rect(lx + 2, 18, lx + 3, 24, kur[1])
        # Front leg
        c.rect(lx, 18, lx + 2, 27, kur[0])
        c.vline(lx + 1, 18, 26, cha[3] if lx == 31 else stl[3])
        c.hline(lx - 1, lx + 3, 27, stl[2])  # bolted floor footpad

    # Slack lower return belt sagging under the frame between legs (y=19..22)
    for x in range(12, 52):
        sag = int(1.8 * math.sin((x - 12) / 40.0 * math.pi))
        c.px(x, 19 + sag, kur[2])
        c.px(x, 20 + sag, kur[0])

    # --- Main 3/4 Horizontal Conveyor Bed & Side Stringer Channels (x=3..60, y=6..19) ---
    c.rect(4, 6, 59, 18, kur[0])
    # End head & tail drum pulleys at x=3..7 and x=56..60
    for px0 in (3, 56):
        c.ellipse(px0 + 2.0, 12.5, 2.5, 5.5, kur[0])
        c.ellipse(px0 + 2.0, 12.5, 1.7, 4.5, stl[3])
        c.px(px0 + 2, 12, stl[6])  # pulley axle bolt

    # Back top rail of conveyor frame (y=6..7)
    c.hline(5, 58, 7, stl[5])

    # 1) 8px-Deep 3/4 Top Conveyor Deck (y=8..14, x=6..57):
    # Left & Mid (x=6..36): covered by dusty dark rubber belt; Right (x=37..57): belt TORN OFF exposing steel idler rollers!
    # First draw exposed parallel cylindrical steel rollers across entire bed
    for rx in range(7, 57, 3):
        c.vline(rx, 8, 14, stl[5])
        c.vline(rx + 1, 8, 14, stl[3])
        c.vline(rx + 2, 8, 14, kur[1])
        if rx % 6 == 1:
            c.px(rx, 10, cha[3])  # rusted roller spot

    # Overlay intact weathered black rubber conveyor belt on x=6..37 (with jagged diagonal tear at x=34..38!)
    for y in range(8, 15):
        tear_x = 34 + ((y - 8) * 3) // 6 + (y % 2)
        for x in range(6, tear_x + 1):
            if y == 8:
                col = kur[4]
            elif (x + y * 2) % 6 == 0:
                col = kur[3]  # rubber chevron cleating texture
            else:
                col = kur[2]
            c.px(x, y, col)
        c.px(tear_x, y, kur[4])  # frayed cord edge of torn rubber

    # Stray rusted scrap gear/ingot left stranded on the stalled belt (x=15..20, y=8..12)
    c.rect(15, 8, 20, 12, cha[1])
    c.rect(16, 8, 19, 10, cha[4])
    c.hline(16, 18, 8, cha[6])

    # 2) Front Vertical Channel-Iron Stringer Rail (y=15..18, x=5..58)
    c.hline(5, 58, 15, cha[5])  # crisp 1px front top lip of rusted side channel
    c.rect(5, 16, 58, 17, cha[3])
    for bx in range(8, 57, 4):
        c.px(bx, 16, stl[5])  # roller bearing bolts along side rail
        if bx % 8 == 0:
            c.px(bx + 1, 17, cha[2])
    c.hline(5, 58, 18, kur[0])

    # --- Torn Rubber Belt Tongue Draped Over the Front Rail & Pooling Onto Floor! (x=25..38, y=13..28) ---
    c.poly([(27, 13), (36, 13), (39, 27), (29, 28)], kur[0])
    c.poly([(28, 14), (35, 14), (38, 26), (30, 27)], kur[2])
    c.line(28, 14, 30, 27, kur[4])  # lit left fold of hanging rubber strip
    c.line(31, 15, 34, 26, kur[3])
    c.hline(30, 38, 27, kur[3])  # curled bottom rubber flap resting on ground

    return c


# ---------------------------------------------------------------------------
# 4. wl-w02-fac-prs — 48x48px (3x3, Class A)
# 유압 프레스 기계 프레임 — Heavy industrial stamping press with weathered hazard stripes.
# ---------------------------------------------------------------------------
def make_fac_prs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(24.0, 44.0, 20.5, 3.0, ink[0])
    c.rect(6, 42, 41, 45, ink[0])

    # --- 1) Class A Top Crown Header Box (6px deep 3/4 Top Plane: x=7..40, y=3..14) ---
    c.rect(7, 4, 40, 14, kur[0])
    c.rect(8, 5, 39, 9, ibu[4])
    c.hline(8, 38, 5, ibu[6])  # top-left steel crown highlight
    c.vline(8, 5, 9, ibu[5])
    # Central hydraulic cylinder cap protruding on top plane (x=19..28, y=2..8)
    c.rect(19, 2, 28, 8, kur[0])
    c.rect(20, 3, 27, 7, cha[3])
    c.hline(20, 26, 3, cha[5])
    # Twin steel hydraulic fluid lines snaking from cylinder across top crown
    c.hline(12, 19, 6, stl[5])
    c.hline(28, 35, 6, stl[2])
    # Crisp 1px front lip + 1px crease of upper crown
    c.hline(8, 39, 9, ibu[6])
    c.hline(8, 39, 10, kur[0])
    # Front vertical face of crown header (y=11..14) with nameplate & pressure gauge
    c.rect(8, 11, 39, 14, ibu[2])
    c.rect(22, 11, 25, 13, R["cream"][4])  # small hydraulic pressure dial
    c.px(23, 12, red[3])
    c.rect(11, 12, 16, 13, cha[4])  # rusted manufacturer plate

    # --- 2) Twin Heavy Vertical H-Frame Columns (Left x=7..13, Right x=34..40, y=14..43) ---
    for cx0, lit in ((7, True), (34, False)):
        c.rect(cx0, 14, cx0 + 6, 43, kur[0])
        c.rect(cx0 + 1, 15, cx0 + 5, 42, ibu[3] if lit else ibu[2])
        c.vline(cx0 + 1, 15, 42, ibu[5] if lit else ibu[3])
        c.vline(cx0 + 5, 15, 42, ibu[1])
        # Rust patches & bolted guide-rail gibs on inner edges
        c.rect(cx0 + 2, 27, cx0 + 4, 33, cha[2])
        for ry in range(17, 41, 5):
            c.px(cx0 + 3, ry, stl[5])

    # Dark interior throat between columns (x=14..33, y=15..32)
    # Chrome hydraulic piston ram shaft descending from crown (x=21..26, y=15..20)
    c.rect(21, 15, 26, 20, kur[0])
    c.vline(22, 15, 20, stl[6])  # bright chrome piston reflection!
    c.vline(23, 15, 20, stl[5])
    c.vline(24, 15, 20, stl[3])
    c.vline(25, 15, 20, stl[1])

    # --- 3) Heavy Stamping Ram Platen with Weathered Yellow/Black Hazard Stripes! (x=13..34, y=20..27) ---
    c.rect(13, 20, 34, 27, kur[0])
    c.hline(14, 33, 21, stl[5])  # 3/4 top shelf of ram block
    for y in range(22, 27):
        for x in range(14, 34):
            band = ((x + y) // 3) % 2
            if band == 0:
                col = cha[6] if x < 26 else cha[5]
                if (x * 5 + y) % 9 == 0:
                    col = cha[3]  # rust chip
            else:
                col = kur[2] if x < 26 else kur[1]
            c.px(x, y, col)

    # Open Stamping Die Gap (y=28..32): upper die shoe + crushed stamped metal part on lower die!
    c.rect(17, 28, 30, 29, stl[2])  # upper die tool
    c.rect(19, 30, 28, 31, cha[4])  # jammed rusted metal stamping piece

    # --- 4) Deep 3/4 Lower Bolster Anvil Table & Base (x=6..41, y=31..44) ---
    # 5px deep 3/4 Top Bolster Bed between & in front of columns (x=11..36, y=31..36)
    c.rect(11, 31, 36, 43, kur[0])
    c.rect(12, 32, 35, 35, stl[3])
    c.hline(12, 34, 32, stl[5])
    # T-slots cut across bolster bed top plane
    c.hline(14, 33, 34, kur[1])
    c.hline(12, 35, 36, stl[6])  # crisp 1px front bolster lip
    # Front base skirt with faded hazard stripe & rusted foot-pedal switch (y=37..43)
    c.rect(12, 37, 35, 42, ibu[2])
    c.rect(14, 38, 22, 41, cha[3])  # heavy rust patch
    # Guarded yellow/orange foot-pedal box jutting out at bottom-center (x=21..26, y=41..44)
    c.rect(21, 41, 26, 44, kur[0])
    c.rect(22, 41, 25, 43, cha[5])
    c.hline(22, 24, 41, cha[7])

    # Flanged floor anchor feet on left & right columns
    c.rect(5, 42, 13, 44, ibu[1])
    c.hline(6, 12, 42, stl[4])
    c.rect(34, 42, 42, 44, ibu[1])
    c.hline(35, 41, 42, stl[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w02-fac-col — 48x32px (3x2, Class C)
# 녹슨 철강 코일 더미 — Rolled heavy sheet-metal coils rusting on wooden skids.
# ---------------------------------------------------------------------------
def make_fac_col() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]

    # Ground contact shadow beneath timber skids & heavy coils
    c.ellipse(24.0, 27.2, 21.5, 3.2, ink[0])
    c.rect(4, 25, 43, 28, ink[0])

    # --- Heavy Timber Pallet Skids & Wedge Chocks (x=4..43, y=22..28) ---
    c.rect(4, 23, 43, 27, dwd[0])
    c.hline(5, 42, 23, flw[3])  # 3/4 top plank surface
    c.rect(5, 24, 42, 26, wod[2])
    # Three square timber runner blocks underneath (front ends visible)
    for sx in (6, 22, 38):
        c.rect(sx, 25, sx + 3, 28, dwd[0])
        c.rect(sx + 1, 25, sx + 2, 27, flw[2])
    # Triangular wooden chock blocks wedging the bottom coils
    c.poly([(6, 23), (10, 20), (10, 23)], flw[3])
    c.poly([(37, 23), (41, 23), (37, 20)], wod[3])

    def draw_steel_coil(cx_f: int, cy_f: int, r_out: int, depth: int, rusty_bias: int) -> None:
        """Draw a 3/4 rolled sheet-steel coil: barrel extending back-up-right + concentric wound front face."""
        # 1) Cylindrical top/side barrel extending back `depth` px along (-0, -depth_y) / 3/4 horizontal axis:
        # Actually keep strict orthographic 3/4 (vertical sides or horizontal cylinder axis!):
        # Axis runs front-to-back OR left-to-right! Wait: if axis runs front-to-back, front is circle and top barrel goes UP (`cy - depth`)!
        # That gives ZERO diagonal isometric side wall and 100% pure orthographic 3/4 cylinder depth!
        for dy in range(depth, 0, -1):
            by = cy_f - dy
            c.ellipse(cx_f, by, r_out + 0.4, r_out * 0.78 + 0.4, kur[0])
            for x in range(cx_f - r_out, cx_f + r_out + 1):
                rel = (x - (cx_f - r_out)) / max(1, 2 * r_out)
                # Top barrel surface shading + steel strapping band at middle depth
                is_band = dy == depth // 2 + 1
                is_rust = ((x + dy + rusty_bias) % 5 < 2)
                if is_band:
                    col = cha[5] if rel < 0.5 else cha[2]
                elif rel < 0.25:
                    col = cha[4] if is_rust else stl[5]
                elif rel < 0.58:
                    col = cha[5] if is_rust else stl[6]
                elif rel < 0.82:
                    col = cha[3] if is_rust else ibu[3]
                else:
                    col = ibu[1]
                # Draw upper arc of barrel slice
                y_arc = int(round(by - math.sqrt(max(0.0, 1.0 - ((x - cx_f) / max(1.0, r_out)) ** 2)) * (r_out * 0.75)))
                c.vline(x, y_arc, by, col)
                c.px(x, y_arc - 1, kur[0])

        # 2) Front Vertical Circular/Elliptical Wound Sheet-Metal Face (centered at cx_f, cy_f)
        ry_f = r_out * 0.82
        c.ellipse(cx_f, cy_f, r_out + 0.5, ry_f + 0.5, kur[0])
        for y in range(int(cy_f - ry_f - 1), int(cy_f + ry_f + 2)):
            for x in range(cx_f - r_out - 1, cx_f + r_out + 2):
                dx = (x - cx_f) / max(1.0, float(r_out))
                dy_n = (y - cy_f) / max(1.0, ry_f)
                dist = math.sqrt(dx * dx + dy_n * dy_n)
                if dist <= 1.0:
                    if dist < 0.34:
                        # Hollow dark inner mandrel eye (showing curved inner bottom highlight!)
                        col = ibu[2] if (dy_n > 0.15 and dx < 0.1) else kur[0]
                    else:
                        # Concentric spiral sheet-metal rings + orange rust oxidation patches
                        ring = int(dist * 7.5) % 2
                        rust = ((x * 3 + y * 5 + rusty_bias) % 7) < 3
                        upper_left = (dx + dy_n) < 0.0
                        if ring == 0:
                            col = (cha[4] if upper_left else cha[2]) if rust else (ibu[5] if upper_left else ibu[3])
                        else:
                            col = (cha[3] if upper_left else cha[1]) if rust else (ibu[3] if upper_left else ibu[1])
                    c.px(x, y, col)

    # Bottom-Left Heavy Coil (cx=14, cy=18, r=7, barrel depth=5px)
    draw_steel_coil(14, 18, 7, 5, 1)
    # Bottom-Right Heavy Coil (cx=33, cy=18, r=7, barrel depth=5px)
    draw_steel_coil(33, 18, 7, 5, 4)
    # Top-Center Stacked Third Coil Nesting Between Them (cx=23, cy=11, r=6, barrel depth=5px)
    draw_steel_coil(23, 11, 6, 5, 2)

    # Loose snapped sheet-metal tail uncoiling off right coil onto the wooden skid (x=38..45, y=21..25)
    c.poly([(38, 22), (45, 23), (44, 25), (37, 24)], cha[3])
    c.line(38, 22, 45, 23, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w02-fac-con — 48x32px (3x2, Class B)
# 죽은 공장 제어 콘솔 — Slanted industrial button console with cracked analog gauges.
# ---------------------------------------------------------------------------
def make_fac_con() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    crm = R["cream"]
    red = R["red"]
    mid = R["midori"]
    blu = R["blue"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(24.0, 27.5, 21.0, 2.8, ink[0])
    c.rect(5, 26, 42, 28, ink[0])

    # --- Main Heavy Sheet-Steel Factory Operator Console Body (x=6..41, y=3..27) ---
    c.rect(6, 3, 41, 27, kur[0])

    # 1) Upper Vertical Instrument Backplane Hood — 4px deep 3/4 Top Cap (y=3..7) + Gauge Face (y=8..13)
    c.rect(7, 4, 40, 7, ibu[4])
    c.hline(7, 39, 4, ibu[6])  # top-back edge highlight
    c.rect(29, 5, 36, 6, cha[3])  # rust patch on top hood
    # Dead rusted beacon lamp on top-left corner (x=9..12, y=1..4)
    c.rect(9, 1, 12, 4, kur[0])
    c.rect(10, 2, 11, 3, red[2])
    c.px(10, 2, red[4])
    c.hline(7, 40, 7, ibu[5])  # hood front lip

    # Recessed Analog Gauge Backplane (x=7..40, y=8..13)
    c.rect(7, 8, 40, 13, ibu[1])
    # Three Round White-Faced Analog Gauges (cracked glass & dead needles) at x=10..15, 19..24, 28..33
    for gx in (10, 19, 28):
        c.rect(gx, 9, gx + 5, 12, kur[0])
        c.rect(gx + 1, 9, gx + 4, 12, crm[4])
        c.px(gx + 2, 10, red[3])  # needle
        c.px(gx + 3, 11, kur[1])
    # Smashed dark glass on middle gauge
    c.px(21, 10, kur[0])
    c.px(22, 9, gls[5])
    # Vertical bar-graph / status lamps on right of backplane (x=35..39)
    c.px(36, 9, red[2])
    c.px(36, 11, cha[5])
    c.px(38, 9, mid[2])
    c.px(38, 11, kur[2])

    # 2) Class B Slanted/Horizontal 3/4 Operator Button Deck (6px deep: y=14..19, x=5..42 — juts forward!)
    c.rect(5, 13, 42, 20, kur[0])
    c.rect(6, 14, 41, 18, ibu[4])
    c.hline(6, 41, 14, ibu[5])
    c.vline(6, 14, 18, ibu[5])
    # Matrix of industrial pushbuttons, rotary switches, T-throttle lever & red Emergency Stop mushroom!
    for bx, bcol in ((9, mid[4]), (12, red[3]), (15, cha[6]), (18, mid[3]), (21, blu[3])):
        c.px(bx, 15, bcol)
        c.px(bx, 17, stl[2])
    # Heavy T-bar throttle lever at x=26..29
    c.rect(26, 16, 29, 18, kur[1])
    c.vline(27, 13, 17, stl[5])
    c.hline(26, 29, 13, kur[2])
    # Prominent Red Mushroom Emergency-Stop Button on Yellow Hazard Plate (x=34..38, y=15..18)
    c.rect(34, 15, 38, 18, cha[6])
    c.rect(35, 15, 37, 17, red[3])
    c.px(35, 15, red[5])
    # Crisp 1px front lip of operator desk + 1px under-lip shadow
    c.hline(6, 41, 19, ibu[6])
    c.hline(6, 41, 20, kur[0])

    # 3) Front Vertical Lower Cabinet Base (x=7..40, y=21..27)
    c.rect(7, 21, 40, 26, ibu[2])
    c.vline(7, 21, 26, ibu[4])
    # Left access door closed & rusted; Right access hatch hanging open spilling colored wires!
    c.frame(9, 21, 22, 26, kur[1])
    c.rect(11, 23, 17, 25, cha[3])  # rust patch
    for ly in (22, 24):
        c.hline(18, 21, ly, kur[0])
    # Open dark wiring compartment on right (x=25..37, y=21..26)
    c.rect(25, 21, 36, 26, kur[0])
    c.line(27, 22, 30, 27, cha[5])  # dangling yellow-amber wire
    c.line(31, 22, 34, 28, red[3])  # dangling red wire
    c.line(29, 22, 28, 27, blu[3])
    # Unlatched metal hatch cover leaning beside right end (x=37..42, y=22..27)
    c.poly([(37, 21), (42, 22), (41, 27), (36, 26)], ibu[3])
    c.line(37, 21, 42, 22, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w02-fac-blr — 64x48px (4x3, Class A)
# 녹슨 대형 보일러 탱크 — Horizontal riveted iron boiler tank with broken pressure pipes.
# ---------------------------------------------------------------------------
def make_fac_blr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    pav = R["pavement"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(32.0, 43.5, 29.5, 3.4, ink[0])
    c.rect(5, 41, 58, 44, ink[0])

    # --- Twin Concrete Saddle Piers Cradling the Boiler Tank (x=13..21 & x=42..50, y=35..44) ---
    for px0 in (13, 42):
        c.rect(px0, 35, px0 + 8, 44, pav[0])
        c.rect(px0 + 1, 36, px0 + 7, 43, con[2])
        c.vline(px0 + 1, 36, 43, con[4])
        c.hline(px0, px0 + 8, 43, pav[1])

    # --- Top Steam Dome & Snapped Cast-Iron Header Pipes (drawn above/into boiler spine: y=3..15) ---
    # Left broken steam riser pipe with rusted Red Valve Handwheel! (x=15..22, y=4..14)
    c.rect(17, 5, 20, 14, kur[0])
    c.vline(18, 6, 13, stl[4])
    c.vline(19, 6, 13, cha[3])
    # Jagged snapped pipe top at y=5
    c.px(17, 4, stl[5])
    c.px(20, 5, cha[4])
    # Red circular gate-valve wheel mounted on riser (x=13..17, y=7..11)
    c.ellipse(14.5, 9.0, 2.0, 2.5, kur[0])
    c.ellipse(14.5, 9.0, 1.3, 1.8, red[3])
    c.px(14, 8, red[4])

    # Central Riveted Steam Dome Turret (x=27..37, y=5..14) with 3/4 elliptical cap
    c.rect(27, 7, 37, 14, kur[0])
    c.rect(28, 7, 36, 13, ibu[3])
    c.vline(29, 7, 13, ibu[5])
    c.vline(35, 7, 13, cha[2])
    c.ellipse(32.0, 7.0, 5.2, 2.2, kur[0])
    c.ellipse(32.0, 7.0, 4.2, 1.5, ibu[5])
    # Broken pressure header pipe elbow jutting right from steam dome (x=37..47, y=6..10)
    c.rect(37, 6, 46, 9, kur[0])
    c.hline(37, 45, 7, stl[5])
    c.hline(37, 45, 8, cha[3])
    # Snapped dangling pipe end at x=46..48
    c.line(46, 8, 48, 11, cha[2])
    c.px(47, 8, stl[5])

    # --- Horizontal Cylindrical Riveted Iron Boiler Shell (x=6..57, y=13..38) ---
    # 25px diameter horizontal drum with unmistakable cylindrical 3/4 top highlight + rusted plates!
    for y in range(13, 39):
        t = (y - 25.5) / 12.5  # -1.0 at top spine (y=13) .. +1.0 at belly bottom (y=38)
        curve = int(round(3.2 * math.sqrt(max(0.0, 1.0 - t * t))))
        xl = 9 - curve
        xr = 54 + curve
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            # Heavy rust plates alternating with gunmetal iron plates
            plate_idx = (x // 12 + (1 if y > 26 else 0)) % 3
            is_rust = (plate_idx == 1) or ((x * 5 + y * 3) % 13 < 4 and y > 22)
            if y == 13:
                col = kur[0]
            elif t < -0.68:
                col = cha[4] if is_rust else ibu[4]  # far back curve
            elif t < -0.25:
                col = cha[6] if is_rust else ibu[6]  # broad 3/4 sun-lit top cylindrical plane!
            elif t < 0.15:
                col = cha[4] if is_rust else ibu[4]
            elif t < 0.55:
                col = cha[3] if is_rust else ibu[3]
            elif t < 0.82:
                col = cha[2] if is_rust else ibu[2]
            else:
                col = kur[1]
            c.px(x, y, col)
    c.hline(9, 54, 13, kur[0])
    c.hline(9, 54, 38, kur[0])

    # Circumferential Riveted Steel Seam Bands Every 11px Along Boiler Barrel!
    for sx in (18, 29, 40, 50):
        for y in range(14, 38):
            t = (y - 25.5) / 12.5
            c.px(sx, y, kur[1])
            c.px(sx + 1, y, stl[5] if t < 0.1 else stl[3])
            if y % 3 == 0:
                c.px(sx + 1, y, stl[6] if t < 0.0 else ibu[1])  # raised rivet head!

    # Left Domed End-Head in 3/4 View (cx=9.5, cy=25.5, rx=4.2, ry=12.2) with Bolted Manhole Hatch!
    c.ellipse(9.5, 25.5, 4.3, 12.3, kur[0])
    c.ellipse(9.5, 25.5, 3.4, 11.2, ibu[3])
    c.ellipse(9.2, 23.5, 2.2, 7.5, ibu[5])
    # Oval bolted firebox inspection manhole on left end-head
    c.ellipse(9.5, 26.5, 1.8, 4.2, kur[0])
    c.ellipse(9.5, 26.5, 1.0, 3.2, cha[3])

    # Cracked Glass Water-Level Sight Gauge & Blowdown Pipe on Front Face (x=22..26, y=21..41)
    c.rect(23, 21, 25, 31, kur[0])
    c.vline(24, 22, 30, R["glass"][4])
    c.px(24, 26, kur[0])  # crack break in sight tube
    # Broken front blowdown drain pipe dripping rust onto floor (x=33..36, y=35..43)
    c.rect(34, 35, 36, 43, kur[0])
    c.vline(35, 35, 42, cha[4])
    c.ellipse(35.0, 43.0, 3.0, 1.2, cha[1])  # rust puddle stain

    return c


# ---------------------------------------------------------------------------
# 8. wl-w02-fac-hop — 48x48px (3x3, Class A)
# 고철 호퍼 투입구 — Funnel-shaped steel ore hopper perched on bolted I-beam legs.
# ---------------------------------------------------------------------------
def make_fac_hop() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]

    # Ground contact shadow beneath 4 corner stanchions & spilled ore heap
    c.ellipse(24.0, 43.2, 19.5, 3.5, ink[0])

    # Recessed Back-Left & Back-Right Steel I-Beam Legs (higher & darker for unmistakable 3/4 depth!)
    for blx in (11, 34):
        c.rect(blx, 22, blx + 2, 39, kur[0])
        c.vline(blx + 1, 22, 38, ibu[1])
        c.hline(blx - 1, blx + 3, 39, kur[1])
    # Horizontal steel cross-bracing angle bars linking legs
    c.line(9, 34, 38, 34, ibu[1])
    c.line(9, 35, 38, 35, kur[0])

    # Spilled Pile of Rusted Scrap Ore & Slag Chunks Directly Under Hopper Chute (x=17..30, y=39..44)
    c.ellipse(23.5, 42.2, 7.0, 2.3, kur[0])
    c.ellipse(23.5, 41.8, 5.8, 1.8, cha[2])
    for ox, oy, ocol in ((20, 41, cha[4]), (23, 40, ibu[4]), (25, 41, cha[5]), (27, 42, stl[3])):
        c.rect(ox, oy, ox + 1, oy + 1, ocol)

    # --- 1) Class A 3/4 Rectangular Open Top Hopper Mouth & Ore Fill (8px deep: x=6..41, y=4..12) ---
    c.rect(6, 4, 41, 13, kur[0])
    # Wide flanged steel rim frame around open top bin
    c.rect(7, 5, 40, 11, stl[4])
    c.hline(7, 39, 5, stl[6])  # bright top-back lip
    c.vline(7, 5, 11, stl[5])
    # Deep open interior hopper cavity (x=9..38, y=6..10) filled with jagged scrap ore & slag!
    c.rect(9, 6, 38, 10, kur[0])
    c.hline(9, 38, 6, ibu[2])  # inner back hopper wall visible above ore!
    # Heaped chunks of rusted iron ore & scrap inside open top bin
    ore_blobs = [
        (12, 8, 3, cha[3]), (17, 7, 4, ibu[3]), (22, 7, 4, cha[4]),
        (27, 8, 4, kur[2]), (32, 7, 3, cha[3]), (35, 9, 2, stl[3]),
    ]
    for ox, oy, ow, ocol in ore_blobs:
        c.rect(ox, oy, ox + ow, 10, ocol)
        c.px(ox + 1, oy, cha[5] if ocol != ibu[3] else stl[5])
    # Crisp 1px front flanged hopper rim highlight + 1px under-rim shadow
    c.hline(7, 40, 11, stl[6])
    c.hline(6, 41, 12, kur[0])

    # --- 2) Upper Vertical Steel Bin Collar (x=7..40, y=13..19) ---
    c.rect(7, 13, 40, 19, kur[0])
    c.rect(8, 13, 39, 18, ibu[3])
    c.vline(8, 13, 18, ibu[5])
    c.rect(27, 14, 36, 18, cha[3])  # rust patch on upper right bin
    # Riveted stiffener ribs along vertical bin wall
    for rx in range(11, 38, 5):
        c.px(rx, 14, stl[5])
        c.px(rx, 17, stl[2])
    c.hline(7, 40, 19, ibu[5])  # seam flange between vertical bin & pyramid funnel

    # --- 3) Inverted Pyramidal Steel Funnel Chute (y=20..34, tapering x=8..39 -> x=19..28) ---
    for y in range(20, 35):
        inset = ((y - 20) * 11) // 14  # 0 -> 11
        xl = 8 + inset
        xr = 39 - inset
        c.px(xl, y, kur[0])
        c.px(xr, y, kur[0])
        for x in range(xl + 1, xr):
            rel = (x - xl) / max(1, xr - xl)
            # Three visible facets on front of square funnel (left bevel, wide center face, right bevel)
            is_rust = ((x * 3 + y * 5) % 11) < 4
            if rel < 0.22:
                col = cha[4] if is_rust else ibu[4]
            elif rel < 0.78:
                col = cha[3] if is_rust else ibu[3]
            else:
                col = cha[1] if is_rust else ibu[1]
            c.px(x, y, col)
        # Diagonal welded corner seam lines with rivets
        lx_seam = xl + max(1, (xr - xl) // 5)
        rx_seam = xr - max(1, (xr - xl) // 5)
        if y % 2 == 0 and lx_seam < rx_seam:
            c.px(lx_seam, y, stl[5])
            c.px(rx_seam, y, kur[1])

    # Bottom Discharge Slide-Gate Spout & Hand Lever (x=19..31, y=34..38)
    c.rect(19, 34, 28, 38, kur[0])
    c.rect(20, 35, 27, 37, stl[2])
    c.hline(20, 27, 35, stl[4])
    c.hline(28, 32, 36, cha[5])  # manual discharge slide lever handle

    # --- 4) Foreground Front-Left & Front-Right Bolted Steel I-Beam Legs (x=7..10 & x=37..40, y=19..44) ---
    for flx, lit in ((7, True), (37, False)):
        c.rect(flx, 19, flx + 3, 44, kur[0])
        c.vline(flx + 1, 20, 43, stl[5] if lit else stl[3])
        c.vline(flx + 2, 20, 43, cha[3] if not lit else stl[3])
        # Gusset bracket plate at top of leg (y=20..24)
        if lit:
            c.poly([(10, 20), (13, 20), (10, 25)], stl[4])
        else:
            c.poly([(34, 20), (37, 20), (37, 25)], ibu[2])
        # Bolted floor baseplate
        c.rect(flx - 1, 43, flx + 4, 44, stl[2])
        c.hline(flx, flx + 3, 43, stl[4])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w02-fac-crn — 32x32px (2x2, Class C)
# 추락한 크레인 갈고리 — Oversized yellow-and-rust crane pulley block and steel hook.
# ---------------------------------------------------------------------------
def make_fac_crn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]

    # Ground contact shadow beneath fallen pulley block, giant forged hook, and wire rope
    c.ellipse(16.5, 25.5, 13.5, 4.2, ink[0])

    # --- 1) Snapped Braided Steel Wire Cables Coiled Behind Pulley Block (x=3..18, y=3..14) ---
    cable_pts = [
        ((3, 12), (7, 6)),
        ((7, 6), (13, 4)),
        ((10, 8), (17, 4)),
        ((17, 4), (22, 6)),
    ]
    for (x0, y0), (x1, y1) in cable_pts:
        c.line(x0, y0 + 1, x1, y1 + 1, kur[0])
        c.line(x0, y0, x1, y1, stl[4])
    # Frayed snapped wire strands splaying at x=22..25, y=5..7
    c.px(23, 5, stl[5])
    c.px(24, 6, cha[4])
    c.px(23, 7, stl[3])

    # --- 2) Heavy Multi-Sheave Crane Pulley Block Housing (x=4..20, y=7..23) ---
    c.rect(4, 7, 20, 23, kur[0])

    # 5px deep 3/4 Top Sheave Housing Cap (y=7..11, x=5..19) showing twin grooved cable pulley wheels!
    c.rect(5, 8, 19, 11, ibu[4])
    c.hline(5, 18, 8, stl[5])
    # Twin dark sheave slots with steel pulley rims peeking inside
    c.rect(7, 8, 10, 10, kur[0])
    c.hline(8, 9, 9, stl[4])
    c.rect(14, 8, 17, 10, kur[0])
    c.hline(15, 16, 9, stl[4])
    c.hline(5, 19, 11, cha[6])  # crisp 1px front lip

    # Front Cheek Plate Painted in Weathered Yellow-and-Black Hazard Chevrons & Rust! (x=5..19, y=12..22)
    for y in range(12, 23):
        for x in range(5, 20):
            band = ((x - y) // 3) % 2
            is_rust = (x > 14 and y > 17) or ((x * 5 + y) % 11 == 0)
            if is_rust:
                col = cha[3] if y < 18 else cha[2]
            elif band == 0:
                col = cha[6] if x < 14 else cha[5]
            else:
                col = kur[2] if x < 14 else kur[1]
            c.px(x, y, col)
    # Massive central sheave axle nut & corner bolts on cheek plate
    c.rect(11, 15, 13, 17, stl[2])
    c.px(12, 16, stl[6])
    for bx, by in ((6, 13), (18, 13), (6, 21), (18, 21)):
        c.px(bx, by, stl[5])

    # Swivel Trunnion Collar Linking Block to Hook Shank (x=13..18, y=21..24)
    c.rect(13, 21, 18, 24, kur[0])
    c.rect(14, 22, 17, 23, stl[4])

    # --- 3) Oversized Forged Curved Steel Crane Hook Lying Forward-Right (x=15..29, y=17..28) ---
    # Thick forged C-shaped industrial hook body with specular top bevel & safety latch!
    c.poly([(16, 22), (22, 24), (27, 22), (28, 18), (29, 22), (26, 27), (19, 28), (15, 25)], kur[0])
    c.poly([(17, 23), (22, 25), (26, 23), (28, 20), (28, 22), (25, 26), (19, 27), (16, 24)], ibu[3])
    # Bright forged steel spine highlight along upper-inner curve & hook point
    c.line(17, 23, 22, 25, stl[5])
    c.line(23, 25, 26, 23, stl[5])
    c.px(27, 19, stl[6])  # sharp upturned hook point
    c.px(28, 20, stl[5])
    # Thin spring safety latch bar spanning hook throat
    c.line(18, 22, 26, 19, cha[4])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w02-fac-plt — 48x32px (3x2, Class D, decal=true)
# 기름 낀 공장 철판 — Oily riveted steel factory floor plate decal.
# ---------------------------------------------------------------------------
def make_fac_plt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    ibu = R["ibushi"]
    cha = R["cha"]

    # Chamfered & Slightly Corroded Heavy Steel Floor Deck Plate (x=3..44, y=4..27)
    # Notched industrial corners + rusted missing bite at bottom-left so it's organic, not a raw box!
    for y in range(4, 28):
        chamfer = max(0, 7 - y) + max(0, y - 24)
        xl = 3 + chamfer
        xr = 44 - chamfer
        # Corroded jagged notch on bottom-left edge (y=21..26)
        if 21 <= y <= 25:
            xl += 3 - abs(y - 23)
        for x in range(xl, xr + 1):
            # Subtle low-contrast 1px plate thickness bevel
            if y == 4 or x == xl:
                col = ibu[4]
            elif y == 27 or x == xr:
                col = asp[1]
            else:
                col = tar[3] if ((x // 4 + y // 4) % 2 == 0) else tar[2]
            c.px(x, y, col)

    # Welded Center Plate Seam Dividing Left & Right Deck Sheets at x=24
    c.vline(24, 5, 26, asp[1])
    c.vline(25, 5, 26, tar[4])

    # Calm Repeating 2px Diamond-Plate Tread Emboss Pattern
    for ty in range(7, 25, 4):
        offset = 2 if ((ty // 4) % 2 == 1) else 0
        for tx in range(7 + offset, 41, 5):
            if tx in (23, 24, 25):
                continue
            if c.buf[ty, tx, 3] == 255:
                c.px(tx, ty, tar[5])
                c.px(tx + 1, ty + 1, asp[2])

    # Perimeter Rivet Heads Along Plate Edges & Seam
    for rx in range(7, 42, 6):
        if c.buf[6, rx, 3] == 255:
            c.px(rx, 6, ibu[4])
        if c.buf[25, rx, 3] == 255:
            c.px(rx, 25, tar[4])

    # Dark Glossy Motor-Oil & Rust Grease Spill Pooling Across Right-Center of Plate!
    c.ellipse(32.5, 16.5, 8.5, 5.2, asp[1])
    c.ellipse(33.0, 16.8, 6.2, 3.6, asp[0])
    c.ellipse(24.0, 19.5, 4.5, 2.5, asp[1])
    # Subtle oily sheen & oxidized rust rim along puddle edge
    c.hline(29, 33, 14, tar[4])
    c.px(27, 13, cha[2])
    c.px(28, 13, cha[3])
    c.px(38, 20, cha[2])
    c.px(9, 22, cha[2])
    c.px(10, 23, cha[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w02-fac-frn", 4, 4, "Class A", make_fac_frn),
    ("wl-w02-fac-ldl", 3, 3, "Class A", make_fac_ldl),
    ("wl-w02-fac-cnv", 4, 2, "Class B", make_fac_cnv),
    ("wl-w02-fac-prs", 3, 3, "Class A", make_fac_prs),
    ("wl-w02-fac-col", 3, 2, "Class C", make_fac_col),
    ("wl-w02-fac-con", 3, 2, "Class B", make_fac_con),
    ("wl-w02-fac-blr", 4, 3, "Class A", make_fac_blr),
    ("wl-w02-fac-hop", 3, 3, "Class A", make_fac_hop),
    ("wl-w02-fac-crn", 2, 2, "Class C", make_fac_crn),
    ("wl-w02-fac-plt", 3, 2, "Class D (decal)", make_fac_plt),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl02_ruined_city_factory - Batch wl02_b02 Abandoned Steel Foundry & Heavy Factory (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(66, 76, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 52, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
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
