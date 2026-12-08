#!/usr/bin/env python3
"""Generate 13 Cyberpunk Neon City (`cyberpunk_city`) indoor remake pixel-art sprites
(`cp-v1-in-*` -> `cp-ogv2-in-*`) using the `object-gen-v2` Pure 1-Pass discipline.

Locked palette: `tiledata/cyberpunk-city/cyberpunk-fable-night.json`
Outputs (`tiledata/cyberpunk-city/ogv2-remake/indoor/`):
  1.  cp-ogv2-in-x-ray-lightboard-desk.png     (48x32)
  2.  cp-ogv2-in-neon-synth-bar-counter.png    (64x32)
  3.  cp-ogv2-in-holo-liquor-backbar.png       (64x48)
  4.  cp-ogv2-in-arcade-cabinet-pair.png       (32x48)
  5.  cp-ogv2-in-dancefloor-neon-rug.png       (64x48)
  6.  cp-ogv2-in-bouncer-velvet-barrier.png    (48x16)
  7.  cp-ogv2-in-blade-server-rack.png         (32x48)
  8.  cp-ogv2-in-cooling-cryo-tower.png        (32x48)
  9.  cp-ogv2-in-tangled-cable-junction.png    (32x32)
  10. cp-ogv2-in-security-laser-gate.png       (48x32)
  11. cp-ogv2-in-holo-city-projection-table.png(48x48)
  12. cp-ogv2-in-capsule-sleep-pod-stack.png   (48x48)
  13. cp-ogv2-in-neon-window-shrine.png        (32x32)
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
OUT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "ogv2-remake" / "indoor"
SHEET_PATH = Path("/tmp/cp_remake_indoor_4x.png")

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
OUTLINE_MID = R("ink", 1)  # #191330 inner dark line
SHADOW = R("tarmac", 0)    # #0c0f17 grounded base contact shadow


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
# 1. cp-ogv2-in-x-ray-lightboard-desk.png (48x32)
# ===========================================================================
def gen_x_ray_lightboard_desk() -> Image.Image:
    """Medical-grade brushed steel & charcoal ripperdoc desk with backlit cyan X-ray lightboard (48x32)."""
    cv = Canvas(48, 32)

    # Grounded ambient contact shadow (y=29..30)
    cv.hline(3, 44, 30, SHADOW)
    cv.hline(4, 20, 29, OUTLINE)
    cv.hline(32, 43, 29, OUTLINE)

    # --- Lower Desk Pedestals & Surgical Cryo-Drawer Bay (y=19..29) ---
    # Left medical steel drawer pedestal (x=3..20, y=19..29)
    cv.fill_rect(3, 19, 18, 11, OUTLINE)
    cv.fill_rect(4, 20, 16, 9, R("vsteel", 2))
    cv.vline(4, 20, 28, R("vsteel", 4))
    # Sterile cyan status micro-strip under left overhang
    cv.hline(5, 18, 20, R("cyan", 4))
    draw_panel_inset(cv, 5, 21, 14, 3, R("wetslate", 2), OUTLINE, R("vsteel", 4))
    cv.hline(9, 14, 22, R("coolwhite", 5))
    draw_panel_inset(cv, 5, 25, 14, 3, R("wetslate", 2), OUTLINE, R("vsteel", 4))
    cv.hline(9, 14, 26, R("coolwhite", 5))

    # Center kneehole modesty bulkhead & steel footrest bar (x=21..31, y=19..27)
    cv.fill_rect(21, 19, 11, 6, R("ink", 1))
    cv.hline(21, 31, 20, R("wetslate", 1))
    cv.hline(21, 31, 24, OUTLINE)
    cv.hline(21, 31, 26, R("vsteel", 4))
    cv.hline(21, 31, 27, OUTLINE)

    # Right surgical bio-vial chiller cabinet (x=32..44, y=19..29)
    cv.fill_rect(32, 19, 13, 11, OUTLINE)
    cv.fill_rect(33, 20, 11, 9, R("vsteel", 2))
    cv.vline(43, 20, 28, R("vsteel", 1))
    # Smoked glass chiller window showing glowing cyan & emerald synth-graft vials
    cv.stroke_rect(34, 21, 9, 7, OUTLINE)
    cv.fill_rect(35, 22, 7, 5, R("vglass", 1))
    cv.hline(35, 41, 22, R("cyan", 5))
    for vx, vrmp in ((36, "cyan"), (38, "emerald"), (40, "cyan")):
        cv.vline(vx, 23, 25, R(vrmp, 6))
        cv.p(vx, 23, "white", 7)
    cv.p(42, 20, "emerald", 5)

    # --- 3/4 Brushed-Steel & Charcoal Desk Surface (x=2..45, y=10..19) ---
    draw_box_3d(cv, 2, 10, 44, 8, 2, "vsteel", top_idx=4, hi_idx=6, front_idx=2, sh_idx=1, chamfer=True)
    # Dark charcoal medical desk blotter pad inset (x=6..31, y=12..16)
    cv.fill_rect(6, 12, 26, 5, R("wetslate", 1))
    cv.hline(6, 31, 12, R("wetslate", 0))
    cv.hline(6, 31, 16, R("wetslate", 3))
    # Reflected cyan glow cast onto blotter from the overhead X-ray lightboard
    cv.hline(8, 28, 13, R("cyanwash", 3))
    cv.hline(10, 26, 14, R("cyanwash", 2))

    # Front brushed chrome bullnose trim & diagnostic LEDs (y=17..18)
    cv.hline(4, 43, 17, R("coolwhite", 5))
    cv.hline(8, 28, 18, R("cyan", 5))
    cv.p(35, 18, "emerald", 5)
    cv.p(37, 18, "magenta", 5)

    # --- Upright Backlit Cyan X-Ray Lightboard Mounted on Rear Desk (x=5..31, y=1..13) ---
    # 3/4 dark obsidian & steel frame (2px top bezel y=1..2, front illuminated housing y=3..12)
    draw_box_3d(cv, 5, 1, 27, 2, 11, "wetslate", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0, chamfer=True)
    # Chrome mounting brackets anchoring lightboard to desk at y=12..13
    cv.fill_rect(7, 12, 3, 2, R("vsteel", 5))
    cv.fill_rect(27, 12, 3, 2, R("vsteel", 5))
    # Top power switch & clip clasps holding X-ray films
    cv.p(9, 3, "vsteel", 6)
    cv.p(15, 3, "vsteel", 6)
    cv.p(22, 3, "vsteel", 6)
    cv.p(27, 3, "vsteel", 6)
    cv.p(30, 4, "emerald", 6)  # lightboard power LED

    # Film Pane 1 (Left: Thoracic Chest / Ribcage X-Ray, x=7..18, y=4..11)
    cv.fill_rect(7, 4, 12, 8, R("cyan", 2))
    cv.stroke_rect(7, 4, 12, 8, R("holoblue", 3))
    # Dark radiolucent lung cavities flanking spine for unmistakable ribcage contrast
    cv.fill_rect(9, 6, 3, 5, R("holoblue", 1))
    cv.fill_rect(14, 6, 3, 5, R("holoblue", 1))
    # Clavicles (collarbone arch at y=5) + central sternum/vertebral column (x=12..13)
    cv.hline(9, 16, 5, R("cyan", 6))
    for sy in range(5, 11):
        cv.p(12, sy, "cyan", 7 if sy % 2 == 1 else 5)
        cv.p(13, sy, "cyan", 6 if sy % 2 == 0 else 4)
    # 3 crisp anatomical rib pairs curving around dark lung fields
    for ry in (6, 8, 10):
        cv.p(9, ry, "cyan", 6)
        cv.p(10, ry, "cyan", 7)
        cv.p(11, ry, "cyan", 5)
        cv.p(14, ry, "cyan", 5)
        cv.p(15, ry, "cyan", 7)
        cv.p(16, ry, "cyan", 6)
    cv.p(8, 7, "cyan", 5)
    cv.p(8, 9, "cyan", 5)
    cv.p(17, 7, "cyan", 5)
    cv.p(17, 9, "cyan", 5)
    # Subdermal cyber-heart pacemaker node in left chest!
    cv.p(14, 7, "magenta", 6)

    # Center mullion divider at x=19
    cv.vline(19, 3, 11, OUTLINE)

    # Film Pane 2 (Right: Cybernetic Arm & Hand Radiograph, x=20..29, y=4..11)
    cv.fill_rect(20, 4, 10, 8, R("cyan", 2))
    cv.stroke_rect(20, 4, 10, 8, R("holoblue", 3))
    # Cyber-arm humerus -> servo elbow -> twin forearm struts -> splayed cyber-fingers
    cv.p(21, 9, "cyan", 6)
    cv.p(22, 9, "cyan", 7)
    cv.p(23, 8, "white", 7)     # titanium elbow rotary joint
    cv.p(23, 9, "magenta", 6)   # neural link node
    cv.p(24, 7, "cyan", 7)
    cv.p(25, 7, "cyan", 6)
    cv.p(25, 8, "cyan", 5)
    cv.p(26, 6, "white", 7)     # wrist actuator
    # Splayed cyber-hand phalanges
    cv.p(27, 5, "cyan", 7)
    cv.p(28, 5, "cyan", 6)
    cv.p(27, 6, "cyan", 7)
    cv.p(28, 7, "cyan", 7)
    cv.p(27, 8, "cyan", 6)
    # Micro telemetry ticks in lower-right corner of radiograph
    cv.hline(21, 24, 10, R("cyan", 5))

    # --- Desk Surface Props: Surgical Tray (left), Biometric Scan Tablet & Stylus (right) ---
    # Sterile steel instrument tray on front-left (x=4..10, y=14..16)
    cv.fill_rect(4, 14, 7, 3, R("vsteel", 6))
    cv.fill_rect(5, 14, 5, 2, R("vsteel", 3))
    cv.hline(6, 8, 15, R("white", 7))  # gleaming micro-scalpel

    # Illuminated scan tablet angled on right desk top (x=33..41, y=11..16)
    cv.fill_rect(33, 11, 9, 6, OUTLINE)
    cv.fill_rect(34, 12, 7, 4, R("holoblue", 1))
    cv.hline(34, 40, 12, R("cyan", 5))
    cv.p(35, 13, "cyan", 7)
    cv.p(36, 14, "cyan", 6)
    cv.p(37, 13, "magenta", 6)
    cv.p(38, 14, "cyan", 7)
    cv.p(39, 13, "emerald", 6)
    cv.hline(35, 39, 15, R("holoblue", 4))

    # Brushed aluminum stylus pen resting right of tablet (x=43, y=12..15)
    cv.vline(43, 12, 14, R("coolwhite", 6))
    cv.p(43, 15, "cyan", 6)

    return cv.im


# ===========================================================================
# 2. cp-ogv2-in-neon-synth-bar-counter.png (64x32)
# ===========================================================================
def gen_neon_synth_bar_counter() -> Image.Image:
    """Long glossy black-chrome synth-club bar counter with magenta/cyan LED underglow & cocktails (64x32)."""
    cv = Canvas(64, 32)

    # Grounded floor contact shadow + subtle neon floor wash (y=29..30)
    cv.hline(2, 61, 30, SHADOW)
    cv.hline(4, 29, 29, R("pinkwash", 1))
    cv.hline(30, 59, 29, R("cyanwash", 1))

    # --- Front Glossy Black-Chrome Fluted Elevation (x=3..60, y=15..29) ---
    cv.fill_rect(3, 15, 58, 15, OUTLINE)
    cv.fill_rect(4, 16, 56, 12, R("ink", 1))

    # Fluted black-chrome vertical ribs washed by upper neon underglow
    for x in range(5, 59):
        is_left = x < 32
        if x % 5 == 0:
            # Specular black-chrome rib
            cv.vline(x, 18, 25, R("vsteel", 3))
            cv.p(x, 18, "magenta" if is_left else "cyan", 4)
            cv.p(x, 19, "pinkwash" if is_left else "cyanwash", 4)
            cv.p(x, 22, "vsteel", 5)
        elif x % 5 == 1:
            cv.vline(x, 18, 25, R("vkawara", 1))
            cv.p(x, 18, "pinkwash" if is_left else "cyanwash", 2)

    # Recessed High-Intensity Magenta & Cyan LED Underglow Strip under overhang (y=16..17)
    cv.hline(4, 30, 16, R("magenta", 6))
    cv.hline(6, 26, 16, R("magenta", 7))
    cv.hline(4, 30, 17, R("magenta", 4))

    cv.hline(31, 59, 16, R("cyan", 6))
    cv.hline(35, 57, 16, R("cyan", 7))
    cv.hline(31, 59, 17, R("cyan", 4))
    # Center chrome accent joiner
    cv.vline(31, 16, 26, R("vsteel", 5))
    cv.vline(32, 16, 26, R("vsteel", 3))

    # Brushed chrome footrail bar (y=26..27) + lower neon toe-kick LEDs (y=28)
    cv.hline(4, 59, 26, R("vsteel", 5))
    cv.hline(6, 57, 26, R("coolwhite", 6))
    cv.hline(4, 59, 27, R("vsteel", 2))
    for kx in (8, 18, 28, 35, 45, 55):
        cv.vline(kx, 25, 27, R("vsteel", 4))
    cv.hline(5, 30, 28, R("cyan", 4))
    cv.hline(33, 58, 28, R("magenta", 4))

    # --- Wide 3/4 Glossy Black-Chrome Bar Counter Top (x=1..62, y=6..15) ---
    draw_box_3d(cv, 1, 6, 62, 8, 2, "wetslate", top_idx=1, hi_idx=4, front_idx=2, sh_idx=0, chamfer=True)
    # Glossy obsidian mirror finish across counter surface (x=3..60, y=7..13)
    cv.fill_rect(3, 7, 58, 6, R("ink", 1))
    cv.hline(4, 59, 7, R("vsteel", 4))
    # Diagonal glossy dark-chrome surface specular bands
    for sx in (10, 26, 44):
        cv.hline(sx, sx + 4, 8, R("wetslate", 3))
        cv.hline(sx + 1, sx + 5, 9, R("wetslate", 2))
    # Embedded neon inlay channel running parallel to front bullnose (y=12)
    cv.hline(4, 29, 12, R("cyan", 5))
    cv.hline(30, 33, 12, R("neonpurp", 5))
    cv.hline(34, 59, 12, R("magenta", 5))
    # Polished chrome bullnose front lip (y=13..14)
    cv.hline(2, 61, 13, R("vsteel", 6))
    cv.hline(2, 61, 14, R("vsteel", 3))

    # --- Bar Counter Props: Illuminated Bottle Taps, Shaker & Neon Cocktails ---
    # 1) Left Cocktail Trio (x=6..16, y=4..11)
    # Frosted cyan V-martini glass (x=6..10, y=5..10)
    cv.hline(6, 10, 5, R("cyan", 7))
    cv.hline(7, 9, 6, R("cyan", 5))
    cv.p(8, 7, "vglass", 6)
    cv.vline(8, 8, 9, R("vglass", 5))
    cv.hline(7, 9, 10, R("vglass", 6))
    cv.p(10, 4, "magenta", 6)  # neon cocktail garnish pick

    # Glowing magenta rocks glass on LED coaster (x=13..15, y=7..11)
    cv.hline(12, 16, 11, R("magenta", 4))
    cv.fill_rect(13, 7, 3, 4, R("vglass", 3))
    cv.hline(13, 15, 7, R("coolwhite", 7))
    cv.hline(13, 15, 9, R("magenta", 6))
    cv.hline(13, 15, 10, R("magenta", 4))
    cv.p(14, 8, "white", 7)  # ice cube glint

    # 2) Center-Left 3-Tap Glowing Synth-Liquor Draft Tower (x=20..30, y=1..11)
    # Stainless perforated drip tray recessed into bar top (x=19..31, y=10..11)
    cv.fill_rect(19, 10, 13, 2, R("vsteel", 2))
    cv.hline(20, 30, 10, R("vsteel", 5))
    # Brushed chrome T-column & crossbar (y=3..9)
    cv.fill_rect(23, 5, 5, 5, OUTLINE)
    cv.fill_rect(24, 5, 3, 5, R("vsteel", 5))
    cv.vline(24, 5, 9, R("coolwhite", 7))
    cv.fill_rect(20, 3, 11, 3, OUTLINE)
    cv.hline(21, 29, 4, R("coolwhite", 6))
    cv.hline(21, 29, 5, R("vsteel", 4))
    # 3 glowing neon bottle/liquid tap handles rising at x=21, 25, 29 (y=1..3)
    for tx, trmp in ((21, "cyan"), (25, "magenta"), (29, "emerald")):
        cv.p(tx, 1, trmp, 7)
        cv.p(tx, 2, trmp, 6)
        cv.p(tx, 3, "vsteel", 6)
        cv.p(tx, 6, "coolwhite", 6)  # chrome pour spout

    # 3) Center-Right Chrome Shaker & Illuminated Bartender Service Mat (x=35..47, y=4..11)
    # Chrome cobbler cocktail shaker (x=35..38, y=4..10)
    cv.fill_rect(35, 5, 4, 6, OUTLINE)
    cv.p(36, 4, "coolwhite", 7)
    cv.p(37, 4, "vsteel", 5)
    cv.fill_rect(36, 5, 2, 5, R("vsteel", 5))
    cv.vline(36, 5, 9, R("white", 7))
    # Illuminated touch-pour service mat (x=40..47, y=8..11) with two neon shots
    cv.fill_rect(40, 8, 8, 3, R("holoblue", 1))
    cv.stroke_rect(40, 8, 8, 3, R("cyan", 3))
    cv.fill_rect(41, 7, 2, 3, R("cyan", 6))
    cv.p(41, 7, "white", 7)
    cv.fill_rect(45, 7, 2, 3, R("amber", 6))
    cv.p(45, 7, "white", 7)

    # 4) Right VIP Synth-Bottle & Tall Layered Hurricane Glass (x=50..58, y=2..11)
    # Tall glowing ultraviolet synth-spirit bottle (x=50..53, y=2..10)
    cv.p(51, 2, "cyan", 6)
    cv.p(52, 2, "cyan", 5)
    cv.fill_rect(51, 3, 2, 2, R("vglass", 6))
    cv.fill_rect(50, 5, 4, 6, R("neonpurp", 4))
    cv.vline(50, 5, 10, R("neonpurp", 6))
    cv.hline(50, 53, 7, R("magenta", 6))  # glowing label band
    cv.p(51, 5, "white", 7)

    # Layered cyan-over-magenta highball cocktail (x=55..57, y=6..10)
    cv.hline(55, 57, 6, R("white", 7))
    cv.hline(55, 57, 7, R("cyan", 6))
    cv.hline(55, 57, 8, R("neonpurp", 5))
    cv.hline(55, 57, 9, R("magenta", 6))
    cv.hline(55, 57, 10, R("vglass", 5))
    cv.p(57, 5, "cyan", 6)  # glowing drinking straw

    return cv.im


# ===========================================================================
# 3. cp-ogv2-in-holo-liquor-backbar.png (64x48)
# ===========================================================================
def gen_holo_liquor_backbar() -> Image.Image:
    """Tall dark obsidian cyber-club backbar glowing with rows of luminous bottles & neon emblem (64x48)."""
    cv = Canvas(64, 48)

    # Grounded base shadow (y=46)
    cv.hline(3, 60, 46, SHADOW)

    # --- Tall 3/4 Obsidian Backbar Architecture (x=2..61, y=1..45) ---
    # Top 3/4 crown canopy (top plane y=1..5, sculpted neon header y=6..9)
    draw_box_3d(cv, 2, 1, 60, 5, 40, "ink", top_idx=2, hi_idx=2, front_idx=1, sh_idx=0, chamfer=True)
    cv.hline(4, 59, 2, R("vsteel", 4))
    cv.fill_rect(5, 3, 54, 2, R("wetslate", 2))
    cv.hline(4, 59, 5, R("vsteel", 5))
    # Header neon trim line (y=7)
    cv.hline(4, 22, 7, R("cyan", 5))
    cv.hline(24, 39, 7, R("magenta", 6))
    cv.hline(41, 59, 7, R("cyan", 5))
    cv.hline(3, 60, 8, OUTLINE)

    # Vertical brushed-gunmetal structural pilasters (x=3..4, x=22..23, x=40..41, x=59..60)
    for px in (3, 22, 40, 59):
        cv.vline(px, 6, 33, R("vsteel", 3))
        cv.vline(px + 1, 6, 33, R("vsteel", 1))

    def draw_bottle(bx: int, by_base: int, bw: int, bh: int, ramp: str, neck_h: int = 2) -> None:
        """Draw a crisp luminous backlit synth-liquor bottle sitting on shelf y=by_base."""
        body_h = bh - neck_h
        y_top = by_base - bh + 1
        y_body = y_top + neck_h
        # Bottle neck & glowing stopper
        nx = bx + (bw // 2)
        cv.p(nx, y_top, "white", 7)
        if neck_h >= 2:
            cv.vline(nx, y_top + 1, y_body - 1, R(ramp, 6))
        # Luminous glass body
        cv.fill_rect(bx, y_body, bw, body_h, R(ramp, 4))
        cv.vline(bx, y_body, by_base, R(ramp, 6))
        if bw >= 3:
            cv.vline(bx + bw - 1, y_body, by_base, R(ramp, 2))
            cv.p(bx + 1, y_body + 1, ramp, 7)
        # Crisp bottle label band
        if body_h >= 4:
            cv.hline(bx, bx + bw - 1, y_body + (body_h // 2), R("white", 6))
        cv.p(bx, y_body, "white", 7)

    # --- Left Backlit Shelving Bay (x=5..21, y=9..32) ---
    # Tier 1 (y=9..20, shelf at y=20)
    cv.fill_rect(5, 9, 17, 11, R("cyanwash", 1))
    cv.hline(5, 21, 9, R("cyan", 5))       # top recessed LED diffuser
    cv.hline(5, 21, 19, R("cyanwash", 3))  # frosted shelf backlight
    draw_bottle(6, 19, 3, 8, "cyan", 2)
    draw_bottle(10, 19, 3, 9, "magenta", 2)
    draw_bottle(14, 19, 3, 7, "emerald", 2)
    draw_bottle(18, 19, 3, 8, "amber", 2)
    cv.hline(5, 21, 20, R("cyan", 6))      # glowing glass shelf edge

    # Tier 2 (y=21..32, shelf at y=32)
    cv.fill_rect(5, 21, 17, 11, R("pinkwash", 1))
    cv.hline(5, 21, 21, R("vsteel", 2))
    cv.hline(5, 21, 31, R("pinkwash", 3))
    draw_bottle(6, 31, 3, 8, "amber", 2)
    draw_bottle(10, 31, 3, 9, "cyan", 2)
    draw_bottle(14, 31, 3, 8, "neonpurp", 2)
    draw_bottle(18, 31, 3, 7, "emerald", 1)
    cv.hline(5, 21, 32, R("magenta", 5))

    # --- Central Neon Emblem Frame & Reserve Pedestal (x=24..39, y=9..32) ---
    cv.fill_rect(24, 9, 16, 24, R("ink", 0))
    # Chamfered neon emblem frame (x=25..38, y=10..24)
    cv.fill_rect(25, 10, 14, 15, R("neonpurp", 0))
    cv.stroke_rect(25, 10, 14, 15, R("magenta", 4))
    cv.set(25, 10, R("ink", 0))
    cv.set(38, 10, R("ink", 0))
    cv.set(25, 24, R("ink", 0))
    cv.set(38, 24, R("ink", 0))
    # Inner glowing cyber-martini & synthwave halo emblem!
    # Outer cyan neon halo arc
    cv.hline(29, 34, 12, R("cyan", 6))
    cv.vline(27, 14, 17, R("cyan", 5))
    cv.vline(36, 14, 17, R("cyan", 5))
    cv.p(28, 13, "cyan", 6)
    cv.p(35, 13, "cyan", 6)
    # Glowing magenta neon cocktail chalice inside halo
    cv.hline(29, 34, 15, R("magenta", 7))
    cv.hline(30, 33, 16, R("magenta", 6))
    cv.hline(31, 32, 17, R("magenta", 7))
    cv.vline(31, 18, 21, R("magenta", 6))
    cv.vline(32, 18, 21, R("cyan", 6))
    cv.hline(29, 34, 22, R("magenta", 6))
    cv.p(33, 14, "amber", 6)  # neon sun/olive dot

    # VIP Reserve Crystal Decanter Niche below emblem (x=25..38, y=25..32)
    cv.fill_rect(25, 25, 14, 7, R("cyanwash", 1))
    cv.hline(25, 38, 25, R("vsteel", 3))
    draw_bottle(26, 31, 3, 6, "magenta", 1)
    draw_bottle(30, 31, 4, 6, "cyan", 2)
    draw_bottle(35, 31, 3, 6, "amber", 1)
    cv.hline(25, 38, 32, R("cyan", 6))

    # --- Right Backlit Shelving Bay (x=42..58, y=9..32) ---
    # Tier 1 (y=9..20)
    cv.fill_rect(42, 9, 17, 11, R("cyanwash", 1))
    cv.hline(42, 58, 9, R("cyan", 5))
    cv.hline(42, 58, 19, R("cyanwash", 3))
    draw_bottle(43, 19, 3, 8, "emerald", 2)
    draw_bottle(47, 19, 3, 7, "amber", 1)
    draw_bottle(51, 19, 3, 9, "magenta", 2)
    draw_bottle(55, 19, 3, 8, "cyan", 2)
    cv.hline(42, 58, 20, R("cyan", 6))

    # Tier 2 (y=21..32)
    cv.fill_rect(42, 21, 17, 11, R("pinkwash", 1))
    cv.hline(42, 58, 21, R("vsteel", 2))
    cv.hline(42, 58, 31, R("pinkwash", 3))
    draw_bottle(43, 31, 3, 7, "crimson", 1)
    draw_bottle(47, 31, 3, 9, "emerald", 2)
    draw_bottle(51, 31, 3, 8, "cyan", 2)
    draw_bottle(55, 31, 3, 8, "amber", 2)
    cv.hline(42, 58, 32, R("magenta", 5))

    # --- Lower 3/4 Backbar Credenza & Chiller Cabinet (x=2..61, y=33..45) ---
    # Protruding 3/4 black-chrome service ledge (y=33..35)
    cv.fill_rect(2, 33, 60, 13, OUTLINE)
    cv.hline(3, 60, 33, R("vsteel", 4))
    cv.hline(3, 60, 34, R("wetslate", 3))
    # Reflected bottle neon shimmer on counter ledge
    cv.hline(6, 20, 34, R("pinkwash", 4))
    cv.hline(25, 38, 34, R("cyanwash", 5))
    cv.hline(43, 57, 34, R("pinkwash", 4))
    cv.hline(3, 60, 35, R("vsteel", 5))

    # 4 Lower Credenza Bays (y=36..44): outer solid obsidian doors, inner glowing bottle chillers
    cv.fill_rect(3, 36, 58, 9, R("wetslate", 1))
    draw_panel_inset(cv, 4, 37, 13, 6, R("ink", 1), OUTLINE, R("vsteel", 3))
    cv.hline(9, 12, 38, R("vsteel", 5))

    # Center-left & center-right illuminated under-counter chiller windows
    for wx, wrmp in ((19, "cyan"), (33, "magenta")):
        cv.stroke_rect(wx, 37, 12, 6, OUTLINE)
        cv.fill_rect(wx + 1, 38, 10, 4, R("vglass", 1))
        cv.hline(wx + 1, wx + 10, 38, R(wrmp, 5))
        for cx in range(wx + 2, wx + 10, 3):
            cv.vline(cx, 39, 41, R(wrmp, 6))
            cv.p(cx, 39, "white", 6)

    draw_panel_inset(cv, 47, 37, 13, 6, R("ink", 1), OUTLINE, R("vsteel", 3))
    cv.hline(51, 54, 38, R("vsteel", 5))

    # Bottom neon toe-kick floor wash (y=44)
    cv.hline(5, 30, 44, R("cyan", 4))
    cv.hline(33, 58, 44, R("magenta", 4))

    return cv.im


# ===========================================================================
# 4. cp-ogv2-in-arcade-cabinet-pair.png (32x48)
# ===========================================================================
def gen_arcade_cabinet_pair() -> Image.Image:
    """Twin side-by-side retro-cyberpunk arcade cabinets with glowing CRTs, marquees & sticks (32x48)."""
    cv = Canvas(32, 48)

    # Grounded base contact shadow (y=45..46)
    cv.hline(2, 29, 45, SHADOW)
    cv.hline(3, 28, 46, OUTLINE)

    def build_cabinet(x0: int, theme: str) -> None:
        """Build one 14px-wide 3/4 upright cyber-arcade cabinet at x0 (width 14, y=2..45)."""
        x1 = x0 + 13
        is_cyan = theme == "cyan"
        trim_rmp = "cyan" if is_cyan else "magenta"
        body_rmp = "wetslate" if is_cyan else "vkawara"

        # 3/4 Top Roof Hood (y=2..6) + Overhanging Marquee Box (y=7..11)
        draw_box_3d(cv, x0, 2, 14, 5, 38, body_rmp, top_idx=3, hi_idx=4, front_idx=1, sh_idx=0, chamfer=True)
        # Side T-molding neon edge strips running down cabinet cheeks!
        cv.vline(x0 + 1, 4, 43, R(trim_rmp, 5))
        cv.vline(x1 - 1, 4, 43, R(trim_rmp, 4))

        # Top exhaust vent grill on 3/4 roof
        cv.hline(x0 + 4, x1 - 4, 4, R("ink", 0))
        cv.hline(x0 + 4, x1 - 4, 5, R("vsteel", 4))

        # Glowing Illuminated Marquee Header (x0+2..x1-2, y=7..10)
        cv.fill_rect(x0 + 2, 7, 10, 4, OUTLINE)
        if is_cyan:
            cv.fill_rect(x0 + 3, 8, 8, 2, R("cyan", 6))
            cv.p(x0 + 4, 8, "white", 7)
            cv.p(x0 + 6, 8, "magenta", 6)
            cv.p(x0 + 7, 9, "holoblue", 4)
            cv.p(x0 + 9, 8, "white", 7)
        else:
            cv.fill_rect(x0 + 3, 8, 8, 2, R("magenta", 6))
            cv.p(x0 + 4, 8, "amber", 7)
            cv.p(x0 + 6, 9, "white", 7)
            cv.p(x0 + 8, 8, "cyan", 6)
            cv.p(x0 + 9, 9, "amber", 6)

        # Speaker grill strip below marquee (y=11)
        cv.hline(x0 + 2, x1 - 2, 11, R("ink", 0))
        for sx in range(x0 + 3, x1 - 2, 2):
            cv.p(sx, 11, "vsteel", 3)

        # Recessed Dark Shroud & Glowing Curved CRT Game Screen (x0+2..x1-2, y=12..23)
        cv.fill_rect(x0 + 2, 12, 10, 12, OUTLINE)
        if is_cyan:
            # Cyber-Racer Outrun CRT screen (x0+3..x1-3, y=13..22)
            cv.fill_rect(x0 + 3, 13, 8, 4, R("neonpurp", 2))
            cv.hline(x0 + 5, x0 + 8, 15, R("magenta", 6))  # synthwave horizon sun
            cv.hline(x0 + 3, x1 - 3, 16, R("cyan", 6))     # horizon line
            cv.fill_rect(x0 + 3, 17, 8, 5, R("holoblue", 1))
            # Wireframe perspective road rails + glowing cyber-car sprite
            cv.p(x0 + 6, 17, "cyan", 5)
            cv.p(x0 + 7, 17, "cyan", 5)
            cv.p(x0 + 5, 19, "cyan", 6)
            cv.p(x0 + 8, 19, "cyan", 6)
            cv.p(x0 + 4, 21, "cyan", 6)
            cv.p(x0 + 9, 21, "cyan", 6)
            cv.hline(x0 + 6, x0 + 7, 20, R("magenta", 7))  # player car tail lights
        else:
            # Mecha-Brawler Street Arena CRT screen (x0+3..x1-3, y=13..22)
            cv.fill_rect(x0 + 3, 13, 8, 9, R("navy", 1))
            # Top 1P / 2P health bars!
            cv.hline(x0 + 3, x0 + 5, 14, R("cyberlime", 6))
            cv.hline(x0 + 8, x0 + 10, 14, R("amber", 6))
            # Arena floor at y=21
            cv.hline(x0 + 3, x1 - 3, 21, R("pinkwash", 4))
            # Left cyan fighter vs right crimson fighter + hit spark!
            cv.vline(x0 + 4, 17, 20, R("cyan", 6))
            cv.p(x0 + 4, 17, "white", 7)
            cv.p(x0 + 6, 18, "white", 7)                   # clash spark
            cv.p(x0 + 7, 18, "magenta", 7)
            cv.vline(x0 + 9, 17, 20, R("crimson", 6))
            cv.p(x0 + 9, 17, "amber", 6)
        # CRT glass corner glare dot
        cv.p(x0 + 3, 13, "white", 7)

        # Protruding 3/4 Control Panel Deck jutting out to full x0..x1 width (y=24..29)
        cv.fill_rect(x0, 24, 14, 6, OUTLINE)
        cv.fill_rect(x0 + 1, 25, 12, 3, R("vsteel", 3))
        cv.hline(x0 + 1, x1 - 1, 25, R("vsteel", 5))
        # Ball-top joystick on left + colorful arcade buttons on right!
        cv.p(x0 + 4, 26, "vsteel", 6)                      # stick shaft
        cv.p(x0 + 4, 25, "red" if is_cyan else "cyan", 6)  # ball top
        cv.p(x0 + 3, 27, "ink", 0)                         # joystick dust washer
        cv.p(x0 + 7, 26, "cyan", 6)
        cv.p(x0 + 9, 26, "magenta", 6)
        cv.p(x0 + 8, 27, "amber", 6)
        cv.p(x0 + 10, 27, "cyberlime", 6)
        # Front neon lip of protruding control deck with 1P/2P start buttons (y=28)
        cv.hline(x0 + 1, x1 - 1, 28, R(trim_rmp, 6))
        cv.p(x0 + 3, 28, "white", 7)
        # Cast shadow immediately under protruding control deck (y=30)
        cv.hline(x0 + 2, x1 - 2, 30, OUTLINE)

        # Lower Front Cabinet & Glowing Coin-Mech Door (y=30..44)
        cv.fill_rect(x0 + 2, 30, 10, 14, R(body_rmp, 1))
        cv.stroke_rect(x0 + 3, 32, 8, 10, OUTLINE)
        cv.fill_rect(x0 + 4, 33, 6, 8, R("vsteel", 1))
        # Twin glowing orange-red coin return slots + credchip NFC reader
        cv.p(x0 + 5, 35, "lantern", 6)
        cv.p(x0 + 8, 35, "lantern", 6)
        cv.p(x0 + 5, 36, "red", 5)
        cv.p(x0 + 8, 36, "red", 5)
        cv.hline(x0 + 5, x0 + 8, 39, R("vsteel", 3))
        cv.p(x0 + 9, 33, "emerald" if is_cyan else "cyan", 6)
        # Bottom armored kickplate (y=43)
        cv.hline(x0 + 2, x1 - 2, 43, R("vsteel", 3))
        cv.hline(x0 + 1, x1 - 1, 44, OUTLINE)

    build_cabinet(2, "cyan")
    build_cabinet(16, "magenta")

    return cv.im


# ===========================================================================
# 5. cp-ogv2-in-dancefloor-neon-rug.png (64x48)
# ===========================================================================
def gen_dancefloor_neon_rug() -> Image.Image:
    """Flat walkable dark smoked-glass cyber-club LED matrix dancefloor pad (64x48)."""
    cv = Canvas(64, 48)

    # Pure flat top-down walkable floor decal (low-profile flush titanium frame, 1px chamfered corners)
    cv.fill_rect(1, 1, 62, 46, OUTLINE)
    for cx, cy in ((1, 1), (62, 1), (1, 46), (62, 46)):
        cv.set(cx, cy, TRANSPARENT)
    for cx, cy in ((2, 1), (61, 1), (1, 2), (62, 2), (2, 46), (61, 46), (1, 45), (62, 45)):
        cv.set(cx, cy, OUTLINE)

    # Flush brushed dark-gunmetal perimeter threshold (x=2..61, y=2..45)
    cv.fill_rect(2, 2, 60, 44, R("vsteel", 2))
    cv.hline(3, 60, 2, R("vsteel", 4))
    cv.vline(2, 3, 44, R("vsteel", 3))
    cv.hline(3, 60, 45, R("vsteel", 1))
    cv.vline(61, 3, 44, R("vsteel", 1))

    # Corner flush hex bolts + recessed perimeter chase LEDs
    for bx, by in ((3, 3), (60, 3), (3, 44), (60, 44)):
        cv.p(bx, by, "vsteel", 6)
    for col in range(6):
        cx0 = 6 + col * 9
        bar_rmp = ("cyan", "neonpurp", "magenta", "magenta", "neonpurp", "cyan")[col]
        cv.hline(cx0, cx0 + 5, 3, R(bar_rmp, 5))
        cv.hline(cx0, cx0 + 5, 44, R(bar_rmp, 5))
    for ly in (9, 19, 28, 38):
        cv.p(3, ly, "neonpurp", 5)
        cv.p(60, ly, "neonpurp", 5)

    # Inner Smoked-Glass LED Matrix: 6 cols x 4 rows of generous 8x8 smoked-glass light tiles!
    # Width: 6*8 + 7*1px mullions = 55px (x=4..58, plus 1px inner bevel at x=59 -> symmetric if x=4..59 has 2px center seam at x=31..32: 6*8 + 4*1 + 2 + 2 = 56px!)
    # Height: 4*8 + 2*1 + 2 (center y=23..24 seam) + 2 (outer y=5,42 seams) = 38px (y=5..42)!
    cv.fill_rect(4, 5, 56, 38, OUTLINE)
    x_starts = (5, 14, 23, 33, 42, 51)  # strictly symmetric across x=31.5! (51+8=59 -> x=59 is outline!)
    y_starts = (6, 15, 25, 34)          # strictly symmetric across y=23.5! (34+8=42 -> y=42 is outline!)

    # Crosshair metal accent rivets at the center 2px intersection (x=31..32, y=23..24)
    cv.fill_rect(31, 23, 2, 2, R("vsteel", 4))

    for row, y0 in enumerate(y_starts):
        for col, x0 in enumerate(x_starts):
            dist = abs(col - 2.5) + abs(row - 1.5)  # 1.0, 2.0, 3.0, 4.0
            if dist <= 1.1:
                # Center 4 core beat tiles: luminous electric magenta
                rmp, rim_hi, rim_lo, core_c = "magenta", 6, 4, R("magenta", 2)
            elif dist <= 2.1:
                # Inner harmonic diamond: electric cyan
                rmp, rim_hi, rim_lo, core_c = "cyan", 6, 4, R("cyan", 2)
            elif (col in (0, 5)) and (row in (0, 3)):
                # 4 corner bass-pad tiles: glowing cyan-blue
                rmp, rim_hi, rim_lo, core_c = "holoblue", 6, 4, R("holoblue", 2)
            elif dist <= 3.1:
                # Outer geometric ring: vivid ultraviolet / neon purple
                rmp, rim_hi, rim_lo, core_c = "neonpurp", 5, 3, R("neonpurp", 1)
            else:
                rmp, rim_hi, rim_lo, core_c = "vglass", 3, 2, R("vglass", 0)

            # 8x8 smoked obsidian glass tile
            cv.fill_rect(x0, y0, 8, 8, R("vglass", 0))
            # Outer recessed neon ring (6x6 at x0+1..x0+6, y0+1..y0+6)
            cv.stroke_rect(x0 + 1, y0 + 1, 6, 6, R(rmp, rim_lo))
            cv.hline(x0 + 2, x0 + 5, y0 + 1, R(rmp, rim_hi))
            cv.vline(x0 + 1, y0 + 2, y0 + 5, R(rmp, rim_hi))
            # Smoked glass core (4x4) + inner glowing center jewel (2x2)
            cv.fill_rect(x0 + 2, y0 + 2, 4, 4, R("ink", 1))
            cv.fill_rect(x0 + 3, y0 + 3, 2, 2, core_c)
            if dist <= 2.1:
                cv.p(x0 + 3, y0 + 3, rmp, 5)
            # Crisp diagonal smoked-glass surface reflection
            cv.p(x0, y0, "vglass", 3)
            cv.p(x0 + 2, y0 + 2, "vglass", 4)

    return cv.im


# ===========================================================================
# 6. cp-ogv2-in-bouncer-velvet-barrier.png (48x16)
# ===========================================================================
def gen_bouncer_velvet_barrier() -> Image.Image:
    """3 brushed chrome stanchion posts linked by sagging plush neon-magenta velvet VIP ropes (48x16)."""
    cv = Canvas(48, 16)

    post_centers = (6, 24, 42)

    # Subtle floor shadow beneath sagging ropes & circular stanchion bases (y=13..15)
    for rx in range(9, 22):
        cv.set(rx, 14, SHADOW)
    for rx in range(27, 40):
        cv.set(rx, 14, SHADOW)
    for cx in post_centers:
        cv.hline(cx - 3, cx + 3, 14, SHADOW)
        cv.hline(cx - 2, cx + 2, 15, SHADOW)

    # --- 2 Plush Sagging Neon-Magenta Velvet VIP Club Ropes (drawn behind post overlaps) ---
    def draw_velvet_rope(x_left: int, x_right: int) -> None:
        span = x_right - x_left
        for dx in range(span + 1):
            x = x_left + dx
            # Smooth catenary sag from y=5 at collar hooks down to y=9 at mid-span
            t = abs(dx - span / 2.0) / (span / 2.0)  # 1.0 at ends -> 0.0 at center
            sag = int(round((1.0 - t * t) * 4.0))
            y = 5 + sag
            if dx == 0 or dx == span:
                # Brushed chrome snap-hook clasps
                cv.p(x, y, "coolwhite", 6)
                cv.p(x, y + 1, "vsteel", 3)
            else:
                # 3px thick braided plush neon-magenta velvet rope with dark outline/underside
                cv.p(x, y - 1, "magenta", 7 if (dx % 2 == 0) else 6)
                cv.p(x, y, "magenta", 5)
                cv.p(x, y + 1, "crimson", 2)
                cv.set(x, y + 2, OUTLINE)

    draw_velvet_rope(8, 22)
    draw_velvet_rope(26, 40)

    # --- 3 Brushed Chrome Stanchion Posts & Weighted Disc Bases ---
    for cx in post_centers:
        # Weighted circular/elliptical 3/4 chrome floor base (x=cx-3..cx+3, y=11..13)
        cv.hline(cx - 2, cx + 2, 11, OUTLINE)
        cv.hline(cx - 3, cx + 3, 12, OUTLINE)
        cv.hline(cx - 3, cx + 3, 13, OUTLINE)
        cv.hline(cx - 2, cx + 2, 14, OUTLINE)
        cv.hline(cx - 2, cx + 2, 12, R("vsteel", 5))
        cv.p(cx - 1, 12, "coolwhite", 7)
        cv.hline(cx - 2, cx + 2, 13, R("vsteel", 3))
        cv.p(cx + 2, 13, "vsteel", 1)

        # Vertical cylindrical chrome post shaft (x=cx-1..cx+1, y=2..12)
        cv.vline(cx - 2, 2, 11, OUTLINE)
        cv.vline(cx + 2, 2, 11, OUTLINE)
        cv.vline(cx - 1, 3, 11, R("coolwhite", 6))
        cv.vline(cx, 3, 11, R("vsteel", 5))
        cv.vline(cx + 1, 3, 11, R("vsteel", 2))

        # Rope collar ring at y=5
        cv.hline(cx - 2, cx + 2, 5, R("vsteel", 6))
        cv.p(cx - 1, 5, "white", 7)

        # Glowing cyan VIP LED ring & polished crown finial cap (y=1..3)
        cv.hline(cx - 1, cx + 1, 1, OUTLINE)
        cv.set(cx - 2, 2, OUTLINE)
        cv.set(cx + 2, 2, OUTLINE)
        cv.p(cx - 1, 2, "white", 7)
        cv.p(cx, 2, "coolwhite", 6)
        cv.p(cx + 1, 2, "vsteel", 4)
        cv.p(cx - 1, 3, "cyan", 6)
        cv.p(cx, 3, "cyan", 7)
        cv.p(cx + 1, 3, "cyan", 5)

    return cv.im


# ===========================================================================
# 7. cp-ogv2-in-blade-server-rack.png (32x48)
# ===========================================================================
def gen_blade_server_rack() -> Image.Image:
    """Tall matte-black armored netrunner blade-server rack tower with status LEDs & conduit (32x48)."""
    cv = Canvas(32, 48)

    # Grounded ambient contact shadow (y=45..46)
    cv.hline(3, 28, 45, SHADOW)
    cv.hline(4, 27, 46, OUTLINE)

    # --- Main 3/4 Matte-Black Armored Server Rack Chassis (x=3..28, y=2..45) ---
    # 3/4 visible top roof plane (y=2..8) + front armored rack face (y=9..44)
    draw_box_3d(cv, 3, 2, 26, 7, 36, "wetslate", top_idx=2, hi_idx=4, front_idx=1, sh_idx=0, chamfer=True)

    # Top roof exhaust fan grill & glowing cyan coolant manifold stub
    cv.fill_rect(7, 4, 11, 3, R("ink", 0))
    for gx in range(8, 17, 2):
        cv.vline(gx, 4, 6, R("vsteel", 3))
    cv.fill_rect(20, 4, 5, 3, R("cyan", 2))
    cv.hline(21, 24, 5, R("cyan", 6))

    # Heavy beveled side armor rails with rack-unit mounting rivets (x=4..5 and x=26..27)
    cv.fill_rect(4, 9, 2, 34, R("vsteel", 2))
    cv.fill_rect(26, 9, 2, 34, R("vsteel", 1))
    for ry in range(11, 42, 4):
        cv.p(4, ry, "vsteel", 5)
        cv.p(27, ry, "vsteel", 3)

    # Deep recessed rack interior bay (x=6..25, y=9..43)
    cv.fill_rect(6, 9, 20, 35, OUTLINE)

    # --- Glowing Vertical Liquid-Cooling Conduit inside Right Channel (x=23..24, y=10..42) ---
    cv.vline(23, 10, 42, R("cyan", 6))
    cv.vline(24, 10, 42, R("cyan", 3))
    for cy in (12, 18, 25, 32, 39):
        cv.hline(23, 24, cy, R("vsteel", 5))   # steel pipe clamps
        cv.p(23, cy + 1, "cyan", 7)            # bright coolant pulse

    # --- Bay 1: Top Fiber-Optic Switch & Patch Panel (x=7..21, y=10..15) ---
    cv.fill_rect(7, 10, 15, 6, R("ink", 1))
    cv.hline(7, 21, 10, R("vsteel", 3))
    for px, prmp in ((8, "emerald"), (10, "cyan"), (12, "emerald"), (14, "cyan"), (16, "amber"), (18, "cyan"), (20, "magenta")):
        cv.p(px, 11, prmp, 6)
        cv.p(px, 13, "cyan" if px % 4 == 0 else "emerald", 5)
    # Braided cyan/magenta patch fiber loops at y=14..15
    cv.hline(8, 13, 14, R("cyan", 5))
    cv.hline(15, 20, 14, R("magenta", 5))

    # --- Bay 2: Hot-Swap Vertical Blade-Server Array (x=7..21, y=17..26) ---
    cv.fill_rect(7, 17, 15, 10, R("ink", 0))
    blade_leds = [
        ("cyan", 6, "emerald", 5),
        ("cyan", 7, "cyan", 5),
        ("emerald", 6, "cyan", 5),
        ("red", 6, "amber", 6),       # high-load / alert blade!
        ("cyan", 6, "emerald", 6),
        ("cyan", 7, "cyan", 5),
        ("emerald", 6, "cyan", 6),
    ]
    for bi, (l1_rmp, l1_idx, l2_rmp, l2_idx) in enumerate(blade_leds):
        bx = 7 + bi * 2
        cv.vline(bx, 17, 26, R("vsteel", 3))
        cv.vline(bx + 1, 17, 26, R("ink", 1))
        cv.p(bx, 18, l1_rmp, l1_idx)
        cv.p(bx, 20, l2_rmp, l2_idx)
        cv.p(bx, 24, "vsteel", 5)     # hot-swap eject latch

    # --- Bay 3: Recessed Netrunner OLED Status Strip (x=7..21, y=28..32) ---
    cv.fill_rect(7, 28, 15, 5, R("holoblue", 1))
    cv.hline(7, 21, 28, R("holoblue", 3))
    cv.p(8, 30, "cyan", 6)
    cv.p(9, 29, "cyan", 7)
    cv.p(10, 30, "cyan", 6)
    cv.p(11, 31, "cyan", 5)
    cv.p(12, 29, "magenta", 6)
    cv.p(13, 30, "cyan", 7)
    cv.hline(15, 19, 29, R("emerald", 5))
    cv.hline(15, 18, 31, R("cyan", 5))
    cv.p(20, 30, "red", 6)

    # --- Bay 4: Vented Perforated Steel Mesh & Internal Cooling Fan Glow (x=7..21, y=34..42) ---
    for yy in range(34, 43):
        for xx in range(7, 22):
            if (xx + yy) % 2 == 0:
                cv.p(xx, yy, "vsteel", 2)
            else:
                # Subtle internal cyan fan backlight visible through mesh center
                dist_c = abs(xx - 14) + abs(yy - 38)
                if dist_c <= 2:
                    cv.p(xx, yy, "cyan", 4)
                elif dist_c <= 4:
                    cv.p(xx, yy, "cyan", 2)
                else:
                    cv.p(xx, yy, "ink", 0)

    # Heavy armored rack base plinth & stabilizer feet (y=43..44)
    cv.hline(4, 27, 43, R("vsteel", 3))
    cv.hline(5, 8, 44, R("vsteel", 4))
    cv.hline(23, 26, 44, R("vsteel", 4))

    return cv.im


# ===========================================================================
# 8. cp-ogv2-in-cooling-cryo-tower.png (32x48)
# ===========================================================================
def gen_cooling_cryo_tower() -> Image.Image:
    """Tall cylindrical liquid-nitrogen cryo-cooling tower with frosted cyan core & gauges (32x48)."""
    cv = Canvas(32, 48)

    # Grounded circular/octagonal contact shadow (y=45..46)
    cv.hline(4, 27, 45, SHADOW)
    cv.hline(6, 25, 46, OUTLINE)

    # --- Heavy Lower Gunmetal Manifold Base (x=3..28, y=35..45) ---
    cv.fill_rect(4, 35, 24, 10, OUTLINE)
    cv.vline(3, 37, 43, OUTLINE)
    cv.vline(28, 37, 43, OUTLINE)
    # Cylindrical shaded gunmetal skirt
    for x in range(4, 28):
        if x <= 7:
            c = R("vsteel", 3)
        elif x <= 12:
            c = R("vsteel", 5)
        elif x <= 19:
            c = R("vsteel", 3)
        elif x <= 24:
            c = R("vsteel", 2)
        else:
            c = R("vsteel", 1)
        cv.vline(x, 36, 43, c)
    # Upper base flange lip with frost rime & bolts (y=35..37)
    cv.hline(5, 26, 35, R("vsteel", 5))
    cv.hline(8, 23, 35, R("coolwhite", 6))  # frost condensation along base seal
    for bx in (6, 11, 16, 21, 25):
        cv.p(bx, 37, "vsteel", 6)
    # Recessed dark cryo-pump intake grill & cyan power LEDs at bottom front (y=39..42)
    cv.fill_rect(10, 39, 12, 4, OUTLINE)
    cv.fill_rect(11, 40, 10, 2, R("ink", 1))
    cv.p(12, 40, "cyan", 6)
    cv.p(14, 40, "cyan", 7)
    cv.p(16, 40, "emerald", 5)
    cv.p(19, 40, "amber", 5)
    # Insulated side cryo-feed pipe stub on left (x=4..7, y=39..42)
    cv.fill_rect(4, 39, 3, 3, R("cyanwash", 4))
    cv.p(5, 39, "coolwhite", 7)

    # --- Cylindrical Frosted Glass Cryo-Core & Containment Struts (y=12..34) ---
    # Left & right vertical armored containment struts (x=4..5 and x=26..27)
    cv.fill_rect(4, 12, 2, 23, OUTLINE)
    cv.vline(5, 12, 34, R("vsteel", 4))
    cv.fill_rect(26, 12, 2, 23, OUTLINE)
    cv.vline(26, 12, 34, R("vsteel", 2))

    # Outer outline around glass core (x=6..25, y=12..34)
    cv.vline(6, 12, 34, OUTLINE)
    cv.vline(25, 12, 34, OUTLINE)

    # Cylindrical frosted-glass liquid-nitrogen core shading (x=7..24, y=12..34)
    for y in range(12, 35):
        for x in range(7, 25):
            dist_center = abs(x - 15.5)
            # Helical pulsing electric-cyan cryo vapor wave inside cylinder
            wave = ((x + y * 2) % 7)
            if dist_center >= 7.0:
                col = R("vglass", 2)
            elif dist_center >= 5.0:
                col = R("cyan", 3 if wave < 4 else 4)
            elif dist_center >= 2.5:
                col = R("cyan", 5 if wave < 3 else 4)
            else:
                col = R("cyan", 7 if wave in (0, 1) else 6)
            cv.set(x, y, col)

    # Frosted rime ice crystals clinging to top/bottom inner glass edges
    for fx in (8, 10, 13, 18, 21, 23):
        cv.p(fx, 13, "coolwhite", 7)
        cv.p(fx, 33, "coolwhite", 6)
    # Rising cryo-bubbles & bright core plasma nodes
    for bx, by in ((14, 16), (17, 19), (15, 28), (13, 31), (18, 30)):
        cv.p(bx, by, "white", 7)
    # Crisp vertical cylindrical glass specular highlight at x=9
    cv.vline(9, 13, 21, R("white", 7))
    cv.vline(9, 26, 33, R("white", 7))

    # --- Mid-Height Heavy Gunmetal Compression Flange & Pressure Gauges (y=22..25) ---
    cv.fill_rect(4, 22, 24, 4, OUTLINE)
    cv.hline(5, 26, 23, R("vsteel", 5))
    cv.hline(5, 26, 24, R("vsteel", 3))
    cv.hline(7, 11, 23, R("coolwhite", 6))
    # Twin analog pressure gauges mounted on center-left & center-right of collar!
    # Main circular pressure dial (x=13..17, y=21..25)
    cv.fill_rect(13, 21, 5, 5, OUTLINE)
    cv.fill_rect(14, 22, 3, 3, R("coolwhite", 7))
    cv.p(15, 23, "red", 6)      # red pressure needle
    cv.p(16, 22, "red", 5)
    # Secondary cryo-temp sensor LED block (x=19..22, y=22..24)
    cv.p(20, 23, "cyan", 7)
    cv.p(22, 23, "emerald", 6)

    # --- Heavy 3/4 Cylindrical Dome Cap & Cryo Relief Valve (x=4..27, y=2..12) ---
    cv.fill_rect(5, 5, 22, 8, OUTLINE)
    cv.vline(4, 7, 11, OUTLINE)
    cv.vline(27, 7, 11, OUTLINE)
    cv.hline(7, 24, 4, OUTLINE)
    # 3/4 elliptical top dome surface (y=5..9)
    cv.hline(7, 24, 5, R("vsteel", 6))
    cv.fill_rect(6, 6, 20, 3, R("vsteel", 4))
    cv.hline(8, 23, 7, R("vsteel", 5))
    # Upper containment collar flange & bolts (y=9..11)
    cv.hline(5, 26, 9, R("vsteel", 5))
    cv.hline(5, 26, 10, R("vsteel", 3))
    cv.hline(5, 26, 11, R("vsteel", 1))
    for bx in (6, 10, 15, 21, 25):
        cv.p(bx, 10, "coolwhite", 6)

    # Top-mounted red pressure-relief handwheel & frosted vent nozzle (x=11..20, y=2..6)
    cv.vline(15, 4, 6, R("vsteel", 6))
    cv.vline(16, 4, 6, R("vsteel", 3))
    cv.fill_rect(11, 2, 10, 3, OUTLINE)
    cv.hline(12, 19, 3, R("redvend", 5))
    cv.p(13, 3, "redvend", 6)
    cv.p(18, 3, "redvend", 3)
    # Tiny wisp of cold cyan-white LN2 vapor at vent tip (x=22..23, y=2..3)
    cv.p(22, 3, "cyan", 7)
    cv.p(23, 2, "coolwhite", 6)

    return cv.im


# ===========================================================================
# 9. cp-ogv2-in-tangled-cable-junction.png (32x32)
# ===========================================================================
def gen_tangled_cable_junction() -> Image.Image:
    """Flat walkable industrial high-voltage floor cable junction hub with glowing fiber conduits (32x32)."""
    cv = Canvas(32, 32)

    def draw_conduit_bundle(pts: list[tuple[int, int]], ramp: str, hi_idx: int, lo_idx: int, thick: bool = False) -> None:
        """Draw a low-profile floor conduit with smooth dark contact outline."""
        expanded: list[tuple[int, int]] = []
        for x, y in pts:
            expanded.append((x, y))
            if thick:
                expanded.append((x + 1, y) if abs(x - 16) <= abs(y - 16) else (x, y + 1))
        for x, y in expanded:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < 32 and 0 <= ny < 32 and cv.get(nx, ny) == TRANSPARENT:
                    cv.set(nx, ny, OUTLINE)
        for i, (x, y) in enumerate(pts):
            cv.p(x, y, ramp, hi_idx if (i % 3 != 2) else lo_idx)
            if thick:
                tx, ty = (x + 1, y) if abs(x - 16) <= abs(y - 16) else (x, y + 1)
                cv.p(tx, ty, ramp, max(1, lo_idx - 1))

    # --- Braided Dark Armored Power Conduits Radiating Across the 32x32 Floor ---
    draw_conduit_bundle([(14, y) for y in range(1, 10)], "wetslate", 4, 2, thick=True)
    draw_conduit_bundle([(17, y) for y in range(1, 10)], "vsteel", 4, 2, thick=False)
    draw_conduit_bundle([(15, y) for y in range(22, 31)], "wetslate", 4, 2, thick=True)
    draw_conduit_bundle([(13, y) for y in range(22, 30)], "vsteel", 3, 2, thick=False)
    draw_conduit_bundle([(x, 15) for x in range(1, 10)], "wetslate", 4, 2, thick=True)
    draw_conduit_bundle([(x, 18) for x in range(2, 10)], "vsteel", 3, 2, thick=False)
    draw_conduit_bundle([(x, 14) for x in range(22, 31)], "wetslate", 4, 2, thick=True)
    draw_conduit_bundle([(x, 17) for x in range(22, 30)], "vsteel", 4, 2, thick=False)

    # Organic S-curved glowing cyan & magenta fiber-optic conduits snaking across the floor
    cyan_nw = [(2, 3), (3, 3), (4, 4), (5, 5), (6, 7), (7, 8), (8, 9), (9, 10)]
    cyan_se = [(22, 20), (23, 21), (24, 22), (25, 24), (26, 26), (27, 27), (28, 28), (29, 28)]
    cyan_w = [(1, 12), (2, 12), (3, 13), (4, 13), (5, 13), (6, 14), (7, 14), (8, 14), (9, 14)]
    cyan_s = [(19, 22), (19, 23), (19, 24), (20, 25), (20, 26), (20, 27), (21, 28), (21, 29)]
    for path in (cyan_nw, cyan_se, cyan_w, cyan_s):
        draw_conduit_bundle(path, "cyan", 5, 3)

    mag_ne = [(29, 3), (28, 3), (27, 4), (26, 6), (25, 7), (24, 8), (23, 9), (22, 10)]
    mag_sw = [(9, 21), (8, 22), (7, 23), (6, 24), (5, 26), (4, 27), (3, 28), (2, 28)]
    mag_n = [(11, 2), (11, 3), (12, 4), (12, 5), (12, 6), (13, 7), (13, 8), (13, 9)]
    mag_e = [(22, 19), (23, 19), (24, 19), (25, 18), (26, 18), (27, 19), (28, 19), (29, 19)]
    for path in (mag_ne, mag_sw, mag_n, mag_e):
        draw_conduit_bundle(path, "magenta", 5, 3)

    # Bolted steel floor cable-bridge clamps pinning the 4 cardinal conduit trunks
    for cx, cy, horiz in ((13, 5, True), (13, 26, True), (5, 14, False), (26, 14, False)):
        if horiz:
            cv.fill_rect(cx, cy, 6, 2, R("vsteel", 4))
            cv.p(cx, cy, "vsteel", 6)
            cv.p(cx + 5, cy, "vsteel", 6)
        else:
            cv.fill_rect(cx, cy, 2, 6, R("vsteel", 4))
            cv.p(cx, cy, "vsteel", 6)
            cv.p(cx, cy + 5, "vsteel", 6)

    # --- Central Flush Octagonal Armored Floor Junction Hub (x=9..22, y=9..22) ---
    for y in range(9, 23):
        for x in range(9, 23):
            if (x - 9) + (y - 9) < 2 or (22 - x) + (y - 9) < 2:
                continue
            if (x - 9) + (22 - y) < 2 or (22 - x) + (22 - y) < 2:
                continue
            is_edge = (
                x in (9, 22)
                or y in (9, 22)
                or (x - 9) + (y - 9) == 2
                or (22 - x) + (y - 9) == 2
                or (x - 9) + (22 - y) == 2
                or (22 - x) + (22 - y) == 2
            )
            cv.set(x, y, OUTLINE if is_edge else R("vsteel", 3))

    cv.hline(11, 20, 10, R("vsteel", 5))
    cv.vline(10, 11, 20, R("vsteel", 4))
    cv.hline(11, 20, 21, R("vsteel", 1))
    for bx, by in ((11, 11), (20, 11), (11, 20), (20, 20)):
        cv.p(bx, by, "vsteel", 6)

    # Recessed Smoked-Glass Fiber-Splice Core Window (x=12..19, y=12..19)
    cv.stroke_rect(12, 12, 8, 8, OUTLINE)
    cv.fill_rect(13, 13, 6, 6, R("vglass", 1))
    cv.hline(13, 18, 15, R("cyan", 6))
    cv.vline(15, 13, 18, R("cyan", 5))
    cv.hline(13, 18, 17, R("magenta", 5))
    cv.vline(17, 13, 18, R("magenta", 6))
    cv.p(15, 15, "cyan", 7)
    cv.p(17, 17, "magenta", 7)
    cv.p(14, 14, "emerald", 5)

    return cv.im


# ===========================================================================
# 10. cp-ogv2-in-security-laser-gate.png (48x32)
# ===========================================================================
def gen_security_laser_gate() -> Image.Image:
    """Twin armored megacorp security scanner pylons projecting crisp red/crimson laser beams (48x32)."""
    cv = Canvas(48, 32)

    # Grounded shadows beneath twin armored pylons + subtle flush floor sensor strip
    cv.hline(2, 13, 30, SHADOW)
    cv.hline(34, 45, 30, SHADOW)

    # Ultra-low flush floor alignment sensor rail spanning gate threshold (x=13..34, y=27..28)
    cv.hline(13, 34, 27, R("wetslate", 2))
    cv.hline(13, 34, 28, OUTLINE)
    for sx in range(15, 34, 4):
        cv.p(sx, 27, "red", 4)

    # --- 3 Crisp Horizontal Glowing Red/Crimson Laser Trip-Beams (x=12..35, y=9, 16, 23) ---
    for by in (9, 16, 23):
        for lx in range(12, 36):
            cv.p(lx, by, "red", 7 if (lx % 5 == 0) else 6)
        cv.p(12, by, "white", 7)
        cv.p(35, by, "white", 7)

    def build_pylon(x0: int, is_left: bool) -> None:
        """Build an 11px-wide 3/4 armored megacorp security pylon at x0 (y=3..29)."""
        # Armored floor anchor boot (x0..x0+10, y=25..29)
        draw_box_3d(cv, x0, 25, 11, 2, 3, "vsteel", top_idx=4, hi_idx=5, front_idx=2, sh_idx=1, chamfer=False)
        # Main 3/4 armored pylon tower (x0+1..x0+9 -> 9px wide, y=3..26)
        px0 = x0 + 1
        draw_box_3d(cv, px0, 3, 9, 4, 19, "wetslate", top_idx=3, hi_idx=5, front_idx=1, sh_idx=0, chamfer=True)

        # Brushed steel vertical armor cheek + megacorp red/crimson status beacon on top plane
        cv.vline(px0 + 1, 7, 24, R("vsteel", 4))
        cv.vline(px0 + 7, 7, 24, R("vsteel", 2))
        cv.hline(px0 + 3, px0 + 5, 4, R("red", 6))
        cv.p(px0 + 4, 4, "red", 7)

        # Front status telemetry window (px0+3..px0+5, y=8..23)
        cv.fill_rect(px0 + 3, 8, 3, 16, R("ink", 0))
        cv.p(px0 + 4, 9, "red", 6)
        cv.p(px0 + 4, 12, "cyan", 6)
        cv.p(px0 + 4, 16, "red", 6)
        cv.p(px0 + 4, 19, "emerald", 5)
        cv.p(px0 + 4, 23, "red", 6)

        # Flush armored emitter lens collars seated cleanly on inner pylon wall
        lens_x = (px0 + 8) if is_left else px0
        housing_x = (px0 + 7) if is_left else (px0 + 1)
        for by in (9, 16, 23):
            cv.p(housing_x, by - 1, "vsteel", 5)
            cv.p(housing_x, by, "red", 6)
            cv.p(housing_x, by + 1, "vsteel", 2)
            cv.p(lens_x, by - 1, "red", 3)
            cv.p(lens_x, by, "crimson", 7)
            cv.p(lens_x, by + 1, "red", 3)

    build_pylon(2, is_left=True)
    build_pylon(35, is_left=False)

    return cv.im


# ===========================================================================
# 11. cp-ogv2-in-holo-city-projection-table.png (48x48)
# ===========================================================================
def gen_holo_city_projection_table() -> Image.Image:
    """Octagonal dark gunmetal corporate war-room holotable projecting 3D cyan megacity skyline (48x48)."""
    cv = Canvas(48, 48)

    # --- Grounded Octagonal Floor Shadow (y=43..45) ---
    cv.hline(10, 37, 45, SHADOW)
    cv.hline(8, 39, 44, SHADOW)

    # --- Heavy Octagonal Pedestal Column & 4 Buttress Legs (x=8..39, y=32..44) ---
    cv.fill_rect(11, 32, 26, 12, OUTLINE)
    cv.fill_rect(12, 33, 24, 10, R("wetslate", 1))
    # Left & right angled gunmetal stabilizer struts (x=8..13 and x=34..39, y=34..43)
    cv.fill_rect(8, 35, 6, 9, OUTLINE)
    cv.fill_rect(9, 36, 4, 7, R("vsteel", 3))
    cv.vline(9, 36, 42, R("vsteel", 5))
    cv.fill_rect(34, 35, 6, 9, OUTLINE)
    cv.fill_rect(35, 36, 4, 7, R("vsteel", 2))
    cv.vline(35, 36, 42, R("vsteel", 4))

    # Central glowing holo-core reactor rings under table (x=17..30, y=35..41)
    cv.stroke_rect(16, 35, 16, 7, OUTLINE)
    cv.fill_rect(17, 36, 14, 5, R("holoblue", 1))
    cv.hline(18, 29, 37, R("cyan", 5))
    cv.hline(20, 27, 38, R("cyan", 7))
    cv.hline(18, 29, 39, R("holoblue", 4))
    cv.hline(12, 35, 42, R("vsteel", 3))

    # --- Grand 3/4 Octagonal Gunmetal War-Room Table Chassis (x=2..45, y=16..34) ---
    # Octagonal 3/4 top surface (y=16..29) + 4px thick armored front bevel skirt (y=30..33)
    for y in range(16, 35):
        # Compute octagonal horizontal span for row y
        if y < 21:
            cut = 21 - y          # y=16 -> cut=5 (x=7..40) ... y=20 -> cut=1
        elif y <= 26:
            cut = 0               # full width x=2..45
        elif y <= 30:
            cut = y - 26          # lower front top corner taper (y=30 -> cut=4)
        else:
            cut = (y - 26)        # matching front skirt taper (y=34 -> cut=8)
        xl, xr = 2 + cut, 45 - cut
        cv.hline(xl, xr, y, OUTLINE)
        if 17 <= y <= 29 and xr - xl >= 4:
            fill_c = R("vsteel", 4 if y == 17 else 3)
            cv.hline(xl + 1, xr - 1, y, fill_c)
            cv.set(xl + 1, y, R("vsteel", 5))
            cv.set(xr - 1, y, R("vsteel", 2))
        elif 30 <= y <= 33 and xr - xl >= 4:
            skirt_c = R("vsteel", 5 if y == 30 else (2 if y < 33 else 1))
            cv.hline(xl + 1, xr - 1, y, skirt_c)

    # Tactical operator touch-pads embedded into octagonal rim (West, East, South-West, South-East)
    cv.fill_rect(4, 22, 3, 4, R("ink", 1))
    cv.p(5, 23, "cyan", 6)
    cv.p(5, 24, "emerald", 5)
    cv.fill_rect(41, 22, 3, 4, R("ink", 1))
    cv.p(42, 23, "magenta", 6)
    cv.p(42, 24, "cyan", 6)
    # Front bevel tactical micro-LEDs along y=31..32
    for bx, brmp in ((11, "cyan"), (14, "emerald"), (21, "cyan"), (23, "white"), (24, "white"), (26, "cyan"), (33, "magenta"), (36, "amber")):
        cv.p(bx, 31, brmp, 6)
    cv.hline(18, 29, 32, R("cyan", 5))

    # --- Recessed Octagonal Dark-Glass Holo-Emitter Basin (x=8..39, y=19..28) ---
    for y in range(19, 29):
        cut = max(0, 21 - y, y - 26)
        xl, xr = 8 + cut, 39 - cut
        cv.hline(xl, xr, y, OUTLINE)
        if 20 <= y <= 27:
            cv.hline(xl + 1, xr - 1, y, R("vglass", 0))
    # Glowing cyan/holoblue coordinate grid & target circle on emitter floor
    cv.hline(11, 36, 22, R("holoblue", 3))
    cv.hline(10, 37, 24, R("cyan", 4))
    cv.hline(11, 36, 26, R("holoblue", 3))
    for gx in range(13, 36, 4):
        cv.vline(gx, 20, 27, R("holoblue", 3))
    cv.hline(11, 36, 28, R("cyan", 5))

    # --- Multi-Tower Translucent Cyan/Blue 3D Megacity Skyline Hologram (y=2..26) ---
    def draw_holo_skyscraper(tx: int, ty: int, tw: int, th: int, tier: str = "mid") -> None:
        """Draw a crisp 3/4 translucent scanline holographic skyscraper."""
        if tier == "hero":
            roof_c, edge_c, hi_c, lo_c = R("cyan", 7), R("cyan", 6), R("cyan", 5), R("holoblue", 4)
        elif tier == "bright":
            roof_c, edge_c, hi_c, lo_c = R("cyan", 6), R("cyan", 5), R("cyan", 4), R("holoblue", 3)
        else:
            roof_c, edge_c, hi_c, lo_c = R("holoblue", 6), R("holoblue", 5), R("holoblue", 4), R("cyan", 2)

        # 3/4 roof plane (2px deep)
        cv.fill_rect(tx, ty, tw, 2, roof_c)
        if tw >= 4:
            cv.hline(tx + 1, tx + tw - 2, ty + 1, edge_c)
        for yy in range(ty + 2, ty + th):
            row_c = hi_c if ((yy - ty) % 2 == 0) else lo_c
            cv.hline(tx, tx + tw - 1, yy, row_c)
            cv.set(tx, yy, edge_c)
            cv.set(tx + tw - 1, yy, R("holoblue", 5))

    # Background & outer flank district towers
    draw_holo_skyscraper(10, 14, 4, 11, tier="dim")
    draw_holo_skyscraper(34, 13, 4, 12, tier="dim")

    # Mid-left corporate pyramid-stepped tower (x=14..19, y=8..25)
    draw_holo_skyscraper(14, 9, 5, 16, tier="bright")
    cv.hline(15, 17, 8, R("cyan", 6))
    cv.p(16, 7, "cyan", 7)

    # Mid-right comms tower with tactical magenta target beacon (x=28..33, y=7..25)
    draw_holo_skyscraper(29, 8, 5, 17, tier="bright")
    cv.p(31, 6, "magenta", 7)
    cv.p(31, 7, "magenta", 5)
    # Glowing magenta objective lock box around upper floor
    cv.stroke_rect(28, 10, 7, 4, R("magenta", 5))
    cv.p(31, 11, "magenta", 7)

    # Central Hero Megacorp Arcology Spire (x=20..27, y=4..26) — rises cleanly into top space!
    draw_holo_skyscraper(20, 6, 8, 20, tier="hero")
    # Stepped upper crown & spire needle (y=2..5)
    cv.fill_rect(22, 4, 4, 2, R("cyan", 7))
    cv.vline(23, 2, 3, R("white", 7))
    cv.p(24, 3, "cyan", 7)

    # Holographic skybridge connecting central spire to left tower at y=15
    cv.hline(19, 20, 15, R("cyan", 6))

    # Foreground low holo-blocks & orbital data ring pixels
    draw_holo_skyscraper(16, 19, 3, 7, tier="bright")
    draw_holo_skyscraper(27, 20, 3, 6, tier="bright")
    for ox, oy in ((12, 11), (18, 12), (28, 13), (36, 10)):
        cv.p(ox, oy, "cyan", 6)

    return cv.im


# ===========================================================================
# 12. cp-ogv2-in-capsule-sleep-pod-stack.png (48x48)
# ===========================================================================
def gen_capsule_sleep_pod_stack() -> Image.Image:
    """Kowloon stacked 2-tier modular plastic-steel capsule hotel sleeping pods with ladder (48x48)."""
    cv = Canvas(48, 48)

    # Grounded base contact shadow (y=45..46)
    cv.hline(3, 44, 45, SHADOW)
    cv.hline(4, 43, 46, OUTLINE)

    # --- Modular 3/4 Plastic-Steel Pod Bank Chassis (x=2..45, y=2..45) ---
    # Visible 3/4 top deck (y=2..8) + 2-tier front elevation (y=9..44)
    draw_box_3d(cv, 2, 2, 44, 7, 36, "vsteel", top_idx=4, hi_idx=5, front_idx=3, sh_idx=1, chamfer=True)

    # Top deck HVAC ventilation duct, molded ribs & conduit manifold
    cv.fill_rect(6, 4, 16, 3, R("wetslate", 2))
    cv.hline(7, 20, 4, R("vsteel", 6))
    for rx in range(25, 41, 4):
        cv.vline(rx, 4, 7, R("vsteel", 2))
    cv.fill_rect(38, 4, 5, 3, R("vurethane", 2))
    cv.p(40, 5, "cyan", 6)

    # Molded polymer-steel panel seams dividing Upper Tier (y=9..25), Mid Beam (y=26), Lower Tier (y=27..42)
    cv.hline(3, 44, 25, OUTLINE)
    cv.hline(3, 44, 26, R("vsteel", 5))
    # Right utility service column background (x=34..44, y=9..43)
    cv.fill_rect(34, 9, 10, 34, R("wetslate", 2))
    cv.vline(34, 9, 43, OUTLINE)

    def build_pod_bay(y0: int, pod_num: int, half_shutter: bool) -> None:
        """Build one modular capsule pod opening + digital hatch display in x=4..33, height 15px."""
        # Chamfered capsule aperture frame (x=5..26, y=y0+1..y0+13 -> 22x13)
        ax, ay, aw, ah = 5, y0 + 1, 22, 13
        cv.fill_rect(ax, ay, aw, ah, OUTLINE)
        # Molded rounded polymer gasket rim
        cv.stroke_rect(ax + 1, ay + 1, aw - 2, ah - 2, R("vsteel", 5))
        cv.set(ax, ay, R("vsteel", 3))
        cv.set(ax + aw - 1, ay, R("vsteel", 3))
        cv.set(ax, ay + ah - 1, R("vsteel", 2))
        cv.set(ax + aw - 1, ay + ah - 1, R("vsteel", 2))

        # --- Glowing Cyan Capsule Interior (x=7..24, y=ay+2..ay+10) ---
        ix, iy, iw, ih = ax + 2, ay + 2, aw - 4, ah - 4  # 18x9 interior
        # Perspective cyan-washed capsule ceiling & ribbed side wall
        cv.fill_rect(ix, iy, iw, ih, R("teal", 3))
        cv.hline(ix, ix + iw - 1, iy, R("cyan", 6))       # recessed ceiling LED strip
        cv.hline(ix + 2, ix + iw - 3, iy + 1, R("cyan", 5))
        cv.fill_rect(ix, iy + 2, iw, 4, R("canal_petrol", 3))
        # Interior curved wall ribs & miniature personal wall monitor on back wall
        for rx in (ix + 5, ix + 10, ix + 15):
            cv.vline(rx, iy + 1, iy + 5, R("canal_petrol", 2))
        cv.fill_rect(ix + 11, iy + 2, 4, 3, R("holoblue", 1))
        cv.hline(ix + 12, ix + 13, iy + 3, R("magenta" if half_shutter else "cyan", 6))

        # Cozy capsule pillow (left) + quilted cyan-lit mattress bed (bottom 3px)
        cv.fill_rect(ix, iy + 6, iw, 3, R("cyan", 4))
        cv.hline(ix, ix + iw - 1, iy + 6, R("cyan", 6))   # bright top sheet highlight
        cv.hline(ix, ix + iw - 1, iy + 8, R("teal", 2))
        # Plump cool-white memory-foam pillow at head of pod (left, ix+1..ix+5)
        cv.fill_rect(ix + 1, iy + 5, 5, 2, R("coolwhite", 7))
        cv.hline(ix + 1, ix + 5, iy + 6, R("coolwhite", 5))

        # Optional half-closed smoked smart-glass privacy shutter on lower pod!
        if half_shutter:
            cv.fill_rect(ix, iy, 8, ih, R("vglass", 1))
            cv.vline(ix + 8, iy, iy + ih - 1, R("vsteel", 5))
            # Frosted privacy louvers & diagonal specular glint
            for sy in range(iy + 1, iy + ih - 1, 2):
                cv.hline(ix + 1, ix + 6, sy, R("vglass", 2))
            cv.p(ix + 2, iy + 2, "vglass", 6)
            cv.p(ix + 3, iy + 3, "vglass", 6)
            cv.p(ix + 4, iy + 4, "vglass", 5)

        # --- Digital Hatch OLED Display & Keycard Control Module (x=28..32, y=y0+2..y0+12) ---
        cv.fill_rect(28, y0 + 2, 5, 11, OUTLINE)
        cv.fill_rect(29, y0 + 3, 3, 4, R("holoblue", 1))
        # Crisp pod number / status pixels + VACANT (emerald) vs OCCUPIED (magenta) badge
        cv.p(29, y0 + 4, "cyan", 7)
        cv.p(31, y0 + 4, "cyan", 6)
        if pod_num == 1:
            cv.hline(29, 31, y0 + 6, R("emerald", 6))     # Pod 01: VACANT green bar
        else:
            cv.hline(29, 31, y0 + 6, R("magenta", 6))     # Pod 02: OCCUPIED magenta bar
        # RFID keycard tap pad & environmental dial
        cv.fill_rect(29, y0 + 8, 3, 3, R("vsteel", 2))
        cv.p(30, y0 + 9, "amber" if half_shutter else "cyan", 6)

    build_pod_bay(9, pod_num=1, half_shutter=False)
    build_pod_bay(27, pod_num=2, half_shutter=True)

    # --- Side Bolted Aluminum Access Ladder & Utility Vents (x=35..43, y=9..44) ---
    # Service louvers & caution badge behind/right of ladder (x=41..43)
    for ly in (12, 14, 16, 30, 32, 34):
        cv.hline(41, 43, ly, R("ink", 1))
    cv.fill_rect(41, 21, 2, 3, R("amber", 5))

    # Brushed aluminum vertical ladder rails (x=35..36 and x=39..40) + anti-slip rungs
    cv.vline(35, 9, 44, OUTLINE)
    cv.vline(36, 9, 44, R("coolwhite", 6))
    cv.vline(39, 9, 44, R("coolwhite", 5))
    cv.vline(40, 9, 44, OUTLINE)
    # Top mounting brackets curving onto upper frame
    cv.hline(35, 40, 9, R("vsteel", 6))
    for ry in range(12, 43, 4):
        cv.hline(37, 38, ry, R("coolwhite", 7))
        cv.hline(37, 38, ry + 1, OUTLINE)

    # Bottom armored kickplate with recessed cyan night-guide LEDs (y=42..44)
    cv.hline(3, 33, 42, R("vsteel", 2))
    cv.hline(6, 14, 43, R("cyan", 5))
    cv.hline(19, 27, 43, R("cyan", 5))

    return cv.im


# ===========================================================================
# 13. cp-ogv2-in-neon-window-shrine.png (32x32)
# ===========================================================================
def gen_neon_window_shrine() -> Image.Image:
    """Compact cyberpunk wall-niche kamidana shrine in crimson/charcoal wood with magenta neon torii (32x32)."""
    cv = Canvas(32, 32)

    # Grounded base shadow (y=30)
    cv.hline(3, 28, 30, SHADOW)

    # --- 3/4 Pagoda-Eave Dark Charcoal & Lacquered Crimson Roof Canopy (x=1..30, y=1..7) ---
    cv.hline(4, 27, 1, OUTLINE)
    cv.hline(2, 29, 2, OUTLINE)
    cv.fill_rect(1, 3, 30, 4, OUTLINE)
    # Upturned dark-tile pagoda roof top plane (y=2..5)
    cv.hline(4, 27, 2, R("vkawara", 4))
    cv.hline(3, 28, 3, R("vkawara", 3))
    cv.hline(2, 29, 4, R("vkawara", 2))
    # Brass-gold roof ridge finials & center crest
    cv.p(3, 3, "brass_gold", 6)
    cv.p(28, 3, "brass_gold", 6)
    cv.hline(14, 17, 2, R("brass_gold", 6))
    # Lacquered deep-crimson under-eave beam (y=5..6)
    cv.hline(2, 29, 5, R("aka", 4))
    cv.hline(3, 28, 6, R("aka", 2))

    # --- Shrine Wall-Niche Housing in Dark Charcoal & Crimson Wood (x=3..28, y=7..23) ---
    cv.fill_rect(3, 7, 26, 17, OUTLINE)
    # Outer lacquered crimson wood pillars (x=4, x=27)
    cv.vline(4, 7, 22, R("aka", 3))
    cv.vline(27, 7, 22, R("aka", 2))
    # Deep charcoal-wood sacred recess washed by magenta & cyan glow (x=5..26, y=7..22)
    cv.fill_rect(5, 7, 22, 16, R("vdarkwood", 1))
    cv.fill_rect(7, 8, 18, 13, R("pinkwash", 1))
    for sx in range(8, 25, 4):
        cv.vline(sx, 8, 21, R("vdarkwood", 2))

    # --- Glowing Magenta Neon Torii Gate Rim Inside Niche (x=6..25, y=8..22) ---
    # Upper curved kasagi top rail (y=8..9) + lower nuki crossbar (y=11)
    cv.hline(6, 7, 8, R("magenta", 7))
    cv.hline(24, 25, 8, R("magenta", 7))
    cv.hline(7, 24, 9, R("magenta", 7))
    cv.hline(8, 23, 10, R("magenta", 4))
    cv.hline(8, 23, 11, R("magenta", 6))
    cv.vline(15, 9, 11, R("magenta", 7))  # center gakuzuka tablet strut
    cv.vline(16, 9, 11, R("magenta", 7))
    # Twin vertical glowing neon torii pillars (x=9..10 and x=21..22, y=10..22)
    for tx in (9, 21):
        cv.vline(tx, 10, 22, R("magenta", 6))
        cv.vline(tx + 1, 10, 22, R("magenta", 4))
        cv.p(tx, 11, "white", 7)
        cv.hline(tx - 1, tx + 2, 22, R("vsteel", 2))  # stone/steel pillar shoes

    # --- Central Holo-Offering Sacred Mirror / Cyber-Ofuda (x=13..18, y=13..21) ---
    # Floating translucent cyan holographic sacred diamond/mirror & shide zigzags
    cv.hline(14, 17, 13, R("cyan", 6))
    cv.hline(13, 18, 14, R("cyan", 5))
    cv.hline(13, 18, 15, R("cyan", 7))
    cv.hline(13, 18, 16, R("cyan", 5))
    cv.hline(14, 17, 17, R("cyan", 6))
    cv.p(15, 15, "white", 7)
    cv.p(16, 15, "white", 7)
    # Offering porcelain saucer & golden cyber-fruit/orb on altar (x=14..17, y=19..21)
    cv.hline(15, 16, 19, R("amber", 6))
    cv.hline(14, 17, 20, R("coolwhite", 6))
    cv.hline(14, 17, 21, R("brass_gold", 5))

    # --- Twin Electric Incense Candles Flanking Torii (x=6..7 and x=24..25, y=16..22) ---
    for cx in (6, 24):
        cv.p(cx, 16, "cyan", 7)            # glowing plasma-flame tip
        cv.p(cx + 1, 15, "cyanwash", 5)    # delicate digital incense wisp
        cv.p(cx, 17, "magenta", 6)
        cv.vline(cx, 18, 20, R("coolwhite", 6))
        cv.hline(cx, cx + 1, 21, R("brass_gold", 5))
        cv.hline(cx, cx + 1, 22, R("vsteel", 2))

    # --- Protruding 3/4 Lacquered Offering Shelf & Saisenbako Base (x=2..29, y=23..29) ---
    cv.fill_rect(2, 23, 28, 7, OUTLINE)
    # 3/4 crimson lacquer altar ledge washed with reflected neon magenta & cyan (y=23..25)
    cv.hline(3, 28, 23, R("aka", 5))
    cv.hline(6, 12, 23, R("magenta", 5))
    cv.hline(13, 18, 23, R("cyan", 5))
    cv.hline(19, 25, 23, R("magenta", 5))
    cv.hline(3, 28, 24, R("aka", 3))
    cv.hline(3, 28, 25, R("vdarkwood", 2))

    # Lower charcoal-wood base + center slatted wooden coin-offering box (x=10..21, y=25..28)
    cv.fill_rect(3, 26, 26, 3, R("vdarkwood", 1))
    cv.fill_rect(10, 25, 12, 4, OUTLINE)
    cv.hline(11, 20, 25, R("cedar", 5))   # coin grate top
    cv.p(13, 25, "ink", 0)
    cv.p(16, 25, "ink", 0)
    cv.p(18, 25, "ink", 0)
    cv.fill_rect(11, 26, 10, 2, R("cedar", 3))
    cv.p(15, 27, "brass_gold", 6)         # brass offering lock
    cv.p(5, 27, "cyan", 5)                # subtle cyber power status LED

    return cv.im


# ===========================================================================
# Save, Strict Verification & 4x Labeled Contact Sheet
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


def render_4x_contact_sheet(reports: list[SpriteReport], out_path: Path) -> None:
    """Render a crisp 4x nearest-neighbor labeled QA contact sheet to `/tmp/cp_remake_indoor_4x.png`."""
    cols = 4
    rows = (len(reports) + cols - 1) // cols
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (18, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, rep in enumerate(reports):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Subtle dark nocturnal checker stage so silhouettes & dark outlines read clearly
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(32, 36, 50, 255), outline=(66, 76, 102, 255))
        for cy in range(sy0 + 1, sy1, 16):
            for cx in range(sx0 + 1, sx1, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(sx1 - 1, cx + 15), min(sy1 - 1, cy + 15)],
                        fill=(38, 43, 58, 255),
                    )

        short_name = rep.path.stem.replace("cp-ogv2-in-", "")
        label = f"{idx + 1}. {short_name} ({rep.width}x{rep.height})"
        draw.text((x0 + 10, y0 + 7), label, fill=(226, 236, 250, 255))

        im = Image.open(rep.path).convert("RGBA")
        im_4x = im.resize((rep.width * 4, rep.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im_4x.width) // 2
        py = sy0 + ((sy1 - sy0) - im_4x.height) // 2
        sheet.alpha_composite(im_4x, (px, py))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("cp-ogv2-in-x-ray-lightboard-desk.png", (48, 32), gen_x_ray_lightboard_desk()),
        ("cp-ogv2-in-neon-synth-bar-counter.png", (64, 32), gen_neon_synth_bar_counter()),
        ("cp-ogv2-in-holo-liquor-backbar.png", (64, 48), gen_holo_liquor_backbar()),
        ("cp-ogv2-in-arcade-cabinet-pair.png", (32, 48), gen_arcade_cabinet_pair()),
        ("cp-ogv2-in-dancefloor-neon-rug.png", (64, 48), gen_dancefloor_neon_rug()),
        ("cp-ogv2-in-bouncer-velvet-barrier.png", (48, 16), gen_bouncer_velvet_barrier()),
        ("cp-ogv2-in-blade-server-rack.png", (32, 48), gen_blade_server_rack()),
        ("cp-ogv2-in-cooling-cryo-tower.png", (32, 48), gen_cooling_cryo_tower()),
        ("cp-ogv2-in-tangled-cable-junction.png", (32, 32), gen_tangled_cable_junction()),
        ("cp-ogv2-in-security-laser-gate.png", (48, 32), gen_security_laser_gate()),
        ("cp-ogv2-in-holo-city-projection-table.png", (48, 48), gen_holo_city_projection_table()),
        ("cp-ogv2-in-capsule-sleep-pod-stack.png", (48, 48), gen_capsule_sleep_pod_stack()),
        ("cp-ogv2-in-neon-window-shrine.png", (32, 32), gen_neon_window_shrine()),
    ]

    print(f"Palette loaded: {len(ALLOWED_RGB)} unique RGB colors from {PALETTE_PATH.name}")
    print("-" * 120)
    reports: list[SpriteReport] = []
    for filename, exp_size, im in specs:
        rep = save_and_verify(im, filename, exp_size)
        reports.append(rep)
        print(
            f"{filename:42s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:5.2f} | "
            f"sha256={rep.pixel_sha256}"
        )
    print("-" * 120)
    render_4x_contact_sheet(reports, SHEET_PATH)
    print(f"All {len(reports)} Cyberpunk indoor remake sprites verified PASS. 4x sheet: {SHEET_PATH}")


if __name__ == "__main__":
    main()
