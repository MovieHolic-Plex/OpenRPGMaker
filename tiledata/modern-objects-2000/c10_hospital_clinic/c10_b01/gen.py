#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 Batch c10_b01.

Category: c10_hospital_clinic — Batch c10_b01 (입원실 병상·링거·모니터·간병 기물 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
Perspective: Form-Class A/B/C physical-depth 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict binary-alpha, palette-locked pixel buffer."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def outline_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def shadow_ellipse(self, cx: int, cy: int, rx: int, ry: int, c: tuple[int, int, int, int]) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / max(0.5, float(rx))
                dy = (y - cy) / max(0.5, float(ry))
                if dx * dx + dy * dy <= 1.05:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c10-hosp-bed-std (2x3 = 32x48, Class A)
# Clean modern adjustable hospital bed with pale-blue folded blanket,
# white pillow, chrome side rails, and head panel
# ---------------------------------------------------------------------------
def gen_hosp_bed_std() -> Path:
    c = Canvas(32, 48)
    cw, wh, st, bl, gl, ku, asp = (
        R["coolwhite"], R["white"], R["steel"], R["blue"], R["glass"], R["kuro"], R["asphalt"]
    )

    # Ground contact shadow (top-left light -> shifted +1..2px right/down)
    c.rect(5, 44, 28, 46, asp[1])
    c.hline(6, 27, 47, asp[0])

    # 4 Hospital locking casters
    for wx in (5, 24):
        c.rect(wx, 42, wx + 2, 43, cw[4])      # white wheel hood
        c.rect(wx, 44, wx + 2, 46, ku[1])      # dark rubber tire
        c.set(wx + 1, 45, st[4])               # axle hub
    c.set(8, 43, R["red"][3])                  # brake pedal tab
    c.set(23, 43, R["red"][3])
    c.hline(8, 23, 43, st[2])
    c.hline(9, 22, 42, st[3])

    # Headboard (Class A: 4px top surface y=2..5 + front edge y=6 + recessed front y=7..9)
    c.outline_box(4, 2, 27, 9, cw[0], cw[4])
    c.rect(4, 2, 6, 5, bl[2])
    c.rect(5, 3, 6, 4, bl[4])
    c.rect(25, 2, 27, 5, bl[2])
    c.rect(25, 3, 26, 4, bl[3])
    c.rect(7, 3, 24, 5, cw[5])
    c.hline(7, 24, 5, wh[6])                   # crisp front top lip
    c.hline(5, 26, 6, cw[2])                   # eave shadow
    c.rect(7, 7, 24, 8, bl[4])                 # calm blue accent strip

    # Main bed deck & mattress frame (strictly vertical outer sides x=4..27)
    c.vline(4, 9, 36, cw[0])
    c.vline(27, 9, 36, cw[0])

    # White fitted mattress sheet upper zone (y=9..19)
    c.rect(5, 9, 26, 19, wh[5])
    c.vline(5, 9, 19, wh[6])
    c.vline(26, 9, 19, cw[3])
    c.hline(5, 26, 9, cw[2])

    # Plump white hospital pillow (x=8..23, y=10..16)
    c.rect(8, 17, 24, 17, cw[2])               # pillow cast shadow on sheet
    c.outline_box(8, 10, 23, 16, cw[1], wh[5])
    c.rect(9, 11, 21, 14, wh[6])
    c.hline(10, 21, 15, wh[4])
    c.set(8, 10, wh[4])
    c.set(23, 10, cw[3])
    c.hline(12, 19, 13, wh[4])                 # soft center pillow dimple

    # Folded-back crisp white top sheet collar (y=18..20)
    c.hline(5, 26, 18, cw[2])
    c.rect(5, 19, 26, 20, wh[6])
    c.vline(25, 19, 20, wh[4])
    c.vline(26, 19, 20, cw[3])
    c.hline(5, 26, 21, bl[3])                  # soft shadow under folded collar

    # Pale-blue hospital blanket (3/4 top plane y=22..34, soft organic fabric shading)
    c.rect(5, 22, 26, 33, bl[5])
    c.rect(6, 22, 18, 29, gl[6])               # warm top-left lit blanket crown
    c.vline(5, 22, 33, gl[6])                  # lit left mattress roll
    c.vline(25, 22, 33, bl[4])                 # right side drape roll
    c.vline(26, 22, 33, bl[3])
    c.hline(5, 26, 33, bl[4])                  # tucked foot end of blanket
    # Gentle organic fabric drape creases (non-grid)
    c.hline(8, 15, 26, bl[5])
    c.hline(16, 22, 27, bl[4])
    c.hline(9, 19, 30, bl[4])
    c.set(14, 25, wh[6])                       # subtle fabric sheen

    # Chrome side rails hugging left (x=2..3) and right (x=28..29) strictly vertically
    c.vline(2, 14, 30, st[1])
    c.vline(3, 13, 31, st[6])
    c.set(3, 13, st[4])
    c.set(3, 31, st[3])
    for py in (15, 21, 28):
        c.set(4, py, st[4])
    c.vline(28, 13, 31, st[5])
    c.vline(29, 14, 30, st[1])
    for py in (15, 21, 28):
        c.set(27, py, st[3])

    # Footboard (Class A: 4px 3/4 top surface y=34..37 + 1px front lip y=38 + front face y=39..42)
    c.outline_box(4, 34, 27, 42, cw[0], cw[3])
    c.rect(4, 34, 6, 42, bl[1])
    c.rect(5, 35, 6, 37, bl[4])
    c.rect(5, 38, 6, 41, bl[3])
    c.rect(25, 34, 27, 42, bl[1])
    c.rect(25, 35, 26, 37, bl[3])
    c.rect(25, 38, 26, 41, bl[2])
    c.rect(7, 35, 24, 37, cw[5])
    c.hline(12, 19, 36, st[2])                 # recessed push-handle slot
    c.hline(7, 24, 37, wh[6])                  # 1px front top edge highlight
    c.hline(7, 24, 38, cw[2])                  # 1px eave shadow
    c.rect(7, 39, 24, 41, cw[4])
    c.rect(9, 39, 14, 41, bl[3])               # nurse control panel
    c.set(10, 40, R["green"][5])
    c.set(12, 40, wh[6])
    c.rect(17, 39, 22, 41, wh[6])              # patient chart card
    c.hline(18, 21, 40, bl[4])

    return c.save("mo2k-c10-hosp-bed-std")


# ---------------------------------------------------------------------------
# 2. mo2k-c10-icu-bed-monitor (3x3 = 48x48, Class B)
# Intensive-care motorized bed flanked by a glowing green ECG vital-signs
# monitor and infusion pump tower
# ---------------------------------------------------------------------------
def gen_icu_bed_monitor() -> Path:
    c = Canvas(48, 48)
    cw, wh, st, bl, tl, gr, gl, yl, ku, asp = (
        R["coolwhite"], R["white"], R["steel"], R["blue"], R["teal"],
        R["green"], R["glass"], R["yellow"], R["kuro"], R["asphalt"],
    )

    # Ground contact shadows for monitor tower (left) and ICU bed (right)
    c.rect(3, 43, 14, 46, asp[1])
    c.rect(17, 44, 45, 46, asp[1])
    c.hline(18, 44, 47, asp[0])

    # --- LEFT FLANK (x=1..14): Class B Vital-Signs Monitor + Infusion Pump Tower ---
    c.outline_box(3, 39, 13, 43, st[1], st[4])
    c.hline(4, 12, 40, st[6])                  # 3/4 base top highlight
    c.hline(4, 12, 42, st[2])
    for wx in (3, 7, 11):
        c.rect(wx, 44, wx + 1, 45, ku[1])
        c.set(wx, 44, st[4])

    # Central chrome pole (x=7..8, y=16..39)
    c.vline(7, 16, 39, st[6])
    c.vline(8, 16, 39, st[2])

    # Dual stacked ICU Infusion Pump modules on pole (x=4..12, y=19..33)
    for py in (19, 27):
        c.outline_box(4, py, 12, py + 6, cw[0], cw[4])
        c.hline(5, 11, py + 1, cw[5])
        c.rect(5, py + 2, 8, py + 4, ku[1])
        c.set(6, py + 3, gl[5])
        c.set(7, py + 3, gr[5])
        c.rect(9, py + 2, 11, py + 4, tl[4])
        c.set(10, py + 3, wh[6])

    # Upper ECG Vital-Signs Monitor (x=1..14, y=4..16) — Class B SLIM 1-2px top bezel!
    c.outline_box(1, 4, 14, 16, st[1], cw[3])
    c.hline(2, 13, 4, cw[5])                   # 1px slim top bezel
    c.hline(2, 13, 5, wh[6])                   # 1px crisp front bezel edge
    c.rect(2, 6, 13, 14, ku[0])                # dark OLED screen
    c.hline(2, 13, 10, ku[1])
    # Unbroken glowing green ECG QRS heartbeat waveform
    c.hline(3, 5, 9, gr[4])
    c.set(5, 8, gr[4])
    c.vline(7, 6, 9, gr[5])                    # tall bright R-wave peak
    c.set(6, 9, gr[4])
    c.vline(8, 8, 10, gr[4])
    c.set(9, 8, gr[5])
    c.hline(10, 11, 9, gr[4])
    c.set(12, 7, gr[5])                        # HR digits
    c.set(13, 7, gr[5])
    # Lower cyan SpO2 wave + yellow BP digits + red pulse icon
    for ex, ey in ((3, 12), (4, 11), (5, 11), (6, 12), (7, 12), (8, 11)):
        c.set(ex, ey, gl[5])
    c.hline(11, 12, 12, yl[5])
    c.set(3, 7, R["red"][4])
    c.set(12, 15, gr[5])

    # --- RIGHT/CENTER (x=16..45): Intensive-Care Motorized Bed ---
    for wx in (18, 41):
        c.rect(wx, 42, wx + 2, 43, cw[4])
        c.rect(wx, 44, wx + 2, 46, ku[1])
        c.set(wx + 1, 45, st[5])
    c.hline(21, 40, 43, st[2])
    c.hline(22, 39, 42, st[4])

    # ICU Headboard with teal bumper corners (x=17..44, y=2..9)
    c.outline_box(17, 2, 44, 9, cw[0], cw[4])
    c.rect(17, 2, 20, 6, tl[2])
    c.rect(18, 3, 19, 5, tl[4])
    c.rect(41, 2, 44, 6, tl[2])
    c.rect(42, 3, 43, 5, tl[3])
    c.rect(21, 3, 40, 5, cw[5])
    c.hline(21, 40, 5, wh[6])
    c.hline(18, 43, 6, cw[2])
    c.rect(21, 7, 40, 8, tl[3])

    c.vline(17, 9, 36, cw[0])
    c.vline(44, 9, 36, cw[0])

    # Elevated white ICU mattress upper sheet (y=9..19)
    c.rect(18, 9, 43, 19, wh[5])
    c.vline(18, 9, 19, wh[6])
    c.vline(43, 9, 19, cw[3])
    c.hline(18, 43, 9, cw[2])

    # Wide ICU pillow (x=21..40, y=10..16)
    c.hline(21, 40, 17, cw[2])
    c.outline_box(21, 10, 40, 16, cw[1], wh[5])
    c.rect(22, 11, 38, 14, wh[6])
    c.hline(25, 36, 13, wh[4])

    # Sensor cable & IV tubing bridging neatly from monitor/pump to bed
    c.hline(14, 17, 13, gl[5])
    c.set(18, 14, gl[4])
    c.set(19, 15, gl[4])
    c.set(20, 16, tl[4])
    c.hline(13, 16, 23, cw[4])

    # Folded sheet collar (y=18..20)
    c.hline(18, 43, 18, cw[2])
    c.rect(18, 19, 43, 20, wh[6])
    c.hline(18, 43, 21, tl[3])

    # ICU Teal-Mint clinical blanket (3/4 top plane y=22..34, smooth organic folds)
    c.rect(18, 22, 43, 33, tl[4])
    c.rect(19, 22, 33, 29, tl[5])              # warm top-left lit blanket crown
    c.vline(18, 22, 33, tl[5])
    c.vline(42, 22, 33, tl[3])
    c.vline(43, 22, 33, tl[2])
    c.hline(18, 43, 33, tl[3])
    # Soft organic drape creases
    c.hline(21, 30, 26, tl[4])
    c.hline(31, 39, 27, tl[3])
    c.hline(23, 36, 30, tl[3])

    # Split articulated ICU side rails on left (x=15..16) and right (x=45..46)
    for seg_y0, seg_y1 in ((11, 20), (23, 32)):
        c.vline(15, seg_y0 + 1, seg_y1 - 1, st[2])
        c.vline(16, seg_y0, seg_y1, st[6])
        c.set(16, seg_y1, bl[4])
        c.vline(45, seg_y0, seg_y1, st[5])
        c.vline(46, seg_y0 + 1, seg_y1 - 1, st[1])

    # ICU Motorized Footboard with embedded nurse touchscreen (x=17..44, y=34..42)
    c.outline_box(17, 34, 44, 42, cw[0], cw[3])
    c.rect(17, 34, 20, 42, tl[1])
    c.rect(18, 35, 19, 37, tl[4])
    c.rect(18, 38, 19, 41, tl[3])
    c.rect(41, 34, 44, 42, tl[1])
    c.rect(42, 35, 43, 37, tl[3])
    c.rect(42, 38, 43, 41, tl[2])
    c.rect(21, 35, 40, 37, cw[5])
    c.hline(27, 34, 36, st[2])
    c.hline(21, 40, 37, wh[6])
    c.hline(21, 40, 38, cw[2])
    c.rect(21, 39, 40, 41, cw[4])
    c.rect(23, 39, 30, 41, ku[1])
    c.hline(24, 27, 40, gr[5])
    c.set(29, 40, yl[4])
    c.rect(33, 39, 38, 41, wh[6])
    c.hline(34, 37, 40, tl[3])

    return c.save("mo2k-c10-icu-bed-monitor")


# ---------------------------------------------------------------------------
# 3. mo2k-c10-iv-drip-stand (1x3 = 16x48, Class C)
# Slim chrome 5-caster rolling hospital IV pole hanging two translucent
# saline & nutrient drip bags with tubing
# ---------------------------------------------------------------------------
def gen_iv_drip_stand() -> Path:
    c = Canvas(16, 48)
    st, cw, wh, gl, yl, bl, tl, ku, asp = (
        R["steel"], R["coolwhite"], R["white"], R["glass"],
        R["yellow"], R["blue"], R["teal"], R["kuro"], R["asphalt"],
    )

    # Elliptical ground contact shadow under 5-caster star base
    c.shadow_ellipse(8, 44, 6, 2, asp[1])
    c.hline(5, 11, 46, asp[0])

    # Class C 5-caster star base with front/back 3/4 depth offset!
    c.hline(4, 7, 40, st[2])                   # rear-left leg
    c.hline(8, 11, 40, st[2])                  # rear-right leg
    c.rect(3, 41, 4, 42, ku[2])                # rear-left caster
    c.rect(11, 41, 12, 42, ku[2])              # rear-right caster
    c.hline(3, 7, 42, st[5])                   # front-left leg
    c.set(2, 43, st[6])
    c.hline(8, 12, 42, st[4])                  # front-right leg
    c.set(13, 43, st[4])
    c.rect(2, 44, 3, 45, ku[1])                # front-left caster
    c.set(2, 44, st[5])
    c.rect(12, 44, 13, 45, ku[1])              # front-right caster
    c.set(12, 44, st[4])
    c.rect(7, 40, 8, 43, st[4])                # center hub & 5th front leg
    c.set(7, 41, st[6])
    c.rect(7, 44, 8, 46, ku[1])
    c.set(7, 45, st[5])

    # Slender chrome telescoping pole (x=7..8, y=4..40)
    c.vline(7, 4, 40, st[6])
    c.vline(8, 4, 40, st[2])
    c.rect(6, 24, 9, 26, bl[2])                # blue height-adjustment knob
    c.rect(7, 24, 8, 25, bl[4])
    c.set(6, 25, bl[5])

    # Top ram's-horn twin chrome hooks (y=2..6)
    c.rect(7, 2, 8, 3, wh[6])
    c.hline(3, 6, 3, st[6])
    c.set(2, 4, st[5])
    c.set(2, 5, st[3])
    c.set(4, 4, st[4])
    c.hline(9, 12, 3, st[5])
    c.set(13, 4, st[4])
    c.set(13, 5, st[2])
    c.set(11, 4, st[3])

    # Left Hanging Translucent Saline Bag (x=2..6, y=6..16)
    c.set(4, 5, st[5])
    c.outline_box(2, 6, 6, 16, gl[2], gl[5])
    c.vline(3, 7, 15, gl[6])
    c.hline(3, 5, 7, wh[6])
    c.rect(3, 10, 5, 13, wh[6])
    c.hline(3, 5, 11, bl[4])
    c.rect(4, 17, 4, 19, gl[6])                # drip chamber
    c.set(4, 18, wh[6])
    for tx, ty in ((4, 20), (4, 21), (5, 22), (5, 23), (5, 27), (6, 28), (6, 29), (6, 30)):
        c.set(tx, ty, gl[5])
    c.set(5, 26, tl[4])                        # roller flow clamp

    # Right Hanging Nutrient / Vitamin Amber IV Bag (x=9..13, y=7..17)
    c.set(11, 5, st[4])
    c.set(11, 6, st[4])
    c.outline_box(9, 7, 13, 17, yl[1], yl[4])
    c.vline(10, 8, 16, yl[5])
    c.set(10, 8, wh[6])
    c.rect(10, 11, 12, 14, wh[5])
    c.hline(10, 12, 12, R["orange"][4])
    c.rect(11, 18, 11, 20, cw[5])
    c.set(11, 19, yl[4])
    for tx, ty in ((11, 21), (11, 22), (10, 23), (10, 24), (10, 27), (9, 28), (9, 29), (9, 30), (9, 31)):
        c.set(tx, ty, cw[4])
    c.set(10, 26, bl[4])

    return c.save("mo2k-c10-iv-drip-stand")


# ---------------------------------------------------------------------------
# 4. mo2k-c10-bedside-locker (2x2 = 32x32, Class A)
# Warm cream-and-wood hospital bedside cabinet with rolling meal overbed
# tray holding water carafe, cup, and fruit basket
# ---------------------------------------------------------------------------
def gen_bedside_locker() -> Path:
    c = Canvas(32, 32)
    cr, cd, st, cw, wh, gl, sr, rd, og, yl, ku, asp = (
        R["cream"], R["cedar"], R["steel"], R["coolwhite"], R["white"],
        R["glass"], R["straw"], R["red"], R["orange"], R["yellow"], R["kuro"], R["asphalt"],
    )

    # Ground contact shadow
    c.rect(3, 28, 30, 30, asp[1])
    c.hline(4, 29, 31, asp[0])

    # --- LEFT: Hospital Bedside Cabinet (x=2..17, y=7..29, Class A) ---
    for wx in (3, 15):
        c.rect(wx, 28, wx + 1, 29, ku[1])
        c.set(wx, 28, st[4])

    # 6px deep 3/4 oak wood top surface (y=7..12)
    c.outline_box(2, 7, 17, 12, cd[0], cd[5])
    c.rect(3, 8, 16, 11, cd[5])
    c.hline(3, 14, 8, cd[6])
    c.hline(5, 11, 10, cd[4])
    c.hline(3, 16, 11, cd[6])                  # 1px crisp front edge lip
    c.hline(2, 17, 12, cd[1])

    # Front vertical cream cabinet face (x=2..17, y=13..27)
    c.outline_box(2, 13, 17, 27, cr[0], cr[5])
    c.hline(3, 16, 13, cr[2])                  # 1px eave shadow
    c.vline(3, 14, 26, cr[6])
    c.vline(16, 14, 26, cr[3])

    # Top drawer (y=14..18)
    c.rect(4, 14, 15, 17, cr[5])
    c.hline(4, 15, 18, cr[2])
    c.hline(8, 11, 16, st[6])                  # chrome drawer handle
    c.hline(8, 11, 17, cr[3])

    # Lower cupboard door (y=19..26)
    c.outline_box(4, 19, 15, 26, cr[3], cr[5])
    c.rect(5, 20, 14, 25, cr[5])
    c.vline(5, 20, 25, cr[6])
    c.hline(5, 14, 25, cr[4])
    c.vline(13, 21, 23, st[6])                 # chrome door handle

    # Tissue box on left corner of cabinet top (x=4..9, y=3..9)
    c.outline_box(4, 5, 9, 9, cw[1], wh[5])
    c.hline(5, 8, 6, R["teal"][4])
    c.rect(6, 3, 7, 5, wh[6])
    c.set(5, 4, wh[5])
    c.set(8, 4, wh[6])

    # --- RIGHT: Rolling C-Base Overbed Meal Tray Table (x=13..30, y=2..29) ---
    c.hline(18, 28, 27, st[5])
    c.hline(18, 28, 28, st[2])
    for wx in (18, 28):
        c.rect(wx, 28, wx + 1, 29, ku[1])
        c.set(wx, 28, st[5])
    c.vline(26, 14, 27, st[6])
    c.vline(27, 14, 27, st[2])
    c.set(25, 20, ku[2])

    c.vline(13, 13, 15, cr[2])                 # tray cast shadow on cabinet

    # Overbed Meal Tray Top (Class A: 8px deep 3/4 wood tray x=13..30, y=6..14)
    c.outline_box(13, 6, 30, 14, cd[0], cd[5])
    c.rect(14, 7, 29, 12, cd[4])
    c.hline(14, 29, 7, cd[3])
    c.hline(14, 29, 12, cd[6])                 # front spill-rim highlight
    c.hline(14, 29, 13, cd[3])
    c.hline(14, 29, 15, st[3])

    # 1) Translucent Water Carafe & Cup (x=15..22, y=2..10)
    c.hline(16, 18, 2, wh[6])
    c.outline_box(15, 3, 19, 10, gl[2], gl[4])
    c.vline(16, 4, 9, gl[6])
    c.hline(16, 18, 6, gl[5])
    c.vline(19, 4, 7, wh[5])
    c.rect(20, 7, 22, 10, cw[2])
    c.rect(20, 7, 21, 9, wh[6])
    c.set(21, 7, gl[5])

    # 2) Mini Fruit Basket on right of tray (x=23..29, y=5..11)
    c.hline(23, 29, 8, sr[1])
    c.rect(23, 9, 29, 10, sr[3])
    c.hline(24, 28, 9, sr[4])
    c.hline(24, 28, 11, sr[1])
    c.rect(24, 6, 26, 8, rd[3])                # red apple
    c.set(24, 6, rd[5])
    c.set(25, 5, R["green"][4])
    c.rect(27, 6, 28, 8, og[4])                # sunny orange
    c.set(27, 6, og[5])
    c.set(26, 5, yl[5])                        # banana tip
    c.set(27, 5, yl[4])

    return c.save("mo2k-c10-bedside-locker")


# ---------------------------------------------------------------------------
# 5. mo2k-c10-privacy-screen (3x3 = 48x48, Class C)
# Three-panel folding rolling hospital privacy screen draped in calm
# pastel-mint and cream pleated fabric
# ---------------------------------------------------------------------------
def gen_privacy_screen() -> Path:
    c = Canvas(48, 48)
    tl, cr, ki, st, cw, wh, ku, asp = (
        R["teal"], R["cream"], R["kinari"], R["steel"],
        R["coolwhite"], R["white"], R["kuro"], R["asphalt"],
    )

    posts = [
        (4, 38, True),    # outer left post (forward)
        (17, 36, False),  # left-center hinge post (recessed)
        (30, 36, False),  # right-center hinge post (recessed)
        (43, 38, True),   # outer right post (forward)
    ]

    # Individual Class C caster foot shadows + light broken curtain drop-shadow
    for px, py, fwd in posts:
        sy = 43 if fwd else 40
        c.rect(px - 2, sy, px + 3, sy + 2, asp[1])
    c.hline(7, 15, 44, asp[0])
    c.hline(19, 28, 41, asp[0])
    c.hline(32, 40, 44, asp[0])

    # T-bar caster legs (rear casters higher/darker, front casters lower/brighter)
    for px, py, fwd in posts:
        ry = py + 1
        c.hline(px - 2, px, ry, st[2])
        c.rect(px - 2, ry + 1, px - 1, ry + 2, ku[2])
        c.vline(px, py - 1, py + 4, st[5])
        fy = py + 3
        c.hline(px, px + 2, fy, st[5])
        c.rect(px + 1, fy + 1, px + 2, fy + 3, ku[1])
        c.set(px + 1, fy + 1, st[5])

    def draw_panel(x0: int, x1: int, y_top: int, y_bot: int, is_mint: bool) -> None:
        c.hline(x0, x1, y_top, st[6])
        c.hline(x0, x1, y_top + 1, st[2])
        c.hline(x0, x1, y_bot - 1, st[5])
        c.hline(x0, x1, y_bot, st[1])

        # Open air gap (1px) with silver curtain rings at y_top + 2
        for gx in range(x0 + 1, x1, 2):
            c.set(gx, y_top + 2, st[4])

        fy0, fy1 = y_top + 3, y_bot - 3
        c.hline(x0 + 1, x1 - 1, fy0, cw[1] if is_mint else cr[1])
        c.hline(x0 + 1, x1 - 1, fy1, tl[1] if is_mint else cr[1])

        for x in range(x0 + 1, x1):
            phase = (x - x0) % 3
            if is_mint:
                hc = cr[6] if phase == 0 else (cr[5] if phase == 1 else cr[4])
                bc = tl[5] if phase == 0 else (tl[4] if phase == 1 else tl[3])
                bot_c = tl[4] if phase == 0 else (tl[3] if phase == 1 else tl[2])
            else:
                hc = tl[5] if phase == 0 else (tl[4] if phase == 1 else tl[3])
                bc = cr[6] if phase == 0 else (cr[5] if phase == 1 else ki[3])
                bot_c = cr[5] if phase == 0 else (cr[4] if phase == 1 else cr[2])

            c.vline(x, fy0 + 1, fy0 + 3, hc)
            c.set(x, fy0 + 4, tl[2] if is_mint else cr[2])
            c.vline(x, fy0 + 5, fy1 - 3, bc)
            c.vline(x, fy1 - 2, fy1 - 1, bot_c)

        for x in range(x0 + 1, x1):
            if (x - x0) % 3 == 0:
                c.set(x, fy1, wh[6] if not is_mint else tl[5])

    draw_panel(17, 30, 3, 35, is_mint=False)
    draw_panel(4, 17, 6, 38, is_mint=True)
    draw_panel(30, 43, 6, 38, is_mint=True)

    post_ranges = [
        (4, 6, 38, True),
        (17, 3, 38, False),
        (30, 3, 38, False),
        (43, 6, 38, False),
    ]
    for px, y0, y1, outer_left in post_ranges:
        c.vline(px - 1 if outer_left else px, y0, y1, st[6] if outer_left else st[5])
        c.vline(px if outer_left else px + 1, y0, y1, st[2])
        c.set(px, y0 - 1, wh[6])
    for hx in (17, 30):
        for hy in (10, 22, 32):
            c.rect(hx - 1, hy, hx + 1, hy + 1, st[6])
            c.set(hx + 1, hy + 1, st[2])

    return c.save("mo2k-c10-privacy-screen")


# ---------------------------------------------------------------------------
# 6. mo2k-c10-vitals-cart-mon (2x2 = 32x32, Class B)
# Rolling clinical vitals cart topped with a slim screen displaying crisp
# green heartbeat waveform, SpO2, and blood pressure
# ---------------------------------------------------------------------------
def gen_vitals_cart_mon() -> Path:
    c = Canvas(32, 32)
    cw, wh, st, tl, gr, gl, yl, nv, ku, asp = (
        R["coolwhite"], R["white"], R["steel"], R["teal"],
        R["green"], R["glass"], R["yellow"], R["navy"], R["kuro"], R["asphalt"],
    )

    # Ground contact shadow
    c.rect(5, 28, 28, 30, asp[1])
    c.hline(7, 26, 31, asp[0])

    # Rolling 4-caster H-base (y=25..30)
    for wx in (7, 23):
        c.rect(wx, 26, wx + 1, 27, ku[2])
    c.hline(8, 23, 26, st[3])
    c.hline(6, 25, 27, st[5])
    c.hline(6, 25, 28, st[2])
    for wx in (5, 25):
        c.rect(wx, 28, wx + 1, 30, ku[1])
        c.set(wx, 28, st[6])

    c.rect(14, 24, 17, 27, st[4])
    c.vline(15, 24, 27, st[6])

    # --- LOWER CART / UTILITY TRAY (Class B deep 5px 3/4 top surface y=15..19 + front bin y=20..24) ---
    c.outline_box(5, 15, 26, 24, cw[0], cw[4])
    c.rect(6, 16, 25, 19, cw[5])
    c.hline(6, 25, 19, wh[6])
    c.rect(8, 16, 12, 18, nv[3])               # rolled navy BP cuff
    c.hline(8, 11, 16, nv[4])
    c.rect(20, 15, 23, 18, wh[6])              # wipes canister
    c.hline(20, 23, 15, tl[4])
    c.hline(6, 25, 20, cw[2])
    c.rect(6, 21, 25, 23, cw[4])
    c.hline(6, 25, 21, tl[4])
    c.hline(13, 18, 22, st[6])

    c.rect(14, 13, 17, 16, st[3])
    c.vline(15, 13, 16, st[6])

    # Side basket + probe wand
    c.outline_box(26, 11, 29, 17, st[2], st[4])
    for hy in (9, 11, 13):
        c.set(27, hy, nv[2])
        c.set(28, hy + 1, nv[3])
    c.rect(3, 8, 5, 13, cw[3])
    c.vline(4, 6, 9, wh[6])
    c.set(4, 6, tl[4])

    # --- UPPER VITALS MONITOR (x=5..26, y=2..13, Class B SLIM 1-2px top bezel!) ---
    c.outline_box(5, 2, 26, 13, cw[0], cw[4])
    c.hline(6, 25, 2, cw[5])                   # 1px slim top bezel
    c.hline(6, 25, 3, wh[6])                   # 1px bright front top edge
    c.hline(14, 17, 1, gr[4])
    c.set(15, 1, gr[5])

    # Crisp dark clinical monitor screen (x=7..24, y=4..11)
    c.rect(7, 4, 24, 11, ku[0])
    c.hline(7, 24, 8, ku[1])
    c.vline(19, 4, 11, ku[1])

    # Unbroken Glowing Green ECG Heartbeat Waveform (x=8..18, y=4..7)
    c.hline(8, 11, 7, gr[4])
    c.set(10, 6, gr[4])
    c.vline(12, 4, 7, gr[5])                   # sharp vertical R-wave peak
    c.vline(13, 6, 7, gr[4])
    c.set(14, 5, gr[5])
    c.set(14, 6, gr[4])
    c.hline(15, 18, 7, gr[4])
    c.set(17, 6, gr[5])
    # Green HR numeric readout on right (x=20..23, y=5..6)
    c.rect(20, 5, 21, 6, gr[5])
    c.rect(23, 5, 23, 6, gr[4])

    # Lower Cyan SpO2 wave & Yellow BP numbers
    for wx, wy in ((8, 10), (9, 9), (10, 9), (11, 10), (12, 10), (13, 9), (14, 9), (15, 10), (16, 10), (17, 9)):
        c.set(wx, wy, gl[5])
    c.hline(20, 21, 9, gl[6])
    c.hline(20, 23, 10, yl[5])
    c.set(8, 12, gr[5])
    c.set(11, 12, st[4])
    c.set(13, 12, st[4])
    c.set(15, 12, st[4])
    c.set(23, 12, R["red"][4])

    return c.save("mo2k-c10-vitals-cart-mon")


# ---------------------------------------------------------------------------
# 7. mo2k-c10-oxygen-tank-cart (1x2 = 16x32, Class C)
# Compact green-and-silver medical oxygen cylinder strapped onto a wheeled
# hand dolly with brass pressure gauge
# ---------------------------------------------------------------------------
def gen_oxygen_tank_cart() -> Path:
    c = Canvas(16, 32)
    gr, cw, wh, st, yl, rd, gl, ku, asp = (
        R["green"], R["coolwhite"], R["white"], R["steel"],
        R["yellow"], R["red"], R["glass"], R["kuro"], R["asphalt"],
    )

    # Ground contact shadow
    c.rect(3, 28, 14, 30, asp[1])
    c.hline(4, 13, 31, asp[0])

    # Top curved chrome dolly push-handle loop behind regulator (x=3..12, y=1..27)
    c.hline(5, 10, 1, ku[1])
    c.hline(6, 9, 1, ku[3])
    c.set(4, 2, st[6])
    c.set(11, 2, st[4])
    c.vline(3, 3, 27, st[5])
    c.vline(12, 3, 27, st[3])

    # Flanking dolly rubber wheels at bottom (x=1..3 and x=12..14, y=24..29)
    c.rect(1, 24, 3, 29, ku[1])
    c.vline(2, 25, 28, ku[3])
    c.set(2, 26, st[6])
    c.rect(12, 24, 14, 29, ku[1])
    c.vline(13, 25, 28, ku[2])
    c.set(13, 26, st[5])

    # Brass Pressure Regulator & Dial Gauge at top of cylinder (y=3..7)
    c.rect(7, 4, 8, 7, st[5])
    c.set(7, 5, wh[6])
    c.set(6, 5, yl[4])
    c.set(5, 5, gr[4])
    c.rect(9, 3, 12, 6, yl[3])
    c.set(9, 3, yl[5])
    c.rect(10, 4, 11, 5, wh[6])
    c.set(11, 4, rd[4])

    # Medical Oxygen Cylinder (x=4..11, y=7..28, 8px diameter cylinder!)
    # 1) Brushed silver/white 3/4 elliptical domed shoulder (y=7..12)
    c.hline(6, 9, 7, wh[6])
    c.hline(5, 10, 8, cw[5])
    c.set(5, 8, wh[6])
    c.rect(4, 9, 11, 11, cw[4])
    c.vline(5, 9, 11, wh[6])
    c.vline(6, 9, 12, cw[5])                   # curved 3/4 front elliptical shoulder dip!
    c.vline(7, 9, 12, cw[4])
    c.vline(8, 9, 12, cw[4])
    c.vline(9, 9, 12, cw[3])
    c.vline(10, 9, 11, cw[2])
    c.vline(11, 9, 11, cw[0])
    c.vline(4, 9, 11, cw[1])
    c.set(6, 11, wh[6])

    # 2) Emerald Medical-Green Cylinder Body (y=12..27, preserving curved y=12 center shoulder)
    for y in range(12, 28):
        for x, col in (
            (4, gr[1]),
            (5, gr[4]),
            (6, gr[5]),
            (7, gr[3]),
            (8, gr[3]),
            (9, gr[2]),
            (10, gr[1]),
            (11, gr[0]),
        ):
            if y == 12 and 6 <= x <= 9:
                continue
            c.set(x, y, col)

    # Crisp white medical "O2 / Cross" shoulder label (x=6..9, y=14..17)
    c.rect(6, 14, 9, 17, wh[6])
    c.vline(9, 14, 17, cw[4])
    c.set(7, 15, rd[4])
    c.set(8, 15, gl[4])
    c.hline(7, 8, 16, gr[3])

    # Dolly steel retaining strap & buckle around cylinder waist (x=3..12, y=20..21)
    c.hline(3, 12, 20, st[5])
    c.hline(3, 12, 21, st[2])
    c.rect(7, 20, 8, 21, st[6])

    # Bottom steel dolly toe-plate cradling cylinder base (x=4..11, y=27..29)
    c.hline(4, 11, 27, st[6])
    c.rect(4, 28, 11, 29, st[3])
    c.hline(5, 10, 28, st[4])

    return c.save("mo2k-c10-oxygen-tank-cart")


# ---------------------------------------------------------------------------
# 8. mo2k-c10-wheelchair-hosp (2x2 = 32x32, Class C)
# Crisp chrome-and-navy modern hospital wheelchair with spoked rear wheels,
# footrests, and push handles (Front-facing 3/4 orthographic view)
# ---------------------------------------------------------------------------
def gen_wheelchair_hosp() -> Path:
    c = Canvas(32, 32)
    nv, st, cw, wh, ku, asp = R["navy"], R["steel"], R["coolwhite"], R["white"], R["kuro"], R["asphalt"]

    # Ground contact shadow under wheels & footplates
    c.rect(4, 27, 28, 29, asp[1])
    c.hline(7, 25, 30, asp[0])

    # Top twin push handles & chrome upright posts (x=8..9 and x=22..23, y=2..6)
    for hx in (8, 22):
        c.rect(hx, 2, hx + 1, 3, ku[1])
        c.set(hx, 2, ku[3])
        c.vline(hx, 4, 6, st[6])
        c.vline(hx + 1, 4, 6, st[2])

    # Navy padded vinyl backrest (x=9..22, y=5..14, with 3px 3/4 top cushion thickness)
    c.outline_box(9, 5, 22, 14, nv[0], nv[3])
    c.rect(10, 5, 21, 6, nv[4])                # 3/4 top thickness of padded backrest
    c.hline(10, 21, 7, nv[5])                  # crisp front top bevel
    c.vline(10, 8, 13, nv[4])
    c.vline(21, 8, 13, nv[1])
    # Hospital white asset badge / cross on backrest
    c.rect(14, 9, 17, 11, wh[6])
    c.hline(15, 16, 10, R["blue"][4])

    # Large Spoked Rear Wheels flanking left (x=3..6, y=11..27) and right (x=25..28, y=11..27)
    # Left spoked wheel
    c.rect(3, 12, 4, 26, ku[1])
    c.vline(3, 13, 25, ku[3])
    c.set(4, 11, ku[2])
    c.set(4, 27, ku[0])
    c.vline(5, 13, 25, st[6])                  # gleaming chrome push hand-rim
    for sy in (13, 15, 17, 19, 21, 23, 25):
        c.set(6, sy, cw[5] if sy == 19 else cw[4])
    c.set(5, 19, wh[6])

    # Right spoked wheel
    c.rect(27, 12, 28, 26, ku[1])
    c.vline(27, 13, 25, ku[2])
    c.set(27, 11, ku[1])
    c.set(27, 27, ku[0])
    c.vline(26, 13, 25, st[5])
    for sy in (13, 15, 17, 19, 21, 23, 25):
        c.set(25, sy, cw[4] if sy == 19 else cw[3])
    c.set(26, 19, st[6])

    # Padded Navy Armrests on left (x=6..8, y=11..18) and right (x=23..25, y=11..18)
    for ax, lit in ((6, True), (23, False)):
        c.rect(ax, 11, ax + 2, 14, nv[4] if lit else nv[3])
        c.hline(ax, ax + 2, 11, nv[5] if lit else nv[4])
        c.hline(ax, ax + 2, 14, nv[5])
        c.vline(ax + 1, 15, 22, st[6] if lit else st[5])
        c.vline(ax + 2 if lit else ax, 15, 22, st[2])

    # 3/4 Seat Cushion Top Surface (Class C 5px deep top plane x=9..22, y=14..18 + 2px front lip y=19..20)
    c.rect(9, 14, 22, 18, nv[4])
    c.rect(10, 15, 18, 17, nv[5])
    c.hline(9, 22, 14, nv[2])
    c.hline(9, 22, 18, nv[5])
    c.hline(9, 22, 19, nv[2])
    c.hline(9, 22, 20, nv[0])

    # Chrome folding X-brace undercarriage beneath seat (x=10..21, y=21..25)
    for d in range(5):
        c.set(11 + d * 2, 21 + d, st[5])
        c.set(20 - d * 2, 21 + d, st[4])
    c.rect(15, 23, 16, 23, st[6])

    # Front chrome caster forks, swivel casters, and twin flip-up footrests
    for fx in (7, 23):
        c.vline(fx, 22, 25, st[5])
        c.rect(fx, 26, fx + 1, 29, ku[1])
        c.set(fx, 27, st[6])

    c.vline(9, 21, 26, st[6])
    c.vline(22, 21, 26, st[5])
    c.outline_box(10, 25, 14, 28, ku[0], ku[3])
    c.hline(11, 13, 26, ku[4])
    c.set(11, 26, st[5])
    c.outline_box(17, 25, 21, 28, ku[0], ku[3])
    c.hline(18, 20, 26, ku[4])
    c.set(19, 26, st[5])

    return c.save("mo2k-c10-wheelchair-hosp")


# ---------------------------------------------------------------------------
# 9. mo2k-c10-stretcher-gurney (3x2 = 48x32, Class A)
# Wheeled hospital transport gurney with padded teal mattress, foldable
# chrome rails, and lower oxygen-tank tray
# ---------------------------------------------------------------------------
def gen_stretcher_gurney() -> Path:
    c = Canvas(48, 32)
    tl, cw, wh, st, gr, yl, og, rd, ku, asp = (
        R["teal"], R["coolwhite"], R["white"], R["steel"],
        R["green"], R["yellow"], R["orange"], R["red"], R["kuro"], R["asphalt"],
    )

    # Continuous ground contact shadow
    c.rect(5, 28, 44, 30, asp[1])
    c.hline(7, 42, 31, asp[0])

    # Rear/north foldable chrome side rail peeking behind mattress (x=10..37, y=2..4)
    c.hline(10, 37, 2, st[5])
    c.hline(10, 37, 3, st[2])
    for rx in (11, 19, 28, 36):
        c.vline(rx, 3, 5, st[4])

    # Left head push-handles (x=1..3, y=7..15) & Right foot push-bar (x=44..46, y=8..15)
    c.hline(2, 4, 7, st[6])
    c.vline(1, 8, 14, ku[2])
    c.vline(2, 8, 14, st[5])
    c.hline(2, 4, 15, st[3])

    c.hline(43, 45, 8, st[5])
    c.vline(45, 9, 14, st[4])
    c.vline(46, 9, 14, st[1])
    c.hline(43, 45, 15, st[2])

    # --- MATTRESS & PERIMETER DECK (Class A: 10px deep 3/4 top surface y=4..13 + front face y=14..17) ---
    c.outline_box(4, 4, 43, 15, tl[0], tl[4])
    c.rect(5, 5, 42, 12, tl[4])
    c.rect(5, 5, 28, 10, tl[5])
    # Articulated gurney cushion section seams
    c.vline(16, 5, 14, tl[2])
    c.vline(17, 5, 14, tl[5])
    c.vline(31, 5, 14, tl[2])
    c.vline(32, 5, 14, tl[4])
    c.hline(5, 42, 12, tl[5])
    c.hline(5, 42, 13, tl[3])
    c.hline(5, 42, 14, tl[2])

    # Plump white ER vinyl pillow on left head section (x=6..14, y=5..12)
    c.vline(15, 6, 12, tl[2])
    c.outline_box(6, 5, 14, 12, cw[1], wh[5])
    c.rect(7, 6, 13, 10, wh[6])
    c.hline(8, 12, 8, cw[4])

    # Orange patient safety restraint belt with chrome buckle across torso pad (x=22..24, y=4..15)
    c.rect(22, 4, 24, 15, og[3])
    c.vline(23, 5, 14, og[4])
    c.rect(22, 7, 24, 9, st[6])                # quick-release silver buckle clearly visible above rail
    c.set(23, 8, ku[2])

    # White/steel gurney bumper deck frame (x=3..44, y=15..17)
    c.outline_box(3, 15, 44, 17, cw[0], cw[4])
    c.hline(4, 43, 16, wh[6])
    c.rect(3, 15, 5, 17, rd[3])
    c.set(4, 16, rd[4])
    c.rect(42, 15, 44, 17, rd[2])
    c.set(43, 16, rd[3])

    # Front collapsible chrome side rail (x=10..37, y=11..16)
    c.hline(10, 37, 11, st[6])
    c.hline(10, 37, 12, st[2])
    for rx in (11, 18, 25, 31, 36):
        c.vline(rx, 12, 16, st[5])
        c.set(rx + 1, 15, st[2])
    c.rect(33, 15, 34, 16, og[4])              # orange rail-drop release latch separated on right

    # Hydraulic columns & lower storage tray (x=9..38, y=18..26)
    for px in (12, 34):
        c.rect(px, 18, px + 2, 24, st[3])
        c.vline(px + 1, 18, 24, st[5])

    c.outline_box(9, 23, 38, 26, st[1], st[4])
    c.hline(10, 37, 24, st[5])

    # Horizontal green medical O2 tank cradled on lower tray (x=15..27, y=20..23)
    c.rect(15, 20, 25, 23, gr[3])
    c.hline(15, 25, 20, gr[5])
    c.hline(15, 25, 23, gr[1])
    c.rect(25, 20, 27, 23, cw[5])
    c.set(28, 21, yl[4])
    c.rect(18, 21, 20, 22, wh[6])
    # Folded white linen stack on right of lower tray (x=30..35, y=21..23)
    c.rect(30, 21, 35, 23, wh[6])
    c.hline(30, 35, 22, cw[3])

    # 4 heavy ER swivel casters with white wheel hoods & red/green steer-lock pedals
    for wx, lock_c in ((5, rd[3]), (39, gr[4])):
        rwx = wx + 3 if wx < 20 else wx - 3
        c.rect(rwx, 25, rwx + 1, 27, ku[2])
        c.hline(wx, wx + 3, 24, st[4])
        c.rect(wx, 25, wx + 3, 26, cw[5])
        c.set(wx + 3 if wx < 20 else wx, 25, lock_c)
        c.rect(wx + 1, 27, wx + 2, 29, ku[1])
        c.set(wx + 1, 28, st[5])

    return c.save("mo2k-c10-stretcher-gurney")


# ---------------------------------------------------------------------------
# 10. mo2k-c10-caregiver-sofa (2x2 = 32x32, Class A)
# Compact beige vinyl hospital-room caregiver sleeper sofa with folded
# plaid throw blanket and pillow
# ---------------------------------------------------------------------------
def gen_caregiver_sofa() -> Path:
    c = Canvas(32, 32)
    cr, ki, cd, wh, cw, nv, rd, st, ku, asp = (
        R["cream"], R["kinari"], R["cedar"], R["white"],
        R["coolwhite"], R["navy"], R["red"], R["steel"], R["kuro"], R["asphalt"],
    )

    # Ground contact shadow
    c.rect(3, 28, 29, 30, asp[1])
    c.hline(4, 28, 31, asp[0])

    # Sturdy block legs & front trundle pull-out casters (y=27..29)
    for lx in (3, 27):
        c.rect(lx, 27, lx + 1, 29, cd[1])
        c.set(lx, 28, cd[3])
    for wx in (9, 22):
        c.rect(wx, 28, wx + 1, 29, ku[1])
        c.set(wx, 28, st[4])

    # --- BACKREST (Class A: 4px flat 3/4 top surface y=4..7 + padded front y=8..14) ---
    c.outline_box(3, 4, 28, 14, cr[0], cr[5])
    c.rect(4, 5, 27, 7, cr[5])
    c.hline(4, 22, 5, cr[6])
    c.hline(4, 27, 7, cr[6])
    c.hline(4, 27, 8, cr[2])
    c.rect(4, 9, 15, 13, cr[5])
    c.rect(16, 9, 27, 13, ki[3])
    c.vline(15, 8, 14, cr[2])
    c.vline(16, 8, 14, cr[6])
    c.set(10, 11, cr[2])
    c.set(10, 12, cr[6])
    c.set(21, 11, cr[2])
    c.set(21, 12, cr[5])

    # --- DEEP SLEEPER SEAT DECK (Class A: 7px deep 3/4 seat top plane x=6..25, y=14..20) ---
    c.rect(6, 14, 25, 20, cr[5])
    c.hline(6, 25, 14, cr[2])
    c.rect(6, 15, 16, 19, cr[6])
    c.vline(15, 15, 20, cr[3])
    c.hline(6, 25, 20, cr[6])

    # Front vertical pull-out sleeper trundle base (x=6..25, y=21..27)
    c.rect(6, 21, 25, 27, cr[4])
    c.hline(6, 25, 21, cr[2])
    c.hline(6, 25, 27, cr[0])
    c.outline_box(8, 22, 23, 26, cr[2], cr[4])
    c.rect(14, 23, 17, 25, cd[2])
    c.hline(14, 17, 24, st[5])

    # --- LEFT & RIGHT BOXY ARMRESTS (Strictly vertical x=2..5 & x=26..29, 6px 3/4 top y=10..15) ---
    c.outline_box(2, 10, 5, 27, cr[0], cr[4])
    c.rect(3, 11, 4, 15, cr[6])
    c.hline(3, 4, 16, cd[4])
    c.hline(3, 4, 17, cr[2])
    c.rect(3, 18, 4, 26, cr[5])

    c.outline_box(26, 10, 29, 27, cr[0], cr[3])
    c.rect(27, 11, 28, 15, cr[5])
    c.hline(27, 28, 16, cd[3])
    c.hline(27, 28, 17, cr[1])
    c.rect(27, 18, 28, 26, ki[2])

    # --- STORYTELLING PROPS ON SOFA ---
    # 1) Soft caregiver pillow nestled against left armrest & backrest (x=6..13, y=10..17)
    c.hline(7, 13, 18, cr[3])
    c.outline_box(6, 10, 13, 17, cw[1], wh[5])
    c.rect(7, 11, 11, 15, wh[6])
    c.vline(12, 11, 16, R["blue"][5])
    c.set(9, 13, cw[4])

    # 2) Folded Cozy Plaid Throw Blanket draped over right seat & front edge (x=17..25, y=14..24)
    c.outline_box(17, 14, 25, 24, nv[1], nv[3])
    c.rect(18, 15, 24, 19, nv[4])              # 3/4 top plane of folded blanket
    c.hline(18, 24, 19, nv[5])                 # crisp front fold lip of blanket!
    c.rect(18, 20, 24, 23, nv[2])              # vertical front hanging drape
    for py in (16, 18, 22):
        c.hline(18, 24, py, rd[4] if py < 20 else rd[3])
    for px in (19, 22):
        c.vline(px, 15, 19, cr[6])
        c.vline(px, 20, 23, cr[4])
    for px in (19, 22):
        c.set(px, 16, wh[6])
        c.set(px, 18, cr[6])
    for fx in range(18, 25, 2):
        c.set(fx, 24, cr[5])

    return c.save("mo2k-c10-caregiver-sofa")


# ---------------------------------------------------------------------------
# 4x Labeled QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c10-hosp-bed-std", "Class A | 2x3", gen_hosp_bed_std),
    ("mo2k-c10-icu-bed-monitor", "Class B | 3x3", gen_icu_bed_monitor),
    ("mo2k-c10-iv-drip-stand", "Class C | 1x3", gen_iv_drip_stand),
    ("mo2k-c10-bedside-locker", "Class A | 2x2", gen_bedside_locker),
    ("mo2k-c10-privacy-screen", "Class C | 3x3", gen_privacy_screen),
    ("mo2k-c10-vitals-cart-mon", "Class B | 2x2", gen_vitals_cart_mon),
    ("mo2k-c10-oxygen-tank-cart", "Class C | 1x2", gen_oxygen_tank_cart),
    ("mo2k-c10-wheelchair-hosp", "Class C | 2x2", gen_wheelchair_hosp),
    ("mo2k-c10-stretcher-gurney", "Class A | 3x2", gen_stretcher_gurney),
    ("mo2k-c10-caregiver-sofa", "Class A | 2x2", gen_caregiver_sofa),
]


def build_preview(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 236, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h + 36), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c10_b01 (Hospital Ward Beds, IV, Vitals & Caregiver Props) | 4x QA Sheet",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0 = col * cell_w
        y0 = 36 + row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 34, x0 + cell_w - 6, y0 + cell_h - 8],
            fill=(44, 50, 64, 255),
            outline=(76, 86, 108, 255),
        )
        stage_x0, stage_y0 = x0 + 14, y0 + 42
        stage_x1, stage_y1 = x0 + cell_w - 14, y0 + cell_h - 16
        for ty in range(stage_y0, stage_y1, 16):
            for tx in range(stage_x0, stage_x1, 16):
                shade = (54, 61, 76, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 54, 68, 255)
                draw.rectangle([tx, ty, min(tx + 15, stage_x1), min(ty + 15, stage_y1)], fill=shade)

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        short = item_id.replace("mo2k-c10-", "")
        draw.text((x0 + 8, y0 + 4), f"{idx + 1}. {short}", fill=(240, 244, 252, 255))
        draw.text((x0 + 8, y0 + 18), f"{meta} ({w}x{h}px)", fill=(164, 184, 212, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 38 + ((cell_h - 46) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        generated.append((item_id, meta, p))
        print(f"Generated {p.relative_to(ROOT)}")
    prev = build_preview(generated)
    print(f"Generated 4x preview -> {prev.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
