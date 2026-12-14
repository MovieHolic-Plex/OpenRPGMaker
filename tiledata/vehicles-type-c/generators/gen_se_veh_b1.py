#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Sengoku-Edo Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Sengoku-Edo vehicle chassis (4 variants total),
locked 100% to `harness/object-gen-v2/palettes/sengoku-edo.json`:
  - Facing right (+x), 100% 0-degree horizontal roof/deck/beam/shaft/gunwale edges
  - ZERO diagonal/isometric skew
  - Generous sunlit flat/curved 3/4 top planes (>= 24% height)
  - Crisp dark grounded contact shadow using palette darkest ink color (ink[0] #0e1725)
  - ZERO #000000, binary alpha (0 or 255), pv=0, av=0, blk=0

1. `se-veh-daimyo-coach` (80x32, 5x2 tiles) — `draw_daimyo_coach(variant="a"|"b")`:
   - `a`: Edo/Heian aristocratic lacquered ox-carriage (Gosho-guruma / 牛車) facing right
   - `b`: Daimyo's lacquered Norimono palanquin (駕籠) on thick black-and-gold top carrying beam

2. `se-veh-daihachi-cart` (64x32, 4x2 tiles) — `draw_daihachi_cart(variant="a"|"b")`:
   - `a`: Classic Edo merchant wooden Daihachiguruma (大八車) handcart with komodaru & tawara
   - `b`: Edo canal flat-bottomed wooden cargo skiff (Takasebune / 高瀬舟) with timber, fish baskets & rope
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


_RAMPS: dict[str, list[RGBA]] | None = None


def _get_ramps() -> dict[str, list[RGBA]]:
    global _RAMPS
    if _RAMPS is None:
        _RAMPS = load_ramps(PALETTE_PATH)
    return _RAMPS


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def _draw_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
    *,
    rows: int = 3,
) -> None:
    """Crisp dark grounded contact shadow using palette darkest ink color ink[0] (#0e1725)."""
    ink = R["ink"]
    if rows >= 1:
        cv.hline(x0 + 2, x1 - 2, y_top, ink[0])
    if rows >= 2:
        cv.hline(x0, x1, y_top + 1, ink[0])
        cv.set(x0, y_top + 1, ink[1])
        cv.set(x1, y_top + 1, ink[1])
    if rows >= 3:
        cv.hline(x0 + 2, x1 - 2, y_top + 2, ink[0])
        cv.set(x0 + 2, y_top + 2, ink[1])
        cv.set(x1 - 2, y_top + 2, ink[1])


def _draw_kamon_gold(cv: Canvas, cx: int, cy: int, R: dict[str, list[RGBA]], *, large: bool = False) -> None:
    """Crisp circular gold family crest (kamon) emblem on dark lacquer."""
    ora = R["orange"]
    yel = R["yellow"]
    if large:
        ring = [
            (-1, -2), (0, -2), (1, -2),
            (-2, -1), (2, -1),
            (-2, 0), (2, 0),
            (-2, 1), (2, 1),
            (-1, 2), (0, 2), (1, 2),
        ]
        for dx, dy in ring:
            cv.set(cx + dx, cy + dy, ora[4] if (dx + dy) <= 0 else ora[3])
        cv.set(cx, cy - 1, yel[5])
        cv.set(cx - 1, cy + 1, ora[5])
        cv.set(cx + 1, cy + 1, ora[4])
        cv.set(cx, cy, ora[2])
    else:
        for dx, dy in [(0, -1), (-1, 0), (1, 0), (0, 1)]:
            cv.set(cx + dx, cy + dy, ora[4])
        cv.set(cx - 1, cy - 1, ora[3])
        cv.set(cx + 1, cy - 1, ora[3])
        cv.set(cx, cy, yel[5])


def _draw_gosho_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Giant iconic narrow-spoked wooden wheel (17x17, r=8) of a Gosho-guruma."""
    ink = R["ink"]
    kuro = R["kuro"]
    cha = R["cha"]
    ora = R["orange"]
    yel = R["yellow"]
    maple = R["maple"]
    dw = R["darkwood"]

    # Dark recessed shadow inside upper wheel arch so all slender spokes pop cleanly
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if dx * dx + dy * dy < 38:
                if dy <= 3:
                    cv.set(cx + dx, cy + dy, ink[0])

    # 8 primary slender wooden spokes + fine intermediate radial sub-spokes
    for r in range(2, 7):
        cv.set(cx, cy - r, cha[6] if r >= 4 else cha[5])
        cv.set(cx, cy + r, cha[5] if r <= 4 else cha[4])
        cv.set(cx - r, cy, cha[5])
        cv.set(cx + r, cy, cha[5])
    for r in range(2, 6):
        cv.set(cx - r, cy - r, cha[6])
        cv.set(cx + r, cy - r, cha[5])
        cv.set(cx - r, cy + r, cha[4])
        cv.set(cx + r, cy + r, cha[4])

    sub_pts = [
        (-2, -5), (2, -5), (-5, -2), (5, -2),
        (-5, 2), (5, 2), (-2, 5), (2, 5),
    ]
    for dx, dy in sub_pts:
        cv.set(cx + dx, cy + dy, cha[3] if dy > 0 else cha[4])

    # Crisp circular outer iron-rimmed wooden felloe (radius 7..8 -> 17x17, y = cy-8..cy+8)
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            d2 = dx * dx + dy * dy
            if 54 <= d2 <= 68:
                if dy >= 5 or dx >= 6:
                    cv.set(cx + dx, cy + dy, ink[0] if dy >= 7 else kuro[1])
                elif dy <= -5:
                    cv.set(cx + dx, cy + dy, kuro[3])
                else:
                    cv.set(cx + dx, cy + dy, kuro[2])
            elif 38 <= d2 < 54:
                if (dx == 0 and abs(dy) == 7) or (dy == 0 and abs(dx) == 7):
                    cv.set(cx + dx, cy + dy, ora[4])
                elif dy <= -3:
                    cv.set(cx + dx, cy + dy, cha[6] if dx <= 2 else cha[5])
                elif dy >= 4:
                    cv.set(cx + dx, cy + dy, dw[3])
                else:
                    cv.set(cx + dx, cy + dy, cha[4])

    # Projecting central lacquered & bronze-capped hub (koshiki)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, maple[2] if dy > 0 else maple[3])
    cv.hline(cx - 1, cx + 1, cy - 1, ora[4])
    cv.hline(cx - 1, cx + 1, cy + 1, ora[2])
    cv.set(cx - 1, cy, ora[4])
    cv.set(cx + 1, cy, ora[3])
    cv.set(cx, cy, yel[5])


def _draw_daihachi_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Sturdy 15x15 (r=7) spoked cedar wheel of an Edo merchant Daihachiguruma."""
    ink = R["ink"]
    cha = R["cha"]
    cedar = R["cedar"]
    steel = R["steel"]
    dw = R["darkwood"]

    # Dark under-cart wheelhouse backing behind upper half of wheel
    for dy in range(-5, 3):
        for dx in range(-5, 6):
            if dx * dx + dy * dy < 28:
                cv.set(cx + dx, cy + dy, ink[0])

    # 8 sturdy wooden spokes
    for r in range(2, 6):
        cv.set(cx, cy - r, cha[6])
        cv.set(cx, cy + r, cha[4])
        cv.set(cx - r, cy, cha[5])
        cv.set(cx + r, cy, cha[5])
    for r in range(2, 5):
        cv.set(cx - r, cy - r, cha[6])
        cv.set(cx + r, cy - r, cha[5])
        cv.set(cx - r, cy + r, cha[4])
        cv.set(cx + r, cy + r, cha[4])

    # Outer iron tire + thick cedar felloe ring (r^2 in 28..52 -> 15x15)
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d2 = dx * dx + dy * dy
            if 42 <= d2 <= 52:
                if dy >= 5:
                    cv.set(cx + dx, cy + dy, ink[0])
                elif dy <= -4:
                    cv.set(cx + dx, cy + dy, steel[3])
                else:
                    cv.set(cx + dx, cy + dy, steel[1])
            elif 28 <= d2 < 42:
                if dy <= -3:
                    cv.set(cx + dx, cy + dy, cha[6] if dx <= 1 else cha[5])
                elif dy >= 3:
                    cv.set(cx + dx, cy + dy, dw[3])
                else:
                    cv.set(cx + dx, cy + dy, cedar[4])

    # Heavy iron-banded wooden axle hub
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                cv.set(cx + dx, cy + dy, dw[3])
    cv.set(cx - 1, cy - 1, steel[4])
    cv.set(cx, cy - 1, steel[5])
    cv.set(cx, cy, ink[1])
    cv.set(cx + 1, cy, steel[3])


def draw_daimyo_coach(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Sengoku/Edo aristocratic transport chassis facing right (+x).

    variant="a": Gosho-guruma (牛車) aristocratic lacquered ox-carriage facing right.
    variant="b": Daimyo's lacquered Norimono palanquin (駕籠) on black-and-gold top carrying beam.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported daimyo_coach variant: {variant!r}")

    R = _get_ramps()
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    maple = R["maple"]
    midori = R["midori"]
    ibushi = R["ibushi"]

    cv = Canvas(80, 32)

    if variant == "a":
        # =====================================================================
        # VARIANT A: Gosho-guruma (牛車) Aristocratic Lacquered Ox-Carriage
        # 80x32, facing right (+x), 100% 0-degree horizontal edges
        # Sunlit 3/4 roof deck: y=2..11 (10px tall = 31.25% of 32px >= 24%!)
        # =====================================================================

        # 1. Grounded contact shadow beneath carriage axle/wheel & front shaft stand (ink[0])
        _draw_contact_shadow(cv, 12, 48, 28, R, rows=3)
        cv.hline(19, 37, 31, ink[0])
        cv.hline(69, 76, 30, ink[0])
        cv.set(69, 30, ink[1])
        cv.set(76, 30, ink[1])

        # 2. Rear stabilizing shaft tails (ko-nagae) protruding horizontally left (x=2..9)
        cv.hline(3, 9, 19, kuro[3])
        cv.hline(3, 9, 20, kuro[1])
        cv.set(2, 19, ora[4])
        cv.set(2, 20, ora[2])

        cv.hline(2, 9, 23, kuro[4])
        cv.hline(2, 9, 24, kuro[1])
        cv.set(1, 23, ora[5])
        cv.set(1, 24, ora[3])

        # 3. Long horizontal front ox-shafts (nagae / 轅) extending right (x=50..77)
        #    Parallel 0-degree horizontal shafts separated vertically to show 3/4 top depth!
        cv.hline(50, 75, 18, kuro[4])
        cv.hline(50, 75, 19, kuro[1])
        for gx in (56, 64, 71):
            cv.set(gx, 18, ora[4])
            cv.set(gx, 19, ora[2])

        cv.hline(50, 77, 23, kuro[5])
        cv.hline(50, 77, 24, kuro[1])
        for gx in (56, 64, 71):
            cv.set(gx, 23, ora[5])
            cv.set(gx, 24, ora[3])

        # Front wooden ox-yoke crossbar (kubiki / 軛) linking far & near shafts at x=74..76
        cv.vline(74, 17, 25, cha[5])
        cv.vline(75, 17, 25, cha[6])
        cv.vline(76, 18, 24, cha[3])
        cv.rect(74, 16, 75, 17, ora[5])
        cv.rect(74, 25, 75, 26, ora[4])
        cv.set(77, 23, ora[5])
        cv.set(77, 24, ora[3])
        cv.set(73, 20, red[3])
        cv.set(73, 21, red[2])
        # Lacquered shaft prop-stand (shigi / 榻) holding horizontal shafts level (x=72..73, y=25..29)
        cv.vline(72, 25, 29, dw[3])
        cv.vline(73, 25, 29, cha[4])
        cv.hline(71, 74, 29, ora[3])

        # 4. Sunlit 3/4 Front & Rear Veranda Platforms (koshi-ita)
        cv.rect(5, 9, 18, 20, maple[4])
        cv.hline(5, 9, 18, ora[3])
        cv.vline(5, 16, 22, kuro[2])
        cv.set(5, 16, ora[4])
        cv.rect(5, 21, 9, 25, kuro[1])
        cv.hline(5, 9, 22, ora[3])

        cv.rect(49, 53, 17, 20, red[3])
        cv.hline(49, 53, 17, red[4])
        cv.hline(49, 54, 21, maple[4])
        cv.rect(49, 22, 54, 25, kuro[1])
        cv.hline(49, 54, 23, ora[3])
        cv.vline(53, 15, 20, kuro[3])
        cv.set(53, 15, ora[5])
        cv.hline(49, 53, 16, kuro[4])

        # 5. Carriage Cabin (Yakata) Side Elevation (x=9..48, y=12..27)
        cv.rect(9, 12, 48, 26, kuro[1])

        bays = [(12, 20), (23, 35), (38, 46)]
        for bx0, bx1 in bays:
            # Rolled bamboo sudare blind in upper half (y=13..16)
            for sy in range(13, 17):
                slat_c = yel[4] if (sy % 2 == 1) else cha[6]
                cv.hline(bx0, bx1, sy, slat_c)
            for tx in (bx0 + 2, (bx0 + bx1) // 2, bx1 - 2):
                cv.vline(tx, 13, 16, midori[3])
            cv.hline(bx0, bx1, 17, yel[5])

            # Deep crimson silk curtain (kicho) & interior below (y=18..20)
            cv.hline(bx0, bx1, 18, ink[0])
            cv.hline(bx0, bx1, 19, red[2])
            cv.hline(bx0, bx1, 20, red[3])
            mid_x = (bx0 + bx1) // 2
            cv.set(mid_x, 18, red[4])
            cv.set(mid_x, 19, ora[4])
            cv.set(bx0 + 1, 19, red[1])
            cv.set(bx1 - 1, 19, red[1])

        for px in (10, 11, 21, 22, 36, 37, 47, 48):
            cv.vline(px, 12, 25, kuro[2] if px % 2 == 0 else kuro[1])
        for px in (10, 21, 36, 47):
            cv.set(px, 13, ora[4])
            cv.set(px, 17, ora[3])
            cv.set(px, 21, ora[4])

        # Horizontal waist rail (y=21) in vermilion & gold
        cv.hline(9, 48, 21, maple[3])
        for gx in range(11, 48, 6):
            cv.set(gx, 21, ora[4])

        # Lower lacquered wainscot panels (koshihame, y=22..25) with gold kamon crests
        cv.rect(11, 22, 46, 25, kuro[0])
        cv.hline(11, 46, 22, kuro[2])
        _draw_kamon_gold(cv, 15, 23, R, large=False)
        _draw_kamon_gold(cv, 42, 23, R, large=False)

        # Heavy horizontal under-chassis axle truss & mounting brackets (y=26..27)
        cv.hline(8, 50, 26, dw[3])
        cv.hline(11, 47, 27, ink[0])
        cv.set(8, 26, ora[4])
        cv.set(50, 26, ora[4])

        # 6. Generous Sunlit 3/4 Curved Cypress-Bark & Black-Lacquer Roof (y=2..11)
        #    10px tall roof deck (31.25% of 32px canvas height!) — 100% 0-degree horizontal!
        cv.hline(9, 47, 2, kuro[4])
        cv.hline(8, 48, 3, kuro[5])
        cv.rect(7, 2, 8, 3, ora[4])
        cv.set(6, 2, ora[5])
        cv.rect(48, 2, 49, 3, ora[4])
        cv.set(50, 2, ora[5])
        for rx in (18, 28, 38):
            cv.rect(rx - 1, 2, rx + 1, 3, ora[4])
            cv.set(rx, 2, yel[5])

        roof_rows = [
            (4, 7, 49, dw[5], wood[4]),
            (5, 6, 50, wood[4], dw[5]),
            (6, 6, 50, dw[4], wood[3]),
            (7, 5, 51, dw[4], dw[3]),
            (8, 5, 51, dw[3], dw[4]),
            (9, 4, 52, dw[2], dw[3]),
            (10, 4, 52, kuro[3], kuro[4]),
        ]
        for ry, rx0, rx1, c_main, c_alt in roof_rows:
            for rx in range(rx0, rx1 + 1):
                c = c_alt if ((rx + ry * 2) % 5 == 0) else c_main
                cv.set(rx, ry, c)
            cv.set(rx0, ry, kuro[3] if ry <= 7 else ora[4])
            cv.set(rx0 + 1, ry, kuro[4])
            cv.set(rx1, ry, kuro[3] if ry <= 7 else ora[4])
            cv.set(rx1 - 1, ry, kuro[4])

        for rfx in (18, 28, 38):
            cv.vline(rfx, 4, 9, kuro[3])
            cv.set(rfx, 10, ora[4])

        cv.hline(4, 52, 11, kuro[1])
        cv.hline(6, 50, 11, maple[3])
        for gx in (5, 11, 18, 28, 38, 45, 51):
            cv.set(gx, 11, ora[4])
        cv.set(3, 9, ora[5])
        cv.set(3, 10, ora[3])
        cv.set(53, 9, ora[5])
        cv.set(53, 10, ora[3])

        # 7. Foreground Giant Iconic Narrow-Spoked Wooden Wheel (cx=28, cy=22, r=8 -> y=14..30)
        _draw_gosho_spoked_wheel(cv, 28, 22, R)

    else:
        # =====================================================================
        # VARIANT B: Daimyo's Lacquered Norimono Palanquin (大名駕籠 / 乗物)
        # 80x32, facing right (+x), resting horizontally on thick black-and-gold
        # carrying beam cantilevered cleanly across the top (x=2..77, 100% 0-degree!)
        # Sunlit 3/4 top beam + arched lacquer roof deck: y=3..12 (10px = 31.25% >= 24%!)
        # =====================================================================

        # 1. Grounded contact shadow beneath palanquin base skids (ink[0] #0e1725)
        _draw_contact_shadow(cv, 17, 62, 29, R, rows=3)
        # Subtle ambient ground shadow wisps beneath cantilevered carrying pole ends
        cv.hline(4, 11, 30, ink[0])
        cv.set(4, 30, ink[1])
        cv.set(11, 30, ink[1])
        cv.hline(68, 75, 30, ink[0])
        cv.set(68, 30, ink[1])
        cv.set(75, 30, ink[1])

        # 2. Sunlit 3/4 Arched Palanquin Roof Deck (x=18..61, y=5..12)
        # Far-side 3/4 roof slope peeking behind the top carrying beam (y=5..6)
        cv.hline(21, 58, 5, kuro[3])
        cv.hline(19, 60, 6, kuro[4])

        # Broad sunlit near-side 3/4 black-lacquer roof deck (y=8..11, x=18..61)
        for ry, c_base, c_hi in [
            (8, kuro[5], ibushi[5]),
            (9, kuro[4], kuro[5]),
            (10, kuro[3], kuro[4]),
            (11, kuro[2], kuro[3]),
        ]:
            for rx in range(18, 62):
                c = c_hi if ((rx + ry * 3) % 6 in (0, 1)) else c_base
                cv.set(rx, ry, c)
            cv.set(18, ry, ora[4])
            cv.set(19, ry, ora[3] if ry >= 10 else kuro[4])
            cv.set(61, ry, ora[4])
            cv.set(60, ry, ora[3] if ry >= 10 else kuro[4])

        # Gold decorative roof ribs & 0-degree horizontal eave molding (y=12)
        for rfx in (29, 40, 50):
            cv.vline(rfx, 8, 11, kuro[2])
            cv.set(rfx, 9, ora[3])
        cv.hline(17, 62, 12, kuro[1])
        cv.hline(19, 60, 12, ora[3])
        cv.set(17, 12, ora[5])
        cv.set(62, 12, ora[5])

        # 3. Thick Black-and-Gold Carrying Beam (nagabou / 担ぎ棒) across the top (x=2..77)
        #    100% 0-degree horizontal! Sunlit 3/4 top face (y=3..5) + vertical side face (y=6..7)
        cv.hline(2, 77, 3, kuro[4])
        cv.hline(2, 77, 4, kuro[6])
        cv.hline(2, 77, 5, kuro[4])
        cv.hline(2, 77, 6, kuro[2])
        cv.hline(2, 77, 7, kuro[0])

        # Ornate gold metal end-caps (kanagu), bearer shoulder plates & roof hinge brackets
        gold_bands = [
            (2, 6),     # rear end ferrule
            (11, 14),   # rear bearer gold collar
            (23, 26),   # rear roof hinge stirrup
            (39, 41),   # center ridge ferrule
            (53, 56),   # front roof hinge stirrup
            (65, 68),   # front bearer gold collar
            (73, 77),   # front end ferrule
        ]
        for gx0, gx1 in gold_bands:
            cv.hline(gx0, gx1, 3, ora[3])
            cv.hline(gx0, gx1, 4, yel[5])
            cv.hline(gx0, gx1, 5, ora[4])
            cv.hline(gx0, gx1, 6, ora[3])
            cv.hline(gx0, gx1, 7, ora[1])

        # Heavy gold stirrup straps locking the arched palanquin roof to the beam
        for hx in (24, 25, 54, 55):
            cv.vline(hx, 8, 11, ora[4] if hx % 2 == 0 else ora[3])

        # Padded crimson-and-gold bearer shoulder cushions & hanging silk cord tassels under beam ends
        for tx in (5, 74):
            cv.set(tx, 8, ora[4])
            cv.set(tx, 9, red[4])
            cv.set(tx - 1, 10, red[3])
            cv.set(tx + 1, 10, red[2])

        # 4. Dark Lacquer Palanquin Cabin (x=19..60, y=13..27) facing right (+x)
        cv.rect(20, 13, 59, 26, kuro[1])
        cv.hline(19, 60, 13, maple[3])   # upper vermilion door track
        for px in (20, 21, 28, 49, 58, 59):
            cv.vline(px, 13, 26, kuro[3] if px in (20, 59) else kuro[2])

        for cx_k in (20, 59):
            for cy_k in (14, 20, 25):
                cv.set(cx_k, cy_k, ora[4])

        # Central Sliding Door Window (x=30..47, y=14..20): fine bamboo-slat window (sudare)
        cv.rect(29, 14, 48, 20, maple[2])
        for wy in range(15, 19):
            slat = yel[4] if (wy % 2 == 1) else cha[6]
            cv.hline(30, 47, wy, slat)
        for wx in (33, 38, 44):
            cv.vline(wx, 15, 18, midori[3])
        # Glimpse of Daimyo's crimson silk armrest & dark interior below rolled blind edge
        cv.hline(30, 47, 19, ink[0])
        cv.hline(32, 45, 19, red[3])
        # Ornamental crimson tassel pull-cord on sliding door
        cv.set(46, 16, ora[4])
        cv.set(46, 17, red[4])
        cv.set(46, 18, red[3])

        # Forward-facing (+x) Daimyo lattice brow window on front right bay (x=51..57, y=15..19)
        cv.rect(51, 15, 57, 19, maple[2])
        for wy in (16, 18):
            cv.hline(52, 56, wy, yel[4])
        cv.hline(52, 56, 17, cha[5])
        cv.vline(54, 15, 19, ora[3])
        # Front lacquered armrest/sill protrusion facing right (+x) at x=60, y=19..25
        cv.vline(60, 19, 25, kuro[2])
        cv.set(60, 19, ora[4])

        # Horizontal gold waist molding across cabin (y=21)
        cv.hline(21, 58, 21, ora[3])
        for gx in range(23, 58, 5):
            cv.set(gx, 21, ora[4])

        # Lower glossy black-lacquer panels (y=22..26) with gleaming Gold Kamon Emblems!
        for ly in range(22, 27):
            c_row = kuro[2] if ly == 22 else (kuro[0] if ly >= 25 else kuro[1])
            cv.hline(21, 27, ly, c_row)
            cv.hline(29, 48, ly, c_row)
            cv.hline(50, 58, ly, c_row)

        _draw_kamon_gold(cv, 24, 17, R, large=False)
        _draw_kamon_gold(cv, 39, 24, R, large=True)
        _draw_kamon_gold(cv, 54, 24, R, large=False)

        # 5. Horizontal Resting Base Skids & Lacquered Mounting Sill (y=27..29, x=18..61)
        cv.hline(18, 61, 27, maple[3])
        cv.hline(18, 61, 28, kuro[2])
        for fx0, fx1 in [(19, 24), (37, 42), (55, 60)]:
            cv.hline(fx0, fx1, 29, kuro[1])
            cv.set(fx0, 28, ora[4])
            cv.set(fx1, 28, ora[4])

    return cv.im


def draw_daihachi_cart(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Edo merchant cargo vehicle/vessel facing right (+x).

    variant="a": Classic Edo merchant wooden Daihachiguruma (大八車) handcart with komodaru & tawara.
    variant="b": Edo canal flat-bottomed wooden cargo skiff (Takasebune / 高瀬舟) with timber, baskets & rope.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported daihachi_cart variant: {variant!r}")

    R = _get_ramps()
    ink = R["ink"]
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    fw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    ora = R["orange"]
    soil = R["soil"]
    earth = R["earth"]
    navy = R["navy"]
    white = R["white"]
    cw = R["coolwhite"]
    tile = R["tile"]
    glass = R["glass"]
    midori = R["midori"]
    red = R["red"]
    steel = R["steel"]

    cv = Canvas(64, 32)

    if variant == "a":
        # =====================================================================
        # VARIANT A: Classic Edo Merchant Wooden Daihachiguruma (大八車)
        # 64x32, facing right (+x), 100% 0-degree horizontal bed & shafts
        # Generous sunlit 3/4 plank bed + cargo top plane: y=5..18 (14px = 43.75% >= 20%!)
        # =====================================================================

        # 1. Crisp dark grounded contact shadow (ink[0] #0e1725)
        _draw_contact_shadow(cv, 10, 43, 29, R, rows=3)
        cv.hline(19, 33, 31, ink[0])
        cv.hline(53, 60, 30, ink[0])
        cv.set(53, 30, ink[1])
        cv.set(60, 30, ink[1])

        # 2. Far-side horizontal cedar side-rail & stake posts (y=8..11, x=4..46)
        cv.hline(4, 46, 8, cha[5])
        cv.hline(4, 46, 9, cha[3])
        for sx in (5, 13, 21, 29, 37, 45):
            cv.vline(sx, 7, 11, cha[4])
            cv.set(sx, 7, cha[6])

        # 3. Warm Cedar Plank Bed — Generous 3/4 Sunlit Floor Surface (x=4..47, y=10..18)
        for by in range(10, 19):
            plank_c = cha[6] if (by % 3 == 1) else (cha[5] if (by % 3 == 2) else cha[4])
            for bx in range(4, 48):
                c = aka[6] if ((bx + by * 5) % 9 == 0 and by % 3 != 0) else plank_c
                cv.set(bx, by, c)
        cv.vline(4, 9, 19, cha[4])
        cv.vline(47, 10, 19, cha[6])

        # 4. Cargo Cluster 1: Two Straw-Wrapped Sake Casks (Komodaru / 菰樽) on left/mid bed
        for cx0 in (7, 17):
            cx1 = cx0 + 9
            # Sunlit 3/4 circular straw-bound top lid (y=5..8)
            cv.hline(cx0 + 2, cx1 - 2, 5, yel[4])
            cv.hline(cx0 + 1, cx1 - 1, 6, yel[5])
            cv.hline(cx0 + 1, cx1 - 1, 7, cha[7])
            cv.hline(cx0 + 2, cx1 - 2, 8, yel[3])
            cv.hline(cx0 + 3, cx1 - 3, 6, cha[6])
            cv.set(cx0 + 4, 6, cha[4])

            # Barrel body wrapped in woven straw mat (komo, y=8..17)
            for ky in range(8, 18):
                x_pad = 1 if ky in (8, 17) else 0
                for kx in range(cx0 + x_pad, cx1 - x_pad + 1):
                    if kx >= cx1 - 1:
                        base = yel[2]
                    elif kx <= cx0 + 1:
                        base = yel[3]
                    else:
                        base = yel[4] if ((kx + ky) % 2 == 0) else cha[6]
                    cv.set(kx, ky, base)

            for ry in (9, 16):
                cv.hline(cx0 + 1, cx1 - 1, ry, navy[2])
                for rx in range(cx0 + 1, cx1, 2):
                    cv.set(rx, ry, yel[5])

            # Crisp white & indigo Edo sake brewery brand square on front belly
            cv.rect(cx0 + 2, 11, cx1 - 2, 14, white[6])
            cv.hline(cx0 + 2, cx1 - 2, 14, white[4])
            cv.set(cx0 + 3, 12, navy[2])
            cv.set(cx0 + 5, 12, navy[1])
            cv.set(cx0 + 4, 13, navy[2])
            cv.set(cx0 + 6, 13, red[3])

        # 5. Cargo Cluster 2: Stacked Tied Straw Rice Bales (Kome-dawara / 米俵) on right bed
        bales = [
            (28, 43, 11, 17),
            (29, 42, 5, 11),
        ]
        for bx0, bx1, by0, by1 in bales:
            for ty in range(by0, by1 + 1):
                for tx in range(bx0, bx1 + 1):
                    if (ty in (by0, by1)) and (tx in (bx0, bx1)):
                        continue
                    if ty <= by0 + 1:
                        c = yel[5] if (tx % 2 == 0) else yel[4]
                    elif ty <= by0 + 3:
                        c = cha[7] if ((tx + ty) % 2 == 0) else yel[3]
                    elif ty == by1:
                        c = soil[2]
                    else:
                        c = yel[2] if (tx % 2 == 0) else earth[3]
                    cv.set(tx, ty, c)

            step = max(3, (bx1 - bx0) // 4)
            for rx in (bx0 + 2, bx0 + 2 + step, bx0 + 2 + step * 2, bx1 - 2):
                if bx0 < rx < bx1:
                    cv.vline(rx, by0, by1, soil[2])
                    cv.set(rx, by0 + 1, cha[5])

            cv.vline(bx1 - 1, by0 + 1, by1 - 1, yel[4])
            cv.vline(bx1, by0 + 1, by1 - 1, cha[5])
            cv.set(bx1 - 1, (by0 + by1) // 2, dw[3])

        cv.vline(27, 7, 18, ora[3])
        cv.vline(36, 5, 18, yel[3])

        # 6. Near-side 100% 0-degree Horizontal Cedar Cart Frame & Under-Axle Truss (x=1..48, y=17..24)
        cv.rect(1, 19, 3, 21, cha[4])
        cv.hline(1, 3, 19, cha[6])
        cv.hline(1, 3, 21, dw[2])

        cv.hline(3, 47, 17, cha[6])
        cv.hline(3, 47, 18, cha[4])
        for bx in range(4, 47):
            if bx % 8 not in (0, 1):
                cv.set(bx, 18, cha[3])
        cv.hline(3, 48, 19, cha[6])
        cv.hline(3, 48, 20, cha[5])
        cv.hline(3, 48, 21, cha[3])
        cv.hline(4, 47, 22, dw[2])
        # Sturdy wooden axle cradle block beneath cart center (x=16..36, y=23..24)
        cv.hline(16, 36, 23, dw[3])
        cv.hline(18, 34, 24, ink[0])

        for sx in (5, 13, 21, 29, 37, 45):
            cv.vline(sx, 15, 21, cha[5])
            cv.set(sx, 15, cha[7])
            cv.set(sx, 20, steel[2])

        # 7. Front Pulling Handles (kaji-bou shafts + yoko-gi T-crossbar, x=48..61, facing +x)
        cv.hline(48, 59, 16, cha[5])
        cv.hline(48, 59, 17, cha[2])
        cv.hline(48, 60, 20, cha[6])
        cv.hline(48, 60, 21, cha[3])

        cv.vline(53, 17, 20, cha[4])
        cv.vline(54, 17, 20, cha[5])

        cv.vline(59, 14, 23, cha[5])
        cv.vline(60, 14, 23, cha[7])
        cv.vline(61, 15, 22, cha[3])
        cv.rect(59, 16, 60, 17, yel[4])
        cv.rect(59, 20, 60, 21, yel[4])
        # Wooden front rest-prop keeping cart bed 100% horizontal at rest
        cv.vline(56, 22, 29, dw[3])
        cv.vline(57, 22, 29, cha[4])
        cv.hline(55, 58, 29, dw[4])

        # 8. Large Spoked Wooden Daihachi Wheel (cx=26, cy=23, r=7 -> y=16..30)
        _draw_daihachi_wheel(cv, 26, 23, R)

    else:
        # =====================================================================
        # VARIANT B: Edo Canal Flat-Bottomed Wooden Cargo Skiff (Takasebune / 高瀬舟)
        # 64x32, facing right (+x), 100% 0-degree horizontal midships gunwales & hull strakes
        # Generous sunlit 3/4 open planked deck & cargo: y=6..19 (14px = 43.75% >= 20%!)
        # =====================================================================

        # 1. Crisp dark grounded contact shadow under flat bottom hull (ink[0] #0e1725)
        _draw_contact_shadow(cv, 4, 55, 28, R, rows=3)

        # Clean right bow stem profile table (y -> max_x) for smooth upturned Takasebune prow
        bow_max_x = {
            5: 61, 6: 61, 7: 61, 8: 60, 9: 60, 10: 59, 11: 59,
            12: 58, 13: 58, 14: 57, 15: 57, 16: 56, 17: 56,
            18: 55, 19: 55, 20: 54, 21: 54, 22: 53, 23: 52,
            24: 51, 25: 50, 26: 49, 27: 48,
        }

        # 2. Far-side Gunwale & Inner Hull Wall (100% 0-degree horizontal midships x=9..49!)
        cv.hline(2, 8, 6, cha[5])
        cv.hline(2, 8, 7, cha[3])
        cv.hline(9, 49, 7, cha[5])
        cv.hline(9, 49, 8, cha[2])
        cv.hline(50, 55, 6, cha[6])
        cv.hline(50, 55, 7, cha[3])
        cv.hline(55, 60, 5, cha[6])
        cv.hline(55, 60, 6, cha[4])

        # 3. Generous Sunlit 3/4 Open Planked Deck & Hold Floor (y=8..19)
        for dy in range(8, 19):
            for dx in range(3, 11):
                c = fw[5] if (dx % 3 != 0) else fw[3]
                if dy == 8:
                    c = cha[6]
                cv.set(dx, dy, c)
        cv.vline(2, 7, 19, dw[3])
        cv.vline(10, 8, 19, dw[3])

        for dy in range(9, 20):
            row_c = cedar[5] if (dy % 3 == 1) else (cedar[4] if (dy % 3 == 2) else cedar[3])
            for dx in range(11, 50):
                c = fw[4] if ((dx + dy * 3) % 7 == 0) else row_c
                cv.set(dx, dy, c)
        for rx in (18, 26, 34, 42, 49):
            cv.vline(rx, 9, 19, wood[3])

        # Forward sunlit bow deck (omote, x=50..bow_max_x[y]-1, y=7..18)
        for dy in range(7, 19):
            x_lim = bow_max_x[dy] - 1
            for dx in range(50, x_lim + 1):
                c = cha[6] if (dx % 3 != 0) else cha[4]
                if dy <= 8:
                    c = cha[7]
                cv.set(dx, dy, c)

        # Long bamboo punting pole (sao / 棹) resting 100% horizontally along far gunwale
        cv.hline(6, 47, 8, yel[4])
        for px in range(10, 46, 6):
            cv.set(px, 8, yel[2])

        # 4. Cargo Cluster 1: Stacked Milled Timber Planks (Zaimoku / 材木, x=12..32, y=6..16)
        cv.rect(12, 11, 31, 13, cha[6])
        cv.hline(12, 31, 12, cha[5])
        cv.hline(12, 31, 14, cha[4])
        cv.hline(12, 31, 15, cha[5])
        cv.hline(12, 31, 16, dw[3])
        cv.vline(32, 11, 15, aka[7])
        cv.set(32, 13, aka[5])

        cv.hline(13, 29, 6, yel[5])
        cv.hline(13, 29, 7, cha[7])
        cv.hline(13, 29, 8, cha[5])
        cv.hline(13, 29, 9, aka[6])
        cv.hline(13, 29, 10, cha[3])
        cv.vline(30, 6, 9, yel[5])
        cv.set(30, 8, aka[5])
        for gx in (15, 20, 25):
            cv.set(gx, 7, cha[6])
            cv.set(gx + 1, 9, aka[5])

        for sx in (16, 26):
            cv.vline(sx, 6, 16, soil[2])
            cv.set(sx, 6, yel[3])
            cv.set(sx, 11, yel[3])

        # 5. Cargo Cluster 2: Woven Bamboo Fish Baskets (x=34..48, y=8..18)
        cv.hline(35, 40, 8, yel[4])
        cv.hline(34, 41, 9, cha[5])
        cv.rect(35, 9, 40, 11, glass[2])
        cv.hline(35, 38, 9, cw[5])
        cv.hline(36, 40, 10, tile[5])
        cv.set(37, 9, tile[6])
        cv.set(39, 10, cw[4])
        cv.set(35, 10, midori[4])
        cv.hline(35, 40, 11, yel[5])
        for by in range(12, 15):
            for bx in range(35, 41):
                cv.set(bx, by, cha[5] if ((bx + by) % 2 == 0) else yel[2])

        cv.hline(42, 47, 11, yel[4])
        cv.hline(41, 48, 12, yel[5])
        cv.hline(42, 46, 12, cw[5])
        cv.hline(43, 47, 13, tile[4])
        cv.set(42, 13, midori[5])
        cv.set(45, 12, white[6])
        cv.hline(42, 47, 14, yel[4])
        for by in range(15, 19):
            for bx in range(42, 48):
                cv.set(bx, by, cha[4] if ((bx + by) % 2 == 0) else soil[3])

        # 6. Cargo Cluster 3: Coiled Hemp Mooring Rope on Sunlit Bow Deck (x=50..57, y=10..15)
        cv.hline(51, 56, 10, yel[4])
        cv.hline(50, 57, 11, yel[5])
        cv.hline(50, 57, 12, cha[6])
        cv.hline(50, 56, 13, yel[4])
        cv.hline(50, 56, 14, earth[4])
        cv.hline(51, 55, 15, soil[3])
        cv.hline(52, 55, 12, soil[2])
        cv.hline(52, 54, 13, yel[5])
        cv.set(53, 12, dw[3])
        cv.set(54, 12, dw[3])
        cv.vline(58, 7, 9, dw[4])

        # 7. Near-Side 100% 0-degree Horizontal Gunwale & Planked Flat-Bottom Hull (y=19..27)
        cv.hline(2, 8, 18, cha[6])
        cv.hline(2, 8, 19, cha[4])
        cv.hline(9, 49, 19, cha[6])
        cv.hline(9, 49, 20, cha[4])
        cv.hline(50, 54, 18, cha[6])
        cv.hline(50, 54, 19, cha[4])
        cv.hline(53, 55, 17, cha[6])

        for hy in range(20, 28):
            x_left = 2 if hy <= 23 else (3 if hy <= 25 else 5)
            x_right = bow_max_x[hy] - 1
            for hx in range(x_left, x_right + 1):
                if hy in (21, 22):
                    if hy == 21 and (hx % 6 == 0) and 8 <= hx <= 50:
                        c = kuro[1]
                    else:
                        c = cha[4] if ((hx + hy) % 5 != 0) else cha[5]
                elif hy == 23:
                    c = dw[3]
                elif hy in (24, 25):
                    if hy == 24 and (hx % 6 == 3) and 8 <= hx <= 48:
                        c = kuro[1]
                    else:
                        c = wood[3] if ((hx + hy) % 4 != 0) else cha[3]
                elif hy == 20:
                    c = cha[4]
                else:
                    c = dw[2] if hy == 26 else dw[1]
                cv.set(hx, hy, c)

        # Crisp smooth bow stem profile + traditional black-iron prow cap (miyoshi kanagu)
        for by, bx in bow_max_x.items():
            if by <= 7:
                cv.set(bx, by, kuro[3])
                cv.set(bx - 1, by, kuro[4] if by == 5 else kuro[2])
            else:
                cv.set(bx, by, dw[3] if by <= 23 else dw[1])
                if by <= 18:
                    cv.set(bx - 1, by, cha[6] if by % 2 == 0 else cha[5])

    return cv.im


def build_edo_preview_1x() -> Image.Image:
    """Compose all 4 Sengoku-Edo variants onto a 1x Edo Kaido & Canal Quay backdrop (192x96)."""
    R = _get_ramps()
    stone = R["stone"]
    flag = R["flagstone"]
    earth = R["earth"]
    soil = R["soil"]
    glass = R["glass"]
    tile = R["tile"]
    ink = R["ink"]

    w, h = 192, 96
    cv = Canvas(w, h)

    # Top stone wall apron (y=0..6)
    cv.rect(0, 0, w - 1, 5, stone[4])
    for x in range(0, w, 16):
        cv.vline(x, 0, 5, stone[2])
    cv.hline(0, w - 1, 6, stone[5])
    cv.hline(0, w - 1, 7, stone[1])

    # Top lane (y=8..47): Edo Castle-Town Kaido packed-earth highway for Daimyo Coach A & B
    for y in range(8, 48):
        base = earth[3] if (y % 4 != 0) else earth[2]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 5) % 9, w, 11):
            cv.set(x, y, earth[4] if (x + y) % 2 == 0 else soil[3])
    cv.hline(0, w - 1, 41, flag[3])
    cv.hline(0, w - 1, 42, flag[4])

    # Mid stone quay divider curb (y=48..51)
    cv.hline(0, w - 1, 48, stone[5])
    cv.hline(0, w - 1, 49, stone[3])
    cv.hline(0, w - 1, 50, stone[1])
    cv.hline(0, w - 1, 51, ink[1])

    # Bottom-left (x=0..95, y=52..91): Edo merchant stone quay for Daihachiguruma (cart-a)
    for y in range(52, 92):
        for x in range(0, 96):
            c = flag[3] if ((x // 16 + y // 8) % 2 == 0) else flag[2]
            if x % 16 == 0 or y % 8 == 0:
                c = flag[1]
            cv.set(x, y, c)

    # Vertical stone canal embankment wall at x=96..98
    cv.vline(96, 52, 91, stone[5])
    cv.vline(97, 52, 91, stone[2])
    cv.vline(98, 52, 91, ink[0])

    # Bottom-right (x=99..191, y=52..91): Calm Edo canal water for Takasebune skiff (cart-b)
    for y in range(52, 92):
        w_c = glass[2] if (y % 5 != 0) else tile[2]
        cv.hline(99, w - 1, y, w_c)
        for x in range(102 + (y * 3) % 7, w - 3, 14):
            cv.hline(x, min(w - 2, x + 3), y, glass[3] if y % 2 == 0 else glass[1])

    # Bottom border sill (y=92..95)
    cv.hline(0, w - 1, 92, stone[4])
    cv.rect(0, 93, w - 1, 95, stone[2])

    scene = cv.im
    scene.alpha_composite(draw_daimyo_coach("a"), (10, 12))
    scene.alpha_composite(draw_daimyo_coach("b"), (102, 12))
    scene.alpha_composite(draw_daihachi_cart("a"), (16, 55))
    scene.alpha_composite(draw_daihachi_cart("b"), (112, 55))

    return scene


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"blk={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256[:16]} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("se-veh-daimyo-coach-a", draw_daimyo_coach("a"), (80, 32), "truck-side"),
        ("se-veh-daimyo-coach-b", draw_daimyo_coach("b"), (80, 32), "truck-side"),
        ("se-veh-daihachi-cart-a", draw_daihachi_cart("a"), (64, 32), "car-side"),
        ("se-veh-daihachi-cart-b", draw_daihachi_cart("b"), (64, 32), "car-side"),
    ]

    print("=== 1x Canonical Sengoku-Edo Vehicle Pieces ===")
    for stem, im, expected_size, uclass in specs:
        assert im.size == expected_size, f"{stem}: expected {expected_size}, got {im.size}"
        p1x = pieces_dir / f"{stem}.png"
        p4x = out_dir / f"{stem}_4x.png"
        im.save(p1x)
        im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST).save(p4x)

        rep = verify_sprite(
            p1x,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(f"pieces/{stem}.png", rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification FAILED for {stem}: {rep.errors}")

    preview_1x = build_edo_preview_1x()
    preview_4x_path = out_dir / "preview_se_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep_prev = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_se_b1_4x.png", rep_prev))
    if not rep_prev.ok or rep_prev.palette_violations or rep_prev.alpha_violations or rep_prev.pure_black_pixels:
        raise SystemExit(f"Preview verification FAILED: {rep_prev.errors}")


if __name__ == "__main__":
    main()
