#!/usr/bin/env python3
"""Generate 12 Cyberpunk Neon City (`cyberpunk_city`) outdoor stalls, kiosks, booths
& front-facing vehicles (`cp-ogv2-prop-*`) using the `object-gen-v2` Pure 1-Pass discipline.

Locked palette: `tiledata/cyberpunk-city/cyberpunk-fable-night.json`
Outputs (`tiledata/cyberpunk-city/ogv2-remake/outdoor/`):
  1.  cp-ogv2-prop-spinner-police-n.png     (32x48)
  2.  cp-ogv2-prop-cyber-taxi-n.png         (32x48)
  3.  cp-ogv2-prop-neon-coupe-n.png         (32x48)
  4.  cp-ogv2-prop-trauma-van-n.png         (32x48)
  5.  cp-ogv2-prop-cyber-bike-n.png         (16x32)
  6.  cp-ogv2-prop-yatai-ramen-stall.png    (48x48)
  7.  cp-ogv2-prop-yatai-takoyaki-stall.png (48x48)
  8.  cp-ogv2-prop-yatai-drink-bar.png      (48x48)
  9.  cp-ogv2-prop-newsstand-kiosk.png      (48x48)
  10. cp-ogv2-prop-arcade-duo-outdoor.png   (32x48)
  11. cp-ogv2-prop-data-terminal-booth.png  (32x48)
  12. cp-ogv2-prop-vending-single.png       (16x32)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "tiledata" / "cyberpunk-city" / "cyberpunk-fable-night.json"
OUT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "outdoor"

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


OUTLINE = R("ink", 0)      # #0e0a1c crisp dark-indigo outline (never pure black)
OUTLINE_MID = R("ink", 1)  # #191330 inner dark structural crease
SHADOW = R("tarmac", 0)    # #0c0f17 grounded nocturnal tarmac shadow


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


# ===========================================================================
# 1. cp-ogv2-prop-spinner-police-n.png (32x48)
# ===========================================================================
def gen_spinner_police_n() -> Image.Image:
    """Front-facing 3/4 top-down NCPD armored hover-spinner patrol cruiser (32x48)."""
    cv = Canvas(32, 48)

    # Grounded hover shadow + faint cyan VTOL wash (y=44..46)
    cv.hline(4, 27, 45, SHADOW)
    cv.hline(6, 25, 46, OUTLINE)
    cv.hline(10, 21, 46, R("cyanwash", 1))
    cv.hline(5, 9, 45, R("cyanwash", 2))
    cv.hline(22, 26, 45, R("cyanwash", 2))

    # --- Rear Thruster Deck & Tail Stabilizers (y=3..9, x=6..25) ---
    cv.fill_rect(6, 3, 20, 7, OUTLINE)
    cv.set(6, 3, TRANSPARENT)
    cv.set(25, 3, TRANSPARENT)
    cv.fill_rect(7, 4, 18, 5, R("navy", 2))
    cv.hline(8, 23, 4, R("navy", 4))
    # Twin rear turbine exhaust nacelles
    cv.fill_rect(8, 5, 5, 3, OUTLINE_MID)
    cv.fill_rect(19, 5, 5, 3, OUTLINE_MID)
    cv.hline(9, 11, 5, R("vsteel", 4))
    cv.hline(20, 22, 5, R("vsteel", 4))
    cv.hline(9, 11, 6, R("cyan", 3))
    cv.hline(20, 22, 6, R("cyan", 3))
    # Center dorsal spine + tail marker pips
    cv.fill_rect(14, 4, 4, 5, R("vsteel", 3))
    cv.hline(15, 16, 4, R("coolwhite", 5))
    cv.p(8, 4, "red", 5)
    cv.p(23, 4, "red", 5)

    # --- Armored Cabin Roof & Red/Blue Rooftop Lightbar (y=9..17, x=5..26) ---
    cv.fill_rect(5, 9, 22, 9, OUTLINE)
    cv.set(5, 9, TRANSPARENT)
    cv.set(26, 9, TRANSPARENT)
    cv.fill_rect(6, 10, 20, 7, R("navy", 3))
    cv.hline(7, 24, 10, R("navy", 5))
    # NCPD white-slate roof identification center band
    cv.fill_rect(12, 10, 8, 7, R("coolwhite", 4))
    cv.hline(13, 18, 10, R("coolwhite", 6))
    cv.hline(12, 19, 16, R("navy", 4))

    # Split Red / Blue Emergency Rooftop Lightbar (x=6..25, y=11..14)
    cv.fill_rect(6, 11, 20, 4, OUTLINE)
    # Left RED strobe pod (x=7..13)
    cv.fill_rect(7, 12, 7, 2, R("red", 4))
    cv.hline(8, 12, 12, R("red", 6))
    cv.p(9, 12, "red", 7)
    cv.p(11, 13, "lantern", 6)
    # Center chrome siren speaker module (x=14..17)
    cv.fill_rect(14, 12, 4, 2, R("vsteel", 5))
    cv.hline(15, 16, 12, R("coolwhite", 7))
    # Right BLUE strobe pod (x=18..24)
    cv.fill_rect(18, 12, 7, 2, R("holoblue", 4))
    cv.hline(19, 23, 12, R("holoblue", 6))
    cv.p(21, 12, "holoblue", 7)
    cv.p(20, 13, "vblue", 6)
    # Red & blue radiosity bounce onto roof lip (y=15..16)
    cv.hline(7, 11, 15, R("scarletwash", 5))
    cv.hline(20, 24, 15, R("cobaltwash", 6))

    # --- Raked Armored Ballistic Windshield + Sensor Mirrors (y=17..26, x=4..27) ---
    # Side tactical sensor mirrors (x=2..3, 28..29, y=20..22)
    cv.fill_rect(2, 20, 2, 3, OUTLINE)
    cv.fill_rect(28, 20, 2, 3, OUTLINE)
    cv.p(2, 21, "vsteel", 5)
    cv.p(3, 21, "vsteel", 3)
    cv.p(28, 21, "vsteel", 3)
    cv.p(29, 21, "vsteel", 4)

    cv.fill_rect(4, 17, 24, 10, OUTLINE)
    # Metallic A-pillars
    cv.vline(5, 18, 25, R("vsteel", 4))
    cv.vline(26, 18, 25, R("vsteel", 3))
    # Tinted dark armored glass pane (x=6..25, y=18..25)
    cv.fill_rect(6, 18, 20, 8, R("vglass", 1))
    cv.fill_rect(7, 18, 18, 3, R("vglass", 2))
    cv.hline(7, 24, 18, R("vglass", 3))
    # Center armored ballistic window mullion
    cv.vline(15, 18, 25, OUTLINE)
    cv.vline(16, 18, 25, R("vsteel", 3))
    # Crisp diagonal rain/glare reflection streaks on left & right panes
    for step in range(4):
        cv.p(8 + step, 19 + step, "vglass", 7 if step < 2 else 5)
        cv.p(9 + step, 19 + step, "vglass", 5)
        cv.p(19 + step, 19 + step, "vglass", 6 if step < 2 else 4)
    # Interior HUD scanner & dashboard glow along cowl (y=24..25)
    cv.hline(8, 13, 24, R("cyan", 4))
    cv.p(10, 24, "cyan", 6)
    cv.hline(18, 23, 24, R("holoblue", 4))
    cv.p(21, 24, "red", 5)
    cv.hline(6, 25, 25, OUTLINE_MID)

    # --- Wedge Hood & Flanking Hover-Shroud Vent Pods (y=26..44, x=2..29) ---
    cv.fill_rect(2, 26, 28, 18, OUTLINE)
    cv.set(2, 26, TRANSPARENT)
    cv.set(29, 26, TRANSPARENT)
    cv.set(2, 43, TRANSPARENT)
    cv.set(29, 43, TRANSPARENT)

    # Left Hover-Shroud Fender Pod (x=3..8, y=27..42)
    cv.fill_rect(3, 27, 6, 16, R("vsteel", 2))
    cv.hline(4, 8, 27, R("vsteel", 5))
    cv.vline(3, 28, 41, R("vsteel", 4))
    cv.vline(8, 27, 42, OUTLINE_MID)
    # Hover-shroud intake louver vents (x=4..7, y=30..36)
    for vy in (30, 32, 34):
        cv.hline(4, 7, vy, OUTLINE)
        cv.hline(4, 7, vy + 1, R("wetslate", 4))
    # Glowing cyan VTOL hover-vane slit inside shroud (y=36)
    cv.hline(4, 7, 36, R("cyan", 5))
    cv.p(5, 36, "cyan", 7)

    # Right Hover-Shroud Fender Pod (x=23..28, y=27..42)
    cv.fill_rect(23, 27, 6, 16, R("vsteel", 2))
    cv.hline(23, 27, 27, R("vsteel", 4))
    cv.vline(28, 28, 41, R("vsteel", 1))
    cv.vline(23, 27, 42, OUTLINE_MID)
    for vy in (30, 32, 34):
        cv.hline(24, 27, vy, OUTLINE)
        cv.hline(24, 27, vy + 1, R("wetslate", 3))
    cv.hline(24, 27, 36, R("cyan", 5))
    cv.p(26, 36, "cyan", 7)

    # Center Armored Navy-Gunmetal Wedge Hood (x=9..22, y=26..37)
    cv.fill_rect(9, 26, 14, 12, R("navy", 2))
    cv.hline(9, 22, 26, R("navy", 4))
    cv.vline(9, 27, 36, R("navy", 4))
    cv.vline(22, 27, 36, R("navy", 1))
    # Tapered NCPD white-slate hood wedge + gold precinct shield emblem
    for wy in range(27, 37):
        inset = 1 if wy >= 34 else 0
        cv.hline(12 + inset, 19 - inset, wy, R("coolwhite", 4))
    cv.hline(12, 19, 27, R("coolwhite", 6))
    cv.vline(12, 27, 33, R("coolwhite", 5))
    cv.p(13, 34, "coolwhite", 5)
    cv.p(13, 35, "coolwhite", 5)
    cv.fill_rect(15, 30, 2, 3, R("brass_gold", 6))
    cv.p(15, 30, "brass_gold", 7)
    # Hood aero heat-extractor vents
    cv.hline(10, 11, 31, OUTLINE)
    cv.hline(20, 21, 31, OUTLINE)
    cv.hline(10, 11, 33, OUTLINE)
    cv.hline(20, 21, 33, OUTLINE)
    # Sharp front hood lip highlight (y=37)
    cv.hline(9, 22, 37, R("navy", 5))
    cv.hline(13, 18, 37, R("coolwhite", 6))

    # --- Front Bumper Fascia, Cyan Headlights & Armored Bullbar (y=38..43) ---
    cv.fill_rect(3, 38, 26, 5, R("vsteel", 1))
    cv.hline(3, 28, 38, OUTLINE)
    # Left & Right piercing cyan quad-LED headlight clusters (x=4..9, x=22..27, y=39..40)
    cv.fill_rect(4, 39, 6, 2, R("cyan", 5))
    cv.hline(5, 8, 39, R("cyan", 7))
    cv.p(4, 40, "holoblue", 5)
    cv.fill_rect(22, 39, 6, 2, R("cyan", 5))
    cv.hline(23, 26, 39, R("cyan", 7))
    cv.p(27, 40, "holoblue", 5)

    # Heavy center NCPD push-bumper bullbar & pursuit strobes (x=10..21, y=38..43)
    cv.fill_rect(10, 38, 12, 6, OUTLINE)
    cv.fill_rect(11, 39, 10, 4, R("vsteel", 2))
    cv.hline(11, 20, 39, R("vsteel", 5))
    cv.vline(11, 39, 43, R("vsteel", 4))
    cv.vline(20, 39, 43, R("vsteel", 3))
    # Recessed grille + red/blue pursuit grille strobes
    cv.fill_rect(12, 40, 8, 3, OUTLINE)
    cv.p(13, 41, "red", 6)
    cv.p(14, 41, "red", 5)
    cv.p(17, 41, "holoblue", 5)
    cv.p(18, 41, "holoblue", 6)
    # Lower hover-skirt chin pods (y=42..44)
    cv.fill_rect(4, 42, 5, 2, R("tarmac", 2))
    cv.fill_rect(23, 42, 5, 2, R("tarmac", 2))
    cv.hline(5, 7, 43, R("cyan", 4))
    cv.hline(24, 26, 43, R("cyan", 4))

    return cv.im


# ===========================================================================
# 2. cp-ogv2-prop-cyber-taxi-n.png (32x48)
# ===========================================================================
def gen_cyber_taxi_n() -> Image.Image:
    """Front-facing 3/4 top-down matte charcoal street cyber-taxi with muted amber-gold
    checker stripe & glowing cyan roof TAXI beacon (32x48)."""
    cv = Canvas(32, 48)

    # Grounded tarmac shadow (y=45..46)
    cv.hline(4, 27, 45, SHADOW)
    cv.hline(6, 25, 46, OUTLINE)

    # --- Rear Trunk Deck Top (y=4..9, x=6..25) ---
    cv.fill_rect(6, 4, 20, 6, OUTLINE)
    cv.set(6, 4, TRANSPARENT)
    cv.set(25, 4, TRANSPARENT)
    cv.fill_rect(7, 5, 18, 4, R("asphalt", 3))
    cv.hline(8, 23, 5, R("asphalt", 5))
    # Rear comm antenna stub + tail pips
    cv.p(8, 3, "vsteel", 4)
    cv.p(8, 4, "vsteel", 3)
    cv.p(7, 5, "red", 4)
    cv.p(24, 5, "red", 4)
    cv.hline(9, 22, 8, R("asphalt", 2))

    # --- Matte Charcoal Cabin Roof & Glowing Cyan TAXI Beacon (y=9..18, x=5..26) ---
    cv.fill_rect(5, 9, 22, 10, OUTLINE)
    cv.set(5, 9, TRANSPARENT)
    cv.set(26, 9, TRANSPARENT)
    cv.fill_rect(6, 10, 20, 8, R("asphalt", 4))
    cv.hline(7, 24, 10, R("asphalt", 5))
    # Roof utility rack rails
    cv.vline(7, 10, 17, R("vsteel", 2))
    cv.vline(24, 10, 17, R("vsteel", 2))
    # Cyan radiosity glow cast onto matte roof around beacon
    cv.fill_rect(9, 11, 14, 6, R("cyanwash", 2))

    # Glowing Cyan Roof TAXI Lightbox Beacon (x=10..21, y=10..15)
    cv.fill_rect(10, 10, 12, 6, OUTLINE)
    cv.fill_rect(11, 11, 10, 4, R("cyan", 5))
    cv.hline(11, 20, 11, R("cyan", 7))
    cv.hline(11, 20, 14, R("cyan", 4))
    # Micro dark pixel rhythm inside sign suggesting "T A X I"
    for gx in (12, 14, 17, 19):
        cv.p(gx, 12, "ink", 1)
        cv.p(gx, 13, "cyan", 2)
    cv.p(15, 12, "cyan", 7)
    cv.p(16, 12, "cyan", 7)
    cv.hline(8, 23, 17, R("asphalt", 6))

    # --- Raked Windshield & Side Mirrors (y=18..26, x=4..27) ---
    cv.fill_rect(2, 21, 2, 3, OUTLINE)
    cv.fill_rect(28, 21, 2, 3, OUTLINE)
    cv.p(2, 22, "asphalt", 5)
    cv.p(3, 22, "asphalt", 3)
    cv.p(28, 22, "asphalt", 3)
    cv.p(29, 22, "asphalt", 4)

    cv.fill_rect(4, 18, 24, 9, OUTLINE)
    cv.vline(5, 19, 25, R("asphalt", 5))
    cv.vline(26, 19, 25, R("asphalt", 3))
    cv.fill_rect(6, 19, 20, 7, R("vglass", 1))
    cv.hline(6, 25, 19, R("vglass", 3))
    # Diagonal windshield glare streaks
    for step in range(4):
        cv.p(8 + step, 20 + step, "vglass", 7 if step < 2 else 5)
        cv.p(18 + step, 20 + step, "vglass", 6 if step == 0 else 4)
    # Glowing passenger VACANT fare-meter display on lower-left windshield
    cv.fill_rect(7, 23, 4, 2, R("emerald", 5))
    cv.p(8, 23, "cyan", 7)
    # Wiper blades along cowl
    cv.hline(6, 25, 25, OUTLINE_MID)
    cv.hline(8, 13, 25, R("vsteel", 3))
    cv.hline(17, 22, 25, R("vsteel", 3))

    # --- Matte Charcoal Hood & Crisp Muted Amber-Gold Checker Stripe (y=26..39, x=3..28) ---
    cv.fill_rect(3, 26, 26, 18, OUTLINE)
    cv.set(3, 26, TRANSPARENT)
    cv.set(28, 26, TRANSPARENT)

    # Matte charcoal body panels (strictly cool dark asphalt/ibushi, zero yellow wash!)
    cv.fill_rect(4, 27, 24, 11, R("asphalt", 3))
    cv.hline(5, 26, 27, R("asphalt", 5))
    cv.vline(4, 28, 37, R("asphalt", 5))
    cv.vline(27, 28, 37, R("asphalt", 2))
    # Subtle raised hood center cowl & tapered 3/4 wedge panel seams
    cv.p(7, 27, "asphalt", 2)
    cv.p(7, 28, "asphalt", 2)
    cv.vline(8, 29, 37, R("asphalt", 2))
    cv.vline(9, 29, 32, R("asphalt", 4))
    cv.p(24, 27, "asphalt", 2)
    cv.p(24, 28, "asphalt", 2)
    cv.vline(23, 29, 37, R("asphalt", 2))
    cv.fill_rect(12, 28, 8, 3, R("asphalt", 4))
    cv.hline(13, 18, 29, R("asphalt", 1))  # hood air intake slot

    # Crisp 2-row Muted Amber-Gold Checker Stripe across hood/fender beltline (y=33..34)
    for x in range(4, 28):
        cell = (x - 4) // 2
        if cell % 2 == 0:
            cv.p(x, 33, "brass_gold", 6)
            cv.p(x, 34, "ink", 0)
        else:
            cv.p(x, 33, "ink", 0)
            cv.p(x, 34, "brass_gold", 5)

    # Front hood nose bevel (y=37)
    cv.hline(4, 27, 37, R("asphalt", 5))
    cv.hline(10, 21, 37, R("asphalt", 6))

    # --- Twin Headlights, Slatted Grille & Tires (y=38..45) ---
    cv.fill_rect(4, 38, 24, 5, R("asphalt", 1))
    cv.hline(4, 27, 38, OUTLINE)

    # Twin rectangular headlights + tiny outer amber blinker pips
    cv.p(4, 39, "amber", 5)
    cv.p(4, 40, "amber", 4)
    cv.fill_rect(5, 39, 5, 2, R("coolwhite", 6))
    cv.hline(6, 8, 39, R("cyan", 7))
    cv.hline(5, 9, 40, R("cyan", 5))

    cv.fill_rect(22, 39, 5, 2, R("coolwhite", 6))
    cv.hline(23, 25, 39, R("cyan", 7))
    cv.hline(22, 26, 40, R("cyan", 5))
    cv.p(27, 39, "amber", 5)
    cv.p(27, 40, "amber", 4)

    # Slatted dark radiator grille (x=11..20, y=39..41)
    cv.fill_rect(11, 39, 10, 3, OUTLINE)
    for gx in range(12, 20, 2):
        cv.vline(gx, 39, 41, R("vsteel", 3))
    # Bumper rub-strip + crisp license plate (y=42..43)
    cv.hline(4, 27, 42, R("vsteel", 3))
    cv.fill_rect(14, 42, 4, 2, R("coolwhite", 5))
    cv.p(15, 42, "cyan", 4)

    # Front rubber tires peeking under fenders (x=3..7, x=24..28, y=43..45)
    cv.fill_rect(3, 43, 5, 3, OUTLINE)
    cv.fill_rect(4, 43, 3, 2, R("tarmac", 2))
    cv.fill_rect(24, 43, 5, 3, OUTLINE)
    cv.fill_rect(25, 43, 3, 2, R("tarmac", 2))

    return cv.im


# ===========================================================================
# 3. cp-ogv2-prop-neon-coupe-n.png (32x48)
# ===========================================================================
def gen_neon_coupe_n() -> Image.Image:
    """Front-facing 3/4 top-down low-slung glossy dark-crimson cyber street coupe
    with louvered rear deck, cyan/magenta underglow & sharp LED headlight strip (32x48)."""
    cv = Canvas(32, 48)

    # --- Signature Cyan & Magenta Neon Underglow Pool on Tarmac Shadow (y=44..46) ---
    cv.hline(3, 28, 45, SHADOW)
    cv.hline(5, 26, 46, OUTLINE)
    cv.hline(5, 15, 45, R("cyan", 4))
    cv.hline(7, 13, 45, R("cyan", 6))
    cv.hline(6, 15, 46, R("cyanwash", 3))
    cv.hline(16, 26, 45, R("magenta", 4))
    cv.hline(18, 24, 45, R("magenta", 6))
    cv.hline(16, 25, 46, R("pinkwash", 3))

    # --- Louvered Rear Fastback Deck & Muscular Haunches (y=5..13, x=5..26) ---
    cv.fill_rect(5, 5, 22, 9, OUTLINE)
    cv.set(5, 5, TRANSPARENT)
    cv.set(26, 5, TRANSPARENT)
    cv.set(5, 6, TRANSPARENT)
    cv.set(26, 6, TRANSPARENT)
    cv.set(6, 5, OUTLINE)
    cv.set(25, 5, OUTLINE)
    cv.set(6, 6, OUTLINE)
    cv.set(25, 6, OUTLINE)
    # Crimson rear quarter fenders + thin tail-light blade glow at y=6
    cv.fill_rect(6, 6, 20, 7, R("aka", 2))
    cv.set(6, 6, OUTLINE)
    cv.set(25, 6, OUTLINE)
    cv.hline(8, 23, 6, R("crimson", 5))
    # Stepped black fastback rear window louvers (x=9..22, y=7..12)
    cv.fill_rect(9, 7, 14, 6, OUTLINE)
    for ly in (7, 9, 11):
        cv.hline(10, 21, ly, R("vsteel", 2))
        cv.hline(10, 21, ly + 1, OUTLINE)
    # Rear fender shoulder highlights
    cv.vline(7, 7, 12, R("aka", 4))
    cv.vline(24, 7, 12, R("aka", 3))

    # --- Low-Slung Glossy Dark-Crimson Cockpit Roof (y=13..18, x=6..25) ---
    cv.fill_rect(6, 13, 20, 6, OUTLINE)
    cv.fill_rect(7, 14, 18, 4, R("aka", 3))
    cv.hline(8, 23, 14, R("aka", 5))
    # Specular clearcoat highlight band on crimson roof edge
    cv.hline(9, 17, 17, R("aka", 6))
    cv.hline(18, 22, 17, R("aka", 5))

    # --- Deeply Raked Wraparound Visor Windshield (y=18..26, x=4..27) ---
    # Aero winglet mirrors (x=2..3, 28..29, y=22..23)
    cv.fill_rect(2, 22, 2, 2, OUTLINE)
    cv.fill_rect(28, 22, 2, 2, OUTLINE)
    cv.p(2, 22, "aka", 5)
    cv.p(3, 22, "aka", 3)
    cv.p(28, 22, "aka", 3)
    cv.p(29, 22, "aka", 4)

    cv.fill_rect(4, 18, 24, 9, OUTLINE)
    cv.vline(5, 19, 25, R("aka", 5))
    cv.vline(26, 19, 25, R("aka", 3))
    cv.fill_rect(6, 19, 20, 7, R("vglass", 0))
    cv.fill_rect(7, 19, 18, 3, R("vglass", 2))
    # Razor diagonal neon/sky reflection slashes across dark visor glass
    for step in range(5):
        cv.p(8 + step, 19 + step, "vglass", 7 if step < 2 else 5)
        cv.p(18 + step, 20 + min(4, step), "pinkwash", 6 if step < 2 else 4)
    # Magenta synth-cockpit HUD glow on dashboard
    cv.hline(9, 14, 24, R("magenta", 4))
    cv.hline(17, 22, 24, R("cyan", 4))
    cv.hline(6, 25, 25, OUTLINE_MID)

    # --- Wide Sculpted Glossy Dark-Crimson Wedge Hood (y=26..39, x=2..29) ---
    cv.fill_rect(2, 26, 28, 18, OUTLINE)
    cv.set(2, 26, TRANSPARENT)
    cv.set(29, 26, TRANSPARENT)

    # Flared wide crimson fenders (x=3..8, x=23..28) + recessed center wedge hood (x=9..22)
    cv.fill_rect(3, 27, 26, 12, R("aka", 2))
    # Left flared fender crest with glossy specular highlight
    cv.fill_rect(3, 27, 6, 11, R("aka", 3))
    cv.vline(4, 27, 37, R("aka", 5))
    cv.vline(5, 28, 35, R("aka", 6))
    cv.vline(8, 27, 38, R("aka", 0))
    # Right flared fender crest
    cv.fill_rect(23, 27, 6, 11, R("aka", 2))
    cv.vline(26, 27, 37, R("aka", 4))
    cv.vline(27, 28, 35, R("aka", 5))
    cv.vline(23, 27, 38, R("aka", 0))

    # Center sculpted wedge hood with twin recessed dark NACA intake ducts
    cv.fill_rect(9, 27, 14, 11, R("aka", 3))
    cv.hline(10, 21, 27, R("aka", 4))
    cv.fill_rect(11, 30, 3, 4, OUTLINE)
    cv.vline(12, 30, 32, R("vsteel", 2))
    cv.fill_rect(18, 30, 3, 4, OUTLINE)
    cv.vline(19, 30, 32, R("vsteel", 2))
    # Center origami spine + crisp glossy front nose crease
    cv.vline(15, 28, 36, R("aka", 5))
    cv.vline(16, 28, 36, R("aka", 4))
    cv.hline(4, 27, 38, R("aka", 5))
    cv.hline(10, 21, 38, R("crimson", 6))

    # --- Sharp LED Headlight Strip & Low Aero Splitter (y=39..44) ---
    cv.fill_rect(3, 39, 26, 5, OUTLINE)
    # Full-width cyber LED headlight blade: piercing cyan outer blades + magenta center bridge!
    cv.hline(4, 11, 39, R("cyan", 7))
    cv.hline(4, 10, 40, R("cyan", 5))
    cv.hline(12, 19, 39, R("magenta", 5))
    cv.p(15, 39, "magenta", 7)
    cv.p(16, 39, "magenta", 7)
    cv.hline(20, 27, 39, R("cyan", 7))
    cv.hline(21, 27, 40, R("cyan", 5))

    # Aggressive carbon-steel front aero chin splitter & intake mesh (y=41..43)
    cv.fill_rect(4, 41, 24, 3, R("vsteel", 1))
    cv.fill_rect(10, 41, 12, 2, OUTLINE)
    cv.hline(11, 20, 41, R("vsteel", 3))
    cv.hline(3, 14, 43, R("vsteel", 3))
    cv.hline(17, 28, 43, R("vsteel", 3))
    # Wide low-profile slick tires at corners (x=3..6, x=25..28, y=43..44)
    cv.fill_rect(3, 43, 4, 2, OUTLINE)
    cv.fill_rect(25, 43, 4, 2, OUTLINE)

    return cv.im


# ===========================================================================
# 4. cp-ogv2-prop-trauma-van-n.png (32x48)
# ===========================================================================
def gen_trauma_van_n() -> Image.Image:
    """Front-facing 3/4 top-down Trauma armored medical response van with cool white/slate
    armored hull, crisp red medical cross on roof & grille, and glowing cyan emergency bar (32x48)."""
    cv = Canvas(32, 48)

    # Grounded heavy armored van shadow (y=45..46)
    cv.hline(3, 28, 45, SHADOW)
    cv.hline(5, 26, 46, OUTLINE)

    # --- Tall Boxy Armored Roof Plane with Red Medical Cross (y=2..15, x=3..28) ---
    cv.fill_rect(3, 2, 26, 14, OUTLINE)
    cv.set(3, 2, TRANSPARENT)
    cv.set(28, 2, TRANSPARENT)
    # Cool white/slate armored roof plating
    cv.fill_rect(4, 3, 24, 12, R("coolwhite", 5))
    cv.hline(5, 26, 3, R("coolwhite", 7))
    # Slate side armor bevel rails along roof flanks
    cv.fill_rect(4, 3, 3, 12, R("tile", 4))
    cv.fill_rect(25, 3, 3, 12, R("tile", 3))
    cv.vline(4, 4, 14, R("coolwhite", 6))

    # Rear armored cryo-HVAC & avionics module (x=9..22, y=3..5)
    cv.fill_rect(9, 3, 14, 3, R("tile", 2))
    cv.hline(10, 21, 4, R("coolwhite", 4))
    cv.p(11, 4, "ink", 1)
    cv.p(20, 4, "ink", 1)

    # Crisp RED MEDICAL CROSS painted centrally on white roof (x=13..18, y=7..12)
    cv.fill_rect(12, 6, 8, 8, R("coolwhite", 6))  # clean high-contrast white field
    cv.fill_rect(15, 7, 2, 6, R("red", 5))        # vertical cross arm (2x6)
    cv.fill_rect(13, 9, 6, 2, R("red", 5))        # horizontal cross arm (6x2)
    cv.hline(13, 18, 9, R("red", 6))
    cv.vline(15, 7, 12, R("red", 6))

    # --- Full-Width Glowing Cyan Emergency Lightbar (y=14..17, x=3..28) ---
    cv.fill_rect(3, 14, 26, 4, OUTLINE)
    cv.fill_rect(4, 15, 24, 2, R("cyan", 5))
    cv.hline(5, 13, 15, R("cyan", 7))
    cv.hline(18, 26, 15, R("cyan", 7))
    # Center red trauma emergency strobe between cyan pods
    cv.fill_rect(14, 15, 4, 2, R("vsteel", 5))
    cv.hline(15, 16, 15, R("red", 6))
    cv.hline(15, 16, 16, R("red", 4))

    # --- Recessed Split Armored Ballistic Windshield & Side Floodlights (y=18..25, x=2..29) ---
    # Side armored alley-floodlight pods (x=1..2, 29..30, y=19..22)
    cv.fill_rect(1, 19, 2, 4, OUTLINE)
    cv.fill_rect(29, 19, 2, 4, OUTLINE)
    cv.p(1, 20, "cyan", 6)
    cv.p(1, 21, "vsteel", 4)
    cv.p(30, 20, "cyan", 6)
    cv.p(30, 21, "vsteel", 3)

    cv.fill_rect(3, 18, 26, 8, OUTLINE)
    # Heavy armored slate brow & side pillars
    cv.hline(4, 27, 18, R("tile", 4))
    cv.vline(4, 18, 25, R("tile", 5))
    cv.vline(27, 18, 25, R("tile", 3))
    # Center armored blast-divider pillar (x=15..16)
    cv.fill_rect(15, 18, 2, 8, R("tile", 4))
    # Left & Right recessed ballistic glass slits (x=5..14, x=17..26, y=19..24)
    cv.fill_rect(5, 19, 10, 6, R("vglass", 1))
    cv.fill_rect(17, 19, 10, 6, R("vglass", 1))
    cv.hline(5, 14, 19, R("vglass", 3))
    cv.hline(17, 26, 19, R("vglass", 3))
    for step in range(3):
        cv.p(7 + step, 20 + step, "vglass", 7 if step == 0 else 5)
        cv.p(19 + step, 20 + step, "vglass", 7 if step == 0 else 5)
    # Cockpit trauma-monitor cyan glow
    cv.hline(8, 12, 24, R("cyan", 5))
    cv.hline(19, 23, 24, R("emerald", 5))
    cv.hline(4, 27, 25, OUTLINE)

    # --- Armored Flat-Nose Hull, Front Medical Cross & Heavy Bullbar (y=26..44, x=2..29) ---
    cv.fill_rect(2, 26, 28, 18, OUTLINE)
    # Upper armored white-slate nose panel (y=26..34)
    cv.fill_rect(3, 26, 26, 9, R("coolwhite", 5))
    cv.hline(3, 28, 26, R("coolwhite", 7))
    cv.vline(3, 26, 34, R("coolwhite", 6))
    cv.vline(28, 26, 34, R("tile", 3))

    # Trauma petrol-teal tactical flank chevrons (x=4..8, x=23..27, y=28..32)
    cv.fill_rect(4, 28, 5, 4, R("petrol_slate", 4))
    cv.hline(4, 8, 28, R("teal", 5))
    cv.fill_rect(23, 28, 5, 4, R("petrol_slate", 4))
    cv.hline(23, 27, 28, R("teal", 5))

    # Crisp RED MEDICAL CROSS on front nose/grille badge (x=13..18, y=27..32)
    cv.fill_rect(12, 27, 8, 6, R("coolwhite", 6))
    cv.fill_rect(15, 27, 2, 6, R("red", 5))
    cv.fill_rect(13, 29, 6, 2, R("red", 5))
    cv.hline(13, 18, 29, R("red", 6))
    cv.vline(15, 27, 32, R("red", 6))

    # Lower Armored Gunmetal Grille, High-Output Headlights & Winch Bumper (y=34..43)
    cv.fill_rect(3, 34, 26, 10, R("tile", 2))
    cv.hline(3, 28, 34, OUTLINE)
    cv.hline(4, 27, 35, R("tile", 4))

    # Quad cyan/white emergency flood-headlights (x=4..8, x=23..27, y=36..38)
    cv.fill_rect(4, 36, 5, 3, OUTLINE)
    cv.fill_rect(5, 36, 3, 2, R("cyan", 7))
    cv.hline(5, 7, 38, R("cyan", 5))
    cv.p(4, 39, "red", 5)  # trauma perimeter flasher

    cv.fill_rect(23, 36, 5, 3, OUTLINE)
    cv.fill_rect(24, 36, 3, 2, R("cyan", 7))
    cv.hline(24, 26, 38, R("cyan", 5))
    cv.p(27, 39, "red", 5)

    # Center armored radiator grille + red trauma cross pip / winch bar (x=10..21, y=36..42)
    cv.fill_rect(10, 36, 12, 7, OUTLINE)
    cv.fill_rect(11, 37, 10, 5, R("vsteel", 2))
    cv.hline(11, 20, 37, R("vsteel", 4))
    for gy in (38, 40):
        cv.hline(12, 19, gy, OUTLINE)
    # Tow shackle hooks in red
    cv.p(8, 42, "red", 5)
    cv.p(23, 42, "red", 5)

    # Heavy armored front tires (x=3..7, x=24..28, y=43..45)
    cv.fill_rect(3, 43, 5, 3, OUTLINE)
    cv.fill_rect(4, 43, 3, 2, R("tarmac", 2))
    cv.fill_rect(24, 43, 5, 3, OUTLINE)
    cv.fill_rect(25, 43, 3, 2, R("tarmac", 2))

    return cv.im


# ===========================================================================
# 5. cp-ogv2-prop-cyber-bike-n.png (16x32)
# ===========================================================================
def gen_cyber_bike_n() -> Image.Image:
    """Front-facing 3/4 top-down crimson racing cyber motorcycle with sleek red-black
    fairing, glowing cyan wheel rim & headlight, and handlebars (16x32)."""
    cv = Canvas(16, 32)

    # Grounded base shadow + cyan front-rim tarmac reflection (y=29..30)
    cv.hline(4, 11, 29, SHADOW)
    cv.hline(5, 10, 30, OUTLINE)
    cv.hline(6, 9, 30, R("cyanwash", 2))

    # --- Pointed Crimson Aero Tail Cowl & Rider Saddle (y=2..9, x=5..10) ---
    cv.fill_rect(6, 2, 4, 3, OUTLINE)
    cv.hline(7, 8, 2, R("aka", 5))
    cv.hline(6, 9, 3, R("aka", 4))
    cv.hline(7, 8, 3, R("crimson", 6))  # high tail brake pip

    # Stepped black contoured saddle + twin rear exhaust canisters (y=5..9, x=4..11)
    cv.fill_rect(4, 5, 8, 5, OUTLINE)
    cv.fill_rect(6, 5, 4, 4, R("vsteel", 2))
    cv.hline(6, 9, 5, R("vsteel", 3))
    # Twin gunmetal exhaust mufflers flanking tail
    cv.vline(4, 6, 8, R("vsteel", 4))
    cv.vline(11, 6, 8, R("vsteel", 3))

    # --- Sculpted Crimson Fuel Tank & Wide Clip-On Handlebars (y=9..14) ---
    # Wide clip-on handlebars & brake levers (x=1..14, y=10..12)
    cv.hline(1, 14, 11, OUTLINE)
    cv.hline(2, 5, 10, OUTLINE)
    cv.hline(10, 13, 10, OUTLINE)
    cv.hline(2, 4, 11, R("vsteel", 5))
    cv.hline(11, 13, 11, R("vsteel", 4))
    cv.p(1, 11, "cyan", 5)   # bar-end marker left
    cv.p(14, 11, "cyan", 5)  # bar-end marker right
    cv.hline(2, 4, 12, OUTLINE)
    cv.hline(11, 13, 12, OUTLINE)

    # Crimson fuel tank top plane + glowing cyan digital dash (x=5..10, y=9..13)
    cv.fill_rect(5, 9, 6, 5, OUTLINE)
    cv.fill_rect(6, 9, 4, 4, R("aka", 4))
    cv.hline(6, 9, 9, R("aka", 6))
    cv.hline(7, 8, 11, R("cyan", 6))  # glowing digital dash cluster

    # --- Raked Dark Bubble Windscreen (y=13..16, x=5..10) ---
    cv.fill_rect(5, 13, 6, 4, OUTLINE)
    cv.fill_rect(6, 13, 4, 3, R("vglass", 2))
    cv.p(6, 13, "vglass", 7)
    cv.p(7, 14, "vglass", 6)

    # --- Aerodynamic Red-Black Front Fairing & Piercing Cyan Headlight (y=16..23, x=3..12) ---
    cv.fill_rect(3, 16, 10, 7, OUTLINE)
    cv.set(3, 16, TRANSPARENT)
    cv.set(12, 16, TRANSPARENT)
    cv.set(3, 22, TRANSPARENT)
    cv.set(12, 22, TRANSPARENT)
    # Sculpted crimson twin aero fairing cheeks (x=4..5, x=10..11) + dark black-indigo core
    cv.fill_rect(4, 17, 2, 5, R("aka", 4))
    cv.vline(4, 17, 20, R("aka", 6))
    cv.fill_rect(10, 17, 2, 5, R("aka", 3))
    cv.vline(10, 17, 20, R("aka", 5))
    cv.fill_rect(6, 16, 4, 6, OUTLINE_MID)
    cv.hline(6, 9, 16, R("aka", 5))

    # Glowing Cyan LED Projector Headlight in nose (x=6..9, y=18..20)
    cv.fill_rect(6, 18, 4, 3, R("cyan", 5))
    cv.hline(7, 8, 19, R("cyan", 7))
    cv.hline(6, 9, 18, R("cyan", 6))
    # Crimson front fender mudguard tip (y=22)
    cv.hline(6, 9, 22, R("aka", 5))

    # --- Telescopic Forks & Beefy Front Tire with Glowing Cyan Wheel Rim (y=22..29, x=4..11) ---
    cv.fill_rect(5, 22, 6, 8, OUTLINE)
    cv.set(5, 29, TRANSPARENT)
    cv.set(10, 29, TRANSPARENT)
    # Chrome/gunmetal fork legs flanking tire
    cv.vline(5, 22, 26, R("vsteel", 5))
    cv.vline(10, 22, 26, R("vsteel", 4))
    # Dark rubber front tire tread (x=7..8, y=23..28) + glowing cyan Tron wheel rim edges (x=6, 9)!
    cv.fill_rect(7, 23, 2, 6, R("tarmac", 1))
    cv.p(7, 24, "tarmac", 3)
    cv.p(8, 26, "tarmac", 2)
    cv.vline(6, 24, 27, R("cyan", 6))
    cv.vline(9, 24, 27, R("cyan", 5))
    cv.p(6, 25, "cyan", 7)
    cv.hline(6, 9, 29, OUTLINE)

    return cv.im


# ===========================================================================
# 6. cp-ogv2-prop-yatai-ramen-stall.png (48x48)
# ===========================================================================
def gen_yatai_ramen_stall() -> Image.Image:
    """Iconic Kowloon night-market neon ramen yatai food cart with corrugated steel awning,
    glowing red paper lanterns, crimson noren curtains, steaming ramen bowls on wooden
    counter & tiny stools (48x48)."""
    cv = Canvas(48, 48)

    # Grounded nocturnal street shadow (y=45..46)
    cv.hline(3, 44, 45, SHADOW)
    cv.hline(5, 42, 46, OUTLINE)

    # --- Exhaust Pipe & Rising Steam Wisp on Upper-Left Roof (x=6..10, y=1..6) ---
    cv.p(7, 1, "coolwhite", 5)
    cv.p(9, 2, "coolwhite", 6)
    cv.fill_rect(6, 3, 4, 4, OUTLINE)
    cv.fill_rect(7, 3, 2, 3, R("vsteel", 4))
    cv.p(7, 3, "vsteel", 6)

    # --- 3/4 Corrugated Steel Awning Roof (y=4..16, x=2..45) ---
    cv.fill_rect(2, 5, 44, 12, OUTLINE)
    cv.set(2, 5, TRANSPARENT)
    cv.set(45, 5, TRANSPARENT)
    cv.set(3, 5, OUTLINE)
    cv.set(44, 5, OUTLINE)

    # Sloped corrugated metal sheets with 3px rib rhythm + weathered patina
    for x in range(3, 45):
        mod = (x - 3) % 3
        for y in range(6, 15):
            if mod == 0:
                c = R("vsteel", 5 if y <= 8 else 4)
            elif mod == 1:
                c = R("wetslate", 4 if y <= 9 else 3)
            else:
                c = R("vsteel", 2 if y <= 10 else 1)
            cv.set(x, y, c)
    # Horizontal roof purlin seam & weathered rust rivets
    cv.hline(3, 44, 10, R("vsteel", 2))
    for rx in range(5, 44, 6):
        cv.p(rx, 10, "rust", 4)
    # Corrugated front drip-edge teeth (y=15..16)
    for x in range(3, 45):
        cv.set(x, 15, R("vsteel", 5 if (x % 3 == 0) else 3))
        cv.set(x, 16, OUTLINE)

    # Rooftop Neon Ramen Sign Crest mounted center-front (x=15..32, y=2..9)
    cv.fill_rect(15, 2, 18, 8, OUTLINE)
    cv.fill_rect(16, 3, 16, 6, R("ink", 1))
    cv.stroke_rect(16, 3, 16, 6, R("cyan", 5))
    cv.hline(17, 30, 3, R("cyan", 7))
    # Glowing neon ramen bowl & kanji pixels inside crest
    cv.hline(18, 22, 5, R("lantern", 6))
    cv.hline(19, 21, 6, R("lantern", 5))
    cv.p(19, 4, "cyan", 7)
    cv.p(21, 4, "cyan", 6)
    cv.p(25, 5, "magenta", 6)
    cv.p(26, 6, "magenta", 7)
    cv.p(28, 5, "cyan", 7)
    cv.p(29, 6, "cyan", 6)
    # Neon spill onto corrugated roof around crest
    cv.hline(14, 33, 10, R("cyanwash", 4))

    # --- Stall Timber/Steel Frame Posts & Interior Cooking Bay (y=17..30, x=4..43) ---
    cv.fill_rect(4, 17, 40, 14, OUTLINE)
    # Warm dark wood-and-tile interior wall
    cv.fill_rect(6, 17, 36, 13, R("vdarkwood", 1))
    for sx in range(8, 41, 4):
        cv.vline(sx, 17, 29, R("vdarkwood", 2))
    # Outer vertical support posts
    cv.fill_rect(5, 17, 2, 14, R("cedar", 3))
    cv.vline(5, 17, 30, R("cedar", 5))
    cv.fill_rect(41, 17, 2, 14, R("cedar", 2))

    # --- Crimson Noren Curtains (4 split flaps under eaves, y=17..22, x=9..38) ---
    flap_ranges = [(9, 15), (17, 23), (25, 31), (33, 39)]
    for fx0, fx1 in flap_ranges:
        cv.fill_rect(fx0, 17, fx1 - fx0 + 1, 6, R("aka", 3))
        cv.hline(fx0, fx1, 17, R("aka", 2))
        cv.hline(fx0, fx1, 22, R("aka", 5))
        # Crisp white noren kanji / crest strokes on each curtain flap
        mid = (fx0 + fx1) // 2
        cv.hline(mid - 1, mid + 1, 19, R("coolwhite", 6))
        cv.p(mid, 18, "coolwhite", 6)
        cv.p(mid - 1, 20, "coolwhite", 5)
        cv.p(mid + 1, 20, "coolwhite", 5)

    # --- Twin Glowing Red Paper Lanterns (Chochin) at Left & Right Eaves (y=17..25) ---
    for lx in (2, 41):
        cv.fill_rect(lx, 17, 5, 8, OUTLINE)
        cv.hline(lx + 1, lx + 3, 17, R("ink", 1))          # top lacquer cap
        cv.fill_rect(lx + 1, 18, 3, 5, R("lantern", 4))    # red-orange paper body
        cv.hline(lx + 1, lx + 3, 19, R("lantern", 6))
        cv.p(lx + 2, 20, "lantern", 7)                     # bright warm core
        cv.hline(lx + 1, lx + 3, 21, R("red", 5))
        cv.hline(lx + 1, lx + 3, 23, R("ink", 1))          # bottom cap
        cv.p(lx + 2, 24, "brass_gold", 6)                  # tassel
    # Warm lantern radiosity bounce on outer cedar posts
    cv.vline(7, 19, 23, R("scarletwash", 4))
    cv.vline(40, 19, 23, R("scarletwash", 4))

    # --- Interior Broth Cauldron, Noodle Baskets & Stacked Bowls (y=23..29) ---
    # Simmering stainless dashi cauldron (x=9..16, y=24..29)
    cv.p(11, 23, "coolwhite", 6)
    cv.p(14, 23, "coolwhite", 5)
    cv.fill_rect(9, 25, 7, 5, R("vsteel", 4))
    cv.hline(10, 14, 24, R("vsteel", 6))
    cv.vline(10, 25, 29, R("vsteel", 6))
    cv.hline(9, 15, 29, R("lantern", 4))  # burner glow under pot
    # Stacked porcelain bowls & tare jars (x=19..38, y=24..29)
    cv.hline(19, 23, 25, R("coolwhite", 6))
    cv.hline(19, 23, 26, R("vblue", 5))
    cv.hline(19, 23, 27, R("coolwhite", 5))
    cv.hline(20, 22, 28, R("vblue", 3))
    # Glowing menu strips on back right wall
    for mx, mcol in ((27, R("lantern", 5)), (30, R("amber", 6)), (33, R("cyan", 5)), (36, R("coolwhite", 5))):
        cv.vline(mx, 24, 28, mcol)

    # --- 3/4 Wooden Serving Counter with Steaming Ramen Bowls (y=30..42, x=3..44) ---
    cv.fill_rect(3, 30, 42, 13, OUTLINE)
    # Visible 3/4 wood plank counter top (y=30..34, 5px deep!)
    cv.fill_rect(4, 30, 40, 5, R("cedar", 4))
    cv.hline(4, 43, 30, R("cedar", 6))
    cv.hline(4, 43, 34, R("wood", 6))

    # 3 Steaming Ramen Bowls along counter + chopstick caddy + condiment cruets
    for bx in (9, 21, 33):
        # Steam pixel above bowl
        cv.p(bx + 2, 28, "coolwhite", 6)
        cv.p(bx + 1, 29, "coolwhite", 5)
        # Bowl rim, broth, egg/naruto topping & red lacquer base
        cv.hline(bx, bx + 4, 31, R("coolwhite", 6))
        cv.hline(bx + 1, bx + 3, 31, R("amber", 5))
        cv.p(bx + 2, 31, "lantern", 6)
        cv.hline(bx, bx + 4, 32, R("red", 5))
        cv.hline(bx + 1, bx + 3, 33, R("aka", 3))
    # Chopstick caddy (x=16..17) & chili oil jar (x=28..29)
    cv.p(16, 30, "straw", 6)
    cv.p(17, 30, "straw", 5)
    cv.fill_rect(16, 31, 2, 3, R("vdarkwood", 4))
    cv.fill_rect(28, 31, 2, 2, R("red", 6))
    cv.p(28, 30, "vsteel", 6)

    # Cart Front Wood-Slatted Apron + Neon Undercounter Strip + Cart Wheels (y=35..42)
    cv.hline(4, 43, 35, R("cyan", 4))  # subtle cyber alley under-counter LED strip
    cv.fill_rect(5, 36, 38, 6, R("vdarkwood", 2))
    for sx in range(7, 42, 3):
        cv.vline(sx, 36, 41, R("cedar", 3))
    # Dark spoked iron yatai wheels on outer lower corners (x=3..7, x=40..44, y=38..44)
    for wx in (3, 40):
        cv.fill_rect(wx, 38, 5, 7, OUTLINE)
        cv.fill_rect(wx + 1, 39, 3, 5, R("vsteel", 3))
        cv.p(wx + 2, 41, "vsteel", 6)

    # --- 3 Tiny Street Stools in Front of Counter (y=39..45) ---
    for sx in (9, 21, 33):
        cv.fill_rect(sx, 39, 6, 7, OUTLINE)
        # 3/4 padded red-lacquer stool top (y=40..41)
        cv.hline(sx + 1, sx + 4, 40, R("red", 6))
        cv.hline(sx + 1, sx + 4, 41, R("aka", 4))
        # Steel legs + shadow gap underneath (y=42..45)
        cv.fill_rect(sx + 1, 42, 4, 3, SHADOW)
        cv.vline(sx + 1, 42, 44, R("vsteel", 4))
        cv.vline(sx + 4, 42, 44, R("vsteel", 3))
        cv.hline(sx + 1, sx + 4, 43, R("vsteel", 2))

    return cv.im


# ===========================================================================
# 7. cp-ogv2-prop-yatai-takoyaki-stall.png (48x48)
# ===========================================================================
def gen_yatai_takoyaki_stall() -> Image.Image:
    """Neon night-market takoyaki stall with dark purple/magenta striped canopy,
    glowing octopus-emblem fascia sign, sizzling iron griddle plate & condiment bottles (48x48)."""
    cv = Canvas(48, 48)

    # Grounded street shadow (y=45..46)
    cv.hline(3, 44, 45, SHADOW)
    cv.hline(5, 42, 46, OUTLINE)

    # --- 3/4 Dark Purple & Magenta Striped Fabric Canopy (y=5..17, x=2..45) ---
    cv.fill_rect(2, 5, 44, 13, OUTLINE)
    cv.set(2, 5, TRANSPARENT)
    cv.set(45, 5, TRANSPARENT)

    for x in range(3, 45):
        band = ((x - 3) // 4) % 2
        rmp = "neonpurp" if band == 0 else "magenta"
        for y in range(6, 14):
            if y == 6:
                idx = 4 if band == 0 else 5
            elif y <= 9:
                idx = 3 if band == 0 else 4
            elif y <= 12:
                idx = 2 if band == 0 else 3
            else:
                idx = 4 if band == 0 else 5
            cv.p(x, y, rmp, idx)
        # Scalloped valance flaps hanging at y=14..16
        cv.p(x, 14, "ink", 1)
        cv.p(x, 15, rmp, 3 if band == 0 else 4)
        if ((x - 3) % 4) in (0, 3):
            cv.set(x, 16, OUTLINE)
            cv.set(x, 17, OUTLINE_MID)
        else:
            cv.p(x, 16, rmp, 5 if band == 0 else 6)
            cv.set(x, 17, OUTLINE)

    # --- Glowing Octopus-Emblem Fascia Sign Mounted Front-Center (x=12..35, y=1..11) ---
    cv.fill_rect(12, 1, 24, 11, OUTLINE)
    cv.fill_rect(13, 2, 22, 9, R("ink", 1))
    cv.stroke_rect(13, 2, 22, 9, R("cyan", 5))
    cv.hline(14, 33, 2, R("cyan", 7))

    # Glowing Pixel Octopus Emblem in center (x=18..29, y=3..9)
    # Round octopus dome head (x=21..26, y=3..6)
    cv.hline(22, 25, 3, R("magenta", 7))
    cv.fill_rect(21, 4, 6, 3, R("crimson", 5))
    cv.hline(22, 25, 4, R("magenta", 6))
    # Bright cyan cyber-eyes + siphon mouth + outer tentacle roots
    cv.p(22, 5, "cyan", 7)
    cv.p(25, 5, "cyan", 7)
    cv.hline(23, 24, 6, R("lantern", 6))
    cv.p(20, 6, "crimson", 5)
    cv.p(27, 6, "crimson", 5)
    # 4 Curling glowing tentacles spreading across y=7..9 (x=18..29)
    for tx in (19, 22, 25, 28):
        cv.p(tx, 7, "crimson", 6)
        cv.p(tx, 8, "magenta", 6)
    cv.p(18, 9, "magenta", 5)
    cv.p(21, 9, "magenta", 5)
    cv.p(26, 9, "magenta", 5)
    cv.p(29, 9, "magenta", 5)
    # Flanking cyan neon katakana ticks ("タコ") on left & right of emblem
    cv.vline(15, 4, 7, R("cyan", 6))
    cv.p(16, 4, "cyan", 7)
    cv.p(16, 6, "cyan", 6)
    cv.hline(31, 32, 4, R("cyan", 7))
    cv.vline(32, 4, 7, R("cyan", 6))
    cv.hline(31, 32, 7, R("cyan", 6))

    # --- Interior Stall Bay & Hanging Magenta/Lantern Globes (y=18..29, x=4..43) ---
    cv.fill_rect(4, 18, 40, 12, OUTLINE)
    cv.fill_rect(6, 18, 36, 11, R("wetslate", 1))
    for sx in range(9, 40, 5):
        cv.vline(sx, 18, 28, R("wetslate", 2))
    cv.hline(7, 40, 18, R("pinkwash", 3))
    cv.fill_rect(5, 18, 2, 12, R("vsteel", 3))
    cv.fill_rect(41, 18, 2, 12, R("vsteel", 2))

    # Hanging neon festival lanterns left & right (x=7..10, x=37..40, y=18..23)
    for lx in (7, 37):
        cv.fill_rect(lx, 19, 4, 4, R("magenta", 5))
        cv.hline(lx + 1, lx + 2, 18, R("ink", 0))
        cv.hline(lx + 1, lx + 2, 20, R("magenta", 7))
        cv.hline(lx + 1, lx + 2, 23, R("ink", 0))

    # Back prep shelf (y=26) + stacked wooden fune boat trays + bamboo pick jar + stainless batter pitcher + neon menu
    cv.hline(12, 35, 26, R("vsteel", 4))
    cv.fill_rect(13, 22, 6, 4, R("straw", 4))
    cv.hline(13, 18, 22, R("straw", 6))
    cv.hline(13, 18, 24, R("straw", 5))
    # Stainless batter pouring kettle (x=21..24, y=21..25)
    cv.fill_rect(21, 21, 4, 5, R("coolwhite", 5))
    cv.vline(21, 21, 25, R("coolwhite", 7))
    cv.p(20, 22, "coolwhite", 6)  # spout
    cv.hline(21, 24, 20, R("vsteel", 5))
    # Glowing neon menu placard on back right (x=27..35, y=19..25)
    cv.fill_rect(27, 19, 8, 6, OUTLINE)
    cv.fill_rect(28, 20, 6, 4, R("neonpurp", 2))
    cv.hline(29, 33, 21, R("cyan", 6))
    cv.hline(29, 32, 23, R("magenta", 6))

    # --- 3/4 Counter with Sizzling Iron Griddle Plate & Condiment Bottles (y=29..44, x=3..44) ---
    cv.fill_rect(3, 29, 42, 16, OUTLINE)
    # Visible 3/4 steel & wood counter top surface (y=30..35)
    cv.fill_rect(4, 30, 40, 6, R("vsteel", 3))
    cv.hline(4, 43, 30, R("vsteel", 5))
    cv.hline(4, 43, 35, R("vsteel", 5))

    # Sizzling Cast-Iron Takoyaki Mold Griddle Plate (x=7..27, y=30..34)
    # Rising sizzle steam wisps above griddle
    cv.p(11, 27, "coolwhite", 6)
    cv.p(17, 28, "coolwhite", 5)
    cv.p(23, 27, "coolwhite", 6)
    cv.fill_rect(7, 30, 21, 5, OUTLINE)
    cv.fill_rect(8, 31, 19, 3, R("ink", 1))
    # 2 rows x 6 columns of golden-brown round takoyaki balls sizzling in iron wells!
    for col_i, gx in enumerate(range(9, 26, 3)):
        cv.p(gx, 31, "amber", 6)
        cv.p(gx + 1, 31, "copper_patina", 5)
        cv.p(gx, 33, "amber", 5 if col_i % 2 == 0 else 6)
        cv.p(gx + 1, 33, "copper_patina", 4)
    # Glowing blue-cyan gas burner peep-slit along griddle base (y=34)
    for gx in range(9, 26, 4):
        cv.p(gx, 34, "cyan", 6)
        cv.p(gx + 1, 34, "lantern", 5)

    # Served Takoyaki Boat Tray + Squeeze Condiment Bottles on Right Counter (x=29..42, y=28..34)
    # Wooden boat tray with 3 sauced takoyaki balls (x=29..34, y=32..34)
    cv.fill_rect(29, 32, 6, 2, R("straw", 5))
    cv.p(30, 31, "amber", 6)
    cv.p(32, 31, "red", 5)
    cv.p(33, 31, "cream", 6)
    # 3 Distinct Squeeze Condiment Bottles: Red Sauce (x=36..37), Cream Mayo (x=38..39), Green Aonori (x=40..41)
    cv.p(36, 29, "red", 6)
    cv.fill_rect(36, 30, 2, 4, R("red", 4))
    cv.p(38, 29, "cream", 7)
    cv.fill_rect(38, 30, 2, 4, R("cream", 5))
    cv.p(40, 30, "midori", 6)
    cv.fill_rect(40, 31, 2, 3, R("midori", 4))

    # Stall Front Banner Skirt in Deep Purple/Slate with Glowing Magenta Wave Trim (y=36..43)
    cv.fill_rect(4, 36, 40, 8, R("neonpurp", 1))
    cv.hline(4, 43, 36, OUTLINE)
    # Left & Right steel corner guards + gas cylinder on left (x=4..7, y=37..43)
    cv.fill_rect(4, 37, 4, 6, R("vsteel", 3))
    cv.vline(5, 37, 42, R("vsteel", 5))
    cv.p(5, 37, "red", 5)  # pressure valve
    # Decorative neon wave & cyan border across front skirt (x=9..42, y=37..42)
    cv.stroke_rect(9, 37, 33, 6, R("neonpurp", 3))
    for wx in range(11, 41):
        wy = 39 if ((wx // 3) % 2 == 0) else 40
        cv.p(wx, wy, "magenta", 6)
        cv.p(wx, wy + 1, "cyan", 4)
    # Caster wheels at base (y=44)
    for cx in (6, 15, 32, 41):
        cv.fill_rect(cx, 43, 3, 2, R("vsteel", 4))

    return cv.im


# ===========================================================================
# 8. cp-ogv2-prop-yatai-drink-bar.png (48x48)
# ===========================================================================
def gen_yatai_drink_bar() -> Image.Image:
    """Cyber alley glowing synth-drink bar kiosk with electric cyan/magenta backlit
    bottle shelves, metal shutter canopy, and neon cup dispensers (48x48)."""
    cv = Canvas(48, 48)

    # Grounded alley shadow + neon bar kick-spill (y=45..46)
    cv.hline(3, 44, 45, SHADOW)
    cv.hline(5, 42, 46, OUTLINE)
    cv.hline(10, 23, 45, R("cyanwash", 2))
    cv.hline(24, 37, 45, R("pinkwash", 2))

    # --- 3/4 Industrial Metal Canopy & Rolled-Up Shutter Valance (y=3..16, x=2..45) ---
    cv.fill_rect(2, 4, 44, 13, OUTLINE)
    cv.set(2, 4, TRANSPARENT)
    cv.set(45, 4, TRANSPARENT)
    # Visible 3/4 sloped dark wet-slate metal roof plane (y=5..10)
    cv.fill_rect(3, 5, 42, 6, R("wetslate", 3))
    cv.hline(4, 43, 5, R("vsteel", 5))
    for sx in range(8, 42, 7):
        cv.vline(sx, 5, 10, R("vsteel", 4))
        cv.vline(sx + 1, 5, 10, R("wetslate", 1))
    # Rooftop chiller unit on upper-left (x=6..15, y=3..7)
    cv.fill_rect(6, 3, 10, 5, OUTLINE)
    cv.fill_rect(7, 4, 8, 3, R("vsteel", 3))
    cv.hline(8, 13, 4, R("vsteel", 5))
    cv.p(8, 5, "ink", 0)
    cv.p(10, 5, "ink", 0)
    cv.p(13, 5, "cyan", 5)

    # Rooftop Neon Synth-Cocktail Sign on upper-right (x=25..41, y=1..8)
    cv.fill_rect(25, 1, 17, 8, OUTLINE)
    cv.fill_rect(26, 2, 15, 6, R("ink", 1))
    cv.stroke_rect(26, 2, 15, 6, R("magenta", 5))
    # Glowing cyan cocktail glass + magenta straw + text pips
    cv.hline(28, 32, 4, R("cyan", 7))
    cv.hline(29, 31, 5, R("cyan", 5))
    cv.p(30, 6, "cyan", 6)
    cv.p(32, 3, "magenta", 7)  # angled neon straw
    cv.hline(35, 38, 4, R("magenta", 6))
    cv.hline(35, 39, 6, R("cyan", 6))

    # Ribbed Horizontal Metal Security Shutter Canopy Valance (y=11..16, x=3..44)
    cv.fill_rect(3, 11, 42, 5, R("vsteel", 2))
    for sy in (11, 13, 15):
        cv.hline(3, 44, sy, R("vsteel", 4))
    for sy in (12, 14):
        cv.hline(3, 44, sy, OUTLINE_MID)
    # Cyan & magenta under-shutter LED wash tube
    cv.hline(5, 24, 16, R("cyan", 5))
    cv.hline(25, 42, 16, R("magenta", 5))

    # --- Backlit Cyan/Magenta Bottle Shelves & Neon Cup Dispensers (y=17..29, x=4..43) ---
    cv.fill_rect(4, 17, 40, 13, OUTLINE)
    cv.fill_rect(5, 17, 2, 13, R("vsteel", 3))
    cv.fill_rect(41, 17, 2, 13, R("vsteel", 2))
    cv.fill_rect(7, 17, 34, 12, R("ink", 1))

    # Left-Center: Twin Backlit Acrylic Bottle Shelves (x=8..30, y=18..28)
    # Upper Shelf: Electric CYAN backlit panel (y=18..22)
    cv.fill_rect(8, 18, 23, 4, R("cyan", 2))
    cv.hline(8, 30, 18, R("cyan", 5))
    upper_bottles = [(9, "magenta"), (12, "cyan"), (15, "cyberlime"), (18, "holoblue"), (21, "crimson"), (24, "cyan"), (27, "neonpurp")]
    for bx, brmp in upper_bottles:
        cv.p(bx, 18, "coolwhite", 7)
        cv.fill_rect(bx, 19, 2, 3, R(brmp, 5))
        cv.p(bx, 20, brmp, 7)
    cv.hline(8, 30, 22, R("vsteel", 5))  # middle chrome shelf

    # Lower Shelf: Electric MAGENTA backlit panel (y=23..27)
    cv.fill_rect(8, 23, 23, 5, R("magenta", 2))
    cv.hline(8, 30, 23, R("magenta", 5))
    lower_bottles = [(9, "cyan"), (12, "emerald"), (15, "magenta"), (18, "amber"), (21, "cyan"), (24, "cyberlime"), (27, "holoblue")]
    for bx, brmp in lower_bottles:
        cv.p(bx, 23, brmp, 7)
        cv.fill_rect(bx, 24, 2, 3, R(brmp, 5))
        cv.p(bx + 1, 25, "coolwhite", 6)
    cv.hline(8, 30, 28, R("vsteel", 4))

    # Right Bay: Twin Vertical Neon Cup Dispensers & Cryo-Tap Nozzles (x=32..40, y=18..28)
    cv.fill_rect(32, 18, 9, 11, R("vsteel", 1))
    # Tube 1: Glowing Cyan Cup Dispenser Stack (x=33..35, y=18..25)
    cv.fill_rect(33, 18, 3, 8, R("cyan", 3))
    for cy in (19, 21, 23):
        cv.hline(33, 35, cy, R("cyan", 7))
        cv.p(34, cy + 1, "cyan", 5)
    cv.p(34, 26, "vsteel", 6)  # dispenser nozzle
    cv.p(34, 27, "cyan", 6)
    # Tube 2: Glowing Magenta Cup Dispenser Stack (x=37..39, y=18..25)
    cv.fill_rect(37, 18, 3, 8, R("magenta", 3))
    for cy in (19, 21, 23):
        cv.hline(37, 39, cy, R("magenta", 7))
        cv.p(38, cy + 1, "magenta", 5)
    cv.p(38, 26, "vsteel", 6)
    cv.p(38, 27, "magenta", 6)

    # --- 3/4 Illuminated Synth-Bar Counter & Chrome Barstools (y=29..45, x=3..44) ---
    cv.fill_rect(3, 29, 42, 15, OUTLINE)
    # Glossy dark glass/slate 3/4 counter top (y=30..34)
    cv.fill_rect(4, 30, 40, 5, R("vglass", 2))
    cv.hline(4, 43, 30, R("vglass", 5))
    # Neon front acrylic counter lip (y=34)
    cv.hline(4, 23, 34, R("cyan", 6))
    cv.hline(24, 43, 34, R("magenta", 6))

    # Served glowing neon synth-drinks + chrome shaker on counter top
    # Drink 1 (x=9..10, cyan fizz)
    cv.fill_rect(9, 31, 2, 2, R("cyan", 6))
    cv.p(10, 30, "magenta", 6)
    # Chrome synth-tap & shaker (x=17..20)
    cv.fill_rect(17, 29, 3, 4, R("vsteel", 5))
    cv.p(18, 29, "coolwhite", 7)
    # Drink 2 (x=25..26, magenta boba)
    cv.fill_rect(25, 31, 2, 2, R("magenta", 6))
    cv.p(25, 30, "cyan", 7)
    # Drink 3 (x=35..36, cyberlime tonic)
    cv.fill_rect(35, 31, 2, 2, R("cyberlime", 6))
    cv.p(36, 30, "coolwhite", 7)

    # Front brushed gunmetal bar facade with vertical neon equalizer light slits (y=35..43)
    cv.fill_rect(4, 35, 40, 8, R("wetslate", 2))
    cv.hline(4, 43, 35, OUTLINE)
    eq_bars = [
        (7, 37, 41, "cyan"),
        (10, 38, 41, "cyan"),
        (19, 36, 41, "cyan"),
        (23, 37, 41, "holoblue"),
        (27, 36, 41, "magenta"),
        (37, 38, 41, "magenta"),
        (40, 37, 41, "magenta"),
    ]
    for ex, ey0, ey1, ermp in eq_bars:
        cv.vline(ex, ey0, ey1, R(ermp, 5))
        cv.p(ex, ey0, ermp, 7)
    # Chrome footrail along y=42
    cv.hline(5, 42, 42, R("vsteel", 5))

    # Twin Futuristic Neon-Rimmed Chrome Barstools in Front (x=11..16, x=30..35, y=38..45)
    for sx, srmp in ((11, "cyan"), (30, "magenta")):
        cv.fill_rect(sx, 38, 6, 3, OUTLINE)
        cv.hline(sx + 1, sx + 4, 39, R("vsteel", 5))
        cv.hline(sx + 1, sx + 4, 40, R(srmp, 6))  # glowing neon seat ring
        cv.fill_rect(sx + 1, 41, 4, 3, OUTLINE)
        cv.fill_rect(sx + 2, 41, 2, 3, R("vsteel", 4))
        cv.hline(sx + 1, sx + 4, 44, R("vsteel", 5))
        cv.set(sx, 44, OUTLINE)
        cv.set(sx + 5, 44, OUTLINE)
        cv.hline(sx + 1, sx + 4, 45, OUTLINE)

    return cv.im


# ===========================================================================
# 9. cp-ogv2-prop-newsstand-kiosk.png (48x48)
# ===========================================================================
def gen_newsstand_kiosk() -> Image.Image:
    """Compact cyberpunk corner newsstand & holo-zine kiosk with angled dark metal roof,
    cyan neon header bar, glowing magazine racks & display counter (48x48)."""
    cv = Canvas(48, 48)

    # Grounded kiosk base shadow (y=45..46)
    cv.hline(2, 45, 45, SHADOW)
    cv.hline(4, 43, 46, OUTLINE)

    # --- Rooftop Data-Feed Mini Satellite Dish on Upper-Left (x=6..11, y=1..5) ---
    cv.fill_rect(6, 2, 5, 4, OUTLINE)
    cv.fill_rect(7, 2, 3, 3, R("vsteel", 5))
    cv.p(9, 1, "cyan", 6)
    cv.p(8, 3, "vsteel", 6)

    # --- 3/4 Angled Dark Metal Overhang Roof (y=4..11, x=2..45) ---
    cv.fill_rect(2, 4, 44, 8, OUTLINE)
    cv.set(2, 4, TRANSPARENT)
    cv.set(45, 4, TRANSPARENT)
    cv.fill_rect(3, 5, 42, 6, R("ibushi", 3))
    cv.hline(4, 43, 5, R("ibushi", 5))
    cv.hline(3, 44, 10, R("vsteel", 5))
    # Standing-seam angled metal roof ribs
    for rx in range(6, 43, 6):
        cv.vline(rx, 5, 10, R("ibushi", 5))
        cv.vline(rx + 1, 5, 10, R("ibushi", 1))

    # --- Full-Width Glowing Cyan Neon Header Bar (y=11..16, x=2..45) ---
    cv.fill_rect(2, 11, 44, 6, OUTLINE)
    cv.fill_rect(3, 12, 32, 4, R("cyan", 1))
    cv.hline(3, 34, 12, R("cyan", 5))
    cv.hline(3, 34, 15, R("cyan", 4))
    # Bright cyan pixel ticker text ("NEWS // HOLO-ZINE") across x=5..33
    ticker_runs = [(5, 7), (9, 11), (13, 16), (19, 19), (21, 21), (24, 26), (28, 30), (32, 33)]
    for tx0, tx1 in ticker_runs:
        cv.hline(tx0, tx1, 13, R("cyan", 7))
        cv.p(tx0, 14, "cyan", 6)
        if tx1 > tx0:
            cv.p(tx1, 14, "cyan", 5)
    # Magenta "24H" neon badge on right end of header (x=35..44, y=12..15)
    cv.vline(35, 12, 15, OUTLINE)
    cv.fill_rect(36, 12, 9, 4, R("magenta", 2))
    cv.hline(36, 44, 12, R("magenta", 5))
    cv.hline(36, 44, 15, R("magenta", 4))
    cv.p(38, 13, "magenta", 7)
    cv.p(38, 14, "magenta", 6)
    cv.p(40, 13, "magenta", 7)
    cv.p(41, 14, "magenta", 6)
    cv.p(43, 13, "magenta", 7)
    cv.p(43, 14, "magenta", 6)

    # --- Flanking Glowing Magazine Racks & Central Kiosk Bay (y=17..31, x=3..44) ---
    cv.fill_rect(3, 17, 42, 15, OUTLINE)

    # Left & Right Stepped Holo-Magazine Wing Racks (x=4..14 and x=33..43, y=17..31)
    left_covers = [
        (18, [("cyan", 5), ("magenta", 5), ("holoblue", 5)]),
        (23, [("crimson", 5), ("cyberlime", 5), ("neonpurp", 5)]),
        (28, [("amber", 5), ("cyan", 6), ("magenta", 5)]),
    ]
    right_covers = [
        (18, [("magenta", 5), ("cyan", 5), ("neonpurp", 5)]),
        (23, [("holoblue", 5), ("lantern", 5), ("cyan", 6)]),
        (28, [("cyberlime", 5), ("crimson", 5), ("holoblue", 5)]),
    ]
    for wx0, tiers in ((4, left_covers), (33, right_covers)):
        cv.fill_rect(wx0, 17, 11, 14, R("wetslate", 2))
        for ty, cols in tiers:
            for ci, (crmp, cidx) in enumerate(cols):
                cx = wx0 + 1 + ci * 3
                cv.fill_rect(cx, ty, 3, 4, R(crmp, cidx))
                cv.hline(cx, cx + 2, ty, R("coolwhite", 6))  # zine title masthead
                cv.p(cx + 1, ty + 2, crmp, min(7, cidx + 2))
            # Chrome wire magazine retaining bar across bottom of each tier
            cv.hline(wx0, wx0 + 10, ty + 3, R("vsteel", 5))

    # Center Kiosk Interior Service Window (x=15..32, y=17..31)
    cv.stroke_rect(15, 17, 18, 15, OUTLINE)
    cv.fill_rect(16, 18, 16, 13, R("ink", 1))
    cv.hline(16, 31, 18, R("cyanwash", 4))  # top window light tube
    # Hanging blister-packed datashards & sim-cards on left wall (x=17..23, y=19..26)
    for dx, drmp in ((17, "cyan"), (20, "emerald"), (22, "magenta")):
        cv.fill_rect(dx, 20, 2, 3, R(drmp, 5))
        cv.p(dx, 19, "vsteel", 5)
        cv.fill_rect(dx, 24, 2, 3, R("holoblue" if dx == 20 else drmp, 4))
    # Mini live-news CRT monitor on back right wall (x=25..30, y=20..25)
    cv.fill_rect(25, 20, 6, 6, OUTLINE)
    cv.fill_rect(26, 21, 4, 4, R("holoblue", 3))
    cv.hline(26, 29, 21, R("cyan", 7))
    cv.hline(26, 28, 23, R("magenta", 5))
    # Glass transaction aperture reflection
    cv.p(17, 27, "vglass", 6)
    cv.p(18, 28, "vglass", 5)

    # --- 3/4 Display Counter & Illuminated Lower Holo-Zine Showcase (y=31..45, x=3..44) ---
    cv.fill_rect(3, 31, 42, 14, OUTLINE)
    # Visible 3/4 counter deck (y=32..35)
    cv.fill_rect(4, 32, 40, 4, R("vsteel", 4))
    cv.hline(4, 43, 32, R("vsteel", 6))
    cv.hline(4, 43, 35, R("wetslate", 5))

    # Stacked holo-newspapers, cred-tap pad & snack/chip display trays on counter
    # Newspaper stack 1 (x=6..11, y=32..34)
    cv.fill_rect(6, 32, 6, 3, R("coolwhite", 5))
    cv.hline(7, 10, 33, R("cyan", 5))
    # Center credchip payment terminal (x=22..25, y=32..34)
    cv.fill_rect(22, 32, 4, 3, R("ink", 1))
    cv.p(23, 33, "emerald", 6)
    cv.p(24, 33, "cyan", 6)
    # Newspaper / holo-tabloid stack 2 (x=35..40, y=32..34)
    cv.fill_rect(35, 32, 6, 3, R("coolwhite", 5))
    cv.hline(36, 39, 33, R("magenta", 5))

    # Lower Armored Kiosk Base + Illuminated Center Poster/Zine Lightbox (y=36..44)
    cv.fill_rect(4, 36, 40, 8, R("wetslate", 2))
    cv.hline(4, 43, 36, OUTLINE)
    # Left & Right ribbed steel kick panels (x=5..13, x=34..42)
    for px0 in (5, 34):
        cv.fill_rect(px0, 37, 9, 6, R("vsteel", 2))
        cv.hline(px0, px0 + 8, 37, R("vsteel", 4))
        cv.hline(px0 + 1, px0 + 7, 39, OUTLINE_MID)
        cv.hline(px0 + 1, px0 + 7, 41, OUTLINE_MID)
    # Center Illuminated Glass Poster / Holo-Zine Showcase (x=15..32, y=37..43)
    cv.fill_rect(15, 37, 18, 6, OUTLINE)
    cv.fill_rect(16, 38, 7, 4, R("cyan", 3))
    cv.hline(17, 21, 38, R("cyan", 7))
    cv.hline(17, 20, 40, R("holoblue", 6))
    cv.fill_rect(25, 38, 6, 4, R("magenta", 3))
    cv.hline(26, 29, 38, R("magenta", 7))
    cv.hline(26, 29, 40, R("neonpurp", 6))
    cv.hline(4, 43, 44, OUTLINE)

    return cv.im


# ===========================================================================
# 10. cp-ogv2-prop-arcade-duo-outdoor.png (32x48)
# ===========================================================================
def gen_arcade_duo_outdoor() -> Image.Image:
    """Weather-hooded outdoor street cyber-arcade cabinet pair with bright cyan/magenta
    CRT displays, coin slots & illuminated joysticks (32x48)."""
    cv = Canvas(32, 48)

    # Grounded tarmac shadow + twin CRT floor glow (y=45..46)
    cv.hline(2, 29, 45, SHADOW)
    cv.hline(4, 27, 46, OUTLINE)
    cv.hline(4, 14, 45, R("cyanwash", 2))
    cv.hline(17, 27, 45, R("pinkwash", 2))

    # --- Shared 3/4 Sloped Corrugated Weather Rain-Hood (y=2..11, x=1..30) ---
    cv.fill_rect(1, 2, 30, 10, OUTLINE)
    cv.set(1, 2, TRANSPARENT)
    cv.set(30, 2, TRANSPARENT)
    # Visible 3/4 ribbed steel canopy top (y=3..8)
    for x in range(2, 30):
        rib = (x - 2) % 3
        for y in range(3, 9):
            if rib == 0:
                cv.p(x, y, "vsteel", 5 if y <= 5 else 4)
            elif rib == 1:
                cv.p(x, y, "wetslate", 4 if y <= 5 else 3)
            else:
                cv.p(x, y, "vsteel", 2)
    # Front rain-gutter lip & neon under-hood bounce (y=9..10)
    cv.hline(2, 29, 9, R("vsteel", 6))
    cv.hline(2, 15, 10, R("cyanwash", 4))
    cv.hline(16, 29, 10, R("pinkwash", 4))

    # --- Twin Side-by-Side 3/4 Arcade Cabinets (x=2..15 Left, x=16..29 Right, y=11..44) ---
    cv.fill_rect(2, 11, 28, 34, OUTLINE)
    # Outer rain-hood steel cheek shields flanking upper marquees (y=11..16)
    cv.fill_rect(1, 11, 2, 6, OUTLINE)
    cv.vline(2, 11, 15, R("vsteel", 4))
    cv.fill_rect(29, 11, 2, 6, OUTLINE)
    cv.vline(29, 11, 15, R("vsteel", 3))
    # Left cabinet dark-navy housing (x=3..14) & Right cabinet dark-violet housing (x=17..28)
    cv.fill_rect(3, 12, 12, 32, R("navy", 2))
    cv.vline(3, 12, 43, R("navy", 4))
    cv.fill_rect(17, 12, 12, 32, R("vkawara", 2))
    cv.vline(28, 12, 43, R("vkawara", 1))
    # Crisp 2px center cabinet divider seam (x=15..16)
    cv.vline(15, 11, 44, OUTLINE)
    cv.vline(16, 11, 44, OUTLINE_MID)

    # Illuminated Marquee Headers (y=12..15)
    # Left Cyan Marquee
    cv.fill_rect(4, 12, 10, 4, OUTLINE)
    cv.fill_rect(5, 13, 8, 2, R("cyan", 5))
    cv.hline(6, 11, 13, R("cyan", 7))
    cv.p(8, 14, "magenta", 6)
    # Right Magenta Marquee
    cv.fill_rect(18, 12, 10, 4, OUTLINE)
    cv.fill_rect(19, 13, 8, 2, R("magenta", 5))
    cv.hline(20, 25, 13, R("magenta", 7))
    cv.p(22, 14, "cyan", 6)

    # Recessed Angled CRT Displays (y=17..26)
    # Left Cabinet: Electric Cyan/Holoblue Cyber-Shooter CRT (x=4..13, y=17..26)
    cv.fill_rect(4, 17, 10, 10, OUTLINE)
    cv.fill_rect(5, 18, 8, 8, R("holoblue", 1))
    cv.hline(5, 12, 18, R("cyan", 5))       # HUD score bar
    cv.hline(5, 12, 24, R("cyan", 4))       # horizon wireframe grid
    cv.p(8, 22, "cyan", 7)                  # player ship sprite
    cv.p(9, 22, "cyan", 6)
    cv.p(8, 20, "magenta", 6)               # enemy laser/target
    cv.p(11, 21, "cyberlime", 6)
    cv.p(5, 19, "vglass", 7)                # CRT corner specular

    # Right Cabinet: Vivid Magenta/Neonpurp Street-Brawler CRT (x=18..27, y=17..26)
    cv.fill_rect(18, 17, 10, 10, OUTLINE)
    cv.fill_rect(19, 18, 8, 8, R("neonpurp", 1))
    cv.hline(19, 21, 18, R("cyberlime", 6))  # P1 health bar
    cv.hline(24, 26, 18, R("amber", 6))      # P2 health bar
    cv.hline(19, 26, 24, R("magenta", 4))    # arena floor
    cv.vline(21, 21, 23, R("cyan", 7))       # fighter 1
    cv.vline(24, 21, 23, R("magenta", 7))    # fighter 2
    cv.p(22, 22, "coolwhite", 7)             # hit spark!
    cv.p(19, 19, "vglass", 7)

    # Protruding 3/4 Sloped Control Decks with Illuminated Joysticks & Buttons (y=27..32)
    # Jutting 1px wider (x=2..14 and x=17..29) to emphasize 3/4 shelf projection
    cv.fill_rect(2, 27, 13, 6, OUTLINE)
    cv.fill_rect(3, 28, 11, 3, R("vsteel", 3))
    cv.hline(3, 13, 31, R("vsteel", 5))
    # Left illuminated magenta joystick + cyan/lime buttons
    cv.p(5, 29, "vsteel", 2)
    cv.p(5, 28, "magenta", 7)
    cv.p(8, 29, "cyan", 7)
    cv.p(10, 29, "cyberlime", 6)
    cv.p(12, 30, "cyan", 6)

    cv.fill_rect(17, 27, 13, 6, OUTLINE)
    cv.fill_rect(18, 28, 11, 3, R("vsteel", 3))
    cv.hline(18, 28, 31, R("vsteel", 5))
    # Right illuminated cyan joystick + magenta/red buttons
    cv.p(20, 29, "vsteel", 2)
    cv.p(20, 28, "cyan", 7)
    cv.p(23, 29, "magenta", 7)
    cv.p(25, 29, "lantern", 6)
    cv.p(27, 30, "magenta", 6)

    # Lower Cabinet Fronts & Steel Coin-Slot Doors (y=33..43)
    for dx0, accent_rmp in ((5, "cyan"), (19, "magenta")):
        cv.fill_rect(dx0, 34, 8, 9, OUTLINE)
        cv.fill_rect(dx0 + 1, 35, 6, 7, R("vsteel", 2))
        cv.hline(dx0 + 1, dx0 + 6, 35, R("vsteel", 4))
        # Twin glowing red coin-return slots + credchip tap bar
        cv.p(dx0 + 2, 37, "lantern", 6)
        cv.p(dx0 + 5, 37, "lantern", 6)
        cv.p(dx0 + 2, 38, "red", 4)
        cv.p(dx0 + 5, 38, "red", 4)
        cv.hline(dx0 + 2, dx0 + 5, 40, R(accent_rmp, 5))

    return cv.im


# ===========================================================================
# 11. cp-ogv2-prop-data-terminal-booth.png (32x48)
# ===========================================================================
def gen_data_terminal_booth() -> Image.Image:
    """Futuristic soundproof acrylic-and-gunmetal public net-access terminal booth
    with glowing cyan holo-screen & angled rain hood (32x48)."""
    cv = Canvas(32, 48)

    # Grounded shadow + cyan terminal floor bounce (y=45..46)
    cv.hline(3, 28, 45, SHADOW)
    cv.hline(5, 26, 46, OUTLINE)
    cv.hline(10, 21, 46, R("cyanwash", 2))

    # --- Rooftop Net-Link Transceiver Fin (x=14..17, y=1..3) ---
    cv.fill_rect(14, 1, 4, 3, OUTLINE)
    cv.hline(15, 16, 2, R("vsteel", 5))
    cv.p(15, 1, "cyan", 7)

    # --- 3/4 Angled Gunmetal Rain Hood & Neon NET Header (y=3..12, x=3..28) ---
    draw_box_3d(cv, 3, 3, 26, 6, 4, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Angled rain-drain grooves on 3/4 top hood plane
    for gx in (7, 12, 19, 24):
        cv.vline(gx, 4, 7, R("vsteel", 2))
    # Glowing cyan NET-ACCESS header strip on hood fascia (x=6..25, y=9..11)
    cv.fill_rect(6, 9, 20, 3, OUTLINE)
    cv.hline(7, 24, 10, R("cyan", 6))
    cv.p(9, 10, "cyan", 7)
    cv.p(12, 10, "cyan", 7)
    cv.p(16, 10, "magenta", 6)
    cv.p(20, 10, "cyan", 7)
    cv.p(22, 10, "cyan", 7)

    # --- Soundproof Acrylic-and-Gunmetal Acoustic Booth Shell (y=12..35, x=3..28) ---
    cv.fill_rect(3, 12, 26, 24, OUTLINE)
    # Outer brushed gunmetal structural pillars (x=4..5 and x=26..27)
    cv.fill_rect(4, 13, 2, 22, R("vsteel", 4))
    cv.vline(4, 13, 34, R("vsteel", 5))
    cv.fill_rect(26, 13, 2, 22, R("vsteel", 2))
    for by in (15, 23, 31):
        cv.p(4, by, "vsteel", 6)
        cv.p(27, by, "vsteel", 4)

    # Translucent Curved Soundproof Blue-Acrylic Acoustic Side Wings (x=6..9 and x=22..25)
    cv.fill_rect(6, 13, 4, 21, R("vglass", 2))
    cv.vline(6, 13, 33, R("vglass", 5))
    cv.vline(7, 14, 32, R("vglass", 6))  # crisp vertical acrylic specular edge
    cv.vline(9, 13, 33, R("cyanwash", 4))
    for gy in (19, 25):
        cv.hline(6, 9, gy, R("vglass", 3))

    cv.fill_rect(22, 13, 4, 21, R("vglass", 2))
    cv.vline(25, 13, 33, R("vglass", 4))
    cv.vline(24, 14, 32, R("vglass", 6))
    cv.vline(22, 13, 33, R("cyanwash", 4))
    for gy in (19, 25):
        cv.hline(22, 25, gy, R("vglass", 3))

    # --- Recessed Acoustic Interior & Glowing Cyan Holo-Screen (x=10..21, y=13..33) ---
    cv.fill_rect(10, 13, 12, 21, R("ink", 1))
    # Acoustic foam hex-baffle texture dots on dark interior wall
    for ay in (14, 26):
        for ax in range(11, 21, 2):
            cv.p(ax, ay, "wetslate", 2)

    # Floating Glowing Cyan Holo-Screen (x=10..21, y=15..24)
    cv.fill_rect(10, 15, 12, 10, R("holoblue", 1))
    cv.stroke_rect(10, 15, 12, 10, R("cyan", 5))
    cv.hline(11, 20, 15, R("cyan", 7))
    # Crisp holo UI: wireframe node icon + data lines + prompt cursor
    cv.fill_rect(12, 17, 3, 3, R("cyan", 6))
    cv.p(13, 18, "cyan", 7)
    cv.hline(16, 19, 17, R("cyan", 6))
    cv.hline(16, 18, 19, R("holoblue", 6))
    cv.hline(12, 19, 21, R("cyan", 5))
    cv.hline(12, 16, 22, R("cyan", 7))
    cv.p(18, 22, "magenta", 6)  # active net-jack status indicator

    # Neural-jack coiled cord on left (x=10..11, y=25..28) & biometric cred-pad on right (x=19..20)
    cv.vline(11, 25, 28, R("vsteel", 4))
    cv.p(11, 26, "cyan", 6)
    cv.fill_rect(19, 25, 2, 3, R("vsteel", 3))
    cv.p(19, 26, "emerald", 6)

    # 3/4 Angled Cyber-Deck Keyboard Shelf (x=9..22, y=28..32)
    cv.fill_rect(9, 28, 14, 5, OUTLINE)
    cv.fill_rect(10, 29, 12, 2, R("vsteel", 3))
    # Backlit cyan key matrix
    for kx in range(11, 21, 2):
        cv.p(kx, 29, "cyan", 6)
        cv.p(kx + 1, 30, "cyan", 4)
    cv.hline(10, 21, 31, R("vsteel", 5))

    # --- Lower Armored Conduit Pedestal & Gridded Booth Floor Plate (y=35..44) ---
    # Side acoustic skirts tapering to floor plate
    cv.fill_rect(4, 35, 3, 8, OUTLINE)
    cv.vline(5, 35, 42, R("vsteel", 3))
    cv.fill_rect(25, 35, 3, 8, OUTLINE)
    cv.vline(26, 35, 42, R("vsteel", 2))

    # Central armored fiber-conduit pedestal column (x=11..20, y=34..42)
    cv.fill_rect(11, 34, 10, 9, OUTLINE)
    cv.fill_rect(12, 35, 8, 7, R("vsteel", 2))
    cv.vline(12, 35, 41, R("vsteel", 4))
    cv.vline(15, 35, 41, R("cyan", 4))
    cv.vline(16, 35, 41, R("holoblue", 3))

    # Non-slip steel booth floor plate (x=4..27, y=42..44)
    cv.fill_rect(4, 42, 24, 3, OUTLINE)
    cv.hline(5, 26, 43, R("vsteel", 4))
    for fx in range(6, 26, 3):
        cv.p(fx, 43, "wetslate", 2)

    return cv.im


# ===========================================================================
# 12. cp-ogv2-prop-vending-single.png (16x32)
# ===========================================================================
def gen_vending_single() -> Image.Image:
    """Slim glowing cyberpunk synth-beverage vending machine in dark slate chassis
    with illuminated colorful drink rows & cyan pickup slot (16x32)."""
    cv = Canvas(16, 32)

    # Grounded base shadow + cyan pickup floor spill (y=30..31)
    cv.hline(2, 13, 30, SHADOW)
    cv.hline(4, 11, 31, OUTLINE)
    cv.hline(4, 9, 30, R("cyanwash", 2))

    # --- 3/4 Dark-Slate Chassis with Visible 5px Top Roof Plane (x=1..14, y=1..29) ---
    draw_box_3d(cv, 1, 1, 14, 5, 24, "wetslate", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)

    # Rooftop exhaust louver & status LED on 3/4 top surface (y=3..4)
    cv.fill_rect(4, 3, 5, 2, R("wetslate", 1))
    cv.hline(4, 8, 3, R("vsteel", 4))
    cv.p(11, 3, "magenta", 6)

    # --- Glowing Neon Brand Header Strip (x=3..12, y=7..9) ---
    cv.fill_rect(3, 7, 10, 3, OUTLINE)
    cv.hline(4, 8, 8, R("magenta", 6))
    cv.p(5, 8, "magenta", 7)
    cv.hline(9, 11, 8, R("cyan", 7))

    # --- Illuminated Glass Drink Display Window (x=3..10, y=10..21) ---
    cv.fill_rect(3, 10, 8, 12, OUTLINE)
    cv.fill_rect(4, 11, 6, 10, R("vglass", 1))
    cv.hline(4, 9, 11, R("cyan", 5))  # top internal LED tube

    # Row 1 (y=12..13): Cyan, Magenta, Cyberlime cans
    for cx, crmp in ((4, "cyan"), (6, "magenta"), (8, "cyberlime")):
        cv.p(cx, 12, crmp, 7)
        cv.p(cx, 13, crmp, 5)
    cv.hline(4, 9, 14, R("vsteel", 4))

    # Row 2 (y=15..16): Amber, Holoblue, Crimson bottles
    for cx, crmp in ((4, "amber"), (6, "holoblue"), (8, "crimson")):
        cv.p(cx, 15, "coolwhite", 7)
        cv.p(cx, 16, crmp, 6)
    cv.hline(4, 9, 17, R("vsteel", 4))

    # Row 3 (y=18..19): Emerald, Neonpurp, Cyan cans
    for cx, crmp in ((4, "emerald"), (6, "neonpurp"), (8, "cyan")):
        cv.p(cx, 18, crmp, 6)
        cv.p(cx, 19, crmp, 4)
    cv.hline(4, 9, 20, R("vsteel", 5))

    # Diagonal glass glare pixel
    cv.p(5, 12, "vglass", 7)
    cv.p(9, 18, "vglass", 6)

    # --- Right Selection & Cred-Tap Control Strip (x=11..12, y=10..21) ---
    cv.fill_rect(11, 10, 2, 12, OUTLINE_MID)
    cv.p(11, 11, "cyan", 7)      # price readout
    cv.p(12, 11, "cyan", 5)
    cv.p(11, 14, "emerald", 6)   # contactless credchip pad
    cv.p(11, 16, "magenta", 6)   # button 1
    cv.p(11, 18, "cyan", 6)      # button 2
    cv.p(11, 20, "lantern", 5)   # coin return

    # --- Glowing Electric Cyan Pickup Slot (x=3..12, y=23..27) ---
    cv.fill_rect(3, 23, 10, 5, OUTLINE)
    cv.hline(4, 11, 24, R("cyan", 2))
    cv.hline(4, 11, 25, R("cyan", 6))
    cv.hline(5, 9, 25, R("cyan", 7))
    cv.hline(4, 11, 26, R("vsteel", 4))

    # Lower armored kickplate (y=28..29)
    cv.hline(2, 13, 28, R("wetslate", 1))
    cv.set(1, 29, TRANSPARENT)
    cv.set(14, 29, TRANSPARENT)
    cv.set(2, 29, OUTLINE)
    cv.set(13, 29, OUTLINE)

    return cv.im


# ===========================================================================
# Save, Strict Verification & 4x Contact Sheet Pipeline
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
        os.chmod(tmp_path, 0o644)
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


def render_contact_sheet_4x(
    items: list[tuple[str, Image.Image, SpriteReport]],
    sheet_path: Path,
    scale: int = 4,
) -> None:
    """Render a 4x labeled nocturnal contact sheet for visual QA inspection."""
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w = 240
    cell_h = 252
    pad = 16
    sw = pad * 2 + cols * cell_w
    sh = pad * 2 + rows * cell_h + 28

    sheet = Image.new("RGBA", (sw, sh), (14, 16, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad, 8),
        "cp-ogv2 Outdoor Stalls, Kiosks & Front Vehicles (4x, cyberpunk-fable-night)",
        fill=(180, 220, 255, 255),
    )

    for idx, (filename, im, rep) in enumerate(items):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = pad + 28 + r * cell_h

        # Subtle checkerboard card inside cell to verify silhouette & binary alpha
        card_w = cell_w - 12
        card_h = cell_h - 12
        draw.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=(22, 25, 42, 255), outline=(56, 66, 98, 255))

        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        stage_w = im.width * scale
        stage_h = im.height * scale
        sx0 = cx0 + (card_w - stage_w) // 2
        sy0 = cy0 + 14 + (192 - stage_h) // 2

        # Checker stage under sprite
        for ty in range(0, stage_h, 8):
            for tx in range(0, stage_w, 8):
                chk = (30, 34, 54, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (24, 28, 46, 255)
                draw.rectangle([sx0 + tx, sy0 + ty, sx0 + min(stage_w, tx + 8) - 1, sy0 + min(stage_h, ty + 8) - 1], fill=chk)

        sheet.alpha_composite(up, (sx0, sy0))

        short_name = filename.replace("cp-ogv2-prop-", "").replace(".png", "")
        draw.text((cx0 + 8, cy0 + card_h - 30), f"{idx + 1}. {short_name}", fill=(228, 240, 255, 255))
        draw.text(
            (cx0 + 8, cy0 + card_h - 16),
            f"{rep.width}x{rep.height} | {rep.unique_colors}c | pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}",
            fill=(110, 224, 245, 255),
        )

    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(sheet_path, format="PNG")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("cp-ogv2-prop-spinner-police-n.png", (32, 48), gen_spinner_police_n()),
        ("cp-ogv2-prop-cyber-taxi-n.png", (32, 48), gen_cyber_taxi_n()),
        ("cp-ogv2-prop-neon-coupe-n.png", (32, 48), gen_neon_coupe_n()),
        ("cp-ogv2-prop-trauma-van-n.png", (32, 48), gen_trauma_van_n()),
        ("cp-ogv2-prop-cyber-bike-n.png", (16, 32), gen_cyber_bike_n()),
        ("cp-ogv2-prop-yatai-ramen-stall.png", (48, 48), gen_yatai_ramen_stall()),
        ("cp-ogv2-prop-yatai-takoyaki-stall.png", (48, 48), gen_yatai_takoyaki_stall()),
        ("cp-ogv2-prop-yatai-drink-bar.png", (48, 48), gen_yatai_drink_bar()),
        ("cp-ogv2-prop-newsstand-kiosk.png", (48, 48), gen_newsstand_kiosk()),
        ("cp-ogv2-prop-arcade-duo-outdoor.png", (32, 48), gen_arcade_duo_outdoor()),
        ("cp-ogv2-prop-data-terminal-booth.png", (32, 48), gen_data_terminal_booth()),
        ("cp-ogv2-prop-vending-single.png", (16, 32), gen_vending_single()),
    ]

    print(f"Palette loaded: {len(ALLOWED_RGB)} unique RGB colors from {PALETTE_PATH.name}")
    print("-" * 118)
    sheet_items: list[tuple[str, Image.Image, SpriteReport]] = []
    for filename, exp_size, im in specs:
        rep = save_and_verify(im, filename, exp_size)
        sheet_items.append((filename, im, rep))
        print(
            f"{filename:38s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:5.2f} | "
            f"sha256={rep.pixel_sha256}"
        )
    print("-" * 118)
    sheet_out = Path("/tmp/cp_remake_out_a_4x.png")
    render_contact_sheet_4x(sheet_items, sheet_out, scale=4)
    print(f"Rendered 4x contact sheet -> {sheet_out}")
    print(f"All {len(specs)} Cyberpunk Neon City outdoor remake sprites verified PASS.")


if __name__ == "__main__":
    main()
