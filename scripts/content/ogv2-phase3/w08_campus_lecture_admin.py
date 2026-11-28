#!/usr/bin/env python3
"""OGv2 Phase-3 Wave-08 — University Tiered Lecture Hall, Seminar, Admissions & Campus Goods Store.

Pure 1-pass procedural pixel-art generator locked strictly to `fable-city.json`.
Generates 6 1x RGBA sprites into `tiledata/modern-campus/ogv2-phase3-campus/pieces/`:
  1. mc-ogv2-tiered-lecture-arc.png   (64x32, 4x2 floor)
  2. mc-ogv2-smart-e-podium.png       (48x32, 3x2 floor/wall)
  3. mc-ogv2-seminar-u-table.png      (64x48, 4x3 floor)
  4. mc-ogv2-campus-goods-display.png (48x48, 3x3 floor)
  5. mc-ogv2-cert-kiosk-duo.png       (32x32, 2x2 floor)
  6. mc-ogv2-grad-gown-rack.png       (48x32, 3x2 floor)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Strict lookup over `fable-city.json` ramps with binary alpha 255."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for h in hex_list:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class Canvas:
    """Bounds-safe integer pixel canvas with crisp 3/4 drawing primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: RGBA,
        border: RGBA | None = None,
        cut: int = 2,
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx, rx = x0 + inset, x1 - inset
            for x in range(lx, rx + 1):
                if border is not None and (
                    y == y0 or y == y1 or x == lx or x == rx
                ):
                    self.px(x, y, border)
                else:
                    self.px(x, y, fill)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [col for row in self.buf for col in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. mc-ogv2-tiered-lecture-arc.png (64x32, 4x2 floor)
#    University Large Lecture Hall Curved Tiered Desk & Fold-Down Seat Row
#    (대강의실 계단식 곡면 강의석 — 단풍나무 곡면 데스크 & 4연속 네이비 접이식 좌석)
# ---------------------------------------------------------------------------
def _lecture_arc_offset(x: int) -> int:
    """Gentle amphitheater curve bowing forward +3px across center (x=2..61)."""
    norm = (x - 31.5) / 29.5
    val = 3.0 * max(0.0, 1.0 - norm * norm)
    return int(round(val))


def build_tiered_lecture_arc(p: PaletteBank) -> Image.Image:
    cv = Canvas(64, 32)

    # 1) Stepped Auditorium Riser Platform (계단식 강의실 단차 바닥, x=1..62)
    # Two stepped risers following the amphitheater curve + illuminated side aisle steps
    for x in range(1, 63):
        dy = _lecture_arc_offset(x)
        # Ground contact shadow under front riser
        cv.px(x, min(31, 28 + dy), p.c("pavement", 0))
        cv.px(x, min(30, 27 + dy), p.c("pavement", 0))
        # Upper carpeted riser deck under seats (y = 16+dy .. 23+dy)
        for y in range(15 + dy, 24 + dy):
            col = p.c("pavement", 2) if (x + y) % 4 != 0 else p.c("pavement", 1)
            cv.px(x, y, col)
        # Aluminum anti-slip step nosing + front riser face (y = 24+dy .. 27+dy)
        cv.px(x, 24 + dy, p.c("steel", 4) if x % 3 != 0 else p.c("kuro", 2))
        cv.px(x, 25 + dy, p.c("stone", 1))
        cv.px(x, 26 + dy, p.c("pavement", 0))

    # Left & Right Stepped Aisle Treads with Warm Amber Step-Marker LEDs (x=1..5 & x=58..62)
    for side_x0 in (1, 58):
        # Upper step tread
        cv.box(side_x0, 12, side_x0 + 4, 18, p.c("pavement", 0), p.c("pavement", 3))
        cv.hline(side_x0 + 1, side_x0 + 3, 17, p.c("steel", 4))
        cv.px(side_x0 + 2, 17, p.c("yellow", 5))  # Warm aisle safety LED
        # Lower step tread
        cv.box(side_x0, 19, side_x0 + 4, 26, p.c("pavement", 0), p.c("pavement", 2))
        cv.hline(side_x0 + 1, side_x0 + 3, 24, p.c("steel", 4))
        cv.px(side_x0 + 2, 24, p.c("yellow", 5))

    # 2) Continuous Curved Warm-Maple Writing Desk & Modesty Panel (x=3..60)
    for x in range(3, 61):
        dy = _lecture_arc_offset(x)
        yt = 2 + dy        # North/back edge of curved maple ledge
        yb = 9 + dy        # South/front lip of curved maple ledge (8px deep 3/4 top!)
        ym = 16 + dy       # Bottom of curved wooden modesty apron

        # Contour & 3/4 warm maple tabletop plane
        cv.px(x, yt, p.c("wood", 1))
        cv.px(x, yt + 1, p.c("cedar", 6) if x < 46 else p.c("cedar", 5))
        for y in range(yt + 2, yb):
            # Subtle warm maple woodgrain streaks
            grain = (x // 5 + y) % 3
            if x < 18:
                c_top = p.c("cedar", 6) if grain == 0 else p.c("cedar", 5)
            elif x < 46:
                c_top = p.c("cedar", 5) if grain != 2 else p.c("floorwood", 5)
            else:
                c_top = p.c("cedar", 4) if grain == 2 else p.c("floorwood", 4)
            cv.px(x, y, c_top)

        # Recessed power/pencil groove running along the back third of the curved desk
        if 6 <= x <= 57:
            cv.px(x, yt + 2, p.c("wood", 3) if x % 12 != 0 else p.c("steel", 4))

        # Front bullnose edge & dark-maple modesty apron
        cv.px(x, yb, p.c("floorwood", 3))
        cv.px(x, yb + 1, p.c("wood", 1))
        for y in range(yb + 2, ym):
            cv.px(x, y, p.c("wood", 3) if x < 32 else p.c("wood", 2))
        cv.px(x, ym, p.c("wood", 0))

    # Side end-cheeks of the curved maple desk (x=3..4 and x=59..60)
    for lx in (3, 4):
        dy = _lecture_arc_offset(lx)
        cv.vline(lx, 3 + dy, 16 + dy, p.c("wood", 1) if lx == 3 else p.c("cedar", 5))
    for rx in (59, 60):
        dy = _lecture_arc_offset(rx)
        cv.vline(rx, 3 + dy, 16 + dy, p.c("wood", 2) if rx == 59 else p.c("wood", 0))

    # Brushed-steel desk stanchion posts anchored into riser
    for sx in (7, 21, 42, 56):
        dy = _lecture_arc_offset(sx)
        cv.vline(sx, 11 + dy, 18 + dy, p.c("steel", 2))
        cv.vline(sx + 1, 11 + dy, 18 + dy, p.c("steel", 4))

    # 3) Study Props on the Curved Maple Writing Ledge (4 student stations, zero letters)
    # Station 1 (x=9..16): Open silver ultrabook laptop + stylus
    dy1 = _lecture_arc_offset(12)
    cv.box(9, 2 + dy1, 15, 6 + dy1, p.c("kuro", 1), p.c("glass", 5))
    cv.hline(10, 14, 3 + dy1, p.c("glass", 6))
    cv.px(11, 4 + dy1, p.c("white", 6))
    cv.rect(9, 7 + dy1, 15, 8 + dy1, p.c("steel", 5))
    cv.hline(10, 14, 7 + dy1, p.c("kuro", 2))  # Dark keyboard inset
    cv.hline(16, 17, 7 + dy1, p.c("blue", 4))  # Pen

    # Station 2 (x=21..29): Open spiral notebook + yellow highlighter
    dy2 = _lecture_arc_offset(25)
    cv.rect(21, 4 + dy2, 24, 8 + dy2, p.c("white", 6))
    cv.vline(24, 4 + dy2, 8 + dy2, p.c("steel", 3))  # Spiral binding
    cv.rect(25, 4 + dy2, 28, 8 + dy2, p.c("cream", 6))
    cv.hline(22, 23, 5 + dy2, p.c("blue", 4))
    cv.hline(26, 27, 6 + dy2, p.c("red", 4))
    cv.hline(29, 30, 6 + dy2, p.c("yellow", 5))  # Highlighter

    # Station 3 (x=35..43): Dark tablet with chart screen + mint coffee tumbler
    dy3 = _lecture_arc_offset(39)
    cv.box(35, 4 + dy3, 40, 8 + dy3, p.c("kuro", 1), p.c("blue", 4))
    cv.hline(36, 39, 5 + dy3, p.c("glass", 6))
    cv.px(37, 6 + dy3, p.c("yellow", 5))
    # Insulated campus tumbler on right
    cv.rect(42, 3 + dy3, 43, 7 + dy3, p.c("teal", 4))
    cv.hline(42, 43, 3 + dy3, p.c("white", 6))

    # Station 4 (x=48..56): Stacked hardcover textbooks + white notepad
    dy4 = _lecture_arc_offset(52)
    cv.rect(48, 3 + dy4, 52, 6 + dy4, p.c("navy", 3))
    cv.hline(48, 52, 6 + dy4, p.c("white", 6))
    cv.rect(49, 2 + dy4, 53, 4 + dy4, p.c("maple", 4))
    cv.hline(49, 53, 4 + dy4, p.c("cream", 6))
    cv.rect(54, 5 + dy4, 56, 8 + dy4, p.c("white", 6))

    # 4) 4 Navy Upholstered Tip-Up Auditorium Seats (접이식 네이비 강의실 좌석 4연속)
    # Seats 1 & 3 lowered for sitting; Seats 2 & 4 folded/tipped-up to showcase mechanism!
    seat_specs = [
        (8, False),
        (20, True),
        (34, False),
        (46, True),
    ]
    for sx0, tipped_up in seat_specs:
        sdy = _lecture_arc_offset(sx0 + 5)
        sy = 12 + sdy

        # Cast-aluminum side stanchion legs & wooden armrest caps (sx0 and sx0+9)
        for ax in (sx0, sx0 + 9):
            cv.vline(ax, sy + 2, sy + 12, p.c("steel", 2))
            cv.px(ax, sy + 12, p.c("kuro", 0))
            # Maple armrest pad on top of side frame
            cv.vline(ax, sy + 2, sy + 5, p.c("cedar", 5) if ax == sx0 else p.c("cedar", 4))
            cv.px(ax, sy + 1, p.c("wood", 1))

        if not tipped_up:
            # Lowered cushioned seat pan peeking forward (3/4 top cushion plane)
            cv.box(sx0 + 1, sy + 1, sx0 + 8, sy + 5, p.c("navy", 0), p.c("navy", 3))
            cv.hline(sx0 + 2, sx0 + 7, sy + 2, p.c("navy", 4))
        else:
            # Tipped-up vertical seat cushion folded snug against backrest!
            cv.box(sx0 + 1, sy + 1, sx0 + 8, sy + 4, p.c("navy", 0), p.c("navy", 4))
            cv.hline(sx0 + 2, sx0 + 7, sy + 1, p.c("navy", 5))
            # Visible steel counter-weight hinge bar underneath folded seat
            cv.hline(sx0 + 2, sx0 + 7, sy + 10, p.c("steel", 3))

        # Sculpted ergonomic navy upholstered backrest (seen in 3/4 rear-top view, sy+4..sy+12)
        cv.chamfer_rect(sx0 + 1, sy + 4, sx0 + 8, sy + 11, p.c("navy", 2), border=p.c("navy", 0), cut=1)
        # Sunlit top rim of padded backrest (3/4 thickness!)
        cv.hline(sx0 + 2, sx0 + 7, sy + 4, p.c("navy", 5))
        cv.hline(sx0 + 2, sx0 + 7, sy + 5, p.c("navy", 4))
        # Molded rear shell panel + brass seat-number plate dot (no letters!)
        cv.rect(sx0 + 2, sy + 7, sx0 + 7, sy + 10, p.c("kuro", 2))
        cv.hline(sx0 + 4, sx0 + 5, sy + 7, p.c("yellow", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. mc-ogv2-smart-e-podium.png (48x32, 3x2 floor/wall)
#    University Smart Electronic Lectern & Interactive Touch Display
#    (전자교탁 & 대형 스마트 칠판)
# ---------------------------------------------------------------------------
def build_smart_e_podium(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # 1) Grounded Lecture Dais Step & Cable Raceway Plinth (x=2..45, y=24..30)
    cv.chamfer_rect(2, 29, 45, 30, p.c("pavement", 0), cut=1)
    # 3/4 Oak raised dais deck under smartboard & e-podium (x=2..31, y=24..28)
    cv.box(2, 24, 32, 28, p.c("wood", 1), p.c("floorwood", 4))
    cv.hline(3, 31, 24, p.c("floorwood", 5))
    cv.hline(3, 31, 25, p.c("cedar", 5))
    for px_x in range(8, 30, 7):
        cv.vline(px_x, 24, 26, p.c("wood", 3))
    # Aluminum anti-slip step nosing + front riser
    cv.hline(2, 32, 27, p.c("steel", 4))
    cv.hline(3, 31, 28, p.c("wood", 2))

    # 2) Wide Glowing Interactive Smart Touch Display (x=2..30, y=2..22)
    # Outer brushed-gunmetal bezel with sunlit 3/4 top frame thickness (y=2..3)
    cv.box(2, 2, 30, 22, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(3, 29, 2, p.c("steel", 6))
    cv.hline(3, 29, 3, p.c("steel", 4))
    # Overhead smart camera / array-mic sensor bar centered at top (x=13..19, y=1..2)
    cv.box(13, 1, 19, 2, p.c("kuro", 0), p.c("kuro", 2))
    cv.px(16, 1, p.c("teal", 5))  # Camera lens glint
    cv.px(14, 1, p.c("green", 4))

    # Bright interactive ultra-wide screen canvas (x=4..28, y=4..20)
    cv.rect(4, 4, 28, 20, p.c("coolwhite", 5))
    # Top UI app header bar (y=4..5, dark navy with colored UI tool icons — zero letters!)
    cv.rect(4, 4, 28, 5, p.c("navy", 2))
    cv.px(5, 4, p.c("red", 4))
    cv.px(7, 4, p.c("yellow", 5))
    cv.px(9, 4, p.c("green", 4))
    cv.hline(12, 16, 4, p.c("teal", 5))
    cv.hline(25, 27, 4, p.c("glass", 6))

    # Left Interactive Card (x=5..16, y=7..19): Multi-color bar chart + rising trend curve
    cv.box(5, 7, 16, 19, p.c("coolwhite", 3), p.c("white", 6))
    cv.vline(6, 8, 17, p.c("coolwhite", 2))   # Y-axis
    cv.hline(6, 15, 17, p.c("coolwhite", 2))  # X-axis
    # 4 vertical data bars
    cv.rect(7, 14, 8, 16, p.c("blue", 4))
    cv.rect(9, 12, 10, 16, p.c("teal", 4))
    cv.rect(11, 10, 12, 16, p.c("navy", 4))
    cv.rect(13, 9, 14, 16, p.c("orange", 4))
    # Glowing coral/gold trend line across bar peaks
    cv.line(7, 13, 14, 8, p.c("pink", 4))
    cv.px(7, 13, p.c("yellow", 5))
    cv.px(11, 10, p.c("yellow", 5))
    cv.px(14, 8, p.c("yellow", 5))

    # Right Interactive Card (x=17..27, y=7..19): Segmented ring chart + callout bars
    cv.box(17, 7, 27, 19, p.c("coolwhite", 3), p.c("white", 6))
    # 5x5 Color Donut / Pie diagram (x=19..23, y=8..12)
    cv.rect(19, 8, 21, 10, p.c("teal", 4))
    cv.rect(22, 8, 23, 10, p.c("yellow", 4))
    cv.rect(19, 11, 20, 12, p.c("pink", 4))
    cv.rect(21, 11, 23, 12, p.c("blue", 4))
    cv.px(19, 8, p.c("white", 6))   # Corner rounding
    cv.px(23, 8, p.c("white", 6))
    cv.px(19, 12, p.c("white", 6))
    cv.px(23, 12, p.c("white", 6))
    cv.px(21, 10, p.c("white", 6))  # Donut hole
    # Diagram horizontal indicator bars below pie chart (y=14..17)
    cv.px(19, 14, p.c("teal", 4))
    cv.hline(21, 25, 14, p.c("steel", 3))
    cv.px(19, 16, p.c("blue", 4))
    cv.hline(21, 24, 16, p.c("steel", 4))
    cv.px(19, 17, p.c("orange", 4))
    cv.hline(21, 26, 17, p.c("coolwhite", 3))

    # Projecting Smart Stylus & Touch Sensor Tray (x=5..27, y=21..23)
    cv.box(5, 21, 27, 23, p.c("kuro", 1), p.c("steel", 4))
    cv.hline(6, 26, 21, p.c("steel", 6))
    cv.hline(8, 11, 21, p.c("white", 6))   # White smart stylus 1
    cv.hline(13, 16, 21, p.c("blue", 4))   # Blue smart stylus 2
    cv.rect(21, 21, 23, 22, p.c("kuro", 2))  # Smart board eraser puck

    # 3) Sleek Angled Digital Electronic Lectern (전자교탁, x=30..46, y=6..29)
    # Gooseneck Condenser Microphone rising on right of console (x=42..44, y=6..11)
    cv.px(41, 6, p.c("steel", 5))
    cv.px(42, 6, p.c("red", 4))    # Live mic LED ring
    cv.px(43, 7, p.c("kuro", 2))
    cv.vline(44, 8, 11, p.c("kuro", 1))

    # Wide 3/4 Slanted Smart Console Top Deck (x=29..46, y=9..17 -> 9px deep 3/4 top!)
    cv.chamfer_rect(29, 9, 46, 17, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
    # Brushed silver-and-maple ergonomic side bolsters on console deck
    cv.hline(30, 45, 9, p.c("steel", 5))
    cv.vline(30, 10, 16, p.c("cedar", 5))
    cv.vline(45, 10, 16, p.c("wood", 3))
    cv.hline(30, 45, 16, p.c("steel", 4))  # Front wrist-rest ledge

    # Built-in Recessed Interactive Sub-Monitor inside Podium Top (x=31..40, y=10..15)
    cv.box(31, 10, 40, 15, p.c("kuro", 0), p.c("glass", 5))
    cv.hline(32, 39, 11, p.c("glass", 6))
    cv.px(33, 12, p.c("white", 6))
    cv.hline(33, 36, 13, p.c("teal", 4))
    cv.hline(37, 38, 12, p.c("yellow", 5))
    cv.hline(32, 39, 14, p.c("navy", 3))

    # Integrated Touch Control Keypad & Wireless Mic Dock on right of deck (x=41..44, y=11..15)
    cv.rect(41, 11, 44, 15, p.c("kuro", 1))
    cv.px(42, 12, p.c("teal", 5))
    cv.px(43, 12, p.c("green", 4))
    cv.px(42, 14, p.c("orange", 4))
    cv.px(43, 14, p.c("blue", 5))

    # Angled Metallic-and-Walnut Smart Lectern Body (x=30..45, y=18..28)
    cv.box(30, 18, 45, 28, p.c("kuro", 0), p.c("kuro", 2))
    # Warm maple vertical accent cheek strips flanking the AV rack face
    cv.vline(31, 18, 27, p.c("cedar", 5))
    cv.vline(32, 18, 27, p.c("cedar", 4))
    cv.vline(43, 18, 27, p.c("wood", 3))
    cv.vline(44, 18, 27, p.c("wood", 2))
    # Central brushed-steel AV rack door (x=33..42, y=18..27)
    cv.box(33, 18, 42, 27, p.c("kuro", 1), p.c("steel", 2))
    cv.hline(34, 41, 18, p.c("steel", 4))
    # Glowing cyan status bar + gold/navy university shield emblem
    cv.hline(35, 40, 19, p.c("teal", 5))
    cv.rect(36, 21, 39, 23, p.c("navy", 3))
    cv.px(37, 21, p.c("yellow", 5))
    cv.px(38, 22, p.c("yellow", 4))
    # Lower AV cooling louver slots
    cv.hline(35, 40, 25, p.c("kuro", 0))
    cv.hline(35, 40, 26, p.c("kuro", 0))

    # Heavy grounded podium plinth (x=29..46, y=28..29)
    cv.box(29, 28, 46, 29, p.c("kuro", 0), p.c("steel", 3))
    cv.hline(30, 45, 28, p.c("steel", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. mc-ogv2-seminar-u-table.png (64x48, 4x3 floor)
#    Graduate Seminar / Student Council Conference Table
#    (세미나실·학생회 회의 테이블 — 월넛 회의탁, 중앙 케이블 해치, 노트북·물병·명패, 6인 의자)
# ---------------------------------------------------------------------------
def _draw_north_chair(cv: Canvas, p: PaletteBank, cx0: int) -> None:
    """Ergonomic dark conference chair tucked along the north edge (cx0..cx0+10, y=3..12)."""
    # Curved top headrest & mesh backrest rising behind table
    cv.chamfer_rect(cx0 + 1, 3, cx0 + 9, 11, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
    cv.hline(cx0 + 2, cx0 + 8, 4, p.c("steel", 5))   # Chrome top trim bar
    cv.hline(cx0 + 2, cx0 + 8, 5, p.c("kuro", 3))
    # Breathable dark mesh backrest texture
    for mx in range(cx0 + 3, cx0 + 8, 2):
        cv.px(mx, 7, p.c("ibushi", 2))
        cv.px(mx, 9, p.c("kuro", 1))
    # Padded armrests peeking out at sides (y=9..11)
    cv.vline(cx0, 8, 11, p.c("kuro", 1))
    cv.vline(cx0 + 10, 8, 11, p.c("kuro", 0))


def _draw_side_chair(cv: Canvas, p: PaletteBank, x0: int, y0: int, facing_east: bool) -> None:
    """3/4 profile dark ergonomic conference chair on left (east-facing) or right (west-facing)."""
    # Floor shadow + 5-star caster base (y0+13..y0+17)
    cv.chamfer_rect(x0, y0 + 15, x0 + 9, y0 + 17, p.c("pavement", 0), cut=1)
    mid_x = x0 + 4 if facing_east else x0 + 5
    cv.vline(mid_x, y0 + 11, y0 + 15, p.c("steel", 3))
    cv.hline(x0 + 1, x0 + 8, y0 + 15, p.c("kuro", 1))
    cv.px(x0 + 1, y0 + 16, p.c("kuro", 0))
    cv.px(x0 + 8, y0 + 16, p.c("kuro", 0))
    cv.px(mid_x, y0 + 14, p.c("steel", 5))

    if facing_east:
        # Backrest on outer left (x0..x0+3, y0..y0+10), seat extending right (x0+3..x0+8, y0+6..y0+11)
        cv.box(x0 + 2, y0 + 6, x0 + 8, y0 + 11, p.c("kuro", 0), p.c("navy", 1))
        cv.hline(x0 + 3, x0 + 7, y0 + 7, p.c("navy", 2))
        # Curved armrest loop
        cv.hline(x0 + 3, x0 + 7, y0 + 5, p.c("steel", 4))
        cv.vline(x0 + 7, y0 + 5, y0 + 8, p.c("kuro", 1))
        # Tall sculpted backrest on left
        cv.chamfer_rect(x0, y0, x0 + 3, y0 + 10, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
        cv.vline(x0 + 1, y0 + 1, y0 + 9, p.c("kuro", 3))
        cv.px(x0 + 1, y0 + 1, p.c("steel", 5))
    else:
        # Seat extending left (x0+1..x0+7, y0+6..y0+11), backrest on outer right (x0+6..x0+9, y0..y0+10)
        cv.box(x0 + 1, y0 + 6, x0 + 7, y0 + 11, p.c("kuro", 0), p.c("navy", 1))
        cv.hline(x0 + 2, x0 + 6, y0 + 7, p.c("navy", 2))
        # Curved armrest loop
        cv.hline(x0 + 2, x0 + 6, y0 + 5, p.c("steel", 4))
        cv.vline(x0 + 2, y0 + 5, y0 + 8, p.c("kuro", 1))
        # Tall sculpted backrest on right
        cv.chamfer_rect(x0 + 6, y0, x0 + 9, y0 + 10, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
        cv.vline(x0 + 7, y0 + 1, y0 + 9, p.c("kuro", 3))
        cv.px(x0 + 7, y0 + 1, p.c("steel", 4))


def _draw_south_chair(cv: Canvas, p: PaletteBank, cx0: int) -> None:
    """Foreground 3/4 rear-top ergonomic chair tucked at south edge (cx0..cx0+10, y=28..45)."""
    # Ground contact shadow & 5-star caster base (y=41..45)
    cv.chamfer_rect(cx0, 43, cx0 + 10, 45, p.c("pavement", 0), cut=1)
    mid = cx0 + 5
    cv.vline(mid, 38, 43, p.c("steel", 3))
    cv.vline(mid - 1, 39, 42, p.c("kuro", 1))
    # 5-star legs & dual caster wheels
    cv.line(mid, 42, cx0 + 1, 44, p.c("kuro", 1))
    cv.line(mid, 42, cx0 + 9, 44, p.c("kuro", 1))
    cv.hline(cx0 + 2, cx0 + 8, 43, p.c("steel", 3))
    cv.px(cx0 + 1, 44, p.c("kuro", 0))
    cv.px(cx0 + 9, 44, p.c("kuro", 0))
    cv.px(mid, 44, p.c("kuro", 0))

    # Seat cushion edge & side armrests (y=31..37)
    cv.vline(cx0, 31, 36, p.c("kuro", 1))
    cv.px(cx0, 31, p.c("steel", 4))
    cv.vline(cx0 + 10, 31, 36, p.c("kuro", 0))
    cv.px(cx0 + 10, 31, p.c("steel", 3))
    cv.rect(cx0 + 1, 31, cx0 + 9, 34, p.c("navy", 1))

    # Sculpted rear backrest shell with chrome lumbar bar (y=28..39)
    cv.chamfer_rect(cx0 + 1, 28, cx0 + 9, 39, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
    # 3/4 top rim of backrest catching overhead light
    cv.hline(cx0 + 2, cx0 + 8, 28, p.c("kuro", 4))
    cv.hline(cx0 + 2, cx0 + 8, 29, p.c("kuro", 3))
    # Breathable mesh weave + chrome lumbar support band across back
    for mx in range(cx0 + 3, cx0 + 8, 2):
        cv.px(mx, 31, p.c("ibushi", 2))
        cv.px(mx + 1, 32, p.c("kuro", 1))
    cv.hline(cx0 + 2, cx0 + 8, 34, p.c("steel", 4))
    cv.px(mid, 34, p.c("steel", 6))
    cv.rect(cx0 + 3, 36, cx0 + 7, 38, p.c("kuro", 1))


def build_seminar_u_table(p: PaletteBank) -> Image.Image:
    cv = Canvas(64, 48)

    # 1) North Pair & Side Pair of Dark Ergonomic Chairs (drawn behind table overhang)
    _draw_north_chair(cv, p, cx0=16)
    _draw_north_chair(cv, p, cx0=37)
    _draw_side_chair(cv, p, x0=2, y0=17, facing_east=True)
    _draw_side_chair(cv, p, x0=52, y0=17, facing_east=False)

    # 2) Table Under-Shadow & Recessed Slab Pedestal Legs (x=10..53, y=30..40)
    cv.chamfer_rect(11, 36, 52, 40, p.c("pavement", 0), cut=2)
    for lx0 in (14, 45):
        cv.box(lx0, 31, lx0 + 4, 39, p.c("darkwood", 0), p.c("darkwood", 2))
        cv.vline(lx0 + 1, 32, 38, p.c("wood", 3))
        cv.hline(lx0 + 1, lx0 + 3, 39, p.c("steel", 4))  # Chrome leveling glide
    # Central modesty cable beam under table
    cv.rect(19, 32, 44, 35, p.c("darkwood", 1))
    cv.hline(19, 44, 35, p.c("darkwood", 0))

    # 3) Grand Chamfered Walnut Conference Tabletop (x=9..54, y=10..31 -> 19px deep 3/4 top!)
    # Front vertical walnut bullnose apron (y=29..31)
    cv.chamfer_rect(9, 27, 54, 31, p.c("darkwood", 2), border=p.c("darkwood", 0), cut=2)
    cv.hline(11, 52, 29, p.c("wood", 3))
    cv.hline(11, 52, 30, p.c("darkwood", 2))

    # Broad 3/4 Walnut Top Plane (x=9..54, y=10..28)
    cv.chamfer_rect(9, 10, 54, 28, p.c("wood", 3), border=p.c("darkwood", 0), cut=3)
    cv.chamfer_rect(10, 11, 53, 27, p.c("wood", 4), border=None, cut=2)
    # Sunlit top-left chamfer & north bevel highlight
    cv.hline(12, 51, 11, p.c("cedar", 5))
    cv.vline(10, 13, 25, p.c("cedar", 4))
    cv.hline(12, 51, 27, p.c("wood", 2))
    # Rich walnut plank grain accents & inlaid decorative border line
    for gy, gx0, gx1 in [
        (14, 14, 26), (16, 36, 49), (20, 12, 22), (23, 41, 51), (25, 22, 37),
    ]:
        cv.hline(gx0, gx1, gy, p.c("wood", 3))
    cv.box(13, 13, 50, 25, p.c("wood", 2), None)

    # 4) Central Brushed-Aluminum Cable & Power Hatch (중앙 케이블 매립 해치, x=25..38, y=17..21)
    cv.box(25, 17, 38, 21, p.c("kuro", 1), p.c("steel", 4))
    cv.hline(26, 37, 17, p.c("steel", 6))
    cv.hline(26, 37, 19, p.c("kuro", 0))  # Center brush cable slot
    cv.vline(31, 18, 20, p.c("steel", 2))  # Dual flip-lid seam
    cv.px(27, 18, p.c("green", 4))         # AC power indicator LED
    cv.px(36, 18, p.c("blue", 5))          # HDMI / USB-C hub LED
    # Neat dark charging cables snaking out to laptops
    cv.line(27, 19, 22, 16, p.c("kuro", 1))
    cv.line(35, 19, 40, 23, p.c("kuro", 1))

    # 5) Conference Tabletop Props: Laptops, Water Carafes, Tumblers & Tent Nameplates (zero letters!)
    # --- North-Left Station (x=16..23, y=12..16): Silver Laptop (seen from lid back) + Nameplate ---
    cv.box(16, 12, 21, 15, p.c("steel", 2), p.c("steel", 5))
    cv.hline(17, 20, 12, p.c("white", 6))
    cv.px(18, 13, p.c("white", 6))  # Center lid emblem dot
    # Tent nameplate facing north-center
    cv.rect(22, 12, 24, 13, p.c("white", 6))
    cv.hline(22, 24, 12, p.c("navy", 3))

    # --- North-Right Station (x=39..47, y=12..16): Open Agenda Binder + Nameplate ---
    cv.rect(40, 12, 42, 15, p.c("white", 6))
    cv.vline(43, 12, 15, p.c("wood", 2))
    cv.rect(44, 12, 46, 15, p.c("cream", 6))
    cv.hline(41, 42, 13, p.c("navy", 3))
    cv.hline(44, 45, 14, p.c("red", 4))
    # Tent nameplate
    cv.rect(36, 12, 38, 13, p.c("white", 6))
    cv.hline(36, 38, 12, p.c("navy", 3))

    # --- West Head Station (x=11..15, y=17..22): Burgundy Council Folder + Nameplate ---
    cv.box(11, 18, 14, 22, p.c("aka", 1), p.c("maple", 4))
    cv.px(12, 19, p.c("yellow", 5))
    cv.vline(15, 19, 21, p.c("white", 6))  # Vertical tent nameplate facing west chair

    # --- East Head Station (x=48..52, y=17..22): Slate Tablet + Stylus + Nameplate ---
    cv.box(49, 18, 52, 22, p.c("kuro", 1), p.c("glass", 5))
    cv.px(50, 19, p.c("white", 6))
    cv.vline(48, 19, 21, p.c("white", 6))  # Vertical tent nameplate facing east chair

    # --- 2 Crystal Water Carafes & Glass Tumblers (유리 물병 카라페 세트) ---
    # Carafe 1 (center-left, x=23..24, y=15..19) + glass cup at (21, 17..18)
    cv.px(23, 15, p.c("white", 6))             # Carafe spout lip
    cv.rect(23, 16, 24, 19, p.c("glass", 5))
    cv.hline(23, 24, 18, p.c("teal", 4))       # Chilled water level + lemon slice dot
    cv.px(24, 17, p.c("yellow", 5))
    cv.px(23, 16, p.c("white", 6))
    cv.rect(21, 17, 21, 18, p.c("glass", 6))   # Water tumbler

    # Carafe 2 (center-right, x=39..40, y=18..22) + glass cup at (42, 19..20)
    cv.px(40, 18, p.c("white", 6))
    cv.rect(39, 19, 40, 22, p.c("glass", 5))
    cv.hline(39, 40, 21, p.c("teal", 4))
    cv.px(39, 19, p.c("white", 6))
    cv.rect(42, 19, 42, 20, p.c("glass", 6))

    # --- South-Left Station (x=16..24, y=22..26): Open Laptop (facing south chair) + Nameplate ---
    cv.box(17, 21, 22, 24, p.c("kuro", 1), p.c("glass", 5))
    cv.hline(18, 21, 22, p.c("glass", 6))
    cv.rect(17, 25, 22, 26, p.c("steel", 4))
    cv.hline(18, 21, 25, p.c("kuro", 2))
    cv.rect(24, 24, 26, 25, p.c("white", 6))
    cv.hline(24, 26, 24, p.c("navy", 3))

    # --- South-Right Station (x=38..46, y=22..26): Open Laptop + Notepad + Nameplate ---
    cv.box(40, 21, 45, 24, p.c("kuro", 1), p.c("blue", 4))
    cv.hline(41, 44, 22, p.c("glass", 6))
    cv.rect(40, 25, 45, 26, p.c("kuro", 3))
    cv.rect(36, 24, 38, 25, p.c("white", 6))
    cv.hline(36, 38, 24, p.c("navy", 3))

    # 6) Foreground Pair of Dark Ergonomic Chairs (drawn in front of walnut apron)
    _draw_south_chair(cv, p, cx0=16)
    _draw_south_chair(cv, p, cx0=37)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. mc-ogv2-campus-goods-display.png (48x48, 3x3 floor)
#    University Souvenir & Varsity Jacket (과잠) Display Showcase
#    (대학 기념품·과잠 전시 매대 — 네이비/화이트 & 버건디/크림 과잠 2벌, 마스코트 인형, 노트)
# ---------------------------------------------------------------------------
def _draw_varsity_jacket(
    cv: Canvas,
    p: PaletteBank,
    x0: int,
    y0: int,
    torso_ramp: str,
    sleeve_ramp: str,
    sleeve_hi_idx: int,
    sleeve_mid_idx: int,
    sleeve_lo_idx: int,
) -> None:
    """Draw an iconic 15x17 Korean two-tone baseball varsity jacket (과잠) with zero letters."""
    # x0..x0+14 (width 15px), y0..y0+16 (height 17px)
    # Turned wooden mannequin neck knob at top center (x0+6..x0+8, y0)
    cv.hline(x0 + 6, x0 + 8, y0, p.c("cedar", 5))
    cv.px(x0 + 7, y0, p.c("cedar", 6))

    # Striped rib-knit baseball collar (x0+4..x0+10, y0+1..y0+2)
    cv.hline(x0 + 4, x0 + 10, y0 + 1, p.c(torso_ramp, 1))
    cv.hline(x0 + 5, x0 + 9, y0 + 2, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.px(x0 + 7, y0 + 2, p.c(torso_ramp, 2))  # Collar V-dip

    # Main wool torso block (x0+3..x0+11, y0+3..y0+14)
    cv.box(x0 + 3, y0 + 3, x0 + 11, y0 + 14, p.c(torso_ramp, 0), p.c(torso_ramp, 2))
    # Sunlit left torso panel + subtle wool highlight
    cv.rect(x0 + 4, y0 + 3, x0 + 6, y0 + 13, p.c(torso_ramp, 3))
    cv.px(x0 + 4, y0 + 4, p.c(torso_ramp, 4))

    # Raglan Contrast Leather Sleeves!
    # Left sleeve (x0..x0+3, y0+3..y0+14) — sunlit leather!
    cv.box(x0, y0 + 4, x0 + 3, y0 + 14, p.c(torso_ramp, 0), p.c(sleeve_ramp, sleeve_hi_idx))
    cv.px(x0 + 3, y0 + 3, p.c(sleeve_ramp, sleeve_hi_idx))  # Raglan diagonal shoulder seam
    cv.px(x0 + 2, y0 + 3, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.vline(x0 + 1, y0 + 5, y0 + 12, p.c("white", 6) if sleeve_ramp == "white" else p.c("cream", 6))
    cv.vline(x0 + 3, y0 + 6, y0 + 13, p.c(sleeve_ramp, sleeve_mid_idx))  # Inner arm fold

    # Right sleeve (x0+11..x0+14, y0+3..y0+14) — softly shaded leather!
    cv.box(x0 + 11, y0 + 4, x0 + 14, y0 + 14, p.c(torso_ramp, 0), p.c(sleeve_ramp, sleeve_mid_idx))
    cv.px(x0 + 11, y0 + 3, p.c(sleeve_ramp, sleeve_mid_idx))
    cv.px(x0 + 12, y0 + 3, p.c(sleeve_ramp, sleeve_mid_idx))
    cv.vline(x0 + 12, y0 + 5, y0 + 12, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.vline(x0 + 13, y0 + 6, y0 + 13, p.c(sleeve_ramp, sleeve_lo_idx))

    # Center vertical snap-button placket (x0+7, y0+3..y0+14)
    cv.vline(x0 + 7, y0 + 3, y0 + 14, p.c(torso_ramp, 1))
    for sy in (y0 + 4, y0 + 7, y0 + 10, y0 + 13):
        cv.px(x0 + 7, sy, p.c(sleeve_ramp, sleeve_hi_idx))  # Crisp pearl/white snap buttons!

    # Symmetric Gold/Cream Embroidered Shield Medallion on Chest (NO letters!)
    cv.rect(x0 + 9, y0 + 5, x0 + 10, y0 + 6, p.c("yellow", 5))
    cv.px(x0 + 9, y0 + 6, p.c("yellow", 4))
    # Sleeve round patch badge on left shoulder
    cv.px(x0 + 1, y0 + 6, p.c("yellow", 4))
    cv.px(x0 + 2, y0 + 6, p.c(torso_ramp, 3))

    # Contrast angled leather welt pocket slashes (y0+10..y0+11)
    cv.line(x0 + 4, y0 + 10, x0 + 5, y0 + 11, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.line(x0 + 10, y0 + 10, x0 + 9, y0 + 11, p.c(sleeve_ramp, sleeve_mid_idx))

    # Iconic Striped Rib-Knit Waistband & Sleeve Cuffs (y0+14..y0+16)
    cv.hline(x0 + 3, x0 + 11, y0 + 14, p.c(torso_ramp, 1))
    cv.hline(x0 + 4, x0 + 10, y0 + 15, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.hline(x0 + 3, x0 + 11, y0 + 16, p.c(torso_ramp, 0))
    # Striped cuffs at bottom of both sleeves
    cv.hline(x0, x0 + 2, y0 + 14, p.c(torso_ramp, 2))
    cv.hline(x0, x0 + 2, y0 + 15, p.c(sleeve_ramp, sleeve_hi_idx))
    cv.hline(x0 + 12, x0 + 14, y0 + 14, p.c(torso_ramp, 2))
    cv.hline(x0 + 12, x0 + 14, y0 + 15, p.c(sleeve_ramp, sleeve_mid_idx))


def build_campus_goods_display(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 48)

    # 1) Grounded Floor Shadow & Warm Oak Retail Showcase Base (y=42..46)
    cv.chamfer_rect(2, 44, 45, 46, p.c("pavement", 0), cut=2)
    cv.box(3, 42, 44, 44, p.c("wood", 0), p.c("wood", 2))
    cv.hline(4, 43, 42, p.c("wood", 4))

    # 2) Upper Wooden Retail Canopy & Slatwall Backdrop (x=4..43, y=2..26)
    # 3/4 Top Wooden Canopy Deck (y=2..6)
    cv.chamfer_rect(4, 2, 43, 6, p.c("cedar", 4), border=p.c("wood", 1), cut=1)
    cv.hline(5, 42, 3, p.c("cedar", 6))
    cv.hline(5, 42, 4, p.c("cedar", 5))
    # Navy-and-Gold University Crest Medallion centered on canopy crown (x=19..28, y=1..6 — zero letters!)
    cv.chamfer_rect(19, 1, 28, 6, p.c("navy", 2), border=p.c("navy", 0), cut=1)
    cv.box(20, 2, 27, 5, p.c("yellow", 4), p.c("navy", 3))
    cv.hline(23, 24, 3, p.c("yellow", 5))  # Symmetric gold star/shield core
    cv.hline(22, 25, 4, p.c("white", 6))

    # Warm Cedar Slatwall Back Panel (x=4..43, y=7..25)
    cv.box(4, 7, 43, 25, p.c("wood", 1), p.c("cedar", 4))
    # Warm LED spotlight wash along top of both jacket bays
    cv.hline(5, 42, 7, p.c("wood", 2))
    for lx in (9, 10, 11, 12, 34, 35, 36, 37):
        cv.px(lx, 7, p.c("yellow", 5))
    # Horizontal retail slatwall grooves + center wooden divider post (x=23..24)
    for sy in range(9, 25, 3):
        cv.hline(5, 42, sy, p.c("cedar", 3))
    cv.vline(23, 7, 25, p.c("wood", 2))
    cv.vline(24, 7, 25, p.c("cedar", 5))

    # 3) Two Iconic Korean University Two-Tone Varsity Jackets (과잠)
    # Left Bay (x=6..20, y=8..24): Classic Navy Wool + Crisp White Leather Sleeves
    _draw_varsity_jacket(
        cv, p, x0=6, y0=8,
        torso_ramp="navy", sleeve_ramp="white",
        sleeve_hi_idx=6, sleeve_mid_idx=4, sleeve_lo_idx=2,
    )
    # Right Bay (x=27..41, y=8..24): Rich Burgundy Wool + Warm Cream Leather Sleeves
    _draw_varsity_jacket(
        cv, p, x0=27, y0=8,
        torso_ramp="maple", sleeve_ramp="cream",
        sleeve_hi_idx=5, sleeve_mid_idx=4, sleeve_lo_idx=2,
    )

    # 4) Projecting 3/4 Mid Display Counter Deck (x=2..45, y=25..33 -> 9px deep 3/4 shelf!)
    cv.chamfer_rect(2, 25, 45, 33, p.c("cedar", 5), border=p.c("wood", 1), cut=2)
    cv.chamfer_rect(3, 26, 44, 32, p.c("cedar", 6), border=None, cut=1)
    cv.hline(4, 43, 32, p.c("floorwood", 4))
    cv.hline(3, 44, 33, p.c("wood", 2))

    # --- Counter Left (x=5..22, y=23..32): 2 Cute School Mascot Plushies (학교 마스코트 인형) ---
    # Plushie 1 (x=6..12, y=23..31): Chubby Honey-Brown Bear Mascot in Mini Navy Hoodie!
    # Round bear ears
    cv.rect(6, 23, 7, 24, p.c("cha", 4))
    cv.rect(11, 23, 12, 24, p.c("cha", 4))
    cv.px(6, 23, p.c("cha", 6))
    # Bear head (x=7..11, y=24..27)
    cv.box(6, 24, 12, 28, p.c("cha", 2), p.c("cha", 5))
    cv.hline(7, 11, 24, p.c("cha", 6))
    cv.px(8, 26, p.c("kuro", 0))           # Left bead eye
    cv.px(10, 26, p.c("kuro", 0))          # Right bead eye
    cv.rect(8, 27, 10, 27, p.c("cream", 6))  # Cream muzzle
    cv.px(9, 27, p.c("cha", 1))            # Tiny nose
    # Mini navy varsity sweater & paws (y=28..31)
    cv.box(6, 28, 12, 31, p.c("navy", 0), p.c("navy", 3))
    cv.px(9, 29, p.c("yellow", 5))         # Gold crest dot
    cv.px(6, 30, p.c("cha", 5))            # Left paw
    cv.px(12, 30, p.c("cha", 4))           # Right paw

    # Plushie 2 (x=14..20, y=24..31): Snowy White/Blue Owl/Eagle Mascot in Mini Mortarboard!
    # Tiny navy cap + gold tassel on mascot head
    cv.hline(15, 19, 24, p.c("navy", 2))
    cv.px(19, 25, p.c("yellow", 5))
    # Fluffy white-and-blue body
    cv.box(14, 25, 20, 31, p.c("coolwhite", 1), p.c("white", 6))
    cv.vline(14, 27, 30, p.c("blue", 4))   # Left blue wing
    cv.vline(20, 27, 30, p.c("blue", 3))   # Right blue wing
    cv.px(16, 27, p.c("kuro", 0))          # Eye 1
    cv.px(18, 27, p.c("kuro", 0))          # Eye 2
    cv.px(17, 28, p.c("orange", 4))        # Cute golden beak
    cv.hline(16, 18, 30, p.c("maple", 4))  # Burgundy scarf accent

    # --- Counter Right (x=23..43, y=25..32): Campus Spiral Notebooks, Emblem Mugs & Goods ---
    # 3 Fanned Spiral Hardcover Notebooks (navy, burgundy, ivory — x=23..34, y=26..31)
    # Navy notebook
    cv.box(23, 26, 27, 31, p.c("navy", 0), p.c("navy", 3))
    cv.vline(23, 26, 31, p.c("white", 6))  # Spiral wire edge
    cv.px(25, 28, p.c("yellow", 5))        # Gold seal dot
    # Burgundy notebook
    cv.box(28, 26, 32, 31, p.c("maple", 0), p.c("maple", 3))
    cv.vline(28, 26, 31, p.c("cream", 6))
    cv.px(30, 28, p.c("yellow", 5))
    # Cream/Teal planner stack + boxed campus souvenir mugs (x=34..42, y=26..31)
    cv.box(34, 27, 37, 31, p.c("teal", 1), p.c("teal", 4))
    cv.hline(35, 36, 27, p.c("white", 6))
    # Ceramic university mug + gift box (x=38..42, y=26..31)
    cv.box(38, 26, 42, 31, p.c("coolwhite", 2), p.c("white", 6))
    cv.rect(39, 27, 41, 30, p.c("navy", 3))
    cv.px(40, 28, p.c("yellow", 5))

    # 5) Lower Front Wood Showcase Cabinet with 3 Folded-Apparel Cubbies (x=3..44, y=34..42)
    cv.box(3, 34, 44, 42, p.c("wood", 0), p.c("cedar", 4))
    cv.vline(4, 34, 41, p.c("cedar", 5))
    cv.vline(43, 34, 41, p.c("wood", 2))

    cubbies = [
        (5, 16, [p.c("navy", 3), p.c("white", 6), p.c("navy", 4)]),
        (18, 29, [p.c("maple", 3), p.c("cream", 5), p.c("maple", 4)]),
        (31, 42, [p.c("teal", 4), p.c("coolwhite", 5), p.c("blue", 4)]),
    ]
    for cx0, cx1, stack_cols in cubbies:
        cv.box(cx0, 35, cx1, 41, p.c("wood", 1), p.c("wood", 2))
        # Two neat stacks of folded campus hoodies/sweatshirts per cubby
        mid = (cx0 + cx1) // 2
        for sx_a, sx_b, rev in [(cx0 + 1, mid - 1, False), (mid + 1, cx1 - 1, True)]:
            cols = list(reversed(stack_cols)) if rev else stack_cols
            cv.hline(sx_a, sx_b, 37, cols[0])
            cv.hline(sx_a, sx_b, 38, cols[1])
            cv.hline(sx_a, sx_b, 39, cols[2])
            cv.hline(sx_a, sx_b, 40, p.c("wood", 1))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. mc-ogv2-cert-kiosk-duo.png (32x32, 2x2 floor)
#    University Academic Affairs Automated Certificate Issuance Kiosks
#    (학사팀 무인 증명서 발급기 2연속 — 네이비·화이트 키오스크, 발광 화면, 증명서 배출구, 대학 교표)
# ---------------------------------------------------------------------------
def _draw_single_cert_kiosk(cv: Canvas, p: PaletteBank, u0: int, printing_doc: bool) -> None:
    """Draw one 13x29 standing navy-and-white academic certificate issuance kiosk (u0..u0+12)."""
    # Grounded floor contact shadow + dark steel base plinth (y=28..30)
    cv.chamfer_rect(u0, 29, u0 + 12, 30, p.c("pavement", 0), cut=1)
    cv.box(u0, 27, u0 + 12, 29, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(u0 + 1, u0 + 11, 27, p.c("steel", 4))

    # 1) 3/4 Top Overhanging Navy Hood & University Seal Header (y=2..7)
    cv.chamfer_rect(u0, 2, u0 + 12, 7, p.c("navy", 2), border=p.c("navy", 0), cut=1)
    # Sunlit 3/4 top hood surface (y=2..3)
    cv.hline(u0 + 1, u0 + 11, 2, p.c("navy", 5))
    cv.hline(u0 + 1, u0 + 11, 3, p.c("navy", 4))
    # Gold Circular University Seal Emblem centered on forehead fascia (u0+5..u0+7, y=4..6 — zero letters!)
    cv.rect(u0 + 5, 4, u0 + 7, 6, p.c("yellow", 4))
    cv.px(u0 + 6, 5, p.c("white", 6))
    cv.px(u0 + 5, 4, p.c("yellow", 5))
    # Flanking status LED bars on header
    led_c = p.c("teal", 5) if not printing_doc else p.c("green", 4)
    cv.hline(u0 + 2, u0 + 3, 5, led_c)
    cv.hline(u0 + 9, u0 + 10, 5, led_c)

    # 2) Upper White Chassis & Glowing Interactive Touchscreen (y=7..15)
    cv.box(u0, 7, u0 + 12, 15, p.c("coolwhite", 0), p.c("coolwhite", 5))
    cv.vline(u0 + 1, 8, 14, p.c("white", 6))       # Sunlit left white cheek
    cv.vline(u0 + 11, 8, 14, p.c("coolwhite", 3))  # Shaded right white cheek

    # Recessed glowing screen (u0+2..u0+10, y=8..14)
    cv.box(u0 + 2, 8, u0 + 10, 14, p.c("navy", 1), p.c("glass", 6))
    cv.hline(u0 + 3, u0 + 9, 9, p.c("navy", 3))
    if not printing_doc:
        # Menu screen: 4 colorful certificate category icon tiles (2x2 grid)
        cv.rect(u0 + 3, 10, u0 + 5, 11, p.c("blue", 4))
        cv.rect(u0 + 7, 10, u0 + 9, 11, p.c("teal", 4))
        cv.rect(u0 + 3, 12, u0 + 5, 13, p.c("orange", 4))
        cv.rect(u0 + 7, 12, u0 + 9, 13, p.c("navy", 4))
        cv.px(u0 + 3, 10, p.c("white", 6))
        cv.px(u0 + 7, 10, p.c("white", 6))
    else:
        # Active issuance preview: mini white certificate page with red official seal dot + green bar
        cv.rect(u0 + 3, 10, u0 + 9, 13, p.c("white", 6))
        cv.rect(u0 + 4, 10, u0 + 7, 13, p.c("cream", 6))
        cv.hline(u0 + 4, u0 + 6, 11, p.c("steel", 4))
        cv.px(u0 + 7, 12, p.c("red", 4))       # Official seal preview dot
        cv.hline(u0 + 4, u0 + 8, 13, p.c("green", 4))

    # 3) Projecting 3/4 Slanted Control & ID-Reader Shelf (y=15..18)
    cv.box(u0, 15, u0 + 12, 18, p.c("coolwhite", 1), p.c("white", 5))
    cv.hline(u0 + 1, u0 + 11, 15, p.c("white", 6))
    # Student ID / NFC contactless pad (left), fingerprint scanner (center), card slot (right)
    cv.rect(u0 + 2, 16, u0 + 4, 17, p.c("blue", 4))
    cv.px(u0 + 3, 16, p.c("glass", 6))
    cv.rect(u0 + 6, 16, u0 + 7, 17, p.c("teal", 5))  # Biometric optical sensor glow
    cv.hline(u0 + 9, u0 + 10, 16, p.c("kuro", 1))    # Card/payment slot

    # 4) Lower Navy-and-White Cabinet + Recessed A4 Document Output Tray (y=19..27)
    cv.box(u0, 19, u0 + 12, 27, p.c("navy", 0), p.c("navy", 2))
    # Crisp white vertical side pilasters framing the navy front
    cv.vline(u0 + 1, 19, 26, p.c("white", 6))
    cv.vline(u0 + 11, 19, 26, p.c("coolwhite", 4))
    # Gold institutional pinstripe across lower navy apron
    cv.hline(u0 + 2, u0 + 10, 26, p.c("yellow", 4))

    # Deep Recessed A4 Transcript Output Bay (증명서 배출구, u0+2..u0+10, y=19..24)
    cv.box(u0 + 2, 19, u0 + 10, 24, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(u0 + 3, u0 + 9, 24, p.c("steel", 5))    # Brushed chrome paper catch lip

    # Printed Official University Certificate Sheet sitting in output tray!
    if not printing_doc:
        # Newly dispensed crisp white transcript sheet half-emerged
        cv.rect(u0 + 4, 21, u0 + 8, 23, p.c("white", 6))
        cv.hline(u0 + 5, u0 + 7, 21, p.c("coolwhite", 3))
        cv.px(u0 + 7, 22, p.c("red", 4))             # Vermilion university seal stamp!
    else:
        # Full crisp A4 official certificate with gold hologram & vermilion seal stamp
        cv.rect(u0 + 3, 20, u0 + 9, 23, p.c("white", 6))
        cv.hline(u0 + 4, u0 + 8, 20, p.c("navy", 3))
        cv.hline(u0 + 4, u0 + 6, 21, p.c("coolwhite", 3))
        cv.px(u0 + 4, 22, p.c("yellow", 5))          # Gold foil seal
        cv.px(u0 + 8, 22, p.c("red", 4))             # Official red stamp (직인)


def build_cert_kiosk_duo(p: PaletteBank) -> Image.Image:
    cv = Canvas(32, 32)
    # Shared dark anti-fatigue floor mat connecting both kiosks at y=29..30
    cv.rect(13, 29, 18, 30, p.c("pavement", 0))
    cv.hline(14, 17, 29, p.c("kuro", 1))
    _draw_single_cert_kiosk(cv, p, u0=2, printing_doc=False)
    _draw_single_cert_kiosk(cv, p, u0=17, printing_doc=True)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. mc-ogv2-grad-gown-rack.png (48x32, 3x2 floor)
#    Graduation Ceremony Academic Gown & Mortarboard Rental Rack
#    (학위수여식 학사복·학사모 행거 — 크롬 행거 네이비·골드 학사복 + 사각 학사모 & 축하 꽃다발 선반)
# ---------------------------------------------------------------------------
def _draw_mortarboard_cap(cv: Canvas, p: PaletteBank, cx: int, cy: int, stack_count: int = 2) -> None:
    """Draw a 3/4 square/diamond mortarboard cap stack centered at (cx, cy) with golden tassel."""
    # Stacked lower cap rims (if stack_count >= 2)
    for s in range(stack_count - 1, 0, -1):
        sy = cy + s * 2
        cv.hline(cx - 2, cx + 2, sy + 1, p.c("navy", 1))
        cv.hline(cx - 1, cx + 1, sy + 2, p.c("kuro", 0))

    # Top mortarboard skullcap base + crisp 3/4 diamond/beveled square board
    cv.hline(cx - 1, cx + 1, cy + 2, p.c("navy", 1))
    cv.hline(cx - 2, cx + 2, cy - 1, p.c("navy", 3))
    cv.hline(cx - 3, cx + 3, cy, p.c("navy", 2))
    cv.hline(cx - 2, cx + 2, cy + 1, p.c("navy", 0))
    # Sunlit top-left bevel edge on flat mortarboard
    cv.hline(cx - 2, cx, cy - 1, p.c("navy", 4))
    # Center gold button & draping golden silk tassel over right edge!
    cv.px(cx, cy, p.c("yellow", 5))
    cv.px(cx + 1, cy, p.c("yellow", 4))
    cv.px(cx + 2, cy + 1, p.c("yellow", 5))
    cv.vline(cx + 2, cy + 2, cy + 3, p.c("orange", 4))


def _draw_flower_bouquet(
    cv: Canvas,
    p: PaletteBank,
    bx0: int,
    by0: int,
    wrap_hi: RGBA,
    wrap_lo: RGBA,
    ribbon_col: RGBA,
    bloom_a: RGBA,
    bloom_b: RGBA,
) -> None:
    """Draw a festive wrapped graduation flower bouquet (6x9 px) in 3/4 view."""
    # Conical paper wrap (y = by0+3 .. by0+8)
    cv.rect(bx0, by0 + 3, bx0 + 5, by0 + 5, wrap_hi)
    cv.vline(bx0 + 5, by0 + 3, by0 + 5, wrap_lo)
    cv.rect(bx0 + 1, by0 + 6, bx0 + 4, by0 + 7, wrap_lo)
    cv.px(bx0 + 2, by0 + 6, wrap_hi)
    cv.hline(bx0 + 2, bx0 + 3, by0 + 8, wrap_hi)  # Stem tip wrap
    # Satin ribbon bow at waist (by0+6)
    cv.hline(bx0 + 1, bx0 + 4, by0 + 6, ribbon_col)
    cv.px(bx0 + 2, by0 + 7, ribbon_col)

    # Lush foliage & colorful flower blooms crowning top of wrap (by0 .. by0+3)
    cv.rect(bx0, by0 + 1, bx0 + 5, by0 + 3, p.c("foliage", 4))
    cv.px(bx0 + 1, by0, p.c("foliage", 5))
    cv.px(bx0 + 4, by0, p.c("green", 4))
    # Bright blossoms + baby's breath white dots
    cv.px(bx0 + 1, by0 + 1, bloom_a)
    cv.px(bx0 + 2, by0 + 1, p.c("white", 6))
    cv.px(bx0 + 3, by0 + 1, bloom_b)
    cv.px(bx0 + 4, by0 + 2, bloom_a)
    cv.px(bx0 + 1, by0 + 2, bloom_b)
    cv.px(bx0 + 2, by0 + 2, bloom_a)
    cv.px(bx0 + 3, by0 + 3, p.c("white", 6))


def build_grad_gown_rack(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # 1) Grounded Contact Shadow for Rolling Rack & Side Stand (y=28..30)
    cv.chamfer_rect(2, 29, 31, 30, p.c("pavement", 0), cut=1)
    cv.chamfer_rect(32, 29, 46, 30, p.c("pavement", 0), cut=1)

    # 2) Heavy-Duty Chrome Rolling Garment Rack Frame (x=2..31, y=2..29)
    # 3/4 Dual-Bar Top Rail (rear bar y=2, front sunlit bar y=4)
    cv.hline(4, 29, 2, p.c("steel", 3))
    cv.hline(3, 30, 4, p.c("steel", 6))
    cv.hline(4, 29, 5, p.c("steel", 2))
    cv.px(7, 4, p.c("white", 6))
    cv.px(19, 4, p.c("white", 6))

    # Left & Right Chrome Vertical Uprights (x=3..4 & x=29..30, y=3..27)
    cv.vline(3, 3, 27, p.c("steel", 6))
    cv.vline(4, 3, 27, p.c("steel", 3))
    cv.vline(29, 3, 27, p.c("steel", 4))
    cv.vline(30, 3, 27, p.c("steel", 1))

    # Lower Chrome Shoe/Storage Wire Shelf + Caster Base (y=26..29)
    cv.hline(3, 30, 26, p.c("steel", 5))
    cv.hline(3, 30, 27, p.c("steel", 2))
    # Two neat white garment return boxes on lower rack shelf (x=7..14 & x=18..25, y=24..26)
    cv.box(7, 24, 14, 26, p.c("coolwhite", 2), p.c("white", 6))
    cv.hline(8, 13, 25, p.c("navy", 3))
    cv.box(18, 24, 25, 26, p.c("coolwhite", 2), p.c("cream", 6))
    cv.hline(19, 24, 25, p.c("yellow", 4))

    # 4 Swivel Caster Wheels under rack corners
    for wx in (3, 8, 25, 29):
        cv.rect(wx, 28, wx + 1, 29, p.c("kuro", 1))
        cv.px(wx, 28, p.c("steel", 4))

    # 3) 4 Hanging Navy-and-Gold Academic Graduation Gowns (학사복 4벌, x=5..28, y=4..24)
    # Gown tuples: (gx0, accent_hood_col)
    gowns = [
        (5, p.c("yellow", 5)),
        (11, p.c("blue", 4)),     # Engineering/Science royal-blue hood trim + gold stole
        (17, p.c("yellow", 5)),
        (23, p.c("maple", 4)),    # Humanities crimson hood trim + gold stole
    ]
    for gx0, hood_col in gowns:
        mid = gx0 + 2
        # Chrome coat-hanger hook over rail + wooden hanger shoulders
        cv.px(mid, 3, p.c("white", 6))
        cv.px(mid, 5, p.c("steel", 5))
        cv.hline(gx0 + 1, gx0 + 3, 6, p.c("cedar", 5))

        # Draped pleated navy academic gown body (gx0..gx0+4, y=7..23)
        cv.box(gx0, 7, gx0 + 4, 23, p.c("navy", 0), p.c("navy", 2))
        # Sunlit left bell-sleeve & vertical pleat folds
        cv.vline(gx0 + 1, 8, 22, p.c("navy", 4))
        cv.vline(gx0 + 2, 13, 22, p.c("navy", 1))  # Center pleat seam
        cv.vline(gx0 + 3, 8, 22, p.c("navy", 3))
        # Wide academic bell-sleeve cuff notches at y=16..17
        cv.px(gx0, 17, p.c("yellow", 4))
        cv.px(gx0 + 4, 17, p.c("yellow", 3))

        # Iconic Gold Academic V-Stole / Trim (금색 학위 스톨 배색, y=7..16)
        cv.vline(gx0 + 1, 7, 14, p.c("yellow", 5))
        cv.vline(gx0 + 3, 7, 14, p.c("yellow", 4))
        cv.px(mid, 8, hood_col)
        cv.px(mid, 9, p.c("yellow", 5))
        cv.px(gx0 + 1, 15, p.c("orange", 4))
        cv.px(gx0 + 3, 15, p.c("orange", 4))
        # Gold bottom hem stripe at y=22
        cv.hline(gx0 + 1, gx0 + 3, 22, p.c("yellow", 4))

    # 4) Right-Side 3-Tiered Oak & Steel Display Shelf (x=32..46, y=4..29)
    # Dark-steel side uprights + 3 warm maple 3/4 shelves
    cv.box(32, 5, 46, 28, p.c("kuro", 0), p.c("wood", 2))
    cv.vline(32, 5, 28, p.c("steel", 3))
    cv.vline(46, 5, 28, p.c("kuro", 0))

    # Top Shelf 3/4 Surface (x=32..46, y=5..9)
    cv.rect(33, 5, 45, 8, p.c("cedar", 5))
    cv.hline(33, 45, 5, p.c("cedar", 6))
    cv.hline(32, 46, 9, p.c("wood", 1))
    # Two Stacks of Square Mortarboard Caps with Golden Tassels (학사모 스택)
    _draw_mortarboard_cap(cv, p, cx=36, cy=4, stack_count=2)
    _draw_mortarboard_cap(cv, p, cx=42, cy=5, stack_count=2)

    # Middle Shelf 3/4 Surface (x=33..45, y=12..17) — Diploma Tubes & Extra Mortarboard
    cv.rect(33, 13, 45, 16, p.c("cedar", 4))
    cv.hline(33, 45, 13, p.c("cedar", 5))
    cv.hline(32, 46, 17, p.c("wood", 1))
    # Rolled navy velvet diploma cylinders with gold end-caps & red ribbon (학위기 케이스)
    for dy_t in (13, 15):
        cv.hline(34, 38, dy_t, p.c("navy", 3))
        cv.px(34, dy_t, p.c("yellow", 5))
        cv.px(38, dy_t, p.c("yellow", 4))
        cv.px(36, dy_t, p.c("red", 4))
    # Single featured mortarboard cap on right of mid shelf
    _draw_mortarboard_cap(cv, p, cx=42, cy=13, stack_count=1)

    # Lower Basket / Display Bin (x=33..45, y=18..28) — Two Lush Graduation Flower Bouquets!
    cv.rect(33, 22, 45, 27, p.c("cedar", 4))
    cv.hline(33, 45, 27, p.c("wood", 2))
    # Bouquet 1 (left, x=33..38, y=18..26): Cream/pink kraft wrap + sunflowers & roses
    _draw_flower_bouquet(
        cv, p, bx0=33, by0=18,
        wrap_hi=p.c("cream", 6), wrap_lo=p.c("cream", 4),
        ribbon_col=p.c("red", 4),
        bloom_a=p.c("yellow", 5), bloom_b=p.c("pink", 4),
    )
    # Bouquet 2 (right, x=40..45, y=19..27): Sky-blue/white wrap + coral/crimson carnations
    _draw_flower_bouquet(
        cv, p, bx0=40, by0=19,
        wrap_hi=p.c("glass", 6), wrap_lo=p.c("coolwhite", 4),
        ribbon_col=p.c("blue", 4),
        bloom_a=p.c("pink", 5), bloom_b=p.c("orange", 5),
    )

    return cv.to_image()


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("mc-ogv2-tiered-lecture-arc.png", (64, 32), build_tiered_lecture_arc(pal)),
        ("mc-ogv2-smart-e-podium.png", (48, 32), build_smart_e_podium(pal)),
        ("mc-ogv2-seminar-u-table.png", (64, 48), build_seminar_u_table(pal)),
        ("mc-ogv2-campus-goods-display.png", (48, 48), build_campus_goods_display(pal)),
        ("mc-ogv2-cert-kiosk-duo.png", (32, 32), build_cert_kiosk_duo(pal)),
        ("mc-ogv2-grad-gown-rack.png", (48, 32), build_grad_gown_rack(pal)),
    ]

    print("| Sprite | Size | Opaque | Colors | pv | av | pure_black | pixel_sha256 | file_sha256 | Status |")
    print("|---|---:|---:|---:|---:|---:|---:|---|---|---|")
    all_ok = True
    for fname, expected_sz, img in specs:
        assert img.size == expected_sz, f"{fname}: expected {expected_sz}, got {img.size}"
        out_path = OUT_DIR / fname
        img.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        fsha = _file_sha256(out_path)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"| `{fname}` | `{rep.width}x{rep.height}` | {rep.opaque_pixels} | "
            f"{rep.unique_colors} | {rep.palette_violations} | {rep.alpha_violations} | "
            f"{rep.pure_black_pixels} | `{rep.pixel_sha256}` | `{fsha}` | {status} |"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
