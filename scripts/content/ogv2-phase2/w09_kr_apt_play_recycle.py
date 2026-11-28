#!/usr/bin/env python3
"""OGv2 Phase-2 Worker P2-09: Korean Apartment Playground, Recycling & Site Props (Pure 1-Pass).

Generates 6 1x 3/4 top-down pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-prop-kr-play-jungle-slide.png  (48x48, 3x3) - Korean apartment combined playground tower & slide
  2. mc-prop-kr-play-seesaw.png        (32x32, 2x2) - Korean playground red/blue seesaw & yellow spring rider
  3. mc-prop-kr-play-gym-equipment.png (32x32, 2x2) - Neighborhood outdoor fitness sky-walker & waist-twister
  4. mc-prop-kr-recycle-shed.png       (48x32, 3x2) - Covered Korean apartment recycling sorting booth (4 sacks)
  5. mc-prop-kr-foodwaste-machine.png  (16x32, 1x2) - Smart RFID food-waste weighing bin
  6. mc-prop-kr-site-pipes-cement.png  (32x32, 2x2) - Construction pallet with blue-tarped cement & PE pipes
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps(allowed_rgb: set[tuple[int, int, int]]) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0) and rgb in allowed_rgb, f"Invalid color {name}: {h}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


ALLOWED_RGB = load_palette(PALETTE_PATH)
P = load_ramps(ALLOWED_RGB)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c


# ==============================================================================
# 1. mc-prop-kr-play-jungle-slide.png (48x48, 3x3 tiles)
#    Korean apartment children's combined playground tower & slide
# ==============================================================================
def gen_play_jungle_slide() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadow (opaque, lower-right offset) ---
    cv.rect(4, 39, 26, 44, P["pavement"][0])
    cv.rect(6, 38, 24, 45, P["pavement"][0])
    # Slide shadow diagonal & run-out shadow
    for i in range(16):
        sx = 25 + i
        sy = 31 + (i * 12) // 15
        cv.rect(sx, sy, sx + 4, min(46, sy + 3), P["pavement"][0])
    cv.rect(37, 42, 46, 45, P["pavement"][0])

    # --- Rear Tower Steel Posts & Under-Deck Play Space (y=14..41) ---
    # Rear-left & rear-right blue tubular steel posts
    cv.rect(7, 14, 8, 39, P["blue"][1])
    cv.vline(7, 14, 39, P["blue"][2])
    cv.rect(20, 14, 21, 39, P["blue"][1])
    cv.vline(20, 14, 39, P["blue"][2])

    # Under-deck shaded ground recess & red horizontal crawl bar
    cv.rect(7, 30, 21, 41, P["asphalt"][0])
    cv.hline(7, 21, 35, P["red"][3])
    cv.hline(7, 21, 36, P["red"][1])

    # Rear safety wall panel inside upper tower (x=8..20, y=15..23)
    cv.rect(8, 15, 20, 23, P["yellow"][3])
    cv.hline(8, 20, 15, P["orange"][2])
    # Vertical slotted playhouse peep windows on rear panel
    for wx in (10, 13, 16, 18):
        cv.vline(wx, 17, 21, P["ink"][1])
        cv.dot(wx + 1, 17, P["yellow"][4])

    # --- Elevated Blue Steel Deck in 3/4 Perspective (x=4..25, y=23..30) ---
    # 3/4 Top plane of deck (y=23..27, 5px visible depth)
    for dy in range(23, 28):
        x_shift = (dy - 23) // 2
        cv.hline(5 - x_shift + 1, 24, dy, P["blue"][4])
    cv.hline(6, 23, 23, P["blue"][5])
    cv.hline(5, 24, 24, P["blue"][5])
    # Perforated anti-slip deck texture dots on top plane
    for ty in (24, 26):
        for tx in range(7, 23, 3):
            cv.dot(tx, ty, P["blue"][3])
    # Front vertical deck fascia beam (y=28..30)
    cv.rect(5, 28, 24, 29, P["blue"][3])
    cv.hline(5, 24, 28, P["blue"][4])
    cv.hline(5, 24, 30, P["navy"][0])
    cv.vline(4, 24, 30, P["navy"][0])
    cv.vline(24, 24, 30, P["navy"][1])

    # --- Tower Front Steel Posts (x=4..6 and x=22..24, y=14..43) ---
    for px0 in (4, 22):
        cv.rect(px0, 14, px0 + 2, 42, P["blue"][3])
        cv.vline(px0, 14, 42, P["navy"][0])
        cv.vline(px0 + 1, 14, 42, P["blue"][5])
        cv.vline(px0 + 2, 14, 42, P["blue"][2])
        # Post anchor foot collar
        cv.rect(px0 - 1, 41, px0 + 3, 43, P["steel"][2])
        cv.hline(px0, px0 + 2, 41, P["steel"][4])
        cv.hline(px0 - 1, px0 + 3, 43, P["kuro"][0])

    # --- Left-Front Yellow HDPE Safety Balustrade (x=6..13, y=20..27) ---
    cv.rect(6, 20, 13, 27, P["yellow"][4])
    cv.hline(6, 13, 20, P["yellow"][5])
    cv.hline(6, 13, 27, P["orange"][2])
    cv.vline(6, 20, 27, P["orange"][2])
    cv.vline(13, 20, 27, P["orange"][2])
    # Recessed vertical safety slots
    for sx in (8, 10, 12):
        cv.vline(sx, 22, 25, P["navy"][1])

    # --- Climbing Rung Ladder Descending Front-Right of Tower (x=13..20, y=22..45) ---
    # Green safety grab-arches on deck above ladder opening
    cv.vline(13, 21, 27, P["green"][4])
    cv.hline(13, 15, 21, P["green"][5])
    cv.vline(20, 21, 27, P["green"][4])
    cv.hline(19, 21, 21, P["green"][5])

    # Slanted ladder side stringers descending from (14..19, y=28) forward-left to (12..18, y=45)
    for step in range(18):
        ly = 28 + step
        lx_l = 14 - step // 7
        lx_r = 19 - step // 7
        # Cast shadow behind rungs
        if step < 15:
            cv.hline(lx_l + 1, lx_r - 1, ly, P["asphalt"][0])
        # Left stringer
        cv.dot(lx_l, ly, P["navy"][0])
        cv.dot(lx_l + 1, ly, P["green"][4])
        # Right stringer
        cv.dot(lx_r, ly, P["green"][3])
        cv.dot(lx_r + 1, ly, P["green"][1])

    # 5 Bright Yellow Non-Slip Climbing Rungs
    for ry in (30, 33, 36, 39, 42):
        step = ry - 28
        lx_l = 14 - step // 7 + 2
        lx_r = 19 - step // 7 - 1
        cv.hline(lx_l, lx_r, ry, P["yellow"][5])
        cv.hline(lx_l, lx_r, ry + 1, P["orange"][3])

    # Ladder foot caps
    cv.rect(12, 44, 13, 45, P["kuro"][1])
    cv.rect(17, 44, 18, 45, P["kuro"][1])

    # --- Slide Entrance Hood & Red Safety Arch on Right of Tower (x=23..27, y=17..25) ---
    cv.rect(23, 17, 26, 25, P["red"][3])
    cv.hline(23, 26, 17, P["red"][4])
    cv.vline(23, 17, 25, P["red"][4])
    cv.vline(26, 18, 25, P["red"][1])
    # Overhead safety bar across slide entry
    cv.hline(24, 27, 19, P["yellow"][5])
    cv.hline(24, 27, 20, P["orange"][3])

    # --- Bright Yellow Curved/Chute Slide Descending Right (x=24..45, y=23..44) ---
    # Trajectory of slide centerline from (x=25, y=24) curving down to run-out (x=44, y=40)
    slide_rows: list[tuple[int, int]] = [
        (24, 24), (25, 24), (26, 25), (27, 26), (28, 27),
        (29, 28), (30, 29), (31, 31), (32, 32), (33, 33),
        (34, 35), (35, 36), (36, 37), (37, 38), (38, 38),
        (39, 39), (40, 39), (41, 39), (42, 39), (43, 39),
        (44, 39),
    ]
    # Support stanchion under slide run-out
    cv.rect(39, 41, 41, 45, P["blue"][3])
    cv.vline(39, 41, 45, P["navy"][0])
    cv.vline(40, 41, 44, P["blue"][5])
    cv.hline(38, 42, 45, P["kuro"][0])
    # Mid-chute diagonal steel strut back to tower post
    cv.line(25, 33, 32, 36, P["blue"][2])
    cv.line(25, 34, 32, 37, P["navy"][0])

    # Paint 3/4 chute cross-section along trajectory (far rim, concave bed, near raised rim + side thickness)
    for sx, sy in slide_rows:
        # Far/upper raised side rail (2px)
        cv.dot(sx, sy - 3, P["orange"][1])
        cv.dot(sx, sy - 2, P["yellow"][5])
        cv.dot(sx, sy - 1, P["orange"][4])  # inner shadow of far wall
        # Concave yellow sliding bed top surface (4px wide in 3/4 view!)
        cv.dot(sx, sy, P["yellow"][4])
        cv.dot(sx, sy + 1, P["yellow"][5])  # glossy specular chute center
        cv.dot(sx, sy + 2, P["yellow"][4])
        # Near/lower raised side rail & molded outer cheek (3px)
        cv.dot(sx, sy + 3, P["yellow"][5])  # top lip of near rail
        cv.dot(sx, sy + 4, P["orange"][3])  # outer vertical face of chute
        cv.dot(sx, sy + 5, P["orange"][2])
        cv.dot(sx, sy + 6, P["orange"][0])  # dark orange-brown underside contour

    # Rounded front nose bumper of slide run-out at x=45
    cv.vline(45, 37, 43, P["orange"][3])
    cv.vline(45, 38, 41, P["yellow"][4])
    cv.vline(46, 38, 43, P["orange"][0])
    cv.dot(45, 36, P["orange"][1])
    cv.dot(45, 44, P["orange"][0])

    # --- Warm Orange Pitched Playhouse Roof in 3/4 View (x=2..26, y=2..15) ---
    # Generous 3/4 south-facing top roof slope (y=3..12, 10px visible top area!)
    cv.hline(5, 23, 2, P["red"][1])          # north ridge dark edge
    cv.hline(4, 24, 3, P["orange"][5])       # sunlit ridge cap
    cv.hline(4, 24, 4, P["orange"][4])

    for ry in range(5, 13):
        expand = (ry - 4) // 3
        lx = 4 - expand
        rx = 24 + expand
        # Upper slope sunlit orange[4..5], lower slope rich orange[3..4]
        base_col = P["orange"][5] if ry <= 7 else (P["orange"][4] if ry <= 10 else P["orange"][3])
        cv.hline(lx, rx, ry, base_col)
        # Molded roof tile ribs every 4px for crisp 3D plastic texture
        for rib_x in range(6, 23, 4):
            cv.dot(rib_x, ry, P["orange"][2] if ry >= 8 else P["orange"][3])
            if rib_x + 1 <= rx - 1 and ry <= 9:
                cv.dot(rib_x + 1, ry, P["orange"][5])
        # Left & right roof gable outlines
        cv.dot(lx, ry, P["red"][1])
        cv.dot(rx, ry, P["red"][0])
        cv.dot(lx + 1, ry, P["orange"][5])

    # Cute center front gable dormer peak & yellow sun-medallion (x=10..18, y=6..14)
    for dy in range(6):
        gy = 7 + dy
        cv.hline(14 - dy, 14 + dy, gy, P["orange"][2])
        cv.dot(14 - dy, gy, P["yellow"][4])
        cv.dot(14 + dy, gy, P["red"][1])
    # Molded yellow star/porthole emblem inside front gable
    cv.rect(13, 10, 15, 12, P["yellow"][4])
    cv.dot(14, 11, P["yellow"][5])
    cv.dot(14, 9, P["yellow"][5])

    # Thick rounded plastic eave fascia & shadow lip (y=13..15)
    cv.hline(2, 26, 13, P["orange"][3])
    cv.hline(3, 10, 13, P["yellow"][4])
    cv.hline(18, 25, 13, P["orange"][4])
    cv.hline(2, 26, 14, P["red"][2])
    cv.hline(3, 25, 15, P["red"][0])
    # Decorative corner finial knobs on roof ridge
    cv.rect(4, 1, 5, 2, P["yellow"][4])
    cv.dot(4, 1, P["yellow"][5])
    cv.rect(23, 1, 24, 2, P["yellow"][4])
    cv.dot(23, 1, P["yellow"][5])

    return cv


# ==============================================================================
# 2. mc-prop-kr-play-seesaw.png (32x32, 2x2 tiles)
#    Korean playground primary red/blue plank seesaw & yellow spring rider
# ==============================================================================
def gen_play_seesaw() -> Canvas:
    cv = Canvas(32, 32)

    # ==========================================================================
    # UPPER-RIGHT (x=16..30, y=1..16): Cute Yellow Spring-Mounted Rocking Rider
    # ==========================================================================
    # Ground contact shadow & blue steel anchor disc (y=13..16)
    cv.ellipse_fill(23.5, 15.0, 5.2, 1.8, P["pavement"][0])
    cv.hline(19, 27, 14, P["blue"][3])
    cv.hline(20, 26, 13, P["blue"][4])
    cv.hline(19, 27, 15, P["navy"][0])

    # Heavy black/steel coil spring (x=21..25, y=9..13)
    cv.rect(21, 9, 25, 13, P["kuro"][0])
    for sy in (9, 11, 13):
        cv.hline(21, 25, sy, P["kuro"][2])
        cv.dot(22, sy, P["steel"][5])  # metallic coil specular highlight
        cv.dot(23, sy, P["steel"][3])

    # Cute molded bright-yellow duck/pony rider body in 3/4 view (x=16..29, y=1..9)
    # Body & tail (x=19..29, y=5..9)
    cv.rect(19, 5, 28, 8, P["yellow"][4])
    cv.hline(20, 27, 5, P["yellow"][5])
    cv.hline(20, 27, 9, P["orange"][3])
    cv.hline(21, 26, 9, P["orange"][1])
    # Perky tail fin at right (x=26..29, y=3..7)
    cv.rect(26, 4, 28, 7, P["yellow"][4])
    cv.dot(27, 3, P["yellow"][5])
    cv.vline(29, 4, 7, P["orange"][1])
    # Contoured red saddle top plane (x=22..25, y=5..7)
    cv.rect(22, 5, 25, 6, P["red"][4])
    cv.hline(22, 25, 7, P["red"][2])

    # Plump rounded head at left (x=17..22, y=1..6)
    cv.rect(18, 1, 21, 2, P["yellow"][5])
    cv.rect(17, 2, 22, 6, P["yellow"][4])
    cv.hline(18, 21, 2, P["yellow"][5])
    cv.vline(17, 2, 5, P["orange"][2])
    cv.dot(18, 1, P["orange"][2])
    cv.dot(21, 1, P["orange"][2])
    # Cute orange beak/snout facing left
    cv.rect(15, 4, 17, 5, P["orange"][4])
    cv.dot(16, 4, P["orange"][5])
    cv.dot(15, 5, P["red"][2])
    # Crisp dark eye + white catchlight
    cv.dot(19, 3, P["ink"][0])
    cv.dot(19, 2, P["white"][6])
    # Blue side handlebar grip & lower footrest peg
    cv.hline(20, 22, 4, P["blue"][4])
    cv.dot(21, 4, P["blue"][5])
    cv.hline(19, 21, 9, P["blue"][4])

    # ==========================================================================
    # FOREGROUND (x=1..30, y=14..30): Primary Red & Blue Plank Seesaw in 3/4 View
    # ==========================================================================
    # Ground contact shadows under left bumper, center fulcrum, and right bumper
    cv.ellipse_fill(5.5, 27.5, 3.8, 1.4, P["pavement"][0])
    cv.ellipse_fill(15.0, 28.0, 4.8, 1.8, P["pavement"][0])
    cv.ellipse_fill(25.5, 29.0, 4.2, 1.5, P["pavement"][0])

    # Rubber tire shock-absorber bumpers on ground under both ends
    # Left shock tyre (under raised left end, x=4..7, y=25..27)
    cv.rect(4, 25, 7, 27, P["kuro"][1])
    cv.hline(4, 7, 25, P["kuro"][3])
    cv.hline(4, 7, 27, P["kuro"][0])
    # Right shock tyre (compressed under lowered right end, x=24..27, y=26..29)
    cv.rect(24, 26, 27, 29, P["kuro"][1])
    cv.hline(24, 27, 26, P["kuro"][3])
    cv.hline(24, 27, 29, P["kuro"][0])

    # Central green/steel fulcrum pedestal & twin damper springs (x=11..19, y=20..29)
    cv.rect(11, 27, 19, 28, P["green"][3])
    cv.hline(12, 18, 27, P["green"][4])
    cv.hline(11, 19, 29, P["green"][0])
    # Twin vertical support posts + central spring
    cv.rect(12, 21, 13, 27, P["green"][3])
    cv.vline(12, 21, 27, P["green"][4])
    cv.rect(17, 21, 18, 27, P["green"][2])
    cv.vline(18, 21, 27, P["green"][0])
    cv.rect(14, 22, 16, 26, P["kuro"][1])
    cv.hline(14, 16, 23, P["steel"][4])
    cv.hline(14, 16, 25, P["steel"][4])

    # --- Tilted 3/4 Seesaw Plank (x=1..29): Left RED (raised) + Right BLUE (lowered) ---
    # Plank runs x=1..29; y_top slopes gently from y=17 at x=1 down to y=23 at x=29
    # Showing a 4px wide 3/4 TOP PLANE + 2px vertical FRONT EDGE!
    for x in range(1, 30):
        yt = 17 + (x - 1) * 6 // 28
        is_left = x <= 14
        if is_left:
            c_back_edge = P["red"][1]
            c_top_hi = P["red"][5]
            c_top_mid = P["red"][4]
            c_front = P["red"][2]
            c_bot = P["red"][0]
        else:
            c_back_edge = P["navy"][1]
            c_top_hi = P["blue"][5]
            c_top_mid = P["blue"][4]
            c_front = P["blue"][2]
            c_bot = P["navy"][0]

        cv.dot(x, yt, c_back_edge)
        cv.dot(x, yt + 1, c_top_hi)       # sunlit 3/4 top plane
        cv.dot(x, yt + 2, c_top_mid)      # 3/4 top plane
        cv.dot(x, yt + 3, c_top_mid)      # 3/4 top plane front lip
        cv.dot(x, yt + 4, c_front)        # vertical front thickness
        cv.dot(x, yt + 5, c_bot)          # dark bottom outline

    # Left & right plank end caps
    cv.vline(1, 18, 22, P["red"][1])
    cv.vline(29, 24, 28, P["navy"][0])

    # Central steel pivot bracket straddling plank at x=14..16, y=19..24
    cv.rect(14, 19, 16, 24, P["steel"][4])
    cv.hline(14, 16, 19, P["steel"][5])
    cv.vline(14, 19, 24, P["steel"][2])
    cv.vline(16, 19, 24, P["kuro"][1])
    cv.dot(15, 22, P["yellow"][4])  # pivot bolt cap

    # Contoured Molded Seats on Left (x=2..6) and Right (x=23..28)
    # Left seat pad (warm orange/yellow accent cushion on red plank)
    for sx in range(2, 7):
        yt = 17 + (sx - 1) * 6 // 28
        cv.dot(sx, yt, P["orange"][4])
        cv.dot(sx, yt + 1, P["orange"][5])
        cv.dot(sx, yt + 2, P["orange"][3])
    cv.vline(2, 16, 18, P["orange"][4])  # raised rear backrest lip

    # Right seat pad (sky/yellow contoured pad on blue plank)
    for sx in range(23, 28):
        yt = 17 + (sx - 1) * 6 // 28
        cv.dot(sx, yt, P["blue"][5])
        cv.dot(sx, yt + 1, P["coolwhite"][4])
        cv.dot(sx, yt + 2, P["blue"][5])
    cv.vline(28, 22, 24, P["blue"][4])   # raised rear backrest lip

    # --- Twin Bright Yellow Loop Handlebars in 3/4 Perspective ---
    # Left yellow loop handle at x=8..10, y=14..19
    cv.vline(9, 15, 19, P["yellow"][3])
    cv.hline(8, 10, 14, P["yellow"][5])
    cv.dot(7, 15, P["yellow"][4])
    cv.dot(11, 15, P["yellow"][4])
    cv.hline(8, 10, 16, P["orange"][3])

    # Right yellow loop handle at x=19..21, y=17..22
    cv.vline(20, 18, 22, P["yellow"][3])
    cv.hline(19, 21, 17, P["yellow"][5])
    cv.dot(18, 18, P["yellow"][4])
    cv.dot(22, 18, P["yellow"][4])
    cv.hline(19, 21, 19, P["orange"][3])

    return cv


# ==============================================================================
# 3. mc-prop-kr-play-gym-equipment.png (32x32, 2x2 tiles)
#    Korean neighborhood outdoor park fitness: Sky-Walker + Twin Waist-Twister
# ==============================================================================
def gen_play_gym_equipment() -> Canvas:
    cv = Canvas(32, 32)

    # --- Ground Contact Shadows (opaque) ---
    cv.ellipse_fill(10.0, 27.5, 6.5, 2.0, P["pavement"][0])
    cv.ellipse_fill(24.5, 27.5, 6.0, 2.2, P["pavement"][0])

    # ==========================================================================
    # LEFT (x=2..17, y=2..29): Sky-Walker Pendulum ("하늘걷기")
    # ==========================================================================
    # Bolted circular blue steel base flange (x=7..13, y=26..28)
    cv.rect(7, 26, 13, 28, P["blue"][3])
    cv.hline(8, 12, 26, P["blue"][4])
    cv.hline(7, 13, 28, P["navy"][0])
    cv.dot(8, 27, P["steel"][5])
    cv.dot(12, 27, P["steel"][5])

    # Main heavy curved blue steel support column (x=9..11, y=5..26)
    cv.rect(9, 5, 11, 26, P["blue"][3])
    cv.vline(9, 5, 26, P["navy"][0])
    cv.vline(10, 5, 26, P["blue"][5])
    cv.vline(11, 6, 26, P["blue"][2])

    # Rear pendulum leg + footboard (swung slightly back-left: x=3..8, y=7..24)
    cv.vline(5, 8, 21, P["yellow"][2])
    cv.vline(6, 8, 21, P["yellow"][4])
    # 3/4 Left/Rear Footboard Pedal (x=2..8, y=20..23)
    cv.rect(2, 20, 8, 23, P["yellow"][4])
    cv.rect(3, 20, 7, 22, P["kuro"][1])      # dark anti-slip tread top plane
    cv.dot(4, 21, P["steel"][3])             # tread ribs
    cv.dot(6, 21, P["steel"][3])
    cv.hline(2, 8, 23, P["orange"][2])       # front yellow rim thickness
    cv.vline(2, 20, 22, P["yellow"][5])      # raised safety toe lip

    # Overhead Blue U-Handlebar Arch & Yellow Pivot Bearings (x=4..16, y=2..8)
    cv.hline(5, 15, 6, P["blue"][4])
    cv.hline(5, 15, 7, P["navy"][1])
    # Sweeping U-handles rising to y=2..5
    cv.vline(5, 3, 6, P["blue"][4])
    cv.vline(6, 3, 6, P["blue"][5])
    cv.vline(14, 3, 6, P["blue"][5])
    cv.vline(15, 3, 6, P["blue"][2])
    # Yellow ergonomic foam handgrips at top (y=2..3)
    cv.rect(4, 2, 7, 3, P["yellow"][5])
    cv.hline(4, 7, 3, P["orange"][3])
    cv.rect(13, 2, 16, 3, P["yellow"][5])
    cv.hline(13, 16, 3, P["orange"][3])
    # Yellow cylindrical pivot bearing caps at x=5..7 & x=13..15, y=6..8
    cv.rect(5, 6, 7, 8, P["yellow"][4])
    cv.dot(6, 6, P["yellow"][5])
    cv.rect(13, 6, 15, 8, P["yellow"][4])
    cv.dot(14, 6, P["yellow"][5])

    # Front/Right pendulum leg + footboard (swung forward-right: x=11..17, y=8..26)
    cv.vline(13, 9, 23, P["orange"][2])
    cv.vline(14, 9, 23, P["yellow"][5])
    cv.vline(15, 9, 23, P["yellow"][3])
    # 3/4 Front-Right Footboard Pedal (x=11..17, y=23..26)
    cv.rect(11, 23, 17, 26, P["yellow"][4])
    cv.rect(12, 23, 16, 25, P["kuro"][1])    # anti-slip tread top plane
    cv.dot(13, 24, P["steel"][3])
    cv.dot(15, 24, P["steel"][3])
    cv.hline(11, 17, 25, P["yellow"][5])
    cv.hline(11, 17, 26, P["orange"][2])
    cv.vline(11, 23, 25, P["yellow"][5])

    # ==========================================================================
    # RIGHT (x=18..31, y=5..29): Twin Waist-Twister ("허리돌리기")
    # ==========================================================================
    # Base cross-bar connecting twin rotating discs (x=20..29, y=26..28)
    cv.hline(20, 29, 27, P["blue"][2])
    cv.hline(20, 29, 28, P["navy"][0])

    # Right/Rear Rotating Twister Disc in 3/4 Ellipse (x=25..30, y=23..27)
    cv.rect(26, 26, 29, 27, P["blue"][1])
    cv.rect(25, 23, 30, 26, P["blue"][3])
    cv.rect(26, 23, 29, 25, P["yellow"][4])  # 3/4 yellow disc top face
    cv.dot(27, 24, P["orange"][3])           # acupressure grip nubs
    cv.dot(28, 24, P["yellow"][5])
    cv.hline(25, 30, 26, P["navy"][0])

    # Central Blue Tubular Post (x=23..25, y=8..26)
    cv.rect(23, 8, 25, 26, P["blue"][3])
    cv.vline(23, 8, 26, P["navy"][0])
    cv.vline(24, 8, 26, P["blue"][5])
    cv.vline(25, 8, 26, P["blue"][2])
    # Instruction plaque on post (white plate with Korean color bars, NO English)
    cv.rect(23, 13, 25, 16, P["white"][5])
    cv.hline(23, 25, 13, P["blue"][4])
    cv.dot(24, 15, P["ink"][2])

    # Left/Front Rotating Twister Disc in 3/4 Ellipse (x=18..24, y=24..28)
    cv.rect(19, 27, 23, 28, P["navy"][0])
    cv.rect(18, 24, 24, 27, P["blue"][3])
    cv.hline(19, 23, 24, P["yellow"][5])     # sunlit 3/4 disc top plane
    cv.hline(19, 23, 25, P["yellow"][4])
    cv.hline(19, 23, 26, P["yellow"][3])
    cv.dot(20, 25, P["blue"][3])             # grip tread dots
    cv.dot(22, 25, P["blue"][3])
    cv.hline(18, 24, 27, P["blue"][2])

    # Circular 3/4 Yellow Handrail Ring on Top of Post (x=19..29, y=5..10)
    # Back arc of ring (y=5..6)
    cv.hline(21, 27, 5, P["yellow"][5])
    cv.hline(20, 28, 6, P["orange"][3])
    # Side arcs (x=19..20 and x=28..29, y=6..9)
    cv.vline(19, 6, 9, P["yellow"][5])
    cv.vline(20, 7, 8, P["orange"][2])
    cv.vline(29, 6, 9, P["yellow"][3])
    cv.vline(28, 7, 8, P["orange"][2])
    # Center blue spoke hub at (24, 7..8)
    cv.hline(21, 27, 7, P["blue"][3])
    cv.rect(23, 6, 25, 8, P["blue"][5])
    # Front lower arc of ring (y=9..10) overlapping front of post!
    cv.hline(20, 28, 9, P["yellow"][5])
    cv.hline(21, 27, 10, P["orange"][2])

    return cv


# ==============================================================================
# 4. mc-prop-kr-recycle-shed.png (48x32, 3x2 tiles)
#    Covered Korean apartment recycling sorting booth (4 color-coded sacks)
# ==============================================================================
def gen_recycle_shed() -> Canvas:
    cv = Canvas(48, 32)

    # --- Concrete Pad & Opaque Ground Shadow (x=2..46, y=27..30) ---
    cv.rect(3, 28, 46, 30, P["pavement"][0])
    cv.rect(3, 26, 44, 28, P["concrete"][1])

    # --- Booth Rear Polycarbonate Wind-Screen & Interior Shadow (x=3..44, y=13..26) ---
    cv.rect(3, 13, 44, 17, P["asphalt"][0])     # deep under-eave shadow
    cv.rect(4, 17, 43, 25, P["midori"][1])      # tinted rear polycarbonate screen
    # Subtle diagonal reflection streaks on rear panels
    for rx in (8, 19, 30, 39):
        cv.line(rx, 18, rx + 3, 15, P["midori"][3])
    # Horizontal rear structural rail
    cv.hline(4, 43, 21, P["steel"][2])

    # --- Left & Right Structural Steel Columns (x=2..4 and x=43..45, y=12..29) ---
    for cx in (2, 43):
        cv.rect(cx, 12, cx + 2, 29, P["steel"][3])
        cv.vline(cx, 12, 29, P["kuro"][0])
        cv.vline(cx + 1, 12, 28, P["steel"][5])
        cv.vline(cx + 2, 12, 29, P["steel"][1])
        cv.hline(cx, cx + 2, 29, P["kuro"][0])

    # --- Sloped Green Polycarbonate Canopy in 3/4 View (x=1..46, y=1..13) ---
    # Generous 9px tall 3/4 Top Roof Plane (y=2..10) framed in dark aluminum!
    cv.hline(3, 44, 1, P["kuro"][1])            # rear ridge outer edge
    cv.hline(2, 45, 2, P["steel"][4])           # sunlit rear aluminum frame bar
    cv.rect(2, 3, 45, 10, P["green"][2])        # base green polycarbonate top plane
    cv.vline(1, 3, 12, P["kuro"][0])
    cv.vline(46, 3, 12, P["kuro"][0])
    cv.vline(2, 3, 10, P["steel"][4])
    cv.vline(45, 3, 10, P["steel"][2])

    # 4 Skylit Translucent Green Polycarbonate Roof Bays separated by rafters
    bays = [(4, 12), (14, 22), (25, 33), (35, 43)]
    for bx0, bx1 in bays:
        cv.rect(bx0, 3, bx1, 9, P["green"][3])
        cv.hline(bx0, bx1, 3, P["green"][1])    # recessed bay top channel
        cv.hline(bx0, bx1, 8, P["teal"][4])
        cv.hline(bx0, bx1, 9, P["green"][4])
        # Crisp diagonal skylight specular reflection across each roof bay
        cv.line(bx0 + 1, 8, bx0 + 6, 3, P["green"][5])
        cv.line(bx0 + 2, 8, bx0 + 7, 3, P["midori"][6])
        cv.line(bx0 + 3, 8, bx0 + 7, 4, P["green"][4])

    # Aluminum roof rafters dividing the 4 bays
    for rfx in (13, 23, 24, 34):
        cv.vline(rfx, 2, 10, P["steel"][4] if rfx in (13, 23, 34) else P["steel"][2])

    # Front Canopy Fascia & Korean Apartment Sorting Signboard (y=10..13)
    cv.hline(1, 46, 10, P["steel"][5])          # bright front eave drip edge
    cv.rect(2, 11, 45, 12, P["green"][3])       # green fascia band
    cv.hline(2, 45, 11, P["green"][4])
    cv.hline(1, 46, 13, P["green"][0])          # crisp bottom fascia shadow
    # Center white Korean signboard ("분리수거함" pixel stroke motif, ZERO English!)
    cv.rect(14, 11, 33, 12, P["white"][6])
    for gx in (16, 17, 19, 20, 22, 23, 25, 26, 28, 29, 31):
        cv.dot(gx, 11, P["green"][1])
    for gx in (16, 19, 20, 22, 25, 26, 28, 31, 32):
        cv.dot(gx, 12, P["green"][2])

    # --- 4 Color-Coded Recycling Sack Frames in 3/4 View (y=16..29) ---
    # (x0, x1, rim_ramp, sack_ramp, label_accent, contents_cols)
    bins = [
        # 1. Blue Cans (캔류)
        (5, 13, "blue", "blue", P["blue"][3], [P["steel"][5], P["blue"][4], P["steel"][6]]),
        # 2. Yellow Plastic (플라스틱)
        (15, 23, "yellow", "yellow", P["orange"][3], [P["glass"][6], P["white"][6], P["glass"][4]]),
        # 3. Green Glass (병류)
        (25, 33, "green", "foliage", P["green"][3], [P["foliage"][5], P["wood"][4], P["green"][5]]),
        # 4. White Vinyl (비닐류)
        (35, 42, "coolwhite", "white", P["teal"][3], [P["white"][6], P["pink"][4], P["coolwhite"][5]]),
    ]

    for bx0, bx1, rim_r, sack_r, lbl_col, items in bins:
        # Tubular steel stand legs at left/right
        cv.vline(bx0, 18, 29, P["steel"][2])
        cv.vline(bx1, 18, 29, P["steel"][1])
        cv.dot(bx0, 29, P["kuro"][0])
        cv.dot(bx1, 29, P["kuro"][0])

        # Plump woven sorting sack body (y=19..28)
        s_dark = P[sack_r][1]
        s_mid = P[sack_r][3]
        s_hi = P[sack_r][4]
        if sack_r == "white":
            s_dark = P["coolwhite"][1]
            s_mid = P["white"][4]
            s_hi = P["white"][6]

        cv.rect(bx0 + 1, 19, bx1 - 1, 28, s_mid)
        cv.vline(bx0 + 1, 20, 27, s_hi)         # left sunlit roundness
        cv.vline(bx0 + 2, 20, 27, s_hi)
        cv.vline(bx1 - 1, 20, 27, s_dark)       # right shaded fold
        cv.hline(bx0 + 1, bx1 - 1, 28, s_dark)  # sack bottom seam
        # Diagonal sack crease detail
        cv.dot(bx1 - 2, 25, s_dark)
        cv.dot(bx0 + 2, 26, P[sack_r][2] if sack_r != "white" else P["coolwhite"][2])

        # 3/4 Open Hoop Mouth on Top of Sack (y=16..19)
        r_hi = P[rim_r][5] if len(P[rim_r]) > 5 else P[rim_r][-1]
        r_mid = P[rim_r][3]
        r_dark = P[rim_r][1]
        cv.hline(bx0 + 1, bx1 - 1, 16, r_hi)    # back rim arc
        cv.rect(bx0 + 1, 17, bx1 - 1, 18, P["ink"][0])  # dark open interior mouth
        cv.dot(bx0, 17, r_mid)
        cv.dot(bx1, 17, r_dark)
        # Recyclables peeking inside open mouth!
        cv.dot(bx0 + 2, 17, items[0])
        cv.dot(bx0 + 3, 18, items[1])
        cv.dot(bx1 - 2, 17, items[2])
        # Front hoop collar lip overlapping front of sack (y=19)
        cv.hline(bx0, bx1, 19, r_hi)
        cv.dot(bx1, 19, r_mid)

        # Crisp Korean Color-Coded Sorting Label Patch on Front (y=22..25)
        lx0 = bx0 + 2
        lx1 = bx1 - 2
        cv.rect(lx0, 22, lx1, 25, P["white"][6])
        cv.hline(lx0, lx1, 22, lbl_col)         # color-coded header bar
        # Tiny non-ASCII Hangul pixel strokes
        cv.dot(lx0 + 1, 24, P["ink"][1])
        if lx1 - lx0 >= 3:
            cv.dot(lx1 - 1, 24, lbl_col)

    return cv


# ==============================================================================
# 5. mc-prop-kr-foodwaste-machine.png (16x32, 1x2 tiles)
#    Korean smart RFID food-waste weighing bin ("음식물쓰레기 종량기")
# ==============================================================================
def gen_foodwaste_machine() -> Canvas:
    cv = Canvas(16, 32)

    # --- Opaque Ground Contact Shadow (x=2..15, y=28..30) ---
    cv.rect(2, 29, 15, 30, P["pavement"][0])
    cv.rect(13, 27, 15, 29, P["pavement"][0])

    # --- Heavy Dark-Steel Base Skirt (x=2..13, y=27..29) ---
    cv.rect(2, 27, 13, 29, P["kuro"][1])
    cv.hline(2, 13, 29, P["kuro"][0])
    cv.dot(3, 28, P["steel"][3])
    cv.dot(12, 28, P["kuro"][0])

    # --- Light-Grey & Green Steel Cabinet Body in 3/4 View (x=2..13, y=15..27) ---
    # Front face: x=2..10 (light cool-grey steel); Right 3/4 side plane: x=11..13 (shaded steel)
    cv.rect(2, 15, 10, 26, P["coolwhite"][4])
    cv.vline(2, 15, 26, P["steel"][1])          # left outer contour
    cv.vline(3, 15, 26, P["coolwhite"][5])      # sunlit front-left edge
    cv.vline(10, 15, 26, P["coolwhite"][3])
    # 3/4 Right vertical side wall (x=11..13)
    cv.rect(11, 14, 13, 26, P["coolwhite"][2])
    cv.vline(11, 14, 26, P["coolwhite"][3])     # front-right corner crease
    cv.vline(12, 14, 26, P["steel"][3])
    cv.vline(13, 12, 27, P["kuro"][1])          # right outer contour

    # Signature Korean Green Eco Band wrapping front & right side (y=18..22)
    cv.rect(3, 18, 10, 22, P["green"][3])
    cv.hline(3, 10, 18, P["green"][4])
    cv.vline(3, 18, 22, P["green"][4])
    cv.rect(11, 17, 12, 21, P["green"][2])      # wraps up-right in 3/4 perspective!
    # Clean white eco droplet/leaf emblem on front green band (NO English!)
    cv.rect(6, 19, 7, 21, P["white"][6])
    cv.dot(5, 20, P["white"][6])
    cv.dot(7, 19, P["foliage"][6])

    # Chrome maintenance door key-latch & recessed door seam
    cv.dot(9, 16, P["steel"][5])
    cv.dot(9, 17, P["steel"][2])
    cv.hline(3, 10, 25, P["coolwhite"][2])

    # --- Yellow Foot Hopper Pedal at Bottom Front (x=5..9, y=26..28) ---
    cv.rect(5, 26, 8, 27, P["yellow"][5])
    cv.hline(5, 8, 28, P["orange"][3])
    cv.dot(4, 27, P["kuro"][0])
    cv.dot(9, 27, P["kuro"][0])

    # --- Bright Yellow 3/4 Hopper Lid ("투입구") (x=2..13, y=10..15) ---
    # 5px visible 3/4 top lid plane (y=10..14) + 1px front overhang lip (y=15)
    cv.rect(2, 10, 12, 14, P["yellow"][4])
    cv.hline(3, 11, 10, P["yellow"][5])         # sunlit top-back edge near console
    cv.hline(2, 11, 11, P["yellow"][5])
    cv.vline(2, 10, 14, P["orange"][2])
    cv.vline(12, 10, 14, P["orange"][3])        # right lid side edge
    # Molded recessed hand-grip pocket on yellow lid top
    cv.hline(5, 9, 13, P["orange"][3])
    cv.hline(5, 9, 12, P["yellow"][3])
    # Front lid overhang lip & crisp drop shadow onto steel cabinet
    cv.hline(2, 11, 14, P["yellow"][5])
    cv.hline(2, 11, 15, P["orange"][3])
    cv.hline(3, 10, 16, P["coolwhite"][2])      # lid cast shadow

    # --- Upper Angled Digital RFID Card-Reader Console (x=2..13, y=2..10) ---
    # 3/4 Console Top Hood Plane (x=3..12, y=2..4)
    cv.hline(3, 12, 2, P["steel"][2])
    cv.hline(3, 12, 3, P["coolwhite"][5])
    cv.hline(3, 11, 4, P["coolwhite"][4])
    # Console right side cheek (x=12..13, y=3..10)
    cv.vline(12, 3, 10, P["coolwhite"][2])
    cv.vline(13, 4, 11, P["kuro"][1])
    cv.vline(2, 3, 10, P["steel"][1])

    # Dark Angled Digital Reader Faceplate (x=3..11, y=5..9)
    cv.rect(3, 5, 11, 9, P["kuro"][1])
    # Left: Glowing cyan digital LCD weight display (x=4..7, y=6..8)
    cv.rect(4, 6, 7, 7, P["glass"][5])
    cv.dot(4, 6, P["glass"][6])
    cv.hline(4, 7, 8, P["glass"][3])
    # Status LED indicators below LCD
    cv.dot(4, 9, P["green"][5])
    cv.dot(6, 9, P["yellow"][5])
    # Right: Green RFID resident-card tap pad (x=8..10, y=6..9)
    cv.rect(9, 6, 10, 8, P["green"][4])
    cv.dot(9, 7, P["white"][6])                 # contactless tap center dot
    cv.hline(9, 10, 9, P["green"][2])

    return cv


# ==============================================================================
# 6. mc-prop-kr-site-pipes-cement.png (32x32, 2x2 tiles)
#    Construction wooden pallet with blue-tarped cement bags & 3 PE pipes
# ==============================================================================
def gen_site_pipes_cement() -> Canvas:
    cv = Canvas(32, 32)

    # --- Opaque Ground Contact Shadow (x=2..31, y=26..30) ---
    cv.rect(2, 27, 19, 30, P["pavement"][0])
    cv.rect(15, 26, 31, 29, P["pavement"][0])
    cv.rect(17, 29, 28, 30, P["pavement"][0])

    # ==========================================================================
    # LEFT (x=1..18, y=5..29): Wooden Pallet + Stacked Cement Bags + Blue Tarp
    # ==========================================================================
    # 1) Slatted Wooden Forklift Pallet ("목재 파레트") (x=1..18, y=23..29)
    # Top deck slats in 3/4 view (y=23..25)
    cv.rect(1, 23, 18, 25, P["cedar"][4])
    cv.hline(2, 17, 23, P["cedar"][5])
    cv.vline(1, 23, 28, P["wood"][1])
    cv.vline(18, 23, 28, P["wood"][0])
    # Slat plank gaps on pallet top
    for sx in (5, 10, 14):
        cv.vline(sx, 23, 24, P["wood"][3])

    # Front forklift entry pockets & 3 solid wood stringer blocks (y=26..28)
    cv.rect(2, 26, 17, 27, P["wood"][0])        # dark recessed fork tunnels
    for bx in (2, 9, 15):
        cv.rect(bx, 26, bx + 2, 27, P["cedar"][3])
        cv.vline(bx, 26, 27, P["cedar"][5])
    # Bottom runner board (y=28)
    cv.hline(2, 17, 28, P["wood"][3])
    cv.hline(1, 18, 29, P["wood"][0])

    # 2) Stacked Grey Kraft Cement Bags (visible on uncovered right/lower-front: x=8..17, y=13..23)
    # 3 plump stacked tiers at y=14..16, y=17..19, y=20..23
    bag_tiers = [(14, 16), (17, 19), (20, 22)]
    for ty0, ty1 in bag_tiers:
        cv.rect(8, ty0, 17, ty1, P["concrete"][4])
        cv.hline(8, 16, ty0, P["concrete"][5])  # sunlit rounded bag top seam
        cv.hline(8, 17, ty1, P["concrete"][2])  # shaded bag bottom crease
        cv.vline(17, ty0, ty1, P["concrete"][1])
        # Bag vertical center division between left & right columns of bags
        cv.vline(11, ty0, ty1, P["concrete"][2])
        # Authentic Korean cement sack crimson/green stripe band (NO English!)
        cv.hline(12, 15, ty0 + 1, P["red"][3])
        cv.dot(16, ty0 + 1, P["green"][3])

    # Bottom bag shadow resting on pallet
    cv.hline(3, 17, 23, P["wood"][2])

    # 3) Blue Waterproof Tarpaulin ("파란 방수 갑바") Half-Covering Stack (x=1..15, y=5..22)
    # Generous 3/4 Top Plane of Blue Tarp (x=2..15, y=5..12 — 8px deep!)
    cv.hline(3, 13, 5, P["navy"][1])
    cv.rect(2, 6, 14, 12, P["blue"][4])
    cv.hline(3, 13, 6, P["blue"][5])
    cv.hline(2, 12, 7, P["blue"][5])
    # Lumpy cement-bag contours under tarp top plane
    cv.hline(4, 11, 9, P["blue"][3])
    cv.hline(3, 12, 10, P["blue"][5])
    cv.vline(8, 6, 11, P["blue"][3])            # depression between bag stacks

    # Front-left vertical/draped tarp skirt hanging down to y=22 (x=1..11, y=12..22)
    cv.rect(1, 12, 10, 21, P["blue"][3])
    cv.vline(1, 7, 21, P["navy"][0])            # left tarp outline
    cv.vline(2, 8, 20, P["blue"][5])            # sunlit left fold ridge
    # Diagonal folded tarp edge revealing the cement bags on the right!
    for step in range(10):
        fy = 12 + step
        fx = 14 - (step * 5) // 9
        cv.hline(2, fx, fy, P["blue"][3] if step % 3 != 0 else P["blue"][4])
        cv.dot(2, fy, P["blue"][5])
        cv.dot(fx, fy, P["blue"][2])
        cv.dot(fx + 1, fy, P["navy"][0])        # cast shadow of tarp onto grey cement bags!

    # Bottom hem of blue tarp + silver grommet eyelets + orange nylon tie-down cord
    cv.hline(2, 9, 21, P["blue"][2])
    cv.hline(2, 8, 22, P["navy"][0])
    for gx in (3, 6, 8):
        cv.dot(gx, 20, P["steel"][5])           # brass/silver tarp grommet
    # Orange tie-down rope cinching around tarp & cement stack at y=18
    cv.hline(2, 17, 18, P["orange"][4])
    cv.dot(10, 19, P["orange"][3])

    # ==========================================================================
    # RIGHT (x=16..30, y=9..29): 3 Stacked Black/Orange Corrugated PE Pipes
    # ==========================================================================
    def draw_pe_pipe(mx: int, my: int, length: int) -> None:
        """Draw one 3/4 corrugated black/orange PE drainage pipe receding up-right from (mx, my)."""
        # Cylindrical body receding from (mx, my) toward (mx + length, my - length // 2)
        for s in range(length, -1, -1):
            px = mx + s
            py = my - (s * 4) // 7
            is_coupler = s >= length - 1
            is_ridge = (s % 2 == 0)

            if is_coupler:
                # Orange HDPE bell coupler collar at rear-right end
                cols = [
                    P["orange"][1],
                    P["orange"][5],
                    P["orange"][4],
                    P["orange"][3],
                    P["orange"][2],
                    P["orange"][0],
                ]
            elif is_ridge:
                # Raised black corrugated ring with metallic grey top highlight
                cols = [
                    P["kuro"][0],
                    P["kuro"][4],
                    P["kuro"][3],
                    P["kuro"][2],
                    P["kuro"][1],
                    P["kuro"][0],
                ]
            else:
                # Recessed groove between corrugations (subtle orange/dark-kuro trough)
                cols = [
                    P["kuro"][0],
                    P["kuro"][2],
                    P["kuro"][1],
                    P["kuro"][0],
                    P["kuro"][0],
                    P["ink"][0],
                ]

            for dy, col in enumerate(cols):
                cv.dot(px, py + dy, col)

        # Front 3/4 Open Circular Mouth (5x6 px) showing bright Orange HDPE inner wall!
        # Outer black corrugated collar around mouth (mx-1..mx+3, my..my+6)
        cv.hline(mx, mx + 2, my, P["kuro"][3])
        cv.hline(mx, mx + 2, my + 6, P["kuro"][0])
        cv.vline(mx - 1, my + 1, my + 5, P["kuro"][2])
        cv.vline(mx + 3, my + 1, my + 5, P["kuro"][1])

        # Bright Orange HDPE inner lining ring (mx..mx+2, my+1..my+5)
        cv.rect(mx, my + 1, mx + 2, my + 5, P["orange"][4])
        cv.hline(mx, mx + 2, my + 1, P["orange"][5])
        cv.vline(mx, my + 1, my + 4, P["orange"][5])
        cv.hline(mx, mx + 2, my + 5, P["orange"][3])
        # Deep hollow dark bore in center (mx+1..mx+2, my+2..my+4)
        cv.rect(mx + 1, my + 2, mx + 2, my + 4, P["ink"][0])
        cv.dot(mx, my + 3, P["orange"][2])

    # Wooden chock wedges on ground keeping bottom pipes from rolling
    cv.rect(16, 27, 17, 28, P["cedar"][4])
    cv.dot(16, 28, P["wood"][1])
    cv.rect(28, 26, 29, 27, P["cedar"][4])
    cv.dot(29, 27, P["wood"][0])

    # Draw back-to-front so 3D overlaps are crisp:
    # 1. Bottom-Right pipe (further right)
    draw_pe_pipe(22, 20, 6)
    # 2. Bottom-Left pipe (front-left)
    draw_pe_pipe(17, 21, 6)
    # 3. Top pipe resting nestled in the saddle between the two bottom pipes!
    draw_pe_pipe(19, 15, 7)

    # Yellow nylon strapping band securing the 3-pipe bundle mid-body
    cv.line(21, 13, 25, 15, P["yellow"][5])
    cv.line(25, 16, 25, 22, P["yellow"][4])
    cv.line(20, 21, 20, 25, P["yellow"][4])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs = [
        ("mc-prop-kr-play-jungle-slide.png", gen_play_jungle_slide),
        ("mc-prop-kr-play-seesaw.png", gen_play_seesaw),
        ("mc-prop-kr-play-gym-equipment.png", gen_play_gym_equipment),
        ("mc-prop-kr-recycle-shed.png", gen_recycle_shed),
        ("mc-prop-kr-foodwaste-machine.png", gen_foodwaste_machine),
        ("mc-prop-kr-site-pipes-cement.png", gen_site_pipes_cement),
    ]

    failed = False
    print(
        f"{'Sprite':<36} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6} {'Status':<6} {'SHA256'}"
    )
    print("-" * 145)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<36} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status:<6} {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
