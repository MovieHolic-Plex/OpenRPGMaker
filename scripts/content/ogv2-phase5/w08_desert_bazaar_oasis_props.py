#!/usr/bin/env python3
"""OGv2 Phase-5 P5-08: Silk Road Bazaar, Resting Pack Camel, Carpet Loom, Waterwheel & Oasis Palace Props.

Pure 1-Pass generator locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  1. de-ogv2-camel-resting-pack.png   (48x32) - Kneeling Silk Road caravan pack camel with rugs & brass bells
  2. de-ogv2-spice-sacks-scales.png   (48x32) - Bazaar 5-spice burlap sacks platform & 2-pan brass balance scale
  3. de-ogv2-brass-tea-divan.png      (64x48) - Oasis palace kilim cushioned cedar divan & brass samovar tea tray
  4. de-ogv2-carpet-loom-vertical.png (48x48) - Upright timber Persian carpet loom, medallion rug & wool basket
  5. de-ogv2-oasis-noria-wheel.png    (48x48) - Spoked dark-timber waterwheel with clay pots & sandstone channel
  6. de-ogv2-sultan-canopy-throne.png (48x48) - 2-step mosaic dais, 4 columns, gilded onion-dome canopy throne
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.dot(x, y, col)

    def ellipse_ring(
        self, cx: float, cy: float, rx: float, ry: float, thickness: float, col: tuple[int, int, int, int]
    ) -> None:
        rxi = max(0.1, rx - thickness)
        ryi = max(0.1, ry - thickness)
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                d_in = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    self.dot(x, y, col)

    def poly_fill(self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.dot(x, y, col)

    def outline_opaque(self, dark_col: tuple[int, int, int, int], y_max: int | None = None) -> None:
        """Add soft 4-neighbor contour only around existing opaque pixels."""
        limit_y = self.h - 1 if y_max is None else min(self.h - 1, y_max)
        to_mark: list[tuple[int, int]] = []
        for y in range(limit_y + 1):
            for x in range(self.w):
                if self.px[x, y][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[nx, ny][3] == 255:
                            to_mark.append((x, y))
                            break
        for x, y in to_mark:
            self.px[x, y] = dark_col


# ==============================================================================
# 1. de-ogv2-camel-resting-pack.png (48x32)
#    Kneeling Silk Road caravan pack camel in 3/4 view with saddleblanket,
#    rolled Persian rugs, leather canteen & brass bells
# ==============================================================================
def build_camel_resting_pack() -> Canvas:
    cv = Canvas(48, 32)

    # Organic ground contact shadow beneath folded legs & belly
    cv.ellipse_fill(25.5, 27.8, 18.5, 2.8, c("soil", 0))
    cv.ellipse_fill(14.0, 27.5, 6.5, 2.2, c("soil", 0))
    cv.ellipse_fill(36.5, 27.2, 7.0, 2.2, c("stone", 0))

    # Tucked hind leg & rump (right side, 3/4 perspective)
    cv.ellipse_fill(36.5, 20.5, 7.2, 6.2, c("cedar", 3))
    cv.ellipse_fill(36.0, 19.5, 6.2, 5.0, c("cedar", 4))
    cv.ellipse_fill(35.0, 18.0, 4.8, 3.5, c("cream", 3))
    # Folded hind hock & knee pad resting on ground
    cv.ellipse_fill(38.0, 25.5, 5.5, 2.2, c("cedar", 2))
    cv.hline(34, 42, 26, c("soil", 2))
    cv.hline(33, 41, 27, c("wood", 1))
    # Tufted camel tail at right
    cv.line(42, 18, 45, 23, c("cedar", 2))
    cv.line(43, 19, 45, 24, c("wood", 2))
    cv.rect(44, 23, 45, 25, c("wood", 1))

    # Broad barrel body & chest resting in 3/4 view
    cv.ellipse_fill(25.0, 20.0, 12.5, 6.8, c("cedar", 3))
    cv.ellipse_fill(24.0, 18.8, 11.2, 5.6, c("cedar", 4))
    cv.ellipse_fill(22.5, 17.5, 9.5, 4.2, c("cream", 3))
    # Shaded underbelly
    for x in range(15, 37):
        cv.dot(x, 25, c("cedar", 2))
        cv.dot(x, 26, c("wood", 2))

    # Folded front legs tucked underneath chest (left-front)
    cv.ellipse_fill(13.5, 25.5, 5.2, 2.5, c("cedar", 3))
    cv.ellipse_fill(13.0, 25.0, 4.2, 1.8, c("cedar", 4))
    # Calloused front knee pad & tucked hoof
    cv.rect(9, 25, 11, 27, c("soil", 2))
    cv.hline(10, 17, 27, c("wood", 2))
    cv.hline(11, 18, 28, c("wood", 0))

    # S-curved woolly camel neck rising at front-left (x=7..15, y=8..22)
    neck_pts = [(10, 9), (14, 10), (16, 18), (13, 23), (8, 22), (7, 15)]
    cv.poly_fill(neck_pts, c("cedar", 3))
    cv.poly_fill([(10, 9), (13, 10), (14, 17), (11, 21), (8, 19), (8, 14)], c("cedar", 4))
    cv.vline(9, 11, 18, c("cream", 4))
    # Shaggy throat/chest mane tuft
    for y in range(15, 23):
        cv.dot(7 + (y % 2), y, c("wood", 2))
        cv.dot(8 + (y % 2), y, c("cedar", 2))

    # Camel head in 3/4 forward-left view (x=2..12, y=4..11)
    cv.ellipse_fill(8.5, 7.5, 4.2, 3.0, c("cedar", 4))
    cv.ellipse_fill(5.2, 8.5, 3.2, 2.2, c("cedar", 5))
    cv.hline(6, 10, 5, c("cream", 4))
    cv.dot(4, 7, c("cream", 5))
    # Furry crown tuft & rounded ears
    cv.rect(8, 4, 10, 5, c("cedar", 3))
    cv.rect(11, 4, 12, 6, c("wood", 2))
    cv.dot(11, 5, c("cedar", 4))
    cv.dot(7, 4, c("wood", 3))
    # Soft dark eye, brow & nostril (no pure black)
    cv.dot(7, 7, c("wood", 0))
    cv.dot(7, 6, c("cream", 5))
    cv.dot(3, 8, c("wood", 1))
    cv.hline(3, 6, 10, c("cedar", 2))

    # Outline camel silhouette softly in warm dark wood
    cv.outline_opaque(c("wood", 0), y_max=28)

    # Crimson & gold bridle / halter + throat brass bell
    cv.line(5, 7, 10, 9, c("red", 2))
    cv.line(5, 9, 6, 6, c("red", 3))
    cv.dot(6, 8, c("yellow", 4))
    # Hanging brass caravan bell under jaw/neck
    cv.dot(9, 11, c("red", 2))
    cv.rect(8, 12, 10, 14, c("yellow", 3))
    cv.dot(9, 12, c("yellow", 5))
    cv.dot(9, 14, c("orange", 2))

    # Draped Crimson, Navy & Turquoise Geometric Kilim Saddleblanket (3/4 top + side drape)
    rug_pts = [(15, 11), (38, 11), (40, 17), (38, 24), (16, 24), (14, 17)]
    cv.poly_fill(rug_pts, c("red", 2))
    # Outer navy & gold woven border
    cv.hline(16, 37, 11, c("navy", 1))
    cv.hline(16, 38, 23, c("navy", 1))
    cv.vline(15, 13, 22, c("navy", 1))
    cv.vline(39, 13, 22, c("navy", 1))
    cv.hline(16, 37, 22, c("yellow", 3))
    # Rich crimson sunlit upper plane & geometric turquoise diamond medallions
    cv.rect(17, 12, 36, 16, c("red", 3))
    for cx_d in (20, 27, 34):
        cv.dot(cx_d, 16, c("yellow", 4))
        cv.hline(cx_d - 1, cx_d + 1, 17, c("teal", 3))
        cv.hline(cx_d - 2, cx_d + 2, 18, c("teal", 4))
        cv.dot(cx_d, 18, c("yellow", 5))
        cv.hline(cx_d - 1, cx_d + 1, 19, c("teal", 2))
        cv.dot(cx_d, 20, c("yellow", 3))
    # Golden fringe tassels hanging along bottom of blanket
    for x in range(16, 39, 2):
        cv.dot(x, 24, c("yellow", 4))
        cv.dot(x, 25, c("yellow", 2))

    # Top Pack Cargo: Two 3/4 Rolled Persian Rugs strapped across the hump
    # Back rolled rug (indigo & gold, x=23..39, y=4..10)
    cv.poly_fill([(23, 5), (37, 4), (38, 9), (23, 10)], c("blue", 2))
    cv.hline(24, 36, 4, c("blue", 0))
    cv.hline(24, 36, 5, c("blue", 4))
    cv.hline(24, 36, 6, c("yellow", 4))
    cv.hline(24, 36, 8, c("navy", 1))
    # Spiral rug roll end-cap at right
    cv.ellipse_fill(38.0, 6.8, 1.8, 2.5, c("cream", 4))
    cv.dot(38, 7, c("red", 2))
    cv.dot(39, 7, c("wood", 1))

    # Front rolled rug (emerald & crimson, x=15..31, y=6..12)
    cv.poly_fill([(15, 7), (29, 6), (30, 11), (15, 12)], c("green", 2))
    cv.hline(16, 28, 6, c("green", 0))
    cv.hline(16, 28, 7, c("green", 4))
    cv.hline(16, 28, 8, c("red", 3))
    cv.hline(16, 28, 9, c("yellow", 3))
    cv.hline(16, 28, 11, c("green", 1))
    # Spiral end-cap on front rug
    cv.ellipse_fill(30.0, 8.8, 1.8, 2.5, c("cream", 5))
    cv.dot(30, 9, c("green", 2))
    cv.dot(29, 8, c("red", 3))

    # Dark leather cinch straps & brass buckles binding the cargo
    for sx in (19, 26, 33):
        cv.vline(sx, 4 if sx > 22 else 6, 13, c("wood", 1))
        cv.dot(sx, 9, c("yellow", 4))

    # Stitched round leather canteen & twin brass bells hanging on flank
    cv.ellipse_fill(23.5, 15.5, 3.2, 3.0, c("cha", 4))
    cv.ellipse_ring(23.5, 15.5, 3.2, 3.0, 1.0, c("wood", 1))
    cv.dot(22, 14, c("cha", 6))
    cv.dot(23, 12, c("yellow", 4))  # brass canteen stopper
    # Twin side brass bells
    for bx in (31, 35):
        cv.rect(bx, 13, bx + 1, 15, c("yellow", 4))
        cv.dot(bx, 13, c("white", 6))
        cv.dot(bx + 1, 15, c("orange", 2))

    return cv


# ==============================================================================
# 2. de-ogv2-spice-sacks-scales.png (48x32)
#    Bazaar wooden display with 5 vivid open burlap spice sacks + brass scale
# ==============================================================================
def _draw_spice_sack(
    cv: Canvas,
    cx: int,
    rim_y: int,
    body_h: int,
    spice_cols: list[tuple[int, int, int, int]],
) -> None:
    """Draw a plump woven burlap sack with rolled cuff & vivid conical spice heap."""
    # Plump burlap body
    rx = 4.8
    for dy in range(0, body_h + 1):
        y = rim_y + dy
        bulge = math.sin(min(1.0, dy / max(1, body_h)) * math.pi * 0.85) * 0.9
        w = int(round(rx + bulge))
        for dx in range(-w, w + 1):
            x = cx + dx
            if abs(dx) == w:
                col = c("wood", 1)
            elif dx < -1:
                col = c("straw", 4) if (x + y) % 2 == 0 else c("cream", 3)
            elif dx <= 2:
                col = c("straw", 3) if (x + y) % 2 == 0 else c("straw", 2)
            else:
                col = c("straw", 1) if (x + y) % 2 == 0 else c("soil", 2)
            cv.dot(x, y, col)
    # Bottom sack seam
    cv.hline(cx - 4, cx + 4, rim_y + body_h, c("wood", 0))

    # Conical vivid spice mound rising above rim_y (5px tall cone)
    cone_h = 5
    for step in range(cone_h + 1):
        y = rim_y - cone_h + step
        half_w = max(0, int(round((step + 0.7) * 0.82)))
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if step == 0 or dx < -half_w // 2:
                col = spice_cols[3]
            elif dx <= 0:
                col = spice_cols[2] if (x + y) % 3 != 0 else spice_cols[3]
            elif dx < half_w:
                col = spice_cols[1]
            else:
                col = spice_cols[0]
            cv.dot(x, y, col)

    # Rolled-down burlap cuff framing the front of the spice mound
    for dx in range(-5, 6):
        ry = rim_y + (1 if abs(dx) < 3 else 0)
        cuff_hi = c("cream", 4) if dx < 1 else c("straw", 3)
        cuff_lo = c("straw", 2) if dx < 1 else c("wood", 2)
        cv.dot(cx + dx, ry, cuff_hi)
        cv.dot(cx + dx, ry + 1, cuff_lo)
    cv.dot(cx - 5, rim_y, c("wood", 1))
    cv.dot(cx + 5, rim_y, c("wood", 1))
    # Twine tie knot on front
    cv.hline(cx - 1, cx + 1, rim_y + 2, c("wood", 2))
    cv.dot(cx, rim_y + 2, c("cream", 4))


def build_spice_sacks_scales() -> Canvas:
    cv = Canvas(48, 32)

    # Ground contact shadow
    cv.rect(3, 29, 45, 30, c("soil", 0))
    cv.hline(4, 44, 31, c("stone", 0))

    # Wooden market display platform (back tier + broad 3/4 front deck)
    # Back raised shelf (x=3..44, y=12..18)
    cv.rect(3, 12, 44, 18, c("cedar", 3))
    cv.hline(3, 44, 12, c("wood", 1))
    cv.hline(4, 43, 13, c("cedar", 5))
    cv.hline(3, 44, 18, c("wood", 1))

    # Main 3/4 horizontal wooden platform top (x=2..45, y=19..25)
    cv.rect(2, 19, 45, 25, c("cedar", 4))
    cv.hline(2, 45, 19, c("cedar", 5))
    for py in (21, 23):
        cv.hline(3, 44, py, c("cedar", 2))
    for px in (12, 24, 35):
        cv.vline(px, 19, 25, c("cedar", 2))
    cv.vline(2, 13, 28, c("wood", 0))
    cv.vline(45, 13, 28, c("wood", 0))

    # Front carved wooden apron & sturdy block feet (y=26..30)
    cv.hline(2, 45, 26, c("wood", 1))
    cv.rect(3, 27, 44, 28, c("wood", 2))
    cv.hline(2, 45, 28, c("wood", 0))
    for fx in (4, 17, 29, 41):
        cv.rect(fx, 28, fx + 2, 30, c("wood", 1))
        cv.dot(fx, 29, c("cedar", 2))

    # Back row open burlap spice sacks:
    # 1) Back-left: Vivid Saffron-Yellow
    _draw_spice_sack(
        cv, 9, 11, 7,
        [c("orange", 2), c("yellow", 3), c("yellow", 4), c("yellow", 5)],
    )
    # 2) Back-center: Deep Indigo Pigment/Spice
    _draw_spice_sack(
        cv, 20, 10, 8,
        [c("navy", 1), c("blue", 2), c("blue", 3), c("blue", 5)],
    )

    # Front row open burlap spice sacks:
    # 3) Front-left: Crimson Paprika / Sumac
    _draw_spice_sack(
        cv, 8, 19, 7,
        [c("red", 0), c("red", 2), c("red", 3), c("red", 4)],
    )
    # 4) Front-center: Emerald-Green Cardamom / Ground Pistachio + wooden scoop
    _draw_spice_sack(
        cv, 19, 19, 7,
        [c("green", 1), c("green", 2), c("green", 3), c("green", 4)],
    )
    cv.line(21, 15, 23, 12, c("cedar", 5))
    cv.dot(23, 12, c("cream", 5))

    # 5) Front-right-mid: Warm Cinnamon & Clove + bundled bark sticks
    _draw_spice_sack(
        cv, 30, 19, 7,
        [c("rooftile", 2), c("orange", 2), c("orange", 3), c("orange", 4)],
    )
    cv.line(29, 14, 32, 13, c("wood", 2))
    cv.line(29, 15, 32, 14, c("cedar", 4))

    # Gleaming Two-Pan Brass Balance Scale on right side of platform (x=33..45, y=2..24)
    # Carved darkwood scale base box (x=36..43, y=18..23)
    cv.rect(36, 18, 43, 23, c("darkwood", 2))
    cv.hline(36, 43, 18, c("cedar", 4))
    cv.hline(36, 43, 19, c("darkwood", 4))
    cv.hline(36, 43, 23, c("darkwood", 0))
    cv.dot(36, 18, c("yellow", 4))
    cv.dot(43, 18, c("yellow", 4))
    cv.dot(39, 21, c("yellow", 3))  # keyhole/medallion

    # Brass central column & finial spire (x=39..40, y=2..18)
    cv.vline(39, 3, 18, c("yellow", 4))
    cv.vline(40, 3, 18, c("yellow", 2))
    cv.hline(38, 41, 17, c("yellow", 3))
    cv.dot(39, 2, c("yellow", 5))
    cv.dot(39, 9, c("white", 6))

    # Curved horizontal brass balance beam (x=33..45, y=5..6)
    cv.hline(34, 44, 5, c("yellow", 5))
    cv.hline(33, 45, 6, c("yellow", 3))
    cv.dot(33, 5, c("yellow", 4))
    cv.dot(45, 5, c("yellow", 4))
    cv.rect(38, 4, 41, 6, c("yellow", 4))
    cv.dot(39, 4, c("white", 6))

    # Left & right suspension chains + gleaming shallow brass pans
    for pan_cx, pan_y, content_col in ((34, 13, c("red", 3)), (44, 12, c("yellow", 5))):
        cv.line(pan_cx, 6, pan_cx - 2, pan_y, c("straw", 3))
        cv.line(pan_cx, 6, pan_cx + 2, pan_y, c("yellow", 2))
        # Spice / brass weight inside pan
        cv.hline(pan_cx - 1, pan_cx + 1, pan_y - 1, content_col)
        # Shallow gleaming brass pan
        cv.hline(pan_cx - 3, pan_cx + 3, pan_y, c("yellow", 5))
        cv.hline(pan_cx - 2, pan_cx + 2, pan_y + 1, c("yellow", 3))
        cv.hline(pan_cx - 1, pan_cx + 1, pan_y + 2, c("orange", 2))
        cv.dot(pan_cx - 2, pan_y, c("white", 6))

    # Tiny graduated brass gram weights sitting on deck at front-right
    cv.rect(36, 24, 37, 25, c("yellow", 4))
    cv.dot(39, 24, c("yellow", 5))
    cv.dot(41, 24, c("yellow", 3))

    return cv


# ==============================================================================
# 3. de-ogv2-brass-tea-divan.png (64x48)
#    Oasis palace/teahouse cushioned cedar kilim divan & brass samovar tea tray
# ==============================================================================
def build_brass_tea_divan() -> Canvas:
    cv = Canvas(64, 48)

    # Ground shadow beneath platform & carved legs
    cv.rect(4, 43, 59, 45, c("stone", 0))
    cv.hline(6, 57, 46, c("ink", 0))

    # Carved cedar backrest & lattice frame (x=4..59, y=3..14)
    cv.rect(4, 6, 59, 14, c("wood", 2))
    cv.hline(5, 58, 6, c("cedar", 5))
    cv.hline(5, 58, 7, c("cedar", 3))
    # Central arched crest rail
    cv.poly_fill([(22, 6), (28, 3), (35, 3), (41, 6)], c("cedar", 4))
    cv.hline(28, 35, 3, c("cedar", 6))
    cv.hline(25, 38, 4, c("yellow", 4))
    # Mashrabiya lattice pattern across backrest
    for lx in range(8, 56, 3):
        cv.dot(lx, 9, c("wood", 0))
        cv.dot(lx + 1, 10, c("wood", 0))
        cv.dot(lx, 11, c("cedar", 4))

    # Broad 3/4 cedar divan deck (x=3..60, y=13..36)
    cv.rect(3, 13, 60, 36, c("cedar", 3))
    # Carved wooden side armrests sloping down in 3/4
    for sx0, sx1 in ((3, 6), (57, 60)):
        cv.rect(sx0, 10, sx1, 35, c("cedar", 2))
        cv.vline(sx0 + 1, 10, 34, c("cedar", 5))
        cv.vline(sx0, 10, 44, c("wood", 0))
        cv.vline(sx1, 10, 44, c("wood", 0))

    # Turned corner finial posts (4 corners)
    for px in (4, 58):
        cv.rect(px, 4, px + 1, 8, c("cedar", 4))
        cv.rect(px, 2, px + 1, 3, c("yellow", 4))
        cv.dot(px, 2, c("yellow", 5))
        # Front armrest finial
        cv.rect(px, 31, px + 1, 34, c("yellow", 4))
        cv.dot(px, 31, c("white", 6))

    # Ornate scalloped front cedar apron & legs (y=36..45)
    cv.hline(3, 60, 36, c("cedar", 5))
    cv.rect(4, 37, 59, 41, c("wood", 2))
    cv.hline(4, 59, 37, c("cedar", 3))
    # Scalloped Persian arches cut along bottom of apron (y=40..44)
    for arch_cx in (13, 25, 38, 50):
        cv.ellipse_fill(arch_cx, 43.0, 4.2, 3.2, c("ink", 0))
        cv.hline(arch_cx - 3, arch_cx + 3, 40, c("wood", 0))
    # Sturdy carved legs at corners & center
    for lx in (3, 19, 43, 58):
        cv.rect(lx, 38, lx + 2, 44, c("wood", 1))
        cv.vline(lx + 1, 38, 43, c("cedar", 3))
        cv.hline(lx, lx + 2, 44, c("yellow", 3))

    # Lavish Crimson & Navy Kilim Rug covering the entire 3/4 top deck (x=7..56, y=13..35)
    cv.rect(7, 13, 56, 35, c("red", 2))
    # Outer navy & cream/gold geometric border
    cv.rect(7, 13, 56, 14, c("navy", 1))
    cv.rect(7, 34, 56, 35, c("navy", 1))
    cv.rect(7, 13, 9, 35, c("navy", 1))
    cv.rect(54, 13, 56, 35, c("navy", 1))
    for bx in range(8, 56, 2):
        cv.dot(bx, 14, c("yellow", 4))
        cv.dot(bx, 34, c("yellow", 4))
    for by in range(15, 34, 2):
        cv.dot(8, by, c("cream", 4))
        cv.dot(55, by, c("cream", 4))
    # Inner crimson sunlit weave & turquoise/gold geometric motifs
    cv.rect(10, 15, 53, 33, c("red", 3))
    for ry in range(16, 33, 2):
        for rx_p in range(11, 53, 4):
            cv.dot(rx_p + (ry % 4), ry, c("red", 2))
    # Corner stepped turquoise medallions on the rug
    for mcx, mcy in ((18, 20), (45, 20), (18, 29), (45, 29)):
        cv.rect(mcx - 2, mcy - 1, mcx + 2, mcy + 1, c("navy", 2))
        cv.hline(mcx - 1, mcx + 1, mcy, c("teal", 4))
        cv.dot(mcx, mcy, c("yellow", 5))

    # Front draped kilim runner hanging over front apron (x=25..38, y=35..41)
    cv.rect(25, 35, 38, 40, c("red", 2))
    cv.vline(25, 35, 40, c("navy", 1))
    cv.vline(38, 35, 40, c("navy", 1))
    cv.rect(27, 36, 36, 39, c("red", 3))
    cv.hline(28, 35, 38, c("teal", 3))
    for tx in range(26, 39, 2):
        cv.dot(tx, 41, c("yellow", 4))

    # Plush Silk Bolsters along backrest (3 cylindrical bolsters)
    bolster_specs = [
        (9, 20, "teal", "yellow"),
        (22, 41, "red", "yellow"),
        (43, 54, "teal", "yellow"),
    ]
    for bx0, bx1, b_ramp, trim_ramp in bolster_specs:
        cv.rect(bx0, 9, bx1, 15, c(b_ramp, 2))
        cv.hline(bx0 + 1, bx1 - 1, 9, c(b_ramp, 0))
        cv.hline(bx0 + 1, bx1 - 1, 10, c(b_ramp, 4))
        cv.hline(bx0 + 1, bx1 - 1, 11, c(b_ramp, 3))
        cv.hline(bx0 + 1, bx1 - 1, 15, c(b_ramp, 1))
        cv.vline(bx0 + 2, 10, 14, c(trim_ramp, 4))
        cv.vline(bx1 - 2, 10, 14, c(trim_ramp, 4))
        cv.dot(bx0, 12, c(trim_ramp, 5))
        cv.dot(bx1, 12, c(trim_ramp, 5))

    # Side Silk Floor Cushions & Angled Arm Bolsters (left & right)
    # Left cushions (royal blue & plum brocade)
    cv.ellipse_fill(12.5, 21.5, 4.5, 3.2, c("blue", 2))
    cv.ellipse_fill(12.0, 20.8, 3.5, 2.2, c("blue", 4))
    cv.dot(12, 21, c("yellow", 4))
    cv.ellipse_fill(13.0, 28.5, 4.8, 3.4, c("pink", 2))
    cv.ellipse_fill(12.5, 27.8, 3.6, 2.3, c("pink", 4))
    cv.dot(13, 28, c("yellow", 5))

    # Right cushions (plum & sapphire brocade)
    cv.ellipse_fill(50.5, 21.5, 4.5, 3.2, c("pink", 2))
    cv.ellipse_fill(50.0, 20.8, 3.5, 2.2, c("pink", 4))
    cv.dot(50, 21, c("yellow", 4))
    cv.ellipse_fill(50.0, 28.5, 4.8, 3.4, c("blue", 2))
    cv.ellipse_fill(49.5, 27.8, 3.6, 2.3, c("blue", 4))
    cv.dot(50, 28, c("yellow", 5))

    # Etched Circular Brass Tea Tray at center (cx=31.5, cy=25.0, rx=11.0, ry=6.2)
    cv.ellipse_fill(32.0, 25.8, 11.2, 6.2, c("red", 0))  # soft shadow on rug
    cv.ellipse_fill(31.5, 25.0, 11.0, 6.0, c("yellow", 2))
    cv.ellipse_fill(31.5, 25.0, 10.0, 5.2, c("yellow", 3))
    cv.ellipse_ring(31.5, 25.0, 10.8, 5.9, 1.1, c("yellow", 4))
    # Top-left rim gleam & etched radial arabesque center
    for gx in range(24, 34):
        cv.dot(gx, 19 if gx > 26 else 20, c("yellow", 5))
    cv.ellipse_ring(31.5, 25.0, 6.5, 3.4, 0.9, c("orange", 2))

    # Tall Brass Samovar / Persian Teapot at center-back of tray (x=28..35, y=13..25)
    # Pedestal base
    cv.hline(29, 34, 24, c("orange", 2))
    cv.hline(30, 33, 23, c("yellow", 3))
    # Fluted bulbous brass body
    cv.ellipse_fill(31.5, 20.0, 3.6, 3.2, c("yellow", 3))
    cv.ellipse_fill(30.8, 19.5, 2.4, 2.5, c("yellow", 4))
    cv.vline(30, 18, 21, c("yellow", 5))
    cv.dot(30, 18, c("white", 6))
    cv.vline(34, 18, 21, c("orange", 2))
    # Narrow neck, domed lid & finial
    cv.rect(30, 15, 33, 17, c("yellow", 3))
    cv.hline(29, 34, 16, c("yellow", 4))
    cv.hline(30, 33, 14, c("yellow", 5))
    cv.dot(31, 13, c("white", 6))
    cv.dot(32, 13, c("yellow", 4))
    # Graceful curved spout (left) & loop handle (right)
    cv.line(28, 21, 25, 17, c("yellow", 4))
    cv.dot(25, 17, c("yellow", 5))
    cv.line(35, 17, 36, 19, c("yellow", 3))
    cv.line(36, 19, 34, 21, c("orange", 2))

    # 4 Jewel-Toned Tea Glasses around the brass tray + sweet dish
    glasses = [
        (23, 23, "teal"),    # turquoise/mint glass
        (25, 27, "red"),     # ruby pomegranate tea glass
        (37, 27, "blue"),    # cobalt glass
        (38, 22, "orange"),  # amber honey tea glass
    ]
    for gx, gy, gramp in glasses:
        cv.rect(gx, gy, gx + 1, gy + 2, c(gramp, 3))
        cv.dot(gx, gy + 1, c(gramp, 4))
        cv.hline(gx, gx + 1, gy, c("yellow", 5))
        cv.dot(gx, gy, c("white", 6))

    # Tiny porcelain saucer with golden dates/baklava at front of tray
    cv.hline(30, 33, 28, c("white", 5))
    cv.hline(31, 32, 27, c("orange", 3))
    cv.dot(31, 27, c("yellow", 5))

    return cv


# ==============================================================================
# 4. de-ogv2-carpet-loom-vertical.png (48x48)
#    Artisan upright Persian carpet weaving loom with white warp threads,
#    crimson/turquoise medallion rug in progress & basket of dyed wool skeins
# ==============================================================================
def build_carpet_loom_vertical() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow for 3/4 loom skids, weaver bench & wool basket
    cv.rect(3, 41, 35, 45, c("stone", 0))
    cv.ellipse_fill(40.0, 43.0, 6.2, 2.8, c("stone", 0))

    # 3/4 Timber Base Skids extending forward & back (x=4..9 and x=29..34, y=34..44)
    for sx in (4, 29):
        cv.poly_fill([(sx + 2, 34), (sx + 6, 34), (sx + 4, 44), (sx, 44)], c("cedar", 3))
        cv.line(sx + 2, 34, sx, 44, c("wood", 0))
        cv.line(sx + 6, 34, sx + 4, 44, c("wood", 0))
        cv.hline(sx, sx + 4, 44, c("wood", 0))
        cv.line(sx + 3, 35, sx + 1, 43, c("cedar", 5))
    # Rear cross-stretcher beam
    cv.rect(8, 36, 30, 38, c("wood", 2))
    cv.hline(8, 30, 36, c("cedar", 3))

    # Sturdy Upright Timber Posts (left x=6..9, right x=29..32, y=3..41)
    for px in (6, 29):
        cv.rect(px, 4, px + 3, 41, c("cedar", 3))
        cv.vline(px, 4, 41, c("wood", 0))
        cv.vline(px + 1, 5, 40, c("cedar", 4))
        cv.vline(px + 3, 4, 41, c("wood", 1))
        # Visible 3/4 top bevel cap of timber post
        cv.rect(px, 2, px + 3, 4, c("cedar", 5))
        cv.hline(px, px + 3, 2, c("wood", 1))
        cv.hline(px + 1, px + 2, 3, c("cedar", 6))

    # Heavy Upper Warp Roller Beam (x=3..35, y=5..9) + tension lever
    cv.rect(3, 5, 35, 9, c("wood", 2))
    cv.hline(3, 35, 5, c("wood", 0))
    cv.hline(4, 34, 6, c("cedar", 5))
    cv.hline(4, 34, 7, c("cedar", 3))
    cv.hline(3, 35, 9, c("wood", 0))
    # Coiled cream warp yarn wrapped around upper beam (x=10..28)
    for wx in range(10, 29):
        col = c("cream", 5) if wx % 2 == 0 else c("cream", 3)
        cv.vline(wx, 5, 9, col)
        cv.dot(wx, 6, c("white", 6) if wx % 2 == 0 else c("cream", 4))
    # Side wooden tension ratchet bar on right end of beam
    cv.line(34, 4, 37, 11, c("wood", 1))
    cv.line(35, 4, 38, 11, c("cedar", 4))

    # Strung White Cotton Warp Threads in upper half (x=10..28, y=10..22)
    cv.rect(10, 10, 28, 22, c("ink", 0))  # crisp dark interior separation behind threads
    for wx in range(10, 29):
        if (wx - 10) % 2 == 0:
            cv.vline(wx, 10, 22, c("white", 5))
            cv.dot(wx, 11, c("white", 6))
            cv.dot(wx, 17, c("white", 6))
        else:
            cv.vline(wx, 10, 22, c("cream", 2))
            cv.dot(wx, 15, c("ink", 1))

    # Horizontal Shed Rod & Heddle Bar across the warp threads
    cv.hline(8, 30, 13, c("cedar", 5))
    cv.hline(8, 30, 14, c("wood", 2))
    cv.hline(9, 29, 18, c("cedar", 4))
    # Wooden weaving shuttle with crimson yarn resting at y=21
    cv.hline(17, 24, 21, c("cedar", 5))
    cv.hline(19, 22, 21, c("red", 3))
    cv.dot(16, 21, c("wood", 1))
    cv.dot(25, 21, c("wood", 1))

    # Lower Half: Intricate Crimson-and-Turquoise Medallion Rug in Progress (x=10..28, y=22..35)
    cv.rect(10, 22, 28, 35, c("red", 2))
    # Active fringed weaving row at top of rug (y=22)
    for wx in range(10, 29):
        cv.dot(wx, 22, c("red", 3) if wx % 2 == 0 else c("yellow", 4))
    # Outer navy & golden geometric border
    cv.vline(10, 23, 35, c("navy", 1))
    cv.vline(28, 23, 35, c("navy", 1))
    cv.hline(10, 28, 34, c("navy", 1))
    for by in range(23, 35):
        cv.dot(11, by, c("yellow", 4) if by % 2 == 0 else c("red", 3))
        cv.dot(27, by, c("yellow", 4) if by % 2 == 0 else c("red", 3))
    cv.hline(11, 27, 33, c("yellow", 4))

    # Rich crimson inner field + navy corner spandrels
    cv.rect(12, 23, 26, 32, c("red", 3))
    for cx_s, cy_s in ((12, 23), (25, 23), (12, 31), (25, 31)):
        cv.rect(cx_s, cy_s, cx_s + 1, cy_s + 1, c("navy", 2))
        cv.dot(cx_s, cy_s, c("teal", 3))

    # Central Turquoise-and-Gold Persian Star Medallion (cx=19, cy=28)
    cv.poly_fill([(19, 24), (24, 28), (19, 32), (14, 28)], c("navy", 1))
    cv.poly_fill([(19, 25), (23, 28), (19, 31), (15, 28)], c("teal", 3))
    cv.rect(17, 27, 21, 29, c("teal", 4))
    cv.hline(18, 20, 28, c("yellow", 5))
    cv.vline(19, 27, 29, c("yellow", 5))
    cv.dot(19, 28, c("white", 6))
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        cv.dot(19 + dx, 28 + dy, c("yellow", 4))

    # Lower Cloth Roller Beam (x=7..31, y=35..38)
    cv.rect(7, 35, 31, 38, c("wood", 2))
    cv.hline(8, 30, 35, c("red", 1))
    cv.hline(8, 30, 36, c("cedar", 4))
    cv.hline(7, 31, 38, c("wood", 0))

    # Low 3/4 Weaver's Bench in front of loom (x=9..28, y=40..45)
    cv.rect(9, 40, 28, 42, c("cedar", 4))
    cv.hline(9, 28, 40, c("cedar", 5))
    cv.hline(9, 28, 42, c("wood", 1))
    cv.rect(10, 43, 12, 45, c("wood", 1))
    cv.rect(25, 43, 27, 45, c("wood", 1))
    # Small weaver's comb beater & glint of shears on bench
    cv.hline(14, 17, 41, c("wood", 2))
    cv.hline(21, 23, 41, c("steel", 5))

    # Woven Wicker Basket of Dyed Wool Skeins at right (x=34..46, y=27..43)
    # Overflowing dyed wool skeins on top (crimson, turquoise, saffron, cobalt)
    cv.ellipse_fill(37.5, 30.5, 2.8, 2.4, c("red", 3))
    cv.dot(37, 29, c("red", 4))
    cv.ellipse_fill(41.5, 29.8, 2.8, 2.4, c("teal", 3))
    cv.dot(41, 28, c("teal", 5))
    cv.ellipse_fill(43.0, 32.0, 2.5, 2.0, c("blue", 3))
    cv.dot(43, 31, c("blue", 5))
    cv.ellipse_fill(39.0, 32.2, 2.8, 2.0, c("yellow", 4))
    cv.dot(39, 31, c("yellow", 5))

    # Round 3/4 woven reed basket body (y=33..43)
    for y in range(33, 43):
        t = (y - 33) / 9.0
        half_w = int(round(5.8 - t * 1.3))
        for dx in range(-half_w, half_w + 1):
            x = 40 + dx
            if abs(dx) == half_w or y == 42:
                col = c("wood", 1)
            elif y == 33:
                col = c("cedar", 5) if dx < 1 else c("cedar", 3)
            elif y == 34:
                col = c("wood", 2)
            else:
                weave = (x + y) % 2 == 0
                if dx < -1:
                    col = c("straw", 4) if weave else c("cedar", 4)
                elif dx <= 2:
                    col = c("straw", 3) if weave else c("cedar", 3)
                else:
                    col = c("straw", 1) if weave else c("wood", 2)
            cv.dot(x, y, col)
    # Trailing turquoise yarn strand draping over basket rim
    cv.line(41, 33, 42, 37, c("teal", 4))
    cv.dot(42, 38, c("teal", 2))

    return cv


# ==============================================================================
# 5. de-ogv2-oasis-noria-wheel.png (48x48)
#    Oasis spoked dark-timber waterwheel with clay scoop pots lifting clear
#    turquoise water into a carved sandstone irrigation trough
# ==============================================================================
def build_oasis_noria_wheel() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow beneath basin & stone aqueduct piers
    cv.rect(2, 43, 46, 45, c("stone", 0))
    cv.hline(4, 44, 46, c("ink", 0))

    # Carved Sandstone Lower Oasis Basin (x=2..33, y=29..44)
    cv.rect(2, 29, 33, 44, c("cream", 3))
    # Top back curb
    cv.rect(3, 29, 32, 31, c("cream", 4))
    cv.hline(2, 33, 29, c("stone", 1))
    # Clear turquoise oasis water pool (x=5..30, y=32..39)
    cv.rect(5, 32, 30, 39, c("teal", 2))
    cv.rect(6, 33, 29, 38, c("teal", 3))
    cv.rect(8, 34, 26, 37, c("glass", 4))
    # Water ripples & foam around wheel base
    for rx_p, ry_p in ((9, 35), (14, 37), (21, 35), (25, 37)):
        cv.hline(rx_p, rx_p + 3, ry_p, c("teal", 5))
    cv.hline(11, 16, 36, c("white", 6))

    # Front sandstone basin curb (3/4 top lip y=39..41, front wall y=42..44)
    cv.rect(2, 39, 33, 41, c("cream", 5))
    cv.hline(3, 32, 39, c("stone", 2))
    cv.rect(2, 42, 33, 44, c("cream", 2))
    for mx in (9, 17, 25):
        cv.vline(mx, 39, 44, c("stone", 2))
    cv.hline(2, 33, 44, c("stone", 0))
    cv.vline(2, 29, 44, c("stone", 0))

    # Elevated Carved Sandstone Aqueduct / Irrigation Trough on right (x=25..46, y=15..44)
    # Stone pier & arched support (y=24..44)
    cv.rect(26, 24, 46, 44, c("cream", 3))
    cv.rect(27, 25, 45, 43, c("cream", 2))
    # Recessed dark arch under aqueduct
    cv.ellipse_fill(37.0, 38.0, 4.5, 6.5, c("stone", 0))
    cv.rect(33, 38, 41, 44, c("stone", 0))
    cv.ellipse_ring(37.0, 37.5, 5.2, 7.0, 1.1, c("cream", 4))
    for my in (28, 33, 38):
        cv.hline(26, 32, my, c("stone", 2))
        cv.hline(42, 46, my, c("stone", 2))
    cv.vline(26, 15, 44, c("stone", 0))
    cv.vline(46, 15, 44, c("stone", 0))
    cv.hline(26, 32, 44, c("stone", 0))
    cv.hline(42, 46, 44, c("stone", 0))

    # Rear timber axle pier behind wheel
    cv.rect(18, 20, 20, 34, c("darkwood", 2))

    # 3/4 Spoked Dark-Timber Waterwheel (Noria)
    # Back rim at (cx=18.5, cy=19.0, rx=11.5, ry=14.5), Front rim at (cx=14.5, cy=20.0, rx=11.5, ry=14.5)
    angles_deg = [0, 45, 90, 135, 180, 225, 270, 315]
    # Back rim & back spokes first
    for deg in angles_deg:
        rad = math.radians(deg)
        bx = int(round(18.5 + 11.0 * math.cos(rad)))
        by = int(round(19.0 + 14.0 * math.sin(rad)))
        cv.line(18, 19, bx, by, c("darkwood", 2))
    cv.ellipse_ring(18.5, 19.0, 11.8, 14.8, 1.8, c("darkwood", 2))
    cv.ellipse_ring(18.5, 19.0, 11.2, 14.2, 1.2, c("wood", 2))

    # 3/4 Wooden bucket-drum cross-slats joining back rim & front rim
    for deg in range(0, 360, 20):
        rad = math.radians(deg)
        fx = int(round(14.5 + 11.2 * math.cos(rad)))
        fy = int(round(20.0 + 14.2 * math.sin(rad)))
        bx = int(round(18.5 + 11.2 * math.cos(rad)))
        by = int(round(19.0 + 14.2 * math.sin(rad)))
        col = c("cedar", 3) if fy < 16 else c("wood", 2)
        cv.line(fx, fy, bx, by, col)

    # Front wheel spokes & inner bracing ring
    for deg in angles_deg:
        rad = math.radians(deg)
        fx = int(round(14.5 + 11.0 * math.cos(rad)))
        fy = int(round(20.0 + 14.0 * math.sin(rad)))
        cv.line(15, 20, fx, fy, c("wood", 3))
    cv.ellipse_ring(14.5, 20.0, 6.8, 8.6, 1.1, c("wood", 2))

    # Front dark-timber wheel rim (sunlit top-left, rich wood bottom-right)
    for y in range(4, 36):
        for x in range(2, 28):
            d_out = ((x - 14.5) / 12.0) ** 2 + ((y - 20.0) / 15.0) ** 2
            d_in = ((x - 14.5) / 9.8) ** 2 + ((y - 20.0) / 12.6) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                if d_out > 0.88 or d_in < 1.14:
                    cv.dot(x, y, c("darkwood", 0))
                elif x + y < 32:
                    cv.dot(x, y, c("cedar", 4))
                else:
                    cv.dot(x, y, c("wood", 2))

    # Open 3/4 Sandstone Irrigation Trough Top (x=25..46, y=15..24) receiving water!
    cv.rect(25, 15, 46, 24, c("cream", 4))
    cv.hline(25, 46, 15, c("stone", 1))
    cv.hline(26, 45, 16, c("cream", 6))  # back stone lip top plane
    # Sparkling flowing turquoise water channel (x=26..46, y=17..21)
    cv.rect(26, 17, 46, 21, c("teal", 3))
    cv.hline(27, 46, 18, c("glass", 5))
    cv.hline(28, 45, 19, c("teal", 4))
    for fx_w in (29, 35, 41):
        cv.hline(fx_w, fx_w + 2, 18, c("white", 6))
    # Front stone trough lip top plane
    cv.hline(25, 46, 22, c("cream", 5))
    cv.hline(25, 46, 23, c("cream", 3))
    cv.hline(25, 46, 24, c("stone", 1))

    # Clay Scoop Pots lashed around wheel rim + cascading turquoise water!
    pot_angles = [195, 150, 105, 65, 25, 340, 295, 250]
    for deg in pot_angles:
        rad = math.radians(deg)
        px = int(round(16.5 + 11.4 * math.cos(rad)))
        py = int(round(19.5 - 14.2 * math.sin(rad)))
        if py > 37:
            continue
        # Terracotta clay scoop pot (3x4 cluster)
        cv.rect(px - 1, py - 1, px + 2, py + 2, c("brick", 3))
        cv.dot(px - 1, py - 1, c("brick", 5))
        cv.dot(px, py - 1, c("rooftile", 5))
        cv.vline(px + 2, py - 1, py + 2, c("brick", 1))
        cv.hline(px - 1, px + 2, py + 2, c("wood", 0))
        # Rising left pots brimming with water
        if 100 <= deg <= 200:
            cv.hline(px - 1, px + 1, py - 2, c("teal", 4))
            cv.dot(px, py - 2, c("white", 6))

    # Arcs of clear turquoise water pouring from top-right clay pots into sandstone trough!
    for wx, wy in ((21, 7), (22, 8), (24, 9), (25, 11), (26, 13), (27, 15), (28, 17)):
        cv.dot(wx, wy, c("glass", 5))
        cv.dot(wx + 1, wy + 1, c("teal", 4))
    for wx, wy in ((24, 12), (26, 14), (28, 16), (29, 18), (27, 18)):
        cv.dot(wx, wy, c("white", 6))

    # Front A-frame timber axle pier & brass hub bearing (straddling pool front)
    cv.ellipse_fill(14.5, 20.0, 2.6, 2.6, c("yellow", 3))
    cv.dot(14, 19, c("yellow", 5))
    cv.dot(15, 20, c("wood", 0))
    cv.line(14, 22, 11, 39, c("darkwood", 1))
    cv.line(15, 22, 12, 39, c("wood", 3))
    cv.line(15, 22, 18, 39, c("darkwood", 1))
    cv.line(14, 22, 17, 39, c("wood", 2))
    cv.hline(12, 17, 31, c("wood", 2))

    return cv


# ==============================================================================
# 6. de-ogv2-sultan-canopy-throne.png (48x48)
#    Ornate Silk Road domed palace throne dais: 2-step turquoise/sandstone
#    mosaic platform, 4 slender columns, gilded onion-arch canopy & cushions
# ==============================================================================
def build_sultan_canopy_throne() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow
    cv.rect(3, 43, 44, 45, c("stone", 0))
    cv.hline(5, 42, 46, c("ink", 0))

    # Step 1 (Outer Mosaic Platform: x=3..44, top=33..39, front riser=40..44)
    cv.rect(3, 33, 44, 39, c("cream", 4))
    cv.hline(3, 44, 33, c("stone", 1))
    # Turquoise & lapis geometric mosaic tile inlay on Step 1 top
    for ty in range(34, 39, 2):
        for tx in range(5, 43, 3):
            cv.dot(tx, ty, c("teal", 3))
            cv.dot(tx + 1, ty, c("teal", 4))
            cv.dot(tx, ty + 1, c("blue", 2))
    # Step 1 front carved riser
    cv.hline(3, 44, 40, c("yellow", 4))
    cv.rect(3, 41, 44, 43, c("cream", 2))
    for tx in range(5, 43, 4):
        cv.rect(tx, 41, tx + 1, 42, c("teal", 3))
    cv.hline(3, 44, 44, c("stone", 0))
    cv.vline(3, 33, 44, c("stone", 0))
    cv.vline(44, 33, 44, c("stone", 0))

    # Step 2 (Inner Mosaic Dais: x=7..40, top=27..32, front riser=33..35)
    cv.rect(7, 27, 40, 32, c("cream", 5))
    cv.hline(7, 40, 27, c("stone", 1))
    for ty in range(28, 32, 2):
        for tx in range(9, 39, 3):
            cv.dot(tx, ty, c("teal", 4))
            cv.dot(tx + 1, ty + 1, c("blue", 3))
    cv.hline(7, 40, 33, c("yellow", 4))
    cv.rect(7, 34, 40, 35, c("cream", 3))
    cv.hline(7, 40, 35, c("stone", 1))
    cv.vline(7, 27, 35, c("stone", 0))
    cv.vline(40, 27, 35, c("stone", 0))

    # Royal Crimson & Gold Palace Carpet Runner cascading down center steps (x=18..29, y=28..45)
    cv.rect(18, 28, 29, 45, c("red", 2))
    cv.vline(18, 28, 45, c("yellow", 4))
    cv.vline(29, 28, 45, c("yellow", 4))
    cv.rect(20, 29, 27, 44, c("red", 3))
    # Step shadow creases on carpet runner
    for sy in (33, 35, 40, 44):
        cv.hline(19, 28, sy, c("red", 1))
    cv.hline(18, 29, 45, c("yellow", 3))

    # Rear Pair of Slender Carved Columns (x=11..12 and x=35..36, y=14..29)
    for rcx in (11, 35):
        cv.rect(rcx, 14, rcx + 1, 29, c("cream", 3))
        cv.vline(rcx, 14, 29, c("cream", 4))
        cv.hline(rcx - 1, rcx + 2, 28, c("yellow", 3))
        cv.hline(rcx - 1, rcx + 2, 15, c("yellow", 3))

    # Ornate Sultan's High-Back Gilded Throne & Plush Cushions (x=14..33, y=15..32)
    # Gilded onion-arch backrest frame (x=16..31, y=15..25)
    cv.poly_fill([(16, 25), (16, 18), (20, 15), (27, 15), (31, 18), (31, 25)], c("yellow", 3))
    cv.hline(20, 27, 15, c("yellow", 5))
    # Tufted crimson velvet backrest interior
    cv.poly_fill([(18, 25), (18, 19), (21, 17), (26, 17), (29, 19), (29, 25)], c("red", 2))
    cv.rect(20, 18, 27, 24, c("red", 3))
    for ty in (19, 22):
        for tx in (21, 24, 26):
            cv.dot(tx, ty, c("yellow", 4))
    # Turquoise jewel at crest of throne back
    cv.rect(23, 16, 24, 17, c("teal", 4))
    cv.dot(23, 16, c("white", 6))

    # Broad 3/4 Plush Crimson Cushion Seat (x=15..32, y=24..29)
    cv.rect(15, 24, 32, 29, c("red", 3))
    cv.hline(16, 31, 24, c("red", 4))
    cv.hline(15, 32, 28, c("yellow", 4))
    cv.hline(15, 32, 29, c("orange", 2))

    # Silk Turquoise & Gold Bolsters flanking the seat + carved golden armrests
    for side_x, arm_x in ((17, 14), (29, 32)):
        cv.ellipse_fill(side_x + 0.5, 25.0, 2.0, 1.8, c("teal", 4))
        cv.dot(side_x, 24, c("teal", 5))
        cv.rect(arm_x, 22, arm_x + 1, 30, c("yellow", 4))
        cv.dot(arm_x, 22, c("yellow", 5))
        cv.vline(arm_x + 1, 23, 30, c("orange", 2))

    # Gilded cushioned footstool at front of throne (x=20..27, y=30..32)
    cv.rect(20, 30, 27, 31, c("yellow", 4))
    cv.hline(21, 26, 30, c("red", 4))
    cv.hline(20, 27, 32, c("orange", 2))

    # Front Pair of Slender Marble/Gold Columns + Crimson Silk Curtains (x=8..10, x=37..39)
    # Tied-back crimson silk drapes behind front columns
    cv.poly_fill([(9, 15), (14, 15), (12, 21), (10, 26), (9, 26)], c("red", 2))
    cv.poly_fill([(34, 15), (38, 15), (38, 26), (37, 26), (35, 21)], c("red", 2))
    cv.hline(9, 12, 21, c("yellow", 4))
    cv.hline(35, 38, 21, c("yellow", 4))

    for fcx in (8, 37):
        # Plinth base on Step 2 / Step 1 junction
        cv.rect(fcx - 1, 31, fcx + 3, 33, c("yellow", 3))
        cv.hline(fcx - 1, fcx + 3, 31, c("yellow", 5))
        cv.hline(fcx - 1, fcx + 3, 33, c("orange", 2))
        # Slender fluted cream marble shaft with gold rings
        cv.rect(fcx, 15, fcx + 2, 30, c("cream", 4))
        cv.vline(fcx, 15, 30, c("cream", 6))
        cv.vline(fcx + 2, 15, 30, c("stone", 3))
        for ry in (19, 25):
            cv.hline(fcx, fcx + 2, ry, c("yellow", 4))
        # Gilded lotus capital
        cv.rect(fcx - 1, 14, fcx + 3, 15, c("yellow", 4))

    # Ornate Gilded Onion-Arch Canopy Frieze & Cornice (x=6..41, y=9..17)
    cv.rect(6, 9, 41, 15, c("navy", 2))
    # Turquoise & lapis mosaic spandrels
    cv.rect(7, 10, 40, 14, c("teal", 3))
    for tx in range(8, 40, 3):
        cv.dot(tx, 11, c("teal", 5))
        cv.dot(tx + 1, 12, c("navy", 2))
    # Carved multifoil golden onion arch opening in front valence
    cv.poly_fill([(13, 15), (18, 12), (23, 10), (24, 10), (29, 12), (34, 15)], c("ink", 1))
    cv.line(12, 15, 18, 12, c("yellow", 4))
    cv.line(18, 12, 23, 10, c("yellow", 5))
    cv.line(24, 10, 29, 12, c("yellow", 4))
    cv.line(29, 12, 35, 15, c("yellow", 3))
    # Golden cornice & hanging pearl/tassel fringe
    cv.hline(5, 42, 9, c("yellow", 5))
    cv.hline(6, 41, 10, c("orange", 3))
    cv.vline(6, 9, 15, c("yellow", 4))
    cv.vline(41, 9, 15, c("orange", 2))
    for fx in range(7, 41, 2):
        if fx < 14 or fx > 33:
            cv.dot(fx, 16, c("yellow", 4))
            cv.dot(fx, 17, c("yellow", 2))

    # 3/4 Canopy Roof Deck & Merlon Crenellations (x=7..40, y=7..9)
    cv.rect(7, 7, 40, 8, c("teal", 4))
    for mx in range(7, 41, 3):
        cv.rect(mx, 6, mx + 1, 7, c("yellow", 4))
        cv.dot(mx, 6, c("yellow", 5))

    # Central Gilded Ribbed Onion Dome & Spire Finial (cx=23.5, y=1..9)
    dome_rows = [
        (3, 22, 25),
        (4, 19, 28),
        (5, 17, 30),
        (6, 16, 31),
        (7, 16, 31),
        (8, 18, 29),
    ]
    for dy, xa, xb in dome_rows:
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                col = c("orange", 1)
            elif x < 21:
                col = c("yellow", 5)
            elif x < 25:
                col = c("yellow", 4) if (x + dy) % 2 == 0 else c("yellow", 3)
            elif x < 28:
                col = c("yellow", 3)
            else:
                col = c("orange", 2)
            cv.dot(x, dy, col)
    # Specular dome highlight & ribbed seams
    cv.vline(19, 5, 7, c("white", 6))
    cv.vline(23, 4, 8, c("yellow", 4))
    cv.vline(27, 4, 8, c("orange", 3))
    # Golden spire finial at apex (y=0..2)
    cv.rect(23, 1, 24, 2, c("yellow", 5))
    cv.dot(23, 0, c("white", 6))
    cv.dot(24, 0, c("yellow", 4))

    return cv


SPRITES = [
    ("de-ogv2-camel-resting-pack.png", build_camel_resting_pack),
    ("de-ogv2-spice-sacks-scales.png", build_spice_sacks_scales),
    ("de-ogv2-brass-tea-divan.png", build_brass_tea_divan),
    ("de-ogv2-carpet-loom-vertical.png", build_carpet_loom_vertical),
    ("de-ogv2-oasis-noria-wheel.png", build_oasis_noria_wheel),
    ("de-ogv2-sultan-canopy-throne.png", build_sultan_canopy_throne),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, builder in SPRITES:
        cv = builder()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{filename:34s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
