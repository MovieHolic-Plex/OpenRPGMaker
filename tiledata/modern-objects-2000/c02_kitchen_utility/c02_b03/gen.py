#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for c02_b03 (가스레인지·인덕션·오븐·후드 10종).

Strict 3/4 orthographic pixel art locked 100% to fable-city.json, binary alpha (0/255), 0px #000000.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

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

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def satin_steel(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Smooth satin brushed-stainless shading with top-left warm luster (no harsh diagonal stripes)."""
        st = R["steel"]
        w = max(1, x1 - x0)
        h = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - x0) / w
                ny = (y - y0) / h
                v = nx * 0.6 + ny * 0.4
                if v < 0.24:
                    col = st[5]
                elif v < 0.72:
                    col = st[4]
                else:
                    col = st[3]
                # Subtle horizontal satin brush micro-sheen
                if (y - y0) % 4 == 1 and 0.15 < nx < 0.55 and col == st[4]:
                    col = st[5]
                self.set(x, y, col)

    def wood_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp_name: str = "darkwood",
        base_idx: int = 3,
        horiz: bool = True,
    ) -> None:
        rm = R[ramp_name]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g = (x + y * 3) if horiz else (y + x * 3)
                if g % 9 == 1:
                    idx = min(len(rm) - 1, base_idx + 1)
                elif g % 7 == 4:
                    idx = max(1, base_idx - 1)
                else:
                    idx = base_idx
                self.set(x, y, rm[idx])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c02-stove-gas-4b (32x32, Class A) — 4구 가스레인지 오븐
# ---------------------------------------------------------------------------
def gen_stove_gas_4b() -> Path:
    c = Canvas(32, 32)
    st, ku, rd, or_, yl, gl = R["steel"], R["kuro"], R["red"], R["orange"], R["yellow"], R["glass"]

    # Grounded bottom-right shadow
    c.hline(3, 30, 31, R["asphalt"][0])
    c.vline(30, 6, 31, R["asphalt"][0])

    # Main vertical rectangular body (x=2..29, y=3..30) — strict straight vertical sides
    c.outline_rect(2, 3, 29, 30, st[0])

    # Slim 2px stainless rear splashback lip (y=3..4)
    c.hline(3, 28, 3, st[5])
    c.hline(3, 28, 4, st[3])

    # Deep 8px 3/4 horizontal stainless cooktop deck (y=5..12)
    c.rect(3, 5, 28, 12, st[4])
    c.hline(3, 28, 5, st[2])  # rear recess shadow under splashback
    c.rect(4, 6, 27, 11, st[3])  # recessed burner well
    c.hline(4, 15, 6, st[4])

    # Cast-iron grates: left half (x=4..14, y=6..11) and right half (x=17..27, y=6..11)
    c.outline_rect(4, 6, 14, 11, ku[1])
    c.outline_rect(17, 6, 27, 11, ku[1])
    c.vline(15, 6, 11, st[5])
    c.vline(16, 6, 11, st[4])

    # Back-right burner & grate cross (centered at x=22, y=7)
    c.hline(18, 26, 7, ku[2])
    c.vline(22, 6, 8, ku[2])
    c.rect(21, 7, 23, 7, ku[0])
    c.set(22, 7, st[3])

    # Front-right active gas burner with crisp blue flame ring (centered at x=22, y=10)
    c.hline(18, 26, 10, ku[2])
    c.vline(22, 9, 11, ku[2])
    c.rect(21, 9, 23, 10, ku[0])
    for fx, fy in ((20, 10), (24, 10), (21, 11), (23, 11), (21, 9), (23, 9)):
        c.set(fx, fy, gl[5])
    c.set(22, 10, ku[1])

    # Crisp 1px bright stainless front lip (y=13) + 1px overhang shadow (y=14)
    c.hline(3, 28, 13, st[6])
    c.set(28, 13, st[5])
    c.hline(3, 28, 14, st[1])

    # Clean satin control fascia panel (y=15..18)
    c.hline(3, 28, 15, st[4])
    c.rect(3, 16, 28, 17, st[3])
    c.hline(3, 28, 18, st[1])
    # Central digital clock / oven readout (x=13..18, y=15..17)
    c.rect(13, 15, 18, 17, ku[0])
    c.set(14, 16, or_[4])
    c.set(15, 16, yl[4])
    c.set(17, 16, or_[4])
    # 4 crisp rotary control knobs (x=5..6, 9..10, 21..22, 25..26)
    for kx in (5, 9, 21, 25):
        c.rect(kx, 15, kx + 1, 16, st[6])
        c.set(kx + 1, 16, st[2])
        c.hline(kx, kx + 1, 17, ku[0])

    # Windowed oven door (y=19..28)
    c.satin_steel(3, 19, 28, 28)
    c.vline(3, 19, 28, st[5])
    c.vline(28, 19, 28, st[2])
    # Oven bar handle (x=5..26, y=20)
    c.hline(6, 25, 20, st[6])
    c.set(5, 20, st[2])
    c.set(26, 20, st[2])
    c.hline(6, 25, 21, st[2])
    # Recessed dark glass oven window (x=6..25, y=22..27) with warm roasting glow & wire rack
    c.outline_rect(6, 22, 25, 27, ku[0])
    c.rect(7, 23, 24, 26, ku[1])
    c.rect(9, 23, 22, 25, R["brick"][1])
    c.rect(11, 24, 20, 25, or_[1])
    c.hline(7, 24, 25, st[3])  # wire rack
    c.rect(12, 23, 19, 24, or_[3])  # golden roast inside
    c.hline(13, 17, 23, yl[4])
    c.set(8, 23, st[4])
    c.set(9, 23, st[5])
    c.set(7, 24, st[4])

    # Bottom storage drawer / toe-kick (y=29)
    c.hline(3, 28, 29, ku[1])
    c.hline(5, 26, 29, ku[2])

    # Rounded enameled crimson soup pot sitting on left burner (x=4..14, y=2..10)
    # Loop handles on sides (x=4, x=14 at y=5..6)
    c.set(4, 5, ku[2])
    c.set(4, 6, ku[0])
    c.set(14, 5, ku[2])
    c.set(14, 6, ku[0])
    # Cylindrical pot body with rounded bottom curve
    c.rect(5, 4, 13, 9, rd[2])
    c.vline(5, 4, 9, rd[0])
    c.vline(13, 4, 9, rd[0])
    c.set(5, 9, ku[1])
    c.set(13, 9, ku[1])
    c.hline(6, 12, 9, rd[1])
    c.hline(6, 12, 10, rd[0])
    c.vline(6, 5, 8, rd[3])
    c.vline(7, 5, 8, rd[4])  # glossy enamel left highlight
    c.vline(12, 5, 8, rd[1])
    # Rounded 3/4 elliptical pot opening & stainless rim (y=2..5)
    c.hline(7, 11, 2, st[4])
    c.set(6, 2, st[3])
    c.set(12, 2, st[3])
    c.set(5, 3, st[4])
    c.set(13, 3, st[2])
    c.set(5, 4, st[5])
    c.set(13, 4, st[2])
    c.hline(6, 12, 5, st[5])
    c.hline(7, 11, 5, st[6])
    # Bubbling golden soup/stew inside ellipse (x=6..12, y=3..4)
    c.rect(6, 3, 12, 4, or_[3])
    c.set(7, 3, yl[5])
    c.set(9, 4, yl[5])
    c.set(11, 3, yl[4])
    c.set(8, 4, R["foliage"][5])
    c.set(10, 3, rd[3])
    # Subtle steam puffs above pot
    c.set(8, 1, R["white"][5])
    c.set(11, 1, R["white"][4])

    return c.save("mo2k-c02-stove-gas-4b")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-stove-induction-3b (32x32, Class A) — 3구 화이트 인덕션 조리대
# ---------------------------------------------------------------------------
def gen_stove_induction_3b() -> Path:
    c = Canvas(32, 32)
    wh, cw, ku, st, rd, or_, yl = R["white"], R["coolwhite"], R["kuro"], R["steel"], R["red"], R["orange"], R["yellow"]

    # Grounded floor shadow
    c.hline(2, 30, 31, R["asphalt"][0])
    c.vline(30, 6, 31, R["asphalt"][0])

    # Straight vertical white counter cabinet (x=1..29, y=5..30)
    c.outline_rect(1, 5, 29, 30, cw[0])

    # Deep 8px horizontal white quartz countertop (y=5..12)
    c.rect(2, 5, 28, 12, wh[5])
    c.hline(2, 28, 5, cw[3])
    c.hline(2, 20, 6, wh[6])
    c.set(2, 8, cw[4])
    c.set(27, 9, cw[3])
    c.set(28, 10, cw[4])
    # Crisp 1px bright quartz front edge (y=13) + 1px under-counter shadow (y=14)
    c.hline(2, 28, 13, wh[6])
    c.hline(2, 28, 14, cw[1])

    # Flush black-glass 3-zone induction slab (x=4..26, y=6..11)
    c.rect(4, 6, 26, 11, ku[0])
    c.rect(5, 6, 25, 11, ku[1])
    # Subtle diagonal glass sheen on right half
    for dx in range(4):
        c.set(17 + dx, 6 + dx, ku[2])
        c.set(18 + dx, 6 + dx, ku[3])

    # Right-back small induction zone ring (x=20..24, y=6..8)
    c.hline(21, 23, 6, ku[4])
    c.set(20, 7, ku[4])
    c.set(24, 7, ku[4])
    c.hline(21, 23, 8, ku[4])

    # Right-front medium induction zone ring (x=19..24, y=9..11)
    c.hline(20, 23, 9, ku[4])
    c.set(19, 10, ku[4])
    c.set(24, 10, ku[4])
    c.hline(20, 23, 11, ku[3])

    # Touch slider red LED bar at front center of glass (x=14..17, y=11)
    c.set(14, 11, rd[3])
    c.set(15, 11, rd[4])
    c.set(16, 11, or_[4])
    c.set(17, 11, ku[4])

    # Left large zone: glowing crimson-orange induction heat ring (x=6..15, y=7..11)
    for gx in range(7, 15):
        c.set(gx, 11, rd[3])
    c.set(6, 9, rd[4])
    c.set(6, 10, or_[4])
    c.set(15, 9, rd[3])
    c.set(15, 10, rd[4])
    c.set(8, 11, or_[4])
    c.set(13, 11, rd[4])

    # Sleek frying pan / skillet sitting on active left induction zone (x=6..15, y=3..10)
    c.hline(8, 13, 3, ku[2])
    c.hline(7, 14, 4, ku[1])
    c.rect(6, 5, 15, 8, ku[1])
    c.hline(7, 14, 9, ku[2])   # front rim highlight of skillet
    c.hline(8, 13, 10, or_[4])  # bright glowing red-orange induction ring peeking under front of pan!
    c.set(7, 10, rd[4])
    c.set(14, 10, rd[4])
    c.set(6, 6, ku[3])
    c.set(6, 7, ku[2])
    # Food inside skillet: sunny-side-up egg + seared steak/bacon strip
    c.rect(8, 5, 13, 8, ku[0])
    c.rect(8, 5, 11, 7, wh[5])
    c.set(8, 5, wh[6])
    c.rect(9, 6, 10, 7, yl[4])
    c.set(9, 6, or_[4])
    c.set(12, 5, rd[3])
    c.set(13, 6, rd[2])
    c.set(12, 7, rd[3])
    # Ergonomic skillet handle angled cleanly forward-left over front lip (x=4..7, y=9..13)
    c.set(7, 9, st[5])
    c.set(6, 10, ku[3])
    c.set(7, 10, ku[1])
    c.set(5, 11, ku[3])
    c.set(6, 11, ku[0])
    c.set(4, 12, ku[2])
    c.set(5, 12, ku[0])
    c.set(4, 13, ku[0])

    # Modern white under-counter cabinet drawers (y=15..28) with subtle framing & metallic finger pulls
    # Upper wide cutlery/utensil drawer (y=15..20)
    c.rect(2, 15, 28, 20, wh[5])
    c.rect(3, 16, 27, 19, wh[4])
    c.hline(3, 26, 15, wh[6])
    c.vline(2, 15, 20, wh[6])
    c.vline(28, 15, 20, cw[2])
    c.hline(11, 19, 17, st[4])  # sleek brushed bar handle
    c.hline(11, 19, 18, cw[2])
    # Recessed drawer seam (y=21)
    c.hline(2, 28, 21, cw[1])
    c.hline(4, 26, 21, cw[0])

    # Lower deep cookware drawer (y=22..28)
    c.rect(2, 22, 28, 28, wh[5])
    c.rect(3, 23, 27, 27, wh[4])
    c.hline(3, 26, 22, wh[6])
    c.vline(2, 22, 28, wh[6])
    c.vline(28, 22, 28, cw[2])
    c.hline(11, 19, 24, st[4])  # sleek brushed bar handle
    c.hline(11, 19, 25, cw[2])
    c.hline(2, 28, 28, cw[2])

    # Dark recessed plinth / toe-kick (y=29)
    c.hline(2, 28, 29, ku[1])

    return c.save("mo2k-c02-stove-induction-3b")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-oven-built-in-tall (32x48, Class A) — 빌트인 광파오븐 수납장
# ---------------------------------------------------------------------------
def gen_oven_built_in_tall() -> Path:
    c = Canvas(32, 48)
    dw, wd, cd, st, ku, or_, yl, tl = (
        R["darkwood"], R["wood"], R["cedar"], R["steel"], R["kuro"], R["orange"], R["yellow"], R["teal"]
    )

    # Grounded shadow
    c.hline(3, 30, 47, R["asphalt"][0])
    c.vline(30, 5, 47, R["asphalt"][0])

    # Tall dark-walnut tower outer frame (x=2..29, y=2..46) — straight vertical sides
    c.outline_rect(2, 2, 29, 46, dw[0])

    # Deep 6px 3/4 horizontal walnut cabinet top plane (y=2..7)
    c.wood_fill(3, 3, 28, 7, "wood", 3, horiz=True)
    c.hline(3, 28, 2, dw[1])
    c.hline(3, 20, 3, wd[4])
    # Crisp 1px bright front cornice edge (y=8) + 1px eave shadow (y=9)
    c.hline(3, 28, 8, cd[4])
    c.set(28, 8, wd[3])
    c.hline(3, 28, 9, dw[1])

    # Upper double cabinet doors (y=10..19)
    c.wood_fill(3, 10, 15, 19, "darkwood", 3, horiz=False)
    c.wood_fill(16, 10, 28, 19, "darkwood", 3, horiz=False)
    c.vline(15, 10, 19, dw[1])
    c.vline(16, 10, 19, dw[0])
    c.vline(3, 10, 19, wd[3])
    c.hline(3, 14, 10, wd[3])
    c.hline(17, 28, 10, wd[3])
    c.vline(13, 15, 18, cd[5])
    c.vline(18, 15, 18, cd[5])
    c.hline(3, 28, 19, dw[0])

    # Eye-level built-in stainless lightwave wall oven (x=3..28, y=20..34)
    c.outline_rect(3, 20, 28, 34, ku[0])
    # Clean satin stainless control header (y=21..23)
    c.hline(4, 27, 21, st[5])
    c.rect(4, 22, 27, 23, st[4])
    # Central OLED control screen (x=11..20, y=21..23)
    c.rect(11, 21, 20, 23, ku[0])
    c.set(13, 22, tl[4])
    c.set(14, 22, tl[5])
    c.set(16, 22, or_[4])
    c.set(17, 22, yl[4])
    c.set(18, 22, or_[4])
    # Left & right brushed steel rotary dials
    for dx in (6, 24):
        c.rect(dx, 21, dx + 1, 22, st[6])
        c.set(dx + 1, 22, st[2])
        c.hline(dx, dx + 1, 23, ku[1])

    # Oven door frame (y=24..33)
    c.hline(4, 27, 24, ku[1])
    c.satin_steel(4, 25, 27, 33)
    # Sleek wide stainless bar handle (x=6..25, y=25)
    c.hline(6, 25, 25, st[6])
    c.set(5, 25, st[2])
    c.set(26, 25, st[2])

    # Wide panoramic glowing oven window (x=6..25, y=26..32)
    c.outline_rect(6, 26, 25, 32, ku[0])
    c.rect(7, 27, 24, 31, R["brick"][2])
    c.rect(8, 27, 23, 30, or_[3])
    c.hline(10, 21, 27, yl[5])  # top lightwave halogen tube glow
    c.rect(10, 28, 21, 30, or_[4])
    # Golden roast chicken / bakeware silhouette on wire rack
    c.hline(7, 24, 31, st[3])
    c.rect(12, 29, 19, 30, R["rooftile"][4])
    c.hline(13, 18, 29, yl[4])
    c.set(11, 30, st[5])
    c.set(20, 30, st[4])
    c.set(7, 27, yl[5])
    c.set(8, 27, yl[5])

    # Lower 2 wide walnut pot drawers (y=35..39 and y=40..44)
    for dy0, dy1 in ((35, 39), (40, 44)):
        c.wood_fill(3, dy0, 28, dy1, "darkwood", 3, horiz=True)
        c.hline(3, 28, dy0, wd[3])
        c.vline(3, dy0, dy1, wd[3])
        c.hline(3, 28, dy1, dw[0])
        c.hline(12, 19, dy0 + 2, st[5])
        c.hline(12, 19, dy0 + 3, dw[1])

    # Recessed dark plinth (y=45)
    c.hline(3, 28, 45, ku[0])

    return c.save("mo2k-c02-oven-built-in-tall")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-range-hood-chimney (32x32, Class B) — 침니형 스테인리스 후드
# ---------------------------------------------------------------------------
def gen_range_hood_chimney() -> Path:
    c = Canvas(32, 32)
    st, ku, cr, yl, tl = R["steel"], R["kuro"], R["cream"], R["yellow"], R["teal"]

    # Central vertical brushed-steel chimney duct (x=11..20, y=2..17) — strict vertical sides
    c.outline_rect(11, 2, 20, 17, st[0])
    # 4px 3/4 horizontal top cap of chimney duct (y=2..5)
    c.hline(12, 19, 2, st[2])
    c.rect(12, 3, 19, 4, st[5])
    c.hline(12, 16, 3, st[6])
    c.hline(12, 19, 5, st[6])
    c.hline(12, 19, 6, st[2])
    # Brushed vertical chimney shaft (y=7..17)
    for y in range(7, 18):
        c.set(12, y, st[4])
        c.set(13, y, st[5])
        c.set(14, y, st[6])
        c.set(15, y, st[5])
        c.set(16, y, st[4])
        c.set(17, y, st[4])
        c.set(18, y, st[3])
        c.set(19, y, st[2])
    for ly in (8, 10):
        c.hline(13, 18, ly, st[1])
    c.hline(12, 19, 13, st[2])

    # Razor-crisp rectangular inverted-T horizontal canopy hood (x=2..29, y=17..27)
    c.outline_rect(2, 17, 29, 27, st[0])

    # Deep 6px 3/4 horizontal canopy top deck (y=17..22)
    c.satin_steel(3, 18, 28, 22)
    c.hline(3, 10, 17, st[2])
    c.hline(21, 28, 17, st[2])
    c.hline(3, 10, 18, st[5])
    # Chimney junction collar on canopy deck (x=11..20, y=17..20)
    c.vline(11, 17, 19, st[1])
    c.vline(20, 17, 19, st[0])
    for x in range(12, 20):
        c.set(x, 18, st[5] if x < 16 else st[3])
        c.set(x, 19, st[5] if x < 16 else st[3])
    c.hline(11, 20, 20, st[2])

    # Crisp 1px bright front bevel edge (y=23) + slim 2px front control fascia (y=24..25)
    c.hline(3, 28, 23, st[6])
    c.hline(3, 28, 24, st[4])
    c.hline(3, 28, 25, st[3])
    # Center touch button bar & glowing cyan/green fan indicator (x=12..19, y=24)
    c.rect(12, 24, 19, 24, ku[1])
    c.set(13, 24, tl[4])
    c.set(15, 24, st[5])
    c.set(17, 24, st[5])
    c.set(18, 24, yl[4])

    # Flush recessed underside baffle & bright warm under-hood task light strip (y=26..27)
    c.hline(3, 28, 26, st[1])
    # Continuous glowing warm LED task-light bar across recessed underside (x=5..26, y=26)
    c.hline(5, 26, 26, yl[4])
    c.hline(7, 24, 26, cr[6])
    # Crisp straight bottom bezel frame (y=27) with warm light reflection
    c.hline(3, 28, 27, st[0])
    c.hline(6, 25, 27, yl[3])
    c.hline(9, 22, 27, cr[5])
    c.hline(3, 28, 28, R["asphalt"][0])  # crisp 1px under-hood shadow

    return c.save("mo2k-c02-range-hood-chimney")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-range-hood-island (32x32, Class B) — 아일랜드 블랙 박스 후드
# ---------------------------------------------------------------------------
def gen_range_hood_island() -> Path:
    c = Canvas(32, 32)
    ku, st, or_, yl = R["kuro"], R["steel"], R["orange"], R["yellow"]

    # Ceiling mount flange plate (x=9..22, y=1..4) — 3/4 horizontal plate
    c.outline_rect(9, 1, 22, 4, ku[0])
    c.rect(10, 2, 21, 3, ku[3])
    c.hline(10, 16, 2, ku[4])
    c.set(10, 2, st[5])
    c.set(21, 2, st[4])

    # Central matte-black ceiling chimney column (x=11..20, y=4..16)
    c.outline_rect(11, 4, 20, 16, ku[0])
    for y in range(5, 17):
        c.set(12, y, ku[2])
        c.set(13, y, ku[3])
        c.set(14, y, ku[4])
        c.set(15, y, ku[3])
        c.set(16, y, ku[2])
        c.set(17, y, ku[2])
        c.set(18, y, ku[1])
        c.set(19, y, ku[1])
    c.hline(12, 19, 10, ku[0])

    # Floating architectural matte-black island box canopy (x=2..29, y=16..28) — straight vertical sides
    c.outline_rect(2, 16, 29, 28, ku[0])

    # Deep 6px 3/4 horizontal smoked-glass / matte-black canopy top deck (y=16..21)
    c.rect(3, 17, 28, 21, ku[2])
    c.hline(3, 10, 16, ku[1])
    c.hline(21, 28, 16, ku[1])
    c.rect(4, 17, 10, 20, ku[3])
    c.hline(4, 8, 18, ku[4])
    c.rect(22, 17, 27, 19, ku[3])
    # Central column junction on the canopy top deck (x=11..20, y=16..19)
    c.vline(11, 16, 18, ku[0])
    c.vline(20, 16, 18, ku[0])
    for x in range(12, 20):
        c.set(x, 17, ku[3] if x < 16 else ku[1])
        c.set(x, 18, ku[3] if x < 16 else ku[1])
    c.hline(11, 20, 19, ku[0])

    # Crisp 1px dark-chrome front edge bevel (y=22) + architectural matte-black front fascia (y=23..25)
    c.hline(3, 28, 22, ku[4])
    c.hline(4, 14, 22, ku[5])
    c.rect(3, 23, 28, 25, ku[1])
    c.vline(3, 23, 25, ku[2])
    c.set(13, 24, ku[4])
    c.set(15, 24, ku[4])
    c.set(17, 24, ku[4])
    c.set(19, 24, or_[4])

    # Razor-crisp glowing warm amber LED strip (y=26) + dark baffle frame (y=27..28)
    c.hline(3, 28, 26, or_[4])
    c.hline(6, 25, 26, yl[4])
    c.hline(10, 21, 26, yl[5])
    c.hline(3, 28, 27, or_[2])
    c.hline(7, 24, 27, or_[3])
    c.hline(3, 28, 28, ku[0])
    for bx in range(6, 26, 4):
        c.set(bx, 28, ku[2])

    return c.save("mo2k-c02-range-hood-island")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-microwave-cabinet (32x32, Class A) — 전자레인지 전용 수납장
# ---------------------------------------------------------------------------
def gen_microwave_cabinet() -> Path:
    c = Canvas(32, 32)
    cd, wd, dw, wh, cw, cr, ku, st, tl, rd, yl = (
        R["cedar"], R["wood"], R["darkwood"], R["white"], R["coolwhite"],
        R["cream"], R["kuro"], R["steel"], R["teal"], R["red"], R["yellow"]
    )

    # Grounded shadow
    c.hline(3, 30, 31, R["asphalt"][0])
    c.vline(30, 8, 31, R["asphalt"][0])

    # Main cabinet body (x=2..29, y=6..30) — straight vertical sides
    c.outline_rect(2, 6, 29, 30, wd[0])

    # Deep 6px 3/4 warm-oak top counter surface (y=6..11) + 1px front oak edge (y=12)
    c.wood_fill(3, 7, 28, 11, "cedar", 4, horiz=True)
    c.hline(3, 28, 6, wd[2])
    c.hline(3, 28, 12, cd[5])
    c.set(28, 12, cd[3])

    # Open middle oak niche (x=3..28, y=13..22)
    c.vline(3, 13, 22, cd[4])
    c.vline(28, 13, 22, cd[3])
    c.rect(4, 13, 27, 22, dw[1])
    c.hline(4, 27, 13, dw[0])
    c.hline(4, 27, 22, cd[3])

    # Retro pastel-cream microwave inside niche (x=6..25, y=14..21)
    c.outline_rect(6, 14, 25, 21, cr[0])
    c.set(6, 14, dw[1])
    c.set(25, 14, dw[1])
    c.hline(7, 24, 14, cr[6])
    c.rect(7, 15, 24, 20, cr[5])
    c.outline_rect(8, 16, 19, 19, ku[0])
    c.rect(9, 17, 18, 18, R["orange"][2])
    c.rect(11, 17, 16, 18, yl[4])
    c.hline(12, 15, 18, wh[5])
    c.vline(20, 16, 19, st[6])
    c.rect(22, 16, 23, 16, ku[0])
    c.set(22, 16, R["green"][4])
    c.set(22, 18, st[6])
    c.set(23, 18, cr[2])
    c.set(22, 19, st[5])
    c.set(23, 19, cr[2])
    c.set(8, 21, ku[1])
    c.set(23, 21, ku[1])

    # Lower matte-white double cabinet doors (y=23..29)
    c.hline(3, 28, 23, wd[2])
    c.rect(3, 24, 15, 29, wh[5])
    c.rect(16, 24, 28, 29, wh[4])
    c.vline(15, 24, 29, cw[1])
    c.vline(16, 24, 29, cw[0])
    c.hline(3, 14, 24, wh[6])
    c.hline(17, 28, 24, wh[5])
    c.set(13, 26, cd[4])
    c.set(18, 26, cd[4])
    c.hline(2, 29, 30, dw[0])

    # Top counter props:
    # 1) Sculpted C-silhouette drip coffee maker on left (x=5..13, y=1..10)
    c.rect(5, 2, 11, 4, ku[0])   # overhanging brewer top head
    c.hline(6, 10, 1, ku[3])     # 3/4 top lid
    c.hline(6, 10, 2, ku[4])
    c.rect(6, 3, 10, 4, ku[2])
    c.rect(5, 5, 7, 9, ku[0])    # left water tower spine
    c.vline(6, 5, 8, ku[2])
    c.set(6, 8, rd[4])           # red warming switch LED
    c.hline(5, 11, 9, ku[0])     # warming base plate
    # Clear glass carafe sitting in open C-bay (x=8..11, y=5..8) + loop handle (x=12)
    c.hline(8, 11, 5, st[4])     # carafe lid/dripper basket
    c.rect(8, 6, 11, 6, R["glass"][5])
    c.set(8, 6, wh[6])
    c.rect(8, 7, 11, 8, dw[1])   # dark brewed coffee
    c.set(9, 7, R["orange"][2])
    c.set(12, 6, ku[1])          # carafe handle
    c.set(12, 7, ku[1])
    c.hline(6, 12, 10, cd[2])

    # 2) Teal coffee canister + white ceramic mug on right (x=16..26, y=4..10)
    c.outline_rect(16, 4, 20, 9, tl[0])
    c.hline(17, 19, 4, cd[5])
    c.rect(17, 5, 19, 8, tl[3])
    c.vline(17, 5, 8, tl[4])
    c.set(18, 7, cr[5])
    c.outline_rect(22, 6, 25, 9, cw[1])
    c.rect(23, 7, 24, 8, wh[6])
    c.set(23, 6, dw[2])
    c.set(24, 6, dw[2])
    c.set(26, 7, wh[4])
    c.set(26, 8, cw[2])

    return c.save("mo2k-c02-microwave-cabinet")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-airfryer-counter (16x32, Class A) — 대용량 에어프라이어 선반
# ---------------------------------------------------------------------------
def gen_airfryer_counter() -> Path:
    c = Canvas(16, 32)
    cd, wd, dw, wh, cw, ku, st, gl, rd, or_ = (
        R["cedar"], R["wood"], R["darkwood"], R["white"], R["coolwhite"],
        R["kuro"], R["steel"], R["glass"], R["red"], R["orange"]
    )

    # Grounded floor shadow
    c.hline(2, 14, 31, R["asphalt"][0])
    c.vline(14, 15, 31, R["asphalt"][0])

    # Compact kitchen appliance stand (x=1..13, y=13..30) — straight vertical sides
    c.outline_rect(1, 13, 13, 30, cw[0])

    # 5px 3/4 horizontal warm-oak stand top (y=13..17) + 1px front lip (y=18) + 1px shadow (y=19)
    c.wood_fill(2, 14, 12, 17, "cedar", 4, horiz=True)
    c.hline(2, 12, 13, wd[2])
    c.hline(2, 12, 18, cd[5])
    c.vline(1, 13, 18, wd[1])
    c.vline(13, 13, 18, wd[1])
    c.hline(2, 12, 19, cw[1])

    # Upper stand drawer (y=20..23)
    c.rect(2, 20, 12, 23, wh[5])
    c.hline(2, 12, 20, wh[6])
    c.hline(6, 8, 21, st[4])
    c.hline(2, 12, 23, cw[1])

    # Lower open storage cubby holding recipe books & olive oil bottle (y=24..29)
    c.rect(2, 24, 12, 29, wh[4])
    c.rect(3, 24, 11, 28, dw[1])
    c.hline(3, 11, 28, cd[3])
    c.vline(3, 25, 28, rd[3])
    c.vline(4, 25, 28, R["cream"][5])
    c.vline(5, 25, 28, R["teal"][3])
    c.rect(8, 26, 10, 28, R["yellow"][3])
    c.set(9, 25, R["foliage"][4])
    c.hline(1, 13, 30, ku[1])

    # Sleek rounded matte-black digital basket air fryer sitting on top (x=2..12, y=2..16)
    c.hline(3, 12, 16, wd[2])  # contact shadow on oak top
    # Rounded 4px 3/4 glossy top cap (y=2..5)
    c.hline(4, 10, 2, ku[0])
    c.hline(3, 11, 3, ku[0])
    c.hline(4, 10, 3, ku[4])
    c.set(5, 3, ku[5])
    c.set(6, 3, st[6])
    c.rect(2, 4, 12, 14, ku[0])
    c.hline(3, 11, 4, ku[3])
    c.hline(4, 10, 5, ku[4])
    c.set(3, 5, ku[3])
    c.set(11, 5, ku[2])

    # Upper digital touch display panel (y=6..9)
    c.rect(3, 6, 11, 9, ku[1])
    c.vline(3, 6, 9, ku[3])
    c.vline(11, 6, 9, ku[0])
    # Glowing cyan digital timer digits (180 / 15m) + red heat indicator
    c.set(4, 7, gl[6])
    c.set(5, 7, gl[5])
    c.set(7, 7, gl[6])
    c.set(8, 7, gl[5])
    c.set(10, 7, rd[4])
    c.hline(4, 10, 8, ku[0])

    # Brushed steel horizontal trim ring (y=10)
    c.hline(3, 11, 10, st[4])
    c.hline(4, 8, 10, st[6])

    # Rounded pull-out fry basket (y=11..15) with glowing amber window & vertical handle
    for by in range(11, 15):
        c.set(3, by, ku[3])
        c.set(4, by, ku[3])
        c.set(5, by, ku[2])
        c.set(9, by, ku[2])
        c.set(10, by, ku[1])
        c.set(11, by, ku[1])
    c.set(4, 12, or_[4])
    c.set(5, 12, R["yellow"][4])
    c.set(9, 12, or_[4])
    c.set(10, 12, or_[3])
    # Center vertical basket handle (x=6..8, y=11..14)
    c.rect(6, 11, 8, 14, ku[0])
    c.vline(7, 11, 14, st[5])
    c.set(7, 11, st[6])
    c.hline(3, 11, 15, ku[0])

    return c.save("mo2k-c02-airfryer-counter")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-dishwasher-built (32x32, Class A) — 빌트인 식기세척기
# ---------------------------------------------------------------------------
def gen_dishwasher_built() -> Path:
    c = Canvas(32, 32)
    wh, cw, st, ku, bl, gl, tl = (
        R["white"], R["coolwhite"], R["steel"], R["kuro"], R["blue"], R["glass"], R["teal"]
    )

    # Grounded floor shadow
    c.hline(2, 30, 31, R["asphalt"][0])
    c.vline(30, 6, 31, R["asphalt"][0])

    # Integrated under-counter frame (x=1..29, y=4..30) — straight vertical sides
    c.outline_rect(1, 4, 29, 30, st[0])

    # Deep 8px 3/4 horizontal white quartz countertop slab (y=4..11)
    c.rect(2, 4, 28, 11, wh[5])
    c.hline(2, 28, 4, cw[2])
    c.hline(2, 20, 5, wh[6])
    for vx, vy in ((5, 7), (6, 7), (7, 8), (14, 6), (15, 7), (16, 7)):
        c.set(vx, vy, cw[3])
    for vx, vy in ((8, 8), (17, 8)):
        c.set(vx, vy, cw[4])

    # Neat dish-soap dispenser & folded mint cloth on back-right corner (x=20..27, y=2..9)
    c.rect(20, 6, 23, 8, tl[4])
    c.hline(20, 23, 6, tl[5])
    c.hline(20, 23, 9, tl[2])
    c.set(25, 2, st[5])
    c.set(24, 2, st[4])
    c.outline_rect(24, 3, 27, 9, cw[1])
    c.rect(25, 4, 26, 8, wh[6])
    c.rect(25, 6, 26, 7, R["orange"][4])

    # Crisp 1px bright quartz front edge (y=12) + 1px overhang shadow (y=13)
    c.hline(2, 28, 12, wh[6])
    c.vline(1, 4, 12, cw[1])
    c.vline(29, 4, 12, cw[1])
    c.hline(2, 28, 13, ku[0])

    # Subtle top stainless/slate control strip (y=14..16) with glowing blue cycle LED
    c.rect(2, 14, 28, 16, ku[1])
    c.hline(2, 28, 14, st[3])
    c.hline(4, 6, 15, st[5])
    for bx in (10, 12, 14, 16):
        c.set(bx, 15, st[4])
    c.set(21, 15, gl[5])
    c.set(22, 15, gl[6])
    c.set(25, 15, bl[4])
    c.set(26, 15, gl[6])
    c.set(26, 14, bl[3])
    c.set(26, 16, bl[3])
    c.hline(2, 28, 16, ku[0])

    # Smooth satin brushed stainless steel dishwasher door (y=17..28)
    c.satin_steel(2, 17, 28, 27)
    c.hline(2, 28, 17, st[6])
    c.vline(2, 17, 27, st[5])
    c.vline(28, 17, 27, st[2])
    # Recessed pocket handle bar (x=6..24, y=18..19)
    c.hline(6, 24, 18, st[1])
    c.hline(6, 24, 19, ku[1])
    c.hline(6, 24, 20, st[6])
    c.set(5, 19, st[2])
    c.set(25, 19, st[2])
    c.hline(2, 28, 27, st[2])

    # Dark recessed toe-kick (y=28..30) with blue floor-projection cycle indicator light
    c.rect(2, 28, 28, 30, ku[0])
    c.hline(2, 28, 28, ku[1])
    c.set(25, 30, bl[4])
    c.set(26, 30, gl[6])
    c.set(26, 31, bl[3])

    return c.save("mo2k-c02-dishwasher-built")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-pizza-oven-home (32x32, Class A) — 가정용 미니 화덕 오븐
# ---------------------------------------------------------------------------
def gen_pizza_oven_home() -> Path:
    c = Canvas(32, 32)
    ku, st, or_, yl, rd, cr, cd, wd, sn = (
        R["kuro"], R["steel"], R["orange"], R["yellow"], R["red"],
        R["cream"], R["cedar"], R["wood"], R["stone"]
    )

    # Grounded shadow under oven feet
    c.hline(3, 26, 28, R["asphalt"][0])

    # 4 sturdy stainless & rubber insulated feet (y=25..27)
    for fx in (4, 23):
        c.rect(fx, 25, fx + 2, 27, ku[0])
        c.set(fx + 1, 25, st[4])
        c.set(fx + 1, 26, st[3])

    # Matte-black domed electric home pizza oven body (x=2..26, y=4..25)
    # Deep 8px 3/4 horizontal/domed insulated top shell (y=4..11) + straight vertical sides (x=2, x=26)
    c.hline(6, 22, 4, ku[0])
    c.hline(4, 24, 5, ku[0])
    c.hline(6, 22, 5, ku[3])
    c.hline(3, 25, 6, ku[0])
    c.hline(5, 23, 6, ku[4])
    c.hline(7, 17, 6, ku[5])
    c.rect(3, 7, 25, 11, ku[3])
    c.vline(2, 7, 24, ku[0])
    c.vline(26, 7, 24, ku[0])
    c.hline(4, 18, 7, ku[4])
    c.hline(3, 25, 11, ku[2])
    for vx in (7, 9, 19, 21):
        c.set(vx, 8, ku[1])
        c.set(vx, 9, ku[1])

    # Top stainless chimney exhaust cap with 3/4 elliptical cap (x=12..16, y=1..6)
    c.outline_rect(12, 2, 16, 6, ku[0])
    c.hline(13, 15, 1, st[3])
    c.hline(13, 15, 2, st[6])
    c.hline(13, 15, 3, st[4])
    c.set(13, 4, st[5])
    c.set(14, 4, st[4])
    c.set(15, 4, st[2])
    c.set(13, 5, st[5])
    c.set(14, 5, st[3])
    c.set(15, 5, st[2])

    # Crisp 1px stainless shoulder trim separating 3/4 top dome from front vertical face (y=12)
    c.hline(3, 25, 12, st[5])
    c.hline(19, 25, 12, st[4])
    c.hline(3, 25, 13, ku[0])

    # Front vertical oven face (x=3..25, y=14..24)
    c.rect(3, 14, 25, 24, ku[1])
    c.vline(3, 14, 24, ku[2])
    c.hline(3, 25, 25, ku[0])

    # Wide arched baking mouth frame (x=5..19, y=15..23)
    c.hline(7, 17, 15, st[4])
    c.set(6, 16, st[4])
    c.set(18, 16, st[3])
    c.vline(5, 17, 22, st[4])
    c.vline(19, 17, 22, st[2])

    # Fiery glowing orange-gold baking chamber interior (x=6..18, y=16..21)
    c.rect(7, 16, 17, 21, rd[3])
    c.rect(6, 17, 18, 21, or_[3])
    c.rect(7, 17, 17, 20, or_[4])
    c.hline(8, 16, 17, yl[5])
    c.hline(9, 15, 18, yl[4])

    # Bubbling Neapolitan pizza baking on cordierite stone inside mouth (x=8..16, y=19..21)
    c.hline(8, 16, 20, cr[4])
    c.hline(9, 15, 19, rd[3])
    c.set(10, 19, yl[5])
    c.set(13, 19, yl[5])
    c.set(12, 19, R["foliage"][5])
    c.hline(6, 18, 22, sn[5])
    c.hline(5, 19, 23, st[3])

    # Right front control module (x=21..24, y=15..23)
    c.rect(21, 15, 24, 16, ku[0])
    c.set(22, 15, or_[4])
    c.set(23, 15, yl[4])
    for ky in (18, 21):
        c.rect(22, ky, 23, ky + 1, st[5])
        c.set(22, ky, st[6])
        c.set(23, ky + 1, ku[0])

    # Rounded oval wooden pizza peel paddle + handle resting in front-right (x=13..30, y=23..30)
    # Rounded paddle blade (x=13..23, y=23..28)
    c.hline(16, 21, 23, wd[1])
    c.hline(14, 22, 24, wd[1])
    c.hline(16, 21, 24, cd[6])
    c.hline(13, 23, 25, wd[1])
    c.hline(14, 22, 25, cd[5])
    c.hline(15, 19, 25, cd[6])
    c.hline(13, 23, 26, wd[1])
    c.hline(14, 22, 26, cd[4])
    c.hline(14, 22, 27, wd[2])  # bevel thickness edge
    c.hline(16, 21, 28, R["asphalt"][0])  # peel shadow
    # Smooth wooden peel handle extending to bottom-right (x=23..29, y=26..30)
    for step in range(7):
        hx = 23 + step
        hy = 26 + (step // 2)
        c.set(hx, hy, cd[5])
        c.set(hx, hy + 1, wd[2])
        c.set(hx, hy + 2, R["asphalt"][0])
    c.set(29, 29, rd[3])

    return c.save("mo2k-c02-pizza-oven-home")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-gas-burner-portable (16x16, Class B) — 부르스타·전골 조리대
# ---------------------------------------------------------------------------
def gen_gas_burner_portable() -> Path:
    c = Canvas(16, 16)
    ku, st, dw, rd, or_, yl, gl, cr, fg = (
        R["kuro"], R["steel"], R["darkwood"], R["red"], R["orange"],
        R["yellow"], R["glass"], R["cream"], R["foliage"]
    )

    # Grounded table shadow (y=15)
    c.hline(2, 14, 15, R["asphalt"][0])

    # Compact portable butane stove body ("부르스타", x=1..14, y=7..14)
    c.outline_rect(1, 7, 14, 14, ku[0])
    c.rect(2, 8, 10, 10, cr[4])
    c.hline(2, 10, 7, cr[2])
    # Black drip pan & trivet + blue gas flames under pot
    c.rect(3, 8, 9, 10, ku[1])
    c.set(3, 9, gl[5])
    c.set(9, 9, gl[5])
    c.set(6, 10, gl[6])

    # Right cylindrical butane gas canister cover (x=11..13, y=6..11)
    c.hline(11, 13, 6, ku[0])
    c.hline(11, 13, 7, cr[6])
    c.hline(11, 13, 8, cr[5])
    c.hline(11, 13, 9, cr[4])
    c.hline(11, 13, 10, cr[3])
    c.vline(10, 7, 13, cr[1])

    # Front skirt fascia of portable stove (y=11..13)
    c.hline(2, 9, 11, cr[5])
    c.hline(2, 9, 12, cr[3])
    c.hline(2, 9, 13, cr[2])
    c.set(4, 12, ku[1])
    c.set(6, 12, ku[1])
    c.set(8, 12, ku[1])
    # Red canister lock lever (x=11, y=12) + black piezo rotary knob (x=12..13, y=11..12)
    c.set(11, 12, rd[4])
    c.rect(12, 11, 13, 12, ku[0])
    c.set(12, 11, st[4])
    c.hline(1, 14, 14, R["asphalt"][0])
    c.set(2, 14, ku[0])
    c.set(13, 14, ku[0])

    # Curvy glazed ceramic Korean ttukbaegi (뚝배기) pot on top (x=1..11, y=1..9)
    # Flared wide ceramic lip ears at y=3 (x=1, x=11)
    c.set(1, 3, ku[1])
    c.set(11, 3, ku[0])
    # Rounded earthenware belly (x=2..10 at y=4..7, tapering to x=3..9 at y=8..9)
    c.rect(2, 4, 10, 7, dw[1])
    c.vline(2, 4, 7, ku[0])
    c.vline(10, 4, 7, ku[0])
    c.rect(3, 8, 9, 8, dw[0])
    c.set(3, 8, ku[0])
    c.set(9, 8, ku[0])
    c.hline(4, 8, 9, ku[0])
    # Warm dark ceramic glaze specular highlight on left belly
    c.set(3, 5, dw[3])
    c.set(3, 6, dw[3])
    c.set(4, 6, dw[2])
    c.set(3, 7, dw[2])
    c.set(9, 6, dw[0])
    c.set(9, 7, dw[0])

    # Wide 4px 3/4 elliptical pot opening & bubbling spicy stew (x=2..10, y=1..5)
    c.hline(4, 8, 1, dw[2])
    c.set(3, 1, ku[1])
    c.set(9, 1, ku[1])
    c.set(2, 2, dw[2])
    c.set(10, 2, dw[1])
    c.set(2, 3, dw[3])
    c.set(10, 3, dw[1])
    c.hline(3, 9, 5, dw[3])  # front ceramic rim highlight
    c.set(2, 4, dw[2])
    c.set(10, 4, dw[1])
    # Bubbling spicy Korean stew (x=3..9, y=2..4): crimson broth, golden tofu, scallion!
    c.rect(3, 2, 9, 4, rd[3])
    c.set(4, 2, or_[4])
    c.set(7, 2, yl[4])
    c.set(8, 2, or_[3])
    c.set(3, 3, or_[3])
    c.set(5, 3, yl[5])   # tofu / bright boiling bubble
    c.set(6, 3, fg[5])   # green scallion garnish
    c.set(8, 3, or_[4])
    c.set(4, 4, rd[4])
    c.set(6, 4, yl[4])
    c.set(7, 4, or_[4])

    return c.save("mo2k-c02-gas-burner-portable")


# ---------------------------------------------------------------------------
# 4x Contact Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c02-stove-gas-4b", "4-Burner Gas Range [A]", gen_stove_gas_4b),
    ("mo2k-c02-stove-induction-3b", "3-Zone Induction [A]", gen_stove_induction_3b),
    ("mo2k-c02-oven-built-in-tall", "Built-in Oven Tower [A]", gen_oven_built_in_tall),
    ("mo2k-c02-range-hood-chimney", "Chimney Steel Hood [B]", gen_range_hood_chimney),
    ("mo2k-c02-range-hood-island", "Island Black Hood [B]", gen_range_hood_island),
    ("mo2k-c02-microwave-cabinet", "Microwave Cabinet [A]", gen_microwave_cabinet),
    ("mo2k-c02-airfryer-counter", "Airfryer Stand [A]", gen_airfryer_counter),
    ("mo2k-c02-dishwasher-built", "Built-in Dishwasher [A]", gen_dishwasher_built),
    ("mo2k-c02-pizza-oven-home", "Home Pizza Oven [A]", gen_pizza_oven_home),
    ("mo2k-c02-gas-burner-portable", "Portable Burner+Pot [B]", gen_gas_burner_portable),
]


def render_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 220, 240
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, subtitle, p) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = row * cell_h
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 36, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(sy0, sy1, 8):
            for cx in range(sx0, sx1, 8):
                even = ((cx - sx0) // 8 + (cy - sy0) // 8) % 2 == 0
                bg = (44, 49, 62, 255) if even else (36, 40, 52, 255)
                draw.rectangle([cx, cy, min(cx + 7, sx1), min(cy + 7, sy1)], fill=bg)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(78, 88, 110, 255))

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short_id = item_id.replace("mo2k-c02-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short_id} ({w}x{h})", fill=(238, 242, 250, 255))
        draw.text((x0 + 10, y0 + 20), subtitle, fill=(158, 172, 198, 255))

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, subtitle, fn in ITEMS_META:
        out = fn()
        generated.append((item_id, subtitle, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = render_preview_4x(generated)
    print(f"Rendered 4x preview -> {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
