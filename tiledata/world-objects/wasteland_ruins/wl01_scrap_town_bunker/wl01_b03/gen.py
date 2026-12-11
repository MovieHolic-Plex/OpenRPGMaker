#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b03.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b03
Title: 폐차장·매드맥스 개조 차고 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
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
# 1. wl-w01-gar-bug — 64x48px (4x3, Class A)
# 개조 스파이크 버기 차체 — Stripped tubular-frame desert buggy chassis with exposed V8 engine.
# ---------------------------------------------------------------------------
def make_gar_bug() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    gls = R["glass"]

    # Ground contact shadow beneath entire 3/4 desert buggy
    c.ellipse(32.5, 42.5, 28.0, 3.8, ink[0])
    c.rect(10, 41, 55, 44, kur[0])

    # --- Background (Far-Side) Knobby Off-Road Wheels Peeking Above Chassis (3/4 Top-Down Depth!) ---
    # Far-front tire crown (cx=15, cy=18) & Far-rear oversized tire crown (cx=49, cy=15)
    c.ellipse(15.0, 18.5, 5.2, 3.5, kur[0])
    c.ellipse(15.0, 18.5, 4.2, 2.5, asp[2])
    c.hline(13, 17, 16, asp[4])
    c.ellipse(49.0, 15.5, 6.5, 4.2, kur[0])
    c.ellipse(49.0, 15.5, 5.4, 3.2, asp[2])
    c.hline(46, 52, 13, asp[4])

    # --- Spiked Front Cowcatcher Ram Bumper (facing left: x=1..10, y=21..36) ---
    # Jagged forward steel spikes
    for sy in (23, 27, 31, 35):
        sx0 = 1 if sy in (27, 31) else 3
        c.hline(sx0, 8, sy, kur[0])
        c.hline(sx0 + 1, 8, sy, ibu[6] if sy < 30 else cha[5])
        c.hline(sx0 + 2, 8, sy + 1, kur[0])
    # Welded ram A-bar frame & twin round yellow-tinted rally headlights (x=7..12, y=20..35)
    c.rect(7, 21, 11, 35, kur[0])
    c.vline(8, 22, 34, cha[4])
    c.vline(9, 22, 34, stl[4])
    for hy in (21, 29):
        c.rect(8, hy, 11, hy + 3, kur[0])
        c.rect(9, hy + 1, 10, hy + 2, yel[5])
        c.px(9, hy + 1, gls[6])

    # --- Stripped Lower Chassis Frame, Patched Armor Belly & Rear Fuel Cell (x=9..58, y=18..37) ---
    c.rect(10, 21, 56, 36, kur[0])
    # 3/4 Upper Deck & Open Cockpit Floor Plane (y=19..28, x=11..55)
    c.rect(11, 19, 55, 28, stl[1])
    c.hline(11, 55, 19, cha[4])  # far-side top rail tube!
    # Patched rusted sheet-metal side armor skirt along front face (y=28..35, x=12..53)
    c.rect(12, 28, 53, 35, cha[3])
    c.hline(12, 53, 28, cha[5])  # crisp 3/4 beltline ridge!
    # Riveted hazard-striped scrap door panel in middle (x=26..42, y=29..34)
    c.rect(26, 29, 42, 34, stl[2])
    c.frame(26, 29, 42, 34, kur[0])
    for hx in range(28, 41, 3):
        c.px(hx, 31, cha[6])
        c.px(hx + 1, 32, cha[6])

    # --- Exposed Supercharged V8 Engine Block in Front Bay! (x=13..26, y=12..28) ---
    # V8 Iron Block & Twin Finned Chrome Valve Covers in 3/4 View
    c.rect(14, 17, 25, 27, kur[0])
    c.rect(15, 18, 24, 21, ibu[5])  # far cylinder bank top
    c.rect(15, 22, 24, 25, stl[3])  # near cylinder bank
    c.hline(16, 23, 18, ibu[7])
    c.hline(16, 23, 22, ibu[6])
    # Towering Chrome Supercharger Blower & Red Triple-Butterfly Scoop rising above hood! (x=16..23, y=11..18)
    c.rect(16, 11, 23, 18, kur[0])
    c.rect(17, 12, 22, 17, ibu[6])
    c.hline(17, 22, 12, ibu[7])
    c.vline(17, 13, 16, red[3])     # red air intake mouths facing left!
    c.px(17, 14, red[4])
    # Four Upswept Rusted Zoomie Exhaust Headers angling back (x=17..26, y=24..29)
    for ex in (17, 19, 21, 23):
        c.line(ex, 24, ex + 2, 28, cha[5])
        c.px(ex + 2, 29, kur[0])

    # --- Open Tubular Roll-Cage Cockpit, Bucket Seat & Steering Wheel (x=26..46, y=8..28) ---
    # Far-side rear roll-cage hoop (drawn before seat for 3/4 interior depth)
    c.line(27, 19, 31, 9, kur[1])
    c.hline(31, 43, 9, stl[3])
    c.line(43, 9, 47, 19, kur[1])
    # Patched Brown-Leather Raider Bucket Seat & Steering Column inside cockpit (x=30..42, y=14..27)
    c.rect(35, 14, 40, 26, kur[0])
    c.rect(36, 15, 39, 25, cha[4])  # quilted leather backrest & seat cushion
    c.hline(36, 39, 15, cha[6])
    c.rect(32, 22, 36, 26, cha[3])  # seat pan
    # Steering wheel & column on left of cockpit (x=28..32, y=17..23)
    c.line(27, 23, 30, 19, stl[4])
    c.vline(30, 17, 21, kur[0])
    c.vline(31, 18, 20, red[3])

    # Foreground Welded Tubular Roll-Cage Roof & Side Bars (x=25..49, y=8..28)
    # 3/4 Roof Mesh Grid Plane (x=30..44, y=8..12) — unmistakable horizontal roof plane!
    c.rect(30, 8, 44, 12, kur[0])
    c.hline(31, 43, 9, ibu[6])   # far roof tube
    c.hline(31, 43, 11, cha[5])  # near rusted roof tube
    for rx in (33, 37, 41):
        c.vline(rx, 9, 11, stl[4])  # roof cross-bars
    # A-pillar (front slanted cage tube) & B/C-pillar (rear slanted cage struts)
    c.line(30, 11, 25, 27, kur[0])
    c.line(31, 11, 26, 27, ibu[5])
    c.line(43, 11, 45, 27, kur[0])
    c.line(44, 11, 46, 27, cha[5])
    c.line(44, 11, 55, 23, kur[0])
    c.line(44, 12, 54, 23, stl[4])
    # Roof-mounted twin amber fog lights at top-front of roll cage (x=29..32, y=6..9)
    c.rect(29, 6, 32, 8, kur[0])
    c.px(30, 7, cha[7])
    c.px(31, 7, yel[5])

    # --- Rear Strapped Red Fuel Drum & Harpoon/Antenna Mast (x=46..61, y=5..28) ---
    c.rect(47, 17, 57, 26, kur[0])
    c.rect(48, 18, 56, 20, red[4])  # 3/4 top of horizontal fuel tank
    c.rect(48, 21, 56, 25, red[2])
    c.vline(51, 18, 25, ibu[5])     # steel tie strap
    c.vline(54, 18, 25, ibu[5])
    # Tall whip antenna with tattered red raider pennant at back (x=57..61, y=3..22)
    c.vline(57, 3, 21, kur[0])
    c.vline(58, 4, 21, stl[4])
    c.rect(59, 4, 61, 7, red[3])
    c.px(60, 5, red[4])

    # --- Foreground Knobby Desert Off-Road Wheels + Red Steel JackChock (3/4 Deep Treads!) ---
    def draw_knobby_wheel(cx: float, cy: float, r_out: float, r_rim: float) -> None:
        # 3/4 Tire thickness offset 2px back-left + front tire face
        c.ellipse(cx - 1.2, cy - 0.6, r_out, r_out, kur[0])
        c.ellipse(cx, cy, r_out, r_out, kur[0])
        c.ellipse(cx, cy, r_out - 1.0, r_out - 1.0, asp[2])
        # Knobby tread lugs around upper-left circumference
        for ang_deg in range(0, 360, 45):
            rad = math.radians(ang_deg)
            tx = int(round(cx + (r_out - 1.2) * math.cos(rad)))
            ty = int(round(cy + (r_out - 1.2) * math.sin(rad)))
            c.px(tx, ty, asp[4] if ty < cy else kur[1])
        # Rusted steel beadlock wheel rim & hubcap
        c.ellipse(cx, cy, r_rim, r_rim, kur[0])
        c.ellipse(cx, cy, r_rim - 0.9, r_rim - 0.9, cha[4])
        c.px(int(cx), int(cy), ibu[6])
        c.px(int(cx) - 1, int(cy) - 1, cha[6])

    # Front steering wheel (cx=16, cy=36, r=6.5) & Oversized rear drive tire (cx=49, cy=34, r=8.2)
    draw_knobby_wheel(16.0, 36.0, 6.5, 3.4)
    draw_knobby_wheel(49.0, 34.5, 8.2, 4.2)

    # Yellow/red steel wheel chock wedged under front tire on garage floor (x=8..12, y=39..43)
    c.rect(8, 40, 12, 43, kur[0])
    c.hline(9, 11, 41, cha[6])
    c.hline(8, 11, 42, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-gar-wld — 32x48px (2x3, Class A)
# 산소 용접 카트 — Wheeled steel cart holding twin gas welding tanks and coiled hose.
# ---------------------------------------------------------------------------
def make_gar_wld() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    mid = R["midori"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 44.2, 12.5, 2.5, ink[0])

    # --- Tubular Push Handle & Steel L-Cart Frame (x=5..26, y=10..44) ---
    # Rear arched push-handle uprights rising behind tanks (x=7..22, y=11..38)
    c.vline(7, 13, 39, kur[0])
    c.vline(8, 13, 39, stl[3])
    c.vline(22, 13, 39, kur[0])
    c.hline(8, 21, 13, stl[4])
    c.hline(8, 21, 12, kur[0])

    # 3/4 Steel Base Tray Platform (x=6..25, y=38..43)
    c.rect(6, 38, 25, 43, kur[0])
    c.rect(7, 39, 24, 40, stl[4])  # 3/4 floor tray top lip
    c.rect(7, 41, 24, 42, cha[3])

    # --- Twin Pressurized Gas Welding Cylinders ---
    # 1) Left Tall Green Oxygen Cylinder (x=8..15, y=9..40)
    for y in range(13, 40):
        c.px(8, y, kur[0])
        c.px(15, y, kur[0])
        for x in range(9, 15):
            rel = (x - 9) / 5.0
            col = mid[5] if rel < 0.25 else (mid[4] if rel < 0.55 else mid[2])
            c.px(x, y, col)
    # 3/4 Domed Oxygen Shoulder (y=9..13)
    c.rect(9, 10, 14, 13, mid[4])
    c.hline(10, 13, 9, kur[0])
    c.hline(10, 13, 10, mid[6])  # top-left 3/4 dome highlight
    c.hline(9, 14, 15, wht[5])   # white O2 stencil collar band

    # 2) Right Squat Maroon-Red Acetylene Cylinder (x=15..23, y=13..40)
    for y in range(17, 40):
        c.px(15, y, kur[0])
        c.px(23, y, kur[0])
        for x in range(16, 23):
            rel = (x - 16) / 6.0
            col = red[3] if rel < 0.25 else (mpl[4] if rel < 0.55 else mpl[2])
            c.px(x, y, col)
    # 3/4 Domed Acetylene Shoulder (y=13..17)
    c.rect(16, 14, 22, 17, red[3])
    c.hline(17, 21, 13, kur[0])
    c.hline(17, 21, 14, red[4])
    c.hline(17, 21, 21, cha[6])  # yellow hazard warning sticker

    # --- Brass Twin Regulator Gauges & Valves at Top of Both Tanks (y=3..13) ---
    # Oxygen regulator & 2 round dial gauges (x=8..15, y=3..9)
    c.rect(10, 6, 13, 9, cha[5])
    c.rect(7, 3, 10, 6, kur[0])   # left pressure dial
    c.rect(8, 4, 9, 5, wht[6])
    c.px(9, 4, red[3])
    c.rect(12, 4, 15, 7, kur[0])  # right pressure dial
    c.rect(13, 5, 14, 6, wht[6])
    # Acetylene brass valve & pressure dial (x=17..22, y=8..13)
    c.rect(18, 10, 20, 13, cha[6])
    c.rect(19, 7, 22, 10, kur[0])
    c.rect(20, 8, 21, 9, wht[6])
    c.px(20, 8, red[3])

    # --- Steel Retaining Chain Across Mid-Tanks (x=8..23, y=25..26) ---
    for cx_c in range(8, 24):
        c.px(cx_c, 25, ibu[6] if cx_c % 2 == 0 else stl[2])
        c.px(cx_c, 26, kur[0])

    # --- Coiled Red & Green Twin Welding Hose + Brass Cutting Torch on Right Bracket (x=21..29, y=18..34) ---
    c.hline(22, 26, 20, stl[4])  # side hose hook
    # Looping red acetylene & teal-green oxygen hoses
    c.ellipse(25.5, 25.5, 3.6, 5.5, kur[0])
    c.ellipse(25.5, 25.5, 2.7, 4.5, red[3])
    c.ellipse(25.0, 25.5, 1.8, 3.4, tel[3])
    c.ellipse(25.5, 25.5, 0.9, 2.0, kur[0])  # hollow center of hose loop
    # Hose leads running up to regulators & brass welding torch wand hanging down
    c.line(14, 8, 24, 20, tel[3])
    c.line(20, 12, 25, 20, red[3])
    c.line(25, 30, 27, 35, cha[6])  # brass cutting torch tip!
    c.px(27, 36, ibu[7])

    # --- Left & Right Spoked Rubber Cart Wheels at Base (y=36..45) ---
    for wx in (3, 22):
        c.rect(wx, 36, wx + 4, 44, kur[0])
        c.rect(wx + 1, 37, wx + 3, 43, asp[2])
        c.vline(wx + 1, 38, 42, asp[4])
        c.rect(wx + 1, 39, wx + 2, 41, cha[5])  # rusted wheel hub

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-gar-hst — 48x48px (3x3, Class A)
# 엔진 호이스트 크레인 — Red rusted A-frame engine hoist with dangling chain and motor block.
# ---------------------------------------------------------------------------
def make_gar_hst() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow under V-legs and drip pan
    c.ellipse(24.0, 43.5, 20.5, 3.0, ink[0])

    # --- 1) 3/4 V-Splayed Rolling Steel Outrigger Base Legs & Casters (y=33..45) ---
    # Far-side recessed outrigger leg extending left-back (x=9..35, y=34..38)
    c.line(35, 35, 9, 36, kur[0])
    c.line(35, 36, 9, 37, red[2])
    c.rect(7, 36, 10, 39, kur[0])  # far caster wheel
    c.px(8, 37, ibu[5])

    # Oil Drip Pan on Shop Floor Beneath Suspended Motor Block (x=12..25, y=38..42)
    c.rect(12, 38, 25, 42, kur[0])
    c.rect(13, 39, 24, 41, kur[1])  # dark waste oil pool inside pan!
    c.hline(12, 25, 38, stl[4])
    c.px(16, 40, stl[3])            # oil reflection glint

    # Foreground outrigger leg extending forward-left (x=5..39, y=38..44)
    for step in range(33):
        lx = 6 + step
        ly = 42 - step // 11
        c.px(lx, ly - 1, kur[0])
        c.px(lx, ly, red[4] if step % 7 != 0 else cha[4])  # chipped red + rust
        c.px(lx, ly + 1, red[2])
        c.px(lx, ly + 2, kur[0])
    # Front-left & rear-right swivel caster wheels
    for cx_w, cy_w in ((5, 42), (38, 40)):
        c.rect(cx_w, cy_w, cx_w + 3, cy_w + 3, kur[0])
        c.rect(cx_w + 1, cy_w + 1, cx_w + 2, cy_w + 2, asp[3])
        c.px(cx_w + 1, cy_w, ibu[6])

    # --- 2) Rusted Red Upright Mast & Hydraulic Ram Cylinder (x=28..41, y=7..41) ---
    # Angled rear A-frame brace strut (x=35..42, y=15..40)
    c.line(35, 15, 41, 39, kur[0])
    c.line(36, 15, 42, 39, red[2])
    c.line(37, 16, 42, 38, cha[3])

    # Main vertical box-beam mast (x=33..37, y=7..40)
    c.rect(33, 7, 37, 40, kur[0])
    c.vline(34, 8, 39, red[3])
    c.vline(35, 8, 39, red[2])
    c.vline(36, 8, 39, cha[3])  # rusted back edge
    # Hydraulic bottle-ram jack & gleaming chrome piston rod pushing boom up! (x=27..33, y=10..29)
    c.line(33, 28, 29, 17, kur[0])
    c.line(32, 28, 28, 17, red[3])
    c.line(31, 28, 27, 17, red[4])
    # Gleaming chrome hydraulic piston shaft extending to upper boom (x=25..28, y=9..17)
    c.line(28, 16, 25, 9, ibu[7])
    c.line(29, 16, 26, 9, stl[3])
    # Pump jack handle sticking out right side
    c.line(33, 25, 41, 21, ibu[5])
    c.px(41, 21, red[4])

    # --- 3) Overhanging Telescoping Red Boom Arm (x=12..39, y=3..11) — Clear 3/4 Top Flange! ---
    for x in range(13, 39):
        yt = 4 + (x - 13) // 9
        c.px(x, yt - 1, kur[0])
        c.px(x, yt, red[4])       # 3/4 lit top plane of box boom!
        c.px(x, yt + 1, red[3] if (x % 6 != 0) else cha[4])
        c.px(x, yt + 2, red[1])
        c.px(x, yt + 3, kur[0])
    # Inner telescoping chrome/steel extension nose + `2T` yellow stencil plate (x=10..15, y=4..8)
    c.rect(10, 4, 14, 7, kur[0])
    c.hline(11, 13, 5, ibu[6])
    c.hline(11, 13, 6, stl[3])
    c.rect(20, 5, 24, 6, cha[6])  # yellow 2-TON capacity badge

    # --- 4) Dangling Steel Hoist Chain, Forged Hook & Suspended V8 Motor Block! (x=10..26, y=8..35) ---
    # Heavy link chain & yellow/red forged hook (x=17..19, y=8..20)
    for cy_c in range(8, 19):
        c.px(18, cy_c, ibu[6] if cy_c % 2 == 0 else stl[2])
        c.px(17, cy_c, kur[0])
        c.px(19, cy_c, kur[0])
    c.rect(17, 18, 19, 20, cha[6])  # forged hoist hook

    # Suspended Greasy Cast-Iron V8 Engine Block in 3/4 Perspective (x=10..26, y=20..34)
    c.rect(11, 20, 25, 33, kur[0])
    # 3/4 Angled Twin Cylinder Heads & Valve Covers at Top (y=21..25)
    c.rect(12, 21, 24, 23, ibu[5])  # upper-back valve cover
    c.hline(13, 23, 21, ibu[7])
    c.rect(14, 24, 24, 26, red[2])  # foreground red-painted valve cover
    c.hline(14, 23, 24, red[3])
    # Cast-iron block & ribbed oil sump pan at bottom (y=27..33)
    c.rect(13, 27, 23, 32, stl[2])
    c.rect(15, 31, 22, 34, kur[0])
    c.hline(16, 21, 32, stl[1])
    # Rusted exhaust manifold stubs + front serpentine belt pulleys on left face (x=10..14, y=23..31)
    for mx in (15, 18, 21):
        c.rect(mx, 27, mx + 1, 28, cha[4])  # rusted exhaust ports
    # Front crankshaft & water-pump pulleys + fan belt (x=10..13, y=23..31)
    c.rect(10, 23, 13, 31, kur[0])
    c.rect(11, 24, 12, 25, ibu[6])  # upper pulley
    c.rect(11, 28, 12, 30, ibu[5])  # lower crank pulley
    c.vline(11, 26, 27, asp[2])     # rubber V-belt
    # Single dark oil drop mid-drip into floor pan!
    c.px(18, 36, kur[0])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-gar-tir — 48x32px (3x2, Class C)
# 폐타이어 방벽 더미 — Stacked worn rubber tires lashed together with rusty wire.
# ---------------------------------------------------------------------------
def make_gar_tir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    sol = R["soil"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 21.5, 2.6, ink[0])

    def draw_flat_tire(cx: float, y_top: int, rx: float, dusty: bool = False) -> None:
        """Draw one horizontal 3/4 tire with knobby tread front band + elliptical top sidewall & dark well."""
        # Outer rubber casing body (thickness = 6px)
        for dy in range(6):
            c.ellipse(cx, y_top + 3.0 + dy * 0.55, rx, 3.2, kur[0])
        for dy in range(1, 5):
            c.ellipse(cx, y_top + 2.8 + dy * 0.5, rx - 1.0, 2.4, asp[2] if not dusty else sol[2])
        # Knobby vertical tread lugs across the visible front tire belly
        y_mid = y_top + 5
        for tx in range(int(cx - rx + 2), int(cx + rx - 1), 2):
            c.vline(tx, y_mid - 1, y_mid + 1, asp[3] if tx < cx + 2 else asp[1])
            c.vline(tx + 1, y_mid - 1, y_mid + 1, kur[1])
        # 3/4 Elliptical Top Sidewall Plane
        c.ellipse(cx, y_top + 2.8, rx - 0.8, 2.7, asp[3])
        c.ellipse(cx - 0.8, y_top + 2.5, rx - 2.0, 1.9, asp[4] if not dusty else sol[3])
        # Hollow dark inner bead & tire cavity well!
        c.ellipse(cx, y_top + 2.8, rx * 0.50, 1.4, kur[0])
        c.hline(int(cx - rx * 0.35), int(cx + rx * 0.35), y_top + 2, kur[1])

    # --- Rebar Anchor Stake Driven Behind Center Stack (x=21..22, y=2..10) ---
    c.vline(21, 2, 10, kur[0])
    c.vline(22, 2, 10, cha[5])

    # --- 1) Right Column: 3 Stacked Heavy Truck Tires (cx=35.0, rx=8.2, y=9..28) ---
    draw_flat_tire(35.0, 20, 8.2, dusty=True)
    draw_flat_tire(34.5, 15, 8.0, dusty=False)
    draw_flat_tire(35.0, 10, 8.0, dusty=False)

    # --- 2) Center-Left Tall Column: 4 Stacked Off-Road Tires (cx=20.5, rx=8.5, y=3..28) ---
    draw_flat_tire(20.5, 20, 8.5, dusty=True)
    draw_flat_tire(20.0, 15, 8.5, dusty=False)
    draw_flat_tire(21.0, 10, 8.3, dusty=False)
    draw_flat_tire(20.5, 5, 8.2, dusty=False)

    # --- 3) Foreground Angled Tire Propped Against Left Side (cx=9.5, cy=21.0) ---
    c.ellipse(9.5, 21.0, 6.2, 7.2, kur[0])
    c.ellipse(9.5, 21.0, 5.2, 6.2, asp[2])
    c.ellipse(8.8, 20.4, 4.2, 5.0, asp[4])
    # Rusted steel wheel rim still mounted inside leaning tire!
    c.ellipse(9.5, 21.0, 2.8, 3.4, kur[0])
    c.ellipse(9.5, 21.0, 2.0, 2.5, cha[4])
    c.px(9, 20, ibu[5])
    # Tread notches around leaning tire edge
    for ty in range(16, 27, 2):
        c.px(4, ty, asp[4])
        c.px(14, ty, kur[1])

    # --- Rusty Bailing Wire & Twisted Barbed Strands Lashing the Tire Stacks Together! ---
    # Diagonal & horizontal rust-orange wire lashes binding center & right columns
    c.line(13, 13, 28, 17, cha[5])
    c.line(27, 13, 42, 18, cha[4])
    c.line(14, 21, 41, 22, cha[5])
    c.line(12, 18, 21, 24, ibu[5])  # galvanized steel wire twist
    # Wire twist knots glinting on front
    c.px(27, 16, cha[7])
    c.px(28, 22, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-gar-lft — 64x48px (4x3, Class A)
# 유압 차량 리프트 프레임 — Heavy two-post weathered hydraulic car lift with greasy floor rails.
# ---------------------------------------------------------------------------
def make_gar_lft() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]

    # Ground contact shadow under baseplates and cross-channel
    c.rect(4, 42, 59, 45, ink[0])

    # --- Floor Anchor Baseplates & Greasy Cable Cross-Channel (y=39..44, x=4..59) ---
    # Center floor cable speed-bump channel (x=14..49, y=40..43)
    c.rect(14, 40, 49, 43, kur[0])
    c.hline(15, 48, 41, stl[3])
    c.hline(15, 48, 42, kur[1])  # dark grease streak along floor plate
    # Heavy bolted steel post baseplates (left x=4..16, right x=47..59, y=38..44)
    for bx0 in (4, 47):
        c.rect(bx0, 38, bx0 + 12, 44, kur[0])
        c.rect(bx0 + 1, 39, bx0 + 11, 41, stl[3])  # 3/4 top baseplate
        c.hline(bx0 + 1, bx0 + 11, 42, cha[3])
        for bolt_x in (bx0 + 2, bx0 + 10):
            c.px(bolt_x, 40, ibu[6])
            c.px(bolt_x, 43, ibu[5])

    # --- Overhead Synchronizer Crossbeam (x=9..54, y=4..8) — Clear 3/4 Top Flange! ---
    c.rect(9, 4, 54, 8, kur[0])
    c.hline(10, 53, 5, til[5])  # 3/4 top surface of overhead steel beam
    c.hline(10, 53, 6, til[3])
    c.hline(10, 53, 7, cha[3])  # rusted bottom lip

    # --- Left & Right Heavy Hydraulic Two-Post Columns (Left x=6..14, Right x=49..57, y=3..41) ---
    for px0 in (6, 49):
        c.rect(px0, 3, px0 + 8, 41, kur[0])
        # 3/4 Top Pulley Cap Plate on Each Post (y=3..6)
        c.rect(px0 + 1, 4, px0 + 7, 5, ibu[6])
        c.hline(px0 + 1, px0 + 7, 6, kur[0])
        # Weathered Blue-Steel H-Beam Column with Internal Chrome Hydraulic Piston Track!
        c.rect(px0 + 1, 7, px0 + 7, 40, til[2])
        c.vline(px0 + 1, 7, 40, til[4])
        c.vline(px0 + 2, 7, 40, til[3])
        # Recessed center hydraulic cylinder channel + gleaming chrome piston rod
        c.rect(px0 + 3, 8, px0 + 5, 39, kur[1])
        c.vline(px0 + 4, 10, 30, ibu[6])
        # Weathered rust patches on columns
        c.rect(px0 + 1, 14, px0 + 2, 18, cha[3])
        c.rect(px0 + 6, 30, px0 + 7, 36, cha[3])

    # Hydraulic Motor & Control Lever Box Mounted on Right Column (x=56..61, y=17..28)
    c.rect(56, 17, 61, 28, kur[0])
    c.rect(57, 18, 60, 19, stl[4])  # 3/4 top lid
    c.rect(57, 20, 60, 27, stl[2])
    c.px(58, 21, grn[4])            # power light
    c.px(58, 23, red[4])            # emergency stop button
    c.hline(59, 62, 25, red[3])     # hydraulic release lever

    # --- Mid-Raised 3/4 Greasy Drive-On Lift Rails & Carriage Yokes (y=23..35, x=8..55) ---
    # Sliding carriage collars gripping left & right posts (y=24..31)
    for cx0 in (6, 49):
        c.rect(cx0 - 1, 24, cx0 + 9, 31, kur[0])
        c.rect(cx0, 25, cx0 + 8, 26, cha[6])  # yellow/amber safety carriage top
        c.rect(cx0, 27, cx0 + 8, 30, cha[4])

    # Far-Side (Rear) Greasy Drive-On Steel Ramp Rail (3/4 background track: x=15..48, y=23..27)
    c.rect(14, 23, 49, 27, kur[0])
    c.rect(15, 24, 48, 25, stl[4])  # 3/4 horizontal track bed
    c.hline(15, 48, 26, stl[2])
    # Dark grease tire tracks on rear rail + flared approach ramps at ends
    c.hline(20, 29, 24, kur[2])
    c.hline(35, 44, 24, kur[2])

    # Cross-connecting steel lift bridge beams between front and rear rails (x=18..21, x=42..45)
    for bx in (18, 42):
        c.rect(bx, 26, bx + 3, 31, kur[0])
        c.vline(bx + 1, 27, 30, stl[3])
        c.vline(bx + 2, 27, 30, cha[3])

    # Near-Side (Foreground) Greasy Drive-On Steel Ramp Rail (x=13..50, y=29..35)
    c.rect(13, 29, 50, 35, kur[0])
    # 3/4 Diamond-Tread Top Runway Plane (y=30..32, x=14..49)
    c.rect(14, 30, 49, 32, stl[4])
    c.hline(14, 49, 30, ibu[6])
    for tx in range(16, 48, 3):
        c.px(tx, 31, ibu[5])
    # Heavy dark oil & tire-grease smears down the runway!
    c.rect(19, 30, 27, 32, kur[2])
    c.rect(36, 31, 44, 32, kur[1])
    # Front vertical rail apron with black/amber hazard stripes & rubber jacking pads (y=33..34)
    for hx in range(14, 50):
        c.px(hx, 33, cha[6] if (hx // 2) % 2 == 0 else kur[1])
        c.px(hx, 34, cha[4] if (hx // 2) % 2 == 0 else kur[0])
    # Hinged angled yellow wheel-stop flaps at left & right rail tips (x=11..13, x=50..52)
    c.rect(11, 31, 13, 35, kur[0])
    c.vline(12, 32, 34, cha[6])
    c.rect(50, 31, 52, 35, kur[0])
    c.vline(51, 32, 34, cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-gar-bat — 48x32px (3x2, Class B)
# 자동차 배터리 충전 랙 — Metal rack wiring six salvaged car batteries with jumper cables.
# ---------------------------------------------------------------------------
def make_gar_bat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(23.5, 29.0, 21.0, 2.3, ink[0])

    # --- Two-Tier Welded Angle-Iron Battery Rack Frame (x=3..44, y=6..29) ---
    # Recessed back posts (x=6, x=41)
    c.vline(6, 6, 26, kur[1])
    c.vline(41, 6, 26, kur[1])

    def draw_car_battery(bx: int, by: int, brand_col: RGBA) -> None:
        """Draw a 9x7 3/4 salvaged car battery with + red / - blue posts & cell caps."""
        c.rect(bx, by, bx + 8, by + 6, kur[0])
        # 3/4 Battery Top Lid (y=by+1..by+2)
        c.rect(bx + 1, by + 1, bx + 7, by + 2, kur[2])
        c.px(bx + 2, by + 1, red[4])  # + red terminal post
        c.px(bx + 6, by + 1, blu[4])  # - blue terminal post
        c.px(bx + 4, by + 2, yel[4])  # yellow acid filler cap
        # Front battery case + brand sticker (y=by+3..by+5)
        c.rect(bx + 1, by + 3, bx + 7, by + 5, kur[1])
        c.hline(bx + 2, bx + 6, by + 4, brand_col)
        c.px(bx + 3, by + 4, wht[5])

    # --- Lower Rack Shelf (y=24..27) + 3 Salvaged Car Batteries (y=18..25) ---
    c.rect(4, 24, 43, 27, kur[0])
    c.hline(5, 42, 25, stl[4])
    c.hline(5, 42, 26, cha[3])
    draw_car_battery(6, 18, red[3])
    draw_car_battery(16, 18, blu[3])
    draw_car_battery(26, 18, cha[5])
    # Heavy acid-spill tray / spare cable coil on lower-right corner (x=36..41, y=20..25)
    c.rect(36, 20, 41, 25, kur[0])
    c.rect(37, 21, 40, 24, mid[3])
    c.px(38, 22, yel[4])

    # --- Upper Rack Shelf (y=13..16) + 3 Salvaged Batteries & Charger Unit (y=5..14) ---
    c.rect(4, 13, 43, 16, kur[0])
    c.hline(5, 42, 14, ibu[5])
    c.hline(5, 42, 15, stl[2])
    draw_car_battery(6, 7, blu[4])
    draw_car_battery(16, 7, red[3])
    draw_car_battery(26, 7, mid[4])

    # Analog Bench Trickle-Charger Unit on Upper-Right (x=35..42, y=5..14)
    c.rect(35, 5, 42, 14, kur[0])
    c.rect(36, 6, 41, 7, cha[5])    # 3/4 rusted red-orange top lid
    c.rect(36, 8, 41, 13, cha[3])
    c.rect(37, 9, 40, 10, wht[6])   # white ammeter dial
    c.px(38, 9, red[3])
    c.px(37, 12, grn[4])            # glowing green charging LED!
    c.px(40, 12, ibu[6])

    # --- Foreground Angle-Iron Corner Uprights (x=4..5 & x=42..43, y=7..29) ---
    for lx in (4, 42):
        c.rect(lx, 7, lx + 1, 29, kur[0])
        c.vline(lx + 1 if lx == 4 else lx, 8, 28, ibu[5] if lx == 4 else cha[4])

    # --- Daisy-Chained Red & Copper/Black Jumper Cables Wiring All 6 Batteries! ---
    # Upper-tier jumper bridges + charger main leads
    c.line(12, 8, 18, 8, red[4])
    c.line(22, 8, 28, 8, red[3])
    c.line(37, 12, 28, 8, red[4])   # red charger lead
    c.line(39, 13, 32, 8, kur[3])   # negative charger lead
    # Vertical cascading jumper cable linking upper bank down to lower bank!
    c.line(8, 8, 5, 14, kur[3])
    c.line(5, 14, 8, 19, red[3])
    # Lower-tier jumper bridges looping slightly forward
    c.line(12, 19, 15, 21, cha[6])
    c.line(15, 21, 18, 19, cha[6])
    c.line(22, 19, 25, 21, red[4])
    c.line(25, 21, 28, 19, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-gar-oil — 48x32px (3x2, Class B)
# 연료 드럼통 거치대 — Tilted fuel drums on a steel cradle with hand crank siphon pump.
# ---------------------------------------------------------------------------
def make_gar_oil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    mid = R["midori"]
    yel = R["yellow"]

    # Ground contact shadow under cradle and jerrycan
    c.ellipse(23.5, 28.8, 21.0, 2.4, ink[0])

    # --- 1) Rear/Upper-Right Horizontal Olive-Drab Diesel Drum on Cradle (x=17..39, y=6..20) ---
    c.rect(19, 6, 37, 19, kur[0])
    for y in range(7, 19):
        rel = (y - 7) / 11.0
        col = mid[4] if rel < 0.30 else (mid[3] if rel < 0.65 else mid[1])
        c.hline(20, 36, y, col)
    # 3/4 Elliptical Left Head of Rear Drum (cx=19.5, cy=12.5, rx=2.6, ry=6.0)
    c.ellipse(19.5, 12.5, 2.7, 6.2, kur[0])
    c.ellipse(19.5, 12.5, 1.8, 5.2, mid[3])
    # Rolling ribs on rear drum
    c.vline(25, 7, 18, ibu[4])
    c.vline(31, 7, 18, cha[4])

    # --- 2) Welded Steel X-Frame Cradle Stand (x=5..36, y=18..29) ---
    # Rear cross-rails
    c.hline(8, 34, 25, kur[0])
    c.hline(9, 33, 24, stl[3])
    # Foreground left & right X-cradle legs (x=7..14 & x=24..31, y=20..29)
    for lx0 in (7, 24):
        c.line(lx0, 20, lx0 + 6, 28, kur[0])
        c.line(lx0 + 1, 20, lx0 + 7, 28, stl[4])
        c.line(lx0 + 6, 20, lx0, 28, kur[0])
        c.line(lx0 + 6, 21, lx0 + 1, 28, cha[4])

    # --- 3) Foreground Slightly-Tilted Red & Hazard-Yellow Fuel Drum (x=5..31, y=9..24) ---
    # Tilted 1px downward toward right spigot/pump for gravity feed!
    for x in range(8, 31):
        drop = (x - 8) // 11  # 0..2px tilt
        yt = 9 + drop
        yb = 22 + drop
        c.px(x, yt, kur[0])
        c.px(x, yb, kur[0])
        is_stripe = 16 <= x <= 21  # central yellow flammable band
        for y in range(yt + 1, yb):
            rel = (y - (yt + 1)) / 11.0
            if is_stripe:
                col = cha[7] if rel < 0.25 else (cha[6] if rel < 0.6 else cha[4])
            else:
                col = red[4] if rel < 0.22 else (red[3] if rel < 0.55 else (red[2] if rel < 0.8 else cha[2]))
            c.px(x, y, col)
        # Vertical drum rolling hoops at x=14 and x=23
        if x in (14, 23):
            c.vline(x, yt + 1, yb - 1, ibu[5] if x == 14 else cha[4])
            c.px(x, yt + 2, ibu[7])

    # Right curved end of foreground drum
    c.vline(31, 12, 23, kur[0])
    # 3/4 Elliptical Left Drum Head with Bung Plugs (cx=8.0, cy=15.5, rx=3.2, ry=6.5)
    c.ellipse(8.0, 15.5, 3.3, 6.6, kur[0])
    c.ellipse(8.0, 15.5, 2.3, 5.6, red[3])
    c.ellipse(7.6, 14.8, 1.4, 3.8, red[4])
    c.px(8, 13, ibu[6])  # upper bung cap
    c.px(8, 18, cha[5])  # lower tap plug

    # --- 4) Rotary Hand-Crank Siphon Pump, Hose & Red Jerrycan (x=24..44, y=2..29) ---
    # Standpipe rising out of right top bung of drum (x=27..29, y=4..12)
    c.rect(27, 4, 29, 12, kur[0])
    c.vline(28, 5, 11, ibu[6])
    # Cast-iron rotary vane pump housing + hand crank arm (x=24..31, y=2..8)
    c.ellipse(27.5, 5.5, 3.2, 3.0, kur[0])
    c.ellipse(27.5, 5.5, 2.2, 2.0, stl[4])
    c.px(27, 5, ibu[7])
    # Crank arm + red wooden grip knob on left of rotor
    c.line(27, 5, 23, 3, ibu[6])
    c.rect(21, 2, 23, 4, red[4])

    # Curved gooseneck spout & flexible black siphon hose feeding into jerrycan (x=29..40, y=4..21)
    c.hline(29, 34, 4, ibu[5])
    c.hline(29, 34, 5, kur[0])
    c.line(34, 5, 38, 14, kur[1])
    c.line(35, 5, 39, 14, stl[2])
    c.vline(38, 14, 19, kur[1])

    # Salvaged Steel Fuel Jerrycan Sitting on Right Floor Receiving Siphoned Gas! (x=35..43, y=18..28)
    c.rect(35, 18, 43, 28, kur[0])
    c.rect(36, 19, 42, 20, red[4])  # 3/4 jerrycan top handle & cap
    c.px(38, 19, cha[6])
    c.rect(36, 21, 42, 27, red[2])
    # Classic X-stamped stiffening rib on side of jerrycan
    c.line(37, 22, 41, 26, red[3])
    c.line(41, 22, 37, 26, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-gar-peg — 48x48px (3x3, Class A)
# 공구 걸이 타공판 — Rusty pegboard wall rack holding wrenches, crowbar, and saw.
# ---------------------------------------------------------------------------
def make_gar_peg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]

    # Ground contact shadow under freestanding 3/4 A-frame shop pegboard stand
    c.ellipse(23.5, 44.2, 20.5, 2.6, ink[0])

    # --- 1) 3/4 Gusseted Steel Skid Feet at Base (x=4..43, y=38..45) ---
    for fx in (4, 37):
        c.rect(fx, 40, fx + 6, 44, kur[0])
        c.rect(fx + 1, 41, fx + 5, 42, stl[4])  # 3/4 horizontal foot top
        c.hline(fx + 1, fx + 5, 43, cha[3])
    # Upright steel frame legs (x=5..7, x=40..42, y=6..43)
    for lx in (5, 40):
        c.rect(lx, 6, lx + 2, 43, kur[0])
        c.vline(lx + 1, 7, 42, ibu[5] if lx < 24 else cha[4])

    # --- 2) Overhanging 3/4 Top Canopy Shelf + Aerosol Cans & Mini Toolbox (x=4..43, y=2..10) ---
    c.rect(4, 5, 43, 10, kur[0])
    c.rect(5, 6, 42, 8, stl[4])     # unmistakable 3/4 top shelf surface!
    c.hline(5, 42, 6, ibu[6])
    c.hline(5, 42, 9, cha[4])       # rusted front shelf lip
    # Red mechanic hip-roof mini toolbox on top-left of shelf (x=9..19, y=2..7)
    c.rect(9, 2, 19, 7, kur[0])
    c.rect(10, 3, 18, 4, red[4])
    c.rect(10, 5, 18, 6, red[2])
    c.px(14, 5, ibu[6])  # chrome latch
    # WD-40 / solvent spray cans on top-right of shelf (x=31..38, y=2..7)
    c.rect(31, 2, 34, 7, kur[0])
    c.rect(32, 3, 33, 6, R["blue"][3])
    c.px(32, 2, red[4])
    c.px(32, 4, yel[5])
    c.rect(35, 3, 38, 7, kur[0])
    c.rect(36, 4, 37, 6, cha[5])

    # --- 3) Perforated Rusted Steel Pegboard Backing Panel (x=7..40, y=10..33) ---
    c.rect(7, 10, 40, 33, kur[0])
    for y in range(11, 33):
        for x in range(8, 40):
            # Rusted pegboard sheet with 2px peg hole grid
            is_rust = ((x * 5 + y * 3) % 17) < 6
            if (x % 2 == 0) and (y % 2 == 0):
                col = kur[1]  # pegboard hole
            else:
                col = cha[3] if is_rust else stl[2]
            c.px(x, y, col)

    # --- Crisp Recognizable Mechanic Tools Hanging on Pegboard! ---
    # A) Graduated Set of 3 Chrome Open-End Wrenches on Left (x=10..18, y=13..28)
    for idx, (wx, wy1) in enumerate(((10, 27), (13, 25), (16, 23))):
        # C-shaped open wrench jaws at top (y=13..15)
        c.px(wx, 13, ibu[7])
        c.px(wx + 1, 14, ibu[6])
        c.px(wx - 1, 14, ibu[6])
        # Gleaming vertical chrome shaft + ring end at bottom
        c.vline(wx, 15, wy1, ibu[6] if idx == 0 else ibu[5])
        c.vline(wx + 1, 15, wy1, kur[0])
        c.px(wx, wy1 + 1, ibu[7])

    # B) Iconic Red Gooseneck Steel Crowbar Hanging Vertically/Diagonally in Center (x=20..25, y=12..30)
    # Curved hooked prying claw at top (x=20..24, y=12..15)
    c.hline(21, 23, 12, red[4])
    c.px(20, 13, ibu[7])  # polished steel claw tip
    c.px(20, 14, ibu[6])
    c.vline(23, 13, 29, red[3])
    c.vline(24, 13, 29, kur[0])
    c.px(23, 15, red[4])
    c.px(22, 30, ibu[6])  # angled chisel foot at bottom

    # C) Carpenter / Scrap Handsaw on Right (x=28..38, y=13..29)
    # Wooden D-grip saw handle at top (x=30..35, y=13..16)
    c.rect(30, 13, 35, 16, dwd[0])
    c.frame(31, 14, 34, 15, cha[5])
    c.px(32, 14, cha[7])
    # Tapered steel saw blade with serrated teeth on left edge (y=17..29)
    for sy in range(17, 30):
        bw = 3 if sy < 23 else 2
        c.hline(31, 31 + bw, sy, ibu[6] if sy < 24 else ibu[5])
        if sy % 2 == 1:
            c.px(30, sy, ibu[7])  # saw tooth glint!
        c.px(32 + bw, sy, kur[0])

    # D) Claw Hammer Hanging Next to Saw (x=36..39, y=15..25)
    c.hline(35, 39, 15, ibu[6])  # hammer head + claw
    c.hline(35, 39, 16, kur[0])
    c.vline(37, 17, 24, cha[5])  # hickory handle

    # --- 4) Projecting 3/4 Lower Parts Tray & Drawer Bin (x=5..42, y=32..41) ---
    c.rect(5, 32, 42, 41, kur[0])
    # 3/4 Horizontal Open Work Tray Top Plane (y=33..36, x=6..41) — anchors 3/4 form!
    c.rect(6, 33, 41, 36, wod[3])
    c.hline(6, 41, 33, flw[4])
    # Loose bolts, red rag & coil of wire resting in tray
    c.rect(9, 34, 13, 35, red[3])
    c.px(20, 34, ibu[6])
    c.px(22, 35, ibu[6])
    c.rect(31, 34, 36, 35, cha[5])
    # Front Steel Drawer/Bin Apron (y=37..40, x=6..41)
    c.rect(6, 37, 41, 40, stl[2])
    c.hline(6, 41, 37, ibu[5])
    c.hline(14, 19, 39, cha[6])  # left drawer pull
    c.hline(28, 33, 39, cha[6])  # right drawer pull

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-gar-cmp — 32x32px (2x2, Class C)
# 에어 컴프레서 탱크 — Cylindrical red air compressor unit with gauge and coiled air hose.
# ---------------------------------------------------------------------------
def make_gar_cmp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 13.5, 2.4, ink[0])

    # --- Tubular Pull Handle on Left & Front Steel Support Foot on Right ---
    c.line(7, 17, 3, 11, kur[0])
    c.line(8, 17, 4, 11, stl[4])
    c.hline(2, 4, 11, red[3])  # rubber handle grip
    # Front welded steel U-leg on right (x=22..25, y=24..29)
    c.rect(22, 24, 25, 29, kur[0])
    c.vline(23, 25, 28, stl[4])
    c.hline(22, 25, 28, asp[2])  # rubber vibration pad

    # --- Horizontal Cylindrical Red Air Receiver Tank (x=5..27, y=15..25) ---
    for x in range(7, 26):
        c.px(x, 15, kur[0])
        c.px(x, 25, kur[0])
        for y in range(16, 25):
            rel = (y - 16) / 8.0
            is_rust = (x in (18, 19, 20) and y >= 21)
            if is_rust:
                col = cha[3]
            elif rel < 0.25:
                col = red[4]  # crisp 3/4 top cylinder highlight!
            elif rel < 0.60:
                col = red[3]
            elif rel < 0.85:
                col = red[2]
            else:
                col = red[1]
            c.px(x, y, col)
    # 3/4 Left Domed Tank End Cap (cx=7.0, cy=20.0, rx=2.6, ry=4.8) & Right Dome Cap
    c.ellipse(7.0, 20.0, 2.7, 5.0, kur[0])
    c.ellipse(7.0, 20.0, 1.8, 4.0, red[3])
    c.vline(6, 18, 21, red[4])
    c.ellipse(25.5, 20.0, 2.2, 4.8, kur[0])
    c.vline(26, 17, 23, red[1])
    # Welded saddle plate & yellow warning decal on tank belly
    c.rect(13, 19, 17, 21, cha[6])
    c.px(14, 20, kur[1])

    # --- Top Cast-Iron Finned Compressor Head, Belt Guard & Pressure Gauge (y=4..16) ---
    # Rear dark wire-mesh flywheel belt guard (x=8..15, y=7..15)
    c.rect(8, 7, 15, 15, kur[0])
    c.rect(9, 8, 14, 14, stl[2])
    c.hline(9, 14, 8, stl[4])  # 3/4 top rim of belt cage
    for gx in (10, 12):
        c.vline(gx, 9, 13, kur[1])

    # Finned cast-iron cylinder head & electric motor block (x=15..23, y=5..15)
    c.rect(15, 5, 22, 15, kur[0])
    c.hline(16, 21, 6, ibu[6])  # 3/4 top cooling fin plane!
    for fy in (8, 10, 12, 14):
        c.hline(16, 21, fy, stl[4])
        c.hline(16, 21, fy + 1 if fy < 14 else 14, kur[1])
    # Copper high-pressure discharge tube curving down into red tank (x=13..16, y=12..17)
    c.line(15, 11, 13, 16, cha[6])

    # Round White Analog Pressure Gauge + Red Regulator Knob (x=22..27, y=7..13)
    c.rect(22, 7, 26, 11, kur[0])
    c.rect(23, 8, 25, 10, wht[6])
    c.px(24, 9, red[3])  # gauge needle
    c.rect(23, 12, 24, 15, cha[5])  # brass manifold stem
    c.px(25, 12, red[4])            # red regulator dial

    # --- Coiled Orange Air Hose Hanging on Front-Right Hook (x=23..30, y=15..25) ---
    c.ellipse(26.8, 20.0, 3.0, 4.4, kur[0])
    c.ellipse(26.8, 20.0, 2.1, 3.4, aka[5])
    c.px(25, 18, cha[7])
    c.ellipse(26.8, 20.0, 0.9, 1.8, red[2])
    c.px(28, 24, ibu[6])  # brass quick-coupler air chuck!

    # --- Rear Rubber Transport Wheel in Foreground Left (cx=10.0, cy=25.5, r=3.8) ---
    c.ellipse(10.0, 25.5, 3.8, 3.8, kur[0])
    c.ellipse(10.0, 25.5, 2.8, 2.8, asp[2])
    c.px(9, 24, asp[4])
    c.rect(9, 25, 10, 26, ibu[5])  # steel axle hub

    return c


# ---------------------------------------------------------------------------
# 10. wl-w01-gar-pdl — 48x32px (3x2, Class D, decal=True)
# 폐오일 얼룩 바닥 — Flat dark grease and motor oil puddle decal on concrete.
# ---------------------------------------------------------------------------
def make_gar_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    gls = R["glass"]
    rft = R["rooftile"]
    cha = R["cha"]
    sol = R["soil"]

    # Multi-lobed organic puddle field function (strictly flat decal, zero 3D box!)
    lobes = [
        (22.0, 15.5, 13.5, 7.8, 1.0),
        (13.0, 18.0, 8.5, 5.2, 0.85),
        (32.5, 17.5, 9.0, 5.5, 0.90),
        (27.0, 11.0, 7.5, 4.2, 0.75),
        (16.5, 11.5, 6.2, 3.6, 0.70),
    ]

    for y in range(2, 30):
        for x in range(2, 46):
            val = 0.0
            for cx, cy, rx, ry, wgt in lobes:
                d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d2 < 1.35:
                    val += wgt * max(0.0, 1.25 - d2)
            # Subtle deterministic grit perturbation on outer concrete-stain fringe
            grit = ((x * 13 + y * 19) % 11) * 0.025
            v = val - grit
            if v >= 0.85:
                # Deep viscous dark waste motor-oil core (strictly non-black #0e141e / #101722)
                c.px(x, y, kur[0] if ((x + y) % 5 != 0) else ink[0])
            elif v >= 0.52:
                # Mid grease pool
                c.px(x, y, asp[0] if (x + y) % 2 == 0 else kur[1])
            elif v >= 0.30:
                # Oil-soaked concrete damp halo ring
                c.px(x, y, asp[2] if (x * 3 + y) % 3 != 0 else sol[1])
            elif v >= 0.22 and ((x + y) % 2 == 0):
                c.px(x, y, asp[3])

    # Satellite oil splatter droplets around main puddle
    for sx, sy, sr in ((6, 13, 1), (8, 24, 2), (39, 11, 2), (42, 22, 1), (25, 25, 1)):
        if sr == 1:
            c.px(sx, sy, kur[1])
            c.px(sx + 1, sy, asp[2])
        else:
            c.rect(sx, sy, sx + 2, sy + 1, asp[1])
            c.px(sx + 1, sy, kur[0])

    # Subtle Iridescent Petroleum Rainbow Slick & Wet Top-Left Meniscus Highlight Inside Oil Pool!
    # Cold cyan-blue (`glass[2..4]`), muted magenta (`rooftile[2]`), and warm amber (`cha[2]`) oil-film sheen
    slick_bands = [
        ((15, 12), (21, 10), gls[2]),
        ((16, 13), (22, 11), gls[3]),
        ((18, 14), (25, 12), rft[2]),
        ((20, 15), (27, 13), cha[2]),
        ((28, 16), (34, 15), gls[2]),
        ((11, 17), (15, 16), stl[3]),
    ]
    for (x0, y0), (x1, y1), scol in slick_bands:
        c.line(x0, y0, x1, y1, scol)
    # Crisp 1px wet specular catchlights on upper-left meniscus curve
    c.px(17, 11, gls[5])
    c.px(18, 11, stl[5])
    c.px(29, 15, stl[4])

    # Faint Greasy Tire-Tread Track Marks Rolling Diagonally Out of Lower-Left Edge! (x=3..14, y=20..28)
    for step in range(5):
        tx = 4 + step * 2
        ty = 26 - step
        c.px(tx, ty, asp[2])
        c.px(tx + 1, ty + 1, sol[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-gar-bug", 4, 3, "Class A", make_gar_bug),
    ("wl-w01-gar-wld", 2, 3, "Class A", make_gar_wld),
    ("wl-w01-gar-hst", 3, 3, "Class A", make_gar_hst),
    ("wl-w01-gar-tir", 3, 2, "Class C", make_gar_tir),
    ("wl-w01-gar-lft", 4, 3, "Class A", make_gar_lft),
    ("wl-w01-gar-bat", 3, 2, "Class B", make_gar_bat),
    ("wl-w01-gar-oil", 3, 2, "Class B", make_gar_oil),
    ("wl-w01-gar-peg", 3, 3, "Class A", make_gar_peg),
    ("wl-w01-gar-cmp", 2, 2, "Class C", make_gar_cmp),
    ("wl-w01-gar-pdl", 3, 2, "Class D (decal)", make_gar_pdl),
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
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b03 Scrapyard & Mad-Max Garage Props (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(65, 72, 82, 255),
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

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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
