#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b09
(재난대비·날씨·환경·스마트시티 생활기물 10종)

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} (av=0)
- Zero pure black #000000 (0px)
- Form-Class A/B/C 3/4 orthographic perspective with clear top planes, front faces,
  material-colored dark outlines, and opaque bottom-right grounded shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def shadow_ellipse(self, cx: int, cy: int, rx: int, ry: int, c: tuple[int, int, int, int]) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    if self.get(x, y)[3] == 0:
                        self.set(x, y, c)

    def shadow_rect_rounded(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    self.set(x, y, c)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        cmap: dict[str, tuple[int, int, int, int]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])


# ---------------------------------------------------------------------------
# 1. mo2k-c20-air-quality-mon (2x3 = 32x48, Form-Class B)
# Modern Korean smart-city sidewalk air-quality LED indicator pole glowing a
# cheerful green smiley face and 'PM2.5' readout.
# ---------------------------------------------------------------------------
def draw_air_quality_mon() -> Image.Image:
    cv = Canvas(32, 48)
    sh = P["pavement"][0]
    k = P["kuro"]
    st = P["steel"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Grounded cast shadow (bottom-right offset)
    cv.shadow_rect_rounded(8, 43, 27, 46, sh)

    # Lower smart-city telemetry cabinet base (Class B thick lower plinth: 5px 3/4 top!)
    # Base outline x=7..24, y=35..44
    cv.box(7, 35, 24, 44, st[0], st[3])
    # 5px 3/4 top plane (y=36..39 + bright lip y=40? Wait: y=35..39 is 5 rows!)
    cv.rect(8, 36, 23, 38, st[5])
    cv.hline(8, 22, 36, cw[4])
    cv.hline(8, 23, 39, cw[5])  # bright 1px front lip
    cv.hline(8, 23, 40, st[2])  # 1px eave shadow under top lip
    # Base front face details (y=41..43)
    cv.rect(8, 41, 23, 43, st[3])
    cv.vline(8, 41, 43, st[4])
    cv.vline(23, 41, 43, st[1])
    # Municipal blue emblem plate on plinth front
    cv.rect(12, 41, 19, 42, bl[3])
    cv.hline(13, 18, 41, bl[5])
    # Corner anchor bolts
    cv.set(9, 38, st[2])
    cv.set(22, 38, st[2])

    # Cylindrical twin-ribbed central steel pillar (x=12..19, y=29..37)
    cv.rect(12, 29, 19, 37, st[0])
    cv.vline(13, 29, 37, st[4])
    cv.vline(14, 29, 37, cw[5])
    cv.vline(15, 29, 37, st[5])
    cv.vline(16, 29, 37, st[3])
    cv.vline(17, 29, 37, st[2])
    cv.vline(18, 29, 37, st[1])
    # Collar shadow under display
    cv.hline(13, 18, 30, k[0])

    # Slim upper LED signboard housing (Form-Class B: 3px slim top weather hood + visor)
    # Outer housing x=5..26, y=3..29
    cv.box(5, 4, 26, 29, k[0], k[1])
    cv.set(5, 4, TRANSPARENT)
    cv.set(26, 4, TRANSPARENT)
    cv.hline(6, 25, 3, k[0])
    # Slim 3px 3/4 top hood (y=4..6) + mini air intake sensor dome on top
    cv.hline(6, 25, 4, k[4])
    cv.hline(6, 25, 5, k[5])
    cv.hline(6, 25, 6, st[5])  # crisp visor front edge
    cv.hline(6, 25, 7, k[0])  # visor shadow
    # Tiny PM air-sampling louver cap on top-right (x=19..22, y=1..3)
    cv.rect(19, 1, 22, 3, st[0])
    cv.hline(20, 21, 1, cw[5])
    cv.hline(20, 21, 2, st[4])

    # Left highlight & right shadow bevel on slim housing
    cv.vline(6, 7, 28, k[3])
    cv.vline(25, 7, 28, k[1])
    cv.hline(6, 25, 28, k[2])

    # Dark LED matrix recessed screen (x=7..24, y=8..27)
    cv.rect(7, 8, 24, 27, k[0])
    cv.rect(8, 8, 23, 26, P["ink"][0])

    # Glowing cheerful green smiley face (x=10..21, y=9..19)
    smiley = [
        "...GGGGGG...",
        "..GLLLLLLG..",
        ".GL......LG.",
        "GL..E..E..LG",
        "GL..W..W..LG",
        "GL........LG",
        "GL.W....W.LG",
        ".GL.WWWW.LG.",
        "..GL....LG..",
        "...GGGGGG...",
    ]
    cv.bitmap(
        10,
        9,
        smiley,
        {
            "G": gr[3],
            "L": gr[5],
            "E": wh[6],
            "W": P["foliage"][6],
        },
    )
    # Soft inner LED glow pixels inside smiley cheeks
    cv.set(12, 14, tl[5])
    cv.set(19, 14, tl[5])

    # Divider LED line
    cv.hline(8, 23, 20, k[2])

    # Crisp 'PM2.5' micro-pixel LED readout (y=21..24) with clean 1px gaps around '.'
    # x=8..23 (16px wide): P(3) + 1 + M(3) + 1 + 2(2) + 1 + .(1) + 1 + 5(3) = 16px!
    pm4 = [
        "PP..M.M.22...555",
        "P.P.MMM..2...5..",
        "PP..M.M.2.....55",
        "P...M.M.22.D.55.",
    ]
    cv.bitmap(
        8,
        21,
        pm4,
        {
            "P": cw[5],
            "M": cw[5],
            "2": gr[5],
            "D": tl[5],
            "5": gr[5],
        },
    )

    # Bottom 4-stage AQI traffic LED dots (y=26): Blue, Bright Green (active!), Dim Yellow, Dim Red
    cv.hline(9, 10, 26, bl[3])
    cv.hline(13, 15, 26, gr[5])
    cv.set(14, 25, wh[6])  # active indicator pip
    cv.hline(17, 18, 26, yl[2])
    cv.hline(21, 22, 26, rd[2])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c20-aed-outdoor-box (2x3 = 32x48, Form-Class A)
# High-visibility emerald-and-white outdoor emergency AED defibrillator cabinet
# pole with glowing red heart-lightning emblem and siren top.
# ---------------------------------------------------------------------------
def draw_aed_outdoor_box() -> Image.Image:
    cv = Canvas(32, 48)
    sh = P["pavement"][0]
    gr = P["green"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    or_ = P["orange"]
    st = P["steel"]
    gl = P["glass"]
    k = P["kuro"]

    # Grounded cast shadow
    cv.shadow_rect_rounded(6, 43, 28, 46, sh)

    # Concrete/steel anchor plinth (x=5..26, y=41..45)
    cv.box(5, 41, 26, 45, st[0], st[3])
    cv.hline(6, 25, 42, cw[4])
    cv.hline(6, 25, 43, st[4])
    cv.hline(6, 25, 44, st[2])

    # Main freestanding outdoor AED cabinet kiosk (x=6..25, y=6..42) — vertical straight walls!
    cv.box(6, 6, 25, 42, gr[0], wh[5])

    # Form-Class A: 6px deep 3/4 emerald roof plane (y=6..11)
    cv.rect(7, 7, 24, 10, gr[4])
    cv.hline(7, 23, 7, gr[5])
    cv.vline(7, 7, 10, gr[5])
    cv.vline(24, 7, 10, gr[3])
    cv.hline(7, 24, 11, tl[5])  # crisp 1px bright front roof edge
    cv.hline(7, 24, 12, gr[1])  # 1px eave shadow

    # Glowing red emergency dome siren mounted on center of 3/4 roof (x=12..19, y=2..8)
    # Siren base ring sitting at y=7..8 on the roof plane
    cv.rect(12, 6, 19, 8, st[1])
    cv.hline(13, 18, 7, st[5])
    cv.hline(13, 18, 8, gr[2])
    # Red glowing strobe dome (x=13..18, y=2..6) with dark ruby contour
    siren = [
        ".KKKK.",
        "KROWRK",
        "KOWWOK",
        "KRRRRK",
        "KDDDDK",
    ]
    cv.bitmap(
        13,
        2,
        siren,
        {
            "K": rd[0],
            "R": rd[3],
            "O": or_[5],
            "W": wh[6],
            "D": rd[1],
        },
    )

    # Emerald green header fascia (y=13..18) with crisp white 'AED' letters
    cv.rect(7, 13, 24, 18, gr[3])
    cv.vline(24, 13, 18, gr[2])
    aed_txt = [
        ".AA..EEE.DDD.",
        "A..A.E...D..D",
        "AAAA.EEE.D..D",
        "A..A.E...D..D",
        "A..A.EEE.DDD.",
    ]
    cv.bitmap(9, 13, aed_txt, {"A": wh[6], "E": wh[6], "D": wh[6]})
    cv.hline(7, 24, 19, gr[1])

    # White cabinet front body (y=20..35)
    cv.rect(7, 20, 24, 35, wh[5])
    cv.vline(7, 20, 35, wh[6])
    cv.vline(23, 20, 35, cw[3])
    cv.vline(24, 20, 35, cw[2])

    # Recessed glass door window (x=9..21, y=21..33)
    cv.box(9, 21, 21, 33, cw[1], gl[2])
    # Subtle glass reflection upper-left
    cv.set(10, 22, gl[5])
    cv.set(11, 22, gl[4])
    cv.set(10, 23, gl[4])

    # Inside window: high-visibility AED carry case with big red Heart + white Lightning emblem!
    heart_aed = [
        ".RR...RR.",
        "RRRR.RRRR",
        "RRRRWRRRR",
        "RRRWWWRRR",
        ".RRWWWRR.",
        "..RWWWR..",
        "...RWR...",
        "....R....",
    ]
    cv.bitmap(
        11,
        23,
        heart_aed,
        {
            "R": rd[3],
            "W": wh[6],
        },
    )
    # Bright red highlight on heart lobes & yellow spark on lightning
    cv.set(12, 24, rd[5])
    cv.set(15, 26, P["yellow"][5])
    cv.set(15, 27, P["yellow"][5])

    # Chrome T-handle latch on right door frame (x=22..23, y=26..29)
    cv.rect(22, 26, 23, 29, st[1])
    cv.vline(22, 26, 28, wh[6])
    cv.set(23, 27, st[4])

    # Lower emerald safety skirt (y=36..41) with white/emerald reflective hazard band
    cv.rect(7, 36, 24, 41, gr[3])
    cv.hline(7, 24, 36, gr[2])
    for x in range(8, 24):
        if ((x // 2) % 2) == 0:
            cv.set(x, 38, wh[6])
            cv.set(x, 39, cw[4])
        else:
            cv.set(x, 38, gr[4])
            cv.set(x, 39, gr[2])
    cv.vline(24, 36, 41, gr[1])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c20-flood-barrier-g (3x2 = 48x32, Form-Class A)
# Rainy-season urban flood-protection aluminum entrance barrier gate backed
# neatly by stacked tan canvas sandbags.
# ---------------------------------------------------------------------------
def draw_flood_barrier_g() -> Image.Image:
    cv = Canvas(48, 32)
    sh = P["pavement"][0]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    k = P["kuro"]
    cr = P["cream"]
    sr = P["straw"]
    ea = P["earth"]
    yl = P["yellow"]
    rd = P["red"]
    cn = P["concrete"]

    # Grounded cast shadow across full footprint
    cv.shadow_rect_rounded(4, 26, 46, 30, sh)

    def draw_sandbag(x0: int, y0: int, w: int = 12, h: int = 7, flip_knot: bool = False) -> None:
        """Plump 3/4 tan canvas sandbag with 4px top pillow surface + front belly + tied neck."""
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        # Outer dark earth outline (rounded corners)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                cv.set(x, y, ea[0])
        # Plump 3/4 top pillow plane (4px deep: y0+1 .. y0+3 + lip)
        cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, cr[4])
        cv.hline(x0 + 2, x1 - 2, y0 + 1, cr[5])
        cv.hline(x0 + 1, x1 - 1, y0 + 3, cr[3])  # rounded front shoulder
        # Lower front belly (shaded canvas)
        cv.rect(x0 + 1, y0 + 4, x1 - 1, y1 - 1, sr[2])
        cv.hline(x0 + 2, x1 - 2, y1 - 1, ea[1])
        # Subtle burlap weave dots & center crease
        cv.set(x0 + 3, y0 + 2, cr[3])
        cv.set(x1 - 3, y0 + 2, cr[3])
        cv.set(x0 + w // 2, y0 + 4, sr[1])
        # Tied cord cinch & flare on one end
        kx = x1 - 2 if not flip_knot else x0 + 2
        cv.vline(kx, y0 + 1, y1 - 1, rd[2])  # red/brown tying twine!

    # Back row of stacked sandbags behind the aluminum flood gate (visible above/behind gate!)
    # Two tiers peeking at y=3..12 across x=8..38
    draw_sandbag(8, 7, 12, 7)
    draw_sandbag(19, 7, 12, 7, True)
    draw_sandbag(13, 3, 13, 6)
    draw_sandbag(25, 4, 12, 6, True)

    # Heavy concrete entrance curb blocks on left & right (x=5..10, x=32..37, y=19..28)
    for bx in (5, 32):
        cv.box(bx, 18, bx + 5, 28, cn[0], cn[3])
        cv.rect(bx + 1, 19, bx + 4, 22, cn[5])
        cv.hline(bx + 1, bx + 4, 22, cn[6])
        cv.hline(bx + 1, bx + 4, 23, cn[2])

    # Aluminum modular stop-log flood barrier gate spanning x=7..35, y=8..28
    # 5px deep 3/4 top coping rail (x=7..35, y=8..12)
    cv.box(7, 8, 35, 27, st[0], st[4])
    cv.rect(8, 9, 34, 11, cw[4])
    cv.hline(8, 34, 9, cw[5])
    cv.hline(8, 34, 12, wh[6])  # bright 1px front lip of aluminum top coping
    cv.hline(8, 34, 13, st[2])  # 1px eave shadow

    # Clamp locking handles on top of left & right U-channel posts (x=6..10, x=32..36, y=6..13)
    for px0 in (5, 32):
        cv.box(px0, 6, px0 + 4, 28, st[0], st[3])
        # 5px 3/4 post top cap (y=7..10)
        cv.rect(px0 + 1, 7, px0 + 3, 9, yl[4])
        cv.hline(px0 + 1, px0 + 3, 10, yl[5])  # yellow top safety cap!
        cv.hline(px0 + 1, px0 + 3, 11, k[1])
        # Yellow/dark hazard chevron stripes on vertical clamping column
        for yy in range(13, 26):
            c = yl[4] if ((yy // 2) % 2 == 0) else k[1]
            cv.hline(px0 + 1, px0 + 3, yy, c)
        # Black rubber watertight gasket strip on inner edge
        gx = px0 + 4 if px0 == 5 else px0
        cv.vline(gx, 10, 27, k[0])

    # Three interlocking brushed-aluminum stop-log planks on front face (x=10..31, y=14..26)
    for py0 in (14, 18, 22):
        cv.hline(10, 31, py0, cw[5])      # plank top highlight
        cv.hline(10, 31, py0 + 1, st[5])  # brushed aluminum body
        cv.hline(10, 31, py0 + 2, st[4])
        cv.hline(10, 31, py0 + 3, st[1])  # interlocking seam groove
    # Red-and-white reflective flood warning strip across middle plank (y=18..19)
    for x in range(11, 31):
        c = rd[3] if ((x // 2) % 2 == 0) else wh[6]
        cv.set(x, 19, c)
    # Center lifting handles on top plank
    cv.rect(14, 15, 16, 16, st[2])
    cv.rect(26, 15, 28, 16, st[2])
    # Thick EPDM rubber bottom floor seal (y=26..27)
    cv.hline(9, 32, 26, k[1])
    cv.hline(9, 32, 27, k[0])

    # Foreground neatly stacked sandbag buttress piles flanking both sides (left 2-stack + right 4-stack)
    draw_sandbag(1, 22, 10, 7, True)
    draw_sandbag(2, 18, 9, 6)
    draw_sandbag(34, 22, 12, 7)
    draw_sandbag(31, 23, 11, 6, True)
    draw_sandbag(33, 17, 12, 7)
    draw_sandbag(34, 13, 11, 6, True)

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c20-solar-bench-usb (3x2 = 48x32, Form-Class A)
# Sleek futuristic urban sidewalk bench inlaid with dark-blue glass solar cells,
# glowing cyan USB/wireless phone charging pads, and Wi-Fi icon.
# ---------------------------------------------------------------------------
def draw_solar_bench_usb() -> Image.Image:
    cv = Canvas(48, 32)
    sh = P["pavement"][0]
    k = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Grounded cast shadow under bench & legs
    cv.shadow_rect_rounded(4, 25, 45, 29, sh)
    cv.rect(10, 25, 37, 27, sh)

    # Sturdy charcoal-steel support legs on left & right (x=5..10 and x=37..42, y=21..28)
    for lx in (5, 37):
        cv.box(lx, 21, lx + 5, 28, k[0], k[2])
        cv.vline(lx + 1, 22, 27, k[4])
        cv.vline(lx + 4, 22, 27, k[1])
        cv.hline(lx + 1, lx + 4, 27, st[3])  # stainless foot pad

    # Main futuristic bench volume (x=3..44, y=7..23) — strict parallel vertical side walls!
    cv.box(3, 7, 44, 23, k[0], k[2])

    # Form-Class A: 9px deep 3/4 rectangular top seat deck (y=8..16)!
    # Outer brushed aluminum/charcoal frame around top deck
    cv.rect(4, 8, 43, 16, st[4])
    cv.hline(4, 43, 8, cw[4])
    # Warm composite wood seating trim strips on left/right seat zones or front/back border
    cv.hline(5, 42, 9, cd[5])
    cv.hline(5, 42, 15, cd[4])

    # Dark-blue monocrystalline glass solar cell array inlaid across center of 3/4 top (x=11..36, y=9..15)
    cv.box(10, 9, 37, 15, nv[0], nv[2])
    cv.rect(11, 10, 36, 14, bl[2])
    # Photovoltaic cell grid lines (silver busbars & deep navy cells)
    for sx in (17, 24, 30):
        cv.vline(sx, 10, 14, gl[4])
    cv.hline(11, 36, 12, nv[3])
    # Diagonal solar glass specular reflection streaks
    for dx in range(4):
        cv.set(13 + dx, 10 + dx, gl[6])
        cv.set(14 + dx, 10 + dx, gl[5])
        cv.set(26 + dx, 10 + dx, gl[5])

    # Two glowing cyan wireless Qi phone charging pads on left & right ends of 3/4 top deck!
    # Left pad (x=5..9, y=10..14), Right pad (x=38..42, y=10..14)
    for wx in (5, 38):
        cv.rect(wx, 10, wx + 4, 14, k[1])
        cv.rect(wx + 1, 11, wx + 3, 13, tl[4])
        cv.set(wx + 2, 12, gl[6])  # bright glowing wireless core

    # Crisp 1px bright front bevel edge of seat (y=16) + 1px overhang shadow (y=17)
    cv.hline(4, 43, 16, cw[5])
    cv.hline(4, 10, 16, st[6])
    cv.hline(37, 43, 16, st[6])
    cv.hline(4, 43, 17, k[0])

    # Front smart tech fascia (y=18..22): charcoal anodized body + glowing cyan USB ports & Wi-Fi icon!
    cv.rect(4, 18, 43, 22, k[2])
    cv.vline(4, 18, 22, k[3])
    cv.vline(43, 18, 22, k[1])

    # Left & Right dual glowing cyan USB charging port modules
    for ux in (8, 35):
        cv.rect(ux, 19, ux + 5, 21, k[0])
        cv.set(ux + 1, 20, tl[5])
        cv.set(ux + 2, 20, gl[6])
        cv.set(ux + 4, 20, tl[5])

    # Center glowing cyan Wi-Fi wave emblem (x=20..26, y=18..21) cleanly above y=23 LED strip
    wifi = [
        ".CCCCC.",
        "C..G..C",
        "..G.G..",
        "...W...",
    ]
    cv.bitmap(20, 18, wifi, {"C": tl[5], "G": gl[6], "W": wh[6]})

    # Under-bench ambient cyan LED accent line at bottom lip of apron (y=23..24)
    cv.hline(11, 18, 23, tl[4])
    cv.hline(29, 36, 23, tl[4])
    cv.hline(13, 17, 23, gl[6])
    cv.hline(30, 34, 23, gl[6])
    cv.hline(11, 18, 24, tl[1])
    cv.hline(29, 36, 24, tl[1])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c20-delivery-bot-sw (2x2 = 32x32, Form-Class A)
# Adorable modern white-and-orange 6-wheel sidewalk autonomous delivery robot
# with glowing LED eyes, cargo lid, and tall orange safety pennant flag.
# ---------------------------------------------------------------------------
def draw_delivery_bot_sw() -> Image.Image:
    cv = Canvas(32, 32)
    sh = P["pavement"][0]
    wh = P["white"]
    cw = P["coolwhite"]
    or_ = P["orange"]
    yl = P["yellow"]
    k = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    gl = P["glass"]

    # Grounded shadow
    cv.shadow_rect_rounded(4, 26, 28, 30, sh)

    # Tall slender flexible safety flag mast on back-right of cargo deck (x=23, y=1..12)
    cv.vline(23, 1, 12, k[1])
    cv.set(23, 1, or_[5])
    # Vibrant orange triangular safety pennant flag fluttering right (x=24..30, y=1..7) with dark contour
    flag = [
        "KKKK...",
        "KHHOKK.",
        "KOYYOOK",
        "KOOOOK.",
        "KOOOK..",
        "KKK....",
    ]
    cv.bitmap(24, 1, flag, {"K": or_[0], "H": or_[5], "O": or_[4], "Y": yl[5]})

    # Symmetrical 6-wheel rocker-bogie pods flanking left (x=3..6) & right (x=24..27), y=18..28
    # 3 distinct tires per side stepped in 3/4 depth (back y=18..21, mid y=21..24, front y=24..28)
    for side_x, is_left in ((3, True), (24, False)):
        # Back wheel (slightly darker, higher)
        cv.rect(side_x, 18, side_x + 3, 21, k[0])
        cv.rect(side_x + 1, 19, side_x + 2, 20, k[2])
        # Middle wheel
        cv.rect(side_x, 21, side_x + 3, 24, k[0])
        cv.rect(side_x + 1, 22, side_x + 2, 23, k[3])
        cv.set(side_x + (1 if is_left else 2), 22, st[4])
        # Front wheel (brightest tread & orange hub dot)
        cv.rect(side_x, 24, side_x + 3, 28, k[0])
        cv.rect(side_x + 1, 25, side_x + 2, 27, k[3])
        cv.set(side_x + 1, 25, st[5])
        cv.set(side_x + 2, 26, or_[4])

    # Main cute rover insulated body (x=6..24, y=10..26) — straight vertical walls!
    cv.box(6, 10, 24, 26, k[0], wh[5])
    cv.set(6, 10, TRANSPARENT)
    cv.set(24, 10, TRANSPARENT)
    cv.hline(7, 23, 10, cw[0])

    # Form-Class A: 7px deep 3/4 top cargo hatch lid (y=11..16 + lip y=17)
    cv.rect(7, 11, 23, 16, wh[5])
    # Orange smart-delivery stripe collar around cargo lid perimeter
    cv.box(8, 11, 22, 15, or_[3], wh[6])
    cv.hline(8, 22, 11, or_[4])
    # Mini dark LiDAR navigation puck on front-center of 3/4 top lid (x=13..17, y=9..12)
    cv.rect(13, 9, 17, 12, k[0])
    cv.hline(14, 16, 9, k[4])
    cv.hline(14, 16, 10, tl[5])  # glowing cyan LiDAR sweep!
    cv.hline(14, 16, 11, k[2])

    # Crisp 1px bright white front rim of lid (y=16) + orange seal gasket (y=17)
    cv.hline(7, 23, 16, wh[6])
    cv.hline(7, 23, 17, or_[4])
    cv.set(7, 17, or_[5])
    cv.set(23, 17, or_[2])

    # Front body (y=18..25)
    cv.rect(7, 18, 23, 25, wh[5])
    cv.vline(7, 18, 25, wh[6])
    cv.vline(23, 18, 25, cw[2])

    # Glossy dark visor faceplate (x=8..22, y=18..22) with adorable glowing cyan happy eyes!
    cv.rect(8, 18, 22, 22, k[0])
    cv.rect(9, 19, 21, 21, P["ink"][0])
    # Left happy eye (x=10..12, y=19..20) & Right happy eye (x=18..20, y=19..20)
    cv.hline(10, 12, 19, gl[6])
    cv.set(10, 20, tl[5])
    cv.set(12, 20, tl[5])
    cv.hline(18, 20, 19, gl[6])
    cv.set(18, 20, tl[5])
    cv.set(20, 20, tl[5])
    # Tiny cute LED smile pixel in middle
    cv.hline(14, 16, 21, tl[4])

    # Lower white bumper with orange skid guard & twin warm LED headlights
    cv.hline(8, 9, 24, yl[5])
    cv.hline(21, 22, 24, yl[5])
    cv.hline(11, 19, 24, or_[4])
    cv.hline(11, 19, 25, or_[3])

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c20-drone-pad-smart (3x2 = 48x32, Form-Class A)
# Sleek octagonal dark-slate urban drone-delivery landing station edged with
# glowing cyan perimeter lights and bold 'H' stencil.
# ---------------------------------------------------------------------------
def draw_drone_pad_smart() -> Image.Image:
    cv = Canvas(48, 32)
    sh = P["pavement"][0]
    k = P["kuro"]
    ap = P["asphalt"]
    st = P["steel"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    or_ = P["orange"]
    gr = P["green"]

    # Grounded cast shadow under octagonal docking station
    cv.shadow_rect_rounded(5, 25, 45, 30, sh)

    # Form-Class A: Foreshortened 3/4 octagonal top deck (y=3..18, 16px deep!)
    # PLUS substantial 9px vertical 3/4 front base cabinet/pedestal (y=19..27) so it has full 3D block mass!
    def oct_bounds(y: int) -> tuple[int, int]:
        # y in 3..18 (16 rows): 4-row top chamfer, 8-row straight vertical middle, 4-row bottom chamfer
        if y < 7:
            inset = (7 - y) * 2  # y=3->8, y=4->6, y=5->4, y=6->2
        elif y > 14:
            inset = (y - 14) * 2  # y=15->2, y=16->4, y=17->6, y=18->8
        else:
            inset = 0
        return 4 + inset, 43 - inset

    # First draw the 3/4 vertical front skirt / smart docking base below the lower half of the octagon!
    # For every x from 4..43, find the bottom-most y_bot of the top deck and drop vertical skirt down by 8px!
    bot_y_for_x: dict[int, int] = {}
    for y in range(3, 19):
        lx, rx = oct_bounds(y)
        for x in range(lx, rx + 1):
            bot_y_for_x[x] = max(bot_y_for_x.get(x, 0), y)

    skirt_h = 8
    for x, yb in bot_y_for_x.items():
        y_end = yb + skirt_h
        for y in range(yb + 1, y_end + 1):
            if x in (4, 43) or y == y_end:
                cv.set(x, y, k[0])
            elif x < 12:
                # Left chamfered front facet (slightly brighter)
                cv.set(x, y, k[3] if y > yb + 1 else k[0])
            elif x > 35:
                # Right chamfered front facet (shaded)
                cv.set(x, y, k[1] if y > yb + 1 else k[0])
            else:
                # Center front cabinet face (x=12..35)
                cv.set(x, y, k[2] if y > yb + 1 else k[0])

    # Detail the center front smart parcel locker & telemetry bay (x=12..35, y=20..26)
    # 1px overhang shadow at y=19 is already k[0]
    cv.box(14, 20, 27, 25, k[0], st[2])  # Automated parcel drop door hatch
    cv.hline(15, 26, 21, st[4])
    cv.hline(19, 22, 23, tl[5])  # cyan smart-lock bar
    # Right side status & cooling louver bay (x=29..34, y=20..25)
    cv.rect(29, 20, 34, 25, k[1])
    cv.set(30, 21, gr[5])  # green READY LED
    cv.set(32, 21, tl[5])  # cyan LINK LED
    cv.hline(30, 33, 23, st[3])
    cv.hline(30, 33, 24, st[2])

    # Leveling shock-absorber feet at corners
    for fx in (5, 12, 35, 42):
        yb = bot_y_for_x[fx] + skirt_h
        cv.rect(fx, yb, fx + 1, min(30, yb + 1), st[1])
        cv.set(fx, yb, st[4])

    # Draw the 16px deep 3/4 octagonal top landing deck (y=3..18)
    for y in range(3, 19):
        lx, rx = oct_bounds(y)
        for x in range(lx, rx + 1):
            if y == 3 or x == lx or x == rx:
                cv.set(x, y, k[0])
            elif y == bot_y_for_x[x]:
                # Crisp bright front/chamfered metallic rim
                cv.set(x, y, st[5] if x <= 35 else st[3])
            else:
                # Matte dark-slate anti-slip deck surface
                c = ap[2] if ((x + y) % 5 != 0) else ap[3]
                cv.set(x, y, c)

    # Glowing cyan perimeter guidance LED strips inset 2px inside the octagonal rim!
    for y in range(4, 18):
        lx, rx = oct_bounds(y)
        if y == 4:
            cv.hline(lx + 2, rx - 2, y, tl[5])
        elif y == 17:
            cv.hline(lx + 2, rx - 2, y, gl[6])
        else:
            cv.set(lx + 2, y, tl[5])
            cv.set(rx - 2, y, tl[4])

    # Four corner amber/orange aviation strobe pips on the octagonal vertices
    for cx, cy in ((12, 4), (35, 4), (12, 17), (35, 17)):
        cv.set(cx, cy, or_[5])
        cv.set(cx + (1 if cx < 24 else -1), cy, P["yellow"][5])

    # Foreshortened elliptical landing target ring around center (cx=23.5, cy=10.5, rx=10, ry=5)
    for y in range(5, 17):
        for x in range(12, 36):
            dx = (x - 23.5) / 9.5
            dy = (y - 10.5) / 4.8
            d = dx * dx + dy * dy
            if 0.76 <= d <= 1.08:
                cv.set(x, y, st[4])

    # Bold crisp high-contrast 'H' helipad stencil in center (x=20..27, y=8..13)
    h_stencil = [
        "WW....WW",
        "WW....WW",
        "WWWWWWWW",
        "WWWWWWWW",
        "WW....WW",
        "WW....WW",
    ]
    cv.bitmap(20, 8, h_stencil, {"W": wh[6]})
    # Subtle 1px dark stencil border shadow under H bars for crisp pop
    cv.hline(22, 25, 12, cw[3])

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c20-emergency-bell (2x3 = 32x48, Form-Class A)
# Iconic Seoul bright-yellow safe-alleyway emergency SOS glass shelter booth
# topped with flashing blue/red beacon, CCTV dome, and '112' button.
# ---------------------------------------------------------------------------
def draw_emergency_bell() -> Image.Image:
    cv = Canvas(32, 48)
    sh = P["pavement"][0]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    k = P["kuro"]

    # Grounded cast shadow
    cv.shadow_rect_rounded(5, 43, 29, 47, sh)

    # Grounded steel/concrete booth threshold base (x=4..27, y=42..45)
    cv.box(4, 42, 27, 45, st[0], st[3])
    cv.hline(5, 26, 43, cw[4])
    cv.hline(5, 26, 44, st[2])

    # Main Seoul Safe-Alleyway bright-yellow glass booth (x=5..26, y=5..42) — vertical straight walls!
    cv.box(5, 5, 26, 42, yl[0], yl[4])

    # Form-Class A: 6px deep 3/4 bright-yellow roof canopy (y=5..10)
    cv.rect(6, 6, 25, 9, yl[4])
    cv.hline(6, 24, 6, yl[5])
    cv.vline(6, 6, 9, yl[5])
    cv.vline(25, 6, 9, yl[3])
    cv.hline(6, 25, 10, yl[5])  # bright 1px front canopy edge
    cv.hline(6, 25, 11, yl[1])  # 1px canopy overhang shadow

    # Flashing Red / Blue Police Emergency Beacon Bar mounted on 3/4 roof (x=9..22, y=1..7)
    cv.box(9, 2, 22, 7, k[0], st[3])
    # Left Red Strobe (x=10..14, y=3..5)
    cv.rect(10, 3, 14, 5, rd[3])
    cv.hline(11, 13, 3, rd[5])
    cv.set(12, 4, wh[6])
    # Center chrome divider (x=15..16)
    cv.rect(15, 3, 16, 5, wh[5])
    # Right Blue Strobe (x=17..21, y=3..5)
    cv.rect(17, 3, 21, 5, bl[3])
    cv.hline(18, 20, 3, bl[5])
    cv.set(19, 4, wh[6])
    # Beacon base shadow on yellow roof
    cv.hline(10, 21, 7, yl[2])

    # Upper yellow header fascia (y=12..18) with dark-navy '112' police banner + white CCTV dome!
    cv.rect(6, 12, 25, 18, yl[4])
    cv.rect(7, 12, 19, 17, nv[0])
    cv.rect(8, 13, 18, 16, nv[1])
    # Crisp 4px-tall pixel '112' inside padded 6px navy box (1px navy margin top/bottom/sides!)
    txt_112 = [
        ".1..1.222",
        "11.11...2",
        ".1..1..2.",
        ".1..1.222",
    ]
    cv.bitmap(9, 13, txt_112, {"1": wh[6], "2": yl[5]})

    # White CCTV security dome camera mounted on upper-right eave (x=21..25, y=12..17)
    cv.rect(21, 12, 25, 14, wh[6])
    cv.hline(21, 25, 14, cw[3])
    # Black glass hemisphere lens below white dome housing
    cv.rect(22, 15, 24, 16, k[0])
    cv.set(22, 15, gl[5])  # lens glint

    # Booth front & glass enclosure (y=18..41):
    # Thick bright-yellow left/right steel corner pillars (x=6..7 and x=24..25)
    cv.rect(6, 18, 7, 41, yl[4])
    cv.vline(6, 18, 41, yl[5])
    cv.rect(24, 18, 25, 41, yl[3])
    cv.vline(25, 18, 41, yl[2])

    # Tinted safety glass booth interior (x=8..23, y=18..41)
    cv.rect(8, 18, 23, 41, gl[2])
    # Glass side panels (x=8..10 and x=21..23) with diagonal sky reflections
    cv.rect(8, 18, 10, 41, gl[3])
    cv.rect(21, 18, 23, 41, gl[2])
    for dy in range(5):
        cv.set(8 + (dy // 2), 21 + dy, gl[6])
        cv.set(21 + (dy // 2), 26 + dy, gl[5])

    # Interior central SOS Emergency Intercom Column visible inside booth (x=11..20, y=19..41)
    cv.box(11, 19, 20, 41, st[1], wh[5])
    cv.rect(12, 20, 19, 23, yl[4])  # yellow SOS top plaque
    # Speaker grille dots
    for sx in (13, 15, 17):
        cv.set(sx, 21, k[1])
        cv.set(sx, 22, k[1])

    # Big glowing red circular SOS emergency push-button (x=13..18, y=25..30)
    btn = [
        ".YYYY.",
        "YRRRRY",
        "YROWRY",
        "YRRRRY",
        "YDDDDY",
        ".YYYY.",
    ]
    cv.bitmap(
        13,
        25,
        btn,
        {
            "Y": yl[4],
            "R": rd[3],
            "O": or_[4],
            "W": wh[6],
            "D": rd[1],
        },
    )

    # Lower blue/yellow 'SOS' safety stripe on interior pillar & booth glass kick-rail
    cv.rect(12, 32, 19, 35, bl[3])
    cv.hline(13, 18, 33, wh[6])
    cv.hline(8, 23, 37, yl[4])  # mid-lower yellow safety glass mullion bar
    cv.hline(8, 23, 38, yl[2])
    # Interior floor visible at bottom of glass (y=39..41)
    cv.rect(8, 39, 23, 41, st[3])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c20-weather-station (2x3 = 32x48, Form-Class C)
# Clean white municipal urban micro-weather telemetry mast topped with
# spinning cup anemometer, solar panel, and cylindrical rain gauge.
# ---------------------------------------------------------------------------
def draw_weather_station() -> Image.Image:
    cv = Canvas(32, 48)
    sh = P["pavement"][0]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    cn = P["concrete"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    or_ = P["orange"]
    gr = P["green"]
    k = P["kuro"]

    # Grounded cast shadow
    cv.shadow_rect_rounded(5, 43, 29, 47, sh)

    # Municipal concrete equipment pad (x=5..27, y=38..45) with 4px 3/4 top surface
    cv.box(5, 38, 27, 45, cn[0], cn[3])
    cv.rect(6, 39, 26, 41, cn[5])
    cv.hline(6, 25, 39, cn[6])
    cv.hline(6, 26, 42, cn[6])  # bright 1px front curb lip
    cv.hline(6, 26, 43, cn[2])
    cv.hline(6, 26, 44, cn[1])

    # Central white tubular steel telemetry mast (x=13..16, y=6..41)
    # Cylindrical shading: outline cw[0], highlight wh[6], mid cw[4], shadow cw[2]
    cv.rect(13, 6, 16, 40, cw[0])
    cv.vline(14, 6, 40, wh[6])
    cv.vline(15, 6, 40, cw[3])
    # Mast base flange plate on concrete pad (x=11..18, y=39..41)
    cv.rect(11, 39, 18, 41, st[2])
    cv.hline(12, 17, 39, st[5])
    cv.set(12, 40, st[0])
    cv.set(17, 40, st[0])

    # Upper horizontal sensor cross-arm (x=6..25, y=6..7)
    cv.hline(6, 25, 6, cw[5])
    cv.hline(6, 25, 7, cw[1])
    # Diagonal mast gusset struts
    cv.set(11, 8, cw[2])
    cv.set(12, 9, cw[2])
    cv.set(18, 8, cw[2])
    cv.set(17, 9, cw[2])

    # Top-Left (x=4..12, y=1..6): 3-Cup Spinning Anemometer
    cv.vline(8, 2, 6, st[2])
    cv.set(8, 1, wh[6])
    cv.hline(5, 11, 3, st[4])
    # Left cup (hollow scoop), Center-front cup, Right cup
    cv.rect(3, 2, 5, 4, cw[0])
    cv.set(4, 2, wh[6])
    cv.set(4, 3, st[2])
    cv.rect(7, 3, 9, 5, cw[0])
    cv.set(8, 4, wh[6])
    cv.rect(11, 2, 13, 4, cw[0])
    cv.set(12, 2, wh[6])
    cv.set(12, 3, cw[4])

    # Top-Right (x=18..27, y=1..6): Aerodynamic Wind Vane (pointer + bright orange tail fin!)
    cv.vline(22, 3, 6, st[2])
    cv.hline(18, 26, 3, st[5])
    # Arrow tip pointing left (x=17..19)
    cv.set(17, 3, st[1])
    cv.set(18, 2, st[4])
    cv.set(18, 4, st[1])
    # Bright orange high-vis tail fin on right (x=24..28, y=1..4) with dark contour
    cv.box(24, 1, 28, 4, or_[0], or_[4])
    cv.hline(25, 27, 2, or_[5])

    # Mid-Left (x=5..11, y=11..20): Multi-plate white Stevenson Radiation Shield
    cv.hline(10, 13, 16, st[3])  # mounting arm
    # Louvered cylindrical stack with rounded 3/4 top cap
    cv.hline(6, 10, 11, cw[0])
    cv.hline(6, 10, 12, wh[6])  # top cap
    for sy in range(13, 20):
        if sy % 2 == 1:
            cv.hline(5, 11, sy, wh[5])
            cv.set(5, sy, cw[0])
            cv.set(11, sy, cw[0])
            cv.set(6, sy, wh[6])
        else:
            cv.hline(6, 10, sy, cw[1])
    cv.hline(6, 10, 20, cw[0])

    # Mid-Right (x=17..27, y=12..20): Tilted Photovoltaic Solar Telemetry Panel
    cv.hline(16, 18, 16, st[2])  # mounting bracket
    cv.box(18, 12, 27, 20, cw[0], nv[2])
    cv.hline(19, 26, 12, wh[6])  # crisp white top bezel
    cv.rect(19, 13, 26, 19, bl[2])
    cv.vline(22, 13, 19, gl[4])
    cv.hline(19, 26, 16, nv[3])
    cv.set(20, 14, gl[6])
    cv.set(21, 15, gl[5])

    # Telemetry data-logger box on mast (x=11..18, y=22..31) with 3px 3/4 top lid
    cv.box(11, 22, 18, 31, cw[0], wh[5])
    cv.rect(12, 23, 17, 24, wh[6])
    cv.hline(12, 17, 25, cw[2])
    cv.vline(12, 26, 30, wh[6])
    cv.set(13, 27, gr[5])  # green telemetry active LED
    cv.set(15, 27, bl[4])

    # Lower-Right on concrete pad (x=19..26, y=27..40): Cylindrical Rain Gauge with 4px 3/4 Ellipse Funnel Cap!
    # Cylinder width 8px (x=19..26)
    # 4px elliptical top funnel (y=27..30) — textbook view34-guide "column: ellipse cap"
    funnel = [
        "..WWWW..",
        ".WDDDDW.",
        "WDDDDDDW",
        ".WWWWWW.",
    ]
    cv.bitmap(19, 27, funnel, {"W": wh[6], "D": k[2]})
    cv.set(19, 28, cw[0])
    cv.set(26, 28, cw[0])
    cv.set(19, 29, cw[0])
    cv.set(26, 29, cw[0])
    # Cylindrical white/stainless rain collector barrel (y=31..40)
    for ry in range(31, 41):
        cv.set(19, ry, cw[0])
        cv.set(20, ry, cw[4])
        cv.set(21, ry, wh[6])
        cv.set(22, ry, wh[5])
        cv.set(23, ry, cw[4])
        cv.set(24, ry, cw[3])
        cv.set(25, ry, cw[2])
        cv.set(26, ry, cw[0])
    # Stainless band & water-level sight glass tick marks
    cv.hline(20, 25, 35, st[3])
    cv.vline(23, 32, 38, gl[4])
    cv.hline(20, 25, 40, cw[0])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c20-pet-bottle-ai-vm (2x3 = 32x48, Form-Class A)
# Trendy pastel-mint and white Korean smart AI recycling reverse-vending
# machine (Nephron-style) with glowing touch screen and round bottle chute.
# ---------------------------------------------------------------------------
def draw_pet_bottle_ai_vm() -> Image.Image:
    cv = Canvas(32, 48)
    sh = P["pavement"][0]
    tl = P["teal"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    st = P["steel"]
    k = P["kuro"]

    # Grounded cast shadow
    cv.shadow_rect_rounded(5, 43, 29, 47, sh)

    # Main Nephron-style AI recycling kiosk cabinet (x=4..27, y=4..45) — vertical parallel sides!
    cv.box(4, 4, 27, 45, tl[0], wh[5])

    # Form-Class A: 7px deep 3/4 rectangular top roof plane (y=4..10)
    # Stylish two-tone pastel-mint & crisp white 3/4 roof deck
    cv.rect(5, 5, 26, 9, tl[5])
    cv.rect(7, 6, 24, 8, wh[5])
    cv.hline(5, 25, 5, tl[5])
    cv.hline(5, 26, 10, wh[6])  # bright 1px front roof lip
    cv.hline(5, 26, 11, tl[2])  # 1px overhang shadow

    # Pastel-mint smart header fascia (y=12..17)
    cv.rect(5, 12, 26, 17, tl[4])
    cv.vline(5, 12, 17, tl[5])
    cv.vline(26, 12, 17, tl[3])
    # Cute green eco-leaf badge on left (x=7..10, y=13..16)
    leaf = [
        "..GG",
        ".GLL",
        "GLLG",
        "GG..",
    ]
    cv.bitmap(7, 13, leaf, {"G": gr[3], "L": gr[5]})
    # Crisp white 'PET' badge on pastel-mint header (x=13..24, y=13..16)
    pet_txt = [
        "PPP.EEE.TTT",
        "P.P.E....T.",
        "PPP.EEE..T.",
        "P...EEE..T.",
    ]
    # Make 'E' middle bar 2px so E reads super cleanly: EEE / E.. / EE. / EEE
    pet_txt = [
        "PPP.EEE.TTT",
        "P.P.E....T.",
        "PPP.EE...T.",
        "P...EEE..T.",
    ]
    cv.bitmap(13, 13, pet_txt, {"P": wh[6], "E": wh[6], "T": wh[6]})

    # Clean white upper-middle interactive facade (y=18..31)
    cv.rect(5, 18, 26, 31, wh[5])
    cv.vline(5, 18, 31, wh[6])
    cv.vline(6, 18, 31, wh[6])
    cv.vline(25, 18, 31, cw[3])
    cv.vline(26, 18, 31, cw[2])

    # Left: Glowing Interactive AI Touchscreen (x=7..15, y=19..29)
    cv.box(7, 19, 15, 29, cw[1], gl[3])
    cv.rect(8, 20, 14, 28, bl[4])
    # Screen UI: pastel header bar, white reward card, green point check
    cv.hline(8, 14, 20, tl[5])
    cv.rect(9, 22, 13, 25, wh[6])
    cv.hline(10, 12, 23, gr[4])
    cv.set(11, 24, tl[4])
    cv.hline(9, 13, 27, gl[6])

    # Right: Iconic Round Illuminated Bottle Insertion Chute (x=17..24, y=20..27)
    # Plus tiny AI vision camera lens at y=19
    cv.set(20, 19, k[0])
    cv.set(21, 19, tl[5])
    chute = [
        "..GGGG..",
        ".GLLLLG.",
        "GLKKKKLG",
        "GLKDDKLG",
        "GLKDDKLG",
        "GLKKKKLG",
        ".GLLLLG.",
        "..GGGG..",
    ]
    cv.bitmap(
        17,
        20,
        chute,
        {
            "G": tl[4],
            "L": gr[5],
            "K": k[0],
            "D": k[1],
        },
    )
    # Receipt / point card slot below chute (x=18..23, y=29)
    cv.hline(18, 23, 29, st[2])
    cv.hline(19, 22, 30, cw[4])

    # Lower pastel-mint storage bin door (y=32..42) with vertical PET inspection window!
    cv.hline(5, 26, 32, tl[2])  # door seam
    cv.rect(5, 33, 26, 42, tl[4])
    cv.vline(5, 33, 42, tl[5])
    cv.vline(26, 33, 42, tl[2])

    # Vertical clear window showing translucent crushed PET bottles inside (x=8..13, y=34..41)
    cv.box(8, 34, 13, 41, tl[1], gl[2])
    # Translucent crushed clear/sky PET bottles & blue caps inside bin
    cv.rect(9, 37, 10, 40, gl[5])
    cv.set(9, 36, bl[4])
    cv.rect(11, 38, 12, 40, wh[6])
    cv.set(12, 37, tl[5])
    cv.set(10, 39, wh[6])

    # Crisp white recycling circle emblem on right side of mint lower door (x=17..22, y=35..40)
    rec = [
        ".WWWW.",
        "W....W",
        "W.GG.W",
        "W.GG.W",
        ".WWWW.",
    ]
    cv.bitmap(17, 35, rec, {"W": wh[6], "G": tl[5]})

    # Recessed dark steel kick-base (y=43..44)
    cv.rect(5, 43, 26, 44, k[1])
    cv.hline(6, 25, 44, k[2])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c20-ev-battery-swap (3x3 = 48x48, Form-Class A)
# Sleek matte-charcoal and glowing emerald-green urban e-scooter battery-
# swapping kiosk (Gogoro/D-Station style) packed with 8 lit battery slots.
# ---------------------------------------------------------------------------
def draw_ev_battery_swap() -> Image.Image:
    cv = Canvas(48, 48)
    sh = P["pavement"][0]
    k = P["kuro"]
    st = P["steel"]
    gr = P["green"]
    ln = P["lawn"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]

    # Grounded bottom-right cast shadow
    cv.shadow_rect_rounded(5, 43, 45, 47, sh)

    # Heavy diamond-plate steel base platform / scooter step plinth (x=3..44, y=42..45)
    cv.box(3, 42, 44, 45, k[0], st[2])
    cv.hline(4, 43, 43, st[4])
    for dx in range(5, 43, 3):
        cv.set(dx, 44, st[3])
    # Emerald-green safety corner bumpers on plinth
    cv.rect(4, 43, 6, 44, gr[4])
    cv.rect(41, 43, 43, 44, gr[4])

    # Main wide matte-charcoal battery-swapping kiosk cabinet (x=4..43, y=4..42) — vertical straight walls!
    cv.box(4, 4, 43, 42, k[0], k[2])

    # Form-Class A: 8px deep 3/4 rectangular matte-charcoal top roof plane (y=4..11)
    cv.rect(5, 5, 42, 10, k[3])
    cv.hline(5, 41, 5, k[4])
    cv.vline(5, 5, 10, k[4])
    cv.vline(42, 5, 10, k[2])
    # Recessed roof HVAC / smart LTE telemetry module on top plane (x=14..33, y=6..8)
    cv.box(14, 6, 33, 8, k[1], k[4])
    cv.hline(15, 32, 6, st[4])
    # Small black/emerald LTE shark-fin antenna on right roof (x=37..39, y=2..6)
    cv.rect(37, 3, 39, 6, k[0])
    cv.vline(38, 2, 5, k[4])
    cv.set(38, 3, gr[5])

    # Crisp 1px front bevel of 3/4 top deck (y=11) + glowing emerald canopy LED strip (y=12) + eave shadow (y=13)
    cv.hline(5, 42, 11, st[4])
    cv.hline(6, 41, 12, gr[5])
    cv.hline(12, 35, 12, gr[5])
    cv.set(6, 12, gr[4])
    cv.set(41, 12, gr[4])
    cv.hline(5, 42, 13, k[0])

    # Front cabinet body framing (y=14..41)
    cv.rect(5, 14, 42, 41, k[2])
    cv.vline(5, 14, 41, k[3])  # left chamfer highlight
    cv.vline(6, 14, 41, gr[4])  # vertical glowing emerald accent strip on left bezel
    cv.vline(41, 14, 41, gr[3])  # vertical glowing emerald accent strip on right bezel
    cv.vline(42, 14, 41, k[1])

    # Upper Smart Control & Brand Header (x=8..39, y=14..21)
    cv.rect(8, 14, 39, 21, k[1])
    # Left: Glowing Emerald Lightning-Bolt EV Emblem (x=9..15, y=15..20)
    bolt = [
        "...GGG",
        "..GLL.",
        ".GLL..",
        ".GGGG.",
        "..LLG.",
        ".GG...",
    ]
    cv.bitmap(9, 15, bolt, {"G": gr[4], "L": gr[5]})
    cv.set(12, 17, wh[6])

    # Center: Bright Smart Touchscreen Display (x=17..30, y=15..20)
    cv.box(17, 15, 30, 20, k[0], gl[2])
    cv.rect(18, 16, 29, 19, gl[3])
    # Mini battery bars & UI on screen
    cv.hline(19, 28, 16, tl[5])
    cv.rect(19, 18, 21, 19, gr[5])
    cv.rect(23, 18, 25, 19, gr[5])
    cv.rect(27, 18, 28, 19, wh[6])

    # Right: Contactless NFC Card / Phone Reader Pad (x=32..38, y=15..20)
    cv.box(32, 15, 38, 20, k[0], k[2])
    cv.rect(34, 17, 36, 18, tl[5])
    cv.set(35, 17, wh[6])

    # Horizontal divider shelf between screen and 8-slot battery matrix
    cv.hline(7, 40, 22, k[0])
    cv.hline(7, 40, 23, k[3])

    # 8 Lit Battery Slots arranged in a crisp 4 columns x 2 rows matrix (x=8..39, y=24..39)
    # 4 columns: x0 in [8, 16, 24, 32], each slot 7px wide x 7px tall!
    # 2 rows: y0 in [24, 32]
    slot_xs = [8, 16, 24, 32]
    slot_ys = [24, 32]
    for r_idx, sy in enumerate(slot_ys):
        for c_idx, sx in enumerate(slot_xs):
            # Dark recessed docking chamber (7x7: sx..sx+6, sy..sy+6)
            cv.rect(sx, sy, sx + 6, sy + 6, k[0])
            # All 8 slots are lit! Make 7 emerald-green fully-charged Gogoro-style battery packs
            # and 1 cyan-emerald active swap/ready lit slot (r=0, c=3) for rich visual realism
            is_active = (r_idx == 0 and c_idx == 3)
            ring_hi = tl[5] if is_active else gr[5]
            ring_mid = tl[4] if is_active else gr[4]
            core_hi = gl[6] if is_active else ln[5]

            # Rounded glowing battery pack top face (5x5 inside 7x7 bay: sx+1..sx+5, sy+1..sy+5)
            pack = [
                ".HHH.",
                "HKKKH",
                "HKWKH",
                "HKKKH",
                ".MMM.",
            ]
            cv.bitmap(
                sx + 1,
                sy + 1,
                pack,
                {
                    "H": ring_hi,
                    "M": ring_mid,
                    "K": k[2],
                    "W": core_hi,
                },
            )
            # Tiny status LED pip above-left of each bay
            cv.set(sx + 3, sy, wh[6] if is_active else gr[5])

    # Lower ventilation louvers at bottom of charcoal cabinet (y=40..41)
    for vx in range(9, 39, 2):
        cv.set(vx, 40, k[0])

    return cv.img


SPECS = [
    ("mo2k-c20-air-quality-mon", 2, 3, "B", "도심 미세먼지 신호등", draw_air_quality_mon),
    ("mo2k-c20-aed-outdoor-box", 2, 3, "A", "옥외 AED 자동심장충격기", draw_aed_outdoor_box),
    ("mo2k-c20-flood-barrier-g", 3, 2, "A", "지하상가 차수판·모래주머니", draw_flood_barrier_g),
    ("mo2k-c20-solar-bench-usb", 3, 2, "A", "태양광 무선충전 스마트벤치", draw_solar_bench_usb),
    ("mo2k-c20-delivery-bot-sw", 2, 2, "A", "자율주행 6륜 배달로봇", draw_delivery_bot_sw),
    ("mo2k-c20-drone-pad-smart", 3, 2, "A", "드론 택배 이착륙 패드", draw_drone_pad_smart),
    ("mo2k-c20-emergency-bell", 2, 3, "A", "안심귀갓길 비상벨 부스", draw_emergency_bell),
    ("mo2k-c20-weather-station", 2, 3, "C", "공원 자동 기상관측소", draw_weather_station),
    ("mo2k-c20-pet-bottle-ai-vm", 2, 3, "A", "AI 페트병 무인회수기", draw_pet_bottle_ai_vm),
    ("mo2k-c20-ev-battery-swap", 3, 3, "A", "전기이륜차 배터리 스테이션", draw_ev_battery_swap),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 280
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c20_b09 (4x Nearest-Neighbor QA Sheet | Palette: fable-city | 10/10)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, gw, gh, fcls, img) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * cell_w
        cy = header_h + pad + r * cell_h

        # Card background & subtle checker tile grid
        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 5, cy + cell_h - 5], fill=(44, 46, 58, 255), outline=(74, 78, 94, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ox = cx + (cell_w - up.width) // 2 - 14
        oy = cy + 16 + (196 - up.height) // 2

        # Draw subtle 16px*4 (=64px) tile grid behind sprite
        for gy in range(gh):
            for gx in range(gw):
                bg = (58, 60, 74, 255) if (gx + gy) % 2 == 0 else (50, 52, 66, 255)
                tx = ox + gx * 16 * scale
                ty = oy + gy * 16 * scale
                draw.rectangle([tx, ty, tx + 16 * scale - 1, ty + 16 * scale - 1], fill=bg)

        sheet.alpha_composite(up, (ox, oy))
        draw.rectangle([ox - 1, oy - 1, ox + up.width, oy + up.height], outline=(110, 118, 138, 255))

        # Paste 1x actual size reference cleanly in bottom-right corner without overlapping 4x frame
        tx1 = cx + cell_w - img.width - 12
        ty1 = cy + cell_h - img.height - 10
        draw.rectangle([tx1 - 2, ty1 - 2, tx1 + img.width + 1, ty1 + img.height + 1], fill=(54, 56, 70, 255), outline=(88, 92, 110, 255))
        sheet.alpha_composite(img, (tx1, ty1))

        short_id = sid.replace("mo2k-c20-", "")
        draw.text((cx + 10, cy + cell_h - 40), f"{idx+1}. {short_id}", fill=(242, 238, 234, 255), font=font)
        draw.text(
            (cx + 10, cy + cell_h - 24),
            f"{gw}x{gh} ({img.width}x{img.height}px) | Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {
        (c[0], c[1], c[2])
        for ramp in P.values()
        for c in ramp
    }

    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, gw, gh, fcls, _ko, fn in SPECS:
        img = fn()
        assert img.size == (gw * 16, gh * 16), f"{sid}: size mismatch {img.size}"
        # Self-verify palette, binary alpha, and no pure black
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"{sid}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{sid}: pure black at ({x},{y})"
                    assert (r, g, b) in allowed_rgbs, f"{sid}: off-palette {(r,g,b)} at ({x},{y})"

        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, gw, gh, fcls, img))

    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
