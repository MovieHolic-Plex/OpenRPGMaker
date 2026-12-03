#!/usr/bin/env python3
"""Gold Standard F57 generator for wasteland-ruins Hero Buildings B (ogv2-f180).

Produces ONLY these 4 handcrafted 3/4 pixel-art hero buildings locked 100% to wasteland-ruins.json:
  1. wl-f18-bld-rig-garage-workshop.png       (7x6 tiles = 112x96 px) — signSlot (2, 2, 3, 1)
  2. wl-f18-bld-gun-ammo-armory.png           (6x6 tiles =  96x96 px) — signSlot (1, 3, 4, 1)
  3. wl-f18-bld-mutant-bio-research-pod.png   (7x6 tiles = 112x96 px) — signSlot (2, 3, 3, 1)
  4. wl-f18-bld-water-purifier-pump-house.png (6x6 tiles =  96x96 px) — signSlot (1, 3, 4, 1)

Art & Engineering Standards:
  - Strict 3/4 top-down perspective (32-48% visible roof/dome/cistern top planes with rich
    rooftop mechanical, bunker, bio-dome, and water-tower structures)
  - Cold fallout ash-grey (`concrete`, `pavement`, `asphalt`), gunmetal (`steel`, `ibushi`, `kuro`),
    oxidized rust (`aka`, `maple`, `rooftile`), bleached military canvas (`straw`, `cedar`),
    and cold cryo/mutant cyan-emerald (`glass`, `teal`, `foliage`, `green`) — ZERO yellow cast!
  - Material-colored [0] ramp contours (ZERO #000000 pixels anywhere)
  - Strict palette lock (pv=0) & binary alpha 0/255 (av=0) against palettes/wasteland-ruins.json
  - Signboard Rule (방식 1): ZERO text/letters/digits anywhere; crisp high-contrast
    post-apocalyptic pixel-art pictogram plaques aligned cleanly to tile-grid signSlots.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked ramp lookup backed strictly by wasteland-ruins.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha pixel canvas with crisp 3/4 wasteland architectural helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.px_access[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px_access[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: Color,
        top_left: Color,
        bot_right: Color,
        outline: Color | None = None,
    ) -> None:
        if outline is not None:
            self.rect(x0, y0, x1, y1, outline)
            ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        else:
            ix0, iy0, ix1, iy1 = x0, y0, x1, y1
        if ix0 <= ix1 and iy0 <= iy1:
            self.rect(ix0, iy0, ix1, iy1, fill)
            self.hline(ix0, ix1, iy0, top_left)
            self.vline(ix0, iy0, iy1, top_left)
            self.hline(ix0, ix1, iy1, bot_right)
            self.vline(ix1, iy0, iy1, bot_right)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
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

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_ratio: float,
        col: Color,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        r_in2 = inner_ratio * inner_ratio
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                d2 = dx * dx + dy * dy
                if r_in2 <= d2 <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(x0 + dx, y0 + dy, col)

    def sandbag(self, x0: int, y0: int, w: int, h: int, shade_bias: int = 0) -> None:
        """Draw a single bleached military-canvas sandbag (ZERO yellow cast)."""
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        c = self.c
        self.rect(x0, y0, x1, y1, c("straw", 0))
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                if y == y0 + 1:
                    idx = 4 + shade_bias
                elif y == y1 - 1:
                    idx = 1 + shade_bias
                else:
                    idx = 3 + shade_bias if x < (x0 + x1) // 2 else 2 + shade_bias
                self.px(x, y, c("straw", max(1, min(5, idx))))
        if w >= 8:
            self.px(x0, y0, TRANSPARENT)
            self.px(x1, y0, TRANSPARENT)
            self.px(x0 + 1, y0, c("straw", 0))
            self.px(x1 - 1, y0, c("straw", 0))
        mid_y = (y0 + y1) // 2
        for sx in range(x0 + 2, x1 - 1, 2):
            self.px(sx, mid_y, c("cedar", max(1, min(5, 2 + shade_bias))))

    def tire_3d(self, cx: int, cy: int, rx: int = 7, ry: int = 3) -> None:
        """Draw a single 3/4 horizontally stacked rubber scrap tire with tread ribs & steel rim."""
        c = self.c
        for dy_b in range(4, 0, -1):
            self.disc(cx, cy + dy_b, rx, ry, c("kuro", 0 if dy_b >= 3 else 1))
        for x in range(cx - rx + 1, cx + rx):
            dx_n = abs(x - cx) / max(1.0, float(rx))
            if dx_n < 0.92:
                y_front = cy + int(round(ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
                for ty in range(y_front + 1, y_front + 4):
                    tread = ((x + ty) % 2 == 0)
                    col = c("kuro", 2 if (tread and x < cx) else (1 if tread else 0))
                    self.px(x, ty, col)
        self.disc(cx, cy, rx, ry, c("kuro", 0))
        self.disc(cx, cy, rx - 1, max(1.5, ry - 0.6), c("asphalt", 3))
        self.disc(cx - 0.5, cy - 0.2, rx - 2, max(1.2, ry - 1.0), c("asphalt", 4))
        self.disc(cx, cy, max(2.4, rx * 0.48), max(1.1, ry * 0.48), c("kuro", 0))
        self.disc(cx, cy + 0.2, max(1.7, rx * 0.34), max(0.8, ry * 0.34), c("steel", 3))
        self.px(cx - 1, cy, c("steel", 5))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ==============================================================================
# 1. wl-f18-bld-rig-garage-workshop.png (7x6 tiles = 112x96 px)
#    Scrap-Vehicle Mechanic & Fuel Depot Garage — corrugated steel barrel/gable
#    roof, open grease-pit bay with hanging chain hoist & stacked tires, right
#    fuel-pump canopy, and Piston-Gear & Wrench Pictogram Sign inside
#    signSlot (dx=2, dy=2, w=3, h=1 -> x=32..79, y=32..47).
# ==============================================================================
def build_rig_garage_workshop(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(112, 96, pal)
    c = cv.c

    # --- A. Ground Contact Shadow & Cracked Concrete Shop Apron (y=83..95) ---
    cv.rect(4, 92, 108, 94, c("kuro", 0))
    cv.rect(8, 94, 105, 95, c("asphalt", 0))
    cv.bevel_box(5, 84, 107, 93, c("pavement", 2), c("concrete", 3), c("pavement", 0), c("kuro", 0))
    for y in range(85, 93):
        for x in range(6, 106):
            h = _hash2(x // 2, y, 11)
            if (x % 16) == 0:
                cv.px(x, y, c("pavement", 1))
            elif h < 28:
                cv.px(x, y, c("pavement", 1))
            elif h > 232 and y < 89:
                cv.px(x, y, c("concrete", 3))
    # Expansion crack & dark motor-oil spill in front of grease-pit bay
    cv.line(22, 86, 26, 92, c("pavement", 0))
    cv.disc(46.0, 91.0, 6.5, 1.6, c("asphalt", 0))
    cv.disc(47.0, 91.0, 4.0, 1.0, c("ink", 0))

    # --- B. 3/4 Corrugated Steel Barrel-Arch Roof & Rooftop Gear (y=1..35) ---
    # Main garage barrel-arch industrial roof (x=4..85, y=4..32)
    for y in range(4, 33):
        t = (y - 4) / 28.0
        arch_inset = int(round(4.5 * ((1.0 - min(1.0, t * 2.2)) ** 2))) if y < 16 else 0
        lx = 4 + arch_inset
        rx = 85 - arch_inset
        cv.px(lx, y, c("kuro", 0))
        cv.px(rx, y, c("kuro", 0))
        for x in range(lx + 1, rx):
            rib = (x - 6) % 4
            if y == 4 or (arch_inset > 0 and x in (lx + 1, rx - 1)):
                base_idx = 2
            elif y < 8:
                base_idx = 3 if x < 50 else 2
            elif y < 15:
                base_idx = 5 if x < 54 else 4
            elif y < 23:
                base_idx = 4 if x < 50 else 3
            else:
                base_idx = 3 if x < 46 else 2

            if rib == 0:
                col_idx = max(1, base_idx - 1)
            elif rib == 1:
                col_idx = min(6, base_idx + 1)
            else:
                col_idx = base_idx

            # Welded oxidized rust repair sheets on barrel roof
            in_patch_a = (32 <= x <= 43 and 16 <= y <= 27)
            in_patch_b = (68 <= x <= 81 and 20 <= y <= 29)
            if in_patch_a or in_patch_b:
                r_idx = max(1, min(5, col_idx - 1))
                col = c("aka", r_idx) if rib != 0 else c("maple", max(1, r_idx - 1))
            else:
                col = c("steel", col_idx)
            cv.px(x, y, col)

    # North-receding riveted spine ridge & horizontal sheet purlin seams
    for py in (11, 20, 29):
        cv.hline(6, 83, py, c("steel", 1))
        for rx_r in range(9, 82, 6):
            cv.px(rx_r, py - 1, c("steel", 6 if rx_r < 48 else 4))
    cv.frame(32, 16, 43, 27, c("aka", 1))
    cv.frame(68, 20, 81, 29, c("aka", 1))
    for rx_p in (33, 38, 42):
        cv.px(rx_p, 17, c("aka", 6))
        cv.px(rx_p, 26, c("aka", 4))
    for rx_p in (69, 75, 80):
        cv.px(rx_p, 21, c("aka", 5))
        cv.px(rx_p, 28, c("aka", 3))
    # Heavy front steel eave box-girder (y=30..33)
    cv.bevel_box(3, 30, 86, 33, c("ibushi", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for gx_b in range(7, 84, 8):
        cv.px(gx_b, 31, c("coolwhite", 5))

    # Left Rooftop Wire-Glass Workshop Skylight (x=11..29, y=9..23)
    cv.bevel_box(11, 9, 29, 23, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for sy in range(11, 22):
        for sx in range(13, 28):
            if sx in (18, 23):
                cv.px(sx, sy, c("steel", 1))
            else:
                diag = sx + sy
                if diag in (27, 28, 34):
                    cv.px(sx, sy, c("white", 6) if diag == 27 else c("glass", 5))
                else:
                    cv.px(sx, sy, c("glass", 3 if sy < 16 else 2))

    # Rooftop Trickle-Charge Solar Panel Frame beside Skylight (x=31..42, y=6..14)
    cv.bevel_box(31, 6, 42, 14, c("steel", 2), c("coolwhite", 4), c("kuro", 1), c("kuro", 0))
    for sy_p in range(8, 13):
        for sx_p in range(33, 41):
            if sx_p == 37 or sy_p == 10:
                cv.px(sx_p, sy_p, c("steel", 4))
            else:
                cv.px(sx_p, sy_p, c("blue", 4 if (sx_p + sy_p == 42) else 2))

    # Twin Diesel Exhaust Smokestacks with Perforated Muffler Shields (x=45..56, y=1..17)
    for sx_st, top_y in ((45, 1), (51, 3)):
        cv.rect(sx_st, top_y, sx_st + 4, 16, c("kuro", 0))
        for y in range(top_y + 1, 16):
            cv.px(sx_st + 1, y, c("steel", 5))
            cv.px(sx_st + 2, y, c("steel", 3))
            cv.px(sx_st + 3, y, c("ibushi", 1))
            if top_y + 4 <= y <= 13 and (y % 2 == 0):
                cv.px(sx_st + 2, y, c("kuro", 0))
        cv.hline(sx_st - 1, sx_st + 5, top_y, c("aka", 4))
        cv.hline(sx_st, sx_st + 4, top_y + 1, c("steel", 5))
        cv.rect(sx_st - 1, 15, sx_st + 5, 17, c("ibushi", 2))

    # Rooftop Reserve Diesel Drum on Angle-Iron Skids + Copper Feed Pipe (x=58..82, y=6..21)
    cv.vline(61, 17, 21, c("kuro", 0))
    cv.vline(78, 17, 21, c("kuro", 0))
    cv.hline(60, 79, 20, c("steel", 3))
    cv.bevel_box(58, 7, 81, 18, c("aka", 3), c("aka", 5), c("aka", 1), c("aka", 0))
    cv.hline(59, 80, 9, c("aka", 6))
    cv.hline(59, 80, 16, c("maple", 1))
    for bx in (64, 70, 75):
        cv.vline(bx, 8, 17, c("steel", 2))
        cv.px(bx, 9, c("steel", 5))
    cv.rect(67, 5, 71, 7, c("steel", 4))
    cv.frame(67, 5, 71, 7, c("kuro", 0))
    # Copper gravity-feed fuel line running from rooftop tank to right fuel canopy!
    cv.hline(81, 89, 14, c("cha", 6))
    cv.hline(81, 89, 15, c("aka", 3))
    cv.vline(89, 14, 21, c("cha", 6))
    cv.vline(90, 14, 21, c("aka", 3))

    # Right Wing Fuel-Depot Canopy Roof (x=84..109, y=18..36)
    for y in range(18, 33):
        cv.px(84, y, c("kuro", 0))
        cv.px(109, y, c("kuro", 0))
        for x in range(85, 109):
            rib = (x - 85) % 4
            shade = 4 if y < 25 else 3
            if rib == 0:
                col = c("tile", 1)
            elif rib == 1:
                col = c("tile", min(5, shade + 1))
            else:
                col = c("tile", shade)
            cv.px(x, y, col)
    cv.bevel_box(84, 32, 109, 36, c("red", 2), c("red", 4), c("aka", 1), c("aka", 0))
    for sx_h in range(87, 107, 4):
        cv.px(sx_h, 34, c("coolwhite", 4))
        cv.px(sx_h + 1, 34, c("aka", 1))

    # --- C. Upper Garage Cladding & SignSlot (dx=2, dy=2, w=3, h=1 -> x=32..79, y=32..47) ---
    cv.bevel_box(6, 33, 84, 48, c("ibushi", 2), c("steel", 3), c("kuro", 1), c("kuro", 0))
    for y in range(34, 48):
        for x in range(7, 84):
            if 32 <= x <= 79:
                continue
            rib = (x - 7) % 4
            if rib == 0:
                cv.px(x, y, c("kuro", 1))
            elif rib == 1:
                cv.px(x, y, c("ibushi", 4 if x < 32 else 3))
            else:
                cv.px(x, y, c("ibushi", 3 if x < 32 else 2))
    # Left small clerestory exhaust fan box (x=11..27, y=35..45)
    cv.bevel_box(11, 35, 27, 45, c("kuro", 1), c("steel", 4), c("kuro", 0), c("kuro", 0))
    cv.disc(19.0, 40.0, 3.6, 3.6, c("ink", 0))
    cv.hline(16, 22, 40, c("steel", 4))
    cv.vline(19, 37, 43, c("steel", 4))
    cv.px(19, 40, c("aka", 5))

    # SignSlot Plaque (x=32..79, y=32..47): ZERO text/letters!
    # Riveted Gunmetal Plate with Crisp Piston-Gear & Mechanic Spanner Wrench Pictogram!
    cv.rect(32, 32, 79, 47, c("kuro", 0))
    cv.bevel_box(33, 33, 78, 46, c("steel", 2), c("steel", 5), c("kuro", 1), None)
    cv.rect(35, 35, 76, 44, c("ink", 0))
    cv.hline(35, 76, 35, c("navy", 1))
    for rx_c, ry_c in ((34, 34), (77, 34), (34, 45), (77, 45), (56, 34), (56, 45)):
        cv.px(rx_c, ry_c, c("aka", 5))

    # Left Pictogram (x=37..53, y=35..44): 8-Tooth Steel Gear + Piston Rod
    gear_piston_rows = [
        "....WW..WW.......",
        "..WWSSSSSSWW.....",
        "...SSSSSSSS...PP.",
        ".WWSCCCCCCSWWPPP.",
        ".WWSCRRRRCSWWPP..",
        "...SCRRRRCSWPP...",
        "..WWSCCCCPPPPP...",
        "....SSSSPPSS.....",
        "...PPPPPP..WW....",
        "...PPP...........",
    ]
    cv.stamp(
        37,
        35,
        gear_piston_rows,
        {
            "W": c("white", 6),
            "S": c("steel", 5),
            "C": c("ibushi", 2),
            "R": c("aka", 5),
            "P": c("coolwhite", 5),
        },
    )

    # Center Riveted Divider Bar (x=55..56, y=36..43)
    for dy_bar in range(36, 44):
        cv.px(55, dy_bar, c("aka", 4 if dy_bar % 2 == 0 else 2))
        cv.px(56, dy_bar, c("kuro", 2))

    # Right Pictogram (x=59..75, y=35..44): Open-Jaw Mechanic Spanner Wrench
    wrench_rows = [
        ".........WWWW....",
        "........WWSSWW...",
        "........WW...WW..",
        "........WW..SSW..",
        ".......SSWWSSSS..",
        ".....SSSSWWSS....",
        "...SSSSSS........",
        "..WWSSSS.........",
        ".WWWWSS..........",
        "..WWWW...........",
    ]
    cv.stamp(
        59,
        35,
        wrench_rows,
        {
            "W": c("white", 6),
            "S": c("steel", 5),
        },
    )

    # --- D. Open Grease-Pit Mechanic Bay, Chain Hoist & Tool Interior (y=48..91) ---
    # Left weathered concrete shop pier (x=6..22, y=48..85)
    cv.bevel_box(6, 48, 22, 85, c("concrete", 2), c("concrete", 4), c("concrete", 0), c("kuro", 0))
    for wy in range(52, 84, 6):
        cv.hline(7, 21, wy, c("concrete", 1))
    # Bolted steel electrical fusebox on left pier (x=10..18, y=54..64)
    cv.bevel_box(10, 54, 18, 64, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    cv.px(12, 56, c("green", 4))
    cv.px(15, 56, c("aka", 5))
    cv.vline(14, 48, 54, c("steel", 3))
    for rx_s in range(8, 20):
        if _hash2(rx_s, 81, 3) < 120:
            cv.vline(rx_s, 80, 84, c("aka", 2))

    # Wide Mechanic Bay Steel Portal & Rolled-Up Corrugated Shutter (x=22..79, y=48..86)
    cv.rect(22, 48, 79, 86, c("kuro", 0))
    cv.bevel_box(22, 48, 26, 86, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(75, 48, 79, 86, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    for by_rv in range(51, 84, 6):
        cv.px(24, by_rv, c("steel", 5))
        cv.px(77, by_rv, c("steel", 4))
    # Rolled corrugated steel shutter coil at bay top (x=27..74, y=49..55)
    for sy in range(49, 56):
        slat_col = c("steel", 4 if sy in (50, 53) else (2 if sy in (51, 54) else 1))
        cv.hline(27, 74, sy, slat_col)
    cv.hline(27, 74, 55, c("aka", 4))
    cv.rect(49, 54, 52, 56, c("coolwhite", 5))

    # Deep Workshop Interior Backdrop (x=27..74, y=56..82)
    cv.rect(27, 56, 74, 82, c("ink", 0))
    for iy in range(58, 78, 4):
        cv.hline(28, 73, iy, c("asphalt", 0))
    # Overhead caged shop worklamp casting crisp light on engine hoist
    cv.rect(42, 56, 46, 58, c("steel", 3))
    cv.hline(43, 45, 58, c("aka", 5))
    cv.px(44, 58, c("white", 6))

    # Inside Left: Pegboard Tool Rack, Red Rolling Tool Cabinet & Bench Vise (x=28..45, y=60..81)
    cv.bevel_box(28, 60, 39, 68, c("asphalt", 2), c("steel", 3), c("asphalt", 0), c("kuro", 0))
    for tx_w in (30, 33, 36):
        cv.vline(tx_w, 62, 66, c("steel", 5))
        cv.px(tx_w, 62, c("white", 6))
    cv.bevel_box(28, 69, 39, 81, c("red", 2), c("red", 4), c("red", 0), c("aka", 0))
    for dy_dr in (71, 74, 77):
        cv.hline(30, 37, dy_dr, c("red", 0))
        cv.hline(31, 36, dy_dr + 1, c("steel", 5))
    # Steel bench grinder beside tool chest (x=40..45, y=73..81)
    cv.rect(40, 75, 45, 81, c("asphalt", 2))
    cv.hline(40, 45, 75, c("steel", 4))
    cv.disc(42.5, 73.5, 1.8, 1.8, c("coolwhite", 4))

    # Inside Center: Overhead I-Beam Hoist Trolley, Hanging Chain & Suspended V8 Engine (x=46..60)
    cv.hline(27, 74, 57, c("steel", 3))
    cv.bevel_box(49, 56, 56, 60, c("aka", 3), c("aka", 5), c("aka", 1), c("kuro", 0))
    for cy_ch in range(61, 71):
        cv.px(51, cy_ch, c("steel", 6 if cy_ch % 2 == 0 else 2))
        cv.px(54, cy_ch, c("steel", 2 if cy_ch % 2 == 0 else 5))
    # Spreader bar + forged hook + suspended V8 engine block over grease pit (x=46..59, y=70..79)
    cv.hline(48, 57, 70, c("steel", 4))
    cv.px(52, 69, c("white", 6))
    cv.bevel_box(47, 71, 58, 79, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.rect(46, 72, 48, 76, c("aka", 4))
    cv.rect(57, 72, 59, 76, c("aka", 3))
    cv.hline(49, 56, 72, c("white", 5))  # Chrome rocker cover highlight
    cv.disc(52.5, 76.0, 2.2, 2.2, c("kuro", 0))
    cv.px(52, 76, c("steel", 5))

    # Inside Right: Oxy-Acetylene Welding Tanks & Hose Reel (x=62..73, y=63..81)
    cv.rect(63, 64, 66, 81, c("teal", 2))
    cv.vline(64, 65, 80, c("teal", 4))
    cv.px(64, 63, c("steel", 5))
    cv.rect(67, 66, 70, 81, c("aka", 3))
    cv.vline(68, 67, 80, c("aka", 5))
    cv.px(68, 65, c("steel", 5))
    cv.line(65, 64, 71, 72, c("kuro", 2))

    # Sunken Grease-Pit Steel Grate + Rust/Ash Safety Coping (x=31..70, y=81..91)
    cv.rect(31, 81, 70, 91, c("kuro", 0))
    for x in range(32, 70):
        stripe = ((x + 1) // 3) % 2 == 0
        rim_col = c("aka", 4) if stripe else c("coolwhite", 4)
        cv.px(x, 82, rim_col)
        cv.px(x, 90, rim_col)
    for y in range(83, 90):
        cv.px(32, y, c("aka", 4) if (y // 2) % 2 == 0 else c("coolwhite", 4))
        cv.px(69, y, c("aka", 4) if (y // 2) % 2 == 0 else c("coolwhite", 4))
        for x in range(33, 69):
            if (x % 3) == 0:
                cv.px(x, y, c("steel", 3 if y < 86 else 2))
            elif y == 86:
                cv.px(x, y, c("steel", 2))
            else:
                cv.px(x, y, c("ink", 0))
    # Wheeled red mechanic creeper board parked at right edge of pit (x=67..74, y=88..92)
    cv.bevel_box(67, 88, 74, 91, c("red", 3), c("red", 4), c("aka", 1), c("kuro", 0))
    cv.px(68, 92, c("kuro", 0))
    cv.px(73, 92, c("kuro", 0))

    # --- E. Left Forecourt: Stacked Scrap Tires & Hydraulic Floor Jack (x=4..28, y=67..92) ---
    for ty_st in (84, 79, 74, 69):
        cv.tire_3d(12, ty_st, rx=7, ry=3)
    cv.tire_3d(17, 88, rx=6, ry=3)
    # Hydraulic floor jack with raised steel lever arm
    cv.bevel_box(22, 87, 29, 91, c("red", 2), c("red", 4), c("aka", 1), c("kuro", 0))
    cv.line(27, 87, 30, 80, c("steel", 5))
    cv.px(30, 80, c("white", 6))

    # --- F. Right Fuel Depot Canopy Bay: Vintage Fuel Dispenser & Drums (x=80..108, y=36..92) ---
    cv.bevel_box(80, 36, 98, 85, c("pavement", 1), c("pavement", 3), c("asphalt", 0), c("kuro", 0))
    for ry_w in range(40, 83, 5):
        cv.hline(81, 97, ry_w, c("asphalt", 1))
    cv.bevel_box(104, 36, 107, 87, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))

    # Vintage Post-Apocalyptic Analog Fuel Dispenser (x=83..96, y=55..88)
    cv.disc(89.5, 58.5, 4.0, 4.0, c("kuro", 0))
    cv.disc(89.5, 58.5, 3.0, 3.0, c("glass", 4))
    cv.disc(88.8, 57.8, 1.5, 1.5, c("white", 6))
    cv.bevel_box(85, 62, 94, 87, c("red", 2), c("red", 4), c("aka", 1), c("aka", 0))
    # Analog gauge face (pure graphic ticks & needle, ZERO digits)
    cv.bevel_box(87, 65, 92, 71, c("coolwhite", 4), c("white", 6), c("concrete", 2), c("kuro", 0))
    cv.hline(88, 91, 67, c("kuro", 1))
    cv.px(89, 69, c("red", 3))
    cv.px(91, 69, c("teal", 3))
    cv.rect(86, 79, 93, 86, c("aka", 2))
    # Brass nozzle in side holster + coiled black rubber fuel hose
    cv.rect(94, 68, 96, 70, c("cha", 6))
    for hy_loop in range(70, 84):
        hx_off = 95 + (1 if hy_loop % 3 != 0 else 2)
        cv.px(hx_off, hy_loop, c("kuro", 0))

    # 55-Gallon Fuel Drums & Hazard-Curbed Depot Island (x=82..107, y=72..91)
    cv.bevel_box(97, 72, 105, 88, c("navy", 2), c("blue", 3), c("navy", 0), c("kuro", 0))
    cv.disc(101.0, 72.5, 3.8, 1.6, c("blue", 4))
    cv.hline(98, 104, 77, c("steel", 4))
    cv.hline(98, 104, 82, c("aka", 3))
    cv.bevel_box(82, 87, 107, 91, c("concrete", 3), c("concrete", 5), c("concrete", 1), c("kuro", 0))
    for cx_curb in range(84, 106, 4):
        cv.px(cx_curb, 89, c("aka", 4))

    return cv


# ==============================================================================
# 2. wl-f18-bld-gun-ammo-armory.png (6x6 tiles = 96x96 px)
#    Fortified Concrete & Rebar Settlement Gunsmith Bunker — sandbagged roof
#    parapet, razor-wire & turret vent, armored steel shutter bay, and
#    Crossed/Flanking Rifle, Shield & Shell-Cartridge Pictogram Sign inside
#    signSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63).
# ==============================================================================
def build_gun_ammo_armory(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Ground Contact Shadow & Fortified Concrete Apron (y=85..95) ---
    cv.rect(4, 92, 91, 94, c("kuro", 0))
    cv.rect(8, 94, 87, 95, c("asphalt", 0))
    cv.bevel_box(5, 86, 90, 93, c("pavement", 2), c("concrete", 3), c("pavement", 0), c("kuro", 0))

    # --- B. Splayed Concrete Bunker Shell & Recessed 3/4 Roof Deck (y=2..47) ---
    for y in range(6, 48):
        splay = max(0, (16 - y) // 2)
        lx = 5 + splay
        rx = 90 - splay
        cv.px(lx, y, c("concrete", 0))
        cv.px(rx, y, c("concrete", 0))
        for x in range(lx + 1, rx):
            if y < 10:
                col = c("concrete", 4 if x < 52 else 3)
            elif y > 42:
                col = c("concrete", 3 if x < 48 else 2)
            else:
                col = c("concrete", 3)
            cv.px(x, y, col)

    # Recessed tarmac/gunmetal bunker roof deck (x=13..82, y=11..37)
    cv.bevel_box(13, 11, 82, 37, c("tarmac", 1), c("concrete", 0), c("tarmac", 3), c("kuro", 0))
    for y in range(13, 36):
        for x in range(15, 81):
            h = _hash2(x, y, 29)
            if (x % 14 == 0) or (y == 24):
                cv.px(x, y, c("asphalt", 1))
            elif h < 35:
                cv.px(x, y, c("tarmac", 0))
            elif h > 225:
                cv.px(x, y, c("tarmac", 3))
    # Roof drainage grate in deck corner
    cv.rect(65, 27, 74, 32, c("kuro", 0))
    for gx_r in range(66, 74, 2):
        cv.vline(gx_r, 28, 31, c("steel", 3))

    # Rooftop Armored Rangefinder / Observation Cupola Turret (x=18..36, y=12..28)
    cv.disc(27.0, 21.0, 8.8, 6.2, c("kuro", 0))
    cv.disc(27.0, 20.2, 7.8, 5.2, c("steel", 2))
    cv.disc(26.5, 19.2, 6.8, 4.2, c("steel", 4))
    cv.disc(25.5, 18.2, 4.2, 2.4, c("steel", 5))
    cv.rect(22, 21, 32, 23, c("ink", 0))
    cv.hline(22, 32, 20, c("steel", 5))
    for rx_t in (20, 24, 29, 33):
        cv.px(rx_t, 18, c("kuro", 1))
    # Short armored periscope mast atop cupola
    cv.rect(26, 12, 29, 16, c("steel", 3))
    cv.px(27, 13, c("glass", 5))

    # Rooftop Military Olive Ammo Crates & Tarpaulin Stack (x=40..61, y=16..31)
    cv.bevel_box(40, 18, 52, 29, c("moss", 2), c("moss", 4), c("moss", 0), c("moss", 0))
    cv.hline(41, 51, 23, c("moss", 0))
    cv.px(43, 22, c("steel", 5))
    cv.px(49, 22, c("steel", 5))
    cv.bevel_box(49, 21, 61, 31, c("midori", 2), c("midori", 4), c("midori", 0), c("kuro", 0))
    cv.hline(50, 60, 26, c("midori", 0))
    cv.px(52, 25, c("aka", 5))
    cv.px(58, 25, c("aka", 5))

    # Rooftop Tactical Whip Antenna Stub + Coiled Concertina Razor-Wire (x=54..85, y=2..14)
    cv.vline(78, 2, 13, c("steel", 4))
    cv.px(78, 2, c("red", 4))
    for cx_w in range(56, 84, 5):
        cv.ring(cx_w, 8.5, 3.2, 4.2, 0.58, c("kuro", 0))
        cv.ring(cx_w - 0.5, 8.2, 2.8, 3.8, 0.62, c("steel", 5))
        cv.px(cx_w - 2, 5, c("white", 6))
        cv.px(cx_w + 2, 11, c("steel", 3))
    # X-picket steel stakes anchoring razor-wire
    for sx_x in (59, 74):
        cv.line(sx_x - 2, 12, sx_x + 2, 6, c("aka", 3))
        cv.line(sx_x - 2, 6, sx_x + 2, 12, c("aka", 3))

    # Stacked Bleached-Canvas Sandbagged Roof Parapet (ZERO yellow cast)
    for sx in range(10, 48, 9):
        cv.sandbag(sx, 5, 9, 4, shade_bias=0)
        cv.sandbag(sx + 3, 8, 9, 4, shade_bias=-1)
    for sy in range(12, 35, 5):
        cv.sandbag(7, sy, 7, 5, shade_bias=0)
        cv.sandbag(82, sy, 7, 5, shade_bias=-1)
    for sx in (8, 18, 28, 58, 68, 78):
        cv.sandbag(sx, 34, 10, 5, shade_bias=0)
    for sx in (6, 15, 24, 33, 54, 63, 72, 80):
        cv.sandbag(sx, 39, 10, 6, shade_bias=1 if sx < 45 else 0)
    # Center Armored Sniper Embrasure Shield between South Sandbags (x=43..53, y=35..44)
    cv.bevel_box(43, 35, 53, 44, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.rect(46, 38, 50, 41, c("ink", 0))
    cv.hline(45, 51, 37, c("steel", 5))

    # Concrete Cornice & Exposed Oxidized Rebar Damage on Brow (y=45..48)
    cv.bevel_box(4, 45, 91, 48, c("concrete", 3), c("concrete", 5), c("concrete", 0), c("concrete", 0))
    cv.rect(75, 44, 86, 48, c("pavement", 0))
    cv.hline(76, 85, 45, c("aka", 4))
    cv.hline(76, 85, 47, c("aka", 3))
    for rx_rb in (77, 80, 83):
        cv.vline(rx_rb, 43, 48, c("aka", 5))

    # --- C. Heavy Concrete Bunker Wall, Buttresses & SignSlot (y=48..92) ---
    cv.bevel_box(5, 48, 90, 88, c("concrete", 2), c("concrete", 4), c("concrete", 0), c("concrete", 0))
    for y in range(49, 87):
        for x in range(6, 90):
            if (y % 8) == 0:
                cv.px(x, y, c("concrete", 1))
            elif (x + (y // 8) * 9) % 18 == 0:
                cv.px(x, y, c("concrete", 1))
            else:
                h = _hash2(x, y, 47)
                if h < 22:
                    cv.px(x, y, c("concrete", 1))
                elif h > 236 and x < 48:
                    cv.px(x, y, c("concrete", 3))

    # Splayed Heavy Corner Bunker Buttresses with Formwork Tie-Holes (x=4..22 and x=73..91)
    cv.bevel_box(4, 48, 22, 89, c("concrete", 3), c("concrete", 5), c("concrete", 0), c("concrete", 0))
    cv.bevel_box(73, 48, 91, 89, c("concrete", 2), c("concrete", 4), c("pavement", 0), c("concrete", 0))
    for tx_f, ty_f in ((7, 51), (19, 51), (7, 64), (19, 64), (76, 51), (88, 51), (76, 64), (88, 64)):
        cv.px(tx_f, ty_f, c("concrete", 0))
        cv.px(tx_f + 1, ty_f + 1, c("concrete", 4))
    # Horizontal Armored Firing Slits on Left & Right Buttresses (y=67..74)
    for bx0, bx1 in ((7, 19), (76, 88)):
        cv.bevel_box(bx0, 67, bx1, 74, c("steel", 1), c("steel", 4), c("kuro", 0), c("kuro", 0))
        cv.rect(bx0 + 2, 69, bx1 - 2, 71, c("ink", 0))
        cv.hline(bx0 + 2, bx1 - 2, 72, c("concrete", 4))

    # Spalled Battle Crater + Exposed Oxidized Rust Rebar Grid on Left Buttress (x=6..15, y=53..63)
    cv.disc(10.5, 58.0, 4.8, 4.8, c("concrete", 0))
    cv.disc(10.5, 58.0, 3.8, 3.8, c("asphalt", 0))
    for rb_x in (8, 11, 13):
        cv.vline(rb_x, 54, 62, c("aka", 4 if rb_x != 13 else 3))
    for rb_y in (56, 59):
        cv.hline(7, 14, rb_y, c("aka", 5))
    # Bolted Gunmetal Armor Patch on Right Buttress (x=77..88, y=76..85)
    cv.bevel_box(77, 76, 88, 85, c("ibushi", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    for px_b, py_b in ((79, 78), (86, 78), (79, 83), (86, 83)):
        cv.px(px_b, py_b, c("steel", 6))

    # --- D. SignSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63) ---
    # Armored Gunmetal Fascia: ZERO text/letters!
    # Left Rifle Silhouette + Center Heraldic Shield + Right Trio of Shell-Cartridges!
    cv.rect(16, 48, 79, 63, c("kuro", 0))
    cv.bevel_box(17, 49, 78, 62, c("steel", 2), c("steel", 5), c("kuro", 1), None)
    cv.rect(19, 51, 76, 60, c("ink", 0))
    cv.hline(19, 76, 51, c("asphalt", 1))
    for rx_s, ry_s in ((18, 50), (77, 50), (18, 61), (77, 61), (41, 50), (54, 50)):
        cv.px(rx_s, ry_s, c("aka", 5))

    # Left Pictogram (x=21..39, y=52..59): Scoped Bolt-Action Rifle Silhouette
    rifle_rows = [
        ".......WWWW........",
        "......SSSSSS.......",
        "....WWWWWWWWWWWWWW.",
        "...CCCCCCCCSSSSSSSS",
        "..CCCCCSSSSS..SS...",
        ".CCCCC.SS..S.......",
        ".CCCC..SS..........",
        "..CC...............",
    ]
    cv.stamp(
        21,
        52,
        rifle_rows,
        {
            "W": c("white", 6),
            "S": c("steel", 5),
            "C": c("cha", 5),
        },
    )

    # Center Pictogram (x=42..53, y=51..60): Fortified Steel & Crimson Bastion Shield
    shield_rows = [
        "..WWWWWWWW..",
        ".WSSSSSSSSW.",
        ".WSRRRRRRSW.",
        ".WSRWWWWRSS.",
        ".WSRWAAWRSS.",
        "..SRWAAWRS..",
        "..SRWWWWR...",
        "...SRRRRS...",
        "....SRRS....",
        ".....SS.....",
    ]
    cv.stamp(
        42,
        51,
        shield_rows,
        {
            "W": c("white", 6),
            "S": c("steel", 5),
            "R": c("red", 3),
            "A": c("aka", 5),
        },
    )

    # Right Pictogram (x=58..72, y=51..59): 3 Standing Brass/Copper Shell Cartridges
    for cx_sh in (58, 63, 68):
        cv.px(cx_sh + 1, 51, c("white", 6))
        cv.hline(cx_sh + 1, cx_sh + 2, 52, c("aka", 5))
        cv.hline(cx_sh, cx_sh + 3, 53, c("aka", 4))
        cv.hline(cx_sh, cx_sh + 3, 54, c("kuro", 2))
        for cy_sh in range(55, 59):
            cv.px(cx_sh, cy_sh, c("cha", 7))
            cv.px(cx_sh + 1, cy_sh, c("cha", 6))
            cv.px(cx_sh + 2, cy_sh, c("cha", 5))
            cv.px(cx_sh + 3, cy_sh, c("cha", 3))
        cv.hline(cx_sh, cx_sh + 3, 59, c("cha", 6))
        cv.px(cx_sh, 59, c("white", 6))

    # --- E. Armored Steel Shutter Bay & Forecourt Munitions (y=64..93) ---
    cv.bevel_box(24, 64, 71, 91, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    for by_bolt in range(66, 90, 5):
        cv.px(26, by_bolt, c("steel", 5))
        cv.px(69, by_bolt, c("steel", 4))
    # Caged crimson security beacon above shutter lintel
    cv.rect(46, 64, 49, 66, c("kuro", 0))
    cv.rect(47, 64, 48, 65, c("red", 4))

    # Upper Half-Raised Ribbed Armored Blast Shutter (x=28..67, y=67..77)
    cv.rect(28, 67, 67, 89, c("ink", 0))
    for sy in range(67, 78):
        mod = (sy - 67) % 3
        if mod == 0:
            cv.hline(28, 67, sy, c("steel", 5))
        elif mod == 1:
            cv.hline(28, 67, sy, c("ibushi", 3))
        else:
            cv.hline(28, 67, sy, c("kuro", 1))
    cv.hline(28, 67, 77, c("aka", 4))
    cv.rect(36, 76, 39, 77, c("coolwhite", 5))
    cv.rect(56, 76, 59, 77, c("coolwhite", 5))

    # Illuminated Armory Trade Counter & Vertical Rifle Rack inside Bay (y=78..88)
    cv.rect(30, 78, 65, 84, c("asphalt", 0))
    cv.rect(45, 78, 50, 80, c("aka", 5))
    cv.px(47, 79, c("white", 6))
    for gx in (32, 35, 38, 41, 54, 57, 60, 63):
        cv.vline(gx, 79, 83, c("steel", 4))
        cv.px(gx, 79, c("white", 5))
    # Heavy Steel Trade Counter & Treaded Blast Ramp
    cv.bevel_box(28, 84, 67, 87, c("steel", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(26, 88, 69, 93, c("ibushi", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for tx_tr in range(30, 66, 4):
        cv.vline(tx_tr, 89, 92, c("kuro", 1))

    # Forecourt Flanks: Left Sandbagged Toe-Wall + Padlocked Locker; Right Crate & Bollard
    cv.sandbag(6, 82, 9, 5, shade_bias=0)
    cv.sandbag(14, 82, 9, 5, shade_bias=-1)
    cv.sandbag(8, 87, 11, 5, shade_bias=1)
    cv.bevel_box(73, 80, 85, 91, c("moss", 2), c("moss", 4), c("moss", 0), c("kuro", 0))
    cv.hline(74, 84, 85, c("steel", 4))
    cv.rect(78, 85, 80, 87, c("cha", 6))
    cv.bevel_box(86, 83, 89, 91, c("aka", 3), c("aka", 5), c("aka", 1), c("kuro", 0))
    cv.hline(87, 88, 85, c("coolwhite", 5))

    return cv


# ==============================================================================
# 3. wl-f18-bld-mutant-bio-research-pod.png (7x6 tiles = 112x96 px)
#    Cracked Pre-War Bio-Containment Lab Dome — ribbed gunmetal/white steel pod
#    overgrown with glowing cyan/emerald mutant vines, shattered cryo-port, and
#    Biohazard Trefoil, DNA Helix & Mutagen Flask Pictogram inside
#    signSlot (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
# ==============================================================================
def build_mutant_bio_research_pod(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(112, 96, pal)
    c = cv.c

    # --- A. Ground Contact Shadow, Containment Pad & Glowing Mutagen Spill (y=84..95) ---
    cv.rect(6, 92, 106, 94, c("kuro", 0))
    cv.rect(10, 94, 102, 95, c("asphalt", 0))
    cv.bevel_box(7, 85, 105, 93, c("pavement", 2), c("concrete", 3), c("pavement", 0), c("kuro", 0))
    # Glowing emerald/cyan mutagen puddle spilled beneath shattered left cryo-port!
    cv.disc(21.0, 91.0, 10.5, 2.8, c("foliage", 1))
    cv.disc(21.0, 91.0, 8.2, 2.1, c("foliage", 4))
    cv.disc(20.0, 90.8, 5.0, 1.3, c("foliage", 6))
    cv.px(18, 90, c("white", 6))
    cv.px(25, 91, c("glass", 6))

    # --- B. 3/4 Ribbed Gunmetal & Cool-White Pre-War Bio-Dome (y=3..48) ---
    cx_d = 55.5
    for y in range(4, 49):
        dy_n = max(0.0, (48.0 - y) / 44.0)
        half_w = int(round(49.0 * math.sqrt(max(0.06, 1.0 - (dy_n ** 2.15)))))
        lx = max(6, int(round(cx_d - half_w)))
        rx = min(105, int(round(cx_d + half_w)))
        cv.px(lx, y, c("kuro", 0))
        cv.px(rx, y, c("kuro", 0))

        for x in range(lx + 1, rx):
            dx_rel = (x - cx_d) / max(1.0, float(half_w))
            rib_pos = (x - 56) / max(0.45, math.sqrt(max(0.2, 1.0 - 0.55 * dy_n * dy_n)))
            rib_mod = abs((rib_pos + 64.0) % 14.0)
            is_rib = rib_mod < 2.1
            is_ring_seam = y in (14, 26, 38)

            illum = -0.55 * dx_rel + 0.45 * dy_n
            if is_rib or is_ring_seam:
                s_idx = 4 if illum > 0.15 else (3 if illum > -0.15 else 1)
                if rib_mod < 0.8:
                    s_idx = min(5, s_idx + 1)
                col = c("steel", s_idx)
            else:
                w_idx = 5 if illum > 0.28 else (4 if illum > 0.05 else (3 if illum > -0.2 else 1))
                h = _hash2(x, y, 71)
                if y > 38 and h < 45:
                    col = c("concrete", 2)
                elif is_ring_seam or (y in (15, 27, 39) and h < 60):
                    col = c("aka", 2 if dx_rel > 0 else 3)
                else:
                    col = c("coolwhite", w_idx)
            cv.px(x, y, col)

    # Dome equator collar ring with clinical steel/white hazard segments (y=46..48)
    cv.bevel_box(6, 46, 105, 49, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for rx_eq in range(10, 102, 6):
        cv.px(rx_eq, 47, c("coolwhite", 5))
        cv.px(rx_eq + 1, 47, c("kuro", 1))

    # Right Dome Intact Pre-War Cryo-Scrubber Manifold & Frosted Coolant Pipes (x=72..99, y=13..45)
    cv.bevel_box(75, 14, 92, 26, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for vx in range(77, 91, 3):
        cv.vline(vx, 16, 24, c("ink", 0))
        cv.vline(vx + 1, 16, 24, c("steel", 4))
    # Frosted stainless cryo-coolant pipes feeding down right dome flank
    cv.rect(92, 18, 97, 21, c("steel", 4))
    cv.rect(95, 18, 98, 45, c("steel", 3))
    cv.vline(96, 19, 44, c("white", 6))
    cv.disc(83.5, 33.0, 5.2, 3.2, c("kuro", 0))
    cv.disc(83.5, 33.0, 4.0, 2.2, c("glass", 4))
    cv.px(82, 32, c("white", 6))

    # Cracked Bio-Dome Breach + Bent Steel Ribs + Glowing Mutant Vines (x=14..66, y=5..46)
    breach_pts = [
        (24, 11, 43, 15),
        (20, 15, 47, 20),
        (22, 20, 45, 25),
        (26, 25, 40, 29),
    ]
    for bx0, by0, bx1, by1 in breach_pts:
        cv.rect(bx0, by0, bx1, by1, c("foliage", 0))
        cv.hline(bx0, bx1, by0, c("kuro", 0))
        cv.hline(bx0 + 1, bx1 - 1, by1, c("coolwhite", 5))
    # Snapped gunmetal rib stubs jutting into the fracture cavity
    cv.line(29, 10, 31, 16, c("steel", 4))
    cv.line(41, 11, 39, 16, c("steel", 3))
    cv.disc(33.5, 19.5, 7.5, 4.2, c("foliage", 2))
    cv.disc(33.5, 19.5, 4.5, 2.4, c("foliage", 4))

    # Tangled Mutant Vine Tendrils & Leaf Fronds crawling across dome
    vine_paths = [
        [(31, 16), (26, 21), (20, 28), (15, 36), (13, 46), (15, 54)],
        [(35, 18), (38, 26), (43, 33), (49, 40), (54, 46)],
        [(38, 16), (47, 18), (55, 22), (62, 29), (66, 37)],
        [(28, 22), (29, 31), (26, 39), (23, 47), (21, 55)],
        [(33, 14), (24, 14), (17, 19), (13, 26)],
    ]
    for path in vine_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            cv.line(x0, y0, x1, y1, c("foliage", 1))
            cv.line(x0 - 1, y0, x1 - 1, y1, c("foliage", 3))
            cv.line(x0, y0 - 1, x1, y1 - 1, c("green", 3))

    # Glowing Cyan & Emerald Bioluminescent Mutant Spore-Pods
    spore_nodes = [
        (25, 20, True),
        (37, 24, False),
        (19, 30, True),
        (45, 34, True),
        (56, 23, False),
        (28, 36, False),
        (64, 34, True),
        (14, 43, False),
        (51, 43, True),
        (17, 19, False),
    ]
    for sx_p, sy_p, is_cyan in spore_nodes:
        cv.disc(sx_p, sy_p, 2.6, 2.2, c("foliage", 0))
        if is_cyan:
            cv.disc(sx_p, sy_p, 1.8, 1.5, c("glass", 5))
            cv.px(sx_p, sy_p, c("white", 6))
        else:
            cv.disc(sx_p, sy_p, 1.8, 1.5, c("foliage", 6))
            cv.px(sx_p, sy_p, c("green", 5))

    # --- C. Lower Pod Bulkhead Wall & SignSlot (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63) ---
    cv.bevel_box(8, 49, 103, 86, c("coolwhite", 2), c("coolwhite", 4), c("concrete", 1), c("kuro", 0))
    for vx_seam in (35, 76):
        cv.vline(vx_seam, 49, 85, c("steel", 1))
        cv.vline(vx_seam + 1, 49, 85, c("coolwhite", 4))
    for hy_seam in (64, 76):
        cv.hline(9, 102, hy_seam, c("concrete", 2))

    # SignSlot Plaque (x=32..79, y=48..63): ZERO text/letters!
    # Biohazard Trefoil + Intertwined DNA Helix + Bubbling Mutagen Conical Flask!
    cv.rect(32, 48, 79, 63, c("kuro", 0))
    cv.bevel_box(33, 49, 78, 62, c("steel", 2), c("coolwhite", 4), c("kuro", 1), None)
    cv.rect(35, 51, 76, 60, c("ink", 0))
    cv.hline(35, 76, 51, c("teal", 0))
    for rx_b, ry_b in ((34, 50), (77, 50), (34, 61), (77, 61)):
        cv.px(rx_b, ry_b, c("foliage", 5))

    # Left Pictogram (x=37..51, y=51..60): Crisp 3-Lobe Biohazard Trefoil Emblem
    biohazard_rows = [
        "....GG...GG....",
        "...GFFG.GFFG...",
        "...GFWGGGWFG...",
        ".....GWWWG.....",
        "..GG.GW.WG.GG..",
        ".GFFGG...GGFFG.",
        ".GFWWG...GWWFG.",
        ".GFFG.GGG.GFFG.",
        "..GG.GFFFG.GG..",
        ".....G...G.....",
    ]
    cv.stamp(
        37,
        51,
        biohazard_rows,
        {
            "W": c("white", 6),
            "F": c("foliage", 6),
            "G": c("foliage", 4),
        },
    )

    # Center Pictogram (x=53..59, y=51..60): Intertwined Cyan/Emerald DNA Double-Helix
    dna_rows = [
        ".CC..EE",
        "..CCEE.",
        "...WC..",
        "..EECC.",
        ".EEWWCC",
        ".EE..CC",
        "..EECC.",
        "...CW..",
        "..CCEE.",
        ".CC..EE",
    ]
    cv.stamp(
        53,
        51,
        dna_rows,
        {
            "C": c("glass", 5),
            "E": c("foliage", 5),
            "W": c("white", 6),
        },
    )

    # Right Pictogram (x=62..75, y=51..60): Bubbling Mutagen Erlenmeyer Conical Flask
    flask_rows = [
        "....WWWWWW....",
        ".....W..W.....",
        ".....WBBW.....",
        "....W..B.W....",
        "...W..FF..W...",
        "..WFFFFFFFFW..",
        "..WFFWWWWFFW..",
        ".WFFFFEEFFFFW.",
        ".WEEEEEEEEEEW.",
        "..WWWWWWWWWW..",
    ]
    cv.stamp(
        62,
        51,
        flask_rows,
        {
            "W": c("coolwhite", 5),
            "B": c("glass", 6),
            "F": c("foliage", 6),
            "E": c("foliage", 4),
        },
    )

    # --- D. Central Pressurized Airlock Blast-Door & Hydraulic Jambs (x=37..74, y=64..93) ---
    cv.bevel_box(38, 64, 73, 90, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    # Hydraulic locking rams on left & right door jambs
    for hx_ram in (39, 71):
        cv.vline(hx_ram, 69, 86, c("steel", 5))
        cv.px(hx_ram, 74, c("aka", 4))
        cv.px(hx_ram, 81, c("aka", 4))
    # Overhead emerald/cyan decontamination beacon bar
    cv.rect(50, 65, 61, 67, c("teal", 1))
    cv.hline(51, 60, 66, c("glass", 6))
    # Double sliding airlock leaves with interlocking tooth-seal
    cv.bevel_box(42, 68, 55, 88, c("coolwhite", 2), c("coolwhite", 4), c("steel", 2), c("kuro", 0))
    cv.bevel_box(56, 68, 69, 88, c("coolwhite", 1), c("coolwhite", 3), c("steel", 1), c("kuro", 0))
    for ty_tooth in range(70, 87, 4):
        cv.hline(54, 57, ty_tooth, c("steel", 1))
        cv.hline(54, 57, ty_tooth + 1, c("steel", 4))
    cv.disc(50.0, 78.0, 3.2, 3.2, c("kuro", 0))
    cv.ring(50.0, 78.0, 2.6, 2.6, 0.45, c("steel", 5))
    cv.px(50, 78, c("aka", 5))
    cv.bevel_box(60, 72, 66, 78, c("glass", 2), c("glass", 5), c("glass", 0), c("kuro", 0))
    cv.px(62, 74, c("white", 6))
    # Biometric status pad beside airlock (pure LEDs, ZERO text)
    cv.bevel_box(34, 73, 37, 79, c("kuro", 1), c("steel", 4), c("kuro", 0), c("kuro", 0))
    cv.px(35, 75, c("foliage", 6))
    cv.px(36, 77, c("red", 4))
    cv.bevel_box(36, 88, 75, 93, c("steel", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for rx_rp in range(39, 73, 3):
        cv.vline(rx_rp, 89, 92, c("kuro", 1))

    # --- E. Left Wing: Shattered Cryo-Port Cylinder & Escaping Mutant Tendrils (x=10..33, y=52..92) ---
    cv.bevel_box(11, 53, 33, 58, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(11, 83, 33, 89, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    cv.rect(13, 59, 31, 82, c("ink", 0))
    for y in range(59, 83):
        for x in range(13, 32):
            dx_c = abs(x - 22)
            dy_c = abs(y - 71)
            in_breach = (dx_c * 1.2 + dy_c * 0.85) < (8.5 + ((x * 7 + y * 3) % 3))
            if not in_breach:
                col = c("glass", 5 if x < 18 else (4 if y < 65 else 2))
                cv.px(x, y, col)
            elif (dx_c * 1.2 + dy_c * 0.85) >= 7.2:
                cv.px(x, y, c("white", 6))
    # Glowing mutant root bulb & tendrils bursting through broken cryo-glass
    cv.disc(22.0, 72.0, 4.5, 5.5, c("foliage", 2))
    cv.line(22, 69, 14, 79, c("foliage", 5))
    cv.line(22, 72, 29, 85, c("foliage", 5))
    cv.line(21, 74, 19, 90, c("green", 4))
    cv.disc(22.0, 71.0, 2.2, 2.5, c("foliage", 6))
    cv.px(22, 71, c("white", 6))
    for gx_s, gy_s in ((11, 90), (15, 92), (28, 90), (31, 91)):
        cv.px(gx_s, gy_s, c("glass", 6))
        cv.px(gx_s + 1, gy_s, c("white", 6))

    # --- F. Right Wing: Intact Glowing Cryo-Tube & Stainless Dewar Manifold (x=77..102, y=52..90) ---
    cv.bevel_box(78, 53, 94, 58, c("steel", 2), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(78, 83, 94, 89, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    for y in range(59, 83):
        cv.px(79, y, c("kuro", 0))
        cv.px(93, y, c("kuro", 0))
        for x in range(80, 93):
            if x in (81, 82):
                col = c("white", 6) if x == 81 else c("glass", 6)
            elif x < 88:
                col = c("glass", 4 if y < 72 else 3)
            else:
                col = c("glass", 2)
            cv.px(x, y, col)
    cv.disc(86.5, 70.0, 3.0, 4.8, c("foliage", 2))
    cv.disc(86.0, 69.0, 1.8, 2.8, c("foliage", 5))
    cv.line(86, 74, 88, 79, c("foliage", 4))
    for bx_b, by_b in ((84, 62), (88, 64), (85, 77), (89, 79)):
        cv.px(bx_b, by_b, c("white", 6))
    cv.bevel_box(95, 61, 102, 88, c("coolwhite", 3), c("white", 5), c("steel", 2), c("kuro", 0))
    cv.hline(96, 101, 68, c("glass", 4))
    cv.hline(96, 101, 79, c("glass", 4))
    cv.disc(98.5, 58.0, 2.2, 2.2, c("kuro", 0))
    cv.px(98, 58, c("white", 6))

    return cv


# ==============================================================================
# 4. wl-f18-bld-water-purifier-pump-house.png (6x6 tiles = 96x96 px)
#    Settlement Water-Tower & Filtration Pump Station — rusted riveted cistern
#    tank on roof, dual blue/copper filter columns, manifold pipes & gauge dials,
#    and Pure Water-Droplet & Valve-Wheel Pictogram Sign inside
#    signSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63).
# ==============================================================================
def build_water_purifier_pump_house(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Ground Contact Shadow & Pump-Station Concrete Plinth (y=85..95) ---
    cv.rect(4, 92, 91, 94, c("kuro", 0))
    cv.rect(8, 94, 87, 95, c("asphalt", 0))
    cv.bevel_box(5, 86, 90, 93, c("pavement", 2), c("concrete", 3), c("pavement", 0), c("kuro", 0))

    # --- B. 3/4 Pump-House Roof Deck, Rusted Riveted Cistern Tank & Filters (y=1..47) ---
    for y in range(22, 48):
        inset = max(0, (30 - y) // 2)
        lx = 6 + inset
        rx = 89 - inset
        cv.px(lx, y, c("kuro", 0))
        cv.px(rx, y, c("kuro", 0))
        for x in range(lx + 1, rx):
            rib = (x - 8) % 4
            shade = 4 if y < 34 else 3
            if rib == 0:
                col = c("ibushi", 1)
            elif rib == 1:
                col = c("steel", min(5, shade + 1))
            else:
                col = c("ibushi", shade)
            cv.px(x, y, col)
    cv.bevel_box(5, 44, 90, 48, c("steel", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))

    # Safety Catwalk Handrail along Right Roof Edge (x=57..86, y=18..25)
    cv.hline(58, 85, 18, c("steel", 4))
    cv.hline(58, 85, 21, c("steel", 3))
    for rx_rail in (58, 67, 76, 85):
        cv.vline(rx_rail, 18, 25, c("steel", 2))

    # Prominent Rooftop Rusted Riveted Cylindrical Cistern Water Tank (x=11..55, y=1..43)
    for lx_leg in (14, 24, 41, 51):
        cv.rect(lx_leg, 34, lx_leg + 2, 43, c("kuro", 0))
        cv.vline(lx_leg + 1, 34, 42, c("steel", 3))
    cv.line(15, 35, 24, 42, c("steel", 2))
    cv.line(42, 42, 51, 35, c("steel", 2))

    # Cylindrical tank barrel body (x=11..55, y=9..35)
    for y in range(9, 36):
        cv.px(11, y, c("kuro", 0))
        cv.px(55, y, c("kuro", 0))
        for x in range(12, 55):
            dx_n = (x - 33.0) / 22.0
            if dx_n < -0.65:
                s_idx = 3
            elif dx_n < -0.15:
                s_idx = 5
            elif dx_n < 0.35:
                s_idx = 4
            elif dx_n < 0.72:
                s_idx = 2
            else:
                s_idx = 1

            plate_seam = (x - 12) % 9 == 0
            rust_zone = (
                (17 <= x <= 27 and 18 <= y <= 33)
                or (36 <= x <= 45 and 12 <= y <= 24)
                or (y >= 31 and _hash2(x, y, 91) < 130)
            )
            if plate_seam:
                col = c("kuro", 1)
            elif rust_zone:
                col = c("aka", max(1, min(5, s_idx)))
            else:
                col = c("steel", s_idx)
            cv.px(x, y, col)

    # Curved 3/4 bottom ellipse & top domed cistern cap
    for x in range(12, 55):
        dx_n = abs(x - 33.0) / 22.0
        dip = int(round(3.2 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
        cv.vline(x, 35, 35 + dip, c("aka", 2 if x < 34 else 1))
        cv.px(x, 35 + dip + 1, c("kuro", 0))
    cv.disc(33.0, 8.5, 22.0, 5.8, c("kuro", 0))
    cv.disc(33.0, 8.5, 21.0, 4.8, c("steel", 4))
    cv.disc(30.0, 7.8, 14.0, 3.2, c("steel", 5))
    cv.disc(27.0, 7.2, 7.5, 1.8, c("coolwhite", 5))
    # Top inspection manhole hatch + gooseneck vent pipe (x=29..43, y=1..7)
    cv.bevel_box(29, 3, 38, 7, c("aka", 3), c("aka", 5), c("aka", 1), c("kuro", 0))
    cv.hline(31, 36, 2, c("steel", 4))
    cv.vline(41, 1, 6, c("steel", 4))
    cv.hline(41, 43, 1, c("steel", 5))
    cv.px(43, 2, c("kuro", 1))

    # 3 Horizontal Riveted Iron Hoop Bands + Steel Service Ladder (x=15..19, y=7..37)
    for hy_hoop in (15, 23, 31):
        cv.hline(12, 54, hy_hoop, c("kuro", 1))
        cv.hline(12, 54, hy_hoop + 1, c("aka", 3))
        for rx_rv in range(14, 53, 4):
            cv.px(rx_rv, hy_hoop, c("steel", 6 if rx_rv < 36 else 4))
    cv.vline(15, 8, 37, c("kuro", 0))
    cv.vline(19, 8, 37, c("kuro", 0))
    for ly_rung in range(10, 36, 3):
        cv.hline(16, 18, ly_rung, c("steel", 5))

    # External Vertical Glass Water-Level Sight Tube on Cistern (x=46..49, y=13..33)
    cv.rect(46, 13, 49, 33, c("kuro", 0))
    for wy_lvl in range(14, 33):
        if wy_lvl < 18:
            cv.px(47, wy_lvl, c("coolwhite", 4))
            cv.px(48, wy_lvl, c("steel", 2))
        elif wy_lvl == 18:
            cv.px(47, wy_lvl, c("red", 4))  # Red float level marker
            cv.px(48, wy_lvl, c("white", 6))
        else:
            cv.px(47, wy_lvl, c("glass", 5))
            cv.px(48, wy_lvl, c("glass", 3))

    # Right Rooftop Dual Sand/Charcoal Filtration Cylinders & Copper Manifold (x=59..84, y=10..42)
    for fx0 in (60, 72):
        cv.bevel_box(fx0, 12, fx0 + 9, 41, c("tile", 3), c("tile", 5), c("tile", 1), c("kuro", 0))
        cv.disc(fx0 + 4.5, 12.0, 4.5, 2.2, c("tile", 5))
        cv.hline(fx0 + 1, fx0 + 8, 20, c("steel", 4))
        cv.hline(fx0 + 1, fx0 + 8, 32, c("steel", 4))
        cv.rect(fx0 + 3, 23, fx0 + 6, 29, c("glass", 5))
        cv.px(fx0 + 4, 24, c("white", 6))
    cv.rect(54, 18, 61, 20, c("aka", 4))
    cv.hline(54, 61, 18, c("cha", 6))
    cv.rect(68, 15, 73, 17, c("aka", 4))
    cv.hline(68, 73, 15, c("cha", 6))

    # --- C. Lower Pump-House Masonry & SignSlot (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63) ---
    cv.bevel_box(6, 48, 89, 87, c("concrete", 2), c("concrete", 4), c("concrete", 0), c("kuro", 0))
    for wy_c in range(66, 86, 6):
        cv.hline(7, 88, wy_c, c("concrete", 1))
    # Subtle dampness moss along wet lower plinth
    for mx in range(8, 88, 3):
        if _hash2(mx, 85, 19) < 95:
            cv.px(mx, 85, c("moss", 2))

    # SignSlot Plaque (x=16..79, y=48..63): ZERO text/letters!
    # Pure Clean Water-Droplet over Ripples + Copper Flange + 4-Spoke Red Valve Wheel!
    cv.rect(16, 48, 79, 63, c("kuro", 0))
    cv.bevel_box(17, 49, 78, 62, c("steel", 2), c("steel", 5), c("kuro", 1), None)
    cv.rect(19, 51, 76, 60, c("ink", 0))
    cv.hline(19, 76, 51, c("teal", 1))
    for rx_r, ry_r in ((18, 50), (77, 50), (18, 61), (77, 61), (47, 50), (47, 61)):
        cv.px(rx_r, ry_r, c("aka", 5))

    # Left Pictogram (x=22..42, y=51..60): Pure Water-Droplet & Concentric Ripples
    droplet_rows = [
        ".........WW.........",
        "........WGGW........",
        ".......WWGGGW.......",
        "......WWGGGGGW......",
        ".....WWGGGGCCGW.....",
        ".....WWGGGGCCCW.....",
        "......WGGGGCCW......",
        "...GGG.WWWWWW.GGG...",
        "..GWWGGGGGGGGGGWWG..",
        "....GGGGGGGGGGGG....",
    ]
    cv.stamp(
        22,
        51,
        droplet_rows,
        {
            "W": c("white", 6),
            "G": c("glass", 5),
            "C": c("glass", 3),
        },
    )

    # Center Copper Pipe-Union Divider (x=46..48, y=52..59)
    cv.rect(46, 52, 48, 59, c("aka", 4))
    cv.vline(47, 52, 59, c("cha", 6))
    cv.hline(45, 49, 55, c("steel", 5))
    cv.hline(45, 49, 56, c("kuro", 2))

    # Right Pictogram (x=54..70, y=51..60): 4-Spoke Industrial Red Valve Handwheel
    valve_rows = [
        "....RRRRRRRR....",
        "..RRWWWWWWWWRR..",
        ".RRW..RRRR..WRR.",
        ".RW..R..WW..RWR.",
        "RWR.R..WWWW..RWR",
        "RWRRRRRWSSWRRRWR",
        "RWR.R..WWWW..RWR",
        ".RW..R..WW..RWR.",
        ".RRW..RRRR..WRR.",
        "..RRRRRRRRRRRR..",
    ]
    cv.stamp(
        54,
        51,
        valve_rows,
        {
            "R": c("red", 3),
            "W": c("aka", 5),
            "S": c("white", 6),
        },
    )

    # --- D. Central Watertight Pump-Room Double Door (x=32..63, y=64..93) ---
    cv.bevel_box(32, 64, 63, 91, c("steel", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(35, 66, 47, 89, c("ibushi", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    cv.bevel_box(48, 66, 60, 89, c("ibushi", 2), c("steel", 4), c("kuro", 1), c("kuro", 0))
    for px_c in (41, 54):
        cv.disc(px_c, 73.0, 3.2, 3.2, c("kuro", 0))
        cv.disc(px_c, 73.0, 2.2, 2.2, c("glass", 4))
        cv.px(px_c - 1, 72, c("white", 6))
    cv.rect(45, 79, 46, 82, c("aka", 5))
    cv.rect(49, 79, 50, 82, c("aka", 4))
    cv.bevel_box(31, 89, 64, 93, c("steel", 3), c("steel", 5), c("kuro", 1), c("kuro", 0))
    for gx_d in range(34, 62, 3):
        cv.vline(gx_d, 90, 92, c("ink", 0))

    # --- E. Left Manifold: Copper/Steel Pipes, Twin Gauge Dials & Valve Wheel (x=7..31, y=64..91) ---
    cv.rect(9, 64, 12, 88, c("kuro", 0))
    for y in range(64, 88):
        cv.px(10, y, c("cha", 6))
        cv.px(11, y, c("aka", 3))
    cv.rect(25, 64, 28, 88, c("kuro", 0))
    for y in range(64, 88):
        cv.px(26, y, c("steel", 5))
        cv.px(27, y, c("steel", 2))
    cv.rect(9, 75, 29, 78, c("aka", 3))
    cv.hline(10, 28, 76, c("cha", 6))
    cv.vline(19, 74, 79, c("steel", 5))

    # Twin Circular Analog Pressure Gauge Dials (ZERO digits — crisp needle only!)
    for gx_c in (15, 22):
        cv.disc(gx_c, 69.5, 3.4, 3.4, c("kuro", 0))
        cv.disc(gx_c, 69.5, 2.4, 2.4, c("white", 6))
        cv.px(gx_c - 1, 68, c("teal", 3))
        cv.px(gx_c, 69, c("red", 3))
        cv.px(gx_c + 1, 68, c("red", 3))
        cv.vline(gx_c, 73, 75, c("steel", 4))

    # Front Cast-Iron Red Valve Handwheel on Manifold (x=14..22, y=79..87)
    cv.disc(18.0, 83.0, 4.2, 4.2, c("kuro", 0))
    cv.ring(18.0, 83.0, 3.5, 3.5, 0.50, c("red", 3))
    cv.hline(15, 21, 83, c("red", 4))
    cv.vline(18, 80, 86, c("red", 4))
    cv.px(18, 83, c("white", 6))

    # --- F. Right Clean-Water Spigot, Stone Basin Trough & Blue Water Jerrycans (x=65..89, y=65..92) ---
    cv.rect(65, 70, 73, 72, c("aka", 4))
    cv.hline(65, 72, 70, c("cha", 6))
    cv.vline(72, 71, 74, c("cha", 6))
    cv.px(70, 69, c("red", 4))  # Small brass/red tap handle
    for wy_s in range(75, 81):
        cv.px(72, wy_s, c("white", 6) if wy_s % 2 == 0 else c("glass", 5))
    cv.bevel_box(65, 79, 79, 91, c("concrete", 3), c("concrete", 5), c("concrete", 1), c("kuro", 0))
    cv.rect(67, 81, 77, 85, c("glass", 4))
    cv.hline(68, 75, 82, c("glass", 6))
    cv.px(72, 82, c("white", 6))

    # Two Purified-Water Blue Plastic Jerrycans / Carboys on Wood Duckboard (x=80..89, y=77..92)
    cv.rect(80, 90, 89, 92, c("wood", 3))
    cv.bevel_box(80, 78, 85, 90, c("blue", 3), c("blue", 5), c("blue", 1), c("kuro", 0))
    cv.px(82, 77, c("white", 6))
    cv.hline(81, 84, 84, c("blue", 1))
    cv.bevel_box(84, 81, 89, 90, c("glass", 4), c("glass", 6), c("glass", 2), c("kuro", 0))
    cv.px(86, 80, c("red", 4))

    return cv


# ==============================================================================
# Strict Programmatic Validation & Batch Runner
# ==============================================================================
SPRITE_BUILDERS = [
    ("wl-f18-bld-rig-garage-workshop.png", (112, 96), build_rig_garage_workshop),
    ("wl-f18-bld-gun-ammo-armory.png", (96, 96), build_gun_ammo_armory),
    ("wl-f18-bld-mutant-bio-research-pod.png", (112, 96), build_mutant_bio_research_pod),
    ("wl-f18-bld-water-purifier-pump-house.png", (96, 96), build_water_purifier_pump_house),
]


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F57 Wasteland-Ruins Hero Buildings B")
    parser.add_argument(
        "--palette",
        type=Path,
        default=Path("harness/object-gen-v2/palettes/wasteland-ruins.json"),
        help="Path to locked wasteland-ruins.json palette",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Directory to write verified 1x PNGs",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    for fname, expected_sz, fn in SPRITE_BUILDERS:
        canvas = fn(pal)
        stats = verify_sprite(canvas.img, expected_sz, pal)
        if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
            raise RuntimeError(f"Validation failed for {fname}: {stats}")
        out_path = args.out_dir / fname
        canvas.save(out_path)
        if args.preview_dir is not None:
            up = canvas.img.resize((expected_sz[0] * 4, expected_sz[1] * 4), Image.Resampling.NEAREST)
            up.save(args.preview_dir / fname, format="PNG")
        summary.append({"file": fname, **stats})

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
