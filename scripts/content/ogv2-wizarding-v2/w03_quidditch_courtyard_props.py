#!/usr/bin/env python3
"""OGv2 Wizarding World v2 Worker WZ-W3 — Quidditch Pitch & Courtyard Props (Pure 1-Pass).

Generates 8 crisp 16px-grid 3/4 top-down `wizarding_world` pixel-art sprites
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(binary alpha 0/255, pv=0, av=0, pure_black=0, zero text/letters):
  1. wz-v2-qd-tower-crimson.png       (48x96, 3x6) — Quidditch Spectator Stand Tower (Crimson & Gold, lion crest)
  2. wz-v2-qd-tower-emerald.png       (48x96, 3x6) — Quidditch Spectator Stand Tower (Emerald & Silver, serpent crest)
  3. wz-v2-qd-tower-cobalt.png        (48x96, 3x6) — Quidditch Spectator Stand Tower (Cobalt & Bronze, eagle-wing crest)
  4. wz-v2-qd-tower-amber.png         (48x96, 3x6) — Quidditch Spectator Stand Tower (Amber & Charcoal, badger crest)
  5. wz-v2-qd-goal-hoops.png          (80x64, 5x4) — Triple Golden Quidditch Goal Hoops on stone/turf plinths
  6. wz-v2-qd-trunk-rack.png          (48x32, 3x2) — Open Quidditch Equipment Crate & 4-Broom Oak Rack
  7. wz-v2-prop-courtyard-fountain.png (64x64, 4x4) — Hogwarts Gothic Courtyard Fountain with eagle spouts
  8. wz-v2-prop-magic-streetlamp.png  (32x48, 2x3) — Ornate Double Wizard Streetlamp & Arrow Signpost (no text)
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1–4. Quidditch Spectator Stand Towers (48x96, 3x6)
# ---------------------------------------------------------------------------

HOUSE_SPECS: dict[str, dict[str, list[Color] | str]] = {
    "crimson": {
        # Crimson & Gold (lion crest)
        "pri": [rc("maple", 0), rc("red", 1), rc("red", 2), rc("red", 3), rc("red", 4), rc("red", 5)],
        "sec": [rc("yellow", 0), rc("orange", 2), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)],
        "wood": "wood",
        "seat": "cedar",
    },
    "emerald": {
        # Emerald Green & Silver (serpent crest)
        "pri": [rc("foliage", 0), rc("green", 1), rc("green", 2), rc("green", 3), rc("green", 4), rc("green", 5)],
        "sec": [rc("steel", 1), rc("coolwhite", 0), rc("coolwhite", 1), rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)],
        "wood": "darkwood",
        "seat": "stone",
    },
    "cobalt": {
        # Cobalt Blue & Bronze (eagle-wing crest)
        "pri": [rc("navy", 0), rc("navy", 1), rc("blue", 1), rc("blue", 2), rc("blue", 3), rc("blue", 4)],
        "sec": [rc("floorwood", 0), rc("floorwood", 1), rc("floorwood", 2), rc("orange", 3), rc("orange", 4), rc("rooftile", 5)],
        "wood": "wood",
        "seat": "cedar",
    },
    "amber": {
        # Warm Gold/Amber & Dark Charcoal (badger/chevron crest)
        "pri": [rc("yellow", 0), rc("orange", 2), rc("yellow", 2), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)],
        "sec": [rc("kuro", 0), rc("kuro", 1), rc("kuro", 2), rc("kuro", 3), rc("kuro", 4), rc("kuro", 5)],
        "wood": "wood",
        "seat": "floorwood",
    },
}


def _draw_house_crest(cv: Canvas, house: str, x0: int, y0: int) -> None:
    """Draw a 10x15 heraldic shield crest at (x0..x0+9, y0..y0+14) with zero text/letters."""
    pri = HOUSE_SPECS[house]["pri"]
    sec = HOUSE_SPECS[house]["sec"]
    assert isinstance(pri, list) and isinstance(sec, list)

    # Pointed heater-shield silhouette (width 10: dx=0..9, height 15: dy=0..14)
    for dy in range(15):
        if dy <= 8:
            lx, rx = 0, 9
        elif dy <= 10:
            lx, rx = 1, 8
        elif dy <= 12:
            lx, rx = 2, 7
        elif dy == 13:
            lx, rx = 3, 6
        else:
            lx, rx = 4, 5

        for dx in range(lx, rx + 1):
            is_border = dx in (lx, rx) or dy == 0 or (dy >= 9 and dx in (lx + 1, rx - 1) and dy == 14)
            if dy == 14:
                c = sec[2]
            elif is_border:
                c = sec[4] if (dx + dy < 10) else sec[2]
            else:
                # Shield field
                if house == "amber":
                    c = sec[1] if dx >= 5 else sec[2]
                else:
                    c = pri[1] if dx >= 5 else pri[2]
            cv.px(x0 + dx, y0 + dy, c)

    # Iconic pixel-art crest motif inside dx=2..7, dy=2..12 (strictly graphical, zero letters!)
    if house == "crimson":
        # Crowned Golden Lion head & mane + raised forepaws
        g_hi, g_mid, g_sh = rc("yellow", 5), rc("yellow", 4), rc("orange", 3)
        # Mane & ears
        cv.hline(x0 + 3, x0 + 6, y0 + 2, g_hi)
        cv.px(x0 + 2, y0 + 3, g_hi)
        cv.px(x0 + 7, y0 + 3, g_mid)
        cv.rect(x0 + 3, y0 + 3, x0 + 6, y0 + 7, g_mid)
        cv.rect(x0 + 2, y0 + 4, x0 + 2, y0 + 6, g_hi)
        cv.rect(x0 + 7, y0 + 4, x0 + 7, y0 + 6, g_sh)
        # Fierce brow, eyes & muzzle
        cv.px(x0 + 3, y0 + 4, rc("red", 1))
        cv.px(x0 + 6, y0 + 4, rc("red", 1))
        cv.hline(x0 + 4, x0 + 5, y0 + 5, g_hi)
        cv.hline(x0 + 4, x0 + 5, y0 + 6, rc("orange", 2))
        cv.hline(x0 + 3, x0 + 6, y0 + 7, g_sh)
        # Rampant torso & outstretched lion paws
        cv.px(x0 + 2, y0 + 8, g_hi)
        cv.hline(x0 + 4, x0 + 5, y0 + 8, g_mid)
        cv.px(x0 + 7, y0 + 9, g_sh)
        cv.hline(x0 + 4, x0 + 5, y0 + 9, g_mid)
        cv.hline(x0 + 3, x0 + 5, y0 + 10, g_sh)
        cv.px(x0 + 6, y0 + 11, g_mid)
        cv.hline(x0 + 4, x0 + 5, y0 + 12, g_hi)

    elif house == "emerald":
        # Coiled Horned Silver Serpent guarding a central emerald gem (diagonal/ringed, NOT an S-letter)
        s_hi, s_mid, s_sh = rc("coolwhite", 5), rc("coolwhite", 3), rc("steel", 2)
        # Central faceted emerald diamond
        cv.px(x0 + 4, y0 + 6, rc("green", 5))
        cv.px(x0 + 5, y0 + 6, rc("green", 4))
        cv.px(x0 + 4, y0 + 7, rc("green", 4))
        cv.px(x0 + 5, y0 + 7, rc("green", 3))
        # Viper head poised at top-left (dx=2..5, dy=2..4) with ruby forked tongue
        cv.hline(x0 + 3, x0 + 5, y0 + 2, s_hi)
        cv.hline(x0 + 2, x0 + 5, y0 + 3, s_mid)
        cv.px(x0 + 3, y0 + 3, rc("green", 5))  # gleaming eye
        cv.px(x0 + 2, y0 + 4, rc("red", 4))    # forked tongue glint
        # Coiled scaled body wrapping clockwise around right side & base up to left tail
        cv.vline(x0 + 6, y0 + 3, y0 + 5, s_hi)
        cv.vline(x0 + 7, y0 + 4, y0 + 8, s_mid)
        cv.px(x0 + 6, y0 + 8, s_sh)
        cv.hline(x0 + 3, x0 + 6, y0 + 9, s_mid)
        cv.hline(x0 + 2, x0 + 5, y0 + 10, s_hi)
        cv.px(x0 + 3, y0 + 8, s_sh)
        cv.hline(x0 + 4, x0 + 5, y0 + 11, s_sh)
        cv.px(x0 + 5, y0 + 12, s_hi)

    elif house == "cobalt":
        # Spread-Winged Bronze Eagle soaring upward
        b_hi, b_mid, b_sh = rc("rooftile", 5), rc("orange", 4), rc("floorwood", 2)
        # Raised wingtips (dx=2 and dx=7)
        cv.vline(x0 + 2, y0 + 3, y0 + 7, b_hi)
        cv.vline(x0 + 3, y0 + 4, y0 + 8, b_mid)
        cv.vline(x0 + 7, y0 + 3, y0 + 7, b_mid)
        cv.vline(x0 + 6, y0 + 4, y0 + 8, b_sh)
        # Eagle head & golden beak at center top
        cv.px(x0 + 4, y0 + 2, rc("yellow", 5))
        cv.px(x0 + 5, y0 + 3, b_hi)
        cv.hline(x0 + 4, x0 + 5, y0 + 4, b_mid)
        # Breast & fanned tail feathers
        cv.rect(x0 + 4, y0 + 5, x0 + 5, y0 + 8, b_hi)
        cv.hline(x0 + 3, x0 + 6, y0 + 9, b_mid)
        cv.px(x0 + 3, y0 + 10, b_hi)
        cv.hline(x0 + 4, x0 + 5, y0 + 10, b_sh)
        cv.px(x0 + 6, y0 + 10, b_mid)
        cv.hline(x0 + 4, x0 + 5, y0 + 11, b_hi)

    else:  # amber
        # Badger mask emblem (distinctive cream/charcoal blaze) + golden chevron below
        w_hi, w_mid = rc("white", 6), rc("cream", 5)
        k_dk, k_mid = rc("kuro", 0), rc("kuro", 3)
        # Rounded ears
        cv.px(x0 + 2, y0 + 2, w_mid)
        cv.px(x0 + 3, y0 + 2, k_dk)
        cv.px(x0 + 6, y0 + 2, k_dk)
        cv.px(x0 + 7, y0 + 2, w_mid)
        # Striped badger face (white center nose blaze, dark eye stripes, white cheeks)
        for dy in range(3, 8):
            cv.px(x0 + 2, y0 + dy, w_mid)
            cv.px(x0 + 3, y0 + dy, k_dk)
            cv.px(x0 + 4, y0 + dy, w_hi)
            cv.px(x0 + 5, y0 + dy, w_hi if dy < 7 else k_dk)
            cv.px(x0 + 6, y0 + dy, k_dk)
            cv.px(x0 + 7, y0 + dy, sec[4])
        # Snout tip
        cv.hline(x0 + 4, x0 + 5, y0 + 7, k_mid)
        # Golden heraldic chevron & diamond grain below
        cv.px(x0 + 4, y0 + 9, rc("yellow", 5))
        cv.px(x0 + 5, y0 + 9, rc("yellow", 4))
        cv.px(x0 + 3, y0 + 10, rc("yellow", 5))
        cv.px(x0 + 6, y0 + 10, rc("yellow", 3))
        cv.hline(x0 + 4, x0 + 5, y0 + 11, rc("orange", 4))


def _make_quidditch_tower(house: str) -> Canvas:
    """Build a 48x96 3/4 hexagonal Quidditch Spectator Stand Tower for `house`."""
    cv = Canvas(48, 96)
    spec = HOUSE_SPECS[house]
    pri = spec["pri"]
    sec = spec["sec"]
    w_name = str(spec["wood"])
    s_name = str(spec["seat"])
    assert isinstance(pri, list) and isinstance(sec, list)

    # 1. Bottom-right contact shadow + pitch turf tufts
    cv.hline(9, 44, 93, rc("ink", 0))
    cv.hline(11, 45, 94, rc("kuro", 1))
    for y in range(88, 94):
        cv.px(42, y, rc("ink", 0))
        cv.px(43, y, rc("kuro", 1))
        if y >= 90:
            cv.px(44, y, rc("kuro", 1))

    # 2. Hexagonal dressed-stone foundation plinth (x=6..41, y=86..92)
    # Left angled stone facet (x=6..14)
    for x in range(6, 15):
        step = (x - 6) // 4
        yt = 86 + step
        yb = 90 + step
        cv.px(x, yt, rc("stone", 5))
        for y in range(yt + 1, yb):
            c = rc("stone", 3 if (x + y) % 4 != 0 else 4)
            if y == yt + 2 or x in (6, 10):
                c = rc("stone", 1)
            cv.px(x, y, c)
        cv.px(x, yb, rc("stone", 0))

    # Center stone facet (x=15..32, y=88..92)
    cv.hline(15, 32, 88, rc("stone", 5))
    for y in range(89, 92):
        for x in range(15, 33):
            mortar = (y == 90) or ((x + (y % 2) * 3) % 6 == 0)
            cv.px(x, y, rc("stone", 1 if mortar else (4 if x < 24 else 3)))
    cv.hline(15, 32, 92, rc("stone", 0))

    # Right angled stone facet (x=33..41)
    for x in range(33, 42):
        step = (41 - x) // 4
        yt = 86 + step
        yb = 90 + step
        cv.px(x, yt, rc("stone", 3))
        for y in range(yt + 1, yb):
            mortar = (y == yt + 2) or (x == 37)
            cv.px(x, y, rc("stone", 0 if mortar else 2))
        cv.px(x, yb, rc("stone", 0))

    # Turf grass blades nestled at plinth corners
    for gx, gy, gi in [
        (5, 89, 2), (6, 90, 4), (7, 91, 3), (12, 92, 4), (13, 92, 2),
        (34, 92, 2), (40, 91, 3), (41, 90, 2), (42, 90, 1),
    ]:
        cv.px(gx, gy, rc("lawn", gi))

    # 3. Lower Open Timber Bracing Skirt (y=76..88)
    # Recessed dark structural interior behind cross-braces
    for x in range(8, 40):
        step = 2 if 15 <= x <= 32 else (1 if 11 <= x <= 36 else 0)
        cv.vline(x, 76 + step, 86 + step, rc("darkwood", 0 if x > 24 else 1))
    # Back-wall central support post glimpsed inside skirt
    cv.vline(23, 79, 87, rc(w_name, 1))
    cv.vline(24, 79, 87, rc(w_name, 0))

    # Diagonal timber X-braces across left, center, and right bays
    # Left bay (x=9..13, y=77..86)
    cv.line(9, 77, 13, 86, rc(w_name, 4))
    cv.line(13, 78, 9, 86, rc(w_name, 3))
    # Center bay (x=16..31, y=79..87) — twin X-braces with central post
    cv.vline(23, 79, 87, rc(w_name, 3))
    cv.vline(24, 79, 87, rc(w_name, 2))
    cv.line(16, 79, 22, 87, rc(w_name, 4))
    cv.line(22, 79, 16, 87, rc(w_name, 3))
    cv.line(25, 79, 31, 87, rc(w_name, 3))
    cv.line(31, 79, 25, 87, rc(w_name, 2))
    # Right bay (x=34..38, y=77..86)
    cv.line(34, 78, 38, 86, rc(w_name, 2))
    cv.line(38, 77, 34, 86, rc(w_name, 1))

    # 4. Main Hexagonal Draped Textile Wrap (y=50..77)
    # Left angled facet (x=9..13) — sunlit vertical house stripes
    for x in range(9, 14):
        dy_off = (x - 9) // 2
        yt = 50 + dy_off
        yb = 75 + dy_off
        is_pri = ((x - 9) // 2) % 2 == 0
        ramp = pri if is_pri else sec
        for y in range(yt, yb + 1):
            fold = 1 if (y % 7 == 0) else 0
            c = ramp[max(1, 4 - fold)]
            if y == yb:
                c = sec[4]  # bottom hem cord
            cv.px(x, y, c)
        # Tassel scallop every other column
        if x % 2 == 1:
            cv.px(x, yb + 1, pri[3] if is_pri else sec[4])

    # Right angled facet (x=34..38) — shadowed vertical house stripes
    for x in range(34, 39):
        dy_off = (38 - x) // 2
        yt = 50 + dy_off
        yb = 75 + dy_off
        is_pri = ((x - 34) // 2) % 2 == 0
        ramp = pri if is_pri else sec
        for y in range(yt, yb + 1):
            fold = 1 if (y % 7 == 0) else 0
            c = ramp[max(0, 2 - fold)]
            if y == yb:
                c = sec[2]
            cv.px(x, y, c)
        if x % 2 == 0:
            cv.px(x, yb + 1, pri[1] if is_pri else sec[2])

    # Center front facet (x=16..31, y=53..77) — striped flank borders + central heraldic banner
    for y in range(53, 77):
        for x in range(16, 32):
            if x in (16, 17, 30, 31):
                c = sec[4 if x < 24 else 2]
            elif x in (18, 29):
                c = pri[4 if x < 24 else 2]
            else:
                # Central rich woven field behind shield
                weave = 1 if ((x + y) % 5 == 0) else 0
                base_idx = 3 if x < 24 else 2
                c = pri[max(1, base_idx - weave)]
            if y == 53:
                c = pri[1]  # shadow under parapet rail
            elif y == 76:
                c = sec[4 if x < 24 else 3]  # gold/silver/bronze bottom trim bar
            cv.px(x, y, c)

    # Scalloped fringe along center textile hem (y=77..78)
    for x in range(16, 32):
        if (x % 3) != 0:
            cv.px(x, 77, pri[3 if x < 24 else 2])
        else:
            cv.px(x, 77, sec[4 if x < 24 else 3])
            cv.px(x, 78, sec[5 if x < 24 else 3])

    # Draw the custom house heraldic shield crest (x=19..28, y=57..71, 10x15)
    _draw_house_crest(cv, house, 19, 57)

    # Horizontal structural timber girt beam below wrap (with 3/4 step)
    cv.hline(8, 14, 76, rc(w_name, 4))
    cv.hline(15, 32, 78, rc(w_name, 3))
    cv.hline(33, 39, 76, rc(w_name, 2))

    # 5. Open Timber Viewing Box & 3/4 Tiered Spectator Benches (y=32..53)
    # Deep canopy interior backdrop (x=8..39, y=32..49)
    cv.rect(8, 32, 39, 49, rc("darkwood", 0))
    cv.rect(9, 34, 38, 37, rc("ink", 0))
    # Rear hexagonal frame posts dimly visible in shadow
    cv.vline(19, 34, 44, rc(w_name, 1))
    cv.vline(28, 34, 44, rc(w_name, 1))

    # 3 stepped 3/4 spectator benches (clearly showing flat sunlit top seat planes!)
    # Tier 3 (back/highest): y=37..39
    cv.hline(11, 36, 37, rc(s_name, 3))
    cv.hline(11, 36, 38, rc(s_name, 2))
    cv.hline(11, 36, 39, rc(w_name, 1))
    # Tier 2 (middle): y=41..43
    cv.hline(10, 37, 41, rc(s_name, 4))
    cv.hline(10, 37, 42, rc(s_name, 3))
    cv.hline(10, 37, 43, rc(w_name, 1))
    # Tier 1 (front/lowest, brightest top plane): y=45..47
    cv.hline(9, 38, 45, rc(s_name, 5))
    cv.hline(9, 38, 46, rc(s_name, 4))
    cv.hline(9, 38, 47, rc(w_name, 2))

    # Hexagonal viewing-box front parapet & handrail (3/4 top edge + panelled front)
    # Left facet parapet (x=8..13, y=46..50)
    for x in range(8, 14):
        dy = (x - 8) // 3
        cv.px(x, 46 + dy, rc("cedar", 6))      # sunlit 3/4 top handrail
        cv.px(x, 47 + dy, rc(w_name, 4))
        cv.px(x, 48 + dy, pri[4] if x % 2 == 0 else sec[4])
        cv.px(x, 49 + dy, rc(w_name, 2))
    # Center facet parapet (x=16..31, y=48..52)
    cv.hline(16, 31, 48, rc("cedar", 5))       # wide 3/4 top handrail
    cv.hline(16, 31, 49, rc(w_name, 4))
    for x in range(16, 32):
        # Draped mini bunting & balusters along front rail
        c_bunt = sec[4] if ((x - 16) // 2) % 2 == 0 else pri[3]
        cv.px(x, 50, c_bunt)
        cv.px(x, 51, pri[2] if ((x - 16) % 4 in (1, 2)) else sec[3])
    cv.hline(16, 31, 52, rc(w_name, 2))
    # Right facet parapet (x=34..39, y=46..50)
    for x in range(34, 40):
        dy = (39 - x) // 3
        cv.px(x, 46 + dy, rc("cedar", 3))
        cv.px(x, 47 + dy, rc(w_name, 2))
        cv.px(x, 48 + dy, pri[2] if x % 2 == 0 else sec[2])
        cv.px(x, 49 + dy, rc(w_name, 1))

    # 6. Four Tall Hexagonal Timber Corner Columns (drawn over benches/wrap edges for crisp 3D depth)
    # Far-left column (x=7..8, y=28..87)
    cv.vline(7, 28, 87, rc(w_name, 0))
    cv.vline(8, 28, 87, rc(w_name, 4))
    # Front-left column (x=14..15, y=31..89) — catches direct top-left sun
    cv.vline(14, 31, 89, rc(w_name, 5))
    cv.vline(15, 31, 89, rc(w_name, 3))
    # Front-right column (x=32..33, y=31..89)
    cv.vline(32, 31, 89, rc(w_name, 3))
    cv.vline(33, 31, 89, rc(w_name, 1))
    # Far-right column (x=39..40, y=28..87)
    cv.vline(39, 28, 87, rc(w_name, 2))
    cv.vline(40, 28, 87, rc(w_name, 0))

    # Decorative brass column brackets at parapet & girt joints
    for cx_b, cy_b in [(14, 49), (32, 49), (14, 77), (32, 77)]:
        cv.hline(cx_b, cx_b + 1, cy_b, rc("yellow", 4 if cx_b < 24 else 3))

    # Curved timber arch brackets under canopy eaves inside viewing box
    for dx_a in range(1, 4):
        cv.px(8 + dx_a, 33 + (3 - dx_a), rc(w_name, 3))
        cv.px(15 + dx_a, 35 + (3 - dx_a), rc(w_name, 4))
        cv.px(32 - dx_a, 35 + (3 - dx_a), rc(w_name, 2))
        cv.px(39 - dx_a, 33 + (3 - dx_a), rc(w_name, 1))

    # 7. 3/4 Conical Striped Canopy Roof (apex at (23.5, 10), elliptical front eave y=27..32)
    cx_cone = 23.5
    y_apex = 10
    y_eave_side = 27.0
    rx_eave = 20.5
    ry_eave_front = 5.0

    # Precompute front eave curve y_bottom(x) for x=3..44
    eave_y: dict[int, int] = {}
    for x in range(3, 45):
        nx = (x - cx_cone) / rx_eave
        if abs(nx) <= 1.0:
            yb = int(round(y_eave_side + ry_eave_front * math.sqrt(max(0.0, 1.0 - nx * nx))))
            eave_y[x] = yb

    # Render cone body row-by-row
    for y in range(y_apex, 33):
        t = min(1.0, max(0.0, (y - y_apex) / (y_eave_side - y_apex)))
        half_w = 1.2 + t * (rx_eave - 1.2)
        xl = int(math.ceil(cx_cone - half_w))
        xr = int(math.floor(cx_cone + half_w))
        for x in range(xl, xr + 1):
            if x in eave_y and y > eave_y[x]:
                continue
            u = (x - cx_cone) / max(1.0, half_w)  # [-1..1] across cone width
            # 7 radial wedges across visible cone front
            wedge = min(6, max(0, int((u + 1.0) * 3.5)))
            ramp = pri if (wedge % 2 == 0) else sec

            # Material-colored soft outer slope contour
            if x == xl:
                c = ramp[1]
            elif x == xr:
                c = ramp[0]
            else:
                # Top-left 3D conical shading + subtle canvas rib texture
                if u < -0.42:
                    shade = 5
                elif u < -0.05:
                    shade = 4
                elif u < 0.32:
                    shade = 3
                elif u < 0.68:
                    shade = 2
                else:
                    shade = 1
                if (y - y_apex) % 5 == 0 and shade > 1:
                    shade -= 1
                c = ramp[shade]
            cv.px(x, y, c)

    # Scalloped valance fringe & metallic tassels along the curved 3/4 eave
    for x, yb in eave_y.items():
        u = (x - cx_cone) / rx_eave
        wedge = min(6, max(0, int((u + 1.0) * 3.5)))
        ramp = pri if (wedge % 2 == 0) else sec
        lit = 4 if u < -0.1 else (3 if u < 0.35 else 2)
        # Gold/silver trim cord right along eave seam
        cv.px(x, yb, sec[min(5, lit + 1)] if x not in (3, 44) else sec[1])
        # Hanging 2-3px scalloped tabs
        tab_len = 2 if (x % 3 != 1) else 3
        for dy in range(1, tab_len + 1):
            if dy == 3:
                cv.px(x, yb + dy, sec[min(5, lit + 1)])  # bright tassel bead
            else:
                cv.px(x, yb + dy, ramp[max(0, lit - (1 if dy == 2 else 0))])
        # Crisp 1px shadow cast beneath valance onto box/columns
        if 7 <= x <= 40:
            cv.px(x, yb + tab_len + 1, rc("ink", 0))

    # 8. Brass Spire Finial & Streaming House Pennant Flag (y=1..10, zero text!)
    # Spire mast & golden orb finial
    cv.vline(23, 2, 10, rc("yellow", 4))
    cv.vline(24, 2, 10, rc("orange", 2))
    cv.hline(23, 24, 1, rc("yellow", 5))
    cv.hline(22, 25, 9, rc("yellow", 3))
    cv.hline(23, 24, 10, rc("yellow", 5))

    # Swallowtail pennant streaming right (x=25..38, y=2..7) with wave ripple
    for dx in range(0, 14):
        x = 25 + dx
        wave = 1 if 4 <= dx <= 9 else 0
        if dx < 5:
            yt, yb = 2 + wave, 6 + wave
        elif dx < 10:
            yt, yb = 3 + (wave // 2), 6 + (wave // 2)
        else:
            yt, yb = 3, 5
        for y in range(yt, yb + 1):
            # Swallowtail notch at tip (dx >= 11, middle row transparent)
            if dx >= 12 and y == 4:
                continue
            if y in (yt, yb):
                c = sec[4 if dx < 8 else 3]
            else:
                c = pri[4 if dx < 7 else 3]
            cv.px(x, y, c)

    return cv


def make_wz_v2_qd_tower_crimson() -> Canvas:
    return _make_quidditch_tower("crimson")


def make_wz_v2_qd_tower_emerald() -> Canvas:
    return _make_quidditch_tower("emerald")


def make_wz_v2_qd_tower_cobalt() -> Canvas:
    return _make_quidditch_tower("cobalt")


def make_wz_v2_qd_tower_amber() -> Canvas:
    return _make_quidditch_tower("amber")


# ---------------------------------------------------------------------------
# 5. Triple Golden Quidditch Goal Hoops (80x64, 5x4)
# ---------------------------------------------------------------------------


def _draw_goal_plinth(cv: Canvas, cx: int, cy_top: int, rx: int, ry: int, has_chalk: bool = False) -> None:
    """Draw a 3/4 octagonal carved stone & pitch-turf plinth centered at (cx, cy_top)."""
    wall_h = 4
    # Contact shadow bottom-right
    for y in range(cy_top + 1, cy_top + ry + wall_h + 3):
        for x in range(cx - rx + 2, cx + rx + 4):
            dx = (x - (cx + 2)) / (rx + 1.5)
            dy = (y - (cy_top + wall_h + 1)) / (ry + 1.0)
            oct_d = max(abs(dx), abs(dy), (abs(dx) + abs(dy)) * 0.73)
            if oct_d <= 1.0:
                cv.px(x, y, rc("ink", 0) if oct_d < 0.86 else rc("kuro", 1))

    # Front vertical 3-facet stone wall
    for x in range(cx - rx, cx + rx + 1):
        nx = (x - cx) / rx
        # Bottom edge of octagonal top plane at column x
        oct_y = cy_top + int(round(ry * min(1.0, (1.0 / 0.73) - abs(nx))))
        for dy in range(1, wall_h + 1):
            y = oct_y + dy
            if dy == wall_h:
                c = rc("stone", 0)
            else:
                mortar = (dy == 2) or ((x - cx) % 5 == 0)
                if nx < -0.35:
                    c = rc("stone", 2 if mortar else 4)
                elif nx <= 0.35:
                    c = rc("stone", 1 if mortar else 3)
                else:
                    c = rc("stone", 0 if mortar else 2)
            cv.px(x, y, c)

    # 3/4 Octagonal Top Plane (dressed stone rim + manicured pitch turf + brass pole collar)
    for y in range(cy_top - ry, cy_top + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            dy = (y - cy_top) / ry
            oct_d = max(abs(dx), abs(dy), (abs(dx) + abs(dy)) * 0.73)
            if oct_d > 1.0:
                continue
            if oct_d > 0.90:
                c = rc("stone", 1 if (dx + dy) < 0 else 0)
            elif oct_d > 0.70:
                # Dressed limestone coping bevel
                c = rc("stone", 5 if (dx + dy) < -0.2 else (4 if dx < 0.3 else 3))
            else:
                # Inner emerald pitch turf cushion
                h_val = _hash2(x, y, 71)
                idx = 4 if (dx + dy) < -0.15 else (3 if dx < 0.25 else 2)
                if h_val < 55:
                    idx = min(5, idx + 1)
                elif h_val > 210:
                    idx = max(1, idx - 1)
                c = rc("lawn", idx)
                # White chalk goal-crease line across central turf
                if has_chalk and abs(y - (cy_top + 1)) <= 0 and abs(x - cx) <= rx - 4:
                    c = rc("cream", 5)
            cv.px(x, y, c)

    # Cast diagonal pole shadow across turf & right stone rim
    for s in range(1, 8):
        sx, sy = cx + 1 + s, cy_top + (s // 2)
        cur = cv.get(sx, sy)
        if cur != TRANSPARENT:
            cv.px(sx, sy, rc("lawn", 0) if s < 5 else rc("stone", 1))

    # Tiered 3/4 Brass Socket Collar around pole base
    cv.ellipse(cx, cy_top + 1, 3.6, 2.1, rc("orange", 2))
    cv.ellipse(cx, cy_top, 3.4, 1.9, rc("yellow", 3))
    cv.hline(cx - 2, cx, cy_top - 1, rc("yellow", 5))
    cv.hline(cx - 2, cx + 2, cy_top + 1, rc("orange", 3))


def _draw_brass_pole_and_hoop(
    cv: Canvas,
    cx: int,
    y_base: int,
    cy_hoop: int,
    rx_out: float,
    ry_out: float,
    rx_in: float,
    ry_in: float,
) -> None:
    """Draw a polished 3px brass goal shaft, collar rings, scroll bracket, and 3/4 vertical ring hoop."""
    y_neck = int(round(cy_hoop + ry_out)) + 1

    # Vertical polished brass pole (3px wide: specular left, mid gold center, dark bronze right)
    for y in range(y_neck, y_base + 1):
        cv.px(cx - 1, y, rc("yellow", 5) if y % 6 != 0 else rc("cream", 6))
        cv.px(cx, y, rc("yellow", 3))
        cv.px(cx + 1, y, rc("orange", 1))

    # Two decorative 3/4 brass collar rings along shaft
    span = y_base - y_neck
    for ry_c in (y_neck + span // 3, y_neck + (2 * span) // 3):
        cv.hline(cx - 2, cx + 2, ry_c, rc("yellow", 4))
        cv.px(cx - 2, ry_c, rc("yellow", 5))
        cv.px(cx + 2, ry_c, rc("orange", 2))
        cv.hline(cx - 2, cx + 2, ry_c + 1, rc("orange", 2))
        cv.px(cx - 1, ry_c + 1, rc("yellow", 3))

    # Ornate curved Y-scroll bracket cradling the bottom of the golden hoop
    cv.hline(cx - 3, cx + 3, y_neck, rc("yellow", 4))
    cv.hline(cx - 2, cx + 2, y_neck + 1, rc("orange", 3))
    cv.px(cx - 4, y_neck - 1, rc("yellow", 5))
    cv.px(cx - 3, y_neck - 1, rc("yellow", 4))
    cv.px(cx + 3, y_neck - 1, rc("orange", 3))
    cv.px(cx + 4, y_neck - 1, rc("orange", 2))
    cv.px(cx - 4, y_neck - 2, rc("yellow", 4))
    cv.px(cx + 4, y_neck - 2, rc("orange", 1))

    # 3/4 Foreshortened Vertical Golden Ring Hoop:
    # Step 1: 3D side-thickness bevel shifted (+1, +1) in burnished bronze (preserving transparent hole!)
    def _in_ring(px_x: float, px_y: float) -> bool:
        d_out = ((px_x - cx) / rx_out) ** 2 + ((px_y - cy_hoop) / ry_out) ** 2
        d_in = ((px_x - cx) / rx_in) ** 2 + ((px_y - cy_hoop) / ry_in) ** 2
        return d_out <= 1.0 and d_in >= 1.0

    for y in range(int(cy_hoop - ry_out - 2), int(cy_hoop + ry_out + 3)):
        for x in range(int(cx - rx_out - 2), int(cx + rx_out + 4)):
            # Check shifted bevel first
            if _in_ring(x - 1, y - 0.5):
                # Do not block the clean front inner sky hole too aggressively, keep crisp 1px 3D rim!
                d_in_front = ((x - cx) / (rx_in - 0.8)) ** 2 + ((y - cy_hoop) / (ry_in - 0.6)) ** 2
                if d_in_front >= 1.0:
                    cv.px(x, y, rc("yellow", 0) if x > cx else rc("orange", 2))

    # Step 2: Gleaming front golden ring face
    for y in range(int(cy_hoop - ry_out - 1), int(cy_hoop + ry_out + 2)):
        for x in range(int(cx - rx_out - 1), int(cx + rx_out + 2)):
            if not _in_ring(x, y):
                continue
            nx = (x - cx) / rx_out
            ny = (y - cy_hoop) / ry_out
            d_out = nx * nx + ny * ny
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_hoop) / ry_in) ** 2

            # Soft brass outer/inner rim contour vs specular metallic core
            if d_out > 0.86 and (nx + ny) > 0.25:
                c = rc("yellow", 1)
            elif d_in < 1.24 and (nx + ny) < -0.1:
                c = rc("orange", 2)
            else:
                light = -0.65 * nx - 0.75 * ny  # [-1..1] top-left illumination
                if light > 0.48:
                    c = rc("cream", 6) if light > 0.78 else rc("yellow", 5)
                elif light > 0.05:
                    c = rc("yellow", 4)
                elif light > -0.35:
                    c = rc("yellow", 3)
                else:
                    c = rc("orange", 3) if light > -0.65 else rc("orange", 2)
            cv.px(x, y, c)


def make_wz_v2_qd_goal_hoops() -> Canvas:
    """Build 80x64 Triple Golden Quidditch Goal Hoops on octagonal stone/turf plinths."""
    cv = Canvas(80, 64)

    # Small manicured pitch-turf sod links between the three plinths (grounding goal crease)
    for tx, ty, r_x, r_y in [(28, 54, 5, 2), (52, 54, 5, 2)]:
        for y in range(ty - r_y, ty + r_y + 1):
            for x in range(tx - r_x, tx + r_x + 1):
                if ((x - tx) / r_x) ** 2 + ((y - ty) / r_y) ** 2 <= 1.0:
                    cv.px(x, y, rc("lawn", 3 if y <= ty else 1))
        cv.hline(tx - 3, tx + 3, ty, rc("cream", 4))  # chalk goal-line link

    # Draw 3 staggered octagonal stone/turf plinths (center slightly further back & grander)
    _draw_goal_plinth(cv, cx=40, cy_top=51, rx=11, ry=5, has_chalk=True)
    _draw_goal_plinth(cv, cx=16, cy_top=53, rx=10, ry=5, has_chalk=True)
    _draw_goal_plinth(cv, cx=64, cy_top=54, rx=10, ry=5, has_chalk=True)

    # Turf grass tufts accenting plinth fronts
    for gx, gy in [(7, 57), (8, 58), (24, 58), (30, 56), (49, 56), (55, 59), (72, 59)]:
        cv.px(gx, gy, rc("lawn", 4))
        cv.px(gx + 1, gy, rc("lawn", 2))

    # Draw 3 staggered polished brass poles & 3/4 foreshortened golden hoops
    # Center tallest hoop (apex y=1)
    _draw_brass_pole_and_hoop(cv, cx=40, y_base=51, cy_hoop=10, rx_out=7.6, ry_out=8.6, rx_in=4.5, ry_in=5.5)
    # Left flanking hoop (medium-tall, apex y=5)
    _draw_brass_pole_and_hoop(cv, cx=16, y_base=53, cy_hoop=14, rx_out=7.1, ry_out=8.4, rx_in=4.2, ry_in=5.3)
    # Right flanking hoop (staggered slightly lower, apex y=8)
    _draw_brass_pole_and_hoop(cv, cx=64, y_base=54, cy_hoop=17, rx_out=7.1, ry_out=8.4, rx_in=4.2, ry_in=5.3)

    return cv


# ---------------------------------------------------------------------------
# 6. Quidditch Pitch Equipment Set — Open Trunk & 4-Broom Rack (48x32, 3x2)
# ---------------------------------------------------------------------------


def make_wz_v2_qd_trunk_rack() -> Canvas:
    """Build 48x32 Quidditch Equipment Crate (Quaffle, Bludgers, Snitch) + 4-Broom Oak Rack."""
    cv = Canvas(48, 32)

    # --- Contact Shadows (Bottom-Right Daylight) ---
    # Trunk shadow
    cv.hline(3, 27, 28, rc("ink", 0))
    cv.hline(4, 28, 29, rc("kuro", 1))
    cv.vline(27, 22, 28, rc("ink", 0))
    # Broom rack shadow
    cv.hline(30, 46, 28, rc("ink", 0))
    cv.hline(31, 47, 29, rc("kuro", 1))
    cv.vline(46, 24, 28, rc("kuro", 1))

    # =========================================================================
    # LEFT: Open Brass-Strapped Leather Quidditch Crate (x=2..26, y=3..28)
    # =========================================================================
    # 1. Open Raised Hinged Lid (tilted back in 3/4 at x=3..25, y=3..11)
    cv.rect(4, 3, 24, 4, rc("cha", 4))
    cv.hline(4, 24, 3, rc("wood", 0))
    cv.vline(3, 4, 11, rc("wood", 0))
    cv.vline(25, 4, 11, rc("wood", 0))
    # Lid interior velvet lining (burgundy/crimson padded cloth)
    for y in range(5, 11):
        for x in range(4, 25):
            if x in (4, 24):
                c = rc("cha", 3 if x == 4 else 2)
            else:
                c = rc("maple", 2 if (x + y) % 3 != 0 else 1)
            cv.px(x, y, c)
    # Brass corner brackets & vertical lid straps on raised lid
    for bx in (4, 5, 23, 24):
        cv.px(bx, 4, rc("yellow", 4))
        cv.px(bx, 5, rc("yellow", 3))
    for sx in (8, 9, 19, 20):
        cv.px(sx, 3, rc("yellow", 3))
        cv.px(sx, 4, rc("yellow", 5 if sx in (8, 19) else 3))
        cv.vline(sx, 5, 10, rc("orange", 2 if sx in (9, 20) else 3))
    # Brass folding stay-hinges at left/right inner corners
    cv.line(5, 8, 6, 11, rc("yellow", 4))
    cv.line(23, 8, 22, 11, rc("yellow", 3))

    # 2. Open Crate 3/4 Top Plane & Recessed Ball Compartments (x=2..26, y=11..21)
    cv.rect(2, 11, 26, 21, rc("darkwood", 0))
    # Outer leather & oak rim bevel
    cv.hline(3, 25, 11, rc("cha", 4))
    cv.hline(3, 25, 20, rc("cha", 5))
    cv.vline(2, 12, 20, rc("wood", 0))
    cv.vline(3, 12, 20, rc("cha", 4))
    cv.vline(25, 12, 20, rc("cha", 2))
    cv.vline(26, 12, 20, rc("wood", 0))
    # Brass corner plates on crate rim
    for cx_b, cy_b in [(2, 11), (25, 11), (2, 20), (25, 20)]:
        cv.rect(cx_b, cy_b, cx_b + 1, cy_b + 1, rc("yellow", 4 if cx_b < 14 else 3))
    cv.px(2, 11, rc("yellow", 5))
    cv.px(2, 20, rc("yellow", 5))

    # Wooden compartment dividers inside crate (x=4..24, y=12..19)
    cv.vline(9, 12, 19, rc("wood", 2))   # divides left Bludger | center Quaffle/Snitch
    cv.vline(19, 12, 19, rc("wood", 2))  # divides center | right Bludger
    cv.hline(10, 18, 15, rc("wood", 2))  # upper Snitch velvet pocket | lower Quaffle cradle

    # --- Ball 1: Left Dark-Iron Bludger (x=5..8, y=14..18) + restraining strap ---
    cv.disc(6.5, 16.0, 2.2, rc("kuro", 2))
    cv.disc(6.2, 15.6, 1.5, rc("steel", 3))
    cv.px(6, 15, rc("steel", 5))  # metallic glint
    cv.px(8, 17, rc("kuro", 0))
    # Curved leather & brass restraining chain across left Bludger
    cv.line(4, 14, 8, 18, rc("cha", 3))
    cv.px(6, 16, rc("yellow", 4))  # brass buckle

    # --- Ball 2: Right Dark-Iron Bludger (x=20..23, y=14..18) + restraining strap ---
    cv.disc(21.5, 16.0, 2.2, rc("kuro", 1))
    cv.disc(21.2, 15.6, 1.5, rc("steel", 3))
    cv.px(21, 15, rc("steel", 5))
    cv.px(23, 17, rc("kuro", 0))
    cv.line(20, 18, 24, 14, rc("cha", 2))
    cv.px(22, 16, rc("yellow", 3))

    # --- Ball 3: Gleaming Golden Snitch in upper velvet niche (x=11..17, y=12..14) ---
    # Delicate silver-white outstretched wings (strictly feathered wing shape)
    cv.hline(11, 13, 12, rc("white", 6))
    cv.hline(12, 13, 13, rc("coolwhite", 4))
    cv.hline(15, 17, 12, rc("white", 5))
    cv.hline(15, 16, 13, rc("coolwhite", 3))
    # Tiny gleaming gold Snitch orb at (14, 13)
    cv.px(14, 12, rc("cream", 6))
    cv.px(14, 13, rc("yellow", 5))
    cv.px(13, 13, rc("yellow", 4))
    cv.px(15, 13, rc("orange", 3))

    # --- Ball 4: Crimson Leather Quaffle in front-center cradle (x=11..17, y=16..19) ---
    cv.ellipse(14.0, 17.5, 3.2, 2.3, rc("red", 2))
    cv.ellipse(13.6, 17.2, 2.3, 1.6, rc("red", 4))
    cv.px(13, 16, rc("red", 5))     # bright leather specular
    cv.px(12, 17, rc("red", 5))
    cv.px(15, 17, rc("maple", 1))   # curved Quaffle grip seam
    cv.px(14, 18, rc("maple", 1))
    cv.px(16, 18, rc("red", 1))

    # 3. Crate Front Vertical Face (x=2..26, y=21..27)
    for y in range(21, 28):
        for x in range(2, 27):
            if x in (2, 26) or y == 27:
                c = rc("wood", 0)
            elif y == 21:
                c = rc("wood", 1)  # shadow lip below top rim
            else:
                c = rc("cha", 3 if x < 16 else 2)
                if y == 24:
                    c = rc("cha", 2 if x < 16 else 1)  # middle molding groove
            cv.px(x, y, c)

    # Heavy vertical brass straps & rivets on crate front
    for sx in (7, 8, 20, 21):
        lit = sx in (7, 20)
        for y in range(20, 27):
            cv.px(sx, y, rc("yellow", 4 if lit else 2))
        cv.px(sx, 20, rc("yellow", 5 if lit else 3))
        cv.px(sx, 26, rc("orange", 2))

    # Central ornate brass clasp & lockplate (x=13..15, y=21..25)
    cv.rect(13, 21, 15, 25, rc("yellow", 4))
    cv.vline(15, 21, 25, rc("orange", 2))
    cv.px(13, 21, rc("yellow", 5))
    cv.px(14, 23, rc("wood", 0))  # keyhole
    cv.px(14, 24, rc("wood", 0))

    # =========================================================================
    # RIGHT: Standing Oak Rack Holding 4 Sleek Racing Broomsticks (x=29..45, y=1..28)
    # =========================================================================
    # 1. Back layer of oak rack (upper slotted bar back edge & base trough interior)
    cv.hline(30, 44, 12, rc("cedar", 4))
    cv.hline(30, 44, 13, rc("wood", 2))
    # Lower 3/4 oak base trough (x=29..45, y=22..25)
    cv.rect(29, 22, 45, 25, rc("darkwood", 1))
    cv.hline(29, 45, 22, rc("cedar", 4))
    # Side oak trestle Uprights (x=30..31 and x=43..44, y=12..27)
    cv.vline(30, 12, 27, rc("wood", 0))
    cv.vline(31, 12, 27, rc("cedar", 4))
    cv.vline(43, 12, 27, rc("wood", 2))
    cv.vline(44, 12, 27, rc("wood", 0))

    # 2. Four Sleek Racing Broomsticks sitting in slots x=33, 36, 39, 42
    broom_specs = [
        # (slot_x, y_top, shaft_ramp, tail_ramp, accent)
        (33, 3, "maple", "wood", rc("yellow", 4)),       # Polished crimson-mahogany racer
        (36, 1, "darkwood", "straw", rc("coolwhite", 5)), # Championship ebony-ash broom
        (39, 2, "floorwood", "cedar", rc("yellow", 5)),   # Golden-oak speedster
        (42, 4, "cha", "rooftile", rc("orange", 4)),      # Burnished chestnut broom
    ]
    for bx, yt, s_ramp, t_ramp, acc in broom_specs:
        # Curved racing broom handle (subtle S-curve at top tip)
        cv.px(bx - 1, yt, rc(s_ramp, 5))
        cv.px(bx, yt + 1, rc(s_ramp, 5))
        for y in range(yt + 2, 17):
            dx = -1 if y < yt + 4 else 0
            cv.px(bx + dx, y, rc(s_ramp, 4 if y < 11 else 3))
            if y in (yt + 3, 15):
                cv.px(bx + dx, y, acc)  # metallic ferrule / tail band
            # Subtle dark shaft shadow edge on lower half
            if 9 <= y <= 15:
                cv.px(bx + 1, y, rc(s_ramp, 1))

        # Bound flared twig tail (y=16..24, 3px wide)
        cv.hline(bx - 1, bx + 1, 16, acc)  # upper brass/silver binding wire
        for y in range(17, 25):
            cv.px(bx - 1, y, rc(t_ramp, 4 if y < 22 else 3))
            cv.px(bx, y, rc(t_ramp, 3 if y < 23 else 2))
            cv.px(bx + 1, y, rc(t_ramp, 1))
        cv.hline(bx - 1, bx + 1, 19, acc)  # second binding wire

    # 3. Foreground Oak Rack Rails occluding broom shafts/tails for authentic 3/4 depth!
    # Upper notched front lip (y=13..14) — wooden pegs between the 4 broom slots
    for px_x in (31, 32, 34, 35, 37, 38, 40, 41, 43):
        if px_x not in (33, 36, 39, 42):
            cv.px(px_x, 13, rc("cedar", 5))
            cv.px(px_x, 14, rc("wood", 3))

    # Lower oak trough front apron & carved trestle feet (x=29..45, y=24..27)
    cv.hline(29, 45, 24, rc("cedar", 5))
    for y in range(25, 28):
        for x in range(29, 46):
            if x in (29, 45) or y == 27:
                # Arched cutout under center of apron (x=34..40, y=27) for trestle silhouette
                if y == 27 and 34 <= x <= 40:
                    cv.px(x, y, rc("ink", 0))
                else:
                    cv.px(x, y, rc("wood", 0))
            else:
                cv.px(x, y, rc("wood", 4 if x < 37 else 3))
    # Brass corner rivets on oak rack
    for rx_b in (31, 43):
        cv.px(rx_b, 13, rc("yellow", 4))
        cv.px(rx_b, 25, rc("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 7. Hogwarts Gothic Courtyard Fountain (64x64, 4x4)
# ---------------------------------------------------------------------------


def _oct_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    dx = abs(x - cx) / rx
    dy = abs(y - cy) / ry
    return max(dx, dy, (dx + dy) * 0.72)


def make_wz_v2_prop_courtyard_fountain() -> Canvas:
    """Build 64x64 Gothic Courtyard Fountain: octagonal basin, turquoise ripples, spire & eagle spouts."""
    cv = Canvas(64, 64)
    cx = 31.5
    cy_top = 35.5
    rx_basin = 25.5
    ry_basin = 13.0
    wall_h = 11

    # 1. Bottom-right octagonal contact shadow + paved step plinth (y=24..62)
    for y in range(26, 63):
        for x in range(5, 62):
            d_sh = _oct_dist(x, y, cx + 2.5, cy_top + wall_h + 1.5, rx_basin + 2.5, ry_basin + 1.5)
            if d_sh <= 1.0:
                cv.px(x, y, rc("ink", 0) if d_sh < 0.90 else rc("kuro", 1))

    # Stepped octagonal courtyard plinth rim around fountain foot
    for y in range(25, 61):
        for x in range(3, 61):
            d_step = _oct_dist(x, y, cx, cy_top + wall_h - 0.5, rx_basin + 2.0, ry_basin + 1.5)
            if d_step <= 1.0:
                if d_step > 0.92:
                    c = rc("stone", 0)
                elif y < cy_top + wall_h - 1:
                    c = rc("stone", 4 if x < cx else 2)
                else:
                    mortar = ((x + y) % 6 == 0)
                    c = rc("stone", 1 if mortar else (4 if x < cx - 4 else (3 if x < cx + 8 else 2)))
                cv.px(x, y, c)

    # 2. Front Vertical Carved Gothic Limestone Basin Wall
    # Compute bottom boundary y_rim(x) of the 3/4 octagonal top plane for each x
    rim_bottom: dict[int, int] = {}
    for x in range(int(cx - rx_basin - 1), int(cx + rx_basin + 2)):
        ys = [y for y in range(18, 52) if _oct_dist(x, y, cx, cy_top, rx_basin, ry_basin) <= 1.0]
        if ys:
            rim_bottom[x] = max(ys)

    for x, yb_top in rim_bottom.items():
        nx = (x - cx) / rx_basin
        for dy in range(1, wall_h + 1):
            y = yb_top + dy
            # Facet lighting: left angled (-1..-0.38), center front (-0.38..0.38), right angled (0.38..1)
            if abs(nx) > 0.94 or dy == wall_h:
                c = rc("stone", 0)
            elif dy == 1:
                c = rc("stone", 2 if nx < 0.2 else 1)  # cornice overhang shadow
            elif dy == wall_h - 1:
                # Damp mossy stone plinth molding at base
                c = rc("moss", 2 if nx < 0 else 1) if _hash2(x, y, 19) < 95 else rc("stone", 2 if nx < 0 else 1)
            else:
                # Carved Gothic blind-arcade pointed lancet recesses!
                in_arch = False
                arch_rim = False
                if abs(nx) <= 0.36:
                    # 4 Gothic lancet arches across front facet (x=20..43)
                    rel = (x - 20) % 6
                    if 20 <= x <= 43 and 3 <= dy <= 8:
                        if dy == 3 and rel in (2, 3):
                            in_arch = True
                        elif dy >= 4 and rel in (1, 2, 3, 4):
                            in_arch = True
                        elif rel in (0, 5) or dy == 3:
                            arch_rim = True
                elif -0.86 <= nx < -0.42:
                    rel = (x - 9) % 5
                    if 3 <= dy <= 8 and rel in (1, 2, 3) and not (dy == 3 and rel != 2):
                        in_arch = True
                elif 0.42 < nx <= 0.86:
                    rel = (x - 45) % 5
                    if 3 <= dy <= 8 and rel in (1, 2, 3) and not (dy == 3 and rel != 2):
                        in_arch = True

                if nx < -0.38:
                    c = rc("stone", 2) if in_arch else (rc("concrete", 5) if arch_rim else rc("concrete", 4))
                elif nx <= 0.38:
                    c = rc("stone", 1) if in_arch else (rc("concrete", 4) if arch_rim else rc("stone", 3))
                else:
                    c = rc("stone", 0) if in_arch else rc("stone", 2)
            cv.px(x, y, c)

    # 3. 3/4 Octagonal Basin Coping Rim & Shimmering Turquoise Water Surface
    rx_water = 21.2
    ry_water = 10.2
    for y in range(int(cy_top - ry_basin - 1), int(cy_top + ry_basin + 2)):
        for x in range(int(cx - rx_basin - 1), int(cx + rx_basin + 2)):
            d_out = _oct_dist(x, y, cx, cy_top, rx_basin, ry_basin)
            if d_out > 1.0:
                continue
            d_wat = _oct_dist(x, y, cx, cy_top + 0.5, rx_water, ry_water)

            if d_wat > 1.0:
                # Broad carved limestone coping top plane
                nx = (x - cx) / rx_basin
                ny = (y - cy_top) / ry_basin
                if d_out > 0.93:
                    c = rc("stone", 1 if (nx + ny) < 0 else 0)
                elif d_wat < 1.09:
                    c = rc("stone", 2 if ny > 0 else 1)  # inner coping edge
                else:
                    light = -0.6 * nx - 0.7 * ny
                    joint = ((x + y * 2) % 9 == 0)
                    if joint:
                        c = rc("stone", 3 if light > 0 else 2)
                    elif light > 0.35:
                        c = rc("concrete", 6)
                    elif light > -0.15:
                        c = rc("concrete", 5)
                    elif light > -0.55:
                        c = rc("stone", 5)
                    else:
                        c = rc("stone", 4)
                cv.px(x, y, c)
            else:
                # Inside octagonal water basin: show 2px sunken north/west inner stone wall first!
                d_wat_shifted = _oct_dist(x, y - 2.2, cx, cy_top + 0.5, rx_water, ry_water)
                if d_wat_shifted > 1.0 and y < cy_top + 2:
                    cv.px(x, y, rc("stone", 2 if x < cx else 1))
                else:
                    # Shimmering turquoise water gradient + concentric ripple rings
                    r_ped = math.hypot((x - cx) / 1.0, (y - (cy_top + 1.0)) * 1.85)
                    h_val = _hash2(x, y, 43)
                    if y < cy_top - 5:
                        c = rc("teal", 2) if h_val < 150 else rc("glass", 2)
                    elif (x - cx) + (y - cy_top) < -4:
                        c = rc("teal", 4) if h_val < 170 else rc("glass", 4)
                    else:
                        c = rc("teal", 3) if h_val < 175 else rc("glass", 3)

                    # Concentric central ripple ovals
                    if 10.5 <= r_ped <= 11.4 or 15.6 <= r_ped <= 16.4:
                        if (x + y) % 2 == 0:
                            c = rc("teal", 5) if r_ped > 13 else rc("glass", 6)
                    cv.px(x, y, c)

    # Carved octagonal corner pier bosses on the 8 vertices of the limestone rim
    for bx, by in [
        (13, 25), (49, 25), (6, 31), (56, 31),
        (6, 39), (56, 39), (14, 46), (48, 46),
    ]:
        cv.rect(bx, by, bx + 1, by + 1, rc("concrete", 6 if bx < 32 else 4))
        cv.px(bx + 1, by + 1, rc("stone", 3))

    # Splash foam rings at left (16, 35), right (47, 35), and front (31.5, 42)
    for sx, sy, sr_x, sr_y in [(16.0, 35.5, 3.4, 1.8), (47.0, 35.5, 3.4, 1.8), (31.5, 41.5, 3.6, 1.9)]:
        for y in range(int(sy - 2), int(sy + 3)):
            for x in range(int(sx - 4), int(sx + 5)):
                dd = ((x - sx) / sr_x) ** 2 + ((y - sy) / sr_y) ** 2
                if 0.45 <= dd <= 1.15:
                    cv.px(x, y, rc("white", 6) if (x + y) % 2 == 0 else rc("glass", 6))

    # 4. Central Tiered Gothic Spire Pedestal & Gargoyle/Eagle Spouts (x=18..45, y=2..39)
    # Submerged stone pedestal foot + churning white foam collar at water surface (y=34..39)
    cv.ellipse(cx, 36.5, 8.2, 4.0, rc("teal", 5))
    cv.ellipse(cx, 36.2, 7.2, 3.3, rc("white", 6))
    cv.ellipse(cx, 35.5, 5.8, 2.6, rc("stone", 3))

    # Lower octagonal Gothic shaft (x=25..38, y=22..35)
    for y in range(22, 36):
        for x in range(25, 39):
            if x == 25 or x == 38:
                c = rc("stone", 1 if x == 25 else 0)
            elif x <= 28:
                c = rc("concrete", 5 if y > 23 else 4)  # sunlit left facet
            elif x <= 34:
                # Center Gothic shaft with pointed lancet niche (x=30..32, y=25..32)
                if 30 <= x <= 32 and 25 <= y <= 32 and not (y == 25 and x != 31):
                    c = rc("stone", 0 if x == 32 else 1)
                else:
                    c = rc("concrete", 4) if y == 23 else rc("stone", 4)
            else:
                c = rc("stone", 2)  # shadowed right facet
            cv.px(x, y, c)
    # Molded base collar on shaft
    cv.hline(24, 39, 34, rc("concrete", 5))
    cv.hline(24, 39, 35, rc("stone", 2))

    # Left & Right Sculpted Stone Eagle/Gargoyle Spouts (y=24..28) + Parabolic Water Streams!
    # Left Eagle Spout (x=19..25, y=24..28)
    cv.hline(21, 24, 24, rc("concrete", 6))  # swept stone wing top
    cv.hline(19, 24, 25, rc("concrete", 5))  # eagle head & beak
    cv.px(19, 26, rc("stone", 4))            # hooked beak tip
    cv.hline(20, 24, 26, rc("stone", 3))
    cv.hline(22, 24, 27, rc("stone", 1))
    # Parabolic turquoise & white water stream arching from (18, 26) to (16, 35)
    for wy, wx in [(26, 18), (27, 17), (28, 17), (29, 16), (30, 16), (31, 16), (32, 16), (33, 16), (34, 16)]:
        cv.px(wx, wy, rc("white", 6) if wy % 2 == 0 else rc("glass", 5))
        cv.px(wx + 1, wy, rc("teal", 4))

    # Right Eagle Spout (x=38..44, y=24..28)
    cv.hline(39, 42, 24, rc("concrete", 5))
    cv.hline(39, 44, 25, rc("stone", 4))
    cv.px(44, 26, rc("stone", 3))
    cv.hline(39, 43, 26, rc("stone", 2))
    cv.hline(39, 41, 27, rc("stone", 0))
    # Parabolic water stream arching from (45, 26) to (47, 35)
    for wy, wx in [(26, 45), (27, 46), (28, 46), (29, 47), (30, 47), (31, 47), (32, 47), (33, 47), (34, 47)]:
        cv.px(wx, wy, rc("white", 6) if wy % 2 == 1 else rc("glass", 5))
        cv.px(wx - 1, wy, rc("teal", 3))

    # Front Sculpted Eagle Spout (x=30..33, y=28..31) + Sparkling Forward Stream (y=31..41)
    cv.rect(30, 28, 33, 30, rc("concrete", 5))
    cv.px(30, 28, rc("concrete", 6))
    cv.px(33, 30, rc("stone", 2))
    for wy in range(31, 41):
        cv.px(31, wy, rc("white", 6) if wy % 2 == 0 else rc("glass", 6))
        cv.px(32, wy, rc("teal", 4) if wy % 2 == 0 else rc("glass", 4))

    # Upper Tiered Spillway Dish (x=23..40, y=16..22)
    cv.ellipse(cx, 19.5, 8.2, 3.0, rc("stone", 2))
    cv.ellipse(cx, 18.5, 8.2, 2.8, rc("concrete", 5))
    cv.ellipse(cx, 18.2, 6.2, 1.8, rc("teal", 4))
    cv.hline(27, 34, 18, rc("glass", 6))
    # Sparkling overflow droplets around upper dish rim
    for dx_w in (25, 28, 35, 38):
        cv.px(dx_w, 21, rc("glass", 6))
        cv.px(dx_w, 22, rc("teal", 4))

    # Slender Crocketed Gothic Spire Pinnacle (x=27..36 tapering to finial at y=2..17)
    for y in range(4, 18):
        t = (y - 4) / 13.0
        hw = int(round(0.8 + t * 3.5))
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        for x in range(xl, xr + 1):
            if x == xl:
                c = rc("concrete", 6) if y % 3 == 1 else rc("concrete", 5)
            elif x == xr:
                c = rc("stone", 1)
            elif x < cx:
                c = rc("concrete", 5)
            else:
                c = rc("stone", 3)
            cv.px(x, y, c)
        # Projecting Gothic stone crocket buds every 3 rows
        if y in (7, 10, 13, 16):
            cv.px(xl - 1, y, rc("concrete", 6))
            cv.px(xr + 1, y, rc("stone", 2))

    # Weathered bronze/gold Gothic spire finial at apex (y=2..4)
    cv.hline(31, 32, 4, rc("orange", 3))
    cv.px(31, 3, rc("yellow", 5))
    cv.px(32, 3, rc("yellow", 3))
    cv.hline(30, 33, 3, rc("yellow", 4))
    cv.px(31, 2, rc("cream", 6))
    cv.px(32, 2, rc("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. Ornate Double Wizard Streetlamp & Wooden Signpost (32x48, 2x3, ZERO text)
# ---------------------------------------------------------------------------


def make_wz_v2_prop_magic_streetlamp() -> Canvas:
    """Build 32x48 Ornate Wrought-Iron Double Wizard Streetlamp & Wooden Signpost on snowy stone base."""
    cv = Canvas(32, 48)

    # 1. Bottom-Right Contact Shadow (y=44..46)
    cv.hline(9, 26, 45, rc("ink", 0))
    cv.hline(11, 27, 46, rc("kuro", 1))
    for y in range(41, 46):
        cv.px(24, y, rc("ink", 0))
        cv.px(25, y, rc("kuro", 1))

    # 2. Snow-Flecked Carved Stone Plinth Base (x=8..23, y=36..44)
    # 3/4 octagonal top plane (y=36..39)
    cv.hline(10, 21, 36, rc("stone", 5))
    cv.hline(9, 22, 37, rc("concrete", 5))
    cv.hline(8, 23, 38, rc("stone", 4))
    cv.hline(8, 23, 39, rc("stone", 5))
    # Vertical carved stone front face (y=40..44)
    for y in range(40, 45):
        for x in range(8, 24):
            if x in (8, 23) or y == 44:
                c = rc("stone", 0)
            elif x <= 10:
                c = rc("stone", 4)
            elif x >= 21:
                c = rc("stone", 1)
            elif 11 <= x <= 20 and 41 <= y <= 43:
                # Recessed carved panel
                c = rc("stone", 2 if x < 16 else 1)
            else:
                c = rc("stone", 3)
            cv.px(x, y, c)

    # Soft winter snow flecks nestled on top-left stone bevel & base corner
    for sx, sy, si in [
        (10, 36, 6), (11, 36, 6), (12, 36, 5), (9, 37, 6), (10, 37, 6), (11, 37, 5),
        (8, 38, 6), (9, 38, 5), (19, 37, 5), (20, 37, 6),
        (7, 44, 5), (8, 43, 6), (9, 44, 6), (10, 44, 5),
    ]:
        cv.px(sx, sy, rc("white", si) if si == 6 else rc("coolwhite", 5))

    # Cast-iron fluted base boot (x=13..18, y=33..38)
    cv.rect(13, 35, 18, 38, rc("kuro", 2))
    cv.vline(13, 35, 38, rc("steel", 3))
    cv.vline(14, 34, 38, rc("kuro", 4))
    cv.vline(17, 34, 38, rc("kuro", 1))
    cv.vline(18, 35, 38, rc("kuro", 0))
    cv.hline(14, 17, 33, rc("steel", 4))

    # 3. Central Wrought-Iron Post & Gothic Spear Finial (x=15..16, y=2..34)
    for y in range(5, 34):
        cv.px(15, y, rc("steel", 3) if y % 5 != 0 else rc("steel", 4))
        cv.px(16, y, rc("kuro", 0))
    # Decorative iron torus rings along shaft
    for ry_c in (8, 20, 31):
        cv.hline(14, 17, ry_c, rc("kuro", 3))
        cv.px(14, ry_c, rc("steel", 4))
        cv.px(17, ry_c, rc("kuro", 0))
    # Gothic wrought-iron spear finial (y=1..5) + snow dot
    cv.hline(15, 16, 1, rc("steel", 4))
    cv.hline(15, 16, 2, rc("kuro", 3))
    cv.hline(14, 17, 3, rc("kuro", 2))
    cv.px(14, 3, rc("white", 6))  # snow fleck on finial shoulder
    cv.hline(15, 16, 4, rc("kuro", 1))

    # 4. Ornate Double Wrought-Iron Scroll Crossbar & Hanging Warm Amber Lanterns (y=6..20)
    # Left scroll arm (x=6..14, y=6..11)
    for x, y in [(14, 8), (13, 7), (12, 6), (11, 6), (10, 6), (9, 7), (8, 7), (7, 8), (6, 9)]:
        cv.px(x, y, rc("steel", 3) if y <= 7 else rc("kuro", 2))
        cv.px(x, y + 1, rc("kuro", 0))
    # Delicate wrought-iron S-volute curl under left arm
    for x, y in [(14, 11), (13, 11), (12, 10), (11, 9), (12, 12), (13, 12)]:
        cv.px(x, y, rc("kuro", 2 if x < 13 else 1))

    # Right scroll arm (x=17..25, y=6..11)
    for x, y in [(17, 8), (18, 7), (19, 6), (20, 6), (21, 6), (22, 7), (23, 7), (24, 8), (25, 9)]:
        cv.px(x, y, rc("steel", 2) if y <= 7 else rc("kuro", 2))
        cv.px(x, y + 1, rc("kuro", 0))
    # S-volute curl under right arm
    for x, y in [(17, 11), (18, 11), (19, 10), (20, 9), (18, 12), (19, 12)]:
        cv.px(x, y, rc("kuro", 1))

    # Left (cx=6) & Right (cx=25) Hexagonal Hanging Wizard Lanterns
    for lx in (6, 25):
        # Suspension chain ring
        cv.px(lx, 10, rc("yellow", 3))
        # Pitched iron lantern roof cap (y=11..13) + snow dusting on top-left slope
        cv.hline(lx - 1, lx + 1, 11, rc("kuro", 3))
        cv.hline(lx - 2, lx + 2, 12, rc("kuro", 2))
        cv.hline(lx - 3, lx + 3, 13, rc("kuro", 0))
        cv.px(lx - 1, 11, rc("white", 6))
        cv.px(lx - 2, 12, rc("white", 6))
        cv.px(lx - 1, 12, rc("coolwhite", 5))

        # Glowing warm amber glass panes (y=14..17, x=lx-2..lx+2)
        for y in range(14, 18):
            cv.px(lx - 2, y, rc("kuro", 1))  # left iron frame
            cv.px(lx + 2, y, rc("kuro", 0))  # right iron frame
            cv.px(lx - 1, y, rc("yellow", 4) if y in (15, 16) else rc("orange", 4))
            cv.px(lx, y, rc("cream", 6) if y == 15 else rc("yellow", 5))  # bright flame core!
            cv.px(lx + 1, y, rc("yellow", 3) if y == 15 else rc("orange", 3))

        # Lantern base pan & drop finial (y=18..19)
        cv.hline(lx - 2, lx + 2, 18, rc("kuro", 1))
        cv.px(lx - 1, 18, rc("orange", 3))  # warm reflected rim glint
        cv.px(lx, 19, rc("kuro", 0))

    # 5. Wooden Directional Signpost — Pointing Arrows, STRICTLY ZERO TEXT! (y=21..31)
    # Upper Left-Pointing Cedar Arrow Plank (x=2..17, y=22..26)
    for y in range(22, 27):
        if y in (22, 26):
            xl = 4
        elif y in (23, 25):
            xl = 3
        else:
            xl = 2  # sharp arrow tip at (2, 24)
        for x in range(xl, 18):
            if y == 22:
                c = rc("cedar", 6 if x < 12 else 5)  # 3/4 sunlit top edge
            elif y == 26 or x == xl or x == 17:
                c = rc("wood", 0)
            elif y == 23:
                c = rc("cedar", 4)
            elif y == 24:
                c = rc("cedar", 3)
            else:
                c = rc("cedar", 2)  # continuous smooth plank shadow bevel (NO letters!)
            cv.px(x, y, c)
    # Snow dusting along upper plank top edge
    cv.hline(6, 10, 22, rc("white", 6))
    cv.px(11, 22, rc("coolwhite", 5))
    # Iron mounting clasp & brass rivets at post (x=15..16)
    cv.vline(15, 22, 26, rc("kuro", 2))
    cv.vline(16, 22, 26, rc("kuro", 0))
    cv.px(15, 23, rc("yellow", 4))
    cv.px(15, 25, rc("yellow", 4))

    # Lower Right-Pointing Oak Arrow Plank (x=14..29, y=27..31)
    for y in range(27, 32):
        if y in (27, 31):
            xr = 27
        elif y in (28, 30):
            xr = 28
        else:
            xr = 29  # sharp arrow tip at (29, 29)
        for x in range(14, xr + 1):
            if y == 27:
                c = rc("floorwood", 5 if x < 23 else 4)  # 3/4 top edge
            elif y == 31 or x == 14 or x == xr:
                c = rc("wood", 0)
            elif y == 28:
                c = rc("floorwood", 3)
            elif y == 29:
                c = rc("floorwood", 3 if x < 22 else 2)
            else:
                c = rc("floorwood", 1)  # continuous smooth plank shadow bevel (NO letters!)
            cv.px(x, y, c)
    # Snow dusting along lower plank top edge
    cv.hline(19, 22, 27, rc("white", 6))
    cv.px(23, 27, rc("coolwhite", 5))
    # Iron mounting clasp & brass rivets at post (x=15..16)
    cv.vline(15, 27, 31, rc("kuro", 2))
    cv.vline(16, 27, 31, rc("kuro", 0))
    cv.px(15, 28, rc("yellow", 4))
    cv.px(15, 30, rc("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint: Stage in tempfile.TemporaryDirectory, Verify All 8, Copy on PASS
# ---------------------------------------------------------------------------

SPRITES = [
    ("wz-v2-qd-tower-crimson.png", (48, 96), make_wz_v2_qd_tower_crimson),
    ("wz-v2-qd-tower-emerald.png", (48, 96), make_wz_v2_qd_tower_emerald),
    ("wz-v2-qd-tower-cobalt.png", (48, 96), make_wz_v2_qd_tower_cobalt),
    ("wz-v2-qd-tower-amber.png", (48, 96), make_wz_v2_qd_tower_amber),
    ("wz-v2-qd-goal-hoops.png", (80, 64), make_wz_v2_qd_goal_hoops),
    ("wz-v2-qd-trunk-rack.png", (48, 32), make_wz_v2_qd_trunk_rack),
    ("wz-v2-prop-courtyard-fountain.png", (64, 64), make_wz_v2_prop_courtyard_fountain),
    ("wz-v2-prop-magic-streetlamp.png", (32, 48), make_wz_v2_prop_magic_streetlamp),
]


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    staged_reports: list[tuple[str, Path, SpriteReport]] = []
    all_ok = True

    with tempfile.TemporaryDirectory(prefix="ogv2-wz-w3-") as tmp:
        tmp_dir = Path(tmp)
        for filename, expected_size, builder in SPRITES:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
            staged_path = tmp_dir / filename
            cv.save(staged_path)

            rep = verify_sprite(staged_path, allowed_rgb, forbid_pure_black=True)
            sky_ok = rep.opaque_pixels < (rep.width * rep.height)
            ok = rep.ok and sky_ok
            status = "PASS" if ok else f"FAIL(errors={rep.errors}, sky_ok={sky_ok})"
            print(
                f"{status} | {filename:34s} | {rep.width:3d}x{rep.height:<3d} | "
                f"opaque={rep.opaque_pixels:4d}/{rep.width * rep.height:<4d} | "
                f"colors={rep.unique_colors:2d} | "
                f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
                f"sha256={rep.pixel_sha256}"
            )
            if not ok:
                all_ok = False
            staged_reports.append((filename, staged_path, rep))

        if not all_ok:
            print("ABORT: Not all sprites passed verification; nothing copied to OUT_DIR.", file=sys.stderr)
            return 1

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for filename, staged_path, _ in staged_reports:
            shutil.copy2(staged_path, OUT_DIR / filename)

    print(f"SUCCESS: Copied all {len(SPRITES)} verified sprites to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
