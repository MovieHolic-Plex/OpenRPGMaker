#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V38) — Occult-Zombie Urban Quarantine & Disaster Props B.

Handcrafted 1-pass 3/4 top-down RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0`, `av=0`, `#000000=0`),
featuring material-specific dark contours (`ramp[0]`), top-left directional lighting,
2-tone opaque ground contact shadows (`kuro[0]` + `pavement[0]`), emerald green
medical cross (`green[4]`, ZERO red on medical gear), and pure graphic icons/silhouettes
with ZERO letters/numbers/text anywhere.

Generates 12 Occult-Zombie Urban Outbreak & Exterior Props + `meta_v38.json`:
  1. oz-f18-prop-siren-speaker-tower     (2x4 = 32x64px, type: tall_furniture)
  2. oz-f18-prop-biohazard-drum-pallet   (3x2 = 48x32px, type: container)
  3. oz-f18-prop-quarantine-triage-cot   (3x2 = 48x32px, type: low_furniture)
  4. oz-f18-prop-abandoned-luggage-pile  (3x2 = 48x32px, type: small_prop)
  5. oz-f18-prop-convenience-parasol-set (3x3 = 48x48px, type: low_furniture)
  6. oz-f18-prop-lpg-gas-cylinder-rack   (2x2 = 32x32px, type: container)
  7. oz-f18-prop-ac-outdoor-stack        (2x3 = 32x48px, type: tall_furniture)
  8. oz-f18-prop-missing-flyer-board     (3x2 = 48x32px, type: low_furniture)
  9. oz-f18-prop-subway-turnstile-row    (4x2 = 64x32px, type: low_furniture)
 10. oz-f18-prop-fire-hydrant-hose       (2x2 = 32x32px, type: small_prop)
 11. oz-f18-prop-manhole-steam-barricade (2x2 = 32x32px, type: low_furniture)
 12. oz-f18-prop-crow-dead-tree          (3x4 = 48x64px, type: organic)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v38.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas strictly locked to occult-zombie palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """2-tone opaque contact ground shadow shifted bottom-right."""
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
                if d <= 0.78:
                    self.p_under(x, y, C("kuro", 0))
                elif d <= 1.0:
                    self.p_under(x, y, C("pavement", 0))

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. oz-f18-prop-siren-speaker-tower (2x4 = 32x64, tall_furniture)
# ---------------------------------------------------------------------------


def _draw_reflex_horn(
    cv: Canvas, cx: int, cy: int, facing_left: bool, back_layer: bool = False
) -> None:
    """Draw a flared 3/4 civil-defense reflex horn loudspeaker."""
    d = -1 if facing_left else 1
    shade_shift = -1 if back_layer else 0
    # Acoustic rear driver cap near pole
    bx = cx - d * 4
    cv.rect(bx - 1, cy - 2, bx + 1, cy + 2, C("steel", 0))
    cv.rect(bx - 1, cy - 1, bx + 1, cy + 1, C("steel", max(1, 3 + shade_shift)))

    # Tapered horn neck -> flared rectangular/octagonal 3/4 bell mouth
    for step in range(1, 7):
        x = bx + d * step
        half_h = 1 + (step // 2)  # grows 1 -> 4
        for dy in range(-half_h, half_h + 1):
            y = cy + dy
            is_top = dy == -half_h
            is_bot = dy == half_h
            if is_top:
                cv.p(x, y, C("steel", 1 if back_layer else 0))
            elif is_bot:
                cv.p(x, y, C("steel", 0))
            elif dy < 0:
                cv.p(x, y, C("coolwhite", max(2, 5 + shade_shift - (step % 2))))
            elif dy == 0:
                cv.p(x, y, C("steel", max(2, 4 + shade_shift)))
            else:
                cv.p(x, y, C("steel", max(1, 2 + shade_shift)))

    # Open 3/4 flared mouth face with dark throat & center acoustic phase plug
    mx = bx + d * 7
    mx2 = bx + d * 8
    lo_x, hi_x = min(mx, mx2), max(mx, mx2)
    for y in range(cy - 4, cy + 5):
        for x in range(lo_x, hi_x + 1):
            if y in (cy - 4, cy + 4):
                cv.p(x, y, C("steel", 0))
            elif x == (lo_x if facing_left else hi_x):
                # Outer rim lip
                cv.p(x, y, C("coolwhite", 4 if y < cy else 2))
            else:
                cv.p(x, y, C("ink", 0))
    # Central reflex phase plug cone inside horn mouth
    cv.rect(lo_x, cy - 1, hi_x, cy + 1, C("steel", 4 if not back_layer else 3))
    cv.p(mx, cy - 1, C("white", 5))


def build_siren_speaker_tower() -> Canvas:
    cv = Canvas(32, 64)

    # 2-tone ground contact shadow shifted bottom-right
    cv.ellipse_shadow(17.5, 58.0, 11.5, 4.2)

    # Octagonal 3/4 concrete foundation pad (`x=6..25, y=51..60`)
    for y in range(51, 61):
        inset = 2 if y in (51, 60) else (1 if y in (52, 59) else 0)
        for x in range(6 + inset, 26 - inset):
            is_edge = (
                y in (51, 60)
                or x == 6 + inset
                or x == 25 - inset
            )
            if is_edge:
                cv.p(x, y, C("concrete", 0))
            elif y <= 54:
                # 3/4 sunlit top deck of concrete pedestal
                cv.p(x, y, C("concrete", 5 if x < 18 else 4))
            elif y == 55:
                # Front bevel highlight
                cv.p(x, y, C("concrete", 6 if x < 16 else 4))
            elif 56 <= y <= 58:
                # Yellow/dark diagonal hazard band around pedestal front
                stripe = ((x + y) // 2) % 2 == 0
                if stripe:
                    cv.p(x, y, C("cha", 6 if x < 17 else 5))
                else:
                    cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("concrete", 2))

    # Anchor baseplate & 4 bolts on concrete pedestal top (`x=11..20, y=50..54`)
    cv.rect(11, 50, 20, 53, C("steel", 0))
    cv.rect(12, 51, 19, 52, C("steel", 4))
    for bx in (12, 19):
        cv.p(bx, 50, C("steel", 6))
        cv.p(bx, 53, C("steel", 2))

    # Back-row horns drawn BEFORE main mast so mast overlaps cleanly in 3/4
    _draw_reflex_horn(cv, 14, 13, facing_left=True, back_layer=True)
    _draw_reflex_horn(cv, 17, 13, facing_left=False, back_layer=True)

    # Main cylindrical galvanized steel pole (`x=13..18, y=9..51`)
    for y in range(9, 52):
        cv.p(13, y, C("steel", 0))
        cv.p(14, y, C("steel", 5))  # sunlit left highlight
        cv.p(15, y, C("coolwhite", 4) if y % 9 != 0 else C("steel", 6))
        cv.p(16, y, C("steel", 4))
        cv.p(17, y, C("steel", 2))  # shaded right
        cv.p(18, y, C("steel", 0))
        # Bolted flange joint rings
        if y in (23, 37):
            cv.hline(12, 19, y, C("steel", 0))
            cv.hline(12, 19, y + 1, C("steel", 5))
            cv.p(12, y + 1, C("steel", 0))
            cv.p(19, y + 1, C("steel", 0))

    # Alternating steel climbing step rungs along pole (`y=20..38`)
    for idx, ry in enumerate(range(21, 39, 4)):
        if idx % 2 == 0:
            cv.hline(10, 12, ry, C("steel", 4))
            cv.p(10, ry - 1, C("steel", 5))
            cv.hline(10, 12, ry + 1, C("steel", 0))
        else:
            cv.hline(19, 21, ry, C("steel", 3))
            cv.p(21, ry - 1, C("steel", 4))
            cv.hline(19, 21, ry + 1, C("steel", 0))

    # Weatherproof civil-defense control box mounted at lower pole (`x=10..21, y=40..50`)
    cv.rect(10, 40, 21, 50, C("steel", 0))
    # 3/4 sloped rain hood (`y=40..42`)
    cv.hline(11, 20, 41, C("coolwhite", 5))
    cv.hline(11, 20, 42, C("steel", 5))
    # Front cabinet door (`x=11..19, y=43..49`) + right 3/4 depth (`x=20`)
    cv.rect(11, 43, 19, 49, C("steel", 4))
    cv.vline(11, 43, 49, C("coolwhite", 4))
    cv.vline(20, 42, 49, C("steel", 2))
    # Louver vents + green/amber status LEDs + brass padlock (ZERO text)
    cv.hline(13, 17, 45, C("steel", 1))
    cv.hline(13, 17, 47, C("steel", 1))
    cv.p(13, 43, C("green", 4))
    cv.p(15, 43, C("cha", 6))
    cv.p(18, 46, C("cha", 6))
    # Armored conduit pipe running from box up to solar panel
    cv.vline(20, 35, 40, C("steel", 2))
    cv.vline(21, 35, 40, C("steel", 0))

    # Tilted 3/4 Photovoltaic Solar Panel (`x=4..27, y=26..35`)
    # Support strut behind/below panel
    cv.line(15, 36, 9, 33, C("steel", 1))
    cv.line(16, 36, 22, 33, C("steel", 1))
    for y in range(26, 36):
        # Slight 3/4 parallelogram slant for tilted solar panel
        shift = (y - 26) // 3
        x0 = 4 + shift
        x1 = 25 + shift
        for x in range(x0, x1 + 1):
            if y in (26, 35) or x in (x0, x1):
                cv.p(x, y, C("steel", 0))
            elif y == 27 or x == x0 + 1:
                # Silver anodized aluminum frame bevel
                cv.p(x, y, C("coolwhite", 5))
            elif y == 34 or x == x1 - 1:
                cv.p(x, y, C("steel", 3))
            else:
                # Deep monocrystalline solar cells + silver busbar grid + diagonal sky glint
                rel_x = x - (x0 + 2)
                rel_y = y - 28
                if rel_x in (5, 11, 17) or rel_y == 3:
                    cv.p(x, y, C("glass", 4))
                elif (rel_x + rel_y * 2) in (7, 8, 9):
                    cv.p(x, y, C("glass", 5 if (rel_x + rel_y) % 2 == 0 else 3))
                else:
                    cv.p(x, y, C("navy", 2 if rel_y < 3 else 1))

    # Crossbar frame & Front-row Quad Reflex Horns (`y=15..22`)
    cv.hline(9, 22, 16, C("steel", 0))
    cv.hline(9, 22, 17, C("steel", 4))
    _draw_reflex_horn(cv, 13, 17, facing_left=True, back_layer=False)
    _draw_reflex_horn(cv, 18, 17, facing_left=False, back_layer=False)

    # Cylindrical slotted omni-siren housing (`x=12..19, y=6..11`)
    cv.rect(12, 6, 19, 11, C("steel", 0))
    cv.hline(13, 18, 7, C("coolwhite", 5))
    for x in range(13, 19):
        cv.p(x, 8, C("ink", 0) if x % 2 == 1 else C("steel", 4))
        cv.p(x, 9, C("ink", 0) if x % 2 == 1 else C("steel", 3))
    cv.hline(13, 18, 10, C("steel", 2))

    # Red flashing emergency strobe beacon at crown (`x=13..18, y=1..6`)
    # Protective wire cage + glowing crimson dome
    cv.hline(14, 17, 1, C("red", 0))
    cv.rect(13, 2, 18, 5, C("red", 0))
    cv.rect(14, 2, 17, 5, C("red", 3))
    cv.rect(14, 2, 16, 4, C("red", 4))
    cv.p(14, 2, C("white", 6))  # bright strobe specular glint
    cv.p(15, 2, C("red", 5))
    cv.p(14, 3, C("red", 5))
    cv.hline(13, 18, 6, C("steel", 5))
    cv.p(12, 6, C("steel", 0))
    cv.p(19, 6, C("steel", 0))
    # Lightning arrestor rod tip on side bracket
    cv.vline(20, 1, 6, C("steel", 3))
    cv.p(20, 0, C("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. oz-f18-prop-biohazard-drum-pallet (3x2 = 48x32, container)
# ---------------------------------------------------------------------------


def _draw_biohazard_trefoil(cv: Canvas, cx: int, cy: int, ink: Color, hi: Color) -> None:
    """Pure 5x5 geometric 3-lobe biohazard trefoil mark (ZERO letters/text)."""
    # Three outer crescent lobes: top `(cx, cy-2)`, bottom-left `(cx-2, cy+1)`, bottom-right `(cx+2, cy+1)`
    cv.p(cx - 1, cy - 2, ink)
    cv.p(cx + 1, cy - 2, ink)
    cv.p(cx, cy - 1, ink)
    cv.p(cx - 2, cy, ink)
    cv.p(cx - 2, cy + 1, ink)
    cv.p(cx - 1, cy + 1, ink)
    cv.p(cx + 2, cy, ink)
    cv.p(cx + 2, cy + 1, ink)
    cv.p(cx + 1, cy + 1, ink)
    # Central ring pinhole highlight
    cv.p(cx, cy, hi)


def _draw_drum_34(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    rx: int,
    scheme: str,
    trefoil: bool = False,
) -> None:
    """Draw a 200L sealed 3/4 steel barrel (`scheme`: 'yellow' | 'dark' | 'striped')."""
    ry_top = 3
    # Body + rounded bottom curve
    for y in range(y_top + ry_top, y_bot + 1):
        # Bottom elliptical rounding
        dy_bot = y - (y_bot - 2)
        inset = 0
        if dy_bot == 1:
            inset = 1
        elif dy_bot >= 2:
            inset = 3
        is_hoop = y in (y_top + ry_top + 4, y_top + ry_top + 10)
        for dx in range(-rx + inset, rx - inset + 1):
            x = cx + dx
            is_border = (
                dx == -rx + inset
                or dx == rx - inset
                or y == y_bot
                or (dy_bot == 1 and abs(dx) >= rx - 2)
            )
            if is_border:
                cv.p(x, y, C("cha", 0) if scheme == "yellow" else C("steel", 0))
                continue

            # Cylindrical horizontal shading (-1.0 left sunlit .. +1.0 right shaded)
            nx = dx / max(1.0, rx)
            band_yellow = scheme == "yellow" or (
                scheme == "striped" and (y_top + ry_top + 4 < y < y_top + ry_top + 11)
            )
            if band_yellow:
                if nx < -0.55:
                    col = C("yellow", 4)
                elif nx < -0.15:
                    col = C("cha", 7 if is_hoop else 6)
                elif nx < 0.35:
                    col = C("cha", 6 if is_hoop else 5)
                else:
                    col = C("cha", 4 if is_hoop else 3)
            else:
                if nx < -0.55:
                    col = C("steel", 4)
                elif nx < -0.15:
                    col = C("tile", 5 if is_hoop else 4)
                elif nx < 0.35:
                    col = C("tile", 3 if is_hoop else 2)
                else:
                    col = C("steel", 1)
            cv.p(x, y, col)

    # 3/4 Elliptical Sealed Top Lid (`cy = y_top + ry_top`)
    lcy = y_top + ry_top
    for dy in range(-ry_top, ry_top + 1):
        for dx in range(-rx, rx + 1):
            d = math.hypot(dx / (rx + 0.3), dy / (ry_top + 0.35))
            if d > 1.0:
                continue
            x, y = cx + dx, lcy + dy
            if d > 0.80:
                # Raised chime rim around drum top
                if dy <= 0 and dx <= 2:
                    cv.p(x, y, C("yellow", 5) if scheme == "yellow" else C("steel", 5))
                else:
                    cv.p(x, y, C("cha", 1) if scheme == "yellow" else C("steel", 0))
            else:
                if scheme == "yellow":
                    cv.p(x, y, C("cha", 7 if dx < 1 else 6))
                else:
                    cv.p(x, y, C("tile", 4 if dx < 1 else 3))

    # Dual bung plugs on top lid (steel cap + red tamper seal cap)
    cv.p(cx - 3, lcy, C("steel", 6))
    cv.p(cx - 2, lcy, C("steel", 1))
    cv.p(cx + 2, lcy, C("red", 4))
    cv.p(cx + 3, lcy, C("red", 1))

    if trefoil:
        ty = y_top + ry_top + 7
        _draw_biohazard_trefoil(cv, cx, ty, C("kuro", 0), C("cha", 7))


def build_biohazard_drum_pallet() -> Canvas:
    cv = Canvas(48, 32)

    # 2-tone ground contact shadow under wooden pallet
    cv.ellipse_shadow(24.5, 26.5, 20.5, 4.2)
    cv.rect(5, 27, 43, 29, C("kuro", 0))
    cv.hline(6, 44, 30, C("pavement", 0))

    # 3/4 Wooden Pallet (`x=3..43, y=19..28`)
    # Top deck slats (`y=19..24`, slight 3/4 foreshortening)
    for y in range(19, 25):
        inset = (24 - y) // 2  # wider at front (`y=24`), narrower at back (`y=19`)
        x0, x1 = 3 + inset, 42 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 19:
                cv.p(x, y, C("darkwood", 0))
            elif y == 21:
                # Gap between pallet deck boards
                cv.p(x, y, C("darkwood", 1))
            else:
                grain = _hnoise(x, y, 41) % 4
                cv.p(x, y, C("cedar", 5 if (x < 28 and grain != 0) else 4))

    # Front pallet edge & 3 stringer blocks + 2 forklift pockets (`x=3..42, y=25..28`)
    cv.rect(3, 25, 42, 28, C("darkwood", 0))
    cv.hline(4, 41, 25, C("cedar", 4))
    # Three solid wood stringer blocks at left (`4..9`), center (`20..25`), right (`36..41`)
    for bx0, bx1 in ((4, 9), (20, 25), (36, 41)):
        cv.rect(bx0, 26, bx1, 27, C("wood", 4 if bx0 < 30 else 3))
        cv.p(bx0 + 1, 26, C("cedar", 5))
    # Bottom runner board & dark forklift cavities (`10..19`, `26..35`)
    for px0, px1 in ((10, 19), (26, 35)):
        cv.rect(px0, 26, px1, 26, C("kuro", 0))
        cv.hline(px0, px1, 27, C("wood", 2))

    # Back row of 200L bio-waste drums (drawn first for painter's overlap)
    _draw_drum_34(cv, cx=17, y_top=1, y_bot=19, rx=6, scheme="dark", trefoil=False)
    _draw_drum_34(cv, cx=31, y_top=1, y_bot=19, rx=6, scheme="yellow", trefoil=False)

    # Front row of 200L bio-waste drums (`y=5..24`) with crisp geometric biohazard trefoils
    _draw_drum_34(cv, cx=14, y_top=5, y_bot=24, rx=7, scheme="yellow", trefoil=True)
    _draw_drum_34(cv, cx=29, y_top=5, y_bot=24, rx=7, scheme="striped", trefoil=True)

    # Eerie green bio-crust / quarantine seal ooze at clamp joint on right drum (`zero text`)
    cv.p(33, 9, C("green", 4))
    cv.p(34, 10, C("green", 3))
    cv.p(34, 11, C("teal", 2))

    # Heavy orange nylon ratchet cargo straps cinching all 4 drums to pallet
    # Horizontal belly strap across front drums (`y=13`) + vertical tie-down straps to pallet
    for x in range(7, 37):
        if x in (21, 22):
            continue
        cv.p(x, 12, C("aka", 5 if x < 24 else 4))
    # Steel ratchet tensioner buckle at `(21..22, 11..13)`
    cv.rect(20, 11, 23, 13, C("steel", 0))
    cv.rect(21, 11, 22, 12, C("steel", 6))
    # Over-the-top tie-down strap securing front-left & front-right to pallet deck
    cv.line(11, 6, 8, 25, C("aka", 4))
    cv.line(32, 6, 35, 25, C("aka", 3))

    return cv


# ---------------------------------------------------------------------------
# 3. oz-f18-prop-quarantine-triage-cot (3x2 = 48x32, low_furniture)
#    STRICT RULE: Emerald green cross (`green[4]`), ZERO red anywhere!
# ---------------------------------------------------------------------------


def build_quarantine_triage_cot() -> Canvas:
    cv = Canvas(48, 32)

    # 2-tone ground contact shadows under cot, med case, and IV stand
    cv.ellipse_shadow(19.5, 25.5, 16.5, 3.8)
    cv.ellipse_shadow(40.5, 26.5, 5.2, 2.5)

    # Folding X-frame aluminum legs under field cot (`left x=5..10`, `mid x=18..22`, `right x=29..34`)
    for lx in (6, 19, 30):
        cv.line(lx, 18, lx + 4, 26, C("steel", 2))
        cv.line(lx + 4, 18, lx, 26, C("steel", 5))
        cv.p(lx, 26, C("kuro", 1))
        cv.p(lx + 4, 26, C("kuro", 1))

    # 3/4 Folding Olive-Drab Canvas Field Cot (`x=3..35, y=10..20`)
    for y in range(10, 21):
        # Slight 3/4 foreshortening: back rail slightly inset (`x=5..35`), front rail (`x=3..33`)
        shift = (20 - y) // 5
        x0 = 3 + shift
        x1 = 33 + shift
        for x in range(x0, x1 + 1):
            if y in (10, 20) or x in (x0, x1):
                cv.p(x, y, C("midori", 0))
            elif y == 11:
                # Back aluminum rail sleeve with tension cutouts
                if x in (x0 + 8, x0 + 18, x0 + 25):
                    cv.p(x, y, C("steel", 5))
                else:
                    cv.p(x, y, C("midori", 5))
            elif y == 18:
                # Front aluminum rail highlight + sleeve notches
                if x in (x0 + 8, x0 + 18, x0 + 25):
                    cv.p(x, y, C("steel", 6))
                else:
                    cv.p(x, y, C("midori", 5))
            elif y == 19:
                # Front hanging canvas skirt hem
                cv.p(x, y, C("midori", 2 if (x % 4 != 0) else 1))
            else:
                # Taut olive canvas sleeping surface with subtle sag shading
                sag = abs(y - 14) <= 1 and (x0 + 6 < x < x1 - 5)
                n = _hnoise(x, y, 73) % 6
                tone = 3 if sag else (5 if (x < 20 and n != 0) else 4)
                cv.p(x, y, C("midori", tone))

    # Aluminum end-cap hinges at the 4 cot corners
    for cx, cy in ((5, 10), (35, 10), (3, 18), (33, 18)):
        cv.rect(cx, cy, cx + 1, cy + 1, C("steel", 5))
        cv.p(cx, cy + 1, C("steel", 1))

    # Crisp White/Coolwhite Field Pillow at head of cot (`x=5..12, y=9..15`)
    for y in range(9, 16):
        for x in range(5, 13):
            if x in (5, 12) or y in (9, 15):
                cv.p(x, y, C("coolwhite", 0))
            elif y <= 12 and x <= 10:
                cv.p(x, y, C("white", 6 if y <= 11 else 5))
            else:
                cv.p(x, y, C("coolwhite", 3))

    # Folded Quarantine Thermal Blanket draped across right half (`x=22..32, y=11..21`)
    for y in range(11, 22):
        for x in range(22, 32):
            if x in (22, 31) or y in (11, 21):
                cv.p(x, y, C("teal", 0))
            elif y <= 16:
                # Top 3/4 plane of folded blanket with teal trim stripe
                if x in (24, 29):
                    cv.p(x, y, C("green", 4))
                else:
                    cv.p(x, y, C("coolwhite", 4 if x < 28 else 3))
            elif y == 17:
                cv.p(x, y, C("white", 5))
            else:
                # Overhanging blanket front fold
                cv.p(x, y, C("coolwhite", 2 if x != 24 and x != 29 else 1))

    # Hard-Shell White/Polymer Medical Case tucked in front (`x=14..26, y=19..29`)
    # 3/4 box: top plane `y=19..22`, front face `y=23..28`, dark contour `coolwhite[0]`/`steel[0]`
    cv.rect(14, 19, 26, 29, C("steel", 0))
    # Top 3/4 lid (`y=20..22`) + dark carry handle
    cv.rect(15, 20, 25, 22, C("white", 6))
    cv.hline(15, 25, 22, C("coolwhite", 4))
    cv.hline(18, 22, 19, C("steel", 1))
    cv.p(18, 20, C("steel", 2))
    cv.p(22, 20, C("steel", 2))
    # Front face (`y=23..28`) with silver latches
    cv.rect(15, 23, 24, 28, C("white", 5))
    cv.vline(25, 21, 28, C("coolwhite", 2))  # shaded right 3/4 side wall
    cv.p(16, 23, C("steel", 5))
    cv.p(23, 23, C("steel", 5))

    # **EMERALD GREEN CROSS (`green[4]` #68bc74, ZERO RED!)** centered on med case (`x=18..22, y=23..27`)
    # 5x5 crisp medical cross on front/top bevel
    cv.vline(20, 23, 27, C("green", 4))
    cv.hline(18, 22, 25, C("green", 4))
    cv.p(20, 23, C("green", 5))  # top-left emerald highlight
    cv.p(18, 25, C("green", 5))
    cv.p(22, 26, C("green", 2))  # subtle lower-right cross bevel shadow

    # Tall Stainless-Steel IV Drip Stand (`x=35..45, y=1..27`)
    # 5-leg rolling star caster base (`y=24..27`)
    cv.line(40, 24, 36, 26, C("steel", 4))
    cv.line(40, 24, 44, 26, C("steel", 3))
    cv.line(40, 24, 38, 27, C("steel", 5))
    cv.line(40, 24, 42, 27, C("steel", 2))
    for wx, wy in ((36, 27), (38, 28), (42, 28), (44, 27)):
        cv.p(wx, wy, C("kuro", 1))

    # Vertical chrome pole (`x=39..40, y=3..24`)
    for y in range(3, 25):
        cv.p(39, y, C("white", 6) if y % 5 != 0 else C("steel", 5))
        cv.p(40, y, C("steel", 1))
    # Height adjustment collar knob at `y=14`
    cv.rect(38, 14, 41, 15, C("steel", 0))
    cv.p(39, 14, C("teal", 4))

    # Dual curved ram's-horn IV hooks at top (`x=36..44, y=1..3`)
    cv.hline(36, 43, 2, C("steel", 5))
    cv.p(36, 1, C("steel", 4))
    cv.p(35, 2, C("steel", 2))
    cv.p(43, 1, C("steel", 4))
    cv.p(44, 2, C("steel", 2))

    # Hanging Saline IV Bag (left `x=35..38, y=4..10`, clear/cyan) + Emerald Antiviral Bag (right `x=41..44, y=4..9`)
    cv.rect(35, 4, 38, 10, C("glass", 1))
    cv.rect(36, 5, 37, 9, C("glass", 5))
    cv.hline(36, 37, 5, C("white", 6))  # air headspace in IV pouch
    cv.p(36, 7, C("glass", 6))

    cv.rect(41, 4, 44, 9, C("teal", 0))
    cv.rect(42, 5, 43, 8, C("green", 4))
    cv.p(42, 5, C("green", 5))

    # Drip chamber & translucent coiled IV line snaking from pouch (`36, 11`) onto cot (`28, 15`)
    cv.vline(36, 11, 13, C("glass", 6))
    cv.line(36, 14, 33, 17, C("glass", 4))
    cv.line(33, 17, 29, 15, C("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. oz-f18-prop-abandoned-luggage-pile (3x2 = 48x32, small_prop)
# ---------------------------------------------------------------------------


def build_abandoned_luggage_pile() -> Canvas:
    cv = Canvas(48, 32)

    # Broad 2-tone street shadow beneath scattered luggage & supplies
    cv.ellipse_shadow(24.0, 24.5, 20.5, 5.5)

    # 1) Back-left Upright Ribbed Slate-Blue Rolling Suitcase (`x=14..26, y=3..23`)
    # Telescopic twin aluminum handle (`x=18..22, y=1..5`)
    cv.hline(18, 22, 1, C("kuro", 0))
    cv.hline(18, 22, 2, C("kuro", 2))
    cv.vline(18, 2, 5, C("steel", 5))
    cv.vline(22, 2, 5, C("steel", 3))
    # Yellow quarantine ribbon tied around suitcase handle (ZERO text)
    cv.p(23, 2, C("cha", 7))
    cv.p(24, 3, C("cha", 6))
    cv.p(25, 4, C("cha", 5))

    # Upright hardshell body (`x=14..26, y=5..22`) with 3/4 top & right depth
    cv.rect(14, 5, 26, 22, C("navy", 0))
    # 3/4 top lid (`y=6..8`)
    cv.rect(15, 6, 24, 8, C("blue", 5))
    cv.hline(15, 24, 8, C("blue", 4))
    # Front ribbed polycarbonate face (`x=15..23, y=9..21`)
    for y in range(9, 22):
        rib = (y % 3) == 0
        for x in range(15, 24):
            cv.p(x, y, C("blue", 4 if (not rib and x < 21) else (5 if x == 16 else 3)))
    # Shaded right 3/4 side shell (`x=24..25`) with dark zipper track
    cv.vline(24, 7, 21, C("kuro", 1))
    cv.vline(25, 7, 21, C("blue", 2))
    # Rubber corner guards + 4 spinner caster wheels
    for cx, cy in ((14, 5), (24, 5), (14, 21), (24, 21)):
        cv.rect(cx, cy, cx + 1, cy + 1, C("kuro", 1))
    for wx in (15, 22, 25):
        cv.rect(wx, 23, wx + 1, 24, C("kuro", 0))
        cv.p(wx, 23, C("steel", 3))

    # 2) Back-right Stuffed Olive & High-Vis Orange Hiking Rucksack (`x=27..41, y=7..25`)
    # Rolled yellow foam sleeping pad strapped horizontally atop backpack (`x=28..39, y=6..10`)
    for y in range(6, 11):
        for x in range(28, 40):
            if y in (6, 10) or x in (28, 39):
                cv.p(x, y, C("cha", 1))
            elif x >= 37:
                # Spiral end of rolled foam mat
                cv.p(x, y, C("cha", 4 if (x + y) % 2 == 0 else 2))
            else:
                cv.p(x, y, C("yellow", 5 if y <= 7 else 4))
    # Pack main sack (`x=27..40, y=10..25`)
    for y in range(10, 26):
        inset = 1 if y in (10, 25) else 0
        for x in range(27 + inset, 41 - inset):
            if x in (27 + inset, 40 - inset) or y == 25:
                cv.p(x, y, C("midori", 0))
            elif y <= 14:
                # High-vis orange top storm hood flap
                cv.p(x, y, C("aka", 5 if x < 35 else 4))
            else:
                cv.p(x, y, C("midori", 4 if x < 35 else 2))
    # Twin vertical webbing straps + quick-release buckles + side cyan water bottle
    for sx in (30, 35):
        cv.vline(sx, 11, 23, C("kuro", 1))
        cv.p(sx, 15, C("steel", 5))
    # Mesh side pocket water bottle (`x=40..42, y=16..22`)
    cv.rect(40, 16, 42, 22, C("glass", 1))
    cv.vline(41, 17, 21, C("glass", 5))
    cv.p(41, 15, C("white", 6))

    # 3) Front-left Toppled Cream/Silver Carry-On Suitcase (`x=3..18, y=14..27`)
    # Lying flat in 3/4 view, popped slightly open with clothes spilling out!
    for y in range(14, 28):
        shift = (y - 14) // 4
        x0 = 3 + shift
        x1 = 16 + shift
        for x in range(x0, x1 + 1):
            if y in (14, 27) or x in (x0, x1):
                cv.p(x, y, C("cream", 0))
            elif y <= 20:
                # 3/4 top shell with diagonal ribs
                rib = ((x - shift) % 3) == 0
                cv.p(x, y, C("cream", 6 if not rib else 4))
            elif y in (21, 22):
                # Gaping zipper seam with spilled pink/teal garments peeking out!
                if x in (x0 + 3, x0 + 4, x0 + 5):
                    cv.p(x, y, C("pink", 4))
                elif x in (x0 + 7, x0 + 8):
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("kuro", 0))
            else:
                # Lower shell edge
                cv.p(x, y, C("cream", 3 if x < x1 - 3 else 2))
    # Side wheels sticking out at left `(2..3, 18)` and `(4..5, 24)`
    cv.rect(2, 18, 3, 19, C("kuro", 1))
    cv.rect(3, 24, 4, 25, C("kuro", 1))

    # 4) Foreground Tipped Cardboard Box & Spilled Water Bottles / Rations / Flashlight (`x=19..44, y=21..30`)
    # Open cardboard box (`x=20..30, y=21..28`)
    cv.rect(20, 21, 30, 28, C("wood", 0))
    cv.rect(21, 22, 29, 24, C("cedar", 5))
    cv.rect(21, 25, 28, 27, C("cedar", 4))
    cv.rect(23, 22, 27, 23, C("darkwood", 1))  # dark open interior of tipped box
    # Spilled clear plastic water bottles (`x=31..36, y=25..29`)
    cv.rect(31, 26, 35, 28, C("glass", 5))
    cv.p(32, 26, C("white", 6))
    cv.p(36, 27, C("blue", 4))  # bottle cap
    # Canned food tin (`x=16..18, y=27..29`)
    cv.rect(16, 27, 18, 29, C("steel", 5))
    cv.p(17, 28, C("cha", 5))
    # Dropped yellow flashlight on right (`x=38..43, y=26..28`) pointing right with bright lens
    cv.rect(38, 26, 42, 28, C("cha", 1))
    cv.hline(39, 41, 27, C("cha", 6))
    cv.p(42, 27, C("white", 6))
    cv.p(43, 27, C("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 5. oz-f18-prop-convenience-parasol-set (3x3 = 48x48, low_furniture)
# ---------------------------------------------------------------------------


def build_convenience_parasol_set() -> Canvas:
    cv = Canvas(48, 48)

    # Broad ground shadow from parasol, table, stacked chairs, and toppled chair
    cv.ellipse_shadow(22.0, 38.0, 17.5, 6.2)
    cv.ellipse_shadow(36.5, 41.0, 8.5, 3.6)

    # 1) Stacked Blue Molded Plastic Chairs on Left (`x=2..13, y=22..40`)
    # Two nested convenience-store patio chairs: curved backs (`y=22..29`), seats (`y=30..33`), 8 thin legs (`y=33..40`)
    for stack_dy, shade in ((2, -1), (0, 0)):
        y0 = 22 + stack_dy
        # Curved plastic backrest (`x=3..11, y=y0..y0+7`)
        for y in range(y0, y0 + 8):
            for x in range(3, 12):
                if y == y0 and x in (3, 11):
                    continue
                if x in (3, 11) or y == y0:
                    cv.p(x, y, C("navy", 0))
                elif y in (y0 + 3, y0 + 5) and 5 <= x <= 9:
                    # Horizontal ventilation slots in plastic chair back
                    cv.p(x, y, C("navy", 1))
                else:
                    cv.p(x, y, C("blue", max(2, 4 + shade if x < 9 else 3 + shade)))
        # Molded seat pan & armrests (`x=2..13, y=y0+7..y0+10`)
        cv.rect(2, y0 + 7, 13, y0 + 10, C("navy", 0))
        cv.rect(3, y0 + 8, 12, y0 + 9, C("blue", max(2, 5 + shade)))
    # Stacked chair legs (`y=33..40`)
    for lx in (3, 5, 10, 12):
        cv.vline(lx, 33, 39 + (1 if lx in (5, 12) else 0), C("blue", 3 if lx < 8 else 2))
        cv.p(lx, 40 if lx in (5, 12) else 39, C("navy", 0))

    # 2) Round Molded White Plastic Convenience-Store Table (`cx=21, y=24..42`)
    # 4 plastic legs & weighted umbrella stand block underneath (`y=30..42`)
    cv.rect(18, 38, 24, 42, C("concrete", 1))  # heavy umbrella base block
    cv.hline(19, 23, 39, C("concrete", 4))
    for lx, ly_end in ((13, 40), (16, 42), (26, 42), (29, 40)):
        cv.vline(lx, 30, ly_end, C("coolwhite", 3 if lx < 22 else 1))
        cv.vline(lx + 1, 30, ly_end, C("coolwhite", 0))
    cv.hline(15, 27, 35, C("coolwhite", 2))  # under-table leg ring brace

    # 3/4 Elliptical White Plastic Tabletop (`cx=21, cy=28, rx=11, ry=4.5`)
    for dy in range(-5, 6):
        for dx in range(-11, 12):
            d = math.hypot(dx / 11.2, dy / 4.6)
            if d > 1.0:
                continue
            x, y = 21 + dx, 28 + dy
            if dy >= 3 and d > 0.78:
                # Molded tabletop rolled lip skirt
                cv.p(x, y, C("coolwhite", 0 if dy >= 4 else 2))
            elif d > 0.88:
                cv.p(x, y, C("coolwhite", 1 if dy > 0 else 0))
            else:
                cv.p(x, y, C("white", 6 if (dy <= 0 and dx <= 3) else 5))

    # Abandoned ramyeon cup + spilled beverage cup on tabletop (`zero text`)
    # Red/orange ramyeon cup (`x=14..17, y=25..28`) with chopsticks!
    cv.rect(14, 25, 17, 28, C("maple", 1))
    cv.rect(15, 26, 16, 27, C("maple", 4))
    cv.hline(14, 17, 25, C("white", 6))
    cv.line(15, 24, 18, 23, C("cedar", 5))  # wooden chopsticks resting on cup
    # Tipped plastic iced-coffee cup (`x=25..28, y=27..29`)
    cv.rect(25, 27, 28, 28, C("glass", 5))
    cv.p(29, 28, C("cha", 3))  # spilled coffee spot

    # Center steel parasol pole rising from table hole (`x=20..21, y=18..28`)
    for y in range(18, 29):
        cv.p(20, y, C("steel", 5 if y > 21 else 2))
        cv.p(21, y, C("steel", 1))

    # 3) Knocked-Over Blue Plastic Chair on Right-Foreground (`x=28..45, y=31..45`)
    # Toppled sideways onto right side: 4 legs sticking left-down (`x=28..34`), seat & curved back (`x=34..45`)
    cv.line(35, 34, 28, 36, C("blue", 4))
    cv.line(35, 37, 28, 40, C("blue", 3))
    cv.line(36, 40, 29, 43, C("blue", 4))
    cv.line(37, 42, 31, 44, C("blue", 2))
    for y in range(32, 44):
        for x in range(34, 45):
            # Tilted molded seat + curved backrest shell lying on pavement
            d = math.hypot((x - 39.5) / 5.5, (y - 38.0) / 5.8)
            if d > 1.0:
                continue
            if d > 0.82:
                cv.p(x, y, C("navy", 0))
            elif x >= 40 and 35 <= y <= 40 and y % 2 == 0:
                cv.p(x, y, C("navy", 1))  # backrest vent slots
            else:
                cv.p(x, y, C("blue", 5 if (y < 37 and x < 41) else 3))

    # 4) Iconic 8-Gore Blue & White Striped Convenience-Store Parasol Canopy (`cx=21, y=2..21`)
    # Slightly tilted octagonal canopy (`rx=19, ry=8`) + hanging scalloped valance skirt (`y=16..20`)
    apex_x, apex_y = 21, 6
    for y in range(2, 18):
        for x in range(2, 41):
            dx = x - 21.0
            dy = y - 10.5
            # Octagonal 3/4 canopy envelope
            oct_d = max(
                abs(dx) / 18.8,
                abs(dy) / 7.8,
                (abs(dx) / 18.8 + abs(dy) / 7.8) * 0.74,
            )
            if oct_d > 1.0:
                continue
            # Radial gore angle around apex `(21, 6)` -> 8 alternating blue & white wedges!
            ang = math.atan2((y - apex_y) * 2.1, x - apex_x)
            sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
            is_blue = (sector % 2) == 0
            # Top-left directional sun lighting across dome
            lit = (dx < -2 and dy < 2) or (dy < -2 and dx < 6)
            mid = dx < 8 and dy < 4

            if oct_d > 0.91:
                cv.p(x, y, C("navy", 0) if is_blue else C("coolwhite", 1))
            elif is_blue:
                cv.p(x, y, C("blue", 5 if lit else (4 if mid else 2)))
            else:
                cv.p(x, y, C("white", 6 if lit else (5 if mid else 3)))

    # Hanging front valance flaps along front edge (`x=4..38, y=15..20`) with alternating stripes & 1 torn notch
    for x in range(4, 39):
        dx = x - 21.0
        # Curved front hem baseline following octagonal front arc
        hem_y = int(round(14.5 + 3.2 * (1.0 - (dx / 19.0) ** 2)))
        gore_idx = ((x - 4) // 5) % 2
        is_blue = gore_idx == 0
        # Outbreak wear: torn gap at `x=29..30`
        flap_h = 1 if x in (29, 30) else (2 if (x - 4) % 5 in (0, 4) else 3)
        for fy in range(hem_y, hem_y + flap_h + 1):
            if fy == hem_y + flap_h or x in (4, 38):
                cv.p(x, fy, C("navy", 0) if is_blue else C("coolwhite", 1))
            elif fy == hem_y:
                # Seam line between dome & valance
                cv.p(x, fy, C("blue", 2) if is_blue else C("coolwhite", 2))
            else:
                cv.p(x, fy, C("blue", 4 if x < 22 else 3) if is_blue else C("white", 5 if x < 22 else 4))

    # Central finial cap at canopy apex `(20..22, 4..6)`
    cv.rect(20, 4, 22, 5, C("steel", 1))
    cv.p(21, 4, C("white", 6))
    cv.p(21, 5, C("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. oz-f18-prop-lpg-gas-cylinder-rack (2x2 = 32x32, container)
# ---------------------------------------------------------------------------


def _draw_lpg_cylinder(cv: Canvas, cx: int, y_top: int, y_bot: int) -> None:
    """Draw a tall grey 50kg Korean LPG cylinder (`rx=4`) with shroud & weld seam."""
    # Protective slotted neck collar shroud (`x=cx-2..cx+2, y=y_top..y_top+2`)
    cv.rect(cx - 2, y_top, cx + 2, y_top + 2, C("steel", 0))
    cv.hline(cx - 1, cx + 1, y_top + 1, C("pavement", 4))
    cv.p(cx, y_top + 1, C("cha", 6))  # brass cylinder valve inside shroud

    # Domed shoulder + cylindrical grey tank body (`y=y_top+3..y_bot`)
    for y in range(y_top + 3, y_bot + 1):
        inset = 1 if y in (y_top + 3, y_bot) else 0
        for dx in range(-4 + inset, 5 - inset):
            x = cx + dx
            if dx in (-4 + inset, 4 - inset) or y == y_bot:
                cv.p(x, y, C("steel", 0))
            elif y == (y_top + y_bot) // 2 + 1:
                # Characteristic horizontal center weld ring on 50kg Korean LPG tank
                cv.p(x, y, C("pavement", 2 if dx >= 0 else 3))
            else:
                if dx <= -2:
                    cv.p(x, y, C("pavement", 5))
                elif dx <= 0:
                    cv.p(x, y, C("pavement", 6 if y < y_top + 7 else 5))
                elif dx <= 2:
                    cv.p(x, y, C("pavement", 3))
                else:
                    cv.p(x, y, C("pavement", 1))

    # Pure geometric orange hazard diamond emblem on upper tank (`zero text`)
    dy = y_top + 7
    cv.p(cx, dy - 1, C("aka", 5))
    cv.hline(cx - 1, cx + 1, dy, C("aka", 6))
    cv.p(cx, dy, C("maple", 3))
    cv.p(cx, dy + 1, C("aka", 4))


def build_lpg_gas_cylinder_rack() -> Canvas:
    cv = Canvas(32, 32)

    # 2-tone ground contact shadow
    cv.ellipse_shadow(16.5, 28.5, 13.0, 2.8)

    # Concrete curb pad (`x=3..28, y=26..29`)
    cv.rect(3, 26, 28, 29, C("concrete", 0))
    cv.hline(4, 27, 26, C("concrete", 5))
    cv.rect(4, 27, 27, 28, C("concrete", 3))

    # Rear steel cage frame & back crossbars (`x=4..27, y=5..26`)
    cv.rect(4, 6, 27, 26, C("ink", 0))
    for y in range(7, 26):
        for x in range(5, 27):
            # Dark wall backdrop + wire mesh behind cylinders
            if (x + y) % 4 == 0:
                cv.p(x, y, C("steel", 1))
            else:
                cv.p(x, y, C("asphalt", 0))

    # Twin 50kg Korean Grey LPG Cylinders (`cx=11` and `cx=20`, `y=9..26`)
    _draw_lpg_cylinder(cv, cx=11, y_top=9, y_bot=25)
    _draw_lpg_cylinder(cv, cx=20, y_top=9, y_bot=25)

    # Copper Auto-Changeover Regulator Manifold & High-Pressure Pigtail Hoses (`y=6..11`)
    cv.rect(14, 7, 17, 10, C("cha", 1))
    cv.rect(15, 7, 16, 9, C("cha", 6))
    # Tiny round white pressure gauge dial (`15..16, 6..7`, zero text)
    cv.rect(15, 6, 16, 7, C("white", 6))
    cv.p(16, 6, C("red", 3))
    # Curved copper/orange pigtail hoses connecting manifold to both cylinder valves
    cv.line(14, 8, 11, 9, C("aka", 5))
    cv.line(17, 8, 20, 9, C("aka", 5))
    # Copper gas outlet pipe running up right wall
    cv.vline(25, 6, 24, C("cha", 5))

    # Sloped 3/4 Corrugated Steel Rain Hood (`x=2..29, y=2..6`)
    for y in range(2, 7):
        inset = 1 if y == 2 else 0
        for x in range(2 + inset, 30 - inset):
            if y in (2, 6) or x in (2 + inset, 29 - inset):
                cv.p(x, y, C("steel", 0))
            elif y == 5:
                # Front drip lip highlight
                cv.p(x, y, C("coolwhite", 5 if x % 3 != 0 else 3))
            else:
                rib = (x % 3) == 0
                cv.p(x, y, C("steel", 5 if not rib else 3))

    # Front Steel Cage Uprights, Mesh Bars, Chained Waist Restraint & Brass Padlock
    for fx in (4, 27):
        cv.vline(fx, 6, 26, C("steel", 0))
        cv.vline(fx + (1 if fx == 4 else -1), 6, 25, C("steel", 4 if fx == 4 else 2))

    # Sparse front vertical cage bars (`x=9, 15, 22`) + horizontal frame bar (`y=13, 22`) so cylinders read clearly!
    for bx in (9, 15, 22):
        for y in range(7, 26, 2):
            cv.p(bx, y, C("steel", 3))
    cv.hline(5, 26, 22, C("steel", 2))

    # Heavy Galvanized Chain looped tight across both cylinders (`y=17..18`) + Brass Padlock
    for x in range(5, 27):
        wy = 17 + (1 if 9 <= x <= 22 else 0)
        cv.p(x, wy, C("steel", 6 if x % 2 == 0 else 2))
        cv.p(x, wy + 1, C("steel", 0))
    # Brass padlock at center chain clasp (`x=15..16, y=18..20`)
    cv.rect(15, 18, 16, 20, C("cha", 6))
    cv.p(16, 20, C("cha", 3))

    return cv


# ---------------------------------------------------------------------------
# 7. oz-f18-prop-ac-outdoor-stack (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------


def _draw_ac_condenser_unit(cv: Canvas, y_top: int, rust_seed: int) -> None:
    """Draw one 3/4 weathered off-white Korean outdoor AC condenser (`x=4..26, h=13`)."""
    y_bot = y_top + 12
    # Outer 3/4 box contour (`x=4..26, y=y_top..y_bot`)
    cv.rect(4, y_top, 26, y_bot, C("steel", 0))

    # 3/4 Sunlit Top Lid (`x=5..25, y=y_top+1..y_top+2`)
    for y in (y_top + 1, y_top + 2):
        for x in range(5, 26):
            n = _hnoise(x, y, rust_seed) % 9
            if n == 0 and x > 15:
                cv.p(x, y, C("cha", 4))  # rust spot on top lid
            else:
                cv.p(x, y, C("cream", 6 if (y == y_top + 1 and x < 21) else 5))

    # Front Bevel & Main Face (`x=5..23, y=y_top+3..y_bot-1`)
    for y in range(y_top + 3, y_bot):
        for x in range(5, 24):
            n = _hnoise(x, y, rust_seed + 17) % 11
            if y == y_top + 3:
                cv.p(x, y, C("white", 6 if x < 19 else 5))
            elif n == 0 and y >= y_top + 9:
                cv.p(x, y, C("cha", 4))  # weathered lower rust stain
            else:
                cv.p(x, y, C("cream", 4 if x < 18 else 3))

    # Shaded Right 3/4 Side Wall (`x=24..25, y=y_top+2..y_bot-1`) with side grille slots
    for y in range(y_top + 2, y_bot):
        cv.p(24, y, C("cream", 2 if y % 2 == 0 else 1))
        cv.p(25, y, C("coolwhite", 1))

    # Circular Condenser Fan Cavity & Blades + Wire Guard (`cx=11, cy=y_top+7, r=4`)
    fcx, fcy = 11, y_top + 7
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d = math.hypot(dx, dy)
            if d > 4.3:
                continue
            x, y = fcx + dx, fcy + dy
            if d > 3.4:
                cv.p(x, y, C("steel", 1))
            else:
                # Dark fan shroud + 3 curved grey fan blades
                blade = (
                    (dx in (-2, -1) and dy in (-2, -1))
                    or (dx in (1, 2) and dy in (-1, 0))
                    or (dx in (-1, 0) and dy in (1, 2))
                )
                cv.p(x, y, C("steel", 4) if blade else C("kuro", 0))
    # Center fan hub + protective wire grille crossbars
    for dx in range(-3, 4):
        if abs(dx) % 2 == 1:
            cv.p(fcx + dx, fcy, C("coolwhite", 3))
    for dy in range(-3, 4):
        if abs(dy) % 2 == 1:
            cv.p(fcx, fcy + dy, C("coolwhite", 3))
    cv.p(fcx, fcy, C("steel", 5))

    # Right Service Panel Louvers & Brass Valve Stub (`x=18..22`)
    cv.vline(17, y_top + 4, y_bot - 1, C("cream", 2))
    for ly in (y_top + 5, y_top + 7, y_top + 9):
        cv.hline(19, 22, ly, C("coolwhite", 1))
    # Small blue/teal manufacturer badge rectangle (`zero text`)
    cv.rect(19, y_top + 4, 21, y_top + 4, C("tile", 4))
    # Rust streak below fan ring
    cv.vline(11, y_bot - 2, y_bot - 1, C("cha", 3))


def build_ac_outdoor_stack() -> Canvas:
    cv = Canvas(32, 48)

    # 2-tone ground contact shadow
    cv.ellipse_shadow(16.5, 45.0, 12.5, 2.5)

    # Rear galvanized angle-iron frame posts (`x=7, 26`)
    cv.vline(7, 2, 45, C("steel", 1))
    cv.vline(26, 2, 45, C("steel", 1))

    # Draw 3 stacked AC condenser units (bottom -> mid -> top or top -> bottom; shelves separate them)
    # Tier 3 (bottom): `y=31..43`
    # Tier 2 (middle): `y=17..29`
    # Tier 1 (top):    `y=3..15`
    _draw_ac_condenser_unit(cv, y_top=31, rust_seed=303)
    _draw_ac_condenser_unit(cv, y_top=17, rust_seed=202)
    _draw_ac_condenser_unit(cv, y_top=3, rust_seed=101)

    # Heavy Slotted Steel Alley Rack Uprights & Horizontal Shelf Brackets (`y=16, 30, 44`)
    for sy in (16, 30, 44):
        cv.hline(3, 27, sy, C("steel", 4))
        cv.hline(3, 27, sy + 1, C("steel", 0))
        # Black rubber anti-vibration pads under each AC corner
        for rx in (5, 22):
            cv.p(rx, sy - 1, C("kuro", 1))

    # Front left & right angle-iron rack uprights (`x=3..4` and `x=23..24` feet)
    for y in range(2, 47):
        cv.p(3, y, C("steel", 0))
        cv.p(4, y, C("steel", 5 if y % 4 != 0 else 2))  # slotted holes along upright
    # Front-right upright post descending at `x=23..24` on shelf joints & feet
    cv.vline(23, 44, 46, C("steel", 4))
    cv.vline(24, 44, 46, C("steel", 0))
    cv.vline(26, 2, 46, C("steel", 2))
    cv.vline(27, 2, 46, C("steel", 0))
    # Foot baseplates at `y=46`
    cv.rect(2, 46, 5, 46, C("steel", 3))
    cv.rect(22, 46, 28, 46, C("steel", 2))

    # Bundled Insulated Refrigerant Pipes + Corrugated Drain Hose snaking down right side (`x=27..30`)
    for y in range(8, 45):
        shift = 1 if (y // 6) % 2 == 1 else 0
        px = 28 + shift
        # Ivory foam-wrapped copper pipe with black vinyl tape bands
        cv.p(px - 1, y, C("cha", 4) if y % 5 == 0 else C("cream", 5))
        cv.p(px, y, C("kuro", 1) if y % 4 == 0 else C("cream", 3))
        cv.p(px + 1, y, C("steel", 0))
    # Brass service valve connections into each unit's right wall (`y=12, 26, 40`)
    for vy in (12, 26, 40):
        cv.hline(25, 28, vy, C("cha", 5))
        cv.p(26, vy - 1, C("cha", 6))
    # Wet condensate puddle spot at drain hose bottom (`x=27..30, y=45..46`)
    cv.hline(28, 30, 45, C("glass", 3))
    cv.p(29, 46, C("glass", 2))

    return cv


# ---------------------------------------------------------------------------
# 8. oz-f18-prop-missing-flyer-board (3x2 = 48x32, low_furniture)
# ---------------------------------------------------------------------------


def _draw_flyer_sheet(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    paper: Color,
    shade: Color,
    portrait_col: Color | None = None,
    tack_col: Color | None = None,
) -> None:
    """Draw a pure rectangular flyer sheet with optional tiny silhouette (ZERO text/lines)."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if x == x0 + w - 1 or y == y0 + h - 1:
                cv.p(x, y, shade)
            else:
                cv.p(x, y, paper)
    # Drop shadow 1px bottom/right on corkboard
    for x in range(x0 + 1, x0 + w + 1):
        cv.p(x, y0 + h, C("darkwood", 0))
    # Optional 2x2 portrait silhouette square inside flyer (`zero text`)
    if portrait_col is not None and w >= 4 and h >= 5:
        cv.rect(x0 + 1, y0 + 1, x0 + 2, y0 + 2, portrait_col)
    if tack_col is not None:
        cv.p(x0 + w // 2, y0, tack_col)


def build_missing_flyer_board() -> Canvas:
    cv = Canvas(48, 32)

    # 2-tone ground contact shadow under legs & fallen flyers
    cv.ellipse_shadow(24.0, 28.0, 19.5, 2.8)

    # Twin tubular steel legs (`x=6..8` and `x=39..41, y=7..28`) + concrete footing collars
    for lx in (6, 39):
        for y in range(7, 28):
            cv.p(lx, y, C("steel", 0))
            cv.p(lx + 1, y, C("steel", 5 if lx == 6 else 4))
            cv.p(lx + 2, y, C("steel", 2))
            cv.p(lx + 3, y, C("steel", 0))
        # Concrete footing collar (`y=26..29`)
        cv.rect(lx - 1, 26, lx + 4, 29, C("concrete", 0))
        cv.hline(lx, lx + 3, 27, C("concrete", 5))
        cv.hline(lx, lx + 3, 28, C("concrete", 3))

    # Main Steel-Framed Bulletin Case (`x=7..40, y=6..23`)
    cv.rect(7, 6, 40, 23, C("steel", 0))
    # Aluminum perimeter bezel
    cv.rect(8, 7, 39, 22, C("steel", 5))
    cv.hline(8, 39, 22, C("steel", 3))
    cv.vline(39, 7, 22, C("steel", 2))
    # Dark weathered cork / felt backing (`x=9..38, y=8..21`)
    for y in range(8, 22):
        for x in range(9, 39):
            n = _hnoise(x, y, 88) % 5
            cv.p(x, y, C("wood", 2 if n > 1 else 3) if y > 9 else C("darkwood", 1))

    # Overlapping Missing-Person Flyers & Photo Cards (pure rectangles & tiny silhouettes, ZERO text!)
    flyers = [
        # (x0, y0, w, h, paper, shade, portrait, tack)
        (10, 9, 5, 6, C("white", 6), C("coolwhite", 3), C("kuro", 2), C("red", 4)),
        (16, 9, 4, 5, C("yellow", 5), C("yellow", 3), C("cha", 3), C("glass", 5)),
        (21, 8, 5, 6, C("cream", 6), C("cream", 3), C("navy", 2), C("red", 4)),
        (27, 9, 5, 5, C("pink", 5), C("pink", 3), C("brick", 2), C("cha", 6)),
        (33, 9, 5, 6, C("white", 5), C("coolwhite", 2), C("kuro", 2), C("red", 4)),
        # Second overlapping layer
        (12, 14, 5, 6, C("yellow", 4), C("cha", 4), C("darkwood", 2), C("red", 3)),
        (18, 13, 5, 7, C("white", 6), C("coolwhite", 3), C("tile", 2), C("teal", 4)),
        (24, 14, 5, 6, C("blue", 5), C("blue", 3), C("navy", 1), C("white", 6)),
        (30, 14, 4, 6, C("cream", 5), C("cream", 3), C("cha", 2), C("red", 4)),
        (35, 15, 3, 5, C("yellow", 5), C("yellow", 3), None, C("glass", 5)),
        # Peeling tattered corner flyer hanging below frame (`x=20..23, y=19..24`)
        (20, 19, 4, 5, C("white", 5), C("coolwhite", 2), None, C("red", 4)),
    ]
    for fx, fy, fw, fh, fp, fs, fport, ftack in flyers:
        _draw_flyer_sheet(cv, fx, fy, fw, fh, fp, fs, fport, ftack)

    # Curved 3/4 Municipal Green/Teal Steel Canopy Hood (`x=3..44, y=2..7`)
    for y in range(2, 8):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        for x in range(3 + inset, 45 - inset):
            if y in (2, 7) or x in (3 + inset, 44 - inset):
                cv.p(x, y, C("teal", 0))
            elif y == 3:
                cv.p(x, y, C("teal", 5 if x < 30 else 4))
            elif y <= 5:
                cv.p(x, y, C("teal", 4 if x < 28 else 3))
            else:
                # Front eaves drip trim
                cv.p(x, y, C("steel", 5 if x < 26 else 3))

    # Wind-blown fallen paper flyers scattered on ground below (`y=26..30`, ZERO text)
    cv.rect(13, 27, 17, 29, C("white", 5))
    cv.p(14, 27, C("white", 6))
    cv.hline(14, 17, 29, C("coolwhite", 2))

    cv.rect(25, 26, 28, 28, C("yellow", 4))
    cv.p(26, 26, C("yellow", 5))

    cv.rect(31, 28, 35, 29, C("cream", 5))
    cv.p(32, 28, C("pink", 4))

    return cv


# ---------------------------------------------------------------------------
# 9. oz-f18-prop-subway-turnstile-row (4x2 = 64x32, low_furniture)
# ---------------------------------------------------------------------------


def _draw_turnstile_cabinet(
    cv: Canvas, x0: int, jammed: bool = False
) -> None:
    """Draw one 9px-wide brushed stainless-steel Korean metro turnstile cabinet (`x0..x0+8, y=5..28`)."""
    x1 = x0 + 8
    # Rounded 3/4 cabinet silhouette (`y=5..28`)
    for y in range(5, 29):
        inset = 1 if y in (5, 28) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            if y in (5, 28) or x in (x0 + inset, x1 - inset):
                cv.p(x, y, C("steel", 0))
            elif y <= 9:
                # Brushed stainless 3/4 flat top deck
                cv.p(x, y, C("white", 6 if (y <= 7 and x <= x0 + 4) else 5))
            elif 10 <= y <= 13:
                # Sloped T-money RF card pad (`ink[0]` pad + glowing cyan or red LED ring, ZERO text!)
                if x0 + 2 <= x <= x1 - 2:
                    if y in (10, 13) or x in (x0 + 2, x1 - 2):
                        cv.p(x, y, C("red", 4) if jammed else C("glass", 6))
                    else:
                        cv.p(x, y, C("ink", 0))
                else:
                    cv.p(x, y, C("coolwhite", 4))
            elif y == 14:
                # Front nose bevel highlight
                cv.p(x, y, C("white", 6))
            elif 15 <= y <= 21:
                # Dark acrylic front direction indicator window (`zero text`)
                if x0 + 2 <= x <= x1 - 3:
                    cv.p(x, y, C("ink", 0))
                elif x == x1 - 1:
                    cv.p(x, y, C("steel", 2))
                else:
                    cv.p(x, y, C("steel", 4))
            else:
                # Brushed stainless lower pedestal kickplate + right 3/4 side return
                if x == x1 - 1:
                    cv.p(x, y, C("steel", 2))
                elif x == x0 + 1:
                    cv.p(x, y, C("coolwhite", 4))
                else:
                    cv.p(x, y, C("steel", 3 if y < 26 else 2))

    # Pure geometric LED indicator inside front sensor window (`x0+3..x0+5, y=17..19`, ZERO text!)
    if jammed:
        # Red forbidden dot/cross (`3x3`)
        cv.p(x0 + 3, 17, C("red", 4))
        cv.p(x0 + 5, 17, C("red", 4))
        cv.p(x0 + 4, 18, C("red", 5))
        cv.p(x0 + 3, 19, C("red", 4))
        cv.p(x0 + 5, 19, C("red", 4))
    else:
        # Glowing cyan/emerald downward chevron arrow (`3x3`)
        cv.p(x0 + 3, 17, C("glass", 6))
        cv.p(x0 + 5, 17, C("glass", 6))
        cv.p(x0 + 3, 18, C("green", 5))
        cv.p(x0 + 5, 18, C("green", 5))
        cv.p(x0 + 4, 19, C("white", 6))


def build_subway_turnstile_row() -> Canvas:
    cv = Canvas(64, 32)

    # Continuous metro floor mounting strip & 2-tone contact shadow (`x=2..62, y=25..30`)
    cv.rect(2, 27, 62, 29, C("kuro", 0))
    cv.hline(3, 62, 30, C("pavement", 0))
    # Yellow tactile floor safety line accents in front of the 3 lanes (`y=29`)
    for lx0 in (12, 29, 46):
        for x in range(lx0, lx0 + 7):
            if x % 2 == 0:
                cv.p(x, 29, C("cha", 6))

    # Barrier Flaps & Tripod Arms in the 3 Fare Lanes (drawn BEFORE/WITH cabinets)
    # Lane 1 (`x=11..18`): Closed dual translucent cyan polycarbonate flap barriers (`y=12..24`)
    for y in range(12, 25):
        for x in range(11, 19):
            if x in (14, 15) and y in (12, 24):
                continue
            if y in (12, 24):
                cv.p(x, y, C("glass", 2))
            elif x in (14, 15):
                # Center gap & orange safety edge strips on twin flaps
                cv.p(x, y, C("aka", 5))
            else:
                glint = (x + y) % 5 == 0
                cv.p(x, y, C("white", 5) if glint else C("glass", 5 if y < 18 else 3))

    # Lane 2 (`x=28..35`): Forced/jammed outbreak lane — left flap retracted, right flap bent askew!
    cv.rect(28, 13, 29, 23, C("aka", 4))  # retracted left flap stub
    for step in range(7):
        fx = 35 - step
        fy0 = 13 + (step // 2)
        for fy in range(fy0, fy0 + 9):
            if fy in (fy0, fy0 + 8):
                cv.p(fx, fy, C("glass", 1))
            elif step == 6:
                cv.p(fx, fy, C("aka", 5))
            else:
                cv.p(fx, fy, C("glass", 4 if fy < fy0 + 4 else 2))

    # Lane 3 (`x=45..52`): Classic 3-arm stainless-steel tripod turnstile (`y=14..24`)
    cv.rect(45, 14, 47, 18, C("steel", 2))  # stainless hub drum
    cv.p(46, 15, C("white", 6))
    # Horizontal blocking bar (`x=47..52, y=15..16`) + two downward angled tripod arms
    cv.hline(47, 52, 15, C("white", 6))
    cv.hline(47, 52, 16, C("steel", 2))
    cv.p(52, 15, C("cha", 6))  # yellow tip cap
    cv.line(46, 17, 50, 23, C("steel", 4))
    cv.line(46, 18, 50, 24, C("steel", 1))
    cv.line(46, 17, 48, 24, C("steel", 3))

    # 4 Brushed Stainless-Steel Cabinets (`x=2..10`, `x=19..27`, `x=36..44`, `x=53..61`)
    _draw_turnstile_cabinet(cv, 2, jammed=False)
    _draw_turnstile_cabinet(cv, 19, jammed=True)
    _draw_turnstile_cabinet(cv, 36, jammed=True)
    _draw_turnstile_cabinet(cv, 53, jammed=False)

    # Top emergency strobe bar mounted on middle jammed cabinet (`x=22..24, y=3..4`)
    cv.rect(22, 3, 24, 4, C("red", 4))
    cv.p(23, 3, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 10. oz-f18-prop-fire-hydrant-hose (2x2 = 32x32, small_prop)
# ---------------------------------------------------------------------------


def _draw_hose_ribbon(
    cv: Canvas, pts: list[tuple[int, int]]
) -> None:
    """Draw a 3px-thick flat-woven cream canvas firehose with dark border."""
    # Pass 1: dark outer contour (`stone[0]`)
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * s / steps))
            y = int(round(y0 + (y1 - y0) * s / steps))
            cv.rect(x - 1, y - 1, x + 1, y + 2, C("stone", 0))
    # Pass 2: sunlit cream/khaki canvas weave interior
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * s / steps))
            y = int(round(y0 + (y1 - y0) * s / steps))
            weave = (x + y) % 2 == 0
            cv.p(x, y, C("cream", 6 if weave else 5))
            cv.p(x, y + 1, C("yellow", 4 if weave else 3))


def build_fire_hydrant_hose() -> Canvas:
    cv = Canvas(32, 32)

    # Cracked concrete street patch & 2-tone shadow (`x=2..30, y=15..30`)
    cv.ellipse_shadow(15.5, 22.5, 13.5, 7.0)
    for y in range(16, 29):
        for x in range(3, 29):
            d = math.hypot((x - 15.5) / 13.0, (y - 22.0) / 6.5)
            if d <= 0.92:
                n = _hnoise(x, y, 509) % 7
                cv.p(x, y, C("pavement", 3 if n > 1 else 2))
    # Hairline asphalt/concrete fracture line + leaking water puddle near nozzle
    cv.line(6, 24, 15, 21, C("asphalt", 0))
    cv.line(15, 21, 19, 24, C("asphalt", 0))
    # Wet blue-cyan puddle around leaking brass nozzle (`x=21..29, y=24..29`)
    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if math.hypot(dx / 4.2, dy / 2.2) <= 1.0:
                px, py = 25 + dx, 27 + dy
                cv.p(px, py, C("glass", 5 if (dx == -1 and dy == -1) else 3))

    # Orange Safety Traffic Cone at Back-Right (`x=21..28, y=5..16`)
    # Square dark rubber base (`x=21..28, y=14..16`)
    cv.rect(21, 14, 28, 16, C("kuro", 0))
    cv.hline(22, 27, 15, C("kuro", 2))
    # Tapered bright orange cone with white reflective collar (`y=5..14`)
    for y in range(5, 15):
        half_w = (y - 3) // 3  # 0 at top -> 3 at bottom
        cx = 24
        for x in range(cx - half_w, cx + half_w + 1):
            if x in (cx - half_w, cx + half_w) and half_w >= 2:
                cv.p(x, y, C("aka", 1))
            elif y in (9, 10):
                # Reflective white collar band
                cv.p(x, y, C("white", 6 if x <= cx else 4))
            else:
                cv.p(x, y, C("aka", 6 if x <= cx else 4))

    # Snaking Uncoiled Canvas Firehose (`S-curve` across concrete)
    hose_pts = [
        (14, 13),
        (18, 15),
        (23, 18),
        (21, 21),
        (13, 23),
        (10, 26),
        (15, 28),
        (22, 27),
    ]
    _draw_hose_ribbon(cv, hose_pts)

    # Brass & Red Fog Nozzle at end of hose (`x=22..26, y=26..28`)
    cv.rect(22, 26, 26, 28, C("cha", 1))
    cv.hline(22, 24, 27, C("maple", 4))
    cv.hline(24, 25, 27, C("cha", 6))
    cv.p(26, 27, C("white", 6))  # water droplet glint at tip

    # Classic Red Korean Pillar Fire Hydrant (`x=4..14, y=4..23`)
    # Flanged cast-iron base (`x=5..13, y=21..23`)
    cv.rect(5, 21, 13, 23, C("maple", 0))
    cv.hline(6, 12, 22, C("maple", 3))
    # Cylindrical red barrel (`x=6..12, y=9..21`)
    for y in range(9, 22):
        for x in range(6, 13):
            if x in (6, 12):
                cv.p(x, y, C("maple", 0))
            elif y == 10:
                # Upper flange ring under bonnet
                cv.p(x, y, C("aka", 6 if x < 10 else 4))
            elif x == 7:
                cv.p(x, y, C("aka", 5))
            elif x <= 9:
                cv.p(x, y, C("maple", 4))
            elif x == 10:
                cv.p(x, y, C("maple", 3))
            else:
                cv.p(x, y, C("maple", 2))

    # Domed hydrant bonnet (`x=6..12, y=6..9`) + top pentagon operating nut (`x=8..10, y=4..5`)
    cv.rect(7, 6, 11, 8, C("maple", 0))
    cv.rect(8, 6, 10, 8, C("maple", 4))
    cv.p(8, 6, C("aka", 6))
    cv.rect(8, 4, 10, 5, C("cha", 6))
    cv.p(9, 4, C("white", 5))

    # Left capped outlet port (`x=4..6, y=12..15`) + hanging steel cap chain
    cv.rect(4, 12, 6, 15, C("maple", 0))
    cv.rect(4, 13, 5, 14, C("maple", 4))
    cv.p(5, 16, C("steel", 4))
    cv.p(6, 17, C("steel", 4))

    # Right uncapped brass Storz coupling (`x=12..15, y=12..15`) feeding the firehose!
    cv.rect(12, 12, 15, 15, C("cha", 1))
    cv.rect(13, 13, 14, 14, C("cha", 6))
    cv.p(13, 12, C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 11. oz-f18-prop-manhole-steam-barricade (2x2 = 32x32, low_furniture)
# ---------------------------------------------------------------------------


def build_manhole_steam_barricade() -> Canvas:
    cv = Canvas(32, 32)

    # Street asphalt/pavement collar & ground shadow (`x=2..30, y=14..30`)
    cv.ellipse_shadow(16.5, 22.5, 13.5, 7.2)

    # 1) Back Folding Yellow Safety A-Frame Barricade (`x=7..24, y=5..17`)
    # Tubular yellow legs
    cv.vline(7, 6, 17, C("cha", 1))
    cv.vline(8, 6, 17, C("cha", 6))
    cv.vline(23, 6, 17, C("cha", 5))
    cv.vline(24, 6, 17, C("cha", 1))
    # Top yellow/black hazard rail (`y=6..9`, ZERO text!) + lower yellow crossbar (`y=13`)
    for y in range(6, 10):
        for x in range(7, 25):
            if y in (6, 9) or x in (7, 24):
                cv.p(x, y, C("cha", 0))
            else:
                stripe = ((x + y) // 2) % 2 == 0
                cv.p(x, y, C("cha", 7) if stripe else C("kuro", 0))
    cv.hline(8, 23, 13, C("cha", 5))
    cv.hline(8, 23, 14, C("cha", 1))

    # 2) Open Circular Sewer Manhole Rim & Dark Abyss Shaft (`cx=14, cy=21, rx=7, ry=4`)
    for dy in range(-4, 5):
        for dx in range(-7, 8):
            d = math.hypot(dx / 7.2, dy / 4.2)
            if d > 1.0:
                continue
            x, y = 14 + dx, 21 + dy
            if d > 0.76:
                # Cast-iron / concrete street rim collar
                cv.p(x, y, C("stone", 4 if (dy < 0 and dx < 2) else 2))
            elif d > 0.62:
                cv.p(x, y, C("kuro", 2 if dy > 0 else 1))
            else:
                # Pitch-dark sewer shaft interior (`#0f1723`, ZERO `#000000`!)
                cv.p(x, y, C("ink", 0))
    # Steel sewer maintenance ladder rungs visible inside north shaft wall!
    cv.vline(12, 19, 23, C("steel", 2))
    cv.vline(16, 19, 23, C("steel", 2))
    cv.hline(13, 15, 20, C("steel", 4))
    cv.hline(13, 15, 22, C("steel", 3))

    # 3) Displaced Heavy Cast-Iron Manhole Cover dragged front-right (`cx=21, cy=25, rx=7, ry=4`)
    for dy in range(-4, 5):
        for dx in range(-7, 8):
            d = math.hypot(dx / 7.0, dy / 3.9)
            if d > 1.0:
                continue
            x, y = 21 + dx, 25 + dy
            if dy >= 2 and d > 0.78:
                # Thick heavy cast-iron edge rim
                cv.p(x, y, C("kuro", 0))
            elif d > 0.82:
                cv.p(x, y, C("kuro", 4 if (dy <= 0 and dx <= 1) else 1))
            else:
                # Geometric waffle grip pattern on iron cover (ZERO text!)
                waffle = (dx % 2 == 0) and (dy % 2 == 0)
                cv.p(x, y, C("kuro", 4 if waffle else 2))
    # Pick-hole notch on cover edge
    cv.p(17, 25, C("ink", 0))

    # 4) Left & Right Angled Folding Yellow Side Wings (`x=2..8, y=9..25` & `x=24..29, y=9..22`)
    # Left folding A-frame wing
    cv.line(7, 7, 3, 12, C("cha", 6))
    cv.line(7, 10, 3, 15, C("kuro", 0))
    cv.line(7, 8, 3, 13, C("cha", 7))
    cv.line(7, 14, 3, 19, C("cha", 5))
    cv.vline(3, 12, 24, C("cha", 6))
    cv.vline(2, 12, 24, C("cha", 1))
    cv.p(3, 25, C("kuro", 1))
    # Right folding A-frame wing
    cv.line(24, 7, 28, 11, C("cha", 6))
    cv.line(24, 9, 28, 13, C("kuro", 0))
    cv.line(24, 14, 28, 18, C("cha", 4))
    cv.vline(28, 11, 21, C("cha", 5))
    cv.vline(29, 11, 21, C("cha", 1))
    cv.p(28, 22, C("kuro", 1))

    # 5) Eerie Dark Occult/Toxic Sewer Mist Wisps Rising (`y=1..20`, 100% opaque `alpha=255`!)
    # Sculpted S-curling vapor tendrils in `kawara[1..4]` (dark violet-indigo) + `teal[2..3]` miasma
    wisps = [
        # Main central curling plume (`y=2..20`)
        (14, 20, "kawara", 2), (15, 20, "kawara", 3),
        (13, 19, "kawara", 2), (14, 19, "kawara", 4), (15, 19, "teal", 2),
        (12, 18, "kawara", 2), (13, 18, "kawara", 4), (14, 18, "teal", 3),
        (12, 17, "kawara", 3), (13, 17, "kawara", 5), (14, 17, "kawara", 3),
        (13, 16, "kawara", 2), (14, 16, "kawara", 4), (15, 16, "teal", 2),
        (14, 15, "kawara", 3), (15, 15, "kawara", 5), (16, 15, "kawara", 3),
        (15, 14, "kawara", 4), (16, 14, "teal", 3), (17, 14, "kawara", 2),
        (15, 13, "kawara", 3), (16, 13, "kawara", 4),
        (14, 12, "kawara", 3), (15, 12, "kawara", 5),
        (13, 11, "kawara", 2), (14, 11, "teal", 3), (15, 11, "kawara", 3),
        (13, 10, "kawara", 4), (14, 10, "kawara", 5),
        (14, 9, "kawara", 4), (15, 9, "kawara", 3),
        (15, 8, "kawara", 3), (16, 8, "teal", 2),
        (15, 7, "kawara", 4),
        (14, 5, "kawara", 3), (15, 4, "kawara", 4), (14, 3, "kawara", 2),
        # Secondary left wisp (`x=9..11, y=10..16`)
        (10, 16, "kawara", 2), (10, 15, "kawara", 3), (9, 14, "kawara", 4),
        (10, 13, "teal", 2), (10, 12, "kawara", 3), (11, 10, "kawara", 2),
        # Secondary right wisp (`x=18..20, y=9..17`)
        (18, 17, "kawara", 2), (19, 16, "kawara", 3), (19, 15, "teal", 2),
        (18, 13, "kawara", 4), (19, 12, "kawara", 3), (18, 9, "kawara", 2),
    ]
    for wx, wy, wramp, widx in wisps:
        cv.p(wx, wy, C(wramp, widx))

    return cv


# ---------------------------------------------------------------------------
# 12. oz-f18-prop-crow-dead-tree (3x4 = 48x64, organic)
# ---------------------------------------------------------------------------


def _draw_bark_limb(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, r0: float, r1: float
) -> None:
    """Draw a tapered gnarled deadwood limb with top-left sunlit bark & dark underside."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
    for s in range(steps + 1):
        t = s / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t + math.sin(t * math.pi) * 0.6
        r = r0 + (r1 - r0) * t
        ri = int(math.ceil(r))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                dist = math.hypot(dx, dy)
                if dist > r + 0.35:
                    continue
                px, py = int(round(cx + dx)), int(round(cy + dy))
                if dist > r - 0.55:
                    # Bark contour: darker on bottom-right, darkwood[1] on top-left
                    cv.p(px, py, C("darkwood", 0 if (dx >= 0 or dy >= 1) else 1))
                else:
                    n = _hnoise(px, py, 911) % 5
                    if dx + dy < 0:
                        cv.p(px, py, C("cedar", 4) if n == 0 else C("wood", 4))
                    elif dx + dy == 0:
                        cv.p(px, py, C("wood", 3 if n != 0 else 2))
                    else:
                        cv.p(px, py, C("darkwood", 2 if n != 0 else 1))


def _draw_crow(cv: Canvas, x: int, y: int, facing_right: bool = True) -> None:
    """Draw a crisp perched black crow (`~7x7` px) with iridescent sheen, beak & tail."""
    d = 1 if facing_right else -1
    # Tail feathers angled down-back below branch
    cv.p(x - d * 2, y + 1, C("kuro", 0))
    cv.p(x - d * 3, y + 2, C("kuro", 1))
    cv.p(x - d * 3, y + 3, C("kuro", 0))
    cv.p(x - d * 2, y + 2, C("kawara", 1))
    # Plump perched body (`x-1..x+1, y-2..y`)
    cv.rect(x - 1, y - 2, x + 1, y, C("kuro", 0))
    cv.p(x - d, y - 2, C("navy", 2))      # iridescent blue-violet wing highlight
    cv.p(x, y - 1, C("kawara", 2))
    cv.p(x, y + 1, C("cha", 2))           # tiny claw gripping branch
    # Head (`x+d, y-4..y-3`) + sharp hooked beak + glinting red/pale eye
    cv.rect(x + (0 if d > 0 else -1), y - 4, x + (1 if d > 0 else 0), y - 3, C("kuro", 1))
    cv.p(x + d, y - 4, C("kuro", 2))
    cv.p(x + d, y - 3, C("red", 4))       # eerie crimson crow eye
    cv.p(x + d * 2, y - 3, C("kuro", 4))  # sharp beak
    cv.p(x + d * 3, y - 3, C("kuro", 2))


def build_crow_dead_tree() -> Canvas:
    cv = Canvas(48, 64)

    # Broad 2-tone ground shadow + dry soil/pebble mound at base (`y=52..62`)
    cv.ellipse_shadow(25.0, 57.5, 16.5, 4.5)
    for dy in range(-3, 4):
        for dx in range(-12, 13):
            if math.hypot(dx / 12.0, dy / 3.2) <= 1.0:
                px, py = 24 + dx, 56 + dy
                n = _hnoise(px, py, 77) % 4
                cv.p(px, py, C("soil", 2 if (dy < 1 and n != 0) else 1))

    # Clawing buttress roots (`y=49..60`)
    _draw_bark_limb(cv, 22, 50, 11, 57, 2.2, 0.8)
    _draw_bark_limb(cv, 24, 51, 18, 60, 2.0, 0.8)
    _draw_bark_limb(cv, 26, 50, 36, 58, 2.2, 0.8)
    _draw_bark_limb(cv, 25, 51, 29, 60, 1.8, 0.7)

    # Gnarled S-curved main deadwood trunk (`y=24..52`)
    _draw_bark_limb(cv, 24, 52, 22, 39, 4.4, 3.8)
    _draw_bark_limb(cv, 22, 39, 25, 25, 3.7, 2.9)

    # Primary forked crooked limbs + secondary spiky dead twigs (`x=3..44, y=4..35`)
    # Lower-left dead stub branch
    _draw_bark_limb(cv, 21, 37, 11, 34, 1.9, 0.9)
    cv.line(11, 34, 7, 31, C("darkwood", 1))
    cv.line(11, 34, 8, 36, C("darkwood", 0))

    # Sweeping upper-left main bough
    _draw_bark_limb(cv, 23, 28, 12, 20, 2.5, 1.4)
    _draw_bark_limb(cv, 12, 20, 5, 13, 1.3, 0.6)
    cv.line(5, 13, 3, 9, C("darkwood", 1))
    cv.line(7, 15, 4, 17, C("darkwood", 0))
    _draw_bark_limb(cv, 15, 22, 14, 11, 1.3, 0.6)
    cv.line(14, 11, 11, 6, C("darkwood", 1))
    cv.line(14, 11, 17, 7, C("wood", 3))

    # Central high crown fork (`y=4..25`)
    _draw_bark_limb(cv, 25, 25, 23, 13, 2.2, 1.2)
    _draw_bark_limb(cv, 23, 13, 20, 5, 1.1, 0.5)
    _draw_bark_limb(cv, 23, 13, 28, 7, 1.1, 0.6)
    cv.line(28, 7, 31, 4, C("darkwood", 1))

    # Sweeping right main bough (`x=25..44, y=12..29`)
    _draw_bark_limb(cv, 25, 27, 36, 22, 2.4, 1.4)
    _draw_bark_limb(cv, 36, 22, 43, 16, 1.3, 0.6)
    cv.line(43, 16, 45, 12, C("darkwood", 1))
    cv.line(40, 19, 44, 21, C("darkwood", 0))
    _draw_bark_limb(cv, 32, 24, 35, 13, 1.2, 0.6)
    cv.line(35, 13, 39, 9, C("darkwood", 1))
    _draw_bark_limb(cv, 26, 33, 38, 30, 1.7, 0.8)
    cv.line(38, 30, 42, 27, C("darkwood", 1))
    cv.line(38, 30, 41, 33, C("darkwood", 0))

    # Deep dark hollow tree-knot cavity in trunk (`x=22..24, y=41..45`) + vertical bark fissures
    cv.rect(22, 41, 24, 45, C("darkwood", 0))
    cv.vline(23, 42, 44, C("ink", 0))
    cv.vline(21, 41, 45, C("cedar", 4))  # sunlit callus rim around hollow
    cv.line(20, 46, 20, 51, C("darkwood", 1))
    cv.line(25, 45, 26, 51, C("darkwood", 0))

    # Tattered Sacred Straw Cord (`새끼 금줄`) wrapped around mid-trunk (`x=19..27, y=34..38`)
    for ry in (35, 37):
        for x in range(19, 27):
            twist = (x + ry) % 2 == 0
            cv.p(x, ry, C("cha", 7 if (twist and x < 24) else 5))
        cv.p(18, ry, C("cha", 2))
        cv.p(27, ry, C("cha", 1))
    # Frayed straw knot & fluttering torn white hanji strip on right (`zero text`)
    cv.line(26, 37, 29, 40, C("cha", 6))
    cv.line(25, 37, 27, 41, C("yellow", 4))
    cv.p(22, 38, C("white", 6))
    cv.p(22, 39, C("cream", 5))
    cv.p(23, 40, C("cream", 4))

    # 4 Perched Dark Crows (`까마귀`) watching over the street!
    _draw_crow(cv, 10, 19, facing_right=True)
    _draw_crow(cv, 26, 8, facing_right=False)
    _draw_crow(cv, 36, 21, facing_right=False)
    _draw_crow(cv, 35, 30, facing_right=True)

    return cv


# ---------------------------------------------------------------------------
# Metadata & Verification Entrypoint
# ---------------------------------------------------------------------------

METADATA_V38 = [
    {
        "id": "oz-f18-prop-siren-speaker-tower",
        "name": "재난 경보 확성기 철탑",
        "type": "tall_furniture",
        "w": 2,
        "h": 4,
        "tags": [
            "occult-zombie",
            "tall_furniture",
            "siren",
            "speaker-tower",
            "emergency-broadcast",
            "civil-defense",
            "quarantine",
        ],
        "description": "상단 적색 점멸 경광등과 4방향 리플렉스 혼 확성기, 경사 태양광 패널, 하단 제어함과 황흑 안전 기단을 갖춘 재난 경보 확성기 철탑.",
    },
    {
        "id": "oz-f18-prop-biohazard-drum-pallet",
        "name": "생물재해 밀봉 드럼통 팔레트",
        "type": "container",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "container",
            "biohazard",
            "drum",
            "barrel",
            "pallet",
            "quarantine",
        ],
        "description": "목재 팔레트 위에 오렌지 라쳇 벨트로 결박된 황색·암청색 밀봉 생물재해 드럼통 4기와 무문자 기하 삼엽(트레포일) 경고 표식.",
    },
    {
        "id": "oz-f18-prop-quarantine-triage-cot",
        "name": "야외 방역 간이 침상·링거",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "low_furniture",
            "triage",
            "cot",
            "iv-stand",
            "medical",
            "quarantine",
        ],
        "description": "접이식 올리브 캔버스 야전 간이 침상과 스테인리스 링거 폴대·수액팩, 에메랄드 그린 십자(적색 0화소) 구급 케이스.",
    },
    {
        "id": "oz-f18-prop-abandoned-luggage-pile",
        "name": "피난민 방치 캐리어·배낭 더미",
        "type": "small_prop",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "small_prop",
            "luggage",
            "suitcase",
            "backpack",
            "evacuation",
            "clutter",
        ],
        "description": "긴급 대피 중 거리에 버려진 하드쉘 롤링 캐리어, 반쯤 열린 소형 수트케이스, 침낭 매트 결속 등산 배낭과 쏟아진 생수·손전등 더미.",
    },
    {
        "id": "oz-f18-prop-convenience-parasol-set",
        "name": "편의점 야외 파라솔 플라스틱 테이블",
        "type": "low_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "occult-zombie",
            "low_furniture",
            "convenience-store",
            "parasol",
            "plastic-table",
            "outdoor-seating",
            "street",
        ],
        "description": "청백 스트라이프 8각 편의점 야외 파라솔과 컵라면이 놓인 원형 플라스틱 테이블, 포개진 파란 의자 및 옆으로 쓰러진 플라스틱 의자.",
    },
    {
        "id": "oz-f18-prop-lpg-gas-cylinder-rack",
        "name": "식당 외벽 LPG 가스통 케이지",
        "type": "container",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "container",
            "lpg",
            "gas-cylinder",
            "cage",
            "alley",
            "exterior",
        ],
        "description": "함석 빗물 가림막 철망 케이지 안에 쇠사슬과 자물쇠로 고정된 50kg 회색 LPG 가스통 한 쌍과 동관 자동절체 매니폴드 밸브.",
    },
    {
        "id": "oz-f18-prop-ac-outdoor-stack",
        "name": "상가 외벽 에어컨 실외기 3단",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "tall_furniture",
            "air-conditioner",
            "condenser",
            "alley",
            "commercial",
            "exterior",
        ],
        "description": "골목 앵글 철제 브래킷 선반에 3단으로 적층 설치된 녹슨 상가 에어컨 실외기 팬 유닛과 보온 냉매 배관·드레인 호스 다발.",
    },
    {
        "id": "oz-f18-prop-missing-flyer-board",
        "name": "실종자 전단 붙은 거리 게시판",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "low_furniture",
            "bulletin-board",
            "missing-flyers",
            "notice-board",
            "outbreak",
            "street",
        ],
        "description": "청록 지붕 동네 철제 게시판 가득 겹겹이 핀으로 꽂힌 무문자 실루엣 사진·색지 전단들과 바닥에 흩날린 종이 조각.",
    },
    {
        "id": "oz-f18-prop-subway-turnstile-row",
        "name": "지하철 개찰구 게이트열",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": [
            "occult-zombie",
            "low_furniture",
            "subway",
            "turnstile",
            "metro-gate",
            "transit",
            "quarantine",
        ],
        "description": "시안·적색 무문자 LED 카드 단말기를 갖춘 브러시드 스테인리스 한국 지하철 개찰구 4기 3통로(정상 플랩·강제 파손 플랩·삼각대 바).",
    },
    {
        "id": "oz-f18-prop-fire-hydrant-hose",
        "name": "소화전과 풀린 소방호스",
        "type": "small_prop",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "small_prop",
            "fire-hydrant",
            "firehose",
            "traffic-cone",
            "disaster",
            "street",
        ],
        "description": "균열 간 콘크리트 보도 위 적색 지상식 소화전과 황동 커플링에서 구불구불 풀려 나온 캔버스 소방호스·관창, 주황 라바콘.",
    },
    {
        "id": "oz-f18-prop-manhole-steam-barricade",
        "name": "열린 맨홀과 안전 펜스",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "low_furniture",
            "manhole",
            "sewer",
            "safety-barricade",
            "miasma",
            "street",
        ],
        "description": "무거운 주철 뚜껑이 옆으로 밀려 열린 하수구 맨홀 수직구와 접이식 황흑 안전 펜스, 아래에서 피어오르는 어두운 불길한 독기.",
    },
    {
        "id": "oz-f18-prop-crow-dead-tree",
        "name": "까마귀 앉은 고사목",
        "type": "organic",
        "w": 3,
        "h": 4,
        "tags": [
            "occult-zombie",
            "organic",
            "dead-tree",
            "crow",
            "geumjul",
            "occult",
            "outdoor",
        ],
        "description": "뒤틀린 옹이 줄기에 해진 새끼 금줄과 한지 조각이 감겨 있고, 앙상한 가지마다 검은 까마귀 네 마리가 내려앉은 불길한 고사목.",
    },
]

BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int]]] = [
    ("oz-f18-prop-siren-speaker-tower.png", build_siren_speaker_tower, (32, 64)),
    ("oz-f18-prop-biohazard-drum-pallet.png", build_biohazard_drum_pallet, (48, 32)),
    ("oz-f18-prop-quarantine-triage-cot.png", build_quarantine_triage_cot, (48, 32)),
    ("oz-f18-prop-abandoned-luggage-pile.png", build_abandoned_luggage_pile, (48, 32)),
    ("oz-f18-prop-convenience-parasol-set.png", build_convenience_parasol_set, (48, 48)),
    ("oz-f18-prop-lpg-gas-cylinder-rack.png", build_lpg_gas_cylinder_rack, (32, 32)),
    ("oz-f18-prop-ac-outdoor-stack.png", build_ac_outdoor_stack, (32, 48)),
    ("oz-f18-prop-missing-flyer-board.png", build_missing_flyer_board, (48, 32)),
    ("oz-f18-prop-subway-turnstile-row.png", build_subway_turnstile_row, (64, 32)),
    ("oz-f18-prop-fire-hydrant-hose.png", build_fire_hydrant_hose, (32, 32)),
    ("oz-f18-prop-manhole-steam-barricade.png", build_manhole_steam_barricade, (32, 32)),
    ("oz-f18-prop-crow-dead-tree.png", build_crow_dead_tree, (48, 64)),
]


def _assert_invariants(filename: str, cv: Canvas) -> None:
    if filename == "oz-f18-prop-quarantine-triage-cot.png":
        forbidden_red_ramps = ("red", "maple", "aka", "brick", "pink")
        forbidden_set = {c for rname in forbidden_red_ramps for c in R[rname]}
        red_px = sum(
            1
            for y in range(cv.h)
            for x in range(cv.w)
            if cv.get(x, y) in forbidden_set
        )
        assert red_px == 0, f"{filename}: found {red_px} red-family pixels (MUST BE ZERO)"
        emerald = C("green", 4)
        em_px = sum(
            1
            for y in range(cv.h)
            for x in range(cv.w)
            if cv.get(x, y) == emerald
        )
        assert em_px >= 7, f"{filename}: emerald green[4] cross missing ({em_px} px)"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v38.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v38_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_invariants(filename, cv)
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_path, out_dir / filename))

        assert len(METADATA_V38) == len(BUILDERS) == 12
        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V38, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for src, dst in staged_pngs:
            os.replace(src, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dst) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / dst.name)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V38)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
