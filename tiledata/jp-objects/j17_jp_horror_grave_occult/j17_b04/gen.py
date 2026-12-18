#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b04
(일본 저택 괴담·부쓰단·인형·거울·괘종시계·계단·다락·TV·전화기·발자국 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in live people (ornamental dolls/figurines inside display stands/cases only)
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ---------------------------------------------------------------------------
# 1. jp-j17-butsudan-altar (3x3 = 48x48, Class A)
# Ornate black-lacquer and gold-leaf Japanese family Buddhist home altar
# (butsudan) with ancestral tablets, brass bell and tiny candle.
# ---------------------------------------------------------------------------
def gen_butsudan_altar() -> None:
    c = PixelCanvas(48, 48)
    kr = P["kuro"]
    ik = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    sw = P["straw"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]
    gl = P["glass"]

    # Ground contact shadow shifted slightly down-right (y=44..46)
    c.rect(10, 45, 39, 46, kr[0])
    c.hline(9, 38, 44, pv[0])

    # Lower Lacquer Base Chest (下台, x=9..38, y=31..44)
    c.rect(9, 31, 38, 43, kr[1])
    c.box(9, 31, 38, 43, kr[0])
    # Bracket feet at bottom corners (y=43..44)
    c.rect(9, 42, 13, 44, kr[1])
    c.hline(9, 13, 44, kr[0])
    c.px(10, 43, yl[2])
    c.rect(34, 42, 38, 44, kr[1])
    c.hline(34, 38, 44, kr[0])
    c.px(37, 43, yl[2])
    # Twin upper storage drawers (y=33..36) & lower double doors (y=37..42)
    c.box(11, 33, 23, 36, kr[2])
    c.box(24, 33, 36, 36, kr[2])
    c.hline(16, 18, 34, yl[3])  # gold kanagu drawer pulls
    c.hline(29, 31, 34, yl[3])
    c.box(11, 37, 23, 41, kr[2])
    c.box(24, 37, 36, 41, kr[2])
    c.px(22, 39, yl[4])
    c.px(25, 39, yl[3])
    # Gilt corner hardware fittings on lower chest
    for gx, gy in ((10, 32), (37, 32), (10, 41), (37, 41)):
        c.px(gx, gy, yl[3])

    # Protruding 3/4 Pull-Out Offering Tray / Zenbiki Ledge (膳引き, x=7..40, y=27..31 — 4px top + 1px lip)
    c.rect(7, 27, 40, 30, kr[2])
    c.box(7, 27, 40, 31, kr[0])
    c.hline(8, 39, 28, kr[3])
    c.hline(8, 39, 30, yl[2])   # gold-trimmed front bevel edge
    c.hline(8, 39, 31, ik[0])   # under-tray shadow
    # Crimson & gold brocade altar runner cloth centered on tray (x=18..29, y=28..32)
    c.rect(19, 28, 28, 32, mp[2])
    c.vline(19, 28, 32, yl[3])
    c.vline(28, 28, 32, yl[2])
    c.px(23, 30, yl[4])
    c.px(24, 31, yl[3])

    # Main Upper Black-Lacquer Sanctuary Cabinet Body (上台, x=10..37, y=2..27)
    # 1) Class A 6px Deep 3/4 Black-Lacquer Top Crown (y=2..7) + 1px Bevel Lip (y=8) + 2px Eave Shadow (y=9..10)
    c.rect(9, 2, 38, 7, kr[2])
    c.box(9, 2, 38, 8, kr[0])
    c.hline(10, 37, 3, kr[3])
    # Subtle dusty lacquer specular sheen on top-left of 3/4 roof
    c.hline(12, 22, 4, kr[4])
    c.hline(11, 18, 5, kr[3])
    # Ornate gilt brass corner hardware on 3/4 top crown
    for cx0 in (10, 36):
        c.rect(cx0, 3, cx0 + 1, 4, yl[3])
        c.rect(cx0, 7, cx0 + 1, 8, yl[4])
    # Crisp 1px front cornice bevel lip with central gold crest
    c.hline(9, 38, 8, kr[4])
    c.hline(22, 25, 8, yl[4])
    c.px(9, 8, yl[3])
    c.px(38, 8, yl[2])
    # 2px deep eave shadow beneath top crown
    c.hline(10, 37, 9, kr[0])
    c.hline(10, 37, 10, ik[0])

    # 2) Gilded Inner Sanctuary Alcove (宮殿 / 須弥壇, x=11..36, y=11..27)
    c.rect(10, 11, 37, 27, kr[0])
    # Ornate gold-leaf rear wall & coffered ceiling overhang inside alcove
    c.rect(12, 11, 35, 26, yl[2])
    c.rect(13, 12, 34, 25, yl[3])
    c.rect(15, 13, 32, 23, yl[4])
    # Carved golden floral/cloud karakusa spandrels at top of alcove (y=11..13)
    for x in range(12, 36):
        if (x % 3) == 0:
            c.px(x, 11, sw[1])
            c.px(x, 12, yl[5])
        elif (x % 3) == 1:
            c.px(x, 12, yl[2])
    # Inner stepped Shumidan dais platform (y=22..26)
    c.rect(13, 23, 34, 26, kr[1])
    c.hline(13, 34, 23, yl[4])
    c.hline(15, 32, 25, yl[3])

    # Central Miniature Golden Amida Scroll / Statue Niche (x=21..26, y=13..22)
    c.rect(21, 13, 26, 22, dw[1])
    c.box(21, 13, 26, 22, yl[4])
    c.vline(23, 15, 20, yl[5])
    c.vline(24, 15, 20, yl[4])
    c.px(23, 14, og[4])  # tiny golden halo

    # Twin Black-Lacquer & Gold-Trimmed Ancestral Tablets (位牌 - ihai) flanking center!
    for ix in (15, 29):
        # Pedestal lotus base (y=21..22) + upright black tablet (y=15..20)
        c.rect(ix, 15, ix + 3, 21, kr[0])
        c.box(ix, 15, ix + 3, 21, yl[3])
        c.rect(ix + 1, 16, ix + 2, 20, kr[1])
        # Tiny vertical gold kanji inscription down center of ihai
        c.px(ix + 1, 17, yl[5])
        c.px(ix + 2, 18, yl[4])
        c.px(ix + 1, 19, yl[5])
        c.hline(ix, ix + 3, 22, yl[4])

    # 3) Open Bi-Fold Gold-Leaf & Black-Lacquer Sanctuary Doors (扉, x=2..9 left, x=38..45 right)
    # Left bi-fold wing angled slightly forward in 3/4 perspective (3px top edge thickness!)
    c.rect(2, 8, 9, 28, kr[0])
    c.rect(3, 8, 9, 10, kr[3])   # 3/4 top edge thickness of open door wing
    c.hline(3, 9, 10, yl[3])
    c.rect(3, 11, 8, 27, yl[3])  # inner gold-leaf door face
    c.box(3, 11, 8, 27, kr[1])
    c.hline(3, 8, 19, kr[1])     # mid rail dividing upper lattice & lower panel
    for ly in range(12, 19, 2):
        c.hline(4, 7, ly, yl[4])
    c.rect(4, 21, 7, 25, yl[2])
    c.px(5, 23, yl[5])

    # Right bi-fold wing (x=38..45, y=8..28)
    c.rect(38, 8, 45, 28, kr[0])
    c.rect(38, 8, 44, 10, kr[2])  # 3/4 top edge thickness
    c.hline(38, 44, 10, yl[2])
    c.rect(39, 11, 44, 27, yl[2])
    c.box(39, 11, 44, 27, kr[1])
    c.hline(39, 44, 19, kr[1])
    for ly in range(12, 19, 2):
        c.hline(40, 43, ly, yl[3])
    c.rect(40, 21, 43, 25, sw[3])
    c.px(41, 23, yl[4])

    # 4) Ritual Offerings on the 3/4 Zenbiki Offering Ledge:
    # (a) Tiny White Candle in Brass Stand on left (x=11..14, y=21..29) with eerie flickering flame
    c.rect(12, 27, 14, 29, sw[3])     # brass candle holder base
    c.px(13, 28, yl[4])
    c.vline(13, 23, 26, wh[6])        # tiny white wax candle
    c.vline(12, 24, 26, cw[4])
    # Flickering warm flame + faint eerie cyan-blue spirit aura pixel
    c.px(13, 21, yl[5])
    c.px(13, 22, og[4])
    c.px(12, 21, gl[5])

    # (b) Small Dark-Bronze Koro Incense Burner in center (x=22..25, y=26..29) + thin smoke wisp
    c.rect(22, 27, 25, 29, sw[2])
    c.hline(22, 25, 27, cw[4])        # white incense ash rim
    c.px(23, 25, gl[5])               # smoldering incense tip
    c.px(24, 23, cw[3])               # faint rising smoke pixel
    c.px(23, 21, cw[2])

    # (c) Gleaming Brass Orin Singing-Bowl Bell on Crimson Cushion on right (x=31..36, y=25..29)
    c.rect(31, 28, 36, 29, rd[3])     # plump red silk rin-futon cushion
    c.px(31, 29, mp[1])
    c.px(36, 29, mp[1])
    c.rect(32, 26, 35, 27, yl[4])     # brass singing bowl body
    c.hline(32, 35, 25, yl[5])        # 3/4 elliptical gleaming bowl rim
    c.px(35, 27, yl[2])
    c.hline(36, 38, 28, dw[4])        # tiny wooden rin-bo striker rod resting beside bell

    c.save("jp-j17-butsudan-altar")


# ---------------------------------------------------------------------------
# 2. jp-j17-hinamatsuri-st (4x3 = 64x48, Class A)
# Eerie dim-lit crimson-draped tiered traditional Japanese Hinamatsuri
# ornamental figurine display stand flanked by tiny paper lamps.
# (Miniature stiff ornamental display figurines ONLY - zero live people.)
# ---------------------------------------------------------------------------
def gen_hinamatsuri_st() -> None:
    c = PixelCanvas(64, 48)
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    kr = P["kuro"]
    ik = P["ink"]
    dw = P["darkwood"]
    yl = P["yellow"]
    sw = P["straw"]
    og = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    pk = P["pink"]
    tl = P["teal"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadow beneath wide 4-tier display stand (x=5..60, y=44..46)
    c.rect(6, 45, 60, 46, kr[0])
    c.hline(5, 59, 44, pv[0])

    # Class A 4-Tier Stepped Horizontal Platform Covered in Dim Crimson Mouzen Felt (x=5..58)
    # Strictly parallel rectangular horizontal tiers (zero 1-point trapezoid, zero iso side faces!)
    # Tier geometry: (y_tread_top, y_tread_bot, y_lip, y_riser_bot, light_bias)
    tiers = [
        (9, 13, 14, 17, 0),   # Tier 1 (top imperial dais)
        (18, 22, 23, 26, 0),  # Tier 2 (three court-lady figurines)
        (27, 31, 32, 35, 1),  # Tier 3 (miniature lacquer chests & offerings)
        (36, 40, 41, 44, 1),  # Tier 4 (bottom tier: sakura/tachibana pots & crooked doll prop)
    ]

    # Side dark-wood frame border skirts holding the crimson cloth (x=5 and x=58)
    c.rect(5, 9, 58, 44, mp[0])

    for idx, (yt0, yt1, ylip, yr1, dark_shift) in enumerate(tiers):
        # 5px deep 3/4 horizontal crimson cloth tread
        for y in range(yt0, yt1 + 1):
            for x in range(6, 58):
                # Moody vignette lighting: dimmer toward center-right & bottom, warm glow near top lamps
                near_lamp = (idx == 0 and (10 <= x <= 17 or 46 <= x <= 53))
                if near_lamp:
                    col = rd[3] if (x + y) % 3 != 0 else rd[4]
                elif x < 12 or x > 51:
                    col = mp[1]
                else:
                    col = mp[2] if (y == yt0 or dark_shift == 0) else mp[1]
                c.px(x, y, col)
        # Crisp 1px front cloth fold lip
        for x in range(6, 58):
            near_lamp = (idx <= 1 and (10 <= x <= 18 or 45 <= x <= 53))
            c.px(x, ylip, rd[3] if near_lamp else (rd[2] if 14 <= x <= 49 else mp[2]))
        # Vertical crimson cloth riser (3px tall) with subtle cloth fold pleat shadows
        for y in range(ylip + 1, yr1 + 1):
            for x in range(6, 58):
                pleat = (x % 9 == 0)
                if y == yr1:
                    col = mp[0]
                elif pleat:
                    col = mp[0]
                else:
                    col = mp[1] if x < 44 else mp[0]
                c.px(x, y, col)

    # Woven Rainbow/Gold Tatami Brocade Borders (繧繝縁) on top imperial dais platforms (y=9..13)
    c.rect(20, 10, 29, 13, kr[1])
    c.hline(20, 29, 13, yl[3])
    c.hline(20, 29, 12, tl[2])
    c.rect(34, 10, 43, 13, kr[1])
    c.hline(34, 43, 13, yl[3])
    c.hline(34, 43, 12, rd[2])

    # 6-Panel Golden Folding Screen (金屏風 - Kinbyobu) standing at rear of Tier 1 (x=18..45, y=2..10)
    for panel in range(6):
        px0 = 18 + panel * 4 + (1 if panel >= 3 else 0)
        zig_y = 0 if (panel % 2 == 0) else 1
        # Black lacquer frame + 1px 3/4 top edge + tarnished gold-leaf face
        c.rect(px0, 2 + zig_y, px0 + 4, 9 + zig_y, kr[0])
        c.hline(px0 + 1, px0 + 3, 2 + zig_y, sw[4])  # top bevel of folding screen panel
        gold_col = yl[3] if (panel % 2 == 0) else sw[3]
        if panel == 4:
            gold_col = sw[2]  # eerie dark age stain on right screen panel!
        c.rect(px0 + 1, 3 + zig_y, px0 + 3, 8 + zig_y, gold_col)
        # Faint painted pine/cloud ink motif & eerie dark smudge on panel 4
        c.px(px0 + 2, 6 + zig_y, sw[1] if panel != 4 else ik[0])
    # Dark eerie crack/tear across panel 4 of the gold byobu
    c.line(36, 4, 38, 8, ik[0])

    # Helper for tiny stiff conical ornamental Hina ceramic/wood display figurines (5~6px tall!)
    def draw_hina_cone_figurine(
        cx: int, y_base: int, robe_outer: RGBA, robe_inner: RGBA, accent: RGBA, head_tilt: int = 0
    ) -> None:
        # Wide stiff triangular layered kimono base (5px wide at base, 4px tall)
        c.hline(cx - 3, cx + 3, y_base, kr[0])
        c.hline(cx - 3, cx + 3, y_base - 1, robe_outer)
        c.hline(cx - 2, cx + 2, y_base - 2, robe_outer)
        c.hline(cx - 1, cx + 1, y_base - 3, robe_inner)
        c.px(cx, y_base - 2, accent)      # tiny ceremonial fan / scepter accent
        c.px(cx, y_base - 1, robe_inner)
        # Tiny round white porcelain figurine head (2x2px) + lacquered hair cap (zero live human proportions!)
        hx = cx + head_tilt
        c.rect(hx, y_base - 5, hx + 1, y_base - 4, wh[5])
        c.hline(hx - 1, hx + 2, y_base - 6, kr[0])
        c.px(hx, y_base - 6, yl[4])       # tiny brass crown ornament

    # Tier 1 Top Figurines: Odairi-sama (left, dark navy/gold) & Ohina-sama (right, crimson/pink)
    draw_hina_cone_figurine(24, 12, nv[2], nv[3], yl[4], head_tilt=0)
    draw_hina_cone_figurine(38, 12, rd[3], pk[3], yl[4], head_tilt=0)

    # Flanking Tiny Paper Bonbori Lamps (雪洞) on Tier 1 Left (x=11..15) & Right (x=48..52)
    # Left lamp glows dim eerie amber; Right lamp is flickering/half-extinguished in gloom!
    for lx, lit in ((12, True), (50, False)):
        # Black lacquer base & thin vertical stand post
        c.hline(lx - 1, lx + 1, 13, kr[1])
        c.vline(lx, 9, 12, kr[0])
        # Hexagonal paper lantern shade (5x5px, y=4..8)
        c.rect(lx - 2, 5, lx + 2, 8, cr[5] if lit else cr[2])
        c.hline(lx - 1, lx + 1, 4, kr[1])  # 3/4 top cap rim
        c.hline(lx - 1, lx + 1, 8, kr[1])  # bottom rim
        if lit:
            c.px(lx, 6, yl[5])
            c.px(lx, 7, og[4])
            c.px(lx - 1, 6, pk[4])
        else:
            c.px(lx, 6, cr[1])
            c.px(lx + 1, 7, ik[1])  # dark soot smudge on dead right bonbori!

    # Center Tier 1 tiny white Sanbo offering stand with gold sake cup (x=31..32, y=10..12)
    c.rect(31, 11, 32, 12, cr[4])
    c.px(31, 10, yl[4])

    # Tier 2: Three Miniature Court-Lady Cone Figurines (三人官女, x=19, 31, 44, y_base=21)
    # Notice rightmost figurine has an eerie 1px crooked head tilt!
    draw_hina_cone_figurine(19, 21, rd[2], wh[5], yl[3], head_tilt=0)
    draw_hina_cone_figurine(31, 21, mp[3], wh[4], sw[4], head_tilt=0)
    draw_hina_cone_figurine(44, 21, rd[2], wh[4], yl[2], head_tilt=1)
    # Tiny red lacquer takatsuki sweet stands between them (x=25, x=38, y=19..21)
    for tx in (25, 38):
        c.vline(tx, 20, 21, kr[1])
        c.hline(tx - 1, tx + 1, 19, wh[5])
        c.px(tx, 18, pk[3])

    # Tier 3: Miniature Black-and-Gold Lacquer Wedding Props (御道具: chests, Hishimochi diamond rice cakes)
    # Left miniature black-lacquer tansu chest of drawers (x=12..18, y=25..30)
    c.rect(12, 25, 18, 30, kr[1])
    c.hline(12, 18, 25, kr[3])  # 3/4 top of mini chest
    c.px(14, 27, yl[3])
    c.px(16, 29, yl[3])
    # Twin Diamond Hishimochi 3-color layered rice cakes on black stands (x=24..27 and x=36..39, y=27..30)
    for hx in (24, 36):
        c.hline(hx, hx + 3, 30, kr[1])
        c.hline(hx, hx + 3, 29, fl[3])   # green mugwort layer
        c.hline(hx, hx + 3, 28, wh[5])   # white snow layer
        c.hline(hx + 1, hx + 2, 27, pk[3])  # pink peach layer
    # Center miniature black-and-gold lacquer mirror stand / tea box (x=30..33, y=26..30)
    c.rect(30, 27, 33, 30, kr[1])
    c.hline(30, 33, 27, yl[3])
    c.rect(31, 25, 32, 26, yl[4])
    # Right miniature black-lacquer長持 (nagamochi) trunk (x=44..51, y=26..30)
    c.rect(44, 26, 51, 30, kr[1])
    c.hline(44, 51, 26, kr[3])
    c.px(46, 28, yl[3])
    c.px(49, 28, yl[2])

    # Tier 4 (Bottom Tier, y_base=39): Miniature Cherry (左近の桜) & Mandarin (右近の橘) Pots + Lacquer Ox-Cart
    # Left miniature black fence pot + pink cherry blossom tree (x=10..16, y=33..39)
    c.rect(11, 37, 15, 39, kr[1])
    c.hline(11, 15, 37, dw[4])
    c.vline(13, 35, 37, dw[2])
    c.rect(11, 33, 15, 35, fl[2])
    c.px(12, 33, pk[4])
    c.px(14, 34, pk[3])
    c.px(11, 34, pk[4])

    # Center miniature black-and-gold lacquer Gosho-guruma court carriage prop (x=25..35, y=34..39)
    c.rect(27, 34, 33, 38, kr[1])
    c.hline(26, 34, 34, yl[3])
    c.px(30, 36, yl[4])
    # Tiny spoked carriage wheels
    c.rect(26, 37, 28, 39, dw[3])
    c.px(27, 38, yl[3])
    c.rect(32, 37, 34, 39, dw[3])
    c.px(33, 38, yl[3])

    # Eerie toppled/fallen miniature figurine lying sideways on right of Tier 4 (x=39..44, y=37..39)!
    c.rect(39, 37, 42, 39, rd[2])
    c.px(40, 38, yl[3])
    c.rect(43, 38, 44, 39, wh[4])  # tiny fallen porcelain figurine head

    # Right miniature black fence pot + orange tachibana tree (x=48..54, y=33..39)
    c.rect(49, 37, 53, 39, kr[1])
    c.hline(49, 53, 37, dw[4])
    c.vline(51, 35, 37, dw[2])
    c.rect(49, 33, 53, 35, fl[2])
    c.px(50, 33, og[4])
    c.px(52, 34, og[3])

    # Gold brocade corner tassels at top rear corners of crimson stand (x=6, x=57, y=9..12)
    c.vline(6, 9, 12, yl[3])
    c.vline(57, 9, 12, yl[2])

    c.save("jp-j17-hinamatsuri-st")


# ---------------------------------------------------------------------------
# 3. jp-j17-ichimatsu-case (2x3 = 32x48, Class A)
# Dark-framed glass display case resting on a low chest enclosing an ornate
# traditional crimson-kimono Japanese display doll figurine.
# ---------------------------------------------------------------------------
def gen_ichimatsu_case() -> None:
    c = PixelCanvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    ik = P["ink"]
    gl = P["glass"]
    tl = P["tile"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    sw = P["straw"]
    pv = P["pavement"]

    # Ground contact shadow (y=45..46)
    c.rect(4, 45, 28, 46, kr[0])
    c.hline(3, 27, 44, pv[0])

    # 1) Class A Low Dark-Wood Ko-Dansu Chest Base (x=3..28, y=29..44)
    # 4px deep 3/4 chest top ledge visible around glass case base (y=29..32) + 1px front bevel (y=33)
    c.rect(3, 29, 28, 32, dw[3])
    c.box(3, 29, 28, 33, dw[0])
    c.hline(4, 27, 30, wd[3])
    c.hline(3, 28, 33, wd[4])     # crisp front chest lip
    c.px(3, 33, dw[1])
    c.px(28, 33, dw[1])
    c.hline(4, 27, 34, dw[0])     # under-lip shadow

    # Front chest face with two side-by-side drawers & carved bracket feet (y=35..44)
    c.rect(4, 35, 27, 42, dw[2])
    c.vline(3, 34, 44, dw[0])
    c.vline(28, 34, 44, dw[0])
    c.box(5, 36, 15, 40, dw[1])
    c.box(16, 36, 26, 40, dw[1])
    c.hline(9, 11, 38, yl[3])     # tarnished brass drawer pulls
    c.hline(20, 22, 38, yl[3])
    # Bottom skirt & corner feet
    c.hline(4, 27, 42, dw[0])
    c.rect(3, 42, 7, 44, dw[1])
    c.hline(3, 7, 44, dw[0])
    c.rect(24, 42, 28, 44, dw[1])
    c.hline(24, 28, 44, dw[0])

    # 2) Dark-Framed Glass Display Case (人形ケース, x=5..26, y=3..31)
    # Interior dusky glass backdrop & inner black-lacquer floor plinth (x=6..25, y=8..30)
    c.rect(6, 8, 25, 30, gl[0])
    # Faint rear corner wood mullions seen through dark glass (`x=8` and `x=23`) for true 3D glass depth!
    c.vline(8, 9, 27, tl[1])
    c.vline(23, 9, 27, tl[1])
    # Golden-brown paper/brocade backboard inside rear of glass case (x=9..22, y=9..27)
    c.rect(9, 9, 22, 27, dw[1])
    c.box(9, 9, 22, 27, sw[1])
    # Subtle faded gold pine/cloud speck on backboard
    c.px(11, 11, sw[2])
    c.px(20, 12, sw[2])

    # Inner black-lacquer doll stand pedestal inside glass case (x=9..22, y=27..29)
    c.rect(8, 27, 23, 29, kr[1])
    c.hline(8, 23, 27, kr[3])

    # 3) Ornate Crimson-Kimono Porcelain Ichimatsu Display Doll Figurine INSIDE the Glass Case (x=11..20, y=12..27)
    # Strictly an immobile antique display doll on a stand rod: stiff symmetrical kimono sleeves & wooden stand base!
    # Doll feet / white tabi socks resting motionless on black stand (y=27)
    c.px(14, 27, wh[5])
    c.px(17, 27, wh[4])
    # Crimson floral furisode kimono skirt & wide hanging sleeves (y=18..26)
    c.rect(13, 18, 18, 26, rd[3])
    c.vline(13, 19, 26, mp[2])
    c.vline(18, 19, 26, mp[1])
    # Stiff rectangular hanging kimono sleeves (袖, x=11..12 and x=19..20, y=18..24)
    c.rect(11, 18, 12, 24, rd[4])
    c.hline(11, 12, 24, mp[1])
    c.px(11, 21, yl[4])           # gold blossom motif on sleeve
    c.rect(19, 18, 20, 24, rd[2])
    c.hline(19, 20, 24, mp[0])
    c.px(20, 22, yl[3])
    # Gold & green brocade Obi sash tied stiffly across middle (x=13..18, y=20..21)
    c.rect(13, 20, 18, 21, yl[4])
    c.hline(13, 18, 21, sw[3])
    c.px(15, 20, rd[4])           # red obijime cord knot
    # White collar (半衿) & tiny porcelain doll hands tucked stiffly at waist
    c.px(15, 18, wh[5])
    c.px(16, 18, cw[4])
    c.px(12, 20, wh[5])
    c.px(19, 20, cw[4])
    # Floral gold hem pattern at kimono bottom
    c.px(14, 24, yl[4])
    c.px(16, 25, yl[3])
    c.px(15, 26, mp[2])

    # Porcelain Ichimatsu Doll Head with straight black Okappa bob hair (x=12..19, y=11..17)
    c.rect(13, 12, 18, 17, wh[5])     # pale porcelain doll face
    c.vline(18, 13, 17, cw[3])        # cool porcelain shadow side
    # Straight jet-dark okappa bob hair framing face & bangs (y=11..16)
    c.hline(13, 18, 11, kr[1])
    c.hline(12, 19, 12, kr[0])
    c.hline(13, 18, 13, kr[0])        # straight doll bangs
    c.px(15, 13, kr[2])               # glossy hair highlight
    c.vline(12, 13, 16, kr[0])        # left bob locks
    c.vline(19, 13, 16, kr[0])        # right bob locks
    # Tiny crimson hair ribbon ornament (kanzashi) on left temple
    c.px(12, 12, rd[4])
    # Eerie motionless dark glass doll eyes & tiny crimson dot lips
    c.px(14, 15, ik[0])
    c.px(17, 15, ik[0])
    c.px(15, 16, rd[3])

    # Small wooden name plaque standing inside front-left of case (x=8..9, y=25..28)
    c.rect(8, 25, 9, 28, wd[4])
    c.px(8, 26, ik[0])

    # 4) Outer Class A 3/4 Dark-Wood Display Case Frame & Front Glass Reflections!
    # 5px Deep 3/4 Top Frame + Top Glass Roof Pane (x=5..26, y=3..7) + 1px Front Frame Lip (y=8)
    c.rect(5, 3, 26, 7, dw[2])
    c.box(5, 3, 26, 8, dw[0])
    # Recessed top glass roof pane inside the 3/4 top wooden frame (x=7..24, y=4..6)
    c.rect(7, 4, 24, 6, tl[2])
    c.hline(7, 24, 4, gl[1])
    c.line(9, 4, 13, 6, gl[5])        # top glass specular streak
    c.line(14, 4, 17, 6, tl[4])
    # Crisp 1px front wooden top bezel lip (y=8)
    c.hline(5, 26, 8, wd[4])
    c.px(5, 8, dw[1])
    c.px(26, 8, dw[1])

    # Front Left & Right Vertical Dark-Wood Corner Mullions & Bottom Case Frame (y=9..31)
    c.vline(5, 9, 31, dw[0])
    c.vline(6, 9, 30, dw[3])
    c.vline(25, 9, 30, dw[1])
    c.vline(26, 9, 31, dw[0])
    c.hline(5, 26, 30, dw[2])
    c.hline(5, 26, 31, dw[0])

    # Crisp Front Glass Specular Glints at outer glass corners (kept clear of doll silhouette!)
    c.line(7, 10, 10, 13, gl[5])
    c.line(8, 10, 10, 12, cw[5])
    c.line(7, 23, 9, 25, tl[4])
    c.vline(24, 10, 26, tl[2])
    c.px(23, 10, gl[4])
    c.px(24, 11, gl[5])

    c.save("jp-j17-ichimatsu-case")


# ---------------------------------------------------------------------------
# 4. jp-j17-haunted-fusuma (4x3 = 64x48, Class A)
# Aged Japanese paper sliding fusuma door with jagged torn paper slats
# revealing pitch darkness and eerie smudges inside.
# ---------------------------------------------------------------------------
def gen_haunted_fusuma() -> None:
    c = PixelCanvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    cr = P["cream"]
    kn = P["kinari"]
    sn = P["stone"]
    sw = P["straw"]
    mp = P["maple"]
    pv = P["pavement"]

    # Ground contact shadow (y=45..46)
    c.hline(3, 61, 46, kr[0])
    c.hline(2, 60, 45, pv[0])

    # 1) 3/4 Wooden Shikii Double-Grooved Sliding Floor Sill (敷居, x=2..61, y=40..44)
    c.rect(2, 40, 61, 42, wd[3])
    c.hline(3, 60, 40, dw[1])     # rear sliding groove track
    c.hline(3, 60, 41, cd[3])     # middle ridge between grooves
    c.hline(3, 60, 42, dw[1])     # front sliding groove track
    c.hline(2, 61, 43, wd[4])     # front sill bevel lip
    c.hline(2, 61, 44, dw[0])     # bottom sill edge
    c.vline(2, 40, 44, dw[0])
    c.vline(61, 40, 44, dw[0])

    # 2) Class A 6px Deep 3/4 Aged Cedar Kamoi Lintel Header Beam (鴨居, x=2..61, y=2..10)
    c.rect(2, 2, 61, 7, dw[4])
    c.box(2, 2, 61, 8, dw[0])
    c.hline(3, 60, 3, wd[4])
    c.hline(3, 60, 6, dw[3])
    # Wood grain knots & joinery seams on 3/4 top beam
    for jx in (14, 31, 48):
        c.vline(jx, 3, 7, dw[2])
        c.vline(jx + 1, 3, 7, wd[4])
    c.hline(19, 25, 4, wd[3])
    c.hline(38, 44, 5, dw[2])
    # Crisp 1px front lintel bevel lip (y=8) + 2px deep track shadow (y=9..10)
    c.hline(2, 61, 8, cd[4])
    c.px(2, 8, dw[1])
    c.px(61, 8, dw[1])
    c.hline(3, 60, 9, dw[0])
    c.hline(3, 60, 10, dw[1])

    # 3) Left & Right Heavy Room Cedar Hashira Pillars (x=3..7 and x=56..60, y=9..42)
    for px0, is_right in ((3, False), (56, True)):
        c.rect(px0, 9, px0 + 4, 42, dw[3])
        c.vline(px0, 9, 42, dw[0])
        c.vline(px0 + 1, 10, 41, wd[3] if not is_right else dw[4])
        c.vline(px0 + 3, 10, 41, dw[1])
        c.vline(px0 + 4, 9, 42, dw[0])

    # Pitch-dark haunted room interior behind both sliding panels (x=8..55, y=11..40)
    c.rect(8, 11, 55, 40, ik[0])
    # Ominous 2px ajar center gap between the two sliding fusuma panels (x=31..32, y=11..41)!
    c.vline(31, 11, 41, kr[0])
    c.vline(32, 11, 41, ik[0])
    # Subtle eerie pale-gray fingers / smudge gripping edge inside the dark ajar gap at y=23..26!
    c.px(31, 24, sn[3])
    c.px(31, 26, sn[2])

    # 4) Twin Aged Fusuma Sliding Panels: Left Panel (x=8..30, y=11..40) & Right Panel (x=33..55, y=11..41)
    panels = [
        (8, 30, 11, 40, 27),   # left fusuma (on rear track, hikite pull at x=27)
        (33, 55, 11, 41, 36),  # right fusuma (on front track, hikite pull at x=36)
    ]

    for x0, x1, y0, y1, pull_x in panels:
        # Black-lacquer perimeter框 (kamachi) frame around each fusuma leaf
        c.rect(x0, y0, x1, y1, kr[1])
        c.box(x0, y0, x1, y1, kr[0])
        # Aged, yellowed, damp-mildewed fusuma washi paper surface
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                # Subtle aged paper mottling + traditional faded bottom sansui mountain/mist wash (y >= 31)
                noise = (x * 7 + y * 13) % 11
                if y >= 34:
                    col = sn[2] if noise < 4 else (cr[1] if noise < 8 else sn[3])
                elif y >= 30:
                    col = cr[2] if noise < 5 else (sn[3] if noise < 9 else kn[2])
                else:
                    col = cr[3] if noise < 6 else (kn[3] if noise < 9 else cr[2])
                # Damp water-stain creeping from top & bottom corners
                if (x - x0 + y - y0) < 6 or (x1 - x + y1 - y) < 7:
                    col = sn[2] if noise % 2 == 0 else cr[1]
                c.px(x, y, col)

        # Eerie dark smudges & dragged hand/stain streaks on aged fusuma paper!
        if x0 == 8:
            # Left panel: eerie dark smeared handprint & downward drag stain near upper-left (x=11..15, y=14..21)
            for sx, sy, scol in (
                (12, 15, sn[1]), (13, 15, ik[2]), (14, 15, sn[1]),
                (12, 16, ik[2]), (13, 16, ik[1]), (14, 16, ik[2]),
                (11, 14, sn[2]), (13, 13, sn[1]), (15, 14, sn[2]),
                (13, 17, sn[1]), (13, 18, sn[2]), (14, 19, cr[0]), (13, 20, cr[0]),
            ):
                c.px(sx, sy, scol)
        else:
            # Right panel: ominous dark rust-crimson & ink seepage smudge near lower-right (x=46..51, y=28..36)
            for sy in range(29, 37):
                for sx in range(47, 52):
                    if (sx + sy) % 2 == 0 and abs(sx - 49) <= (37 - sy) // 2 + 1:
                        c.px(sx, sy, mp[1] if sy < 33 else cr[0])
            c.px(49, 30, ik[1])
            c.px(48, 31, mp[0])

    # 5) Large Jagged Torn Paper Holes Exposing Thin Wooden Kumiko Lattice Slats & Pitch Darkness!
    # Helper to tear an organic jagged polygon/mask out of a fusuma panel, draw inner wood slats + pitch darkness + curled paper flaps
    def tear_fusuma_hole(cx: float, cy: float, rx: float, ry: float, panel_x0: int, panel_x1: int) -> None:
        # Carve pitch-black void first, with jagged irregular paper silhouette
        hole_pts: set[tuple[int, int]] = set()
        for y in range(13, 39):
            for x in range(panel_x0 + 2, panel_x1 - 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                jag = 0.22 * math.sin(x * 1.7 + y * 0.9) + 0.16 * math.cos(y * 2.1 - x * 0.6)
                if nx * nx + ny * ny <= 1.0 + jag:
                    hole_pts.add((x, y))
                    # Deep pitch-dark void inside torn fusuma (ink[0] / kuro[0])
                    c.px(x, y, kr[0] if (x + y) % 3 == 0 else ik[0])

        # Draw exposed thin internal wooden shitaji/kumiko lattice slats (下地組子) crossing the void!
        for sx in range(panel_x0 + 4, panel_x1 - 2, 4):
            for y in range(13, 39):
                if (sx, y) in hole_pts:
                    # Break center vertical slat mid-hole so it looks violently clawed/snapped!
                    if abs(sx - cx) < 2.2 and abs(y - cy) < 2.4:
                        continue
                    c.px(sx, y, wd[4] if x0 == 8 else cd[3])
        for sy in range(16, 38, 5):
            for x in range(panel_x0 + 2, panel_x1 - 1):
                if (x, sy) in hole_pts:
                    if abs(x - cx) < 1.8 and abs(sy - cy) < 2.2:
                        continue
                    c.px(x, sy, cd[3] if x < cx else wd[3])
                    if (x, sy + 1) in hole_pts:
                        c.px(x, sy + 1, dw[1])

        # Crisp ragged bright/curled torn paper edges around the perimeter of the tear!
        for (x, y) in hole_pts:
            is_edge = any((x + dx, y + dy) not in hole_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                # Top/left torn flaps catch pale curled paper light; bottom/right cast dark shadow
                flap_hi = cr[5] if (x + y) % 2 == 0 else kn[4]
                flap_lo = cr[1] if (x + y) % 2 == 0 else sn[1]
                c.px(x, y, flap_hi if (y <= cy or x <= cx) else flap_lo)

    # Big diagonal claw/tear across Left Fusuma center-right (x=15..27, y=18..33)
    tear_fusuma_hole(20.5, 25.5, 5.8, 6.8, 8, 30)
    # Second jagged tear in Right Fusuma upper-center (x=38..49, y=15..27) + smaller lower rip
    tear_fusuma_hole(43.5, 20.5, 5.2, 5.4, 33, 55)
    tear_fusuma_hole(40.5, 33.5, 3.2, 2.8, 33, 55)

    # Oval Recessed Hikite Finger Pulls (引手) on both panels (placed cleanly away from tears)
    for pull_x, py in ((27, 25), (36, 26)):
        c.rect(pull_x, py, pull_x + 1, py + 2, kr[0])
        c.px(pull_x, py, sw[2])
        c.px(pull_x + 1, py + 2, sw[1])

    # Dangling curled strip of torn washi paper hanging over the bottom shikii sill at x=21, y=38..42!
    c.vline(21, 38, 41, cr[4])
    c.px(22, 41, cr[2])

    c.save("jp-j17-haunted-fusuma")


# ---------------------------------------------------------------------------
# 5. jp-j17-grandfather-clk (2x4 = 32x64, Class A)
# Tall dusty dark-mahogany Showa pendulum standing clock with faded dial
# stopped at midnight and cracked glass door.
# ---------------------------------------------------------------------------
def gen_grandfather_clk() -> None:
    c = PixelCanvas(32, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    sn = P["stone"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow shifted down-right (y=60..62)
    c.rect(6, 61, 27, 62, kr[0])
    c.hline(5, 26, 60, pv[0])

    # 1) Class A 6px Deep 3/4 Dusty Dark-Mahogany Top Hood Crown (x=5..26, y=3..8) + 1px Lip (y=9)
    # Strictly vertical parallel sides (zero trapezoid!)
    c.rect(5, 3, 26, 8, dw[3])
    c.box(5, 3, 26, 9, dw[0])
    c.hline(6, 25, 4, ch[3])
    # Grey dust layer accumulated on the 3/4 horizontal top roof + corner cobweb speck!
    for x in range(7, 25):
        if (x * 5) % 3 != 0:
            c.px(x, 5, sn[3] if x < 18 else sn[2])
        if (x * 7) % 4 == 0:
            c.px(x, 6, sn[2])
    # Tiny finials / carved Showa crown blocks at left & right front corners (y=2..4)
    c.rect(5, 2, 7, 3, ch[3])
    c.px(6, 2, sn[3])
    c.rect(24, 2, 26, 3, dw[3])
    c.px(25, 2, sn[2])
    # Crisp 1px front mahogany cornice lip (y=9) + 2px deep eave shadow (y=10..11)
    c.hline(5, 26, 9, ch[5])
    c.px(5, 9, dw[1])
    c.px(26, 9, dw[1])
    c.hline(6, 25, 10, dw[0])
    c.hline(6, 25, 11, dw[1])

    # 2) Upper Dial Hood Cabinet (x=6..25, y=12..28)
    c.rect(6, 12, 25, 28, dw[2])
    c.vline(6, 12, 28, dw[0])
    c.vline(7, 12, 28, ch[3])     # left carved pilaster highlight
    c.vline(24, 12, 28, dw[1])    # right carved pilaster shadow
    c.vline(25, 12, 28, dw[0])

    # Brass-spandrel dial recess (x=9..22, y=13..26)
    c.rect(9, 13, 22, 26, dw[0])
    # Tarnished brass corner spandrels
    for sx, sy in ((10, 14), (21, 14), (10, 25), (21, 25)):
        c.px(sx, sy, sw[3])

    # Faded Aged Cream Octagonal Showa Clock Dial (cx=15.5, cy=19.5, rx=5.5, ry=5.5)
    c.ellipse_fill(15.5, 19.5, 5.6, 5.6, sw[2])
    c.ellipse_fill(15.5, 19.5, 4.8, 4.8, cr[4])
    # Aged yellowing stain on lower-right of dial
    c.px(17, 21, cr[3])
    c.px(18, 20, cr[2])
    c.px(16, 22, cr[3])
    # 12, 3, 6, 9 o'clock dark Roman/Arabic tick dots
    c.px(15, 15, ik[1])
    c.px(16, 15, ik[1])
    c.px(20, 19, ik[2])
    c.px(15, 23, ik[2])
    c.px(11, 19, ik[2])
    c.px(13, 16, cr[1])
    c.px(18, 16, cr[1])
    c.px(13, 22, cr[1])
    c.px(18, 22, cr[1])
    # Twin Winding Keyholes at y=20 (x=14 and x=17)
    c.px(13, 20, dw[1])
    c.px(18, 20, dw[1])
    # BOTH Clock Hands Stopped Dead Straight Up at 12:00 MIDNIGHT! (x=15..16, y=15..19)
    c.vline(15, 15, 19, ik[0])    # long minute hand at 12
    c.vline(16, 17, 19, ik[0])    # short hour hand at 12
    c.px(15, 19, yl[3])           # brass center pin
    # Faint diagonal glass sheen + hairline crack on upper dial glass
    c.line(11, 16, 13, 18, cw[5])

    # 3) Protruding Middle Waist Molding Ledge (x=5..26, y=29..31 — 2px 3/4 ledge + shadow)
    c.hline(5, 26, 29, ch[4])
    c.hline(5, 26, 30, dw[2])
    c.hline(6, 25, 31, dw[0])
    c.px(5, 29, dw[0])
    c.px(26, 29, dw[0])

    # 4) Tall Trunk Body & Cracked Glass Pendulum Door (x=6..25, y=32..53)
    c.rect(6, 32, 25, 53, dw[2])
    c.vline(6, 32, 53, dw[0])
    c.vline(7, 32, 53, ch[3])
    c.vline(8, 32, 53, dw[3])
    c.vline(23, 32, 53, dw[1])
    c.vline(24, 32, 53, dw[1])
    c.vline(25, 32, 53, dw[0])
    # Door frame & tiny brass latch knob on right stile (x=22, y=42)
    c.box(9, 33, 22, 52, dw[1])
    c.px(22, 42, sw[4])

    # Dark Glass Pendulum Window (x=11..20, y=34..51)
    c.rect(10, 34, 21, 51, dw[0])
    for y in range(35, 51):
        for x in range(11, 21):
            c.px(x, y, gl[0] if x >= 15 else tl[0])

    # Motionless Tarnished-Brass Pendulum Rod & Round Bob Stopped Dead Center (x=15..16, y=35..48)
    c.vline(15, 35, 44, sw[3])
    c.vline(16, 35, 44, sw[1])
    c.ellipse_fill(15.5, 46.2, 2.6, 2.6, sw[2])
    c.ellipse_fill(15.2, 45.8, 1.7, 1.7, yl[4])
    c.px(14, 45, yl[5])           # specular glint on brass pendulum disc

    # Asymmetric Jagged Fracture Crack radiating from left glass edge (avoids symmetric X pattern!)
    c.px(11, 41, wh[6])           # bright fracture impact origin on left edge
    c.line(12, 41, 15, 43, cw[4])
    c.line(15, 43, 19, 42, gl[5])
    c.line(14, 42, 17, 48, tl[5])
    c.line(12, 42, 14, 46, gl[3])

    # Dusty cobweb clinging between left waist molding & trunk (x=7..10, y=31..34)
    c.line(7, 31, 10, 31, sn[3])
    c.line(7, 33, 9, 31, sn[2])

    # 5) Stepped 3/4 Plinth Base & Dusty Bracket Feet (x=5..26, y=54..61)
    c.hline(5, 26, 54, sn[3])     # dusty top edge of plinth molding!
    c.hline(5, 26, 55, ch[4])
    c.rect(5, 56, 26, 59, dw[2])
    c.box(5, 55, 26, 59, dw[0])
    c.box(8, 56, 23, 58, dw[3])
    # Sturdy corner bracket feet (y=59..61)
    c.rect(5, 59, 9, 61, dw[1])
    c.hline(5, 9, 61, dw[0])
    c.rect(22, 59, 26, 61, dw[1])
    c.hline(22, 26, 61, dw[0])

    c.save("jp-j17-grandfather-clk")


# ---------------------------------------------------------------------------
# 6. jp-j17-creaky-stair-hl (3x3 = 48x48, Class A)
# Steep shadowy old Japanese wooden townhouse staircase ascending into deep
# pitch-black attic gloom.
# ---------------------------------------------------------------------------
def gen_creaky_stair_hl() -> None:
    c = PixelCanvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    sn = P["stone"]
    pv = P["pavement"]

    # Ground contact shadow at base of staircase (x=4..44, y=45..46)
    c.rect(5, 45, 44, 46, kr[0])
    c.hline(4, 43, 44, pv[0])

    # 1) Upper Stairwell Attic Frame & 6px Deep 3/4 Timber Header Beam (x=4..43, y=2..19)
    # Strictly parallel vertical outer stairwell walls x=4..43 (zero 1-point trapezoid!)
    c.rect(4, 2, 43, 7, dw[3])
    c.box(4, 2, 43, 8, dw[0])
    c.hline(5, 42, 3, wd[3])
    c.hline(5, 42, 6, dw[2])
    # Timber beam joints & dust on 3/4 top beam
    c.vline(10, 3, 7, dw[1])
    c.vline(37, 3, 7, dw[1])
    c.hline(15, 28, 4, sn[2])     # dusty top beam
    # Crisp 1px front attic lintel bevel lip (y=8) + 2px deep eave shadow (y=9..10)
    c.hline(4, 43, 8, ch[4])
    c.px(4, 8, dw[1])
    c.px(43, 8, dw[1])
    c.hline(5, 42, 9, dw[0])
    c.hline(5, 42, 10, ik[0])

    # 2) Pitch-Black Attic Void Opening Swallowing the Top of the Stairs (x=10..37, y=9..21)
    c.rect(10, 9, 37, 21, kr[0])
    c.rect(11, 10, 36, 19, ik[0])
    # Dusty cobweb strands hanging from upper-left & upper-right corners of the pitch-black attic mouth!
    c.line(10, 10, 16, 10, sn[2])
    c.line(10, 14, 14, 10, sn[3])
    c.line(10, 12, 12, 10, sn[3])
    c.line(37, 10, 32, 10, sn[2])
    c.line(37, 13, 34, 10, sn[1])

    # 3) Seven Steep Townhouse Wooden Steps (箱階段, x=10..37, y=15..44)
    # Ascending South-to-North: bottom steps catch dim hallway light; upper steps fade seamlessly into attic darkness!
    # Each step: 2~3px horizontal 3/4 wooden tread + 1px worn front nosing lip + 2px shadowed vertical riser
    steps_spec = [
        # (y_tread0, y_nosing, y_riser_end, tread_col, nosing_col, worn_center_col, riser_col, warped)
        (15, 16, 17, ik[0], dw[0], dw[1], kr[0], False),     # Step 7 (swallowed in pitch gloom!)
        (18, 20, 21, dw[0], dw[1], dw[2], kr[0], False),     # Step 6 (emerging from gloom)
        (22, 24, 25, dw[1], dw[3], wd[2], dw[0], True),      # Step 5 (warped creaky board!)
        (26, 28, 29, dw[2], wd[3], wd[4], dw[0], False),     # Step 4
        (30, 32, 34, dw[3], wd[4], ch[4], dw[1], True),      # Step 3 (creaky split plank!)
        (35, 37, 39, wd[3], ch[4], cd[4], dw[1], False),     # Step 2
        (40, 42, 44, wd[4], cd[4], cd[5], dw[1], False),     # Step 1 (bottom step at hallway floor)
    ]

    for idx, (yt0, ynose, yriser, tcol, ncol, wcol, rcol, warped) in enumerate(steps_spec):
        # Horizontal 3/4 tread surface
        c.rect(10, yt0, 37, ynose - 1, tcol)
        # Side stairwell wall cast shadows darkening left 2px & right 3px of every step
        if idx >= 2:
            c.rect(10, yt0, 11, ynose, dw[1] if idx < 5 else dw[2])
            c.rect(35, yt0, 37, ynose, dw[0] if idx < 5 else dw[1])
        # Front nosing bevel lip with worn paler center footpath (x=18..29) from decades of footsteps!
        for x in range(10, 38):
            sag = 1 if (warped and 19 <= x <= 27) else 0
            ny = ynose + sag
            if 18 <= x <= 29:
                col = wcol
            elif 12 <= x <= 34:
                col = ncol
            else:
                col = tcol
            c.px(x, ny, col)
            # Dark 1px creaky gap directly under warped nosing!
            if sag == 1:
                c.px(x, ynose, kr[0])
        # Vertical wooden riser below nosing
        for y in range(ynose + 1, yriser + 1):
            for x in range(10, 38):
                if y == yriser:
                    c.px(x, y, kr[0] if idx < 4 else dw[0])
                else:
                    c.px(x, y, rcol)
        # Aged board seam & rusted iron nail dots on lower steps
        if idx >= 3:
            c.vline(24, yt0, ynose - 1, dw[1])
            c.px(13, yt0 + 1, dw[0])
            c.px(34, yt0 + 1, dw[0])
        # Dust & cobweb in lower step corners
        if idx in (4, 6):
            c.px(10, yt0, sn[2])
            c.px(11, yt0, sn[3])
            c.px(37, yt0, sn[1])

    # 4) Left & Right Heavy Stairwell Side Timber Stringers & Bottom Newel Posts (x=4..9 and x=38..43)
    for px0, is_right in ((4, False), (38, True)):
        # Upper vertical stairwell wall jamb framing the dark attic mouth (y=9..31)
        c.rect(px0, 9, px0 + 5, 31, dw[2] if not is_right else dw[1])
        c.vline(px0, 9, 44, dw[0])
        c.vline(px0 + 5, 9, 44, dw[0])
        c.vline(px0 + 1, 9, 30, wd[2] if not is_right else dw[2])
        # Stepped diagonal inner handrail/stringer molding descending toward front newel post (y=20..32)
        for dy in range(12):
            hy = 20 + dy
            c.hline(px0 + 1, px0 + 4, hy, dw[3] if dy % 3 != 0 else wd[3])

        # Sturdy Square Bottom Newel Post with 4px Deep 3/4 Top Cap! (y=31..44)
        c.rect(px0, 31, px0 + 5, 34, wd[3] if not is_right else dw[4])
        c.box(px0, 31, px0 + 5, 35, dw[0])
        c.hline(px0 + 1, px0 + 4, 32, ch[4] if not is_right else wd[3])
        c.hline(px0 + 1, px0 + 4, 35, cd[4] if not is_right else ch[4])  # crisp front bevel of newel cap
        # Vertical front face of newel post (y=36..44)
        c.rect(px0 + 1, 36, px0 + 4, 43, dw[2] if not is_right else dw[1])
        c.vline(px0 + 1, 36, 43, wd[3] if not is_right else dw[3])
        c.hline(px0, px0 + 5, 44, dw[0])

    c.save("jp-j17-creaky-stair-hl")


# ---------------------------------------------------------------------------
# 7. jp-j17-attic-crawl-ht (3x2 = 48x32, Class A)
# Aged timber Japanese hallway ceiling attic hatch slid ominously ajar with
# a hanging pull-cord descending from darkness.
# ---------------------------------------------------------------------------
def gen_attic_crawl_ht() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    sw = P["straw"]
    cr = P["cream"]
    sn = P["stone"]
    pv = P["pavement"]

    # Small ominous shadow spot directly under the dangling pull-cord toggle (x=15..19, y=30)
    c.hline(15, 19, 30, pv[0])
    c.hline(16, 18, 30, kr[0])

    # 1) Class A Overhead Hallway Ceiling Timber Frame & Joist Box (天井点検口, x=3..44, y=2..23)
    # Deep 3/4 horizontal ceiling plane (y=2..17) + 1px front bevel lip (y=18) + 5px front vertical timber beam (y=19..23)!
    c.rect(3, 2, 44, 17, dw[3])
    c.box(3, 2, 44, 18, dw[0])

    # Surrounding traditional Sao-buchi ceiling cedar boards & cross battens on the 3/4 top plane
    for y in range(3, 17):
        for x in range(4, 44):
            plank = ((y - 3) // 4 + x // 11) % 3
            c.px(x, y, wd[3] if plank == 0 else (dw[4] if plank == 1 else dw[3]))
    # Thin horizontal ceiling board seams
    for sy in (6, 10, 14):
        c.hline(4, 43, sy, dw[2])

    # Crisp 1px front ceiling beam bevel molding (y=18)
    c.hline(3, 44, 18, cd[4])
    c.px(3, 18, dw[1])
    c.px(44, 18, dw[1])

    # 5px Vertical Front Timber Fascia Beam (y=19..23) with mortise-tenon beam pegs!
    c.rect(3, 19, 44, 23, dw[2])
    c.hline(4, 43, 19, dw[0])     # 1px under-lip eave shadow
    c.hline(4, 43, 20, wd[2])
    c.hline(4, 43, 22, dw[1])
    c.hline(3, 44, 23, dw[0])
    c.vline(3, 18, 23, dw[0])
    c.vline(44, 18, 23, dw[0])
    # Exposed square cross-joist end tenons along front beam face (`x=7..9`, `x=23..25`, `x=38..40`)
    for tx in (7, 23, 38):
        c.rect(tx, 20, tx + 2, 22, dw[3])
        c.box(tx, 20, tx + 2, 22, dw[0])
        c.px(tx + 1, 21, ch[4])

    # 2) Raised Square Attic Hatch Trim Coaming Frame on the 3/4 Ceiling Plane (x=8..39, y=4..16)
    c.box(8, 4, 39, 16, dw[0])
    c.box(9, 5, 38, 15, ch[4])
    c.hline(9, 38, 16, wd[4])     # front raised coaming lip

    # 3) Left Half of Hatch: Slid Ominously Ajar into Pitch-Black Attic Void! (x=10..23, y=6..14)
    c.rect(10, 6, 23, 14, kr[0])
    c.rect(11, 8, 22, 14, ik[0])
    # Visible 2px 3/4 inner northern wooden framing thickness inside the open hole (y=6..7)
    c.hline(10, 23, 6, dw[1])
    c.hline(10, 23, 7, dw[2])
    c.vline(10, 6, 14, dw[1])
    # Dusty gray cobweb stretched across top-left corner of the dark crawlspace void
    c.line(10, 9, 14, 6, sn[3])
    c.line(10, 11, 16, 6, sn[2])
    # Subtle eerie pale glint deep inside the attic darkness (something watching? or dusty nail glint, just 2 subtle pixels!)
    c.px(13, 11, sn[2])
    c.px(19, 10, sn[1])

    # 4) Right Half of Hatch: Aged Wooden Hatch Board Slid Partway Aside to the Right! (x=23..37, y=6..14)
    # Shows 1px left vertical board thickness edge (`x=23`) + wood-slat top surface (`x=24..37`)
    c.vline(23, 6, 14, dw[0])
    c.vline(24, 6, 14, cd[4])     # bright left edge of slid hatch lid catching light
    c.rect(25, 6, 37, 14, wd[3])
    for hy in (8, 11, 13):
        c.hline(25, 37, hy, dw[3])
    for hx in (28, 33):
        c.vline(hx, 6, 14, wd[4])
    # Dusty smudge near pull-ring anchor on hatch lid
    c.px(25, 10, sn[3])
    c.px(26, 10, sn[2])

    # 5) Hanging Frayed Braided Pull-Cord Descending from Inside the Attic Darkness! (x=16..17, y=10..29)
    # Emerges from pitch-black attic void at (16, 10), crosses front timber beam (y=18..23), dangles down to y=29!
    cord_x = [16, 16, 16, 17, 17, 17, 16, 16, 16, 16, 17, 17, 17, 16, 16, 16, 16]
    for idx, cx in enumerate(cord_x):
        cy = 10 + idx
        c.px(cx, cy, sw[5] if idx % 2 == 0 else cr[4])
        c.px(cx + 1, cy, dw[0] if 18 <= cy <= 23 else sw[1])  # crisp shadow against beam & air
    # Aged wooden ring / cylindrical toggle bead tied at bottom end of pull-cord (x=15..18, y=26..28)
    c.rect(15, 26, 18, 28, dw[0])
    c.rect(16, 26, 17, 28, ch[5])
    c.px(16, 26, cr[5])           # knot highlight
    c.px(16, 29, sw[3])           # frayed cord tail tip

    c.save("jp-j17-attic-crawl-ht")


# ---------------------------------------------------------------------------
# 8. jp-j17-cursed-tv-static (3x2 = 48x32, Class B)
# Vintage boxy 1980s Japanese CRT television glowing eerie cyan-white static
# snow atop a dark wooden cabinet beside a VCR.
# ---------------------------------------------------------------------------
def gen_cursed_tv_static() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    ap = P["asphalt"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    te = P["teal"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow beneath wide AV cabinet (x=4..45, y=30)
    c.hline(4, 45, 30, kr[0])
    c.hline(3, 44, 29, pv[0])

    # 1) Dark Wooden Showa Low AV Cabinet (テレビ台, x=3..44, y=17..29)
    # 4px deep 3/4 cabinet tabletop (y=17..20) + 1px front lip (y=21) + lower doors & plinth (y=22..29)
    c.rect(3, 17, 44, 20, dw[3])
    c.box(3, 17, 44, 21, dw[0])
    c.hline(4, 43, 18, wd[3])
    # Eerie cyan-blue CRT screen bounce light cast forward onto the dark wood tabletop (x=7..22, y=19..21)!
    c.hline(7, 21, 20, gl[3])
    c.hline(9, 19, 20, gl[4])
    c.hline(4, 43, 21, ch[4])
    c.hline(7, 21, 21, gl[5])     # cyan reflection along front bevel lip of cabinet!

    # Lower cabinet body with smoked-glass doors & VHS tape spines inside (y=22..29)
    c.rect(4, 22, 43, 28, dw[2])
    c.vline(3, 21, 29, dw[0])
    c.vline(44, 21, 29, dw[0])
    c.hline(3, 44, 29, dw[0])
    # Left smoked-glass bay (`x=6..23, y=23..27`) & Right cabinet bay (`x=25..41, y=23..27`)
    c.rect(6, 23, 23, 27, kr[0])
    c.rect(7, 24, 22, 26, gl[0])
    # Vertical VHS cassette spines lined up inside left shelf
    for vx, vcol in ((8, cw[3]), (10, rd[3]), (12, st[4]), (14, cw[4]), (17, yl[3]), (19, st[3])):
        c.vline(vx, 24, 26, vcol)
    c.px(22, 25, st[4])           # cabinet door pull
    c.rect(25, 23, 41, 27, dw[1])
    c.box(25, 23, 41, 27, dw[0])
    c.px(27, 25, st[4])

    # 2) Boxy 1980s Japanese Showa CRT Television (Left-Center atop Cabinet, x=5..27, y=2..19)
    # Class A/B 5px Deep 3/4 Boxy CRT Housing Top (y=2..6) + 1px Bezel Top Lip (y=7) + Front Face (y=8..19)
    c.rect(5, 2, 27, 6, kr[2])
    c.box(5, 2, 27, 7, kr[0])
    # Woodgrain-veneer Showa CRT side/top casing trim + dark rear cooling vents on 3/4 top!
    c.hline(6, 26, 3, ap[3])
    c.hline(6, 26, 5, kr[3])
    for vx in range(8, 25, 2):
        c.px(vx, 3, kr[0])
        c.px(vx, 4, kr[1])
    # Crisp 1px front CRT top bezel lip (y=7) catching faint cyan upward glow
    c.hline(5, 27, 7, ap[4])
    c.hline(8, 20, 7, tl[4])

    # Front CRT TV Chassis (x=5..27, y=8..19)
    c.rect(5, 8, 27, 19, kr[1])
    c.box(5, 8, 27, 19, kr[0])
    # Dark mahogany/faux-wood Showa side cheek panels (`x=6` and `x=26`)
    c.vline(6, 8, 18, dw[3])
    c.vline(26, 8, 18, dw[2])

    # Curved 4:3 CRT Glass Screen Glowing Eerie Cyan-White Static Snow! (x=7..21, y=9..17)
    c.rect(7, 9, 21, 17, kr[0])   # deep recessed bezel shadow
    # Deterministic high-contrast cyan-white static snow + eerie ghostly dark ring silhouette (Ringu homage!)
    cx_scr, cy_scr = 14.0, 13.0
    for y in range(9, 18):
        for x in range(8, 21):
            # Rounded CRT tube corners
            if (x in (8, 20)) and (y in (9, 17)):
                c.px(x, y, gl[1])
                continue
            dist = math.sqrt((x - cx_scr) ** 2 + ((y - cy_scr) * 1.15) ** 2)
            # Subtle ominous cursed dark-ring halo inside the static snow (r ~ 2.7..3.6)!
            in_cursed_ring = 2.4 <= dist <= 3.4
            snow_hash = (x * 17 + y * 31 + (x * y)) % 7
            if in_cursed_ring:
                # Bright eerie white-cyan rim right next to dark static ring!
                col = gl[1] if snow_hash < 5 else tl[2]
            elif abs(dist - 3.7) < 0.55:
                col = wh[6] if snow_hash % 2 == 0 else gl[6]
            else:
                if snow_hash in (0, 1):
                    col = wh[6]
                elif snow_hash in (2, 3):
                    col = gl[6]
                elif snow_hash == 4:
                    col = cw[4]
                elif snow_hash == 5:
                    col = gl[4]
                else:
                    col = tl[2]   # scanline static pepper
            c.px(x, y, col)

    # Right Control Strip on Showa CRT: VHF/UHF Rotary Channel Knobs, Speaker Grille & Red Power LED (x=22..25, y=9..18)
    c.rect(22, 9, 25, 18, ap[1])
    # VHF rotary dial (y=10..11) & UHF rotary dial (y=13..14)
    c.rect(23, 10, 24, 11, st[4])
    c.px(23, 10, st[6])
    c.rect(23, 13, 24, 14, st[3])
    c.px(24, 13, st[5])
    # Speaker slits & glowing red power indicator
    c.hline(23, 24, 16, kr[0])
    c.px(23, 17, rd[4])
    c.px(25, 17, st[2])

    # Tiny rabbit-ear antenna base & angled telescoping rod on rear-right of CRT top (x=21..25, y=0..3)
    c.rect(21, 2, 23, 3, kr[1])
    c.line(21, 2, 17, 0, st[4])
    c.line(23, 2, 27, 0, st[5])

    # 3) Front-Loading 1980s VHS VCR Deck Beside the TV on the Right! (x=29..42, y=12..19)
    # 4px deep 3/4 metallic charcoal top cover (y=12..15) + 1px front bevel (y=16) + front panel (y=17..19)
    c.rect(29, 12, 42, 15, ap[2])
    c.box(29, 12, 42, 16, kr[0])
    c.hline(30, 41, 13, st[2])
    c.hline(31, 35, 14, ap[1])    # top vent louver on VCR
    c.hline(29, 42, 16, st[4])    # crisp front brushed-metal top edge
    c.rect(29, 17, 42, 19, kr[1])
    c.hline(29, 42, 19, kr[0])
    # Half-ejected unmarked cursed black VHS cassette sticking 2px forward out of loading slot (x=31..36, y=16..18)!
    c.rect(31, 17, 36, 18, kr[0])
    c.hline(31, 36, 17, ap[3])
    c.px(33, 17, rd[3])           # tiny ominous red spine mark on cursed VHS tape!
    # Glowing teal VFD clock display & red REC dot on right of VCR (`x=38..41, y=17..18`)
    c.px(38, 17, te[4])
    c.px(39, 17, te[5])
    c.px(41, 17, rd[4])

    # Coiled black coaxial AV cable linking VCR to CRT across cabinet top (`x=27..29, y=18..19`)
    c.px(28, 18, kr[0])
    c.px(28, 19, ap[1])

    c.save("jp-j17-cursed-tv-static")


# ---------------------------------------------------------------------------
# 9. jp-j17-rotary-phone-bk (2x2 = 32x32, Class B)
# Classic heavy black Showa Bakelite rotary telephone sitting on a lace doily
# with receiver lying ominously off-hook.
# ---------------------------------------------------------------------------
def gen_rotary_phone_bk() -> None:
    c = PixelCanvas(32, 32)
    kr = P["kuro"]
    ik = P["ink"]
    ap = P["asphalt"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pv = P["pavement"]
    rd = P["red"]

    # 1) Crisp 3/4 Foreshortened Scalloped White Lace Doily Mat Underneath (x=2..29, y=8..28)
    cx_d, cy_d = 15.0, 18.2
    rx_d, ry_d = 13.2, 9.2
    # Subtle contact shadow under scalloped lace edge
    for y in range(8, 30):
        for x in range(2, 30):
            nx = (x - cx_d) / rx_d
            ny = (y - (cy_d + 0.8)) / ry_d
            r = math.sqrt(nx * nx + ny * ny)
            angle = math.atan2(ny, nx)
            scallop = 0.06 * math.cos(angle * 16.0)
            if r <= 1.0 + scallop:
                c.px(x, y, pv[0])

    # Intricate scalloped white/coolwhite crochet lace doily with openwork eyelets!
    for y in range(8, 29):
        for x in range(2, 30):
            nx = (x - cx_d) / rx_d
            ny = (y - cy_d) / ry_d
            r = math.sqrt(nx * nx + ny * ny)
            angle = math.atan2(ny, nx)
            scallop = 0.06 * math.cos(angle * 16.0)
            limit = 1.0 + scallop
            if r <= limit:
                # Openwork lace eyelet holes along outer decorative ring!
                in_eyelet_ring = 0.74 <= r <= 0.87 and ((x + y) % 2 == 0) and ((x * 3 + y * 5) % 3 == 0)
                if in_eyelet_ring:
                    c.px(x, y, cw[1])
                elif r >= limit - 0.11:
                    c.px(x, y, wh[6] if (x + y) % 2 == 0 else cw[4])
                elif (x + y) % 3 == 0:
                    c.px(x, y, wh[5])
                else:
                    c.px(x, y, cw[4] if x < 18 else cw[3])

    # Contact shadow of heavy Bakelite telephone & off-hook receiver onto the white lace doily!
    c.ellipse_fill(13.5, 17.5, 7.6, 4.8, cw[0])
    c.rect(14, 23, 27, 26, cw[0])

    # 2) Heavy Black Showa Type-600 Bakelite Rotary Telephone Body (黒電話, x=6..20, y=5..19)
    # True 3/4 form:
    #   - Empty twin chrome plunger cradle hooks & rear carry-handle arch at top (y=5..8)
    #   - 4px deep 3/4 Bakelite upper housing deck (y=7..10)
    #   - Sloped front face with gleaming circular white/silver rotary finger-wheel dial (y=10..17)
    #   - Vertical dark Bakelite base skirt (y=17..19)
    c.rect(7, 8, 19, 18, kr[1])
    c.rect(6, 11, 20, 18, kr[1])
    c.hline(7, 19, 19, kr[0])
    c.vline(6, 11, 18, kr[0])
    c.vline(20, 11, 18, kr[0])

    # 3/4 Upper Bakelite Deck & Empty Cradle Well (receiver is OFF-HOOK!) (x=7..19, y=6..10)
    c.rect(8, 6, 18, 9, kr[2])
    c.hline(8, 18, 6, kr[0])
    # Glossy curved Bakelite cheek highlights (left & right shoulders)
    c.rect(7, 8, 9, 11, kr[4])
    c.px(8, 9, kr[5])             # crisp glossy Bakelite specular highlight!
    c.rect(17, 8, 19, 11, kr[3])
    # Twin popped-up chrome cradle switch-hook plungers (since handset is off-hook!) at x=10..11 and x=15..16, y=5..7
    c.rect(10, 5, 11, 7, st[5])
    c.px(10, 5, wh[6])
    c.rect(15, 5, 16, 7, st[4])
    c.px(15, 5, st[6])
    # Deep cradle trough between prongs
    c.hline(12, 14, 7, kr[0])

    # Sloped Front Bakelite Skirt & Glossy Front Bevel Edge (y=10..18)
    c.hline(7, 19, 10, kr[3])
    c.vline(7, 11, 17, kr[3])
    c.vline(19, 11, 17, kr[0])
    c.hline(7, 19, 18, kr[0])

    # Classic Circular Rotary Finger-Wheel Dial on Front Slope (cx=13.0, cy=14.0, rx=3.6, ry=3.3)
    c.ellipse_fill(13.0, 14.0, 3.8, 3.4, kr[0])
    c.ellipse_fill(13.0, 14.0, 3.1, 2.8, cw[4])
    # Ring of dark finger-stop holes around rotary wheel + white center number card with red center dot!
    for hx, hy in ((13, 12), (15, 12), (15, 14), (14, 16), (12, 16), (11, 15), (11, 13)):
        c.px(hx, hy, kr[1])
    # Central paper phone-number badge & metallic finger-stop clip at 4 o'clock
    c.rect(12, 13, 14, 15, wh[6])
    c.px(13, 14, rd[3])           # classic NTT red center emblem!
    c.px(15, 15, st[6])           # chrome finger-stop bar

    # 3) Coiled Black Telephone Cord Snaking from Left Base Around to the Off-Hook Receiver!
    cord_pts = [(6, 17), (5, 18), (4, 19), (5, 21), (6, 22), (8, 23), (10, 24), (12, 24), (14, 23)]
    for idx, (cx, cy) in enumerate(cord_pts):
        c.px(cx, cy, kr[3] if idx % 2 == 0 else kr[0])
        c.px(cx, cy + 1, kr[0])

    # 4) Heavy Dumbbell Bakelite Handset Receiver Lying Ominously Off-Hook in Foreground! (x=13..28, y=20..26)
    # Distinct dumbbell silhouette: plump left mouthpiece cup + slender sculpted grip handle + plump right earpiece cup!
    # Left mouthpiece cup (x=13..16, y=20..24)
    c.rect(13, 20, 16, 24, kr[1])
    c.box(13, 20, 16, 24, kr[0])
    c.hline(14, 15, 20, kr[4])
    c.rect(14, 21, 15, 23, ap[3])  # open Bakelite mic cavity
    c.px(14, 22, st[4])

    # Slender sculpted Bakelite grip bar bridging the two round cups (x=17..23, y=21..23)
    c.hline(17, 23, 21, kr[4])     # glossy 3/4 top ridge of handset handle
    c.hline(17, 23, 22, kr[1])
    c.hline(17, 23, 23, kr[0])

    # Right earpiece cup (x=24..28, y=20..25) tilted open toward viewer
    c.rect(24, 20, 28, 25, kr[1])
    c.box(24, 20, 28, 25, kr[0])
    c.hline(25, 27, 20, kr[4])
    c.rect(25, 21, 27, 24, ap[2])  # open receiver ear cavity
    c.px(26, 22, st[5])            # metallic receiver diaphragm glint

    c.save("jp-j17-rotary-phone-bk")


# ---------------------------------------------------------------------------
# 10. jp-j17-wet-footprint-dc (3x2 = 48x32, Class C)
# Walkable ground decal of an eerie trail of damp dark watery bare footprints
# crossing aged wooden floorboards.
# ---------------------------------------------------------------------------
def gen_wet_footprint_dc() -> None:
    c = PixelCanvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    ik = P["ink"]
    tl = P["tile"]
    gl = P["glass"]

    # 1) Low-Contrast Aged Japanese Hallway Wooden Floorboard Patch (x=2..45, y=3..28)
    # Soft beveled/stepped plank ends so it lays seamlessly as a walkable floor decal (`Class C`),
    # using low-contrast darkwood/wood neighbor tones so characters & props remain crisp!
    plank_rows = [
        (3, 8, 4, 43, 19),    # Plank 1 (top)
        (9, 14, 2, 45, 33),   # Plank 2
        (15, 20, 1, 46, 14),  # Plank 3
        (21, 26, 3, 44, 29),  # Plank 4 (bottom)
    ]

    for py0, py1, px0, px1, joint_x in plank_rows:
        for y in range(py0, py1 + 1):
            for x in range(px0, px1 + 1):
                if y == py0:
                    # Subtle low-contrast plank seam (dw[2], NOT harsh black!)
                    col = dw[2]
                elif x == px0 or x == px1:
                    col = dw[2]
                elif x == joint_x:
                    col = dw[2]
                else:
                    # Gentle horizontal woodgrain waves in low-contrast darkwood[3..4] & wood[2..3]
                    grain = (x // 4 + y * 3 + py0) % 7
                    if grain in (0, 1):
                        col = dw[4]
                    elif grain in (2, 3, 4):
                        col = dw[3]
                    elif grain == 5:
                        col = wd[2]
                    else:
                        col = wd[3]
                c.px(x, y, col)
    # Bottom outer bevel line of floorboard patch
    c.hline(4, 43, 27, dw[2])

    # 2) Eerie Trail of 5 Damp Dark Watery Bare Footprints Crossing Diagonally (SW -> NE)!
    # Alternating Left -> Right -> Left -> Right -> Left bare human footprints (ZERO people — only wet tracks!)
    def draw_wet_bare_foot(cx: float, cy: float, angle_deg: float, is_left_foot: bool) -> None:
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)

        # Transform local foot coords (u along foot length: heel=-3.2 -> ball=+2.2; v across width)
        def to_xy(u: float, v: float) -> tuple[int, int]:
            # Screen 3/4 foreshortening compresses vertical y slightly (~0.82)
            wx = cx + u * ca - v * sa
            wy = cy + (u * sa + v * ca) * 0.84
            return int(round(wx)), int(round(wy))

        # Damp outer soaked-wood halo (`dw[1]`), dark watery footprint core (`dw[0]` / `ik[0]`)
        # Outer arch bridge stays on the pinky-toe (lateral) side of each bare foot!
        arch_v = -0.45 if is_left_foot else 0.45

        for su in range(-30, 26):
            u = su / 10.0
            for sv in range(-20, 21):
                v = sv / 10.0
                # Distance to heel oval
                d_heel = ((u + 2.0) / 1.15) ** 2 + (v / 1.0) ** 2
                # Distance to narrow lateral arch bridge
                d_arch = ((u + 0.3) / 1.2) ** 2 + ((v - arch_v) / 0.65) ** 2
                # Distance to wider forefoot ball
                d_ball = ((u - 1.2) / 1.15) ** 2 + ((v - arch_v * 0.1) / 1.45) ** 2
                d = min(d_heel, d_arch, d_ball)

                px, py = to_xy(u, v)
                if c.get(px, py)[3] == 0:
                    continue
                if d <= 0.72:
                    c.px(px, py, ik[0] if (px + py) % 2 == 0 else dw[0])
                elif d <= 1.12:
                    if c.get(px, py) not in (ik[0], dw[0]):
                        c.px(px, py, dw[1])

        # Five Distinct Bare Wet Toe Prints curving across front of forefoot!
        if is_left_foot:
            toes = [(2.8, 1.0, True), (2.8, 0.3, False), (2.6, -0.35, False), (2.3, -0.95, False), (2.0, -1.4, False)]
        else:
            toes = [(2.8, -1.0, True), (2.8, -0.3, False), (2.6, 0.35, False), (2.3, 0.95, False), (2.0, 1.4, False)]

        for tu, tv, is_big_toe in toes:
            tx, ty = to_xy(tu, tv)
            if c.get(tx, ty)[3] == 255:
                c.px(tx, ty, ik[0])
                if is_big_toe and c.get(tx, ty + 1)[3] == 255 and c.get(tx, ty + 1) not in (ik[0], dw[0]):
                    c.px(tx, ty + 1, dw[1])

        # Subtle cool damp water sheen pixel (low-key tile[1] / glass[1], never bright LED!)
        gx, gy = to_xy(1.1, 0.0)
        if c.get(gx, gy)[3] == 255:
            c.px(gx, gy, tl[1])

    # Place 5 cleanly separated alternating bare wet footprints striding SW -> NE across the floorboards:
    footprints = [
        (7.5, 19.5, -18.0, True),     # Step 1: Left bare foot
        (15.5, 22.0, -16.0, False),   # Step 2: Right bare foot
        (22.5, 14.0, -18.0, True),    # Step 3: Left bare foot
        (31.0, 16.5, -15.0, False),   # Step 4: Right bare foot
        (38.5, 9.0, -17.0, True),     # Step 5: Left bare foot trailing off NE
    ]

    for fx, fy, fang, is_left in footprints:
        draw_wet_bare_foot(fx, fy, fang, is_left)

    # Tiny trailing water droplets & damp drips splashed between the bare footprints!
    for dx, dy, dcol in (
        (4, 22, dw[1]), (5, 23, dw[0]), (12, 21, dw[1]), (19, 18, dw[0]),
        (27, 15, dw[1]), (28, 16, dw[0]), (35, 12, dw[1]), (43, 7, dw[1]),
    ):
        if c.get(dx, dy)[3] == 255:
            c.px(dx, dy, dcol)

    c.save("jp-j17-wet-footprint-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-butsudan-altar", 3, 3, "A"),
    ("jp-j17-hinamatsuri-st", 4, 3, "A"),
    ("jp-j17-ichimatsu-case", 2, 3, "A"),
    ("jp-j17-haunted-fusuma", 4, 3, "A"),
    ("jp-j17-grandfather-clk", 2, 4, "A"),
    ("jp-j17-creaky-stair-hl", 3, 3, "A"),
    ("jp-j17-attic-crawl-ht", 3, 2, "A"),
    ("jp-j17-cursed-tv-static", 3, 2, "B"),
    ("jp-j17-rotary-phone-bk", 2, 2, "B"),
    ("jp-j17-wet-footprint-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J17 Japanese Horror & Occult - Batch j17_b04 Haunted Mansion, Butsudan, Dolls & Showa Props (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_butsudan_altar()
    gen_hinamatsuri_st()
    gen_ichimatsu_case()
    gen_haunted_fusuma()
    gen_grandfather_clk()
    gen_creaky_stair_hl()
    gen_attic_crawl_ht()
    gen_cursed_tv_static()
    gen_rotary_phone_bk()
    gen_wet_footprint_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
