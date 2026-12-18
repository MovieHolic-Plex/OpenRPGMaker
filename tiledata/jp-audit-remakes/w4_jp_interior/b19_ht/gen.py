#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 19 (`b19_ht`).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-ht-stone-lantern.png  (16x32, 1x2) - Carved granite stone lantern (toro)
  2. jp-ogv2-in-ht-tea-set-table.png  (32x16, 2x1) - Red urushi zataku low table & tea set
  3. jp-ogv2-in-ht-single-bed.png     (16x48, 1x3) - Business hotel single bed w/ reading lamp
  4. jp-ogv2-in-kitchen-sink.png      (16x32, 1x2) - Fitted system-kitchen sink & gooseneck tap
  5. jp-ogv2-in-kitchen-worktop.png   (16x32, 1x2) - Fitted system-kitchen stainless worktop
  6. jp-ogv2-in-kr-poster.png         (16x32, 1x2) - Framed karaoke promo poster (no text/people)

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
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-ht-stone-lantern.png (16x32, 1x2)
#    화강암 석등(石灯籠) — 꼭대기 보주, 처마 끝이 휜 삿갓 지붕(윗면이 보인다),
#    불빛 새는 화창, 받침대·기둥·밑돌.
# =============================================================================
def gen_stone_lantern() -> Path:
    c = Canvas(16, 32)
    st = R["stone"]       # 7 tones: warm-cool weathered granite
    ib = R["ibushi"]      # 8 tones: crisp grey carved granite accents
    fg = R["flagstone"]   # 6 tones: earthy stone speckle
    moss = R["moss"]      # subtle ryokan garden moss accent
    wood, dw = R["wood"], R["darkwood"]
    yel, org, crm, wht = R["yellow"], R["orange"], R["cream"], R["white"]

    # --- Ground contact shadow (bottom-right grounded footprint y=28..31) ---
    for x in range(4, 14):
        c.shadow(x, 31, inner=(5 <= x <= 12))
    for y in range(28, 31):
        c.shadow(13, y, inner=(y >= 29))
        if y >= 29:
            c.shadow(14, y, inner=False)

    # --- 6. Heavy Carved Granite Base Stone / Kiso (밑돌, x=3..12, y=26..30) ---
    # Visible 3/4 top bevel of base pedestal (y=26..27)
    c.hline(4, 11, 26, st[1])
    c.set(4, 26, st[3]); c.set(5, 26, st[5]); c.set(6, 26, st[5])
    c.set(9, 26, st[3]); c.set(10, 26, st[2])
    # Broad stepped base shoulder (y=27)
    c.set(3, 27, st[1])
    c.set(4, 27, st[6]); c.set(5, 27, st[6]); c.set(6, 27, ib[6]); c.set(7, 27, st[5])
    c.set(8, 27, st[4]); c.set(9, 27, ib[4]); c.set(10, 27, st[3]); c.set(11, 27, st[2])
    c.set(12, 27, st[0])
    # Carved granite front vertical plinth (y=28..29) with natural granite speckle & moss hint
    c.set(3, 28, st[1])
    c.set(4, 28, st[4]); c.set(5, 28, fg[4]); c.set(6, 28, st[3]); c.set(7, 28, ib[4])
    c.set(8, 28, st[3]); c.set(9, 28, st[2]); c.set(10, 28, moss[2]); c.set(11, 28, st[1])
    c.set(12, 28, st[0])

    c.set(3, 29, st[0])
    c.set(4, 29, st[3]); c.set(5, 29, st[2]); c.set(6, 29, fg[2]); c.set(7, 29, st[2])
    c.set(8, 29, ib[2]); c.set(9, 29, st[1]); c.set(10, 29, moss[1]); c.set(11, 29, ib[1])
    c.set(12, 29, st[0])
    # Crisp bottom stone contact edge (y=30)
    c.hline(3, 12, 30, ib[0])
    c.set(4, 30, st[0]); c.set(5, 30, st[1])

    # --- 5. Cylindrical Granite Pillar / Sao (기둥, x=5..10, y=21..26) ---
    for y in range(21, 27):
        if y == 21:
            # Shadow directly beneath middle platform overhang
            c.set(5, y, st[0]); c.set(6, y, st[2]); c.set(7, y, st[1])
            c.set(8, y, ib[1]); c.set(9, y, st[0]); c.set(10, y, ib[0])
        elif y == 23:
            # Carved central nodal ring (fushi) protruding 1px wider with sunlit top-left
            c.set(5, y, st[4]); c.set(6, y, st[6]); c.set(7, y, ib[6])
            c.set(8, y, st[4]); c.set(9, y, st[2]); c.set(10, y, st[0])
        elif y == 24:
            # Underside of nodal ring
            c.set(5, y, st[1]); c.set(6, y, st[3]); c.set(7, y, st[2])
            c.set(8, y, ib[2]); c.set(9, y, st[1]); c.set(10, y, ib[0])
        else:
            # Cylindrical shaft (x=5..10: outline at 5 & 10, 4px sculpted core 6..9)
            c.set(5, y, st[1])
            c.set(6, y, st[5])
            c.set(7, y, ib[5] if y == 22 else st[4])
            c.set(8, y, st[3] if y == 25 else ib[3])
            c.set(9, y, st[1])
            c.set(10, y, ib[0])

    # --- 4. Lotus-Carved Middle Platform / Chudai (받침대, x=3..12, y=18..20) ---
    # 3/4 rim catching warm lantern spill in center + cool top-left light on left!
    c.set(3, 18, st[1]); c.set(4, 18, st[5]); c.set(5, 18, st[6])
    c.set(6, 18, crm[4]); c.set(7, 18, crm[5]); c.set(8, 18, crm[4]); c.set(9, 18, st[4])
    c.set(10, 18, st[3]); c.set(11, 18, st[2]); c.set(12, 18, st[0])
    # Carved lotus-petal frieze (renge-za) at y=19
    c.set(3, 19, st[0])
    c.set(4, 19, st[4]); c.set(5, 19, st[2]); c.set(6, 19, st[5]); c.set(7, 19, st[2])
    c.set(8, 19, ib[5]); c.set(9, 19, st[2]); c.set(10, 19, st[3]); c.set(11, 19, st[1])
    c.set(12, 19, ib[0])
    # Stepped lower molding at y=20
    c.hline(4, 11, 20, st[0])
    c.set(5, 20, st[2]); c.set(6, 20, st[1]); c.set(8, 20, st[1])

    # --- 3. Firebox Chamber / Hibukuro (불빛 새는 화창, x=4..11, y=11..17) ---
    # Deep under-eave shadow band at y=11
    c.hline(4, 11, 11, ib[0])
    c.set(5, 11, st[1]); c.set(6, 11, dw[2])
    # Left & right carved stone corner pillars (x=4..5 and x=10..11, y=12..17)
    for y in range(12, 18):
        c.set(4, y, st[1] if y < 16 else st[0])
        c.set(5, y, st[5] if y < 15 else st[4])
        c.set(10, y, st[3] if y < 15 else st[2])
        c.set(11, y, ib[0])
    # Warm glowing shoji / lattice fire window (x=6..9, y=12..16)
    # Subtle lattice top lintel & glowing oil-wick flame gradient
    c.set(6, 12, org[3]); c.set(7, 12, yel[4]); c.set(8, 12, yel[3]); c.set(9, 12, org[2])
    c.set(6, 13, yel[4]); c.set(7, 13, yel[5]); c.set(8, 13, wht[6]); c.set(9, 13, yel[4])
    c.set(6, 14, org[4]); c.set(7, 14, yel[5]); c.set(8, 14, yel[5]); c.set(9, 14, org[4])
    c.set(6, 15, yel[4]); c.set(7, 15, org[4]); c.set(8, 15, yel[4]); c.set(9, 15, org[3])
    c.set(6, 16, org[2]); c.set(7, 16, org[3]); c.set(8, 16, org[3]); c.set(9, 16, wood[3])
    # Carved lower firebox sill (y=17, x=5..10) warmed by candle glow
    c.set(5, 17, st[4]); c.set(6, 17, crm[3]); c.set(7, 17, org[3])
    c.set(8, 17, crm[3]); c.set(9, 17, st[3]); c.set(10, 17, st[1])

    # --- 2. Swept 3/4 Kasagata Roof (처마 끝이 휜 삿갓 지붕 — 윗면이 보인다, x=1..14, y=4..10) ---
    # Broad visible 3/4 sloped granite roof surface (y=4..8) + upturned corner warabi-te eaves!
    S0, S1, S2, S3, S4, S5, S6 = st
    I0, I1, I2, I3, I4, I5, I6, I7 = ib
    M3, M4 = moss[3], moss[4]
    _ = CLEAR

    roof_rows: list[tuple[int, list[tuple[int, int, int, int]]]] = [
        # y=4: Upper sloped shoulder & lotus collar (ukebana) around finial base
        (4, [_,  _,  _,  _,  S2, S5, S6, S5, S4, S2, S1, _,  _,  _,  _,  _]),
        # y=5: Upper 3/4 granite roof slope (clean sunlit left facet -> shaded right facet)
        (5, [_,  _,  _,  S2, S6, I7, S6, S5, I5, S4, S3, S1, _,  _,  _,  _]),
        # y=6: Mid-upper 3/4 roof plane + curled warabi-te corner scrolls at x=1, 13!
        (6, [_,  S3, S4, S6, I7, S6, S5, I5, S4, M4, S3, S2, S2, S0, _,  _]),
        # y=7: Broad 3/4 roof deck + upturned flared eave tips at x=1..2 and x=13..14
        (7, [_,  S5, S6, I7, S6, S6, S5, I5, S4, M3, S3, I3, S3, S2, I0, _]),
        # y=8: Lower sloped roof apron curving into upturned eave corners
        (8, [_,  S2, S5, S6, S6, I6, S5, S5, I4, S4, S3, S2, S2, S1, I0, _]),
        # y=9: Crisp sunlit front eave fascia (nokiguchi) running across x=2..13
        (9, [_,  I0, S4, S6, S6, I6, S5, S5, S4, I4, S3, S2, S1, I0, _,  _]),
        # y=10: Deep carved underside eave soffit & corner shadow separating roof from firebox
        (10, [_, _,  I0, S0, S1, S1, I1, S1, S0, I0, S0, I0, _,  _,  _,  _]),
    ]
    for ry, row in roof_rows:
        for rx, col in enumerate(row):
            if col is not CLEAR:
                c.set(rx, ry, col)

    # --- 1. Top Jewel Finial / Hoju (꼭대기 보주, x=6..9, y=1..3) ---
    # Pointed onion-bud granite jewel catching crisp top-left light
    c.set(7, 1, st[5]); c.set(8, 1, st[2])
    c.set(6, 2, st[4]); c.set(7, 2, wht[5]); c.set(8, 2, st[4]); c.set(9, 2, st[1])
    c.set(6, 3, st[2]); c.set(7, 3, st[5]);  c.set(8, 3, st[3]); c.set(9, 3, ib[0])

    return c.save("jp-ogv2-in-ht-stone-lantern.png")


# =============================================================================
# 2. jp-ogv2-in-ht-tea-set-table.png (32x16, 2x1)
#    붉은빛 옻칠 좌탁(座卓) 2×1 — 왼쪽 칸에 검은 쟁반 위 급須 찻주전자와
#    찻잔 둘·과자 그릇, 오른쪽 칸 윗면은 비어 유카타·찻잔을 올린다.
# =============================================================================
def gen_tea_set_table() -> Path:
    c = Canvas(32, 16)
    mp = R["maple"]       # 6 tones: deep crimson-brown urushi lacquer
    aka = R["aka"]        # 8 tones: warm vermilion-chestnut lacquer highlights
    red = R["red"]        # 6 tones: rich shu-nuri lacquer sheen
    cha = R["cha"]        # 8 tones: warm Tokoname clay & wood undertones
    dw = R["darkwood"]    # 6 tones: deep lacquer shadows & leg outlines
    kuro = R["kuro"]      # 8 tones: glossy black lacquer tea tray
    wht, cw = R["white"], R["coolwhite"]
    grn, fol = R["green"], R["foliage"]
    pnk, yel, stw = R["pink"], R["yellow"], R["straw"]

    # --- Ground contact shadow under low zataku & behind legs (y=13..15) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(4 <= x <= 28))
    for x in range(3, 8):
        c.shadow(x, 15, inner=(4 <= x <= 6))
    for x in range(25, 30):
        c.shadow(x, 15, inner=(26 <= x <= 28))
    for x in range(8, 25):
        c.shadow(x, 15, inner=False)
    for y in range(6, 15):
        c.shadow(30, y, inner=(y >= 11))

    # --- 3/4 Reddish Urushi Lacquered Zataku Tabletop (x=1..29, y=2..10) ---
    # Back & side mitred frame outline
    c.hline(2, 28, 2, mp[0])
    c.set(1, 3, mp[0]); c.set(29, 3, dw[0])
    for y in range(4, 11):
        c.set(1, y, mp[1] if y < 8 else mp[0])
        c.set(29, y, dw[0])

    # Sunlit top-back mitred frame rail (kamachi, y=3, x=2..28)
    for x in range(2, 29):
        if x < 12:
            c.set(x, 3, aka[5] if x % 5 != 0 else aka[6])
        elif x < 22:
            c.set(x, 3, aka[4] if x != 15 else mp[3])
        else:
            c.set(x, 3, mp[4] if x < 26 else mp[3])

    # Sunlit left frame stile (x=2, y=4..9) & shaded right stile (x=28, y=4..9)
    for y in range(4, 10):
        c.set(2, y, aka[5] if y < 7 else aka[4])
        c.set(28, y, mp[2] if y < 7 else mp[1])

    # Inner sunken/framed lustrous reddish urushi panel (x=3..27, y=4..8)
    # Right side (x=16..27) is open mirror-polished urushi with subtle wood-grain sheen!
    for y in range(4, 9):
        for x in range(3, 28):
            # Subtle diagonal gloss reflection & warm keyaki wood grain under translucent tamenuri lacquer
            diag = x + y * 2
            grain = (x * 3 + y * 5) % 11
            if 24 <= diag <= 27 and 4 <= y <= 7:
                # Soft mirror-lacquer diagonal specular band across open right side
                col = aka[5] if y <= 5 else aka[4]
            elif diag < 22:
                col = mp[4] if grain not in (0, 5) else aka[4]
            elif diag > 36:
                col = mp[2] if grain != 2 else mp[1]
            else:
                col = mp[3] if grain not in (1, 7) else (mp[4] if y < 6 else mp[2])
            c.set(x, y, col)

    # Subtle recessed panel inner groove along y=4 and y=8 for joinery richness
    for x in range(16, 28):
        if x % 4 == 0:
            c.set(x, 4, mp[2])
        if x % 5 == 2:
            c.set(x, 8, mp[2])

    # Crisp 3/4 front tabletop bevel & thickness (y=9..10, x=2..28)
    for x in range(2, 29):
        # y=9: bright sunlit front arris of polished red lacquer
        if x < 10:
            c.set(x, 9, aka[6] if x in (3, 4, 5) else aka[5])
        elif x < 21:
            c.set(x, 9, aka[5] if x % 4 != 0 else red[4])
        else:
            c.set(x, 9, aka[4] if x < 26 else mp[3])
        # y=10: vertical edge of thick tabletop slab
        c.set(x, 10, mp[2] if x < 18 else mp[1])

    # --- Sculpted Under-Table Apron (maku-ita) & 4 Sturdy Zataku Legs (y=11..14) ---
    # Recessed shadow groove directly under tabletop overhang (y=11)
    c.hline(2, 28, 11, dw[1])
    # Decorative carved front apron rail (y=12, x=5..25) with kumiko-style recessed slots
    for x in range(5, 26):
        if x in (9, 10, 15, 16, 20, 21):
            c.set(x, 12, dw[1])  # carved decorative aperture shadow
        else:
            c.set(x, 12, mp[2] if x < 18 else mp[1])
    # Bottom edge of apron (y=13, x=6..24) leaving open floor clearance beneath center!
    c.hline(6, 24, 13, dw[0])

    # Front-Left Carved Lacquer Leg (x=2..5, y=11..14)
    c.set(2, 11, mp[1]); c.set(3, 11, mp[3]); c.set(4, 11, mp[2]); c.set(5, 11, dw[1])
    c.set(2, 12, mp[0]); c.set(3, 12, aka[4]); c.set(4, 12, mp[2]); c.set(5, 12, mp[0])
    c.set(2, 13, dw[0]); c.set(3, 13, mp[3]); c.set(4, 13, mp[1]); c.set(5, 13, dw[0])
    c.hline(3, 5, 14, dw[0])

    # Front-Right Carved Lacquer Leg (x=25..28, y=11..14)
    c.set(25, 11, dw[1]); c.set(26, 11, mp[2]); c.set(27, 11, mp[1]); c.set(28, 11, dw[0])
    c.set(25, 12, mp[0]); c.set(26, 12, mp[3]); c.set(27, 12, mp[1]); c.set(28, 12, dw[0])
    c.set(25, 13, dw[0]); c.set(26, 13, mp[2]); c.set(27, 13, mp[0]); c.set(28, 13, dw[0])
    c.hline(25, 27, 14, dw[0])

    # --- Left Tile Feature: Glossy Black Urushi Tray & Ryokan Tea Set (x=4..15, y=3..9) ---
    # 1px cast shadow of tray onto red lacquer tabletop (right x=15, bottom y=9)
    for y in range(5, 9):
        c.set(15, y, mp[0])
    for x in range(6, 15):
        c.set(x, 8, mp[1])

    # Rounded rectangular black lacquer tray (kuro-bon, x=4..14, y=3..8)
    for y in range(3, 9):
        for x in range(4, 15):
            if (y in (3, 8)) and (x in (4, 14)):
                continue
            if y == 3:
                c.set(x, y, kuro[4] if x < 9 else kuro[2])  # sunlit top tray rim
            elif y == 8:
                c.set(x, y, kuro[0])                        # front tray base rim
            elif x == 4:
                c.set(x, y, kuro[4] if y < 6 else kuro[2])  # sunlit left tray rim
            elif x == 14:
                c.set(x, y, kuro[0])                        # shaded right tray rim
            elif y == 7:
                c.set(x, y, kuro[2] if x < 10 else kuro[1]) # front raised lip of tray
            else:
                c.set(x, y, kuro[1] if (x + y) % 3 != 0 else kuro[0])

    # 1) Tokoname Clay Side-Handle Kyusu Teapot (급須 찻주전자, x=4..9, y=3..6)
    # Characteristic wooden side-handle (yokode) jutting out top-left at (4,3)..(5,4)
    c.set(4, 3, cha[6]); c.set(5, 4, cha[5])
    # Plump round warm-clay teapot body (x=5..8, y=3..6) + spout at (9,4)
    c.set(6, 3, cha[5]); c.set(7, 3, cha[4])                # upper shoulder
    c.set(5, 4, cha[6]); c.set(6, 4, yel[5]); c.set(7, 4, cha[5]); c.set(8, 4, cha[3])  # gold/cream lid finial at (6,4)!
    c.set(9, 4, cha[4])                                     # pouring spout tip
    c.set(5, 5, cha[4]); c.set(6, 5, cha[3]); c.set(7, 5, cha[2]); c.set(8, 5, cha[1])
    c.set(6, 6, kuro[0]); c.set(7, 6, kuro[0])              # pot shadow on tray

    # 2) Two White Porcelain Yunomi Teacups Filled with Green Sencha (찻잔 둘)
    # Cup A (upper-right on tray: x=10..11, y=4..5)
    c.set(10, 4, wht[6]); c.set(11, 4, fol[5])              # porcelain rim + green tea surface!
    c.set(10, 5, cw[4]);  c.set(11, 5, cw[2])               # shaded porcelain cup body
    # Cup B (lower-right on tray: x=12..13, y=5..6)
    c.set(12, 5, wht[6]); c.set(13, 5, grn[4])              # porcelain rim + green tea surface!
    c.set(12, 6, cw[4]);  c.set(13, 6, cw[2])               # shaded porcelain cup body

    # 3) Small Wagashi Sweet Dish (과자 그릇, x=8..10, y=6..7)
    c.set(8, 6, pnk[5]); c.set(9, 6, wht[6]); c.set(10, 6, pnk[3])  # pink & white sakura wagashi
    c.set(8, 7, stw[4]); c.set(9, 7, yel[4]); c.set(10, 7, stw[2])  # golden-cedar sweet saucer

    return c.save("jp-ogv2-in-ht-tea-set-table.png")


# =============================================================================
# 3. jp-ogv2-in-ht-single-bed.png (16x48, 1x3)
#    흰 시트·흰 이불의 호텔 싱글 침대(1×2). 짙은 천 머리판 위에 나무 선반과
#    노란 독서등, 발치에 남색 베드 스로(띠).
# =============================================================================
def gen_single_bed() -> Path:
    c = Canvas(16, 48)
    wht, cw = R["white"], R["coolwhite"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    navy, blue = R["navy"], R["blue"]
    yel, org, crm = R["yellow"], R["orange"], R["cream"]
    kuro, pv = R["kuro"], R["pavement"]

    # Bed occupies x=0..14 (15px wide) + x=15 right-side 3/4 depth shadow, y=0..46 + y=47 floor shadow.
    # --- Ground & Wall Contact Shadows (x=15 and y=46..47) ---
    for y in range(2, 47):
        c.shadow(15, y, inner=(y >= 16))
    for x in range(1, 16):
        c.shadow(x, 47, inner=(2 <= x <= 13))

    # --- 1. Top Wooden Headboard Shelf / Ledge (나무 선반, x=0..14, y=0..4) ---
    c.hline(0, 14, 0, dw[1])  # crisp back wall outline
    # 3/4 top wood ledge surface (y=1..2) - polished warm walnut/cedar
    for x in range(1, 14):
        c.set(x, 1, cedar[6] if x < 7 else (cedar[5] if x < 11 else cedar[4]))
        c.set(x, 2, cedar[5] if (x % 4 != 0) else wood[5])
    # Tiny hotel alarm clock / folded card accent on right side of shelf? Keep clean architectural ledge
    # with subtle brass trim & sunlit front edge at y=3!
    c.hline(1, 13, 3, cedar[6])
    c.set(11, 3, cedar[5]); c.set(12, 3, cedar[5]); c.set(13, 3, cedar[4])
    # Shelf side outlines & underside shadow molding (y=4)
    for y in range(1, 5):
        c.set(0, y, dw[2] if y < 4 else dw[0])
        c.set(14, y, dw[0])
    c.hline(1, 13, 4, dw[1])

    # --- 2. Dark Upholstered Fabric Headboard (짙은 천 머리판, x=0..14, y=5..15) ---
    # Deep charcoal-espresso woven fabric channels (4 vertical upholstered panels separated by seams)
    for y in range(5, 16):
        c.set(0, y, dw[1])
        c.set(14, y, dw[0])
        for x in range(1, 14):
            if y == 5:
                # Shadow cast by overhanging wooden shelf
                c.set(x, y, dw[0])
                continue
            if y == 15:
                # Joint crease where headboard meets pillow/mattress
                c.set(x, y, dw[1])
                continue
            # Vertical upholstered channel seams at x=4, 7, 10
            if x in (4, 7, 10):
                c.set(x, y, dw[1])
            else:
                # Soft woven dark charcoal-brown fabric texture + warm glow near reading lamp (left)!
                dist_lamp = abs(x - 3) + abs(y - 8)
                if dist_lamp <= 3:
                    col = cha[4] if dist_lamp <= 1 else cha[3]
                elif dist_lamp <= 5:
                    col = dw[4] if (x + y) % 2 == 0 else cha[2]
                else:
                    # Subtle woven twill dither across right channels
                    if x % 3 == 1:
                        col = pv[2] if y < 11 else pv[1]
                    else:
                        col = dw[3] if ((x + y) % 2 == 0 and y < 12) else dw[2]
                c.set(x, y, col)

    # Warm Brass / Yellow Hotel Reading Sconce Lamp (노란 독서등, x=2..5, y=6..10)
    # Brushed brass mounting backplate at (3..4, 6)
    c.set(3, 6, yel[3]); c.set(4, 6, yel[2])
    # Flared warm-glowing shade (x=2..5, y=7..8)
    c.set(2, 7, yel[4]); c.set(3, 7, yel[5]); c.set(4, 7, yel[4]); c.set(5, 7, org[3])
    c.set(2, 8, yel[5]); c.set(3, 8, wht[6]); c.set(4, 8, yel[5]); c.set(5, 8, yel[3])
    # Downward warm light cone & tiny pull-switch stem at (3, 9..10)
    c.set(3, 9, yel[4]); c.set(4, 9, org[4])
    c.set(2, 9, cha[4]); c.set(3, 10, cha[4])

    # --- 3. Crisp White Hotel Sheet & Plump Pillows (흰 시트 & 베개, x=0..14, y=16..22) ---
    # Exposed fitted white bottom sheet around pillow (y=16..21)
    for y in range(16, 22):
        c.set(0, y, cw[1])
        c.set(14, y, cw[0])
        for x in range(1, 14):
            # Subtle warm lamp tint on top-left sheet corner!
            if y <= 17 and x <= 5:
                c.set(x, y, crm[6] if x <= 3 else wht[6])
            else:
                c.set(x, y, wht[5] if x < 10 else cw[4])

    # Plump Overstuffed Hotel Pillow centered at head (x=2..12, y=16..20) + shadow at y=21
    c.hline(3, 12, 16, cw[2])
    # y=17: sunlit top curve of pillow (warmed slightly on left by reading lamp)
    for x in range(2, 13):
        if x in (2, 12):
            c.set(x, 17, cw[2])
        elif x <= 5:
            c.set(x, 17, crm[6] if x == 3 else wht[6])
        else:
            c.set(x, 17, wht[6] if x < 10 else wht[5])
    # y=18: puffy pillow crown
    c.set(2, 18, cw[3])
    for x in range(3, 12):
        c.set(x, 18, wht[6] if x < 9 else wht[5])
    c.set(12, 18, cw[2])
    # y=19: lower pillow curve with gentle center sleeping dimple
    c.set(2, 19, cw[2])
    for x in range(3, 12):
        c.set(x, 19, cw[4] if x in (6, 7) else (wht[5] if x < 8 else cw[4]))
    c.set(12, 19, cw[1])
    # y=20: pillow bottom seam + y=21 soft cast shadow onto sheet
    c.hline(3, 11, 20, cw[2])
    c.hline(3, 12, 21, cw[3])

    # --- 4. Crisp Turned-Back White Top Sheet Collar (접힌 흰 시트 깃, y=22..25) ---
    c.set(0, 22, cw[1]); c.set(14, 22, cw[0])
    c.hline(1, 13, 22, cw[2])  # crisp upper fold edge
    for y in (23, 24):
        c.set(0, y, cw[1])
        c.set(14, y, cw[0])
        for x in range(1, 14):
            if y == 23:
                c.set(x, y, wht[6] if x < 10 else wht[5])
            else:
                c.set(x, y, wht[5] if x < 9 else cw[4])
    # Crisp shadow crease under turned-back sheet collar (y=25)
    c.set(0, 25, cw[1]); c.set(14, 25, cw[0])
    for x in range(1, 14):
        c.set(x, 25, cw[2] if x >= 4 else cw[3])

    # --- 5. Puffy Quilted White Hotel Duvet (흰 이불, y=26..41) ---
    for y in range(26, 42):
        c.set(0, y, cw[1] if y < 39 else cw[0])
        c.set(14, y, cw[0])
        for x in range(1, 14):
            if y == 41:
                # Shaded lower curve of duvet overhanging bed frame
                c.set(x, y, cw[2] if x < 8 else cw[1])
                continue
            if y == 40:
                # Plump rounded front foot roll of the white duvet
                c.set(x, y, wht[6] if x < 7 else (wht[5] if x < 11 else cw[4]))
                continue
            # Soft quilted hotel duvet baffling + gentle diagonal fabric drape creases
            crease = (x + y * 2) % 11
            is_baffle = (y == 29 and x % 2 == 0)
            if is_baffle:
                col = cw[4] if x < 9 else cw[3]
            elif x <= 4 and y <= 31:
                col = wht[6]
            elif crease == 0 and 2 <= x <= 12:
                col = cw[3]  # soft fabric fold valley
            elif crease in (1, 2) and x < 10:
                col = wht[6]  # sunlit ridge next to fold
            elif x >= 11 or y >= 39:
                col = cw[4] if x < 12 else cw[3]
            else:
                col = wht[5]
            c.set(x, y, col)

    # --- 6. Tailored Navy Bed Throw / Foot Runner (발치 남색 베드 스로, y=33..37) ---
    # Drapes cleanly across the full width & wraps down the sides (x=0..14)!
    c.hline(1, 13, 32, cw[3])  # subtle contact crease above throw
    for y in range(33, 38):
        # Side drape wrapping down mattress sides at x=0 and x=14
        c.set(0, y, navy[1] if y < 37 else navy[0])
        c.set(14, y, navy[0])
        for x in range(1, 14):
            if y == 33:
                # Top woven hem of navy bed runner catching top-left light
                c.set(x, y, navy[4] if x < 9 else navy[3])
            elif y == 37:
                # Bottom hem edge of navy bed runner
                c.set(x, y, navy[0] if x > 8 else navy[1])
            elif y == 35:
                # Subtle woven Japanese geometric sashiko/diamond accent thread along center of runner!
                if x % 3 == 2:
                    c.set(x, y, blue[5] if x < 9 else blue[4])
                else:
                    c.set(x, y, navy[3] if x < 9 else navy[2])
            else:
                # Rich textured indigo/navy fabric body with diagonal weave sheen
                if x < 5:
                    c.set(x, y, navy[3] if (x + y) % 2 == 0 else blue[2])
                elif x < 10:
                    c.set(x, y, navy[2])
                else:
                    c.set(x, y, navy[1])
    # 1px cast shadow of thick navy throw onto white duvet foot at y=38
    for x in range(1, 14):
        c.set(x, 38, cw[2] if x > 7 else cw[3])

    # --- 7. Tailored Dark Walnut Hotel Bed Frame Base & Legs (y=42..46) ---
    c.hline(0, 14, 42, dw[0])  # crisp overhang shadow under duvet
    # Polished walnut front footboard/base rail (y=43..45)
    for x in range(0, 15):
        if x == 0:
            c.set(x, 43, dw[2]); c.set(x, 44, dw[1]); c.set(x, 45, dw[0])
        elif x == 14:
            c.set(x, 43, dw[0]); c.set(x, 44, dw[0]); c.set(x, 45, dw[0])
        else:
            c.set(x, 43, cha[4] if x < 8 else cha[3])  # sunlit wood bevel
            c.set(x, 44, wood[3] if x < 9 else wood[2])
            c.set(x, 45, dw[2] if x < 9 else dw[1])
    # Recessed dark wood corner block feet (x=1..3 and x=11..13, y=46) + dark under-bed shadow
    c.set(0, 46, R["ink"][1]); c.set(14, 46, R["ink"][0])
    for x in range(1, 14):
        if x in (1, 2, 3):
            c.set(x, 46, dw[2] if x == 1 else dw[1])
        elif x in (11, 12, 13):
            c.set(x, 46, dw[1] if x == 11 else dw[0])
        else:
            c.set(x, 46, R["ink"][0])

    return c.save("jp-ogv2-in-ht-single-bed.png")


# =============================================================================
# Shared Modular Base for Fitted Japanese System Kitchen (`x=0..15`, `y=13..31`)
# Ensures `kitchen-sink` and `kitchen-worktop` align pixel-for-pixel in height,
# backsplash rim, bullnose counter edge, frieze band, twin cabinet doors, and kickboard!
# =============================================================================
def _draw_fitted_kitchen_base(c: Canvas) -> None:
    wht, cw, st = R["white"], R["coolwhite"], R["steel"]
    ink = R["ink"]

    # --- 1. Rear Backsplash Upstand against North Wall (y=13..15, x=0..15) ---
    # y=13: crisp metallic-tinted back wall contact edge
    for x in range(16):
        c.set(x, 13, st[2] if x < 12 else st[1])
    # y=14: sunlit stainless backsplash top cap
    for x in range(16):
        c.set(x, 14, wht[6] if x < 9 else (cw[5] if x < 14 else cw[4]))
    # y=15: vertical face of backsplash + cove shadow join to counter deck
    for x in range(16):
        c.set(x, 15, cw[3] if x < 10 else cw[2])

    # --- 2. 3/4 Brushed Stainless-Steel Countertop Deck (y=16..20, x=0..15) ---
    for y in range(16, 20):
        for x in range(16):
            # Subtle modular end-bevels at x=0 (sunlit left seam) & x=15 (shaded right seam)
            if x == 0:
                c.set(x, y, cw[5] if y < 19 else wht[6])
                continue
            if x == 15:
                c.set(x, y, cw[2] if y < 19 else cw[3])
                continue
            # Diagonal brushed stainless sheen across top plane
            diag = x + y
            if 20 <= diag <= 23:
                col = wht[6]  # gleaming diagonal metallic specular band
            elif diag < 20:
                col = cw[5] if (x + y * 2) % 4 != 0 else wht[5]
            elif diag > 28:
                col = cw[3] if x > 12 else cw[4]
            else:
                col = cw[4] if (x % 3 == 0) else cw[5]
            c.set(x, y, col)

    # y=20: Crisp raised front anti-drip bullnose rim (물막이 림)
    for x in range(16):
        if x == 0:
            c.set(x, 20, wht[5])
        elif x == 15:
            c.set(x, 20, cw[2])
        else:
            c.set(x, 20, wht[6] if x < 11 else cw[5])

    # --- 3. Front Cabinet Face: Top Frieze/Drawer Rail + Twin Doors (y=21..28, x=0..15) ---
    # y=21: sharp overhang shadow directly beneath counter bullnose lip
    for x in range(16):
        c.set(x, 21, cw[1] if x < 12 else cw[0])

    # y=22..23: sleek upper rail / false-front drawer band with brushed satin-white sheen
    for x in range(16):
        if x == 0:
            c.set(x, 22, cw[4]); c.set(x, 23, cw[2])
        elif x == 15:
            c.set(x, 22, cw[1]); c.set(x, 23, cw[0])
        else:
            c.set(x, 22, wht[6] if x < 9 else wht[5])
            c.set(x, 23, cw[3] if (2 <= x <= 13) else cw[4])  # horizontal reveal groove at y=23!

    # y=24..28: Twin Framed Lower Cabinet Doors (left door x=1..7, center seam x=7..8, right door x=8..14)
    for y in range(24, 29):
        for x in range(16):
            if x == 0:
                # Left modular cabinet stile
                c.set(x, y, cw[3] if y < 28 else cw[2])
            elif x == 15:
                # Right modular cabinet stile
                c.set(x, y, cw[1] if y < 28 else cw[0])
            elif x == 7:
                # Right edge of left door
                c.set(x, y, cw[3] if y < 28 else cw[2])
            elif x == 8:
                # Center vertical door gap / shadow line!
                c.set(x, y, cw[0] if y < 28 else st[1])
            elif y == 24:
                # Sunlit top rail of each cabinet door
                c.set(x, y, wht[6] if x < 7 else wht[5])
            elif y == 28:
                # Shaded bottom rail of each cabinet door
                c.set(x, y, cw[3] if x < 7 else cw[2])
            elif x in (1, 9):
                # Sunlit left stile of each cabinet door
                c.set(x, y, wht[6] if x == 1 else wht[5])
            else:
                # Satin-enamel inner door panel with subtle top-left to bottom-right shading
                if x < 7:
                    c.set(x, y, wht[5] if y < 27 else cw[4])
                else:
                    c.set(x, y, cw[5] if y == 25 else cw[4])

    # Crisp Vertical Brushed-Chrome Door Handles (matching legacy rhythm at x=5 and x=10, y=25..26)
    c.set(5, 25, st[5]); c.set(5, 26, st[2])
    c.set(10, 25, st[5]); c.set(10, 26, st[2])

    # --- 4. Recessed Dark Kickplate / Toe-Kick & Floor Contact Shadow (y=29..31, x=0..15) ---
    for x in range(16):
        c.set(x, 29, st[1] if x < 12 else st[0])   # deep shadow under cabinet doors
        c.set(x, 30, st[2] if 1 <= x <= 13 else st[1])  # recessed dark steel toe-kick
        c.set(x, 31, ink[0] if 1 <= x <= 14 else ink[1])  # grounded floor contact shadow


# =============================================================================
# 4. jp-ogv2-in-kitchen-sink.png (16x32, 1x2)
#    붙박이 주방의 싱크. 윗면 안쪽이 파인 수조와 목이 휜 수전이 벽 쪽으로 솟는다.
#    조리대·가스대와 같은 높이로 이어진다.
# =============================================================================
def gen_kitchen_sink() -> Path:
    c = Canvas(16, 32)
    _draw_fitted_kitchen_base(c)

    wht, cw, st, gl = R["white"], R["coolwhite"], R["steel"], R["glass"]

    # --- Deep Recessed Stainless-Steel Sink Basin (윗면 안쪽이 파인 수조, x=2..13, y=16..19) ---
    # Inner north & west walls cast in 3/4 shadow; east & south walls catch crisp metallic reflection!
    c.hline(2, 13, 15, st[3])
    c.set(2, 15, st[2]); c.set(13, 15, cw[4])

    # y=16: Steep shaded north inner wall of sunken basin (shows real 3/4 depth!)
    c.set(2, 16, st[1])
    for x in range(3, 13):
        c.set(x, 16, st[1] if x < 9 else st[2])
    c.set(13, 16, st[4])

    # y=17: Upper sunken basin wall & brushed stainless basin floor
    c.set(2, 17, st[1])
    c.set(3, 17, st[2]); c.set(4, 17, st[3]); c.set(5, 17, st[4]); c.set(6, 17, st[4])
    c.set(7, 17, st[3]); c.set(8, 17, st[2]); c.set(9, 17, st[3]); c.set(10, 17, cw[3])
    c.set(11, 17, st[5]); c.set(12, 17, st[4]); c.set(13, 17, cw[5])

    # y=18: Brushed stainless basin floor with circular dark drain strainer at x=7..8!
    c.set(2, 18, st[2])
    c.set(3, 18, st[3]); c.set(4, 18, st[4]); c.set(5, 18, cw[4]); c.set(6, 18, st[4])
    c.set(7, 18, st[0]); c.set(8, 18, st[1])  # dark recessed drain strainer!
    c.set(9, 18, st[4]); c.set(10, 18, st[5]); c.set(11, 18, cw[5]); c.set(12, 18, st[5])
    c.set(13, 18, wht[5])

    # y=19: Sunlit front inner rim bevel rising back up to front bullnose lip (y=20)
    c.set(2, 19, st[3])
    for x in range(3, 13):
        c.set(x, 19, cw[5] if x < 9 else wht[6])
    c.set(13, 19, wht[6])

    # --- Curved Gooseneck Chrome Faucet Rising at North Deck (목이 휜 수전, x=8..14, y=7..15) ---
    # Chrome deck escutcheon collar (x=10..13, y=14..15)
    c.set(10, 15, st[3]); c.set(11, 15, st[5]); c.set(12, 15, st[3]); c.set(13, 15, st[1])
    c.set(10, 14, st[4]); c.set(11, 14, wht[6]); c.set(12, 14, st[4]); c.set(13, 14, st[2])
    # Single-lever mixer handle connected cleanly on right side (x=13..14, y=12..13)
    c.set(13, 12, wht[6]); c.set(14, 12, st[4])
    c.set(13, 13, st[3]);  c.set(14, 13, st[1])

    # Vertical chrome riser pipe (x=11..12, y=8..13)
    for y in range(8, 14):
        c.set(11, y, wht[6] if y < 12 else st[6])  # bright top-left specular spine
        c.set(12, y, st[2] if y > 9 else st[3])    # cylindrical dark chrome shadow edge

    # High curved gooseneck arch (x=8..12, y=7..9)
    c.set(9, 7, st[4]); c.set(10, 7, wht[6]); c.set(11, 7, st[4])
    c.set(8, 8, st[4]); c.set(9, 8, wht[6]); c.set(10, 8, st[5])
    c.set(8, 9, wht[6]); c.set(9, 9, st[3]); c.set(10, 9, st[1])  # crisp arch underside shadow

    # Downward-pointing spout & aerator tip over basin (x=8..9, y=10..11) + tiny water glint
    c.set(8, 10, st[6]); c.set(9, 10, st[2])
    c.set(8, 11, st[4]); c.set(9, 11, st[1])
    c.set(8, 12, gl[5])

    return c.save("jp-ogv2-in-kitchen-sink.png")


# =============================================================================
# 5. jp-ogv2-in-kitchen-worktop.png (16x32, 1x2)
#    붙박이 주방의 조리대(작업 공간). 싱크·가스대와 윗면 높이·림·문 리듬이 같아
#    한 줄로 이어 붙인다.
# =============================================================================
def gen_kitchen_worktop() -> Path:
    c = Canvas(16, 32)
    _draw_fitted_kitchen_base(c)

    wht, cw, st = R["white"], R["coolwhite"], R["steel"]

    # Sculpt a recessed pressed-stainless worktop prep tray (x=1..14, y=16..19) with
    # smooth diagonal brushed metallic luster matching the sink & stove rim height!
    c.hline(1, 14, 16, cw[3])  # subtle pressed anti-drip rear recess line
    for y in (17, 18):
        for x in range(1, 15):
            diag = x + y
            if 21 <= diag <= 24:
                col = wht[6]  # broad diagonal brushed-stainless sheen
            elif diag < 21:
                col = wht[5] if y == 17 else cw[5]
            elif diag <= 28:
                col = cw[5] if (x + y) % 3 != 0 else wht[5]
            else:
                col = cw[4]
            c.set(x, y, col)
    # Crisp sunlit inner front transition before the y=20 bullnose rim
    for x in range(1, 15):
        c.set(x, 19, wht[6] if x < 8 else wht[5])

    # Sleek full-width top cutlery drawer seam & centered brushed-chrome pull (matching cabinet rhythm)
    c.hline(1, 14, 23, st[2])
    c.set(6, 22, st[4]); c.set(7, 22, st[5]); c.set(8, 22, st[5]); c.set(9, 22, st[3])

    return c.save("jp-ogv2-in-kitchen-worktop.png")


# =============================================================================
# 6. jp-ogv2-in-kr-poster.png (16x32, 1x2)
#    액자에 넣은 홍보 포스터 한 장 — 짙은 남색 바탕에 은빛 마이크 그림과
#    분홍·노랑 빛 줄, 아래 색 띠(글자·로고·사람 없음).
# =============================================================================
def gen_kr_poster() -> Path:
    c = Canvas(16, 32)
    st, wht, cw = R["steel"], R["white"], R["coolwhite"]
    navy, blue, gl = R["navy"], R["blue"], R["glass"]
    pnk, yel, org = R["pink"], R["yellow"], R["orange"]
    kuro = R["kuro"]

    # Wall-mounted flush fixture matching exact legacy bounds (x=2..13, y=2..20)
    # + subtle 1px wall depth shadow on right (x=14, y=3..21) and bottom (y=21, x=3..14).
    for y in range(3, 21):
        c.shadow(14, y, inner=(y < 19))
    for x in range(3, 15):
        c.shadow(x, 21, inner=(x < 13))

    # --- 1. Brushed Silver Snap-Frame (액자, x=2..13, y=2..20) ---
    # Top frame rail (y=2): bright top-left anodized aluminum highlight
    for x in range(2, 14):
        c.set(x, 2, wht[5] if x < 8 else (st[6] if x < 12 else st[4]))
    # Bottom frame rail (y=20): shaded metallic bevel
    for x in range(2, 14):
        c.set(x, 20, st[3] if x < 8 else st[2])
    # Left frame stile (x=2, y=3..19): sunlit brushed silver; Right stile (x=13): shaded silver
    for y in range(3, 20):
        c.set(2, y, st[6] if y < 11 else st[5])
        c.set(13, y, st[3] if y < 10 else st[2])
    # Crisp mitred corner joints
    c.set(2, 2, wht[6]); c.set(13, 2, st[5])
    c.set(2, 20, st[4]); c.set(13, 20, st[1])

    # --- 2. Deep Midnight-Navy Stage Backdrop (짙은 남색 바탕, x=3..12, y=3..19) ---
    for y in range(3, 20):
        for x in range(3, 13):
            # Subtle radial stage-spotlight gradient centered behind microphone (7.5, 9)
            dx = x - 7.5
            dy = (y - 9.0) * 0.85
            d2 = dx * dx + dy * dy
            if d2 < 7.0:
                col = blue[2] if d2 < 3.5 else navy[2]
            elif d2 < 16.0:
                col = navy[1]
            else:
                col = navy[0]
            c.set(x, y, col)

    # Subtle diagonal acrylic-glass reflection streak at top-left corner (x=3..5, y=3..5)
    c.set(3, 4, navy[2]); c.set(4, 3, navy[3])

    # --- 3. Diagonal Pink & Yellow Neon Laser Rays (분홍·노랑 빛 줄, y=3..10) ---
    # Left-upward neon pink laser beam + soft glow halo
    pink_beam = [
        (3, 4, pnk[5]), (4, 5, pnk[4]), (5, 6, pnk[4]), (6, 7, pnk[3]),
        (3, 5, pnk[2]), (4, 4, pnk[2]), (5, 5, pnk[2]),  # soft neon bloom
        (4, 9, pnk[3]), (3, 9, pnk[1]),                  # secondary lower-left stage ray
    ]
    for bx, by, bcol in pink_beam:
        c.set(bx, by, bcol)

    # Right-upward neon yellow laser beam + soft glow halo
    yellow_beam = [
        (12, 4, yel[5]), (11, 5, yel[5]), (10, 6, yel[4]), (9, 7, yel[3]),
        (11, 4, yel[2]), (12, 5, org[3]), (10, 5, yel[2]),  # soft warm bloom
        (11, 9, yel[4]), (12, 9, yel[2]),                   # secondary lower-right stage ray
    ]
    for bx, by, bcol in yellow_beam:
        c.set(bx, by, bcol)

    # --- 4. Silver Stage Microphone (은빛 마이크 그림, x=6..9, y=6..15) ---
    # Spherical wire-mesh grille head (x=6..9, y=6..9)
    c.set(7, 6, wht[6]); c.set(8, 6, st[5])
    c.set(6, 7, st[6]);  c.set(7, 7, wht[6]); c.set(8, 7, cw[4]); c.set(9, 7, st[3])
    c.set(6, 8, st[5]);  c.set(7, 8, cw[4]);  c.set(8, 8, st[4]); c.set(9, 8, st[2])
    # Bright chrome equatorial collar ring across mic head (y=9, x=6..9)
    c.set(6, 9, wht[5]); c.set(7, 9, wht[6]); c.set(8, 9, st[5]); c.set(9, 9, st[3])

    # Tapered metallic body / handle (x=7..8, y=10..14) + dynamic shadow
    c.set(6, 10, kuro[2]); c.set(9, 10, navy[0])
    c.set(7, 10, st[5]);   c.set(8, 10, st[3])
    c.set(7, 11, pnk[4]);  c.set(8, 11, st[2])   # tiny glowing neon-pink power switch dot!
    c.set(7, 12, st[5]);   c.set(8, 12, st[2])
    c.set(7, 13, st[4]);   c.set(8, 13, st[2])
    c.set(7, 14, st[3]);   c.set(8, 14, kuro[2]) # mic connector base

    # --- 5. Solid Graphic Color Bands at Bottom (아래 색 띠 — NO text/logos/people!, y=16..18) ---
    # Upper graphic ribbon (y=16..17, x=4..11): smooth magenta-pink gradient bar
    for x in range(4, 12):
        c.set(x, 16, pnk[5] if x < 7 else (pnk[4] if x < 10 else pnk[3]))
        c.set(x, 17, pnk[4] if x < 7 else (pnk[3] if x < 10 else pnk[2]))
    # Lower graphic accent ribbon (y=18, x=4..9): smooth golden-yellow bar
    for x in range(4, 10):
        c.set(x, 18, yel[5] if x < 7 else yel[4])

    return c.save("jp-ogv2-in-kr-poster.png")


def main() -> None:
    outputs = [
        gen_stone_lantern(),
        gen_tea_set_table(),
        gen_single_bed(),
        gen_kitchen_sink(),
        gen_kitchen_worktop(),
        gen_kr_poster(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
