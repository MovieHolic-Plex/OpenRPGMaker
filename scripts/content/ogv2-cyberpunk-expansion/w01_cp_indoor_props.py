#!/usr/bin/env python3
"""Generate 6 Cyberpunk Neon City (`cyberpunk_city`) indoor expansion pixel-art sprites
using the `object-gen-v2` Pure 1-Pass discipline.

Locked palette: `tiledata/cyberpunk-city/cyberpunk-fable-night.json`
Outputs (`tiledata/cyberpunk-city/ogv2-indoor-expansion/pieces/`):
  1. cp-ogv2-in-neon-rain-window.png  (32x32)
  2. cp-ogv2-in-synth-vending-mini.png (32x48)
  3. cp-ogv2-in-holo-city-table.png   (48x32)
  4. cp-ogv2-in-drone-repair-bench.png (48x32)
  5. cp-ogv2-in-cyber-koi-tank.png    (48x48)
  6. cp-ogv2-in-ramen-noren-shelf.png (32x32)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "tiledata" / "cyberpunk-city" / "cyberpunk-fable-night.json"
OUT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "ogv2-indoor-expansion" / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

RAMP_ALIASES: dict[str, str] = {
    "kuro": "ink",
    "steel": "vsteel",
    "glass": "vglass",
    "pink": "magenta",
}


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    for alias, target in RAMP_ALIASES.items():
        if alias not in out:
            out[alias] = out[target]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)


def R(ramp: str, idx: int) -> RGBA:
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


OUTLINE = R("ink", 0)      # #0e0a1c crisp dark-indigo outline (no pure black)
OUTLINE_MID = R("ink", 1)  # #191330 inner dark line
SHADOW = R("tarmac", 0)    # #0c0f17 grounded base shadow


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = R(ramp, idx)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)


def draw_box_3d(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    top_idx: int = 4,
    hi_idx: int = 5,
    front_idx: int = 2,
    sh_idx: int = 1,
    out_col: RGBA = OUTLINE,
    chamfer: bool = True,
) -> None:
    """Draw a crisp 3/4 top-down rectangular volume with visible top plane + front elevation."""
    total_h = top_h + front_h
    x1 = x0 + w - 1
    y_split = y0 + top_h
    y1 = y0 + total_h - 1

    cv.fill_rect(x0, y0, w, total_h, out_col)
    if chamfer and w >= 8:
        cv.set(x0, y0, TRANSPARENT)
        cv.set(x1, y0, TRANSPARENT)
        cv.set(x0 + 1, y0, out_col)
        cv.set(x1 - 1, y0, out_col)
        cv.set(x0, y0 + 1, out_col)
        cv.set(x1, y0 + 1, out_col)

    cv.fill_rect(x0 + 1, y0 + 1, w - 2, max(1, top_h - 1), R(ramp, top_idx))
    cv.hline(x0 + 2 if chamfer else x0 + 1, x1 - (2 if chamfer else 1), y0 + 1, R(ramp, hi_idx))
    if top_h >= 4:
        cv.hline(x0 + 1, x1 - 1, y_split - 1, R(ramp, hi_idx))

    if front_h > 0:
        cv.hline(x0 + 1, x1 - 1, y_split, R(ramp, sh_idx))
        if front_h >= 2:
            cv.fill_rect(x0 + 1, y_split + 1, w - 2, max(1, front_h - 2), R(ramp, front_idx))
        if front_h >= 3:
            cv.hline(x0 + 1, x1 - 1, y1 - 1, R(ramp, sh_idx))
            cv.vline(x0 + 1, y_split + 1, y1 - 1, R(ramp, min(len(RAMPS[ramp]) - 1, front_idx + 1)))
            cv.vline(x1 - 1, y_split + 1, y1 - 1, R(ramp, sh_idx))


def draw_panel_inset(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    fill_c: RGBA,
    top_shadow: RGBA,
    bot_hi: RGBA,
) -> None:
    cv.fill_rect(x0, y0, w, h, fill_c)
    cv.hline(x0, x0 + w - 1, y0, top_shadow)
    cv.vline(x0, y0, y0 + h - 1, top_shadow)
    if h >= 3:
        cv.hline(x0 + 1, x0 + w - 1, y0 + h - 1, bot_hi)


# ===========================================================================
# 1. cp-ogv2-in-neon-rain-window.png (32x32)
# ===========================================================================
def gen_neon_rain_window() -> Image.Image:
    """Rectangular dark metallic-framed cyberpunk wall window looking onto a rainy neon skyline."""
    cv = Canvas(32, 32)

    # Outer dark gunmetal frame with 1px transparent perimeter margin (30x30 at x=1..30, y=1..30)
    # Top 3/4 lintel cap (y=1..4)
    draw_box_3d(cv, 1, 1, 30, 3, 22, "vsteel", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)

    # Corner structural bolts on upper frame
    cv.p(3, 2, "vsteel", 6)
    cv.p(28, 2, "vsteel", 6)
    cv.p(2, 6, "vsteel", 4)
    cv.p(29, 6, "vsteel", 4)
    cv.p(2, 22, "vsteel", 4)
    cv.p(29, 22, "vsteel", 4)

    # Inner dark bezel around glass pane (x=3..28, y=4..24)
    cv.stroke_rect(3, 4, 26, 21, OUTLINE)

    # Nocturnal rainy sky gradient inside glass aperture (x=4..27, y=5..23)
    for y in range(5, 24):
        if y <= 8:
            c = R("navy", 0)
        elif y <= 12:
            c = R("skyhaze", 0)
        elif y <= 16:
            c = R("skyhaze", 1)
        elif y <= 20:
            c = R("pinkwash", 1)
        else:
            c = R("pinkwash", 2)
        cv.hline(4, 27, y, c)

    # Distant atmospheric cyan & magenta city glow clouds behind skyline
    cv.fill_rect(4, 15, 11, 8, R("cyanwash", 1))
    cv.fill_rect(5, 18, 9, 5, R("cyanwash", 2))
    cv.fill_rect(16, 16, 12, 7, R("pinkwash", 2))
    cv.fill_rect(18, 19, 9, 4, R("magenta", 1))

    # --- Distant Nocturnal Skyline Tower Silhouettes ---
    # Tower 1 (far left cyan-lit spire, x=5..8, y=10..23)
    cv.fill_rect(5, 10, 4, 14, R("vkawara", 0))
    cv.vline(6, 8, 10, R("vkawara", 1))
    cv.p(6, 7, "cyan", 5)  # spire beacon
    cv.vline(8, 11, 22, R("cyan", 4))  # vertical neon edge strip
    for wy in (12, 15, 18, 21):
        cv.p(6, wy, "cyan", 6)
        cv.p(7, wy + 1, "cyanwash", 4)

    # Tower 2 (center-left megacorp monolith with magenta neon crown, x=10..15, y=7..23)
    cv.fill_rect(10, 8, 6, 16, R("ink", 1))
    cv.hline(11, 14, 7, R("vkawara", 1))
    # Glowing magenta rooftop billboard band
    cv.hline(10, 15, 9, R("magenta", 5))
    cv.hline(11, 14, 10, R("magenta", 6))
    cv.p(12, 9, "magenta", 7)
    # Lit office window grid
    for wy in (13, 15, 17, 19, 21):
        cv.p(11, wy, "amber", 5 if wy % 4 == 1 else 3)
        cv.p(13, wy, "magenta", 4 if wy < 17 else 3)
        cv.p(14, wy, "cyan", 4)

    # Tower 3 (background mid-right tower, x=17..20, y=12..23)
    cv.fill_rect(17, 12, 4, 12, R("wetslate", 1))
    cv.hline(17, 20, 13, R("holoblue", 5))
    for wy in (15, 18, 20):
        cv.p(18, wy, "holoblue", 6)
        cv.p(19, wy + 1, "amber", 4)

    # Tower 4 (tall right cyber-arcology with cyan billboard & warning beacon, x=21..26, y=8..23)
    cv.fill_rect(21, 9, 6, 15, R("ink", 1))
    cv.hline(22, 25, 8, R("vsteel", 2))
    cv.p(24, 6, "vsteel", 2)
    cv.p(24, 7, "vsteel", 2)
    cv.p(24, 6, "lantern", 5)  # red aviation beacon
    # Vertical cyan holo-sign on tower facade
    cv.fill_rect(22, 11, 3, 5, R("cyan", 2))
    cv.vline(23, 11, 15, R("cyan", 6))
    cv.p(22, 12, "cyan", 5)
    cv.p(24, 14, "magenta", 5)
    for wy in (17, 19, 21, 22):
        cv.p(22, wy, "cyan", 5)
        cv.p(25, wy, "magenta", 5 if wy in (17, 21) else 3)

    # Crisp 3px diagonal rain streaks & glistening wet droplets across the glass pane
    rain_streaks = [
        (5, 5, "vglass", 5),
        (11, 5, "cyan", 5),
        (18, 5, "pinkwash", 6),
        (25, 7, "vglass", 5),
        (6, 15, "cyan", 6),
        (12, 15, "pinkwash", 6),
        (19, 15, "vglass", 6),
        (24, 16, "cyan", 5),
    ]
    for rx, ry, rmp, ridx in rain_streaks:
        for step in range(3):
            nx, ny = rx + step, ry + step * 2
            if 4 <= nx <= 27 and 5 <= ny <= 22:
                cv.p(nx, ny, rmp, max(3, ridx - step))

    # Sleek interior dark-steel transom bar (y=13) & slim off-center vertical mullion (x=16)
    cv.vline(16, 5, 23, OUTLINE)
    cv.vline(17, 5, 23, R("vsteel", 2))
    cv.hline(4, 27, 13, OUTLINE)
    cv.hline(4, 27, 14, R("vsteel", 2))
    # Wet neon droplets clinging to transom bar
    for dx, col in ((6, R("cyan", 6)), (11, R("magenta", 5)), (20, R("holoblue", 6)), (24, R("cyan", 5))):
        cv.set(dx, 13, col)

    # Bottom glass condensation glow line (y=23)
    cv.hline(4, 15, 23, R("cyan", 4))
    cv.hline(18, 27, 23, R("magenta", 4))

    # --- Protruding 3/4 Interior Windowsill (y=24..30) ---
    # Visible 3/4 top sill plane (y=24..27) + front lip (y=28..29) + bottom outline (y=30)
    cv.fill_rect(1, 24, 30, 7, OUTLINE)
    cv.fill_rect(2, 25, 28, 3, R("vsteel", 3))
    cv.hline(2, 29, 25, R("vsteel", 4))
    # Reflected cyan & magenta neon light pools across wet/brushed inner windowsill!
    cv.hline(4, 14, 25, R("cyanwash", 5))
    cv.hline(5, 13, 26, R("cyan", 4))
    cv.hline(7, 10, 26, R("cyan", 6))
    cv.hline(17, 27, 25, R("pinkwash", 5))
    cv.hline(18, 26, 26, R("magenta", 4))
    cv.hline(20, 23, 26, R("magenta", 6))
    # Sill front edge highlight & dark underside lip
    cv.hline(2, 29, 27, R("vsteel", 5))
    cv.hline(6, 12, 27, R("cyanwash", 6))
    cv.hline(19, 25, 27, R("pinkwash", 6))
    cv.hline(2, 29, 28, R("vsteel", 2))
    cv.hline(2, 29, 29, R("vsteel", 1))
    # Chamfer bottom outer corners of sill mount
    cv.set(1, 30, TRANSPARENT)
    cv.set(30, 30, TRANSPARENT)
    cv.set(2, 30, OUTLINE)
    cv.set(29, 30, OUTLINE)

    return cv.im


# ===========================================================================
# 2. cp-ogv2-in-synth-vending-mini.png (32x48)
# ===========================================================================
def gen_synth_vending_mini() -> Image.Image:
    """Tall narrow glowing cyber-vending & ramen-ticket kiosk (32x48)."""
    cv = Canvas(32, 48)

    # Grounded 2px ambient base shadow (y=45..46)
    cv.hline(4, 27, 45, SHADOW)
    cv.hline(5, 26, 46, OUTLINE)

    # Main 3/4 tall narrow cabinet body (x=4..27 -> 24px wide, y=2..45)
    # Visible 3/4 top roof plane: y=2..8 (7px deep), front elevation: y=9..44
    draw_box_3d(cv, 4, 2, 24, 7, 36, "vsteel", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)

    # Roof exhaust louver module & power conduit stub on 3/4 top surface
    cv.fill_rect(7, 4, 10, 3, R("vsteel", 1))
    cv.hline(8, 15, 4, R("vsteel", 4))
    cv.hline(8, 15, 6, R("ink", 1))
    cv.fill_rect(19, 4, 5, 3, R("crimson", 2))
    cv.hline(20, 22, 4, R("magenta", 4))

    # --- Top Neon Sign Strip (x=6..25, y=10..14) ---
    cv.fill_rect(6, 10, 20, 5, OUTLINE)
    # Left magenta synth-drink neon sign + Right cyan/amber ramen sign
    cv.fill_rect(7, 11, 10, 3, R("magenta", 1))
    cv.hline(8, 15, 11, R("magenta", 5))
    cv.p(9, 12, "magenta", 7)
    cv.p(11, 12, "magenta", 6)
    cv.p(13, 12, "cyan", 6)
    cv.p(15, 12, "magenta", 7)
    cv.hline(8, 15, 13, R("magenta", 4))

    cv.fill_rect(18, 11, 7, 3, R("amber", 1))
    cv.hline(19, 23, 11, R("amber", 6))
    cv.hline(19, 23, 12, R("lantern", 5))
    cv.p(21, 12, "amber", 7)
    cv.hline(20, 22, 13, R("amber", 4))

    # --- Left Bay: Illuminated Glass Display of Synth Cans & Noodle Bowls (x=6..17, y=16..33) ---
    cv.fill_rect(6, 16, 12, 18, OUTLINE)
    cv.fill_rect(7, 17, 10, 16, R("vglass", 1))
    cv.hline(7, 16, 17, R("cyan", 5))  # internal top LED tube

    # Shelf 1 (y=18..21): Glowing synth-drink cans (cyan, magenta, cyberlime)
    cans_row1 = [(8, "cyan"), (11, "magenta"), (14, "cyberlime")]
    for cx, crmp in cans_row1:
        cv.fill_rect(cx, 18, 2, 3, R(crmp, 4))
        cv.p(cx, 18, "white", 6)
        cv.p(cx, 19, crmp, 6)
    cv.hline(7, 16, 21, R("vsteel", 4))

    # Shelf 2 (y=22..26): Tall glowing energy bottles (amber, holoblue, crimson)
    cans_row2 = [(8, "amber"), (11, "holoblue"), (14, "crimson")]
    for cx, crmp in cans_row2:
        cv.fill_rect(cx, 23, 2, 3, R(crmp, 4))
        cv.p(cx, 22, crmp, 6)
        cv.p(cx, 24, "white", 6)
    cv.hline(7, 16, 26, R("vsteel", 4))

    # Shelf 3 (y=27..31): Mini glowing synth-ramen cup bowls (wider 3px cups!)
    for bx, brmp in ((8, "lantern"), (13, "amber")):
        cv.hline(bx, bx + 2, 28, R("white", 6))       # paper lid
        cv.hline(bx, bx + 2, 29, R(brmp, 5))          # neon cup band
        cv.hline(bx, bx + 2, 30, R(brmp, 3))          # tapered cup base
        cv.p(bx + 1, 29, "cyan" if bx == 13 else "yellow", 6)
    cv.hline(7, 16, 31, R("vsteel", 5))
    cv.hline(7, 16, 32, R("cyanwash", 3))

    # Crisp diagonal glass reflection streak
    cv.p(8, 18, "vglass", 7)
    cv.p(9, 19, "vglass", 6)
    cv.p(10, 20, "vglass", 6)
    cv.p(14, 24, "vglass", 6)
    cv.p(15, 25, "vglass", 7)

    # --- Right Column: Touch-Order Pad & Ramen-Ticket Interface (x=19..25, y=16..33) ---
    cv.fill_rect(19, 16, 7, 18, R("ink", 1))
    # Illuminated touch-order screen (x=20..24, y=17..23)
    cv.fill_rect(20, 17, 5, 7, R("holoblue", 1))
    cv.hline(20, 24, 17, R("cyan", 5))
    cv.hline(21, 23, 19, R("cyan", 6))
    cv.hline(21, 23, 21, R("amber", 5))
    cv.p(21, 22, "magenta", 5)
    cv.p(23, 22, "cyberlime", 5)

    # Credchip contactless tap reader + ticket print slot (y=25..32)
    cv.fill_rect(20, 25, 5, 3, R("vsteel", 2))
    cv.p(21, 26, "emerald", 5)
    cv.p(23, 26, "amber", 5)
    # Physical glowing ramen ticket buttons
    for by, bcol in ((29, R("magenta", 5)), (31, R("cyan", 5))):
        cv.set(20, by, bcol)
        cv.set(22, by, R("amber", 5))
        cv.set(24, by, R("white", 5))
    # Tiny printed white ramen ticket poking from slot at y=32
    cv.hline(21, 22, 32, R("white", 6))

    # --- Bottom Dispense Bay & Neon Underglow Plinth (y=35..44) ---
    # Deep dark dispense slot on left-center (x=6..19, y=35..41)
    cv.fill_rect(6, 35, 14, 7, OUTLINE)
    cv.fill_rect(7, 36, 12, 5, R("ink", 1))
    cv.hline(7, 18, 36, R("cyan", 3))  # dispense bay interior guide LED
    cv.hline(8, 17, 38, R("vsteel", 2))
    cv.hline(7, 18, 40, R("vsteel", 4))  # brushed metal bottom lip

    # Coin return pocket & maintenance lock on lower right (x=21..24, y=36..40)
    cv.fill_rect(21, 36, 4, 5, OUTLINE)
    cv.fill_rect(22, 37, 2, 3, R("vsteel", 2))
    cv.p(22, 37, "vsteel", 5)

    # Bottom armored kickplate + magenta/cyan neon floor-wash strip (y=42..44)
    cv.hline(5, 26, 42, R("vsteel", 1))
    cv.hline(6, 16, 43, R("cyan", 4))
    cv.hline(17, 25, 43, R("magenta", 4))
    cv.hline(5, 26, 44, OUTLINE)

    return cv.im


# ===========================================================================
# 3. cp-ogv2-in-holo-city-table.png (48x32)
# ===========================================================================
def gen_holo_city_table() -> Image.Image:
    """3/4 megacorp/netrunner briefing table with floating cyan 3D hologram city towers (48x32)."""
    cv = Canvas(48, 32)

    # Grounded shadow under pedestal & outer struts (y=29..30)
    cv.hline(7, 40, 29, SHADOW)
    cv.hline(9, 38, 30, OUTLINE)

    # --- Armored Pedestal Base & Twin Angled Support Struts (y=22..29) ---
    cv.fill_rect(9, 22, 30, 7, OUTLINE)
    cv.fill_rect(10, 23, 28, 5, R("wetslate", 1))
    # Left & right brushed gunmetal support legs
    cv.fill_rect(10, 23, 6, 5, R("vsteel", 2))
    cv.vline(11, 23, 27, R("vsteel", 4))
    cv.fill_rect(32, 23, 6, 5, R("vsteel", 2))
    cv.vline(33, 23, 27, R("vsteel", 4))
    # Recessed center holo-projector power core under table
    cv.fill_rect(18, 24, 12, 3, R("holoblue", 1))
    cv.hline(19, 28, 25, R("cyan", 5))
    cv.p(23, 25, "cyan", 7)
    cv.p(24, 25, "cyan", 7)
    cv.hline(10, 37, 28, R("vsteel", 3))

    # --- 3/4 Briefing Table Top Chassis (x=3..44, y=8..22) ---
    # Octagonal chamfered brushed gunmetal table top (wide visible 3/4 top plane y=8..19, front console bevel y=20..22)
    cv.fill_rect(3, 9, 42, 14, OUTLINE)
    cv.hline(5, 42, 8, OUTLINE)
    cv.set(4, 9, OUTLINE)
    cv.set(43, 9, OUTLINE)
    cv.set(3, 22, TRANSPARENT)
    cv.set(44, 22, TRANSPARENT)
    cv.set(4, 22, OUTLINE)
    cv.set(43, 22, OUTLINE)

    # Brushed gunmetal upper surface (y=9..19)
    cv.fill_rect(5, 9, 38, 11, R("vsteel", 3))
    cv.hline(6, 41, 9, R("vsteel", 5))
    cv.vline(4, 10, 20, R("vsteel", 4))
    cv.vline(43, 10, 20, R("vsteel", 2))
    # Corner armor rivets
    for rx, ry in ((6, 10), (41, 10), (6, 18), (41, 18)):
        cv.p(rx, ry, "vsteel", 6)

    # --- Recessed Center Glass Emitter Well (x=8..39, y=11..18) ---
    cv.stroke_rect(8, 11, 32, 8, OUTLINE)
    cv.fill_rect(9, 12, 30, 6, R("vglass", 0))
    # Glowing holographic perspective grid lines on glass emitter
    cv.hline(10, 37, 13, R("holoblue", 2))
    cv.hline(9, 38, 15, R("cyan", 3))
    cv.hline(10, 37, 17, R("holoblue", 3))
    for gx in range(12, 38, 4):
        cv.vline(gx, 12, 17, R("holoblue", 3))
    cv.hline(9, 38, 18, R("cyan", 4))  # glowing inner emitter rim

    # --- Front Sloped Console Bevel & Tactical Buttons (y=19..21) ---
    cv.hline(5, 42, 19, R("vsteel", 5))
    cv.fill_rect(5, 20, 38, 2, R("vsteel", 2))
    # Console micro-buttons & status LEDs along front edge
    button_specs = [
        (8, "cyan", 5),
        (10, "cyan", 4),
        (13, "amber", 5),
        (15, "emerald", 5),
        (21, "cyan", 6),
        (23, "cyan", 7),
        (25, "cyan", 6),
        (31, "magenta", 5),
        (33, "amber", 5),
        (37, "cyan", 5),
        (39, "coolwhite", 5),
    ]
    for bx, brmp, bidx in button_specs:
        cv.p(bx, 20, brmp, bidx)
    cv.hline(19, 28, 21, R("holoblue", 4))

    # --- Floating Cyan 3D Holographic City-Tower Projection (y=1..17, rising above rear rim!) ---
    # Subtle holographic base light-field mist at y=15..17
    cv.hline(12, 35, 16, R("cyan", 4))
    cv.hline(14, 33, 15, R("holoblue", 4))

    def draw_holo_tower(tx: int, ty: int, tw: int, th: int, bright: bool = False) -> None:
        """Draw a 3/4 translucent-feeling wireframe/scanline holographic miniature building."""
        top_c = R("cyan", 7 if bright else 6)
        edge_c = R("cyan", 6 if bright else 5)
        body_hi = R("cyan", 4 if bright else 3)
        body_lo = R("holoblue", 4 if bright else 3)
        # 3/4 roof plane (2px tall)
        cv.fill_rect(tx, ty, tw, 2, top_c)
        if tw >= 4:
            cv.hline(tx + 1, tx + tw - 2, ty + 1, R("cyan", 5))
        # Vertical hologram scanline facade
        for yy in range(ty + 2, ty + th):
            row_c = body_hi if ((yy - ty) % 2 == 0) else body_lo
            cv.hline(tx, tx + tw - 1, yy, row_c)
            cv.set(tx, yy, edge_c)
            cv.set(tx + tw - 1, yy, R("holoblue", 5))

    # Far-left secondary holo-block (x=11..14, y=9..16)
    draw_holo_tower(11, 9, 4, 8, bright=False)
    # Mid-left stepped skyscraper (x=16..20, y=5..16)
    draw_holo_tower(16, 5, 5, 12, bright=False)
    cv.p(18, 4, "cyan", 6)
    # Central hero Megacorp HQ Spire (x=21..26, y=2..17) — rises cleanly above table top!
    draw_holo_tower(21, 3, 6, 14, bright=True)
    cv.hline(22, 25, 2, R("cyan", 7))
    cv.p(23, 1, "cyan", 7)  # spire antenna tip
    # Mid-right tower with tactical magenta target marker (x=28..32, y=6..16)
    draw_holo_tower(28, 6, 5, 11, bright=True)
    cv.p(30, 5, "magenta", 6)  # tactical objective marker beacon
    cv.p(29, 8, "magenta", 5)
    cv.p(30, 8, "magenta", 7)
    cv.p(31, 8, "magenta", 5)
    # Far-right lower holo-block (x=34..36, y=10..16)
    draw_holo_tower(34, 10, 3, 7, bright=False)

    # Floating holographic orbital ring / data arc around central spire
    for ox, oy in ((15, 8), (19, 9), (27, 9), (33, 8)):
        cv.p(ox, oy, "cyan", 6)

    return cv.im


# ===========================================================================
# 4. cp-ogv2-in-drone-repair-bench.png (48x32)
# ===========================================================================
def gen_drone_repair_bench() -> Image.Image:
    """Cyberpunk technician workbench with ESD mat, hover-drone chassis, holo-monitor & soldering arm (48x32)."""
    cv = Canvas(48, 32)

    # Grounded floor shadow (y=30)
    cv.hline(3, 44, 30, SHADOW)

    # --- Lower Workbench Cabinet, Legs & Parts Crate (y=19..29) ---
    # Left steel tool drawer unit (x=3..21, y=19..29)
    cv.fill_rect(3, 19, 19, 11, OUTLINE)
    cv.fill_rect(4, 20, 17, 9, R("vsteel", 2))
    # Yellow/dark hazard stripe under bench lip
    for hx in range(4, 21):
        cv.set(hx, 20, R("amber", 5) if (hx % 4 < 2) else R("ink", 1))
    # Two stacked mechanic drawers
    draw_panel_inset(cv, 5, 22, 15, 3, R("vsteel", 1), OUTLINE, R("vsteel", 3))
    cv.hline(10, 14, 23, R("vsteel", 5))
    draw_panel_inset(cv, 5, 26, 15, 2, R("vsteel", 1), OUTLINE, R("vsteel", 3))
    cv.hline(10, 14, 26, R("vsteel", 5))

    # Right open technician bay: heavy steel legs + lower shelf + spare drone parts crate (x=22..44, y=19..29)
    cv.fill_rect(22, 25, 22, 4, OUTLINE)
    cv.hline(23, 43, 26, R("vsteel", 3))
    cv.hline(23, 43, 27, R("vsteel", 1))
    # Right outer leg
    cv.fill_rect(41, 19, 4, 11, OUTLINE)
    cv.fill_rect(42, 20, 2, 9, R("vsteel", 2))
    cv.vline(42, 20, 28, R("vsteel", 4))
    # Spare parts crate & diagnostic power brick on lower shelf (y=21..26)
    draw_box_3d(cv, 24, 21, 9, 2, 4, "crate", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    cv.hline(26, 30, 24, R("amber", 4))
    draw_box_3d(cv, 34, 21, 7, 2, 4, "wetslate", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=False)
    cv.p(36, 24, "cyberlime", 5)
    cv.p(38, 24, "cyan", 5)

    # --- 3/4 Workbench Top Surface (x=2..45, y=8..19) ---
    draw_box_3d(cv, 2, 8, 44, 10, 2, "vsteel", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)

    # Anti-static dark blue-teal ESD mat on left/center bench top (x=8..30, y=9..16)
    cv.stroke_rect(8, 9, 23, 8, R("petrol_slate", 0))
    cv.fill_rect(9, 10, 21, 6, R("petrol_slate", 2))
    cv.hline(9, 29, 10, R("petrol_slate", 3))
    cv.p(9, 10, "amber", 5)   # ESD grounding snap stud
    cv.p(29, 15, "petrol_slate", 4)

    # Red magnetic tool tray on far-left of bench (x=4..7, y=10..15)
    cv.fill_rect(4, 10, 4, 6, OUTLINE)
    cv.fill_rect(5, 11, 2, 4, R("redvend", 3))
    cv.p(5, 11, "redvend", 5)
    cv.p(5, 12, "vsteel", 6)  # micro-wrench
    cv.p(6, 14, "amber", 5)   # insulated screwdriver handle

    # --- Hover-Drone Chassis Under Repair (left/center on ESD mat, x=10..24, y=9..16) ---
    # 4 diagonal rotor arms + crisp circular ducted rotor pods
    rotor_pods = [(10, 9), (21, 9), (10, 14), (21, 14)]
    for rx, ry in rotor_pods:
        cv.fill_rect(rx, ry, 3, 2, R("vsteel", 5))
        cv.p(rx + 1, ry, "cyan", 6)
        cv.p(rx + 1, ry + 1, "ink", 0)
    # Diagonal carbon struts linking pods to center fuselage
    cv.p(13, 11, "vsteel", 5)
    cv.p(20, 11, "vsteel", 5)
    cv.p(13, 13, "vsteel", 5)
    cv.p(20, 13, "vsteel", 5)
    # Central armored drone fuselage (x=14..19, y=10..15)
    cv.fill_rect(14, 10, 6, 5, OUTLINE)
    cv.fill_rect(15, 11, 4, 3, R("vsteel", 5))
    cv.hline(15, 18, 11, R("orange", 5))  # orange industrial drone trim
    # Exposed glowing cyan fusion/battery core inside open top service hatch!
    cv.p(17, 12, "cyan", 7)
    cv.p(18, 12, "cyan", 5)
    cv.p(15, 13, "crimson", 5)  # front optical targeting eye

    # Detached armor cowling plate & spare ribbon cables on bench
    cv.hline(26, 27, 15, R("orange", 5))
    cv.p(28, 15, "vsteel", 6)
    # Sleek curved diagnostic ribbon cable snaking from open drone core to right monitor
    for cx, cy in ((20, 12), (21, 12), (22, 13), (23, 13), (24, 13), (25, 12), (26, 12), (27, 12), (31, 13), (32, 13)):
        cv.p(cx, cy, "cyan", 4)
    # Coiled yellow/cyan test lead hanging slightly over front edge at x=21..23
    cv.p(21, 17, "amber", 5)
    cv.p(22, 18, "amber", 5)
    cv.p(22, 19, "amber", 4)
    cv.p(23, 18, "cyan", 4)

    # --- Articulated Robotic Soldering Arm (x=24..31, y=2..11) ---
    # Base mount clamped to rear of bench at (28..31, 6..9)
    draw_box_3d(cv, 27, 6, 4, 2, 3, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=False)
    # Upper boom arching up-left toward drone core
    cv.hline(22, 28, 3, OUTLINE)
    cv.hline(21, 28, 4, R("amber", 5))
    cv.hline(22, 28, 5, R("vsteel", 4))
    cv.p(28, 4, "vsteel", 6)  # servo pivot joint
    # Vertical micro-welder head pointing down above drone at x=20..21, y=5..9
    cv.vline(20, 5, 8, OUTLINE)
    cv.vline(21, 5, 8, R("vsteel", 5))
    cv.p(20, 9, "cyan", 7)  # glowing plasma/solder tip

    # --- Glowing Diagnostic Holographic Monitor on Right (x=32..44, y=2..14) ---
    # Monitor stand & docked cyberdeck pad on right bench surface (x=33..43, y=11..16)
    cv.fill_rect(33, 12, 10, 4, R("ink", 1))
    cv.hline(34, 41, 13, R("vsteel", 4))
    cv.p(35, 14, "cyberlime", 5)
    cv.p(37, 14, "cyan", 5)
    cv.p(40, 14, "magenta", 5)

    # Floating framed holographic diagnostic screen (x=32..44, y=2..11)
    cv.fill_rect(32, 2, 13, 10, OUTLINE)
    cv.stroke_rect(33, 3, 11, 8, R("holoblue", 4))
    cv.fill_rect(34, 4, 9, 6, R("holoblue", 1))
    # Wireframe drone telemetry & green/amber waveform bars on screen
    cv.hline(35, 38, 5, R("cyan", 6))
    cv.p(36, 6, "cyan", 7)
    cv.hline(35, 38, 7, R("cyan", 5))
    cv.hline(40, 42, 5, R("cyberlime", 5))
    cv.hline(40, 41, 7, R("amber", 5))
    cv.hline(35, 42, 9, R("magenta", 5))

    return cv.im


# ===========================================================================
# 5. cp-ogv2-in-cyber-koi-tank.png (48x48)
# ===========================================================================
def gen_cyber_koi_tank() -> Image.Image:
    """Tall luxury cyberpunk illuminated bio-aquarium / holographic synth-koi tank (48x48)."""
    cv = Canvas(48, 48)

    # Grounded ambient base shadow (y=45..46)
    cv.hline(4, 43, 45, SHADOW)
    cv.hline(5, 42, 46, OUTLINE)

    # --- Top Brushed-Steel & Brass Light Canopy (3/4 top plane y=2..8, front hood y=9..12) ---
    draw_box_3d(cv, 3, 2, 42, 7, 4, "vsteel", top_idx=3, hi_idx=5, front_idx=2, sh_idx=1, chamfer=True)
    # Luxury dark obsidian inset + brass-gold trim strip on top plane
    cv.fill_rect(7, 4, 34, 3, R("ink", 1))
    cv.hline(7, 40, 4, R("vsteel", 4))
    # Glowing cyan bio-light diffuser slots visible on top canopy & bottom hood lip
    cv.hline(11, 21, 5, R("cyan", 5))
    cv.hline(26, 36, 5, R("cyan", 5))
    cv.hline(5, 42, 10, R("brass_gold", 5))
    cv.hline(6, 41, 11, R("cyan", 6))

    # --- Panoramic Illuminated Bio-Aquarium Chamber (x=4..43, y=12..35) ---
    cv.fill_rect(4, 12, 40, 24, OUTLINE)
    # Brushed steel side corner mullions (x=5, x=42)
    cv.vline(5, 12, 34, R("vsteel", 3))
    cv.vline(42, 12, 34, R("vsteel", 2))

    # Rich cyan-teal bioluminescent water depth gradient (x=6..41, y=12..34)
    for y in range(12, 35):
        if y == 12:
            c = R("cyan", 6)       # shimmering water meniscus under LED bar
        elif y <= 15:
            c = R("teal", 5)
        elif y <= 19:
            c = R("teal", 4)
        elif y <= 24:
            c = R("teal", 3)
        elif y <= 29:
            c = R("canal_petrol", 4)
        else:
            c = R("canal_petrol", 2)
        cv.hline(6, 41, y, c)

    # Subtle 3/4 interior rear glass water-surface rim at y=13..14 for depth!
    cv.hline(7, 40, 13, R("cyan", 7))
    cv.hline(8, 39, 14, R("cyan", 5))

    # Soft vertical volumetric cyan light shafts penetrating from canopy
    for sx in (13, 14, 24, 25, 34):
        for sy in range(15, 25):
            if (sx + sy) % 2 == 0:
                cv.p(sx, sy, "cyan", 5 if sy < 19 else 4)

    # Dark aquarium substrate gravel bed & glowing cyan/magenta aerator pebbles (y=32..34)
    cv.fill_rect(6, 33, 36, 2, R("wetslate", 1))
    for gx in range(7, 41, 3):
        cv.p(gx, 33, "wetslate", 3)
    cv.p(10, 33, "cyan", 6)
    cv.p(23, 34, "magenta", 5)
    cv.p(37, 33, "cyan", 6)

    # --- Neon Aquatic Fronds & Bioluminescent Cyber-Kelp ---
    # Left emerald/midori swaying kelp cluster (x=8..13, y=22..33)
    left_kelp = [
        (8, 33, 25, "emerald"),
        (10, 33, 21, "midori"),
        (12, 33, 26, "emerald"),
    ]
    for kx, y_bot, y_top, krmp in left_kelp:
        for yy in range(y_top, y_bot + 1):
            sway = 1 if ((yy // 2) % 2 == 0) else 0
            cv.p(kx + sway, yy, krmp, 6 if yy <= y_top + 2 else (5 if yy < 29 else 3))

    # Center-right magenta/violet neon synth-coral & emerald frond (x=26..31, y=26..33)
    for yy in range(27, 34):
        cv.p(27 + (yy % 2), yy, "magenta", 6 if yy <= 28 else 4)
        cv.p(29, yy + (0 if yy < 33 else 0), "neonpurp", 5)
    cv.p(26, 28, "magenta", 6)
    cv.p(30, 27, "magenta", 5)

    # Right emerald/cyan tall aquatic fronds (x=35..39, y=20..33)
    for kx, y_top in ((36, 20), (38, 23), (40, 26)):
        for yy in range(y_top, 34):
            sway = -1 if ((yy // 2) % 2 == 1) else 0
            cv.p(kx + sway, yy, "emerald", 6 if yy <= y_top + 2 else 4)

    # Rising oxygen micro-bubbles from aerator stones
    for bx, by in ((10, 30), (11, 26), (10, 22), (11, 17), (37, 29), (38, 24), (37, 18)):
        cv.p(bx, by, "cyan", 7)

    # --- 3 Vivid Synth-Koi Silhouettes ---
    # Koi 1 (Upper-left swimming right: vivid golden-orange Kohaku koi, x=12..21, y=16..20)
    # Flowing white/orange tail at x=12..14, plump dorsal body x=15..20, head x=21
    cv.p(12, 16, "white", 6)
    cv.p(12, 19, "lantern", 5)
    cv.p(13, 17, "amber", 6)
    cv.p(13, 18, "lantern", 5)
    cv.hline(14, 20, 17, R("lantern", 5))
    cv.hline(15, 21, 18, R("amber", 6))
    cv.hline(16, 20, 19, R("lantern", 4))
    cv.p(17, 17, "white", 7)      # classic white/red Kohaku dorsal pattern
    cv.p(18, 17, "white", 6)
    cv.p(16, 16, "amber", 6)      # dorsal fin
    cv.p(18, 20, "amber", 5)      # pectoral fin
    cv.p(20, 17, "ink", 0)        # crisp koi eye

    # Koi 2 (Center-right swimming left-upward: electric pink/magenta synth-koi, x=25..34, y=21..25)
    cv.hline(26, 31, 22, R("magenta", 6))
    cv.hline(25, 31, 23, R("crimson", 5))
    cv.hline(27, 30, 24, R("crimson", 4))
    cv.p(28, 22, "magenta", 7)    # glowing neon dorsal ridge
    cv.p(29, 21, "pink", 6)       # dorsal fin
    cv.p(28, 25, "pink", 5)       # pectoral fin
    cv.p(32, 23, "magenta", 5)    # tail peduncle
    cv.p(33, 22, "magenta", 6)    # upper tail lobe
    cv.p(34, 21, "cyan", 6)       # cyber-holo tail tip
    cv.p(33, 24, "crimson", 5)    # lower tail lobe
    cv.p(26, 23, "ink", 0)        # crisp eye

    # Koi 3 (Lower-center swimming right: coral-orange & cream koi, x=16..23, y=27..30)
    cv.p(16, 28, "amber", 6)
    cv.p(16, 30, "orange", 5)
    cv.p(17, 29, "orange", 5)
    cv.hline(18, 22, 28, R("orange", 6))
    cv.hline(18, 23, 29, R("lantern", 5))
    cv.p(20, 28, "cream", 6)
    cv.p(19, 27, "amber", 6)
    cv.p(22, 28, "ink", 0)

    # Diagonal acrylic glass specular reflection streaks
    for i in range(5):
        cv.p(7 + i, 15 + i, "vglass", 7)
    for i in range(4):
        cv.p(35 + i, 16 + i, "vglass", 7)

    # --- Metallic Plinth Base & Life-Support Filtration Cabinet (x=3..44, y=35..45) ---
    draw_box_3d(cv, 3, 35, 42, 2, 8, "vsteel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
    # Reflected cyan water glow along stepped plinth ledge (y=36)
    cv.hline(6, 41, 36, R("cyanwash", 5))
    cv.hline(5, 42, 37, R("brass_gold", 4))
    # Twin recessed brushed-steel cabinet doors + center bio-filter telemetry module
    draw_panel_inset(cv, 6, 38, 14, 5, R("wetslate", 1), OUTLINE, R("vsteel", 3))
    draw_panel_inset(cv, 28, 38, 14, 5, R("wetslate", 1), OUTLINE, R("vsteel", 3))
    cv.fill_rect(21, 38, 6, 5, OUTLINE)
    cv.fill_rect(22, 39, 4, 3, R("ink", 1))
    cv.p(23, 40, "cyan", 6)
    cv.p(24, 40, "emerald", 5)
    # Bottom cyan neon floor-wash strip at y=43
    cv.hline(7, 40, 43, R("cyan", 4))

    return cv.im


# ===========================================================================
# 6. cp-ogv2-in-ramen-noren-shelf.png (32x32)
# ===========================================================================
def gen_ramen_noren_shelf() -> Image.Image:
    """Wall-mounted/back-counter cyber ramen shop shelf with neon menu signage, kettles, sake & bowls (32x32)."""
    cv = Canvas(32, 32)

    # Outer dark-wood & steel back-rack cabinet (x=1..30, y=1..30, 1px transparent perimeter margin)
    # 3/4 Top Canopy Valance (visible top plane y=1..4, neon menu header y=5..10)
    draw_box_3d(cv, 1, 1, 30, 4, 25, "vdarkwood", top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=True)

    # Brushed steel side vertical brackets reinforcing the dark-wood shelf unit
    cv.vline(2, 4, 29, R("vsteel", 3))
    cv.vline(29, 4, 29, R("vsteel", 2))

    # --- Top Warm Amber & Magenta Neon Menu Signage + Scalloped Noren Trim (y=5..10) ---
    cv.fill_rect(3, 5, 26, 6, OUTLINE)

    # Left Neon Menu Board (x=4..15, y=5..9): Deep magenta bezel + crisp glowing neon menu strokes
    cv.fill_rect(4, 5, 12, 5, R("magenta", 0))
    cv.stroke_rect(4, 5, 12, 5, R("magenta", 2))
    cv.p(6, 6, "magenta", 7)
    cv.p(6, 7, "magenta", 6)
    cv.p(6, 8, "magenta", 5)
    cv.p(8, 6, "magenta", 6)
    cv.p(8, 8, "magenta", 7)
    cv.p(10, 7, "cyan", 6)
    cv.p(12, 6, "magenta", 7)
    cv.p(13, 7, "magenta", 6)
    cv.p(12, 8, "magenta", 5)

    # Right Neon Menu Board (x=16..27, y=5..9): Deep amber bezel + glowing ramen bowl emblem & price ticks
    cv.fill_rect(16, 5, 12, 5, R("amber", 0))
    cv.stroke_rect(16, 5, 12, 5, R("amber", 2))
    # Tiny glowing neon ramen bowl glyph inside right sign
    cv.hline(18, 21, 7, R("amber", 7))
    cv.hline(19, 20, 8, R("lantern", 5))
    cv.p(19, 6, "amber", 6)
    cv.p(21, 6, "amber", 6)
    # Menu item ticks
    cv.vline(24, 6, 8, R("amber", 6))
    cv.vline(26, 6, 8, R("lantern", 6))

    # Mini scalloped red/indigo noren valance fringe hanging at y=10
    for nx in range(3, 29):
        if nx % 6 == 2:
            cv.p(nx, 10, "ink", 0)  # noren slit gap
        else:
            cv.p(nx, 10, "lantern" if nx >= 16 else "crimson", 3)

    # --- Upper Shelf Bay (y=11..19) ---
    # Warm slatted dark-wood back wall washed by neon sign underglow
    cv.fill_rect(3, 11, 26, 8, R("vdarkwood", 1))
    for sx in range(5, 28, 4):
        cv.vline(sx, 11, 18, R("vdarkwood", 2))
    cv.hline(4, 15, 11, R("magenta", 2))
    cv.hline(16, 27, 11, R("amber", 2))

    # 1) Steaming Copper Broth Kettle on upper-left (x=5..10, y=12..18)
    # Delicate white steam wisps rising at y=12..13
    cv.p(6, 12, "coolwhite", 6)
    cv.p(9, 12, "coolwhite", 5)
    # Arched kettle handle & spout
    cv.hline(6, 9, 13, R("vsteel", 5))
    cv.p(4, 15, "copper_patina", 6)  # kettle spout left
    # Plump copper kettle body (x=5..10, y=14..18)
    cv.fill_rect(5, 14, 6, 5, R("copper_patina", 4))
    cv.hline(6, 9, 14, R("amber", 5))
    cv.hline(6, 8, 15, R("amber", 6))  # warm metallic highlight
    cv.hline(5, 10, 18, R("copper_patina", 2))

    # 2) Ceramic Sake Bottles (Tokkuri) in upper-center (x=13..19, y=12..18)
    # Tall white porcelain bottle with indigo band (x=13..15)
    cv.p(14, 12, "cedar", 5)           # wooden stopper
    cv.vline(14, 13, 14, R("coolwhite", 6))
    cv.fill_rect(13, 15, 3, 4, R("coolwhite", 5))
    cv.hline(13, 15, 16, R("holoblue", 4))
    cv.p(13, 15, "white", 7)
    # Jade-celadon ceramic sake flask (x=17..19)
    cv.p(18, 13, "amber", 5)
    cv.p(18, 14, "midori", 5)
    cv.fill_rect(17, 15, 3, 4, R("midori", 4))
    cv.p(17, 16, "midori", 6)
    cv.vline(19, 15, 18, R("midori", 2))

    # 3) Stacked Red-Lacquer Ramen Bowls on upper-right (x=21..27, y=14..18)
    # Stack of 2 nested bowls with cream interiors & gold stripe
    cv.hline(21, 26, 14, R("cream", 6))
    cv.hline(21, 26, 15, R("lantern", 5))
    cv.hline(22, 25, 16, R("brass_gold", 6))
    cv.hline(21, 26, 17, R("aka", 4))
    cv.hline(22, 25, 18, R("aka", 2))

    # Upper Shelf Plank (3/4 visible wood top strip y=19, brushed steel lip y=20)
    cv.hline(3, 28, 19, R("cedar", 5))
    cv.hline(3, 28, 20, R("vsteel", 3))

    # --- Lower Shelf Bay (y=21..28) ---
    cv.fill_rect(3, 21, 26, 7, R("vdarkwood", 1))
    for sx in range(5, 28, 4):
        cv.vline(sx, 21, 27, R("vdarkwood", 2))
    cv.hline(4, 27, 21, R("amber", 1))

    # 1) Simmering Stainless Tare / Stock Kettle on lower-left (x=5..10, y=22..27)
    cv.p(7, 21, "coolwhite", 5)        # steam puff
    cv.hline(6, 9, 22, R("vsteel", 6))  # lid + knob
    cv.fill_rect(5, 23, 6, 5, R("vsteel", 4))
    cv.vline(6, 23, 26, R("vsteel", 6))
    cv.vline(10, 23, 27, R("vsteel", 2))
    cv.hline(5, 10, 25, R("amber", 4))  # copper heat band

    # 2) Twin Stacks of Ceramic Ramen Bowls in lower-center (x=12..21, y=23..27)
    # Indigo-white wave bowl stack (x=12..16)
    cv.hline(12, 16, 23, R("white", 6))
    cv.hline(12, 16, 24, R("vblue", 5))
    cv.hline(13, 15, 25, R("white", 5))
    cv.hline(12, 16, 26, R("vblue", 4))
    cv.hline(13, 15, 27, R("vblue", 2))
    # Warm vermilion bowl stack (x=17..21)
    cv.hline(17, 21, 24, R("cream", 6))
    cv.hline(17, 21, 25, R("lantern", 5))
    cv.hline(17, 21, 26, R("lantern", 3))
    cv.hline(18, 20, 27, R("lantern", 2))

    # 3) Bamboo Chopstick Caddy & Shichimi Spice Tin on lower-right (x=23..27, y=22..27)
    cv.p(23, 22, "straw", 6)
    cv.p(24, 22, "straw", 5)
    cv.p(25, 22, "straw", 6)
    cv.p(23, 23, "straw", 5)
    cv.p(25, 23, "straw", 4)
    cv.fill_rect(23, 24, 3, 4, R("cedar", 3))
    cv.vline(23, 24, 27, R("cedar", 5))
    # Red chili tin next to caddy (x=26..27, y=24..27)
    cv.fill_rect(26, 24, 2, 4, R("red", 4))
    cv.p(26, 24, "vsteel", 6)

    # Lower Shelf Plank & Bottom Frame Rail (y=28..30)
    cv.hline(3, 28, 28, R("cedar", 5))
    cv.hline(2, 29, 29, R("vsteel", 2))
    cv.hline(2, 29, 30, OUTLINE)
    cv.set(1, 30, TRANSPARENT)
    cv.set(30, 30, TRANSPARENT)

    return cv.im


# ===========================================================================
# Save & Strict Verification Pipeline
# ===========================================================================
def save_and_verify(im: Image.Image, filename: str, expected_size: tuple[int, int]) -> SpriteReport:
    if im.size != expected_size:
        raise RuntimeError(f"{filename}: expected size {expected_size}, got {im.size}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(OUT_DIR))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Verification failed for {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return rep


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("cp-ogv2-in-neon-rain-window.png", (32, 32), gen_neon_rain_window()),
        ("cp-ogv2-in-synth-vending-mini.png", (32, 48), gen_synth_vending_mini()),
        ("cp-ogv2-in-holo-city-table.png", (48, 32), gen_holo_city_table()),
        ("cp-ogv2-in-drone-repair-bench.png", (48, 32), gen_drone_repair_bench()),
        ("cp-ogv2-in-cyber-koi-tank.png", (48, 48), gen_cyber_koi_tank()),
        ("cp-ogv2-in-ramen-noren-shelf.png", (32, 32), gen_ramen_noren_shelf()),
    ]

    print(f"Palette loaded: {len(ALLOWED_RGB)} unique RGB colors from {PALETTE_PATH.name}")
    print("-" * 112)
    for filename, exp_size, im in specs:
        rep = save_and_verify(im, filename, exp_size)
        print(
            f"{filename:35s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:5.2f} | "
            f"sha256={rep.pixel_sha256}"
        )
    print("-" * 112)
    print(f"All {len(specs)} Cyberpunk Neon City indoor expansion sprites verified PASS.")


if __name__ == "__main__":
    main()
