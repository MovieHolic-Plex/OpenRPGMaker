#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c21_cyberpunk_in2 (6 cyberpunk shop bays, med racks & lockers).

Rules enforced:
1. True 3/4 top-down perspective (30-40% sunlit beveled canopy/cabinet/rack top planes,
   3D side depth, rich cyberware/medical/konbini/tactical interior details, bottom-right shadow).
2. Material-tinted outlines (ZERO #000000 pixels).
3. 100% locked palette from harness/object-gen-v2/palettes/fable-city.json + binary alpha (0 or 255).
4. Pure 1-pass deterministic Pillow pixel renderer.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y * self.w + x] = c

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 0:
            self.buf[y * self.w + x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def cast_ground_shadow(self, y_min: int, dx_max: int = 2, dy_max: int = 2) -> None:
        """Cast opaque 2-tone ground shadow (ink[0] core, asphalt[0] soft rim) bottom-right."""
        snap = list(self.buf)
        ink0 = P["ink"][0]
        asp0 = P["asphalt"][0]
        for y in range(y_min, self.h):
            for x in range(self.w):
                if snap[y * self.w + x][3] == 255:
                    for oy in range(0, dy_max + 1):
                        for ox in range(0, dx_max + 1):
                            if ox == 0 and oy == 0:
                                continue
                            col = ink0 if (ox <= 1 and oy <= 1) else asp0
                            self.px_under(x + ox, y + oy, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out = OUT_DIR / f"{name}.png"
        im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. cp-ogv2-bay-cyber-tech (32x32, 2x2)
# Cyberpunk street cyber-tech kiosk bay:
# Sloped 3/4 gunmetal awning with glowing cyan signboard, recessed counter
# window displaying circuit boards, optical implants & solder station + shadow.
# ---------------------------------------------------------------------------
def build_bay_cyber_tech() -> Path:
    c = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    kw = P["kawara"]
    gl = P["glass"]
    tl = P["teal"]
    nv = P["navy"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    fl = P["foliage"]

    # --- Rooftop duct & upper parapet cap (y=0..3) ---
    # Rooftop exhaust box on left-back & conduit pipe
    c.rect(4, 0, 11, 3, kr[1])
    c.rect(5, 1, 10, 2, st[4])
    c.hline(5, 9, 1, st[5])
    c.px(6, 2, kr[0])
    c.px(8, 2, kr[0])
    # Conduit running right across top deck
    c.hline(12, 23, 2, kr[1])
    c.hline(12, 22, 1, st[3])
    c.rect(22, 0, 26, 3, kw[1])
    c.rect(23, 1, 25, 2, kw[4])
    c.px(24, 1, gl[5])  # antenna status LED

    # Upper sunlit header beam (y=2..4, x=2..27)
    c.frame(2, 2, 27, 4, kr[1])
    c.hline(3, 26, 3, st[5])
    c.hline(3, 16, 2, st[5])
    c.hline(17, 26, 2, st[4])

    # --- Sloped 3/4 Gunmetal Awning (y=4..11, flaring x=2..27 -> x=0..29) ---
    for y in range(4, 11):
        flare = 0 if y < 6 else (1 if y < 9 else 2)
        lx = 2 - flare
        rx = 27 + flare
        c.px(lx, y, kr[1])
        c.px(rx, y, kr[0])
        # Sunlit top-left to shaded bottom-right gunmetal gradient
        base_hi = st[5] if y <= 6 else (st[4] if y <= 8 else st[3])
        base_mid = kw[4] if y <= 6 else (kw[3] if y <= 8 else kw[2])
        base_sh = kr[3] if y <= 7 else kr[2]
        for x in range(lx + 1, rx):
            rel = x - (lx + 1)
            if rel % 4 == 0:
                c.px(x, y, kr[2] if y >= 7 else st[2])  # standing seam rib groove
            elif rel % 4 == 1:
                c.px(x, y, base_hi if x < 18 else base_mid)
            else:
                c.px(x, y, base_mid if x < 20 else base_sh)

    # Awning front valance lip (y=11, x=0..29)
    c.hline(0, 29, 11, kr[0])
    c.hline(1, 28, 10, st[3])
    for x in range(2, 28, 4):
        c.px(x, 11, gl[5])
        c.px(x + 1, 11, tl[4])

    # --- Glowing Cyan Signboard mounted on 3/4 awning (x=5..24, y=4..9) ---
    c.rect(5, 4, 24, 9, gl[0])
    c.frame(5, 4, 24, 9, nv[0])
    # Sunlit top bevel of sign housing
    c.hline(6, 23, 4, st[4])
    # Glowing cyan neon inner border
    c.frame(6, 5, 23, 8, gl[4])
    c.hline(7, 15, 5, gl[6])
    c.hline(16, 22, 5, gl[5])
    # Cyber-optic + circuit trace glyph inside sign
    c.rect(7, 6, 22, 7, nv[1])
    # Eye/lens icon on left (x=8..11)
    c.hline(8, 11, 6, gl[6])
    c.hline(8, 11, 7, tl[5])
    c.px(9, 6, cw[5])
    c.px(10, 7, rd[4])
    # Tech katakana/pixel lettering "CYBER" bars (x=13..21)
    for tx in (13, 14, 16, 18, 19, 21):
        c.px(tx, 6, cw[5] if tx < 18 else gl[6])
    for tx in (13, 16, 17, 19, 21):
        c.px(tx, 7, tl[5])

    # --- Recessed Counter Window & Side Bulkheads (y=12..21, x=1..28) ---
    c.rect(1, 12, 28, 29, kr[1])
    # Left gunmetal pillar (x=1..3, sunlit)
    c.vline(1, 12, 29, kr[1])
    c.vline(2, 12, 28, st[4])
    c.vline(3, 12, 28, st[3])
    # Conduit + status LEDs on left pillar
    c.px(2, 14, gl[5])
    c.px(2, 16, yl[4])
    c.vline(2, 18, 21, kw[2])

    # Right gunmetal pillar + 3D side return (x=26..29)
    c.vline(26, 12, 28, st[2])
    c.vline(27, 12, 28, kw[1])
    c.vline(28, 12, 29, kr[1])
    c.vline(29, 12, 28, kr[0])  # 3D side edge
    c.px(26, 15, og[4])
    c.px(26, 17, gl[4])

    # Deep recessed interior window (x=4..25, y=12..21)
    c.rect(4, 12, 25, 21, gl[0])
    # Overhead cyan/coolwhite LED tube illumination
    c.hline(5, 24, 12, gl[5])
    c.hline(7, 19, 12, cw[5])
    c.hline(5, 24, 13, nv[2])
    # Back wall tech paneling
    c.rect(5, 14, 24, 20, nv[1])
    c.vline(12, 14, 20, gl[0])
    c.vline(19, 14, 20, gl[0])
    # Upper display shelf inside window (y=17)
    c.hline(5, 24, 17, st[2])

    # Zone A (x=5..11): Green/teal PCB circuit boards with gold pins
    c.rect(6, 14, 10, 16, fl[2])
    c.hline(6, 10, 14, fl[4])
    c.px(7, 15, yl[4])
    c.px(9, 15, yl[5])
    c.hline(6, 10, 16, yl[3])  # PCI gold edge connector
    # Lower PCB + microchip tray (y=18..20)
    c.rect(6, 18, 11, 20, tl[1])
    c.rect(7, 18, 10, 19, fl[3])
    c.px(8, 19, gl[6])
    c.px(10, 19, og[4])

    # Zone B (x=13..18): Optical implants on chrome pedestals
    # Optic orb 1 (cyan iris)
    c.rect(13, 14, 15, 16, cw[4])
    c.px(13, 14, cw[5])
    c.px(14, 15, gl[5])
    c.px(14, 16, st[3])
    # Optic orb 2 (crimson cyber-eye)
    c.rect(16, 14, 18, 16, cw[3])
    c.px(16, 14, cw[5])
    c.px(17, 15, rd[4])
    # Lower neural chrome spine / ocular array (y=18..20)
    c.rect(13, 19, 18, 20, st[2])
    c.hline(14, 17, 18, cw[5])
    c.px(14, 19, gl[5])
    c.px(16, 19, rd[4])
    c.px(17, 19, yl[4])

    # Zone C (x=20..24): Solder station, micro-scope & glowing iron
    # Mini diagnostic screen
    c.rect(20, 14, 23, 16, gl[1])
    c.hline(20, 22, 14, gl[5])
    c.px(21, 15, tl[5])
    c.px(22, 15, yl[4])
    # Solder base unit + glowing orange iron tip + solder spool
    c.rect(20, 18, 22, 20, kw[3])
    c.px(21, 19, og[5])  # glowing hot indicator
    c.px(23, 18, st[5])  # iron wand
    c.px(24, 17, og[5])  # hot glowing tip
    c.rect(23, 19, 24, 20, yl[3])  # brass sponge / spool

    # Subtle glass corner reflection glint
    c.px(5, 13, gl[5])
    c.px(6, 14, gl[4])
    c.px(5, 15, gl[4])

    # --- Protruding 3/4 Stainless Service Counter Ledge (y=21..23, x=1..28) ---
    c.hline(1, 28, 21, st[5])
    c.hline(2, 18, 21, cw[5])  # sunlit counter top plane
    c.hline(1, 28, 22, st[4])
    c.hline(1, 28, 23, kr[2])  # counter front lip
    # Small cyberdeck/card terminal on counter right (x=21..24, y=20..22)
    c.rect(21, 20, 24, 21, kr[1])
    c.hline(22, 23, 20, gl[6])
    c.px(24, 21, tl[4])

    # --- Lower Armored Kiosk Front (y=24..29, x=2..28) ---
    c.rect(3, 24, 26, 28, kw[2])
    c.hline(3, 26, 24, kw[1])
    # Left cooling louver grille (x=4..11, y=25..27)
    c.rect(4, 25, 11, 27, kr[1])
    for ly in (25, 27):
        c.hline(5, 10, ly, st[3])
    # Right service hatch & caution stripe (x=14..25, y=25..28)
    c.frame(14, 25, 25, 28, kr[1])
    c.rect(15, 26, 24, 27, kw[3])
    for cx in range(15, 25, 2):
        c.px(cx, 27, yl[3])
        c.px(cx + 1, 27, kr[1])
    c.px(16, 26, gl[5])  # power LED

    # Heavy dark gunmetal base plinth (y=29, x=1..28)
    c.hline(1, 28, 29, kr[0])
    c.hline(2, 14, 29, kr[1])

    c.cast_ground_shadow(y_min=14, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-bay-cyber-tech")


# ---------------------------------------------------------------------------
# 2. cp-ogv2-bay-konbini (32x32, 2x2)
# Neon-lit 24h cyberpunk corner konbini service bay:
# Angled striped teal-and-cream canopy roof, warm lit glass window showing
# stacked bento trays, energy drinks & POS counter + shadow.
# ---------------------------------------------------------------------------
def build_bay_konbini() -> Path:
    c = Canvas(32, 32)
    tl = P["teal"]
    cr = P["cream"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    pk = P["pink"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    ti = P["tile"]
    kr = P["kuro"]
    cd = P["cedar"]
    ik = P["ink"]

    # --- Sunlit Rooftop Parapet & HVAC Unit (y=0..3, x=2..27) ---
    c.rect(19, 0, 26, 2, ti[1])
    c.rect(20, 1, 25, 2, cw[3])
    c.px(21, 1, ti[0])
    c.px(23, 1, ti[0])
    # Sunlit parapet top deck
    c.frame(2, 1, 27, 3, ti[1])
    c.hline(3, 26, 2, cw[5])
    c.hline(3, 18, 1, wh[6])
    c.hline(3, 26, 3, cw[3])

    # --- Angled Striped Teal-and-Cream 3/4 Canopy Roof (y=4..11) ---
    for y in range(4, 10):
        flare = 0 if y < 6 else (1 if y < 8 else 2)
        lx = 2 - flare
        rx = 27 + flare
        c.px(lx, y, tl[0])
        c.px(rx, y, tl[0])
        for x in range(lx + 1, rx):
            # 3px alternating teal & cream stripes sloping gently outward
            stripe = ((x - 2) // 3) % 2
            if stripe == 0:
                # Teal stripe (sunlit top-left, shaded lower-right)
                if y <= 5:
                    col = tl[4] if x < 18 else tl[3]
                elif y <= 7:
                    col = tl[3] if x < 20 else tl[2]
                else:
                    col = tl[2] if x < 20 else tl[1]
            else:
                # Cream stripe
                if y <= 5:
                    col = cr[6] if x < 18 else cr[5]
                elif y <= 7:
                    col = cr[5] if x < 20 else cr[4]
                else:
                    col = cr[4] if x < 20 else cr[3]
            c.px(x, y, col)

    # Neon-lit 24h Konbini Fascia Band along front edge of canopy (y=9..11, x=0..29)
    c.rect(0, 9, 29, 11, tl[0])
    c.hline(1, 28, 9, pk[4])    # neon magenta upper tube
    c.hline(1, 16, 9, pk[5])
    c.hline(1, 28, 10, tl[4])   # glowing cyan/teal lower tube
    c.hline(10, 27, 10, gl[6])
    # Bright "24" neon badge on left fascia (x=2..10, y=6..11)
    c.rect(2, 6, 10, 11, ik[0])
    c.frame(2, 6, 10, 11, pk[4])
    c.hline(3, 9, 6, pk[5])
    # Crisp 3x4 pixel "2" (x=4..5, y=7..10) and "4" (x=7..8, y=7..10) in bright yellow-cream
    c.hline(4, 5, 7, yl[5])
    c.px(5, 8, yl[5])
    c.px(4, 9, yl[5])
    c.hline(4, 5, 10, yl[5])
    c.vline(7, 7, 9, yl[5])
    c.hline(7, 8, 9, yl[5])
    c.vline(8, 7, 10, yl[5])

    # --- Warm Lit Glass Service Window (y=12..21, x=1..28) ---
    c.rect(1, 12, 28, 29, ti[0])
    # Clean tiled side mullions + 3D right side return
    c.vline(1, 12, 29, ti[1])
    c.vline(2, 12, 28, cw[4])
    c.vline(3, 12, 28, tl[3])
    c.vline(26, 12, 28, tl[2])
    c.vline(27, 12, 28, cw[2])
    c.vline(28, 12, 29, ti[1])
    c.vline(29, 12, 28, ti[0])

    # Warm brightly-lit interior backwall (x=4..25, y=12..21)
    c.rect(4, 12, 25, 21, cr[3])
    # Warm ceiling fluorescent light strip
    c.hline(4, 25, 12, yl[5])
    c.hline(6, 22, 12, wh[6])
    c.hline(4, 25, 13, cr[5])

    # Left section (x=4..13, y=14..20): 2-tier warm bento & onigiri display rack
    c.rect(4, 14, 13, 20, cd[2])
    c.hline(4, 13, 17, cd[5])  # middle wood/metal shelf
    c.hline(4, 13, 20, cd[4])  # lower shelf
    # Top shelf bentos (y=15..16): red lacquer trays with rice + salmon + greens
    c.rect(5, 15, 8, 16, rd[2])
    c.px(6, 15, wh[6])
    c.px(7, 15, og[4])
    c.px(8, 15, gr[4])
    c.rect(9, 15, 12, 16, rd[2])
    c.px(10, 15, wh[6])
    c.px(11, 15, yl[4])
    c.px(12, 15, pk[4])
    # Second shelf: stacked bento boxes & white onigiri triangles (y=18..19)
    c.rect(5, 18, 8, 19, og[3])
    c.hline(5, 8, 18, cr[6])
    c.px(6, 18, rd[3])
    # Onigiri pair with dark nori band
    c.px(10, 18, wh[6])
    c.px(9, 19, wh[5])
    c.px(10, 19, ik[1])
    c.px(12, 18, wh[6])
    c.px(11, 19, wh[5])
    c.px(12, 19, ik[1])

    # Center section (x=14..19, y=14..20): Chilled neon energy drinks fridge
    c.rect(14, 14, 19, 20, gl[1])
    c.frame(14, 14, 19, 20, cw[3])
    c.hline(15, 18, 17, cw[4])
    # Row 1 cans (y=15..16): neon green, cyan, pink, orange
    c.vline(15, 15, 16, fl[5])
    c.vline(16, 15, 16, gl[5])
    c.vline(17, 15, 16, pk[4])
    c.vline(18, 15, 16, og[4])
    # Row 2 cans (y=18..19): yellow, cyan, green, pink
    c.vline(15, 18, 19, yl[4])
    c.vline(16, 18, 19, tl[4])
    c.vline(17, 18, 19, fl[5])
    c.vline(18, 18, 19, pk[5])

    # Right section (x=20..25, y=14..20): POS register & hot snack warmer
    c.rect(20, 14, 25, 20, cr[2])
    # POS monitor & glowing touchscreen (x=21..24, y=16..19)
    c.rect(21, 16, 24, 19, kr[1])
    c.rect(21, 16, 23, 17, gl[5])
    c.px(22, 16, wh[6])
    c.px(24, 18, wh[5])  # receipt paper roll
    c.px(20, 19, og[4])  # barcode scanner

    # Subtle glass glint
    c.px(4, 13, wh[6])
    c.px(5, 14, cr[6])

    # --- Sunlit Terrazzo/Cream Pickup Counter Sill (y=21..23, x=1..28) ---
    c.hline(1, 28, 21, cr[6])
    c.hline(2, 18, 21, wh[6])
    c.hline(1, 28, 22, cr[4])
    c.hline(1, 28, 23, cr[2])

    # --- Lower Konbini Brand-Striped Base (y=24..29, x=2..28) ---
    c.rect(3, 24, 26, 28, cw[4])
    # Classic konbini tricolor neon/enamel ribbon (teal + cream + orange/pink)
    c.hline(3, 26, 24, tl[3])
    c.hline(3, 26, 25, og[4])
    c.hline(3, 26, 26, pk[4])
    c.rect(3, 27, 26, 28, ti[2])
    # Mini lit promo poster on left base (x=5..9, y=24..28)
    c.rect(5, 24, 9, 28, ti[0])
    c.rect(6, 25, 8, 27, yl[5])
    c.px(7, 26, rd[4])

    c.hline(1, 28, 29, ti[0])
    c.cast_ground_shadow(y_min=14, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-bay-konbini")


# ---------------------------------------------------------------------------
# 3. cp-ogv2-bay-ripperdoc (32x32, 2x2)
# Back-alley ripperdoc clinic service window bay:
# Ribbed metallic canopy with crimson med-cross sign & conduit tubes,
# recessed frosted glass bay with diagnostic monitor & sterile tray counter + shadow.
# ---------------------------------------------------------------------------
def build_bay_ripperdoc() -> Path:
    c = Canvas(32, 32)
    st = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]
    rd = P["red"]
    pk = P["pink"]
    mp = P["maple"]
    rt = P["rooftile"]
    br = P["brick"]
    yl = P["yellow"]
    ti = P["tile"]

    # --- Heavy Conduit Tubes & Rooftop Header (y=0..4) ---
    # Twin industrial conduit pipes running across roof top
    c.hline(3, 25, 0, kr[1])
    c.hline(4, 24, 1, st[4])
    c.hline(4, 15, 1, st[5])
    # Copper/rust secondary fluid conduit
    c.hline(12, 26, 2, rt[3])
    c.hline(13, 21, 2, rt[4])
    # Junction box on right roof (x=22..27, y=0..3)
    c.rect(22, 0, 27, 3, ib[1])
    c.rect(23, 1, 26, 2, ib[4])
    c.px(25, 1, rd[4])  # crimson status beacon

    # Sunlit roof deck brow (y=3..4, x=2..27)
    c.hline(2, 27, 3, ib[5])
    c.hline(3, 16, 3, cw[4])
    c.hline(2, 27, 4, ib[2])

    # --- Ribbed Metallic Canopy (y=4..11, flaring x=2..27 -> x=0..29) ---
    for y in range(4, 11):
        flare = 0 if y < 6 else (1 if y < 9 else 2)
        lx = 2 - flare
        rx = 27 + flare
        c.px(lx, y, ib[0])
        c.px(rx, y, ib[0])
        for x in range(lx + 1, rx):
            rib = (x - lx) % 3
            if rib == 0:
                col = ib[2] if y < 8 else ib[1]
            elif rib == 1:
                col = st[5] if (y <= 6 and x < 18) else (st[4] if y <= 8 else st[3])
            else:
                col = ib[4] if y <= 6 else (ib[3] if y <= 8 else ib[2])
            c.px(x, y, col)
    # Slight alley rust stain on right canopy seam
    c.px(24, 8, br[2])
    c.px(24, 9, br[3])
    c.px(25, 9, rt[2])

    # Canopy front lip (y=11, x=0..29)
    c.hline(0, 29, 11, ib[0])
    c.hline(1, 28, 10, ib[3])
    c.hline(14, 26, 11, rd[2])  # subtle red clinic under-strip

    # --- Crimson Med-Cross Sign mounted on left-center canopy (x=4..12, y=3..10) ---
    c.rect(4, 3, 12, 10, mp[0])
    # Beveled white-steel octagonal sign casing
    c.rect(5, 4, 11, 9, cw[4])
    c.hline(5, 10, 4, wh[6])
    c.vline(5, 4, 8, wh[5])
    # Glowing crimson med-cross (center x=8, y=6..7)
    c.rect(7, 5, 9, 8, rd[3])
    c.rect(6, 6, 10, 7, rd[3])
    c.vline(8, 5, 8, rd[4])
    c.hline(6, 10, 6, rd[4])
    c.px(8, 6, pk[4])  # bright neon crimson core

    # --- Recessed Frosted Glass Bay & Heavy Clinic Jambs (y=12..21, x=1..29) ---
    c.rect(1, 12, 28, 29, ib[0])
    # Left armored clinic jamb (x=1..4)
    c.vline(1, 12, 29, ib[0])
    c.vline(2, 12, 28, st[4])
    c.vline(3, 12, 28, ib[3])
    c.vline(4, 12, 21, ib[1])
    # Bio-warning ticks on left jamb
    c.px(2, 15, rd[3])
    c.px(2, 17, yl[4])
    # Right jamb + 3D depth return (x=25..29)
    c.vline(25, 12, 21, ib[1])
    c.vline(26, 12, 28, ib[3])
    c.vline(27, 12, 28, ib[2])
    c.vline(28, 12, 29, ib[0])
    c.vline(29, 12, 28, kr[0])
    # Vertical steel conduit running down right pillar
    c.vline(26, 13, 20, st[4])
    c.px(26, 16, rt[3])

    # Recessed clinic window interior (x=5..24, y=12..21)
    c.rect(5, 12, 24, 21, gl[1])
    # Sterile coolwhite surgical ceiling strip (y=12..13)
    c.hline(5, 24, 12, cw[5])
    c.hline(7, 21, 12, wh[6])
    # Frosted upper & lower privacy bands on glass
    c.hline(5, 24, 13, gl[5])
    c.hline(5, 24, 20, gl[4])
    for fx in range(5, 24, 2):
        c.px(fx, 13, cw[4])
        c.px(fx + 1, 20, cw[3])

    # Left interior (x=6..14, y=14..19): Diagnostic ECG & Cyber-Spine Monitor
    c.rect(6, 14, 14, 19, gl[0])
    c.frame(6, 14, 14, 19, st[2])
    # Crimson ECG heartbeat waveform on left half
    c.px(7, 17, rd[3])
    c.px(8, 17, rd[4])
    c.px(9, 15, pk[4])
    c.px(9, 16, rd[4])
    c.px(10, 18, rd[3])
    c.px(11, 17, rd[4])
    # Cyan neural scan column on right half of monitor
    c.vline(12, 15, 18, gl[5])
    c.px(13, 16, tl[5])
    c.px(13, 18, gl[4])

    # Right interior (x=16..23, y=14..19): Overhead lamp, frosted pane & sterile instrument tray
    c.hline(17, 21, 14, wh[6])   # surgical lamp head
    c.hline(18, 20, 15, gl[6])
    # Frosted partition lattice glints
    c.px(15, 15, gl[4])
    c.px(15, 17, gl[4])
    # Stainless tray with scalpel glints, crimson blood/graft vial & teal anesthetic
    c.hline(16, 23, 19, cw[5])
    c.hline(16, 23, 18, st[4])
    c.vline(17, 17, 18, rd[4])   # crimson bio-vial
    c.vline(19, 17, 18, tl[4])   # anesthetic bottle
    c.px(21, 18, wh[6])          # chrome scalpel glint
    c.px(22, 18, cw[5])

    # --- Sterile Stainless Pass-Through Counter (y=21..23, x=1..28) ---
    c.hline(1, 28, 21, cw[5])
    c.hline(3, 19, 21, wh[6])
    c.hline(1, 28, 22, st[5])
    c.hline(1, 28, 23, ib[2])
    # Intercom box & sanitizer pump on right counter sill
    c.rect(22, 20, 24, 21, st[3])
    c.px(23, 20, rd[4])

    # --- Lower Bolted Clinic Bulkhead (y=24..29, x=2..28) ---
    c.rect(3, 24, 26, 28, st[2])
    # Crimson clinic stripe across upper kickplate
    c.hline(3, 26, 24, rd[2])
    c.hline(5, 18, 24, rd[3])
    # Bolted steel panels + central drainage louver
    c.rect(8, 26, 17, 28, ib[1])
    c.hline(9, 16, 26, st[3])
    c.hline(9, 16, 28, ib[0])
    # Corner rivets & rust drip at alley curb
    for rx in (4, 24):
        c.px(rx, 25, st[4])
        c.px(rx, 28, ib[1])
    c.px(21, 27, br[2])
    c.px(21, 28, rt[2])

    c.hline(1, 28, 29, ib[0])
    c.cast_ground_shadow(y_min=14, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-bay-ripperdoc")


# ---------------------------------------------------------------------------
# 4. cp-ogv2-in-med-supply-rack (48x48, 3x3)
# Tall 3/4 cyberpunk clinic medical supply shelving unit:
# Beveled sunlit steel top shelf with IV bottles, 3 deep shelves packed with
# labeled medkits, glowing cyan stim vials, sterile boxes & bio-containers + shadow.
# ---------------------------------------------------------------------------
def build_med_supply_rack() -> Path:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]
    ti = P["tile"]
    nv = P["navy"]
    kr = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gr = P["green"]

    # --- Main 3/4 Rack Chassis & 3D Right Side Depth (x=3..44, y=4..45) ---
    # Top sunlit beveled steel deck: y=4..15 (12px deep + IV bottles up to y=1 => 33% height!)
    c.rect(3, 4, 42, 15, cw[4])
    c.frame(3, 4, 42, 15, ti[1])
    # Top-left sunlit sheen across steel top plane
    c.rect(4, 5, 38, 12, cw[5])
    c.hline(4, 30, 5, wh[6])
    c.vline(4, 5, 13, wh[6])
    # Subtle recessed tray groove on top deck
    c.frame(5, 6, 40, 12, cw[3])
    c.rect(6, 7, 39, 11, cw[4])
    c.hline(6, 26, 7, cw[5])
    # Front beveled brow of top canopy (y=13..15)
    c.hline(3, 42, 13, wh[6])
    c.hline(3, 42, 14, st[4])
    c.hline(3, 42, 15, ti[1])
    # Glowing cyan clinic inventory strip on top brow
    c.hline(7, 20, 14, gl[5])
    c.hline(25, 38, 14, gl[5])
    c.px(22, 14, rd[4])

    # 3D Right-Side Depth Panel (x=42..44, y=5..44)
    c.rect(42, 5, 44, 44, ti[1])
    c.vline(43, 6, 43, st[2])
    c.vline(44, 6, 44, ti[0])
    # Slotted rack holes & vertical cyan power conduit on 3D side
    for sy in range(8, 42, 3):
        c.px(43, sy, ti[0])
    c.vline(42, 6, 43, st[3])

    # --- Items Standing on Top Sunlit Shelf (y=1..12) ---
    # 1) Left cluster (x=7..19): 3 Glass IV Bottles / Saline Carboys with bail loops & stoppers
    for bx, cap_c, liq_hi, liq_lo in (
        (7, rd[3], gl[6], gl[4]),
        (12, tl[3], tl[5], tl[3]),
        (17, gl[4], gl[6], gl[5]),
    ):
        # Bail loop & rubber stopper sticking above top edge (y=1..3)
        c.hline(bx + 1, bx + 2, 1, cw[5])
        c.rect(bx + 1, 2, bx + 2, 3, cap_c)
        # Glass bottle body (y=4..11)
        c.frame(bx, 4, bx + 3, 11, gl[2])
        c.rect(bx + 1, 4, bx + 2, 6, wh[6])     # air headspace + specular
        c.rect(bx + 1, 7, bx + 2, 10, liq_hi)   # glowing saline/plasma fluid
        c.px(bx + 2, 7, liq_lo)                 # graduation tick
        c.px(bx + 2, 9, liq_lo)                 # graduation tick
        # White medical label with tiny red mark
        c.hline(bx + 1, bx + 2, 8, wh[6])
        c.px(bx + 1, 8, rd[3])
        # Contact shadow on steel deck
        c.hline(bx + 1, bx + 4, 11, cw[2])

    # 2) Center (x=22..31, y=4..11): 3/4 Sterile Stainless Autoclave Case
    c.rect(22, 4, 31, 11, ti[1])
    c.rect(23, 5, 30, 7, wh[6])   # sunlit lid top
    c.rect(23, 8, 30, 10, cw[4])  # front face
    c.hline(23, 30, 8, st[3])
    c.rect(26, 6, 27, 7, rd[3])   # red cross badge on lid
    c.px(25, 9, gl[5])            # blue latch
    c.px(28, 9, gl[5])

    # 3) Right (x=34..40, y=2..11): Amber Antiseptic Jug & Chrome Canister
    c.rect(35, 2, 36, 3, cw[5])
    c.frame(34, 4, 38, 10, og[1])
    c.rect(35, 5, 37, 9, og[4])
    c.px(35, 5, yl[5])
    c.hline(35, 37, 7, wh[6])

    # --- Main Shelving Body (y=16..45, x=3..42) ---
    c.rect(3, 16, 41, 44, nv[0])

    # Vertical steel frame posts: left (x=3..5), center (x=22..23), right (x=40..41)
    for px0, px1, hi, sh in ((3, 5, cw[4], st[3]), (22, 23, st[4], st[2]), (40, 41, st[3], st[2])):
        c.rect(px0, 16, px1, 44, sh)
        c.vline(px0, 16, 44, hi)
    c.vline(3, 4, 45, ti[0])  # outer left steel-tinted outline

    # Helper to draw a deep 3/4 shelf floor & front beam
    def draw_shelf_deck(y_floor: int) -> None:
        # Visible 3/4 horizontal shelf surface inside bays
        c.hline(6, 21, y_floor - 2, ti[2])
        c.hline(6, 21, y_floor - 1, cw[3])
        c.hline(24, 39, y_floor - 2, ti[2])
        c.hline(24, 39, y_floor - 1, cw[3])
        # Front steel shelf beam (2px tall)
        c.hline(4, 41, y_floor, cw[5])
        c.hline(4, 41, y_floor + 1, st[2])
        # Barcode inventory tags on beam
        c.hline(10, 13, y_floor, wh[6])
        c.px(11, y_floor, rd[3])
        c.hline(30, 33, y_floor, yl[4])

    # --- SHELF 1 (y=16..24): Labeled Medkits + Glowing Cyan Stim Vials ---
    draw_shelf_deck(24)
    # Subtle LED under-shelf light strip at y=16
    c.hline(6, 21, 16, gl[4])
    c.hline(24, 39, 16, gl[5])

    # Left Bay (x=6..21): Two 3/4 Labeled White/Red Medkits
    for mx in (6, 14):
        c.rect(mx, 17, mx + 6, 23, ti[1])
        c.rect(mx + 1, 17, mx + 5, 18, wh[6])  # 3/4 sunlit top of medkit
        c.px(mx + 3, 17, rd[3])                # top handle
        c.rect(mx + 1, 19, mx + 5, 22, wh[4])  # front face
        # Crisp red cross on front
        c.vline(mx + 3, 19, 21, rd[4])
        c.hline(mx + 2, mx + 4, 20, rd[4])

    # Right Bay (x=24..39): Glowing Cyan Stim Vial Tray (6 vials!)
    c.rect(25, 21, 38, 23, st[2])  # chrome holder tray
    c.hline(25, 38, 21, cw[4])
    for vx in range(26, 38, 2):
        c.px(vx, 17, cw[5])         # silver crimp cap
        c.px(vx, 18, gl[6])         # bright cyan meniscus
        c.px(vx, 19, tl[5])         # glowing cyan-teal stim serum
        c.px(vx, 20, gl[5])

    # --- SHELF 2 (y=26..34): Stacked Sterile Boxes + Trauma/Bio Packs ---
    draw_shelf_deck(34)
    c.hline(6, 21, 26, gl[3])
    c.hline(24, 39, 26, gl[3])

    # Left Bay (x=6..21): Stacked 3/4 Sterile Surgical Cartons
    # Bottom wide box (x=6..14, y=30..33) + top box (x=7..13, y=27..29)
    c.rect(6, 30, 14, 33, ti[1])
    c.hline(7, 13, 30, wh[6])
    c.rect(7, 31, 13, 32, cw[4])
    c.hline(8, 12, 31, gl[5])  # sterile blue band
    # Stacked upper box
    c.rect(7, 27, 13, 29, ti[2])
    c.hline(8, 12, 27, wh[6])
    c.hline(8, 12, 28, tl[4])
    # Side vertical box (x=15..20, y=28..33)
    c.rect(15, 28, 20, 33, ti[1])
    c.hline(16, 19, 28, wh[6])
    c.rect(16, 29, 19, 32, cw[5])
    c.rect(17, 30, 18, 31, gl[4])

    # Right Bay (x=24..39): Crimson Trauma Case + Green/Cyan Bio-Cartridges
    c.rect(25, 28, 31, 33, rd[0])
    c.hline(26, 30, 28, rd[4])     # 3/4 top of crimson trauma case
    c.rect(26, 29, 30, 32, rd[3])
    c.hline(27, 29, 30, wh[6])     # white medic stripe
    # Bio-cartridge module (x=32..38, y=28..33)
    c.rect(32, 28, 38, 33, kr[2])
    c.hline(33, 37, 28, st[5])
    for cx in (33, 35, 37):
        c.px(cx, 30, gr[5])
        c.px(cx, 31, tl[4])

    # --- SHELF 3 (y=36..44): Cylindrical Bio-Containers & Cryo Bin ---
    draw_shelf_deck(44)

    # Left Bay (x=6..21): Two 3/4 Cylindrical Bio-Hazard Canisters
    for cx, body_hi, body_sh in ((7, tl[4], tl[2]), (14, st[5], st[3])):
        c.rect(cx, 37, cx + 5, 43, ti[0])
        c.hline(cx + 1, cx + 4, 37, wh[6])     # elliptical sunlit lid
        c.rect(cx + 1, 38, cx + 4, 42, body_sh)
        c.vline(cx + 1, 38, 42, body_hi)       # cylindrical highlight
        c.hline(cx + 1, cx + 4, 40, yl[4])     # bio-warning yellow band
        c.px(cx + 2, 40, kr[1])

    # Right Bay (x=24..39): 3/4 Cryo-Med Cooler Crate
    c.rect(25, 37, 38, 43, ti[0])
    c.rect(26, 37, 37, 38, cw[5])  # sunlit 3/4 lid
    c.hline(28, 35, 37, wh[6])
    c.rect(26, 39, 37, 42, ti[3])  # front blue-steel body
    c.rect(28, 40, 31, 41, gl[6])  # glowing cryo readout
    c.rect(34, 40, 36, 41, og[4])  # hazard tag

    # Reinforced leveling feet at y=45 (leaving recessed air gap between feet!)
    for fx0, fx1 in ((3, 6), (21, 24), (39, 43)):
        c.hline(fx0, fx1, 45, ti[0])
        c.hline(fx0 + 1, fx1 - 1, 45, st[2])

    c.cast_ground_shadow(y_min=18, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-med-supply-rack")


# ---------------------------------------------------------------------------
# 5. cp-ogv2-in-emp-weapon-locker (32x48, 2x3)
# Armored tactical EMP-shielded weapon locker in 3/4 view:
# Beveled dark-slate steel top with caution vents, reinforced glass/mesh
# locker doors revealing sleek rifles, ammo cases & amber keypad lock + shadow.
# ---------------------------------------------------------------------------
def build_emp_weapon_locker() -> Path:
    c = Canvas(32, 48)
    kw = P["kawara"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    nv = P["navy"]
    yl = P["yellow"]
    og = P["orange"]
    rt = P["rooftile"]
    ms = P["moss"]
    gr = P["green"]

    # --- Beveled 3/4 Dark-Slate Steel Top (y=2..16, 15px = 34% height!) ---
    # Chamfered armored top silhouette (not a boxy rectangle)
    c.hline(4, 25, 2, kr[0])
    c.hline(3, 26, 3, kr[1])
    c.rect(2, 4, 27, 15, kw[3])
    c.vline(2, 4, 44, kr[0])
    c.vline(28, 5, 44, kr[0])

    # Sunlit top-left slate sheen on roof plane (y=3..13, x=3..25)
    c.rect(3, 3, 25, 13, kw[4])
    c.hline(4, 22, 3, st[5])
    c.vline(3, 4, 12, st[5])
    c.rect(15, 8, 25, 13, kw[3])

    # Left Roof Detail: Stamped EMP Cooling Louver Vents (x=5..13, y=5..11)
    c.frame(5, 5, 13, 11, kr[2])
    for vy in (6, 8, 10):
        c.hline(6, 12, vy, kr[0])
        c.hline(6, 12, vy + 1, st[4])

    # Right Roof Detail: Copper Faraday/EMP Shielding Coil Module + Caution Frame (x=15..24, y=5..11)
    c.rect(15, 5, 24, 11, kr[1])
    # Caution yellow/slate corner ticks
    for cx in range(15, 24, 2):
        c.px(cx, 5, yl[4])
        c.px(cx + 1, 11, yl[3])
    # Copper induction coils inside top module
    for cx in (17, 19, 21, 23):
        c.vline(cx, 6, 10, og[4])
        c.px(cx, 6, yl[5])
        c.px(cx - 1, 8, rt[3])

    # Heavy Beveled Armored Front Brow (y=14..16, x=2..26)
    c.hline(3, 25, 14, st[5])  # sharp sunlit bevel crease
    c.hline(3, 25, 15, kw[2])
    c.hline(3, 25, 16, kr[0])
    # Glowing amber EMP-shield status strip on brow
    c.hline(9, 19, 15, og[4])
    c.hline(11, 16, 15, yl[5])
    c.px(5, 15, yl[4])
    c.px(23, 15, yl[4])

    # --- 3D Right Side Depth Wall (x=26..28, y=4..44) ---
    c.rect(26, 4, 27, 44, kr[2])
    c.vline(27, 5, 43, kr[1])
    # Copper EMP grounding busbar & side vents on right side plane
    c.vline(26, 7, 40, rt[3])
    for sy in (18, 20, 22, 34, 36):
        c.px(27, sy, kr[0])

    # --- Armored Front Double Doors (y=17..42, x=3..25) ---
    c.rect(3, 17, 25, 42, kw[2])
    c.vline(3, 17, 42, kw[4])   # sunlit left chassis edge
    c.vline(14, 17, 42, kr[0])  # center double-door seam
    c.vline(13, 17, 42, kw[3])
    c.vline(25, 17, 42, kr[1])

    # LEFT DOOR WINDOW (x=5..12, y=19..36): Reinforced Mesh/Glass + 2 Sleek Cyber-Rifles
    c.frame(5, 19, 12, 36, kr[0])
    c.rect(6, 20, 11, 35, nv[0])
    # Subtle cyan tactical backlight at top of rifle bay
    c.hline(6, 11, 20, gl[3])
    # Rifle 1 (x=6..8, y=21..34): long barrel, cyan optic scope, angled mag & buttstock
    c.px(7, 21, cw[5])          # flash suppressor muzzle
    c.vline(7, 22, 30, st[5])   # barrel & receiver
    c.vline(8, 25, 27, gl[5])   # glowing cyan optic scope
    c.px(6, 28, og[4])          # angled polymer magazine
    c.vline(7, 31, 34, kr[4])   # buttstock spine
    c.rect(6, 33, 7, 34, kr[3]) # buttstock heel
    # Rifle 2 (x=9..11, y=22..34): sleek tactical bullpup carbine
    c.px(10, 22, cw[5])         # muzzle
    c.vline(10, 23, 30, st[4])  # receiver
    c.px(11, 25, yl[4])         # amber holosight
    c.px(9, 27, gl[5])          # cyan power cell mag
    c.vline(10, 31, 34, kw[4])
    c.rect(10, 33, 11, 34, kw[3])
    # Subtle security mesh diagonal pixels across glass corners
    c.px(6, 21, gl[4])
    c.px(7, 22, gl[3])
    c.px(11, 33, gl[2])
    c.px(10, 34, gl[2])

    # RIGHT DOOR UPPER WINDOW (x=16..23, y=19..30): Stacked Tactical Ammo Cases & Energy Cells
    c.frame(16, 19, 23, 30, kr[0])
    c.rect(17, 20, 22, 29, nv[0])
    c.hline(17, 22, 25, st[3])  # interior shelf
    # Upper shelf: olive tactical ammo box + glowing cyan power mags
    c.rect(17, 22, 20, 24, ms[3])
    c.hline(17, 20, 22, ms[4])
    c.px(18, 23, yl[4])
    c.vline(21, 21, 24, gl[5])
    c.vline(22, 22, 24, gl[4])
    # Lower shelf: twin dark/amber heavy ordnance cases
    c.rect(17, 26, 19, 28, kr[3])
    c.hline(17, 19, 27, og[4])
    c.rect(20, 26, 22, 28, ms[2])
    c.px(21, 27, yl[5])

    # RIGHT DOOR AMBER KEYPAD LOCK & SPIN HANDLE (x=15..23, y=32..38)
    c.rect(16, 32, 22, 38, kr[0])
    c.rect(17, 33, 21, 34, yl[5])  # bright amber OLED readout
    c.px(17, 33, og[4])
    # 3x2 illuminated amber keypad buttons + green ready LED
    for kx in (17, 19, 21):
        c.px(kx, 36, og[4])
        c.px(kx, 37, yl[4])
    c.px(21, 35, gr[5])
    # Heavy chrome locking bar on left door beside keypad (x=11..12, y=33..36)
    c.vline(12, 33, 36, cw[4])

    # --- Lower Blast Plate, Caution Hazard Stripe & Armored Feet (y=39..45) ---
    c.rect(4, 39, 12, 41, kr[1])
    c.hline(5, 11, 39, st[3])
    c.hline(5, 11, 41, st[2])
    # Yellow/slate hazard stripe along bottom skirt (y=43, x=3..25)
    for hx in range(3, 26):
        c.px(hx, 43, yl[4] if (hx // 2) % 2 == 0 else kr[1])
    c.hline(2, 26, 44, kr[0])
    # Corner armored bolster feet at y=45 (recessed gap in middle)
    c.rect(2, 44, 6, 45, kr[1])
    c.px(3, 44, st[3])
    c.rect(22, 44, 27, 45, kr[0])
    c.px(23, 44, kw[2])

    c.cast_ground_shadow(y_min=18, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-emp-weapon-locker")


# ---------------------------------------------------------------------------
# 6. cp-ogv2-in-rusted-locker-pair (32x48, 2x3)
# Pair of weathered industrial olive-green & rust-streaked metal lockers in 3/4:
# Sunlit beveled steel roof with cardboard box resting on top, louvered vents,
# padlock & slightly ajar door + shadow.
# ---------------------------------------------------------------------------
def build_rusted_locker_pair() -> Path:
    c = Canvas(32, 48)
    ms = P["moss"]
    md = P["midori"]
    fs = P["flagstone"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    rt = P["rooftile"]
    br = P["brick"]
    sl = P["soil"]
    st = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gl = P["glass"]
    ik = P["ink"]

    # --- Sunlit Beveled Olive-Steel Roof (y=6..16, plus box y=1..12 => 35% top zone!) ---
    c.rect(2, 6, 27, 15, ms[3])
    c.frame(2, 6, 27, 15, ms[0])
    # Sunlit olive sheen on top surface
    c.rect(3, 7, 25, 13, ms[4])
    c.hline(3, 20, 7, ms[5])
    c.vline(3, 7, 14, ms[5])
    # Center locker seam across roof (x=14)
    c.vline(14, 7, 15, ms[1])
    # Rust patches along right-front roof corner
    c.rect(22, 12, 25, 14, rt[3])
    c.px(24, 13, br[2])
    c.px(21, 14, rt[4])
    # Front beveled roof lip (y=15..16)
    c.hline(3, 25, 15, ms[5])
    c.hline(19, 24, 15, rt[4])  # rusted lip section
    c.hline(2, 26, 16, ms[0])

    # --- 3/4 Cardboard Box Resting on Top of Left Locker (x=4..16, y=1..12) ---
    # Contact shadow of box on locker roof
    c.rect(6, 11, 18, 13, ms[1])
    # Box outline (cedar[0])
    c.frame(4, 1, 16, 11, cd[0])
    # Sunlit 3/4 top flaps of cardboard box (y=2..6, x=5..15)
    c.rect(5, 2, 15, 6, cd[5])
    c.hline(5, 14, 2, cd[6])
    # Packing tape strip across center of box flaps
    c.hline(5, 15, 4, cr[5])
    c.vline(10, 4, 8, cr[5])  # tape hanging slightly onto front face
    # Shaded front face of cardboard box (y=7..10, x=5..13)
    c.rect(5, 7, 13, 10, cd[3])
    c.hline(5, 13, 7, cd[4])
    # Shipping label with red mark on front
    c.rect(6, 8, 8, 9, wh[5])
    c.px(7, 8, rd[3])
    # Darker right 3D side of cardboard box (x=14..15, y=3..10)
    c.rect(14, 3, 15, 10, cd[2])
    c.vline(14, 2, 6, cd[4])

    # Small rusted red oil can sitting on right locker roof (x=20..22, y=8..12)
    c.px(21, 7, st[5])          # spout
    c.rect(20, 8, 22, 11, rd[2])
    c.px(20, 8, rd[4])
    c.px(21, 9, rd[3])
    c.hline(21, 23, 12, ms[1])  # tiny contact shadow

    # --- 3D Right Side Depth Wall of Locker Pair (x=26..28, y=7..43) ---
    c.rect(26, 7, 28, 43, ms[1])
    c.vline(27, 8, 42, fs[1])
    c.vline(28, 8, 43, ms[0])
    # Rust streaks on side wall
    c.vline(26, 15, 22, br[2])
    c.vline(27, 34, 41, sl[1])

    # --- Front Body of Locker Pair (y=17..43, x=2..25) ---
    c.rect(2, 17, 25, 43, ms[0])
    c.vline(2, 6, 45, ms[0])
    c.vline(3, 17, 42, ms[4])   # sunlit left outer frame
    c.vline(14, 17, 43, ms[0])  # center divider upright

    # === LEFT LOCKER (x=4..13, y=17..42): Closed + Padlocked + Rust Streaks ===
    c.rect(4, 17, 13, 42, ms[2])
    c.vline(4, 17, 42, ms[3])
    c.hline(4, 13, 17, ms[4])
    # Upper louvered vents (x=5..11, y=19..24)
    for vy in (19, 21, 23):
        c.hline(5, 11, vy, ms[0])
        c.hline(5, 11, vy + 1, ms[4])
    # Rust drip streaking down from left edge of vents
    c.vline(6, 24, 28, rt[3])
    c.px(6, 25, br[2])
    c.px(7, 26, rt[4])
    # Peeling faded number tag (x=7..10, y=26..27)
    c.rect(8, 26, 10, 27, cr[4])
    c.px(9, 26, og[3])
    # Recessed latch plate + bright brass PADLOCK (x=10..12, y=30..34)
    c.rect(10, 29, 12, 33, ms[0])
    c.px(11, 30, st[5])          # steel shackle
    c.rect(10, 31, 12, 33, yl[4])  # brass padlock body
    c.px(10, 31, yl[5])
    c.px(11, 32, yl[2])          # keyhole
    # Lower louvered vents (x=5..11, y=36..39)
    for vy in (36, 38):
        c.hline(5, 11, vy, ms[0])
        c.hline(5, 11, vy + 1, ms[3])
    # Heavy rust corrosion along bottom of left door
    c.hline(4, 12, 41, br[2])
    c.hline(5, 10, 42, rt[2])
    c.px(8, 40, rt[3])

    # === RIGHT LOCKER (x=15..25, y=17..43): Slightly Ajar Door! ===
    # Hinged on right (x=24..25), left edge swings 1px forward/down, revealing
    # a 2px dark interior gap at x=15..16 with hung orange work-vest & cyan cable!
    c.rect(15, 18, 16, 42, ik[0])
    # Glimpse inside ajar locker: orange hi-vis jacket + cyan tool cord
    c.vline(15, 23, 28, og[3])
    c.px(16, 24, og[4])
    c.vline(15, 31, 34, gl[4])
    c.px(16, 32, gl[5])

    # Swung-out ajar door panel (x=17..24, y=18..43, protruding 1px lower at bottom!)
    c.rect(17, 18, 24, 43, ms[2])
    c.vline(17, 18, 43, ms[4])   # sunlit leading edge of ajar door!
    c.hline(17, 24, 18, ms[4])
    c.vline(24, 18, 42, ms[1])
    # Upper louvered vents on ajar door (x=18..23, y=20..25)
    for vy in (20, 22, 24):
        c.hline(18, 23, vy, ms[0])
        c.hline(18, 23, vy + 1, ms[3])
    # Unlatched chrome handle on leading edge (x=17..18, y=30..33)
    c.vline(18, 30, 32, st[5])
    c.px(18, 33, ms[0])
    # Rust streaks from upper hinge & mid dent
    c.vline(23, 25, 31, br[2])
    c.px(22, 28, rt[3])
    c.hline(19, 21, 34, md[5])   # scratch highlight on dented olive metal
    # Lower louvered vents on ajar door (x=18..23, y=37..40)
    for vy in (37, 39):
        c.hline(18, 23, vy, ms[0])
        c.hline(18, 23, vy + 1, ms[3])
    # Rusted bottom edge of ajar door
    c.hline(17, 24, 42, rt[3])
    c.hline(17, 24, 43, br[1])

    # --- Angle-Iron Legs at y=44..45 (with open shadow gap beneath cabinet) ---
    for lx0, lx1 in ((2, 4), (13, 15), (24, 27)):
        c.rect(lx0, 44, lx1, 45, sl[0])
        c.px(lx0, 44, rt[2])
        c.px(lx0 + 1, 44, st[2])

    c.cast_ground_shadow(y_min=18, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-rusted-locker-pair")


def main() -> None:
    built = [
        build_bay_cyber_tech(),
        build_bay_konbini(),
        build_bay_ripperdoc(),
        build_med_supply_rack(),
        build_emp_weapon_locker(),
        build_rusted_locker_pair(),
    ]
    for p in built:
        print(f"Wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
