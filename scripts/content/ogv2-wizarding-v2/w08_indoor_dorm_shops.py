#!/usr/bin/env python3
"""OGv2 Wizarding World v2 — Worker WZ-W8: Indoor Dorm, Common Room, Sweetshop & Wizard Tavern.

Pure 1-Pass generation of 8 16px-grid 3/4 top-down RPG indoor furniture sprites for `wizarding_world`
locked strictly to `harness/object-gen-v2/palettes/fable-city.json`
(pv=0, av=0, pure_black=0, binary alpha, transparent outer silhouette, zero text/letters):
  1. wz-v2-in-plush-sofa.png      (48x32, 3x2) - House Common Room Chesterfield Sofa
  2. wz-v2-in-wizard-chess.png    (32x32, 2x2) - Magical Wizard's Chess Table
  3. wz-v2-in-steamer-trunk.png   (32x32, 2x2) - Hogwarts Student Brass-Bound Steamer Trunk
  4. wz-v2-in-mirror-erised.png   (32x48, 2x3) - Towering Ornate Gold-Gilded Gothic Enchanted Mirror
  5. wz-v2-in-candy-shelves.png   (48x48, 3x3) - Honeydukes Colorful Sweetshop Wall Shelving
  6. wz-v2-in-candy-table.png     (48x32, 3x2) - Honeydukes Center Display Table
  7. wz-v2-in-butterbeer-bar.png  (48x48, 3x3) - Three Broomsticks Wizard Tavern Bar Counter
  8. wz-v2-in-tavern-booth.png    (48x32, 3x2) - Cozy Three Broomsticks Tavern Table & Benches
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = col


def draw_butterbeer_mug(cv: Canvas, x: int, y: int, handle_side: str = "right") -> None:
    """Draw a 5x7 frothy golden butterbeer tankard at top-left (x, y) (body w=4, handle=1)."""
    bx = x if handle_side == "right" else x + 1
    hx = bx + 4 if handle_side == "right" else x
    # Handle
    cv.vline(hx, y + 2, y + 4, c("glass", 4))
    cv.dot(hx, y + 2, c("coolwhite", 4))
    cv.dot(hx, y + 5, c("glass", 2))
    # Fluffy white foam crown (y..y+1)
    cv.hline(bx, bx + 3, y, c("white", 6))
    cv.dot(bx, y, c("cream", 5))
    cv.dot(bx + 3, y, c("cream", 5))
    cv.hline(bx - 1 if handle_side == "right" else bx, bx + 3, y + 1, c("white", 5))
    cv.dot(bx + 1, y + 1, c("white", 6))
    cv.dot(bx + 2, y + 2, c("cream", 6))  # foam drip
    # Golden amber butterbeer body (y+2..y+5)
    for ry in range(y + 2, y + 6):
        cv.dot(bx, ry, c("orange", 4) if ry < y + 5 else c("orange", 3))
        cv.dot(bx + 1, ry, c("yellow", 4) if ry == y + 3 else c("orange", 4))
        cv.dot(bx + 2, ry, c("orange", 3))
        cv.dot(bx + 3, ry, c("orange", 1))
    # Specular glass highlight
    cv.vline(bx + 1, y + 2, y + 4, c("yellow", 5))
    cv.dot(bx + 2, y + 2, c("white", 6))
    # Heavy glass/pewter base (y+6)
    cv.hline(bx, bx + 3, y + 6, c("glass", 2))
    cv.dot(bx + 1, y + 6, c("coolwhite", 4))


def draw_apothecary_jar(
    cv: Canvas, x: int, y: int, w: int, h: int, candy_ramp: str, alt_ramp: str | None = None
) -> None:
    """Draw a sparkling glass candy jar at (x, y) of size w x h."""
    mid = x + w // 2
    # Glass stopper knob at top
    cv.hline(mid - 1, mid, y, c("glass", 6))
    if w >= 5:
        cv.hline(x + 1, x + w - 2, y + 1, c("coolwhite", 4))
        cv.dot(x + 1, y + 1, c("white", 6))
    else:
        cv.hline(x, x + w - 1, y + 1, c("coolwhite", 4))
    # Jar body (y+2 .. y+h-1)
    for ry in range(y + 2, y + h):
        for rx in range(x, x + w):
            is_edge = rx in (x, x + w - 1) or ry == y + h - 1
            if is_edge:
                col = c("glass", 3) if rx == x else c("glass", 2)
                if ry == y + h - 1:
                    col = c("glass", 1)
            else:
                r_use = alt_ramp if (alt_ramp and (rx + ry) % 3 == 0) else candy_ramp
                shade = 4 if rx <= mid else 3
                if ry == y + 2:
                    shade = 5
                elif ry >= y + h - 2:
                    shade = 2
                col = c(r_use, shade)
            cv.dot(rx, ry, col)
    # Glass specular highlight down left side
    if h >= 5 and w >= 4:
        cv.vline(x + 1, y + 2, y + h - 3, c("white", 6))
        cv.dot(x + w - 2, y + h - 2, c("glass", 5))


# ---------------------------------------------------------------------------
# 1. wz-v2-in-plush-sofa.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_plush_sofa() -> Canvas:
    cv = Canvas(48, 32)

    # Soft floor contact shadow (stepped, non-rectangular)
    cv.hline(5, 42, 29, c("pavement", 0))
    cv.hline(4, 9, 28, c("ink", 0))
    cv.hline(21, 26, 28, c("ink", 0))
    cv.hline(38, 43, 28, c("ink", 0))
    cv.hline(7, 40, 30, c("pavement", 1))
    cv.clear(4, 30)
    cv.clear(43, 30)

    # Carved mahogany/dark-oak bun feet (4 feet: front-left, center-support, front-right + side peeks)
    for fx in (5, 22, 39):
        cv.rect(fx, 27, fx + 3, 28, c("darkwood", 2))
        cv.dot(fx, 27, c("wood", 5))
        cv.dot(fx + 1, 27, c("wood", 4))
        cv.dot(fx + 3, 27, c("darkwood", 0))
        cv.hline(fx, fx + 3, 29, c("darkwood", 0))

    # Arched 3-lobe Chesterfield backrest silhouette (x=6..41, y=3..15)
    for x in range(6, 42):
        # 3 gentle camelback lobes across x=6..41
        if x in (6, 41):
            top_y = 6
        elif x in (7, 40):
            top_y = 5
        elif x in (17, 18, 29, 30):
            top_y = 4
        else:
            top_y = 3
        # Soft contour at crest
        cv.dot(x, top_y, c("maple", 1) if x < 34 else c("maple", 0))
        # Top thickness plane of the plush rolled backrest (3/4 top visibility!)
        cv.dot(x, top_y + 1, c("red", 4) if x < 28 else c("maple", 4))
        cv.dot(x, top_y + 2, c("maple", 4) if x < 34 else c("maple", 3))
        # Gold piping tracing the front crest seam of the backrest
        cv.dot(x, top_y + 3, c("yellow", 4) if x % 2 == 0 else c("yellow", 3))
        # Front vertical tufted velvet plane of backrest (down to y=15)
        for y in range(top_y + 4, 16):
            base = 3 if y < 11 else 2
            if x > 35:
                base = max(1, base - 1)
            cv.dot(x, y, c("maple", base))

    # Outer side edges of backrest
    cv.vline(6, 6, 14, c("maple", 0))
    cv.vline(41, 6, 14, c("maple", 0))

    # Deep Chesterfield diamond button-tufting on backrest (x=9..38, y=7..14)
    for ty_row, offset in ((8, 0), (11, 2), (13, 0)):
        for tx in range(9 + offset, 39, 4):
            # Diamond fold shadow lines around button
            cv.dot(tx - 1, ty_row - 1, c("maple", 1))
            cv.dot(tx + 1, ty_row - 1, c("maple", 1))
            cv.dot(tx - 1, ty_row + 1, c("maple", 1))
            cv.dot(tx + 1, ty_row + 1, c("maple", 0))
            # Puff highlight above/left of diamond
            if ty_row <= 11:
                cv.dot(tx, ty_row - 1, c("red", 3))
            # Deep button & gold/brass tuft stud
            cv.dot(tx, ty_row, c("yellow", 3) if (tx + ty_row) % 3 == 0 else c("maple", 0))

    # Seat cushion 3/4 horizontal top plane (x=8..39, y=14..20) — 3 plush cushions
    cv.rect(8, 14, 39, 20, c("maple", 3))
    # Back crease shadow where backrest meets seat
    cv.hline(8, 39, 14, c("maple", 1))
    cv.hline(8, 39, 15, c("maple", 2))
    # 3 cushion puffs (x=9..18, x=19..28, x=29..38)
    for cx0, cx1 in ((9, 17), (19, 28), (30, 38)):
        cv.rect(cx0 + 1, 16, cx1 - 1, 19, c("maple", 4))
        cv.hline(cx0 + 2, cx1 - 2, 17, c("red", 3))
        cv.hline(cx0 + 2, cx1 - 3, 18, c("red", 4))
        # Gold piping along front lip of each seat cushion (y=20)
        cv.hline(cx0, cx1, 20, c("yellow", 3))
        cv.hline(cx0 + 1, cx1 - 2, 20, c("yellow", 4))
        # Cushion front thickness face (y=21..22)
        cv.hline(cx0, cx1, 21, c("maple", 2))
        cv.hline(cx0, cx1, 22, c("maple", 1))

    # Deep cushion divider seams
    for sx in (18, 29):
        cv.vline(sx, 14, 22, c("maple", 0))

    # Two plump amber/gold house throw pillows nestled in left & right corners (y=10..17)
    # Left pillow (x=9..15, y=10..17)
    for py in range(10, 18):
        for px in range(9, 16):
            dist = abs(px - 12) + abs(py - 13.5)
            if dist <= 4.6:
                if px == 9 or py == 10:
                    col = c("yellow", 4)
                elif dist >= 3.7:
                    col = c("orange", 2) if px > 12 or py > 14 else c("orange", 3)
                elif px <= 12 and py <= 13:
                    col = c("yellow", 5)
                else:
                    col = c("orange", 4)
                cv.dot(px, py, col)
    # Left pillow diagonal crimson stripe & corner tassels + cast shadow
    cv.line(10, 14, 14, 11, c("red", 3))
    cv.dot(9, 11, c("yellow", 5))
    cv.dot(15, 16, c("red", 2))
    cv.hline(10, 15, 18, c("maple", 1))

    # Right pillow (x=32..38, y=10..17)
    for py in range(10, 18):
        for px in range(32, 39):
            dist = abs(px - 35) + abs(py - 13.5)
            if dist <= 4.6:
                if px == 32 or py == 10:
                    col = c("yellow", 4)
                elif dist >= 3.7:
                    col = c("orange", 2) if px > 35 or py > 14 else c("orange", 3)
                elif px <= 35 and py <= 13:
                    col = c("yellow", 5)
                else:
                    col = c("orange", 4)
                cv.dot(px, py, col)
    cv.line(33, 11, 37, 14, c("red", 3))
    cv.dot(38, 11, c("yellow", 5))
    cv.dot(32, 16, c("red", 2))
    cv.hline(32, 37, 18, c("maple", 1))

    # Outward-curling rolled Chesterfield arms (3/4 cylindrical top + front spiral scroll)
    # Left rolled arm (x=2..9, y=9..23)
    cv.rect(3, 10, 8, 22, c("maple", 2))
    cv.hline(4, 8, 9, c("maple", 1))  # top contour
    cv.vline(2, 12, 19, c("maple", 0))  # outer curved contour
    cv.vline(3, 11, 20, c("maple", 3))
    # Top cylindrical plane of left arm (y=10..14)
    cv.rect(4, 10, 8, 14, c("maple", 4))
    cv.hline(4, 7, 11, c("red", 4))
    cv.hline(4, 7, 12, c("red", 3))
    cv.vline(8, 11, 18, c("maple", 1))  # inner arm shadow
    # Front scroll face of left arm (y=15..22, x=3..8) with brass nailhead spiral
    cv.ellipse_fill(5.5, 18.0, 2.8, 3.2, c("maple", 2))
    cv.ellipse_fill(5.5, 18.0, 1.8, 2.0, c("maple", 3))
    for nx, ny in ((4, 16), (6, 15), (7, 17), (7, 19), (5, 20), (4, 19)):
        cv.dot(nx, ny, c("yellow", 3))
    cv.dot(5, 17, c("yellow", 4))

    # Right rolled arm (x=38..45, y=9..23)
    cv.rect(39, 10, 44, 22, c("maple", 2))
    cv.hline(39, 43, 9, c("maple", 0))
    cv.vline(45, 12, 19, c("maple", 0))
    cv.vline(44, 11, 20, c("maple", 1))
    # Top cylindrical plane of right arm (y=10..14)
    cv.rect(39, 10, 43, 14, c("maple", 3))
    cv.hline(40, 42, 11, c("maple", 4))
    cv.hline(40, 42, 12, c("red", 3))
    cv.vline(39, 11, 18, c("maple", 1))
    # Front scroll face of right arm (y=15..22, x=39..44) with brass nailhead spiral
    cv.ellipse_fill(41.5, 18.0, 2.8, 3.2, c("maple", 1))
    cv.ellipse_fill(41.5, 18.0, 1.8, 2.0, c("maple", 2))
    for nx, ny in ((40, 16), (42, 15), (43, 17), (43, 19), (41, 20), (40, 19)):
        cv.dot(nx, ny, c("yellow", 3))
    cv.dot(41, 17, c("yellow", 4))

    # Front tufted skirt / apron & dark-oak base rail (x=4..43, y=23..26)
    cv.rect(4, 23, 43, 25, c("maple", 2))
    cv.hline(4, 43, 23, c("maple", 1))
    for kx in range(6, 42, 3):
        cv.dot(kx, 24, c("maple", 0))
        cv.dot(kx + 1, 24, c("maple", 3))
    # Brass nailhead trim line & carved oak plinth rail
    for kx in range(5, 43, 2):
        cv.dot(kx, 25, c("yellow", 3))
    cv.hline(4, 43, 26, c("darkwood", 2))
    cv.hline(5, 38, 26, c("wood", 3))
    cv.dot(4, 26, c("darkwood", 0))
    cv.dot(43, 26, c("darkwood", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. wz-v2-in-wizard-chess.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_wizard_chess() -> Canvas:
    cv = Canvas(32, 32)

    # Soft floor contact shadows under legs & stretcher
    cv.hline(5, 9, 29, c("ink", 0))
    cv.hline(22, 26, 29, c("ink", 0))
    cv.hline(8, 23, 27, c("pavement", 1))
    cv.hline(6, 25, 30, c("pavement", 0))
    cv.clear(6, 30)
    cv.clear(25, 30)

    # Recessed back oak legs (x=8..9 and x=22..23, y=22..26)
    for lx in (8, 22):
        cv.rect(lx, 22, lx + 1, 26, c("darkwood", 1))
        cv.vline(lx, 22, 25, c("darkwood", 2))

    # H-stretcher crossbar connecting legs underneath (y=25..26)
    cv.hline(7, 24, 25, c("wood", 3))
    cv.hline(7, 24, 26, c("darkwood", 1))
    # Turned central finial on stretcher
    cv.rect(15, 23, 16, 26, c("wood", 4))
    cv.dot(15, 24, c("yellow", 3))

    # Front carved oak legs (x=5..7 and x=24..26, y=21..29)
    for lx in (5, 24):
        cv.rect(lx, 21, lx + 2, 28, c("wood", 2))
        cv.vline(lx, 21, 27, c("wood", 4))
        cv.vline(lx + 2, 21, 28, c("darkwood", 0))
        # Turned leg ring moldings + brass toe ferrule
        cv.hline(lx, lx + 1, 24, c("wood", 5))
        cv.hline(lx, lx + 1, 28, c("yellow", 2))
        cv.hline(lx, lx + 2, 29, c("darkwood", 0))

    # Carved Gothic oak front apron (x=5..26, y=19..22)
    cv.rect(5, 19, 26, 21, c("wood", 2))
    cv.hline(5, 26, 19, c("darkwood", 1))
    cv.vline(5, 19, 21, c("darkwood", 0))
    cv.vline(26, 19, 21, c("darkwood", 0))
    # Recessed dark panels + central golden crest medallion
    cv.rect(8, 20, 13, 21, c("darkwood", 2))
    cv.rect(18, 20, 23, 21, c("darkwood", 2))
    cv.rect(14, 19, 17, 21, c("yellow", 3))
    cv.dot(15, 20, c("yellow", 5))
    cv.dot(16, 20, c("orange", 3))

    # Square carved oak tabletop in 3/4 view (x=3..28, y=4..18) with notched corners
    cv.rect(3, 4, 28, 18, c("wood", 4))
    # Chamfered outer corners for silhouette crispness
    for cx, cy in ((3, 4), (28, 4), (3, 18), (28, 18)):
        cv.clear(cx, cy)
    # Outer material-colored oak contours & top-left lighting
    cv.hline(4, 27, 4, c("wood", 1))
    cv.hline(4, 27, 5, c("cedar", 5))
    cv.vline(3, 5, 17, c("wood", 5))
    cv.vline(4, 5, 17, c("cedar", 4))
    cv.vline(28, 5, 17, c("darkwood", 1))
    cv.vline(27, 5, 17, c("wood", 3))
    # Thick front tabletop edge bevel (y=17..18)
    cv.hline(4, 27, 17, c("wood", 3))
    cv.hline(4, 27, 18, c("darkwood", 1))
    # Brass corner inlays on tabletop
    for bx, by in ((4, 5), (27, 5), (4, 17), (27, 17)):
        cv.dot(bx, by, c("yellow", 4))

    # Inner brass fillet framing the marble chessboard (x=7..24, y=5..16)
    cv.rect(7, 5, 24, 16, c("yellow", 2))
    cv.hline(7, 24, 5, c("darkwood", 1))
    cv.vline(7, 5, 16, c("yellow", 3))

    # Alternating Ivory & Slate Marble Chessboard (8x5 foreshortened 2x2 squares: x=8..23, y=6..15)
    for row in range(5):
        for col in range(8):
            sx = 8 + col * 2
            sy = 6 + row * 2
            is_ivory = (row + col) % 2 == 0
            if is_ivory:
                cv.rect(sx, sy, sx + 1, sy + 1, c("cream", 5))
                cv.dot(sx, sy, c("white", 6))
            else:
                cv.rect(sx, sy, sx + 1, sy + 1, c("kawara", 2))
                cv.dot(sx + 1, sy + 1, c("kawara", 1))

    # --- Miniature Sculpted Stone Chess Pieces Ready to Duel ---
    # 1) North Crimson/Ruby Stone Army
    # Tall Red King (x=14..15, y=2..8)
    cv.hline(14, 15, 8, c("maple", 0))
    cv.hline(14, 15, 7, c("red", 2))
    cv.rect(14, 4, 15, 6, c("red", 3))
    cv.vline(14, 4, 6, c("red", 4))
    cv.hline(14, 15, 3, c("yellow", 4))  # golden crown band
    cv.dot(14, 2, c("yellow", 5))  # crown finial

    # Red Queen (x=12..13, y=3..8)
    cv.hline(12, 13, 8, c("maple", 1))
    cv.rect(12, 5, 13, 7, c("red", 3))
    cv.dot(12, 4, c("red", 5))
    cv.dot(13, 4, c("yellow", 4))
    cv.dot(12, 3, c("red", 4))

    # Red Knight on left (x=9..10, y=4..9)
    cv.hline(9, 10, 9, c("maple", 0))
    cv.rect(9, 6, 10, 8, c("red", 2))
    cv.dot(9, 5, c("red", 4))
    cv.dot(10, 5, c("red", 3))  # horse snout facing right/south
    cv.dot(9, 4, c("red", 5))

    # Red Rook on right (x=20..21, y=4..9)
    cv.hline(20, 21, 9, c("maple", 0))
    cv.rect(20, 6, 21, 8, c("red", 2))
    cv.dot(20, 5, c("red", 4))
    cv.dot(21, 5, c("red", 3))
    cv.dot(20, 4, c("red", 4))
    cv.dot(21, 4, c("maple", 2))

    # Forward Dueling Red Pawns (x=11 y=8..10, x=15 y=8..10, x=18 y=7..9)
    for px, py in ((11, 8), (15, 8), (18, 7)):
        cv.dot(px, py + 2, c("maple", 0))
        cv.dot(px, py + 1, c("red", 3))
        cv.dot(px, py, c("red", 5))

    # Magical duel spark between center clashing pawns!
    cv.dot(15, 11, c("teal", 5))
    cv.dot(16, 10, c("yellow", 5))

    # 2) South Sculpted Ivory/White Alabaster Army
    # Forward Dueling White Pawns (x=13 y=10..12, x=16 y=11..13, x=19 y=10..12)
    for px, py in ((13, 10), (16, 11), (19, 10)):
        cv.dot(px, py + 2, c("coolwhite", 1))
        cv.dot(px, py + 1, c("cream", 5))
        cv.dot(px, py, c("white", 6))

    # Tall White King (x=16..17, y=9..15 -> at front rank x=17..18, y=9..15)
    cv.hline(17, 18, 15, c("coolwhite", 0))
    cv.rect(17, 11, 18, 14, c("cream", 5))
    cv.vline(17, 11, 14, c("white", 6))
    cv.vline(18, 12, 14, c("coolwhite", 2))
    cv.hline(17, 18, 10, c("yellow", 4))
    cv.dot(17, 9, c("white", 6))

    # White Queen (x=14..15, y=10..15)
    cv.hline(14, 15, 15, c("coolwhite", 0))
    cv.rect(14, 12, 15, 14, c("cream", 5))
    cv.vline(14, 11, 14, c("white", 6))
    cv.dot(15, 11, c("yellow", 4))
    cv.dot(14, 10, c("white", 6))

    # White Knight & Rook on flanks (x=9..10 y=11..15, x=21..22 y=10..15)
    cv.hline(9, 10, 15, c("coolwhite", 0))
    cv.rect(9, 12, 10, 14, c("coolwhite", 4))
    cv.dot(9, 11, c("white", 6))
    cv.dot(10, 12, c("white", 5))

    cv.hline(21, 22, 15, c("coolwhite", 0))
    cv.rect(21, 12, 22, 14, c("coolwhite", 3))
    cv.vline(21, 11, 14, c("white", 6))
    cv.dot(22, 11, c("cream", 5))

    return cv


# ---------------------------------------------------------------------------
# 3. wz-v2-in-steamer-trunk.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_steamer_trunk() -> Canvas:
    cv = Canvas(32, 32)

    # Soft floor contact shadow
    cv.hline(3, 28, 29, c("ink", 0))
    cv.hline(5, 26, 30, c("pavement", 0))

    # Main Brass-Bound Dark Leather Steamer Trunk (x=3..27, y=12..28)
    # 3/4 Top Lid Plane (x=4..26, y=12..18)
    cv.rect(4, 12, 26, 18, c("cha", 2))
    cv.hline(4, 26, 12, c("darkwood", 1))  # rear lid contour
    cv.vline(3, 13, 27, c("darkwood", 0))  # left trunk contour
    cv.vline(27, 13, 27, c("darkwood", 0))  # right trunk contour
    # Pebble leather sheen on lid top
    for y in range(13, 18):
        for x in range(4, 26):
            if (x + y) % 5 == 0:
                cv.dot(x, y, c("cha", 3))
            elif y >= 16 and (x + y) % 4 == 0:
                cv.dot(x, y, c("darkwood", 2))

    # Front vertical face of trunk (x=4..26, y=19..28)
    cv.rect(4, 19, 26, 28, c("darkwood", 2))
    cv.hline(4, 26, 28, c("darkwood", 0))
    for y in range(20, 27):
        for x in range(4, 26):
            if (x * 3 + y) % 7 == 0:
                cv.dot(x, y, c("cha", 2))
            elif x > 20:
                cv.dot(x, y, c("darkwood", 1))

    # Leather side carrying handles (x=2 and x=28, y=20..24)
    cv.vline(2, 21, 24, c("wood", 2))
    cv.dot(2, 21, c("yellow", 3))
    cv.vline(28, 21, 24, c("darkwood", 1))
    cv.dot(28, 21, c("yellow", 2))

    # Reinforcing horizontal & vertical oak slats across lid & front
    # Horizontal oak rib across lid & front mid-band
    cv.hline(4, 26, 15, c("wood", 4))
    cv.hline(4, 26, 23, c("wood", 3))
    cv.hline(4, 26, 24, c("darkwood", 1))
    # Two vertical front-to-back oak slats (x=8..9 and x=20..21)
    for sx in (8, 20):
        cv.rect(sx, 12, sx + 1, 18, c("wood", 5) if sx == 8 else c("wood", 4))
        cv.vline(sx + 1, 12, 18, c("wood", 3))
        cv.rect(sx, 19, sx + 1, 27, c("wood", 4) if sx == 8 else c("wood", 3))
        cv.vline(sx + 1, 19, 27, c("wood", 2))

    # Lid seam lip & gleaming brass trim band (y=18..19)
    cv.hline(3, 27, 18, c("yellow", 3))
    cv.hline(4, 18, 18, c("yellow", 4))
    cv.hline(4, 26, 19, c("darkwood", 0))

    # Heavy Brass Corner Clasps (all corners of lid & base)
    for bx, by in ((3, 12), (25, 12), (3, 17), (25, 17), (3, 26), (25, 26)):
        cv.rect(bx, by, bx + 2, by + 1, c("yellow", 3))
        cv.dot(bx, by, c("yellow", 5))
        cv.dot(bx + 2, by + 1, c("yellow", 1))

    # Central Brass Lock Escutcheon & Flanking Buckles (y=18..22)
    cv.rect(13, 18, 16, 22, c("yellow", 3))
    cv.rect(13, 18, 15, 20, c("yellow", 4))
    cv.dot(13, 18, c("yellow", 5))
    cv.vline(14, 20, 21, c("darkwood", 0))  # keyhole
    # Flanking brass latch clasps on oak slats
    for lx in (8, 20):
        cv.rect(lx, 18, lx + 1, 21, c("yellow", 4))
        cv.hline(lx, lx + 1, 21, c("yellow", 2))

    # Rolled parchment scroll with red wax seal on rear-left lid (x=4..10, y=10..13)
    cv.rect(5, 10, 10, 12, c("cream", 5))
    cv.hline(5, 10, 10, c("cream", 6))
    cv.hline(5, 10, 12, c("cream", 3))
    cv.dot(4, 11, c("wood", 2))
    cv.dot(11, 11, c("cream", 4))
    cv.rect(7, 10, 8, 12, c("red", 3))  # ribbon & wax seal
    cv.dot(7, 11, c("red", 4))

    # Draped Crimson-and-Gold Striped House Scarf cascading over lid & front (x=5..12, y=13..27)
    # Top diagonal drape (y=13..18)
    for sy in range(13, 19):
        x0 = 6 + (sy - 13) // 3
        x1 = x0 + 4
        stripe_gold = (sy % 3 == 0)
        for sx in range(x0, x1 + 1):
            if stripe_gold:
                col = c("yellow", 4) if sx < x1 else c("orange", 3)
            else:
                col = c("red", 3) if sx == x0 else c("maple", 3)
                if sx == x1:
                    col = c("maple", 1)
            cv.dot(sx, sy, col)
        cv.dot(x1 + 1, sy, c("darkwood", 0))  # cast shadow on lid

    # Hanging front scarf tail (x=7..11, y=19..26) + fringe tassels (y=26..27)
    for sy in range(19, 26):
        stripe_gold = (sy % 3 == 0)
        for sx in range(7, 12):
            if stripe_gold:
                col = c("yellow", 5) if sx <= 8 else c("yellow", 3)
            else:
                col = c("red", 4) if sx == 7 else (c("maple", 3) if sx <= 9 else c("maple", 2))
            cv.dot(sx, sy, col)
        cv.dot(12, sy, c("darkwood", 0))  # drop shadow on trunk front
    # Fringe tassels at bottom of scarf (y=26..27)
    for tx in (7, 9, 11):
        cv.dot(tx, 26, c("yellow", 4))
        cv.dot(tx, 27, c("orange", 3))
    for tx in (8, 10):
        cv.dot(tx, 26, c("maple", 1))

    # Perched Domed Brass Owl Cage on right half of trunk lid (x=16..26, y=2..16)
    # Cast shadow on trunk lid
    cv.ellipse_fill(21.5, 15.5, 5.2, 1.8, c("darkwood", 0))
    # Brass circular cage pan base (x=17..25, y=13..15)
    cv.rect(17, 13, 25, 15, c("yellow", 2))
    cv.hline(17, 25, 13, c("yellow", 4))
    cv.hline(18, 24, 15, c("orange", 1))

    # Dark interior backing inside dome so white owl pops crisply
    for cy in range(4, 13):
        for cx in range(17, 26):
            dx = (cx - 21.0) / 4.3
            dy = (cy - 9.0) / 5.2 if cy < 9 else 0.0
            if (cy >= 8 and 17 <= cx <= 25) or (dx * dx + dy * dy <= 1.0):
                cv.dot(cx, cy, c("ink", 0))

    # Snowy White Owl perched inside cage (x=19..23, y=6..12)
    cv.hline(18, 24, 11, c("wood", 4))  # wooden perch bar
    cv.rect(19, 7, 22, 11, c("white", 5))
    cv.rect(20, 6, 22, 9, c("white", 6))  # snowy head & breast
    cv.vline(23, 8, 11, c("coolwhite", 3))  # folded wing shadow with dark speckles
    cv.dot(22, 9, c("stone", 2))
    cv.dot(20, 10, c("coolwhite", 4))
    # Owl amber eyes & tiny beak
    cv.dot(20, 7, c("orange", 4))
    cv.dot(22, 7, c("orange", 4))
    cv.dot(21, 8, c("yellow", 2))

    # Domed brass cage wire arch & bars (x=16..26, y=3..13)
    # Top hanging brass ring (x=20..22, y=1..2)
    cv.hline(20, 22, 1, c("yellow", 4))
    cv.dot(20, 2, c("yellow", 5))
    cv.dot(22, 2, c("yellow", 2))
    # Outer arch silhouette
    cv.hline(19, 23, 3, c("yellow", 4))
    cv.dot(18, 4, c("yellow", 5))
    cv.dot(24, 4, c("yellow", 3))
    cv.dot(17, 5, c("yellow", 4))
    cv.dot(25, 5, c("yellow", 2))
    cv.vline(17, 6, 13, c("yellow", 4))
    cv.vline(25, 6, 13, c("yellow", 2))
    # Vertical & horizontal brass cage wires (thin highlights)
    for wx in (19, 21, 23):
        cv.dot(wx, 4, c("yellow", 3))
        cv.dot(wx, 5, c("yellow", 3))
        cv.dot(wx, 12, c("yellow", 3))
    cv.hline(17, 25, 9, c("yellow", 3))
    cv.dot(21, 9, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. wz-v2-in-mirror-erised.png (32x48, 2x3, north-wall prop)
# ---------------------------------------------------------------------------
def build_mirror_erised() -> Canvas:
    cv = Canvas(32, 48)

    # Soft grounding shadow under plinth & claw feet
    cv.hline(3, 28, 46, c("ink", 0))
    cv.hline(4, 9, 47, c("pavement", 0))
    cv.hline(22, 27, 47, c("pavement", 0))

    # Soaring Pointed-Arch Golden Gothic Frame (x=5..26, y=1..42)
    # Central spire finial (x=15..16, y=1..4)
    cv.vline(15, 1, 3, c("yellow", 5))
    cv.vline(16, 1, 3, c("yellow", 3))
    cv.hline(14, 17, 3, c("yellow", 4))
    cv.dot(14, 2, c("cream", 6))

    # Pointed Gothic Arch Pediment & Scrollwork Crown (y=4..17)
    for y in range(4, 18):
        half_w = min(11, 2 + int((y - 3) * 0.82))
        x0 = 15 - half_w
        x1 = 16 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = c("yellow", 1) if x > 16 else c("yellow", 2)
            elif x == x0 + 1:
                col = c("yellow", 5)  # crisp left 3/4 bevel catchlight
            elif x == x1 - 1:
                col = c("orange", 2)
            else:
                col = c("yellow", 3) if (x + y) % 2 == 0 else c("orange", 3)
            cv.dot(x, y, col)

    # Side Gothic Pinnacles / Finials flanking the arch (x=4..6 and x=25..27, y=10..17)
    for sx, light in ((5, True), (26, False)):
        cv.dot(sx, 10, c("yellow", 5) if light else c("yellow", 4))
        cv.vline(sx, 11, 16, c("yellow", 4) if light else c("yellow", 3))
        cv.vline(sx - 1 if light else sx + 1, 13, 16, c("yellow", 2) if light else c("yellow", 0))

    # Decorative Baroque Filigree & Central Enchanted Gem Rosette in Pediment (y=5..11, ZERO text!)
    # Symmetric golden acanthus scrollwork curls
    cv.ellipse_fill(15.5, 7.5, 2.2, 2.2, c("yellow", 5))
    cv.rect(15, 7, 16, 8, c("teal", 4))  # cabochon jewel center
    cv.dot(15, 7, c("glass", 6))
    # Filigree curls left & right (purely ornamental scrollwork)
    for dx in (-4, -3, 3, 4):
        cv.dot(15 + dx, 8, c("yellow", 5))
        cv.dot(16 + dx, 9, c("yellow", 1))
    for dx in (-6, -5, 5, 6):
        cv.dot(15 + dx, 11, c("yellow", 5))
        cv.dot(16 + dx, 12, c("orange", 1))
    # Decorative beaded arch molding (pure dots every 2px along arch curve)
    for bx, by in ((11, 10), (13, 9), (18, 9), (20, 10), (9, 13), (22, 13)):
        cv.dot(bx, by, c("cream", 6))

    # Rectangular Lower Frame & Fluted Golden Pilasters (x=5..26, y=17..41)
    cv.rect(5, 17, 26, 41, c("yellow", 3))
    # Outer material-colored contours & 3/4 left depth plane
    cv.vline(4, 16, 41, c("yellow", 2))  # 3/4 left side thickness visible!
    cv.vline(5, 16, 41, c("yellow", 5))  # bright front-left corner arris
    cv.vline(26, 16, 41, c("yellow", 0))  # dark antique-gold right contour
    # Fluted column shafts on left (x=5..8) and right (x=23..26)
    for y in range(18, 39):
        cv.dot(6, y, c("orange", 2) if y % 2 == 0 else c("yellow", 2))
        cv.dot(7, y, c("yellow", 4))
        cv.dot(8, y, c("yellow", 1))  # inner molding shadow
        cv.dot(23, y, c("yellow", 4))  # inner right molding catchlight!
        cv.dot(24, y, c("yellow", 3) if y % 2 == 0 else c("orange", 2))
        cv.dot(25, y, c("orange", 1))
    # Pilaster capitals (y=16..17) & bases (y=39..40)
    for px0 in (5, 23):
        cv.rect(px0, 16, px0 + 3, 17, c("yellow", 4))
        cv.hline(px0, px0 + 3, 17, c("orange", 2))
        cv.rect(px0, 39, px0 + 3, 40, c("yellow", 4))
        cv.hline(px0, px0 + 3, 40, c("yellow", 1))

    # Shimmering Pale-Silver / Blue Enchanted Glass Surface (x=9..22, y=11..40, pointed arch top)
    for y in range(11, 41):
        if y < 18:
            half_g = min(7, 1 + int((y - 10) * 0.95))
            gx0 = max(9, 15 - half_g)
            gx1 = min(22, 16 + half_g)
        else:
            gx0, gx1 = 9, 22
        for x in range(gx0, gx1 + 1):
            # Deep 3/4 recessed frame shadow along top & left of glass
            if x == gx0 or y == 11 or (y < 18 and x == gx0 + 1):
                col = c("glass", 1)
            elif x == gx0 + 1 or y == 12:
                col = c("glass", 2)
            else:
                # Ethereal silver-blue gradient + diagonal crystalline reflection bands
                diag = (x + y * 0.75) % 9.0
                if y >= 36:
                    # Silvery mist pooling at bottom of glass
                    col = c("coolwhite", 4) if (x + y) % 2 == 0 else c("glass", 5)
                elif 2.0 <= diag <= 3.3:
                    col = c("white", 6) if diag < 2.6 else c("coolwhite", 5)
                elif 5.5 <= diag <= 6.8:
                    col = c("glass", 6)
                elif y < 22:
                    col = c("glass", 4) if (x + y) % 3 != 0 else c("coolwhite", 3)
                else:
                    col = c("glass", 5) if (x + y) % 2 == 0 else c("coolwhite", 4)
            cv.dot(x, y, col)

    # Subtle enchanted starlight sparkles & ethereal silver wisps inside glass
    for sx, sy in ((13, 16), (18, 21), (12, 27), (19, 32), (15, 24)):
        cv.dot(sx, sy, c("white", 6))
        cv.dot(sx + 1, sy, c("teal", 5))
    cv.dot(15, 23, c("white", 6))
    cv.dot(15, 25, c("glass", 6))
    cv.hline(10, 21, 40, c("yellow", 4))  # bottom inner frame sill catching light

    # Projecting 3/4 Gilded Plinth Ledge & Lion-Paw Feet (x=3..28, y=41..45)
    # 3/4 horizontal top plane of base plinth (y=41..42)
    cv.hline(4, 27, 41, c("yellow", 5))
    cv.hline(3, 28, 42, c("yellow", 4))
    cv.dot(28, 42, c("yellow", 1))
    # Front molded plinth apron (y=43..44) with recessed arch center
    cv.rect(3, 43, 28, 44, c("yellow", 2))
    cv.hline(4, 26, 43, c("orange", 3))
    # Clear center under-arch cutout at y=45 so lion-paw feet silhouette cleanly
    cv.rect(10, 44, 21, 45, c("ink", 0))
    cv.hline(11, 20, 45, (0, 0, 0, 0))
    for cx in range(11, 21):
        cv.clear(cx, 45)
    # Sculpted Gilded Lion-Paw Feet (x=3..9 and x=22..28, y=43..45)
    for fx in (3, 22):
        cv.rect(fx, 43, fx + 6, 45, c("yellow", 3))
        cv.hline(fx, fx + 5, 43, c("yellow", 4))
        cv.hline(fx, fx + 6, 45, c("yellow", 1))
        # Three sculpted golden claw toes
        for toe in (fx + 1, fx + 3, fx + 5):
            cv.dot(toe, 44, c("yellow", 5))
            cv.dot(toe, 45, c("orange", 3))

    return cv


# ---------------------------------------------------------------------------
# 5. wz-v2-in-candy-shelves.png (48x48, 3x3, north-wall prop)
# ---------------------------------------------------------------------------
def build_candy_shelves() -> Canvas:
    cv = Canvas(48, 48)

    # Soft grounding shadow under hutch feet
    cv.hline(3, 44, 46, c("ink", 0))
    cv.hline(5, 42, 47, c("pavement", 0))
    for cx in range(12, 36):
        cv.clear(cx, 47)

    # --- Upper Pastel-Mint & Cream Shelving Hutch (x=4..43, y=2..30) ---
    # Scalloped Victorian Crown Cornice (x=3..44, y=2..8)
    for x in range(4, 44):
        dist_mid = abs(x - 23.5)
        top_y = 2 if dist_mid < 6 else (3 if dist_mid < 13 else 4)
        cv.dot(x, top_y, c("teal", 1))  # soft mint-dark top contour
        cv.dot(x, top_y + 1, c("teal", 5) if x < 30 else c("teal", 4))
        for y in range(top_y + 2, 7):
            cv.dot(x, y, c("teal", 4) if x < 35 else c("teal", 3))
    # Decorative turned mint finials at left, apex, right
    for fx, fy in ((4, 2), (23, 1), (24, 1), (43, 2)):
        cv.dot(fx, fy, c("cream", 6))
        cv.dot(fx, fy + 1, c("yellow", 4))
    # Decorative peppermint swirl medallion in center cornice (ZERO text!)
    cv.ellipse_fill(23.5, 4.5, 2.6, 1.8, c("cream", 6))
    cv.dot(23, 4, c("pink", 4))
    cv.dot(24, 5, c("pink", 4))
    cv.dot(22, 5, c("pink", 3))
    cv.dot(25, 4, c("pink", 3))

    # Striped Pink-and-Cream Scalloped Awning Valance Trim (y=7..8, x=4..43)
    for x in range(4, 44):
        is_pink = (x // 2) % 2 == 0
        cv.dot(x, 7, c("pink", 4) if is_pink else c("cream", 6))
        if x % 2 == 0:
            cv.dot(x, 8, c("pink", 3) if is_pink else c("cream", 4))
        else:
            cv.dot(x, 8, c("teal", 2))

    # Cream Beadboard Interior Backwall (x=6..41, y=9..29)
    for y in range(9, 30):
        for x in range(6, 42):
            if y in (9, 18):
                col = c("cream", 2)  # under-shelf shadow
            elif x % 3 == 0:
                col = c("cream", 4)
            else:
                col = c("cream", 5) if y % 2 == 0 else c("kinari", 4)
            cv.dot(x, y, col)

    # Pastel-Mint Side Pilasters of Upper Hutch (x=4..5 and x=42..43, y=7..30)
    cv.vline(3, 7, 30, c("teal", 1))
    cv.vline(4, 7, 30, c("teal", 5))
    cv.vline(5, 7, 30, c("teal", 3))
    cv.vline(42, 7, 30, c("teal", 4))
    cv.vline(43, 7, 30, c("teal", 2))
    cv.vline(44, 7, 30, c("teal", 0))

    # --- Shelf 1 Candy Jars & Lollipops (y=9..15, resting on shelf y=16..17) ---
    draw_apothecary_jar(cv, 7, 9, 5, 7, "pink", "white")       # Pink bonbon jar
    draw_apothecary_jar(cv, 13, 10, 5, 6, "orange", "yellow")   # Amber acid-pop jar
    draw_apothecary_jar(cv, 19, 9, 5, 7, "teal", "green")       # Mint humbug jar
    # Striped Lollipop Display Stand (x=26..34, y=9..15)
    cv.rect(27, 14, 33, 15, c("cream", 6))
    cv.hline(27, 33, 15, c("pink", 3))
    for lx, ly, r1, r2 in (
        (27, 10, "pink", "white"),
        (29, 9, "yellow", "red"),
        (31, 9, "teal", "cream"),
        (33, 10, "orange", "pink"),
    ):
        cv.vline(lx, ly + 2, 13, c("white", 6))  # stick
        cv.rect(lx - 1, ly, lx + 1, ly + 1, c(r1, 4))
        cv.dot(lx, ly, c(r2, 5))
        cv.dot(lx - 1, ly + 1, c(r2, 5))
    draw_apothecary_jar(cv, 36, 9, 5, 7, "red", "pink")         # Ruby raspberry jar

    # Shelf 1 Plank (y=16..17)
    cv.hline(5, 42, 16, c("cream", 6))
    cv.hline(5, 42, 17, c("teal", 3))

    # --- Shelf 2 Stacked Gold-Trimmed Chocolate Frog Boxes & Sweet Jars (y=18..25) ---
    # Stacked Pentagonal/Royal Chocolate Frog Boxes (x=7..17, y=19..25)
    for bx, by in ((7, 22), (12, 22), (9, 19)):
        cv.rect(bx, by, bx + 4, by + 3, c("navy", 2))
        cv.hline(bx + 1, bx + 3, by, c("yellow", 4))       # gold top rim
        cv.vline(bx, by + 1, by + 3, c("yellow", 4))       # gold left trim
        cv.vline(bx + 4, by + 1, by + 3, c("yellow", 2))   # gold right trim
        cv.hline(bx, bx + 4, by + 3, c("yellow", 3))       # gold base trim
        cv.dot(bx + 2, by + 1, c("yellow", 5))             # gold star crest
        cv.dot(bx + 2, by + 2, c("maple", 3))

    # Wide Rainbow Jellybean Bell Jar (x=19..24, y=19..25)
    draw_apothecary_jar(cv, 19, 19, 6, 7, "yellow", "pink")
    cv.dot(21, 22, c("green", 4))
    cv.dot(22, 23, c("blue", 4))
    cv.dot(20, 24, c("red", 4))

    # Pastel Pink Ribboned Sweet Box Stack (x=26..31, y=20..25)
    cv.rect(26, 22, 31, 25, c("pink", 4))
    cv.hline(26, 31, 22, c("pink", 5))
    cv.vline(28, 20, 25, c("yellow", 4))  # gold ribbon
    cv.rect(27, 20, 30, 21, c("cream", 6))
    cv.dot(27, 19, c("pink", 4))  # ribbon bow loops
    cv.dot(29, 19, c("pink", 4))
    cv.dot(28, 20, c("yellow", 5))

    # Feather Sugar Quills in Crystal Vase + Lemon Drop Jar (x=33..41, y=18..25)
    cv.rect(33, 22, 36, 25, c("glass", 4))
    cv.vline(33, 22, 24, c("white", 6))
    # Delicate pastel sugar quills fanning up
    cv.line(34, 21, 32, 18, c("pink", 5))
    cv.line(34, 21, 34, 18, c("white", 6))
    cv.line(35, 21, 37, 18, c("teal", 5))
    draw_apothecary_jar(cv, 37, 20, 4, 6, "yellow", "orange")

    # Shelf 2 Plank (y=26)
    cv.hline(5, 42, 26, c("cream", 6))

    # --- Projecting 3/4 Countertop Ledge & Lower Mint-and-Cream Hutch (x=2..45, y=27..45) ---
    # 3/4 Horizontal Cream Countertop Plane (x=2..45, y=28..32)
    cv.rect(2, 28, 45, 32, c("cream", 5))
    cv.hline(3, 44, 28, c("cream", 4))
    cv.hline(2, 45, 29, c("cream", 6))
    cv.dot(2, 28, (0, 0, 0, 0))
    cv.dot(45, 28, (0, 0, 0, 0))
    cv.clear(2, 28)
    cv.clear(45, 28)
    # Countertop treats: left glass cake dome (x=7..12, y=26..31), center brass candy scale (x=21..26), right candy jar (x=35..40)
    cv.ellipse_fill(9.5, 28.5, 2.6, 2.2, c("glass", 5))
    cv.rect(8, 29, 11, 30, c("pink", 4))  # pink iced cake inside dome
    cv.hline(7, 12, 31, c("white", 6))
    cv.dot(9, 26, c("white", 6))
    # Brass candy scale (x=21..26, y=26..31)
    cv.rect(23, 27, 24, 31, c("yellow", 3))
    cv.hline(21, 26, 28, c("yellow", 4))
    cv.hline(20, 22, 29, c("yellow", 5))  # left pan with pink sweets
    cv.dot(21, 28, c("pink", 4))
    cv.hline(25, 27, 29, c("yellow", 5))  # right brass weight pan
    cv.hline(22, 25, 31, c("yellow", 2))
    # Mini teal/pink sweet jar on right counter
    draw_apothecary_jar(cv, 36, 26, 4, 6, "pink", "teal")

    # Molded Mint-Green Counter Edge Lip (y=33..34, x=2..45)
    cv.hline(2, 45, 33, c("teal", 5))
    cv.hline(2, 45, 34, c("teal", 2))
    cv.dot(2, 33, c("teal", 1))
    cv.dot(45, 33, c("teal", 0))

    # Lower Cabinet Body (x=3..44, y=35..45)
    cv.rect(3, 35, 44, 44, c("teal", 3))
    cv.vline(3, 35, 45, c("teal", 1))
    cv.vline(4, 35, 44, c("teal", 4))
    cv.vline(44, 35, 45, c("teal", 0))

    # Row of 3 Cream Apothecary Drawers (y=35..38) + 3 Wainscoting Cabinet Doors (y=40..43)
    for dx0, dx1 in ((6, 16), (19, 28), (31, 41)):
        # Drawer
        cv.rect(dx0, 35, dx1, 38, c("cream", 5))
        cv.hline(dx0, dx1, 35, c("cream", 6))
        cv.hline(dx0, dx1, 38, c("cream", 3))
        mid_d = (dx0 + dx1) // 2
        cv.hline(mid_d - 1, mid_d + 1, 36, c("yellow", 4))
        cv.hline(mid_d - 1, mid_d + 1, 37, c("yellow", 2))
        # Lower Door Panel
        cv.rect(dx0, 40, dx1, 43, c("cream", 4))
        cv.hline(dx0, dx1, 40, c("cream", 5))
        cv.vline(dx0, 40, 43, c("cream", 6))
        cv.dot(dx1 - 1, 41, c("yellow", 4))  # brass knob

    # Scalloped Bracket Feet at Base (y=44..45) with center toe-kick cutout
    cv.hline(4, 43, 44, c("teal", 2))
    cv.rect(3, 44, 10, 45, c("teal", 2))
    cv.rect(37, 44, 44, 45, c("teal", 1))
    cv.hline(3, 10, 45, c("teal", 0))
    cv.hline(37, 44, 45, c("teal", 0))

    return cv


# ---------------------------------------------------------------------------
# 6. wz-v2-in-candy-table.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_candy_table() -> Canvas:
    cv = Canvas(48, 32)

    # Floor contact shadows under legs & under-table basket
    cv.hline(5, 10, 29, c("ink", 0))
    cv.hline(37, 42, 29, c("ink", 0))
    cv.hline(12, 35, 28, c("pavement", 1))
    cv.hline(7, 40, 30, c("pavement", 0))
    for cx in range(13, 35):
        cv.clear(cx, 30)

    # Recessed back legs (x=10..11, x=36..37, y=23..27) + wooden stretcher shelf + wicker sweet basket
    for lx in (10, 36):
        cv.rect(lx, 23, lx + 1, 27, c("cedar", 2))
    cv.hline(8, 39, 26, c("cream", 3))
    cv.hline(8, 39, 27, c("cedar", 2))
    # Woven wicker reserve candy basket under table (x=18..29, y=23..26)
    cv.rect(18, 23, 29, 26, c("straw", 3))
    for bx in range(18, 30):
        for by in range(23, 27):
            if (bx + by) % 2 == 0:
                cv.dot(bx, by, c("straw", 4))
    cv.hline(18, 29, 23, c("pink", 4))  # pink cloth liner peeking out

    # Front Turned Pastel-Cream & Cedar Table Legs (x=5..7 and x=40..42, y=22..29)
    for lx in (5, 40):
        cv.rect(lx, 22, lx + 2, 28, c("cream", 4))
        cv.vline(lx, 22, 28, c("cream", 6))
        cv.vline(lx + 2, 22, 28, c("cream", 1))
        cv.hline(lx, lx + 1, 25, c("teal", 4))  # cheerful mint painted ring
        cv.hline(lx, lx + 2, 29, c("cedar", 1))

    # Cheerful Pink-and-Cream Striped Tablecloth (3/4 Top Plane x=3..44, y=8..18)
    for y in range(8, 19):
        # Taper slightly at rear y=8..10 for true 3/4 perspective!
        inset = 2 if y == 8 else (1 if y == 9 else 0)
        x0, x1 = 3 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            stripe = ((x - 3) // 3) % 2 == 0
            if y == 8:
                col = c("pink", 2) if stripe else c("cream", 3)
            elif y == 18:
                col = c("pink", 5) if stripe else c("white", 6)  # bright front table edge fold!
            else:
                col = c("pink", 4) if stripe else c("cream", 5)
                if x <= 6 and not stripe:
                    col = c("cream", 6)
            cv.dot(x, y, col)
    # Soft side contours on top cloth
    cv.vline(3, 10, 22, c("pink", 1))
    cv.vline(44, 10, 22, c("pink", 1))

    # Draped Scalloped Front Tablecloth Overhang Skirt (x=3..44, y=19..24)
    for x in range(3, 45):
        stripe = ((x - 3) // 3) % 2 == 0
        scallop_bot = 23 if ((x - 3) % 6) in (1, 2, 3, 4) else 22
        for y in range(19, scallop_bot + 1):
            if y == 19:
                col = c("pink", 3) if stripe else c("cream", 4)
            elif y == scallop_bot:
                col = c("yellow", 3)  # gold trim along scalloped hem!
            else:
                col = c("pink", 2) if stripe else c("cream", 3)
            cv.dot(x, y, col)
        # Tiny golden tassel every 6px at scallop valleys
        if ((x - 3) % 6) == 2:
            cv.dot(x, 24, c("yellow", 4))

    # --- Overflowing Sweetshop Props on the 3/4 Table Surface ---
    # 1) Left: Large Footed Crystal Bowl of Every-Flavour Jellybeans (x=6..15, y=7..16)
    cv.ellipse_fill(10.5, 15.8, 4.5, 1.2, c("pink", 2))  # cast shadow on cloth
    cv.rect(9, 14, 12, 15, c("glass", 4))  # crystal stem/foot
    cv.hline(8, 13, 15, c("coolwhite", 5))
    cv.ellipse_fill(10.5, 11.5, 4.6, 2.8, c("glass", 5))
    # Mound of colorful jellybeans inside bowl
    bean_ramps = ("red", "yellow", "green", "teal", "orange", "pink", "blue")
    for by in range(8, 13):
        for bx in range(7, 15):
            if ((bx - 10.5) / 3.9) ** 2 + ((by - 10.5) / 2.4) ** 2 <= 1.0:
                br = bean_ramps[(bx * 5 + by * 3) % len(bean_ramps)]
                cv.dot(bx, by, c(br, 4 if by <= 10 else 3))
    # Crystal bowl rim highlight
    cv.hline(7, 14, 12, c("white", 6))
    cv.dot(6, 11, c("white", 6))
    cv.dot(15, 11, c("glass", 3))

    # 2) Center-Back: Tall Crystal Vase of Pastel Sugar Quills + Two-Tiered Sweet Stand (x=17..28, y=3..14)
    # Sugar Quills Jar (x=17..21, y=3..13)
    cv.rect(18, 9, 21, 13, c("glass", 4))
    cv.vline(18, 9, 12, c("white", 6))
    cv.hline(18, 21, 13, c("glass", 2))
    # Feather sugar quills fanning gracefully upward (y=3..8)
    cv.line(19, 8, 16, 4, c("pink", 4))
    cv.dot(16, 3, c("pink", 5))
    cv.line(19, 8, 19, 3, c("white", 6))
    cv.dot(18, 4, c("cream", 6))
    cv.line(20, 8, 22, 4, c("teal", 5))
    cv.dot(22, 3, c("teal", 4))
    cv.line(20, 8, 23, 6, c("yellow", 5))

    # Two-Tiered Brass & Mint Pastry/Bonbon Stand (x=23..29, y=5..14)
    cv.hline(24, 28, 14, c("yellow", 3))
    cv.vline(26, 6, 14, c("yellow", 4))
    cv.dot(26, 5, c("yellow", 5))  # top ring finial
    # Lower tier plate (y=12) + glazed bonbons (y=10..11)
    cv.hline(23, 29, 12, c("teal", 5))
    cv.hline(24, 28, 13, c("teal", 2))
    for tx, col_r in ((24, "pink"), (26, "wood"), (28, "yellow")):
        cv.dot(tx, 11, c(col_r, 4))
        cv.dot(tx, 10, c("white", 6) if col_r == "pink" else c(col_r, 5))
    # Upper tier plate (y=8) + bonbons (y=7)
    cv.hline(24, 28, 8, c("teal", 5))
    cv.dot(25, 7, c("red", 4))
    cv.dot(27, 7, c("pink", 5))

    # 3) Center-Front: Shallow Dish of Peppermint Swirls & Fizzing Whizbees (x=16..24, y=14..17)
    cv.ellipse_fill(20.0, 15.8, 4.0, 1.6, c("white", 5))
    cv.hline(17, 23, 17, c("coolwhite", 2))
    for px, py, r_name in ((18, 15, "teal"), (20, 15, "pink"), (22, 15, "orange"), (19, 16, "red"), (21, 16, "yellow")):
        cv.dot(px, py, c(r_name, 4))
    cv.dot(17, 15, c("white", 6))

    # 4) Right: Overflowing Stack of Ribboned Sweet Boxes & Gold-Trimmed Chocolate Frog Box (x=30..42, y=6..17)
    # Bottom pastel-mint sweet box with pink satin ribbon (x=30..37, y=12..16)
    cv.rect(30, 12, 37, 16, c("teal", 4))
    cv.hline(30, 37, 12, c("teal", 5))
    cv.hline(30, 37, 16, c("teal", 2))
    cv.vline(37, 12, 16, c("teal", 2))
    cv.vline(33, 12, 16, c("pink", 4))  # vertical ribbon
    cv.hline(30, 37, 14, c("pink", 3))  # horizontal ribbon
    # Upper stacked cream gift box with crimson bow (x=31..36, y=8..11)
    cv.rect(31, 8, 36, 11, c("cream", 6))
    cv.hline(31, 36, 11, c("cream", 4))
    cv.vline(33, 8, 11, c("red", 4))
    cv.dot(32, 7, c("red", 4))  # bow left loop
    cv.dot(34, 7, c("red", 4))  # bow right loop
    cv.dot(33, 8, c("yellow", 4))  # gold bow knot
    # Royal Navy & Gold Chocolate Frog Box beside it (x=37..42, y=10..15)
    cv.rect(37, 11, 41, 15, c("navy", 2))
    cv.hline(38, 40, 10, c("yellow", 4))  # pentagonal peaked lid
    cv.vline(37, 11, 15, c("yellow", 4))
    cv.vline(41, 11, 15, c("yellow", 2))
    cv.hline(37, 41, 15, c("yellow", 3))
    cv.dot(39, 12, c("yellow", 5))
    cv.dot(39, 13, c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 7. wz-v2-in-butterbeer-bar.png (48x48, 3x3, north-wall prop)
# ---------------------------------------------------------------------------
def build_butterbeer_bar() -> Canvas:
    cv = Canvas(48, 48)

    # Grounding shadow under heavy tavern bar plinth & brass footrail
    cv.hline(3, 44, 46, c("ink", 0))
    cv.hline(5, 42, 47, c("pavement", 0))

    # --- Upper Aged-Oak Back-Bar Hutch (x=5..42, y=2..25) ---
    # Stepped Rustic Tavern Cornice (x=4..43, y=2..6)
    for x in range(5, 43):
        top_y = 2 if 15 <= x <= 32 else 3
        cv.dot(x, top_y, c("darkwood", 0))
        cv.dot(x, top_y + 1, c("wood", 5) if x < 34 else c("wood", 4))
        for y in range(top_y + 2, 7):
            cv.dot(x, y, c("wood", 3) if y == 5 else c("darkwood", 2))
    cv.vline(4, 4, 6, c("darkwood", 1))
    cv.vline(43, 4, 6, c("darkwood", 0))
    # Carved golden crossed-broomsticks / wheat emblem on top cornice (ZERO text!)
    cv.line(21, 5, 26, 3, c("yellow", 4))
    cv.line(26, 5, 21, 3, c("cedar", 5))
    cv.dot(23, 4, c("yellow", 5))
    cv.dot(24, 4, c("orange", 4))

    # Dark Aged-Oak Back-Bar Interior & Side Posts (x=5..42, y=7..24)
    cv.rect(5, 7, 42, 24, c("darkwood", 1))
    for y in range(7, 24):
        for x in range(8, 40, 4):
            cv.dot(x, y, c("darkwood", 2))
    # Heavy carved oak outer posts (x=5..7 and x=40..42)
    cv.rect(5, 7, 7, 24, c("wood", 3))
    cv.vline(5, 7, 24, c("darkwood", 0))
    cv.vline(6, 7, 24, c("wood", 4))
    cv.rect(40, 7, 42, 24, c("wood", 2))
    cv.vline(40, 7, 24, c("wood", 3))
    cv.vline(42, 7, 24, c("darkwood", 0))

    # Warm glowing tavern brass wall lanterns on side posts (x=5..7 and x=40..42, y=8..12)
    for lx in (5, 40):
        cv.hline(lx, lx + 2, 8, c("steel", 2))
        cv.rect(lx, 9, lx + 2, 11, c("orange", 4))
        cv.dot(lx + 1, 10, c("yellow", 5))
        cv.hline(lx, lx + 2, 12, c("steel", 1))

    # --- Back-Bar Shelf 1 (y=7..14): Two Oak Butterbeer Casks + Glowing Amber Bottles ---
    for cx0 in (9, 19):
        # Horizontal oak cask on wooden cradle (w=8, h=6: y=8..13; top row omits corners to keep oak backing)
        cv.rect(cx0, 9, cx0 + 7, 13, c("wood", 4))
        cv.hline(cx0 + 1, cx0 + 6, 8, c("floorwood", 4))
        cv.hline(cx0 + 1, cx0 + 6, 9, c("cedar", 5))  # stave highlight
        cv.hline(cx0, cx0 + 7, 13, c("darkwood", 2))
        # Iron barrel hoops
        cv.vline(cx0 + 1, 8, 13, c("steel", 2))
        cv.vline(cx0 + 6, 8, 13, c("steel", 1))
        # Circular cask front head & brass tap spigot
        cv.ellipse_fill(cx0 + 3.5, 11.0, 1.8, 1.8, c("wood", 3))
        cv.dot(cx0 + 3, 11, c("yellow", 4))
        cv.dot(cx0 + 3, 12, c("yellow", 3))

    # Glowing Amber, Ruby & Emerald Tavern Bottles on right of top shelf (x=29..38, y=7..13)
    for bx, bh, br in ((29, 6, "orange"), (32, 7, "yellow"), (35, 6, "green"), (37, 5, "red")):
        by0 = 14 - bh
        cv.dot(bx, by0, c("cream", 5))  # cork
        cv.vline(bx, by0 + 1, by0 + 2, c(br, 4))
        cv.rect(bx - 1 if bx > 29 else bx, by0 + 2, bx + 1, 13, c(br, 3))
        cv.dot(bx, by0 + 3, c(br, 5))
        cv.dot(bx, by0 + 2, c("white", 6))  # bottle glint

    # Back-Bar Shelf Plank (y=14..15)
    cv.hline(7, 40, 14, c("wood", 5))
    cv.hline(7, 40, 15, c("darkwood", 2))

    # --- Back-Bar Shelf 2 (y=16..22): Glowing Amber Bottles, Pewter Tankards & Copper Kettle ---
    for bx, br in ((9, "orange"), (12, "yellow"), (15, "orange"), (18, "red")):
        cv.dot(bx, 17, c("yellow", 4))
        cv.rect(bx, 18, bx + 1, 22, c(br, 4))
        cv.vline(bx + 1, 18, 22, c(br, 2))
        cv.dot(bx, 19, c("white", 6))
    # Stacked gleaming pewter/glass mugs (x=22..29, y=18..22)
    for mx in (22, 26):
        cv.rect(mx, 19, mx + 2, 22, c("steel", 4))
        cv.vline(mx, 19, 22, c("coolwhite", 5))
        cv.vline(mx + 2, 19, 22, c("steel", 2))
    # Warm burnished copper mulled-mead kettle (x=32..37, y=17..22)
    cv.ellipse_fill(34.5, 20.0, 2.6, 2.2, c("orange", 3))
    cv.ellipse_fill(34.0, 19.5, 1.5, 1.3, c("orange", 5))
    cv.hline(33, 36, 17, c("yellow", 4))

    # --- Foreground Projecting 3/4 Aged-Oak Bar Counter (x=2..45, y=24..45) ---
    # Generous 3/4 Polished Oak Countertop Plane (x=2..45, y=25..31)
    cv.rect(2, 25, 45, 31, c("floorwood", 3))
    cv.clear(2, 25)
    cv.clear(45, 25)
    cv.hline(3, 44, 25, c("darkwood", 1))
    # Horizontal aged-oak plank lines & warm amber bar sheen
    for py in (26, 28, 30):
        cv.hline(3, 44, py, c("floorwood", 4) if py < 30 else c("wood", 4))
    cv.hline(4, 38, 27, c("cedar", 5))
    cv.vline(2, 26, 32, c("darkwood", 1))
    cv.vline(45, 26, 32, c("darkwood", 0))

    # 1) Center Triple Gleaming Brass Beer Taps / Draft Tower (x=19..28, y=19..30)
    # Perforated brass & pewter drip tray inset in countertop (x=19..28, y=28..30)
    cv.rect(19, 28, 28, 30, c("steel", 2))
    cv.rect(19, 28, 28, 28, c("yellow", 3))
    for dx in range(20, 28, 2):
        cv.dot(dx, 29, c("steel", 4))
    # Brass T-font column & cross-bar (x=20..27, y=22..28)
    cv.rect(23, 23, 24, 28, c("yellow", 3))
    cv.vline(23, 23, 27, c("yellow", 5))
    cv.hline(20, 27, 22, c("yellow", 4))
    cv.hline(20, 27, 23, c("orange", 3))
    # Three ivory-and-oak draft pull handles (x=20, 23, 27, y=19..21) + brass spouts (y=24)
    for tx in (20, 23, 27):
        cv.dot(tx, 19, c("cream", 6))
        cv.dot(tx, 20, c("wood", 5))
        cv.dot(tx, 21, c("yellow", 4))
        cv.dot(tx, 24, c("yellow", 5))  # brass tap spout

    # 2) Frothy White-Topped Butterbeer Tankards on Bar Counter!
    draw_butterbeer_mug(cv, 6, 23, handle_side="left")
    draw_butterbeer_mug(cv, 12, 24, handle_side="right")
    draw_butterbeer_mug(cv, 31, 24, handle_side="right")

    # 3) Countertop Mini Oak Barrel on Right (x=38..43, y=23..29)
    cv.rect(38, 24, 43, 28, c("wood", 4))
    cv.hline(39, 42, 24, c("cedar", 5))
    cv.vline(39, 24, 28, c("steel", 2))
    cv.vline(42, 24, 28, c("steel", 1))
    cv.dot(38, 26, c("yellow", 4))  # brass tap facing left toward mugs
    cv.hline(38, 43, 29, c("darkwood", 1))

    # Heavy Bullnose Oak Bar Lip (y=32..33, x=2..45)
    cv.hline(2, 45, 32, c("floorwood", 5))
    cv.hline(2, 45, 33, c("darkwood", 1))
    cv.dot(2, 32, c("wood", 2))
    cv.dot(45, 32, c("darkwood", 0))

    # Front Carved Dark-Oak Bar Wainscoting Panels (x=3..44, y=34..45)
    cv.rect(3, 34, 44, 45, c("darkwood", 2))
    cv.vline(3, 34, 45, c("darkwood", 0))
    cv.vline(44, 34, 45, c("darkwood", 0))
    # Carved corbel pilasters separating 4 recessed oak panels
    for px in (4, 14, 24, 33, 43):
        cv.vline(px, 34, 42, c("wood", 4) if px < 43 else c("wood", 2))
        cv.dot(px, 34, c("wood", 5))
    for p0, p1 in ((6, 12), (16, 22), (26, 31), (35, 41)):
        cv.rect(p0, 35, p1, 41, c("darkwood", 1))
        cv.rect(p0 + 1, 36, p1 - 1, 40, c("wood", 2))
        cv.hline(p0 + 1, p1 - 1, 36, c("wood", 3))

    # Gleaming Brass Tavern Footrail across the front (x=4..43, y=43..44)
    cv.hline(4, 43, 43, c("yellow", 4))
    cv.hline(5, 36, 43, c("yellow", 5))
    cv.hline(4, 43, 44, c("orange", 2))
    # Wrought-iron footrail mounting brackets
    for bx in (6, 18, 29, 41):
        cv.vline(bx, 42, 45, c("steel", 1))
        cv.dot(bx, 43, c("yellow", 3))
    cv.hline(3, 44, 45, c("darkwood", 0))

    return cv


# ---------------------------------------------------------------------------
# 8. wz-v2-in-tavern-booth.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_tavern_booth() -> Canvas:
    cv = Canvas(48, 32)

    # Soft floor contact shadows under left bench, center trestle table, and right bench
    cv.hline(2, 10, 28, c("ink", 0))
    cv.hline(37, 45, 28, c("ink", 0))
    cv.hline(14, 18, 29, c("ink", 0))
    cv.hline(29, 33, 29, c("ink", 0))
    cv.hline(16, 31, 28, c("pavement", 1))
    cv.hline(14, 33, 30, c("pavement", 0))
    for cx in range(18, 30):
        cv.clear(cx, 30)

    # --- Flanking Rustic Wooden Tavern Benches (Left x=2..10, Right x=37..45, y=8..27) ---
    # Left Bench (outer low booth backrest x=2..4 y=8..21 + 3/4 plank seat x=4..10 y=13..21 + legs y=22..27)
    # Left backrest post & plank
    cv.rect(2, 8, 4, 21, c("wood", 3))
    cv.vline(2, 9, 27, c("darkwood", 0))
    cv.vline(3, 8, 21, c("wood", 5))
    cv.dot(3, 7, c("cedar", 5))  # carved post cap
    cv.dot(2, 8, c("darkwood", 1))
    # Left 3/4 horizontal wooden bench seat (x=4..10, y=13..21)
    cv.rect(4, 13, 10, 20, c("wood", 4))
    cv.hline(4, 10, 13, c("darkwood", 1))
    cv.vline(6, 14, 20, c("wood", 5))  # top plank highlight
    cv.vline(7, 14, 20, c("darkwood", 2))  # plank seam
    cv.vline(9, 14, 20, c("wood", 3))
    cv.hline(3, 10, 21, c("darkwood", 2))  # front seat slab thickness
    # Left bench trestle legs (y=22..27)
    cv.rect(3, 22, 5, 27, c("darkwood", 2))
    cv.rect(8, 22, 9, 27, c("wood", 2))
    cv.vline(4, 22, 26, c("wood", 3))
    cv.hline(3, 9, 25, c("darkwood", 1))

    # Right Bench (3/4 plank seat x=37..43 y=13..21 + outer low booth backrest x=43..45 y=8..21 + legs y=22..27)
    cv.rect(37, 13, 43, 20, c("wood", 3))
    cv.hline(37, 43, 13, c("darkwood", 1))
    cv.vline(38, 14, 20, c("wood", 4))
    cv.vline(40, 14, 20, c("darkwood", 2))  # plank seam
    cv.vline(42, 14, 20, c("wood", 2))
    cv.hline(37, 44, 21, c("darkwood", 2))
    # Right backrest post & plank
    cv.rect(43, 8, 45, 21, c("wood", 2))
    cv.vline(43, 8, 21, c("wood", 4))
    cv.vline(45, 9, 27, c("darkwood", 0))
    cv.dot(44, 7, c("wood", 4))
    # Right bench trestle legs (y=22..27)
    cv.rect(38, 22, 39, 27, c("wood", 2))
    cv.rect(42, 22, 44, 27, c("darkwood", 1))
    cv.vline(38, 22, 26, c("wood", 3))
    cv.hline(38, 44, 25, c("darkwood", 1))

    # --- Center Rustic Dark-Oak Trestle Table (x=11..36, y=7..29) ---
    # Twin Carved Trestle Pillars & Pegged Stretcher Beam (y=20..28)
    for tx in (14, 30):
        cv.rect(tx, 20, tx + 3, 28, c("darkwood", 2))
        cv.vline(tx, 20, 27, c("wood", 3))
        cv.vline(tx + 3, 20, 28, c("darkwood", 0))
        cv.hline(tx - 1, tx + 3, 28, c("darkwood", 1))
        cv.dot(tx, 28, c("wood", 4))
    # Horizontal mortise-and-tenon stretcher beam with wooden pegs (y=24..25)
    cv.hline(13, 34, 24, c("wood", 3))
    cv.hline(13, 34, 25, c("darkwood", 1))
    cv.dot(15, 24, c("cedar", 5))
    cv.dot(31, 24, c("cedar", 4))

    # Thick Planked Dark-Oak Tabletop in 3/4 Perspective (x=11..36, y=7..19)
    cv.rect(11, 7, 36, 18, c("wood", 3))
    # Chamfered rustic corners
    for cx, cy in ((11, 7), (36, 7), (11, 19), (36, 19)):
        cv.clear(cx, cy)
    cv.hline(12, 35, 7, c("darkwood", 1))
    cv.vline(11, 8, 18, c("wood", 4))
    cv.vline(36, 8, 18, c("darkwood", 1))

    # Horizontal aged-oak plank seams & warm candlelight glow pool in center!
    for py in (10, 13, 16):
        cv.hline(12, 35, py, c("darkwood", 2))
    for py in (8, 11, 14, 17):
        cv.hline(12, 34, py, c("wood", 4) if py in (8, 11) else c("floorwood", 2))

    # Warm amber lantern light pool radiating across center tabletop (cx=23.5, cy=12.5)
    for y in range(8, 18):
        for x in range(17, 31):
            if y in (10, 13, 16):
                continue
            d2 = ((x - 23.5) / 5.8) ** 2 + ((y - 12.5) / 3.8) ** 2
            if d2 <= 0.45:
                cv.dot(x, y, c("floorwood", 5))
            elif d2 <= 1.0:
                cv.dot(x, y, c("floorwood", 4))

    # Wrought-iron corner straps on tabletop + 2px beveled front slab edge (y=18..19)
    for ix, iy in ((12, 8), (35, 8), (12, 17), (35, 17)):
        cv.dot(ix, iy, c("steel", 3))
    cv.hline(11, 36, 18, c("wood", 4))
    cv.hline(12, 35, 19, c("darkwood", 1))
    cv.hline(12, 35, 20, c("darkwood", 0))

    # --- Cozy Tavern Props on Tabletop ---
    # 1) Center Warm Glowing Wrought-Iron Candle Lantern (x=21..26, y=3..12)
    cv.hline(23, 24, 3, c("steel", 3))  # top iron ring
    cv.hline(22, 25, 4, c("steel", 2))  # pitched lantern roof
    cv.hline(21, 26, 5, c("steel", 3))
    # Glowing lantern glass & flickering candle inside (y=6..10)
    cv.rect(22, 6, 25, 10, c("orange", 4))
    cv.vline(21, 6, 10, c("steel", 1))
    cv.vline(26, 6, 10, c("steel", 1))
    cv.rect(23, 8, 24, 10, c("cream", 6))  # wax pillar candle
    cv.dot(23, 6, c("yellow", 5))          # bright candle flame tip
    cv.dot(23, 7, c("white", 6))           # hot flame core
    cv.dot(24, 7, c("yellow", 4))
    # Lantern iron base (y=11..12)
    cv.hline(21, 26, 11, c("steel", 2))
    cv.hline(22, 25, 12, c("darkwood", 0))

    # 2) Left Frothy Golden Butterbeer Mug (x=13..17, y=9..15)
    draw_butterbeer_mug(cv, 13, 9, handle_side="left")

    # 3) Right Frothy Golden Butterbeer Mug (x=29..33, y=10..16)
    draw_butterbeer_mug(cv, 29, 10, handle_side="right")

    # 4) Pewter Trencher Plate with Warm Crusty Tavern Pie/Bread Slice (x=19..24, y=13..16)
    cv.ellipse_fill(21.5, 15.0, 2.8, 1.3, c("steel", 4))
    cv.dot(19, 15, c("coolwhite", 5))
    cv.rect(20, 13, 22, 14, c("orange", 4))
    cv.dot(21, 13, c("yellow", 5))  # golden baked crust highlight

    return cv


def main() -> None:
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("wz-v2-in-plush-sofa.png", (48, 32), build_plush_sofa),
        ("wz-v2-in-wizard-chess.png", (32, 32), build_wizard_chess),
        ("wz-v2-in-steamer-trunk.png", (32, 32), build_steamer_trunk),
        ("wz-v2-in-mirror-erised.png", (32, 48), build_mirror_erised),
        ("wz-v2-in-candy-shelves.png", (48, 48), build_candy_shelves),
        ("wz-v2-in-candy-table.png", (48, 32), build_candy_table),
        ("wz-v2-in-butterbeer-bar.png", (48, 48), build_butterbeer_bar),
        ("wz-v2-in-tavern-booth.png", (48, 32), build_tavern_booth),
    ]

    with tempfile.TemporaryDirectory(prefix="wz_w08_stage_") as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        staged_files: list[tuple[Path, str]] = []
        reports = []

        for filename, expected_size, fn in builders:
            cv = fn()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}")
            stage_path = tmp_dir / filename
            cv.im.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            total_px = rep.width * rep.height
            if not rep.ok:
                raise RuntimeError(f"{filename} failed verify_sprite: {rep.errors}")
            if rep.opaque_pixels >= total_px:
                raise RuntimeError(
                    f"{filename} lacks transparent silhouette: {rep.opaque_pixels}/{total_px}"
                )
            staged_files.append((stage_path, filename))
            reports.append((filename, rep))

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for stage_path, filename in staged_files:
            shutil.copy2(stage_path, OUT_DIR / filename)

    print(
        f"{'Sprite':30s} | {'Size':7s} | {'Opaque':11s} | {'Colors':6s} "
        f"| {'pv':2s} | {'av':2s} | {'blk':3s} | {'SHA-256':16s} | Status"
    )
    print("-" * 104)
    for filename, rep in reports:
        total_px = rep.width * rep.height
        occ = f"{rep.opaque_pixels}/{total_px}"
        print(
            f"{filename:30s} | {rep.width:2d}x{rep.height:<4d} | {occ:11s} | {rep.unique_colors:6d} "
            f"| {rep.palette_violations:2d} | {rep.alpha_violations:2d} | {rep.pure_black_pixels:3d} "
            f"| {rep.pixel_sha256[:16]} | PASS"
        )


if __name__ == "__main__":
    main()
