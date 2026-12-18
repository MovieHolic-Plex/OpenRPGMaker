#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b03
(폐병원(Abandoned Hospital) 접수·병실·수술실 10종:
 폐병원 녹슨 철제 침대와 찢어진 매트리스·폐병원 복도 먼지 쌓인 접이식 휠체어·
 유리 깨진 폐병원 철제 약품 진열장·기울어진 링거 거치대와 빈 수액백·
 폐수술실 천장 다등식 원형 무영등·폐수술실 스테인리스 수술대와 기구 트레이·
 깜빡이는 벽면 엑스레이 필름 판독기·폐병원 유리 깨진 접수 창구와 차트·
 구겨진 천 덮인 폐병원 이동 침대(거니)·얼룩지고 금간 폐병원 민트색 바닥 타일)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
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
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Clinical Ruin Helpers
# ---------------------------------------------------------------------------
def _draw_caster(c: PixelCanvas, x: int, y_top: int, rear: bool = False) -> None:
    """Draws a hospital swivel rubber caster wheel with rear/front 3/4 depth."""
    st = P["steel"]
    kr = P["kuro"]
    ch = P["cha"]
    fork_hi = st[3] if rear else st[5]
    fork_lo = st[1] if rear else st[2]
    wheel_c = kr[0] if rear else kr[1]
    c.px(x, y_top, fork_hi)
    c.px(x + 1, y_top, ch[2] if rear else fork_lo)
    c.rect(x, y_top + 1, x + 1, y_top + 2, wheel_c)
    if not rear:
        c.px(x, y_top + 1, st[4])  # small hubcap rivet


# ---------------------------------------------------------------------------
# 1. jp-j18-hosp-bed-rust (4x2 = 64x32, Class B)
# Rusted old white-enamel Japanese hospital rolling metal bed with torn
# stained mattress and leaning IV pole. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_bed_rust() -> None:
    c = PixelCanvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    cr = P["cream"]
    kn = P["kinari"]
    ch = P["cha"]
    br = P["brick"]
    yl = P["yellow"]
    sw = P["straw"]
    gl = P["glass"]

    # --- GROUND CONTACT SHADOW (bottom-right offset, y=26..30) ---
    c.rect(4, 27, 10, 29, cw[0])
    c.rect(11, 27, 59, 29, cw[0])
    c.hline(12, 57, 28, kr[1])
    c.hline(14, 55, 27, kr[2])

    # --- LEANING RUSTED IV POLE AT REAR-LEFT (x=2..10, y=1..28) ---
    # 3/4 caster star base tucked behind left headboard
    c.hline(3, 9, 26, st[2])
    c.hline(4, 8, 25, st[3])
    c.px(3, 27, kr[0])
    c.px(6, 28, kr[1])
    c.px(9, 27, kr[0])
    # Leaning pole tilting left from (6, 25) up to (4, 2)
    c.line(6, 25, 4, 3, st[4])
    c.line(7, 25, 5, 3, st[2])
    # Rust collar & clamp halfway up IV pole
    c.rect(5, 13, 6, 14, ch[3])
    c.px(5, 19, ch[2])
    # Curved twin drip hooks at top (y=1..4)
    c.hline(2, 7, 2, st[5])
    c.px(2, 3, st[4])
    c.px(2, 4, ch[3])
    c.px(7, 3, st[4])
    c.px(8, 4, st[2])
    # Empty snapped plastic loop / tag dangling from right hook
    c.vline(7, 4, 7, gl[5])
    c.px(7, 8, gl[4])

    # --- REAR BED CASTER LEGS (higher & darker for 3/4 depth) ---
    c.vline(12, 21, 25, st[2])
    _draw_caster(c, 12, 25, rear=True)
    c.vline(51, 21, 25, st[2])
    _draw_caster(c, 51, 25, rear=True)

    # --- LEFT WHITE-ENAMEL TUBULAR HEADBOARD (3/4 staggered posts, x=9..13, y=5..25) ---
    # Rear headboard post (x=11..12, y=5..18) + Front headboard post (x=9..10, y=7..25)
    c.hline(10, 12, 5, wh[5])
    c.hline(9, 11, 6, wh[6])
    c.vline(11, 5, 16, cw[2])
    c.vline(12, 6, 16, ch[2])          # rust streak down rear post
    # Vertical inner iron spindle bars
    c.vline(10, 7, 20, cw[3])
    # Front headboard post (x=9..10, y=7..25)
    c.vline(9, 7, 25, wh[5])
    c.vline(10, 8, 25, cw[1])
    # Chipped white enamel & rust spots on headboard
    c.px(9, 11, ch[3])
    c.px(9, 12, br[3])
    c.px(10, 18, ch[2])
    c.px(9, 22, ch[3])
    _draw_caster(c, 9, 26, rear=False)

    # --- 3/4 STAINED & TORN MATTRESS TOP PLANE (x=12..53, y=8..17, 10px deep!) ---
    c.rect(12, 8, 53, 17, cr[4])
    # Mattress outer piping contour (non-black weathered fabric seam)
    c.hline(12, 53, 8, kn[1])
    c.hline(13, 52, 9, cr[5])
    c.vline(12, 9, 17, kn[1])
    c.vline(53, 9, 17, kn[1])

    # Subtle clinical mattress ticking stripes across top plane
    for mx in range(16, 52, 4):
        c.vline(mx, 9, 16, kn[3])

    # Flattened yellowed hospital pillow at head end (x=14..22, y=9..15)
    c.rect(14, 9, 22, 15, kn[4])
    c.hline(14, 21, 9, wh[5])
    c.vline(14, 9, 14, wh[5])
    c.hline(14, 22, 15, kn[1])
    c.vline(22, 10, 15, kn[2])
    # Damp mildew/rust stain on pillow corner
    c.rect(18, 12, 20, 14, cr[2])
    c.px(19, 13, kn[1])

    # Brownish water & rust seepage stains across mattress surface
    c.rect(25, 10, 29, 13, cr[2])
    c.px(27, 11, ch[3])
    c.px(26, 12, kn[1])
    c.rect(44, 12, 49, 15, cr[3])
    c.rect(45, 13, 47, 14, cr[1])

    # --- DRAMATIC TORN MATTRESS GASH EXPOSING FOAM & COIL SPRINGS (x=31..42, y=10..16) ---
    # Jagged torn fabric rim
    c.rect(31, 11, 41, 15, ch[2])
    c.hline(32, 40, 10, cr[6])         # frayed bright cotton tear flap
    c.hline(32, 41, 16, kn[2])
    # Dark cavity + yellowed crumbling polyurethane foam & rusted steel springs
    c.rect(32, 11, 40, 14, kr[1])
    c.rect(32, 11, 34, 13, yl[2])
    c.px(33, 12, sw[3])
    c.rect(38, 12, 40, 14, sw[2])
    # Two glinting exposed rusted coil springs inside the rip
    c.px(35, 12, st[5])
    c.px(36, 13, st[3])
    c.px(35, 14, ch[3])
    c.px(37, 11, st[4])
    c.px(38, 12, ch[4])

    # --- MATTRESS FRONT THICKNESS & PIPING LIP (x=12..53, y=18..20) ---
    c.hline(12, 53, 18, cr[6])         # 1px front mattress piping highlight
    c.rect(12, 19, 53, 20, kn[2])      # 2px front mattress vertical side
    c.hline(12, 53, 20, kn[0])
    # Stain dripping over front mattress edge below tear
    c.rect(33, 18, 37, 20, cr[1])
    c.px(35, 19, ch[2])

    # --- RUSTED WHITE-ENAMEL STEEL BED RAIL CHASSIS (x=11..54, y=21..23) ---
    c.hline(11, 54, 21, wh[5])
    c.hline(11, 54, 22, cw[3])
    c.hline(11, 54, 23, st[1])
    # Heavy rust flaking along steel side rail
    for rx, rw in ((15, 4), (27, 5), (39, 4), (48, 3)):
        c.hline(rx, rx + rw, 21, ch[4])
        c.hline(rx, rx + rw, 22, ch[2])
        c.px(rx + 1, 22, br[3])

    # --- COLLAPSED / LOWERED METAL SIDE GUARD RAIL (x=19..46, y=17..24) ---
    # Tilted chipped-white safety rail hanging askew across front mattress face
    c.hline(19, 33, 17, wh[5])
    c.hline(34, 46, 18, cw[4])         # sagging right end!
    c.hline(19, 33, 18, cw[1])
    c.hline(34, 46, 19, st[2])
    c.hline(20, 33, 23, cw[3])
    c.hline(34, 45, 24, ch[3])         # rusted lower bar
    for gx in (20, 25, 30, 35, 40, 45):
        y_top_bar = 17 if gx < 34 else 18
        c.vline(gx, y_top_bar, y_top_bar + 5, cw[3] if gx % 2 == 0 else ch[3])

    # --- RIGHT FOOTBOARD & HANGING PATIENT CHART HOLDER (x=53..60, y=8..26) ---
    # Rear footboard post (x=55..56, y=8..21) + Front footboard post (x=53..54, y=10..25)
    c.hline(54, 56, 8, wh[5])
    c.hline(53, 55, 9, wh[6])
    c.vline(55, 8, 22, cw[2])
    c.vline(56, 9, 22, st[1])
    c.vline(53, 10, 25, wh[5])
    c.vline(54, 10, 25, cw[1])
    # Horizontal footboard crossbars with rust patches
    c.hline(53, 56, 14, cw[3])
    c.hline(53, 56, 19, ch[3])
    c.px(53, 16, br[3])
    c.px(54, 22, ch[2])
    _draw_caster(c, 53, 26, rear=False)

    # Crooked metal patient temperature chart clipboard hanging off footboard (x=56..60, y=13..20)
    c.rect(56, 13, 60, 20, st[3])
    c.box(56, 13, 60, 20, st[1])
    c.rect(57, 14, 59, 19, cr[5])      # yellowed paper sheet
    c.px(58, 13, st[6])                # metal clip
    c.hline(57, 59, 16, cw[2])
    c.px(58, 18, br[4])                # faded red fever line mark

    c.save("jp-j18-hosp-bed-rust")


# ---------------------------------------------------------------------------
# 2. jp-j18-hosp-wheelchr (2x2 = 32x32, Class B)
# Dusty abandoned folding chrome-and-navy hospital wheelchair parked askew
# in a shadowed corridor. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_wheelchr() -> None:
    c = PixelCanvas(32, 32)
    nv = P["navy"]
    st = P["steel"]
    kr = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    sn = P["stone"]
    ch = P["cha"]

    # --- GROUND CONTACT SHADOW (parked slightly askew toward front-left, y=25..29) ---
    c.ellipse_fill(16.0, 27.0, 10.5, 2.3, cw[0])
    c.hline(8, 24, 27, kr[1])
    c.hline(10, 22, 26, kr[2])

    # --- REAR/RIGHT LARGE SPOKED WHEEL (parked askew: slightly higher y=11..24, x=23..27) ---
    # Rubber tire rim + chrome hand-rim
    c.vline(25, 11, 24, kr[0])
    c.vline(26, 12, 23, kr[1])
    c.vline(27, 14, 21, st[4])         # outer chrome push hand-rim
    c.vline(24, 12, 23, st[3])         # chrome wheel rim
    # Hub & subtle wire spokes
    c.px(25, 17, st[6])
    c.px(24, 15, st[4])
    c.px(24, 19, st[4])
    c.px(25, 21, ch[3])                # rust fleck on spoke

    # --- TWIN PUSH HANDLES & CHROME BACKREST UPRIGHTS (askew 1px offset, y=3..13) ---
    # Right backrest post & black rubber grip (higher: x=21..24, y=3..12)
    c.rect(22, 3, 24, 4, kr[1])        # rubber push handle
    c.px(22, 3, kr[3])
    c.vline(22, 5, 13, st[5])
    c.vline(23, 5, 13, st[2])
    # Left backrest post & black rubber grip (1px lower askew: x=7..9, y=4..13)
    c.rect(7, 4, 9, 5, kr[1])
    c.px(7, 4, kr[3])
    c.vline(8, 6, 14, st[6])
    c.vline(9, 6, 14, st[2])

    # --- DUSTY DARK-NAVY VINYL BACKREST SLING (x=9..22, y=5..13) ---
    c.rect(9, 6, 22, 13, nv[1])
    # Top edge of vinyl sling (slight askew step from y=5 on right to y=6 on left)
    c.hline(9, 15, 6, nv[3])
    c.hline(16, 22, 5, nv[3])
    # Settled corridor grey dust along top edge of backrest
    c.hline(10, 14, 6, cw[3])
    c.hline(17, 20, 5, sn[4])
    # Faded white hospital stencil cross / ward number '3' on navy backrest
    c.hline(14, 16, 9, cw[3])
    c.vline(15, 8, 10, cw[3])
    c.px(18, 9, cw[2])
    # Vertical sag crease in empty vinyl backrest
    c.vline(13, 7, 13, nv[0])
    c.vline(19, 6, 13, nv[0])

    # --- 3/4 PADDED NAVY VINYL SEAT TOP PLANE (5px deep! x=8..22, y=14..18) ---
    c.rect(8, 14, 22, 18, nv[2])
    c.hline(9, 21, 14, nv[1])          # rear seat crease shadow under backrest
    c.hline(8, 21, 15, nv[3])
    c.hline(8, 20, 17, nv[3])
    # Patch of grey plaster dust & torn vinyl corner on empty seat plane
    c.rect(12, 15, 15, 16, sn[3])
    c.px(13, 15, cw[3])
    c.px(18, 16, kr[0])                # tiny tear in vinyl
    c.px(19, 16, sn[4])
    # Crisp 1px front seat edge lip (y=19) + 1px underside shadow (y=20)
    c.hline(8, 21, 19, nv[4])
    c.px(8, 19, nv[1])
    c.px(21, 19, nv[1])
    c.hline(8, 21, 20, nv[0])

    # --- LEFT & RIGHT PADDED ARMRESTS WITH 3/4 TOP CAPS ---
    # Right armrest (x=21..24, y=10..16)
    c.rect(21, 10, 23, 12, nv[3])      # 3/4 top pad
    c.px(22, 10, cw[3])                # dust fleck
    c.vline(21, 13, 17, st[4])         # chrome front support tube
    c.vline(22, 13, 17, st[2])
    # Left armrest (x=6..8, y=11..18)
    c.rect(6, 11, 8, 13, nv[3])        # 3/4 top pad
    c.hline(6, 7, 11, nv[4])
    c.vline(7, 14, 19, st[5])
    c.vline(8, 14, 19, st[2])

    # --- LEFT LARGE SPOKED HOSPITAL REAR WHEEL (x=4..7, y=13..26) ---
    c.vline(5, 13, 26, kr[0])
    c.vline(6, 13, 26, kr[1])
    c.vline(4, 15, 24, st[5])          # outer chrome push hand-rim
    c.px(4, 16, wh[6])                 # chrome glint
    c.vline(7, 14, 25, st[3])
    c.px(6, 19, st[6])                 # wheel axle nut
    c.px(6, 16, st[4])
    c.px(6, 22, ch[3])                 # rusted lower rim spot

    # --- FOLDING CHROME X-BRACE UNDERCARRIAGE & FOOTPLATES (x=8..22, y=21..28) ---
    # Chrome X-frame scissor struts beneath seat
    c.line(10, 21, 19, 25, st[4])
    c.line(19, 21, 10, 25, st[3])
    c.px(14, 23, st[6])                # central folding pivot bolt

    # Front caster forks & small swivel wheels
    c.vline(9, 20, 26, st[4])
    c.rect(8, 26, 9, 28, kr[0])
    c.px(8, 27, st[3])

    c.vline(20, 19, 25, st[3])
    c.rect(20, 25, 21, 27, kr[0])
    c.px(20, 26, st[3])

    # Twin flip-up metal footrest plates (left flipped down, right slightly tilted askew!)
    c.rect(10, 25, 13, 27, st[4])      # left footplate 3/4 top
    c.hline(10, 13, 25, st[5])
    c.hline(10, 13, 27, st[1])
    c.rect(16, 24, 19, 26, st[3])      # right footplate 3/4 top
    c.hline(16, 19, 26, st[1])
    c.px(17, 25, ch[3])                # rust spot on footplate

    c.save("jp-j18-hosp-wheelchr")


# ---------------------------------------------------------------------------
# 3. jp-j18-hosp-med-cab (3x3 = 48x48, Class A)
# Cracked glass-front abandoned hospital steel medicine cabinet holding
# tipped amber bottles and unrolled bandages.
# ---------------------------------------------------------------------------
def gen_hosp_med_cab() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    md = P["midori"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    cr = P["cream"]
    ch = P["cha"]
    br = P["brick"]
    bl = P["blue"]

    # --- GROUND CONTACT SHADOW (bottom-right offset, y=43..46) ---
    c.rect(7, 44, 44, 46, cw[0])
    c.hline(8, 42, 44, kr[0])
    c.hline(9, 41, 45, kr[1])

    # --- CLASS A 7PX DEEP 3/4 CLINICAL ENAMEL STEEL CABINET TOP PLANE (x=6..41, y=2..8) ---
    # Strict rectangular orthographic vertical sides (x=6..41)
    c.rect(6, 2, 41, 8, cw[3])
    c.box(6, 2, 41, 8, st[1])
    c.rect(7, 3, 40, 7, md[6])         # faded vintage pale-mint/white hospital steel enamel
    c.hline(7, 39, 3, cw[5])
    # Settled dust & oxidized rust patches on top roof
    c.rect(28, 4, 34, 6, cw[2])
    c.rect(35, 5, 39, 7, ch[3])
    c.px(37, 6, br[3])
    # Abandoned small cardboard gauze box & tipped brown vial sitting on top roof (x=9..18, y=3..6)
    c.rect(9, 3, 14, 6, cr[4])
    c.hline(9, 14, 3, cr[6])
    c.hline(9, 14, 6, cr[1])
    c.px(11, 4, rd[3])                 # tiny red cross on top box
    c.rect(16, 5, 19, 6, og[3])        # tiny fallen amber ampoule on roof
    c.px(19, 5, wh[5])

    # Crisp 1px bright front cornice lip (y=9) + 1px overhang shadow (y=10)
    c.hline(6, 41, 9, st[1])
    c.hline(7, 40, 9, wh[5])
    c.hline(34, 38, 9, ch[4])          # chipped rust along front cornice
    c.hline(6, 41, 10, st[1])

    # --- MAIN STEEL MEDICINE CABINET BODY (x=6..41, y=11..42) ---
    c.rect(6, 11, 41, 42, md[6])
    c.vline(6, 11, 42, st[1])
    c.vline(41, 11, 42, st[1])
    c.vline(7, 11, 41, cw[5])
    c.vline(40, 11, 41, md[4])

    # Small faded red medical cross badge centered on upper steel header (x=22..25, y=11..13)
    c.hline(23, 24, 11, rd[3])
    c.hline(22, 25, 12, rd[4])
    c.hline(23, 24, 13, rd[3])

    # --- DOUBLE GLASS-FRONT UPPER DISPLAY COMPARTMENTS (y=14..32) ---
    # Left compartment (x=9..22, y=14..31), Center steel mullion (x=23..24), Right (x=25..38, y=14..31)
    for bx1, bx2 in ((9, 22), (25, 38)):
        c.rect(bx1, 14, bx2, 31, gl[0])
        c.box(bx1 - 1, 13, bx2 + 1, 32, st[2])
        # Two internal stainless shelves at y=19 and y=25
        c.hline(bx1, bx2, 19, st[4])
        c.hline(bx1, bx2, 25, st[4])

    # Center steel door stile & rusted lock latch
    c.vline(23, 13, 32, cw[4])
    c.vline(24, 13, 32, md[4])
    c.rect(22, 22, 25, 23, st[4])
    c.px(23, 22, ch[3])

    # --- INTERIOR SHELF CONTENTS (BOTTLES, VIALS & UNROLLED BANDAGES) ---
    # Shelf 1 Left (y=15..18, x=10..21): 2 upright amber bottles + 1 blue reagent bottle
    c.rect(10, 15, 12, 18, og[3])      # tall amber bottle 1
    c.px(11, 14, wh[5])                # white cap
    c.rect(10, 16, 12, 17, cr[5])      # paper label
    c.rect(14, 16, 16, 18, og[4])      # amber bottle 2
    c.px(15, 15, kr[2])
    c.rect(18, 15, 20, 18, bl[3])      # cobalt antiseptic bottle
    c.px(19, 14, wh[5])
    c.px(19, 16, wh[6])

    # Shelf 1 Right (y=15..18, x=26..37): TIPPED amber medicine bottle + upright bottle
    c.rect(27, 17, 31, 18, og[3])      # tipped amber bottle lying horizontally!
    c.hline(28, 30, 17, og[5])
    c.px(26, 17, wh[5])                # cap on left
    c.px(29, 18, cr[6])                # label
    c.rect(34, 15, 36, 18, og[2])      # dark amber apothecary jar
    c.hline(34, 36, 14, st[5])

    # Shelf 2 Left (y=20..24, x=10..21): White first-aid gauze boxes & tipped vial
    c.rect(10, 21, 14, 24, wh[5])
    c.px(12, 22, rd[4])                # red cross on gauze box
    c.rect(16, 23, 20, 24, og[4])      # tipped small amber bottle
    c.px(21, 24, yl[4])

    # Shelf 2 Right (y=20..24, x=26..37): Tipped bottle spilling dark stain + rolled bandages
    c.rect(26, 22, 29, 24, og[3])
    c.px(25, 24, ch[3])                # spilled dried medicine stain on shelf
    c.rect(31, 21, 33, 24, cr[5])      # vertical bandage roll 1
    c.vline(31, 21, 24, wh[6])
    c.rect(35, 22, 37, 24, cr[4])      # bandage roll 2

    # Shelf 3 Left (y=26..30, x=10..21): Tin canisters & upright amber jug
    c.rect(11, 27, 14, 30, st[4])
    c.hline(11, 14, 27, st[6])
    c.rect(16, 26, 19, 30, og[2])
    c.rect(17, 28, 18, 29, cr[5])
    c.px(17, 25, wh[5])

    # Shelf 3 Right (y=26..30, x=26..37): Tipped bandage roll unraveling OUT through broken glass!
    c.rect(26, 28, 28, 30, md[3])      # green ointment jar
    c.rect(30, 28, 33, 30, cr[5])      # unrolling gauze cylinder on shelf

    # --- CRACKED & SHATTERED GLASS OVERLAY ON BOTH DOORS ---
    # Left Glass Pane (x=9..22, y=14..31): Intact dusty cyan glass sheen with diagonal spiderweb crack!
    c.line(10, 15, 14, 19, gl[5])
    c.line(10, 26, 21, 16, gl[6])      # sharp diagonal fracture line across glass
    c.line(15, 21, 21, 25, gl[5])      # branching crack
    c.line(15, 21, 13, 29, gl[4])      # downward fracture
    c.px(15, 21, wh[6])                # bright impact fracture node

    # Right Glass Pane (x=25..38, y=14..31): SHATTERED hole in lower center!
    # Surviving jagged glass triangles clinging around top & corners
    c.line(25, 14, 31, 14, gl[5])
    c.line(25, 15, 29, 18, gl[6])
    c.line(29, 18, 33, 15, gl[5])
    c.line(33, 15, 38, 20, gl[6])
    c.px(37, 15, gl[4])
    # Surviving bottom-left & right jagged shards
    c.line(25, 29, 28, 31, gl[5])
    c.line(36, 27, 38, 31, gl[6])

    # --- UNROLLED WHITE BANDAGE RIBBON DRAPING OUT OF SHATTERED RIGHT PANE (x=31..35, y=29..38) ---
    c.rect(31, 29, 33, 32, wh[5])
    c.vline(31, 29, 34, wh[6])
    c.rect(32, 32, 34, 36, cr[5])
    c.vline(32, 32, 37, wh[5])
    c.px(33, 37, cr[4])
    c.px(34, 38, cr[3])                # frayed dangling gauze tail
    c.px(35, 33, st[1])                # crisp drop shadow of dangling bandage on lower door

    # --- LOWER STEEL DRAWERS & CUPBOARD BASE (x=6..41, y=33..42) ---
    c.hline(7, 40, 33, st[2])
    # Twin instrument drawers (y=34..36): left closed, right slightly ajar
    c.rect(8, 34, 22, 36, md[5])
    c.hline(8, 22, 34, cw[5])
    c.hline(14, 16, 35, st[2])         # left drawer pull
    # Right drawer slightly pulled out 1px (showing dark 1px top gap at y=34)
    c.hline(25, 39, 34, kr[1])
    c.rect(25, 35, 39, 37, cw[4])
    c.hline(31, 33, 36, ch[3])         # rusted drawer pull

    # Lower double steel doors (y=38..41) with rust streaks along bottom seam
    c.rect(8, 38, 22, 41, md[5])
    c.rect(25, 38, 39, 41, md[4])
    c.vline(23, 34, 41, st[2])
    c.px(21, 39, st[3])
    c.px(26, 39, ch[3])
    # Heavy rust corrosion at bottom corners
    c.rect(7, 40, 11, 42, ch[3])
    c.px(8, 41, br[3])
    c.rect(36, 40, 40, 42, ch[2])
    c.hline(6, 41, 42, st[1])

    # Four short steel cabinet legs (y=43..44) + tiny glass shards on floor
    c.rect(7, 43, 9, 44, st[2])
    c.rect(38, 43, 40, 44, ch[2])
    c.px(29, 44, gl[6])                # fallen glass shard on floor
    c.px(34, 45, wh[6])                # fallen glass shard 2

    c.save("jp-j18-hosp-med-cab")


# ---------------------------------------------------------------------------
# 4. jp-j18-hosp-iv-stand (2x3 = 32x48, Class A)
# Tilted stainless rolling hospital IV drip stand holding an empty plastic
# saline bag and dangling clear tubing.
# ---------------------------------------------------------------------------
def gen_hosp_iv_stand() -> None:
    c = PixelCanvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    ch = P["cha"]

    # --- 3/4 GROUND CONTACT SHADOW (x=6..26, y=41..45) ---
    c.ellipse_fill(16.5, 43.0, 9.0, 2.2, cw[0])
    c.hline(9, 23, 43, kr[1])

    # --- 5-SPOKE 3/4 ROLLING CASTER STAR BASE (centered at hub (16, 39)) ---
    # Rear 2 spokes (higher & darker: y=36..39)
    c.line(16, 39, 10, 36, st[3])
    c.line(16, 39, 23, 37, st[2])
    _draw_caster(c, 9, 36, rear=True)
    _draw_caster(c, 23, 37, rear=True)

    # Front 3 spokes (lower & brighter: y=39..43)
    c.line(16, 39, 7, 41, st[5])
    c.line(16, 40, 7, 42, st[2])
    c.line(16, 39, 16, 43, st[5])
    c.line(17, 39, 25, 41, ch[3])      # rusted bent right-front leg causing stand tilt!
    _draw_caster(c, 6, 42, rear=False)
    _draw_caster(c, 15, 43, rear=False)
    _draw_caster(c, 24, 41, rear=False)

    # Weighted central cast-iron/steel base collar (x=14..18, y=37..40)
    c.rect(14, 38, 18, 40, st[2])
    c.hline(14, 18, 38, st[5])
    c.px(17, 39, ch[3])

    # --- TILTED TELESCOPING STAINLESS STEEL POLE (leaning left: (16,37) -> (12,5)) ---
    for py in range(5, 38):
        # Smooth linear tilt from x=12 at top to x=16 at base
        t = (py - 5) / 32.0
        px_x = int(round(12.0 + 4.0 * t))
        c.px(px_x, py, st[6] if py < 23 else st[5])
        c.px(px_x + 1, py, st[2] if py < 23 else st[1])

    # Rusted height-adjustment locking collar & thumbscrew halfway up pole (y=22..24)
    c.rect(13, 22, 16, 24, ch[3])
    c.px(13, 22, st[5])
    c.px(12, 23, st[4])                # locking wingnut

    # --- TOP RAM'S-HORN TWIN STAINLESS IV HOOKS (x=6..19, y=3..7) ---
    # Left empty curved hook (x=6..12, y=4..7)
    c.hline(8, 12, 5, st[5])
    c.px(7, 4, st[6])
    c.px(6, 5, st[5])
    c.px(6, 6, st[3])
    c.px(7, 7, ch[3])
    # Right curved hook (x=12..19, y=3..6, tilted slightly higher)
    c.hline(12, 17, 4, st[6])
    c.px(18, 3, wh[6])
    c.px(19, 4, st[5])
    c.px(19, 5, st[3])
    c.px(18, 6, st[4])

    # --- EMPTY DEFLATED PLASTIC SALINE BAG HANGING ON RIGHT HOOK (x=15..22, y=6..18) ---
    # Top plastic hanger eyelet
    c.px(18, 6, cw[5])
    c.hline(17, 19, 7, cw[4])
    # Translucent wrinkled empty IV bag body (x=15..22, y=8..17)
    c.rect(16, 8, 21, 16, gl[5])
    c.vline(15, 9, 15, cw[3])          # heat-sealed left plastic seam
    c.vline(22, 9, 15, gl[3])          # heat-sealed right plastic seam
    c.hline(16, 21, 8, wh[6])          # crisp top plastic edge glint
    c.hline(16, 21, 17, gl[3])
    # Deflated air-pocket highlight & medical graduation markings ('500ml')
    c.vline(17, 9, 14, wh[6])
    c.rect(18, 10, 20, 14, gl[6])
    c.hline(18, 20, 10, bl[4])         # blue saline label header
    c.px(19, 12, rd[4])                # tiny red warning mark
    c.hline(18, 20, 13, bl[3])
    c.px(18, 15, cw[4])

    # Clear cylindrical drip chamber below saline bag (x=18..19, y=18..21)
    c.rect(18, 18, 19, 21, gl[4])
    c.px(18, 19, wh[6])
    c.px(18, 21, gl[2])

    # --- DANGLING CLEAR PLASTIC IV TUBING & ROLLER CLAMP (y=22..39) ---
    # Tube loops from drip chamber (18,22) -> catches pole clip at (16,25) -> dangles loose to (21,38)
    tube_pts = [
        (18, 22), (18, 23), (17, 24), (16, 25),
        (17, 26), (18, 27), (19, 28), (19, 29),
        (20, 30), (20, 31), (20, 32), (19, 33),
        (19, 34), (20, 35), (21, 36), (21, 37), (22, 38),
    ]
    for idx, (tx, ty) in enumerate(tube_pts):
        c.px(tx, ty, gl[6] if idx % 2 == 0 else gl[4])
    # Blue plastic roller flow-clamp along dangling tubing at (19, 28..29)
    c.rect(19, 28, 20, 29, bl[4])
    c.px(19, 28, bl[5])
    # Luer-lock plastic tip dangling near floor at (22, 38..39)
    c.px(22, 38, wh[6])
    c.px(22, 39, st[4])

    c.save("jp-j18-hosp-iv-stand")


# ---------------------------------------------------------------------------
# 5. jp-j18-hosp-oper-lmp (4x2 = 64x32, Class A)
# Ominous multi-bulb circular surgical operating-room overhead scialytic
# lamp fixture suspended in dim dust.
# ---------------------------------------------------------------------------
def gen_hosp_oper_lmp() -> None:
    c = PixelCanvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    md = P["midori"]
    kr = P["kuro"]
    gl = P["glass"]
    cr = P["cream"]
    yl = P["yellow"]
    ch = P["cha"]

    # --- 3/4 ELLIPTICAL CEILING MOUNT FLANGE & SUSPENSION COLUMN (x=25..38, y=1..7) ---
    c.ellipse_fill(31.5, 3.0, 6.2, 2.0, st[3])
    c.hline(27, 36, 1, st[2])
    c.hline(26, 37, 2, st[5])
    c.hline(27, 36, 4, st[1])
    # Mounting bolts & rust stain at ceiling seam
    c.px(27, 2, st[1])
    c.px(36, 2, ch[3])
    # Vertical drop spindle & swivel joint (x=30..33, y=4..8)
    c.rect(30, 4, 33, 8, st[3])
    c.vline(30, 4, 8, st[5])
    c.vline(33, 4, 8, st[1])

    # --- ARTICULATED SURGICAL GIMBAL YOKE ARM & COILED POWER CORD (x=12..51, y=6..18) ---
    # Left & right tubular C-arm yoke embracing the circular lamp housing
    c.hline(15, 30, 6, st[5])
    c.hline(33, 48, 6, st[4])
    c.hline(14, 49, 7, st[2])
    # Left gimbal pivot arm (x=12..15, y=7..18)
    c.vline(13, 7, 17, st[5])
    c.vline(14, 7, 17, st[2])
    c.rect(11, 16, 13, 18, ch[3])      # rusted pivot knob
    # Right gimbal pivot arm (x=48..51, y=7..18)
    c.vline(49, 7, 17, st[4])
    c.vline(50, 7, 17, st[1])
    c.rect(50, 16, 52, 18, st[3])
    # Slack coiled black electrical cord looping beside right yoke (x=36..44, y=3..9)
    for cx_p, cy_p in ((35, 4), (37, 5), (39, 5), (41, 8), (43, 9), (45, 9)):
        c.px(cx_p, cy_p, kr[1])

    # --- CLASS A 3/4 DOMED VINTAGE MINT-STEEL SCIALYTIC LAMP HOUSING (cx=31.5, x=13..50, y=8..28) ---
    # Upper 3/4 domed surgical hood (7px visible top dome y=8..14, faded hospital mint-enamel + dust)
    c.ellipse_fill(31.5, 16.5, 18.5, 8.8, st[1])     # outer dark steel silhouette
    c.ellipse_fill(31.5, 15.5, 17.6, 7.6, md[4])     # vintage surgical mint-green dome base
    c.ellipse_fill(31.5, 13.5, 15.5, 5.2, md[5])     # upper 3/4 dome mid-light
    c.ellipse_fill(29.0, 11.5, 10.5, 2.8, md[6])     # top-left dusty dome highlight
    c.hline(25, 34, 9, cw[5])                        # top specular crown sheen
    # Central turret cap & rusted ventilation slits on top of dome (x=28..35, y=8..11)
    c.rect(29, 8, 34, 10, st[4])
    c.hline(29, 34, 8, st[6])
    c.px(33, 9, ch[3])
    for vx in (21, 24, 39, 42):
        c.hline(vx, vx + 1, 11, ch[2])               # rusted dome heat-vent louvers

    # Crisp metallic bezel rim separating 3/4 top dome from tilted underside reflector array
    c.ellipse_fill(31.5, 20.5, 17.5, 6.8, st[4])
    c.ellipse_fill(31.5, 20.8, 16.5, 5.9, kr[0])     # deep shadowed scialytic reflector cavity
    c.ellipse_fill(31.5, 21.0, 15.5, 5.1, gl[0])

    # --- MULTI-BULB CIRCULAR SCIALYTIC REFLECTOR PODS (7 pods: 6 outer ring + 1 center) ---
    # Some pods dead/cracked dark glass, 3 pods flickering eerie pale sickly cyan-yellow!
    pods = [
        # (cx, cy, lit_mode): 'cyan', 'warm', 'dead'
        (20, 20, "cyan"),
        (25, 18, "dead"),
        (38, 18, "warm"),
        (43, 20, "dead"),
        (23, 23, "warm"),
        (40, 23, "cyan"),
    ]
    for px_c, py_c, mode in pods:
        # Silver parabolic sub-reflector ring (5x3 foreshortened pod)
        c.rect(px_c - 2, py_c - 1, px_c + 2, py_c + 1, st[3])
        if mode == "cyan":
            # Eerie pale-cyan flickering halogen pod
            c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, gl[5])
            c.px(px_c, py_c, wh[6])
            c.px(px_c - 1, py_c, gl[6])
        elif mode == "warm":
            # Dying dim sickly-amber surgical bulb filament
            c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, yl[3])
            c.px(px_c, py_c, cr[6])
        else:
            # Burned-out shattered dark bulb socket
            c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, kr[0])
            c.px(px_c - 1, py_c - 1, gl[3])          # tiny broken glass glint

    # Central pod & protruding vertical sterilizable focus grip handle (x=29..34, y=20..30)
    c.rect(29, 20, 34, 23, st[4])
    c.rect(30, 21, 33, 22, gl[5])
    # Sterile mint/steel grip handle hanging down from center of reflector
    c.rect(30, 23, 33, 29, st[3])
    c.vline(30, 23, 29, cw[5])
    c.vline(33, 23, 29, st[1])
    c.hline(30, 33, 30, st[1])
    # Tiny dangling cobweb / snapped filament wire on left rim
    c.vline(16, 23, 26, cw[2])
    c.px(17, 27, cw[1])

    c.save("jp-j18-hosp-oper-lmp")


# ---------------------------------------------------------------------------
# 6. jp-j18-hosp-oper-tbl (4x2 = 64x32, Class B)
# Weathered stainless surgical operating table with aged leather straps
# beside a rusted surgical instrument tray. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_oper_tbl() -> None:
    c = PixelCanvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    md = P["midori"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    br = P["brick"]
    ak = P["aka"]

    # --- GROUND CONTACT SHADOWS (table left-center x=6..45, Mayo tray right x=48..61) ---
    c.rect(14, 26, 36, 29, cw[0])
    c.hline(16, 34, 28, kr[0])
    c.rect(6, 27, 44, 28, cw[0])
    c.rect(48, 27, 61, 29, cw[0])
    c.hline(49, 59, 28, kr[1])

    # =======================================================================
    # PART A: WEATHERED STAINLESS SURGICAL OPERATING TABLE (x=4..44, y=6..29)
    # =======================================================================
    # Heavy 3/4 T-shaped cast-stainless hydraulic floor pedestal base (x=15..34, y=23..28)
    c.rect(16, 24, 33, 27, st[3])
    c.hline(16, 33, 24, st[5])
    c.hline(15, 34, 27, st[1])
    c.rect(15, 26, 17, 28, kr[1])      # rubber floor leveling feet
    c.rect(32, 26, 34, 28, kr[1])
    c.rect(21, 25, 24, 26, ch[3])      # rust stain on pedestal base
    # Foot hydraulic pump pedal sticking out at front-right of base (x=31..35, y=23..25)
    c.hline(31, 35, 24, st[5])
    c.px(35, 24, kr[1])

    # Central telescoping stainless hydraulic column (x=21..27, y=18..24)
    c.rect(21, 18, 27, 24, st[2])
    c.vline(21, 18, 24, st[5])
    c.vline(22, 18, 24, st[6])
    c.vline(27, 18, 24, st[0])
    c.hline(21, 27, 21, ch[2])         # grease/rust ring on hydraulic cylinder

    # Under-table mechanical tilt gear & hand-crank wheel on left (x=11..19, y=18..22)
    c.rect(14, 18, 20, 19, st[2])
    c.line(14, 18, 11, 21, st[4])
    c.rect(10, 20, 12, 22, st[5])      # hand-crank wheel
    c.px(11, 21, st[1])

    # --- 3/4 SEGMENTED SURGICAL CUSHION TOP PLANE (10px deep! x=4..44, y=6..15) ---
    # 1. Headrest cushion pad (slightly tilted 1px: x=4..10, y=7..14)
    c.rect(4, 7, 10, 14, md[2])
    c.box(4, 7, 10, 14, kr[1])
    c.hline(5, 9, 8, md[4])
    c.rect(6, 10, 8, 12, md[1])        # head indentation shadow (empty!)

    # Steel hinge neck gap at x=11
    c.vline(11, 8, 14, st[4])

    # 2. Main torso surgical pad (x=12..31, y=6..15)
    c.rect(12, 6, 31, 15, md[2])
    c.box(12, 6, 31, 15, kr[1])
    c.rect(13, 7, 30, 14, md[3])
    c.hline(13, 29, 7, md[4])
    # Weathered dried surgical stain & cracked vinyl seam in center (NO body, purely flat pad stain)
    c.rect(20, 9, 24, 12, ak[1])
    c.px(22, 10, br[2])
    c.px(19, 11, md[1])
    c.hline(14, 29, 11, md[2])         # longitudinal drainage groove on pad

    # 3. Split twin leg-section pads (x=32..44: rear leg pad y=6..10, front leg pad y=11..15)
    c.vline(32, 7, 14, st[3])
    # Rear leg section
    c.rect(33, 6, 44, 10, md[2])
    c.box(33, 6, 44, 10, kr[1])
    c.hline(34, 43, 7, md[4])
    # Front leg section
    c.rect(33, 11, 44, 15, md[2])
    c.box(33, 11, 44, 15, kr[1])
    c.hline(34, 43, 12, md[3])
    c.px(39, 13, ch[2])

    # --- BRUSHED STAINLESS SIDE ACCESSORY RAIL & TABLE CHASSIS (x=4..44, y=16..18) ---
    c.hline(4, 10, 15, st[5])
    c.hline(4, 10, 16, st[2])
    c.hline(12, 44, 16, st[6])         # crisp bright stainless side accessory bar
    c.hline(12, 44, 17, st[3])
    c.hline(12, 44, 18, st[1])
    # Rail mounting clamps & rust spots
    for cx_cl in (14, 23, 30, 36, 42):
        c.px(cx_cl, 16, st[2])
    c.hline(24, 27, 17, ch[3])

    # --- AGED BROWN LEATHER RESTRAINT STRAPS & SILVER BUCKLES (x=16..18 and x=27..29) ---
    for sx in (16, 27):
        # Leather strap lying flat across 3/4 pad top (y=6..15) and dangling loose down front (y=16..21)!
        c.rect(sx, 6, sx + 1, 15, wd[4])
        c.vline(sx, 7, 14, cd[4])      # worn tan leather highlight edge
        # Unbuckled dangling front strap end hanging past stainless rail
        c.rect(sx, 16, sx + 1, 20, wd[3])
        c.px(sx, 18, wh[6])            # glinting silver metal buckle tongue!
        c.px(sx + 1, 18, st[5])
        c.px(sx, 21, wd[2])            # dangling leather strap tip

    # Small wrist/ankle leather cuff strap on split leg section (x=37..38)
    c.rect(37, 11, 38, 18, wd[3])
    c.px(37, 12, cd[4])
    c.px(37, 17, st[6])

    # =======================================================================
    # PART B: RUSTED SURGICAL MAYO INSTRUMENT TRAY STAND (x=47..61, y=7..29)
    # =======================================================================
    # 3/4 rolling H-base tucked beside surgical table (x=48..60, y=24..28)
    c.hline(49, 59, 25, st[3])
    c.hline(49, 59, 26, ch[3])         # rusted base bar
    _draw_caster(c, 49, 25, rear=True)
    _draw_caster(c, 59, 26, rear=False)
    _draw_caster(c, 51, 27, rear=False)

    # Single off-center telescoping Mayo stand post on left of tray (x=50..51, y=15..25)
    c.vline(50, 15, 25, st[5])
    c.vline(51, 15, 25, ch[2])
    c.px(49, 19, ch[3])                # rusted tension knob

    # --- 3/4 STAINLESS SURGICAL TRAY TOP PLANE (8px deep! x=47..61, y=7..14) ---
    c.rect(47, 7, 61, 14, st[4])
    c.box(47, 7, 61, 14, st[1])
    c.rect(48, 8, 60, 13, st[5])       # recessed surgical tray well
    c.hline(48, 60, 8, st[3])          # inner back rim shadow
    # Crisp 1px front tray lip (y=14..15)
    c.hline(47, 61, 14, wh[6])
    c.hline(47, 61, 15, st[1])

    # Rusted iodine/blood stain & glinting surgical instruments laid neatly on tray
    c.rect(49, 10, 52, 12, ch[3])      # dried rust/iodine blotch on steel tray
    c.px(50, 11, br[2])
    # Glinting surgical scalpel, hemostat scissors & small kidney dish
    c.hline(50, 54, 9, wh[6])          # scalpel blade & handle
    c.px(54, 9, st[2])
    c.hline(52, 56, 11, st[6])         # surgical forceps/scissors
    c.px(52, 12, st[2])
    c.rect(57, 9, 59, 12, st[3])       # tiny stainless kidney dish
    c.px(58, 10, wh[5])

    c.save("jp-j18-hosp-oper-tbl")


# ---------------------------------------------------------------------------
# 7. jp-j18-hosp-xray-box (3x2 = 48x32, Class A)
# Flickering wall-mounted medical X-ray lightbox glowing pale cyan behind
# eerie chest and rib radiograph films.
# ---------------------------------------------------------------------------
def gen_hosp_xray_box() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    md = P["midori"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    sn = P["stone"]
    rd = P["red"]
    ch = P["cha"]

    # --- CLASS A 5PX DEEP 3/4 ABANDONED HOSPITAL WALL SEGMENT (x=2..45, y=1..29) ---
    c.rect(3, 30, 45, 30, cw[0])       # subtle base shadow
    # 5px deep 3/4 top hospital plaster/tile wall cap (y=1..5)
    c.rect(2, 1, 45, 5, cw[3])
    c.box(2, 1, 45, 5, st[1])
    c.rect(3, 2, 44, 4, md[6])
    c.hline(3, 42, 2, cw[5])
    # Dust & crack on wall top plane
    c.vline(17, 2, 4, sn[3])
    c.rect(34, 2, 39, 4, sn[4])
    # 1px wall front lip (y=6) + 1px overhang shadow (y=7)
    c.hline(2, 45, 6, cw[5])
    c.px(2, 6, st[1])
    c.px(45, 6, st[1])
    c.hline(2, 45, 7, md[4])

    # Weathered clinical pale-mint tiled hospital wall face (x=2..45, y=8..29)
    c.rect(2, 8, 45, 29, md[6])
    for ty in range(11, 29, 4):
        c.hline(3, 44, ty, md[5])
    for tx in range(8, 44, 6):
        c.vline(tx, 8, 28, md[5])
    # Hairline wall crack & damp stain on left & bottom
    c.line(4, 12, 6, 17, sn[2])
    c.rect(3, 26, 9, 28, sn[4])
    c.box(2, 7, 45, 29, st[1])
    c.hline(3, 44, 29, st[2])

    # --- PROJECTING WALL-MOUNTED STEEL X-RAY ILLUMINATOR BOX (x=7..40, y=8..26) ---
    # Wall drop shadow cast by lightbox onto hospital tiles
    c.vline(41, 9, 27, st[2])
    c.hline(8, 41, 27, st[2])
    # Dangling black power cord & wall socket on lower right (x=38..43, y=26..29)
    c.rect(42, 24, 43, 26, cw[4])      # wall outlet plate
    c.px(42, 25, kr[1])
    c.line(39, 26, 41, 28, kr[1])
    c.px(42, 27, kr[1])

    # 2px 3/4 projecting brushed-steel lightbox top hood (y=8..9) & outer steel housing
    c.rect(7, 8, 40, 26, st[3])
    c.box(7, 8, 40, 26, st[0])
    c.hline(8, 39, 8, st[6])           # bright 3/4 top steel hood highlight
    c.hline(8, 39, 9, st[4])
    c.px(35, 8, ch[3])                 # rust spot on steel hood
    # Top stainless spring film-clip bar (y=10) & bottom film ledge (y=25)
    c.hline(8, 39, 10, st[5])
    c.hline(8, 39, 25, st[4])
    # Tiny glowing red power rocker switch at bottom-right bezel (x=38..39, y=25)
    c.px(38, 25, rd[5])
    c.px(39, 25, rd[2])

    # --- GLOWING PALE-CYAN DUAL X-RAY SCREEN (x=8..39, y=11..24) ---
    # Left Bay (x=8..23): Bright pale-cyan fluorescent glow
    c.rect(8, 11, 23, 24, gl[6])
    c.hline(8, 23, 11, wh[6])
    c.vline(8, 11, 24, wh[6])

    # Right Bay (x=24..39): Flickering dimmer cyan tube with scanline flicker bands!
    c.vline(24, 11, 24, st[2])         # center screen divider bar
    c.rect(25, 11, 39, 24, gl[4])
    for fy in (12, 16, 17, 22):
        c.hline(25, 39, fy, tl[5] if fy in (12, 22) else gl[2])

    # --- FILM 1 (LEFT, x=10..21, y=11..23): EERIE CHEST & RIBCAGE RADIOGRAPH ---
    # Translucent dark blue-black radiograph film sheet clipped at top
    c.rect(10, 11, 21, 23, gl[1])
    c.box(10, 11, 21, 23, gl[0])
    # Stainless film clips at top
    c.px(12, 10, wh[6])
    c.px(19, 10, wh[6])
    # Glowing cyan-white skeletal clavicles & central spine column (x=15..16)
    c.hline(12, 19, 13, gl[5])         # collarbones (clavicles)
    c.vline(15, 12, 22, wh[6])         # bright spinal vertebrae
    c.vline(16, 12, 22, gl[5])
    # Dark lung fields on left & right of spine + symmetric curved cyan ribcage arcs!
    c.rect(11, 14, 14, 21, kr[0])
    c.rect(17, 14, 20, 21, kr[0])
    for ry in (14, 16, 18, 20):
        # Left ribs
        c.hline(12, 14, ry, gl[6] if ry < 20 else gl[5])
        c.px(11, ry + 1, gl[4])
        # Right ribs
        c.hline(17, 19, ry, gl[6] if ry < 20 else gl[5])
        c.px(20, ry + 1, gl[4])
    # Eerie pale heart/anomaly opacity in left lung cavity + tiny white 'R' film marker
    c.rect(17, 17, 18, 19, tl[4])
    c.px(11, 12, wh[6])                # tiny 'R' orientation marker

    # --- FILM 2 (RIGHT, x=26..37, y=11..22): CROOKED CERVICAL SKULL / HAND FILM ---
    # Hung slightly askew (right clip slipped loose, bottom-right corner curled!)
    c.rect(27, 12, 37, 22, gl[0])
    c.px(28, 10, wh[6])                # only left clip holding film!
    # Eerie lateral skull & cervical spine silhouette glowing inside film
    c.ellipse_fill(32.0, 15.5, 3.2, 2.6, gl[4])
    c.ellipse_fill(32.5, 15.2, 2.0, 1.6, tl[5])
    c.px(30, 16, kr[0])                # dark orbital socket
    c.rect(30, 18, 31, 19, gl[4])      # jawbone
    c.vline(33, 18, 21, gl[5])         # cervical neck vertebrae
    c.px(32, 19, gl[3])
    c.px(32, 21, gl[3])
    # Curled bottom-right film corner exposing bright cyan glass behind
    c.px(37, 22, gl[5])
    c.px(36, 22, gl[6])

    c.save("jp-j18-hosp-xray-box")


# ---------------------------------------------------------------------------
# 8. jp-j18-hosp-recept-ab (4x3 = 64x48, Class A)
# Unmanned dusty abandoned Japanese hospital reception counter with shattered
# glass window, tipped chart folders and dead monitor. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_recept_ab() -> None:
    c = PixelCanvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    md = P["midori"]
    tl = P["teal"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]
    gl = P["glass"]
    cr = P["cream"]
    sn = P["stone"]
    cn = P["concrete"]
    ms = P["moss"]
    bl = P["blue"]
    pk = P["pink"]
    yl = P["yellow"]
    rd = P["red"]
    ch = P["cha"]

    # --- GROUND CONTACT SHADOW & FALLEN PAPER SLIPS ON FLOOR (y=43..46) ---
    c.rect(4, 44, 61, 46, cw[0])
    c.hline(5, 59, 44, kr[0])
    # Scattered fallen reception slips & glass shards on floor in front of counter
    c.rect(18, 45, 21, 46, cr[5])
    c.rect(41, 45, 43, 46, wh[5])
    c.px(29, 45, gl[6])
    c.px(34, 46, gl[5])

    # --- CLASS A 6PX DEEP 3/4 UPPER RECEPTION SOFFIT ROOF PLANE (x=3..60, y=2..7) ---
    c.rect(3, 2, 60, 7, cn[3])
    c.box(3, 2, 60, 7, st[1])
    c.rect(4, 3, 59, 6, cw[3])
    c.hline(4, 57, 3, cw[4])
    # Dust patches, cracks & ceiling conduit stubs on top soffit
    c.rect(12, 4, 20, 6, sn[3])
    c.rect(45, 3, 53, 5, sn[4])
    c.vline(31, 3, 6, cn[2])
    # Crisp 1px front soffit lip (y=8) + 1px overhang shadow (y=9)
    c.hline(3, 60, 8, cw[5])
    c.px(3, 8, st[1])
    c.px(60, 8, st[1])
    c.hline(3, 60, 9, st[1])

    # --- VINTAGE JAPANESE HOSPITAL RECEPTION HEADER FASCIA ('受 付', x=3..60, y=10..15) ---
    c.rect(3, 10, 60, 15, md[6])
    c.vline(3, 10, 27, st[1])
    c.vline(60, 10, 27, st[1])
    # Faded clinical green signboard centered in fascia (x=15..48, y=10..14)
    c.rect(15, 10, 48, 14, tl[1])
    c.box(15, 10, 48, 14, st[1])
    # Crisp pixel glyphs evoking '受 付' (Reception) + faded green cross on left
    c.hline(18, 20, 12, tl[5])         # clinical cross emblem
    c.vline(19, 11, 13, tl[5])
    # '受' glyph block (x=25..29, y=11..13)
    c.hline(25, 29, 11, wh[5])
    c.hline(26, 28, 12, cw[4])
    c.hline(25, 29, 13, wh[5])
    # '付' glyph block (x=33..37, y=11..13)
    c.vline(33, 11, 13, wh[5])
    c.hline(35, 37, 11, wh[5])
    c.vline(36, 11, 13, wh[5])
    c.px(35, 12, cw[4])
    # Peeling yellow '夜間休診' notice sticker on right of header (x=42..46, y=11..13)
    c.rect(42, 11, 46, 13, yl[3])
    c.px(46, 13, tl[1])                # peeled corner

    # --- UNMANNED DARK RECEPTION BOOTH INTERIOR & SHATTERED WINDOW (x=3..60, y=16..27) ---
    # Left & right tiled booth pilasters (x=4..7 and x=56..59)
    c.rect(4, 16, 7, 27, md[5])
    c.vline(4, 16, 27, cw[4])
    c.rect(56, 16, 59, 27, md[4])
    c.vline(7, 16, 27, st[2])
    c.vline(56, 16, 27, st[2])

    # Deep dark unmanned office cavity behind reception window (x=8..55, y=16..27)
    c.rect(8, 16, 55, 27, kr[0])
    c.rect(8, 16, 55, 17, ik[0])
    # Dim rear karute filing shelves faintly visible in background darkness (x=34..53, y=17..23)
    c.rect(35, 17, 52, 23, kr[1])
    c.hline(35, 52, 20, kr[2])
    for fx in (37, 39, 42, 46, 48, 50):
        c.vline(fx, 18, 19, cr[2])
        c.vline(fx, 21, 22, sn[3])

    # --- DEAD TILTED HOSPITAL MONITOR IN LEFT BAY (x=10..20, y=18..26, Class B slim bezel!) ---
    # Slim 2px dusty beige/grey monitor bezel (NO thick brick top!)
    c.rect(10, 18, 20, 25, cn[4])
    c.hline(10, 20, 18, cw[4])
    c.rect(11, 19, 19, 24, kr[0])      # pitch-dark dead screen
    c.line(12, 20, 16, 23, gl[2])      # cracked dead glass reflection
    c.px(19, 24, ch[2])                # dead amber power LED
    c.rect(14, 25, 16, 27, st[2])      # monitor stand neck

    # Aluminum vertical sliding-window mullions (x=23 and x=41)
    c.vline(23, 16, 27, st[3])
    c.vline(41, 16, 27, st[3])

    # --- SHATTERED RECEPTION WINDOW GLASS PANES ---
    # Left pane (x=8..22): spiderweb crack & dusty glass corners
    c.line(8, 16, 12, 16, gl[4])
    c.line(8, 17, 10, 19, gl[5])
    c.line(19, 16, 22, 20, gl[4])
    # Center main speaking window (x=24..40): SHATTERED WIDE OPEN!
    # Jagged pale-cyan glass daggers clinging to top & side aluminum tracks
    for gx, gy1, gy2 in (
        (24, 16, 22), (25, 16, 20), (26, 16, 18), (28, 16, 17),
        (35, 16, 18), (37, 16, 19), (39, 16, 21), (40, 16, 24),
    ):
        c.vline(gx, gy1, gy2, gl[5])
        c.px(gx, gy2, wh[6])           # sharp broken glass tip glint!
    # Surviving broken half of circular speaking hole ring clinging at lower-left (x=24..27, y=24..26)
    c.line(24, 24, 27, 27, gl[6])
    c.px(28, 26, st[4])                # bent aluminum voice-grille ring fragment
    # Right pane (x=42..55): half-broken diagonal shard + faded '会計 (Cashier)' decal
    c.line(42, 16, 48, 22, gl[5])
    c.line(48, 22, 55, 19, gl[6])
    c.rect(43, 17, 54, 18, gl[3])
    c.rect(49, 17, 53, 19, wh[5])      # surviving corner sign sticker

    # --- 6PX DEEP 3/4 PROJECTING RECEPTION COUNTER LEDGE (x=2..61, y=28..33) ---
    c.rect(2, 28, 61, 33, cr[3])
    c.box(2, 28, 61, 33, sn[1])
    c.rect(3, 29, 60, 32, cr[4])
    c.hline(3, 58, 28, cr[5])
    # Settled grey dust, tipped pastel patient karute folders, red ticket dispenser & glass shards!
    c.rect(6, 29, 14, 31, sn[4])       # thick dust drift on left counter
    # Spilled stack of tipped patient chart folders (manila, pale blue, pink medical charts, x=25..38, y=27..32)
    c.rect(25, 28, 31, 31, cr[5])      # manila chart folder 1
    c.hline(25, 31, 28, wh[6])
    c.px(27, 29, rd[3])                # red 'URGENT' stamp on chart
    c.rect(30, 29, 36, 32, bl[5])      # tipped blue outpatient folder
    c.hline(31, 35, 30, wh[5])
    c.rect(34, 27, 39, 30, pk[4])      # skewed pink chart folder spilling out of broken window
    # Vintage red plastic take-a-number dispenser on right counter (x=46..50, y=26..31)
    c.rect(46, 26, 50, 31, rd[3])
    c.hline(46, 50, 26, rd[5])
    c.vline(46, 26, 30, rd[4])
    c.rect(47, 30, 48, 32, wh[6])      # dangling white paper queue ticket!
    # Broken glass shards resting on counter top
    c.px(21, 30, gl[6])
    c.px(23, 31, wh[6])
    c.px(41, 30, gl[6])

    # Crisp 1px front counter bullnose lip (y=33) + 1px under-counter shadow (y=34)
    c.hline(2, 61, 33, cr[5])
    c.px(2, 33, sn[1])
    c.px(61, 33, sn[1])
    c.hline(3, 60, 34, sn[1])

    # --- LOWER COUNTER FRONT PANELING & WATER-STAINED KICKPLATE (x=3..60, y=35..43) ---
    c.rect(3, 35, 60, 41, md[5])
    c.vline(3, 35, 43, st[1])
    c.vline(60, 35, 43, st[1])
    c.vline(4, 35, 41, md[6])
    # Four modular hospital wainscot panel dividers
    for px_div in (17, 31, 45):
        c.vline(px_div, 35, 41, md[3])
        c.vline(px_div + 1, 35, 41, md[6])
    # Damp greenish mildew & rust stains creeping up lower counter apron
    c.rect(9, 39, 15, 41, ms[2])
    c.rect(24, 40, 30, 41, sn[2])
    c.rect(48, 38, 55, 41, ms[2])
    c.px(51, 40, ch[2])
    # Dark recessed stainless kick-plinth (y=42..43)
    c.rect(4, 42, 59, 42, st[2])
    c.hline(3, 60, 43, st[0])

    c.save("jp-j18-hosp-recept-ab")


# ---------------------------------------------------------------------------
# 9. jp-j18-hosp-gurney-ab (4x2 = 64x32, Class B)
# Abandoned rolling hospital stretcher gurney draped with a rumpled faded
# green surgical sheet. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_gurney_ab() -> None:
    c = PixelCanvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    nv = P["navy"]
    md = P["midori"]
    tl = P["teal"]
    sn = P["stone"]
    ch = P["cha"]
    yl = P["yellow"]

    # --- GROUND CONTACT SHADOW (x=7..58, y=26..30) ---
    c.rect(8, 27, 57, 29, cw[0])
    c.hline(10, 55, 28, kr[1])
    c.hline(13, 52, 27, kr[2])

    # --- REAR SWIVEL CASTERS (higher & darker for 3/4 depth) ---
    _draw_caster(c, 12, 24, rear=True)
    _draw_caster(c, 50, 24, rear=True)

    # --- LOWER CHROME X-FRAME SCISSOR UNDERCARRIAGE & OXYGEN TRAY (x=10..54, y=18..27) ---
    # Lower horizontal steel storage tray between wheels (x=16..47, y=24..26)
    c.rect(16, 24, 47, 25, st[3])
    c.hline(16, 47, 24, st[4])
    c.hline(16, 47, 26, st[1])
    # Small green emergency oxygen cylinder resting in undercarriage tray (x=21..33, y=22..25)
    c.rect(21, 22, 31, 24, tl[3])
    c.hline(21, 31, 22, tl[4])
    c.hline(21, 31, 24, tl[1])
    c.rect(32, 22, 33, 24, yl[3])      # brass regulator valve & tiny gauge
    c.px(33, 22, wh[6])

    # Diagonal tubular chrome X-brace struts connecting gurney deck to wheel frame
    c.line(13, 18, 25, 25, st[4])
    c.line(14, 18, 26, 25, st[2])
    c.line(50, 18, 38, 25, st[4])
    c.line(49, 18, 37, 25, st[2])
    # Vertical corner wheel legs & front swivel casters
    c.vline(10, 17, 25, st[5])
    c.vline(11, 17, 25, st[2])
    _draw_caster(c, 10, 26, rear=False)

    c.vline(52, 17, 25, st[5])
    c.vline(53, 17, 25, ch[2])         # rusted right caster leg
    _draw_caster(c, 52, 26, rear=False)

    # --- LEFT & RIGHT TUBULAR CHROME PUSH HANDLES (x=4..8 and x=55..59, y=9..16) ---
    # Left push loop
    c.hline(5, 8, 9, st[6])
    c.vline(4, 10, 14, st[5])
    c.vline(5, 10, 14, st[2])
    c.hline(5, 8, 15, st[4])
    # Right push loop
    c.hline(55, 58, 9, st[5])
    c.vline(58, 10, 14, st[4])
    c.vline(59, 10, 14, st[1])
    c.hline(55, 58, 15, st[3])

    # --- 3/4 STRETCHER DECK TOP PLANE (10px deep! x=8..55, y=8..17) ---
    # Left end (x=8..20) is UNCOVERED, exposing flat dark-slate vinyl mattress pad!
    # (Visually guarantees 100% empty unmanned stretcher — ZERO body lump under sheet!)
    c.rect(8, 8, 22, 16, kr[2])
    c.box(8, 8, 22, 16, kr[0])
    c.rect(9, 9, 20, 15, kr[3])
    c.hline(9, 19, 9, nv[3])           # top-left vinyl sheen
    # Exposed chrome stretcher deck rim along uncovered left front (x=8..20, y=16..17)
    c.hline(8, 20, 16, st[6])
    c.hline(8, 20, 17, st[2])
    # Folded-down chrome safety side-rail visible along left front (x=11..21, y=18)
    c.hline(11, 21, 18, st[5])
    c.px(15, 17, ch[3])

    # --- RUMPLED FADED GREEN SURGICAL SHEET DRAPED OVER FLAT GURNEY (x=18..55, y=8..25) ---
    # Top flat draped sheet plane across empty gurney deck (x=19..54, y=8..16)
    c.rect(20, 8, 54, 16, md[5])
    # Diagonal folded-back corner on left (x=18..24, y=9..16) showing underside fold
    c.line(22, 8, 18, 16, md[2])
    c.line(23, 8, 19, 16, md[7])       # bright folded cloth lapel ridge
    c.line(24, 9, 20, 16, md[6])
    # Top rear cloth edge contour
    c.hline(22, 54, 8, md[3])
    c.hline(24, 52, 9, md[6])
    c.vline(54, 9, 17, md[3])

    # Flat rumpled cloth creases & dust stains across empty horizontal gurney top
    c.line(27, 10, 35, 13, md[4])
    c.line(28, 11, 36, 14, md[6])
    c.line(38, 9, 46, 14, md[4])
    c.line(39, 10, 47, 15, md[7])
    c.rect(31, 11, 34, 12, sn[4])      # dusty faded stain patch
    c.px(43, 12, ch[3])                # tiny dried rust spot on sheet

    # Front edge rollover highlight (y=16..17)
    c.hline(20, 53, 16, md[6])
    c.hline(24, 34, 16, md[7])

    # Uneven draping cloth skirt hanging down front of gurney (x=19..54, y=17..25)
    for dx in range(19, 55):
        # Asymmetric natural sagging hemline (lowest at x=30..36 -> y=25, shorter on sides)
        if dx < 22:
            hem_y = 19 + (dx - 19)
        elif dx < 28:
            hem_y = 22
        elif dx < 37:
            hem_y = 24 if dx in (28, 36) else 25
        elif dx < 46:
            hem_y = 23 if dx < 42 else 22
        else:
            hem_y = max(18, 22 - (dx - 46) // 2)

        # Vertical pleat shading (alternating ridge highlight & fold trough)
        pleat = (dx - 19) % 5
        col = md[5] if pleat in (0, 1) else (md[4] if pleat in (2, 3) else md[3])
        c.vline(dx, 17, hem_y - 1, col)
        c.px(dx, hem_y, md[2])         # crisp dark-green cloth hem contour

    # Faded hospital laundry stamp / tear notch near lower right hem
    c.px(44, 20, tl[2])
    c.px(45, 20, tl[2])
    c.px(33, 24, sn[3])                # dirty water wicking along lowest hanging hem

    c.save("jp-j18-hosp-gurney-ab")


# ---------------------------------------------------------------------------
# 10. jp-j18-hosp-tile-stn (3x2 = 48x32, Class C)
# Walkable ground decal of stained cracked pale-green abandoned hospital
# linoleum floor tiles with scattered pills.
# ---------------------------------------------------------------------------
def gen_hosp_tile_stn() -> None:
    c = PixelCanvas(48, 32)
    md = P["midori"]
    cw = P["coolwhite"]
    wh = P["white"]
    sn = P["stone"]
    cn = P["concrete"]
    pv = P["pavement"]
    ms = P["moss"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    gl = P["glass"]

    # --- WALKABLE STEPPED PALE-GREEN LINOLEUM TILE FOOTPRINT (x=1..46, y=2..29) ---
    # Calm low-contrast clinical mint/stone floor ramp so actors & furniture read cleanly over it
    for y in range(2, 30):
        if y in (2, 29):
            xs, xe = 5, 42
        elif y in (3, 28):
            xs, xe = 3, 44
        elif y in (4, 27):
            xs, xe = 2, 45
        else:
            xs, xe = 1, 46

        # ragged missing tile notch on top-right & bottom-left outer border for organic decay
        if y in (2, 3, 4):
            xe -= 2
        if y in (27, 28, 29):
            xs += 2

        for x in range(xs, xe + 1):
            # Subtle 1px outer linoleum bevel edge (no tall wall!)
            if y == 29 or x == xe:
                c.px(x, y, md[3])
                continue
            if y == 2 or x == xs:
                c.px(x, y, md[6])
                continue

            # Foreshortened 9x7px hospital linoleum floor tile grid
            gx = (x - 2) % 9
            gy = (y - 2) % 7
            tx_i = (x - 2) // 9
            ty_i = (y - 2) // 7
            if gx == 0 or gy == 0:
                c.px(x, y, md[4])      # calm low-contrast waxed tile seam
            else:
                if gy == 1 and gx in (1, 2):
                    c.px(x, y, md[7])  # faint clinical wax sheen
                elif (tx_i + ty_i) % 2 == 0:
                    c.px(x, y, md[6])
                else:
                    c.px(x, y, cw[3])

    # --- DAMP MILDEW / WATER STAIN PATCHES ACROSS LINOLEUM (calm decayed tones) ---
    stain_coords = [
        (29, 7, 38, 13, ms[4], sn[3]),
        (7, 10, 14, 15, sn[4], ms[3]),
        (26, 20, 35, 25, sn[4], sn[3]),
    ]
    for sx1, sy1, sx2, sy2, c_outer, c_inner in stain_coords:
        c.ellipse_fill((sx1 + sx2) / 2.0, (sy1 + sy2) / 2.0, (sx2 - sx1) / 2.0, (sy2 - sy1) / 2.0, c_outer)
        c.ellipse_fill((sx1 + sx2) / 2.0, (sy1 + sy2) / 2.0, (sx2 - sx1) / 3.2, (sy2 - sy1) / 3.2, c_inner)

    # --- PEELED / MISSING LINOLEUM TILE EXPOSING DARK CONCRETE ADHESIVE BED (x=20..27, y=10..15) ---
    c.rect(20, 10, 27, 15, cn[2])
    c.hline(20, 27, 10, pv[1])         # 1px recessed linoleum thickness shadow at top of missing tile
    c.vline(20, 10, 15, pv[1])
    c.rect(21, 12, 25, 14, cn[3])      # rough grey concrete subfloor texture
    c.px(23, 13, pv[2])
    c.hline(20, 27, 15, md[6])         # bright chipped lower linoleum edge

    # --- JAGGED FLOOR CRACKS RADIATING FROM MISSING TILE ---
    c.line(19, 12, 14, 9, md[2])
    c.line(14, 9, 11, 6, md[3])
    c.line(28, 14, 34, 17, md[2])
    c.line(34, 17, 39, 16, md[3])
    c.line(23, 16, 21, 22, md[2])

    # --- TIPPED AMBER PRESCRIPTION VIAL & SCATTERED PILLS/CAPSULES ---
    # Small tipped orange-amber plastic pill bottle on lower-left (x=10..14, y=19..21)
    c.rect(10, 19, 13, 21, og[3])
    c.hline(10, 13, 19, og[4])
    c.px(11, 20, wh[5])                # tiny white prescription label
    c.hline(10, 14, 22, md[3])         # contact shadow on linoleum
    # Loose white screw-cap lying nearby at (8, 21)
    c.rect(7, 21, 8, 22, wh[5])
    c.px(8, 22, cw[2])

    # Scattered medical capsules & round tablets across the stained hospital tiles
    # 2-pixel red/white capsules: (x, y)
    for cx_p, cy_p in ((16, 20), (19, 23), (25, 19), (32, 22)):
        c.px(cx_p, cy_p, rd[4])
        c.px(cx_p + 1, cy_p, wh[6])
        c.px(cx_p, cy_p + 1, md[3])    # subtle 1px floor shadow

    # Tiny yellow, pale-blue & white round tablets
    pills = [
        (15, 18, wh[6]),
        (18, 21, yl[5]),
        (22, 18, wh[6]),
        (23, 24, yl[4]),
        (28, 21, gl[6]),
        (30, 18, wh[6]),
        (36, 21, yl[5]),
        (13, 24, gl[5]),
    ]
    for px_p, py_p, pcol in pills:
        c.px(px_p, py_p, pcol)
        c.px(px_p + 1, py_p + 1, md[3])

    c.save("jp-j18-hosp-tile-stn")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-hosp-bed-rust", 4, 2, "B"),
    ("jp-j18-hosp-wheelchr", 2, 2, "B"),
    ("jp-j18-hosp-med-cab", 3, 3, "A"),
    ("jp-j18-hosp-iv-stand", 2, 3, "A"),
    ("jp-j18-hosp-oper-lmp", 4, 2, "A"),
    ("jp-j18-hosp-oper-tbl", 4, 2, "B"),
    ("jp-j18-hosp-xray-box", 3, 2, "A"),
    ("jp-j18-hosp-recept-ab", 4, 3, "A"),
    ("jp-j18-hosp-gurney-ab", 4, 2, "B"),
    ("jp-j18-hosp-tile-stn", 3, 2, "C"),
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
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b03 Abandoned Hospital Reception, Ward & Surgery (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hosp_bed_rust()
    gen_hosp_wheelchr()
    gen_hosp_med_cab()
    gen_hosp_iv_stand()
    gen_hosp_oper_lmp()
    gen_hosp_oper_tbl()
    gen_hosp_xray_box()
    gen_hosp_recept_ab()
    gen_hosp_gurney_ab()
    gen_hosp_tile_stn()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
