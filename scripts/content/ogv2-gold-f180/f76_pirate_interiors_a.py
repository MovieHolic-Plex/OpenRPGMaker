#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F76 — Pirate-Isles Seamless Indoor Wall & Captain's Cabin / Tavern Interiors A
Produces ONLY these 5 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/pirate-isles.json (pv=0, av=0, #000000=0, ZERO text/letters):

  1. pi-f18-in-wall-galleon-cabin.png          (64x48, 4x3, structure) — Pirate Galleon Captain's Cabin Bulkhead Wall (mod-64 seamless, 100% opaque)
  2. pi-f18-in-captain-sea-chart-table.png     (64x48, 4x3, furniture) — Carved Mahogany Captain's Chart Table with Treasure Map, Dagger, Spyglass & Sextant
  3. pi-f18-in-rum-barrel-tavern-bar.png       (80x48, 5x3, furniture) — Shipwreck Tavern Teak-Plank & Ship-Wheel Bar Counter with Tapped Keg, Skull Mug & Tankards
  4. pi-f18-in-ship-wheel-chandelier-hang.png  (48x48, 3x3, furniture, hang: true) — Hanging Wooden Ship's Helm Wheel Chandelier with 6 Dripping Candles & Chains
  5. pi-f18-in-pirate-gambling-barrel-table.png (48x48, 3x3, furniture) — Round Ship-Hatch Gambling Table on Giant Oak Barrel with Dice Cup, Doubloons, Flintlock & Keg Stools
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from PIL import Image


RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def load_pirate_ramps(
    palette_path: Path,
) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic Pirate-Isles material aliases mapped 100% to exact pirate-isles.json colors:
    ramps["teak"] = [
        ramps["darkwood"][0],   # 0: pitch-tarred ship teak contour (#130d13)
        ramps["darkwood"][1],   # 1: caulked hull seam / deep mortise shadow
        ramps["cha"][1],        # 2: dark oiled hull timber shadow
        ramps["cha"][2],        # 3: weathered ship-teak mid-dark
        ramps["cha"][3],        # 4: warm ship-teak plank face
        ramps["cha"][4],        # 5: sunlit teak 3/4 deck beam / stave
        ramps["cha"][5],        # 6: golden-honey teak bevel highlight
        ramps["cha"][6],        # 7: salt-kissed teak specular lip
    ]
    ramps["mahogany"] = [
        ramps["darkwood"][0],   # 0: deep captain's mahogany contour
        ramps["aka"][0],        # 1: carved mahogany recess shadow
        ramps["aka"][1],        # 2: dark wine-mahogany shadow
        ramps["brick"][2],      # 3: rich polished mahogany mid-dark
        ramps["aka"][3],        # 4: warm reddish mahogany tabletop mid
        ramps["aka"][4],        # 5: sunlit mahogany 3/4 bevel
        ramps["aka"][5],        # 6: satin mahogany frame highlight
        ramps["aka"][6],        # 7: bright varnished mahogany glint
    ]
    ramps["oak_cask"] = [
        ramps["soil"][0],       # 0: dark tarred barrel contour (#2a1a24)
        ramps["soil"][1],       # 1: coopered stave seam shadow
        ramps["soil"][2],       # 2: dark seasoned rum-cask oak
        ramps["soil"][3],       # 3: warm oak barrel stave mid
        ramps["soil"][4],       # 4: sunlit oak stave / hatch board
        ramps["soil"][5],       # 5: dry blonde oak top plane
        ramps["cedar"][5],      # 6: scrubbed deck-oak highlight
        ramps["cedar"][6],      # 7: pale salt-bleached wood glint
    ]
    ramps["brass"] = [
        ramps["orange"][0],     # 0: antique tarnished brass contour
        ramps["orange"][1],     # 1: deep brass recess
        ramps["orange"][2],     # 2: shaded maritime brass
        ramps["orange"][3],     # 3: rich gimbal brass / gold doubloon mid
        ramps["orange"][4],     # 4: bright polished brass / gold coin
        ramps["orange"][5],     # 5: radiant gold highlight
        ramps["rooftile"][6],   # 6: pale specular brass glint
        ramps["yellow"][5],     # 7: incandescent candle-core glint
    ]
    ramps["iron"] = [
        ramps["kuro"][0],       # 0: wrought-iron / contact shadow (#0b1521)
        ramps["kuro"][1],       # 1: cast cannon-iron deep shadow
        ramps["kuro"][2],       # 2: oiled gunmetal hoop / chain dark
        ramps["kuro"][3],       # 3: forged iron mid-dark
        ramps["steel"][3],      # 4: pewter mug / cutlass fuller mid
        ramps["steel"][4],      # 5: polished pewter / steel blade
        ramps["steel"][5],      # 6: honed cutlass edge highlight
        ramps["white"][5],      # 7: razor steel specular glint
    ]
    ramps["lagoon"] = [
        ramps["glass"][0],      # 0: deep abyssal sea / window leading contour
        ramps["glass"][1],      # 1: distant deep-ocean horizon band
        ramps["teal"][1],       # 2: deep Caribbean reef teal
        ramps["teal"][2],       # 3: rich turquoise sea mid
        ramps["lawn"][4],       # 4: sunlit emerald-turquoise lagoon
        ramps["teal"][4],       # 5: bright turquoise wave shimmer
        ramps["glass"][5],      # 6: tropical azure sky / glass sheen
        ramps["glass"][6],      # 7: seafoam crest / window glass glint
    ]
    ramps["parchment"] = [
        ramps["straw"][0],      # 0: dark parchment / skull contour
        ramps["yellow"][1],     # 1: singed chart edge / eye-socket shadow
        ramps["yellow"][2],     # 2: aged vellum stain / shaded bone
        ramps["yellow"][3],     # 3: warm treasure-chart parchment mid
        ramps["yellow"][4],     # 4: sunlit vellum / ivory skull / tallow
        ramps["cream"][5],      # 5: pale bone dice / melted wax drip
        ramps["cream"][6],      # 6: frothy ale head / bright ivory
        ramps["white"][6],      # 7: crisp white foam / flame center
    ]
    ramps["bottle_green"] = [
        ramps["foliage"][0],    # 0: dark rum-bottle contour
        ramps["green"][0],      # 1: deep bottle glass shadow
        ramps["green"][1],      # 2: dark emerald rum glass
        ramps["green"][2],      # 3: translucent green bottle mid
        ramps["green"][3],      # 4: backlit green bottle shoulder
        ramps["green"][4],      # 5: bright green glass highlight
        ramps["green"][5],      # 6: green glass specular glint
    ]
    ramps["crimson"] = [
        ramps["red"][0],        # 0: dark crimson contour
        ramps["red"][1],        # 1: deep burgundy shadow
        ramps["red"][2],        # 2: pirate crimson wrap / pouch mid
        ramps["red"][3],        # 3: bright wax seal / ruby pommel / route dot
        ramps["red"][4],        # 4: sunlit crimson highlight
        ramps["red"][5],        # 5: pale ruby glint
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to pirate-isles.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap_x: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            if wrap_x:
                self.pset_w(cx, cy, col)
            else:
                self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch in (".", " "):
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self, require_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_opaque:
                        raise AssertionError(f"Unexpected transparent pixel at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation a={a} at ({x},{y})")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black #000000 at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation {(r, g, b)} at ({x},{y})")

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [px for row in self.buf for px in row]
        im.putdata(flat)
        return im

    def save(self, path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        self.assert_locked_invariants(require_opaque=require_opaque)
        im = self.to_image()
        im.save(path, format="PNG")
        if also_x4:
            x4 = im.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(path.with_name(path.stem + "-x4.png"), format="PNG")


# =============================================================================
# 1. pi-f18-in-wall-galleon-cabin.png (64x48, 4x3 — Seamless Cabin Bulkhead)
#    Pirate Galleon Captain's Cabin Bulkhead Wall (100% opaque, mod-64 seamless):
#    - y=0..4: 3/4 ship-teak deck beam header with caulked plank joints & bolts
#    - y=5..33: Curved timber hull ribs + caulked horizontal ship-teak planks
#    - x=21..42, y=8..31: Arched mullioned stern/port window showing turquoise sea
#    - x=4..16: Crossed steel pirate cutlasses on carved mahogany shield plaque
#    - x=47..59: Brass gimbal ship's lamp with glowing chimney & plumb weight
# =============================================================================
def build_wall_galleon_cabin(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Ship-Teak Deck Beam Header (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("teak", 0))
    for y in (1, 2):
        for x in range(64):
            xm = x % 16
            if xm == 15:
                col = c("teak", 1)  # pitch-caulked upper deck seam every 16px
            elif xm == 0:
                col = c("teak", 7 if y == 1 else 6)
            else:
                g = hnoise(x // 3, y, 71)
                col = c("teak", 6 if (y == 1 and g > 95) else 5)
            cv.pset_w(x, y, col)
    # Sunlit front deck-beam lip (y=3) with recessed brass bolt heads + deep cornice soffit (y=4)
    for x in range(64):
        if x % 8 == 4:
            cv.pset_w(x, 2, c("iron", 1))
            cv.pset_w(x, 3, c("brass", 5))
        else:
            cv.pset_w(x, 3, c("teak", 7 if (x % 16) < 14 else 4))
        cv.pset_w(x, 4, c("teak", 1 if x % 4 != 0 else 2))

    # --- 1B. Horizontal Pitch-Caulked Ship-Teak Bulkhead Planks (y=5..33) ---
    seam_ys = {5, 10, 15, 20, 25, 30}
    butt_xs_by_band = {0: (14, 46), 1: (30, 62), 2: (10, 38), 3: (24, 54), 4: (16, 48), 5: (32, 60)}
    for y in range(5, 34):
        band = (y - 5) // 5
        dy_band = (y - 5) % 5
        for x in range(64):
            # Subtle warm lantern glow falloff around right gimbal lamp (cx=53, cy=18)
            dist_lamp = math.hypot(x - 53.0, y - 18.0)
            lamp_boost = 1 if dist_lamp < 8.5 else 0
            if y in seam_ys:
                col = c("teak", 1 if y > 5 else 0)
            elif x in butt_xs_by_band.get(band, ()):
                col = c("teak", 1)
            elif (x - 1 in butt_xs_by_band.get(band, ()) or x + 1 in butt_xs_by_band.get(band, ())) and dy_band in (2, 4):
                col = c("oak_cask", 5)  # wooden treenail pegs flanking plank butt joints
            elif dy_band == 1:
                col = c("teak", min(7, 5 + lamp_boost))
            elif dy_band == 4:
                col = c("teak", 2 + lamp_boost)
            else:
                g = hnoise((x % 64) // 4, y, 103)
                base_idx = 4 if g > 110 else 3
                col = c("teak", min(6, base_idx + lamp_boost))
            cv.pset_w(x, y, col)

    # --- 1C. Curved Timber Hull Ribs & Forged Hanging-Knee Brackets (mod-64 seamless) ---
    # Rib 0 straddles x=61..63 & x=0..2 (seamless 6px main timber rib when tiled!),
    # Rib 1 (x=17..19) & Rib 2 (x=44..46) frame the central arched stern window bay.
    for y in range(5, 34):
        # Upper curved ship hull knee flare near deck header (y=5..10) & hull bilge curve near y=30..33
        knee_flare = 2 if y <= 6 else (1 if y <= 9 else (1 if y >= 32 else 0))
        # Seam-straddling heavy hull rib centered at x=63.5 -> spans [-2 - knee_flare .. +3 + knee_flare]
        xa_main, xb_main = 62 - knee_flare, 65 + knee_flare
        for rx in range(xa_main, xb_main + 1):
            dx = rx - xa_main
            w_rib = xb_main - xa_main
            if dx in (0, w_rib):
                col = c("mahogany", 0)
            elif dx == 1:
                col = c("mahogany", 5 if y > 6 else 4)
            elif dx == w_rib - 1:
                col = c("mahogany", 1)
            else:
                col = c("mahogany", 3 if dx <= w_rib // 2 else 2)
            cv.pset_w(rx, y, col)
        if y in (7, 13, 19, 25, 31):
            cv.pset_w(63, y, c("iron", 1))
            cv.pset_w(0, y, c("brass", 4))

        # Inner curved timber cabin ribs flanking the stern window (centers 18 and 45)
        for rcx, flare_dir in ((18, -1), (45, 1)):
            xa = rcx - 1 - (knee_flare if flare_dir < 0 else 0)
            xb = rcx + 1 + (knee_flare if flare_dir > 0 else 0)
            for rx in range(xa, xb + 1):
                if rx in (xa, xb):
                    col = c("mahogany", 0)
                elif rx == xa + 1:
                    col = c("mahogany", 5)
                else:
                    col = c("mahogany", 3 if rx < xb - 1 else 2)
                cv.pset(rx, y, col)
            if y in (8, 16, 24, 31):
                cv.pset(rcx, y, c("brass", 4))

    # Iron diagonal hanging-knee gussets bolting ribs into the overhead deck beam
    for kx, ky in ((3, 5), (4, 5), (3, 6), (60, 5), (59, 5), (60, 6), (16, 5), (47, 5)):
        cv.pset_w(kx, ky, c("iron", 4 if ky == 5 else 2))

    # --- 1D. Arched Mullioned Galleon Stern/Port Window Showing Turquoise Sea (x=21..42, y=7..31) ---
    for y in range(7, 30):
        # Classic galleon arched crown (y=7..12) + slightly canted stern-gallery sides
        arch_in = 5 if y == 7 else (3 if y == 8 else (2 if y == 9 else (1 if y in (10, 11) else 0)))
        xa, xb = 21 + arch_in, 42 - arch_in
        for x in range(xa, xb + 1):
            dist_edge = min(x - xa, xb - x)
            is_top_arch = (y <= 8) or (y == 9 and dist_edge <= 2)
            if dist_edge == 0 or y == 7:
                col = c("mahogany", 0)
            elif dist_edge == 1 or is_top_arch:
                col = c("brass", 4 if (x + y) % 5 == 0 else 3) if y == 8 else c("mahogany", 6 if x < 32 else 3)
            elif dist_edge == 2 or y == 9:
                col = c("lagoon", 0)  # inner leaded casement bezel
            else:
                # Scenic Caribbean Horizon & Sunlit Turquoise Lagoon Inside Glass (x=24..39, y=10..28)
                if y <= 16:
                    # Tropical azure sky + warm sunlit trade-wind cloud bank on left
                    in_cloud = (y in (12, 13) and 26 <= x <= 32) or (y == 11 and 27 <= x <= 30)
                    if in_cloud:
                        col = c("parchment", 7 if y == 11 or x <= 29 else 5)
                    else:
                        col = c("lagoon", 6 if y <= 14 else 7)
                elif y == 17:
                    # Distant deep-ocean horizon + tiny volcanic cove islet silhouette at x=35..38
                    col = c("teak", 2) if 35 <= x <= 37 else c("lagoon", 1)
                elif y == 16 and 36 <= x <= 37:
                    col = c("teak", 3)
                else:
                    # Sparkling turquoise sea (y=18..28) with sunlit lagoon gradient & whitecaps
                    sea_depth = y - 18
                    if (y == 19 and x in (26, 27, 28, 34, 35)) or (y == 23 and x in (29, 30, 31, 36, 37)):
                        col = c("parchment", 7) if x % 2 == 0 else c("lagoon", 7)
                    elif (x + y) in (38, 39) and 24 <= x <= 28:
                        col = c("lagoon", 7)  # diagonal glass pane glint
                    elif sea_depth <= 2:
                        col = c("lagoon", 3)
                    elif sea_depth <= 6:
                        col = c("lagoon", 4)
                    else:
                        col = c("lagoon", 5)
            cv.pset(x, y, col)

    # Dark Iron/Wood Galleon Window Mullions (2 vertical + 2 horizontal bars) & Brass Bosses
    for mx in (28, 35):
        cv.vline(mx, 10, 28, c("lagoon", 0))
    for my in (16, 22):
        cv.hline(24, 39, my, c("lagoon", 0))
    for mx in (28, 35):
        for my in (16, 22):
            cv.pset(mx, my, c("brass", 4))

    # Projecting 3/4 Carved Teak & Brass-Studded Stern Window Sill (x=20..43, y=29..32)
    cv.hline(20, 43, 29, c("mahogany", 0))
    cv.hline(21, 42, 30, c("teak", 7))
    for x in range(21, 43):
        cv.pset(x, 31, c("brass", 4) if x in (23, 31, 32, 40) else c("teak", 4))
    cv.hline(21, 42, 32, c("teak", 0))

    # --- 1E. Left Bay Trophy: Crossed Pirate Cutlasses on Shield Plaque (x=4..15, y=10..27) ---
    shield_rows = [
        ".055550.",
        "05444320",
        "04333220",
        "04333220",
        "04322210",
        ".032210.",
        "..0210..",
    ]
    shield_leg = {
        "0": c("mahogany", 0), "1": c("mahogany", 1), "2": c("mahogany", 2),
        "3": c("mahogany", 3), "4": c("mahogany", 4), "5": c("brass", 4),
    }
    cv.draw_glyph_map(6, 15, shield_rows, shield_leg)

    # Two curved steel cutlass blades crossing at (9..10, 18..19) + brass basket hilts at bottom
    for step in range(13):
        # Blade A: tip top-left (5, 11) -> hilt bottom-right (14, 23)
        ax = 5 + (step * 9) // 12
        ay = 11 + step - (1 if 3 <= step <= 8 else 0)
        cv.pset(ax, ay, c("iron", 7 if step < 9 else 5))
        cv.pset(ax, ay + 1, c("iron", 4 if step < 10 else 1))
        # Blade B: tip top-right (14, 11) -> hilt bottom-left (5, 23)
        bx = 14 - (step * 9) // 12
        by = 11 + step - (1 if 3 <= step <= 8 else 0)
        cv.pset(bx, by, c("iron", 6 if step < 9 else 5))
        cv.pset(bx, by + 1, c("iron", 3 if step < 10 else 1))
    # Swept brass basket-hilts & crimson leather grips at bottom-left (4..7, 22..26) & bottom-right (12..15, 22..26)
    for hx0, flip in ((4, False), (12, True)):
        hilt_rows = [
            ".0450" if not flip else "0540.",
            "04530" if not flip else "03540",
            "03R20" if not flip else "02R30",
            ".040." if not flip else ".040.",
        ]
        cv.draw_glyph_map(
            hx0, 22, hilt_rows,
            {"0": c("iron", 0), "2": c("brass", 2), "3": c("brass", 3), "4": c("brass", 4), "5": c("brass", 5), "R": c("crimson", 3)},
        )

    # --- 1F. Right Bay Fixture: Brass Gimbal Ship's Lamp (x=49..57, y=10..27) ---
    lamp_rows = [
        "...0330...",
        "..035420..",
        "..026720..",
        ".0307W030.",
        "0420570240",
        "0530450350",
        "0420340240",
        ".03454330.",
        "..024520..",
        "...0340...",
        "...0530...",
        "....00....",
    ]
    lamp_leg = {
        "0": c("brass", 0), "2": c("brass", 2), "3": c("brass", 3),
        "4": c("brass", 4), "5": c("brass", 5), "6": c("lagoon", 6),
        "7": c("brass", 7), "W": c("parchment", 7),
    }
    cv.draw_glyph_map(48, 12, lamp_rows, lamp_leg)

    # --- 1G. Continuous Chair-Rail, Mahogany Wainscoting & Scupper Baseboard (y=34..47) ---
    cv.hline_w(0, 63, 34, c("teak", 7))
    for x in range(64):
        cv.pset_w(x, 35, c("brass", 4) if x % 8 == 3 else c("teak", 3))
    cv.hline_w(0, 63, 36, c("mahogany", 0))
    cv.rect(0, 37, 63, 44, c("mahogany", 2))
    # Three recessed mitered mahogany dado panels matching the 3 cabin bays above
    for px0, px1 in ((4, 16), (21, 42), (47, 59)):
        cv.rect(px0, 38, px1, 43, c("mahogany", 0))
        cv.hline(px0 + 1, px1 - 1, 39, c("mahogany", 1))
        cv.vline(px0 + 1, 39, 42, c("mahogany", 1))
        cv.rect(px0 + 2, 40, px1 - 2, 42, c("mahogany", 4))
        cv.hline(px0 + 2, px1 - 2, 40, c("mahogany", 5))
        cv.pset(px0 + 2, 40, c("brass", 4))
        cv.pset(px1 - 2, 40, c("brass", 3))
    # Heavy tarred-teak cabin sole baseboard (y=45..47, 100% opaque & seamless)
    cv.hline_w(0, 63, 45, c("teak", 5))
    for x in range(64):
        cv.pset_w(x, 46, c("iron", 4) if x % 8 == 0 else c("teak", 2))
    cv.hline_w(0, 63, 47, c("teak", 0))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. pi-f18-in-captain-sea-chart-table.png (64x48, 4x3 — Captain's Chart Table)
#    Carved Mahogany Captain's Chart Table spread with:
#    - Parchment treasure map (island silhouettes + dotted sea route, ZERO letters!)
#    - Pirate dagger pinned upright into destination island on map
#    - Collapsible brass spyglass, brass maritime sextant & dripping tallow candle
# =============================================================================
def build_captain_sea_chart_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. Ground Contact Shadow & Rear Baluster Legs + Scroll Shelf (y=30..46) ---
    cv.hline(6, 58, 45, c("iron", 0))
    cv.hline(5, 59, 44, c("iron", 1))
    cv.hline(8, 56, 43, c("iron", 1))

    # Rear mahogany legs in 3/4 depth (x=13..15, x=48..50) + lower chart-scroll stretcher shelf
    for rlx in (13, 48):
        cv.rect(rlx, 35, rlx + 2, 42, c("mahogany", 1))
        cv.vline(rlx, 35, 42, c("mahogany", 0))
        cv.vline(rlx + 2, 35, 42, c("mahogany", 0))
    cv.rect(10, 38, 53, 41, c("mahogany", 2))
    cv.hline(10, 53, 38, c("mahogany", 5))
    cv.hline(10, 53, 41, c("mahogany", 0))

    # Three rolled parchment sea charts tied with crimson bands resting on lower shelf (y=36..39)
    for scx in (19, 29, 39):
        cv.rect(scx, 36, scx + 6, 38, c("parchment", 4))
        cv.hline(scx, scx + 6, 36, c("parchment", 5))
        cv.hline(scx, scx + 6, 38, c("parchment", 2))
        cv.pset(scx, 37, c("parchment", 1))
        cv.vline(scx + 3, 36, 38, c("crimson", 3))

    # --- 2B. Carved Mahogany Front Apron Drawers & Turned Galleon Legs (y=29..45) ---
    for y in range(29, 36):
        for x in range(8, 56):
            if y in (29, 35) or x in (8, 55):
                col = c("mahogany", 0)
            elif y == 30:
                col = c("mahogany", 1)  # deep shadow under bullnose tabletop lip
            else:
                col = c("mahogany", 3 if y <= 32 else 2)
            cv.pset(x, y, col)

    # Left & right chart drawers + central brass compass-star escutcheon plate
    for dx0, dx1 in ((12, 26), (37, 51)):
        cv.rect(dx0, 31, dx1, 34, c("mahogany", 1))
        cv.rect(dx0 + 1, 31, dx1 - 1, 33, c("mahogany", 4))
        cv.hline(dx0 + 1, dx1 - 1, 31, c("mahogany", 5))
        mid_x = (dx0 + dx1) // 2
        cv.hline(mid_x - 1, mid_x + 1, 32, c("brass", 5))
        cv.pset(mid_x, 33, c("brass", 2))
    # Central carved brass medallion (x=29..34, y=31..34)
    cv.rect(29, 31, 34, 34, c("brass", 2))
    cv.rect(30, 31, 33, 33, c("brass", 4))
    cv.pset(31, 32, c("brass", 6))
    cv.pset(32, 32, c("iron", 0))  # keyhole slot

    # Heavy turned front mahogany legs with brass knee mounts & claw feet (x=6..10 & x=53..57)
    for lx0 in (6, 53):
        for y in range(29, 45):
            inset = 1 if y in (36, 37, 42) else 0
            xa, xb = lx0 + inset, lx0 + 4 - inset
            for x in range(xa, xb + 1):
                if x in (xa, xb) or y == 44:
                    col = c("mahogany", 0)
                elif y in (30, 31):
                    col = c("brass", 5 if x == xa + 1 else 3)
                elif y == 43:
                    col = c("brass", 4 if x <= xa + 2 else 2)
                elif x == xa + 1:
                    col = c("mahogany", 6 if y < 38 else 5)
                else:
                    col = c("mahogany", 3 if x == xa + 2 else 2)
                cv.pset(x, y, col)

    # --- 2C. Generous 3/4 Polished Mahogany Tabletop & Brass Corner Brackets (x=3..60, y=9..28) ---
    for y in range(9, 29):
        inset = 2 if y == 9 else (1 if y in (10, 11) else 0)
        xa, xb = 3 + inset, 60 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y in (9, 28):
                col = c("mahogany", 0)
            elif y == 26:
                col = c("mahogany", 7)  # crisp sunlit front bullnose highlight
            elif y == 27:
                col = c("mahogany", 4)
            elif y == 10 or x in (xa + 1, xb - 1):
                # Raised ship-cabin fiddle rail lip keeping charts & instruments aboard
                col = c("mahogany", 6 if (y == 10 or x == xa + 1) else 5)
            elif y == 11 or x in (xa + 2, xb - 2):
                col = c("mahogany", 2)  # inner recessed groove inside fiddle rail
            else:
                g = hnoise(x // 4, y, 211)
                col = c("mahogany", 4 if g > 118 else 3)
            cv.pset(x, y, col)

    # Riveted brass L-corner brackets on all 4 tabletop corners
    for bx0, by0 in ((5, 10), (55, 10), (4, 24), (56, 24)):
        cv.rect(bx0, by0, bx0 + 3, by0 + 2, c("brass", 4))
        cv.pset(bx0, by0, c("brass", 6))
        cv.pset(bx0 + 3, by0 + 2, c("brass", 2))

    # --- 2D. Unrolled Parchment Treasure Map (x=14..45, y=11..25 — ZERO letters!) ---
    for y in range(11, 26):
        for x in range(14, 46):
            # Deckled/notched aged vellum silhouette + curled left/right scroll rolls
            if (x == 14 and y in (11, 25)) or (x == 45 and y in (11, 25)):
                continue
            if y in (11, 25) and x in (23, 35):
                cv.pset(x, y, c("mahogany", 2))  # vintage torn vellum notch
                continue
            if x in (14, 45) or y in (11, 25):
                col = c("parchment", 0 if y == 25 or x == 45 else 1)
            elif x in (15, 16):
                # Left curled scroll cylinder roll
                col = c("parchment", 6 if x == 15 else 2)
            elif x in (43, 44):
                # Right curled scroll cylinder roll
                col = c("parchment", 5 if x == 43 else 2)
            elif y in (12, 24) or x in (17, 42):
                col = c("parchment", 2)  # warm antique inked map border
            else:
                # Subtle rhumb-line sea chart vellum interior
                on_rhumb = (x + y == 36) or (x - y == 14) or (y == 18)
                col = c("parchment", 3 if on_rhumb else 4)
            cv.pset(x, y, col)

    # Island silhouettes on the parchment map (emerald jungle interiors + sandy/ink coastlines, ZERO letters!)
    # 1) Crescent West Atoll (x=19..24, y=19..23)
    for ix, iy, icol in (
        (20, 19, c("oak_cask", 2)), (21, 19, c("bottle_green", 3)), (22, 19, c("oak_cask", 2)),
        (19, 20, c("bottle_green", 3)), (20, 20, c("bottle_green", 4)), (21, 20, c("bottle_green", 3)), (23, 20, c("lagoon", 5)),
        (19, 21, c("oak_cask", 2)), (20, 21, c("bottle_green", 3)), (22, 21, c("lagoon", 5)), (23, 21, c("oak_cask", 3)),
        (20, 22, c("lagoon", 6)), (21, 22, c("oak_cask", 2)), (22, 22, c("bottle_green", 3)),
    ):
        cv.pset(ix, iy, icol)
    # 2) Central Reef Shoals & Star Rose Ornament (x=20..22, y=13..15 — pure star diamond, no letters)
    cv.pset(21, 13, c("brass", 2))
    cv.hline(20, 22, 14, c("brass", 3))
    cv.pset(21, 14, c("crimson", 3))
    cv.pset(21, 15, c("brass", 2))
    for rx_s, ry_s in ((27, 15), (28, 14), (29, 15)):
        cv.pset(rx_s, ry_s, c("lagoon", 5))
    # 3) Main Treasure Volcano Island on Upper-Right of Map (x=33..41, y=13..19)
    island_rows = [
        "..2342..",
        ".245432.",
        "23544532",
        "24433432",
        ".232.23.",
    ]
    cv.draw_glyph_map(
        33, 14, island_rows,
        {"2": c("oak_cask", 2), "3": c("bottle_green", 2), "4": c("bottle_green", 3), "5": c("bottle_green", 4)},
    )
    # Dotted Crimson Sailing Route winding from West Atoll to Main Treasure Island (no X or letters!)
    for dx_r, dy_r in ((24, 22), (26, 21), (28, 20), (30, 19), (32, 18), (34, 17), (36, 16)):
        cv.pset(dx_r, dy_r, c("crimson", 3))
    # Crimson wax seal stamped at lower-right corner of map (x=39..41, y=21..23)
    cv.rect(39, 21, 41, 23, c("crimson", 2))
    cv.pset(40, 22, c("crimson", 4))

    # --- 2E. Pirate Dagger Pinned Upright into the Destination Island (x=35..41, y=2..16) ---
    dagger_rows = [
        "..0R0..",
        "..050..",
        "..020..",
        "..030..",
        "..020..",
        "0456540",
        ".04340.",
        "..070..",
        "..060..",
        "..070..",
        "..050..",
        "..040..",
        "...0...",
    ]
    dagger_leg = {
        "0": c("iron", 0), "2": c("mahogany", 2), "3": c("mahogany", 4),
        "4": c("brass", 3), "5": c("brass", 5), "6": c("iron", 6),
        "7": c("iron", 7), "R": c("crimson", 3),
    }
    cv.draw_glyph_map(35, 3, dagger_rows, dagger_leg)
    # Cast shadow of upright dagger across the parchment island
    cv.hline(39, 41, 15, c("parchment", 1))

    # --- 2F. Brass Sextant (Upper-Right), Collapsible Spyglass (Lower-Right) & Dripping Candle (Left) ---
    # Brass Maritime Sextant (x=47..54, y=11..17)
    sextant_rows = [
        "...050..",
        "..04.40.",
        ".0405040",
        ".035.430",
        "05654560",
        ".034430.",
    ]
    cv.draw_glyph_map(
        47, 11, sextant_rows,
        {"0": c("brass", 0), "3": c("brass", 3), "4": c("brass", 4), "5": c("brass", 5), "6": c("brass", 6)},
    )
    # 3-Draw Collapsible Brass & Mahogany Spyglass + Turquoise Lens Glint (x=46..56, y=19..25)
    for step in range(10):
        sx = 46 + step
        sy = 23 - (step // 3)
        is_mahog = 3 <= step <= 5
        cv.pset(sx, sy - 1, c("mahogany", 0) if is_mahog else c("brass", 0))
        cv.pset(sx, sy, c("mahogany", 5) if is_mahog else c("brass", 5 if step < 8 else 6))
        cv.pset(sx, sy + 1, c("mahogany", 2) if is_mahog else c("brass", 3))
        cv.pset(sx, sy + 2, c("iron", 0))
    cv.pset(56, 20, c("lagoon", 7))
    cv.pset(56, 21, c("lagoon", 5))

    # Dripping Tallow Candle on Brass Saucer + Wax Drips Over Left Table Corner (x=6..13, y=4..22)
    candle_rows = [
        "...5...",
        "..474..",
        "..4W3..",
        "...0...",
        "..060..",
        "..0560.",
        "..0450.",
        ".05450.",
        "0B565B0",
        ".0BBB0.",
    ]
    cv.draw_glyph_map(
        6, 5, candle_rows,
        {
            "0": c("parchment", 0), "3": c("brass", 3), "4": c("brass", 4),
            "5": c("parchment", 5), "6": c("parchment", 6), "7": c("brass", 7),
            "W": c("parchment", 7), "B": c("brass", 4),
        },
    )
    # Cascading tallow wax drips trickling down onto the mahogany rail & corner (x=8..11, y=15..20)
    for wx, wy in ((8, 15), (8, 16), (10, 15), (10, 16), (10, 17), (7, 19), (7, 20)):
        cv.pset(wx, wy, c("parchment", 6 if wy % 2 == 1 else 4))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 3. pi-f18-in-rum-barrel-tavern-bar.png (80x48, 5x3 — Shipwreck Tavern Bar)
#    Shipwreck Tavern Teak-Plank & Ship-Wheel Bar Counter with:
#    - Salvaged hull-plank counter + embedded wooden Ship-Wheel front medallion
#    - Tapped horizontal oak rum keg with brass spigot & drip bucket (left)
#    - Green glass rum bottles & wicker demijohn, carved ivory skull mug & foaming pewter tankards
# =============================================================================
def build_rum_barrel_tavern_bar(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(80, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Ground Contact Shadow Beneath Bar Counter & Brass Footrail (y=43..46) ---
    cv.hline(4, 76, 46, c("iron", 0))
    cv.hline(3, 77, 45, c("iron", 1))
    cv.hline(5, 75, 44, c("iron", 1))

    # --- 3B. Shipwreck Hull-Timber Front Facade, Stanchions & Brass Footrail (x=4..75, y=26..44) ---
    for y in range(26, 44):
        for x in range(4, 76):
            in_stanchion = (4 <= x <= 8) or (26 <= x <= 28) or (51 <= x <= 53) or (71 <= x <= 75)
            if x in (4, 75) or y == 43:
                col = c("teak", 0)
            elif y == 26:
                col = c("teak", 0)  # deep shadow directly under overhanging bar bullnose
            elif y == 27:
                col = c("teak", 1)
            elif in_stanchion:
                # Heavy iron-bolted ship rib stanchions framing 3 front bays
                if x in (5, 26, 51, 71):
                    col = c("mahogany", 5)
                elif x in (8, 28, 53, 74):
                    col = c("mahogany", 1)
                elif y in (29, 35, 40):
                    col = c("iron", 5)
                else:
                    col = c("mahogany", 3)
            else:
                # Salvaged horizontal shipwreck hull planks inside the 3 bays
                plank_row = (y - 28) % 4
                if plank_row == 0:
                    col = c("teak", 1)
                elif plank_row == 1:
                    col = c("teak", 5 if (x + y) % 7 != 0 else 4)
                else:
                    col = c("teak", 3 if plank_row == 2 else 2)
            cv.pset(x, y, col)

    # Side bay forged iron hull-patch straps & brass porthole rivets (left bay x=9..25, right bay x=54..70)
    for bx0 in (11, 56):
        cv.rect(bx0, 31, bx0 + 11, 38, c("teak", 1))
        cv.rect(bx0 + 1, 32, bx0 + 10, 37, c("teak", 4))
        cv.hline(bx0 + 1, bx0 + 10, 32, c("teak", 5))
        for rx_p in (bx0 + 2, bx0 + 9):
            cv.pset(rx_p, 33, c("brass", 4))
            cv.pset(rx_p, 36, c("brass", 3))

    # Central Embedded Wooden Ship's Helm Wheel Medallion on Bar Front (cx=39.5, cy=35.0, r=7)
    wcx, wcy = 39.5, 35.0
    # 8 carved wooden spokes & outward turned handle pegs first
    for dx_s, dy_s in ((-8, 0), (8, 0), (0, -7), (0, 7), (-6, -5), (6, -5), (-6, 5), (6, 5)):
        cv.line(40, 35, int(40 + dx_s), int(35 + dy_s), c("oak_cask", 5))
        cv.pset(int(40 + dx_s), int(35 + dy_s), c("brass", 5))
    # Circular wooden helm wheel rim (r=5.2..6.6) & gleaming brass hub
    for y in range(28, 43):
        for x in range(31, 49):
            dist = math.hypot(x - wcx, (y - wcy) * 1.08)
            if 4.8 <= dist <= 6.5:
                if dist >= 6.0 or dist <= 5.1:
                    cv.pset(x, y, c("mahogany", 0))
                else:
                    cv.pset(x, y, c("teak", 6 if (x + y) < 75 else 4))
            elif dist <= 2.1:
                cv.pset(x, y, c("brass", 6 if (x <= 39 and y <= 34) else 4))

    # Gleaming Brass Tavern Footrail & Forged Brackets Along Bar Base (x=6..73, y=41..44)
    cv.hline(7, 72, 42, c("brass", 5))
    cv.hline(7, 72, 43, c("brass", 2))
    for fx in (9, 27, 52, 70):
        cv.rect(fx, 41, fx + 1, 44, c("iron", 3))
        cv.pset(fx, 42, c("brass", 6))

    # --- 3C. 3/4 Scrubbed Shipwreck Teak-Plank Bar Countertop (x=2..77, y=14..25) ---
    for y in range(14, 26):
        inset = 2 if y == 14 else (1 if y == 15 else 0)
        xa, xb = 2 + inset, 77 - inset
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 14:
                col = c("teak", 0)
            elif y == 24:
                col = c("teak", 7)  # bold sunlit front bar bullnose lip
            elif y == 25:
                col = c("mahogany", 4)
            elif y in (17, 20):
                col = c("teak", 2)  # caulked lengthwise counter-plank seams
            elif x in (xa + 1, xb - 1):
                col = c("brass", 4 if y < 23 else 5)  # brass end-cap bindings
            else:
                g = hnoise(x // 4, y, 313)
                # Darker spilled-grog ring stain under spigot & tankards
                in_spill = (24 <= x <= 29 and 18 <= y <= 22) or (60 <= x <= 65 and 20 <= y <= 22)
                if in_spill:
                    col = c("teak", 3)
                else:
                    col = c("teak", 6 if (y in (15, 18, 21) and g > 90) else 5)
            cv.pset(x, y, col)

    # --- 3D. Tapped Horizontal Oak Rum Keg on Cradle + Brass Spigot (x=6..28, y=4..22) ---
    # Dark notched wooden keg chock cradle resting on counter (x=8..22, y=18..22)
    cv.rect(8, 19, 22, 21, c("mahogany", 1))
    cv.rect(9, 19, 11, 22, c("mahogany", 3))
    cv.rect(19, 19, 21, 22, c("mahogany", 3))
    # Bulging horizontal coopered oak rum barrel (x=6..24, y=5..19)
    for y in range(5, 20):
        dy = y - 12.0
        bulge = int(round(1.6 - (dy * dy) / 26.0))
        xa, xb = 7 - max(0, bulge), 23 + max(0, bulge)
        for x in range(xa, xb + 1):
            is_hoop = x in (xa + 2, xa + 3, 15, xb - 3, xb - 2)
            if x in (xa, xb) or y in (5, 19):
                col = c("oak_cask", 0)
            elif x >= xb - 2 and 7 <= y <= 17:
                # Recessed circular front cask head facing the spigot
                col = c("oak_cask", 2 if x == xb - 2 else 4)
            elif is_hoop:
                col = c("iron", 5 if y <= 10 else (3 if y <= 15 else 1))
            elif y in (8, 12, 16):
                col = c("oak_cask", 2)  # horizontal barrel stave seams
            elif y <= 8:
                col = c("oak_cask", 6 if y == 6 else 5)
            elif y <= 14:
                col = c("oak_cask", 4)
            else:
                col = c("oak_cask", 2)
            cv.pset(x, y, col)
    # Red wax top bung stopper (x=14..15, y=4..5) + protruding brass tap spigot & rum drip (x=24..27, y=13..21)
    cv.rect(14, 4, 15, 5, c("crimson", 3))
    cv.hline(24, 27, 14, c("brass", 5))
    cv.pset(26, 13, c("brass", 6))  # T-handle of spigot
    cv.hline(25, 27, 13, c("brass", 4))
    cv.vline(27, 15, 16, c("brass", 3))
    cv.pset(27, 18, c("brass", 5))  # gleaming amber rum droplet mid-drip!
    # Tiny pewter drip cup catching rum under spigot (x=25..29, y=19..22)
    cv.rect(25, 19, 29, 22, c("iron", 0))
    cv.rect(26, 19, 28, 21, c("iron", 5))
    cv.pset(27, 19, c("brass", 3))

    # --- 3E. Green Glass Rum Bottles & Wicker Demijohn (x=31..44, y=5..21) ---
    # 1) Tall square-shouldered emerald pirate rum bottle (x=31..36, y=5..20, blank diamond label — zero letters!)
    bottle1_rows = [
        "..CC..",
        "..RR..",
        "..040.",
        "..050.",
        ".04530",
        "035641",
        "034P31",
        "02PP21",
        "034P31",
        "024321",
        "023210",
        ".0000.",
    ]
    cv.draw_glyph_map(
        31, 8, bottle1_rows,
        {
            "0": c("bottle_green", 0), "1": c("bottle_green", 1), "2": c("bottle_green", 2),
            "3": c("bottle_green", 3), "4": c("bottle_green", 4), "5": c("bottle_green", 5),
            "6": c("bottle_green", 6), "C": c("oak_cask", 5), "R": c("crimson", 3),
            "P": c("parchment", 4),
        },
    )
    # 2) Bulbous wicker-wrapped green glass Carib demijohn (x=37..44, y=9..21) + 3rd slender neck bottle (x=43..46)
    bottle3_rows = [
        ".CC.",
        ".040",
        "0350",
        "0240",
        "0230",
        "0120",
        "0000",
    ]
    cv.draw_glyph_map(
        43, 10, bottle3_rows,
        {
            "0": c("bottle_green", 0), "1": c("bottle_green", 1), "2": c("bottle_green", 2),
            "3": c("bottle_green", 3), "4": c("bottle_green", 4), "5": c("bottle_green", 5),
            "C": c("oak_cask", 5),
        },
    )
    demi_rows = [
        "...CC...",
        "..0450..",
        ".035630.",
        "03564310",
        "02453210",
        "0W3W3W20",
        "02W3W210",
        "0W2W2W10",
        ".02W210.",
        "..0000..",
    ]
    cv.draw_glyph_map(
        36, 11, demi_rows,
        {
            "0": c("bottle_green", 0), "1": c("parchment", 1), "2": c("parchment", 2),
            "3": c("bottle_green", 3), "4": c("bottle_green", 4), "5": c("bottle_green", 5),
            "6": c("bottle_green", 6), "C": c("oak_cask", 5), "W": c("parchment", 4),
        },
    )

    # --- 3F. Carved Ivory Skull Mug & Two Foaming Pewter Tankards (x=47..74, y=8..23) ---
    # Carved Ivory Skull Mug with Brass Rim & Crimson Spiced Rum Inside (x=47..56, y=11..22)
    skull_mug_rows = [
        ".0BBBBBB0.",
        "0B5RRRR4B0",
        "0565554300",
        "0600500405",
        "0600500304",
        "0554044305",
        ".05646400.",
        ".0606060..",
        "..04540...",
        "..00000...",
    ]
    cv.draw_glyph_map(
        47, 12, skull_mug_rows,
        {
            "0": c("parchment", 0), "3": c("parchment", 2), "4": c("parchment", 3),
            "5": c("parchment", 4), "6": c("parchment", 6), "B": c("brass", 4),
            "R": c("crimson", 3),
        },
    )

    # Two Heavy Foaming Pewter Tankards Overflowing with Frothy Ale/Grog (x=59..66 & x=67..74)
    tankard_rows = [
        "..6776..",
        ".67WW75.",
        "07W67W50",
        "056754200",
        "0B574B205",
        "046753205",
        "046543205",
        "0B564B200",
        "04564320.",
        "00000000.",
    ]
    tankard_leg = {
        "0": c("iron", 0), "2": c("iron", 2), "3": c("iron", 3),
        "4": c("iron", 4), "5": c("iron", 5), "6": c("parchment", 5),
        "7": c("iron", 7), "W": c("parchment", 7), "B": c("brass", 4),
    }
    cv.draw_glyph_map(58, 12, tankard_rows, tankard_leg)
    cv.draw_glyph_map(66, 10, tankard_rows, tankard_leg)
    # Trickle of frothy white foam spilling down front of foreground tankard
    cv.vline(61, 15, 17, c("parchment", 7))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. pi-f18-in-ship-wheel-chandelier-hang.png (48x48, 3x3 — "hang": true)
#    Hanging Tavern/Cabin Chandelier crafted from a horizontal spoked wooden
#    ship's helm wheel lit with 6 dripping tallow candles & forged iron chains.
#    (Suspended ceiling fixture -> ZERO ground contact shadow!)
# =============================================================================
def build_ship_wheel_chandelier_hang(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Ceiling Iron Canopy Rose, Swivel Shackle & Spreader Yoke (y=0..9) ---
    cv.hline(19, 28, 0, c("iron", 0))
    cv.hline(18, 29, 1, c("iron", 5))
    cv.hline(19, 28, 2, c("iron", 3))
    cv.hline(20, 27, 3, c("iron", 0))
    cv.pset(20, 1, c("brass", 5))
    cv.pset(27, 1, c("brass", 4))

    # Forged iron swivel ring, brass collar & horizontal chain-spreader bar (x=19..28, y=4..8)
    cv.rect(22, 4, 25, 7, c("iron", 1))
    cv.hline(22, 25, 5, c("brass", 5))
    cv.hline(19, 28, 7, c("iron", 4))
    cv.hline(19, 28, 8, c("iron", 0))
    cv.pset(19, 7, c("brass", 4))
    cv.pset(28, 7, c("brass", 4))

    # Central vertical twisted iron king-rod descending to brass helm hub (x=23..24, y=8..24)
    for y in range(8, 24):
        twist = (y % 3) == 0
        cv.pset(23, y, c("iron", 5 if twist else 2))
        cv.pset(24, y, c("iron", 1 if twist else 4))

    # 4 Uninterrupted Alternating-Link Forged Iron Suspension Chains to Wheel Rim
    # Outer chains sweep cleanly outside the back candles via spreader yoke;
    # Inner chains drop from (21,8)->(18,19) & (26,8)->(29,19).
    chain_spans = [
        (19, 7, 10, 12),
        (10, 12, 8, 20),
        (28, 7, 37, 12),
        (37, 12, 39, 20),
        (21, 8, 18, 19),
        (26, 8, 29, 19),
    ]
    for x0, y0, x1, y1 in chain_spans:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(1, steps + 1):
            t = s / float(max(1, steps))
            lx = int(round(x0 + (x1 - x0) * t))
            ly = int(round(y0 + (y1 - y0) * t))
            open_link = (s % 3) == 1
            cv.pset(lx, ly, c("iron", 5 if open_link else 2))
            side = -1 if x1 < 24 else 1
            cv.pset(lx + side, ly, c("iron", 0 if not open_link else 3))

    # --- 4B. Back Half of 3/4 Horizontal Spoked Wooden Ship's Helm Wheel ---
    wcx, wcy, wrx, wry = 23.5, 26.5, 14.8, 6.8

    # Outward Turned Wooden Ship-Wheel Handles (8 classic helm pegs around perimeter!)
    # Back-diagonal handles (NW, NE) & N handle drawn behind wheel rim:
    back_handles = [
        (12, 19, 9, 16),   # NW handle
        (35, 19, 38, 16),  # NE handle
        (23, 19, 23, 16),  # N handle
    ]
    for hx0, hy0, hx1, hy1 in back_handles:
        cv.line(hx0, hy0, hx1, hy1, c("teak", 5))
        cv.line(hx0, hy0 + 1, hx1, hy1 + 1, c("teak", 1))
        cv.pset(hx1, hy1, c("brass", 5))
        cv.pset(hx1, hy1 - 1, c("mahogany", 0))

    # 8 radial turned teak spokes radiating inside wheel from central brass hub to rim
    spoke_angles_deg = [0, 42, 90, 138, 180, 222, 270, 318]
    for ang in spoke_angles_deg:
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        for r_step in range(3, 15):
            r_frac = r_step / 14.5
            sx = int(round(wcx + ca * wrx * r_frac))
            sy = int(round(wcy + sa * wry * r_frac))
            is_ring_turn = r_step in (7, 11)
            cv.pset(sx, sy, c("brass", 4) if is_ring_turn else c("teak", 6 if sa >= 0 else 4))
            cv.pset(sx, sy + 1, c("mahogany", 0 if r_step == 14 else 1))

    # Back arc of wooden ship's wheel rim (y=18..26) with brass splice plates
    for y in range(18, 27):
        for x in range(7, 41):
            nx = (x - wcx) / wrx
            ny = (y - wcy) / wry
            d = math.hypot(nx, ny)
            if 0.77 <= d <= 1.06:
                if d <= 0.82 or d >= 1.01:
                    col = c("mahogany", 0)
                elif x in (18, 29):
                    col = c("brass", 4)
                else:
                    col = c("teak", 5 if d < 0.92 else 3)
                cv.pset(x, y, col)

    # Central Octagonal Brass Helm Hub & Riveted Cap (x=20..27, y=24..29)
    cv.rect(20, 24, 27, 29, c("mahogany", 0))
    cv.rect(21, 24, 26, 28, c("brass", 3))
    cv.rect(21, 24, 26, 26, c("brass", 5))
    cv.rect(22, 25, 25, 26, c("brass", 6))
    cv.pset(21, 27, c("brass", 2))
    cv.pset(26, 27, c("brass", 2))

    # --- 4C. Dripping Tallow Candle Builder + 2 Back Rim Candles ---
    def draw_wheel_candle(cx_c: int, saucer_y: int, tall: bool, drip_len: int) -> None:
        h_wax = 6 if tall else 5
        top_wax = saucer_y - h_wax
        # Crisp teardrop tallow flame (warm amber outer aura -> bright white-gold core)
        flame_rows = [
            "..3..",
            ".474.",
            ".5W5.",
            ".374.",
            "..0..",
        ]
        cv.draw_glyph_map(
            cx_c - 2, top_wax - 5, flame_rows,
            {
                "0": c("iron", 0), "3": c("brass", 3), "4": c("brass", 4),
                "5": c("brass", 5), "7": c("brass", 7), "W": c("parchment", 7),
            },
        )
        # Cream tallow wax cylinder with melted lip bead & warm shadow side
        for wy in range(top_wax, saucer_y):
            cv.pset(cx_c - 2, wy, c("parchment", 0))
            cv.pset(cx_c - 1, wy, c("parchment", 6 if wy == top_wax else 5))
            cv.pset(cx_c, wy, c("parchment", 4))
            cv.pset(cx_c + 1, wy, c("parchment", 2))
            cv.pset(cx_c + 2, wy, c("parchment", 0))
        # Forged iron candle saucer & brass socket rivet clamped onto the helm wheel
        cv.hline(cx_c - 3, cx_c + 3, saucer_y, c("iron", 5))
        cv.hline(cx_c - 2, cx_c + 2, saucer_y + 1, c("iron", 1))
        cv.pset(cx_c - 3, saucer_y, c("iron", 0))
        cv.pset(cx_c + 3, saucer_y, c("iron", 0))
        cv.pset(cx_c, saucer_y, c("brass", 5))
        # Hanging creamy tallow wax icicle drips below rim
        for dy_d in range(1, drip_len + 1):
            cv.pset(cx_c - 1, saucer_y + 1 + dy_d, c("parchment", 6 if dy_d <= 2 else 4))
            if dy_d <= drip_len - 1:
                cv.pset(cx_c + 1, saucer_y + 1 + dy_d, c("parchment", 4))

    # 2 Back-Arc Candles at cx=14 & cx=33 (cleanly inside outer chains at x=8..11 & x=36..39!)
    draw_wheel_candle(14, 19, tall=False, drip_len=1)
    draw_wheel_candle(33, 19, tall=False, drip_len=1)

    # --- 4D. Thick 3/4 Front Ship's Wheel Rim, Fore Handles, Anchor Finial & 4 Fore/Side Candles ---
    for y in range(26, 36):
        for x in range(7, 41):
            nx = (x - wcx) / wrx
            ny_top = (y - wcy) / wry
            ny_bot = (y - (wcy + 2.2)) / wry
            d_top = math.hypot(nx, ny_top)
            d_bot = math.hypot(nx, ny_bot)
            if 0.77 <= d_top <= 1.06 and y <= 34:
                if d_top <= 0.82 or d_top >= 1.01:
                    col = c("mahogany", 0)
                elif x in (12, 23, 24, 35):
                    col = c("brass", 5)  # brass rim reinforcement bands
                else:
                    col = c("teak", 7 if d_top < 0.90 else 5)
                cv.pset(x, y, col)
            elif 0.80 <= d_bot <= 1.04 and y >= 28:
                cv.pset(x, y, c("mahogany", 0 if d_bot >= 0.99 else 2))

    # 5 Prominent Outward Turned Helm Handles Around Front & Sides (W, E, SW, SE, S)!
    # Leftmost (W: x=2..8, y=26..28) & Rightmost (E: x=39..45, y=26..28) horizontal handles:
    for hx in range(2, 9):
        cv.pset(hx, 25, c("mahogany", 0))
        cv.pset(hx, 26, c("brass", 5) if hx in (2, 3) else c("teak", 6))
        cv.pset(hx, 27, c("brass", 3) if hx in (2, 3) else c("teak", 3))
        cv.pset(hx, 28, c("mahogany", 0))
    for hx in range(39, 46):
        cv.pset(hx, 25, c("mahogany", 0))
        cv.pset(hx, 26, c("brass", 5) if hx in (44, 45) else c("teak", 6))
        cv.pset(hx, 27, c("brass", 3) if hx in (44, 45) else c("teak", 3))
        cv.pset(hx, 28, c("mahogany", 0))

    # SW (x=9..12, y=33..37), SE (x=35..38, y=33..37), and S (x=23..24, y=34..37) turned handles:
    for step in range(4):
        # SW handle
        sx_l, sy_l = 12 - step, 33 + step
        cv.pset(sx_l - 1, sy_l, c("mahogany", 0))
        cv.pset(sx_l, sy_l, c("brass", 5) if step == 3 else c("teak", 6))
        cv.pset(sx_l + 1, sy_l, c("mahogany", 0 if step == 3 else 2))
        # SE handle
        sx_r, sy_r = 35 + step, 33 + step
        cv.pset(sx_r - 1, sy_r, c("mahogany", 0 if step == 3 else 2))
        cv.pset(sx_r, sy_r, c("brass", 5) if step == 3 else c("teak", 6))
        cv.pset(sx_r + 1, sy_r, c("mahogany", 0))
    cv.rect(23, 34, 24, 36, c("teak", 6))

    # Symmetric Dangling Brass & Iron Ship-Anchor Finial Below Wheel Center (x=19..28, y=37..45)
    anchor_rows = [
        "....040...",
        "...04540..",
        ".04566540.",
        "....040...",
        "050.050.04",
        "0540454030",
        ".04565430.",
        "..035530..",
        "....00....",
    ]
    cv.draw_glyph_map(
        19, 37, anchor_rows,
        {"0": c("iron", 0), "3": c("brass", 3), "4": c("brass", 4), "5": c("brass", 5), "6": c("brass", 6)},
    )

    # 2 Mid-Side Candles (cx=8, 39, y_saucer=25) & 2 Foreground Candles (cx=15, 32, y_saucer=32)
    draw_wheel_candle(8, 25, tall=False, drip_len=3)
    draw_wheel_candle(39, 25, tall=False, drip_len=3)
    draw_wheel_candle(15, 32, tall=True, drip_len=4)
    draw_wheel_candle(32, 32, tall=True, drip_len=4)

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. pi-f18-in-pirate-gambling-barrel-table.png (48x48, 3x3 — Gambling Barrel)
#    Round Iron-Bound Ship-Hatch Table set atop a Giant Coopered Oak Barrel with:
#    - Two flanking rum-keg pirate stools (left x=1..10, right x=37..46)
#    - Leather/bone dice cup & 3 tumbled ivory bone dice (pips, ZERO text!)
#    - Glittering gold doubloon coin stacks + crimson pouch & flintlock pistol
# =============================================================================
def build_pirate_gambling_barrel_table(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 5A. Ground Contact Shadows Beneath Giant Barrel & Twin Keg Stools (y=38..46) ---
    cv.hline(2, 10, 39, c("iron", 0))
    cv.hline(3, 9, 40, c("iron", 1))
    cv.hline(37, 45, 39, c("iron", 0))
    cv.hline(38, 44, 40, c("iron", 1))
    cv.hline(14, 33, 45, c("iron", 0))
    cv.hline(13, 34, 44, c("iron", 1))

    # --- 5B. Two Flanking Coopered Keg Stools (Left sx0=1, Right sx0=37, y=23..39) ---
    for sx0 in (1, 37):
        for y in range(23, 39):
            bulge = 0 if 28 <= y <= 34 else (1 if y in (26, 27, 35, 36) else 2)
            xa, xb = sx0 + bulge, sx0 + 9 - bulge
            for x in range(xa, xb + 1):
                dx = x - xa
                w_row = xb - xa
                if x in (xa, xb) or y in (23, 38):
                    col = c("oak_cask", 0)
                elif 24 <= y <= 26:
                    # 3/4 Elliptical Crimson-Leather Padded Keg Seat + Brass Tack Trim!
                    if y == 26:
                        col = c("brass", 5) if dx % 2 == 1 else c("teak", 4)
                    else:
                        col = c("crimson", 4 if (y == 24 and dx <= w_row // 2) else 2)
                elif y in (28, 35):
                    # Riveted iron keg hoops
                    col = c("iron", 5 if dx <= 2 else (3 if dx <= w_row - 2 else 1))
                elif dx in (3, 6):
                    col = c("oak_cask", 1)  # vertical stave groove
                elif dx <= 2:
                    col = c("oak_cask", 5)
                elif dx <= w_row - 2:
                    col = c("oak_cask", 3)
                else:
                    col = c("oak_cask", 2)
                cv.pset(x, y, col)

    # --- 5C. Central Giant Oak Hogshead Barrel Pedestal (x=13..34, y=24..44) ---
    for y in range(24, 45):
        dy = (y - 34.0) / 10.0
        bulge = int(round(2.2 * (1.0 - dy * dy)))
        xa, xb = 15 - bulge, 32 + bulge
        for x in range(xa, xb + 1):
            dx = x - xa
            w_row = xb - xa
            if x in (xa, xb) or y == 44:
                col = c("oak_cask", 0)
            elif y <= 26:
                # Deep cast shadow directly beneath overhanging round hatch tabletop
                col = c("oak_cask", 1 if y == 26 else 0)
            elif y in (29, 30, 38, 39):
                # Heavy double-riveted wrought-iron barrel hoops
                is_rivet = (y in (29, 38)) and (x in (xa + 3, 21, 26, xb - 3))
                if is_rivet:
                    col = c("brass", 4) if x <= 23 else c("iron", 6)
                elif dx <= 3:
                    col = c("iron", 5)
                elif dx <= w_row - 4:
                    col = c("iron", 3 if y in (29, 38) else 2)
                else:
                    col = c("iron", 1)
            elif x in (17, 21, 26, 30):
                col = c("oak_cask", 1)  # coopered vertical oak stave joints
            elif dx <= 3:
                col = c("oak_cask", 5)
            elif dx <= w_row // 2 + 1:
                col = c("oak_cask", 4)
            elif dx <= w_row - 4:
                col = c("oak_cask", 3)
            else:
                col = c("oak_cask", 2)
            cv.pset(x, y, col)
    # Brass-rimmed bung plug & rope lashing accent on front belly of giant barrel
    cv.rect(22, 32, 25, 35, c("oak_cask", 1))
    cv.rect(23, 33, 24, 34, c("teak", 6))
    cv.pset(23, 33, c("brass", 4))

    # --- 5D. Round Iron-Collared Ship-Hatch Tabletop (cx=23.5, cy=15.5, rx=15.5, ry=8.8) ---
    tcx, tcy, trx, try_ = 23.5, 15.5, 15.5, 8.8
    for y in range(6, 27):
        for x in range(7, 41):
            nx = (x - tcx) / trx
            ny_top = (y - tcy) / try_
            ny_rim = (y - (tcy + 2.0)) / try_
            d_top = math.hypot(nx, ny_top)
            d_rim = math.hypot(nx, ny_rim)
            if d_top <= 1.02:
                if d_top >= 0.94:
                    col = c("iron", 0)
                elif d_top >= 0.83:
                    # Heavy riveted iron cargo-hatch perimeter band
                    if (x + y) % 5 == 0 and y < 22:
                        col = c("brass", 4)
                    else:
                        col = c("iron", 6 if (x < 24 and y < 16) else (4 if y < 21 else 5))
                elif 11 <= y <= 18 and 16 <= x <= 26 and (abs(x - 21) + abs(y - 14) <= 7):
                    # Worn dark-emerald sea-cloth / baize dice patch in center-left of hatch!
                    col = c("bottle_green", 1 if (x + y) % 4 == 0 else 2)
                elif y in (11, 15, 19):
                    col = c("teak", 1)  # caulked ship-hatch plank seams
                elif x in (14, 33) and 9 <= y <= 21:
                    col = c("iron", 3)  # recessed hatch batten straps
                else:
                    g = hnoise(x // 3, y, 509)
                    col = c("teak", 5 if g > 105 else 4)
                cv.pset(x, y, col)
            elif d_rim <= 1.02 and y >= 16:
                # 2px 3/4 vertical iron-and-teak front hatch edge bevel
                cv.pset(x, y, c("iron", 0 if d_rim >= 0.94 else 2))

    # Forged iron cargo-hatch lifting rings hanging on left (x=7..8, y=15..18) & right (x=39..40, y=15..18)
    for rx_l in (7, 39):
        cv.rect(rx_l, 15, rx_l + 1, 18, c("iron", 0))
        cv.vline(rx_l + (0 if rx_l < 24 else 1), 16, 17, c("brass", 4))

    # --- 5E. Gambling Props on Hatch Table: Dice Cup, Bone Dice, Gold Doubloons & Flintlock ---
    # 1) Turned Bone & Leather Dice Shaker Cup (x=11..16, y=7..14) + 3 Crisp Ivory Bone Dice
    cup_rows = [
        ".0BB0.",
        "0B11B0",
        "065420",
        "0B54B0",
        "054320",
        ".0320.",
    ]
    cv.draw_glyph_map(
        11, 7, cup_rows,
        {
            "0": c("mahogany", 0), "1": c("mahogany", 1), "2": c("oak_cask", 2),
            "3": c("oak_cask", 4), "4": c("parchment", 3), "5": c("parchment", 4),
            "6": c("parchment", 6), "B": c("brass", 4),
        },
    )
    # Three 3x3 ivory bone dice tumbled across the emerald baize patch (pips only, ZERO letters!)
    for dcx, dcy, pip_mode in ((17, 12, 1), (21, 11, 2), (19, 15, 3)):
        cv.rect(dcx - 1, dcy, dcx + 3, dcy + 3, c("iron", 0))
        cv.rect(dcx, dcy, dcx + 2, dcy + 2, c("parchment", 6))
        cv.hline(dcx, dcx + 2, dcy + 2, c("parchment", 3))
        cv.pset(dcx + 2, dcy + 1, c("parchment", 4))
        if pip_mode == 1:
            cv.pset(dcx + 1, dcy + 1, c("crimson", 3))  # red bullseye ace pip
        elif pip_mode == 2:
            cv.pset(dcx, dcy, c("iron", 0))
            cv.pset(dcx + 2, dcy + 1, c("iron", 0))
        else:
            cv.pset(dcx, dcy, c("iron", 0))
            cv.pset(dcx + 1, dcy + 1, c("iron", 0))
            cv.pset(dcx + 2, dcy + 1, c("iron", 0))

    # 2) Crimson Velvet Coin Pouch (x=25..29, y=7..11) & Outlined Gold Doubloon Towers (x=26..36, y=9..17)
    pouch_rows = [
        ".0B0.",
        "04320",
        "04310",
        ".020.",
    ]
    cv.draw_glyph_map(
        24, 7, pouch_rows,
        {
            "0": c("crimson", 0), "1": c("crimson", 1), "2": c("crimson", 2),
            "3": c("crimson", 3), "4": c("crimson", 4), "B": c("brass", 5),
        },
    )
    # Outlined stacks of gleaming Spanish gold doubloons so every stack reads crisply at 1x!
    for stack_x, stack_y, height_c in ((29, 15, 6), (33, 16, 4), (26, 15, 3)):
        cv.rect(stack_x - 1, stack_y - height_c, stack_x + 3, stack_y + 1, c("brass", 0))
        for k in range(height_c):
            cy_coin = stack_y - k
            top_coin = k == height_c - 1
            cv.pset(stack_x, cy_coin, c("brass", 7 if top_coin else 5))
            cv.pset(stack_x + 1, cy_coin, c("brass", 6 if top_coin else (4 if k % 2 == 0 else 3)))
            cv.pset(stack_x + 2, cy_coin, c("brass", 4 if top_coin else 2))
    # Loose gleaming doubloons scattered beside the stacks
    for lx_c, ly_c in ((27, 17), (32, 17)):
        cv.pset(lx_c, ly_c, c("brass", 6))
        cv.pset(lx_c + 1, ly_c, c("brass", 3))

    # 3) High-Contrast Pirate Flintlock Pistol Slammed Across Foreground of Hatch Table (x=14..33, y=18..23)
    pistol_rows = [
        "..........070......",
        ".0B7676765B630.....",
        "0B545454003BB210...",
        ".0000000..0012B50..",
        "............012BB0.",
        ".............0000..",
    ]
    cv.draw_glyph_map(
        14, 18, pistol_rows,
        {
            "0": c("iron", 0), "1": c("mahogany", 1), "2": c("mahogany", 2),
            "3": c("mahogany", 4), "4": c("iron", 4), "5": c("iron", 5),
            "6": c("iron", 6), "7": c("iron", 7), "B": c("brass", 5),
        },
    )

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# CLI Entry Point — Stage in TemporaryDirectory, Verify, Copy 1x PNGs & Previews
# =============================================================================
BUILDERS = [
    ("pi-f18-in-wall-galleon-cabin.png", build_wall_galleon_cabin, True),
    ("pi-f18-in-captain-sea-chart-table.png", build_captain_sea_chart_table, False),
    ("pi-f18-in-rum-barrel-tavern-bar.png", build_rum_barrel_tavern_bar, False),
    ("pi-f18-in-ship-wheel-chandelier-hang.png", build_ship_wheel_chandelier_hang, False),
    ("pi-f18-in-pirate-gambling-barrel-table.png", build_pirate_gambling_barrel_table, False),
]


def verify_png_against_palette(
    png_path: Path,
    allowed_rgb: set[tuple[int, int, int]],
    require_opaque: bool = False,
) -> dict[str, int]:
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        pxs = (
            list(rgba.get_flattened_data())
            if hasattr(rgba, "get_flattened_data")
            else list(rgba.getdata())
        )
    pv = 0
    av = 0
    pure_black = 0
    transparent = 0
    for r, g, b, a in pxs:
        if a == 0:
            transparent += 1
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in allowed_rgb:
            pv += 1
    if pv != 0 or av != 0 or pure_black != 0:
        raise AssertionError(
            f"{png_path.name}: pv={pv}, av={av}, pure_black={pure_black}"
        )
    if require_opaque and transparent != 0:
        raise AssertionError(
            f"{png_path.name}: expected 100% opaque wall, found {transparent} transparent px"
        )
    return {
        "w": w,
        "h": h,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
        "transparent": transparent,
    }


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
    default_pieces = repo_root / "tiledata" / "pirate-isles" / "ogv2-f180" / "pieces"

    ap = argparse.ArgumentParser(
        description="Generate F76 Pirate-Isles Seamless Indoor Wall & Captain's Cabin / Tavern Interiors A (5 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to pirate-isles.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_pirate_ramps(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f76_pirate_") as tmp:
        stage_dir = Path(tmp)
        for filename, builder_fn, req_opaque in BUILDERS:
            canvas = builder_fn(ramps, allowed_rgb)
            staged_png = stage_dir / filename
            canvas.save(staged_png, also_x4=(args.preview_dir is not None), require_opaque=req_opaque)
            stats = verify_png_against_palette(staged_png, allowed_rgb, require_opaque=req_opaque)
            dest_png = args.out_dir / filename
            shutil.copy2(staged_png, dest_png)
            if args.preview_dir is not None:
                staged_x4 = stage_dir / (staged_png.stem + "-x4.png")
                shutil.copy2(staged_x4, args.preview_dir / staged_x4.name)
                if req_opaque:
                    with Image.open(staged_png) as im1:
                        tiled = Image.new("RGBA", (im1.width * 2, im1.height))
                        tiled.paste(im1, (0, 0))
                        tiled.paste(im1, (im1.width, 0))
                        tiled_x4 = tiled.resize(
                            (tiled.width * 4, tiled.height * 4),
                            resample=Image.Resampling.NEAREST,
                        )
                        tiled_x4.save(args.preview_dir / (staged_png.stem + "-seamless-x4.png"))
            print(
                f"OK {filename}: {stats['w']}x{stats['h']} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"transparent={stats['transparent']}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
