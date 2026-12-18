#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b12_kiosk_news.

Generates 6 Gold-standard 3/4 top-down RPG objects for `modern-city`:
  1. mc-ogv2-prop-kiosk-a.png     (32x32, 2x2) - Classic Japanese station-front KIOSK booth
  2. mc-ogv2-prop-kiosk-b.png     (32x32, 2x2) - Warm retro-brick & red-striped awning street kiosk
  3. mc-ogv2-prop-kiosk-c.png     (32x32, 2x2) - Modern urban coffee & ticket micro-kiosk
  4. mc-ogv2-prop-newsstand-a.png (16x32, 1x2) - Sidewalk newspaper & weekly magazine wire rack
  5. mc-ogv2-prop-newsstand-b.png (16x32, 1x2) - Classic curbside coin-op newspaper vending box
  6. mc-ogv2-prop-newsstand-c.png (16x32, 1x2) - Modern free-paper & neighborhood guide leaflet rack

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-kiosk-a.png (32x32, 2x2)
#    Classic Japanese station-front KIOSK booth (blue/white fascia awning,
#    3/4 roof depth, glowing open counter with snacks/magazines/chilled drinks)
# =============================================================================
def gen_kiosk_a() -> Path:
    c = Canvas(32, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    blue, navy, teal = R["blue"], R["navy"], R["teal"]
    glass = R["glass"]
    cream, yel, org, red, grn, pnk = (
        R["cream"], R["yellow"], R["orange"], R["red"], R["green"], R["pink"]
    )
    wood, cha, fol = R["wood"], R["cha"], R["foliage"]

    # --- Ground contact shadow (bottom-right opaque grounded shadow) ---
    for y in range(28, 31):
        for x in range(3, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(13, 30):
        c.shadow(29, y, inner=(y >= 16))
        if y >= 19:
            c.shadow(30, y, inner=False)

    # --- 3/4 Flat Metallic Station-Booth Roof Deck (y=1..6, x=2..28) ---
    c.hline(3, 27, 1, steel[1])
    for y in range(2, 7):
        for x in range(2, 29):
            if y == 2 and x in (2, 28):
                c.set(x, y, steel[2] if x == 2 else steel[1])
                continue
            if x == 2:
                c.set(x, y, steel[2] if y < 6 else steel[3])
            elif x == 28:
                c.set(x, y, steel[0])
            elif y == 2:
                c.set(x, y, cw[4] if x < 16 else cw[3])
            elif y == 6:
                # Raised front metal coping lip before fascia
                c.set(x, y, cw[5] if x < 15 else (cw[4] if x < 23 else steel[4]))
            else:
                # Subtle standing-seam insulated steel roof deck (top-left lit)
                if x in (8, 14):
                    col = steel[3] if y > 3 else steel[4]
                elif x + y < 13:
                    col = cw[4]
                elif x < 17:
                    col = steel[5]
                else:
                    col = steel[4]
                c.set(x, y, col)

    # Compact rooftop HVAC / exhaust unit on roof right-back (x=18..25, y=2..5)
    c.rect(18, 2, 25, 4, steel[2])
    c.hline(19, 24, 2, white[5])
    c.hline(19, 24, 3, cw[4])
    c.set(18, 3, cw[5])
    # Front louver grille at y=4
    for gx in range(19, 25):
        c.set(gx, 4, steel[0] if gx % 2 == 0 else steel[3])
    # Cast shadow of rooftop unit onto roof deck
    c.vline(26, 3, 5, steel[2])
    c.hline(19, 26, 5, steel[2])

    # --- Classic JR-Station Blue/White KIOSK Fascia Signboard (y=7..8, x=2..28) ---
    c.rect(2, 7, 28, 8, blue[3])
    c.vline(2, 7, 8, navy[1])
    c.vline(28, 7, 8, navy[0])
    # Left bright orange/red station kiosk emblem badge (x=4..5, y=7..8)
    c.set(4, 7, org[5]); c.set(5, 7, red[4])
    c.set(4, 8, red[4]); c.set(5, 8, org[3])
    # Crisp white backlit pixel typography "K I O S K" rhythm (x=7..19, y=7..8)
    for lx in (7, 9, 11, 12, 14, 16, 18):
        c.set(lx, 7, white[6])
        c.set(lx, 8, cw[4] if lx in (12, 16) else white[5])
    c.set(8, 7, blue[4]); c.set(15, 8, white[5]); c.set(19, 8, white[5])
    # Small station clock / badge on fascia right (x=24..26, y=7..8)
    c.rect(24, 7, 26, 8, white[5])
    c.set(25, 7, yel[4]); c.set(25, 8, navy[2])

    # --- Protruding 3/4 Blue & White Striped Front Awning (y=9..11, x=1..29) ---
    for x in range(1, 30):
        if x == 1:
            c.set(x, 9, navy[1])
            c.set(x, 10, blue[2])
            c.set(x, 11, navy[1])
            continue
        if x == 29:
            c.set(x, 9, navy[0])
            c.set(x, 10, navy[0])
            c.set(x, 11, navy[0])
            continue
        stripe_blue = (((x - 2) // 3) % 2 == 0)
        shd = 1 if x >= 22 else 0
        if stripe_blue:
            c.set(x, 9, blue[5 - shd] if x < 14 else blue[4 - shd])
            c.set(x, 10, blue[4 - shd])
            c.set(x, 11, blue[2] if not shd else navy[1])
        else:
            c.set(x, 9, white[6] if not shd else white[5])
            c.set(x, 10, white[5] if not shd else cw[4])
            c.set(x, 11, cw[3] if not shd else cw[2])

    # --- Main Booth Body: Glowing Open Counter + Chilled Drink Cooler (y=12..20, x=2..28) ---
    # Structural side & mullion jambs
    c.vline(2, 12, 28, steel[1])
    c.vline(3, 12, 20, cw[4])
    c.vline(20, 12, 20, steel[2])
    c.vline(27, 12, 28, steel[3])
    c.vline(28, 12, 28, steel[0])
    # Under-awning shadow line at y=12
    c.hline(3, 27, 12, navy[0])

    # Warm Glowing Open Service Window (x=4..19, y=13..20)
    c.rect(4, 13, 19, 20, cha[2])
    c.rect(5, 14, 18, 17, cha[3])
    # Overhead warm fluorescent tube & ceiling glow (y=13)
    c.hline(5, 18, 13, cream[6])
    c.hline(7, 16, 13, white[6])
    c.set(6, 13, yel[5]); c.set(17, 13, yel[5])
    c.hline(5, 18, 14, cream[4])

    # Left hanging snack/candy clip strips (x=4..7, y=14..19)
    snack_grid = [
        (4, 15, red[4]), (5, 15, yel[5]), (6, 15, grn[4]), (7, 15, org[4]),
        (4, 16, red[3]), (5, 16, yel[4]), (6, 16, grn[3]), (7, 16, org[3]),
        (4, 17, pnk[4]), (5, 17, blue[4]), (6, 17, org[4]), (7, 17, yel[5]),
        (4, 18, pnk[3]), (5, 18, blue[3]), (6, 18, red[4]), (7, 18, yel[4]),
        (4, 19, wood[2]), (5, 19, cream[5]), (6, 19, red[3]), (7, 19, wood[2]),
    ]
    for sx, sy, scol in snack_grid:
        c.set(sx, sy, scol)

    # Center interior shelf, sweet boxes & POS register + IC card reader (x=8..14, y=15..20)
    c.hline(8, 14, 16, wood[3])  # back shelf plank
    # Omiyage / bento boxes on back shelf (y=15)
    c.set(8, 15, cream[6]); c.set(9, 15, pnk[4]); c.set(10, 15, yel[4])
    c.set(12, 15, white[5]); c.set(13, 15, grn[4]); c.set(14, 15, org[4])
    # Warm counter backdrop depth (y=17..20)
    c.rect(8, 17, 14, 20, wood[1])
    c.set(9, 18, cream[5]); c.set(10, 18, org[4])  # gum/mint counter tray
    c.set(9, 19, white[5]); c.set(10, 19, red[3])
    # Compact white cash register & glowing cyan IC-card tap pad (x=11..14, y=18..20)
    c.rect(11, 18, 13, 20, cw[4])
    c.set(11, 18, white[6]); c.set(12, 18, teal[4])  # customer display
    c.set(14, 19, blue[4]); c.set(14, 20, teal[5])   # Suica/IC tap reader!

    # Right-side counter slanted newspaper & magazine pocket (x=15..19, y=15..20)
    c.rect(15, 15, 19, 20, navy[1])
    # Upper folded sports papers (y=15..17)
    c.set(15, 15, white[6]); c.set(16, 15, white[6]); c.set(17, 15, cw[5]); c.set(18, 15, white[6]); c.set(19, 15, yel[5])
    c.set(15, 16, red[4]);   c.set(16, 16, white[5]); c.set(17, 16, blue[4]); c.set(18, 16, white[5]); c.set(19, 16, org[4])
    c.hline(15, 19, 17, steel[4])  # wire retainer
    # Lower colorful magazines (y=18..20)
    c.set(15, 18, yel[5]);   c.set(16, 18, red[4]);   c.set(17, 18, pnk[4]);  c.set(18, 18, white[6]); c.set(19, 18, grn[4])
    c.set(15, 19, org[4]);   c.set(16, 19, yel[4]);   c.set(17, 19, pnk[3]);  c.set(18, 19, blue[4]);  c.set(19, 19, grn[3])
    c.hline(15, 19, 20, steel[3])

    # Built-in Chilled Drink Glass Cooler on Right (x=21..26, y=13..20)
    c.rect(21, 13, 26, 20, glass[1])
    c.hline(21, 26, 13, blue[4])  # top cooler header light
    c.set(22, 13, white[6]); c.set(23, 13, glass[6])
    # 3 chilled drink shelves: tea (green), water/sport (blue/white), coffee/cola (red/yellow)
    drink_rows = [
        (14, [grn[4], fol[5], blue[4], white[6], red[4], yel[5]]),
        (16, [blue[4], glass[6], grn[4], grn[3], org[4], red[3]]),
        (18, [yel[5], cha[4], white[5], blue[4], red[4], grn[4]]),
    ]
    for dy, dcols in drink_rows:
        for dx, dcol in enumerate(dcols):
            c.set(21 + dx, dy, dcol)
        c.hline(21, 26, dy + 1, steel[4])  # shelf edge
    # Crisp diagonal glass reflection streak on cooler door
    c.set(22, 14, white[6]); c.set(21, 15, glass[6]); c.set(25, 17, glass[6])
    c.hline(21, 26, 20, steel[2])

    # --- Protruding Stainless-Steel Counter Ledge & Lower Apron (y=21..29) ---
    # Gleaming stainless front service counter (protruding x=1..20, flush x=21..27)
    c.hline(2, 20, 21, white[6])
    c.set(1, 21, steel[1]); c.set(2, 21, cw[5]); c.set(20, 21, cw[5])
    c.hline(21, 27, 21, cw[4])
    c.hline(2, 20, 22, steel[4])
    c.set(1, 22, steel[0])
    c.hline(21, 27, 22, steel[3])
    # Crisp under-counter shadow line at y=23
    c.hline(2, 27, 23, steel[1])
    c.hline(3, 20, 23, navy[0])

    # Brushed steel lower booth apron with JR-blue accent stripe & promo poster (y=24..28)
    for y in range(24, 29):
        for x in range(3, 27):
            if y == 26:
                c.set(x, y, blue[3] if x < 18 else blue[2])
            elif x in (13, 20):
                c.set(x, y, steel[2])
            elif y == 28:
                c.set(x, y, steel[2] if x >= 18 else steel[3])
            else:
                c.set(x, y, cw[3] if (x < 13 and y == 24) else (steel[4] if x < 20 else steel[3]))

    # Framed station promo poster on left lower apron (x=5..10, y=24..27)
    c.rect(5, 24, 10, 27, steel[1])
    c.hline(6, 9, 24, org[4])
    c.hline(6, 9, 25, white[6])
    c.set(6, 26, blue[4]); c.set(7, 26, grn[4]); c.set(8, 26, white[5]); c.set(9, 26, yel[4])

    # Grounded dark steel kickplate plinth at y=29
    c.hline(2, 28, 29, steel[0])
    c.hline(3, 18, 29, steel[1])

    return c.save("mc-ogv2-prop-kiosk-a.png")


# =============================================================================
# 2. mc-ogv2-prop-kiosk-b.png (32x32, 2x2)
#    Warm retro-brick & red-striped awning street kiosk (wooden counter shelf
#    stocked with tobacco/snacks/comics, glowing lantern tint & tiled apron)
# =============================================================================
def gen_kiosk_b() -> Path:
    c = Canvas(32, 32)
    brk, roof, aka = R["brick"], R["rooftile"], R["aka"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, white = R["cream"], R["white"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    glass, stone = R["glass"], R["stone"]
    blue, navy, grn, pnk, kuro = R["blue"], R["navy"], R["green"], R["pink"], R["kuro"]

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(3, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(13, 30):
        c.shadow(29, y, inner=(y >= 16))
        if y >= 19:
            c.shadow(30, y, inner=False)

    # --- 3/4 Retro Copper-Terracotta Tin Roof Deck (y=1..6, x=2..28) ---
    c.hline(3, 27, 1, brk[1])
    for y in range(2, 7):
        for x in range(2, 29):
            if y == 2 and x in (2, 28):
                c.set(x, y, brk[1] if x == 2 else brk[0])
                continue
            if x == 2:
                c.set(x, y, brk[2] if y < 6 else cream[4])
            elif x == 28:
                c.set(x, y, brk[0])
            elif y == 2:
                c.set(x, y, cream[4] if x < 16 else cream[3])
            elif y == 6:
                # Warm stone/timber cornice molding above striped awning
                c.set(x, y, cream[5] if x < 16 else cream[4])
            else:
                # Ribbed retro terracotta-copper metal roof courses (top-left lit)
                is_rib = (x in (9, 15, 21))
                if is_rib:
                    col = roof[5] if x < 16 else roof[4]
                elif x + y < 14:
                    col = aka[5] if y == 3 else roof[4]
                elif x < 19:
                    col = aka[4] if y == 3 else brk[4]
                else:
                    col = brk[3]
                c.set(x, y, col)

    # Charming retro brick/copper flue cap on roof left-back (x=5..7, y=1..4)
    c.hline(5, 7, 1, kuro[2])
    c.set(5, 1, kuro[4])
    c.rect(5, 2, 7, 4, brk[3])
    c.set(5, 2, brk[5]); c.set(5, 3, brk[4])
    c.vline(8, 2, 4, brk[1])  # roof cast shadow

    # --- 3/4 Red & Cream Striped Street Canvas Awning (y=7..11, x=1..29) ---
    for x in range(1, 30):
        if x == 1:
            c.set(x, 7, maple[1])
            c.set(x, 8, red[2])
            c.set(x, 9, red[2])
            c.set(x, 10, maple[1])
            continue
        if x == 29:
            for yy in range(7, 11):
                c.set(x, yy, maple[0])
            continue
        stripe_idx = (x - 2) // 3
        in_stripe = (x - 2) % 3
        is_red = (stripe_idx % 2 == 0)
        shd = 1 if x >= 21 else 0
        if is_red:
            c.set(x, 7, red[4 - shd] if x < 14 else red[3 - shd])
            c.set(x, 8, red[4 - shd])
            c.set(x, 9, red[3 - shd])
            c.set(x, 10, red[2] if not shd else maple[1])
            if in_stripe in (0, 1):
                c.set(x, 11, red[2] if not shd else maple[1])
            else:
                c.set(x, 11, dw[0])
        else:
            c.set(x, 7, cream[6] if not shd else cream[5])
            c.set(x, 8, cream[5] if not shd else cream[4])
            c.set(x, 9, cream[5] if not shd else cream[4])
            c.set(x, 10, cream[3] if not shd else cream[2])
            if in_stripe in (0, 1):
                c.set(x, 11, cream[3] if not shd else cream[2])
            else:
                c.set(x, 11, dw[0])

    # --- Retro Brick Piers + Hanging Tabako Plaque (y=12..28) ---
    for y in range(12, 29):
        # Left brick pilaster (x=2..4)
        c.set(2, y, brk[1] if y % 2 == 0 else brk[0])
        mortar = (y % 3 == 0)
        c.set(3, y, cream[3] if mortar else (brk[5] if y % 2 == 1 else brk[4]))
        c.set(4, y, brk[3] if mortar else (brk[4] if y % 2 == 0 else brk[3]))
        # Right brick pilaster (x=26..28)
        c.set(26, y, cream[2] if mortar else (brk[4] if y % 2 == 1 else brk[3]))
        c.set(27, y, brk[2] if mortar else brk[3])
        c.set(28, y, brk[0])

    # Vintage protruding red enamel "たばこ" side sign on left pier (x=1..3, y=13..17)
    c.rect(1, 13, 3, 17, maple[1])
    c.vline(2, 13, 16, red[4])
    c.set(2, 14, white[6]); c.set(2, 15, white[5]); c.set(2, 16, white[6])
    c.hline(1, 3, 17, maple[0])

    # --- Warm Wooden Counter Window, Glowing Lantern & Tobacco Showcase (y=12..20, x=5..25) ---
    # Deep warm interior shadow under scalloped valence
    c.rect(5, 12, 17, 20, dw[1])
    c.hline(5, 17, 12, dw[0])

    # Glowing interior paper lantern (x=8..11, y=13..16) casting warm amber tint!
    c.hline(9, 10, 12, dw[2])
    lantern_px = [
        (8, 13, org[3]), (9, 13, yel[5]), (10, 13, yel[5]), (11, 13, org[3]),
        (8, 14, org[4]), (9, 14, white[6]), (10, 14, yel[5]), (11, 14, org[4]),
        (8, 15, red[3]), (9, 15, yel[4]), (10, 15, org[4]), (11, 15, red[3]),
    ]
    for lx, ly, lcol in lantern_px:
        c.set(lx, ly, lcol)
    # Warm ambient lantern glow tint on wooden interior wall around lantern
    for gx, gy in [(6, 14), (7, 14), (12, 14), (13, 14), (7, 15), (12, 15), (9, 16), (10, 16)]:
        c.set(gx, gy, cha[4] if gy == 14 else cha[3])

    # Stocked wooden shelves inside window: dagashi jars, snack boxes & comic books (x=5..17, y=16..20)
    c.hline(5, 17, 17, wood[3])  # middle wooden shelf
    # Glass candy jars & snack tins on shelf (y=15..16)
    c.set(5, 15, glass[5]); c.set(5, 16, pnk[4])
    c.set(6, 15, glass[6]); c.set(6, 16, org[4])
    c.set(14, 15, yel[4]);  c.set(15, 15, red[4]); c.set(16, 15, cream[5])
    c.set(14, 16, org[3]);  c.set(15, 16, red[3]); c.set(16, 16, grn[4])
    # Stacked colorful manga/comics & snacks along front window sill (y=18..20)
    comics = [
        (5, 18, yel[5]), (6, 18, red[4]),   (7, 18, white[6]),
        (5, 19, yel[4]), (6, 19, red[3]),   (7, 19, blue[4]),
        (8, 19, grn[4]), (9, 19, white[5]), (10, 19, org[4]),
        (12, 18, pnk[4]), (13, 18, white[6]), (14, 18, blue[4]), (15, 18, yel[5]), (16, 18, red[4]),
        (12, 19, pnk[3]), (13, 19, cream[5]), (14, 19, blue[3]), (15, 19, org[4]), (16, 19, grn[3]),
    ]
    for cx, cy, ccol in comics:
        c.set(cx, cy, ccol)
    c.hline(5, 17, 20, wood[2])

    # Right-Side Vintage Wooden-Framed Glass Tobacco Showcase (x=18..25, y=12..20)
    c.rect(18, 12, 25, 20, wood[2])
    c.vline(18, 12, 20, cedar[4])  # wooden mullion divider
    c.vline(25, 12, 20, wood[1])
    # Classic red "タバコ" header banner at top of case (y=13..14)
    c.hline(19, 24, 13, red[4])
    c.set(20, 13, white[6]); c.set(22, 13, white[6]); c.set(24, 13, white[5])
    c.hline(19, 24, 14, red[2])
    # Glazed cigarette pack display rows (y=15..19)
    c.rect(19, 15, 24, 19, glass[1])
    pack_rows = [
        (15, [white[6], red[4], navy[3], yel[5], grn[4], white[5]]),
        (17, [red[4], white[5], blue[4], white[6], org[4], navy[3]]),
        (19, [grn[4], yel[4], white[6], red[3], cream[5], blue[3]]),
    ]
    for py, pcols in pack_rows:
        for dx, pcol in enumerate(pcols):
            c.set(19 + dx, py, pcol)
        if py < 19:
            c.hline(19, 24, py + 1, cedar[3])  # warm wood shelf lip
    # Glass reflection glint on tobacco case
    c.set(19, 15, glass[6]); c.set(20, 16, white[6])
    c.hline(18, 25, 20, wood[3])

    # --- Protruding Warm Varnished Wooden Counter Shelf (y=21..23, x=1..28) ---
    for x in range(1, 29):
        if x == 1:
            c.set(x, 21, wood[1])
            c.set(x, 22, dw[1])
            continue
        if x == 28:
            c.set(x, 21, wood[2])
            c.set(x, 22, wood[0])
            continue
        c.set(x, 21, cedar[6] if (x < 14 and x % 4 != 0) else (cedar[5] if x < 22 else cedar[4]))
        c.set(x, 22, wood[4] if x < 18 else wood[3])
    c.hline(2, 27, 23, dw[0])  # crisp overhang shadow

    # --- Glazed Retro Ceramic Tiled Lower Apron (y=24..28, x=5..25) ---
    for y in range(24, 29):
        for x in range(5, 26):
            # Mortar grid lines every 3px horizontally & every 2px vertically
            if y in (26, 28) or ((x - 5) % 3 == 0):
                c.set(x, y, brk[1] if x >= 19 else brk[2])
            else:
                tile_ix = ((x - 5) // 3 + (0 if y < 26 else 1)) % 2
                if tile_ix == 0:
                    c.set(x, y, cream[4] if x < 18 else cream[3])
                else:
                    c.set(x, y, aka[5] if (x < 15 and y == 24) else aka[4])

    # Vintage enameled retro beverage/tobacco plaque centered on tiled apron (x=12..17, y=25..27)
    c.rect(12, 25, 17, 27, navy[1])
    c.hline(13, 16, 25, cream[6])
    c.set(13, 26, red[4]); c.set(14, 26, red[4]); c.set(15, 26, yel[5]); c.set(16, 26, white[5])

    # Grounded stone curb plinth at y=29
    for x in range(2, 29):
        if x == 28:
            c.set(x, 29, stone[0])
        elif x % 5 == 0:
            c.set(x, 29, stone[1])
        else:
            c.set(x, 29, stone[3] if x < 15 else stone[2])

    return c.save("mc-ogv2-prop-kiosk-b.png")


# =============================================================================
# 3. mc-ogv2-prop-kiosk-c.png (32x32, 2x2)
#    Modern urban coffee & ticket micro-kiosk (sleek dark-slate & teal canopy,
#    espresso counter window, illuminated menu panel & crisp steel counter)
# =============================================================================
def gen_kiosk_c() -> Path:
    c = Canvas(32, 32)
    kuro, steel, cw, white = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    teal, glass, blue = R["teal"], R["glass"], R["blue"]
    wood, cedar = R["wood"], R["cedar"]
    yel, org, red, cream = R["yellow"], R["orange"], R["red"], R["cream"]

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(3, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(13, 30):
        c.shadow(29, y, inner=(y >= 16))
        if y >= 19:
            c.shadow(30, y, inner=False)

    # --- 3/4 Sleek Cantilevered Dark-Slate & Skylight Canopy Roof (y=2..8, x=1..29) ---
    c.hline(2, 28, 2, kuro[1])
    for y in range(3, 9):
        for x in range(1, 30):
            if y == 3 and x in (1, 29):
                c.set(x, y, kuro[1] if x == 1 else kuro[0])
                continue
            if x == 1:
                c.set(x, y, kuro[3] if y < 8 else kuro[4])
            elif x == 29:
                c.set(x, y, kuro[0])
            elif y == 8:
                # Razor-crisp sunlit dark-slate roof brow above teal fascia
                c.set(x, y, kuro[5] if x < 14 else (kuro[4] if x < 23 else kuro[2]))
            elif x in (2, 10, 19, 28):
                # Anodized dark-slate structural canopy ribs
                c.set(x, y, kuro[4] if (x <= 10 and y < 6) else kuro[2])
            else:
                # 3 Inset tinted glass skylight bays: (3..9), (11..18), (20..27), y=3..7
                diag = (x + y) % 7
                if y == 3:
                    col = kuro[1]
                elif diag == 0 and x < 24:
                    col = glass[5]
                elif diag == 1 and x < 25:
                    col = teal[3] if x > 10 else glass[4]
                elif y <= 5:
                    col = glass[2]
                else:
                    col = glass[3] if x < 19 else glass[1]
                c.set(x, y, col)

    # --- Modern Teal Architectural Fascia & Signage Band (y=9..10, x=1..29) ---
    for x in range(1, 30):
        if x == 1:
            c.set(x, 9, teal[3]); c.set(x, 10, teal[1])
        elif x == 29:
            c.set(x, 9, teal[0]); c.set(x, 10, teal[0])
        else:
            c.set(x, 9, teal[4] if x < 16 else teal[3])
            c.set(x, 10, teal[2] if x < 20 else teal[1])

    # Minimal white coffee cup icon on fascia left (x=4..5, y=9..10) + wordmark + TICKET badge
    c.set(4, 9, white[6]); c.set(5, 9, white[6])
    c.set(4, 10, cw[4]);   c.set(5, 10, teal[4])
    for wx in (8, 10, 11, 13, 15, 16):
        c.set(wx, 9, white[6])
        c.set(wx, 10, teal[5] if wx in (8, 13) else teal[3])
    # Crisp yellow/dark "TICKET" pill badge on fascia right (x=22..26, y=9..10)
    c.hline(22, 26, 9, yel[5])
    c.hline(22, 26, 10, yel[3])
    c.set(23, 9, kuro[1]); c.set(25, 9, kuro[1])

    # Deep recessed soffit with warm pinpoint LED downlights (y=11, x=2..28)
    c.hline(2, 28, 11, kuro[0])
    for lx in (6, 14, 24):
        c.set(lx, 11, yel[5])
        c.set(lx + 1, 11, cream[4])

    # --- Main Architectural Body (y=12..20, x=2..28) ---
    c.rect(2, 12, 28, 20, kuro[2])
    c.vline(2, 12, 28, kuro[1])
    c.vline(3, 12, 28, kuro[3])
    c.vline(27, 12, 28, kuro[1])
    c.vline(28, 12, 28, kuro[0])

    # 1) Left Illuminated Menu Lightbox Panel (x=4..9, y=13..19)
    c.rect(4, 13, 9, 19, kuro[0])
    c.rect(5, 13, 8, 18, white[6])
    c.hline(5, 8, 13, teal[3])          # teal menu header
    c.set(5, 14, cw[5]); c.set(8, 14, cw[4])
    c.set(5, 15, org[4]); c.set(5, 16, cha_col := wood[4])  # iced latte cup photo!
    # Neat tiny menu text & price lines
    c.set(7, 15, kuro[3]); c.set(8, 15, steel[4])
    c.set(7, 16, kuro[2]); c.set(8, 16, teal[3])
    c.set(5, 17, kuro[3]); c.set(6, 17, steel[4]); c.set(8, 17, org[3])
    c.set(5, 18, teal[4]); c.set(6, 18, cw[4]);    c.set(7, 18, kuro[3]); c.set(8, 18, cw[4])

    # 2) Center Espresso Counter Window (x=10..20, y=12..20)
    c.hline(10, 20, 12, kuro[0])
    # Warm vertical cedar wood-slat barista wall backdrop (y=13..18)
    for y in range(13, 19):
        for x in range(10, 21):
            if y == 13:
                c.set(x, y, cream[5] if x in (13, 14, 15) else cedar[5])
            else:
                c.set(x, y, cedar[4] if (x % 2 == 0) else wood[2])

    # Commercial Brushed-Chrome Espresso Machine (x=11..15, y=15..20)
    c.set(12, 15, white[6]); c.set(14, 15, white[6])  # stacked white ceramic cups on warmer!
    c.hline(11, 15, 16, white[6])
    c.set(15, 16, steel[5])
    c.hline(11, 15, 17, steel[5])
    c.set(11, 17, teal[4]); c.set(15, 17, red[4])     # pressure gauge / power lamp
    c.set(11, 18, steel[4]); c.set(12, 18, kuro[0]); c.set(13, 18, steel[3]); c.set(14, 18, kuro[0]); c.set(15, 18, steel[3])
    c.hline(11, 15, 19, steel[2])
    c.set(12, 19, white[6]); c.set(14, 19, cream[5])  # espresso shot cups!
    c.hline(11, 15, 20, steel[4])

    # Clear Acrylic Pastry Case & Takeaway Coffee Cups (x=16..20, y=16..20)
    c.set(16, 19, white[6]); c.set(16, 20, teal[3])   # takeaway cup w/ teal sleeve!
    c.rect(17, 16, 20, 20, glass[2])
    c.hline(17, 20, 16, glass[6])                     # acrylic case top edge
    c.set(17, 17, white[6])                           # specular glint
    c.set(18, 17, org[4]); c.set(19, 17, yel[4])      # top shelf croissants
    c.hline(17, 20, 18, steel[5])
    c.set(18, 19, cream[5]); c.set(19, 19, org[3])    # lower shelf pastries
    c.hline(17, 20, 20, steel[3])

    # 3) Right Automated Ticket / Smart-Order Touch Kiosk (x=22..26, y=13..20)
    c.vline(21, 12, 20, kuro[1])
    c.rect(22, 13, 26, 20, kuro[0])
    # Glowing cyan/teal high-contrast touchscreen (x=23..25, y=14..17)
    c.hline(23, 25, 13, teal[2])
    c.set(23, 14, glass[6]); c.set(24, 14, teal[5]);  c.set(25, 14, teal[4])
    c.set(23, 15, white[6]); c.set(24, 15, yel[5]);   c.set(25, 15, teal[3])  # ticket UI buttons
    c.set(23, 16, teal[4]);  c.set(24, 16, white[6]); c.set(25, 16, blue[4])
    c.hline(23, 25, 17, teal[2])
    # IC-card reader & white ticket stub dispenser slot (y=18..19)
    c.set(23, 18, yel[4]); c.set(24, 18, kuro[2]); c.set(25, 18, teal[4])
    c.set(23, 19, kuro[1]); c.set(24, 19, white[6]); c.set(25, 19, kuro[1])

    # --- Crisp Brushed-Steel Counter & Fluted Dark-Slate/Teal Cladding (y=21..29) ---
    # Cantilevered stainless counter across service window (x=9..21, y=21..22)
    c.hline(9, 21, 21, white[6])
    c.set(9, 21, cw[5]); c.set(21, 21, cw[4])
    c.hline(9, 21, 22, steel[4])
    c.hline(9, 21, 23, kuro[0])  # crisp overhang shadow

    # Side dark-slate piers (x=3..8 and x=22..26, y=21..28) + center steel apron (x=9..21, y=24..28)
    for y in range(21, 29):
        for x in range(3, 27):
            if 9 <= x <= 21 and y <= 23:
                continue
            if y == 27 and 4 <= x <= 26:
                # Sleek architectural teal accent inlay strip!
                c.set(x, y, teal[4] if x < 15 else teal[3])
                continue
            if 9 <= x <= 21:
                # Brushed stainless steel center apron
                if x in (9, 15, 21):
                    c.set(x, y, steel[3])
                elif y == 24:
                    c.set(x, y, cw[4] if x < 16 else steel[5])
                else:
                    c.set(x, y, steel[5] if x < 15 else steel[4])
            else:
                # Vertical fluted matte dark-slate architectural panels
                c.set(x, y, kuro[3] if (x % 2 == 1 and x < 22) else (kuro[2] if x % 2 == 1 else kuro[1]))

    # Grounded dark-slate plinth at y=29
    c.hline(2, 28, 29, kuro[0])
    c.hline(3, 18, 29, kuro[1])

    return c.save("mc-ogv2-prop-kiosk-c.png")


# =============================================================================
# 4. mc-ogv2-prop-newsstand-a.png (16x32, 1x2)
#    Sidewalk Japanese newspaper & weekly magazine wire rack (dark-blue metal
#    slanted 3-tier stand packed with colorful magazines & papers, rain hood)
# =============================================================================
def gen_newsstand_a() -> Path:
    c = Canvas(16, 32)
    navy, blue = R["navy"], R["blue"]
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    red, org, yel, grn, pnk, teal, cream = (
        R["red"], R["orange"], R["yellow"], R["green"], R["pink"], R["teal"], R["cream"]
    )
    kuro = R["kuro"]

    # --- Ground contact shadow (bottom-right) ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(18, 29):
        c.shadow(13, y, inner=(y >= 22))
        if y >= 24:
            c.shadow(14, y, inner=False)

    # --- 3/4 Curved Dark-Blue Metal Rain Hood (y=5..10, x=1..12) ---
    c.hline(2, 11, 5, navy[1])
    c.set(11, 5, navy[0])
    for y in range(6, 10):
        for x in range(1, 13):
            if y == 6 and x in (1, 12):
                c.set(x, y, navy[2] if x == 1 else navy[0])
                continue
            if x == 1:
                c.set(x, y, blue[3] if y < 9 else navy[2])
            elif x == 12:
                c.set(x, y, navy[0])
            elif x == 7 and y in (6, 7, 8):
                # Subtle stamped center rib on metal rain hood
                c.set(x, y, blue[3] if y < 8 else navy[3])
            elif x + y < 12:
                c.set(x, y, blue[5] if (x < 5 and y == 6) else blue[4])
            elif x < 9:
                c.set(x, y, blue[3] if y < 9 else navy[3])
            else:
                c.set(x, y, navy[2])

    # Front hood nameplate valence (y=10, x=1..12) + crisp white/yellow press header
    c.hline(1, 12, 10, blue[2])
    c.set(1, 10, navy[1]); c.set(12, 10, navy[0])
    c.set(3, 10, yel[5]); c.set(4, 10, white[6]); c.set(6, 10, white[6]); c.set(7, 10, cw[5]); c.set(9, 10, white[6]); c.set(10, 10, red[4])
    # Under-hood shadow at y=11
    c.hline(1, 12, 11, navy[0])

    # --- Slanted 3-Tier Dark-Blue Tubular & Wire Display Stand (y=11..26, x=1..13) ---
    # Left tubular rail (x=1) & right 3/4 A-frame side depth (x=12 front rail, x=13 rear strut)
    for y in range(11, 27):
        c.set(1, y, navy[1] if y % 4 == 0 else navy[2])
        c.set(12, y, navy[2] if y < 22 else navy[1])
        if y >= 14:
            c.set(13, y, navy[0])

    # Tier 1 (y=12..15, x=2..11): Folded Morning & Sports Newspapers
    # 3/4 folded paper top thickness edge (y=12)
    for x, col in [
        (2, white[6]), (3, white[6]), (4, cw[5]),
        (5, navy[1]),
        (6, white[6]), (7, cw[5]), (8, white[6]),
        (9, cream[6]), (10, white[5]), (11, cw[4]),
    ]:
        c.set(x, 12, col)
    # Newspaper mastheads & columns (y=13..14)
    tier1_rows = [
        (13, [red[4], white[6], red[3], navy[1], blue[4], white[5], cw[4], teal[3], cream[5], white[5]]),
        (14, [white[5], cw[4], white[5], navy[1], cw[4], white[5], blue[3], cream[4], cw[4], cream[4]]),
    ]
    for ty, tcols in tier1_rows:
        for dx, tcol in enumerate(tcols):
            c.set(2 + dx, ty, tcol)
    # Metallic wire pocket retainer bar (y=15)
    for x in range(2, 12):
        c.set(x, 15, steel[5] if x < 6 else (steel[4] if x < 9 else steel[3]))

    # Tier 2 (y=16..20, x=2..11): Colorful Illustrated Weekly Magazines
    c.hline(2, 11, 16, navy[0])
    for x, col in [
        (2, yel[5]), (3, white[6]), (4, yel[5]),
        (5, pnk[5]), (6, white[6]), (7, pnk[4]),
        (8, navy[1]),
        (9, white[6]), (10, grn[5]), (11, cw[5]),
    ]:
        c.set(x, 16, col)
    tier2_rows = [
        (17, [yel[5], red[4], org[4], pnk[4], white[6], pnk[5], navy[1], blue[4], grn[4], white[5]]),
        (18, [org[4], yel[5], red[3], pnk[3], cream[5], pnk[4], navy[1], grn[4], white[6], blue[3]]),
        (19, [yel[4], org[3], yel[4], red[3], pnk[3], white[5], navy[1], grn[3], blue[3], cw[4]]),
    ]
    for ty, tcols in tier2_rows:
        for dx, tcol in enumerate(tcols):
            c.set(2 + dx, ty, tcol)
    # Wire grid retainer bar (y=20)
    for x in range(2, 12):
        c.set(x, 20, cw[4] if x in (3, 7) else (steel[5] if x < 7 else steel[3]))

    # Tier 3 (y=21..26, x=2..11): Thick Comic Anthologies & Tabloids
    for x, col in [
        (2, white[6]), (3, cream[6]), (4, white[5]),
        (5, cream[6]), (6, white[6]), (7, yel[5]),
        (8, navy[1]),
        (9, white[6]), (10, cw[5]), (11, white[5]),
    ]:
        c.set(x, 21, col)
    tier3_rows = [
        (22, [blue[4], white[6], yel[4], red[4], org[4], yel[5], navy[1], teal[4], yel[5], white[5]]),
        (23, [blue[3], yel[5], blue[4], org[4], white[6], red[3], navy[1], teal[3], white[5], navy[3]]),
        (24, [navy[3], white[5], blue[2], red[3], yel[4], org[3], navy[1], navy[2], teal[3], cw[3]]),
    ]
    for ty, tcols in tier3_rows:
        for dx, tcol in enumerate(tcols):
            c.set(2 + dx, ty, tcol)
    # Lower wire retainer (y=25) & dark-blue bottom tray lip (y=26)
    for x in range(2, 12):
        c.set(x, 25, steel[5] if x < 6 else steel[4])
        c.set(x, 26, navy[3] if x < 6 else navy[2])
    c.set(1, 26, navy[2]); c.set(12, 26, navy[0]); c.set(13, 26, navy[0])

    # --- Tubular Legs, Wire Under-Brace & Caster Wheels (y=27..29) ---
    c.hline(3, 10, 27, steel[2])  # lower wire stretcher rod
    # Left front leg + caster (x=2..3)
    c.set(2, 27, blue[2]); c.set(3, 27, navy[1])
    c.set(2, 28, navy[2]); c.set(3, 28, kuro[2])
    c.set(2, 29, kuro[1]); c.set(3, 29, kuro[0])
    # Right front leg + caster (x=10..11) + rear A-frame foot (x=12..13)
    c.set(10, 27, navy[2]); c.set(11, 27, navy[0]); c.set(12, 27, navy[1]); c.set(13, 27, kuro[0])
    c.set(10, 28, navy[1]); c.set(11, 28, kuro[1]); c.set(12, 28, kuro[0])
    c.set(10, 29, kuro[1]); c.set(11, 29, kuro[0])

    return c.save("mc-ogv2-prop-newsstand-a.png")


# =============================================================================
# 5. mc-ogv2-prop-newsstand-b.png (16x32, 1x2)
#    Classic curbside coin-operated newspaper vending box (red/cream enameled
#    steel box, clear glass front window w/ stacked papers, coin mech & stand)
# =============================================================================
def gen_newsstand_b() -> Path:
    c = Canvas(16, 32)
    red, maple, aka, org, yel = R["red"], R["maple"], R["aka"], R["orange"], R["yellow"]
    cream, stone = R["cream"], R["stone"]
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    glass, blue, navy = R["glass"], R["blue"], R["navy"]

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(25, 29):
        c.shadow(13, y, inner=True)
        c.shadow(14, y, inner=False)

    # --- 3/4 Enameled Crimson-Red Top Hood (y=7..12, x=1..13) ---
    c.hline(2, 12, 7, maple[1])
    c.set(12, 7, maple[0])
    for y in range(8, 13):
        for x in range(1, 14):
            if y == 8 and x in (1, 13):
                c.set(x, y, red[2] if x == 1 else maple[0])
                continue
            if x == 1:
                c.set(x, y, red[3] if y < 12 else red[4])
            elif x == 13:
                c.set(x, y, maple[0])
            elif y == 12:
                # Glossy front-top steel brow bevel catching top-left sun
                c.set(x, y, red[5] if x < 7 else (red[4] if x < 11 else red[2]))
            else:
                if x + y < 13:
                    col = red[5] if (x in (3, 4) and y == 8) else red[4]
                elif x < 10:
                    col = red[3]
                else:
                    col = red[2]
                c.set(x, y, col)

    # Embossed edition badge frame on top hood (x=4..9, y=9..10)
    c.rect(4, 9, 9, 10, maple[2])
    c.set(5, 9, cream[6]); c.set(6, 9, white[6]); c.set(7, 9, yel[5]); c.set(8, 9, cream[5])
    c.hline(5, 8, 10, red[4])

    # --- Vintage Cream-Enamel Nameplate Band (y=13, x=1..13) ---
    c.hline(2, 12, 13, cream[6])
    c.set(1, 13, cream[2]); c.set(12, 13, cream[4]); c.set(13, 13, stone[0])
    # Crisp morning-edition masthead blocks
    c.set(3, 13, red[3]); c.set(4, 13, navy[2]); c.set(6, 13, navy[2]); c.set(7, 13, navy[3]); c.set(9, 13, red[3])

    # --- Two-Tone Cream & Red Enameled Cabinet Body (y=14..24, x=1..13) ---
    for y in range(14, 23):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, cream[2] if y < 20 else cream[1])
            elif x == 13:
                c.set(x, y, stone[0])
            elif y == 14:
                c.set(x, y, cream[4] if x < 10 else cream[3])
            else:
                c.set(x, y, cream[5] if x == 2 else (cream[4] if x < 10 else cream[3]))

    # Clear Glass Pull-Down Door Window (x=2..9, y=15..22)
    c.rect(2, 15, 9, 22, steel[1])  # rubber/steel window gasket
    # Chrome pull-handle bar across top of door (x=4..7, y=15)
    c.set(4, 15, white[6]); c.set(5, 15, white[6]); c.set(6, 15, cw[5]); c.set(7, 15, steel[5])
    # Upper dark interior + clear glass diagonal specular glints (y=16..17, x=3..8)
    c.rect(3, 16, 8, 17, glass[1])
    c.set(3, 16, white[6]); c.set(4, 17, glass[6]); c.set(6, 16, glass[5])

    # Stacked Morning Newspapers Visible Through Glass (y=18..21, x=3..8)
    # Tilted top front-page sheet (y=18..19)
    c.set(3, 18, white[6]); c.set(4, 18, navy[2]); c.set(5, 18, navy[2]); c.set(6, 18, white[6]); c.set(7, 18, red[4]);  c.set(8, 18, white[5])
    c.set(3, 19, white[6]); c.set(4, 19, blue[4]); c.set(5, 19, blue[3]); c.set(6, 19, cw[4]);    c.set(7, 19, white[5]); c.set(8, 19, cw[3])
    # Compressed horizontal stack of crisp folded morning papers (y=20..21)
    c.set(3, 20, cw[4]);    c.set(4, 20, white[5]); c.set(5, 20, cw[3]);    c.set(6, 20, white[5]); c.set(7, 20, cw[3]);    c.set(8, 20, steel[5])
    c.set(3, 21, white[5]); c.set(4, 21, cw[3]);    c.set(5, 21, white[4]); c.set(6, 21, cw[3]);    c.set(7, 21, white[4]); c.set(8, 21, cw[2])

    # Right-Side Vertical Coin Mechanism Tower (x=10..12, y=15..22)
    c.rect(10, 15, 12, 22, steel[3])
    c.vline(10, 15, 22, steel[4])
    c.vline(12, 15, 22, steel[2])
    c.set(10, 15, yel[5]);  c.set(11, 15, white[6])  # 100-yen price window
    c.set(11, 17, kuro[0]); c.set(10, 17, white[6])  # coin insertion slot + chrome lip
    c.set(11, 18, org[4])                            # orange-red coin return button
    c.set(10, 20, steel[1]); c.set(11, 20, kuro[0])  # recessed coin-return cup
    c.set(10, 21, steel[5]); c.set(11, 21, cw[4])    # chrome coin cup lip

    # Enameled Red Lower Cabinet Skirt Bumper (y=23..24, x=1..13)
    c.hline(1, 13, 23, red[3])
    c.set(1, 23, red[2]); c.set(2, 23, red[4]); c.set(3, 23, red[4]); c.set(13, 23, maple[0])
    c.hline(1, 13, 24, maple[1])
    c.set(13, 24, maple[0])

    # --- Bolted Heavy Steel Pedestal Column & Sidewalk Flange (y=25..29) ---
    # Central square steel post + gussets (x=4..10, y=25..27)
    for y in range(25, 28):
        c.set(5, y, steel[2])
        c.set(6, y, cw[4] if y > 25 else steel[4])
        c.set(7, y, steel[3])
        c.set(8, y, steel[2])
        c.set(9, y, steel[0])
    c.set(4, 26, steel[2]); c.set(10, 26, steel[1])
    c.hline(5, 9, 25, steel[1])  # cabinet under-shadow on post

    # 3/4 Bolted Sidewalk Flange Base Plate (x=2..12, y=27..29)
    c.hline(3, 11, 27, steel[4])
    c.set(6, 27, cw[4]); c.set(7, 27, steel[3]); c.set(8, 27, steel[2])
    c.hline(2, 12, 28, steel[4])
    c.set(2, 28, steel[2]); c.set(4, 28, cw[4]); c.set(5, 28, cw[4]); c.set(12, 28, steel[1])
    c.hline(2, 12, 29, steel[1])
    c.set(11, 29, steel[0]); c.set(12, 29, steel[0])
    # 4 Gleaming Anchor Bolt Heads on Base Corners!
    c.set(3, 27, white[6]); c.set(11, 27, cw[5])
    c.set(3, 28, cw[5]);    c.set(11, 28, steel[5])

    return c.save("mc-ogv2-prop-newsstand-b.png")


# =============================================================================
# 6. mc-ogv2-prop-newsstand-c.png (16x32, 1x2)
#    Modern free-paper & neighborhood guide leaflet rack (sleek silver/teal
#    steel stand with 3 neat rows of bright color brochures & acrylic header)
# =============================================================================
def gen_newsstand_c() -> Path:
    c = Canvas(16, 32)
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    teal, glass, blue, navy = R["teal"], R["glass"], R["blue"], R["navy"]
    grn, fol, org, yel, red, pnk, cream = (
        R["green"], R["foliage"], R["orange"], R["yellow"], R["red"], R["pink"], R["cream"]
    )

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(20, 29):
        c.shadow(13, y, inner=(y >= 24))
        if y >= 25:
            c.shadow(14, y, inner=False)

    # --- 3/4 Angled Acrylic Top Header & Silver-Teal Crown (y=6..12, x=1..13) ---
    # Polished clear-acrylic top edge (y=6, x=3..11)
    c.hline(3, 10, 6, glass[6])
    c.set(3, 6, white[6]); c.set(4, 6, white[6])
    c.set(11, 6, steel[2])

    # Angled modern teal guide header behind clear acrylic (y=7..10, x=1..12)
    for y in range(7, 11):
        if y >= 8:
            c.set(1, y, steel[1])
        c.set(2, y, steel[2] if y == 7 else (cw[5] if y < 10 else steel[4]))
        c.set(11, y, teal[2] if y < 10 else teal[1])
        c.set(12, y, steel[1])
        for x in range(3, 11):
            if y == 10:
                c.set(x, y, teal[2] if x < 8 else teal[1])
            elif x + y <= 11:
                c.set(x, y, glass[6] if (x + y == 10) else teal[4])
            else:
                c.set(x, y, teal[3] if x < 9 else teal[2])

    # Crisp white "FREE" & yellow map-pin emblem on acrylic header (y=8..9)
    c.set(4, 8, white[6]); c.set(6, 8, white[6]); c.set(7, 8, white[6]); c.set(9, 8, yel[5])
    c.set(4, 9, glass[6]); c.set(6, 9, glass[6]); c.set(9, 9, org[4])

    # 3/4 Silver-steel horizontal crown deck & teal trim bar (y=11..12, x=1..13)
    c.hline(2, 12, 11, cw[5])
    c.set(1, 11, steel[2]); c.set(11, 11, steel[4]); c.set(12, 11, steel[3]); c.set(13, 11, steel[0])
    c.hline(2, 12, 12, teal[3])
    c.set(1, 12, steel[2]); c.set(2, 12, cw[5]); c.set(12, 12, steel[2]); c.set(13, 12, steel[0])

    # --- Sleek Anodized Silver Side Rails (y=13..25, x=1..2 and x=12..13) ---
    for y in range(13, 26):
        c.set(1, y, steel[2] if y < 22 else steel[1])
        c.set(2, y, cw[5] if y < 20 else cw[4])
        c.set(12, y, steel[3] if y < 21 else steel[2])
        c.set(13, y, steel[0])

    # --- 3 Neat Rows of Bright Color Brochures Behind Acrylic Lips (x=3..11) ---
    # Row 1 (y=13..16): Park Green Guide | Orange Gourmet Map | Sky-Blue Transit Leaflet
    for x, col in [
        (3, white[6]), (4, white[6]), (5, cw[4]),
        (6, cream[6]), (7, white[6]), (8, yel[5]),
        (9, white[6]), (10, cw[5]), (11, steel[2]),
    ]:
        c.set(x, 13, col)
    row1 = [
        (14, [grn[5], white[6], grn[4], org[5], yel[5], org[4], blue[5], white[6], blue[4]]),
        (15, [grn[4], grn[3], white[5], org[4], white[6], red[3], blue[4], blue[3], cw[4]]),
    ]
    for ry, rcols in row1:
        for dx, rcol in enumerate(rcols):
            c.set(3 + dx, ry, rcol)
    # Clear acrylic pocket front bar (y=16)
    c.hline(3, 11, 16, glass[5])
    c.set(3, 16, teal[4]); c.set(4, 16, white[6]); c.set(5, 16, glass[6]); c.set(11, 16, teal[3])

    # Row 2 (y=17..20): Sakura Pink Flyer | Mint/Teal Town Paper | Sunny Yellow Guide
    for x, col in [
        (3, pnk[5]), (4, white[6]), (5, cw[4]),
        (6, white[6]), (7, cw[5]), (8, teal[5]),
        (9, yel[5]), (10, white[6]), (11, steel[2]),
    ]:
        c.set(x, 17, col)
    row2 = [
        (18, [pnk[5], white[6], pnk[4], teal[5], white[6], teal[4], yel[5], red[4], yel[4]]),
        (19, [pnk[4], pnk[3], cream[5], teal[4], teal[3], cw[4], yel[4], white[6], org[4]]),
    ]
    for ry, rcols in row2:
        for dx, rcol in enumerate(rcols):
            c.set(3 + dx, ry, rcol)
    c.hline(3, 11, 20, glass[5])
    c.set(3, 20, teal[4]); c.set(4, 20, glass[6]); c.set(8, 20, white[6]); c.set(11, 20, teal[3])

    # Row 3 (y=21..25): Indigo City Map | Coral Shopping Guide | Fresh Eco Leaflet
    for x, col in [
        (3, cw[5]), (4, white[6]), (5, cw[4]),
        (6, white[6]), (7, cream[5]), (8, cw[4]),
        (9, white[6]), (10, fol[6]), (11, steel[2]),
    ]:
        c.set(x, 21, col)
    row3 = [
        (22, [navy[4], yel[5], navy[3], red[4], white[6], org[4], fol[5], white[6], fol[4]]),
        (23, [navy[3], white[5], blue[3], red[3], cream[5], red[4], fol[4], grn[3], white[5]]),
    ]
    for ry, rcols in row3:
        for dx, rcol in enumerate(rcols):
            c.set(3 + dx, ry, rcol)
    c.hline(3, 11, 24, glass[5])
    c.set(4, 24, glass[6]); c.set(9, 24, glass[6])
    # Powder-coated teal steel lower frame bar (y=25, x=1..13)
    c.hline(2, 12, 25, teal[3])
    c.set(1, 25, steel[1]); c.set(2, 25, teal[4]); c.set(3, 25, teal[4]); c.set(12, 25, teal[2]); c.set(13, 25, steel[0])

    # --- Sleek Silver/Teal Steel Sled-Base Frame (y=26..29) ---
    # Left & right brushed aluminum T-legs (x=2..4 and x=10..12)
    for y in (26, 27):
        c.set(2, y, steel[1]); c.set(3, y, cw[4]); c.set(4, y, steel[2])
        c.set(10, y, steel[3]); c.set(11, y, steel[2]); c.set(12, y, steel[0])
    c.hline(5, 9, 27, steel[1])  # recessed rear cross-rail
    # Horizontal brushed-silver stabilizer bar across y=28
    c.hline(2, 12, 28, steel[4])
    c.set(2, 28, cw[5]); c.set(3, 28, cw[5]); c.set(4, 28, cw[4]); c.set(12, 28, steel[1])
    # Grounded sled feet with teal levelling pads at y=29
    c.set(2, 29, steel[1]); c.set(3, 29, teal[3]); c.set(4, 29, kuro[0])
    c.set(10, 29, steel[1]); c.set(11, 29, teal[2]); c.set(12, 29, kuro[0])

    return c.save("mc-ogv2-prop-newsstand-c.png")


def main() -> None:
    outputs = [
        gen_kiosk_a(),
        gen_kiosk_b(),
        gen_kiosk_c(),
        gen_newsstand_a(),
        gen_newsstand_b(),
        gen_newsstand_c(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
