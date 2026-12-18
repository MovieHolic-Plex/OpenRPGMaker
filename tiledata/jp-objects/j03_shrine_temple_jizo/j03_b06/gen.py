#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Shrine & Temple Objects — J03 (j03_shrine_temple_jizo), Batch j03_b06
(불교 사찰 お寺: 상향로·범종·청동 대불·관음보살·5층석탑·경전 제단·촛불대·츠이지베이·시시오도시·연꽃등롱 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j03-incense-burner (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_incense_burner() -> None:
    """
    Ornate weathered bronze Japanese Buddhist temple cauldron incense burner (jokoro)
    with 3/4 elliptical glowing ash bed, burning incense sticks, lion-ear handles,
    tripod legs on a stepped granite pedestal, and curling pale incense smoke.
    """
    cv = Canvas(32, 32)
    md = P["midori"]
    tl = P["teal"]
    kr = P["kuro"]
    ch = P["cha"]
    st = P["stone"]
    ib = P["ibushi"]
    cm = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    ms = P["moss"]

    # 1. Bottom-right cast contact shadow (opaque dark slate)
    cv.ellipse_fill(17.5, 28.5, 11.5, 2.6, kr[1])
    cv.hline(8, 28, 30, kr[1])

    # 2. Stepped octagonal/rectangular granite plinth (y=23..29)
    # 3/4 stone top surface (y=23..25)
    cv.rect(6, 23, 25, 25, st[4])
    cv.hline(7, 24, 22, st[3])
    cv.hline(7, 23, 23, st[5])
    cv.hline(6, 25, 25, st[6])
    # Stone vertical front & bevels (y=26..29)
    cv.rect(5, 26, 26, 28, st[2])
    cv.hline(6, 25, 29, st[0])
    cv.vline(5, 24, 28, st[1])
    cv.vline(26, 24, 28, st[0])
    # Carved stone joints & moss flecks
    for jx in (11, 16, 21):
        cv.vline(jx, 26, 28, st[1])
    cv.set(7, 27, ms[2])
    cv.set(8, 28, ms[3])
    cv.set(23, 28, ms[2])
    # Shadow cast by cauldron onto stone top
    cv.ellipse_fill(16.0, 24.2, 7.2, 1.4, st[2])

    # 3. Three curved bronze lion-paw tripod legs (3/4 depth offset: left/right higher, center-front lower)
    # Back-left & side-left leg (x=8..10, y=20..24)
    cv.rect(8, 20, 10, 24, md[2])
    cv.vline(8, 20, 24, md[4])
    cv.vline(10, 20, 24, md[0])
    cv.hline(7, 10, 24, ch[3])
    # Side-right leg (x=21..23, y=20..24)
    cv.rect(21, 20, 23, 24, md[1])
    cv.vline(21, 20, 24, md[3])
    cv.vline(23, 20, 24, md[0])
    cv.hline(21, 24, 24, ch[2])
    # Center-front prominent paw leg (x=14..17, y=21..26 — shifted down for 3/4 depth!)
    cv.rect(14, 21, 17, 25, md[2])
    cv.vline(14, 21, 25, md[5])
    cv.vline(15, 21, 25, md[3])
    cv.vline(17, 21, 25, md[0])
    cv.hline(14, 17, 25, ch[4])
    cv.hline(14, 17, 26, md[0])

    # 4. Ornate bronze cauldron belly (x=6..25, y=12..21)
    for y in range(12, 22):
        dy = y - 16.0
        half_w = int(round(10.2 - 0.16 * (dy * dy)))
        x0, x1 = 16 - half_w, 15 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 21:
                c = md[0]
            elif x <= x0 + 2:
                c = md[5] if y <= 17 else md[4]
            elif x <= x0 + 5:
                c = tl[3] if (x + y) % 3 == 0 else md[4]
            elif x >= x1 - 2:
                c = md[1]
            elif x >= x1 - 5:
                c = md[2]
            else:
                c = md[3]
            cv.set(x, y, c)

    # Temple relief band & gilded medallion on cauldron front (y=16..19)
    cv.hline(8, 23, 16, ch[2])
    cv.hline(8, 23, 19, md[1])
    # Central temple crest relief (golden-bronze dharma wheel / lotus)
    cv.rect(14, 17, 17, 18, ch[5])
    cv.set(14, 17, yl[4])
    cv.set(17, 18, ch[2])
    for rx in (10, 12, 19, 21):
        cv.set(rx, 17, tl[4])
        cv.set(rx, 18, md[1])

    # Sculpted bronze lion-ear handles + hanging rings on left (x=3..6) and right (x=25..28)
    # Left handle
    cv.rect(3, 13, 5, 16, md[3])
    cv.set(3, 13, md[5])
    cv.set(4, 13, ch[5])
    cv.set(3, 16, md[0])
    cv.vline(3, 17, 18, ch[4])
    cv.set(4, 18, ch[2])
    # Right handle
    cv.rect(26, 13, 28, 16, md[1])
    cv.set(27, 13, ch[4])
    cv.set(28, 14, md[2])
    cv.set(28, 16, md[0])
    cv.vline(28, 17, 18, ch[3])
    cv.set(27, 18, md[0])

    # 5. Wide 3/4 elliptical cauldron mouth rim & glowing incense ash bed (y=9..15)
    cv.ellipse_fill(15.5, 12.2, 10.2, 3.2, md[0])
    cv.ellipse_fill(15.5, 12.2, 9.3, 2.5, ch[4])
    # Rim highlight along front & top-left lip
    for x in range(7, 25):
        cv.set(x, 15 if 11 <= x <= 20 else 14, ch[5] if x < 19 else ch[3])
    # Warm pale ash bed inside ellipse (4px vertical depth visible!)
    cv.ellipse_fill(15.5, 12.1, 8.0, 1.9, st[5])
    cv.ellipse_fill(15.0, 12.0, 6.2, 1.3, cm[4])
    cv.hline(11, 19, 12, st[6])

    # 6. Upright planted incense bundle & glowing embers in the ash bed
    sticks = [
        (12, 9, 11, rd[3], og[4]),
        (14, 8, 12, ms[3], yl[5]),
        (15, 7, 12, rd[4], yl[5]),
        (16, 8, 12, rd[3], og[5]),
        (17, 9, 12, ms[2], yl[4]),
        (19, 9, 11, rd[2], og[4]),
    ]
    for sx, y_top, y_bot, c_body, c_tip in sticks:
        cv.vline(sx, y_top + 1, y_bot, c_body)
        cv.set(sx, y_top, c_tip)
    # Warm ember glow in center ash
    cv.set(15, 11, og[4])
    cv.set(16, 11, rd[3])

    # 7. Curling pale incense smoke (pure binary alpha, delicate intertwined S-ribbons y=1..8)
    smoke_pts = [
        # Main central-left ribbon
        (15, 6, cw[4]), (14, 6, cw[3]),
        (13, 5, wh[5]), (14, 5, cw[4]),
        (13, 4, wh[6]), (12, 4, cw[3]),
        (14, 3, wh[6]), (15, 3, cw[4]),
        (16, 2, wh[5]), (17, 2, cw[3]),
        (15, 1, cw[4]), (16, 1, wh[6]),
        # Secondary wisps right & left
        (18, 7, cw[3]), (19, 6, cw[4]), (18, 5, wh[5]), (19, 4, cw[3]),
        (11, 7, cw[3]), (11, 6, cw[4]), (12, 2, cw[3]),
    ]
    for sx, sy, sc in smoke_pts:
        cv.set(sx, sy, sc)

    cv.save("jp-j03-incense-burner")


# ---------------------------------------------------------------------------
# 2. jp-j03-temple-bell-shoro (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------

def gen_temple_bell_shoro() -> None:
    """
    Traditional Japanese Buddhist temple timber belfry pavilion (Shoro, 48x48, Class A)
    with deep 3/4 dark kawara tiled hip-and-gable roof, sturdy cedar columns on a stone
    podium, suspended patinated green-bronze Bonsho bell, and wooden striking beam (shumoku).
    """
    cv = Canvas(48, 48)
    kw = P["kawara"]
    ib = P["ibushi"]
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    md = P["midori"]
    tl = P["teal"]
    st = P["stone"]
    sw = P["straw"]
    yl = P["yellow"]
    ms = P["moss"]

    # 1. Bottom-right cast contact shadow
    cv.rect(7, 45, 45, 46, kr[1])
    cv.rect(43, 39, 45, 45, kr[1])

    # 2. Raised stone foundation podium (Kidan, x=4..43, y=36..45)
    # 3/4 top stone deck surface (5px deep: y=36..40!)
    cv.rect(5, 36, 42, 40, ib[5])
    cv.hline(5, 42, 35, ib[2])
    cv.hline(6, 41, 36, ib[4])
    # Stone slab grid lines on top deck
    for gx in (13, 21, 27, 35):
        cv.vline(gx, 36, 40, ib[4])
    cv.hline(5, 42, 38, ib[4])
    # Crisp 1px front stone coping highlight (y=40)
    cv.hline(4, 43, 40, ib[6])
    # Vertical ashlar granite podium front (y=41..45)
    cv.rect(4, 41, 43, 44, st[2])
    cv.hline(4, 43, 41, st[1])
    cv.hline(4, 43, 45, st[0])
    cv.vline(4, 36, 45, st[0])
    cv.vline(43, 36, 45, st[0])
    for jx in (10, 17, 30, 37):
        cv.vline(jx, 41, 44, st[1])
    for mx, my in [(6, 43), (7, 44), (15, 44), (39, 43), (40, 44)]:
        cv.set(mx, my, ms[2])

    # Front central 2-step stone approach stairs (x=19..28, y=40..46)
    cv.rect(19, 40, 28, 45, ib[3])
    cv.hline(20, 27, 40, ib[6])
    cv.hline(20, 27, 41, ib[2])
    cv.hline(20, 27, 43, ib[6])
    cv.hline(20, 27, 44, ib[2])
    cv.hline(19, 28, 46, st[0])
    cv.vline(19, 40, 45, st[0])
    cv.vline(28, 40, 45, st[0])

    # Bell cast shadow oval on the stone deck
    cv.ellipse_fill(23.5, 38.2, 5.5, 1.4, ib[2])

    # 3. Back pair of timber pillars & open sanctuary backdrop (3/4 depth)
    for bx in (11, 34):
        cv.rect(bx, 18, bx + 2, 37, dw[2])
        cv.vline(bx, 18, 37, dw[3])
        cv.vline(bx + 2, 18, 37, dw[0])
        # Stone pillar base pad (soseki)
        cv.hline(bx - 1, bx + 3, 37, st[1])
    # Low back timber tie-rail
    cv.hline(13, 34, 34, dw[1])
    cv.hline(13, 34, 35, dw[0])

    # 4. Suspended massive patinated green-bronze Bonsho temple bell (x=18..29, y=18..35)
    # Ryuzu dragon-head suspension hook (x=22..25, y=18..20)
    cv.rect(22, 18, 25, 20, md[2])
    cv.set(22, 19, yl[3])
    cv.set(23, 18, md[5])
    cv.set(25, 19, md[0])

    # Domed crown shoulder (kasa-gata, x=19..28, y=21..22)
    cv.hline(20, 27, 21, md[4])
    cv.set(20, 21, md[0])
    cv.set(27, 21, md[0])
    cv.hline(19, 28, 22, md[3])
    cv.set(20, 22, md[5])
    cv.set(19, 22, md[0])
    cv.set(28, 22, md[0])

    # Main cylindrical/flared bronze bell body (y=23..33)
    for y in range(23, 34):
        flare = 1 if y >= 31 else 0
        x0, x1 = 19 - flare, 28 + flare
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = md[0]
            elif x == x0 + 1:
                c = md[5] if y < 31 else md[6]
            elif x <= x0 + 3:
                c = tl[3] if y % 2 == 0 else md[4]
            elif x >= x1 - 1:
                c = md[1]
            elif x >= x1 - 3:
                c = md[2]
            else:
                c = md[3]
            cv.set(x, y, c)

    # Raised kesadai lattice bands on the bronze bell
    cv.hline(20, 27, 23, md[2])
    cv.hline(20, 27, 27, md[5])
    cv.hline(20, 27, 28, md[1])
    cv.hline(19, 28, 32, md[5])
    cv.vline(23, 23, 32, md[4])
    cv.vline(24, 23, 32, md[1])

    # Traditional studded chi (nipple bosses) in upper bell panels (y=24..26)
    for cy in (24, 26):
        for cx in (21, 22, 25, 26):
            cv.set(cx, cy, md[6] if cx < 24 else md[4])

    # Golden-bronze lotus striking medallion (tsuki-za) facing the wooden beam on right!
    cv.rect(26, 29, 27, 30, yl[4])
    cv.set(26, 29, yl[5])
    cv.set(27, 30, yl[2])

    # Thick lower bell rim (komazume) & dark 3/4 interior hollow glimpse (y=33..35)
    cv.hline(18, 29, 33, md[5])
    cv.set(18, 33, md[0])
    cv.set(29, 33, md[0])
    cv.hline(18, 29, 34, md[0])
    cv.hline(20, 27, 34, kr[0])
    cv.hline(21, 26, 35, md[0])

    # 5. Front sturdy keyaki/cedar belfry columns (strictly parallel vertical! x=7..10 and x=37..40)
    for fx in (7, 37):
        cv.rect(fx, 18, fx + 3, 39, wd[3])
        cv.vline(fx, 18, 39, dw[0])
        cv.vline(fx + 1, 18, 39, cd[4])
        cv.vline(fx + 2, 18, 39, wd[3])
        cv.vline(fx + 3, 18, 39, dw[0])
        # Bronze/black iron column collar shoe & stone plinth pad
        cv.hline(fx + 1, fx + 2, 37, kr[3])
        cv.hline(fx + 1, fx + 2, 38, kr[1])
        cv.hline(fx, fx + 3, 39, st[2])
        cv.hline(fx, fx + 3, 40, st[0])

    # 6. Suspended horizontal wooden striking log (Shumoku, x=28..42, y=28..30)
    # Twin suspension ropes hanging cleanly from interior ceiling eaves (x=31 and x=35)
    for rx in (31, 35):
        cv.vline(rx, 19, 27, sw[3])
    # Heavy cedar striking beam poised right next to bell's tsuki-za medallion (passing in front of right pillar)
    cv.rect(28, 28, 42, 30, cd[3])
    cv.hline(28, 42, 28, cd[5])
    cv.hline(28, 42, 30, wd[1])
    # Flat striking face on left end (x=28) & dark end-grain cap on right (x=42)
    cv.vline(28, 28, 30, sw[5])
    cv.vline(42, 28, 30, dw[1])
    # Rope bindings around beam
    for rx in (31, 35):
        cv.vline(rx, 28, 30, sw[4])
        cv.set(rx, 30, sw[2])

    # 7. Under-eave bracket complex (tokyō) & cross-beam (kōryō, y=16..19)
    cv.rect(6, 16, 41, 18, dw[1])
    cv.hline(7, 40, 18, wd[2])
    cv.hline(10, 37, 19, dw[0])
    # Stepped cedar bracket blocks above pillars
    for px in (7, 12, 22, 33, 37):
        cv.rect(px, 16, px + 3, 17, cd[3])
        cv.hline(px, px + 3, 16, dw[2])

    # 8. Grand 3/4 Dark Kawara Tiled Irimoya (Hip-and-Gable) Roof (y=2..16, 14px deep!)
    # Main roof slope silhouette (x widens gracefully from ridge x=13..34 at y=4 to eaves x=2..45 at y=15)
    for y in range(4, 16):
        t = (y - 4) / 11.0
        half_span = int(round(11 + t * 11))
        # Upturned sori wing flare near bottom eaves
        if y >= 13:
            half_span += (y - 12)
        x0 = max(1, 24 - half_span)
        x1 = min(46, 23 + half_span)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = kw[0]
            else:
                # Vertical ribbed marugawara tiles every 3px
                rib = (x - 2) % 3 == 0
                if y <= 6:
                    c = kw[4] if rib else kw[2]
                elif y <= 11:
                    c = kw[5] if rib else kw[3]
                else:
                    c = ib[5] if rib else kw[2]
                # Top-left sunlight gradient
                if x > 30 and not rib:
                    c = kw[1] if y > 9 else kw[2]
            cv.set(x, y, c)

    # Diagonal hip ridges (kudari-mune) radiating from gable ends to eave corners
    cv.line(13, 5, 3, 14, ib[5])
    cv.line(14, 5, 4, 14, kw[1])
    cv.line(34, 5, 44, 14, ib[4])
    cv.line(33, 5, 43, 14, kw[0])

    # Small recessed central irimoya gable accent (chidori-hafu style ridge shadow)
    cv.hline(14, 33, 5, kw[1])

    # Main horizontal stacked tile ridge (Ōmune, x=12..35, y=2..4) + sculpted Onigawara demon tiles
    cv.rect(13, 3, 34, 4, ib[4])
    cv.hline(13, 34, 2, kw[0])
    cv.hline(14, 33, 3, ib[6])
    # Onigawara ridge-end finials (x=11..13 and x=34..36, y=1..4)
    for ox in (11, 35):
        cv.rect(ox, 2, ox + 1, 4, ib[5])
        cv.set(ox, 1, kw[0])
        cv.set(ox + 1, 1, ib[6])
        cv.set(ox, 2, ib[7])

    # Crisp curved eave drip line (nokimarugawara round end-tiles at y=15..16 with upturned corners)
    for x in range(1, 47):
        sori_y = 14 if (x <= 3 or x >= 44) else (15 if (x <= 6 or x >= 41) else 16)
        cv.set(x, sori_y, ib[6] if x % 2 == 0 else kw[1])
        cv.set(x, sori_y - 1, kw[0] if x in (1, 46) else cv.get(x, sori_y - 1))
        if 4 <= x <= 43:
            cv.set(x, sori_y + 1, kw[0])

    cv.save("jp-j03-temple-bell-shoro")


# ---------------------------------------------------------------------------
# 3. jp-j03-daibutsu-bronze (48x48, 3x3, Class C)
# ---------------------------------------------------------------------------

def gen_daibutsu_bronze() -> None:
    """
    Serene patinated teal-bronze Kamakura-style seated Great Buddha statue (Daibutsu, 48x48)
    in dhyana meditation resting peacefully atop a sculpted granite lotus pedestal.
    """
    cv = Canvas(48, 48)
    md = P["midori"]
    tl = P["teal"]
    kr = P["kuro"]
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    yl = P["yellow"]
    ch = P["cha"]

    # 1. Bottom-right cast contact shadow
    cv.ellipse_fill(25.0, 44.5, 20.0, 2.5, kr[1])
    cv.hline(8, 44, 46, kr[1])

    # 2. Stepped granite foundation plinth (x=5..42, y=39..45)
    # 3/4 granite top terrace (y=39..41)
    cv.rect(6, 39, 41, 41, st[4])
    cv.hline(7, 40, 39, st[5])
    cv.hline(5, 42, 41, st[6])
    # Vertical carved granite masonry front (y=42..45)
    cv.rect(5, 42, 42, 44, st[2])
    cv.hline(5, 42, 45, st[0])
    cv.vline(5, 40, 45, st[0])
    cv.vline(42, 40, 45, st[0])
    for jx in (12, 20, 28, 35):
        cv.vline(jx, 42, 44, st[1])
    for mx, my in [(7, 44), (8, 44), (19, 43), (37, 44), (38, 43)]:
        cv.set(mx, my, ms[3] if mx % 2 == 0 else ms[2])

    # 3. Sculpted granite double-lotus pedestal (Rengeza, x=8..39, y=33..40)
    cv.ellipse_fill(23.5, 37.0, 15.8, 3.6, st[0])
    cv.ellipse_fill(23.5, 36.8, 14.8, 3.0, ib[3])
    # Upturned carved stone lotus petals around front perimeter (7 distinct overlapping petals!)
    petal_centers = [11, 15, 19, 24, 28, 32, 36]
    for idx, px in enumerate(petal_centers):
        py = 36 if idx in (0, 6) else (37 if idx in (1, 5) else 38)
        for dx in range(-2, 3):
            for dy in range(-2, 2):
                if abs(dx) == 2 and dy == -2:
                    continue
                col = ib[6] if (dx <= 0 and dy <= -1) else (ib[5] if dx <= 0 else ib[3])
                if dy == 1 or abs(dx) == 2:
                    col = st[1]
                cv.set(px + dx, py + dy, col)
        # Crisp lotus tip catchlight
        cv.set(px, py - 2, st[6])
        if idx in (1, 4):
            cv.set(px - 1, py + 1, ms[2])

    # 4. Seated Great Buddha — Broad Crossed Lotus-Posture Legs & Lap (x=9..38, y=26..35)
    # Monumental knee-to-knee base (30px wide)
    for y in range(26, 36):
        dy = y - 31.0
        half_w = int(round(14.8 - 0.22 * (dy * dy)))
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 35:
                c = md[0]
            elif x <= x0 + 3:
                c = md[5] if y <= 31 else md[4]
            elif x <= 20:
                c = tl[3] if (x + y) % 4 == 0 else md[4]
            elif x >= x1 - 2:
                c = md[1]
            elif x >= 29:
                c = md[2]
            else:
                c = md[3]
            cv.set(x, y, c)

    # Sculpted bronze robe folds sweeping across both knees & ankles
    cv.line(11, 29, 19, 33, md[1])
    cv.line(11, 28, 19, 32, md[5])
    cv.line(13, 32, 23, 34, md[1])
    cv.line(36, 29, 28, 33, md[0])
    cv.line(36, 28, 28, 32, md[3])
    cv.line(24, 34, 34, 32, md[1])

    # 5. Torso & Draped Monastic Robes (Kesa, x=12..35, y=16..28)
    for y in range(16, 29):
        # Rounded broad meditative shoulders widening smoothly from neck
        if y == 16:
            half_w = 6.5
        elif y <= 19:
            half_w = 8.5 + (y - 17) * 1.4
        else:
            half_w = 11.8 + math.sin((y - 19) / 9.0 * math.pi) * 1.4
        hw = int(round(half_w))
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = md[0]
            elif x <= x0 + 2:
                c = md[6] if y <= 20 else md[5]
            elif x <= 21:
                c = tl[4] if (x * 2 + y) % 5 == 0 else md[4]
            elif x >= x1 - 2:
                c = md[1]
            elif x >= 27:
                c = md[2]
            else:
                c = md[3]
            cv.set(x, y, c)

    # Open serene bronze chest V-neckline & collar folds (x=21..26, y=16..21)
    cv.rect(22, 16, 25, 20, md[4])
    cv.vline(22, 17, 20, md[5])
    cv.line(19, 16, 22, 21, md[1])
    cv.line(20, 16, 23, 21, tl[4])
    cv.line(28, 16, 25, 21, md[0])
    cv.line(27, 16, 24, 21, md[3])

    # Flowing U-shaped & diagonal robe drapery folds on arms & torso
    for fy in (19, 22, 25):
        cv.line(14, fy, 18, fy + 2, md[1])
        cv.line(14, fy - 1, 18, fy + 1, tl[4])
        cv.line(33, fy, 29, fy + 2, md[0])

    # Serene patinated-bronze hands resting in lap in Amida Dhyana-mudra (x=20..27, y=26..29)
    cv.rect(20, 27, 27, 29, md[2])
    cv.hline(21, 26, 26, md[1])
    cv.hline(20, 26, 27, md[5])
    cv.hline(21, 26, 28, tl[4])
    # Touching thumbs forming sacred meditation oval
    cv.set(23, 26, md[6])
    cv.set(24, 26, md[5])
    cv.hline(21, 26, 29, md[0])

    # 6. Head of the Great Buddha (x=17..30, y=3..15)
    # Top ushnisha (nikkei cranial protuberance, x=21..26, y=3..5)
    cv.rect(21, 3, 26, 5, tl[1])
    cv.hline(22, 25, 3, md[0])
    cv.set(21, 4, tl[3])
    cv.set(22, 4, md[4])

    # Snail-shell curl hair cap (rahotsu, x=18..29, y=5..9)
    for y in range(5, 10):
        hw = 5 if y == 5 else 6
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 5 and (x <= 19 or x >= 28)):
                c = md[0]
            else:
                # Textured spiral curls in deep teal-slate
                curl = (x + y) % 2 == 0
                if x < 23:
                    c = tl[2] if curl else kr[2]
                else:
                    c = kr[1] if curl else md[0]
            cv.set(x, y, c)

    # Compassionate elongated earlobes (x=17..18 and x=29..30, y=9..15)
    cv.rect(17, 9, 18, 15, md[4])
    cv.vline(17, 9, 15, md[0])
    cv.set(18, 14, md[5])
    cv.rect(29, 9, 30, 15, md[2])
    cv.vline(30, 9, 15, md[0])

    # Serene meditative bronze face (x=19..28, y=8..15)
    for y in range(8, 16):
        x0 = 20 if y == 15 else 19
        x1 = 27 if y == 15 else 28
        for x in range(x0, x1 + 1):
            if x <= 21:
                c = md[5]
            elif x <= 25:
                c = md[4]
            else:
                c = md[2]
            cv.set(x, y, c)
    # Soft arched hairline
    cv.hline(20, 27, 8, tl[1])
    # Golden urna wisdom dot on forehead
    cv.set(23, 9, yl[4])
    cv.set(24, 9, md[6])
    # Half-closed downward-gazing meditative eyes (y=11)
    cv.hline(20, 22, 11, md[1])
    cv.hline(25, 27, 11, md[0])
    # Gentle nose bridge & nostrils
    cv.vline(23, 10, 12, md[6])
    cv.set(24, 12, md[2])
    # Peaceful slight smile (y=13) & crisp sculpted chin shadow separating head from chest (y=15..16)
    cv.hline(22, 25, 13, md[1])
    cv.hline(20, 27, 15, md[1])
    cv.hline(21, 26, 16, md[0])
    cv.set(19, 14, md[1])
    cv.set(28, 14, md[0])

    cv.save("jp-j03-daibutsu-bronze")


# ---------------------------------------------------------------------------
# 4. jp-j03-kannon-statue (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_kannon_statue() -> None:
    """
    Graceful mossy pale-stone standing Kannon Bodhisattva statue (32x48)
    with boat-shaped stone mandorla halo on a carved lotus plinth, flanked by floral offerings.
    """
    cv = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["stone"]
    ib = P["ibushi"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    pk = P["pink"]
    yl = P["yellow"]
    tl = P["teal"]

    # 1. Cast contact shadow
    cv.ellipse_fill(17.0, 44.5, 12.0, 2.2, kr[1])
    cv.hline(6, 28, 46, kr[1])

    # 2. Stepped granite pedestal base (x=5..26, y=38..45)
    # 3/4 stone top slab (y=38..40)
    cv.rect(6, 38, 25, 40, st[5])
    cv.hline(6, 25, 40, st[6])
    # Carved pedestal front (y=41..45)
    cv.rect(5, 41, 26, 44, st[2])
    cv.rect(8, 42, 23, 43, st[3])
    cv.hline(5, 26, 45, st[0])
    cv.vline(5, 39, 45, st[0])
    cv.vline(26, 39, 45, st[0])
    # Soft green moss patches on base
    for mx, my, mc in [
        (6, 39, ms[3]), (7, 40, ms[4]), (6, 43, ms[2]), (7, 44, ms[3]),
        (23, 44, ms[2]), (24, 43, ms[3]), (15, 44, ms[2]),
    ]:
        cv.set(mx, my, mc)

    # 3. Carved pale-stone lotus plinth (Renge-dai, x=8..23, y=33..38)
    cv.ellipse_fill(15.5, 35.8, 7.6, 2.6, st[1])
    cv.ellipse_fill(15.5, 35.4, 6.8, 2.0, st[5])
    for px in (10, 13, 16, 19, 21):
        cv.set(px, 36, wh[5])
        cv.set(px, 37, st[3])
        cv.set(px - 1, 37, st[2])
    cv.hline(11, 20, 34, wh[4])

    # 4. Boat-shaped stone halo mandorla (Funagata-kohai, x=7..24, y=2..31)
    for y in range(2, 32):
        if y <= 14:
            # Pointed ogival flame-arch top
            t = (y - 2) / 12.0
            hw = int(round(1.0 + math.sin(t * math.pi * 0.5) * 7.6))
        else:
            # Gentle taper down toward lotus waist
            t = (y - 14) / 17.0
            hw = int(round(8.6 - t * 3.0))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 2):
                c = st[1]
            elif x == x0 + 1:
                c = wh[4] if y < 18 else st[5]
            elif x == x1 - 1:
                c = st[2]
            else:
                c = st[4] if x <= 16 else st[3]
            cv.set(x, y, c)

    # Carved circular inner head-halo ring inside mandorla (cx=15.5, cy=11.0)
    for y in range(6, 17):
        for x in range(10, 22):
            d = math.hypot(x - 15.5, y - 11.0)
            if 4.2 <= d <= 5.1:
                cv.set(x, y, st[2] if x > 15 else wh[4])

    # Delicate green moss hugging upper edges of weathered stone halo
    for mx, my, mc in [
        (13, 4, ms[3]), (12, 5, ms[4]), (10, 8, ms[3]), (9, 9, ms[2]),
        (8, 12, ms[3]), (21, 7, ms[2]), (22, 9, ms[3]), (23, 13, ms[2]),
    ]:
        cv.set(mx, my, mc)

    # 5. Graceful standing pale-stone Kannon figure (x=11..20, y=5..34)
    # High Bodhisattva chignon crown (Hōkan, x=14..17, y=5..8)
    cv.rect(14, 5, 17, 7, st[3])
    cv.hline(14, 17, 8, st[3])  # Gentle carved stone hairline
    cv.set(14, 6, wh[5])
    cv.set(15, 5, wh[6])
    cv.set(16, 6, wh[4])
    cv.set(15, 6, yl[3])  # Tiny carved crown jewel / Amida emblem

    # Serene pale-stone face (x=13..18, y=9..12)
    cv.rect(14, 9, 17, 11, wh[5])
    cv.vline(13, 8, 11, st[3])
    cv.vline(18, 8, 11, st[2])
    cv.set(14, 10, st[3])  # Calm downcast left eye
    cv.set(17, 10, st[3])  # Calm downcast right eye
    cv.set(15, 9, wh[6])
    cv.hline(14, 17, 12, st[3])  # Soft sculpted stone chin contour

    # Slender shoulders, flowing celestial scarf (tenne) & layered robes (y=13..32)
    for y in range(13, 33):
        hw = 4 if y <= 17 else (5 if y <= 24 else 4)
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = st[1]
            elif x <= 14:
                c = wh[5] if (x + y) % 3 != 0 else wh[4]
            elif x <= 17:
                c = wh[4] if y % 2 == 0 else cw[3]
            else:
                c = st[4]
            cv.set(x, y, c)

    # Flowing tenne scarf loops & vertical skirt pleats
    cv.line(12, 14, 15, 20, wh[6])
    cv.line(19, 14, 16, 20, st[3])
    cv.line(11, 20, 10, 26, wh[4])
    cv.line(20, 20, 21, 26, st[3])
    cv.vline(14, 22, 32, st[3])
    cv.vline(15, 22, 32, wh[6])
    cv.vline(17, 22, 32, st[2])

    # Right hand raised gently at chest, left hand holding sacred water vase (suibyō)
    cv.set(13, 16, wh[6])
    cv.set(13, 17, wh[5])
    # Pure water vase (suibyō, x=18..19, y=17..20)
    cv.set(18, 17, wh[6])
    cv.rect(18, 18, 19, 20, cw[4])
    cv.set(19, 20, st[2])

    # Bare stone feet resting peacefully on lotus pod (y=33..34)
    cv.set(14, 33, wh[5])
    cv.set(15, 33, st[3])
    cv.set(16, 33, wh[5])
    cv.set(17, 33, st[3])

    # 6. Flanking tiny celadon vases with vivid temple floral offerings (x=3..7 and x=24..28)
    for vx, side in [(4, "left"), (25, "right")]:
        # Celadon ceramic vase (y=40..44)
        cv.rect(vx, 41, vx + 2, 44, tl[3])
        cv.vline(vx, 41, 44, tl[5])
        cv.vline(vx + 2, 41, 44, tl[1])
        cv.hline(vx, vx + 2, 40, tl[4])
        cv.hline(vx, vx + 2, 45, tl[0])
        # Lush leaves & lotus/chrysanthemum blossoms (y=36..40)
        cv.set(vx - 1, 39, fl[4])
        cv.set(vx + 3, 39, fl[3])
        cv.set(vx + 1, 39, fl[5])
        # Pink lotus & golden marigold blooms
        cv.set(vx, 37, pk[5])
        cv.set(vx, 38, pk[3])
        cv.set(vx + 2, 38, yl[5])
        cv.set(vx + 1, 36, wh[6] if side == "left" else pk[4])
        cv.set(vx + 1, 37, pk[4] if side == "left" else yl[4])

    cv.save("jp-j03-kannon-statue")


# ---------------------------------------------------------------------------
# 5. jp-j03-stone-pagoda-5 (32x64, 2x4, Class C)
# ---------------------------------------------------------------------------

def gen_stone_pagoda_5() -> None:
    """
    Slender weathered granite five-tiered Japanese temple garden stone pagoda
    (Goju-no-sekito, 32x64) topped with a 9-ring finial spire (sorin) and soft green moss.
    Every single one of the 5 stone roof tiers exhibits a clear 3/4 sloped top plane,
    upturned eave corners (sori), underside eave shadow, and carved stone core (jiku).
    """
    cv = Canvas(32, 64)
    st = P["stone"]
    ib = P["ibushi"]
    wh = P["white"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]

    # 1. Bottom-right cast contact shadow
    cv.ellipse_fill(17.5, 60.8, 12.0, 2.2, kr[1])
    cv.hline(6, 29, 62, kr[1])

    # 2. Foundation pedestal (Kidan, y=53..61)
    # Bottom wide granite base slab (x=4..27, y=58..61)
    cv.rect(5, 57, 26, 58, st[5])
    cv.hline(4, 27, 58, st[6])
    cv.rect(4, 59, 27, 60, st[2])
    cv.hline(4, 27, 61, st[0])
    cv.vline(4, 58, 61, st[0])
    cv.vline(27, 58, 61, st[0])
    for jx in (10, 16, 22):
        cv.vline(jx, 59, 60, st[1])
    # Middle carved dado & 3/4 lotus-table cap (x=7..24, y=53..57)
    cv.rect(7, 53, 24, 54, ib[6])
    cv.hline(7, 24, 52, st[2])
    cv.rect(8, 55, 23, 57, st[3])
    cv.vline(8, 55, 57, st[1])
    cv.vline(23, 55, 57, st[0])
    cv.rect(10, 55, 14, 56, st[2])
    cv.rect(17, 55, 21, 56, st[2])

    # Helper to draw one weathered 3/4 stone pagoda tier (roof + core below)
    def draw_pagoda_tier(
        y_top: int,
        roof_h: int,
        top_hw: int,
        bot_hw: int,
        core_h: int,
        core_hw: int,
        moss_side: int,
        has_niche: bool = False,
    ) -> None:
        # A. Carved stone story core (jiku) below roof
        y_eave = y_top + roof_h - 1
        cy0 = y_eave + 1
        cy1 = cy0 + core_h - 1
        cx0, cx1 = 16 - core_hw, 15 + core_hw
        for y in range(cy0, cy1 + 1):
            for x in range(cx0, cx1 + 1):
                if y == cy0:
                    # Crisp under-eave cast shadow
                    c = st[0] if (x == cx0 or x == cx1) else st[1]
                elif x == cx0:
                    c = st[1]
                elif x == cx1:
                    c = st[0]
                elif x <= cx0 + 2:
                    c = st[5]
                elif x >= cx1 - 1:
                    c = st[2]
                else:
                    c = st[4]
                cv.set(x, y, c)

        if has_niche:
            # First-story recessed dark arched Buddha relief niche (x=14..17)
            cv.rect(14, cy0 + 1, 17, cy1, st[0])
            cv.vline(15, cy0 + 2, cy1, ib[4])
            cv.set(16, cy0 + 2, ib[3])

        # B. 3/4 Sloped Granite Roof Plane with upturned sori corners
        for dy in range(roof_h):
            y = y_top + dy
            t = dy / max(1, roof_h - 1)
            hw = int(round(top_hw + (bot_hw - top_hw) * t))
            x0, x1 = 16 - hw, 15 + hw
            for x in range(x0, x1 + 1):
                # Upturned corner sori cutout at bottom-most row corners
                if dy == roof_h - 1 and (x <= x0 + 1 or x >= x1 - 1):
                    continue
                if x == x0 or x == x1 or (dy == 0 and (x == x0 + 1 or x == x1 - 1)):
                    c = st[1]
                elif dy == roof_h - 1:
                    # Bright front stone eave lip
                    c = wh[5] if x < 18 else ib[5]
                elif dy == roof_h - 2 and (x <= x0 + 1 or x >= x1 - 1):
                    # Upturned sori wing tip catchlight
                    c = wh[5] if x < 16 else ib[5]
                else:
                    # 3/4 sloped granite roof top surface (top-left lit, right shaded, diagonal hip lines)
                    is_hip = abs(x - x0) == dy + 1 or abs(x1 - x) == dy + 1
                    if is_hip and x < 16:
                        c = wh[5]
                    elif x < 14:
                        c = st[6] if (x + y) % 3 != 0 else ib[6]
                    elif x <= 18:
                        c = ib[5]
                    else:
                        c = ib[3] if x > 21 else st[3]
                cv.set(x, y, c)
            # Crisp upturned corner tip pixel 1px higher at outer ends
            if dy == roof_h - 2:
                cv.set(x0 - 1, y, st[1])
                cv.set(x0, y - 1, wh[5])
                cv.set(x1 + 1, y, st[0])
                cv.set(x1, y - 1, ib[4])

        # C. Organic temple moss resting naturally on granite roof slopes
        if moss_side <= 0:
            cv.set(16 - bot_hw + 2, y_eave - 1, ms[4])
            cv.set(16 - bot_hw + 3, y_eave - 1, ms[3])
            cv.set(16 - bot_hw + 3, y_eave - 2, ms[2])
        if moss_side >= 0:
            cv.set(15 + bot_hw - 2, y_eave - 1, ms[3])
            cv.set(15 + bot_hw - 3, y_eave - 1, ms[2])

    # 3. Five Distinct Tapering Stone Roof Tiers (bottom Tier 1 -> top Tier 5)
    # Tier 1 (y=42..52): roof 6px (y=42..47), core 5px (y=48..52)
    draw_pagoda_tier(y_top=42, roof_h=6, top_hw=6, bot_hw=12, core_h=5, core_hw=6, moss_side=0, has_niche=True)
    # Tier 2 (y=33..41): roof 5px (y=33..37), core 4px (y=38..41)
    draw_pagoda_tier(y_top=33, roof_h=5, top_hw=6, bot_hw=11, core_h=4, core_hw=5, moss_side=-1)
    # Tier 3 (y=25..32): roof 5px (y=25..29), core 3px (y=30..32)
    draw_pagoda_tier(y_top=25, roof_h=5, top_hw=5, bot_hw=10, core_h=3, core_hw=5, moss_side=1)
    # Tier 4 (y=18..24): roof 4px (y=18..21), core 3px (y=22..24)
    draw_pagoda_tier(y_top=18, roof_h=4, top_hw=4, bot_hw=9, core_h=3, core_hw=4, moss_side=-1)
    # Tier 5 (y=11..17): roof 4px (y=11..14), core 3px (y=15..17)
    draw_pagoda_tier(y_top=11, roof_h=4, top_hw=3, bot_hw=8, core_h=3, core_hw=4, moss_side=0)

    # 4. Ornate Stone Finial Spire (Sōrin, x=13..18, y=1..11)
    # Dew-basin base (roban & fukubachi, x=13..18, y=9..11)
    cv.rect(13, 10, 18, 11, st[3])
    cv.hline(13, 18, 9, ib[6])
    cv.set(13, 10, st[1])
    cv.set(18, 10, st[0])
    # Nine-ring spire shaft (kurin, alternating wide/narrow stone rings y=4..8)
    for y in range(4, 9):
        if y % 2 == 0:
            cv.hline(14, 17, y, ib[6])
            cv.set(13, y, st[2])
            cv.set(18, y, st[1])
        else:
            cv.hline(14, 17, y, st[2])
            cv.set(15, y, ib[5])
    # Sacred jewel apex (hōju, x=15..16, y=1..3)
    cv.hline(15, 16, 1, st[2])
    cv.set(15, 2, wh[5])
    cv.set(16, 2, ib[4])
    cv.hline(14, 17, 3, ib[5])

    # Extra moss tufts around bottom pedestal corners
    for mx, my, mc in [
        (5, 58, ms[4]), (6, 59, ms[3]), (7, 60, fl[3]),
        (24, 59, ms[3]), (25, 60, ms[2]), (9, 54, ms[3]),
    ]:
        cv.set(mx, my, mc)

    cv.save("jp-j03-stone-pagoda-5")


# ---------------------------------------------------------------------------
# 6. jp-j03-temple-sutra-desk (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_temple_sutra_desk() -> None:
    """
    Dark-lacquered Buddhist temple hall altar table (Kyozukue, 48x32, Class A)
    with strictly parallel vertical outer legs, 9px deep 3/4 urushi tabletop,
    embroidered golden uchishiki runner, carved wooden mokugyo fish drum,
    brass orin bell, unrolled sutra scroll, and glowing golden candles.
    """
    cv = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    cm = P["cream"]
    wh = P["white"]
    tl = P["teal"]
    pk = P["pink"]
    ik = P["ink"]

    # 1. Bottom-right cast contact shadow
    cv.rect(6, 28, 45, 30, kr[1])
    cv.hline(8, 44, 27, kr[1])

    # 2. Back legs & lower side stretcher bars (3/4 depth offset higher at y=25..26)
    for bx in (9, 36):
        cv.rect(bx, 20, bx + 2, 26, dw[1])
        cv.hline(bx, bx + 2, 25, yl[2])
        cv.hline(bx, bx + 2, 26, dw[0])

    # 3. Dark-lacquered Buddhist altar table body (strictly parallel vertical x=4..43!)
    # Deep 3/4 rectangular urushi-lacquer tabletop (9px deep: y=9..17!)
    cv.rect(4, 9, 43, 17, dw[2])
    cv.hline(4, 43, 8, dw[0])
    cv.vline(4, 9, 17, dw[0])
    cv.vline(43, 9, 17, dw[0])
    # Subtle vermilion-lacquer inner border inlay on tabletop
    cv.hline(5, 42, 9, rd[1])
    cv.hline(5, 42, 16, dw[3])
    cv.vline(5, 9, 17, rd[1])
    cv.vline(42, 9, 17, dw[1])
    # Top-left sheen across polished black-brown urushi lacquer
    cv.hline(6, 24, 10, dw[3])
    cv.hline(6, 18, 11, dw[3])

    # Crisp 1px front tabletop edge + gilded brass kanagu corner fittings (y=18)
    cv.hline(4, 43, 18, wd[3])
    for kx in (4, 5, 6, 22, 23, 24, 25, 41, 42, 43):
        cv.set(kx, 18, yl[4] if kx % 2 == 0 else yl[3])

    # 1px under-lip eave shadow (y=19) + ornate carved front waist apron (y=20..23)
    cv.hline(5, 42, 19, dw[0])
    cv.rect(5, 20, 42, 23, dw[1])
    cv.hline(5, 42, 23, dw[0])
    # Golden lotus & karakusa filigree scroll on front apron panels
    for ax in (10, 12, 14, 33, 35, 37):
        cv.set(ax, 21, yl[3])
        cv.set(ax + 1, 22, yl[2])

    # Front left & right lacquered temple legs (strictly vertical x=5..7 and x=40..42, y=19..29)
    for lx in (5, 40):
        cv.rect(lx, 19, lx + 2, 29, dw[2])
        cv.vline(lx, 19, 29, dw[0])
        cv.vline(lx + 1, 20, 27, wd[2])
        cv.vline(lx + 2, 19, 29, dw[0])
        # Gilded brass foot shoes (kutsugata)
        cv.hline(lx, lx + 2, 28, yl[4])
        cv.hline(lx, lx + 2, 29, dw[0])

    # 4. Ornate brocade triangular altar cloth (Uchishiki, x=18..29, draping from tabletop y=10 over front y=25)
    cv.rect(19, 10, 28, 17, rd[2])
    cv.vline(19, 10, 17, yl[3])
    cv.vline(28, 10, 17, yl[3])
    # Triangular front hang draping over front apron (y=18..25)
    for dy in range(8):
        y = 18 + dy
        hw = max(1, 5 - (dy * 5) // 7)
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or dy == 7:
                c = yl[4] if dy < 7 else yl[3]
            elif (x + y) % 3 == 0:
                c = tl[3]
            elif (x + y) % 2 == 0:
                c = yl[4]
            else:
                c = rd[3]
            cv.set(x, y, c)

    # 5. Sacred Ritual Implements on the 3/4 Tabletop
    # (A) Left Tall Golden Brass Lotus Candlestick + Lit White Taper (x=6..10, y=1..15)
    cv.ellipse_fill(8.0, 14.2, 2.2, 1.1, yl[2])
    cv.hline(7, 9, 14, yl[4])
    cv.vline(8, 8, 13, yl[3])
    cv.hline(7, 9, 10, yl[4])  # Brass lotus drip saucer
    cv.hline(7, 9, 8, yl[5])
    # White wax candle (y=5..7) + warm glowing flame (y=1..4)
    cv.vline(8, 5, 7, wh[6])
    cv.set(9, 6, cm[4])
    cv.set(8, 4, og[4])
    cv.set(8, 3, yl[5])
    cv.set(7, 3, og[4])
    cv.set(8, 2, yl[5])
    cv.set(8, 1, og[3])

    # (B) Unrolled Buddhist Sutra Scroll / Accordion Scripture (Kyōmon, x=11..21, y=11..16)
    # Red-lacquer scroll rollers at left & right ends
    cv.vline(11, 11, 16, rd[3])
    cv.set(11, 10, yl[4])
    cv.set(11, 16, rd[1])
    cv.vline(21, 11, 16, rd[2])
    cv.set(21, 10, yl[3])
    # Cream washi paper pages with subtle accordion fold shading & distinct vertical ink scripture columns
    cv.rect(12, 11, 20, 15, cm[5])
    cv.hline(12, 20, 11, cm[6])
    cv.hline(12, 20, 16, dw[0])
    cv.vline(16, 11, 15, cm[4])
    for sx in (13, 15, 17, 19):
        cv.set(sx, 12, ik[1])
        cv.set(sx, 13, ik[2] if sx in (15, 19) else cm[4])
        cv.set(sx, 14, ik[1])

    # (C) Carved Wooden Mokugyo Fish Drum on Embroidered Cushion (x=24..33, y=8..16)
    # Plump purple-crimson round silk cushion (zabuton, y=14..16)
    cv.ellipse_fill(28.0, 15.0, 4.2, 1.4, pk[1])
    cv.hline(25, 31, 15, rd[3])
    cv.hline(26, 30, 14, yl[3])
    # Bulbous carved red-camphor wood Mokugyo body (x=25..31, y=8..14)
    cv.ellipse_fill(28.0, 11.2, 3.6, 2.8, rd[1])
    cv.ellipse_fill(27.8, 11.0, 2.8, 2.2, cd[3])
    cv.set(26, 9, cd[5])
    cv.set(27, 9, cd[5])
    cv.set(28, 9, cd[4])
    cv.set(26, 10, cd[4])
    # Fish-scale carving & dark hollow resonance slit across front
    cv.set(29, 10, wd[2])
    cv.set(30, 11, wd[1])
    cv.hline(25, 30, 12, dw[0])
    cv.set(25, 11, dw[0])
    cv.hline(26, 30, 13, cd[2])
    # Padded wooden striker stick (bachi, x=32..34, y=12..16)
    cv.line(32, 15, 34, 13, cd[4])
    cv.set(32, 12, wh[6])
    cv.set(33, 12, cm[4])

    # (D) Golden Brass Singing Bowl Bell (Orin, x=35..39, y=10..15) + Right Candle (x=40..42)
    # Silk ring cushion under bell
    cv.hline(35, 39, 14, rd[3])
    cv.hline(35, 39, 15, pk[1])
    # Gleaming golden brass bowl with 3/4 elliptical mouth
    cv.rect(35, 11, 39, 13, yl[3])
    cv.vline(35, 11, 13, yl[5])
    cv.vline(39, 11, 13, og[2])
    cv.hline(35, 39, 10, yl[5])
    cv.hline(36, 38, 11, yl[1])  # Hollow dark-gold interior rim
    cv.hline(36, 38, 13, yl[4])

    # Companion right golden candle stand (x=40..42, y=2..14)
    cv.hline(40, 42, 14, yl[3])
    cv.vline(41, 9, 13, yl[3])
    cv.hline(40, 42, 9, yl[4])
    cv.vline(41, 6, 8, wh[6])
    cv.set(41, 5, og[4])
    cv.set(41, 4, yl[5])
    cv.set(41, 3, yl[5])
    cv.set(40, 4, og[4])

    cv.save("jp-j03-temple-sutra-desk")


# ---------------------------------------------------------------------------
# 7. jp-j03-candle-offer-st (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_candle_offer_st() -> None:
    """
    Roofed dark-wood & iron Buddhist temple votive candle stand (Kentodai, 32x32, Class A)
    with 6px deep 3/4 dark copper/tile pent roof, strictly parallel vertical housing,
    two glowing rows of flickering white tapers, and an integrated brass-accented offering box.
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    ib = P["ibushi"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cm = P["cream"]
    st = P["stone"]

    # 1. Bottom-right cast contact shadow
    cv.rect(6, 29, 29, 30, kr[1])
    cv.rect(27, 24, 29, 29, kr[1])

    # 2. Deep 3/4 Dark Sheet-Copper / Kawara Pent Roof (x=2..29, y=2..9 — 7px roof top!)
    # Ridge cap (y=2..3)
    cv.rect(3, 2, 28, 3, kr[2])
    cv.hline(3, 28, 2, kr[0])
    cv.hline(4, 27, 3, ib[5])
    # 3/4 sloped dark metal/tile roof plane (y=4..8, parallel left/right gable trims!)
    for y in range(4, 9):
        for x in range(2, 30):
            if x in (2, 29):
                c = kr[0]
            elif x in (3, 28):
                c = kr[4] if x == 3 else kr[1]
            else:
                seam = (x - 4) % 4 == 0
                if seam:
                    c = ib[4] if y < 8 else ib[5]
                elif y <= 5:
                    c = kr[3] if x < 20 else kr[2]
                else:
                    c = kr[2] if x < 20 else kr[1]
            cv.set(x, y, c)
    # Crisp 1px front roof eave edge (y=9) + 1px eave shadow (y=10)
    cv.hline(2, 29, 9, ib[5])
    cv.set(2, 9, kr[0])
    cv.set(29, 9, kr[0])
    cv.hline(4, 27, 10, dw[0])

    # 3. Main Votive Candle Cabinet Frame (strictly parallel vertical x=4..27, y=10..29)
    cv.rect(4, 11, 27, 28, dw[1])
    cv.vline(4, 10, 29, dw[0])
    cv.vline(5, 11, 28, wd[2])
    cv.vline(26, 11, 28, dw[2])
    cv.vline(27, 10, 29, dw[0])

    # Warm candle-lit recessed iron chamber (x=6..25, y=11..19)
    cv.rect(6, 11, 25, 19, dw[0])
    # Warm golden ambient glow on back wall
    cv.rect(7, 12, 24, 18, og[0])
    cv.hline(7, 24, 15, dw[2])  # Back step shelf rail
    cv.hline(6, 25, 19, kr[3])  # Front metal drip tray

    # Back row of flickering white votive tapers (6 tapers, y=11..15)
    back_xs = [8, 11, 14, 17, 20, 23]
    for idx, cx in enumerate(back_xs):
        # Tiny warm flame (y=11..12) + white wax taper (y=13..14)
        fy = 11 if idx % 2 == 0 else 12
        cv.set(cx, fy, yl[5])
        if fy == 11:
            cv.set(cx, 12, og[4])
        cv.vline(cx, 13, 14, wh[5])

    # Front row of flickering white votive tapers (6 staggered tapers, y=14..18)
    front_xs = [9, 12, 15, 18, 21, 24]
    for idx, cx in enumerate(front_xs):
        fy = 14 if idx % 3 != 1 else 15
        cv.set(cx, fy, yl[5])
        cv.set(cx, fy + 1, og[5] if idx % 2 == 0 else yl[4])
        cv.vline(cx, 16, 18, wh[6])

    # Protective slender front glass/wire safety bar across lower candle box
    cv.hline(6, 25, 17, yl[2])

    # 4. Lower 3/4 Counter Shelf + Integrated Offering & Unlit Candle Box (y=20..29)
    # 3/4 counter ledge (y=20..21)
    cv.rect(5, 20, 26, 21, wd[3])
    cv.hline(4, 27, 21, cd[4])
    # Small white box of fresh unlit votive candles on left counter (x=6..9, y=19..21)
    cv.rect(6, 19, 9, 20, wh[5])
    cv.hline(6, 9, 20, rd[3])

    # Slatted brass coin-offering grate embedded in right-center ledge (x=12..24, y=20..21)
    cv.rect(12, 20, 24, 21, yl[2])
    for gx in range(13, 24, 2):
        cv.vline(gx, 20, 21, yl[4])

    # Front dark-cedar cabinet & gleaming brass offering box face (y=22..28)
    cv.hline(5, 26, 22, dw[0])
    cv.rect(5, 23, 26, 28, dw[2])
    # Inset brass-trimmed saisen coin chest panel (x=11..24, y=23..27)
    cv.rect(11, 23, 24, 27, wd[2])
    cv.hline(11, 24, 23, yl[3])
    cv.hline(11, 24, 27, dw[0])
    cv.vline(11, 23, 27, yl[3])
    cv.vline(24, 23, 27, dw[0])
    # Golden brass padlock & vertical dedication plaque (x=17..18, y=24..26)
    cv.rect(17, 24, 18, 26, yl[4])
    cv.set(17, 24, yl[5])
    # Left compartment door handle
    cv.rect(6, 23, 9, 27, wd[1])
    cv.set(8, 25, yl[3])

    # Stone base blocks / feet (y=29..30)
    cv.hline(4, 27, 28, dw[0])
    cv.rect(4, 29, 8, 30, st[2])
    cv.hline(4, 8, 29, st[4])
    cv.rect(23, 29, 27, 30, st[2])
    cv.hline(23, 27, 29, st[4])

    cv.save("jp-j03-candle-offer-st")


# ---------------------------------------------------------------------------
# 8. jp-j03-tsuijibei-wall (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_tsuijibei_wall() -> None:
    """
    Refined Kyoto-style cream-plaster Buddhist temple earthen wall (Go-sen Tsuijibei, 64x32, Class A)
    striped with 5 crisp horizontal white prestige bands (jogisuzi), framed by vertical cypress
    timbers on an ashlar granite plinth, and capped with a deep 3/4 curved grey kawara tile roof.
    """
    cv = Canvas(64, 32)
    kw = P["kawara"]
    ib = P["ibushi"]
    kr = P["kuro"]
    cm = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["stone"]
    ms = P["moss"]

    # 1. Bottom-right cast contact shadow
    cv.rect(4, 30, 62, 31, kr[1])
    cv.vline(62, 26, 30, kr[1])

    # 2. Weathered ashlar granite foundation plinth (x=2..61, y=25..29)
    # 1px 3/4 projecting stone coping ledge (y=25)
    cv.hline(2, 61, 25, st[5])
    cv.set(2, 25, st[1])
    cv.set(61, 25, st[0])
    # Cut granite foundation blocks (y=26..29)
    cv.rect(2, 26, 61, 28, st[3])
    cv.hline(2, 61, 26, st[2])
    cv.hline(2, 61, 29, st[0])
    cv.vline(2, 26, 29, st[0])
    cv.vline(61, 26, 29, st[0])
    for jx in range(9, 59, 8):
        cv.vline(jx, 26, 28, st[1])
        cv.set(jx + 1, 27, st[4])
    for mx in (5, 6, 21, 38, 39, 55):
        cv.set(mx, 28, ms[3] if mx % 2 == 0 else ms[2])

    # 3. Refined Kyoto Cream-Plaster Earthen Wall with 5 White Prestige Stripes (x=3..60, y=12..24)
    # Warm cream/kinari plaster fill
    for y in range(12, 25):
        for x in range(3, 61):
            base = cm[4] if (x + y * 3) % 7 != 0 else kn[3]
            if x > 50:
                base = cm[3]
            cv.set(x, y, base)

    # Five crisp horizontal white prestige bands (Go-sen Jōgisuzi — Imperial temple rank!)
    # Placed at y=14, 16, 18, 20, 22
    for sy in (14, 16, 18, 20, 22):
        for x in range(6, 58):
            cv.set(x, sy, wh[6] if x < 48 else wh[5])
            # Delicate 1px warm plaster shadow immediately under each raised lime band
            if sy + 1 <= 24:
                cv.set(x, sy + 1, cm[3] if x < 48 else cm[2])

    # Strictly parallel vertical dark-cypress framing posts (ends x=3..5, x=58..60 + center bay post x=31..32)
    for px, pw in [(3, 3), (31, 2), (58, 3)]:
        cv.rect(px, 12, px + pw - 1, 24, dw[2])
        cv.vline(px, 12, 24, dw[0])
        if pw == 3:
            cv.vline(px + 1, 12, 24, wd[2])
            cv.vline(px + 2, 12, 24, dw[0])
        else:
            cv.vline(px + 1, 12, 24, wd[1])

    # Dark timber top wall plate & deep under-eave cast shadow (y=11..12)
    cv.hline(3, 60, 11, dw[0])
    cv.hline(3, 60, 12, dw[1])

    # 4. Deep 3/4 Curved Grey Kawara Giwa Tile Roof Cap (x=1..62, y=2..10 — 9px roof depth!)
    # Stacked horizontal main ridge (Ōmune, x=2..61, y=2..4)
    cv.hline(2, 61, 2, kw[0])
    for x in range(2, 62):
        seg = (x // 3) % 2 == 0
        cv.set(x, 3, ib[6] if seg else ib[5])
        cv.set(x, 4, kw[2] if seg else kw[1])

    # Sculpted Onigawara gable ridge-end cap tiles at left (x=1..3) and right (x=60..62)
    for ox in (1, 60):
        cv.rect(ox, 1, ox + 2, 4, ib[5])
        cv.hline(ox, ox + 2, 1, kw[0])
        cv.set(ox + 1, 2, ib[7])
        cv.set(ox, 4, kw[1])
        cv.set(ox + 2, 4, kw[0])

    # Deep 3/4 sloped kawara roof pitch (y=5..9): alternating concave hiragawara & convex marugawara ribs
    for y in range(5, 10):
        for x in range(1, 63):
            if x in (1, 62):
                c = kw[0]
            elif x in (2, 61):
                c = ib[5] if x == 2 else kw[2]
            else:
                rib = (x - 3) % 3 == 0
                if rib:
                    c = ib[6] if y >= 7 else ib[5]
                else:
                    if y == 5:
                        c = kw[2]
                    elif y <= 7:
                        c = kw[3] if x < 50 else kw[2]
                    else:
                        c = kw[4] if x < 46 else kw[3]
            cv.set(x, y, c)

    # Scalloped row of round nokimarugawara drip tiles along front eave (y=10)
    for x in range(1, 63):
        if x in (1, 62):
            cv.set(x, 10, kw[0])
        elif (x - 3) % 3 == 0:
            cv.set(x, 10, ib[7] if x < 50 else ib[6])
        else:
            cv.set(x, 10, kw[1])

    cv.save("jp-j03-tsuijibei-wall")


# ---------------------------------------------------------------------------
# 9. jp-j03-tsukubai-bamboo (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_tsukubai_bamboo() -> None:
    """
    Serene Japanese temple garden rock-ringed tsukubai stone water basin (32x32)
    with clear rippling spring water, lush moss cushions, bamboo supply spout (kakei),
    and a pivoting green bamboo shishi-odoshi (sozu) deer-scarer over wet river stones.
    """
    cv = Canvas(32, 32)
    st = P["stone"]
    ib = P["ibushi"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    gn = P["green"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    cd = P["cedar"]
    dw = P["darkwood"]
    mp = P["maple"]

    # 1. Grounded mossy garden bed & cast contact shadows (y=15..30)
    cv.ellipse_fill(16.0, 23.0, 13.5, 6.8, kr[1])
    cv.ellipse_fill(15.2, 22.2, 12.6, 6.0, ms[1])
    # Organic scalloped moss cushions around the stones (zero flat rectangle)
    moss_clusters = [
        (8, 17, 5, 3, ms[3]),
        (17, 17, 5, 3, ms[2]),
        (6, 23, 4, 3, ms[3]),
        (15, 26, 6, 3, ms[2]),
        (24, 24, 5, 3, ms[2]),
    ]
    for cx, cy, rx, ry, mc in moss_clusters:
        cv.ellipse_fill(cx, cy, rx, ry, mc)
    for mx, my in [(5, 16), (7, 15), (4, 22), (10, 27), (19, 27), (22, 17)]:
        cv.set(mx, my, ms[4])

    # 2. Companion Garden Stones (Yaku-ishi: back-left stone, left candle-stone, right striking stone)
    # Back-left mossy boulder (x=3..8, y=10..15)
    cv.ellipse_fill(5.5, 12.8, 2.8, 2.2, st[1])
    cv.ellipse_fill(5.3, 12.4, 2.1, 1.6, st[4])
    cv.set(4, 11, st[5])
    cv.set(5, 11, ms[4])
    cv.set(6, 12, ms[3])

    # Left companion stone (teshoku-ishi, x=2..6, y=19..24)
    cv.ellipse_fill(4.2, 21.8, 2.5, 2.0, st[0])
    cv.ellipse_fill(4.0, 21.4, 1.8, 1.4, ib[4])
    cv.set(3, 20, ib[6])

    # Wet dark river striking rock under the shishi-odoshi tail (x=23..29, y=22..27)
    cv.ellipse_fill(26.0, 24.8, 3.3, 2.1, kr[0])
    cv.ellipse_fill(25.8, 24.3, 2.6, 1.6, kr[3])
    cv.set(25, 23, kr[5])
    cv.set(26, 23, kr[4])

    # 3. Main Rough-Hewn Granite Tsukubai Water Basin (x=5..19, y=12..25)
    # Outer irregular chiseled granite boulder body
    for y in range(12, 26):
        for x in range(5, 20):
            dx = (x - 12.0) / 7.2
            dy = (y - 18.8) / 6.2
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            if d > 0.78 or y >= 24:
                c = st[0] if (y >= 22 or x >= 17) else st[1]
            elif y >= 21:
                # 3/4 rounded front rock belly
                c = st[2] if x >= 14 else st[3]
            else:
                # Chiseled 3/4 top stone rim
                c = st[5] if (x <= 12 and y <= 16) else st[4]
            cv.set(x, y, c)

    # Moss hugging left/bottom chiseled rim of tsukubai
    for mx, my in [(6, 17), (6, 18), (7, 21), (8, 22), (16, 22)]:
        cv.set(mx, my, ms[3] if mx < 10 else ms[2])

    # Carved 3/4 Elliptical Water Hollow (x=8..16, y=14..19 — 6px deep!)
    cv.ellipse_fill(12.0, 16.5, 4.3, 2.6, st[1])
    cv.ellipse_fill(12.0, 16.8, 3.8, 2.1, tl[1])
    cv.ellipse_fill(12.0, 17.0, 3.1, 1.6, tl[3])
    # Glistening concentric water ripples inside basin
    cv.set(11, 16, gl[5])
    cv.set(12, 16, gl[6])
    cv.set(13, 16, gl[5])
    cv.set(10, 17, gl[4])
    cv.set(14, 17, gl[4])
    cv.set(12, 18, gl[5])

    # Front stepping stone (mae-ishi, x=8..15, y=25..29)
    cv.ellipse_fill(11.5, 27.2, 3.8, 1.8, st[0])
    cv.ellipse_fill(11.5, 26.8, 3.0, 1.3, st[4])
    cv.hline(10, 13, 26, st[5])

    # Tiny wooden bamboo ladle (hishaku) resting neatly across back edge of basin
    cv.hline(7, 15, 13, cd[4])
    cv.hline(7, 8, 12, cd[5])
    cv.hline(7, 8, 13, cd[3])

    # 4. Vertical Green Bamboo Water Supply Post & Spout (Kakei, x=15..26, y=2..16)
    # Upright thick green bamboo post (x=23..25, y=2..16)
    cv.rect(23, 3, 25, 16, fl[3])
    cv.vline(23, 3, 16, gn[4])
    cv.vline(25, 3, 16, fl[1])
    cv.hline(23, 25, 2, ms[4])  # Top cut bamboo node
    for ny in (6, 11, 15):
        cv.hline(23, 25, ny, gn[5])  # Bamboo node rings
    # Horizontal bamboo spout pipe extending left over the shishi-odoshi mouth (x=15..23, y=6..8)
    cv.hline(16, 23, 6, gn[4])
    cv.hline(15, 23, 7, fl[3])
    cv.hline(16, 23, 8, fl[1])
    cv.vline(19, 6, 8, gn[5])
    # Black palm-fiber rope knot (shuro-nawa) binding spout to upright post (x=23..25, y=6..8)
    cv.rect(23, 6, 25, 8, dw[0])
    cv.set(24, 7, kr[2])

    # Sparkling water trickle pouring from spout into shishi-odoshi tip -> basin (x=15, y=8..15)
    cv.set(15, 8, wh[6])
    cv.set(15, 9, gl[6])
    cv.set(15, 10, gl[5])
    cv.set(15, 11, wh[6])
    # Splash droplets falling from shishi-odoshi lip into basin water
    cv.set(14, 14, wh[6])
    cv.set(13, 15, gl[6])

    # 5. Pivoting Green Bamboo Shishi-odoshi (Sōzu deer-scarer, x=14..28, y=11..24)
    # Back & front short bamboo pivot posts flanking the tube (x=20..22, y=14..24)
    cv.vline(20, 14, 22, fl[2])  # Back pivot post
    # Diagonal green bamboo rocker tube from upper-left open mouth (15, 12) to lower-right tail (27, 21)
    steps = 13
    for s in range(steps + 1):
        t = s / steps
        bx = int(round(15 + 12 * t))
        by = int(round(12 + 9 * t))
        is_node = s in (5, 10)
        cv.set(bx, by - 1, fl[1])
        cv.set(bx, by, gn[5] if is_node else gn[4])
        cv.set(bx, by + 1, gn[3] if not is_node else ms[4])
        cv.set(bx, by + 2, fl[0])
    # Obliquely sliced open upper bamboo mouth catching water (x=14..16, y=11..13)
    cv.set(14, 12, ms[5])
    cv.set(15, 12, gl[6])
    cv.set(16, 12, ms[4])
    # Front pivot post & dark twine axle pin (x=21, y=15..24)
    cv.vline(21, 15, 24, gn[4])
    cv.vline(22, 15, 24, fl[1])
    cv.set(21, 17, dw[0])
    cv.set(22, 17, dw[0])

    # Tiny fallen red autumn maple leaf accent resting on mossy rim (x=9..10, y=23..24)
    cv.set(9, 23, mp[4])
    cv.set(10, 23, mp[3])

    cv.save("jp-j03-tsukubai-bamboo")


# ---------------------------------------------------------------------------
# 10. jp-j03-temple-niou-lamp (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_temple_niou_lamp() -> None:
    """
    Stately tall dark-bronze Japanese Buddhist temple entrance hexagonal lotus lantern
    (Kondo Renge-toro, 32x48) glowing soft warm golden light through bronze fretwork
    atop a sculpted bronze lotus platform and a carved hexagonal granite base.
    """
    cv = Canvas(32, 48)
    kr = P["kuro"]
    md = P["midori"]
    ch = P["cha"]
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    yl = P["yellow"]
    og = P["orange"]
    cm = P["cream"]
    wh = P["white"]

    # 1. Bottom-right cast contact shadow
    cv.ellipse_fill(17.5, 44.8, 12.0, 2.2, kr[1])
    cv.hline(6, 29, 46, kr[1])

    # 2. Carved Hexagonal Granite Stone Base (Kiso, x=5..26, y=38..45)
    # 3/4 hexagonal granite top slab (y=38..40 — 3 facet angles visible!)
    cv.hline(9, 22, 37, st[2])
    cv.rect(7, 38, 24, 39, st[5])
    cv.hline(5, 26, 39, st[5])
    cv.hline(8, 23, 40, st[6])
    cv.hline(5, 7, 40, st[4])
    cv.hline(24, 26, 40, st[3])

    # Three faceted vertical hexagonal stone faces: left-angled (x=5..9), center-front (x=10..21), right-angled (x=22..26)
    for y in range(41, 45):
        for x in range(5, 27):
            if x == 5 or x == 26:
                c = st[0]
            elif x <= 9:
                c = st[4] if x < 9 else st[1]
            elif x <= 21:
                # Recessed carved panel inside front facet
                if 12 <= x <= 19 and 42 <= y <= 43:
                    c = st[2]
                else:
                    c = st[3]
            else:
                c = st[1] if x == 22 else st[2]
            cv.set(x, y, c)
    cv.hline(8, 23, 45, st[0])
    cv.hline(5, 7, 44, st[0])
    cv.hline(24, 26, 44, st[0])
    # Subtle green temple moss on hexagonal granite base
    cv.set(6, 43, ms[3])
    cv.set(7, 44, ms[2])
    cv.set(23, 44, ms[2])

    # Inverted bronze lotus collar shoe (Kaeribana, x=10..21, y=36..39)
    cv.ellipse_fill(15.5, 37.8, 5.5, 1.5, kr[0])
    cv.hline(11, 20, 37, md[3])
    cv.hline(12, 19, 36, ch[3])
    for px in (11, 14, 17, 20):
        cv.set(px, 38, md[4] if px < 16 else md[2])

    # 3. Stately Cast-Bronze Cylindrical/Hexagonal Shaft (Sao, x=12..19, y=28..36)
    for y in range(28, 37):
        for x in range(12, 20):
            if x in (12, 19):
                c = kr[0]
            elif x == 13:
                c = md[4]
            elif x <= 15:
                c = kr[3] if (x + y) % 3 != 0 else md[3]
            elif x <= 17:
                c = kr[2]
            else:
                c = kr[1]
            cv.set(x, y, c)
    # Raised central bronze lotus-band ring (Fushi, y=32..33)
    cv.hline(11, 20, 32, ch[4])
    cv.hline(11, 20, 33, kr[0])
    cv.set(13, 32, yl[3])

    # 4. Sculpted Bronze Blooming Lotus Platform (Chūdai, x=6..25, y=24..28)
    # 3/4 golden-warm upper tray catching firebox light (y=24..25)
    cv.hline(8, 23, 24, ch[4])
    cv.hline(7, 24, 25, md[4])
    # Upturned patinated bronze lotus petals cradling the firebox (y=25..28)
    for idx, px in enumerate([8, 11, 14, 17, 20, 23]):
        cv.set(px, 25, yl[3] if 11 <= px <= 20 else md[5])
        cv.set(px, 26, md[3] if px < 18 else md[2])
        cv.set(px - 1, 26, kr[2])
        cv.set(px, 27, kr[1])
    cv.hline(9, 22, 28, kr[0])

    # 5. Glowing Hexagonal Dark-Bronze Lattice Firebox (Hibukuro, x=8..23, y=14..24)
    # Warm golden ambient light core filling the hexagonal lantern chamber
    for y in range(14, 25):
        for x in range(9, 23):
            dist = math.hypot((x - 15.5) * 0.9, (y - 19.0) * 0.85)
            if dist <= 1.8:
                c = wh[6] if y == 19 else yl[5]
            elif dist <= 3.5:
                c = yl[4]
            elif dist <= 5.2:
                c = og[4]
            else:
                c = og[2]
            cv.set(x, y, c)

    # Delicate dark-bronze hexagonal corner colonnettes & diamond fretwork (sukashibori)
    for col_x in (8, 12, 19, 23):
        cv.vline(col_x, 14, 24, kr[0] if col_x in (8, 23) else kr[1])
    cv.hline(8, 23, 14, kr[1])
    cv.hline(8, 23, 24, kr[0])
    # Bronze diamond lattice bars over the side & center windows (leaving bright flame clear!)
    for y in range(15, 24):
        # Left side facet lattice (x=9..11)
        if (y % 2) == 0:
            cv.set(10, y, kr[2])
        else:
            cv.set(9, y, kr[2])
            cv.set(11, y, kr[2])
        # Right side facet lattice (x=20..22)
        if (y % 2) == 0:
            cv.set(21, y, kr[1])
        else:
            cv.set(20, y, kr[1])
            cv.set(22, y, kr[1])
    # Top & bottom ornate bronze filigree transom bars in center window (x=13..18)
    cv.hline(13, 18, 15, ch[3])
    cv.set(15, 16, kr[2])
    cv.set(16, 16, kr[2])
    cv.hline(13, 18, 23, ch[2])

    # 6. Sweeping Hexagonal Dark-Bronze Pagoda Canopy (Kasa, x=3..28, y=6..14)
    # 3/4 6-ribbed bronze roof slopes (8px tall canopy!)
    for y in range(6, 14):
        t = (y - 6) / 7.0
        hw = int(round(3.0 + t * 9.5))
        x0, x1 = 16 - hw, 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = kr[0]
            else:
                # Hexagonal bronze hip ribs radiating down to corners & front facets
                left_rib = x == int(round(14 - t * 4.5))
                right_rib = x == int(round(17 + t * 4.5))
                if left_rib:
                    c = md[5]
                elif right_rib:
                    c = ch[3]
                elif x < 14:
                    c = md[3] if y % 2 == 0 else kr[3]
                elif x <= 18:
                    c = kr[3] if y < 11 else md[2]
                else:
                    c = kr[1] if x > 21 else kr[2]
            cv.set(x, y, c)

    # Warabite scroll curls at upturned canopy eave corners + tiny hanging golden wind-bells (Fūtaku)
    cv.set(3, 12, kr[0])
    cv.set(4, 11, md[5])
    cv.set(3, 11, md[4])
    cv.set(28, 12, kr[0])
    cv.set(27, 11, ch[3])
    cv.set(28, 11, kr[2])
    # Crisp front hexagonal canopy eave rim (y=13)
    cv.hline(5, 26, 13, md[4])
    cv.hline(19, 26, 13, kr[2])
    # Hanging tiny golden bronze wind-bells (fūtaku) beneath left & right eave tips (x=4, 27, y=14..15)
    cv.set(4, 14, yl[4])
    cv.set(4, 15, yl[3])
    cv.set(27, 14, yl[3])
    cv.set(27, 15, ch[4])

    # 7. Flaming Sacred Jewel Finial (Kaen-Hōju, x=13..18, y=1..6)
    cv.hline(13, 18, 6, md[4])
    cv.hline(14, 17, 5, ch[4])
    # Sculpted bronze flame aureole cradling central sacred jewel (y=1..4)
    cv.rect(14, 3, 17, 4, yl[4])
    cv.set(15, 3, yl[5])
    cv.set(13, 4, md[4])
    cv.set(18, 4, ch[3])
    cv.set(15, 2, yl[4])
    cv.set(16, 2, ch[4])
    cv.set(15, 1, md[4])
    cv.set(16, 1, kr[2])

    cv.save("jp-j03-temple-niou-lamp")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-incense-burner", 2, 2, "C"),
    ("jp-j03-temple-bell-shoro", 3, 3, "A"),
    ("jp-j03-daibutsu-bronze", 3, 3, "C"),
    ("jp-j03-kannon-statue", 2, 3, "C"),
    ("jp-j03-stone-pagoda-5", 2, 4, "C"),
    ("jp-j03-temple-sutra-desk", 3, 2, "A"),
    ("jp-j03-candle-offer-st", 2, 2, "A"),
    ("jp-j03-tsuijibei-wall", 4, 2, "A"),
    ("jp-j03-tsukubai-bamboo", 2, 2, "C"),
    ("jp-j03-temple-niou-lamp", 2, 3, "C"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 356
    stage_box_h = 264
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b06 - Buddhist Temple 10x 4x QA Contact Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(44, 50, 60, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 96, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 86, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(90, 120, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(90, 120, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - max(48, sprite.height) - 10 + max(0, 48 - sprite.height) // 2
        if sprite.height == 64:
            ty = y0 + cell_h - sprite.height - 8
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_incense_burner()
    gen_temple_bell_shoro()
    gen_daibutsu_bronze()
    gen_kannon_statue()
    gen_stone_pagoda_5()
    gen_temple_sutra_desk()
    gen_candle_offer_st()
    gen_tsuijibei_wall()
    gen_tsukubai_bamboo()
    gen_temple_niou_lamp()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
