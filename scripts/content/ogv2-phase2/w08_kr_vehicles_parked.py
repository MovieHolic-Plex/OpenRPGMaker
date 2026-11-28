#!/usr/bin/env python3
"""Worker P2-08: Phase 2 Iconic Korean Parked Street Vehicles (Carbon Medium 1-Pass).

Generates 6 authentic 3/4 top-down Korean parked street vehicles into
`tiledata/modern-city/ogv2-phase2-kr-complete/pieces/` using strictly locked
`fable-city.json` ramps, binary alpha (0 or 255), zero `#000000`, and zero English letters.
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


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
ALLOWED_RGB = load_palette(PALETTE_PATH)


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer pixel hash for subtle hand-dithered material texture."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb not in ALLOWED_RGB or rgb == (0, 0, 0):
                raise ValueError(f"Illegal color {rgb} at ({x}, {y})")
            self.px[y * self.w + x] = (rgb[0], rgb[1], rgb[2], 255)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, rgb)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, rgb)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Crisp 5px-tall Korean Hangul Micro-Glyphs (zero English letters)
# ---------------------------------------------------------------------------
GLYPHS_5: dict[str, list[str]] = {
    "미": [
        "###.#",
        "#.#.#",
        "#.#.#",
        "#.#.#",
        "###.#",
    ],
    "래": [
        "###.#.#",
        "..#.#.#",
        "###.###",
        "#...#.#",
        "###.#.#",
    ],
}


def draw_hangul_5(
    c: Canvas, x0: int, y0: int, text: str, fg: tuple[int, int, int], spacing: int = 1
) -> None:
    cx = x0
    for ch in text:
        rows = GLYPHS_5[ch]
        gw = len(rows[0])
        for dy, row in enumerate(rows):
            for dx, pix in enumerate(row):
                if pix == "#":
                    c.set(cx + dx, y0 + dy, fg)
        cx += gw + spacing


def draw_ground_shadow_side(c: Canvas, x0: int, x1: int, y_top: int = 26, y_bot: int = 30) -> None:
    """Rounded dark-slate contact & cast shadow shifted slightly bottom-right."""
    for y in range(y_top, y_bot + 1):
        inset = 0
        if y == y_top:
            inset = 3
        elif y == y_bot:
            inset = 2
        elif y == y_bot - 1:
            inset = 1
        for x in range(x0 + inset, x1 - inset + 1):
            edge = (
                y in (y_top, y_bot)
                or x in (x0 + inset, x1 - inset)
                or (y == y_bot - 1 and x in (x0 + inset + 1, x1 - inset - 1))
            )
            c.set(x, y, R["asphalt"][1] if edge else R["asphalt"][0])


def draw_wheel_side(
    c: Canvas, cx: int, cy: int, radius: int = 4, style: str = "steel", dualie: bool = False
) -> None:
    """Crisp side-view RPG wheel with dark arch clearance, tire rubber, and detailed rim."""
    # Wheel well arch cutout shadow (1px dark recess above tire)
    for y in range(cy - radius - 1, cy + 2):
        for x in range(cx - radius - 1, cx + radius + 2):
            dist2 = (x - cx) ** 2 + (y - cy) ** 2
            if dist2 <= (radius + 1) ** 2 + 1 and y <= cy + 1:
                c.set(x, y, R["kuro"][0])

    # Dualie offset rear tire hint (slightly peeking behind left-top/bottom)
    if dualie:
        for dy in range(-radius + 1, radius):
            c.set(cx - radius - 1, cy + dy, R["kuro"][1] if abs(dy) < 2 else R["kuro"][0])

    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 > radius * radius + 1:
                continue
            if radius >= 4 and abs(dx) == radius and abs(dy) == radius:
                continue
            if radius == 3 and abs(dx) == 3 and abs(dy) == 3:
                continue

            # Outer rubber tire
            if d2 >= (radius - 1) ** 2 - (0 if radius == 3 else 1):
                if dy < 0 and dx < 0:
                    c.set(x, y, R["kuro"][2])  # top-left rubber sheen
                elif dy > 0:
                    c.set(x, y, R["kuro"][0])  # bottom contact tire
                else:
                    c.set(x, y, R["kuro"][1])
            else:
                # Inner wheel hub/rim
                if style == "alloy":
                    if dx == 0 and dy == 0:
                        c.set(x, y, R["kuro"][1])
                    elif (dx + dy) % 2 == 0:
                        c.set(x, y, R["steel"][5] if dy <= 0 else R["steel"][4])
                    else:
                        c.set(x, y, R["steel"][2])
                elif dualie:
                    # Deep-dish commercial truck steel wheel
                    if dx == 0 and dy == 0:
                        c.set(x, y, R["steel"][5])
                    elif abs(dx) + abs(dy) == 1:
                        c.set(x, y, R["kuro"][1])  # deep lug recess
                    else:
                        c.set(x, y, R["steel"][4] if dy <= 0 else R["steel"][3])
                else:
                    # Standard commercial steel wheel
                    if dx == 0 and dy == 0:
                        c.set(x, y, R["kuro"][2])
                    elif dx <= 0 and dy <= 0:
                        c.set(x, y, R["steel"][5])
                    else:
                        c.set(x, y, R["steel"][3])


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-porter-blue-r.png (80x32, 5x2)
# Iconic Korean 1-ton blue flatbed truck (1톤 파란 용달트럭, Porter II style) facing right
# ---------------------------------------------------------------------------
def build_porter_blue_r() -> Path:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 5, 78, y_top=26, y_bot=30)

    # --- A. Left Cargo Load: Stacked Brown Cardboard Boxes + Olive-Green Tarp (갑바) ---
    # 1) Cardboard boxes visible on rear-left of flatbed (x=5..21, y=5..17)
    # Rear lower box (x=5..14, y=8..17)
    c.hline(6, 14, 8, R["cedar"][0])
    for y in range(9, 13):
        for x in range(6, 15):
            # 3/4 box top plane with cream packing tape down the middle
            col = R["cream"][4] if y == 11 else R["cedar"][5 if x < 12 else 4]
            c.set(x, y, col)
    for y in range(13, 18):
        for x in range(5, 15):
            if x == 5:
                c.set(x, y, R["wood"][0])
            elif y == 13:
                c.set(x, y, R["cedar"][6])
            else:
                c.set(x, y, R["cedar"][3] if (x + y) % 3 else R["cedar"][2])
        c.set(10, y, R["cream"][3])  # tape flap on front face

    # Upper stacked box next to tarp (x=12..22, y=5..17)
    c.hline(13, 21, 5, R["wood"][1])
    for y in range(6, 10):
        for x in range(13, 22):
            col = R["cream"][5] if y == 8 else R["floorwood"][5 if x < 19 else 4]
            c.set(x, y, col)
    for y in range(10, 18):
        for x in range(12, 22):
            if x == 12:
                c.set(x, y, R["wood"][1])
            elif y == 10:
                c.set(x, y, R["cedar"][5])
            else:
                c.set(x, y, R["floorwood"][3] if ((x + y) & 3) else R["cedar"][3])
    # Small dark shipping label on box side
    c.rect(15, 12, 17, 14, R["white"][5])
    c.set(16, 13, R["kuro"][2])

    # 2) Draped Olive-Green Waterproof Cargo Tarp (갑바, x=20..48, y=3..18)
    for y in range(3, 19):
        for x in range(20, 49):
            # Tapered rounded mound corners at top
            if y == 3 and (x < 23 or x > 46):
                continue
            if y == 4 and (x < 21 or x > 47):
                continue
            n = h2(x, y, 101)
            # Outer material contour
            if (
                (y == 3 and 23 <= x <= 46)
                or (y == 4 and x in (21, 22, 47))
                or (y >= 5 and x in (20, 48))
            ):
                c.set(x, y, R["moss"][0])
            elif y <= 10:
                # Broad 3/4 top plane of waterproof tarp with realistic canvas folds
                fold = (x - 21) % 7
                if y == 4:
                    c.set(x, y, R["moss"][5])
                elif fold in (0, 1):
                    c.set(x, y, R["moss"][5] if y < 8 else R["moss"][4])
                elif fold == 4:
                    c.set(x, y, R["midori"][2])  # crease valley
                else:
                    c.set(x, y, R["moss"][4] if (n & 3) else R["midori"][4])
            elif y == 11:
                # Top-to-side ridge highlight
                c.set(x, y, R["moss"][4] if (x % 4) else R["moss"][3])
            elif y < 18:
                # Vertical draped near side of tarp
                fold = (x - 20 + (y - 12) // 2) % 6
                if fold == 0:
                    c.set(x, y, R["moss"][1])
                elif fold in (1, 2):
                    c.set(x, y, R["moss"][3])
                else:
                    c.set(x, y, R["midori"][2] if (n & 1) else R["moss"][2])
            else:
                # Scalloped bottom tarp hem + brass/steel grommets
                c.set(x, y, R["steel"][5] if (x % 5 == 2) else R["moss"][0])

    # Crisscross orange/amber cargo tie-down ropes over boxes & tarp
    for rx in (10, 26, 35, 43):
        top_y = 9 if rx < 20 else 4
        # Across top plane
        for y in range(top_y, 12):
            c.set(rx, y, R["yellow"][4] if y < 8 else R["orange"][4])
        # Down near vertical face to flatbed hooks
        for y in range(12, 22):
            ox = rx + ((y - 12) // 4 if rx in (26, 35) else 0)
            c.set(ox, y, R["orange"][3] if y > 17 else R["orange"][4])
    # Diagonal cross-lashing rope across tarp side
    for i in range(14):
        c.set(23 + i, 17 - (i // 2), R["orange"][4])
        c.set(34 + i, 11 + (i // 2), R["orange"][3])

    # --- B. Steel Cab-Guard Headache Rack (프로텍터, x=49..51, y=3..18) ---
    c.vline(49, 4, 18, R["blue"][1])
    c.vline(50, 3, 18, R["blue"][4])
    for gy in (5, 8, 11, 14):
        c.set(49, gy, R["steel"][4])
        c.set(50, gy, R["blue"][5])

    # --- C. Low-Deck Blue Drop-Side Cargo Bed (적재함, x=3..51, y=18..24) ---
    c.hline(3, 50, 18, R["blue"][5])  # sunlit top rail of drop-side gate
    for y in range(19, 24):
        for x in range(3, 51):
            if x in (3, 50):
                c.set(x, y, R["navy"][0])
            elif y == 23:
                c.set(x, y, R["blue"][1])
            elif y in (20, 22):
                c.set(x, y, R["blue"][4] if x < 44 else R["blue"][3])  # stamped steel rib
            else:
                c.set(x, y, R["blue"][2])
    # Vertical drop-side gate posts & silver cam latches
    for px in (4, 19, 34, 49):
        c.vline(px, 18, 23, R["blue"][3])
        c.set(px, 19, R["steel"][5])
        c.set(px, 20, R["steel"][3])
    # Cargo rope hooks along lower bed sill (y=23..24)
    for hx in (10, 27, 36, 43):
        c.set(hx, 24, R["steel"][2])

    # Rear mudflap, taillight & under-bed steel tool box + fuel tank
    c.rect(3, 22, 4, 24, R["red"][4])
    c.set(4, 22, R["orange"][4])
    c.rect(5, 24, 7, 27, R["kuro"][0])  # rear rubber mudflap
    # Stainless/steel side toolbox (공구함, x=27..35, y=24..26)
    for y in range(24, 27):
        for x in range(27, 36):
            if x in (27, 35) or y == 26:
                c.set(x, y, R["steel"][1])
            else:
                c.set(x, y, R["steel"][4] if y == 24 else R["steel"][3])
    c.set(31, 25, R["kuro"][1])  # toolbox keyhole
    # Black fuel tank (연료탱크, x=38..46, y=24..26)
    for y in range(24, 27):
        for x in range(38, 47):
            c.set(x, y, R["kuro"][2] if y == 24 else R["kuro"][1])
    c.vline(40, 24, 26, R["steel"][2])
    c.vline(44, 24, 26, R["steel"][2])

    # --- D. Right Cab-Over Porter II Cabin in True 3/4 View (x=51..76, y=3..25) ---
    # 1) Broad 3/4 Cab Roof Plane (x=51..64, y=3..10 — 8px tall!)
    for y in range(3, 11):
        x_end = 63 + ((y - 3) // 3)
        for x in range(51, x_end + 1):
            if y == 3:
                c.set(x, y, R["blue"][1] if x > 52 else R["navy"][0])
            elif y == 4:
                c.set(x, y, R["blue"][5])  # sunlit north-west roof edge
            elif y == 10:
                c.set(x, y, R["blue"][5] if x < 61 else R["blue"][4])  # near roof drip rail
            elif y in (6, 8) and 53 <= x <= 61:
                c.set(x, y, R["blue"][3])  # stamped roof ribs
            else:
                c.set(x, y, R["blue"][4] if (x + y) % 5 else R["blue"][5])

    # 2) 3/4 Angled Front Windshield Plane + Snub Hood Top (x=63..75, y=4..16)
    for y in range(4, 16):
        # Far A-pillar to windshield top-right slope
        wx0 = 63 + max(0, (y - 4) // 2)
        wx1 = min(72, 65 + (y - 3))
        for x in range(wx0, wx1 + 1):
            if x == wx0:
                c.set(x, y, R["blue"][3] if y > 8 else R["blue"][2])  # A-pillar frame
            elif x == wx1 and y < 12:
                c.set(x, y, R["kuro"][0])  # far windshield gasket
            else:
                # 3/4 windshield glass with crisp sky reflection bands
                diag = (x - 63) + (y - 4)
                if diag in (4, 5):
                    c.set(x, y, R["glass"][6] if diag == 4 else R["glass"][5])
                elif diag == 9:
                    c.set(x, y, R["glass"][4])
                elif y >= 14:
                    c.set(x, y, R["kuro"][1])  # wiper cowl
                else:
                    c.set(x, y, R["glass"][2] if y < 10 else R["glass"][1])

    # Short sloped Porter front hood/cowl top plane ahead of windshield (x=70..75, y=10..16)
    for y in range(10, 17):
        hx0 = 69 + (y - 10) // 2
        hx1 = min(75, 72 + (y - 10) // 2)
        for x in range(hx0, hx1 + 1):
            if x == hx1:
                c.set(x, y, R["navy"][0])
            elif y <= 12:
                c.set(x, y, R["blue"][5])
            else:
                c.set(x, y, R["blue"][4])

    # 3) Near Side Cab Door, Dipped Porter Window & Front Nose (x=51..76, y=11..25)
    for y in range(11, 26):
        x_right = 76 if y >= 16 else (68 + (y - 11))
        for x in range(51, x_right + 1):
            # Preserve windshield & hood pixels already drawn on upper-right
            if x >= 64 and y <= 15:
                continue
            if x == 51:
                c.set(x, y, R["navy"][0])
            elif x == x_right:
                c.set(x, y, R["navy"][0] if y < 22 else R["kuro"][0])
            elif 11 <= y <= 17 and 53 <= x <= 66:
                # Porter signature dipped side door window (dips 1px lower toward front x=61..66)
                if y == 17 and x < 60:
                    c.set(x, y, R["blue"][4])
                elif x == 53 or y == 11 or (x == 66 and y >= 13):
                    c.set(x, y, R["kuro"][1])
                else:
                    diag = (x - 53) + (y - 11)
                    if diag in (5, 6):
                        c.set(x, y, R["glass"][5])
                    elif diag == 10:
                        c.set(x, y, R["glass"][4])
                    else:
                        c.set(x, y, R["glass"][1] if y > 13 else R["glass"][2])
            elif y == 18:
                c.set(x, y, R["blue"][5] if x < 71 else R["blue"][4])  # sunlit beltline crease
            elif y >= 24:
                c.set(x, y, R["blue"][1] if x < 71 else R["kuro"][1])  # lower cab sill & bumper
            else:
                c.set(x, y, R["blue"][3] if y > 21 else R["blue"][4])

    # Cab door seam, handle, amber repeater & gantried side mirror
    c.vline(67, 15, 23, R["blue"][2])  # front door shutline
    c.hline(54, 56, 19, R["kuro"][1])  # door handle
    c.set(55, 18, R["blue"][2])
    c.hline(68, 69, 20, R["orange"][4])  # side turn signal repeater
    # Black commercial door mirror on arm (x=66..68, y=13..16)
    c.rect(66, 13, 68, 16, R["kuro"][0])
    c.vline(67, 14, 15, R["kuro"][2])

    # Vertical clear/amber Porter headlight cluster on right nose (x=73..75, y=16..20)
    c.rect(73, 16, 75, 20, R["coolwhite"][5])
    c.hline(73, 75, 16, R["orange"][4])  # top amber blinker
    c.set(74, 18, R["white"][6])
    c.set(75, 19, R["glass"][5])
    # Front lower bumper & dark air dam (x=72..76, y=21..25)
    c.rect(72, 22, 76, 25, R["kuro"][1])
    c.hline(73, 75, 21, R["blue"][2])
    c.set(74, 23, R["yellow"][4])  # fog lamp dot

    # --- E. Porter Signature Wheels: Small Heavy-Duty Rear Dualie + Larger Front Wheel ---
    draw_wheel_side(c, cx=19, cy=25, radius=3, style="steel", dualie=True)
    draw_wheel_side(c, cx=62, cy=25, radius=4, style="steel", dualie=False)

    out = OUT_DIR / "mc-prop-kr-porter-blue-r.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-hagwon-van-r.png (80x32, 5x2)
# Bright yellow Korean children's academy shuttle van (노란 학원 통학차) facing right
# ---------------------------------------------------------------------------
def build_hagwon_van_r() -> Path:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 5, 77, y_top=26, y_bot=30)

    # --- A. Broad 3/4 Yellow Shuttle Van Roof Plane (x=6..61, y=3..11 — 9px tall!) ---
    for y in range(3, 12):
        x0 = 7 if y in (3, 11) else 6
        x1 = 60 + ((y - 3) // 3)
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0:
                c.set(x, y, R["yellow"][1])
            elif y == 4:
                c.set(x, y, R["yellow"][5])  # bright sunlit roof top edge
            elif y == 11:
                c.set(x, y, R["yellow"][5] if x < 58 else R["yellow"][4])
            elif y in (6, 8) and 14 <= x <= 52:
                c.set(x, y, R["yellow"][3])  # longitudinal minivan roof ribs
            else:
                c.set(x, y, R["yellow"][4] if (x + y) % 6 else R["yellow"][5])

    # Compact white roof vent hatch (x=30..37, y=5..8)
    for y in range(5, 9):
        for x in range(30, 38):
            if x in (30, 37) or y in (5, 8):
                c.set(x, y, R["coolwhite"][2] if y == 8 else R["white"][6])
            else:
                c.set(x, y, R["white"][5])
    c.hline(31, 38, 9, R["yellow"][2])  # 1px roof shadow under hatch

    # Child-Safety Roof Lightbars (어린이보호 적/황 경광등):
    # 1) Front twin amber/red safety lightbar (x=53..60, y=1..4)
    c.hline(54, 59, 1, R["red"][2])
    for x in range(53, 61):
        if x in (53, 60):
            c.set(x, 2, R["kuro"][1])
            c.set(x, 3, R["kuro"][0])
        elif x <= 56:
            # Red beacon pod
            c.set(x, 2, R["red"][5] if x == 55 else R["red"][4])
            c.set(x, 3, R["red"][3])
        else:
            # Amber beacon pod
            c.set(x, 2, R["yellow"][5] if x == 58 else R["orange"][4])
            c.set(x, 3, R["orange"][3])
    c.hline(53, 60, 4, R["kuro"][1])
    c.hline(54, 61, 5, R["yellow"][2])  # cast shadow on roof

    # 2) Rear roof safety warning lamps (x=8..13, y=2..4)
    c.rect(8, 2, 10, 3, R["red"][4])
    c.set(9, 2, R["red"][5])
    c.rect(11, 2, 13, 3, R["orange"][4])
    c.set(12, 2, R["yellow"][5])
    c.hline(8, 13, 4, R["kuro"][1])

    # --- B. 3/4 Angled Panoramic Van Windshield & Sculpted Short Hood (x=60..76, y=4..16) ---
    for y in range(4, 16):
        wx0 = 60 + max(0, (y - 4) // 2)
        wx1 = min(71, 63 + (y - 3))
        for x in range(wx0, wx1 + 1):
            if x == wx0:
                c.set(x, y, R["yellow"][4] if y > 8 else R["yellow"][2])  # yellow A-pillar
            elif x == wx1 and y < 11:
                c.set(x, y, R["kuro"][0])
            else:
                diag = (x - 60) + (y - 4)
                if diag in (4, 5, 6):
                    c.set(x, y, R["glass"][6] if diag == 5 else R["glass"][5])
                elif diag == 10:
                    c.set(x, y, R["glass"][4])
                elif y >= 14:
                    c.set(x, y, R["kuro"][1])  # wiper cowl
                else:
                    c.set(x, y, R["glass"][1] if y > 10 else R["glass"][2])

    # Sculpted yellow van hood top plane (x=68..76, y=10..16)
    for y in range(10, 17):
        hx0 = 67 + (y - 10) // 2
        hx1 = min(76, 71 + (y - 9))
        for x in range(hx0, hx1 + 1):
            if x == hx1:
                c.set(x, y, R["yellow"][0])
            elif y <= 12:
                c.set(x, y, R["yellow"][5])
            elif y == 14 and x < hx1 - 1:
                c.set(x, y, R["yellow"][3])  # hood crease
            else:
                c.set(x, y, R["yellow"][4])

    # --- C. Panoramic Dark-Blue Tinted Side Windows + Yellow Side Body (x=5..76, y=12..25) ---
    for y in range(12, 26):
        x_right = 76 if y >= 16 else (68 + (y - 11))
        for x in range(5, x_right + 1):
            if x >= 61 and y <= 15:
                continue
            if x == 5:
                # Rear vertical LED taillight stack (y=13..21) + yellow D-pillar
                if 13 <= y <= 21:
                    c.set(x, y, R["red"][4] if y < 19 else R["orange"][4])
                else:
                    c.set(x, y, R["yellow"][0])
            elif x == 6 and 13 <= y <= 21:
                c.set(x, y, R["red"][5] if y in (14, 15) else R["red"][2])
            elif x == x_right:
                c.set(x, y, R["yellow"][0] if y < 22 else R["kuro"][0])
            elif 12 <= y <= 17 and 8 <= x <= 65:
                # Flush panoramic dark-blue tinted side windows (Staria/Starex style)
                if x in (8, 22, 40, 53, 65) or y == 12:
                    c.set(x, y, R["kuro"][0] if x in (22, 40, 53) else R["navy"][0])
                else:
                    diag = (x - 8) + (y - 12)
                    if diag % 13 in (3, 4):
                        c.set(x, y, R["glass"][5] if diag % 13 == 3 else R["glass"][4])
                    elif y <= 14:
                        c.set(x, y, R["navy"][2])
                    else:
                        c.set(x, y, R["navy"][1] if (x + y) & 1 else R["glass"][1])
            elif y == 18:
                c.set(x, y, R["yellow"][5])  # bright sunlit shoulder line
            elif y >= 24:
                c.set(x, y, R["orange"][2] if x < 71 else R["kuro"][1])  # warm shaded lower rocker
            else:
                c.set(x, y, R["yellow"][4] if y < 22 else R["yellow"][3])

    # Small yellow/red '어린이보호' square sign sticker inside rear side window (x=10..13, y=14..16)
    c.rect(10, 14, 13, 16, R["yellow"][4])
    c.rect(11, 14, 12, 15, R["red"][4])

    # Sliding door track groove (x=9..23, y=19) & vertical sliding/front door shutlines
    c.hline(9, 22, 19, R["kuro"][1])  # rear sliding door guide rail
    c.vline(22, 18, 24, R["yellow"][1])
    c.vline(40, 18, 24, R["yellow"][1])
    c.vline(53, 18, 24, R["yellow"][1])
    # Twin door handles flanking sliding/front pillar (x=37..38 & x=42..43, y=19)
    c.hline(37, 38, 19, R["kuro"][1])
    c.hline(42, 43, 19, R["kuro"][1])

    # Crisp Korean Hangul '미래' on sliding door (x=25..38, y=19..23) + clean navy/orange livery stripes
    draw_hangul_5(c, 25, 19, "미래", R["navy"][0], spacing=1)
    # Flanking clean navy & orange academy livery stripes (zero English!)
    c.hline(9, 21, 21, R["navy"][2])
    c.hline(9, 21, 22, R["orange"][4])
    c.hline(42, 56, 21, R["navy"][2])
    c.hline(42, 56, 22, R["orange"][4])

    # Yellow side mirror with LED blinker (x=64..66, y=14..16)
    c.rect(64, 14, 66, 16, R["yellow"][4])
    c.set(65, 15, R["orange"][4])
    c.hline(64, 66, 16, R["kuro"][1])

    # Front nose modern horizontal LED DRL strip + cube headlamp + dark grille (x=72..76, y=16..25)
    c.hline(72, 76, 17, R["white"][6])  # Staria-style crisp horizontal LED DRL bar
    c.hline(72, 75, 18, R["coolwhite"][4])
    c.rect(73, 19, 75, 21, R["glass"][5])  # lower LED headlamp pod
    c.set(74, 20, R["white"][6])
    c.rect(72, 22, 76, 25, R["kuro"][1])  # front lower grille & bumper
    c.rect(4, 23, 7, 25, R["kuro"][1])  # rear bumper corner

    # --- D. Alloy Shuttle Van Wheels ---
    draw_wheel_side(c, cx=17, cy=25, radius=4, style="alloy", dualie=False)
    draw_wheel_side(c, cx=61, cy=25, radius=4, style="alloy", dualie=False)

    out = OUT_DIR / "mc-prop-kr-hagwon-van-r.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-maeul-bus-r.png (80x32, 5x2)
# Compact green-and-white Korean neighborhood feeder bus (초록 마을버스) facing right
# ---------------------------------------------------------------------------
def build_maeul_bus_r() -> Path:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 4, 78, y_top=26, y_bot=30)

    # --- A. Broad 3/4 White Bus Roof Plane + Flat HVAC Pod (x=4..68, y=1..11) ---
    for y in range(3, 11):
        x0 = 5 if y in (3, 10) else 4
        x1 = 67 + ((y - 3) // 4)
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0:
                c.set(x, y, R["coolwhite"][1])
            elif y == 4:
                c.set(x, y, R["white"][6])
            elif y == 10:
                c.set(x, y, R["green"][4])  # green upper cant-rail trim
            else:
                c.set(x, y, R["white"][5] if (x - 5) % 11 else R["coolwhite"][3])

    # Small rear roof emergency hatch (x=11..17, y=4..7)
    for y in range(4, 8):
        for x in range(11, 18):
            if x in (11, 17) or y in (4, 7):
                c.set(x, y, R["coolwhite"][2] if y == 7 else R["white"][6])
            else:
                c.set(x, y, R["coolwhite"][4])

    # Flat Molded Rooftop HVAC Pod (버스 천장 에어컨, x=24..46, y=1..7)
    for y in range(1, 8):
        hx0 = 26 if y == 1 else (25 if y == 2 else 24)
        hx1 = 44 if y == 1 else (45 if y == 2 else 46)
        for x in range(hx0, hx1 + 1):
            if y == 1 or x == hx0:
                c.set(x, y, R["coolwhite"][2])
            elif x == hx1 or y == 7:
                c.set(x, y, R["coolwhite"][1])
            elif y == 2:
                c.set(x, y, R["white"][6])
            else:
                c.set(x, y, R["coolwhite"][4] if y > 4 else R["white"][5])
    # Twin circular condenser fan grilles on HVAC pod top (x=28..33 & x=37..42, y=3..5)
    for fx in (28, 37):
        for y in range(3, 6):
            for x in range(fx, fx + 5):
                if (x in (fx, fx + 4)) and (y in (3, 5)):
                    continue
                c.set(x, y, R["kuro"][1] if (x + y) & 1 else R["steel"][2])
    c.hline(25, 47, 8, R["coolwhite"][2])  # HVAC cast shadow on white roof

    # --- B. 3/4 Rounded Bus Front Header, Amber LED Route Display & Tall Windshield (x=66..76, y=4..18) ---
    # Rounded front header + glowing front amber LED route sign (x=66..73, y=4..8)
    for y in range(4, 9):
        for x in range(66, 72 + (y - 4) // 2):
            c.set(x, y, R["green"][4] if y < 6 else R["kuro"][0])
    # Glowing amber LED route matrix on front brow (x=68..72, y=6..7)
    c.set(68, 6, R["orange"][4])
    c.set(69, 6, R["yellow"][5])
    c.set(70, 7, R["orange"][4])
    c.set(71, 6, R["yellow"][5])
    c.set(71, 7, R["yellow"][4])

    # Tall 3/4 sloped bus windshield (x=67..75, y=8..17)
    for y in range(8, 18):
        wx0 = 67 + (y - 8) // 4
        wx1 = min(75, 71 + (y - 8) // 2)
        for x in range(wx0, wx1 + 1):
            if x == wx0:
                c.set(x, y, R["white"][5] if y < 12 else R["green"][4])
            elif x == wx1:
                c.set(x, y, R["kuro"][0])
            else:
                diag = (x - 67) + (y - 8)
                if diag in (4, 5):
                    c.set(x, y, R["glass"][6] if diag == 4 else R["glass"][5])
                elif diag == 8:
                    c.set(x, y, R["glass"][4])
                else:
                    c.set(x, y, R["glass"][2] if y < 13 else R["glass"][1])

    # Right-hand gantried transit mirror arm sticking out ahead of windshield (x=74..77, y=10..14)
    c.hline(74, 77, 10, R["kuro"][0])
    c.rect(76, 11, 77, 14, R["kuro"][1])
    c.set(77, 12, R["steel"][4])

    # --- C. Bus Side Windows, Folding Passenger Doors, Side LED Route Board & Green Livery ---
    # White upper window fascia strip at y=11
    c.hline(4, 67, 11, R["white"][5])

    for y in range(12, 26):
        x_right = 75 if y >= 18 else (68 + (y - 10) // 2)
        for x in range(4, x_right + 1):
            if x >= 67 and y <= 17:
                continue
            if x == 4:
                c.set(x, y, R["green"][0])
            elif x == x_right:
                c.set(x, y, R["green"][0] if y < 23 else R["kuro"][0])
            elif 12 <= y <= 17:
                # Window & upper fascia zone (x=5..66)
                if x < 7:
                    c.set(x, y, R["white"][4] if y < 16 else R["green"][4])
                elif 50 <= x <= 59:
                    # Handled below by full-height folding door!
                    c.set(x, y, R["kuro"][1])
                elif x in (7, 18, 29, 40, 49, 60, 66) or y == 12:
                    c.set(x, y, R["kuro"][1])  # dark bus window mullions
                elif 41 <= x <= 48:
                    # Side Amber LED Route Display (행선지 전광판, x=41..48, y=13..16) + glass surround
                    if 13 <= y <= 16:
                        c.set(x, y, R["kuro"][0])
                    else:
                        c.set(x, y, R["glass"][1])
                else:
                    # Large passenger & driver windows with hopper transom bar at y=14
                    if y == 14 and x < 40:
                        c.set(x, y, R["steel"][3])
                    else:
                        diag = (x - 8) + (y - 12)
                        if diag % 11 in (3, 4):
                            c.set(x, y, R["glass"][5] if diag % 11 == 3 else R["glass"][4])
                        else:
                            c.set(x, y, R["glass"][2] if y == 13 else R["glass"][1])
            else:
                # Vibrant Korean Maeul-bus Green Body Livery (y=18..25)
                if y == 18:
                    c.set(x, y, R["green"][5] if x < 70 else R["green"][4])
                elif y == 20 and 7 <= x <= 49:
                    # Clean crisp white + light-green transit swoosh stripe
                    c.set(x, y, R["white"][6] if x < 44 else R["green"][5])
                elif y == 21 and 7 <= x <= 49:
                    c.set(x, y, R["lawn"][5] if (x & 1) else R["green"][4])
                elif y >= 24:
                    c.set(x, y, R["green"][1] if x < 71 else R["kuro"][1])
                else:
                    c.set(x, y, R["green"][3] if y > 21 else R["lawn"][3])

    # Populate Side Amber LED Route Display pixels (x=42..47, y=14..15 — glowing route blocks)
    for lx in (42, 43, 45, 47):
        c.set(lx, 14, R["yellow"][5])
        c.set(lx, 15, R["orange"][4])
    c.set(46, 14, R["orange"][4])

    # Bi-Fold Passenger Boarding Door (접이식 승하차문, x=50..59, y=12..25)
    for y in range(12, 26):
        for x in range(50, 60):
            if x in (50, 59) or y in (12, 25):
                c.set(x, y, R["kuro"][0])
            elif x in (54, 55):
                # Center rubber folding door seal
                c.set(x, y, R["kuro"][0] if x == 54 else R["kuro"][2])
            elif 13 <= y <= 22:
                # Tall twin narrow glass leaves + yellow boarding grab bar inside
                if y in (18, 19) and x in (52, 57):
                    c.set(x, y, R["yellow"][4])  # safety handrail visible inside glass!
                elif (x + y) % 5 == 0:
                    c.set(x, y, R["glass"][5])
                else:
                    c.set(x, y, R["glass"][2] if y < 18 else R["glass"][1])
            else:
                # Lower stepwell dark tread
                c.set(x, y, R["steel"][2] if y == 23 else R["kuro"][1])

    # Rear engine cooling louvers (x=7..12, y=21..23) & vertical bus taillights (x=4..5, y=18..23)
    for ly in (21, 23):
        c.hline(7, 12, ly, R["green"][0])
    c.rect(4, 18, 5, 22, R["red"][4])
    c.set(5, 18, R["orange"][4])
    c.set(5, 20, R["red"][5])

    # Front right bus headlights & turn signal (x=72..75, y=19..22)
    c.rect(72, 19, 75, 21, R["coolwhite"][5])
    c.set(74, 20, R["white"][6])
    c.hline(72, 74, 22, R["orange"][4])

    # --- D. Compact Feeder Bus Wheels ---
    draw_wheel_side(c, cx=20, cy=25, radius=4, style="steel", dualie=True)
    draw_wheel_side(c, cx=63, cy=25, radius=4, style="steel", dualie=False)

    out = OUT_DIR / "mc-prop-kr-maeul-bus-r.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-parcel-truck-l.png (80x32, 5x2)
# Korean high-cube parcel delivery box truck (택배 탑차) facing LEFT in 3/4 view
# ---------------------------------------------------------------------------
def build_parcel_truck_l() -> Path:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 4, 78, y_top=26, y_bot=30)

    # --- A. Left Aerodynamic White Cab + Wind Deflector Facing LEFT (x=3..27, y=2..25) ---
    # 1) Cab 3/4 Roof + Sculpted Aerodynamic Rooftop Wind Deflector (바람막이, x=13..27, y=2..10)
    for y in range(2, 11):
        # Deflector sweeps smoothly up from left front cab (x=15 at y=6) to box front (x=27 at y=2)
        dx0 = max(13, 23 - (y - 2) * 2)
        for x in range(dx0, 28):
            if y == 2 and x < 22:
                continue
            if x == dx0 or y == 2:
                c.set(x, y, R["white"][6] if y > 3 else R["coolwhite"][2])
            elif y == 10:
                c.set(x, y, R["white"][6])  # near cab drip rail
            elif x >= 25:
                c.set(x, y, R["coolwhite"][3])  # deflector rear recess against box
            elif y <= 6:
                # Molded aerodynamic wind deflector slope
                c.set(x, y, R["white"][6] if (x + y) < 28 else R["white"][5])
            else:
                # Near cheek of wind deflector + cab roof strip
                c.set(x, y, R["coolwhite"][4] if y in (7, 8) and x > 18 else R["white"][5])
    # Subtle sculpted groove along aerodynamic deflector side
    c.hline(19, 26, 7, R["coolwhite"][2])

    # 2) Left-Facing 3/4 Angled Windshield & Snub Cab Hood (x=4..15, y=5..16)
    for y in range(5, 16):
        wx0 = max(6, 13 - (y - 4))
        wx1 = 15 - max(0, (y - 5) // 3)
        for x in range(wx0, wx1 + 1):
            if x == wx1:
                c.set(x, y, R["white"][5] if y > 8 else R["coolwhite"][2])  # near/top A-pillar
            elif x == wx0 and y < 12:
                c.set(x, y, R["kuro"][0])
            else:
                diag = (x - 6) + (y - 5)
                if diag in (4, 5):
                    c.set(x, y, R["glass"][6] if diag == 4 else R["glass"][5])
                elif diag == 8:
                    c.set(x, y, R["glass"][4])
                elif y >= 14:
                    c.set(x, y, R["kuro"][1])  # wiper blade
                else:
                    c.set(x, y, R["glass"][2] if y < 10 else R["glass"][1])

    # Short sloped white cab nose/hood on left (x=4..9, y=10..16)
    for y in range(10, 17):
        hx0 = max(4, 7 - (y - 10) // 2)
        hx1 = 9 - (y - 10) // 3
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                c.set(x, y, R["coolwhite"][1])
            elif y <= 12:
                c.set(x, y, R["white"][6])
            else:
                c.set(x, y, R["white"][5])

    # 3) Left-Facing Cab Door, Dipped Driver Window & Headlight (x=3..27, y=11..25)
    for y in range(11, 26):
        x_left = 3 if y >= 16 else max(4, 11 - (y - 11))
        for x in range(x_left, 28):
            if x <= 14 and y <= 15:
                continue
            if x == x_left:
                c.set(x, y, R["coolwhite"][0] if y < 22 else R["kuro"][0])
            elif x == 27:
                c.set(x, y, R["coolwhite"][1])  # cab-to-box gap
            elif 11 <= y <= 17 and 12 <= x <= 25:
                # Driver side window dipping down toward left front (x=12..18)
                if y == 17 and x > 18:
                    c.set(x, y, R["white"][5])
                elif x in (12, 25) or y == 11:
                    c.set(x, y, R["kuro"][1])
                else:
                    diag = (x - 12) + (y - 11)
                    if diag in (5, 6):
                        c.set(x, y, R["glass"][5])
                    elif diag == 9:
                        c.set(x, y, R["glass"][4])
                    else:
                        c.set(x, y, R["glass"][1] if y > 13 else R["glass"][2])
            elif y == 18:
                c.set(x, y, R["white"][6])
            elif y >= 24:
                c.set(x, y, R["coolwhite"][2] if x > 8 else R["kuro"][1])
            else:
                c.set(x, y, R["white"][5] if y < 21 else R["white"][4])

    # Left cab door handle, turn repeater, mirror & left front headlight
    c.vline(11, 15, 23, R["coolwhite"][2])
    c.hline(22, 24, 19, R["kuro"][1])  # door handle on rear of left door
    c.hline(10, 11, 20, R["orange"][4])  # amber side blinker
    # Driver side mirror on arm (x=11..13, y=13..16)
    c.rect(11, 13, 13, 16, R["kuro"][0])
    c.vline(12, 14, 15, R["kuro"][2])
    # Left front vertical headlight & bumper (x=4..6, y=16..20)
    c.rect(4, 16, 6, 20, R["coolwhite"][5])
    c.hline(4, 6, 16, R["orange"][4])
    c.set(5, 18, R["white"][6])
    c.rect(3, 21, 7, 25, R["kuro"][1])
    c.set(5, 23, R["yellow"][4])

    # --- B. Right High-Cube Insulated Aluminum/White Cargo Box (탑차 적재함, x=28..76, y=1..24) ---
    # 1) Broad 3/4 Box Roof Plane (x=28..75, y=1..10 — 10px tall!)
    for y in range(1, 11):
        for x in range(28, 76):
            if y == 1 or x in (28, 75):
                # Anodized aluminum perimeter roof rail + corner castings
                if (x in (28, 29, 74, 75)) and (y in (1, 2, 9, 10)):
                    c.set(x, y, R["steel"][5])
                else:
                    c.set(x, y, R["steel"][3] if y == 1 else R["steel"][4])
            elif y == 10:
                c.set(x, y, R["steel"][5])  # sunlit aluminum side-roof extrusion
            elif y == 2:
                c.set(x, y, R["white"][6])
            elif (x - 28) % 9 == 0:
                # Transverse insulated aluminum roof panel seams
                c.set(x, y, R["coolwhite"][3])
            else:
                c.set(x, y, R["white"][5] if (x + y) % 5 else R["coolwhite"][5])
    # Front amber & rear red clearance marker lamps at roof corners
    c.set(29, 10, R["orange"][4])
    c.set(74, 10, R["red"][4])

    # 2) Insulated White/Aluminum Side Wall + Side Door + Navy & Orange Diagonal Livery (x=28..73, y=11..24)
    for y in range(11, 25):
        for x in range(28, 74):
            if x == 28 or y == 24:
                c.set(x, y, R["steel"][3] if y < 24 else R["steel"][2])
            elif y == 11:
                c.set(x, y, R["coolwhite"][3])  # 1px shadow under roof extrusion
            else:
                # Diagonal Korean parcel logistics speed stripes (CJ/Hanjin style: navy + vibrant orange + gold)
                # Sweeping diagonally up-right across x=46..71, y=12..23
                diag = (x - 48) + (y - 12)
                if 12 <= y <= 23 and 1 <= diag <= 5:
                    c.set(x, y, R["navy"][2] if diag in (1, 5) else R["navy"][3])
                elif 12 <= y <= 23 and 7 <= diag <= 11:
                    c.set(x, y, R["orange"][4] if diag in (8, 9) else R["orange"][3])
                elif 12 <= y <= 23 and 13 <= diag <= 15:
                    c.set(x, y, R["yellow"][4] if diag == 14 else R["orange"][4])
                elif (x - 28) % 11 == 0:
                    c.set(x, y, R["coolwhite"][3])  # vertical insulated panel seam
                else:
                    c.set(x, y, R["white"][5] if y < 20 else R["coolwhite"][4])

    # Curbside parcel access door (옆문, x=32..42, y=12..23) with stainless vertical lock bar
    for y in range(12, 24):
        c.set(32, y, R["steel"][2])
        c.set(42, y, R["steel"][2])
    c.hline(32, 42, 12, R["steel"][2])
    c.hline(32, 42, 23, R["steel"][2])
    # Hinges on left (x=32) & vertical stainless cam-lock rod on right (x=40)
    for hy in (14, 21):
        c.set(33, hy, R["steel"][4])
    c.vline(40, 12, 23, R["steel"][5])
    c.hline(38, 40, 18, R["kuro"][1])  # lock latch handle

    # 3) Right Rear Roll-Up / Double Door Frame & Heavy Latch Hardware (x=73..76, y=2..24)
    for y in range(2, 25):
        c.set(73, y, R["steel"][4])  # rear corner aluminum post
        if y <= 10:
            c.set(74, y, R["steel"][3])
        else:
            # Slight 3/4 glimpse of rear roll-up door slats & vertical locking bar
            c.set(74, y, R["coolwhite"][3] if (y % 2 == 0) else R["coolwhite"][2])
            c.set(75, y, R["steel"][4] if y < 22 else R["kuro"][1])
    # Rear roll-up latch handle (y=18..20), rubber dock bumper (x=75..76, y=23..25) & taillight
    c.rect(74, 18, 76, 19, R["kuro"][1])
    c.set(75, 18, R["steel"][5])
    c.rect(74, 21, 75, 23, R["red"][4])
    c.set(74, 21, R["orange"][4])
    c.rect(75, 24, 76, 25, R["kuro"][0])  # rubber loading-dock bumper block

    # Silver aluminum side underrun guard rails (측면보호대, x=31..50, y=25..26)
    c.hline(31, 50, 25, R["steel"][4])
    c.hline(31, 50, 26, R["steel"][2])
    c.vline(34, 24, 26, R["steel"][3])
    c.vline(47, 24, 26, R["steel"][3])

    # --- C. Wheels (Front under Left Cab + Twin Rear Dualie under Box) ---
    draw_wheel_side(c, cx=17, cy=25, radius=4, style="steel", dualie=False)
    draw_wheel_side(c, cx=59, cy=25, radius=3, style="steel", dualie=True)

    out = OUT_DIR / "mc-prop-kr-parcel-truck-l.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-porter-nose.png (32x48, 2x3)
# Nose-parked 3/4 front-facing Korean 1-ton blue truck (주차된 1톤 파란 트럭 정면)
# ---------------------------------------------------------------------------
def build_porter_nose() -> Path:
    c = Canvas(32, 48)

    # --- A. Cast Shadow (Right & Bottom, matching gold-standard 3/4 vehicle grammar) ---
    for y in range(8, 46):
        c.set(27, y, R["asphalt"][0])
        if y >= 10:
            c.set(28, y, R["asphalt"][1])
    for x in range(6, 29):
        c.set(x, 45, R["asphalt"][0])
        if 7 <= x <= 28:
            c.set(x, 46, R["asphalt"][1])

    # --- B. Olive-Green Cargo Tarp Mound + Cardboard Peek + Headache Rack (y=2..14) ---
    for y in range(2, 14):
        x0 = 7 if y == 2 else (6 if y == 3 else 5)
        x1 = 24 if y == 2 else (25 if y == 3 else 26)
        for x in range(x0, x1 + 1):
            n = h2(x, y, 501)
            if y == 2 or x in (x0, x1):
                c.set(x, y, R["moss"][0])
            elif y <= 4:
                c.set(x, y, R["moss"][5] if x < 18 else R["moss"][4])
            elif 6 <= x <= 11 and 9 <= y <= 12:
                # Corner of brown cardboard box peeking beneath tied tarp flap
                c.set(x, y, R["cedar"][5] if y == 9 else R["cedar"][3])
            else:
                fold = (x + y // 2) % 5
                if fold == 0:
                    c.set(x, y, R["midori"][2])
                elif x < 17:
                    c.set(x, y, R["moss"][4] if (n & 1) else R["moss"][5])
                else:
                    c.set(x, y, R["moss"][3] if (n & 1) else R["midori"][3])

    # Crisscross orange nylon cargo tie-down ropes over tarp mound (y=2..13)
    for rx in (10, 21):
        c.vline(rx, 3, 12, R["orange"][4])
        c.set(rx, 4, R["yellow"][4])
    for i in range(13):
        c.set(9 + i, 4 + (i * 2) // 3, R["orange"][4] if i < 8 else R["orange"][3])
        c.set(22 - i, 4 + (i * 2) // 3, R["orange"][3])

    # Blue steel cab-guard headache rack peeking behind cab roof (y=12..14, x=4..27)
    c.hline(5, 26, 12, R["blue"][2])
    c.set(5, 13, R["blue"][3])
    c.set(26, 13, R["blue"][1])

    # --- C. Blue Cab 3/4 Roof Plane (y=13..20, x=4..27) ---
    for y in range(13, 21):
        x0 = 5 if y == 13 else 4
        x1 = 26 if y == 13 else 27
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, R["navy"][0] if y == 13 else R["blue"][2])
            elif x == x1:
                c.set(x, y, R["navy"][0])
            elif y == 13:
                c.set(x, y, R["blue"][5] if x < 20 else R["blue"][4])
            elif y == 20:
                c.set(x, y, R["blue"][5] if x < 22 else R["blue"][3])  # brow above windshield
            elif x in (11, 15, 20) and 15 <= y <= 18:
                c.set(x, y, R["blue"][3])  # longitudinal pressed roof ribs
            elif x < 16 and y < 18:
                c.set(x, y, R["blue"][5])  # top-left sunlit sheen
            elif x > 22:
                c.set(x, y, R["blue"][3])  # right-side shade
            else:
                c.set(x, y, R["blue"][4])

    # --- D. Wide Angled Blue Cab Windshield + Side Mirrors (y=21..30) ---
    for y in range(21, 31):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["blue"][4] if y > 23 else R["blue"][3])  # left A-pillar
            elif x == 27:
                c.set(x, y, R["navy"][0])
            elif x == 26:
                c.set(x, y, R["blue"][2])  # right A-pillar
            elif x == 5 or y == 21:
                c.set(x, y, R["kuro"][0])  # rubber windshield gasket
            elif y == 30:
                # Black wiper cowl + twin wiper blades
                c.set(x, y, R["kuro"][2] if x in (9, 10, 11, 18, 19, 20) else R["kuro"][0])
            else:
                # Deep tinted cab glass + crisp diagonal sky reflection bands + steering wheel hint
                diag = (x - 6) + (y - 22)
                if y >= 27 and 19 <= x <= 23:
                    # Driver steering wheel rim visible inside right side (LHD)
                    c.set(x, y, R["kuro"][2] if y == 27 else R["kuro"][0])
                elif diag in (4, 5, 6):
                    c.set(x, y, R["glass"][6] if diag == 5 else R["glass"][5])
                elif diag in (12, 13):
                    c.set(x, y, R["glass"][5] if diag == 12 else R["glass"][4])
                elif y == 22 and 14 <= x <= 17:
                    c.set(x, y, R["kuro"][2])  # rearview mirror
                else:
                    c.set(x, y, R["glass"][2] if y < 26 else R["glass"][1])
    # Wiper blade arms angled along y=29
    c.hline(8, 14, 29, R["kuro"][0])
    c.hline(17, 23, 29, R["kuro"][0])

    # Gantried Black Commercial Side Mirrors sticking out on left (x=1..3) & right (x=28..30)
    c.hline(2, 4, 24, R["kuro"][0])
    c.rect(1, 25, 3, 28, R["kuro"][0])
    c.vline(2, 26, 27, R["kuro"][2])
    c.hline(27, 29, 24, R["kuro"][0])
    c.rect(28, 25, 30, 28, R["kuro"][0])
    c.vline(29, 26, 27, R["kuro"][1])

    # --- E. Snub Blue Front Nose, Vertical Headlights, White Korean Plate & Bumper (y=31..45) ---
    # 1) Sculpted snub blue hood/cowl panel (y=31..34, x=4..27)
    for y in range(31, 35):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["blue"][2])
            elif x == 27:
                c.set(x, y, R["navy"][0])
            elif y == 31:
                c.set(x, y, R["blue"][5] if x < 21 else R["blue"][4])
            elif x in (9, 22):
                c.set(x, y, R["blue"][3])  # sculpted V-crease down Porter nose
            else:
                c.set(x, y, R["blue"][4] if x < 21 else R["blue"][3])
    # Silver commercial badge on nose center (x=15..16, y=34)
    c.hline(15, 16, 34, R["steel"][5])

    # 2) Vertical Headlights (x=5..8 & x=23..26, y=34..39) + Radiator Slots (y=35..39)
    for y in range(35, 40):
        for x in range(4, 28):
            if x in (4, 27):
                c.set(x, y, R["navy"][0])
            elif 5 <= x <= 8 or 23 <= x <= 26:
                # Tall vertical Porter headlamp clusters
                if y == 35:
                    c.set(x, y, R["orange"][4] if x in (5, 26) else R["yellow"][4])  # top amber blinker
                elif y in (36, 37):
                    c.set(x, y, R["white"][6] if x in (6, 7, 24, 25) else R["coolwhite"][5])
                else:
                    c.set(x, y, R["glass"][5] if x in (6, 24) else R["coolwhite"][4])
            elif 10 <= x <= 21 and y in (36, 38):
                # Horizontal dark radiator intake slots
                c.set(x, y, R["kuro"][1])
            else:
                c.set(x, y, R["blue"][3] if x < 20 else R["blue"][2])
    # Top amber corner cap of vertical headlights at y=34
    c.hline(5, 7, 34, R["orange"][4])
    c.hline(24, 26, 34, R["orange"][4])

    # 3) Sturdy Bumper + Fog Lamps + White Korean Rectangular License Plate (y=40..43)
    for y in range(40, 44):
        for x in range(4, 28):
            if x in (4, 27) or y == 43:
                c.set(x, y, R["kuro"][0])
            elif y == 40:
                c.set(x, y, R["blue"][2] if x < 22 else R["blue"][1])
            else:
                c.set(x, y, R["kuro"][2] if x < 16 else R["kuro"][1])

    # Round fog lamps in bumper corners (x=6..7 & x=24..25, y=41..42)
    c.rect(6, 41, 7, 42, R["yellow"][4])
    c.set(6, 41, R["white"][6])
    c.rect(24, 41, 25, 42, R["yellow"][4])
    c.set(24, 41, R["white"][6])

    # Crisp White Korean Rectangular License Plate (x=11..20, y=40..42)
    c.rect(10, 40, 21, 42, R["kuro"][0])
    c.rect(11, 40, 20, 41, R["white"][6])
    c.set(11, 40, R["blue"][4])  # Korean modern plate left accent
    for px in (13, 15, 17, 19):
        c.set(px, 41, R["kuro"][2])  # clean plate digit dots (zero English!)
    c.hline(12, 19, 40, R["white"][6])

    # 4) Front Tires & Dark Undercarriage (y=43..46)
    for tx0, tx1 in ((4, 8), (23, 27)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                c.set(x, y, R["kuro"][2] if (x == tx0 + 1 and y < 45) else R["kuro"][0])
    c.hline(9, 22, 44, R["kuro"][0])

    out = OUT_DIR / "mc-prop-kr-porter-nose.png"
    c.save(out)
    return out


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-suv-white-nose.png (32x48, 2x3)
# Nose-parked 3/4 front-facing modern Korean white SUV (주차된 흰색 승합차 정면)
# ---------------------------------------------------------------------------
def build_suv_white_nose() -> Path:
    c = Canvas(32, 48)

    # --- A. Cast Shadow (Right & Bottom) ---
    for y in range(8, 46):
        c.set(27, y, R["asphalt"][0])
        if y >= 10:
            c.set(28, y, R["asphalt"][1])
    for x in range(6, 29):
        c.set(x, 45, R["asphalt"][0])
        if 7 <= x <= 28:
            c.set(x, 46, R["asphalt"][1])

    # --- B. 3/4 Pearl-White SUV Roof + Silver Roof Rails + Dark Panoramic Sunroof (y=2..14) ---
    for y in range(2, 15):
        x0 = 7 if y == 2 else (6 if y == 3 else 5)
        x1 = 24 if y == 2 else (25 if y == 3 else 26)
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0:
                c.set(x, y, R["coolwhite"][2] if y > 2 else R["coolwhite"][1])
            elif x == x1:
                c.set(x, y, R["coolwhite"][0])
            elif 9 <= x <= 22 and 5 <= y <= 13:
                # Dark Panoramic Sunroof (파노라마 선루프)
                if x in (9, 22) or y in (5, 9, 13):
                    c.set(x, y, R["kuro"][0])  # sunroof frame & center crossbar
                else:
                    diag = (x - 10) + (y - 6)
                    if diag in (3, 4, 9):
                        c.set(x, y, R["glass"][4] if diag == 3 else R["glass"][3])
                    else:
                        c.set(x, y, R["glass"][0] if (x + y) & 1 else R["kuro"][1])
            elif x < 16:
                c.set(x, y, R["white"][6] if y < 12 else R["white"][5])
            else:
                c.set(x, y, R["white"][5] if x < 23 else R["coolwhite"][3])

    # Center rear shark-fin antenna on roof (샤크안테나, x=15..16, y=2..4)
    c.vline(15, 2, 4, R["white"][6])
    c.vline(16, 2, 4, R["coolwhite"][2])

    # Raised Silver Anodized Roof Rails (실버 루프랙, x=6..7 & x=24..25, y=3..14)
    for y in range(3, 15):
        mount = y in (4, 9, 14)
        c.set(6, y, R["kuro"][1] if mount else R["steel"][6])
        c.set(7, y, R["steel"][4] if mount else R["steel"][5])
        c.set(24, y, R["steel"][5] if not mount else R["steel"][3])
        c.set(25, y, R["kuro"][1] if mount else R["steel"][4])

    # --- C. Wide Angled SUV Windshield + Pearl-White Side Mirrors (y=15..22) ---
    for y in range(15, 23):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["white"][5] if y > 17 else R["coolwhite"][2])  # sleek A-pillar
            elif x == 27:
                c.set(x, y, R["coolwhite"][0])
            elif x == 26:
                c.set(x, y, R["coolwhite"][3])
            elif x == 5 or y == 15:
                c.set(x, y, R["kuro"][0])
            elif y == 22:
                # Aero wiper cowl + hidden wipers
                c.set(x, y, R["kuro"][2] if x in (9, 10, 18, 19) else R["kuro"][0])
            else:
                diag = (x - 6) + (y - 16)
                if y in (16, 17) and 15 <= x <= 16:
                    c.set(x, y, R["kuro"][1])  # ADAS lane-camera housing at top center
                elif diag in (3, 4, 5):
                    c.set(x, y, R["glass"][6] if diag == 4 else R["glass"][5])
                elif diag in (11, 12):
                    c.set(x, y, R["glass"][5] if diag == 11 else R["glass"][4])
                else:
                    c.set(x, y, R["glass"][2] if y < 19 else R["glass"][1])

    # Body-colored pearl-white aerodynamic side mirrors with amber LED turn strips (y=19..22)
    c.rect(1, 19, 3, 21, R["white"][5])
    c.hline(1, 3, 20, R["orange"][4])
    c.hline(2, 4, 21, R["kuro"][1])
    c.rect(28, 19, 30, 21, R["coolwhite"][4])
    c.hline(28, 30, 20, R["orange"][4])
    c.hline(27, 29, 21, R["kuro"][1])

    # --- D. Sculpted Clamshell Hood, Wide Parametric Dark Grille + LED DRLs & Plate (y=23..45) ---
    # 1) Sculpted Pearl-White Clamshell Hood (볼륨감 있는 보닛, y=23..30, x=4..27)
    for y in range(23, 31):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["coolwhite"][2])
            elif x == 27:
                c.set(x, y, R["coolwhite"][0])
            elif y == 23:
                c.set(x, y, R["white"][6] if x < 22 else R["white"][5])
            elif x == 8 or x == 23:
                # Crisp sculpted SUV power-dome hood character lines
                c.set(x, y, R["coolwhite"][3] if x == 8 else R["coolwhite"][2])
            elif x < 16 and y < 29:
                c.set(x, y, R["white"][6])  # bright top-left pearl sheen
            elif x > 23:
                c.set(x, y, R["coolwhite"][4])
            elif y == 30:
                c.set(x, y, R["white"][4] if x > 18 else R["white"][5])
            else:
                c.set(x, y, R["white"][5])
    # Brushed silver emblem above grille (x=15..16, y=29)
    c.hline(15, 16, 29, R["steel"][4])

    # 2) Signature LED Daytime Running Lights + Split Cube Headlamps + Wide Dark Grille (y=31..38)
    for y in range(31, 39):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["coolwhite"][1])
            elif x == 27:
                c.set(x, y, R["coolwhite"][0])
            elif y == 31:
                # Full-width horizon/fang LED DRL brow (Palisade/Santa Fe/Sorento modern Korean look)
                if 5 <= x <= 9 or 22 <= x <= 26:
                    c.set(x, y, R["white"][6])  # ultra-bright outer DRL blades
                else:
                    c.set(x, y, R["coolwhite"][5])  # center connected LED lightbar
            elif y == 32 and (5 <= x <= 8 or 23 <= x <= 26):
                c.set(x, y, R["glass"][6] if x in (6, 25) else R["coolwhite"][5])
            elif 9 <= x <= 22 and 32 <= y <= 38:
                # Wide Dark Parametric Grille (와이드 다크 파라메트릭 그릴)
                if x in (9, 22) or y in (32, 38):
                    c.set(x, y, R["kuro"][0])
                elif y == 34 and x in (15, 16):
                    c.set(x, y, R["steel"][5])  # front grille radar/emblem accent
                else:
                    # Parametric dark-chrome diamond mesh pattern
                    mesh = (x + y) % 2 == 0
                    c.set(x, y, R["steel"][2] if (mesh and x < 18) else (R["kuro"][2] if mesh else R["kuro"][0]))
            elif (5 <= x <= 7 or 24 <= x <= 26) and 34 <= y <= 37:
                # Vertically stacked lower LED projector headlamp pods inside dark housings
                if y in (34, 36) and x in (6, 25):
                    c.set(x, y, R["white"][6])
                elif x in (6, 25):
                    c.set(x, y, R["glass"][5])
                else:
                    c.set(x, y, R["kuro"][0])
            else:
                # Sculpted pearl-white bumper cheeks
                c.set(x, y, R["white"][5] if x < 12 else R["coolwhite"][3])

    # 3) Lower Bumper + White Korean License Plate + Brushed Silver Skid Plate (y=39..43)
    for y in range(39, 44):
        for x in range(4, 28):
            if x in (4, 27) or y == 43:
                c.set(x, y, R["kuro"][0])
            elif x <= 7 or x >= 24:
                c.set(x, y, R["white"][4] if x <= 7 else R["coolwhite"][2])
            elif y >= 42 and 9 <= x <= 22:
                # Brushed silver SUV lower skid plate with diffuser slots
                c.set(x, y, R["kuro"][1] if x in (12, 16, 19) else R["steel"][5 if y == 42 else 3])
            else:
                c.set(x, y, R["kuro"][1])

    # Crisp White Korean Rectangular License Plate with Left Blue EV/Modern Strip (x=11..20, y=39..41)
    c.rect(10, 39, 21, 41, R["kuro"][0])
    c.rect(11, 39, 20, 40, R["white"][6])
    c.set(11, 40, R["blue"][4])  # authentic modern Korean blue hologram strip on left
    for px in (13, 15, 17, 19):
        c.set(px, 40, R["kuro"][2])

    # 4) Wide SUV Front Tires & Undercarriage (y=42..46)
    for tx0, tx1 in ((4, 8), (23, 27)):
        for y in range(42, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and (y % 2 == 1)
                c.set(x, y, R["kuro"][2] if tread else R["kuro"][0])
    c.hline(9, 22, 44, R["kuro"][0])

    out = OUT_DIR / "mc-prop-kr-suv-white-nose.png"
    c.save(out)
    return out


def main() -> int:
    builders = [
        build_porter_blue_r,
        build_hagwon_van_r,
        build_maeul_bus_r,
        build_parcel_truck_l,
        build_porter_nose,
        build_suv_white_nose,
    ]
    all_ok = True
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, ALLOWED_RGB, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{rep.path.name:32s} {rep.width:2d}x{rep.height:2d}  "
            f"opaque={rep.opaque_pixels:4d}  colors={rep.unique_colors:2d}  "
            f"pv={rep.palette_violations}  av={rep.alpha_violations}  "
            f"pure_black={rep.pure_black_pixels}  sha256={rep.pixel_sha256}  [{status}]"
        )
        if not rep.ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
