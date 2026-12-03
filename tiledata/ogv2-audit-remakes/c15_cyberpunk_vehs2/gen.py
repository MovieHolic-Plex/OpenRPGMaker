#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c15_cyberpunk_vehs2 (6 cyberpunk 3/4 vehicles & carts).

All colors strictly locked to harness/object-gen-v2/palettes/fable-city.json.
Zero pure black (#000000 == 0px), strict binary alpha (0 or 255), true 3/4 top-down geometry.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = [[CLEAR for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def poly_rows(self, row_spans: dict[int, tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for y, (x0, x1) in row_spans.items():
            self.hline(x0, x1, y, c)

    def wheel(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        hub_col: tuple[int, int, int, int],
        hub_hi: tuple[int, int, int, int],
        glow_ring: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Draw a chunky 3/4 tire with top-left tread highlight and recessed alloy/cyber hub."""
        kuro = R["kuro"]
        ink = R["ink"]
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                dist = (dx * dx) / max(1.0, (rx + 0.35) ** 2) + (dy * dy) / max(1.0, (ry + 0.35) ** 2)
                if dist <= 1.0:
                    if dist > 0.68:
                        # Outer tire tread shaded top-left -> bottom-right
                        if dx + dy < -1:
                            col = kuro[2]
                        elif dx + dy <= 1:
                            col = kuro[1]
                        else:
                            col = ink[0] if dy > 0 else kuro[0]
                    elif glow_ring is not None and dist > 0.36:
                        col = glow_ring if (dx + dy) <= 1 else kuro[1]
                    elif dist > 0.22:
                        col = hub_hi if (dx <= 0 and dy <= 0) else hub_col
                    else:
                        col = kuro[1]
                    self.set(cx + dx, cy + dy, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        out = OUT_DIR / name
        im.save(out)
        return out


# ==============================================================================
# 1. cp-ogv2-prop-maglev-car.png (112x48, 7x3)
# ==============================================================================
def gen_maglev_car() -> Path:
    c = Canvas(112, 48)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    navy = R["navy"]
    glass = R["glass"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]

    # --- Subtle maglev guideway rail & bottom-right ground shadow (y=40..46) ---
    c.hline(5, 108, 45, ink[0])
    c.hline(7, 107, 46, ink[0])
    # Guideway stator beam in 3/4 view (narrow top lip + dark side + cyan induction reflection)
    c.hline(2, 109, 41, asph[2])
    c.hline(2, 109, 42, asph[1])
    c.hline(2, 109, 43, kuro[1])
    c.hline(3, 109, 44, ink[0])
    for rx in range(8, 104, 6):
        c.hline(rx, rx + 2, 42, teal[1])
        c.set(rx + 1, 41, teal[2])

    # --- Coach silhouette row spans (aerodynamic nose on right x=90..109, tapered tail x=3..14) ---
    # Broad curved 3/4 roof spans y=5..18 (14px tall = 38% of coach body height y=5..40!)
    def nose_right(y: int) -> int:
        if y <= 6:
            return 91 + (y - 5) * 2
        if y <= 10:
            return 93 + (y - 6) * 2
        if y <= 18:
            return 101 + (y - 10) // 1
        if y <= 27:
            return min(109, 106 + (y - 18) // 2)
        if y <= 35:
            return 109 - (y - 28) // 3
        return 106 - (y - 35)

    def tail_left(y: int) -> int:
        if y <= 7:
            return 9 - (y - 5) * 2
        if y <= 14:
            return 5 - (y - 8) // 3
        if y <= 36:
            return 3
        return 4 + (y - 36)

    # --- Render broad curved silver-and-navy roof top (y=5..18) ---
    for y in range(5, 19):
        lx = tail_left(y)
        rx = nose_right(y)
        for x in range(lx, rx + 1):
            # Far outline & tapered edge outlines
            if y == 5 or x == lx or x == rx:
                col = navy[0] if y < 12 else steel[1]
            elif y == 6:
                col = navy[2]  # Far roof navy armor stripe
            elif y == 7:
                col = navy[3]
            elif y == 8:
                col = cw[2]
            elif y in (9, 10, 11):
                # Lit top-left silver deck
                col = cw[4] if x < 72 else cw[3]
            elif y in (12, 13, 14):
                col = cw[3] if x < 55 else cw[2]
            elif y == 15:
                col = navy[3] if x < 92 else cw[2]
            elif y == 16:
                col = navy[4] if x < 90 else cw[4]
            elif y == 17:
                # Specular 3/4 brow ridge where roof bends to vertical side wall!
                col = cw[5] if x < 92 else cw[4]
            else:  # y == 18
                col = steel[4] if x < 93 else navy[2]
            c.set(x, y, col)

    # Roof transverse armor panel seams
    for sx in (20, 42, 64, 86):
        for y in range(7, 17):
            c.set(sx, y, steel[3] if y < 15 else navy[1])
            c.set(sx + 1, y, cw[5] if 9 <= y <= 12 else c.get(sx + 1, y))

    # --- Roof AC Vents (2 low-profile 3/4 armored pods at x=23..38 and x=67..82) ---
    for vx0, vx1 in ((23, 38), (67, 82)):
        # Drop shadow on roof right/bottom
        c.hline(vx0 + 1, vx1 + 1, 14, steel[2])
        c.vline(vx1 + 1, 8, 14, steel[2])
        # Pod top plane (y=7..11) + front lip (y=12..13)
        c.rect(vx0, 7, vx1, 13, steel[1])
        c.hline(vx0 + 1, vx1 - 1, 7, cw[4])
        c.rect(vx0 + 1, 8, vx1 - 1, 11, cw[3])
        c.hline(vx0 + 1, vx1 - 1, 12, steel[4])
        c.hline(vx0 + 1, vx1 - 1, 13, steel[2])
        # Louvered dark AC intake slots on top plane
        for gx in range(vx0 + 3, vx1 - 2, 3):
            c.vline(gx, 8, 10, kuro[1])
            c.vline(gx + 1, 8, 10, steel[2])
        # Tiny cyan status LED on AC pod
        c.set(vx1 - 2, 12, teal[5])

    # --- Roof Pantograph / Cyber Induction Fin (x=45..61, y=2..13) ---
    # Base mount plate on roof
    c.rect(45, 8, 60, 13, kuro[2])
    c.rect(46, 9, 59, 11, steel[3])
    c.set(47, 10, teal[4])
    c.set(58, 10, teal[4])
    # Angled articulated arm rising above roof silhouette (y=2..8)
    c.line(48, 10, 53, 4, steel[4])
    c.line(49, 10, 54, 4, kuro[1])
    c.line(53, 4, 59, 7, steel[3])
    # Top collector shoe / aerodynamic fin bar (y=2..4)
    c.hline(49, 61, 3, steel[5])
    c.hline(50, 60, 2, cw[4])
    c.hline(51, 59, 4, kuro[1])
    # Copper/amber high-voltage contact strips + cyan insulator nodes
    c.hline(52, 54, 2, orange[4])
    c.hline(56, 58, 2, orange[4])
    c.set(49, 3, teal[5])
    c.set(61, 3, teal[5])

    # --- Vertical Coach Side Body, Coupler, Panoramic Windows & Nose (y=19..35) ---
    for y in range(19, 36):
        lx = tail_left(y)
        rx = nose_right(y)
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = kuro[0]
            elif y in (19, 20):
                col = navy[1] if y == 19 else navy[2]
            elif 21 <= y <= 29:
                col = steel[4] if y < 25 else steel[3]
            elif y == 30:
                col = cw[4]  # Crisp silver waist highlight
            elif y == 31:
                col = teal[4] if 8 <= x <= 104 else navy[2]  # Glowing cyber trim stripe
            elif y in (32, 33):
                col = steel[3] if y == 32 else steel[2]
            else:  # y in (34, 35)
                col = navy[1] if y == 34 else kuro[1]
            c.set(x, y, col)

    # Left rear diaphragm coupler & red tail light strip (x=2..7, y=19..35)
    c.rect(2, 21, 5, 34, kuro[1])
    c.vline(3, 22, 33, kuro[3])
    c.vline(5, 22, 33, kuro[0])
    c.vline(6, 22, 29, red[4])
    c.vline(6, 23, 26, red[5])

    # LED destination ticker above center doors (x=47..63, y=19..20)
    c.rect(47, 19, 63, 20, kuro[0])
    for tx in (49, 51, 52, 55, 57, 58, 61):
        c.set(tx, 19, teal[5] if tx < 55 else orange[4])

    # --- Panoramic Cyan-Tinted Passenger Windows (4 wide bays + center double door) ---
    def draw_window_bay(wx0: int, wx1: int, wy0: int, wy1: int) -> None:
        c.rect(wx0, wy0, wx1, wy1, glass[0])
        for wy in range(wy0 + 1, wy1):
            for wx in range(wx0 + 1, wx1):
                # Base cyan-tinted gradient + subtle interior seat silhouette at bottom
                if wy >= wy1 - 2 and (wx - wx0) % 5 in (1, 2, 3):
                    col = navy[1]
                else:
                    col = glass[2] if wy < wy0 + 4 else glass[3]
                # Crisp 45-degree sky-cyan reflections
                diag = (wx - wx0) + (wy - wy0)
                if diag in (4, 5, 11):
                    col = glass[5]
                elif diag == 6:
                    col = glass[6]
                elif diag in (3, 10, 12):
                    col = glass[4]
                c.set(wx, wy, col)
        # Top frame dark recess & bottom sill highlight
        c.hline(wx0 + 1, wx1 - 1, wy0, glass[1])
        c.hline(wx0 + 1, wx1 - 1, wy1, steel[5])

    draw_window_bay(10, 26, 21, 29)
    draw_window_bay(29, 45, 21, 29)
    draw_window_bay(65, 79, 21, 29)
    draw_window_bay(82, 93, 21, 29)

    # Center sliding transit double doors (x=48..62, y=21..35)
    c.rect(48, 21, 62, 35, kuro[1])
    c.rect(49, 21, 54, 34, steel[3])
    c.rect(56, 21, 61, 34, steel[3])
    c.vline(55, 21, 35, kuro[0])  # Center door split
    draw_window_bay(50, 54, 22, 28)
    draw_window_bay(56, 60, 22, 28)
    c.hline(50, 54, 31, teal[4])
    c.hline(56, 60, 31, teal[4])
    c.set(47, 24, yellow[4])  # Door open indicator

    # --- Slanted 3/4 Front Cab Windshield & Swept Nose Cone (x=93..109) ---
    for wy in range(13, 26):
        wx0 = 93 + max(0, (wy - 17) // 2)
        wx1 = nose_right(wy) - 1
        for wx in range(wx0, wx1 + 1):
            if wx == wx0 or wy in (13, 25):
                col = kuro[0]
            else:
                diag = (wx - 93) + (wy - 13)
                if diag in (5, 6):
                    col = glass[6]
                elif diag in (4, 7, 11):
                    col = glass[5]
                elif wy > 21:
                    col = glass[1]
                else:
                    col = glass[3]
            c.set(wx, wy, col)

    # Nose headlamp bar & aerodynamic cowling (x=99..109, y=27..35)
    c.hline(101, 108, 28, kuro[0])
    c.hline(102, 108, 29, cw[5])
    c.hline(100, 105, 30, teal[5])
    c.set(108, 29, yellow[5])
    # Hazard stripes near nose & tail
    for hx in (9, 11, 96, 98):
        c.set(hx, 33, yellow[4])
        c.set(hx + 1, 33, kuro[1])

    # --- Glowing Teal Magnetic Levitation Skirt (y=36..40) ---
    for y in range(36, 41):
        lx = tail_left(y)
        rx = nose_right(y)
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 40:
                c.set(x, y, kuro[0])
            else:
                c.set(x, y, kuro[2] if y == 36 else kuro[1])

    # Rhythmic glowing maglev flux coil bays along skirt
    for bx in (12, 28, 66, 82, 95):
        bw = 11 if bx < 90 else 7
        c.rect(bx, 36, bx + bw, 39, teal[0])
        c.hline(bx + 1, bx + bw - 1, 37, teal[4])
        c.hline(bx + 1, bx + bw - 1, 38, teal[5])
        for sx in range(bx + 2, bx + bw - 1, 3):
            c.vline(sx, 37, 38, cw[5])
        c.hline(bx + 1, bx + bw - 1, 39, teal[2])

    return c.save("cp-ogv2-prop-maglev-car.png")


# ==============================================================================
# 2. cp-ogv2-prop-cargo-trike-r.png (48x32, 3x2)
# ==============================================================================
def gen_cargo_trike() -> Path:
    c = Canvas(48, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kawara = R["kawara"]
    teal = R["teal"]
    glass = R["glass"]
    orange = R["orange"]
    yellow = R["yellow"]
    pink = R["pink"]
    red = R["red"]

    # Ground shadow (y=26..30, offset bottom-right)
    c.rect(5, 27, 45, 29, ink[0])
    c.hline(7, 46, 30, ink[0])
    c.hline(4, 44, 26, asph[0])

    # --- Open Steel Flatbed Base & Far Rim (x=2..28, y=11..23) ---
    # Far steel rail peeking behind crates (3/4 top plane of bed!)
    c.hline(3, 28, 11, steel[1])
    c.hline(3, 28, 12, steel[4])
    c.rect(3, 13, 28, 18, asph[1])  # Dark ribbed bed floor

    # --- Shipping Crate 1 (Left-Rear Tech Crate: x=4..13, y=6..18) ---
    # Top plane (y=6..10, 5px tall!)
    c.rect(4, 6, 13, 10, yellow[4])
    c.hline(4, 13, 6, orange[1])
    c.hline(5, 12, 7, yellow[5])
    c.vline(4, 6, 17, orange[1])
    c.vline(13, 6, 17, orange[0])
    # Front vertical face (y=11..17)
    c.rect(5, 11, 12, 17, orange[3])
    c.hline(5, 12, 11, yellow[4])
    c.hline(5, 12, 17, orange[1])
    # Glowing cyan shipping sticker on left crate
    c.rect(7, 13, 10, 15, teal[1])
    c.hline(8, 9, 14, teal[5])

    # --- Shipping Crate 2 (Main Heavy Polymer Container: x=13..27, y=4..18) ---
    # Broad 3/4 Top Lid (y=4..10, 7px tall!)
    c.rect(13, 4, 27, 10, kawara[5])
    c.hline(14, 26, 4, kawara[1])
    c.hline(14, 26, 5, kawara[6])
    c.vline(13, 5, 17, kawara[1])
    c.vline(27, 5, 17, kawara[0])
    # Recessed lid X/rib grooves on top surface
    c.hline(15, 25, 7, kawara[3])
    c.hline(15, 25, 8, kawara[4])
    c.set(16, 6, kawara[6])
    c.set(24, 6, kawara[6])
    # Front vertical face (y=10..17)
    c.hline(14, 26, 10, cw[4])  # Crisp top-front edge highlight
    c.rect(14, 11, 26, 17, kawara[3])
    c.hline(14, 26, 16, kawara[2])
    c.hline(14, 26, 17, kawara[1])
    for vx in (17, 20, 23):
        c.vline(vx, 12, 16, kawara[2])
    # Bright Neon-Pink & Cyan Holo Shipping Tag on front face
    c.rect(21, 12, 25, 15, pink[1])
    c.hline(22, 24, 13, pink[4])
    c.set(22, 14, pink[5])
    c.set(24, 14, cw[5])

    # --- Ratchet Cargo Straps over Top & Front of Crates (like Porter reference!) ---
    for sx in (8, 18, 24):
        top_y = 6 if sx < 13 else 4
        c.vline(sx, top_y + 1, 10, yellow[4])
        c.vline(sx, 11, 17, orange[4])
    c.line(14, 16, 18, 12, orange[4])
    c.line(18, 12, 24, 16, orange[4])

    # --- Near Steel Flatbed Drop-Gate & Undercarriage (x=2..28, y=18..24) ---
    c.hline(2, 28, 18, steel[6])  # Top rim highlight of near steel wall
    c.hline(2, 28, 19, steel[4])
    c.hline(2, 28, 20, steel[2])
    c.hline(2, 28, 21, steel[3])
    c.hline(2, 28, 22, steel[1])
    c.vline(2, 18, 22, steel[0])
    # Vertical steel gate ribs & latches
    for gx in (8, 15, 22, 27):
        c.vline(gx, 18, 22, steel[1])
        c.set(gx + 1, 19, cw[4])
    # Rear red/amber tail-light cluster on left edge
    c.vline(2, 20, 22, red[4])
    c.set(3, 21, orange[4])

    # Under-bed lithium battery pack (x=19..26, y=23..25)
    c.rect(19, 23, 26, 25, kuro[1])
    c.hline(20, 25, 24, teal[4])
    c.set(21, 24, teal[5])
    c.set(23, 24, teal[5])

    # --- Angled Front Cyber Canopy Hood & Cockpit (x=28..45, y=4..24) ---
    # Vertical cab rear bulkhead
    c.vline(28, 6, 24, kuro[0])
    c.vline(29, 5, 24, teal[2])

    # Broad 3/4 Canopy Roof Top (x=29..38, y=4..9, 6px tall!)
    for y in range(4, 10):
        rx = 36 + (y - 4) // 2
        for x in range(29, rx + 1):
            if y == 4 or x == 29 or x == rx:
                col = teal[0]
            elif y in (5, 6):
                col = teal[4] if x < 35 else teal[3]
            elif y == 7:
                col = teal[3]
            elif y == 8:
                col = teal[5]  # Roof brow highlight
            else:
                col = teal[2]
            c.set(x, y, col)
    # Amber utility beacon on canopy roof
    c.hline(32, 34, 3, orange[3])
    c.set(33, 3, yellow[5])
    c.hline(32, 34, 4, orange[4])

    # Slanted 3/4 Front Windshield (x=36..43, y=7..15)
    for y in range(7, 16):
        wx0 = 36 + (y - 7) // 3
        wx1 = 38 + (y - 7) * 2 // 3
        for x in range(wx0, wx1 + 1):
            diag = (x - 36) + (y - 7)
            if x == wx1:
                col = glass[0]
            elif diag in (3, 4):
                col = glass[6]
            elif diag in (2, 5):
                col = glass[5]
            else:
                col = glass[2]
            c.set(x, y, col)

    # Open side cockpit interior (rider seat, handlebar, glowing dash: x=30..37, y=10..17)
    c.rect(30, 10, 36, 17, kuro[1])
    # Rider backrest & cushioned seat top
    c.vline(30, 12, 16, kuro[3])
    c.hline(30, 33, 15, kuro[4])  # Seat top surface!
    c.hline(30, 33, 16, kuro[2])
    # Handlebar grip & glowing cyan HUD
    c.line(34, 12, 36, 14, steel[5])
    c.set(34, 12, orange[4])
    c.set(36, 11, teal[5])

    # Lower cab cowling & nose cone (x=29..45, y=15..23)
    for y in range(15, 24):
        rx = 44 if y < 22 else 43
        x0 = 36 if y < 18 else 29
        for x in range(x0, rx + 1):
            if x == rx or y == 23:
                col = teal[0]
            elif y == 18:
                col = teal[5]
            elif y < 18:
                col = teal[3] if x < 42 else teal[4]
            elif y in (19, 20):
                col = teal[3]
            else:
                col = teal[1]
            c.set(x, y, col)

    # Cyber twin LED headlight on nose (x=42..45, y=17..20)
    c.rect(42, 17, 45, 20, kuro[0])
    c.hline(43, 45, 18, cw[5])
    c.hline(43, 45, 19, teal[5])
    c.set(41, 20, orange[4])  # Side turn indicator

    # Wheel arch cutouts & chunky 3-wheel setup
    # Rear heavy wheel (cx=12, cy=24, rx=4, ry=4)
    c.hline(8, 16, 19, kuro[0])
    c.wheel(12, 24, 4, 4, steel[3], steel[5])
    # Front hub-drive wheel under sculpted front fender (cx=39, cy=24, rx=4, ry=4)
    c.hline(35, 43, 19, teal[4])
    c.hline(35, 43, 20, kuro[0])
    c.wheel(39, 24, 4, 4, steel[3], cw[4], glow_ring=teal[4])

    return c.save("cp-ogv2-prop-cargo-trike-r.png")


# ==============================================================================
# 3. cp-ogv2-prop-cyber-rickshaw.png (48x32, 3x2)
# ==============================================================================
def gen_cyber_rickshaw() -> Path:
    c = Canvas(48, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    red = R["red"]
    maple = R["maple"]
    pink = R["pink"]
    yellow = R["yellow"]
    orange = R["orange"]
    teal = R["teal"]
    glass = R["glass"]
    cha = R["cha"]

    # Ground shadow (y=26..30)
    c.rect(6, 27, 44, 29, ink[0])
    c.hline(8, 45, 30, ink[0])
    c.hline(5, 43, 26, asph[0])

    # --- Curved Crimson-and-Gunmetal Canopy Roof in 3/4 View (x=4..31, y=2..12) ---
    # 11px tall broad arched Neo-Tokyo canopy top!
    roof_spans = {
        2: (10, 25),
        3: (8, 28),
        4: (6, 29),
        5: (5, 30),
        6: (5, 31),
        7: (4, 31),
        8: (4, 31),
        9: (4, 31),
        10: (5, 31),
        11: (5, 31),
    }
    for y, (x0, x1) in roof_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                col = maple[0]
            elif y in (3, 4):
                col = red[4] if x < 22 else red[3]
            elif y in (5, 6):
                col = red[5] if 9 <= x <= 20 else red[3]
            elif y in (7, 8):
                col = red[3] if x < 24 else red[2]
            elif y == 9:
                col = maple[3]
            elif y == 10:
                col = yellow[4]  # Gold/brass eaves trim!
            else:  # y == 11
                col = kuro[2]  # Gunmetal eaves rail
            c.set(x, y, col)

    # Gunmetal structural ribs & solar panel across the curved roof top
    for rx in (11, 18, 25):
        for ry in range(3, 10):
            if c.get(rx, ry) != CLEAR:
                c.set(rx, ry, kuro[3] if ry < 7 else kuro[2])
    # Cyber solar skylight on rear-left roof slope (x=12..17, y=4..7)
    c.rect(12, 4, 17, 7, kuro[1])
    c.rect(13, 5, 16, 6, glass[4])
    c.set(14, 5, glass[6])

    # --- Open Passenger Cabin & Angled Velvet Bench Inside (x=5..28, y=12..23) ---
    # Far cabin wall & rear curved back shell
    c.rect(5, 12, 26, 20, kuro[0])
    c.vline(5, 11, 21, kuro[2])
    c.vline(6, 12, 20, maple[1])
    # Rear gunmetal pillar + front slim canopy stanchion
    c.vline(27, 11, 19, kuro[3])
    c.vline(28, 11, 19, kuro[1])

    # Angled plush velvet passenger bench clearly visible inside cabin!
    # Backrest (x=8..19, y=12..16) + Horizontal Seat Cushion Top (x=9..22, y=16..18)
    c.rect(8, 12, 18, 15, pink[2])
    c.hline(9, 17, 12, pink[4])  # Velvet top-edge highlight
    c.hline(9, 17, 13, pink[3])
    for tx in (11, 14, 17):
        c.set(tx, 14, pink[1])  # Tufted velvet buttons
    # Seat cushion top plane (3/4 view!)
    c.rect(9, 16, 21, 17, pink[3])
    c.hline(10, 20, 16, pink[4])
    c.hline(9, 21, 18, pink[1])
    # Cabin footboard interior
    c.rect(18, 18, 26, 20, asph[2])

    # --- Warm Glowing Neo-Tokyo Lantern Hanging Under Front Canopy Eave (x=28..31, y=11..16) ---
    c.set(29, 11, kuro[2])
    c.rect(28, 12, 31, 15, orange[3])
    c.rect(29, 12, 30, 15, yellow[5])  # Bright warm core
    c.hline(28, 31, 12, red[2])        # Top lantern cap
    c.hline(28, 31, 16, red[2])        # Bottom cap + tassel
    c.set(29, 17, orange[4])
    # Warm lantern light spill onto front stanchion
    c.vline(27, 12, 15, orange[4])

    # --- Scalloped Lower Rickshaw Side Tub (wraps around bottom of bench: x=5..28, y=18..23) ---
    for x in range(5, 29):
        top_tub = 17 if x < 12 else (19 if x < 24 else 18)
        for y in range(top_tub, 24):
            if y == top_tub:
                col = yellow[3] if x < 14 else kuro[4]
            elif y == 23:
                col = kuro[0]
            elif y == 21 and 8 <= x <= 25:
                col = teal[4]  # Cyber neon-teal accent strip on tub!
            else:
                col = red[2] if y < 21 else kuro[2]
            c.set(x, y, col)
    # Rear red tail lamp on rickshaw back
    c.vline(4, 18, 20, red[4])
    c.set(4, 19, red[5])

    # --- Motorized Front Electric Drive Unit & Rider Saddle (x=28..45, y=9..28) ---
    # Rider saddle top surface (x=28..33, y=16..18)
    c.hline(28, 32, 16, cha[5])
    c.hline(28, 33, 17, cha[3])
    c.hline(29, 33, 18, kuro[1])
    # Chassis bridge from cabin to front fork
    c.rect(28, 20, 36, 23, kuro[2])
    c.hline(29, 35, 21, steel[3])
    c.hline(30, 34, 22, teal[3])  # Electric motor battery glow

    # Staggered 3/4 Handlebars & Tinted Cyber Windscreen (x=33..41, y=8..16)
    c.set(34, 9, kuro[1])         # Far left handlebar grip (higher!)
    c.set(35, 9, orange[4])
    c.line(35, 10, 37, 14, steel[4])  # Steering stem
    c.set(35, 13, kuro[1])        # Near right grip (lower -> 3/4 depth!)
    c.set(34, 13, orange[4])
    c.set(36, 11, teal[5])        # Digital meter glow
    # Slanted glass windscreen
    c.line(37, 8, 40, 13, glass[5])
    c.line(38, 9, 41, 13, glass[6])
    c.line(36, 9, 39, 14, glass[2])

    # Front electric nose cowl & headlamp (x=36..44, y=14..20)
    c.rect(36, 14, 42, 19, kuro[2])
    c.hline(37, 42, 14, red[4])
    c.hline(37, 42, 15, red[3])
    c.rect(41, 15, 43, 17, cw[5])  # Bright LED headlamp
    c.set(43, 17, teal[5])

    # Far-side rear wheel peek (proves 3/4 depth!) + Near spoked/armored rear wheel
    c.hline(15, 19, 19, kuro[1])
    # Sculpted crimson rear fender arch
    c.hline(9, 17, 19, red[4])
    c.hline(8, 18, 20, maple[1])
    c.wheel(13, 24, 4, 4, yellow[3], yellow[5])

    # Front electric wheel unit with gunmetal/crimson fender & glowing teal hub motor
    c.hline(36, 43, 19, red[3])
    c.hline(35, 44, 20, kuro[3])
    c.wheel(39, 24, 4, 4, steel[3], cw[4], glow_ring=teal[4])

    return c.save("cp-ogv2-prop-cyber-rickshaw.png")


# ==============================================================================
# 4. cp-ogv2-prop-scooter-delivery-box.png (32x32, 2x2)
# ==============================================================================
def gen_scooter_delivery() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    glass = R["glass"]
    red = R["red"]

    # Ground shadow (y=25..29, x=4..29) + kickstand
    c.rect(5, 26, 28, 28, ink[0])
    c.hline(7, 29, 29, ink[0])
    c.hline(4, 27, 25, asph[0])

    # --- Boxy Insulated Orange Delivery Cargo Box in True 3/4 View (x=2..14, y=3..17) ---
    # Top Lid Plane (y=3..8, 6px tall!)
    c.rect(3, 3, 13, 8, orange[4])
    c.hline(3, 13, 3, orange[1])
    c.hline(4, 12, 4, orange[5])  # Bright top-left lid gleam
    c.vline(3, 4, 8, orange[2])
    c.vline(13, 4, 8, orange[1])
    # Thermal lid strap & top seam
    c.hline(4, 12, 6, orange[2])
    c.set(8, 6, kuro[2])  # Top clasp

    # 3D Box Vertical Faces: Rear-left bevel (x=2..5, shaded) + Side-right main face (x=6..14, lit)
    c.rect(2, 8, 5, 16, orange[1])
    c.rect(3, 9, 5, 15, orange[2])
    c.rect(6, 8, 14, 16, orange[3])
    c.hline(6, 13, 8, orange[5])   # Crisp front-top ridge of box!
    c.vline(2, 8, 16, orange[0])
    c.vline(14, 8, 16, orange[0])
    c.hline(2, 14, 16, kuro[1])

    # Delivery icon badge (white thermal square) + Glowing Status Strip!
    c.rect(8, 10, 11, 12, cw[5])
    c.set(9, 11, red[3])
    # Glowing cyan-green LED status strip across cargo box
    c.hline(3, 5, 14, teal[3])
    c.hline(7, 13, 14, teal[5])
    c.set(10, 14, cw[5])
    c.hline(7, 13, 13, teal[2])

    # Rear steel luggage rack & red tail light (x=3..14, y=17..19)
    c.hline(4, 14, 17, steel[4])
    c.hline(5, 14, 18, steel[2])
    c.vline(3, 17, 18, red[5])  # Tail light

    # --- Broad Visible Top Seat & Step-Through Floorboard (x=12..22, y=12..23) ---
    # Cushioned seat TOP surface (x=12..18, y=12..15 — 4px wide top plane!)
    c.hline(13, 18, 12, kuro[4])
    c.rect(12, 13, 19, 14, kuro[3])
    c.hline(12, 19, 15, kuro[1])
    # Teal rear body pod under seat (x=6..18, y=16..21)
    c.rect(7, 18, 17, 20, teal[3])
    c.hline(8, 17, 17, teal[4])
    c.hline(7, 17, 21, teal[1])
    # Step-through flat floorboard top plane (x=16..22, y=19..22)
    c.rect(16, 19, 22, 21, asph[3])
    c.hline(16, 21, 19, asph[4])  # Lit floorboard surface
    c.hline(15, 22, 22, teal[2])
    c.hline(15, 22, 23, kuro[1])
    c.set(18, 22, teal[5])        # Battery charge indicator LED

    # Kickstand jutting down at center
    c.line(16, 23, 14, 27, steel[3])

    # --- Angled Teal Front Fairing & Staggered 3/4 Handlebars (x=19..29, y=5..22) ---
    # Far-left grip (higher at y=5..6) -> digital HUD -> near-right grip (lower at y=9..10)
    c.hline(19, 20, 5, kuro[1])
    c.set(18, 5, orange[4])       # Far bar-end weight
    c.line(20, 6, 22, 9, steel[4])
    # Glowing HUD dash screen seen from above
    c.rect(21, 7, 23, 8, glass[1])
    c.set(22, 7, teal[5])
    c.set(21, 8, glass[5])
    # Near handlebar grip (lower in y -> unmistakable 3/4 angle!)
    c.hline(22, 24, 10, kuro[1])
    c.set(21, 10, orange[4])

    # Small tinted flyscreen
    c.line(23, 6, 25, 9, glass[5])
    c.line(24, 7, 26, 9, glass[3])

    # Angled Teal Front Apron / Fairing (two visible planes: shaded inner + bright 3/4 front shield)
    for y in range(9, 21):
        lx = 21 + (y - 9) // 4
        rx = min(28, 24 + (y - 9) // 2)
        for x in range(lx, rx + 1):
            if x == rx:
                col = teal[0]
            elif x >= rx - 2:
                col = teal[4] if y < 16 else teal[3]  # Front-facing shield plane
            elif x == lx:
                col = teal[2]
            else:
                col = teal[5] if y < 14 else teal[3]  # Beveled brow ridge
            c.set(x, y, col)

    # Cyber twin LED headlight inset on angled front shield (x=25..28, y=13..16)
    c.rect(25, 13, 28, 15, kuro[0])
    c.hline(26, 28, 14, cw[5])
    c.set(27, 15, teal[5])
    c.set(24, 15, yellow[4])      # Amber turn blinker

    # Wheels: Rear chunky scooter wheel + Front wheel under teal fender
    c.wheel(10, 23, 3, 3, steel[3], cw[4])
    # Curved teal front fender top
    c.hline(23, 28, 19, teal[4])
    c.hline(22, 29, 20, teal[2])
    c.wheel(25, 23, 3, 3, steel[3], cw[4], glow_ring=teal[4])

    return c.save("cp-ogv2-prop-scooter-delivery-box.png")


# ==============================================================================
# 5. cp-ogv2-prop-scooter-row-3.png (48x32, 3x2)
# ==============================================================================
def gen_scooter_row_3() -> Path:
    c = Canvas(48, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    lane = R["lane"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    red = R["red"]
    maple = R["maple"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    glass = R["glass"]
    cha = R["cha"]

    # Unified curb parking bay markings & cohesive bottom-right ground shadow (y=19..30)
    c.rect(4, 23, 45, 28, ink[0])
    c.hline(6, 46, 29, ink[0])
    c.rect(3, 20, 43, 23, asph[0])
    # Subtle cyber docking curb strip at front-right of each bay
    c.hline(6, 45, 29, asph[1])
    for dx in (13, 27, 41):
        c.hline(dx, dx + 2, 29, teal[2])
        c.set(dx + 1, 29, teal[4])
    for bx in (16, 30):
        c.line(bx, 22, bx + 2, 28, lane[0])

    def draw_angled_34_scooter(
        ox: int,
        body: list[tuple[int, int, int, int]],
        dark_outline: tuple[int, int, int, int],
        seat_top: tuple[int, int, int, int],
        seat_side: tuple[int, int, int, int],
        accent_glow: tuple[int, int, int, int],
        stripe: tuple[int, int, int, int],
    ) -> None:
        """Draw one scooter parked diagonally in true 3/4 top-down view:
        Rear tail/seat at upper-left (ox+1..ox+7, y=8..20) ->
        Floorboard (ox+5..ox+10, y=15..22) ->
        Wide V-handlebars & slanted front apron/fender at lower-right (ox+7..ox+14, y=5..27).
        """
        # 1. Rear wheel tucked under rear upper-left tail (cx=ox+4, cy=18)
        c.wheel(ox + 4, 18, 2, 3, steel[3], steel[5])

        # 2. Broad Rear Body Cowling & Tail Top (ox+1..ox+8, y=9..18)
        c.rect(ox + 1, 10, ox + 7, 16, body[3])
        c.hline(ox + 2, ox + 6, 9, body[4])     # Rear tail top surface
        c.vline(ox + 1, 10, 16, dark_outline)
        c.hline(ox + 2, ox + 7, 17, body[1])
        c.hline(ox + 2, ox + 3, 10, red[5])     # Rear LED tail light visible on top-left!

        # 3. Broad Cushioned Saddle TOP Surface (ox+2..ox+8, y=10..15 — unmistakable top view!)
        c.hline(ox + 3, ox + 7, 10, seat_top)
        c.rect(ox + 3, 11, ox + 8, 13, seat_top)
        c.hline(ox + 4, ox + 7, 11, cw[2] if seat_top == kuro[4] else cha[5])  # Specular seat top!
        c.hline(ox + 3, ox + 8, 14, seat_side)
        c.hline(ox + 4, ox + 8, 15, kuro[0])

        # 4. Open Step-Through Floorboard Deck Seen From Above (ox+5..ox+10, y=16..21)
        c.rect(ox + 5, 16, ox + 10, 20, asph[3])
        c.hline(ox + 6, ox + 9, 17, asph[4])    # Flat top deck highlight
        c.hline(ox + 5, ox + 10, 21, body[2])   # Side rocker sill
        c.hline(ox + 6, ox + 10, 22, dark_outline)
        c.set(ox + 7, 21, accent_glow)          # Side neon underglow dot
        # Kickstand
        c.line(ox + 6, 22, ox + 5, 25, steel[3])

        # 5. Front Wheel & Broad Curved 3/4 Front Fender Top (ox+9..ox+14, y=18..27)
        c.wheel(ox + 11, 24, 3, 3, steel[3], cw[4], glow_ring=accent_glow)
        # Broad rounded fender top seen from above!
        c.rect(ox + 9, 18, ox + 13, 20, body[4])
        c.hline(ox + 10, ox + 12, 18, body[5])  # Bright top fender crown
        c.hline(ox + 9, ox + 13, 21, body[2])

        # 6. Angled 3/4 Front Apron Shield & Headlamp (ox+8..ox+13, y=9..18)
        for y in range(9, 19):
            lx = ox + 8 + (y - 9) // 4
            rx = ox + 12 + (1 if y >= 13 else 0)
            for x in range(lx, rx + 1):
                if x == rx:
                    col = dark_outline
                elif x == lx:
                    col = body[2]
                elif x == lx + 2 and 11 <= y <= 16:
                    col = stripe
                else:
                    col = body[4] if y < 14 else body[3]
                c.set(x, y, col)

        # Glowing front cyber LED headlamp bar on angled nose (ox+10..ox+13, y=14..16)
        c.hline(ox + 10, ox + 12, 14, kuro[0])
        c.hline(ox + 10, ox + 12, 15, cw[5])
        c.set(ox + 11, 16, accent_glow)

        # 7. Wide V-Shaped Handlebars & Tinted Flyscreen Spanning in 3/4 Top-Down!
        # Far-right handlebar arm (higher: ox+11..ox+13, y=5..7)
        c.hline(ox + 12, ox + 13, 5, kuro[1])
        c.set(ox + 13, 5, orange[4])
        c.line(ox + 10, 8, ox + 12, 6, steel[4])
        # Near-left handlebar arm (lower: ox+6..ox+9, y=9..10 -> wide 3D V-bars!)
        c.hline(ox + 6, ox + 7, 10, kuro[1])
        c.set(ox + 6, 10, orange[4])
        c.line(ox + 8, 9, ox + 10, 8, steel[5])
        # Center digital speedometer screen + tinted flyscreen top
        c.rect(ox + 9, 7, ox + 11, 8, glass[1])
        c.set(ox + 10, 7, accent_glow)
        c.hline(ox + 10, ox + 12, 8, glass[5])

    # Scooter 1 (Left, x=2..16): Crimson sport scooter
    draw_angled_34_scooter(
        ox=2,
        body=red,
        dark_outline=maple[0],
        seat_top=kuro[4],
        seat_side=kuro[2],
        accent_glow=teal[5],
        stripe=cw[4],
    )
    # Scooter 2 (Center, x=16..30): Teal street-share scooter
    draw_angled_34_scooter(
        ox=16,
        body=teal,
        dark_outline=teal[0],
        seat_top=cha[4],
        seat_side=cha[2],
        accent_glow=yellow[5],
        stripe=cw[5],
    )
    # Scooter 3 (Right, x=30..44): Amber cruiser scooter
    draw_angled_34_scooter(
        ox=30,
        body=yellow,
        dark_outline=orange[0],
        seat_top=kuro[4],
        seat_side=kuro[2],
        accent_glow=teal[5],
        stripe=kuro[1],
    )

    return c.save("cp-ogv2-prop-scooter-row-3.png")


# ==============================================================================
# 6. cp-ogv2-prop-scrap-cyber-cart.png (32x32, 2x2)
# ==============================================================================
def gen_scrap_cyber_cart() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    asph = R["asphalt"]
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    cw = R["coolwhite"]
    cream = R["cream"]
    orange = R["orange"]
    yellow = R["yellow"]
    rooftile = R["rooftile"]
    green = R["green"]
    foliage = R["foliage"]
    glass = R["glass"]
    teal = R["teal"]
    pink = R["pink"]
    brick = R["brick"]

    # Ground shadow (y=25..30, x=4..29)
    c.rect(5, 26, 28, 29, ink[0])
    c.hline(7, 29, 30, ink[0])
    c.hline(4, 27, 25, asph[0])

    # --- Open Riveted Steel Cart Bed Frame (Far Wall & Interior Floor: x=3..25, y=6..16) ---
    # Far steel rim & dark interior recess so the open bed is unmistakable from 3/4 above!
    c.hline(4, 24, 6, steel[1])
    c.hline(4, 24, 7, steel[4])
    c.rect(4, 8, 24, 16, kuro[1])
    # Left & right angled end walls of open tub
    for y in range(7, 17):
        c.set(3, y, steel[0])
        c.set(4, y, steel[3])
        c.set(24, y, steel[3])
        c.set(25, y, steel[0])

    # --- Overflowing Cyber-Scrap Inside the Open Bed (y=3..16) ---
    # 1) Tilted Cracked CRT Monitor on left of bed (x=5..13, y=3..12)
    # 3/4 top beige/coolwhite monitor shell (y=3..6)
    c.hline(6, 12, 3, cream[1])
    c.rect(6, 4, 12, 6, cream[4])
    c.hline(7, 11, 4, cream[5])    # Lit top of CRT housing
    c.set(8, 5, cream[2])          # Cooling vent slots on CRT top
    c.set(10, 5, cream[2])
    # CRT front bezel & dark curved glass screen (x=5..13, y=6..12)
    c.rect(5, 6, 13, 12, cream[2])
    c.vline(5, 5, 12, cream[0])
    c.vline(13, 5, 12, cream[0])
    c.rect(6, 7, 12, 11, glass[0])
    c.rect(7, 7, 11, 10, glass[1])
    # Jagged crack + flickering green phosphor scanline on CRT screen!
    c.set(7, 8, glass[5])
    c.set(8, 9, cw[5])
    c.set(9, 9, glass[4])
    c.set(9, 10, glass[5])
    c.set(10, 8, green[4])
    c.set(11, 8, green[5])
    c.set(12, 11, orange[4])       # Power button LED

    # 2) Gleaming Wound Copper Coils in center-right of bed (x=14..20, y=5..13)
    for cy_off, cx_off in ((6, 15), (9, 16)):
        c.rect(cx_off, cy_off, cx_off + 4, cy_off + 3, orange[2])
        c.hline(cx_off + 1, cx_off + 3, cy_off, orange[5])      # Bright copper top gleam
        c.hline(cx_off, cx_off + 4, cy_off + 1, orange[4])
        c.set(cx_off + 2, cy_off + 1, kuro[1])                  # Hollow coil center!
        c.hline(cx_off + 1, cx_off + 3, cy_off + 2, rooftile[4])
        c.set(cx_off, cy_off, orange[1])

    # 3) Emerald Circuit Boards (PCBs) with Gold Pins & IC Chips (x=9..23, y=9..15)
    # Right angled PCB sticking up (x=19..24, y=7..14)
    c.rect(20, 7, 23, 13, foliage[3])
    c.vline(20, 7, 13, green[4])
    c.vline(24, 8, 13, foliage[0])
    c.rect(21, 9, 22, 10, kuro[1])  # Black IC chip
    c.set(21, 8, yellow[5])         # Gold trace pins
    c.set(23, 11, yellow[4])
    c.set(22, 12, yellow[5])

    # Lower foreground PCB resting in bed (x=9..16, y=12..15)
    c.rect(9, 12, 16, 15, green[2])
    c.hline(10, 15, 12, green[4])
    c.rect(11, 13, 13, 14, kuro[1])
    c.set(10, 14, yellow[5])
    c.set(14, 13, yellow[4])
    c.set(15, 14, teal[5])

    # --- Near Riveted Steel Cart Front Wall (x=3..25, y=15..22) ---
    # Bright 3/4 near-lip highlight proving open-top containment!
    c.hline(3, 25, 15, steel[6])
    c.rect(3, 16, 25, 21, steel[3])
    c.hline(4, 24, 16, steel[4])
    c.hline(4, 24, 20, steel[2])
    c.hline(3, 25, 21, steel[1])
    c.hline(4, 24, 22, kuro[0])
    # Corner angle-iron brackets & vertical center rib
    for bx in (3, 4, 14, 24, 25):
        c.vline(bx, 15, 21, steel[0] if bx in (3, 25) else ibushi[3])
    # Bright steel rivets along front plate
    for rx in (6, 12, 16, 22):
        c.set(rx, 17, cw[4])
        c.set(rx, 20, steel[4])
    # Weathered rust patch & yellow stencil hazard stripe
    c.hline(6, 8, 19, brick[4])
    c.set(7, 18, brick[3])
    c.rect(18, 18, 21, 19, yellow[4])
    c.set(19, 18, kuro[1])
    c.set(20, 19, kuro[1])

    # --- Dangling Teal & Pink Cyber Cables Spilling OVER the Near Steel Rim! ---
    # Left pink/cyan cable loop draping over y=15..19
    c.set(9, 15, pink[4])
    c.set(9, 16, pink[4])
    c.set(10, 17, pink[3])
    c.set(11, 17, pink[4])
    c.set(11, 16, pink[2])
    # Right glowing teal data cable dangling over rim at x=16..18
    c.set(17, 14, teal[4])
    c.set(17, 15, teal[5])
    c.set(17, 16, teal[4])
    c.set(16, 17, teal[5])
    c.set(16, 18, teal[3])

    # --- Tubular Steel Push Handlebar in 3/4 Perspective (x=25..30, y=8..16) ---
    # Far handle strut (higher at y=9) + near handle strut (lower at y=13) + angled grip bar
    c.line(24, 10, 28, 8, steel[4])
    c.line(25, 15, 29, 12, steel[3])
    c.line(28, 8, 30, 12, orange[4])   # Wrapped scavenger grip tape!
    c.line(27, 9, 29, 13, orange[2])

    # --- Heavy Undercarriage Axle & Chunky Scavenger Wheels (y=21..28) ---
    c.hline(7, 22, 23, kuro[2])
    # Far-side wheel peeks (1px shifted up-right)
    c.hline(10, 13, 22, kuro[1])
    c.hline(21, 24, 22, kuro[1])
    # Near chunky wheels (left cx=8, cy=25; right cx=20, cy=25)
    c.wheel(8, 25, 3, 3, steel[3], cw[4])
    c.wheel(20, 25, 3, 3, steel[3], cw[4])

    return c.save("cp-ogv2-prop-scrap-cyber-cart.png")


def main() -> None:
    paths = [
        gen_maglev_car(),
        gen_cargo_trike(),
        gen_cyber_rickshaw(),
        gen_scooter_delivery(),
        gen_scooter_row_3(),
        gen_scrap_cyber_cart(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
