#!/usr/bin/env python3
"""F61 — Authentic object-gen-v2 Gold Standard Wasteland-Ruins Outdoor Bazaar & Clinic Props C.

Produces ONLY these 4 strict 3/4 top-down pixel-art sprites for `wasteland-ruins`:
  1. wl-f18-prop-chem-med-triage-stall.png     (4x3 = 64x48px, type: "prop")
     Tarp-covered settlement field-medic stall with emerald medical cross emblem
     (green[3..4]), glowing cyan anti-rad vials, bandage rolls and IV pole.
  2. wl-f18-prop-ammo-gunsmith-stall.png       (4x3 = 64x48px, type: "prop")
     Corrugated-tin wasteland gun-runner stall displaying olive ammo cans, brass
     shell belts, scrap rifles and vise.
  3. wl-f18-prop-scrap-searchlight-tripod.png  (3x4 = 48x64px, type: "prop")
     Heavy diesel-wired settlement perimeter searchlight floodlamp on steel
     tripod with wire-mesh lens guard.
  4. wl-f18-prop-fallout-mailbox-bounty-post.png (3x3 = 48x48px, type: "prop")
     Rusted highway signpost and dented mailbox cluster converted into a survivor
     bounty board with pinned map/skull sketches and lantern (zero text).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/wasteland-ruins.json`
    (pv=0, av=0, #000000=0).
  - Emerald/teal medical cross ONLY (`green[3..4]` / `teal[3..4]`) — ZERO
    red-on-white cross anywhere.
  - Zero text/letters/numbers anywhere (pure pictorial sketches & emblems).
  - Material-colored [0] ramp contours (`steel[0]`, `kuro[0]`, `wood[0]`,
    `darkwood[0]`, `cha[0]`, `midori[0]`, `green[0]`, `glass[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "meta_f61.json"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around wasteland-ruins.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 wasteland helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def border_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def cast_ground_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            return inner if d < 0.68 else outer

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. wl-f18-prop-chem-med-triage-stall.png (4x3 tiles = 64x48px)
#    Tarp-covered settlement field-medic stall with emerald medical cross
#    emblem (green[3..4]), glowing cyan anti-rad vials, bandage rolls & IV pole.
# ===========================================================================


def _draw_emerald_cross_patch(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int) -> None:
    """Draw a Geneva-safe emerald/teal medical cross (`green[3..4]`) on pale enamel."""
    green, teal = pal.ramp("green"), pal.ramp("teal")
    white, cool = pal.ramp("white"), pal.ramp("coolwhite")
    cv.rect(cx - 5, cy - 5, cx + 5, cy + 5, green[0])
    cv.rect(cx - 4, cy - 4, cx + 4, cy + 4, white[5])
    cv.hline(cx - 4, cx + 4, cy - 4, white[6])
    cv.hline(cx - 4, cx + 4, cy + 4, cool[2])
    cv.rect(cx - 3, cy - 2, cx + 3, cy + 2, green[1])
    cv.rect(cx - 2, cy - 3, cx + 2, cy + 3, green[1])
    for y in range(cy - 3, cy + 4):
        for x in range(cx - 3, cx + 4):
            if (abs(y - cy) <= 1 and abs(x - cx) <= 3) or (abs(x - cx) <= 1 and abs(y - cy) <= 3):
                col = green[5] if (x == cx and y == cy) else (
                    green[4] if (x <= cx and y <= cy) else (teal[3] if (x > cx and y > cy) else green[3])
                )
                cv.px(x, y, col)


def _draw_triage_canopy_and_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    pave, steel, wood, cedar = pal.ramp("pavement"), pal.ramp("steel"), pal.ramp("wood"), pal.ramp("cedar")
    yellow, moss, midori, green = pal.ramp("yellow"), pal.ramp("moss"), pal.ramp("midori"), pal.ramp("green")
    cha, ink = pal.ramp("cha"), pal.ramp("ink")

    # Grounded 2-tone contact shadow spanning booth + wheeled IV pole (`x=3..61, y=41..46`)
    cv.cast_ground_shadow(27.5, 43.8, 24.5, 3.2, pave[0], pave[1])
    cv.cast_ground_shadow(56.0, 44.0, 5.8, 2.3, pave[0], pave[1])

    # Rear recessed clinic booth shadow cavity + supply shelf (`x=7..47, y=15..27`)
    cv.rect(7, 15, 47, 27, ink[0])
    cv.rect(8, 16, 46, 25, ink[1])
    cv.hline(10, 44, 22, wood[3])
    cv.hline(10, 44, 23, wood[0])
    for bx, col_hi, col_lo in ((13, moss[4], moss[2]), (17, cha[6], cha[3]), (38, green[4], green[2])):
        cv.rect(bx, 18, bx + 2, 21, col_lo)
        cv.px(bx, 18, col_hi)
        cv.px(bx + 1, 17, steel[5])
    cv.rect(23, 18, 33, 21, steel[1])
    cv.rect(24, 18, 32, 20, steel[4])
    cv.hline(24, 32, 18, steel[6])

    # Salvaged steel-pipe vertical corner posts (`x=5..7` & `x=46..48`)
    for px0 in (5, 46):
        cv.rect(px0, 13, px0 + 2, 43, steel[0])
        cv.vline(px0 + 1, 14, 42, steel[4] if px0 == 5 else steel[3])
        cv.px(px0 + 1, 18, cha[4])
        cv.px(px0 + 1, 24, steel[5])

    # Generous 3/4 Sloped Bleached-Canvas & Stitched Sage-Tarp Roof Canopy (`x=3..50, y=2..14`)
    for y in range(2, 14):
        inset = int(round((1.0 - (y - 2) / 11.0) * 4.0))
        x0, x1 = 3 + inset, 50 - inset
        for x in range(x0, x1 + 1):
            if y in (2, 13) or x in (x0, x1):
                cv.px(x, y, yellow[0] if x < 34 else midori[0])
                continue
            in_patch = 34 <= x <= 44 and 4 <= y <= 10
            n = _hnoise(x, y, 61)
            if in_patch:
                if (x in (34, 44) or y in (4, 10)) and (x + y) % 2 == 0:
                    col = yellow[4]  # canvas whip-stitching along sage tarp patch!
                else:
                    col = moss[4] if y < 7 else (moss[3] if y < 9 else moss[2])
            elif (x - x0) % 9 == 0:
                col = yellow[2]
            elif y <= 4:
                col = yellow[5] if x < 28 else yellow[4]
            elif y <= 8:
                col = yellow[4] if (n > 70 and x < 32) else yellow[3]
            else:
                col = yellow[3] if n > 120 else yellow[2]
            cv.px(x, y, col)

    # Painted emerald cross emblem on left canvas roof slope (`green[3..4]`)
    cv.hline(14, 18, 7, green[3])
    cv.vline(16, 5, 9, green[4])
    cv.px(16, 7, green[5])

    # Scalloped 3/4 Tarp Front Valance (`x=3..50, y=13..17`) + Grommets & Guy-Rope
    for x in range(3, 51):
        scallop = 17 if ((x // 4) % 2 == 0) else 16
        for y in range(13, scallop + 1):
            col = midori[0] if (y == scallop or x in (3, 50)) else (
                moss[4] if y == 13 else (midori[3] if (x // 4) % 2 == 0 else midori[2])
            )
            cv.px(x, y, col)
        if x % 8 == 6 and 6 <= x <= 46:
            cv.px(x, 14, steel[5])

    cv.hline(7, 46, 2, cedar[4])
    cv.line(5, 16, 2, 41, cha[5])
    cv.vline(2, 40, 43, steel[2])
    cv.px(2, 40, cha[6])


def _draw_triage_counter_props_and_iv_pole(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel, kuro, ibushi = pal.ramp("steel"), pal.ramp("kuro"), pal.ramp("ibushi")
    wood, cedar = pal.ramp("wood"), pal.ramp("cedar")
    white, cool, cream = pal.ramp("white"), pal.ramp("coolwhite"), pal.ramp("cream")
    yellow, green, teal = pal.ramp("yellow"), pal.ramp("green"), pal.ramp("teal")
    foliage, glass, midori, cha = pal.ramp("foliage"), pal.ramp("glass"), pal.ramp("midori"), pal.ramp("cha")

    # 1) 3/4 Field-Medic Countertop (`x=4..49, y=25..33` — 8px deep 3/4 plane)
    cv.rect(4, 25, 49, 33, steel[0])
    for y in range(26, 32):
        for x in range(5, 49):
            col = (
                (cool[5] if y == 26 else (cool[4] if y < 29 else (steel[5] if y < 31 else steel[4])))
                if x <= 36
                else (cedar[4] if y == 26 else (wood[5] if y < 30 else wood[4]))
            )
            cv.px(x, y, col)
    cv.hline(5, 48, 32, steel[6])

    # 2) Front Corrugated Tin Stall Skirt (`x=5..48, y=33..43`) + Emerald Medical Cross Placard
    cv.rect(5, 33, 48, 43, kuro[0])
    for y in range(34, 43):
        for x in range(6, 48):
            rib = (x - 6) % 4
            col = kuro[2] if y == 34 else (
                ibushi[2] if rib == 0 else (
                    (ibushi[5] if y < 39 else ibushi[4]) if rib == 1 else (
                        (ibushi[4] if y < 40 else ibushi[3]) if rib == 2 else ibushi[1]
                    )
                )
            )
            cv.px(x, y, col)
    _draw_emerald_cross_patch(cv, pal, 27, 38)

    # Left Olive Field-Aid Footlocker & Right Stabilizing Sandbags (`y=37..44`)
    cv.rect(4, 37, 14, 44, midori[0])
    cv.rect(5, 38, 13, 43, midori[3])
    cv.hline(5, 13, 38, midori[5])
    cv.px(9, 40, steel[5])
    cv.hline(8, 10, 41, green[4])
    for sy, sx0, sx1 in ((39, 39, 47), (42, 38, 48)):
        cv.rect(sx0, sy, sx1, sy + 2, yellow[0])
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, yellow[4] if sy == 39 else yellow[3])
        cv.px((sx0 + sx1) // 2, sy + 1, yellow[2])

    # 3) Glowing Cyan Anti-Rad Vials Rack (`x=8..23, y=20..30`)
    cv.hline(8, 23, 30, glass[5])
    cv.hline(9, 22, 31, teal[4])
    cv.rect(8, 25, 23, 29, kuro[0])
    cv.hline(9, 22, 26, steel[3])
    cv.hline(9, 22, 29, steel[2])
    for vx in (10, 14, 17, 20):
        cv.rect(vx, 20, vx + 2, 28, glass[1])
        cv.hline(vx, vx + 2, 20, steel[5])
        cv.px(vx + 1, 20, white[6])
        cv.vline(vx, 21, 27, glass[6])
        cv.vline(vx + 1, 21, 27, foliage[6] if vx in (10, 17) else teal[5])
        cv.px(vx + 1, 23, white[6])
        cv.vline(vx + 2, 21, 27, glass[3])

    # 4) Sterile White Bandage Rolls & Stainless Instrument Tray (`x=26..47, y=22..31`)
    for bx, by in ((26, 25), (31, 25), (28, 22)):
        cv.rect(bx, by, bx + 4, by + 4, cool[0])
        cv.rect(bx + 1, by + 1, bx + 3, by + 3, white[5])
        cv.hline(bx + 1, bx + 3, by + 1, white[6])
        cv.px(bx + 2, by + 1, cream[2])
        cv.hline(bx + 1, bx + 3, by + 3, green[3])
    cv.rect(38, 26, 47, 30, steel[1])
    cv.rect(39, 27, 46, 29, steel[5])
    cv.hline(39, 45, 27, white[6])
    cv.hline(40, 44, 28, glass[6])
    cv.px(45, 28, cha[6])

    # 5) Tall Brushed-Chrome Wheeled IV Pole & Hanging Drip Bags (`x=50..61, y=4..45`)
    cv.line(55, 41, 51, 44, steel[3])
    cv.line(56, 41, 60, 44, steel[3])
    cv.line(55, 41, 53, 42, steel[2])
    cv.line(56, 41, 58, 42, steel[2])
    for wx, wy in ((51, 44), (60, 44), (53, 42), (58, 42)):
        cv.px(wx, wy, steel[5])
        cv.px(wx, wy + 1, kuro[0])

    cv.vline(55, 5, 42, steel[0])
    cv.vline(56, 5, 42, steel[6])
    cv.px(56, 12, white[6])
    cv.px(56, 24, cha[6])
    cv.hline(52, 59, 4, steel[5])
    cv.px(51, 5, steel[4])
    cv.px(60, 5, steel[4])
    cv.px(52, 6, steel[2])
    cv.px(59, 6, steel[2])

    # Left Cyan Anti-Rad IV Bag (`x=50..54, y=7..15`) & Right Saline Bag (`x=57..61, y=7..14`)
    cv.rect(50, 7, 54, 15, glass[1])
    cv.rect(51, 8, 53, 14, teal[5])
    cv.vline(51, 8, 13, glass[6])
    cv.px(52, 9, white[6])
    cv.hline(51, 53, 8, cool[5])
    cv.rect(57, 7, 61, 14, steel[1])
    cv.rect(58, 8, 60, 13, cool[4])
    cv.vline(58, 8, 12, white[6])
    cv.hline(58, 60, 12, teal[4])
    # Connected translucent cyan IV drip line curving smoothly to triage tray
    cv.line(52, 16, 51, 21, glass[5])
    cv.line(51, 21, 47, 26, teal[4])


def build_chem_med_triage_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_triage_canopy_and_frame(cv, pal)
    _draw_triage_counter_props_and_iv_pole(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. wl-f18-prop-ammo-gunsmith-stall.png (4x3 tiles = 64x48px)
#    Corrugated-tin wasteland gun-runner stall displaying olive ammo cans,
#    brass shell belts, scrap rifles and vise.
# ===========================================================================


def _draw_scrap_rifle_horiz(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y: int,
    *,
    length: int = 19,
    scoped: bool = True,
) -> None:
    """Draw a crisp 1x-readable salvaged wasteland rifle (wood stock, steel receiver, barrel)."""
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    yellow = pal.ramp("yellow")

    # Buttstock (`x0..x0+5`) with cloth grip wrap
    cv.rect(x0, y, x0 + 5, y + 2, wood[0])
    cv.hline(x0 + 1, x0 + 4, y, cha[5])
    cv.hline(x0 + 1, x0 + 3, y + 1, cha[3])
    cv.px(x0 + 3, y, yellow[4])  # taped stock band
    # Receiver + box magazine (`x0+6..x0+12`)
    cv.rect(x0 + 6, y - 1, x0 + 12, y + 1, kuro[0])
    cv.hline(x0 + 6, x0 + 11, y - 1, steel[5])
    cv.hline(x0 + 6, x0 + 11, y, steel[3])
    cv.rect(x0 + 8, y + 1, x0 + 10, y + 3, kuro[1])  # curved mag
    cv.px(x0 + 9, y + 2, steel[3])
    if scoped:
        cv.hline(x0 + 7, x0 + 11, y - 2, kuro[2])
        cv.px(x0 + 8, y - 2, steel[6])
    # Perforated scrap barrel shroud & front sight (`x0+13..x0+length`)
    cv.hline(x0 + 12, x0 + length, y - 1, steel[5])
    cv.hline(x0 + 12, x0 + length, y, kuro[0])
    for bx in range(x0 + 13, x0 + length - 1, 2):
        cv.px(bx, y - 1, kuro[2])  # cooling holes / pipe clamp
    cv.px(x0 + length - 1, y - 2, steel[4])


def _draw_gunsmith_roof_and_rack(cv: PixelCanvas, pal: PaletteBank) -> None:
    pave = pal.ramp("pavement")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")
    ink = pal.ramp("ink")

    # Grounded 2-tone contact shadow (`x=2..62, y=41..46`)
    cv.cast_ground_shadow(32.0, 43.8, 28.5, 3.3, pave[0], pave[1])

    # Dark armored pegboard interior cavity (`x=7..54, y=14..27`)
    cv.rect(7, 14, 54, 27, ink[0])
    for y in range(15, 26):
        for x in range(8, 54):
            cv.px(x, y, kuro[1] if (x + y) % 2 == 0 else ink[1])

    # Steel I-beam corner stanchions + angled awning struts (`x=5..7` & `x=53..55`)
    for sx in (5, 53):
        cv.rect(sx, 12, sx + 2, 43, kuro[0])
        cv.vline(sx + 1, 13, 42, steel[3])
        cv.px(sx + 1, 17, cha[4])
        cv.px(sx + 1, 23, steel[5])

    # 3/4 Sloped Corrugated-Tin Roof Canopy (`x=3..57, y=2..15`, 14px deep 3/4 roof plane)
    for y in range(2, 15):
        t = (y - 2) / 12.0
        inset = int(round((1.0 - t) * 3.0))
        x0 = 3 + inset
        x1 = 57 - inset
        for x in range(x0, x1 + 1):
            if y in (2, 14) or x in (x0, x1):
                cv.px(x, y, kuro[0])
                continue
            # Bolted rust-iron repair plate (`x=26..37, y=4..11`) + 4px corrugated tin ribs
            in_rust_plate = 26 <= x <= 37 and 4 <= y <= 11
            rib = (x - 4) % 4
            if in_rust_plate:
                if x in (26, 37) or y in (4, 11):
                    col = cha[1]
                elif (x in (27, 36) and y in (5, 10)):
                    col = steel[5]  # corner rivets
                else:
                    col = aka[5] if y < 7 else (cha[4] if (x + y) % 3 else cha[3])
            else:
                if rib == 0:
                    col = ibushi[2]
                elif rib == 1:
                    col = ibushi[6] if y < 7 else ibushi[5]
                elif rib == 2:
                    col = steel[4] if y < 9 else steel[3]
                else:
                    col = kuro[2]
                # Weathering rust streak near front lip
                if y >= 11 and _hnoise(x, y, 19) > 205:
                    col = cha[3]
            cv.px(x, y, col)

    # Riveted angle-iron front fascia bar (`x=3..57, y=14..15`)
    cv.hline(4, 56, 13, steel[5])
    for rx in range(6, 55, 6):
        cv.px(rx, 13, kuro[1])

    # Back-Wall Mounted Scrap Rifles (`x=10..33, y=17..23`)
    _draw_scrap_rifle_horiz(cv, pal, 10, 17, length=20, scoped=True)
    _draw_scrap_rifle_horiz(cv, pal, 11, 22, length=18, scoped=False)

    # Hanging Gleaming Brass Shell Belts (`x=36..52, y=15..25`)
    for belt_idx, (bx0, bx1, sag_y) in enumerate(((36, 46, 21), (41, 52, 24))):
        span = max(1, bx1 - bx0)
        for x in range(bx0, bx1 + 1):
            u = (x - bx0) / span
            cy = int(round(15 + math.sin(u * math.pi) * (sag_y - 15)))
            cv.px(x, cy - 1, kuro[0])  # steel disintegrating link spine
            if x % 2 == belt_idx % 2:
                cv.px(x, cy, yellow[5])     # gleaming brass casing shoulder
                cv.px(x, cy + 1, cha[6])    # brass body
                cv.px(x, cy + 2, aka[5])    # copper jacketed bullet tip
            else:
                cv.px(x, cy, cha[5])
                cv.px(x, cy + 1, cha[3])


def _draw_gunsmith_counter_ammo_and_vise(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    ibushi = pal.ramp("ibushi")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")

    # 1) Heavy 3/4 Gunsmith Plank & Steel-Mat Workbench Top (`x=4..57, y=25..33`)
    cv.rect(4, 25, 57, 33, dwood[0])
    for y in range(26, 32):
        for x in range(5, 57):
            # Oiled gunsmith steel mat in center (`x=24..44, y=27..31`)
            if 24 <= x <= 44 and 27 <= y <= 31:
                col = kuro[3] if y == 27 else (kuro[2] if (x + y) % 4 else steel[2])
            elif y == 29:
                col = dwood[2]  # horizontal plank seam
            else:
                col = cedar[4] if y == 26 else (wood[4] if y < 29 else wood[3])
            cv.px(x, y, col)
    cv.hline(5, 56, 32, cedar[5])  # sunlit front wood lip

    # 2) Front Riveted Gunmetal Boilerplate Apron (`x=5..55, y=33..43`)
    cv.rect(5, 33, 55, 43, kuro[0])
    for y in range(34, 43):
        for x in range(6, 55):
            if x in (20, 40):
                col = kuro[0]  # vertical armor plate seam
            elif y == 34:
                col = steel[4]
            else:
                col = steel[2] if y < 39 else kuro[2]
            cv.px(x, y, col)
    # Corner rivets + geometric Brass Cartridge Emblem on center armor plate (ZERO text!)
    for rx in (7, 18, 22, 38, 42, 53):
        cv.px(rx, 35, steel[5])
        cv.px(rx, 41, steel[4])
    # Pictorial 3-round brass cartridge silhouette on center front plate (`x=26..34, y=35..41`)
    for cx_b in (27, 30, 33):
        cv.px(cx_b, 35, aka[6])               # pointed copper bullet tip
        cv.vline(cx_b, 36, 37, aka[5])
        cv.rect(cx_b - 1, 38, cx_b, 41, cha[6])  # brass shell casing
        cv.vline(cx_b - 1, 38, 40, yellow[5])

    # 3) Stacked Olive-Drab .50 Cal Steel Ammo Cans on Left Counter (`x=7..23, y=20..31`)
    def _ammo_can(ax: int, ay: int, aw: int = 7, ah: int = 6) -> None:
        cv.rect(ax, ay, ax + aw, ay + ah, midori[0])
        # 3/4 flat lid top (`ay+1..ay+2`) + wire bail handle
        cv.hline(ax + 1, ax + aw - 1, ay + 1, midori[6])
        cv.hline(ax + 1, ax + aw - 1, ay + 2, midori[4])
        cv.hline(ax + 2, ax + aw - 2, ay, steel[4])
        # Front olive body + hinged latch + non-text yellow ochre caliber bar
        cv.rect(ax + 1, ay + 3, ax + aw - 1, ay + ah - 1, midori[3])
        cv.vline(ax + 2, ay + 2, ay + 4, steel[5])  # front cam latch
        cv.hline(ax + 4, ax + aw - 2, ay + 4, cha[7])  # geometric stripe only

    _ammo_can(7, 24, 7, 6)
    _ammo_can(15, 24, 7, 6)
    _ammo_can(11, 19, 7, 6)  # stacked top ammo can

    # 4) Bench-Top Disassembled Scrap Rifle & Spilling Brass Shell Belt (`x=25..44, y=26..38`)
    _draw_scrap_rifle_horiz(cv, pal, 25, 28, length=17, scoped=False)
    # Brass cartridge belt spilling over front edge of workbench (`x=36..42, y=29..38`)
    for i, (bx, by) in enumerate(((37, 30), (38, 31), (38, 33), (39, 35), (39, 37))):
        cv.px(bx - 1, by, kuro[0])
        cv.hline(bx, bx + 2, by, yellow[5] if i % 2 == 0 else cha[6])
        cv.px(bx + 3, by, aka[6])

    # 5) Heavy Cast-Iron Gunsmith Bench Vise on Right Corner (`x=45..57, y=20..35`)
    # Swivel base bolted to counter (`x=46..55, y=26..30`)
    cv.rect(46, 25, 55, 30, kuro[0])
    cv.rect(47, 26, 54, 29, kuro[3])
    # Twin heavy machined steel vise jaws (`x=46..55, y=20..25`) clamping a barrel tube
    cv.rect(46, 21, 50, 25, kuro[0])
    cv.rect(47, 21, 49, 24, steel[5])
    cv.hline(47, 49, 21, white[5])  # rear jaw specular top
    cv.rect(51, 21, 55, 25, kuro[0])
    cv.rect(52, 21, 54, 24, steel[4])
    cv.hline(52, 54, 21, steel[6])  # front sliding jaw top
    # Clamped blued-steel barrel extending sideways through vise jaws (`x=43..58, y=22`)
    cv.hline(43, 58, 22, steel[6])
    cv.hline(43, 58, 23, kuro[1])
    # Projecting lead-screw spindle & diagonal chrome T-bar handle (`x=50..56, y=28..35`)
    cv.rect(51, 28, 53, 32, steel[1])
    cv.px(52, 29, steel[5])
    cv.line(49, 34, 56, 31, steel[6])
    cv.px(49, 34, cha[6])
    cv.px(56, 31, cha[6])

    # Floor-side wooden crate of spent brass shells on right (`x=54..61, y=34..44`)
    cv.rect(54, 34, 61, 44, wood[0])
    cv.rect(55, 35, 60, 37, yellow[5])  # gleaming heaped brass casings on 3/4 crate top
    cv.px(56, 36, cha[6])
    cv.px(59, 35, aka[7])
    cv.rect(55, 38, 60, 43, wood[3])
    cv.hline(55, 60, 40, dwood[1])
    cv.vline(55, 38, 43, ibushi[3])


def build_ammo_gunsmith_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_gunsmith_roof_and_rack(cv, pal)
    _draw_gunsmith_counter_ammo_and_vise(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. wl-f18-prop-scrap-searchlight-tripod.png (3x4 tiles = 48x64px)
#    Heavy diesel-wired settlement perimeter searchlight floodlamp on steel
#    tripod with wire-mesh lens guard.
# ===========================================================================


def _draw_tripod_sandbag_and_diesel_cable(cv: PixelCanvas, pal: PaletteBank) -> None:
    pave = pal.ramp("pavement")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    midori = pal.ramp("midori")
    green = pal.ramp("green")
    yellow = pal.ramp("yellow")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")

    # Grounded 2-tone contact shadow beneath tripod legs + diesel battery pack (`y=51..62`)
    cv.cast_ground_shadow(23.5, 56.5, 19.5, 4.8, pave[0], pave[1])
    cv.cast_ground_shadow(37.5, 58.2, 7.5, 2.8, pave[0], pave[1])

    # 1) Rear Center Tripod Leg (`(23,32) -> (23,52)`) drawn first in cool shadow
    cv.rect(22, 32, 24, 52, kuro[0])
    cv.vline(23, 33, 51, steel[2])
    cv.rect(20, 51, 26, 53, kuro[0])  # rear bolted steel footpad
    cv.hline(21, 25, 52, steel[3])

    # 2) Horizontal Spreader Strut Ring (`x=12..34, y=45..47`) + Khaki Sandbag Ballast
    cv.hline(12, 34, 46, kuro[0])
    cv.hline(13, 33, 45, steel[4])
    # Heavy burlap sandbag slung across spreader bars (`x=16..30, y=43..49`)
    cv.rect(16, 43, 30, 49, yellow[0])
    cv.rect(17, 44, 29, 48, yellow[3])
    cv.hline(18, 28, 44, yellow[4])
    cv.hline(17, 29, 48, yellow[2])
    cv.vline(23, 44, 48, cha[3])  # cinch cord around sandbag waist

    # 3) Splayed Telescoping Front-Left & Front-Right Steel Tripod Legs (`y=32..59`)
    for side, (x_top, y_top, x_bot, y_bot) in ((-1, (20, 32, 6, 58)), (1, (26, 32, 40, 58))):
        steps = y_bot - y_top
        for i in range(steps + 1):
            t = i / steps
            lx = int(round(x_top + (x_bot - x_top) * t))
            ly = y_top + i
            cv.px(lx - 1, ly, kuro[0])
            cv.px(lx + 2, ly, kuro[0])
            # Telescoping collar joint halfway down leg (`t ~ 0.52`)
            if 0.48 <= t <= 0.55:
                cv.px(lx, ly, cha[6])
                cv.px(lx + 1, ly, cha[4])
            else:
                cv.px(lx, ly, steel[5] if side == -1 else steel[4])
                cv.px(lx + 1, ly, steel[3] if side == -1 else steel[2])

        # Heavy bolted steel footpad plate (`3/4` top bevel)
        cv.rect(x_bot - 3, y_bot - 1, x_bot + 3, y_bot + 1, kuro[0])
        cv.hline(x_bot - 2, x_bot + 2, y_bot - 1, steel[5])
        cv.px(x_bot - 2, y_bot, cha[5])
        cv.px(x_bot + 2, y_bot, cha[5])

    # Central Cast-Steel Tripod Crown Hub (`x=18..28, y=29..34`)
    cv.rect(18, 29, 28, 34, kuro[0])
    cv.rect(19, 30, 27, 33, steel[3])
    cv.hline(19, 27, 30, steel[5])
    cv.px(23, 31, cha[6])  # azimuth locking bolt

    # 4) Olive Breaker Junction Box (`x=14..21, y=34..42`) + Diesel Battery/Fuel Pack (`x=31..44, y=49..60`)
    cv.rect(14, 34, 21, 42, midori[0])
    cv.rect(15, 35, 20, 41, midori[3])
    cv.hline(15, 20, 35, midori[5])
    cv.px(16, 37, green[4])  # live emerald power indicator lamp
    cv.px(19, 38, aka[5])    # toggle switch

    # Rusted portable diesel capacitor/junction pack on ground right (`x=31..44, y=49..60`)
    cv.rect(31, 49, 44, 60, kuro[0])
    cv.rect(32, 50, 43, 53, cha[5])     # 3/4 oxidized steel top plane
    cv.hline(32, 43, 50, cha[6])
    cv.rect(34, 48, 36, 50, steel[4])   # terminal posts + carry handle
    cv.hline(38, 42, 48, kuro[2])
    cv.rect(32, 54, 43, 59, steel[2])   # louvered front casing
    for ly in (55, 57):
        cv.hline(33, 39, ly, kuro[1])
    cv.rect(40, 55, 42, 58, aka[4])     # copper terminal busbar

    # Heavy Ribbed Diesel-Generator Power Cable snaking from lamp -> breaker -> ground pack
    cable_pts = [
        (16, 24), (15, 27), (15, 30), (16, 33),
        (18, 42), (20, 46), (23, 50), (26, 53), (29, 55), (31, 56),
        (44, 58), (45, 59), (43, 60), (39, 61),
    ]
    for idx, (cx_p, cy_p) in enumerate(cable_pts):
        cv.rect(cx_p, cy_p, cx_p + 1, cy_p + 1, kuro[0])
        cv.px(cx_p, cy_p, cha[6] if idx % 4 == 1 else kuro[3])


def _draw_searchlight_drum_and_mesh_lens(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    ibushi = pal.ramp("ibushi")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")
    glass = pal.ramp("glass")
    white = pal.ramp("white")

    # 1) U-Shaped Trunnion Swivel Yoke (`x=9..37, y=17..30`) cradling the floodlamp
    cv.rect(12, 27, 34, 29, kuro[0])
    cv.hline(13, 33, 28, steel[4])
    cv.rect(9, 17, 12, 28, kuro[0])
    cv.vline(10, 18, 27, steel[4])
    cv.rect(35, 18, 37, 28, kuro[0])
    cv.vline(36, 19, 27, steel[3])

    # 2) Deep 3/4 Cylindrical Steel Drum Barrel (`x=8..30, y=4..26`, angled toward front-right)
    def _drum_rear(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return kuro[0]
        # Riveted cooling louvers & military olive/gunmetal bands
        is_band = x in (12, 18)
        if ny < -0.52:
            return steel[6] if not is_band else ibushi[6]
        if ny < -0.15:
            return midori[4] if not is_band else steel[5]
        if ny < 0.30:
            return midori[3] if (x + y) % 3 else midori[2]
        if ny < 0.65:
            return kuro[2] if not is_band else steel[2]
        return kuro[1]

    for step in range(11):
        u = step / 10.0
        cx = 12.5 + u * 12.5
        cy = 14.5 + u * 1.5
        cv.fill_ellipse(cx, cy, 7.2, 9.8, _drum_rear)

    # Top Steel Carry Bail Handle & Heat-Vent Louver Cap on Drum Crown (`x=14..24, y=2..6`)
    cv.rect(15, 2, 23, 5, kuro[0])
    cv.hline(16, 22, 3, steel[6])
    cv.vline(15, 3, 5, steel[4])
    cv.vline(23, 3, 5, steel[3])
    # Side brass elevation locking handwheel (`x=7..11, y=15..19`)
    cv.rect(7, 15, 11, 19, cha[1])
    cv.rect(8, 16, 10, 18, cha[6])
    cv.px(8, 16, yellow[5])

    # 3) Large 3/4 Circular/Elliptical Floodlamp Bezel, Glowing Lens & Wire-Mesh Guard!
    # (`cx=27.0, cy=16.0, rx=10.5, ry=10.8`)
    def _bezel_and_lens(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.90:
            return kuro[0]
        # Outer riveted steel bezel ring (`0.74 < d <= 0.90`)
        if d > 0.74:
            if (x + y) % 7 == 0:
                return cha[5]  # rust/brass bezel clasp
            return steel[6] if (nx + ny) < -0.2 else (steel[4] if ny < 0.3 else steel[2])
        # Inner parabolic reflector bevel (`0.56 < d <= 0.74`)
        if d > 0.56:
            return glass[6] if (nx + ny) < -0.15 else glass[4]
        # High-intensity illuminated halogen/arc floodlamp core (`d <= 0.56`)
        if d < 0.24:
            return white[6]
        if d < 0.40:
            return yellow[5] if ny >= 0 else white[6]
        return aka[7] if (nx > 0.1 and ny > 0.1) else glass[6]

    cv.fill_ellipse(27.0, 16.0, 10.5, 10.8, _bezel_and_lens)

    # 4) Crisp Protective Wire-Mesh Lens Guard Cage across the Floodlamp Face!
    # Vertical & horizontal curved steel wire guard bars spaced every 4px inside the bezel
    for x in range(18, 37):
        for y in range(7, 26):
            nx = (x - 27.0) / 8.3
            ny = (y - 16.0) / 8.6
            if nx * nx + ny * ny <= 1.0:
                on_v_wire = (x - 19) % 4 == 0
                on_h_wire = (y - 8) % 4 == 0
                if on_v_wire and on_h_wire:
                    cv.px(x, y, steel[5])  # welded wire intersection glint
                elif on_v_wire or on_h_wire:
                    cv.px(x, y, kuro[2] if (nx * nx + ny * ny) > 0.22 else steel[3])

    # Four bolted steel rim clamps anchoring the wire-mesh guard (`N, S, W, E`)
    for cx_m, cy_m in ((27, 6), (27, 26), (17, 16), (37, 16)):
        cv.rect(cx_m - 1, cy_m - 1, cx_m + 1, cy_m + 1, kuro[0])
        cv.px(cx_m, cy_m, steel[6])


def build_scrap_searchlight_tripod(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_tripod_sandbag_and_diesel_cable(cv, pal)
    _draw_searchlight_drum_and_mesh_lens(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. wl-f18-prop-fallout-mailbox-bounty-post.png (3x3 tiles = 48x48px)
#    Rusted highway signpost and dented mailbox cluster converted into a
#    survivor bounty board with pinned map/skull sketches and lantern (zero text).
# ===========================================================================


def _draw_highway_post_base_and_mailboxes(cv: PixelCanvas, pal: PaletteBank) -> None:
    pave = pal.ramp("pavement")
    concrete = pal.ramp("concrete")
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    ibushi = pal.ramp("ibushi")
    kuro = pal.ramp("kuro")
    blue = pal.ramp("blue")
    midori = pal.ramp("midori")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    yellow = pal.ramp("yellow")
    wood = pal.ramp("wood")

    # Grounded 2-tone contact shadow (`x=4..44, y=40..46`)
    cv.cast_ground_shadow(23.5, 43.2, 18.5, 3.2, pave[0], pave[1])

    # 1) Cracked Concrete Highway Footing & Rusted Rebar Cairn (`x=12..34, y=38..45`)
    def _footing(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return stone[0]
        if ny < -0.25:
            return concrete[4] if (x + y) % 3 else concrete[3]
        if (x - y) % 7 == 0:
            return cha[3]  # rust stain from post
        return concrete[2] if nx < 0.2 else stone[1]

    cv.fill_ellipse(23.0, 41.6, 10.5, 3.6, _footing)
    # Exposed bent rebar loop sticking out of concrete chunk (`x=14..16, y=38..41`)
    cv.vline(15, 38, 40, cha[4])
    cv.px(16, 38, cha[6])

    # 2) Perforated Steel U-Channel Highway Post + Timber Strut (`x=21..25, y=9..42`)
    cv.rect(21, 9, 25, 42, kuro[0])
    for y in range(10, 42):
        cv.px(22, y, steel[4] if y % 3 else cha[4])
        cv.px(23, y, kuro[1] if y % 2 == 0 else steel[2])  # U-channel perforation holes
        cv.px(24, y, cha[3] if y > 28 else steel[3])

    # Welded pipe cross-arm supporting the two dented mailboxes (`x=10..34, y=36..38`)
    cv.rect(10, 36, 34, 38, kuro[0])
    cv.hline(11, 33, 37, cha[4])

    # 3) Left Dented Chipped-Blue Rural Tunnel Mailbox (`x=4..19, y=28..37`)
    # 3/4 rounded barrel roof (`y=28..31`) + dented side body (`y=31..36`)
    cv.rect(5, 29, 19, 36, blue[0])
    cv.hline(6, 18, 28, blue[0])
    cv.hline(6, 18, 29, blue[5])  # sunlit 3/4 curved tunnel top
    cv.hline(6, 18, 30, blue[4])
    for y in range(31, 36):
        for x in range(6, 19):
            # Heavy rust patches & dent crease on rural blue paint
            if (11 <= x <= 14 and 31 <= y <= 33) or (x >= 16 and y >= 34):
                col = aka[4] if y == 31 else cha[3]
            else:
                col = blue[3] if y < 34 else blue[2]
            cv.px(x, y, col)
    # Slightly ajar front mailbox door on left (`x=4..8, y=30..36`) showing rolled bounty scrolls!
    cv.rect(4, 30, 8, 36, kuro[0])
    cv.rect(5, 31, 7, 35, kuro[1])
    cv.hline(5, 7, 32, yellow[5])  # rolled parchment scroll sticking out!
    cv.hline(5, 6, 34, aka[6])
    # Raised red-rust metal signal flag (`x=15..17, y=25..31`)
    cv.vline(15, 25, 31, cha[2])
    cv.rect(15, 25, 17, 27, aka[4])
    cv.px(16, 25, aka[6])

    # 4) Right Tilted Olive/Galvanized Scrap Drop-Box (`x=26..39, y=30..38`)
    cv.rect(26, 30, 39, 38, kuro[0])
    cv.hline(27, 38, 31, ibushi[5])  # 3/4 top lid plane
    cv.hline(27, 38, 32, midori[4])
    cv.rect(27, 33, 38, 37, midori[2])
    cv.hline(29, 36, 33, kuro[0])    # mail drop slot opening
    cv.px(31, 35, cha[5])            # rusted padlock
    cv.px(31, 36, cha[6])

    # Diagonal wooden brace supporting bounty board (`(14,29) -> (21,36)`)
    cv.line(14, 29, 21, 35, wood[3])
    cv.line(15, 29, 21, 34, wood[0])


def _draw_bounty_board_sketches_and_lantern(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    blue = pal.ramp("blue")
    green = pal.ramp("green")
    red = pal.ramp("red")

    # 1) Top Rusted Highway Route/Warning Diamond Sign (`cx=23, cy=7` — ZERO text/numbers!)
    for dy in range(-5, 6):
        span = 5 - abs(dy)
        y = 7 + dy
        for dx in range(-span, span + 1):
            x = 23 + dx
            if abs(dx) == span:
                col = cha[1]
            elif abs(dx) == span - 1:
                col = kuro[1]  # inner highway diamond border line
            elif dx == 0 and -2 <= dy <= 2:
                col = kuro[1]  # pure geometric road-fork stem (NO letters/digits!)
            elif abs(dx) == 1 and dy == -2:
                col = kuro[1]  # road-fork chevron prongs
            elif dx > 1 and dy > 0:
                col = cha[4]   # oxidized rust patch
            else:
                col = cha[7] if dy <= 0 else cha[6]
            cv.px(x, y, col)
    cv.px(21, 5, kuro[0])   # bullet hole dent with bare-steel glint
    cv.px(20, 5, steel[6])

    # 2) 3/4 Patched Salvaged-Plank Survivor Bounty Board (`x=7..36, y=12..29`)
    cv.rect(7, 12, 36, 29, dwood[0])
    # 3px-deep 3/4 top timber hood & plank bevel (`y=12..14`)
    cv.hline(8, 35, 12, dwood[0])
    cv.hline(8, 35, 13, cedar[5])
    cv.hline(8, 35, 14, wood[4])
    # Plank interior (`x=8..35, y=15..28`) with horizontal board seams & iron corner straps
    for y in range(15, 29):
        is_seam = y in (19, 24)
        for x in range(8, 36):
            if is_seam:
                col = dwood[1]
            else:
                # Warm golden lantern spill on right planks (`x >= 31`)
                if x >= 32 and 16 <= y <= 25:
                    col = cha[6] if x >= 34 else cedar[4]
                else:
                    col = wood[3] if (x + y) % 5 else wood[2]
            cv.px(x, y, col)
    for sx in (8, 34):
        cv.rect(sx, 14, sx + 1, 16, steel[3])
        cv.rect(sx, 26, sx + 1, 28, cha[4])

    # 3) Pinned Raider Skull Sketch (`x=10..18, y=15..25` — Pure Pictorial Skull, ZERO text!)
    cv.rect(10, 15, 18, 25, wood[0])
    cv.rect(11, 16, 17, 24, cream[5])
    cv.hline(11, 17, 16, white[6])
    cv.px(14, 15, green[4])  # emerald-head pushpin
    # Crisp 5x5 pixel raider skull drawing (`x=12..16, y=18..23`)
    cv.rect(12, 18, 16, 21, kuro[1])     # cranium silhouette
    cv.rect(13, 18, 15, 20, white[6])    # white bone dome
    cv.px(12, 19, white[5])
    cv.px(16, 19, cream[4])
    cv.px(13, 20, kuro[0])               # left eye socket
    cv.px(15, 20, kuro[0])               # right eye socket
    cv.px(14, 21, cream[5])              # nasal bridge
    cv.hline(13, 15, 22, white[5])       # jaw teeth row
    cv.px(14, 23, kuro[2])               # jaw cleft

    # 4) Pinned Wasteland Route Map Sketch (`x=20..32, y=15..24` — River + Trail + X, ZERO text!)
    cv.rect(20, 15, 32, 24, dwood[1])
    cv.rect(21, 16, 31, 23, yellow[4])
    cv.hline(21, 30, 16, yellow[5])
    cv.px(31, 23, orange[3])             # dog-eared map corner
    cv.px(26, 15, cha[6])                # brass tack
    # Winding blue irradiated river across map (`(22,22) -> (30,17)`)
    for rx, ry in ((22, 22), (23, 21), (24, 21), (25, 20), (26, 19), (27, 19), (28, 18), (29, 17)):
        cv.px(rx, ry, blue[4] if rx % 2 == 0 else blue[3])
    # Green settlement oasis dot + dotted trail + tiny hazard X (`red[3]` on tan map, NOT cross!)
    cv.px(23, 18, green[4])
    cv.px(25, 18, cha[3])
    cv.px(27, 21, cha[3])
    for dx_x, dy_x in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)):
        cv.px(29 + dx_x, 21 + dy_x, red[3])

    # Small pinned triangular hazard/compass scrap at bottom center (`x=20..26, y=25..28`)
    cv.rect(20, 25, 26, 28, orange[4])
    cv.px(23, 25, steel[5])
    cv.hline(22, 24, 27, cha[2])
    cv.px(23, 26, cha[2])

    # 5) Hanging Warm Kerosene Hurricane Lantern on Right Iron Arm (`x=36..44, y=12..26`)
    cv.hline(36, 41, 13, kuro[0])
    cv.hline(36, 40, 12, steel[4])       # forged bracket bar
    cv.px(40, 14, cha[5])                # wire bail hook
    # Lantern chimney cap (`x=38..42, y=15..17`) + wire cage globe (`x=37..43, y=17..23`) + tank base
    cv.rect(38, 15, 42, 17, kuro[0])
    cv.hline(39, 41, 16, cha[5])
    cv.rect(37, 17, 43, 23, cha[1])
    cv.rect(38, 18, 42, 22, aka[6])      # warm amber lantern glass
    cv.rect(39, 19, 41, 21, yellow[5])   # bright kerosene flame core
    cv.px(40, 20, white[6])              # white-hot wick spark
    cv.vline(38, 18, 22, cha[3])         # protective wire cage rib
    cv.vline(42, 18, 22, cha[3])
    cv.rect(37, 23, 43, 25, kuro[0])     # fount oil tank base
    cv.hline(38, 42, 24, cha[5])


def build_fallout_mailbox_bounty_post(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_highway_post_base_and_mailboxes(cv, pal)
    _draw_bounty_board_sketches_and_lantern(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-f18-prop-chem-med-triage-stall.png", (64, 48), build_chem_med_triage_stall),
    ("wl-f18-prop-ammo-gunsmith-stall.png", (64, 48), build_ammo_gunsmith_stall),
    ("wl-f18-prop-scrap-searchlight-tripod.png", (48, 64), build_scrap_searchlight_tripod),
    ("wl-f18-prop-fallout-mailbox-bounty-post.png", (48, 48), build_fallout_mailbox_bounty_post),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f61_wasteland_props_c_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:46s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F61 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F61 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F61 Wasteland-Ruins Outdoor Bazaar & Clinic Props C (4 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (wasteland-ruins.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
