#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c14_cyberpunk_stalls (6 3/4 cyberpunk stalls & vending props).

Strictly uses harness/object-gen-v2/palettes/fable-city.json with binary alpha (0 or 255)
and material-tinted outlines (zero #000000).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def shadow_base(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque 2-tone ground contact shadow shifted down-right (light from top-left)."""
        outer = self.c("asphalt", 0)
        core = self.c("ink", 0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x == x0 and y == y0) or (x == x1 and y == y0) or (x == x0 and y == y1):
                    continue
                edge = x in (x0, x1) or y == y1
                self.px(x, y, outer if edge else core)

    def save(self, out_path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_path)


def make_yatai_cyberware_stall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """48x48 (3x3): Cyberpunk back-alley cyberware stall."""
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # 1. Opaque ground shadow (shifted right & down)
    cv.shadow_base(3, 40, 46, 46)
    cv.rect(5, 42, 44, 45, c("ink", 0))
    cv.hline(7, 45, 46, c("asphalt", 0))
    cv.px(46, 41, c("asphalt", 0))

    # 2. Structural rear/interior dark recess (y=15..26)
    cv.rect(6, 15, 41, 26, c("kuro", 0))
    cv.rect(8, 16, 39, 25, c("ink", 0))
    # Subtle back-wall tech paneling
    for x in range(9, 39, 6):
        cv.vline(x, 16, 24, c("kuro", 1))
    cv.hline(9, 38, 20, c("kuro", 1))

    # Diagnostic oscilloscope monitor inside left-back (x=13..21, y=17..23)
    cv.rect(13, 17, 21, 23, c("steel", 1))
    cv.hline(13, 21, 17, c("steel", 3))
    cv.rect(14, 18, 20, 22, c("glass", 0))
    cv.rect(14, 19, 20, 21, c("teal", 0))
    # Glowing cyan/green neural waveform
    wave = [(14, 20), (15, 20), (16, 19), (17, 21), (18, 18), (19, 20), (20, 20)]
    for wx, wy in wave:
        cv.px(wx, wy, c("teal", 5) if wy <= 19 else c("teal", 4))
    cv.px(18, 18, c("coolwhite", 5))
    cv.px(20, 23, c("orange", 4))

    # Hanging chrome spinal/cybernetic parts & wetware canisters (x=23..34, y=17..24)
    cv.hline(23, 34, 17, c("steel", 2))
    # Hanging spine/arm frame
    cv.vline(25, 18, 23, c("steel", 4))
    cv.px(24, 19, c("steel", 3))
    cv.px(26, 19, c("steel", 2))
    cv.px(24, 21, c("steel", 3))
    cv.px(26, 21, c("teal", 4))
    # Wetware jars on shelf (x=28..34, y=19..23)
    cv.hline(28, 34, 23, c("steel", 2))
    cv.rect(28, 19, 29, 22, c("teal", 3))
    cv.px(28, 19, c("teal", 5))
    cv.px(28, 18, c("steel", 3))
    cv.rect(31, 19, 32, 22, c("pink", 3))
    cv.px(31, 20, c("pink", 5))
    cv.px(31, 18, c("steel", 3))
    cv.vline(34, 20, 22, c("orange", 4))

    # Steel corner support poles
    for px_x in (6, 40):
        cv.vline(px_x, 15, 31, c("steel", 1))
        cv.vline(px_x + 1, 15, 31, c("steel", 3) if px_x == 6 else c("steel", 2))
        cv.vline(px_x - 1 if px_x == 6 else px_x + 2, 16, 31, c("kuro", 0))

    # Hanging Cyan Holo-Lanterns (left x=9..12, right x=35..38, y=16..22)
    for lx in (9, 35):
        cv.hline(lx + 1, lx + 2, 16, c("kuro", 1))
        cv.hline(lx, lx + 3, 17, c("steel", 2))
        cv.rect(lx, 18, lx + 3, 21, c("teal", 2))
        cv.rect(lx + 1, 18, lx + 2, 21, c("teal", 4))
        cv.px(lx + 1, 19, c("coolwhite", 5))
        cv.px(lx + 2, 19, c("teal", 5))
        cv.px(lx + 1, 20, c("glass", 6))
        cv.hline(lx, lx + 3, 22, c("steel", 1))
        # Subtle cyan bounce on adjacent steel post
        if lx == 9:
            cv.vline(7, 18, 21, c("glass", 4))
        else:
            cv.vline(40, 18, 21, c("glass", 3))

    # 3. Sloped 3/4 Canopy (y=2..16, ~33% height): Left corrugated steel + Right indigo tarp
    # Ridge beam (y=2..3)
    cv.hline(5, 41, 2, c("steel", 1))
    cv.hline(6, 40, 3, c("steel", 5))
    cv.hline(6, 40, 4, c("steel", 3))

    # Left corrugated steel sheets (x=3..28, y=4..15) sloping down-forward
    for y in range(4, 16):
        inset = max(0, (8 - y) // 2)
        x_start = 3 + inset
        cv.px(x_start, y, c("steel", 0))
        for x in range(x_start + 1, 29):
            rib = (x - 4) % 4
            shade_shift = 1 if y < 9 else (0 if y < 13 else -1)
            if rib == 0:
                col = c("steel", 5 + min(1, max(0, shade_shift)))
            elif rib == 1:
                col = c("ibushi", 4 + shade_shift)
            elif rib == 2:
                col = c("steel", 2 + max(0, shade_shift))
            else:
                col = c("kuro", 1 if y >= 11 else 2)
            cv.px(x, y, col)
        # Front eave thickness at y=15
    cv.hline(3, 28, 15, c("steel", 4))
    cv.hline(3, 28, 16, c("kuro", 1))
    for x in range(4, 28, 4):
        cv.px(x, 16, c("steel", 2))

    # Weathering patch & bolted plate on corrugated roof (x=14..20, y=7..11)
    cv.rect(15, 8, 19, 11, c("rooftile", 2))
    cv.hline(15, 19, 8, c("rooftile", 4))
    cv.px(15, 9, c("rooftile", 3))
    cv.px(19, 11, c("wood", 1))

    # Right sloped Indigo/Navy Tarp stretched over canopy (x=28..44, y=4..16)
    cv.vline(28, 4, 16, c("navy", 0))
    for y in range(4, 16):
        x_end = 42 + (y - 4) // 4
        cv.px(x_end, y, c("navy", 0))
        for x in range(29, x_end):
            # Diagonal tarp folds
            fold = (x + y) % 6
            if y == 4:
                col = c("navy", 4)
            elif fold == 0:
                col = c("blue", 4 if y < 10 else 3)
            elif fold in (1, 2):
                col = c("navy", 3 if y < 11 else 2)
            elif fold in (3, 4):
                col = c("navy", 2 if y < 12 else 1)
            else:
                col = c("navy", 1)
            cv.px(x, y, col)
    # Scalloped tarp front flap (y=15..17, x=29..44)
    for x in range(29, 44):
        flap_low = 16 + (1 if (x % 4) in (1, 2) else 0)
        cv.px(x, 15, c("blue", 3))
        cv.px(x, flap_low, c("navy", 0))
        if flap_low == 17:
            cv.px(x, 16, c("navy", 2))
    # Brass tarp grommets
    for gx in (30, 35, 40):
        cv.px(gx, 5, c("yellow", 3))

    # Rooftop holo-transceiver / AC unit (x=22..31, y=1..6)
    cv.rect(22, 1, 30, 5, c("kuro", 1))
    cv.rect(23, 1, 29, 3, c("steel", 4))
    cv.hline(23, 29, 1, c("steel", 5))
    cv.rect(23, 4, 29, 5, c("steel", 2))
    cv.px(24, 4, c("teal", 4))
    cv.px(25, 4, c("teal", 5))
    cv.px(28, 4, c("orange", 4))
    # Small antenna mast on left ridge
    cv.vline(9, 0, 3, c("steel", 3))
    cv.px(9, 0, c("teal", 5))
    # Curved roof cable from unit to canopy edge
    for cx_p, cy_p in [(31, 4), (32, 5), (33, 6), (33, 7)]:
        cv.px(cx_p, cy_p, c("kuro", 0))

    # 4. Visible 3/4 Steel Workbench Counter Tabletop (x=5..42, y=25..31)
    cv.hline(6, 41, 25, c("steel", 1))
    cv.rect(5, 26, 42, 29, c("steel", 3))
    cv.hline(6, 41, 26, c("steel", 4))
    # Anti-static dark workmat in center-left & right
    cv.rect(8, 26, 21, 29, c("ibushi", 2))
    cv.hline(8, 21, 26, c("ibushi", 3))
    # Sunlit front bevel & dark under-lip
    cv.hline(5, 42, 30, c("steel", 5))
    cv.px(5, 30, c("steel", 2))
    cv.px(42, 30, c("steel", 2))
    cv.hline(5, 42, 31, c("kuro", 0))
    cv.vline(5, 26, 30, c("steel", 1))
    cv.vline(42, 26, 30, c("kuro", 1))

    # Counter Prop A: Articulated Chrome Cyber-Arm on workbench (x=9..20, y=25..29)
    # Shoulder socket
    cv.rect(9, 26, 11, 28, c("orange", 3))
    cv.px(10, 26, c("yellow", 4))
    # Chrome forearm & elbow joint
    cv.hline(12, 17, 27, c("coolwhite", 5))
    cv.hline(12, 17, 28, c("steel", 4))
    cv.px(14, 27, c("teal", 4))  # glowing cyan power seam
    cv.px(15, 27, c("teal", 5))
    # Cyber-hand fingers splayed at x=18..20
    cv.px(18, 26, c("coolwhite", 4))
    cv.px(19, 26, c("steel", 5))
    cv.px(18, 27, c("coolwhite", 5))
    cv.px(20, 27, c("steel", 4))
    cv.px(18, 28, c("steel", 3))
    cv.px(19, 28, c("steel", 5))

    # Counter Prop B: Glowing Neural Chips Case (x=23..31, y=26..29)
    cv.rect(23, 26, 31, 29, c("kuro", 0))
    cv.rect(24, 27, 30, 28, c("navy", 1))
    cv.px(24, 27, c("teal", 5))
    cv.px(26, 27, c("teal", 4))
    cv.px(28, 27, c("yellow", 4))
    cv.px(30, 27, c("pink", 4))
    cv.px(25, 28, c("teal", 4))
    cv.px(27, 28, c("orange", 4))
    cv.px(29, 28, c("teal", 5))

    # Counter Prop C: Angled Diagnostic Pad & Soldering Iron (x=33..40, y=25..29)
    cv.rect(33, 25, 38, 28, c("steel", 1))
    cv.rect(34, 26, 37, 27, c("glass", 5))
    cv.px(34, 26, c("coolwhite", 5))
    cv.px(36, 27, c("teal", 4))
    cv.px(39, 28, c("orange", 4))
    cv.px(40, 27, c("steel", 4))

    # 5. Front Industrial Counter Apron, Recessed Holo-Sign & Draped Cables (y=32..42)
    cv.rect(6, 32, 41, 41, c("kuro", 2))
    cv.vline(6, 32, 41, c("kuro", 0))
    cv.vline(41, 32, 41, c("kuro", 0))
    cv.hline(6, 41, 42, c("kuro", 0))
    # Recessed metallic bays
    cv.rect(8, 33, 14, 40, c("steel", 1))
    cv.hline(8, 14, 33, c("kuro", 0))
    # Amber/dark hazard stripe along top of left bay
    for hx in range(8, 15):
        cv.px(hx, 34, c("yellow", 3) if hx % 2 == 0 else c("kuro", 1))
    # Louver vents
    cv.hline(9, 13, 36, c("kuro", 0))
    cv.hline(9, 13, 38, c("kuro", 0))

    # Center recessed glowing cyan cyberware emblem (x=16..26, y=33..40)
    cv.rect(16, 33, 26, 40, c("navy", 0))
    cv.rect(17, 34, 25, 39, c("glass", 1))
    # Stylized cyber-hand / circuit icon in cyan
    cv.hline(19, 23, 35, c("teal", 4))
    cv.px(18, 36, c("teal", 3))
    cv.hline(20, 22, 36, c("coolwhite", 5))
    cv.px(24, 36, c("teal", 4))
    cv.hline(19, 23, 37, c("teal", 5))
    cv.px(21, 38, c("teal", 4))
    cv.px(18, 38, c("orange", 4))

    # Right bay + draped braided power cables (x=28..39, y=33..40)
    cv.rect(28, 33, 39, 40, c("steel", 1))
    cv.hline(28, 39, 33, c("kuro", 0))
    # Draped cyan & crimson cables
    for cx_p, cy_p in [(29, 32), (30, 34), (31, 36), (33, 37), (35, 37), (37, 35), (38, 33)]:
        cv.px(cx_p, cy_p, c("teal", 3))
        cv.px(cx_p, cy_p + 1, c("kuro", 0))
    for cx_p, cy_p in [(31, 32), (32, 34), (34, 35), (36, 34), (37, 32)]:
        cv.px(cx_p, cy_p, c("red", 3))

    # 6. Flanking 3/4 Props: Left Battery Crate (x=1..8, y=34..43) & Right Coolant Tank (x=40..45, y=34..43)
    # Left 3/4 cyber-crate
    cv.rect(1, 34, 8, 43, c("tile", 0))
    cv.rect(2, 35, 7, 37, c("tile", 4))  # 3/4 top lid!
    cv.hline(2, 7, 35, c("tile", 5))
    cv.hline(2, 7, 38, c("tile", 2))
    cv.rect(2, 39, 7, 42, c("tile", 1))
    cv.hline(3, 6, 40, c("orange", 4))  # glowing charge bar
    cv.px(3, 40, c("yellow", 4))

    # Right 3/4 pressurized coolant cylinder
    cv.hline(41, 44, 34, c("teal", 1))
    cv.rect(41, 35, 44, 36, c("teal", 4))  # 3/4 cylinder top
    cv.px(42, 35, c("teal", 5))
    cv.rect(40, 37, 45, 42, c("steel", 1))
    cv.vline(41, 37, 42, c("steel", 4))
    cv.vline(42, 37, 42, c("steel", 3))
    cv.vline(43, 37, 42, c("steel", 2))
    cv.vline(45, 36, 42, c("kuro", 0))
    cv.hline(41, 44, 39, c("teal", 3))
    cv.hline(40, 44, 43, c("kuro", 0))

    return cv


def make_yatai_skewer_stall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """48x48 (3x3): Neon night-market yakitori skewer yatai stall."""
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # 1. Ground shadows for main stall + 2 foreground stools + side gas cylinder
    cv.shadow_base(5, 39, 46, 44)
    cv.shadow_base(13, 42, 22, 46)
    cv.shadow_base(27, 42, 36, 46)

    # 2. Warm dark interior kitchen recess (y=15..26)
    cv.rect(7, 15, 40, 26, c("darkwood", 0))
    cv.rect(9, 16, 38, 25, c("darkwood", 1))
    # Back shelf with sake/sauce bottles & menu fuda wooden tags
    cv.hline(12, 36, 22, c("wood", 2))
    for bx, ramp_n, idx in [(26, "green", 3), (28, "cha", 4), (31, "cream", 4), (34, "teal", 3)]:
        cv.vline(bx, 19, 21, c(ramp_n, idx))
        cv.px(bx, 18, c("cream", 5))
    # Warm ambient lantern glow inside left-center
    cv.rect(11, 19, 18, 24, c("wood", 2))
    cv.rect(12, 21, 16, 24, c("orange", 1))

    # Wooden corner posts (hinoki/cedar)
    for px_x in (7, 39):
        cv.vline(px_x, 15, 31, c("wood", 0))
        cv.vline(px_x + 1, 15, 31, c("cedar", 3) if px_x == 7 else c("wood", 3))
        cv.vline(px_x + 2, 15, 31, c("wood", 1))

    # 3. Pitched Weathered Corrugated Awning (y=2..15, ~30-33% height)
    # Wooden ridge pole at y=2..3
    cv.hline(5, 42, 2, c("wood", 0))
    cv.hline(6, 41, 3, c("cedar", 4))
    cv.hline(6, 41, 4, c("wood", 3))

    # Sloped weathered corrugated metal sheets (x=3..44, y=4..14)
    for y in range(4, 15):
        inset = max(0, (8 - y) // 2)
        x0 = 3 + inset
        x1 = 44 - inset
        cv.px(x0, y, c("kuro", 0))
        cv.px(x1, y, c("kuro", 0))
        for x in range(x0 + 1, x1):
            rib = (x - 4) % 4
            # Oxidized warm rust patch on right-center panel (x=27..35, y=6..12)
            in_patch = 27 <= x <= 35 and 6 <= y <= 12
            if in_patch:
                if rib == 0:
                    col = c("rooftile", 4 if y < 10 else 3)
                elif rib in (1, 2):
                    col = c("brick", 3 if y < 10 else 2)
                else:
                    col = c("wood", 1)
            else:
                hi = 1 if y < 9 else 0
                if rib == 0:
                    col = c("ibushi", 5 + hi)
                elif rib == 1:
                    col = c("ibushi", 4 + hi)
                elif rib == 2:
                    col = c("ibushi", 2 + hi)
                else:
                    col = c("ibushi", 1)
            cv.px(x, y, col)

    # Wooden rafter tails & eave trim at y=15, plus subtle cyberpunk neon tube under right eave
    cv.hline(3, 44, 15, c("wood", 1))
    for rx in range(5, 43, 4):
        cv.px(rx, 15, c("cedar", 4))
        cv.px(rx + 1, 15, c("wood", 2))
    # Subtle cyan neon accent bar tucked under right awning lip
    cv.hline(31, 41, 15, c("teal", 4))
    cv.hline(33, 39, 15, c("teal", 5))

    # Galvanized grill exhaust chimney hood on left roof (x=9..15, y=0..7)
    cv.rect(10, 1, 14, 6, c("steel", 1))
    cv.vline(11, 1, 6, c("steel", 5))
    cv.vline(12, 1, 6, c("steel", 3))
    cv.vline(13, 1, 6, c("steel", 2))
    cv.hline(9, 15, 1, c("steel", 4))
    cv.hline(10, 14, 0, c("steel", 5))
    cv.hline(9, 15, 7, c("kuro", 1))

    # 4. Warm Paper Cho-chin Lantern (left x=3..8, y=16..24) + Fluttering Crimson Noren (x=11..38, y=16..21)
    # Lantern
    cv.hline(5, 6, 16, c("kuro", 0))
    cv.hline(4, 7, 17, c("kuro", 1))
    cv.rect(3, 18, 8, 22, c("red", 2))
    cv.rect(4, 18, 7, 22, c("orange", 3))
    cv.rect(4, 19, 7, 21, c("orange", 4))
    cv.rect(5, 19, 6, 21, c("yellow", 5))
    cv.px(5, 20, c("red", 2))  # kanji stroke on lantern
    cv.hline(4, 7, 23, c("kuro", 1))
    cv.hline(5, 6, 24, c("orange", 3))

    # 4-panel fluttering crimson noren curtain (x=11..38, y=16..21)
    panels = [(11, 16, 0), (18, 23, -1), (25, 30, 0), (32, 37, -1)]
    cv.hline(10, 38, 16, c("cedar", 5))  # bamboo noren rod
    for px0, px1, lift in panels:
        y_bot = 21 + lift
        for py in range(17, y_bot + 1):
            for px_i in range(px0, px1 + 1):
                if px_i == px0:
                    col = c("red", 1)
                elif px_i == px1:
                    col = c("red", 0)
                elif py == 17:
                    col = c("red", 4)
                elif py == y_bot:
                    col = c("aka", 5)
                else:
                    col = c("red", 3 if (px_i + py) % 3 != 0 else 2)
                cv.px(px_i, py, col)
        # Crisp white/cream crest & kana strokes on each panel
        mid_x = (px0 + px1) // 2
        cv.px(mid_x, 18, c("cream", 6))
        cv.px(mid_x + 1, 19, c("cream", 5))
        cv.px(mid_x, 19 + lift + 1 if lift == 0 else 19, c("cream", 6))

    # 5. Visible 3/4 Hinoki Wood Counter Tabletop (x=6..41, y=25..31)
    cv.hline(6, 41, 25, c("wood", 1))
    cv.rect(6, 26, 41, 29, c("cedar", 4))
    cv.hline(7, 40, 26, c("cedar", 5))
    cv.hline(7, 40, 28, c("cedar", 3))
    cv.hline(6, 41, 30, c("cedar", 6))  # bright sunlit 3/4 front edge
    cv.hline(6, 41, 31, c("wood", 0))
    cv.vline(6, 26, 30, c("wood", 1))
    cv.vline(41, 26, 30, c("wood", 0))

    # Smoking Charcoal Yakitori Grill on counter (x=9..23, y=25..29)
    cv.rect(9, 25, 23, 29, c("steel", 1))
    cv.hline(9, 23, 25, c("steel", 4))
    cv.rect(10, 26, 22, 28, c("red", 1))
    # Glowing binchotan charcoal embers
    for ex in range(10, 23, 2):
        cv.px(ex, 27, c("orange", 4))
        cv.px(ex + 1, 27, c("red", 3))
    cv.px(13, 27, c("yellow", 5))
    cv.px(19, 27, c("yellow", 4))
    # 5 yakitori skewers across grill bars
    for sx in (11, 14, 16, 19, 21):
        cv.px(sx, 25, c("rooftile", 4))
        cv.px(sx, 26, c("cha", 5))
        cv.px(sx, 27, c("foliage", 4) if sx in (14, 19) else c("rooftile", 5))
        cv.px(sx, 28, c("cha", 4))
        cv.px(sx, 29, c("cream", 5))  # bamboo handle sticking forward!
    # Savory smoke wisps rising above grill (y=22..24)
    for smx, smy, smi in [(12, 24, 4), (13, 23, 5), (17, 24, 3), (18, 23, 5), (18, 22, 3), (21, 24, 4)]:
        cv.px(smx, smy, c("white", smi))

    # Tare sauce glazed earthenware jars & bamboo skewer holder (x=25..33, y=25..29)
    cv.rect(25, 26, 27, 28, c("cha", 2))
    cv.px(26, 25, c("red", 4))
    cv.px(25, 26, c("cha", 4))
    cv.rect(29, 26, 31, 28, c("cha", 1))
    cv.px(30, 25, c("cream", 5))
    cv.px(29, 26, c("cha", 3))
    # Serving plate & neon melon-soda cup (x=34..39, y=26..29)
    cv.rect(34, 27, 37, 28, c("white", 5))
    cv.px(35, 27, c("rooftile", 4))
    cv.px(36, 27, c("rooftile", 5))
    cv.vline(39, 26, 28, c("teal", 4))
    cv.px(39, 26, c("teal", 5))

    # 6. Wooden Slatted Yatai Front Body (y=32..40) + Side Propane Tank (x=41..45)
    cv.rect(7, 32, 40, 40, c("wood", 2))
    cv.vline(7, 32, 40, c("wood", 0))
    cv.vline(40, 32, 40, c("wood", 0))
    cv.hline(7, 40, 40, c("wood", 0))
    for sx in range(8, 40):
        if sx % 3 == 0:
            cv.vline(sx, 32, 39, c("wood", 1))
        elif sx % 3 == 1:
            cv.vline(sx, 32, 39, c("cedar", 3 if sx < 20 else 2))
        else:
            cv.vline(sx, 32, 39, c("wood", 2))
    # Horizontal wooden brace & yatai cart wheel peek on bottom-left
    cv.hline(8, 39, 35, c("wood", 1))
    cv.rect(8, 38, 11, 42, c("kuro", 1))
    cv.rect(9, 39, 10, 41, c("steel", 3))

    # Side LP gas cylinder on right (x=41..45, y=33..41)
    cv.hline(42, 44, 33, c("steel", 3))
    cv.rect(41, 34, 44, 35, c("steel", 4))  # 3/4 top shoulder
    cv.rect(41, 36, 45, 41, c("ibushi", 2))
    cv.vline(41, 36, 40, c("ibushi", 4))
    cv.vline(45, 35, 41, c("kuro", 0))
    cv.hline(41, 44, 37, c("red", 3))  # warning band
    cv.hline(41, 45, 41, c("kuro", 0))

    # 7. Two 3/4 Street Stools in Foreground (Stool 1: x=13..20, Stool 2: x=27..34, y=36..44)
    for stx in (13, 27):
        # 3/4 round/beveled crimson vinyl cushion top (y=36..39)
        cv.hline(stx + 1, stx + 6, 36, c("red", 1))
        cv.rect(stx, 37, stx + 7, 38, c("red", 3))
        cv.hline(stx + 1, stx + 6, 37, c("red", 4))
        cv.hline(stx + 2, stx + 4, 37, c("red", 5))
        cv.hline(stx, stx + 7, 39, c("red", 0))
        # Tubular steel legs + footrest ring (y=40..44)
        cv.vline(stx + 1, 40, 44, c("steel", 3))
        cv.vline(stx + 2, 40, 44, c("kuro", 0))
        cv.vline(stx + 5, 40, 44, c("steel", 2))
        cv.vline(stx + 6, 40, 44, c("kuro", 0))
        cv.hline(stx + 2, stx + 5, 42, c("steel", 2))

    return cv


def make_vending_trio(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """48x32 (3x2): Bank of 3 side-by-side cyberpunk vending machines in 3/4 view."""
    cv = Canvas(48, 32, ramps)
    c = cv.c

    # 1. Opaque ground shadow (shifted right & down)
    cv.shadow_base(3, 27, 46, 30)
    cv.rect(44, 24, 46, 29, c("asphalt", 0))
    cv.rect(44, 25, 45, 29, c("ink", 0))

    # Machine X ranges: M1=2..15 (Cyan Energy), M2=16..29 (Amber Noodle), M3=30..43 (Crimson Cola) + 44..45 3/4 right side
    specs = [
        (2, 15, "navy", "teal", "cyan"),
        (16, 29, "kuro", "orange", "amber"),
        (30, 43, "red", "red", "cola"),
    ]

    for x0, x1, body_r, acc_r, kind in specs:
        # 2. Sunlit 3/4 Beveled Steel Roof (y=2..9, ~28% of 32px height)
        cv.hline(x0 + 1, x1 - 1, 2, c("steel", 1))
        cv.rect(x0, 3, x1, 8, c("steel", 3))
        cv.hline(x0 + 1, x1 - 1, 3, c("steel", 5))
        cv.hline(x0 + 1, x1 - 1, 4, c("steel", 4))
        cv.vline(x0, 3, 8, c("steel", 1))
        cv.vline(x1, 3, 8, c("kuro", 0))
        # Louvered top cooling vents
        cv.hline(x0 + 3, x0 + 7, 5, c("steel", 1))
        cv.hline(x0 + 3, x0 + 7, 7, c("steel", 1))
        # Front beveled brow with brand accent trim (y=9..10)
        cv.hline(x0, x1, 9, c(acc_r, 4))
        cv.hline(x0 + 1, x1 - 2, 9, c(acc_r, 5))
        cv.hline(x0, x1, 10, c(body_r, 1))

        # 3. Main Chassis Front Face (y=10..27)
        if kind == "cyan":
            cv.rect(x0, 10, x1, 27, c("navy", 2))
            cv.vline(x0, 10, 27, c("navy", 0))
            cv.vline(x0 + 1, 10, 26, c("navy", 3))
            cv.vline(x1, 10, 27, c("navy", 0))
        elif kind == "amber":
            cv.rect(x0, 10, x1, 27, c("kuro", 2))
            cv.vline(x0, 10, 27, c("kuro", 0))
            cv.vline(x0 + 1, 10, 26, c("kuro", 3))
            cv.vline(x1, 10, 27, c("kuro", 0))
            cv.hline(x0 + 1, x1 - 1, 10, c("orange", 3))
        else:
            cv.rect(x0, 10, x1, 27, c("red", 2))
            cv.vline(x0, 10, 27, c("red", 0))
            cv.vline(x0 + 1, 10, 26, c("red", 3))
            cv.vline(x1, 10, 27, c("red", 0))

        # 4. Glowing Recessed Display Window (x0+2 .. x1-4, y=11..20)
        wx0, wx1 = x0 + 2, x1 - 4
        cv.rect(wx0, 11, wx1, 20, c("glass", 0))
        cv.hline(wx0, wx1, 11, c("coolwhite", 4) if kind != "amber" else c("yellow", 4))

        if kind == "cyan":
            # Shelves of glowing cyan/lime/white energy cans
            cv.hline(wx0, wx1, 15, c("steel", 2))
            cv.hline(wx0, wx1, 19, c("steel", 2))
            cans_top = [("teal", 5), ("teal", 4), ("green", 4), ("coolwhite", 5)]
            cans_bot = [("blue", 4), ("teal", 5), ("yellow", 4), ("teal", 4)]
            for idx_c, (cr, ci) in enumerate(cans_top):
                cx_c = wx0 + 1 + idx_c * 2
                if cx_c <= wx1:
                    cv.vline(cx_c, 13, 14, c(cr, ci))
            for idx_c, (cr, ci) in enumerate(cans_bot):
                cx_c = wx0 + 1 + idx_c * 2
                if cx_c <= wx1:
                    cv.vline(cx_c, 17, 18, c(cr, ci))
            # Diagonal glass reflection
            cv.px(wx0 + 1, 12, c("glass", 6))
            cv.px(wx0 + 2, 13, c("glass", 5))
        elif kind == "amber":
            # Warm noodle cup showcase + glowing steam cup emblem
            cv.rect(wx0, 12, wx1, 19, c("darkwood", 1))
            cv.hline(wx0, wx1, 15, c("orange", 2))
            # Top row noodle cups
            for cx_c in (wx0 + 1, wx0 + 3, wx0 + 5, wx0 + 7):
                if cx_c <= wx1:
                    cv.px(cx_c, 13, c("white", 5))
                    cv.px(cx_c, 14, c("orange", 4) if cx_c % 4 == 0 else c("red", 3))
            # Bottom glowing hot noodle icon & hot-water port
            cv.rect(wx0 + 1, 17, wx0 + 4, 19, c("orange", 4))
            cv.hline(wx0 + 1, wx0 + 4, 17, c("yellow", 5))
            cv.px(wx0 + 2, 16, c("white", 5))
            cv.rect(wx1 - 2, 17, wx1 - 1, 19, c("kuro", 0))
            cv.px(wx1 - 2, 17, c("red", 4))
        else:
            # Crimson synth-cola bottles & cans
            cv.hline(wx0, wx1, 15, c("steel", 2))
            cv.hline(wx0, wx1, 19, c("steel", 2))
            cans_top = [("red", 4), ("white", 5), ("red", 5), ("pink", 4)]
            cans_bot = [("blue", 4), ("red", 4), ("orange", 4), ("red", 5)]
            for idx_c, (cr, ci) in enumerate(cans_top):
                cx_c = wx0 + 1 + idx_c * 2
                if cx_c <= wx1:
                    cv.vline(cx_c, 13, 14, c(cr, ci))
            for idx_c, (cr, ci) in enumerate(cans_bot):
                cx_c = wx0 + 1 + idx_c * 2
                if cx_c <= wx1:
                    cv.vline(cx_c, 17, 18, c(cr, ci))
            cv.px(wx0 + 1, 12, c("glass", 5))

        # 5. Right Control Strip: Cred Reader, Coin Slot & Selection LEDs (x1-2 .. x1-1)
        sx = x1 - 2
        cv.rect(sx, 12, sx + 1, 20, c("kuro", 1))
        cv.px(sx, 13, c("teal", 5) if kind != "amber" else c("orange", 4))
        cv.px(sx + 1, 13, c("teal", 3))
        cv.px(sx, 15, c("yellow", 4))
        cv.px(sx, 17, c("green", 4))
        cv.px(sx, 19, c("steel", 4))

        # 6. Recessed Pickup Flap & Kickplate (y=22..28)
        cv.rect(wx0, 22, wx1, 25, c("kuro", 0))
        cv.hline(wx0, wx1, 22, c("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 24, c("kuro", 1))
        # Subtle glow spill on pickup lip
        cv.px(wx0 + 2, 23, c(acc_r, 3))
        cv.hline(x0, x1, 27, c("kuro", 0))
        cv.px(x0 + 1, 28, c("kuro", 1))
        cv.px(x1 - 1, 28, c("kuro", 1))

    # Shared armored power conduit & junction boxes across the 3 sunlit roofs (y=3..6)
    cv.hline(5, 40, 4, c("kuro", 1))
    for jx in (14, 15, 28, 29):
        cv.px(jx, 4, c("yellow", 3))
    # Small cyber-beacon on M1 roof & exhaust unit on M3 roof
    cv.rect(10, 1, 12, 3, c("steel", 2))
    cv.px(11, 1, c("teal", 5))
    cv.rect(38, 2, 41, 4, c("steel", 4))
    cv.px(40, 3, c("orange", 4))

    # Visible 3/4 Right Side Return Panel on M3 (x=44..45, y=4..27) for solid 3D depth
    cv.vline(44, 4, 9, c("steel", 2))
    cv.vline(45, 5, 27, c("red", 0))
    cv.vline(44, 10, 26, c("red", 1))
    cv.px(44, 14, c("red", 0))
    cv.px(44, 16, c("red", 0))

    return cv


def make_vending_duo_rb(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """32x32 (2x2): Pair of red-and-blue cyberpunk street drink vending machines in 3/4 view."""
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Ground shadow (shifted right & down)
    cv.shadow_base(3, 27, 30, 30)
    cv.rect(28, 24, 30, 29, c("asphalt", 0))
    cv.rect(28, 25, 29, 29, c("ink", 0))

    # Left Red Machine (x=2..14) & Right Blue Machine (x=15..27) + 3/4 right depth (x=28..29)
    machines = [
        (2, 14, "red", "orange"),
        (15, 27, "blue", "teal"),
    ]

    for x0, x1, main_r, glow_r in machines:
        # 2. Angled 3/4 Steel & Painted Roof (y=2..9, ~26% of 32px height)
        cv.hline(x0 + 1, x1 - 1, 2, c("steel", 1))
        cv.rect(x0, 3, x1, 8, c("steel", 3))
        cv.hline(x0 + 1, x1 - 1, 3, c("steel", 5))
        # Painted outer roof bevels matching machine color
        cv.hline(x0 + 1, x1 - 1, 8, c(main_r, 4))
        cv.vline(x0, 3, 8, c(main_r, 1))
        cv.vline(x0 + 1, 4, 8, c(main_r, 3))
        cv.vline(x1, 3, 8, c("kuro", 0))
        # Cooling vent louvers on steel roof pad
        cv.hline(x0 + 4, x0 + 8, 5, c("steel", 1))
        cv.hline(x0 + 4, x0 + 8, 6, c("steel", 4))

        # 3. Front Chassis & Header Strip (y=9..27)
        cv.rect(x0, 9, x1, 27, c(main_r, 2) if main_r == "red" else c("navy", 2))
        cv.hline(x0 + 1, x1 - 1, 9, c(main_r, 4))
        cv.px(x0 + 2, 9, c(main_r, 5))
        cv.vline(x0, 9, 27, c(main_r, 0) if main_r == "red" else c("navy", 0))
        cv.vline(x0 + 1, 10, 26, c(main_r, 3) if main_r == "red" else c("blue", 3))
        cv.vline(x1, 9, 27, c("kuro", 0))

        # 4. Illuminated Glass Product Window (x0+2 .. x1-4, y=11..20)
        wx0, wx1 = x0 + 2, x1 - 4
        cv.rect(wx0, 11, wx1, 20, c("glass", 0))
        cv.hline(wx0, wx1, 11, c("coolwhite", 5) if main_r == "red" else c("teal", 5))
        # 3 neat shelves
        for sy in (14, 17, 20):
            cv.hline(wx0, wx1, sy, c("steel", 2))
        if main_r == "red":
            rows = [
                [("red", 4), ("white", 5), ("orange", 4)],
                [("yellow", 4), ("red", 5), ("green", 4)],
                [("pink", 4), ("red", 4), ("teal", 4)],
            ]
        else:
            rows = [
                [("teal", 5), ("blue", 4), ("white", 5)],
                [("blue", 5), ("teal", 4), ("pink", 4)],
                [("green", 4), ("blue", 4), ("yellow", 4)],
            ]
        for r_idx, r_cans in enumerate(rows):
            ry = 12 + r_idx * 3
            for c_idx, (cr, ci) in enumerate(r_cans):
                cx_c = wx0 + 1 + c_idx * 2
                if cx_c <= wx1:
                    cv.px(cx_c, ry, c("white", 5) if r_idx == 0 and c_idx == 0 else c(cr, ci))
                    cv.px(cx_c, ry + 1, c(cr, ci))
        # Diagonal glass reflection
        cv.px(wx0, 12, c("glass", 5))
        cv.px(wx0 + 1, 13, c("glass", 6))

        # 5. Cred/Coin Control Column (x1-2 .. x1-1, y=11..20)
        sx = x1 - 2
        cv.rect(sx, 11, sx + 1, 20, c("kuro", 1))
        cv.px(sx, 12, c(glow_r, 4))
        cv.px(sx, 13, c("teal", 5) if main_r == "red" else c("orange", 4))
        cv.px(sx, 15, c("yellow", 4))
        cv.px(sx, 18, c("steel", 4))

        # 6. Recessed Pickup Flap & Base Feet (y=22..28)
        cv.rect(wx0, 22, wx1, 25, c("kuro", 0))
        cv.hline(wx0, wx1, 22, c("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 24, c("kuro", 1))
        cv.hline(x0, x1, 27, c("kuro", 0))
        cv.px(x0 + 1, 28, c("kuro", 1))
        cv.px(x1 - 1, 28, c("kuro", 1))

    # Power bridge conduit connecting the two angled roofs (x=12..18, y=4)
    cv.hline(12, 18, 4, c("kuro", 1))
    cv.px(14, 4, c("teal", 4))
    cv.px(15, 4, c("orange", 4))

    # Visible 3/4 Right Side Wall on Blue Machine (x=28..29, y=4..27)
    cv.vline(28, 4, 8, c("steel", 2))
    cv.vline(28, 9, 26, c("navy", 1))
    cv.vline(29, 5, 27, c("navy", 0))
    cv.px(28, 13, c("navy", 0))
    cv.px(28, 15, c("navy", 0))

    return cv


def make_gachapon_bank(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """32x32 (2x2): Double-deck bank of 4 cyberpunk capsule gachapon machines in 3/4 view."""
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Ground shadow (shifted right & down)
    cv.shadow_base(4, 27, 30, 30)
    cv.rect(28, 25, 30, 29, c("asphalt", 0))

    # 2. Beveled Metallic 3/4 Top Ledge (x=3..28, y=2..9, ~25% height)
    cv.hline(4, 27, 2, c("steel", 1))
    cv.rect(3, 3, 28, 7, c("steel", 3))
    cv.hline(4, 27, 3, c("steel", 5))
    cv.vline(3, 3, 8, c("steel", 1))
    cv.vline(28, 3, 8, c("kuro", 0))
    # Two circular/octagonal capsule refill hatches on top surface
    for hx in (6, 18):
        cv.rect(hx, 4, hx + 5, 6, c("steel", 4))
        cv.hline(hx + 1, hx + 4, 4, c("coolwhite", 4))
        cv.hline(hx + 1, hx + 4, 6, c("steel", 2))
        cv.px(hx + 3, 5, c("kuro", 1))  # lock keyhole
    # Cyber marquee front brow along y=8..9
    cv.hline(3, 28, 8, c("navy", 1))
    for mx, mr, mi in [(5, "teal", 5), (6, "teal", 4), (8, "pink", 4), (10, "yellow", 4),
                       (13, "teal", 5), (17, "pink", 4), (19, "teal", 5), (21, "yellow", 4),
                       (24, "teal", 4), (25, "pink", 5)]:
        cv.px(mx, 8, c(mr, mi))
    cv.hline(3, 28, 9, c("kuro", 0))

    # 3. Outer Frame & Center Divider + Right 3/4 Return Wall (x=3..29, y=10..27)
    cv.rect(3, 10, 27, 27, c("kuro", 1))
    cv.vline(3, 10, 27, c("kuro", 0))
    cv.vline(15, 10, 27, c("kuro", 0))
    cv.vline(27, 10, 27, c("kuro", 0))
    # Right 3/4 metallic side depth (x=28..29)
    cv.vline(28, 4, 26, c("steel", 2))
    cv.vline(29, 5, 27, c("kuro", 0))
    cv.hline(3, 28, 18, c("steel", 4))  # mid-deck metallic shelf ledge!

    # Helper to draw each of the 4 Gachapon units (2 cols x 2 decks)
    units = [
        # (ux0, uy0, housing_ramp, capsule_palette)
        (4, 10, "orange", [("teal", 5), ("pink", 4), ("yellow", 5), ("green", 4), ("white", 5)]),
        (16, 10, "teal", [("yellow", 4), ("red", 4), ("pink", 5), ("orange", 4), ("white", 5)]),
        (4, 19, "red", [("teal", 4), ("yellow", 5), ("blue", 4), ("green", 4), ("white", 5)]),
        (16, 19, "blue", [("orange", 4), ("pink", 4), ("teal", 5), ("yellow", 4), ("white", 5)]),
    ]

    for ux, uy, hr, caps in units:
        # Unit width = 11px (ux .. ux+10), height = 8px (uy .. uy+7)
        # Transparent capsule dome (uy .. uy+4)
        cv.rect(ux, uy, ux + 10, uy + 4, c("glass", 1))
        cv.vline(ux, uy, uy + 4, c(hr, 3))
        cv.vline(ux + 10, uy, uy + 4, c(hr, 2))
        # Colorful miniature capsules packed inside bottom 3 rows of dome (uy+2 .. uy+4)
        for cx_off in range(1, 10):
            cr, ci = caps[(cx_off * 3 + uy) % len(caps)]
            cv.px(ux + cx_off, uy + 3, c(cr, ci))
            cr2, ci2 = caps[(cx_off + 2) % len(caps)]
            cv.px(ux + cx_off, uy + 4, c(cr2, ci2))
            if cx_off in (2, 5, 8):
                cv.px(ux + cx_off, uy + 2, c("white", 5))
            elif cx_off in (3, 6):
                cv.px(ux + cx_off, uy + 2, c(cr, ci))
        # Specular glass dome highlight top-left
        cv.hline(ux + 1, ux + 3, uy, c("glass", 6))
        cv.px(ux + 1, uy + 1, c("coolwhite", 5))
        cv.px(ux + 2, uy + 1, c("glass", 5))

        # Lower control faceplate (uy+5 .. uy+7): colored housing + silver rotary crank + dark chute
        cv.rect(ux, uy + 5, ux + 10, uy + 7, c(hr, 3))
        cv.hline(ux, ux + 10, uy + 5, c(hr, 4))
        # Chrome crank dial on right half (ux+6 .. ux+8, uy+5 .. uy+7)
        cv.rect(ux + 6, uy + 5, ux + 8, uy + 7, c("steel", 4))
        cv.px(ux + 7, uy + 6, c("white", 6))
        cv.px(ux + 8, uy + 7, c("steel", 2))
        # Dark capsule dispenser flap on left half (ux+1 .. ux+4, uy+6 .. uy+7)
        cv.rect(ux + 1, uy + 6, ux + 4, uy + 7, c("kuro", 0))
        cv.hline(ux + 1, ux + 4, uy + 6, c("steel", 2))

    # Caster wheels / sturdy steel base at y=27..28
    cv.hline(3, 28, 27, c("kuro", 0))
    for wx in (5, 13, 17, 25):
        cv.rect(wx, 28, wx + 1, 28, c("steel", 2))

    return cv


def make_bay_ramen_bar(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """32x32 (2x2): Compact cyberpunk street ramen booth."""
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Ground shadow (shifted right & down)
    cv.shadow_base(3, 27, 30, 30)
    cv.rect(28, 25, 30, 29, c("asphalt", 0))

    # 2. Warm Kitchen Interior Recess (x=5..27, y=11..19)
    cv.rect(5, 11, 27, 19, c("darkwood", 0))
    cv.rect(6, 12, 22, 18, c("darkwood", 1))
    # Warm broth steam pot & kitchen glow inside
    cv.rect(10, 15, 18, 18, c("wood", 2))
    cv.rect(12, 16, 16, 18, c("steel", 3))
    cv.hline(12, 16, 16, c("steel", 5))
    cv.px(11, 14, c("orange", 3))
    cv.px(19, 15, c("orange", 3))

    # Wooden side pillars + right 3/4 depth post
    cv.vline(5, 11, 28, c("wood", 0))
    cv.vline(6, 11, 28, c("cedar", 3))
    cv.vline(27, 11, 28, c("wood", 2))
    cv.vline(28, 11, 28, c("wood", 0))

    # 3. Overhanging 3/4 Ribbed Kawara-Steel Canopy (x=2..29, y=2..10, ~31% height)
    cv.hline(4, 27, 2, c("kawara", 5))
    cv.hline(3, 28, 3, c("kawara", 3))
    for y in range(4, 10):
        x0 = 2 if y >= 6 else 3
        x1 = 29 if y >= 6 else 28
        cv.px(x0, y, c("kawara", 0))
        cv.px(x1, y, c("kawara", 0))
        for x in range(x0 + 1, x1):
            rib = (x - 3) % 3
            if rib == 0:
                col = c("kawara", 5 if y < 7 else 4)
            elif rib == 1:
                col = c("kawara", 3 if y < 8 else 2)
            else:
                col = c("navy", 1 if y >= 7 else 2)
            cv.px(x, y, col)
    # Scalloped ribbed eave front edge at y=10 + cyan cyber trim wire
    for x in range(2, 30):
        cv.px(x, 10, c("kawara", 4) if (x % 3 == 0) else c("kawara", 1))
    cv.hline(8, 22, 10, c("teal", 4))
    for x in range(9, 22, 3):
        cv.px(x, 10, c("kawara", 5))

    # Compact rooftop exhaust box on canopy right-back (x=20..25, y=1..4)
    cv.rect(20, 1, 25, 4, c("steel", 1))
    cv.rect(21, 1, 24, 2, c("steel", 4))
    cv.px(21, 3, c("teal", 5))
    cv.px(23, 3, c("orange", 4))

    # 4. Left Warm Paper Lantern (x=2..5, y=11..17), Split Navy Noren (x=8..21, y=11..15) & Glowing Menu Panel (x=23..27, y=11..18)
    # Warm lantern
    cv.hline(3, 4, 11, c("kuro", 1))
    cv.rect(2, 12, 5, 16, c("red", 3))
    cv.rect(3, 12, 4, 16, c("orange", 4))
    cv.rect(3, 13, 4, 15, c("yellow", 5))
    cv.px(3, 14, c("red", 2))
    cv.hline(3, 4, 17, c("kuro", 1))

    # 3-panel indigo/navy noren curtain (x=8..21, y=11..15)
    cv.hline(7, 22, 11, c("cedar", 5))
    for px0, px1 in [(8, 11), (13, 16), (18, 21)]:
        for py in range(12, 16):
            for px_i in range(px0, px1 + 1):
                col = c("navy", 3 if py == 12 else (2 if px_i < px1 else 1))
                cv.px(px_i, py, col)
        # Crisp white ramen-spiral / kana motif
        cv.px(px0 + 1, 13, c("cream", 6))
        cv.px(px0 + 2, 14, c("cream", 5))

    # Glowing cyberpunk menu panel on right pillar (x=23..27, y=11..18)
    cv.rect(23, 11, 27, 18, c("kuro", 0))
    cv.rect(24, 12, 26, 17, c("glass", 1))
    cv.hline(24, 26, 12, c("teal", 5))
    cv.px(24, 14, c("orange", 4))
    cv.px(25, 14, c("yellow", 4))
    cv.px(24, 16, c("teal", 4))
    cv.px(26, 16, c("pink", 4))

    # 5. Visible 3/4 Hinoki Wooden Counter Ledge (x=4..28, y=19..23)
    cv.hline(4, 28, 19, c("wood", 1))
    cv.rect(4, 20, 28, 21, c("cedar", 4))
    cv.hline(5, 27, 20, c("cedar", 5))
    cv.hline(4, 28, 22, c("cedar", 6))  # bright sunlit 3/4 counter edge
    cv.hline(4, 28, 23, c("wood", 0))
    cv.vline(4, 20, 22, c("wood", 1))

    # 2 Steaming Ramen Bowls on counter (Bowl 1: x=8..11, Bowl 2: x=14..17, y=19..21)
    for bx in (8, 14):
        cv.hline(bx, bx + 3, 19, c("white", 6))
        cv.px(bx + 1, 19, c("yellow", 4))  # golden broth
        cv.px(bx + 2, 19, c("pink", 4) if bx == 8 else c("foliage", 5))  # narutomaki / scallion
        cv.hline(bx, bx + 3, 20, c("red", 3))
        cv.hline(bx + 1, bx + 2, 21, c("red", 1))
        # Delicate steam pixel above bowl
        cv.px(bx + 1, 17, c("white", 5))
        cv.px(bx + 2, 18, c("white", 4))

    # Chopsticks holder & chili oil jar (x=20..23, y=18..21)
    cv.vline(20, 18, 19, c("cream", 5))
    cv.vline(21, 18, 19, c("cream", 4))
    cv.rect(20, 20, 21, 21, c("cha", 1))
    cv.px(23, 20, c("red", 4))
    cv.px(23, 21, c("red", 2))

    # 6. Slatted Wooden Counter Base + Subtle Cyan Under-Lip Accent & Footrest (y=24..28)
    cv.rect(6, 24, 27, 28, c("wood", 2))
    for sx in range(7, 27):
        if sx % 2 == 0:
            cv.vline(sx, 24, 27, c("cedar", 2))
        else:
            cv.vline(sx, 24, 27, c("wood", 1))
    # Subtle cyan LED strip dots under counter lip
    for lx in (8, 12, 16, 20, 24):
        cv.px(lx, 24, c("teal", 4))
    # Tubular steel customer foot-rail + 1 compact foreground stool (x=13..18, y=25..29)
    cv.hline(7, 25, 27, c("steel", 2))
    cv.hline(5, 28, 28, c("wood", 0))
    # Compact round street stool centered in front (x=13..18, y=25..29)
    cv.hline(14, 17, 25, c("red", 4))
    cv.rect(13, 26, 18, 26, c("red", 3))
    cv.hline(13, 18, 27, c("red", 0))
    cv.vline(14, 28, 29, c("steel", 3))
    cv.vline(17, 28, 29, c("steel", 2))

    return cv


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    targets = {
        "cp-ogv2-prop-yatai-cyberware-stall.png": make_yatai_cyberware_stall(ramps),
        "cp-ogv2-prop-yatai-skewer-stall.png": make_yatai_skewer_stall(ramps),
        "cp-ogv2-prop-vending-trio.png": make_vending_trio(ramps),
        "cp-ogv2-prop-vending-duo-rb.png": make_vending_duo_rb(ramps),
        "cp-ogv2-prop-gachapon-bank.png": make_gachapon_bank(ramps),
        "cp-ogv2-bay-ramen-bar.png": make_bay_ramen_bar(ramps),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, canvas in targets.items():
        canvas.save(OUT_DIR / filename)
        print(f"Generated {filename} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
