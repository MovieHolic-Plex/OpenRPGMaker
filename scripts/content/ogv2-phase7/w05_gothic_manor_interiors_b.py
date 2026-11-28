#!/usr/bin/env python3
"""OGv2 Phase-7 P7-05: Gothic Manor Crypt, Chapel, Occult Study & Salon Interiors (Pure 1-Pass).

Generates 6 locked-palette 16px-grid 3/4 top-down RPG indoor objects for `gothic_manor` into:
  tiledata/fantasy-ogv2-phase7/pieces/

Sprites:
  1. gm-ogv2-marble-sarcophagus.png   (48x32, 3x2) - Pale carved-stone gothic crypt sarcophagus with knight effigy & roses
  2. gm-ogv2-occult-orrery-desk.png   (48x32, 3x2) - Gothic scholar's mahogany desk with brass armillary, skull, parchment, wax & green lamp
  3. gm-ogv2-iron-maiden-reliquary.png(32x48, 2x3) - Riveted dark-iron upright reliquary cabinet ajar with brass clasps, chains & violet-cyan glow
  4. gm-ogv2-stained-rose-altar.png   (48x48, 3x3) - Gothic chapel crimson-velvet stone altar before stained-glass lancet backdrop & twin candles
  5. gm-ogv2-velvet-chaise-portrait.png(48x32, 3x2) - Tufted crimson-velvet gothic fainting chaise lounge with gilded walnut & teacup side table
  6. gm-ogv2-blood-chalice-sideboard.png(48x32, 3x2) - Carved dark-walnut gothic dining credenza with mirror back, ruby decanters & silver goblets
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
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx_out - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx_out + 1)))
        y0 = max(0, int(math.floor(cy - ry_out - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry_out + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2 if (rx_in > 0 and ry_in > 0) else 9.0
                if d_out <= 1.0 and d_in >= 1.0:
                    self.px[x, y] = col


def draw_rose(cv: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Compact 3x3 / 4x3 crimson velvet rose blossom with dark core & highlight petal."""
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, c("maple", 2))
    cv.dot(cx - 1, cy - 1, c("red", 4 if bright else 3))
    cv.dot(cx, cy - 1, c("red", 3))
    cv.dot(cx - 1, cy, c("red", 3))
    cv.dot(cx, cy, c("maple", 1))
    cv.dot(cx + 1, cy - 1, c("pink", 3) if bright else c("red", 2))
    cv.dot(cx + 1, cy + 1, c("maple", 0))


# ==============================================================================
# 1. gm-ogv2-marble-sarcophagus.png (48x32, 3x2 tiles)
#    Pale carved-stone gothic crypt sarcophagus on stepped plinth with 3/4
#    sculpted knight effigy lid & crimson roses.
# ==============================================================================
def build_marble_sarcophagus() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Grounded bottom-right crypt floor contact shadow
    cv.rect(3, 29, 46, 30, c("kuro", 0))
    cv.hline(5, 45, 31, c("pavement", 0))
    cv.clear(3, 29)
    cv.clear(46, 30)

    # 2) Two-stepped pale crypt limestone plinth (y=25..29)
    # Lower wide plinth step (x=2..45, y=27..29)
    cv.rect(2, 27, 45, 29, c("stone", 1))
    cv.hline(3, 44, 27, c("concrete", 4))
    cv.hline(3, 26, 27, c("concrete", 5))
    cv.hline(3, 44, 28, c("concrete", 2))
    cv.hline(2, 45, 29, c("stone", 0))
    cv.vline(2, 27, 29, c("stone", 0))
    cv.vline(45, 27, 29, c("kuro", 0))
    # Ashlar block seams & subtle crypt moss at plinth joints
    for sx in (10, 19, 28, 37):
        cv.vline(sx, 27, 28, c("stone", 1))
        cv.dot(sx + 1, 28, c("concrete", 3))
    cv.dot(4, 28, c("moss", 1))
    cv.dot(5, 29, c("moss", 2))
    cv.dot(38, 28, c("moss", 1))

    # Upper plinth step (x=4..43, y=25..26)
    cv.rect(4, 25, 43, 26, c("stone", 1))
    cv.hline(5, 42, 25, c("white", 3))
    cv.hline(5, 24, 25, c("white", 4))
    cv.hline(5, 42, 26, c("concrete", 2))
    cv.vline(4, 25, 26, c("stone", 0))
    cv.vline(43, 25, 26, c("stone", 0))

    # 3) Sarcophagus front carved marble chest (x=5..42, y=16..24)
    cv.rect(5, 16, 42, 24, c("concrete", 3))
    cv.vline(5, 16, 24, c("stone", 0))
    cv.vline(42, 16, 24, c("stone", 0))
    cv.hline(6, 41, 16, c("stone", 1))  # deep under-lid cornice shadow
    cv.hline(6, 41, 24, c("concrete", 2))

    # Fluted gothic corner & divider pilasters
    for px in (6, 17, 29, 40):
        cv.vline(px, 17, 24, c("white", 4) if px < 30 else c("concrete", 4))
        cv.vline(px + 1, 17, 24, c("concrete", 2))
        cv.dot(px, 17, c("white", 5))
        cv.dot(px, 24, c("stone", 2))

    # Three gothic pointed trefoil arcade niches on front wall
    niches = [(8, 16), (19, 28), (31, 39)]
    for idx, (nx0, nx1) in enumerate(niches):
        mid = (nx0 + nx1) // 2
        # Recessed dark carved marble arch
        cv.rect(nx0, 18, nx1, 23, c("concrete", 1))
        cv.hline(nx0 + 1, nx1 - 1, 17, c("stone", 1))
        cv.dot(nx0, 18, c("stone", 1))
        cv.dot(nx1, 18, c("stone", 1))
        # Inner pale arch molding
        cv.hline(nx0 + 2, nx1 - 2, 18, c("concrete", 4))
        cv.dot(mid, 17, c("white", 4))
        cv.vline(nx0 + 1, 19, 23, c("concrete", 3))
        cv.vline(nx1 - 1, 19, 23, c("concrete", 2))
        # Sculpted gothic shield / quatrefoil relief inside each niche
        if idx == 1:
            # Center heraldic gilt-stone chalice/fleur relief
            cv.vline(mid, 19, 22, c("yellow", 3))
            cv.hline(mid - 1, mid + 1, 20, c("yellow", 4))
            cv.dot(mid, 19, c("white", 5))
            cv.dot(mid + 1, 22, c("stone", 1))
        else:
            # Side carved marble escutcheon shields
            cv.rect(mid - 1, 19, mid + 1, 21, c("white", 3))
            cv.dot(mid - 1, 19, c("white", 5))
            cv.dot(mid, 22, c("concrete", 4))
            cv.dot(mid + 1, 21, c("concrete", 2))

    # 4) Broad 3/4 Beveled Marble Lid Plane (x=4..43, y=4..15 — 12px height, >37% of sprite)
    # Molded overhanging lid rim (y=14..15)
    cv.hline(4, 43, 15, c("concrete", 2))
    cv.hline(5, 36, 15, c("white", 4))
    cv.hline(4, 43, 14, c("white", 5))
    cv.dot(4, 14, c("stone", 0))
    cv.dot(4, 15, c("stone", 0))
    cv.dot(43, 14, c("stone", 0))
    cv.dot(43, 15, c("stone", 0))

    # Sloped 3/4 top marble deck (x=5..42, y=5..13)
    cv.hline(6, 41, 4, c("stone", 0))  # north back outline
    for y in range(5, 14):
        cv.dot(5, y, c("stone", 0))
        cv.dot(42, y, c("stone", 0))
        for x in range(6, 42):
            if y <= 6:
                col = c("white", 5) if x < 30 else c("white", 4)
            elif y <= 11:
                col = c("white", 4) if (x + y) % 7 != 0 else c("coolwhite", 3)
            else:
                col = c("coolwhite", 3) if x < 28 else c("concrete", 4)
            cv.dot(x, y, col)
        # Left bevel highlight & right bevel shade
        cv.dot(6, y, c("white", 6) if y < 12 else c("white", 5))
        cv.dot(41, y, c("concrete", 3))

    # Subtle diagonal grey-blue marble veining across lid corners
    for vx, vy in ((7, 6), (8, 7), (9, 7), (37, 6), (38, 7), (39, 8), (39, 12), (40, 12)):
        cv.dot(vx, vy, c("coolwhite", 2))

    # Raised inner effigy bier cushion bed (x=8..39, y=6..12)
    cv.rect(8, 6, 39, 12, c("coolwhite", 3))
    cv.hline(8, 39, 6, c("white", 5))
    cv.hline(8, 39, 12, c("concrete", 2))

    # 5) 3/4 Sculpted Recumbent Knight Effigy on the Lid
    # Stone tasseled pillow under head (x=8..13, y=6..11)
    cv.rect(8, 7, 13, 11, c("white", 4))
    cv.hline(9, 12, 7, c("white", 6))
    cv.dot(8, 6, c("white", 5))
    cv.dot(8, 11, c("concrete", 2))
    cv.dot(13, 11, c("concrete", 1))

    # Sculpted Great-Helm / Visored Knight Head (x=10..15, y=6..11)
    cv.rect(10, 7, 14, 10, c("white", 5))
    cv.hline(11, 13, 6, c("white", 6))  # bright top helm ridge
    cv.vline(12, 7, 10, c("white", 6))  # nasal/visor crest
    cv.dot(13, 8, c("stone", 1))        # visor eye slit upper
    cv.dot(13, 9, c("stone", 1))        # visor eye slit lower
    cv.hline(10, 14, 11, c("concrete", 1))  # shadow beneath helm

    # Sculpted Pauldrons, Breastplate & Praying Gauntlets (x=15..24, y=6..11)
    cv.rect(15, 6, 23, 11, c("white", 4))
    cv.hline(15, 22, 6, c("white", 6))   # north-lit shoulder armor
    cv.rect(15, 7, 17, 10, c("white", 5))  # gorget & pauldron
    cv.hline(15, 23, 11, c("concrete", 1))  # south relief undercut shadow
    # Folded gauntlets praying at chest (x=18..21, y=8..9)
    cv.rect(18, 8, 21, 9, c("white", 6))
    cv.dot(19, 10, c("concrete", 2))

    # Carved Stone Longsword down the effigy centerline (x=20..35, y=8..10)
    cv.dot(19, 9, c("yellow", 3))        # tarnished gilt pommel
    cv.vline(21, 7, 11, c("white", 6))   # cruciform sword crossguard
    cv.dot(21, 7, c("yellow", 4))
    cv.dot(21, 11, c("concrete", 2))
    cv.hline(22, 35, 9, c("white", 6))   # lit sword blade ridge
    cv.hline(22, 34, 10, c("concrete", 2))  # blade shadow

    # Pleated Surcoat, Greaves & Sabatons Resting Against Carved Hound (x=24..39, y=7..11)
    for gx in range(24, 35):
        cv.dot(gx, 7, c("white", 5) if gx % 2 == 0 else c("coolwhite", 4))
        cv.dot(gx, 8, c("white", 4))
        cv.dot(gx, 11, c("concrete", 1))
    # Armored knee cops at x=29..30 and sabatons pointing up at x=35..36
    cv.dot(29, 7, c("white", 6))
    cv.dot(29, 8, c("white", 6))
    cv.vline(35, 7, 10, c("white", 6))
    cv.vline(36, 8, 11, c("coolwhite", 3))
    # Tiny loyal stone hound at the knight's feet (x=37..39, y=8..11)
    cv.rect(37, 8, 38, 10, c("white", 4))
    cv.dot(37, 8, c("white", 6))
    cv.dot(39, 9, c("concrete", 3))
    cv.hline(37, 39, 11, c("concrete", 1))

    # 6) Fresh Crimson Gothic Roses & Thorny Stems Laid Across the Sarcophagus (x=22..33, y=10..16)
    # Dark leafy stems trailing diagonally from lid edge
    cv.line(23, 11, 32, 14, c("foliage", 1))
    cv.line(25, 13, 30, 15, c("foliage", 0))
    for lx, ly in ((22, 11), (25, 11), (29, 12), (32, 13), (31, 15)):
        cv.dot(lx, ly, c("foliage", 3))
        cv.dot(lx + 1, ly, c("foliage", 2))
    # Three lush crimson roses
    draw_rose(cv, 24, 12, bright=True)
    draw_rose(cv, 28, 13, bright=True)
    draw_rose(cv, 26, 14, bright=False)
    # Single fallen crimson rosebud & petals on the upper marble plinth step
    cv.dot(27, 25, c("red", 3))
    cv.dot(28, 25, c("maple", 2))
    cv.dot(26, 25, c("foliage", 2))
    cv.dot(30, 27, c("red", 4))

    return cv


# ==============================================================================
# 2. gm-ogv2-occult-orrery-desk.png (48x32, 3x2 tiles)
#    Gothic scholar's mahogany desk with clear 3/4 top holding a brass celestial
#    armillary, pale skull, parchment, red wax & green lamp.
# ==============================================================================
def build_occult_orrery_desk() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Floor contact shadow (y=28..30)
    cv.rect(4, 29, 45, 30, c("kuro", 0))
    cv.hline(6, 16, 31, c("darkwood", 0))
    cv.hline(32, 44, 31, c("darkwood", 0))
    cv.rect(16, 27, 31, 29, c("kuro", 0))  # shadow inside kneehole

    # 2) Twin-Pedestal Carved Gothic Mahogany Desk Base (x=4..43, y=18..29)
    # Deep recessed kneehole back modesty panel (x=16..31, y=18..26)
    cv.rect(16, 18, 31, 26, c("darkwood", 1))
    cv.hline(16, 31, 18, c("darkwood", 0))
    # Gothic pointed-arch kneehole valance (y=18..21)
    cv.hline(16, 31, 19, c("brick", 1))
    cv.hline(16, 20, 20, c("darkwood", 2))
    cv.hline(27, 31, 20, c("darkwood", 2))
    cv.dot(16, 21, c("darkwood", 1))
    cv.dot(17, 21, c("brick", 2))
    cv.dot(30, 21, c("brick", 2))
    cv.dot(31, 21, c("darkwood", 1))
    # Gilt carved medallion in center apron
    cv.dot(23, 19, c("yellow", 4))
    cv.dot(24, 19, c("yellow", 2))

    # Left mahogany drawer pedestal (x=4..15, y=18..29)
    cv.rect(4, 18, 15, 28, c("darkwood", 2))
    cv.vline(4, 18, 29, c("darkwood", 0))
    cv.vline(15, 18, 29, c("darkwood", 0))
    cv.vline(5, 18, 27, c("brick", 3))  # lit left pilaster
    for dy0, dy1 in ((19, 22), (24, 27)):
        cv.rect(6, dy0, 14, dy1, c("darkwood", 1))
        cv.rect(7, dy0 + 1, 13, dy1 - 1, c("brick", 2))
        cv.hline(7, 13, dy0 + 1, c("cha", 3))
        # Brass drop-pull
        cv.dot(10, dy0 + 1, c("yellow", 4))
        cv.dot(10, dy0 + 2, c("yellow", 2))
    # Carved bracket feet left
    cv.rect(4, 28, 6, 29, c("darkwood", 1))
    cv.dot(5, 28, c("cha", 3))
    cv.rect(13, 28, 15, 29, c("darkwood", 1))

    # Right mahogany gothic tracery cabinet pedestal (x=32..43, y=18..29)
    cv.rect(32, 18, 43, 28, c("darkwood", 2))
    cv.vline(32, 18, 29, c("darkwood", 0))
    cv.vline(43, 18, 29, c("darkwood", 0))
    cv.vline(33, 18, 27, c("cha", 3))
    cv.rect(34, 19, 41, 27, c("darkwood", 1))
    cv.rect(35, 20, 40, 26, c("brick", 2))
    # Pointed gothic lancet panel relief on door
    cv.hline(36, 39, 20, c("cha", 4))
    cv.vline(35, 21, 26, c("cha", 3))
    cv.vline(37, 21, 25, c("darkwood", 2))
    cv.dot(35, 23, c("yellow", 4))  # brass keyhole plate
    # Carved bracket feet right
    cv.rect(32, 28, 34, 29, c("darkwood", 1))
    cv.rect(41, 28, 43, 29, c("darkwood", 1))
    cv.dot(42, 28, c("darkwood", 0))

    # 3) Broad 3/4 Mahogany Desktop Plane (x=3..44, y=7..17 — 11px deep clear top plane)
    # Molded overhanging desktop front edge (y=16..17)
    cv.hline(3, 44, 17, c("darkwood", 0))
    cv.hline(4, 43, 16, c("cha", 4))
    cv.hline(4, 24, 16, c("cha", 5))
    cv.dot(3, 16, c("darkwood", 0))
    cv.dot(44, 16, c("darkwood", 0))

    # Top surface (x=3..44, y=7..15)
    cv.hline(4, 43, 7, c("darkwood", 0))  # north edge outline
    for y in range(8, 16):
        cv.dot(3, y, c("darkwood", 0))
        cv.dot(44, y, c("darkwood", 0))
        for x in range(4, 44):
            col = c("brick", 3) if (x + y * 2) % 6 != 0 else c("cha", 3)
            if y == 8:
                col = c("cha", 4)
            cv.dot(x, y, col)
        cv.dot(4, y, c("cha", 5) if y < 13 else c("cha", 4))
        cv.dot(43, y, c("darkwood", 2))

    # Inset dark slate-plum leather blotter pad in center of 3/4 top (x=9..38, y=9..14)
    cv.rect(9, 9, 38, 14, c("ink", 1))
    cv.hline(9, 38, 9, c("darkwood", 1))
    cv.hline(10, 37, 10, c("ink", 2))
    # Gold-tooled corner accents on blotter
    for bx, by in ((10, 10), (37, 10), (10, 14), (37, 14)):
        cv.dot(bx, by, c("yellow", 3))

    # 4) Props on the 3/4 Desktop
    # (A) Brass Celestial Armillary Sphere / Orrery (left, x=6..17, y=1..13)
    # Cast shadow on desk
    cv.ellipse_fill(12.5, 12.5, 4.2, 1.6, c("darkwood", 0))
    # Stepped mahogany & brass pedestal base
    cv.hline(9, 15, 12, c("darkwood", 1))
    cv.hline(10, 14, 11, c("yellow", 3))
    cv.dot(11, 11, c("yellow", 4))
    cv.vline(12, 9, 11, c("yellow", 2))
    # Outer brass meridian ring (cx=12, cy=5.5, rx=5.2, ry=4.6)
    cv.ellipse_ring(12.0, 5.5, 5.3, 4.7, 3.9, 3.4, c("yellow", 2))
    # Top-left bright specular arc on outer ring
    for ax, ay in ((8, 3), (9, 2), (10, 1), (11, 1), (12, 1), (7, 4), (7, 5)):
        cv.dot(ax, ay, c("yellow", 5) if ay <= 2 else c("yellow", 4))
    # Inner armillary ring & tilted ecliptic band
    cv.ellipse_ring(12.0, 5.5, 3.3, 2.8, 2.1, 1.7, c("orange", 3))
    cv.line(7, 7, 17, 4, c("yellow", 4))
    cv.line(8, 8, 16, 5, c("yellow", 2))
    # Polar axis spindle + finial
    cv.line(10, 1, 14, 9, c("yellow", 1))
    cv.dot(12, 0, c("yellow", 4))
    # Glowing brass Sun core + tiny azure & teal planet beads
    cv.dot(12, 5, c("yellow", 5))
    cv.dot(12, 6, c("orange", 4))
    cv.dot(9, 5, c("teal", 4))
    cv.dot(15, 6, c("blue", 4))

    # (B) Unrolled Parchment Scroll, Red Wax Seal & Quill (center, x=18..30, y=8..17)
    cv.rect(19, 10, 29, 15, c("darkwood", 0))  # subtle paper shadow
    cv.rect(18, 9, 28, 14, c("cream", 5))
    cv.hline(18, 28, 9, c("cream", 6))   # rolled top edge of scroll
    cv.hline(18, 28, 10, c("cream", 4))
    cv.hline(19, 27, 14, c("cream", 6))  # lower curled lip
    cv.vline(18, 9, 14, c("cream", 3))
    cv.vline(28, 9, 14, c("cream", 3))
    # Non-text occult geometric diagram (circle + inscribed star dots, ZERO letters/numerals)
    cv.dot(21, 11, c("brick", 2))
    cv.dot(23, 11, c("brick", 2))
    cv.dot(22, 12, c("red", 3))
    cv.dot(20, 12, c("ink", 1))
    cv.dot(24, 12, c("ink", 1))
    cv.dot(21, 13, c("ink", 1))
    cv.dot(23, 13, c("ink", 1))
    # Crimson Wax Seal & Twin Ribbons overhanging front lip (x=25..27, y=13..17)
    cv.rect(25, 13, 27, 15, c("red", 3))
    cv.dot(25, 13, c("red", 4))
    cv.dot(26, 14, c("maple", 2))
    cv.dot(27, 15, c("maple", 1))
    cv.vline(25, 16, 17, c("red", 2))    # left silk ribbon tail
    cv.vline(27, 16, 17, c("maple", 3))  # right silk ribbon tail

    # Dark inkwell & white feather quill (x=28..31, y=7..12)
    cv.rect(28, 11, 29, 12, c("kuro", 1))
    cv.dot(28, 11, c("glass", 4))
    cv.line(29, 10, 31, 7, c("white", 6))
    cv.line(30, 10, 31, 8, c("white", 4))
    cv.dot(29, 10, c("yellow", 4))

    # (C) Pale Human Skull (mid-right on 3/4 top, x=31..36, y=9..14)
    cv.hline(32, 36, 14, c("darkwood", 0))  # skull contact shadow
    # Rounded cranium
    cv.hline(32, 35, 9, c("cream", 6))
    cv.rect(31, 10, 36, 12, c("cream", 5))
    cv.dot(31, 10, c("white", 6))
    cv.dot(32, 10, c("white", 6))
    cv.dot(36, 10, c("cream", 3))
    cv.dot(36, 11, c("stone", 3))
    # Hollow dark eye sockets & nasal bridge
    cv.dot(32, 12, c("kuro", 0))
    cv.dot(34, 12, c("kuro", 0))
    cv.dot(33, 12, c("cream", 5))
    # Cheekbones & jaw ridge
    cv.hline(32, 35, 13, c("cream", 4))
    cv.dot(33, 13, c("stone", 1))  # nasal aperture
    cv.dot(35, 13, c("stone", 3))

    # (D) Emerald Green Glass Scholar's Lamp (right-back, x=36..43, y=3..13)
    # Warm golden-green pool of light cast onto the desktop at y=9..12
    cv.hline(37, 42, 9, c("yellow", 5))
    cv.hline(36, 42, 10, c("cream", 5))
    # Weighted brass base & gooseneck stem
    cv.hline(38, 42, 12, c("yellow", 2))
    cv.hline(39, 41, 11, c("yellow", 4))
    cv.vline(41, 7, 11, c("yellow", 3))
    cv.dot(40, 4, c("yellow", 4))  # brass top finial cap
    cv.dot(39, 4, c("yellow", 5))
    # Cased emerald-green glass shade (x=36..43, y=5..8)
    cv.hline(37, 42, 5, c("foliage", 2))
    cv.rect(36, 6, 43, 7, c("green", 3))
    cv.hline(36, 43, 8, c("green", 4))
    # Crisp glass highlights & dark shade outline
    cv.dot(36, 6, c("foliage", 0))
    cv.dot(43, 6, c("foliage", 0))
    cv.hline(37, 39, 6, c("green", 5))
    cv.dot(38, 5, c("green", 5))
    cv.hline(37, 41, 8, c("yellow", 5))  # glowing warm bulb rim under green shade

    return cv


# ==============================================================================
# 3. gm-ogv2-iron-maiden-reliquary.png (32x48, 2x3 tiles)
#    Gothic crypt riveted dark-iron upright reliquary cabinet slightly ajar with
#    brass clasps, chains & eerie violet-cyan glow inside.
# ==============================================================================
def build_iron_maiden_reliquary() -> Canvas:
    cv = Canvas(32, 48)

    # 1) Crypt floor contact shadow (y=44..46)
    cv.rect(4, 44, 28, 46, c("kuro", 0))
    cv.hline(6, 27, 47, c("pavement", 0))
    cv.clear(4, 44)
    cv.clear(28, 46)

    # 2) Heavy Octagonal Crypt Stone & Iron Plinth (x=3..28, y=38..45)
    # 3/4 Top stone ledge of plinth (y=38..40)
    cv.hline(5, 26, 38, c("pavement", 4))
    cv.hline(4, 27, 39, c("pavement", 3))
    cv.hline(4, 13, 39, c("concrete", 4))
    cv.hline(3, 28, 40, c("pavement", 2))
    # Front stone riser (y=41..44)
    cv.rect(3, 41, 28, 44, c("pavement", 1))
    cv.hline(4, 27, 41, c("pavement", 2))
    cv.hline(3, 28, 44, c("kuro", 0))
    cv.vline(3, 40, 44, c("kuro", 0))
    cv.vline(28, 40, 44, c("kuro", 0))
    # Iron corner anchor brackets on plinth
    for bx in (5, 25):
        cv.rect(bx, 41, bx + 1, 43, c("steel", 2))
        cv.dot(bx, 41, c("steel", 4))

    # Eerie cyan-violet light spill on the stone plinth step directly under the ajar gap!
    cv.hline(13, 19, 39, c("navy", 4))
    cv.hline(14, 18, 39, c("teal", 4))
    cv.hline(15, 17, 39, c("glass", 6))
    cv.hline(14, 18, 40, c("teal", 3))
    cv.hline(15, 17, 41, c("navy", 3))

    # 3) Upright Sarcophagus-Shaped Dark-Iron Reliquary Body & 3/4 Top Cowl (y=2..39)
    # Gothic iron spire finial at crest (x=14..17, y=1..3)
    cv.vline(15, 1, 3, c("steel", 4))
    cv.vline(16, 1, 3, c("kuro", 2))
    cv.hline(14, 17, 2, c("yellow", 3))  # tarnished brass cross-collar without text

    # Clear 3/4 Hooded Top Plane of the Iron Casket (x=8..23, y=3..9)
    hood_spans = [
        (3, 11, 20),
        (4, 9, 22),
        (5, 8, 23),
        (6, 7, 24),
        (7, 7, 24),
        (8, 6, 25),
        (9, 6, 25),
    ]
    for y, x0, x1 in hood_spans:
        cv.hline(x0, x1, y, c("kuro", 3) if y <= 6 else c("kuro", 2))
        cv.dot(x0, y, c("kuro", 0))
        cv.dot(x1, y, c("kuro", 0))
        if y >= 4:
            # Top-left metallic 3/4 plane highlight
            cv.hline(x0 + 1, min(x1 - 1, 16), y, c("steel", 4) if y <= 6 else c("steel", 3))
            cv.dot(x0 + 2, y, c("steel", 5))
    # Rivets along the 3/4 top hood seam
    for rx, ry in ((10, 5), (13, 4), (18, 4), (21, 5)):
        cv.dot(rx, ry, c("steel", 5) if rx < 16 else c("steel", 3))

    # Sculpted Iron & Tarnished-Silver Maiden Effigy Cowl (x=7..24, y=8..14)
    cv.rect(7, 8, 24, 14, c("kuro", 2))
    cv.vline(6, 9, 14, c("kuro", 0))
    cv.vline(25, 9, 14, c("kuro", 0))
    # Pointed tarnished-brass gothic halo arch framing face
    cv.hline(11, 18, 7, c("yellow", 3))
    cv.dot(10, 8, c("yellow", 4))
    cv.dot(19, 8, c("yellow", 2))
    cv.vline(10, 9, 12, c("yellow", 2))
    cv.vline(19, 9, 12, c("yellow", 1))
    # Solemn sculpted silver-iron face relief (x=12..17, y=8..13)
    cv.rect(12, 8, 17, 12, c("ibushi", 4))
    cv.hline(12, 15, 8, c("ibushi", 6))
    cv.vline(14, 9, 11, c("ibushi", 6))  # nose bridge
    cv.dot(12, 10, c("kuro", 1))         # closed left eye
    cv.dot(13, 10, c("kuro", 1))
    cv.dot(16, 10, c("kuro", 1))         # closed right eye
    cv.dot(17, 10, c("kuro", 1))
    cv.hline(13, 16, 12, c("ibushi", 3))
    cv.hline(12, 17, 13, c("kuro", 1))   # chin shadow
    # Hairline vertical seam splitting down from chin into the ajar doors
    cv.vline(15, 8, 13, c("teal", 3))

    # 4) Twin Heavy Riveted Iron Doors Slightly Ajar (y=14..39)
    # Tapered anthropomorphic coffin silhouette: widest at shoulders (y=15..22, x=5..26),
    # tapering gently toward ankles (y=35..39, x=7..24)
    for y in range(14, 40):
        if y < 23:
            lx0, rx1 = 5, 26
        elif y < 31:
            lx0, rx1 = 6, 25
        else:
            lx0, rx1 = 7, 24

        # Left door span: lx0 .. 13
        cv.dot(lx0, y, c("kuro", 0))
        for x in range(lx0 + 1, 14):
            col = c("steel", 2) if x <= lx0 + 3 else c("kuro", 2)
            if x == lx0 + 1:
                col = c("steel", 3)
            cv.dot(x, y, col)
        # Violet-indigo rim reflection along inner edge of left door (x=13)
        cv.dot(13, y, c("navy", 4) if y % 3 != 0 else c("pink", 2))

        # Right door swung slightly ajar forward-right: 19 .. rx1 (shifted +1px lower feel)
        for x in range(19, rx1):
            col = c("kuro", 2) if x < rx1 - 2 else c("kuro", 1)
            cv.dot(x, y, col)
        cv.dot(rx1, y, c("kuro", 0))
        # Inner thickness bevel of the ajar right door (x=19..20) lit by the eerie glow
        cv.dot(19, y, c("navy", 4))
        cv.dot(20, y, c("kuro", 3))

        # Eerie Violet-Cyan Glowing Interior Fissure (x=14..18)
        cv.dot(14, y, c("navy", 3) if y in (14, 39) else c("blue", 4))
        cv.dot(15, y, c("teal", 4))
        # Blazing soul-cyan core column with floating arcane motes
        core = c("glass", 6) if (y % 4 != 0) else c("white", 6)
        if y in (14, 38, 39):
            core = c("teal", 4)
        cv.dot(16, y, core)
        cv.dot(17, y, c("glass", 5) if y % 3 != 0 else c("teal", 5))
        cv.dot(18, y, c("pink", 2) if y % 5 == 0 else c("navy", 3))

    # Inward-pointing iron maiden spikes silhouetted inside the glowing gap!
    for sy in (16, 20, 24, 28, 32, 36):
        cv.dot(14, sy, c("kuro", 1))
        cv.dot(15, sy, c("glass", 6))  # glint tip
        cv.dot(18, sy + 1, c("kuro", 1))
        cv.dot(17, sy + 1, c("teal", 5))

    # Horizontal studded iron reinforcement bands & outer hinges
    for by in (15, 22, 29, 35):
        lx0 = 5 if by < 23 else (6 if by < 31 else 7)
        rx1 = 26 if by < 23 else (25 if by < 31 else 24)
        cv.hline(lx0 + 1, 13, by, c("steel", 3))
        cv.hline(20, rx1 - 1, by + 1, c("steel", 2))
        # Bright dome rivets
        for rx in range(lx0 + 2, 13, 3):
            cv.dot(rx, by, c("steel", 5))
        for rx in range(21, rx1 - 1, 3):
            cv.dot(rx, by + 1, c("steel", 4))
        # Tarnished brass outer hinge knuckles
        cv.rect(lx0, by - 1, lx0 + 1, by + 1, c("yellow", 2))
        cv.dot(lx0, by, c("yellow", 4))
        cv.rect(rx1 - 1, by, rx1, by + 2, c("yellow", 1))
        cv.dot(rx1 - 1, by + 1, c("yellow", 3))

    # 5) Heavy Unlatched Brass Clasps at y=19..21 and y=30..32
    for cy in (19, 30):
        # Left brass clasp plate & open hasp tongue
        cv.rect(11, cy, 13, cy + 2, c("yellow", 3))
        cv.dot(11, cy, c("yellow", 5))
        cv.dot(12, cy + 1, c("orange", 3))
        cv.dot(14, cy + 1, c("yellow", 4))  # unlatched brass tongue jutting slightly over glow
        # Right brass catch plate
        cv.rect(19, cy + 1, 21, cy + 3, c("yellow", 3))
        cv.dot(20, cy + 1, c("yellow", 4))
        cv.dot(21, cy + 3, c("yellow", 1))

    # 6) Draped Forged-Iron Chains Hanging to the Crypt Plinth
    # Left chain drape from clasp (11,21) down to plinth shackle (6,41)
    left_chain = [(11, 22), (10, 24), (10, 26), (9, 28), (9, 30), (8, 32), (8, 34), (7, 36), (7, 38), (6, 40)]
    for idx, (cx, cy) in enumerate(left_chain):
        cv.dot(cx, cy, c("steel", 5) if idx % 2 == 0 else c("steel", 3))
        cv.dot(cx + 1, cy + 1, c("kuro", 0))

    # Right chain drape from clasp (21,33) down to coiled chain heap on right plinth (23..27, 41..44)
    right_chain = [(21, 34), (22, 36), (22, 38), (23, 39), (24, 40)]
    for idx, (cx, cy) in enumerate(right_chain):
        cv.dot(cx, cy, c("steel", 4) if idx % 2 == 0 else c("steel", 2))
        cv.dot(cx + 1, cy, c("kuro", 0))
    # Coiled chain pile on right plinth corner
    for cx, cy, ci in ((23, 42, 4), (24, 42, 5), (25, 42, 3), (26, 43, 4), (24, 43, 2), (22, 43, 3)):
        cv.dot(cx, cy, c("steel", ci))

    return cv


# ==============================================================================
# 4. gm-ogv2-stained-rose-altar.png (48x48, 3x3 tiles)
#    Gothic chapel stone altar draped in crimson velvet before a jewel-toned
#    gothic stained-glass lancet backdrop & twin tall candles.
# ==============================================================================
def build_stained_rose_altar() -> Canvas:
    cv = Canvas(48, 48)

    # 1) Grounded Sanctuary Dais & Floor Contact Shadow (y=41..46)
    cv.rect(2, 45, 46, 46, c("kuro", 0))
    cv.hline(4, 45, 47, c("pavement", 0))
    cv.clear(2, 45)
    cv.clear(46, 46)

    # Stone sanctuary platform step (x=2..45, y=42..45)
    cv.rect(2, 42, 45, 45, c("stone", 1))
    cv.hline(3, 44, 42, c("concrete", 4))
    cv.hline(3, 22, 42, c("concrete", 5))
    cv.hline(3, 44, 43, c("concrete", 2))
    cv.hline(2, 45, 45, c("stone", 0))
    cv.vline(2, 42, 45, c("stone", 0))
    cv.vline(45, 42, 45, c("kuro", 0))

    # Crimson velvet sanctuary carpet runner cascading down center step (x=16..31, y=42..45)
    cv.rect(16, 42, 31, 45, c("maple", 2))
    cv.hline(17, 30, 42, c("red", 3))
    cv.vline(16, 42, 45, c("yellow", 3))
    cv.vline(31, 42, 45, c("yellow", 2))
    for tx in range(17, 31, 2):
        cv.dot(tx, 45, c("yellow", 4))  # gold carpet fringe

    # 2) Tall Gothic Stone Reredos & Jewel-Toned Stained-Glass Lancet Backdrop (x=6..41, y=1..29)
    # Twin flanking carved stone buttress pinnacles (x=6..9 and x=38..41, y=4..28)
    for bx0, lit_left in ((6, True), (38, False)):
        # 3/4 pointed pyramid spire cap
        cv.dot(bx0 + 1, 3, c("white", 5) if lit_left else c("concrete", 4))
        cv.dot(bx0 + 2, 3, c("concrete", 3))
        cv.hline(bx0, bx0 + 3, 4, c("concrete", 4) if lit_left else c("concrete", 3))
        cv.rect(bx0, 5, bx0 + 3, 28, c("concrete", 2))
        cv.vline(bx0, 5, 28, c("stone", 0))
        cv.vline(bx0 + 3, 5, 28, c("stone", 0))
        cv.vline(bx0 + 1, 5, 27, c("white", 4) if lit_left else c("concrete", 3))

    # Pointed Gothic Stone Arch Gable with 3/4 Top Roof Bevel (x=10..37, y=1..28)
    for x in range(10, 38):
        dist = abs(x - 23.5)
        y_top = int(1 + (dist * dist) / 24.0)  # graceful pointed gothic ogive arch
        # 2px 3/4 stone roof bevel above the arch
        cv.dot(x, max(0, y_top - 1), c("stone", 0))
        cv.dot(x, y_top, c("white", 5) if x < 24 else c("concrete", 4))
        cv.dot(x, y_top + 1, c("concrete", 4) if x < 24 else c("concrete", 2))
        # Fill stone tracery surround down to y=28
        for y in range(y_top + 2, 28):
            cv.dot(x, y, c("stone", 1))

    # Recessed Stained-Glass Window Opening (x=12..35, y=4..27)
    for y in range(4, 27):
        for x in range(12, 36):
            dist = abs(x - 23.5)
            arch_y = int(3 + (dist * dist) / 19.0)
            if y >= arch_y:
                cv.dot(x, y, c("kuro", 0))  # dark lead came ground

    # (A) Upper Stained-Glass Crimson & Jewel Rose Medallion (cx=23.5, cy=11.0, r=6.2)
    for y in range(5, 18):
        for x in range(16, 32):
            dx = x - 23.5
            dy = y - 11.0
            r2 = dx * dx + dy * dy
            if r2 <= 38.0:
                ang = math.atan2(dy, dx)
                spoke = abs(math.sin(ang * 4.0)) < 0.20
                if r2 >= 30.0:
                    col = c("kuro", 1)  # stone/lead outer rose ring
                elif r2 <= 3.2:
                    col = c("yellow", 5) if r2 <= 1.2 else c("orange", 4)  # golden sun hub
                elif spoke:
                    col = c("kuro", 0)  # radial lead mullions
                elif r2 <= 14.0:
                    # Inner crimson rose petals
                    col = c("red", 5) if (dx + dy) < 0 else c("red", 3)
                else:
                    # Outer jewel petals alternating ruby, sapphire, emerald
                    sector = int(((ang + math.pi) / (2 * math.pi)) * 8) % 4
                    if sector == 0:
                        col = c("red", 4)
                    elif sector == 1:
                        col = c("blue", 5)
                    elif sector == 2:
                        col = c("teal", 5)
                    else:
                        col = c("pink", 4)
                cv.dot(x, y, col)

    # (B) Three Pointed Lancet Panes Below Rose Medallion (y=18..26)
    lancets = [(13, 18, "blue", "teal"), (20, 27, "red", "yellow"), (29, 34, "teal", "blue")]
    for lx0, lx1, main_r, acc_r in lancets:
        lmid = (lx0 + lx1) / 2.0
        for y in range(18, 27):
            for x in range(lx0, lx1 + 1):
                if abs(x - lmid) <= (y - 17) * 0.9 + 1.2:
                    # Diamond quarry lead lattice
                    if (x + y) % 4 == 0 or x in (lx0, lx1):
                        col = c("kuro", 0)
                    elif (x - y) % 5 == 0:
                        col = c(acc_r, 4)
                    else:
                        col = c(main_r, 4 if y < 23 else 3)
                    cv.dot(x, y, col)
    # Stone sill separating backdrop from altar top
    cv.hline(10, 37, 26, c("stone", 2))

    # 3) Foreground Gothic Stone Chapel Altar with Clear 3/4 Top Plane (x=4..43, y=26..42)
    # Broad 3/4 Stone Mensa Top Surface (x=4..43, y=26..33 — 8px deep!)
    cv.hline(5, 42, 26, c("stone", 0))
    for y in range(27, 34):
        cv.dot(4, y, c("stone", 0))
        cv.dot(43, y, c("stone", 0))
        for x in range(5, 43):
            col = c("white", 4) if y <= 29 else c("concrete", 5)
            if x > 32 and y > 30:
                col = c("concrete", 4)
            cv.dot(x, y, col)
        cv.dot(5, y, c("white", 5))
        cv.dot(42, y, c("concrete", 3))

    # Colored stained-glass light dapples kissing the pale stone mensa!
    cv.rect(11, 27, 13, 28, c("blue", 5))
    cv.rect(34, 27, 36, 28, c("teal", 5))

    # Molded overhanging stone mensa lip (y=34)
    cv.hline(4, 43, 34, c("white", 5))
    cv.dot(4, 34, c("stone", 0))
    cv.dot(43, 34, c("stone", 0))
    cv.hline(5, 42, 35, c("stone", 1))

    # Exposed carved stone altar side bays (x=5..13 and x=34..42, y=35..42)
    cv.rect(5, 35, 13, 42, c("concrete", 3))
    cv.rect(34, 35, 42, 42, c("concrete", 2))
    cv.vline(5, 35, 42, c("stone", 0))
    cv.vline(42, 35, 42, c("stone", 0))
    cv.vline(6, 36, 41, c("white", 4))
    # Carved stone quatrefoil recesses on left & right bays
    for qx in (8, 36):
        cv.rect(qx, 37, qx + 3, 40, c("stone", 1))
        cv.dot(qx + 1, 37, c("concrete", 4))
        cv.dot(qx + 2, 37, c("concrete", 4))
        cv.dot(qx, 38, c("concrete", 4))
        cv.dot(qx + 3, 39, c("stone", 0))

    # 4) Lush Crimson Velvet Altar Cloth (Antependium) Over 3/4 Top & Front (x=14..33, y=26..42)
    # 3/4 Top velvet drape (y=26..33)
    for y in range(26, 34):
        for x in range(14, 34):
            col = c("red", 3) if y < 31 else c("red", 4)
            if (x + y) % 5 == 0:
                col = c("maple", 3)
            cv.dot(x, y, col)
        # Gold brocade side borders on top plane
        cv.dot(14, y, c("yellow", 4))
        cv.dot(33, y, c("yellow", 3))

    # Front overhanging crimson velvet frontal (x=14..33, y=34..42)
    cv.hline(14, 33, 34, c("red", 4))  # bright velvet fold at front edge
    for y in range(35, 42):
        for x in range(14, 34):
            fold = (x - 14) % 5
            col = c("maple", 2) if fold in (1, 2) else (c("red", 2) if fold == 0 else c("maple", 1))
            cv.dot(x, y, col)
        cv.dot(14, y, c("yellow", 3))
        cv.dot(33, y, c("yellow", 2))
    # Gold fringe & tassels at y=41..42
    cv.hline(14, 33, 41, c("yellow", 4))
    for gx in range(15, 33, 2):
        cv.dot(gx, 42, c("orange", 3))
    # Embroidered golden rose-sunburst emblem on frontal (x=21..26, y=36..39, NO letters)
    cv.ellipse_ring(23.5, 37.5, 2.6, 2.1, 1.0, 0.8, c("yellow", 4))
    cv.dot(23, 37, c("yellow", 5))
    cv.dot(24, 38, c("red", 4))

    # 5) Twin Tall Brass Altar Candlesticks & Center Golden Reliquary Dish with Roses
    for cx in (9, 38):
        # Shadow on mensa
        cv.hline(cx - 2, cx + 3, 32, c("stone", 1))
        # Ornate tripod brass base (y=29..31)
        cv.hline(cx - 2, cx + 2, 31, c("yellow", 2))
        cv.hline(cx - 1, cx + 1, 30, c("yellow", 4))
        cv.dot(cx - 1, 31, c("yellow", 4))
        # Turned brass stem & wide drip pan (y=23..29)
        cv.vline(cx, 24, 29, c("yellow", 3))
        cv.dot(cx, 26, c("yellow", 5))  # knop
        cv.hline(cx - 2, cx + 2, 23, c("yellow", 4))
        cv.dot(cx - 2, 23, c("yellow", 5))
        # Tall cream beeswax pillar candle (y=17..22)
        cv.rect(cx - 1, 17, cx + 1, 22, c("cream", 5))
        cv.vline(cx - 1, 17, 22, c("cream", 6))
        cv.vline(cx + 1, 17, 22, c("cream", 3))
        # Warm glowing flame & golden aura (y=13..16)
        cv.ellipse_fill(cx, 15.0, 2.4, 2.4, c("orange", 3))
        cv.vline(cx, 14, 16, c("yellow", 5))
        cv.dot(cx, 15, c("white", 6))
        cv.dot(cx, 13, c("orange", 4))

    # Center golden chalice & crimson altar roses on 3/4 velvet mensa (x=20..27, y=26..31)
    cv.hline(21, 26, 31, c("maple", 0))
    cv.hline(22, 25, 30, c("yellow", 4))
    cv.vline(23, 28, 30, c("yellow", 5))
    cv.vline(24, 28, 30, c("yellow", 3))
    cv.hline(21, 26, 27, c("yellow", 5))
    cv.hline(22, 25, 26, c("red", 4))  # ruby wine / rose offering
    draw_rose(cv, 18, 30, bright=True)
    draw_rose(cv, 29, 30, bright=True)
    cv.dot(16, 30, c("foliage", 3))
    cv.dot(31, 30, c("foliage", 2))

    return cv


# ==============================================================================
# 5. gm-ogv2-velvet-chaise-portrait.png (48x32, 3x2 tiles)
#    Tufted crimson-velvet gothic fainting chaise lounge with gilded walnut
#    scrollwork & small round side table with teacup.
# ==============================================================================
def build_velvet_chaise_portrait() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Grounded Contact Shadows under Chaise (left-center) & Side Table (right)
    cv.rect(3, 28, 34, 29, c("kuro", 0))
    cv.hline(5, 33, 30, c("darkwood", 0))
    cv.ellipse_fill(41.0, 29.0, 5.2, 1.6, c("kuro", 0))

    # 2) Tufted Crimson-Velvet Gothic Fainting Chaise Lounge (x=2..34, y=4..29)
    # Asymmetrical sweeping Gothic backrest silhouette:
    # High rolled head-scroll at left (x=2..12, y=5..21), swooping half-back (x=13..25, y=7..16),
    # low scrolled foot-rest end at right (x=27..34, y=14..22)
    back_top: dict[int, int] = {}
    for x in range(3, 27):
        if x <= 7:
            back_top[x] = 6 + (7 - x) // 2
        elif x <= 12:
            back_top[x] = 5
        elif x <= 18:
            back_top[x] = 5 + (x - 12) // 2
        else:
            back_top[x] = 8 + (x - 18) * 2 // 3

    # Carved dark-walnut & gilded scrollwork crest rail along top of backrest
    for x, yt in back_top.items():
        cv.dot(x, yt - 1, c("darkwood", 0))
        # Sinuous walnut crest with gilt highlights
        gilt = x in (8, 9, 10, 11, 16, 22)
        cv.dot(x, yt, c("yellow", 4) if gilt else c("cha", 4))
        cv.dot(x, yt + 1, c("yellow", 2) if gilt else c("darkwood", 2))
    # Ornate pierced gilded acanthus finial at the chaise crest peak (x=8..11, y=3..4)
    cv.hline(8, 11, 4, c("yellow", 4))
    cv.dot(9, 3, c("yellow", 5))
    cv.dot(10, 3, c("orange", 3))
    cv.dot(7, 4, c("darkwood", 0))
    cv.dot(12, 4, c("darkwood", 0))

    # Diamond-tufted crimson velvet backrest body (x=4..26, y=yt+2..16)
    for x in range(4, 26):
        yt = back_top[x] + 2
        for y in range(yt, 17):
            # Diamond button-tuft lattice
            dx = (x + y) % 4
            dy = (x - y) % 4
            if dx == 0 and dy == 0:
                col = c("maple", 0)  # deep velvet button tuft dimple
            elif dx == 1 and dy == 1:
                col = c("red", 4)    # plush upper-left puff highlight
            elif y <= yt + 1:
                col = c("red", 3)
            else:
                col = c("maple", 3) if (x + y) % 2 == 0 else c("red", 2)
            cv.dot(x, y, col)

    # Rolled left scroll-arm with walnut & gilt spiral volute (x=2..7, y=7..22)
    cv.rect(2, 8, 6, 21, c("maple", 2))
    cv.vline(2, 8, 21, c("darkwood", 0))
    cv.vline(3, 8, 20, c("red", 3))
    cv.dot(3, 7, c("darkwood", 0))
    # Front-facing spiral walnut scroll volute on arm end (x=3..6, y=13..21)
    cv.vline(3, 12, 22, c("darkwood", 1))
    cv.vline(4, 13, 22, c("cha", 4))
    cv.dot(5, 14, c("yellow", 4))
    cv.dot(6, 15, c("yellow", 3))
    cv.dot(5, 16, c("darkwood", 1))

    # Low scrolled walnut & velvet foot-end roll at right (x=29..34, y=14..22)
    cv.rect(30, 15, 33, 21, c("maple", 2))
    cv.vline(34, 15, 22, c("darkwood", 0))
    cv.hline(30, 33, 14, c("cha", 4))
    cv.dot(32, 14, c("yellow", 4))
    cv.dot(33, 15, c("yellow", 3))
    cv.vline(33, 16, 22, c("darkwood", 2))

    # Clear, Plush 3/4 Horizontal Crimson-Velvet Seat Cushion Plane (x=6..32, y=15..22 — 8px deep!)
    for y in range(15, 22):
        for x in range(6, 33):
            if y == 15 and x < 25:
                col = c("maple", 1)  # crease where backrest meets seat
            elif (x % 5 == 2) and y in (17, 19):
                col = c("maple", 1)  # subtle seat tuft dimples
            elif y <= 18:
                col = c("red", 4) if x < 24 else c("red", 3)
            elif y <= 20:
                col = c("red", 3) if (x + y) % 3 != 0 else c("maple", 3)
            else:
                col = c("red", 4)  # bright front cushion piping cord!
            cv.dot(x, y, col)
    # Front vertical cushion boxing (y=22)
    cv.hline(5, 32, 22, c("maple", 1))

    # Cylindrical crimson & gold-tasseled bolster pillow nestled against left scroll arm (x=6..11, y=13..19)
    cv.rect(6, 13, 10, 19, c("red", 3))
    cv.vline(7, 13, 18, c("red", 4))
    cv.dot(8, 14, c("pink", 3))
    cv.vline(10, 14, 19, c("maple", 1))
    cv.dot(8, 19, c("yellow", 4))  # gold cord & tassel button
    cv.dot(8, 20, c("orange", 3))

    # Carved Dark-Walnut & Gilded Serpentine Front Apron & Cabriole Legs (x=3..33, y=23..29)
    cv.rect(4, 23, 33, 25, c("darkwood", 2))
    cv.hline(4, 33, 23, c("cha", 3))
    cv.hline(5, 32, 25, c("darkwood", 0))
    # Gilded center shell & scroll carving on apron
    for gx in (10, 17, 18, 19, 26):
        cv.dot(gx, 24, c("yellow", 4) if gx == 18 else c("yellow", 3))
    # Four scrolled cabriole legs (front + 3/4 back depth legs)
    for lx in (4, 17, 31):
        cv.rect(lx, 25, lx + 2, 28, c("darkwood", 1))
        cv.dot(lx, 25, c("yellow", 3))      # gilded cabriole knee
        cv.dot(lx + 1, 26, c("cha", 3))
        cv.dot(lx + 1, 29, c("yellow", 2))  # gilt lion-paw toe
        cv.dot(lx, 29, c("darkwood", 0))

    # 3) Small Round Gothic Walnut & Gilt Pedestal Side Table with Teacup (x=35..46, y=11..29)
    # Turned central baluster pillar & tripod cabriole legs (y=19..29)
    cv.vline(40, 20, 26, c("darkwood", 1))
    cv.vline(41, 20, 26, c("cha", 3))
    cv.hline(39, 42, 23, c("yellow", 3))  # gilt brass collar on pillar
    # Three splayed tripod legs
    cv.line(40, 25, 36, 28, c("darkwood", 2))
    cv.line(40, 26, 37, 29, c("cha", 3))
    cv.dot(36, 29, c("yellow", 3))
    cv.vline(41, 26, 29, c("darkwood", 1))
    cv.dot(41, 29, c("yellow", 3))
    cv.line(41, 25, 45, 28, c("darkwood", 1))
    cv.dot(45, 29, c("yellow", 2))

    # Clear 3/4 Elliptical Round Walnut Tabletop (cx=40.5, cy=16.5, rx=5.5, ry=3.2)
    cv.ellipse_fill(40.5, 17.5, 5.5, 3.0, c("darkwood", 0))  # under-apron rim
    cv.ellipse_fill(40.5, 17.0, 5.4, 2.9, c("darkwood", 2))  # carved apron thickness
    cv.ellipse_fill(40.5, 16.0, 5.5, 3.0, c("darkwood", 0))  # tabletop outline
    cv.ellipse_fill(40.5, 16.0, 4.7, 2.3, c("cha", 4))       # polished walnut 3/4 top
    cv.ellipse_ring(40.5, 16.0, 4.6, 2.2, 3.6, 1.5, c("yellow", 3))  # inlaid gilt rim
    cv.hline(38, 41, 15, c("cha", 5))

    # Delicate Bone-China Teacup & Saucer on the 3/4 Tabletop (x=38..44, y=12..16)
    cv.hline(38, 43, 16, c("coolwhite", 2))  # saucer shadow/rim
    cv.hline(38, 42, 15, c("white", 5))      # porcelain saucer
    # Teacup bowl
    cv.rect(39, 13, 42, 14, c("white", 6))
    cv.dot(42, 14, c("coolwhite", 3))
    cv.dot(43, 13, c("white", 5))            # dainty curved porcelain handle
    cv.dot(43, 14, c("coolwhite", 3))
    # Visible 3/4 crimson rosehip/black tea inside cup + gold rim!
    cv.dot(40, 13, c("red", 3))
    cv.dot(41, 13, c("maple", 2))
    cv.dot(39, 12, c("white", 6))
    cv.dot(40, 12, c("yellow", 4))
    cv.dot(41, 12, c("white", 5))

    return cv


# ==============================================================================
# 6. gm-ogv2-blood-chalice-sideboard.png (48x32, 3x2 tiles)
#    Carved dark-walnut gothic dining credenza with mirror back, ruby crystal
#    decanters & silver goblets on 3/4 top.
# ==============================================================================
def build_blood_chalice_sideboard() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Grounded Floor Contact Shadow (y=29..30)
    cv.rect(3, 29, 45, 30, c("kuro", 0))
    cv.hline(5, 44, 31, c("darkwood", 0))
    cv.clear(3, 29)
    cv.clear(45, 30)

    # 2) Carved Dark-Walnut Gothic Mirror Backboard / Gallery (x=5..42, y=1..12)
    # Turned side walnut finials (x=6..7 and x=40..41, y=2..12)
    for fx, lit in ((6, True), (40, False)):
        cv.dot(fx, 1, c("yellow", 4) if lit else c("yellow", 3))
        cv.rect(fx, 2, fx + 1, 12, c("darkwood", 2))
        cv.vline(fx, 2, 11, c("cha", 4) if lit else c("wood", 3))
        cv.vline(fx + (0 if not lit else 1), 2, 12, c("darkwood", 0))

    # Stepped Gothic Arch Mirror Crest with 3/4 Top Carpentry Thickness (x=8..39, y=1..12)
    for x in range(8, 40):
        if 17 <= x <= 30:
            dist = abs(x - 23.5)
            yt = 1 + int(dist // 2.5)
        else:
            yt = 4
        cv.dot(x, yt, c("darkwood", 0))
        cv.dot(x, yt + 1, c("cha", 5) if x < 24 else c("cha", 3))  # 3/4 top wood rim
        for y in range(yt + 2, 13):
            cv.dot(x, y, c("darkwood", 2))
    # Gilded gothic rosette at the apex of the mirror pediment
    cv.dot(23, 2, c("yellow", 5))
    cv.dot(24, 2, c("yellow", 3))

    # Triptych Beveled Silvered Mercury-Glass Mirror Panes (y=5..11)
    panes = [(9, 16, 6), (18, 29, 4), (31, 38, 6)]
    for px0, px1, py0 in panes:
        for y in range(py0, 12):
            for x in range(px0, px1 + 1):
                # Diagonal antique mirror reflection bands
                diag = (x + y) % 7
                if diag == 0:
                    col = c("white", 5)
                elif diag == 1:
                    col = c("glass", 6)
                elif y <= py0 + 1:
                    col = c("glass", 3)
                else:
                    col = c("glass", 4) if (x + y) % 2 == 0 else c("coolwhite", 3)
                cv.dot(x, y, col)
        # Inner dark frame shadow along top & left of mirror glass
        cv.hline(px0, px1, py0, c("glass", 1))
        cv.vline(px0, py0, 11, c("glass", 2))

    # 3) Broad 3/4 Dark-Walnut Credenza Serving Top Plane (x=2..45, y=12..19 — 8px deep!)
    cv.hline(3, 44, 12, c("darkwood", 0))
    for y in range(13, 19):
        cv.dot(2, y, c("darkwood", 0))
        cv.dot(45, y, c("darkwood", 0))
        for x in range(3, 45):
            col = c("wood", 4) if (x + y * 3) % 5 != 0 else c("cha", 4)
            if y == 13:
                col = c("cha", 5)
            elif y == 18:
                col = c("wood", 3)
            cv.dot(x, y, col)
        cv.dot(3, y, c("cha", 5))
        cv.dot(44, y, c("darkwood", 2))

    # Molded overhanging bullnose walnut edge (y=19..20)
    cv.hline(2, 45, 19, c("cha", 5))
    cv.hline(28, 44, 19, c("cha", 4))
    cv.dot(2, 19, c("darkwood", 0))
    cv.dot(45, 19, c("darkwood", 0))
    cv.hline(3, 44, 20, c("darkwood", 0))

    # 4) Carved Dark-Walnut Credenza Base: 3 Frieze Drawers & 3 Gothic Linenfold Doors (x=3..44, y=21..29)
    cv.rect(3, 21, 44, 28, c("darkwood", 2))
    cv.vline(3, 21, 29, c("darkwood", 0))
    cv.vline(44, 21, 29, c("darkwood", 0))
    cv.vline(4, 21, 27, c("wood", 4))  # lit left corner stile

    # Pilaster dividers at x=16 and x=31
    for dx in (16, 31):
        cv.vline(dx, 21, 28, c("wood", 3))
        cv.vline(dx + 1, 21, 28, c("darkwood", 0))

    bays = [(5, 15), (18, 30), (33, 43)]
    for bx0, bx1 in bays:
        bmid = (bx0 + bx1) // 2
        # Top frieze drawer (y=21..22)
        cv.rect(bx0, 21, bx1, 22, c("wood", 2))
        cv.hline(bx0, bx1, 21, c("wood", 3))
        cv.dot(bmid, 21, c("steel", 5))  # tarnished silver pull
        cv.dot(bmid, 22, c("darkwood", 0))
        # Gothic linenfold carved cabinet door (y=24..27)
        cv.hline(bx0, bx1, 23, c("darkwood", 0))
        cv.rect(bx0, 24, bx1, 27, c("darkwood", 1))
        for lx in range(bx0 + 1, bx1):
            stripe = (lx - bx0) % 3
            if stripe == 1:
                cv.vline(lx, 24, 27, c("wood", 3))
                cv.dot(lx, 24, c("cha", 4))
            elif stripe == 2:
                cv.vline(lx, 24, 27, c("wood", 2))
            else:
                cv.vline(lx, 24, 27, c("darkwood", 0))

    # Molded base plinth & carved bun feet (y=28..29)
    cv.hline(3, 44, 28, c("darkwood", 1))
    for fx in (4, 15, 31, 42):
        cv.rect(fx, 28, fx + 2, 29, c("darkwood", 2))
        cv.dot(fx, 28, c("wood", 3))

    # 5) Props on the 3/4 Serving Top: Silver Tray, Two Ruby Crystal Decanters, Blood Chalice & Silver Goblets
    # Gleaming tarnished-silver serving tray under decanters (x=7..22, y=15..18)
    cv.rect(7, 15, 22, 17, c("steel", 4))
    cv.hline(7, 22, 15, c("white", 5))
    cv.hline(7, 22, 18, c("darkwood", 1))
    cv.rect(8, 16, 21, 17, c("steel", 3))

    # (A) Tall Faceted Ruby Crystal Carafe Decanter (left, x=9..14, y=7..17)
    # Faint ruby reflection in mirror behind it
    cv.rect(10, 9, 13, 11, c("maple", 2))
    # Faceted diamond crystal stopper (y=7..8)
    cv.dot(11, 7, c("white", 6))
    cv.dot(12, 7, c("coolwhite", 4))
    cv.hline(11, 12, 8, c("steel", 5))
    # Slender crystal neck & silver pouring collar (y=9..11)
    cv.vline(11, 9, 11, c("glass", 6))
    cv.vline(12, 9, 11, c("steel", 4))
    # Bulbous ruby-filled crystal body (x=9..14, y=12..16)
    cv.rect(9, 13, 14, 15, c("maple", 2))
    cv.hline(10, 13, 12, c("glass", 5))    # clear crystal shoulder above wine meniscus
    cv.hline(10, 13, 13, c("red", 4))      # glowing crimson meniscus
    cv.rect(10, 14, 12, 15, c("red", 3))
    cv.dot(10, 13, c("white", 6))          # sharp crystal specular glint
    cv.dot(11, 15, c("red", 5))            # internal ruby caustic glow
    cv.vline(14, 13, 15, c("maple", 0))
    cv.hline(10, 13, 16, c("steel", 5))    # crystal base ring

    # (B) Squat Square-Shouldered Ruby Crystal Decanter (x=16..20, y=9..17)
    cv.hline(17, 19, 9, c("white", 6))     # flat cut-crystal stopper
    cv.hline(17, 19, 10, c("coolwhite", 4))
    cv.hline(16, 20, 11, c("glass", 6))    # square crystal shoulder
    cv.rect(16, 12, 20, 16, c("maple", 2))
    cv.hline(17, 19, 12, c("red", 4))
    cv.dot(17, 12, c("white", 6))
    cv.dot(18, 14, c("red", 5))
    cv.vline(20, 12, 16, c("maple", 0))
    cv.hline(16, 20, 16, c("coolwhite", 4))

    # (C) Ornate Silver-Gilt Gothic "Blood Chalice" Centerpiece (x=24..29, y=8..17)
    cv.hline(25, 29, 17, c("darkwood", 1))  # cast shadow on walnut top
    # Flared ornate silver-gilt foot & jeweled knop stem (y=13..16)
    cv.hline(24, 29, 16, c("steel", 4))
    cv.dot(25, 16, c("white", 6))
    cv.hline(25, 28, 15, c("yellow", 4))
    cv.vline(26, 12, 14, c("white", 5))
    cv.vline(27, 12, 14, c("steel", 3))
    cv.dot(26, 13, c("red", 4))             # ruby cabochon jewel on knop!
    cv.dot(27, 13, c("yellow", 4))
    # Wide 3/4 goblet bowl brimming with crimson vintage (x=24..29, y=8..11)
    cv.rect(24, 9, 29, 11, c("steel", 4))
    cv.vline(24, 9, 10, c("white", 6))      # gleaming silver bowl highlight
    cv.vline(25, 10, 11, c("coolwhite", 5))
    cv.vline(29, 9, 11, c("steel", 1))
    cv.hline(24, 29, 8, c("white", 6))      # 3/4 elliptical rim top
    cv.hline(25, 28, 9, c("red", 4))        # crimson pool visible inside 3/4 rim!
    cv.dot(26, 9, c("maple", 2))
    # Single crimson droplet at rim
    cv.dot(25, 10, c("red", 3))

    # (D) Trio of Polished Silver Goblets Arranged in 3/4 Depth (x=31..42, y=9..17)
    goblets = [
        (32, 10, True),   # left-back goblet with wine
        (39, 9, False),   # right-back tall silver goblet
        (35, 11, True),   # foreground goblet overlapping slightly
    ]
    for gx, gy, has_wine in goblets:
        cv.hline(gx, gx + 3, gy + 6, c("darkwood", 1))  # tabletop shadow
        cv.hline(gx, gx + 2, gy + 5, c("steel", 4))
        cv.dot(gx, gy + 5, c("white", 5))
        cv.vline(gx + 1, gy + 3, gy + 4, c("coolwhite", 4))
        cv.rect(gx, gy, gx + 2, gy + 2, c("steel", 3))
        cv.vline(gx, gy, gy + 2, c("white", 6))
        cv.vline(gx + 2, gy, gy + 2, c("steel", 1))
        if has_wine:
            cv.dot(gx + 1, gy, c("red", 3))
        else:
            cv.dot(gx + 1, gy, c("coolwhite", 5))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("gm-ogv2-marble-sarcophagus.png", (48, 32), build_marble_sarcophagus),
        ("gm-ogv2-occult-orrery-desk.png", (48, 32), build_occult_orrery_desk),
        ("gm-ogv2-iron-maiden-reliquary.png", (32, 48), build_iron_maiden_reliquary),
        ("gm-ogv2-stained-rose-altar.png", (48, 48), build_stained_rose_altar),
        ("gm-ogv2-velvet-chaise-portrait.png", (48, 32), build_velvet_chaise_portrait),
        ("gm-ogv2-blood-chalice-sideboard.png", (48, 32), build_blood_chalice_sideboard),
    ]

    failed = False
    for filename, expected_size, fn in builders:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:36s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"| av={rep.alpha_violations} | pure_black={rep.pure_black_pixels} "
            f"| sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
