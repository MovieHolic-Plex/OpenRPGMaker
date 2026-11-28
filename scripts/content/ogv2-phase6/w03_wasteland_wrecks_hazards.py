#!/usr/bin/env python3
"""OGv2 Phase 6 W03: Wasteland Armored Buggy, Rusted Bus Shelter, Hazmat Spill & Barricade props.

Pure 1-Pass procedural pixel art generator locked to `fable-city.json` (binary alpha, zero #000000).
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

RGBA = tuple[int, int, int, int]


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


P = _load_ramps(PALETTE_PATH)


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: RGBA) -> None:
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
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] - 0.5))
                self.hline(xa, xb, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.px for px in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


def _draw_offroad_wheel(c: Canvas, cx: int, cy: int, r: int) -> None:
    """Knobby desert off-road wheel with deep rubber lugs, rusted beadlock rim, and hub."""
    # Outer dark rubber circle + knobby lugs around circumference
    c.ellipse(cx, cy, r, r, P["kuro"][0])
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        lx = int(round(cx + (r + 0.4) * math.cos(rad)))
        ly = int(round(cy + (r + 0.4) * math.sin(rad)))
        lug_col = P["kuro"][2] if ly < cy else P["kuro"][0]
        c.set(lx, ly, lug_col)
    # Lit upper-left rubber tire wall
    for y in range(cy - r + 1, cy + r):
        for x in range(cx - r + 1, cx + r):
            d = math.hypot(x - cx, y - cy)
            if r - 3.2 <= d <= r - 0.6:
                lit = (cx - x) * 0.6 + (cy - y) * 0.8
                if lit > 2.0:
                    c.set(x, y, P["kuro"][3])
                elif lit > -1.0:
                    c.set(x, y, P["kuro"][2])
                else:
                    c.set(x, y, P["asphalt"][0])
            elif d > r - 1.5 and y >= cy + r - 2:
                c.set(x, y, P["earth"][0])  # desert dust on lower tread
    # Rusted steel beadlock rim
    c.ellipse(cx, cy, r - 3.2, r - 3.2, P["steel"][1])
    c.ellipse(cx, cy, r - 4.2, r - 4.2, P["cha"][3])
    for deg in range(0, 360, 60):
        rad = math.radians(deg)
        bx = int(round(cx + (r - 3.6) * math.cos(rad)))
        by = int(round(cy + (r - 3.6) * math.sin(rad)))
        c.set(bx, by, P["steel"][5])
    # Center hub nut
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, P["steel"][2])
    c.set(cx, cy, P["yellow"][4])
    c.set(cx - 1, cy - 1, P["steel"][5])


def build_armored_buggy() -> Path:
    """1. wl-ogv2-armored-buggy.png (80x48, 5x3 tiles)."""
    c = Canvas(80, 48)
    rng = random.Random(60301)

    # Ground contact shadow (opaque dark road/sand shadow, offset bottom-right)
    c.ellipse(41, 41, 34, 4.5, P["asphalt"][0])
    c.ellipse(19, 42, 10, 3.2, P["ink"][0])
    c.ellipse(59, 42, 10, 3.2, P["ink"][0])
    c.rect(18, 39, 64, 43, P["asphalt"][0])

    # Far-side (north) tires peeking above hood & rear rack for 3/4 depth
    c.ellipse(18, 15, 6.0, 3.2, P["kuro"][0])
    c.ellipse(18, 14, 4.8, 2.0, P["kuro"][3])
    c.hline(15, 21, 13, P["kuro"][4])
    c.ellipse(58, 15, 6.0, 3.2, P["kuro"][0])
    c.ellipse(58, 14, 4.8, 2.0, P["kuro"][3])
    c.hline(55, 61, 13, P["kuro"][4])

    # Rear twin exhaust stacks (left rear)
    for ex_x in (6, 9):
        c.rect(ex_x, 9, ex_x + 1, 24, P["kuro"][1])
        c.vline(ex_x, 10, 22, P["steel"][4])
        c.vline(ex_x + 1, 10, 22, P["cha"][2])
        c.set(ex_x, 9, P["ink"][0])
        c.set(ex_x + 1, 9, P["steel"][2])
        c.hline(ex_x, ex_x + 1, 15, P["brick"][3])  # rust heat band

    # Rear cargo cage & 3/4 top deck (x=8..23, y=14..34)
    c.poly([(8, 16), (22, 14), (24, 23), (7, 24)], P["steel"][2])
    c.poly([(9, 17), (21, 15), (23, 22), (8, 23)], P["kuro"][2])
    # Two strapped red jerrycans sitting in rear rack (clear 3/4 top + front!)
    for jx in (10, 16):
        # Jerrycan body
        c.rect(jx, 15, jx + 4, 26, P["red"][1])
        c.rect(jx, 15, jx + 4, 18, P["red"][4])  # 3/4 top plane of jerrycan
        c.hline(jx + 1, jx + 3, 15, P["red"][5])
        c.rect(jx + 1, 19, jx + 3, 25, P["red"][3])
        # Embossed X-indentation on jerrycan front
        c.set(jx + 1, 20, P["red"][1])
        c.set(jx + 3, 20, P["red"][1])
        c.set(jx + 2, 22, P["red"][4])
        c.set(jx + 1, 24, P["red"][1])
        c.set(jx + 3, 24, P["red"][1])
        # Yellow filler cap on top plane
        c.set(jx + 1, 16, P["yellow"][4])
        c.set(jx + 2, 16, P["yellow"][5])
        # Outline
        c.vline(jx - 1, 16, 26, P["maple"][0])
        c.vline(jx + 5, 16, 26, P["maple"][0])
    # Canvas hold-down strap + steel rack rail across jerrycans
    c.hline(9, 21, 21, P["straw"][4])
    c.hline(9, 21, 22, P["straw"][1])
    c.hline(8, 22, 26, P["steel"][3])
    c.hline(8, 22, 27, P["kuro"][0])

    # Lower chassis & armored belly pan (x=7..72, y=26..37)
    c.poly([(7, 26), (71, 25), (73, 35), (66, 37), (10, 37), (6, 33)], P["kuro"][1])
    # Welded side armor plates (desert ochre + rusted patch + steel rivets)
    c.poly([(20, 26), (52, 26), (51, 35), (21, 35)], P["cream"][2])
    c.poly([(21, 27), (50, 27), (49, 33), (22, 33)], P["straw"][3])
    # Rusted scrap patch welded on side door
    c.rect(31, 28, 41, 34, P["cha"][3])
    c.rect(32, 29, 40, 33, P["rooftile"][3])
    c.hline(32, 40, 29, P["orange"][3])
    for rx in (23, 27, 32, 40, 44, 48):
        c.set(rx, 28, P["steel"][5])
        c.set(rx, 33, P["kuro"][0])
    # Mud & rust splatter along lower rocker panel
    for x in range(20, 52):
        if rng.random() < 0.45:
            c.set(x, 34, P["soil"][1])
        if rng.random() < 0.25:
            c.set(x, 33, P["brick"][2])

    # Sloped 3/4 Armored Front Hood (x=50..71, y=15..27 -> prominent 12px top plane!)
    c.poly([(49, 15), (68, 17), (71, 25), (51, 26)], P["cha"][4])
    c.poly([(50, 16), (67, 18), (69, 24), (52, 25)], P["orange"][3])
    # Welded steel plate panel on hood top + highlights
    c.poly([(52, 17), (65, 18), (66, 23), (53, 23)], P["steel"][3])
    c.hline(52, 65, 17, P["steel"][5])
    # Exposed supercharger / V8 air-scoop in center of hood top plane
    c.rect(56, 15, 63, 21, P["kuro"][1])
    c.rect(57, 15, 62, 18, P["steel"][4])
    c.hline(57, 62, 15, P["steel"][6])
    c.vline(63, 16, 20, P["red"][3])  # red intake butterfly valves facing right!
    c.set(63, 17, P["red"][4])
    c.set(63, 19, P["red"][4])
    # Front hood side skirt (y=26..34)
    c.poly([(51, 26), (71, 25), (71, 34), (51, 34)], P["cha"][2])
    c.hline(52, 70, 26, P["orange"][4])

    # Cabin 3/4 Roof Top Plane & Rusted Roll-Cage (x=21..51, y=8..27)
    # Roof top plane: y=8..19 (12px tall clear 3/4 top surface!)
    c.poly([(22, 9), (47, 9), (50, 18), (20, 19)], P["cha"][3])
    c.poly([(23, 10), (46, 10), (48, 17), (22, 18)], P["cream"][3])
    # Corrugated steel patch welded onto roof top
    for ry in range(11, 17):
        col = P["steel"][5] if ry % 2 == 0 else P["steel"][2]
        c.hline(26, 39, ry, col)
    # Rust streaks on roof top
    for rx, ry in [(24, 12), (25, 13), (41, 11), (42, 12), (43, 15), (38, 16)]:
        c.set(rx, ry, P["rooftile"][3])
        c.set(rx + 1, ry, P["brick"][3])
    # Tubular roll-cage perimeter rails around roof top
    c.hline(22, 47, 8, P["brick"][2])
    c.hline(22, 47, 9, P["orange"][3])
    c.hline(20, 49, 18, P["cha"][5])
    c.hline(20, 49, 19, P["brick"][1])
    c.line(22, 9, 20, 19, P["orange"][3])
    c.line(47, 9, 50, 18, P["cha"][2])
    # Diagonal roll-cage A/B/C pillars
    c.line(20, 19, 19, 26, P["brick"][2])
    c.line(21, 19, 20, 26, P["orange"][3])
    c.line(35, 19, 35, 26, P["cha"][3])
    c.line(49, 18, 52, 26, P["orange"][3])
    c.line(50, 18, 53, 26, P["brick"][1])

    # Louvered side window armor (x=22..48, y=20..26) & sloped armored windshield
    c.rect(22, 20, 34, 25, P["glass"][0])
    c.rect(36, 20, 49, 25, P["glass"][0])
    for wy in (20, 22, 24):
        c.hline(22, 34, wy, P["steel"][4])
        c.hline(36, 49, wy, P["steel"][4])
    for wy in (21, 23):
        c.hline(23, 33, wy, P["glass"][2])
        c.hline(37, 48, wy, P["glass"][2])
    # Sloped front windshield (x=48..54, y=11..24) with armor mesh slats
    c.poly([(47, 10), (51, 15), (54, 24), (50, 19)], P["glass"][1])
    for sy in range(12, 23, 2):
        sx = 48 + (sy - 11) // 3
        c.hline(sx, sx + 3, sy, P["steel"][4])
        c.set(sx + 2, sy + 1, P["glass"][4])

    # Roof Spotlight Rack (3 round spotlights facing right along x=47..52, y=7..18)
    c.vline(48, 7, 18, P["kuro"][1])
    for ly in (8, 12, 16):
        c.rect(47, ly - 1, 50, ly + 1, P["kuro"][1])
        c.set(48, ly - 1, P["steel"][4])
        c.set(50, ly, P["yellow"][5])
        c.set(51, ly, P["white"][6])
        c.set(50, ly - 1, P["yellow"][3])

    # Heavy Welded Front Ram Bumper & Sawtooth Plow (x=68..77, y=18..37)
    c.poly([(69, 18), (74, 19), (76, 35), (69, 36)], P["kuro"][1])
    c.vline(70, 19, 35, P["steel"][4])
    c.vline(71, 19, 35, P["steel"][2])
    # Diagonal hazard stripes (pure diagonal bars, zero letters)
    for hy in range(20, 35):
        hcol = P["yellow"][3] if (hy // 2) % 2 == 0 else P["kuro"][1]
        c.set(72, hy, hcol)
        c.set(73, hy, P["orange"][2] if hcol == P["yellow"][3] else P["kuro"][0])
    # Sharp steel ram spikes jutting right
    for sy in (20, 24, 28, 32):
        c.hline(74, 76, sy, P["steel"][5])
        c.set(77, sy, P["steel"][6])
        c.hline(74, 76, sy + 1, P["steel"][2])
    # Armored front headlight cage
    c.rect(68, 22, 70, 25, P["kuro"][0])
    c.set(69, 23, P["yellow"][5])
    c.set(70, 23, P["white"][6])
    c.set(69, 24, P["orange"][4])

    # Wheel arches (dark wheelwells before drawing foreground knobby tires)
    c.ellipse(18, 35, 8.2, 7.5, P["ink"][0])
    c.ellipse(58, 35, 8.2, 7.5, P["ink"][0])
    _draw_offroad_wheel(c, 18, 36, 7)
    _draw_offroad_wheel(c, 58, 36, 7)

    out = OUT_DIR / "wl-ogv2-armored-buggy.png"
    c.save(out)
    return out


def build_rusted_bus_shelter() -> Path:
    """2. wl-ogv2-rusted-bus-shelter.png (96x48, 6x3 tiles)."""
    c = Canvas(96, 48)
    rng = random.Random(60302)

    # Ground contact shadow beneath sandbag barricade & bus hull
    c.ellipse(48, 43, 44, 4.0, P["asphalt"][0])
    c.rect(6, 40, 90, 45, P["asphalt"][0])
    c.hline(8, 88, 45, P["ink"][0])

    # Main bus outer silhouette shell (x=6..89, y=6..39)
    # 3/4 Curved Sun-Bleached Ochre/Cream Bus Roof Top Plane (y=6..20 -> 15px tall!)
    c.poly([(10, 6), (83, 6), (88, 11), (89, 20), (6, 20), (7, 11)], P["cha"][1])
    c.poly([(11, 7), (82, 7), (87, 11), (88, 19), (7, 19), (8, 11)], P["cream"][4])
    # Roof crown gradient (bright top-left sun-bleached cream -> warm ochre -> rust brow)
    for y in range(7, 20):
        if y <= 9:
            col = P["cream"][5]
        elif y <= 13:
            col = P["cream"][4]
        elif y <= 16:
            col = P["yellow"][3]
        else:
            col = P["orange"][3]
        x_pad = 3 if y <= 8 else (1 if y <= 10 else 0)
        c.hline(8 + x_pad, 86 - x_pad, y, col)

    # Longitudinal transit roof ribs
    for ry in (10, 14, 17):
        c.hline(9, 85, ry, P["straw"][2])
    # Oxidized rust blooms across sun-bleached roof
    for rx, ry, rw, rh in [(14, 8, 7, 4), (31, 14, 6, 4), (55, 8, 6, 3), (80, 14, 6, 4)]:
        c.ellipse(rx + rw / 2, ry + rh / 2, rw / 2, rh / 2, P["rooftile"][3])
        c.ellipse(rx + rw / 2, ry + rh / 2, rw / 3, rh / 3, P["brick"][3])

    # Two vintage roof escape hatches (3/4 raised squares)
    for hx in (23, 59):
        c.rect(hx, 9, hx + 8, 15, P["steel"][1])
        c.rect(hx + 1, 10, hx + 7, 14, P["coolwhite"][3])
        c.hline(hx + 1, hx + 7, 10, P["white"][5])
        c.rect(hx + 3, 11, hx + 5, 13, P["steel"][3])
    # Prop open the right hatch slightly as a lookout vent
    c.hline(60, 66, 14, P["ink"][0])

    # Bolted corrugated iron patch sheets on roof top plane
    for px0, py0, px1, py1 in [(36, 7, 53, 18), (70, 9, 83, 18)]:
        c.rect(px0 - 1, py0, px1 + 1, py1, P["kuro"][2])
        for y in range(py0, py1 + 1):
            stripe = P["steel"][5] if y % 2 == 0 else P["steel"][2]
            c.hline(px0, px1, y, stripe)
        # Rust spots & corner rivets on corrugated patches
        for rx in (px0 + 1, px1 - 1):
            for ry in (py0 + 1, py1 - 1):
                c.set(rx, ry, P["brick"][2])
        c.rect(px0 + 3, py0 + 3, px0 + 6, py0 + 5, P["cha"][3])

    # Makeshift survivor antenna / lookout pipe on left roof corner
    c.vline(13, 3, 10, P["steel"][2])
    c.vline(14, 4, 10, P["steel"][5])
    c.hline(11, 16, 4, P["brick"][3])
    c.set(16, 3, P["red"][4])  # tattered red marker rag

    # Front-Facing Side Wall of Bus (x=6..89, y=20..38)
    c.rect(6, 20, 89, 38, P["cha"][2])
    c.hline(6, 89, 20, P["brick"][1])  # roof drip-rail shadow
    # Faded transit beltline stripe (teal/blue) + ochre lower body
    c.rect(7, 29, 87, 31, P["teal"][2])
    c.hline(7, 87, 29, P["teal"][4])
    c.rect(7, 32, 87, 37, P["orange"][2])
    # Rust patches peeling through lower bus skin
    for _ in range(45):
        rx = rng.randint(8, 86)
        ry = rng.randint(30, 36)
        c.set(rx, ry, rng.choice([P["brick"][2], P["rooftile"][2], P["cha"][3], P["yellow"][2]]))

    # 5 Boarded Passenger Windows with Horizontal Firing Slits (y=21..28)
    win_xs = [(10, 19), (22, 31), (34, 43), (46, 55), (58, 67)]
    for idx, (wx0, wx1) in enumerate(win_xs):
        # Dark interior bus cavity
        c.rect(wx0, 21, wx1, 28, P["ink"][0])
        if idx % 2 == 0:
            # Wooden planks nailed across top & bottom leaving y=24..25 firing slit!
            c.rect(wx0, 21, wx1, 23, P["cedar"][3])
            c.hline(wx0, wx1, 21, P["cedar"][5])
            c.hline(wx0, wx1, 23, P["wood"][2])
            c.rect(wx0, 26, wx1, 28, P["wood"][4])
            c.hline(wx0, wx1, 26, P["cedar"][4])
            # Nails
            for nx in (wx0 + 1, wx1 - 1):
                c.set(nx, 22, P["kuro"][1])
                c.set(nx, 27, P["kuro"][1])
        else:
            # Bolted scrap steel armor plate with recessed gun-port slit at y=24..25!
            c.rect(wx0, 21, wx1, 23, P["steel"][3])
            c.hline(wx0, wx1, 21, P["steel"][5])
            c.rect(wx0, 26, wx1, 28, P["steel"][2])
            c.hline(wx0, wx1, 26, P["steel"][4])
            c.set(wx0 + 2, 22, P["brick"][2])
            c.set(wx1 - 2, 27, P["brick"][2])
        # Subtle metallic glint inside firing slit
        c.set((wx0 + wx1) // 2, 25, P["steel"][3])

    # Jammed folding transit door (x=70..77, y=21..36) barred with diagonal iron beam
    c.rect(70, 21, 77, 36, P["kuro"][1])
    c.vline(73, 21, 36, P["ink"][0])
    c.vline(71, 22, 35, P["steel"][2])
    c.vline(75, 22, 35, P["steel"][2])
    c.line(70, 23, 77, 33, P["brick"][3])
    c.line(70, 24, 77, 34, P["orange"][3])

    # Rounded Vintage Bus Nose on Right End (x=79..90, y=15..37)
    c.poly([(79, 20), (88, 19), (90, 26), (90, 36), (79, 36)], P["yellow"][3])
    c.poly([(80, 21), (88, 21), (89, 27), (80, 27)], P["glass"][1])  # curved front windshield
    c.hline(80, 88, 22, P["steel"][4])  # windshield armor visor
    c.hline(80, 88, 25, P["steel"][3])
    # Ribbed front radiator grille + flickering survivor amber lamp
    c.rect(83, 29, 89, 34, P["kuro"][1])
    for gy in (30, 32, 34):
        c.hline(84, 88, gy, P["steel"][4])
    c.rect(80, 30, 82, 32, P["orange"][4])
    c.set(81, 31, P["yellow"][5])

    # Sunken/stripped rear wheel hub peeking behind sandbags (x=18..28, y=34..42)
    c.ellipse(23, 38, 5.0, 4.5, P["kuro"][0])
    c.ellipse(23, 38, 3.0, 2.8, P["cha"][2])

    # Fortified Sandbag Barricade Base along entire front (x=5..91, y=34..44)
    def draw_sandbag(sx: int, sy: int, sw: int = 8, sh: int = 4) -> None:
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, P["earth"][0])
        c.rect(sx + 1, sy, sx + sw - 2, sy + sh - 2, P["straw"][3])
        c.hline(sx + 1, sx + sw - 2, sy, P["cream"][4])  # 3/4 top highlight of sandbag
        c.hline(sx + 1, sx + sw - 2, sy + sh - 2, P["earth"][1])
        c.set(sx, sy + 1, P["soil"][1])
        c.set(sx + sw - 1, sy + 1, P["soil"][0])
        # Burlap seam tie
        c.set(sx + sw // 2, sy + 1, P["straw"][2])

    # Upper course of sandbags (y=35..38)
    for bx in range(9, 82, 9):
        if bx == 18:
            continue  # gap showing rusted wheel hub & corrugated scrap plate
        draw_sandbag(bx, 35, 8, 4)
    # Corrugated scrap metal kick-plate leaning at x=26..36
    c.poly([(25, 34), (35, 33), (36, 42), (24, 42)], P["steel"][2])
    for ky in range(34, 42, 2):
        c.hline(26, 34, ky, P["steel"][4])
    # Lower foreground course of sandbags (y=39..43)
    for bx in range(5, 86, 8):
        draw_sandbag(bx, 39, 8, 4)

    out = OUT_DIR / "wl-ogv2-rusted-bus-shelter.png"
    c.save(out)
    return out


def _draw_upright_drum(c: Canvas, x0: int, y0: int, w: int, h: int, trefoil: bool) -> None:
    """3/4 upright yellow steel hazmat drum with elliptical top lid & rolling hoops."""
    cx = x0 + w / 2.0 - 0.5
    # Main cylindrical body
    for y in range(y0 + 3, y0 + h - 2):
        for x in range(x0, x0 + w):
            rel = (x - x0) / max(w - 1, 1)
            if x == x0 or x == x0 + w - 1:
                col = P["yellow"][0]
            elif rel < 0.22:
                col = P["yellow"][3]
            elif rel < 0.52:
                col = P["yellow"][4]
            elif rel < 0.78:
                col = P["yellow"][2]
            else:
                col = P["orange"][1]
            c.set(x, y, col)
    # Rounded bottom rim
    c.ellipse(cx, y0 + h - 3, w / 2.0, 2.6, P["yellow"][0])
    c.ellipse(cx, y0 + h - 3.6, w / 2.0 - 1, 2.0, P["yellow"][2])

    # Two raised rolling hoops
    for hy in (y0 + 9, y0 + 14):
        c.hline(x0, x0 + w - 1, hy, P["yellow"][5])
        c.hline(x0 + 1, x0 + w - 2, hy + 1, P["yellow"][1])
        c.set(x0, hy, P["cha"][2])
        c.set(x0 + w - 1, hy, P["yellow"][0])

    # Rust streaks
    c.vline(x0 + w - 3, y0 + 6, y0 + 13, P["rooftile"][3])
    c.set(x0 + 2, y0 + 15, P["brick"][3])
    c.set(x0 + 3, y0 + 16, P["cha"][3])

    # Radiation trefoil symbol (3 dark blades + 1px hub on bright yellow, ZERO text)
    if trefoil:
        tx, ty = int(round(cx)), y0 + 11
        c.rect(tx - 2, ty - 1, tx + 2, ty + 2, P["yellow"][4])
        c.set(tx, ty + 1, P["ink"][0])  # center dot
        c.set(tx - 2, ty - 1, P["ink"][0])  # top-left blade
        c.set(tx - 1, ty, P["ink"][0])
        c.set(tx + 2, ty - 1, P["ink"][0])  # top-right blade
        c.set(tx + 1, ty, P["ink"][0])
        c.set(tx, ty + 2, P["ink"][0])  # bottom blade

    # 3/4 Elliptical Recessed Top Lid (6px tall clear 3/4 top surface!)
    c.ellipse(cx, y0 + 3.0, w / 2.0, 3.2, P["steel"][2])
    c.ellipse(cx, y0 + 3.0, w / 2.0 - 1.0, 2.3, P["yellow"][3])
    c.hline(x0 + 2, x0 + w - 3, y0 + 1, P["steel"][5])  # top chime highlight
    c.hline(x0 + 2, x0 + w - 3, y0 + 5, P["steel"][1])  # front chime rim
    # Bung plugs on top lid
    c.rect(x0 + 3, y0 + 2, x0 + 4, y0 + 3, P["kuro"][1])
    c.set(x0 + 3, y0 + 2, P["steel"][4])
    c.set(x0 + w - 4, y0 + 3, P["cha"][2])


def build_hazmat_barrels_spill() -> Path:
    """3. wl-ogv2-hazmat-barrels-spill.png (48x32, 3x2 tiles)."""
    c = Canvas(48, 32)

    # Cracked wasteland asphalt/earth ground patch under barrels & spill
    c.ellipse(23, 22, 20, 7.5, P["asphalt"][1])
    c.ellipse(14, 21, 11, 6.0, P["pavement"][0])
    c.ellipse(31, 24, 14, 6.2, P["asphalt"][0])
    # Ground cracks
    c.line(5, 23, 12, 26, P["ink"][0])
    c.line(8, 25, 10, 28, P["ink"][0])
    c.line(38, 17, 43, 20, P["ink"][0])

    # Back-center upright drum (x=15..27, y=2..21)
    _draw_upright_drum(c, 15, 2, 13, 19, trefoil=False)
    # Green toxic ooze weeping from a corroded seam on back drum
    c.vline(21, 9, 16, P["green"][4])
    c.set(22, 12, P["foliage"][6])

    # Front-left upright drum with radiation trefoil (x=4..16, y=5..25)
    _draw_upright_drum(c, 4, 5, 13, 20, trefoil=True)

    # Tipped / fallen leaking yellow drum on right (x=22..42, y=10..22)
    for y in range(10, 22):
        for x in range(24, 42):
            rel_y = (y - 10) / 11.0
            if y in (10, 21) or x == 41:
                col = P["yellow"][0]
            elif rel_y < 0.25:
                col = P["yellow"][5]  # 3/4 top flank of horizontal cylinder!
            elif rel_y < 0.55:
                col = P["yellow"][3]
            elif rel_y < 0.80:
                col = P["orange"][2]
            else:
                col = P["cha"][1]
            c.set(x, y, col)
    # Rounded right bottom end of tipped barrel + rolling ribs
    c.ellipse(41, 15.5, 2.2, 5.5, P["orange"][1])
    for rx in (30, 36):
        c.vline(rx, 10, 21, P["yellow"][5])
        c.vline(rx + 1, 11, 20, P["cha"][2])
    # Rust patch on tipped barrel
    c.rect(32, 13, 34, 16, P["rooftile"][3])
    c.set(33, 14, P["brick"][2])
    # Open dark circular mouth on left end of tipped barrel (x=21..26, y=10..21)
    c.ellipse(24, 15.5, 3.0, 5.6, P["steel"][3])
    c.ellipse(24, 15.5, 2.0, 4.4, P["ink"][0])
    c.set(23, 11, P["steel"][5])

    # Glowing Green Radioactive Puddle & Pouring Stream (x=14..45, y=17..30)
    puddle_blobs = [
        (26, 24, 11.5, 5.2),
        (35, 25, 9.0, 4.5),
        (19, 26, 6.5, 3.4),
    ]
    for bx, by, rx, ry in puddle_blobs:
        c.ellipse(bx, by, rx + 1.0, ry + 0.8, P["foliage"][0])
    for bx, by, rx, ry in puddle_blobs:
        c.ellipse(bx, by, rx, ry, P["green"][2])
    for bx, by, rx, ry in puddle_blobs:
        c.ellipse(bx, by, rx * 0.75, ry * 0.72, P["green"][4])
    for bx, by, rx, ry in puddle_blobs:
        c.ellipse(bx, by, rx * 0.45, ry * 0.42, P["foliage"][6])

    # Pouring toxic stream gushing out of open barrel mouth (x=23..26, y=16..23)
    c.poly([(23, 16), (26, 17), (28, 23), (21, 23)], P["green"][3])
    c.vline(24, 16, 23, P["foliage"][6])
    c.vline(25, 17, 23, P["green"][5])

    # Bright radioactive bubbles & specular toxic glints
    for gx, gy in [(25, 23), (27, 24), (33, 25), (37, 24), (19, 26)]:
        c.set(gx, gy, P["yellow"][5])
        c.set(gx + 1, gy, P["green"][5])
    c.set(30, 22, P["white"][6])

    out = OUT_DIR / "wl-ogv2-hazmat-barrels-spill.png"
    c.save(out)
    return out


def _draw_stacked_tire(c: Canvas, cx: int, y_top: int, rx: int = 7) -> None:
    """Single 3/4 horizontal rubber tire with clear elliptical top donut & ribbed tread."""
    # Tread side cylinder (5px tall)
    for dy in range(2, 7):
        c.ellipse(cx, y_top + dy, rx, 2.8, P["kuro"][0] if dy >= 5 else P["kuro"][1])
    # Vertical tread lugs across front face
    for tx in range(cx - rx + 1, cx + rx, 2):
        c.vline(tx, y_top + 4, y_top + 6, P["kuro"][2])
        c.set(tx, y_top + 7, P["earth"][0])
    # 3/4 Elliptical top sidewall + dark center hole
    c.ellipse(cx, y_top + 2.2, rx, 2.8, P["kuro"][3])
    c.ellipse(cx, y_top + 1.9, rx - 1.0, 2.1, P["kuro"][4])
    c.ellipse(cx, y_top + 2.2, rx * 0.48, 1.3, P["ink"][0])


def build_tire_spike_wall() -> Path:
    """4. wl-ogv2-tire-spike-wall.png (64x32, 4x2 tiles)."""
    c = Canvas(64, 32)

    # Ground contact shadow & gravel/dirt base
    c.ellipse(32, 26, 29, 4.2, P["asphalt"][0])
    c.rect(5, 24, 59, 28, P["asphalt"][0])
    c.hline(7, 57, 29, P["ink"][0])
    for rx in (8, 15, 28, 41, 53):
        c.rect(rx, 26, rx + 2, 27, P["soil"][2])
        c.set(rx + 1, 26, P["earth"][3])

    # Rear-row angled rusted rebar spikes jutting upward & outward (y=2..24)
    rear_spikes = [
        (9, 20, 5, 4),
        (17, 19, 14, 2),
        (26, 18, 25, 2),
        (36, 18, 38, 2),
        (46, 19, 50, 3),
        (54, 20, 59, 5),
    ]
    for x0, y0, x1, y1 in rear_spikes:
        c.line(x0, y0, x1, y1, P["brick"][1])
        c.line(x0 + 1, y0, x1 + 1, y1 + 1, P["cha"][4])
        # Glinting sharpened steel tip
        c.set(x1, y1, P["steel"][6])
        c.set(x1 + (1 if x1 >= x0 else 0), y1 + 1, P["steel"][4])

    # Back-center bracing tire stack
    _draw_stacked_tire(c, 32, 11, rx=7)
    _draw_stacked_tire(c, 32, 6, rx=7)

    # Left tire column (3 stacked tires with staggered lean, x=4..19, y=8..27)
    _draw_stacked_tire(c, 11, 19, rx=7)
    _draw_stacked_tire(c, 12, 14, rx=7)
    _draw_stacked_tire(c, 11, 9, rx=7)

    # Right tire column (2 stacked tires + side anchor tire, x=44..60, y=10..28)
    _draw_stacked_tire(c, 52, 19, rx=7)
    _draw_stacked_tire(c, 51, 13, rx=7)

    # Welded Salvaged Car Door Armor Plate (center-left x=16..34, y=8..27)
    # 3/4 slanted top edge bevel + faded blue/teal car door + empty window frame
    c.poly([(17, 9), (32, 8), (34, 26), (16, 27)], P["kuro"][1])
    c.poly([(18, 10), (31, 9), (33, 25), (17, 26)], P["tile"][3])
    c.line(17, 9, 32, 8, P["steel"][5])  # top thickness rim!
    c.line(18, 10, 31, 9, P["tile"][5])
    # Broken upper car door window cutout with jagged glass shards
    c.poly([(20, 11), (29, 10), (30, 15), (19, 16)], P["ink"][0])
    c.set(20, 15, P["glass"][5])
    c.set(21, 15, P["glass"][4])
    c.set(28, 11, P["glass"][5])
    # Rust patches & chrome door handle on car door
    c.rect(19, 19, 25, 24, P["brick"][3])
    c.rect(20, 20, 24, 23, P["rooftile"][3])
    c.hline(28, 30, 18, P["steel"][5])

    # Welded Rusted Car Hood Plate (center-right x=31..48, y=10..27)
    c.poly([(32, 10), (46, 11), (48, 26), (31, 27)], P["maple"][0])
    c.poly([(33, 11), (45, 12), (47, 25), (32, 26)], P["rooftile"][3])
    c.line(32, 10, 46, 11, P["orange"][4])  # 3/4 top hood lip highlight
    # Raised hood ribs + welded steel X-straps
    c.vline(37, 12, 25, P["orange"][3])
    c.vline(42, 12, 25, P["brick"][2])
    c.line(30, 15, 36, 22, P["steel"][4])
    c.line(30, 21, 36, 16, P["steel"][3])

    # Foreground low-angle anti-vehicle spikes + barbed wire coil across front
    front_spikes = [(13, 26, 8, 17), (25, 27, 22, 16), (40, 27, 43, 16), (50, 26, 56, 17)]
    for x0, y0, x1, y1 in front_spikes:
        c.line(x0, y0, x1, y1, P["cha"][2])
        c.line(x0 + 1, y0, x1 + 1, y1, P["brick"][4])
        c.set(x1, y1, P["steel"][6])
    # Barbed wire strand lashing tires & plates
    for wx in range(8, 56):
        wy = int(round(21 + 1.5 * math.sin(wx * 0.45)))
        c.set(wx, wy, P["steel"][3] if wx % 3 else P["steel"][5])

    out = OUT_DIR / "wl-ogv2-tire-spike-wall.png"
    c.save(out)
    return out


def build_hydro_planter_trough() -> Path:
    """5. wl-ogv2-hydro-planter-trough.png (48x32, 3x2 tiles)."""
    c = Canvas(48, 32)

    # Ground contact shadow
    c.ellipse(23, 27, 19, 3.4, P["asphalt"][0])
    c.rect(39, 25, 45, 29, P["ink"][0])

    # Rear conduit support posts rising behind tub ends (x=7, x=38, y=3..14)
    for px in (7, 38):
        c.vline(px, 3, 15, P["kuro"][2])
        c.vline(px + 1, 3, 15, P["steel"][4])
        c.set(px, 8, P["cha"][3])

    # Salvaged Clawfoot Bathtub (x=5..40, y=11..29)
    # Curved white enamel tub belly (y=15..26)
    c.poly([(6, 15), (39, 15), (38, 24), (34, 26), (11, 26), (7, 24)], P["coolwhite"][1])
    for y in range(16, 26):
        inset = 0 if y < 22 else (1 if y < 24 else 3)
        if y <= 18:
            col = P["white"][5]
        elif y <= 21:
            col = P["white"][4]
        elif y <= 23:
            col = P["coolwhite"][2]
        else:
            col = P["coolwhite"][0]
        c.hline(7 + inset, 38 - inset, y, col)
    # Chipped rust spots & riveted copper patch on front enamel belly
    c.rect(14, 20, 16, 22, P["kuro"][1])
    c.set(15, 21, P["brick"][2])
    c.rect(27, 21, 31, 24, P["cha"][3])
    c.rect(28, 22, 30, 23, P["orange"][3])
    c.vline(21, 19, 24, P["cream"][3])  # mineral drip stain

    # Ornate brass/iron clawfeet at bottom corners (y=25..29)
    for fx in (10, 33):
        c.rect(fx, 25, fx + 2, 28, P["cha"][2])
        c.hline(fx - 1, fx + 3, 28, P["yellow"][3])
        c.set(fx + 1, 26, P["yellow"][4])
        c.set(fx, 29, P["ink"][0])
        c.set(fx + 2, 29, P["ink"][0])

    # 3/4 Oval Bathtub Rolled Rim & Rich Moist Soil Bed (y=11..18 -> 8px deep 3/4 opening!)
    c.ellipse(22.5, 14.8, 17.5, 4.2, P["coolwhite"][1])
    c.ellipse(22.5, 14.5, 17.0, 3.8, P["white"][6])
    c.ellipse(22.5, 14.8, 14.8, 2.8, P["soil"][0])
    c.ellipse(22.5, 15.0, 13.8, 2.3, P["soil"][2])
    # Moist soil clods & moss
    for sx, sy in [(12, 15), (16, 14), (22, 15), (28, 14), (33, 15)]:
        c.set(sx, sy, P["soil"][3])
        c.set(sx + 1, sy, P["moss"][2])

    # Vintage tarnished brass faucet neck on left rim (x=5..9, y=9..15)
    c.vline(6, 10, 14, P["yellow"][2])
    c.hline(6, 9, 9, P["yellow"][4])
    c.set(9, 10, P["yellow"][3])
    c.set(9, 12, P["glass"][5])  # tiny nutrient water droplet!

    # Leafy wasteland shoots & trailing roots spilling over front tub rim
    for lx, ly in [(11, 14), (13, 13), (19, 14), (25, 14), (31, 13), (34, 14)]:
        c.set(lx, ly, P["foliage"][3])
        c.set(lx, ly - 1, P["green"][4])
        c.set(lx + 1, ly, P["foliage"][2])
    # Hanging roots over white porcelain lip
    for rx, rlen in [(18, 4), (20, 3), (24, 5), (25, 3)]:
        c.vline(rx, 17, 17 + rlen, P["moss"][2])
        c.set(rx, 17 + rlen, P["soil"][3])

    # Bioluminescent Cyan & Amber Wasteland Mushrooms (y=7..16)
    # Cyan mushroom cluster (left-center)
    cyan_shrooms = [(14, 11, 3), (17, 9, 4), (21, 12, 2)]
    for mx, my, mr in cyan_shrooms:
        c.vline(mx, my + 1, 15, P["coolwhite"][4])
        c.vline(mx + 1, my + 1, 15, P["glass"][4])
        c.ellipse(mx + 0.3, my, mr, 1.8, P["teal"][2])
        c.ellipse(mx + 0.3, my - 0.3, mr - 0.6, 1.3, P["glass"][5])
        c.set(mx - 1, my - 1, P["white"][6])
        c.set(mx + 1, my, P["glass"][6])

    # Glowing Amber mushroom cluster (right-center)
    amber_shrooms = [(27, 10, 3), (30, 8, 4), (33, 12, 2)]
    for mx, my, mr in amber_shrooms:
        c.vline(mx, my + 1, 15, P["cream"][4])
        c.vline(mx + 1, my + 1, 15, P["orange"][2])
        c.ellipse(mx + 0.3, my, mr, 1.8, P["orange"][3])
        c.ellipse(mx + 0.3, my - 0.3, mr - 0.6, 1.3, P["yellow"][4])
        c.set(mx, my - 1, P["yellow"][5])
        c.set(mx + 1, my, P["white"][6])

    # Overhead 3/4 Salvaged UV Grow-Bar Hood (x=6..40, y=2..6)
    c.poly([(7, 2), (39, 2), (40, 5), (6, 5)], P["steel"][2])
    c.hline(8, 38, 2, P["steel"][5])  # 3/4 reflector top highlight
    c.hline(7, 39, 3, P["steel"][3])
    c.hline(6, 40, 4, P["kuro"][1])
    # Glowing UV tube along underside (y=5..6)
    c.hline(8, 38, 5, P["pink"][4])
    for ux in range(9, 38, 2):
        c.set(ux, 5, P["white"][6])
        c.set(ux, 6, P["navy"][4])

    # Small salvaged battery pack & coiled power cable on right floor (x=39..45, y=19..28)
    c.line(39, 6, 41, 20, P["red"][3])
    c.rect(40, 20, 45, 27, P["kuro"][1])
    c.rect(40, 20, 45, 22, P["steel"][4])  # 3/4 battery top plane
    c.set(41, 21, P["red"][4])
    c.set(44, 21, P["teal"][4])
    c.rect(41, 23, 44, 26, P["yellow"][3])

    out = OUT_DIR / "wl-ogv2-hydro-planter-trough.png"
    c.save(out)
    return out


def build_oldworld_vending_relic() -> Path:
    """6. wl-ogv2-oldworld-vending-relic.png (32x48, 2x3 tiles)."""
    c = Canvas(32, 48)

    # Ground contact shadow
    c.rect(2, 42, 30, 45, P["asphalt"][0])
    c.hline(3, 29, 46, P["ink"][0])

    # === LEFT UNIT: Tall Retro-Futuristic Soda Machine (x=2..17, y=4..44) ===
    # Outer cabinet silhouette
    c.poly([(4, 4), (15, 4), (17, 7), (17, 43), (2, 43), (2, 7)], P["maple"][0])

    # 3/4 Curved Retro-Futuristic Roof Cap (y=4..13 -> 10px tall 3/4 top surface!)
    c.poly([(4, 5), (15, 5), (16, 12), (3, 12)], P["red"][3])
    c.hline(5, 14, 5, P["aka"][6])  # sun-bleached top crown highlight
    c.hline(4, 15, 6, P["red"][4])
    c.hline(3, 16, 7, P["red"][4])
    c.rect(3, 8, 16, 10, P["red"][3])
    # Cream curved retro brow trim separating 3/4 roof plane from front cabinet
    c.hline(3, 16, 11, P["cream"][5])
    c.hline(3, 16, 12, P["cream"][3])
    c.hline(3, 16, 13, P["maple"][1])
    # Rust spot on roof top plane
    c.rect(11, 7, 13, 9, P["cha"][3])
    c.set(12, 8, P["brick"][2])

    # Front Soda Cabinet Body (x=3..16, y=14..42)
    # Left red main door (x=3..11) + right cream selection column (x=12..15) + right depth edge (x=16)
    c.rect(3, 14, 11, 42, P["red"][2])
    c.vline(3, 14, 42, P["red"][3])
    c.rect(12, 14, 15, 42, P["cream"][3])
    c.vline(12, 14, 42, P["cream"][5])
    c.vline(16, 8, 42, P["maple"][1])  # shaded right side wall

    # Glass bottle display window (x=4..10, y=15..25)
    c.rect(4, 15, 10, 25, P["kuro"][1])
    c.rect(5, 16, 9, 24, P["glass"][1])
    # Two shelves of glowing/tinted retro soda bottles inside window
    c.hline(5, 9, 20, P["steel"][3])
    for bx, col in [(5, P["teal"][4]), (7, P["orange"][4]), (9, P["red"][4])]:
        c.vline(bx, 17, 19, col)
        c.vline(bx, 21, 23, P["green"][4] if bx == 7 else col)
    # Cracked glass diagonal glint
    c.line(5, 17, 8, 20, P["glass"][5])

    # Retro cream starburst emblem (y=27..31, ZERO text/letters!)
    c.hline(5, 9, 29, P["cream"][5])
    c.vline(7, 27, 31, P["cream"][5])
    c.set(7, 29, P["yellow"][4])
    c.set(6, 28, P["cream"][4])
    c.set(8, 30, P["cream"][4])

    # Recessed bottom bottle delivery chute (x=4..10, y=34..40)
    c.rect(4, 34, 10, 40, P["ink"][0])
    c.hline(4, 10, 34, P["steel"][4])
    c.rect(5, 35, 9, 37, P["steel"][2])  # push flap

    # Coin slot & vertical column of colorful selection buttons on cream strip (x=13..14)
    c.rect(13, 16, 14, 18, P["steel"][2])
    c.set(13, 16, P["steel"][5])
    for by, bcol in [(21, P["red"][4]), (24, P["orange"][4]), (27, P["yellow"][4]), (30, P["teal"][4]), (33, P["blue"][4])]:
        c.rect(13, by, 14, by + 1, bcol)
    # Coin return cup
    c.rect(13, 37, 14, 39, P["ink"][0])

    # Weathering & rust streaks along lower soda cabinet
    c.rect(3, 40, 15, 42, P["cha"][2])
    c.rect(8, 31, 10, 33, P["brick"][2])
    c.set(14, 41, P["brick"][1])

    # === RIGHT UNIT: Chunky Desk & Green-Phosphor CRT Terminal (x=17..30, y=16..44) ===
    # Utility desk legs & dark under-desk cavity (x=17..30, y=29..44)
    c.rect(17, 30, 30, 44, P["ink"][0])
    c.vline(18, 33, 44, P["steel"][2])
    c.vline(29, 33, 44, P["steel"][1])
    c.vline(28, 33, 44, P["steel"][3])
    # 3/4 Desktop surface (y=29..32) + front steel drawer/drive apron (y=33..37)
    c.poly([(17, 28), (29, 28), (30, 32), (17, 32)], P["steel"][3])
    c.hline(18, 29, 28, P["steel"][5])
    c.rect(18, 33, 29, 37, P["cha"][2])
    c.rect(19, 34, 28, 36, P["steel"][2])
    c.hline(21, 25, 35, P["ink"][0])  # 5.25" floppy slot
    c.set(27, 35, P["green"][4])  # drive LED
    # Tangled data cable under desk linking terminal to soda machine
    c.line(16, 38, 22, 41, P["kuro"][3])
    c.line(22, 41, 26, 38, P["teal"][2])

    # Chunky Retro CRT Monitor Housing (x=19..29, y=16..27)
    # 3/4 Top plane of beige/putty monitor shell (y=16..20 -> 5px deep top plane!)
    c.poly([(20, 16), (28, 16), (29, 20), (19, 20)], P["cream"][3])
    c.hline(20, 28, 16, P["cream"][5])
    # Cooling vent slots on monitor 3/4 top
    for vx in (21, 23, 25, 27):
        c.set(vx, 18, P["concrete"][1])
    # Monitor front bezel (x=19..29, y=20..27)
    c.rect(19, 20, 29, 27, P["cream"][2])
    c.vline(19, 20, 27, P["cream"][4])
    c.vline(29, 20, 27, P["concrete"][0])

    # Glowing Emerald-Green Phosphor CRT Screen (x=20..27, y=21..26)
    c.rect(20, 21, 27, 26, P["green"][0])
    c.rect(21, 22, 26, 25, P["green"][2])
    # Abstract phosphor scanlines & cursor/bars (ZERO English letters!)
    c.hline(21, 25, 22, P["green"][5])
    c.hline(21, 23, 23, P["foliage"][6])
    c.hline(21, 26, 24, P["green"][4])
    c.set(25, 25, P["white"][6])  # bright blinking block cursor
    c.set(28, 26, P["orange"][4])  # amber power switch

    # Sloped integrated mechanical keyboard (x=18..29, y=27..31) with green screen-glow
    c.poly([(19, 27), (28, 27), (29, 30), (18, 30)], P["cream"][3])
    c.hline(18, 29, 31, P["concrete"][0])
    for kx in range(19, 28):
        c.set(kx, 28, P["green"][4] if kx % 2 == 0 else P["concrete"][2])
        c.set(kx, 29, P["cream"][4] if kx % 2 == 1 else P["concrete"][1])

    out = OUT_DIR / "wl-ogv2-oldworld-vending-relic.png"
    c.save(out)
    return out


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_armored_buggy,
        build_rusted_bus_shelter,
        build_hazmat_barrels_spill,
        build_tire_spike_wall,
        build_hydro_planter_trough,
        build_oldworld_vending_relic,
    ]
    all_ok = True
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{status} {path.name}: {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
