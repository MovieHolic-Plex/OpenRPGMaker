#!/usr/bin/env python3
"""1-pass Carbon Medium generator for 6 Gold-standard 3/4 top-down cyberpunk vehicles.

Target batch: tiledata/ogv2-audit-remakes/c11_cyberpunk_vehs
Locked palette: harness/object-gen-v2/palettes/fable-city.json (0 pv, 0 av, 0 #000000)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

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
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def glass_fill(self, x0: int, x1: int, y: int, phase: int = 0) -> None:
        """Render crisp 3/4 diagonal sky-sheen glass along a horizontal scanline."""
        for x in range(x0, x1 + 1):
            d = (x + y + phase) % 11
            if d in (0, 1):
                col = C("glass", 6) if d == 0 else C("glass", 5)
            elif d == 2:
                col = C("glass", 4)
            elif d == 5:
                col = C("glass", 4)
            elif y <= 8:
                col = C("glass", 3)
            elif y <= 12:
                col = C("glass", 2)
            else:
                col = C("glass", 1)
            self.px(x, y, col)

    def draw_shadow(self, x0: int, x1: int, y_top: int, y_bot: int) -> None:
        """Opaque 2-tone ground contact shadow shifted 1-2px down-right."""
        for y in range(y_top, y_bot + 1):
            inset_l = 2 if y == y_bot else (1 if y == y_bot - 1 else 0)
            inset_r = 1 if y == y_bot else 0
            outer = C("asphalt", 0) if y == y_bot else C("ink", 0)
            self.hline(x0 + inset_l, x1 - inset_r, y, outer)
            if y < y_bot:
                self.hline(x0 + inset_l + 2, x1 - inset_r - 2, y, C("kuro", 0))

    def draw_wheel_car(
        self,
        cx: int,
        cy: int,
        rx: int = 4,
        ry: int = 4,
        rim_col: tuple[int, int, int, int] | None = None,
        cyan_rim: bool = False,
    ) -> None:
        """Draw 3/4 deep-set tire + wheel arch recess + metallic/alloy rim."""
        # Wheel arch housing (1px dark recess above and beside tire)
        for dy in range(-ry - 1, ry + 1):
            for dx in range(-rx - 1, rx + 2):
                dist = (dx * dx) / ((rx + 1.1) ** 2) + (dy * dy) / ((ry + 1.1) ** 2)
                if dist <= 1.0 and dy <= 1:
                    self.px(cx + dx, cy + dy, C("kuro", 0))

        # Tire rubber + 3D top-left tread highlight
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                dist = (dx * dx) / ((rx + 0.35) ** 2) + (dy * dy) / ((ry + 0.35) ** 2)
                if dist <= 1.0:
                    if dist > 0.62:
                        if dy < 0 and dx <= 1:
                            col = C("kuro", 2)
                        elif dy <= 1 and dx < 0:
                            col = C("kuro", 1)
                        else:
                            col = C("kuro", 0)
                    else:
                        # Inner hub / alloy rim
                        if cyan_rim and dist > 0.32:
                            col = C("teal", 4) if (dx + dy) <= 0 else C("teal", 2)
                        elif dx == 0 and dy == 0:
                            col = C("kuro", 1)
                        elif dx <= 0 and dy <= 0:
                            col = rim_col or C("steel", 5)
                        elif dx + dy <= 1:
                            col = C("steel", 4)
                        else:
                            col = C("steel", 2)
                    self.px(cx + dx, cy + dy, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# =============================================================================
# 1. cp-ogv2-prop-neon-coupe-r.png (64x32, 4x2 car-side)
# Sleek crimson wedge cyberpunk sports coupe in 3/4 top-down view
# =============================================================================
def gen_neon_coupe() -> None:
    cv = Canvas(64, 32)

    # Opaque ground shadow (shifted right-down for top-left light)
    cv.draw_shadow(4, 62, 25, 29)

    # --- 3/4 TOP PLANES (y = 4..16, ~38% of height: rear wing, louvered deck, roof, wedge hood) ---
    # 1A. Sunlit Cabin Roof Top (x=21..37, y=4..11) — 8px tall planar 3/4 roof
    roof_bounds = {
        4: (23, 35),
        5: (22, 37),
        6: (21, 38),
        7: (21, 39),
        8: (20, 40),
        9: (20, 41),
        10: (20, 41),
        11: (20, 40),
    }
    for y, (x0, x1) in roof_bounds.items():
        if y == 4:
            cv.hline(x0, x1, y, C("maple", 1))  # far-side crimson-tinted roof edge
        elif y == 5:
            cv.hline(x0, x1, y, C("red", 5))    # top-left sunlit catchlight
        elif y in (6, 7):
            cv.hline(x0, x1, y, C("red", 4))
        elif y == 8:
            cv.hline(x0, x1, y, C("red", 3))    # subtle longitudinal aero channel
            cv.hline(x0 + 3, x1 - 4, y, C("red", 2))
        elif y in (9, 10):
            cv.hline(x0, x1, y, C("red", 4))
        elif y == 11:
            cv.hline(x0, x1, y, C("red", 5))    # crisp near-side roof rail specular!

    # 1B. Broad Louvered Rear Engine Deck Top (x=6..21, y=6..14) — 9px tall 3/4 deck!
    for y in range(6, 15):
        x0 = 6 + max(0, 8 - y)
        x1 = 21
        # Crimson outer haunches framing dark gunmetal mid-engine louver bay
        if y == 6:
            cv.hline(x0, x1, y, C("maple", 1))
        elif y == 7:
            cv.hline(x0, x1, y, C("red", 4))
        elif y == 14:
            cv.hline(x0, x1, y, C("red", 5))  # near-side rear fender top crease
        else:
            cv.hline(x0, x1, y, C("red", 3))
            # Recessed engine louver panel in center of rear deck (y=8..13, x=9..19)
            cv.hline(9, 19, y, C("kuro", 1))
            for lx in (10, 13, 16, 18):
                cv.px(lx, y, C("kuro", 0))
                cv.px(lx + 1, y, C("steel", 2) if y < 12 else C("kuro", 2))
            # Subtle warm turbine glow peeking between central slats
            if y in (10, 11):
                cv.px(14, y, C("orange", 2))
                cv.px(17, y, C("orange", 3))

    # 1C. Elevated 3/4 Rear Wing / Spoiler (x=2..8, y=4..14)
    # Wing top blade (y=4..10) + near-side endplate (y=10..15)
    for y in range(4, 11):
        wx0 = 2 + (1 if y in (4, 10) else 0)
        wx1 = 7 + (1 if y >= 7 else 0)
        if y == 4:
            cv.hline(wx0, wx1, y, C("maple", 0))
        elif y in (5, 6):
            cv.hline(wx0, wx1, y, C("red", 5))
        elif y in (7, 8):
            cv.hline(wx0, wx1, y, C("red", 4))
        else:
            cv.hline(wx0, wx1, y, C("red", 3))
    # Spoiler struts + near endplate
    cv.rect(4, 11, 7, 14, C("maple", 2))
    cv.hline(4, 7, 11, C("red", 5))
    cv.vline(3, 10, 14, C("maple", 0))

    # 1D. Wraparound Cyan-Tinted Cockpit Glass (windshield trapezoid + side visor)
    # Windshield spans from roof front (x=36..41) down-right to cowl (x=45..50), y=5..15
    for y in range(5, 16):
        wx_l = 35 + (y - 5) // 2
        wx_r = 38 + (y - 4)
        if wx_r > 49:
            wx_r = 49
        cv.glass_fill(wx_l, wx_r, y, phase=2)
        cv.px(wx_l - 1, y, C("glass", 0))  # A-pillar seal
        cv.px(wx_r, y, C("glass", 0))      # cowl / far-pillar seal

    # Near-side wraparound cockpit window (x=21..39, y=12..16)
    for y in range(12, 17):
        sx0 = 22 + (16 - y) // 2
        sx1 = 38 + (y - 12) // 2
        if y == 16:
            cv.hline(sx0, sx1, y, C("glass", 0))
        else:
            cv.glass_fill(sx0, sx1, y, phase=5)
            # Subtle cyan HUD instrument reflection inside cockpit
            if y == 14:
                cv.px(34, y, C("teal", 4))
                cv.px(35, y, C("teal", 5))
        cv.px(sx0 - 1, y, C("kuro", 1))
        # Sleek angled B-pillar
        cv.px(28 - (y - 12) // 2, y, C("kuro", 0))

    # 1E. Broad Wedge Front Hood Top Plane (x=44..60, y=8..17) — 9px vertical depth!
    for y in range(8, 18):
        hx0 = 40 + max(0, y - 7)
        if y <= 9:
            hx0 = 42
        hx1 = 54 + min(6, (y - 7))
        if y == 8:
            cv.hline(hx0, hx1, y, C("maple", 1))  # far-side front fender outline
        elif y == 9:
            cv.hline(hx0, hx1, y, C("red", 4))    # far-side raised fender crest
        elif y in (10, 11, 12, 13, 14):
            cv.hline(hx0, hx1, y, C("red", 4) if y <= 12 else C("red", 3))
            # Recessed gunmetal NACA hood vent & cyber power-bulge seam
            if 11 <= y <= 13:
                cv.hline(50, 55, y, C("kuro", 1) if y == 12 else C("kuro", 2))
                cv.px(50, y, C("maple", 1))
        elif y in (15, 16):
            cv.hline(hx0, hx1, y, C("red", 4))
        elif y == 17:
            cv.hline(hx0, hx1, y, C("red", 5))    # crisp near-side wedge fender highlight!

    # Re-stamp windshield cleanly over hood seam so cowl junction is razor-sharp
    for y in range(8, 16):
        wx_l = 36 + (y - 5) // 2
        wx_r = 38 + (y - 4)
        if wx_r > 49:
            wx_r = 49
        cv.glass_fill(wx_l, wx_r - 1, y, phase=2)
        cv.px(wx_r, y, C("glass", 0))
    # Side mirror in crimson
    cv.px(38, 15, C("maple", 0))
    cv.px(39, 15, C("red", 5))
    cv.px(39, 16, C("red", 3))

    # --- NEAR-SIDE VERTICAL FLANK, NOSE & REAR FASCIA (y = 15..25) ---
    for y in range(15, 25):
        x0 = 4 if y <= 22 else 5
        x1 = 61 if y >= 18 else (59 + (y - 15))
        for x in range(x0, x1 + 1):
            # Only fill below top planes / cockpit
            if y <= 16 and x >= 21:
                continue
            if y == 15 and x <= 20:
                col = C("red", 5)  # rear quarter shoulder highlight
            elif y == 17 and 20 <= x <= 44:
                col = C("red", 5)  # door beltline highlight
            elif y <= 19:
                col = C("red", 3)
            elif y <= 21:
                col = C("red", 2)
            elif y == 22:
                col = C("maple", 2)
            else:
                # Dark gunmetal lower aero sideskirt & front/rear diffuser (y=23..24)
                col = C("kuro", 2) if y == 23 else C("kuro", 1)
            cv.px(x, y, col)

    # Outlines on vertical rear & nose edges (material-tinted, ZERO #000000)
    cv.vline(3, 14, 23, C("maple", 0))
    cv.vline(61, 18, 23, C("maple", 0))
    cv.hline(5, 60, 24, C("kuro", 0))

    # Sculpted side air-intake scoop behind door (x=22..26, y=18..22)
    for y in range(18, 23):
        cv.px(22, y, C("maple", 0))
        cv.px(23, y, C("kuro", 0))
        cv.px(24, y, C("kuro", 1))
        cv.px(25, y, C("maple", 1))
    # Door panel seam + flush cyber handle
    cv.vline(39, 17, 22, C("maple", 1))
    cv.hline(30, 32, 18, C("kuro", 1))
    cv.px(31, 18, C("steel", 4))

    # Restrained cyan aero-skirt micro-strip (3px, nestled in dark skirt)
    cv.hline(31, 35, 23, C("teal", 4))
    cv.px(33, 23, C("teal", 5))

    # Rear cyber tail-light bar (left rear x=3..6, y=15..18)
    cv.rect(3, 15, 5, 17, C("red", 5))
    cv.px(4, 16, C("orange", 5))
    cv.rect(3, 21, 5, 23, C("kuro", 1))
    cv.px(4, 22, C("steel", 4))  # twin exhaust tip

    # Glowing amber wedge quad-slit headlights on right 3/4 nose (x=56..61, y=16..20)
    cv.rect(56, 17, 60, 19, C("kuro", 0))
    cv.hline(57, 60, 18, C("orange", 4))
    cv.px(58, 18, C("yellow", 5))
    cv.px(59, 18, C("yellow", 5))
    # Far-side nose corner amber slit peeking at top-right of hood (3/4 cue!)
    cv.hline(58, 60, 14, C("orange", 3))
    cv.px(59, 14, C("yellow", 5))
    # Front splitter lip
    cv.hline(56, 62, 23, C("kuro", 2))
    cv.hline(57, 62, 24, C("kuro", 0))

    # Wide performance wheels + alloy rims
    cv.draw_wheel_car(14, 23, rx=4, ry=4, rim_col=C("steel", 5))
    cv.draw_wheel_car(48, 23, rx=4, ry=4, rim_col=C("steel", 5))

    cv.save(OUT_DIR / "cp-ogv2-prop-neon-coupe-r.png")


# =============================================================================
# 2. cp-ogv2-prop-cyber-taxi-r.png (64x32, 4x2 car-side)
# Futuristic yellow-and-slate cyberpunk combat cab in 3/4 top-down view
# =============================================================================
def gen_cyber_taxi() -> None:
    cv = Canvas(64, 32)
    cv.draw_shadow(4, 62, 25, 29)

    # --- 3/4 TOP PLANES: Broad yellow roof (y=4..11), rear trunk top (y=7..14), vented hood (y=8..16) ---
    # 2A. Broad Roof Top (x=16..40, y=4..11) — 8px tall planar taxi roof
    for y in range(4, 12):
        x0 = 18 - min(2, y - 4)
        x1 = 38 + min(3, (y - 4) // 2)
        if y == 4:
            cv.hline(x0, x1, y, C("yellow", 0))  # dark ochre-brown outline
        elif y == 5:
            cv.hline(x0, x1, y, C("yellow", 5))  # sunlit far-left catchlight
        elif y in (6, 7, 8, 9, 10):
            cv.hline(x0, x1, y, C("yellow", 4))
            # Subtle armored roof ribs
            if y in (7, 9):
                cv.hline(x0 + 2, x1 - 3, y, C("yellow", 3))
        elif y == 11:
            cv.hline(x0, x1, y, C("yellow", 5))  # crisp near-side roof shoulder!

    # 2B. Glowing Cyan Holo-Taxi Dome mounted ON center of roof (x=24..34, y=2..8)
    # Dark slate mounting plinth sitting inside yellow roof plane (y=6..8)
    cv.rect(24, 6, 34, 8, C("kawara", 1))
    cv.hline(25, 33, 8, C("kawara", 0))
    # Glowing cyan holo-sign prism (y=2..6)
    cv.hline(25, 33, 2, C("teal", 2))
    cv.rect(24, 3, 34, 5, C("teal", 4))
    cv.hline(25, 33, 3, C("glass", 6))
    # Tiny crisp dark/bright holo glyph bars suggesting "TAXI"
    for gx in (26, 28, 30, 32):
        cv.vline(gx, 4, 5, C("teal", 5))
        cv.px(gx + 1, 5, C("teal", 1))

    # 2C. Armored Rear Trunk Deck Top (x=5..16, y=7..14)
    for y in range(7, 15):
        tx0 = 5 + max(0, 9 - y)
        tx1 = 16
        if y == 7:
            cv.hline(tx0, tx1, y, C("yellow", 0))
        elif y == 8:
            cv.hline(tx0, tx1, y, C("yellow", 4))
        elif y == 14:
            cv.hline(tx0, tx1, y, C("yellow", 5))
        else:
            cv.hline(tx0, tx1, y, C("yellow", 3))
            # Slate tactical battery pack / trunk louver on deck
            if 9 <= y <= 12:
                cv.hline(8, 13, y, C("kawara", 2) if y < 11 else C("kawara", 1))
    # Short stub comms aerial on left roof corner
    cv.vline(17, 2, 5, C("kawara", 3))
    cv.px(17, 2, C("teal", 5))

    # 2D. 3/4 Windshield + Armored Passenger Side Windows
    for y in range(5, 16):
        wx_l = 39 + (y - 5) // 2
        wx_r = 41 + (y - 4)
        if wx_r > 50:
            wx_r = 50
        cv.glass_fill(wx_l, wx_r, y, phase=1)
        cv.px(wx_l - 1, y, C("glass", 0))
        cv.px(wx_r, y, C("glass", 0))

    # Side windows (rear passenger x=18..28, front driver x=30..41, y=12..16)
    for y in range(12, 17):
        if y == 16:
            cv.hline(18, 42, y, C("kawara", 0))
        else:
            cv.glass_fill(18, 27, y, phase=3)
            cv.glass_fill(30, 41 + (y - 12) // 2, y, phase=6)
            # Combat Cab ballistic horizontal window bar on rear window
            if y == 14:
                cv.hline(18, 27, y, C("kawara", 2))
        cv.px(17, y, C("kawara", 1))
        cv.px(28, y, C("kawara", 0))
        cv.px(29, y, C("kawara", 2))  # thick armored B-pillar

    # 2E. Angular Hood Top with Twin Heat Vents (x=45..60, y=8..16) — 9px depth!
    for y in range(8, 17):
        hx0 = 43 + max(0, y - 8)
        hx1 = 55 + min(5, y - 8)
        if y == 8:
            cv.hline(hx0, hx1, y, C("yellow", 0))
        elif y == 9:
            cv.hline(hx0, hx1, y, C("yellow", 4))
        elif y == 16:
            cv.hline(hx0, hx1, y, C("yellow", 5))  # bright hood shoulder highlight
        else:
            cv.hline(hx0, hx1, y, C("yellow", 4) if y <= 13 else C("yellow", 3))
            # Angular twin slate hood vents (x=50..56, y=10..14)
            if y in (10, 11):
                cv.hline(50, 55, y, C("kuro", 1))
                cv.px(52, y, C("kawara", 3))
            elif y in (13, 14):
                cv.hline(51, 56, y, C("kuro", 1))
                cv.px(53, y, C("kawara", 3))

    # Re-stamp clean windshield cowl edge
    for y in range(8, 16):
        wx_l = 39 + (y - 5) // 2
        wx_r = 41 + (y - 4)
        if wx_r > 50:
            wx_r = 50
        cv.glass_fill(wx_l, wx_r - 1, y, phase=1)
        cv.px(wx_r, y, C("glass", 0))

    # Side mirror
    cv.px(41, 15, C("yellow", 0))
    cv.px(42, 15, C("yellow", 5))

    # --- NEAR-SIDE VERTICAL FLANK, CHECKERED STRIPE & ARMORED SLATE BUMPER (y=15..25) ---
    for y in range(15, 25):
        for x in range(4, 61):
            if y <= 16 and x >= 17:
                continue
            if y in (15, 16):
                col = C("yellow", 3)
            elif y in (17, 18):
                # Yellow beltline hosting checkered taxi stripe
                col = C("yellow", 3) if y == 17 else C("yellow", 2)
            elif y in (19, 20):
                col = C("yellow", 2) if y == 19 else C("orange", 2)
            else:
                # Slate combat cladding & lower armor (y=21..24)
                if y == 21:
                    col = C("kawara", 3)
                elif y == 22:
                    col = C("kawara", 2)
                elif y == 23:
                    col = C("kawara", 1)
                else:
                    col = C("kuro", 0)
            cv.px(x, y, col)

    # Classic 2-row high-contrast checkered taxi stripe (x=15..45, y=17..18)
    for x in range(15, 46):
        blk = ((x - 15) // 2) % 2 == 0
        c_top = C("kuro", 0) if blk else C("white", 5)
        c_bot = C("white", 5) if blk else C("kuro", 0)
        cv.px(x, 17, c_top)
        cv.px(x, 18, c_bot)

    # Door seams + bolted slate armor plates
    cv.vline(17, 17, 22, C("yellow", 0))
    cv.vline(29, 17, 22, C("yellow", 0))
    cv.vline(42, 17, 22, C("yellow", 0))
    for rx in (20, 26, 33, 39):
        cv.px(rx, 21, C("kawara", 5))

    # Rear tail lamps & slate rear bumper (x=3..6, y=15..24)
    cv.vline(3, 14, 23, C("kuro", 0))
    cv.rect(4, 15, 5, 17, C("red", 4))
    cv.px(4, 16, C("orange", 5))
    cv.rect(3, 20, 6, 24, C("kawara", 1))
    cv.hline(3, 6, 20, C("kawara", 3))

    # Heavy Armored Front Push-Bumper / Combat Bullbar (x=57..62, y=16..24)
    cv.rect(56, 17, 60, 19, C("kuro", 0))
    cv.hline(57, 60, 17, C("glass", 6))    # crisp white-cyan main headlight
    cv.hline(57, 59, 18, C("yellow", 5))   # amber fog bar below
    # Armored ram bumper protruding right (x=58..62, y=19..24)
    cv.rect(58, 19, 62, 24, C("kawara", 2))
    cv.hline(58, 62, 19, C("kawara", 4))   # top edge of push bumper!
    cv.vline(62, 19, 24, C("kuro", 0))
    cv.hline(58, 62, 24, C("kuro", 0))
    cv.px(60, 21, C("orange", 4))          # bumper hazard pip

    # Wheels
    cv.draw_wheel_car(13, 23, rx=4, ry=4, rim_col=C("kawara", 5))
    cv.draw_wheel_car(48, 23, rx=4, ry=4, rim_col=C("kawara", 5))

    cv.save(OUT_DIR / "cp-ogv2-prop-cyber-taxi-r.png")


# =============================================================================
# 3. cp-ogv2-prop-spinner-police-r.png (64x32, 4x2 car-side)
# NCPD hover-spinner police cruiser in 3/4 top-down view
# =============================================================================
def gen_spinner_police() -> None:
    cv = Canvas(64, 32)

    # Detached hover ground shadow (y=27..30) + subtle dark-teal thruster reflection
    cv.draw_shadow(5, 60, 27, 30)
    cv.hline(10, 17, 27, C("teal", 0))
    cv.hline(46, 55, 27, C("teal", 0))
    cv.hline(12, 15, 28, C("teal", 1))
    cv.hline(48, 53, 28, C("teal", 1))

    # --- 3/4 TOP PLANES: Wide white/navy roof (y=4..11), rear vector deck, twin forward spinner pods ---
    # 3A. Wide Roof Top (x=18..39, y=4..11) — 8px tall NCPD white roof framed by navy rails
    for y in range(4, 12):
        x0 = 18 - (1 if y >= 7 else 0)
        x1 = 37 + (y - 4) // 2
        if y == 4:
            cv.hline(x0, x1, y, C("navy", 0))
        elif y == 5:
            cv.hline(x0, x1, y, C("navy", 3))  # far-side navy rail
        elif y in (6, 7, 8, 9):
            cv.hline(x0, x1, y, C("coolwhite", 4) if y >= 8 else C("coolwhite", 5))
            cv.px(x0, y, C("navy", 2))
            cv.px(x1, y, C("navy", 2))
        elif y == 10:
            cv.hline(x0, x1, y, C("coolwhite", 5))
        elif y == 11:
            cv.hline(x0, x1, y, C("navy", 4))  # crisp near-side navy roof rail

    # 3B. Roof Red/Cyan Aero Strobe Lightbar (x=24..34, y=2..8, tilted across 3/4 roof!)
    cv.rect(24, 3, 33, 8, C("kuro", 0))
    # Far half (y=3..5): crimson police strobe
    cv.rect(25, 3, 31, 5, C("red", 4))
    cv.hline(26, 30, 3, C("red", 5))
    # Near half (y=6..8): cyan/ice strobe
    cv.rect(26, 6, 33, 8, C("teal", 4))
    cv.hline(27, 32, 6, C("glass", 6))
    cv.px(29, 7, C("teal", 5))

    # 3C. Rear Vector-Thruster Deck & Twin Tailfins (x=3..18, y=5..14)
    for y in range(5, 15):
        rx0 = 3 + max(0, 7 - y)
        rx1 = 18
        if y == 5:
            cv.hline(rx0, 12, y, C("navy", 0))  # far tailfin crest
        elif y == 6:
            cv.hline(rx0, rx1, y, C("navy", 4))
        elif y == 14:
            cv.hline(rx0, rx1, y, C("navy", 5))  # near tailfin ridge highlight!
        else:
            cv.hline(rx0, rx1, y, C("navy", 3) if y <= 10 else C("navy", 2))
            # Recessed top rear vector-fan louver bay (x=7..15, y=8..12)
            if 8 <= y <= 12:
                cv.hline(7, 15, y, C("kuro", 1))
                for vx in (8, 10, 12, 14):
                    cv.px(vx, y, C("kuro", 0))
                if y == 10:
                    cv.hline(9, 13, y, C("teal", 4))  # internal cyan thruster glow!

    # 3D. Angled Fighter-Canopy Windshield & Side Glass (x=37..50, y=5..15)
    for y in range(5, 16):
        wx_l = 37 + (y - 5) // 2
        wx_r = 40 + (y - 4)
        if wx_r > 50:
            wx_r = 50
        cv.glass_fill(wx_l, wx_r, y, phase=0)
        cv.px(wx_l - 1, y, C("navy", 0))
        cv.px(wx_r, y, C("navy", 0))
        # Central armored spinner canopy spine
        if 7 <= y <= 13:
            cv.px((wx_l + wx_r) // 2, y, C("navy", 1))

    # Side armored canopy glass (x=19..40, y=12..16)
    for y in range(12, 17):
        if y == 16:
            cv.hline(19, 41, y, C("navy", 0))
        else:
            cv.glass_fill(19, 28, y, phase=4)
            cv.glass_fill(30, 40 + (y - 12) // 2, y, phase=7)
        cv.px(18, y, C("navy", 1))
        cv.px(29, y, C("navy", 1))

    # 3E. Twin Forward Hover-Spinner Pods (Blade Runner bifurcated 3/4 nose!)
    # Far-side nose pod top (x=46..60, y=8..12)
    for y in range(8, 13):
        fx0 = 45 + (y - 8)
        fx1 = 57 + min(4, y - 8)
        if y == 8:
            cv.hline(fx0, fx1, y, C("navy", 0))
        elif y == 9:
            cv.hline(fx0, fx1, y, C("navy", 4))
        elif y == 10:
            cv.hline(fx0, fx1, y, C("navy", 3))
            # Far turbine top slot
            cv.hline(51, 56, y, C("kuro", 0))
            cv.px(53, y, C("teal", 3))
        else:
            cv.hline(fx0, fx1, y, C("navy", 1))  # channel gap between twin pods

    # Near-side forward hover-thruster pod top (x=43..62, y=13..18) — shows elliptical fan intake!
    for y in range(13, 19):
        nx0 = 43
        nx1 = 59 + min(3, y - 13)
        if y == 13:
            cv.hline(nx0, nx1, y, C("navy", 4))
        elif y == 18:
            cv.hline(nx0, nx1, y, C("navy", 5))  # bright pod shoulder bevel
        else:
            cv.hline(nx0, nx1, y, C("navy", 3))
            # Recessed top hover-fan turbine intake (x=47..56, y=14..17)
            if 14 <= y <= 17:
                cv.hline(47, 56, y, C("kuro", 0))
                cv.hline(48, 55, y, C("kuro", 2) if y in (14, 17) else C("teal", 3))
                if y in (15, 16):
                    cv.hline(50, 53, y, C("teal", 5))
                    cv.px(51, y, C("glass", 6))  # bright rotor core!

    # Re-stamp clean canopy nose junction
    for y in range(8, 15):
        wx_l = 37 + (y - 5) // 2
        wx_r = 40 + (y - 4)
        if wx_r > 49:
            wx_r = 49
        cv.glass_fill(wx_l, wx_r - 1, y, phase=0)
        cv.px(wx_r, y, C("navy", 0))

    # --- NEAR-SIDE HULL: White NCPD Door + Recessed Rear & Front Hover Skirts (y=15..24) ---
    for y in range(15, 25):
        for x in range(3, 62):
            if y <= 16 and x >= 18:
                continue
            if y <= 18 and x >= 43:
                continue
            # White NCPD high-contrast door section (x=21..41, y=17..22)
            if 21 <= x <= 41 and 17 <= y <= 22:
                if y == 17:
                    col = C("coolwhite", 5)
                elif y <= 20:
                    col = C("coolwhite", 4)
                else:
                    col = C("coolwhite", 2)
            else:
                # Matte navy armored front/rear hover shrouds
                if y <= 18:
                    col = C("navy", 3)
                elif y <= 20:
                    col = C("navy", 2)
                elif y <= 22:
                    col = C("navy", 1)
                else:
                    col = C("kuro", 1) if y == 23 else C("navy", 0)
            cv.px(x, y, col)

    # NCPD door badge + crisp navy stripe
    cv.px(26, 19, C("yellow", 4))
    cv.px(26, 20, C("yellow", 3))
    cv.hline(30, 38, 19, C("navy", 2))
    cv.vline(21, 17, 23, C("navy", 0))
    cv.vline(41, 17, 23, C("navy", 0))

    # Recessed Rear & Front Hover-Thruster Ducts on lower hull with restrained cyan underglow!
    # Rear thruster duct (x=8..18, y=20..25)
    cv.rect(8, 20, 18, 24, C("kuro", 0))
    cv.rect(9, 21, 17, 23, C("kuro", 2))
    for vx in (10, 12, 14, 16):
        cv.vline(vx, 21, 23, C("steel", 3))
    cv.hline(10, 16, 24, C("teal", 4))
    cv.hline(12, 14, 24, C("teal", 5))

    # Front thruster duct (x=45..57, y=20..25)
    cv.rect(45, 20, 57, 24, C("kuro", 0))
    cv.rect(46, 21, 56, 23, C("kuro", 2))
    for vx in (47, 49, 51, 53, 55):
        cv.vline(vx, 21, 23, C("steel", 3))
    cv.hline(47, 55, 24, C("teal", 4))
    cv.hline(49, 53, 24, C("teal", 5))

    # Nose pursuit headlights & rear red beacon
    cv.vline(62, 17, 22, C("navy", 0))
    cv.hline(59, 61, 19, C("glass", 6))
    cv.px(60, 20, C("orange", 4))
    cv.vline(3, 14, 22, C("navy", 0))
    cv.rect(4, 15, 5, 17, C("red", 5))

    cv.save(OUT_DIR / "cp-ogv2-prop-spinner-police-r.png")


# =============================================================================
# 4. cp-ogv2-prop-trauma-van-r.png (80x32, 5x2 truck-side)
# Armored white-and-teal medical Trauma Response van in 3/4 top-down view
# =============================================================================
def gen_trauma_van() -> None:
    cv = Canvas(80, 32)
    cv.draw_shadow(4, 78, 26, 30)

    # --- 3/4 TOP PLANES: Broad 10px tall roof top (x=4..59, y=3..12) + sloped cab hood (x=66..76) ---
    # 4A. Broad Armored White Roof Top (x=4..59, y=3..12) — matches mc-prop-kr-porter-blue-r scale!
    for y in range(3, 13):
        x0 = 5 if y in (3, 4) else 4
        x1 = 56 + min(3, (y - 3) // 2)
        if y == 3:
            cv.hline(x0, x1, y, C("coolwhite", 0))  # far-side slate-white outline
        elif y == 4:
            cv.hline(x0, x1, y, C("white", 6))      # sunlit far-left catchlight
        elif y == 12:
            cv.hline(x0, x1, y, C("white", 6))      # crisp near-side roof shoulder!
        else:
            cv.hline(x0, x1, y, C("coolwhite", 5) if y <= 8 else C("coolwhite", 4))
            # Structural roof ribs across medical bay
            for rx in (19, 37, 49):
                cv.px(rx, y, C("coolwhite", 3))

    # 4B. Bold Crimson Medical Cross painted onto 3/4 Roof Top (x=24..34, y=5..10)
    # Horizontal bar (x=24..34, y=7..8) + Foreshortened vertical bar (x=28..30, y=5..10)
    cv.rect(24, 7, 34, 8, C("red", 3))
    cv.rect(28, 5, 30, 10, C("red", 3))
    cv.hline(25, 33, 7, C("red", 4))
    cv.vline(29, 5, 9, C("red", 4))

    # 4C. Roof Satellite Comms Dish (x=9..16, y=2..9) & HVAC Pod (x=40..47, y=5..9)
    # Comms dish oval in 3/4
    cv.rect(10, 4, 15, 8, C("coolwhite", 2))
    cv.rect(9, 3, 15, 7, C("white", 5))
    cv.hline(10, 14, 3, C("white", 6))
    cv.hline(10, 14, 7, C("coolwhite", 1))
    cv.px(12, 5, C("steel", 3))
    cv.line(12, 5, 15, 2, C("steel", 4))  # dish feed horn pointing up-right
    cv.px(15, 2, C("teal", 4))

    # Armored HVAC / Trauma life-support roof unit (x=40..47, y=5..9)
    cv.rect(40, 5, 47, 9, C("coolwhite", 2))
    cv.hline(40, 47, 5, C("white", 5))
    for vx in (41, 43, 45):
        cv.vline(vx, 6, 8, C("kuro", 2))

    # 4D. Front Roof Emergency Beacon Bar (x=53..59, y=2..11, spanning 3/4 roof width!)
    cv.rect(53, 2, 57, 11, C("kuro", 1))
    cv.rect(54, 2, 56, 5, C("red", 4))     # far beacon: crimson
    cv.px(55, 3, C("red", 5))
    cv.rect(54, 6, 56, 7, C("white", 6))   # center strobe: white
    cv.rect(54, 8, 57, 11, C("teal", 4))   # near beacon: trauma teal/cyan
    cv.px(55, 9, C("teal", 5))

    # 4E. Armored Cab Windshield, Side Window & Sloped Teal/White Hood (x=57..77, y=5..17)
    for y in range(5, 16):
        wx_l = 58 + (y - 5) // 2
        wx_r = 60 + (y - 4)
        if wx_r > 69:
            wx_r = 69
        cv.glass_fill(wx_l, wx_r, y, phase=2)
        cv.px(wx_l - 1, y, C("kuro", 1))
        cv.px(wx_r, y, C("kuro", 0))

    # Cab side window (x=51..61, y=13..17)
    for y in range(13, 18):
        if y == 17:
            cv.hline(51, 62, y, C("kuro", 1))
        else:
            cv.glass_fill(51, 60 + (y - 13) // 2, y, phase=5)
        cv.px(50, y, C("coolwhite", 1))

    # Sloped Armored Hood Top (x=66..76, y=10..17) — 7px tall 3/4 nose deck!
    for y in range(10, 18):
        hx0 = 65 + max(0, y - 11)
        hx1 = 73 + min(3, (y - 10) // 2)
        if y == 10:
            cv.hline(hx0, hx1, y, C("teal", 0))
        elif y in (11, 12):
            cv.hline(hx0, hx1, y, C("teal", 4))     # trauma teal nose hood stripe
        elif y in (13, 14, 15, 16):
            cv.hline(hx0, hx1, y, C("coolwhite", 5) if y <= 14 else C("teal", 3))
        elif y == 17:
            cv.hline(hx0, hx1, y, C("white", 6))    # crisp cab nose shoulder!

    # Re-stamp clean windshield over hood edge
    for y in range(10, 16):
        wx_l = 58 + (y - 5) // 2
        wx_r = 60 + (y - 4)
        if wx_r > 69:
            wx_r = 69
        cv.glass_fill(wx_l, wx_r - 1, y, phase=2)
        cv.px(wx_r, y, C("kuro", 0))

    # Heavy armored side mirror
    cv.rect(62, 14, 63, 17, C("kuro", 1))
    cv.px(63, 15, C("steel", 4))

    # --- NEAR-SIDE HEAVY ARMORED PANELS & SLIDING BAY DOOR (x=3..77, y=13..25) ---
    for y in range(13, 26):
        for x in range(4, 77):
            if y <= 17 and x >= 50:
                continue
            if y == 13:
                col = C("coolwhite", 4)
            elif y in (14, 15, 16):
                col = C("coolwhite", 4) if y <= 15 else C("coolwhite", 3)
            elif y in (17, 18, 19):
                # Signature Trauma Response horizontal teal band!
                col = C("teal", 3) if y <= 18 else C("teal", 2)
            elif y in (20, 21):
                col = C("coolwhite", 2)
            elif y in (22, 23, 24):
                # Heavy dark-gunmetal lower ballistic skirt
                col = C("kuro", 2) if y == 22 else C("kuro", 1)
            else:
                col = C("kuro", 0)
            cv.px(x, y, col)

    # Vertical hull outlines
    cv.vline(3, 4, 24, C("coolwhite", 0))
    cv.vline(3, 18, 25, C("kuro", 0))

    # Crimson Medical Cross Emblem on left armored white flank (x=11..17, y=14..18)
    cv.rect(11, 15, 17, 16, C("red", 3))
    cv.rect(13, 14, 15, 18, C("red", 3))
    cv.px(14, 15, C("red", 5))
    # External O2 / trauma canister bay (x=20..23, y=14..20)
    cv.rect(20, 14, 23, 20, C("kuro", 1))
    cv.vline(21, 15, 19, C("teal", 4))
    cv.vline(22, 15, 19, C("teal", 2))

    # Recessed Heavy Sliding Bay Door (x=26..45, y=13..23)
    cv.vline(26, 13, 23, C("coolwhite", 0))
    cv.vline(45, 13, 23, C("coolwhite", 0))
    cv.hline(26, 45, 13, C("kuro", 1))  # upper sliding track rail
    cv.hline(26, 45, 22, C("kuro", 0))  # lower door step recess
    # Ballistic slit window inside sliding bay door (x=29..42, y=14..16)
    cv.rect(29, 14, 42, 16, C("kuro", 0))
    for y in (14, 15):
        cv.glass_fill(30, 41, y, phase=1)
    # Heavy vertical door grab handle
    cv.vline(43, 17, 20, C("kuro", 0))
    cv.px(42, 18, C("steel", 5))

    # Cab door seam + armored bullbar nose (x=72..78, y=17..25)
    cv.vline(49, 13, 23, C("coolwhite", 0))
    cv.vline(63, 18, 23, C("coolwhite", 0))
    # Dual high-output medical headlights + amber fog
    cv.rect(73, 18, 76, 20, C("kuro", 0))
    cv.hline(74, 76, 18, C("white", 6))
    cv.hline(74, 76, 19, C("teal", 5))
    cv.px(75, 20, C("orange", 4))
    # Heavy push bullbar on right nose
    cv.rect(74, 21, 78, 25, C("kuro", 2))
    cv.hline(74, 78, 21, C("steel", 4))
    cv.vline(78, 18, 25, C("kuro", 0))
    # Rear red tail lamp & step bumper
    cv.rect(4, 15, 5, 17, C("red", 4))
    cv.px(4, 16, C("orange", 4))

    # Heavy Armored Wheels (matching Porter 5x2 wheelbase)
    cv.draw_wheel_car(17, 24, rx=5, ry=4, rim_col=C("steel", 4))
    cv.draw_wheel_car(61, 24, rx=5, ry=4, rim_col=C("steel", 4))

    cv.save(OUT_DIR / "cp-ogv2-prop-trauma-van-r.png")


# =============================================================================
# 5. cp-ogv2-prop-corp-apc-r.png (80x32, 5x2 truck-side)
# Heavy corporate 6-wheel tactical APC in 3/4 top-down view
# =============================================================================
def gen_corp_apc() -> None:
    cv = Canvas(80, 32)
    cv.draw_shadow(4, 78, 26, 30)

    # --- 3/4 TOP PLANES: Faceted dark-gunmetal sloped top armor plate (y=4..14) + roof turret & hatch ---
    # 5A. Faceted Top Armor Deck (x=5..72, y=4..13) — 10px tall multi-plane stealth glacis!
    for y in range(4, 14):
        x0 = 8 - min(3, (y - 4) // 2)
        x1 = 56 + min(17, (y - 3) * 2)
        if y == 4:
            cv.hline(x0, x1, y, C("kuro", 0))       # far-side gunmetal silhouette edge
        elif y == 5:
            cv.hline(x0, x1, y, C("kuro", 5))       # sunlit far-left deck catchlight
        elif y in (6, 7, 8, 9):
            cv.hline(x0, x1, y, C("kuro", 4))       # horizontal upper armor deck (#575a6c)
        elif y in (10, 11, 12):
            # Angled chamfered upper-glacis bevel sloping toward near side (#727685 -> #414257)
            cv.hline(x0, x1, y, C("kuro", 5) if y == 10 else C("kuro", 3))
        elif y == 13:
            cv.hline(x0, x1, y, C("kuro", 6))       # razor-sharp near-side armor ridge specular!

        # Diagonal stealth facet seams across top armor deck
        if 5 <= y <= 12:
            cv.px(25 + (y - 5) // 2, y, C("kuro", 2))
            cv.px(50 + (y - 5), y, C("kuro", 2))

    # 5B. Recessed Octagonal Crew Hatch on Rear Top Deck (x=12..22, y=6..10) + Exhaust Grilles
    cv.rect(12, 6, 22, 10, C("kuro", 2))
    cv.rect(13, 7, 21, 9, C("ibushi", 4))
    cv.hline(14, 20, 7, C("ibushi", 5))
    cv.hline(15, 19, 8, C("kuro", 2))  # hatch latch bar
    # Twin rear engine exhaust grilles on far-left deck (x=6..10, y=7..10)
    cv.rect(6, 7, 10, 10, C("kuro", 1))
    cv.px(7, 8, C("kuro", 0))
    cv.px(9, 8, C("kuro", 0))
    cv.px(7, 9, C("orange", 2))  # subtle hot exhaust shimmer

    # 5C. Roof Remote Sensor / Autocannon Turret (x=30..55, y=2..10)
    # Circular turret ring sitting ON the roof deck (x=30..45, y=6..10)
    cv.rect(30, 6, 45, 10, C("kuro", 1))
    cv.hline(31, 44, 10, C("kuro", 5))
    # Faceted low-profile turret housing (x=31..45, y=2..8)
    cv.hline(33, 42, 2, C("kuro", 0))
    cv.hline(32, 44, 3, C("kuro", 5))  # sunlit turret roof!
    cv.rect(31, 4, 45, 7, C("kuro", 4))
    cv.hline(31, 45, 8, C("kuro", 2))
    cv.px(32, 4, C("kuro", 6))
    # Twin heavy autocannon / sensor barrel extending right (x=45..56, y=4..6)
    cv.hline(45, 56, 4, C("steel", 4))
    cv.hline(45, 56, 5, C("kuro", 1))
    cv.px(56, 4, C("steel", 5))
    cv.px(54, 6, C("kuro", 2))
    # Glowing crimson corporate targeting optic on turret nose!
    cv.rect(43, 5, 45, 7, C("kuro", 0))
    cv.px(44, 6, C("red", 5))
    cv.px(43, 6, C("red", 3))

    # 5D. Armored 3/4 Ballistic Viewport Slits (front glacis visor + side vision blocks)
    # Front 3/4 driver ballistic visor slit (x=57..67, y=9..14)
    for y in range(9, 15):
        vx0 = 56 + (y - 9)
        vx1 = vx0 + 5
        cv.hline(vx0 - 1, vx1 + 1, y, C("kuro", 0))  # heavy armored brow overhang
        if y in (10, 11, 12, 13):
            cv.hline(vx0, vx1, y, C("glass", 4) if y <= 11 else C("glass", 2))
            cv.px(vx0 + 1, y, C("glass", 6))         # crisp ballistic glass glint!

    # Forward Wedge Nose Prow Top (x=66..77, y=11..17)
    for y in range(11, 18):
        px0 = 64 + (y - 11)
        px1 = 73 + min(5, y - 11)
        if y == 11:
            cv.hline(px0, px1, y, C("kuro", 1))
        elif y == 17:
            cv.hline(px0, px1, y, C("kuro", 5))  # sharp prow crease!
        else:
            cv.hline(px0, px1, y, C("kuro", 4) if y <= 14 else C("kuro", 3))

    # --- NEAR-SIDE VERTICAL CHISELED HULL & CORPORATE MARKINGS (x=3..78, y=14..25) ---
    for y in range(14, 25):
        x0 = 3 + (1 if y >= 22 else 0)
        x1 = 78 - (1 if y >= 22 else 0)
        for x in range(x0, x1 + 1):
            if y <= 17 and x >= 66:
                continue
            if y in (14, 15, 16, 17):
                col = C("kuro", 3) if y <= 16 else C("kuro", 2)
            elif y == 18:
                # Mid-hull chiseled V-crease highlight
                col = C("kuro", 4)
            elif y in (19, 20, 21):
                col = C("kuro", 2)
            else:
                col = C("kuro", 1) if y <= 23 else C("kuro", 0)
            cv.px(x, y, col)

    # Hull outlines & modular reactive armor panel seams
    cv.vline(3, 6, 23, C("kuro", 0))
    cv.vline(78, 16, 22, C("kuro", 0))
    for sx in (19, 38, 52, 66):
        cv.vline(sx, 14, 21, C("kuro", 1))

    # Troop compartment armored vision slits (3 recessed cyan-glint ports)
    for px0 in (11, 23, 42):
        cv.rect(px0, 14, px0 + 4, 16, C("kuro", 0))
        cv.hline(px0 + 1, px0 + 3, 15, C("glass", 4))
        cv.px(px0 + 2, 15, C("teal", 4))

    # Crisp Corporate Tactical Stencil & Amber Hazard Chevron (x=30..36, y=15..17)
    cv.hline(30, 34, 15, C("coolwhite", 4))
    cv.px(31, 16, C("orange", 4))
    cv.px(33, 16, C("orange", 4))
    cv.px(35, 16, C("red", 4))

    # High-intensity tactical LED nose slits & tow shackle (x=73..78, y=17..22)
    cv.rect(73, 18, 77, 19, C("kuro", 0))
    cv.hline(74, 77, 18, C("yellow", 5))
    cv.px(75, 19, C("orange", 4))
    cv.rect(75, 21, 77, 23, C("steel", 3))  # front tow shackle
    # Rear troop ramp hydraulic bar & crimson marker
    cv.vline(5, 14, 22, C("ibushi", 3))
    cv.rect(3, 15, 4, 17, C("red", 4))

    # --- 3 HEAVY 6x6 TACTICAL TIRES WITH VISIBLE 3D TREAD DEPTH (y=19..28) ---
    def draw_apc_tire(cx: int, cy: int = 24) -> None:
        # Trapezoidal armored wheel well cutout
        for y in range(cy - 5, cy + 2):
            cv.hline(cx - 6, cx + 6, y, C("kuro", 0))
        cv.hline(cx - 5, cx + 5, cy - 5, C("kuro", 4))  # fender lip highlight

        # 3D tire tread depth on right-top shoulder (2px thick lugged tread band!)
        for dy in range(-4, 5):
            for dx in range(-5, 6):
                dist = (dx * dx) / (5.3 ** 2) + (dy * dy) / (4.4 ** 2)
                if dist <= 1.0:
                    if dx >= 3 or (dy <= -3 and dx >= -2):
                        # Visible 3D wide off-road tread crown with notched lugs
                        lug = ((dx + dy) % 2 == 0)
                        col = C("kuro", 3) if lug and dy < 0 else C("kuro", 2)
                    elif dist > 0.52:
                        col = C("kuro", 2) if (dx < 0 and dy < 0) else C("kuro", 0)
                    else:
                        # Heavy recessed armored beadlock hubcap
                        if dx == 0 and dy == 0:
                            col = C("kuro", 1)
                        elif dx <= 0 and dy <= 0:
                            col = C("ibushi", 5)
                        else:
                            col = C("ibushi", 2)
                    cv.px(cx + dx, cy + dy, col)

    draw_apc_tire(14, 24)
    draw_apc_tire(32, 24)
    draw_apc_tire(60, 24)

    cv.save(OUT_DIR / "cp-ogv2-prop-corp-apc-r.png")


# =============================================================================
# 6. cp-ogv2-prop-cyber-bike-r.png (32x32, 2x2 bike-side)
# Akira-style crimson-and-gunmetal cyberpunk superbike in 3/4 angle (NOT flat!)
# =============================================================================
def gen_cyber_bike() -> None:
    cv = Canvas(32, 32)

    # Elliptical 3/4 ground shadow beneath angled bike + kickstand contact
    cv.draw_shadow(3, 29, 24, 28)
    cv.hline(10, 22, 29, C("asphalt", 0))

    # --- CHUNKY WIDE 3/4 TIRES WITH VISIBLE 3D TREAD CROWN & CYAN RIM ACCENTS ---
    def draw_bike_tire_34(cx: int, cy: int) -> None:
        # Wide 3/4 drum tire: far/right 2px shows curved rubber tread width, near face shows cyan rim!
        for dy in range(-4, 5):
            for dx in range(-4, 6):
                # Slight horizontal stretch for wide cyber-tire + 3D tread offset (dx+1)
                d_tread = ((dx - 1.2) ** 2) / (4.2 ** 2) + ((dy + 0.4) ** 2) / (4.2 ** 2)
                d_face = ((dx + 0.3) ** 2) / (4.1 ** 2) + (dy ** 2) / (4.2 ** 2)
                if d_face <= 1.0:
                    if d_face > 0.62:
                        col = C("kuro", 2) if (dx <= 0 and dy < 0) else C("kuro", 0)
                    elif d_face > 0.30:
                        # Glowing cyan hubless cyber-rim ring!
                        col = C("teal", 5) if (dx + dy <= 0) else C("teal", 3)
                    else:
                        col = C("steel", 3) if (dx <= 0 and dy <= 0) else C("kuro", 1)
                    cv.px(cx + dx, cy + dy, col)
                elif d_tread <= 1.0:
                    # Exposed 3D wide tire rubber shoulder on top/right!
                    lug = ((dx + dy) % 2 == 0)
                    cv.px(cx + dx, cy + dy, C("kuro", 3) if (dy < 0 and lug) else C("kuro", 1))

    # Rear tire slightly higher-left (cx=7, cy=20), front tire slightly lower-right (cx=23, cy=21) -> 3/4 yaw!
    draw_bike_tire_34(7, 20)
    draw_bike_tire_34(23, 21)

    # --- EXPOSED GUNMETAL CHASSIS, ENGINE BLOCK & SWINGARM (x=7..22, y=15..22) ---
    cv.rect(10, 16, 19, 21, C("kuro", 1))
    cv.rect(11, 17, 17, 20, C("steel", 2))
    # Finned cyber-motor cylinders + twin upswept exhaust pipe
    cv.hline(12, 16, 18, C("steel", 4))
    cv.hline(12, 15, 20, C("steel", 3))
    cv.line(8, 20, 14, 21, C("steel", 3))  # heavy rear swingarm
    cv.line(6, 18, 12, 19, C("kuro", 2))   # upper exhaust muffler
    cv.px(5, 18, C("orange", 3))           # warm exhaust tip

    # --- 3/4 TOP PLANES: High Rear Tail Cowl, Wide Bucket Saddle, Fuel Tank & Front Fairing ---
    # 6A. Sculpted Akira Rear Tail Cowling Top (x=3..10, y=9..16) — broad 5px top deck!
    for y in range(9, 15):
        tx0 = 3 + abs(y - 11) // 2
        tx1 = 10
        if y == 9:
            cv.hline(tx0, tx1, y, C("maple", 0))
        elif y in (10, 11):
            cv.hline(tx0, tx1, y, C("red", 5))  # sunlit crimson tail top!
        elif y == 12:
            cv.hline(tx0, tx1, y, C("red", 4))
        else:
            cv.hline(tx0, tx1, y, C("red", 2))  # near-side tail flank
    # Rear glowing crimson LED tail strip (x=3..4, y=11..13)
    cv.vline(3, 11, 13, C("red", 5))
    cv.px(3, 12, C("orange", 5))

    # 6B. Deep Bucket Saddle & Backrest visible from above (x=9..15, y=11..17)
    cv.rect(9, 11, 11, 15, C("kuro", 2))   # bolstered rider backrest
    cv.rect(10, 13, 15, 17, C("kuro", 1))  # wide 3/4 seat pan!
    cv.hline(11, 14, 14, C("kuro", 3))     # sunlit top leather cushion
    cv.hline(10, 15, 17, C("maple", 1))    # crimson lower under-seat trim

    # 6C. Visible Top Fuel / Battery Tank Deck (x=13..20, y=9..15) — 6px tall 3/4 tank!
    for y in range(9, 16):
        fx0 = 14 if y in (9, 15) else 13
        fx1 = 19 + (1 if 11 <= y <= 13 else 0)
        if y == 9:
            cv.hline(fx0, fx1, y, C("maple", 1))
        elif y in (10, 11):
            cv.hline(fx0, fx1, y, C("red", 5))  # bright sunlit tank top!
        elif y in (12, 13):
            cv.hline(fx0, fx1, y, C("red", 4))
        elif y == 14:
            cv.hline(fx0, fx1, y, C("red", 3))
        else:
            cv.hline(fx0, fx1, y, C("red", 2))
    # Central gunmetal tank strap & glowing cyan charge meter on tank top!
    cv.hline(15, 18, 11, C("steel", 3))
    cv.px(16, 11, C("teal", 5))

    # 6D. Twin 3/4 Handlebars (far bar at top-left of cowl + near bar closer to viewer!)
    # Far-side grip (x=17..19, y=6..7)
    cv.hline(17, 19, 6, C("kuro", 1))
    cv.px(17, 7, C("steel", 4))
    # Near-side clip-on handlebar & crimson knuckle guard (x=15..18, y=11..12)
    cv.hline(15, 17, 12, C("kuro", 0))
    cv.px(16, 11, C("steel", 5))
    cv.px(17, 12, C("red", 4))

    # 6E. Angled 3/4 Bubble Windshield + Wide Front Fairing Cowling & Fork Shroud (x=18..28, y=5..21)
    # 3/4 cyan-tinted bubble windscreen (x=18..24, y=5..11) — 5px wide tilted dome!
    wind_rows = {
        5: (19, 21),
        6: (19, 23),
        7: (18, 24),
        8: (18, 25),
        9: (19, 25),
        10: (20, 25),
    }
    for y, (wx0, wx1) in wind_rows.items():
        cv.glass_fill(wx0, wx1, y, phase=1)
        cv.px(wx0 - 1, y, C("glass", 0))
        if y == 5:
            cv.hline(wx0, wx1, y, C("glass", 0))

    # Broad 3/4 Crimson Front Nose Fairing + Enclosed Akira Fork Arm (x=18..28, y=10..21)
    for y in range(10, 18):
        nx0 = 19 - (1 if y >= 14 else 0)
        nx1 = 25 + min(3, (y - 9) // 2)
        if y in (10, 11):
            cv.hline(nx0 + 2, nx1, y, C("red", 5))  # sunlit upper nose cowl top!
        elif y in (12, 13):
            cv.hline(nx0 + 1, nx1, y, C("red", 4))
        elif y in (14, 15):
            cv.hline(nx0, nx1, y, C("red", 3))
        else:
            cv.hline(nx0, nx1 - 1, y, C("red", 2))
    cv.vline(28, 12, 16, C("maple", 0))

    # Enclosed crimson/gunmetal front fork arm reaching down to front wheel hub (x=19..24, y=16..22)
    cv.line(19, 16, 23, 21, C("red", 4))
    cv.line(18, 17, 22, 21, C("red", 3))
    cv.line(18, 18, 22, 22, C("maple", 1))
    cv.px(23, 21, C("steel", 5))  # front hub bolt!

    # Lower crimson belly fairing chin spoiler (x=11..20, y=19..22)
    cv.hline(12, 19, 20, C("red", 3))
    cv.hline(11, 20, 21, C("red", 2))
    cv.hline(12, 19, 22, C("maple", 0))
    # Subtle decal pip on side fairing (white/cyan micro accent)
    cv.hline(20, 22, 14, C("white", 5))
    cv.px(21, 15, C("teal", 4))

    # Twin glowing amber/white cyber headlights on 3/4 nose (far + near lamp!)
    cv.px(27, 12, C("orange", 4))  # far-side headlight corner
    cv.px(26, 14, C("yellow", 5))  # near main beam core
    cv.px(27, 14, C("orange", 4))
    cv.px(26, 15, C("glass", 6))   # lower DRL slit

    # Angled steel kickstand propping bike toward viewer (x=13..15, y=22..26)
    cv.line(14, 22, 12, 26, C("steel", 3))
    cv.px(13, 24, C("steel", 5))
    cv.hline(11, 13, 26, C("kuro", 0))  # kickstand foot pad on shadow

    cv.save(OUT_DIR / "cp-ogv2-prop-cyber-bike-r.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    gen_neon_coupe()
    gen_cyber_taxi()
    gen_spinner_police()
    gen_trauma_van()
    gen_corp_apc()
    gen_cyber_bike()
    print(f"Generated 6 cyberpunk vehicles -> {OUT_DIR}")


if __name__ == "__main__":
    main()
