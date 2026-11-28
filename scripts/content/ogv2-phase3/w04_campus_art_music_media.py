#!/usr/bin/env python3
"""OGv2 Phase-3 Agent 4 (P3-04) — Campus Art, Pottery, Music & Broadcast Studio Props.

Pure 1-pass procedural pixel-art generator locked strictly to `fable-city.json`.
Generates 6 1x RGBA sprites into `tiledata/modern-campus/ogv2-phase3-campus/pieces/`:
  1. mc-ogv2-art-sink-canvas-rack.png  (48x32, 3x2 floor)
  2. mc-ogv2-pottery-wheel-kiln.png    (48x32, 3x2 floor)
  3. mc-ogv2-grand-piano-stage.png     (48x48, 3x3 floor)
  4. mc-ogv2-band-drum-amps.png        (48x48, 3x3 floor)
  5. mc-ogv2-broadcast-mixer-desk.png  (48x32, 3x2 floor)
  6. mc-ogv2-broadcast-onair-wall.png  (32x32, 2x2 hang)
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
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Bounds-safe integer pixel canvas with crisp 3/4 drawing primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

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

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: RGBA,
        fill: RGBA | None = None,
    ) -> None:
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

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: RGBA,
        border: RGBA | None = None,
    ) -> None:
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        inside: set[tuple[int, int]] = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        for x, y in inside:
            if border is not None and any(
                (x + dx, y + dy) not in inside
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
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
        im.putdata([col for row in self.buf for col in row])
        return im


# ---------------------------------------------------------------------------
# 1. mc-ogv2-art-sink-canvas-rack.png (48x32, 3x2 floor)
#    Art Room Deep Stainless Wash Sink & Slotted Wooden Canvas Drying Rack
# ---------------------------------------------------------------------------
def build_art_sink_canvas_rack(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # Ground contact shadows for left utility sink & right pine drying rack
    cv.chamfer_rect(2, 29, 25, 30, p.c("pavement", 0), cut=1)
    cv.chamfer_rect(26, 29, 46, 30, p.c("pavement", 0), cut=1)

    # --- LEFT (x=2..24, y=2..29): Deep Double Stainless Utility Wash Sink ---
    # Stainless tubular legs + lower supply shelf (y=22..29)
    cv.rect(3, 22, 4, 29, p.c("steel", 1))
    cv.vline(3, 22, 28, p.c("steel", 4))
    cv.rect(22, 22, 23, 29, p.c("steel", 0))
    cv.vline(22, 22, 28, p.c("steel", 2))
    # Lower slatted stainless utility shelf (y=26..27)
    cv.hline(4, 22, 26, p.c("steel", 4))
    cv.hline(4, 22, 27, p.c("steel", 1))
    # Gesso tub + turpentine solvent tin + sponge under sink (y=23..25)
    cv.box(6, 23, 10, 25, p.c("coolwhite", 1), p.c("white", 6))
    cv.hline(7, 9, 24, p.c("blue", 4))
    cv.box(12, 23, 15, 25, p.c("orange", 2), p.c("yellow", 4))
    cv.px(13, 22, p.c("red", 4))
    cv.rect(17, 24, 19, 25, p.c("teal", 4))

    # Deep industrial stainless front apron (x=2..24, y=18..22)
    cv.box(2, 18, 24, 22, p.c("steel", 0), p.c("steel", 4))
    cv.hline(3, 23, 19, p.c("steel", 5))
    cv.hline(3, 23, 21, p.c("steel", 2))
    cv.vline(3, 18, 21, p.c("steel", 6))
    cv.vline(23, 18, 21, p.c("steel", 2))
    # Paint-stained cotton rag draped over front sink lip (x=6..8, y=18..21)
    cv.rect(6, 18, 8, 20, p.c("cream", 5))
    cv.px(6, 19, p.c("pink", 4))
    cv.px(7, 20, p.c("blue", 4))
    cv.px(8, 21, p.c("cream", 3))

    # Broad 3/4 Top Stainless Sink Deck (x=2..24, y=7..18 -> 12px 3/4 top!)
    cv.box(2, 7, 24, 18, p.c("steel", 0), p.c("steel", 5))
    cv.hline(3, 23, 8, p.c("white", 6))
    cv.hline(3, 23, 17, p.c("steel", 6))

    # Left Deep Wash Basin (x=4..12, y=9..16) filled with cobalt/cyan brush wash water
    cv.box(4, 9, 12, 16, p.c("steel", 1), p.c("glass", 3))
    cv.rect(5, 10, 11, 11, p.c("steel", 2))  # 3/4 north inner steel wall
    cv.vline(5, 10, 15, p.c("steel", 3))     # West inner wall
    # Swirled paint-rinse water pool at bottom of basin (y=12..15)
    cv.rect(6, 12, 11, 15, p.c("glass", 4))
    cv.hline(6, 9, 13, p.c("teal", 4))
    cv.px(7, 12, p.c("glass", 6))
    cv.px(10, 14, p.c("blue", 4))
    cv.px(8, 15, p.c("steel", 1))            # Drain strainer

    # Right Deep Wash Basin (x=14..22, y=9..16) with paint palette & brush jars
    cv.box(14, 9, 22, 16, p.c("steel", 1), p.c("steel", 3))
    cv.rect(15, 10, 21, 11, p.c("steel", 2))  # 3/4 north inner steel wall
    # Paint-splattered wooden kidney palette resting on basin drainboard (x=15..19, y=12..15)
    cv.rect(15, 12, 19, 15, p.c("cedar", 5))
    cv.px(15, 12, p.c("red", 4))
    cv.px(17, 12, p.c("yellow", 5))
    cv.px(19, 13, p.c("blue", 4))
    cv.px(16, 14, p.c("foliage", 5))
    cv.px(18, 15, p.c("wood", 2))            # Thumbhole

    # Stainless Backsplash & Twin Gooseneck Chrome Faucets (x=2..24, y=2..7)
    cv.box(2, 4, 24, 7, p.c("steel", 0), p.c("steel", 4))
    cv.hline(3, 23, 4, p.c("steel", 6))
    # Colorful paint splatter flecks on backsplash
    cv.px(5, 6, p.c("pink", 4))
    cv.px(13, 5, p.c("yellow", 5))
    cv.px(22, 6, p.c("teal", 4))
    # Two arched gooseneck studio faucets (x=8, x=17)
    for fx in (8, 17):
        cv.vline(fx, 3, 7, p.c("steel", 5))
        cv.hline(fx, fx + 2, 2, p.c("white", 6))
        cv.px(fx + 2, 3, p.c("steel", 6))
        cv.px(fx + 2, 4, p.c("glass", 5))    # Water drip
        cv.px(fx - 1, 7, p.c("red", 4))      # Hot tap
        cv.px(fx + 1, 7, p.c("blue", 4))     # Cold tap

    # Two Brush Rinse Jars with Upright Bristles on Right Sink Ledge (x=19..23, y=5..12)
    cv.box(20, 8, 23, 12, p.c("glass", 2), p.c("glass", 5))
    cv.px(21, 9, p.c("white", 6))
    cv.vline(20, 5, 8, p.c("cedar", 5))
    cv.px(20, 4, p.c("red", 4))
    cv.vline(22, 5, 8, p.c("orange", 4))
    cv.px(22, 4, p.c("blue", 4))
    cv.vline(21, 6, 8, p.c("wood", 3))
    cv.px(21, 5, p.c("yellow", 5))

    # --- RIGHT (x=26..45, y=2..29): Slotted Wooden Canvas Drying Rack ---
    # Wooden rack frame & 3/4 slotted top shelf (x=26..45, y=6..13)
    cv.box(26, 6, 45, 28, p.c("wood", 0), p.c("wood", 2))
    # Sunlit 3/4 top deck of wooden rack (y=6..12)
    cv.box(26, 6, 45, 12, p.c("wood", 1), p.c("cedar", 4))
    cv.hline(27, 44, 7, p.c("cedar", 6))
    cv.hline(27, 44, 11, p.c("wood", 3))
    # Sunlit left cheek & shaded right cheek
    cv.vline(27, 12, 27, p.c("cedar", 5))
    cv.vline(44, 12, 27, p.c("wood", 2))
    # Bottom slatted base rail + caster blocks (y=26..29)
    cv.hline(27, 44, 26, p.c("cedar", 4))
    cv.hline(27, 44, 27, p.c("wood", 1))
    cv.rect(27, 28, 29, 29, p.c("wood", 1))
    cv.rect(42, 28, 44, 29, p.c("wood", 0))

    # Row of Acrylic Paint Bottles & Terracotta Brush Cup on Top Shelf (y=2..10)
    bottles = [
        (28, "red", 4),
        (31, "yellow", 4),
        (34, "blue", 4),
        (37, "foliage", 5),
    ]
    for bx, ramp, idx in bottles:
        cv.px(bx, 3, p.c("white", 6))         # Squeeze nozzle cap
        cv.rect(bx, 4, bx + 1, 9, p.c(ramp, idx))
        cv.px(bx, 5, p.c("white", 6))         # Bottle label glint
        cv.px(bx + 1, 9, p.c(ramp, max(0, idx - 2)))
    # Terracotta brush jar on top-right (x=40..43, y=3..9)
    cv.rect(40, 6, 43, 9, p.c("brick", 4))
    cv.hline(40, 43, 6, p.c("brick", 6))
    cv.vline(41, 3, 5, p.c("cedar", 5))
    cv.px(41, 2, p.c("straw", 5))
    cv.vline(42, 4, 5, p.c("kuro", 2))

    # Vertical Wooden Dowel Dividers + 5 Stretched Canvases in 3/4 Slots (y=13..25)
    for dx in (30, 34, 37, 41):
        cv.vline(dx, 13, 25, p.c("cedar", 3))

    # Slot 1 (x=28..29): Primed crisp white canvas on pine stretcher
    cv.vline(28, 14, 25, p.c("cedar", 5))
    cv.vline(29, 13, 25, p.c("white", 6))
    cv.px(29, 25, p.c("coolwhite", 3))

    # Slot 2 (x=31..33): Painted sky & green hills landscape canvas
    cv.vline(31, 13, 25, p.c("white", 6))
    cv.rect(32, 13, 33, 19, p.c("blue", 4))
    cv.px(32, 14, p.c("white", 6))            # Cloud brushstroke
    cv.rect(32, 20, 33, 25, p.c("foliage", 4))
    cv.px(32, 20, p.c("foliage", 6))

    # Slot 3 (x=35..36): Warm cadmium sunset / autumn still-life canvas
    cv.vline(35, 14, 25, p.c("white", 6))
    cv.vline(36, 14, 19, p.c("orange", 4))
    cv.px(36, 16, p.c("yellow", 5))
    cv.vline(36, 20, 25, p.c("red", 3))

    # Slot 4 (x=38..40): Unbleached linen / cream portrait sketch canvas
    cv.vline(38, 13, 25, p.c("cream", 6))
    cv.rect(39, 13, 40, 25, p.c("cream", 4))
    cv.rect(39, 16, 40, 19, p.c("cha", 4))    # Warm umber underpainting
    cv.px(39, 13, p.c("cedar", 5))

    # Slot 5 (x=42..43): Deep cobalt & teal abstract canvas
    cv.vline(42, 14, 25, p.c("white", 5))
    cv.vline(43, 14, 20, p.c("teal", 4))
    cv.vline(43, 21, 25, p.c("navy", 3))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. mc-ogv2-pottery-wheel-kiln.png (48x32, 3x2 floor)
#    Ceramics Studio Electric Pottery Wheel & Octagonal Electric Kiln
# ---------------------------------------------------------------------------
def build_pottery_wheel_kiln(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # Ground shadows under potter's stool, electric wheel & octagonal kiln
    cv.chamfer_rect(2, 28, 23, 30, p.c("pavement", 0), cut=1)
    cv.chamfer_rect(25, 28, 45, 30, p.c("pavement", 0), cut=2)

    # --- LEFT (x=2..23, y=8..29): Electric Pottery Wheel & Wooden Stool ---
    # Potter's Round Wooden Stool at front-left (x=2..9, y=18..29)
    cv.vline(3, 22, 28, p.c("wood", 2))
    cv.vline(4, 22, 29, p.c("cedar", 4))
    cv.vline(7, 22, 29, p.c("cedar", 3))
    cv.vline(8, 22, 28, p.c("wood", 1))
    cv.hline(3, 8, 25, p.c("wood", 3))        # Cross rung
    # Round 3/4 pine seat top (x=2..9, y=18..21)
    cv.chamfer_rect(2, 18, 9, 21, p.c("cedar", 5), border=p.c("wood", 1), cut=1)
    cv.hline(3, 8, 19, p.c("cedar", 6))
    cv.hline(3, 8, 20, p.c("cedar", 4))

    # Electric Pottery Wheel Chassis, Tripod Legs & Foot Pedal (x=9..23, y=18..29)
    cv.vline(10, 21, 28, p.c("steel", 3))
    cv.vline(11, 21, 28, p.c("steel", 5))
    cv.vline(20, 21, 28, p.c("steel", 2))
    cv.vline(21, 21, 28, p.c("steel", 1))
    cv.vline(15, 22, 29, p.c("steel", 2))
    # Powder-coated slate-blue motor deck under splash pan (x=10..22, y=18..22)
    cv.box(10, 18, 22, 22, p.c("tile", 0), p.c("tile", 3))
    cv.hline(11, 21, 19, p.c("tile", 5))
    # Wired variable-speed foot pedal on floor (x=11..14, y=26..29)
    cv.box(11, 26, 14, 29, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(12, 13, 27, p.c("steel", 4))

    # Circular 3/4 Two-Piece Yellow/Cream Splash Pan (x=8..23, y=11..19)
    cv.ellipse(15.5, 15.0, 7.5, 4.2, p.c("straw", 4), border=p.c("wood", 1))
    cv.ellipse(15.5, 15.2, 6.2, 3.1, p.c("soil", 2), border=p.c("straw", 5))
    # Wet clay slip puddle + spinning aluminum wheel-head (x=12..19, y=14..17)
    cv.ellipse(15.5, 15.5, 3.6, 1.8, p.c("steel", 4), border=p.c("steel", 2))
    cv.hline(14, 17, 15, p.c("steel", 6))

    # Freshly Thrown Wet Terracotta Vase Centered on Wheel-Head (x=13..18, y=8..15)
    # Rounded belly (y=11..14), neck (y=10), flared open 3/4 mouth (y=8..9)
    cv.chamfer_rect(13, 11, 18, 14, p.c("brick", 5), border=p.c("brick", 1), cut=1)
    cv.vline(14, 11, 13, p.c("brick", 6))
    cv.px(14, 12, p.c("white", 6))            # Wet clay glaze glint
    cv.vline(17, 11, 14, p.c("brick", 3))
    cv.rect(14, 10, 17, 10, p.c("brick", 4))  # Tapered neck
    # Flared 3/4 rim + dark hollow interior opening
    cv.hline(13, 18, 8, p.c("brick", 6))
    cv.hline(13, 18, 9, p.c("brick", 3))
    cv.hline(14, 17, 8, p.c("soil", 0))       # Hollow vase mouth!
    # Tiny blue water bowl & yellow throwing sponge on side tool tray (x=20..22, y=11..13)
    cv.rect(20, 11, 22, 13, p.c("blue", 4))
    cv.px(21, 11, p.c("yellow", 5))

    # --- RIGHT (x=25..46, y=2..29): Octagonal Top-Loading Electric Ceramic Kiln ---
    # Heavy angle-iron floor stand (x=26..43, y=26..29)
    cv.rect(27, 26, 42, 28, p.c("kuro", 1))
    cv.rect(27, 27, 29, 29, p.c("kuro", 0))
    cv.rect(40, 27, 42, 29, p.c("kuro", 0))
    cv.hline(28, 41, 26, p.c("steel", 3))

    # Octagonal Stainless-Wrapped Firebrick Barrel (x=26..43, y=11..26)
    # 3 distinct vertical facets: Left sunlit (26..29), Front center (30..39), Right shaded (40..43)
    cv.box(26, 11, 43, 26, p.c("steel", 0), p.c("steel", 4))
    # Left sunlit angled facet
    cv.rect(27, 12, 29, 25, p.c("steel", 5))
    cv.vline(27, 12, 25, p.c("white", 6))
    # Front center facet
    cv.rect(30, 12, 39, 25, p.c("steel", 4))
    cv.vline(30, 12, 25, p.c("steel", 5))
    # Right shaded angled facet
    cv.rect(40, 12, 42, 25, p.c("steel", 2))
    cv.vline(42, 12, 25, p.c("steel", 1))
    # Chamfer bottom corners of octagonal barrel
    cv.px(26, 26, p.c("pavement", 0))
    cv.px(43, 26, p.c("pavement", 0))
    cv.hline(28, 41, 26, p.c("steel", 0))

    # Stainless tension cinch bands + firebrick peephole plugs (y=15, y=21)
    for by in (15, 21):
        cv.hline(27, 42, by, p.c("steel", 2))
        cv.hline(28, 38, by - 1, p.c("steel", 6))
        cv.px(31, by, p.c("yellow", 4))       # Tension screw clamp
    # Ceramic peephole bung + glowing orange kiln heat cue (x=35..36, y=18..19)
    cv.rect(35, 18, 36, 19, p.c("brick", 2))
    cv.px(35, 18, p.c("orange", 5))

    # 3/4 Hinged Octagonal Firebrick Top Lid (x=26..43, y=2..12 -> 11px deep 3/4 octagon!)
    cv.chamfer_rect(26, 2, 43, 12, p.c("steel", 4), border=p.c("steel", 0), cut=4)
    cv.chamfer_rect(27, 3, 42, 10, p.c("cream", 5), border=p.c("steel", 5), cut=3)
    # Insulating firebrick mortar course lines across octagonal top plane
    for fy in (5, 7, 9):
        cv.hline(29, 40, fy, p.c("cream", 3))
    for fx in (31, 35, 38):
        cv.vline(fx, 4, 9, p.c("cream", 3))
    cv.hline(30, 39, 4, p.c("cream", 6))      # Sunlit firebrick highlight
    # Ceramic lid vent plug in center of lid
    cv.rect(34, 6, 35, 7, p.c("brick", 4))
    cv.px(34, 6, p.c("orange", 4))
    # Heavy rear spring-loaded lid hinges (x=30..32, x=37..39, y=2..3)
    cv.rect(30, 2, 32, 3, p.c("steel", 2))
    cv.px(31, 2, p.c("steel", 6))
    cv.rect(37, 2, 39, 3, p.c("steel", 2))
    cv.px(38, 2, p.c("steel", 6))
    # Front insulated lid handle & safety latch (x=32..37, y=11..13)
    cv.hline(32, 37, 12, p.c("kuro", 1))
    cv.px(32, 11, p.c("steel", 5))
    cv.px(37, 11, p.c("steel", 5))

    # Side-Mounted Digital PID Kiln Controller Box (x=42..46, y=13..23)
    cv.box(42, 13, 46, 23, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(43, 45, 13, p.c("steel", 5))     # 3/4 sloped controller top
    cv.hline(43, 45, 14, p.c("steel", 4))
    # Glowing red/amber digital temperature LED window (x=43..45, y=15..17)
    cv.rect(43, 15, 45, 17, p.c("kuro", 0))
    cv.hline(43, 45, 16, p.c("orange", 5))
    cv.px(44, 15, p.c("red", 4))
    # Status LEDs & tactile keypad dots (y=19..21)
    cv.px(43, 19, p.c("green", 5))
    cv.px(45, 19, p.c("red", 4))
    cv.px(43, 21, p.c("coolwhite", 5))
    cv.px(44, 21, p.c("yellow", 5))
    cv.px(45, 21, p.c("coolwhite", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. mc-ogv2-grand-piano-stage.png (48x48, 3x3 floor)
#    Music Room Dark-Ebony Concert Grand Piano on Crimson-Bordered Rug
# ---------------------------------------------------------------------------
def build_grand_piano_stage(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 48)

    # --- 1) Crimson-Bordered Acoustic Stage Rug (x=2..45, y=24..46) ---
    cv.hline(3, 44, 46, p.c("pavement", 0))
    # Gold rug fringe ticks on left & right edges
    for ry in range(26, 46, 2):
        cv.px(2, ry, p.c("straw", 4))
        cv.px(2, ry + 1, p.c("straw", 2))
        cv.px(45, ry, p.c("straw", 3))
        cv.px(45, ry + 1, p.c("straw", 1))
    # Rich crimson outer border + burgundy/navy medallion field
    cv.box(3, 25, 44, 45, p.c("maple", 0), p.c("maple", 3))
    cv.box(4, 26, 43, 44, p.c("red", 3), p.c("maple", 1))
    cv.box(6, 28, 41, 42, p.c("yellow", 3), p.c("aka", 1))
    # Subtle woven diamond motif in rug field
    for ry in range(30, 42, 3):
        for rx in range(8, 40, 4):
            cv.px(rx, ry, p.c("maple", 2))

    # --- 2) S-Curved Concert Grand Piano Rim & Golden Harp (x=7..40, y=11..30) ---
    # Row-by-row S-curve right treble bentside (x_left=8, x_right varies smoothly)
    rim_right = {
        11: 24,
        12: 26,
        13: 28,
        14: 29,
        15: 29,
        16: 30,
        17: 31,
        18: 33,
        19: 35,
        20: 37,
        21: 38,
        22: 39,
        23: 39,
        24: 39,
    }
    # Rear tail leg peeking beneath curved tail (x=18..20, y=22..31)
    cv.rect(18, 25, 20, 31, p.c("kuro", 0))
    cv.vline(19, 25, 30, p.c("navy", 1))
    cv.px(19, 31, p.c("yellow", 4))           # Brass caster
    cv.hline(17, 21, 32, p.c("maple", 0))     # Rug shadow

    # Draw Piano Case Rim + Exposed Spruce Soundboard & Golden Cast-Iron Harp
    for y, rx in rim_right.items():
        # Vertical case side wall thickness (3px tall drop below rim at right curve)
        for dy in range(1, 5):
            cv.hline(8, rx, y + dy, p.c("kuro", 1))
            cv.px(8, y + dy, p.c("navy", 0))
            cv.px(rx, y + dy, p.c("kuro", 0))
            if rx - 1 >= 9:
                cv.px(rx - 1, y + dy, p.c("navy", 1))
        # Rim border & golden harp interior
        cv.hline(8, rx, y, p.c("kuro", 0))
        if y >= 13 and rx - 2 >= 10:
            # Golden harp frame + warm spruce soundboard
            cv.hline(10, rx - 2, y, p.c("yellow", 4) if y % 2 == 0 else p.c("cedar", 5))
            cv.px(9, y, p.c("navy", 1))
            cv.px(rx - 1, y, p.c("kuro", 2))

    # Diagonal copper bass strings & silver treble strings + red damper felt inside harp
    for s_off in range(0, 12, 2):
        cv.line(11 + s_off, 14, 15 + s_off, 22, p.c("steel", 5))
    cv.line(11, 15, 24, 22, p.c("orange", 4))  # Overstrung copper bass bridge!
    cv.line(12, 15, 25, 22, p.c("yellow", 5))
    cv.hline(11, 34, 21, p.c("red", 3))        # Crimson damper felt strip
    # Circular soundboard harp ports on right curve
    for hx, hy in ((26, 17), (29, 19), (32, 20)):
        cv.px(hx, hy, p.c("wood", 2))
        cv.px(hx - 1, hy, p.c("yellow", 5))

    # --- 3) Propped 3/4 Curved Dark-Ebony Lid (x=7..36, y=2..19, NO #000000!) ---
    # Hinged along bass spine (x=7..9) and angled open up-right revealing glossy lacquer sheen
    lid_spans = {
        2: (14, 23),
        3: (11, 26),
        4: (9, 28),
        5: (8, 29),
        6: (8, 30),
        7: (8, 31),
        8: (8, 32),
        9: (8, 34),
        10: (8, 35),
        11: (8, 36),
        12: (8, 35),
        13: (8, 26),
        14: (8, 19),
        15: (8, 14),
        16: (8, 11),
    }
    for y, (lx, rx) in lid_spans.items():
        for x in range(lx, rx + 1):
            is_border = (
                x == lx
                or x == rx
                or y == 2
                or (y - 1 in lid_spans and not (lid_spans[y - 1][0] <= x <= lid_spans[y - 1][1]))
                or (y + 1 in lid_spans and not (lid_spans[y + 1][0] <= x <= lid_spans[y + 1][1]))
            )
            if is_border:
                cv.px(x, y, p.c("navy", 0) if x < 16 else p.c("kuro", 0))
            else:
                # Glossy charcoal-navy ebony lacquer with diagonal sky reflection band
                diag = (x - lx) - (y - 2) * 1.4
                if 4.0 <= diag <= 6.2:
                    cv.px(x, y, p.c("kawara", 4))
                elif 6.2 < diag <= 8.0:
                    cv.px(x, y, p.c("navy", 2))
                elif x <= 11:
                    cv.px(x, y, p.c("kawara", 2))
                else:
                    cv.px(x, y, p.c("kuro", 1))
        # Warm polished rim edge along open right lip of lid
        if 5 <= y <= 12:
            cv.px(rx - 1, y, p.c("cha", 4))

    # Gleaming Brass Lid Prop Stick bracing open lid to right rim (x=31..35, y=11..20)
    cv.line(34, 11, 31, 20, p.c("yellow", 5))
    cv.line(35, 12, 32, 20, p.c("yellow", 3))

    # --- 4) Music Rest with Sheet Music, 88-Key Keyboard, Legs & Brass Lyre ---
    # Ebony music desk + open 2-page white musical score (x=16..31, y=19..23)
    cv.box(16, 19, 31, 23, p.c("kuro", 0), p.c("kuro", 2))
    cv.rect(18, 19, 23, 22, p.c("white", 6))
    cv.vline(23, 19, 22, p.c("coolwhite", 3))
    cv.rect(24, 19, 29, 22, p.c("cream", 6))
    cv.hline(19, 22, 20, p.c("kuro", 3))
    cv.hline(19, 21, 21, p.c("kuro", 4))
    cv.hline(25, 28, 20, p.c("kuro", 3))
    cv.hline(25, 27, 21, p.c("kuro", 4))

    # Keyboard Bed & Cheek Blocks (x=8..39, y=24..29)
    cv.box(8, 24, 39, 29, p.c("kuro", 0), p.c("kuro", 1))
    cv.rect(9, 24, 10, 28, p.c("kawara", 2))  # Sunlit left cheek block
    cv.rect(37, 24, 38, 28, p.c("navy", 0))   # Shaded right cheek block
    # 88 Ivory Natural Keys (x=11..36, y=25..27) + Key Fronts (y=28)
    cv.rect(11, 25, 36, 27, p.c("white", 6))
    cv.hline(11, 36, 28, p.c("coolwhite", 4))
    # Rhythmic Ebony Sharp/Flat Key Groups (navy[0]/kuro[0], ZERO #000000!)
    for kx in (12, 14, 17, 19, 21, 24, 26, 29, 31, 33, 35):
        cv.vline(kx, 25, 26, p.c("navy", 0))
    # Golden fallboard crest dot at center of keyslip (x=23..24, y=29)
    cv.hline(23, 24, 29, p.c("yellow", 4))

    # Front-Left & Front-Right Sculpted Legs + Brass Casters (y=30..38)
    for lx in (9, 36):
        cv.rect(lx, 30, lx + 2, 37, p.c("kuro", 0))
        cv.vline(lx + 1, 30, 36, p.c("kawara", 2) if lx < 20 else p.c("navy", 1))
        cv.hline(lx, lx + 2, 38, p.c("yellow", 4))
        cv.px(lx + 1, 38, p.c("yellow", 5))
        cv.hline(lx - 1, lx + 3, 39, p.c("maple", 0))

    # Central Pedal Lyre & 3 Gleaming Brass Pedals (x=21..26, y=30..36)
    cv.vline(22, 30, 35, p.c("kuro", 1))
    cv.vline(25, 30, 35, p.c("kuro", 1))
    cv.hline(21, 26, 35, p.c("kuro", 0))
    for px_x in (21, 23, 26):
        cv.px(px_x, 36, p.c("yellow", 5))

    # --- 5) Cushioned Duet Piano Bench in Foreground (x=15..32, y=37..44) ---
    cv.hline(15, 32, 44, p.c("maple", 0))
    # Tufted charcoal-navy leather cushion top (x=15..32, y=37..40)
    cv.box(15, 37, 32, 40, p.c("navy", 0), p.c("kuro", 2))
    cv.hline(16, 31, 37, p.c("kawara", 3))
    for tx in (19, 23, 28):
        cv.px(tx, 38, p.c("navy", 0))         # Tufted leather buttons
        cv.px(tx + 1, 38, p.c("kawara", 4))
    # Brass height-adjustment knobs on bench sides
    cv.px(14, 39, p.c("yellow", 4))
    cv.px(33, 39, p.c("yellow", 4))
    # 4 Tapered bench legs
    for bx in (16, 18, 29, 31):
        cv.vline(bx, 41, 43, p.c("kuro", 0) if bx in (18, 31) else p.c("kuro", 2))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. mc-ogv2-band-drum-amps.png (48x48, 3x3 floor)
#    Campus Band Club 5-Piece Drum Kit, Guitar Amp Stack & Electric Guitar
# ---------------------------------------------------------------------------
def build_band_drum_amps(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 48)

    # --- 1) Woven Band Studio Acoustic Rug (x=2..45, y=26..46) ---
    cv.chamfer_rect(2, 27, 45, 46, p.c("pavement", 0), cut=2)
    cv.chamfer_rect(3, 27, 44, 45, p.c("pavement", 1), border=p.c("teal", 2), cut=2)
    cv.box(5, 29, 42, 43, p.c("navy", 2), p.c("asphalt", 1))
    for rx in range(7, 41, 4):
        cv.px(rx, 31, p.c("asphalt", 2))
        cv.px(rx + 2, 41, p.c("asphalt", 2))

    # --- 2) LEFT-CENTER (x=2..31, y=7..41): Crimson/Navy 5-Piece Drum Kit ---
    # Round padded drummer throne peeking behind kit (x=15..20, y=12..16)
    cv.ellipse(17.5, 13.5, 2.8, 1.8, p.c("kuro", 2), border=p.c("kuro", 0))
    cv.hline(16, 19, 13, p.c("kuro", 4))

    # 16" Floor Tom on Right (x=23..30, y=23..36)
    cv.box(23, 25, 30, 34, p.c("maple", 0), p.c("maple", 3))
    cv.rect(24, 26, 26, 33, p.c("red", 3))
    cv.hline(24, 29, 30, p.c("navy", 2))      # Navy racing stripe on shell
    for lx in (24, 27, 29):
        cv.vline(lx, 27, 33, p.c("steel", 5)) # Chrome tension rods
    # Floor tom 3/4 coated batter head (y=22..26)
    cv.ellipse(26.5, 24.0, 3.8, 2.0, p.c("white", 6), border=p.c("steel", 4))
    cv.px(26, 24, p.c("coolwhite", 3))
    # Chrome floor tom legs
    cv.vline(23, 34, 37, p.c("steel", 4))
    cv.vline(30, 34, 37, p.c("steel", 3))

    # 14" Snare Drum on Tripod Stand on Left (x=5..12, y=22..36)
    cv.line(8, 30, 6, 36, p.c("steel", 4))
    cv.line(9, 30, 11, 36, p.c("steel", 3))
    cv.vline(8, 29, 36, p.c("steel", 5))
    cv.box(5, 25, 12, 29, p.c("navy", 0), p.c("navy", 3))
    cv.hline(6, 11, 27, p.c("steel", 6))      # Chrome snare shell band
    cv.ellipse(8.5, 24.0, 3.8, 2.0, p.c("white", 6), border=p.c("steel", 5))
    # Pair of hickory drumsticks crossed on snare head!
    cv.line(6, 23, 11, 25, p.c("cedar", 5))
    cv.line(6, 25, 11, 23, p.c("cedar", 6))

    # Central 22" Bass Kick Drum (x=11..23, y=22..38)
    # 3/4 deep crimson shell barrel behind front hoop (y=22..28)
    cv.chamfer_rect(12, 22, 22, 29, p.c("red", 3), border=p.c("maple", 0), cut=2)
    cv.hline(14, 20, 23, p.c("red", 4))
    for lx in (14, 17, 20):
        cv.vline(lx, 23, 26, p.c("steel", 6))
    # Circular front cream resonant bass drumhead (cx=17, cy=32, r=5.5)
    cv.ellipse(17.0, 32.0, 5.5, 5.5, p.c("cream", 5), border=p.c("maple", 1))
    cv.ellipse(17.0, 32.0, 4.4, 4.4, p.c("white", 6), border=p.c("cedar", 5))
    # Clean geometric navy/crimson band emblem + mic port hole (ZERO text!)
    cv.hline(15, 19, 30, p.c("navy", 3))
    cv.hline(14, 20, 31, p.c("red", 4))
    cv.px(17, 29, p.c("yellow", 5))
    cv.rect(18, 33, 19, 34, p.c("kuro", 0))   # Acoustic port hole
    # Chrome kick spurs bracing forward on rug
    cv.line(12, 34, 10, 38, p.c("steel", 5))
    cv.line(22, 34, 24, 38, p.c("steel", 4))

    # Twin Mounted Rack Toms above Bass Drum (x=11..16 & x=18..23, y=15..22)
    for tx0 in (11, 18):
        cv.box(tx0, 17, tx0 + 5, 22, p.c("maple", 0), p.c("red", 3))
        cv.vline(tx0 + 1, 18, 21, p.c("red", 4))
        cv.vline(tx0 + 3, 18, 21, p.c("steel", 5))
        cv.ellipse(tx0 + 2.5, 17.0, 2.8, 1.6, p.c("white", 6), border=p.c("steel", 5))
        cv.px(tx0 + 2, 17, p.c("coolwhite", 3))

    # 3 Golden Brass Cymbals on Chrome Stands:
    # (a) Hi-Hat Pair on Left (x=2..8, y=15..36)
    cv.vline(5, 14, 36, p.c("steel", 5))
    cv.line(5, 32, 3, 36, p.c("steel", 4))
    cv.line(5, 32, 7, 36, p.c("steel", 3))
    cv.hline(2, 8, 19, p.c("yellow", 2))      # Bottom hi-hat edge
    cv.ellipse(5.0, 17.5, 3.4, 1.5, p.c("yellow", 4), border=p.c("yellow", 2))
    cv.hline(3, 6, 17, p.c("yellow", 5))
    cv.px(5, 17, p.c("white", 6))

    # (b) Left Crash Cymbal on Boom Stand (x=4..13, y=7..14)
    cv.vline(9, 12, 22, p.c("steel", 4))
    cv.line(6, 8, 11, 13, p.c("steel", 5))
    cv.ellipse(8.5, 10.0, 4.5, 2.0, p.c("yellow", 4), border=p.c("yellow", 1))
    cv.hline(6, 10, 9, p.c("yellow", 5))
    cv.px(8, 9, p.c("white", 6))              # Brass bell highlight

    # (c) Right 20" Ride Cymbal (x=23..32, y=10..17)
    cv.vline(28, 16, 23, p.c("steel", 4))
    cv.ellipse(27.5, 13.5, 4.8, 2.3, p.c("yellow", 4), border=p.c("yellow", 1))
    cv.hline(25, 29, 12, p.c("yellow", 5))
    cv.hline(25, 30, 14, p.c("orange", 4))
    cv.px(27, 13, p.c("white", 6))

    # --- 3) RIGHT (x=32..46, y=8..44): Stacked Guitar Amp + Electric Guitar ---
    # Top Tube Amplifier Head (x=33..44, y=8..17)
    cv.box(33, 8, 44, 17, p.c("kuro", 0), p.c("kuro", 2))
    cv.rect(34, 9, 43, 10, p.c("kuro", 3))    # 3/4 tolex top plane
    cv.hline(37, 40, 8, p.c("kuro", 1))       # Leather carry handle
    cv.px(36, 8, p.c("steel", 5))
    cv.px(41, 8, p.c("steel", 5))
    # Vintage brushed-gold control faceplate + rotary knobs + red pilot jewel (y=12..14)
    cv.rect(34, 12, 43, 14, p.c("yellow", 4))
    cv.hline(34, 43, 12, p.c("yellow", 5))
    cv.px(35, 13, p.c("red", 4))              # Glowing red power jewel
    for kx in (37, 39, 41, 42):
        cv.px(kx, 13, p.c("kuro", 0))
    # Oxblood/tweed head grille strip (y=15..16)
    cv.rect(34, 15, 43, 16, p.c("straw", 2))

    # 4x12 Speaker Cabinet with Vintage Tweed Grille & Steel Corners (x=32..45, y=18..35)
    cv.box(32, 18, 45, 35, p.c("kuro", 0), p.c("kuro", 1))
    cv.hline(33, 44, 18, p.c("kuro", 3))
    # Chrome corner protectors
    for cx_p, cy_p in ((32, 18), (45, 18), (32, 35), (45, 35)):
        cv.px(cx_p, cy_p, p.c("steel", 5))
    # Textured cane/tweed speaker cloth + 4 subtle 12" speaker cone shadows (x=34..43, y=20..33)
    for gy in range(20, 34):
        for gx in range(34, 44):
            cone = gx in (35, 36, 41, 42) and gy in (22, 23, 29, 30)
            if cone:
                cv.px(gx, gy, p.c("wood", 2))
            else:
                cv.px(gx, gy, p.c("straw", 3 if (gx + gy) % 2 == 0 else 2))

    # Coiled black/slate guitar jack cable on rug (x=30..35, y=37..39)
    cv.hline(31, 34, 38, p.c("kuro", 0))
    cv.px(30, 37, p.c("kuro", 2))
    cv.px(35, 37, p.c("steel", 5))

    # Fiesta-Red / Sunburst Double-Cutaway Electric Guitar on Stand (x=36..45, y=20..44)
    # Dark steel A-frame floor stand legs (y=40..44)
    cv.line(38, 40, 36, 44, p.c("kuro", 0))
    cv.line(43, 40, 45, 44, p.c("kuro", 0))
    cv.hline(37, 44, 42, p.c("steel", 3))
    # Angled maple headstock + 6 chrome tuning pegs (x=40..42, y=20..23)
    cv.rect(40, 20, 41, 23, p.c("cedar", 5))
    cv.vline(42, 20, 22, p.c("steel", 6))
    # Rosewood fretboard & maple neck (x=40..41, y=24..32)
    cv.vline(40, 24, 32, p.c("wood", 2))
    cv.vline(41, 24, 32, p.c("cedar", 4))
    for fy in (25, 27, 29, 31):
        cv.px(40, fy, p.c("steel", 5))
    # Contoured crimson double-cutaway guitar body + white 3-ply pickguard (x=37..44, y=32..41)
    cv.chamfer_rect(37, 33, 44, 41, p.c("red", 3), border=p.c("maple", 0), cut=2)
    cv.px(38, 32, p.c("red", 4))              # Left cutaway horn!
    cv.px(43, 33, p.c("red", 4))              # Right cutaway horn!
    cv.vline(38, 34, 39, p.c("red", 4))
    # Crisp white pickguard + single-coil pickups + chrome tremolo bridge
    cv.rect(39, 34, 42, 39, p.c("white", 6))
    cv.hline(40, 41, 35, p.c("kuro", 1))
    cv.hline(40, 41, 37, p.c("kuro", 1))
    cv.hline(39, 42, 39, p.c("steel", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. mc-ogv2-broadcast-mixer-desk.png (48x32, 3x2 floor)
#    School Broadcasting Booth Audio/Video Mixer Console & Boom Mic
# ---------------------------------------------------------------------------
def build_broadcast_mixer_desk(p: PaletteBank) -> Image.Image:
    cv = Canvas(48, 32)

    # Floor contact shadow & Walnut Studio Console Base (x=2..45, y=21..30)
    cv.chamfer_rect(2, 28, 45, 30, p.c("pavement", 0), cut=2)
    # Recessed dark equipment bay + walnut side cheeks (x=3..44, y=21..29)
    cv.box(3, 21, 44, 29, p.c("wood", 0), p.c("kuro", 1))
    cv.rect(4, 21, 6, 28, p.c("cedar", 4))    # Sunlit left walnut cheek
    cv.vline(4, 21, 28, p.c("cedar", 5))
    cv.rect(41, 21, 43, 28, p.c("wood", 2))   # Shaded right walnut cheek
    cv.vline(43, 21, 28, p.c("wood", 1))

    # Under-desk 19" Rackmount Audio Interface & Patchbay (x=8..21, y=23..27)
    cv.box(8, 23, 21, 27, p.c("kuro", 0), p.c("steel", 2))
    cv.hline(9, 13, 24, p.c("green", 4))      # Rack VU meter bar
    cv.px(14, 24, p.c("yellow", 5))
    cv.px(15, 24, p.c("red", 4))
    for jx in range(9, 20, 2):
        cv.px(jx, 26, p.c("kuro", 0))         # XLR / TRS patch sockets
    # Coiled studio cable under right kneehole
    cv.vline(37, 22, 27, p.c("kuro", 2))

    # --- Acoustic Foam Desktop Riser Bridge (x=4..43, y=10..14) ---
    cv.box(4, 10, 43, 14, p.c("kuro", 0), p.c("kuro", 2))
    cv.hline(5, 42, 10, p.c("steel", 4))      # 3/4 riser top shelf edge
    # Ribbed charcoal acoustic foam wedge trim along riser front (y=12..13)
    for fx in range(5, 42):
        cv.px(fx, 12, p.c("kuro", 3 if fx % 2 == 0 else 1))
        cv.px(fx, 13, p.c("kuro", 1 if fx % 2 == 0 else 2))

    # --- Twin Broadcast Preview Monitors on Riser (y=2..10) ---
    # Monitor stands
    cv.rect(13, 9, 16, 10, p.c("steel", 2))
    cv.rect(31, 9, 34, 10, p.c("steel", 2))

    # LEFT MONITOR (x=7..22, y=2..9): Live Anchor Camera Feed (ZERO text!)
    cv.box(7, 2, 22, 9, p.c("kuro", 0), p.c("blue", 2))
    cv.hline(8, 21, 2, p.c("kuro", 3))        # 3/4 top bezel highlight
    # Studio backdrop + presenter silhouette + lower-third bar
    cv.rect(8, 3, 21, 7, p.c("blue", 3))
    cv.px(9, 3, p.c("red", 4))                # Red tally dot (no English!)
    cv.rect(13, 4, 16, 5, p.c("kinari", 4))   # Student anchor face
    cv.hline(13, 16, 3, p.c("kuro", 1))       # Anchor hair
    cv.rect(12, 6, 17, 7, p.c("navy", 1))     # School uniform blazer
    cv.px(14, 6, p.c("red", 4))               # School tie!
    cv.hline(8, 21, 8, p.c("white", 6))       # Broadcast lower-third bar
    cv.hline(8, 12, 8, p.c("teal", 4))

    # RIGHT MONITOR (x=25..40, y=2..9): Quad Switcher & Stereo Audio Analyzer
    cv.box(25, 2, 40, 9, p.c("kuro", 0), p.c("glass", 0))
    cv.hline(26, 39, 2, p.c("kuro", 3))
    # Top row: 3 mini camera multiview boxes (y=3..5)
    cv.rect(26, 3, 29, 5, p.c("teal", 3))
    cv.rect(31, 3, 34, 5, p.c("orange", 4))
    cv.rect(36, 3, 39, 5, p.c("glass", 4))
    # Bottom row: Colorful real-time EQ / VU spectrum bars (y=6..8)
    bars = [2, 3, 2, 3, 1, 2, 3, 3, 2, 1, 2, 3]
    for i, bh in enumerate(bars):
        bx = 27 + i
        cv.vline(bx, 9 - bh, 8, p.c("green", 4))
        if bh >= 3:
            cv.px(bx, 6, p.c("yellow", 5) if i < 9 else p.c("red", 4))

    # --- Broad 3/4 Angled Mixing Console & Padded Armrest (x=2..45, y=13..21) ---
    cv.chamfer_rect(2, 13, 45, 21, p.c("kuro", 2), border=p.c("kuro", 0), cut=1)
    # Warm padded walnut/leather armrest bolster along front edge (y=20..21)
    cv.hline(3, 44, 20, p.c("cedar", 5))
    cv.hline(3, 44, 21, p.c("wood", 2))

    # Multi-Channel Audio Fader Mixing Board (x=8..30, y=14..19)
    cv.box(8, 14, 30, 19, p.c("steel", 1), p.c("kuro", 1))
    # Rotary EQ/Pan trim row + LED meter bridge (y=14..15)
    fader_xs = [10, 13, 16, 19, 22, 25, 28]
    fader_ys = [17, 16, 17, 18, 16, 17, 16]
    for idx_f, (fx, fy) in enumerate(zip(fader_xs, fader_ys)):
        cv.px(fx, 14, p.c("teal", 4) if idx_f < 5 else p.c("orange", 4))
        cv.vline(fx, 15, 18, p.c("kuro", 0))  # Vertical fader slot
        # Staggered white channel faders, yellow submix, red master fader!
        cap_col = (
            p.c("red", 4)
            if idx_f == 6
            else (p.c("yellow", 5) if idx_f == 5 else p.c("white", 6))
        )
        cv.hline(fx - 1, fx, fy, cap_col)

    # Right Video Switcher Pad + T-Bar Lever + Studio Headphones (x=32..43, y=14..19)
    cv.box(32, 14, 39, 19, p.c("steel", 1), p.c("kuro", 1))
    # Illuminated program/preview switcher buttons
    cv.px(33, 15, p.c("red", 4))
    cv.px(35, 15, p.c("green", 4))
    cv.px(33, 17, p.c("yellow", 5))
    cv.px(35, 17, p.c("white", 6))
    # Chrome video transition T-bar fader
    cv.vline(37, 15, 18, p.c("steel", 3))
    cv.hline(36, 38, 16, p.c("steel", 6))
    # Studio headphones resting on right desk corner (x=40..43, y=15..19)
    cv.hline(41, 42, 15, p.c("steel", 5))
    cv.rect(40, 16, 41, 18, p.c("kuro", 0))
    cv.rect(42, 16, 43, 18, p.c("kuro", 0))
    cv.px(40, 17, p.c("kawara", 4))

    # --- Articulated Boom Arm + Condenser Mic + Round Pop Filter (x=3..10, y=6..17) ---
    cv.rect(3, 15, 4, 17, p.c("steel", 4))    # Desk clamp
    cv.line(3, 14, 2, 9, p.c("kuro", 3))      # Lower scissor boom arm
    cv.line(2, 9, 6, 7, p.c("steel", 5))      # Upper boom arm
    cv.px(2, 9, p.c("yellow", 4))             # Tension knob
    # Condenser microphone body (x=6..7, y=8..11) + circular pop filter (x=7..9, y=9..11)
    cv.rect(6, 8, 7, 11, p.c("steel", 6))
    cv.box(7, 9, 9, 11, p.c("kuro", 0), p.c("kuro", 3))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. mc-ogv2-broadcast-onair-wall.png (32x32, 2x2 wall-mounted `hang` prop)
#    Soundproof Studio Viewing Window & Glowing Red Korean `방송중` Sign Lamp
# ---------------------------------------------------------------------------
def build_broadcast_onair_wall(p: PaletteBank) -> Image.Image:
    cv = Canvas(32, 32)

    # Subtle bottom-right wall drop shadows behind lamp box & acoustic window
    cv.vline(28, 2, 11, p.c("concrete", 1))
    cv.vline(30, 14, 30, p.c("concrete", 1))
    cv.hline(3, 30, 31, p.c("concrete", 1))

    # --- 1) TOP CRIMSON BACKLIT KOREAN `방송중` LAMP BOX (x=4..27, y=0..11) ---
    # 3/4 Top brushed-steel housing thickness (y=0)
    cv.hline(5, 26, 0, p.c("steel", 5))
    cv.px(5, 0, p.c("white", 6))
    cv.px(26, 0, p.c("steel", 3))

    # Heavy dark-slate outer lamp housing (x=4..27, y=1..11)
    cv.box(4, 1, 27, 11, p.c("kuro", 0), p.c("red", 2))
    # Glowing crimson backlit inner bevel (x=5..26, y=2..10)
    cv.box(5, 2, 26, 10, p.c("red", 3), p.c("red", 2))
    cv.hline(6, 25, 2, p.c("red", 4))         # Hot upper LED diffuser glow

    # Pixel-exact Korean Hangul `방 송 중` on y=2..10 (ZERO English letters!)
    # `방` (x=6..11, 6px wide) + `송` (x=14..18, 5px wide) + `중` (x=21..25, 5px wide)
    hangul_rows = [
        # y=2..10 over x=6..25 (20 columns)
        "#.#.#...#...#####",  # y=2
        "#.#.#..#.#...#.#.",  # y=3
        "###.##.#.#.......",  # y=4  (Wait: align exact widths below!)
    ]
    del hangul_rows  # Use explicit per-glyph bitmaps for 100% column precision:

    bang_glyph = [
        "#.#.#.",  # y=2: ㅂ top horns + ㅏ stem
        "#.#.#.",  # y=3: ㅂ upper + ㅏ stem
        "###.##",  # y=4: ㅂ crossbar + ㅏ horizontal arm
        "#.#.#.",  # y=5: ㅂ hollow box + ㅏ stem
        "###.#.",  # y=6: ㅂ bottom bar + ㅏ stem
        "......",  # y=7: 1px clean air gap
        ".###..",  # y=8: ㅇ top
        ".#.#..",  # y=9: ㅇ hollow center
        ".###..",  # y=10: ㅇ bottom
    ]
    song_glyph = [
        "..#..",  # y=2: ㅅ apex
        ".#.#.",  # y=3: ㅅ slopes
        "#...#",  # y=4: ㅅ wide tips
        "..#..",  # y=5: ㅗ vertical stem
        "#####",  # y=6: ㅗ horizontal bar
        ".....",  # y=7: 1px clean air gap
        ".###.",  # y=8: ㅇ top
        ".#.#.",  # y=9: ㅇ hollow center
        ".###.",  # y=10: ㅇ bottom
    ]
    jung_glyph = [
        "#####",  # y=2: ㅈ top bar
        ".#.#.",  # y=3: ㅈ split legs
        ".....",  # y=4: 1px clean air gap
        "#####",  # y=5: ㅜ horizontal bar
        "..#..",  # y=6: ㅜ vertical down-stem
        ".....",  # y=7: 1px clean air gap
        ".###.",  # y=8: ㅇ top
        ".#.#.",  # y=9: ㅇ hollow center
        ".###.",  # y=10: ㅇ bottom
    ]

    for glyphs_x0, glyph in ((6, bang_glyph), (14, song_glyph), (21, jung_glyph)):
        for dy, row_str in enumerate(glyph):
            gy = 2 + dy
            for dx, ch in enumerate(row_str):
                if ch == "#":
                    gx = glyphs_x0 + dx
                    # Warm incandescent white-gold core for glowing backlit sign!
                    cv.px(gx, gy, p.c("white", 6) if dy < 6 else p.c("yellow", 5))
                    # Warm crimson-orange halo on immediate background neighbors
                    for nx, ny in ((gx - 1, gy), (gx + 1, gy)):
                        if 5 <= nx <= 26 and 2 <= ny <= 10 and cv.buf[ny][nx] == p.c("red", 2):
                            cv.px(nx, ny, p.c("red", 3))

    # --- 2) WIDE SOUNDPROOF STUDIO WINDOW & ACOUSTIC WEDGE SURROUND (x=2..29, y=12..30) ---
    # 3/4 Top ledge of acoustic window surround (y=12), tinged with warm red sign glow
    cv.hline(3, 28, 12, p.c("kuro", 3))
    cv.hline(6, 25, 12, p.c("aka", 3))        # Red downward glow cast from `방송중` lamp!

    # Outer Dark-Slate Acoustic Wedge Foam Tile Frame (x=2..29, y=13..30)
    cv.box(2, 13, 29, 30, p.c("kuro", 0), p.c("kuro", 2))
    # Checkerboard alternating vertical/horizontal ribbed acoustic foam wedges on surround
    for wy in range(14, 30):
        for wx in range(3, 29):
            if 6 <= wx <= 25 and 14 <= wy <= 27:
                continue
            tile_parity = ((wx // 3) + (wy // 3)) % 2
            ridge = (wx % 2 == 0) if tile_parity == 0 else (wy % 2 == 0)
            cv.px(wx, wy, p.c("kawara", 2) if ridge else p.c("kuro", 1))

    # Heavy Double-Glazed Soundproof Window Bezel & Deep 3/4 Sill (x=6..25, y=14..27)
    cv.box(6, 14, 25, 27, p.c("kuro", 0), p.c("steel", 3))
    cv.box(7, 15, 24, 26, p.c("steel", 2), p.c("glass", 1))
    # 3/4 Double-pane recessed aluminum sill at bottom of glass (y=25..26)
    cv.hline(8, 23, 25, p.c("steel", 4))
    cv.hline(8, 23, 26, p.c("steel", 5))

    # Interior Broadcast Studio Scene Visible Through Soundproof Glass (x=8..23, y=16..24)
    cv.rect(8, 16, 23, 24, p.c("glass", 1))
    # Perforated studio acoustic back wall + warm booth spotlight
    cv.rect(8, 16, 23, 20, p.c("kawara", 1))
    cv.hline(14, 17, 16, p.c("yellow", 4))    # Warm booth ceiling downlight
    cv.hline(13, 18, 17, p.c("kawara", 3))
    # Studio condenser mic on boom + glowing mixer LEDs inside booth (y=19..24)
    cv.line(10, 23, 12, 19, p.c("steel", 4))
    cv.rect(12, 19, 13, 21, p.c("steel", 6))  # Booth mic
    cv.rect(14, 22, 22, 24, p.c("kuro", 1))   # Booth console silhouette
    cv.px(15, 23, p.c("green", 4))
    cv.px(17, 23, p.c("yellow", 5))
    cv.px(19, 23, p.c("red", 4))
    cv.px(21, 23, p.c("teal", 4))

    # Crisp Diagonal Double-Glazed Acoustic Glass Reflection Streaks
    cv.line(9, 17, 12, 20, p.c("glass", 5))
    cv.line(10, 17, 14, 21, p.c("glass", 4))
    cv.px(9, 17, p.c("white", 6))
    cv.line(19, 21, 22, 24, p.c("glass", 4))

    return cv.to_image()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("mc-ogv2-art-sink-canvas-rack.png", (48, 32), build_art_sink_canvas_rack(pal)),
        ("mc-ogv2-pottery-wheel-kiln.png", (48, 32), build_pottery_wheel_kiln(pal)),
        ("mc-ogv2-grand-piano-stage.png", (48, 48), build_grand_piano_stage(pal)),
        ("mc-ogv2-band-drum-amps.png", (48, 48), build_band_drum_amps(pal)),
        ("mc-ogv2-broadcast-mixer-desk.png", (48, 32), build_broadcast_mixer_desk(pal)),
        ("mc-ogv2-broadcast-onair-wall.png", (32, 32), build_broadcast_onair_wall(pal)),
    ]

    print("| Sprite | Size | Opaque | Colors | pv | av | pure_black | pixel_sha256 | Status |")
    print("|---|---:|---:|---:|---:|---:|---:|---|---|")
    all_ok = True
    for fname, expected_sz, img in specs:
        assert img.size == expected_sz, f"{fname}: expected {expected_sz}, got {img.size}"
        out_path = OUT_DIR / fname
        img.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"| `{fname}` | `{rep.width}x{rep.height}` | {rep.opaque_pixels} | "
            f"{rep.unique_colors} | {rep.palette_violations} | {rep.alpha_violations} | "
            f"{rep.pure_black_pixels} | `{rep.pixel_sha256}` | {status} |"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
