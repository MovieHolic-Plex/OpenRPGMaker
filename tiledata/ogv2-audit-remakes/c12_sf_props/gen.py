#!/usr/bin/env python3
"""1-Pass Carbon Medium 3/4 sci-fi object generator for c12_sf_props (sf_station)."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        return self.r[ramp][idx]

    def p(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.p(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.img.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. sf-ogv2-street-pod-taxi.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def gen_pod_taxi(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 32, ramps)
    c = cv.c

    # Ground hover shadow (shifted bottom-right, binary alpha, deep kuro/asphalt)
    shadow_rows = [
        (25, 8, 42, c("kuro", 1)),
        (26, 6, 44, c("kuro", 0)),
        (27, 5, 45, c("kuro", 0)),
        (28, 6, 45, c("kuro", 0)),
        (29, 9, 43, c("kuro", 1)),
    ]
    for y, x1, x2, col in shadow_rows:
        cv.hline(x1, x2, y, col)
    # Subtle cyan thruster bounce on shadow under nacelles
    cv.hline(11, 16, 27, c("glass", 1))
    cv.hline(31, 37, 27, c("glass", 1))
    cv.hline(12, 15, 28, c("glass", 2))
    cv.hline(32, 36, 28, c("glass", 2))

    # Landing skids (underbody struts + horizontal skid shoes)
    for sx in (11, 31):
        cv.vline(sx + 1, 24, 26, c("steel", 1))
        cv.vline(sx + 5, 24, 26, c("steel", 1))
        cv.hline(sx, sx + 6, 26, c("steel", 3))
        cv.hline(sx + 1, sx + 5, 26, c("steel", 4))
        cv.hline(sx, sx + 6, 27, c("kuro", 1))

    # Main 3/4 aerodynamic hull silhouette:
    # Top sunlit curved cream-and-amber canopy roof (y=4..10, ~35% of body height)
    roof_spans = [
        (4, 13, 30),
        (5, 10, 33),
        (6, 8, 35),
        (7, 7, 37),
        (8, 6, 39),
        (9, 5, 40),
        (10, 5, 41),
    ]
    for y, x1, x2 in roof_spans:
        cv.hline(x1, x2, y, c("cream", 4))
        if y == 4:
            cv.hline(x1, x2, y, c("cream", 0))
        else:
            cv.p(x1, y, c("cream", 0))
            cv.p(x2, y, c("cream", 1))

    # Sunlit top-left highlight & curved roof bevels
    cv.hline(13, 29, 5, c("cream", 6))
    cv.hline(10, 31, 6, c("cream", 6))
    cv.hline(9, 28, 7, c("cream", 5))
    cv.hline(8, 25, 8, c("cream", 5))
    cv.hline(7, 37, 9, c("cream", 3))
    cv.hline(7, 38, 10, c("cream", 5))  # bright brow ridge above glass!

    # Amber roof stripe & rear roof recessed cooling louvers
    cv.hline(15, 29, 6, c("orange", 4))
    cv.hline(16, 28, 7, c("yellow", 4))
    for lx in (9, 11, 13):
        cv.vline(lx, 6, 8, c("cream", 2))

    # Rooftop TAXI holo-beacon bar (y=2..5, x=19..28)
    cv.hline(20, 27, 2, c("orange", 1))
    cv.hline(19, 28, 3, c("yellow", 5))
    cv.hline(20, 25, 3, c("white", 6))
    cv.p(27, 3, c("glass", 5))  # cyan nav strobe
    cv.hline(19, 28, 4, c("orange", 4))
    cv.p(19, 4, c("orange", 1))
    cv.p(28, 4, c("glass", 4))
    cv.hline(20, 27, 5, c("kuro", 2))

    # Rear engine cowling (x=3..11, y=10..22) +Panoramic Cabin + Rounded Nose (x=5..45)
    body_spans = [
        (11, 4, 42),
        (12, 3, 43),
        (13, 3, 43),
        (14, 3, 44),
        (15, 3, 44),
        (16, 3, 45),
        (17, 3, 45),
        (18, 4, 45),
        (19, 4, 45),
        (20, 5, 44),
        (21, 5, 44),
        (22, 6, 43),
        (23, 7, 42),
        (24, 9, 39),
    ]
    for y, x1, x2 in body_spans:
        base_col = c("cream", 4) if y < 19 else (c("cream", 3) if y < 22 else c("cream", 2))
        cv.hline(x1, x2, y, base_col)
        cv.p(x1, y, c("kuro", 1) if x1 <= 5 else c("cream", 0))
        cv.p(x2, y, c("cream", 0) if y < 20 else c("kuro", 1))
    cv.hline(9, 39, 24, c("kuro", 1))

    # Rear metallic turbine deck (x=3..11, y=11..21)
    for y in range(11, 22):
        sh = 5 if y < 14 else (4 if y < 17 else (3 if y < 20 else 2))
        cv.hline(4, 10, y, c("steel", sh))
    cv.vline(10, 11, 21, c("steel", 1))
    # Rear exhaust grille + glowing red-amber tail light strip
    for y in (12, 14, 16):
        cv.hline(5, 8, y, c("kuro", 1))
    cv.vline(3, 14, 18, c("red", 2))
    cv.vline(4, 14, 18, c("red", 4))
    cv.p(4, 15, c("red", 5))
    cv.p(4, 17, c("orange", 5))

    # Panoramic wraparound tinted cockpit glass (y=10..16, x=12..42)
    # Side passenger window (x=12..29, y=11..16)
    for y in range(11, 17):
        x_left = 12
        x_right = 28 + (y - 11) // 2
        cv.hline(x_left, x_right, y, c("glass", 1 if y > 12 else 0))
    cv.hline(12, 28, 11, c("glass", 0))
    # Interior warm amber headrests visible inside cabin
    cv.rect(15, 13, 17, 15, c("orange", 2))
    cv.hline(15, 16, 13, c("orange", 4))
    cv.rect(22, 13, 24, 15, c("orange", 2))
    cv.hline(22, 23, 13, c("orange", 4))
    # Crisp 45-degree specular glass reflections
    for d in range(5):
        cv.p(14 + d, 16 - d, c("glass", 5))
        cv.p(15 + d, 16 - d, c("glass", 4))
        if d < 4:
            cv.p(20 + d, 16 - d, c("glass", 3))

    # Swept-back curved front windshield (x=30..43, y=9..16)
    for y in range(9, 17):
        xl = 29 + (y - 9) // 2
        xr = min(43, 39 + (y - 9) // 2)
        cv.hline(xl + 1, xr, y, c("glass", 2 if y < 14 else 1))
        # Cream A-pillar separating side window and front windshield
        cv.p(xl, y, c("cream", 5 if y < 13 else 3))
        cv.p(xl - 1, y, c("kuro", 2))
    # Windshield diagonal bright reflection + cyan HUD glow
    for d in range(6):
        cv.p(33 + d, 15 - d, c("glass", 6 if d in (2, 3) else 5))
        cv.p(34 + d, 15 - d, c("glass", 4))
    cv.hline(35, 38, 15, c("teal", 4))  # glowing dashboard HUD

    # Lower sculpted cream hull highlight + bold amber/checker taxi beltline
    cv.hline(12, 43, 17, c("cream", 6))  # bright sunlit shoulder crease!
    cv.hline(12, 42, 18, c("orange", 4))
    # Taxi checkered band on y=19
    for x in range(12, 41):
        cv.p(x, 19, c("yellow", 5) if (x // 2) % 2 == 0 else c("kuro", 1))
    # Passenger gullwing door seam & handle
    cv.vline(19, 17, 22, c("cream", 1))
    cv.vline(28, 17, 22, c("cream", 1))
    cv.hline(21, 23, 18, c("kuro", 1))

    # Rounded front nose headlights & air intake (x=39..45, y=17..23)
    cv.rect(42, 18, 44, 19, c("glass", 6))
    cv.p(43, 18, c("white", 6))
    cv.p(41, 19, c("yellow", 5))  # amber turn signal
    cv.rect(40, 21, 44, 22, c("kuro", 1))
    cv.hline(41, 43, 21, c("steel", 3))

    # Twin Glowing Cyan Side Hover-Thruster Nacelles (rear x=7..16, front x=29..38, y=20..24)
    for tx in (7, 29):
        cv.rect(tx, 20, tx + 8, 24, c("kuro", 2))
        cv.hline(tx + 1, tx + 7, 20, c("steel", 5))
        cv.hline(tx, tx + 8, 24, c("kuro", 0))
        cv.p(tx, 20, c("kuro", 1))
        cv.p(tx + 8, 20, c("kuro", 1))
        # Glowing cyan plasma thruster slit & core
        cv.hline(tx + 1, tx + 7, 22, c("glass", 5))
        cv.hline(tx + 2, tx + 6, 22, c("glass", 6))
        cv.p(tx + 4, 22, c("white", 6))
        cv.hline(tx + 1, tx + 7, 23, c("teal", 3))
        cv.hline(tx + 2, tx + 6, 21, c("steel", 3))

    return cv.save("sf-ogv2-street-pod-taxi.png")


# ---------------------------------------------------------------------------
# 2. sf-ogv2-street-pod-truck.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def gen_pod_truck(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(64, 32, ramps)
    c = cv.c

    # Ground hover shadow (x=4..62, y=26..30)
    cv.hline(6, 60, 26, c("kuro", 1))
    cv.hline(4, 61, 27, c("kuro", 0))
    cv.hline(4, 62, 28, c("kuro", 0))
    cv.hline(5, 61, 29, c("kuro", 0))
    cv.hline(8, 59, 30, c("kuro", 1))
    for gx in (9, 26, 48):
        cv.hline(gx, gx + 6, 28, c("glass", 1))
        cv.hline(gx + 1, gx + 5, 29, c("glass", 2))

    # Heavy chassis spine under flatbed & cab (y=22..25)
    cv.rect(6, 22, 58, 24, c("kuro", 2))
    cv.hline(6, 58, 25, c("kuro", 1))
    # Under-chassis fuel/cryo tank between rear and mid thrusters
    cv.rect(18, 22, 23, 25, c("steel", 2))
    cv.hline(19, 22, 23, c("steel", 4))

    # --- CARGO BAY & STRAPPED HAZARD-ORANGE SUPPLY PODS (x=2..41, y=5..22) ---
    # Far-side cargo bed inner rim (shows 3/4 top depth behind pods)
    cv.hline(3, 41, 12, c("steel", 1))
    cv.hline(3, 41, 13, c("steel", 2))
    cv.rect(3, 14, 41, 17, c("kuro", 2))  # recessed dark flatbed deck floor

    # Rear compact steel cryo-crate (x=4..13, y=7..17)
    # 3/4 sunlit top lid (y=7..11)
    cv.rect(4, 7, 13, 11, c("steel", 4))
    cv.hline(4, 13, 7, c("steel", 1))
    cv.hline(5, 12, 8, c("steel", 6))
    cv.hline(5, 12, 9, c("steel", 5))
    cv.vline(4, 7, 17, c("steel", 1))
    cv.vline(13, 7, 17, c("steel", 1))
    # Front face of rear crate (y=12..17)
    cv.rect(5, 12, 12, 17, c("steel", 3))
    cv.hline(5, 12, 12, c("steel", 5))
    cv.rect(7, 14, 10, 16, c("teal", 1))
    cv.hline(8, 9, 15, c("teal", 5))  # glowing teal battery cell indicator

    # Two large 3/4 beveled Hazard-Orange Supply Pods (x=15..26 and x=28..39, y=5..17)
    for px in (15, 28):
        # 3/4 Beveled Sunlit Top Lid (y=5..10, ~46% of pod height)
        cv.hline(px + 1, px + 10, 5, c("orange", 0))
        cv.hline(px, px + 11, 6, c("orange", 5))
        cv.hline(px + 1, px + 9, 6, c("yellow", 5))  # bright top-left highlight
        cv.rect(px, 7, px + 11, 10, c("orange", 4))
        cv.hline(px + 1, px + 10, 7, c("orange", 5))
        cv.vline(px, 6, 17, c("orange", 0))
        cv.vline(px + 11, 6, 17, c("orange", 0))
        # Recessed circular top hatch & cyan cryo-gauge on lid
        cv.rect(px + 3, 7, px + 7, 9, c("steel", 2))
        cv.hline(px + 4, px + 6, 8, c("steel", 4))
        cv.p(px + 8, 8, c("glass", 6))
        # Front lip highlight & vertical shaded orange face (y=11..17)
        cv.hline(px + 1, px + 10, 10, c("yellow", 4))
        cv.hline(px + 1, px + 10, 11, c("orange", 1))
        cv.rect(px + 1, 12, px + 10, 17, c("orange", 3))
        cv.rect(px + 8, 12, px + 10, 17, c("orange", 2))  # right-side shade
        # White/cream sci-fi cargo stencil badge on front
        cv.rect(px + 3, 13, px + 6, 15, c("cream", 5))
        cv.p(px + 4, 14, c("orange", 1))

        # Tie-down tension strap over top lid & down front face!
        sx = px + 5
        cv.vline(sx, 5, 17, c("kuro", 1))
        cv.vline(sx + 1, 6, 17, c("yellow", 4))
        cv.p(sx + 1, 11, c("steel", 5))  # ratchet buckle

    # Ribbed 3/4 Cargo Bed Sidewall (x=2..41, y=17..22)
    cv.hline(2, 41, 17, c("coolwhite", 4))  # sunlit top rail lip!
    cv.rect(2, 18, 41, 21, c("tile", 3))
    cv.hline(3, 40, 19, c("tile", 4))
    cv.hline(2, 41, 22, c("tile", 0))
    cv.vline(2, 17, 22, c("tile", 0))
    # Vertical structural ribs along cargo sidewall
    for rx in (3, 11, 19, 27, 35, 40):
        cv.vline(rx, 17, 21, c("steel", 5))
        cv.vline(rx + 1, 18, 21, c("tile", 1))
    # Rear tail light + amber side marker LEDs
    cv.vline(2, 19, 21, c("red", 4))
    cv.p(3, 20, c("red", 5))
    for mx in (15, 31):
        cv.p(mx, 20, c("orange", 5))

    # --- ARMORED FORWARD CAB (x=41..61, y=3..24) ---
    # Heavy vertical bulkhead seam behind cab
    cv.vline(41, 5, 24, c("kuro", 1))
    cv.vline(42, 4, 24, c("tile", 2))

    # Sunlit 3/4 Cab Roof (y=3..9, x=42..56)
    cab_roof = [
        (3, 43, 53),
        (4, 42, 55),
        (5, 42, 56),
        (6, 42, 57),
        (7, 42, 57),
        (8, 42, 58),
    ]
    for y, x1, x2 in cab_roof:
        cv.hline(x1, x2, y, c("tile", 5 if y <= 6 else 4))
        if y == 3:
            cv.hline(x1, x2, y, c("tile", 0))
        else:
            cv.p(x1, y, c("tile", 1))
            cv.p(x2, y, c("tile", 0))
    cv.hline(43, 53, 4, c("coolwhite", 5))  # bright sunlit roof bevel!
    cv.hline(43, 54, 5, c("tile", 6))
    # Roof armored air scoop + amber clearance lights
    cv.rect(45, 5, 50, 7, c("steel", 3))
    cv.hline(46, 49, 5, c("steel", 5))
    cv.hline(46, 49, 7, c("kuro", 1))
    cv.p(53, 5, c("yellow", 5))
    cv.p(55, 6, c("orange", 5))

    # Cab Mid & Lower Body (y=9..24, x=42..61)
    for y in range(9, 25):
        xr = min(61, 58 + (y - 9) // 2)
        sh = 4 if y < 17 else (3 if y < 22 else 2)
        cv.hline(42, xr, y, c("tile", sh))
        cv.p(xr, y, c("tile", 0))
    cv.hline(42, 61, 24, c("kuro", 1))

    # Side Cab Window (x=44..52, y=10..15) + Sloped Front Windshield (x=54..60, y=9..15)
    cv.rect(44, 10, 52, 15, c("glass", 1))
    cv.hline(44, 52, 10, c("glass", 0))
    # Diagonal specular streak on side window
    for d in range(5):
        cv.p(46 + d, 15 - d, c("glass", 5))
        cv.p(47 + d, 15 - d, c("glass", 3))
    # Angled windshield
    for y in range(9, 16):
        xl = 54
        xr = min(60, 57 + (y - 9) // 2)
        cv.hline(xl, xr, y, c("glass", 2))
        cv.p(53, y, c("coolwhite", 4 if y < 13 else 2))  # A-pillar
    for d in range(5):
        cv.p(55 + (d // 2), 14 - d, c("glass", 6 if d == 2 else 5))
    # Side wing mirror
    cv.rect(52, 13, 53, 15, c("kuro", 1))

    # Cab shoulder highlight, door seam, xenon headlamps & hazard bumper
    cv.hline(43, 60, 16, c("tile", 6))
    cv.vline(44, 16, 23, c("tile", 1))
    cv.vline(52, 16, 23, c("tile", 1))
    cv.hline(46, 48, 18, c("kuro", 1))  # door handle
    # Bright twin headlamps on nose
    cv.rect(58, 18, 60, 19, c("glass", 6))
    cv.p(59, 18, c("white", 6))
    cv.p(57, 19, c("orange", 5))
    # Hazard-striped front armored bumper (x=55..61, y=21..23)
    for x in range(55, 62):
        cv.p(x, 21, c("yellow", 4) if (x % 2 == 0) else c("kuro", 1))
        cv.p(x, 22, c("orange", 4) if ((x + 1) % 2 == 0) else c("kuro", 1))
    cv.hline(55, 61, 23, c("kuro", 0))

    # --- THREE HEAVY HOVER-THRUSTER PADS (rear x=7..15, mid x=25..33, cab x=46..54) ---
    for hx in (7, 25, 46):
        cv.rect(hx, 22, hx + 8, 26, c("kuro", 2))
        cv.hline(hx + 1, hx + 7, 22, c("steel", 4))
        cv.hline(hx, hx + 8, 26, c("kuro", 0))
        cv.hline(hx + 1, hx + 7, 24, c("glass", 5))
        cv.hline(hx + 2, hx + 6, 24, c("glass", 6))
        cv.p(hx + 4, 24, c("white", 6))
        cv.hline(hx + 1, hx + 7, 25, c("teal", 3))

    return cv.save("sf-ogv2-street-pod-truck.png")


# ---------------------------------------------------------------------------
# 3. sf-ogv2-street-kiosk.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def gen_kiosk(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Ground shadow (bottom-right offset, binary alpha)
    for y, x1, x2 in [(26, 6, 29), (27, 5, 30), (28, 5, 30), (29, 6, 30), (30, 8, 28)]:
        cv.hline(x1, x2, y, c("kuro", 0 if y in (27, 28, 29) else 1))

    # Rooftop transponder dome & antenna (x=20..24, y=1..3)
    cv.vline(22, 0, 2, c("steel", 4))
    cv.p(22, 0, c("glass", 6))
    cv.hline(20, 24, 2, c("teal", 4))
    cv.hline(19, 25, 3, c("steel", 2))

    # Overhanging 3/4 Curved Metallic Canopy (y=2..11, x=2..28, ~35% height)
    canopy_rows = [
        (2, 6, 24, c("coolwhite", 0)),
        (3, 4, 26, c("coolwhite", 5)),
        (4, 3, 27, c("coolwhite", 5)),
        (5, 2, 28, c("coolwhite", 4)),
        (6, 2, 28, c("coolwhite", 4)),
        (7, 2, 28, c("coolwhite", 3)),
        (8, 2, 28, c("steel", 5)),
    ]
    for y, x1, x2, col in canopy_rows:
        cv.hline(x1, x2, y, col)
        if y > 2:
            cv.p(x1, y, c("steel", 1))
            cv.p(x2, y, c("steel", 0))
    # Sunlit top-left specular bevel + curved roof panel seams
    cv.hline(6, 22, 3, c("white", 6))
    cv.hline(5, 19, 4, c("white", 5))
    cv.vline(10, 3, 7, c("coolwhite", 2))
    cv.vline(20, 3, 7, c("coolwhite", 2))
    # Right side shaded roof taper
    for y in range(4, 8):
        cv.hline(23, 27, y, c("coolwhite", 2))

    # Glowing Cyan Holo-Header Fascia (y=8..12, x=3..27)
    cv.rect(3, 8, 27, 12, c("navy", 0))
    cv.hline(3, 27, 8, c("steel", 5))
    cv.hline(3, 27, 12, c("steel", 1))
    cv.vline(2, 8, 12, c("steel", 1))
    cv.vline(28, 8, 12, c("steel", 0))
    # Glowing cyan transit holo-glyphs & amber station badge
    cv.rect(4, 9, 21, 11, c("glass", 2))
    cv.hline(5, 20, 9, c("glass", 5))
    for gx in (6, 8, 11, 13, 15, 18, 19):
        cv.p(gx, 10, c("white", 6))
    cv.hline(6, 19, 11, c("teal", 4))
    # Amber sector badge on right of header
    cv.rect(23, 9, 26, 11, c("orange", 3))
    cv.hline(24, 25, 10, c("yellow", 5))

    # Recessed Terminal Alcove & Cheek Pillars (y=13..21, x=4..26)
    # Left sunlit cheek pillar (x=4..5), right shaded cheek pillar (x=25..26)
    cv.rect(4, 13, 5, 22, c("coolwhite", 3))
    cv.vline(4, 13, 22, c("steel", 1))
    cv.vline(5, 13, 21, c("coolwhite", 5))
    cv.rect(25, 13, 26, 22, c("tile", 2))
    cv.vline(26, 13, 22, c("kuro", 1))

    # Deep recessed interior housing two lit touchscreens (x=6..24, y=13..18)
    cv.rect(6, 13, 24, 18, c("kuro", 1))
    # Left wide holographic transit map screen (x=7..16, y=14..18)
    cv.rect(7, 14, 16, 18, c("glass", 1))
    cv.hline(8, 15, 14, c("glass", 4))
    # Map route lines + amber "you are here" node
    cv.hline(8, 14, 16, c("teal", 4))
    cv.vline(11, 15, 18, c("glass", 6))
    cv.p(13, 15, c("glass", 6))
    cv.p(11, 16, c("yellow", 5))
    cv.p(8, 15, c("white", 6))  # screen specular

    # Right ticket/fare screen (x=18..23, y=14..18)
    cv.rect(18, 14, 23, 18, c("blue", 1))
    cv.hline(19, 22, 15, c("coolwhite", 5))
    cv.hline(19, 21, 16, c("glass", 5))
    cv.hline(19, 22, 17, c("orange", 4))

    # 3/4 Jutting Control Counter Ledge (y=19..21, x=5..25)
    cv.hline(5, 25, 19, c("coolwhite", 5))  # bright sunlit counter top!
    cv.hline(5, 25, 20, c("steel", 4))
    # Contactless green tap pad, keypad & ticket dispensing slot
    cv.rect(7, 19, 9, 20, c("green", 4))
    cv.p(8, 19, c("green", 5))
    cv.p(19, 19, c("yellow", 5))
    cv.p(21, 19, c("orange", 4))
    cv.hline(5, 25, 21, c("steel", 2))
    # Ticket slot with white/amber transit card peeking out!
    cv.hline(12, 16, 21, c("kuro", 0))
    cv.hline(13, 15, 21, c("white", 6))
    cv.p(14, 22, c("orange", 4))

    # Ribbed Pedestal Base (y=22..28, x=5..25)
    cv.rect(5, 22, 25, 27, c("tile", 2))
    cv.vline(5, 22, 28, c("kuro", 1))
    cv.vline(25, 22, 28, c("kuro", 0))
    # Sunlit left bevel + vertical cooling ribs
    cv.vline(6, 22, 26, c("tile", 4))
    for rx in (8, 11, 14, 17, 20, 23):
        cv.vline(rx, 23, 26, c("kuro", 1))
        cv.vline(rx + 1, 23, 26, c("tile", 3))
    # Glowing cyan courtesy floor strip + hazard toe-kick
    cv.hline(8, 22, 26, c("glass", 5))
    for x in range(6, 25):
        cv.p(x, 27, c("yellow", 4) if (x // 2) % 2 == 0 else c("kuro", 1))
    cv.hline(5, 25, 28, c("kuro", 0))

    return cv.save("sf-ogv2-street-kiosk.png")


# ---------------------------------------------------------------------------
# 4. sf-ogv2-street-market-stall-a.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def gen_market_stall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Ground shadow (x=3..30, y=26..30)
    for y, x1, x2 in [(26, 4, 29), (27, 3, 30), (28, 3, 30), (29, 4, 30), (30, 6, 29)]:
        cv.hline(x1, x2, y, c("kuro", 0 if y in (27, 28, 29) else 1))

    # Top structural header beam + power conduit (y=1..3, x=3..26)
    cv.hline(3, 26, 1, c("steel", 1))
    cv.hline(3, 26, 2, c("steel", 5))
    cv.hline(4, 18, 2, c("white", 5))
    cv.p(6, 1, c("orange", 4))
    cv.p(23, 1, c("teal", 4))

    # Ribbed Metallic-and-Teal 3/4 Sloped Canopy Roof (y=3..10, x=1..28, ~35% height)
    for y in range(3, 10):
        shift = (y - 3) // 2
        x1 = max(1, 3 - shift)
        x2 = min(28, 26 + shift)
        for x in range(x1, x2 + 1):
            band = ((x - x1) // 4) % 2
            if band == 0:
                # Colony teal corrugated rib
                sh = 5 if y == 3 else (4 if y < 6 else (3 if y < 8 else 2))
                col = c("teal", sh)
                if (x - x1) % 4 == 0:
                    col = c("teal", min(5, sh + 1))
                elif (x - x1) % 4 == 3:
                    col = c("teal", max(1, sh - 1))
            else:
                # Brushed cream/coolwhite metallic rib
                sh = 5 if y < 5 else (4 if y < 8 else 3)
                col = c("coolwhite", sh)
                if (x - x1) % 4 == 0:
                    col = c("white", 6 if y < 5 else 5)
                elif (x - x1) % 4 == 3:
                    col = c("coolwhite", 2)
            cv.p(x, y, col)
        cv.p(x1, y, c("teal", 0))
        cv.p(x2, y, c("steel", 0))

    # Warm LED Eave Strip under front lip of canopy (y=10..11, x=1..28)
    cv.hline(1, 28, 10, c("orange", 1))
    for x in range(2, 28):
        cv.p(x, 10, c("yellow", 5) if x % 3 != 0 else c("white", 6))
        cv.p(x, 11, c("orange", 4) if x % 2 == 0 else c("yellow", 4))
    cv.p(1, 10, c("kuro", 1))
    cv.p(28, 10, c("kuro", 1))
    cv.p(1, 11, c("kuro", 1))
    cv.p(28, 11, c("kuro", 1))

    # Interior shaded stall backdrop & telescoping steel struts (y=12..17)
    cv.rect(4, 12, 25, 17, c("ink", 0))
    cv.rect(2, 12, 3, 20, c("steel", 4))
    cv.vline(2, 12, 20, c("steel", 1))
    cv.rect(26, 12, 27, 20, c("steel", 2))
    cv.vline(27, 12, 20, c("kuro", 1))

    # Hanging pouches & glowing colony price board inside stall (y=12..15)
    cv.rect(6, 12, 8, 14, c("orange", 3))
    cv.p(7, 13, c("yellow", 4))
    cv.rect(10, 12, 11, 14, c("cream", 3))
    # Lit price sign on upper-right interior
    cv.rect(19, 12, 24, 14, c("navy", 1))
    cv.hline(20, 23, 13, c("yellow", 5))
    cv.p(21, 13, c("glass", 6))

    # --- 3/4 DISPLAY COUNTER TOP + GOODS (y=15..21, x=2..27) ---
    cv.rect(2, 17, 27, 20, c("steel", 4))
    cv.hline(2, 27, 16, c("steel", 2))
    cv.hline(2, 27, 21, c("coolwhite", 5))  # front sunlit counter lip

    # Cluster 1: Ration packs (x=4..9, y=15..20)
    cv.rect(4, 16, 6, 19, c("cream", 5))
    cv.hline(4, 6, 16, c("white", 6))
    cv.p(5, 18, c("red", 4))
    cv.rect(7, 15, 9, 19, c("orange", 4))
    cv.hline(7, 9, 15, c("yellow", 5))
    cv.hline(7, 9, 17, c("cream", 5))
    cv.hline(4, 9, 20, c("kuro", 1))

    # Cluster 2: Glowing cyan energy cells in rack (x=11..17, y=14..20)
    cv.rect(11, 18, 17, 20, c("kuro", 1))
    for cx in (11, 14, 16):
        cv.p(cx, 14, c("steel", 5))
        cv.p(cx + 1, 14, c("steel", 3))
        cv.vline(cx, 15, 18, c("glass", 6))
        cv.vline(cx + 1, 15, 18, c("teal", 4))
        cv.p(cx, 16, c("white", 6))
        cv.p(cx, 19, c("kuro", 1))

    # Cluster 3: Hydroponic produce crate (x=19..25, y=15..20)
    cv.rect(19, 17, 25, 20, c("cedar", 3))
    cv.hline(19, 25, 20, c("cedar", 1))
    cv.vline(19, 17, 20, c("cedar", 1))
    cv.vline(25, 17, 20, c("cedar", 1))
    # Lush green hydroponic greens + bright red synth-berries
    for gx, gy, col in [
        (20, 15, c("foliage", 6)), (21, 15, c("foliage", 5)), (22, 15, c("green", 5)),
        (19, 16, c("foliage", 5)), (20, 16, c("foliage", 4)), (21, 16, c("foliage", 6)),
        (22, 16, c("foliage", 4)), (23, 16, c("red", 5)), (24, 16, c("orange", 5)),
        (20, 17, c("foliage", 3)), (21, 17, c("foliage", 4)), (23, 17, c("red", 4)),
        (24, 17, c("red", 5)), (22, 17, c("foliage", 5)),
    ]:
        cv.p(gx, gy, col)

    # --- COUNTER FRONT APRON & SIDE POWER CELL (y=22..28) ---
    cv.rect(2, 22, 26, 27, c("tile", 3))
    cv.hline(2, 26, 22, c("tile", 1))
    cv.hline(2, 26, 28, c("kuro", 0))
    cv.vline(2, 21, 28, c("tile", 0))
    cv.vline(26, 21, 28, c("kuro", 1))
    # Recessed teal panel + yellow bazaar emblem on front counter
    cv.rect(5, 23, 23, 26, c("teal", 1))
    for rx in (7, 11, 17, 21):
        cv.vline(rx, 23, 26, c("teal", 2))
    # Colony trade chevron badge in center
    cv.rect(12, 23, 16, 26, c("orange", 3))
    cv.hline(13, 15, 24, c("yellow", 5))
    cv.p(14, 25, c("white", 6))

    # Compact side power battery unit on right floor (x=27..29, y=23..28)
    cv.rect(27, 23, 29, 28, c("steel", 2))
    cv.hline(27, 29, 23, c("steel", 4))
    cv.p(28, 25, c("glass", 6))
    cv.hline(27, 29, 28, c("kuro", 0))

    return cv.save("sf-ogv2-street-market-stall-a.png")


# ---------------------------------------------------------------------------
# 5. sf-ogv2-container-stack.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def draw_container(
    cv: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    roof_h: int,
    ramp: str,
    accent_ramp: str,
    hazard: bool = True,
) -> None:
    """Draw a 3/4 corrugated sci-fi shipping container with twist-locks & ribs."""
    c = cv.c
    ry2 = y1 + roof_h - 1

    # 1. 3/4 Sunlit Corrugated Top Roof (y1 .. ry2)
    cv.rect(x1, y1, x2, ry2, c(ramp, 4))
    cv.hline(x1, x2, y1, c(ramp, 0))
    cv.vline(x1, y1, y2, c(ramp, 0))
    cv.vline(x2, y1, y2, c(ramp, 0))
    # Roof perimeter frame beam (sunlit top-left)
    cv.hline(x1 + 1, x2 - 1, y1 + 1, c(ramp, 5))
    cv.vline(x1 + 1, y1 + 1, ry2 - 1, c(ramp, 5))
    # Transverse corrugation ridges across roof interior
    for x in range(x1 + 3, x2 - 2):
        mod = (x - x1) % 3
        col = c(ramp, 5) if mod == 0 else (c(ramp, 4) if mod == 1 else c(ramp, 3))
        cv.vline(x, y1 + 2, ry2 - 1, col)
    # Bright front-top edge bevel (catches top-left light before vertical drop!)
    cv.hline(x1 + 1, x2 - 1, ry2, c("white", 5) if ramp == "coolwhite" else c(ramp, 5))

    # 4 Steel Corner Twist-Lock Castings on Roof
    for cx, cy in [(x1, y1), (x2 - 2, y1), (x1, ry2 - 1), (x2 - 2, ry2 - 1)]:
        cv.rect(cx, cy, cx + 2, cy + 1, c("steel", 5))
        cv.p(cx + 1, cy, c("kuro", 1))  # twist-lock socket hole

    # 2. Front Corrugated Vertical Wall (ry2 + 1 .. y2)
    wy1 = ry2 + 1
    cv.hline(x1 + 1, x2 - 1, wy1, c(ramp, 1))  # crisp under-eave shadow line
    cv.rect(x1 + 1, wy1 + 1, x2 - 1, y2 - 1, c(ramp, 2))
    # Vertical corrugated steel ribs
    for x in range(x1 + 3, x2 - 2):
        mod = (x - x1) % 3
        if mod == 0:
            cv.vline(x, wy1 + 1, y2 - 2, c(ramp, 4))
        elif mod == 1:
            cv.vline(x, wy1 + 1, y2 - 2, c(ramp, 3))
        else:
            cv.vline(x, wy1 + 1, y2 - 2, c(ramp, 1))
    # Heavy corner structural posts + bottom sill
    cv.vline(x1 + 1, wy1, y2 - 1, c(ramp, 4))
    cv.vline(x1 + 2, wy1, y2 - 1, c(ramp, 2))
    cv.vline(x2 - 2, wy1, y2 - 1, c(ramp, 3))
    cv.vline(x2 - 1, wy1, y2 - 1, c(ramp, 1))
    cv.hline(x1, x2, y2, c("kuro", 0))

    # Bottom corner twist-locks
    cv.rect(x1, y2 - 1, x1 + 2, y2, c("steel", 3))
    cv.rect(x2 - 2, y2 - 1, x2, y2, c("steel", 2))

    # Hazard chevron band along bottom sill
    if hazard:
        for x in range(x1 + 3, x2 - 2):
            cv.p(x, y2 - 1, c("yellow", 4) if ((x // 2) % 2 == 0) else c("kuro", 1))

    # Accent cargo stencil / telemetry plate
    mx = x1 + 4
    my = wy1 + 3
    cv.rect(mx, my, mx + 5, my + 3, c(accent_ramp, 1))
    cv.hline(mx + 1, mx + 4, my + 1, c("cream", 5))
    cv.p(mx + 4, my + 2, c("glass", 6))


def gen_container_stack(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # Stepped opaque ground shadow under both staggered base containers (y=40..46)
    for y in range(40, 45):
        cv.hline(4, 46, y, c("kuro", 0))
    cv.hline(25, 47, 45, c("kuro", 0))
    cv.hline(27, 46, 46, c("kuro", 1))
    cv.hline(6, 24, 44, c("kuro", 1))

    # 1. Base Left Container: Slate-Blue (x=2..23, y=19..42, roof_h=9 -> ~38%)
    draw_container(cv, 2, 19, 23, 42, roof_h=9, ramp="tile", accent_ramp="navy", hazard=True)

    # 2. Base Right Container: Safety-Orange, staggered 2px forward (x=24..44, y=21..44, roof_h=9)
    draw_container(cv, 24, 21, 44, 44, roof_h=9, ramp="orange", accent_ramp="kuro", hazard=True)
    # Add double cargo door locking bars on the safety-orange front container!
    cv.vline(34, 30, 43, c("kuro", 1))  # center door rubber gasket
    for bx in (31, 37):
        cv.vline(bx, 30, 43, c("steel", 5))
        cv.p(bx, 36, c("steel", 6))  # latch handle

    # Cast shadow from upper container onto BOTH base container roofs (before drawing upper container)
    for y in range(21, 27):
        for x in range(8, 24):
            if y <= 26:
                cv.p(x, y, c("tile", 1 if (x % 3 != 2) else 0))
    for y in range(22, 28):
        for x in range(24, 38):
            cv.p(x, y, c("orange", 1 if (x % 3 != 2) else 0))

    # 3. Upper Offset Container: Coolwhite/Steel & Teal Orbital Spec (x=8..35, y=2..24, roof_h=9 -> ~39%)
    draw_container(cv, 8, 2, 35, 24, roof_h=9, ramp="coolwhite", accent_ramp="teal", hazard=True)
    # Extra crisp sunlit highlight on upper roof + teal reinforced side beams + cryo telemetry pod
    cv.hline(11, 32, 3, c("white", 6))
    cv.hline(9, 34, 10, c("white", 6))
    cv.hline(11, 32, 12, c("teal", 3))
    # Recessed dark cryo-telemetry module on upper container right side (x=26..32, y=14..19)
    cv.rect(26, 14, 32, 19, c("kuro", 1))
    cv.rect(27, 15, 29, 17, c("glass", 2))
    cv.hline(27, 29, 16, c("glass", 6))
    cv.p(28, 15, c("white", 6))
    cv.p(31, 15, c("yellow", 5))
    cv.p(31, 17, c("orange", 5))
    # Bold diagonal hazard chevrons along upper container base rail (y=22..23)
    for x in range(11, 33):
        on = ((x + 0) // 2) % 2 == 0
        cv.p(x, 22, c("yellow", 5) if on else c("kuro", 1))
        cv.p(x, 23, c("orange", 4) if ((x + 1) // 2) % 2 == 0 else c("kuro", 1))

    return cv.save("sf-ogv2-container-stack.png")


# ---------------------------------------------------------------------------
# 6. sf-ogv2-vending.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def gen_vending(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # Opaque bottom-right ground shadow (x=2..15, y=27..30)
    cv.hline(3, 15, 27, c("kuro", 1))
    cv.hline(2, 15, 28, c("kuro", 0))
    cv.hline(2, 15, 29, c("kuro", 0))
    cv.hline(4, 14, 30, c("kuro", 1))

    # Main 1x2 sleek chassis (x=1..13, y=2..28)
    # 1. Beveled Sunlit Metallic 3/4 Top Panel (y=2..8, ~26% of height)
    cv.hline(2, 12, 2, c("steel", 1))
    cv.rect(1, 3, 13, 7, c("coolwhite", 4))
    cv.hline(2, 11, 3, c("white", 6))       # sunlit top-left bevel
    cv.hline(2, 11, 4, c("coolwhite", 5))
    cv.vline(1, 3, 28, c("steel", 1))
    cv.vline(13, 3, 28, c("kuro", 1))
    cv.vline(12, 4, 7, c("coolwhite", 2))   # right roof taper
    # Recessed top cryo-ventilation louver + status beacon
    cv.hline(3, 8, 5, c("steel", 2))
    cv.hline(3, 8, 6, c("steel", 3))
    cv.p(10, 5, c("glass", 6))              # glowing cyan top LED
    cv.p(11, 5, c("teal", 4))
    cv.hline(2, 12, 7, c("white", 5))       # bright front roof lip!

    # 2. Glowing Header Brow (y=8..9, x=2..12)
    cv.rect(2, 8, 12, 9, c("navy", 0))
    cv.hline(3, 8, 8, c("glass", 5))
    cv.p(4, 8, c("white", 6))
    cv.p(6, 8, c("white", 6))
    cv.p(10, 8, c("green", 5))              # READY status LED
    cv.p(11, 8, c("orange", 5))             # CRYO temp LED
    cv.hline(3, 9, 9, c("teal", 3))

    # 3. Left sunlit cheek + Right shaded side + Illuminated Display (y=10..20)
    cv.vline(2, 10, 27, c("coolwhite", 4))
    cv.vline(12, 10, 27, c("tile", 2))

    # Recessed Illuminated Glass Display Window (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("glass", 1))
    cv.hline(3, 9, 10, c("glass", 5))       # top interior LED tube!
    # Shelf 1 (y=11..13): Cyan, Orange, Pink cryo-capsules
    cv.vline(4, 11, 12, c("glass", 6))
    cv.vline(6, 11, 12, c("orange", 5))
    cv.vline(8, 11, 12, c("pink", 4))
    cv.hline(3, 9, 13, c("steel", 4))
    # Shelf 2 (y=14..16): Green, Yellow, Blue energy cans
    cv.vline(4, 14, 15, c("green", 5))
    cv.vline(6, 14, 15, c("yellow", 5))
    cv.vline(8, 14, 15, c("blue", 5))
    cv.hline(3, 9, 16, c("steel", 4))
    # Shelf 3 (y=17..19): Red, Cream, Teal ration vials
    cv.vline(4, 17, 18, c("red", 5))
    cv.vline(6, 17, 18, c("cream", 6))
    cv.vline(8, 17, 18, c("teal", 5))
    cv.hline(3, 9, 19, c("steel", 5))
    cv.hline(3, 9, 20, c("kuro", 1))
    # Crisp glass reflection pixel
    cv.p(3, 11, c("white", 6))
    cv.p(4, 12, c("white", 6))

    # Right Control & Payment Strip (x=10..11, y=10..20)
    cv.rect(10, 10, 11, 20, c("kuro", 1))
    cv.rect(10, 11, 11, 12, c("glass", 5))  # mini touch screen
    cv.p(10, 14, c("yellow", 5))
    cv.p(11, 14, c("orange", 4))
    cv.p(10, 16, c("green", 4))
    cv.p(11, 16, c("glass", 4))
    cv.hline(10, 11, 18, c("teal", 5))      # glowing card tap slot

    # 4. Lower Body & Recessed Dispensing Bay (y=21..28, x=2..12)
    cv.rect(3, 21, 11, 27, c("tile", 3))
    cv.hline(2, 12, 21, c("coolwhite", 5))  # mid waist bevel
    # Recessed dark dispensing bay (x=3..9, y=22..25)
    cv.rect(3, 22, 9, 25, c("kuro", 0))
    cv.hline(4, 8, 23, c("steel", 3))       # push-flap bar
    cv.p(5, 24, c("glass", 4))              # subtle interior pickup light
    # Bottom hazard stripe + leveling feet
    for x in range(3, 12):
        cv.p(x, 27, c("orange", 4) if (x % 2 == 0) else c("kuro", 1))
    cv.hline(1, 13, 28, c("kuro", 0))
    cv.p(2, 29, c("steel", 2))
    cv.p(12, 29, c("steel", 1))

    return cv.save("sf-ogv2-vending.png")


def main() -> None:
    ramps = load_ramps()
    outputs = [
        gen_pod_taxi(ramps),
        gen_pod_truck(ramps),
        gen_kiosk(ramps),
        gen_market_stall(ramps),
        gen_container_stack(ramps),
        gen_vending(ramps),
    ]
    for p in outputs:
        print(f"Generated: {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
