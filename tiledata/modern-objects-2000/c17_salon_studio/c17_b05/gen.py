#!/usr/bin/env python3
"""1-Pass Blank-Slate Pixel Art Generator for Modern Objects 2000 — Batch c17_b05.

Category: c17_salon_studio / c17_b05 (방송국 뉴스스튜디오·라디오·유튜브 1인방송 10종)
Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
Perspective: Form-Class A/B/C 3/4 orthographic physical-depth rules (SKILL.md 2026-12-07 v2).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.1, rx)
                ny = (y - cy) / max(0.1, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c17-news-anchor-desk (5x2 = 80x32, Class A)
# Broadcast TV newsroom curved glass-and-navy illuminated anchor desk
# ---------------------------------------------------------------------------
def gen_news_anchor_desk() -> tuple[str, str, int, int, Path]:
    c = Canvas(5, 2)
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    asp = R["asphalt"]
    yel = R["yellow"]

    def bow(x: int) -> int:
        # Subtle curved front lip step: 0 at outer wings, +1 mid wings, +2 center
        if 24 <= x <= 55:
            return 2
        if 12 <= x <= 67:
            return 1
        return 0

    # Ground contact shadow (shifted down-right, opaque binary alpha)
    for x in range(4, 78):
        b = bow(min(x, 75))
        c.hline(x, x, 28 + b, asp[0])
        if 29 + b < 32:
            c.p(x, 29 + b, asp[1])

    # Vertical outer side pillars remain strictly vertical (x=3..76)
    for x in range(3, 77):
        b = bow(x)
        top_y = 5 + (1 if b == 2 else 0)
        lip_y = 13 + b
        bot_y = 27 + b

        # Class A deep glass-and-navy 3/4 horizontal tabletop (8-9px deep)
        c.p(x, top_y, nav[0])
        c.p(x, top_y + 1, gls[5] if x < 55 else gls[4])
        for y in range(top_y + 2, lip_y - 1):
            band = (x + y * 2) % 13
            if band in (0, 1):
                col = gls[6]
            elif band in (2, 3, 4):
                col = gls[5]
            else:
                col = gls[4] if x < 50 else gls[3]
            c.p(x, y, col)
        # Bright frosted glass front lip + glowing cyan LED strip + 1px under-eave shadow
        c.p(x, lip_y - 1, cwh[5] if 14 <= x <= 65 else gls[5])
        c.p(x, lip_y, gls[6] if (x % 2 == 0 or 20 <= x <= 59) else tel[5])
        c.p(x, lip_y + 1, nav[0])

        # Vertical front fascia (navy architectural panels + brushed steel kickplate)
        for y in range(lip_y + 2, bot_y):
            if x < 28:
                fcol = nav[3] if y < lip_y + 6 else nav[2]
            elif x < 56:
                fcol = nav[2]
            else:
                fcol = nav[1]
            c.p(x, y, fcol)
        c.p(x, bot_y - 1, stl[4] if x < 45 else stl[3])
        c.p(x, bot_y, kur[0])

    # Strict vertical left/right outer cheek trims (no trapezoid/iso!)
    c.vline(3, 5, 27, nav[0])
    c.vline(4, 6, 26, stl[4])
    c.vline(5, 6, 26, stl[2])
    c.vline(74, 6, 26, stl[3])
    c.vline(75, 6, 26, stl[1])
    c.vline(76, 5, 27, nav[0])

    # Intermediate vertical brushed-steel pilasters dividing wing & center fascia
    for px in (22, 56):
        b = bow(px)
        c.vline(px, 15 + b, 26 + b, stl[4])
        c.vline(px + 1, 15 + b, 26 + b, stl[2])

    # Wing panels: twin glowing cyan horizontal LED light bars
    for x in range(7, 21):
        b = bow(x)
        c.p(x, 18 + b, gls[6])
        c.p(x, 19 + b, tel[4])
        c.p(x, 22 + b, gls[5])
        c.p(x, 23 + b, gls[3])
    for x in range(59, 73):
        b = bow(x)
        c.p(x, 18 + b, gls[5])
        c.p(x, 19 + b, tel[3])
        c.p(x, 22 + b, gls[4])
        c.p(x, 23 + b, gls[2])

    # Center backlit glass newsroom emblem fascia (x=25..54, y=18..27)
    c.box(25, 18, 54, 27, gls[1], gls[5])
    c.hline(26, 53, 19, gls[2])
    # Illuminated Broadcast World-Globe Emblem on left of 'NEWS' (x=27..32, y=20..24)
    c.rect(28, 20, 31, 24, gls[4])
    c.rect(27, 21, 32, 23, gls[4])
    c.hline(27, 32, 22, gls[6])  # equator
    c.vline(29, 20, 24, gls[6])  # meridian
    c.p(28, 21, wht[6])
    c.p(31, 23, tel[5])
    c.p(33, 20, red[4])  # LIVE status indicator dot

    # Crisp white "NEWS" pixel lettering (x=35..52, y=20..24)
    c.vline(35, 20, 24, wht[6])
    c.p(36, 21, wht[6])
    c.p(37, 22, wht[6])
    c.vline(38, 20, 24, wht[6])

    c.vline(40, 20, 24, wht[6])
    c.hline(40, 42, 20, wht[6])
    c.hline(40, 41, 22, wht[6])
    c.hline(40, 42, 24, wht[6])

    c.vline(44, 20, 24, wht[6])
    c.p(45, 23, wht[6])
    c.vline(46, 21, 23, wht[6])
    c.p(47, 23, wht[6])
    c.vline(48, 20, 24, wht[6])

    c.hline(50, 52, 20, wht[6])
    c.p(50, 21, wht[6])
    c.hline(50, 52, 22, wht[6])
    c.p(52, 23, wht[6])
    c.hline(50, 52, 24, wht[6])

    # Glowing lower ticker line
    for tx in range(27, 53):
        c.p(tx, 26, gls[6] if tx % 3 != 0 else tel[4])

    # Dark navy leatherette blotter pads inset on tabletop for two anchors
    c.box(14, 8, 34, 12, nav[2], nav[0])
    c.box(45, 8, 65, 12, nav[2], nav[0])

    # Twin Anchor Laptops (angled brushed-silver lids facing anchors, y=3..10)
    for lx in (16, 53):
        c.rect(lx, 9, lx + 8, 10, kur[2])
        c.hline(lx + 1, lx + 7, 9, kur[4])
        c.box(lx, 3, lx + 8, 8, stl[4], kur[1])
        c.hline(lx + 1, lx + 7, 3, stl[6])
        c.hline(lx + 1, lx + 7, 4, stl[5])
        c.vline(lx + 1, 4, 7, stl[5])
        c.p(lx + 4, 5, wht[6])
        c.p(lx + 4, 6, gls[6])

    # Printed Cue Scripts & Highlighter Pens beside laptops
    c.rect(27, 7, 33, 11, wht[6])
    c.hline(27, 33, 11, cwh[3])
    c.hline(28, 32, 8, red[3])
    c.hline(28, 31, 9, stl[3])
    c.hline(28, 32, 10, stl[3])

    c.rect(46, 7, 51, 11, wht[6])
    c.hline(46, 51, 11, cwh[3])
    c.hline(47, 50, 8, yel[4])
    c.hline(47, 50, 9, stl[3])
    c.hline(47, 49, 10, stl[3])

    # Clear glass water tumbler on right wing & ceramic mug on left wing
    c.rect(67, 6, 69, 10, gls[5])
    c.vline(67, 6, 9, wht[6])
    c.hline(67, 69, 10, gls[2])

    c.rect(9, 7, 11, 10, wht[5])
    c.p(10, 7, nav[2])
    c.p(8, 8, wht[4])
    c.p(8, 9, wht[4])

    # Twin Sleek Gooseneck Desk Microphones (x=36..38 and x=41..43)
    for mx, dir_x in ((37, -1), (42, 1)):
        c.rect(mx - 1, 11, mx + 1, 12, kur[1])
        c.p(mx, 11, stl[4])
        c.vline(mx, 7, 10, kur[2])
        c.p(mx + dir_x, 6, kur[3])
        c.rect(mx + dir_x - 1, 4, mx + dir_x, 5, kur[1])
        c.p(mx + dir_x - 1, 4, kur[4])
        c.p(mx, 10, red[4])

    return ("mo2k-c17-news-anchor-desk", "A", 5, 2, c.save("mo2k-c17-news-anchor-desk"))


# ---------------------------------------------------------------------------
# 2. mo2k-c17-broadcast-cam-pd (2x3 = 32x48, Class C)
# Heavy wheeled studio TV broadcast pedestal camera & glass teleprompter
# ---------------------------------------------------------------------------
def gen_broadcast_cam_pd() -> tuple[str, str, int, int, Path]:
    c = Canvas(2, 3)
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    red = R["red"]
    wht = R["white"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow under triangular dolly base
    c.ellipse(16, 44, 12, 3, asp[0])
    c.hline(6, 26, 46, asp[1])

    # Rear dolly leg + caster (higher & darker for 3/4 depth)
    c.rect(14, 36, 17, 39, kur[1])
    c.rect(14, 39, 17, 40, asp[0])

    # Heavy 3-point triangular pedestal dolly base (y=38..44)
    for y in range(39, 44):
        span = 4 + (y - 38) * 2
        c.hline(16 - span, 15 + span, y, kur[2] if y < 42 else kur[1])
    c.line(7, 41, 15, 38, stl[3])
    c.line(24, 41, 16, 38, kur[4])
    c.hline(8, 23, 41, kur[4])
    c.hline(6, 25, 43, red[2])  # red studio cable-guard skirt trim

    # Left & Right front caster wheels (lower & brighter)
    for wx in (6, 23):
        c.rect(wx, 41, wx + 2, 43, stl[4])
        c.rect(wx, 43, wx + 2, 45, asp[0])
        c.p(wx + 1, 44, stl[3])

    # Pneumatic hydraulic central pedestal column (x=13..18, y=24..40)
    for y in range(24, 41):
        c.p(13, y, kur[0])
        c.p(14, y, kur[3])
        c.p(15, y, stl[4] if y < 32 else kur[4])
        c.p(16, y, kur[3])
        c.p(17, y, kur[2])
        c.p(18, y, kur[0])
    c.hline(12, 19, 33, stl[3])
    c.hline(12, 19, 34, kur[1])

    # Horizontal circular pedestal steering wheel ring (3/4 ellipse torus at y=27..31)
    for angle_x in range(8, 24):
        c.p(angle_x, 28 if 10 <= angle_x <= 21 else 29, kur[4])
        c.p(angle_x, 30 if 10 <= angle_x <= 21 else 29, kur[1])
    c.hline(10, 21, 27, kur[5])
    c.hline(10, 21, 31, kur[1])
    c.hline(11, 20, 28, kur[2])
    c.hline(11, 20, 30, kur[3])
    c.hline(9, 13, 29, stl[4])
    c.hline(18, 22, 29, stl[3])

    # Fluid head & Studio Broadcast Camera Chassis (y=5..24)
    c.box(12, 21, 19, 24, kur[2], kur[0])
    c.box(9, 6, 22, 17, kur[2], kur[0])
    c.rect(10, 7, 21, 10, kur[4])  # 4px 3/4 top plate
    c.hline(10, 21, 7, stl[4])
    c.box(11, 4, 20, 7, kur[3], kur[0])
    c.hline(12, 19, 5, stl[4])
    c.rect(21, 11, 22, 14, blu[3])

    # Blazing Red "ON-AIR" Tally Light Module perched on top (x=12..19, y=1..4)
    c.box(12, 1, 19, 4, kur[0], kur[0])
    c.rect(13, 2, 18, 3, red[4])
    c.hline(14, 17, 2, red[5])
    c.p(15, 2, wht[6])

    # Large Broadcast Teleprompter Sun-Hood + 45-deg Beam-Splitter Glass (x=7..24, y=10..23)
    c.box(7, 10, 24, 13, kur[3], kur[0])
    c.hline(8, 23, 11, kur[4])
    c.box(7, 13, 24, 22, kur[0], kur[0])
    c.vline(8, 14, 21, kur[1])
    c.vline(23, 14, 21, kur[1])
    c.rect(9, 14, 22, 20, gls[2])
    c.line(9, 14, 22, 14, gls[5])
    # Big broadcast zoom lens element gleaming darkly behind glass
    c.ellipse(15.5, 17.5, 3.2, 2.6, gls[0])
    c.ellipse(15.5, 17.5, 2.0, 1.6, blu[2])
    c.p(14, 16, gls[6])
    # Reflected scrolling teleprompter cue text lines on the angled glass
    c.hline(10, 19, 15, gls[6])
    c.hline(11, 21, 17, wht[6])
    c.hline(10, 17, 19, gls[5])

    # Lower horizontal prompter LCD monitor tray projecting forward under hood (y=22..25)
    c.box(8, 22, 23, 25, kur[2], kur[0])
    c.rect(10, 22, 21, 23, gls[5])
    c.hline(11, 19, 22, wht[6])

    # Twin gleaming chrome pan-bar operator handles visibly attached to sides
    c.line(6, 19, 3, 16, stl[5])
    c.line(6, 20, 3, 17, kur[2])
    c.rect(2, 15, 4, 17, kur[1])
    c.p(3, 15, red[4])  # red record/zoom thumb switch
    c.line(25, 19, 28, 16, stl[4])
    c.line(25, 20, 28, 17, kur[2])
    c.rect(27, 15, 29, 17, kur[1])
    c.p(28, 15, stl[4])

    return ("mo2k-c17-broadcast-cam-pd", "C", 2, 3, c.save("mo2k-c17-broadcast-cam-pd"))


# ---------------------------------------------------------------------------
# 3. mo2k-c17-radio-dj-desk (4x2 = 64x32, Class A)
# Broadcast radio studio oval-cornered oak table, fader bay & dual boom mics
# ---------------------------------------------------------------------------
def gen_radio_dj_desk() -> tuple[str, str, int, int, Path]:
    c = Canvas(4, 2)
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    grn = R["green"]
    yel = R["yellow"]
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 29, 59, 30, asp[0])
    c.hline(8, 58, 31, asp[1])

    # Lower studio base pedestals & recessed slatted walnut acoustic modesty bay (y=18..29)
    c.box(6, 18, 18, 29, kur[2], kur[0])
    c.vline(7, 19, 28, kur[3])
    c.vline(8, 19, 28, stl[3])
    c.hline(7, 17, 28, stl[3])

    c.box(45, 18, 57, 29, kur[2], kur[0])
    c.vline(46, 19, 28, kur[3])
    c.vline(55, 19, 28, kur[1])
    c.hline(46, 56, 28, stl[2])

    # Clean architectural vertical walnut slats across center recess + brushed steel kickplate
    c.box(18, 18, 45, 28, wod[0], kur[0])
    for sx in range(20, 44, 2):
        c.vline(sx, 19, 26, ced[3] if sx < 32 else wod[3])
    c.hline(19, 44, 27, stl[3])
    # Sleek cyan/blue FM studio accent bar under overhang
    c.hline(23, 40, 19, gls[5])

    # Class A Rounded-Corner Oak Broadcast Tabletop (y=7..17, 11px deep!)
    for y in range(7, 18):
        inset = 0
        if y in (7, 17):
            inset = 3
        elif y in (8, 16):
            inset = 1
        x0, x1 = 3 + inset, 60 - inset
        if y == 7:
            c.hline(x0, x1, y, wod[0])
        elif y <= 14:
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    c.p(x, y, wod[1])
                else:
                    grain = ((x // 4) + y) % 5
                    if y == 8:
                        col = ced[5]
                    elif grain == 0:
                        col = ced[5] if x < 42 else ced[4]
                    elif grain == 3:
                        col = flw[3]
                    else:
                        col = ced[4] if x < 44 else ced[3]
                    c.p(x, y, col)
        elif y == 15:
            c.hline(x0, x1, y, ced[6])
            c.p(x0, y, wod[1])
            c.p(x1, y, wod[1])
        elif y == 16:
            c.hline(x0, x1, y, kur[3])
            c.p(x0, y, kur[0])
            c.p(x1, y, kur[0])
        elif y == 17:
            c.hline(x0, x1, y, kur[0])

    # Eave shadow directly beneath table overhang
    c.hline(7, 56, 18, kur[0])

    # Classic Glowing Crimson Desktop Cue Beacon perched at rear-center of desk (x=29..34, y=4..7)
    c.box(29, 4, 34, 7, kur[1], kur[0])
    c.rect(30, 5, 33, 6, red[4])
    c.p(31, 5, wht[6])
    c.p(32, 5, red[5])

    # Inset Central Broadcast Fader Mixing Console Bay (x=22..41, y=8..15)
    c.box(22, 8, 41, 15, kur[1], kur[0])
    c.hline(23, 40, 9, kur[2])
    c.hline(24, 29, 9, grn[4])
    c.p(30, 9, yel[4])
    c.p(31, 9, red[4])
    c.hline(33, 37, 9, grn[4])
    c.p(38, 9, yel[4])
    fader_pos = [
        (24, 12, wht[6]),
        (27, 11, wht[6]),
        (30, 13, yel[4]),
        (33, 11, blu[4]),
        (36, 12, red[4]),
        (39, 11, red[4]),
    ]
    for fx, fy, fcol in fader_pos:
        c.vline(fx, 10, 14, kur[0])
        c.p(fx, fy, fcol)

    # Left Tabletop Props: Radio Cue Sheet + Cream Mug (x=10..20, y=10..14)
    c.rect(11, 10, 17, 14, wht[6])
    c.hline(12, 16, 11, blu[3])
    c.hline(12, 15, 12, stl[3])
    c.hline(12, 16, 13, stl[3])
    c.rect(19, 11, 20, 13, crm[5])
    c.p(19, 11, wod[2])

    # Right Tabletop Props: Crisp Studio Monitoring Headphones (x=45..53, y=10..14)
    c.hline(47, 51, 10, kur[1])
    c.hline(48, 50, 10, stl[5])  # metallic headband arch
    c.p(46, 11, kur[2])
    c.p(52, 11, kur[2])
    c.box(45, 11, 47, 14, kur[2], kur[0])  # left padded earcup
    c.p(46, 12, stl[5])
    c.box(51, 11, 53, 14, kur[2], kur[0])  # right padded earcup
    c.p(52, 12, stl[5])
    c.p(43, 13, kur[0])
    c.p(44, 14, kur[0])

    # Dual Articulated Scissor Boom Condenser Mics + Bright Red Pop Filters
    # Left boom arm
    c.rect(5, 9, 7, 11, kur[1])
    c.p(6, 9, stl[4])
    c.line(6, 9, 10, 2, kur[1])
    c.line(7, 9, 11, 2, stl[3])
    c.rect(10, 1, 11, 2, kur[2])
    c.p(10, 1, stl[5])
    c.line(11, 2, 17, 5, stl[4])
    c.line(11, 3, 16, 6, kur[1])
    c.rect(16, 5, 18, 9, stl[5])
    c.vline(18, 5, 9, stl[2])
    c.box(18, 6, 21, 9, red[3], red[1])
    c.p(19, 7, red[5])
    c.p(20, 7, red[4])

    # Right boom arm
    c.rect(56, 9, 58, 11, kur[1])
    c.p(57, 9, stl[4])
    c.line(57, 9, 53, 2, kur[1])
    c.line(56, 9, 52, 2, stl[3])
    c.rect(52, 1, 53, 2, kur[2])
    c.p(52, 1, stl[5])
    c.line(52, 2, 46, 5, stl[4])
    c.line(52, 3, 47, 6, kur[1])
    c.rect(45, 5, 47, 9, stl[5])
    c.vline(45, 5, 9, stl[3])
    c.box(42, 6, 45, 9, red[3], red[1])
    c.p(43, 7, red[5])
    c.p(44, 7, red[4])

    return ("mo2k-c17-radio-dj-desk", "A", 4, 2, c.save("mo2k-c17-radio-dj-desk"))


# ---------------------------------------------------------------------------
# 4. mo2k-c17-onair-sign-wall (2x1 = 32x16, Class B)
# Illuminated broadcast studio crimson 'ON AIR' metal lightbox wall sign
# ---------------------------------------------------------------------------
def gen_onair_sign_wall() -> tuple[str, str, int, int, Path]:
    c = Canvas(2, 1)
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    aka = R["aka"]
    wht = R["white"]

    # Top wall-mount tabs & power conduit stub
    c.rect(7, 1, 8, 2, stl[3])
    c.rect(23, 1, 24, 2, stl[3])
    c.rect(15, 0, 16, 1, kur[2])

    # Class B slim 3/4 metal lightbox top plane (3px: y=1..3) with brushed metallic sheen
    c.hline(3, 28, 1, kur[0])
    for x in range(2, 30):
        c.p(x, 2, stl[5] if x < 18 else stl[4])
        c.p(x, 3, stl[4] if x < 16 else stl[3])
    c.p(2, 2, kur[1])
    c.p(29, 2, kur[1])

    # Outer metal front bezel frame (x=2..29, y=4..13)
    c.box(2, 4, 29, 13, kur[1], kur[0])
    c.hline(3, 28, 4, stl[4])
    c.vline(3, 4, 12, stl[3])
    c.vline(28, 4, 12, stl[1])
    for sx, sy in ((3, 4), (28, 4), (3, 12), (28, 12)):
        c.p(sx, sy, stl[5])

    # Glowing Crimson Acrylic Diffuser Face (x=4..27, y=5..12)
    c.rect(4, 5, 27, 11, red[3])
    c.hline(4, 27, 5, red[4])
    c.hline(4, 27, 11, red[2])
    c.vline(4, 5, 11, red[2])
    c.vline(27, 5, 11, red[1])
    c.rect(6, 6, 25, 10, red[4])

    # Razor-crisp 5px-tall 'ON AIR' pixel lettering in warm white (y=6..10)
    # O (x=6..8)
    c.rect(6, 6, 8, 10, wht[6])
    c.vline(7, 7, 9, red[4])
    c.p(6, 6, red[5])
    c.p(8, 6, red[5])
    c.p(6, 10, red[5])
    c.p(8, 10, red[5])

    # N (x=10..13)
    c.vline(10, 6, 10, wht[6])
    c.p(11, 7, wht[6])
    c.p(12, 8, wht[6])
    c.p(12, 9, wht[6])
    c.vline(13, 6, 10, wht[6])

    # 2px word gap at x=14..15
    c.vline(14, 6, 10, red[3])
    c.vline(15, 6, 10, red[3])

    # A (x=16..18)
    c.p(17, 6, wht[6])
    c.p(16, 7, wht[6])
    c.p(18, 7, wht[6])
    c.hline(16, 18, 8, wht[6])
    c.vline(16, 9, 10, wht[6])
    c.vline(18, 9, 10, wht[6])

    # I (x=20)
    c.vline(20, 6, 10, wht[6])

    # R (x=22..25)
    c.vline(22, 6, 10, wht[6])
    c.hline(22, 24, 6, wht[6])
    c.p(25, 7, wht[6])
    c.hline(22, 24, 8, wht[6])
    c.p(24, 9, wht[6])
    c.p(25, 10, wht[6])

    # Crimson ambient wall cast glow beneath sign (y=14..15)
    c.hline(4, 27, 14, aka[2])
    c.hline(7, 24, 15, red[0])

    return ("mo2k-c17-onair-sign-wall", "B", 2, 1, c.save("mo2k-c17-onair-sign-wall"))


# ---------------------------------------------------------------------------
# 5. mo2k-c17-switcher-control (4x3 = 64x48, Class A)
# TV production control-room console with rainbow switcher & 6-grid multiview
# ---------------------------------------------------------------------------
def gen_switcher_control() -> tuple[str, str, int, int, Path]:
    c = Canvas(4, 3)
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    pnk = R["pink"]
    wht = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 61, 46, asp[0])
    c.hline(5, 60, 47, asp[1])

    # 1. Upper 6-Grid Multiview Monitor Wall Bridge (x=4..59, y=1..20)
    c.hline(5, 58, 1, kur[0])
    c.hline(4, 59, 2, stl[4])
    c.box(4, 3, 59, 20, kur[1], kur[0])
    c.rect(11, 20, 14, 22, kur[2])
    c.vline(12, 20, 22, stl[3])
    c.rect(49, 20, 52, 22, kur[2])
    c.vline(50, 20, 22, stl[3])

    # (0,0) PVW Green Tally: News Studio Medium Shot
    c.box(6, 4, 21, 10, nav[1], grn[3])
    c.rect(12, 5, 15, 7, crm[4])
    c.rect(10, 8, 17, 9, blu[3])
    c.hline(8, 19, 9, gls[5])
    c.hline(11, 16, 11, grn[4])

    # (1,0) PGM Red Tally: Live Dual-Anchor Main Feed
    c.box(24, 4, 39, 10, nav[2], red[4])
    c.rect(25, 5, 27, 6, red[4])
    c.rect(28, 6, 30, 8, crm[5])
    c.rect(33, 6, 35, 8, crm[5])
    c.hline(26, 37, 9, gls[6])
    c.hline(28, 35, 11, red[5])

    # (2,0) CAM 3: Weather / World Map Feed
    c.box(42, 4, 57, 10, blu[1], kur[3])
    c.rect(44, 5, 49, 8, grn[3])
    c.rect(51, 6, 55, 9, grn[4])
    c.rect(53, 5, 54, 6, yel[4])
    c.hline(47, 52, 11, yel[4])

    # (0,1) CAM 4: Outdoor Remote Reporter Feed
    c.box(6, 12, 21, 18, gls[4], kur[3])
    c.rect(7, 15, 20, 17, stl[2])
    c.rect(13, 14, 15, 17, red[3])
    c.p(14, 13, crm[5])
    c.hline(11, 16, 19, grn[3])

    # (1,1) GFX: Classic SMPTE Broadcast Color Bars
    c.box(24, 12, 39, 18, kur[0], kur[3])
    bars = [wht[5], yel[4], gls[5], grn[4], pnk[4], red[4], blu[3]]
    for bi, bcol in enumerate(bars):
        bx = 25 + bi * 2
        c.rect(bx, 13, bx + 1, 17, bcol)
    c.hline(29, 34, 19, stl[3])

    # (2,1) AUDIO / TIMECODE Scope Monitor
    c.box(42, 12, 57, 18, kur[0], kur[3])
    for mx, mh in ((44, 4), (46, 5), (48, 3), (50, 4)):
        for my in range(17, 17 - mh, -1):
            mcol = red[4] if my == 13 else (yel[4] if my == 14 else grn[4])
            c.p(mx, my, mcol)
    c.hline(52, 56, 14, red[4])
    c.hline(52, 55, 16, gls[5])
    c.hline(47, 52, 19, stl[3])

    # 2. Lower Class A Broadcast Control Console Desk (x=2..61, y=22..45)
    c.box(2, 22, 5, 45, wod[3], wod[0])
    c.hline(3, 4, 23, ced[5])
    c.vline(3, 23, 44, ced[4])

    c.box(58, 22, 61, 45, wod[2], wod[0])
    c.hline(59, 60, 23, ced[4])
    c.vline(59, 23, 44, wod[3])

    # Deep Class A 3/4 Console Top Surface (y=22..33, 12px deep!)
    c.rect(6, 22, 57, 23, kur[4])
    c.hline(6, 57, 22, kur[0])
    c.rect(6, 24, 57, 31, kur[2])
    c.hline(6, 57, 32, kur[4])
    c.hline(6, 57, 33, kur[1])
    c.hline(6, 57, 34, kur[0])

    # Recessed Rainbow-Lit Live Video Switcher Panel (x=14..50, y=24..31)
    c.box(14, 24, 50, 31, kur[0], kur[1])
    row_palettes = [
        [gls[5], pnk[4], blu[4], yel[4], org[4], gls[6], wht[5], pnk[4], tel[4], blu[4], yel[4], wht[6]],
        [red[4], red[4], wht[5], red[5], red[3], wht[5], red[4], org[4], red[4], wht[5], red[3], red[4]],
        [grn[4], grn[4], yel[4], grn[5], wht[5], grn[4], grn[3], yel[4], grn[4], grn[5], wht[5], grn[4]],
    ]
    for ry, rcols in zip((25, 27, 29), row_palettes):
        for bi, bcol in enumerate(rcols):
            bx = 16 + bi * 2
            c.p(bx, ry, bcol)

    # Metallic T-Bar Transition Fader (x=42..45, y=25..30) & DVE Joystick (x=47..49)
    c.rect(42, 25, 45, 30, kur[1])
    c.vline(43, 25, 30, stl[2])
    c.vline(45, 25, 30, red[4])
    c.hline(42, 45, 27, stl[6])
    c.p(43, 28, stl[4])
    c.rect(47, 27, 49, 29, stl[3])
    c.p(48, 26, stl[6])

    # Left Console Section: Aux Touch Vectorscope Panel & Gooseneck Talkback Mic (x=7..12)
    c.box(7, 26, 12, 30, gls[1], kur[0])
    c.hline(8, 11, 27, gls[5])
    c.p(9, 28, grn[4])
    c.p(10, 28, tel[5])
    c.p(11, 29, yel[4])
    # Gooseneck intercom talkback mic
    c.rect(9, 24, 10, 25, kur[1])
    c.vline(9, 21, 24, stl[3])
    c.p(10, 21, stl[5])

    # Right Console Section: Master Monitor Knob & Talkback Keys (x=52..56)
    c.rect(52, 25, 55, 27, kur[0])
    c.p(53, 26, grn[4])
    c.p(54, 26, red[4])
    c.rect(53, 28, 55, 30, stl[5])

    # 3. Under-Desk 19-Inch Technical Equipment Rack Bays (y=35..45)
    c.rect(6, 35, 57, 45, kur[1])
    for rx0, rx1 in ((7, 21), (23, 40), (42, 56)):
        c.box(rx0, 35, rx1, 44, kur[0], kur[2])
        c.hline(rx0 + 1, rx1 - 1, 37, stl[2])
        c.hline(rx0 + 1, rx1 - 1, 40, kur[2])
        c.hline(rx0 + 1, rx1 - 1, 42, stl[1])
        c.p(rx0 + 2, 36, grn[4])
        c.p(rx0 + 4, 36, yel[4])
        c.p(rx1 - 2, 39, red[4])
    c.hline(26, 32, 36, red[4])
    for px in range(25, 39, 2):
        c.p(px, 41, stl[4])

    return ("mo2k-c17-switcher-control", "A", 4, 3, c.save("mo2k-c17-switcher-control"))


# ---------------------------------------------------------------------------
# 6. mo2k-c17-streamer-setup (3x2 = 48x32, Class A)
# RGB-lit creator livestreaming desk, dual monitors, key-light, mic, stream-deck
# ---------------------------------------------------------------------------
def gen_streamer_setup() -> tuple[str, str, int, int, Path]:
    c = Canvas(3, 2)
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    pnk = R["pink"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow under legs & PC tower
    c.rect(4, 29, 10, 30, asp[0])
    c.rect(32, 29, 45, 30, asp[0])
    c.hline(10, 32, 29, asp[1])

    # Under-desk left leg + open kneehole rear cable tray + right RGB Glass PC Tower (y=20..29)
    c.rect(8, 21, 31, 24, kur[0])
    c.hline(9, 30, 23, pnk[2])
    c.box(4, 20, 7, 29, kur[2], kur[0])
    c.vline(5, 21, 28, kur[3])

    # Right Tempered-Glass RGB Streaming PC Tower (x=32..43, y=20..29)
    c.box(32, 20, 43, 29, kur[1], kur[0])
    c.rect(34, 21, 41, 27, nav[0])
    c.hline(35, 38, 22, pnk[4])
    for fy, col_a, col_b in ((24, tel[5], blu[4]), (27, pnk[4], gls[5])):
        c.p(39, fy - 1, col_a)
        c.p(40, fy - 1, col_b)
        c.p(39, fy, col_b)
        c.p(40, fy, col_a)
    c.vline(35, 24, 27, gls[4])

    # Class A Creator Streaming Desk Surface (x=2..45, y=11..19 — 9px deep!)
    for x in range(3, 45):
        if x < 17:
            rgb_c = pnk[4]
        elif x < 31:
            rgb_c = blu[4]
        else:
            rgb_c = tel[5]
        c.p(x, 11, rgb_c)
    c.box(2, 12, 45, 19, kur[3], kur[0])
    c.hline(3, 44, 12, kur[4])
    c.hline(3, 44, 18, kur[4])
    c.hline(2, 45, 19, kur[1])
    c.hline(3, 44, 20, kur[0])

    # Wide RGB Gaming Deskpad (x=8..37, y=14..17)
    c.box(8, 14, 37, 17, nav[1], pnk[3])
    c.hline(9, 36, 17, tel[4])

    # Left Vertical Chat / OBS Monitor (x=6..14, y=3..13 — slim 1px Class B bezel, zero overlap!)
    c.box(6, 3, 14, 13, nav[0], kur[0])
    c.hline(7, 13, 4, grn[4])  # Chzzk / live chat header
    chat_cols = [pnk[4], wht[5], gls[5], yel[4], grn[5], wht[4], pnk[3], gls[6]]
    for idx, cy in enumerate(range(5, 13)):
        c.p(7, cy, chat_cols[idx])
        c.hline(9, 11 + (idx % 2), cy, cwh[3] if idx % 2 == 0 else stl[3])

    # Center Wide 27" Main Monitor + Top Webcam (x=16..34, y=4..12 — slim 1px bezel)
    c.rect(23, 12, 27, 13, kur[1])
    c.box(16, 4, 34, 12, blu[1], kur[0])
    c.rect(17, 5, 29, 10, blu[3])
    c.rect(18, 6, 28, 8, gls[5])
    c.rect(21, 7, 24, 10, pnk[4])
    c.p(22, 6, wht[6])
    c.rect(30, 5, 33, 11, kur[1])
    c.rect(31, 5, 32, 6, red[4])
    c.hline(31, 32, 8, grn[4])
    c.hline(17, 29, 11, kur[2])
    # Clip-on 1080p Webcam perched on top-center (x=23..27, y=2..4)
    c.box(23, 2, 27, 4, kur[1], kur[0])
    c.p(25, 3, gls[6])
    c.p(26, 3, grn[5])

    # Elevated Soft LED Key-Light Panel balanced cleanly on upper-right stand (x=36..43, y=1..5)
    c.vline(39, 5, 11, kur[1])
    c.p(39, 6, stl[4])
    c.box(36, 1, 43, 5, cwh[5], kur[0])
    c.rect(37, 2, 42, 4, wht[6])

    # Stream-Deck Mini Keypad (x=14..18, y=14..16)
    c.box(14, 14, 18, 16, kur[0], kur[1])
    c.p(15, 15, red[4])
    c.p(16, 15, tel[5])
    c.p(17, 15, yel[4])

    # RGB Mechanical Tenkeyless Keyboard (x=20..30, y=15..17) + White Wireless Mouse (x=33..34)
    c.box(20, 15, 30, 17, kur[1], kur[0])
    for kx in range(21, 30):
        c.p(kx, 15, wht[5] if kx % 2 == 0 else gls[5])
        c.p(kx, 16, pnk[4] if kx % 3 == 0 else cwh[4])
    c.rect(33, 15, 34, 16, wht[6])
    c.p(33, 16, cwh[3])

    # Right Low-Profile Articulated Boom Dynamic Podcast Microphone (x=35..44, y=8..15)
    c.rect(42, 13, 44, 15, kur[1])
    c.p(43, 13, stl[4])
    c.line(43, 13, 41, 9, stl[4])
    c.line(42, 13, 40, 9, kur[1])
    c.line(40, 9, 38, 10, stl[3])
    c.rect(35, 9, 38, 11, kur[1])
    c.p(35, 10, kur[3])
    c.p(36, 9, kur[4])
    c.p(38, 9, stl[5])

    return ("mo2k-c17-streamer-setup", "A", 3, 2, c.save("mo2k-c17-streamer-setup"))


# ---------------------------------------------------------------------------
# 7. mo2k-c17-boom-mic-crane (2x3 = 32x48, Class C)
# Film-set rolling audio sound cart + tall extended furry-windscreen boom pole
# ---------------------------------------------------------------------------
def gen_boom_mic_crane() -> tuple[str, str, int, int, Path]:
    c = Canvas(2, 3)
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    stn = R["stone"]
    pav = R["pavement"]
    wht = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow under sound cart & boom base
    c.rect(4, 45, 28, 46, asp[0])
    c.hline(6, 27, 47, asp[1])

    # 1. Rolling Film-Set Sound Mixer Cart (x=4..22, y=19..45)
    c.rect(6, 41, 8, 43, kur[1])
    c.rect(18, 41, 20, 43, kur[1])

    c.vline(4, 19, 43, kur[0])
    c.vline(5, 19, 43, stl[4])
    c.vline(20, 19, 43, stl[3])
    c.vline(21, 19, 43, kur[0])
    c.hline(5, 20, 19, stl[5])

    # Bottom Tray Shelf + Yellow Rugged Pelican Gear Case
    c.box(5, 39, 20, 42, kur[2], kur[0])
    c.box(7, 35, 19, 40, yel[3], kur[0])
    c.hline(8, 18, 36, yel[5])
    c.hline(8, 18, 37, yel[4])
    c.p(10, 38, kur[0])
    c.p(16, 38, kur[0])
    c.hline(12, 14, 39, kur[0])

    # Middle Shelf: Twin UHF Wireless Receiver Rack Units
    c.box(5, 29, 20, 34, kur[1], kur[0])
    c.hline(6, 19, 29, stl[3])
    c.rect(7, 31, 12, 32, grn[4])
    c.rect(14, 31, 18, 32, yel[4])
    c.p(7, 33, red[4])
    c.p(9, 33, grn[5])

    # Top Mixer Tray + Sound-Devices Field Recorder
    c.box(4, 21, 21, 27, kur[2], kur[0])
    c.hline(5, 20, 21, stl[4])
    c.vline(7, 15, 20, kur[1])
    c.p(7, 15, red[4])
    c.vline(19, 15, 20, kur[1])
    c.p(19, 15, red[4])
    c.box(6, 20, 19, 26, nav[2], kur[0])
    c.hline(7, 18, 21, nav[3])
    c.rect(8, 22, 14, 24, kur[0])
    c.hline(9, 12, 22, grn[4])
    c.p(13, 22, yel[4])
    c.hline(9, 13, 23, grn[5])
    c.p(14, 23, red[4])
    for kx in (16, 18):
        c.p(kx, 22, stl[5])
        c.p(kx, 24, stl[5])
    c.p(8, 26, red[4])
    c.p(10, 26, blu[4])
    c.p(12, 26, yel[4])

    # Front caster wheels
    for wx in (4, 19):
        c.rect(wx, 42, wx + 2, 43, stl[4])
        c.rect(wx, 43, wx + 2, 45, asp[0])
        c.p(wx + 1, 44, stl[3])

    # Coiled Studio Headphones hanging on left side hook
    c.p(3, 23, stl[4])
    c.rect(1, 24, 3, 27, kur[1])
    c.p(2, 25, stl[4])
    c.p(2, 28, kur[2])
    c.p(3, 29, kur[1])

    # 2. Tall Extended Carbon-Fiber Boom Pole + Sturdy Shock-Mount + Furry "Deadcat" Blimp
    c.rect(23, 41, 26, 44, kur[2])
    c.rect(22, 25, 26, 27, stl[3])
    for y in range(9, 42):
        c.p(24, y, kur[3] if y % 4 != 0 else kur[1])
        c.p(25, y, kur[1])
    for cy in (16, 23, 33):
        c.hline(24, 25, cy, org[4])
        c.hline(24, 25, cy + 1, stl[4])

    # Solid articulated boom knuckle & shock-mount suspension yoke (x=14..25, y=5..10)
    c.line(24, 10, 21, 7, stl[3])
    c.line(25, 10, 22, 7, kur[1])
    c.p(24, 10, org[4])
    c.hline(14, 22, 9, kur[2])
    c.vline(15, 7, 9, stl[4])
    c.vline(19, 7, 9, stl[4])

    # Fluffy Textured Grey-Cream Furry Windscreen Shotgun Mic ("Deadcat", x=6..21, y=2..8)
    c.rect(7, 3, 20, 7, stn[3])
    c.hline(8, 19, 2, stn[5])
    c.hline(8, 19, 8, stn[1])
    c.vline(6, 4, 6, stn[4])
    c.vline(21, 4, 6, kur[2])
    for fx in range(8, 20, 2):
        c.p(fx, 1 if fx % 4 == 0 else 2, wht[4])
        c.p(fx, 3, stn[6] if fx < 16 else stn[5])
        c.p(fx + 1, 4, pav[5])
        c.p(fx, 5, stn[4])
        c.p(fx + 1, 6, stn[2])
        c.p(fx, 7, stn[1])
    c.p(6, 3, stn[5])
    c.p(11, 8, stn[2])
    c.p(15, 8, stn[2])
    c.p(22, 6, kur[1])
    c.p(23, 8, kur[1])

    return ("mo2k-c17-boom-mic-crane", "C", 2, 3, c.save("mo2k-c17-boom-mic-crane"))


# ---------------------------------------------------------------------------
# 8. mo2k-c17-director-chair-cl (2x2 = 32x32, Class C)
# Folding black-canvas film director's chair + crate with clapperboard & megaphone
# ---------------------------------------------------------------------------
def gen_director_chair_cl() -> tuple[str, str, int, int, Path]:
    c = Canvas(2, 2)
    ced = R["cedar"]
    wod = R["wood"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow under chair legs & wooden crate
    c.rect(2, 29, 16, 30, asp[0])
    c.rect(17, 29, 31, 30, asp[0])
    c.hline(18, 30, 31, asp[1])

    # 1. Left: Classic Folding Wooden & Black-Canvas Director's Chair (x=1..15, y=3..29)
    # Rear X-legs (darker & shifted 2px higher for Class C 3/4 depth)
    c.line(3, 17, 13, 27, wod[2])
    c.line(13, 17, 3, 27, wod[2])
    c.hline(3, 13, 26, wod[1])

    # Rear vertical wooden backrest posts (x=2..3 and x=13..14, y=3..16)
    c.rect(2, 3, 3, 16, ced[4])
    c.vline(2, 3, 16, wod[1])
    c.p(3, 3, ced[6])
    c.rect(13, 3, 14, 16, ced[3])
    c.vline(14, 3, 16, wod[1])
    c.p(13, 3, ced[5])

    # Taut black canvas backrest sling (x=3..13, y=4..9) with crisp white 'DIRECTOR' stencil
    c.box(3, 4, 13, 9, kur[2], kur[0])
    c.hline(4, 12, 5, kur[3])
    for tx in (5, 7, 9, 11):
        c.p(tx, 6, wht[5])
        c.p(tx, 7, cwh[3])

    # Stretched black canvas seat (4px 3/4 horizontal plane: y=14..17 + front wood seat rail)
    c.rect(3, 14, 13, 17, kur[2])
    c.hline(3, 13, 14, kur[3])
    c.hline(2, 14, 18, ced[4])
    c.hline(2, 14, 19, wod[1])

    # Flat wooden armrests extending forward in 3/4 view (left x=1..3, right x=13..15, y=11..13)
    c.rect(1, 11, 3, 13, ced[5])
    c.vline(1, 11, 13, wod[1])
    c.vline(2, 14, 18, ced[4])
    c.rect(13, 11, 15, 13, ced[4])
    c.vline(15, 11, 13, wod[1])
    c.vline(14, 14, 18, ced[3])

    # Front X-crossed folding wood scissor legs (brighter & lower: y=19..29)
    c.line(2, 19, 14, 29, ced[4])
    c.line(3, 19, 14, 28, ced[5])
    c.line(14, 19, 2, 29, ced[4])
    c.line(13, 19, 2, 28, ced[5])
    c.p(8, 24, stl[6])
    c.hline(4, 12, 27, ced[5])

    # 2. Right: Wide Birch Film-Set Apple-Box Crate (x=17..30, y=19..29)
    c.box(17, 19, 30, 29, ced[3], wod[0])
    c.rect(18, 20, 29, 21, ced[5])
    c.hline(18, 29, 21, crm[5])
    c.hline(18, 29, 22, wod[2])
    c.rect(22, 24, 25, 25, wod[0])
    c.hline(22, 25, 26, ced[5])

    # 3. Striped Cinema Clapperboard on left side of crate (x=17..24, y=7..18 — zero overlap!)
    c.line(17, 9, 24, 7, kur[0])
    for sx in range(17, 25):
        sy = 8 if sx < 21 else 7
        scol = wht[6] if (sx // 2) % 2 == 0 else kur[1]
        c.p(sx, sy, scol)
    for sx in range(17, 25):
        scol = wht[6] if ((sx + 1) // 2) % 2 == 0 else kur[1]
        c.p(sx, 10, scol)
        c.p(sx, 11, kur[0] if scol == kur[1] else cwh[3])
    c.p(17, 9, yel[4])
    c.p(18, 10, yel[4])
    c.box(17, 12, 24, 18, kur[1], kur[0])
    c.hline(18, 23, 13, wht[6])
    c.hline(18, 23, 15, wht[5])
    c.vline(20, 13, 17, stl[4])
    c.p(19, 16, red[4])

    # 4. Director's Red & Cream-White Megaphone cleanly on right side of crate (x=25..31, y=14..20)
    c.rect(25, 17, 26, 18, red[3])  # mouthpiece
    c.vline(26, 19, 20, red[2])  # grip handle
    c.rect(27, 16, 28, 18, crm[5])
    c.hline(27, 28, 16, wht[6])
    c.vline(29, 15, 19, crm[5])
    c.p(29, 15, wht[6])
    c.vline(30, 14, 19, red[4])  # crimson flared bell rim
    c.p(30, 14, red[5])

    return ("mo2k-c17-director-chair-cl", "C", 2, 2, c.save("mo2k-c17-director-chair-cl"))


# ---------------------------------------------------------------------------
# 9. mo2k-c17-podcast-sofa-set (4x2 = 64x32, Class A)
# Warm podcast talk-show interview set: 2 caramel leather armchairs, table, 2 mics
# ---------------------------------------------------------------------------
def gen_podcast_sofa_set() -> tuple[str, str, int, int, Path]:
    c = Canvas(4, 2)
    flw = R["floorwood"]
    ced = R["cedar"]
    wod = R["wood"]
    kur = R["kuro"]
    stl = R["steel"]
    tel = R["teal"]
    nav = R["navy"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    asp = R["asphalt"]

    def draw_caramel_armchair(x0: int, facing_right: bool) -> None:
        x1 = x0 + 18
        c.rect(x0 + 1, 28, x1 + 1, 30, asp[0])
        c.hline(x0 + 2, x1, 31, asp[1])

        # Tapered dark walnut legs
        c.rect(x0 + 2, 26, x0 + 3, 29, wod[1])
        c.rect(x1 - 3, 26, x1 - 2, 29, wod[1])
        c.p(x0 + 2, 27, wod[3])
        c.p(x1 - 3, 27, wod[3])

        # Class A plump caramel leather backrest (4px 3/4 top roll: y=5..8)
        c.box(x0 + 1, 5, x1 - 1, 16, flw[3], wod[0])
        c.hline(x0 + 2, x1 - 2, 6, flw[5])
        c.hline(x0 + 2, x1 - 2, 7, ced[5])
        c.hline(x0 + 2, x1 - 2, 8, flw[4])
        c.rect(x0 + 3, 9, x1 - 3, 15, flw[3])
        for tx in (x0 + 6, x0 + 9, x0 + 12):
            c.p(tx, 11, flw[1])
            c.p(tx, 10, flw[4])
            c.p(tx, 13, flw[1])

        # Deep Class A leather seat cushion (y=15..20 6px top plane + y=21..25 front bolster)
        c.rect(x0 + 3, 15, x1 - 3, 20, flw[4])
        c.hline(x0 + 3, x1 - 3, 15, flw[2])
        c.hline(x0 + 3, x1 - 3, 20, flw[5])
        c.rect(x0 + 3, 21, x1 - 3, 23, flw[2])
        c.hline(x0 + 3, x1 - 3, 23, flw[1])
        c.rect(x0 + 2, 24, x1 - 2, 25, flw[1])
        c.hline(x0 + 1, x1 - 1, 26, wod[0])

        # Soft rounded studio throw pillow tucked comfortably in corner
        if facing_right:
            c.rect(x0 + 4, 12, x0 + 8, 15, tel[2])
            c.hline(x0 + 5, x0 + 7, 11, tel[4])
            c.hline(x0 + 5, x0 + 7, 16, tel[1])
            c.p(x0 + 5, 12, tel[4])
        else:
            c.rect(x1 - 8, 12, x1 - 4, 15, nav[2])
            c.hline(x1 - 7, x1 - 5, 11, nav[4])
            c.hline(x1 - 7, x1 - 5, 16, nav[1])
            c.p(x1 - 7, 12, nav[4])

        # Rolled Leather Side Armrests (5px 3/4 top y=11..15 + front scroll y=16..25)
        for ax0, ax1, is_left in ((x0, x0 + 3, True), (x1 - 3, x1, False)):
            c.box(ax0, 11, ax1, 25, flw[3] if is_left else flw[2], wod[0])
            c.rect(ax0 + 1, 12, ax1 - 1, 15, flw[5] if is_left else flw[4])
            c.hline(ax0 + 1, ax1 - 1, 16, ced[5])
            c.p(ax0 + 1, 18, yel[4])
            c.p(ax0 + 2, 21, flw[1])

    draw_caramel_armchair(3, facing_right=True)
    draw_caramel_armchair(42, facing_right=False)

    # Center Low Walnut Coffee Table (x=25..38, y=16..29 — Class A 5px 3/4 wood top)
    c.rect(26, 28, 38, 30, asp[0])
    c.vline(26, 21, 29, wod[1])
    c.vline(27, 21, 29, wod[3])
    c.vline(36, 21, 29, wod[2])
    c.vline(37, 21, 29, wod[0])
    c.hline(27, 36, 25, wod[2])
    c.hline(27, 36, 26, wod[0])
    c.hline(29, 34, 24, wht[5])

    c.box(25, 16, 38, 21, wod[3], wod[0])
    c.rect(26, 17, 37, 19, ced[3])
    c.hline(26, 37, 17, ced[4])
    c.hline(26, 37, 20, ced[5])
    c.hline(26, 37, 21, wod[0])

    # Tabletop Mugs & Warm Studio Accent Lamp
    c.rect(27, 14, 28, 17, crm[5])
    c.p(27, 14, wod[2])
    c.p(26, 15, crm[4])

    c.rect(31, 15, 32, 16, wod[2])
    c.rect(31, 12, 32, 14, yel[4])
    c.p(31, 12, wht[6])

    c.rect(35, 14, 36, 17, red[4])
    c.p(35, 14, wod[1])
    c.p(37, 15, red[3])

    # Dual Floor-Stand Broadcast Studio Microphones (x=22 & x=41)
    for mx, boom_dx in ((22, -3), (41, 3)):
        c.rect(mx - 2, 28, mx + 2, 29, kur[1])
        c.hline(mx - 1, mx + 1, 27, kur[4])
        c.hline(mx - 2, mx + 2, 30, asp[0])
        c.vline(mx, 10, 27, kur[1])
        c.vline(mx, 10, 18, stl[4])
        c.p(mx, 18, kur[3])
        c.line(mx, 10, mx + boom_dx, 8, stl[5])
        cap_x = mx + boom_dx
        c.box(cap_x - 1, 6, cap_x + 1, 9, kur[2], kur[0])
        c.p(cap_x, 7, stl[5])  # metallic condenser grille band

    return ("mo2k-c17-podcast-sofa-set", "A", 4, 2, c.save("mo2k-c17-podcast-sofa-set"))


# ---------------------------------------------------------------------------
# 10. mo2k-c17-acoustic-foam-wl (3x2 = 48x32, Class B)
# Studio acoustic treatment wall: geometric dark-grey wedge foam + oak slats
# ---------------------------------------------------------------------------
def gen_acoustic_foam_wl() -> tuple[str, str, int, int, Path]:
    c = Canvas(3, 2)
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    yel = R["yellow"]

    # Ground contact shadow
    c.rect(3, 30, 46, 31, asp[0])

    # Architectural Oak + Acoustic-Core Wall Module (strict vertical edges x=2..45, y=2..29)
    # Class B 4px 3/4 Top Cap (y=2..5)
    c.box(2, 2, 45, 29, kur[0], wod[0])
    c.rect(3, 3, 44, 4, kur[3])
    c.hline(3, 44, 2, ced[4])
    c.hline(2, 45, 5, ced[6])
    c.p(2, 5, wod[1])
    c.p(45, 5, wod[1])
    c.hline(3, 44, 6, wod[0])
    for lx in range(6, 43, 3):
        c.p(lx, 6, yel[3] if lx % 2 == 0 else org[3])

    # Vertical solid oak outer end posts & inner bay dividers
    c.vline(2, 2, 29, wod[0])
    c.vline(3, 6, 27, ced[4])
    c.vline(15, 6, 27, ced[3])
    c.vline(32, 6, 27, ced[3])
    c.vline(44, 6, 27, ced[3])
    c.vline(45, 2, 29, wod[0])

    # Lower base plinth (y=27..29)
    c.hline(3, 44, 27, ced[4])
    c.hline(3, 44, 28, kur[2])
    c.hline(2, 45, 29, kur[0])

    # Left Bay (x=4..14) & Right Bay (x=33..43): Warm Vertical Slatted Oak Diffusers
    for bay_x0 in (4, 33):
        c.rect(bay_x0, 7, bay_x0 + 10, 26, kur[0])
        for i, sx in enumerate(range(bay_x0 + 1, bay_x0 + 10, 2)):
            for y in range(7, 27):
                wave = (y + i * 3) % 7
                if y == 7:
                    scol = ced[6]
                elif wave in (0, 1):
                    scol = ced[5]
                elif wave in (2, 3, 4):
                    scol = ced[4] if bay_x0 < 20 else flw[4]
                else:
                    scol = ced[3]
                c.p(sx, y, scol)

    # Center Bay (x=16..31, y=7..26): 2x2 Checkerboard Dark-Grey Wedge Acoustic Foam
    c.rect(16, 7, 31, 26, kur[0])
    tiles = [
        (16, 7, True),
        (24, 7, False),
        (16, 17, False),
        (24, 17, True),
    ]
    for tx0, ty0, vertical in tiles:
        if vertical:
            cols = [kur[5], asp[3], kur[1], kur[5], asp[3], kur[1], kur[4]]
            for dx, wcol in enumerate(cols):
                c.vline(tx0 + dx, ty0, ty0 + 8, wcol)
                c.p(tx0 + dx, ty0, kur[5] if wcol != kur[1] else kur[2])
                c.p(tx0 + dx, ty0 + 8, kur[1])
        else:
            rows = [kur[5], asp[3], kur[1], kur[5], asp[3], kur[1], kur[5], asp[3], kur[1]]
            for dy, rcol in enumerate(rows):
                c.hline(tx0, tx0 + 6, ty0 + dy, rcol)
                if rcol == kur[5]:
                    c.p(tx0, ty0 + dy, R["steel"][4])

    return ("mo2k-c17-acoustic-foam-wl", "B", 3, 2, c.save("mo2k-c17-acoustic-foam-wl"))


def build_preview_4x(items: list[tuple[str, str, int, int, Path]]) -> Path:
    """Render a crisp, true-4x (zero downscaling) labeled QA sheet at preview_4x.png."""
    cols = 2
    rows = (len(items) + cols - 1) // cols
    cell_w = 368
    cell_h = 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, fclass, tw, th, path) in enumerate(items):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = row * cell_h

        bx0, by0, bx1, by1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([bx0, by0, bx1, by1], fill=(38, 43, 56, 255), outline=(72, 82, 104, 255))
        step = 16
        for cy in range(by0 + 1, by1, step):
            for cx in range(bx0 + 1, bx1, step):
                if ((cx - bx0) // step + (cy - by0) // step) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + step - 1, bx1 - 1), min(cy + step - 1, by1 - 1)],
                        fill=(44, 50, 64, 255),
                    )

        sp = Image.open(path).convert("RGBA")
        scaled = sp.resize((sp.width * 4, sp.height * 4), Image.NEAREST)
        px = bx0 + ((bx1 - bx0) - scaled.width) // 2
        py = by0 + ((by1 - by0) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

        label = f"{idx + 1:02d}. {item_id}  [{tw}x{th} = {sp.width}x{sp.height}px | Class {fclass}]"
        draw.text((x0 + 10, y0 + 7), label, fill=(235, 240, 250, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_news_anchor_desk,
        gen_broadcast_cam_pd,
        gen_radio_dj_desk,
        gen_onair_sign_wall,
        gen_switcher_control,
        gen_streamer_setup,
        gen_boom_mic_crane,
        gen_director_chair_cl,
        gen_podcast_sofa_set,
        gen_acoustic_foam_wl,
    ]
    items = [fn() for fn in generators]
    preview = build_preview_4x(items)
    print(f"Generated {len(items)} sprites in {PIECES_DIR}")
    print(f"Preview 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
