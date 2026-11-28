#!/usr/bin/env python3
"""OGv2 Phase-6 P6-05: Steampunk Foundry, Alchemy & Clockwork Computing Lab Props.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down pixel-art objects for `steampunk_city`
locked strictly to `harness/object-gen-v2/palettes/fable-city.json`
(pv=0, av=0, pure_black=0, zero English letters):
  1. sp-ogv2-aether-tesla-dynamo.png (48x48, 3x3) - Twin copper-wound Steampunk Aether Dynamo
  2. sp-ogv2-alchem-copper-still.png (48x48, 3x3) - Alchemical copper distillation apparatus
  3. sp-ogv2-automaton-assembly.png  (48x48, 3x3) - Clockwork brass automaton assembly gantry
  4. sp-ogv2-pneumatic-tube-hub.png  (48x48, 3x3) - Brass pneumatic message-capsule dispatch terminal
  5. sp-ogv2-orrery-celestial.png    (48x48, 3x3) - Geared brass celestial planetary orrery
  6. sp-ogv2-difference-engine.png   (64x48, 4x3) - Victorian mechanical cogwheel Difference Engine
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
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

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
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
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

    def sphere(self, cx: float, cy: float, r: float, cols: list[RGBA]) -> None:
        """3D shaded sphere with top-left light source using a 5-stop ramp [outline, shadow, mid, bright, spec]."""
        x0 = max(0, int(math.floor(cx - r - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y0 = max(0, int(math.floor(cy - r - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + r + 1)))
        lx, ly, lz = -0.52, -0.58, 0.63
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / r
                ny = (y - cy) / r
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.80:
                        self.px[x, y] = cols[0]
                    else:
                        nz = math.sqrt(max(0.0, 1.0 - d2))
                        ndotl = nx * lx + ny * ly + nz * lz
                        if ndotl > 0.84:
                            self.px[x, y] = cols[4]
                        elif ndotl > 0.56:
                            self.px[x, y] = cols[3]
                        elif ndotl > 0.22:
                            self.px[x, y] = cols[2]
                        else:
                            self.px[x, y] = cols[1]


def draw_dial(cv: Canvas, cx: int, cy: int, r: int = 3, needle_dir: tuple[int, int] = (1, -1)) -> None:
    """Draw a compact brass-rimmed analog gauge with cream face and red needle (no text)."""
    cv.ellipse_fill(cx, cy, r + 0.4, r + 0.4, c("yellow", 0))
    cv.ellipse_fill(cx, cy, r - 0.2, r - 0.2, c("yellow", 3))
    cv.dot(cx - r + 1, cy - r + 1, c("yellow", 4))
    cv.ellipse_fill(cx, cy, max(1.2, r - 1.1), max(1.2, r - 1.1), c("cream", 6))
    cv.dot(cx, cy, c("kuro", 1))
    cv.dot(cx + needle_dir[0], cy + needle_dir[1], c("red", 3))


# ---------------------------------------------------------------------------
# 1. sp-ogv2-aether-tesla-dynamo.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_aether_tesla_dynamo() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom-right contact shadow
    cv.rect(5, 42, 44, 45, c("kuro", 0))
    cv.hline(7, 43, 46, c("darkwood", 0))
    cv.clear(5, 42)
    cv.clear(44, 45)

    # Stepped heavy cast-iron footing plinth (y=41..44)
    cv.rect(4, 41, 43, 44, c("kuro", 1))
    cv.hline(5, 42, 41, c("steel", 3))
    cv.hline(5, 41, 42, c("steel", 2))
    cv.hline(4, 43, 44, c("kuro", 0))
    # Corner anchor bolts on cast-iron feet
    for bx in (6, 17, 30, 41):
        cv.dot(bx, 42, c("yellow", 3))
        cv.dot(bx, 43, c("yellow", 1))

    # 3/4 Top Deck Plane of Cast-Iron Generator Base (x=5..42, y=26..34, 9px deep)
    cv.rect(5, 26, 42, 34, c("steel", 3))
    cv.hline(6, 41, 26, c("steel", 0))
    cv.vline(5, 27, 41, c("steel", 0))
    cv.vline(42, 27, 41, c("kuro", 0))
    # Sunlit top-left steel deck bevel & riveted deck plates
    cv.hline(6, 40, 27, c("steel", 5))
    cv.hline(6, 39, 28, c("steel", 4))
    cv.vline(6, 27, 33, c("steel", 5))
    cv.hline(6, 41, 33, c("steel", 2))
    cv.hline(5, 42, 34, c("kuro", 1))
    for rx in (7, 18, 29, 40):
        cv.dot(rx, 27, c("yellow", 4))
        cv.dot(rx, 33, c("yellow", 2))

    # Central Recessed Copper-Wound Rotor / Flywheel Armature Well on Top Deck (x=19..28, y=25..33)
    cv.rect(19, 26, 28, 33, c("kuro", 0))
    cv.vline(19, 26, 32, c("steel", 1))
    cv.vline(28, 26, 32, c("steel", 4))
    # Cylindrical copper rotor drum + steel axle bearings
    cv.rect(20, 27, 21, 31, c("steel", 4))
    cv.rect(26, 27, 27, 31, c("steel", 2))
    cv.rect(21, 25, 26, 32, c("orange", 2))
    cv.hline(21, 26, 25, c("orange", 0))
    cv.hline(21, 26, 26, c("orange", 5))
    cv.hline(21, 26, 27, c("orange", 4))
    cv.hline(21, 26, 29, c("rooftile", 4))
    cv.hline(21, 26, 31, c("orange", 1))
    # Glowing cyan aether excitation slit along rotor core
    cv.hline(22, 25, 28, c("glass", 6))
    cv.dot(23, 28, c("white", 6))

    # Front Cast-Iron Control Apron (x=6..40, y=35..41) + 3/4 Shaded Right Side (x=41..42)
    cv.rect(6, 35, 40, 40, c("kuro", 2))
    cv.hline(6, 40, 35, c("kuro", 0))
    cv.rect(41, 28, 42, 41, c("kuro", 1))
    cv.vline(42, 28, 41, c("kuro", 0))
    # Three recessed instrument bays on front apron
    cv.rect(7, 36, 17, 40, c("steel", 1))
    cv.rect(19, 36, 28, 40, c("kuro", 0))
    cv.rect(30, 36, 39, 40, c("steel", 1))
    # Left & right analog gauges
    draw_dial(cv, 12, 38, r=3, needle_dir=(1, -1))
    draw_dial(cv, 34, 38, r=3, needle_dir=(-1, -1))
    # Center glowing cyan aether core viewport + heavy knife-switch handle
    cv.rect(20, 37, 23, 39, c("glass", 2))
    cv.rect(21, 37, 22, 38, c("glass", 6))
    cv.dot(21, 37, c("white", 6))
    # Copper knife switch & red insulated handle on right of center bay
    cv.vline(25, 36, 39, c("orange", 4))
    cv.vline(26, 36, 39, c("yellow", 3))
    cv.rect(25, 35, 27, 36, c("red", 3))
    cv.dot(25, 35, c("red", 4))

    # Twin Heavy Copper-Wound Vertical Induction Coils (left cx=13, right cx=34, y=13..31)
    for cx in (13, 34):
        # 3/4 Brass Base Collar & Porcelain Insulator Ring on Top Deck (y=28..31)
        cv.ellipse_fill(cx, 30.0, 5.4, 2.2, c("yellow", 0))
        cv.ellipse_fill(cx, 29.6, 4.8, 1.8, c("yellow", 3))
        cv.ellipse_fill(cx - 0.8, 29.3, 3.2, 1.1, c("yellow", 4))
        # Cylindrical Copper Wire Windings (x=cx-4..cx+4, y=15..29)
        for wy in range(15, 29):
            groove = (wy % 2 == 0)
            cv.dot(cx - 4, wy, c("orange", 0))
            cv.dot(cx + 4, wy, c("orange", 0))
            if groove:
                cv.dot(cx - 3, wy, c("orange", 4))
                cv.dot(cx - 2, wy, c("orange", 5))
                cv.dot(cx - 1, wy, c("orange", 4))
                cv.dot(cx, wy, c("orange", 3))
                cv.dot(cx + 1, wy, c("rooftile", 4))
                cv.dot(cx + 2, wy, c("orange", 2))
                cv.dot(cx + 3, wy, c("orange", 1))
            else:
                cv.dot(cx - 3, wy, c("orange", 2))
                cv.dot(cx - 2, wy, c("orange", 3))
                cv.dot(cx - 1, wy, c("rooftile", 4))
                cv.dot(cx, wy, c("orange", 2))
                cv.dot(cx + 1, wy, c("orange", 1))
                cv.dot(cx + 2, wy, c("brick", 2))
                cv.dot(cx + 3, wy, c("orange", 0))
        # Mid-coil vertical brass clamping busbar & glass aether ring
        cv.hline(cx - 4, cx + 4, 22, c("yellow", 3))
        cv.dot(cx - 2, 22, c("yellow", 5))
        cv.dot(cx + 3, 22, c("yellow", 1))
        # 3/4 Top Brass Bobbin Cap (y=13..15) - Clear elliptical top plane!
        cv.ellipse_fill(cx, 14.5, 4.8, 2.0, c("yellow", 0))
        cv.ellipse_fill(cx, 14.2, 4.2, 1.5, c("yellow", 3))
        cv.ellipse_fill(cx - 0.8, 14.0, 2.5, 0.9, c("yellow", 5))
        # Ribbed Cyan-Glass High-Voltage Insulator Neck (y=12..13)
        cv.rect(cx - 2, 12, cx + 2, 13, c("glass", 3))
        cv.dot(cx - 1, 12, c("glass", 6))
        cv.dot(cx, 13, c("glass", 5))

    # Twin Gleaming Brass-Sphere Tesla Terminals (left cx=13, cy=7.5; right cx=34, cy=7.5, r=5.2)
    brass_sphere_ramp = [c("yellow", 0), c("yellow", 1), c("yellow", 3), c("yellow", 4), c("yellow", 5)]
    for cx in (13, 34):
        cv.sphere(cx, 7.5, 5.2, brass_sphere_ramp)
        # Extra crisp specular gleam on top-left of brass terminal
        cv.dot(cx - 2, 5, c("white", 6))
        cv.dot(cx - 1, 5, c("yellow", 5))
        cv.dot(cx - 2, 6, c("yellow", 5))
        # Top brass corona finial stud
        cv.rect(cx - 1, 1, cx + 1, 2, c("yellow", 3))
        cv.dot(cx, 1, c("yellow", 5))

    # Inward-facing brass spark-gap discharge electrodes
    cv.rect(18, 7, 19, 8, c("yellow", 4))
    cv.dot(19, 7, c("white", 6))
    cv.rect(28, 7, 29, 8, c("yellow", 3))
    cv.dot(28, 7, c("white", 6))

    # Crackling Bright Cyan-White Electric Aether Arcs!
    # Outer cyan/blue plasma aura along upper & lower lightning paths
    upper_arc = [(19, 7), (20, 5), (22, 4), (23, 6), (25, 3), (26, 5), (28, 7)]
    lower_arc = [(18, 9), (20, 11), (22, 10), (24, 12), (26, 10), (28, 9)]

    # Draw outer electric-cyan halo first (all opaque binary alpha!)
    for path in (upper_arc, lower_arc):
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            cv.line(x0, y0 - 1, x1, y1 - 1, c("glass", 4))
            cv.line(x0, y0 + 1, x1, y1 + 1, c("blue", 4))
    # Mid bright cyan-teal plasma
    for i in range(len(lower_arc) - 1):
        cv.line(lower_arc[i][0], lower_arc[i][1], lower_arc[i + 1][0], lower_arc[i + 1][1], c("glass", 6))
    for i in range(len(upper_arc) - 1):
        x0, y0 = upper_arc[i]
        x1, y1 = upper_arc[i + 1]
        cv.line(x0, y0 - 1, x1, y1 - 1, c("glass", 5))
        cv.line(x0, y0, x1, y1, c("white", 6))
    # White-hot arc nodes & branching corona sparks
    for wx, wy in [(20, 5), (22, 4), (25, 3), (24, 11), (21, 10)]:
        cv.dot(wx, wy, c("white", 6))
    # Forking spark tendrils above & around terminals
    for sx, sy, col in [
        (7, 5, c("glass", 6)), (6, 4, c("white", 6)), (6, 6, c("glass", 4)),
        (13, 0, c("glass", 6)), (14, 1, c("white", 6)),
        (34, 0, c("glass", 6)), (33, 1, c("white", 6)),
        (40, 5, c("glass", 6)), (41, 4, c("white", 6)), (41, 6, c("blue", 4)),
        (23, 2, c("glass", 6)), (25, 2, c("teal", 5)),
    ]:
        cv.dot(sx, sy, col)

    return cv


# ---------------------------------------------------------------------------
# 2. sp-ogv2-alchem-copper-still.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_alchem_copper_still() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom contact shadows under left brick furnace & right lab bench
    cv.rect(4, 42, 23, 45, c("darkwood", 0))
    cv.rect(24, 42, 45, 45, c("darkwood", 0))
    cv.hline(6, 44, 46, c("kuro", 0))

    # --- Right/Center-Right: 3/4 Walnut Laboratory Bench & Flask Rack (x=24..44, y=16..44) ---
    # Turned wooden legs & lower stretcher shelf (y=36..44)
    for lx in (25, 42):
        cv.rect(lx, 36, lx + 1, 44, c("darkwood", 2))
        cv.vline(lx, 36, 44, c("wood", 3))
    cv.rect(27, 40, 41, 42, c("darkwood", 2))
    cv.hline(27, 41, 40, c("wood", 4))
    # Front Bench Apron & Drawer (x=25..43, y=34..38)
    cv.rect(25, 34, 43, 38, c("wood", 2))
    cv.hline(25, 43, 34, c("darkwood", 1))
    cv.rect(29, 35, 39, 37, c("wood", 3))
    cv.hline(33, 35, 36, c("yellow", 4))  # brass drawer pull
    cv.vline(44, 28, 43, c("darkwood", 0))

    # 3/4 Top Walnut Lab Tabletop (x=24..44, y=26..33, 8px deep!)
    cv.rect(24, 26, 44, 33, c("wood", 4))
    cv.hline(25, 43, 26, c("wood", 0))
    cv.hline(25, 42, 27, c("cedar", 5))
    cv.hline(25, 40, 28, c("wood", 5))
    cv.hline(25, 43, 32, c("wood", 3))
    cv.hline(24, 44, 33, c("darkwood", 1))

    # Raised Wooden Vial Rack at Back-Right of Bench (x=34..44, y=17..27)
    cv.vline(34, 18, 27, c("wood", 2))
    cv.vline(43, 18, 27, c("darkwood", 1))
    # 3/4 Top Bar of Wooden Rack (y=17..19)
    cv.rect(34, 17, 43, 19, c("cedar", 4))
    cv.hline(34, 43, 17, c("wood", 1))
    cv.hline(35, 42, 18, c("cedar", 5))
    cv.hline(34, 43, 24, c("wood", 3))
    # Three glowing alchemical test-vials seated through rack holes (emerald, amber, ruby)
    vials = [
        (36, [c("green", 2), c("green", 4), c("green", 5), c("foliage", 6)]),
        (39, [c("orange", 2), c("orange", 4), c("yellow", 4), c("yellow", 5)]),
        (41, [c("red", 2), c("red", 3), c("red", 4), c("orange", 4)]),
    ]
    for vx, vcols in vials:
        cv.dot(vx, 15, c("cedar", 5))  # cork stopper
        cv.rect(vx, 16, vx + 1, 17, c("glass", 5))  # glass lip
        cv.rect(vx, 19, vx + 1, 25, vcols[1])
        cv.vline(vx, 20, 24, vcols[2])
        cv.dot(vx, 20, vcols[3])
        cv.dot(vx + 1, 19, c("white", 6))

    # --- Left: Brick & Cast-Iron Firebox Hearth (x=4..22, y=30..44) ---
    # 3/4 Top Iron Collar Deck around Boiler Base (x=4..22, y=30..34)
    cv.ellipse_fill(13.0, 32.0, 9.2, 3.2, c("kuro", 0))
    cv.ellipse_fill(13.0, 31.6, 8.6, 2.7, c("steel", 3))
    cv.ellipse_fill(12.2, 31.2, 6.8, 1.9, c("steel", 4))
    # Cylindrical/Octagonal Brick Furnace Body (x=5..21, y=33..44)
    cv.rect(5, 33, 21, 43, c("brick", 2))
    cv.vline(5, 33, 43, c("soil", 0))
    cv.vline(6, 33, 43, c("brick", 4))
    cv.vline(7, 33, 43, c("brick", 3))
    cv.vline(20, 33, 43, c("brick", 1))
    cv.vline(21, 33, 43, c("soil", 0))
    for my in (35, 38, 41):
        cv.hline(6, 20, my, c("soil", 1))
    cv.hline(5, 21, 44, c("kuro", 0))
    # Iron Fire-Grate Door with Blazing Alchemical Coals (x=10..16, y=36..43)
    cv.rect(9, 36, 17, 43, c("kuro", 1))
    cv.hline(10, 16, 36, c("steel", 3))
    cv.rect(10, 37, 16, 42, c("red", 2))
    cv.rect(11, 38, 15, 42, c("orange", 4))
    cv.rect(12, 39, 14, 41, c("yellow", 5))
    cv.dot(13, 40, c("white", 6))
    # Iron grate bars across fire opening
    for gx in (11, 13, 15):
        cv.vline(gx, 37, 42, c("kuro", 0))

    # --- Riveted Bulbous Copper Alembic Boiler (cx=13, cy=23.5, rx=8.8, ry=7.8) ---
    copper_sphere = [c("orange", 0), c("brick", 2), c("orange", 3), c("orange", 4), c("orange", 5)]
    cv.sphere(13.0, 23.5, 8.5, copper_sphere)
    # Warm specular copper shine on upper-left belly
    cv.rect(9, 19, 10, 20, c("yellow", 5))
    cv.dot(9, 19, c("white", 6))
    # Horizontal Riveted Copper Belly Seam Band (y=23..25, curved in 3/4!)
    for bx in range(5, 22):
        dy = 1 if 8 <= bx <= 18 else 0
        wy = 23 + dy
        cv.dot(bx, wy, c("orange", 1))
        cv.dot(bx, wy + 1, c("rooftile", 4))
        if bx in (7, 10, 13, 16, 19):
            cv.dot(bx, wy, c("yellow", 5 if bx <= 13 else 3))
    # Vertical sight-glass level gauge on front-right of boiler (x=17..18, y=19..26)
    cv.rect(17, 19, 18, 26, c("yellow", 2))
    cv.vline(17, 20, 25, c("green", 5))
    cv.dot(17, 20, c("white", 6))
    # Small brass pressure dial on front-left of boiler
    draw_dial(cv, 9, 22, r=2, needle_dir=(1, -1))

    # --- Alembic Onion Dome & Curved Copper Swan-Neck Vapor Pipe (y=4..17) ---
    # 3/4 Brass Bolted Neck Flange Collar (y=15..17)
    cv.ellipse_fill(13.0, 16.0, 5.5, 2.0, c("yellow", 0))
    cv.ellipse_fill(13.0, 15.7, 4.9, 1.5, c("yellow", 3))
    cv.hline(10, 14, 15, c("yellow", 5))
    # Copper Onion Helmet Cap (cx=13, cy=12, r=4.6)
    cv.sphere(13.0, 12.0, 4.5, copper_sphere)
    cv.dot(11, 10, c("yellow", 5))
    # Arched Copper Swan-Neck Gooseneck Pipe rising from (13, 7) over to Condenser Top (28, 9)
    swan_pts = [
        (13, 8), (13, 6), (14, 5), (16, 4), (19, 4), (22, 4), (25, 5), (27, 7), (28, 9)
    ]
    for px0, py0 in swan_pts:
        cv.rect(px0 - 1, py0 - 1, px0 + 1, py0 + 1, c("orange", 0))
    for px0, py0 in swan_pts:
        cv.dot(px0, py0 - 1, c("orange", 5))
        cv.dot(px0 - 1, py0, c("orange", 4))
        cv.dot(px0, py0, c("orange", 3))
        cv.dot(px0 + 1, py0, c("orange", 2))
    # Brass union coupling mid-arch (x=20..21, y=3..5)
    cv.rect(20, 3, 21, 5, c("yellow", 3))
    cv.dot(20, 3, c("yellow", 5))

    # --- Center: Glass Jacketed Serpentine Copper Condenser Column (x=24..32, y=9..30) ---
    # Iron tripod stand legs onto bench & floor
    cv.line(25, 27, 23, 35, c("steel", 2))
    cv.line(31, 27, 32, 31, c("steel", 2))
    cv.vline(28, 27, 30, c("steel", 3))
    # Cylindrical Clear-Cyan Glass Cooling Jacket (x=25..31, y=11..26)
    cv.rect(25, 11, 31, 26, c("glass", 3))
    cv.vline(25, 11, 26, c("glass", 1))
    cv.vline(31, 11, 26, c("glass", 1))
    cv.vline(26, 11, 26, c("glass", 5))  # bright left glass reflection
    # Coiled Serpentine Copper Tube visible inside glass cooling column (5 crisp turns!)
    for turn_y in (13, 16, 19, 22, 25):
        cv.line(26, turn_y - 1, 30, turn_y, c("orange", 4))
        cv.line(26, turn_y, 30, turn_y + 1, c("orange", 2))
        cv.dot(27, turn_y - 1, c("yellow", 5))
    # Restore glass specular highlight streak over coil
    for gy in range(12, 26, 2):
        cv.dot(26, gy, c("white", 6))
    # 3/4 Brass Top & Bottom End-Caps on Condenser Column
    for cap_y in (10, 26):
        cv.ellipse_fill(28.0, cap_y, 3.8, 1.5, c("yellow", 0))
        cv.ellipse_fill(28.0, cap_y - 0.2, 3.2, 1.1, c("yellow", 3))
        cv.hline(26, 28, cap_y - 1, c("yellow", 5))

    # Brass Distillate Spout & Glowing Emerald Drop into Receiving Flask (x=29..34, y=27..32)
    cv.line(29, 27, 33, 29, c("yellow", 4))
    cv.dot(33, 30, c("green", 5))  # bright falling emerald droplet!

    # --- Glowing Glass Flasks on 3/4 Benchtop ---
    # 1) Round-Bottom Glowing Emerald Flask (cx=33, cy=31, on front-left of bench)
    cv.sphere(33.0, 30.5, 3.2, [c("green", 0), c("green", 2), c("green", 4), c("green", 5), c("foliage", 6)])
    cv.hline(31, 35, 29, c("glass", 5))  # upper empty glass dome & liquid meniscus
    cv.hline(32, 34, 30, c("foliage", 6))
    cv.rect(32, 26, 34, 28, c("glass", 5))  # flask neck
    cv.dot(32, 29, c("white", 6))

    # 2) Conical Amber-Gold Erlenmeyer Flask on Front-Right of Bench (x=38..43, y=27..33)
    cv.rect(40, 26, 41, 28, c("glass", 5))
    cv.dot(40, 25, c("cedar", 5))  # cork
    cv.line(39, 29, 38, 32, c("orange", 1))
    cv.line(42, 29, 43, 32, c("orange", 1))
    cv.rect(39, 29, 42, 32, c("orange", 4))
    cv.hline(39, 42, 30, c("yellow", 5))
    cv.hline(38, 43, 32, c("orange", 3))
    cv.dot(39, 29, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. sp-ogv2-automaton-assembly.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_automaton_assembly() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom contact shadows under gantry platform & front-right mahogany tool chest
    cv.rect(4, 42, 35, 45, c("kuro", 0))
    cv.rect(31, 43, 46, 46, c("darkwood", 0))

    # --- 3/4 Riveted Iron & Timber Assembly Platform (x=4..34, y=31..44) ---
    # 3/4 Top Deck Plane (x=4..34, y=31..40, 10px deep!)
    cv.rect(4, 31, 34, 40, c("steel", 2))
    cv.hline(5, 33, 31, c("steel", 0))
    cv.hline(5, 32, 32, c("steel", 4))
    cv.vline(4, 32, 43, c("steel", 0))
    # Recessed oiled dark-wood work deck inside steel rim
    cv.rect(6, 33, 32, 39, c("wood", 2))
    for py in (35, 37):
        cv.hline(6, 32, py, c("darkwood", 2))
    # Embedded 3/4 Brass Calibration Ring on Platform Top (cx=19, cy=36, rx=7.5, ry=2.6)
    cv.ellipse_ring(19.0, 36.0, 7.6, 2.7, 5.2, 1.6, c("yellow", 3))
    cv.ellipse_fill(19.0, 36.0, 5.0, 1.5, c("kuro", 1))  # dark oil drain grate
    cv.dot(14, 35, c("yellow", 5))
    # Large Brass Winding Key lying on left of platform top (x=7..12, y=35..38)
    cv.hline(8, 12, 37, c("yellow", 4))
    cv.vline(8, 35, 38, c("yellow", 5))
    cv.dot(9, 35, c("yellow", 3))
    cv.dot(9, 38, c("yellow", 3))

    # Front Riveted Steel Apron of Platform (x=5..33, y=41..43)
    cv.hline(4, 34, 40, c("kuro", 1))
    cv.rect(5, 41, 33, 43, c("steel", 1))
    cv.hline(5, 33, 41, c("steel", 3))
    cv.hline(4, 34, 44, c("kuro", 0))
    for rx in (7, 13, 19, 25, 31):
        cv.dot(rx, 42, c("yellow", 3))

    # --- Iron A-Frame Hoist Gantry (x=4..34, y=2..40) ---
    # Left & Right Heavy Riveted Iron I-Beam Uprights (x=5..8 and x=30..33, y=6..38)
    for ux in (5, 30):
        # Foot gusset plate bolted to platform deck
        cv.rect(ux - 1, 35, ux + 4, 38, c("steel", 1))
        cv.hline(ux - 1, ux + 4, 35, c("steel", 4))
        # Vertical iron beam column
        cv.rect(ux, 6, ux + 3, 37, c("steel", 2))
        cv.vline(ux, 6, 37, c("steel", 0))
        cv.vline(ux + 1, 6, 36, c("steel", 4))
        cv.vline(ux + 3, 6, 37, c("kuro", 1))
        for ry in range(9, 35, 4):
            cv.dot(ux + 2, ry, c("steel", 5))
    # Diagonal Iron Corner Gusset Braces under Crossbeam
    cv.line(9, 8, 12, 11, c("steel", 3))
    cv.line(9, 9, 11, 11, c("steel", 1))
    cv.line(29, 8, 26, 11, c("steel", 3))
    cv.line(29, 9, 27, 11, c("steel", 1))

    # Adjustable Side Clamping Arm extending from right upright (x=26..30, y=22..24)
    cv.hline(26, 30, 23, c("steel", 4))
    cv.hline(26, 30, 24, c("steel", 1))
    cv.dot(29, 22, c("yellow", 4))  # brass thumbscrew

    # 3/4 Overhead Steel Cross-Girder Beam (x=3..35, y=2..7, 3px sunlit top flange!)
    cv.rect(3, 2, 35, 4, c("steel", 4))
    cv.hline(4, 34, 2, c("steel", 0))
    cv.hline(4, 33, 3, c("steel", 6))  # bright sunlit top flange!
    cv.hline(3, 35, 5, c("kuro", 1))
    cv.rect(3, 6, 35, 7, c("steel", 2))
    cv.hline(3, 35, 8, c("kuro", 0))
    for rx in range(5, 34, 4):
        cv.dot(rx, 6, c("yellow", 4))

    # Brass Trolley Pulley Block & Hoist Chains (x=16..22, y=5..15)
    cv.rect(16, 5, 22, 9, c("yellow", 2))
    cv.rect(17, 6, 21, 8, c("yellow", 4))
    cv.dot(19, 7, c("steel", 1))
    # Twin steel hoist chains descending to shoulder eyebolts
    for cx0 in (16, 22):
        for cy0 in range(9, 16):
            cv.dot(cx0, cy0, c("steel", 5 if cy0 % 2 == 0 else 2))

    # --- Suspended Unactivated Brass & Steel Clockwork Automaton (cx=19, y=10..34) ---
    # 1) Faceless Riveted Brass Dome Cranium (x=16..22, y=10..15) - Non-human construct!
    cv.sphere(19.0, 12.5, 3.3, [c("yellow", 0), c("yellow", 1), c("yellow", 3), c("yellow", 4), c("yellow", 5)])
    cv.hline(17, 21, 13, c("kuro", 0))  # dark unactivated visor slot
    cv.dot(18, 13, c("glass", 3))      # dim unlit glass lens
    cv.dot(20, 13, c("glass", 3))
    cv.vline(19, 10, 11, c("orange", 4))  # copper crest seam
    cv.hline(18, 20, 16, c("steel", 3))   # piston neck

    # 2) Heavy Beveled Brass Pauldrons & Open Clockwork Ribcage Torso (x=12..26, y=16..26)
    # Left & Right 3/4 Domed Brass Shoulder Pauldrons
    cv.sphere(14.0, 18.0, 2.6, [c("yellow", 0), c("yellow", 2), c("yellow", 3), c("yellow", 4), c("yellow", 5)])
    cv.sphere(24.0, 18.0, 2.6, [c("yellow", 0), c("yellow", 1), c("yellow", 2), c("yellow", 3), c("yellow", 4)])
    # Brass Chassis Frame with Open Chest Gear-Cavity (x=15..23, y=17..25)
    cv.rect(15, 17, 23, 25, c("yellow", 2))
    cv.hline(16, 22, 17, c("yellow", 5))
    cv.vline(15, 17, 25, c("yellow", 4))
    cv.vline(23, 17, 25, c("yellow", 0))
    # Open dark clockwork cavity inside chest (x=17..21, y=19..24) showing gears & copper spring!
    cv.rect(17, 19, 21, 24, c("kuro", 0))
    cv.rect(17, 19, 19, 21, c("yellow", 4))  # upper-left brass cog
    cv.dot(18, 20, c("kuro", 1))
    cv.rect(19, 21, 21, 23, c("orange", 4))  # copper mainspring wheel
    cv.dot(20, 22, c("steel", 5))
    cv.dot(18, 23, c("steel", 4))

    # 3) Articulated Piston Arms & 3-Prong Mechanical Claws (left x=11..13, right x=25..27)
    # Left hanging arm
    cv.vline(12, 20, 23, c("steel", 4))
    cv.vline(13, 20, 23, c("steel", 1))
    cv.rect(12, 23, 13, 24, c("yellow", 4))  # brass elbow ball-joint
    cv.vline(12, 25, 28, c("yellow", 3))
    cv.vline(13, 25, 28, c("orange", 2))
    cv.dot(11, 29, c("steel", 4))  # mechanical pincer claw
    cv.dot(13, 29, c("steel", 4))
    # Right arm held in gantry alignment clamp
    cv.vline(25, 20, 23, c("steel", 3))
    cv.rect(25, 23, 26, 24, c("yellow", 4))
    cv.vline(25, 25, 27, c("yellow", 3))
    cv.dot(24, 28, c("steel", 4))
    cv.dot(26, 28, c("steel", 4))

    # 4) Steel Pelvis Gimbal & Incomplete Hanging Thigh Struts (y=26..34, hovering above ring!)
    cv.rect(16, 26, 22, 28, c("steel", 3))
    cv.hline(17, 21, 26, c("steel", 5))
    cv.dot(19, 27, c("yellow", 4))
    for lx in (16, 21):
        cv.rect(lx, 29, lx + 1, 33, c("yellow", 3))
        cv.vline(lx, 29, 33, c("yellow", 4))
        cv.rect(lx, 33, lx + 1, 34, c("steel", 4))  # knee clevis joint dangling mid-air!

    # --- Front-Right: 3/4 Mahogany Machinist's Tool Chest (x=31..45, y=27..45) ---
    # 3/4 Open Top Tool Tray (x=31..45, y=27..34, 8px deep!)
    cv.rect(31, 27, 45, 34, c("maple", 2))
    cv.hline(32, 44, 27, c("darkwood", 0))
    cv.vline(31, 28, 44, c("darkwood", 0))
    cv.vline(45, 28, 44, c("darkwood", 0))
    # Sunlit mahogany tray rim & dark compartmentalized interior
    cv.hline(32, 44, 28, c("maple", 4))
    cv.rect(33, 29, 43, 32, c("darkwood", 1))
    cv.hline(32, 44, 33, c("maple", 3))
    cv.hline(31, 45, 34, c("darkwood", 0))
    # Brass corner brackets on chest top
    for bx, by in [(32, 28), (44, 28), (32, 33), (44, 33)]:
        cv.dot(bx, by, c("yellow", 4))
    # Tools visible inside top tray: steel spanner, copper oil-can, brass calipers
    cv.hline(34, 37, 30, c("steel", 5))
    cv.dot(34, 31, c("steel", 4))
    cv.rect(39, 29, 40, 31, c("orange", 4))  # copper oil can
    cv.dot(41, 29, c("yellow", 5))            # oil spout
    cv.line(42, 30, 43, 31, c("yellow", 4))

    # Front 3 Mahogany Drawers (x=32..43, y=35..44) + 3/4 Right Side (x=44)
    cv.rect(32, 35, 43, 44, c("maple", 1))
    cv.vline(44, 35, 44, c("darkwood", 1))
    for dy in (35, 38, 41):
        cv.rect(33, dy, 42, dy + 1, c("maple", 3))
        cv.hline(33, 42, dy + 2, c("darkwood", 1))
        cv.hline(37, 39, dy + 1, c("yellow", 4))  # brass drawer pull
    cv.hline(31, 45, 44, c("darkwood", 0))

    return cv


# ---------------------------------------------------------------------------
# 4. sp-ogv2-pneumatic-tube-hub.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_pneumatic_tube_hub() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom contact shadow
    cv.rect(4, 42, 44, 45, c("darkwood", 0))
    cv.hline(6, 42, 46, c("kuro", 0))

    # --- Overhead Cast-Iron & Brass Ceiling Manifold Header (x=7..40, y=1..5) ---
    cv.rect(7, 1, 40, 4, c("steel", 2))
    cv.hline(8, 39, 1, c("steel", 0))
    cv.hline(8, 38, 2, c("steel", 4))
    cv.hline(7, 40, 4, c("kuro", 1))
    for rx in (8, 16, 24, 31, 39):
        cv.dot(rx, 3, c("yellow", 4))

    # --- 4 Curved Brass Delivery Pipes Descending with 3/4 S-Bend Sweep (y=4..24) ---
    # Pipes sweep forward by +1px around y=9..12 to convey crisp 3/4 forward curvature!
    pipe_specs = [
        (10, 11, False),
        (18, 19, False),
        (27, 28, True),   # 3rd pipe features clear glass capsule sight-tube!
        (35, 36, False),
    ]
    # Horizontal Copper Equalizer Cross-Pipe behind vertical tubes (x=11..37, y=12..13)
    cv.hline(11, 37, 12, c("orange", 4))
    cv.hline(11, 37, 13, c("orange", 2))

    for x_top, x_bot, has_sight in pipe_specs:
        # Upper pipe segment (y=4..9 at x_top..x_top+3)
        for py in range(4, 10):
            cv.dot(x_top, py, c("yellow", 0))
            cv.dot(x_top + 1, py, c("yellow", 5 if py < 8 else 4))
            cv.dot(x_top + 2, py, c("yellow", 3))
            cv.dot(x_top + 3, py, c("yellow", 1))
        # Curved elbow transition (y=10..11 shifting +1px right/forward)
        for py, sx in ((10, x_top), (11, x_bot)):
            cv.dot(sx, py, c("yellow", 0))
            cv.dot(sx + 1, py, c("yellow", 5))
            cv.dot(sx + 2, py, c("yellow", 3))
            cv.dot(sx + 3, py, c("orange", 2))
        # Lower vertical delivery pipe (y=12..22 at x_bot..x_bot+3)
        for py in range(12, 23):
            if has_sight and 16 <= py <= 20:
                # Clear cyan glass sight-section with brass/red capsule visible mid-drop!
                cv.dot(x_bot, py, c("glass", 1))
                if 17 <= py <= 19:
                    cv.dot(x_bot + 1, py, c("white", 6))
                    cv.dot(x_bot + 2, py, c("red", 4) if py == 18 else c("yellow", 4))
                else:
                    cv.dot(x_bot + 1, py, c("glass", 6))
                    cv.dot(x_bot + 2, py, c("glass", 4))
                cv.dot(x_bot + 3, py, c("glass", 2))
            else:
                cv.dot(x_bot, py, c("yellow", 0))
                cv.dot(x_bot + 1, py, c("yellow", 4))
                cv.dot(x_bot + 2, py, c("yellow", 3))
                cv.dot(x_bot + 3, py, c("yellow", 1))
        # Heavy Riveted Brass Pipe Flange Rings (at y=4, y=9, y=15, y=21)
        for fy, fx in ((4, x_top), (9, x_top), (15, x_bot), (21, x_bot)):
            cv.hline(fx - 1, fx + 4, fy, c("yellow", 3))
            cv.dot(fx, fy, c("yellow", 5))
            cv.dot(fx + 4, fy, c("yellow", 0))

    # Two Analog Air-Pressure Dials mounted on the cross-manifold (between pipes 1-2 & 3-4)
    draw_dial(cv, 16, 12, r=3, needle_dir=(1, -1))
    draw_dial(cv, 33, 12, r=3, needle_dir=(-1, -1))

    # --- 3/4 Walnut Sorting Desk & Raised Pneumatic Breech Riser (x=4..43, y=21..44) ---
    # Raised Back Walnut Manifold Riser (x=6..41, y=21..27, 4px 3/4 top ledge!)
    cv.rect(6, 21, 41, 24, c("wood", 4))
    cv.hline(7, 40, 21, c("wood", 1))
    cv.hline(7, 39, 22, c("cedar", 5))
    cv.rect(6, 25, 41, 27, c("wood", 2))
    cv.hline(6, 41, 24, c("darkwood", 1))

    # 4 Brass Air-Lock Receiver Breeches & Drop Chutes on the Riser (at x=11, 19, 28, 36)
    for idx, (_, x_bot, _) in enumerate(pipe_specs):
        cv.rect(x_bot - 1, 22, x_bot + 4, 26, c("yellow", 2))
        cv.hline(x_bot, x_bot + 3, 22, c("yellow", 5))
        cv.rect(x_bot, 24, x_bot + 3, 26, c("kuro", 1))  # open capsule delivery mouth
        # Status indicator jewel (emerald ready / amber / ruby busy)
        jewel = c("green", 5) if idx != 2 else c("red", 4)
        cv.dot(x_bot + 4, 23, jewel)

    # Broad 3/4 Walnut Sorting Desktop (x=4..43, y=27..35, 9px deep!)
    cv.rect(4, 27, 43, 35, c("wood", 4))
    cv.hline(5, 42, 27, c("darkwood", 1))
    cv.vline(4, 28, 44, c("wood", 0))
    cv.vline(43, 28, 44, c("darkwood", 0))
    cv.hline(5, 41, 28, c("cedar", 5))
    cv.hline(5, 42, 34, c("wood", 3))
    cv.hline(4, 43, 35, c("darkwood", 0))

    # Green Baize Sorting Blotter Pad on Center Desktop (x=13..30, y=29..33)
    cv.rect(13, 29, 30, 33, c("green", 1))
    cv.rect(14, 29, 29, 32, c("green", 2))
    cv.hline(14, 28, 29, c("green", 3))
    # Rolled Parchment Dispatch Scrolls with Wax Seal + Horizontal Brass Capsule on Blotter
    cv.rect(15, 30, 19, 31, c("cream", 5))
    cv.dot(16, 30, c("cream", 6))
    cv.dot(17, 31, c("red", 4))  # crimson wax seal
    # Horizontal brass pneumatic canister lying on green blotter (x=22..27, y=30..32)
    cv.rect(22, 30, 27, 31, c("yellow", 4))
    cv.vline(22, 30, 31, c("orange", 4))
    cv.vline(27, 30, 31, c("orange", 3))
    cv.hline(23, 26, 32, c("darkwood", 1))

    # Upright Brass Canister Rack on Right of Desktop (x=33..41, y=26..33) + Left Inkwell/Stamp
    for cx0 in (34, 38):
        cv.rect(cx0, 26, cx0 + 2, 32, c("yellow", 3))
        cv.vline(cx0, 27, 31, c("yellow", 5))
        cv.hline(cx0, cx0 + 2, 26, c("orange", 4))  # copper cap
        cv.hline(cx0, cx0 + 2, 32, c("wood", 1))
    # Left desktop brass hand-stamp & dispatch tray (x=7..11, y=29..32)
    cv.rect(7, 30, 11, 32, c("cedar", 3))
    cv.rect(8, 29, 10, 31, c("cream", 6))

    # Front Walnut Pedestals & Central Copper Air-Tank Alcove (x=5..42, y=36..44)
    cv.rect(5, 36, 15, 44, c("wood", 2))
    cv.rect(32, 36, 42, 44, c("wood", 2))
    cv.vline(42, 36, 44, c("darkwood", 1))
    # Left pedestal: 2 sorting drawers with brass pulls
    for dy in (37, 41):
        cv.rect(6, dy, 14, dy + 2, c("wood", 3))
        cv.hline(9, 11, dy + 1, c("yellow", 4))
    # Right pedestal: louvered brass/iron compressor grille
    cv.rect(34, 37, 40, 42, c("kuro", 1))
    for ly in (38, 40, 42):
        cv.hline(35, 39, ly, c("yellow", 2))
    # Central Knee-Space Alcove with Horizontal Copper Compressed-Air Tank (x=16..31, y=36..43)
    cv.rect(16, 36, 31, 42, c("darkwood", 0))
    cv.rect(18, 37, 29, 41, c("orange", 3))
    cv.hline(19, 28, 37, c("orange", 5))
    cv.hline(19, 28, 38, c("orange", 4))
    cv.hline(18, 29, 41, c("orange", 1))
    for band_x in (20, 27):
        cv.vline(band_x, 37, 41, c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 5. sp-ogv2-orrery-celestial.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_orrery_celestial() -> Canvas:
    cv = Canvas(48, 48)

    # Elliptical floor contact shadow under octagonal pedestal
    cv.ellipse_fill(23.5, 43.5, 15.5, 3.2, c("darkwood", 0))

    # --- Octagonal Mahogany & Brass Clockwork Pedestal (x=10..37, y=29..45) ---
    # Stepped Octagonal Mahogany Plinth Base (x=10..37, y=40..44)
    cv.rect(11, 40, 36, 44, c("maple", 1))
    cv.hline(12, 35, 40, c("maple", 4))
    cv.hline(11, 36, 41, c("maple", 3))
    cv.hline(10, 37, 43, c("darkwood", 1))
    cv.hline(11, 36, 44, c("darkwood", 0))
    # Four Ornate Brass Claw/Scroll Feet on Plinth Corners
    for fx in (10, 18, 28, 36):
        cv.rect(fx, 42, fx + 1, 44, c("yellow", 3))
        cv.dot(fx, 42, c("yellow", 5))

    # Three-Faceted Octagonal Mahogany Column Body (x=13..34, y=29..40)
    # Left sunlit angled facet (x=13..17), center front facet (x=18..29), right shaded facet (x=30..34)
    cv.rect(13, 29, 17, 40, c("maple", 3))
    cv.vline(13, 29, 40, c("darkwood", 0))
    cv.vline(14, 30, 39, c("maple", 4))
    cv.rect(18, 29, 29, 40, c("maple", 2))
    cv.rect(30, 29, 34, 40, c("darkwood", 2))
    cv.vline(34, 29, 40, c("darkwood", 0))
    # Recessed Arched Glass Clockwork Window on Center Facet (x=20..27, y=32..39)
    cv.rect(19, 32, 28, 39, c("yellow", 2))
    cv.rect(20, 33, 27, 38, c("glass", 0))
    # Interlocking golden brass drive gears visible inside pedestal window!
    cv.ellipse_fill(22.5, 35.5, 2.2, 2.2, c("yellow", 4))
    cv.dot(22, 35, c("kuro", 1))
    cv.ellipse_fill(25.5, 36.5, 1.8, 1.8, c("orange", 4))
    cv.dot(26, 37, c("yellow", 5))
    cv.dot(20, 33, c("glass", 5))

    # Projecting Brass Hand-Crank on Right of Pedestal (x=35..40, y=34..38)
    cv.hline(35, 37, 35, c("yellow", 4))
    cv.vline(37, 35, 37, c("yellow", 3))
    cv.rect(38, 37, 40, 38, c("maple", 4))
    cv.dot(38, 37, c("cedar", 6))

    # Curved Brass Quadrant Support Struts flaring up to Outer Horizon Ring
    cv.line(13, 30, 7, 22, c("yellow", 3))
    cv.line(14, 30, 8, 22, c("yellow", 4))
    cv.line(34, 30, 40, 22, c("yellow", 2))
    cv.line(33, 30, 39, 22, c("yellow", 1))

    # --- 3/4 Tilted Concentric Geared Brass Orrery Table (cx=23.5, cy=19.5, rx=19.2, ry=10.8) ---
    cx, cy = 23.5, 19.5

    # Deep Midnight-Blue Celestial Enamel Gear Basin + Brass Rim Depth
    cv.ellipse_fill(cx, cy + 1.5, 19.2, 10.8, c("yellow", 0))
    cv.ellipse_fill(cx, cy + 0.8, 19.0, 10.6, c("yellow", 1))
    cv.ellipse_fill(cx, cy, 16.0, 8.8, c("navy", 0))
    cv.ellipse_fill(cx, cy, 14.8, 8.0, c("navy", 1))
    # Subtle starlight dots on celestial enamel plate
    for sx, sy in [(13, 17), (16, 23), (20, 13), (28, 14), (32, 23), (26, 25), (18, 25)]:
        cv.dot(sx, sy, c("navy", 4))

    # Radial Brass Spider-Spokes across Gear Basin
    cv.hline(9, 38, int(cy), c("yellow", 1))
    cv.vline(int(cx), 11, 28, c("yellow", 1))
    cv.line(12, 13, 35, 26, c("yellow", 1))
    cv.line(12, 26, 35, 13, c("yellow", 1))

    # Outer Wide Brass Zodiac / Horizon Ecliptic Ring (3/4 flat top face!)
    cv.ellipse_ring(cx, cy, 19.2, 10.8, 15.6, 8.6, c("yellow", 3))
    # Sunlit upper-left arc on wide brass ring
    for ang_deg in range(135, 315, 3):
        rad = math.radians(ang_deg)
        px0 = int(round(cx + 17.3 * math.cos(rad)))
        py0 = int(round(cy + 9.6 * math.sin(rad)))
        cv.dot(px0, py0, c("yellow", 4 if ang_deg > 250 else 5))
    # 12 Radial Degree Tick Marks around Outer Brass Ring (zero letters!)
    for i in range(12):
        rad = math.radians(i * 30)
        tx0 = int(round(cx + 16.2 * math.cos(rad)))
        ty0 = int(round(cy + 9.0 * math.sin(rad)))
        tx1 = int(round(cx + 18.4 * math.cos(rad)))
        ty1 = int(round(cy + 10.2 * math.sin(rad)))
        cv.line(tx0, ty0, tx1, ty1, c("yellow", 1))

    # Three Concentric Toothed Brass Gear Orbital Rings inside Basin
    cv.ellipse_ring(cx, cy, 13.0, 7.1, 11.7, 6.3, c("yellow", 3))
    cv.ellipse_ring(cx, cy, 9.4, 5.1, 8.1, 4.3, c("orange", 4))
    cv.ellipse_ring(cx, cy, 5.8, 3.2, 3.8, 2.0, c("yellow", 4))
    # Central Brass Drive Pinion Hub
    cv.ellipse_fill(cx, cy, 3.2, 1.8, c("yellow", 2))
    cv.vline(23, 17, 20, c("yellow", 4))

    # Overarching Curved Brass Armillary Half-Meridian Arch (from left rim (5,19) over top (23.5,3) to right rim (42,19))
    for deg in range(180, 361, 2):
        rad = math.radians(deg)
        ax = int(round(cx + 18.5 * math.cos(rad)))
        ay = int(round(cy + 16.2 * math.sin(rad)))
        cv.dot(ax, ay, c("yellow", 5 if deg < 265 else 3))
        cv.dot(ax, ay + 1, c("yellow", 1))
    # Top Brass Armillary Finial at Crown (23..24, 1..3)
    cv.rect(23, 1, 24, 3, c("yellow", 4))
    cv.dot(23, 1, c("white", 6))

    # --- Radiant Golden Sun & Orbiting Gemstone Planets on Brass Pins ---
    # 1) Central Radiant Golden Sun Sphere (cx=23.5, cy=15.5, r=3.6)
    cv.sphere(23.5, 15.5, 3.6, [c("orange", 1), c("orange", 3), c("yellow", 3), c("yellow", 4), c("yellow", 5)])
    cv.dot(22, 14, c("white", 6))
    cv.dot(23, 14, c("white", 6))

    # 2) Inner Crimson-Amber Planet (Mercury/Mars, cx=17, cy=16)
    cv.vline(17, 17, 19, c("yellow", 3))
    cv.sphere(17.0, 15.5, 1.9, [c("red", 1), c("red", 2), c("red", 4), c("orange", 4), c("white", 6)])

    # 3) Ringed Ochre-Gold Saturn on Left Orbit (cx=11.5, cy=20.5)
    cv.vline(12, 22, 23, c("yellow", 3))
    cv.line(8, 22, 15, 19, c("cream", 4))  # back tilt of planetary ring
    cv.sphere(11.5, 20.5, 2.2, [c("orange", 0), c("orange", 2), c("orange", 4), c("yellow", 4), c("yellow", 5)])
    cv.line(8, 21, 15, 20, c("cream", 6))  # bright front planetary ring!

    # 4) Sapphire-Emerald Terra + Silver Pearl Moon on Front-Right Orbit (cx=29.5, cy=22)
    cv.vline(29, 23, 25, c("yellow", 3))
    cv.sphere(29.5, 21.5, 2.4, [c("blue", 0), c("blue", 2), c("blue", 4), c("teal", 4), c("white", 6)])
    cv.dot(29, 21, c("green", 4))  # green continent fleck
    cv.line(31, 21, 33, 20, c("yellow", 4))  # miniature lunar arm
    cv.rect(33, 19, 34, 20, c("coolwhite", 5))
    cv.dot(33, 19, c("white", 6))

    # 5) Outer Luminous Cyan-Azure Ice Giant on Upper-Right Orbit (cx=34.5, cy=14.5)
    cv.vline(34, 16, 18, c("yellow", 3))
    cv.sphere(34.5, 14.5, 2.1, [c("glass", 1), c("glass", 3), c("glass", 4), c("glass", 6), c("white", 6)])

    return cv


# ---------------------------------------------------------------------------
# 6. sp-ogv2-difference-engine.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_difference_engine() -> Canvas:
    cv = Canvas(64, 48)

    # Bottom contact shadow across wide Victorian frame
    cv.rect(4, 42, 58, 45, c("darkwood", 0))
    cv.hline(6, 56, 46, c("kuro", 0))

    # --- Lower Victorian Walnut & Cast-Iron Cabinet Trestle Base (x=5..55, y=29..44) ---
    # Ornate Cast-Iron Arched End & Center Trestle Legs + Lower Tie-Rod (y=36..44)
    cv.rect(6, 36, 54, 43, c("darkwood", 1))
    # Horizontal steel tie-bar & brass center collar at bottom (y=42)
    cv.hline(8, 52, 42, c("steel", 3))
    cv.hline(8, 52, 41, c("kuro", 0))
    cv.rect(27, 41, 30, 43, c("yellow", 3))
    # Cast-iron trestle stanchions (left x=6..9, mid x=27..30, right x=50..53)
    for lx in (6, 27, 50):
        cv.rect(lx, 36, lx + 3, 44, c("steel", 1))
        cv.vline(lx, 36, 44, c("kuro", 0))
        cv.vline(lx + 1, 36, 43, c("steel", 4))
        cv.hline(lx - 1, lx + 4, 44, c("kuro", 0))
        cv.dot(lx + 2, 38, c("yellow", 4))
    # Twin Recessed Walnut Instrument Drawers under Bedplate (x=11..25 and x=32..48, y=36..40)
    for dx0, dx1 in ((11, 25), (32, 48)):
        cv.rect(dx0, 36, dx1, 40, c("wood", 2))
        cv.rect(dx0 + 1, 37, dx1 - 1, 39, c("maple", 3))
        mx = (dx0 + dx1) // 2
        cv.hline(mx - 1, mx + 1, 38, c("yellow", 4))

    # Wide 3/4 Polished Walnut & Cast-Iron Machine Bedplate (x=5..55, y=29..35, 7px deep!)
    cv.rect(5, 29, 55, 35, c("wood", 4))
    cv.hline(6, 54, 29, c("darkwood", 0))
    cv.vline(5, 30, 35, c("darkwood", 0))
    cv.vline(55, 30, 35, c("darkwood", 0))
    cv.hline(6, 53, 30, c("cedar", 5))
    cv.hline(6, 54, 34, c("maple", 2))
    cv.hline(5, 55, 35, c("darkwood", 0))
    # Sunken Heavy Machined Steel Bedplate inside Walnut Rim (x=9..48, y=30..33)
    cv.rect(9, 30, 48, 33, c("steel", 2))
    cv.hline(9, 48, 30, c("kuro", 1))
    cv.hline(10, 47, 33, c("steel", 4))

    # --- Upper Cast-Iron Stanchions & 3/4 Top Bevel-Gear Entablature (x=9..48, y=4..32) ---
    # Rear dark mechanical shadow backdrop & carry-lever bars so the 6 brass columns pop crisply!
    cv.rect(11, 11, 46, 30, c("kuro", 0))
    for cy_bar in (16, 21, 26):
        cv.hline(11, 46, cy_bar, c("steel", 1))

    # Three Stout Vertical Steel Frame Columns (left x=9..10, center x=28..29, right x=47..48)
    for sx in (9, 28, 47):
        cv.vline(sx, 6, 32, c("steel", 4))
        cv.vline(sx + 1, 6, 32, c("steel", 1))
        cv.dot(sx, 32, c("yellow", 4))

    # --- 6 Vertical Columns of Stacked Brass Number Wheels (2 banks of 3: x=12,17,22 & x=31,36,41) ---
    wheel_cols = (12, 17, 22, 31, 36, 41)
    wheel_rows = (12, 17, 22, 27)  # 4 stacked 4px-tall brass figure wheels per column = 24 wheels!

    for wx in wheel_cols:
        # Polished vertical steel spindle running through the column
        cv.vline(wx + 1, 9, 32, c("steel", 4))
        cv.vline(wx + 2, 9, 32, c("steel", 2))
        # Brass bottom thrust-bearing collar on steel bedplate
        cv.hline(wx, wx + 3, 32, c("yellow", 4))
        # 4 Stacked Cylindrical Brass Figure-Wheels
        for wy in wheel_rows:
            # 4px wide x 4px tall wheel (x=wx..wx+3, y=wy..wy+3)
            cv.hline(wx, wx + 3, wy, c("yellow", 5))  # sunlit top bevel of wheel!
            for ry in range(wy + 1, wy + 4):
                cv.dot(wx, ry, c("yellow", 4))
                cv.dot(wx + 1, ry, c("yellow", 3))
                cv.dot(wx + 2, ry, c("yellow", 2))
                cv.dot(wx + 3, ry, c("orange", 1))
            # Subtle engraved graduation tick marks (zero text/digits!)
            cv.dot(wx + 1, wy + 2, c("yellow", 0))
            cv.dot(wx + 3, wy + 1, c("yellow", 0))
            # Copper carry-pawl finger between wheels
            cv.dot(wx + 3, wy + 3, c("orange", 4))

    # --- 3/4 Top Cast-Iron & Brass Crown Frame with Meshing Bevel Gears (x=8..49, y=4..11, 8px deep!) ---
    cv.rect(8, 4, 49, 11, c("steel", 2))
    cv.hline(9, 48, 4, c("kuro", 0))
    cv.vline(8, 5, 11, c("kuro", 0))
    cv.vline(49, 5, 11, c("kuro", 0))
    cv.hline(9, 47, 5, c("steel", 5))  # sunlit top rail!
    cv.rect(10, 6, 47, 9, c("kuro", 1))  # open top gear trough
    cv.hline(9, 48, 10, c("steel", 4))
    cv.hline(8, 49, 11, c("kuro", 0))
    # Horizontal Polished Steel Master Drive Shaft & 6 Elliptical Brass Bevel-Gears on Top Plane!
    cv.hline(10, 50, 7, c("steel", 5))
    cv.hline(10, 50, 8, c("steel", 2))
    for wx in wheel_cols:
        cv.rect(wx, 6, wx + 3, 9, c("yellow", 3))
        cv.hline(wx, wx + 2, 6, c("yellow", 5))
        cv.dot(wx + 3, 9, c("yellow", 1))
    # Corner brass acorn finials atop the 3 stanchions
    for fx in (9, 28, 47):
        cv.rect(fx, 2, fx + 1, 4, c("yellow", 4))
        cv.dot(fx, 2, c("yellow", 5))

    # --- Right Side: Geared Gearbox, Spoked Flywheel & Hand-Crank (x=49..62, y=13..31) ---
    # Brass bevel-drive gearbox housing on right of bedplate (x=49..53, y=19..31)
    cv.rect(49, 19, 53, 31, c("steel", 2))
    cv.hline(49, 53, 19, c("steel", 4))
    cv.rect(50, 21, 52, 25, c("yellow", 3))
    # Cast-iron & brass spoked flywheel seen in 3/4 profile (x=52..56, y=13..28)
    cv.ellipse_ring(54.0, 20.5, 2.4, 7.2, 1.0, 4.8, c("steel", 3))
    cv.vline(53, 14, 26, c("steel", 5))  # bright rim highlight
    cv.rect(53, 19, 55, 22, c("yellow", 4))  # brass flywheel hub
    # S-Curved Brass Crank Arm & Turned Mahogany Handle Grip (x=55..62, y=20..27)
    cv.line(55, 20, 58, 25, c("yellow", 4))
    cv.line(55, 21, 58, 26, c("yellow", 2))
    cv.rect(58, 25, 62, 27, c("maple", 4))
    cv.hline(58, 62, 25, c("cedar", 6))
    cv.hline(58, 62, 27, c("darkwood", 1))
    cv.dot(62, 26, c("yellow", 4))  # brass end-cap screw

    # --- Left Side: Stereotype Print Carriage & Cascading Cream Paper Tape Roll (x=2..9, y=15..39) ---
    # Iron & brass print-platen carriage mounted on left of frame (x=4..9, y=21..31)
    cv.rect(4, 22, 9, 31, c("steel", 2))
    cv.hline(4, 9, 22, c("steel", 4))
    cv.rect(5, 24, 8, 26, c("orange", 3))  # copper ink roller
    # Cylindrical Spool of Cream Paper Tape on Top Bracket (x=3..8, y=15..21)
    cv.vline(3, 17, 22, c("yellow", 3))
    cv.vline(8, 17, 22, c("yellow", 2))
    cv.rect(4, 15, 7, 21, c("cream", 5))
    cv.hline(4, 7, 15, c("cream", 6))
    cv.hline(4, 7, 16, c("white", 6))
    cv.hline(4, 7, 20, c("cream", 3))
    cv.dot(3, 18, c("yellow", 5))  # brass spool end-hub
    # Cascading Punched/Printed Cream Paper Ribbon draping down front-left (x=1..7, y=25..39)
    ribbon_rows = [
        (25, 3, 7), (26, 3, 7), (27, 2, 6), (28, 2, 6), (29, 2, 6),
        (30, 1, 5), (31, 1, 5), (32, 1, 5), (33, 2, 6), (34, 2, 6),
        (35, 2, 6), (36, 1, 5), (37, 1, 5), (38, 1, 4),
    ]
    for ry, rx0, rx1 in ribbon_rows:
        cv.hline(rx0, rx1, ry, c("cream", 6 if ry % 5 != 0 else 4))
        cv.dot(rx0, ry, c("cream", 3))
        cv.dot(rx1, ry, c("cream", 2))
        # Tiny non-text data punch/dash rows on the tape
        if ry % 2 == 1 and rx1 - rx0 >= 4:
            cv.dot(rx0 + 1, ry, c("concrete", 2))
            cv.dot(rx0 + 3, ry, c("red", 3) if ry in (27, 33) else c("concrete", 2))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("sp-ogv2-aether-tesla-dynamo.png", (48, 48), build_aether_tesla_dynamo),
        ("sp-ogv2-alchem-copper-still.png", (48, 48), build_alchem_copper_still),
        ("sp-ogv2-automaton-assembly.png", (48, 48), build_automaton_assembly),
        ("sp-ogv2-pneumatic-tube-hub.png", (48, 48), build_pneumatic_tube_hub),
        ("sp-ogv2-orrery-celestial.png", (48, 48), build_orrery_celestial),
        ("sp-ogv2-difference-engine.png", (64, 48), build_difference_engine),
    ]

    failed = False
    for filename, expected_size, fn in builders:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "OK" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:34s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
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
