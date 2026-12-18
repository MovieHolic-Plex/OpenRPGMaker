#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium generator for OpenRPGMaker Modern Objects 2,000
Batch c03_b07: 침실 조명·시계·무드등·가전 10종 (Bedroom Lamps, Clocks, Mood Lights & Tech)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
Alpha: strict binary 0 or 255 (av=0), pure black #000000 = 0px.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-lamp-desk-arm (1x2 = 16x32, Class C)
#    관절형 스윙암 책상 스탠드 — Articulated swing-arm architect desk lamp
# ---------------------------------------------------------------------------
def gen_lamp_desk_arm() -> Path:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    red = R["red"]
    shd = R["asphalt"][0]

    # Ground contact shadow (bottom-right)
    c.hline(6, 13, 30, shd)
    c.hline(7, 12, 31, shd)
    c.set(14, 29, shd)

    # Heavy weighted 3/4 elliptical base (x=4..13, y=24..29)
    # Front rim / thickness (y=28..29)
    c.hline(5, 12, 29, kuro[0])
    c.set(4, 28, kuro[0])
    c.set(13, 28, kuro[0])
    c.hline(5, 8, 28, kuro[2])
    c.hline(9, 12, 28, kuro[1])

    # 3/4 elliptical top plane of base (y=24..27)
    c.hline(6, 11, 24, kuro[1])
    c.set(5, 25, kuro[1])
    c.set(12, 25, kuro[0])
    c.set(4, 26, kuro[1])
    c.set(13, 26, kuro[0])
    c.set(4, 27, kuro[0])
    c.set(13, 27, kuro[0])

    c.hline(6, 11, 25, kuro[4])
    c.hline(5, 12, 26, kuro[3])
    c.hline(5, 12, 27, kuro[2])
    # Top-left metallic sheen + warm pool of light from lamp above + red power switch
    c.hline(6, 8, 25, kuro[5])
    c.set(5, 26, kuro[4])
    c.set(10, 26, org[2])
    c.set(11, 26, yel[3])
    c.set(10, 27, org[1])
    c.set(6, 27, red[3])  # tiny red rocker switch

    # Base pivot turret (x=7..8, y=22..25)
    c.rect(7, 23, 8, 25, kuro[1])
    c.set(7, 23, kuro[4])
    c.set(7, 24, kuro[3])
    c.set(8, 23, steel[4])

    # Lower dual swing-arm rising up-left: (7,22) -> (3,15)
    lower_main = [(7, 22), (6, 21), (6, 20), (5, 19), (5, 18), (4, 17), (4, 16), (3, 15)]
    for x, y in lower_main:
        c.set(x, y, kuro[3])
        c.set(x + 1, y, kuro[1])
    # Parallel tension spring & secondary strut on lower arm
    c.set(5, 21, steel[4])
    c.set(4, 19, steel[5])
    c.set(3, 17, steel[4])
    c.set(6, 22, kuro[2])

    # Articulated elbow joint (x=2..4, y=14..16)
    c.rect(2, 14, 4, 16, kuro[1])
    c.set(2, 14, kuro[4])
    c.set(3, 14, kuro[3])
    c.set(3, 15, yel[4])  # brass tension knob
    c.set(2, 16, kuro[0])

    # Upper dual swing-arm rising up-right: (3,13) -> (9,5)
    upper_main = [(3, 13), (4, 12), (5, 11), (5, 10), (6, 9), (7, 8), (7, 7), (8, 6), (9, 5)]
    for x, y in upper_main:
        c.set(x, y, kuro[4])
        c.set(x + 1, y, kuro[1])
    # Tension spring bar below upper arm
    c.set(5, 12, steel[4])
    c.set(6, 10, steel[5])
    c.set(8, 7, steel[4])

    # Wrist swivel joint & vented bulb cap (x=8..11, y=3..6)
    c.set(9, 4, steel[5])
    c.set(10, 4, kuro[2])
    c.hline(9, 11, 3, kuro[1])
    c.set(9, 3, kuro[4])
    c.set(10, 5, kuro[4])
    c.set(11, 4, kuro[3])
    c.set(11, 5, org[4])  # warm vent slot glow

    # Conical architect shade tilted down-right (x=8..14, y=5..13)
    # Upper sunlit cone slope & body
    c.set(12, 5, kuro[3])
    c.hline(9, 13, 6, kuro[3])
    c.set(9, 6, kuro[5])
    c.set(10, 6, kuro[4])
    c.set(13, 6, kuro[1])

    c.hline(8, 14, 7, kuro[2])
    c.set(8, 7, kuro[5])
    c.set(9, 7, kuro[4])
    c.set(14, 7, kuro[0])

    c.hline(8, 14, 8, kuro[2])
    c.set(8, 8, kuro[4])
    c.set(9, 8, kuro[3])
    c.set(14, 8, kuro[0])

    c.set(7, 9, kuro[3])
    c.set(8, 9, kuro[2])
    c.set(7, 10, kuro[1])

    # Open elliptical glowing mouth of shade (x=8..14, y=9..12)
    c.hline(9, 13, 9, org[4])
    c.set(14, 9, kuro[1])
    c.hline(8, 13, 10, yel[4])
    c.set(14, 10, kuro[1])
    c.hline(8, 12, 11, yel[4])
    c.set(13, 11, org[3])
    c.set(8, 12, kuro[1])
    c.hline(9, 11, 12, org[4])
    c.set(12, 12, kuro[1])
    c.hline(9, 11, 13, kuro[1])

    # Hot glowing incandescent bulb core inside reflector
    c.set(10, 9, yel[5])
    c.set(11, 9, yel[5])
    c.set(10, 10, wht[6])
    c.set(11, 10, wht[6])
    c.set(12, 10, yel[5])
    c.set(10, 11, yel[5])
    c.set(11, 11, yel[5])

    return c.save("mo2k-c03-lamp-desk-arm")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-lamp-sunset-proj (1x2 = 16x32, Class C)
#    선셋 무드 프로젝터 램프 — Sunset glow projector lamp with golden-orange lens
# ---------------------------------------------------------------------------
def gen_lamp_sunset_proj() -> Path:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(5, 13, 30, shd)
    c.hline(6, 12, 31, shd)
    c.set(13, 29, shd)

    # Heavy anodized circular disk base (x=3..12, y=25..29)
    c.hline(5, 10, 25, kuro[1])
    c.hline(4, 11, 26, kuro[3])
    c.hline(3, 12, 27, kuro[2])
    c.hline(3, 12, 28, kuro[1])
    c.hline(5, 10, 29, kuro[0])
    c.set(4, 29, kuro[0])
    c.set(11, 29, kuro[0])
    c.set(3, 27, kuro[1])
    c.set(12, 27, kuro[0])
    c.set(3, 28, kuro[0])
    c.set(12, 28, kuro[0])

    # Base top-left highlight & warm sunset amber reflection
    c.hline(5, 7, 26, kuro[5])
    c.set(4, 27, kuro[4])
    c.set(9, 26, red[2])
    c.set(10, 26, org[3])
    c.set(9, 27, org[2])
    c.set(10, 27, yel[3])

    # Slim vertical telescopic stem (x=7..8, y=12..26)
    for y in range(13, 27):
        c.set(7, y, kuro[4])
        c.set(8, y, kuro[1])
    c.set(7, 26, kuro[2])
    c.set(8, 26, kuro[0])
    # Tiny cord detail near base
    c.set(6, 24, kuro[1])
    c.set(6, 25, kuro[2])

    # Brushed brass telescopic height-lock collar (y=19..20)
    c.set(7, 19, yel[4])
    c.set(8, 19, yel[2])
    c.set(7, 20, yel[3])
    c.set(8, 20, yel[1])

    # Chrome gimbal ball-joint neck (y=11..12)
    c.set(7, 11, steel[5])
    c.set(8, 11, steel[3])
    c.set(7, 12, steel[4])
    c.set(8, 12, kuro[1])

    # Thick cylindrical heatsink puck housing (back-left 3/4 depth, x=3..11, y=2..10)
    c.hline(5, 9, 2, kuro[1])
    c.set(6, 2, kuro[4])
    c.set(8, 2, kuro[4])  # cooling fin glints
    c.vline(3, 4, 8, kuro[1])
    c.set(3, 5, kuro[3])
    c.set(3, 7, kuro[3])
    c.set(4, 3, kuro[4])
    c.set(4, 4, kuro[2])
    c.set(4, 5, kuro[4])
    c.set(4, 6, kuro[2])
    c.set(4, 7, kuro[4])
    c.set(4, 8, kuro[1])
    c.set(4, 9, kuro[0])

    # Large convex glowing sunset crystal optical lens (front-right face, x=5..12, y=3..10)
    # Outer dark optical bezel
    c.hline(6, 11, 3, kuro[1])
    c.hline(6, 11, 10, kuro[0])
    c.vline(5, 4, 9, kuro[1])
    c.vline(12, 4, 9, kuro[0])
    c.set(5, 3, kuro[2])
    c.set(12, 5, red[1])
    c.set(12, 8, red[1])

    # Sunset radial gradient inside convex glass dome (x=6..11, y=4..9 = 6x6 dome + rounded rim)
    # Outer crimson-violet sunset rim
    c.hline(7, 10, 3, red[2])
    c.hline(7, 10, 10, red[1])
    c.vline(5, 5, 8, red[2])
    c.vline(12, 5, 8, red[2])

    # Mid fiery crimson -> tangerine sunset ring (x=6..11, y=4..9)
    c.rect(6, 4, 11, 9, red[3])
    c.set(6, 4, red[2])
    c.set(11, 4, red[2])
    c.set(6, 9, red[2])
    c.set(11, 9, red[2])

    # Tangerine-orange ring
    c.hline(7, 10, 4, org[3])
    c.hline(7, 10, 9, org[2])
    c.vline(6, 5, 8, org[3])
    c.vline(11, 5, 8, org[3])

    # Radiant amber-gold inner disc (x=7..10, y=5..8)
    c.rect(7, 5, 10, 8, org[4])
    c.set(8, 5, yel[4])
    c.set(9, 5, yel[4])
    c.set(7, 6, yel[4])
    c.set(10, 6, yel[4])
    c.set(7, 7, yel[4])
    c.set(10, 7, yel[3])
    c.set(8, 8, yel[3])
    c.set(9, 8, yel[3])

    # Blazing solar core & top-left convex glass specular highlight
    c.rect(8, 6, 9, 7, yel[5])
    c.set(7, 5, wht[6])  # crisp convex lens glint
    c.set(8, 6, wht[6])

    return c.save("mo2k-c03-lamp-sunset-proj")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-lamp-bedside-pleat (1x1 = 16x16, Class C)
#    플리츠 침실 단스탠드 — Ceramic base table lamp with pleated cream shade
# ---------------------------------------------------------------------------
def gen_lamp_bedside_pleat() -> Path:
    c = Canvas(16, 16)
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    org = R["orange"]
    wood = R["wood"]
    wht = R["white"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(6, 12, 14, shd)
    c.hline(6, 11, 15, shd)

    # Wooden ring plinth under ceramic jar (y=14, x=5..10)
    c.set(5, 14, wood[1])
    c.hline(6, 8, 14, wood[4])
    c.hline(9, 10, 14, wood[2])

    # Cozy plump glazed ceramic base (x=4..11, y=10..13)
    c.hline(5, 10, 10, kin[3])
    c.hline(4, 11, 11, kin[3])
    c.hline(4, 11, 12, kin[2])
    c.hline(5, 10, 13, kin[1])
    # Ceramic contours & warm glaze highlights
    c.set(4, 11, kin[1])
    c.set(4, 12, kin[0])
    c.set(11, 11, kin[0])
    c.set(11, 12, kin[0])
    c.set(5, 13, kin[0])
    c.set(10, 13, kin[0])
    # Sunlit + lamp-lit glaze highlights on ceramic belly
    c.set(6, 10, org[5])
    c.set(7, 10, yel[5])
    c.set(8, 10, org[5])
    c.set(5, 11, kin[5])
    c.set(6, 11, wht[6])  # ceramic specular dot
    c.set(7, 11, kin[4])
    c.set(5, 12, kin[4])
    c.set(6, 12, kin[4])

    # Brass neck collar (y=9, x=7..8)
    c.set(7, 9, yel[4])
    c.set(8, 9, yel[2])

    # Pleated umbrella lampshade (y=1..8, x=2..13)
    # Brass finial knob & 3/4 elliptical warm-lit top collar (y=1..2, x=5..10)
    c.set(7, 1, yel[4])
    c.set(8, 1, yel[2])
    c.set(5, 2, crm[2])
    c.set(6, 2, crm[5])
    c.set(7, 2, yel[5])
    c.set(8, 2, org[5])
    c.set(9, 2, crm[4])
    c.set(10, 2, crm[1])

    # Row y=3 (x=4..11): upper pleat crown with crisp alternating ridges & valleys
    row3 = [crm[1], crm[6], crm[3], crm[6], yel[5], crm[4], crm[2], crm[0]]
    for i, col in enumerate(row3):
        c.set(4 + i, 3, col)

    # Row y=4 (x=3..12): widening radial pleats
    row4 = [crm[1], crm[6], crm[3], crm[6], yel[5], org[5], crm[3], crm[4], crm[1], crm[0]]
    for i, col in enumerate(row4):
        c.set(3 + i, 4, col)

    # Row y=5 (x=3..12)
    row5 = [crm[1], crm[6], crm[3], crm[6], yel[5], org[5], crm[2], crm[4], crm[1], crm[0]]
    for i, col in enumerate(row5):
        c.set(3 + i, 5, col)

    # Row y=6 (x=2..13): flared pleated skirt
    row6 = [crm[1], crm[6], crm[3], crm[6], crm[3], yel[5], org[5], crm[2], crm[4], crm[1], crm[3], crm[0]]
    for i, col in enumerate(row6):
        c.set(2 + i, 6, col)

    # Row y=7 (x=2..13): full width pleated skirt with warm inner amber glow
    row7 = [crm[0], crm[5], crm[2], crm[6], crm[3], yel[5], org[5], crm[2], crm[4], crm[1], crm[2], crm[0]]
    for i, col in enumerate(row7):
        c.set(2 + i, 7, col)

    # Row y=8 (x=2..13): scalloped pleated bottom hem
    row8 = [crm[0], crm[5], crm[1], crm[5], crm[2], yel[5], org[4], crm[1], crm[3], crm[0], crm[2], crm[0]]
    for i, col in enumerate(row8):
        c.set(2 + i, 8, col)

    return c.save("mo2k-c03-lamp-bedside-pleat")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-lamp-neon-sign (2x1 = 32x16, Class B)
#    벽걸이 네온 무드 사인 — Slim acrylic wall neon sign (pink moon & cyan star)
# ---------------------------------------------------------------------------
def gen_lamp_neon_sign() -> Path:
    c = Canvas(32, 16)
    pnk = R["pink"]
    tel = R["teal"]
    gls = R["glass"]
    nav = R["navy"]
    ink = R["ink"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    til = R["tile"]

    # Class B slim contour-cut clear/smoked acrylic backboard (x=2..29, y=1..14)
    # 1px bottom-right wall drop shadow
    c.hline(5, 29, 14, nav[0])
    c.vline(29, 4, 14, nav[0])
    c.set(28, 14, nav[0])

    # Rounded contour-cut acrylic plate fill (twilight tinted translucent look)
    for y in range(2, 14):
        x0 = 3 if y not in (2, 13) else 5
        x1 = 28 if y not in (2, 13) else 26
        for x in range(x0, x1 + 1):
            c.set(x, y, ink[1] if x < 17 else nav[1])

    # Slim 1px frosted acrylic top & left edge glint (strictly Class B 1px slim sheet!)
    c.hline(5, 16, 1, til[4])
    c.hline(17, 26, 1, gls[4])
    c.set(4, 2, gls[5])
    c.set(27, 2, til[3])
    c.vline(2, 3, 12, til[4])
    c.set(2, 3, gls[5])
    c.set(3, 13, til[2])
    c.hline(5, 26, 13, nav[2])
    c.vline(28, 3, 12, nav[2])

    # 4 tiny silver wall-mount standoff pins + delicate power wire tail
    for sx, sy in [(4, 3), (26, 3), (4, 12), (26, 12)]:
        c.set(sx, sy, stl[5])
    c.set(25, 14, stl[2])
    c.set(26, 15, stl[1])

    # --- Left Icon: Glowing Pink Crescent Moon (x=6..16, y=2..13) ---
    # Soft pink bloom aura on acrylic plate
    pink_aura = [
        (9, 2), (10, 2), (11, 2), (12, 2), (13, 2),
        (7, 3), (8, 3), (14, 3), (15, 3),
        (6, 4), (12, 4), (13, 4), (15, 4),
        (5, 5), (11, 5), (12, 5),
        (5, 6), (10, 6), (11, 6),
        (5, 7), (10, 7), (11, 7),
        (5, 8), (10, 8), (11, 8),
        (5, 9), (11, 9), (12, 9),
        (6, 10), (12, 10), (13, 10), (15, 10),
        (7, 11), (8, 11), (14, 11), (15, 11),
        (9, 12), (10, 12), (11, 12), (12, 12), (13, 12),
    ]
    for x, y in pink_aura:
        c.set(x, y, pnk[1])

    # Mid-pink neon tube body
    pink_tube = [
        (10, 3), (11, 3), (12, 3), (13, 3),
        (8, 4), (9, 4), (10, 4), (11, 4), (14, 4),
        (7, 5), (8, 5), (9, 5), (10, 5),
        (6, 6), (7, 6), (8, 6), (9, 6),
        (6, 7), (7, 7), (8, 7), (9, 7),
        (6, 8), (7, 8), (8, 8), (9, 8),
        (7, 9), (8, 9), (9, 9), (10, 9),
        (8, 10), (9, 10), (10, 10), (11, 10), (14, 10),
        (10, 11), (11, 11), (12, 11), (13, 11),
    ]
    for x, y in pink_tube:
        c.set(x, y, pnk[3])

    # Inner bright pink-white neon core along crescent spine
    pink_core = [
        (11, 3), (12, 3), (13, 3),
        (9, 4), (10, 4),
        (8, 5), (9, 5),
        (7, 6), (8, 6),
        (7, 7), (8, 7),
        (7, 8), (8, 8),
        (8, 9), (9, 9),
        (9, 10), (10, 10),
        (11, 11), (12, 11), (13, 11),
    ]
    for x, y in pink_core:
        c.set(x, y, pnk[5])
    for x, y in [(12, 3), (9, 4), (8, 5), (7, 6), (7, 7), (7, 8), (8, 9), (9, 10), (12, 11)]:
        c.set(x, y, wht[6])

    # Tiny warm golden twinkle dot between moon & star (x=16..18, y=3..5)
    c.set(17, 3, org[3])
    c.set(16, 4, org[3])
    c.set(18, 4, org[3])
    c.set(17, 5, org[3])
    c.set(17, 4, yel[5])

    # --- Right Icon: Glowing Cyan 4-Point Sparkle Star (center x=22, y=8) ---
    # Cyan bloom aura
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            ax, ay = 22 + dx, 8 + dy
            if 16 <= ax <= 27 and 2 <= ay <= 12:
                dist = abs(dx) + abs(dy)
                if (abs(dx) <= 1 and abs(dy) <= 5) or (abs(dy) <= 1 and abs(dx) <= 5) or dist <= 4:
                    if c.px[ax, ay] in (ink[1], nav[1], nav[2]):
                        c.set(ax, ay, tel[1] if dist > 3 else gls[3])

    # Cyan neon tube body (4-point sparkle star)
    cyan_tube = [
        (22, 3), (22, 4), (21, 5), (22, 5), (23, 5),
        (20, 6), (21, 6), (22, 6), (23, 6), (24, 6),
        (18, 7), (19, 7), (20, 7), (21, 7), (22, 7), (23, 7), (24, 7), (25, 7), (26, 7),
        (17, 8), (18, 8), (19, 8), (20, 8), (21, 8), (22, 8), (23, 8), (24, 8), (25, 8), (26, 8), (27, 8),
        (18, 9), (19, 9), (20, 9), (21, 9), (22, 9), (23, 9), (24, 9), (25, 9), (26, 9),
        (20, 10), (21, 10), (22, 10), (23, 10), (24, 10),
        (21, 11), (22, 11), (23, 11), (22, 12),
    ]
    for x, y in cyan_tube:
        c.set(x, y, tel[4])

    # Bright icy-cyan & white core of star
    for y in range(4, 12):
        c.set(22, y, gls[6])
    for x in range(18, 27):
        c.set(x, 8, gls[6])
    for x, y in [(21, 7), (23, 7), (21, 9), (23, 9)]:
        c.set(x, y, tel[5])
    for x, y in [(22, 6), (22, 7), (22, 8), (22, 9), (22, 10), (20, 8), (21, 8), (23, 8), (24, 8)]:
        c.set(x, y, wht[6])

    return c.save("mo2k-c03-lamp-neon-sign")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-clock-digital-led (1x1 = 16x16, Class A)
#    LED 우드 디지털 탁상시계 — Minimalist walnut block LED digital alarm clock
# ---------------------------------------------------------------------------
def gen_clock_digital_led() -> Path:
    c = Canvas(16, 16)
    wood = R["wood"]
    dw = R["darkwood"]
    ced = R["cedar"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(3, 15, 14, shd)
    c.hline(4, 14, 15, shd)

    # Outer walnut block silhouette (x=1..14, y=2..13) — Form-Class A rectangular block!
    c.hline(2, 13, 2, dw[1])
    c.hline(2, 13, 13, dw[0])
    c.vline(1, 3, 13, dw[1])
    c.vline(14, 3, 13, dw[0])
    # Rubber feet
    c.set(2, 14, dw[0])
    c.set(13, 14, dw[0])

    # Form-Class A Deep 3/4 Top Plane (4px tall: y=3..6, x=2..13)
    c.rect(2, 3, 13, 6, wood[4])
    # Warm walnut wood grain streaks on top plane
    c.hline(2, 8, 3, wood[5])
    c.hline(9, 13, 3, wood[4])
    c.hline(4, 10, 4, wood[5])
    c.set(2, 4, wood[5])
    c.set(11, 4, wood[3])
    c.hline(2, 6, 5, wood[5])
    c.hline(7, 12, 5, wood[3])
    c.hline(2, 9, 6, wood[4])
    c.hline(10, 13, 6, wood[3])
    # Subtle snooze touch mark on center of top plane
    c.set(7, 4, ced[5])
    c.set(8, 4, ced[4])

    # 1px Crisp Front Top Bevel Edge (y=7, x=2..13)
    c.hline(2, 9, 7, ced[5])
    c.hline(10, 13, 7, wood[6])

    # Vertical Front Walnut Veneer Face (y=8..12, x=2..13)
    c.rect(2, 8, 13, 12, dw[2])
    c.hline(2, 13, 8, dw[1])  # 1px top overhang shadow under bevel

    led_hi = crm[6]   # #faf3dc crisp warm white
    led_mid = yel[5]  # #f8eca0 warm yellow-white
    glow = wood[3]    # subtle warm veneer glow next to segments

    # Crisp glowing warm-white LED digits "1:30" (x=3..13, y=8..12) with hollow '0' & clean '3'!
    # '1' at x=3, y=8..12
    c.set(3, 8, led_hi)
    c.set(3, 9, led_mid)
    c.set(3, 10, led_hi)
    c.set(3, 11, led_mid)
    c.set(3, 12, led_hi)
    c.set(2, 9, glow)
    c.set(2, 11, glow)

    # ':' colon at x=5, y=9 and y=11
    c.set(5, 9, org[5])
    c.set(5, 11, org[5])

    # '3' at x=7..9, y=8..12 (3x5 full 7-segment '3')
    c.hline(7, 9, 8, led_hi)
    c.set(9, 9, led_mid)
    c.hline(7, 9, 10, led_hi)
    c.set(9, 11, led_mid)
    c.hline(7, 9, 12, led_hi)

    # '0' at x=11..13, y=8..12 (3x5 hollow 7-segment '0', hollow center x=12, y=9..11!)
    c.hline(11, 13, 8, led_hi)
    c.set(11, 9, led_mid)
    c.set(13, 9, led_mid)
    c.set(11, 10, led_hi)
    c.set(12, 10, dw[2])  # hollow center!
    c.set(13, 10, led_hi)
    c.set(11, 11, led_mid)
    c.set(13, 11, led_mid)
    c.hline(11, 13, 12, led_hi)

    return c.save("mo2k-c03-clock-digital-led")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-clock-flip-retro (1x1 = 16x16, Class A)
#    레트로 플립 탁상시계 — Mid-century black-and-white mechanical flip clock
# ---------------------------------------------------------------------------
def gen_clock_flip_retro() -> Path:
    c = Canvas(16, 16)
    wht = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(3, 14, 14, shd)
    c.hline(4, 13, 15, shd)

    # Pedestal feet / base bar (y=13..14, x=3..11)
    c.hline(3, 11, 13, cw[1])
    c.set(3, 14, kuro[1])
    c.set(11, 14, kuro[1])

    # Mid-century off-white rounded casing (x=1..13, y=2..13) — Form-Class A
    c.hline(2, 12, 2, cw[0])
    c.hline(2, 12, 13, cw[0])
    c.vline(1, 3, 12, cw[0])
    c.vline(13, 3, 12, cw[0])

    # Form-Class A Deep 3/4 Top Plane (4px tall: y=3..5 + y=2 contour -> y=2..5, interior y=3..5 + bevel y=6)
    # Let's make interior top plane 4px tall (y=2..5, top contour at y=1!)
    c.hline(2, 12, 1, cw[0])
    c.vline(1, 2, 12, cw[0])
    c.vline(13, 2, 12, cw[0])
    c.rect(2, 2, 12, 5, wht[5])
    c.hline(2, 8, 2, wht[6])
    c.hline(2, 6, 3, wht[6])
    c.hline(9, 12, 4, wht[4])
    c.hline(8, 12, 5, wht[4])
    # Top-left retro red alarm button
    c.set(3, 3, red[4])
    c.set(4, 3, red[3])

    # 1px Crisp Front Upper Bevel Edge (y=6, x=2..12)
    c.hline(2, 10, 6, wht[6])
    c.hline(11, 12, 6, wht[5])

    # Side silver mechanical flip tuning knob (x=14, y=8..10)
    c.set(14, 8, stl[5])
    c.set(14, 9, stl[3])
    c.set(14, 10, stl[1])

    # Recessed dual black flip-card drums (y=7..12, x=2..12)
    # Left Hour Card: x=2..6, y=7..12 (5x6 black card)
    c.rect(2, 7, 6, 12, kuro[0])
    c.hline(2, 6, 7, kuro[1])
    # Center divider strut (x=7, y=7..12)
    c.vline(7, 7, 12, cw[2])
    c.set(7, 9, stl[4])
    # Right Minute Card: x=8..12, y=7..12 (5x6 black card)
    c.rect(8, 7, 12, 12, kuro[0])
    c.hline(8, 12, 7, kuro[1])

    # Bold white numerals on black flip cards: "11" | "25" (or "11" | "05" / crisp centered "09"?)
    # On 5px card (x=2..6): "11" at x=3 and x=5 (1px black margin on left x=2, middle x=4, right x=6!)
    for y in (8, 9, 10, 11):
        c.set(3, y, wht[6])
        c.set(5, y, wht[6])

    # On Right 5px card (x=8..12): bold centered "30" or single crisp "5"? Wait: what if right card shows "15"
    # (x=8 black margin? No: x=9='1', x=10 gap, x=11..12='5' touches x=12, while x=13 is white frame? If '5' touches white frame x=13, white-on-white merges!)
    # Instead, keep x=8 and x=12 as strict 1px black margins! Inside x=9..11 (3px wide x 4px tall y=8..11):
    # What if Left card (x=3..5) has bold centered '0' or '8' and Right card (x=9..11) has bold centered '5' or '2' (like "08" single-digit-per-tile retro flip clock, OR "11" | "11"?)
    # Wait: "11" on Left (x=3, x=5) and "11" on Right (x=9, x=11) = 11:11 (iconic lucky bedroom wish time "11:11"!)
    # Let's check 11:11 vs "09" / "12": "11 | 11" has 1px pure dark card margin on ALL 4 sides of EVERY digit, AND wait — what if Left card is "10" or "12"? Can we show a 2-digit look without touching the white frame?
    # YES! Make the inner bezel dark charcoal (`kuro[2]` at x=2..12) and the casing walls at x=1 and x=13! Wait: x=1 and x=13 ARE the casing walls (`cw[0]` outer contour, or `wht[4]` casing wall? Right now x=1 and x=13 are `cw[0]` dark contour `#5c6480`, NOT white!).
    # Because x=1 and x=13 are `cw[0]` (`#5c6480` dark slate), even if a white pixel were at x=12 it wouldn't touch white — AND with "11" on left (`x=3, 5`) and bold "3" or "11"? Wait: "08" across two giant flip tiles (Left flap = `0` or `1`, Right flap = `2`? No, real Twemco flip clocks have 2 wide flaps: Hour flap `12` and Minute flap `30`, OR 2 single-digit tiles!). Let's check how `12` | `35` looks if casing spans `x=0..14`?
    # Let's test coordinates if casing spans `x=1..14` (`14px` wide, just like the digital clock!):
    # x=1: dark contour `cw[0]`
    # x=2..6 (`5px` Left black flap): `x=2` black margin, `x=3` white `'1'`, `x=4` black gap, `x=5..6`... if divider is at `x=7` (`kuro[2]` dark metal bridge!), then `'2'` at `x=5..6` has `x=4` black gap on left AND `x=7` dark metal bridge on right! Zero white-on-white!
    # x=8..13 (`6px` Right black flap) + `x=14` dark contour `cw[0]` (and `x=15` tiny silver knob):
    # Inside `x=8..13` (`6px`): `x=8` black margin, `x=9..10` white `'3'`, `x=11` black gap, `x=12..13`... wait `x=13` next to `x=14` dark contour `cw[0]`: let's leave `x=13` black margin by putting `'1'` at `x=9`? No, minutes `00..59` start with `0..5`: `'15'` = `x=9` (`'1'`), `x=10` black gap, `x=11..12` (`'5'`), `x=13` black margin!
    # Let's check THAT (`12` | `15` inside `x=1..14`):
    # Left flap (`x=2..6`): `x=2` black margin, `x=3` `'1'`, `x=4` black gap, `x=5..6` `'2'` -> **"12"**!
    # Center divider (`x=7`): `kuro[2]` dark metal strut (so `x=6` of `'2'` is cleanly bounded by dark `kuro[2]`!).
    # Right flap (`x=8..13`): `x=8` black margin, `x=9` `'1'`, `x=10` black gap, `x=11..12` `'5'`, `x=13` black margin -> **"15"**!
    # Every single digit in **"12 | 15"** is 100% bounded by dark pixels on all 4 sides! Let's build that!

    c = Canvas(16, 16)
    c.hline(3, 15, 14, shd)
    c.hline(4, 14, 15, shd)

    # Base feet
    c.hline(3, 12, 13, cw[1])
    c.set(3, 14, kuro[1])
    c.set(12, 14, kuro[1])

    # Casing x=1..14, y=1..13
    c.hline(2, 13, 1, cw[0])
    c.hline(2, 13, 13, cw[0])
    c.vline(1, 2, 12, cw[0])
    c.vline(14, 2, 12, cw[0])

    # 4px deep 3/4 top plane (y=2..5, x=2..13)
    c.rect(2, 2, 13, 5, wht[5])
    c.hline(2, 9, 2, wht[6])
    c.hline(2, 7, 3, wht[6])
    c.hline(9, 13, 4, wht[4])
    c.hline(8, 13, 5, wht[4])
    # Red snooze button on top-left
    c.set(3, 3, red[4])
    c.set(4, 3, red[3])

    # 1px crisp front top bevel edge (y=6, x=2..13)
    c.hline(2, 10, 6, wht[6])
    c.hline(11, 13, 6, wht[5])

    # Silver side flip wheel at x=15, y=8..10
    c.set(15, 8, stl[5])
    c.set(15, 9, stl[3])
    c.set(15, 10, stl[1])

    # Left black flip card (x=2..6, y=7..12) & Right black flip card (x=8..13, y=7..12)
    c.rect(2, 7, 6, 12, kuro[0])
    c.vline(7, 7, 12, kuro[2])
    c.rect(8, 7, 13, 12, kuro[0])

    # Horizontal mechanical split-flap axle line at y=9..10 across cards
    for x in range(2, 7):
        c.set(x, 9, kuro[1])
    for x in range(8, 14):
        c.set(x, 9, kuro[1])
    c.set(7, 9, stl[4])  # tiny silver center hinge pin

    # Left card digits "12" (y=8..12, 5px tall!)
    # '1' at x=3
    for y in range(8, 13):
        c.set(3, y, wht[6])
    # '2' at x=5..6
    c.hline(5, 6, 8, wht[6])
    c.set(6, 9, wht[6])
    c.hline(5, 6, 10, wht[6])
    c.set(5, 11, wht[6])
    c.hline(5, 6, 12, wht[6])

    # Right card digits "15" (y=8..12, 5px tall!)
    # '1' at x=9
    for y in range(8, 13):
        c.set(9, y, wht[6])
    # '5' at x=11..12
    c.hline(11, 12, 8, wht[6])
    c.set(11, 9, wht[6])
    c.hline(11, 12, 10, wht[6])
    c.set(12, 11, wht[6])
    c.hline(11, 12, 12, wht[6])

    # Subtle flip-seam shading across y=10 on the white digits so the mechanical split-card reads unmistakably!
    for x in (3, 5, 6, 9, 11, 12):
        c.set(x, 10, cw[3])

    return c.save("mo2k-c03-clock-flip-retro")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-fan-desk-mini (1x1 = 16x16, Class C)
#    탁상용 미니 서큘레이터 — Compact sage-green desktop air circulator fan
# ---------------------------------------------------------------------------
def gen_fan_desk_mini() -> Path:
    c = Canvas(16, 16)
    mid = R["midori"]
    crm = R["cream"]
    kuro = R["kuro"]
    grn = R["green"]
    wht = R["white"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(5, 13, 14, shd)
    c.hline(6, 12, 15, shd)

    # Rounded sage-green pedestal base disk (x=4..11, y=12..14)
    c.hline(5, 10, 12, mid[4])
    c.hline(4, 11, 13, mid[3])
    c.hline(5, 10, 14, mid[0])
    c.set(4, 13, mid[1])
    c.set(11, 13, mid[0])
    # Tiny cream speed knob & power LED on base front
    c.set(8, 13, crm[6])
    c.set(6, 13, grn[5])

    # U-shaped tilt yoke stand arms on left (x=2) and right (x=13)
    c.vline(2, 6, 11, mid[3])
    c.set(2, 6, mid[5])
    c.set(3, 11, mid[2])
    c.set(3, 12, mid[1])
    c.vline(13, 7, 11, mid[1])
    c.set(12, 12, mid[0])

    # Deep 3/4 cylindrical circulator drum shroud (x=3..12, y=1..11)
    # Visible 3/4 upper-left curved drum barrel thickness (x=3..10, y=1..5)
    c.hline(5, 10, 1, mid[0])
    c.hline(5, 9, 2, mid[6])
    c.set(10, 2, mid[4])
    c.set(11, 2, mid[1])
    c.set(4, 2, mid[1])
    c.set(3, 3, mid[0])
    c.set(4, 3, mid[6])
    c.set(5, 3, mid[5])
    c.vline(3, 4, 9, mid[0])
    c.set(4, 4, mid[5])
    c.set(4, 5, mid[5])

    # Front circular sage grille bezel (center x=8, y=7, radius ~4)
    c.hline(6, 10, 3, mid[5])
    c.hline(6, 10, 11, mid[0])
    c.set(5, 4, mid[5])
    c.set(11, 4, mid[2])
    c.set(5, 10, mid[1])
    c.set(11, 10, mid[0])
    c.vline(12, 5, 9, mid[0])
    c.vline(11, 5, 9, mid[3])
    c.vline(4, 6, 9, mid[4])
    c.set(11, 3, mid[1])

    # Clean deep dark airflow cavity (x=5..10, y=4..10)
    for y in range(4, 11):
        for x in range(5, 11):
            if (x - 8) ** 2 + (y - 7) ** 2 <= 10:
                c.set(x, y, kuro[1])

    # 3 crisp sculpted pale-sage/cream impeller blades around central hub (8, 7)
    # Top-left blade
    c.set(6, 5, crm[6])
    c.set(7, 5, crm[5])
    c.set(7, 6, mid[6])
    # Top-right blade
    c.set(10, 6, crm[5])
    c.set(9, 6, crm[6])
    c.set(9, 5, mid[5])
    # Lower blade
    c.set(7, 9, crm[5])
    c.set(8, 9, crm[6])
    c.set(8, 8, mid[6])

    # Subtle radial front grille crosshairs & bright central nose cone (8, 7)
    c.set(8, 4, mid[4])
    c.set(5, 7, mid[4])
    c.set(10, 7, mid[3])
    c.set(8, 10, mid[2])
    c.set(8, 7, wht[6])

    return c.save("mo2k-c03-fan-desk-mini")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-speaker-bluetooth (1x1 = 16x16, Class A)
#    레트로 블루투스 스피커 — Marshall-style cream & brass vintage speaker
# ---------------------------------------------------------------------------
def gen_speaker_bluetooth() -> Path:
    c = Canvas(16, 16)
    crm = R["cream"]
    yel = R["yellow"]
    stn = R["stone"]
    strw = R["straw"]
    kuro = R["kuro"]
    red = R["red"]
    wood = R["wood"]
    shd = R["asphalt"][0]

    # Ground contact shadow & rubber feet
    c.hline(3, 15, 14, shd)
    c.hline(4, 14, 15, shd)
    c.set(3, 14, kuro[1])
    c.set(12, 14, kuro[1])

    # Rounded cream leatherette cabinet (x=1..14, y=2..13) — Form-Class A
    c.hline(2, 13, 2, crm[0])
    c.hline(2, 13, 13, wood[1])
    c.vline(1, 3, 12, crm[0])
    c.vline(14, 3, 12, wood[1])

    # Form-Class A Deep 3/4 Top Plane (4px tall: y=3..6, x=2..13)
    c.rect(2, 3, 13, 6, crm[5])
    c.hline(2, 9, 3, crm[6])
    c.set(2, 4, crm[6])
    c.set(13, 5, crm[4])
    c.hline(9, 13, 6, crm[4])

    # Recessed brushed-brass top control panel (x=4..11, y=4..5)
    c.rect(4, 4, 11, 5, yel[2])
    c.hline(4, 11, 5, yel[3])
    # 3 gleaming gold rotary knobs + red LED toggle indicator
    c.set(5, 4, yel[5])
    c.set(7, 4, yel[5])
    c.set(9, 4, yel[5])
    c.set(11, 4, red[4])

    # 1px Crisp Cream Front Upper Bevel (y=7, x=2..13)
    c.hline(2, 10, 7, crm[6])
    c.hline(11, 13, 7, crm[5])

    # Front Cream Tolex Side Walls (x=2 and x=13, y=8..12) & Lower Lip (y=12..13)
    c.vline(2, 8, 12, crm[5])
    c.vline(13, 8, 12, crm[3])

    # Inner Brushed-Brass Piping Trim & Woven Salt-and-Pepper Speaker Grille (x=3..12, y=8..12)
    c.hline(3, 12, 8, yel[3])
    c.set(3, 8, yel[4])
    c.set(4, 8, yel[4])

    for y in range(9, 13):
        for x in range(3, 13):
            c.set(x, y, stn[2] if (x + y) % 2 == 0 else strw[1])
    # Subtle top-left speaker grille highlight weave
    c.set(4, 9, stn[4])
    c.set(6, 9, stn[3])

    # Iconic centered cursive gold script badge (x=6..9, y=10)
    c.set(6, 10, yel[5])
    c.set(7, 10, yel[4])
    c.set(8, 10, yel[5])
    c.set(9, 10, yel[4])
    c.hline(6, 9, 11, kuro[1])  # crisp badge shadow

    return c.save("mo2k-c03-speaker-bluetooth")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-projector-ceiling (1x1 = 16x16, Class C)
#    침실 미니 스마트 빔 — Cylindrical white smart projector tilted upward on gimbal
# ---------------------------------------------------------------------------
def gen_projector_ceiling() -> Path:
    c = Canvas(16, 16)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    kuro = R["kuro"]
    red = R["red"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(5, 13, 14, shd)
    c.hline(6, 12, 15, shd)

    # Flat round turntable gimbal base (x=4..11, y=12..14)
    c.hline(5, 10, 12, cw[4])
    c.hline(4, 11, 13, cw[3])
    c.hline(5, 10, 14, cw[0])
    c.set(4, 13, cw[1])
    c.set(11, 13, cw[0])
    c.set(5, 12, wht[6])

    # Tilted cylindrical white projector body (~45 deg upward-right, x=3..12, y=2..11)
    # Rear-left rounded cylinder base & upper-left sunlit wall
    body_rows = {
        2: (7, 10),
        3: (6, 12),
        4: (5, 12),
        5: (4, 12),
        6: (3, 12),
        7: (3, 11),
        8: (3, 10),
        9: (3, 9),
        10: (4, 8),
        11: (5, 7),
    }
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 2 or (y == 11) or (x == x1 and y >= 7):
                c.set(x, y, cw[0])
            elif x - x0 <= 2 and y <= 7:
                c.set(x, y, wht[6])
            elif y <= 6:
                c.set(x, y, wht[5])
            elif y <= 8:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[2])

    # Smooth sunlit top-left diagonal contour & acoustic speaker grille dots on cylinder
    c.set(6, 3, cw[0])
    c.set(5, 4, cw[0])
    c.set(4, 5, cw[0])
    c.set(6, 4, wht[6])
    c.set(5, 5, wht[6])
    c.set(4, 6, wht[6])
    c.set(5, 8, cw[1])
    c.set(6, 9, cw[1])
    c.set(7, 8, cw[1])

    # Angled elliptical optical front face pointing up-right (x=7..12, y=2..7)
    c.hline(8, 11, 2, cw[0])
    c.vline(12, 3, 6, cw[0])
    c.rect(8, 3, 11, 6, kuro[1])
    c.set(7, 4, kuro[2])
    c.set(7, 5, kuro[2])
    c.set(9, 7, kuro[1])
    c.set(10, 7, kuro[1])

    # Glowing coated sapphire-cyan optical projection lens (x=9..11, y=3..5)
    c.rect(9, 3, 11, 5, gls[4])
    c.set(9, 3, wht[6])    # pinpoint lens specular
    c.set(10, 3, gls[6])
    c.set(9, 4, gls[6])
    c.set(10, 4, gls[5])
    c.set(11, 5, gls[2])
    # Tiny red/IR autofocus sensor dot
    c.set(8, 6, red[3])

    # Brushed-aluminum U-cradle gimbal arm pivoting on side of cylinder (x=3..4 & x=10..11)
    c.vline(3, 8, 12, stl[4])
    c.set(3, 8, wht[6])  # left pivot screw glint
    c.set(4, 12, stl[3])
    c.vline(10, 8, 12, stl[2])
    c.set(10, 8, stl[5])  # right/front pivot screw
    c.set(9, 9, stl[3])

    return c.save("mo2k-c03-projector-ceiling")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-charging-station (1x1 = 16x16, Class B)
#     멀티 무선충전 도크 — Walnut 3-in-1 charging dock (phone, watch, earbuds)
# ---------------------------------------------------------------------------
def gen_charging_station() -> Path:
    c = Canvas(16, 16)
    wood = R["wood"]
    dw = R["darkwood"]
    ced = R["cedar"]
    kuro = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    wht = R["white"]
    cw = R["coolwhite"]
    grn = R["green"]
    pnk = R["pink"]
    org = R["orange"]
    mid = R["midori"]
    shd = R["asphalt"][0]

    # Ground contact shadow
    c.hline(3, 15, 14, shd)
    c.hline(4, 14, 15, shd)

    # Form-Class B Thick 3/4 Walnut Dock Base Tray (x=1..14, y=10..14)
    c.hline(2, 13, 10, dw[1])
    c.rect(2, 11, 13, 12, wood[4])
    c.hline(2, 8, 11, wood[5])
    # 1px crisp sunlit front walnut bevel (y=13) + dark plinth (y=14)
    c.hline(2, 10, 13, ced[5])
    c.hline(11, 13, 13, wood[6])
    c.hline(2, 13, 14, dw[1])
    c.vline(1, 11, 13, dw[1])
    c.vline(14, 11, 13, dw[0])
    # Tiny glowing green Qi status LED on front walnut edge
    c.set(5, 13, grn[5])

    # --- 1) Upright Tilted Smartphone on Left Stand (x=2..7, y=2..11) ---
    # Slim 1px dark phone bezel (Class B thin screen!)
    c.hline(3, 6, 2, stl[3])
    c.vline(2, 3, 10, kuro[2])
    c.vline(7, 3, 10, kuro[0])
    c.hline(3, 6, 11, kuro[0])
    c.set(2, 3, stl[5])  # aluminum top-left corner glint

    # Glowing smartphone lock-screen wallpaper (x=3..6, y=3..10)
    c.hline(3, 6, 3, nav[3])
    c.hline(3, 6, 4, blu[3])
    c.hline(3, 6, 5, blu[4])
    c.hline(3, 6, 6, blu[4])
    c.hline(3, 6, 7, blu[5])
    c.hline(3, 6, 8, gls[5])
    c.hline(3, 6, 9, gls[5])
    c.hline(3, 6, 10, blu[3])
    # Crisp lock-screen clock widget & green charging icon
    c.set(6, 3, grn[5])
    c.set(4, 4, wht[6])
    c.set(5, 4, wht[6])
    c.set(4, 5, gls[6])
    c.set(5, 5, wht[6])

    # --- 2) Brushed Aluminum T-Stand & Smartwatch on Back-Right (x=9..13, y=3..9) ---
    # Aluminum vertical post (x=11, y=7..10)
    c.vline(11, 7, 10, stl[4])
    c.set(10, 8, stl[2])

    # Sage sport watch strap loops (x=9 and x=13, y=4..6)
    c.vline(9, 4, 6, mid[4])
    c.vline(13, 4, 6, mid[2])
    c.hline(10, 12, 3, stl[4])
    c.hline(10, 12, 7, kuro[1])

    # Dark OLED smartwatch squircle face (x=10..12, y=4..6) with miniature activity rings
    c.rect(10, 4, 12, 6, kuro[0])
    c.set(10, 4, pnk[4])
    c.set(11, 4, grn[5])
    c.set(12, 5, gls[6])
    c.set(11, 5, wht[6])

    # --- 3) Glossy White Wireless Earbuds Case on Front-Right Qi Pad (x=9..13, y=8..12) ---
    c.hline(10, 12, 8, cw[0])
    c.set(9, 9, cw[0])
    c.set(13, 9, cw[0])
    c.hline(10, 12, 9, wht[6])
    c.set(9, 10, cw[1])
    c.hline(10, 12, 10, cw[3])  # lid seam line
    c.set(13, 10, cw[0])
    c.set(9, 11, cw[1])
    c.hline(10, 12, 11, wht[5])
    c.set(13, 11, cw[0])
    c.hline(10, 12, 12, dw[1])  # crisp contact shadow on walnut pad
    # Tiny amber wireless charging LED dot on front of earbuds case
    c.set(11, 11, org[4])

    return c.save("mo2k-c03-charging-station")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x visual inspection sheet on dark & light checker backgrounds."""
    cols = 5
    rows = 2
    cell_w = 160
    cell_h = 170
    pad = 16
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        gx = idx % cols
        gy = idx // cols
        ox = pad + gx * cell_w
        oy = pad + gy * cell_h

        # Subtle card box
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(42, 40, 56, 255), outline=(76, 74, 90, 255))

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        # Checkerboard behind 4x sprite
        cx0 = ox + (cell_w - up.width) // 2
        cy0 = oy + 14 + (128 - up.height) // 2
        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle([cx0 + cx, cy0 + cy, cx0 + min(cx + 7, up.width - 1), cy0 + min(cy + 7, up.height - 1)], fill=chk)

        sheet.alpha_composite(up, (cx0, cy0))
        # Also composite 1x actual size in top-right corner of card
        sheet.alpha_composite(sp, (ox + cell_w - sp.width - 10, oy + 10))

        short_label = p.stem.replace("mo2k-c03-", "")
        draw.text((ox + 10, oy + cell_h - 24), f"{short_label} ({sp.width}x{sp.height})", fill=(230, 226, 208, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        gen_lamp_desk_arm(),
        gen_lamp_sunset_proj(),
        gen_lamp_bedside_pleat(),
        gen_lamp_neon_sign(),
        gen_clock_digital_led(),
        gen_clock_flip_retro(),
        gen_fan_desk_mini(),
        gen_speaker_bluetooth(),
        gen_projector_ceiling(),
        gen_charging_station(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
