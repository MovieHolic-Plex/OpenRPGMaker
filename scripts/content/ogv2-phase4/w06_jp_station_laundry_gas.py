#!/usr/bin/env python3
"""OGv2 Phase 4 Worker P4-06 — Japanese Suburban Station, Coin Laundry, Overhead-Hose Gas Stand & Parking/Rotary Set (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Japanese suburban railway, commercial, and parking/rotary assets
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
  1. jp-ogv2-bld-eki-local.png         (112x96, 7x6) — 지방 사철 지상 역사 (駅舎, えき, 개찰기·권매기)
  2. jp-ogv2-bld-coin-laundry.png      (64x80,  4x5) — 24시간 코인 세탁소 (コインランドリー, ランドリー)
  3. jp-ogv2-bld-gas-stand.png         (96x96,  6x6) — 도시형 현수식 주유소 (ガソリンスタンド, 懸垂式 노즐)
  4. jp-ogv2-tsukigime-sign-fence.png  (48x32,  3x2) — 월정 주차장 파이프 펜스·번호판·차막이 (月極 1·2·3)
  5. jp-ogv2-coin-parking-gate.png     (48x48,  3x3) — 코인 주차장 입구 세트 (空 램프 요금판·정산기·플랩판)
  6. jp-ogv2-ekimae-rotary-shelter.png (64x48,  4x3) — 역 앞 로터리 버스/택시 정류장 쉘터·버스정류장 표지
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        shadow: Color | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.p(x0 + dx, y0 + dy, fg)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path)


# ---------------------------------------------------------------------------
# Shared Architectural Texture Helpers
# ---------------------------------------------------------------------------
def fill_brick_base(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 11
) -> None:
    for y in range(y0, y1 + 1):
        ry = y - y0
        is_mortar_h = (ry % 3) == 2
        offset = 2 if ((ry // 3) % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if is_mortar_h or ((x - x0 + offset) % 5 == 4):
                cv.p(x, y, C("stone", 4 if ry == 0 else 3))
            else:
                n = _hnoise(x, y, seed) % 4
                idx = 4 if n == 0 else (3 if n < 3 else 2)
                if x >= x1 - 1:
                    idx = max(1, idx - 1)
                cv.p(x, y, C("brick", idx))
    cv.hline(x0, x1, y0, C("stone", 5))
    cv.hline(x0, x1, y1, C("brick", 0))


def fill_plaster_wall(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: str = "cream", seed: int = 23
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = _hnoise(x, y, seed) % 7
            idx = 5 if n < 3 else (4 if n < 6 else 3)
            if y <= y0 + 1:
                idx = max(2, idx - 2)
            elif x >= x1 - 2:
                idx = max(2, idx - 1)
            cv.p(x, y, C(ramp, idx))


def fill_glass_pane(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, dark: bool = False
) -> None:
    base_hi = 2 if dark else 3
    base_lo = 0 if dark else 1
    streak = C("glass", 4 if dark else 6)
    streak2 = C("glass", 3 if dark else 5)
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        idx = base_lo if t < 0.35 else (base_lo + 1 if t < 0.75 else base_hi)
        for x in range(x0, x1 + 1):
            c = C("glass", idx)
            d = (x - x0) + (y - y0)
            if d in (3, 4, 13, 14):
                c = streak
            elif d in (5, 15):
                c = streak2
            cv.p(x, y, c)


# ---------------------------------------------------------------------------
# 1. jp-ogv2-bld-eki-local.png (112x96, 7x6 tiles)
# Small Japanese local private-railway ground station (駅舎)
# ---------------------------------------------------------------------------
GLYPH_E = [
    "..#####..",
    ".........",
    ".#######.",
    ".....##..",
    "....##...",
    "..#####..",
    ".##...##.",
    ".#....###",
]
GLYPH_KI = [
    "....##...",
    ".#######.",
    "....##...",
    ".#######.",
    ".....##..",
    "..#...#..",
    ".##......",
    "..#####..",
]


def build_eki_local() -> Canvas:
    cv = Canvas(112, 96)

    # Ground contact shadow & station forecourt step
    cv.rect(7, 92, 108, 94, C("asphalt", 0))
    cv.rect(9, 94, 107, 95, C("pavement", 0))
    cv.rect(5, 89, 106, 92, C("concrete", 3))
    cv.hline(5, 106, 89, C("concrete", 5))
    cv.hline(5, 106, 92, C("concrete", 1))

    # Main station wall body (x=7..104, y=37..88)
    fill_plaster_wall(cv, 7, 37, 104, 75, ramp="cream", seed=31)
    cv.vline(7, 37, 88, C("stone", 1))
    cv.vline(104, 37, 88, C("stone", 0))
    # Right side subtle 3/4 depth return (x=102..104)
    cv.rect(102, 37, 103, 75, C("cream", 2))

    # Brick wainscot base on left & right wings
    fill_brick_base(cv, 8, 75, 39, 88, seed=41)
    fill_brick_base(cv, 72, 75, 103, 88, seed=43)

    # 3/4 Green-slate hipped metal standing-seam roof (y=4..36, x=3..108)
    ridge_y = 5
    eave_y = 34
    for y in range(ridge_y, eave_y + 1):
        t = (y - ridge_y) / max(1, eave_y - ridge_y)
        xl = int(round(20 - 17 * t))
        xr = int(round(91 + 17 * t))
        # Hip diagonal boundaries
        hip_l = int(round(20 - 4 * t))
        hip_r = int(round(91 + 4 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.p(x, y, C("midori", 0))
                continue
            if x < hip_l:
                # Sunlit left hip slope (top-left light)
                seam = ((x + y // 2) % 4) == 0
                idx = 6 if seam else (5 if (y % 5 != 0) else 4)
                cv.p(x, y, C("midori", idx))
            elif x > hip_r:
                # Shaded right hip slope
                seam = ((x - y // 2) % 4) == 0
                idx = 1 if seam else (2 if (y % 5 != 0) else 1)
                cv.p(x, y, C("midori", idx))
            else:
                # Main front green-slate standing-seam slope
                seam = ((x - 2) % 5) == 0
                seam_hi = ((x - 2) % 5) == 1
                course = (y % 6) == 0
                if seam:
                    idx = 2
                elif seam_hi:
                    idx = 5 if t < 0.7 else 4
                elif course:
                    idx = 3
                else:
                    idx = 4 if t < 0.55 else 3
                cv.p(x, y, C("midori", idx))

    # Metal ridge flashing & hip ribs
    cv.hline(19, 92, 4, C("ibushi", 2))
    cv.hline(20, 91, 5, C("ibushi", 6))
    cv.hline(20, 91, 6, C("midori", 6))
    cv.line(20, 5, 4, 34, C("midori", 6))
    cv.line(20, 6, 16, 34, C("ibushi", 5))
    cv.line(91, 6, 95, 34, C("midori", 2))
    cv.line(91, 5, 107, 34, C("midori", 0))

    # Left rooftop ventilation monitor / skylight (x=22..32, y=10..17)
    cv.box(22, 10, 32, 17, C("ibushi", 1), C("ibushi", 4))
    cv.hline(23, 31, 11, C("ibushi", 6))
    cv.rect(24, 13, 30, 15, C("glass", 4))
    cv.hline(24, 30, 13, C("glass", 6))
    cv.rect(33, 12, 34, 17, C("midori", 1))

    # Roof eave fascia & gutter (y=35..37)
    cv.hline(3, 108, 35, C("ibushi", 5))
    cv.hline(3, 108, 36, C("midori", 1))
    cv.hline(6, 105, 37, C("midori", 0))
    # Downspout on right wall
    cv.vline(100, 37, 88, C("ibushi", 4))
    cv.vline(101, 37, 88, C("ibushi", 2))
    for gy in (46, 58, 70, 82):
        cv.hline(99, 101, gy, C("ibushi", 1))

    # Central Gable Dormer with Analog Station Clock (x=37..74, y=9..37, centered on dx=3 x=55..56)
    cx = 55
    for dy in range(0, 17):
        y = 10 + dy
        hw = 2 + int(dy * 1.15)
        xl, xr = cx - hw, cx + 1 + hw
        # Outer dark bargeboard + green-slate gable trim + cream face
        cv.hline(xl - 2, xr + 2, y, C("midori", 1))
        cv.hline(xl - 1, xr + 1, y, C("ibushi", 6 if dy < 3 else 5))
        if hw >= 3:
            cv.hline(xl + 1, xr - 1, y, C("cream", 5 if dy < 10 else 4))
    # Lower gable wall connecting down to signband (y=27..37, x=37..74)
    cv.rect(37, 27, 74, 37, C("cream", 4))
    cv.vline(37, 26, 37, C("midori", 1))
    cv.vline(38, 26, 37, C("ibushi", 5))
    cv.vline(73, 26, 37, C("ibushi", 3))
    cv.vline(74, 26, 37, C("midori", 0))
    # Wooden decorative collar beam at top of gable
    cv.hline(51, 60, 15, C("wood", 3))

    # Round Station Clock (center 55..56, y=18..29, 12x12)
    for y in range(18, 30):
        for x in range(50, 62):
            dx = x - 55.5
            dy = y - 23.5
            d2 = dx * dx + dy * dy
            if d2 <= 34.0:
                if d2 >= 22.0:
                    cv.p(x, y, C("cha", 1 if dx + dy > 0 else 3))
                elif d2 >= 16.5:
                    cv.p(x, y, C("yellow", 3))
                else:
                    cv.p(x, y, C("white", 6 if dx + dy < 1 else 5))
    # Clock ticks & hands (10:10)
    for tx, ty in ((55, 20), (56, 20), (55, 27), (52, 23), (59, 23)):
        cv.p(tx, ty, C("kuro", 2))
    cv.line(55, 24, 53, 22, C("kuro", 0))
    cv.line(56, 24, 58, 21, C("kuro", 0))
    cv.p(55, 24, C("red", 3))

    # Station Nameplate Signband (`えき`) (x=34..77, y=36..49)
    cv.box(34, 36, 77, 49, C("navy", 0), C("white", 6))
    cv.hline(35, 76, 37, C("white", 4))
    # Classic Japanese private-railway green + blue stripe along bottom of nameplate
    cv.hline(35, 76, 47, C("midori", 4))
    cv.hline(35, 76, 48, C("blue", 3))
    # Decorative side railway chevrons (zero Latin text)
    cv.rect(37, 41, 40, 43, C("midori", 4))
    cv.rect(71, 41, 74, 43, C("midori", 4))
    # Crisp hiragana `えき` centered at x=45..65, y=38..45
    cv.bitmap(45, 38, GLYPH_E, C("navy", 0))
    cv.bitmap(56, 38, GLYPH_KI, C("navy", 0))

    # Cantilevered Entrance Marquee Canopy (x=10..101, y=50..54)
    cv.rect(10, 50, 101, 52, C("ibushi", 5))
    cv.hline(10, 101, 50, C("ibushi", 7))
    cv.hline(10, 101, 53, C("ibushi", 2))
    cv.hline(11, 100, 54, C("kuro", 1))
    # Warm fluorescent tube glow under canopy
    for lx in (18, 32, 48, 62, 78, 90):
        cv.hline(lx, lx + 6, 54, C("yellow", 5))

    # ---------------- LEFT WING (x=11..38): Fare-Ticket Vending Machines ----------------
    # Recessed vending machine bay
    cv.box(11, 55, 38, 87, C("stone", 1), C("pavement", 2))
    # Illuminated overhead Fare Map Board (`運賃表`, x=13..36, y=56..63)
    cv.box(13, 56, 36, 63, C("steel", 2), C("white", 6))
    cv.hline(14, 35, 57, C("midori", 4))
    # Colorful railway network diagram lines
    cv.line(15, 61, 34, 59, C("green", 3))
    cv.line(16, 59, 29, 62, C("orange", 4))
    cv.line(22, 58, 28, 62, C("blue", 4))
    for sx in (17, 22, 27, 32):
        cv.p(sx, 60, C("red", 4))

    # Two Ticket Vending Machines (x=13..23 and x=26..36, y=65..86)
    for mx, accent in ((13, "blue"), (26, "midori")):
        cv.box(mx, 65, mx + 10, 86, C("steel", 1), C("steel", 4))
        cv.hline(mx + 1, mx + 9, 66, C(accent, 4))
        cv.hline(mx + 1, mx + 9, 67, C(accent, 3))
        # Angled touch screen
        cv.box(mx + 2, 69, mx + 8, 75, C("steel", 2), C("glass", 5))
        cv.hline(mx + 3, mx + 7, 70, C("glass", 6))
        cv.p(mx + 3, 72, C("yellow", 4))
        cv.p(mx + 5, 72, C("orange", 4))
        cv.p(mx + 7, 72, C("green", 4))
        # Bill/coin slots & ticket mouth
        cv.p(mx + 8, 77, C("green", 4))
        cv.hline(mx + 3, mx + 6, 77, C("kuro", 1))
        cv.rect(mx + 2, 80, mx + 8, 82, C("steel", 1))
        cv.hline(mx + 3, mx + 7, 81, C("white", 5))
        cv.hline(mx + 1, mx + 9, 85, C("steel", 2))

    # ---------------- CENTRAL CONCOURSE (dx=3, x=40..71, y=55..92) ----------------
    # Structural piers framing concourse
    cv.rect(39, 55, 41, 89, C("stone", 4))
    cv.vline(39, 55, 89, C("stone", 2))
    cv.rect(70, 55, 72, 89, C("stone", 4))
    cv.vline(72, 55, 89, C("stone", 1))

    # Interior concourse floor tiles & rear platform glimpse
    for y in range(55, 90):
        for x in range(42, 70):
            if y < 63:
                # Deep concourse ceiling & rear platform silhouette
                cv.p(x, y, C("kuro", 1 if y < 59 else 2))
            else:
                checker = ((x // 4) + (y // 3)) % 2
                idx = 3 if y < 74 else (4 if checker == 0 else 3)
                cv.p(x, y, C("pavement", idx))

    # Overhead LED Departure Board (`発車標`, x=45..66, y=56..60)
    cv.box(45, 56, 66, 60, C("steel", 2), C("kuro", 0))
    for dx, col in ((47, "orange"), (48, "orange"), (51, "green"), (52, "green"), (55, "orange"), (56, "orange"), (58, "orange"), (61, "yellow"), (63, "yellow")):
        cv.p(dx, 58, C(col, 4))
    # Rear train window band glimpse behind gates (y=61..64)
    cv.hline(43, 68, 62, C("midori", 4))
    cv.hline(43, 68, 63, C("cream", 5))

    # 3 Stainless-Steel & Blue IC Turnstile Gate Pillars inside central concourse (dx=3 = x=48..63!)
    # Pillars at x=43..47, x=53..57, x=63..67 -> creating 2 gate lanes right across dx=3 (x=48..52 & x=58..62)!
    for gx in (43, 53, 63):
        # 3/4 sloped stainless top plane (y=68..73)
        cv.box(gx, 68, gx + 4, 73, C("steel", 2), C("steel", 5))
        cv.hline(gx + 1, gx + 3, 69, C("steel", 6))
        # Glowing Blue IC Card Reader Pad on angled front-top!
        cv.rect(gx + 1, 71, gx + 3, 72, C("blue", 4))
        cv.p(gx + 2, 71, C("glass", 6))
        # Front vertical gate chassis (y=74..83)
        cv.box(gx, 74, gx + 4, 83, C("steel", 1), C("steel", 4))
        cv.vline(gx + 1, 75, 82, C("steel", 5))
        cv.p(gx + 2, 75, C("green", 4))  # Green arrow indicator dot
        cv.hline(gx, gx + 4, 84, C("pavement", 0))

    # Blue/cyan translucent-look gate flaps protruding into lanes (x=48..52 and x=58..62)
    for lx in (48, 58):
        cv.rect(lx, 75, lx + 1, 80, C("blue", 4))
        cv.vline(lx + 1, 75, 80, C("blue", 5))
        cv.rect(lx + 3, 75, lx + 4, 80, C("blue", 4))
        cv.vline(lx + 3, 75, 80, C("blue", 5))

    # Yellow tactile braille paving blocks (`点字ブロック`) leading into dx=3 concourse!
    for y in range(84, 92):
        c = C("yellow", 4 if (y % 2 == 0) else 3)
        cv.hline(50, 51, y, c)
        cv.hline(59, 60, y, c)
    cv.hline(48, 62, 85, C("yellow", 4))

    # ---------------- RIGHT WING (x=74..101): Stationmaster Window & Info Board ----------------
    # Stationmaster / Kiosk Window (x=75..91, y=57..74)
    cv.box(75, 57, 91, 74, C("wood", 1), C("wood", 3))
    fill_glass_pane(cv, 77, 59, 83, 72, dark=False)
    fill_glass_pane(cv, 85, 59, 89, 72, dark=False)
    # Warm stationmaster room glow at bottom of window + wooden counter shelf
    cv.hline(77, 83, 71, C("yellow", 4))
    cv.hline(77, 83, 72, C("cream", 5))
    cv.rect(74, 74, 92, 75, C("stone", 5))

    # Station Timetable & Neighborhood Map Board (x=93..101, y=58..73)
    cv.box(93, 58, 101, 73, C("steel", 2), C("white", 5))
    cv.hline(94, 100, 59, C("blue", 3))
    for ty in range(61, 72, 2):
        cv.hline(95, 99, ty, C("steel", 3))
    cv.p(95, 62, C("red", 4))
    cv.p(98, 66, C("green", 4))

    # Classic Red Square Japanese Postbox Type-13 (`郵便ポスト`) in front of right wing (x=94..100, y=76..90)
    cv.rect(96, 86, 98, 90, C("steel", 2))
    cv.box(94, 76, 100, 86, C("red", 1), C("red", 3))
    cv.hline(95, 99, 77, C("red", 5))
    cv.hline(95, 97, 79, C("kuro", 0))  # Left mail slot
    cv.hline(98, 99, 79, C("kuro", 0))  # Right mail slot
    cv.hline(95, 99, 82, C("white", 6))  # White postal T-mark stripe

    # Left station planter box with green shrubs (x=11..24, y=86..91)
    cv.box(11, 87, 24, 91, C("stone", 2), C("stone", 4))
    for fx in range(12, 24):
        cv.p(fx, 86, C("foliage", 4 if (fx % 2 == 0) else 5))
        if fx % 3 == 1:
            cv.p(fx, 85, C("foliage", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. jp-ogv2-bld-coin-laundry.png (64x80, 4x5 tiles)
# 24-hour Japanese コインランドリー with sky-blue & yellow signband `ランドリー`
# ---------------------------------------------------------------------------
GLYPH_RA = [
    ".#####.",
    ".......",
    "#######",
    ".....##",
    "....##.",
    "...##..",
    "..##...",
    ".##....",
]
GLYPH_N = [
    ".##....",
    "..##...",
    "......#",
    ".....##",
    "....##.",
    "...##..",
    ".###...",
    ".##....",
]
GLYPH_DO = [
    ".#..#.#",
    ".#..#.#",
    ".#.....",
    ".###...",
    ".#..##.",
    ".#...#.",
    ".#.....",
    ".#.....",
]
GLYPH_RI = [
    ".#...#.",
    ".#...#.",
    ".#...#.",
    ".#...#.",
    ".#...#.",
    ".....#.",
    "....##.",
    "..###..",
]
GLYPH_CHOON = [
    ".......",
    ".......",
    ".......",
    "#######",
    "#######",
    ".......",
    ".......",
    ".......",
]
NUM_2_SM = [
    "###",
    "..#",
    "###",
    "#..",
    "###",
]
NUM_4_SM = [
    "#.#",
    "#.#",
    "###",
    "..#",
    "..#",
]


def build_coin_laundry() -> Canvas:
    cv = Canvas(64, 80)

    # Ground contact shadow & clean concrete apron
    cv.rect(5, 76, 61, 78, C("asphalt", 0))
    cv.rect(7, 78, 60, 79, C("pavement", 0))
    cv.rect(4, 73, 59, 76, C("concrete", 4))
    cv.hline(4, 59, 73, C("concrete", 5))
    cv.hline(4, 59, 76, C("concrete", 2))

    # ---------------- 3/4 Flat Roof Plane with Exhaust Vent (y=3..26, x=4..59) ----------------
    cv.box(4, 3, 59, 25, C("steel", 1), C("concrete", 3))
    # Sunlit top-left parapet coping (2px thick)
    cv.hline(5, 58, 4, C("coolwhite", 5))
    cv.vline(5, 4, 24, C("coolwhite", 4))
    cv.vline(58, 4, 24, C("coolwhite", 2))
    # Recessed waterproof membrane roof deck (x=7..56, y=6..22)
    for y in range(6, 23):
        for x in range(7, 57):
            seam = ((x - 7) % 10 == 0) or ((y - 6) % 6 == 0)
            n = _hnoise(x, y, 53) % 5
            idx = 2 if seam else (3 if n < 4 else 4)
            cv.p(x, y, C("concrete", idx))
    # Inner parapet north drop shadow
    cv.hline(7, 56, 6, C("concrete", 1))
    cv.vline(7, 6, 22, C("concrete", 1))
    # Front parapet steel cap (y=23..25)
    cv.hline(4, 59, 23, C("coolwhite", 5))
    cv.hline(4, 59, 24, C("coolwhite", 3))
    cv.hline(4, 59, 25, C("steel", 1))

    # Galvanized dryer exhaust vent unit + curved duct on roof (x=11..35, y=6..18)
    # Shadow under vent & duct
    cv.rect(13, 15, 25, 19, C("concrete", 0))
    cv.rect(25, 13, 35, 16, C("concrete", 0))
    # Main centrifugal exhaust housing (x=11..23, y=6..17)
    cv.box(11, 6, 23, 17, C("steel", 1), C("steel", 4))
    cv.rect(12, 7, 22, 11, C("steel", 5))
    cv.hline(12, 22, 7, C("steel", 6))
    # Front louver grille on exhaust box
    for ly in (13, 15):
        cv.hline(13, 21, ly, C("steel", 1))
        cv.hline(13, 21, ly + 1, C("steel", 3))
    # Horizontal galvanized exhaust duct running into roof curb (x=24..34, y=9..14)
    cv.rect(24, 9, 34, 14, C("steel", 4))
    cv.hline(24, 34, 9, C("steel", 6))
    cv.hline(24, 34, 14, C("steel", 1))
    cv.vline(28, 9, 14, C("steel", 2))
    cv.box(32, 10, 35, 15, C("steel", 1), C("steel", 3))

    # Secondary rooftop AC outdoor unit (x=42..53, y=8..18)
    cv.rect(44, 16, 55, 19, C("concrete", 0))
    cv.box(42, 8, 53, 17, C("steel", 1), C("coolwhite", 4))
    cv.hline(43, 52, 9, C("coolwhite", 5))
    # Fan grille
    cv.box(44, 11, 49, 16, C("kuro", 1), C("kuro", 0))
    cv.p(46, 13, C("steel", 4))
    cv.p(47, 14, C("steel", 3))
    cv.vline(51, 11, 15, C("steel", 2))

    # ---------------- Sky-Blue & Yellow Signband (`ランドリー`) (y=26..41, x=3..60) ----------------
    cv.box(3, 26, 60, 41, C("blue", 1), C("blue", 4))
    # Sunny yellow top & bottom trim bands
    cv.hline(4, 59, 27, C("yellow", 5))
    cv.hline(4, 59, 28, C("yellow", 4))
    cv.hline(4, 59, 39, C("yellow", 4))
    cv.hline(4, 59, 40, C("yellow", 3))
    # Crisp sky-blue gradient field (y=29..38)
    cv.rect(4, 29, 59, 32, C("blue", 5))
    cv.rect(4, 33, 59, 38, C("blue", 4))

    # Yellow `24` circular/rounded badge on left (x=5..15, y=30..37)
    cv.rect(6, 30, 14, 37, C("yellow", 4))
    cv.rect(5, 31, 15, 36, C("yellow", 5))
    cv.bitmap(6, 31, NUM_2_SM, C("navy", 0))
    cv.bitmap(11, 31, NUM_4_SM, C("navy", 0))

    # Katakana `ランドリー` (x=18..56, y=30..37) in pure crisp white with dark-blue shadow
    glyphs = [GLYPH_RA, GLYPH_N, GLYPH_DO, GLYPH_RI, GLYPH_CHOON]
    gx = 18
    for g in glyphs:
        cv.bitmap(gx, 30, g, C("white", 6), shadow=C("blue", 1))
        gx += 8

    # Under-signband warm canopy strip (y=42..43)
    cv.hline(4, 59, 42, C("blue", 0))
    cv.hline(6, 57, 43, C("yellow", 5))

    # ---------------- Front Siding Wall & Bright Glass Interior (y=43..73, x=4..59) ----------------
    for y in range(43, 73):
        c_idx = 4 if (y % 3 != 0) else 3
        cv.hline(4, 59, y, C("coolwhite", c_idx))
    cv.vline(4, 43, 73, C("steel", 1))
    cv.vline(59, 43, 73, C("steel", 0))
    cv.vline(58, 43, 73, C("coolwhite", 2))
    # Sky-blue & yellow lower kickplate tile band (y=70..73)
    cv.rect(5, 70, 44, 72, C("blue", 3))
    cv.hline(5, 44, 70, C("yellow", 4))

    # Wide Bright Glass Window (x=9..44, y=45..69, spanning dx=1..2 = x=16..47!)
    cv.box(9, 45, 44, 69, C("steel", 2), C("cream", 5))
    cv.box(10, 46, 43, 68, C("steel", 5), C("cream", 6))
    # Interior warm ceiling & clean tiled floor visible inside
    cv.rect(11, 47, 42, 50, C("yellow", 5))
    cv.rect(11, 64, 42, 67, C("tile", 5))

    # 3 Silver Front-Load Drum Washer-Dryers inside window (x=12..20, 22..30, 32..40, y=49..64)
    drum_accents = ("blue", "orange", "teal")
    for idx_m, (wx, acc) in enumerate(zip((12, 22, 32), drum_accents)):
        cv.box(wx, 49, wx + 8, 64, C("steel", 2), C("steel", 5))
        # Control header with colored stripe & coin slot
        cv.hline(wx + 1, wx + 7, 50, C(acc, 4))
        cv.p(wx + 2, 51, C("yellow", 4))
        cv.p(wx + 6, 51, C("kuro", 1))
        # Round chrome porthole drum door (7x7 centered at wx+4, y=53..59)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                px_x, px_y = wx + 4 + dx, 56 + dy
                if 5 <= d2 <= 10:
                    cv.p(px_x, px_y, C("steel", 1 if dx + dy > 1 else 6))
                elif d2 < 5:
                    # Tumbling laundry colors inside dark drum glass!
                    if dy >= 1:
                        cv.p(px_x, px_y, C("pink" if idx_m == 1 else "blue", 4))
                    elif dx + dy == -1:
                        cv.p(px_x, px_y, C("glass", 5))
                    else:
                        cv.p(px_x, px_y, C("glass", 1))
        # Lower kick panel
        cv.hline(wx + 1, wx + 7, 62, C("steel", 3))

    # Wooden Laundry Folding Table (`たたみ台`, x=16..39, y=61..67) in foreground of dx=1..2!
    # Tabletop in 3/4 view (y=61..64)
    cv.box(16, 61, 39, 64, C("wood", 2), C("cedar", 5))
    cv.hline(17, 38, 62, C("cedar", 6))
    cv.hline(17, 38, 64, C("cedar", 3))
    # Neat folded towel stack & laundry basket on folding table
    cv.rect(19, 59, 23, 61, C("white", 6))
    cv.hline(19, 23, 60, C("pink", 4))
    cv.box(31, 58, 36, 61, C("blue", 3), C("blue", 5))
    cv.hline(32, 35, 58, C("white", 6))
    # Tubular legs under table (y=65..67)
    for lx in (18, 37):
        cv.vline(lx, 65, 67, C("steel", 2))

    # Subtle diagonal glass reflection streaks & center mullion over window
    cv.vline(26, 46, 68, C("steel", 4))
    for rx, ry in ((13, 50), (14, 49), (15, 48), (35, 51), (36, 50), (37, 49)):
        cv.p(rx, ry, C("white", 6))

    # Right Sliding Automatic Glass Door (x=45..56, y=45..73)
    cv.box(45, 45, 56, 73, C("steel", 2), C("steel", 4))
    fill_glass_pane(cv, 47, 47, 54, 71, dark=False)
    # Automatic door top sensor box & horizontal safety decal band
    cv.rect(48, 45, 53, 46, C("kuro", 1))
    cv.hline(47, 54, 59, C("yellow", 4))
    cv.hline(47, 54, 60, C("blue", 4))
    cv.vline(54, 56, 62, C("steel", 5))  # Door handle bar
    # Blue welcome mat on doorstep
    cv.rect(46, 73, 55, 75, C("blue", 2))
    cv.hline(47, 54, 74, C("blue", 3))

    return cv


# ---------------------------------------------------------------------------
# 3. jp-ogv2-bld-gas-stand.png (96x96, 6x6 tiles)
# Urban Japanese ガソリンスタンド with iconic overhead hanging fuel hoses (懸垂式)
# ---------------------------------------------------------------------------
GLYPH_SE = [
    "..#...",
    "######",
    "..#..#",
    "..#.#.",
    "..#...",
    "..####",
]
GLYPH_RU = [
    ".#..#.",
    ".#..#.",
    ".#..#.",
    ".#..##",
    "#...#.",
    "....#.",
]
GLYPH_FU = [
    "######",
    ".....#",
    "....#.",
    "...##.",
    "..##..",
    ".#....",
]


def build_gas_stand() -> Canvas:
    cv = Canvas(96, 96)

    # ---------------- Tarmac Refueling Forecourt Bay (y=68..94, x=4..91) ----------------
    cv.rect(5, 92, 92, 94, C("asphalt", 0))
    for y in range(68, 93):
        for x in range(5, 91):
            n = _hnoise(x, y, 71) % 7
            idx = 1 if n == 0 else (2 if n < 5 else 3)
            if y < 73:
                idx = max(0, idx - 1)
            cv.p(x, y, C("tarmac", idx))
    cv.hline(5, 90, 92, C("asphalt", 0))
    cv.vline(5, 68, 92, C("asphalt", 0))
    cv.vline(90, 68, 92, C("asphalt", 0))

    # Crisp Japanese forecourt lane markings & stop lines framing central bay (dx=2..3 = x=32..63)
    cv.hline(26, 69, 77, C("white", 5))
    cv.hline(26, 69, 86, C("white", 5))
    # Dashed yellow guide lines & stop bar
    for x in range(28, 68, 6):
        cv.hline(x, x + 3, 81, C("yellow", 4))
    cv.vline(26, 77, 86, C("yellow", 4))
    cv.vline(69, 77, 86, C("white", 5))
    # Forecourt drainage grating across entrance (y=90..91)
    for x in range(14, 82):
        cv.p(x, 90, C("steel", 3 if x % 2 == 0 else 1))
        cv.p(x, 91, C("steel", 1))

    # ---------------- Rear Glass Service Office & Service Bay Wall (y=41..71, x=14..81) ----------------
    cv.box(14, 41, 81, 71, C("steel", 1), C("coolwhite", 4))
    cv.hline(15, 80, 42, C("orange", 4))
    cv.hline(15, 80, 43, C("coolwhite", 5))

    # Left service bay: stacked tire display rack (`タイヤラック`, x=16..26, y=48..70)
    cv.box(16, 48, 26, 70, C("steel", 2), C("kuro", 1))
    cv.hline(17, 25, 49, C("orange", 4))
    for ty in (52, 60):
        for tx in (18, 22):
            cv.rect(tx, ty, tx + 2, ty + 5, C("kuro", 2))
            cv.rect(tx + 1, ty + 1, tx + 1, ty + 4, C("steel", 5))
        cv.hline(17, 25, ty + 6, C("blue", 4))

    # Rear Glass Service Office (`サービスルーム`, dx=2..3, x=28..67, y=45..70)
    # Deep dark-navy glass (`glass[0..1]`) creates crisp contrast right behind the hanging hoses!
    cv.box(28, 45, 67, 70, C("steel", 2), C("glass", 0))
    for y in range(46, 70):
        for x in range(29, 67):
            c = C("glass", 0 if y < 61 else 1)
            if (x + y) in (84, 85, 112, 113) and y >= 62:
                c = C("glass", 3)
            cv.p(x, y, c)
    # Subtle interior service counter & warm room glow at lower part of office window (y=64..69)
    cv.rect(31, 65, 54, 69, C("orange", 3))
    cv.hline(31, 54, 65, C("cream", 5))
    # Sliding glass office door frame on right side of office (x=56..65, y=50..70)
    cv.box(56, 50, 65, 70, C("steel", 3), None)
    cv.vline(42, 46, 70, C("steel", 2))
    # Raised concrete island curb in front of office (y=70..72)
    cv.rect(14, 70, 81, 72, C("concrete", 4))
    cv.hline(14, 81, 70, C("concrete", 5))

    # Right service bay: Wall-mounted Self-Payment / Preset Kiosk (`給油設定・精算機`, x=69..79, y=48..70)
    cv.box(69, 48, 79, 70, C("steel", 1), C("coolwhite", 5))
    cv.rect(70, 49, 78, 51, C("orange", 4))
    cv.box(71, 53, 77, 59, C("steel", 2), C("glass", 5))
    cv.hline(72, 76, 54, C("glass", 6))
    cv.rect(71, 61, 74, 64, C("kuro", 1))
    cv.p(76, 62, C("green", 4))
    cv.p(76, 64, C("red", 4))
    cv.hline(70, 78, 67, C("orange", 3))

    # ---------------- Two Sturdy Side Canopy Columns (x=9..14 and x=81..86, y=35..84) ----------------
    for cx_col in (9, 81):
        cv.rect(cx_col, 35, cx_col + 5, 72, C("coolwhite", 4))
        cv.vline(cx_col, 35, 83, C("steel", 1))
        cv.vline(cx_col + 1, 35, 72, C("coolwhite", 5))
        cv.vline(cx_col + 5, 35, 83, C("steel", 0))
        # Safety orange lower column wrap & yellow/black bumper guard (y=72..83)
        cv.rect(cx_col + 1, 72, cx_col + 4, 80, C("orange", 4))
        cv.hline(cx_col + 1, cx_col + 4, 72, C("white", 6))
        for by in range(80, 84):
            cv.hline(cx_col, cx_col + 5, by, C("yellow", 4) if by % 2 == 0 else C("kuro", 1))
        cv.hline(cx_col - 1, cx_col + 6, 84, C("asphalt", 0))

    # ---------------- 3/4 Bright-Orange & White Canopy Roof + Underside Soffit (y=3..41) ----------------
    # 3/4 Perspective Canopy Roof Deck (y=3..24, x=5..90)
    for y in range(3, 25):
        t = (y - 3) / 21.0
        xl = int(round(9 - 4 * t))
        xr = int(round(86 + 4 * t))
        cv.hline(xl, xr, y, C("orange", 1))
        cv.hline(xl + 1, xr - 1, y, C("orange", 5 if y <= 4 else 4))
        if 5 <= y <= 22:
            # Recessed coolwhite structural roof deck inside orange coping rim
            for x in range(xl + 3, xr - 2):
                rib = ((x - 12) % 12) == 0
                c = C("coolwhite", 2 if rib else (4 if (y % 5 != 0) else 3))
                cv.p(x, y, c)
            cv.hline(xl + 3, xr - 3, 5, C("coolwhite", 1))

    # Iconic Bright-Orange & White Canopy Fascia (y=24..34, x=5..90)
    cv.box(5, 24, 90, 34, C("orange", 0), C("orange", 4))
    cv.hline(6, 89, 25, C("orange", 5))
    cv.rect(6, 26, 89, 28, C("orange", 4))
    # Crisp pure-white horizontal fascia stripe + lower red-orange trim
    cv.hline(6, 89, 29, C("white", 6))
    cv.hline(6, 89, 30, C("white", 5))
    cv.hline(6, 89, 31, C("orange", 3))
    cv.hline(6, 89, 32, C("red", 3))
    cv.hline(6, 89, 33, C("orange", 1))

    # Japanese Sunrise Flame Emblem (x=10..18, y=25..32) + Katakana `セルフ` (x=22..43, y=26..31)
    cv.box(10, 25, 18, 32, C("white", 6), C("white", 6))
    cv.rect(12, 27, 16, 30, C("orange", 4))
    cv.hline(13, 15, 26, C("red", 4))
    cv.p(14, 28, C("yellow", 5))
    for gi, g in enumerate((GLYPH_SE, GLYPH_RU, GLYPH_FU)):
        cv.bitmap(22 + gi * 8, 26, g, C("white", 6), shadow=C("orange", 1))

    # Canopy Ceiling Underside Soffit (y=35..41, x=8..87) with glowing recessed LED panels!
    cv.rect(8, 35, 87, 41, C("steel", 1))
    cv.hline(8, 87, 35, C("kuro", 0))
    cv.hline(15, 80, 41, C("steel", 2))
    for lx in (17, 33, 46, 59, 72):
        cv.rect(lx, 37, lx + 5, 39, C("white", 6))
        cv.hline(lx, lx + 5, 36, C("yellow", 5))

    # ---------------- ICONIC OVERHEAD HANGING FUEL HOSES (`懸垂式`, dx=2..3 = x=32..63!) ----------------
    # 3 ceiling-mounted overhead reel boxes + suspended hoses + Red / Yellow / Green fuel nozzles!
    # Positioned at x=34..40 (Red ハイオク), x=45..51 (Yellow レギュラー), x=56..62 (Green 軽油)
    nozzle_specs = [
        (34, "red"),     # High-octane (ハイオク)
        (45, "yellow"),  # Regular (レギュラー)
        (56, "green"),   # Diesel (軽油)
    ]
    for rx, n_ramp in nozzle_specs:
        # 1) Ceiling-mounted white & yellow-striped overhead reel box (y=38..45)
        cv.box(rx, 38, rx + 6, 45, C("kuro", 0), C("coolwhite", 5))
        cv.hline(rx + 1, rx + 5, 39, C("white", 6))
        # Yellow/black safety chevron stripe at bottom of reel box
        for sx in range(rx + 1, rx + 6):
            cv.p(sx, 43, C("yellow", 4) if (sx % 2 == 0) else C("kuro", 1))
        # Colored grade indicator badge on reel face
        cv.rect(rx + 2, 40, rx + 4, 42, C(n_ramp, 4))

        # 2) Hanging flexible black hose + top steel spring coil + tether cord (y=46..55)
        hx = rx + 3
        cv.vline(hx - 1, 46, 48, C("steel", 4))
        cv.vline(hx, 46, 48, C("steel", 2))
        # Graceful slight S-curve in hanging hose
        cv.vline(hx, 49, 52, C("kuro", 2))
        cv.vline(hx - 1, 49, 52, C("kuro", 0))
        cv.vline(hx - 1, 53, 55, C("kuro", 2))
        cv.vline(hx - 2, 53, 55, C("kuro", 0))
        # Thin retraction tether cord alongside hose
        cv.vline(hx + 2, 46, 54, C("steel", 3))

        # 3) Suspended Color-Coded Fuel Nozzle & Grip Guard (y=55..62) — outlined for max pop!
        nx = rx + 1
        # Outer dark contour around nozzle body so Red/Yellow/Green pops starkly!
        cv.rect(nx - 1, 55, nx + 5, 61, C("kuro", 0))
        # Vivid colored nozzle body + trigger guard + safety grip
        cv.rect(nx, 56, nx + 4, 59, C(n_ramp, 4))
        cv.hline(nx, nx + 3, 56, C(n_ramp, 5))
        cv.p(nx + 1, 59, C("kuro", 0))  # Trigger opening inside guard
        cv.p(nx + 2, 60, C(n_ramp, 3))
        # Angled chrome metal fuel spout pointing down-right (y=60..63)
        cv.p(nx + 4, 60, C("steel", 6))
        cv.p(nx + 5, 61, C("steel", 5))
        cv.p(nx + 5, 62, C("steel", 4))
        cv.p(nx + 6, 62, C("kuro", 0))

    # ---------------- Forecourt Standing Price Sign & Traffic Cone ----------------
    # Standing Japanese LED Fuel Price Sign on left (x=3..11, y=54..86)
    cv.box(3, 54, 11, 79, C("kuro", 0), C("orange", 4))
    cv.hline(4, 10, 55, C("white", 6))
    cv.hline(4, 10, 56, C("orange", 5))
    # 3 digital price rows (Red / Yellow / Green)
    for py_row, p_col in ((59, "red"), (65, "yellow"), (71, "green")):
        cv.rect(4, py_row, 10, py_row + 4, C("kuro", 0))
        cv.p(4, py_row + 1, C(p_col, 4))
        cv.p(4, py_row + 2, C(p_col, 4))
        # Glowing LED digits (`168`)
        cv.vline(6, py_row + 1, py_row + 3, C("orange", 5))
        cv.rect(8, py_row + 1, 9, py_row + 3, C("orange", 5))
        cv.p(8, py_row + 2, C("kuro", 0))
    cv.rect(5, 80, 9, 86, C("concrete", 4))

    # Red/Orange Japanese Traffic Cone (`カラーコーン`) on right forecourt (x=82..87, y=81..89)
    cv.rect(82, 88, 87, 89, C("red", 2))
    cv.hline(83, 86, 87, C("red", 3))
    cv.hline(83, 86, 85, C("white", 6))
    cv.hline(83, 86, 86, C("red", 4))
    cv.hline(84, 85, 83, C("white", 6))
    cv.hline(84, 85, 84, C("red", 4))
    cv.hline(84, 85, 81, C("red", 5))
    cv.hline(84, 85, 82, C("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. jp-ogv2-tsukigime-sign-fence.png (48x32, 3x2 tiles)
# Japanese 月極駐車場 low galvanized pipe fence + numbered plates (1, 2, 3) + 3 wheel-stoppers
# ---------------------------------------------------------------------------
PLATE_NUMS = [
    [
        "..##.",
        ".###.",
        "..##.",
        "..##.",
        "..##.",
        ".####",
    ],
    [
        ".###.",
        "#...#",
        "...#.",
        "..#..",
        ".#...",
        "#####",
    ],
    [
        "####.",
        "....#",
        ".###.",
        "....#",
        "#...#",
        ".###.",
    ],
]


def build_tsukigime_sign_fence() -> Canvas:
    cv = Canvas(48, 32)

    # Fence ground shadow band & concrete post footings (transparent surrounding ground for map versatility)
    cv.hline(3, 45, 20, C("asphalt", 0))
    post_xs = (3, 16, 30, 43)
    for px_x in post_xs:
        cv.rect(px_x - 1, 18, px_x + 3, 20, C("asphalt", 0))
        cv.box(px_x - 1, 17, px_x + 2, 19, C("concrete", 1), C("concrete", 4))
        cv.hline(px_x - 1, px_x + 1, 17, C("concrete", 5))

    # Horizontal Galvanized Steel Pipe Rails (`単管パイプ`, y=5..7 and y=13..15)
    for ry in (5, 13):
        cv.hline(2, 45, ry, C("steel", 6))
        cv.hline(2, 45, ry + 1, C("steel", 4))
        cv.hline(2, 45, ry + 2, C("steel", 1))
        # Iconic Japanese yellow plastic safety pipe end-caps (`単管キャップ`)!
        cv.rect(1, ry, 2, ry + 2, C("yellow", 4))
        cv.p(1, ry, C("yellow", 5))
        cv.rect(45, ry, 46, ry + 2, C("yellow", 4))
        cv.p(45, ry, C("yellow", 5))

    # Vertical Galvanized Steel Pipe Posts & Cross Clamps (`クランプ`)
    for px_x in post_xs:
        cv.vline(px_x, 2, 17, C("steel", 5))
        cv.vline(px_x + 1, 2, 17, C("steel", 2))
        cv.hline(px_x, px_x + 1, 2, C("yellow", 4))
        for ry in (5, 13):
            cv.rect(px_x - 1, ry, px_x + 2, ry + 2, C("steel", 3))
            cv.p(px_x, ry, C("steel", 6))

    # 3 White/Navy Numbered Parking Plates (`1`, `2`, `3`) mounted across bays (x=6..14, 19..27, 33..41)
    plate_xs = (6, 19, 33)
    for idx_p, (bx, glyph) in enumerate(zip(plate_xs, PLATE_NUMS)):
        # Drop shadow on rails
        cv.rect(bx + 1, 4, bx + 9, 15, C("steel", 0))
        # Navy outer border + pure white enamel plate
        cv.box(bx, 3, bx + 8, 14, C("navy", 1), C("white", 6))
        # Navy header band (`月極` motif stripe)
        cv.hline(bx + 1, bx + 7, 4, C("navy", 2))
        cv.p(bx + 2, 4, C("white", 5))
        cv.p(bx + 5, 4, C("white", 5))
        # Bold navy stall numeral (`1`, `2`, `3`)
        cv.bitmap(bx + 2, 6, glyph, C("navy", 0))

    # 3 Concrete Wheel-Stopper Blocks (`車止め / パーキングブロック`) in front (y=23..30)
    stopper_xs = (5, 19, 33)
    for sx in stopper_xs:
        # Ground contact shadow
        cv.rect(sx + 1, 28, sx + 10, 30, C("asphalt", 0))
        cv.hline(sx, sx + 9, 29, C("asphalt", 0))
        # 3/4 Beveled Precast Concrete Block (10x6: x=sx..sx+9, y=23..28)
        # Top chamfered plane (y=23..25)
        cv.hline(sx + 1, sx + 8, 23, C("concrete", 6))
        cv.rect(sx, 24, sx + 9, 25, C("concrete", 5))
        cv.p(sx, 24, C("concrete", 6))
        cv.p(sx + 9, 25, C("concrete", 3))
        # Anchor bolt recesses on top surface
        cv.p(sx + 2, 24, C("concrete", 2))
        cv.p(sx + 7, 24, C("concrete", 2))
        # Front vertical face (y=26..28) with yellow/orange reflector plates!
        cv.rect(sx, 26, sx + 9, 27, C("concrete", 3))
        cv.hline(sx, sx + 9, 28, C("concrete", 1))
        # Left & right reflective yellow/orange safety stickers (`反射板`)
        cv.rect(sx + 1, 26, sx + 2, 27, C("yellow", 4))
        cv.p(sx + 1, 26, C("yellow", 5))
        cv.rect(sx + 7, 26, sx + 8, 27, C("orange", 4))
        cv.p(sx + 7, 26, C("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-ogv2-coin-parking-gate.png (48x48, 3x3 tiles)
# Iconic Japanese yellow-and-charcoal コインパーキング entrance set:
# standing yellow tariff signboard + glowing green `空` lamp + payment machine under hood + ground lock-flap
# ---------------------------------------------------------------------------
KANJI_KUU = [
    "....#....",
    ".#######.",
    ".#.....#.",
    "..##.##..",
    ".#.....#.",
    "..#####..",
    "....#....",
    "....#....",
    ".#######.",
]


def build_coin_parking_gate() -> Canvas:
    cv = Canvas(48, 48)

    # ---------------- 1) Left: Yellow & Charcoal Standing Tariff Signboard (`満空灯付き料金看板`, x=2..20, y=2..42) ----------------
    # Concrete base pad & ground shadow
    cv.rect(3, 40, 21, 42, C("asphalt", 0))
    cv.box(2, 37, 19, 40, C("concrete", 1), C("concrete", 4))
    cv.hline(3, 18, 37, C("concrete", 5))
    # Twin charcoal steel legs (y=32..37)
    cv.rect(4, 32, 6, 37, C("kuro", 1))
    cv.vline(4, 32, 37, C("kuro", 3))
    cv.rect(14, 32, 16, 37, C("kuro", 1))
    cv.vline(14, 32, 37, C("kuro", 3))

    # Signboard 3/4 top cap & right depth side (x=2..19, y=2..32)
    cv.rect(18, 3, 19, 32, C("kuro", 0))
    cv.hline(3, 18, 2, C("kuro", 2))
    cv.box(2, 3, 18, 32, C("kuro", 0), C("yellow", 4))
    cv.hline(3, 17, 4, C("yellow", 5))

    # Top bright-yellow header (`24` numeral + Japanese kana strokes, zero English letters!)
    cv.rect(3, 5, 17, 10, C("yellow", 5))
    cv.bitmap(4, 5, NUM_2_SM, C("kuro", 0))
    cv.bitmap(8, 5, NUM_4_SM, C("kuro", 0))
    # Stylized Japanese yen/clock circle icon on header right (x=13..16, y=6..9)
    cv.box(13, 6, 16, 9, C("kuro", 1), C("orange", 4))
    cv.p(14, 7, C("white", 6))

    # Glowing Green `空` Availability Lamp (`満空表示灯`, x=4..16, y=11..21)
    cv.box(4, 11, 16, 21, C("kuro", 2), C("kuro", 0))
    # Subtle inner LED matrix glow + bright emerald-green `空` kanji!
    cv.rect(5, 12, 15, 20, C("green", 0))
    cv.bitmap(6, 12, KANJI_KUU, C("green", 5))
    # Highlight core pixels of `空`
    cv.p(10, 12, C("white", 6))
    cv.hline(8, 12, 17, C("green", 4))

    # Lower Tariff Rate Table (`最大料金` white & red/yellow blocks, x=4..16, y=23..30)
    cv.rect(4, 23, 16, 26, C("white", 6))
    cv.hline(5, 8, 24, C("red", 3))
    cv.hline(10, 15, 24, C("kuro", 1))
    cv.hline(5, 15, 25, C("red", 4))
    cv.rect(4, 27, 16, 30, C("white", 5))
    cv.hline(5, 9, 28, C("blue", 3))
    cv.hline(11, 15, 28, C("kuro", 1))
    cv.hline(5, 15, 29, C("orange", 3))

    # ---------------- 2) Rear Right: Payment Machine (`自動精算機`) under Tiny Hood (x=22..45, y=4..36) ----------------
    # Concrete equipment island pad
    cv.rect(24, 34, 46, 36, C("asphalt", 0))
    cv.box(23, 31, 44, 34, C("concrete", 1), C("concrete", 4))
    cv.hline(24, 43, 31, C("concrete", 5))

    # Protective Tiny Yellow & Charcoal Rain/Sun Hood (`ミニルーフ`, x=22..45, y=4..13)
    # 3/4 curved/sloped canopy hood
    cv.hline(24, 43, 4, C("kuro", 1))
    cv.rect(23, 5, 44, 8, C("yellow", 5))
    cv.rect(22, 8, 45, 10, C("yellow", 4))
    cv.hline(22, 45, 11, C("orange", 3))
    cv.hline(22, 45, 12, C("kuro", 0))
    # Hood side cheek plates & warm overhead kiosk light
    cv.vline(22, 7, 15, C("kuro", 1))
    cv.vline(45, 7, 15, C("kuro", 0))
    cv.hline(26, 41, 13, C("white", 6))

    # Yellow & Brushed-Silver Payment Machine Body (`精算機`, x=25..42, y=13..31)
    cv.box(25, 13, 41, 31, C("kuro", 1), C("steel", 5))
    # 3/4 right side bevel of machine (x=41..42)
    cv.rect(41, 13, 42, 31, C("yellow", 2))
    cv.vline(42, 13, 31, C("kuro", 0))
    # Yellow outer cabinet trim & lower door
    cv.hline(26, 40, 14, C("yellow", 4))
    cv.rect(26, 27, 40, 30, C("yellow", 4))
    cv.hline(26, 40, 27, C("yellow", 5))
    # Touch screen (left) + Number buttons + Bill/Coin slots (right)
    cv.box(27, 16, 33, 21, C("steel", 2), C("glass", 5))
    cv.hline(28, 32, 17, C("glass", 6))
    for ky in (22, 24):
        for kx in (28, 30, 32):
            cv.p(kx, ky, C("kuro", 1))
    # Coin/bill validator column
    cv.rect(35, 16, 39, 22, C("kuro", 1))
    cv.p(36, 17, C("green", 4))
    cv.hline(36, 38, 19, C("orange", 4))
    cv.p(38, 21, C("yellow", 5))
    # Receipt & coin return hopper
    cv.rect(28, 25, 38, 26, C("kuro", 0))

    # ---------------- 3) Foreground: Orange & Steel Ground Lock-Flap Plate (`フラップ板`, x=15..45, y=37..46) ----------------
    # Tarmac stall pad with yellow corner L-lines
    cv.rect(15, 38, 45, 46, C("tarmac", 1))
    cv.hline(16, 45, 46, C("asphalt", 0))
    cv.hline(15, 20, 38, C("yellow", 4))
    cv.vline(15, 38, 42, C("yellow", 4))
    cv.hline(40, 45, 38, C("yellow", 4))
    cv.vline(45, 38, 42, C("yellow", 4))

    # Heavy steel base frame & hydraulic hinge bar (`x=18..42, y=42..45`)
    cv.rect(18, 43, 42, 45, C("steel", 2))
    cv.hline(18, 42, 43, C("steel", 4))
    cv.rect(19, 44, 41, 45, C("kuro", 0))

    # Raised 3/4 Safety-Orange & Steel Lock-Flap Blade (`フラップ板`, x=21..39, y=38..43)
    cv.box(21, 38, 39, 43, C("kuro", 0), C("orange", 4))
    cv.hline(22, 38, 39, C("orange", 5))
    # Yellow/white reflective warning chevrons on raised flap
    for cx_f in (24, 29, 34):
        cv.p(cx_f, 40, C("yellow", 5))
        cv.p(cx_f + 1, 41, C("white", 6))
        cv.p(cx_f + 2, 40, C("yellow", 5))
    # Steel cylinder struts under raised flap
    cv.vline(25, 42, 44, C("steel", 5))
    cv.vline(35, 42, 44, C("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-ogv2-ekimae-rotary-shelter.png (64x48, 4x3 tiles)
# Japanese station-front rotary bus/taxi shelter — curved 3/4 polycarbonate & aluminum canopy,
# round blue-and-white bus-stop lollipop post (バス停標識) with timetable cylinder, and slatted bench.
# ---------------------------------------------------------------------------
def build_ekimae_rotary_shelter() -> Canvas:
    cv = Canvas(64, 48)

    # ---------------- Sidewalk Plinth & Ground Shadows (y=41..46) ----------------
    cv.rect(4, 44, 50, 46, C("asphalt", 0))
    cv.box(3, 40, 49, 44, C("pavement", 1), C("pavement", 3))
    cv.hline(4, 48, 40, C("pavement", 4))
    # Yellow tactile braille strip along front curb edge (`駅前ロータリー` signature!)
    for x in range(5, 48):
        cv.p(x, 43, C("yellow", 4 if (x % 3 != 0) else 3))

    # ---------------- Rear Tempered-Glass Windscreen & Route Map Board (x=5..47, y=19..41) ----------------
    # Dark-anodized aluminum frame posts at x=5..6, 19..20, 33..34, 46..47
    for px_s in (5, 19, 33, 46):
        cv.vline(px_s, 19, 41, C("steel", 3))
        cv.vline(px_s + 1, 19, 41, C("steel", 1))

    # Left Bay (x=7..18, y=21..38): Illuminated Rotary Bus Route & Timetable Case (`路線図`)
    cv.box(7, 21, 18, 38, C("steel", 2), C("white", 6))
    cv.rect(8, 22, 17, 24, C("blue", 3))
    cv.p(9, 23, C("white", 6))
    cv.p(11, 23, C("yellow", 4))
    # Colorful rotary loop & branching bus routes inside map board
    cv.box(9, 26, 13, 30, C("blue", 4), None)
    cv.line(11, 30, 15, 35, C("orange", 4))
    cv.line(9, 33, 16, 28, C("green", 3))
    cv.p(11, 28, C("red", 4))
    for ty in (32, 34, 36):
        cv.hline(9, 16, ty, C("steel", 4))

    # Center & Right Tempered-Glass Windscreen Bays (x=21..32 and x=35..45, y=21..38)
    fill_glass_pane(cv, 21, 21, 32, 38, dark=True)
    fill_glass_pane(cv, 35, 21, 45, 38, dark=True)
    # Horizontal stainless-steel safety bar across glass panels
    cv.hline(21, 32, 29, C("steel", 5))
    cv.hline(35, 45, 29, C("steel", 5))

    # ---------------- Curved 3/4 Polycarbonate & Aluminum Roof Canopy (x=2..50, y=3..20) ----------------
    # Barrel-arched top profile: slightly higher crown in center, curved front & rear ribs
    for x in range(2, 51):
        # Subtle arch curve across width + 3/4 depth curve
        edge_drop = 2 if (x in (2, 50)) else (1 if (x in (3, 4, 48, 49)) else 0)
        y_top = 3 + edge_drop
        y_bot = 17
        for y in range(y_top, y_bot + 1):
            if x in (2, 3, 49, 50) or y == y_top:
                # Curved anodized aluminum end-arch & rear rim
                cv.p(x, y, C("steel", 2 if x >= 49 else (5 if y <= y_top + 1 else 4)))
            elif x in (14, 26, 38):
                # Structural aluminum roof ribs dividing 4 polycarbonate bays
                cv.p(x, y, C("steel", 5 if y < 11 else 3))
            else:
                # Translucent sky-blue polycarbonate vault shading + diagonal sky glints
                dy = y - y_top
                if dy <= 2:
                    c = C("glass", 4)
                elif dy <= 6:
                    c = C("glass", 6 if ((x + y) % 11 in (0, 1)) else 5)
                elif dy <= 10:
                    c = C("glass", 5 if ((x + y) % 11 in (0, 1)) else 4)
                else:
                    c = C("glass", 3)
                if (x + y) in (19, 20, 33, 34, 47, 48):
                    c = C("white", 6)
                cv.p(x, y, c)

    # Front Aluminum Fascia & Municipal Transit Green-Blue Stripe (y=17..20, x=2..50)
    cv.hline(2, 50, 17, C("steel", 6))
    cv.hline(2, 50, 18, C("teal", 4))
    cv.hline(2, 50, 19, C("blue", 3))
    cv.hline(4, 48, 20, C("navy", 0))
    # Yellow taxi/bus bay number badge on fascia left (x=5..9, y=17..19)
    cv.rect(5, 17, 8, 19, C("yellow", 4))
    cv.vline(6, 17, 19, C("kuro", 0))

    # ---------------- Slatted Wooden Bench (`ベンチ`, x=16..44, y=31..42) ----------------
    # Bench legs & shadow
    for lx in (18, 30, 42):
        cv.rect(lx, 39, lx + 1, 42, C("steel", 2))
        cv.p(lx + 2, 42, C("pavement", 0))
    # Two horizontal cedar backrest slats (y=31..35)
    cv.hline(17, 43, 31, C("wood", 2))
    cv.hline(17, 43, 32, C("cedar", 6))
    cv.hline(17, 43, 33, C("cedar", 4))
    cv.hline(17, 43, 34, C("wood", 1))
    cv.hline(17, 43, 35, C("cedar", 5))
    # 3/4 Slatted bench seat plane (y=36..39)
    cv.hline(16, 44, 36, C("cedar", 6))
    cv.hline(16, 44, 37, C("cedar", 5))
    cv.hline(16, 44, 38, C("cedar", 3))
    cv.hline(16, 44, 39, C("wood", 1))
    # Metal armrests & Japanese anti-lie center divider loop (`仕切り肘掛け`)
    for ax in (16, 30, 44):
        cv.vline(ax, 34, 38, C("steel", 4))
        cv.p(ax, 34, C("steel", 6))

    # ---------------- Round Blue-and-White Bus-Stop Lollipop Post (`バス停標識`, x=52..62, y=10..46) ----------------
    # Heavy chamfered concrete pedestal base (`台座`, x=53..61, y=40..45)
    cv.rect(54, 44, 62, 46, C("asphalt", 0))
    cv.hline(54, 60, 40, C("concrete", 5))
    cv.rect(53, 41, 61, 44, C("concrete", 3))
    cv.hline(53, 60, 41, C("concrete", 4))
    cv.hline(53, 61, 44, C("concrete", 1))

    # Galvanized steel pole (x=56..58, y=21..40)
    cv.vline(56, 21, 40, C("steel", 5))
    cv.vline(57, 21, 40, C("steel", 4))
    cv.vline(58, 21, 40, C("steel", 2))

    # Cylindrical / 4-sided Timetable Case (`時刻表ケース`, x=53..61, y=24..34)
    cv.hline(53, 61, 24, C("orange", 5))
    cv.hline(53, 61, 25, C("orange", 4))
    cv.box(53, 26, 61, 33, C("steel", 2), C("white", 6))
    cv.vline(60, 26, 33, C("white", 4))
    # Colored weekday/Saturday/holiday timetable columns inside case
    cv.p(55, 27, C("blue", 4))
    cv.p(57, 27, C("green", 4))
    cv.p(59, 27, C("red", 4))
    for ty in (29, 31):
        cv.p(55, ty, C("kuro", 2))
        cv.p(57, ty, C("kuro", 2))
        cv.p(59, ty, C("kuro", 3))
    cv.hline(53, 61, 34, C("steel", 1))

    # Iconic Round Blue-and-White Lollipop Head (`丸板`, center 57,15, radius 5 -> x=52..62, y=10..20)
    for y in range(10, 21):
        for x in range(52, 63):
            dx = x - 57
            dy = y - 15
            d2 = dx * dx + dy * dy
            if d2 <= 27:
                if d2 >= 20:
                    cv.p(x, y, C("navy", 0 if dx + dy > 0 else 2))
                elif dy <= 0:
                    # Upper royal-blue half
                    cv.p(x, y, C("blue", 4 if dx < 0 else 3))
                else:
                    # Lower crisp-white half
                    cv.p(x, y, C("white", 6 if dx <= 1 else 5))
    # Cute white front-view pixel bus icon inside upper blue half (x=55..59, y=12..15)
    cv.rect(55, 12, 59, 14, C("white", 6))
    cv.hline(56, 58, 13, C("blue", 2))  # Bus windshield
    cv.p(55, 14, C("yellow", 5))        # Left headlight
    cv.p(59, 14, C("yellow", 5))        # Right headlight
    # Blue Japanese route/stop text dots in lower white half (zero English letters!)
    cv.hline(55, 59, 17, C("blue", 2))
    cv.p(56, 18, C("red", 4))
    cv.hline(58, 59, 18, C("navy", 1))

    return cv


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("jp-ogv2-bld-eki-local.png", build_eki_local),
        ("jp-ogv2-bld-coin-laundry.png", build_coin_laundry),
        ("jp-ogv2-bld-gas-stand.png", build_gas_stand),
        ("jp-ogv2-tsukigime-sign-fence.png", build_tsukigime_sign_fence),
        ("jp-ogv2-coin-parking-gate.png", build_coin_parking_gate),
        ("jp-ogv2-ekimae-rotary-shelter.png", build_ekimae_rotary_shelter),
    ]

    passed = 0
    failed = False
    print(
        f"{'Sprite':<38} {'Dim':<9} {'Opaque':>7} {'Colors':>6} "
        f"{'PV':>4} {'AV':>4} {'Black':>5} {'Status'}"
    )
    print("-" * 90)
    for filename, builder in targets:
        out_path = OUT_DIR / filename
        cv = builder()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        if rep.ok:
            passed += 1
            status = "PASS"
        else:
            failed = True
            status = f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<38} {f'{rep.width}x{rep.height}':<9} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>5} {status}"
        )
        print(f"  sha256: {rep.pixel_sha256}")

    print("-" * 90)
    print(f"Summary: {passed}/{len(targets)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
