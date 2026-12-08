#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c11_b10
(공공기관 상징·보안·안내·소품 10종)
100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
Strictly follows Form-Class A/B/C 3/4 orthographic physical-depth perspective.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, col)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c11-police-cone-sign (32x48, Class C)
# Illuminated navy-and-yellow standing 'POLICE' street sign pillar with blue beacon lamp on top
# ---------------------------------------------------------------------------
def gen_police_cone_sign() -> Path:
    c = Canvas(32, 48)
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground contact shadow (right-bottom offset)
    c.shadow_ellipse(17.0, 44.5, 9.5, 2.3, asph[0])
    c.hline(10, 24, 46, asph[0])

    # Heavy bolted steel & navy octagonal pedestal base (y=40..45, x=8..23)
    # 3/4 stepped top bevel on base
    c.rect(9, 40, 22, 41, st[4])
    c.hline(10, 21, 40, st[5])
    c.hline(9, 22, 42, st[6])
    c.rect(8, 43, 23, 45, st[2])
    c.rect(9, 43, 14, 44, st[3])
    c.vline(8, 42, 45, st[0])
    c.vline(23, 42, 45, st[0])
    c.hline(8, 23, 45, st[0])
    # Anchor bolts
    for bx in (10, 14, 17, 21):
        c.set(bx, 41, st[1])
        c.set(bx, 44, st[5])

    # Cylindrical/rounded navy steel lower pillar shaft (x=11..20, y=26..40)
    for y in range(26, 41):
        c.set(11, y, nv[0])
        c.set(12, y, nv[2])
        c.set(13, y, nv[4])  # cylindrical left highlight
        c.set(14, y, nv[3])
        c.set(15, y, nv[2])
        c.set(16, y, nv[2])
        c.set(17, y, nv[1])
        c.set(18, y, nv[1])
        c.set(19, y, nv[0])
        c.set(20, y, nv[0])

    # Yellow reflective hazard chevron collar around lower shaft (y=36..38)
    for y in range(36, 39):
        for x in range(12, 20):
            stripe = ((x + y) % 4) < 2
            c.set(x, y, (yl[4] if x < 16 else yl[3]) if stripe else nv[1])

    # Emergency crime-prevention SOS intercom box mounted on pillar front (x=12..19, y=28..34)
    c.rect(12, 28, 19, 34, yl[1])
    c.hline(12, 19, 28, yl[5])  # 1px top highlight lip
    c.rect(13, 29, 18, 33, yl[4])
    c.vline(18, 29, 33, yl[3])
    # Speaker grille dots
    c.set(14, 30, nv[0])
    c.set(16, 30, nv[0])
    c.set(15, 31, nv[0])
    # Glowing red SOS call button
    c.rect(14, 32, 16, 33, rd[3])
    c.set(14, 32, rd[5])
    c.set(17, 32, gl[5])  # active mic LED

    # Upper illuminated 'POLICE' lightbox sign cabinet (x=5..26, y=10..25)
    # Slim Class C illuminated sign cabinet: 3px 3/4 top cap (y=10..12) + 1px front rim (y=13)
    c.rect(6, 10, 25, 12, nv[3])
    c.hline(6, 25, 10, nv[0])
    c.hline(7, 23, 11, nv[4])
    c.vline(5, 11, 25, nv[0])
    c.vline(26, 11, 25, nv[0])
    c.hline(6, 25, 13, st[5])  # bright metallic upper bezel edge
    c.hline(6, 25, 25, nv[0])

    # Front lightbox frame: high-visibility yellow border enclosing glowing cobalt-blue sign
    c.rect(6, 14, 25, 24, yl[4])
    c.hline(6, 25, 14, yl[5])
    c.vline(6, 14, 24, yl[5])
    c.vline(25, 14, 24, yl[2])
    c.hline(6, 25, 24, yl[2])

    # Inner backlit cobalt/royal blue field (x=7..24, y=15..23)
    c.rect(7, 15, 24, 23, bl[2])
    c.rect(8, 15, 22, 21, bl[3])
    c.hline(8, 18, 15, bl[4])  # internal illumination glow

    # Golden Police Eagle/Shield Crest at top center of lightbox (x=14..17, y=15..18)
    c.rect(14, 15, 17, 17, yl[4])
    c.set(14, 15, yl[5])
    c.set(15, 16, wh[6])
    c.set(16, 16, yl[5])
    c.hline(15, 16, 18, yl[3])

    # Crisp micro-pixel 'POLICE' lettering row across x=8..23, y=19..22
    # P(8..9) O(11..12) L(14..15) I(17) C(19..20) E(22..23)
    w_hi = wh[6]
    w_lo = gl[6]
    # P
    c.vline(8, 19, 22, w_hi)
    c.set(9, 19, w_hi)
    c.set(9, 20, w_lo)
    # O
    c.rect(11, 19, 12, 22, w_hi)
    c.vline(12, 20, 21, bl[2])
    c.set(12, 20, w_lo)
    c.set(11, 20, w_hi)
    c.rect(11, 19, 12, 22, w_lo)
    c.vline(11, 19, 22, w_hi)
    # Make O hollow-ish with 3px width or crisp 2x4 glyph reading cleanly:
    # Let's craft super legible 2px/3px glyphs across x=7..24!
    c.rect(7, 19, 24, 23, bl[2])
    # P (7..9)
    c.vline(7, 19, 22, w_hi)
    c.set(8, 19, w_hi); c.set(9, 19, w_lo)
    c.set(9, 20, w_lo); c.set(8, 20, w_hi)
    # O (11..13)
    c.vline(11, 19, 22, w_hi); c.vline(13, 19, 22, w_lo)
    c.set(12, 19, w_hi); c.set(12, 22, w_lo)
    # L (15..16)
    c.vline(15, 19, 22, w_hi); c.set(16, 22, w_lo)
    # I (18)
    c.vline(18, 19, 22, w_hi)
    # C (20..21)
    c.vline(20, 19, 22, w_hi); c.set(21, 19, w_hi); c.set(21, 22, w_lo)
    # E (23..24)
    c.vline(23, 19, 22, w_hi)
    c.set(24, 19, w_hi); c.set(24, 20, w_lo); c.set(24, 22, w_lo)

    # Beacon mounting collar seated into center of 3/4 top cap (x=12..19, y=8..11)
    c.hline(12, 19, 11, nv[1])  # seated shadow on top cap
    c.rect(12, 8, 19, 10, st[2])
    c.hline(13, 17, 8, st[5])
    c.hline(13, 17, 9, st[4])
    c.set(12, 9, st[0]); c.set(19, 9, st[0])
    c.set(12, 10, st[0]); c.set(19, 10, st[0])

    # Glowing blue police beacon dome on top (x=12..19, y=2..7)
    # Soft outer halo pixels (opaque bright cyan/blue rims, zero alpha violation!)
    c.rect(13, 3, 18, 7, bl[3])
    c.hline(14, 17, 2, bl[1])
    c.vline(12, 4, 7, bl[1])
    c.vline(19, 4, 7, bl[1])
    # Inner bright beacon core
    c.rect(13, 4, 17, 7, bl[4])
    c.rect(14, 3, 17, 6, gl[5])
    c.rect(14, 4, 15, 5, wh[6])  # dazzling specular flash
    c.set(16, 4, gl[6])
    c.hline(13, 18, 7, bl[2])

    return c.save("mo2k-c11-police-cone-sign")


# ---------------------------------------------------------------------------
# 2. mo2k-c11-cctv-pole-cam (16x64, Class C)
# Urban crime-prevention pole mounting twin white dome/bullet CCTV cameras,
# glowing blue night LED, and yellow SOS bell
# ---------------------------------------------------------------------------
def gen_cctv_pole_cam() -> Path:
    c = Canvas(16, 64)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    yl = R["yellow"]
    rd = R["red"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 62, 13, 63, asph[0])
    c.set(14, 62, asph[0])

    # Octagonal steel base flange (x=4..11, y=57..61)
    c.hline(5, 10, 57, st[5])
    c.rect(4, 58, 11, 61, st[2])
    c.rect(5, 58, 8, 60, st[4])
    c.vline(4, 58, 61, st[0])
    c.vline(11, 58, 61, st[0])
    c.hline(4, 11, 61, st[0])
    c.set(5, 60, st[5]); c.set(10, 60, st[1])

    # Main vertical galvanized steel pole shaft (x=6..9, y=6..57)
    for y in range(6, 58):
        c.set(6, y, st[1])
        c.set(7, y, st[5])  # cylindrical highlight
        c.set(8, y, st[3])
        c.set(9, y, st[0])

    # Lower yellow/navy crime-prevention hazard stripes (y=48..55)
    for y in range(48, 56):
        band = ((y - 48) // 2) % 2 == 0
        if band:
            c.set(6, y, yl[2])
            c.set(7, y, yl[5])
            c.set(8, y, yl[4])
            c.set(9, y, yl[1])
        else:
            c.set(6, y, nv[0])
            c.set(7, y, nv[3])
            c.set(8, y, nv[2])
            c.set(9, y, nv[0])

    # Yellow SOS Emergency Bell Box (x=4..11, y=35..45)
    c.box_outline(4, 35, 11, 45, yl[0])
    c.hline(5, 10, 35, yl[5])  # 3/4 top rim
    c.hline(5, 10, 36, yl[5])  # 2px top cap on slim pole box
    c.rect(5, 37, 10, 44, yl[4])
    c.vline(10, 37, 44, yl[2])
    # Red emergency push button + speaker grille
    c.hline(6, 9, 38, nv[1])  # mini navy header bar
    c.rect(7, 40, 8, 41, rd[3])
    c.set(7, 40, rd[5])
    c.set(6, 40, rd[1]); c.set(9, 41, rd[1])
    c.set(6, 43, kr[1]); c.set(8, 43, kr[1]); c.set(9, 43, kr[1])

    # Glowing blue night-safety vertical LED bar & 'CCTV' blue plaque (y=22..33)
    # Glowing vertical blue LED tube mounted on front of pole (x=7..8, y=22..27)
    for y in range(22, 28):
        c.set(6, y, bl[2])
        c.set(7, y, gl[6] if y % 2 == 0 else gl[5])
        c.set(8, y, bl[4])
        c.set(9, y, bl[1])
    # Mini CCTV sign plaque (x=4..11, y=28..33)
    c.rect(4, 28, 11, 33, nv[0])
    c.rect(5, 29, 10, 32, bl[3])
    c.hline(5, 10, 29, yl[4])
    c.set(6, 31, wh[6]); c.set(8, 31, wh[6]); c.set(9, 31, gl[6])

    # Top blue night beacon cap on pole apex (x=6..9, y=2..6)
    c.hline(6, 9, 6, st[4])
    c.rect(6, 3, 9, 5, bl[3])
    c.hline(7, 8, 2, bl[2])
    c.set(7, 3, wh[6])
    c.set(7, 4, gl[5])
    c.set(8, 4, bl[4])

    # Upper horizontal twin-camera crossbar bracket (x=1..14, y=10..12)
    c.hline(2, 13, 10, st[5])
    c.hline(1, 14, 11, st[3])
    c.hline(2, 13, 12, st[1])
    # Center pole junction box (x=5..10, y=9..14)
    c.rect(5, 9, 10, 14, st[2])
    c.rect(6, 9, 9, 10, cw[4])
    c.rect(6, 11, 8, 13, cw[3])
    c.set(7, 12, gl[5])  # status LED

    # Left Camera: Angled White Bullet CCTV Camera (x=0..5, y=12..18)
    # Mounting arm
    c.vline(3, 12, 13, st[3])
    # White sunshield top hood (x=1..5, y=13..15)
    c.hline(1, 5, 13, cw[5])
    c.rect(0, 14, 5, 17, cw[3])
    c.hline(1, 5, 14, wh[6])
    c.hline(0, 5, 18, cw[1])
    # Dark recessed lens front facing down-left (x=0..2, y=15..17)
    c.rect(0, 15, 2, 17, kr[0])
    c.set(1, 15, gl[5])  # lens reflection
    c.set(2, 17, rd[4])  # tiny red IR night LED

    # Right Camera: White Pendant Dome CCTV Camera (x=10..15, y=12..19)
    # Swan-neck drop bracket
    c.vline(12, 12, 13, st[4])
    c.vline(13, 12, 13, st[1])
    # White bell housing (x=10..15, y=14..16)
    c.hline(11, 14, 13, cw[5])
    c.rect(10, 14, 15, 16, cw[3])
    c.rect(11, 14, 13, 15, wh[6])
    c.vline(10, 14, 16, cw[1])
    c.vline(15, 14, 16, cw[0])
    # Smoked glass hemisphere dome (x=11..14, y=17..19)
    c.rect(11, 17, 14, 18, kr[1])
    c.hline(12, 13, 19, kr[0])
    c.set(12, 17, gl[6])  # crisp dome specular dot
    c.set(13, 18, gl[3])

    return c.save("mo2k-c11-cctv-pole-cam")


# ---------------------------------------------------------------------------
# 3. mo2k-c11-money-bag-brief (32x16, Class C)
# Crime-drama vignette: brushed aluminum briefcase cracked open revealing
# green bills, silver handcuffs, and 'TOP SECRET' file
# ---------------------------------------------------------------------------
def gen_money_bag_brief() -> Path:
    c = Canvas(32, 16)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gr = R["green"]
    cr = R["cream"]
    cd = R["cedar"]
    rd = R["red"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Soft ground contact shadow under briefcase, folder, and cuffs
    c.rect(3, 13, 20, 14, asph[0])
    c.rect(19, 10, 30, 12, asph[0])
    c.rect(18, 13, 28, 14, asph[0])

    # --- Right rear: Manila 'TOP SECRET' folder (x=19..30, y=2..10) ---
    c.box_outline(19, 2, 30, 10, cd[1])
    # Folder tab at top-left (x=20..24, y=1)
    c.hline(20, 24, 1, cd[2])
    c.rect(20, 3, 29, 9, cr[4])
    c.hline(20, 29, 3, cr[5])
    # White document edge peeking out on right/bottom
    c.hline(21, 29, 9, wh[6])
    c.vline(29, 4, 8, wh[5])
    # Bold red 'TOP SECRET' stamp band across folder (x=21..28, y=5..7)
    c.rect(21, 5, 28, 7, rd[3])
    c.hline(22, 27, 6, cr[5])
    c.set(23, 6, rd[2]); c.set(25, 6, rd[2]); c.set(27, 6, rd[2])
    # Red wax/classified seal dot
    c.set(22, 4, rd[4])

    # --- Left: Brushed Aluminum Briefcase cracked open (x=2..19, y=2..13) ---
    # Strictly vertical left/right sides (x=2, x=19) — 3/4 view!
    # Lower case shell + cracked interior gap showing green bills (y=7..12)
    c.box_outline(2, 2, 19, 12, st[0])

    # Upper brushed-aluminum lid (3/4 top deck y=3..7, tilted slightly open at front)
    c.rect(3, 3, 18, 7, st[5])
    c.hline(3, 18, 3, cw[5])  # top-left bright chamfer
    c.vline(3, 3, 7, cw[4])
    c.vline(18, 3, 7, st[3])
    # Iconic Zero-Halliburton horizontal brushed aluminum ribs on lid
    c.hline(5, 16, 4, cw[5])
    c.hline(5, 16, 5, st[3])
    c.hline(5, 16, 6, cw[4])
    # Reinforced chrome corner bumpers on lid
    for cx, cy in ((3, 3), (18, 3), (3, 7), (18, 7)):
        c.set(cx, cy, wh[6] if cx == 3 else st[4])

    # Lid front lip (y=7)
    c.hline(3, 18, 7, cw[5])

    # Cracked-open interior slit (y=8..10) overflowing with banded green banknotes!
    c.rect(3, 8, 18, 10, kr[0])
    # Chrome side stay hinges propping lid open
    c.vline(3, 8, 10, cw[4])
    c.vline(18, 8, 10, st[3])
    # Bundle 1 (left: x=4..8)
    c.rect(4, 8, 8, 10, gr[3])
    c.hline(4, 8, 8, gr[4])
    c.vline(6, 8, 10, cr[5])  # paper currency strap!
    # Bundle 2 (center spilling slightly forward over lip: x=9..13, y=8..11)
    c.rect(9, 8, 13, 10, gr[4])
    c.hline(10, 12, 9, gr[5])
    c.hline(10, 12, 11, gr[3])  # bill corner fanning out over rim
    c.vline(11, 8, 11, wh[6])  # crisp white $ band
    # Bundle 3 (right: x=14..17)
    c.rect(14, 8, 17, 10, gr[3])
    c.hline(14, 16, 8, gr[4])
    c.vline(15, 8, 10, cr[5])

    # Lower briefcase front rim, twin chrome latches & center carry handle (y=11..13)
    c.hline(3, 9, 11, st[3])
    c.hline(13, 18, 11, st[3])
    c.hline(3, 18, 12, st[1])
    # Chrome latches
    c.rect(5, 10, 6, 11, cw[5])
    c.rect(15, 10, 16, 11, cw[5])
    # Dark ergonomic handle at front center (x=9..12, y=12..13)
    c.hline(9, 12, 13, kr[0])
    c.set(9, 12, kr[2]); c.set(12, 12, kr[2])
    c.hline(10, 11, 12, kr[1])

    # --- Front-Right: Gleaming Silver Police Handcuffs (x=18..29, y=9..14) ---
    # Dark interior cutout + outer outline so twin rings pop crisply
    c.rect(19, 11, 20, 12, kr[0])
    c.rect(25, 10, 26, 11, kr[0])
    # Left cuff ring (x=18..22, y=10..13)
    cuff_pts_l = [(19, 10), (20, 10), (21, 10), (18, 11), (21, 11), (18, 12), (21, 12), (19, 13), (20, 13)]
    for px, py in cuff_pts_l:
        c.set(px, py, cw[5] if py <= 11 and px <= 20 else st[4])
    c.set(19, 10, wh[6])
    c.hline(19, 20, 14, st[0])
    # Chain link bridge (x=22..23, y=11)
    c.set(22, 11, wh[6]); c.set(23, 11, st[3])
    # Right cuff ring (x=24..28, y=9..12)
    cuff_pts_r = [(25, 9), (26, 9), (27, 9), (24, 10), (27, 10), (24, 11), (27, 11), (25, 12), (26, 12)]
    for px, py in cuff_pts_r:
        c.set(px, py, cw[5] if py <= 10 and px <= 26 else st[4])
    c.set(25, 9, wh[6])
    c.hline(25, 26, 13, st[0]); c.set(28, 10, st[1]); c.set(28, 11, st[1])

    return c.save("mo2k-c11-money-bag-brief")


# ---------------------------------------------------------------------------
# 4. mo2k-c11-crowd-barricade (48x32, Class C)
# Galvanized steel interlocking police crowd-control metal barricade fence
# with yellow reflective stripe
# ---------------------------------------------------------------------------
def gen_crowd_barricade() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    nv = R["navy"]
    bl = R["blue"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Ground contact shadow: bridge feet shadows + subtle bar drop shadow
    c.rect(6, 29, 15, 30, asph[0])
    c.rect(33, 29, 42, 30, asph[0])
    c.hline(15, 33, 29, asph[0])

    # 3/4 Bridge Feet (left foot centered around x=10, right foot around x=37)
    # Rear leg extensions (higher y=25..26, darker steel for 3/4 depth!)
    for fx in (10, 37):
        # Back foot pad (up-left/behind)
        c.rect(fx - 3, 25, fx - 1, 26, st[1])
        c.set(fx - 4, 25, kr[1])  # rear rubber cap
        # Vertical leg riser
        c.rect(fx - 1, 24, fx + 1, 27, st[3])
        c.vline(fx, 24, 27, st[5])
        # Front foot extension (down-right/forward y=27..29, brighter highlight!)
        c.rect(fx - 2, 27, fx + 3, 28, st[4])
        c.hline(fx - 1, fx + 2, 27, cw[4])
        c.hline(fx - 2, fx + 3, 29, st[1])
        # Front rubber end caps
        c.rect(fx - 3, 28, fx - 2, 29, kr[1])
        c.rect(fx + 3, 28, fx + 4, 29, kr[1])

    # Interlocking side hooks (left: male hooks x=1..3; right: female loops x=44..46)
    # Left hooks
    for hy in (10, 20):
        c.hline(1, 3, hy, st[4])
        c.set(1, hy + 1, st[5])
        c.set(1, hy + 2, st[1])
    # Right receiver loops
    for hy in (10, 20):
        c.hline(44, 46, hy, st[4])
        c.hline(44, 46, hy + 2, st[1])
        c.set(46, hy + 1, st[3])

    # Outer tubular steel frame (x=4..43, y=5..24) with rounded pipe shading
    # Top horizontal pipe (3px thick: y=5..7)
    c.hline(5, 42, 5, st[1])
    c.hline(5, 42, 6, cw[5])  # bright cylindrical top highlight
    c.hline(5, 42, 7, st[3])
    # Bottom horizontal pipe (3px thick: y=22..24)
    c.hline(5, 42, 22, st[4])
    c.hline(5, 42, 23, st[3])
    c.hline(5, 42, 24, st[0])
    # Left outer vertical pipe (x=3..5, y=6..23)
    c.vline(3, 6, 23, st[1])
    c.vline(4, 6, 23, cw[4])
    c.vline(5, 7, 22, st[2])
    # Right outer vertical pipe (x=42..44, y=6..23)
    c.vline(42, 7, 22, st[2])
    c.vline(43, 6, 23, st[4])
    c.vline(44, 6, 23, st[0])
    # Rounded corner welds
    c.set(4, 5, st[2]); c.set(43, 5, st[1])
    c.set(4, 24, st[1]); c.set(43, 24, st[0])

    # Vertical inner grille bars (2px bars with 2px open gaps so background shows through!)
    for bx in range(8, 41, 4):
        c.vline(bx, 8, 21, st[5])
        c.vline(bx + 1, 8, 21, st[2])
        # Weld shadow under top rail and above bottom rail
        c.set(bx, 8, st[2]); c.set(bx + 1, 8, st[1])
        c.set(bx, 21, st[3]); c.set(bx + 1, 21, st[0])

    # Center Police Reflective Sign & Yellow Hazard Stripe Plate (x=7..40, y=11..18)
    c.box_outline(7, 11, 40, 18, nv[0])
    # Top & bottom high-visibility yellow/navy reflective chevron borders (y=12 and y=17)
    for x in range(8, 40):
        is_yl = ((x // 2) % 2) == 0
        c.set(x, 12, yl[5] if is_yl else nv[1])
        c.set(x, 17, yl[4] if not is_yl else nv[1])

    # Center royal-blue police banner band (x=8..39, y=13..16)
    c.rect(8, 13, 39, 16, nv[2])
    c.hline(8, 39, 13, bl[3])
    # Center golden Police Shield Emblem (x=22..25, y=13..16)
    c.rect(22, 13, 25, 16, yl[4])
    c.set(22, 13, yl[5]); c.set(23, 14, wh[6]); c.set(24, 14, yl[5])
    c.hline(23, 24, 16, yl[3])

    # Crisp white micro-blocks suggesting 'POLICE / 경찰' flanking the shield
    # Left text (x=10..20, y=14..15)
    for tx in (10, 12, 14, 16, 18, 20):
        c.set(tx, 14, wh[6])
        c.set(tx, 15, cw[4])
    c.set(11, 14, wh[5]); c.set(15, 15, cw[4]); c.set(19, 14, wh[5])
    # Right text (x=27..37, y=14..15)
    for tx in (27, 29, 31, 33, 35, 37):
        c.set(tx, 14, wh[6])
        c.set(tx, 15, cw[4])
    c.set(28, 14, wh[5]); c.set(32, 14, wh[5]); c.set(36, 15, cw[4])

    return c.save("mo2k-c11-crowd-barricade")


# ---------------------------------------------------------------------------
# 5. mo2k-c11-lost-bike-sign (32x32, Class A)
# Polished grey granite municipal monument entrance stone engraved with
# gold civic emblem and small shrub base
# ---------------------------------------------------------------------------
def gen_lost_bike_sign() -> Path:
    c = Canvas(32, 32)
    cn = R["concrete"]
    ib = R["ibushi"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    fl = R["foliage"]
    lw = R["lawn"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.hline(3, 30, 30, asph[0])
    c.set(30, 29, asph[0]); c.set(29, 31, asph[0])
    c.hline(5, 28, 31, asph[0])

    # --- Strict Class A Monolith Block (x=4..27, y=3..24) ---
    # Perfectly vertical left/right walls (x=4, x=27) — ZERO trapezoid, ZERO side walls!
    # 1) 6px deep parallel rectangular 3/4 TOP DECK (y=3..8, x=4..27)
    c.rect(4, 3, 27, 8, cn[5])
    c.hline(4, 27, 3, cn[1])  # back top outline
    c.vline(4, 3, 24, cn[0])  # strict vertical left outline
    c.vline(27, 3, 24, cn[0])  # strict vertical right outline
    # Warm top-left lighting & natural speckled granite crystal texture on 6px top deck
    c.rect(5, 4, 20, 6, cn[6])
    for sx, sy in ((7, 5), (12, 4), (16, 7), (21, 5), (24, 7), (9, 7), (18, 5)):
        c.set(sx, sy, cn[4])
    for sx, sy in ((6, 4), (11, 6), (15, 4), (22, 6)):
        c.set(sx, sy, wh[6])
    # Top bevel inner highlight
    c.hline(5, 25, 8, cn[6])

    # 2) 1px sharp front horizontal edge (y=9) + 1px overhang shadow (y=10)
    c.hline(5, 26, 9, wh[6])
    c.hline(5, 26, 10, ib[1])

    # 3) Polished dark-grey granite front face (y=11..23, x=5..26)
    c.rect(5, 11, 26, 23, ib[3])
    # Subtle diagonal polished granite sheen on upper-left of front face
    for y in range(11, 19):
        for x in range(5, 16):
            if 7 <= (x + y - 11) <= 10:
                c.set(x, y, ib[4])
    # Granite mineral flecks on front face
    for gx, gy in ((6, 12), (24, 12), (25, 18), (15, 21), (20, 22), (8, 21)):
        c.set(gx, gy, ib[2])
    # Inner recessed framed tablet border on front face (x=6..25, y=12..22)
    c.box_outline(6, 12, 25, 22, ib[2])
    c.hline(7, 24, 22, ib[5])  # chiseled bottom groove catch-light

    # Engraved Gold Civic Crest / Emblem on left of tablet (x=8..13, y=14..19)
    c.rect(9, 14, 12, 19, yl[3])
    c.rect(8, 15, 13, 18, yl[4])
    c.set(9, 15, yl[5]); c.set(10, 15, wh[6])  # bright gold glint
    c.rect(10, 16, 11, 17, ib[2])  # carved center motif
    c.set(10, 16, yl[5])
    c.set(9, 19, yl[2]); c.set(12, 19, yl[2])

    # Engraved Gilded & Chiseled White Municipal Inscription (x=15..23, y=14..20)
    # Top gold title row (y=14..15)
    for tx in (15, 17, 19, 21, 23):
        c.set(tx, 14, yl[5])
        c.set(tx, 15, yl[3])
    c.set(16, 14, yl[4]); c.set(20, 15, yl[4])
    # Main white chiseled civic hall name (y=17..18)
    for tx in (15, 16, 18, 19, 21, 22, 23):
        c.set(tx, 17, wh[6])
    for tx in (15, 18, 19, 21, 23):
        c.set(tx, 18, cw[4])
    # Sub-line (y=20)
    c.hline(15, 22, 20, ib[5])

    # --- Stepped Granite Plinth Base (x=2..29, y=24..29) ---
    # 2px 3/4 plinth top ledge (y=24..25) + 4px front curb (y=26..29)
    c.box_outline(2, 24, 29, 29, cn[0])
    c.hline(3, 28, 24, cn[5])
    c.hline(3, 28, 25, wh[5])  # front plinth edge
    c.rect(3, 26, 28, 28, cn[2])
    c.vline(15, 26, 28, cn[1])  # masonry joint

    # --- Clustered Low Ornamental Shrubs at Left & Right Plinth Corners ---
    # Multi-layered 2~4px leaf clusters (never smooth circle!)
    # Left shrub (x=1..9, y=21..29)
    left_clusters = [
        (2, 24, 8, 28, fl[2]),
        (1, 25, 7, 29, fl[1]),
        (2, 23, 6, 26, fl[4]),
        (5, 24, 8, 27, lw[3]),
        (3, 22, 5, 24, fl[5]),
        (2, 23, 3, 24, fl[6]),
        (6, 25, 7, 26, fl[5]),
    ]
    for x0, y0, x1, y1, col in left_clusters:
        c.rect(x0, y0, x1, y1, col)
    c.set(1, 24, fl[0]); c.set(2, 22, fl[1]); c.set(8, 28, fl[0]); c.set(1, 29, fl[0])
    c.set(4, 25, yl[5])  # tiny yellow flower bud
    c.set(6, 27, rd[4])  # tiny red berry/bloom

    # Right shrub (x=22..30, y=21..29)
    right_clusters = [
        (23, 24, 29, 28, fl[1]),
        (24, 23, 28, 27, fl[3]),
        (22, 25, 26, 28, fl[2]),
        (24, 22, 27, 25, fl[4]),
        (25, 22, 26, 23, fl[6]),
        (23, 25, 24, 26, fl[5]),
        (27, 24, 28, 25, lw[4]),
    ]
    for x0, y0, x1, y1, col in right_clusters:
        c.rect(x0, y0, x1, y1, col)
    c.set(30, 26, fl[0]); c.set(29, 29, fl[0]); c.set(22, 28, fl[0]); c.set(28, 23, fl[1])
    c.set(26, 25, yl[5])
    c.set(24, 27, rd[4])

    return c.save("mo2k-c11-lost-bike-sign")


# ---------------------------------------------------------------------------
# 6. mo2k-c11-civic-clock-plz (16x64, Class C)
# Classic dark-bronze civic plaza standing post clock with crisp white
# circular dial and ornamental brackets
# ---------------------------------------------------------------------------
def gen_civic_clock_plz() -> Path:
    c = Canvas(16, 64)
    kr = R["kuro"]
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]
    cr = R["cream"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 62, 13, 63, asph[0])
    c.set(14, 62, asph[0])

    # --- Molded Classical Cast-Bronze Pedestal Base (x=3..12, y=50..61) ---
    # Bottom wide plinth (x=3..12, y=58..61)
    c.hline(4, 11, 57, ch[3])  # 3/4 stepped moulding highlight
    c.rect(3, 58, 12, 61, dw[1])
    c.rect(4, 58, 8, 60, ch[2])
    c.vline(5, 58, 60, ch[3])
    c.hline(3, 12, 61, dw[0])
    # Pedestal die block with gold trim panel (x=4..11, y=51..56)
    c.hline(5, 10, 50, sw[3])  # upper torus collar
    c.rect(4, 51, 11, 56, dw[1])
    c.rect(5, 51, 9, 55, ch[1])
    c.box_outline(6, 52, 9, 55, ch[3])  # ornamental raised bronze relief panel
    c.set(6, 52, yl[3])

    # --- Fluted Dark-Bronze Column Post (x=6..9, y=26..49) ---
    for y in range(26, 50):
        c.set(6, y, dw[0])
        c.set(7, y, ch[3])  # warm bronze cylindrical highlight
        c.set(8, y, ch[1])
        c.set(9, y, kr[0])

    # Decorative antique-brass collars along post (y=33..34, y=43..44)
    for ry in (33, 43):
        c.hline(5, 10, ry, yl[4])
        c.set(5, ry, ch[2]); c.set(10, ry, dw[1])
        c.hline(5, 10, ry + 1, ch[2])
    # Small gold municipal plaque on post (x=6..9, y=37..39)
    c.rect(6, 37, 9, 39, yl[3])
    c.set(7, 37, yl[5])

    # --- Ornamental Wrought-Bronze Scroll Brackets (x=2..13, y=20..26) ---
    # Neck capital (x=5..10, y=21..25)
    c.rect(5, 21, 10, 25, ch[1])
    c.vline(6, 21, 25, ch[3])
    c.hline(5, 10, 25, yl[3])
    # Left C-scroll filigree (x=2..4, y=20..25)
    c.set(4, 20, ch[3]); c.set(3, 20, yl[3]); c.set(2, 21, ch[3])
    c.set(2, 22, ch[2]); c.set(3, 23, ch[3]); c.set(4, 24, ch[2])
    c.set(3, 21, dw[0])  # inner scroll curl
    # Right C-scroll filigree (x=11..13, y=20..25)
    c.set(11, 20, ch[2]); c.set(12, 20, yl[2]); c.set(13, 21, ch[2])
    c.set(13, 22, dw[1]); c.set(12, 23, ch[2]); c.set(11, 24, dw[1])
    c.set(12, 21, dw[0])

    # --- Circular Drum Clock Head with 3/4 Upper Bronze Hood (x=2..13, y=6..20) ---
    # Outer bronze drum casing
    c.fill_ellipse(7.5, 13.5, 6.0, 6.8, dw[0])
    # 3/4 top bronze hood depth (y=6..8 visible above bezel!)
    c.hline(5, 10, 6, ch[3])
    c.hline(4, 11, 7, ch[4])
    c.set(6, 6, yl[4]); c.set(7, 7, yl[4])
    # Golden brass bezel ring around dial
    c.fill_ellipse(7.5, 14.0, 5.2, 5.6, ch[2])
    c.fill_ellipse(7.3, 13.8, 5.0, 5.3, yl[3])
    c.set(5, 9, yl[5]); c.set(6, 9, yl[5]); c.set(4, 10, yl[5])

    # Crisp White Circular Clock Dial (center ~7.5, 14.0, radius ~4.1)
    c.fill_ellipse(7.5, 14.2, 4.1, 4.3, wh[6])
    # Subtle top-inner rim shadow under bezel (3/4 recessed dial face!)
    c.hline(5, 10, 10, cr[3])
    c.set(4, 11, cr[3]); c.set(11, 11, cr[4])
    # Warm cream lower-right shading on dial
    c.set(9, 17, cr[5]); c.set(10, 16, cr[5]); c.set(8, 18, cr[5])

    # Cardinal hour ticks (12, 3, 6, 9)
    c.set(7, 11, kr[2]); c.set(8, 11, kr[2])  # 12 o'clock
    c.set(11, 14, kr[2])                      # 3 o'clock
    c.set(7, 18, kr[2]); c.set(8, 18, kr[2])  # 6 o'clock
    c.set(4, 14, kr[2])                       # 9 o'clock

    # Crisp Clock Hands (10:10 classic civic clock pose!) & Gold Center Pin
    c.set(7, 14, yl[4]); c.set(8, 14, kr[0])  # center arbor
    # Hour hand (up-left toward 10)
    c.set(6, 13, kr[0]); c.set(5, 13, kr[0])
    # Minute hand (up-right toward 2)
    c.set(8, 13, kr[0]); c.set(9, 12, kr[0]); c.set(10, 12, kr[1])

    # --- Ornamental Top Spire Finial (x=6..9, y=1..5) ---
    c.hline(6, 9, 5, ch[2])
    c.rect(7, 3, 8, 4, yl[4])
    c.set(7, 3, yl[5])
    c.set(7, 1, yl[5]); c.set(7, 2, ch[3]); c.set(8, 2, dw[1])

    return c.save("mo2k-c11-civic-clock-plz")


# ---------------------------------------------------------------------------
# 7. mo2k-c11-suggestion-box (16x32, Class A)
# Clean wooden-and-acrylic civic lobby suggestion box on pedestal with
# top slot, pen, and comment cards
# ---------------------------------------------------------------------------
def gen_suggestion_box() -> Path:
    c = Canvas(16, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    bl = R["blue"]
    yl = R["yellow"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.hline(4, 13, 30, asph[0])
    c.hline(5, 13, 31, asph[0])

    # --- Rectangular 3/4 Pedestal Base & Post (y=20..30) ---
    # Base plate (x=3..12, y=26..30): 3px 3/4 top surface + 2px front edge
    c.box_outline(3, 26, 12, 30, st[0])
    c.rect(4, 26, 11, 28, st[4])
    c.hline(4, 10, 27, st[5])
    c.hline(4, 11, 28, st[6])  # sharp front base edge
    c.hline(4, 11, 29, st[2])
    # Center brushed-steel pedestal post (x=6..9, y=20..26)
    for y in range(20, 27):
        c.set(6, y, st[1])
        c.set(7, y, st[5])
        c.set(8, y, st[3])
        c.set(9, y, st[0])
    # Under-box shadow on post
    c.hline(6, 9, 20, st[0])

    # --- Strict Class A Wooden & Acrylic Suggestion Box (x=2..13, y=3..19) ---
    # Perfectly vertical left/right walls x=2 and x=13!
    c.box_outline(2, 3, 13, 19, wd[0])

    # 1) 5px deep parallel rectangular 3/4 TOP DECK (y=3..7, x=2..13)
    c.rect(3, 4, 12, 7, cd[4])
    c.hline(3, 12, 4, cd[5])
    c.vline(3, 4, 7, cd[5])

    # Dark horizontal card-drop slot in center of top deck (x=6..10, y=5)
    c.hline(6, 10, 5, dw[0])
    c.hline(6, 10, 6, cd[6])  # bevel catch-light along front edge of slot

    # Blank white comment card stack sitting on left of top deck (x=3..4, y=5..6)
    c.rect(3, 5, 4, 6, wh[6])
    c.set(4, 6, cr[4])

    # Blue ballpoint pen resting on right of top deck with tiny bead chain (x=11..12, y=4..6)
    c.set(11, 4, bl[5])
    c.set(11, 5, bl[3])
    c.set(12, 6, st[4])

    # 2) 1px sharp front edge (y=8) + 1px under-eave shadow (y=9)
    c.hline(3, 12, 8, cd[6])
    c.hline(3, 12, 9, wd[1])

    # 3) Front Vertical Cabinet Face (y=10..18, x=3..12)
    c.rect(3, 10, 12, 18, cd[3])
    c.vline(3, 10, 18, cd[4])
    c.vline(12, 10, 18, wd[2])

    # Civic blue header nameplate ('VOICE / 건의함', x=4..11, y=10..11)
    c.rect(4, 10, 11, 11, bl[3])
    c.set(5, 10, wh[6]); c.set(7, 10, wh[6]); c.set(9, 10, wh[6]); c.set(10, 10, gl[6])

    # Clear Acrylic Viewing Window showing submitted cards inside (x=4..10, y=12..17)
    c.rect(4, 12, 10, 17, gl[2])
    c.hline(4, 10, 12, gl[1])  # inner recessed top shadow
    # Stacked white & cream suggestion cards visible inside acrylic window (y=14..17)
    c.rect(5, 15, 8, 17, cr[5])
    c.rect(6, 14, 9, 16, wh[6])
    c.set(7, 15, bl[3])  # tiny handwritten blue ink line on card
    c.set(8, 15, bl[3])
    # Crisp diagonal acrylic glass reflection
    c.set(4, 13, gl[6])
    c.set(5, 12, gl[5])
    c.set(9, 17, gl[4])

    # Brass/silver key lock on right wood stile (x=11, y=14)
    c.set(11, 14, yl[5])
    c.set(11, 15, cd[2])

    return c.save("mo2k-c11-suggestion-box")


# ---------------------------------------------------------------------------
# 8. mo2k-c11-flag-stand-3 (48x48, Class C)
# Ceremonial trio of tall indoor brass flagpoles displaying crisp draped
# national, city, and agency banners
# ---------------------------------------------------------------------------
def gen_flag_stand_3() -> Path:
    c = Canvas(48, 48)
    yl = R["yellow"]
    sw = R["straw"]
    ch = R["cha"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    gr = R["green"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Pole centers: Left=11, Center=24 (slightly taller ceremonial center), Right=37
    poles = [
        {"cx": 11, "top_y": 4, "kind": "national"},
        {"cx": 24, "top_y": 2, "kind": "agency"},
        {"cx": 37, "top_y": 4, "kind": "city"},
    ]

    # Ground contact shadows under the three circular weighted brass bases
    for p in poles:
        cx = p["cx"]
        c.shadow_ellipse(cx + 1.0, 44.5, 5.8, 2.2, asph[0])

    # Draw 3 weighted circular stepped 3/4 brass dome bases + lower brass poles first
    for p in poles:
        cx = p["cx"]
        ty = p["top_y"]

        # Weighted circular 3/4 brass dome stand (x=cx-5..cx+5, y=40..45)
        c.fill_ellipse(cx, 43.2, 5.2, 2.3, dw[0])
        c.fill_ellipse(cx, 42.8, 4.6, 2.0, ch[2])
        c.fill_ellipse(cx, 42.2, 3.8, 1.6, yl[3])
        c.hline(cx - 2, cx + 1, 41, yl[5])  # bright 3/4 top brass dome crescent
        c.set(cx - 3, 42, yl[4])
        c.hline(cx - 1, cx + 1, 40, yl[4])  # pole socket collar

        # Gleaming vertical 2px brass flagpole shaft (x=cx-1..cx, y=ty+4..40)
        c.vline(cx - 1, ty + 4, 40, yl[5])
        c.vline(cx, ty + 4, 40, ch[3])
        # Brass joint ring mid-shaft
        c.set(cx - 1, 35, wh[6]); c.set(cx, 35, yl[4])

        # Ceremonial golden spear/ball finial at top (y=ty..ty+4)
        c.set(cx - 1, ty, yl[5])
        c.set(cx - 1, ty + 1, wh[6]); c.set(cx, ty + 1, yl[4])
        c.rect(cx - 2, ty + 2, cx + 1, ty + 3, yl[4])
        c.set(cx - 2, ty + 2, yl[5]); c.set(cx - 1, ty + 2, wh[6])
        c.set(cx + 1, ty + 3, ch[2])
        c.hline(cx - 1, cx, ty + 4, ch[2])

    # --- Helper for draped ceremonial cloth silhouette around pole ---
    # Each banner hangs from y0 to y1, flaring slightly in lush vertical pleats
    def draw_banner_pleats(
        cx: int,
        y0: int,
        y1: int,
        ramp_main: list[tuple[int, int, int, int]],
        outline_col: tuple[int, int, int, int],
        fringe: bool = True,
    ) -> None:
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, (y1 - y0))
            # Natural indoor ceremonial drape width: narrow near top mount, fuller mid-bottom
            half_w = int(round(2.2 + 3.3 * (t ** 0.7)))
            x_left = cx - half_w
            x_right = cx + half_w
            for x in range(x_left, x_right + 1):
                if x == x_left or x == x_right:
                    c.set(x, y, outline_col)
                else:
                    # Rich vertical pleat wave shading
                    rel = x - cx
                    if rel in (-3, 0, 2):
                        col = ramp_main[5]
                    elif rel in (-4, -1, 1):
                        col = ramp_main[4]
                    elif rel in (-2, 3):
                        col = ramp_main[3]
                    else:
                        col = ramp_main[2]
                    # Top-left warm lighting bias
                    if y < y0 + 5 and rel <= 0 and col == ramp_main[4]:
                        col = ramp_main[5]
                    c.set(x, y, col)

        # Diagonal bottom ceremonial hemline + gold bullion fringe!
        if fringe:
            for dx in range(-5, 6):
                bx = cx + dx
                by = y1 + (abs(dx) % 2)
                c.set(bx, by, yl[4] if dx <= 0 else yl[3])
                if dx % 2 == 0:
                    c.set(bx, by + 1, yl[5] if dx < 0 else ch[3])

        # Golden tassel cords hanging near upper pole (y0+2..y0+10)
        c.vline(cx + 2, y0 + 1, y0 + 7, yl[4])
        c.rect(cx + 2, y0 + 8, cx + 3, y0 + 9, yl[5])

    # 1) LEFT BANNER: National Banner (Pearl-White Silk + Red/Blue Taegeuk & Trigrams)
    draw_banner_pleats(11, 9, 31, wh[1:7], cw[0], fringe=True)
    # Center circular red-over-blue Taegeuk emblem on draped folds (x=9..13, y=17..21)
    c.rect(9, 17, 12, 19, rd[3])
    c.set(10, 17, rd[4]); c.set(11, 18, rd[4])
    c.rect(9, 19, 12, 21, bl[3])
    c.set(9, 19, rd[3]); c.set(12, 19, bl[2])
    c.set(10, 20, bl[4])
    # Dark trigram bars on upper/lower folds
    c.set(8, 15, kr[2]); c.set(9, 14, kr[2])
    c.set(13, 15, kr[2]); c.set(13, 16, kr[2])
    c.set(8, 23, kr[2]); c.set(9, 24, kr[2])
    c.set(13, 23, kr[2])

    # 2) CENTER BANNER: Official Royal-Navy Agency / Police Crest Flag (taller, y=7..30)
    # Build custom 6-step royal navy/blue ramp for silk sheen
    agency_ramp = [nv[0], nv[1], nv[2], bl[2], bl[3], bl[4]]
    draw_banner_pleats(24, 7, 30, agency_ramp, nv[0], fringe=True)
    # Golden ceremonial Agency Shield, Laurel & Star Emblem (x=21..26, y=14..21)
    c.rect(22, 15, 25, 19, yl[4])
    c.hline(23, 24, 14, yl[5])
    c.set(23, 16, wh[6]); c.set(24, 16, yl[5])
    c.hline(23, 24, 20, yl[3])
    # Golden laurel wreath arcs left & right
    c.vline(21, 16, 19, yl[4])
    c.vline(26, 16, 19, yl[3])
    c.set(22, 21, yl[4]); c.set(25, 21, yl[3])
    # Horizontal gold honor stripe near bottom
    c.hline(20, 28, 27, yl[4])

    # 3) RIGHT BANNER: Municipal City Civic Teal-Emerald & White Emblem Banner (y=9..31)
    city_ramp = [tl[0], tl[1], tl[2], tl[3], tl[4], tl[5]]
    draw_banner_pleats(37, 9, 31, city_ramp, tl[0], fringe=True)
    # Crisp white & gold city emblem medallion (sun/river/leaf motif, x=35..39, y=16..21)
    c.rect(35, 17, 39, 20, wh[6])
    c.hline(36, 38, 16, wh[6])
    c.hline(36, 38, 21, cw[4])
    c.rect(36, 18, 38, 19, yl[4])
    c.set(37, 18, yl[5])
    # White diagonal civic sash band below emblem
    c.hline(33, 41, 25, wh[5])
    c.hline(33, 41, 26, tl[4])

    return c.save("mo2k-c11-flag-stand-3")


# ---------------------------------------------------------------------------
# 9. mo2k-c11-guard-dog-house (32x32, Class A)
# Heavy-duty navy-and-steel K9 police-dog ventilated transport kennel
# beside a leather leash and food bowl
# ---------------------------------------------------------------------------
def gen_guard_dog_house() -> Path:
    c = Canvas(32, 32)
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Ground contact shadows under kennel & bowl
    c.hline(3, 23, 29, asph[0])
    c.hline(4, 22, 30, asph[0])
    c.shadow_ellipse(27.0, 29.0, 4.0, 1.8, asph[0])

    # --- Strict Class A Heavy-Duty Navy & Steel K9 Transport Kennel (x=2..21, y=4..28) ---
    # Strictly vertical left/right walls x=2 and x=21 — ZERO trapezoid, ZERO protruding side walls!
    c.box_outline(2, 4, 21, 28, nv[0])

    # 1) 7px deep parallel rectangular 3/4 TOP DECK (y=4..10, x=2..21)
    c.rect(3, 5, 20, 10, nv[3])
    c.hline(3, 20, 5, nv[4])
    c.vline(3, 5, 10, nv[4])
    # Molded structural roof ribs on top deck
    for rx in (5, 8, 15, 18):
        c.vline(rx, 6, 9, nv[2])
        c.vline(rx + 1, 6, 9, nv[4])
    # Heavy recessed steel carry handle in center of roof deck (x=10..13, y=6..8)
    c.rect(10, 6, 13, 8, nv[1])
    c.hline(10, 13, 7, st[5])
    c.set(10, 8, st[3]); c.set(13, 8, st[3])

    # 2) 1px sharp front roof lip (y=11) + 1px overhang shadow (y=12)
    c.hline(3, 20, 11, nv[5])
    c.hline(3, 20, 12, nv[0])

    # 3) Front Vertical Face of K9 Kennel (y=13..27, x=3..20)
    c.rect(3, 13, 20, 27, nv[2])
    c.vline(3, 13, 27, nv[3])   # left front bevel catch-light
    c.vline(20, 13, 27, nv[1])  # right front shade

    # Heavy steel split-shell clamping rim & side latches across middle (y=19)
    c.hline(2, 21, 19, st[3])
    c.rect(2, 18, 3, 20, st[5])
    c.rect(20, 18, 21, 20, st[4])

    # Bold yellow-and-navy 'K-9' identification badge above gate (x=7..16, y=13..14)
    c.rect(7, 13, 16, 14, yl[4])
    c.hline(7, 16, 13, yl[5])
    # Dark micro-stencil 'K-9' pixels on yellow plate
    c.vline(8, 13, 14, nv[0]); c.set(9, 13, nv[0]); c.set(9, 14, nv[1])
    c.set(11, 14, nv[0])
    c.rect(13, 13, 14, 14, nv[0]); c.set(13, 14, yl[4])

    # Galvanized Steel Wire-Mesh Kennel Door Gate (x=5..18, y=15..26)
    c.box_outline(5, 15, 18, 26, st[2])
    # Dark shadowed kennel interior
    c.rect(6, 16, 17, 25, kr[0])
    # Cozy tan/cream orthopedic K9 cushion pad visible on kennel floor (y=24..25)
    c.hline(6, 17, 24, cr[4])
    c.hline(6, 17, 25, cr[2])

    # Crisp vertical steel cage bars across gate
    for gx in (7, 9, 11, 13, 15):
        c.vline(gx, 16, 25, st[5] if gx <= 11 else st[4])
    # Horizontal cross-wires on cage door
    c.hline(6, 17, 18, st[3])
    c.hline(6, 17, 22, st[3])
    # Bright outer steel gate frame highlight
    c.hline(5, 18, 15, cw[5])
    c.vline(5, 15, 26, cw[4])
    # Yellow/chrome spring-loaded security squeeze latch on gate (x=16..17, y=19..21)
    c.rect(16, 19, 17, 21, st[5])
    c.set(16, 20, yl[5])

    # Sturdy molded corner skid feet at bottom (y=27..28)
    c.rect(3, 27, 5, 28, kr[1])
    c.rect(18, 27, 20, 28, kr[1])

    # --- Companion Gear 1: Coiled Leather K9 Training Leash & Brass Hook (x=23..30, y=14..20) ---
    c.shadow_ellipse(26.5, 19.5, 3.5, 1.5, asph[0])
    # Coiled brown leather strap loop
    leash_outer = [(24, 15), (25, 14), (26, 14), (27, 14), (28, 15), (29, 16), (29, 17), (28, 18), (27, 19), (25, 19), (24, 18), (23, 17), (23, 16)]
    for lx, ly in leash_outer:
        c.set(lx, ly, cd[4] if ly <= 16 else wd[3])
    c.set(25, 15, cd[5]); c.set(26, 15, cd[5])
    c.set(24, 17, wd[1]); c.set(27, 17, wd[1]); c.set(26, 18, wd[2])
    # Gleaming brass trigger-snap clip resting at front-left of leash (x=22..24, y=19..20)
    c.set(23, 19, yl[5]); c.set(24, 19, yl[4]); c.set(22, 20, yl[3])

    # --- Companion Gear 2: Stainless-Steel Dog Food Bowl with Kibble (x=23..30, y=22..28) ---
    # Curved non-slip rubber base ring (y=28, x=24..29) + side tapers
    c.hline(24, 29, 28, kr[1])
    c.set(23, 27, kr[1]); c.set(30, 27, kr[0])
    # Curved metallic bowl wall (y=24..27)
    c.rect(23, 24, 30, 26, st[3])
    c.hline(24, 29, 27, st[3])
    c.rect(24, 25, 26, 27, cw[5])  # cylindrical left highlight
    c.vline(23, 24, 26, st[2])
    c.vline(30, 24, 26, st[1])
    c.set(29, 27, st[1])
    # Curved 3/4 elliptical bowl rim & kibble interior (y=22..25)
    c.hline(24, 29, 22, st[4])
    c.set(23, 23, cw[5]); c.set(30, 23, st[2])
    # Crunchy brown kibble filling inside bowl ellipse (x=24..29, y=23..24)
    c.rect(24, 23, 29, 24, wd[3])
    c.set(25, 23, cd[5]); c.set(27, 23, cd[4]); c.set(28, 24, wd[2]); c.set(26, 24, cd[5])
    # Curved bright front elliptical steel lip (y=24 at sides, y=25 across middle)
    c.set(23, 24, cw[5]); c.set(30, 24, st[4])
    c.hline(24, 28, 25, wh[6]); c.set(29, 25, cw[4])

    return c.save("mo2k-c11-guard-dog-house")


# ---------------------------------------------------------------------------
# 10. mo2k-c11-weather-aqi-kiosk (32x48, Class B)
# Modern civic plaza standing air-quality & weather LED totem glowing
# smiling green AQI icon and temperature readout
# ---------------------------------------------------------------------------
def gen_weather_aqi_kiosk() -> Path:
    c = Canvas(32, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    gr = R["green"]
    lw = R["lawn"]
    yl = R["yellow"]
    og = R["orange"]
    asph = R["asphalt"]

    # Ground contact shadow
    c.hline(5, 28, 46, asph[0])
    c.hline(6, 29, 47, asph[0])
    c.set(28, 45, asph[0])

    # --- Deeper Anchored Pedestal Plinth Base (x=4..27, y=41..45) ---
    c.box_outline(4, 41, 27, 45, st[0])
    # 2px 3/4 top plinth step (y=41..42)
    c.hline(5, 26, 41, st[4])
    c.hline(5, 26, 42, cw[5])  # front plinth edge highlight
    # 3px front heavy base skirt (y=43..45)
    c.rect(5, 43, 26, 44, st[2])
    c.rect(6, 43, 13, 44, st[3])
    c.set(6, 44, st[5]); c.set(25, 44, st[1])  # anchor bolt covers

    # --- Air-Quality Louvre Sampling Dome on Roof Apex (x=14..17, y=1..3) ---
    c.hline(14, 17, 1, cw[5])
    c.rect(14, 2, 17, 3, cw[3])
    c.set(15, 2, wh[6])
    c.vline(13, 2, 3, st[1]); c.vline(18, 2, 3, st[1])

    # --- Slim Class B Outdoor Digital Totem Monolith (x=6..25, y=4..40) ---
    # Strictly vertical outer aluminum columns x=6 and x=25!
    c.box_outline(6, 4, 25, 40, kr[0])

    # Class B Slim Top Cap (3px 3/4 top deck y=4..6 + 1px front bezel lip y=7)
    # Proportionate to a sleek modern 25cm-deep outdoor digital LED totem!
    c.rect(7, 4, 24, 6, st[4])
    c.hline(7, 20, 5, cw[4])
    # Embedded mini dark-blue solar strip on top cap (x=9..22, y=5)
    c.hline(9, 22, 5, gl[2])
    c.set(10, 5, gl[4]); c.set(16, 5, gl[4])
    c.hline(7, 24, 7, cw[5])  # sharp 1px upper anodized aluminum front edge

    # Outer dark-slate anodized aluminum body frame (x=7..24, y=8..40)
    c.rect(7, 8, 24, 40, kr[2])
    c.vline(7, 8, 40, st[4])   # sleek metallic left edge highlight
    c.vline(24, 8, 40, kr[1])  # right edge shade

    # Civic Blue Illuminated Header Strip (x=8..23, y=9..11)
    c.rect(8, 9, 23, 11, bl[3])
    c.hline(8, 23, 9, bl[4])
    # Crisp white micro-text 'AIR · WEATHER'
    for tx in (9, 11, 13, 16, 18, 20, 22):
        c.set(tx, 10, wh[6])

    # --- High-Contrast Dark OLED/LED Display Matrix (x=8..23, y=12..35) ---
    c.rect(8, 12, 23, 35, kr[0])
    c.hline(8, 23, 35, st[3])  # bottom screen bezel catch-light

    # Section 1 (y=13..23): Glowing Smiling Green AQI Face Icon!
    # Soft dark-emerald glow ring around face
    c.fill_ellipse(15.5, 18.0, 4.8, 4.6, gr[1])
    # Bright glowing emerald AQI circle (x=12..19, y=14..21)
    c.fill_ellipse(15.5, 18.0, 3.8, 3.8, gr[4])
    c.hline(14, 17, 15, gr[5])
    c.set(13, 16, gr[5]); c.set(14, 16, wh[6])  # lively LED glow highlight
    # Friendly smiling eyes & grin inside green circle
    c.set(14, 17, kr[0]); c.set(17, 17, kr[0])  # eyes
    c.set(13, 19, kr[0]); c.hline(14, 17, 20, kr[0]); c.set(18, 19, kr[0])  # big happy smile!
    # Tiny green 'GOOD' badge bars on right/bottom of face (y=23)
    c.hline(11, 20, 23, gr[5])
    c.set(11, 23, gr[3]); c.set(20, 23, gr[3])

    # Subtle divider line on LED matrix (y=25)
    c.hline(9, 22, 25, kr[2])

    # Section 2 (y=26..31): Weather Sun+Cloud Icon & Crisp '21°' Temperature Readout
    # Golden sun + white cloud icon on left (x=9..13, y=27..30)
    c.rect(10, 27, 11, 28, yl[5])
    c.set(9, 28, yl[4]); c.set(11, 26, yl[4])
    c.rect(10, 29, 13, 30, wh[6])
    c.set(11, 28, wh[6]); c.set(13, 30, cw[4])

    # Crisp 7-segment cyan-white LED digits '21°' on right (x=15..22, y=27..31)
    d_hi = wh[6]
    d_lo = gl[6]
    # '2' (x=15..17, y=27..31)
    c.hline(15, 17, 27, d_hi)
    c.set(17, 28, d_lo)
    c.hline(15, 17, 29, d_hi)
    c.set(15, 30, d_lo)
    c.hline(15, 17, 31, d_hi)
    # '1' (x=19, y=27..31)
    c.vline(19, 27, 31, d_hi)
    c.set(18, 28, d_lo)
    # '°' degree pixel ring (x=21..22, y=27..28)
    c.set(21, 27, gl[6]); c.set(22, 27, gl[5])
    c.set(21, 28, gl[5]); c.set(22, 28, gl[6])

    # Section 3 (y=33..34): 4-Band Color AQI Scale Bar (Blue / Green* / Yellow / Orange)
    c.rect(9, 33, 11, 34, bl[4])
    c.rect(13, 33, 15, 34, gr[5])
    c.set(14, 32, wh[6])  # active pointer triangle over Green!
    c.rect(17, 33, 19, 34, yl[4])
    c.rect(20, 33, 22, 34, og[4])

    # Lower Brushed-Steel Service Panel & Air Intake Louvers (x=8..23, y=36..39)
    c.hline(10, 21, 37, kr[0])
    c.hline(10, 21, 38, st[3])
    c.hline(10, 21, 39, kr[0])
    c.set(15, 38, bl[4]); c.set(16, 38, wh[6])  # tiny municipal emblem dot

    return c.save("mo2k-c11-weather-aqi-kiosk")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Generator
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c11-police-cone-sign", "2x3 (32x48)", "Class C", gen_police_cone_sign),
    ("mo2k-c11-cctv-pole-cam", "1x4 (16x64)", "Class C", gen_cctv_pole_cam),
    ("mo2k-c11-money-bag-brief", "2x1 (32x16)", "Class C", gen_money_bag_brief),
    ("mo2k-c11-crowd-barricade", "3x2 (48x32)", "Class C", gen_crowd_barricade),
    ("mo2k-c11-lost-bike-sign", "2x2 (32x32)", "Class A", gen_lost_bike_sign),
    ("mo2k-c11-civic-clock-plz", "1x4 (16x64)", "Class C", gen_civic_clock_plz),
    ("mo2k-c11-suggestion-box", "1x2 (16x32)", "Class A", gen_suggestion_box),
    ("mo2k-c11-flag-stand-3", "3x3 (48x48)", "Class C", gen_flag_stand_3),
    ("mo2k-c11-guard-dog-house", "2x2 (32x32)", "Class A", gen_guard_dog_house),
    ("mo2k-c11-weather-aqi-kiosk", "2x3 (32x48)", "Class B", gen_weather_aqi_kiosk),
]


def build_preview_4x(paths: list[tuple[str, str, str, Path]]) -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 330
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 30, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b10 (Civic Symbols, Security, Guidance & Props) | 4x QA Sheet | fable-city 100% locked",
        fill=(238, 242, 242, 255),
        font=font,
    )

    badge_colors = {
        "Class A": (60, 152, 88, 255),
        "Class B": (68, 112, 176, 255),
        "Class C": (208, 122, 44, 255),
    }

    for idx, (sid, dim_label, fclass, png_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        # Card background
        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 44, 58, 255), outline=(84, 88, 108, 255))

        # Badge & labels
        bcol = badge_colors.get(fclass, (100, 100, 120, 255))
        draw.rectangle([cx0 + 8, cy0 + 8, cx0 + 64, cy0 + 24], fill=bcol)
        draw.text((cx0 + 13, cy0 + 11), fclass, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 72, cy0 + 11), dim_label, fill=(196, 202, 214, 255), font=font)
        short_id = sid.replace("mo2k-c11-", "")
        draw.text((cx0 + 8, cy0 + 29), short_id, fill=(242, 238, 234, 255), font=font)

        # Checkerboard + 16px*4 tile grid stage for 4x sprite
        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.width * scale, sp.height * scale
        sx0 = cx0 + (cell_w - 10 - sw) // 2
        sy0 = cy0 + 54 + (256 - sh) // 2

        for gy in range(0, sh, 8):
            for gx in range(0, sw, 8):
                chk = (58, 60, 76, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (50, 52, 66, 255)
                draw.rectangle([sx0 + gx, sy0 + gy, sx0 + gx + 7, sy0 + gy + 7], fill=chk)

        # Tile boundary grid lines (every 64px = 16px * 4)
        for tx in range(0, sw + 1, 16 * scale):
            draw.line([(sx0 + tx, sy0), (sx0 + tx, sy0 + sh)], fill=(96, 102, 124, 255))
        for ty in range(0, sh + 1, 16 * scale):
            draw.line([(sx0, sy0 + ty), (sx0 + sw, sy0 + ty)], fill=(96, 102, 124, 255))

        up = sp.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx0, sy0))

        # 1x actual size preview in bottom-right corner of card
        draw.rectangle([cx1 - sp.width - 12, cy1 - sp.height - 12, cx1 - 6, cy1 - 6], fill=(56, 58, 72, 255))
        sheet.alpha_composite(sp, (cx1 - sp.width - 9, cy1 - sp.height - 9))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, str, Path]] = []
    for sid, dim_label, fclass, fn in ITEMS:
        out_path = fn()
        generated.append((sid, dim_label, fclass, out_path))
        print(f"Generated {out_path.name} ({dim_label}, {fclass})")
    preview = build_preview_4x(generated)
    print(f"Generated 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
