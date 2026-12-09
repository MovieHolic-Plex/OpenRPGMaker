#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J15 Train Station, Platform & Rail Interior — Batch j15_b10
(전철·여행·역무원 마이크로소품 10종 — all 32x16 px / 2x1 tiles, Class C)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j15-ekiben-tea-set (32x16, 2x1, Class C)
# Traditional wrapped Japanese railway ekiben bento box beside a nostalgic retro
# poly-bottle of green tea and chopsticks.
# ==============================================================================
def gen_ekiben_tea_set() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    ms = P["moss"]
    md = P["midori"]
    nv = P["navy"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 15, 14, pv[0], pv[1])
    c.shadow_rect(17, 12, 21, 14, pv[0], pv[1])
    c.shadow_oval(26.2, 13.5, 3.6, 1.4, pv[0], pv[1])

    # --- LEFT: Traditional Kakegami-Wrapped Cedar Ekiben Bento Box (x=1..14, y=3..13) ---
    # Outer dark-wood / cedar outline around 3/4 rectangular bento box
    c.hline(2, 13, 3, wd[2])
    c.vline(1, 4, 12, wd[2])
    c.vline(14, 4, 12, wd[1])
    c.hline(2, 13, 13, wd[0])

    # 3/4 Top surface (y=4..9): exposed thin cedar box ends (x=2, 13) + traditional cream kakegami wrapper (x=3..12)
    c.vline(2, 4, 9, cd[6])
    c.vline(13, 4, 9, cd[4])
    c.fill_rect(3, 4, 12, 9, cr[6])
    c.hline(3, 12, 4, wh[6])           # crisp sunlit top-back paper edge

    # Decorative traditional railway ekiben art on kakegami wrapper:
    # Green pine/mountain motif on left + red hanko seal & navy calligraphy on right
    c.set(4, 6, fl[4])
    c.set(5, 5, fl[5])
    c.set(5, 6, fl[3])
    c.set(6, 6, fl[4])
    c.fill_rect(10, 5, 11, 6, rd[4])   # red regional ekiben seal stamp
    c.set(10, 5, rd[5])
    c.set(11, 8, nv[2])                # dark ink kanji strokes
    c.set(10, 8, nv[3])

    # Festive red-and-gold decorative tying cord (kakehimo) knotted crosswise over box!
    c.hline(2, 13, 7, rd[3])
    c.vline(8, 4, 9, rd[3])
    c.set(8, 7, yl[5])                 # bright golden knot bow center
    c.set(7, 6, rd[4])
    c.set(9, 8, rd[4])

    # 1px crisp front top crease (y=9)
    c.hline(3, 12, 9, wh[6])
    c.set(8, 9, rd[4])
    c.set(2, 9, cd[6])
    c.set(13, 9, cd[5])

    # Front vertical face of bento box (y=10..12): overhanging paper wrapper skirt + cedar box base!
    c.fill_rect(3, 10, 12, 11, cr[4])
    c.vline(3, 10, 11, cr[5])
    c.vline(2, 10, 12, cd[4])
    c.vline(13, 10, 12, cd[2])
    c.hline(3, 12, 12, cd[3])          # warm cedar wood bottom rim peeking under paper
    c.set(4, 12, cd[4])
    c.vline(8, 10, 12, rd[2])          # tying cord continuing down front face

    # --- CENTER: Waribashi Chopsticks in Paper Hashibukuro Sleeve (x=16..19, y=4..13) ---
    # Twin natural cedar chopstick ends peeking from top of paper sleeve (y=4..6)
    c.vline(17, 4, 6, cd[6])
    c.vline(18, 4, 6, cd[4])
    c.set(16, 5, wd[2])
    c.set(19, 5, wd[1])

    # Crisp white paper hashibukuro chopstick wrapper with red railway crest (y=6..12)
    c.fill_rect(17, 6, 18, 12, wh[6])
    c.vline(16, 6, 12, cw[2])
    c.vline(19, 6, 12, cw[1])
    c.hline(17, 18, 13, cw[0])
    c.hline(17, 18, 9, rd[4])          # red "御箸" seal stripe across sleeve
    c.set(18, 10, rd[3])
    c.hline(17, 18, 12, cw[3])         # 1px front bottom fold depth

    # --- RIGHT: Nostalgic Showa Retro Translucent Poly-Bottle of Tea / Pori-Chabin (x=22..29, y=2..13) ---
    # Iconic inverted emerald-green plastic mini-cup cap on top (x=24..26, y=2..4)
    c.hline(24, 26, 2, gr[5])
    c.hline(24, 26, 3, gr[4])
    c.set(24, 3, wh[6])                # glossy plastic cup-cap glint
    c.hline(24, 26, 4, gr[2])

    # Molded frosted polyethylene bottle shoulder (x=22..28, y=5..6) + tiny side spout loop (x=29, y=6..8)
    c.hline(23, 27, 5, md[6])
    c.set(24, 5, wh[6])
    c.fill_rect(22, 6, 28, 12, ms[4])
    c.vline(22, 6, 12, fl[1])
    c.vline(28, 6, 12, fl[0])
    c.hline(23, 27, 13, fl[0])

    # Characteristic tiny molded side tea-pouring spout / handle ear on right (x=29, y=6..9)
    c.vline(29, 6, 8, md[4])
    c.set(29, 6, md[6])
    c.set(29, 9, fl[1])

    # Translucent milky-jade upper plastic glow + warm sencha green tea fill inside
    c.hline(23, 27, 6, md[6])
    c.vline(23, 6, 11, ms[5])          # top-left translucent plastic highlight
    c.set(23, 6, wh[6])
    c.vline(27, 7, 12, ms[2])
    c.hline(23, 27, 12, ms[3])

    # Classic green-and-white printed "お茶" tea motif on front of poly-bottle (y=8..10)
    c.fill_rect(24, 8, 26, 10, wh[6])
    c.set(25, 9, gr[3])                # green kanji / tea leaf emblem
    c.set(26, 8, rd[4])                # tiny red blossom accent

    c.save("jp-j15-ekiben-tea-set")


# ==============================================================================
# 2. jp-j15-suica-ticket-h (32x16, 2x1, Class C)
# Green penguin-style IC transit card resting beside a tiny pink magnetic paper
# train ticket and folded timetable.
# ==============================================================================
def gen_suica_ticket_h() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["tile"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 11, 13, 14, pv[0], pv[1])
    c.shadow_rect(15, 11, 21, 14, pv[0], pv[1])
    c.shadow_rect(23, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Green Penguin-Style IC Transit Card (Suica style, x=1..12, y=4..12) ---
    # Outer dark emerald card outline
    c.stroke_rect(1, 4, 12, 11, gr[1])
    c.hline(2, 11, 12, gr[0])
    c.set(1, 4, TRANSPARENT)
    c.set(12, 4, TRANSPARENT)
    c.set(1, 12, TRANSPARENT)
    c.set(12, 12, TRANSPARENT)

    # 3/4 Card Top Face (x=2..11, y=5..10): Vibrant Suica lime-emerald + silver upper-left swoosh
    c.fill_rect(2, 5, 11, 10, fl[5])
    c.hline(2, 11, 5, fl[6])           # bright top lime highlight
    # Sleek silver-white top-left corner curve accent
    c.hline(2, 6, 5, wh[6])
    c.hline(2, 4, 6, cw[4])
    # Metallic gold IC chip pad on left (x=3..4, y=8..9)
    c.fill_rect(3, 8, 4, 9, yl[5])
    c.set(4, 9, or_[4])

    # Cute dark penguin mascot peeking on lower-right of IC card (x=8..10, y=7..10)!
    c.fill_rect(8, 7, 10, 10, kr[1])
    c.set(8, 7, fl[5])                 # round penguin head top-left
    c.set(9, 8, wh[6])                 # crisp white penguin eye/face dot
    c.set(8, 8, yl[5])                 # tiny yellow penguin beak!
    c.set(9, 10, wh[6])                # white penguin belly peek

    # 1px crisp card front PVC thickness edge (y=11)
    c.hline(2, 11, 11, cw[4])
    c.hline(5, 10, 11, gr[4])

    # --- CENTER: Tiny Pink Magnetic Paper Train Ticket / Kippu (x=14..20, y=6..12) ---
    c.stroke_rect(14, 6, 20, 11, pk[1])
    c.hline(15, 19, 12, pk[0])
    # Salmon-pink magnetic paper ticket face (x=15..19, y=7..10)
    c.fill_rect(15, 7, 19, 10, pk[5])
    c.hline(15, 19, 7, kn[5])          # sunlit top ticket margin
    # Authentic ticket-gate circular punch notch cut into left edge at (14, 9)!
    c.set(14, 9, TRANSPARENT)
    c.set(15, 9, pk[2])
    # Printed dark fare digits & station arrow on ticket face
    c.set(16, 8, kr[2])
    c.set(17, 8, kr[3])
    c.set(18, 8, kr[2])
    c.set(17, 9, pk[3])
    # 1px paper stub front edge (y=11)
    c.hline(15, 19, 11, pk[3])

    # --- RIGHT: Folded Accordion Pocket Railway Timetable Pamphlet (x=22..30, y=2..12) ---
    c.stroke_rect(22, 2, 30, 11, tl[1])
    c.hline(23, 29, 12, nv[0])

    # Pamphlet front/top cover & open accordion column (x=23..29, y=3..10)
    c.fill_rect(23, 3, 29, 10, wh[6])
    # Classic JR cobalt-blue & emerald timetable header banner (y=3..4)
    c.fill_rect(23, 3, 27, 4, bl[4])
    c.set(23, 3, bl[5])
    c.set(24, 4, wh[6])                # tiny white train glyph on header
    c.set(26, 4, yl[5])

    # Accordion vertical fold crease at x=27 separating front panel (x=23..26) & inner fold (x=28..29)
    c.vline(27, 3, 10, cw[2])
    c.vline(28, 3, 10, cw[4])
    c.vline(29, 3, 10, cw[3])

    # Color-coded express/local train departure rows on timetable grid (y=6..9)
    c.hline(24, 26, 6, gr[4])          # green local line bar
    c.set(24, 7, st[3])
    c.set(26, 7, or_[4])               # orange rapid train marker
    c.hline(24, 26, 8, cw[3])
    c.set(25, 9, rd[4])                # red limited express marker
    c.set(28, 6, bl[4])
    c.set(28, 8, st[3])

    # Multi-layered zigzag accordion folded paper edge along front bottom (y=11)
    for ax in range(23, 30):
        c.set(ax, 11, wh[5] if ax % 2 == 1 else cw[2])

    c.save("jp-j15-suica-ticket-h")


# ==============================================================================
# 3. jp-j15-station-hat-flg (32x16, 2x1, Class C)
# Crisp navy-and-gold Japanese stationmaster peaked cap beside a rolled
# green-and-red signal flag and silver whistle.
# ==============================================================================
def gen_station_hat_flg() -> None:
    c = Canvas(32, 16)
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    fl = P["foliage"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.2, 13.5, 6.0, 1.6, pv[0], pv[1])
    c.shadow_rect(15, 12, 25, 14, pv[0], pv[1])
    c.shadow_oval(28.0, 13.3, 2.6, 1.2, pv[0], pv[1])

    # --- LEFT: Crisp Navy-and-Gold Japanese Stationmaster Peaked Cap (x=1..13, y=2..13) ---
    # Flared round 3/4 navy wool crown top (x=2..12, y=2..7)
    c.hline(4, 10, 2, nv[1])
    c.hline(3, 11, 3, nv[4])
    c.set(2, 3, nv[1])
    c.set(12, 3, nv[0])
    c.fill_rect(2, 4, 12, 6, nv[3])
    c.vline(1, 4, 6, nv[0])
    c.vline(13, 4, 6, nv[0])
    # Top-left sunlit crown highlight & crisp 3/4 oval crown rim
    c.hline(3, 8, 4, nv[4])
    c.set(4, 3, nv[5])
    c.set(5, 3, nv[5])
    c.hline(3, 11, 6, nv[2])

    # Crimson piping seam + dark navy hatband + golden braid strap & winged crest (y=7..9)
    c.hline(3, 11, 7, rd[3])           # authentic JR stationmaster red crown piping!
    c.set(2, 7, nv[1])
    c.set(12, 7, nv[0])
    c.hline(2, 12, 8, nv[1])
    # Golden braided chinstrap & ornate winged railway emblem at front center (x=6..8, y=7..9)
    c.hline(3, 11, 9, yl[4])
    c.set(4, 9, yl[5])
    c.set(10, 9, or_[3])
    c.fill_rect(6, 7, 8, 8, yl[5])     # gleaming gold stationmaster badge
    c.set(7, 8, or_[4])

    # Glossy curved patent-black visor / peak projecting forward (x=3..11, y=10..12)
    c.hline(3, 11, 10, kr[2])
    c.hline(3, 11, 11, kr[1])
    c.hline(4, 10, 12, kr[0])
    c.set(2, 10, kr[0])
    c.set(12, 10, kr[0])
    # Sharp diagonal specular reflection across glossy visor
    c.set(5, 10, cw[4])
    c.set(6, 11, kr[5])

    # --- CENTER: Pair of Furled Green & Red Railway Signal Flags / Gattoki (x=15..24, y=2..13) ---
    # 1) Emerald-Green Safety Signal Flag on Wooden Staff (x=15..19, y=2..13)
    # Wooden flagstaff running along left side with brass/wood top finial (x=15..16, y=2..13)
    c.set(16, 2, yl[5])                # brass flagstaff tip finial
    c.vline(15, 3, 13, wd[2])
    c.vline(16, 3, 13, cd[6])          # sunlit wooden staff shaft
    c.set(16, 13, wd[2])
    # Furled & partially draped emerald-green cloth flag wrapped off right side of staff (x=16..19, y=3..9)
    c.fill_rect(17, 3, 18, 9, gr[4])
    c.vline(16, 3, 9, fl[5])           # bright cloth fold wrapping over wooden pole
    c.vline(19, 4, 8, gr[1])           # draped cloth tail edge on right!
    c.set(19, 5, gr[3])
    c.set(19, 6, gr[3])
    c.hline(16, 18, 6, yl[4])          # neat cord tie mid-roll
    c.hline(17, 18, 9, gr[1])

    # 2) Crimson-Red Danger Signal Flag on Wooden Staff (x=20..24, y=3..13)
    # Wooden flagstaff running along left side with top finial (x=20..21, y=3..13)
    c.set(21, 3, yl[5])                # brass flagstaff tip finial
    c.vline(20, 4, 13, wd[2])
    c.vline(21, 4, 13, cd[5])          # wooden staff shaft
    c.set(21, 13, wd[1])
    # Furled & slightly draped crimson-red cloth flag wrapped off right side of staff (x=21..24, y=4..10)
    c.fill_rect(22, 4, 23, 10, rd[3])
    c.vline(21, 4, 10, rd[5])          # bright cloth fold wrapping over wooden pole
    c.vline(24, 5, 9, mp[1])           # draped red cloth edge on right!
    c.set(24, 6, rd[4])
    c.set(24, 7, rd[3])
    c.hline(21, 23, 7, yl[4])          # cord tie mid-roll
    c.hline(22, 23, 10, mp[1])

    # --- FAR-RIGHT: Gleaming Silver Stationmaster Pea Whistle & Cord Loop (x=26..30, y=7..13) ---
    # Polished chrome snail-drum whistle body (x=26..30, y=7..11)
    c.fill_rect(27, 8, 29, 10, st[5])
    c.hline(27, 29, 7, st[2])
    c.vline(26, 8, 10, st[2])
    c.vline(30, 8, 10, st[1])
    c.hline(27, 29, 11, st[1])
    c.set(27, 8, wh[6])                # bright chrome specular glint
    c.set(28, 8, cw[5])
    c.set(28, 9, kr[1])                # dark whistle air-vent slot!
    # Whistle mouthpiece jutting bottom-left (x=26..27, y=10..11) + golden lanyard ring (x=29, y=12)
    c.set(26, 11, st[4])
    c.set(25, 11, st[2])
    c.set(29, 12, yl[5])               # brass lanyard ring
    c.set(30, 12, nv[3])               # navy whistle cord loop

    c.save("jp-j15-station-hat-flg")


# ==============================================================================
# 4. jp-j15-suitcase-omiyg (32x16, 2x1, Class C)
# Compact sky-blue wheeled travel suitcase paired with a bright souvenir paper
# gift bag from a railway trip.
# ==============================================================================
def gen_suitcase_omiyg() -> None:
    c = Canvas(32, 16)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["tile"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(3, 12, 15, 14, pv[0], pv[1])
    c.shadow_rect(17, 12, 30, 14, pv[0], pv[1])

    # --- LEFT: Compact Sky-Blue Hard-Shell 4-Wheel Travel Suitcase (x=2..14, y=1..14) ---
    # Telescopic carry handle grip & twin chrome posts at top (x=6..10, y=1..2)
    c.hline(6, 10, 1, kr[2])
    c.set(7, 1, kr[4])
    c.set(6, 2, st[5])
    c.set(10, 2, st[4])

    # Outer navy/tile outline of hard-shell case (x=2..14, y=3..12)
    c.hline(4, 12, 3, tl[1])
    c.vline(2, 4, 11, tl[1])
    c.vline(14, 4, 11, nv[0])
    c.hline(3, 13, 12, nv[0])

    # 3/4 Polycarbonate Suitcase Top Deck (x=3..13, y=4..5 -> clear top plane + dark zipper track)
    c.hline(3, 13, 4, gl[6])
    c.set(4, 4, wh[6])
    c.hline(3, 13, 5, kr[2])           # perimeter black/charcoal zipper track & top seam
    c.hline(4, 11, 5, bl[5])           # sky-blue front-top bevel

    # Molded Ribbed Sky-Blue Front Body (x=3..13, y=6..11)
    c.fill_rect(3, 6, 13, 11, bl[4])
    c.vline(3, 6, 11, gl[5])           # sunlit left rounded corner shell
    c.vline(4, 6, 10, bl[5])
    c.vline(13, 6, 11, bl[2])          # shaded right rounded edge
    # Crisp vertical molded polycarbonate ribs across front shell
    for rx in (6, 8, 10):
        c.vline(rx, 7, 10, gl[5] if rx == 6 else bl[5])
        c.vline(rx + 1, 7, 10, bl[3])

    # Cute red-and-cream railway trip luggage tag dangling near top-right corner (x=11..12, y=5..7)
    c.set(11, 5, yl[4])
    c.set(11, 6, rd[4])
    c.set(11, 7, cr[6])

    # Four sturdy dark spinner caster wheels at base (x=3..4 and x=12..13, y=13..14)
    c.fill_rect(3, 13, 4, 14, kr[1])
    c.set(3, 13, st[4])                # left wheel axle hub glint
    c.fill_rect(12, 13, 13, 14, kr[1])
    c.set(12, 13, st[3])               # right wheel axle hub glint

    # --- RIGHT: Bright Japanese Omiyage Souvenir Paper Gift Bag (x=16..29, y=3..13) ---
    # Festive vermilion-red arched paper cord handles at top (x=20..25, y=3..5)
    c.hline(21, 24, 3, rd[4])
    c.vline(20, 4, 5, rd[4])
    c.vline(25, 4, 5, rd[2])

    # 3/4 Open Gift Bag Mouth (x=17..28, y=5..6) packed with pastel wrapped regional sweet boxes!
    c.hline(17, 28, 5, wd[2])
    c.fill_rect(18, 5, 21, 6, pk[5])   # sakura mochi souvenir box corner peeking out!
    c.set(19, 5, wh[6])
    c.fill_rect(22, 5, 25, 6, gr[5])   # matcha sweet tin peeking out!
    c.set(23, 5, yl[5])                # gold ribbon tie on sweet box
    c.fill_rect(26, 5, 27, 6, wh[6])   # crisp tissue paper

    # Crisp Cream-and-Vermilion Paper Gift Bag Body with 3/4 Right Side Gusset (x=16..29, y=6..13)
    c.vline(16, 6, 12, wd[2])
    c.vline(29, 6, 12, wd[1])
    c.hline(17, 28, 13, wd[1])

    # Sunlit front face of souvenir bag (x=17..26, y=7..12) + shaded folded right gusset (x=27..28, y=7..12)
    c.fill_rect(17, 7, 26, 12, cr[6])
    c.hline(17, 26, 7, wh[6])          # sharp front bag lip highlight
    c.vline(27, 6, 12, cr[3])          # 3/4 side gusset fold crease
    c.vline(28, 6, 12, cr[4])

    # Festive Japanese Souvenir Bag Graphic: Red Sun Circle + White-Capped Blue Mt. Fuji / Gold Wave!
    c.fill_rect(20, 8, 23, 10, rd[4])  # bright vermilion sun emblem
    c.set(20, 8, rd[5])
    c.hline(20, 23, 10, wh[6])         # snowy mountain peak silhouette
    c.hline(19, 24, 11, bl[4])         # cobalt mountain base
    c.hline(17, 26, 12, rd[3])         # decorative vermilion bottom band
    c.set(25, 9, yl[5])                # gold foil hanko stamp seal

    c.save("jp-j15-suitcase-omiyg")


# ==============================================================================
# 5. jp-j15-commuter-brief (32x16, 2x1, Class C)
# Dark leather Japanese commuter briefcase beside a folded morning newspaper and
# warm canned coffee.
# ==============================================================================
def gen_commuter_brief() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    st = P["steel"]
    kr = P["kuro"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 14, 14, pv[0], pv[1])
    c.shadow_rect(16, 11, 24, 14, pv[0], pv[1])
    c.shadow_oval(27.8, 13.5, 2.8, 1.3, pv[0], pv[1])

    # --- LEFT: Dark Espresso-Leather Salaryman Commuter Briefcase (x=1..13, y=2..13) ---
    # Structured leather arch handle + brass D-rings at top (x=5..9, y=2..4)
    c.hline(6, 8, 2, dw[3])
    c.set(6, 2, wd[4])
    c.set(5, 3, dw[2])
    c.set(9, 3, dw[1])
    c.set(5, 4, yl[5])                 # left brass handle ring
    c.set(9, 4, yl[4])                 # right brass handle ring

    # Briefcase outer dark espresso leather contour (x=1..13, y=4..13)
    c.hline(2, 12, 4, dw[1])
    c.vline(1, 5, 12, dw[1])
    c.vline(13, 5, 12, dw[0])
    c.hline(2, 12, 13, dw[0])

    # 3/4 Top Leather Flap Plane (x=2..12, y=5..6 -> 2px burnished top leather + 1px front ridge)
    c.hline(2, 12, 5, wd[4])
    c.hline(3, 8, 5, wd[5])            # warm top-left leather sheen
    c.hline(2, 12, 6, wd[3])

    # Front Leather Flap Overhang (y=7..8) + Lower Briefcase Body (y=9..12)
    c.fill_rect(2, 7, 12, 8, dw[4])
    c.hline(2, 12, 9, dw[1])           # crisp shadow line under front leather flap!
    c.fill_rect(2, 10, 12, 12, dw[3])
    c.vline(2, 6, 12, wd[4])           # sunlit left leather edge stitch
    c.vline(12, 6, 12, dw[2])          # right gusset thickness

    # Twin Gleaming Brass Buckle Clasps securing the briefcase flap (x=4 and x=10, y=8..9)!
    c.vline(4, 8, 9, yl[5])
    c.set(4, 9, or_[4])
    c.vline(10, 8, 9, yl[5])
    c.set(10, 9, or_[4])

    # --- CENTER: Folded Morning Newspaper / Chokan (x=15..23, y=6..12) ---
    c.stroke_rect(15, 6, 23, 11, cw[0])
    c.hline(16, 22, 12, tl[0])

    # 3/4 Top Newsprint Page (x=16..22, y=7..10)
    c.fill_rect(16, 7, 22, 10, wh[5])
    c.hline(16, 22, 7, wh[6])
    # Classic blue Japanese morning newspaper masthead bar & headline photo
    c.hline(16, 19, 7, bl[4])
    c.set(16, 7, bl[5])
    c.fill_rect(20, 8, 21, 9, st[3])   # front-page monochrome photo box
    c.hline(16, 18, 8, cw[2])          # crisp headline text rule
    c.hline(16, 18, 9, cw[3])
    c.hline(16, 21, 10, cw[4])

    # Thick multi-sheet folded newspaper front edge (y=11)
    c.hline(16, 22, 11, cw[2])
    c.set(17, 11, wh[5])
    c.set(19, 11, wh[5])
    c.set(21, 11, wh[4])

    # --- RIGHT: Warm Hot-Vending Canned Coffee (x=25..30, y=4..13) ---
    # 3/4 Elliptical Silver Pull-Tab Can Top (x=25..30, y=4..6)
    c.hline(26, 29, 4, cw[4])
    c.hline(25, 30, 5, cw[5])
    c.set(25, 5, st[2])
    c.set(30, 5, st[1])
    c.set(26, 5, wh[6])                # rim glint
    c.set(28, 5, kr[1])                # dark pull-tab opening
    c.hline(26, 29, 6, wh[6])

    # Warm Roasted-Gold & Espresso Coffee Can Body with Red "HOT" Band (x=25..30, y=7..13)
    c.fill_rect(25, 7, 30, 12, or_[4])
    c.vline(25, 6, 12, wd[2])
    c.vline(30, 6, 12, dw[1])
    c.hline(26, 29, 13, dw[1])

    # Metallic golden-roast sheen on left + dark espresso center badge + red warm-drink band
    c.vline(26, 7, 11, yl[5])
    c.fill_rect(27, 8, 29, 10, dw[3])  # dark roast emblem band
    c.set(27, 9, yl[5])                # gold coffee bean/crest icon
    c.set(28, 9, wh[6])
    c.hline(26, 29, 12, rd[4])         # iconic red Japanese vending "あったか〜い" hot band!
    c.set(29, 12, rd[3])

    c.save("jp-j15-commuter-brief")


# ==============================================================================
# 6. jp-j15-train-strap-sp (32x16, 2x1, Class C)
# Collectible white commuter train hanging strap beside a vintage steel
# ticket-punch clipper and route plate.
# ==============================================================================
def gen_train_strap_sp() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(5.8, 13.5, 4.4, 1.4, pv[0], pv[1])
    c.shadow_oval(14.8, 13.4, 3.6, 1.3, pv[0], pv[1])
    c.shadow_rect(20, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Collectible White Commuter Train Hanging Strap / Tsurikawa (x=1..9, y=2..13) ---
    # Brushed steel pipe clamp + woven charcoal nylon strap at top (x=4..6, y=2..6)
    c.hline(4, 6, 2, st[5])
    c.set(4, 2, wh[6])
    c.hline(4, 6, 3, st[2])
    c.fill_rect(4, 4, 6, 6, kr[3])
    c.vline(4, 4, 6, kr[4])
    c.vline(6, 4, 6, kr[1])
    c.set(5, 5, wh[6])                 # gleaming silver strap rivet!

    # Iconic Rounded-Triangle White Plastic Commuter Hand Ring with Real Hollow Center! (x=1..9, y=6..13)
    # Stepped triangular outer contour + hollow center hole (x=4..6, y=9..10)
    c.hline(4, 6, 6, cw[2])
    c.hline(3, 7, 7, wh[6])
    c.set(3, 7, cw[2])
    c.set(7, 7, cw[1])

    c.hline(2, 8, 8, wh[6])
    c.set(2, 8, cw[2])
    c.set(8, 8, cw[1])
    c.set(5, 8, cw[1])                 # inner hole top shadow

    # Rows y=9..10: wide left & right white plastic grips with genuine TRANSPARENT center hole!
    for ry in (9, 10):
        c.set(1, ry, cw[1])
        c.set(2, ry, wh[6])
        c.set(3, ry, cw[3])
        # x=4..6 stays TRANSPARENT so floor shows right through the tsurikawa ring!
        c.set(7, ry, wh[5])
        c.set(8, ry, cw[3])
        c.set(9, ry, cw[0])

    # Bottom horizontal grip bar of triangular strap (y=11..13)
    c.hline(2, 8, 11, wh[6])
    c.set(1, 11, cw[1])
    c.set(9, 11, cw[0])
    c.hline(2, 8, 12, cw[3])           # 1px 3/4 front tube underside shading
    c.hline(2, 8, 13, cw[0])           # dark outer bottom rim

    # --- CENTER: Vintage Steel Conductor's Ticket-Punch Clipper / Kaisatsu-basami (x=11..18, y=4..13) ---
    # Heavy steel punch jaws at top-left (x=12..15, y=4..7) with open punch mouth notch
    c.hline(12, 14, 4, st[5])
    c.set(12, 4, wh[6])
    c.set(15, 5, st[4])
    c.set(12, 5, st[3])
    c.set(13, 5, TRANSPARENT)          # open ticket-clipper jaw gap!
    c.fill_rect(12, 6, 15, 7, st[4])
    c.set(13, 6, wh[6])
    c.set(11, 6, st[1])
    c.set(16, 7, st[1])

    # Brass/steel center hinge pivot (x=14, y=7..8)
    c.set(14, 7, yl[5])
    c.set(14, 8, st[2])

    # Twin splayed steel plier handles with characteristic conductor finger-loop at bottom-right!
    # Left handle leg (x=12..13, y=8..13)
    c.vline(12, 8, 12, st[5])
    c.vline(13, 8, 12, st[2])
    c.vline(11, 8, 12, st[1])
    c.set(12, 13, st[1])
    # Right handle leg curving into finger ring (x=15..18, y=8..12)
    c.set(15, 8, st[5])
    c.set(16, 9, st[5])
    c.set(15, 9, st[2])
    c.set(17, 10, st[5])
    c.set(18, 10, st[1])
    c.set(18, 11, st[4])
    c.set(17, 12, st[4])
    c.set(16, 12, st[2])
    c.set(16, 11, TRANSPARENT)         # hollow conductor finger loop!

    # --- RIGHT: Enamel Train Destination Route Plate / Sabo (x=19..30, y=5..12) ---
    # Classic rectangular JR cobalt-and-white enameled steel destination board in 3/4 view
    c.stroke_rect(19, 5, 30, 11, nv[1])
    c.hline(20, 29, 12, nv[0])

    # Top mounting hanger tabs at corners (x=20 and x=29, y=4)
    c.set(20, 4, st[4])
    c.set(29, 4, st[3])

    # Crisp white enamel top face (x=20..29, y=6..10) + cobalt blue route stripe (y=10)
    c.fill_rect(20, 6, 29, 9, wh[6])
    c.hline(20, 29, 10, bl[4])
    c.set(20, 10, bl[5])

    # Bold blue station kanji blocks on left & right + red bidirectional express arrow in center!
    c.fill_rect(21, 7, 22, 8, nv[2])   # origin station kanji
    c.hline(24, 25, 8, rd[4])          # red rapid route arrow
    c.set(25, 7, rd[3])
    c.fill_rect(27, 7, 28, 8, nv[2])   # destination station kanji

    # 1px 3/4 front steel plate thickness (y=11)
    c.hline(20, 29, 11, cw[3])
    c.hline(26, 29, 11, tl[3])

    c.save("jp-j15-train-strap-sp")


# ==============================================================================
# 7. jp-j15-rail-lantern-s (32x16, 2x1, Class C)
# Classic Japanese railway signalman's steel tri-color handheld lantern beside
# crisp white conductor gloves.
# ==============================================================================
def gen_rail_lantern_s() -> None:
    c = Canvas(32, 16)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(8.0, 13.6, 5.2, 1.5, pv[0], pv[1])
    c.shadow_rect(17, 12, 30, 14, pv[0], pv[1])

    # --- LEFT: Classic Steel Tri-Color Railway Signalman's Handheld Lantern (x=2..14, y=1..13) ---
    # Arched steel wire bail carry handle (x=5..11, y=1..3)
    c.hline(6, 10, 1, st[5])
    c.set(7, 1, wh[6])
    c.vline(5, 2, 3, st[4])
    c.vline(11, 2, 3, st[2])

    # Domed vented steel chimney hood with brass finial knob (x=4..12, y=3..5)
    c.set(8, 2, yl[5])                 # brass top finial knob
    c.hline(6, 10, 3, st[4])
    c.set(7, 3, st[6])
    c.hline(4, 12, 4, kr[4])
    c.set(4, 4, kr[1])
    c.set(12, 4, kr[0])
    c.set(6, 4, st[5])
    c.hline(4, 12, 5, kr[2])           # vented chimney collar overhang

    # Cylindrical dark-steel lantern body (x=4..12, y=6..12) + flared base ring (y=12..13)
    c.fill_rect(4, 6, 12, 12, kr[3])
    c.vline(4, 6, 11, kr[1])
    c.vline(12, 6, 11, kr[0])
    c.vline(5, 6, 11, st[4])           # brushed steel left cylinder highlight
    c.hline(3, 13, 12, st[3])          # flared steel base foot
    c.set(3, 12, kr[1])
    c.set(13, 12, kr[0])
    c.set(5, 12, st[5])
    c.hline(4, 12, 13, kr[0])

    # Tri-Color Signal Lenses!
    # 1) Left side turret ruby-red signal lens boss (x=2..3, y=8..10)
    c.vline(2, 8, 10, rd[2])
    c.vline(3, 8, 10, rd[4])
    c.set(3, 8, rd[5])
    # 2) Right side turret amber-yellow signal lens boss (x=13..14, y=8..10)
    c.vline(13, 8, 10, yl[5])
    c.vline(14, 8, 10, or_[3])
    # 3) Center front hooded main emerald-green round signal lens (x=6..10, y=6..11)
    c.stroke_rect(6, 6, 10, 10, st[5])
    c.set(6, 6, kr[2])
    c.set(10, 6, kr[1])
    c.set(6, 10, st[2])
    c.set(10, 10, st[1])
    c.fill_rect(7, 7, 9, 9, gr[4])
    c.set(7, 7, wh[6])                 # crisp glass lens catchlight!
    c.set(8, 8, gr[5])
    c.set(9, 9, fl[3])

    # --- RIGHT: Pair of Crisp Snow-White Railway Conductor Dress Gloves (x=16..30, y=4..13) ---
    # Glove 1 (Back-Left White Glove angled toward top-left, x=16..23, y=4..12)
    # Distinct separated fingers at top (x=16..21, y=4..7)
    c.vline(17, 5, 7, wh[6])           # index finger
    c.vline(19, 4, 7, wh[6])           # middle finger
    c.vline(21, 5, 7, wh[5])           # ring/pinky finger
    c.vline(18, 5, 7, cw[2])           # crisp finger separation groove
    c.vline(20, 5, 7, cw[2])
    c.vline(16, 6, 9, cw[1])           # outer left contour
    # Thumb jutting out on left (x=15..16, y=8..9)
    c.set(15, 8, cw[2])
    c.set(16, 8, wh[6])
    c.set(15, 9, cw[1])
    # Back of hand & buttoned cuff (x=17..22, y=8..11)
    c.fill_rect(17, 8, 21, 11, wh[5])
    c.vline(17, 8, 10, wh[6])
    c.set(19, 9, cw[3])                # tailored glove back seam rib
    c.hline(17, 21, 11, cw[3])
    c.hline(17, 21, 12, cw[1])
    c.set(19, 10, yl[5])               # tiny gold/brass wrist snap button!

    # Glove 2 (Front-Right Overlapping White Glove, x=21..29, y=5..13)
    # Distinct separated fingers pointing up-left/up (x=22..28, y=5..8)
    c.vline(22, 6, 9, cw[1])           # left separation outline overlapping Glove 1
    c.vline(23, 6, 8, wh[6])           # index finger
    c.vline(25, 5, 8, wh[6])           # middle finger
    c.vline(27, 6, 8, wh[6])           # ring finger
    c.vline(28, 7, 9, wh[5])           # pinky finger
    c.vline(24, 6, 8, cw[2])           # finger gap
    c.vline(26, 6, 8, cw[2])           # finger gap
    c.vline(29, 7, 12, cw[1])          # right glove outline
    # Thumb tucked on left of front glove (x=21..22, y=9..10)
    c.set(21, 9, cw[2])
    c.set(22, 9, wh[6])
    c.set(21, 10, cw[1])
    # Crisp snow-white palm/back & stitched ribs + gold cuff snap (x=23..28, y=9..13)
    c.fill_rect(23, 9, 28, 12, wh[6])
    c.set(25, 10, cw[3])               # classic stitched dress-glove rib
    c.set(27, 10, cw[3])
    c.hline(23, 28, 12, cw[3])         # 1px cuff thickness
    c.set(26, 11, yl[5])               # gold cuff snap button!
    c.hline(23, 28, 13, cw[0])

    c.save("jp-j15-rail-lantern-s")


# ==============================================================================
# 8. jp-j15-station-stamp-b (32x16, 2x1, Class C)
# Open cream Japanese station-stamp notebook showing crisp circular ink stamps
# beside a red stamp pad.
# ==============================================================================
def gen_station_stamp_b() -> None:
    c = Canvas(32, 16)
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    st = P["steel"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 18, 14, pv[0], pv[1])
    c.shadow_rect(20, 12, 28, 14, pv[0], pv[1])
    c.shadow_rect(29, 12, 31, 14, pv[0], pv[1])

    # --- LEFT: Open Cream Japanese Eki-Stamp Traveler's Notebook (x=1..17, y=3..13) ---
    # Deep indigo hardcover book binding outer frame (x=1..17, y=3..12)
    c.stroke_rect(1, 3, 17, 12, nv[1])
    c.hline(2, 16, 13, nv[0])

    # Open Left & Right Cream Notebook Pages (Left: x=2..8, Right: x=10..16, y=4..10)
    c.fill_rect(2, 4, 8, 10, cr[6])
    c.fill_rect(10, 4, 16, 10, cr[6])
    c.hline(2, 8, 4, wh[6])            # sunlit top page edge
    c.hline(10, 15, 4, wh[6])
    # Center book spine gutter crease (x=9, y=3..12)
    c.vline(9, 4, 10, cr[3])
    c.set(9, 3, nv[2])

    # Left Page: Crisp Circular Vermilion-Red Commemorative Eki-Stamp! (x=3..7, y=5..9)
    c.hline(4, 6, 5, rd[4])
    c.hline(4, 6, 9, rd[3])
    c.vline(3, 6, 8, rd[4])
    c.vline(7, 6, 8, rd[3])
    c.set(5, 7, rd[4])                 # central train/torii stamp motif inside circle!
    c.set(5, 6, rd[3])

    # Right Page: Crisp Circular Indigo-Blue Commemorative Express-Train Stamp! (x=11..15, y=5..9)
    c.hline(12, 14, 5, bl[4])
    c.hline(12, 14, 9, bl[3])
    c.vline(11, 6, 8, bl[4])
    c.vline(15, 6, 8, bl[3])
    c.set(13, 7, bl[4])                # central locomotive stamp icon!
    c.set(14, 7, bl[3])

    # 3/4 Multi-Page Cream Paper Stack Front Edge (y=11) + Navy Cover Lip (y=12) + Red Ribbon Bookmark!
    c.hline(2, 16, 11, cr[4])
    c.set(4, 11, cr[5])
    c.set(12, 11, cr[5])
    c.set(9, 11, cr[2])                # spine dip in page thickness
    c.hline(2, 16, 12, nv[2])
    # Red satin bookmark ribbon dangling out front center spine (x=9, y=12..14)
    c.vline(9, 12, 14, rd[4])
    c.set(8, 14, rd[3])

    # --- CENTER-RIGHT: Open Hinged Red Vermilion Stamp Ink Pad / Shuniku (x=19..27, y=3..12) ---
    # Flipped-open pale grey/white plastic stamp-pad lid standing at back (x=19..27, y=3..5)
    c.stroke_rect(19, 3, 27, 5, cw[1])
    c.hline(20, 26, 4, wh[5])
    c.set(20, 4, wh[6])
    c.hline(20, 26, 5, st[3])          # metal hinge seam

    # Stamp Pad Lower Tray showcasing bright vermilion-red ink felt pad (x=19..27, y=6..12)
    c.stroke_rect(19, 6, 27, 11, cw[1])
    c.hline(20, 26, 12, st[1])
    # Crisp white inner bezel + glowing vermilion ink pad surface (x=21..25, y=7..9)
    c.stroke_rect(20, 6, 26, 10, wh[5])
    c.hline(20, 26, 6, wh[6])
    c.fill_rect(21, 7, 25, 9, rd[4])
    c.hline(21, 24, 7, rd[5])          # moist vermilion ink sheen
    c.set(25, 9, mp[3])
    # 1px 3/4 front case wall (y=11)
    c.hline(20, 26, 11, cw[3])
    c.set(23, 11, yl[5])               # tiny brass front latch catch!

    # --- FAR-RIGHT: Slim Station-Notebook Ballpoint Pen (x=29..30, y=4..13) ---
    c.set(29, 4, yl[5])                # gold clicker top button
    c.vline(29, 5, 11, nv[4])          # sunlit navy pen barrel
    c.vline(30, 5, 11, nv[1])          # shaded pen right edge
    c.vline(28, 5, 7, st[5])           # silver pocket clip on upper left
    c.set(29, 12, st[5])               # conical silver nib tip
    c.set(30, 12, st[2])
    c.set(29, 13, nv[0])               # fine ink point

    c.save("jp-j15-station-stamp-b")


# ==============================================================================
# 9. jp-j15-newspaper-bndl (32x16, 2x1, Class C)
# String-tied stack of Japanese morning newspapers and a colorful weekly
# magazine awaiting kiosk display.
# ==============================================================================
def gen_newspaper_bndl() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    sn = P["stone"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl_c = P["teal"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 17, 14, pv[0], pv[1])
    c.shadow_rect(19, 12, 31, 14, pv[0], pv[1])

    # --- LEFT: Thick String-Tied Stack of Morning Newspapers (x=1..16, y=2..13) ---
    # Outer dark newsprint stack contour
    c.stroke_rect(1, 2, 16, 12, cw[0])
    c.hline(2, 15, 13, st[0])

    # 3/4 Top Newspaper Face (x=2..15, y=3..7 -> 5px deep rectangular top face!)
    c.fill_rect(2, 3, 15, 7, wh[6])
    # Bold Japanese Kiosk Morning Edition Masthead & Lead Photo on top sheet
    c.fill_rect(3, 3, 7, 4, bl[4])     # crisp blue newspaper title banner
    c.set(3, 3, bl[5])
    c.set(4, 4, wh[6])
    c.hline(10, 14, 3, rd[4])          # red breaking-sports sub-banner
    c.fill_rect(11, 5, 14, 6, st[3])   # front-page news photo block
    c.set(12, 5, st[5])
    c.hline(3, 7, 6, cw[3])            # fine printed article columns
    c.hline(3, 7, 7, cw[4])

    # 1px crisp front fold highlight (y=7) + Thick Stacked Newsprint Strata Front Face (y=8..12 -> 5px tall!)
    for sy in range(8, 13):
        tone = wh[4] if sy % 2 == 0 else cw[2]
        c.hline(2, 15, sy, tone)
        c.set(2, sy, wh[5] if sy % 2 == 0 else cw[3])   # sunlit left stack corner
        c.set(15, sy, sn[3] if sy % 2 == 0 else cw[1])  # shaded right stack edge

    # Crossed Yellow-Tan Polypropylene Kiosk Delivery Bundling Twine + Knot!
    # Horizontal strap across top face (y=5) + vertical strap across top & down front stack (x=8..9)
    c.hline(2, 15, 5, yl[4])
    c.vline(8, 3, 12, yl[5])
    c.vline(9, 3, 12, or_[3])
    c.set(8, 5, wh[6])                 # crisp white/gold twine knot bow on top center!
    c.set(9, 5, yl[5])
    # Tiny side strap wrap grip notches at edges
    c.set(1, 5, or_[2])
    c.set(16, 5, or_[2])

    # --- RIGHT: Colorful Weekly Kiosk Magazine / Shukanshi Stack (x=18..30, y=4..13) ---
    # Slightly fanned lower teal-green magazine peeking out on right edge (x=29..30, y=6..12)
    c.vline(29, 6, 11, tl_c[4])
    c.vline(30, 6, 12, tl_c[1])
    c.set(29, 12, tl_c[2])

    # Main Glossy Weekly Magazine Stack (x=18..29, y=4..12)
    c.stroke_rect(18, 4, 29, 11, nv[1])
    c.hline(19, 28, 12, nv[0])

    # Glossy Colorful Cover Top Face (x=19..28, y=5..10 -> 6px deep cover!)
    c.fill_rect(19, 5, 28, 10, wh[6])
    # Sunny yellow weekly magazine masthead banner across top (y=5..6)
    c.hline(19, 28, 5, yl[5])
    c.hline(19, 28, 6, rd[4])          # punchy red title text strip
    c.set(21, 6, wh[6])
    c.set(25, 6, wh[6])
    # Vibrant cover art splash (pink/coral & teal feature graphic at y=7..9)
    c.fill_rect(22, 7, 26, 9, pk[4])
    c.set(23, 7, pk[5])
    c.set(24, 8, wh[6])
    c.fill_rect(26, 8, 27, 9, tl_c[4])
    # Tiny white barcode & issue price box at bottom-left of cover (x=19..20, y=8..9)
    c.fill_rect(19, 8, 20, 9, cw[4])
    c.set(20, 9, nv[2])

    # Glossy stacked magazine front pages edge (y=11)
    c.hline(19, 28, 11, cw[3])
    c.set(20, 11, wh[6])
    c.set(23, 11, pk[4])               # colorful spine/page bleed accent
    c.set(26, 11, wh[5])

    c.save("jp-j15-newspaper-bndl")


# ==============================================================================
# 10. jp-j15-safety-vest-ht (32x16, 2x1, Class C)
# Yellow Japanese railway worker helmet resting beside a reflective safety vest
# and glowing red LED signal baton.
# ==============================================================================
def gen_safety_vest_ht() -> None:
    c = Canvas(32, 16)
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.0, 13.5, 4.8, 1.5, pv[0], pv[1])
    c.shadow_rect(13, 12, 24, 14, pv[0], pv[1])
    c.shadow_oval(27.5, 13.5, 2.8, 1.3, pv[0], pv[1])

    # --- LEFT: Yellow Japanese Railway Worker Safety Helmet / Anzen-bo (x=1..11, y=4..13) ---
    # Domed bright yellow hard-hat crown (x=2..10, y=4..10)
    c.hline(4, 8, 4, or_[2])
    c.hline(3, 9, 5, yl[5])
    c.set(2, 5, or_[2])
    c.set(10, 5, or_[1])
    c.fill_rect(2, 6, 10, 10, yl[4])
    c.vline(1, 7, 10, or_[1])
    c.vline(11, 7, 10, or_[0])

    # Glossy top-left plastic shell highlight + central crown ridge
    c.fill_rect(3, 6, 5, 8, yl[5])
    c.set(4, 6, wh[6])                 # crisp hard-hat specular glint!
    c.set(5, 6, wh[6])
    c.vline(9, 6, 9, yl[3])
    c.vline(10, 6, 9, or_[3])

    # Classic Japanese Railway Safety Green Cross Emblem & Green Band!
    c.hline(2, 10, 9, gr[3])           # green safety stripe around helmet base
    c.set(3, 9, gr[4])
    c.set(6, 7, gr[4])                 # green safety cross center on forehead
    c.set(6, 8, gr[4])
    c.set(5, 8, gr[4])
    c.set(7, 8, gr[3])

    # Projecting front safety visor brim (x=2..10, y=10..12) + dark chinstrap tuck
    c.hline(2, 10, 10, yl[5])
    c.hline(3, 9, 11, yl[4])
    c.set(2, 11, or_[2])
    c.set(10, 11, or_[1])
    c.hline(3, 9, 12, kr[1])           # tucked dark chinstrap & brim underside shadow

    # --- CENTER: Neatly Folded High-Visibility Reflective Safety Vest (x=13..23, y=3..12) ---
    # High-vis safety orange-vermilion mesh vest with glowing silver-white & lime reflective strips!
    # Left & Right shoulder straps framing dark V-neck opening at top (y=3..5)
    c.hline(14, 16, 3, or_[2])
    c.hline(20, 22, 3, or_[2])
    c.fill_rect(14, 4, 16, 5, or_[5])
    c.fill_rect(20, 4, 22, 5, or_[4])
    # V-neck inner mesh collar shadow (x=17..19, y=4..6)
    c.hline(17, 19, 4, kr[2])
    c.hline(17, 19, 5, kr[2])
    c.set(18, 6, kr[1])

    # Main folded rectangular vest torso (x=13..23, y=5..12)
    c.vline(13, 5, 11, or_[1])
    c.vline(23, 5, 11, or_[0])
    c.hline(14, 22, 12, or_[0])
    c.fill_rect(14, 6, 22, 10, or_[4])
    c.set(18, 6, kr[2])                # V-neck point
    c.vline(18, 7, 10, or_[2])         # center front zipper seam

    # High-Visibility Silver-White & Neon-Lime Retro-Reflective Tape Strips!
    # Vertical reflective shoulder suspenders (x=15 and x=21, y=4..9)
    c.vline(15, 4, 9, wh[6])
    c.vline(21, 4, 9, cw[5])
    # Twin horizontal reflective waist bands across vest (y=8 and y=10)
    c.hline(14, 22, 8, wh[6])
    c.set(18, 8, kr[3])                # zipper dividing reflective band
    c.hline(14, 22, 9, fl[6])          # neon lime-yellow high-vis accent trim!
    c.set(18, 9, or_[2])
    c.hline(14, 22, 10, cw[5])
    c.set(15, 10, wh[6])
    c.set(18, 10, kr[2])

    # 1px 3/4 folded vest front fabric thickness (y=11)
    c.hline(14, 22, 11, or_[3])
    c.set(15, 11, cw[3])
    c.set(21, 11, cw[2])

    # --- RIGHT: Glowing Red LED Night Railway Signal Baton / Yudoto (x=25..30, y=1..13) ---
    # Diagonal/upright glowing red LED wand resting cleanly on right (wand top-right -> grip bottom-left)
    # Silver top end-cap at (28..29, y=1)
    c.hline(28, 29, 1, wh[6])
    c.set(30, 1, st[3])

    # Glowing Crimson-Red LED Light Tube (x=26..29, y=2..9)
    # Bright luminous inner LED core + rich ruby plastic tube borders!
    led_rows = [
        (2, 27, 30),
        (3, 27, 30),
        (4, 27, 30),
        (5, 26, 29),
        (6, 26, 29),
        (7, 26, 29),
        (8, 26, 29),
    ]
    for ry, xl, xr in led_rows:
        c.set(xl, ry, rd[2])
        c.set(xl + 1, ry, rd[5])       # bright glowing red-orange LED core
        c.set(xl + 2, ry, rd[4])
        c.set(xr, ry, mp[1])

    # Individual super-bright internal LED diode hot-spots inside tube!
    c.set(28, 2, wh[6])
    c.set(28, 4, or_[5])
    c.set(27, 6, wh[6])
    c.set(27, 8, or_[5])

    # Molded octagonal hand-guard collar at y=9 (x=25..29)
    c.hline(25, 29, 9, st[4])
    c.set(26, 9, wh[6])
    c.set(29, 9, kr[1])

    # Dark ribbed rubber handle grip + yellow power switch + wrist lanyard loop (x=25..28, y=10..13)
    c.fill_rect(25, 10, 27, 12, kr[2])
    c.vline(25, 10, 12, kr[4])         # left rubber grip highlight
    c.vline(28, 10, 12, kr[0])
    c.set(26, 10, yl[5])               # yellow LED mode push-button!
    c.hline(25, 27, 13, kr[0])
    c.set(28, 13, st[3])               # tiny wrist cord loop at butt of baton

    c.save("jp-j15-safety-vest-ht")


# ==============================================================================
# QA 4x Preview Sheet Builder (with 1x corner thumbnails & labels)
# ==============================================================================
ITEMS = [
    ("jp-j15-ekiben-tea-set", 2, 1, "C"),
    ("jp-j15-suica-ticket-h", 2, 1, "C"),
    ("jp-j15-station-hat-flg", 2, 1, "C"),
    ("jp-j15-suitcase-omiyg", 2, 1, "C"),
    ("jp-j15-commuter-brief", 2, 1, "C"),
    ("jp-j15-train-strap-sp", 2, 1, "C"),
    ("jp-j15-rail-lantern-s", 2, 1, "C"),
    ("jp-j15-station-stamp-b", 2, 1, "C"),
    ("jp-j15-newspaper-bndl", 2, 1, "C"),
    ("jp-j15-safety-vest-ht", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J15 Train Station, Platform & Rail Micro-Props - Batch j15_b10 (4x QA + 1x | fable-city.json)",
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
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 18 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ekiben_tea_set()
    gen_suica_ticket_h()
    gen_station_hat_flg()
    gen_suitcase_omiyg()
    gen_commuter_brief()
    gen_train_strap_sp()
    gen_rail_lantern_s()
    gen_station_stamp_b()
    gen_newspaper_bndl()
    gen_safety_vest_ht()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
